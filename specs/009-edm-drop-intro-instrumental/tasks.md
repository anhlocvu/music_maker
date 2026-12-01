# Tasks: EDM DSP/Synth Toolkit Upgrade & `edm-drop-and-section-craft` Skill

**Input**: Design documents from `/specs/009-edm-drop-intro-instrumental/`

## Phase 1: Specification & TDD Tests (RED)
- [ ] T001 Initialize SpecKit `009-edm-drop-intro-instrumental` (`spec.md`, `plan.md`, `tasks.md`, `checklists/requirements.md`, `.specify/feature.json`)
- [ ] T002 Write TDD test suite `tools/tests/test_toolkit_edm.py` covering PolyBLEP synths & FX, `engine/fx.py` (TPT SVF filter sweep, sidechain ducking, trance gate, tempo delay, saturation, mono_below, club loudness), `engine/edm.py` helpers, `Song.render`/`export_stems` FX preservation, and `review.py`/`analysis.py` EDM diagnostics; confirm RED failure

## Phase 2: Toolkit DSP, Synth & Helper Implementation (GREEN -> REFACTOR)
- [ ] T003 Upgrade `music_maker_plugin/skills/soundfont-music/scripts/toolkit/engine/synth.py` with PolyBLEP waveforms, Szabo-modeled `supersaw`/`supersaw_lead`, `future_bass_chord`, `edm_pluck`, `sub_bass`, `reese_bass`, `acid_bass`, `wobble_bass`, `bass_808`, `noise_riser`, `downlifter`, `impact_hit`, `reverse_cymbal`, and 909/808 drum fallbacks
- [ ] T004 Create `music_maker_plugin/skills/soundfont-music/scripts/toolkit/engine/fx.py` implementing ZDF/TPT State-Variable filter + sweep automation, kick-triggered/grid sidechain ducking, step gate, BPM-synced ping-pong delay with HPF, soft saturation, mono-below crossover, gain automation, and soft-clip + lookahead drop limiter
- [ ] T005 Wire `fx.py` cleanly into `Track` and `Song` in `music_maker_plugin/skills/soundfont-music/scripts/toolkit/engine/song.py` (preserving backward compatibility and `export_stems(keep_pan=False)` FX parity)
- [ ] T006 Create `music_maker_plugin/skills/soundfont-music/scripts/toolkit/engine/edm.py` (`snare_roll`, `build_riser`, `pre_drop_cut`, `drop_stack`) and extend `engine/review.py` + `engine/analysis.py` (`analyze_sections`, sub-120 Hz L/R correlation, build/drop contrast diagnostics)
- [ ] T007 Run full `tools/tests/` suite and verify 100% GREEN

## Phase 3: Source Distillation & `edm-drop-and-section-craft` Skill (`llm-prompt-optimizer`)
- [ ] T008 Study key sections of `tai lieu/` (36 extracted `.txt` files) to extract exact quantitative rules, formulas, structures, and subgenre templates
- [ ] T009 Author `music_maker_plugin/skills/edm-drop-and-section-craft/SKILL.md` and `references/00-navigation.md` following `llm-prompt-optimizer` (RSCIT, 6-step CoT, 2 Few-Shot examples matching Output Format, Anti-Hallucination Guardrail, Dual Priority `References ‖ midi_map.md`, Zero-Code User Persona)
- [ ] T010 Author 5 source-grounded reference files in `music_maker_plugin/skills/edm-drop-and-section-craft/references/`:
  - `intro-architecture-and-hooks.md`
  - `instrumental-sections-and-breaks.md`
  - `edm-tension-and-buildup-mechanics.md`
  - `drop-engineering-and-subgenres.md`
  - `edm-synth-layering-and-toolkit-dsp.md`

## Phase 4: Ecosystem Synchronization, QA & Logging
- [ ] T011 Update `genre-style-encyclopedia/references/playbooks/electronic.md` & `mixing-timbre-mastering/references/electronic-sounds.md` to match real `soundfont-music` toolkit APIs
- [ ] T012 Update `soundfont-music/{SKILL.md,references/toolkit.md}`, `orchestration-arrangement/{SKILL.md,references/form/popular-song-forms.md,references/form/narrative-and-transitions.md}`, `mixing-timbre-mastering/SKILL.md`, `rules/AGENTS.md`, `agents/*.md`, `THIRD_PARTY.md`, `plugin.json` (`1.12.0`), and `README.md`
- [ ] T013 Render end-to-end EDM demo (Intro -> Build -> Pre-drop cut -> Drop), run `analyze_audio.py`, and perform direct multi-duration listening verification via `audio-listening-critic` (cleaning temporary files afterward)
- [ ] T014 Run `code-reviewer` subagent across all modified/created files, fix all CRITICAL/HIGH/MEDIUM issues, run `agy plugin validate --strict music_maker_plugin` and all `unittest` suites, and log the session in `GEMINI.md`
