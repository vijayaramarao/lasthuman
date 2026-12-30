"""Last Human: private LXMF responder."""
import argparse
import json
import os
from pathlib import Path
from watch import Watch
from console import Console
import urllib.request
import LXMF
import RNS


def generate(prompt, model):
    payload = dict(model=model, prompt=prompt, stream=False,
                   options={"num_predict": 80})
    request = urllib.request.Request("http://127.0.0.1:11434/api/generate",
                                     json.dumps(payload).encode(),
                                     {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)["response"].strip()


def answer(message, allowed, model):
    if not message.signature_validated or message.source_hash not in allowed:
        return None
    if len(message.content) > 1024:
        return "Limit: 1024 bytes."
    prompt = message.content.decode(errors="replace").strip()
    if prompt == "/ping":
        return "Last Human online."
    if not prompt or not model:
        return "Send /ping to check connectivity."
    try:
        result = generate(prompt, model)
        return result.encode()[:320].decode(errors="ignore") or "No answer."
    except (OSError, ValueError, KeyError, AttributeError):
        return "Local model unavailable."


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
    watch = Watch(network, local.hash.hex())
    server = watch.server(args.port)

    def send(identity, body):
        peer = RNS.Destination(identity, RNS.Destination.OUT, RNS.Destination.SINGLE,
                               "lxmf", "delivery")
        reply = LXMF.LXMessage(peer, local, body, desired_method=LXMF.LXMessage.DIRECT)
        reply.register_delivery_callback(lambda _: watch.record("Delivered"))
        reply.register_failed_callback(lambda _: watch.record("Failed"))
        router.handle_outbound(reply)

    console = Console(state, args.allow, send)
    server.console = console

    def receive(message):
        allowed = console.allowed
        watch.record("Accepted" if message.signature_validated and message.source_hash in allowed else "Rejected")
        body = answer(message, allowed, args.model)
        if body and message.source_hash in console.allowed:
            send(message.source.identity, body)

    router.register_delivery_callback(receive)
    print("Last Human:", local.hash.hex(), flush=True)
    router.announce(local.hash)
    print(f"Watch: http://127.0.0.1:{server.server_port}", flush=True)
    with server:
        server.serve_forever()


if __name__ == "__main__":
    main()
