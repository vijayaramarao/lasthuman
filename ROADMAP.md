# Last Human roadmap

Our measure of progress is whether someone else can keep a useful service running without its original operator. These are priorities, not delivery dates.

## Available in [v0.3.0](https://github.com/vijayaramarao/lasthuman/releases/tag/v0.3.0)

Android ↔ Linux messaging on a home LAN, local AI, notes and file retrieval, check-ins, simulated outages, host and USB telemetry, staged Git bundles, receive-only APRS and regional maps. [What we actually tested](INSTALL.md) distinguishes phone trials from automated tests.

## Next · prove the fallback

| Work | Why it matters | Evidence we want |
| --- | --- | --- |
| [Fresh install and restart](https://github.com/vijayaramarao/lasthuman/issues/3) | The person who set it up may be absent. | A second operator restarts Core and gets the same address and a signed reply. |
| [Offline field trial](https://github.com/vijayaramarao/lasthuman/issues/1) | A LAN test alone does not rule out a hidden dependency. | On an isolated test network with no upstream link or phone data, retrieve a note and query a local model. Test model failure too. |
| [Interrupted files](https://github.com/vijayaramarao/lasthuman/issues/5) | Restarting a transfer wastes airtime. | Resume after a forced break and compare the resulting bytes. |
| [Library sync](https://github.com/vijayaramarao/lasthuman/issues/6) | An old runbook can be worse than no runbook. | Update just changed notes, show revision dates and handle conflicts. |

## Then · extend reach carefully

- **Two-radio field test:** log delivery ratios and delays with consenting operators. Compare with [Lab](https://github.com/vijayaramarao/lasthuman/issues/4). Publish conditions, not precise locations. A simulated relay is not a measured link.
- **[Opt-in bridging](https://github.com/vijayaramarao/lasthuman/issues/8):** first demonstrate sender checks, loop prevention and explicit destination policies. No automatic forwarding from private conversations to public radio.
- **Team pilots:** separate permissions by function, verify revocation, document retention and run a restore drill before sharing sensitive data. [Home Assistant telemetry](https://github.com/vijayaramarao/lasthuman/issues/9) is proposed, not the current Linux sensor readout.

## Explore

RNode-compatible LoRa, HF experiments and additional map regions. Hardware, propagation and local rules vary. No promised distance or emergency response.

[Suggest a test or contribute evidence](CONTRIBUTING.md)
