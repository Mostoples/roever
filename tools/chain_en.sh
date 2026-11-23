#!/usr/bin/env bash
cd "$(dirname "$0")/.."
LOCK=video/.render.lock
[ -f "$LOCK" ] && { echo "rantai lain sedang jalan"; exit 1; }
echo $$ > "$LOCK"; trap 'rm -f "$LOCK"' EXIT
while [ "$(ls video/footage_light/app_warga 2>/dev/null | wc -l)" -lt 50 ]; do sleep 15; done
sleep 20
python tools/render_video.py konsep_v2_en > video/log_konsep_v2_en.txt 2>&1 &
python tools/render_video.py showreel_en > video/log_showreel_en.txt 2>&1
wait
python tools/render_video.py usecase_en > video/log_usecase_en.txt 2>&1 &
python tools/render_video.py ad_en > video/log_ad_en.txt 2>&1
wait
python tools/render_video.py profile_en > video/log_profile_en.txt 2>&1
echo EN_DONE > video/chain_en_done.txt
