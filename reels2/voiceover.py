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
SCENES = {
    "s1": [  # хук — повільно, з натиском, потім швидше
        ("Почніть рахувати свій бізнес,", "-6%", "+6Hz", "+0%", 0.18),
        ("перш ніж запускати таргет.", "+6%", "-2Hz", "+0%", 0.0),
    ],
    "s2": [  # перелік: кожен пункт трохи вище — напруга наростає
        ("Типовий сценарій:", "+0%", "+4Hz", "+0%", 0.22),
        ("закупили товар,", "+8%", "+0Hz", "+0%", 0.08),
        ("поставили націнку на око,", "+8%", "+4Hz", "+0%", 0.08),
        ("і запустили рекламу.", "+4%", "+9Hz", "+0%", 0.0),
    ],
    "s3": [  # розчарування → іронічне питання → серйозна відповідь
        ("Продажів немає.", "-4%", "-6Hz", "+0%", 0.12),
        ("Бюджет злито.", "-6%", "-9Hz", "+0%", 0.3),
        ("Винен таргетолог?", "+0%", "+14Hz", "+0%", 0.38),
        ("Насправді,", "-8%", "-4Hz", "+0%", 0.08),
        ("бізнес прогорів ще до реклами.", "+2%", "-2Hz", "+0%", 0.16),
        ("У цифрах.", "-12%", "-8Hz", "+0%", 0.0),
    ],
    "s4": [  # спокійно-експертно, перелік з паузами
        ("Тому перед запуском я рахую три речі:", "+4%", "+2Hz", "+0%", 0.22),
        ("середній чек і собівартість,", "+6%", "+5Hz", "+0%", 0.1),
        ("граничну ціну ліда,", "+6%", "+7Hz", "+0%", 0.1),
        ("та повторні продажі.", "+2%", "+2Hz", "+0%", 0.0),
    ],
    "s5": [  # висновок з наголосом і бадьорий заклик
        ("Таргет дає трафік,", "+4%", "+4Hz", "+0%", 0.06),
        ("але прибуток робить", "+2%", "+0Hz", "+0%", 0.05),
        ("математика.", "-12%", "-6Hz", "+0%", 0.35),
        ("Хочете так само?", "+4%", "+12Hz", "+0%", 0.15),
        ("Пишіть мені в директ!", "+6%", "+10Hz", "+5%", 0.0),
    ],
}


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
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        str(OUT / f"{key}.wav")], input=audio.tobytes(), check=True)
        text = " ".join(p[0] for p in phrases)
        res.append({"key": key, "text": text, "words": words})
        print(key, f"{len(audio) / SR:.2f} с, {len(words)} слів")
    (HERE / "timings.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))

asyncio.run(main())
