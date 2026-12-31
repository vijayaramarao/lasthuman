# Last Human OS — live station preview

Build on x86-64 Linux with Docker and network access: run live/build from project root. Default output is ../../output/lhos (relative to project root). Run sha256sum -c SHA256SUMS from that directory. The build uses an explicit source list, not the data directory. Debian/Python upstream versions can change.

Test with live/test-boot ../../output/lhos bios or efi on a QEMU host with the indicated firmware paths. No guest NIC or hard disk. Inspect the screenshots for the station address and menu: serial login alone only confirms Linux boot.

Use a spare PC with unsigned boot support and a blank USB. Writing the ISO in raw/DD mode erases the selected USB. Select it from the one-time boot menu. Prefer Ethernet; many Wi-Fi cards need additional firmware. Keep the USB inserted. Physical console automatically has admin access: use only in a trusted environment.

Wait for Watch, press Enter to refresh, then use option 3 to approve your phone's verified LXMF address. On the same local network send /ping to the new station address using Sideband. Try /find power. Option 9 shuts down. No persistent data or identity, installer, radio backend, calling or model included. Do not rely on this preview for emergency delivery.
