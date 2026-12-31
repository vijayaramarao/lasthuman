"""Last Human OS: suggest actions for one peer, never transmit."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Reachability:
    paired: bool = False
    signalling: bool = False
    audio: bool = False
    video: bool = False
    lxmf: bool = False
    file_budget: int = 0


def choices(peer: Reachability, *, attachment_bytes=0):
    if not peer.paired:
        return ("verify contact",)
    actions = []
    if peer.signalling and peer.audio:
        if peer.video:
            actions.append("video call")
        actions.extend(("voice call", "push to talk"))
    if peer.lxmf:
        actions.append("message")
        if 0 < attachment_bytes <= peer.file_budget:
            actions.append("send attachment")
    return tuple(actions) or ("save draft",)
