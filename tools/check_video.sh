#!/usr/bin/env bash
# Перевірка готового Reels: 1080x1920, 30 fps, наявність аудіодоріжки.
# Використання: tools/check_video.sh output/file.mp4
set -euo pipefail
f="$1"
v=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate -of csv=p=0 "$f")
a=$(ffprobe -v error -select_streams a -show_entries stream=codec_name -of csv=p=0 "$f")
echo "video: $v"; echo "audio: ${a:-НЕМАЄ}"
[[ "$v" == "1080,1920,30/1" ]] || { echo "ПОМИЛКА: формат не 1080x1920@30"; exit 1; }
[[ -n "$a" ]] || { echo "ПОМИЛКА: немає аудіодоріжки"; exit 1; }
# Кирилиця: витягнути кадр для візуальної перевірки (немає «квадратиків»)
ffmpeg -v error -y -ss 2 -i "$f" -frames:v 1 "${f%.mp4}_check.png" && echo "кадр для перевірки: ${f%.mp4}_check.png"
echo OK
