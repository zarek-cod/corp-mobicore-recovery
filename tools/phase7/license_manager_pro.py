"""Local license authority for a future build explicitly configured to trust it."""

import argparse
from base64 import b64decode, urlsafe_b64encode
from contextlib import closing
from getpass import getpass
from hashlib import sha256
import json
from pathlib import Path
import re
import sqlite3
from tempfile import TemporaryDirectory
import time
from uuid import uuid4

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey


AUDIENCE = "corp-mobicore-license-manager-pro/v1"
PRESETS = {"day": 1, "week": 7, "month": 30, "year": 365, "perpetual": None}
SCHEMA = """
CREATE TABLE IF NOT EXISTS authorities (
    id TEXT PRIMARY KEY, label TEXT NOT NULL, public_key BLOB NOT NULL, encrypted_key BLOB NOT NULL
);
CREATE TABLE IF NOT EXISTS clients (id TEXT PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS devices (
    id TEXT PRIMARY KEY, client TEXT NOT NULL REFERENCES clients(id), label TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS licenses (
    id TEXT PRIMARY KEY, authority TEXT NOT NULL REFERENCES authorities(id),
    device TEXT NOT NULL REFERENCES devices(id), certificate BLOB NOT NULL, revoked_at INTEGER
);
CREATE TABLE IF NOT EXISTS audit (
    id INTEGER PRIMARY KEY, action TEXT NOT NULL, subject TEXT NOT NULL, performed_at INTEGER NOT NULL
);
"""


def encode(data):
    return urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def decode(value):
    return b64decode(value + "=" * (-len(value) % 4), altchars=b"-_", validate=True)


def sign_certificate(key, issuer, device, days, now):
    if days is not None and (type(days) is not int or not 1 <= days <= 36500):
        raise ValueError("Choose between 1 and 36500 days or a perpetual license")
    claims = {"aud": AUDIENCE, "id": uuid4().hex, "issuer": issuer, "device": device,
              "nbf": now, "exp": None if days is None else now + days * 86400}
    payload = json.dumps(claims, separators=(",", ":"), sort_keys=True).encode()
    certificate = json.dumps({"payload": encode(payload), "signature": encode(key.sign(payload))}).encode() + b"\n"
    return claims["id"], certificate


def verify_certificate(certificate, public_key, device, now, revoked=()):
    envelope = json.loads(certificate)
    payload = decode(envelope["payload"])
    Ed25519PublicKey.from_public_bytes(public_key).verify(decode(envelope["signature"]), payload)
    claims = json.loads(payload)
    if claims["aud"] != AUDIENCE or claims["issuer"] != sha256(public_key).hexdigest():
        raise ValueError("Certificate audience or authority does not match")
    if claims["device"] != device or claims["id"] in revoked:
        raise ValueError("Certificate is for another device or has been revoked")
    starts, expires = claims["nbf"], claims["exp"]
    if type(starts) is not int or starts > now or (expires is not None and (type(expires) is not int or now >= expires)):
        raise ValueError("Certificate is outside its validity period")
    return claims


def private_path(path):
    path = path.resolve()
    repository = Path(__file__).resolve().parents[2]
    if path.is_relative_to(repository):
        raise ValueError("Store administrative data outside the source repository")
    return path


def open_store(path):
    path = private_path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute("PRAGMA foreign_keys = ON")
    db.executescript(SCHEMA)
    return db


def audit(db, action, subject, now):
    db.execute("INSERT INTO audit(action, subject, performed_at) VALUES (?, ?, ?)", (action, subject, now))


def create_authority(db, label, password, now):
    if not password:
        raise ValueError("A passphrase is required to protect the private key")
    key = Ed25519PrivateKey.generate()
    public = key.public_key().public_bytes_raw()
    issuer = sha256(public).hexdigest()
    protected_key = key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                      serialization.BestAvailableEncryption(password))
    with db:
        db.execute("INSERT INTO authorities VALUES (?, ?, ?, ?)", (issuer, label, public, protected_key))
        audit(db, "create-authority", issuer, now)
    return issuer


def add_client(db, name, now):
    client = uuid4().hex
    with db:
        db.execute("INSERT INTO clients VALUES (?, ?)", (client, name))
        audit(db, "add-client", client, now)
    return client


def add_device(db, client, device, label, now):
    if not re.fullmatch(r"[0-9a-f]{64}", device):
        raise ValueError("Provide the SHA-256 device identifier from the future build")
    with db:
        db.execute("INSERT INTO devices VALUES (?, ?, ?)", (device, client, label))
        audit(db, "add-device", device, now)


def require_row(db, sql, id_):
    row = db.execute(sql, (id_,)).fetchone()
    if row is None:
        raise ValueError("Identifier was not found in this store")
    return row


def issue(db, issuer, device, duration, password, now, renewal=None):
    with db:
        db.execute("BEGIN IMMEDIATE")
        if renewal is not None:
            issuer, device, revoked_at = require_row(db, "SELECT authority,device,revoked_at FROM licenses WHERE id=?", renewal)
            if revoked_at is not None:
                raise ValueError("The previous certificate has already been revoked")
        encrypted, = require_row(db, "SELECT encrypted_key FROM authorities WHERE id=?", issuer)
        key = serialization.load_pem_private_key(encrypted, password=password)
        license_id, certificate = sign_certificate(key, issuer, device, duration, now)
        db.execute("INSERT INTO licenses VALUES (?, ?, ?, ?, NULL)", (license_id, issuer, device, certificate))
        audit(db, "issue", license_id, now)
        if renewal is not None:
            db.execute("UPDATE licenses SET revoked_at=? WHERE id=?", (now, renewal))
            audit(db, "renew", renewal, now)
    return license_id


def revoke(db, license_id, now):
    with db:
        changed = db.execute("UPDATE licenses SET revoked_at=? WHERE id=? AND revoked_at IS NULL", (now, license_id))
        if changed.rowcount:
            audit(db, "revoke", license_id, now)
        else:
            require_row(db, "SELECT id FROM licenses WHERE id=?", license_id)


def read_certificate(db, issuer, device, path, now, import_record=False):
    key, = require_row(db, "SELECT public_key FROM authorities WHERE id=?", issuer)
    if path.stat().st_size > 8192:
        raise ValueError("Certificate is larger than the supported format")
    data = path.read_bytes()
    with db:
        if import_record:
            db.execute("BEGIN IMMEDIATE")
        revoked = {row[0] for row in db.execute("SELECT id FROM licenses WHERE revoked_at IS NOT NULL")}
        claims = verify_certificate(data, key, device, now, revoked)
        if import_record:
            inserted = db.execute("INSERT INTO licenses VALUES (?, ?, ?, ?, NULL) ON CONFLICT(id) DO NOTHING",
                                  (claims["id"], issuer, device, data))
            if inserted.rowcount:
                audit(db, "import", claims["id"], now)
    return claims


def export_bytes(destination, data):
    with destination.open("xb") as stream:
        stream.write(data)


def backup(db, destination):
    destination = private_path(destination)
    with TemporaryDirectory(dir=destination.parent) as folder:
        stage = Path(folder) / "snapshot.db"
        with closing(sqlite3.connect(stage)) as output:
            db.backup(output)
        destination.hardlink_to(stage)


def duration(args):
    return args.days if args.days is not None else PRESETS[args.preset]


def main():
    parser = argparse.ArgumentParser(prog="CORP. MOBICORE LICENSE MANAGER PRO", description=__doc__)
    parser.add_argument("--store", type=Path, required=True)
    actions = parser.add_subparsers(dest="action", required=True)
    commands = {
        "new-authority": ("label",), "add-client": ("name",), "add-device": ("client", "device", "label"),
        "issue": ("issuer", "device"), "renew": ("license",), "revoke": ("license",),
        "verify": ("issuer", "device", "file"), "import": ("issuer", "device", "file"),
        "export": ("license", "file"), "trust-key": ("issuer", "file"),
        "backup": ("file",), "history": (), "inventory": (),
    }
    for command, parameters in commands.items():
        subparser = actions.add_parser(command)
        for parameter in parameters:
            subparser.add_argument(parameter, type=Path if parameter == "file" else str)
        if command in {"issue", "renew"}:
            choice = subparser.add_mutually_exclusive_group(required=True)
            choice.add_argument("--preset", choices=PRESETS)
            choice.add_argument("--days", type=int)
    args = parser.parse_args()
    now = int(time.time())
    try:
        with closing(open_store(args.store)) as db:
            dispatch(db, args, now)
    except (InvalidSignature, ValueError, TypeError, KeyError, OSError, sqlite3.Error) as error:
        parser.exit(2, f"{error or 'Invalid certificate signature'}\n")


def dispatch(db, args, now):
    match args.action:
        case "new-authority":
            password = getpass("New authority passphrase: ").encode()
            if password != getpass("Repeat passphrase: ").encode():
                raise ValueError("Passphrases differ")
            print(create_authority(db, args.label, password, now))
        case "add-client": print(add_client(db, args.name, now))
        case "add-device": add_device(db, args.client, args.device, args.label, now)
        case "issue" | "renew":
            password = getpass("Authority passphrase: ").encode()
            print(issue(db, getattr(args, "issuer", None), getattr(args, "device", None), duration(args),
                        password, now, renewal=getattr(args, "license", None)))
        case "revoke": revoke(db, args.license, now)
        case "verify" | "import":
            print(json.dumps(read_certificate(db, args.issuer, args.device, args.file, now,
                                              import_record=args.action == "import")))
        case "export":
            data, = require_row(db, "SELECT certificate FROM licenses WHERE id=?", args.license)
            export_bytes(private_path(args.file), data)
        case "trust-key":
            key, = require_row(db, "SELECT public_key FROM authorities WHERE id=?", args.issuer)
            export_bytes(args.file, key)
        case "backup": backup(db, args.file)
        case "history":
            print(json.dumps(list(db.execute("SELECT action,subject,performed_at FROM audit ORDER BY id"))))
        case "inventory":
            inventory = {
                "authorities": list(db.execute("SELECT id,label FROM authorities ORDER BY id")),
                "clients": list(db.execute("SELECT id,name FROM clients ORDER BY id")),
                "devices": list(db.execute("SELECT id,client,label FROM devices ORDER BY id")),
                "licenses": list(db.execute("SELECT id,authority,device,revoked_at FROM licenses ORDER BY id")),
            }
            print(json.dumps(inventory, ensure_ascii=False))


if __name__ == "__main__":
    main()
