#!/usr/bin/env python3
"""
RWFit / SY01-class ring — send a short LED-matrix string via BLE.

Uses the official showCustomText wire format recovered from
RWFitSDK WeChat miniprogram SDK (rw-ble-sdk.min.js) and Android AAR enums.

  bleKey 0x0614  KeyFlag 0x00
  data   [duration_sec, ascii0..ascii4]  (always 6 bytes, NUL-padded)

Limits (vendor): 1–5 chars of [A-Za-z0-9], duration 1–255 seconds.

UNCERTAIN on your unit until tested:
  - whether init (session/time/function menu) is required first
  - whether isSupportCustomTextDisplay is set in the function menu
  - write-with-response vs without (default: with-response)

Usage:
  pip install bleak
  python send_text.py              # scan + send "FOCUS" for 15s to first A00A device
  python send_text.py --text NOW --duration 20
  python send_text.py --address AA:BB:CC:DD:EE:FF --text DONE1
"""

from __future__ import annotations

import argparse
import asyncio
import re
import sys
from typing import Optional

try:
    from bleak import BleakClient, BleakScanner
    from bleak.backends.characteristic import BleakGATTCharacteristic
    HAS_BLEAK = True
except ImportError:
    HAS_BLEAK = False
    BleakClient = BleakScanner = BleakGATTCharacteristic = None  # type: ignore

SERVICE_UUID = "0000a00a-0000-1000-8000-00805f9b34fb"
WRITE_UUID = "0000b002-0000-1000-8000-00805f9b34fb"
NOTIFY_UUID = "0000b003-0000-1000-8000-00805f9b34fb"

BLE_KEY_CUSTOM_TEXT = 0x0614
KEY_FLAG_UPDATE = 0x00

# Optional modern init keys (see PROTOCOL.md). Off by default.
BLE_KEY_SESSION = 0x0302
BLE_KEY_TIMEZONE = 0x0202
BLE_KEY_TIME = 0x0201
BLE_KEY_FUNCTION_MENU = 0x0263


def crc16_arc(data: bytes) -> int:
    """CRC-16/ARC (poly 0xA001, init 0) — matches RWFit / PulseLoop."""
    crc = 0
    for b in data:
        crc ^= b
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if (crc & 1) else (crc >> 1)
            crc &= 0xFFFF
    return crc


def build_payload(cmd_key: int, key_flag: int, data: bytes = b"") -> bytes:
    return bytes([(cmd_key >> 8) & 0xFF, cmd_key & 0xFF, key_flag & 0xFF]) + data


def pack_frame(payload: bytes, *, ack: bool = False) -> bytes:
    flag = 0x11 if ack else 0x01
    crc = crc16_arc(payload)
    return bytes(
        [
            0xAB,
            flag,
            (len(payload) >> 8) & 0xFF,
            len(payload) & 0xFF,
            (crc >> 8) & 0xFF,
            crc & 0xFF,
        ]
    ) + payload


def custom_text_data(text: str, duration_sec: int) -> bytes:
    t = text[:5]
    if not re.fullmatch(r"[A-Za-z0-9]{1,5}", t):
        raise ValueError("text must be 1–5 English letters or digits (vendor rule)")
    dur = max(1, min(255, int(duration_sec)))
    buf = bytearray(6)
    buf[0] = dur
    for i, ch in enumerate(t):
        buf[i + 1] = ord(ch)
    return bytes(buf)


def frame_custom_text(text: str, duration_sec: int) -> bytes:
    data = custom_text_data(text, duration_sec)
    payload = build_payload(BLE_KEY_CUSTOM_TEXT, KEY_FLAG_UPDATE, data)
    return pack_frame(payload)


def _on_notify(_char: BleakGATTCharacteristic, data: bytearray) -> None:
    print(f"  notify: {bytes(data).hex()}")


async def find_device(timeout: float) -> Optional[str]:
    print(f"Scanning {timeout:.0f}s for service {SERVICE_UUID} …")
    device = await BleakScanner.find_device_by_filter(
        lambda d, ad: (
            SERVICE_UUID in (ad.service_uuids or [])
            or any(u.lower().endswith("a00a") for u in (ad.service_uuids or []))
            or (d.name or "").upper().startswith("SY01")
            or (d.name or "").upper().startswith("RW")
        ),
        timeout=timeout,
    )
    if device:
        print(f"Found {device.name!r} address={device.address}")
        return device.address
    # Fallback: list everything with a name
    print("No A00A/SY01 match; listing nearby devices:")
    devices = await BleakScanner.discover(timeout=timeout)
    for d in devices:
        print(f"  {d.address}  rssi={d.rssi}  name={d.name!r}")
    return None


async def send(
    address: str,
    text: str,
    duration: int,
    *,
    do_init: bool,
    write_without_response: bool,
) -> None:
    frame = frame_custom_text(text, duration)
    print(f"Text={text!r} duration={duration}s")
    print(f"Frame ({len(frame)} bytes): {frame.hex()}")

    async with BleakClient(address, timeout=20.0) as client:
        if not client.is_connected:
            raise RuntimeError("connect failed")
        print("Connected.")

        try:
            await client.start_notify(NOTIFY_UUID, _on_notify)
        except Exception as e:
            print(f"  (notify enable failed: {e} — continuing)")

        async def write(payload: bytes, label: str) -> None:
            print(f"  write {label}: {payload.hex()}")
            await client.write_gatt_char(
                WRITE_UUID, payload, response=not write_without_response
            )

        if do_init:
            # Minimal modern init — UNCERTAIN whether your ring requires this.
            # Timezone: signed quarter-hours; SDK often sends platform byte too.
            # Here we only send a best-effort UTC+8 timezone stub and local clock.
            print("Sending optional init (session / tz / time) …")
            await write(
                pack_frame(build_payload(BLE_KEY_SESSION, KEY_FLAG_UPDATE, b"")),
                "session 0x0302",
            )
            # UNCERTAIN timezone payload layout — many firmwares accept empty/minimal.
            await write(
                pack_frame(build_payload(BLE_KEY_TIMEZONE, KEY_FLAG_UPDATE, bytes([8, 0x01]))),
                "timezone 0x0202 (UNCERTAIN layout)",
            )
            import datetime as _dt

            now = _dt.datetime.now()
            clock = bytes(
                [
                    now.year - 2000,
                    now.month,
                    now.day,
                    now.hour,
                    now.minute,
                    now.second,
                ]
            )
            await write(
                pack_frame(build_payload(BLE_KEY_TIME, KEY_FLAG_UPDATE, clock)),
                "time 0x0201",
            )
            await asyncio.sleep(0.3)

        await write(frame, "showCustomText 0x0614")
        await asyncio.sleep(1.5)
        print("Done. If the matrix stayed blank, see PROTOCOL.md failure modes.")


def main() -> None:
    p = argparse.ArgumentParser(description="RWFit ring showCustomText over BLE")
    p.add_argument("--address", "-a", help="BLE address / identifier")
    p.add_argument("--text", "-t", default="FOCUS", help="1–5 alphanumerics")
    p.add_argument("--duration", "-d", type=int, default=15, help="seconds 1–255")
    p.add_argument("--scan-timeout", type=float, default=8.0)
    p.add_argument(
        "--init",
        action="store_true",
        help="send best-effort session/tz/time before text (UNCERTAIN)",
    )
    p.add_argument(
        "--without-response",
        action="store_true",
        help="GATT write without response (default is with-response)",
    )
    p.add_argument(
        "--print-frame-only",
        action="store_true",
        help="only print hex frame; no BLE",
    )
    args = p.parse_args()

    frame = frame_custom_text(args.text, args.duration)
    if args.print_frame_only:
        print(frame.hex())
        return

    if not HAS_BLEAK:
        print("Install bleak first:  pip install bleak", file=sys.stderr)
        raise SystemExit(1)

    async def runner() -> None:
        addr = args.address or await find_device(args.scan_timeout)
        if not addr:
            raise SystemExit("No device found. Pass --address or bring the ring closer.")
        await send(
            addr,
            args.text,
            args.duration,
            do_init=args.init,
            write_without_response=args.without_response,
        )

    asyncio.run(runner())


if __name__ == "__main__":
    main()
