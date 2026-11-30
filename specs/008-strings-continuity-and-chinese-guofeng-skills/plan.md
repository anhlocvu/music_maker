# Implementation Plan: `strings-arranging-and-articulation` & `chinese-guofeng-and-traditional-orchestration` + Toolkit String Continuity

**Branch**: `008-strings-continuity-and-chinese-guofeng-skills` | **Date**: 2026-11-30 | **Spec**: [spec.md](file:///C:/Users/LCBoy/Desktop/data/github%20repository/music_maker/specs/008-strings-continuity-and-chinese-guofeng-skills/spec.md)

## Summary
1. **Toolkit String Continuity & Runs Upgrade (TDD — `soundfont-music/scripts/toolkit/`)**:
   - `engine/song.py`:
     - Add `gate=0.98` parameter to `Track.__init__` (defaults to `0.98` for 100% backward compatibility; allows `gate >= 1.0` for seamless bowed sustain).
     - Add `Track.legato_chords(chords, beats=4.0, at=None, vel=75, tie_common=True, overlap=0.04, pedal=False, voice_lead_from=None, top_voice=None)`: links consecutive chords smoothly by tying repeated/common-tone MIDI pitches across barlines, applying slight `overlap` or optional `pedal` so bowed presets never drop to silence between chords.
     - Add `Track.string_run(notes, step=0.125, at=None, vel_start=62, vel_end=108, overlap=0.02, tail_hold=0.5)`: sequences fast ascending/descending scale or arpeggio runs ("xoạt string") with smooth crescendo velocity contour and clean target-note landing.
   - `tools/tests/test_toolkit_strings.py`: Unit tests written first (RED -> GREEN) verifying `gate` behavior, common-tone tying across bars in `legato_chords()`, overlap/pedal continuity, `string_run()` velocity arch & target landing, and non-regression.

2. **New Skill 1 (`music_maker_plugin/skills/strings-arranging-and-articulation/`, English)**:
   - `SKILL.md`: Engineered via `llm-prompt-optimizer` (RSCIT, Anti-Hallucination & Uncertainty Guardrail, Positive Coordination Rules, 6-step CoT, 2 Few-Shot examples matching Output Format, Token-compressed Navigation Map, Output Format placed at end, Dual Priority `References ‖ midi_map.md`, Zero-Code User Persona).
   - `references/00-navigation.md`: Minimal-loading router (1–3 files per call) + boundaries (`pop-ballad-arranging`, `orchestration-arrangement`, `chinese-guofeng-and-traditional-orchestration`).
   - `references/continuous-voicing-ties-and-pads.md`: Distills RJ Miller (*Contemporary Orchestration*), Alan Belkin (*Theory of Orchestration*, *Workbook*, *Continuity*, *Voice Leading*, *Movement & Resonance*, *Preliminary Considerations*), Berklee (*Writing String Pads* staggered bowing), Open Music Theory (*Core Principles of Orchestration*), MusicTech, Native Instruments, Kyle Daniel Gordon, StringSection.
   - `references/bowing-articulations-and-runs.md`: Distills VSL (*Orchestral Strings I & II*, *Solo Strings*, *Appassionata Strings*), Spitfire (*Symphonic Strings*, *Symphony Orchestra v4*, *Albion ONE*), Garritan (*GPO 4*), UVI (*Orchestral Suite 2*), 4 Midwest Clinic handouts (*Bowing Styles for the Ages*, *Bowing Concepts*, *Full Orchestra Rehearsal*, *Tone Production*), RJ Miller, covering every bowing stroke, divisi math, runs, sweeps, flourishes, and cross-section handoffs.
   - `references/midi-strings-cc1-cc11-and-realism.md`: Distills Modwheel (*MIDI CC11 vs CC1*), EastWest (*Opus*), VSL, Spitfire, Garritan GPO, UVI, Berklee, MusicTech, Native Instruments covering legato note overlap, attack pre-shift, CC1 dynamic crossfade vs. CC11 expression swell, keyswitching, and avoiding robotic block chords.

3. **New Skill 2 (`music_maker_plugin/skills/chinese-guofeng-and-traditional-orchestration/`, English)**:
   - `SKILL.md`: Engineered via `llm-prompt-optimizer` with identical prompt architecture, Dual Priority `References ‖ midi_map.md`, and Zero-Code User Persona.
   - `references/00-navigation.md`: Minimal-loading router + boundaries (`music-theory-harmony`, `orchestration-arrangement`, `strings-arranging-and-articulation`, `guitar-bass-expression`, `genre-style-encyclopedia`).
   - `references/pentatonic-modes-xuangong-and-harmony.md`: Distills Nathan Lam (*MTO 30.1: Pentatonic Xuangong Transformations*), HK EDB (*Listening to Chinese Music*), GBSPress, Miami DMA (*Merging East with West*), LibreTexts (*Music of China*), arXiv (`2409.02421` FolkDB) covering Gong/Shang/Jue/Zhi/Yu, 7-tone Yayue/Qingyue/Yanyue, *Bian/Qing* tones, *Xuangong* transpositions, quartal/quintal/added-note modal harmony, avoiding tritone/leading-tone clashes, and *heterophony* (`支声复调`).
   - `references/chinese-instruments-idioms-and-midi.md`: Distills EastWest (*Silk User Manual*), UC Santa Cruz PhD (*Pipa Integration*), Miami DMA, HK EDB, Singapore MOE (*Chinese Orchestra Guide*), Sound of Dragon, arXiv (`2501.09972` GVMGen, `1910.05447` Guzheng, `1910.09021` Erhu, `2108.08470` ChMusic) covering ranges, tunings, idiomatic fingering/ornaments, and MIDI keyswitch/pitch-bend/glissando rules for Guzheng, Pipa, Erhu, Zhonghu, Dizi, Xiao, Yangqin, Sheng, Suona, and Chinese percussion.
   - `references/guofeng-and-hybrid-orchestration.md`: Distills HK EDB, Singapore MOE, Miami DMA, UCSC PhD, SYCM (*The New Voice of Yue-Fu*), Transformance, SoundAtlas (*Guofeng*) covering traditional ensemble (*Sizhu*, *Minzu Guanxianyue*) and modern Guofeng / Xianxia / Wuxia East–West hybrid scoring with Western strings, piano, and cinematic/pop percussion.

4. **Ecosystem Wiring, Validation & Review (`v1.11.0`)**:
   - Wire into `orchestration-arrangement` (`SKILL.md`, `references/instrument-idiom/strings.md`), `pop-ballad-arranging` (`SKILL.md`, `references/strings-pop-ballad-orchestration.md`), `genre-style-encyclopedia` (`SKILL.md`, `references/style-maps/style-map-chinese.md`, `references/genres/cpop-and-southeast-asian-pop.md`), `music-theory-harmony/SKILL.md`, `soundfont-music` (`SKILL.md`, `references/toolkit.md`), `rules/AGENTS.md`, `agents/{executive-producer,composer-theorist,groove-arranger,orchestral-bigband-arranger,soundfont-mix-engineer}.md`, `THIRD_PARTY.md`, `plugin.json` (`1.11.0`), and `README.md`.
   - Verify via `unittest`, zero `tai lieu` leak check, `agy plugin validate --strict music_maker_plugin`, `code-reviewer`, and log to `GEMINI.md`.

## Technical Context
- **Languages/Formats**: Python 3.11 (`engine/song.py`, `unittest`) + Markdown skill prompts (`music_maker_plugin/`, English)
- **Target Platform**: Antigravity plugin (`agy plugin validate --strict`)
- **Constraints**: Preserve `tai lieu/` intact on disk; 0 `tai lieu/` path leaks in `music_maker_plugin/`; 100% factual grounding in the 46 `.txt` sources; 100% backward compatibility in `engine/song.py`.

## Constitution Check
- Self-contained plugin skills, TDD for toolkit code changes, explicit cross-skill boundaries, strict validation + `code-reviewer`. Pass.

## Project Structure
```text
specs/008-strings-continuity-and-chinese-guofeng-skills/
├── spec.md
├── plan.md
├── tasks.md
└── checklists/requirements.md

music_maker_plugin/
├── plugin.json                                     # bump 1.10.0 -> 1.11.0
├── README.md & THIRD_PARTY.md
├── rules/AGENTS.md
├── agents/{executive-producer,composer-theorist,groove-arranger,orchestral-bigband-arranger,soundfont-mix-engineer}.md
└── skills/
    ├── strings-arranging-and-articulation/         # NEW
    │   ├── SKILL.md
    │   └── references/
    │       ├── 00-navigation.md
    │       ├── continuous-voicing-ties-and-pads.md
    │       ├── bowing-articulations-and-runs.md
    │       └── midi-strings-cc1-cc11-and-realism.md
    ├── chinese-guofeng-and-traditional-orchestration/ # NEW
    │   ├── SKILL.md
    │   └── references/
    │       ├── 00-navigation.md
    │       ├── pentatonic-modes-xuangong-and-harmony.md
    │       ├── chinese-instruments-idioms-and-midi.md
    │       └── guofeng-and-hybrid-orchestration.md
    ├── soundfont-music/{SKILL.md,references/toolkit.md,scripts/toolkit/engine/song.py}
    ├── orchestration-arrangement/{SKILL.md,references/instrument-idiom/strings.md}
    ├── pop-ballad-arranging/{SKILL.md,references/strings-pop-ballad-orchestration.md}
    ├── genre-style-encyclopedia/{SKILL.md,references/style-maps/style-map-chinese.md,references/genres/cpop-and-southeast-asian-pop.md}
    └── music-theory-harmony/SKILL.md

tools/tests/test_toolkit_strings.py                 # NEW TDD unit tests
```
