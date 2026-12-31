# Station disks

Use a root terminal on the Last Human live system. Choose **one** arrangement:

- `storage install`: boot from the live USB, then install to a separate blank disk.
  Creates GPT, a 512 MiB FAT32 EFI partition with fallback amd64 GRUB
  (no firmware variable changes), an ext4 copy of the live system, and
  encrypted station storage in the remaining space. The source is
  `/run/live/medium/live/` (including any `model.gguf`) and
  `/run/live/medium/boot/grub/grub.cfg`. Power off, remove USB, and boot
  the disk in UEFI mode with Secure Boot off.
- `storage create`: keep booting the original live medium. Dedicate a second
  blank disk to a single encrypted GPT partition. No boot files are installed.

Both commands require an unused, writable whole disk with **every byte zero**.
No wiping, resizing, or reuse of partitions. A full read can take hours.
Check model, serial and size, enter the whole device path (e.g. `/dev/sdb`
or `/dev/nvme0n1`), then repeat the exact command and path as prompted.
Do not change connected devices during setup. Confirmation writes GPT
immediately; cancellation or failure after that can leave a partially
configured disk that these commands will not reuse. Follow cryptsetup's
prompts and keep the passphrase safe; there is no recovery password.

## After every boot

Run `storage unlock` **before using the station**. Connect exactly one trusted
LUKS2 partition labelled `LH_DATA`. After passphrase verification the script
stops lh.service, mounts the ext4 home (`LH_HOME`) via `/dev/mapper/lh-data`
at `/home/station`, prepares private station-owned `radio/` and `aprs/`
directories and starts lh.service. If setup fails after stopping the service,
it does not automatically restart on a temporary identity. Check the error
and reboot before retrying. Shut down before disconnecting storage.

Only station home persists encrypted. Temporary home contents are hidden,
not migrated. The live OS, GRUB and optional model remain unencrypted;
changes to the running root filesystem still disappear on reboot.

## Image dependencies

Install the executable as `/usr/local/bin/storage`. Debian packages: bash,
coreutils, diffutils, mawk, util-linux, mount, fdisk, udev, systemd,
cryptsetup-bin, e2fsprogs, dosfstools, grub2-common and grub-efi-amd64-bin.
Requires kernel dm-crypt, ext4 and vfat support, station user/group and lh.service.
