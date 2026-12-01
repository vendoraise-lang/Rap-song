"""Mix processing: convolution reverb, ping-pong delay, automated filters,
sidechain ducking, chorus/saturation via pedalboard, FluidSynth rendering."""
import os
import subprocess
import tempfile
import numpy as np
import soundfile as sf
import mido
from scipy import signal
import pedalboard as pb
from .core import SR
from .synths import filt

_ir_cache = {}


def make_ir(rt60=2.2, predelay=0.02, damp=0.45, sr=SR, seed=11, size=1.0):
    key = (rt60, predelay, damp, sr, seed, size)
    if key in _ir_cache:
        return _ir_cache[key]
    rng = np.random.default_rng(seed)
    n = int(rt60 * 1.3 * sr)
    t = np.arange(n) / sr
    ir = np.zeros((2, n))
    for c in range(2):
        nz = rng.standard_normal(n)
        lo = filt(nz, "lowpass", 600) * 10 ** (-3 * t / (rt60 * 1.15))
        mid = filt(nz, "bandpass", [600, 4000]) * 10 ** (-3 * t / rt60)
        hi = filt(nz, "highpass", 4000) * 10 ** (-3 * t / (rt60 * damp))
        ir[c] = lo + mid + 0.7 * hi
        # sparse early reflections
        for _ in range(int(14 * size)):
            d = rng.uniform(0.004, 0.06 * size)
            ir[c, int(d * sr)] += rng.uniform(-1, 1) * 2.5
    ir *= np.minimum(t / 0.006, 1)
    pd = int(predelay * sr)
    ir = np.pad(ir, ((0, 0), (pd, 0)))[:, :n]
    ir /= np.sqrt(np.sum(ir ** 2) / 2)
    _ir_cache[key] = ir
    return ir


def reverb(x, wet=0.25, rt60=2.2, predelay=0.02, damp=0.45, hp=250, lp=9000, seed=11):
    """Returns dry + wet (stereo). x stereo (2, n)."""
    ir = make_ir(rt60, predelay, damp, seed=seed)
    src = filt(filt(x, "highpass", hp), "lowpass", lp)
    w = np.vstack([signal.fftconvolve(src[0], ir[0])[: x.shape[1]],
                   signal.fftconvolve(src[1], ir[1])[: x.shape[1]]])
    w *= 0.12
    return x + wet * w


def pingpong(x, time_s, fb=0.35, wet=0.2, lp=4500, hp=300, sr=SR, taps=8):
    d = int(time_s * sr)
    n = x.shape[1]
    mono = filt(filt(x.mean(axis=0), "highpass", hp), "lowpass", lp)
    out = np.zeros_like(x)
    cur = mono
    for k in range(1, taps + 1):
        sh = d * k
        if sh >= n:
            break
        cur = filt(cur, "lowpass", lp) * fb if k > 1 else cur
        ch = (k - 1) % 2
        out[ch, sh:] += cur[: n - sh]
    return x + wet * out


def sweep_filter(x, cutoff_env, kind="lowpass", sr=SR, blk=512, q_order=2):
    """Time-varying Butterworth filter; cutoff_env sampled per-sample (Hz)."""
    out = np.zeros_like(x)
    n = x.shape[-1]
    zi = None
    for i in range(0, n, blk):
        fc = float(np.clip(cutoff_env[min(i, n - 1)], 30, sr / 2 * 0.95))
        sos = signal.butter(q_order, fc, btype=kind, fs=sr, output="sos")
        if zi is None:
            zi = np.zeros((sos.shape[0], x.shape[0], 2))
        for c in range(x.shape[0]):
            out[c, i:i + blk], zi[:, c] = signal.sosfilt(sos, x[c, i:i + blk], zi=zi[:, c])
    return out


def duck_env(song, trigger_steps, depth=0.5, release=0.18, attack=0.004):
    sr = song.sr
    g = np.ones(song.n)
    L = int((release * 5) * sr)
    t = np.arange(L) / sr
    shape = 1 - depth * np.minimum(t / attack, 1) * np.exp(-np.maximum(t - attack, 0) / release)
    for st in trigger_steps:
        i = song.samp(st)
        if i >= song.n:
            continue
        m = min(L, song.n - i)
        g[i:i + m] = np.minimum(g[i:i + m], shape[:m])
    return g


def pbfx(x, chain, sr=SR):
    board = pb.Pedalboard(chain)
    return board(x.astype(np.float32), sr).astype(np.float64)


def width(x, amount=1.3):
    m = (x[0] + x[1]) / 2
    s = (x[0] - x[1]) / 2 * amount
    return np.vstack([m + s, m - s])


def haas(x_mono, ms=12, sr=SR):
    d = int(ms / 1000 * sr)
    r = np.concatenate([np.zeros(d), x_mono[:-d]])
    return np.vstack([x_mono, r])


# ----------------------------------------------------------- FluidSynth (GM)
SF2 = "/usr/share/sounds/sf2/FluidR3_GM.sf2"


def write_midi_track(track, song, path, extra_cc=None):
    mid = mido.MidiFile(ticks_per_beat=480)
    tr = mido.MidiTrack()
    mid.tracks.append(tr)
    tr.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(song.bpm)))
    tr.append(mido.Message("program_change", program=track.program, channel=track.channel))
    for cc, val in (extra_cc or []):
        tr.append(mido.Message("control_change", control=cc, value=val, channel=track.channel))
    evs = []
    for n in track.notes:
        on = int(round(n.step * 120))
        off = int(round((n.step + n.dur) * 120))
        v = int(np.clip(n.vel * 127, 1, 127))
        evs.append((on, 1, mido.Message("note_on", note=int(n.pitch), velocity=v, channel=track.channel)))
        evs.append((max(off, on + 1), 0, mido.Message("note_off", note=int(n.pitch), velocity=0, channel=track.channel)))
    evs.sort(key=lambda e: (e[0], e[1]))
    last = 0
    for tick, _, msg in evs:
        msg.time = tick - last
        last = tick
        tr.append(msg)
    mid.save(path)


def render_gm(track, song, gain=0.6, extra_cc=None):
    with tempfile.TemporaryDirectory() as d:
        mpath = os.path.join(d, "t.mid")
        wpath = os.path.join(d, "t.wav")
        write_midi_track(track, song, mpath, extra_cc)
        subprocess.run(["fluidsynth", "-ni", "-q", "-g", str(gain), "-R", "0", "-C", "0",
                        "-r", str(song.sr), "-F", wpath, SF2, mpath],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        x, sr = sf.read(wpath, always_2d=True)
    x = x.T.astype(np.float64)
    out = np.zeros((2, song.n))
    m = min(song.n, x.shape[1])
    out[:, :m] = x[:, :m]
    return out
