"""Small, operator-curated offline reference shelf."""
from pathlib import Path
import re

GUIDES = {
    "wifi": "Wi-Fi without internet: keep the router and access point powered. Connect both devices to the same LAN. Guest isolation can block discovery. Check Sideband Connectivity, announce again, then send /ping.",
    "power": "Power outage: keep the access point, switch and server on backup power. Estimate runtime in hours as usable battery Wh divided by load W. Allow for conversion losses. Shut the server down cleanly before the battery runs out.",
    "delivery": "LXMF delivery: queued means the sender is waiting. Delivered means the destination acknowledged the message, not that a person read it. If a message stalls, check /network and announce from Sideband.",
    "privacy": "Share your LXMF address, not your identity backup. Anyone with your private key can impersonate you. Keep an encrypted backup offline. /forget clears Core chat context, not Sideband's copy.",
}


def search(query, folder=Path("library")):
    notes = dict(GUIDES)
    if folder.is_dir():
        for path in sorted(folder.glob("*"))[:100]:
            if path.is_symlink() or path.suffix.lower() not in (".md", ".txt"):
                continue
            try:
                if path.is_file():
                    with path.open("rb") as source:
                        notes[path.name] = source.read(65536).decode(errors="replace")
            except OSError:
                continue
    words = set(re.findall(r"\w+", query.casefold()))
    if not words:
        return ("Topics: " + ", ".join(notes) + ". Try /find wifi").encode()[:320].decode(errors="ignore")
    best = 0
    result = "No match. Try /library."
    for name, text in notes.items():
        for paragraph in text.splitlines():
            line = f"{name}: {paragraph.strip()}"
            score = sum(word in line.casefold() for word in words)
            if score > best:
                best = score
                result = line
    return result.encode()[:320].decode(errors="ignore")
