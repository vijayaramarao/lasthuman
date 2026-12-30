"""Read-only Linux host metrics; no device identifiers or network probes."""
from pathlib import Path
import shutil


def read(path):
    try:
        return path.read_text().strip()
    except (OSError, UnicodeError):
        return ""


def summary(command, root=Path("/")):
    if command == "/home network":
        link = read(root/"sys/class/net/eth0/operstate") or "unknown"
        table = read(root/"proc/net/arp")
        count = sum(len(parts) == 6 and parts[2] == "0x2" and parts[-1] == "eth0"
                    for parts in map(str.split, table.splitlines()[1:]))
        return (f"eth0: {link}. Cached IPv4 neighbours: {count if table else 'unknown'}. "
                "Not a live device count.")
    if command not in ("/home", "/home power"):
        return "Read only: /home | /home power | /home network"
    power = root/"sys/class/power_supply"
    ac = {"1":"online", "0":"offline"}.get(read(power/"AC/online"), "unknown")
    capacity = read(power/"BAT0/capacity")
    battery = capacity+"%" if capacity.isdecimal() and int(capacity)<=100 else "unknown"
    report = f"AC: {ac}. Battery: {battery}."
    if command == "/home power":
        return report
    cpu = "unknown"
    for zone in (root/"sys/class/thermal").glob("thermal_zone*"):
        if read(zone/"type") == "x86_pkg_temp":
            raw = read(zone/"temp")
            if raw.isdecimal():
                cpu = f"{int(raw)/1000:.1f} C"
    ram = "unknown"
    for line in read(root/"proc/meminfo").splitlines():
        parts = line.split()
        if len(parts)==3 and parts[0]=="MemAvailable:" and parts[1].isdecimal():
            ram = f"{int(parts[1])/1048576:.1f} GiB"
    disk = shutil.disk_usage(".")
    return (f"CPU: {cpu}. RAM available: {ram}. Core volume free: "
            f"{disk.free/2**30:.1f} GiB. {report}")
