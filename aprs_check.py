"""Synthetic KISS stream, no live receiver required."""
import socket
from pathlib import Path
from tempfile import TemporaryDirectory
from aprs_rx import monitor
from watch import aprs_status
from unittest.mock import patch

def address(name,last):
    return bytes(ord(c)<<1 for c in name.ljust(6)) + bytes([96+last])

frame = b'\xc0\x00'+address("APRS",0)+address("TEST",1)+b'\x03\xf0!4903.50N/07201.75W_220/004g005t077r000p000P000h65b10132\xc0'
with TemporaryDirectory() as folder:
    path = Path(folder)/"test.json"
    rx,tx=socket.socketpair()
    with rx,tx:
        tx.sendall(b'\xc0\x00bad\xc0'+frame)
        tx.shutdown(socket.SHUT_WR)
        monitor(rx,path)
        assert rx.fileno()>=0
    assert "TEST" not in path.read_text() and "4903" not in path.read_text()
    with patch("builtins.open",return_value=path.open()):
        result=aprs_status(True)
        print(result)
        assert "25.0 C" in result and "65.0% RH" in result
    import json
    stats = json.loads(path.read_text())
    assert stats["stations"] == 1 and stats["types"] == {"weather":1}
    assert json.loads((path.parent/"weather.json").read_text()) == [stats["weather"]]

import atlas
for hours, count in [(1,1),(6,2),(24,3)]:
    grid = atlas.window({"10,8":[[99999,True],[95000,False],[60000,False]]},100000,hours)
    assert grid["10,8"] == (count,True)
