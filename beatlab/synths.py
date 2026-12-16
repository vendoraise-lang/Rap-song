"""Synthesised instruments: trap drum kit, 808, FM bells, supersaw pads, FX."""
import numpy as np
from scipy import signal
from .core import SR, mtof, fade

_cache = {}


def _sos(kind, f, sr=SR, order=2):
    key = (kind, tuple(np.atleast_1d(f)), sr, order)
    if key not in _cache:
        _cache[key] = signal.butter(order, f, btype=kind, fs=sr, output="sos")
    return _cache[key]


def filt(x, kind, f, order=2, sr=SR):
    return signal.sosfilt(_sos(kind, f, sr, order), x, axis=-1)


def tvec(dur, sr=SR):
    return np.arange(int(dur * sr)) / sr


# --------------------------------------------------------------------- drums
def kick(vel=1.0, punch=1.0, decay=0.20, sr=SR, seed=1):
    rng = np.random.default_rng(seed)
    t = tvec(0.42, sr)
    f = 46 + 190 * np.exp(-t / 0.030) + 900 * np.exp(-t / 0.0025)
    ph = 2 * np.pi * np.cumsum(f) / sr
    amp = np.where(t < 0.015, 1.0, np.exp(-(t - 0.015) / decay))
    body = np.sin(ph) * amp
    click = filt(rng.standard_normal(len(t)), "highpass", 2500) * np.exp(-t / 0.0035)
    x = body + 0.35 * punch * click
    x = np.tanh(2.4 * x) / np.tanh(2.4)
    x = filt(x, "highpass", 32)
    return fade(x, 0.0005, 0.03, sr) * vel


def snare(vel=1.0, sr=SR, seed=2):
    rng = np.random.default_rng(seed)
    t = tvec(0.35, sr)
    f1 = 190 + 70 * np.exp(-t / 0.012)
    tone = 0.7 * np.sin(2 * np.pi * np.cumsum(f1) / sr) * np.exp(-t / 0.055)
    tone += 0.35 * np.sin(2 * np.pi * 330 * t) * np.exp(-t / 0.03)
    nz = rng.standard_normal(len(t))
    nz = filt(filt(nz, "highpass", 1400), "lowpass", 11000) * np.exp(-t / 0.13)
    x = tone + 0.9 * nz
    x = np.tanh(1.6 * x)
    return fade(x, 0.0003, 0.03, sr) * vel


def clap(vel=1.0, sr=SR, seed=3):
    rng = np.random.default_rng(seed)
    t = tvec(0.5, sr)
    nz = filt(rng.standard_normal(len(t)), "bandpass", [950, 6500], order=2)
    env = np.zeros_like(t)
    for k, off in enumerate([0.0, 0.0095, 0.019, 0.029]):
        m = t >= off
        env[m] += (0.8 if k < 3 else 1.0) * np.exp(-(t[m] - off) / (0.004 if k < 3 else 0.14))
    x = nz * env
    x = x + 0.25 * filt(x, "highpass", 4000)
    return fade(np.tanh(1.3 * x), 0.0002, 0.04, sr) * vel


_HAT_F = np.array([205.3, 304.4, 369.6, 522.7, 540.0, 800.0])


def hat(vel=1.0, decay=0.045, tone=1.0, sr=SR, seed=4):
    key = ("hat", round(vel, 3), round(decay, 4), round(tone, 3), seed)
    if key in _cache:
        return _cache[key]
    rng = np.random.default_rng(seed)
    osr = sr * 2
    t = np.arange(int((decay * 6 + 0.01) * osr)) / osr
    metal = sum(np.sign(np.sin(2 * np.pi * f * tone * 1.6 * t + rng.uniform(0, 6.28))) for f in _HAT_F)
    x = 0.55 * metal / 6 + 0.6 * rng.standard_normal(len(t))
    x = signal.resample_poly(x, 1, 2)
    t = np.arange(len(x)) / sr
    x = filt(x, "highpass", min(7200 * tone, 12000), order=4)
    x = x + 0.4 * filt(x, "bandpass", [9500, 14000])
    env = np.minimum(t / 0.0006, 1) * np.exp(-t / decay)
    out = fade(x * env, 0.0, 0.005, sr) * vel
    _cache[key] = out
    return out


def rim(vel=1.0, sr=SR, seed=5):
    rng = np.random.default_rng(seed)
    t = tvec(0.12, sr)
    x = 0.8 * np.sin(2 * np.pi * 1720 * t) * np.exp(-t / 0.012)
    x += 0.5 * np.sin(2 * np.pi * 480 * t) * np.exp(-t / 0.02)
    x += 0.4 * filt(rng.standard_normal(len(t)), "highpass", 3000) * np.exp(-t / 0.003)
    return fade(np.tanh(1.5 * x), 0.0002, 0.01, sr) * vel


def crash(vel=1.0, length=2.4, sr=SR, seed=6):
    rng = np.random.default_rng(seed)
    t = tvec(length, sr)
    metal = sum(np.sign(np.sin(2 * np.pi * f * 2.3 * t + rng.uniform(0, 6.28))) for f in _HAT_F)
    x = 0.3 * metal / 6 + rng.standard_normal(len(t))
    x = filt(filt(x, "highpass", 3800, order=4), "lowpass", 13000)
    env = np.minimum(t / 0.002, 1) * (0.6 * np.exp(-t / 0.18) + 0.4 * np.exp(-t / (length / 3.2)))
    left = x * env
    right = filt(np.roll(rng.standard_normal(len(t)), 37), "highpass", 4000, order=4) * env
    st = np.vstack([left, 0.6 * left + 0.4 * right])
    return fade(st, 0.0, 0.3, sr) * vel


# ------------------------------------------------------------------------ 808
def render_808(notes, song, drive=2.2, decay=1.6, glide_time=0.085):
    """Mono 808 line with legato glides, continuous phase and saturation."""
    sr = song.sr
    out = np.zeros(song.n)
    notes = sorted(notes, key=lambda n: n.step)
    phase, last_amp, last_f, prev_end = 0.0, 0.0, None, -1
    for i, nt in enumerate(notes):
        s0 = song.samp(nt.step)
        end_step = nt.step + nt.dur
        if i + 1 < len(notes):
            end_step = min(end_step, notes[i + 1].step)
        s1 = min(song.samp(end_step), song.n)
        legato = nt.glide and last_f is not None and prev_end == s0
        prev_end = s1
        n = s1 - s0
        if n <= 0:
            continue
        t = np.arange(n) / sr
        ft = float(mtof(nt.pitch))
        if legato:
            k = np.clip(t / glide_time, 0, 1)
            k = k * k * (3 - 2 * k)
            semis = np.log2(last_f / ft) * 12 * (1 - k)
            f = ft * 2 ** (semis / 12)
            amp = np.maximum(last_amp, 0.75 * nt.vel) * np.exp(-t / decay)
        else:
            phase = 0.0
            f = ft * (1 + 0.45 * np.exp(-t / 0.018))
            amp = nt.vel * np.minimum(t / 0.0015, 1) * np.exp(-t / decay)
        ph = phase + 2 * np.pi * np.cumsum(f) / sr
        seg = np.sin(ph) * amp
        phase = ph[-1] % (2 * np.pi)
        last_amp, last_f = amp[-1], ft
        nxt_legato = i + 1 < len(notes) and notes[i + 1].glide and song.samp(notes[i + 1].step) <= s1
        if not nxt_legato:
            r = min(int(0.012 * sr), n)
            seg[-r:] *= np.linspace(1, 0, r)
            last_f = ft  # still allow glide reference
        out[s0:s1] += seg
    sat = np.tanh(drive * out) / np.tanh(drive)
    sat = sat + 0.12 * sat ** 2
    sat = filt(sat, "highpass", 28)
    return filt(sat, "lowpass", 1800, order=2)


# ---------------------------------------------------------------- melodic synths
def fm_bell(pitch, dur_sec, vel=0.8, sr=SR, ring=1.3, bright=1.0):
    f = float(mtof(pitch))
    L = dur_sec + ring
    t = tvec(L, sr)
    i_strike = bright * (1.6 * np.exp(-t / 0.10) + 0.15)
    i_body = 0.7 * np.exp(-t / 0.5) + 0.1
    a = np.sin(2 * np.pi * f * t + i_strike * np.sin(2 * np.pi * 3.5 * f * t))
    b = np.sin(2 * np.pi * f * t + i_body * np.sin(2 * np.pi * f * t))
    c = 0.25 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.3)
    x = 0.45 * a + 0.6 * b + c
    env = np.minimum(t / 0.003, 1) * (0.55 * np.exp(-t / 0.25) + 0.45 * np.exp(-t / 1.1))
    rel = np.where(t > dur_sec + 0.05, np.exp(-(t - dur_sec - 0.05) / 0.25), 1.0)
    return fade(x * env * rel * vel, 0.0, 0.05, sr)


def saw_blep(freq, n, sr=SR, phase0=0.0):
    dt = freq / sr
    ph = (phase0 + dt * np.arange(n)) % 1.0
    y = 2 * ph - 1
    m = ph < dt
    t1 = ph[m] / dt
    y[m] -= t1 + t1 - t1 * t1 - 1
    m = ph > 1 - dt
    t2 = (ph[m] - 1) / dt
    y[m] -= t2 * t2 + t2 + t2 + 1
    return y


def pad_voice(pitches, dur_sec, vel=0.7, sr=SR, cutoff=1100, attack=0.5, release=0.9, seed=0):
    rng = np.random.default_rng(seed)
    n = int((dur_sec + release) * sr)
    t = np.arange(n) / sr
    L = np.zeros(n)
    R = np.zeros(n)
    for p in pitches:
        f = float(mtof(p))
        for cents, (gl, gr) in zip([-11, -4, 4, 11], [(1, .3), (.3, 1), (.8, .6), (.6, .8)]):
            v = saw_blep(f * 2 ** (cents / 1200), n, sr, rng.uniform())
            L += gl * v
            R += gr * v
        sub = np.sin(2 * np.pi * f / 2 * t) * 0.4
        L += sub
        R += sub
    env = np.minimum(t / attack, 1) * np.where(t > dur_sec, np.exp(-(t - dur_sec) / (release / 3)), 1)
    st = np.vstack([L, R]) * env / (len(pitches) * 3)
    st = filt(st, "lowpass", cutoff, order=2)
    return fade(st * vel, 0.0, 0.05, sr)


# ----------------------------------------------------------------------- FX
def noise_riser(length, sr=SR, seed=7, f0=300, f1=9000):
    rng = np.random.default_rng(seed)
    n = int(length * sr)
    x = rng.standard_normal((2, n))
    out = np.zeros_like(x)
    blk = 1024
    zi = None
    for i in range(0, n, blk):
        k = i / n
        fc = f0 * (f1 / f0) ** k
        sos = signal.butter(2, [fc * 0.7, min(fc * 1.4, 20000)], btype="bandpass", fs=sr, output="sos")
        if zi is None:
            zi = np.zeros((sos.shape[0], 2, 2))
        for c in range(2):
            out[c, i:i + blk], zi[:, c] = signal.sosfilt(sos, x[c, i:i + blk], zi=zi[:, c])
    env = (np.arange(n) / n) ** 2.2
    return fade(out * env, 0.05, 0.01, sr)


def reverse_crash(length, sr=SR, seed=8):
    c = crash(1.0, length=length + 0.3, sr=sr, seed=seed)[:, : int(length * sr)]
    return fade(c[:, ::-1], 0.01, 0.004, sr)


def impact(sr=SR, seed=9):
    t = tvec(2.5, sr)
    f = 34 + 30 * np.exp(-t / 0.08)
    boom = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t / 0.7)
    boom = np.tanh(1.5 * boom) * 0.8
    st = np.vstack([boom, boom]) + 0.5 * crash(1.0, length=2.5, sr=sr, seed=seed)
    return fade(st, 0.0, 0.2, sr)


def atmos_noise(song, seed=10):
    """Slowly evolving dark 'night air' texture."""
    rng = np.random.default_rng(seed)
    sr, n = song.sr, song.n
    t = np.arange(n) / sr
    out = np.zeros((2, n))
    for (lo, hi, rate, g) in [(180, 600, 0.05, 1.0), (600, 1800, 0.083, 0.6), (2500, 6000, 0.031, 0.25)]:
        for c in range(2):
            x = filt(rng.standard_normal(n), "bandpass", [lo, hi], order=2)
            lfo = 0.55 + 0.45 * np.sin(2 * np.pi * rate * t + rng.uniform(0, 6.28) + c)
            out[c] += g * x * lfo
    return out / np.max(np.abs(out))


# ------------------------------------------------------- Moroccan instruments
def ks_pluck(pitch, dur_sec, vel=0.8, sr=SR, os=4, t60=1.6, bright=0.55, seed=0, body=True):
    """Karplus-Strong plucked string (oud/guitar), vectorised per period, 4x oversampled."""
    rng = np.random.default_rng(seed)
    f = float(mtof(pitch))
    fs = sr * os
    P = fs / f
    N = int(np.floor(P - 0.5))
    a = (P - 0.5) - N
    L = int((dur_sec + 0.6) * fs)
    g = 0.001 ** (1.0 / (f * t60))
    exc = rng.uniform(-1, 1, N)
    exc = signal.lfilter([1 - bright], [1, -bright], exc)          # softer pick = darker
    pick = int(N * 0.13)
    exc = exc - np.concatenate([np.zeros(pick), exc[:-pick]]) * 0.9  # pluck position comb
    pad = N + 2
    y = np.zeros(L + pad)
    y[pad:pad + N] = exc
    c0, c1, c2 = 0.5 * (1 - a), 0.5, 0.5 * a
    s = pad
    while s < L + pad:
        e = min(s + N, L + pad)
        n = e - s
        fb = g * (c0 * y[s - N:s - N + n] + c1 * y[s - N - 1:s - N - 1 + n] + c2 * y[s - N - 2:s - N - 2 + n])
        if s == pad:
            y[s:e] = exc[:n] + fb
        else:
            y[s:e] += fb
        s = e
    y = signal.resample_poly(y[pad:], 1, os)
    t = np.arange(len(y)) / sr
    rel = np.where(t > dur_sec, np.exp(-(t - dur_sec) / 0.08), 1.0)
    y = y * rel
    if body:
        y = y + 0.6 * filt(y, "bandpass", [180, 320]) + 0.35 * filt(y, "bandpass", [900, 1500])
    y = filt(y, "highpass", 70)
    return fade(y / (np.max(np.abs(y)) + 1e-9) * vel, 0.0005, 0.03, sr)


def darbuka(kind="tak", vel=1.0, sr=SR, seed=20):
    rng = np.random.default_rng(seed)
    if kind == "doum":
        t = tvec(0.45, sr)
        f = 82 + 45 * np.exp(-t / 0.02)
        x = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t / 0.16)
        x += 0.35 * np.sin(2 * np.pi * 2.3 * np.cumsum(f) / sr) * np.exp(-t / 0.07)
        x += 0.25 * filt(rng.standard_normal(len(t)), "bandpass", [200, 1500]) * np.exp(-t / 0.012)
        x = np.tanh(1.4 * x)
    else:
        t = tvec(0.25, sr)
        bright = 1.0 if kind == "tak" else 0.6
        x = filt(rng.standard_normal(len(t)), "bandpass", [1800, 7000]) * np.exp(-t / (0.018 * bright + 0.008))
        x += 0.8 * np.sin(2 * np.pi * 690 * t) * np.exp(-t / 0.035)
        x += 0.5 * np.sin(2 * np.pi * 1130 * t) * np.exp(-t / 0.05) * bright
        x = np.tanh(1.8 * x) * (1.0 if kind == "tak" else 0.55)
    return fade(x, 0.0002, 0.02, sr) * vel
