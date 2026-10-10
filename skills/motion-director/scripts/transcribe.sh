#!/bin/zsh
# transcribe.sh <video> <work_dir>  -> words.csv (word-level timestamps), kept local
in="$1"; d="$2"
ffmpeg -nostdin -hide_banner -loglevel error -y -i "$in" -ar 16000 -ac 1 "$d/audio16k.wav" && \
whisper-cli -m ~/.whisper-models/ggml-medium.en.bin -f "$d/audio16k.wav" -ml 1 -sow -ocsv -of "$d/words" -np >/dev/null 2>&1
echo "$d: $(($(wc -l < $d/words.csv)-1)) words"
