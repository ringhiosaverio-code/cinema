#!/usr/bin/env bash
# Assemble the episode video: frames + offline audio mix per scene (captured by tools/capture-scene.cjs) -> one MP4.
# usage: tools/build_video.sh <capture-dir> <out.mp4>
set -e
D=$1; OUT=$2; T=$(mktemp -d)
ORDER="ep01-panoramica ep01-vetrata ep01-parata ep01-casa ep01-arena ep01-cambiati ep01-dispersi pilot ep01-consiglio ep01-stanza"
: > "$T/list.txt"
for s in $ORDER; do
  ffmpeg -v error -y -framerate 24 -i "$D/$s/f%05d.jpg" -f f32le -ar 44100 -ac 1 -i "$D/$s/l.f32" -f f32le -ar 44100 -ac 1 -i "$D/$s/r.f32" \
    -filter_complex "[0:v]scale=1280:720,format=yuv420p[v];[1:a][2:a]amerge=inputs=2[a]" -map "[v]" -map "[a]" \
    -c:v libx264 -preset medium -crf 24 -r 24 -c:a aac -b:a 160k -ar 44100 -shortest "$T/$s.mp4"
  echo "file '$T/$s.mp4'" >> "$T/list.txt"
done
ffmpeg -v error -y -f concat -safe 0 -i "$T/list.txt" -c:v copy -af "loudnorm=I=-15:TP=-1.2:LRA=9" -c:a aac -b:a 192k -ar 44100 -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -of default=nw=1 "$OUT"
