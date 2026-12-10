from contextlib import closing
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

from cryptography.exceptions import InvalidSignature

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools" / "phase7"))
from license_manager_pro import (
    add_client, add_device, backup, create_authority, export_bytes, issue, open_store,
    read_certificate, revoke, verify_certificate,
)
from profile_inventory import summarize_export


class TestLabAuthority(unittest.TestCase):
    def test_issuance_renewal_expiration_revocation_and_backup(self):
        with TemporaryDirectory() as tmp:
            folder = Path(tmp)
            now, password, device = 1_800_000_000, b"synthetic test passphrase", "a" * 64
            with closing(open_store(folder / "authority.db")) as db:
                authority = create_authority(db, "Fixture", password, now)
                client = add_client(db, "Test owner", now)
                add_device(db, client, device, "Synthetic device", now)
                first = issue(db, authority, device, 1, password, now)
                cert, = db.execute("SELECT certificate FROM licenses WHERE id=?", (first,)).fetchone()
                key, encrypted = db.execute("SELECT public_key, encrypted_key FROM authorities").fetchone()
                self.assertIn(b"ENCRYPTED PRIVATE KEY", encrypted)
                self.assertEqual(verify_certificate(cert, key, device, now)["exp"], now + 86400)
                with self.assertRaises(ValueError):
                    verify_certificate(cert, key, device, now + 86400)
                with self.assertRaises(ValueError):
                    verify_certificate(cert, key, "b" * 64, now)
                damaged = json.loads(cert)
                damaged["signature"] = "A" * len(damaged["signature"])
                with self.assertRaises(InvalidSignature):
                    verify_certificate(json.dumps(damaged).encode(), key, device, now)
                newer = issue(db, None, None, None, password, now + 1, renewal=first)
                latest, = db.execute("SELECT certificate FROM licenses WHERE id=?", (newer,)).fetchone()
                self.assertIsNone(verify_certificate(latest, key, device, now + 10**9)["exp"])
                old_export = folder / "old.cert"
                export_bytes(old_export, cert)
                with self.assertRaises(ValueError):
                    read_certificate(db, authority, device, old_export, now + 1, import_record=True)
                revoke(db, newer, now + 2)
                revoke(db, newer, now + 3)
                copy = folder / "backup.db"
                backup(db, copy)
            with closing(open_store(copy)) as restored:
                self.assertEqual(restored.execute("SELECT COUNT(*) FROM licenses WHERE revoked_at IS NOT NULL").fetchone()[0], 2)
                self.assertEqual(restored.execute("SELECT COUNT(*) FROM audit WHERE action='revoke'").fetchone()[0], 1)


class TestProfileInventory(unittest.TestCase):
    def test_reports_structure_without_including_names_or_bindings(self):
        profile = {"name": "private example", "schemaVersion": 1, "components": [{"key": "PrivateKey"}], "hotkeys": {}}
        result = summarize_export(json.dumps({"formatVersion": 1, "profile": profile}).encode())
        self.assertEqual(result["components"], 1)
        self.assertTrue(result["has_hotkey_object"])
        self.assertNotIn("private example", str(result))
        self.assertNotIn("PrivateKey", str(result))

    def test_rejects_invalid_export_structure(self):
        with self.assertRaises(ValueError):
            summarize_export(b'{"formatVersion":1,"profile":{"components":[1]}}')


if __name__ == "__main__":
    unittest.main()
