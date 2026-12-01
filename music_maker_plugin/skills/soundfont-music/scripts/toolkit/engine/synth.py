"""Built-in oscillators and EDM synthesizers (no SoundFont required).

Includes classic chiptune/oscillator voices plus anti-aliased PolyBLEP EDM synths:
Roland JP-8000-modeled 7-voice stereo supersaws (Szabo 2010), EDM plucks/chords,
sub/Reese/acid/wobble/808 basses, transition risers/downlifters/impacts, and
synthesized 909/808 electronic drum voices. Same render() interface as sf2.Preset.
"""
import math
import numpy as np

from . import fx

# Szabo (2010) Roland JP-8000 7-oscillator relative detune offsets and spread pans
_SUPERSAW_OFFSETS = (-0.11002313, -0.06288439, -0.01952356, 0.0, 0.01991221, 0.06216538, 0.10745242)
_SUPERSAW_PANS = (-0.85, -0.55, -0.25, 0.0, 0.25, 0.55, 0.85)


def _szabo_detune_curve(x):
    """Szabo (2010) 11th-degree polynomial mapping linear detune [0..1] to JP-8000 curve."""
    x = max(0.0, min(1.0, float(x)))
    coeffs = (
        10028.7312891634, -50818.8652045924, 111363.4808729368, -138150.6761080548,
        106649.6679158292, -53046.9642751875, 17019.9518580080, -3425.0836591318,
        404.2703938388, -24.1878824391, 0.6717417634, 0.0030115596,
    )
    val = 0.0
    for c in coeffs:
        val = val * x + c
    return max(0.0, val)


def polyblep(phase, dt):
    """Vectorized PolyBLEP antialiasing correction at phase discontinuities (phase in [0, 1))."""
    corr = np.zeros_like(phase, dtype=np.float64)
    dt_arr = np.broadcast_to(np.maximum(1e-7, dt), phase.shape)
    m1 = phase < dt_arr
    if np.any(m1):
        t = phase[m1] / dt_arr[m1]
        corr[m1] = t + t - t * t - 1.0
    m2 = phase > (1.0 - dt_arr)
    if np.any(m2):
        t = (phase[m2] - 1.0) / dt_arr[m2]
        corr[m2] = t * t + t + t + 1.0
    return corr


def _polyblep_saw(phase, dt):
    return (2.0 * phase - 1.0) - polyblep(phase, dt)


def _polyblep_pulse(phase, dt, duty=0.5):
    w = np.where(phase < duty, 1.0, -1.0)
    w = w + polyblep(phase, dt) - polyblep((phase - duty) % 1.0, dt)
    return w


def _adsr(n, n_on, sr, attack, decay, sustain):
    env = np.full(n, float(sustain), dtype=np.float64)
    a = max(1, int(attack * sr))
    a_end = min(a, n)
    env[:a_end] = np.linspace(0.0, 1.0, a_end)
    if decay > 0 and n > a_end:
        d = np.arange(n - a_end, dtype=np.float64) / sr
        env[a_end:] = sustain + (1.0 - sustain) * np.exp(-d / decay)
    if n > n_on:
        start_lvl = env[max(0, n_on - 1)]
        env[n_on:] = start_lvl * np.linspace(1.0, 0.0, n - n_on)
    return env


def _pitch_array(freq, n, sr, dur, vibrato=None, bend=None):
    if vibrato or bend:
        from .sf2 import pitch_curve
        return freq * pitch_curve(n, sr, dur, vibrato, bend)
    return np.full(n, freq, dtype=np.float64)


class Synth:
    def __init__(self, name, wave, duty=0.5, attack=0.002, decay=0.0, sustain=1.0,
                 release=0.03, gain=0.35, steps=None):
        self.name, self.wave, self.duty = name, wave, duty
        self.attack, self.decay, self.sustain, self.release = attack, decay, sustain, release
        self.gain, self.steps = gain, steps  # steps: quantize amplitude like NES 4-bit DAC

    def render(self, key, vel, dur, sr=44100, tail=None, cents=0, vibrato=None, bend=None):
        rel = self.release if tail is None else min(self.release, tail)
        n_on, n = int(dur * sr), max(1, int((dur + rel) * sr))
        freq = 440.0 * 2 ** ((key - 69 + cents / 100.0) / 12.0)
        t = np.arange(n) / sr
        if vibrato or bend:
            from .sf2 import pitch_curve
            phase = np.cumsum(freq * pitch_curve(n, sr, dur, vibrato, bend) / sr) % 1.0
        else:
            phase = (t * freq) % 1.0
        if self.wave == "pulse":
            w = np.where(phase < self.duty, 1.0, -1.0)
        elif self.wave == "triangle":
            w = 4 * np.abs(phase - 0.5) - 1
            if self.steps:  # NES triangle is a 16-step staircase
                w = np.round((w + 1) / 2 * (self.steps - 1)) / (self.steps - 1) * 2 - 1
        elif self.wave == "saw":
            w = 2 * phase - 1
        elif self.wave == "noise":
            # sample-and-hold noise; higher keys clock faster, like the NES noise channel
            rate = max(200.0, freq * 8)
            idx = (t * rate).astype(np.int64)
            rng = np.random.default_rng(key)
            w = rng.choice([-1.0, 1.0], size=idx[-1] + 1)[idx]
        else:
            w = np.sin(2 * np.pi * phase)
        env = _adsr(n, n_on, sr, self.attack, self.decay, self.sustain)
        w = (w * env * self.gain * (vel / 127.0)).astype(np.float32)
        return np.stack([w, w], axis=1)


class EdmSynth:
    """Modern anti-aliased EDM synthesizer, transition FX, and electronic drum generator."""

    _DRUM_MODES = frozenset({"kick_909", "kick_808", "snare_edm", "clap_edm", "hat_edm"})
    _FX_MODES = frozenset({"riser", "downlifter", "impact", "reverse_cymbal"})

    def __init__(self, name, mode, **params):
        self.name = name
        self.mode = mode
        self.params = params
        self.is_drum = mode in self._DRUM_MODES
        self.is_unpitched = self.is_drum or (mode in self._FX_MODES)

    def render(self, key, vel, dur, sr=44100, tail=None, cents=0, vibrato=None, bend=None):
        p = self.params
        rel_default = p.get("release", 0.08)
        rel = rel_default if tail is None else min(rel_default, tail)
        n_on = max(1, int(dur * sr))
        n = max(2, int((dur + rel) * sr))
        freq = 440.0 * 2.0 ** ((key - 69 + cents / 100.0) / 12.0)
        vel_scale = max(0.05, min(1.0, vel / 127.0))

        if self.mode == "supersaw":
            out = self._render_supersaw(freq, n, n_on, sr, dur, vibrato, bend, vel_scale)
        elif self.mode == "pluck":
            out = self._render_pluck(freq, n, n_on, sr, dur, vibrato, bend, vel_scale)
        elif self.mode == "sub_bass":
            out = self._render_sub_bass(freq, n, n_on, sr, dur, vibrato, bend, vel_scale)
        elif self.mode == "reese":
            out = self._render_reese(freq, n, n_on, sr, dur, vibrato, bend, vel_scale)
        elif self.mode in ("acid", "wobble"):
            out = self._render_filtered_bass(freq, n, n_on, sr, dur, vibrato, bend, vel_scale)
        elif self.mode == "bass_808":
            out = self._render_808_bass(freq, n, n_on, sr, dur, vibrato, bend, vel_scale)
        elif self.mode in ("riser", "downlifter", "impact", "reverse_cymbal"):
            out = self._render_transition_fx(key, n, n_on, sr, dur, vel_scale)
        else:
            out = self._render_drum_hit(n, sr, dur, cents, vibrato, bend, vel_scale)

        return np.clip(out, -1.0, 1.0).astype(np.float32)

    def _render_supersaw(self, freq, n, n_on, sr, dur, vibrato, bend, vel_scale):
        p = self.params
        detune = _szabo_detune_curve(p.get("detune", 0.65))
        mix_ctrl = float(p.get("mix", 0.78))
        center_gain = max(0.2, -0.55366 * mix_ctrl + 0.99785)
        side_gain = max(0.0, -0.73764 * mix_ctrl ** 2 + 1.2841 * mix_ctrl + 0.044372)
        spread = float(p.get("width", 0.85))
        f_arr = _pitch_array(freq, n, sr, dur, vibrato, bend)

        if p.get("wobble_hz", 0.0) > 0:
            t = np.arange(n, dtype=np.float64) / sr
            lfo_cents = p.get("wobble_cents", 18.0) * np.sin(2.0 * np.pi * p["wobble_hz"] * t)
            f_arr = f_arr * (2.0 ** (lfo_cents / 1200.0))

        rng = np.random.default_rng(int(round(freq * 10)) + 17)
        stereo = np.zeros((n, 2), dtype=np.float64)
        for idx, (off, pan) in enumerate(zip(_SUPERSAW_OFFSETS, _SUPERSAW_PANS)):
            vf = f_arr * (1.0 + off * detune)
            dt = vf / float(sr)
            ph0 = 0.0 if idx == 3 else float(rng.random())
            phase = (ph0 + np.cumsum(dt)) % 1.0
            w = _polyblep_saw(phase, dt)
            g = center_gain if idx == 3 else side_gain
            a = ((pan * spread) + 1.0) * 0.5 * (math.pi / 2.0)
            stereo[:, 0] += w * g * math.cos(a)
            stereo[:, 1] += w * g * math.sin(a)

        stereo /= 2.8
        # Szabo (2010): high-pass at fundamental to suppress sub-fundamental aliasing mud
        stereo = fx.svf_filter(stereo, sr, mode="hp", cutoff_hz=max(40.0, freq * 0.95), resonance=0.15)
        lp_hz = p.get("lp_hz")
        if lp_hz:
            stereo = fx.svf_filter(stereo, sr, mode="lp", cutoff_hz=float(lp_hz), resonance=p.get("res", 0.25))

        env = _adsr(n, n_on, sr, p.get("attack", 0.008), p.get("decay", 0.12), p.get("sustain", 0.85))
        return stereo * env[:, None] * p.get("gain", 0.45) * vel_scale

    def _render_pluck(self, freq, n, n_on, sr, dur, vibrato, bend, vel_scale):
        p = self.params
        f_arr = _pitch_array(freq, n, sr, dur, vibrato, bend)
        dt = f_arr / float(sr)
        ph1 = np.cumsum(dt) % 1.0
        ph2 = (0.25 + np.cumsum(dt * 1.004)) % 1.0
        saw = 0.6 * _polyblep_saw(ph1, dt) + 0.4 * _polyblep_saw(ph2, dt)
        stereo = np.stack([saw * 0.95 + _polyblep_saw(ph1, dt) * 0.1,
                           saw * 0.95 + _polyblep_saw(ph2, dt) * 0.1], axis=1)
        f_end = max(freq * 1.5, 420.0)
        f_start = min(14000.0, f_end + 8500.0 * (0.4 + 0.6 * vel_scale))
        stereo = fx.svf_filter(stereo, sr, mode="lp", sweep=(0.0, min(dur, 0.28), f_start, f_end), resonance=0.3)
        env = _adsr(n, n_on, sr, 0.002, p.get("decay", 0.22), 0.12)
        return stereo * env[:, None] * p.get("gain", 0.5) * vel_scale

    def _render_sub_bass(self, freq, n, n_on, sr, dur, vibrato, bend, vel_scale):
        p = self.params
        f_arr = _pitch_array(freq, n, sr, dur, vibrato, bend)
        phase = np.cumsum(f_arr / float(sr)) % 1.0
        # Pure mono sine + gentle 2nd harmonic warmth for small-speaker translation
        w = np.sin(2.0 * np.pi * phase) + 0.12 * np.sin(4.0 * np.pi * phase)
        env = _adsr(n, n_on, sr, 0.004, 0.05, 0.92)
        w = w * env * p.get("gain", 0.65) * vel_scale
        return np.stack([w, w], axis=1)

    def _render_reese(self, freq, n, n_on, sr, dur, vibrato, bend, vel_scale):
        p = self.params
        f_arr = _pitch_array(freq, n, sr, dur, vibrato, bend)
        offsets = (-0.012, 0.0, 0.012)
        pans = (-0.45, 0.0, 0.45)
        stereo = np.zeros((n, 2), dtype=np.float64)
        for idx, (off, pan) in enumerate(zip(offsets, pans)):
            vf = f_arr * (1.0 + off)
            dt = vf / float(sr)
            ph = (idx * 0.31 + np.cumsum(dt)) % 1.0
            w = _polyblep_saw(ph, dt)
            a = (pan + 1.0) * 0.5 * (math.pi / 2.0)
            stereo[:, 0] += w * math.cos(a)
            stereo[:, 1] += w * math.sin(a)
        stereo = fx.svf_filter(stereo / 2.0, sr, mode="lp", cutoff_hz=min(1800.0, freq * 8.0), resonance=0.3)
        stereo = fx.apply_mono_below(stereo, sr, hz=120.0)
        env = _adsr(n, n_on, sr, 0.008, 0.08, 0.9)
        return stereo * env[:, None] * p.get("gain", 0.58) * vel_scale

    def _render_filtered_bass(self, freq, n, n_on, sr, dur, vibrato, bend, vel_scale):
        p = self.params
        f_arr = _pitch_array(freq, n, sr, dur, vibrato, bend)
        dt = f_arr / float(sr)
        ph = np.cumsum(dt) % 1.0
        saw = _polyblep_saw(ph, dt) + 0.35 * np.sin(2.0 * np.pi * ph)
        stereo = np.stack([saw, saw], axis=1) * 0.75
        if self.mode == "acid":
            f_hi = min(9000.0, max(600.0, freq * (4.0 + 16.0 * vel_scale)))
            f_lo = max(140.0, freq * 1.8)
            stereo = fx.svf_filter(stereo, sr, mode="lp", sweep=(0.0, min(dur, 0.25), f_hi, f_lo), resonance=0.72)
            stereo = fx.apply_saturate(stereo, drive=0.25)
        else:  # wobble — thread DF1 filter state across blocks via callable sweep
            rate_hz = p.get("wobble_hz", 4.0)
            stereo = fx.svf_filter(
                stereo,
                sr,
                mode="lp",
                resonance=0.55,
                sweep=lambda tm: max(120.0, freq * (1.5 + 10.0 * 0.5 * (1.0 - math.cos(2.0 * math.pi * rate_hz * tm)))),
            )
        env = _adsr(n, n_on, sr, 0.003, 0.08, 0.88)
        return stereo * env[:, None] * p.get("gain", 0.62) * vel_scale

    def _render_808_bass(self, freq, n, n_on, sr, dur, vibrato, bend, vel_scale):
        p = self.params
        t = np.arange(n, dtype=np.float64) / sr
        f_arr = _pitch_array(freq, n, sr, dur, vibrato, bend)
        # Characteristic 808 pitch punch (+14 st decaying in ~35 ms)
        f_inst = f_arr * (2.0 ** ((14.0 * np.exp(-t / 0.025)) / 12.0))
        phase = np.cumsum(f_inst / float(sr)) % 1.0
        w = np.sin(2.0 * np.pi * phase)
        stereo = fx.apply_saturate(np.stack([w, w], axis=1) * 0.85, drive=0.25)
        env = _adsr(n, n_on, sr, 0.002, p.get("decay", 0.55), 0.35)
        return stereo * env[:, None] * p.get("gain", 0.72) * vel_scale

    def _render_transition_fx(self, key, n, n_on, sr, dur, vel_scale):
        p = self.params
        rng = np.random.default_rng(1000 + int(key))
        noise = rng.standard_normal((n, 2)).astype(np.float64) * 0.5
        t = np.arange(n, dtype=np.float64) / sr
        total_s = max(0.05, n / float(sr))

        if self.mode == "riser":
            swept = fx.svf_filter(noise, sr, mode="bp", sweep=(0.0, dur, 140.0, 9500.0), resonance=0.62)
            ramp = np.clip(t / max(0.05, dur), 0.0, 1.0) ** 1.8
            if n > n_on:
                ramp[n_on:] *= np.linspace(1.0, 0.0, n - n_on)
            return swept * ramp[:, None] * p.get("gain", 0.7) * vel_scale
        if self.mode == "downlifter":
            swept = fx.svf_filter(noise, sr, mode="lp", sweep=(0.0, total_s * 0.9, 9500.0, 110.0), resonance=0.45)
            env = np.exp(-2.8 * t / total_s)
            env[:max(1, int(0.005 * sr))] = np.linspace(0.0, 1.0, max(1, int(0.005 * sr)))
            fade_n = min(n, max(1, int(0.02 * sr)))
            env[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)
            return swept * env[:, None] * p.get("gain", 0.6) * vel_scale
        if self.mode == "impact":
            sub_f = 34.0 + 95.0 * np.exp(-t / 0.06)
            sub = np.sin(2.0 * np.pi * np.cumsum(sub_f / float(sr))) * np.exp(-3.5 * t / total_s)
            air = fx.svf_filter(noise, sr, mode="lp", sweep=(0.0, total_s, 6500.0, 220.0), resonance=0.25) * np.exp(-3.0 * t / total_s)[:, None]
            mix = np.stack([sub, sub], axis=1) * 0.7 + air * 0.65
            fade_n = min(n, max(1, int(0.02 * sr)))
            mix[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)[:, None]
            return mix * p.get("gain", 0.75) * vel_scale
        # reverse_cymbal
        shimmer = np.zeros(n, dtype=np.float64)
        for ratio in (1.0, 1.48, 2.13, 3.07, 4.31, 5.89):
            shimmer += np.sin(2.0 * np.pi * (420.0 * ratio) * t)
        shimmer = shimmer / 6.0 + noise[:, 0] * 0.85
        stereo = fx.svf_filter(np.stack([shimmer, shimmer * 0.95 + noise[:, 1] * 0.5], axis=1), sr, mode="hp", cutoff_hz=1200.0, resonance=0.2)
        rev_env = np.exp(-5.0 * np.maximum(0.0, dur - t) / max(0.05, dur))
        if n > n_on:
            rev_env[n_on:] = rev_env[max(0, n_on - 1)] * np.linspace(1.0, 0.0, n - n_on)
        return stereo * rev_env[:, None] * p.get("gain", 0.55) * vel_scale

    def _render_drum_hit(self, n, sr, dur, cents, vibrato, bend, vel_scale):
        p = self.params
        t = np.arange(n, dtype=np.float64) / sr
        rng = np.random.default_rng(77)
        pitch_mult = _pitch_array(2.0 ** (cents / 1200.0), n, sr, dur, vibrato, bend)
        kind = self.mode
        if kind in ("kick_909", "kick_808"):
            f0 = 190.0 if kind == "kick_909" else 145.0
            f_end = 47.0 if kind == "kick_909" else 40.0
            tau_f = 0.032 if kind == "kick_909" else 0.045
            tau_a = 0.17 if kind == "kick_909" else 0.42
            freq_t = (f_end + (f0 - f_end) * np.exp(-t / tau_f)) * pitch_mult
            body = np.sin(2.0 * np.pi * np.cumsum(freq_t / float(sr))) * np.exp(-t / tau_a)
            click = fx.svf_filter(rng.standard_normal(n), sr, mode="bp", cutoff_hz=2600.0, resonance=0.3) * np.exp(-t / 0.006) * (0.45 if kind == "kick_909" else 0.18)
            w = np.tanh((body + click) * 1.4) * p.get("gain", 0.85) * vel_scale
            out = np.stack([w, w], axis=1)
        elif kind == "snare_edm":
            # Support pitch-rising snare rolls via bend/vibrato/cents
            body_f = (175.0 + 140.0 * np.exp(-t / 0.018)) * pitch_mult
            body = np.sin(2.0 * np.pi * np.cumsum(body_f / float(sr))) * np.exp(-t / 0.085)
            # Shift snare noise band center smoothly upward with pitch_mult when rising
            mean_mult = float(np.mean(pitch_mult))
            hp_cut = max(500.0, min(6500.0, 1100.0 * mean_mult))
            sn = fx.svf_filter(rng.standard_normal((n, 2)), sr, mode="hp", cutoff_hz=hp_cut, resonance=0.28) * np.exp(-t / 0.14)[:, None]
            out = (np.stack([body, body], axis=1) * 0.78 + sn * 0.7) * p.get("gain", 0.78) * vel_scale
        elif kind == "clap_edm":
            env = np.zeros(n, dtype=np.float64)
            for off in (0.0, 0.011, 0.022, 0.033):
                i0 = int(off * sr)
                if i0 < n:
                    env[i0:] += np.exp(-(t[:n - i0]) / (0.012 if off < 0.03 else 0.14))
            nz = fx.svf_filter(rng.standard_normal((n, 2)), sr, mode="bp", cutoff_hz=max(400.0, min(7000.0, 1850.0 * float(np.mean(pitch_mult)))), resonance=0.35)
            out = nz * env[:, None] * p.get("gain", 0.72) * vel_scale
        else:  # hat_edm
            nz = fx.svf_filter(rng.standard_normal((n, 2)), sr, mode="hp", cutoff_hz=6800.0, resonance=0.25)
            env = np.exp(-t / p.get("decay", 0.045))
            out = nz * env[:, None] * p.get("gain", 0.45) * vel_scale

        fade_n = min(n, max(1, int(0.015 * sr)))
        out[-fade_n:] *= np.linspace(1.0, 0.0, fade_n)[:, None]
        return out


SYNTHS = {
    "nes_pulse6":        Synth("NES 6% Pulse", "pulse", duty=0.0625),
    "nes_pulse12":       Synth("NES 12.5% Pulse", "pulse", duty=0.125),
    "nes_pulse25":       Synth("NES 25% Pulse", "pulse", duty=0.25),
    "nes_pulse50":       Synth("NES 50% Pulse", "pulse", duty=0.5),
    "nes_triangle":      Synth("NES Triangle", "triangle", steps=16, gain=0.5),
    "nes_noise":         Synth("NES Noise", "noise", decay=0.06, sustain=0.0, gain=0.3),
    "osc_sine":          Synth("3x Osc Sine", "sine", gain=0.6),
    "osc_triangle":      Synth("3x Osc Triangle", "triangle", gain=0.45, release=0.15),
    # EDM Synths (PolyBLEP + Szabo JP-8000 SuperSaw + VA Filter)
    "supersaw":          EdmSynth("EDM SuperSaw Stack", "supersaw", detune=0.7, mix=0.82, width=0.9, attack=0.008, release=0.12, gain=0.45),
    "supersaw_lead":     EdmSynth("EDM SuperSaw Lead", "supersaw", detune=0.55, mix=0.72, width=0.6, attack=0.005, release=0.09, gain=0.48),
    "future_bass_chord": EdmSynth("Future Bass Wobble Chords", "supersaw", detune=0.72, mix=0.85, width=0.95, wobble_hz=3.5, wobble_cents=16.0, lp_hz=6800.0, attack=0.01, release=0.14, gain=0.44),
    "edm_pluck":         EdmSynth("EDM Reso Pluck", "pluck", decay=0.22, release=0.12, gain=0.52),
    "sub_bass":          EdmSynth("EDM Mono Sub Bass", "sub_bass", release=0.06, gain=0.65),
    "reese_bass":        EdmSynth("EDM Reese Bass", "reese", release=0.08, gain=0.58),
    "acid_bass":         EdmSynth("303 Acid Bass", "acid", release=0.06, gain=0.62),
    "wobble_bass":       EdmSynth("Dubstep Wobble Bass", "wobble", wobble_hz=4.0, release=0.07, gain=0.62),
    "bass_808":          EdmSynth("808 Punch Sub Bass", "bass_808", decay=0.55, release=0.14, gain=0.72),
    # EDM Transition FX
    "noise_riser":       EdmSynth("EDM Noise Riser", "riser", release=0.03, gain=0.72),
    "downlifter":        EdmSynth("EDM Downlifter", "downlifter", release=0.2, gain=0.6),
    "impact_hit":        EdmSynth("EDM Drop Impact", "impact", release=0.35, gain=0.75),
    "reverse_cymbal":    EdmSynth("EDM Reverse Cymbal", "reverse_cymbal", release=0.02, gain=0.55),
    # EDM Electronic Drum Fallbacks
    "kick_909":          EdmSynth("TR-909 Punch Kick", "kick_909", release=0.22, gain=0.88),
    "kick_808":          EdmSynth("TR-808 Sub Kick", "kick_808", release=0.45, gain=0.85),
    "snare_edm":         EdmSynth("EDM Punch Snare", "snare_edm", release=0.22, gain=0.78),
    "clap_edm":          EdmSynth("EDM Stereo Clap", "clap_edm", release=0.22, gain=0.72),
    "hat_edm":           EdmSynth("EDM Crisp Hat", "hat_edm", decay=0.045, release=0.06, gain=0.45),
}
