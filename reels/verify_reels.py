#!/usr/bin/env python3
"""Перевірка готового Reels: параметри відео, аудіодоріжка, безпечні зони, читабельність.

Запуск: python3 reels/verify_reels.py
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent
VIDEO = HERE.parent / "reels_alyonatsymmer.mp4"
LAYOUT = json.loads((HERE / "layout.json").read_text())
SAFE = LAYOUT["safe"]
W, H = LAYOUT["size"]

ok = True


def check(cond, msg):
    global ok
    print(("  ✅ " if cond else "  ❌ ") + msg)
    ok &= bool(cond)


def probe():
    out = subprocess.run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json",
                          str(VIDEO)], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


print("1) Параметри відео")
info = probe()
v = [s for s in info["streams"] if s["codec_type"] == "video"]
a = [s for s in info["streams"] if s["codec_type"] == "audio"]
check(len(v) == 1, "є відеодоріжка")
vs = v[0]
check((vs["width"], vs["height"]) == (1080, 1920), f"роздільність {vs['width']}x{vs['height']}")
num, den = map(int, vs["r_frame_rate"].split("/"))
check(abs(num / den - 30) < 1e-6, f"частота кадрів {num / den:g} fps")
dur = float(info["format"]["duration"])
check(abs(dur - 18) < 0.1, f"тривалість {dur:.2f} с")
check(vs["codec_name"] == "h264" and vs["pix_fmt"] == "yuv420p", f"кодек {vs['codec_name']} / {vs['pix_fmt']}")

print("2) Аудіодоріжка")
check(len(a) == 1, "є аудіодоріжка")
if a:
    check(a[0]["codec_name"] == "aac", f"кодек аудіо {a[0]['codec_name']}, {a[0]['sample_rate']} Гц, "
          f"{a[0]['channels']} канали")
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(VIDEO), "-vn", "-ac", "1", "-ar", "16000",
                          "-f", "s16le", "-"], capture_output=True, check=True).stdout
    pcm = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    rms = float(np.sqrt(np.mean(pcm ** 2)))
    check(rms > 0.005, f"звук не тиша (RMS {20 * np.log10(rms):.1f} dBFS)")
    check(np.max(np.abs(pcm)) < 0.99, f"без кліпінгу (пік {np.max(np.abs(pcm)):.2f})")
    from scipy import signal as sg
    click_band = sg.sosfilt(sg.butter(4, [1300, 2100], btype="band", fs=16000, output="sos"), pcm)

    def r(x):
        return float(np.sqrt(np.mean(x ** 2))) + 1e-6

    hits, sfx = 0, LAYOUT["sfx"]
    for ev in sfx:
        i = int(max(0, ev["t"]) * 16000)
        if ev["type"] == "click":  # різкий сплеск у смузі кліку
            gain = r(click_band[i:i + 800]) / r(click_band[max(0, i - 800):i])
        else:  # наростання «свішу»
            gain = r(pcm[i + 3200:i + 7200]) / r(pcm[max(0, i - 3200):i])
        hits += gain > 2.0
    check(hits == len(sfx), f"звукові ефекти чутні в моменти появи: {hits}/{len(sfx)} "
          f"({sum(e['type'] == 'whoosh' for e in sfx)} whoosh, {sum(e['type'] == 'click' for e in sfx)} click)")

print(f"3) Безпечні зони Reels (x {SAFE['left']}–{SAFE['right']}, y {SAFE['top']}–{SAFE['bottom']})")
bad = []
for e in LAYOUT["elements"]:
    x0, y0, x1, y1 = e["box"]
    if x0 < SAFE["left"] or y0 < SAFE["top"] or x1 > SAFE["right"] or y1 > SAFE["bottom"]:
        bad.append(e["name"])
check(not bad, f"усі {len(LAYOUT['elements'])} елементів у безпечній зоні" + (f": {bad}" if bad else ""))

# Піксельна перевірка по закодованому відео: біля/за межами безпечної зони не має бути
# світлих (текстових/іконкових) пікселів — тільки фон.
times = sorted({round(min(e["t_out"], 17.9) - 0.1, 2) for e in LAYOUT["elements"]} | {2.5, 6.5, 12.5, 17.5})
stray = 0
for t in times:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t}", "-i", str(VIDEO), "-frames:v", "1",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    g = np.frombuffer(raw, np.uint8).reshape(H, W)
    outside = np.ones_like(g, bool)
    outside[SAFE["top"]:SAFE["bottom"], SAFE["left"]:SAFE["right"]] = False
    stray += int(np.sum(g[outside] > 150))
check(stray == 0, f"поза безпечною зоною немає тексту/графіки (перевірено {len(times)} кадрів)")

print("4) Читабельність")
need = set()
src = (HERE / "generate_reels.py").read_text()
import re
for s in re.findall(r'"([^"\n]*[А-Яа-яІіЇїЄєҐґ][^"\n]*)"', src):
    need |= set(s.replace("*", ""))
need.discard(" ")
for fn in ("Montserrat-Bold.ttf", "Montserrat-SemiBold.ttf", "PlayfairDisplay-SemiBoldItalic.ttf"):
    cmap = TTFont(HERE / "fonts" / fn).getBestCmap()
    missing = sorted(c for c in need if ord(c) not in cmap)
    check(not missing, f"{fn}: усі символи тексту присутні" + (f", бракує {missing}" if missing else ""))


def lum(rgb):
    c = np.array(rgb) / 255
    c = np.where(c <= 0.03928, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    la, lb = sorted([lum(a), lum(b)], reverse=True)
    return (la + 0.05) / (lb + 0.05)


card = (0x2B, 0x4F, 0x71)
light_bg = (70, 120, 165)  # найсвітліша пляма фону
card_on_light = tuple(0.85 * np.array(card) + 0.15 * np.array(light_bg))
for name, fg, bg in [("білий текст на картці", (255,) * 3, card_on_light),
                     ("тег #1B3B5A на #DCE6EE", (0x1B, 0x3B, 0x5A), (0xDC, 0xE6, 0xEE)),
                     ("@alyonatsymmer білим на #1B3B5A", (255,) * 3, (0x1B, 0x3B, 0x5A))]:
    cr = contrast(fg, bg)
    check(cr >= 4.5, f"контраст {name}: {cr:.1f}:1 (WCAG AA ≥ 4.5)")
text_h = [e["box"][3] - e["box"][1] for e in LAYOUT["elements"] if e["text"]]
check(min(text_h) >= 40, f"мінімальна висота текстового рядка/тега {min(text_h)} px (≥ 40)")

print("\nРЕЗУЛЬТАТ:", "усі перевірки пройдено ✅" if ok else "є проблеми ❌")
sys.exit(0 if ok else 1)
