"""Last Human: private LXMF responder."""
import argparse
import drop
import lab
import monitor
import home
import lhgit
import rescue
from fieldnotes import search
import http.client
import socket
import shutil
import time
import threading
import json
import os
from pathlib import Path
from watch import map_bytes, Watch, radio_status, aprs_status
from console import Console
import urllib.request
import LXMF
import RNS


START = time.monotonic()
BUSY = threading.Lock()
HELP = "/ping /daily /history /aprs /git /home /rescue /lab /radio /status /storage /network /uptime /help /ask <question> /forget /drop /files /library /find <words>"


class Memory:
    def __init__(self):
        self.sessions = {}

    def history(self, peer):
        now = time.monotonic()
        self.sessions = {p: v for p, v in self.sessions.items() if now - v[0] < 900}
        return self.sessions.get(peer, (0, []))[1]

    def save(self, peer, prompt, reply):
        turns = self.history(peer) + [dict(role="user", content=prompt),
                                      dict(role="assistant", content=reply)]
        self.sessions[peer] = (time.monotonic(), turns[-4:])


def generate(prompt, model, history=()):
    if model.startswith("unix:"):
        payload = dict(messages=[
            dict(role="system", content="Answer briefly in under 45 words. You have no tools or live data."),
            *history, dict(role="user", content=prompt)], max_tokens=80, temperature=0.2)
        conn = http.client.HTTPConnection("localhost", timeout=90)
        try:
            conn.sock = socket.socket(socket.AF_UNIX)
            conn.sock.settimeout(90)
            conn.sock.connect(model[5:])
            conn.request("POST", "/v1/chat/completions", json.dumps(payload),
                         {"Content-Type": "application/json"})
            response = conn.getresponse()
            if response.status != 200:
                raise OSError("Inference unavailable")
            return json.load(response)["choices"][0]["message"]["content"].strip()
        finally:
            conn.close()
    payload = dict(model=model, prompt=prompt, stream=False,
                   options={"num_predict": 80})
    request = urllib.request.Request("http://127.0.0.1:11434/api/generate",
                                     json.dumps(payload).encode(),
                                     {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)["response"].strip()


def answer(message, allowed, model, watch=None, memory=None):
    if not message.signature_validated or message.source_hash not in allowed:
        return None
    if len(message.content) > 1024:
        return "Limit: 1024 bytes."
    prompt = message.content.decode(errors="replace").strip()
    if prompt == "/library" or prompt == "/find" or prompt.startswith("/find "):
        return search(prompt.partition(" ")[2])
    if prompt == "/forget":
        if not BUSY.acquire(blocking=False):
            return "AI busy. Retry /forget shortly."
        try:
            if memory:
                memory.sessions.pop(message.source_hash, None)
            return "Core chat context cleared."
        finally:
            BUSY.release()
    if prompt == "/lab" or prompt.startswith("/lab "):
        return lab.command(prompt, lambda q: infer("Reply in one sentence under 18 words: " + q, model, None, message.source_hash) if model else "AI disabled.")
    if prompt == "/home" or prompt.startswith("/home "):
        return home.summary(prompt)
    if prompt in ("/daily", "/daily off", "/daily on"):
        return monitor.settings(message.source_hash, prompt)
    if prompt == "/history":
        return monitor.summary()
    if prompt in ("/aprs stations", "/aprs types", "/aprs history"):
        return aprs_status(prompt.split()[1])
    if prompt in ("/aprs", "/aprs wx"):
        return aprs_status(prompt.endswith(" wx"))
    if prompt == "/radio":
        return radio_status()
    if prompt == "/ping":
        return "Last Human online."
    if prompt == "/uptime":
        return f"Core uptime: {int(time.monotonic()-START)} seconds."
    if prompt == "/storage":
        disk = shutil.disk_usage(".")
        return f"Core volume: {disk.free/2**30:.1f} GiB free of {disk.total/2**30:.1f} GiB."
    if prompt == "/status":
        load = os.getloadavg()[0]
        return f"Core online. 1 min load: {load:.2f}. AI configured: {bool(model)}."
    if prompt == "/network" and watch:
        stats = watch.snapshot()
        up = sum(bool(i["status"]) for i in stats["interfaces"])
        return f"Interfaces up: {up}. Known paths: {stats['paths']}."
    if prompt == "/ask":
        return "Usage: /ask <question>"
    if prompt.startswith("/ask "):
        prompt = prompt[5:].strip()
    elif prompt.startswith("/"):
        return HELP
    if not prompt or not model:
        return HELP if model else "AI disabled. " + HELP
    return infer(prompt, model, memory, message.source_hash)


def infer(prompt, model, memory, peer):
    if not BUSY.acquire(blocking=False):
        return "AI busy. Try again shortly."
    try:
        remember = memory is not None and model.startswith("unix:")
        history = memory.history(peer) if remember else []
        result = generate(prompt, model, history) if history else generate(prompt, model)
        reply = result.encode()[:320].decode(errors="ignore")
        if remember and reply:
            memory.save(peer, prompt, reply)
        return reply or "No answer."
    except (OSError, ValueError, KeyError, AttributeError, IndexError, TypeError, http.client.HTTPException):
        return "Local model unavailable."
    finally:
        BUSY.release()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--allow", default=[], type=bytes.fromhex, action="append")
    parser.add_argument("--model")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--config", help="Reticulum configuration directory")
    args = parser.parse_args()
    if any(len(addr) != 16 for addr in args.allow):
        parser.error("Expected 32 hexadecimal digits per LXMF address")
    os.umask(0o077)
    state = Path(".state")
    state.mkdir(exist_ok=True)
    network = RNS.Reticulum(configdir=args.config)
    key = str(state / "identity")
    if os.path.exists(key):
        identity = RNS.Identity.from_file(key)
        if not identity:
            raise RuntimeError("Cannot load existing identity")
    else:
        identity = RNS.Identity()
        identity.to_file(key)
    router = LXMF.LXMRouter(storagepath=str(state))
    local = router.register_delivery_identity(identity, display_name="Last Human")
    if Path("/run/lh-relay").is_file():
        router.set_message_storage_limit(megabytes=32)
        router.enable_propagation()
    watch = Watch(network, local.hash.hex())
    server = watch.server(args.port)

    def send(identity, body, fields=None):
        peer = RNS.Destination(identity, RNS.Destination.OUT, RNS.Destination.SINGLE,
                               "lxmf", "delivery")
        reply = LXMF.LXMessage(peer, local, body, fields=fields or {}, desired_method=LXMF.LXMessage.DIRECT)
        reply.register_delivery_callback(lambda _: watch.record("Delivered"))
        reply.register_failed_callback(lambda _: watch.record("Failed"))
        router.handle_outbound(reply)

    console = Console(state, args.allow, send)
    server.console = console

    memory = Memory()

    def receive(message):
        allowed = console.allowed
        watch.record("Accepted" if message.signature_validated and message.source_hash in allowed else "Rejected")
        if message.signature_validated and message.source_hash in allowed and message.content.strip() in (b"/aprs map", b"/aprs map 1h", b"/aprs map 6h", b"/aprs map 24h"):
            hours = {b"6h":"6", b"24h":"24"}.get(message.content.strip().split()[-1],"1")
            image = map_bytes("" if hours=="1" else hours)
            if image:
                send(message.source.identity, f"APRS · last {hours}h · approximate reported areas",
                     {LXMF.FIELD_IMAGE: ["webp", image]})
            else:
                send(message.source.identity, "No fresh APRS map available.")
            return
        result = drop.handle(message, allowed, state / "drop.sqlite")
        if result is None:
            result = lhgit.handle(message, allowed)
        if result is None:
            board = rescue.handle(message, allowed, state / "rescue.sqlite")
            if board:
                result = board, {}
        if result is None:
            result = answer(message, allowed, args.model, watch, memory), {}
        body, fields = result
        if body and message.source_hash in console.allowed:
            send(message.source.identity, body, fields)

    def alert(peer, text):
        if peer not in console.allowed:
            return False
        identity = RNS.Identity.recall(peer)
        if not identity or not RNS.Transport.has_path(peer):
            return False
        send(identity, text)
        return True

    threading.Thread(target=monitor.run, args=(alert,), daemon=True).start()

    router.register_delivery_callback(receive)
    print("Last Human:", local.hash.hex(), flush=True)
    router.announce(local.hash)
    print(f"Watch: http://127.0.0.1:{server.server_port}", flush=True)
    with server:
        server.serve_forever()


if __name__ == "__main__":
    main()
