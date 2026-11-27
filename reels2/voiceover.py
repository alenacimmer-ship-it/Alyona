#!/usr/bin/env python3
"""Жіноча озвучка (uk-UA-PolinaNeural через edge-tts) з таймінгами слів для субтитрів.
Запуск: SSL_CERT_FILE=... python3 reels2/voiceover.py  → reels2/voice/*.mp3 + timings.json
"""
import asyncio, json, os
from pathlib import Path
import edge_tts

HERE = Path(__file__).resolve().parent
OUT = HERE / "voice"
VOICE = "uk-UA-PolinaNeural"
RATE = "+6%"

SCENES = [
    ("s1", "Почніть рахувати свій бізнес, перш ніж запускати таргет."),
    ("s2", "Типовий сценарій: закупили товар, поставили націнку на око і запустили рекламу."),
    ("s3", "Продажів немає, бюджет злито. Винен таргетолог? Насправді бізнес прогорів ще до реклами, у цифрах."),
    ("s4", "Тому перед запуском я рахую три речі: середній чек і собівартість, граничну ціну ліда та повторні продажі."),
    ("s5", "Таргет дає трафік, але прибуток робить математика. Хочете так само? Пишіть мені в директ."),
]


async def one(key, text):
    kw = dict(voice=VOICE, rate=RATE, boundary="WordBoundary")
    if os.environ.get("HTTPS_PROXY"):
        kw["proxy"] = os.environ["HTTPS_PROXY"]
    com = edge_tts.Communicate(text, **kw)
    words = []
    with open(OUT / f"{key}.mp3", "wb") as f:
        async for ch in com.stream():
            if ch["type"] == "audio":
                f.write(ch["data"])
            elif ch["type"] == "WordBoundary":
                words.append({"w": ch["text"], "t0": ch["offset"] / 1e7,
                              "t1": (ch["offset"] + ch["duration"]) / 1e7})
    return {"key": key, "text": text, "words": words}


async def main():
    OUT.mkdir(exist_ok=True)
    res = [await one(k, t) for k, t in SCENES]
    (HERE / "timings.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    for r in res:
        print(r["key"], len(r["words"]), "слів, до", r["words"][-1]["t1"], "с")

asyncio.run(main())
