# Rap-song — instrumental production

Original trap instrumentals generated with code (Python synthesis + FluidSynth + convolution mixing/mastering).

| Beat | Style | BPM | Key | Status |
|---|---|---|---|---|
| [MIDNIGHT](output/midnight/README.md) | Dark, luxurious, hypnotic trap | 140 | F minor | v1 ready for review |
| [SAHRANE](output/sahrane/README.md) | Moroccan melodic trap (oud, ney, darbuka) + full lyrics | 125 | C minor | v1 ready for review |
| MAZAL | Moroccan-influenced melodic trap | – | – | next |
| NO CEILING | Ambitious, energetic trap | – | – | planned |

## Layout
- `beatlab/`: production engine: drum/808/bell/pad synthesis (`synths.py`), reverb, delay, filters and sidechain (`fx.py`), balancing, true-peak mastering and export (`mixdown.py`)
- `beats/<name>.py`: composition and arrangement for each beat
- `output/<name>/`: master WAV, MP3 preview, MIDI, FLAC stems, song map

## Requirements
`pip install numpy scipy mido soundfile pedalboard pyloudnorm` · `apt install fluidsynth fluid-soundfont-gm ffmpeg`
