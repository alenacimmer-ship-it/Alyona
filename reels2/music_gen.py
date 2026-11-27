#!/usr/bin/env python3
"""Запасний фоновий трек: м'який теплий ембієнт із тихим піаніно (numpy + scipy).

Без різких атак: повільні пади, приглушене піаніно, м'який реверб, ФНЧ 3.5 кГц.
Запуск окремо: python3 reels2/music_gen.py 40  → reels2/music/generated_ambient.wav
"""
import sys
from pathlib import Path

import numpy as np
from scipy import signal

# Cmaj9 – Am7 – Fmaj7 – G6sus: теплі «lo-fi» акорди
CHORDS = [
    [48, 55, 59, 62, 64],
    [45, 52, 55, 60, 64],
    [41, 48, 52, 57, 60],
    [43, 50, 55, 59, 62],
]
BAR = 4.0  # секунд на акорд (~60 BPM)


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def pad_voice(f, dur, sr, rng):
    t = np.arange(int(dur * sr)) / sr
    det = [0.0, 0.18, -0.21]
    x = sum(np.sin(2 * np.pi * (f + d) * t + rng.uniform(0, 6.28)) for d in det)
    x += 0.25 * np.sin(2 * np.pi * 2 * f * t)  # трохи обертону — тепліше
    att, rel = 1.6, 1.8
    env = np.minimum(1, t / att) * np.minimum(1, (dur - t) / rel)
    return x * np.clip(env, 0, 1) / len(det)


def piano_note(f, dur, sr, vel=0.5):
    t = np.arange(int(dur * sr)) / sr
    x = (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 3)
         + 0.12 * np.sin(2 * np.pi * 3 * f * t) * np.exp(-t * 5))
    env = np.minimum(1, t / 0.012) * np.exp(-t * 1.3)  # м'яка атака, довге згасання
    return x * env * vel


def reverb_ir(sr, length=2.6, seed=3):
    rng = np.random.default_rng(seed)
    n = int(length * sr)
    t = np.arange(n) / sr
    ir = rng.normal(0, 1, (n, 2)) * np.exp(-t * 2.4)[:, None]
    ir[: int(0.01 * sr)] = 0
    return ir / np.sqrt(np.sum(ir ** 2, axis=0))


def ambient(duration, sr=48_000, seed=11):
    rng = np.random.default_rng(seed)
    n = int(duration * sr)
    dry = np.zeros((n, 2))
    t0, k = 0.0, 0
    # пади
    while t0 < duration:
        ch = CHORDS[k % len(CHORDS)]
        seg = sum(pad_voice(hz(m), BAR + 1.8, sr, rng) for m in ch) / len(ch)
        i0 = int(t0 * sr)
        i1 = min(n, i0 + len(seg))
        pan = 0.5 + 0.15 * np.sin(k)
        dry[i0:i1, 0] += seg[: i1 - i0] * (1 - pan) * 0.9
        dry[i0:i1, 1] += seg[: i1 - i0] * pan * 0.9
        # тихе піаніно: 3 ноти арпеджіо на акорд, на октаву вище
        for j, step in enumerate((0.0, 1.0, 2.25)):
            m = ch[(j * 2 + k) % len(ch)] + 12
            note = piano_note(hz(m), 3.2, sr, vel=0.22 + 0.06 * rng.random())
            s = int((t0 + step + rng.uniform(0, 0.05)) * sr)
            e = min(n, s + len(note))
            if s < n:
                p = 0.35 + 0.3 * rng.random()
                dry[s:e, 0] += note[: e - s] * (1 - p)
                dry[s:e, 1] += note[: e - s] * p
        t0 += BAR
        k += 1
    # м'який бас
    t = np.arange(n) / sr
    root = np.array([hz(CHORDS[int(x // BAR) % 4][0] - 12) for x in t])
    phase = 2 * np.pi * np.cumsum(root) / sr
    dry += (0.18 * np.sin(phase) * (0.8 + 0.2 * np.sin(t * 0.7)))[:, None]

    wet = np.stack([signal.fftconvolve(dry[:, c], reverb_ir(sr)[:, c])[:n] for c in range(2)], 1)
    out = 0.65 * dry + 0.55 * wet
    sos = signal.butter(2, 3500, "low", fs=sr, output="sos")
    out = signal.sosfilt(sos, out, axis=0)
    sos = signal.butter(2, 45, "high", fs=sr, output="sos")
    out = signal.sosfilt(sos, out, axis=0)
    fade = np.minimum(1, t / 1.5)
    out *= fade[:, None]
    return (out / (np.max(np.abs(out)) + 1e-9) * 0.7).astype(np.float32)


if __name__ == "__main__":
    import wave
    dur = float(sys.argv[1]) if len(sys.argv) > 1 else 40
    sr = 48_000
    x = ambient(dur, sr)
    out = Path(__file__).resolve().parent / "music" / "generated_ambient.wav"
    out.parent.mkdir(exist_ok=True)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes((x * 32767).astype(np.int16).tobytes())
    print(out)
