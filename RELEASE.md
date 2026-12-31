# Last Human v0.3.0 — Radio Edition

Receive local APRS broadcasts with an optional RTL-SDR and Dire Wolf, then query your own Linux server from an approved Sideband phone. No APRS-IS connection required.

- **/aprs stations** and **/aprs types** show recent source counts and packet categories.
- **/aprs map**, **/aprs map 6h** and **/aprs map 24h** return offline activity maps for southeast Queensland and northern NSW. Cells show reported areas, not radio range.
- **/aprs wx** and **/aprs history** show unverified weather reports.
- **/history** tracks receiver counter changes. The configured alert peer can enable a daily summary with **/daily on** (18:00 Brisbane time).

Tested on a home LAN with real APRS reception and Android map delivery. No RF transmission or two-way LoRa claims. The receiver is optional. Existing users should back up private state before upgrading.

[Install and configure](https://github.com/vijayaramarao/lasthuman/blob/v0.3.0/INSTALL.md)
