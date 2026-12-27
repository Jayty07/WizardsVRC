#!/usr/bin/env python3
"""Dressed stone, paving, hewn timber and plaster: the surfaces most walls and floors are made of. 64 x 64, three versions of each
(X, X_B, X_C) that fit against one another whichever way they fall: the game picks one for every repeat.

    python3 Tools/make_masonry.py [--look out.png]

Every stone has a tone of its own, a lit lip and a shaded foot, and what runs over a tile's edge is the same in all three versions.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_hub_textures import N, X, Y, noise, quant          # noqa: E402

TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Assets', 'WizardsVRC', 'Textures')


def col(*v):
    return np.array(v, float)


def mix(im, c, k):
    k = np.clip(k, 0, 1)[..., None]; im[:] = im * (1 - k) + col(*c) * k


def dim(im, k, on=None):
    im *= (np.where(on, k, 1.0) if on is not None else np.asarray(k, float))[..., None]


def off(x, y):
    """How far every texel is from a place, the short way round."""
    return (X + .5 - x + N / 2) % N - N / 2, (Y + .5 - y + N / 2) % N - N / 2


def inside(margin=6):
    """1 well inside the tile, 0 at its edges: where versions may differ."""
    e = np.minimum(np.minimum(X, N - 1 - X), np.minimum(Y, N - 1 - Y)); return np.clip((e - margin + 3) / 3.0, 0, 1)


def path(pts, w=.7, seed=0, wild=1.0):
    """How much of every texel a wandering line covers."""
    r = np.random.default_rng(seed); P = [np.array(pts[0], float)]
    for a, b in zip(pts, pts[1:]):
        a, b = np.array(a, float), np.array(b, float); n = max(2, int(np.linalg.norm(b - a) / 3)); d = (b - a) / np.linalg.norm(b - a); P += [a + (b - a) * k / n + np.array([-d[1], d[0]]) * (r.uniform(-1, 1) * wild if k < n else 0) for k in range(1, n + 1)]
    k = np.zeros((N, N))
    for a, b in zip(P, P[1:]):
        d = b - a; l = d @ d; u = np.clip(((X + .5 - a[0]) * d[0] + (Y + .5 - a[1]) * d[1]) / l, 0, 1); k = np.maximum(k, np.clip(1.25 - np.hypot(X + .5 - a[0] - u * d[0], Y + .5 - a[1] - u * d[1]) / w, 0, 1))
    return k


def crack(im, pts, seed=0, deep=.55):
    k = path(pts, .62, seed); dim(im, 1 - (1 - deep) * k); dim(im, 1 + .13 * np.roll(np.roll(k, 1, 0), 1, 1) * (k < .2))


def moss(im, x, y, r, seed=0, flat=.62):
    """A cushion of moss: soft edged, lit from above."""
    dx, dy = off(x, y); q = np.hypot(dx, dy / flat) + (noise(16, 50 + seed) - .5) * r * .9; mix(im, (.50, .60, .42), (q < r) * .78); mix(im, (.66, .76, .50), ((q < r * .72) & (dy < .5)) * .62); dim(im, .84, (q >= r) & (q < r + 1.1) & (dy > 0))


def sprig(im, pts, leaves, seed=0):
    """A sprig of ivy: a thin stem, and leaves with points to them."""
    k = path(pts, .55, seed, .6); mix(im, (.36, .40, .30), k * .75)
    for n, (x, y, s, a) in enumerate(leaves):
        dx, dy = off(x, y); c, q = math.cos(a), math.sin(a); u, v = dx * c + dy * q, -dx * q + dy * c; m = (np.abs(v) < s * .72 * np.clip(1 - np.abs(u) / s, 0, 1) + .25) & (np.abs(u) < s); g = 1.0 + .12 * ((n * 7) % 3 - 1); sh = np.roll(np.roll(m, 1, 0), 1, 1) & ~m; dim(im, .80, sh); mix(im, (.34 * g, .54 * g, .34 * g), m * .95); mix(im, (.52 * g, .72 * g, .44 * g), (m & (v < -.1)) * .75)


def blocks(rects, tones, joint, seed, spread=.045, lip=1.075, foot=.86, soft=.05):
    """Stones (x, y, w, h), any of which may run over the edge: a picture of them. tones: one colour each."""
    im = np.tile(col(*joint), (N, N, 1)); body = np.zeros((N, N), bool)
    for (x, y, w, h), t in zip(rects, tones):
        u, v = (X - x) % N, (Y - y) % N; on = (u < w) & (v < h); m = on & (u >= 1) & (v >= 1); corner = m & ((np.minimum(u - 1, w - 1 - u) + np.minimum(v - 1, h - 1 - v)) < 1); k = np.ones((N, N)); k = np.where(v == 1, lip, k); k = np.where((u == 1) & (v > 1), lip * .975, k); k = np.where(v == h - 1, foot, k); k = np.where((u == w - 1) & (v < h - 1), foot * 1.05, k); k = k * (1.02 - .055 * (v / h)); im[m] = (col(*t) * k[..., None])[m]; mix(im, joint, corner * .62); body |= m & ~corner
    g = np.random.default_rng(seed + 9).random((N, N)); dim(im, np.where(body, 1 + (noise(16, seed) - .5) * soft * 2 + (noise(8, seed + 1) - .5) * soft + (g - .5) * .035, 1.0)); dim(im, .93, body & (g > .965)); return im


def runs_over(q):
    x, y, w, h = q; return x + w > N or y + h > N or x == 0 or y == 0 or x + w == N or y + h == N


def tones_of(rects, palette, seed, spread, version):
    """A colour for every stone: those at the edge keep theirs in every version."""
    out = []
    for k, q in enumerate(rects):
        r = np.random.default_rng(seed * 100 + k * 7 + (0 if runs_over(q) else 1000 * version)); out.append(col(*palette[int(r.integers(len(palette)))]) * r.uniform(1 - spread, 1 + spread))
    return out


# ------------------------------------------------------------------ walls: coursed stone, no two courses alike
COURSES = ((11, (4, 21, 45)), (10, (13, 31, 52)), (12, (2, 26, 42)), (9, (9, 30, 55)), (12, (5, 19, 41)), (10, (16, 36, 58)))


def ashlar(change=()):
    """The stones of a wall. change: (course, joint) left out, or (course, joint, +n) moved: only joints well inside."""
    out, y = [], 0
    for k, (h, J) in enumerate(COURSES):
        J = [j + next((c[2] for c in change if len(c) == 3 and c[:2] == (k, i)), 0) for i, j in enumerate(J) if (k, i) not in change]; out += [(a, y, (b - a) % N or N, h) for a, b in zip(J, J[1:] + J[:1])]; y += h
    return out


def CastleStone(version):
    P = ((.95, .905, .865), (.935, .875, .875), (.885, .85, .915), (.915, .885, .865), (.965, .94, .92)); Q = ashlar([(), ((2, 1, 3),), ((3, 1, -4), (1, 1, 3))][version]); im = blocks(Q, tones_of(Q, P, 3, .05, version), (.50, .425, .555), 12)
    if version == 1:
        crack(im, ((24, 23), (28, 27), (26, 32)), 2, .66); moss(im, 41, 43.6, 3.2, 1)
    elif version == 2:                          # (one the mason signed)
        dx, dy = off(30, 48); a = np.arctan2(dx, -dy); k = np.abs((a / math.tau * 5) % 1 - .5) * 2; m = np.hypot(dx, dy) < 4.6 * (.44 + .56 * k); dim(im, .90, m); dim(im, 1.06, np.roll(np.roll(m, 1, 0), 1, 1) & ~m)
    return im


# ------------------------------------------------------------------ what's dressed smooth: arches, columns, sills
def Marble(version):
    im = np.tile(col(.955, .925, .905), (N, N, 1)); dim(im, .955 + .085 * noise(4, 61)); mix(im, (.90, .86, .93), noise(8, 62) * .34); r = np.random.default_rng(64); inn = inside(5)
    t = (noise(4, 63) - .5) * 15
    for c, w, k, base in (((.79, .735, .82), 1.0, .62, 10), ((.84, .785, .85), .7, .46, 43)):              # (a vein climbs a whole tile as it crosses one)
        d = np.abs((Y - X - base + t + N / 2) % N - N / 2); a = np.clip(1.35 - d / w, 0, 1) * (.45 + .75 * noise(8, 65)); mix(im, c, a * k); mix(im, (1, .985, .97), np.roll(a, 1, 0) * (a < .15) * .45)
    if version:
        P = (((14, 40), (24, 34), (30, 38), (43, 30)), ((18, 14), (27, 22), (26, 34), (38, 47)))[version - 1]; k = path(P, .7, 5 + version, 1.4) * inn; mix(im, (.93, .80, .60) if version == 1 else (.80, .75, .84), k * .55)
    dim(im, 1 + (np.random.default_rng(67).random((N, N)) - .5) * .03); return im


# ------------------------------------------------------------------ underfoot: flags of every size
def flags(seed=0, cell=8):
    """The square of a floor, filled with flags two to four hands wide that run on over its edges: the best of many tries."""
    n = N // cell; best = None
    for s in range(seed, seed + 1500):
        r = np.random.default_rng(s); full = np.zeros((n, n), bool); out = []; small = 0
        for shapes in (((4, 2), (3, 3), (4, 3)), ((3, 2), (2, 3)), ((2, 2),), ((2, 1), (1, 2)), ((1, 1),)):
            for w, h in shapes * 2:
                for y, x in r.permutation(n * n).reshape(-1, 1) // [n, 1] % n:
                    c = ([(y + b) % n for a in range(w) for b in range(h)], [(x + a) % n for a in range(w) for b in range(h)])
                    if not full[c].any() and (w * h < 6 or r.random() < .35):
                        full[c] = True; out.append((int(x) * cell, int(y) * cell, w * cell, h * cell)); small += {1: 6, 2: 1}.get(w * h, 0)
        if full.all() and (best is None or small < best[0]):
            best = (small, out)
    return best[1]


def RingPave(version, _kept={}):
    Q = _kept.setdefault('q', flags(5)); P = ((.86, .775, .745), (.765, .72, .80), (.865, .805, .715), (.80, .75, .765), (.835, .745, .765)); im = blocks(Q, tones_of(Q, P, 21, .055, version), (.44, .375, .455), 24, foot=.88, soft=.075); big = [q for q in Q if not runs_over(q)]; big.sort(key=lambda q: -q[2] * q[3])
    if version == 1:
        x, y, w, h = big[0]; crack(im, ((x + w * .25, y + 2), (x + w * .45, y + h * .5), (x + w * .38, y + h - 2)), 4, .6); moss(im, x + w, y + h - .5, 3.4, 5, .8)
    elif version == 2:                          # (a star cut into one of them, a brass stud in its heart)
        x, y, w, h = big[min(1, len(big) - 1)]; dx, dy = off(x + w / 2 + .5, y + h / 2 + .5); a = np.arctan2(dx, -dy); k = np.abs((a / math.tau * 4) % 1 - .5) * 2; m = np.hypot(dx, dy) < min(w, h) * .40 * (.30 + .70 * k ** 1.3); dim(im, .86, m); dim(im, 1.09, np.roll(np.roll(m, 1, 0), 1, 1) & ~m); mix(im, (.90, .72, .42), (np.hypot(dx, dy) < 1.2) * .9)
    return im


# ------------------------------------------------------------------ timber: its grain runs up the picture (the game lays it along whatever it's on: HubMerge.cs, Grained)
def Timber(version):
    knots = ((), ((22, 37, 3.4),), ((43, 24, 2.8),))[version]; bend_ = np.zeros((N, N))
    for x, y, s in knots:                       # (the grain goes round a knot)
        dx, dy = off(x, y); bend_ += np.sign(dx) * s * 1.5 * np.exp(-(dy / (s * 2.4)) ** 2 - (np.abs(dx) / (s * 2.6)) ** 1.4)
    lines = np.zeros((N, N)); r = np.random.default_rng(71); u = X + .5 - bend_ + 1.5 * np.sin(Y * math.tau / N + X * math.tau / N) + 2.2 * (noise(4, 74) - .5)
    for n, a, q in ((5, .52, 0), (9, .30, 1), (16, .20, 2)):
        lines += a * np.sin(u * math.tau / N * n + 2.4 * noise(4, 75 + q) + r.uniform(0, 6))
    im = np.tile(col(.655, .53, .445), (N, N, 1)); dim(im, 1 + .085 * lines); dim(im, .86, lines < -.62); dim(im, 1.075, lines > .66)
    side = X % 32; dim(im, np.where(side < 1, .74, np.where(side < 2, 1.09, np.where(side > 30, .90, 1))))          # (split and squared: two faces to a repeat)
    for k in range(9):                          # the marks the adze left across it
        x, y, w = r.uniform(3, 29) + 32 * (k % 2), r.uniform(0, N), r.uniform(5, 10); dx, dy = off(x, y); m = (np.abs(dx) < w / 2) & (np.abs(dy + dx * r.uniform(-.2, .2)) < .75); dim(im, .90, m); dim(im, 1.07, np.roll(m, 1, 0) & ~m)
    for x, y, s in knots:
        dx, dy = off(x, y); d = np.hypot(dx, dy * .80); mix(im, (.40, .29, .245), (d < s) * .80); dim(im, 1.16, (d < s) & (d > s * .62)); mix(im, (.27, .19, .175), (d < s * .40) * .85)
    if version == 2:
        crack(im, ((14, 40), (15, 47), (13.5, 55)), 8, .62)
    dim(im, 1 + (np.random.default_rng(73).random((N, N)) - .5) * .05); return im


# ------------------------------------------------------------------ plaster, and what's under it
def Stucco(version):
    im = np.tile(col(.945, .92, .88), (N, N, 1)); dim(im, .955 + .075 * noise(4, 81)); r = np.random.default_rng(82)
    for k in range(34):                          # strokes of the trowel
        x, y = r.uniform(0, N, 2); R, a0, w = r.uniform(5, 11), r.uniform(0, math.tau), r.uniform(.5, 1.1); dx, dy = off(x, y); d = np.abs(np.hypot(dx, dy) - R); a = (np.arctan2(dy, dx) - a0) % math.tau; dim(im, 1 - .035 * np.clip(1 - d / w, 0, 1) * (a < w)); dim(im, 1 + .03 * np.clip(1 - np.abs(d - 1) / w, 0, 1) * (a < w))
    if version == 1:                             # (a piece has come off: brick behind it)
        dx, dy = off(35, 31); q = np.hypot(dx * .78, dy) + (noise(16, 83) - .5) * 9; m = q < 10.5; row = np.floor((dy + 20) / 4).astype(int); u = (dx + 40 + (row % 2) * 5) % 10; v = (dy + 20) % 4; b = np.tile(col(.70, .53, .465), (N, N, 1)); t = 1 + (np.random.default_rng(84).random(400) - .5) * .22; dim(b, t[(row * 13 + ((dx + 40 + (row % 2) * 5) // 10).astype(int)) % 400]); dim(b, 1.10, v < 1.2); mix(b, (.79, .72, .665), ((u < 1) | (v >= 3)) * .85); dim(b, .92 + .08 * noise(16, 85)); im[m] = b[m]; up = m & ~np.roll(m, 1, 0); left = m & ~np.roll(m, 1, 1); dim(im, .66, up); dim(im, .78, left & ~up); low = ~m & np.roll(m, 1, 0); right = ~m & np.roll(m, 1, 1); dim(im, 1.05, low | right)
    elif version == 2:
        crack(im, ((20, 12), (25, 22), (22, 33), (30, 43), (28, 51)), 6, .74); crack(im, ((22, 33), (14, 38)), 7, .78); moss(im, 44, 46, 3.6, 7, .8)
    dim(im, 1 + (np.random.default_rng(86).random((N, N)) - .5) * .022); return im


MEAN = {'CastleStone': (225, 214, 212), 'Marble': (233, 222, 222.5), 'RingPave': (179, 163, 160.4), 'Timber': (132.6, 110, 92), 'Stucco': (230.7, 225.4, 213)}          # how light each is all in all: what tints it counts on that
ALL = {'Hub/CastleStone': CastleStone, 'Hub/Marble': Marble, 'Hub/RingPave': RingPave, 'Street/Timber': Timber, 'Street/Stucco': Stucco}


def main(look=None):
    done = {}
    for name, f in ALL.items():
        V = [np.clip(f(k), 0, 1) for k in range(3)]; edge = inside(3) <= 0
        for k in (1, 2):                         # (whatever a version does, its rim is the first's)
            V[k][edge] = V[0][edge]
        k = col(*MEAN[name.split('/')[1]]) / 255 / V[0].reshape(-1, 3).mean(0); done[name] = [quant(np.clip(v * k, 0, 1)) for v in V]
        for v, end in zip(done[name], ('', '_B', '_C')):
            Image.fromarray(v).save(os.path.join(TEX, name + end + '.png'))
    if look:
        r = np.random.default_rng(3); g = 6 * N; o = Image.new('RGB', (len(done) * (g + 8), g + 8 + N * 2), (30, 26, 30))
        for i, V in enumerate(done.values()):
            [o.paste(Image.fromarray(V[int(r.integers(3))]), (i * (g + 8) + 4 + a * N, 4 + b * N)) for a in range(6) for b in range(6)]; [o.paste(Image.fromarray(V[k]).resize((N * 2, N * 2), 0), (i * (g + 8) + 4 + k * N * 2, g + 8)) for k in range(3)]
        o.save(look)


if __name__ == '__main__':
    main(sys.argv[sys.argv.index('--look') + 1] if '--look' in sys.argv else None)
