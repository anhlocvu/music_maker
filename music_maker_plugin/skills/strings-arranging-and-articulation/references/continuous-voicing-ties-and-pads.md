# Continuous String Voicing, Barline Ties & Harmonic Pads

This reference resolves the single most common flaw in automated string writing—robotic gaps before barlines—and establishes studio/symphonic spacing, voice leading, staggered bowing, and multi-plane textural continuity.

---

## 1. Diagnosing & Eliminating Barline Cutoffs

When string chords restart rigidly on every downbeat and stop slightly early at barlines (`~98%` note gates or abrupt pedal lifts), the ensemble sounds like a chopped accordion rather than living bowed players. Real string sections eliminate barline seams through four coordinated mechanisms:

1. **Staggered Bowing Within Desks (*Berklee String Arranging*)**:
   - Real string players change bow direction (`down-bow` / `up-bow`) at staggered points across the section—one player on a desk plays down-bow while the desk partner plays up-bow.
   - Because bow turns happen out of phase across the section, a sustained chord never drops out simultaneously at a barline.
   - **Rule**: Never end every voice at `0.98 * bar_length` simultaneously before a harmonic change unless an explicit caesura, rest, or dry rhythmic stop is intended.
2. **Common-Tone Tying Across Barlines**:
   - Hold shared harmonic tones continuously across chord boundaries (`beat 0 -> beat 8+`) without re-striking them on beat 1 of the next chord (unless changing articulation or re-energizing a rhythmic accent).
   - *Verified Production Habit (`midi_map.md`)*: Expressive ballad templates routinely hold core inner chord tones across 1–2 bars (`4.0..7.8+` beats) while upper tensions and melody notes step softly with micro-overlaps and gentle sustain pedaling.
3. **Slight Legato Overlap on Moving Voices (`+0.03` to `+0.08` beats overlap)**:
   - Move shifting voices by step (half step -> whole step -> 3rd) with slight overlap into the new chord so the bow transition blooms through the harmonic change rather than slicing silence before it.
   - Only insert intentional tiny separation gaps when writing `détaché` rhythmic repetitions, crisp classical punctuation, or stop-time breaks.
4. **Dovetailing & Cover the Seams (*RJ Miller — Contemporary Orchestration*)**:
   - When passing a chordal sustain or counterline between registers/sections (e.g., Cellos handing upward to Violas or Violins), overlap the incoming section for `1–2 beats` under the outgoing fade-out ("Covering the Seams") and pass continuous scales/melodies like a relay baton where both sections play `1–3` shared transitional notes together ("Passing Melodies").

---

## 2. Ensemble Proportions & Register Foundation

Choose section forces to match the genre's acoustic weight and rhythm-section density (*RJ Miller*, *Garritan GPO*, *Spitfire Symphony Orchestra*, *VSL Appassionata*):

| Configuration | Typical Player Ratio (`VnI-VnII-Va-Vc-Cb`) | Use Case & Low-End Discipline |
|---|---|---|
| **Pop / Studio Small** | `5-3-2-2` or String Orchestra `12–13` (`4-3/4-2-2-1`) | Intimate pop ballads, R&B, acoustic singer-songwriter; omit contrabass when electric/synth bass anchors sub-`100 Hz` |
| **Pop / Film & Medium String Orch.** | `7-5-4-4` or String Orchestra `21–22` (`6-5/6-4-4-2`) | Big modern ballads, Guofeng film scores, lush studio choruses; contrabass optional or octave-light below Cello |
| **Symphonic Standard** | `16-14-12-10-8` (or VSL Appassionata `20-14-12-10`; Garritan sections `12-10-10-8`) | Full cinematic scoring, heroic romantic/symphonic tutti, sustained thick wall of sound |

### Playable Compass & Sweet Spots

- **Violin I & II**: Written `G3` upward cleanly to `A6` (orchestral unison singing zone `D4–E6`; solo repertoire extends to `A7` / harmonic `D8`; VSL run ceiling `A#6`). Avoid heavy melodic sustained writing in stratospherically thin `G6+` unless doubled at the octave or soft harmonics. `Sul G` (`G3–D5`) delivers thick, dark, throaty emotional intensity.
- **Viola**: `C3` upward cleanly to `D6` (run ceiling `D#6`). Rich, woody alto core in `C3–A4` that fills the middle-harmonic hole between cello and violins without brassy edge. `Sul C` gives smoky dramatic warmth.
- **Cello**: `C2–D5` orchestral (`C2–C5` typical melodic ceiling before thinning; solo reaches `A5+`). Reads bass clef low, shifting smoothly to tenor (`C3–G4`) and treble clef in lyrical baritone/tenor singing melodies (`D3–A4`). **Wolf tones** often appear around `F#3/G3` (`F#` on G/C strings depending on instrument); avoid prolonged exposed static holds without vibrato/orchestral cushioning there.
- **Double Bass**: Sounds one octave lower than written (`C1` or `E1` upward; 4-string `E1–G3`, 5-string / C-extension down to `C1`; VSL Appassionata `B0`). Keep independent bass intervals wide and double `8vb` under cellos selectively—never clutter close triads below `C3`.

---

## 3. Voicing Spacing, Low-Interval Limits & Tensions

Harmonic acoustics dictate how strings resonate clearly without mud (*Berklee Arranging Strings*, *Pressbooks*, *MusicTech*, *NI Pop Strings*, *Belkin*):

1. **Low-Interval & Tension Floors (*Mimi Rabson / Berklee*)**:
   - **Never place close triads in low registers**: Follow natural overtone spacing—wide intervals (`octave`, `fifth`, `tenth`) in bass/cello rising to closer thirds/seconds in violas and violins.
   - **Chord `3rd` floor**: Keep the chord `3rd` at or above **`E3`** (below `E3`, thirds beat roughly in dense sustained pads).
   - **Tension floor (`9th`, `11th`, `13th`)**: Keep chord tensions above **`G3`** so extended harmony (`add9`, `maj9`, `m11`, `13`) shimmers rather than turns muddy.
   - **Neutral Pad Core**: Center warm, unobtrusive accompaniment pads around **`C4` (`middle C`)**.
   - **Open Span Benchmark**: Open dramatic voicings typically span **more than a `10th` (up to `2–3 octaves`)** between Cello and Violin I; keep adjacent upper parts (`VnI–VnII`, `VnII–Va`) within an octave to avoid hollow holes.
2. **Closed vs Open vs Half-Open Chorale Layouts**:
   - **4-Part Closed / Half-Open (`VnI, VnII, Va, Vc`)**: Ideal for soulful quartet warmth or tight `4-Way` ensemble swells; place `Root/5th` or `Root/3rd` in Cello (`C2–G3` span wide) and put guide tones + tensions (`3rd, 7th, 9th`) smoothly in Viola and Violin II under the top voice.
   - **Wide Spread / Divisi Open (`VnI/VnII octaves + Va/Vc inner tenths`)**: Ideal for choruses and climaxes. Violin I doubles Violin II `+8va` (or stays a harmonic `3rd/6th` below VnI) while Viola and Cello sustain warm tenths (`10ths`) or fifths underneath.
   - **Unison / Octave Melody Cutting Through Dense Backing**: Rather than splitting Violins I & II into thin 2-note divisi against heavy brass or full rock bands, put `VnI + VnII` (or `VnI + Va` `8vb`) on the same melody line to gain choir projection without forcing harsh `ff` straining.
   - **Piano-to-String Transcription Rule (*Belkin*)**: Never copy piano broken arpeggios or close LH chords verbatim onto strings. Preserve the real lowest bass note (never alter inversions unintentionally), open close bass spacings, keep only the rhythmic subdivision that bows articulate idiomatically, and translate sustained **piano pedal resonance** into quiet held inner background voices.

---

## 4. Planes of Tone, Continuity & Dynamic Breathing

Static sustained MIDI blocks die emotionally after 1–2 bars (*Alan Belkin — Continuity & Planes of Tone*, *Kyle Gordon*, *StringSection Pop Pads*):

1. **Separate Foreground, Middleground & Background Planes**:
   - Distinguish the lead melody from harmonic pads via **contrasting register, rhythmic activity, or timbre** (e.g., bright legato `VnI` melody in `D5–G6` above soft `sul tasto` or `con sordino` `Va/Vc` sustained 5ths in `G3–D4`, and articulated `pizzicato` or rhythmic `8th` bass movement below).
   - Remember **Bumps and Holes (*Belkin*)**: Sudden harsh dissonance or abrupt orchestration spikes create distracting *bumps*; dropping support prematurely or stopping chords before barlines creates *holes*.
2. **The Coordination Principle (*Belkin*)**:
   - Musical dimensions interact multiplicatively: aligning a **rising melody + increasing harmonic tension + widening register + crescendo swell** produces maximum dramatic thrust (climax builds); opposing one dimension (rising line softly into `pp flautando` or descending into rich warm bass) yields poetic restraint.
3. **Breathe Inside Sustained Notes**:
   - True bowed lines rarely stay dead-flat at constant volume. Shape held whole notes and tied multi-bar pads with gentle **`CC1` / `CC11` hairpins** (`mp -> mf -> p` or `pp -> mf` crescendo swells across bar 4 into downbeats) and progressive vibrato (`non vib / senza vib` opening -> gradual warm vibrato bloom at the phrase peak).
   - Stagger voice entrances across chord tones or staggered desks (`Cello` enters beat 1, `Viola` overlaps beat 2, `Violins` bloom beat 3) to build organic symphonic warmth from silence without sudden synthesizer block-chord triggers.
