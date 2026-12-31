# Last Human roadmap

Our measure of progress is whether someone else can keep a useful service running without its original operator. These are priorities, not delivery dates.

## Last Human OS · public preview

[Preview 1](OS.md) is for testing, not a dependable emergency service. The next milestones depend on evidence rather than calendar dates.

1. **Make the first reply repeatable.** Test a spare PC against Sideband with both internet routes disabled. Publish a compatibility list, including failures. Success means a second operator can repeat the drill from the guide.
2. **Protect the station.** Replace automatic administrator access, verify backup restoration on another machine and introduce signed, repeatable releases with rollback. A checksum alone cannot authenticate a publisher.
3. **Make calling practical.** Replace manual signalling with expiring invitations and verify audio, camera permissions, mute and hang-up on real phones. Keep short messages available when media fails.
4. **Test beyond one room.** Compare local Wi-Fi, compatible RNode paths and opt-in gateways. Publish measured results, not predicted range. Never silently relay private messages onto public radio.
5. **Make it teachable.** Pilot accessible, translated field guides and low-power kits with community groups before broader deployments.

[Offer a test or a contribution](CONTRIBUTING.md)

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
