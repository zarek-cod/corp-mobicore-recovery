"""Generate an isolated development authority and issue its Ed25519 certificates."""

import argparse
from base64 import urlsafe_b64encode
import json
from pathlib import Path
import re
import time

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey


def encoded(data: bytes) -> str:
    return urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def create_authority(directory: Path, password: bytes | None) -> None:
    directory.mkdir(parents=True, exist_ok=False)
    key = Ed25519PrivateKey.generate()
    encryption = serialization.BestAvailableEncryption(password) if password else serialization.NoEncryption()
    with (directory / "authority.pem").open("xb") as private_file:
        private_file.write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, encryption))
    with (directory / "trust.ed25519").open("xb") as public_file:
        public_file.write(key.public_key().public_bytes_raw())


def issue(key: Ed25519PrivateKey, device: str, not_before: int, expires: int) -> bytes:
    if not re.fullmatch(r"[0-9a-f]{64}", device) or not 0 <= not_before < expires:
        raise ValueError("Identificador de equipo o intervalo de vigencia incorrecto")
    payload = json.dumps({"aud": "mobicore-recovery-dev/v1", "device": device,
                          "nbf": not_before, "exp": expires}, separators=(",", ":"), sort_keys=True).encode()
    return json.dumps({"payload": encoded(payload), "signature": encoded(key.sign(payload))},
                      separators=(",", ":")).encode() + b"\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--password-file", type=Path, help="Archivo privado, fuera del repositorio, para cifrar el PEM")
    subparsers = parser.add_subparsers(dest="command", required=True)
    initialize = subparsers.add_parser("init")
    initialize.add_argument("directory", type=Path)
    grant = subparsers.add_parser("issue")
    grant.add_argument("private_key", type=Path)
    grant.add_argument("device_id")
    grant.add_argument("output", type=Path)
    grant.add_argument("--days", type=int, default=90, choices=range(1, 366), metavar="1-365")
    args = parser.parse_args()
    password = args.password_file.read_bytes().rstrip(b"\r\n") if args.password_file else None
    if args.password_file and not password:
        parser.error("La contraseña del PEM está vacía")
    if args.command == "init":
        create_authority(args.directory, password)
        return
    key = serialization.load_pem_private_key(args.private_key.read_bytes(), password=password)
    if not isinstance(key, Ed25519PrivateKey):
        parser.error("La autoridad debe usar Ed25519")
    now = int(time.time())
    with args.output.open("xb") as certificate:
        certificate.write(issue(key, args.device_id, now - 60, now + args.days * 86400))


if __name__ == "__main__":
    main()
