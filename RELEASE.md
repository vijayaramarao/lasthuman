# Last Human v0.2.0-alpha

Ten experimental modules, one Sideband conversation. Start with /ping.
See [installation and field tests](https://github.com/vijayaramarao/lasthuman/blob/main/ALPHA.md).

New since v0.1:
- Bridge: /radio reports USB telemetry. No radio forwarding; no over-air test.
- Lab: /lab recover 30 models a brief outage, not actual RF performance.
- Rescue: /rescue list shows voluntary one-hour check-ins. No emergency alerts.
- Home: /home reports read-only Linux metrics, not Home Assistant control.
- Git: /git list retrieves the staged catalogue. No push or arbitrary repository access.

Core, Watch, Intelligence, Drop and Library remain available. The default
installer does not include AI models, the optional USB monitor or demo bundles.
Back up private state before upgrading. Do not share .state or data/.
