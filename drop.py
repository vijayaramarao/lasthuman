"""Private, bounded LXMF file shelf. Never interpret files or use names as paths."""
from contextlib import closing
import hashlib
import re
import sqlite3

import LXMF

FIELD = LXMF.FIELD_FILE_ATTACHMENTS
LIMIT = 256 * 1024
GUIDE = "Attach one image or file (max 256 KiB). /files lists your files. /get ID returns a copy. /delete ID removes it."


def handle(message, allowed, database):
    owner = message.source_hash
    if not message.signature_validated or owner not in allowed:
        return None
    items = message.fields.get(FIELD)
    if LXMF.FIELD_IMAGE in message.fields:
        image = message.fields[LXMF.FIELD_IMAGE]
        if FIELD in message.fields or not (isinstance(image, list) and len(image) == 2
                and image[0] == "webp" and isinstance(image[1], bytes)
                and image[1][:4] == b"RIFF" and image[1][8:12] == b"WEBP"):
            return "Send one Sideband image or attach it as a file.", {}
        items = [["image.webp", image[1]]]
    text = message.content[:1025].decode(errors="replace").strip()
    command, _, key = text.partition(" ")
    if items is None and len(message.content) > 1024:
        return None
    if items is None and command not in ("/drop", "/files", "/get", "/delete"):
        return None
    try:
        with closing(sqlite3.connect(database)) as db, db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("""CREATE TABLE IF NOT EXISTS files (
                owner BLOB, id TEXT, name TEXT, data BLOB, PRIMARY KEY(owner,id))""")
            if items is not None:
                if not (isinstance(items, list) and len(items) == 1 and
                        isinstance(items[0], list) and len(items[0]) == 2):
                    return GUIDE, {}
                name, data = items[0]
                if not isinstance(data, bytes) or not 0 < len(data) <= LIMIT:
                    return GUIDE, {}
                if not isinstance(name, str) or not re.fullmatch(r"[\w][\w .()-]{0,63}", name):
                    return "Rename using letters, digits, spaces, dots or dashes (max 64 characters).", {}
                file_id = hashlib.sha256(data).hexdigest()[:16]
                if db.execute("SELECT 1 FROM files WHERE owner=? AND id=?", (owner, file_id)).fetchone():
                    return f"Already saved. /get {file_id}", {}
                if db.execute("SELECT count(*) FROM files WHERE owner=?", (owner,)).fetchone()[0] >= 5:
                    return "Five files saved. Use /files then /delete ID to make room.", {}
                db.execute("INSERT INTO files VALUES (?,?,?,?)", (owner, file_id, name, data))
                return f"Saved {len(data)} bytes. /get {file_id}", {}
            if command == "/files":
                rows = db.execute("SELECT id,name,length(data) FROM files WHERE owner=? ORDER BY rowid DESC", (owner,))
                return "\n".join(f"{i} {n[:20]} ({size} B)" for i, n, size in rows) or "No files. " + GUIDE, {}
            if command == "/drop" or not re.fullmatch("[0-9a-f]{16}", key):
                return GUIDE, {}
            row = db.execute("SELECT name,data FROM files WHERE owner=? AND id=?", (owner, key)).fetchone()
            if not row:
                return "File not found.", {}
            if command == "/delete":
                db.execute("DELETE FROM files WHERE owner=? AND id=?", (owner, key))
                return "Removed from Drop.", {}
            return f"File {key}", {FIELD: [list(row)]}
    except sqlite3.Error:
        return "Drop storage unavailable.", {}
