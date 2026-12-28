#!/bin/sh
# amz_mix.sh EP : mix + loudness to about -15.5 LUFS + m4a
python3 tools/mix_long.py $1 | tail -1
ffmpeg -v error -y -i $1/audio_mix.wav -af "volume=5dB,alimiter=limit=0.85:level=false:attack=4:release=80" -c:a aac -b:a 256k $1/audio_ch1.m4a
ffmpeg -hide_banner -i $1/audio_ch1.m4a -af loudnorm=print_format=summary -f null - 2>&1 | grep "Input [IT]"
