"""The dungeon sigil's warning tick (Audio/UI), original synthesis, 44.1 kHz mono 16-bit.

    Sigil_Warn.wav   one of the last five seconds before a party is taken in: a hard rap on stone under a short,
                     slightly sour bell, so it reads as "get ready", not as a clock (0.55 s). DungeonSigil plays it a
                     little higher each second.

    python3 Tools/make_sigil_sounds.py Assets/WizardsVRC/Audio/UI      (needs numpy)
"""
import os
import sys
import wave

import numpy as np

SR = 44100
rng = np.random.default_rng(1206)


def env(t, attack, decay):
    return np.minimum(1.0, t / max(attack, 1e-5)) * np.exp(-t / decay)


def rap(t, amp):
    """A knuckle on stone: a burst of noise, low-passed by a running mean, over a quick falling thump."""
    n = rng.standard_normal(len(t))
    n = np.convolve(n, np.ones(6) / 6.0, mode="same")
    n /= np.max(np.abs(n)) + 1e-9
    thump = np.sin(2 * np.pi * (150.0 * t - 220.0 * t * t).clip(min=0.0)) * env(t, 0.001, 0.05)
    return amp * (0.6 * n * env(t, 0.0005, 0.012) + thump)


def bell(t, f, amp, decay):
    """A small alarm bell: inharmonic partials, the second one a touch flat so two of them beat."""
    s = np.zeros_like(t)
    for ratio, a in ((1.0, 1.0), (1.985, 0.5), (2.74, 0.42), (4.1, 0.2), (5.33, 0.12)):
        s += a * np.sin(2 * np.pi * f * ratio * t + rng.uniform(0, 6.28)) * env(t, 0.002, decay / (1 + ratio * 0.3))
    return amp * s


def write(path, s):
    s = s / (np.max(np.abs(s)) + 1e-9) * 0.85
    fade = int(0.012 * SR)
    s[-fade:] *= np.linspace(1, 0, fade)
    data = (s * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    print("wrote", path, "%.2f s" % (len(s) / SR))


def main(out):
    os.makedirs(out, exist_ok=True)
    t = np.arange(int(0.55 * SR)) / SR
    warn = rap(t, 0.8) + bell(t, 587.0, 0.9, 0.16) + bell(t, 440.0, 0.35, 0.22)
    write(os.path.join(out, "Sigil_Warn.wav"), warn)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Assets/WizardsVRC/Audio/UI")
