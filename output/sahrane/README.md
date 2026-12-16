# SAHRANE — Moroccan melodic trap (oud · ney · darbuka)

Original beat in the style of the reference snippet (tempo, key and mood matched; melody, chords and sounds are new).

| | |
|---|---|
| **BPM** | 125 |
| **Key** | C minor, with G Hijaz (B natural) on the V chord |
| **Progression** | Cm → Ab → Bb → G7(b9), 2 bars each |
| **Length** | 3:08 (96 bars + tail) |
| **Master** | 24-bit WAV, −10.1 LUFS, −1.0 dBTP |
| **Lyrics** | [`SAHRANE_lyrics.md`](SAHRANE_lyrics.md): full original song in Darija/French/English |

| Section | Bars | Time | What happens |
|---|---|---|---|
| Intro | 1–8 | 0:00 – 0:15.4 | Ney solo over pad and choir, darbuka enters bar 5, oud teaser, riser |
| Hook 1 | 9–24 | 0:15.4 – 0:46.1 | Oud hook with risha tremolo, 3+3+2 808 bounce, claps on 2 & 4, maqsum darbuka, hats |
| Verse 1 | 25–40 | 0:46.1 – 1:16.8 | Oud answers only, 808 drop at bar 32, full stop at bar 40 |
| Hook 2 | 41–56 | 1:16.8 – 1:47.5 | Hook returns |
| Verse 2 | 57–72 | 1:47.5 – 2:18.2 | Darbuka + oud only for 4 bars, 808 slides back in at bar 61, low ney from bar 65 |
| Final Hook | 73–88 | 2:18.2 – 2:49.0 | Adds ney, strings and fuller choir |
| Outro | 89–96 | 2:49.0 – 3:08 | Oud + ney + light darbuka, the filter closes |

Stems (12): Kick · 808 · Clap/Snare · HiHats · Darbuka · Oud Lead · Ney · Pad · Strings · Choir · Atmosphere · FX
Sound sources: oud (Karplus-Strong string model), darbuka, drums, 808, pad and FX are synthesised. Ney, strings and choir come from the FluidR3 GM soundfont, with the GM shakuhachi standing in for the ney.
Regenerate: `python3 beats/sahrane.py` · FLAC → WAV: `tools/flac_to_wav.sh output/sahrane`
