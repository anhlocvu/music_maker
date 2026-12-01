# Implementation Plan: EDM DSP/Synth Toolkit Upgrade & `edm-drop-and-section-craft` Skill

**Branch**: `009-edm-drop-intro-instrumental` | **Date**: 2026-12-01 | **Spec**: [spec.md](spec.md)

## Summary
Equip `music_maker_plugin`'s `soundfont-music` Python toolkit with real EDM synthesis (PolyBLEP supersaw, sub-bass, Reese, acid, wobble, 808, risers/downlifters/impacts, 909/808 drums), ZDF/TPT State-Variable filter sweeps, sidechain ducking, trance gating, tempo-synced ping-pong delay, saturation, sub-bass mono folding, and drop-ready loudness mastering; add `engine/edm.py` arrangement helpers and EDM/section-contrast checks in `review.py`/`analysis.py`; and distill all 36 extracted plain-text sources from `tai lieu/` via `llm-prompt-optimizer` into the new `edm-drop-and-section-craft` skill while syncing existing electronic references to match real toolkit APIs.

## Technical Context
**Language/Version**: Python 3.11+ (toolkit) + Markdown/JSON (`music_maker_plugin`)  
**Primary Dependencies**: `numpy>=1.24.0`, `scipy>=1.10.0`, `mido>=1.3.0` (no new external dependencies)  
**Testing**: `unittest` in `tools/tests/` (`uv run --with numpy --with scipy --with mido python -B -m unittest discover -s tools/tests -v`) + `agy plugin validate --strict music_maker_plugin` + end-to-end WAV render + `audio-listening-critic`  
**Constraints**: Preserve 100% backward compatibility for non-EDM renders (`loudness="balanced"` default, default `Track` behavior unchanged); keep `multi_track/` stems centered (`pan=0.0`) with track effects intact; keep `tai lieu/` intact and zero `tai lieu/` path leaks inside `music_maker_plugin/`.

## Constitution & Quality Gates
- **TDD First (ECC)**: Write `tools/tests/test_toolkit_edm.py` (RED) before implementing `synth.py`, `fx.py`, `edm.py`, `song.py`, `review.py`, and `analysis.py` (GREEN -> REFACTOR).
- **Code Quality**: Extract shared helpers for DSP blocks; keep functions focused and vectorised where possible (and fast in pure NumPy/SciPy); validate finite/positive bounds on filter cutoffs, resonance, ducking depths, and beat spans.
- **Prompt Quality (`llm-prompt-optimizer`)**: RSCIT, positive coordination rules, 6-step CoT, 2 Few-Shot examples matching Output Format, Anti-Hallucination & Uncertainty Guardrail, Dual Priority (`References ‖ midi_map.md`), Zero-Code User Persona, Output Format at end of `SKILL.md`.
- **Dual Audio QA**: Render a real EDM Intro→Build→Drop smoke track, verify via `analyze_audio.py`, and directly listen via `audio-listening-critic` (`Read` + `slice_audio.py`), cleaning temporary audit clips afterward.

## Project Structure

```text
music_maker_plugin/
├── plugin.json                                     # Bump to 1.12.0, add EDM/intro/drop keywords
├── THIRD_PARTY.md                                  # Add Solberg, Szabo, Zavalishin, Smith, Butler, Nobile, Schwitzgebel, etc.
├── rules/AGENTS.md                                 # Wire edm-drop-and-section-craft
├── agents/*.md                                     # Sync executive-producer, composer-theorist, groove-arranger, soundfont-mix-engineer
└── skills/
    ├── edm-drop-and-section-craft/                 # NEW skill (SKILL.md + 00-navigation.md + 5 references)
    ├── soundfont-music/
    │   ├── SKILL.md
    │   ├── references/toolkit.md
    │   └── scripts/toolkit/engine/
    │       ├── synth.py                            # PolyBLEP + Supersaw + EDM Bass + FX + 909/808 fallbacks
    │       ├── fx.py                               # NEW: TPT SVF sweep, ducking, gate, ping-pong delay, saturate, mono_below, clipper/limiter
    │       ├── edm.py                              # NEW: snare_roll, build_riser, pre_drop_cut, drop_stack
    │       ├── song.py                             # Wire Track FX chain, Song ducking cross-track, loudness mastering
    │       ├── review.py                           # Add section energy/build-drop contrast & stagnation diagnostics
    │       └── analysis.py                         # Add build-vs-drop section contrast & sub-120Hz correlation
    ├── genre-style-encyclopedia/references/playbooks/electronic.md
    ├── mixing-timbre-mastering/references/electronic-sounds.md
    └── orchestration-arrangement/{SKILL.md,references/form/popular-song-forms.md,references/form/narrative-and-transitions.md}

tools/tests/
└── test_toolkit_edm.py                             # NEW TDD test suite
```
