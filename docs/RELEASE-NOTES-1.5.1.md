# πClideaN 1.5.1

A 16-track Euclidean and step sequencer for Akai Force and MPC, featuring Patternarium pattern import and advanced modulation.

## What's new

- New “façade” interface: large knobs, lane pads in their own colours, MOD graphs computed by the engine, the next pattern blinking on BANK.
- Step tools TRIG, ACCENT, FILL and SELECT: draw accents and FILL rolls by hand, and see them on PATTERN and on the 01–08 / 09–16 pages.
- SELECT shows STEP, VELOCITY, PROBABILITY and GATE of the chosen step, with an orange dot for its own settings and CLEAR STEP.
- SWING and FILL RATE on two levels: on BANK for the whole pattern (MIXED when lanes differ), and per lane in the new GROOVE block of the lane pages, also on Q-Links.
- RATCHET and DECAY are replaced by FILL rolls. Older projects open unchanged: an old ratchet plays as a roll at its lane’s FILL RATE. The MOD destination RATCHET becomes FILL RATE.
- VERSION A/B, PLAYHEAD and AUTO ROT are now on the PATTERN page; 1/2 and x2 were removed from the screen.
- Updated English and French manuals with Akai Force screenshots.

## Screenshots

Real Akai Force screenshots.

![PATTERN: accents and rolls](https://github.com/timomacquis/piClideaN-MPC/raw/v1.5.1/docs/images/1.5.1/accent.png)

![PATTERN in SELECT: settings of one step](https://github.com/timomacquis/piClideaN-MPC/raw/v1.5.1/docs/images/1.5.1/select.png)

![01–08: eight lanes and the lane groove](https://github.com/timomacquis/piClideaN-MPC/raw/v1.5.1/docs/images/1.5.1/lignes-autorot.png)

![BANK: patterns A–L, SWING and FILL RATE shown as MIXED](https://github.com/timomacquis/piClideaN-MPC/raw/v1.5.1/docs/images/1.5.1/bank.png)

## Compatibility

UID and the order of the 4 096 published parameters are unchanged. The SDK ZIP includes ARMv7 (Gen1) and ARM64 (Gen2). Gen1 was installed and tried on Akai Force. Gen2 was compiled and checked on PC; hardware validation remains pending. No comparative RAM or CPU measurement is claimed.

## Installation

Back up the existing plugin folder outside `VST2 Plugins`, verify the ZIP checksum, replace the complete folder and restart MPC.

[Downloads and checksums](https://github.com/timomacquis/piClideaN-MPC/releases/tag/v1.5.1) · [Installation](INSTALLATION.md) · [User manual](USER-MANUAL.md) · [Mode d’emploi](MODE-EMPLOI.md)
