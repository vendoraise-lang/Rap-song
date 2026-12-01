"""Stem balancing, master bus, loudness targeting, file export."""
import os
import subprocess
import numpy as np
import soundfile as sf
import pyloudnorm as pyln
import mido
import pedalboard as pb
from .core import SR, db
from .synths import filt


def rms_db(x):
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def balance(stems, song, ref_bars, targets):
    """Scale each stem so its RMS over ref_bars hits targets[name] dBFS."""
    a, b = song.samp(ref_bars[0] * 16), song.samp(ref_bars[1] * 16)
    out = {}
    for name, x in stems.items():
        cur = rms_db(x[:, a:b])
        out[name] = x * db(targets[name] - cur) if cur > -100 else x
    return out


def master(mix, target_lufs=-10.0, ceiling_db=-1.0, sr=SR):
    meter = pyln.Meter(sr)
    x = filt(mix, "highpass", 24, order=2)
    x = pb.Pedalboard([
        pb.Compressor(threshold_db=-14, ratio=2.0, attack_ms=15, release_ms=180),
        pb.HighShelfFilter(cutoff_frequency_hz=12000, gain_db=-0.5),
        pb.LowShelfFilter(cutoff_frequency_hz=70, gain_db=0.8),
    ])(x.astype(np.float32), sr).astype(np.float64)
    gain = 0.0
    for _ in range(8):
        y = tp_limit(x * db(gain), db(ceiling_db), sr)
        lufs = meter.integrated_loudness(y.T)
        if abs(lufs - target_lufs) < 0.1:
            break
        gain += target_lufs - lufs
    return y, lufs


def tp_limit(x, ceiling, sr=SR, look=0.003, release=0.06):
    """Look-ahead brickwall limiter driven by 4x-oversampled (true) peaks."""
    from scipy.signal import resample_poly
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    n = x.shape[1]
    up = np.abs(resample_poly(x, 4, 1, axis=1)).max(axis=0)[: n * 4]
    pk = up.reshape(-1, 4).max(axis=1)
    pk = np.pad(pk, (0, n - len(pk)))
    g = np.minimum(1.0, ceiling * 0.985 / np.maximum(pk, 1e-9))
    L = int(look * sr)
    h = minimum_filter1d(g, size=L, origin=-(L // 2))          # look-ahead min
    s = uniform_filter1d(h, size=L, origin=(L - 1) // 2)       # attack smoothing (causal avg)
    R = int(release * sr)
    s = np.minimum(s, uniform_filter1d(minimum_filter1d(s, size=R, origin=(R - 1) // 2), size=R))
    y = x * s
    tp = np.abs(resample_poly(y, 4, 1, axis=1)).max()
    if tp > ceiling:
        y *= ceiling / tp
    return y


def write_wav(path, x, sr=SR, subtype="PCM_24"):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    sf.write(path, x.T, sr, subtype=subtype)


def write_mp3(wav, mp3, kbps=320):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", f"{kbps}k", mp3], check=True)


def write_multitrack_midi(tracks, song, path, drum_map=None):
    mid = mido.MidiFile(ticks_per_beat=480, type=1)
    meta = mido.MidiTrack()
    meta.append(mido.MetaMessage("track_name", name=os.path.basename(path)))
    meta.append(mido.MetaMessage("set_tempo", tempo=mido.bpm2tempo(song.bpm)))
    meta.append(mido.MetaMessage("time_signature", numerator=4, denominator=4))
    mid.tracks.append(meta)
    for ch_i, tr in enumerate(tracks):
        mt = mido.MidiTrack()
        mt.append(mido.MetaMessage("track_name", name=tr.name))
        ch = tr.channel
        if ch != 9:
            mt.append(mido.Message("program_change", program=tr.program, channel=ch))
        evs = []
        for n in tr.notes:
            on = int(round(n.step * 120))
            off = max(on + 1, int(round((n.step + n.dur) * 120)))
            v = int(np.clip(n.vel * 127, 1, 127))
            evs.append((on, 1, mido.Message("note_on", note=int(n.pitch), velocity=v, channel=ch)))
            evs.append((off, 0, mido.Message("note_off", note=int(n.pitch), velocity=0, channel=ch)))
        evs.sort(key=lambda e: (e[0], e[1]))
        last = 0
        for tick, _, msg in evs:
            msg.time = tick - last
            last = tick
            mt.append(msg)
        mid.tracks.append(mt)
    mid.save(path)
