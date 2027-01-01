# Last Human OS · Preview 2

**Can someone in your household reach a useful note when your internet provider is offline?** Try this on a spare computer before you need it. This is an experimental Debian live system, not an emergency alert service.

![Last Human OS running in a network-isolated virtual machine](site/station.webp)

## Choose your starting point

- [Browser walkthrough](https://lasthuman.co/#demo) — simulated, no equipment.
- [OS preview and SHA256SUMS](https://github.com/vijayaramarao/lasthuman/releases/tag/v0.4.0-preview.2) — x86-64 PC, unsigned UEFI boot, spare USB, keyboard and screen. Begin with Ethernet. Some Wi-Fi adapters require firmware not included here.
- [Linux service](INSTALL.md) — use your existing OS instead of booting USB.

## First boot without installing

1. While connected, download the ISO and SHA256SUMS together. Install [Sideband](https://github.com/markqvist/Sideband/releases) on Android. Keep these instructions offline.
2. Check the hash in the download directory. Linux: `sha256sum -c SHA256SUMS`. Windows PowerShell: `Get-FileHash .\last-human-os-0.4.0-preview.2-amd64.iso -Algorithm SHA256`. Compare all 64 digits to SHA256SUMS. Stop on mismatch. A checksum detects corruption; this release is not signed.
3. **Writing erases the selected USB.** Unplug unrelated external drives. Use Etcher or Rufus in DD mode on an empty USB (4 GB or larger). Verify the target by size and name. Do not simply copy the file.
4. On a spare computer supporting unsigned boot, use the one-time boot menu. Choose **Live station**. Leave the USB inserted. Do not change security settings on a managed device. The console has automatic administrator access; use a physically trusted machine and network.
5. Keep the default temporary session. **Do not choose install or create vault for this drill.** Each fresh live session gets a new identity. Contacts and files disappear at shutdown.

## Check time before pairing

Press **k** at each live boot. Enter Australia/Brisbane (or Enter for Brisbane), UTC or your IANA zone. Type the current local date and time as YYYYMMDDHHMMSS. For example, 20270101193000 means 1 January 2027 at 19:30:00 in the selected zone. Compare the proposed UTC instant before typing yes. This restarts messaging and sets the session clock without requesting a firmware clock write. There is no automatic sync.

Preview 1 exchanged messages between a USB PC and Android over LAN but rejected a check-in with clocks about ten hours apart. After correction send a fresh /rescue safe and verify /rescue list. Only use safe if true. Messages an hour old or over 30 seconds ahead are rejected. Check-ins are visible to approved peers, not emergency services.

## One isolated network, one useful reply

Keep a spare access point powered, with its internet uplink unplugged. Plug the station into its LAN port. Join that Wi-Fi from the phone with mobile data off. Avoid guest isolation. No radio or cloud account is needed.

- Wait for the LXMF address. Press Enter to refresh the menu. **2** selects Wi-Fi if necessary; **6** restarts the station after a network change.
- Verify the phone’s LXMF address in person. Choose **3** and type its 32 hexadecimal characters. Only approve trusted people; they can access local information and share check-ins.
- In Sideband, start a conversation with the **station** address. Send `/ping`, expect “Last Human online.” Then send `/find power`. Ask a second person to repeat the exercise without coaching.
- **d** opens the dashboard. **Alt+F4** returns to the terminal. **4** revokes a peer. **9** powers off. Wait for shutdown before removing media.

No reply? Check both addresses, local discovery and client isolation. Re-announce in Sideband. Check **1** and **8** for status. A queued message is not proof of contact. Keep a paper fallback and follow official emergency advice.

## What has been tested?

- This download booted from emulated USB to the dashboard under UEFI with no network adapter. That verifies startup, **not** physical phone connectivity.
- Earlier Linux service tests exchanged Android messages and files over a LAN and received APRS broadcasts. They do not establish range or USB hardware compatibility.
- Two browser sessions using synthetic devices tested WebRTC video and hold-to-talk controls. Calls require an IP path, camera/mic permission and manual private exchange of offer and answer codes. These codes can expose network details. No automatic phone dialling or LoRa video.
- A disposable VM tested disk installation and restoration of an encrypted identity in development. [Advanced storage](live/storage.md) needs a separate, entirely zero-filled disk. Only the station home is encrypted, not the boot system. Unlock before pairing.
- The public ISO includes **no AI model**. Local inference requires a separate build with a compatible, lawfully obtained GGUF. Radio controls require separate hardware. APRS is receive-only; the regional map covers southeast Queensland and northern NSW. Meshtastic monitoring is not native Reticulum transport.

[Report a field test](https://github.com/vijayaramarao/lasthuman/issues/new?template=field-test.md) · [Build from source](live/README.md) · [What comes next](ROADMAP.md)
