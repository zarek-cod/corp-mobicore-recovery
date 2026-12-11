from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "phase8"))
from license_manager_gui import DURATIONS, core, license_state


class TestManagerSecurity(unittest.TestCase):
    now = 1_800_000_000
    device = "d" * 64
    password = b"synthetic authority phrase"

    def setUp(self):
        self.directory = self.enterContext(TemporaryDirectory())
        self.root = Path(self.directory)
        self.db = self.enterContext(closing(core.open_store(self.root / "private" / "store.db")))
        self.issuer = core.create_authority(self.db, "Fixture", self.password, self.now)
        client = core.add_client(self.db, "Client", self.now)
        core.add_device(self.db, client, self.device, "Device", self.now)

    def certificate(self, identifier):
        return self.db.execute("SELECT certificate FROM licenses WHERE id=?", (identifier,)).fetchone()[0]

    def test_rotation_checks_existing_certificates_and_renews_under_successor(self):
        old = core.issue(self.db, self.issuer, self.device, 3, self.password, self.now)
        self.assertEqual(license_state(core.unpack_certificate(self.certificate(old))[0], None, self.now), "Vigente")
        new = core.rotate_authority(self.db, self.issuer, "Successor", self.password, self.now + 1)
        prior_key, = self.db.execute("SELECT public_key FROM authorities WHERE id=?", (self.issuer,)).fetchone()
        self.assertEqual(core.verify_certificate(self.certificate(old), prior_key, self.device, self.now + 1)["id"], old)
        with self.assertRaises(ValueError):
            core.issue(self.db, self.issuer, self.device, 7, self.password, self.now + 1)
        replacement = core.issue(self.db, new, None, None, self.password, self.now + 2, renewal=old)
        claims, _, _ = core.unpack_certificate(self.certificate(replacement))
        self.assertEqual(claims["issuer"], new)
        self.assertEqual(license_state(claims, None, self.now + 2), "Perpetua")
        self.assertEqual(self.db.execute("SELECT revoked_at FROM licenses WHERE id=?", (old,)).fetchone()[0], self.now + 2)

    def test_rejects_duplicate_fields_and_extra_members(self):
        cert = core.issue(self.db, self.issuer, self.device, 1, self.password, self.now)
        envelope = json.loads(self.certificate(cert))
        with self.assertRaises(ValueError):
            core.unpack_certificate((f'{{"payload":"extra",{json.dumps(envelope)[1:]}').encode())
        with self.assertRaises(ValueError):
            core.unpack_certificate(json.dumps({**envelope, "unused": 1}).encode())
        with self.assertRaises(ValueError):
            core.unpack_certificate(json.dumps({**envelope, "signature": envelope["signature"] + "="}).encode())

    def test_restore_checks_integrity_and_preserves_destination(self):
        snapshot = self.root / "copy.db"
        core.backup(self.db, snapshot)
        restored = self.root / "restored.db"
        core.restore(snapshot, restored)
        with closing(core.open_store(restored)) as second:
            self.assertEqual(second.execute("SELECT id FROM authorities").fetchone()[0], self.issuer)
        expected = restored.read_bytes()
        with self.assertRaises(FileExistsError):
            core.restore(snapshot, restored)
        self.assertEqual(restored.read_bytes(), expected)
        malformed = self.root / "malformed.db"
        malformed.write_text("junk", encoding="utf-8")
        with self.assertRaises((ValueError, sqlite3.DatabaseError)):
            core.restore(malformed, self.root / "rejected.db")
        self.assertFalse((self.root / "rejected.db").exists())

    def test_migrates_existing_phase7_authorities_in_place(self):
        previous = self.root / "previous.db"
        with closing(sqlite3.connect(previous)) as legacy:
            legacy.executescript(core.SCHEMA)
            legacy.execute("INSERT INTO authorities VALUES (?, ?, ?, ?)", ("old", "Legacy", b"public", b"ciphertext"))
            legacy.commit()
        with closing(core.open_store(previous)) as upgraded:
            self.assertEqual(upgraded.execute("SELECT label,retired_at FROM authorities WHERE id='old'").fetchone(),
                             ("Legacy", None))

    def test_gui_exposes_requested_duration_options(self):
        self.assertEqual(set(DURATIONS.values()), {1, 3, 7, 15, 30, 90, 180, 365, None, "custom"})


if __name__ == "__main__":
    unittest.main()
