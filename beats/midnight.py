"""MIDNIGHT — dark, luxurious, hypnotic melodic trap.
140 BPM, F minor (C Phrygian-dominant / Hijaz colour on the V chord).

Run:  python3 -m beats.midnight   (from the repo root)
"""
import json
import os
import sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from beatlab.core import Song, Track, Note, place, automation, db, fade  # noqa: E402
from beatlab import synths as S  # noqa: E402
from beatlab import fx as FX  # noqa: E402
from beatlab import mixdown as MX  # noqa: E402
import pedalboard as pb  # noqa: E402

NAME = "MIDNIGHT"
BPM = 140
KEY = "F minor"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output", "midnight")

SECTIONS = [  # (name, start_bar, end_bar)
    ("Intro", 0, 8),
    ("Hook 1", 8, 24),
    ("Verse 1", 24, 40),
    ("Hook 2", 40, 56),
    ("Verse 2", 56, 72),
    ("Final Hook", 72, 88),
    ("Outro", 88, 100),
]
BARS = 100
song = Song(BPM, BARS, tail=3.5)
rng = np.random.default_rng(140)


def section(bar):
    for n, a, b in SECTIONS:
        if a <= bar < b:
            return n
    return "End"


def is_hook(bar):
    return section(bar).endswith("Hook") or section(bar).startswith("Hook")


# ---------------------------------------------------------------- harmony
# 8-bar progression, 2 bars per chord: Fm9 | Dbmaj7 | Bbm9 | C7(b9)
CHORDS = ["Fm", "Db", "Bbm", "C7"]
ROOT808 = {"Fm": 29, "Db": 37, "Bbm": 34, "C7": 36}          # F1, Db2, Bb1, C2
GTR = {"Fm": [53, 60, 63, 67, 68, 72], "Db": [49, 56, 60, 65, 68, 72],
       "Bbm": [46, 53, 56, 60, 61, 65], "C7": [48, 55, 58, 61, 64, 67]}
PNO = {"Fm": [41, 53, 56, 60, 63, 67], "Db": [37, 49, 56, 60, 65], "Bbm": [46, 53, 56, 61, 65],
       "C7": [36, 48, 55, 58, 61, 64]}
PAD = {"Fm": [53, 60, 63, 68, 72], "Db": [53, 56, 60, 65, 72], "Bbm": [53, 58, 61, 65, 70],
       "C7": [52, 55, 58, 64, 67]}
CHOIR = {"Fm": [60, 63, 68], "Db": [60, 65, 68], "Bbm": [61, 65, 70], "C7": [60, 64, 67]}
STR_TOP = {"Fm": 72, "Db": 68, "Bbm": 65, "C7": 64}
STR_MID = {"Fm": 65, "Db": 65, "Bbm": 61, "C7": 60}
STR_LOW = {"Fm": 53, "Db": 49, "Bbm": 46, "C7": 48}


def chord(bar):
    return CHORDS[(bar % 8) // 2]


# Main bell hook (8 bars). Rhythm 3-3-2-3-3-2 = hypnotic bounce.
MEL = [
    [(0, 84, 3), (3, 80, 3), (6, 77, 2), (8, 79, 3), (11, 80, 3), (14, 79, 2)],
    [(0, 77, 3), (3, 72, 3), (6, 75, 2), (8, 77, 5), (14, 79, 1), (15, 80, 1)],
    [(0, 84, 3), (3, 80, 3), (6, 77, 2), (8, 79, 3), (11, 80, 3), (14, 82, 2)],
    [(0, 80, 3), (3, 77, 3), (6, 72, 2), (8, 75, 4), (12, 77, 2), (14, 80, 2)],
    [(0, 85, 3), (3, 82, 3), (6, 77, 2), (8, 80, 3), (11, 82, 3), (14, 80, 2)],
    [(0, 77, 3), (3, 73, 3), (6, 77, 2), (8, 80, 6), (14, 82, 1), (15, 84, 1)],
    [(0, 84, 3), (3, 79, 3), (6, 76, 2), (8, 79, 3), (11, 82, 3), (14, 85, 2)],
    [(0, 84, 4), (4, 82, 2), (6, 79, 2), (8, 76, 6), (14, 79, 2)],
]
MEL_END = [(0, 85, 2), (2, 84, 2), (4, 82, 2), (6, 79, 2), (8, 76, 4), (12, 77, 4)]

# --------------------------------------------------------------- tracks
T = {k: Track(k) for k in ["bell", "bell_low", "guitar", "piano", "pad", "strings", "choir",
                           "808", "kick", "snare", "hats", "perc"]}
T["guitar"].program = 24
T["piano"].program = 0
T["strings"].program = 49
T["choir"].program = 52
T["pad"].program = 89
T["bell"].program = 14
T["bell_low"].program = 14
T["808"].program = 38
for k in ["kick", "snare", "hats", "perc"]:
    T[k].channel = 9
for i, k in enumerate(["bell", "bell_low", "guitar", "piano", "pad", "strings", "choir", "808"]):
    T[k].channel = i if i < 9 else i + 1

FX_EVENTS = []  # (kind, step, params)


def H(sd=1.0):
    return float(rng.normal(0, sd))


def mel_phrase(bar0, nbars, vel=0.85, ending=False, track="bell", transpose=0, skip_last=False):
    for b in range(nbars):
        line = MEL[b % 8]
        if ending and b % 8 == 7 and b == nbars - 1:
            line = MEL_END
        for st, p, d in line:
            v = vel * (1.0 if st in (0, 8) else 0.88) + H(0.03)
            T[track].add(Note((bar0 + b) * 16 + st + H(0.02), d + 0.5, p + transpose, float(np.clip(v, 0.2, 1))))


def counter_bell(bar0, nbars, vel=0.55):
    for b in range(0, nbars, 2):
        line = MEL[(b % 8)]
        for st, p, d in line[:2]:
            T["bell"].add(Note((bar0 + b) * 16 + st, d + 3, p, vel + H(0.03)))


ARP_A = [(0, 0, 8), (2, 2, 6), (4, 4, 4), (6, 3, 4), (8, 5, 6), (10, 3, 4), (12, 4, 4), (14, 1, 4),
         (16, 0, 8), (18, 2, 6), (20, 4, 4), (22, 5, 4), (24, 4, 4), (26, 3, 4), (28, 2, 3), (29, 3, 3), (30, 4, 2)]
ARP_B = [(0, 0, 16), (3, 2, 8), (6, 4, 8), (8, 5, 8), (12, 3, 8),
         (16, 1, 16), (19, 3, 8), (22, 4, 8), (24, 5, 8), (28, 2, 4)]


def guitar(bar0, nbars, pat=ARP_A, vel=0.7):
    for b in range(0, nbars, 2):
        ch = GTR[chord(bar0 + b)]
        for st, idx, d in pat:
            v = vel * (1.0 if st % 8 == 0 else 0.82) + H(0.04)
            T["guitar"].add(Note((bar0 + b) * 16 + st + H(0.05), d, ch[idx], float(np.clip(v, 0.2, 1))))


def piano_chords(bar0, nbars, vel=0.6):
    for b in range(0, nbars, 2):
        c = chord(bar0 + b)
        for k, p in enumerate(PNO[c]):
            T["piano"].add(Note((bar0 + b) * 16 + k * 0.12, 22, p, vel + H(0.03)))
        for k, p in enumerate(PNO[c][1:]):
            T["piano"].add(Note((bar0 + b) * 16 + 22 + k * 0.1, 10, p, vel * 0.7 + H(0.03)))


def piano_sparse(bar0, nbars, vel=0.5):
    for b in range(0, nbars, 2):
        c = chord(bar0 + b)
        top = PNO[c][-1]
        T["piano"].add(Note((bar0 + b) * 16, 14, PNO[c][1], vel))
        T["piano"].add(Note((bar0 + b) * 16 + 0.1, 14, top + 12, vel * 0.8))
        T["piano"].add(Note((bar0 + b) * 16 + 22, 8, top + 7, vel * 0.6))


PAD_EV = []  # (step, dur, chord, vel)


def pad(bar0, nbars, vel=0.7):
    for b in range(0, nbars, 2):
        c = chord(bar0 + b)
        PAD_EV.append(((bar0 + b) * 16, 32, c, vel))
        for p in PAD[c]:
            T["pad"].add(Note((bar0 + b) * 16, 32, p, vel))


def choir(bar0, nbars, vel=0.55):
    for b in range(0, nbars, 2):
        for p in CHOIR[chord(bar0 + b)]:
            T["choir"].add(Note((bar0 + b) * 16, 31.5, p, vel))


def strings(bar0, nbars, vel=0.65):
    for b in range(0, nbars, 2):
        c = chord(bar0 + b)
        for p in (STR_TOP[c], STR_MID[c], STR_LOW[c]):
            T["strings"].add(Note((bar0 + b) * 16, 31.5, p, vel))


# 808 patterns per 2-bar block: (step, dur, interval, glide)
P_HOOK = [(0, 10, 0, False), (10, 6, 0, False), (16, 3, 0, False), (19, 7, 0, False), (26, 6, 0, False)]
P_HOOK_SLIDE = [(0, 10, 0, False), (10, 6, 0, False), (16, 3, 0, False), (19, 7, 0, False),
                (26, 3, 0, False), (29, 3, 12, True)]
P_VERSE = [(0, 6, 0, False), (6, 4, 0, False), (10, 6, 0, False), (16, 10, 0, False), (26, 6, 0, False)]
P_VERSE_SLIDE = [(0, 6, 0, False), (6, 4, 0, False), (10, 6, 0, False), (16, 6, 0, False),
                 (22, 4, 0, False), (26, 3, 0, False), (29, 3, 7, True)]
GHOST_808 = {6}  # verse 808 hit with no kick


def bass_and_kick(bar0, nbars, patterns):
    prev_slide = False
    for i, b in enumerate(range(0, nbars, 2)):
        pat = patterns[i % len(patterns)]
        r = ROOT808[chord(bar0 + b)]
        for k, (st, d, iv, gl) in enumerate(pat):
            glide = gl or (k == 0 and prev_slide)
            T["808"].add(Note((bar0 + b) * 16 + st, d, r + iv, 0.95, glide=glide))
            if not gl and not (pat in (P_VERSE, P_VERSE_SLIDE) and st in GHOST_808):
                T["kick"].add(Note((bar0 + b) * 16 + st, 1, 36, 1.0 if st % 16 == 0 else 0.92))
        prev_slide = pat[-1][3]


def snares(bar0, nbars, fills=True):
    for b in range(nbars):
        bar = bar0 + b
        T["snare"].add(Note(bar * 16 + 8, 2, 38, 1.0))
        if fills and is_hook(bar) and bar % 8 == 3:
            T["snare"].add(Note(bar * 16 + 15, 1, 38, 0.35))
        if fills and bar % 8 == 7:
            T["snare"].add(Note(bar * 16 + 14, 1, 38, 0.45))
            T["snare"].add(Note(bar * 16 + 15, 1, 38, 0.6))


def hats(bar0, nbars, busy=True, vel=1.0):
    for b in range(nbars):
        bar = bar0 + b
        ev = {}
        for s in range(0, 16, 2):
            ev[s] = (0.85 if s % 4 == 0 else 0.62, 1.0)
        v = bar % 4
        choice = rng.integers(0, 3)
        roll = None
        if busy:
            if v == 0:
                ev[7] = (0.42, 1.0)
                if choice == 1:
                    ev[15] = (0.45, 1.0)
            elif v == 1:
                roll = (12, "trip")
            elif v == 2:
                for s in (5, 7) if choice else (3, 11):
                    ev[s] = (0.45, 1.02)
            else:
                roll = (12, "32") if choice != 2 else (4, "trip")
                if choice == 1:
                    ev[5] = (0.45, 1.0)
        else:
            if v == 3:
                roll = (12, "trip") if choice == 0 else (12, "16")
            if v == 1 and choice == 2:
                ev.pop(10, None)
                ev[11] = (0.5, 1.0)
        if roll:
            s0, kind = roll
            for s in list(ev):
                if s0 <= s < s0 + 4:
                    ev.pop(s)
            hits = {"trip": 6, "32": 8, "16": 4}[kind]
            for h in range(hits):
                frac = h / hits
                ev[s0 + 4 * frac] = (0.38 + 0.5 * frac, 0.92 + 0.3 * frac if kind == "32" else 1.0 + 0.05 * (h % 2))
        for s, (vv, tone) in sorted(ev.items()):
            T["hats"].add(Note(bar * 16 + s, 0.5, 42, float(np.clip(vv * vel + H(0.04), 0.1, 1)), tone=tone))
        # open hats for the luxury bounce
        if busy and v == 0:
            T["hats"].add(Note(bar * 16 + 14, 2, 46, 0.55 * vel))
        if busy and v == 2 and choice == 0:
            T["hats"].add(Note(bar * 16 + 6, 2, 46, 0.5 * vel))
        # rim/perc
        if busy and bar % 2 == 1:
            T["perc"].add(Note(bar * 16 + 11, 1, 37, 0.6 + H(0.05)))
        if busy and bar % 4 == 2:
            T["perc"].add(Note(bar * 16 + 3, 1, 37, 0.45))
        if not busy and bar % 4 == 3:
            T["perc"].add(Note(bar * 16 + 11, 1, 37, 0.5))


# ============================================================ ARRANGEMENT
# Intro (0-8): filtered bell hook, felt piano, choir, pad, atmosphere; guitar enters bar 4
mel_phrase(0, 8, vel=0.75)
for b in range(0, 8, 2):
    c = chord(b)
    for k, p in enumerate(PNO[c][1:]):
        T["piano"].add(Note(b * 16 + k * 0.15, 30, p, 0.42))
pad(0, 8, 0.6)
choir(0, 8, 0.5)
guitar(4, 4, ARP_A, vel=0.6)
FX_EVENTS += [("riser", 6 * 16, 2), ("revcrash", 7 * 16, 1), ("revbell", 8 * 16, None), ("impact", 8 * 16, None)]

# Hooks
for h0, final in [(8, False), (40, False), (72, True)]:
    mel_phrase(h0, 16, vel=0.88, ending=True)
    if final:
        mel_phrase(h0, 16, vel=0.55, ending=True, track="bell_low", transpose=-12)
        strings(h0, 16, 0.7)
    guitar(h0, 16, ARP_A, vel=0.62)
    piano_chords(h0, 16, 0.55 if not final else 0.6)
    pad(h0, 16, 0.75)
    choir(h0, 16, 0.55 if not final else 0.65)
    bass_and_kick(h0, 16, [P_HOOK, P_HOOK_SLIDE])
    snares(h0, 16)
    hats(h0, 16, busy=True)

# Verse 1
guitar(24, 16, ARP_A, vel=0.7)
counter_bell(24, 16)
piano_sparse(24, 16)
pad(24, 16, 0.6)
choir(24, 16, 0.45)
bass_and_kick(24, 16, [P_VERSE, P_VERSE_SLIDE])
snares(24, 16)
hats(24, 16, busy=False)
FX_EVENTS += [("crash", 24 * 16, 0.6), ("revcrash", 23 * 16 + 8, 0.5)]

# Verse 2 — half-time guitar, no 808/kick for the first 4 bars
guitar(56, 16, ARP_B, vel=0.72)
counter_bell(64, 8)
piano_sparse(56, 16)
pad(56, 16, 0.6)
choir(56, 16, 0.45)
bass_and_kick(60, 12, [P_VERSE, P_VERSE_SLIDE])
T["808"].add(Note(59 * 16 + 12, 4, ROOT808["C7"] + 12, 0.8))     # 808 slide-in
snares(56, 16)
hats(56, 4, busy=False, vel=0.7)
hats(60, 12, busy=False)
FX_EVENTS += [("crash", 56 * 16, 0.6), ("crash", 60 * 16, 0.8), ("revcrash", 55 * 16, 1)]
# make the 808 slide-in glide into bar 60
for n in T["808"].notes:
    if n.step == 60 * 16:
        n.glide = True

FX_EVENTS += [("riser", 38 * 16, 2), ("revcrash", 39 * 16, 1), ("revbell", 40 * 16, None), ("impact", 40 * 16, None),
              ("riser", 70 * 16, 2), ("revcrash", 71 * 16, 1), ("revbell", 72 * 16, None), ("impact", 72 * 16, None),
              ("crash", 88 * 16, 0.8)]

# Outro (88-100)
mel_phrase(88, 8, vel=0.8)
guitar(88, 8, ARP_B, vel=0.6)
pad(88, 8, 0.65)
choir(88, 10, 0.5)
snares(88, 4, fills=False)
hats(88, 4, busy=False, vel=0.75)
# final chord
for k, p in enumerate(PNO["Fm"]):
    T["piano"].add(Note(96 * 16 + k * 0.18, 40, p, 0.55))
T["bell"].add(Note(96 * 16, 24, 84, 0.7))
T["bell"].add(Note(96 * 16 + 0.25, 24, 77, 0.55))
PAD_EV.append((96 * 16, 40, "Fm", 0.6))
for p in PAD["Fm"]:
    T["pad"].add(Note(96 * 16, 40, p, 0.6))

# ------------------------------------------------------------ drum breaks
BREAKS = [  # (abs_step_start, abs_step_end, parts)
    (23 * 16 + 8, 24 * 16, {"kick", "808", "snare", "hats", "perc"}),
    (31 * 16 + 8, 32 * 16, {"kick", "808"}),
    (39 * 16 + 8, 40 * 16, {"kick", "808", "snare", "hats", "perc"}),
    (47 * 16 + 12, 48 * 16, {"kick", "808"}),
    (55 * 16 + 12, 56 * 16, {"kick", "808", "snare", "hats", "perc"}),
    (63 * 16 + 8, 64 * 16, {"kick", "808"}),
    (71 * 16 + 4, 72 * 16, {"kick", "808", "snare", "hats", "perc", "guitar", "piano"}),
    (79 * 16 + 12, 80 * 16, {"kick", "808"}),
]
for part in ["kick", "808", "snare", "hats", "perc", "guitar", "piano"]:
    keep = []
    for n in T[part].notes:
        hit = [(a, b) for a, b, ps in BREAKS if part in ps and a <= n.step < b]
        if not hit:
            keep.append(n)
    T[part].notes = keep
    if part == "808":   # truncate sustained 808s that run into a break
        for n in T[part].notes:
            for a, b, ps in BREAKS:
                if "808" in ps and n.step < a < n.step + n.dur:
                    n.dur = a - n.step


# ================================================================ RENDER
def render_drum(track, fn, pan=0.0, choke=False):
    buf = song.zeros()
    notes = sorted(track.notes, key=lambda n: n.step)
    for i, n in enumerate(notes):
        x = fn(n)
        if choke and n.pitch == 46:
            nxt = [m for m in notes[i + 1:] if m.pitch == 42]
            if nxt:
                L = int((nxt[0].step - n.step) * song.step * song.sr)
                x = fade(x[:L], 0, 0.004) if L < len(x) else x
        p = pan + (0.12 if n.pitch == 46 else 0) + (0.06 * np.sin(n.step) if n.pitch == 42 else 0)
        place(buf, x, song.sec(n.step), gain=1.0, pan=p)
    return buf


def render_synth_mel(track, fn):
    buf = song.zeros()
    for n in track.notes:
        x = fn(n)
        place(buf, x, song.sec(n.step))
    return buf


print("rendering drums...")


def snare_clap(n):
    c = 0.85 * S.clap(n.vel, seed=3)
    s_ = 0.75 * S.snare(n.vel, seed=2)
    c[:len(s_)] += s_
    return c


kick_buf = render_drum(T["kick"], lambda n: S.kick(n.vel))
snare_buf = render_drum(T["snare"], snare_clap)
hats_buf = render_drum(T["hats"], lambda n: S.hat(n.vel, decay=0.32 if n.pitch == 46 else 0.038,
                                                  tone=n.tone, seed=4 if n.pitch == 42 else 12), pan=0.05, choke=True)
perc_buf = render_drum(T["perc"], lambda n: S.rim(n.vel), pan=-0.35)

print("rendering 808...")
bass = S.render_808(T["808"].notes, song)
bass_buf = np.vstack([bass, bass])

print("rendering bells...")


def bell_fn(n):
    return S.fm_bell(n.pitch, n.dur * song.step, n.vel, ring=1.4, bright=1.0 if n.vel > 0.6 else 0.7)


bell_buf = render_synth_mel(T["bell"], bell_fn)
bell_low = render_synth_mel(T["bell_low"], lambda n: S.fm_bell(n.pitch, n.dur * song.step, n.vel, ring=0.9, bright=0.5))
bell_buf += 0.6 * bell_low

print("rendering pads...")
pad_buf = song.zeros()
for i, (st, d, c, v) in enumerate(PAD_EV):
    x = S.pad_voice(PAD[c], d * song.step, v, cutoff=1300, attack=0.35, release=1.2, seed=i)
    place(pad_buf, x, song.sec(st))

print("rendering sampled instruments (FluidSynth)...")
gtr_buf = FX.render_gm(T["guitar"], song, gain=0.7)
pno_buf = FX.render_gm(T["piano"], song, gain=0.7)
str_buf = FX.render_gm(T["strings"], song, gain=0.6)
cho_buf = FX.render_gm(T["choir"], song, gain=0.6)

print("rendering fx...")
fx_buf = song.zeros()
for kind, st, prm in FX_EVENTS:
    t = song.sec(st)
    if kind == "riser":
        L = prm * song.bar
        place(fx_buf, S.noise_riser(L, seed=st), t, gain=0.5)
    elif kind == "revcrash":
        L = prm * song.bar
        place(fx_buf, S.reverse_crash(L, seed=st), t, gain=0.55)
    elif kind == "impact":
        place(fx_buf, S.impact(seed=st), t, gain=0.8)
    elif kind == "crash":
        place(fx_buf, S.crash(prm, length=2.2, seed=st), t, gain=0.5)
    elif kind == "revbell":
        b = S.fm_bell(84, 0.4, 0.8)
        b = np.vstack([b, b])
        b = np.pad(b, ((0, 0), (0, int(3 * song.sr))))
        w = FX.reverb(b, wet=1.0, rt60=3.0) - b
        w = w[:, ::-1]
        w = w[:, -int(2 * song.bar * song.sr):]
        place(fx_buf, fade(w, 0.2, 0.01) * 2.0, t - w.shape[1] / song.sr)
atm = S.atmos_noise(song)

# ----------------------------------------------------------- processing
print("processing...")
kick_trig = [n.step for n in T["kick"].notes]
duck_pad = FX.duck_env(song, kick_trig, depth=0.45, release=0.16)
duck_lt = FX.duck_env(song, kick_trig, depth=0.2, release=0.12)

kick_p = FX.pbfx(kick_buf, [pb.Compressor(threshold_db=-8, ratio=3, attack_ms=5, release_ms=60),
                            pb.PeakFilter(cutoff_frequency_hz=3500, gain_db=2.5, q=0.8)])
bass_p = FX.pbfx(bass_buf, [pb.Compressor(threshold_db=-10, ratio=2.5, attack_ms=8, release_ms=120)])
snare_p = FX.reverb(snare_buf, wet=0.18, rt60=0.9, predelay=0.008, hp=400)
snare_p = FX.pbfx(snare_p, [pb.HighpassFilter(160), pb.PeakFilter(cutoff_frequency_hz=5000, gain_db=2, q=0.7)])
hats_p = FX.reverb(hats_buf, wet=0.08, rt60=0.6, hp=4000)
perc_p = FX.reverb(perc_buf, wet=0.3, rt60=1.2)

intro_lp = automation(song, [(0, 650), (6, 2500), (7.75, 9000), (8, 20000), (92, 20000), (96, 900), (100, 500)])
bell_p = FX.sweep_filter(bell_buf, intro_lp)
bell_p = FX.pbfx(bell_p, [pb.HighpassFilter(220), pb.Chorus(rate_hz=0.4, depth=0.15, mix=0.25),
                          pb.PeakFilter(cutoff_frequency_hz=2800, gain_db=1.5, q=0.8)])
bell_p = FX.pingpong(bell_p, 0.75 * song.beat, fb=0.38, wet=0.22, lp=4000)
bell_p = FX.reverb(bell_p, wet=0.38, rt60=2.8, predelay=0.03)
bell_p *= automation(song, [(0, 0.55), (7.9, 1.0), (96, 1.0), (100, 0.2)])

gtr_p = FX.pbfx(gtr_buf, [pb.HighpassFilter(140), pb.LowShelfFilter(300, -2.0),
                          pb.Chorus(rate_hz=0.7, depth=0.2, mix=0.35),
                          pb.Compressor(threshold_db=-18, ratio=2.5, attack_ms=10, release_ms=120)])
gtr_p = FX.pingpong(gtr_p, song.beat, fb=0.3, wet=0.14, lp=3500)
gtr_p = FX.reverb(gtr_p, wet=0.3, rt60=2.0)
gtr_p = FX.sweep_filter(gtr_p, automation(song, [(0, 20000), (92, 20000), (96, 1200)]))
gtr_p *= duck_lt * automation(song, [(0, 0.9), (8, 0.8), (24, 1.0), (40, 0.8), (56, 1.0), (72, 0.8), (88, 0.9)])
gtr_p = FX.width(gtr_p, 1.3)

pno_p = FX.pbfx(pno_buf, [pb.HighpassFilter(110), pb.LowpassFilter(5200),
                          pb.Compressor(threshold_db=-20, ratio=2, attack_ms=20, release_ms=200)])
pno_p = FX.reverb(pno_p, wet=0.4, rt60=2.6, predelay=0.02)

pad_p = FX.pbfx(pad_buf, [pb.HighpassFilter(160)])
pad_p = FX.reverb(pad_p, wet=0.35, rt60=3.0)
pad_p = FX.width(pad_p, 1.5) * duck_pad * automation(
    song, [(0, 0.0), (2, 0.8), (8, 1.0), (24, 0.75), (40, 1.0), (56, 0.75), (72, 1.1), (88, 1.0), (96, 0.9), (100, 0.0)])

str_p = FX.pbfx(str_buf, [pb.HighpassFilter(120), pb.LowpassFilter(7000)])
str_p = FX.reverb(str_p, wet=0.35, rt60=3.0) * duck_lt

cho_p = FX.pbfx(cho_buf, [pb.HighpassFilter(220), pb.LowpassFilter(6000)])
cho_p = FX.reverb(cho_p, wet=0.8, rt60=4.0, predelay=0.04)
atm_p = atm * automation(song, [(0, 0.0), (1, 1.0), (8, 0.45), (24, 0.6), (40, 0.45), (56, 0.6), (72, 0.45),
                                (88, 0.9), (98, 0.8), (101, 0.0)])
cho_p = (cho_p * automation(song, [(0, 0.0), (2, 1.0), (8, 0.8), (24, 0.6), (40, 0.8), (56, 0.6), (72, 1.0),
                                   (88, 0.9), (97, 0.7), (100.5, 0.0)]) * duck_pad)
fx_p = FX.reverb(fx_buf, wet=0.3, rt60=2.5)

stems = {
    "01_Kick": kick_p, "02_808": bass_p, "03_Snare_Clap": snare_p, "04_HiHats": hats_p,
    "05_Perc": perc_p, "06_Bell_Lead": bell_p, "07_Guitar": gtr_p, "08_Piano": pno_p,
    "09_Pad": pad_p, "10_Strings": str_p, "11_Choir": cho_p, "12_Atmosphere": atm_p, "13_FX": fx_p,
}
TARGETS = {  # RMS dBFS over reference region
    "01_Kick": -17.5, "02_808": -16.0, "03_Snare_Clap": -21.0, "04_HiHats": -30.0, "05_Perc": -39.0,
    "06_Bell_Lead": -22.5, "07_Guitar": -25.0, "08_Piano": -28.5, "09_Pad": -30.0,
    "10_Strings": -27.0, "11_Choir": -33.0, "12_Atmosphere": -42.0, "13_FX": -33.0,
}
REF = {"10_Strings": (72, 88), "12_Atmosphere": (8, 24), "13_FX": (0, 100)}
balanced = {}
for k, x in stems.items():
    balanced.update(MX.balance({k: x}, song, REF.get(k, (8, 24)), TARGETS))

mix = sum(balanced.values())
peak = np.max(np.abs(mix))
headroom = db(-6) / peak  # stems leave 6 dB headroom
for k in balanced:
    balanced[k] *= headroom
mix *= headroom

print("mastering...")
mastered, lufs = MX.master(mix, target_lufs=-10.0, ceiling_db=-1.0)
print(f"integrated loudness: {lufs:.2f} LUFS")

os.makedirs(os.path.join(OUT, "stems"), exist_ok=True)
MX.write_wav(os.path.join(OUT, f"{NAME}_140bpm_Fmin_MASTER.wav"), mastered)
MX.write_mp3(os.path.join(OUT, f"{NAME}_140bpm_Fmin_MASTER.wav"), os.path.join(OUT, f"{NAME}_140bpm_Fmin_preview.mp3"))
for k, x in balanced.items():
    MX.write_wav(os.path.join(OUT, "stems", f"{NAME}_{k}.wav"), x)
    MX.write_wav(os.path.join(OUT, "stems_flac", f"{NAME}_{k}.flac"), x)
MX.write_multitrack_midi([T[k] for k in ["bell", "bell_low", "guitar", "piano", "pad", "strings", "choir", "808",
                                         "kick", "snare", "hats", "perc"]],
                         song, os.path.join(OUT, f"{NAME}_140bpm_Fmin.mid"))

meta = {
    "title": NAME, "bpm": BPM, "key": KEY, "bars": BARS,
    "duration": f"{int(song.length // 60)}:{song.length % 60:04.1f}",
    "loudness_lufs": round(lufs, 2),
    "sections": [{"name": n, "bars": f"{a + 1}-{b}", "start": song.stamp(a), "end": song.stamp(b)} for n, a, b in SECTIONS],
    "progression": "Fm9 | Dbmaj7 | Bbm9 | C7(b9)  (2 bars each, 8-bar loop)",
}
with open(os.path.join(OUT, f"{NAME}_info.json"), "w") as f:
    json.dump(meta, f, indent=2)
print(json.dumps(meta, indent=2))
