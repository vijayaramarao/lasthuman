# Last Human OS — local x86-64 preview

[Public download and first boot](../OS.md) · [Advanced storage](storage.md) · [Report a hardware result](https://github.com/vijayaramarao/lasthuman/issues/new?template=field-test.md)

Run live/build on Linux with Docker, x86-64 and internet to build. Optionally set LH_MODEL to a trusted GGUF file for private testing; check redistribution terms before sharing. Output defaults to ../../output/lhos-next relative to repository root. Check sha256sum -c SHA256SUMS there.

Use raw/DD mode on a blank USB (overwrites it). Boot a spare PC supporting unsigned UEFI, keep USB connected. Use trusted hardware: console has automatic local administrative access. Ethernet recommended; not all wireless firmware bundled. No install needed.

1. Wait for Watch and refresh with Enter until an LXMF address appears. Choose 2 for Wi-Fi if supported. Use a non-isolated LAN.
2. Verify phone LXMF address and approve with 3. Message this boot's new address from Sideband: /ping then /find power. No emergency dispatch.
3. d opens Chromium dashboard, Alt+F4 exits. Use t for local operator key. Calls require two endpoints running the page in secure browser contexts; exchange offer then answer privately. Microphone starts muted. No signalling service, automatic pairing or relay.
4. a toggles the bundled optional model. m starts Meshtastic USB monitoring on ttyACM0. r starts receive-only Australian 145.175 MHz RTL-SDR + Dire Wolf. x stops receivers. Test with compatible adapters before relying on readings.
5. Live sessions are volatile. For a second blank disk or permanent install see storage.md. Unlock before pairing each boot. Only station home persists; not OS or desktop settings. 9 shuts down.

For VM testing, live/vm-tools builds a QEMU image; live/vm-check uses a disposable /work directory containing only the ISO and a new sparse testdisk. Do not mount real disks. Test key automation is for this VM only.
