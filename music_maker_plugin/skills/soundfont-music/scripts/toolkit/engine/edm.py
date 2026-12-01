"""EDM & section-transition arrangement helpers for soundfont-music Tracks."""
import math
from . import harmony as harm
from .song import Track, note_number


def _midi_in_octave(pc, target_octave):
    """Map pitch class (0..11) into a target MIDI octave (C4 = 60 -> octave 4)."""
    return 12 * (int(target_octave) + 1) + (int(pc) % 12)


def snare_roll(track, start_beat, bars=4, key="snare", vel_start=55, vel_end=124,
               pitch_rise_semi=7.0, pre_drop_cut_beats=1.0, bpb=4.0):
    """Add an accelerating build-up snare roll with velocity ramp and optional pitch rise."""
    total_beats = float(bars) * float(bpb)
    active_end = float(start_beat) + max(0.25, total_beats - max(0.0, float(pre_drop_cut_beats)))
    midi_key = track._to_midi_key(key, track.transpose)

    # Subdivide timeline into accelerating density zones
    cur = float(start_beat)
    span = active_end - cur
    hits = []
    while cur < active_end - 1e-6:
        progress = (cur - float(start_beat)) / max(1e-6, span)
        if bars <= 1:
            step = 0.25 if progress < 0.5 else 0.125
        elif progress < 0.35:
            step = 1.0
        elif progress < 0.65:
            step = 0.5
        elif progress < 0.85:
            step = 0.25
        else:
            step = 0.125
        dur = min(step * 0.9, active_end - cur)
        if dur >= 0.04:
            hits.append((cur, dur, progress))
        cur += step

    rise = float(pitch_rise_semi)
    if abs(rise) > 1e-3:
        track.bend_range = max(track.bend_range, abs(rise))

    for st, dur, prog in hits:
        vel = int(max(1, min(127, round(vel_start + (vel_end - vel_start) * (prog ** 1.15)))))
        bend = None
        if abs(rise) > 1e-3:
            # Smooth linear pitch ramp within each hit following overall build progress
            next_prog = min(1.0, prog + (dur / max(1e-6, span)))
            bend = ("norm", False, ((0.0, round(rise * prog, 3)), (1.0, round(rise * next_prog, 3))))
        track.events.append((st, dur, midi_key, vel, bend))
    track._cursor = float(start_beat) + total_beats
    return track


def build_riser(track, start_beat, bars=4, key="C4", vel=95, pre_drop_cut_beats=1.0, bpb=4.0):
    """Place a continuous riser note spanning the build-up up to the pre-drop cut."""
    total_beats = float(bars) * float(bpb)
    dur = max(0.25, total_beats - max(0.0, float(pre_drop_cut_beats)))
    midi_key = track._to_midi_key(key, track.transpose)
    track.events.append((float(start_beat), dur, midi_key, int(max(1, min(127, vel))), None))
    track._cursor = float(start_beat) + total_beats
    return track


def pre_drop_cut(tracks, drop_beat, cut_beats=1.0):
    """Create a tight breath/silence window `[drop_beat - cut_beats, drop_beat)` before a drop."""
    cut_val = max(0.0, float(cut_beats))
    if cut_val <= 1e-6:
        return tracks
    d_beat = float(drop_beat)
    cut_start = max(0.0, d_beat - cut_val)
    for tr in tracks:
        kept = []
        for st, dur, key, vel, bend in tr.events:
            end = st + dur
            if st >= cut_start - 1e-6 and st < d_beat - 1e-6:
                continue
            if st < cut_start < end:
                new_dur = max(0.02, cut_start - st)
                kept.append((st, new_dur, key, vel, bend))
            else:
                kept.append((st, dur, key, vel, bend))
        tr.events = kept
        new_pedals = []
        for ps, pe in tr.pedals:
            if pe <= cut_start + 1e-6 or ps >= d_beat - 1e-6:
                new_pedals.append((ps, pe))
            else:
                if ps < cut_start - 1e-6:
                    new_pedals.append((ps, cut_start))
                if pe > d_beat + 1e-6:
                    new_pedals.append((d_beat, pe))
        tr.pedals = new_pedals
        fade_in = max(0.0, cut_start - 0.02)
        tr.automate_gain([
            (0.0, 1.0),
            (fade_in, 1.0),
            (cut_start, 0.0),
            (max(cut_start, d_beat - 0.01), 0.0),
            (d_beat, 1.0),
        ])
    return tracks


def _parse_chord_pcs_and_root(spec):
    if isinstance(spec, str) and "+" not in spec:
        parsed = harm.parse(spec)
        if parsed and parsed["pcs"]:
            bass_pc = parsed.get("bass", parsed["root"])
            return bass_pc, parsed["root"], sorted(parsed["pcs"])
    keys = Track._parse_chord_keys(spec)
    root_pc = keys[0] % 12 if keys else 0
    pcs = sorted({k % 12 for k in keys})
    return root_pc, root_pc, pcs


def drop_stack(sub_track, mid_track, wide_track, chords, beats=4.0, at=None, vel=96,
               sub_octave=1, mid_octave=2, wide_octave=4):
    """Split drop chords cleanly into mono Sub-Bass, Mid-Bass, and Wide Upper Chords."""
    cur_sub = sub_track._end() if at is None else float(at)
    cur_mid = mid_track._end() if at is None else float(at)
    cur_wide = wide_track._end() if at is None else float(at)
    cur = max(cur_sub, cur_mid, cur_wide) if at is None else float(at)

    for item in chords:
        if isinstance(item, tuple) and len(item) >= 2:
            spec, c_beats = item[0], float(item[1])
            c_vel = int(item[2]) if len(item) >= 3 else int(vel)
        else:
            spec, c_beats, c_vel = item, float(beats), int(vel)
        bass_pc, root_pc, pcs = _parse_chord_pcs_and_root(spec)
        sub_key = _midi_in_octave(bass_pc, sub_octave) + int(sub_track.transpose)
        mid_key = _midi_in_octave(bass_pc, mid_octave) + int(mid_track.transpose)
        fifth_key = mid_key + 7

        # Wide chord voices placed >= wide_octave so they never mud the sub (< 200 Hz)
        base_wide = _midi_in_octave(root_pc, wide_octave)
        wide_keys = []
        for pc in pcs:
            k = _midi_in_octave(pc, wide_octave)
            while k < base_wide:
                k += 12
            wide_keys.append(k + int(wide_track.transpose))
        wide_keys = sorted(set(wide_keys))

        sub_track.events.append((cur, c_beats * 0.96, sub_key, min(127, c_vel + 8), None))
        mid_track.events.append((cur, c_beats * 0.94, mid_key, max(1, c_vel - 6), None))
        mid_track.events.append((cur, c_beats * 0.94, fifth_key, max(1, c_vel - 18), None))
        for wk in wide_keys:
            wide_track.events.append((cur, c_beats * 0.95, wk, c_vel, None))
        cur += c_beats

    sub_track._cursor = cur
    mid_track._cursor = cur
    wide_track._cursor = cur
    return cur
