# πClideaN

**Version 1.4.3**

A 16-track Euclidean and step sequencer for Akai Force and MPC, featuring Patternarium pattern import and advanced modulation.

![PATTERN LINE](docs/images/Remote%20Screen%202026-12-07%2018.32.36.png)

Build evolving rhythmic and melodic patterns with sixteen independent lanes, per-step expression, scales and a native touch interface. Drive synthesizers, drum instruments and sample tracks through the plugin’s dedicated MIDI output.

## What's new in 1.4.3

- BANK with twelve pattern slots and Patternarium kit import.
- New light interface and updated lightweight MOD page.
- Gen1 build installed on Akai Force; Gen2 compiled and checked on PC, not validated on hardware.

[Release history](https://github.com/timomacquis/piClideaN-MPC/releases) · [Version 1.4.3](https://github.com/timomacquis/piClideaN-MPC/releases/tag/v1.4.3)

## Features

- Light touch interface with compact selection panels.


- Per-line rhythmic A/B variants, COPY A → B and guided ALTER.
- Separate VAR and two-stage RAND controls, with no long press.
- Compact, attributed rhythmic preferences derived offline from Groove MIDI Dataset.
- Native presets, Patternarium pattern import and contextual physical Q-Links.


- Scale and mode assignment across sixteen lanes, with a selectable root and register.
- RAND, ALTER and RDM 8 cap generated trigger density at 75%. RDM 8 coordinates lanes 01–08 and preserves notes and MUTE states; 09–16 stay untouched.
- Native choice panels for modulation settings, scales and playback direction.


- Four independent modulation slots, each with two LFOs and a bipolar MIX control.
- Eleven waveform/generator choices, with cross-LFO rate, depth and offset modulation.
- Cached background waveform previews and streamlined track graphics.
- Static four-bar waveform previews, configurable destinations and threshold-based Note On.
- One CONFIG page for all sixteen MIDI notes and GATE / HOLD modes.

- Sixteen lanes with 1–32 steps each.
- Euclidean Steps, Hits and Rotate controls, with seven rhythmic divisions, including triplets.
- Selective randomization of lane parameters with a two-stage RAND control.
- Per-lane velocity, probability, velocity humanization and gate length.
- Per-step velocity, probability, GATE, ratchet and ratchet decay, with full purple lock indicators.
- Forward, reverse, two pendulum modes and shuffled traversal.
- Automatic pattern rotation at a configurable cycle interval.
- Per-lane GATE / HOLD for short hits and sustained notes.
- Touch selection, note drawing, contextual erase, mute and solo.
- Rounded controls and inset circular status indicators across the plugin pages.
- Read-only LINE references in EDIT, with per-step controls kept active.
- Dimmed lane selectors for explicitly muted lanes, preserving selection and activity feedback.
- Azure activity pulses on all sixteen lane buttons during playback.
- Eight contextual Q-Link controls and native project state storage.
- Independent MIDI client, output port and scheduling queue for each instance.

The plugin generates MIDI only. Use a separate target instrument or sample track to produce sound.

## Screenshots

### BANK

![BANK](docs/images/Remote%20Screen%202026-12-07%2018.31.22.png)

### Patternarium import

![Patternarium import](docs/images/Remote%20Screen%202026-12-07%2018.31.48.png)

### PATTERN LINE

![PATTERN LINE](docs/images/Remote%20Screen%202026-12-07%2018.32.36.png)

### Selective RAND

![Selective RAND](docs/images/Remote%20Screen%202026-12-07%2018.33.24.png)

### PATTERN EDIT

![PATTERN EDIT](docs/images/Remote%20Screen%202026-12-07%2018.34.31.png)

### MOD

![MOD](docs/images/Remote%20Screen%202026-12-07%2018.36.54.png)

### Modulation destination

![Modulation destination](docs/images/Remote%20Screen%202026-12-07%2018.37.04.png)

### Waveform selection

![Waveform selection](docs/images/Remote%20Screen%202026-12-07%2018.37.16.png)

### 01–08

![01–08](docs/images/Remote%20Screen%202026-12-07%2018.38.34.png)

### Playback direction

![Playback direction](docs/images/Remote%20Screen%202026-12-07%2018.38.41.png)

### CONFIG

![CONFIG](docs/images/Remote%20Screen%202026-12-07%2018.38.56.png)

### Scale selection

![Scale selection](docs/images/Remote%20Screen%202026-12-07%2018.39.30.png)

## Download and setup

One SDK package includes both architectures. Both builds use πClideaN **1.4.3**.

| Device generation | Architecture | Download | Installation |
| --- | --- | --- | --- |
| **Gen1 / Force** and **Gen2** | **ARM32** + **ARM64** in one folder | [piClideaN-1.4.3-mpc-sdk.zip](https://github.com/timomacquis/piClideaN-MPC/releases/download/v1.4.3/piClideaN-1.4.3-mpc-sdk.zip) | [Installation guide](docs/INSTALLATION.md) · [Gen2 guide](docs/INSTALLATION-GEN2.md) |

Unzip, copy the folder **`Timo - VST - πClideaN`** into **`VST2 Plugins`** at the root of a drive (User Memory: `/sdcard/VST2 Plugins`), then restart MPC. This is the installation method defined by Akai's plugin SDK. Gen2 packages are built from the same sources with the Live III skin workaround and await device validation. Thanks to Thomas Phillips for the original Gen2 port.

## Documentation

- [User manual (EN)](docs/USER-MANUAL.md) · [Mode d'emploi (FR)](docs/MODE-EMPLOI.md)
- English illustrated manual · [PDF](docs/piClideaN-1.4.3-User-manual-EN.pdf) · [Offline HTML](docs/USER-MANUAL.html)
- [Manuel HTML autonome (FR)](docs/MODE-EMPLOI.html)
- For either HTML manual, use **Download raw file**, then open the downloaded file in your browser.
- [Release notes 1.4.3](docs/RELEASE-NOTES-1.4.3.md)
- [MIDI engine](docs/ENGINE.md)
- [Implementation](docs/IMPLEMENTATION.md)
- [Build from source](docs/BUILD.md) · [Release procedure](docs/RELEASING.md)
- [Third-party notices](THIRD_PARTY.md)

## Repository layout

```text
src/                MIDI engine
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
