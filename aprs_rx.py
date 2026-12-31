"""Read-only Dire Wolf KISS receiver. Export only counts and weather."""
import json
import socket
import time
from pathlib import Path
import aprslib


def decode(frame):
    if not frame or frame[0] & 15:
        return None
    packet = frame[1:].replace(b'\xdb\xdc', b'\xc0').replace(b'\xdb\xdd', b'\xdb')
    addresses = []
    for _ in range(10):
        if len(packet) < 7:
            return None
        call = bytes(x >> 1 for x in packet[:6]).decode("ascii", "replace").rstrip()
        if not call.isascii() or not call.isalnum():
            return None
        flags = packet[6]
        ssid = (flags >> 1) & 15
        addresses.append(call + (f"-{ssid}" if ssid else ""))
        packet = packet[7:]
        if flags & 1:
            break
    else:
        return None
    if len(addresses)<2 or packet[:2] != b'\x03\xf0':
        return None
    try:
        parsed = aprslib.parse(f"{addresses[1]}>{addresses[0]}:" + packet[2:].decode("latin1"))
    except Exception:
        return None
    wx = parsed.get("weather") or {}
    return ", ".join(f"{wx[k]:.1f}{unit}" for k,unit in
                     (("temperature"," C"),("humidity","% RH"),("pressure"," hPa"))
                     if isinstance(wx.get(k), (float,int)))


def monitor(sock, path):
    sock.settimeout(3)
    count = 0
    weather = ""
    buf = bytearray()
    active = False
    while True:
        try:
            chunk = sock.recv(4096)
            if not chunk:
                return
        except TimeoutError:
            chunk = b""
        for byte in chunk:
            if byte == 192:
                result = decode(buf) if active else None
                if result is not None:
                    count += 1
                    if result:
                        weather = time.strftime("%H:%M UTC ",time.gmtime()) + result
                buf.clear()
                active = True
            elif active:
                if len(buf) >= 1024:
                    active = False
                else:
                    buf.append(byte)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(dict(updated=time.time(), count=count, weather=weather)))
        tmp.replace(path)


if __name__ == "__main__":
    output = Path("/out/status.json")
    while True:
        try:
            with socket.create_connection(("zima-aprs",8001),timeout=5) as sock:
                monitor(sock,output)
        except OSError:
            pass
        output.unlink(missing_ok=True)
        time.sleep(10)
