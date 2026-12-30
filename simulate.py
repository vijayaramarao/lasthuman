"""Offline fixtures only. Never trust a mesh sender number as authentication."""
import sys
from node import generate


def simulate(text, permitted, model=None):
    if not permitted or len(text.encode()) > 160:
        return None
    if text == "/ping":
        return "Last Human online."
    if text.startswith("/ask ") and model:
        return generate(text[5:], model).encode()[:160].decode(errors="ignore")
    return "Use /ping or /ask <question>."


if __name__ == "__main__":
    assert simulate("/ping", False) is None
    assert simulate("/ping", True) == "Last Human online."
    assert simulate("/ask " + "a"*160, True) is None
    if len(sys.argv) > 1:
        reply = simulate("/ask What is the capital of Australia?", True, sys.argv[1])
        assert "Canberra" in reply and len(reply.encode()) <= 160
        print(reply)
