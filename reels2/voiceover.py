#!/usr/bin/env python3
"""Жіноча озвучка з інтонацією (uk-UA-PolinaNeural, edge-tts).

Кожна сцена складається з коротких фраз; для кожної фрази задано власні
висоту (pitch), темп (rate), гучність і паузу після неї — так виходять
питальна інтонація, наголоси, перелік «з підйомом» і енергійний заклик.
Таймінги слів зберігаються для караоке-субтитрів.

Запуск: SSL_CERT_FILE=/root/.ccr/ca-bundle.crt python3 reels2/voiceover.py
"""
import asyncio
import json
import os
import subprocess
from pathlib import Path

import numpy as np
import edge_tts

HERE = Path(__file__).resolve().parent
OUT = HERE / "voice"
VOICE = "uk-UA-PolinaNeural"
SR = 48_000

# (фраза, rate, pitch, volume, пауза після, с)
# Ніжна подача: повільніший темп, тихіше, плавні (не різкі) зміни висоти, довші паузи
SCENES = {
    "s1": [
        ("Почніть рахувати свій бізнес...", "-12%", "+3Hz", "-8%", 0.42),
        ("перш ніж запускати таргет.", "-8%", "-1Hz", "-10%", 0.0),
    ],
    "s2": [
        ("Типовий сценарій.", "-10%", "+2Hz", "-8%", 0.45),
        ("Закупили товар,", "-6%", "+1Hz", "-10%", 0.22),
        ("поставили націнку на око,", "-6%", "+3Hz", "-10%", 0.22),
        ("і запустили рекламу.", "-8%", "+5Hz", "-10%", 0.0),
    ],
    "s3": [
        ("Продажів немає.", "-12%", "-3Hz", "-12%", 0.3),
        ("Бюджет злито.", "-14%", "-5Hz", "-14%", 0.5),
        ("Винен таргетолог?", "-8%", "+8Hz", "-8%", 0.55),
        ("Насправді...", "-16%", "-2Hz", "-12%", 0.3),
        ("бізнес прогорів ще до реклами.", "-8%", "+0Hz", "-10%", 0.32),
        ("У цифрах.", "-16%", "-4Hz", "-12%", 0.0),
    ],
    "s4": [
        ("Тому перед запуском я рахую три речі.", "-8%", "+1Hz", "-10%", 0.45),
        ("Середній чек і собівартість,", "-6%", "+3Hz", "-10%", 0.28),
        ("граничну ціну ліда,", "-6%", "+4Hz", "-10%", 0.28),
        ("та повторні продажі.", "-8%", "+1Hz", "-10%", 0.0),
    ],
    "s5": [
        ("Таргет дає трафік,", "-8%", "+3Hz", "-10%", 0.2),
        ("але прибуток робить...", "-10%", "+1Hz", "-10%", 0.18),
        ("математика.", "-18%", "-3Hz", "-8%", 0.55),
        ("Хочете так само?", "-6%", "+7Hz", "-8%", 0.3),
        ("Пишіть мені в директ.", "-6%", "+5Hz", "-6%", 0.0),
    ],
}

# Теплий, м'який тембр: менше різкості на 3–8 кГц, трохи тепла на 200 Гц,
# легка компресія і ледь чутний «кімнатний» відзвук
SOFT = ("equalizer=f=220:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1.2:g=-3,"
        "highshelf=f=7000:g=-5,deesser=i=0.4,"
        "acompressor=threshold=-22dB:ratio=2.2:attack=20:release=250,"
        "aecho=0.85:0.5:28|47:0.10|0.06")


async def phrase(text, rate, pitch, volume):
    kw = dict(voice=VOICE, rate=rate, pitch=pitch, volume=volume, boundary="WordBoundary")
    if os.environ.get("HTTPS_PROXY"):
        kw["proxy"] = os.environ["HTTPS_PROXY"]
    audio, words = b"", []
    async for ch in edge_tts.Communicate(text, **kw).stream():
        if ch["type"] == "audio":
            audio += ch["data"]
        elif ch["type"] == "WordBoundary":
            words.append({"w": ch["text"], "t0": ch["offset"] / 1e7,
                          "t1": (ch["offset"] + ch["duration"]) / 1e7})
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", "-", "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         input=audio, capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32), words


async def main():
    OUT.mkdir(exist_ok=True)
    res = []
    for key, phrases in SCENES.items():
        parts, words, t = [], [], 0.08
        parts.append(np.zeros(int(0.08 * SR), np.float32))
        for text, rate, pitch, vol, gap in phrases:
            pcm, ws = await phrase(text, rate, pitch, vol)
            a = max(0.0, ws[0]["t0"] - 0.04)
            b = ws[-1]["t1"] + 0.12  # хвіст останнього слова
            seg = pcm[int(a * SR):int(b * SR)].copy()
            ramp = int(0.01 * SR)
            seg[:ramp] *= np.linspace(0, 1, ramp)
            seg[-ramp * 3:] *= np.linspace(1, 0, ramp * 3)
            for w in ws:
                words.append({"w": w["w"], "t0": t + w["t0"] - a, "t1": t + w["t1"] - a})
            parts += [seg, np.zeros(int(gap * SR), np.float32)]
            t += len(seg) / SR + gap
        audio = np.concatenate(parts)
        audio = np.concatenate([audio, np.zeros(int(0.15 * SR), np.float32)])  # хвіст для відзвуку
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", SOFT, str(OUT / f"{key}.wav")], input=audio.tobytes(), check=True)
        text = " ".join(p[0] for p in phrases)
        res.append({"key": key, "text": text, "words": words})
        print(key, f"{len(audio) / SR:.2f} с, {len(words)} слів")
    (HERE / "timings.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))

asyncio.run(main())
