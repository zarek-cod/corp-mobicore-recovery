"""Check package metadata and discoverability with the supplied CPython runtime."""

import importlib.metadata
import importlib.util
import json
import sys


def inspect(distribution, module):
    try:
        version = importlib.metadata.version(distribution)
    except importlib.metadata.PackageNotFoundError:
        version = None
    # For a top-level module, find_spec examines search paths without importing it.
    return {"metadata_version": version, "module_discoverable": importlib.util.find_spec(module) is not None}


if __name__ == "__main__":
    result = {
        "python": sys.version.split()[0],
        "packages": {
            "pymobiledevice3": inspect("pymobiledevice3", "pymobiledevice3"),
            "PyAV": inspect("av", "av"),
            "pywin32": inspect("pywin32", "win32api"),
        },
    }
    print(json.dumps(result, indent=2))
