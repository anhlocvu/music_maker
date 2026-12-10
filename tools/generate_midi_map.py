"""Generate `music_maker_plugin/midi_map.md` (Project Index) and `music_maker_plugin/midi_maps/*.md`
(Bar-by-Bar vertical score maps) from all MIDI projects in `music_maker_plugin/midi/`.

Reuses the parsing engine in `analyze_midi.py` / `engine/midi_io.py` so every note keeps its
exact start beat, duration, velocity, inline CC64 `ped`, and inline `bend=...[Target]` curve,
while organizing each project's musical data bar-by-bar across all active tracks.

Usage:
    python tools/generate_midi_map.py
    python tools/generate_midi_map.py --midi-dir path/to/midi --output path/to/midi_map.md --maps-dir path/to/midi_maps
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import math
import os
import re
import sys

sys.dont_write_bytecode = True

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN_DIR = os.path.join(REPO_ROOT, "music_maker_plugin")
TOOLKIT_DIR = os.path.join(PLUGIN_DIR, "skills", "soundfont-music", "scripts", "toolkit")
DEFAULT_MIDI_DIR = os.path.join(PLUGIN_DIR, "midi")
DEFAULT_OUTPUT_PATH = os.path.join(PLUGIN_DIR, "midi_map.md")
DEFAULT_MAPS_DIR = os.path.join(PLUGIN_DIR, "midi_maps")

if TOOLKIT_DIR not in sys.path:
    sys.path.insert(0, TOOLKIT_DIR)

import analyze_midi  # noqa: E402

# Priority order for classification (specific instrument nouns before generic modifiers like 'acoustic'/'synth'/'string').
CATEGORY_RULES = (
    ("Drums / Percussion", ("drum", "kit", "perc", "kick", "snare", "hat", "cymbal", "tom", "fill", "beat", "timpani", "tivani", "bogo")),
    ("Bass", ("bass", "sub", "808", "reese")),
    ("Guitar / Plucked", ("guitar", "gtr", "nylon", "harp", "pluck", "strum", "ukulele")),
    ("Strings / Pad", ("string", "violin", "viola", "cello", "contrabass", "pad", "choir", "orch", "ensemble")),
    ("Synth / Lead", ("synth", "lead", "arp", "brass", "horn", "sax", "flute", "woodwind", "melody", "vocal", "vox")),
    ("Piano / Keys", ("piano", "ep", "rhodes", "wurli", "key", "organ", "clav", "harpsi", "celesta", "bell")),
)
# Vertical full-score display order inside each Bar block.
CATEGORY_ORDER = {
    "Piano / Keys": 0,
    "Strings / Pad": 1,
    "Guitar / Plucked": 2,
    "Synth / Lead": 3,
    "Bass": 4,
    "Drums / Percussion": 5,
    "Other": 6,
}

# Keep each jump-table chunk well under read_file's 46,080-byte / 800-line ceiling.
CHUNK_MAX_BYTES = 24_000
CHUNK_MAX_BARS = 16
CHUNK_MAX_LINES = 140


def classify_instrument_category(file_name: str, track: dict) -> str:
    """Classify a track into a broad arrangement category for score ordering and lookup."""
    if track.get("is_drum_hint"):
        return "Drums / Percussion"

    explicit_name = f"{file_name} {track.get('name', '')}".lower()
    for category, tokens in CATEGORY_RULES:
        if any(tok in explicit_name for tok in tokens):
            return category

    program_name = str(track.get("program_name", "")).lower()
    for category, tokens in CATEGORY_RULES:
        if any(tok in program_name for tok in tokens):
            return category
    return "Other"


def _slugify(name: str) -> str:
    """Convert a project folder/file name into a clean lowercase filename slug."""
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", name.strip().lower()).strip("_")
    return slug or "midi_project"


def _assign_project_slugs(report: list[dict]) -> dict[str, str]:
    """Assign unique `.md` filenames under `midi_maps/` for every project in `report`."""
    used: Counter[str] = Counter()
    slugs: dict[str, str] = {}
    for group in report:
        base = _slugify(group["project"])
        used[base] += 1
        slug = base if used[base] == 1 else f"{base}_{used[base]}"
        slugs[group["project"]] = f"{slug}.md"
    return slugs


def _build_track_entries(group: dict) -> list[dict]:
    """Flatten all tracks across all MIDI files in a project with unique, readable labels."""
    files = group.get("files", [])
    multi_file = len(files) > 1
    raw_entries: list[dict] = []

    for f in files:
        file_stem = os.path.splitext(f["file_name"])[0]
        for tr in f.get("tracks", []):
            cat = classify_instrument_category(f["file_name"], tr)
            tr_name = str(tr.get("name", "")).strip() or "Track"
            if multi_file and tr_name.lower() != file_stem.lower():
                base_label = f"{file_stem} / {tr_name}"
            else:
                base_label = tr_name
            raw_entries.append({
                "file": f,
                "track": tr,
                "category": cat,
                "base_label": base_label,
            })

    label_counts = Counter(item["base_label"] for item in raw_entries)
    with_prog_counts = Counter(
        f"{item['base_label']} ({item['track']['program_name']})" for item in raw_entries
    )
    seen_final: Counter[str] = Counter()

    for item in raw_entries:
        base = item["base_label"]
        prog = item["track"]["program_name"]
        if label_counts[base] > 1:
            candidate = f"{base} ({prog})"
            if with_prog_counts[candidate] > 1:
                seen_final[candidate] += 1
                candidate = f"{candidate} #{seen_final[candidate]}"
        else:
            candidate = base
        item["label"] = candidate

    raw_entries.sort(key=lambda item: (CATEGORY_ORDER.get(item["category"], 99), item["label"].lower()))
    return raw_entries


def _project_bar_count(group: dict) -> int:
    """Compute total integer bar count across all files/tracks in a project."""
    max_bar = 0
    for f in group.get("files", []):
        max_bar = max(max_bar, int(math.ceil(float(f.get("total_bars") or 0))))
        for tr in f.get("tracks", []):
            for n in tr.get("notes", []):
                max_bar = max(max_bar, int(n["bar"]))
    return max_bar


def _project_bpm_time(group: dict) -> tuple[str, str]:
    """Return formatted BPM and Time Signature strings for a project."""
    files = group.get("files", [])
    if not files:
        return "N/A", "N/A"
    bpms = sorted({str(f.get("bpm", "?")) for f in files})
    times = sorted({str(f.get("time_signature", "?")) for f in files})
    return "/".join(bpms), "/".join(times)


def _format_track_stats(entry: dict) -> tuple[str, str, str, str]:
    """Return (vel_text, expression_text, fills_text, range_or_pieces) for summary tables."""
    tr = entry["track"]
    v_lo, v_hi = tr["velocity_range"]
    vel_text = (
        f"{v_lo}..{v_hi} (avg {tr['velocity_avg']}, std {tr.get('velocity_std', 0)}, "
        f"ghost={round(tr.get('ghost_note_ratio', 0) * 100, 1)}%, "
        f"micro={tr.get('micro_timing_avg_abs_offset_beats', 0)}b)"
    )

    expr_parts: list[str] = []
    if tr.get("pedal_count"):
        expr_parts.append(f"pedal={tr['pedal_count']} (avg {tr['pedal_avg_beats']}b)")
    if tr.get("bent_note_count"):
        expr_parts.append(f"bent={tr['bent_note_count']} (±{tr.get('bend_range_semitones', 2.0)}st)")
    elif tr.get("pitchwheel_count"):
        expr_parts.append(f"bend_ev={tr['pitchwheel_count']}")
    if tr.get("is_drum_hint"):
        pieces = ", ".join(f"{name}({cnt})" for name, cnt in tr.get("drum_pieces", [])[:6])
        if pieces:
            expr_parts.append(f"kit: {pieces}")
    else:
        if tr.get("rolled_chords") or tr.get("block_chords"):
            expr_parts.append(f"rolled={tr.get('rolled_chords', 0)}, block={tr.get('block_chords', 0)}")
        if tr.get("estimated_key"):
            expr_parts.append(f"key≈{tr['estimated_key']}")
        pr = tr.get("pitch_range")
        if pr:
            expr_parts.append(f"{pr[0]}..{pr[1]}")

    fills_text = str(tr.get("high_activity_bars") or [])
    return vel_text, "; ".join(expr_parts) or "-", fills_text, f"{tr['note_count']}"


def _readme_block_lines(group: dict) -> list[str]:
    """Render a project's readme.md inside a safe markdown fence."""
    if not group.get("is_folder"):
        return []
    readme_label = group.get("readme_path") or "readme.md"
    readme_body = group.get("readme")
    lines = [f"### Project README (`{readme_label}`)"]
    if readme_body is None:
        lines.append("_No readme.md found in this project folder._")
    elif not readme_body:
        lines.append("_(Empty readme.md)_")
    else:
        fence = analyze_midi._markdown_fence(readme_body)
        lines.append(f"{fence}markdown")
        lines.extend(readme_body.splitlines())
        lines.append(fence)
    lines.append("")
    return lines


def build_index_markdown(
    display_midi_dir: str,
    display_maps_dir: str,
    report: list[dict],
    slugs: dict[str, str],
) -> str:
    """Build concise Master Project Index (`music_maker_plugin/midi_map.md`)."""
    lines = [
        f"# MIDI Map — Master Project Index (`{display_midi_dir}`)",
        "",
        f"> Master index generated by `tools/generate_midi_map.py`. Full bar-by-bar ensemble scores "
        f"(all active tracks grouped inside every bar with velocity, micro-timing, CC64 `ped`, and `bend=...`) "
        f"live in `{display_maps_dir}/<project>.md`. Read this full index first, then use `read_file` on the "
        f"target project file(s) using their `Bar-to-Line Jump Table`.",
        "",
    ]

    if not report:
        lines.append("_Chưa có project MIDI hoặc file `.mid` / `.midi` nào trong thư mục MIDI._")
        lines.append("")
        return "\n".join(lines)

    lines.extend([
        "## 1. Project Index",
        "",
        "| # | Project | Bars (Khuôn) | BPM / Time | Tracks | Score Map (`midi_maps/`) |",
        "|---|---|---|---|---|---|",
    ])

    project_entries: dict[str, list[dict]] = {}
    project_bars: dict[str, int] = {}
    for idx, group in enumerate(report, start=1):
        proj = group["project"]
        entries = _build_track_entries(group)
        project_entries[proj] = entries
        total_bars = _project_bar_count(group)
        project_bars[proj] = total_bars
        bpm_s, time_s = _project_bpm_time(group)
        map_rel = f"{display_maps_dir}/{slugs[proj]}"
        track_names = ", ".join(f"`{e['label']}`" for e in entries[:8])
        if len(entries) > 8:
            track_names += f" (+{len(entries) - 8} more)"
        lines.append(
            f"| {idx} | `{proj}` | {total_bars} bars | {bpm_s} BPM ({time_s}) | "
            f"{len(entries)}: {track_names or 'None'} | `{map_rel}` |"
        )

    lines.extend(["", "---", "", "## 2. Project READMEs & Track Profiles", ""])

    for idx, group in enumerate(report, start=1):
        proj = group["project"]
        entries = project_entries[proj]
        total_bars = project_bars[proj]
        bpm_s, time_s = _project_bpm_time(group)
        map_rel = f"{display_maps_dir}/{slugs[proj]}"

        lines.append(
            f"## {idx}. `{proj}` — **{total_bars} bars** | **{bpm_s} BPM ({time_s})** | Map: `{map_rel}`"
        )
        lines.append("")
        lines.extend(_readme_block_lines(group))

        if not entries:
            lines.append("_No active tracks found._")
            lines.append("")
            continue

        lines.extend([
            "| Category | Track | Notes | Velocity & Micro-Timing | Expression / Range | Fill / Peak Bars |",
            "|---|---|---|---|---|---|",
        ])
        for entry in entries:
            vel_text, expr_text, fills_text, note_cnt = _format_track_stats(entry)
            lines.append(
                f"| {entry['category']} | `{entry['label']}` (`{entry['track']['program_name']}`) | "
                f"{note_cnt} | {vel_text} | {expr_text} | {fills_text} |"
            )
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def _render_bar_blocks(group: dict, entries: list[dict], total_bars: int) -> list[dict]:
    """Group all tracks' notes by bar number and render per-bar markdown blocks."""
    # Determine dominant beats_per_bar for beat range headers.
    bpb_counts = Counter(float(f.get("beats_per_bar") or 4.0) for f in group.get("files", []))
    dominant_bpb = bpb_counts.most_common(1)[0][0] if bpb_counts else 4.0

    # bar_num -> list of (entry_index, entry, list_of_note_dicts)
    bars_map: dict[int, list[tuple[int, dict, list[dict]]]] = defaultdict(list)
    for entry_idx, entry in enumerate(entries):
        by_bar: dict[int, list[dict]] = defaultdict(list)
        for n in entry["track"].get("notes", []):
            by_bar[int(n["bar"])].append(n)
        for bar_num, nlist in by_bar.items():
            bars_map[bar_num].append((entry_idx, entry, nlist))

    if not bars_map:
        return []

    active_bar_nums = sorted(bars_map)
    blocks: list[dict] = []
    prev_bar = 0

    for bar_num in active_bar_nums:
        block_lines: list[str] = []
        if bar_num > prev_bar + 1:
            gap_start = prev_bar + 1
            gap_end = bar_num - 1
            gap_label = f"Bar {gap_start}" if gap_start == gap_end else f"Bars {gap_start}..{gap_end}"
            block_lines.append(f"_(Silence / Rest: {gap_label})_")
            block_lines.append("")

        items = sorted(bars_map[bar_num], key=lambda item: item[0])
        active_labels = [entry["label"] for _, entry, _ in items]
        bar_start = round((bar_num - 1) * dominant_bpb, 3)
        bar_end = round(bar_num * dominant_bpb, 3)

        block_lines.append(
            f"### Bar {bar_num}/{total_bars} (beats {bar_start}..{bar_end}) — Active ({len(items)}): "
            + ", ".join(active_labels)
        )
        for _, entry, nlist in items:
            tokens = " | ".join(analyze_midi._format_note_token(n) for n in nlist)
            block_lines.append(
                f"- **{entry['label']}** [{entry['category']} / `{entry['track']['program_name']}`]: {tokens}"
            )
        block_lines.append("")

        text_bytes = len(("\n".join(block_lines) + "\n").encode("utf-8"))
        blocks.append({
            "bar": bar_num,
            "bar_start": bar_start,
            "bar_end": bar_end,
            "active_labels": active_labels,
            "lines": block_lines,
            "bytes": text_bytes,
        })
        prev_bar = bar_num

    if prev_bar < total_bars:
        tail_start = prev_bar + 1
        tail_label = f"Bar {tail_start}" if tail_start == total_bars else f"Bars {tail_start}..{total_bars}"
        blocks[-1]["lines"].extend([f"_(Silence / Rest: {tail_label})_", ""])
        blocks[-1]["bytes"] = len(("\n".join(blocks[-1]["lines"]) + "\n").encode("utf-8"))

    return blocks


def _chunk_bar_blocks(bar_blocks: list[dict]) -> list[dict]:
    """Partition bar blocks into read_file-safe chunks (~<=24KB, <=16 bars, <=140 lines)."""
    if not bar_blocks:
        return []

    chunks: list[list[dict]] = []
    cur: list[dict] = []
    cur_bytes = 0
    cur_lines = 0

    for blk in bar_blocks:
        blk_bytes = blk["bytes"]
        blk_lines = len(blk["lines"])
        would_exceed = (
            cur
            and (
                cur_bytes + blk_bytes > CHUNK_MAX_BYTES
                or cur_lines + blk_lines > CHUNK_MAX_LINES
                or len(cur) >= CHUNK_MAX_BARS
            )
        )
        if would_exceed:
            chunks.append(cur)
            cur = [blk]
            cur_bytes = blk_bytes
            cur_lines = blk_lines
        else:
            cur.append(blk)
            cur_bytes += blk_bytes
            cur_lines += blk_lines

    if cur:
        chunks.append(cur)

    result: list[dict] = []
    for ch in chunks:
        active_union: list[str] = []
        seen = set()
        for blk in ch:
            for lbl in blk["active_labels"]:
                if lbl not in seen:
                    seen.add(lbl)
                    active_union.append(lbl)
        flat_lines: list[str] = []
        for blk in ch:
            flat_lines.extend(blk["lines"])
        result.append({
            "bar_start": ch[0]["bar"],
            "bar_end": ch[-1]["bar"],
            "beat_start": ch[0]["bar_start"],
            "beat_end": ch[-1]["bar_end"],
            "active_tracks": active_union,
            "lines": flat_lines,
            "bytes": sum(b["bytes"] for b in ch),
        })
    return result


def _build_project_header_lines(
    group: dict,
    entries: list[dict],
    total_bars: int,
    chunks: list[dict],
    chunk_ranges: list[tuple[int, int]],
) -> list[str]:
    """Render project header, README, track table, and Bar-to-Line Jump Table."""
    proj = group["project"]
    bpm_s, time_s = _project_bpm_time(group)
    lines = [
        f"# MIDI Score Map: `{proj}`",
        "",
        f"> **Total Bars (Khuôn)**: {total_bars} | **BPM**: {bpm_s} | **Time**: {time_s} | "
        f"**Tracks**: {len(entries)} | **Layout**: Bar-by-Bar Vertical Score (only active tracks shown per bar; "
        f"read via `read_file` using the `Lines` column below).",
        "",
    ]
    lines.extend(_readme_block_lines(group))

    lines.extend([
        "## Track Roster",
        "",
        "| Category | Track | Notes | Velocity & Micro-Timing | Expression / Range | Fill / Peak Bars |",
        "|---|---|---|---|---|---|",
    ])
    for entry in entries:
        vel_text, expr_text, fills_text, note_cnt = _format_track_stats(entry)
        lines.append(
            f"| {entry['category']} | `{entry['label']}` (`{entry['track']['program_name']}`) | "
            f"{note_cnt} | {vel_text} | {expr_text} | {fills_text} |"
        )

    lines.extend([
        "",
        "## Bar-to-Line Jump Table (`read_file` Safe Chunks)",
        "",
        "| Bars | Beats | Active Tracks | Size | Lines (`read_file`) |",
        "|---|---|---|---|---|",
    ])
    for ch, (s_line, e_line) in zip(chunks, chunk_ranges):
        bar_lbl = (
            f"Bar {ch['bar_start']}"
            if ch["bar_start"] == ch["bar_end"]
            else f"Bars {ch['bar_start']}–{ch['bar_end']}"
        )
        tracks_preview = ", ".join(f"`{t}`" for t in ch["active_tracks"][:6])
        if len(ch["active_tracks"]) > 6:
            tracks_preview += f" (+{len(ch['active_tracks']) - 6} more)"
        kb = round(ch["bytes"] / 1024.0, 1)
        lines.append(
            f"| {bar_lbl} | {ch['beat_start']}..{ch['beat_end']} | {tracks_preview or '-'} | "
            f"~{kb} KB | `L{s_line}-L{e_line}` |"
        )

    lines.extend(["", "---", "", "## Score (Bar-by-Bar)", ""])
    return lines


def build_project_score_markdown(group: dict) -> str:
    """Build a complete Bar-by-Bar vertical score markdown file for one MIDI project."""
    entries = _build_track_entries(group)
    total_bars = _project_bar_count(group)
    bar_blocks = _render_bar_blocks(group, entries, total_bars)
    chunks = _chunk_bar_blocks(bar_blocks)

    if not chunks:
        header = _build_project_header_lines(group, entries, total_bars, [], [])
        header.append("_(No note events found in this project.)_")
        return "\n".join(header).rstrip() + "\n"

    placeholder = [(1, 1) for _ in chunks]
    pass1_header = _build_project_header_lines(group, entries, total_bars, chunks, placeholder)

    cursor = len(pass1_header) + 1  # 1-based line where chunk 0 starts
    chunk_ranges: list[tuple[int, int]] = []
    for ch in chunks:
        s_line = cursor
        e_line = cursor + len(ch["lines"]) - 1
        chunk_ranges.append((s_line, e_line))
        cursor = e_line + 1

    final_header = _build_project_header_lines(group, entries, total_bars, chunks, chunk_ranges)
    if len(final_header) != len(pass1_header):
        raise RuntimeError(f"Header line count mismatch while computing chunk ranges for {group['project']}.")

    all_lines = list(final_header)
    for ch in chunks:
        all_lines.extend(ch["lines"])

    return "\n".join(all_lines).rstrip() + "\n"


def _rel_display(path: str) -> str:
    try:
        return os.path.relpath(path, REPO_ROOT).replace("\\", "/")
    except ValueError:
        return path.replace("\\", "/")


def generate_all(
    midi_dir: str,
    output_path: str,
    maps_dir: str,
) -> tuple[str, list[tuple[str, int, int]]]:
    """Analyze `midi_dir` and write both `midi_map.md` and `midi_maps/*.md`."""
    report = analyze_midi.analyze_directory(midi_dir)
    slugs = _assign_project_slugs(report)

    display_midi = _rel_display(midi_dir)
    display_maps = _rel_display(maps_dir)

    index_content = build_index_markdown(display_midi, display_maps, report, slugs)
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(index_content)

    os.makedirs(maps_dir, exist_ok=True)
    expected_files = {slugs[g["project"]] for g in report}
    for fname in os.listdir(maps_dir):
        if fname.endswith(".md") and fname not in expected_files:
            os.remove(os.path.join(maps_dir, fname))

    written_projects: list[tuple[str, int, int]] = []
    for group in report:
        out_file = os.path.join(maps_dir, slugs[group["project"]])
        proj_content = build_project_score_markdown(group)
        with open(out_file, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(proj_content)
        written_projects.append((
            out_file,
            proj_content.count("\n"),
            len(proj_content.encode("utf-8")),
        ))

    return index_content, written_projects


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate music_maker_plugin/midi_map.md (Index) and midi_maps/*.md (Bar-by-Bar)."
    )
    parser.add_argument("--midi-dir", default=DEFAULT_MIDI_DIR, help="Path to MIDI library root folder.")
    parser.add_argument("--output", default=DEFAULT_OUTPUT_PATH, help="Output Master Index Markdown path.")
    parser.add_argument("--maps-dir", default=DEFAULT_MAPS_DIR, help="Output folder for per-project score maps.")
    parser.add_argument("--quiet", action="store_true", help="Suppress stdout summary.")
    args = parser.parse_args(argv)

    midi_dir = os.path.abspath(args.midi_dir)
    output_path = os.path.abspath(args.output)
    maps_dir = os.path.abspath(args.maps_dir)

    index_content, written_projects = generate_all(midi_dir, output_path, maps_dir)

    if not args.quiet:
        idx_lines = index_content.count("\n")
        print(f"[OK] Generated Index {output_path} ({idx_lines} lines) from {midi_dir}")
        print(f"[OK] Generated {len(written_projects)} Bar-by-Bar score map(s) in {maps_dir}:")
        for fpath, lines_cnt, byte_cnt in written_projects:
            print(f"     - {os.path.basename(fpath)}: {lines_cnt} lines ({round(byte_cnt / 1024.0, 1)} KB)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
