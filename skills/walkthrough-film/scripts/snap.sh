#!/bin/bash
# snap.sh FRACTION [line ids…]: rebuild, then readable sheets of each line at that point in it
set -euo pipefail
cd "$(dirname "$0")"; python3 film.py; F=${1:-0.9}; shift || true
AT=$(python3 -c "
import json,sys; t=json.load(open('timing.json'))['lines']; ids=sys.argv[2:] or list(t)
print(','.join(str(round(t[i][0]+t[i][1]*float(sys.argv[1]),2)) for i in ids))" "$F" "$@")
bash ./hf.sh snapshot --at "$AT" >/dev/null 2>&1
D=$(ls -td .hyperframes/artifacts/snapshots/*/ | head -1); O=.hyperframes/sheets; rm -rf "$O"; mkdir -p "$O"; i=0
for f in $(ls "$D" | grep '^frame-.*png$' | sort -V); do ffmpeg -nostdin -v error -y -i "$D$f" -vf scale=800:-1 "$O/f$(printf %03d $i).png"; i=$((i+1)); done
ffmpeg -nostdin -v error -y -framerate 1 -i "$O/f%03d.png" -vf "tile=3x4:padding=8:color=red" "$O/sheet%d.png"; rm "$O"/f*.png; ls "$PWD/$O"/*
