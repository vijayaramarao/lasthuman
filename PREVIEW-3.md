# First reply milestone • audit of 1978139 • 1 January 2027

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

## New backlog (planning IDs, not GitHub issue numbers)
- Learn: print live/START-HERE.html or open the boot menu guide. A first-time operator should receive /find power without coaching in 15 minutes. Record failures as well as successes.
- Network: unplug/reconnect Ethernet and recover without restarting manually.
- Connect: verify QR contact import against Sideband and require explicit approval.
- Station: remove automatic administrator access; boot and message as unprivileged user.
- Vault: restore encrypted identity to a second machine; test wrong passphrase.
- Call: prove mute and hang-up with two physical endpoints on isolated Wi-Fi.
- Atlas: navigate a cached region without external requests.
- Radio: unplug receiver; distinguish disconnected from quiet.
- Community: publish and expire a local notice across two authorised stations.
- Power: simulate mains loss and preserve messaging while pausing inference.

## Upstream shortlist, not bundled
- [Kiwix tools](https://github.com/kiwix/kiwix-tools) (GPL-3.0): test a loopback-only library with a small licensed ZIM. Review content rights separately.
- [NomadNet](https://github.com/markqvist/NomadNet) (GPL-3.0): trial a separate bulletin service; review source distribution obligations.
- [Syncthing](https://github.com/syncthing/syncthing) (MPL-2.0): evaluate LAN-only sync with public discovery and relays disabled. Not a substitute for LXMF resume.
- [LXST](https://github.com/markqvist/LXST/blob/master/LICENSE) (CC BY-NC-ND 4.0): do not ship modified versions or assume commercial permission. Keep WebRTC independent.

Before distribution verify exact revisions, dependencies, licences, notices and source obligations.
