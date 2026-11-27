 README.md

## Reels «Почніть рахувати свій бізнес» (@alyonatsymmer)

- `reels_alyonatsymmer.mp4` — готовий ролик 1080x1920, 30 fps, 18 с, H.264 + AAC.
- `reels/generate_reels.py` — генерує фон, картки, іконки, анімацію та SFX (Pillow, numpy, scipy, ffmpeg).
- `reels/verify_reels.py` — перевіряє параметри відео, аудіо, безпечні зони та читабельність.
- `reels/fonts/` — Montserrat і Playfair Display з Google Fonts (ліцензія OFL).

```bash
pip install pillow numpy scipy fonttools
python3 reels/generate_reels.py && python3 reels/verify_reels.py
```
