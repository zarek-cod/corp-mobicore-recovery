"""Find static Windows multimedia GUIDs and candidate RIP-relative LEA references."""

import argparse
from bisect import bisect_right
import hashlib
import json
from pathlib import Path
import re
import struct
import sys
import uuid

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'phase3'))
from native_inventory import Binary, pefile


MEDIA_GUIDS = {
    'IAudioClient': '1cb9ad4c-dbfa-4c32-b178-c2f568a703b2',
    'IAudioRenderClient': 'f294acfc-3146-4483-a7bf-addca7c260e2',
    'IAudioCaptureClient': 'c8adbd64-e71e-48a0-a4de-185c395cd317',
    'CMSH264DecoderMFT': '62ce7e72-4c71-4d20-b15d-452831a87d9d',
    'MFVideoFormat_H264': '34363248-0000-0010-8000-00aa00389b71',
    'MFVideoFormat_HEVC': '43564548-0000-0010-8000-00aa00389b71',
}
LEA_RIP = re.compile(rb'(?=[\x48-\x4f]\x8d[\x05\x0d\x15\x1d\x25\x2d\x35\x3d](....))', re.DOTALL)


def inventory(binary):
    data_sections = [(section.VirtualAddress, section.get_data()) for section in binary.pe.sections
                     if not section.Characteristics & 0x20000000]
    records = {name: {'guid': value, 'rvas': [], 'lea_candidates': []} for name, value in MEDIA_GUIDS.items()}
    targets = {}
    for name, value in MEDIA_GUIDS.items():
        wire = uuid.UUID(value).bytes_le
        for base, data in data_sections:
            for match in re.finditer(re.escape(wire), data):
                rva = base + match.start()
                targets[rva] = name
                records[name]['rvas'].append(rva)

    unwind = binary.runtime_functions()
    starts = [start for start, _ in unwind]
    for section in binary.code:
        for match in LEA_RIP.finditer(section.get_data()):
            rva = section.VirtualAddress + match.start()
            destination = rva + 7 + struct.unpack('<i', match[1])[0]
            if destination not in targets:
                continue
            index = bisect_right(starts, rva) - 1
            parent = starts[index] if index >= 0 and rva < unwind[index][1] else None
            records[targets[destination]]['lea_candidates'].append(
                {'rva': rva, 'destination_rva': destination, 'unwind_start': parent})
    return {'sha256': hashlib.sha256(binary.data).hexdigest(), 'media_guids': records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    try:
        result = inventory(Binary(args.binary))
        args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    except (OSError, ValueError, pefile.PEFormatError) as error:
        parser.exit(1, f'{error}\n')


if __name__ == '__main__':
    main()
