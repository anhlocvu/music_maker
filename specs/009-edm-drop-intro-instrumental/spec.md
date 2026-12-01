# Feature Specification: EDM DSP/Synth Toolkit Upgrade & Intro/Instrumental/Drop Craft Skill (`edm-drop-and-section-craft`)

**Feature Branch**: `009-edm-drop-intro-instrumental`  
**Created**: 2026-12-01  
**Status**: Approved — Ready for Implementation  
**Input**: User request: Activate `llm-prompt-optimizer`, collect and extract authoritative resources on Intro, Instrumental sections, and EDM/Drop production (36 plain UTF-8 `.txt` documents in `tai lieu/`), equip the Python toolkit (`soundfont-music/scripts/toolkit/`) with real EDM DSP/synthesis/transition tools (PolyBLEP supersaw/sub/wobble/808/risers, ZDF/TPT VA filter sweeps, sidechain ducking, trance gate, tempo-synced ping-pong delay, saturation, mono sub-bass, drop loudness clipper/limiter, build/drop helpers, and EDM structural diagnostics), distill `tai lieu/` into a new English skill **`edm-drop-and-section-craft`**, and synchronize existing electronic playbooks/ecosystem to match the real toolkit API.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Real EDM Synthesis & Transition FX Engine (`engine/synth.py`) (Priority: P1)
As a music producer using `soundfont-music`, I want built-in anti-aliased EDM synthesizers (PolyBLEP oscillators, 7-voice stereo Roland JP-8000-style `supersaw` / `supersaw_lead`, `future_bass_chord`, `edm_pluck`, mono `sub_bass`, `reese_bass`, `acid_bass`, `wobble_bass`, `bass_808`), transition FX (`noise_riser`, `downlifter`, `impact_hit`, `reverse_cymbal`), and punchy synthesized electronic drum fallbacks (`kick_909`, `kick_808`, `snare_edm`, `clap_edm`, `hat_edm`) so EDM intros, builds, and drops sound authentic and energetic even without external VSTs.

**Independent Test**:
- Unit tests verify finite stereo `(n, 2)` float32 output, anti-aliased waveform bounds, pitch accuracy for melodic synths, and spectral sweep evolution across `noise_riser` / `downlifter` / `reverse_cymbal` / `bass_808`.

### User Story 2 - Time-Varying EDM Mix DSP & Mastering (`engine/fx.py` & `engine/song.py`) (Priority: P1)
As a music producer, I want per-track DSP processors in `engine/fx.py` wired cleanly into `Track` and `Song` (`Track.filter_sweep(...)` using ZDF/TPT State-Variable LP/HP/BP filters with resonance, `Track.duck(...)` sidechain pumping triggered by Kick track onsets or rhythmic beat grid, `Track.gate(...)` 16-step trance gating, `Track.delay(...)` tempo-synced ping-pong delay with high-pass cleanup, `Track.saturate(...)`, `Track.mono_below(...)`, `Track.gain_automation(...)`, and `Song.render(..., loudness="balanced"|"club"|"streaming")`) applied consistently across both full mix renders and `multi_track/` stem exports (preserving centered pan on stems).

**Independent Test**:
- Unit tests verify: (a) TPT SVF filter attenuates below/above cutoff as configured and sweeps smoothly over beat ranges without NaN/clicks; (b) `Track.duck()` measurably reduces RMS during kick windows and recovers cleanly; (c) `Track.gate()` attenuates off-steps; (d) `Track.mono_below(120)` makes sub-120 Hz L/R identical while preserving stereo width above 120 Hz; (e) `Song.render(..., loudness="club")` yields higher LUFS with zero clipping (`peak <= 0.99`) while default `loudness="balanced"` keeps backward compatibility.

### User Story 3 - Intro, Build-Up, Drop & Instrumental Section Helpers + Diagnostics (`engine/edm.py`, `review.py`, `analysis.py`) (Priority: P1)
As a composer, I want Python helpers in `engine/edm.py` (`snare_roll`, `build_riser`, `pre_drop_cut`, `drop_stack`) to rapidly construct accelerating pitch-rising snare rolls, synced noise/filter build-ups, 1-beat pre-drop silence cuts, and frequency-separated `Sub + Mid-Bass + Wide Supersaw` drop stacks, paired with upgraded `review.py` & `analysis.py` diagnostics (detecting unrelieved build-up kicks/sub before drops, flat multi-bar instrumental stagnation, build-vs-drop LUFS contrast, and sub-120 Hz phase correlation).

**Independent Test**:
- Unit tests verify `snare_roll` accelerating subdivisions (`1/4 -> 1/8 -> 1/16 -> 1/32`) + velocity ramp + pitch rise, `pre_drop_cut` silencing events in the final breath beats before drop onset, `drop_stack` octave/register separation, and `analysis.analyze_sections()` / `review_song()` flagging a flat build-to-drop contrast vs passing a proper contrast build+drop.

### User Story 4 - `edm-drop-and-section-craft` Skill & Ecosystem Alignment (Priority: P1)
As an AI music producer, I want a dedicated English skill **`music_maker_plugin/skills/edm-drop-and-section-craft/`** distilled via `llm-prompt-optimizer` strictly from the 36 extracted `.txt` documents in `tai lieu/` (covering Intro design, Instrumental Breaks/Interludes/Solos/Post-Chorus flow, EDM Break-Routine tension, and subgenre Drop recipes for Big Room, Progressive House, Future Bass, Dubstep, Trap, and Tech/Bass House), AND I want `genre-style-encyclopedia/references/playbooks/electronic.md`, `mixing-timbre-mastering/references/electronic-sounds.md`, `soundfont-music`, `orchestration-arrangement`, `rules/AGENTS.md`, `agents/`, `THIRD_PARTY.md`, `plugin.json` (`1.12.0`), and `README.md` updated to reference the real `soundfont-music` toolkit APIs instead of non-existent `studio.py`/`surge` schemas.

**Independent Test**:
- Run `unittest` across `tools/tests/`, render a real multi-section EDM demo (Intro → Build-up → Pre-drop cut → Drop) and verify both quantitatively (`analyze_audio.py`) and by direct listening via `audio-listening-critic` (`Read` + `slice_audio.py`), pass `code-reviewer` with 0 CRITICAL/HIGH issues, and pass `agy plugin validate --strict music_maker_plugin` (`skills 17 · agents 6 · rules 1`).

### Edge Cases
- **Backward Compatibility**: All existing `Song(...)` / `Track(...)` defaults (`loudness="balanced"`, no filters/ducks/gates attached) MUST produce identical behavior and pass all existing 37 tests in `tools/tests/`.
- **Zero-Code User Persona & No `tai lieu/` Leaks**: All skill/reference files in `music_maker_plugin/` must be written in English, strictly source-grounded with zero fabricated rules or numbers, and contain zero leaks of `tai lieu/` paths.
- **Stem Integrity**: When `export_stems(keep_pan=False)` runs on tracks with `duck`, `filter_sweep`, `gate`, `saturate`, or `delay`, track-level DSP effects must be preserved while pan stays centered (`pan=0.0`).

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: Implement `engine/synth.py` PolyBLEP oscillators + EDM synth presets (`supersaw`, `supersaw_lead`, `future_bass_chord`, `edm_pluck`, `sub_bass`, `reese_bass`, `acid_bass`, `wobble_bass`, `bass_808`), transition FX (`noise_riser`, `downlifter`, `impact_hit`, `reverse_cymbal`), and electronic drums (`kick_909`, `kick_808`, `snare_edm`, `clap_edm`, `hat_edm`).
- **FR-002**: Implement `engine/fx.py` (TPT/ZDF State Variable Filter + time-varying sweep, sidechain ducking envelope, step gate, BPM-synced ping-pong delay with HPF, soft saturation, mono-below crossover, gain automation, and soft-clip + lookahead drop limiter) and wire into `Track` & `Song` in `engine/song.py`.
- **FR-003**: Implement `engine/edm.py` (`snare_roll`, `build_riser`, `pre_drop_cut`, `drop_stack`) and extend `engine/review.py` + `engine/analysis.py` for section-contrast & EDM drop diagnostics.
- **FR-004**: Create `music_maker_plugin/skills/edm-drop-and-section-craft/` (`SKILL.md`, `references/00-navigation.md`, and thematic references covering Intro Craft, Instrumental Breaks & Flow, EDM Tension/Build-up Mechanics, Subgenre Drop Engineering & Synth Layering, and Toolkit EDM DSP Workflow) engineered with `llm-prompt-optimizer` from the 36 `.txt` sources in `tai lieu/`.
- **FR-005**: Update `electronic.md`, `electronic-sounds.md`, `soundfont-music/SKILL.md`, `soundfont-music/references/toolkit.md`, `orchestration-arrangement`, `mixing-timbre-mastering`, `rules/AGENTS.md`, `agents/`, `THIRD_PARTY.md`, `plugin.json` (`1.12.0`), and `README.md`.

### Success Criteria
- **SC-001**: 100% of new EDM DSP/synth/helper unit tests + all existing unit tests in `tools/tests/` pass.
- **SC-002**: End-to-end rendered EDM Intro→Build→Drop test track demonstrates measurable build-to-drop LUFS lift, sub-bass mono integrity, clean pre-drop contrast, and passes direct listening QA via `audio-listening-critic`.
- **SC-003**: `agy plugin validate --strict music_maker_plugin` passes with 0 errors and 0 warnings (`skills 17 · agents 6 · rules 1`).
- **SC-004**: `code-reviewer` finds 0 CRITICAL/HIGH issues; `GEMINI.md` is updated with full session log.

## Assumptions
- `tai lieu/` remains preserved on disk untouched as the user's reference archive unless the user later asks to remove it.
- Only standard `numpy` and `scipy` (already in `requirements.txt`) are used in the toolkit—no new external Python dependencies.
