# Feature Specification: Continuous String Arranging & Chinese Guofeng / Traditional Orchestration Skills (`strings-arranging-and-articulation`, `chinese-guofeng-and-traditional-orchestration`)

**Feature Branch**: `008-strings-continuity-and-chinese-guofeng-skills`  
**Created**: 2026-11-30  
**Status**: Approved — Ready for Implementation  
**Input**: User request: Activate `llm-prompt-optimizer`, fix AI string-chord barline cutoff vs. MIDI templates, add Chinese ancient-style / Guofeng capability, write new skills in English, and distill 100% of the 46 extracted `.txt` documents in `tai lieu/` with strict factual accuracy and zero fabrication.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Continuous String Arranging, Bowing, Runs & MIDI Realism Skill (Priority: P1)
As a music producer using `music_maker_plugin`, I want a dedicated **`strings-arranging-and-articulation`** skill (in English) covering continuous string voice leading, common-tone ties across barlines, staggered bowing, SATB/divisi chord voicing, bowing physics (`detaché`, `louré/portato`, `spiccato`, `jeté`, `martelé`, `sul tasto`, `sul ponticello`, `tremolo`, `harmonics`), rapid string runs/sweeps/flourishes ("xoạt string") and cross-section handoffs, plus MIDI string realism (legato note overlap, attack pre-shift, `CC1` timbre crossfade vs. `CC11` expression swells) so string tracks flow seamlessly like real studio/orchestral players instead of cutting off abruptly at every chord ending.

**Independent Test**:
- Verify `music_maker_plugin/skills/strings-arranging-and-articulation/SKILL.md` and its reference files trace every voicing rule, bowing definition, run pattern, and MIDI programming guideline directly to the 30 extracted `.txt` documents in `tai lieu/01_strings_advanced/` with zero fabricated claims.

### User Story 2 - Chinese Ancient-Style (Guofeng) & Traditional Orchestration Skill (Priority: P1)
As a music producer, I want a dedicated **`chinese-guofeng-and-traditional-orchestration`** skill (in English) covering Chinese pentatonic modes (*Gong, Shang, Jiao, Zhi, Yu*), 7-tone *Yayue/Qingyue/Yanyue* & *Bianyin* tones, *Xuangong* (`旋宮`) modal transformations, quartal/quintal/added-note modal harmony, *heterophony* (`支声复调` / `加花`), idiomatic writing and MIDI articulation/pitch-bend/glissando rules for Chinese traditional instruments (*Guzheng, Pipa, Erhu, Zhonghu, Dizi, Xiao, Yangqin, Sheng, Suona*, Chinese percussion), and hybrid Guofeng / *Minzu Guanxianyue* / *Sizhu* orchestration blending Chinese instruments with Western strings, piano, and cinematic/pop rhythm sections.

**Independent Test**:
- Verify `music_maker_plugin/skills/chinese-guofeng-and-traditional-orchestration/SKILL.md` and its reference files trace every scale formula, *Xuangong* transformation, instrument range/technique, and orchestration pattern directly to the 16 extracted `.txt` documents in `tai lieu/02_nhac_co_trang_trung_quoc/` with zero fabricated claims.

### User Story 3 - Toolkit String Legato Continuity & Runs Helpers (TDD) (Priority: P1)
As a composer using `soundfont-music`, I want the Python toolkit (`engine/song.py` and `engine/expression.py`) to support non-gapped string chord sustain (`Track(..., gate=...)` defaulting to `0.98` for full backward compatibility, plus `Track.legato_chords(...)` tying common tones across chord changes / bridging barlines with optional `overlap` or pedal and `Track.string_run(...)` for velocity-arched scale/arpeggio sweeps) so rendered WAV and exported MIDI strings no longer suffer involuntary end-of-bar cutoffs.

**Independent Test**:
- Write unit tests first (RED -> GREEN -> REFACTOR) covering `Track(gate=...)` default & override, `Track.legato_chords()` common-tone tying and overlap continuity, `Track.string_run()` ascending/descending sweeps with crescendo velocity contour, and backward compatibility with all existing tests.

### User Story 4 - Ecosystem Wiring, Validation & Code Review (Priority: P1)
As a maintainer, I want `orchestration-arrangement` (`SKILL.md`, `strings.md`), `pop-ballad-arranging` (`strings-pop-ballad-orchestration.md`), `genre-style-encyclopedia` (`style-maps/style-map-chinese.md`, `genres/cpop-and-southeast-asian-pop.md`), `music-theory-harmony`, `soundfont-music` (`SKILL.md`, `references/toolkit.md`), `rules/AGENTS.md`, `agents/`, `THIRD_PARTY.md`, `plugin.json` (`1.11.0`), and `README.md` cleanly updated and verified via `agy plugin validate --strict`, unit tests, and `code-reviewer`.

**Independent Test**:
- Run `agy plugin validate --strict music_maker_plugin` (expect 0 errors/warnings, `skills 16`), run all unit tests in `tools/tests/`, verify zero `tai lieu` path leaks inside `music_maker_plugin/`, and pass `code-reviewer` with 0 CRITICAL/HIGH issues.

### Edge Cases
- **Backward Compatibility in `song.py`**: Default `Track(..., gate=0.98)` must remain `0.98` so existing piano/drum/bass renders do not change unless `gate` or `legato_chords()` is used.
- **Zero Fabrication & Scoped Citations**: Every numerical range, instrument tuning, MIDI CC convention, and theory claim in both new skills must come strictly from the 46 `.txt` files in `tai lieu/` (or existing verified `midi_map.md` / toolkit APIs). Never leak `tai lieu/` paths inside `music_maker_plugin/`.
- **English Skill Content & Zero-Code Persona**: All skill/reference files inside `music_maker_plugin/` must be written in English and preserve the Zero-Code User Persona (marking any toolkit API references strictly as internal handoff/toolkit usage).

## Requirements *(mandatory)*

### Functional Requirements
- **FR-001**: Create `music_maker_plugin/skills/strings-arranging-and-articulation/SKILL.md` + `references/00-navigation.md` + 3 thematic reference files engineered via `llm-prompt-optimizer` (RSCIT, Anti-Hallucination & Uncertainty Guardrail, Positive Coordination Rules, 6-step CoT, 2 Few-Shot examples matching Output Format, Token-compressed Navigation Map, Output Format at end).
- **FR-002**: Create `music_maker_plugin/skills/chinese-guofeng-and-traditional-orchestration/SKILL.md` + `references/00-navigation.md` + 3 thematic reference files engineered via `llm-prompt-optimizer` with the same structural rigor.
- **FR-003**: Accurately distill all 46 extracted `.txt` documents in `tai lieu/{01_strings_advanced,02_nhac_co_trang_trung_quoc}/` into those reference files with exact source citations and zero fabrication, while keeping `tai lieu/` intact on disk.
- **FR-004**: Upgrade `soundfont-music/scripts/toolkit/engine/song.py` (via TDD) with `Track(..., gate=0.98)`, `Track.legato_chords(...)` (common-tone tying, smooth voice leading via `engine.voicing.voice_lead`, optional `overlap` / `pedal`), and `Track.string_run(...)` (rapid scalar/arpeggio sweep with velocity arch), documented in `soundfont-music/references/toolkit.md`.
- **FR-005**: Cross-wire both new skills across `orchestration-arrangement`, `pop-ballad-arranging`, `genre-style-encyclopedia`, `music-theory-harmony`, `soundfont-music`, `rules/AGENTS.md`, `agents/`, `THIRD_PARTY.md`, `plugin.json` (`1.11.0`), and `README.md`.

### Success Criteria
- **SC-001**: 100% of the 46 extracted `.txt` source documents in `tai lieu/` are accurately represented in the two new skills with 0 invented rules, numbers, or citations.
- **SC-002**: All unit tests in `tools/tests/` (including new string continuity & runs tests) pass 100%.
- **SC-003**: `agy plugin validate --strict music_maker_plugin` passes with 0 errors and 0 warnings (`skills 16 · agents 6 · rules 1`).
- **SC-004**: `code-reviewer` reports 0 CRITICAL or HIGH issues; work is logged in `GEMINI.md`.

## Assumptions
- `tai lieu/` remains preserved on disk untouched as the user's local study library.
- Existing `tools/tests/` test suites continue to pass without regression.
