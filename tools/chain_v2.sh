#!/usr/bin/env bash
cd "$(dirname "$0")/.."
B="/c/Program Files/Blender Foundation/Blender 5.2/blender.exe"
"$B" -b --factory-startup -P blender/roever_v2.py -- renders/v2 canal fly_canal > renders/v2/log_anim3.txt 2>&1
echo ALLDONE > renders/v2/anim_done.txt
python tools/render_video.py konsep_v2 > video/log_konsep_v2.txt 2>&1
python tools/render_video.py ad > video/log_ad.txt 2>&1 &
python tools/render_video.py showreel > video/log_showreel.txt 2>&1
wait
python tools/render_video.py usecase > video/log_usecase.txt 2>&1 &
python tools/render_video.py profile > video/log_profile.txt 2>&1
wait
echo CHAIN_DONE > video/chain_done.txt
