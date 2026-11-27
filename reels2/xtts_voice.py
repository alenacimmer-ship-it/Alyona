#!/usr/bin/env python3
"""Озвучка клонованим голосом авторки (XTTS-v2, донавчений на українській).

Модель: mouseyy/xttsv2-ukrainian_22012 (Hugging Face) → /home/user/models/xtts_uk
Зразок голосу: reels2/voice_ref/ref_clean.wav (очищений від шуму)
Фрази та паузи беруться з reels2/voiceover.py (SCENES), тож сценарій один.
Таймінги слів для субтитрів оцінюються за кількістю складів у фразі.

Запуск: python3 reels2/xtts_voice.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np
import torch

HERE = Path(__file__).resolve().parent
MODEL = Path("/home/user/models/xtts_uk")
REF = HERE / "voice_ref" / "ref_clean.wav"
OUT = HERE / "voice"
SR_OUT = 48_000

src = (HERE / "voiceover.py").read_text()
ns = {}
exec(src[src.index("SCENES = {"):src.index("# Теплий")], ns)  # лише словник фраз
SCENES = ns["SCENES"]

# легке «полірування» живого голосу: без відлуння, лише чистота і рівність
POLISH = ("highpass=f=80,deesser=i=0.3,"
          "acompressor=threshold=-20dB:ratio=2:attack=15:release=200,"
          "equalizer=f=200:t=q:w=1:g=1.5")

SEEDS = [7, 11, 23, 42, 77, 101, 5, 13, 31, 57, 89, 144]
CACHE = HERE / "voice_cache"  # обрані варіанти фраз (не в git)
_ASR = None


def norm(t):
    return re.sub(r"[^а-яіїєґ]", "", t.lower().replace("ё", "е"))


def clarity(x, sr, text):
    """Наскільки точно Whisper розпізнає фразу (0..1)."""
    global _ASR
    import difflib
    from faster_whisper import WhisperModel
    if _ASR is None:
        _ASR = WhisperModel("medium", device="cpu", compute_type="int8", cpu_threads=4)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-",
                          "-ar", "16000", "-f", "f32le", "-"], input=x.tobytes(), capture_output=True).stdout
    segs, _ = _ASR.transcribe(np.frombuffer(raw, np.float32), language="uk", beam_size=5)
    heard = " ".join(s_.text.strip() for s_ in segs)
    return difflib.SequenceMatcher(None, norm(text), norm(heard)).ratio(), heard


VOWELS = set("аеєиіїоуюяАЕЄИІЇОУЮЯ")


def syllables(w):
    return max(1, sum(c in VOWELS for c in w))


def trim(x, sr, thr_db=-40):
    win = int(0.02 * sr)
    env = np.sqrt(np.convolve(x ** 2, np.ones(win) / win, "same"))
    idx = np.where(20 * np.log10(env + 1e-9) > thr_db + 20 * np.log10(np.max(env) + 1e-9) + 0)[0]
    if not len(idx):
        return x
    a = max(0, idx[0] - int(0.03 * sr))
    b = min(len(x), idx[-1] + int(0.08 * sr))
    return x[a:b]


def main():
    from TTS.tts.configs.xtts_config import XttsConfig
    import TTS.tts.models.xtts as xtts_mod
    from TTS.tts.models.xtts import Xtts

    def ffmpeg_load(path, sampling_rate):  # замість torchaudio/torchcodec
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", str(sampling_rate),
                              "-f", "f32le", "-"], capture_output=True, check=True).stdout
        a = torch.from_numpy(np.frombuffer(raw, np.float32).copy())[None]
        return a.clamp_(-1, 1)

    xtts_mod.load_audio = ffmpeg_load

    from TTS.tts.layers.xtts import tokenizer as tok_mod
    _orig_pre = tok_mod.VoiceBpeTokenizer.preprocess_text

    def preprocess_uk(self, txt, lang):  # бібліотека не знає «uk» — проста нормалізація
        if lang == "uk":
            txt = txt.lower().replace("’", "'").replace("ʼ", "'").replace("«", "").replace("»", "")
            return re.sub(r"\s+", " ", txt).strip()
        return _orig_pre(self, txt, lang)

    tok_mod.VoiceBpeTokenizer.preprocess_text = preprocess_uk

    torch.set_num_threads(4)
    cfg = XttsConfig()
    cfg.load_json(str(MODEL / "config.json"))
    model = Xtts.init_from_config(cfg)
    model.load_checkpoint(cfg, checkpoint_path=str(MODEL / "best_model.pth"),
                          vocab_path=str(MODEL / "vocab.json"), use_deepspeed=False)
    model.eval()
    lat, spk = model.get_conditioning_latents(audio_path=[str(REF)], gpt_cond_len=20, max_ref_length=30)
    sr = cfg.audio.output_sample_rate

    OUT.mkdir(exist_ok=True)
    only = sys.argv[1:] or list(SCENES)
    res = {r["key"]: r for r in json.loads((HERE / "timings.json").read_text())} \
        if (HERE / "timings.json").exists() else {}
    log = []
    for key in only:
        parts, words, t = [np.zeros(int(0.08 * sr), np.float32)], [], 0.08
        for text, rate, pitch, vol, gap in SCENES[key]:
            # «Темп» edge-tts → speed XTTS (м'яко, без крайнощів)
            r = int(rate.replace("%", "")) / 100
            speed = float(np.clip(1.08 + r * 0.5, 0.98, 1.12))
            import hashlib
            hkey = hashlib.md5(f"{text}|{speed}".encode()).hexdigest()[:12]
            cf = CACHE / f"{hkey}.npz"
            best = None
            if cf.exists():
                d = np.load(cf, allow_pickle=True)
                best = (float(d["score"]), d["x"], str(d["heard"]), int(d["seed"]))
            for seed in ([] if best and best[0] >= 0.95 else SEEDS):
                torch.manual_seed(seed)
                o = model.inference(text, "uk", lat, spk, temperature=0.45, length_penalty=1.0,
                                    repetition_penalty=6.0, top_k=30, top_p=0.8, speed=speed,
                                    enable_text_splitting=False)
                cand = trim(np.asarray(o["wav"], np.float32), sr)
                score, heard = clarity(cand, sr, text)
                if best is None or score > best[0]:
                    best = (score, cand, heard, seed)
                if score >= 0.97:
                    break
            score, x, heard, seed = best
            CACHE.mkdir(exist_ok=True)
            np.savez(cf, x=x, score=score, heard=heard, seed=seed)
            log.append({"scene": key, "text": text, "heard": heard, "score": round(score, 3), "seed": seed})
            ws = re.findall(r"[\w'’ʼ-]+", text)
            syl = np.array([syllables(w) for w in ws], float)
            dur = len(x) / sr - 0.1
            edges = np.concatenate([[0], np.cumsum(syl) / syl.sum()]) * dur
            for w, a, b in zip(ws, edges[:-1], edges[1:]):
                words.append({"w": w, "t0": t + a + 0.03, "t1": t + b})
            parts += [x, np.zeros(int(gap * sr), np.float32)]
            t += len(x) / sr + gap
            print(f"  {key}: «{text}» → «{heard}» ({score:.2f}) {len(x) / sr:.2f} с", flush=True)
        audio = np.concatenate(parts + [np.zeros(int(0.15 * sr), np.float32)])
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-",
                        "-af", POLISH, "-ar", str(SR_OUT), str(OUT / f"{key}.wav")],
                       input=audio.tobytes(), check=True)
        res[key] = {"key": key, "text": " ".join(p[0] for p in SCENES[key]), "words": words}
        print(key, f"{len(audio) / sr:.2f} с", flush=True)
    (HERE / "voice_clarity.json").write_text(json.dumps(log, ensure_ascii=False, indent=1))
    (HERE / "timings.json").write_text(json.dumps([res[k] for k in SCENES if k in res], ensure_ascii=False,
                                                  indent=1))


if __name__ == "__main__":
    main()
