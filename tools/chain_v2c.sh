#!/usr/bin/env bash
cd "$(dirname "$0")/.."
LOCK=video/.render.lock
[ -f "$LOCK" ] && { echo "rantai lain sedang jalan"; exit 1; }
echo $$ > "$LOCK"; trap 'rm -f "$LOCK"' EXIT
python tools/render_video.py konsep_v2 > video/log_konsep_v2.txt 2>&1 &
python tools/render_video.py usecase > video/log_usecase.txt 2>&1
wait
python tools/render_video.py profile > video/log_profile.txt 2>&1
echo CHAIN_DONE > video/chain_done.txt
