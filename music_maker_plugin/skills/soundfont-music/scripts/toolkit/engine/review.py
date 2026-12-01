"""Score diagnostics for soundfont-music Songs (low intervals, vertical rubs, parallels, harmony, static loops, GTR-CTRL metrics)."""
from collections import defaultdict
import itertools
import math

from . import harmony as harm, instruments, synth
from .voicing import LOW_INTERVAL_LIMITS


def _is_drum(track):
    _, bank, _ = instruments.resolve(track.instrument)
    return bank >= 127 or "drum" in track.name.lower()


def _is_unpitched(track):
    if _is_drum(track):
        return True
    if isinstance(track.instrument, str) and track.instrument in synth.SYNTHS:
        return bool(getattr(synth.SYNTHS[track.instrument], "is_unpitched", False))
    return False


def _where(beat, bpb=4.0):
    bar = int(beat // bpb) + 1
    b = (beat % bpb) + 1.0
    return f"bar {bar} beat {b:g}"


def _active_events(song):
    pitched = []
    for tr in song.tracks:
        if _is_unpitched(tr):
            continue
        for start, dur, key, vel, _ in tr.events:
            pitched.append((tr.name, float(start), float(start + dur), int(key), int(vel)))
    return pitched


def symbolic_metrics(song, prompted_tracks=None, bpb=4.0, steps_per_bar=16):
    """Compute GTR-CTRL symbolic metrics: PCE, GC, PIP, and UIP."""
    pc_weights = [0.0] * 12
    for tr in song.tracks:
        if _is_unpitched(tr):
            continue
        for _start, dur, key, _vel, _bend in tr.events:
            pc_weights[int(key) % 12] += max(0.01, float(dur))
    total_w = sum(pc_weights)
    if total_w > 0:
        pce = -sum((w / total_w) * math.log2(w / total_w) for w in pc_weights if w > 0)
    else:
        pce = 0.0

    max_len = max((tr.length() for tr in song.tracks), default=0.0)
    total_bars = max(1, int(math.ceil(max_len / bpb))) if max_len > 0 else 1

    bar_sims = []
    for tr in song.tracks:
        if not tr.events or total_bars < 2:
            continue
        grids = [[0] * steps_per_bar for _ in range(total_bars)]
        for start, _dur, _key, _vel, _bend in tr.events:
            bar_idx = min(total_bars - 1, max(0, int(start // bpb)))
            step_idx = min(steps_per_bar - 1, max(0, int(round(((start % bpb) / bpb) * steps_per_bar))))
            grids[bar_idx][step_idx] = 1
        for b in range(total_bars - 1):
            if not any(grids[b]) and not any(grids[b + 1]):
                continue
            diffs = sum(1 for x, y in zip(grids[b], grids[b + 1]) if x != y)
            bar_sims.append(1.0 - (diffs / float(steps_per_bar)))
    gc = sum(bar_sims) / len(bar_sims) if bar_sims else 1.0

    prompted_set = set(prompted_tracks) if prompted_tracks is not None else {tr.name for tr in song.tracks}
    prompted_active = 0
    unprompted_active = 0
    total_active = 0
    total_measures = len(song.tracks) * total_bars
    for tr in song.tracks:
        active_bars = {min(total_bars - 1, max(0, int(ev[0] // bpb))) for ev in tr.events}
        act_count = len(active_bars)
        total_active += act_count
        if tr.name in prompted_set:
            prompted_active += act_count
        else:
            unprompted_active += act_count

    pip = (prompted_active / float(total_measures)) if total_measures > 0 else 0.0
    uip = (unprompted_active / float(total_active)) if total_active > 0 else 0.0
    return {
        "pitch_class_entropy": round(pce, 4),
        "pce_norm": round(pce / math.log2(12), 4),
        "groove_consistency": round(gc, 4),
        "pip": round(pip, 4),
        "uip": round(uip, 4),
    }


def _bend_peak_semis(bend):
    """Return peak signed semitone offset for a bend spec, or 0.0 if absent."""
    if not bend:
        return 0.0
    if bend[0] in ("norm", "points"):
        pts = bend[2]
        if not pts:
            return 0.0
        # For scoop/pre-bend ending at 0, peak is the extreme offset; for bends, max abs offset
        return float(max((s for _, s in pts), key=lambda x: abs(x)))
    return float(bend[0])


def _instrument_family(track):
    """Map track instrument/name to broad orchestral family for register-clumping checks."""
    _, bank, prog = instruments.resolve(track.instrument)
    if bank >= 127:
        return "drums"
    n = f"{track.name} {track.instrument}".lower()
    if any(k in n for k in ("horn", "trumpet", "trombone", "tuba", "brass")) or 56 <= prog <= 63:
        return "brass"
    if any(k in n for k in ("flute", "oboe", "clarinet", "bassoon", "sax", "piccolo", "wind")) or 64 <= prog <= 79:
        return "woodwinds"
    if any(k in n for k in ("violin", "viola", "cello", "contrabass", "string")) or (40 <= prog <= 45) or (48 <= prog <= 51):
        return "strings"
    return "other"


def review_song(song, harmony=None, allow_parallels=True, bpb=4.0, prompted_tracks=None, scale=None, drop_beats=None):
    """Audit a Song's written notes and return structured musical review findings."""
    pitched = _active_events(song)
    families = {tr.name: _instrument_family(tr) for tr in song.tracks}
    rubs, low_mud, outside, register_clumps = [], [], [], []
    by_onset = defaultdict(list)
    for item in pitched:
        by_onset[round(item[1], 3)].append(item)

    # Check simultaneous / overlapping intervals across pitched tracks
    for i in range(len(pitched)):
        t1, s1, e1, k1, _ = pitched[i]
        for j in range(i + 1, len(pitched)):
            t2, s2, e2, k2, _ = pitched[j]
            if s2 >= e1 - 1e-6:
                continue
            overlap = min(e1, e2) - max(s1, s2)
            if overlap <= 1e-4:
                continue
            lo, hi = (k1, k2) if k1 <= k2 else (k2, k1)
            span = hi - lo
            if 1 <= span <= 16 and lo < LOW_INTERVAL_LIMITS.get(span, 0):
                low_mud.append({"at": _where(max(s1, s2), bpb), "tracks": (t1, t2), "pitches": (lo, hi), "semitones": span})
            if t1 != t2 and span in (1, 13) and overlap >= 0.5:
                rubs.append({"at": _where(max(s1, s2), bpb), "tracks": (t1, t2), "pitches": (lo, hi), "semitones": span})
            fam1 = families.get(t1, "other")
            if t1 != t2 and fam1 in ("brass", "woodwinds", "strings") and fam1 == families.get(t2) and 1 <= span <= 2 and lo < 60 and overlap >= 0.5:
                register_clumps.append({"at": _where(max(s1, s2), bpb), "family": fam1, "tracks": (t1, t2), "pitches": (lo, hi)})

    # Optional chord-timeline check on strong beats
    if harmony:
        sorted_h = sorted(harmony, key=lambda x: x[0])
        by_track = defaultdict(list)
        for tr_name, s, e, k, _ in pitched:
            by_track[tr_name].append((s, k))
        for tr_name, notes in by_track.items():
            notes.sort()
            for idx, (s, k) in enumerate(notes):
                if abs((s % 1.0)) > 1e-4:
                    continue
                ch = harm.chord_at(sorted_h, s)
                if ch is None or (k % 12) in ch["pcs"]:
                    continue
                nxt = notes[idx + 1][1] if idx + 1 < len(notes) else None
                if nxt is None or abs(nxt - k) > 2:
                    outside.append({"at": _where(s, bpb), "track": tr_name, "pitch": k, "chord": ch["symbol"]})

    # Parallel 5ths / 8ves between independent single-line pitched tracks
    parallels = []
    if not allow_parallels:
        lines = defaultdict(list)
        for tr_name, s, _, k, _ in pitched:
            lines[tr_name].append((round(s, 3), k))
        single_tracks = [n for n, evs in lines.items() if len({s for s, _ in evs}) == len(evs)]
        for a_name, b_name in itertools.combinations(single_tracks, 2):
            ma, mb = dict(lines[a_name]), dict(lines[b_name])
            common = sorted(set(ma) & set(mb))
            for t0, t1 in zip(common, common[1:]):
                iv0 = (mb[t0] - ma[t0]) % 12
                iv1 = (mb[t1] - ma[t1]) % 12
                da, db = ma[t1] - ma[t0], mb[t1] - mb[t0]
                if iv0 == iv1 and iv0 in (0, 7) and da != 0 and (da > 0) == (db > 0):
                    parallels.append({"at": _where(t1, bpb), "tracks": (a_name, b_name), "interval": "8ve" if iv0 == 0 else "5th"})

    # Static loop detection (>=16 consecutive identical 1-bar or 2-bar blocks)
    static_loops = []
    for tr in song.tracks:
        if tr.length() < 16 * bpb:
            continue
        bars = defaultdict(list)
        for s, dur, k, vel, _ in tr.events:
            bar_idx = int(s // bpb)
            bars[bar_idx].append((round(s - bar_idx * bpb, 3), round(dur, 3), k))
        max_bar = int(tr.length() // bpb)
        run = 1
        for b in range(1, max_bar):
            if sorted(bars[b]) == sorted(bars[b - 1]) and bars[b]:
                run += 1
                if run == 16:
                    static_loops.append({"track": tr.name, "from_bar": b - 14, "bars": run})
            else:
                run = 1

    # Audit targeted pitch bends against scale / active chord
    out_of_scale_bends = []
    scale_pcs = harm.parse_scale(scale) if scale else None
    sorted_h_bends = sorted(harmony, key=lambda x: x[0]) if harmony else None
    if scale_pcs is not None or sorted_h_bends is not None:
        for tr in song.tracks:
            if _is_unpitched(tr):
                continue
            for s, _dur, k, _vel, bend in tr.events:
                peak = _bend_peak_semis(bend)
                if abs(peak) < 0.8:
                    continue
                target_key = int(k) + int(round(peak))
                allowed = set(scale_pcs) if scale_pcs else set()
                ch = harm.chord_at(sorted_h_bends, s) if sorted_h_bends else None
                if ch:
                    allowed |= ch["pcs"]
                if allowed and (target_key % 12) not in allowed:
                    out_of_scale_bends.append({
                        "at": _where(s, bpb),
                        "track": tr.name,
                        "from": harm.midi_to_name(k),
                        "to": harm.midi_to_name(target_key),
                        "semis": round(peak, 2),
                    })

    # Optional EDM drop contrast check: flag kick/sub active right up to drop_beat without relief
    unrelieved_buildup_lows = []
    if drop_beats:
        low_tracks = [
            tr for tr in song.tracks
            if _is_drum(tr) or any(w in (tr.name + " " + str(tr.instrument)).lower() for w in ("sub", "bass", "kick"))
        ]
        for db in drop_beats:
            d_beat = float(db)
            win_start = max(0.0, d_beat - 1.0)
            for tr in low_tracks:
                for st, dur, key, _vel, _bend in tr.events:
                    if _is_drum(tr) and key not in (35, 36):
                        continue
                    if st < d_beat - 1e-4 and (st + dur) > win_start + 1e-4:
                        unrelieved_buildup_lows.append({"at": _where(d_beat, bpb), "track": tr.name, "event_beat": round(st, 3)})
                        break

    lengths = {tr.name: round(tr.length(), 3) for tr in song.tracks}
    metrics = symbolic_metrics(song, prompted_tracks=prompted_tracks, bpb=bpb)
    return {
        "title": song.title,
        "track_lengths_beats": lengths,
        "metrics": metrics,
        "low_intervals": low_mud[:30],
        "vertical_rubs": rubs[:30],
        "register_clumps": register_clumps[:30],
        "outside_chord": outside[:30],
        "out_of_scale_bends": out_of_scale_bends[:30],
        "parallels": parallels[:30],
        "static_loops": static_loops,
        "unrelieved_buildup_lows": unrelieved_buildup_lows,
    }


def format_review(report):
    """Format a `review_song` dict into a concise human-readable report."""
    lines = [f"# Score Review: {report['title']}"]
    if "metrics" in report:
        m = report["metrics"]
        lines.append(
            f"- metrics: PCE={m['pitch_class_entropy']:.3f} (norm={m['pce_norm']:.3f}) | "
            f"GC={m['groove_consistency']:.3f} | PIP={m['pip']:.3f} | UIP={m['uip']:.3f}"
        )
    for key in ("low_intervals", "vertical_rubs", "register_clumps", "outside_chord", "out_of_scale_bends", "parallels", "static_loops", "unrelieved_buildup_lows"):
        items = report.get(key, [])
        lines.append(f"- {key}: {len(items)}")
        for it in items[:8]:
            lines.append(f"    {it}")
    return "\n".join(lines)
