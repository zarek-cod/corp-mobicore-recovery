"""Exercise license, profiles and application startup through the compiled executable."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import unittest

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from dev_authority import create_authority, issue

EXECUTABLE, QT_BIN = [Path(value) for value in sys.argv[1:3]]
sys.argv = sys.argv[:1]


class RecoveryIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.root = Path(cls.temp.name)
        cls.env = {**os.environ, "PATH": str(QT_BIN) + os.pathsep + os.environ.get("PATH", ""),
                   "QT_QPA_PLATFORM": "offscreen", "QT_QUICK_BACKEND": "software"}
        cls.authority = cls.root / "issuer"
        create_authority(cls.authority, b"local-test-authority")
        cls.key = serialization.load_pem_private_key((cls.authority / "authority.pem").read_bytes(),
                                                     password=b"local-test-authority")
        cls.trust = cls.authority / "trust.ed25519"
        identify = subprocess.run([str(EXECUTABLE), "--device-id"], env=cls.env, capture_output=True,
                                  timeout=15, check=True)
        cls.device = identify.stdout.strip().decode("ascii")
        cls.now = int(time.time())

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def setUp(self):
        self.data = self.root / self._testMethodName

    def invoke(self, *args):
        return subprocess.run([str(EXECUTABLE), "--data-dir", str(self.data), *map(str, args)],
                              env=self.env, capture_output=True, timeout=15, check=False)

    def verify(self, certificate, trust=None, expected=0):
        result = self.invoke("--verify-license", "--cert", certificate, "--trust", trust or self.trust)
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)

    def certificate(self, filename, device=None, valid_to=None):
        cert = self.root / filename
        cert.write_bytes(issue(self.key, device or self.device, self.now - 100, valid_to or self.now + 600))
        return cert

    def test_gate_accepts_and_persists_offline(self):
        self.data = self.root / "offline"
        self.assertEqual(self.invoke("--verify-license").returncode, 3)
        self.verify(self.certificate("valid.devlic"))
        self.assertEqual(self.invoke("--verify-license").returncode, 0)
        smoke = self.invoke("--smoke")
        self.assertEqual(smoke.returncode, 0, smoke.stderr)
        self.assertIn(b"qml-ready unlocked", smoke.stdout)

    def test_gate_rejects_expired_other_device_bad_signature_and_unknown_issuer(self):
        self.verify(self.certificate("expired.devlic", valid_to=self.now - 5), expected=3)
        self.verify(self.certificate("other.devlic", device="f" * 64), expected=3)
        valid = self.certificate("different-issuer.devlic")
        other = self.root / "other.ed25519"
        other.write_bytes(Ed25519PrivateKey.generate().public_key().public_bytes_raw())
        self.verify(valid, other, expected=3)
        document = json.loads(valid.read_bytes())
        sig = document["signature"]
        document["signature"] = ("B" if sig[0] == "A" else "A") + sig[1:]
        invalid = self.root / "invalid.devlic"
        invalid.write_text(json.dumps(document), encoding="utf-8")
        self.verify(invalid, expected=3)

    def test_empty_and_unauthorized_android_devices(self):
        fixture = self.root / "adb.txt"
        fixture.write_text("List of devices attached\n\n", encoding="utf-8")
        self.assertEqual(json.loads(self.invoke("--parse-adb", fixture).stdout), [])
        fixture.write_text("List of devices attached\nUSB_01 device product:x\nUSB_02 unauthorized\n"
                           "192.0.2.4:5555 offline\nunsupported line\n", encoding="utf-8")
        self.assertEqual(json.loads(self.invoke("--parse-adb", fixture).stdout),
                         [{"serial": "USB_01", "state": "device"}, {"serial": "USB_02", "state": "unauthorized"},
                          {"serial": "192.0.2.4:5555", "state": "offline"}])

    def test_profiles_round_trip_and_reject_duplicate_keys(self):
        self.data = self.root / "profiles"
        self.verify(self.certificate("profile.devlic"))
        fixture = self.root / "profile.json"
        profile = {"name": "Prueba", "width": 1080, "height": 1920,
                   "bindings": [{"key": "w", "x": 0.5, "y": 0.25}]}
        fixture.write_text(json.dumps(profile), encoding="utf-8")
        imported = self.invoke("--import-profile", fixture)
        self.assertEqual(imported.returncode, 0, imported.stderr + imported.stdout)
        persisted = self.data / "profiles-v1.json"
        saved = json.loads(persisted.read_text(encoding="utf-8"))[0]
        self.assertEqual(saved["bindings"][0], {"key": "W", "x": 0.5, "y": 0.25})
        profile["id"] = saved["id"]
        profile["name"] = "Actualizado"
        fixture.write_text(json.dumps(profile), encoding="utf-8")
        self.assertEqual(self.invoke("--import-profile", fixture).returncode, 0)
        self.assertEqual([p["name"] for p in json.loads(persisted.read_text(encoding="utf-8"))], ["Actualizado"])
        profile["bindings"].append({"key": "W", "x": 0.2, "y": 0.3})
        fixture.write_text(json.dumps(profile), encoding="utf-8")
        baseline = persisted.read_bytes()
        self.assertEqual(self.invoke("--import-profile", fixture).returncode, 2)
        self.assertEqual(persisted.read_bytes(), baseline)

    def test_qml_starts_in_locked_state(self):
        self.data = self.root / "locked"
        smoke = self.invoke("--smoke")
        self.assertEqual(smoke.returncode, 0, smoke.stderr)
        self.assertIn(b"qml-ready locked", smoke.stdout)

    def test_cli_device_id_requires_no_platform_plugin(self):
        env = {**self.env, "QT_QPA_PLATFORM": "no-such-test-platform"}
        result = subprocess.run([str(EXECUTABLE), "--device-id"], env=env, capture_output=True, timeout=10, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.strip().decode("ascii"), self.device)


if __name__ == "__main__":
    unittest.main(verbosity=2)
