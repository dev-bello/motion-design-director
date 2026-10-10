#!/bin/zsh
# analyze.sh <video> <out_dir> [overview_fps]
# ffmpeg-only first pass over a reference video:
#   probe.txt      - duration, size, frame rate, streams
#   cuts.txt       - detected hard cuts (seconds, score)
#   motion.csv     - per-frame motion energy: mean abs difference vs previous frame (0-255 luma)
#   audio.csv      - audio RMS level (dB) every ~33ms, if the file has audio
#   sheet_XX.jpg   - overview contact sheets, 6 cols x 5 rows, row-major, at overview_fps
set -e
in="$1"; out="$2"; ofps="${3:-4}"
mkdir -p "$out"

ffprobe -v error -show_entries format=duration:stream=index,codec_type,codec_name,width,height,r_frame_rate,sample_rate \
  -of default=nw=1 "$in" > "$out/probe.txt"

# Hard cuts
ffmpeg -hide_banner -nostats -i "$in" -vf "scdet=threshold=12" -an -f null - 2>&1 \
  | grep -o "lavfi.scd.score: [0-9.]*, lavfi.scd.time: [0-9.]*" \
  | awk -F'[:,] *' '{print $4, $2}' > "$out/cuts.txt" || true

# Motion energy per frame
ffmpeg -hide_banner -nostats -i "$in" -an \
  -vf "scale=320:-2,format=gray,tblend=all_mode=difference,signalstats,metadata=print:key=lavfi.signalstats.YAVG:file=-" \
  -f null - 2>/dev/null \
  | awk '/pts_time/{match($0,/pts_time:[0-9.]+/); t=substr($0,RSTART+9,RLENGTH-9)} /YAVG/{split($0,a,"="); print t "," a[2]}' \
  > "$out/motion.csv"

# Audio envelope
if grep -q "codec_type=audio" "$out/probe.txt"; then
  ffmpeg -hide_banner -nostats -i "$in" -vn \
    -af "aresample=44100,asetnsamples=1470,astats=metadata=1:reset=1,ametadata=print:key=lavfi.astats.Overall.RMS_level:file=-" \
    -f null - 2>/dev/null \
    | awk '/pts_time/{match($0,/pts_time:[0-9.]+/); t=substr($0,RSTART+9,RLENGTH-9)} /RMS_level/{split($0,a,"="); print t "," a[2]}' \
    > "$out/audio.csv"
fi

# Overview contact sheets (frame k of sheet s is at time (s*30 + k) / ofps)
ffmpeg -hide_banner -loglevel error -i "$in" -an \
  -vf "fps=$ofps,scale=320:320:force_original_aspect_ratio=decrease,pad=320:320:(ow-iw)/2:(oh-ih)/2:color=0x808080,tile=6x5:padding=4:color=white" \
  -q:v 3 "$out/sheet_%02d.jpg"

echo "done: $out"; ls "$out"
