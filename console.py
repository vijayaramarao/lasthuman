"""Local operator controls. Never accept commands over LXMF."""
import re
import secrets
import threading
from urllib.parse import parse_qs

import RNS


class Console:
    def __init__(self, state, fixed, send):
        self.path = state / "peers"
        self.fixed = frozenset(fixed)
        self.saved = frozenset(bytes.fromhex(x) for x in self.path.read_text().splitlines()) if self.path.exists() else frozenset()
        self.lock = threading.Lock()
        self.send = send
        key = state / "operator"
        if not key.exists():
            key.write_text(secrets.token_hex(24))
        self.token = key.read_bytes().strip()
        if not self.token:
            raise ValueError("Empty operator token")

    @property
    def allowed(self):
        return self.fixed | self.saved

    def handle(self, request):
        host = request.headers.get("Host")
        if request.path != "/console" or host not in (
                f"127.0.0.1:{request.server.server_port}", f"localhost:{request.server.server_port}"):
            return request.send_error(403)
        if request.headers.get("Origin") != "http://" + host:
            return request.send_error(403)
        try:
            size = int(request.headers.get("Content-Length", "0"))
            if not 0 < size <= 8192:
                raise ValueError
            fields = parse_qs(request.rfile.read(size).decode(), max_num_fields=5)
            if not secrets.compare_digest(fields["token"][0].encode(), self.token):
                return request.send_error(403)
            addr = fields["peer"][0].strip().strip("<>")
            if not re.fullmatch("[a-fA-F0-9]{32}", addr):
                raise ValueError
            result = self.action(fields["action"][0], bytes.fromhex(addr), fields.get("body", [""])[0])
        except (KeyError, ValueError):
            return request.send_error(400, "Check address, action and message length")
        request.send_response(303)
        request.send_header("Location", "/console?" + result)
        request.end_headers()

    def action(self, action, addr, body):
        with self.lock:
            if action in ("allow", "remove"):
                if addr in self.fixed:
                    return "fixed"
                updated = self.saved | {addr} if action == "allow" else self.saved - {addr}
                tmp = self.path.with_suffix(".new")
                tmp.write_text("".join(x.hex()+"\n" for x in sorted(updated)))
                tmp.replace(self.path)
                self.saved = updated
                return "saved"
            if action != "send" or not body.strip() or len(body.encode()) > 1024:
                raise ValueError
            if addr not in self.allowed:
                return "denied"
            identity = RNS.Identity.recall(addr)
            if not identity:
                RNS.Transport.request_path(addr)
                return "discover"
            self.send(identity, body)
            return "queued"

    def page(self, path):
        status = {"saved":"Access list saved.", "fixed":"Configured by --allow. Restart without that flag to remove.",
                  "denied":"Allow the peer first.", "discover":"Path requested. Announce on Sideband and retry.",
                  "queued":"Message queued. Check Watch for delivery."}.get(path.partition("?")[2], "")
        peers = "<br>".join(x.hex() for x in sorted(self.allowed)) or "No peers allowed"
        return f"""<!doctype html><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Last Human / Console</title><style>
body{{background:#121412;color:#faf7ea;font:17px system-ui;max-width:640px;margin:6vh auto;padding:0 5%}}
input,textarea,button{{background:#242724;color:inherit;font:inherit;border:1px solid #787973;padding:12px}}
input,textarea{{display:block;width:100%;box-sizing:border-box;margin:6px 0 18px}}
button{{cursor:pointer}}a,strong,button{{color:#ff894a}}code{{overflow-wrap:anywhere}}</style>
<a href="/">← Watch</a><h1>Peer console</h1><strong>{status}</strong>
<h3>Allowed addresses</h3><code>{peers}</code><form method="post" action="/console">
<p>Operator token · .state/operator<input type="password" name="token" autocomplete="off" required></p>
LXMF address<input name="peer" required>
Message · up to 1024 bytes<textarea name="body" rows="4"></textarea>
<button name="action" value="send">Send</button> <button name="action" value="allow">Allow</button>
<button name="action" value="remove">Remove</button></form>"""
