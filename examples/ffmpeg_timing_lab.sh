#!/bin/sh
set -eu

out=out/ffmpeg-timing
mkdir -p "$out"

# Force a repeatable I/P/B pattern and include audio for the clipping step.
ffmpeg -hide_banner -loglevel error -y     -f lavfi -i 'testsrc2=size=160x120:rate=12:duration=2'     -f lavfi -i 'sine=frequency=440:sample_rate=48000:duration=2'     -c:v libx264 -threads 1 -g 12 -bf 2 -x264-params 'b-adapt=0:scenecut=0'     -c:a aac "$out/source.mp4"

ffprobe -v error -select_streams v:0 -show_packets     -show_entries packet=pts_time,dts_time -of csv "$out/source.mp4" > "$out/packets.csv"
ffprobe -v error -select_streams v:0 -show_frames     -show_entries frame=best_effort_timestamp_time,pict_type -of csv "$out/source.mp4" > "$out/frames.csv"

# Cut one second from the source and reset both streams to the clip timeline.
ffmpeg -hide_banner -loglevel error -y -ss 0.5 -i "$out/source.mp4" -t 1     -map 0:v:0 -map '0:a:0?' -vf fps=4 -c:v libx264 -threads 1 -c:a aac "$out/clip.mp4"
ffprobe -v error -count_frames     -show_entries stream=codec_type,start_time,duration,r_frame_rate,nb_read_frames     -of json "$out/clip.mp4" > "$out/streams.json"
cat "$out/streams.json"
