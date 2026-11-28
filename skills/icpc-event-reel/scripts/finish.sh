#!/usr/bin/env bash
# Add music to the silent reel: loop or trim to the video length, 1.5 s fade-out, -14 LUFS, AAC.
# Usage: finish.sh reel_silent.mp4 music.mp3 reel_final.mp4
#        finish.sh reel_silent.mp4 none      reel_final.mp4   (no music: copy as is)
set -euo pipefail
VID="${1:?video}"; MUSIC="${2:?music file or none}"; OUT="${3:?output}"
if [ "$MUSIC" = "none" ]; then cp -- "$VID" "$OUT"; echo "DONE $OUT (no music)"; exit 0; fi
D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$VID")
FADE=$(python3 -c "print(max(0, $D - 1.5))")
ffmpeg -nostdin -y -loglevel error -i "$VID" -stream_loop -1 -i "$MUSIC" \
  -filter_complex "[1:a]atrim=0:$D,afade=t=out:st=$FADE:d=1.5,loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart "$OUT"
echo "DONE $OUT"
