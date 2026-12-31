# Contributing to Last Human

No radio, coding experience or public location required. A failed installation with clear steps is useful evidence.

## Support the OS preview

A useful contribution can be a single sentence: “I followed step 5 and couldn’t tell which address to enter.” [Run the USB drill](OS.md), then [file a field report](https://github.com/vijayaramarao/lasthuman/issues/new?template=field-test.md). Tell us what failed as well as what worked.

- **Families and schools:** try the instructions in pairs. Suggest clearer words or translate a step.
- **Radio clubs:** help organise a two-node trial. Record link settings and aggregate delivery counts, not locations or identities.
- **IT teams:** lend a test bench or time for a supervised drill on an isolated network. Share a sanitised recovery checklist.
- **Developers:** start with keyboard navigation, clearer call setup or hardware compatibility reports. Describe the smallest reproducible case before proposing a change.

To offer testing time, equipment access or a workshop, open an issue titled “Support offer” describing the resource, not personal contact or shipping details. No payment is required. If the project helps you, star it and teach one other person the drill.

## Choose a first contribution

- **Ten minutes:** try the [demo](https://lasthuman.co/#demo) on a small screen or with a keyboard. Report one confusing instruction and suggest a replacement.
- **One phone and Linux:** follow [INSTALL.md](INSTALL.md) literally. Tell us the first step where you had to guess.
- **One computer:** reproduce a simulated outage with Lab. Add a regression test or improve an error message.
- **Radio operators:** compare aggregate packet counts or test a synthetic fixture. Separate locally received packets from simulations and relays.

Check the [roadmap](ROADMAP.md) and [open issues](https://github.com/vijayaramarao/lasthuman/issues) first. For a new idea describe who needs it, which dependency it removes and how to test it.

## Submit a field report

[Open an issue](https://github.com/vijayaramarao/lasthuman/issues/new) with:

    Version / OS / device class:
    Network: local LAN, isolated LAN, simulation, or radio reception
    Steps and command:
    Expected / observed:
    Repeatability and approximate delay:
    What helped or what was unclear:

Redact identities, keys, operator tokens, callsigns, addresses, coordinates and private messages. For a sensitive security issue, use GitHub private vulnerability reporting if available. Otherwise request a private contact without posting technical details.

## Code or documentation

Fork the repository on GitHub. Replace YOUR_NAME with your GitHub username.

    git clone https://github.com/YOUR_NAME/lasthuman.git
    cd lasthuman
    git switch -c improve-first-run
    ./install.sh
    .venv/bin/python -m unittest -v
    LH_TEST_GIT=1 .venv/bin/python smoke.py

Use Python 3.14, venv and Git on Linux. For radio changes also run:

    .venv/bin/python -m pip install meshtastic==2.7.11 aprslib==0.7.2 pillow==13.0.0
    .venv/bin/python bridge_check.py
    .venv/bin/python aprs_check.py

These fixtures need no physical radio. Keep runtime data out of Git. Review the diff, stage only your intended files, commit and push your branch. Open a pull request against main with the problem, change, test results and any privacy or network implications. Label simulated results. Include dates and version numbers for field evidence.

Keep changes focused. Preserve sender checks and offline operation. Only submit work you can share under the [applicable licences](LICENSING.md).
