# Last Human v0.2.0-alpha

Run a private LXMF responder on a Linux computer and reach it from
Sideband on the same LAN. No model or dedicated radio required.

## First message

1. Use a non-root account with Python 3.14 and venv. Verify the downloaded
   archive with `sha256sum -c SHA256SUMS`, extract it and enter its directory.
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
See README.md for optional setup. The website's packaged download links
may refer to the previous public prerelease while this release is staged.
