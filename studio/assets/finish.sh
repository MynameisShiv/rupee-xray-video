#!/bin/bash
# usage: bash finish.sh "Rupee X-Ray 003 Topic.mp4"
set -e
[ -f voice.wav ] || { echo "No voice.wav: run voice.py first"; exit 1; }
python3 audio.py; python3 render.py full
ffmpeg -y -loglevel error -i picture.mp4 -i voice.wav -i music.wav -filter_complex "[1:a]aresample=48000,asplit[v][k];[2:a]aresample=48000,volume=0.35[m];[m][k]sidechaincompress=threshold=0.03:ratio=6:release=300[d];[v][d]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5,aresample=48000[a]" -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart t.mp4
mv t.mp4 "$1"
