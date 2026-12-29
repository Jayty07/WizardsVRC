#!/usr/bin/env python3
"""The three hubs' own floors, walls and roofs: 64 x 64, few colours, every one tiling (Textures/Hub). The game tints them.

    python3 Tools/make_hub_textures.py [--look out.png]

Starfall: star mosaic, herringbone, parquet, chequer, starry and damask paper, fish-scale roof, water's ripple, ivy.
(Castle stone, marble, ring paving, timber and stucco: make_masonry.py.)
Archrock: sun paving, painted tile, canyon strata, hull planks, woven stripes, decking, reed thatch, painted siding and planks, adobe mud, road dust, pressed tin, striped paper, pale floorboards.
Bigdig: hex grating, riveted plate, hazard stripe, sooty brick, patched tin, neon and peacock carpet, pipework, copper shingle.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'Assets', 'WizardsVRC', 'Textures', 'Hub')
N = 64
Y, X = np.mgrid[0:N, 0:N].astype(float)
R = np.random.default_rng(7)
PHASE = 0.0                 # where a moving picture is in its loop, 0 to 1 (make_tile_variants.py draws eight of each)


def c(*v): return np.array(v, float)


def lerp_(a, b, t): return a + (b - a) * t


def noise(cells=8, seed=0):
    r = np.random.default_rng(seed); g = r.random((cells, cells)); u, v = X / N * cells, Y / N * cells; i, j = u.astype(int), v.astype(int); f, h = u - i, v - j; f, h = f * f * (3 - 2 * f), h * h * (3 - 2 * h); a = lambda p, q: g[q % cells, p % cells]
    return (a(i, j) * (1 - f) + a(i + 1, j) * f) * (1 - h) + (a(i, j + 1) * (1 - f) + a(i + 1, j + 1) * f) * h


def blank(col): return np.tile(c(*col), (N, N, 1))


def mix(im, col, k): k = np.clip(k, 0, 1)[..., None]; im[:] = im * (1 - k) + c(*col) * k


def shade(im, k): im *= k[..., None]


def blocks(im, ids, edge, spread=.12, dark=.62, light=1.12, seed=1):
    """Gives every block its own tone, a lit top-left lip and a dark joint. ids: whole numbers; edge: (joint, lip) masks."""
    r = np.random.default_rng(seed); t = 1 + (r.random(int(ids.max()) + 1) - .5) * 2 * spread; shade(im, t[ids.astype(int)]); shade(im, np.where(edge[1], light, 1)); shade(im, np.where(edge[0], dark, 1))


def grain(im, k=.08, seed=3): shade(im, 1 + (np.random.default_rng(seed).random((N, N)) - .5) * 2 * k)


def bricks(w, h, off=.5, gap=1):
    row = (Y // h).astype(int); x = (X + (row % 2) * w * off) % N; col = (x // w).astype(int); u, v = x % w, Y % h
    return row * 97 % 31 + col * 13 + row * 5, ((u < gap) | (v < gap), ((u < gap + 1) | (v < gap + 1)) & ~((u < gap) | (v < gap)))


def star(cx, cy, r, points=8, inner=.45, turn=0.0):
    dx, dy = (X + .5 - cx + N / 2) % N - N / 2, (Y + .5 - cy + N / 2) % N - N / 2; a = np.arctan2(dx, -dy) + turn; k = np.abs((a / math.tau * points) % 1 - .5) * 2; rr = np.hypot(dx, dy); return rr < r * (inner + (1 - inner) * k ** 1.0), rr, a


# ---------------------------------------------------------------- Starfall
def StarMosaic():
    im = blank((.88, .80, .66)); ids, e = bricks(8, 8, 0); blocks(im, ids, e, .07, .74, 1.06); m, rr, a = star(32, 32, 27, 8, .42)
    mix(im, (.24, .32, .62), (rr < 30) & (rr > 27.5)); mix(im, (.34, .46, .78), m); m2, _, _ = star(32, 32, 16, 8, .45, math.pi / 8); mix(im, (.98, .80, .36), m2); mix(im, (.96, .92, .82), rr < 4)
    for x, y in ((0, 0),):
        m, _, _ = star(x, y, 13, 4, .3); mix(im, (.78, .42, .38), m); m, _, _ = star(x, y, 6, 4, .3, math.pi / 4); mix(im, (.98, .86, .52), m)
    shade(im, .82 + .3 * noise(8, 2)); shade(im, np.where((X % 8 < 1) | (Y % 8 < 1), .86, 1)); grain(im, .04); return im


def Herringbone():
    im = blank((.80, .52, .38)); ids = np.zeros((N, N)); jo = np.zeros((N, N), bool); lip = jo.copy()
    for y in range(N):
        for x in range(N):
            u, v = x, y; k = (u // 8 + v // 8) % 4
            # an L of two bricks, 8 x 16 each, stepping down the diagonal
            if k in (0, 1):
                bx, by = (u // 8 - k), v // 8; lx, ly = u - bx * 8, v % 8; w, h = 16, 8
            else:
                bx, by = u // 8, (v // 8 - (k - 2)); lx, ly = u % 8, v - by * 8; w, h = 8, 16
            ids[y, x] = (bx * 7 + by * 13) % 97 + 100 * (k > 1); jo[y, x] = lx < 1 or ly < 1; lip[y, x] = not jo[y, x] and (lx < 2 or ly < 2)
    ids -= ids.min(); blocks(im, ids, (jo, lip), .14, .60, 1.12); shade(im, .86 + .26 * noise(8, 6)); grain(im); return im


def Parquet():
    im = blank((.70, .46, .28)); q = ((X // 16) + (Y // 16)) % 2 == 0; u = np.where(q, X, Y); v = np.where(q, Y, X); ids = (X // 16) * 4 + (Y // 16) * 17 + (v % 16 // 4) * 3; j = (v % 4 < 1) | (X % 16 < 1) | (Y % 16 < 1); blocks(im, ids, (j, np.zeros_like(j)), .13, .70)
    shade(im, 1 + .10 * np.sin(u * 1.1 + noise(8, 8) * 9 + ids)); mix(im, (.96, .74, .40), ((X % 32 - 16) ** 2 + (Y % 32 - 16) ** 2 < 5)); grain(im, .04); return im


def Chequer():
    im = blank((.92, .88, .82)); q = ((X // 32) + (Y // 32)) % 2 == 0; mix(im, (.38, .26, .44), q); vein = np.abs(np.sin((X * .16 + Y * .11) + noise(6, 9) * 8)); mix(im, (.72, .66, .70), (vein < .10) * .7); shade(im, np.where((X % 32 < 1) | (Y % 32 < 1), .66, np.where((X % 32 < 2) | (Y % 32 < 2), 1.10, 1)))
    m = (np.abs(X % 32 - 0) + np.abs(Y % 32 - 0) < 4) | (np.abs(X % 32 - 32) + np.abs(Y % 32 - 32) < 4) | (np.abs(X % 32 - 32) + np.abs(Y % 32) < 4) | (np.abs(X % 32) + np.abs(Y % 32 - 32) < 4); mix(im, (.96, .76, .36), m); grain(im, .03); return im


def StarPaper():
    im = blank((.22, .26, .50)); shade(im, .90 + .2 * noise(4, 10)); shade(im, np.where(X % 16 < 1, 1.12, 1))
    for x, y, r, p in ((16, 16, 7, 5), (48, 48, 7, 5), (48, 14, 3.4, 4), (14, 48, 3.4, 4), (32, 32, 2.6, 4), (0, 0, 2.6, 4)):
        m, rr, _ = star(x, y, r, p, .42); mix(im, (.98, .82, .42), m); mix(im, (1, .96, .78), rr < r * .22)
    m, rr, _ = star(32, 4, 6, 1); mo = (rr < 6) & (np.hypot((X + .5 - 34.5), (Y + .5 - 3 + 32) % 64 - 32) > 5); mix(im, (.90, .88, .98), mo); grain(im, .03); return im


def damask(paper, line, bloom, seed=11):
    """A paper of long ovals, a flower in each: quiet enough to live with."""
    im = blank(paper); f = 16 + 13 * np.cos(Y * math.tau / 64); x = np.abs((X + .5 + 32) % 64 - 32); shade(im, np.where(np.abs(x - f) < 3.4, .95, 1)); mix(im, line, (np.abs(x - f) < 1.0) * .9); mix(im, line, (np.abs(x - f) < 3.2) & (np.abs(np.sin(Y * math.tau / 12.8)) < .22))
    for cx, cy in ((0, 0), (32, 32)):
        dx, dy = (X + .5 - cx + 32) % 64 - 32, (Y + .5 - cy + 32) % 64 - 32; r = np.hypot(dx, dy * .82); a = np.arctan2(dx, -dy); m = (r < 9.5 * np.abs(np.cos(a * 2.5)) ** .7) & (dy < 3.5) & (r > 1.6); mix(im, bloom, m * .85); mix(im, line, (r < 1.6)); stem = (np.abs(dx) < .8) & (dy > 3) & (dy < 17); mix(im, line, stem * .9)
        for q in (-1, 1):
            u, v = dx * q - 4.4, dy - 9.5; mix(im, bloom, ((u * .8 + v * .6) ** 2 / 20 + (v * .8 - u * .6) ** 2 / 4.2 < 1) * .7)
    shade(im, .95 + .10 * noise(8, seed)); shade(im, np.where(X % 2 < 1, .985, 1)); grain(im, .02); return im


def Damask():
    return damask((.52, .24, .37), (.70, .42, .44), (.64, .34, .42))


def PaleDamask():
    """Damask in greys, for tinting: walls and carpets of any colour."""
    return damask((.80, .78, .77), (1.0, .97, .90), (.93, .90, .85))


def under_ivy():
    im = blank((.95, .89, .88)); row = (Y // 16).astype(int); r = np.random.default_rng(3); ids = np.zeros((N, N)); j = np.zeros((N, N), bool); l = j.copy()
    for k in range(4):
        cuts = np.cumsum([0] + [int(q) for q in (r.permutation([14, 18, 16, 16]))]); o = r.integers(0, 64); x = (X + o) % N
        for i in range(4):
            on = (row == k) & (x >= cuts[i]) & (x < cuts[i + 1]); u, v = x - cuts[i], Y % 16; w = cuts[i + 1] - cuts[i]; cn = ((np.minimum(u, w - 1 - u) + np.minimum(v, 15 - v)) < 2); ids[on] = k * 4 + i; jj = (u < 1) | (v < 1) | cn; j |= on & jj; l |= on & ~jj & ((u < 3) | (v < 3))
    blocks(im, ids, (j, l), .07, .66, 1.08, 5); mix(im, (.62, .52, .72), j * .55); shade(im, np.where((Y % 16 > 13), .92, 1)); shade(im, .92 + .15 * noise(16, 12)); mix(im, (.62, .72, .50), (noise(8, 13) > .80) * .45); grain(im, .03); return im


def FishScale():
    im = blank((.80, .80, .80)); r = 8; k = np.zeros((N, N)); ids = np.zeros((N, N))
    for row in range(-1, 9):
        cy = row * 8.0
        for col in range(-1, 6):
            cx = col * 16.0 + (row % 2) * 8.0; dx, dy = X + .5 - cx, Y + .5 - cy; on = (np.hypot(dx, np.maximum(dy, 0) * 1.0) < 8.4) & (dy > -8) & (dy < 8.6) & (np.abs(dx) < 8.2); e = np.hypot(dx, np.maximum(dy, 0)); k = np.where(on, .74 + .34 * np.clip((8 - e) / 8, 0, 1) - .10 * np.clip(-dy / 8, 0, 1), k); k = np.where(on & (e > 7), .56, k); ids = np.where(on, (row % 8) * 5 + col % 4, ids)
    shade(im, k); shade(im, (1 + (np.random.default_rng(9).random(64) - .5) * .22)[ids.astype(int) % 64]); shade(im, .90 + .18 * noise(8, 15)); grain(im, .04); return im


def Ripple():
    """The light on water (and what runs through ice)."""
    im = blank((.94, .90, .90)); t = noise(4, 16) * 6 + noise(8, 17) * 3; v = np.abs(np.sin(X * math.tau / 64 + Y * math.tau / 64 * 2 + t)); mix(im, (.70, .62, .74), (v < .16) * .75); mix(im, (.96, .80, .52), (np.abs(np.sin(X * math.tau / 32 - Y * math.tau / 64 + t * .8)) < .05) * .6); shade(im, .92 + .14 * noise(8, 18)); grain(im, .02); return im


def Ivy():
    im = under_ivy() * .82; r = np.random.default_rng(21)
    for k in range(95):
        x, y = r.integers(0, 64, 2); s_ = r.uniform(2.4, 4.4); g = r.uniform(.7, 1.25); dx, dy = (X + .5 - x + 32) % 64 - 32, (Y + .5 - y + 32) % 64 - 32; m = np.abs(dx) * .9 + np.abs(dy) + (dy < 0) * np.abs(dx) * .5 < s_; mix(im, (.24 * g, .52 * g, .24 * g), m); mix(im, (.40 * g, .72 * g, .32 * g), m & (dy < -.5) & (dx < .5)); mix(im, (.13, .28, .16), (np.abs(dx) * .9 + np.abs(dy) < s_ + .8) & ~m & (dy > 0))
    grain(im, .04); return im


def Foliage():
    """Big plain leaves lying over one another, each with a lit half and a shaded half, nearly white, for the game to tint any season."""
    im = blank((.46, .43, .52)); r = np.random.default_rng(31); n = 5; step = 64 / n; best = np.full((64, 64), -1e9); v = np.full((64, 64), -1.)
    for j in range(n):
        for i in range(n):
            cx, cy = (i + .5 * (j % 2) + r.uniform(-.22, .22)) * step, (j + .5 + r.uniform(-.18, .18)) * step; q, tone, a = .80 * step * r.uniform(.88, 1.12), r.uniform(-.09, .09), r.uniform(-.8, .8)
            for k in (-1, 0, 1):
                dx, dy = (X + .5 - cx + 32) % 64 - 32, Y + .5 - cy - k * 64; u, w = (dy * math.cos(a) + dx * math.sin(a)) / q, (dx * math.cos(a) - dy * math.sin(a)) / q; wide = .62 * np.clip(1 - u, 0, None) ** .75 * np.clip(1 + u, 0, None) ** .5
                on = (np.abs(u) < 1) & (np.abs(w) < wide) & (-cy - k * 64 > best); v = np.where(on, np.where(w < 0, .88, .72) + tone + .10 * u - np.where(np.abs(w) > wide - 1.3 / q, .14, 0), v); best = np.where(on, -cy - k * 64, best)
    for g in np.arange(.50, 1.05, .07):
        mix(im, (min(1, g), min(1, g * .97), min(1, g * .99)), (v >= g - .035) & (v < g + .035))
    grain(im, .02); return im


# ---------------------------------------------------------------- Archrock
def SunPave():
    im = blank((.91, .77, .61)); r = np.random.default_rng(5); P = r.random((14, 2)) * 64; d = np.stack([np.hypot((X + .5 - p[0] + 32) % 64 - 32, (Y + .5 - p[1] + 32) % 64 - 32) for p in P]); o = np.sort(d, 0); ids = d.argmin(0); j = o[1] - o[0] < 1.6; l = (o[1] - o[0] < 3.2) & ~j; blocks(im, ids, (j, l), .12, .56, 1.10); shade(im, .86 + .26 * noise(16, 22)); m, rr, a = star(P[3][0], P[3][1], 9, 12, .55); mix(im, (.84, .42, .24), m & (ids == 3)); mix(im, (1, .82, .42), (rr < 3.6) & (ids == 3)); grain(im); return im


def PaintedTile():
    im = blank((.94, .90, .80)); u, v = X % 32 - 15.5, Y % 32 - 15.5; q = ((X // 32) + (Y // 32)) % 2 == 0; rr = np.hypot(u, v); a = np.arctan2(v, u); pet = rr < 12 * np.abs(np.cos(a * 2)) ** .6; mix(im, (.16, .40, .66), pet & q); mix(im, (.90, .46, .18), pet & ~q); mix(im, (.98, .80, .32), rr < 4); co = np.hypot(np.abs(u) - 15.5, np.abs(v) - 15.5); mix(im, (.12, .54, .52), (co < 8) & (co > 5)); mix(im, (.82, .24, .18), co < 3.4); shade(im, np.where((X % 32 < 1) | (Y % 32 < 1), .60, np.where((X % 32 < 2) | (Y % 32 < 2), 1.06, 1))); shade(im, .92 + .14 * noise(8, 23)); grain(im, .03); return im


def Strata():
    im = blank((.90, .60, .43)); y = Y + 3.4 * np.sin(X * math.tau / 64) + 2.0 * np.sin(X * math.tau / 32 + 2) + noise(8, 24) * 5; b = (y % 64) / 64
    for a0, a1, col in ((0, .10, (.98, .82, .62)), (.10, .16, (.72, .40, .33)), (.30, .38, (.97, .73, .51)), (.38, .42, (.67, .36, .31)), (.58, .72, (.83, .50, .38)), (.72, .76, (1.0, .88, .69)), (.88, .92, (.71, .40, .33))):
        mix(im, col, (b > a0) & (b < a1))
    shade(im, .80 + .4 * noise(16, 25)); shade(im, np.where(np.abs(np.sin(X * .5 + noise(6, 26) * 7)) < .10, .80, 1)); grain(im, .06); return im


def Hull():
    """A steamer's white side: long planks, paint going along the grain, a nail here and there."""
    im = blank((.95, .93, .90)); row = (Y // 8).astype(int); v = Y % 8; blocks(im, row, (v < 1, (v >= 1) & (v < 2)), .04, .54, 1.05, 31); shade(im, np.where(v > 6, .86, 1)); shade(im, 1 + .03 * np.sin(X * .2 + row * 2.3 + noise(16, 33) * 3)); mix(im, (.36, .30, .30), (((row == 1) & (X == 12)) | ((row == 4) & (X == 41)) | ((row == 7) & (X == 27))) * (v > 0) * .7)
    mix(im, (.62, .46, .36), (np.repeat(noise(8, 34)[:, ::4], 4, 1) * .55 + noise(16, 35) * .45 > .78) * (v > 0) * .6); mix(im, (.40, .34, .32), ((X % 16 == 3) & (v == 4)) * .55); shade(im, .94 + .11 * noise(8, 36)); grain(im, .025); return im


def Woven():
    im = blank((.80, .30, .22)); b = Y / 64
    for a0, a1, col in ((0, .06, (.98, .82, .44)), (.06, .20, (.14, .42, .48)), (.20, .24, (.96, .90, .74)), (.44, .56, (.96, .62, .22)), (.76, .80, (.96, .90, .74)), (.80, .94, (.42, .18, .36))):
        mix(im, col, (b >= a0) & (b < a1))
    z = np.abs(X % 16 - 8); mix(im, (.96, .90, .74), (np.abs((Y - 21) - z) < 2)); mix(im, (.16, .12, .16), (np.abs((Y - 38) - (8 - z)) < 1.6)); mix(im, (.98, .82, .44), (np.abs(X % 16 - 8) + np.abs(Y - 8.5) < 4)); mix(im, (.90, .46, .30), (np.abs(X % 16 - 8) + np.abs(Y - 55.5) < 4)); shade(im, np.where((X + Y) % 2 == 0, 1.05, .92)); grain(im, .04); return im


def Decking():
    im = blank((.72, .60, .50)); col = (X // 10.6667).astype(int); ids = col * 5 + ((Y + col * 21) % 64 // 32); v = (Y + col * 21) % 32; u = X % 10.6667; j = (u < 1) | (v < 1); blocks(im, ids, (j, (u < 2) & ~j), .16, .46, 1.10); shade(im, 1 + .09 * np.sin(Y * .55 + noise(8, 29) * 9 + ids * 3)); mix(im, (.24, .20, .20), ((v > 2) & (v < 4) & ((np.abs(u - 3) < 1) | (np.abs(u - 8.4) < 1)))); mix(im, (.86, .78, .68), (noise(10, 30) > .70) * .35); grain(im, .05); return im


def Reed():
    im = blank((.86, .70, .40)); row = (Y // 16).astype(int); t = noise(32, 31); shade(im, .72 + .5 * np.random.default_rng(4).random((1, 64)).repeat(64, 0)); shade(im, 1.10 - .5 * ((Y % 16) / 16) ** 2 * (.6 + .6 * t)); shade(im, np.where(Y % 16 < 1.5, .56, 1)); mix(im, (.52, .36, .22), (np.abs(Y % 16 - 5) < 1) * .8); grain(im, .08); return im


def PaintBoard():
    """Painted clapboard, pale enough to tint: long boards, each lapping the one below, hardly a joint to be seen."""
    im = blank((.93, .92, .90)); row = (Y // 8).astype(int); v = Y % 8; w = noise(32, 47) * 3; ids = row; blocks(im, ids, (v < 1, (v >= 1) & (v < 2)), .05, .50, 1.06, 41); shade(im, np.where(v > 6, .82, np.where(v > 5, .93, 1))); shade(im, 1 + .035 * np.sin(X * .22 + ids * 2 + w)); mix(im, (.36, .30, .28), (((row == 2) & (X == 21)) | ((row == 6) & (X == 50))) * (v > 0) * .7)
    mix(im, (.55, .40, .29), (np.roll(noise(16, 52), 5, 1) * .5 + np.repeat(noise(8, 53)[:, ::4], 4, 1) * .5 > .79) * (v > 0) * .6); shade(im, .94 + .10 * noise(8, 54)); grain(im, .025); return im


def PaintPlank():
    im = blank((.92, .91, .89)); col = (X // 12.8).astype(int); u = X % 12.8; blocks(im, col, (u < 1.2, (u >= 1.2) & (u < 2.4)), .06, .50, 1.07, 43); shade(im, np.where(u > 11.4, .86, 1)); shade(im, 1 + .05 * np.sin(Y * .5 + noise(8, 55) * 8 + col * 3)); mix(im, (.55, .40, .29), (noise(16, 56) * .6 + noise(32, 57) * .4 > .71) * .8); mix(im, (.36, .30, .28), ((np.abs(u - 6.5) < 1) & ((np.abs(Y - 9) < 1) | (np.abs(Y - 41) < 1))) * .8); shade(im, .93 + .12 * noise(8, 58)); grain(im, .03); return im


def Mud():
    im = blank((.95, .86, .76)); shade(im, .88 + .22 * noise(8, 59)); shade(im, 1 + .05 * np.sin(X * math.tau / 64 * 3 + Y * math.tau / 64 * 2 + noise(8, 60) * 9)); k = np.random.default_rng(61)
    for _ in range(34):                         # straw in it
        x, y, a = k.random() * 64, k.random() * 64, k.random() * math.pi; dx, dy = (X - x + 32) % 64 - 32, (Y - y + 32) % 64 - 32; mix(im, (.84, .68, .42) if k.random() < .6 else (.70, .52, .40), ((np.abs(dx * math.sin(a) - dy * math.cos(a)) < .6) & (np.abs(dx * math.cos(a) + dy * math.sin(a)) < 2.6)) * .7)
    t = np.abs(noise(5, 62) - .5); mix(im, (.66, .48, .38), (t < .012) * .7); grain(im, .035); return im


def Veil():
    """The light in an arch: slow clouds of it, pale enough to tint."""
    n = noise(8, 71) * .6 + noise(16, 72) * .4; m = noise(8, 73); im = blank((.98, .86, .66)); w = .5 + .5 * np.sin(X * math.tau / 32 + n * 9 + np.sin(Y * math.tau / 64) * 2 + PHASE * math.tau); mix(im, (1.0, .66, .52), w * .9); mix(im, (.62, .48, .92), np.clip(m * 2.2 - .9, 0, 1) * (1 - w * .5)); mix(im, (1, .98, .86), (w * n > .52) * .9); shade(im, .86 + .3 * n); return im


def RoadDust():
    im = blank((.91, .76, .61)); shade(im, .86 + .26 * noise(12, 63)); r = np.abs(np.sin(X * math.tau / 64 * 2 + .6 * np.sin(Y * math.tau / 64 + noise(4, 64) * 3))); shade(im, np.where(r < .22, .84, np.where(r < .34, 1.07, 1))); k = np.random.default_rng(65)
    for _ in range(26):
        x, y, q = k.random() * 64, k.random() * 64, .8 + 1.5 * k.random() ** 2; dx, dy = (X - x + 32) % 64 - 32, (Y - y + 32) % 64 - 32; mix(im, (.58, .40, .32), np.hypot(dx + .8, (dy + .9) * 1.3) < q); mix(im, (.98, .84, .66) if k.random() < .6 else (.80, .56, .44), np.hypot(dx, dy * 1.3) < q)
    grain(im, .05); return im


def PressedTin():
    im = blank((.88, .87, .86)); u, v = X % 32 - 15.5, Y % 32 - 15.5; m = np.maximum(np.abs(u), np.abs(v)); rr = np.hypot(u, v); a = np.arctan2(v, u); shade(im, np.where(m > 14.6, .60, np.where(m > 13.4, 1.10, 1))); shade(im, np.where((m < 12.2) & (m > 11), .78, 1)); f = 6.5 + 3.2 * np.cos(a * 8); shade(im, np.where(np.abs(rr - f) < .8, .74, np.where(rr < f, 1.08 - .012 * (u + v), 1))); shade(im, np.where(rr < 2.2, .80, 1)); shade(im, np.where((np.hypot(np.abs(u) - 13, np.abs(v) - 13) < 2), .82, 1)); shade(im, .94 + .10 * noise(8, 66)); grain(im, .025); return im


def Pinstripe():
    im = blank((.94, .90, .84)); u = X % 16; mix(im, (.78, .72, .66), (u < 7) * .55); mix(im, (.60, .52, .48), ((np.abs(u - 7.5) < 1) | (u < 1)) * .5); x, y = X % 32 - 11.5, (Y + (X // 32) * 16) % 32 - 15.5; mix(im, (.58, .46, .42), (np.abs(x) + np.abs(y) < 3.4) * .6); mix(im, (.98, .94, .86), (np.abs(x) + np.abs(y) < 1.6)); mix(im, (.58, .46, .42), ((np.abs(x) < .7) & (np.abs(y) < 7)) * .45); shade(im, .94 + .10 * noise(8, 67)); grain(im, .025); return im


def PaleBoards():
    im = blank((.90, .84, .76)); col = (X // 8).astype(int); ids = col * 5 + ((Y + col * 27) % 64 // 32); v = (Y + col * 27) % 32; u = X % 8; blocks(im, ids, ((u < 1) | (v < 1), (u >= 1) & (u < 2)), .10, .56, 1.06, 68); shade(im, 1 + .07 * np.sin(Y * .6 + noise(8, 69) * 9 + ids * 3)); mix(im, (.38, .30, .26), ((v > 2) & (v < 4) & ((np.abs(u - 2.6) < .8) | (np.abs(u - 6) < .8))) * .8); shade(im, .92 + .14 * noise(8, 70)); grain(im, .04); return im


# ---------------------------------------------------------------- Bigdig
def HexGrate():
    im = blank((.62, .56, .54)); h = 16.0; w = 32 / 1.0; g = np.zeros((N, N)) + 9e9; g2 = g.copy()
    for i in range(-1, 6):
        for j in range(-1, 6):
            cx, cy = i * 16.0, j * 16.0 + (i % 2) * 8.0; dx, dy = np.abs(X + .5 - cx), np.abs(Y + .5 - cy); d = np.maximum(dy, dx * .87 + dy * .5); g2 = np.where(d < g, g, np.minimum(g2, d)); g = np.minimum(g, d)
    hole = g < 5.6; mix(im, (.07, .05, .07), hole); shade(im, np.where((g > 5.6) & (g < 6.6), 1.26, 1)); shade(im, np.where(g2 - g < 1.0, .84, 1)); shade(im, .82 + .32 * noise(8, 33)); mix(im, (.62, .30, .16), (~hole) * (noise(8, 34) > .62) * .6); grain(im, .05); return im


def Rivet():
    im = blank((.66, .62, .66)); ids = (X // 32) + (Y // 32) * 2; u, v = X % 32, Y % 32; j = (u < 1) | (v < 1); blocks(im, ids, (j, ((u < 2) | (v < 2)) & ~j), .10, .42, 1.22); shade(im, np.where((u > 30) | (v > 30), .74, 1)); a = np.minimum(np.abs(u % 8 - 4.5), 9); b = np.minimum(np.abs(v % 8 - 4.5), 9); ed = (np.minimum(u, 31 - u) < 7) | (np.minimum(v, 31 - v) < 7); rv = (np.hypot(u % 8 - 4.5, v % 8 - 4.5) < 1.9) & ed; shade(im, np.where(rv, 1.28, 1)); shade(im, np.where((np.hypot(u % 8 - 5.2, v % 8 - 5.4) < 2.1) & ~rv & ed, .66, 1)); mix(im, (.66, .32, .16), (noise(6, 35) > .60) * .55); shade(im, .84 + .3 * noise(16, 36)); grain(im, .05); return im


def Hazard():
    im = blank((.96, .72, .14)); mix(im, (.10, .08, .10), ((X + Y) % 32 < 16)); mix(im, (.44, .34, .30), (noise(12, 37) > .68) * .8); shade(im, np.where(Y < 2, 1.2, np.where(Y > 61, .6, 1))); shade(im, .86 + .24 * noise(16, 38)); grain(im, .05); return im


def SootBrick():
    im = blank((.62, .34, .28)); ids, e = bricks(16, 8); blocks(im, ids, e, .20, .46, 1.16, 6); mix(im, (.14, .11, .13), noise(4, 39) * .75); mix(im, (.36, .52, .32), (noise(10, 40) > .78) * .5); grain(im, .07); return im


def PatchTin():
    im = blank((.70, .66, .64)); shade(im, .86 + .22 * np.abs(np.sin(X * math.tau / 8)))
    for k, (x, y, w, h, col) in enumerate(((2, 4, 26, 20, (.70, .38, .24)), (34, 2, 28, 26, (.42, .58, .52)), (6, 32, 22, 28, (.80, .56, .32)), (32, 34, 30, 24, (.60, .56, .64)))):
        on = (X >= x) & (X < x + w) & (Y >= y) & (Y < y + h); mix(im, col, on); shade(im, np.where(on & ((X < x + 1) | (Y < y + 1)), 1.3, 1)); shade(im, np.where(on & ((X > x + w - 2) | (Y > y + h - 2)), .55, 1)); sh = (X >= x + 2) & (X < x + w + 1.5) & (Y >= y + h) & (Y < y + h + 2); shade(im, np.where(sh, .6, 1))
        for q in ((x + 3, y + 3), (x + w - 4, y + 3), (x + 3, y + h - 4), (x + w - 4, y + h - 4)):
            mix(im, (.95, .82, .55), np.hypot(X + .5 - q[0], Y + .5 - q[1]) < 1.6)
    mix(im, (.42, .20, .12), (noise(8, 41) > .66) * .5); shade(im, .86 + .26 * noise(16, 42)); grain(im, .05); return im


def NeonCarpet():
    im = blank((.16, .08, .24)); r = np.random.default_rng(12); cols = ((1, .30, .78), (.26, .92, 1), (.98, .82, .30), (.42, 1, .42))
    for k in range(15):
        x, y = r.integers(0, 64, 2); c_ = cols[k % 4]; dx, dy = (X + .5 - x + 32) % 64 - 32, (Y + .5 - y + 32) % 64 - 32; q = k % 5
        m = [np.abs(np.hypot(dx, dy) - 5) < 1.1, np.abs(dy - 2.4 * np.sin(dx * .9)) * (np.abs(dx) < 8) + 9 * (np.abs(dx) >= 8) < 1.1, np.abs(dx) + np.abs(dy) < 3.2, (np.abs(np.abs(dx) + dy) < 1.2) & (np.abs(dx) < 6), np.hypot(dx, dy) < 2][q]; mix(im, c_, m * .92)
    grain(im, .10); return im


def PeacockCarpet():
    """The Golden Seam Casino's: fans of feathers in rows, an eye in each."""
    im = blank((.40, .07, .13)); own = np.full((N, N), 99.0); ang = np.zeros((N, N))
    for k in range(6):                          # rows from the back to the front; each covers the one behind
        for cx in (0, 32, 64) if k % 2 else (16, 48):
            dx, dy = X + .5 - cx, Y + .5 - (16 * k - 8); d = np.hypot(dx, dy); on = d < 16; own = np.where(on, d, own); ang = np.where(on, np.arctan2(dx, -dy), ang)
    vein = np.abs(np.sin(ang * 9)) < .30
    mix(im, (.90, .66, .26), own > 14.4); mix(im, (.20, .05, .17), (own > 12.8) & (own <= 14.4)); mix(im, (.66, .30, .20), (own > 8.6) & (own <= 12.8) & vein); mix(im, (.90, .66, .26), (own > 7.4) & (own <= 8.6)); mix(im, (.07, .40, .44), own <= 7.4); mix(im, (.90, .72, .32), own <= 5.0); mix(im, (.24, .10, .38), own <= 3.4); mix(im, (.40, .86, .82), own <= 1.5)
    grain(im, .07); return im


def Pipework():
    im = blank((.22, .17, .20)); shade(im, .8 + .4 * noise(8, 43)); r = np.random.default_rng(2)
    for x, w, col in ((6, 9, (.80, .46, .30)), (18, 6, (.52, .56, .58)), (29, 12, (.86, .66, .32)), (44, 7, (.36, .56, .46)), (56, 9, (.62, .34, .26))):
        d = (X + .5 - x) / (w / 2); on = np.abs(d) < 1; mix(im, col, on); shade(im, np.where(on, .55 + .75 * np.sqrt(np.clip(1 - d * d, 0, 1)) * (1 - .25 * d), 1)); sh = (X + .5 - x > w / 2) & (X + .5 - x < w / 2 + 2); shade(im, np.where(sh, .5, 1))
        for y in (r.integers(4, 28), r.integers(34, 60)):
            f = (np.abs(X + .5 - x) < w / 2 + 1.5) & (np.abs(Y - y) < 2.4); mix(im, tuple(q * .8 for q in col), f); shade(im, np.where(f & (Y < y - 1), 1.35, 1)); shade(im, np.where(f & (Y > y + 1), .6, 1))
    grain(im, .05); return im


def CopperShingle():
    im = blank((.86, .50, .34)); ids, e = bricks(16, 16, .5); u = (X + ((Y // 16) % 2) * 8) % 16; v = Y % 16; blocks(im, ids, e, .16, .44, 1.2, 8); shade(im, 1.12 - .36 * v / 16); shade(im, np.where(v > 14, .6, 1)); mix(im, (.34, .66, .56), (noise(8, 44) + v / 40 > .70) * .75); shade(im, np.where(np.hypot(u - 8, v - 3) < 1.4, .5, 1)); grain(im, .05); return im


# ---------------------------------------------------------------- Bigdig
def Lode():
    """The singing gold, molten: slow bright currents."""
    n = noise(8, 81); m = noise(16, 82); w = np.sin(X * math.tau / 32 + n * 8 + np.sin(Y * math.tau / 64 * 2 + m * 4) + PHASE * math.tau); im = blank((.98, .60, .14)); mix(im, (1.0, .84, .32), np.clip(w * 1.2, 0, 1)); mix(im, (.86, .36, .08), np.clip(-w * 1.4 - .3, 0, 1) * .9); mix(im, (1, .97, .74), (np.abs(w - .72) < .07) * .9); shade(im, .92 + .16 * m); return im


def VeinRock():
    """The rock it runs in: big dark planes, lit from the top left, purple in the cracks, and gold in a few of the seams between them."""
    r = np.random.default_rng(84); k = 4; P = np.array([((i + .5 + r.uniform(-.38, .38)) * 16, (j + .5 + r.uniform(-.38, .38)) * 16) for j in range(k) for i in range(k)]); wx, wy = X + .5 + 4 * (noise(6, 81) - .5), Y + .5 + 4 * (noise(6, 82) - .5)
    d = np.array([np.hypot((wx - a + 32) % 64 - 32, (wy - b + 32) % 64 - 32) for a, b in P]); o = np.argsort(d, 0); a, b = o[0], o[1]; e = np.take_along_axis(d, o[1:2], 0)[0] - np.take_along_axis(d, o[:1], 0)[0]
    tone = r.uniform(.80, 1.22, len(P))[a]; ax, ay = (X + .5 - P[a, 0] + 32) % 64 - 32, (Y + .5 - P[a, 1] + 32) % 64 - 32; im = blank((.37, .28, .36)); shade(im, tone * (1 - .016 * (ax + ay))); shade(im, np.where((e < 3.4) & (ax + ay < 0), 1.20, 1)); mix(im, (.17, .10, .20), np.where(e < 1.5, .85, 0))
    seam = (np.minimum(a, b) * 31 + np.maximum(a, b) * 17) % 7 < 2; mix(im, (.80, .52, .16), (seam & (e < 3.0)) * 1.0); mix(im, (1.0, .80, .32), (seam & (e < 2.0)) * 1.0); mix(im, (1.0, .93, .56), (seam & (e < .8)) * 1.0); return im


def CogTile():
    """Slate flags with brass cogs let into them."""
    im = blank((.46, .42, .50)); ids, e = bricks(16, 16, 0); blocks(im, ids, e, .12, .55, 1.12, 5); shade(im, .86 + .26 * noise(12, 88))
    for cx, cy, R, t in ((16, 16, 13, 10), (48, 48, 13, 10), (48, 16, 7, 8), (16, 48, 7, 8)):
        dx, dy = (X + .5 - cx + 32) % 64 - 32, (Y + .5 - cy + 32) % 64 - 32; rr = np.hypot(dx, dy); a = np.arctan2(dy, dx); tooth = R * (.84 + .16 * (np.cos(a * t) > 0)); m = (rr < tooth) & (rr > R * .56) | (rr < R * .22) | (rr < R * .6) & (np.abs(np.cos(a * 2)) < .22); mix(im, (.86, .62, .28), m * .92); mix(im, (1.0, .84, .48), m & (dx + dy < -R * .7)); mix(im, (.44, .28, .16), (np.abs(rr - tooth) < .8) * .7)
    grain(im, .05); return im


def Quilted():
    """Deep-buttoned padding: plump diamonds, and at the corners of them cloth-covered buttons down in their dimples. Pale, for tinting."""
    u, v = (X + Y) % 32, (X - Y) % 32; d = np.minimum(np.minimum(u, 32 - u), np.minimum(v, 32 - v)); im = blank((.80, .77, .74)); t = np.clip(d / 11, 0, 1); shade(im, .72 + .33 * np.sqrt(1 - (1 - t) ** 2))
    b1 = np.hypot((X + .5 + 16) % 32 - 16, (Y + .5 + 16) % 32 - 16); b2 = np.hypot((X + .5) % 32 - 16, (Y + .5) % 32 - 16); near = b1 < b2; b = np.minimum(b1, b2); by = np.where(near, (Y + .5 + 16) % 32 - 16, (Y + .5) % 32 - 16)
    low = ((u - v) / 2 + 16) % 32 - 16; shade(im, 1 - .07 * np.sin(low / 16 * np.pi / 2) * t); shade(im, np.interp(b, [0, 2.2, 3.2, 7.5], [.80, .66, .70, 1])); shade(im, np.where((b < 2.0) & (by < 0), 1.18, 1)); shade(im, .97 + .06 * noise(16, 89)); grain(im, .025); return im


def Tartan():
    im = blank((.36, .16, .30)); s = lambda A, a, b: ((A % 32 >= a) & (A % 32 < b)) * 1.0
    for A in (X, Y):
        mix(im, (.72, .46, .16), s(A, 4, 10) * .45); mix(im, (.12, .42, .42), s(A, 16, 26) * .5); mix(im, (.95, .80, .50), s(A, 12, 13) * .8); mix(im, (.95, .80, .50), s(A, 29, 30) * .8)
    shade(im, np.where((X + Y) % 4 < 2, .94, 1.05)); grain(im, .05); return im


def DanceTile():
    """Squares of light: bright enough to dance on."""
    r = np.random.default_rng(90); C = [(1.0, .30, .70), (.26, .96, .88), (1.0, .78, .24), (.54, .36, 1.0), (.36, .90, .40), (1.0, .46, .24)]; im = blank((.10, .07, .14))
    for i in range(4):
        for j in range(4):
            c = C[(i * 2 + j * 3 + i * j) % 6]; m = (X // 16 == i) & (Y // 16 == j); u, v = X % 16, Y % 16; q = np.maximum(np.abs(u - 7.5), np.abs(v - 7.5)); mix(im, c, m & (q < 6.6)); mix(im, tuple(min(1, k * .5 + .62) for k in c), m & (q < 3.4)); shade(im, np.where(m, 1 - .10 * r.random(), 1))
    return im


def Panelling():
    """Dark panels with a brass bead round each."""
    im = blank((.40, .24, .20)); u, v = X % 32, Y % 32; q = np.maximum(np.abs(u - 15.5), np.abs(v - 15.5)); shade(im, 1 + .14 * np.sin(Y * .7 + noise(8, 91) * 9 + (X // 32) * 3)); shade(im, np.where(q > 14.6, .62, np.where(q > 13.4, 1.22, 1))); mix(im, (.86, .62, .28), (q > 10.4) & (q < 11.6)); shade(im, np.where((q > 9.4) & (q <= 10.4), .70, 1)); shade(im, np.where(q < 9.4, 1.08, 1)); grain(im, .05); return im


ALL = [StarMosaic, Herringbone, Parquet, Chequer, StarPaper, Damask, PaleDamask, FishScale, Ripple, Ivy, Foliage, SunPave, PaintedTile, Strata, Hull, Woven, Decking, Reed, PaintBoard, PaintPlank, Mud, RoadDust, PressedTin, Pinstripe, PaleBoards, HexGrate, Rivet, Hazard, SootBrick, PatchTin, NeonCarpet, PeacockCarpet, Pipework, CopperShingle, Veil, Lode, VeinRock, CogTile, Quilted, Tartan, DanceTile, Panelling]


def quant(im, levels=26):
    B = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47; return (np.clip(np.floor(np.clip(im, 0, 1) * levels + .5 + np.tile(B, (16, 16))[..., None] * .5) / levels, 0, 1) * 255 + .5).astype(np.uint8)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); done = []
    for f in ALL:
        im = Image.fromarray(quant(f())); im.save(os.path.join(OUT, f.__name__ + '.png')); done.append((f.__name__, im))
    if '--look' in sys.argv:
        from PIL import ImageDraw
        o = Image.new('RGB', (7 * 210, -(-len(done) // 7) * 224), (30, 26, 30)); d = ImageDraw.Draw(o)
        for i, (n, im) in enumerate(done):
            t = Image.new('RGB', (128, 128)); [t.paste(im, (x, y)) for x in (0, 64) for y in (0, 64)]; o.paste(t.resize((200, 200), 0), (i % 7 * 210 + 5, i // 7 * 224 + 5)); d.text((i % 7 * 210 + 8, i // 7 * 224 + 208), n, fill=(240, 230, 210))
        o.save(sys.argv[sys.argv.index('--look') + 1])
