#!/usr/bin/env python3
"""Send the official SR16 CALLING nudge (BLE 0x040A controlCallRemindJL)."""
import argparse
import asyncio
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from send_text import WRITE_UUID, NOTIFY_UUID, pack_frame
from bleak import BleakClient, BleakScanner
from bleak.backends.device import BLEDevice
from bleak.backends.corebluetooth.CentralManagerDelegate import CentralManagerDelegate
from CoreBluetooth import CBUUID
from Foundation import NSArray, NSUUID

ADDRESS = "04F06F3C-9800-E885-074E-27F1F16EB958"
MAC = "38-00-00-00-2c-c9"
acks = []

def on_notify(char, data):
    hx = bytes(data).hex()
    acks.append(hx)
    print(f"notify {hx}", flush=True)

def frame_call_remind(name: str, number: str = "1") -> bytes:
    app_id = b"com.android.mobilephone"
    name_b = name.encode("utf-8")
    num_b = number.encode("utf-8")
    data = bytearray(len(name_b) + 103)
    data[0] = 0x01
    data[1] = 0xEA
    data[2:7] = b"\x01\x01\x01\x01\x01"
    data[7:7 + min(32, len(app_id))] = app_id[:32]
    data[39:39 + len(name_b)] = name_b
    data[71:71 + len(num_b)] = num_b
    data[103:103 + len(name_b)] = name_b
    inner = (0x040A).to_bytes(2, "big") + b"\x00" + bytes(data)
    return pack_frame(inner)

async def write(client, frame, label):
    print(f"write {label}: {frame.hex()}", flush=True)
    before = len(acks)
    await client.write_gatt_char(WRITE_UUID, frame, response=False)
    for _ in range(25):
        await asyncio.sleep(0.2)
        if len(acks) > before:
            return True
    print("no notify ACK", flush=True)
    return False

async def find_device():
    manager = CentralManagerDelegate()
    await manager.wait_until_ready()
    services = NSArray.arrayWithArray_([
        CBUUID.UUIDWithString_("0000A00A-0000-1000-8000-00805F9B34FB"),
        CBUUID.UUIDWithString_("1812"),
        CBUUID.UUIDWithString_("180D"),
    ])
    connected = manager.central_manager.retrieveConnectedPeripheralsWithServices_(services)
    chosen = None
    if connected:
        for p in connected:
            ident = str(p.identifier().UUIDString())
            name = p.name()
            if ident.upper() == ADDRESS or (name or "").upper() == "SR16":
                chosen = p
                break
    if chosen is None:
        ids = NSArray.arrayWithArray_([NSUUID.alloc().initWithUUIDString_(ADDRESS)])
        found = manager.central_manager.retrievePeripheralsWithIdentifiers_(ids)
        if found:
            chosen = found[0]
    if chosen is not None:
        return BLEDevice(str(chosen.identifier().UUIDString()), chosen.name(), (chosen, manager))
    r = subprocess.run(["blueutil", "--disconnect", MAC], capture_output=True, text=True)
    print("blueutil disconnect", r.returncode, flush=True)
    devs = await BleakScanner.discover(timeout=10.0)
    for d in devs:
        name = d.name or ""
        addr = (d.address or "").upper()
        if name.upper() == "SR16" or addr == ADDRESS.upper():
            return d
    return None

async def nudge(kind: str) -> int:
    pulses = 1 if kind == "attention" else 2
    name = "FOCUS" if kind == "attention" else "DONE"
    frame = frame_call_remind(name)
    dev = await find_device()
    if dev is None:
        print("SR16 not found", flush=True)
        return 2
    async with BleakClient(dev, timeout=20.0) as client:
        print(f"connected={client.is_connected} kind={kind} pulses={pulses}", flush=True)
        try:
            await client.start_notify(NOTIFY_UUID, on_notify)
        except Exception as e:
            print(f"notify failed: {e}", flush=True)
        ok = True
        for i in range(pulses):
            if not await write(client, frame, f"0x040A {name} #{i+1}"):
                ok = False
            if i + 1 < pulses:
                await asyncio.sleep(2.0)
        await asyncio.sleep(1.0)
        return 0 if ok else 1

def main():
    p = argparse.ArgumentParser(description="SR16 CALLING nudge")
    p.add_argument("kind", choices=("attention", "done"))
    args = p.parse_args()
    raise SystemExit(asyncio.run(nudge(args.kind)))

if __name__ == "__main__":
    main()
