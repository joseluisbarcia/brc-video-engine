#!/usr/bin/env bash
# Seamless replay: after the last frame, cross-fade into frame 0 (held), so when IG/TikTok
# loop the video the restart looks continuous. Adds ~0.15 s of silent tail (12-nov noche: antes 0,5 s + 1 s de CTA quieto).
# usage: tools/loop_end.sh in.mp4 out.mp4 [fade=0.25] [hold=0.15]
set -euo pipefail
in="$1"; out="$2"; fade="${3:-0.25}"; hold="${4:-0.15}"
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$in")
ffmpeg -nostdin -v error -y -i "$in" -filter_complex "
  [0:v]split[a][b];
  [b]trim=end_frame=1,setpts=PTS-STARTPTS,tpad=stop_mode=clone:stop_duration=$hold[head];
  [a]tpad=stop_mode=clone:stop_duration=$fade[main];
  [main][head]xfade=transition=fade:duration=$fade:offset=$d[v];
  [0:a]apad[aa]" -map "[v]" -map "[aa]" -t "$(python3 -c "print($d + $hold)")" -c:v libx264 -crf 16 -preset veryfast -pix_fmt yuv420p -c:a aac -b:a 192k "$out"
