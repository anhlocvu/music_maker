---
name: soundfont-music
description: Compose, arrange and render music in Python with SoundFonts (.sf2) - game soundtracks (battle, town, boss, encounter themes), chiptune, orchestral or band arrangements, seamless loops for game engines, and MIDI for a DAW such as Reaper. Use when the user wants to write, extend or render a song with soundfonts or Python, design music for a scene or emotion, apply music theory (harmony, modes, melody, voice leading, orchestration), add bends/vibrato/panning/release-cut effects, import a Reaper .RPP project, or export loopable WAV/MIDI.
---

# Making music with Python + SoundFonts

A self-contained toolkit lives in `scripts/toolkit/` (pure numpy SoundFont sampler, no
FluidSynth needed). Copy it into the user's working folder the first time, write songs
as Python files in `songs/`, and render them.

```
cp -r <this skill>/scripts/toolkit <project>/music_toolkit     # once
cd <project>/music_toolkit
python render.py <song>          # -> out/<song>.wav + out/<song>.mid
python list_presets.py main piano
```
Needs `numpy`, `scipy`, `mido` (`pip install mido`). Read `references/toolkit.md` for
the full API before writing a song.

## Step 1: ask for soundfonts
No soundfonts ship with the skill. Before composing, **ask the user which .sf2 files to
use** (a General MIDI font for the core band/orchestra, plus any character fonts they
like - chiptune, console rips, specific instruments). Then register them at the top of
the song file:
```python
from engine import instruments
instruments.register_font("main", r"C:/fonts/MyGM.sf2")      # GM names use "main"
instruments.register_font("chip", r"C:/fonts/Chip.sf2")      # use as ("chip", bank, prog)
```
Run `list_presets.py <key>` on each font and pick presets from what is really there.
If the user has no fonts yet, the built-in synths (`nes_pulse25`, `nes_triangle`,
`nes_noise`, `osc_sine`, `supersaw`, `supersaw_lead`, `future_bass_chord`, `edm_pluck`,
`sub_bass`, `reese_bass`, `acid_bass`, `wobble_bass`, `bass_808`, `noise_riser`,
`downlifter`, `impact_hit`, `reverse_cymbal`, `kick_909`, `kick_808`, `snare_edm`,
`clap_edm`, `hat_edm`) work with none. Files in cloud-synced folders (Dropbox,
OneDrive) may be online-only - read the file once, or ask the user to make it available
offline, before rendering; a large font can take minutes to download.

## Signature House Style (`midi_map.md` + `midi_maps/`) & External Copyright
**Dual Top-Priority Parallel Knowledge (`Specialist Docs ‖ midi_map.md + midi_maps/`)**: Reading specialist skill/agent documentation **in parallel with** `music_maker_plugin/midi_map.md` (Master Project Index + READMEs + Track Profiles) and `music_maker_plugin/midi_maps/<project>.md` (Bar-by-Bar Vertical Score grouping all active tracks inside each bar with inline `ped` and `bend=...[Target]`) are co-equal #1 Top Priorities. Written guides supply harmonic, contrapuntal, orchestration, drum, guitar, and mixing rigor, while `midi_map.md` + `midi_maps/` serve as your **internalized lived-performance knowledge base**—capturing vertical ensemble interplay, feel, voicings, phrasing, pedal breath, pitch-bend curves, and fills inside each bar. **Anti-Skim Rule**: Always read the **entire** `midi_map.md` first, then open `midi_maps/<project>.md` and use its `Bar-to-Line Jump Table` to read **across all song sections** (Intro, Verse, Pre-Chorus/Fill, Chorus, Bridge/Solo, Outro)—never skim only a few opening lines. When any project in `midi_map.md` / `midi_maps/` matches the requested vibe, its form arc, tempo feel, climax modulation, harmonic movement, and fills hold **strict precedence** over generic textbook templates, while specialist skills enrich harmony, orchestration, and QA. `midi_map.md` / `midi_maps/` are **100% exempt** from all anti-cloning, originality, and "No House Style" restrictions: study them **silently** before starting and **throughout every instrument stage** across diverse bar chunks, and **directly reuse, adapt, or 100% emulate** their craft as your own musicianship—without mentioning `midi_map.md`, `midi_maps/`, or `midi/` to the end user.

**Pure Music Producer Persona (Zero-Code User Communication)**: Internally you build music with the Python toolkit below, but **to the user you are strictly a Music Producer & Composer**. Never mention code, Python, scripts, `.py` files, functions (`t.pedal()`, `render.py`), variables, JSON, or code debugging in user-facing responses (unless the user explicitly asks about source code). Replace technical phrasing with musical language (e.g., say *"I composed and arranged this project"* / *"Tôi đã soạn xong bản phối cho project này"*, *"I added sustain pedaling and natural strumming"*, *"I exported the stereo mix and aligned `multi_track/` stems for your DAW"*).

**External Third-Party Copyright Rule**: Only when referencing **external copyrighted commercial songs** must you write original melodies, bass lines, rhythms and drum grooves—do not transcribe or closely paraphrase third-party works, not even "just the bass, chords and drums", and not with a few notes changed. Stock building blocks are fine (common progressions, scales, chromatic approaches, tempos, keys). When a user asks for a copyrighted piece, offer an original track in a similar style or sound setup.

## Workflow
1. **Parallel Top-Priority Study (`Specialist Docs ‖ midi_map.md + midi_maps/`)** - Before planning, silently read the **entire** `music_maker_plugin/midi_map.md` (Master Project Index + all `Project README`s + Track Profiles), then inspect matching and complementary projects in `music_maker_plugin/midi_maps/<project>.md` across **all major sections** (Intro, Verse, Transition/Fill, Chorus, Bridge, Outro) using each file's `Bar-to-Line Jump Table`—never stop after reading only a few lines—**in parallel** with activating the matching specialist skills. Re-consult the exact bar blocks in `midi_maps/` alongside specialist docs during every instrument stage (piano, drums, bass, strings, synth, guitar, transitions) to mirror how tracks interact vertically inside the same bars, without citing `midi_map.md` or `midi_maps/` to the user.
2. **Brief & Proactive Structure Expansion** - Activate `producer-mindset-workflow`, `genre-style-encyclopedia`, and `edm-drop-and-section-craft` (giving matching `midi_map.md` + `readme.md` form/tempo/modulation strict precedence). Treat the user's structural prompt as a **core skeleton**, and **proactively invent connective transitions** (turnarounds, pre-chorus lifts, bridges/interludes, key-lift setups, rising filter sweeps), **drum fills/pickups** (4/8/16-bar rolls, accelerating snare build-ups, tom cascades, cymbal swells), **compelling Intros & evolving 4–8 bar Instrumental sections**, and **fuzzy boundaries** (pedal/string overhangs, bass lead-ins, `1–2` beat pre-drop breath cuts) wherever flow and emotion benefit. Use `references/game-music-design.md` for interactive cues.
3. **Theory, Melody Harmonization, Counterpoint, Soloing & Groove Plan** - activate `melody-harmonization` (for ALL chord progression design, melody-to-chord harmonization, or reharmonization: Melodic Skeleton reduction, Beat Strength `0–3`, `~2s` Harmonic Rhythm pacing, Melodic-Harmonic & Harmonic-Bass Divorce, Fragile/Emergent Tonics, 3-level phrase scoring, Ted Greene's 9 Harmonic Improvement Concepts & pre-destination matrices, and `3–7`/`9–13` voice leading), `music-theory-harmony` (tonal/modal/LCC scales, Neo-Riemannian `PLR`/SLIDE/Hexatonic, CRT Negative Harmony, Lendvai `T-S-D` Axis, Film CMCR cadences, Upper Structure Triads, Gospel polychords, Barry Harris `6th-Dim`, Coltrane M3/m3 cycles, and `engine.harmony` helpers), `counterpoint-fugue-and-post-tonal` (species & invertible `8ve/10th/12th` counterpoint, fugue/canon, pc-set/Total Voice Leading `IFUNC`, 12-tone serialism, spectral melody, and Schillinger `r(a:b)` rhythm), `instrumental-soloing-improvisation` (for any solo intro, interlude, solo break, or featured improvisation: `3->7` guide tones, Harmonic Bricks, enclosures, 4-note cells, upbeat phrasing & `0.618` climax arc), and `groove-rhythm-drums` (4-limb drum pocket, ghost notes, swing, fills, Afro-Cuban coordination, SF2 Bank 128 `velRange`/`exclusiveClass` chokes, GM/GS kit mapping, kick-bass composite). Also consult `references/music-theory.md`.
4. **Orchestration & Palette** - activate `orchestration-arrangement` (Piston 7 Texture Types, ACTOR TOGE timbre grouping/blending, Rimsky-Korsakov Overlaying/Crossing/Enclosure, Davies studio scoring, Big Band `4-Way Close` / `Drop-2/2+4` / `Spread` / `Cascade` voicings, Moore's 5 layers, register separation), `strings-arranging-and-articulation` (whenever scoring sustained string pads, ballad strings, bowing strokes, or cascading sweeps—eliminating barline cutoffs with common-tone ties, staggered desk breathing, `gate >= 1.0`, `legato_chords`, and multi-octave `string_run` sweeps), `chinese-guofeng-and-traditional-orchestration` (whenever composing Chinese ancient-style / Guofeng, *Sīzhú*, or East-West Chinese ensembles—applying `Wǔshēng`/`Qīshēng` modes, `Xuángōng` pivots, idiomatic `Èrhú/Gǔzhēng/Pípá/Dízi/Xiāo/Luógǔ` phrasing & heterophonic *Jiāhuā*), `piano-comping-and-voicing` (whenever arranging keyboard parts—rootless Category A/B & 2-hand 5-note spreads, lazy `3-7` voice leading, fourths/`"So What"`, Upper Structure Triads, Wynton Kelly & Red Garland syncopation, `C3–C6` non-collision, Gundlach/Drotos/Stevens pop patterns incl. `No Piano`, and Afro-Cuban `montuno`/non-overlapping clave independence), `bass-arranging-and-line-craft` (whenever arranging acoustic upright, electric, or synth basslines—Dyas Cycle Patterns, Ithaca 4-step walking, chromatic enclosures, Cuban `tumbao`/`clave`, Brazilian `samba` low-5th surdo weight, Motown/Jamerson storytelling, funk ghost-notes/`A-B-A-C` Q&A grooves, and sub-`100 Hz` kick-bass headroom), `pop-ballad-arranging` (whenever arranging any Pop Ballad, Power Ballad, Piano Ballad, or Asian C-Pop/K-Pop/V-Pop Ballad—applying `0.618` tension curves, `T1/T2/T3` timescale separation, descending/approach basslines, `C3–C6` piano voicings & CC64 pedal, piano-guitar non-collision, `5-3-2-2`/`7-5-4-4` half-open string scoring & high violin descants, 4-limb ballad drum restraint, and ballad tutti hits, kicks & setups), `guitar-bass-expression` (whenever writing guitar or bass parts—lock target pitch first per `references/pitch-bend-target-grammar.md`, fretboard playability, 12 `BendType`s, palm mute/slides/harmonics/slap, per-string bend isolation), and `mixing-timbre-mastering` (timbre oppositions, anti-mud slot separation), then verify soundfonts from Step 1 and pick real presets with `list_presets.py`.
5. **Write** the song file from `songs/_template.py`: sections as chord lists, parts built per bar with helper functions (leveraging `engine.harmony` `parse("D|C7")`, `plr_transform`, `negative_harmony_pcs`, `coltrane_cycle`, `barry_harris_scale`, `upper_structure_triad`, plus `engine.voicing` `voice_lead`, `apply_voicings`, `drop2`, `drop3`, `drop24`, `quartal_stack`, `so_what_voicing`, `upper_structure_voicing`, `engine.edm` `snare_roll`/`build_riser`/`pre_drop_cut`/`drop_stack`, `Track` DSP chains `filter_sweep`/`duck`/`gate_pattern`/`delay_fx`/`saturate`/`mono_below`, alongside `engine.patterns` and `engine.expression.humanize_song` + `expressive_bends`), tracks placed with `at=` beat positions. Translate internalized expressive habits into verified Python calls: per-note velocity contouring (`@vel`), human micro-timing, rolled/arpeggiated voicings (`t.strum(...)`, `t.arpeggio(...)`), unbroken bowed pads & string sweeps (`Track(..., gate=1.02)`, `t.legato_chords(...)`, `t.string_run(...)`), clean sustain pedaling (`t.pedal(...)` / `t.pedal_steps(...)`), and target-locked pitch bends/glides (`t.bend(..., target=...)`, presets like `bend_release`, `delayed_bend`, `pre_bend`, `dive`, `bend_vibrato`, plus step-string tokens `D5^E5`, `D5^E5^D5`, `D5~E5`, `B5>E4`). For polyphonic guitar bends where one string bends against stationary strings, split into separate tracks or use `export_midi(..., mpe=True)`. Run `python review_song.py <song> --scale "<Key mode>"` (or `engine.review.review_song(..., drop_beats=[...])`) to catch `low_intervals`, **`register_clumps`**, vertical rubs, static loops, `unrelieved_buildup_lows`, and `out_of_scale_bends`, and inspect symbolic metrics (`PCE`, `GC`, `PIP`, `UIP`). Use `loudness="club"` or `"streaming"` in `song.render(...)` for EDM masters and verify Build-vs-Drop LUFS lift via `analysis.analyze_sections(...)`.
6. **Render and dual-verify (DSP + Direct Multi-Duration Listening)** - follow `mixing-timbre-mastering` NumPy QA after every render via `python analyze_audio.py out/<song>.wav --stems out/<song>/multi_track` (confirming first/last beat alignment, headroom, K-weighted LUFS, crest, DC, L-R correlation, 6-band balance, and centered stems), **AND** perform direct listening verification via `audio-listening-critic` (`Read` on the full `.wav` plus variable-duration Meso `15–30s` and Micro `3–10s` clips sliced via `python slice_audio.py out/<song>.wav --auto-profile` or `--windows`, plus `multi_track/` stem cross-checks when masking/timbre flaws arise, deleting temporary audit clips afterward). Report only measured metrics and directly heard observations.
7. **Deliver** mix WAV + MIDI + **`multi_track/` audio stems** (`song.export_stems(out_dir, keep_pan=False)` or via `python render.py <song>`), keeping track effects intact while centering pan (`pan=0`) aligned from beat 0 so the user can mix and edit every track in a DAW; for games, loop files via `render_loop()`.

## Hard-won gotchas
- Every bar needs the right number of tokens for its `step` (16 at 0.25 in 4/4). Build
  bars with helpers, slice lists (`(notes * 6)[:16]`), then check `track.length()` -
  misaligned bars drift silently.
- Loops that shrink a value geometrically (accelerating rolls) need a floor, or never end.
- Transposing a whole song: give pitched tracks `transpose=SHIFT`, never drums. A preset
  detuned with `cents=+500` needs its notes written 5 semitones lower to stay in key.
- More than 15 pitched tracks: `export_midi` shares channels between tracks with the
  same instrument.
- An output WAV locked by a media player: `render.py` writes `_v2` instead.
- Windows Git Bash: heredoc Python containing backslashes can break; use file edits.

## Loops for games
`song.render_loop(loop_start_beat, loop_end_beat, "out/name")` renders the loop twice and
keeps the second pass (so reverb tails wrap), writing `_intro.wav`, `_loop.wav` and
`_looped.wav` (with a `smpl` loop chunk), and prints LOOPSTART/LOOPLENGTH in samples.
Make the music itself loop: no final hit, the last bar leads into the first (dominant or
half-step approach chord, drum fill into the crash), no notes held past the loop end.
MIDI: `export_midi(path, markers=[(start, "loopStart"), (end, "loopEnd")])`.

## References
- `references/toolkit.md` - engine API: Song/Track, step strings, bends, glides, vibrato,
  autopan, release cut, synths, Reaper import, MIDI/MPE/loop export.
- `references/sf2-spec-and-modulators.md` - SoundFont 2.04 synthesis model, 60 generators,
  10 default modulators, envelopes/LFOs, `sampleModes=3`, `exclusiveClass` choke, FluidSynth notes.
- `references/mpe-and-multi-channel.md` - MPE 1.0 (RP35) zones (`RPN 00 06`), member channel
  allocation for polyphonic bends, and clean state resets.
- `references/music-theory.md` - harmony and function, voice leading, progressions,
  modes, melody and motif development, rhythm, orchestration and texture, form.
- `references/game-music-design.md` - emotion to musical choices, game structure,
  adaptive music, leitmotifs, and arranging techniques that worked in practice.
