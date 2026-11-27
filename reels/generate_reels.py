#!/usr/bin/env python3
"""Генератор Reels-ролика «Почніть рахувати свій бізнес» для @alyonatsymmer.

Повністю програмна генерація: фон, картки, іконки, анімація (Pillow + numpy)
та звукові ефекти (numpy + scipy). Кодування — ffmpeg (H.264 + AAC).

Запуск:  python3 reels/generate_reels.py
Результат: reels_alyonatsymmer.mp4 у корені репозиторію
           reels/layout.json — геометрія всіх текстових блоків для перевірки.
"""
from __future__ import annotations

import json
import math
import subprocess
import wave
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import signal

# --------------------------------------------------------------------------- #
# Параметри
# --------------------------------------------------------------------------- #
W, H = 1080, 1920
FPS = 30
DURATION = 18.0
N_FRAMES = int(FPS * DURATION)
SR = 48_000

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = Path(__file__).resolve().parent / "fonts"
OUT_VIDEO = ROOT / "reels_alyonatsymmer.mp4"
OUT_LAYOUT = Path(__file__).resolve().parent / "layout.json"
TMP_WAV = Path(__file__).resolve().parent / "_sfx.wav"

# Безпечна зона Reels (інтерфейс Instagram перекриває верх, низ і праву колонку)
SAFE = dict(left=60, top=160, right=W - 120, bottom=H - 420)

# Фірмові кольори
BG_TOP = (0x14, 0x2B, 0x42)
BG_BOTTOM = (0x26, 0x49, 0x6B)
CARD = (0x2B, 0x4F, 0x71)
CARD_ALPHA = 0.85
TAG_BG = (0xDC, 0xE6, 0xEE)
TAG_TEXT = (0x1B, 0x3B, 0x5A)
HANDLE_BG = (0x1B, 0x3B, 0x5A)
WHITE = (255, 255, 255)
RADIUS = 28

F_SEMI = str(FONT_DIR / "Montserrat-SemiBold.ttf")
F_BOLD = str(FONT_DIR / "Montserrat-Bold.ttf")
F_ITAL = str(FONT_DIR / "PlayfairDisplay-SemiBoldItalic.ttf")

SS = 4  # суперсемплінг для іконок (лінія 3 px після зменшення)


def font(path: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(path, size)


# --------------------------------------------------------------------------- #
# Easing
# --------------------------------------------------------------------------- #
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))


def ease_out_cubic(x):
    x = clamp(x)
    return 1 - (1 - x) ** 3


def ease_out_back(x, s=1.6):
    x = clamp(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


def ease_in_out(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


# --------------------------------------------------------------------------- #
# Примітиви
# --------------------------------------------------------------------------- #
def rounded_mask(w, h, r):
    m = Image.new("L", (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), r * 2, fill=255)
    return m.resize((w, h), Image.LANCZOS)


def pill(text, fnt, bg, fg, pad_x=30, pad_y=16, icon=None):
    """Пігулка з текстом (і, за бажанням, іконкою зліва)."""
    l, t, r, b = fnt.getbbox(text, anchor="ls")
    asc, desc = fnt.getmetrics()
    tw = r - l
    th = asc  # висота великих літер ~ ascent
    cap = fnt.getbbox("Н", anchor="ls")
    cap_h = -cap[1]
    icon_w = 0 if icon is None else icon.width + 14
    w = tw + icon_w + pad_x * 2
    h = cap_h + pad_y * 2 + 8
    img = Image.new("RGBA", (w, h), bg + (0,))
    base = Image.new("RGBA", (w, h), bg + (255,))
    img.paste(base, (0, 0), rounded_mask(w, h, h // 2))
    d = ImageDraw.Draw(img)
    x = pad_x
    if icon is not None:
        img.alpha_composite(icon, (x, (h - icon.height) // 2))
        x += icon_w
    baseline = (h + cap_h) // 2
    d.text((x - l, baseline), text, font=fnt, fill=fg, anchor="ls")
    return img


@dataclass
class Run:
    text: str
    italic: bool = False


def parse_markup(s: str) -> list[Run]:
    """'*слово*' → курсив Playfair."""
    runs, italic, buf = [], False, ""
    for ch in s:
        if ch == "*":
            if buf:
                runs.append(Run(buf, italic))
            buf, italic = "", not italic
        else:
            buf += ch
    if buf:
        runs.append(Run(buf, italic))
    return runs


def rich_lines(markup, size, max_w, ital_scale=1.12, bold=True):
    """Розбиває змішаний текст на рядки, повертає список рядків з токенами."""
    f_main = font(F_BOLD if bold else F_SEMI, size)
    f_it = font(F_ITAL, int(size * ital_scale))
    words = []  # (text, font)
    for run in parse_markup(markup):
        for i, wtxt in enumerate(run.text.split(" ")):
            if wtxt == "":
                if i > 0:
                    words.append(None)  # пробіл
                continue
            if i > 0:
                words.append(None)
            words.append((wtxt, f_it if run.italic else f_main))
    # склеюємо токени без пробілу між ними (напр. курсив + кома) в одне «слово»
    groups, cur = [], []
    for tkn in words:
        if tkn is None:
            if cur:
                groups.append(cur)
            cur = []
        else:
            cur.append(tkn)
    if cur:
        groups.append(cur)

    space = f_main.getlength(" ")

    def gw(g):
        return sum(f.getlength(t) for t, f in g)

    lines, line, lw = [], [], 0.0
    for g in groups:
        w = gw(g)
        if line and lw + space + w > max_w:
            lines.append(line)
            line, lw = [g], w
        else:
            lw = lw + (space if line else 0) + w
            line.append(g)
    if line:
        lines.append(line)
    return lines, f_main, space


def render_rich_line(line, f_main, space, color=WHITE):
    asc = max(f.getmetrics()[0] for g in line for _, f in g)
    desc = max(f.getmetrics()[1] for g in line for _, f in g)
    width = sum(sum(f.getlength(t) for t, f in g) for g in line) + space * (len(line) - 1)
    img = Image.new("RGBA", (int(math.ceil(width)) + 8, asc + desc + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x = 4.0
    for gi, g in enumerate(line):
        if gi:
            x += space
        for t, f in g:
            d.text((x, 4 + asc), t, font=f, fill=color, anchor="ls")
            x += f.getlength(t)
    return img


def text_block(markup, size, max_w, line_h=1.3, align="center", **kw):
    """Повертає список (img, dx, dy) — окремі рядки для поетапної анімації."""
    lines, f_main, space = rich_lines(markup, size, max_w, **kw)
    out, y = [], 0
    step = int(size * line_h)
    for ln in lines:
        img = render_rich_line(ln, f_main, space)
        dx = (max_w - img.width) // 2 if align == "center" else 0
        out.append((img, dx, y))
        y += step
    total_h = y - step + out[-1][0].height if out else 0
    return out, total_h


# --------------------------------------------------------------------------- #
# Іконки (білі, лінійні, 3 px)
# --------------------------------------------------------------------------- #
LW = 3 * SS


def icon_canvas(size):
    s = size * SS
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    return img, ImageDraw.Draw(img), s


def finish_icon(img, size):
    return img.resize((size, size), Image.LANCZOS)


def rr(d, box, r, w=LW, color=WHITE):
    d.rounded_rectangle(box, r, outline=color, width=w)


def line(d, pts, w=LW, color=WHITE):
    d.line(pts, fill=color, width=w, joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse((p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2), fill=color)


def icon_calculator(size=170):
    img, d, s = icon_canvas(size)
    m = s * 0.18
    rr(d, (m, s * 0.08, s - m, s * 0.92), s * 0.09)
    rr(d, (m + s * 0.1, s * 0.17, s - m - s * 0.1, s * 0.36), s * 0.04)
    # дисплей: «=»
    cols, rows = 3, 3
    x0, x1 = m + s * 0.1, s - m - s * 0.1
    y0, y1 = s * 0.46, s * 0.84
    cw, ch = (x1 - x0) / cols, (y1 - y0) / rows
    r = min(cw, ch) * 0.2
    for i in range(rows):
        for j in range(cols):
            cx, cy = x0 + cw * (j + 0.5), y0 + ch * (i + 0.5)
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=WHITE, width=LW)
    return finish_icon(img, size)


def icon_target(size=170):
    img, d, s = icon_canvas(size)
    c = s * 0.46
    for k in (0.36, 0.24, 0.12):
        R = s * k
        d.ellipse((c - R, c + s * 0.04 - R, c + R, c + s * 0.04 + R), outline=WHITE, width=LW)
    cy = c + s * 0.04
    d.ellipse((c - s * 0.025, cy - s * 0.025, c + s * 0.025, cy + s * 0.025), fill=WHITE)
    # стріла
    line(d, [(c, cy), (s * 0.86, s * 0.14)])
    line(d, [(s * 0.86, s * 0.14), (s * 0.86, s * 0.27)])
    line(d, [(s * 0.86, s * 0.14), (s * 0.73, s * 0.14)])
    return finish_icon(img, size)


def icon_receipt(size=110):
    img, d, s = icon_canvas(size)
    x0, x1, y0, y1 = s * 0.22, s * 0.78, s * 0.1, s * 0.9
    n = 5
    zig = []
    for i in range(n * 2 + 1):
        zig.append((x0 + (x1 - x0) * i / (n * 2), y1 - (s * 0.05 if i % 2 else 0)))
    pts = [(x0, y1), (x0, y0), (x1, y0), (x1, y1)] + zig[::-1]
    d.line(pts + [pts[0]], fill=WHITE, width=LW, joint="curve")
    for k, frac in enumerate((0.3, 0.45, 0.6)):
        line(d, [(s * 0.34, s * frac), (s * (0.66 if k < 2 else 0.52), s * frac)])
    return finish_icon(img, size)


def icon_client(size=110):
    img, d, s = icon_canvas(size)
    R = s * 0.16
    cx, cy = s * 0.5, s * 0.33
    d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=WHITE, width=LW)
    d.arc((s * 0.18, s * 0.56, s * 0.82, s * 1.2), 180, 360, fill=WHITE, width=LW)
    line(d, [(s * 0.18, s * 0.88), (s * 0.82, s * 0.88)])
    return finish_icon(img, size)


def icon_repeat(size=110):
    img, d, s = icon_canvas(size)
    c, R = s * 0.5, s * 0.32
    b = (c - R, c - R, c + R, c + R)
    arcs = [(205, 335), (25, 155)]
    for a0, a1 in arcs:
        d.arc(b, a0, a1, fill=WHITE, width=LW)
        a = math.radians(a1)
        tip = (c + R * math.cos(a), c + R * math.sin(a))
        dx, dy = -math.sin(a), math.cos(a)  # напрям руху (за годинниковою)
        for da in (-38, 38):
            r = math.radians(180 + da)
            vx = dx * math.cos(r) - dy * math.sin(r)
            vy = dx * math.sin(r) + dy * math.cos(r)
            line(d, [tip, (tip[0] + vx * s * 0.13, tip[1] + vy * s * 0.13)])
    return finish_icon(img, size)


def icon_growth(size=150, progress=1.0):
    img, d, s = icon_canvas(size)
    # осі
    line(d, [(s * 0.12, s * 0.1), (s * 0.12, s * 0.88), (s * 0.9, s * 0.88)])
    pts = [(0.22, 0.72), (0.42, 0.55), (0.58, 0.64), (0.84, 0.26)]
    pts = [(x * s, y * s) for x, y in pts]
    # часткове промальовування
    segs = list(zip(pts[:-1], pts[1:]))
    lens = [math.dist(a, b) for a, b in segs]
    total = sum(lens) * clamp(progress)
    drawn = [pts[0]]
    for (a, b), L in zip(segs, lens):
        if total <= 0:
            break
        k = min(1, total / L)
        drawn.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
        total -= L
    if len(drawn) > 1:
        line(d, drawn)
    if progress >= 0.98:
        tip = pts[-1]
        line(d, [tip, (tip[0] - s * 0.15, tip[1])])
        line(d, [tip, (tip[0], tip[1] + s * 0.15)])
    return finish_icon(img, size)


def icon_bookmark(size=150, color=WHITE):
    img, d, s = icon_canvas(size)
    pts = [(s * 0.27, s * 0.1), (s * 0.73, s * 0.1), (s * 0.73, s * 0.9),
           (s * 0.5, s * 0.7), (s * 0.27, s * 0.9)]
    d.line(pts + [pts[0], pts[1]], fill=color, width=LW, joint="curve")
    return finish_icon(img, size)


def chart_falling(w=420, h=150, progress=1.0):
    """Графіка «Біль»: витрати ростуть, прибуток падає (анімоване промальовування)."""
    img = Image.new("RGBA", (w * SS, h * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    S = SS
    # пунктирна базова лінія
    for x in range(0, w * S, 28 * S // 2):
        d.line([(x, (h - 10) * S), (x + 7 * S, (h - 10) * S)], fill=(255, 255, 255, 90), width=2 * S)
    up = [(0.02, 0.8), (0.3, 0.62), (0.55, 0.45), (0.8, 0.28), (0.98, 0.12)]
    down = [(0.02, 0.45), (0.3, 0.5), (0.55, 0.62), (0.8, 0.7), (0.98, 0.84)]
    for series, col, dash in ((up, (255, 255, 255, 110), True), (down, WHITE + (255,), False)):
        pts = [(x * w * S, y * h * S) for x, y in series]
        n = len(pts) - 1
        upto = clamp(progress) * n
        k = int(upto)
        drawn = pts[: k + 1]
        if k < n:
            a, b = pts[k], pts[k + 1]
            f = upto - k
            drawn.append((a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f))
        if len(drawn) > 1:
            d.line(drawn, fill=col, width=3 * S, joint="curve")
        for p in pts[: k + 1]:
            r = 6 * S
            d.ellipse((p[0] - r, p[1] - r, p[0] + r, p[1] + r), fill=col)
    return img.resize((w, h), Image.LANCZOS)


# --------------------------------------------------------------------------- #
# Сцена
# --------------------------------------------------------------------------- #
@dataclass
class El:
    img: Image.Image | None
    x: int
    y: int
    t_in: float
    t_out: float
    kind: str = "fade"  # card | fade | icon | text
    dur: float = 0.65
    rise: int = 90
    name: str = ""
    sfx: str | None = None  # whoosh | click
    dyn: object = None  # callable(t) -> Image для анімованих іконок
    card_mask: Image.Image | None = None
    shadow: Image.Image | None = None
    is_text: bool = False
    pulse: bool = False
    extra: dict = field(default_factory=dict)


def make_card(w, h):
    mask = rounded_mask(w, h, RADIUS)
    fill = Image.new("RGBA", (w, h), CARD + (0,))
    solid = Image.new("RGBA", (w, h), CARD + (int(255 * CARD_ALPHA),))
    fill.paste(solid, (0, 0), mask)
    # тонка світла обводка
    border = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
    ImageDraw.Draw(border).rounded_rectangle((1, 1, w * 2 - 2, h * 2 - 2), RADIUS * 2,
                                             outline=(255, 255, 255, 34), width=3)
    fill.alpha_composite(border.resize((w, h), Image.LANCZOS))
    pad = 60
    sh = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    shm = Image.new("L", sh.size, 0)
    ImageDraw.Draw(shm).rounded_rectangle((pad, pad + 14, pad + w, pad + h + 14), RADIUS, fill=95)
    shm = shm.filter(ImageFilter.GaussianBlur(26))
    sh.putalpha(shm)
    sh = Image.composite(Image.new("RGBA", sh.size, (5, 15, 28, 255)), sh, shm)
    sh.putalpha(shm)
    return fill, mask, sh


ELEMENTS: list[El] = []
LAYOUT: list[dict] = []

CARD_X = 120
CARD_W = SAFE["right"] - CARD_X  # 840


def add_text_lines(markup, size, x, y, w, t0, t_out, name, stagger=0.09, **kw):
    lines, total_h = text_block(markup, size, w, **kw)
    for i, (img, dx, dy) in enumerate(lines):
        ELEMENTS.append(El(img, x + dx, y + dy, t0 + i * stagger, t_out, kind="text",
                           rise=40, dur=0.55, is_text=True, name=f"{name}#{i + 1}"))
    return total_h


def add_card(x, y, w, h, t_in, t_out, name):
    fill, mask, sh = make_card(w, h)
    ELEMENTS.append(El(fill, x, y, t_in, t_out, kind="card", card_mask=mask, shadow=sh,
                       name=name, sfx="whoosh", dur=0.7, rise=110))


def add_tag(text, cy, t_in, t_out, name, cx=W // 2):
    img = pill(text, font(F_BOLD, 30), TAG_BG, TAG_TEXT, pad_x=30, pad_y=18)
    ELEMENTS.append(El(img, cx - img.width // 2 - 0, cy, t_in, t_out, kind="fade", rise=50,
                       is_text=True, name=name))
    return img.height


def add_icon(img, x, y, t_in, t_out, name, dyn=None):
    ELEMENTS.append(El(img, x, y, t_in, t_out, kind="icon", name=name, sfx="click",
                       dyn=dyn, dur=0.55))


def measure_text(markup, size, w, **kw):
    return text_block(markup, size, w, **kw)[1]


def build_scenes():
    pad = 56
    inner = CARD_W - pad * 2

    # ---------- Сцена 1: Хук (0–3 c) ----------
    t_out = 2.75
    title = "Почніть *рахувати* свій бізнес, перш ніж запускати таргет"
    th = measure_text(title, 70, inner)
    icon_sz = 170
    card_h = pad + icon_sz + 40 + th + pad + 10
    tag_h = 64
    total = tag_h + 34 + card_h
    top = int((SAFE["top"] + 120 + SAFE["bottom"]) / 2 - total / 2)
    add_tag("ПОРАДА ТАРГЕТОЛОГА", top, 0.15, t_out, "s1-tag")
    cy = top + tag_h + 34
    add_card(CARD_X, cy, CARD_W, card_h, 0.30, t_out, "s1-card")
    add_icon(icon_calculator(icon_sz), W // 2 - icon_sz // 2, cy + pad, 0.60, t_out, "s1-icon")
    add_text_lines(title, 70, CARD_X + pad, cy + pad + icon_sz + 40, inner, 0.80, t_out, "s1-title")

    # ---------- Сцена 2: Біль (3–7 c) ----------
    t_out = 6.75
    txt = "Реклама не врятує, якщо ви не знаєте *ціну клієнта* та *маржу*"
    th = measure_text(txt, 64, inner)
    chart_h = 150
    card_h = pad + icon_sz + 36 + chart_h + 44 + th + pad + 10
    total = tag_h + 34 + card_h
    top = int((SAFE["top"] + 120 + SAFE["bottom"]) / 2 - total / 2)
    add_tag("ГОЛОВНА ПОМИЛКА", top, 3.05, t_out, "s2-tag")
    cy = top + tag_h + 34
    add_card(CARD_X, cy, CARD_W, card_h, 3.15, t_out, "s2-card")
    add_icon(icon_target(icon_sz), W // 2 - icon_sz // 2, cy + pad, 3.45, t_out, "s2-icon")
    cw = inner - 40
    ELEMENTS.append(El(chart_falling(cw, chart_h), CARD_X + pad + 20, cy + pad + icon_sz + 36,
                       3.65, t_out, kind="fade", rise=30, name="s2-chart",
                       dyn=lambda t, cw=cw, ch=chart_h: chart_falling(cw, ch, (t - 3.65) / 1.3)))
    add_text_lines(txt, 64, CARD_X + pad, cy + pad + icon_sz + 36 + chart_h + 44, inner,
                   3.9, t_out, "s2-text")

    # ---------- Сцена 3: 3 ключові цифри (7–13 c) ----------
    t_out = 12.75
    items = [
        ("1.", "Середній чек та *собівартість*", icon_receipt, 7.35),
        ("2.", "Гранична *ціна ліда* (CPL)", icon_client, 9.05),
        ("3.", "*Повторні* продажі (LTV)", icon_repeat, 10.75),
    ]
    isz = 124
    row_pad = 44
    text_x_off = row_pad + isz + 34
    text_w = CARD_W - text_x_off - row_pad
    heights = []
    for num, txt, _, _ in items:
        heights.append(max(isz, measure_text(f"*{num}* {txt}", 52, text_w, align="left", ital_scale=1.15)) + row_pad * 2)
    gap = 36
    total = tag_h + 34 + sum(heights) + gap * 2
    top = int((SAFE["top"] + 120 + SAFE["bottom"]) / 2 - total / 2)
    add_tag("3 КЛЮЧОВІ ЦИФРИ", top, 7.05, t_out, "s3-tag")
    y = top + tag_h + 34
    for (num, txt, ic, t0), ch in zip(items, heights):
        add_card(CARD_X, y, CARD_W, ch, t0, t_out, f"s3-card{num}")
        add_icon(ic(isz), CARD_X + row_pad, y + (ch - isz) // 2, t0 + 0.28, t_out, f"s3-icon{num}")
        tb = measure_text(f"*{num}* {txt}", 52, text_w, align="left", ital_scale=1.15)
        add_text_lines(f"*{num}* {txt}", 52, CARD_X + text_x_off, y + (ch - tb) // 2, text_w,
                       t0 + 0.42, t_out, f"s3-text{num}", align="left", ital_scale=1.15)
        y += ch + gap

    # ---------- Сцена 4: Висновок + заклик (13–18 c) ----------
    t_out = 99.0
    txt = "Таргет дає трафік, але прибуток робить *математика*"
    th = measure_text(txt, 66, inner)
    isz = 160
    cta = pill("ЗБЕРІГАЙ!", font(F_BOLD, 40), TAG_BG, TAG_TEXT, pad_x=44, pad_y=26,
               icon=icon_bookmark(46, color=TAG_TEXT))
    card_h = pad + isz + 40 + th + 50 + cta.height + pad
    total = tag_h + 34 + card_h
    top = int((SAFE["top"] + 120 + SAFE["bottom"]) / 2 - total / 2)
    add_tag("ВИСНОВОК", top, 13.05, t_out, "s4-tag")
    cy = top + tag_h + 34
    add_card(CARD_X, cy, CARD_W, card_h, 13.15, t_out, "s4-card")
    gx = W // 2 - isz - 25
    add_icon(icon_growth(isz, 0.0), gx, cy + pad, 13.45, t_out, "s4-icon-growth",
             dyn=lambda t, s=isz: icon_growth(s, (t - 13.5) / 0.9))
    add_icon(icon_bookmark(isz), W // 2 + 25, cy + pad, 13.75, t_out, "s4-icon-save")
    add_text_lines(txt, 66, CARD_X + pad, cy + pad + isz + 40, inner, 14.0, t_out, "s4-text")
    ELEMENTS.append(El(cta, W // 2 - cta.width // 2, cy + pad + isz + 40 + th + 50,
                       14.7, t_out, kind="icon", name="s4-cta", sfx="click", is_text=True,
                       pulse=True))


# --------------------------------------------------------------------------- #
# Фон
# --------------------------------------------------------------------------- #
LW_, LH_ = W // 4, H // 4
_yy, _xx = np.mgrid[0:LH_, 0:LW_].astype(np.float32)
_grad_t = (_yy / (LH_ - 1))[..., None]
_BASE = (np.array(BG_TOP, np.float32) * (1 - _grad_t) + np.array(BG_BOTTOM, np.float32) * _grad_t)
_rng = np.random.default_rng(7)
_GRAIN = _rng.normal(0, 1.6, (H, W, 1)).astype(np.float32)


def background(t):
    img = _BASE.copy()
    light = np.zeros((LH_, LW_), np.float32)
    blobs = [
        (0.25 + 0.12 * math.sin(t * 0.35), 0.22 + 0.06 * math.cos(t * 0.27), 0.55, 0.22),
        (0.78 + 0.10 * math.cos(t * 0.30), 0.70 + 0.08 * math.sin(t * 0.22), 0.65, 0.18),
        (0.50 + 0.30 * math.sin(t * 0.18 + 1), 0.48 + 0.10 * math.sin(t * 0.4), 0.40, 0.08),
    ]
    for bx, by, r, a in blobs:
        dx = (_xx / LW_ - bx)
        dy = (_yy / LH_ - by) * (H / W)
        light += a * np.exp(-(dx * dx + dy * dy) / (2 * (r * 0.45) ** 2))
    # повільна діагональна смуга світла
    band = ((_xx / LW_) * 0.6 + (_yy / LH_) * 0.4 - (t / DURATION) * 1.4 + 0.2)
    light += 0.07 * np.exp(-(band ** 2) / 0.012)
    tint = np.array([70, 120, 165], np.float32)
    img = img + light[..., None] * (tint - img) * 0.9
    up = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    arr = np.asarray(up, np.float32) + _GRAIN
    # легка віньєтка не потрібна — фон і так глибокий
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")


# --------------------------------------------------------------------------- #
# Рендер кадру
# --------------------------------------------------------------------------- #
def element_state(e: El, t):
    """Повертає (alpha, dy, scale) або None, якщо елемент невидимий."""
    if t < e.t_in or t > e.t_out + 0.4:
        return None
    p = (t - e.t_in) / e.dur
    a = ease_out_cubic(p)
    dy = (1 - ease_out_cubic(p)) * e.rise
    scale = 1.0
    if e.kind == "icon":
        scale = 0.6 + 0.4 * ease_out_back(p)
        dy = (1 - ease_out_cubic(p)) * 30
    if t > e.t_out:
        q = ease_in_out((t - e.t_out) / 0.35)
        a *= 1 - q
        dy -= q * 40
    if e.pulse and t > e.t_in + e.dur:
        scale *= 1 + 0.035 * math.sin((t - e.t_in) * 2 * math.pi * 0.9)
    if a <= 0.003:
        return None
    return a, dy, scale


def with_alpha(img, a):
    if a >= 0.999:
        return img
    r, g, b, al = img.split()
    al = al.point(lambda v: int(v * a))
    return Image.merge("RGBA", (r, g, b, al))


HANDLE_IMG = None


def render_frame(t):
    frame = background(t)
    bg_blur_src = None
    for e in ELEMENTS:
        st = element_state(e, t)
        if st is None:
            continue
        a, dy, scale = st
        img = e.dyn(t) if e.dyn is not None and t >= e.t_in else e.img
        x, y = e.x, int(round(e.y + dy))
        if scale != 1.0:
            nw, nh = max(1, int(img.width * scale)), max(1, int(img.height * scale))
            x += (img.width - nw) // 2
            y += (img.height - nh) // 2
            img = img.resize((nw, nh), Image.BICUBIC)
        if e.kind == "card":
            frame.alpha_composite(with_alpha(e.shadow, a), (x - 60, y - 60))
            # «скляне» розмиття фону під карткою
            if bg_blur_src is None:
                bg_blur_src = frame.copy()
            box = (x, y, x + img.width, y + img.height)
            region = bg_blur_src.crop(box).filter(ImageFilter.GaussianBlur(18))
            region.putalpha(e.card_mask.point(lambda v: int(v * a)))
            frame.alpha_composite(region, (x, y))
        frame.alpha_composite(with_alpha(img, a), (x, y))
    frame.alpha_composite(HANDLE_IMG, (SAFE["left"], SAFE["top"]))
    return frame.convert("RGB")


# --------------------------------------------------------------------------- #
# Звук
# --------------------------------------------------------------------------- #
def sfx_whoosh(dur=0.75, seed=0):
    rng = np.random.default_rng(seed)
    n = int(SR * dur)
    noise = rng.normal(0, 1, n)
    tt = np.linspace(0, 1, n)
    # смуговий фільтр із «ковзною» центральною частотою: зважена суміш смуг
    centers = [350, 650, 1100, 1800, 2800]
    bands = []
    for fc in centers:
        sos = signal.butter(2, [fc / 1.6, fc * 1.6], btype="band", fs=SR, output="sos")
        bands.append(signal.sosfilt(sos, noise))
    sweep = 0.15 + 0.7 * np.sin(np.pi * tt) ** 1.5  # позиція в спектрі
    pos = sweep * (len(centers) - 1)
    out = np.zeros(n)
    for i, b in enumerate(bands):
        wgt = np.clip(1 - np.abs(pos - i), 0, 1)
        out += b * wgt
    env = (tt / 0.38) ** 2
    env = np.where(tt < 0.38, env, np.exp(-(tt - 0.38) * 6.5))
    out *= env
    out /= np.max(np.abs(out)) + 1e-9
    out *= 0.20
    # стереопанорама: рух знизу-вгору/зліва-направо
    pan = 0.35 + 0.3 * tt
    return np.stack([out * np.cos(pan * np.pi / 2), out * np.sin(pan * np.pi / 2)], 1)


def sfx_click(seed=1):
    rng = np.random.default_rng(seed)
    dur = 0.12
    n = int(SR * dur)
    tt = np.arange(n) / SR
    body = np.sin(2 * np.pi * 1650 * tt) * np.exp(-tt * 70)
    low = np.sin(2 * np.pi * 520 * tt) * np.exp(-tt * 45) * 0.8
    tr = rng.normal(0, 1, n) * np.exp(-tt * 900) * 0.5
    sos = signal.butter(2, 6000, btype="low", fs=SR, output="sos")
    out = signal.sosfilt(sos, body + low + tr)
    attack = np.clip(tt / 0.0015, 0, 1)
    out *= attack
    out /= np.max(np.abs(out)) + 1e-9
    out *= 0.16
    return np.stack([out, out], 1)


def sfx_soft_pad():
    """Дуже тихий теплий фон-«повітря», щоб тиша між ефектами не була мертвою."""
    n = int(SR * DURATION)
    tt = np.arange(n) / SR
    freqs = [110.0, 164.81, 220.0, 277.18]
    pad = sum(np.sin(2 * np.pi * f * tt + i) * (0.6 + 0.4 * np.sin(tt * 0.3 + i)) for i, f in enumerate(freqs))
    pad /= len(freqs)
    fade = np.clip(tt / 1.2, 0, 1) * np.clip((DURATION - tt) / 1.0, 0, 1)
    pad *= fade * 0.018
    return np.stack([pad, pad], 1)


def build_audio():
    n = int(SR * DURATION)
    mix = sfx_soft_pad()
    seed = 0
    events = []
    for e in ELEMENTS:
        if e.sfx is None:
            continue
        seed += 1
        if e.sfx == "whoosh":
            clip, start = sfx_whoosh(seed=seed), e.t_in - 0.12
        else:
            clip, start = sfx_click(seed=seed), e.t_in + 0.10
        i0 = max(0, int(start * SR))
        i1 = min(n, i0 + len(clip))
        mix[i0:i1] += clip[: i1 - i0]
        events.append({"type": e.sfx, "t": round(start, 3), "element": e.name})
    # м'який лімітер
    mix = np.tanh(mix * 1.6) / 1.6
    peak = np.max(np.abs(mix))
    mix *= 0.85 / peak
    pcm = (mix * 32767).astype(np.int16)
    with wave.open(str(TMP_WAV), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return events


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main():
    global HANDLE_IMG
    HANDLE_IMG = pill("@alyonatsymmer", font(F_SEMI, 32), HANDLE_BG, WHITE, pad_x=28, pad_y=17)
    build_scenes()
    events = build_audio()

    LAYOUT.append({"name": "handle", "box": [SAFE["left"], SAFE["top"],
                                              SAFE["left"] + HANDLE_IMG.width,
                                              SAFE["top"] + HANDLE_IMG.height], "text": True,
                   "t_in": 0, "t_out": DURATION})
    for e in ELEMENTS:
        LAYOUT.append({"name": e.name, "box": [e.x, e.y, e.x + e.img.width, e.y + e.img.height],
                       "text": e.is_text, "t_in": e.t_in, "t_out": min(e.t_out, DURATION),
                       "kind": e.kind})
    OUT_LAYOUT.write_text(json.dumps({"safe": SAFE, "size": [W, H], "elements": LAYOUT,
                                      "sfx": events}, ensure_ascii=False, indent=1))

    cmd = ["ffmpeg", "-y", "-loglevel", "error",
           "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-i", str(TMP_WAV),
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
           "-profile:v", "high", "-movflags", "+faststart",
           "-c:a", "aac", "-b:a", "192k", "-ar", str(SR),
           "-t", str(DURATION), "-shortest", str(OUT_VIDEO)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(N_FRAMES):
        t = i / FPS
        proc.stdin.write(render_frame(t).tobytes())
        if i % 60 == 0:
            print(f"кадр {i}/{N_FRAMES}", flush=True)
    proc.stdin.close()
    if proc.wait() != 0:
        raise SystemExit("ffmpeg завершився з помилкою")
    TMP_WAV.unlink(missing_ok=True)
    print(f"Готово: {OUT_VIDEO}")


if __name__ == "__main__":
    main()
