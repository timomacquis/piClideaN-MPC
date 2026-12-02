# πClideaN 1.4.2

- **MicroTonic import, as MicroTonic plays it** (rules measured for πToresQ): imported hits use velocity **64**, **127** on accents (was 100 / 127). This matches the reworked πToniC 1.3.0 engine, whose velocity response follows MicroTonic.
- **Swing**: the file's swing is applied to lines 1–8 (odd steps delayed by Swing/200 of a step).
- **FILL rolls**: FILL steps play ⌈FILL RATE⌉ hits spaced by step/FILL RATE, each 64/FILL RATE softer; a roll may run into the next step, as in MicroTonic.
- **Triplets**: `.mtpreset` files in 1/8T or 1/16T are accepted (they were refused). DIVISION gains 1/16T and 1/8T; the DIVISION Q-Link steps through 1/32, 1/16T, 1/16, 1/8T, 1/8, 1/4, 1/2.
- Factory bank (INIT + the 150 Patternarium kits of πToniC) regenerated with these rules.
- Swing, FILL RATE and FILL steps are saved with the project; no on-screen editor yet.

UID, 4 096 published parameter indices and their ranges, MIDI routing are preserved; 1.4.1 projects load unchanged. Gen2 remains untested on hardware.
