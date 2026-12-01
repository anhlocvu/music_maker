# EDM Synth Layering, Filter Sweeps & Toolkit DSP Workflow

Grounded in Adam Szabo (*How to Emulate the Super Saw*, KTH 2010), Vadim Zavalishin (*The Art of VA Filter Design* v2.1.2, 2018), Vesa Välimäki & Martin Finke (*PolyBLEP Antialiasing*), *Sound On Sound* (*Side-chaining*), Tarekith (*Mixdowns.pdf*), and the `soundfont-music` Python toolkit API.

## 1. Acoustic & DSP Foundations in the Toolkit
- **PolyBLEP Oscillators (`engine/synth.py`)**: Raw naive saw/pulse waves fold harmonics above Nyquist back into audible space as harsh digital aliasing. The toolkit's EDM synths use vectorized `polyblep()` phase-discontinuity correction for clean high-register leads and chords.
- **Szabo (2010) 7-Voice SuperSaw (`supersaw`, `supersaw_lead`, `future_bass_chord`)**: Emulates the Roland JP-8000 Super Saw with 7 detuned PolyBLEP sawtooths (`±1.95%`, `±6.25%`, `±10.8%` max spread scaled by Szabo's 11th-degree detune curve), stereo voice panning, center/side mix balance curves, and a key-tracked fundamental high-pass filter eliminating sub-fundamental noise.
- **VA Resonant Filter Sweeps (`engine/fx.py` -> `svf_filter`)**: Direct-Form-I history-preserved biquad/SVF filtering (`mode="hp"|"lp"|"bp"`) enables smooth logarithmic `cutoff_hz` sweeps (`sweep=(t0_s, t1_s, f0_hz, f1_hz)`) without stepping clicks—essential for Intro LPF openings (`300 Hz -> 3 kHz`) and Build-up HPF risers (`90 Hz -> 1.8 kHz`).
- **Sidechain Pumping (`Track.duck`)**: Ducks pads, supersaws, mid-bass, and sub-bass cleanly on kick (or snare) triggers (`depth_db=8..12`, `attack_ms=4..8`, `release_ms=30000/bpm` for an 8th-note pump or `60–150 ms` for tight sub clearing).
- **Mix Slot Hygiene (`Tarekith`, `EDMProd`)**:
  - Keep `< 120 Hz` strictly mono (`Track.mono_below(120.0)`).
  - High-pass wide chords, leads, and delay throws (`filter("hp", 180.0)` / `delay_fx(..., hp_hz=350.0)`) so low-end mud never eats drop headroom.
  - Keep rough mix peaks controlled (`-6 dBFS` target headroom in DAW workflows) and render EDM masters with `song.render(..., loudness="club")` (`~-9 LUFS`, soft-clip + lookahead limiter `<= -1.0 dBTP`) or `loudness="streaming"` (`~-14 LUFS`).

## 2. Internal Toolkit Reference: Complete Intro -> Build -> Drop Chain
```python
from engine import edm, song as song_mod

s = song_mod.Song("Festival Prog Drop", bpm=128, room=0.9)
drums = s.track("drums", "kick_909", volume=0.95, reverb=0.0)
clap = s.track("clap", "clap_edm", volume=0.72, reverb=0.18)
snare_b = s.track("snare_build", "snare_edm", volume=0.52, reverb=0.15)
riser = s.track("riser", "noise_riser", volume=0.42, reverb=0.25)
down = s.track("down", "downlifter", volume=0.45, reverb=0.2)
sub = s.track("sub", "sub_bass", volume=0.88, reverb=0.0)
mid = s.track("mid", "reese_bass", volume=0.55, reverb=0.05)
wide = s.track("wide", "supersaw", volume=0.76, reverb=0.16)
lead = s.track("lead", "supersaw_lead", volume=0.78, reverb=0.22)

# Intro (bars 1-4 = beats 0..16): filtered pluck/lead tease, NO kick/sub
lead.seq("A4 . C5 E5 | G5 . E5 C5 | F4 . A4 C5 | E5 . D5 B4", step=1.0, at=0.0, vel=84)
lead.filter_sweep(mode="lp", start_beat=0.0, end_beat=16.0, start_hz=380.0, end_hz=4500.0, resonance=0.32)

# Build-Up (bars 5-8 = beats 16..32): HPF sweep + accelerating pitch-rising snare + riser + 1-beat breath
edm.snare_roll(snare_b, start_beat=16.0, bars=4, vel_start=50, vel_end=118, pitch_rise_semi=7.0, pre_drop_cut_beats=1.0)
edm.build_riser(riser, start_beat=16.0, bars=4, pre_drop_cut_beats=1.0)

# Drop 1A (bars 9-16 = beats 32..64): 4/4 kick, claps on 2&4, frequency-separated drop_stack, downlifter on beat 32
drums.seq(("kick . . . " * 4 + "| ") * 8, step=0.25, at=32.0)
clap.seq((". . . . clap . . . . . . . clap . . . | ") * 8, step=0.25, at=32.0)
down.note("C4", beats=8.0, at=32.0, vel=90)
edm.drop_stack(sub, mid, wide, ["A3+C4+E4", "F3+A3+C4", "C4+E4+G4", "G3+B3+D4"] * 2, beats=4.0, at=32.0)

# Mix DSP Chain (applies cleanly to both mix and centered multi_track/ stems)
sub.duck(by="drums", depth_db=10.0, release_ms=160.0).mono_below(120.0)
mid.filter(mode="hp", cutoff_hz=150.0).duck(by="drums", depth_db=9.0).saturate(0.25)
wide.filter(mode="hp", cutoff_hz=200.0).duck(by="drums", depth_db=9.0)
lead.delay_fx(beats=0.75, feedback=0.32, mix=0.22, ping_pong=True, hp_hz=350.0)

mix = s.render("out/prog_drop.wav", loudness="club")
s.export_stems("out/prog_drop/multi_track", keep_pan=False)
```

## 3. Verification Checklist Before Delivery
1. **Score & Pre-Drop Audit**: Run `review_song(song, drop_beats=[32.0, ...])` to confirm `unrelieved_buildup_lows == []` and zero low-interval mud.
2. **Section Contrast Check**: Run `analysis.analyze_sections(mix, {"intro": ..., "build": ..., "drop": ...})` to verify positive Build-to-Drop LUFS lift (`>= +2 dB`) and `sub_120hz_corr >= 0.85`.
3. **Listening QA**: Run `slice_audio.py` across Intro, Build->Pre-Drop->Drop seam, and Drop B transitions and verify directly with `audio-listening-critic`.
