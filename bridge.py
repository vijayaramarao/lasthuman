"""USB observer. Only a local configuration request can leave this process."""
import json
from pathlib import Path
import time
import serial
from google.protobuf.message import DecodeError
from meshtastic.protobuf import mesh_pb2 as mesh

MAGIC = b"\x94\xc3"
REQUEST = mesh.ToRadio(want_config_id=1234).SerializeToString()


def frames(buf):
    while True:
        start = buf.find(MAGIC)
        if start < 0:
            del buf[:-1]
            return
        del buf[:start]
        if len(buf) < 4:
            return
        size = int.from_bytes(buf[2:4], "big")
        if not 0 < size <= 512:
            del buf[0]
            continue
        if len(buf) < size + 4:
            return
        payload = bytes(buf[4:4+size])
        del buf[:4+size]
        try:
            yield mesh.FromRadio.FromString(payload)
        except DecodeError:
            continue


def observe(port, output):
    port.write(MAGIC + len(REQUEST).to_bytes(2, "big") + REQUEST)
    buf = bytearray()
    own = None
    known = set()
    recent = {}
    stats = dict(packets=0, ready=False)
    started = time.monotonic()
    while True:
        buf.extend(port.read(1024))
        for msg in frames(buf):
            if msg.HasField("my_info"):
                own = msg.my_info.my_node_num
            if msg.HasField("node_info"):
                known.add(msg.node_info.num)
            if msg.HasField("metadata"):
                stats["firmware"] = msg.metadata.firmware_version[:40]
            if msg.config.HasField("lora"):
                radio = msg.config.lora
                for field in ("region", "modem_preset"):
                    enum = radio.DESCRIPTOR.fields_by_name[field].enum_type
                    item = enum.values_by_number.get(getattr(radio, field))
                    stats[field] = item.name if item else "unknown"
            if msg.config_complete_id == 1234:
                stats["ready"] = True
            if msg.rebooted and stats["ready"]:
                return
            if msg.HasField("packet"):
                p = msg.packet
                sender = getattr(p, "from")
                if sender and sender != own and not p.via_mqtt and p.rx_rssi < 0:
                    recent[sender] = time.monotonic()
                    stats.update(packets=stats["packets"]+1, last_rssi=p.rx_rssi,
                                 last_rx=int(time.time()))
        if not stats["ready"] and time.monotonic()-started > 30:
            return
        recent = {k:v for k,v in recent.items() if time.monotonic()-v < 900}
        stats.update(updated=int(time.time()), cached=len(known-{own}), heard_15m=len(recent))
        tmp = output.with_suffix(".tmp")
        tmp.write_text(json.dumps(stats))
        tmp.replace(output)


if __name__ == "__main__":
    with serial.Serial("/dev/radio", 115200, timeout=2, exclusive=True) as port:
        observe(port, Path("/out/status.json"))
