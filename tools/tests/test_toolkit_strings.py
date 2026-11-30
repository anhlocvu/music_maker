"""TDD tests for string continuity (gate, legato_chords common-tone ties, string_run)."""
import os
import sys
import tempfile
import unittest

import mido
import numpy as np

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLKIT_DIR = os.path.join(
    REPO_ROOT, "music_maker_plugin", "skills", "soundfont-music", "scripts", "toolkit"
)
if TOOLKIT_DIR not in sys.path:
    sys.path.insert(0, TOOLKIT_DIR)

from engine import song as song_mod  # noqa: E402


class TestStringContinuityAndRuns(unittest.TestCase):
    def test_track_gate_default_and_override_and_render_duration(self):
        s = song_mod.Song("GateTest", bpm=60, room=0.0)
        default_tr = s.track("default", "osc_sine")
        legato_tr = s.track("strings", "osc_sine", gate=1.5)
        self.assertAlmostEqual(default_tr.gate, 0.98)
        self.assertAlmostEqual(legato_tr.gate, 1.5)
        for bad in (0.0, -0.5, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                s.track("bad", "osc_sine", gate=bad)

        legato_tr.note("C4", beats=1.0, at=0.0)
        buf, _ = s._render_track(legato_tr, int(3.0 * song_mod.SR))
        # gate=1.5 stretches 1.0 beat (1.0s at 60 BPM) past 1.2s without cutting at 0.98s
        after_1_2s = buf[int(1.2 * song_mod.SR):int(1.4 * song_mod.SR)]
        self.assertGreater(float(np.sqrt(np.mean(after_1_2s ** 2))), 0.05)

    def test_legato_chords_ties_common_tones_and_overlaps_moving_voices(self):
        s = song_mod.Song("StringPadTest", bpm=60)
        tr = s.track("strings", "osc_sine", gate=1.02)
        # Cm (C4, Eb4, G4) -> Ab (C4, Eb4, Ab4) -> Bb (D4, F4, Bb4)
        # C4 and Eb4 are common between bars 1 and 2 and should tie into 8.0 beats.
        tr.legato_chords(
            ["C4+Eb4+G4", "C4+Eb4+Ab4", ("D4+F4+Bb4", 4.0, 88)],
            beats=4.0,
            vel=76,
            tie_common=True,
            overlap=0.06,
            top_lead=6,
        )
        # Cursor must align cleanly to exact total beats (12.0), never drifting by overlap
        self.assertAlmostEqual(tr._end(), 12.0, places=6)

        by_pitch = {}
        for start, dur, key, vel, _bend in tr.events:
            by_pitch.setdefault(key, []).append((start, dur, vel))

        c4 = song_mod.note_number("C4")
        eb4 = song_mod.note_number("Eb4")
        g4 = song_mod.note_number("G4")
        ab4 = song_mod.note_number("Ab4")

        # Common tones C4 and Eb4 tied seamlessly across bars 1-2 (start=0, dur=8.0 + overlap 0.06)
        self.assertEqual(len(by_pitch[c4]), 1)
        self.assertAlmostEqual(by_pitch[c4][0][0], 0.0, places=6)
        self.assertAlmostEqual(by_pitch[c4][0][1], 8.06, places=6)
        self.assertEqual(len(by_pitch[eb4]), 1)
        self.assertAlmostEqual(by_pitch[eb4][0][1], 8.06, places=6)

        # Moving voice G4 overlaps slightly into Ab4 at beat 4.0 without barline gap
        self.assertEqual(len(by_pitch[g4]), 1)
        self.assertAlmostEqual(by_pitch[g4][0][1], 4.06, places=6)

        # Ab4 moves into Bb at beat 8.0 with overlap, and top_lead boosts top voice velocity
        self.assertEqual(len(by_pitch[ab4]), 1)
        self.assertAlmostEqual(by_pitch[ab4][0][0], 4.0, places=6)
        self.assertAlmostEqual(by_pitch[ab4][0][1], 4.06, places=6)
        self.assertEqual(by_pitch[ab4][0][2], 82)  # 76 + top_lead(6)

        # Last chord notes end cleanly without trailing overlap past 12.0
        bb4 = song_mod.note_number("Bb4")
        self.assertAlmostEqual(by_pitch[bb4][0][0], 8.0, places=6)
        self.assertAlmostEqual(by_pitch[bb4][0][1], 4.0, places=6)
        self.assertEqual(by_pitch[bb4][0][2], 94)  # 88 + top_lead(6)

    def test_legato_chords_renders_without_zero_gap_between_chords(self):
        # Use exact gate=1.0 so continuity is strictly proven by overlap=0.05
        s = song_mod.Song("ContinuousRender", bpm=60, room=0.0)
        tr = s.track("strings", "osc_sine", gate=1.0)
        tr.legato_chords(["C4+E4+G4", "F4+A4+C5"], beats=1.0, overlap=0.05)
        audio = s.render(trim=False)
        sr = song_mod.SR
        boundary = audio[int(0.98 * sr):int(1.02 * sr)]
        rms = float(np.sqrt(np.mean(boundary ** 2)))
        self.assertGreater(rms, 0.05)

    def test_legato_chords_edge_cases_and_tie_false(self):
        s = song_mod.Song("EdgeTest", bpm=120)
        tr = s.track("strings", "osc_sine", gate=1.0)
        self.assertIs(tr.legato_chords([]), tr)
        self.assertIs(tr.string_run([]), tr)
        self.assertEqual(len(tr.events), 0)

        # Tuple of note names and numpy integer keys
        c4, e4, g4 = np.int64(60), np.int64(64), np.int64(67)
        tr.legato_chords([("C4", "E4", "G4"), (c4, e4, g4)], beats=2.0, tie_common=False, overlap=0.03)
        # Re-strikes every pitch instead of tying when tie_common=False -> 6 events
        self.assertEqual(len(tr.events), 6)
        self.assertAlmostEqual(tr._end(), 4.0, places=6)

        with self.assertRaises(ValueError):
            tr.legato_chords("C4+E4+G4")
        with self.assertRaises(ValueError):
            tr.legato_chords(["C4+E4+G4"], overlap=-0.1)
        with self.assertRaises(ValueError):
            tr.legato_chords([("C4+E4+G4", 0.0)])

    def test_legato_chords_pedal_and_midi_export(self):
        s = song_mod.Song("StringPedalMidi", bpm=72, room=0.0)
        tr = s.track("strings", "osc_sine", gate=1.0)
        tr.legato_chords(["C4+E4+G4", "G3+B3+D4", "A3+C4+E4"], beats=2.0, pedal=True, overlap=0.04)
        self.assertEqual(len(tr.pedals), 3)
        # Each pedal span is strictly disjoint and starts after prior chord overlap release
        for (s0, e0), (s1, e1) in zip(tr.pedals, tr.pedals[1:]):
            self.assertLess(e0, s1)
            self.assertLess(s0, e0)
        # Disjoint pedal must not stretch non-common leaving notes of chord 0 across chord 1
        c0_release = 2.0 + 0.04
        self.assertAlmostEqual(tr._effective_beats(0.0, c0_release), c0_release, places=6)

        with tempfile.TemporaryDirectory() as tmp:
            mid_path = os.path.join(tmp, "strings.mid")
            s.export_midi(mid_path)
            mid = mido.MidiFile(mid_path)
            ccs = [m.value for track in mid.tracks for m in track if m.type == "control_change" and m.control == 64]
            self.assertEqual(ccs, [127, 0, 127, 0, 127, 0])

    def test_string_run_crescendo_overlap_and_tail_hold(self):
        s = song_mod.Song("RunTest", bpm=120)
        tr = s.track("violins", "osc_sine", gate=1.0)
        tr.string_run(
            "C5 D5 E5 F5 G5 A5 B5 C6",
            step=0.125,
            at=3.0,
            vel_start=60,
            vel_end=108,
            overlap=0.02,
            tail_hold=1.0,
        )
        self.assertEqual(len(tr.events), 8)
        self.assertAlmostEqual(tr.events[0][0], 3.0, places=6)
        self.assertAlmostEqual(tr.events[0][1], 0.145, places=6)
        self.assertEqual(tr.events[0][3], 60)
        self.assertAlmostEqual(tr.events[-1][0], 3.875, places=6)
        self.assertAlmostEqual(tr.events[-1][1], 1.0, places=6)
        self.assertEqual(tr.events[-1][3], 108)
        self.assertAlmostEqual(tr._end(), 4.875, places=6)

        # Descending numpy-int run + invalid parameter guards
        tr.string_run([np.int64(72), np.int64(71), np.int64(69)], step=0.25, vel_start=100, vel_end=70)
        self.assertEqual(tr.events[-1][3], 70)
        with self.assertRaises(ValueError):
            tr.string_run("C5 D5", step=0.0)
        with self.assertRaises(ValueError):
            tr.string_run("C5 D5", overlap=-0.01)
        with self.assertRaises(ValueError):
            tr.string_run("C5 D5", tail_hold=0.0)


if __name__ == "__main__":
    unittest.main()
