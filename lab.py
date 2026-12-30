"""Deterministic application-level link simulation. No radio or network I/O."""
from random import Random
from statistics import mean

# Each hop: probability of losing one attempt, base delay in ms.
ROUTES = {
    "clear": [(0, 100)],
    "weak": [(0.45, 350)],
    "relay": [(0.1, 200), (0.2, 400)],
    "slow": [(0, 2000)],
    "outage": [(1, 100)],
}
HELP = "Simulation only: /lab clear | weak | relay | slow | outage | recover [seconds]. /lab ask <question> tests a virtual relay with local AI."


def trial(profile, respond, seed=42, count=20):
    hops = ROUTES[profile]
    rng = Random(seed)
    delays = []
    retries = 0
    replies = []
    for _ in range(count):
        elapsed = 0
        for index, (loss, delay) in enumerate(hops + hops[::-1]):
            if index == len(hops):
                reply = respond()
            for attempt in range(3):
                retries += int(attempt > 0)
                elapsed += delay + rng.randrange(51)
                if rng.random() >= loss:
                    break
                elapsed += 500
            else:
                break
        else:
            delays.append(elapsed)
            replies.append(reply)
    return delays, retries, replies


def compact(text):
    if len(text.encode()) <= 160:
        return text
    prefix = text.encode()[:157].decode(errors="ignore")
    if not text[len(prefix)].isspace():
        prefix = prefix.rpartition(" ")[0] or prefix
    return prefix.rstrip() + "…"


def command(prompt, ask):
    arg = prompt.partition(" ")[2].strip()
    if arg.split()[:1] == ["recover"]:
        parts = arg.split()
        if len(parts) == 1:
            parts.append("30")
        if len(parts) != 2 or not parts[1].isascii() or not parts[1].isdigit() or len(parts[1]) > 3 or int(parts[1]) > 120:
            return "Use /lab recover [0-120 seconds]."
        seconds = int(parts[1])
        delivered, expired, duplicates = recover(seconds)
        return (f"Simulation: {seconds}s outage, 30s expiry. "
                f"{len(delivered)}/10 delivered, {len(expired)} expired. "
                f"Duplicates blocked: {duplicates}.")
    if arg.startswith("ask "):
        question = arg[4:].strip()
        if len(question.encode()) > 155:
            return "Simulation: limit the question to 155 bytes."
        _, _, replies = trial("relay", lambda: ask(question), count=1)
        if not replies:
            return "Simulation: reply lost."
        return "Simulated relay: " + compact(replies[0])
    if arg not in ROUTES:
        return HELP
    delays, retries, _ = trial(arg, lambda: "pong")
    latency = f"{mean(delays):.0f} ms" if delays else "n/a"
    return (f"Simulation: {arg}, {len(ROUTES[arg])+1} nodes. "
            f"{len(delays)}/20 round trips, {retries} retries. "
            f"Mean successful RTT: {latency}. No RF measurements.")


def recover(seconds, lose_first_ack=True):
    """Relay buffers a message every 5 s. Forward one per second after recovery."""
    pending = []
    delivered = {}
    expired = []
    duplicates = 0
    for now in range(76):
        if now < 50 and now % 5 == 0:
            pending.append(now)
        while pending and now - pending[0] >= 30:
            old = pending.pop(0)
            if old not in delivered:
                expired.append(old)
        if now < seconds or not pending:
            continue
        message_id = pending[0]
        if message_id in delivered:
            duplicates += 1
        else:
            delivered[message_id] = now
            if lose_first_ack:
                lose_first_ack = False
                continue
        pending.pop(0)
    return delivered, expired, duplicates
