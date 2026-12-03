#!/bin/bash
# Renders every beat to $1 (frames dir). Resumable: skips frames that already exist.
OUT=${1:-frames}; RES=${2:-720}; SAMPLES=${3:-12}
mkdir -p "$OUT"
cd "$(dirname "$0")"
N=$(python3 -c "from beats import BEATS; print(len(BEATS))")
for i in $(seq 0 $((N-1))); do
  echo "beat $i $(date +%T)"
  python3 scene.py --beat $i --out "$OUT" --res $RES --samples $SAMPLES 2>&1 | grep -E "Error|Traceback" 
done
echo ALLDONE
