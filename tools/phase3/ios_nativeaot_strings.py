"""Read NativeAOT x64 PE frozen string objects from the 10.1 dehydrated-data stream."""

import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy
import struct

import lief


PHASE2_INSPECTOR = (
    Path(__file__).resolve().parents[2] / "reconstructed-source" / "tools" / "inspect_ios_native.py"
)
MAX_HYDRATED = 16 * 1024 * 1024
COPY, ZERO, REL_PTR, PTR, INLINE_REL_PTR, INLINE_PTR = range(6)


def rehydrate(data, section_rva, commands_end, destination_limit):
    """Replay the public .NET v10 command format into a local bytearray."""
    def read_fixup(offset, limit):
        if not 0 <= offset <= limit - 4:
            raise ValueError("Truncated fixup")
        return section_rva + offset + struct.unpack_from("<i", data, offset)[0]

    output_rva = read_fixup(0, commands_end)
    if not 0 <= output_rva < destination_limit:
        raise ValueError("Hydration destination is outside the PE image")
    output_limit = min(MAX_HYDRATED, destination_limit - output_rva)
    cursor = 4
    output = bytearray()

    while cursor < commands_end:
        instruction = data[cursor]
        cursor += 1
        opcode, operand = instruction & 7, instruction >> 3
        if operand > 28:
            extra = operand - 28
            if cursor + extra > commands_end:
                raise ValueError("Truncated command length")
            operand = 28 + int.from_bytes(data[cursor:cursor + extra], "little")
            cursor += extra

        if opcode in (COPY, ZERO):
            if len(output) + operand > output_limit:
                raise ValueError("Hydration would exceed the output limit")
            if opcode == ZERO:
                output.extend(bytes(operand))
                continue
            if cursor + operand > commands_end:
                raise ValueError("Truncated copy command")
            output.extend(data[cursor:cursor + operand])
            cursor += operand
            continue

        if opcode not in (REL_PTR, PTR, INLINE_REL_PTR, INLINE_PTR):
            raise ValueError(f"Unknown hydration command {opcode}")
        inline = opcode in (INLINE_REL_PTR, INLINE_PTR)
        relative = opcode in (REL_PTR, INLINE_REL_PTR)
        count = operand if inline else 1
        pointer_size = 4 if relative else 8
        if len(output) + count * pointer_size > output_limit:
            raise ValueError("Hydration would exceed the output limit")
        for _ in range(count):
            offset = cursor if inline else commands_end + 4 * operand
            target_rva = read_fixup(offset, commands_end if inline else len(data))
            if not 0 <= target_rva < destination_limit:
                raise ValueError("Fixup target is outside the PE image")
            if relative:
                output.extend(struct.pack("<i", target_rva - (output_rva + len(output))))
            else:
                # A synthetic pointer with base zero preserves the target RVA.
                output.extend(struct.pack("<Q", target_rva))
            if inline:
                cursor += 4

    return output_rva, output


def read_strings(hydrated, frozen_begin, frozen_end, anchor):
    # The x64 string reference starts with a MethodTable pointer, then a length and UTF-16 data.
    object_prefix = struct.pack("<I", len(anchor.encode("utf-16-le")) // 2)
    object_pattern = object_prefix + anchor.encode("utf-16-le") + b"\x00\x00"
    anchors = [match.start() - 8 for match in re.finditer(re.escape(object_pattern), hydrated)
               if (match.start() - 8) % 8 == 0 and frozen_begin <= match.start() - 8 < frozen_end]
    tables = {struct.unpack_from("<Q", hydrated, position)[0] for position in anchors}
    if len(tables) != 1 or 0 in tables:
        raise ValueError("Could not identify a unique string MethodTable from the anchor")
    method_table = tables.pop()

    for position in range(frozen_begin, frozen_end - 13, 8):
        pointer, length = struct.unpack_from("<QI", hydrated, position)
        if pointer != method_table:
            continue
        start = position + 12
        end = start + 2 * length
        if end + 2 > frozen_end or hydrated[end:end + 2] != b"\x00\x00":
            continue
        try:
            yield position, hydrated[start:end].decode("utf-16-le")
        except UnicodeDecodeError:
            continue


def inspect(path, anchor, pattern):
    data = path.read_bytes()
    image = lief.PE.parse(str(path))
    if image is None or image.header.machine != lief.PE.Header.MACHINE_TYPES.AMD64:
        raise ValueError("Expected an AMD64 PE")
    find_directories = runpy.run_path(str(PHASE2_INSPECTOR))["module_directories"]
    directory, = (item for item in find_directories(image, data) if item["version"] == "10.1")
    sections = {item["type"]: item for item in directory["sections"]}
    stream_start = int(sections[207]["rva"], 16)
    stream_end = int(sections[207]["end_rva"], 16)
    containing_section = image.section_from_rva(stream_start)
    if containing_section is None:
        raise ValueError("Dehydrated stream is outside the PE sections")
    raw_start = containing_section.pointerto_raw_data + stream_start - containing_section.virtual_address
    raw_end = containing_section.pointerto_raw_data + containing_section.size
    stream = data[raw_start:raw_end]
    commands_end = stream_end - stream_start
    if not 4 <= commands_end <= len(stream):
        raise ValueError("Dehydrated commands do not fit in the PE section")
    destination, hydrated = rehydrate(stream, stream_start, commands_end, image.optional_header.sizeof_image)
    frozen_begin = int(sections[206]["rva"], 16) - destination
    frozen_end = int(sections[206]["end_rva"], 16) - destination
    if not 0 <= frozen_begin < frozen_end <= len(hydrated):
        raise ValueError("Frozen segment was not hydrated")

    strings = list(read_strings(hydrated, frozen_begin, frozen_end, anchor))
    return {
        "file": path.name,
        "sha256": hashlib.sha256(data).hexdigest(),
        "rtr_version": directory["version"],
        "hydrated_rva": hex(destination),
        "hydrated_bytes": len(hydrated),
        "frozen_bytes": frozen_end - frozen_begin,
        "string_count": len(strings),
        "strings": [{"rva": hex(destination + offset), "text": value} for offset, value in strings
                    if pattern.search(value)],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--anchor", default="--listen", help="known exact string for identifying the MethodTable")
    parser.add_argument("--match", required=True, help="case-insensitive expression selecting evidence strings")
    args = parser.parse_args()
    result = inspect(args.image, args.anchor, re.compile(args.match, re.IGNORECASE))
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{result['file']}: {result['string_count']} frozen strings; {len(result['strings'])} selected")


if __name__ == "__main__":
    main()
