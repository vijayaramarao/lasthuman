"""Serve only offline, operator-staged bundles. Core never executes Git."""
from pathlib import Path
import re
import LXMF


def handle(msg, allowed, folder=Path("bundles")):
    if not msg.signature_validated or msg.source_hash not in allowed:
        return None
    args = msg.content.split()
    if not args or args[0] != b"/git":
        return None
    entries = {p.stem:p for p in folder.glob("*.bundle")
               if re.fullmatch("[a-z0-9][a-z0-9_-]{0,31}", p.stem)
               and not p.is_symlink() and p.is_file()}
    if args in ([b"/git"], [b"/git", b"list"]):
        names = sorted(entries)
        return ("Bundles: " + (", ".join(names[:8]) or "none") +
                (" …" if len(names)>8 else "") + ". Use /git get NAME"), {}
    if len(args) != 3 or args[1] != b"get":
        return "Use /git list or /git get NAME", {}
    path = entries.get(args[2].decode(errors="replace"))
    if not path:
        return "Bundle not found.", {}
    try:
        with path.open("rb") as stream:
            content = stream.read(262145)
    except OSError:
        return "Bundle unavailable.", {}
    if len(content)>262144 or not content.startswith((b"# v2 git bundle\n", b"# v3 git bundle\n")):
        return "Invalid or oversized bundle.", {}
    return f"{path.name}: {len(content)} bytes", {LXMF.FIELD_FILE_ATTACHMENTS:[[path.name,content]]}
