"""Timing grid, note containers and buffer helpers shared by every beat."""
from dataclasses import dataclass, field
import numpy as np

SR = 44100


def mtof(m):
    return 440.0 * 2.0 ** ((np.asarray(m, dtype=float) - 69.0) / 12.0)


@dataclass
class Note:
    step: float          # absolute position in 16th-note steps
    dur: float           # length in 16th steps
    pitch: int
    vel: float = 0.8     # 0..1
    glide: bool = False  # 808 slide from previous note
    tone: float = 1.0    # free parameter (hat pitch etc.)


@dataclass
class Track:
    name: str
    notes: list = field(default_factory=list)
    program: int = 0
    channel: int = 0

    def add(self, *a, **k):
        self.notes.append(a[0] if a and isinstance(a[0], Note) else Note(*a, **k))


class Song:
    def __init__(self, bpm, bars, tail=4.0, sr=SR):
        self.bpm, self.bars, self.sr = bpm, bars, sr
        self.beat = 60.0 / bpm
        self.bar = 4 * self.beat
        self.step = self.beat / 4
        self.length = bars * self.bar + tail
        self.n = int(self.length * sr)

    def sec(self, step):
        return step * self.step

    def samp(self, step):
        return int(round(step * self.step * self.sr))

    def zeros(self, ch=2):
        return np.zeros((ch, self.n)) if ch > 1 else np.zeros(self.n)

    def stamp(self, bar):
        s = bar * self.bar
        return f"{int(s // 60)}:{s % 60:04.1f}"


def pan_gains(pan):
    th = (pan + 1) * np.pi / 4
    return np.cos(th) * np.sqrt(2), np.sin(th) * np.sqrt(2)


def place(buf, sig, t_sec, sr=SR, gain=1.0, pan=0.0):
    """Mix mono or stereo `sig` into stereo `buf` at time t_sec."""
    i0 = int(round(t_sec * sr))
    if i0 >= buf.shape[-1]:
        return
    if sig.ndim == 1:
        gl, gr = pan_gains(pan)
        sig = np.vstack([sig * gl, sig * gr])
    if i0 < 0:
        sig = sig[:, -i0:]
        i0 = 0
    n = min(sig.shape[1], buf.shape[1] - i0)
    buf[:, i0:i0 + n] += gain * sig[:, :n]


def fade(sig, fin=0.002, fout=0.01, sr=SR):
    sig = sig.copy()
    a, b = int(fin * sr), int(fout * sr)
    n = sig.shape[-1]
    if a > 0:
        sig[..., :min(a, n)] *= np.linspace(0, 1, min(a, n))
    if b > 0:
        sig[..., max(0, n - b):] *= np.linspace(1, 0, min(b, n))
    return sig


def automation(song, points, ch=None):
    """Piecewise-linear envelope from [(bar, value), ...] over the whole song."""
    xs = np.array([p[0] * song.bar for p in points])
    ys = np.array([p[1] for p in points], dtype=float)
    t = np.arange(song.n) / song.sr
    return np.interp(t, xs, ys)


def db(x):
    return 10 ** (x / 20.0)
