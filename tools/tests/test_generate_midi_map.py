"""Tests for Bar-by-Bar MIDI score map and Master Project Index generation."""
from __future__ import annotations

import os
import re
import sys
import tempfile
import unittest

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS_DIR = os.path.join(REPO_ROOT, "tools")
if TOOLS_DIR not in sys.path:
    sys.path.insert(0, TOOLS_DIR)

import generate_midi_map  # noqa: E402


class TestGenerateMidiMap(unittest.TestCase):
    def test_bar_by_bar_layout_and_exact_jump_table(self):
        import mido

        with tempfile.TemporaryDirectory() as tmp:
            midi_dir = os.path.join(tmp, "midi")
            proj_dir = os.path.join(midi_dir, "My Ballad Test")
            os.makedirs(proj_dir, exist_ok=True)

            readme_lines = ["Line 1: Pop ballad", "Line 2: Piano intro -> Chorus", "Line 3: Modulate +1"]
            with open(os.path.join(proj_dir, "readme.md"), "w", encoding="utf-8") as fh:
                fh.write("\n".join(readme_lines) + "\n")

            # Piano track across bar 1 and bar 2 with CC64 pedal
            mid_p = mido.MidiFile(ticks_per_beat=480)
            tr_p = mido.MidiTrack()
            mid_p.tracks.append(tr_p)
            tr_p.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(70), time=0))
            tr_p.append(mido.MetaMessage("track_name", name="piano-Steinway D", time=0))
            tr_p.append(mido.Message("control_change", channel=0, control=64, value=127, time=0))
            tr_p.append(mido.Message("note_on", channel=0, note=60, velocity=72, time=0))
            tr_p.append(mido.Message("note_off", channel=0, note=60, velocity=0, time=480))
            tr_p.append(mido.Message("control_change", channel=0, control=64, value=0, time=0))
            tr_p.append(mido.Message("note_on", channel=0, note=64, velocity=85, time=1440))
            tr_p.append(mido.Message("note_off", channel=0, note=64, velocity=0, time=480))
            mid_p.save(os.path.join(proj_dir, "piano-Steinway D.mid"))

            # Bass track only active in bar 2 with pitchwheel bend
            mid_b = mido.MidiFile(ticks_per_beat=480)
            tr_b = mido.MidiTrack()
            mid_b.tracks.append(tr_b)
            tr_b.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(70), time=0))
            tr_b.append(mido.MetaMessage("track_name", name="bass-MM JZ.F_0_33", time=0))
            tr_b.append(mido.Message("note_on", channel=0, note=40, velocity=90, time=1920))
            tr_b.append(mido.Message("pitchwheel", channel=0, pitch=4096, time=240))
            tr_b.append(mido.Message("pitchwheel", channel=0, pitch=0, time=240))
            tr_b.append(mido.Message("note_off", channel=0, note=40, velocity=0, time=0))
            mid_b.save(os.path.join(proj_dir, "bass-MM JZ.F_0_33.mid"))

            out_index = os.path.join(tmp, "midi_map.md")
            maps_dir = os.path.join(tmp, "midi_maps")
            index_md, written = generate_midi_map.generate_all(midi_dir, out_index, maps_dir)

            self.assertEqual(len(written), 1)
            self.assertIn("My Ballad Test", index_md)
            self.assertIn("Line 3: Modulate +1", index_md)
            self.assertIn("2 bars", index_md)

            score_path = written[0][0]
            with open(score_path, "r", encoding="utf-8") as fh:
                score_lines = fh.read().splitlines()

            # Verify Bar-by-Bar stacking: Bar 1 has only Piano, Bar 2 has Piano + Bass
            bar1_idx = next(i for i, ln in enumerate(score_lines) if ln.startswith("### Bar 1/2"))
            bar2_idx = next(i for i, ln in enumerate(score_lines) if ln.startswith("### Bar 2/2"))
            bar1_block = "\n".join(score_lines[bar1_idx:bar2_idx])
            bar2_block = "\n".join(score_lines[bar2_idx:])

            self.assertIn("piano-Steinway D", bar1_block)
            self.assertNotIn("bass-MM JZ.F_0_33", bar1_block)
            self.assertIn("piano-Steinway D", bar2_block)
            self.assertIn("bass-MM JZ.F_0_33", bar2_block)

            # Verify Bar-to-Line Jump Table points to the exact Bar heading line
            jump_rows = [
                ln for ln in score_lines
                if (ln.startswith("| Bars ") or ln.startswith("| Bar ")) and "`L" in ln
            ]
            self.assertEqual(len(jump_rows), 1)
            m = re.search(r"`L(\d+)-L(\d+)`", jump_rows[0])
            self.assertIsNotNone(m)
            start_line, end_line = int(m.group(1)), int(m.group(2))
            self.assertEqual(score_lines[start_line - 1], score_lines[bar1_idx])
            self.assertGreaterEqual(end_line, bar2_idx + 1)

    def test_category_classification_handles_compound_names(self):
        self.assertEqual(
            generate_midi_map.classify_instrument_category(
                "guitar_acoustic-Steel String Guitar.mid",
                {"name": "guitar_acoustic-Steel String Guitar", "program_name": "piano", "is_drum_hint": False},
            ),
            "Guitar / Plucked",
        )
        self.assertEqual(
            generate_midi_map.classify_instrument_category(
                "song.mid",
                {"name": "Track_15", "program_name": "acousticbass", "is_drum_hint": False},
            ),
            "Bass",
        )
        self.assertEqual(
            generate_midi_map.classify_instrument_category(
                "fill_1.mid",
                {"name": "BassMidiVsti", "program_name": "piano", "is_drum_hint": False},
            ),
            "Drums / Percussion",
        )


if __name__ == "__main__":
    unittest.main()
