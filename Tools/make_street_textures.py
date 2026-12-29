"""PS1-style tiling textures for the streets, the castle grounds and their buildings (64x64, seamless, point-filtered).

Each texture is drawn the way PS1 artists painted theirs: a small palette (8 shades per texture), hard bevels lit from
the top left, dark grout and seams, and the 4x4 ordered dither between shades. They are near-grey with a little warm and
cool in them, so each zone's colours (road, grass, building, roof...) still tint them.

    python3 Tools/make_street_textures.py Assets/WizardsVRC/Textures [preview.png]      (needs numpy and Pillow)

Writes Terrain/*.png (ground, walls, kerbs) and Street/*.png (buildings, roofs, trees, hedges).
"""
import os
import sys

import numpy as np
from PIL import Image

OUT = sys.argv[1]
N = 64
BAYER = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=float)
YY, XX = np.mgrid[0:N, 0:N]


# ------------------------------------------------------------------ building blocks

def rng(seed):
    return np.random.default_rng(seed)


def value_noise(freq, seed, n=N):
    """Tileable smooth noise: a freq x freq random grid, wrapped, cosine-interpolated."""
    g = rng(seed).random((freq, freq))
    t = np.arange(n) * freq / n
    i0 = np.floor(t).astype(int)
    f = t - i0
    f = (1 - np.cos(f * np.pi)) / 2
    i1 = (i0 + 1) % freq
    i0 %= freq
    a = g[np.ix_(i0, i0)] * (1 - f)[None, :] + g[np.ix_(i0, i1)] * f[None, :]
    b = g[np.ix_(i1, i0)] * (1 - f)[None, :] + g[np.ix_(i1, i1)] * f[None, :]
    return a * (1 - f)[:, None] + b * f[:, None]


def fbm(seed, octaves=((4, 0.55), (8, 0.3), (16, 0.15))):
    return sum(w * value_noise(f, seed + i) for i, (f, w) in enumerate(octaves))


def voronoi(cells, jitter, seed):
    """F1, F2 distances (pixels, wrapped) and the nearest cell's id, for a jittered cells x cells grid."""
    r = rng(seed)
    step = N / cells
    pts = []
    for j in range(cells):
        for i in range(cells):
            pts.append(((i + 0.5 + r.uniform(-jitter, jitter)) * step, (j + 0.5 + r.uniform(-jitter, jitter)) * step))
    pts = np.array(pts)
    d = np.full((len(pts), N, N), 1e9)
    for k, (px, py) in enumerate(pts):
        dx = np.abs(XX - px)
        dy = np.abs(YY - py)
        dx = np.minimum(dx, N - dx)
        dy = np.minimum(dy, N - dy)
        d[k] = np.sqrt(dx * dx + dy * dy)
    order = np.argsort(d, axis=0)
    f1 = np.take_along_axis(d, order[0:1], 0)[0]
    f2 = np.take_along_axis(d, order[1:2], 0)[0]
    return f1, f2, order[0]


def bevel(height, strength=1.0):
    """Light from the top left: brighter where the height rises toward the light, darker where it falls away."""
    gx = np.roll(height, 1, axis=1) - np.roll(height, -1, axis=1)
    gy = np.roll(height, 1, axis=0) - np.roll(height, -1, axis=0)
    return np.clip(1.0 + strength * (-(gx + gy)) * 0.5, 0.0, 2.0) - 1.0


def blocks(rows, widths, seed, offset=0.5, mortar=1, jitter_w=0):
    """A coursed block layout: per-pixel block id, distance to the nearest joint (pixels) and per-block random 0..1."""
    r = rng(seed)
    ids = np.zeros((N, N), int)
    edge = np.zeros((N, N))
    rnd = r.random(4096)
    y0 = 0
    bid = 0
    heights = rows if isinstance(rows, list) else [N // rows] * rows
    for ri, h in enumerate(heights):
        # widths for this course, summing to N
        ws = []
        total = 0
        while total < N:
            w = widths if np.isscalar(widths) else int(r.choice(widths))
            if jitter_w:
                w += int(r.integers(-jitter_w, jitter_w + 1))
            w = max(4, min(w, N - total)) if N - total >= 8 else N - total
            ws.append(w)
            total += w
        shift = int((ri % 2) * offset * ws[0]) if np.isscalar(widths) else int(r.integers(0, N))
        x0 = 0
        for w in ws:
            for y in range(y0, y0 + h):
                for x in range(x0, x0 + w):
                    xx = (x + shift) % N
                    ids[y, xx] = bid
                    edge[y, xx] = min(y - y0, y0 + h - 1 - y, x - x0, x0 + w - 1 - x)
            x0 += w
            bid += 1
        y0 += h
    return ids, edge, rnd[ids]


def finish(v, ramp, levels=8, dither=0.85, alpha=None):
    """Value 0..1 -> dithered to a few shades -> coloured by a ramp of (position, (r, g, b)) keys."""
    v = np.clip(v, 0, 1)
    t = (BAYER[YY % 4, XX % 4] + 0.5) / 16.0 - 0.5
    q = np.clip(np.floor(v * (levels - 1) + 0.5 + t * dither), 0, levels - 1) / (levels - 1)
    keys = np.array([k for k, _ in ramp])
    cols = np.array([c for _, c in ramp])
    rgb = np.stack([np.interp(q, keys, cols[:, c]) for c in range(3)], -1)
    a = np.ones((N, N)) if alpha is None else alpha
    img = np.dstack([rgb, a])
    return Image.fromarray((np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')


# Ramps: dark (cool) to light (warm), so a zone's tint colours them.
STONE = [(0.0, (0.20, 0.20, 0.26)), (0.45, (0.58, 0.57, 0.58)), (0.8, (0.86, 0.84, 0.80)), (1.0, (1.00, 0.97, 0.90))]
EARTH = [(0.0, (0.22, 0.18, 0.18)), (0.5, (0.62, 0.56, 0.50)), (1.0, (0.98, 0.94, 0.84))]
WOOD = [(0.0, (0.18, 0.13, 0.12)), (0.5, (0.58, 0.48, 0.40)), (1.0, (0.96, 0.88, 0.74))]
LEAF = [(0.0, (0.10, 0.14, 0.14)), (0.5, (0.55, 0.62, 0.52)), (1.0, (0.98, 1.00, 0.86))]
PLASTER = [(0.0, (0.16, 0.12, 0.11)), (0.3, (0.40, 0.33, 0.29)), (0.6, (0.84, 0.82, 0.78)), (1.0, (1.00, 0.98, 0.92))]


# ------------------------------------------------------------------ ground

def cobble():
    f1, f2, ids = voronoi(6, 0.32, 3)
    edge = f2 - f1
    stone = np.clip(edge / 4.0, 0, 1)                      # 0 in the grout, 1 well inside a stone
    dome = np.sqrt(stone)
    per = rng(4).random(64)[ids]
    v = 0.5 + 0.22 * per + 0.12 * (fbm(5) - 0.5)
    v += 0.45 * bevel(dome * 6, 0.6)
    v = np.where(edge < 1.4, 0.1 + 0.08 * fbm(6), v)        # grout
    return finish(v, STONE)


def flagstone():
    """Big irregular paving slabs, flush (no bevel to speak of), with cracks and worn patches."""
    ids, edge, per = blocks([22, 14, 18, 10], [14, 22, 30, 18, 26], 21)
    v = 0.56 + 0.22 * per + 0.16 * (fbm(22) - 0.5)
    v += 0.12 * bevel(np.clip(edge / 2.0, 0, 1) * 3, 0.6)
    worn = value_noise(8, 24) > 0.7
    v = np.where(worn & (edge > 2), v + 0.08, v)
    cracks = (np.abs(value_noise(8, 23) - 0.5) < 0.014) & (edge > 2)
    v = np.where(cracks, v - 0.28, v)
    v = np.where(edge < 1, 0.14, v)
    return finish(v, STONE)


def grass():
    """A lawn in soft patches of near greens, with a tuft here and there and a daisy or two: nothing finer, or it flickers underfoot."""
    r = rng(31)
    v = 0.45 + 0.17 * np.clip((0.6 * value_noise(4, 32) + 0.4 * value_noise(7, 33) - 0.28) / 0.44, 0, 1)
    for _ in range(34):                                      # tufts: a fan of three blades, dark at the root
        x, y, tall, tone = r.integers(0, N), r.integers(0, N), r.integers(4, 8), r.uniform(-0.03, 0.05)
        for q in (-1, 0, 1):
            v[(y + 1) % N, (x + q) % N] = 0.34
        for lean, short, lit in ((-1, 2, 0.60), (0, 0, 0.68), (1, 1, 0.52)):
            for k in range(tall - short):
                v[(y - k) % N, (x + lean + lean * (k > 2)) % N] = lit + tone + 0.02 * k
    for _ in range(5):                                       # daisies
        x, y = r.integers(0, N, 2)
        for dx, dy, s in ((0, 0, 0.70), (1, 0, 0.98), (-1, 0, 0.98), (0, 1, 0.92), (0, -1, 0.98), (1, 1, 0.38), (0, 2, 0.34)):
            v[(y + dy) % N, (x + dx) % N] = s
    return finish(v, LEAF, levels=12, dither=0.9)


def forest_floor():
    """Bare earth in soft patches with a scatter of fallen leaves big enough to be leaves, and a few twigs."""
    r = rng(41)
    v = 0.33 + 0.15 * np.clip((0.6 * value_noise(4, 42) + 0.4 * value_noise(7, 43) - 0.28) / 0.44, 0, 1)
    for _ in range(26):
        x, y, a, s, tone = r.uniform(0, N), r.uniform(0, N), r.uniform(0, 2 * np.pi), r.uniform(4.2, 5.8), r.uniform(0.50, 0.74)
        dx, dy = (XX + 0.5 - x + N / 2) % N - N / 2, (YY + 0.5 - y + N / 2) % N - N / 2
        for ox, oy, shade in ((1.0, 1.0, None), (0, 0, tone)):          # (its shadow, then the leaf: a lit half, a shaded one, its tip pointed)
            u, w = ((dx - ox) * np.cos(a) + (dy - oy) * np.sin(a)) / s, ((dy - oy) * np.cos(a) - (dx - ox) * np.sin(a)) / s
            on = (np.abs(u) < 1) & (np.abs(w) < 0.46 * np.clip(1 - u, 0, 2) ** 0.9 * np.clip(1 + u, 0, 2) ** 0.45)
            v = np.where(on, v - 0.12 if shade is None else shade - 0.15 * (w > 0), v)
    for _ in range(4):                                       # twigs
        x, y, run = r.integers(0, N), r.integers(0, N), r.integers(8, 13)
        for k in range(run):
            v[(y + k // 3) % N, (x + k) % N] = 0.14
    return finish(v, EARTH, levels=12, dither=0.9)


def dirt():
    f1, f2, ids = voronoi(10, 0.45, 51)
    v = 0.5 + 0.3 * (fbm(52) - 0.5)
    pebble = (f1 < 1.6) & (rng(53).random(100)[ids] > 0.55)
    v = np.where(pebble, 0.85, v)
    v = np.where(np.roll(pebble, (1, 1), (0, 1)) & ~pebble, v - 0.25, v)
    ruts = np.abs(np.sin((XX + 3 * value_noise(4, 54)) / N * np.pi * 4)) < 0.12
    v = np.where(ruts, v - 0.12, v)
    return finish(v, EARTH)


# ------------------------------------------------------------------ walls

def stone_wall():
    ids, edge, per = blocks([14, 18, 14, 18], [20, 28, 24, 32], 61)
    h = np.clip(edge / 3.5, 0, 1)
    v = 0.5 + 0.22 * per + 0.16 * (fbm(62) - 0.5)
    v += 0.45 * bevel(np.sqrt(h) * 5, 0.6)
    chips = (value_noise(16, 63) > 0.82) & (edge > 2)
    v = np.where(chips, v - 0.18, v)
    v = np.where(edge < 1, 0.1, v)
    return finish(v, STONE)


def brick():
    ids, edge, per = blocks(8, 16, 71)
    v = 0.55 + 0.25 * per + 0.12 * (value_noise(16, 72) - 0.5)
    v = np.where(per < 0.12, v - 0.2, v)                    # the odd dark (overfired) brick
    v += 0.3 * bevel(np.clip(edge, 0, 1.5), 0.8)
    v = np.where(edge < 1, 0.18 + 0.1 * fbm(73), v)          # mortar
    return finish(v, EARTH)


def plaster():
    """Timber-framed plaster: posts at the tile's edges, a rail across the middle and a brace in one panel."""
    v = 0.78 + 0.14 * (fbm(81) - 0.5)
    stains = value_noise(4, 82)
    v -= np.clip(stains - 0.7, 0, 1) * 0.6
    grain = 0.12 + 0.1 * value_noise(32, 83)
    timber = np.zeros((N, N), bool)
    timber |= (XX < 5) | (YY < 4) | ((YY >= 34) & (YY < 38))
    brace = (np.abs((XX - 5) - (YY - 4) * 27 / 30.0) < 2.4) & (XX >= 5) & (YY >= 4) & (YY < 34) & (XX < 32)
    timber |= brace
    v = np.where(timber, grain + 0.1 * bevel(timber.astype(float), 1.0), v)
    # a shadow line under each beam and beside each post
    v = np.where(~timber & np.roll(timber, 1, 0), v - 0.2, v)
    v = np.where(~timber & np.roll(timber, 1, 1), v - 0.12, v)
    return finish(v, PLASTER)


def stucco():
    """Limewashed plaster laid on by hand (its timbers are modelled now): broad trowel sweeps, a damp patch, a few bare bricks."""
    v = 0.80 + 0.20 * (fbm(84) - 0.5) + 0.05 * np.sin((XX * 0.35 + YY + 5 * np.sin(XX / N * 2 * np.pi)) / N * 6 * np.pi)
    v -= np.clip(value_noise(4, 85) - 0.72, 0, 1) * 0.5
    for x, y, w in ((40, 14, 9), (45, 18, 9), (38, 22, 8), (10, 46, 8), (15, 50, 9)):      # where the plaster has come off
        on = (XX >= x) & (XX < x + w) & (YY >= y) & (YY < y + 3)
        v = np.where(on, 0.44 + 0.10 * ((x + y) % 3) / 2, v)
        v = np.where((XX >= x) & (XX < x + w) & (YY == y + 3), 0.30, v)
    return finish(v, PLASTER)


def boards():
    """Weathered vertical boards (sheds, warehouses)."""
    r = rng(91)
    col = XX // 8
    per = r.random(8)[col]
    grain = value_noise(32, 93)
    streak = np.sin((YY / N * 6 + per * 10) * np.pi + (XX % 8) * 0.9) * 0.08
    v = 0.5 + 0.22 * per + 0.18 * (grain - 0.5) + streak
    v = np.where(XX % 8 == 0, 0.08, v)                       # gaps
    v = np.where(XX % 8 == 1, v + 0.12, v)                   # lit edge
    for c in range(8):                                       # nails top and bottom of each board
        for y in (5, 37):
            v[y, c * 8 + 4] = 0.15
    return finish(v, WOOD)


def planks():
    """Floor planks running across, 8 px wide, one butt joint per plank, with long grain."""
    r = rng(101)
    row = YY // 8
    per = r.random(8)[row]
    joint = (r.integers(0, N, 8))[row]
    grain = value_noise(64, 102)[:, :1].repeat(N, 1) * 0.6 + value_noise(16, 103) * 0.4
    v = 0.5 + 0.22 * per + 0.3 * (grain - 0.5) + 0.06 * np.sin(XX / 5.0 + per * 30 + YY * 1.7)
    knots = (value_noise(16, 104) > 0.86)
    v = np.where(knots, v - 0.18, v)
    v = np.where(YY % 8 == 0, 0.07, v)                       # gaps between planks
    v = np.where(YY % 8 == 1, v + 0.1, v)                    # lit edge
    v = np.where(XX == joint, 0.1, v)                        # butt joints
    return finish(v, WOOD)


# ------------------------------------------------------------------ roofs and plants

def roof_tiles():
    """Rows of round-ended tiles, each row overlapping the one below."""
    v = np.zeros((N, N))
    rowh = 8
    for y in range(N):
        row = y // rowh
        ly = y % rowh
        shift = 4 if row % 2 else 0
        for x in range(N):
            lx = (x + shift) % 8
            dx = (lx - 3.5) / 4.0
            curve = rowh - 1 - 2.2 * dx * dx                 # round bottom edge
            inside = ly < curve
            if inside:
                v[y, x] = 0.42 + 0.4 * (ly / rowh) - 0.25 * abs(dx)
            else:
                v[y, x] = 0.14                               # gap shows the dark row behind
    v += 0.1 * (value_noise(8, 111) - 0.5) + 0.1 * (rng(112).random((N // 8 + 1, N // 8 + 1))[YY // 8, XX // 8] - 0.5)
    return finish(v, EARTH)


def leafage(seed, rows, size, lean=0.55):
    """Foliage in big plain leaves lying over one another, each with a lit half and a shaded half either side of its rib, and dark where there's none. (Few and broad: a speckle of little ones only flickers at this size.)"""
    r = rng(seed); step = N / rows; best = np.full((N, N), -1e9); v = 0.20 + 0.10 * value_noise(4, seed + 1)
    for j in range(rows):
        for i in range(rows):
            cx, cy = (i + 0.5 * (j % 2) + r.uniform(-0.22, 0.22)) * step, (j + 0.5 + r.uniform(-0.18, 0.18)) * step
            q, tone, a = size * step * r.uniform(0.88, 1.12), r.uniform(-0.10, 0.10), r.uniform(-lean, lean)
            for k in (-1, 0, 1):                              # (its row in the picture above and in the one below)
                dx, dy = (XX + 0.5 - cx + N / 2) % N - N / 2, YY + 0.5 - cy - k * N
                u, w = (dy * np.cos(a) + dx * np.sin(a)) / q, (dx * np.cos(a) - dy * np.sin(a)) / q
                wide = 0.62 * np.clip(1 - u, 0, None) ** 0.75 * np.clip(1 + u, 0, None) ** 0.5
                on = (np.abs(u) < 1) & (np.abs(w) < wide) & (-cy - k * N > best)                 # (the upper hang over the lower)
                shade = np.where(w < 0, 0.62, 0.42) + tone + 0.16 * u - np.where(np.abs(w) > wide - 1.3 / q, 0.17, 0)
                v = np.where(on, shade, v)
                best = np.where(on, -cy - k * N, best)
    return v


def leaves():
    return finish(leafage(121, 5, 0.80, 0.8), LEAF, dither=0.5)


def hedge():
    return finish(leafage(131, 7, 0.80, 0.8), LEAF, dither=0.5)


def bark():
    ridge = value_noise(16, 141)
    col = np.repeat(value_noise(16, 143)[:1], N, 0)          # ridges run up the trunk
    wob = value_noise(4, 144)
    x_shift = (XX + (wob * 6).astype(int)) % N
    ridges = col[YY, x_shift]
    v = 0.3 + 0.45 * ridges + 0.12 * (ridge - 0.5)
    cracks = ridges < 0.28
    v = np.where(cracks, 0.08, v)
    return finish(v, WOOD)


# ------------------------------------------------------------------ mountains

ROCK = [(0.0, (0.16, 0.15, 0.19)), (0.35, (0.42, 0.39, 0.40)), (0.7, (0.66, 0.61, 0.58)), (1.0, (0.90, 0.86, 0.80))]
SNOW = [(0.0, (0.52, 0.60, 0.78)), (0.45, (0.80, 0.86, 0.96)), (1.0, (1.00, 1.00, 1.00))]


def mountain_rock():
    """Craggy mountain rock: tilted strata ledges, broad faceted faces and broken dark fissures, lit from the top left."""
    f1, f2, ids = voronoi(3, 0.45, 151)
    facet = rng(152).random(64)[ids % 64]
    crack = f2 - f1
    warp = fbm(153)
    # Ledges: tilted bands, each lit on top and shadowed underneath.
    band = ((YY + XX * 0.25 + warp * 14) % 16) / 16.0   # XX * 0.25: 16 px per tile width, so it tiles
    ledge = np.where(band < 0.12, -0.28, np.where(band < 0.22, 0.18, 0.0))
    height = facet * 2 + band * 1.5 + warp * 3
    v = 0.48 + 0.18 * (facet - 0.5) + ledge + 0.2 * (fbm(154) - 0.5)
    v += 0.35 * bevel(height, 0.9)
    broken = value_noise(8, 156) > 0.38
    v = np.where((crack < 1.1) & broken, 0.08, v)
    pits = value_noise(16, 155) > 0.84
    v = np.where(pits, v - 0.1, v)
    return finish(v, ROCK)


def mountain_snow():
    """Wind-packed snow: soft drifts with blue shadows and the odd glint."""
    drift = fbm(161, ((4, 0.6), (8, 0.3), (16, 0.1)))
    v = 0.55 + 0.4 * (drift - 0.5) + 0.25 * bevel(drift * 6, 0.8)
    glint = rng(162).random((N, N)) > 0.985
    v = np.where(glint, 1.0, v)
    return finish(v, SNOW)


def velvet():
    """Stage curtain velvet: deep vertical folds (four across the tile), a soft sheen on each crest and a nap."""
    fold = np.sin(XX / N * 4 * 2 * np.pi + 0.6 * np.sin(YY / N * 2 * np.pi))
    v = 0.42 + 0.28 * fold + 0.18 * np.clip(fold - 0.6, 0, 1) * 2.5    # crests catch the light
    v -= 0.22 * np.clip(-fold - 0.55, 0, 1) * 2.2                       # the deep troughs go nearly black
    v += 0.06 * (value_noise(32, 141) - 0.5) + 0.05 * (value_noise(8, 142) - 0.5)
    return finish(v, [(0.0, (0.10, 0.06, 0.08)), (0.5, (0.62, 0.55, 0.58)), (1.0, (1.00, 0.95, 0.96))])

def metal():
    """Riveted iron plates: four plates with bevelled seams, a rivet in each corner, faint rust blotches."""
    v = 0.55 + 0.1 * (fbm(151) - 0.5)
    seam = ((XX % 32) < 2) | ((YY % 32) < 2)
    plate = (XX // 32) + 2 * (YY // 32)
    v += (rng(152).random(4)[plate] - 0.5) * 0.12
    v = np.where(seam, 0.18, v)
    v = np.where(((XX % 32) == 2) | ((YY % 32) == 2), v + 0.15, v)        # lit edge after each seam
    for cx in (6, 26, 38, 58):
        for cy in (6, 26, 38, 58):
            d = np.hypot(XX - cx, YY - cy)
            v = np.where(d < 2.2, 0.85 - 0.25 * ((XX - cx) + (YY - cy) > 0), v)
    rust = np.clip(value_noise(8, 153) - 0.62, 0, 1) * 1.4
    v -= rust * 0.35
    return finish(v, [(0.0, (0.10, 0.10, 0.13)), (0.5, (0.50, 0.50, 0.55)), (1.0, (0.92, 0.92, 0.95))])


def sand():
    """Wind ripples in sand: wavy dark lines across, grains."""
    ripple = np.sin((YY / N * 8 + 0.35 * np.sin(XX / N * 2 * np.pi * 2 + 1.3)) * 2 * np.pi)
    v = 0.62 + 0.12 * ripple + 0.1 * (value_noise(32, 161) - 0.5) + 0.08 * (fbm(162) - 0.5)
    grains = rng(163).random((N, N)) > 0.93
    v = np.where(grains, v + 0.12, v)
    return finish(v, EARTH)


def cloth():
    """Woven cloth: an over-under weave of threads, a darker border stripe near one edge, a little wear."""
    warp = (XX % 4) < 2
    weft = (YY % 4) < 2
    over = warp ^ weft
    v = 0.6 + np.where(over, 0.1, -0.08)
    v += 0.06 * (value_noise(16, 171) - 0.5)
    stripe = ((YY >= 52) & (YY < 58))
    v = np.where(stripe, v - 0.22, v)
    v = np.where((YY == 50) | (YY == 59), v + 0.15, v)
    return finish(v, [(0.0, (0.16, 0.13, 0.14)), (0.5, (0.62, 0.58, 0.56)), (1.0, (0.99, 0.96, 0.92))])


def chalkboard():
    """A slate board with smudged chalk: faint swirls, a few lines of scribbled 'writing' and a sum."""
    v = 0.25 + 0.06 * (fbm(181) - 0.5)
    smudge = np.clip(value_noise(4, 182) - 0.55, 0, 1)
    v += smudge * 0.25
    r = rng(183)
    for row in range(5):
        y = 8 + row * 11
        x = 4
        while x < 58:
            w = int(r.integers(3, 9))
            for xx in range(x, min(x + w, 60)):
                yy = y + int(1.5 * np.sin(xx * 0.9 + row))
                if 0 <= yy < N:
                    v[yy, xx] = 0.82
            x += w + int(r.integers(2, 4))
    return finish(v, [(0.0, (0.06, 0.09, 0.08)), (0.5, (0.30, 0.38, 0.34)), (1.0, (0.95, 0.97, 0.95))])


# ------------------------------------------------------------------ Dustwind (desert, boomtown, mine)

def desert_sand():
    """Packed desert ground: faint wind ripples, pebbles, cracked patches and the odd tuft."""
    ripple = np.sin((YY / N * 5 + XX / N + 0.3 * np.sin(XX / N * 2 * np.pi * 3)) * 2 * np.pi)
    v = 0.6 + 0.06 * ripple + 0.14 * (fbm(201) - 0.5)
    f1, f2, ids = voronoi(5, 0.4, 202)
    cracked = value_noise(4, 203) > 0.6
    v = np.where(cracked & (f2 - f1 < 1.2), v - 0.22, v)
    peb = rng(204).random((N, N)) > 0.975
    v = np.where(peb, v + 0.2, v)
    v = np.where(np.roll(peb, (1, 1), (0, 1)) & ~peb, v - 0.12, v)
    return finish(v, EARTH)


def red_rock():
    """Banded sandstone: soft horizontal strata of different shades, rounded by wind, with a few fissures."""
    warp = fbm(211)
    band = (YY + warp * 10) / N * 6
    strata = np.sin(band * 2 * np.pi) * 0.5 + 0.5
    v = 0.42 + 0.3 * strata + 0.12 * (value_noise(16, 212) - 0.5)
    v += 0.22 * bevel(strata * 4 + warp * 2, 0.7)
    fiss = (np.abs(value_noise(4, 213) - 0.5) < 0.02)
    v = np.where(fiss, 0.12, v)
    pits = value_noise(32, 214) > 0.86
    v = np.where(pits, v - 0.14, v)
    return finish(v, [(0.0, (0.20, 0.14, 0.14)), (0.45, (0.62, 0.52, 0.46)), (0.8, (0.88, 0.80, 0.70)), (1.0, (1.0, 0.95, 0.86))])


def mine_rock():
    """Rough tunnel rock: broken faces in the dark, with glinting ore veins."""
    f1, f2, ids = voronoi(5, 0.45, 221)
    facet = rng(222).random(64)[ids % 64]
    v = 0.36 + 0.2 * (facet - 0.5) + 0.12 * (fbm(223) - 0.5)
    v += 0.3 * bevel(facet * 3 + fbm(224) * 2, 0.9)
    v = np.where(f2 - f1 < 1.1, 0.08, v)
    vein = (np.abs(value_noise(4, 225) - 0.5) < 0.016) & (value_noise(8, 226) > 0.45)
    v = np.where(vein, 0.95, v)
    return finish(v, [(0.0, (0.10, 0.09, 0.10)), (0.5, (0.45, 0.42, 0.40)), (0.9, (0.80, 0.74, 0.62)), (1.0, (1.0, 0.92, 0.6))])


def rail_ties():
    """Railroad bed: wooden ties across over gravel ballast (rails are built as geometry)."""
    f1, f2, ids = voronoi(16, 0.45, 231)
    gravel = 0.62 + 0.28 * rng(232).random(256)[ids] - 0.35 * (f2 - f1 < 1.0)
    tie = (YY % 16) < 7
    grain = value_noise(32, 233)
    v = np.where(tie, 0.22 + 0.14 * (grain - 0.5) + 0.04 * np.sin(XX * 0.7), gravel)
    v = np.where(tie & ((YY % 16) == 0), v + 0.12, v)
    v = np.where(~tie & ((YY % 16) == 7), v - 0.2, v)
    return finish(v, WOOD)


def adobe():
    """Mud-brick adobe: smooth plaster over faint brick courses, worn patches showing the bricks, a straw fleck."""
    ids, edge, per = blocks(8, 16, 241)
    v = 0.66 + 0.12 * (fbm(242) - 0.5)
    worn = fbm(243) > 0.6
    v = np.where(worn & (edge < 1), v - 0.25, v)
    v = np.where(worn, v - 0.06 + 0.08 * (per - 0.5), v)
    straw = rng(244).random((N, N)) > 0.985
    v = np.where(straw, v + 0.15, v)
    return finish(v, PLASTER)


def clapboard():
    """Weathered clapboard siding: overlapping horizontal boards, sun-bleached, nail heads, peeling paint."""
    row = YY // 8
    per = rng(251).random(8)[row]
    ly = YY % 8
    v = 0.4 + 0.3 * (ly / 8.0) + 0.16 * per + 0.12 * (value_noise(32, 252) - 0.5)
    v = np.where(ly == 7, 0.1, v)                            # shadow under each board's lap
    peel = value_noise(8, 253) > 0.7
    v = np.where(peel, v - 0.15, v)
    for r_ in range(8):
        for x in (6, 38):
            v[r_ * 8 + 4, (x + r_ * 5) % N] = 0.12
    return finish(v, WOOD)


def shingles():
    """Wooden roof shingles: staggered rows of split shakes, each a slightly different shade, gaps between."""
    row = YY // 8
    shift = (row % 2) * 5
    col = (XX + shift) // 10
    per = rng(261).random((9, 8))[np.clip(col, 0, 7), row % 8]
    ly = YY % 8
    v = 0.36 + 0.35 * (ly / 8.0) + 0.2 * (per - 0.5) + 0.08 * (value_noise(32, 262) - 0.5)
    v = np.where(((XX + shift) % 10) == 0, 0.1, v)
    v = np.where(ly == 7, v - 0.18, v)
    return finish(v, WOOD)


def cactus():
    """Cactus skin: ribs running up with dark grooves, little spine tufts along each rib."""
    rib = np.sin(XX / N * 8 * 2 * np.pi)
    v = 0.48 + 0.25 * rib + 0.08 * (value_noise(16, 271) - 0.5)
    v = np.where(rib < -0.85, 0.12, v)
    for c in range(8):
        x = c * 8 + 2
        for y in range(2 + (c % 2) * 4, N, 8):
            v[y % N, x % N] = 1.0
            v[(y + 1) % N, (x + 1) % N] = 0.85
    return finish(v, LEAF)


def timber():
    """Rough-hewn timber beams (mine props, boardwalk posts): long grain, adze marks, a dark knot."""
    grain = value_noise(64, 281)[:1, :].repeat(N, 0) * 0.6 + value_noise(16, 282) * 0.4
    v = 0.45 + 0.35 * (grain - 0.5) + 0.06 * np.sin(YY / 3.0 + grain * 8)
    adze = ((YY % 12) < 2) & (value_noise(8, 283) > 0.4)
    v = np.where(adze, v - 0.12, v)
    knot = np.hypot(XX - 40, YY - 20) < 3
    v = np.where(knot, 0.12, v)
    return finish(v, WOOD)


# ------------------------------------------------------------------ Bigdig (World 3): the kobold undercity

def corrugated():
    """Rusty corrugated iron sheets: vertical ribs, a lapped seam across with a row of rivets, rust streaks running down."""
    rib = np.sin(XX / N * 2 * np.pi * 8)
    v = 0.52 + 0.2 * rib + 0.06 * (fbm(601) - 0.5)
    lap = (YY % 32) < 2
    v = np.where(lap, 0.16, v)
    v = np.where((YY % 32) == 2, v + 0.14, v)
    for cy in (4, 36):
        for cx in range(4, N, 8):
            d = np.hypot(XX - cx, YY - cy)
            v = np.where(d < 1.6, 0.9, v)
    streak = np.clip(value_noise(16, 602)[:1, :].repeat(N, 0) * 1.6 - 0.9, 0, 1)
    streak *= np.clip(1.0 - (YY % 32) / 32.0, 0, 1)
    v -= streak * 0.45 + np.clip(value_noise(8, 603) - 0.6, 0, 1) * 0.5
    return finish(v, [(0.0, (0.14, 0.08, 0.06)), (0.45, (0.55, 0.40, 0.32)), (0.8, (0.80, 0.74, 0.68)), (1.0, (0.98, 0.94, 0.88))])


def deck_plate():
    """Iron deck plates: big riveted squares with a raised diamond tread, worn bright where feet go."""
    v = 0.45 + 0.08 * (fbm(611) - 0.5)
    d1 = ((XX + YY) % 8 == 0) & ((XX // 4 + YY // 4) % 2 == 0)
    d2 = ((XX - YY) % 8 == 0) & ((XX // 4 + YY // 4) % 2 == 1)
    v = np.where(d1 | d2, v + 0.22, v)
    seam = ((XX % 32) < 1) | ((YY % 32) < 1)
    v = np.where(seam, 0.12, v)
    for cx in (3, 29, 35, 61):
        for cy in (3, 29, 35, 61):
            d = np.hypot(XX - cx, YY - cy)
            v = np.where(d < 1.7, 0.85, v)
    v += np.clip(value_noise(4, 612) - 0.55, 0, 1) * 0.35
    v -= np.clip(value_noise(8, 613) - 0.65, 0, 1) * 0.5
    return finish(v, [(0.0, (0.10, 0.09, 0.11)), (0.5, (0.50, 0.47, 0.48)), (1.0, (0.92, 0.88, 0.82))])


def sludge():
    """Oily cavern ground: dark grit, slick puddles with a bright rim, scattered bolts and scrap."""
    v = 0.4 + 0.14 * (fbm(621) - 0.5) + 0.08 * (value_noise(32, 622) - 0.5)
    pool = value_noise(4, 623)
    v = np.where(pool > 0.7, 0.12 + 0.1 * value_noise(16, 624), v)
    v = np.where((pool > 0.67) & (pool <= 0.7), 0.74, v)
    bits = rng(625).random((N, N)) > 0.975
    v = np.where(bits, 0.9, v)
    return finish(v, [(0.0, (0.06, 0.07, 0.07)), (0.5, (0.42, 0.40, 0.36)), (1.0, (0.90, 0.86, 0.76))])

TERRAIN = {
    'Cobble': cobble, 'Flagstone': flagstone, 'Grass': grass, 'ForestFloor': forest_floor, 'Dirt': dirt,
    'StoneWall': stone_wall, 'Brick': brick, 'WoodPlanks': planks, 'MountainRock': mountain_rock, 'MountainSnow': mountain_snow,
    'DesertSand': desert_sand, 'RedRock': red_rock, 'MineRock': mine_rock, 'RailTies': rail_ties,
    'DeckPlate': deck_plate, 'Sludge': sludge,
}
STREET = {
    'Plaster': plaster, 'Boards': boards, 'RoofTiles': roof_tiles, 'Leaves': leaves, 'Hedge': hedge, 'Bark': bark, 'Velvet': velvet,
    'Metal': metal, 'Sand': sand, 'Cloth': cloth, 'Chalkboard': chalkboard,
    'Adobe': adobe, 'Clapboard': clapboard, 'Shingles': shingles, 'Cactus': cactus,
    'Corrugated': corrugated,
}

made = []
for folder, table in (('Terrain', TERRAIN), ('Street', STREET)):
    os.makedirs(os.path.join(OUT, folder), exist_ok=True)
    for name, fn in table.items():
        img = fn()
        img.save(os.path.join(OUT, folder, name + '.png'))
        made.append((name, img))
if len(sys.argv) > 2:
    cell = 2 * N + 8
    cols = 7
    rows = (len(made) + cols - 1) // cols
    sheet = Image.new('RGBA', (cols * cell, rows * cell), (40, 40, 48, 255))
    for i, (name, img) in enumerate(made):
        t = Image.new('RGBA', (2 * N, 2 * N))
        for yy in (0, N):
            for xx in (0, N):
                t.paste(img, (xx, yy))
        sheet.paste(t, ((i % cols) * cell + 4, (i // cols) * cell + 4))
    sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(sys.argv[2])
print('made', len(made), 'textures')
