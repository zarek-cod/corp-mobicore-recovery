"""Count USB devices and check for a local pairing record without exposing device identifiers."""

import argparse
import asyncio
import json
from pathlib import Path
import tempfile

from pymobiledevice3 import usbmux
from pymobiledevice3.exceptions import NotPairedError
from pymobiledevice3.service_connection import ServiceConnection, create_ssl_context


USBMUX = "127.0.0.1:27015"
LOCKDOWN_PORT = 62078


async def inspect(read_lockdown):
    devices = await usbmux.list_devices(usbmux_address=USBMUX)
    usb_devices = [device for device in devices if device.connection_type == "USB"]
    inventory = {"usb_devices": len(usb_devices), "local_pair_record": "device-count"}
    if len(usb_devices) != 1:
        return inventory

    mux = await usbmux.create_mux(usbmux_address=USBMUX)
    try:
        if not isinstance(mux, usbmux.PlistMuxConnection):
            inventory["local_pair_record"] = "unsupported-by-daemon"
            return inventory
        try:
            record = await mux.get_pair_record(usb_devices[0].serial)
        except NotPairedError:
            inventory["local_pair_record"] = "absent"
        else:
            inventory["local_pair_record"] = "present"
    finally:
        await mux.close()

    if read_lockdown and inventory["local_pair_record"] == "present":
        await inspect_lockdown(usb_devices[0], record, inventory)
    return inventory


async def inspect_lockdown(device, record, inventory):
    service = await ServiceConnection.create_using_usbmux(
        device.serial, LOCKDOWN_PORT, connection_type="USB", usbmux_address=USBMUX
    )
    session_id = None
    try:
        started = await service.send_recv_plist({
            "Label": "MobiCore USB inventory",
            "Request": "StartSession",
            "HostID": record["HostID"],
            "SystemBUID": record["SystemBUID"],
        })
        inventory["trusted_session"] = False
        session_id = started.get("SessionID")
        if not session_id or started.get("Error"):
            return
        if started.get("EnableSessionSSL"):
            with tempfile.TemporaryDirectory(prefix="mobicore-usb-") as directory:
                pem = Path(directory, "client.pem")
                pem.write_bytes(record["HostCertificate"] + b"\n" + record["HostPrivateKey"])
                context = create_ssl_context(str(pem))
            await service.start_tls(context)
        inventory["trusted_session"] = True
        for key in ("ProductType", "ProductVersion"):
            reply = await service.send_recv_plist({
                "Label": "MobiCore USB inventory",
                "Request": "GetValue",
                "Key": key,
            })
            value = reply.get("Value")
            if isinstance(value, str):
                inventory[key] = value
    finally:
        try:
            if session_id and inventory.get("trusted_session"):
                await asyncio.wait_for(service.send_recv_plist({
                    "Label": "MobiCore USB inventory",
                    "Request": "StopSession",
                    "SessionID": session_id,
                }), timeout=1)
        finally:
            await service.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lockdown", action="store_true", help="read model and iOS version using existing pairing")
    args = parser.parse_args()
    try:
        result = asyncio.run(asyncio.wait_for(inspect(args.lockdown), timeout=5))
    except Exception as error:
        print(json.dumps({"error_type": type(error).__name__}))
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
