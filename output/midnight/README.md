# MIDNIGHT — dark, luxurious, hypnotic trap

| | |
|---|---|
| **BPM** | 140 (half-time trap feel) |
| **Key** | F minor (V chord uses C Phrygian-dominant / Hijaz colour) |
| **Progression** | Fm9 → Dbmaj7 → Bbm9 → C7(b9), 2 bars each, 8-bar cycle |
| **Length** | 2:55 (100 bars + reverb tail) |
| **Master** | 44.1 kHz / 24-bit WAV, −10.1 LUFS integrated, −1.0 dBTP |
| **Stems** | 13 stems, same length, all start at 0:00, peak-summed with 6 dB headroom (no master bus) |

## Song map

| Section | Bars | Time | What happens |
|---|---|---|---|
| Intro | 1–8 | 0:00 – 0:13.7 | Bell hook behind an opening low-pass filter, felt piano, choir, pad, night-air texture. Guitar enters bar 5. Riser + reverse crash + reverse bell swell. |
| Hook 1 | 9–24 | 0:13.7 – 0:41.1 | Impact. Full beat: bell hook, guitar arps, piano chords, 808 + kick bounce, clap/snare, hats with triplet and 32nd rolls. **Drum break** on beats 3–4 of bar 24. |
| Verse 1 | 25–40 | 0:41.1 – 1:08.6 | Lead pulls out (vocal space). Guitar and a 2-note bell answer only. Sparse piano, sparser hats, ghost-808 pattern. **808 drop** in bar 32, full stop in bar 40. |
| Hook 2 | 41–56 | 1:08.6 – 1:36.0 | Same hook, new hat and roll variations. 808 drops at the end of bar 48. |
| Verse 2 | 57–72 | 1:36.0 – 2:03.4 | Switch-up: half-time guitar, **no kick/808 for 4 bars**, then an 808 dive-bomb slide in (bar 60→61). Bell answers return at bar 65. Break in bar 64, then a 3-beat full stop in bar 72. |
| Final Hook | 73–88 | 2:03.4 – 2:30.9 | Biggest section: adds a string section (descending C–Ab–F–E line), the bell doubled an octave lower, and louder choir. |
| Outro | 89–100 | 2:30.9 – 2:55 | Kick and 808 out. Bell and guitar continue, and a low-pass filter closes from bar 93. Final Fm9 chord rings at bar 97. |

Vocal tips: verses sit in the 1–3 kHz gap the lead leaves. The best punchline spots are the breaks at **0:54.0** (bar 32), **1:07.7** (bar 40), **1:48.9** (bar 64) and **2:02.1** (bar 72).

## Files

- `MIDNIGHT_140bpm_Fmin_preview.mp3`: 320 kbps preview
- `MIDNIGHT_140bpm_Fmin_MASTER.wav`: mastered instrumental (24-bit)
- `MIDNIGHT_140bpm_Fmin.mid`: multitrack MIDI (bell, bell_low, guitar, piano, pad, strings, choir, 808, kick, snare, hats, perc; drums on channel 10 with GM mapping)
- `stems_flac/`: 13 lossless stems (24-bit FLAC, bit-identical audio to WAV). Convert with `../../tools/flac_to_wav.sh output/midnight`
- `stems/` (created when rendering, not in git): the same stems as 24-bit WAV

Stems: Kick · 808 · Snare/Clap · HiHats · Perc · Bell Lead · Guitar · Piano · Pad · Strings · Choir · Atmosphere · FX

## Sound sources

- **Synthesised in Python:** kick, 808 (legato glides, saturation), snare/clap, hats/open hats, rim, crashes, FM bell lead, supersaw pad, risers, impacts, atmosphere. Reverbs are convolution reverbs with generated IRs.
- **Sampled (FluidR3 GM soundfont via FluidSynth):** nylon guitar, piano, slow strings, choir. These are good enough for writing and demos, but not premium-library quality. For a commercial release, load the MIDI into FL Studio or Ableton and swap them for better instruments (e.g. Keyscape, Spitfire, or a sampled clean guitar). The drums and 808 can stay as they are.

Regenerate everything: `python3 beats/midnight.py` (deterministic, seeded).
