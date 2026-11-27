#!/usr/bin/env bash
# Завантажує Montserrat (SemiBold/Bold) і Playfair Display Italic (повні TTF з кирилицею) з Google Fonts у fonts/
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p fonts
dl() { u=$(curl -s "https://fonts.googleapis.com/css2?family=$1" | grep -o 'https://[^)]*\.ttf' | head -1); curl -s "$u" -o "fonts/$2"; }
dl "Montserrat:wght@600" Montserrat-SemiBold.ttf
dl "Montserrat:wght@700" Montserrat-Bold.ttf
dl "Playfair+Display:ital,wght@1,400" PlayfairDisplay-Italic.ttf
dl "Playfair+Display:ital,wght@1,700" PlayfairDisplay-BoldItalic.ttf
ls -la fonts
