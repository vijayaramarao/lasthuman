"""Last Human: private LXMF responder."""
import argparse
import json
import os
from pathlib import Path
import threading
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
    parser.add_argument("--allow", required=True, type=bytes.fromhex, action="append")
    parser.add_argument("--model")
    args = parser.parse_args()
    if any(len(addr) != 16 for addr in args.allow):
        parser.error("Expected 32 hexadecimal digits per LXMF address")
    os.umask(0o077)
    state = Path(".state")
    state.mkdir(exist_ok=True)
    RNS.Reticulum()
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

    def receive(message):
        body = answer(message, args.allow, args.model)
        if body:
            peer = RNS.Destination(message.source.identity, RNS.Destination.OUT,
                                   RNS.Destination.SINGLE, "lxmf", "delivery")
            router.handle_outbound(LXMF.LXMessage(peer, local, body,
                                                   desired_method=LXMF.LXMessage.DIRECT))

    router.register_delivery_callback(receive)
    print("Last Human:", local.hash.hex(), flush=True)
    router.announce(local.hash)
    threading.Event().wait()


if __name__ == "__main__":
    main()
