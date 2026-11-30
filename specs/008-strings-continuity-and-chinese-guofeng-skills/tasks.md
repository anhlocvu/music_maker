# Tasks: `008-strings-continuity-and-chinese-guofeng-skills`

## Phase 1: Toolkit String Continuity & Runs (TDD)
- [x] T001 Write failing unit tests in `tools/tests/test_toolkit_strings.py` for `Track(gate=...)`, `Track.legato_chords()`, and `Track.string_run()` (RED).
- [x] T002 Implement `Track(..., gate=0.98)`, `Track.legato_chords(...)`, and `Track.string_run(...)` in `music_maker_plugin/skills/soundfont-music/scripts/toolkit/engine/song.py` (GREEN).
- [x] T003 Run full `tools/tests/` suite (`uv run --with numpy --with scipy --with mido python -B -m unittest discover -s tools/tests -v`) and update `soundfont-music/references/toolkit.md`.

## Phase 2: `strings-arranging-and-articulation` Skill (English, 100% Grounded)
- [x] T004 Deep-read all 30 `.txt` sources in `tai lieu/01_strings_advanced/` across key chapters/sections (voicing, continuity, staggered bowing, articulations, runs, CC1/CC11, pre-shift, overlap).
- [x] T005 Author `music_maker_plugin/skills/strings-arranging-and-articulation/references/continuous-voicing-ties-and-pads.md`.
- [x] T006 Author `music_maker_plugin/skills/strings-arranging-and-articulation/references/bowing-articulations-and-runs.md`.
- [x] T007 Author `music_maker_plugin/skills/strings-arranging-and-articulation/references/midi-strings-cc1-cc11-and-realism.md`.
- [x] T008 Author `music_maker_plugin/skills/strings-arranging-and-articulation/references/00-navigation.md` and `SKILL.md` (using `llm-prompt-optimizer`).

## Phase 3: `chinese-guofeng-and-traditional-orchestration` Skill (English, 100% Grounded)
- [x] T009 Deep-read all 16 `.txt` sources in `tai lieu/02_nhac_co_trang_trung_quoc/` across scales, *Xuangong*, harmony, heterophony, instruments, MIDI techniques, and Guofeng/orchestral fusion.
- [x] T010 Author `music_maker_plugin/skills/chinese-guofeng-and-traditional-orchestration/references/pentatonic-modes-xuangong-and-harmony.md`.
- [x] T011 Author `music_maker_plugin/skills/chinese-guofeng-and-traditional-orchestration/references/chinese-instruments-idioms-and-midi.md`.
- [x] T012 Author `music_maker_plugin/skills/chinese-guofeng-and-traditional-orchestration/references/guofeng-and-hybrid-orchestration.md`.
- [x] T013 Author `music_maker_plugin/skills/chinese-guofeng-and-traditional-orchestration/references/00-navigation.md` and `SKILL.md` (using `llm-prompt-optimizer`).

## Phase 4: Ecosystem Wiring, Validation & Code Review
- [x] T014 Wire cross-references into `orchestration-arrangement`, `pop-ballad-arranging`, `genre-style-encyclopedia`, `music-theory-harmony`, `soundfont-music`, `rules/AGENTS.md`, `agents/`, `THIRD_PARTY.md`, `plugin.json` (`1.11.0`), and `README.md`.
- [x] T015 Verify 0 `tai lieu` leaks, valid JSON, all unit tests passing, and `agy plugin validate --strict music_maker_plugin` passing.
- [x] T016 Invoke `code-reviewer` subagent, resolve all CRITICAL/HIGH/MEDIUM findings, re-verify, and log work in `GEMINI.md`.
