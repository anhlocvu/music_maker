"""TDD tests for EDM synthesis, DSP effects (fx.py), arrangement helpers (edm.py), and diagnostics."""
import math
import os
import sys
import tempfile
import unittest

import numpy as np

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLKIT_DIR = os.path.join(
    REPO_ROOT, "music_maker_plugin", "skills", "soundfont-music", "scripts", "toolkit"
)
if TOOLKIT_DIR not in sys.path:
    sys.path.insert(0, TOOLKIT_DIR)

from engine import analysis, edm, fx, instruments, review, song as song_mod, synth  # noqa: E402


class TestEdmSynthsAndFx(unittest.TestCase):
    def test_edm_synths_render_finite_stereo_and_expected_shapes(self):
        required = (
            "supersaw", "supersaw_lead", "future_bass_chord", "edm_pluck",
            "sub_bass", "reese_bass", "acid_bass", "wobble_bass", "bass_808",
            "noise_riser", "downlifter", "impact_hit", "reverse_cymbal",
            "kick_909", "kick_808", "snare_edm", "clap_edm", "hat_edm",
        )
        for name in required:
            self.assertIn(name, synth.SYNTHS)
            inst = instruments.load(name)
            arr = inst.render(60 if "bass" not in name else 36, 110, 0.5, sr=44100)
            self.assertEqual(arr.ndim, 2)
            self.assertEqual(arr.shape[1], 2)
            self.assertEqual(arr.dtype, np.float32)
            self.assertTrue(np.all(np.isfinite(arr)))
            self.assertGreater(float(np.abs(arr).max()), 0.01)

        # Supersaw should be wider than mono sub_bass (L != R for supersaw, L == R for sub_bass)
        saw = synth.SYNTHS["supersaw_lead"].render(60, 100, 0.5, sr=44100)
        sub = synth.SYNTHS["sub_bass"].render(36, 100, 0.5, sr=44100)
        self.assertGreater(float(np.mean(np.abs(saw[:, 0] - saw[:, 1]))), 1e-3)
        self.assertLess(float(np.mean(np.abs(sub[:, 0] - sub[:, 1]))), 1e-6)

        # Noise riser centroid / high-frequency energy should rise from start to end
        riser = synth.SYNTHS["noise_riser"].render(60, 110, 2.0, sr=44100)[:, 0]
        early = riser[:22050]
        late = riser[-22050:]
        self.assertGreater(float(np.sqrt(np.mean(late ** 2))), float(np.sqrt(np.mean(early ** 2))))

    def test_tpt_svf_filter_sweep_and_mono_below_and_saturate(self):
        sr = 44100
        t = np.arange(sr, dtype=np.float32) / sr
        # Mix 60 Hz sub + 4000 Hz tone, panned L/R differently
        low = np.sin(2 * np.pi * 60.0 * t)
        hi = np.sin(2 * np.pi * 4000.0 * t)
        stereo = np.stack([low * 0.8 + hi * 0.4, low * 0.1 + hi * 0.8], axis=1).astype(np.float32)

        # High-pass at 500 Hz should remove almost all 60 Hz energy
        hp = fx.svf_filter(stereo, sr, mode="hp", cutoff_hz=500.0, resonance=0.2)
        low_only = np.stack([low, low], axis=1).astype(np.float32)
        hp_low = fx.svf_filter(low_only, sr, mode="hp", cutoff_hz=500.0, resonance=0.2)
        self.assertLess(float(np.sqrt(np.mean(hp_low ** 2))), 0.08)
        self.assertGreater(float(np.sqrt(np.mean(hp ** 2))), 0.25)

        # Sweeping LP from 150 Hz -> 6000 Hz increases energy of 4000 Hz over time
        hi_only = np.stack([hi, hi], axis=1).astype(np.float32)
        swept = fx.svf_filter(hi_only, sr, mode="lp", sweep=(0.0, 1.0, 150.0, 6000.0), resonance=0.35)
        self.assertGreater(
            float(np.sqrt(np.mean(swept[-10000:] ** 2))),
            float(np.sqrt(np.mean(swept[:10000] ** 2))) * 3.0,
        )

        # mono_below(150) should equalize L and R for 60 Hz while preserving 4000 Hz L/R diff
        mono_sub = fx.apply_mono_below(stereo, sr, hz=150.0)
        low_diff = fx.svf_filter(mono_sub, sr, mode="lp", cutoff_hz=120.0, resonance=0.1)
        self.assertLess(float(np.mean(np.abs(low_diff[:, 0] - low_diff[:, 1]))), 0.02)
        hi_diff = fx.svf_filter(mono_sub, sr, mode="hp", cutoff_hz=1000.0, resonance=0.1)
        self.assertGreater(float(np.mean(np.abs(hi_diff[:, 0] - hi_diff[:, 1]))), 0.1)

        # saturate produces finite harmonics without clipping above 1
        sat = fx.apply_saturate(hi_only * 0.8, drive=0.6)
        self.assertTrue(np.all(np.isfinite(sat)))
        self.assertLessEqual(float(np.abs(sat).max()), 1.0)

    def test_sidechain_ducking_and_trance_gate_and_delay(self):
        sr = 44100
        bpm = 120.0
        # 2 seconds = 4 beats at 120 BPM
        n = sr * 2
        t = np.arange(n, dtype=np.float32) / sr
        tone = np.sin(2 * np.pi * 220.0 * t)
        pad = np.stack([tone, tone], axis=1).astype(np.float32) * 0.7

        ducked = fx.apply_sidechain(pad, trigger_times_sec=[0.0, 0.5, 1.0, 1.5], sr=sr, depth_db=12.0, attack_ms=4.0, release_ms=160.0)
        # Right at kick (0.505..0.525s) RMS must be significantly lower than pre-next-kick (0.92..0.98s)
        at_kick = float(np.sqrt(np.mean(ducked[int(0.505 * sr):int(0.525 * sr)] ** 2)))
        recovered = float(np.sqrt(np.mean(ducked[int(0.92 * sr):int(0.98 * sr)] ** 2)))
        self.assertLess(at_kick, recovered * 0.45)

        gated = fx.apply_gate(pad, bpm=bpm, sr=sr, pattern="x.x.", step_beats=0.5, depth=0.95)
        # Beat 0..0.5 open, Beat 0.5..1.0 muted
        step0 = float(np.sqrt(np.mean(gated[int(0.05 * sr):int(0.2 * sr)] ** 2)))
        step1 = float(np.sqrt(np.mean(gated[int(0.30 * sr):int(0.45 * sr)] ** 2)))
        self.assertLess(step1, step0 * 0.2)

        # Ping-pong delay on a short impulse should create stereo echoes after the impulse
        imp = np.zeros((sr * 2, 2), dtype=np.float32)
        imp[:2000, :] = 0.6
        delayed = fx.apply_delay(imp, bpm=120.0, sr=sr, beats=0.5, feedback=0.4, mix=0.5, ping_pong=True, hp_hz=200.0)
        # Echo 1 at 0.5 beats = 0.25s = sample 11025
        echo_win = delayed[int(0.24 * sr):int(0.32 * sr)]
        self.assertGreater(float(np.abs(echo_win).max()), 0.05)

    def test_song_track_fx_chain_export_stems_and_club_loudness(self):
        s = song_mod.Song("EdmChainTest", bpm=128, room=0.1)
        drums = s.track("drums", "kick_909", volume=0.95, reverb=0.0)
        drums.seq("kick . . . kick . . . | kick . . . kick . . .", step=0.25)

        sub = s.track("sub", "sub_bass", volume=0.8, reverb=0.0)
        sub.seq("C2 - - - - - - - | F1 - - - - - - -", step=0.25)
        sub.duck(by="drums", depth_db=10.0)
        sub.mono_below(120.0)

        chords = s.track("chords", "supersaw", volume=0.65, pan=0.35, reverb=0.15)
        chords.seq("C4+E4+G4 - - - - - - - | F3+A3+C4 - - - - - - -", step=0.25)
        chords.filter_sweep(mode="hp", start_beat=0.0, end_beat=4.0, start_hz=1200.0, end_hz=150.0, resonance=0.3)
        chords.duck(by="drums", depth_db=8.0)

        mix_bal = s.render(loudness="balanced")
        mix_club = s.render(loudness="club")
        self.assertTrue(np.all(np.isfinite(mix_club)))
        self.assertLessEqual(float(np.abs(mix_club).max()), 0.99)
        self.assertGreater(
            analysis.analyze_wav(mix_club)["k_weighted_lufs"],
            analysis.analyze_wav(mix_bal)["k_weighted_lufs"],
        )

        with tempfile.TemporaryDirectory() as tmp:
            stems = s.export_stems(tmp, keep_pan=False)
            self.assertEqual(len(stems), 3)
            rep = analysis.analyze_song_mix(os.path.join(tmp, "03_chords.wav"), stems_dir=tmp)
            self.assertTrue(rep["all_stems_centered"])

    def test_edm_helpers_and_diagnostics(self):
        s = song_mod.Song("DropContrastTest", bpm=128, room=0.1)
        drums = s.track("drums", "kick_909", volume=0.95, reverb=0.0)
        snare = s.track("snare_build", "snare_edm", volume=0.52, reverb=0.1)
        riser = s.track("riser", "noise_riser", volume=0.42, reverb=0.2)
        sub = s.track("sub", "sub_bass", volume=0.85, reverb=0.0)
        mid = s.track("mid", "reese_bass", volume=0.58, reverb=0.05)
        wide = s.track("wide", "supersaw", volume=0.78, reverb=0.15)

        # Build: bars 1-4 (beats 0..16), Drop: bars 5-8 (beats 16..32)
        edm.snare_roll(snare, start_beat=0.0, bars=4, vel_start=50, vel_end=118, pitch_rise_semi=7.0, pre_drop_cut_beats=1.0)
        edm.build_riser(riser, start_beat=0.0, bars=4, pre_drop_cut_beats=1.0)
        # Drop drums & stacked synths at beat 16..32 (4 beats per bar = 16 steps at 0.25)
        drums.seq("kick . . . kick . . . kick . . . kick . . . | " * 4, step=0.25, at=16.0)
        edm.drop_stack(sub, mid, wide, ["A3+C4+E4", "F3+A3+C4", "C4+E4+G4", "G3+B3+D4"], beats=4.0, at=16.0)
        sub.duck(by="drums", depth_db=10.0)
        wide.duck(by="drums", depth_db=8.0)

        # Pre-drop silence check: no snare/riser events inside [15.0, 16.0)
        for tr in (snare, riser):
            for st, dur, _k, _v, _b in tr.events:
                self.assertLess(st + dur, 15.01)

        # Snare roll must accelerate and pitch-rise
        self.assertGreater(len(snare.events), 20)
        self.assertIsNotNone(snare.events[-1][4])

        # Review & section analysis
        rep = review.review_song(s, drop_beats=[16.0])
        self.assertEqual(rep["unrelieved_buildup_lows"], [])

        mix = s.render(loudness="club", trim=False)
        sec_rep = analysis.analyze_sections(
            mix,
            sections={"build": (0.0, s.beats_to_sec(15.0)), "drop": (s.beats_to_sec(16.0), s.beats_to_sec(32.0))},
            sr=song_mod.SR,
        )
        self.assertGreater(sec_rep["drop"]["k_weighted_lufs"], sec_rep["build"]["k_weighted_lufs"] + 2.0)
        self.assertGreater(sec_rep["drop"]["sub_120hz_corr"], 0.85)

    def test_wobble_continuity_snare_pitch_rise_and_drum_tail_fades(self):
        # 1. wobble_bass must have zero 128-sample filter reset discontinuities
        wob = synth.SYNTHS["wobble_bass"].render(36, 110, 0.5, sr=44100)[:, 0]
        diffs = np.abs(np.diff(wob))
        boundary_jumps = diffs[127::128]
        interior_jumps = np.delete(diffs, np.arange(127, len(diffs), 128))
        self.assertLess(float(np.mean(boundary_jumps)), float(np.mean(interior_jumps)) * 2.5)

        # 2. snare_edm must apply pitch bend (snare_roll rise) and fade smoothly to zero at tail
        flat_sn = synth.SYNTHS["snare_edm"].render(38, 110, 0.12, sr=44100)[:, 0]
        bent_sn = synth.SYNTHS["snare_edm"].render(
            38, 110, 0.12, sr=44100, bend=("norm", False, ((0.0, 7.0), (1.0, 7.0)))
        )[:, 0]
        freqs = np.fft.rfftfreq(len(flat_sn), 1.0 / 44100)
        c_flat = float(np.sum(freqs * (np.abs(np.fft.rfft(flat_sn)) ** 2)) / np.sum(np.abs(np.fft.rfft(flat_sn)) ** 2))
        c_bent = float(np.sum(freqs * (np.abs(np.fft.rfft(bent_sn)) ** 2)) / np.sum(np.abs(np.fft.rfft(bent_sn)) ** 2))
        self.assertGreater(c_bent, c_flat + 150.0)

        for dname in ("kick_909", "kick_808", "snare_edm", "clap_edm", "hat_edm", "downlifter", "impact_hit"):
            buf = synth.SYNTHS[dname].render(38, 110, 0.12, sr=44100)
            self.assertLess(float(np.abs(buf[-1]).max()), 1e-4)

    def test_edm_drums_fx_review_classification_midi_channel_and_edge_cases(self):
        import mido

        s = song_mod.Song("ClassAndCutTest", bpm=128, room=0.0)
        kick = s.track("kick_tr", "kick_909", volume=0.9, reverb=0.0)
        snare = s.track("snare_build", "snare_edm", volume=0.8, reverb=0.0)
        clap = s.track("clap", "clap_edm", volume=0.7, reverb=0.0)
        riser = s.track("riser", "noise_riser", volume=0.5, reverb=0.0)
        sub = s.track("sub", "sub_bass", volume=0.8, transpose=2, reverb=0.0)
        mid = s.track("mid", "reese_bass", volume=0.5, transpose=2, reverb=0.0)
        wide = s.track("wide", "supersaw", volume=0.7, transpose=2, reverb=0.0)
        empty = s.track("empty_pad", "supersaw", volume=0.5)
        empty.filter("hp", 200.0).filter_sweep("lp", 0.0, 4.0, 400.0, 4000.0).duck(by=["kick_tr", "clap"])

        # Sustained 4-beat sub note crossing drop_beat=16.0 BEFORE pre_drop_cut
        sub.seq("C2 - - - - - - - - - - - - - - -", step=0.25, at=12.0)
        sub.pedal(12.0, 16.5)
        edm.snare_roll(snare, start_beat=0.0, bars=4, pitch_rise_semi=7.0, pre_drop_cut_beats=1.0)
        edm.build_riser(riser, start_beat=0.0, bars=4, pre_drop_cut_beats=1.0)
        clap.seq(". . . . clap . . . | " * 2, step=0.25, at=16.0)
        kick.seq("kick . . . kick . . . | " * 2, step=0.25, at=16.0)

        # Negative test: sustained 4-beat sub crossing [15.0, 16.0) must be flagged
        rep_bad = review.review_song(s, harmony=[(0.0, "Cm")], scale="C minor", drop_beats=[16.0])
        self.assertGreaterEqual(len(rep_bad["unrelieved_buildup_lows"]), 1)
        # EDM drums & riser must NOT cause false out_of_scale_bends or low_intervals
        self.assertEqual(rep_bad["out_of_scale_bends"], [])
        self.assertEqual(rep_bad["low_intervals"], [])

        # pre_drop_cut truncates sustained sub + splits CC64 pedal + silences audio in [15.0, 16.0)
        sub.automate_gain([(0.0, 0.8), (16.0, 0.8)])
        edm.pre_drop_cut([sub, snare, riser], drop_beat=16.0, cut_beats=1.0)
        rep_fixed = review.review_song(s, harmony=[(0.0, "Cm")], scale="C minor", drop_beats=[16.0])
        self.assertEqual(rep_fixed["unrelieved_buildup_lows"], [])
        self.assertTrue(all(pe <= 15.001 or ps >= 15.999 for ps, pe in sub.pedals))

        # drop_stack honors transpose and slash bass ("Am/E" -> bass E, wide A-C-E)
        edm.drop_stack(sub, mid, wide, ["Am/E"], beats=4.0, at=16.0)
        last_sub_key = sub.events[-1][2]
        # E1 = 28, + transpose(2) = 30 (F#1)
        self.assertEqual(last_sub_key, 30)

        # Kick + clap list ducking works cleanly & export_midi routes EDM drums to channel 9
        wide.duck(by=["kick_tr", "clap"], depth_db=8.0)
        mix = s.render(loudness="club", trim=False)
        cut_slice = mix[int(s.beats_to_sec(15.05) * song_mod.SR):int(s.beats_to_sec(15.95) * song_mod.SR)]
        self.assertLess(float(np.abs(cut_slice).max()), 0.05)

        with tempfile.TemporaryDirectory() as tmp:
            mid_path = os.path.join(tmp, "edm.mid")
            s.export_midi(mid_path)
            mf = mido.MidiFile(mid_path)
            drum_chs = {
                msg.channel
                for tr in mf.tracks
                if any(k in tr.name for k in ("kick_tr", "snare_build", "clap"))
                for msg in tr
                if msg.type == "note_on"
            }
            self.assertEqual(drum_chs, {9})

        # fx.master_loudness edge cases: 1D mono, empty, and streaming attenuation
        self.assertEqual(fx.master_loudness(np.array([], dtype=np.float32), mode="club").size, 0)
        t_arr = np.arange(44100, dtype=np.float32) / 44100.0
        hot_mono = (np.sin(2 * np.pi * 220.0 * t_arr) * 0.95).astype(np.float32)
        stream_out = fx.master_loudness(hot_mono, sr=44100, mode="streaming")
        self.assertEqual(stream_out.ndim, 1)
        self.assertLess(analysis.analyze_wav(stream_out)["k_weighted_lufs"], -10.5)


if __name__ == "__main__":
    unittest.main()
