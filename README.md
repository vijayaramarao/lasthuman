# Last Human · Communications you can run yourself

**Development:** [20-module roadmap](ROADMAP.md) · [Preview 3 field results](PREVIEW-3.md). One PC and Android phone exchanged messages on a powered LAN without internet. Preview 3 is source-only on GitHub.

**Public download: [Last Human OS · Preview 2](https://github.com/vijayaramarao/lasthuman/releases/tag/v0.4.0-preview.2)** — boot a spare PC from USB, pair an Android phone and try a local check-in. [Start here](OS.md) · [Report a result](https://github.com/vijayaramarao/lasthuman/issues/new?template=field-test.md) · [Help build it](CONTRIBUTING.md)

![Last Human OS dashboard booted in an offline VM](site/station.webp)

## Already running Linux?

**If the internet goes down, can your phone still reach the computer across the room?**

Last Human turns a Linux computer into a local message hub for Android. Ask for a field note, retrieve a file or check the power supply from a Sideband conversation. Start on your own Wi-Fi. No cloud account, radio or AI model required for the first message.

[Try the browser demo](https://lasthuman.co/#demo) · [Download v0.3.0](https://github.com/vijayaramarao/lasthuman/releases/tag/v0.3.0) · [Install](INSTALL.md) · [Roadmap](ROADMAP.md) · [Contribute](CONTRIBUTING.md)

## Why this exists

We believe people have a right to communicate and to understand the systems they depend on. A provider can close a service, change its prices or suspend an account. A fibre cut can leave two people in the same building unable to use their usual tools. Those are different problems with a shared lesson: **keep one useful path that you can operate yourself.**

- **At home:** keep a copy of a router recovery guide on a machine you can reach without signing in to a website.
- **In a community group:** practise a voluntary check-in on the same network. Agree who will read it and when. No one is automatically dispatched.
- **At work:** put a sanitised outage runbook on a test LAN. Can a second operator retrieve it while your cloud sign-in is unavailable? Record what still depends on power, people and equipment.

Start small. This is experimental software, not a certified emergency system or a replacement for a tested continuity plan.

## From zero to a first reply

**You need:** Linux with Python 3.14 and venv, an Android phone with [Sideband](https://github.com/markqvist/Sideband/releases), and a LAN that permits device-to-device traffic. Install dependencies while online or [prepare wheels offline](INSTALL.md#install-without-internet).

1. Download the source archive **and** SHA256SUMS from the release above into one directory. As a non-root user run:

```sh
sha256sum -c SHA256SUMS &&
tar xzf lasthuman-0.3.0.tar.gz &&
cd lasthuman-0.3.0 &&
./install.sh
```

2. The installer creates a virtual environment and tests two temporary nodes. It does **not** start a permanent service. In Sideband → Preferences copy your **public LXMF address**, never your identity backup.
3. [Create a LAN-only config and start Core](INSTALL.md#first-message). Use the interface that reaches your phone, not necessarily eth0. Keep the terminal open.
4. In Sideband add the address printed by Core. Send `/ping` and look for **Last Human online.** Then try `/find power`. On the Linux host open <http://127.0.0.1:8787> to check delivery.
5. Stop with Ctrl+C. Restart in the same directory with the same command. Confirm the printed address hasn't changed. Keep the private state backed up.

**Already have the repository?** Run `./install.sh` from the checkout and start at step 2. For the current development version use the guides on this branch; the release archive stays pinned.

## What carries the message?

[Reticulum](https://reticulum.network/) is the network stack. [LXMF](https://github.com/markqvist/LXMF) carries messages. Sideband is the phone app. Core checks the signature and approved sender before dispatching a command. The reply travels back over Reticulum.

The optional radio receiver takes a different path: an RTL-SDR receives an APRS broadcast, Dire Wolf decodes it and a local listener prepares summaries. The phone requests those summaries over the LAN. **This does not transmit your Sideband messages over amateur radio.**

## Pick one experiment

| Module | Try | What you learn |
| --- | --- | --- |
| Core | `/ping` | Can the approved phone reach the node and get a reply? |
| Watch | `/network` | Known paths are not necessarily live peers. |
| Library | `/find wifi` | Retrieve notes without a search provider. |
| Drop | `/files` | Retrieve a file you previously attached. |
| Intelligence | `/ask Why is the sky blue?` | Use an optional local model. |
| Lab | `/lab recover 30` | See why a delayed message can expire. Simulation only. |
| Rescue | `/rescue list` | See voluntary, hour-long check-ins. No alerts. |
| Home | `/home power` | Read available Linux sensors, without controls. |
| Git | `/git list` | Fetch operator-staged bundles, not arbitrary repositories. |
| Bridge | `/radio` | Read optional Meshtastic USB telemetry, not radio forwarding. |

**Radio Edition:** [Configure the APRS receiver](INSTALL.md#radio-edition-optional-aprs-reception) for `/aprs wx`, `/aprs map 24h` and `/history`. Maps cover southeast Queensland and northern NSW. Reported positions can be relayed; the map is not a range test.

[Learn one skill a day](https://lasthuman.co/#learn) · [Read the field tests](INSTALL.md) · [Find a task](CONTRIBUTING.md)

## Before adding another person

Approved peers share access to host summaries, library notes, staged bundles and check-ins. Drop files are scoped by sender but stored unencrypted. The local dashboard exposes metadata. Never publish operator tokens, private keys, station locations or real packet logs. Read [licence boundaries](LICENSING.md) before redistributing.

## Core + Watch (Linux)

Run `./install.sh` to set up dependencies and test two temporary local nodes.
The test uses lower announcement costs only on TCP loopback. Normal first
announcements can take longer. Start Core as described above. Use
`--config DIR` for a separate Reticulum directory and `--port PORT` to
change the dashboard port. Open http://127.0.0.1:8787 on the node.
The dashboard and /status JSON are read-only and accessible to local users.
They show known path count (not live peers), interface bytes and session
counts. Only the last 20 event types and times are retained by Watch, in RAM.
Do not expose this port publicly.

### Docker on Linux

    docker build -t lh-core .
    mkdir -p -m 700 data
    docker run --rm --network host --user "$(id -u):$(id -g)" -v "$PWD/data:/data" lh-core --allow YOUR_SIDEBAND_LXMF_ADDRESS

Use a non-root account. Host networking permits LAN discovery and local
Ollama access. Keep data/ private: it contains your persistent identity.

### Operator console

Omit --allow to start with no fixed peers. At /console, enter the token from
.state/operator (Docker: data/.state/operator) to allow or remove an LXMF
address or send a message. Keep this token private. CLI peers cannot be
removed via the browser. Allowed peer addresses are visible to local users.
Wait for a peer announcement before sending. Queued is not a receipt.
The console does not store a transcript. Use an SSH tunnel with the same
local port for remote access, not a public reverse proxy.

### Commands and offline inference

Allowed peers can send /help, /ping, /status, /uptime (Core process),
/storage (Core volume), /network or /ask followed by a question.
Plain text also invokes the model. No shell commands or tool access.
For llama.cpp use --model unix:/data/ai/ai.sock with a local llama-server
bound via --host /ipc/ai.sock and a private shared directory mounted at
/ipc on the server and /data/ai on Core. The inference container needs no
network. Set LH_TEST_MODEL to the unix: URI when running smoke.py to test
real inference instead of ping. Models are not bundled.

### Follow-ups and field notes

The Unix socket backend uses the last two AI exchanges per signed address
in RAM. Context expires after 15 idle minutes (pruned on next lookup).
Use /forget to clear your context immediately. Restarting clears all context.
This does not delete messages on the phone.

Use /library or /find power. All allowed peers may search the four bundled
guides and any .txt or .md notes in library/ (Docker: data/library/).
Only put shared material there. Search returns a matching line, capped at
320 bytes, from the first 64 KiB per note and up to 100 directory entries.

### LH Drop

Send one Sideband file attachment or inline Sideband image (WebP, returned as a file), 1 byte to 256 KiB.
Use a simple filename like test.txt. The reply includes /get ID to fetch a
copy. /files lists up to five saved files per authorised sender; /delete ID
removes one. Identical bytes reuse an ID. Core stores files unencrypted in
.state/drop.sqlite, not in AI prompts or the shared library. Revoking a peer
does not erase its files. Interrupted transfers require a fresh send.

## Licensing

[Apache-2.0 code, CC BY 4.0 documentation, brand exclusions and third-party terms](LICENSING.md).

### Optional LH Bridge prototype (Linux USB)

Observe Meshtastic metadata in Watch or send /radio from an approved
Sideband address. The observer requests configuration locally; it never
submits a radio packet or changes settings. The radio can still transmit
autonomously. Cached nodes are not evidence of recent reception. RX counts
are session totals for non-MQTT remote packets reporting negative RSSI;
the 15-minute count is distinct origin IDs, possibly relayed.

    mkdir -p data/radio
    docker build -f Bridge.Dockerfile -t lh-bridge .
    device=/dev/ttyACM0
    docker run --rm --network none --device "$device:/dev/radio:rw" --user "$(id -u):$(id -g)" --group-add "$(stat -c %g "$device")" --cap-drop ALL --read-only -v "$PWD/data/radio:/out" lh-bridge

Use the correct serial device and close other serial clients first.
Core expects radio/status.json under its working directory. No channel
keys, device identifiers or message content go into the summary.
Run bridge_check.py with meshtastic==2.7.11 installed for synthetic
packet tests. simulate.py runs separate command fixtures, not a live
gateway. No radio identity authorisation or over-air replies yet.

### LH Lab

Send /lab clear, /lab weak, /lab slow, /lab relay or /lab outage via
Sideband. Each repeats 20 virtual round trips with seed 42, up to three
attempts per hop, 500 ms loss timeout and 0–50 ms jitter. Delays are
calculated, not slept. These are illustrative link parameters, not
Meshtastic firmware, RF range predictions or measurements. /lab ask TEXT
uses one virtual two-hop path with real model inference (no conversation
memory), capped at 160 reply bytes. No USB access or radio sends.

/lab recover [seconds] models a 0–120 second outage (default 30).
Ten virtual messages arrive five seconds apart and expire after 30 seconds.
The relay forwards one per second after recovery. The first receipt is lost,
so a retry tests duplicate suppression. This does not queue real messages.

### LH Rescue (check-ins only)

Send /rescue safe or /rescue need to share a status with all approved
peers. /rescue list shows up to eight entries, help requests first.
Use /rescue clear to remove your status. No notifications, location
sharing, dispatch or emergency calls. In Australia call 000 for emergencies.
Entries expire one hour after the signed send time. Keep clocks accurate.
The local plaintext database stores peer address, timestamp and status;
expired records are purged on next board access. Clearing retains the
timestamp until expiry to reject older updates.

### LH Home

Approved peers can send /home for host CPU temperature, available RAM,
Core volume space and power, /home power for AC and battery, or /home network
for eth0 status and cached IPv4 neighbour count (not live devices).
Linux sensors only; missing readings show unknown. No Home Assistant,
network scans, device names, device control or Docker socket required.

### LH Git (read-only)

Run python3 git_demo.py data/bundles for Docker (bundles for native) to
generate a synthetic repository and one incremental update. All approved
peers can request every staged bundle. Do not stage private history.
Use /git list, /git get demo and /git get update. Save both files together.
On a trusted machine with Git:

    git clone -b main demo.bundle copy
    cd copy
    git bundle verify ../update.bundle
    git fetch ../update.bundle main
    git merge --ff-only FETCH_HEAD

For custom bundles use lowercase names like project.bundle and keep each
under 256 KiB. Core never executes Git or accepts remote pushes. Run
LH_TEST_GIT=1 .venv/bin/python smoke.py to exercise the complete transfer.

### Optional APRS receive gateway

Build with docker build -f Aprs.Dockerfile -t lh-aprs . and run on the
same private Docker network as Dire Wolf (alias zima-aprs, KISS TCP 8001).
Mount data/aprs at /out writable by the container user. Core reads that
directory at /data/aprs. /aprs reports session counts; /aprs wx reports
the most recently received weather values and UTC receipt time. Reports
are unverified. No positions, callsigns or message bodies are exported.
No RF transmission or APRS-IS forwarding. Test with aprslib==0.7.2, Pillow==13.0.0 and
python aprs_check.py. Keep the KISS port private.

### Radio observation history

/history and Watch show locally observed receiver counter changes. Core
samples every five seconds and keeps 100 recent changes per source, totals
and observed mesh RSSI extrema in .state/observations.json. Timestamps
are observation times; restarts between samples may hide counter changes.
Set .state/alert-peer to one approved LXMF address to queue one first-APRS
notification when a path is available. .state/alert-sent marks submission,
not confirmed delivery. No radio transmission is requested.

/aprs stations counts distinct source identifiers seen within 15 minutes
of the current session, including possible relays. /aprs types summarises
decoded packets by category. /aprs history returns the latest three
unverified weather readings from 20 stored summaries. Watch shows these
locally. Receiver summaries omit callsigns, coordinates and packet bodies;
the upstream Dire Wolf service has its own logging configuration.

/aprs map sends a local WebP map of SE Queensland and northern NSW to
approved peers. Watch serves /map.webp on loopback. Orange cells show
reported locations at 0.2 degree resolution for the last hour, not radio
range. The receiver uses Pillow 13.0.0 and a bundled Natural Earth 1:10m
land outline (public domain). No tile requests. Upstream decoder logging
is independent of this map.

Map windows: /aprs map (1h), /aprs map 6h, /aprs map 24h.
Activity counts reports, not unique stations. W indicates a weather
packet with a reported position. New times use Brisbane AEST. The alert
peer can use /daily on, /daily off or /daily for observation summaries
queued from 18:00 Brisbane time when reachable. Counts start at activation
and cover the interval since the previous queued report.
