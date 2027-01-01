"""Pull-only status board. Use signed sender timestamps, not arrival order."""
from contextlib import closing
import math
import sqlite3
import time

TTL = 3600
GUIDE = ("Shared with all approved peers for 1h. /rescue safe | need | clear | list. "
         "No alerts or emergency calls. In Australia call 000 for immediate danger.")


def handle(msg, allowed, path, now=None):
    owner = msg.source_hash
    if not msg.signature_validated or owner not in allowed:
        return None
    args = msg.content.split()
    if not args or args[0] != b"/rescue":
        return None
    if len(args) != 2 or args[1] not in (b"safe", b"need", b"clear", b"list"):
        return GUIDE
    action = args[1].decode()
    now = time.time() if now is None else now
    try:
        with closing(sqlite3.connect(path)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("CREATE TABLE IF NOT EXISTS board (peer BLOB PRIMARY KEY, sent REAL, state TEXT)")
            db.execute("DELETE FROM board WHERE sent <= ?", (now-TTL,))
            if action == "list":
                rows = db.execute("SELECT peer,sent,state FROM board WHERE state != 'clear' AND sent <= ? "
                                  "ORDER BY state, sent DESC", (now+30,))
                lines = []
                for peer, sent, state in rows:
                    if peer in allowed:
                        who = "You" if peer == owner else peer.hex()[:12]
                        status = "NEEDS HELP" if state == "need" else "SAFE"
                        lines.append(f"{who}: {status}, {max(0,int((now-sent)/60))}m ago")
                if not lines:
                    return "No current check-ins. Missing status means unknown."
                return "Self-reported (1h):\n" + "\n".join(lines[:8]) + (
                    f"\n+{len(lines)-8} more" if len(lines)>8 else "")
            sent = msg.timestamp
            if not isinstance(sent, (int, float)) or not math.isfinite(sent) or not now-TTL < sent <= now+30:
                return "Not saved: expired or clock mismatch. Compare station and phone clocks. Correct time and send a fresh check-in."
            updated = db.execute("INSERT INTO board VALUES (?,?,?) ON CONFLICT(peer) DO UPDATE "
                                 "SET sent=excluded.sent,state=excluded.state WHERE excluded.sent>board.sent",
                                 (owner, sent, action))
            if not updated.rowcount:
                return "Ignored duplicate or older update."
            if action == "clear":
                return "Your check-in was removed."
            label = "NEEDS HELP" if action == "need" else "SAFE"
            return f"{label} posted for approved peers. Expires 1h after sending. No alerts sent."
    except sqlite3.Error:
        return "Board unavailable. No update confirmed."
