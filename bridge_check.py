"""Run with python bridge_check.py in the optional Meshtastic environment."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from bridge import mesh, MAGIC, observe


class Fixture:
    def write(self, data):
        assert data.startswith(MAGIC)
        msg = mesh.ToRadio.FromString(data[4:])
        assert msg == mesh.ToRadio(want_config_id=1234)

    def read(self, size):
        return next(self.chunks)


packet = mesh.FromRadio()
setattr(packet.packet, "from", 99)
packet.packet.rx_rssi = -91
packet.packet.decoded.payload = b"not-for-logs"
payload = packet.SerializeToString()
frame = MAGIC + len(payload).to_bytes(2, "big") + payload
port = Fixture()
port.chunks = iter([b"noise"+frame[:1], frame[1:6], frame[6:]+frame])
with TemporaryDirectory() as folder:
    output = Path(folder)/"summary"
    try:
        observe(port, output)
    except StopIteration:
        pass
    result = json.loads(output.read_text())
    assert result["packets"] == 2 and result["heard_15m"] == 1
    assert result["last_rssi"] == -91 and "not-for-logs" not in output.read_text()
