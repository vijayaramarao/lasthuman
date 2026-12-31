# Last Human OS

A communications environment running on Linux, with a local mobile and desktop interface. Reticulum is the networking foundation, not a fork. Keep existing Sideband clients operational. Package a bootable appliance only after the installer and recovery procedure are repeatable.

## Delivery plan

1. Station: bring Watch, weather, offline maps, notes, files, check-ins and optional local intelligence into one home screen. Show timestamps, power, receiver health and per-contact reachability separately. Pair via expiring QR invitations, verify identities in person and support revocation. Keep admin functions separate. Test a restart and a restore with a second operator.
2. Calls: start with two foreground browsers on trusted local HTTPS. Use authenticated local signalling and WebRTC without external ICE services. Test OnePlus to laptop on an isolated LAN with mobile data off. Verify two-way audio/video, mute, camera off, hang-up, denied permissions and failed connections. Add hold-to-talk with release on focus loss, then group floor control. Evaluate LXST separately for Reticulum voice.
3. Messaging: LXMF text, voice notes and resumable files with byte checks. Distinguish queued, delivered and human acknowledgement. Test interruption, expiry and replay after restart. Keep Sideband as an independent fallback if Station fails; develop a standalone Android client next.
4. Emergency view: opt-in check-ins, offline instructions, missed-contact plan, power saving and labelled drills. Preserve timestamps and expire stale requests. Never claim dispatch. Test without upstream connectivity, then lose the router and rehearse the paper fallback.
5. Radio: keep APRS receive-only and Meshtastic monitoring distinct from RNode transport. Test two compatible radios in the field before advertising range. Never bridge private traffic automatically.
6. Distribution: offline dependency pack, signed updates, rollback, encrypted identity backups and recovery drills. Pilot with households before team deployments.

## First implementation

contact_modes.py is an isolated recommendation policy, not a network probe. Feed only current, authenticated, per-peer observations; invalidate them on link changes. Never infer contact from a connected radio. No automatic sends or conversion of private media. Recheck at send time.
