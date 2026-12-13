#!/bin/sh
set -eu

out=out/ffmpeg
mkdir -p "$out"
ffmpeg -hide_banner -loglevel error -y     -f lavfi -i 'testsrc2=size=160x120:rate=10:duration=2'     -c:v ffv1 "$out/input.mkv"
ffmpeg -hide_banner -loglevel error -y -i "$out/input.mkv"     -vf 'scale=80:60,fps=5' -filter_threads 1 -c:v ffv1 "$out/filtered.mkv"
ffmpeg -hide_banner -loglevel error -y -i "$out/filtered.mkv"     -frames:v 1 -threads 1 "$out/frame.png"
ffprobe -v error -select_streams v:0 -count_frames     -show_entries stream=codec_name,width,height,r_frame_rate,time_base,nb_read_frames     -of json "$out/filtered.mkv" > "$out/filtered.json"
cat "$out/filtered.json"
