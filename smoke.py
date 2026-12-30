"""Exercise two real RNS stacks using only local TCP and temporary identities."""
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request

import LXMF
import RNS


def port():
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def config(path, interface):
    path.mkdir()
    (path / "config").write_text("[reticulum]\nshare_instance = No\nmax_workers = 1\n[stamps]\ndestination_value = 5\ndestination_cost = 5\npr_value = 5\npr_cost = 5\n[logging]\nloglevel = 3\n[interfaces]\n"
                                 "[[Loopback]]\nenabled = Yes\n" + interface)


def run(root):
    git_head = None
    if os.getenv("LH_TEST_GIT"):
        from git_demo import build
        git_head = build(root/"bundles")
    link = port()
    config(root / "peer", f"type = TCPServerInterface\nlisten_ip = 127.0.0.1\nlisten_port = {link}\n")
    config(root / "core", f"type = TCPClientInterface\ntarget_host = 127.0.0.1\ntarget_port = {link}\n")
    network = RNS.Reticulum(configdir=str(root / "peer"))
    router = LXMF.LXMRouter(storagepath=str(root))
    local = router.register_delivery_identity(RNS.Identity())
    received = []
    router.register_delivery_callback(lambda msg: received.append(msg))
    http = port()
    url = f"http://127.0.0.1:{http}/"
    model = os.getenv("LH_TEST_MODEL")
    extra = ["--model", model] if model else []
    child = subprocess.Popen([sys.executable, str(Path(__file__).with_name("node.py").resolve()),
                              *extra, "--port", str(http), "--config", str(root / "core")],
                             cwd=root, start_new_session=True)
    try:
        info = {}
        sent = False
        queued = False
        stage = 0
        payload = os.urandom(16384)

        def submit(action, token=None):
            data = dict(token=token or (root / ".state/operator").read_text(),
                        action=action, peer=local.hash.hex(), body="Console test")
            req = urllib.request.Request(url+"console", urllib.parse.urlencode(data).encode(),
                                         {"Origin": url.rstrip("/")})
            with urllib.request.urlopen(req, timeout=3) as res:
                return res.read()

        for _ in range(450 if model else 160):
            time.sleep(0.2)
            if child.poll() is not None:
                raise RuntimeError("Node stopped")
            try:
                with urllib.request.urlopen(url + "status", timeout=2) as response:
                    info = json.load(response)
            except urllib.error.URLError:
                continue
            address = bytes.fromhex(info["address"])
            if _ in (4, 20, 40):
                RNS.Transport.request_path(address)
                router.announce(local.hash)
            if not sent and RNS.Transport.has_path(address):
                try:
                    submit("allow", "invalid")
                    raise AssertionError("Bad token accepted")
                except urllib.error.HTTPError as exc:
                    assert exc.code == 403
                assert b"Access list saved" in submit("allow")
                peer = RNS.Destination(RNS.Identity.recall(address), RNS.Destination.OUT,
                                       RNS.Destination.SINGLE, "lxmf", "delivery")
                router.announce(local.hash)
                router.handle_outbound(LXMF.LXMessage(peer, local, "/ask What is the capital of Australia?" if model else "/ping", desired_method=LXMF.LXMessage.DIRECT))
                sent = True
            if received and info["counts"].get("Delivered"):
                assert received[0].signature_validated and received[0].source_hash == address
                assert (b"Canberra" in received[0].content if model else received[0].content == b"Last Human online.")
                assert info["counts"]["Accepted"] >= 1
                assert any(i["status"] for i in info["interfaces"])
                with urllib.request.urlopen(url, timeout=2) as response:
                    assert b"Node activity" in response.read()
                if not queued:
                    assert b"Message queued" in submit("send")
                    queued = True
                if len(received) < 2 or info["counts"]["Delivered"] < 2:
                    continue
                assert received[1].signature_validated and received[1].content == b"Console test"
                field = LXMF.FIELD_FILE_ATTACHMENTS
                if stage == 0:
                    router.handle_outbound(LXMF.LXMessage(peer, local, "upload",
                        fields={field: [["sample.bin", payload]]}, desired_method=LXMF.LXMessage.DIRECT))
                    stage = 1
                    continue
                if len(received) < 3:
                    continue
                if stage == 1:
                    assert b"/get " in received[2].content, received[2].content
                    request = "/get " + received[2].content.decode().split()[-1]
                    router.handle_outbound(LXMF.LXMessage(peer, local, request,
                        desired_method=LXMF.LXMessage.DIRECT))
                    stage = 2
                    continue
                if len(received) < 4 or info["counts"]["Delivered"] < 4:
                    continue
                assert received[3].signature_validated
                assert received[3].fields[field] == [["sample.bin", payload]]
                if git_head:
                    if stage in (2, 3):
                        if stage == 3 and len(received) < 5:
                            continue
                        name = "demo" if stage == 2 else "update"
                        router.handle_outbound(LXMF.LXMessage(peer, local, "/git get "+name,
                            desired_method=LXMF.LXMessage.DIRECT))
                        stage += 1
                        continue
                    if len(received) < 6:
                        continue
                    for msg, name in zip(received[4:], ("demo.bundle", "update.bundle")):
                        assert msg.signature_validated and msg.source_hash == address
                        data = msg.fields[field][0][1]
                        assert data == (root/"bundles"/name).read_bytes()
                        (root/name).write_bytes(data)
                    subprocess.run(["git","clone","-qb","main","demo.bundle","copy"],cwd=root,check=True)
                    def git(*args):
                        return subprocess.check_output(["git",*args],cwd=root/"copy").strip()
                    git("bundle","verify","../update.bundle")
                    git("fetch","-q","../update.bundle","main")
                    git("merge","--ff-only","FETCH_HEAD")
                    assert git("rev-parse","HEAD") == git_head
                    print("Git heads match",git_head.decode())
                assert b"Access list saved" in submit("remove")
                assert b"Allow the peer first" in submit("send")
                print("Signed round trip and console verified:", info["counts"])
                return
        raise TimeoutError(f"info={info} sent={sent}, received={len(received)}")
    finally:
        if child.poll() is None:
            child.terminate()
        try:
            child.wait(timeout=5)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        run(Path(folder))
