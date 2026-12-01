# Electronic music: built-in PolyBLEP EDM synths and SoundFont pairing

Read this when choosing a synth or transition sound for an electronic track in `soundfont-music`: pair the user's registered `.sf2` presets (`list_presets.py`) with the built-in anti-aliased PolyBLEP EDM synths, basses, transition FX, and 909/808 drum voices in `engine/synth.py`, plus `Track` DSP chains in `engine/fx.py` and build/drop helpers in `engine/edm.py`. For Intro/Instrumental/Drop architecture and mixing slots, also consult `edm-drop-and-section-craft`.

## Built-in EDM Synths, Basses, FX & Drum Voices (`engine/synth.py`)

| Role | Built-in `soundfont-music` instrument name | Acoustic / DSP behavior |
|---|---|---|
| Anthem chords & wide stacks | `supersaw` | 7 PolyBLEP sawtooths using Szabo (2010) detune/mix curves, wide stereo spread, and fundamental HPF |
| Focused EDM lead | `supersaw_lead` | Tighter stereo width and brighter unison focus for cutting through chord beds |
| Future-bass chords | `future_bass_chord` | Wide detuned stack with gentle pitch wobble (`lfo`) and `6.8 kHz` LP warmth; pair with `Track.duck(...)` |
| Plucks & arpeggios | `edm_pluck` | Dual PolyBLEP saw through decaying resonant LP sweep; pair with `Track.delay_fx(beats=0.75, ping_pong=True)` |
| Pure & punchy low-end | `sub_bass`, `bass_808` | Mono sine + gentle 2nd harmonic (`sub_bass`) or `+14 st` pitch-punched saturated 808 (`bass_808`); keep `< 120 Hz` mono |
| Mid-bass grit & modulation | `reese_bass`, `acid_bass`, `wobble_bass` | Detuned LP Reese, 303 resonant envelope acid saw, or LFO-modulated dubstep wobble (`filter("hp", 150)` when layered over `sub_bass`) |
| Transitions & impacts | `noise_riser`, `downlifter`, `impact_hit`, `reverse_cymbal` | Band-pass rising noise sweep, downward LP wash, sub-punch + air impact, and reversed metallic cymbal swell |
| Electronic drums | `kick_909`, `kick_808`, `snare_edm`, `clap_edm`, `hat_edm` | Synthesized punchy EDM kit voices usable standalone or layered with `.sf2` Bank 128 electronic kits |

## Sources

- Chowning, J. M. (1973). The synthesis of complex audio spectra by means of frequency modulation. *Journal of the Audio Engineering Society* 21(7), 526–534. The synth engine's two-operator FM.
- Senior, M. (2010). [Creating & Using Synth Pad Sounds](https://www.soundonsound.com/techniques/creating-using-synth-pad-sounds). *Sound On Sound*, May 2010.
- Szabo, A. (2010). How to Emulate the Super Saw. Thesis, KTH Royal Institute of Technology.
- Välimäki, V. and Huovilainen, A. (2007). Antialiasing oscillators in subtractive synthesis. *IEEE Signal Processing Magazine* 24(2), 116–125.
- Välimäki, V., Nam, J., Smith, J. O. and Abel, J. S. (2010). Alias-suppressed oscillators based on differentiated polynomial waveforms. *IEEE Transactions on Audio, Speech, and Language Processing* 18(4), 786–798. With the one above, the PolyBLEP oscillators.
- Zavalishin, V. (2018). *The Art of VA Filter Design*, revision 2.1.0. Native Instruments. The analog filter models the synth's filters approximate.
