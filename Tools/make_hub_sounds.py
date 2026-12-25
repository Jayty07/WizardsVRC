#!/usr/bin/env python3
"""The hub's own small sounds, made from nothing (no recordings): Assets/WizardsVRC/Audio/Hub/*.wav

    python3 Tools/make_hub_sounds.py

Chime (a star chime's bar, the note A5: the bars play it at other speeds for their own notes), Knock (three raps on a door), Tick (a piece landing),
Dice (two dice rattling), Door (a latch and a creak), Splash (into the sea), Firework (up, and a burst), Curtain (the starlight curtain drawn),
Whistle (a steamer's, three pipes a little out of tune), Draw (a brass bell struck once, hard), Clang (a tin target hit), Keys (a ring of them,
lifted off its hook)."""
import os
import wave

import numpy as np

SR = 32000
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Assets', 'WizardsVRC', 'Audio', 'Hub')
rng = np.random.default_rng(7)


def t(s):
    return np.arange(int(SR * s)) / SR


def save(name, x, peak=.8):
    x = np.asarray(x, float); x = x / (np.abs(x).max() + 1e-9) * peak; n = min(len(x), 200); x[-n:] *= np.linspace(1, 0, n)
    os.makedirs(OUT, exist_ok=True)
    with wave.open(os.path.join(OUT, name + '.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())
    print(name, '%.2f s' % (len(x) / SR))


def low(x, hz):
    """A gentle low-pass, twice over."""
    a = 1 - np.exp(-2 * np.pi * hz / SR); y = np.array(x, float)
    for _ in range(2):
        s = 0.0; o = np.empty_like(y)
        for i, v in enumerate(y):
            s += a * (v - s); o[i] = s
        y = o
    return y


def put(x, y, at):
    i = int(at * SR); n = min(len(y), len(x) - i); x[i:i + n] += y[:n]


def wood(hz, decay, s=.16, hiss=.25):
    u = t(s); return np.sin(2 * np.pi * hz * u * (1 + .15 * np.exp(-u * 60))) * np.exp(-u * decay) + hiss * low(rng.normal(size=len(u)), hz * 3) * np.exp(-u * decay * 2.5)


u = t(3.0); f = 880.0
save('Chime', sum(a * np.sin(2 * np.pi * f * r * u + p) * np.exp(-u * d) for r, a, d, p in ((1, 1, 1.5, 0), (1.002, .5, 1.6, 1), (2.76, .42, 3.2, .4), (5.40, .20, 6.5, .9), (8.93, .08, 12, 0))) * np.minimum(1, u * 400))
x = np.zeros(int(SR * .8)); [put(x, wood(h, 34) * v, a) for a, h, v in ((0.0, 210, 1), (.17, 200, .8), (.34, 215, 1))]; save('Knock', x)
save('Tick', wood(620, 55, .12, .4), .6)
x = np.zeros(int(SR * 1.2)); [put(x, wood(rng.uniform(900, 1700), 90, .06, .6) * rng.uniform(.3, 1) * (1 - .5 * a), a) for a in np.sort(rng.uniform(0, 1.0, 17))]; save('Dice', x, .6)
x = np.zeros(int(SR * .9)); put(x, wood(330, 60, .08, .6), 0); v = t(.6); put(x, .35 * low(np.sign(np.sin(2 * np.pi * np.cumsum(70 + 35 * np.sin(v * 9) + 14 * v) / SR)) * rng.uniform(.6, 1, len(v)), 900) * np.sin(np.pi * v / .6) ** .5, .1); put(x, wood(240, 45, .12, .5) * .8, .74); save('Door', x, .6)
v = t(1.3); save('Splash', low(rng.normal(size=len(v)), 2600) * np.exp(-v * 3.2) * np.minimum(1, v * 60) + .5 * low(rng.normal(size=len(v)), 500) * np.exp(-v * 2.2), .7)
v = t(2.6); up = np.sin(2 * np.pi * np.cumsum(500 + 900 * np.minimum(v, .8)) / SR) * np.exp(-((v - .45) / .3) ** 2) * .16; b = np.where(v > .85, 1, 0) * np.exp(-np.maximum(0, v - .85) * 4.2); boom = low(rng.normal(size=len(v)), 420) * b * 3 + .30 * low(rng.normal(size=len(v)), 5000) * np.where(v > 1.05, 1, 0) * np.exp(-np.maximum(0, v - 1.05) * 2.4) * (rng.random(len(v)) > .86); save('Firework', up + boom, .85)
v = t(1.4); save('Curtain', sum(.4 * np.sin(2 * np.pi * h * v) * np.exp(-np.maximum(0, v - a) * 4.5) * (v > a) for a, h in zip(np.linspace(0, .5, 7), (1046, 1318, 1568, 1760, 2093, 2637, 3136))) + .22 * low(rng.normal(size=len(v)), 3800) * np.sin(np.pi * v / 1.4) ** 2, .5)
v = t(3.2); env = np.minimum(1, v * 5) * np.where(v < 2.5, 1, np.exp(-(v - 2.5) * 7)); bend = 1 - .05 * np.exp(-v * 5) - .05 * np.maximum(0, v - 2.5); breath = low(rng.normal(size=len(v)), 3000) * .30
save('Whistle', env * (sum(a * (np.sin(2 * np.pi * np.cumsum(h * bend) / SR) + .28 * np.sin(4 * np.pi * np.cumsum(h * bend) / SR + p)) * (1 + .05 * np.sin(2 * np.pi * 5.3 * v + p)) for h, a, p in ((294, 1, 0), (349.5, .85, 1), (442, .7, 2))) + breath), .75)
v = t(1.6); save('Draw', sum(a * np.sin(2 * np.pi * 1320 * r * v) * np.exp(-v * d) for r, a, d in ((1, 1, 3.4), (1.51, .5, 5), (2.43, .5, 7), (3.9, .3, 12))) + .5 * low(rng.normal(size=len(v)), 5000) * np.exp(-v * 90), .8)
v = t(.9); save('Clang', sum(a * np.sin(2 * np.pi * h * v + a) * np.exp(-v * d) for h, a, d in ((523, 1, 8), (811, .8, 9), (1377, .6, 12), (2210, .5, 17), (3420, .3, 26))) + .8 * low(rng.normal(size=len(v)), 4200) * np.exp(-v * 70), .7)
x = np.zeros(int(SR * .9))
for a in np.sort(rng.uniform(0, .5, 13)):
    v = t(.3); h = rng.uniform(2300, 4600); put(x, sum(g * np.sin(2 * np.pi * h * r * v) * np.exp(-v * d) for r, g, d in ((1, 1, 26), (1.48, .5, 34), (2.31, .3, 48))) * rng.uniform(.25, 1) * np.minimum(1, v * 3000), a)
save('Keys', x, .5)
