#!/bin/zsh
# strip.sh <video> <start_s> <end_s> <out.jpg> [cols] [crop] [step]   every <step>-th native frame (default 1) in range, tiled row-major
in="$1"; ss="$2"; to="$3"; out="$4"; cols="${5:-6}"; crop="${6:-iw:ih:0:0}"; step="${7:-1}"
n=$(python3 -c "import math,subprocess;r=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate','-of','csv=p=0','$in']).decode().strip().split('/');f=float(r[0])/float(r[1]);print(math.ceil(($to-$ss)*f/$step))")
rows=$(( (n + cols - 1) / cols ))
ffmpeg -hide_banner -loglevel error -y -ss "$ss" -to "$to" -i "$in" -an -vf "select=not(mod(n\\,$step)),crop=$crop,scale=360:-2,tile=${cols}x${rows}:padding=3:color=white" -frames:v 1 -q:v 3 "$out"
echo "$out: $n frames (step $step), ${cols}x${rows}"
