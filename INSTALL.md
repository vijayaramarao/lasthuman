> **Looking for the bootable USB?** Use the [OS preview guide](OS.md). This page covers the Linux service.

# Last Human v0.3.0

Run a private LXMF responder on a Linux computer and reach it from
Sideband on the same LAN. No model or dedicated radio required.

## Before you start

Use a spare machine or a private network you administer. Keep the Linux host
and Android phone on the same LAN. Leave mobile data on until the first
test works. You do not need a SIM, radio or model. The access point and
Linux computer still need power.

- Install [Sideband for Android](https://github.com/markqvist/Sideband/releases) from its official release page.
- Check `python3 --version` and `python3 -m venv --help`. Use Python 3.14 with venv, not a system-wide pip installation.
- Get [the v0.3.0 archive and SHA256SUMS](https://github.com/vijayaramarao/lasthuman/releases/tag/v0.3.0).
  In their directory run the following. A failed checksum stops extraction.

```sh
sha256sum -c SHA256SUMS &&
tar xzf lasthuman-0.3.0.tar.gz &&
cd lasthuman-0.3.0
```

## First message

1. As a non-root user, enter the extracted directory or your Git checkout.
2. Run `./install.sh`. This installs pinned dependencies and runs tests.
3. Copy the phone's LXMF address from Sideband → Preferences. Substitute
   that 32-digit hex address below. Use the LAN device name from `ip link`
   in place of eth0. Run in a fresh directory, not over existing node state.

```sh
mkdir -m 700 .state && mkdir .state/rns
cat > .state/rns/config <<'CONFIG'
[reticulum]
share_instance = No
enable_transport = No
[interfaces]
[[Home LAN]]
type = AutoInterface
enabled = Yes
devices = eth0
CONFIG
.venv/bin/python node.py --config .state/rns --allow PHONE_ADDRESS
```

4. Add the printed Last Human address as a conversation in Sideband.
   Send `/ping`. Expect **Last Human online.** Then try `/library` and
   `/find wifi`. Watch: http://127.0.0.1:8787 on the host.
5. If discovery stalls, check IPv6 multicast and guest isolation, confirm
   local connectivity in Sideband and announce again. Initial stamps take time.
   Stop with Ctrl+C. Restart from the same directory to retain the address.

## If the first ping fails

| Symptom | Check |
|---|---|
| `install.sh` completed but Watch is unavailable | The installer tests temporary nodes and exits. Start node.py using the command above. |
| No interface in Watch | Run `ip -br link`. Replace eth0 in .state/rns/config with your active LAN interface, then restart Core. |
| Phone can’t discover the node | Confirm the same LAN, allow local IPv6 multicast and avoid guest Wi-Fi isolation. Announce from Sideband. |
| Rejected count increases | Use the **phone’s** LXMF address for --allow and the **server’s** printed address for the conversation. |
| No AI answer | Verify /ping first. AI needs a separate model; see [inference setup](README.md#commands-and-offline-inference). |

## Practise a handover

On the Linux host, create a harmless note: `mkdir -p library && printf 'Practice: meet at reception.\n' > library/drill.txt`.
Send `/find Practice` from the approved phone. On an isolated test LAN
without upstream internet or phone data, repeat the lookup. Record the
conditions and delay. Try again after restarting Core from the same
directory. Never interrupt a working household or business network to
run a drill. [Share your results without personal data](CONTRIBUTING.md).

## Install without internet

On a connected machine with matching OS, architecture and Python version:
`python3 -m pip download --only-binary=:all: -r requirements.txt -d wheels`.
Transfer wheels/ with the source. On the offline host run
`PIP_NO_INDEX=1 PIP_FIND_LINKS="$PWD/wheels" ./install.sh`.
AI is optional and requires a separately installed local model. See README.

## Field notes · 31 December 2026, Brisbane

- Android Sideband 2.3.2 ↔ ZimaCube on home LAN: two initial replies
  acknowledged, including /ping. Storage and network commands returned data.
- A local Llama 3.2 3B answer arrived in about six seconds in one trial.
  Follow-up recalled the test preference; after /forget it did not.
- Inline image initially failed. After the fix, Drop saved a 2,674-byte
  WebP, listed it and returned an attachment to Android. No phone-side
  byte comparison. Automated two-node test compares 16 KiB byte for byte.
- Inference container had networking disabled. The physical LAN was not
  tested with WAN disconnected. No radio or emergency reliability claims.

## Boundaries

Use trusted peers. Every allowed peer can query status and shared notes.
Drop storage is plaintext. Keep .state and data private and outside version
control. Back up state with the node stopped before upgrades. The local
dashboard exposes metadata to local users. Do not expose it to the internet.
Not a substitute for emergency communications.

Uses upstream Reticulum and LXMF rather than a custom transport. Both report
the Reticulum License. Sideband, dependencies and model weights are not
included in the source bundle. Original code: Apache-2.0. Documentation: CC BY 4.0. See LICENSING.md for exclusions and dependency terms.

## v0.2 field checks

Android retrieved the C6L observer summary, simulated Lab results, Rescue
check-ins, Linux readings and both demo Git attachments. Automated peers
verified the clone and fast-forward reached identical commits. Only one
physical LoRa radio was available; no RF delivery or range was measured.
See README.md for optional setup.

## Radio Edition: optional APRS reception

Use a trusted Dire Wolf receiver with KISS TCP on port 8001. It must be
reachable as zima-aprs on a private Docker network. Do not publish KISS
to the internet. Replace radio-net with the receiver's existing network.
From the checkout used for Docker Core (data mounted at /data):

    mkdir -p -m 700 data/aprs
    docker build -f Aprs.Dockerfile -t lh-aprs .
    docker run --rm --network radio-net --read-only --cap-drop ALL \
      --user "$(id -u):$(id -g)" -v "$PWD/data/aprs:/out" lh-aprs

For native Core use aprs/ instead of data/aprs/. Build images before
disconnecting. Send /aprs to check connectivity. Zero decoded packets
means the listener has not decoded a report yet, not proof of a fault.
The optional first-decode notification uses .state/alert-peer, a file
containing one approved LXMF address. Use /daily on or /daily off.
Notifications depend on a reachable peer; not an emergency service.

In Brisbane we received position, status and weather packets with an
RTL-SDR V2 at 145.175 MHz. A paired Android phone received the first
decode alert and regional map. Relays are possible. Source IDs are
counted in memory. Last Human keeps coarse grid observations for up to
24 hours and up to 20 weather summaries. Check upstream receiver logs
separately. No station data is bundled.
