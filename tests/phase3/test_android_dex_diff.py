from hashlib import sha1
from pathlib import Path
import struct
import sys
import unittest
from zlib import adler32

TOOLS = Path(__file__).resolve().parents[2] / "tools" / "phase3"
sys.path.insert(0, str(TOOLS))

from android_dex_diff import compare, Dex


def fixture_dex():
    data = bytearray(164)
    data[:8] = b"dex\n035\x00"
    struct.pack_into("<3I", data, 32, len(data), 112, 0x12345678)
    struct.pack_into("<6I", data, 56, 2, 112, 1, 120, 0, 0)
    struct.pack_into("<2I", data, 96, 1, 124)
    struct.pack_into("<2I", data, 112, 156, 161)
    struct.pack_into("<I", data, 120, 0)
    struct.pack_into("<8I", data, 124, 0, 1, 0xffffffff, 0, 0xffffffff, 0, 0, 0)
    data[156:161] = b"\x03LA;\x00"
    data[161:164] = b"\x01I\x00"
    data[12:32] = sha1(data[32:]).digest()
    struct.pack_into("<I", data, 8, adler32(data[12:]))
    return data


class TestAndroidDexDiff(unittest.TestCase):
    def test_classes_are_definitions_and_checksum_is_verified(self):
        data = fixture_dex()
        report = Dex(data).report()
        self.assertEqual([row["descriptor"] for row in report["defined_classes"]], ["LA;"])
        self.assertEqual(report["types"], 1)
        data[-2] ^= 1
        with self.assertRaisesRegex(ValueError, "checksum or signature"):
            Dex(data)

    def test_matching_descriptor_can_have_a_different_structure(self):
        server = {"dex": [Dex(fixture_dex()).report()]}
        cursor = {"dex": [Dex(fixture_dex()).report()]}
        cursor["dex"][0]["defined_classes"][0]["fields"] = 2
        diff = compare(server, cursor)
        self.assertEqual(diff["shared_descriptors"], ["LA;"])
        self.assertEqual(diff["shared_with_structure_differences"][0]["cursor"]["fields"], 2)


if __name__ == "__main__":
    unittest.main()
