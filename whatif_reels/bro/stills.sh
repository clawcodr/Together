#!/bin/bash
# quick framing check: ./stills.sh OUTDIR "beats" "fractions" [res]
OUT=$1; mkdir -p $OUT; cd "$(dirname "$0")"
for i in $2; do
  python3 scene.py --beat $i --still "$3" --out $OUT/s --res ${4:-216} --samples 3 --noblur 2>&1 | grep -E "Error|Traceback|line [0-9]+|rror:" | head -8
done
