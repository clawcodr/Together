#!/bin/bash
# Renders every beat to $1 (frames dir). Resumable: skips frames that already exist.
# usage: ./render_all.sh frames 540 10 [first_beat]
OUT=$(realpath -m ${1:-frames}); RES=${2:-540}; SAMPLES=${3:-10}; FIRST=${4:-0}
mkdir -p "$OUT"
cd "$(dirname "$0")"
N=$(python3 -c "from beats import BEATS; print(len(BEATS))")
# the news cutaway shows a frame from the edge-of-space beat on its studio screen
NF=$(python3 -c "from beats import BEATS,FPS; b=[x for x in BEATS if x['shot']=='reveal_space'][0]; print(f'{round(b[\"start\"]*FPS)+40:05d}')")
export NEWS_IMG="$OUT/$NF.png"
for i in $(seq $FIRST $((N-1))); do
  echo "beat $i $(date +%T)"
  python3 scene.py --beat $i --out "$OUT" --res $RES --samples $SAMPLES 2>&1 | grep -E "Error|Traceback|line [0-9]+"
done
echo ALLDONE
