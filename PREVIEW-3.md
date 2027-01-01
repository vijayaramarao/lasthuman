# First reply milestone • baseline audit of 1978139 • 1 January 2027

All ten issues require an isolated network run and documented, redacted evidence. An implemented command alone does not close an issue. Record hardware, image hash, isolation method, expected and actual results, limitations and recovery steps.

## Existing issues: evidence → next check
1. Intelligence: node.py uses a chat completions endpoint. Test specifically with Ollama, unapproved sender, long reply and no executable actions.
2. Watch: watch.py keeps 20 recent events and interface counts. Verify last delivery survives event churn and no message body appears.
3. Core: install.sh and live/lh.service exist. Rehearse clean install and restart using offline dependencies; confirm identity.
4. Lab: test_lab.py models outages and recovery. Demonstrate a repeatable throttled link and compare measured delays.
5. Drop: drop.py limits uploads to 256 KiB. Implement interrupted resume with integrity checks; disconnect midway and compare hashes.
6. Library: fieldnotes.py searches guides. Sync changed articles only and show unchanged files transfer zero bytes.
7. Git: lhgit.py serves staged bundles. Transfer on isolated LAN, verify bundle and compare source/destination refs.
8. Bridge: bridge.py monitors mesh. Before forwarding, test opt-in, loop suppression and rejection across trust boundaries with synthetic traffic.
9. Home: home.py reads host metrics. Test read-only Home Assistant telemetry, including stale and unavailable states.
10. Rescue: test_rescue.py covers expiry and skew. Verify delivery versus saved state on phone, no position by default and explicit consent before any location sharing.

## Additional modules (GitHub issues #11–20)
- [#18 Learn](https://github.com/vijayaramarao/lasthuman/issues/18): print live/START-HERE.html or open the boot menu guide. A first-time operator should receive /find power without coaching in 15 minutes. Record failures as well as successes.
- [#19 Network](https://github.com/vijayaramarao/lasthuman/issues/19): unplug/reconnect Ethernet and recover without restarting manually.
- [#11 Connect](https://github.com/vijayaramarao/lasthuman/issues/11): verify QR contact import against Sideband and require explicit approval.
- [#20 Station](https://github.com/vijayaramarao/lasthuman/issues/20): remove automatic administrator access; boot and message as unprivileged user.
- [#17 Vault](https://github.com/vijayaramarao/lasthuman/issues/17): restore encrypted identity to a second machine; test wrong passphrase.
- [#12 Call](https://github.com/vijayaramarao/lasthuman/issues/12): prove mute and hang-up with two physical endpoints on isolated Wi-Fi.
- [#13 Atlas](https://github.com/vijayaramarao/lasthuman/issues/13): navigate a cached region without external requests.
- [#14 Radio](https://github.com/vijayaramarao/lasthuman/issues/14): unplug receiver; distinguish disconnected from quiet.
- [#15 Community](https://github.com/vijayaramarao/lasthuman/issues/15): publish and expire a local notice across two authorised stations.
- [#16 Power](https://github.com/vijayaramarao/lasthuman/issues/16): simulate mains loss and preserve messaging while pausing inference.

## Upstream shortlist, not bundled
- [Kiwix tools](https://github.com/kiwix/kiwix-tools) (GPL-3.0): test a loopback-only library with a small licensed ZIM. Review content rights separately.
- [NomadNet](https://github.com/markqvist/NomadNet) (GPL-3.0): trial a separate bulletin service; review source distribution obligations.
- [Syncthing](https://github.com/syncthing/syncthing) (MPL-2.0): evaluate LAN-only sync with public discovery and relays disabled. Not a substitute for LXMF resume.
- [LXST](https://github.com/markqvist/LXST/blob/master/LICENSE) (CC BY-NC-ND 4.0): do not ship modified versions or assume commercial permission. Keep WebRTC independent.

Before distribution verify exact revisions, dependencies, licences, notices and source obligations.

## Candidate test card
- The boot menu includes a text guide. Open START-HERE.html from a mounted ISO to print. Not every host exposes the files on raw USB media.
- Press h for detected interfaces, device paths, RAM and free space; detection is not a functional test. Press d for the three-step setup panel. QR contains only the raw LXMF address: scan as text, compare in person, paste in Sideband. It does not authorise anyone.
- After starting offline or losing the last managed Ethernet/Wi-Fi connection, a NetworkManager up event requests a messaging service restart. Wait for startup before sending; an in-flight transfer can fail. Check with 8; use 6 if needed.
- Optional: set LH_ZIM to a trusted, redistributable single ZIM file when running live/build. Kiwix serves it on loopback port 8788 from live media. No archive in the test ISO. The link will not connect without one.
- p then ENABLE opts into experimental LXMF propagation until reboot or DISABLE. This advertises a relay and may use bandwidth and retain third-party data. 32 MB is a target, not a disk quota. Disabling does not purge stored messages. Use only in an isolated trial without persistent data. This is not a Meshtastic gateway.
- Service restrictions are incremental. The automatic administrator console and unsigned boot remain unsuitable for unattended use.

Candidate VM result: isolated UEFI USB boot, hardware report and dashboard with QR verified. Virtual cable loss generated carrier warnings; link returned and dashboard showed interface up, but no observed dispatcher restart or peer delivery proof. Do not rely on automatic recovery. Test a fresh /ping after reconnecting; restart with 6 if needed. QR scan, ZIM reading and multi-peer propagation remain field tests.

## Physical trial · 1 January 2027 AEST
Operator-reported passes on HP live USB (candidate 7b75972), Ethernet to a powered router, OnePlus running Sideband over Wi-Fi:
- WAN disconnected and mobile data off: /ping and /rescue list worked.
- Ethernet disconnected for 30 seconds, reconnected and /ping retried after 60 seconds: reply without manual restart.

Earlier in the session, peer approval enabled replies and clock correction allowed a fresh SAFE check-in. This trial demonstrates recovery on this setup, not which component restored connectivity or operation without a powered LAN.

The operator also confirmed PC-to-phone receipt. A graphical submission returned HTTP 403; the later receipt does not prove that submission succeeded. Use terminal option 5 while investigating. C6L status and Dire Wolf responded together, but no over-air packet was confirmed on this station. For the clock, leave Zone blank or use Australia/Brisbane; the short name Brisbane failed.
