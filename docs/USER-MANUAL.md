# πClideaN — User Manual

Version 1.5.1

Real Akai Force screenshots, “façade” interface 1.5.1. [PDF manual](manuals/1.5.1/piClideaN-1.5.1-User-manual-EN.pdf) · [Mode d’emploi français](MODE-EMPLOI.md).

## 1. Overview

πClideaN is a MIDI instrument: it produces no audio. Its dedicated MIDI output drives synthesizers, drum instruments and sample tracks.

This hybrid sequencer combines Euclidean pattern generation, step-by-step editing, accents, rolls, per-step settings, selective randomization and probability.

Auto-rotation, different playback directions and LFO modulation let patterns and their triggers evolve.

Each of its sixteen lanes has an independent pattern length, rhythmic division and groove.

Patterns can loop for different durations while staying synchronized to the tempo, creating polymeters and evolving rhythmic offsets.

Six pages: BANK, PATTERN, MOD, 01 - 08, 09 - 16 and CONFIG.

Pads **A01–A16** select a lane. The selected lane is recalled by the large pad on the left of PATTERN and by the LANE title.

## BANK

![BANK](images/1.5.1/bank.png)

A preset holds a bank of twelve **patterns A–L**. Each pattern stores the complete state of the sixteen lanes.

When stopped, tap a letter to recall the pattern. During playback it waits for the end of the current pattern and its light blinks orange. The small **>** buttons chain neighbouring patterns.

**LENGTH** and **STEP RATE** give the reference length and division to all sixteen lanes.

**SWING** and **FILL RATE** are pattern settings: turning the knob gives all sixteen lanes the same value. **MIXED** shows that some lanes have their own value, set on their page (see 01 - 08 / 09 - 16). The last value touched wins.

**MASTER** scales MIDI velocities from 100% to 0%. **COPY PATTERN**, **PASTE PATTERN** and **CLEAR PATTERN** copy, paste or clear a pattern.

**IMPORT KIT** opens the Patternarium collection.

![IMPORT KIT](images/1.5.1/import.png)

## 2. Connect a target

Choose the sounds you want to play. πClideaN supplies the rhythm.

Load πClideaN on a plugin track, then load the target on another track: a synthesizer, drum instrument or Drum Track.

On that target, select this MIDI input:

`piClideaN MPC Out`

Receive **channel 1** or all channels. Each plugin instance has its own port; additional ports are numbered.

Open CONFIG and assign each lane’s **MIDI NOTE** to a pitch or target sound.

For melodic patterns, choose a **SCALE** and **START** note, then **APPLY**. For drums, match the MIDI notes to the kit’s pads.

The default notes are **36–51**. All output uses channel 1.

Press Play on the host. πClideaN follows its tempo, position and loops.

Use distinct notes for independent sounds, and avoid receiving the same output through two routes.

## 3. PATTERN — build a lane

![PATTERN](images/1.5.1/trig.png)

Tap a pad **A01–A16**. The top of the page sets the whole lane; the grid shows its 32 steps.

### Shape the rhythm

The STEPS row sets the pattern:

**LENGTH** chooses its length: 1–32 steps.

**HITS** spreads 0–LENGTH hits across that length.

**ROTATE** moves the generated pattern around its cycle.

**DIVISION** sets the pace of each step: 1/32, 1/16T, 1/16, 1/8T, 1/8, 1/4 or 1/2 note (T = triplet).

Try different lengths and divisions on different lanes to hear their cycles meet and drift apart.

Manual trigger edits override the generated pattern. Data beyond the current length stays stored.

### Give it expression

The LANE row shapes how the lane plays:

**VELOCITY** sets the strength of its hits: 1–127.

**PROBABILITY** lets some hits take a chance: 0–100%, roll included.

**HUMANIZE** varies velocity by up to the chosen amount: 0–50, once per step.

**GATE** sets how long notes stay held: 10–95% of a step. It applies in GATE mode; see CONFIG for HOLD.

### Play with the lane

**MUTE** silences the lane.

**SOLO** lets you listen to one or more lanes together. Mute takes precedence.

The lane’s **PLAYHEAD** and **AUTO ROT** are also on this page (details under 01 - 08 / 09 - 16).

## 4. TRIG, ACCENT, FILL, SELECT — work on a step

![ACCENT](images/1.5.1/accent.png)

The four tools below the knobs decide what tapping a step does.

**TRIG** adds or removes a hit.

**ACCENT** adds or removes an accent: the hit plays at velocity 127 and a **light bar** appears at the top of the step. On an empty step, the hit is created with its accent.

**FILL** adds or removes a roll, shown by **two dots**. The step repeats its note several times at the lane’s **FILL RATE** (2 to 8 hits per step), each softer. On an empty step, the hit is created. A roll only plays on a step that has a hit.

**SELECT** chooses a step without changing it. Its frame turns orange and the top of the screen belongs to it:

![SELECT](images/1.5.1/select.png)

**STEP** chooses the step (Q1).

**VELOCITY** replaces its lane velocity: 1–127.

**PROBABILITY** replaces its lane probability: 0–100%. The two probabilities are not multiplied.

**GATE** sets its duration: 10–95% of the step. HOLD takes priority.

A setting of the step’s own lights an **orange dot** on its knob and at the bottom right of the step. An accent does not count as a setting: its bar already shows it.

**CLEAR STEP** clears the step’s settings and keeps the hit, the accent and the roll.

Edits are immediate; there is no undo.

## 5. RAND, VAR and RDM 8

### Selective RAND

Keep what you like. Let chance explore the rest.

Press **RAND** once to open selection. The button turns green.

Tap the knobs you want to vary. They turn **green**; their values stay unchanged for now.

Press **RAND** again to apply the randomization. Only selected parameters change, then selection closes.

All eight lane knobs can be selected. With nothing selected, nothing changes. Choosing another lane or tool cancels selection. Q-Links pause during selection.

A new LENGTH respects unselected HITS and ROTATE. If RAND changes LENGTH, HITS or ROTATE, manual trigger overrides are cleared; accents, rolls and step settings stay on their step number.

A random result can equal the previous value.

RAND, ALTER and RDM 8 limit generated active steps to **75% of each lane length**, rounded down (12/16, 24/32). Manual editing remains unrestricted. If the density constraint is impossible, the lane stays unchanged and selection closes. A one-step generated lane is silent.

### ALTER and A/B — develop a lane

![VARIATIONS](images/1.5.1/pc-variations.png)

*PC preview of the panel.*

Tap **VAR** to open VARIATIONS.

Select **LENGTH, HITS, ROTATE and/or DIVISION**, then choose **LIGHT, MEDIUM or FREE**. **ALTER** compares bounded candidates for resemblance, cyclic anchors, density and spacing.

**VERSION A / B**, on the page as in the panel, switches between two rhythmic versions of the selected lane. First use starts with matching versions. Edits belong to the selected version.

**COPY A > B** replaces B with A and selects B. It is a useful way to make a safe starting copy.

Starting from **A**, **ALTER** preserves A and places its result in B. Starting from **B**, another ALTER develops B while keeping A. **CLOSE** returns to PATTERN with the selected version still active.

**LIGHT** stays close to the starting rhythm. **MEDIUM** allows larger changes. **FREE** explores more widely; protected values and density limits still apply. FREE does not mean a completely unrestricted reset.

A/B switches immediately, rather than waiting for the next bar. Held notes owned by that lane are released.

A/B stores rhythm, accents, rolls and step settings. Notes, lane settings, MUTE/SOLO, HOLD, traversal and MOD stay shared. Incompatible protections or density constraints leave the lane unchanged.

### RDM 8 — generate eight patterns together

Tap **RDM 8**, then **APPLY**. **CANCEL** changes nothing.

Lanes **01–08** are generated together using shared timing occupancy to favour anchors, responses and space. **09–16 remain untouched.**

On 01–08, step edits and A/B reset; Velocity/Probability return to 100, Humanize to 0 and Gate to 50. HOLD, Solo, traversal and autorotation reset; MOD slots assigned to those lanes return to NONE/OFF.

A preserved SOLO on 09–16 can keep the new 01–08 lanes inaudible.

**MUTE**, **MIDI pitches** and the **applied scale** are preserved. Search runs in the background; changing context during calculation may discard its result.

A useful starting point: generate eight lanes with RDM 8, keep unwanted lanes muted, then use VAR to develop one lane at a time.

## 6. MOD — dual LFO modulation

![MOD](images/1.5.1/mod.png)

Add movement to a lane, or let a waveform create its own triggers.

Choose **MOD 1–MOD 4**, then assign a lane with **LANE**.

Each lane can use one slot. By default, every slot is **NONE** and both LFOs are **OFF**. An orange dot on a lane pad marks a modulated lane.

Selecting MOD does not change the lane selected in PATTERN.

### Build the movement

Switch the LFO **ON** and choose a shape:

Sine, Triangle, Ramp Up, Ramp Down, Square, Sample & Hold, Random Smooth, Free Curve, Random Walk, Random Loop or Bounce.

**SQUARE** adds pulse width. **RANDOM WALK** adjusts random step size. **RANDOM LOOP** sets loop length and evolution. **BOUNCE** adjusts gravity and restitution.

**SYNC** fits its cycle to the tempo: 1/16 note to 4 bars.

Without SYNC, set its frequency independently: 0.05–20 Hz.

**DEPTH** sets the modulation amount: −100 to +100. Negative values invert it.

**OFFSET** shifts its level. **PHASE** shifts its position within the cycle: 0–359°.

For **FREE CURVE**, draw your own shape with eight sliders.

Choose a **DESTINATION**:

NONE, Velocity, Probability, Humanize, Gate, **Fill Rate** or Note On.

**FILL RATE** varies the speed of the lane’s rolls, between 2 and 8 hits per step.

Parameter modulation affects playback. Your stored lane and step values remain intact.

### Chain the LFOs

Choose **LFO 2 RATE, DEPTH or OFFSET** as LFO 1’s destination, or the corresponding LFO 1 destination from LFO 2.

One shape then moves the other: for example, Random Walk can vary the depth of a note-triggering LFO.

Stored settings remain intact. Mutual modulation uses the previous control value and stays bounded.

### Mix the two shapes

Turn **MIX** toward the source you want to hear in the modulation:

- −100: LFO 1 only.
- 0: equal blend.
- +100: LFO 2 only.

Each LFO keeps its own destination. An enabled source set to NONE can still contribute to the mix.

### Let the LFO trigger notes

Choose **NOTE ON**, then set the threshold by dragging on the graph:

An upward crossing starts a note.

A downward crossing releases it.

While that note is held, step triggers on the same note/channel are suppressed.

The sequencer keeps advancing, then resumes at the next normal trigger after release.

### Read the curves

The previews show **four bars** at the current tempo.

Random shapes show an example, not the next played sequence.

OFF and inaudible lanes suspend phase. Re-enabling resumes from that phase without immediately firing a note already above threshold.

Reassigning a lane releases its previous LFO note.

## 7. Visual cues

Follow the rhythm by watching **A01–A16**: a pad lights up when a note of its lane is sent. Muted lanes, solo-excluded lanes, rests and probability-rejected hits do not light. This feedback represents MIDI activity, not measured sound.

Muted lane pads are pale. Selecting one does not unmute it.

**Coloured step:** hit, in its lane colour.

**Light bar at the top of the step:** accent.

**Two dots:** FILL roll.

**Orange dot at the bottom right:** setting of the step’s own.

**Dark frame:** playhead.

**Orange frame:** step chosen in SELECT.

**Blue button:** active mode or state. **Green:** RAND selection, AUTO ROT, pending APPLY.

## 8. 01 - 08 / 09 - 16 — playback, rotation and groove

![01–08](images/1.5.1/lignes-autorot.png)

Step back and watch eight lanes play together, with their accents and rolls.

Tap a pad to work on the lane with the controls on the right. **M** and **S** act on their own row.

### Change direction

Tap **PLAYHEAD** to open the direction panel. Choose a mode to apply it and close the panel; **CLOSE** keeps the current mode.

**FWD / REV:** travel forward or backward.

**PEND1:** go back and forth, repeating endpoints: 1–2–3–4–4–3–2–1.

**PEND2:** turn around without repeating endpoints: 1–2–3–4–3–2.

**URN:** visit every step once, in a shuffled order each cycle.

### Make the pattern rotate

Switch **AUTO ROT** on.

**SHIFT** chooses the movement: −8 to +8 steps. Negative values move in the opposite direction.

**EVERY** chooses the interval: 1–16 lane cycles. For example, SHIFT 1 and EVERY 2 rotate the pattern one step every two complete lane cycles.

A cycle follows the playback mode, not necessarily a host bar. Accents, rolls and step settings move with their hit.

**SHIFTED** and **CYCLE** show the accumulated rotation and the current lane cycle. **RESET PHASE** requests a fresh phase at the next step boundary during playback.

### Give the lane its groove

The **GROOVE** block sets the selected lane:

**SWING**: 0–100%. Odd steps are delayed.

**FILL RATE**: 2.00 x to 8.00 x, the roll speed of this lane.

The last value touched wins: a change on BANK sets all lanes to the same value again, and BANK reads **MIXED** while lanes differ.

## 9. CONFIG — MIDI notes and GATE / HOLD

![CONFIG](images/1.5.1/config.png)

Give each lane its sound and choose how it holds a note.

**MIDI NOTE** sets the output note: 0–127, with its Force note name, for example **36 · C1**.

The overview uses **DRUM**, with notes 36–51. Tap **GATE / HOLD** beside a lane to change its note behaviour. The screenshot shows HOLD on A01, A02 and A05; other lanes use GATE.

### Play a scale

![SCALE](images/1.5.1/config-gamme.png)

The **SCALE** list opens the scale panel. Choose DRUM, a scale or a mode.

**START** selects a complete starting note: root and octave.

The changed field turns green, along with **APPLY**. The pitches stay unchanged until APPLY.

Here, **Dorian mode** is prepared at **36 · C1**, but the sixteen note fields still contain the DRUM assignment. Pressing APPLY would assign the ascending scale; selecting a scale alone does not change playback.

**RESET** restores DRUM, notes 36–51, without changing patterns, accents, rolls, step settings or GATE/HOLD.

If sixteen notes exceed the MIDI range, lower START before applying.

### Short hits: GATE

**GATE** uses the note duration set in PATTERN.

At 120 BPM and 1/16 division, a step lasts 125 ms. GATE 50 holds it for 62.5 ms. In a roll, each hit is shortened so it does not overlap the next.

Normal host loop returns preserve independent lane cycles and note tails. Stop or a deliberate transport seek is a separate action.

### Let it continue: HOLD

**HOLD** keeps the note held until the lane’s next effective trigger. The old note is released before the new one starts.

Rests and probability-rejected hits leave it playing. Rolls retrigger; the final repeat remains held.

The Gate percentage stays stored but is inactive in HOLD.

Switching modes, Stop, Mute and Solo exclusion release owned notes.

HOLD suits long samples and sustained instruments. It cannot extend a finished sample: the target must respond to Note Off, which One Shot may ignore.

Use distinct notes for independent lanes. Shared note/channel combinations use overlap protection.

### COUNT-IN — match the host

Set **COUNT-IN** to match MPC’s own count-in setting:

- **OFF:** no additional wait.
- **RECORD:** wait when recording starts.
- **RECORD + PLAY:** wait when playback or recording starts.

This does not enable MPC’s metronome or count-in. It tells πClideaN when to hold back pattern and LFO notes. An eight-beat safety timeout prevents indefinite waiting if the settings differ.

## 10. Q-Links and automation

Reach for the Q-Links to play the controls directly.

| Page | Q-Links |
| --- | --- |
| BANK | Length · Step Rate · Swing · Fill Rate · Master |
| PATTERN · TRIG / ACCENT / FILL | Q1–Q4 Velocity, Probability, Humanize, Gate · Q5–Q8 Length, Hits, Rotate, Division |
| PATTERN · SELECT | Q1 Step · Q2 Velocity · Q3 Probability · Q4 Gate of the step |
| MOD | Q1–Q4 LFO 1 Depth, Offset, Phase, Threshold · Q5–Q8 the same for LFO 2 |
| 01 - 08 / 09 - 16 | Lane · Shift · Every · Swing · Fill Rate |

CONFIG uses touch and the data wheel. A focus outline shows what the wheel will change.

For host automation, use the dedicated lane and step parameters. Contextual aliases depend on selection. Step automation addresses stored source steps, which can move under rotation.

Host automation is separate from MIDI CC input: this plugin does not record or replay CC.

## 11. Presets, projects and playback

Start with **INIT** for sixteen silent lanes and the default notes, then draw hits or use RDM 8.

After INIT, the native **PRESET** menu offers the 150 Patternarium kits of πToniC, in the same order and with the same names. Loading a preset replaces the instrument’s current settings.

**IMPORT KIT** (BANK) loads the A–L patterns of a `.mtpreset` file and their chains onto lanes 01–08, with their accents, FILL rolls, swing and triplets. An imported hit plays at 64, an accent at 127. Imported accents and rolls can then be edited with ACCENT and FILL.

Found a rhythm you like? Save your own preset through the host’s native menu, or **save the host project**.

The saved instrument state includes patterns A–L, both A/B variants, accents, rolls, step settings, each lane’s groove, MIDI notes, applied scale, GATE/HOLD, COUNT-IN, playback settings and all four MOD slots.

**Since 1.5.1**, RATCHET and DECAY are removed in favour of FILL rolls. Older projects open unchanged: a ratchet plays as a roll at its lane’s FILL RATE, and DECAY is ignored. The step is converted as soon as it is edited.

Version 1.3.4 introduced an A/B state extension that older binaries cannot read: retain original project copies if you need to return to them.

Held notes and live LFO phases are not saved. Stop releases owned notes.

πClideaN does not create native clips, drive physical pad LEDs or produce audio.

### Rhythmic preferences

ALTER and RDM 8 use compact preferences extracted offline from Groove MIDI Dataset: cyclic spacing, compatible metric positions, densities and overlaps. Operation is entirely local to the instrument. This does not add swing, timing humanization or harmonic generation. [Details and credits](GROOVE-STATISTICS.md).

## Selection panels

Selectors open a panel over the dimmed current screen. Choose an option, or tap CLOSE without changing the setting.

![Scales](images/1.5.1/panneau-gamme.png)

![Playback direction](images/1.5.1/panneau-playhead.png)

![Modulation destination (PC preview)](images/1.5.1/pc-destination.png)
