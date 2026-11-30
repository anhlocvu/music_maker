# MIDI Strings Realism: `CC1` / `CC11` Shaping, Attack Offset & SoundFont Execution

Realistic sampled strings require pairing acoustic arranging rules with controller behavior, attack compensation, articulation switching, and clean toolkit rendering (*Modwheel Guide*, *Garritan GPO4*, *Spitfire SSO/Albion*, *VSL VI/Appassionata*, *EW Opus*, *UVI Orchestral Suite 2*).

---

## 1. The MIDI Controller Triangle: `CC1`, `CC11`, `CC7`, and `CC21`

| Controller | Function Across Professional Libraries | Practical Producer Usage |
|---|---|---|
| **`CC1` (Mod Wheel)** | **Timbral Dynamic Crossfade** (`pp <-> ff` layer morphing + bow pressure/brightness; triggers vibrato crossfade or Sus+Short intensity in Garritan `Sus+Short AG`) | Draw smooth hairpin curves across long sustained chords and soaring legato lines; `CC1` changes *tone color and bow intensity*, not merely volume |
| **`CC11` (Expression)** | **Linear Output Trim** inside channel `CC7` (`0..127` master scale); drops cleanly all the way to **`0` silence** past room tone / bow hiss | Shape deep fade-ins (`nihil` -> `pp`), soft breath tapers between phrases, and micro-ducking behind lead vocals without altering `CC1` dynamic timbre—or combine `CC1 + CC11` on dramatic `mp -> ff` swells |
| **`CC7` (Channel Volume)** | Coarse channel mixer fader (`static mixing headroom`) | Keep fixed as ensemble mix balance (typically `90–115` headroom); never automate `CC7` continuously for musical swells |
| **`CC21` / `CC2` / `CC3`** | **Vibrato Depth Crossfade** (varies by library: `CC21` in Spitfire, dedicated vibrato matrix axes or `perf interval vib/novib` in VSL, `vib/soft/intense` in UVI) | Enter sustained notes softly (`senza/low vibrato`) and swell vibrato depth (`0 -> 70–100`) on held emotional beats |

### SoundFont (`.sf2`) vs Deep-Sampled Library Behavior

- Most standard GM / GeneralUser / orchestral `.sf2` banks map note timbre to **Note-On Velocity** and overall channel loudness to `CC7`/`CC11`—they typically lack multi-layer `CC1` crossfading during a single held note.
- Therefore, in **`.sf2` / SoundFont arrangements**, shape phrase arcs by balancing **per-note Velocity curves** (`crescendo` rises cleanly across melodic peaks and string runs), using **`CC11` / volume automation envelopes** cautiously where supported, selecting dedicated slow-attack String Ensemble presets (`Slow Strings` / `Strings`) vs fast-attack `Marcato`/`Tremolo`/`Pizzicato` presets, and relying on **full-sustain gates + staggered common-tone ties + micro-overlaps** so no mechanical silence occurs between chords.

---

## 2. Attack Latency Compensation & Rhythm Timing

Bowed acoustic instruments naturally lag slightly behind the metric grid as string friction builds full resonance (*Spitfire Tightness*, *Modwheel Guide*, *Stewart*):

1. **Why Strings Sound "Late" on the Grid**:
   - The physical scrape/rosin bite begins slightly *before* the perceived harmonic bloom peaks.
   - Choking sample start (`Tightness`) cures timing slop at the cost of cutting away natural bow realism.
2. **Pre-Shift / Negative Offset Strategy**:
   - Preserve full natural bow transient attack and nudge sustained pad/legato note entries slightly early ahead of the beat (more ahead on slow lush swells than on agile lyrical melodies, while keeping `spiccato`/`pizzicato` tight on or near the rhythmic grid to lock with kick/snare).
   - Never apply one uniform static offset blindly across `slow sustain` and crisp `spiccato` tracks—shape entry offset by each patch's attack slope.

---

## 3. Legato Scripting, Overlap & Velocity-Zone Switching

Sample engines detect phrasing mode directly from MIDI note overlap and velocity transitions (*VSL*, *Spitfire Performance Legato*, *EW Opus*, *UVI*, *Garritan*):

- **Monophonic Legato Thresholds**:
  - Overlap adjacent melodic notes slightly (`~0.02–0.05` beats) so scripts trigger genuine sampled slurs/portamento transitions instead of re-bowed detached attacks; VSL leaves a `~50 ms` gap ceiling before breaking into detached phrase starts.
  - **Voice Discipline**: True monophonic legato patches sound only one voice at a time—split polyphonic chords across distinct `VnI`, `VnII`, `Va`, `Vc`, `Cb` mono-lines (one line per section!) rather than dumping 4-note keyboard chords into a mono-legato patch.
- **Velocity-Controlled Transition Zones (*Spitfire Performance Legato*)**:
  - Opening Phrase Attack: `vel 1–9` smooth soft breathy start; `10–127` escalates through `spiccato`/`staccato` bite layers.
  - Slow Intervallic Connections: `vel 1–19` activates **portamento slide**, `20–84` triggers standard **fingered slurred legato**, `85–127` engages heavier **bowed legato**.
  - Fast Passages & Runs: `vel 1–84` triggers agile **fingered run transitions**; `85–127` adds sharper rhythmic accent.
- **Round-Robin & Anti-Machine-Gun Discipline**:
  - Repeated notes at identical velocity (`8ths`/`16ths` ostinatos) trigger robotic "machine gun" artifacts unless engines cycle round robins (`4–8 RRs`), alternating up-bow/down-bow keyswitches (`Garritan D1 alternating / D#1 up / E1 down`), or human velocity micro-variance (`+-4..8` velocity accent pattern matching strong/weak meter beats).

---

## 4. Sustain Pedal (`CC64`) Behavior on Strings: Library vs `.sf2` Truths

Never blindly copy piano `CC64` pedal patterns onto orchestral strings without knowing what the target engine does with `CC64`:

1. **Deep-Sampled Polyphonic / Legato Kontakt & VSL Patches**:
   - Many solo/section Kontakt legato scripts **intercept `CC64`** or ignore standard damper resonance cleanly—blindly holding `CC64` across melodies can trap overlapping notes into unnatural portamento smears or prevent phrase resets.
   - Exceptions where `CC64` has an explicit custom job:
     - **Garritan GPO (`SusLeg`)**: Uses `CC64` (`CC68` in notation mode) as **Pedal Legato**—holding pedal while stepping notes binds smooth legato slur transitions.
     - **UVI Orchestral Suite 2 (`On Pedal`)**: Uses `CC64` to switch on-the-fly between **Legato** and **Portamento** modes.
2. **GeneralUser / Studio `.sf2` Polyphonic Ensembles**:
   - Polyphonic `.sf2` string patches respond to `CC64` by extending envelope sustain cleanly across note releases—useful specifically when smoothing slow pop-ballad polyphonic string pads alongside common-tone ties, provided the pedal clears cleanly *at* major dissonant root changes rather than leaving clashing minor-2nd mud behind (`midi_map.md` ballad templates regularly pair long overlapping sustains with gentle `ped` spans).

---

## 5. Arrangement-to-Studio Continuity Principles *(For Internal Toolkit Realization)*

When realizing string blueprints inside `soundfont-music`, eliminate choppiness and render sweeping runs cleanly:
- **Zero-Gap Pad & Polyphonic Continuity**: Set full-sustain gates (`>= 1.0`) so individual chord strikes (via `note("C4+E4+G4", ...)` or `seq(...)`) avoid `0.98` pre-barline snips, OR build connected chord progressions via tied common tones (`legato_chords(..., tie_common=True, overlap=0.05)`):
  - Common-tone tying merges **identical MIDI pitches** (`e.g., C4 -> C4`, not octave-displaced `C4 -> C5`) across consecutive bars into one continuous held bow with zero mid-note re-attack.
  - Overlapping non-common moving voices (`~0.04–0.08` beats) lets leaving pitches release softly after incoming pitches bloom.
  - Engage `CC64` pedal intervals only on sparse polyphonic `.sf2` ballad pads after the previous chord's overlap releases; keep `CC64` off during dense harmonic motion or mono legato lines.
- **Fast Sweeps & Scalar Pickups**: Realize rapid diatonic, pentatonic, whole-tone, or chromatic sweeps with smooth crescendo velocity ramps, slight stepwise overlaps, and sustained target-note arrivals (`string_run(...)`, chaining `Vc -> Va -> VnI` overlapping pickups for multi-octave relays).
- **Individual Lines Over Block Chords Whenever Possible**: Splitting `VnI`, `VnII`, `Va`, and `Vc` onto dedicated monophonic/divisi voices with full sustain gates, complementary dynamic swelling, and distinct octave registers avoids homogeneous organ-block monotony and prepares clean centered stems for DAW mixing.
