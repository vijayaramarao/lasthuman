import monitor
import subprocess
import re
from pathlib import Path
"""Loopback-only, read-only operational dashboard."""
from collections import Counter, deque
from html import escape
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import time


class Watch:
    def __init__(self, network, address):
        self.network = network
        self.address = address
        self.lock = threading.Lock()
        self.counts = Counter()
        self.events = deque(maxlen=20)

    def record(self, event):
        with self.lock:
            self.counts[event] += 1
            self.events.appendleft(time.strftime("%H:%M:%S AEST", time.gmtime(time.time()+36000)) + "   " + event)

    def snapshot(self):
        stats = self.network.get_interface_stats()
        interfaces = [{k: row[k] for k in ("name", "status", "rxb", "txb")}
                      for row in stats["interfaces"]]
        paths = len(self.network.get_path_table())
        with self.lock:
            return dict(stations=aprs_status("stations"), types=aprs_status("types"), weather=aprs_status("history"), history=monitor.summary(), aprs=aprs_status(), radio=radio_status(), address=self.address, paths=paths, interfaces=interfaces,
                        counts=dict(self.counts), events=list(self.events))

    def server(self, port):
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def do_POST(self):
                self.server.console.handle(self)

            def do_GET(self):
                if self.headers.get("Host") not in (
                        f"127.0.0.1:{self.server.server_port}", f"localhost:{self.server.server_port}"):
                    return self.send_error(403)
                if self.path == "/address.png":
                    address = self.server.watch.address
                    if not re.fullmatch("[0-9a-f]{32}", address):
                        return self.send_error(503)
                    try:
                        body = subprocess.check_output(
                            ["/usr/bin/qrencode", "-s", "6", "-o", "-", address], timeout=3)
                    except (OSError, subprocess.SubprocessError):
                        return self.send_error(503)
                    self.send_response(200)
                    self.send_header("Content-Type", "image/png")
                    self.send_header("Cache-Control", "no-store")
                    self.send_header("Cross-Origin-Resource-Policy", "same-origin")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return
                assets = {"/mark.svg":"image/svg+xml", "/ridge.webp":"image/webp",
                          "/text.woff2":"font/woff2", "/title.woff2":"font/woff2",
                          "/field.css":"text/css"}
                if self.path in assets or self.path in ("/desk", "/call", "/START-HERE"):
                    page = Path(__file__).with_name(self.path[1:] + ("" if self.path in assets else ".html"))
                    if not page.is_file():
                        return self.send_error(404)
                    body = page.read_bytes()
                    self.send_response(200)
                    self.send_header("Content-Type", assets.get(self.path,"text/html; charset=utf-8"))
                    self.send_header("Content-Security-Policy", "default-src 'self'; script-src 'unsafe-inline'; style-src 'self' 'unsafe-inline'; frame-ancestors 'none'")
                    self.send_header("Content-Length", str(len(body)))
                    self.end_headers()
                    self.wfile.write(body)
                    return
                if self.path in ("/map.webp","/map6.webp","/map24.webp"):
                    image = map_bytes(self.path[4:-5])
                    if not image:
                        return self.send_error(404)
                    self.send_response(200)
                    self.send_header("Content-Type","image/webp")
                    self.send_header("Cache-Control","no-store")
                    self.send_header("Content-Length",str(len(image)))
                    self.end_headers()
                    self.wfile.write(image)
                    return
                console = self.path.partition("?")[0] == "/console"
                if not console and self.path not in ("/", "/status"):
                    return self.send_error(404)
                try:
                    data = self.server.watch.snapshot()
                except Exception:
                    return self.send_error(503, "Reticulum statistics unavailable")
                html = self.path != "/status"
                body = self.server.console.page(self.path).encode() if console else (render(data) if html else json.dumps(data)).encode()
                if html and Path(__file__).with_name("field.css").is_file():
                    body = body.replace(b"</style>", b'</style><link rel="stylesheet" href="/field.css"><nav><a href="/desk"><img src="/mark.svg" width="34" alt="">LAST HUMAN OS</a><span>RETICULUM &nbsp; / &nbsp; FIELD STATION</span></nav>', 1)
                self.send_response(200)
                self.send_header("Content-Type", ("text/html" if html else "application/json") + "; charset=utf-8")
                self.send_header("Content-Security-Policy", "default-src 'none'; style-src 'self' 'unsafe-inline'; font-src 'self'; img-src 'self'; frame-ancestors 'none'")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
        server.watch = self
        return server


def render(data):
    rows = "".join(f"<tr><td>{escape(i['name'])}</td><td>{'Up' if i['status'] else 'Down'}</td>"
                   f"<td>{i['rxb']:,}</td><td>{i['txb']:,}</td></tr>" for i in data["interfaces"])
    cards = "".join(f"<section>{key}<strong>{data['counts'].get(key,0)}</strong></section>"
                    for key in ("Accepted", "Rejected", "Delivered", "Failed"))
    events = escape("\n".join(data["events"]) or "Waiting for activity")
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta http-equiv="refresh" content="5">
<title>Last Human / Watch</title><style>
body{{background:#121412;color:#f4f1e7;margin:6vh auto;padding:0 5%;max-width:900px;font:16px system-ui}}
header,strong{{color:#ff843f}}header,code,pre{{font:14px monospace;line-height:1.8;overflow-wrap:anywhere}}
main{{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:8px;margin:2rem 0}}
section,pre{{background:#202421;padding:18px}}strong{{display:block;font-size:2rem}}
table{{width:100%;text-align:left;overflow-wrap:anywhere}}td,th{{padding:9px 2px;border-bottom:1px solid #454942}}
</style><header>LAST HUMAN / WATCH · LOCAL · 5s REFRESH</header>
<a style="color:#ff843f" href="/console">Peer console</a><h1>Node activity</h1><code>{escape(data['address'])}</code>
<main>{cards}</main><h2>Interfaces</h2>{data['paths']} known paths
<table><tr><th>Link</th><th>State</th><th>RX bytes</th><th>TX bytes</th></tr>
{rows or '<tr><td colspan="4">No interfaces configured</td></tr>'}</table>
<h2>Radio · USB monitor</h2><p>{escape(data["radio"])}</p><h2>APRS · Receive only</h2><p>{escape(data["aprs"])}</p>
<p>{escape(data["stations"])}</p><p>{escape(data["types"])}</p><pre>{escape(data["weather"])}</pre><p>{escape(data["history"])}</p><a style="color:#ff843f" href="/map.webp">Map 1h</a> · <a style="color:#ff843f" href="/map6.webp">6h</a> · <a style="color:#ff843f" href="/map24.webp">24h</a><h2>Recent events</h2><pre>{events}</pre></html>"""


def radio_status():
    try:
        with open("radio/status.json") as stream:
            data = json.load(stream)
        if not data["ready"] or not 0 <= time.time()-data["updated"] < 12:
            return "Radio observer offline or starting."
        signal = f" Last RSSI {data['last_rssi']} dBm." if "last_rssi" in data else ""
        return (f"Meshtastic {data['firmware']} · {data['region']} {data['modem_preset']}. "
                f"Cached: {data['cached']}. Heard (15 min): {data['heard_15m']}. "
                f"RX packets: {data['packets']}." + signal)
    except (OSError, ValueError, KeyError, TypeError):
        return "Radio observer unavailable."


def aprs_status(weather=False):
    if weather == "history":
        rows = monitor.load(Path("aprs/weather.json"))
        return "Latest APRS weather (unverified):\n" + "\n".join(rows[:3]) if rows else "No weather readings saved."
    try:
        with open("aprs/status.json") as stream:
            data = json.load(stream)
        if 0 <= time.time()-data["updated"] < 12:
            if weather == "stations":
                return f"APRS: {data.get('stations',0)} distinct source IDs in 15 min. Relays possible."
            if weather == "types":
                return "Session packets: " + (", ".join(f"{k}: {v}" for k,v in sorted(data.get("types",{}).items())) or "none yet.")
            if weather:
                return "Last APRS weather: " + (data["weather"] or "none received this session.")
            return f"APRS receive only. Dire Wolf connected. Decoded this session: {data['count']}. /aprs map | stations | types | wx | history"
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return "APRS receiver offline. Waiting for Dire Wolf."


def map_bytes(suffix=""):
    path = Path(f"aprs/map{suffix}.webp")
    try:
        if time.time()-path.stat().st_mtime < 125:
            return path.read_bytes()
    except OSError:
        pass
