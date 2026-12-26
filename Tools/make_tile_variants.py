#!/usr/bin/env python3
"""Two more versions of every repeating picture (Cobble_B.png and Cobble_C.png beside Cobble.png), so no floor, wall or roof shows
the same patch over and over: each repeat picks one of the three by itself (PsxVersion in Shaders/PSXCommon.cginc).

    python3 Tools/make_tile_variants.py [--look out.png] [Terrain/Cobble Hub/Marble ...]        (all of them, or just these)

Any version fits beside, above or below any other: along all four edges they're the same, to the pixel. Each is drawn again by the
picture's own script (make_street_textures.py, make_hub_textures.py, make_psx_textures.py) with other numbers, laid over the first,
and cut in along the line where the two agree best, which is mostly down the joints between the stones. Then it gets something of
its own (EXTRAS below): a crack, moss, a slipped tile, a knot, daisies. Its average colour is the first one's, so no patchwork
shows from afar. Run it again whenever one of those scripts has redrawn a picture. Needs numpy, scipy and Pillow.

Some pictures move (MOVING below): molten gold runs, stars twinkle, cogs turn, sludge bubbles. Those get a sheet as well,
Lode_Anim.png: eight frames from the bottom up, the three versions side by side. The game plays it round and round, four frames a
second, as a PlayStation did (PSX_FRAMES in PSXCommon.cginc).
"""
import io
import math
import os
import runpy
import sys
import tempfile
from contextlib import redirect_stdout

import numpy as np
from PIL import Image
from scipy.ndimage import label
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import breadth_first_order, maximum_flow

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'Assets', 'WizardsVRC', 'Textures')
TRIES = 12                  # how often each is drawn again; the two that fit best are kept
LOCK = 2                    # how many pixels along each edge stay as they are
FRAMES = 8                  # how many pictures a moving one has


# ------------------------------------------------------------------ drawing them again
def water(rnd):
    n = 64; Y, X = np.mgrid[0:n, 0:n].astype(float); t = math.tau / n; p = rnd.uniform(-1.1, 1.1, 8)
    a = np.sin(X * t * 2 + np.sin(Y * t * 3 + p[0]) * 1.6 + p[1]) + np.sin(Y * t * 2 + np.sin(X * t * 2 + p[2]) * 1.4 + p[3]); b = np.sin((X + Y) * t * 3 + np.sin((X - Y) * t + p[4]) * 2 + p[5]) + np.sin((X - Y) * t * 2 + 1.3 + p[6])
    B = (np.tile(np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]), (n // 4, n // 4)) + .5) / 16 - .5; q = lambda v, k: np.clip(np.floor(v * 4 + .5 + np.roll(B, k, (0, 1)) * .9) / 4, 0, 1)
    return np.dstack([q((1 - np.minimum(1, np.abs(a) * .9)) ** 2.2, (0, 0)), q((1 - np.minimum(1, np.abs(b) * .9)) ** 2.2, (1, 2)), np.full((n, n), 128 / 255)])


FLOWING = ('Lode', 'Veil')          # these run edge to edge: every frame is drawn afresh


def redrawn(k):
    """Every picture drawn with the k-th set of numbers (0: the first ones): {'Terrain/Cobble': (high, wide, 3) from 0 to 1}, and 'Hub/Lode@3' for a flowing one's frames."""
    real = np.random.default_rng; out = {}; argv = sys.argv
    np.random.default_rng = lambda seed=0: real(int(seed) * 7919 + k * 104729 + 17 if k else seed)
    try:
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            m = runpy.run_path(os.path.join(HERE, 'make_hub_textures.py'), run_name='tiles')
            for f in m['ALL']:
                out['Hub/' + f.__name__] = m['quant'](f()) / 255.0
                if f.__name__ in FLOWING:
                    for q in range(FRAMES):
                        f.__globals__['PHASE'] = q / FRAMES; out['Hub/%s@%d' % (f.__name__, q)] = m['quant'](f()) / 255.0
                    f.__globals__['PHASE'] = 0.0
            sys.argv = ['make_street_textures.py', d]; m = runpy.run_path(os.path.join(HERE, 'make_street_textures.py'), run_name='tiles')
            for fold, table in (('Terrain', m['TERRAIN']), ('Street', m['STREET'])):
                for n in table:
                    out[fold + '/' + n] = np.asarray(Image.open(os.path.join(d, fold, n + '.png')).convert('RGB')) / 255.0
            os.makedirs(os.path.join(d, 'Water')); sys.argv = ['make_psx_textures.py', d]; m = runpy.run_path(os.path.join(HERE, 'make_psx_textures.py'), run_name='tiles')
            out['Water/WaterfallStreaks'] = np.asarray(m['waterfall'](seed=100 + k).convert('RGB')) / 255.0
    finally:
        np.random.default_rng = real; sys.argv = argv
    out['Water/WaterRipple'] = water(real(900 + k)); return out


def deep(shape):
    """How far each pixel is from the nearest edge."""
    h, w = shape[:2]; y, x = np.mgrid[0:h, 0:w]; return np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y))


def cut(a, b, also=()):
    """b let into a along the closed line where they differ least: (picture, how much they differ along it, where a is kept). also: more pairs that the same line has to suit."""
    h, w = a.shape[:2]; e = deep(a.shape); d = np.mean([np.abs(p - q).sum(2) for p, q in [(a, b), *also]], 0); node = np.arange(h * w).reshape(h, w); S, T = h * w, h * w + 1; core = min(h, w) * .27; I, J, C = [], [], []
    for p, q in ((node[:, :-1], node[:, 1:]), (node[:-1], node[1:])):
        c = ((d.ravel()[p.ravel()] + d.ravel()[q.ravel()]) * 1000 + 14).astype(np.int32); I += [p.ravel(), q.ravel()]; J += [q.ravel(), p.ravel()]; C += [c, c]
    rim, mid = node[e < LOCK], node[e >= core]; big = 10 ** 8; I += [np.full(len(rim), S), mid]; J += [rim, np.full(len(mid), T)]; C += [np.full(len(rim), big), np.full(len(mid), big)]
    g = csr_matrix((np.concatenate(C).astype(np.int32), (np.concatenate(I), np.concatenate(J))), shape=(h * w + 2, h * w + 2)); f = maximum_flow(g, S, T); rest = g - f.flow; rest.data = np.maximum(rest.data, 0); rest.eliminate_zeros()
    near = breadth_first_order(rest, S, return_predecessors=False); keep = np.zeros(h * w + 2, bool); keep[near] = True; keep = keep[:h * w].reshape(h, w); return np.where(keep[..., None], a, b), f.flow_value / 1000.0, keep


# ------------------------------------------------------------------ brushes: im is (high, wide, 3) from 0 to 1, x right, y down
N = 64
Y, X = np.mgrid[0:N, 0:N].astype(float)


def rough(seed, cells=16):
    r = np.random.default_rng(seed); g = r.random((cells, cells)); u, v = X / N * cells, Y / N * cells; i, j = u.astype(int), v.astype(int); f, h = u - i, v - j; q = lambda a, b: g[b % cells, a % cells]; return (q(i, j) * (1 - f) + q(i + 1, j) * f) * (1 - h) + (q(i, j + 1) * (1 - f) + q(i + 1, j + 1) * f) * h


def tint(im, c, k):
    k = np.clip(np.asarray(k, float), 0, 1)[..., None]; im[:] = im * (1 - k) + np.array(c, float) * k


def dim(im, k, on=True):
    im *= np.where(on, k, 1.0)[..., None] if not np.isscalar(on) or on is not True else np.asarray(k)[..., None] if not np.isscalar(k) else k


def dots(im, pts, c, k=1.0):
    for x, y in pts:
        if 0 <= x < N and 0 <= y < N:
            im[int(y), int(x)] = im[int(y), int(x)] * (1 - k) + np.array(c, float) * k


def crack(im, *pts, dark=.42, lit=1.16, seed=0):
    """A crack through the points, its far lip catching the light."""
    r = np.random.default_rng(seed); on = np.zeros((N, N), bool)
    for (a, b), (c, d) in zip(pts, pts[1:]):
        n = int(max(abs(c - a), abs(d - b))) + 1
        for k in range(n + 1):
            x, y = a + (c - a) * k / n + r.choice([0, 0, 1, -1]) * (0 < k < n), b + (d - b) * k / n; on[int(round(y)) % N, int(round(x)) % N] = True
    lip = np.roll(on, (1, 1), (0, 1)) & ~on; dim(im, dark, on); dim(im, lit, lip)


def moss(im, x, y, r, seed=0, c=(.50, .60, .38), k=.75):
    """A furry patch, thinner at its rim, with lighter tips."""
    q = np.hypot(X - x, Y - y) / r; n = rough(seed, 16) * .6 + rough(seed + 1, 32) * .4; on = n > .24 + .5 * q ** 2; tint(im, c, on * k); tint(im, [min(1, v * 1.45) for v in c], (on & (rough(seed + 2, 32) > .66)) * .8); dim(im, .72, np.roll(on, (1, 0), (0, 1)) & ~on)


def tuft(im, x, y, c=(.62, .74, .44), n=5, high=5, seed=0):
    """Blades of grass out of a joint."""
    r = np.random.default_rng(seed + int(x * 7 + y)); dots(im, [(x + q, y + 1) for q in range(-2, 3)], (.16, .18, .14), .55)
    for k in range(n):
        x0 = x + (k - n // 2) * .8; h = high - abs(k - n // 2) - r.integers(0, 2)
        for j in range(max(2, int(h))):
            dots(im, [(round(x0 + (k - n / 2) * .22 * j), y - j)], [v * (.62 + .5 * j / high) for v in c], .95)


def bloom(im, x, y, c=(1, .98, .90), mid=(1, .80, .30), big=False):
    dots(im, [(x + a, y + b) for a, b in (((-1, 0), (1, 0), (0, -1), (0, 1)) if not big else ((-1, 0), (1, 0), (0, -1), (0, 1), (-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, -1), (-1, 1), (1, 1)))], c); dots(im, [(x, y)], mid); dots(im, [(x + 1, y + 2 + big)], (.2, .22, .18), .4)


def stone(im, x, y, r, c=(.80, .77, .72)):
    dx, dy = X + .5 - x, (Y + .5 - y) * 1.25; q = np.hypot(dx, dy); dim(im, .55, (np.hypot(dx - 1, dy - 1.4) < r) & (q >= r)); on = q < r; tint(im, c, on); dim(im, np.where(dx + dy < -r * .4, 1.16, np.where(dx + dy > r * .5, .74, 1)), on)


def knot(im, x, y, r=3.0, wide=1.6, c=(.26, .17, .13)):
    """A knot in the wood, the grain parting round it."""
    q = np.hypot((X + .5 - x) / wide, Y + .5 - y); dim(im, .84, (q < r * 1.9) & (np.abs(q - r * 1.55) < .55)); dim(im, .74, np.abs(q - r) < .55); tint(im, c, (q < r * .62) * .85); dim(im, 1.12, np.abs(q - r * 1.25) < .4)


def slab(im, x, y, w, h, c, k=1.0, nails=None, lip=1.22, foot=.60, shadow=.62):
    """A plate or a board laid on: lit along the top and left, in shadow below and to the right."""
    on = (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h); sh = (X >= x + 1) & (X < x + w + 1) & (Y >= y + 1) & (Y < y + h + 1) & ~on; dim(im, shadow, sh); tint(im, c, on * k); dim(im, lip, on & ((X < x + 1) | (Y < y + 1))); dim(im, foot, on & ((X >= x + w - 1) | (Y >= y + h - 1)))
    if nails is not None:
        dots(im, [(x + 1, y + 1), (x + w - 2, y + 1), (x + 1, y + h - 2), (x + w - 2, y + h - 2)], nails)


def gone(im, x, y, w, h, c=(.10, .09, .11)):
    """Something missing: a dark hole with a lit sill."""
    on = (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h); tint(im, c, on * .92); dim(im, .6, on & (Y < y + 1)); at = (X >= x) & (X < x + w) & (Y >= y + h) & (Y < y + h + 1); dim(im, 1.22, at)


def stain(im, x, y, r, k=.72, seed=0, sx=1.0, c=None):
    q = np.hypot((X - x) / sx, Y - y) / r + (rough(seed + 40, 8) - .5) * .8; on = np.clip((1.0 - q) * 2.4, 0, 1)
    if c is None:
        im *= (1 - (1 - k) * on)[..., None]
    else:
        tint(im, c, on * k)


def star(im, x, y, r, c, points=5, inner=.42, turn=0.0, k=1.0):
    dx, dy = X + .5 - x, Y + .5 - y; a = np.arctan2(dx, -dy) + turn; q = np.abs((a / math.tau * points) % 1 - .5) * 2; tint(im, c, (np.hypot(dx, dy) < r * (inner + (1 - inner) * q)) * k)


def moon(im, x, y, r, c, k=1.0, side=1):
    tint(im, c, ((np.hypot(X + .5 - x, Y + .5 - y) < r) & (np.hypot(X + .5 - x - side * r * .48, Y + .5 - y + r * .18) > r * .82)) * k)


def cog(im, x, y, r, teeth=8, c=(.86, .62, .28)):
    dx, dy = X + .5 - x, Y + .5 - y; q = np.hypot(dx, dy); a = np.arctan2(dy, dx); rim = r * (.82 + .18 * (np.cos(a * teeth) > 0)); on = (q < rim) & (q > r * .56) | (q < r * .24) | (q < r * .6) & (np.abs(np.cos(a * 2)) < .24); dim(im, .6, np.roll(on, (1, 1), (0, 1)) & ~on); tint(im, c, on * .95); tint(im, [min(1, v * 1.3) for v in c], on & (dx + dy < -r * .6))


def swap(im, x, y, w, h, pairs, near=.24):
    """Colours changed for others in a box: pairs of (from, to)."""
    on = (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h); was = im.copy()
    for a, b in pairs:
        m = on & (np.abs(was - np.array(a, float)).max(2) < near); lum = was.mean(2) / max(.05, np.mean(a)); im[m] = np.clip(np.array(b, float) * lum[m][:, None], 0, 1)


def fill(im, x, y, w, h, seed=0, near=None):
    """Paints a box over with what's round it (or with a colour), a little rough."""
    on = (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h); ring = (X >= x - 2) & (X < x + w + 2) & (Y >= y - 2) & (Y < y + h + 2) & ~on; c = np.median(im[ring], 0) if near is None else np.array(near, float); r = np.random.default_rng(seed); im[on] = np.clip(c * (1 + (r.random((int(on.sum()), 1)) - .5) * .06), 0, 1)


def prints(im, pts, k=.70, seed=0):
    """Paw prints: (x, y, way it goes)."""
    for x, y, a in pts:
        f = np.array([math.sin(a), -math.cos(a)]); s = np.array([-f[1], f[0]]); dim(im, k, np.hypot(X + .5 - x, Y + .5 - y) < 1.5); dots(im, [tuple(np.round(np.array([x, y]) + f * 2.4 + s * q - .5)) for q in (-1.5, 0, 1.5)], (0, 0, 0), 1 - k)


GREEN, BRASS, RUST, INK, CREAM = (.50, .60, .38), (.88, .66, .30), (.56, .30, .18), (.12, .10, .13), (.98, .94, .84)


def plaster(kind):
    """The other ways a carpenter braces a panel."""
    def draw(im):
        beam = np.median(im[34:38, 10:54].reshape(-1, 3), 0); wall = np.median(im[42:60, 10:58].reshape(-1, 3), 0); on = (X >= 6) & (X < 62) & (Y >= 5) & (Y < 33); im[on] = np.clip(wall * (1 + (rough(5 + kind, 32)[on][:, None] - .5) * .08), 0, 1); dim(im, .84, on & (Y < 6)); t = np.zeros((N, N), bool)
        for x0, x1 in (((60, 33),) if kind == 1 else ((8, 34), (34, 60))) if kind < 3 else ():
            t |= on & (np.abs((X - x0) - (Y - 4) * (x1 - x0) / 30.0) < 2.4)
        if kind == 2:
            t = on & ((np.abs(np.abs(X - 34) - (Y - 4) * .84) < 2.2))
        dim(im, .84, np.roll(t, 1, 0) & ~t & on); tint(im, beam, t); dim(im, 1 + (rough(9, 32) - .5) * .3, t)
        if kind == 1:
            crack(im, (14, 42), (20, 47), (19, 53), (25, 58), dark=.72, lit=1.0)
        else:
            stain(im, 42, 60, 10, .86, 3)
    return draw


def stucco(bare, line=None):
    def draw(im):
        for x, y, w in ((40, 14, 9), (45, 18, 9), (38, 22, 8), (10, 46, 8), (15, 50, 9)):
            fill(im, x - 1, y - 1, w + 2, 6, x, np.median(im[28:40, 20:34].reshape(-1, 3), 0))
        for x, y, w in bare:
            slab(im, x, y, w, 3, (.60, .53, .48) if (x + y) % 3 else (.52, .45, .41), lip=1.06, foot=.92, shadow=.66)
        if line:
            crack(im, *line, dark=.66, lit=1.0)
    return draw


def damask(kind):
    def draw(im):
        c = np.median(im[20:44, 14:20].reshape(-1, 3), 0); line = np.percentile(im.reshape(-1, 3), 97, axis=0); mid = c * .45 + line * .55; fill(im, 20, 21, 24, 30, 3, c)
        if kind == 1:
            star(im, 32, 33, 11, mid, 8, .40, 0, .95); star(im, 32, 33, 5, line, 4, .4, math.pi / 4, .9)
        else:
            moon(im, 31, 33, 9.5, mid); star(im, 36, 31, 4.2, line, 5, .42, .2, .95); dots(im, [(32, 46), (32, 48), (32, 20)], line, .8)
    return draw


def dance(seed):
    def draw(im):
        r = np.random.default_rng(seed); C = [(1.0, .30, .70), (.26, .96, .88), (1.0, .78, .24), (.54, .36, 1.0), (.36, .90, .40), (1.0, .46, .24)]
        for i in range(4):
            for j in range(4):
                c = np.array(C[int(r.integers(6))]); u, v = X - i * 16 - 7.5, Y - j * 16 - 7.5; q = np.maximum(np.abs(u), np.abs(v)); k = 1 - .1 * r.random(); im[q < 6.6] = c * k; im[q < 3.4] = np.minimum(1, c * .5 + .62) * k
    return draw


def tiles(kind):
    """Painted tiles: other flowers on the same whites."""
    P = [(.90, .46, .14), (.16, .36, .66), (.10, .52, .52), (.78, .20, .20), (.96, .76, .26)]

    def draw(im):
        for n, (x, y) in enumerate(((16, 16), (48, 16), (16, 48), (48, 48))):
            white = np.median(im[y - 14:y - 11, x - 5:x + 5].reshape(-1, 3), 0); im[np.hypot(X + .5 - x, Y + .5 - y) < 12.4] = white; a, b, c = P[(n * 2 + kind) % 5], P[(n + kind * 2 + 1) % 5], P[4 if kind == 1 else 3]
            if kind == 1:
                star(im, x, y, 11.5, a, 8, .55, 0); star(im, x, y, 7.5, b, 4, .5, math.pi / 4); tint(im, c, np.hypot(X + .5 - x, Y + .5 - y) < 2.6)
            else:
                for q in range(6):
                    t = q * math.tau / 6; tint(im, a if q % 2 else b, np.hypot(X + .5 - x - 7 * math.sin(t), Y + .5 - y + 7 * math.cos(t)) < 3.3)
                tint(im, c, np.hypot(X + .5 - x, Y + .5 - y) < 3.4); tint(im, CREAM, np.hypot(X + .5 - x, Y + .5 - y) < 1.3)
    return draw


def paper(stars, moons):
    """Starry paper with its stars somewhere else."""
    def draw(im):
        sky = np.median(im.reshape(-1, 3), 0); e = deep(im.shape); gold = (im[..., 0] > .45) & (e >= LOCK + 1); im[gold] = sky * .98
        for x, y, r, p in stars:
            star(im, x, y, r, (.98, .82, .42), p); tint(im, (1, .96, .78), np.hypot(X + .5 - x, Y + .5 - y) < r * .22)
        for x, y, r, s in moons:
            moon(im, x, y, r, (.90, .88, .98), 1, s)
    return draw


def mosaic(kind):
    def draw(im):
        q = np.hypot(X + .5 - 32, Y + .5 - 32); on = q < 27; g = .84 + .3 * rough(7, 8); im[on] = (np.array([.88, .80, .66]) * g[..., None])[on]
        if kind == 1:
            star(im, 32, 32, 27, (.86, .50, .30), 6, .44); star(im, 32, 32, 17, (.24, .34, .64), 6, .48, math.pi / 6); star(im, 32, 32, 8, (.98, .84, .42), 6, .5)
        else:
            star(im, 32, 32, 27, (.30, .54, .60), 12, .74, 0); tint(im, (.18, .22, .44), q < 17.5); moon(im, 31, 32, 12, (.98, .88, .56)); star(im, 38, 29, 4.5, (1, .96, .80), 5)
        dim(im, .86, on & ((X % 8 < 1) | (Y % 8 < 1)))
    return draw


def woven(kind):
    def draw(im):
        low = lambda a, b: np.median(im[a:b, 2:62].reshape(-1, 3), 0); red, teal, gold, plum = low(26, 28), low(4, 13), low(38, 44), low(56, 62)
        for x in (24, 40) if kind == 1 else (8, 24, 40, 56):
            im[(np.abs(X - x) < 7) & (Y >= 5) & (Y < 14)] = teal; bird = ((np.abs(X - x) < 5) & (np.abs(Y - 9) < 1.2)) | ((np.abs(X - x) < 1.4) & (np.abs(Y - 9) < 4)); tint(im, (.96, .78, .34) if kind == 1 else (.97, .92, .82), bird)
        for x in (24, 40) if kind == 2 else (8, 24, 40, 56):
            im[(np.abs(X - x) < 6) & (Y >= 54) & (Y < 62)] = plum; star(im, x, 58, 4.4, (.97, .92, .82) if kind == 1 else (.30, .74, .70), 4, .4)
        for x in range(4, 60, 7):
            dots(im, [(x, 40), (x + 1, 40), (x, 41), (x + 1, 41)] if kind == 1 else [(x, 39), (x - 1, 40), (x + 1, 40), (x, 41)], (.20, .12, .16) if kind == 1 else (.97, .92, .82))
    return draw


def patches(kind):
    """Another tinker's patches."""
    P = [(.70, .38, .24), (.42, .58, .52), (.80, .56, .32), (.60, .56, .64), (.36, .44, .62)]

    def draw(im):
        rib = np.median(im[:3].reshape(-1, 3), 0); on = (Y >= 2) & (Y < 62) & (X >= 2) & (X < 62); im[on] = (rib * (.86 + .22 * np.abs(np.sin(X * math.tau / 8)))[..., None])[on]
        for n, (x, y, w, h) in enumerate(((4, 5, 20, 24), (28, 4, 30, 16), (30, 26, 18, 32), (5, 36, 22, 20)) if kind == 1 else ((6, 4, 34, 18), (44, 8, 15, 26), (4, 27, 17, 30), (26, 38, 32, 19))):
            slab(im, x, y, w, h, P[(n * 2 + kind) % 5]); [star(im, a, b, 1.9, (.95, .82, .55), 4, .9) for a in (x + 3, x + w - 3) for b in (y + 3, y + h - 3)]
        tint(im, (.42, .20, .12), on * (rough(60 + kind, 8) > .66) * .5); im[on] *= (.86 + .26 * rough(70 + kind, 16))[on][:, None]
    return draw


def cogs(kind):
    def draw(im):
        for x, y, r in ((16, 16, 15), (48, 48, 15), (48, 16, 9), (16, 48, 9)):
            fill(im, x - r, y - r, 2 * r, 2 * r, x + y, (.44, .40, .48))
        im *= (1 + (rough(80 + kind, 12) - .5) * .24)[..., None]; dim(im, .62, (X % 16 < 1) | (Y % 16 < 1))
        for x, y, r, t in ((16, 48, 13, 10), (48, 16, 13, 10), (16, 16, 7, 8), (48, 48, 7, 8)) if kind == 1 else ((32, 32, 17, 14), (12, 12, 7, 8), (52, 12, 7, 8), (12, 52, 7, 8), (52, 52, 7, 8)):
            cog(im, x, y, r, t)
    return draw


def many(*fs):
    return lambda im: [f(im) for f in fs] and None


def on(f, *a, **k):
    return lambda im: f(im, *a, **k)


BONE = (.96, .92, .84)
# What each version has that the first hasn't: (B's, C's).
EXTRAS = {
    'Terrain/Brick': (many(on(gone, 25, 25, 14, 6), on(moss, 24, 33, 6, 1)), many(on(crack, (10, 18), (18, 24), (20, 32), (29, 38), (31, 46)), on(slab, 33, 41, 14, 6, (.84, .78, .68), .7))),
    'Terrain/Cobble': (many(on(tuft, 22, 24), on(tuft, 45, 40, seed=2), on(tuft, 14, 48, n=4, seed=3)), many(on(moss, 20, 42, 10, 3), on(crack, (38, 18), (43, 22), (45, 28)), on(tuft, 50, 14, n=4))),
    'Terrain/DeckPlate': (many(on(stain, 40, 22, 11, .62, 1), on(stain, 18, 46, 7, .7, 2)), many(on(slab, 36, 36, 20, 18, (.62, .56, .52), .75, (.96, .92, .86)), on(crack, (8, 12), (20, 14), (24, 20), dark=.7))),
    'Terrain/DesertSand': (many(on(stone, 18, 22, 3.2), on(stone, 23, 25, 2.0), on(stone, 44, 46, 2.6), on(tuft, 40, 20, (.84, .76, .50))), many(on(prints, [(16, 50, .5), (22, 42, .6), (28, 35, .7), (35, 28, .8), (43, 22, .8)]), on(stone, 48, 44, 2.4))),
    'Terrain/Dirt': (many(on(tuft, 20, 26), on(tuft, 46, 44, seed=1), on(stone, 36, 18, 3.0)), many(on(prints, [(20, 52, .1), (25, 44, .1), (20, 36, .1), (25, 28, .1), (20, 20, .1), (25, 12, .1)], .74), on(stone, 46, 34, 3.4), on(stone, 42, 38, 1.9))),
    'Terrain/Flagstone': (many(on(crack, (18, 26), (26, 30), (30, 36), (40, 38)), on(moss, 14, 40, 7, 5)), many(on(tuft, 34, 24), on(tuft, 18, 44, n=4, seed=4), on(stain, 44, 46, 10, .84, 6))),
    'Terrain/ForestFloor': (lambda im: [(tint(im, (.92, .88, .80), (np.abs(X - x) < 1) & (Y > y) & (Y < y + 4)), dim(im, .5, np.hypot(X - x - 1, (Y - y - 5) * 2) < r), tint(im, (.86, .36, .26), (np.hypot(X + .5 - x, (Y + .5 - y) * 1.4) < r) & (Y < y + 1)), dots(im, [(x - 1, y - 1), (x + 1, y - 2)], CREAM)) for x, y, r in ((22, 24, 3.6), (28, 28, 2.6), (44, 44, 3.4))] and None, many(on(moss, 40, 24, 11, 7, k=.6), on(tuft, 18, 42), on(tuft, 24, 46, seed=3))),
    'Terrain/Grass': (many(*[on(bloom, x, y, (1, 1, .96)) for x, y in ((14, 18), (20, 24), (15, 27), (44, 40), (50, 45), (42, 48), (38, 14))]), many(on(stone, 40, 22, 3.8, (.74, .74, .70)), on(stone, 45, 25, 2.2, (.70, .70, .68)), *[on(tuft, x, y, (.70, .86, .52), 5, 7, 1) for x, y in ((18, 20), (24, 46), (46, 50), (12, 38))])),
    'Terrain/MineRock': (lambda im: [(tint(im, (.46, .70, .82), (np.abs((X - x) - (y - Y) * t) < 1.6) & (Y <= y) & (Y > y - h)), tint(im, (.80, .94, .98), (np.abs((X - x + 1) - (y - Y) * t) < .6) & (Y <= y) & (Y > y - h + 1))) for x, y, t, h in ((22, 28, -.4, 9), (26, 29, .1, 12), (30, 28, .5, 8), (46, 50, -.2, 8), (49, 50, .3, 6))] and None, many(*[on(crack, (x, y), (x + 5, y - 6), dark=.5, lit=1.5) for x, y in ((14, 30), (18, 33), (23, 34), (38, 20), (43, 22), (40, 50), (45, 52))])),
    'Terrain/MountainRock': (many(on(moss, 22, 26, 9, 8, (.62, .66, .46), .55), on(moss, 46, 46, 7, 9, (.70, .62, .40), .5)), many(on(crack, (36, 8), (33, 18), (39, 26), (35, 38), (41, 48)), on(tuft, 20, 44, n=4))),
    'Terrain/MountainSnow': (many(on(prints, [(18, 54, .4), (24, 46, .5), (31, 39, .6), (39, 33, .7), (47, 28, .8)], .80),), many(on(stone, 24, 26, 4.4, (.62, .62, .70)), on(stone, 30, 29, 2.6, (.56, .56, .66)), on(stain, 44, 46, 10, .93, 5))),
    'Terrain/RailTies': (many(on(crack, (12, 20), (24, 18), (38, 20), dark=.5), on(tuft, 46, 28), on(tuft, 16, 44, seed=2)), many(on(stain, 34, 32, 12, .6, 3, 1.5), on(stone, 22, 12, 2.6), on(knot, 44, 35, 2.0, 2.0))),
    'Terrain/RedRock': (many(on(crack, (20, 12), (24, 22), (21, 32), (28, 44)), on(tuft, 44, 40, (.74, .70, .46))), many(on(gone, 30, 26, 9, 3, (.24, .15, .14)), on(stone, 34, 28, 1.6), on(crack, (46, 16), (43, 28), (48, 36), dark=.55))),
    'Terrain/Sludge': (many(on(cog, 24, 24, 6, 8, (.62, .54, .44)), on(stone, 44, 44, 2.0)), many(on(stain, 38, 26, 9, .7, 4, c=(.30, .40, .16)), *[on(stone, x, y, r, (.52, .66, .26)) for x, y, r in ((36, 25, 1.8), (41, 27, 1.3), (33, 29, 1.1))])),
    'Terrain/StoneWall': (many(on(moss, 18, 34, 9, 11), on(moss, 40, 16, 6, 12)), many(on(crack, (38, 34), (42, 40), (40, 46), (46, 52)), on(crack, (14, 14), (20, 19), (19, 25)), on(tuft, 34, 32, n=4, high=4))),
    'Terrain/WoodPlanks': (many(on(knot, 22, 20, 1.9, 1.9), on(knot, 46, 44, 1.6, 2.0), on(stain, 40, 22, 9, .82, 1)), many(on(slab, 16, 25, 28, 7, (.78, .66, .50), .75, INK), on(knot, 50, 52, 1.6))),
    'Street/Adobe': (many(on(crack, (18, 14), (24, 24), (20, 34), (30, 44), dark=.66, lit=1.0),), many(on(gone, 38, 22, 8, 5, (.36, .26, .20)), on(stain, 22, 46, 10, .88, 2))),
    'Street/Bark': (many(on(knot, 38, 30, 4.4, .8, (.12, .08, .08)),), many(on(moss, 22, 40, 11, 15), lambda im: [(dim(im, .5, np.hypot((X - x) / 1.6, Y - y - 1) < 3), tint(im, (.92, .80, .62), (np.hypot((X - x) / 1.6, Y - y) < 3) & (Y <= y)), dim(im, .8, (np.abs(X - x) < 5) & (np.abs(Y - y) < .6))) for x, y in ((44, 20), (47, 26), (43, 31))] and None)),
    'Street/Boards': (many(on(knot, 20, 24, 2.6, .8), on(knot, 44, 46, 2.2, .8), on(crack, (28, 40), (28, 58), dark=.5, lit=1.1)), many(on(slab, 14, 24, 34, 8, (.70, .58, .46), .85, INK), on(knot, 52, 50, 2.2, .8))),
    'Street/Cactus': (many(*[on(bloom, x, y, (.98, .52, .60), (1, .90, .50), True) for x, y in ((18, 20), (42, 14), (34, 44))]), many(on(gone, 34, 24, 5, 7, (.30, .24, .16)), on(crack, (18, 40), (22, 46), dark=.6))),
    'Street/Chalkboard': (lambda im: [star(im, 20, 40, 8, (.86, .90, .88), 5, .5), star(im, 20, 40, 6, (.14, .20, .18), 5, .5)] and None, lambda im: [tint(im, (.86, .90, .88), np.abs(np.hypot(X - 42, Y - 34) - 8) < .7), tint(im, (.96, .84, .50), np.abs(np.hypot(X - 42, Y - 34) - 4) < .7), stain(im, 20, 20, 9, .35, 4, 1.4, (.34, .42, .38))] and None),
    'Street/Clapboard': (many(on(knot, 24, 20, 1.8, 2.0), on(knot, 46, 44, 1.6, 2.0), on(crack, (30, 28), (44, 29), dark=.5, lit=1.1)), many(on(slab, 14, 25, 32, 6, (.86, .76, .60), .7, INK), on(stain, 44, 50, 9, .8, 2, 1.6))),
    'Street/Cloth': (lambda im: [dim(im, np.where((X + Y) % 4 < 2, 1.22, .74), (np.abs(X - 24) < 5) & (np.abs(Y - 26) < 5)), dim(im, .70, (np.maximum(np.abs(X - 24), np.abs(Y - 26)).astype(int) == 6) & ((X + Y) % 3 < 2))] and None, lambda im: dim(im, 1 + .10 * np.sin((X * .5 + Y) * math.tau / 40) * np.clip(deep((N, N)) / 12, 0, 1))),
    'Street/Corrugated': (many(on(stain, 24, 46, 11, .62, 3, 1, (.52, .28, .16)), on(gone, 26, 48, 4, 5)), many(on(slab, 32, 8, 22, 20, (.70, .62, .56), .8, (.98, .94, .88)), on(stain, 18, 50, 7, .5, 5, 1, (.50, .28, .18)))),
    'Street/Hedge': (many(*[on(bloom, x, y, (1, .82, .88), (1, .94, .70)) for x, y in ((14, 16), (26, 28), (46, 18), (38, 44), (18, 48), (52, 50))]), many(on(stain, 38, 28, 8, .50, 6), *[on(dots, [(x, y), (x + 1, y), (x, y + 1), (x + 1, y + 1)], (.86, .34, .30)) for x, y in ((16, 20), (20, 23), (50, 46), (46, 50), (28, 52))])),
    'Street/Leaves': (many(*[on(bloom, x, y, (1, .86, .90), (1, .90, .60), True) for x, y in ((18, 22), (44, 16), (34, 46))]), many(on(stain, 26, 38, 10, .46, 7), on(stain, 48, 20, 6, .55, 8), *[on(stone, x, y, 2.0, (.94, .62, .34)) for x, y in ((44, 42), (48, 46), (16, 16))])),
    'Street/Metal': (many(*[on(gone, 38, y, 18, 2) for y in (40, 44, 48, 52, 56)]), many(on(crack, (8, 22), (24, 10), dark=.74, lit=1.2), on(stain, 20, 46, 9, .55, 6, 1, (.52, .32, .22)), on(slab, 40, 8, 16, 14, (.60, .58, .62), .8, (.94, .94, .96)))),
    'Street/Plaster': (plaster(1), plaster(2)),
    'Street/RoofTiles': (many(on(slab, 21, 16, 7, 8, (.92, .84, .74), .55, lip=1.1, foot=.7), on(slab, 41, 40, 7, 8, (.94, .86, .76), .5, lip=1.1, foot=.7), on(moss, 16, 46, 7, 21)), many(on(gone, 36, 24, 7, 6), on(slab, 38, 32, 7, 7, (.60, .54, .48), .7), on(moss, 20, 20, 7, 23), on(moss, 46, 50, 6, 24))),
    'Street/Sand': (many(on(prints, [(16, 20, 1.8), (25, 23, 1.8), (34, 25, 1.9), (44, 28, 1.9)], .74), on(stone, 24, 46, 2.2)), lambda im: [(tint(im, CREAM, (np.hypot(X - x, (Y - y) * 1.3) < 3.4) & (Y < y + 1)), dim(im, .82, (np.hypot(X - x, (Y - y) * 1.3) < 3.4) & (Y < y + 1) & ((X - x).astype(int) % 2 == 0))) for x, y in ((22, 24), (44, 46))] + [stone(im, 42, 18, 2.0)] and None),
    'Street/Shingles': (many(on(gone, 21, 25, 8, 6), on(moss, 44, 42, 8, 25)), many(on(slab, 36, 16, 9, 8, (.86, .72, .52), .6, lip=1.1, foot=.7), on(crack, (18, 40), (18, 47), dark=.4), on(moss, 14, 22, 6, 27))),
    'Street/Stucco': (stucco(((14, 12, 9), (19, 16, 8), (42, 42, 9), (37, 46, 9), (44, 50, 8))), stucco(((30, 30, 8),), ((16, 8), (20, 18), (17, 28), (26, 40), (24, 52)))),
    'Street/Timber': (lambda im: [fill(im, 35, 15, 11, 11, 2), knot(im, 18, 42, 3.2, .8), crack(im, (44, 12), (45, 30), (44, 44), dark=.5, lit=1.1)] and None, lambda im: [fill(im, 35, 15, 11, 11, 4), knot(im, 28, 18, 2.4, .8), knot(im, 46, 48, 2.8, .8), stain(im, 16, 30, 9, .8, 3)] and None),
    'Street/Velvet': (lambda im: dim(im, 1 + .16 * np.sin(Y * math.tau / 64 * 1 + 1) * np.clip(deep((N, N)) / 14, 0, 1)), lambda im: dim(im, 1 + .16 * np.sin((X + Y) * math.tau / 64 + 2) * np.clip(deep((N, N)) / 14, 0, 1))),
    'Hub/CastleStone': (many(on(crack, (18, 18), (24, 23), (22, 29)), on(moss, 40, 40, 9, 31, (.52, .66, .44), .6)), lambda im: [(tint(im, (.34, .52, .32), (np.hypot(X - x, Y - y) < 1.9)), tint(im, (.54, .72, .44), (np.hypot(X - x + .8, Y - y + .8) < 1.0))) for x, y in ((14, 12), (17, 16), (15, 20), (19, 23), (18, 28), (22, 31), (20, 36), (24, 39), (25, 44), (44, 34), (46, 38), (43, 42))] and None),
    'Hub/Chequer': (many(on(star, 48, 16, 8, (.90, .72, .36), 8, .40), on(star, 16, 48, 8, (.46, .34, .54), 8, .40)), many(on(crack, (8, 40), (16, 46), (20, 56), dark=.72, lit=1.0), on(star, 16, 16, 7, (.90, .72, .36), 4, .34), on(star, 48, 48, 7, (.90, .72, .36), 4, .34))),
    'Hub/CogTile': (cogs(1), cogs(2)),
    'Hub/CopperShingle': (many(on(stain, 24, 24, 10, .75, 3, 1.2, (.36, .68, .58)),), many(on(gone, 25, 33, 14, 12, (.24, .13, .12)), on(stain, 46, 18, 8, .7, 5, 1.2, (.36, .68, .58)))),
    'Hub/Damask': (damask(1), damask(2)), 'Hub/PaleDamask': (damask(1), damask(2)), 'Hub/DanceTile': (dance(5), dance(11)),
    'Hub/Decking': (many(on(knot, 24, 22, 2.2, .7), on(knot, 40, 46, 2.0, .7), on(stain, 26, 46, 8, .84, 2)), many(on(crack, (26, 14), (27, 30), dark=.5, lit=1.1), on(knot, 48, 26, 2.2, .7), on(tuft, 33, 46, n=3, high=4))),
    'Hub/FishScale': (many(on(gone, 26, 33, 11, 6, (.30, .30, .32)), on(moss, 44, 18, 7, 33, (.56, .64, .50), .5)), many(on(slab, 24, 17, 14, 7, (.98, .98, .98), .35, lip=1.05, foot=.8, shadow=.8), on(stain, 44, 44, 11, .82, 3))),
    'Hub/Foliage': (many(*[on(bloom, x, y, (1, .92, .96), (1, .88, .56), True) for x, y in ((20, 18), (44, 30), (26, 46))]), many(*[on(stone, x, y, 2.2, (.96, .80, .74)) for x, y in ((18, 26), (22, 29), (46, 18), (42, 48), (46, 51))])),
    'Hub/Hazard': (many(on(stain, 24, 28, 9, .7, 4, 1, (.44, .34, .30)), on(crack, (38, 38), (50, 50), dark=.6)), many(on(slab, 30, 14, 20, 16, (.50, .44, .44), .9, (.86, .80, .70)), on(stain, 20, 46, 7, .6, 6, 1, (.44, .34, .30)))),
    'Hub/Herringbone': (many(on(moss, 22, 40, 7, 35), on(moss, 44, 18, 6, 36), on(tuft, 40, 40, n=4, high=4)), many(on(crack, (18, 20), (28, 24), (30, 32)), on(stain, 44, 44, 10, .80, 5))),
    'Hub/HexGrate': (lambda im: [cog(im, 32, 28, 6.4, 8), tint(im, (.96, .60, .20), (np.hypot(X + .5 - 16, Y + .5 - 40) < 5.0) * .55)] and None, lambda im: [tint(im, (.56, .52, .52), np.hypot(X + .5 - 32, Y + .5 - 32) < 6.2), star(im, 32, 32, 2.2, (.90, .84, .76), 4, .9), dim(im, .6, np.abs(np.hypot(X + .5 - 32, Y + .5 - 32) - 6.2) < .7), stain(im, 46, 48, 9, .6, 8, 1, (.62, .30, .16))] and None),
    'Hub/Hull': (many(on(slab, 18, 17, 26, 7, (.88, .82, .72), .9, (.46, .38, .34)), on(knot, 44, 44, 1.5, 2)), many(*[on(stone, x, y, r, (.86, .84, .78)) for x, y, r in ((22, 44, 2.2), (26, 47, 1.7), (20, 49, 1.5), (45, 20, 1.8), (48, 23, 1.4))], on(crack, (26, 28), (44, 29), dark=.6, lit=1.0))),
    'Hub/Ivy': (many(*[on(bloom, x, y, (.98, .94, 1), (1, .84, .40), True) for x, y in ((18, 20), (42, 34), (24, 48))]), many(*[on(bloom, x, y, (.66, .52, .92), (1, .92, .60)) for x, y in ((14, 32), (30, 16), (48, 22), (38, 50), (22, 42))])),
    'Hub/Lode': (None, None), 'Hub/Marble': (None, on(crack, (16, 14), (26, 24), (30, 38), (44, 46), dark=.86, lit=1.0)),
    'Hub/Mud': (on(crack, (16, 18), (24, 26), (22, 36), (32, 46), dark=.68, lit=1.0), lambda im: [dim(im, .82, (np.hypot((X - 34) / 1.0, Y - 34) < 4)), [dim(im, .82, (np.abs((X - 34) * math.cos(t) - (Y - 34) * math.sin(t)) < 1.0) & (((X - 34) * math.sin(t) + (Y - 34) * math.cos(t)) < -3) & (np.hypot(X - 34, Y - 34) < 9.5)) for t in (-.5, -.17, .17, .5)]] and None),
    'Hub/NeonCarpet': (None, None),
    'Hub/PaintBoard': (many(on(knot, 24, 28, 1.5, 2.2), on(stain, 44, 46, 8, .45, 4, 1.6, (.60, .48, .38))), many(on(slab, 16, 34, 30, 6, (.84, .78, .68), .8, (.42, .34, .30)), on(stain, 44, 16, 7, .4, 7, 1.6, (.60, .48, .38)))),
    'Hub/PaintPlank': (many(on(knot, 32, 24, 2.0, .8), on(stain, 18, 44, 8, .45, 4, .7, (.60, .48, .38))), many(on(slab, 16, 26, 32, 8, (.86, .80, .72), .85, (.42, .34, .30)), on(knot, 44, 50, 1.8, .8))),
    'Hub/PaintedTile': (tiles(1), tiles(2)),
    'Hub/PaleBoards': (many(on(knot, 20, 24, 2.0, .7), on(knot, 44, 42, 2.2, .7)), many(on(stain, 28, 36, 11, .82, 2), on(knot, 36, 16, 1.8, .7), on(crack, (44, 34), (44, 50), dark=.6, lit=1.0))),
    'Hub/Panelling': (lambda im: [star(im, x, y, 7.5, (.86, .62, .28), 4, .42) for x, y in ((16, 16), (48, 48))] and None, lambda im: [tint(im, (.86, .62, .28), (np.abs(np.abs(X - x) + np.abs(Y - y) - 6) < .8)) for x, y in ((48, 16), (16, 48))] + [knot(im, 16, 16, 2.4, .8)] and None),
    'Hub/Parquet': (many(on(star, 32, 32, 7, (.96, .74, .40), 8, .42), on(star, 32, 32, 3.5, (.40, .24, .14), 4, .4)), many(on(stain, 24, 24, 9, .78, 3), on(stain, 46, 46, 8, .84, 4), on(crack, (34, 18), (46, 18), dark=.6))),
    'Hub/PatchTin': (patches(1), patches(2)),
    'Hub/PeacockCarpet': (lambda im: swap(im, 4, 4, 56, 56, [((.07, .40, .44), (.16, .30, .58)), ((.40, .86, .82), (.98, .84, .50))]), lambda im: swap(im, 4, 4, 56, 56, [((.66, .30, .20), (.34, .42, .30)), ((.24, .10, .38), (.60, .12, .20))])),
    'Hub/Pinstripe': (lambda im: [(fill(im, x - 5, y - 8, 10, 16, 3), star(im, x, y, 4.6, (.70, .58, .50), 5, .45)) for x, y in ((12, 48),)] + [star(im, 44, 32, 4.6, (.66, .54, .48), 8, .5)] and None, many(on(stain, 28, 30, 13, .90, 2), on(stain, 46, 48, 9, .92, 4))),
    'Hub/Pipework': (lambda im: [tint(im, (.94, .92, .86), np.hypot(X + .5 - 29, Y + .5 - 32) < 6.4), tint(im, (.40, .28, .16), np.abs(np.hypot(X + .5 - 29, Y + .5 - 32) - 6.4) < .9), tint(im, (.80, .22, .18), (np.abs((X - 28.5) + (Y - 31.5)) < 1.0) & (X >= 28) & (X < 33) & (Y <= 32))] and None, lambda im: [tint(im, (.80, .24, .18), np.abs(np.hypot(X + .5 - 30, Y + .5 - 26) - 6.6) < 1.2), tint(im, (.80, .24, .18), ((np.abs(X - 29.5) < 1) | (np.abs(Y - 25.5) < 1)) & (np.hypot(X + .5 - 30, Y + .5 - 26) < 6)), star(im, 30, 26, 2.2, (.95, .84, .55), 4, .9)] and None),
    'Hub/PressedTin': (lambda im: [(fill(im, x - 9, y - 9, 18, 18, 2, np.median(im[y - 11:y + 11, x - 11:x + 11].reshape(-1, 3), 0)), [(star(im, x + .6, y + .8, r, (.58, .58, .60), 8, .5), star(im, x, y, r, (.94, .93, .92), 8, .5)) for r in (8,)], tint(im, (.70, .70, .72), np.hypot(X + .5 - x, Y + .5 - y) < 2.2)) for x, y in ((16, 48), (48, 16))] and None, many(on(stain, 46, 48, 8, .5, 3, 1, (.62, .44, .34)), on(stain, 20, 18, 9, .82, 4))),
    'Hub/Quilted': (lambda im: [dim(im, .62, ((np.maximum(np.abs(X - 32), np.abs(Y - 32)).astype(int) == 8) & ((X + Y) % 3 < 2))), dim(im, .90, np.maximum(np.abs(X - 32), np.abs(Y - 32)) < 8)] and None, lambda im: [dim(im, .55, np.hypot(X + .5 - 32, Y + .5 - 32) < 2.4), crack(im, (32, 34), (33, 40), dark=.6, lit=1.0)] and None),
    'Hub/Reed': (lambda im: dim(im, np.where(Y % 2 < 1, .62, .9), (Y >= 28) & (Y < 34) & (X >= 3) & (X < 61)), many(*[on(crack, (x, y), (x + 5, y + 9), dark=1.24, lit=.70) for x, y in ((14, 14), (30, 20), (42, 38), (22, 44))], on(stain, 44, 18, 8, .74, 3))),
    'Hub/RingPave': (many(on(crack, (18, 24), (28, 30), (27, 40)), on(tuft, 44, 32, n=4, high=4)), many(on(moss, 20, 43, 7, 41), on(stain, 44, 24, 10, .84, 2), on(crack, (42, 46), (50, 52)))),
    'Hub/Rivet': (many(on(slab, 38, 8, 18, 16, (.66, .52, .44), .85, (.92, .86, .80)), on(stain, 18, 46, 8, .55, 3, 1, RUST)), many(*[on(gone, 8, y, 17, 2) for y in (40, 44, 48, 52)], on(crack, (38, 24), (54, 10), dark=.72, lit=1.2))),
    'Hub/RoadDust': (many(on(prints, [(18, 54, .1), (23, 45, .1), (18, 36, .1), (23, 27, .1), (18, 18, .1), (23, 10, .1)], .76), on(tuft, 46, 42, (.86, .74, .46))), many(on(stone, 42, 24, 3.4, (.84, .66, .52)), on(stone, 47, 27, 2.0, (.80, .60, .48)), on(tuft, 18, 40, (.86, .74, .46), seed=2))),
    'Hub/SootBrick': (many(on(gone, 17, 25, 14, 6), on(moss, 42, 42, 8, 45, (.40, .54, .34))), many(on(crack, (36, 10), (40, 20), (37, 30), (45, 42)), on(slab, 17, 41, 14, 6, (.76, .46, .36), .7))),
    'Hub/StarMosaic': (mosaic(1), mosaic(2)),
    'Hub/StarPaper': (paper(((44, 20, 7, 5), (18, 42, 7, 5), (20, 14, 3.4, 4), (48, 46, 3.4, 4), (32, 32, 2.6, 4), (33, 54, 2.6, 4)), ()), paper(((14, 22, 5, 5), (50, 26, 3.4, 4), (44, 52, 5, 5), (20, 50, 3.0, 4), (36, 12, 2.6, 4)), ((32, 34, 8, 1),))),
    'Hub/Strata': (many(on(crack, (24, 12), (28, 24), (25, 36), (33, 50), dark=.60),), lambda im: [[tint(im, (.99, .90, .74), (np.abs(np.hypot(X - 34, Y - 36) - (2 + 5 * ((np.arctan2(Y - 36, X - 34) / math.tau) % 1) + 0)) < .9))], crack(im, (12, 16), (20, 22), dark=.66)] and None),
    'Hub/SunPave': (many(on(tuft, 26, 30, (.72, .74, .42)), on(tuft, 46, 44, (.72, .74, .42), seed=2), on(crack, (14, 16), (22, 20), dark=.6)), many(on(star, 34, 36, 6.5, (.92, .50, .20), 8, .55), on(star, 34, 36, 3.4, (1, .80, .36), 8, .9), on(tuft, 16, 48, (.72, .74, .42)))),
    'Hub/Tartan': (lambda im: dim(im, 1 + .20 * (rough(51, 8) - .5) * np.clip(deep((N, N)) / 8, 0, 1)), lambda im: dim(im, 1 + .24 * (rough(52, 6) - .5) * np.clip(deep((N, N)) / 8, 0, 1))),
    'Hub/Veil': (None, None), 'Hub/VeinRock': (many(on(stain, 40, 24, 8, .6, 3, 1, (.96, .70, .26)),), lambda im: [(tint(im, (.62, .44, .86), (np.abs((X - x) - (y - Y) * t) < 1.7) & (Y <= y) & (Y > y - h)), tint(im, (.90, .78, 1), (np.abs((X - x + 1) - (y - Y) * t) < .6) & (Y <= y) & (Y > y - h + 1))) for x, y, t, h in ((24, 34, -.4, 10), (28, 35, .1, 13), (32, 34, .5, 9))] and None),
    'Hub/Woven': (woven(1), woven(2)), 'Water/WaterRipple': (None, None), 'Water/WaterfallStreaks': (None, None),
}


# ------------------------------------------------------------------ the ones that move: f(picture, which version, frame) -> that frame
def glows(im, on, seed, low=.55, high=1.35, spark=None, waves=1):
    """Every spot of 'on' brightens and dims in its own time."""
    def frame(f):
        out = im.copy(); ids, n = label(on, np.ones((3, 3))); r = np.random.default_rng(seed); e = deep(im.shape)
        for k in range(1, n + 1):
            m = ids == k; t = r.random(); h = r.integers(1, waves + 1)
            if e[m].min() < LOCK + 1:
                continue
            q = .5 + .5 * math.sin((f / FRAMES * h + t) * math.tau); out[m] = np.clip(im[m] * (low + (high - low) * q), 0, 1)
            if spark is not None and q > .93:
                y, x = (int(round(v.mean())) for v in np.nonzero(m)); g = 2 + int(math.sqrt(m.sum()) * .6); [dots(out, [(x + a * j, y + b * j)], spark, .9 - .2 * j / g) for j in range(1, g + 1) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)) if LOCK < x + a * j < N - 1 - LOCK and LOCK < y + b * j < N - 1 - LOCK]
        return out
    return frame


def star_paper(im, v, f):
    return glows(im, im[..., 0] > .5, 20 + v, .55, 1.12, (1, .95, .72))(f)


def neon(im, v, f):
    return glows(im, im.max(2) > .5, 30 + v, .45, 1.15)(f)


def seams(gold, k=.55):
    """A gleam running down the gold in the rock (it leaves one tile as it enters the next)."""
    def frame(im, v, f):
        on = gold(im); t = (X + 2 * Y) / N - f / FRAMES; g = np.clip(np.cos(t * math.tau), 0, 1) ** 3; out = im * (1 + (on * (g * k * 1.6 - k * .45)))[..., None]; return np.clip(out, 0, 1)
    return frame


def dance_floor(im, v, f):
    """The lights change on the beat, each square to a colour of its own, and dim a little before they do."""
    if f < 2:
        return im * (1 if f == 0 else .9)
    out = im.copy(); dance(100 + v * 10 + f // 2)(out); edge = deep(im.shape) < LOCK; out[edge] = im[edge]; return out * (1 if f % 2 == 0 else .9)


def turning(im, v, f):
    """Cogs at work: neighbours turn opposite ways, one spoke on every eight frames."""
    out = im.copy()
    for n, (x, y, r, t, d) in enumerate((((16, 16, 13, 10, 1), (48, 48, 13, 10, 1), (48, 16, 7, 8, -1), (16, 48, 7, 8, -1)), ((16, 48, 13, 10, 1), (48, 16, 13, 10, 1), (16, 16, 7, 8, -1), (48, 48, 7, 8, -1)), ((32, 32, 17, 15, 1), (12, 12, 7, 8, -1), (52, 12, 7, 8, -1), (12, 52, 7, 8, -1), (52, 52, 7, 8, -1)))[v]):
        spokes = 5 if t % 5 == 0 else 4; a0 = d * f / FRAMES * math.tau / spokes; dx, dy = X + .5 - x, Y + .5 - y; q = np.hypot(dx, dy); a = np.arctan2(dy, dx) - a0; m = q < r + 1.6; bed = np.array([.44, .40, .48]) * (1 + (rough(90 + v, 12) - .5) * .24)[..., None]; seam = (X % 16 < 1) | (Y % 16 < 1); bed = bed * np.where(seam, .62, 1)[..., None]; out[m] = bed[m]
        rim = r * (.84 + .16 * (np.cos(a * t) > 0)); on = (q < rim) & (q > r * .56) | (q < r * .22) | (q < r * .6) & (np.abs(np.cos(a * spokes / 2)) < .22); dim(out, .6, np.roll(on, (1, 1), (0, 1)) & ~on & m); tint(out, (.86, .62, .28), on * .95); tint(out, (1.0, .84, .48), on & (dx + dy < -r * .6)); tint(out, (.50, .32, .18), (on & (dx + dy > r * .8)) * .8)
    return out


def bubbling(im, v, f):
    """Bubbles come up in the pools, swell and burst."""
    out = im.copy(); pool = np.argwhere((im.max(2) < .24) & (deep(im.shape) > 7)); r = np.random.default_rng(40 + v)
    if len(pool) < 12:
        pool = np.argwhere(deep(im.shape) > 14)
    for k in range(7):
        y, x = pool[int(r.integers(len(pool)))]; t = (f + int(r.integers(FRAMES))) % FRAMES
        if t < 5:
            q = np.hypot(X - x, Y - y); s = .8 + t * .62; tint(out, (.34, .36, .22), q < s); tint(out, (.70, .74, .42), np.abs(q - s) < .55); dots(out, [(x - s * .4, y - s * .4)], (.96, .96, .80))
        elif t == 5:
            tint(out, (.70, .74, .42), (np.abs(np.hypot(X - x, Y - y) - 4.4) < .5) & ((X + Y) % 2 < 1))
    return out


def grate(im, v, f):
    """Something's burning a long way under the grate."""
    out = im.copy()
    for k, (x, y) in enumerate((((32, 32), (16, 24)), ((16, 40), (48, 24)), ((48, 40),))[v]):
        q = np.hypot(X + .5 - x, Y + .5 - y); g = .32 + .20 * math.sin((f / FRAMES + k * .37 + v * .2) * math.tau) + .10 * math.sin((f / FRAMES * 2 + k * .61) * math.tau); hole = (im.max(2) < .2) | (v == 1 and k == 0) & (q < 5.2); tint(out, (.96, .52, .16), (q < 5.4) * hole * g); tint(out, (1, .80, .36), (q < 2.4) * hole * g)
    if v == 1:
        x, y, r = 32, 28, 6.4; m = np.hypot(X + .5 - x, Y + .5 - y) < 7; dx, dy = X + .5 - x, Y + .5 - y; q = np.hypot(dx, dy); a = np.arctan2(dy, dx) + f / FRAMES * math.tau / 4; out[m] = (.08, .06, .08); on = (q < r * (.80 + .20 * (np.cos(a * 8) > 0))) & (q > r * .5) | (q < r * .24) | (q < r * .6) & (np.abs(np.cos(a * 2)) < .26); tint(out, (.86, .62, .28), on); tint(out, (1, .84, .48), on & (dx + dy < -r * .6))
    return out


def gauges(im, v, f):
    """The needle won't keep still, and the valve lets off steam."""
    out = im.copy(); t = math.sin(f / FRAMES * math.tau) * .5 + math.sin(f / FRAMES * math.tau * 3) * .25
    if v == 1:
        q = np.hypot(X + .5 - 29, Y + .5 - 32); tint(out, (.94, .92, .86), q < 5.4); d = np.array([math.sin(.8 + t), -math.cos(.8 + t)]); s = (X + .5 - 29) * d[0] + (Y + .5 - 32) * d[1]; w = np.abs((X + .5 - 29) * d[1] - (Y + .5 - 32) * d[0]); tint(out, (.80, .22, .18), (w < .8) & (s > -1) & (s < 4.8))
    if v == 2:
        for k in range(3):
            u = ((f + k * 2.7) % FRAMES) / FRAMES; tint(out, (.92, .92, .94), (np.hypot(X - 39 - 6 * u, Y - 22 + 14 * u) < 1.4 + 3.4 * u) * (.6 * (1 - u)))
    return out


def flowing(im, v, f):
    raise NotImplementedError                       # (drawn frame by frame: FLOWING)


MOVING = {'Hub/Lode': flowing, 'Hub/Veil': flowing, 'Hub/StarPaper': star_paper, 'Hub/NeonCarpet': neon, 'Hub/DanceTile': dance_floor, 'Hub/CogTile': turning, 'Hub/HexGrate': grate, 'Hub/Pipework': gauges, 'Terrain/Sludge': bubbling,
          'Hub/VeinRock': seams(lambda im: (im[..., 0] > .72) & (im[..., 2] < .62)), 'Terrain/MineRock': seams(lambda im: im[..., 0] > .8, .4)}


# ------------------------------------------------------------------ putting it together
def names():
    out = []
    for d in ('Terrain', 'Street', 'Hub', 'Water'):
        out += [d + '/' + f[:-4] for f in sorted(os.listdir(os.path.join(OUT, d))) if f.endswith('.png') and not f[:-4].endswith(('_B', '_C', '_Anim')) and not f.startswith(('PlanStarfall', 'PlanArchrock', 'PlanBigdig'))]
    return out


def load(n):
    return np.asarray(Image.open(os.path.join(OUT, n + '.png')).convert('RGB')) / 255.0


def versions(want, look=None):
    global N, X, Y
    pool = [redrawn(k) for k in range(1, TRIES + 1)]; first_ = redrawn(0); done = {}; report = []; sheets = {}
    for n in want:
        a = load(n); e = deep(a.shape); inner = e >= LOCK; c = []
        for p in pool:
            if n not in p or p[n].shape != a.shape:
                raise SystemExit('nothing draws %s again' % n)
            im, cost, keep = cut(a, p[n], [(first_['%s@%d' % (n, q)], p['%s@%d' % (n, q)]) for q in range(FRAMES) if n + '@0' in p]); c.append((cost, float(np.abs(im.mean((0, 1)) - a.mean((0, 1))).sum()), im, keep, p))
        mid = np.median([q[0] for q in c]) + 1e-6; rank = sorted(c, key=lambda q: q[0] / mid + q[1] * 8); first = rank[0][2]; far = [float(np.abs(q[2] - first).mean()) for q in rank]; second = next(q for q, f in zip(rank, far) if f >= .7 * max(far)); out = []; two = (rank[0], second)
        for im, extra in zip((first, second[2]), EXTRAS.get(n, (None, None))):
            im = im.copy(); N = im.shape[0]
            if extra:
                Y, X = np.mgrid[0:N, 0:N].astype(float); extra(im)
            w = np.clip((e - LOCK + 1) / 6.0, 0, 1)[..., None]
            for _ in range(3):
                im = np.clip(im + (a.mean((0, 1)) - im.mean((0, 1))) * w / w.mean(), 0, 1)
            im[~inner] = a[~inner]; out.append((im * 255 + .5).astype(np.uint8))
        A = (a * 255 + .5).astype(np.uint8); report.append((n, [float(np.abs(o.astype(float) - A).mean()) for o in out] + [float(np.abs(out[0].astype(float) - out[1]).mean())], [float(np.abs(o.reshape(-1, 3).mean(0) - A.reshape(-1, 3).mean(0)).max()) for o in out]))
        assert all((o[~inner] == A[~inner]).all() for o in out), n; done[n] = (A, *out)
        for o, x in zip(out, 'BC'):
            Image.fromarray(o).save(os.path.join(OUT, '%s_%s.png' % (n, x)))
        if n in MOVING:
            N = a.shape[0]; Y, X = np.mgrid[0:N, 0:N].astype(float); rows = []
            for f in range(FRAMES):
                if n + '@0' in first_:
                    top = first_['%s@%d' % (n, f)]; row = [top] + [np.where(q[3][..., None], top, q[4]['%s@%d' % (n, f)]) for q in two]
                else:
                    row = [MOVING[n](q / 255.0, v, f) for v, q in enumerate(done[n])]; row = [np.where(inner[..., None], q, row[0] if n in ('Hub/VeinRock', 'Terrain/MineRock') else a) for q in row]
                rows.append(np.concatenate(row, 1)); assert all((q[~inner] == row[0][~inner]).all() for q in row), n
            sheets[n] = (np.clip(np.concatenate(rows[::-1], 0), 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(sheets[n]).save(os.path.join(OUT, n + '_Anim.png'))
    for n, d, m in report:
        print('%-24s differs from the first %4.1f %4.1f, from each other %4.1f; mean off by %.1f %.1f%s' % (n, *d, *m, '   <- hardly different' if min(d) < 2.5 else ''))
    if look:
        from PIL import ImageDraw
        cols = 8; g = 4 * 64; s = Image.new('RGB', (cols * (g + 8), -(-len(done) // cols) * (g + 22)), (30, 28, 34)); q = ImageDraw.Draw(s); r = np.random.default_rng(2)
        for i, (n, v) in enumerate(done.items()):
            x0, y0 = i % cols * (g + 8) + 4, i // cols * (g + 22) + 4; h, w = v[0].shape[:2]
            for y in range(0, g, h):
                for x in range(0, g, w):
                    s.paste(Image.fromarray(v[int(r.integers(3))]), (x0 + x, y0 + y))
            q.text((x0, y0 + g + 2), n, fill=(240, 235, 220))
        s.save(look)
        if sheets:
            s = Image.new('RGB', (len(sheets) * 200, 530), (30, 28, 34)); q = ImageDraw.Draw(s); [(s.paste(Image.fromarray(v), (i * 200 + 4, 4)), q.text((i * 200 + 4, 517), n, fill=(240, 235, 220))) for i, (n, v) in enumerate(sheets.items())]; s.save(look[:-4] + '_moving.png')


if __name__ == '__main__':
    a = sys.argv[1:]; look = None
    if '--look' in a:
        i = a.index('--look'); look = a[i + 1]; a = a[:i] + a[i + 2:]
    versions(a or names(), look)
