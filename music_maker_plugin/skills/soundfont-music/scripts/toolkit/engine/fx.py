"""EDM DSP effects and mastering processors for soundfont-music.

Provides RBJ/VA biquad filtering & time-varying cutoff sweeps, kick-triggered
sidechain ducking, tempo-synced trance gating, BPM ping-pong delay with HPF
cleanup, soft saturation, sub-bass mono folding, gain automation, and
club/streaming loudness mastering.
"""
import math
import numpy as np
from scipy.signal import butter, lfilter, lfiltic, sosfiltfilt


def _ensure_stereo(audio):
    arr = np.asarray(audio, dtype=np.float32)
    if arr.ndim == 1:
        return np.stack([arr, arr], axis=1), True
    return arr.copy(), False


def _biquad_coeffs(sr, mode, cutoff_hz, resonance):
    fc = max(20.0, min(0.45 * sr, float(cutoff_hz)))
    res = max(0.0, min(0.95, float(resonance)))
    q = 0.5 / max(0.05, 1.0 - res)
    w0 = 2.0 * math.pi * fc / sr
    cos_w = math.cos(w0)
    sin_w = math.sin(w0)
    alpha = sin_w / (2.0 * q)
    a0 = 1.0 + alpha
    if mode == "hp":
        b0 = (1.0 + cos_w) * 0.5 / a0
        b1 = -(1.0 + cos_w) / a0
        b2 = (1.0 + cos_w) * 0.5 / a0
    elif mode == "bp":
        b0 = alpha / a0
        b1 = 0.0
        b2 = -alpha / a0
    else:  # "lp"
        b0 = (1.0 - cos_w) * 0.5 / a0
        b1 = (1.0 - cos_w) / a0
        b2 = (1.0 - cos_w) * 0.5 / a0
    a1 = (-2.0 * cos_w) / a0
    a2 = (1.0 - alpha) / a0
    return np.array([b0, b1, b2], dtype=np.float64), np.array([1.0, a1, a2], dtype=np.float64)


def svf_filter(audio, sr=44100, mode="lp", cutoff_hz=1000.0, resonance=0.3, sweep=None):
    """Apply LP/HP/BP resonant biquad filter.

    `sweep` may be `(t0_s, t1_s, f0_hz, f1_hz)` for logarithmic cutoff automation
    or a callable `cutoff_fn(t_sec) -> hz` for arbitrary LFO/envelope modulation.
    """
    if mode not in ("lp", "hp", "bp"):
        raise ValueError(f"filter mode must be 'lp', 'hp', or 'bp', got {mode!r}")
    arr, was_mono = _ensure_stereo(audio)
    n = len(arr)
    if n == 0:
        return arr[:, 0] if was_mono else arr

    if sweep is None:
        b, a = _biquad_coeffs(sr, mode, cutoff_hz, resonance)
        out = lfilter(b, a, arr.astype(np.float64), axis=0).astype(np.float32)
        return out[:, 0] if was_mono else out

    if callable(sweep):
        fc_fn = sweep
    else:
        t0_s, t1_s, f0_hz, f1_hz = (float(v) for v in sweep)
        f0 = max(20.0, min(0.45 * sr, f0_hz))
        f1 = max(20.0, min(0.45 * sr, f1_hz))
        span_s = max(1e-6, t1_s - t0_s)

        def fc_fn(t_mid):
            if t_mid <= t0_s:
                return f0
            if t_mid >= t1_s:
                return f1
            frac = (t_mid - t0_s) / span_s
            return f0 * ((f1 / f0) ** frac)

    block = 128
    out = np.empty_like(arr, dtype=np.float64)
    x64 = arr.astype(np.float64)
    x_hist = np.zeros((2, 2), dtype=np.float64)  # [x[n-1], x[n-2]] per ch
    y_hist = np.zeros((2, 2), dtype=np.float64)  # [y[n-1], y[n-2]] per ch

    for start in range(0, n, block):
        end = min(n, start + block)
        t_mid = (start + 0.5 * (end - start)) / float(sr)
        fc = float(fc_fn(t_mid))
        b, a = _biquad_coeffs(sr, mode, fc, resonance)
        for ch in range(2):
            zi = lfiltic(b, a, y_hist[ch], x_hist[ch])
            seg_y, _ = lfilter(b, a, x64[start:end, ch], zi=zi)
            out[start:end, ch] = seg_y
            seg_x = x64[start:end, ch]
            if len(seg_x) >= 2:
                x_hist[ch] = [seg_x[-1], seg_x[-2]]
                y_hist[ch] = [seg_y[-1], seg_y[-2]]
            elif len(seg_x) == 1:
                x_hist[ch] = [seg_x[-1], x_hist[ch, 0]]
                y_hist[ch] = [seg_y[-1], y_hist[ch, 0]]

    res_out = np.clip(out, -4.0, 4.0).astype(np.float32)
    return res_out[:, 0] if was_mono else res_out


def apply_sidechain(audio, trigger_times_sec, sr=44100, depth_db=9.0, attack_ms=5.0, release_ms=180.0):
    """Duck `audio` at each trigger timestamp in `trigger_times_sec`."""
    arr, was_mono = _ensure_stereo(audio)
    n = len(arr)
    if n == 0 or not trigger_times_sec or depth_db <= 0:
        return arr[:, 0] if was_mono else arr

    min_gain = 10.0 ** (-abs(float(depth_db)) / 20.0)
    n_att = max(1, int(round(max(0.5, float(attack_ms)) * 0.001 * sr)))
    tau = max(0.005, float(release_ms) * 0.001 / 2.3)
    n_rel = max(8, int(round(tau * 6.0 * sr)))

    att_env = np.linspace(1.0, min_gain, n_att, dtype=np.float32)
    t_rel = np.arange(n_rel, dtype=np.float32) / float(sr)
    rel_env = (1.0 - (1.0 - min_gain) * np.exp(-t_rel / tau)).astype(np.float32)
    shape = np.concatenate([att_env, rel_env])
    m = len(shape)

    gain = np.ones(n, dtype=np.float32)
    for t_s in trigger_times_sec:
        idx = int(round(float(t_s) * sr))
        if idx >= n or idx + m <= 0:
            continue
        dst0 = max(0, idx)
        src0 = dst0 - idx
        take = min(m - src0, n - dst0)
        if take > 0:
            gain[dst0:dst0 + take] = np.minimum(gain[dst0:dst0 + take], shape[src0:src0 + take])

    out = (arr * gain[:, None]).astype(np.float32)
    return out[:, 0] if was_mono else out


def apply_gate(audio, bpm, sr=44100, pattern="x.x.xx.x", step_beats=0.25, depth=0.9,
               smooth_ms=4.0, start_beat=0.0, end_beat=None):
    """Apply a tempo-synced rhythmic trance gate over `pattern` (`x`=open, `.`=ducked, `-`=hold)."""
    arr, was_mono = _ensure_stereo(audio)
    n = len(arr)
    if n == 0 or not pattern:
        return arr[:, 0] if was_mono else arr

    tokens = [ch for ch in str(pattern) if not ch.isspace() and ch != "|"]
    if not tokens:
        return arr[:, 0] if was_mono else arr

    depth_val = max(0.0, min(1.0, float(depth)))
    floor = 1.0 - depth_val
    step_sec = float(step_beats) * 60.0 / float(bpm)
    start_idx = max(0, int(round(float(start_beat) * 60.0 / float(bpm) * sr)))
    end_idx = n if end_beat is None else min(n, int(round(float(end_beat) * 60.0 / float(bpm) * sr)))
    if end_idx <= start_idx:
        return arr[:, 0] if was_mono else arr

    gain = np.ones(n, dtype=np.float32)
    steps_needed = int(math.ceil((end_idx - start_idx) / max(1.0, step_sec * sr)))
    prev_val = 1.0
    for s_idx in range(steps_needed):
        tok = tokens[s_idx % len(tokens)].lower()
        if tok == "-":
            val = prev_val
        elif tok in ("x", "1", "o"):
            val = 1.0
        else:
            val = floor
        prev_val = val
        i0 = start_idx + int(round(s_idx * step_sec * sr))
        i1 = min(end_idx, start_idx + int(round((s_idx + 1) * step_sec * sr)))
        if i1 > i0:
            gain[i0:i1] = val

    win = max(1, int(round(max(0.5, float(smooth_ms)) * 0.001 * sr)))
    if win > 1 and n > win:
        kernel = np.hanning(win * 2 + 1).astype(np.float32)
        kernel /= kernel.sum()
        gain = np.convolve(gain, kernel, mode="same").astype(np.float32)

    out = (arr * gain[:, None]).astype(np.float32)
    return out[:, 0] if was_mono else out


def apply_delay(audio, bpm, sr=44100, beats=0.75, feedback=0.35, mix=0.25, ping_pong=True, hp_hz=350.0):
    """Apply BPM-synced stereo/ping-pong delay with high-pass filtered feedback."""
    arr, was_mono = _ensure_stereo(audio)
    n = len(arr)
    if n == 0 or mix <= 0 or beats <= 0:
        return arr[:, 0] if was_mono else arr

    delay_samples = max(1, int(round(float(beats) * 60.0 / float(bpm) * sr)))
    fb = max(0.0, min(0.88, float(feedback)))
    wet_mix = max(0.0, min(1.0, float(mix)))

    src = svf_filter(arr, sr, mode="hp", cutoff_hz=float(hp_hz), resonance=0.25) if hp_hz > 20.0 else arr
    if ping_pong:
        mono_send = 0.5 * (src[:, 0] + src[:, 1])
        tap_base = np.stack([mono_send, mono_send * 0.25], axis=1).astype(np.float32)
    else:
        tap_base = src

    wet = np.zeros_like(arr)
    gain = 1.0
    bounce = 1
    while gain > 1e-3 and bounce <= 24:
        shift = bounce * delay_samples
        if shift >= n:
            break
        if ping_pong and (bounce % 2 == 0):
            cur = tap_base[:n - shift, ::-1] * gain
        else:
            cur = tap_base[:n - shift] * gain
        wet[shift:] += cur
        gain *= fb
        bounce += 1

    out = (arr + wet * wet_mix).astype(np.float32)
    return out[:, 0] if was_mono else out


def apply_saturate(audio, drive=0.3):
    """Apply soft tanh harmonic saturation with unity gain scaling."""
    arr, was_mono = _ensure_stereo(audio)
    d = max(0.0, float(drive))
    if d <= 1e-5 or len(arr) == 0:
        return arr[:, 0] if was_mono else arr
    k = 1.0 + 4.0 * d
    norm = math.tanh(k)
    out = (np.tanh(arr * k) / norm).astype(np.float32)
    return out[:, 0] if was_mono else out


def apply_mono_below(audio, sr=44100, hz=120.0):
    """Sum frequencies below `hz` to strict mono while keeping upper stereo width."""
    arr, was_mono = _ensure_stereo(audio)
    if len(arr) < 32 or hz <= 20.0 or was_mono:
        return arr[:, 0] if was_mono else arr
    cutoff = min(0.45 * sr, float(hz))
    sos = butter(2, cutoff, btype="low", fs=sr, output="sos")
    lp = sosfiltfilt(sos, arr.astype(np.float64), axis=0)
    hp = arr.astype(np.float64) - lp
    mono_lp = (0.5 * (lp[:, 0] + lp[:, 1]))[:, None]
    return (hp + np.repeat(mono_lp, 2, axis=1)).astype(np.float32)


def apply_gain_automation(audio, sr, bpm, points):
    """Apply piecewise-linear gain automation across `[(beat, gain), ...]`."""
    arr, was_mono = _ensure_stereo(audio)
    n = len(arr)
    if n == 0 or not points:
        return arr[:, 0] if was_mono else arr
    pts = sorted((float(b), float(g)) for b, g in points)
    xs = np.array([b * 60.0 / float(bpm) * sr for b, _ in pts], dtype=np.float64)
    ys = np.array([max(0.0, g) for _, g in pts], dtype=np.float64)
    idx = np.arange(n, dtype=np.float64)
    env = np.interp(idx, xs, ys, left=ys[0], right=ys[-1]).astype(np.float32)
    out = (arr * env[:, None]).astype(np.float32)
    return out[:, 0] if was_mono else out


def _estimate_active_lufs(arr, sr):
    """Estimate loud-section K-weighted LUFS (90th percentile across 1s active windows)."""
    from .analysis import _k_weighted_lufs
    if len(arr) <= sr:
        return _k_weighted_lufs(arr, sr)
    hop = max(1, sr // 2)
    win = sr
    vals = []
    for i in range(0, len(arr) - win + 1, hop):
        seg = arr[i:i + win]
        if float(np.sqrt(np.mean(seg ** 2))) > 1e-4:
            vals.append(_k_weighted_lufs(seg, sr))
    if not vals:
        return _k_weighted_lufs(arr, sr)
    return float(np.percentile(vals, 90))


def master_loudness(mix, sr=44100, mode="balanced", master=0.9, ceiling_db=-1.0):
    """Master audio using 'balanced' peak normalization or 'club'/'streaming' soft-clip + limiter."""
    raw = np.asarray(mix, dtype=np.float32)
    if raw.size == 0:
        return raw
    arr, was_mono = _ensure_stereo(raw)
    peak = float(np.abs(arr).max())
    if peak <= 1e-12:
        return arr[:, 0] if was_mono else arr

    if mode == "balanced" or mode is None:
        out = (arr * (float(master) / peak)).astype(np.float32)
        return out[:, 0] if was_mono else out

    if mode not in ("club", "streaming"):
        raise ValueError(f"loudness mode must be 'balanced', 'club', or 'streaming', got {mode!r}")

    target_lufs = -9.0 if mode == "club" else -14.0
    ceil = min(0.985, 10.0 ** (float(ceiling_db) / 20.0))

    # Pre-normalize to safe peak before measuring active-section loudness
    work = (arr / peak * ceil).astype(np.float64)
    cur_lufs = _estimate_active_lufs(work, sr)
    min_adj = -12.0 if mode == "streaming" else 0.0
    adj_db = max(min_adj, min(14.0, target_lufs - cur_lufs))
    work *= 10.0 ** (adj_db / 20.0)

    # Gentle soft clipper knee above 0.80 * ceil toward 1.15 * ceil so lookahead limiter also acts cleanly
    thresh = 0.80 * ceil
    soft_cap = 1.15 * ceil
    mag = np.abs(work)
    over = mag > thresh
    if np.any(over):
        excess = (mag[over] - thresh) / max(1e-6, soft_cap - thresh)
        shaped = thresh + (soft_cap - thresh) * np.tanh(excess)
        work[over] = np.sign(work[over]) * shaped

    # Lookahead smoothed brickwall limiter (windowed attack + exponential release)
    look = max(1, int(0.002 * sr))
    att_coef = math.exp(-1.0 / max(1.0, 0.001 * sr))
    rel_coef = math.exp(-1.0 / max(1.0, 0.055 * sr))
    abs_peak = np.max(np.abs(work), axis=1)
    padded = np.pad(abs_peak, (0, look), mode="constant")
    env = abs_peak.copy()
    for shift in range(1, look + 1):
        env = np.maximum(env, padded[shift:shift + len(abs_peak)])
    smoothed = np.empty_like(env)
    cur = 0.0
    for i in range(len(env)):
        v = float(env[i])
        coef = att_coef if v > cur else rel_coef
        cur = v + coef * (cur - v)
        smoothed[i] = max(v, cur)
    gain = np.where(smoothed > ceil, ceil / np.maximum(smoothed, 1e-12), 1.0)
    work *= gain[:, None]

    final_peak = float(np.abs(work).max())
    if final_peak > ceil:
        work *= ceil / final_peak
    out = work.astype(np.float32)
    return out[:, 0] if was_mono else out
