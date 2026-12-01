#!/usr/bin/env bash
# Convert a beat's lossless FLAC stems back to 24-bit WAV.
# Usage: tools/flac_to_wav.sh output/midnight
set -euo pipefail
dir="${1:?beat output folder}"
mkdir -p "$dir/stems"
for f in "$dir"/stems_flac/*.flac; do
  ffmpeg -loglevel error -y -i "$f" -c:a pcm_s24le "$dir/stems/$(basename "${f%.flac}").wav"
done
echo "WAV stems written to $dir/stems"
