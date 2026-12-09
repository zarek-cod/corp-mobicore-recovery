"""Verify four CPython exports referenced dynamically by Sidecar 1.0.2."""

import argparse
import hashlib
import json
from pathlib import Path
import struct

import lief


SIDECAR_SHA256 = "de07ef2e80113e0b82048f9cda8ab10ae3d9673b3ffa038ccf7495c1d2f27ca6"
MASK = (1 << 64) - 1
PUBLIC_API_REFERENCES = (
    (0x1CAA0, struct.pack("<IIIH", 0x2B862C83, 0xCE26F115, 0x507767B6, 0x360B),
     0x3B63EE887D90E4D5, "PyMarshal_ReadObjectFromString"),
    (0x1CB20, struct.pack("<IIH", 0x011290E1, 0x9794B0AF, 0xD3CA)[:9],
     0x4935376EB6EADDE4, "PyBytes_FromStringAndSize"),
    (0x1CAE0, struct.pack("<II", 0x584FA76E, 0x85582736)[:7],
     0xD1615B7E326A048E, "PyBytes_AsStringAndSize"),
    (0x1CB30, struct.pack("<I", 0x2964AB98)[:3],
     0x8F5CFBEC697245FE, "PyObject_CallOneArg"),
)


def decode_symbol(data, state):
    result = bytearray()
    for octet in data:
        mixed = ((state >> 30) ^ state) * 0xBF58476D1CE4E5B9 & MASK
        mixed = ((mixed >> 27) ^ mixed) * 0x94D049BB133111EB & MASK
        result.append(octet ^ ((((mixed >> 31) ^ mixed) & 0xFF) | 1))
        state = (state + 0x9E3779B97F4A7C15) & MASK
    return result.decode("ascii")


def inspect(sidecar, runtime):
    if hashlib.sha256(sidecar.read_bytes()).hexdigest() != SIDECAR_SHA256:
        raise ValueError("Expected the observed Sidecar 1.0.2 PE")
    sidecar_image = lief.PE.parse(str(sidecar))
    runtime_image = lief.PE.parse(str(runtime))
    if sidecar_image is None or runtime_image is None or not runtime_image.has_exports:
        raise ValueError("Expected Sidecar and CPython runtime PEs")
    export_table = runtime_image.get_export()
    names = {entry.name for entry in export_table.entries}
    result = []
    for address, embedded, seed, expected in PUBLIC_API_REFERENCES:
        prefix = bytes(sidecar_image.get_content_from_virtual_address(address, 16))
        name = decode_symbol(prefix + embedded, seed)
        if name != expected or name not in names:
            raise ValueError("CPython export reference did not match")
        result.append({"data_rva": hex(address), "cpython_export": name})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sidecar", type=Path)
    parser.add_argument("python_dll", type=Path)
    args = parser.parse_args()
    print(json.dumps(inspect(args.sidecar, args.python_dll), indent=2))


if __name__ == "__main__":
    main()
