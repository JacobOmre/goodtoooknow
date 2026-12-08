#!/usr/bin/env bash
# One-time setup per session: Python packages + DM Serif Text / DM Sans (Google Fonts, from GitHub).
set -e
python3 -c "import PIL, numpy, soundfile" 2>/dev/null || pip install -q --break-system-packages pillow numpy soundfile
# optional, only for the experimental scripts/layers.py: pip install --break-system-packages "rembg[cpu]" scipy opencv-python-headless
F=${MOMSAME_FONTS:-$HOME/.cache/momsame/fonts}; mkdir -p "$F"
G=https://raw.githubusercontent.com/google/fonts/main/ofl
[ -s "$F/DMSerifText-Regular.ttf" ] || curl -sSL -o "$F/DMSerifText-Regular.ttf" "$G/dmseriftext/DMSerifText-Regular.ttf"
[ -s "$F/DMSerifText-Italic.ttf" ]  || curl -sSL -o "$F/DMSerifText-Italic.ttf"  "$G/dmseriftext/DMSerifText-Italic.ttf"
[ -s "$F/DMSans.ttf" ]              || curl -sSL -o "$F/DMSans.ttf"              "$G/dmsans/DMSans%5Bopsz,wght%5D.ttf"
which ffmpeg >/dev/null || { echo "ffmpeg missing"; exit 1; }
echo "momsame kit ready ($F)"
