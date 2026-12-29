#!/usr/bin/env python3
"""Every room of Starfall Castle has a floor and a wallpaper of its own (and a few have ceilings): 128 x 128, three versions of each
(X, X_B, X_C) that fit against one another whichever way they fall: the game picks one for every repeat.

    python3 Tools/make_rooms.py [--look out.png] [Name ..]

The little pictures on them (paws, keys, suits, notes ..) are the ones that rise off things in the game: blender/psxkit/sprites.py.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, 'blender'))
from psxkit.paint import stamp                                 # noqa: E402

OUT = os.path.join(HERE, '..', 'Assets', 'WizardsVRC', 'Textures', 'Rooms')
N = 128
Y, X = np.mgrid[0:N, 0:N] + .5
TAU = math.tau


def C(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255


def blank(c):
    return np.tile(C(c), (N, N, 1))


def mix(im, c, k):
    k = np.clip(k, 0, 1)[..., None]; im[:] = im * (1 - k) + (C(c) if isinstance(c, str) else c) * k


def dim(im, k, on=None):
    im *= (np.where(on, k, 1.0) if on is not None else np.asarray(k, float))[..., None]


def off(x, y):
    """How far every texel is from a place, the short way round."""
    return (X - x + N / 2) % N - N / 2, (Y - y + N / 2) % N - N / 2


def noise(cells, seed):
    r = np.random.default_rng(seed); g = r.random((cells, cells)); u, v = X / N * cells, Y / N * cells; i, j = u.astype(int) % cells, v.astype(int) % cells; f, h = u % 1, v % 1; f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h); q = lambda a, b: g[b % cells, a % cells]
    return (q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - h) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * h


def clouded(seed, a=.10, b=.06):
    """A tone that wanders, for whatever's been washed, waxed or walked on."""
    return 1 + (noise(4, seed) - .5) * 2 * a + (noise(16, seed + 1) - .5) * 2 * b


def lit(im, w, up=1.16, down=.80):
    """A lip of light along the top of what's covered, a shade under it."""
    on = w > .5; dim(im, up, on & ~np.roll(np.roll(on, 1, 0), 1, 1)); dim(im, down, ~on & np.roll(np.roll(on, 1, 0), 1, 1))


def put(im, pic, x, y, size, c, frame=0, turn=0, k=1.0, edge=True, flip=False):
    """One of the little pictures, this big, wherever it's wanted."""
    dx, dy = off(x, y); q = math.radians(turn); u, v = dx * math.cos(q) + dy * math.sin(q), -dx * math.sin(q) + dy * math.cos(q); w = stamp(pic, (-u if flip else u) / size * 2, -v / size * 2, frame); mix(im, c, (w > .45) * k); edge and lit(im, (w > .45) * 1.0, 1.10, .86); return w > .45


def line(im, pts, w, c, k=1.0, dash=None):
    """A line from place to place (w wide), the short way round; dash: (on, off)."""
    far = np.full((N, N), 1e9); run = 0.0
    for a, b in zip(pts, pts[1:]):
        a, b = np.array(a, float), np.array(b, float); m = max(1, int(np.linalg.norm(b - a) // 40) + 1)
        for i in range(m):
            p, q = a + (b - a) * i / m, a + (b - a) * (i + 1) / m; d = q - p; l = float(d @ d); dx, dy = off(*((p + q) / 2)); t = np.clip((dx * d[0] + dy * d[1]) / max(l, 1e-6), -.5, .5); r = np.hypot(dx - t * d[0], dy - t * d[1]); s = run + (t + .5) * math.sqrt(l)
            if dash:
                r = np.where(s % sum(dash) < dash[0], r, 1e9)
            far = np.minimum(far, r); run += math.sqrt(l)
    m = np.clip(w / 2 + .5 - far, 0, 1); mix(im, c, m * k); return far


def ring(im, x, y, r, w, c, k=1.0, part=None):
    dx, dy = off(x, y); d = np.abs(np.hypot(dx, dy) - r); m = np.clip(w / 2 + .5 - d, 0, 1)
    if part:
        a = np.degrees(np.arctan2(dy, dx)) % 360; m = np.where((a - part[0]) % 360 < (part[1] - part[0]) % 360, m, 0)
    mix(im, c, m * k)


def disc(im, x, y, r, c, k=1.0, squash=1.0, lip=True):
    dx, dy = off(x, y); m = np.hypot(dx, dy / squash) < r; mix(im, c, m * k); lip and lit(im, m * 1.0, 1.12, .88); return m


def cells(P):
    """Whose each texel is (of so many places), and how far it is from the next one's."""
    P = np.asarray(P, float); D = np.stack([np.hypot(*off(x, y)) for x, y in P]); o = np.partition(D, 1, axis=0); return D.argmin(0), (o[1] - o[0]) / 2


def hexes(nx, ny):
    return cells([((i + .5 * (j % 2) + .25) * N / nx, (j + .5) * N / ny) for j in range(ny) for i in range(nx)])


def over(q):
    """Does it run over the edge of the tile (so that every version must have it the same)?"""
    x, y, w, h = q; return x <= 0 or y <= 0 or x + w >= N or y + h >= N


def slabs(Q, tones, joint, seed, version, gap=2, spread=.05, lip=1.12, foot=.85, soft=.05, chip=True):
    """Whatever's laid in rectangles (x, y, w, h): each with a tone of its own, a lit lip and a shaded foot."""
    im = blank(joint); body = np.zeros((N, N), bool)
    for k, (x, y, w, h) in enumerate(Q):
        r = np.random.default_rng(seed * 100 + k * 7 + (0 if over((x, y, w, h)) else 1000 * version)); t = C(tones[int(r.integers(len(tones)))]) * r.uniform(1 - spread, 1 + spread); u, v = (X - .5 - x) % N, (Y - .5 - y) % N; m = (u >= gap) & (u < w) & (v >= gap) & (v < h)
        if chip:
            m &= ~((np.minimum(u - gap, w - 1 - u) + np.minimum(v - gap, h - 1 - v)) < 1)
        s = np.where(v < gap + 1, lip, np.where(u < gap + 1, (1 + lip) / 2, np.where(v >= h - 1, foot, np.where(u >= w - 1, (1 + foot) / 2, 1)))); im[m] = (t * s[..., None])[m]; body |= m
    dim(im, np.where(body, 1 + (noise(16, seed) - .5) * soft * 2 + (noise(32, seed + 1) - .5) * soft, 1)); return im, body


def flags(seed, cell=16):
    """A square of paving in all sorts of sizes, that runs on over its own edges."""
    n = N // cell; best = None
    for s in range(seed, seed + 900):
        r = np.random.default_rng(s); full = np.zeros((n, n), bool); out = []; small = 0
        for shapes in (((3, 2), (2, 3)), ((2, 2),), ((2, 1), (1, 2)), ((1, 1),)):
            for w, h in shapes * 2:
                for q in r.permutation(n * n):
                    y, x = int(q) // n, int(q) % n; c = ([(y + b) % n for a in range(w) for b in range(h)], [(x + a) % n for a in range(w) for b in range(h)])
                    if not full[c].any() and (w * h < 5 or r.random() < .4):
                        full[c] = True; out.append((x * cell, y * cell, w * cell, h * cell)); small += {1: 6, 2: 1}.get(w * h, 0)
        if full.all() and (best is None or small < best[0]):
            best = (small, out)
    return best[1]


def boards(n, tones, joint, seed, version, across=False, ends=2, spread=.06, grain=.10, pegs=False, gap=1):
    """Floorboards, n to a tile, end to end any old how, their grain along them."""
    w = N // n; Q = []
    for k in range(n):
        r = np.random.default_rng(seed + k * 13); J = sorted(int(v) for v in (r.integers(0, N // 8, 1) * 8 + np.arange(ends) * (N // ends)) % N); Q += [(k * w, a, w, (b - a) % N or N) for a, b in zip(J, J[1:] + J[:1])]
    T = slice(None); im, body = slabs(Q, tones, joint, seed, version, gap=gap, spread=spread, lip=1.10, foot=.90, soft=.0, chip=False); g = np.zeros((N, N))
    for k, (x, y, bw, h) in enumerate(Q):
        r = np.random.default_rng(seed * 3 + k); u, v = (X - .5 - x) % N, (Y - .5 - y) % N; m = (u < bw) & (v < h); wob = 1.3 * np.sin(Y * TAU / N * int(r.integers(1, 3)) + r.uniform(0, 6)); g = np.where(m, np.sin((u + wob) * r.uniform(1.0, 1.9) + r.uniform(0, 6)) + .5 * np.sin((u - wob) * 3.1 + r.uniform(0, 6)), g)
    dim(im, np.where(body, 1 + grain * .5 * g, 1)); dim(im, np.where(body & (g < -1.15), .86, 1))
    if pegs:
        for x, y, bw, h in Q:
            for q in (4, h - 4):
                for p in (w * .28, w * .74):
                    disc(im, x + p + .5, y + q, 1.3, '#2a1a18', .75, lip=False)
    return im.transpose(1, 0, 2).copy() if across else im


def ogee(w, h, x0=0.0, y0=0.0):
    """How far every texel is from a net of leaf-shaped meshes, w wide and h high (their middles at x0 + w/2, y0 + h/2, and half a mesh on)."""
    s = (1 - np.cos((Y - y0) / h * TAU)) / 2 * w / 2; e = np.abs(math.pi / h * w / 2 * np.sin((Y - y0) / h * TAU)); far = np.full((N, N), 1e9)
    for q in (-1, 1):
        d = (X - x0 - q * s + w / 2) % w - w / 2; far = np.minimum(far, np.abs(d) / np.hypot(1, e))
    return far


def net(im, d, w, c, k=1.0):
    mix(im, c, np.clip(w / 2 + .5 - d, 0, 1) * k)


def cloth(im, seed=0, k=.045):
    """The weave of it: thread over thread."""
    dim(im, 1 + k * np.where((X.astype(int) + Y.astype(int)) % 2 == 0, 1, -1) * .5 + (np.random.default_rng(seed).random((N, N)) - .5) * k)


def grit(im, seed=0, k=.05):
    dim(im, 1 + (np.random.default_rng(seed).random((N, N)) - .5) * k)


# ------------------------------------------------------------------ little drawings of their own
def cup(im, x, y, s, c, what='#fff6e4', tea='#a8603a'):
    """A teacup on its saucer."""
    dx, dy = off(x, y); u, v = dx / s, dy / s; b = (v > -.42) & (v < .38) & (np.abs(u) < .52 - .34 * np.clip((v + .1) / .5, 0, 1) ** 2); h = (np.abs(np.hypot((u - .58), (v + .10) * 1.05) - .20) < .075) & (u > .42); d = np.hypot(u, (v - .46) / .20) < .70
    for m, q in ((h, c), (d, c), (b, c)):
        mix(im, q, m * 1.0); lit(im, m * 1.0, 1.10, .84)
    mix(im, tea, (np.hypot(u / .46, (v + .40) / .10) < 1) * 1.0); mix(im, what, b & (np.abs(v - .02) < .07))


def berry(im, x, y, s):
    dx, dy = off(x, y); u, v = dx / s, dy / s; m = (np.abs(u) < .46 * np.sqrt(np.clip(1 - ((v + .10) / .58) ** 2, 0, 1)) * np.where(v > 0, 1 - .45 * np.clip(v / .5, 0, 1), 1)) & (v > -.42); mix(im, '#e8404e', m * 1.0); lit(im, m * 1.0, 1.18, .84); mix(im, '#ffd070', m & ((np.floor(dx / 2.6) * 2 + np.floor(dy / 2.6)) % 4 == 0) & (np.abs(dx % 2.6 - 1.3) < .9) & (np.abs(dy % 2.6 - 1.3) < .9))
    a = np.arctan2(dy + s * .38, dx); r = np.hypot(dx, dy + s * .38); mix(im, '#5aa850', (r < s * (.20 + .16 * np.cos(a * 5 + .4))) * 1.0)


def cloud(x, y, s, seed=0):
    """How much of every texel a cloud covers."""
    r = np.random.default_rng(seed); m = np.zeros((N, N), bool)
    for u, v, q in ((0, 0, .34), (-.36, .08, .24), (.36, .07, .25), (-.16, -.16, .26), (.18, -.14, .25)):
        dx, dy = off(x + (u + r.uniform(-.04, .04)) * s, y + (v + r.uniform(-.03, .03)) * s); m |= np.hypot(dx, dy) < q * s
    return m & (off(x, y)[1] < .20 * s)


def sheep(im, x, y, s, flip=False):
    q = -1 if flip else 1
    for u in (-.22, -.06, .14, .28):
        line(im, ((x + q * u * s, y + .12 * s), (x + q * (u * 1.25) * s, y + .42 * s)), 1.6, '#4a4468')
    m = cloud(x, y, s, 3); mix(im, '#fff8f0', m * 1.0); lit(im, m * 1.0, 1.0, .82); mix(im, '#d8d0ec', (m & ~np.roll(m, -2, 0)) * .8); disc(im, x + q * .50 * s, y - .08 * s, .15 * s, '#5a5078', squash=1.2, lip=False); line(im, ((x + q * .42 * s, y - .16 * s), (x + q * .34 * s, y - .10 * s)), 1.8, '#5a5078')


def book(im, x, y, s, c='#fff0d0'):
    dx, dy = off(x, y); u, v = dx / s, dy / s; a = np.abs(u); top = -.24 + .10 * np.sin(np.clip(a / .5, 0, 1) * math.pi) * -1; m = (a < .52) & (v > top) & (v < top + .50); mix(im, '#8a3a34', (a < .57) & (v > top + .04) & (v < top + .57)); mix(im, c, m * 1.0); dim(im, .72, m & (a < .035)); dim(im, .74, m & (((v - top) * s) % 3.4 < 1) & (a > .09) & (a < .44) & (v - top > .09) & (v - top < .43))


def splat(im, x, y, s, c, seed):
    r = np.random.default_rng(seed); dx, dy = off(x, y); a = np.arctan2(dy, dx); d = np.hypot(dx, dy); q = s * (.62 + .16 * np.sin(a * 5 + r.uniform(0, 6)) + .12 * np.sin(a * 8 + r.uniform(0, 6)) + .08 * np.sin(a * 13 + r.uniform(0, 6))); m = d < q
    for k in range(7):
        b, l = r.uniform(0, TAU), s * r.uniform(.95, 1.5); ex, ey = off(x + math.cos(b) * l, y + math.sin(b) * l); m |= np.hypot(ex, ey) < s * r.uniform(.05, .15)
    mix(im, c, m * .94); lit(im, m * 1.0, 1.12, .88)


def swan(im, x, y, s, c='#ffffff', shade='#b8aed8', flip=False):
    q = -1 if flip else 1; dx, dy = off(x, y); u, v = q * dx / s, dy / s; b = (np.hypot((u + .06) / .44, (v - .14) / .22) < 1) | ((u < -.30) & (u > -.60) & (np.abs(v + .02 - (u + .30) * .7) < .10)); mix(im, c, b * 1.0); lit(im, b * 1.0, 1.0, .86); P = [(.26, .06), (.40, -.08), (.38, -.24), (.24, -.34), (.26, -.46), (.38, -.50)]; line(im, [(x + q * a * s, y + e * s) for a, e in P], s * .12, c); disc(im, x + q * .38 * s, y - .47 * s, s * .09, c, lip=False); line(im, ((x + q * .44 * s, y - .47 * s), (x + q * .58 * s, y - .42 * s)), s * .07, '#f0a050'); ring(im, x - q * .06 * s, y + .10 * s, .20 * s, 1.2, shade, 1, (20, 150) if q > 0 else (30, 160))


# ------------------------------------------------------------------ floors
FLOORS, PAPERS, CEILS = {}, {}, {}


def floor(mean):
    return lambda f: FLOORS.setdefault(f.__name__, (f, mean)) and f


def paper(mean):
    return lambda f: PAPERS.setdefault(f.__name__, (f, mean)) and f


def ceil(mean):
    return lambda f: CEILS.setdefault(f.__name__, (f, mean)) and f


@floor(150)
def SuitFloor(v):
    """The games room: basket-laid, a suit let into every other square."""
    im = np.zeros((N, N, 3)); q = 32; a, b = (X // q).astype(int), (Y // q).astype(int); up = (a + b) % 2 == 0; r = np.random.default_rng(5); T = r.random((4, 4, 4)); s = np.where(up, X % q, Y % q); k = (s // 8).astype(int); t = T[a, b, k]; im[:] = np.where(up[..., None], C('#c88a52'), C('#a8683c')) * (.90 + .20 * t)[..., None]; l = np.where(up, Y, X); dim(im, 1 + .06 * np.sin(s * 2.3 + 1.2 * np.sin(l * TAU / 32) + t * 9)); dim(im, .66, (s % 8 < 1)); dim(im, 1.10, (s % 8 >= 1) & (s % 8 < 2)); dim(im, .70, (X % q < 1) | (Y % q < 1))
    for n, (x, y) in enumerate(((48, 16), (112, 48), (16, 80), (80, 112), (80, 48), (48, 80))[:4 if v == 0 else 6]):
        dx, dy = off(x, y); m = np.abs(dx) + np.abs(dy) < 13.5; mix(im, '#3a2430', m * 1.0); mix(im, '#e0a850', (np.abs(np.abs(dx) + np.abs(dy) - 13) < 1.1) * 1.0); f = (n if over((x - 14, y - 14, 28, 28)) else n + v) % 4; put(im, 'suit', x, y, 15, '#e8585a' if f in (0, 2) else '#fff0d8', f, edge=False)
    return im


@floor(104)
def StaveFloor(v):
    """The music room: black boards, a stave let into them in brass that never ends, and whatever was being played."""
    im = boards(8, ('#5a4058', '#4c3650', '#64485c'), '#241828', 31, v, across=True, ends=1, grain=.12)
    for y in (22, 86):
        for k in range(5):
            line(im, ((0, y + k * 5), (64, y + k * 5), (128, y + k * 5)), 1.2, '#d8a850')
    for x, y, f, s in (((30, 30, 0, 22), (62, 34, 1, 24), (96, 92, 0, 22), (40, 98, 1, 24)), ((24, 32, 2, 34), (58, 30, 0, 22), (90, 28, 1, 24), (70, 96, 0, 22), (102, 94, 0, 22)), ((40, 28, 1, 24), (84, 34, 0, 22), (26, 96, 2, 34), (64, 92, 1, 24), (98, 98, 0, 22)))[v]:
        put(im, 'note', x, y, s, '#ffe9b0', f)
    return im


@floor(142)
def ReadFloor(v):
    """The long library: chevrons, one way and then the other, between strips of walnut."""
    q = 32; a = (X // q).astype(int); s = np.where(a % 2 == 0, X % q, q - X % q); t = (Y + s * .75) % N; k = (t // 8).astype(int); T = np.random.default_rng(12 + 0).random((4, 16)); im = np.tile(C('#b87e4c'), (N, N, 1)); mix(im, '#d09a60', T[a, k] * .85); dim(im, .90 + .20 * T[a, k]); dim(im, 1 + .07 * np.sin((t % 8) * 1.9 + T[a, k] * 9 + np.sin(s * .3))); dim(im, .68, t % 8 < 1); dim(im, 1.09, (t % 8 >= 1) & (t % 8 < 2)); e = np.minimum(X % q, q - X % q); mix(im, '#54362c', (e < 2.2) * 1.0); dim(im, 1.25, (X % q > 1) & (X % q < 2.2))
    for x, y, p, f in ((), ((64, 40, 'key', 0),), ((32, 88, 'moth', 1),))[v]:
        disc(im, x, y, 10, '#3e2a2c'); ring(im, x, y, 10, 1.2, '#e0b060'); put(im, p, x, y, 15, '#ffdc90', f, edge=False)
    return im


@floor(96)
def BookCarpet(v):
    """The round library: a green carpet with somebody's place kept in it."""
    im = blank('#2e6a54'); dim(im, clouded(41, .08, .05)); d = ogee(64, 128); net(im, d, 5, '#235244'); net(im, d, 1.8, '#d8b060'); L = [(32, 64), (96, 64), (0, 0), (64, 0)]; book(im, 32, 64, 26); book(im, 64, 0, 26); put(im, 'key', 96, 64, 24, '#e8c070', 0, 35); put(im, 'key', 0, 0, 24, '#e8c070', 0, 35)
    for x, y in ((32, 28), (96, 28), (32, 100), (96, 100), (0, 36), (64, 36), (0, 92), (64, 92)):
        put(im, 'leaf', x, y, 11, '#7ab878', 3, 0 if (x // 32) % 2 else 60, edge=False)
    if v == 1:
        put(im, 'moth', 64, 64, 20, '#ffe0a0', 1)
    elif v == 2:
        put(im, 'star', 64, 62, 15, '#ffe0a0', 0)
    cloth(im, 4, .09); return im


@floor(168)
def TeaTiles(v):
    """The kettle room: kitchen tiles, cream and rose, a cup on some."""
    Q = [(x * 32, y * 32, 32, 32) for y in range(4) for x in range(4)]; im = blank('#b08a80'); r = np.random.default_rng(51)
    for x, y, w, h in Q:
        a, b = x // 32, y // 32; u, t = X - x, Y - y; m = (u > 1) & (u < 31.2) & (t > 1) & (t < 31.2); m &= (np.minimum(u, 32 - u) + np.minimum(t, 32 - t)) > 4; c = C('#f6e2c8') if (a + b) % 2 == 0 else C('#d87a86'); im[m] = (c * r.uniform(.95, 1.05) * (1.06 - .14 * np.clip((u + t) / 64, 0, 1))[..., None])[m]; dim(im, 1.10, m & (t < 3)); dim(im, .88, m & (t > 29.5)); mix(im, '#ffffff', (m & (np.abs(u + t - 15) < 1.6) & (u > 4) & (t > 4)) * .5)
    for n, (x, y) in enumerate(((48, 48), (80, 80), (48, 112), (112, 48), (80, 16), (16, 80))):
        if (x // 32 + y // 32) % 2 == 0:
            f = (n + (v if not over((x - 16, y - 16, 32, 32)) else 0)) % 3; cup(im, x + .5, y + 2, 17, ('#5a9ac0', '#e8a04a', '#6ab088')[f]); f == 0 and put(im, 'steam', x, y - 10, 9, '#ffffff', 0, k=.7, edge=False)
    return im


@floor(170)
def BerryTiles(v):
    """The cake room: six-sided tiles, like a box of sweets."""
    i, e = hexes(5, 6); P = ('#fbe8cc', '#f2a8b0', '#fbe8cc', '#d8606e', '#bfe0c4'); r = np.random.default_rng(61); K = [P[(int(k % 5) + 2 * int(k // 5)) % 5] for k in range(30)]; im = np.array([C(k) * r.uniform(.95, 1.05) for k in K])[i]; dim(im, 1.05 - .10 * (Y % (N / 6)) / (N / 6)); mix(im, '#c89a90', (e < 1.1) * 1.0); dim(im, 1.10, (e >= 1.1) & (e < 2.2) & (np.roll(e, 1, 0) < e)); dim(im, .90, (e >= 1.1) & (e < 2.2) & (np.roll(e, -1, 0) < e))
    for n, (a, b) in enumerate((((1, 1), (3, 2), (2, 4)), ((2, 1), (1, 3), (3, 4)), ((3, 1), (2, 3), (1, 4)))[v]):
        x, y = (a + .5 * (b % 2) + .25) * N / 5, (b + .5) * N / 6; berry(im, x, y, 15) if n % 2 == 0 else put(im, 'heart', x, y, 12, '#e8606e' if K[b * 5 + a] != '#d8606e' else '#fff0dc', edge=False)
    return im


@floor(112)
def InnBoards(v):
    """The inn: wide old boards, pegged down, mended where they split."""
    im = boards(4, ('#8a5a3c', '#7a4c34', '#966644', '#6c4430'), '#2c1a1a', 71, v, ends=2, grain=.17, pegs=True, gap=2)
    if v == 1:                                                         # (a bow tie, let in across a crack)
        line(im, ((78, 40), (81, 56), (77, 74), (80, 92)), 1.3, '#2c1a1a')
        for y in (54, 78):
            dx, dy = off(79, y); m = (np.abs(dx) < 9) & (np.abs(dy) < 1.6 + np.abs(dx) * .42); mix(im, '#d8a468', m * 1.0); lit(im, m * 1.0)
    elif v == 2:
        for x, y, s in ((48, 60, 6), (82, 90, 4.6)):
            dx, dy = off(x, y); d = np.hypot(dx, dy * .74); mix(im, '#4a2c22', (d < s) * .85); mix(im, '#8a5a3c', ((d < s * .7) & (d > s * .42)) * .7); dim(im, .88, np.abs(d - s * 1.5) < .7)
    return im


@floor(92)
def LeafFloor(v):
    """The den: trodden earth and moss, and last autumn."""
    im = blank('#6a5040'); dim(im, clouded(81, .22, .14)); m = noise(8, 83) * .6 + noise(16, 84) * .4; mix(im, '#5c7a44', (m > .56) * .8); mix(im, '#7a9a54', ((m > .62) & (np.roll(m, 1, 0) < m)) * .7); r = np.random.default_rng(85); P = ('#c8702e', '#d8a03a', '#a8442e', '#8a6a34', '#6a8a48')
    for k in range(46):
        x, y, s, t, f, c = r.uniform(0, N), r.uniform(0, N), r.uniform(9, 16), r.uniform(0, 360), int(r.integers(4)), P[int(r.integers(5))]
        if not over((x - s / 2, y - s / 2, s, s)) and k > 24:
            q = np.random.default_rng(k * 3 + v); x, y, t, c = q.uniform(14, N - 14), q.uniform(14, N - 14), q.uniform(0, 360), P[int(q.integers(5))]
        put(im, 'leaf', x, y, s, c, f, t)
    for k in range(3):
        q = np.random.default_rng(90 + k + v * 7); x, y = q.uniform(20, 108, 2); disc(im, x, y, 3, '#a8743c'); disc(im, x, y - 2, 3.2, '#6a4a30', squash=.6)
    grit(im, 8, .14); return im


@floor(150)
def SplashBoards(v):
    """The studio: pale boards, and everything that's ever been dropped on them."""
    im = boards(8, ('#d0b490', '#c4a684', '#dcc29e'), '#7a6050', 101, v, across=True, ends=2, grain=.09); P = ('#e8504e', '#3a8ad0', '#ffc83a', '#5ab868', '#9a5ad0', '#f08ab8', '#ffffff', '#38c0b8')
    for k in range(9):                                                 # what's soaked in long since
        r = np.random.default_rng(110 + k); x, y = r.uniform(0, N, 2); dx, dy = off(x, y); mix(im, P[k % 8], (np.hypot(dx, dy) < r.uniform(1.4, 3.0)) * .55)
    r = np.random.default_rng(120 + v)
    for k in range(4 + v):
        splat(im, r.uniform(24, 104), r.uniform(24, 104), r.uniform(5, 10.5), P[int(r.integers(8))], 130 + k + v * 9)
    if v == 2:                                                         # (somebody walked through it)
        for k in range(4):
            put(im, 'paw', 34 + k * 18, 92 - k * 16 + (6 if k % 2 else 0), 12, '#3a8ad0', 0, 48, k=1 - .18 * k, edge=False)
    return im


@floor(78)
def HexGlass(v):
    """The bar at the top: glass, with the night under it."""
    i, e = hexes(5, 6); r = np.random.default_rng(141); T = r.random(30); im = np.array([C('#2a2468') * (.75 + .55 * t) for t in T])[i]; mix(im, '#1c3a78', noise(4, 142) * .6); L = {0: (), 1: (11, 18), 2: (12, 16, 23)}[v]
    for k in L:
        mix(im, ('#c85ae0', '#3ac0e0', '#7a6af8')[k % 3], (i == k) * .62)
    mix(im, '#8a7af0', np.clip(2.6 - e, 0, 1) * .85); mix(im, '#d8c8ff', np.clip(1.2 - e, 0, 1) * .9); dim(im, 1.0 + .22 * np.clip((e - 3) / 9, 0, 1) * (Y % (N / 6) < N / 12))
    for k in range(26):
        x, y = r.uniform(0, N, 2); mix(im, '#ffffff', (np.hypot(*off(x, y)) < r.uniform(.5, 1.0)) * r.uniform(.4, .9))
    for x, y, s in (((70, 60, 13),), ((44, 82, 11), (92, 40, 9)), ((66, 90, 11),))[v]:
        put(im, 'star', x, y, s, '#ffe9a0', 0, 12, edge=False)
    return im


_FLAGS = {}


@floor(118)
def StormSlate(v):
    """The storm class: wet slate, with copper run in where it was struck."""
    Q = _FLAGS.setdefault(1, flags(3)); im, b = slabs(Q, ('#7480a0', '#66708e', '#8490ae', '#5c6688'), '#34384e', 151, v, gap=2, soft=.08); dim(im, 1.0 + .10 * (noise(4, 152) > .62)); mix(im, '#a8c0e0', ((noise(8, 153) > .74) & b) * .28); Z = (((30, 20), (44, 34), (38, 42), (56, 58), (50, 66), (62, 80)), ((90, 22), (78, 40), (88, 46), (72, 66), (82, 72), (66, 98)), ((24, 88), (42, 78), (44, 90), (64, 74), (66, 88), (92, 66), (96, 78), (108, 70)))[v]; line(im, Z, 4.2, '#3a3040'); line(im, Z, 2.6, '#e08a4a'); line(im, Z, 1.0, '#ffd8a0')
    for x, y in (Z[0], Z[-1]):
        disc(im, x, y, 4, '#e08a4a'); disc(im, x, y, 1.8, '#ffd8a0', lip=False)
    return im


@floor(108)
def CryptFlags(v):
    """The class under the hill: flags that were something else's lids, moss between."""
    Q = _FLAGS.setdefault(2, flags(40)); im, b = slabs(Q, ('#8c80a4', '#7c7296', '#9a90ae', '#746a8c'), '#34304a', 161, v, gap=2, spread=.07, soft=.10); m = noise(16, 162) * .5 + noise(8, 163) * .5; mix(im, '#5a8a6a', (~b & (m > .48)) * .85); mix(im, '#6a9a74', (b & (m > .74)) * .7); big = sorted((q for q in Q if not over(q)), key=lambda q: -q[2] * q[3])
    x, y, w, h = big[v % len(big)]; x, y = x + w / 2 + 1, y + h / 2 + 1; s = min(w, h) * .72
    for d, c in ((1, '#c8c0dc'), (0, '#4c4464')):                       # cut into it
        put(im, ('moon', 'ghost', 'key')[v], x + d, y + d, s, c, edge=False)
    x, y, w, h = big[(v + 1) % len(big)]; line(im, ((x + 4, y + 5), (x + w * .5, y + h * .4), (x + w * .42, y + h * .7), (x + w * .7, y + h - 3)), 1.2, '#443c5c'); return im


@floor(140)
def SunMoonTiles(v):
    """The class where everything's weighed: day by night, night by day."""
    im = blank('#d8a850'); r = np.random.default_rng(171)
    for a in range(2):
        for b in range(2):
            u, t = (X - a * 64), (Y - b * 64); m = (u > 2) & (u < 62.5) & (t > 2) & (t < 62.5); day = (a + b) % 2 == 0; im[m] = C('#ecd0a0' if day else '#3e4280'); mix(im, '#f6e2bc' if day else '#4c5092', (m & (np.abs(u - 32) + np.abs(t - 32) < 30)) * 1.0); x, y = a * 64 + 32, b * 64 + 32
            if day:
                put(im, 'sun', x, y, 38, '#e0963a'); disc(im, x, y, 6.5, '#ffd070')
            else:
                put(im, 'moon', x + 1, y, 32, '#f4e4b0', 0, -18); [put(im, 'star', x + p, y + q, 7, '#f4e4b0', 0, k * 20, edge=False) for k, (p, q) in enumerate(((12, -13), (15, 6), (6, 15))[:1 + (v if not over((x - 32, y - 32, 64, 64)) else 2)])]
    for x, y in ((0, 0), (64, 0), (0, 64), (64, 64)):
        dx, dy = off(x, y); m = np.abs(dx) + np.abs(dy) < 9; mix(im, '#8a3a4a', m * 1.0); mix(im, '#e8b860', (np.abs(np.abs(dx) + np.abs(dy) - 9) < 1.2) * 1.0)
    if v:
        x, y = (96, 32) if v == 1 else (32, 96); put(im, ('drop', 'leaf')[v - 1], 64, 64, 9, '#ffe0a0', 0, edge=False)
    dim(im, clouded(172, .05, .04)); return im


@floor(132)
def ScaleMosaic(v):
    """The myth class: scales, row on row, the colour of whichever way it's lying."""
    im = blank('#3a2a3a'); r = np.random.default_rng(181); W, H = 32, 16; best = np.full((N, N), 1e9); K = np.zeros((N, N), int); U = np.zeros((N, N)); P = [C(c) for c in ('#2f8a86', '#48a890', '#d8a040', '#e8703e', '#c23e4a', '#e8703e', '#d8a040', '#48a890')]; T = []
    for row in range(8):
        for a in range(4):
            x, y = (a + .5 * (row % 2)) * W, row * H; dx, dy = off(x + W / 2, y); m = (np.hypot(dx, dy) < W / 2 - .4) & (dy >= -1) & (dy < W / 2); k = len(T); T.append(P[row] * np.random.default_rng(k + (0 if over((x, y, W, W / 2)) else 50 * v)).uniform(.86, 1.12)); key = -row if row else -8; e = np.hypot(dx, dy) / (W / 2); take = m & (dy < best); best = np.where(take, dy, best); K = np.where(take, k + 1, K); U = np.where(take, e, U)
    on = K > 0; im[on] = np.array([np.zeros(3)] + T)[K][on]; dim(im, 1.14 - .30 * U, on); dim(im, 1.22, on & (U > .80) & (U < .90)); dim(im, .52, on & (U >= .93)); dim(im, .90, on & (np.abs((X + Y) % 6 - 3) < .6))
    for k, (x, y, c) in enumerate((((48, 40, '#ffe08a'),), ((80, 56, '#ffe08a'), (32, 72, '#ffe08a')), ((64, 88, '#ffe08a'),))[v]):
        put(im, ('eye', 'flame', 'star')[(k + v) % 3], x + 16 * ((y // 16) % 2) - 0, y - 2, 13, c, 0, edge=False)
    return im


@floor(96)
def StarChart(v):
    """The observatory: slate, with everybody's orbit let into it in brass."""
    im = blank('#38467c'); dim(im, clouded(191, .12, .06)); r = np.random.default_rng(192)
    for x, y, R in ((64, 64, (16, 30, 46, 58)), (0, 0, (12, 24))):
        for k, q in enumerate(R):
            ring(im, x, y, q, 1.6 if k % 2 == 0 else 1.0, '#e0b058' if k % 2 == 0 else '#a8b8e8', .95)
        for a in range(0, 360, 15):
            c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); q = R[-1]; line(im, ((x + c * q, y + s * q), (x + c * (q + (5 if a % 45 == 0 else 3)), y + s * (q + (5 if a % 45 == 0 else 3)))), 1.0, '#e0b058')
    disc(im, 64, 64, 7, '#ffd070'); put(im, 'sun', 64, 64, 24, '#ffd070', edge=False); put(im, 'star', 0, 0, 17, '#f4f0ff', 0, edge=False)
    for k, (q, c, s) in enumerate(((16, '#e8785a', 2.6), (30, '#7ad0c8', 3.6), (46, '#e8a0d0', 4.6), (58, '#c8a0ff', 3.4))):
        a = (k * 1.9 + (v * (1.3 + .4 * k) if k < 3 else 0)); disc(im, 64 + math.cos(a) * q, 64 + math.sin(a) * q, s, c)
    P = (((96, 20), (108, 30), (102, 44), (118, 50)), ((14, 90), (24, 104), (38, 100), (44, 114)), ((92, 96), (106, 92), (112, 106), (98, 114)))[v]; line(im, P, .9, '#c8d4ff', .8); [disc(im, x, y, 1.7, '#ffffff', lip=False) for x, y in P]
    for k in range(30):
        x, y = r.uniform(0, N, 2); mix(im, '#dfe6ff', (np.hypot(*off(x, y)) < r.uniform(.4, .95)) * .8)
    return im


@floor(140)
def Cobbles(v):
    """The covered market: cobbles, the colour of whatever was in the river."""
    r = np.random.default_rng(201); P = [((a + .5 * (b % 2) + r.uniform(-.16, .16) + .5) * 16, (b + .5 + r.uniform(-.14, .14)) * 16) for b in range(8) for a in range(8)]; i, e = cells(P); T = ('#b8a0a4', '#a89098', '#c8b0a8', '#9c8c9c', '#d0a888', '#b88c8c'); R = [np.random.default_rng(k + (0 if over((P[k][0] - 9, P[k][1] - 9, 18, 18)) else 100 * v)) for k in range(64)]; im = np.array([C(T[int(q.integers(6))]) * q.uniform(.92, 1.08) for q in R])[i]; b = np.array([C(c) for c in ('#5aa8a0', '#e0b050', '#d86a72')])
    for k in range(64):
        if not over((P[k][0] - 9, P[k][1] - 9, 18, 18)) and (k * 7 + v * 5) % 13 == 0:
            mix(im, b[(k + v) % 3], (i == k) * .8)
    dx = np.stack([off(x, y)[1] for x, y in P]); dy = np.take_along_axis(dx, i[None], 0)[0]; dim(im, 1.10 - .022 * dy); mix(im, '#5a4a54', np.clip(2.0 - e, 0, 1)); m = noise(16, 203); mix(im, '#6a8a4e', ((e < 1.2) & (m > .62)) * .8); dim(im, .88, (e < 3.2) & (e >= 1.8)); dim(im, 1.10, (e > 4.2) & (dy < -1.5)); grit(im, 20, .06); return im


@floor(140)
def ClayTiles(v):
    """The other market: red clay, eight-sided, a blue one where the corners meet; somebody crossed some of them before they were dry."""
    im = blank('#8a5a50'); r = np.random.default_rng(211)
    for b in range(4):
        for a in range(4):
            x, y = a * 32 + 16, b * 32 + 16; dx, dy = np.abs(X - x), np.abs(Y - y); m = (dx < 15) & (dy < 15) & (dx + dy < 23); t = np.random.default_rng(a + b * 4 + (0 if a in (0, 3) or b in (0, 3) else 40 * v)).uniform(.88, 1.12); im[m] = C('#d07a56') * t; dim(im, 1.10, m & (Y - y < -13)); dim(im, .88, m & (Y - y > 13)); dim(im, .94, m & (dx + dy > 21))
    for b in range(4):
        for a in range(4):
            dx, dy = off(a * 32, b * 32); m = np.abs(dx) + np.abs(dy) < 8; mix(im, '#4aa0a8' if (a + b) % 2 else '#e8c070', m * 1.0); lit(im, m * 1.0)
    dim(im, clouded(212, .07, .06))
    for k, (x, y, t) in enumerate((((48, 48, 10),), ((48, 80, 30), (80, 48, 34)), ((80, 80, -20), (50, 46, -24)))[v]):
        put(im, 'paw', x + 1, y + 1, 15, '#e89a74', 0, t, edge=False); put(im, 'paw', x, y, 15, '#a4583e', 0, t, edge=False)
    return im


@floor(104)
def DreamCarpet(v):
    """The sleepover: deep blue and deeper pile, clouds to lie on."""
    im = blank('#46509c'); dim(im, clouded(221, .10, .10)); r = np.random.default_rng(222)
    for x, y, s in ((8, 26, 40), (100, 100, 44)):
        m = cloud(x, y, s, int(x)); mix(im, '#dcd8f8', m * 1.0); lit(im, m * 1.0, 1.05, .84); mix(im, '#a8a4dc', (m & ~np.roll(m, -3, 0)) * .7)
    x, y, s = ((62, 60, 32), (56, 66, 30), (68, 54, 34))[v]
    if v == 1:
        put(im, 'moon', x, y, 30, '#ffe9a8', 0, -14)
    else:
        m = cloud(x, y, s, v); mix(im, '#f0ecff', m * 1.0); lit(im, m * 1.0, 1.05, .84); mix(im, '#b4b0e4', (m & ~np.roll(m, -3, 0)) * .7)
    for k in range(15):
        a, b = r.uniform(0, N, 2); put(im, 'star', a, b, r.uniform(4, 9), '#ffe9a8', 0, r.uniform(0, 70), edge=False)
    cloth(im, 9, .12); return im


@floor(150)
def LoomRug(v):
    """The landings between the suites: a carpet woven in bands, no two journeys alike."""
    im = blank('#7a3a5a'); B = ((0, 10, '#7a3a5a'), (10, 4, '#e0b060'), (14, 22, '#3a5a8a'), (36, 4, '#e0b060'), (40, 28, '#9a4a5a'), (68, 4, '#e0b060'), (72, 22, '#3f7a70'), (94, 4, '#e0b060'), (98, 30, '#7a3a5a'))
    for y, h, c in B:
        mix(im, c, ((Y >= y) & (Y < y + h)) * 1.0)
    for y, c, k in ((25, '#f0dcb0', 0), (54, '#f0dcb0', 1), (83, '#f0dcb0', 0), (113, '#e8a0a8', 1)):
        d = np.abs((X + 8) % 16 - 8) + np.abs(Y - y); z = np.abs(((X / 16) % 1 - .5) * 2) * 12 - 6; mix(im, c, (d < 5.5) * 1.0 if k == 0 else (np.abs(Y - y - z) < 1.7) * 1.0); k == 0 and mix(im, '#a83a4a', (d < 2.4) * 1.0)
    for x, y in ((), ((64, 54),), ((48, 113),))[v]:
        disc(im, x, y, 8, '#f0dcb0'); put(im, 'star' if v == 1 else 'moon', x, y, 13, '#7a3a5a', edge=False)
    cloth(im, 11, .12); return im


# ------------------------------------------------------------------ wallpapers (up is up)
@paper(86)
def SuitPaper(v):
    im = blank('#24604e'); dim(im, clouded(301, .05, .03)); d = np.minimum(np.abs((X + Y) % 32 - 16), np.abs((X - Y) % 32 - 16)) / math.sqrt(2); mix(im, '#2f7460', (((X + Y) // 32 + (X - Y) // 32) % 2 == 0) * .8); net(im, d, 1.1, '#c89a48', .85); L = [(a * 32 + (16 if b % 2 else 0), b * 16) for b in range(8) for a in range(4)]
    for k, (x, y) in enumerate(L):
        f = (k // 4 + k % 4 * 2 + (v if not over((x - 8, y - 8, 16, 16)) else 0)) % 4; put(im, 'suit', x, y, 13, '#e8685e' if f in (0, 2) else '#f4deb0', f, edge=False)
    cloth(im, 1); return im


@paper(196)
def BerryPaper(v):
    im = blank('#fff0dc'); s = (X // 16).astype(int) % 2 == 0; mix(im, '#fbc8cc', s * 1.0); mix(im, '#e88a96', (np.minimum(X % 16, 16 - X % 16) < .8) * .8); dim(im, clouded(311, .025, .02))
    for k, (x, y) in enumerate(((24, 20), (56, 52), (88, 20), (120, 52), (24, 84), (56, 116), (88, 84), (120, 116))):
        if v and not over((x - 9, y - 9, 18, 18)) and k == (4, 6)[v - 1]:
            cup(im, x, y, 15, '#7ab8c8') if v == 1 else put(im, 'heart', x, y, 13, '#e8606e')
        else:
            berry(im, x, y, 14)
    for x, y in ((24, 52), (56, 20), (88, 52), (120, 20), (24, 116), (56, 84), (88, 116), (120, 84)):
        [disc(im, x + math.cos(a) * 2.4, y + math.sin(a) * 2.4, 1.5, '#ffffff', lip=False) for a in np.linspace(0, TAU, 6)[:-1]]; disc(im, x, y, 1.2, '#ffc84a', lip=False)
    cloth(im, 2, .03); return im


@paper(84)
def HushPaper(v):
    im = blank('#5a3458'); mix(im, '#643c62', ((X // 32).astype(int) % 2 == 0) * 1.0); dim(im, clouded(321, .05, .03)); net(im, np.minimum(X % 32, 32 - X % 32), 1, '#7a4c72')
    for k, (x, y) in enumerate(((16, 24), (80, 24), (48, 88), (112, 88))):
        put(im, 'moon', x, y, 25, '#f4d890', 0, -16); disc(im, x - 5.6, y - 1, 1.0, '#5a3458', lip=False); line(im, ((x - 8, y + 5), (x - 5.4, y + 6.2), (x - 3.4, y + 5)), 1.0, '#8a5a58')
    for k, (x, y) in enumerate(((48, 24), (112, 24), (16, 88), (80, 88))):
        put(im, 'star', x, y, 13, '#e8b0a0', 0, k * 14); [disc(im, x + a, y + b, .9, '#d8a8c0', lip=False) for a, b in ((-9, 12), (10, -11), (8, 13))]
    for k, (x, y) in enumerate(((16, 56), (48, 56), (80, 56), (112, 56), (16, 120), (48, 120), (80, 120), (112, 120))):
        put(im, 'leaf', x, y, 10, '#8a6a8a', 3 if k % 2 else 0, edge=False)
    if v:                                                              # (one's awake)
        x, y = ((80, 24), (48, 88))[v - 1]; disc(im, x - 5.6, y - 1, 2.2, '#ffffff', lip=False); disc(im, x - 6.2, y - 1, 1.1, '#3a2040', lip=False)
    cloth(im, 3); return im


@paper(92)
def HarpPaper(v):
    im = blank('#5c3c94'); dim(im, clouded(331, .05, .03)); d = ogee(64, 128); net(im, d, 7, '#6a48a6'); net(im, d, 1.6, '#c8a0f0', .9)
    for x, y in ((32, 64), (96, 64), (0, 0), (64, 0)):
        put(im, 'note', x, y, 44, '#f0c868', 2); [put(im, 'leaf', x + q * 13, y + 20, 13, '#8a68c8', 3 if q > 0 else 0, -30 * q, edge=False) for q in (-1, 1)]
    for k, (x, y) in enumerate(((0, 64), (64, 64), (32, 0), (96, 0))):
        put(im, 'note', x, y, 15, '#e8a0c8', 0 if (k + (v if k == 1 else 0)) % 2 else 1, edge=False)
    if v == 2:
        put(im, 'heart', 64, 84, 8, '#e8a0c8', edge=False)
    cloth(im, 4); return im


@paper(82)
def QuillPaper(v):
    im = blank('#2c5648'); dim(im, clouded(341, .06, .03)); d = ogee(64, 64); net(im, d, 1.5, '#c0a058', .9); net(im, np.abs(d - 4), 1, '#3c6c5a')
    for k, (x, y) in enumerate(((32, 32), (96, 32), (32, 96), (96, 96), (0, 0), (64, 0), (0, 64), (64, 64))):
        w = k if k > 3 or not v else (k + v) % 4 if k == v else k
        put(im, 'moth', x, y, 22, '#ecd090', 1) if w % 2 == 0 else put(im, 'key', x, y, 21, '#ecd090', 0, 30)
    for x, y in ((32, 56), (96, 56), (32, 8), (96, 8), (0, 24), (64, 24), (0, 88), (64, 88)):
        disc(im, x, y, 1.6, '#e8a070', lip=False)
    cloth(im, 5); return im


@paper(176)
def MapPaper(v):
    """Charts, of somewhere: the coast's the same whichever sheet you look at, but who's been there isn't."""
    im = blank('#e8d0a4'); h = noise(4, 351) * .62 + noise(8, 352) * .28 + noise(16, 353) * .10; land = h > .53; mix(im, '#cfc08a', land * 1.0); mix(im, '#a8c8b8', (~land) * .55); dim(im, clouded(354, .05, .04)); e = land != np.roll(land, 1, 0); e |= land != np.roll(land, 1, 1); mix(im, '#7a5a44', e * .9)
    for q in (.47, .41):
        w = h > q; k = (w != np.roll(w, 1, 0)) | (w != np.roll(w, 1, 1)); mix(im, '#6a9a98', k * .5)
    for k in (0, 64):
        mix(im, '#b08a60', (np.abs(off(k, 0)[0]) < .6) * .5); mix(im, '#b08a60', (np.abs(off(0, k)[1]) < .6) * .5)
    P = (((24, 30), (40, 44), (58, 40), (74, 60), (70, 82)), ((104, 24), (92, 44), (70, 48), (54, 70), (40, 100)), ((30, 98), (50, 86), (76, 92), (98, 76), (92, 50)))[v]; line(im, P, 1.6, '#c03a3a', 1, (4, 3)); x, y = P[-1]; line(im, ((x - 4, y - 4), (x + 4, y + 4)), 1.8, '#c03a3a'); line(im, ((x - 4, y + 4), (x + 4, y - 4)), 1.8, '#c03a3a')
    x, y = ((94, 98), (26, 34), (34, 32))[v]; put(im, 'sun', x, y, 22, '#8a5a3c', edge=False); put(im, 'fish' if v != 1 else 'what', *((108, 40), (92, 96), (76, 24))[v], 15, '#5a7a88', edge=False); [line(im, ((a - 3, b + 3), (a, b - 3), (a + 3, b + 3)), 1.0, '#8a6a4a') for a, b in ((14, 70), (22, 74), (112, 112), (104, 116))]; return im


@paper(150)
def TeaPaper(v):
    im = blank('#e08a68'); mix(im, '#d87a60', ((X // 32).astype(int) % 2 == 0) * 1.0); dim(im, clouded(361, .04, .03)); s = X % 32; mix(im, '#f8d8b0', (np.abs(s - 16 - 5 * np.sin(Y * TAU / 64)) < .7) * .9)
    for k, (x, y) in enumerate(((0, 16), (64, 16), (32, 48), (96, 48), (0, 80), (64, 80), (32, 112), (96, 112))):
        if (k + (v if k in (1, 4, 5) else 0)) % 2 == 0:
            put(im, 'paw', x, y, 14, '#8a3a4a', 0, 14 * (-1) ** k)
        else:                                                          # a ball of wool, and where it went
            disc(im, x, y, 6.5, '#5aa8a0'); [line(im, ((x - 5, y + a), (x + 5, y + a - 5)), .9, '#d0f0e4') for a in (0, 3, 6)]; line(im, ((x + 5, y + 4), (x + 11, y + 7), (x + 13, y + 3)), 1.0, '#5aa8a0')
    for x in (16, 48, 80, 112):
        for y in (0, 32, 64, 96):
            put(im, 'leaf', x + (5 if (y // 32) % 2 else -5), y + 8, 9, '#f8d8b0', 0 if (y // 32) % 2 else 3, edge=False)
    cloth(im, 6, .04); return im


@paper(186)
def PeachStripe(v):
    im = blank('#fae4c4'); mix(im, '#f0b088', ((X // 32).astype(int) % 2 == 0) * 1.0); dim(im, clouded(371, .03, .02)); e = np.minimum(X % 32, 32 - X % 32); mix(im, '#c8704a', (np.abs(e - 3) < .7) * .9)
    for k, (x, y) in enumerate(((48, 32), (112, 32), (48, 96), (112, 96), (16, 0), (80, 0), (16, 64), (80, 64))):
        c = '#e8a03a' if k < 4 else '#fae4c4'
        if v and k == (0, 7)[v - 1]:
            put(im, ('fish', 'crown')[v - 1], x, y, 17, '#5a9aa0' if k < 4 else c)
        else:
            put(im, 'sun', x, y, 22, c); disc(im, x, y, 3, '#d8704a' if k < 4 else '#e8a03a', lip=False)
    cloth(im, 7, .03); return im


@paper(104)
def FeatherPaper(v):
    """Harlequin: two teals, and whoever lives in the pet shop."""
    im = blank('#2c6e7a'); k_ = (((X / 32 + Y / 64) % 2).astype(int) + ((X / 32 - Y / 64) % 2).astype(int)) % 2; mix(im, '#3a8a90', k_ * 1.0); dim(im, clouded(381, .05, .03)); a = np.abs((X / 32 + Y / 64) % 1 - .5) < .47; b = np.abs((X / 32 - Y / 64) % 1 - .5) < .47; mix(im, '#e0c080', (~a | ~b) * .8)
    for k, (x, y) in enumerate(((0, 32), (32, 0), (64, 32), (96, 0), (32, 64), (0, 96), (64, 96), (96, 64))):
        w = ('paw', 'fish', 'moth', 'leaf')[(k * 3 + (v if k in (2, 4) else 0)) % 4]; put(im, w, x, y, 17, ('#ffd890', '#f49a7a', '#e8c0e8', '#b0e088')[(k * 3 + v * (k in (2, 4))) % 4], 1 if w == 'moth' else 0)
    cloth(im, 8); return im


@paper(214)
def SwatchPaper(v):
    """The studio's wall, which is where the brushes get wiped."""
    im = blank('#f4ead8'); dim(im, clouded(391, .035, .02)); P = ('#e8504e', '#f08a3a', '#ffc83a', '#5ab868', '#38b0b8', '#3a7ad0', '#8a5ad0', '#f08ab8'); r = np.random.default_rng(392)
    for k in range(16):
        x, y = (k % 4) * 32 + 16, (k // 4) * 32 + 16; q = np.random.default_rng(k + (0 if k % 4 in (0, 3) or k // 4 in (0, 3) else 30 * v)); c = P[int(q.integers(8))]; dx, dy = off(x + q.uniform(-2, 2), y + q.uniform(-3, 3)); w = q.uniform(8, 12); u = dx - .35 * dy; m = (np.abs(u) < w + 1.2 * np.sin(dy * .9 + k)) & (np.abs(dy - 1.0 * np.sin(dx * .22 + k)) < 4.6 - .9 * np.clip(u / w, -1, 1))
        if q.random() < .74:
            mix(im, c, m * .92); dim(im, 1.10, m & (np.abs(dy % 2.6) < .8)); mix(im, c, ((np.abs(dx - w * .5) < .9) & (dy > 0) & (dy < q.uniform(6, 13))) * .85)
        else:
            put(im, ('star', 'heart', 'fish', 'sun')[int(q.integers(4))], x, y, 17, c, edge=False)
    [line(im, ((x, y), (x + 9, y - 3), (x + 14, y + 2)), .8, '#a89a94', .8) for x, y in ((30, 34), (92, 66), (28, 98))]; return im


@paper(70)
def BubblePaper(v):
    im = blank('#1e3a66'); mix(im, '#264a78', (np.abs((X + 10 * np.sin(Y * TAU / 128)) % 32 - 16) < 8) * .7); dim(im, clouded(401, .06, .03)); r = np.random.default_rng(402)
    for k in range(30):
        x, y, q = r.uniform(0, N), r.uniform(0, N), r.uniform(1.6, 5.6)
        if k > 18 and not over((x - 7, y - 7, 14, 14)):
            s = np.random.default_rng(k + v * 40); x, y = s.uniform(12, 116, 2)
        ring(im, x, y, q, 1.0, '#7ae0e8' if k % 3 else '#f0a0e0', .9); q > 2.6 and disc(im, x - q * .35, y - q * .35, .9, '#ffffff', lip=False)
    for k, (x, y) in enumerate(((32, 40), (96, 104))):                  # glasses, by themselves in the dark
        dx, dy = off(x, y); m = (dy > -9) & (dy < 0) & (np.abs(dx) < 9.5 * np.sqrt(np.clip(-dy / 9, 0, 1)) + .8); mix(im, '#f0a0e0' if k else '#ffd880', (m & (dy > -6)) * .8); mix(im, '#e8f8ff', (m & (np.abs(np.abs(dx) - 9.5 * np.sqrt(np.clip(-dy / 9, 0, 1))) < 1.0)) * .9); line(im, ((x, y), (x, y + 11)), 1.3, '#e8f8ff'); line(im, ((x - 5, y + 11.5), (x + 5, y + 11.5)), 1.4, '#e8f8ff')
    for k, (x, y) in enumerate(((96, 36), (32, 104), (64, 70))):
        (k < 2 or v) and put(im, 'star', x, y, 11 if k < 2 else 8, '#ffe9a0', 0, 16 * k, edge=False)
    cloth(im, 9); return im


@paper(76)
def SheepPaper(v):
    im = blank('#34407e'); dim(im, clouded(411, .07, .03)); r = np.random.default_rng(412); [put(im, 'star', *r.uniform(0, N, 2), r.uniform(3.5, 7.5), '#ffe6a0', 0, r.uniform(0, 70), edge=False) for _ in range(15)]
    for y0 in (56, 120):                                               # a hedge, then another
        for a in range(8):
            line(im, ((a * 16 + 8, y0 - 10), (a * 16 + 8, y0 + 2)), 2.2, '#c89a70')
        [line(im, ((0, y0 - q), (64, y0 - q), (128, y0 - q)), 1.7, '#d8ac80') for q in (3, 8)]
    for k, (x, y, f) in enumerate(((22, 44, False), (62, 26, False), (102, 40, False), (30, 98, True), (74, 106, True), (112, 92, True))):
        if v and k == (1, 4)[v - 1]:
            put(im, 'moon', x, y - 4, 20, '#ffe6a0', 0, -14)
        else:
            sheep(im, x, y, 20, f)
    cloth(im, 10); return im


@paper(88)
def CrestPaper(v):
    im = blank('#2f4f9c'); dim(im, clouded(421, .05, .03)); d = ogee(64, 64); mix(im, '#3a5cae', (d > 9) * .8); net(im, d, 1.8, '#d8b050'); net(im, np.abs(d - 4), .8, '#7a96d8', .8)
    for k, (x, y) in enumerate(((32, 32), (96, 32), (32, 96), (96, 96))):
        put(im, 'crown', x, y - 1, 21, '#ffd870'); [disc(im, x + q, y - 5.5, 1.2, '#e8586a', lip=False) for q in (-6, 0, 6)]
    for k, (x, y) in enumerate(((0, 0), (64, 0), (0, 64), (64, 64))):
        put(im, ('star', 'star', 'star', ('star', 'sun', 'moon')[v])[k], x, y, 17, '#f4f0ff')
    cloth(im, 11); return im


@paper(176)
def SwanPaper(v):
    im = blank('#cdbfe6'); dim(im, clouded(431, .04, .02)); d = ogee(64, 128); mix(im, '#d8ccee', (d > 6) * 1.0); net(im, d, 3.4, '#f4eeff'); net(im, d, 1.2, '#a898cc')
    for k, (x, y) in enumerate(((32, 64), (96, 64), (0, 0), (64, 0))):
        swan(im, x, y - 4, 27, flip=k % 2 == 1); [line(im, ((x - a, y + 12 + b), (x + a, y + 12 + b)), 1.0, '#9a90c8', .9) for a, b in ((13, 0), (9, 3), (5, 6))]
    for k, (x, y) in enumerate(((0, 64), (64, 64), (32, 0), (96, 0))):
        put(im, 'swirl', x, y, 19, '#a898cc', 1, edge=False) if not (k == 1 and v) else put(im, ('heart', 'moon')[v - 1], x, y, 14, '#e8a8c4')
    cloth(im, 12, .03); return im


@paper(72)
def BoltPaper(v):
    im = blank('#3a3474'); z = np.abs((Y / 16) % 2 - 1) * 10; s = (X + z) % 32; mix(im, '#463f86', (s < 16) * 1.0); mix(im, '#5a50a0', (np.abs(s - 16) < .8) * 1.0); mix(im, '#e0944a', (np.abs(s - 1) < .9) * .9); dim(im, clouded(441, .06, .03))
    for k, (x, y) in enumerate(((36, 28), (100, 28), (4, 92), (68, 92))):
        m = cloud(x, y, 25, k); mix(im, '#a8a4d8', m * 1.0); lit(im, m * 1.0, 1.10, .82); B = ((x + 2, y + 5), (x - 3, y + 13), (x + 2, y + 13), (x - 2, y + 22)); (k != 3 or v != 1) and (line(im, B, 2.4, '#ffe070'), line(im, B, 1.0, '#ffffff'))
    [put(im, 'drop', x, y, 7, '#8ab8f0', edge=False) for x, y in (((60, 116), (68, 122), (76, 115)) if v == 1 else ((36, 62), (100, 60)) if v == 2 else ())]; cloth(im, 13); return im


@paper(58)
def GhostPaper(v):
    im = blank('#2e2444'); dim(im, clouded(451, .08, .04)); d = np.minimum(np.abs((X + Y) % 64 - 32), np.abs((X - Y) % 64 - 32)) / math.sqrt(2); net(im, d, 1.2, '#6a5a88', .9)
    for x, y in ((32, 0), (96, 0), (0, 32), (64, 32), (32, 64), (96, 64), (0, 96), (64, 96)):
        disc(im, x, y, 2.4, '#8a7aa8')
    for k, (x, y) in enumerate(((0, 0), (64, 0), (32, 32), (96, 32), (0, 64), (64, 64), (32, 96), (96, 96))):
        if k % 2 == 0:
            put(im, 'ghost', x, y, 21, '#b8e8d0', k % 4); [disc(im, x + q * 2.6 - .5, y - 3, 1.1, '#2e2444', lip=False) for q in (-1, 1)]
        else:
            put(im, 'web', x, y, 27, '#8a7aa8', edge=False); v and k == (3, 5)[v - 1] and (line(im, ((x + 3, y), (x + 3, y + 9)), .8, '#b8a8d0'), disc(im, x + 3, y + 11, 2.4, '#e8a050'))
    cloth(im, 14); return im


@paper(74)
def BeastPaper(v):
    im = blank('#6e2430'); dim(im, clouded(461, .06, .03)); d = ogee(64, 64); mix(im, '#7e2e38', (d > 8) * 1.0); net(im, d, 4, '#5a1c2a'); net(im, d, 1.4, '#d8a048')
    for k, (x, y) in enumerate(((32, 32), (96, 32), (32, 96), (96, 96))):
        put(im, 'flame', x, y - 1, 27, '#e8984a', k); put(im, 'flame', x, y + 4, 13, '#fff0b0', k, edge=False); v and k == v and put(im, 'moth', x, y - 14, 15, '#f0c878', 1)
    for x, y in ((0, 0), (64, 0), (0, 64), (64, 64)):
        put(im, 'crown', x, y, 13, '#d8a048', edge=False)
    cloth(im, 15); return im


@paper(160)
def DunePaper(v):
    im = blank('#ecc890'); dim(im, clouded(471, .03, .02))
    for k, (y0, c) in enumerate(((20, '#e4b878'), (52, '#d8a468'), (84, '#e4b878'), (116, '#d8a468'))):
        w = y0 + 7 * np.sin(X * TAU / 128 + k * 1.7) + 3 * np.sin(X * TAU / 64 + k); m = ((Y - w) % N) < 20; mix(im, c, m * 1.0); mix(im, '#fff0cc', (((Y - w) % N) < 1.4) * .9); [mix(im, '#c08c54', (np.abs((Y - w) % N - q) < .5) * .5) for q in (6, 10, 14)]
    for k, (x, y) in enumerate(((32, 12), (96, 44), (32, 76), (96, 108))):
        if k % 2 == 0:
            put(im, 'sun', x, y, 24, '#d8703a'); disc(im, x, y, 3.6, '#ffe0a0', lip=False)
        else:
            put(im, 'moon', x, y, 21, '#5a5a9a', 0, -16)
    v and put(im, ('star', 'leaf')[v - 1], *((64, 60), (66, 92))[v - 1], 11, '#5a5a9a', edge=False); cloth(im, 16, .03); return im


@paper(66)
def FernPaper(v):
    im = blank('#2a4a34'); dim(im, clouded(481, .10, .05))
    for k, (x, y, q) in enumerate(((16, 60, 1), (80, 60, -1), (48, 124, 1), (112, 124, -1))):
        P = [(x + q * 9 * math.sin(t * 1.9), y - 50 * t) for t in np.linspace(0, 1, 11)]; line(im, P, 1.4, '#6a9a58')
        for m, (a, b) in enumerate(P[1:-1]):
            s = 13 * (1 - m / 11) + 3; [put(im, 'leaf', a + e * s * .46, b - s * .16, s, '#7ab060' if (m + k) % 2 else '#5c9450', 1, 32 if e < 0 else -32, edge=False, flip=e < 0) for e in (-1, 1)]
    for k, (x, y) in enumerate(((48, 40), (112, 40), (16, 104), (80, 104))):
        if v and k == (0, 3)[v - 1]:
            put(im, 'moth', x, y, 17, '#f0d8a0', 1)
        else:                                                          # an acorn
            disc(im, x, y + 2, 4.6, '#c88a48', squash=1.2); disc(im, x, y - 2.6, 5.2, '#7a5236', squash=.62); line(im, ((x, y - 5), (x + 1.5, y - 8.5)), 1.4, '#7a5236')
    cloth(im, 17); return im


def rose(im, x, y, s, c='#e0607a', dark='#a83a56', pale='#f8a8b0'):
    disc(im, x, y, s, c); dx, dy = off(x, y); a = np.arctan2(dy, dx); d = np.hypot(dx, dy) / s; mix(im, dark, ((np.abs((d * 2.6 - a / TAU) % 1 - .5) < .17) & (d < .92)) * .8); mix(im, pale, ((d < .95) & (d > .60) & (dy < -.25 * s) & (np.abs((d * 2.6 - a / TAU) % 1 - .5) > .30)) * .8)


@paper(178)
def RosePaper(v):
    """Up by the suites, the east side: roses on a trellis, and one that's still a bud."""
    im = blank('#f2dcd0'); dim(im, clouded(531, .03, .02)); d = np.minimum(np.abs((X + Y) % 64 - 32), np.abs((X - Y) % 64 - 32)) / math.sqrt(2); net(im, d, 4.2, '#fff6ea'); net(im, np.abs(d - 2.2), .9, '#d0a898')
    for k, (x, y) in enumerate(((32, 0), (96, 0), (0, 32), (64, 32), (32, 64), (96, 64), (0, 96), (64, 96))):
        for a in (20, 150, 265):
            put(im, 'leaf', x + math.cos(math.radians(a)) * 10, y + math.sin(math.radians(a)) * 10, 13, '#6a9a68', 1, a, edge=False)
        rose(im, x, y, 5 if v and k == (3, 5)[v - 1] else 8.2, *(('#e0607a', '#a83a56', '#f8a8b0') if k % 2 == 0 else ('#f0a070', '#c86a48', '#ffd8b0')))
    for x, y in ((0, 0), (64, 0), (32, 32), (96, 32), (0, 64), (64, 64), (32, 96), (96, 96)):
        [disc(im, x + math.cos(a) * 3, y + math.sin(a) * 3, 1.7, '#a8a8d8', lip=False) for a in np.linspace(0, TAU, 6)[:-1]]; disc(im, x, y, 1.5, '#ffe08a', lip=False)
    cloth(im, 18, .03); return im


@paper(128)
def ShellPaper(v):
    """The west side: the tide, a row at a time."""
    im = blank('#4a9aa0'); row = np.floor(Y / 16).astype(int); u, w = (X + (row % 2) * 16) % 32 - 16, Y % 16; q = np.hypot(u, 16 - w); mix(im, '#5aaeb0', ((q % 5) < 2.4) * .8); mix(im, '#e8f4e4', (np.abs(q - 15.4) < .8) * .8); dim(im, clouded(541, .05, .03))
    for k, (x, y) in enumerate(((16, 24), (80, 24), (48, 56), (112, 56), (16, 88), (80, 88), (48, 120), (112, 120))):
        if (k + (v if k in (1, 4) else 0)) % 3 == 2:
            put(im, 'fish', x, y - 6, 20, '#ffd08a', 0, 0, flip=k % 2 == 0); [disc(im, x + (12 if k % 2 else -12), y - 10 - 4 * j, 1.2, '#e8fbff', lip=False) for j in range(2)]
        else:                                                          # a shell: ribs from its hinge
            dx, dy = off(x, y); a, r = np.arctan2(dx, -dy), np.hypot(dx, dy); c = ('#f8c0b0', '#fff0dc', '#e8a8c8')[k % 3]; m = (r < 11.5 + .9 * np.cos(a * 9)) & (np.abs(a) < 1.15); mix(im, c, m * 1.0); lit(im, m * 1.0, 1.08, .82); dim(im, .80, m & (np.abs((a * 3.4) % 1 - .5) < .14) & (r > 2.5)); dim(im, 1.08, m & (r > 8.6)); disc(im, x, y, 2.4, c)
    cloth(im, 19, .03); return im


@floor(222)
def PaintTimber(v):
    """Painted timber, its grain up the picture: two coats and the brush's marks in them, worn through where people lean. (Each room gives it a colour.)"""
    im = boards(4, ('#ebe5d9', '#e4ddd0', '#f1ece2', '#ded7c9'), '#8d8274', 601, v, ends=1, spread=.02, grain=.05, gap=1); r = np.random.default_rng(602)
    for k in range(26):                                                # the brush
        x, y, l = r.uniform(0, N), r.uniform(0, N), r.uniform(10, 34); line(im, ((x, y), (x + r.uniform(-.6, .6), y + l)), 1.0, '#ffffff' if k % 2 else '#cfc7b8', .55)
    for k in range(4 + v):                                             # the wear: along an edge, longer than wide
        q = np.random.default_rng(610 + k * 5 + v * 40); b = int(q.integers(4)); x, y = b * 32 + q.choice((3.0, 28.0)), q.uniform(18, 110); dx, dy = off(x, y); s = q.uniform(1.6, 3.0); m = np.abs(dx) + .24 * np.abs(dy) + .8 * np.sin(dy * .9 + k) < s; mix(im, '#a98a68', m * 1.0); lit(im, m * 1.0, .88, 1.05)
    return im


def raised(im, x0, y0, w, h, up=1.14, down=.78, k=1.0):
    """A panel standing a little proud: light along its top and left, a shade along its foot and right."""
    dx, dy = (X - x0) % N, (Y - y0) % N; on = (dx < w) & (dy < h); dim(im, up, on & ((dy < 1.5) | (dx < 1.5))); dim(im, down, on & ((dy >= h - 1.5) | (dx >= w - 1.5))); return on


def screw(im, x, y, r, c='#ffffff', slot=None):
    dx, dy = off(x, y); d = np.hypot(dx, dy); mix(im, '#4a4038', (np.hypot(dx - .7, dy - .9) < r + .6) * .55); mix(im, c, (d < r) * 1.0); mix(im, '#ffffff', (np.hypot(dx + r * .3, dy + r * .35) < r * .45) * .7)
    if slot is not None:
        mix(im, '#6a5c50', ((np.abs(dx * math.sin(slot) - dy * math.cos(slot)) < .6) & (d < r)) * .8)


@floor(196)
def BrassWork(v):
    """Broad brass, for a hall in a cavern: panels screwed on and engraved, polished where people reach. (Its colour's given: brass, copper, gilt.)"""
    im = blank('#dcd4c4'); dim(im, 1 + (noise(3, 671) - .5) * .16); dim(im, 1 + (np.random.default_rng(672).random((N, 1)) - .5) * .07)          # (brushed along)
    for a in range(2):
        for b in range(2):
            x0, y0 = a * 64, b * 64; on = raised(im, x0 + 2, y0 + 2, 60, 60, 1.16, .74); dx, dy = off(x0 + 32, y0 + 32); d = np.hypot(dx, dy); th = np.arctan2(dy, dx); L = lambda m, k=.7: mix(im, '#8a7a62', m * k)
            inner = np.maximum(np.abs(dx), np.abs(dy)); L(np.abs(inner - 24) < .7, .75); mix(im, '#fff8e8', (np.abs(inner - 25.3) < .6) * .55); [screw(im, x0 + 32 + q * 26, y0 + 32 + w * 26, 2.2, '#efe6d2', q * w + a) for q in (-1, 1) for w in (-1, 1)]
            m = (a + 2 * b + (v if 0 < a + b else 0)) % 4
            if m == 0:                                          # a cog
                r = 13.5 + 2.6 * (np.cos(th * 10) > .1); L(np.abs(d - r) < .9); L(np.abs(d - 7) < .7); L((d < 3.2) & (d > 1.8))
            elif m == 1:                                        # rays
                L((d > 6) & (d < 18) & (np.abs(np.sin(th * 6)) < .16), .6); L(np.abs(d - 5) < .8); L(np.abs(d - 19) < .7)
            elif m == 2:                                        # nothing but where hands have been
                mix(im, '#fff8e4', np.clip(1 - np.hypot(dx * .8, dy) / 17, 0, 1) * .45)
            else:                                               # a knot
                for q in range(4):
                    ex, ey = 8.5 * math.cos(q * math.pi / 2), 8.5 * math.sin(q * math.pi / 2); L(np.abs(np.hypot(dx - ex, dy - ey) - 7.5) < .8)
    mix(im, '#5a4c40', ((X % 64 < 1.6) | (Y % 64 < 1.6)) * .85); return im


@floor(180)
def IronWork(v):
    """Broad iron: long plates lapped like a hull's, two rows of rivets to a seam, a brace here and there, soot under everything and rust under the rivets."""
    im = blank('#cfcad2'); dim(im, clouded(681, .10, .05)); r = np.random.default_rng(682); own = np.random.default_rng(683 + v)
    for b in range(4):
        y0 = b * 32; sh = 32 * (b % 2); raised(im, sh, y0 + 1, 63, 31, 1.13, .70); raised(im, sh + 64, y0 + 1, 63, 31, 1.13, .70); dim(im, 1 - .20 * np.clip(((Y - y0) % N - 20) / 12, 0, 1), (Y - y0) % N < 32)
        for q in range(16):
            x = q * 8 + 4
            for y in (y0 + 4.5, y0 + 28):
                screw(im, x, y, 1.5, '#e2dde4')
                if y > y0 + 20 and (own if 4 < x < 120 and 0 < b < 3 else r).random() < .16:                 # it weeps
                    l = 9 + 9 * ((q * 7 + b * 5) % 5) / 5; dx, dy = off(x, y); mix(im, '#a0603c', ((np.abs(dx) < 1.4 - dy / l * .8) & (dy > 0) & (dy < l)) * .6)
        [screw(im, sh + c, y0 + y, 1.3, '#e2dde4') for c in (3, 60, 67, 124) for y in (12, 20)]
    if v:                                                       # a brace, let in
        x0, y0 = ((40, 34), (30, 66))[v - 1]; dx, dy = off(x0 + 22, y0 + 14); on = (np.abs(dx) < 20) & (np.abs(dy) < 11); a = np.minimum(np.abs(dx * 11 - dy * 20), np.abs(dx * 11 + dy * 20)) / 22.8; mix(im, '#8c8692', (on & (a >= 2.6)) * .8); dim(im, 1.12, on & (a < 2.6)); [screw(im, x0 + 22 + q * 18, y0 + 14 + w * 9.5, 1.4, '#efeaf0') for q in (-1, 1) for w in (-1, 1)]
    return im


@paper(214)
def EnamelWork(v):
    """Broad paint on sheet metal, given a colour: a gloss along the top of every sheet, chipped at the seams, a stencil on one or two."""
    im = blank('#efece6'); dim(im, clouded(691, .05, .03)); r = np.random.default_rng(692); own = np.random.default_rng(693 + v)
    for a in range(2):
        for b in range(2):
            x0, y0 = a * 64, b * 64; raised(im, x0 + 1, y0 + 1, 62, 62, 1.07, .80); q = (Y - y0) % N; dim(im, 1.0 + .07 * np.clip(1 - q / 16, 0, 1) - .10 * np.clip((q - 40) / 24, 0, 1), (q < 64) & ((X - x0) % N < 64)); [screw(im, x0 + 5 + 54 * g, y0 + 5 + 54 * h, 1.8, '#cfcac4', a + g) for g in (0, 1) for h in (0, 1)]
    mix(im, '#7a726c', ((X % 64 < 1.4) | (Y % 64 < 1.4)) * .9)
    for k in range(9):                                          # chips, along the seams
        w = own if k > 4 else r; x, y = (64 * w.integers(2) + w.choice((3.0, 61.0)), w.uniform(8, 120)) if k % 2 else (w.uniform(8, 120), 64 * w.integers(2) + w.choice((3.0, 61.0))); dx, dy = off(x, y); s = w.uniform(1.8, 4.2); m = np.hypot(dx * (1.0 if k % 2 else .6), dy * (.6 if k % 2 else 1.0)) + .9 * np.sin(np.arctan2(dy, dx) * 5 + k) < s
        mix(im, '#8f8680', m * 1.0); mix(im, '#a8694a', (m & (np.hypot(dx, dy) < s * .55)) * .8); lit(im, m * 1.0, 1.0, .9)
    for x, y, p, f, s in ((), ((96, 32, 'star5', 0, 26),), ((32, 96, 'cog', 0, 28),))[v]:
        try:
            put(im, p, x, y, s, '#d2ccc4', f, edge=False)
        except Exception:
            pass
    return im


@paper(226)
def LimeWash(v):
    """A house front: limewash over plaster, the trowel's sweeps in it, a hair crack, and a brick or two where it has come away."""
    im = blank('#f4e8d2'); dim(im, clouded(641, .07, .035)); r = np.random.default_rng(642)
    for k in range(34):                                                # the trowel
        x, y, l, h = r.uniform(0, N), r.uniform(0, N), r.uniform(9, 26), r.uniform(-3, 3); line(im, ((x, y), (x + l * .5, y + h), (x + l, y + h * .4)), 1.1, '#fffaf0' if k % 3 else '#dccdb2', .5)
    for a in (((20, 6), (24, 20), (19, 33), (26, 47)), ((92, 70), (86, 82), (90, 97)))[:1 + (v == 1)]:
        line(im, [(x + 40 * v, y + 26 * v) for x, y in a], 1.0, '#a8967c', .75)
    if v:                                                              # where it's come away
        cx, cy = ((92, 34), (36, 88))[v - 1]; dx, dy = off(cx, cy); m = np.hypot(dx * .72, dy) + 2.4 * np.sin(np.arctan2(dy, dx) * 5 + v) < 13; mix(im, '#cbb596', (np.hypot(dx * .72, dy) + 2.4 * np.sin(np.arctan2(dy, dx) * 5 + v) < 14.8) * 1.0)
        row = np.floor((Y - cy) / 7).astype(int); u = (X - cx + 7 * (row % 2)) % 14; w = (Y - cy) % 7; mix(im, '#c08a6e', m * 1.0); mix(im, '#a87258', (m & ((row + np.floor((X - cx + 7 * (row % 2)) / 14).astype(int)) % 3 == 0)) * .8); mix(im, '#e4d6bc', (m & ((u < 1.4) | (w < 1.4))) * 1.0); lit(im, m * 1.0, 1.0, .86)
    return im


def panes(v, base, light, dark, lead, lip):
    """Small panes in lead, no two blown quite alike."""
    w, h = 16, 21.34; a, b = (X // w).astype(int), (Y // h).astype(int) % 6; r = np.random.default_rng(651); T, W = r.random((8, 6)), np.random.default_rng(652 + v).random((8, 6)); own = over_edge(a, b); t = np.where(own, T[a % 8, b], W[a % 8, b]); u, q = X % w, Y % h
    im = np.tile(C(base), (N, N, 1)); mix(im, light, (t > .62) * .75); mix(im, dark, (t < .24) * .7); mix(im, '#ffffff', np.clip(1 - np.hypot(u - w * .62, q - h * .30) / 7.5, 0, 1) * .5); dim(im, 1.05 - .20 * (q / h)); dim(im, 1.10, (np.abs(u - q * .5 - 1) < 1.0) & (t > .45))
    mix(im, lead, ((u < 1.5) | (q < 1.5)) * 1.0); mix(im, lip, (((u >= 1.5) & (u < 2.4)) | ((q >= 1.5) & (q < 2.4))) * .55); dim(im, .74, (u < 2.4) & (q < 2.4)); return im


@paper(196)
def PaneGlass(v):
    """Windows with the lamps lit behind them."""
    return panes(v, '#ffd980', '#fff0bc', '#f2b45c', '#7a4c2c', '#c88a4a')


@paper(214)
def DayGlass(v):
    """The studio's roof, and the day outside it."""
    return panes(v, '#d8ecfa', '#f6fcff', '#b2d2ee', '#6e7c90', '#a8bccc')


def over_edge(a, b):
    """The panes round the picture's edge, which are the same in all three (they lie against one another)."""
    return (a % 8 == 0) | (a % 8 == 7) | (b == 0) | (b == 5)


@floor(208)
def CapSkin(v):
    """A toadstool's cap, to be given a colour: a skin with a bloom on it, finely cracked, and its pale scales."""
    im = blank('#e2dcda'); dim(im, clouded(661, .10, .06)); r = np.random.default_rng(662)
    for k in range(30):
        x, y, l = r.uniform(0, N), r.uniform(0, N), r.uniform(6, 18); line(im, ((x, y), (x + r.uniform(-3, 3), y + l)), 1.0, '#ffffff' if k % 2 else '#bdb3b4', .45)
    q = np.random.default_rng(663 + v)
    for k in range(5 + v):
        x, y, s = q.uniform(18, 110), q.uniform(18, 110), q.uniform(3.5, 7.5); dx, dy = off(x, y); m = np.hypot(dx, dy * 1.15) + 1.0 * np.sin(np.arctan2(dy, dx) * 4 + k) < s; mix(im, '#ffffff', m * .95); lit(im, m * 1.0, 1.0, .74)
    return im


@floor(170)
def AwningCloth(v):
    """What's slung under the market's roof: broad stripes, sewn and sewn again."""
    im = blank('#f6e8cc'); band = (X // 32).astype(int) % 2 == 0; mix(im, '#e2715e', band * 1.0); dim(im, clouded(621, .05, .03)); e = np.abs((X % 32) - 16); mix(im, '#fff6e2', ((e > 14.4) & band) * .6); mix(im, '#b4503f', ((np.abs(e - 12.4) < .7) & (Y % 8 < 5)) * .55)
    for x, y, w, h, c in (((40, 30, 18, 20, '#7ab0a8'),), ((72, 70, 20, 18, '#e8b84e'), (44, 98, 12, 14, '#8fa8d8')), ((102, 44, 17, 22, '#a8c078'),))[v]:
        dx, dy = off(x, y); m = (np.abs(dx) < w / 2) & (np.abs(dy) < h / 2); mix(im, c, m * 1.0); lit(im, m * 1.0, 1.08, .86); mix(im, '#fff6e2', ((np.abs(np.abs(dx) - w / 2 + 2) < .7) & m & (Y % 5 < 3)) * .9); mix(im, '#fff6e2', ((np.abs(np.abs(dy) - h / 2 + 2) < .7) & m & (X % 5 < 3)) * .9)
    cloth(im, 21, .08); return im


@floor(92)
def MoonRug(v):
    """The Moonrise suite: the whole month, woven in a row, silver over midnight."""
    im = blank('#3a4488'); dim(im, clouded(631, .07, .05)); r = np.random.default_rng(632)
    for y in (0, 64):
        for a, w, c in ((-13, 2.2, '#c8cff0'), (-9, 1.0, '#8a96d8'), (9, 1.0, '#8a96d8'), (13, 2.2, '#c8cff0')):
            mix(im, c, (np.abs(off(0, y + a)[1]) < w / 2 + .2) * 1.0)
        mix(im, '#2c3470', (np.abs(off(0, y)[1]) < 8.4) * .85)
        for x in range(0, 128, 16):
            put(im, 'star', x + (8 if y else 0), y, 8, '#e8ecff', 0, x * 3, edge=False)
    for y in (32, 96):
        for k in range(4):
            x, p = k * 32 + 16, (k + (2 if y > 64 else 0)) % 4; dx, dy = off(x, y); d = np.hypot(dx, dy); full = d < 11.5; mix(im, '#2c3470', (d < 13.6) * 1.0)
            show = full if p == 0 else full & (np.hypot(dx - (0, 7.5, 0, -7.5)[p], dy) > 9.6) if p != 2 else full & (dx > 0)
            mix(im, '#f2ecd2', show * 1.0); lit(im, show * 1.0, 1.05, .82); mix(im, '#d8cda8', (show & ((np.hypot(dx - 3, dy + 3) < 2.4) | (np.hypot(dx + 4, dy - 4) < 1.8))) * .8)
    if v:
        put(im, 'moth' if v == 1 else 'swirl', *((64, 32 + 64 * (v - 1))), 13, '#ffe9a8', 1, edge=False)
    cloth(im, 22, .12); return im


@floor(140)
def RoseParquet(v):
    """The Rosewood suite: red woods laid corner to corner, and a rose let in where a knot was."""
    q = 32; a, b = (X // q).astype(int), (Y // q).astype(int); u, t = X % q - q / 2, Y % q - q / 2; T = np.random.default_rng(641).random((4, 4, 4)); side = np.where(np.abs(u) > np.abs(t), np.where(u > 0, 0, 1), np.where(t > 0, 2, 3)); k = T[a, b, side]; im = np.tile(C('#b0604a'), (N, N, 1)); mix(im, '#c8805c', (side < 2) * .8); dim(im, .90 + .20 * k); g = np.where(side < 2, u, t); l = np.where(side < 2, t, u)
    dim(im, 1 + .06 * np.sin(np.abs(g) * 2.2 + np.sin(l * .35 + k * 9))); dim(im, .66, np.abs(np.abs(u) - np.abs(t)) < .7); dim(im, .60, (X % q < 1) | (Y % q < 1)); dim(im, 1.10, ((X % q >= 1) & (X % q < 2)) | ((Y % q >= 1) & (Y % q < 2)))
    for n, (x, y) in enumerate(((0, 0), (64, 64), (0, 64), (64, 0))[:2] + (((), ((96, 32),), ((32, 96),))[v])):
        dx, dy = off(x, y); m = np.abs(dx) + np.abs(dy) < 13; mix(im, '#f0d8b8', m * 1.0); mix(im, '#8a3a40', (np.abs(np.abs(dx) + np.abs(dy) - 13) < 1.3) * 1.0)
        for w in (35, 155, 275):
            put(im, 'leaf', x + math.cos(math.radians(w)) * 6.4, y + math.sin(math.radians(w)) * 6.4, 9, '#5a8a58', 1, w, edge=False)
        rose(im, x, y, 6.0, *(('#d8485e', '#92283e', '#f49aa4') if n % 2 == 0 else ('#f0a05a', '#c0683a', '#ffdca8')))
    return im


@floor(158)
def TideFloor(v):
    """The Seaglass suite: boards off a beach, the sand still coming up between them, and what the tide left."""
    im = boards(8, ('#9cb8b4', '#8caca8', '#aec6be', '#a4bcb0'), '#6c7a70', 651, v, across=True, ends=2, grain=.12); m = noise(4, 652) * .62 + noise(16, 653) * .38; mix(im, '#ecdcae', (m > .60) * 1.0); lit(im, (m > .60) * 1.0, 1.06, .84); mix(im, '#dcc894', ((m > .60) & (np.sin(Y * .9 + 3 * noise(8, 654) * 4) > .72)) * .7); r = np.random.default_rng(655)
    for k in range(20):                                                # glass the sea has finished with
        x, y = r.uniform(0, N, 2)
        if k > 9 and not over((x - 4, y - 4, 8, 8)):
            x, y = np.random.default_rng(660 + k + v * 30).uniform(8, 120, 2)
        disc(im, x, y, r.uniform(1.4, 2.9), ('#5ad0b8', '#7ac8f0', '#a8e8c0', '#f0a8a0', '#e8e4ff')[k % 5], squash=.8)
    for x, y, k in (((40, 44, 0), (92, 88, 1)), ((52, 84, 1), (100, 36, 2)), ((36, 92, 2), (84, 52, 0)))[v]:
        if k == 0:
            put(im, 'star', x, y, 20, '#f08a5a', 0, 14); [disc(im, x + math.cos(a) * 3.4, y + math.sin(a) * 3.4, .9, '#ffd8b0', lip=False) for a in np.linspace(0, TAU, 6)[:-1]]
        else:
            put(im, 'shell', x, y, 17, '#fff0e0' if k == 1 else '#f4b8b8', 0, 25 if k == 1 else -40)
    return im


@floor(150)
def NestFloor(v):
    """The Starling suite: rushes, woven under and over, and whatever was carried home to go in them."""
    q = 16; a, b = (X // q).astype(int), (Y // q).astype(int); up = (a + b) % 2 == 0; s, l = np.where(up, X % q, Y % q), np.where(up, Y % q, X % q); T = np.random.default_rng(671).random((8, 8, 5)); k = np.minimum((s / 3.2).astype(int), 4); im = np.array([C(c) for c in ('#c8a868', '#b89456', '#d8bc80', '#a88850', '#ccb074')])[(k + a * 2 + b) % 5]; dim(im, .88 + .22 * T[a, b, k]); dim(im, 1.10 - .30 * np.abs(l / q - .5) ** 1.4 * 2); dim(im, .66, (s % 3.2) < .7); dim(im, .62, (l < 1) | (l > q - 1))
    for x, y, t, c, w in (((44, 40, 30, '#8a7ae0', 'feather'), (92, 92, 200, '#f0e8ff', 'feather')), ((84, 44, 110, '#5ab8b0', 'feather'), (40, 88, 0, '#ffe08a', 'star')), ((56, 72, 320, '#e88ab8', 'feather'), (100, 30, 70, '#8a7ae0', 'feather')))[v]:
        put(im, w, x, y, 24 if w == 'feather' else 14, c, 1, t)
    for k in range(3):
        r = np.random.default_rng(680 + k + v * 9); x, y, w = r.uniform(18, 110), r.uniform(18, 110), r.uniform(0, 6); line(im, ((x, y), (x + math.cos(w) * 13, y + math.sin(w) * 13)), 1.5, '#7a5a34'); line(im, ((x, y), (x + math.cos(w + .8) * 6, y + math.sin(w + .8) * 6)), 1.1, '#7a5a34')
    return im


@paper(88)
def MoonPaper(v):
    """The Moonrise suite: every phase of it, over hills asleep."""
    im = blank('#474f96'); mix(im, '#3c4488', ((X // 16).astype(int) % 2 == 0) * .55); dim(im, clouded(691, .04, .03)); r = np.random.default_rng(692)
    for y0, c, w, p in ((54, '#565fa8', 7, 1), (60, '#343b78', 6, 2), (118, '#565fa8', 7, 1), (124, '#343b78', 6, 2)):
        h = y0 + w * np.sin(X / N * TAU * p + y0) * .8; d = (Y - h) % N; mix(im, c, (d < 8) * 1.0); mix(im, '#a8b2ec', (d < 1.2) * .7)
    for k, (x, y) in enumerate(((32, 24), (96, 24), (0, 88), (64, 88))):
        dx, dy = off(x, y); d = np.hypot(dx, dy); p = (k * 3 + (v if k == 3 else 0)) % 4; mix(im, '#5c66b4', (np.abs(d - 17) < .8) * .9); [put(im, 'star', x + 17 * math.cos(w), y + 17 * math.sin(w), 5.5, '#ffe9a8', edge=False) for w in (.5, 2.6, 4.7)]
        m = d < 11; m = m if p == 0 else m & (dx > 0) if p == 3 else m & (np.hypot(dx - (0, 6.5, -6.5)[p], dy) > 9.4); mix(im, '#f6e8b8', m * 1.0); lit(im, m * 1.0, 1.04, .80); mix(im, '#dcc890', (m & (np.hypot(dx + 4, dy + 3) < 2.3)) * .8)
    for k in range(16):
        x, y = r.uniform(0, N, 2); mix(im, '#dfe4ff', (np.hypot(*off(x, y)) < r.uniform(.6, 1.2)) * .8)
    cloth(im, 23, .03); return im


@paper(150)
def StarlingPaper(v):
    """The Starling suite: a bough up the wall, and the whole flock deciding where to sit."""
    im = blank('#c8b4e4'); mix(im, '#d6c6ec', ((X // 32).astype(int) % 2 == 0) * .7); dim(im, clouded(701, .04, .03))
    for x in (32, 96):                                                 # (a stem up each half, a bough off it at every height)
        q = 7 * (1 if x < 64 else -1); line(im, [(x + q * math.sin(t * TAU), t * N) for t in np.linspace(0, 1, 17)], 2.6, '#7a5a78')
        for y, w in ((20, 1), (52, -1), (84, 1), (116, -1)):
            b = x + q * math.sin(y / N * TAU); line(im, ((b, y), (b + w * 11, y - 5), (b + w * 22, y - 6)), 1.8, '#7a5a78')
            for j, (dx, dy) in enumerate(((8, -9), (15, 1), (21, -12), (24, -2))):
                put(im, 'leaf', b + w * dx, y + dy, 11, ('#7ab8a0', '#94c8a4')[j % 2], 1, 60 * j + (180 if w < 0 else 0), edge=False)
    for k, (x, y) in enumerate(((49, 8), (17, 41), (113, 74), (80, 106), (112, 10), (80, 42), (48, 74), (16, 106))):
        if (k + v) % 3 == 2 and not over((x - 10, y - 8, 20, 16)):
            continue
        c = ('#4a4a8a', '#5a6ab8', '#4a7a9a')[k % 3]; f = k % 2 == 0; s = -1 if f else 1; dx, dy = off(x, y - 2); m = (np.hypot(dx / 6.4, (dy + dx * s * .25) / 4.4) < 1) | (np.hypot(dx - s * 5.6, dy + 4.4) < 3.1) | ((dx * s < -3) & (dx * s > -12) & (np.abs(dy - .6 - dx * s * -.35) < 1.5)); mix(im, c, m * 1.0); lit(im, m * 1.0, 1.25, .85)
        line(im, ((x + s * 8.4, y - 6.4), (x + s * 11.4, y - 5.8)), 1.6, '#f0b048'); disc(im, x + s * 6.4, y - 7.2, .8, '#ffffff', lip=False); [disc(im, x + a, y - 2 + b, .7, '#ffe9b8', lip=False) for a, b in ((-2, 0), (1, 1.6), (2.4, -1))]
    cloth(im, 24, .03); return im


# ------------------------------------------------------------------ and the tree in the middle of it all
@floor(98)
def GreatBark(v):
    """Old bark, close to: long plates of it, the way it grows, each lit down its left side and dark down its right, and moss where the rain runs. (No grain: at this size it only shimmers.)"""
    r = np.random.default_rng(601); cols, rows = 6, 2; P = [((a + .5 * (b % 2) + r.uniform(-.18, .18) + .5) * N / cols, (b + r.uniform(-.22, .22) + .5 + .25 * (a % 2)) * N / rows) for b in range(rows) for a in range(cols)]; w = 4.6 * np.sin(Y * TAU / N + 2.0) + 2.2 * np.sin(Y * TAU / N * 2 + X * TAU / N); D = []; U = []
    for x, y in P:
        dx, dy = off(x, y); dx = (X + w - x + N / 2) % N - N / 2; D.append(np.hypot(dx, dy * .20) + 1.3 * (noise(8, 602) - .5) * 2); U.append(dx)
    D = np.stack(D); U = np.stack(U); i = D.argmin(0); o = np.partition(D, 1, axis=0); e = (o[1] - o[0]) / 2; u = np.take_along_axis(U, i[None], 0)[0]; T = [np.random.default_rng(k + (0 if over((P[k][0] - 14, P[k][1] - 40, 28, 80)) else 90 * v)).uniform(.90, 1.10) for k in range(len(P))]; im = np.array([C('#9a7a62') * q for q in T])[i]
    dim(im, np.interp(u, (-11, -4, 3, 11), (1.22, 1.08, .96, .78))); m = noise(6, 604) + .10 * (noise(16, 605) - .5); mix(im, '#6e8a52', ((m > .78) & (e > 1.6)) * .8); mix(im, '#8aa866', ((m > .85) & (e > 2.4) & (u < 3)) * .75); mix(im, '#5e483c', ((e < 2.4) & (u > 0)) * .9); mix(im, '#3c2c2c', (e < 1.1) * 1.0)
    if v == 1:                                                         # a knot
        dx, dy = off(66, 60); d = np.hypot(dx, dy * .72); mix(im, '#5a4238', (d < 12) * .95); mix(im, '#a08068', ((d < 12) & (d > 8)) * .8); mix(im, '#2a1e22', (d < 5) * .95); dim(im, .84, np.abs(d - 14) < 1.2)
    elif v == 2:                                                       # somebody was here
        dx, dy = off(62, 64); hx, hy = dx / 9.0, -dy / 9.0 + .1; h = (hx * hx + hy * hy - 1) ** 3 - hx * hx * hy ** 3; mix(im, '#5a4238', (h < .9) * .9); mix(im, '#d0ae8c', (h < 0) * 1.0); put(im, 'star', 62, 63, 9, '#6a4c40', edge=False)
    return im


# ------------------------------------------------------------------ overhead
@ceil(170)
def DawnSky(v):
    """The hall you come in by has the morning painted on it."""
    im = blank('#8a9cd8'); mix(im, '#e8b0c8', noise(2, 501) * .75); mix(im, '#ffd8b0', np.clip(noise(4, 502) * 1.6 - .8, 0, 1) * .6); r = np.random.default_rng(503); [mix(im, '#fff8e0', (np.hypot(*off(*r.uniform(0, N, 2))) < r.uniform(.5, 1.1)) * .9) for _ in range(22)]
    for x, y, s in ((4, 100, 46), (104, 20, 40), *(((56, 58, 46),), ((50, 66, 38), (84, 84, 24)), ((64, 50, 34), (36, 76, 26)))[v]):
        m = cloud(x, y, s, int(s)); mix(im, '#fff0e8', m * .95); mix(im, '#e8b8d0', (m & ~np.roll(m, -3, 0)) * .8); mix(im, '#ffffff', (m & ~np.roll(m, 2, 0)) * .8)
    [put(im, 'star', x, y, 9, '#ffe49a', 0, x, edge=False) for x, y in ((30, 28), (92, 112), (120, 60))]; return im


@ceil(82)
def PleatSky(v):
    """Over the music: velvet, drawn up in diamonds so that nothing echoes."""
    a, b = (X + Y) % 32, (X - Y) % 32; e = np.minimum(np.minimum(a, 32 - a), np.minimum(b, 32 - b)) / math.sqrt(2); im = blank('#5a3a92'); dim(im, .66 + .056 * np.minimum(e, 8)); up = ((X + Y) % 32 < 16); dim(im, np.where((a < 16) & (b > 16), 1.12, np.where((a > 16) & (b < 16), .86, 1.0))); dim(im, clouded(511, .05, .03))
    for y in range(0, N, 16):
        for x in range(0, N, 32):
            disc(im, x + (16 if (y // 16) % 2 else 0), y, 2.2, '#e8c070' if not (v and (x, y) == ((64, 64), (32, 32))[v - 1]) else '#f08ab8')
    return im


@ceil(70)
def Aurora(v):
    """Over the bar: what it's like outside, somewhere else."""
    im = blank('#16284e'); r = np.random.default_rng(521); s = 14 * np.sin(X * TAU / 128 + .6) + 7 * np.sin(X * TAU / 64 + 2.0)
    for y0, c, w in ((34, '#3ad0a8', 15), (78, '#5a8af0', 17), (108, '#b068e0', 13)):
        d = (Y - y0 - s + N / 2) % N - N / 2; k = np.where(d > 0, np.exp(-d / 3.0), np.exp(d / w)); mix(im, c, k * (.55 + .5 * noise(16, 522)) * .9)
    for k in range(44):
        x, y = r.uniform(0, N, 2)
        if k > 30 and not over((x - 2, y - 2, 4, 4)):
            x, y = np.random.default_rng(k + v * 50).uniform(4, 124, 2)
        mix(im, '#f4f8ff', (np.hypot(*off(x, y)) < r.uniform(.5, 1.2)) * .95)
    [put(im, 'star', x, y, q, '#ffe9a8', 0, x, edge=False) for x, y, q in ((20, 56, 8), (96, 58, 10), (60, 14, 8))]
    if v == 1:
        line(im, ((40, 96), (76, 82)), 1.3, '#ffffff', .8); put(im, 'star', 78, 81, 11, '#ffffff', edge=False)
    return im


def quant(im, step=8):
    """Few colours, a little scattered, like everything else's here."""
    B = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0 - .47; q = np.floor(im * 255 / step + B[(Y - .5).astype(int) % 4, (X - .5).astype(int) % 4][..., None] * .55 + .5) * step; return np.clip(q, 0, 255).astype(np.uint8)


def main(names=(), look=None):
    os.makedirs(OUT, exist_ok=True); done = {}; rim = np.minimum(np.minimum(X, N - X), np.minimum(Y, N - Y)) < 3
    for K in (FLOORS, PAPERS, CEILS):
        for name, (f, mean) in K.items():
            if names and name not in names:
                continue
            V = [np.clip(f(k), 0, 1) for k in range(3)]
            for k in (1, 2):                                           # (whatever a version does, its rim is the first's)
                V[k][rim] = V[0][rim]
            m = mean / 255 / V[0].mean(); done[name] = [quant(np.clip(v * m, 0, 1)) for v in V]
            for v, end in zip(done[name], ('', '_B', '_C')):
                Image.fromarray(v).save(os.path.join(OUT, name + end + '.png'))
    if look:
        r = np.random.default_rng(3); g = 3 * N; cols = 5; rows = -(-len(done) // cols); o = Image.new('RGB', (cols * (g + 8), rows * (g + 8)), (30, 26, 30))
        for i, V in enumerate(done.values()):
            [o.paste(Image.fromarray(V[int(r.integers(3))]), (i % cols * (g + 8) + 4 + a * N, i // cols * (g + 8) + 4 + b * N)) for a in range(3) for b in range(3)]
        o.save(look)
    return done


if __name__ == '__main__':
    a = sys.argv[1:]; look = a[a.index('--look') + 1] if '--look' in a else None; print(', '.join(main([n for n in a if n != '--look' and n != look], look)))
