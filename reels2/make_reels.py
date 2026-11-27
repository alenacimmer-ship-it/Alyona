#!/usr/bin/env python3
"""Reels «Почніть рахувати свій бізнес» з власного відео @alyonatsymmer.

Монтаж 4 кліпів (обрізка + сповільнення під озвучку), фірмові плашки,
караоке-субтитри, жіноча озвучка (reels2/voiceover.py), шум кафе та SFX.

Запуск:  python3 reels2/make_reels.py <тека з IMG_3577.mov ...>
Результат: reels_alyonatsymmer_video.mp4 у корені репозиторію.
"""
from __future__ import annotations

import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "reels"))
sys.path.insert(0, str(HERE))
import generate_reels as g  # noqa: E402  фірмові примітиви: шрифти, плашки, іконки

W, H, FPS, SR = 1080, 1920, 30, 48_000
SAFE = g.SAFE
OUT = ROOT / "reels_alyonatsymmer_video.mp4"
SRC_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "src"

# Режим без голосу: ролик без озвучки, ритм — за таймінгами ніжної версії (timings_polina.json)
NO_VOICE = "--with-voice" not in sys.argv
TIM_FILE = HERE / ("timings_polina.json" if NO_VOICE else "timings.json")
TIM = {s["key"]: s for s in json.loads(TIM_FILE.read_text())}

# сцена: кліп, старт у кліпі, кінець у кліпі (тривалість сцени = кінець озвучки + пауза)
TAIL = {"s1": 0.55, "s2": 0.5, "s3": 0.5, "s4": 0.6, "s5": 1.1}
CLIPS = {
    "s1": ("IMG_3577", 0.0, 3.5),
    "s2": ("IMG_3579", 0.0, 4.5),
    "s3": ("IMG_3585", 0.0, 7.0),
    "s4": ("IMG_3585", 7.0, 13.1),
    "s5": ("IMG_3588", 2.5, 11.5),
}
ORDER = ["s1", "s2", "s3", "s4", "s5"]


def find_src(name):
    hits = sorted(SRC_DIR.glob(f"*{name}*.mov"))
    if not hits:
        raise SystemExit(f"Не знайдено {name}.mov у {SRC_DIR}")
    return hits[0]


SCENES = []
t = 0.0
for k in ORDER:
    voice_end = TIM[k]["words"][-1]["t1"]
    dur = round((voice_end + TAIL[k]) * FPS) / FPS
    clip, a, b = CLIPS[k]
    SCENES.append(dict(key=k, start=t, dur=dur, clip=clip, a=a, b=b, speed=(b - a) / dur))
    t += dur
TOTAL = t
N = int(round(TOTAL * FPS))


def word_t(k, i):
    """Абсолютний час початку i-го слова сцени k."""
    sc = next(s for s in SCENES if s["key"] == k)
    return sc["start"] + TIM[k]["words"][i]["t0"]


def word_idx(k, prefix):
    for i, w in enumerate(TIM[k]["words"]):
        if w["w"].lower().startswith(prefix.lower()):
            return i
    raise KeyError(prefix)


def wt(k, prefix):
    return word_t(k, word_idx(k, prefix))


# --------------------------------------------------------------------------- #
# Відеоджерела
# --------------------------------------------------------------------------- #
GRADE = "eq=contrast=1.06:saturation=0.92:brightness=-0.01,colorbalance=bs=0.05:bm=0.02:rh=-0.02"


class ClipReader:
    def __init__(self, sc):
        src = find_src(sc["clip"])
        n = int(round(sc["dur"] * FPS))
        vf = (f"trim=start={sc['a']}:end={sc['b']},setpts=(PTS-STARTPTS)/{sc['speed']:.5f},"
              f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{GRADE}")
        self.p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", str(src), "-vf", vf, "-frames:v", str(n),
                                   "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        self.last = None

    def next(self):
        buf = self.p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3:
            self.last = Image.frombytes("RGB", (W, H), buf)
        return self.last


# --------------------------------------------------------------------------- #
# Оверлеї
# --------------------------------------------------------------------------- #
def vgrad():
    """Темні градієнти зверху і знизу у фірмовому #142B42 для читабельності."""
    y = np.arange(H, dtype=np.float32)
    top = np.clip(1 - y / 560, 0, 1) ** 1.6 * 0.78
    bot = np.clip((y - 1080) / (H - 1080), 0, 1) ** 1.3 * 0.86
    a = np.maximum(top, bot)
    img = np.zeros((H, W, 4), np.uint8)
    img[..., 0], img[..., 1], img[..., 2] = g.BG_TOP
    img[..., 3] = (a[:, None] * 255).astype(np.uint8)
    return Image.fromarray(img, "RGBA")


GRAD = vgrad()
# легке загальне затемнення у фірмовий синій, коли на екрані картки
TINT = Image.new("RGBA", (W, H), g.BG_TOP + (int(255 * 0.18),))

ELEMENTS: list[g.El] = []


def add(el):
    ELEMENTS.append(el)
    return el


def tag(text, y, t_in, t_out, cx=W // 2, left=None):
    img = g.pill(text, g.font(g.F_BOLD, 30), g.TAG_BG, g.TAG_TEXT, pad_x=30, pad_y=18)
    x = left if left is not None else cx - img.width // 2
    add(g.El(img, x, y, t_in, t_out, kind="fade", rise=50, is_text=True, name=f"tag {text}"))
    return img.height


def card(x, y, w, h, t_in, t_out, name):
    fill, mask, sh = g.make_card(w, h)
    add(g.El(fill, x, y, t_in, t_out, kind="card", card_mask=mask, shadow=sh, name=name,
             sfx="whoosh", dur=0.6, rise=100))


def text_lines(markup, size, x, y, w, t0, t_out, name, stagger=0.08, **kw):
    lines, th = g.text_block(markup, size, w, **kw)
    for i, (img, dx, dy) in enumerate(lines):
        add(g.El(img, x + dx, y + dy, t0 + i * stagger, t_out, kind="text", rise=40, dur=0.5,
                 is_text=True, name=f"{name}#{i}"))
    return th


def card_with_text(markup, size, y, t_in, t_out, name, icon=None, pad=48, align="center", **kw):
    x, w = g.CARD_X, g.CARD_W
    if icon is None:
        inner = w - pad * 2
        th = g.text_block(markup, size, inner, align=align, **kw)[1]
        h = th + pad * 2
        card(x, y, w, h, t_in, t_out, name)
        text_lines(markup, size, x + pad, y + pad, inner, t_in + 0.15, t_out, name, align=align, **kw)
    else:
        isz = icon.width
        tx = pad + isz + 32
        inner = w - tx - pad
        th = g.text_block(markup, size, inner, align="left", **kw)[1]
        h = max(isz, th) + pad * 2
        card(x, y, w, h, t_in, t_out, name)
        add(g.El(icon, x + pad, y + (h - isz) // 2, t_in + 0.2, t_out, kind="icon", name=name + " icon",
                 sfx="click", dur=0.5))
        text_lines(markup, size, x + tx, y + (h - th) // 2, inner, t_in + 0.25, t_out, name, align="left",
                   **kw)
    return h


def card_h(markup, size, icon=None, pad=48, align="center", **kw):
    if icon is None:
        return g.text_block(markup, size, g.CARD_W - pad * 2, align=align, **kw)[1] + pad * 2
    inner = g.CARD_W - (pad + icon.width + 32) - pad
    return max(icon.width, g.text_block(markup, size, inner, align="left", **kw)[1]) + pad * 2


STACK_BOTTOM = 1265  # низ стеку карток — вище субтитрів, обличчя лишається відкритим
GAP = 22


def stack(items, tag_text, t_tag, t_out):
    """items: (markup, size, t_in, name, kwargs). Розміщує тег + картки знизу вгору."""
    hs = [card_h(m, sz, **kw) for m, sz, _, _, kw in items]
    extra = [64 + 26 if kw.get("cta") else 0 for *_, kw in items]
    total = 64 + 30 + sum(hs) + GAP * (len(hs) - 1)
    y = STACK_BOTTOM - total
    tag(tag_text, y, t_tag, t_out)
    y += 64 + 30
    for (m, sz, t_in, name, kw), h in zip(items, hs):
        card_with_text(m, sz, y, t_in, t_out, name, **kw)
        y += h + GAP
    return y


def build_overlays():
    S = {s["key"]: s for s in SCENES}
    end = lambda k: S[k]["start"] + S[k]["dur"] - 0.3  # noqa: E731

    # s1 — хук: великий заголовок зліва, як обкладинка
    k = "s1"
    tag("ПОРАДА ТАРГЕТОЛОГА", 900, 0.15, end(k), left=SAFE["left"])
    y = 990
    for i, (txt, f, size) in enumerate([("ПОЧНІТЬ", g.F_BOLD, 118), ("рахувати", g.F_ITAL, 136),
                                        ("СВІЙ БІЗНЕС", g.F_BOLD, 118)]):
        fnt = g.font(f, size)
        l, tp, r, b = fnt.getbbox(txt)
        img = Image.new("RGBA", (r - l + 16, b - tp + 16), (0, 0, 0, 0))
        ImageDraw.Draw(img).text((8 - l, 8 - tp), txt, font=fnt, fill=g.WHITE)
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        sh.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.45)))
        img = Image.alpha_composite(sh, img)
        t_in = [0.0, wt(k, "рахувати") - 0.05, wt(k, "свій") - 0.05][i]
        add(g.El(img, SAFE["left"] - 6, y, max(0.05, t_in), end(k), kind="text", rise=60, dur=0.5,
                 is_text=True, name=f"hook {txt}"))
        y += img.height + 14
    text_lines("перш ніж запускати таргет", 46, SAFE["left"], y + 18, 840, wt(k, "перш"), end(k),
               "hook sub", align="left", bold=False)

    # s2 — типовий сценарій: три кроки
    k = "s2"
    stack([(f"*{n}* {txt}", 48, wt(k, w) - 0.1, f"s2 {n}", dict(align="left", ital_scale=1.15, pad=40))
           for n, txt, w in [("1.", "Закупили товар *без розрахунків*", "закупили"),
                             ("2.", "Поставили націнку *«на око»*", "поставили"),
                             ("3.", "Запустили рекламу *і чекають*", "запустили")]],
          "ТИПОВИЙ СЦЕНАРІЙ", S[k]["start"] + 0.05, end(k))

    # s3 — реальність
    k = "s3"
    stack([("Продажів немає, бюджет злито", 50, S[k]["start"] + 0.1, "s3 a", dict(pad=40)),
           ("Винен *таргетолог?*", 60, wt(k, "винен") - 0.1, "s3 b", dict(pad=40, ital_scale=1.15)),
           ("Ні. Бізнес прогорів ще *до реклами* — у цифрах", 50, wt(k, "насправді") - 0.1, "s3 c",
            dict(pad=40))],
          "РЕАЛЬНІСТЬ", S[k]["start"] + 0.05, end(k))

    # s4 — 3 цифри
    k = "s4"
    stack([(txt, 48, wt(k, w) - 0.12, f"s4 {w}", dict(icon=ic, pad=36, ital_scale=1.15))
           for ic, txt, w in [(g.icon_receipt(100), "Середній чек і *собівартість*", "середній"),
                              (g.icon_client(100), "Гранична *ціна ліда* (CPL)", "граничну"),
                              (g.icon_repeat(100), "*Повторні* продажі (LTV)", "повторні")]],
          "3 КЛЮЧОВІ ЦИФРИ", S[k]["start"] + 0.05, end(k))

    # s5 — висновок + заклик
    k = "s5"
    cta = g.pill("ПИШИ В ДИРЕКТ", g.font(g.F_BOLD, 44), g.TAG_BG, g.TAG_TEXT, pad_x=48, pad_y=28)
    global STACK_BOTTOM
    sb = STACK_BOTTOM
    STACK_BOTTOM = sb - cta.height - 30
    y = stack([("Таргет дає трафік, але прибуток робить *математика*", 56, S[k]["start"] + 0.1, "s5 a",
                dict(icon=g.icon_growth(120), pad=40))], "ВИСНОВОК", S[k]["start"] + 0.05, TOTAL + 1)
    STACK_BOTTOM = sb
    add(g.El(cta, W // 2 - cta.width // 2, y + 8, wt(k, "пишіть") - 0.1, TOTAL + 1, kind="icon",
             name="cta", sfx="click", is_text=True, pulse=True))


# --------------------------------------------------------------------------- #
# Караоке-субтитри
# --------------------------------------------------------------------------- #
SUB_SIZE = 54
SUB_MAX_W = 780  # ширина тексту; плашка ≤ 832 px, центр безпечної зони
SUB_Y = 1395  # центр рядка (безпечна зона до 1500)
F_SUB = g.font(g.F_BOLD, SUB_SIZE)


def chunks():
    """Групи по 2–4 слова, розрив на розділових знаках; без хука (там великий заголовок)."""
    out = []
    for sc in SCENES:
        if sc["key"] == "s1":
            continue
        words = TIM[sc["key"]]["words"]
        text_tokens = TIM[sc["key"]]["text"].split()
        # слова з розділовими знаками з тексту (WordBoundary їх не містить)
        toks, j = [], 0
        for w in words:
            while j < len(text_tokens) and w["w"] not in text_tokens[j]:
                j += 1
            toks.append(text_tokens[j] if j < len(text_tokens) else w["w"])
            j += 1
        cur = []
        def wid(ws):
            return sum(F_SUB.getlength(c["txt"].upper()) for c in ws) + (F_SUB.getlength(" ") + 22) * (len(ws) - 1)

        for i, w in enumerate(words):
            item = dict(t0=sc["start"] + w["t0"], t1=sc["start"] + w["t1"], txt=toks[i])
            if cur and wid(cur + [item]) > SUB_MAX_W:
                out.append(cur)
                cur = []
            cur.append(item)
            if toks[i][-1] in ".?!" or (toks[i][-1] in ",:—" and len(cur) >= 2) or len(cur) >= 4:
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
    for i, c in enumerate(out):
        c_end = out[i + 1][0]["t0"] if i + 1 < len(out) else c[-1]["t1"] + 0.6
        sc_end = next(s["start"] + s["dur"] for s in SCENES if s["start"] <= c[0]["t0"] < s["start"] + s["dur"])
        for w in c:
            w["c_end"] = min(c_end, c[-1]["t1"] + 0.7, sc_end)
    return out


CHUNKS = chunks()
SUB_BOXES = []


def render_sub(frame, t):
    for c in CHUNKS:
        if not (c[0]["t0"] - 0.05 <= t < c[0]["c_end"]):
            continue
        sp = F_SUB.getlength(" ") + 22
        ws = [F_SUB.getlength(w["txt"].upper()) for w in c]
        total = sum(ws) + sp * (len(c) - 1) + 0
        padx, h = 26, 92
        x = (SAFE["left"] + SAFE["right"]) / 2 - total / 2
        p = g.ease_out_cubic((t - c[0]["t0"] + 0.05) / 0.18)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        y0 = SUB_Y - h / 2 + (1 - p) * 18
        d.rounded_rectangle((x - padx, y0, x + total + padx, y0 + h), 24, fill=g.HANDLE_BG + (215,))
        cx = x
        for wi, (w, ww) in enumerate(zip(c, ws)):
            nxt = c[wi + 1]["t0"] if wi + 1 < len(c) else w["t1"] + 0.25
            active = w["t0"] - 0.02 <= t < max(w["t1"], nxt - 0.02)
            active = active and not NO_VOICE  # без голосу — звичайні субтитри
            if active:
                d.rounded_rectangle((cx - 10, y0 + 12, cx + ww + 10, y0 + h - 12), 16, fill=g.TAG_BG + (255,))
            col = g.TAG_TEXT if active else (g.WHITE if (t >= w["t0"] or NO_VOICE) else (205, 218, 230))
            d.text((cx, y0 + h / 2 + 2), w["txt"].upper(), font=F_SUB, fill=col, anchor="lm")
            cx += ww + sp
        if p < 1:
            a = lay.getchannel("A").point(lambda v: int(v * p))
            lay.putalpha(a)
        frame.alpha_composite(lay)
        SUB_BOXES.append([int(x - padx), int(SUB_Y - h / 2), int(x + total + padx), int(SUB_Y + h / 2)])
        return


# --------------------------------------------------------------------------- #
# Рендер
# --------------------------------------------------------------------------- #
HANDLE = g.pill("@alyonatsymmer", g.font(g.F_SEMI, 32), g.HANDLE_BG, g.WHITE, pad_x=28, pad_y=17)


def compose(base: Image.Image, t, sc):
    # повільний «кен бернс» усередині сцени
    lt = (t - sc["start"]) / sc["dur"]
    z = 1.0 + 0.05 * lt
    if z > 1.001:
        cw, ch = W / z, H / z
        base = base.resize((W, H), Image.BICUBIC, box=((W - cw) / 2, (H - ch) / 2, (W + cw) / 2, (H + ch) / 2))
    frame = base.convert("RGBA")
    frame.alpha_composite(GRAD)
    if sc["key"] != "s1":
        fade = g.clamp((t - sc["start"]) / 0.4) * g.clamp((sc["start"] + sc["dur"] - t) / 0.3 + 0.0001)
        if sc["key"] == "s5":
            fade = g.clamp((t - sc["start"]) / 0.4)
        frame.alpha_composite(TINT if fade >= 1 else g.with_alpha(TINT, fade))
    blur_src = None
    for e in ELEMENTS:
        st = g.element_state(e, t)
        if st is None:
            continue
        a, dy, scale = st
        img, x, y = e.img, e.x, int(round(e.y + dy))
        if scale != 1.0:
            nw, nh = max(1, int(img.width * scale)), max(1, int(img.height * scale))
            x += (img.width - nw) // 2
            y += (img.height - nh) // 2
            img = img.resize((nw, nh), Image.BICUBIC)
        if e.kind == "card":
            frame.alpha_composite(g.with_alpha(e.shadow, a), (x - 60, y - 60))
            if blur_src is None:
                blur_src = frame.copy()
            region = blur_src.crop((x, y, x + img.width, y + img.height)).filter(ImageFilter.GaussianBlur(22))
            region.putalpha(e.card_mask.point(lambda v: int(v * a)))
            frame.alpha_composite(region, (x, y))
        frame.alpha_composite(g.with_alpha(img, a), (x, y))
    render_sub(frame, t)
    frame.alpha_composite(HANDLE, (SAFE["left"], SAFE["top"]))
    # фінальне затухання не робимо — Reels зациклюється
    return frame.convert("RGB")


def decode_audio(path, start=None, end=None, speed=1.0):
    af = []
    if start is not None:
        af.append(f"atrim=start={start}:end={end},asetpts=PTS-STARTPTS")
    if abs(speed - 1) > 1e-3:
        af.append(f"atempo={speed:.5f}")
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)]
    if af:
        cmd += ["-af", ",".join(af)]
    cmd += ["-vn", "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def db(x):
    return 10 ** (x / 20)


MUSIC_DIR = HERE / "music"
VOICE_RMS_DB = -20.0   # «100%»: середня гучність мовлення
SFX_REL = 0.35         # SFX: 35% від піку голосу
MUSIC_REL_DB = -22.0   # музика ≈ 12–15% (−22 dB відносно голосу)
MUSIC_FADE_OUT = 1.5
TARGET_LUFS = -14.0


def rms_db(x, gate=None):
    m = np.abs(x).mean(axis=1) if x.ndim == 2 else np.abs(x)
    if gate is not None:  # лише ділянки, де звучить мова
        win = int(0.05 * SR)
        env = np.convolve(m, np.ones(win) / win, "same")
        x = x[env > gate]
    return 20 * np.log10(np.sqrt(np.mean(x ** 2)) + 1e-12)


def music_track(n):
    files = sorted(p for p in MUSIC_DIR.glob("track.*")) if MUSIC_DIR.exists() else []
    if files:
        m = decode_audio(files[0])
        src = files[0].name
    else:
        from music_gen import ambient
        m = ambient(n / SR + 0.5, SR)
        src = "generated (music_gen.py)"
    if len(m) < n:  # зациклити з кросфейдом
        reps = int(np.ceil(n / len(m))) + 1
        m = np.concatenate([m] * reps)
    m = m[:n].copy()
    t = np.arange(n) / SR
    fade = np.clip(t / 1.0, 0, 1) * np.clip((TOTAL - t) / MUSIC_FADE_OUT, 0, 1)
    return m * fade[:, None], src


def build_audio(wav_path):
    """Голос 100% • SFX 35% • музика −22 dB. Шум оригінальних кліпів прибрано повністю."""
    n = int(round(TOTAL * SR))
    voice = np.zeros((n, 2), np.float32)
    for sc in SCENES:
        i0 = int(sc["start"] * SR)
        if NO_VOICE:
            continue
        v = decode_audio(HERE / "voice" / f"{sc['key']}.wav")[: n - i0]
        voice[i0:i0 + len(v)] += v
    if NO_VOICE:
        voice[:] = 0
        v_peak = db(VOICE_RMS_DB + 12)  # умовний пік «голосу» як опорний рівень для SFX
    else:
        peak_lin = np.max(np.abs(voice))
        v_rms = rms_db(voice, gate=peak_lin * 0.03)
        voice *= db(VOICE_RMS_DB - v_rms)
        v_peak = np.max(np.abs(voice))

    sfx = np.zeros_like(voice)
    seed = 0
    for e in ELEMENTS:
        if e.sfx is None:
            continue
        seed += 1
        clip = g.sfx_whoosh(seed=seed) if e.sfx == "whoosh" else g.sfx_click(seed=seed)
        clip = clip / (np.max(np.abs(clip)) + 1e-9) * v_peak * SFX_REL
        st = e.t_in - 0.12 if e.sfx == "whoosh" else e.t_in + 0.08
        i0 = max(0, int(st * SR))
        i1 = min(n, i0 + len(clip))
        sfx[i0:i1] += clip[: i1 - i0]

    music, src = music_track(n)
    full = music[int(1.0 * SR):max(int(1.0 * SR) + 1, n - int(MUSIC_FADE_OUT * SR))]
    # без голосу музика — основна доріжка (−20 dB RMS), SFX 35% поверх неї
    music *= db((VOICE_RMS_DB if NO_VOICE else VOICE_RMS_DB + MUSIC_REL_DB) - rms_db(full))

    out = (voice + sfx + music).astype(np.float32)
    raw = HERE / "_pre.wav"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                    str(raw)], input=out.tobytes(), check=True)
    meas = subprocess.run(["ffmpeg", "-i", str(raw), "-af", "ebur128", "-f", "null", "-"],
                          capture_output=True, text=True).stderr
    lufs = float([l for l in meas.splitlines() if l.strip().startswith("I:")][-1].split()[1])
    gain = (-16.0 if NO_VOICE else TARGET_LUFS) - lufs  # одне статичне підсилення — баланс доріжок не змінюється
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af",
                    f"volume={gain:.2f}dB,alimiter=limit=0.84:attack=5:release=60:level=disabled",
                    str(wav_path)], check=True)
    raw.unlink(missing_ok=True)
    return {"music_source": src, "voice": not NO_VOICE, "voice_rms_db": VOICE_RMS_DB,
            "music_rel_db": round(rms_db(full * db(VOICE_RMS_DB + MUSIC_REL_DB - rms_db(full))) - VOICE_RMS_DB, 1),
            "sfx_peak_rel": SFX_REL, "master_gain_db": round(gain, 2)}


def main():
    build_overlays()
    wav = HERE / "_mix.wav"
    mixinfo = build_audio(wav)
    print("Мікс:", mixinfo)
    layout = {"mix": mixinfo, "safe": SAFE, "size": [W, H], "duration": TOTAL,
              "scenes": [{k: v for k, v in s.items()} for s in SCENES],
              "elements": [{"name": e.name, "box": [e.x, e.y, e.x + e.img.width, e.y + e.img.height],
                            "text": e.is_text} for e in ELEMENTS]}
    enc = subprocess.Popen(
        ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", "-i", str(wav), "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
         "-profile:v", "high", "-c:a", "aac", "-b:a", "192k",
         "-ar", str(SR), "-movflags", "+faststart", "-shortest", str(OUT)], stdin=subprocess.PIPE)
    i = 0
    for sc in SCENES:
        rd = ClipReader(sc)
        n = int(round(sc["dur"] * FPS))
        for _ in range(n):
            tt = i / FPS
            base = rd.next()
            enc.stdin.write(compose(base, tt, sc).tobytes())
            i += 1
            if i % 90 == 0:
                print(f"кадр {i}/{N}", flush=True)
        rd.p.stdout.close()
        rd.p.wait()
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("ffmpeg error")
    wav.unlink(missing_ok=True)
    xs = [b for b in SUB_BOXES]
    layout["subtitle_box_union"] = [min(b[0] for b in xs), min(b[1] for b in xs), max(b[2] for b in xs),
                                    max(b[3] for b in xs)] if xs else None
    (HERE / "layout.json").write_text(json.dumps(layout, ensure_ascii=False, indent=1))
    print(f"Готово: {OUT} ({TOTAL:.2f} с)")


if __name__ == "__main__":
    if "--preview" in sys.argv:
        build_overlays()
        SP = Path(sys.argv[sys.argv.index("--preview") + 1])
        ims = []
        for tt in [float(x) for x in sys.argv[sys.argv.index("--preview") + 2].split(",")]:
            sc = next(s for s in SCENES if s["start"] <= tt < s["start"] + s["dur"])
            rel = tt - sc["start"]
            src = find_src(sc["clip"])
            raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{sc['a'] + rel * sc['speed']:.3f}", "-i", str(src),
                                  "-frames:v", "1", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{GRADE}",
                                  "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
            ims.append(compose(Image.frombytes("RGB", (W, H), raw), tt, sc).resize((360, 640)))
        sheet = Image.new("RGB", (360 * len(ims), 640))
        for j, im in enumerate(ims):
            sheet.paste(im, (j * 360, 0))
        sheet.save(SP)
        print([(s["key"], round(s["start"], 2), round(s["dur"], 2), round(s["speed"], 2)) for s in SCENES])
    else:
        main()
