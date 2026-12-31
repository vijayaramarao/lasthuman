"""Local counter deltas, not RF measurements. Never store packet contents."""
import json
import time
from pathlib import Path

HISTORY = Path(".state/observations.json")


def load(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def timestamp(t):
    return time.strftime("%d %b %H:%M:%S UTC", time.gmtime(t))


def sample(root=Path("."), now=None):
    now = int(time.time()) if now is None else now
    path = root/HISTORY
    state = load(path)
    before = json.dumps(state)
    for name, key in (("aprs","count"), ("radio","packets")):
        data = load(root/name/"status.json")
        if not 0 <= now-data.get("updated",0) < 12 or key not in data:
            continue
        entry = state.setdefault(name, {"total":0, "recent":[]})
        current = data[key]
        previous = entry.get("counter",0)
        delta = current-previous if current>=previous else current
        entry["counter"] = current
        if delta:
            entry["total"] += delta
            entry.setdefault("first",now)
            entry["recent"] = [[now,delta]] + entry["recent"][:99]
            if name=="radio" and "last_rssi" in data:
                rssi = data["last_rssi"]
                entry["last"] = rssi
                entry["min"] = min(entry.get("min",rssi),rssi)
                entry["max"] = max(entry.get("max",rssi),rssi)
    if json.dumps(state)!=before:
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(state))
        tmp.replace(path)
    return state


def summary(path=HISTORY):
    data = load(path)
    lines = []
    for key,label in (("aprs","APRS"),("radio","Mesh")):
        entry = data.get(key,{})
        recent = entry.get("recent",[])
        last = timestamp(recent[0][0]) if recent else "none"
        lines.append(f"{label}: {entry.get('total',0)} observed. Last: {last}.")
        if "last" in entry:
            lines.append(f"Mesh RSSI: {entry['last']} dBm ({entry['min']} to {entry['max']}).")
    return " ".join(lines)


def notify(state, deliver, folder=Path(".state")):
    first = state.get("aprs",{}).get("first")
    target = folder/"alert-peer"
    done = folder/"alert-sent"
    if not first or not target.exists() or done.exists():
        return
    peer = bytes.fromhex(target.read_text().strip())
    if deliver(peer, "Last Human: first APRS decode observed at "+timestamp(first)+". Check /aprs or /aprs wx."):
        done.touch(mode=0o600)


def run(deliver):
    while True:
        try:
            notify(sample(), deliver)
        except Exception as error:
            print("Radio monitor:",type(error).__name__,flush=True)
        time.sleep(5)
