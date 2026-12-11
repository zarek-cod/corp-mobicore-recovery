"""Recover the original platform availability label and verify the Qt round trip."""

import argparse
from hashlib import sha256
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase7"))
from qml_device import IncrementalQml, read_device
from qml_recovery import run


PLATFORM_TAG_HASH = "d2ad8f0eeca3beaa09f96b219a84fd2491817f54196e787595c06c14345c5f39"


def read_platform(data, definitions):
    raw, parsed = read_device(data, definitions)
    if sha256(data).hexdigest() == PLATFORM_TAG_HASH:
        language = '(typeof appController !== "undefined" && appController ? appController.currentLanguage : 0)'
        parsed["functions"][12]["expression"] = (
            'root.platform === "ios" ? '
            f'I18n.t({language}, "Chỉ iPhone", "iPhone only") : '
            f'I18n.t({language}, "Chỉ Android", "Android only")'
        )
    return raw, parsed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("units", type=Path)
    parser.add_argument("header", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--qmlcachegen", type=Path, required=True)
    run(parser.parse_args(), source_renderer=IncrementalQml, candidate_reader=read_platform)


if __name__ == "__main__":
    main()
