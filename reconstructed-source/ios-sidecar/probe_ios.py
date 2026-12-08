"""Read-only local USB inventory for the reconstruction."""

import asyncio
import json
import sys


async def discover():
    from pymobiledevice3 import usbmux

    devices = await asyncio.wait_for(usbmux.list_devices(usbmux_address="127.0.0.1:27015"), timeout=4)
    return [{"label": f"Dispositivo {number}", "transport": str(device.connection_type)}
            for number, device in enumerate(devices, 1)]


def main() -> int:
    try:
        devices = asyncio.run(discover())
    except ImportError:
        print(json.dumps({"status": "El Python configurado no tiene pymobiledevice3.", "devices": []}))
        return 2
    except Exception as error:
        print(json.dumps({"status": f"El servicio USB local no respondió ({type(error).__name__}).", "devices": []}))
        return 3
    print(json.dumps({"devices": devices}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
