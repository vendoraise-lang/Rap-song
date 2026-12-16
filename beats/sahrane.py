"""SAHRANE — Moroccan melodic trap, oud + ney + darbuka bounce.
125 BPM, C minor with G Hijaz (Phrygian-dominant) on the V chord.

Run:  python3 beats/sahrane.py   (from the repo root)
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

NAME = "SAHRANE"
BPM = 125
KEY = "C minor (G Hijaz on the V chord)"
TAG = "125bpm_Cmin"
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "output", "sahrane")

SECTIONS = [
    ("Intro", 0, 8),
    ("Hook 1", 8, 24),
    ("Verse 1", 24, 40),
    ("Hook 2", 40, 56),
    ("Verse 2", 56, 72),
    ("Final Hook", 72, 88),
    ("Outro", 88, 96),
]
BARS = 96
song = Song(BPM, BARS, tail=4.0)
rng = np.random.default_rng(125)


def section(bar):
    for n, a, b in SECTIONS:
        if a <= bar < b:
            return n
    return "End"


def is_hook(bar):
    return "Hook" in section(bar)


# ---------------------------------------------------------------- harmony
# Cm | Ab | Bb | G7(b9)   2 bars each
CHORDS = ["Cm", "Ab", "Bb", "G7"]
ROOT808 = {"Cm": 36, "Ab": 32, "Bb": 34, "G7": 31}             # C2, Ab1, Bb1, G1
PAD = {"Cm": [48, 55, 60, 63, 67], "Ab": [44, 56, 60, 63, 67], "Bb": [46, 53, 58, 62, 65],
       "G7": [43, 55, 59, 62, 65]}
STR = {"Cm": [60, 63, 67], "Ab": [60, 63, 68], "Bb": [58, 62, 65], "G7": [59, 62, 68]}
CHOIR = {"Cm": [60, 67], "Ab": [60, 68], "Bb": [62, 65], "G7": [59, 62]}


def chord(bar):
    return CHORDS[(bar % 8) // 2]


# Oud hook: descending sequence with oriental turns; Ab-B augmented 2nd on G7.
OUD = [
    [(0, 67, 2), (2, 68, 1), (3, 67, 1), (4, 65, 2), (6, 63, 2), (8, 62, 3), (11, 63, 1), (12, 62, 2), (14, 60, 2)],
    [(0, 62, 3), (3, 63, 3), (6, 65, 2), (8, 67, 6), (14, 68, 1), (15, 67, 1)],
    [(0, 72, 2), (2, 70, 1), (3, 68, 1), (4, 67, 2), (6, 65, 2), (8, 63, 3), (11, 65, 1), (12, 63, 2), (14, 60, 2)],
    [(0, 63, 3), (3, 65, 3), (6, 67, 2), (8, 68, 6), (14, 70, 1), (15, 68, 1)],
    [(0, 74, 2), (2, 72, 1), (3, 70, 1), (4, 68, 2), (6, 67, 2), (8, 65, 3), (11, 67, 1), (12, 65, 2), (14, 62, 2)],
    [(0, 65, 3), (3, 67, 3), (6, 68, 2), (8, 70, 6), (14, 72, 1), (15, 70, 1)],
    [(0, 68, 2), (2, 71, 1), (3, 72, 1), (4, 71, 2), (6, 68, 2), (8, 67, 3), (11, 68, 1), (12, 65, 2), (14, 63, 2)],
    [(0, 62, 4), (4, 63, 2), (6, 62, 2), (8, 59, 4), (12, 62, 4)],
]
OUD_END = [(0, 62, 4), (4, 63, 2), (6, 62, 2), (8, 60, 8)]
# Ney (breathy flute) — long-note version of the hook for intro / final hook / outro
NEY = [(0, 0, 79, 6), (0, 6, 77, 2), (0, 8, 75, 8), (1, 0, 74, 12), (1, 12, 75, 4),
       (2, 0, 84, 6), (2, 6, 82, 2), (2, 8, 80, 8), (3, 0, 79, 16),
       (4, 0, 86, 6), (4, 6, 84, 2), (4, 8, 82, 8), (5, 0, 80, 12), (5, 12, 82, 4),
       (6, 0, 80, 4), (6, 4, 83, 4), (6, 8, 84, 8), (7, 0, 83, 8), (7, 8, 79, 8)]

T = {k: Track(k) for k in ["oud", "ney", "pad", "strings", "choir", "808", "kick", "clap", "hats", "darbuka"]}
T["oud"].program = 105      # GM banjo slot as placeholder name in MIDI (oud has no GM patch)
T["ney"].program = 77       # shakuhachi = closest GM patch to ney
T["strings"].program = 49
T["choir"].program = 52
T["pad"].program = 89
T["808"].program = 38
for i, k in enumerate(["oud", "ney", "pad", "strings", "choir", "808"]):
    T[k].channel = i
for k in ["kick", "clap", "hats", "darbuka"]:
    T[k].channel = 9
PAD_EV = []
FX_EVENTS = []


def H(sd=1.0):
    return float(rng.normal(0, sd))


def oud(bar0, nbars, vel=0.85, ending=False, sparse=False, octave=0):
    for b in range(nbars):
        line = OUD[b % 8]
        if ending and b == nbars - 1 and b % 8 == 7:
            line = OUD_END
        if sparse:
            if b % 2:
                continue
            line = line[:3]
        for st, p, d in line:
            v = vel * (1.0 if st in (0, 8) else 0.85) + H(0.03)
            T["oud"].add(Note((bar0 + b) * 16 + st + H(0.02), d + 0.3, p + octave, float(np.clip(v, 0.2, 1))))
            # oud tremolo (risha) on long notes
            if d >= 6 and not sparse:
                for k in range(2, d, 2):
                    T["oud"].add(Note((bar0 + b) * 16 + st + k, 1.6, p + octave, float(np.clip(v * 0.45, 0.1, 1))))


def ney(bar0, nbars, vel=0.6, octave=0):
    for b in range(0, nbars, 8):
        for bo, st, p, d in NEY:
            if b + bo < nbars:
                T["ney"].add(Note((bar0 + b + bo) * 16 + st, d - 0.2, p + octave, vel + H(0.03)))


def pad(bar0, nbars, vel=0.7):
    for b in range(0, nbars, 2):
        c = chord(bar0 + b)
        PAD_EV.append(((bar0 + b) * 16, 32, c, vel))
        for p in PAD[c]:
            T["pad"].add(Note((bar0 + b) * 16, 32, p, vel))


def strings(bar0, nbars, vel=0.6):
    for b in range(0, nbars, 2):
        for p in STR[chord(bar0 + b)]:
            T["strings"].add(Note((bar0 + b) * 16, 31.5, p, vel))


def choir(bar0, nbars, vel=0.5):
    for b in range(0, nbars, 2):
        for p in CHOIR[chord(bar0 + b)]:
            T["choir"].add(Note((bar0 + b) * 16, 31.5, p, vel))


# 808 per 2-bar block (step, dur, interval, glide) — 3+3+2 bounce
P_HOOK = [(0, 3, 0, False), (3, 5, 0, False), (8, 3, 0, False), (11, 5, 0, False),
          (16, 3, 0, False), (19, 7, 0, False), (26, 4, 0, False), (30, 2, 12, True)]
P_HOOK2 = [(0, 3, 0, False), (3, 5, 0, False), (8, 3, 0, False), (11, 5, 0, False),
           (16, 3, 0, False), (19, 5, 0, False), (24, 3, 0, False), (27, 5, -2, False)]
P_VERSE = [(0, 6, 0, False), (6, 5, 0, False), (11, 5, 0, False), (16, 10, 0, False), (26, 6, 0, False)]
P_VERSE2 = [(0, 6, 0, False), (6, 5, 0, False), (11, 5, 0, False), (16, 6, 0, False), (22, 4, 0, False),
            (26, 3, 0, False), (29, 3, 7, True)]


def bass_and_kick(bar0, nbars, patterns):
    prev_slide = False
    for i, b in enumerate(range(0, nbars, 2)):
        pat = patterns[i % len(patterns)]
        r = ROOT808[chord(bar0 + b)]
        for k, (st, d, iv, gl) in enumerate(pat):
            glide = gl or (k == 0 and prev_slide)
            T["808"].add(Note((bar0 + b) * 16 + st, d, r + iv, 0.95, glide=glide))
            if not gl:
                T["kick"].add(Note((bar0 + b) * 16 + st, 1, 36, 1.0 if st % 8 == 0 else 0.85))
        prev_slide = pat[-1][3]


def claps(bar0, nbars, fills=True):
    for b in range(nbars):
        bar = bar0 + b
        for st in (4, 12):
            T["clap"].add(Note(bar * 16 + st, 2, 39, 1.0 if st == 12 else 0.92))
        if fills and bar % 8 == 7:
            T["clap"].add(Note(bar * 16 + 14, 1, 39, 0.5))
            T["clap"].add(Note(bar * 16 + 15, 1, 39, 0.65))


# Maqsum-based darbuka: D . T . . . T . D . . . T . . .  + ghost "ka" strokes
DARB = [(0, "doum", 1.0), (2, "tak", 0.75), (6, "tak", 0.85), (8, "doum", 0.9), (12, "tak", 0.9)]
DARB_GHOST = [(5, "ka", 0.5), (9, "ka", 0.45), (11, "ka", 0.5), (14, "ka", 0.55), (15, "ka", 0.4)]
DOUM, TAK, KA = 64, 63, 62  # MIDI notes (GM conga slots) for darbuka strokes


def darbuka(bar0, nbars, ghosts=True, vel=1.0):
    for b in range(nbars):
        bar = bar0 + b
        hits = DARB + (DARB_GHOST if ghosts else [])
        for st, kind, v in hits:
            if ghosts and bar % 4 == 3 and st >= 12:
                continue
            T["darbuka"].add(Note(bar * 16 + st, 1, {"doum": DOUM, "tak": TAK, "ka": KA}[kind],
                                  float(np.clip(v * vel + H(0.05), 0.1, 1))))
        if ghosts and bar % 4 == 3:   # tak roll into next bar
            for k in range(6):
                T["darbuka"].add(Note(bar * 16 + 12 + k * 4 / 6, 1, TAK if k % 2 == 0 else KA, 0.45 + 0.08 * k))


def hats(bar0, nbars, busy=True, vel=1.0):
    for b in range(nbars):
        bar = bar0 + b
        ev = {s: (0.8 if s % 4 == 0 else 0.6, 1.0) for s in range(0, 16, 2)}
        v = bar % 4
        roll = None
        if busy:
            if v == 1:
                ev[7] = (0.4, 1.0)
                ev[15] = (0.42, 1.0)
            elif v == 3:
                roll = (12, "trip") if rng.integers(0, 2) else (8, "32")
        elif v == 3 and rng.integers(0, 2):
            roll = (12, "trip")
        if roll:
            s0, kind = roll
            for s in list(ev):
                if s0 <= s < s0 + 4:
                    ev.pop(s)
            hits = {"trip": 6, "32": 8}[kind]
            for h in range(hits):
                fr = h / hits
                ev[s0 + 4 * fr] = (0.35 + 0.45 * fr, 0.95 + 0.25 * fr)
        for s, (vv, tone) in sorted(ev.items()):
            T["hats"].add(Note(bar * 16 + s, 0.5, 42, float(np.clip(vv * vel + H(0.04), 0.1, 1)), tone=tone))
        if busy and v == 0:
            T["hats"].add(Note(bar * 16 + 10, 2, 46, 0.45 * vel))


# ============================================================ ARRANGEMENT
# Intro: ney solo over pad + atmosphere, darbuka from bar 4, oud teaser bar 6
ney(0, 8, vel=0.62)
pad(0, 8, 0.55)
choir(0, 8, 0.4)
darbuka(4, 4, ghosts=False, vel=0.75)
oud(6, 2, vel=0.6, sparse=True)
FX_EVENTS += [("riser", 6 * 16, 2), ("revcrash", 7 * 16, 1), ("impact", 8 * 16, None)]

for h0, final in [(8, False), (40, False), (72, True)]:
    oud(h0, 16, vel=0.9, ending=True)
    if final:
        ney(h0, 16, vel=0.5, octave=0)
        strings(h0, 16, 0.65)
    pad(h0, 16, 0.7)
    choir(h0, 16, 0.45 if not final else 0.6)
    bass_and_kick(h0, 16, [P_HOOK, P_HOOK2])
    claps(h0, 16)
    darbuka(h0, 16)
    hats(h0, 16, busy=True)

# Verse 1 — oud answers only, room for the voice
oud(24, 16, vel=0.7, sparse=True)
pad(24, 16, 0.6)
choir(24, 16, 0.35)
bass_and_kick(24, 16, [P_VERSE, P_VERSE2])
claps(24, 16)
darbuka(24, 16, vel=0.8)
hats(24, 16, busy=False)
FX_EVENTS += [("crash", 24 * 16, 0.6), ("revcrash", 23 * 16 + 8, 0.5)]

# Verse 2 — first 4 bars: darbuka + oud + pad only, then the beat drops back in
oud(56, 16, vel=0.7, sparse=True)
pad(56, 16, 0.6)
choir(56, 16, 0.35)
darbuka(56, 16, vel=0.85)
bass_and_kick(60, 12, [P_VERSE, P_VERSE2])
T["808"].add(Note(59 * 16 + 12, 4, ROOT808["G7"] + 12, 0.8))
for n in T["808"].notes:
    if n.step == 60 * 16:
        n.glide = True
claps(60, 12)
hats(58, 2, busy=False, vel=0.6)
hats(60, 12, busy=False)
ney(64, 8, vel=0.4, octave=-12)
FX_EVENTS += [("crash", 56 * 16, 0.6), ("crash", 60 * 16, 0.8), ("revcrash", 55 * 16, 1)]
FX_EVENTS += [("riser", 38 * 16, 2), ("revcrash", 39 * 16, 1), ("impact", 40 * 16, None),
              ("riser", 70 * 16, 2), ("revcrash", 71 * 16, 1), ("impact", 72 * 16, None),
              ("crash", 88 * 16, 0.7)]

# Outro: oud + ney, darbuka only, then final chord
oud(88, 8, vel=0.75, ending=True)
ney(88, 8, vel=0.5, octave=12)
pad(88, 8, 0.6)
choir(88, 8, 0.45)
darbuka(88, 4, ghosts=False, vel=0.7)

BREAKS = [
    (23 * 16 + 8, 24 * 16, {"kick", "808", "clap", "hats", "darbuka"}),
    (31 * 16 + 8, 32 * 16, {"kick", "808"}),
    (39 * 16 + 8, 40 * 16, {"kick", "808", "clap", "hats", "darbuka"}),
    (47 * 16 + 12, 48 * 16, {"kick", "808"}),
    (55 * 16 + 12, 56 * 16, {"kick", "808", "clap", "hats", "darbuka"}),
    (63 * 16 + 8, 64 * 16, {"kick", "808"}),
    (71 * 16 + 4, 72 * 16, {"kick", "808", "clap", "hats", "darbuka", "oud"}),
    (79 * 16 + 12, 80 * 16, {"kick", "808"}),
]
for part in ["kick", "808", "clap", "hats", "darbuka", "oud"]:
    T[part].notes = [n for n in T[part].notes
                     if not any(part in ps and a <= n.step < b for a, b, ps in BREAKS)]
    if part == "808":
        for n in T[part].notes:
            for a, b, ps in BREAKS:
                if "808" in ps and n.step < a < n.step + n.dur:
                    n.dur = a - n.step


# ================================================================ RENDER
def render_hits(track, fn, pan_fn=lambda n: 0.0, choke=False):
    buf = song.zeros()
    notes = sorted(track.notes, key=lambda n: n.step)
    for i, n in enumerate(notes):
        x = fn(n)
        if choke and n.pitch == 46:
            nxt = [m for m in notes[i + 1:] if m.pitch == 42]
            if nxt:
                L = int((nxt[0].step - n.step) * song.step * song.sr)
                x = fade(x[:L], 0, 0.004) if L < len(x) else x
        place(buf, x, song.sec(n.step), pan=pan_fn(n))
    return buf


def clap_snare(n):
    c = 0.9 * S.clap(n.vel, seed=3)
    s_ = 0.55 * S.snare(n.vel, seed=2)
    c[:len(s_)] += s_
    return c


print("rendering drums + darbuka...")
kick_buf = render_hits(T["kick"], lambda n: S.kick(n.vel, decay=0.18))
clap_buf = render_hits(T["clap"], clap_snare)
hats_buf = render_hits(T["hats"], lambda n: S.hat(n.vel, decay=0.3 if n.pitch == 46 else 0.035, tone=n.tone,
                                                  seed=4 if n.pitch == 42 else 12),
                       pan_fn=lambda n: 0.15 if n.pitch == 46 else 0.08, choke=True)
dk = {DOUM: "doum", TAK: "tak", KA: "ka"}
darb_buf = render_hits(T["darbuka"], lambda n: S.darbuka(dk[n.pitch], n.vel, seed=20 + int(n.step) % 5),
                       pan_fn=lambda n: -0.25 if n.pitch == DOUM else (-0.4 if n.pitch == TAK else -0.5))

print("rendering 808...")
bass = S.render_808(T["808"].notes, song, drive=2.4, decay=1.4)
bass_buf = np.vstack([bass, bass])

print("rendering oud...")
oud_buf = song.zeros()
for i, n in enumerate(T["oud"].notes):
    x = S.ks_pluck(n.pitch, n.dur * song.step, n.vel, t60=1.3, bright=0.5, seed=i % 17)
    place(oud_buf, x, song.sec(n.step), pan=0.05 * np.sin(i))

print("rendering pads + sampled instruments...")
pad_buf = song.zeros()
for i, (st, d, c, v) in enumerate(PAD_EV):
    place(pad_buf, S.pad_voice(PAD[c], d * song.step, v, cutoff=1000, attack=0.4, release=1.2, seed=i), song.sec(st))
ney_buf = FX.render_gm(T["ney"], song, gain=0.7)
str_buf = FX.render_gm(T["strings"], song, gain=0.6)
cho_buf = FX.render_gm(T["choir"], song, gain=0.6)

print("rendering fx...")
fx_buf = song.zeros()
for kind, st, prm in FX_EVENTS:
    t = song.sec(st)
    if kind == "riser":
        place(fx_buf, S.noise_riser(prm * song.bar, seed=st), t, gain=0.45)
    elif kind == "revcrash":
        place(fx_buf, S.reverse_crash(prm * song.bar, seed=st), t, gain=0.5)
    elif kind == "impact":
        place(fx_buf, S.impact(seed=st), t, gain=0.7)
    elif kind == "crash":
        place(fx_buf, S.crash(prm, length=2.2, seed=st), t, gain=0.45)
atm = S.atmos_noise(song, seed=33)

print("processing...")
kick_trig = [n.step for n in T["kick"].notes]
duck_pad = FX.duck_env(song, kick_trig, depth=0.45, release=0.15)
duck_lt = FX.duck_env(song, kick_trig, depth=0.18, release=0.1)

kick_p = FX.pbfx(kick_buf, [pb.Compressor(threshold_db=-8, ratio=3, attack_ms=5, release_ms=60),
                            pb.PeakFilter(cutoff_frequency_hz=3500, gain_db=2.5, q=0.8)])
bass_p = FX.pbfx(bass_buf, [pb.Compressor(threshold_db=-10, ratio=2.5, attack_ms=8, release_ms=120)])
clap_p = FX.reverb(clap_buf, wet=0.2, rt60=1.0, predelay=0.01, hp=400)
clap_p = FX.pbfx(clap_p, [pb.HighpassFilter(180)])
hats_p = FX.reverb(hats_buf, wet=0.08, rt60=0.6, hp=4000)
darb_p = FX.reverb(darb_buf, wet=0.22, rt60=1.1, predelay=0.01, hp=200)
darb_p = FX.pbfx(darb_p, [pb.Compressor(threshold_db=-14, ratio=3, attack_ms=3, release_ms=80), pb.LowpassFilter(9500)])

oud_p = FX.pbfx(oud_buf, [pb.HighpassFilter(110), pb.PeakFilter(cutoff_frequency_hz=2400, gain_db=2.0, q=0.9),
                          pb.Compressor(threshold_db=-18, ratio=3, attack_ms=2, release_ms=100),
                          pb.Limiter(threshold_db=-14, release_ms=60)])
oud_p = FX.pingpong(oud_p, 0.75 * song.beat, fb=0.3, wet=0.15, lp=3800)
oud_p = FX.reverb(oud_p, wet=0.3, rt60=2.2, predelay=0.025)
oud_p = FX.sweep_filter(oud_p, automation(song, [(0, 1500), (7.9, 6000), (8, 20000), (92, 20000), (96, 1200)]))
oud_p = FX.width(oud_p, 1.25) * duck_lt

ney_p = FX.pbfx(ney_buf, [pb.HighpassFilter(250), pb.Chorus(rate_hz=0.3, depth=0.1, mix=0.2)])
ney_p = FX.pingpong(ney_p, 0.75 * song.beat, fb=0.35, wet=0.2, lp=5000)
ney_p = FX.reverb(ney_p, wet=0.5, rt60=3.2, predelay=0.04)

pad_p = FX.pbfx(pad_buf, [pb.HighpassFilter(150)])
pad_p = FX.reverb(pad_p, wet=0.35, rt60=3.0)
pad_p = FX.width(pad_p, 1.5) * duck_pad * automation(
    song, [(0, 0.0), (2, 0.8), (8, 1.0), (24, 0.75), (40, 1.0), (56, 0.75), (72, 1.1), (88, 1.0), (94, 0.8), (97, 0.0)])
str_p = FX.reverb(FX.pbfx(str_buf, [pb.HighpassFilter(150), pb.LowpassFilter(7000)]), wet=0.35, rt60=3.0) * duck_lt
cho_p = FX.reverb(FX.pbfx(cho_buf, [pb.HighpassFilter(220), pb.LowpassFilter(6000)]), wet=0.8, rt60=4.0, predelay=0.04)
cho_p = cho_p * duck_pad * automation(song, [(0, 0.0), (2, 1.0), (8, 0.8), (24, 0.6), (40, 0.8), (56, 0.6), (72, 1.0),
                                             (88, 0.9), (95, 0.6), (97, 0.0)])
atm_p = atm * automation(song, [(0, 0.0), (1, 1.0), (8, 0.45), (24, 0.6), (40, 0.45), (56, 0.6), (72, 0.45),
                                (88, 0.9), (96, 0.7), (98, 0.0)])
fx_p = FX.reverb(fx_buf, wet=0.3, rt60=2.5)

stems = {
    "01_Kick": kick_p, "02_808": bass_p, "03_Clap_Snare": clap_p, "04_HiHats": hats_p, "05_Darbuka": darb_p,
    "06_Oud_Lead": oud_p, "07_Ney": ney_p, "08_Pad": pad_p, "09_Strings": str_p, "10_Choir": cho_p,
    "11_Atmosphere": atm_p, "12_FX": fx_p,
}
TARGETS = {
    "01_Kick": -17.5, "02_808": -16.0, "03_Clap_Snare": -21.0, "04_HiHats": -32.0, "05_Darbuka": -25.0,
    "06_Oud_Lead": -21.0, "07_Ney": -26.0, "08_Pad": -28.5, "09_Strings": -27.0, "10_Choir": -33.0,
    "11_Atmosphere": -42.0, "12_FX": -33.0,
}
REF = {"09_Strings": (72, 88), "11_Atmosphere": (8, 24), "12_FX": (0, 96), "07_Ney": (0, 8)}
balanced = {}
for k, x in stems.items():
    balanced.update(MX.balance({k: x}, song, REF.get(k, (8, 24)), TARGETS))
mix = sum(balanced.values())
headroom = db(-6) / np.max(np.abs(mix))
for k in balanced:
    balanced[k] *= headroom
mix *= headroom

print("mastering...")
mastered, lufs = MX.master(mix, target_lufs=-10.0, ceiling_db=-1.0)
print(f"integrated loudness: {lufs:.2f} LUFS")

wav = os.path.join(OUT, f"{NAME}_{TAG}_MASTER.wav")
MX.write_wav(wav, mastered)
MX.write_mp3(wav, os.path.join(OUT, f"{NAME}_{TAG}_preview.mp3"))
for k, x in balanced.items():
    MX.write_wav(os.path.join(OUT, "stems", f"{NAME}_{k}.wav"), x)
    MX.write_wav(os.path.join(OUT, "stems_flac", f"{NAME}_{k}.flac"), x)
MX.write_multitrack_midi([T[k] for k in ["oud", "ney", "pad", "strings", "choir", "808", "kick", "clap", "hats",
                                         "darbuka"]], song, os.path.join(OUT, f"{NAME}_{TAG}.mid"))
meta = {
    "title": NAME, "bpm": BPM, "key": KEY, "bars": BARS,
    "duration": f"{int(song.length // 60)}:{song.length % 60:04.1f}", "loudness_lufs": round(lufs, 2),
    "sections": [{"name": n, "bars": f"{a + 1}-{b}", "start": song.stamp(a), "end": song.stamp(b)} for n, a, b in SECTIONS],
    "progression": "Cm | Ab | Bb | G7(b9)  (2 bars each, 8-bar loop)",
}
with open(os.path.join(OUT, f"{NAME}_info.json"), "w") as f:
    json.dump(meta, f, indent=2)
print(json.dumps(meta, indent=2))
