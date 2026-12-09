# πClideaN

**Version 1.5.1 ·** Sixteen-lane Euclidean and step MIDI sequencer for Akai Force and MPC · [Release notes](docs/RELEASE-NOTES-1.5.1.md)

![PATTERN in TRIG: lane A01, its expression and Euclidean settings](docs/images/1.5.1/trig.png)

## Features

- **“Façade” interface**: large knobs on raised plates, lane pads in their own colours, MOD graphs computed by the engine.
- Sixteen lanes with 1–32 steps each, independent length, division and groove: polymeters that drift and meet again.
- Euclidean LENGTH, HITS and ROTATE, with seven divisions including triplets (1/32 to 1/2).
- **Step tools TRIG, ACCENT, FILL and SELECT**: draw hits, accents (velocity 127) and FILL rolls by hand; they show on PATTERN and on the lane pages.
- SELECT edits one step: STEP, VELOCITY, PROBABILITY and GATE, an orange dot for its own settings, CLEAR STEP.
- **SWING and FILL RATE on two levels**: for the whole pattern on BANK (MIXED when lanes differ), or per lane in the GROOVE block of the lane pages.
- BANK: twelve patterns A–L with chaining, the next pattern blinking, COPY / PASTE / CLEAR, MASTER velocity.
- Patternarium import (`.mtpreset`): patterns A–L with accents, FILL rolls, swing and triplets; 150 factory presets.
- Per-lane velocity, probability, humanize and gate; GATE / HOLD per lane.
- Selective two-stage RAND, per-lane A/B versions with guided ALTER, and RDM 8 for lanes 01–08 together.
- Four modulation slots, each with two LFOs, eleven shapes, cross-LFO modulation, MIX, and destinations including FILL RATE and threshold-based Note On.
- Forward, reverse, two pendulum modes and shuffled playhead; automatic rotation that carries accents, rolls and step settings along.
- Scales and modes across the sixteen lanes, with a selectable root and register.
- Contextual Q-Links on every page, native presets and project state storage.

The plugin generates MIDI only. Use a separate target instrument or sample track to produce sound.

## Screenshots

Real Akai Force screenshots, version 1.5.1.

### BANK — twelve patterns, chains, pattern swing and fill rate

![BANK](docs/images/1.5.1/bank.png)

### PATTERN — accents and rolls

![PATTERN in ACCENT](docs/images/1.5.1/accent.png)

### PATTERN — SELECT, settings of one step

![PATTERN in SELECT](docs/images/1.5.1/select.png)

### 01–08 — eight lanes, playhead, rotation and lane groove

![01–08](docs/images/1.5.1/lignes-autorot.png)

### MOD — two LFOs per slot

![MOD](docs/images/1.5.1/mod.png)

### CONFIG — MIDI notes, GATE / HOLD and scales

![CONFIG](docs/images/1.5.1/config-gamme.png)

### Patternarium import

![IMPORT KIT](docs/images/1.5.1/import.png)

### Selection panels

![Scales](docs/images/1.5.1/panneau-gamme.png)

![Playhead](docs/images/1.5.1/panneau-playhead.png)

## Download and setup

Choose the folder for your device. Both builds use πClideaN **1.5.1**.

| Device generation | Architecture | Download | Installation |
| --- | --- | --- | --- |
| **Gen1 / Force** and **Gen2** | **ARM32** + **ARM64** in one folder | [piClideaN-1.5.1-mpc-sdk.zip](https://github.com/timomacquis/piClideaN-MPC/releases/download/v1.5.1/piClideaN-1.5.1-mpc-sdk.zip) | [Installation guide](docs/INSTALLATION.md) · [Gen2 guide](docs/INSTALLATION-GEN2.md) |

Unzip, copy the folder **`Timo - VST - πClideaN`** into **`VST2 Plugins`** at the root of a drive (User Memory: `/sdcard/VST2 Plugins`), then restart MPC. This is the installation method defined by Akai's plugin SDK. Gen2 packages are built from the same sources with the Live III skin workaround and await device validation. Thanks to Thomas Phillips for the original Gen2 port.

## Documentation

- [User manual (EN)](docs/USER-MANUAL.md) · [Mode d'emploi (FR)](docs/MODE-EMPLOI.md)
- Illustrated manuals 1.5.1: [PDF (EN)](docs/manuals/1.5.1/piClideaN-1.5.1-User-manual-EN.pdf) · [PDF (FR)](docs/manuals/1.5.1/piClideaN-1.5.1-Mode-emploi-FR.pdf) · [HTML (EN)](docs/manuals/1.5.1/piClideaN-1.5.1-User-manual-EN.html) · [HTML (FR)](docs/manuals/1.5.1/piClideaN-1.5.1-Mode-emploi-FR.html)
- For either HTML manual, use **Download raw file**, then open the downloaded file in your browser.
- [Release notes 1.5.1](docs/RELEASE-NOTES-1.5.1.md)
- [MIDI engine](docs/ENGINE.md)
- [Implementation](docs/IMPLEMENTATION.md)
- [Build from source](docs/BUILD.md) · [Release procedure](docs/RELEASING.md)
- [Third-party notices](THIRD_PARTY.md)

## Repository layout

```text
src/                MIDI engine
src/skin/           Interface images (built by scripts/facade_assets.py)
scripts/            Parameter, skin, build and package tools
docs/               User and developer documentation
reference/          Skin schema, note map and font inputs
third_party/        Pinned wrapper, generator and ALSA headers
licenses/           Dependency license notices
params.json         Parameter definitions
params.lock         Fixed parameter indices
vst.json            Plugin build configuration
```

## Requirements

Akai MPC OS 3.10.1 or later with **Preferences → Enhancements (Beta) → Enable Enhancements** and **External Plugin Support** switched on. Tested on an Akai Force (Gen1). The plugin folder must be on a drive that allows executable plugins; the internal User Memory always does.

## License

MIT. See [LICENSE](LICENSE) and [THIRD_PARTY.md](THIRD_PARTY.md).
