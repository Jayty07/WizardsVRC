"""The little pictures magic is made of: flames, sparks, steam, notes, snoring Zs, leaves, moths... and the circles it draws on floors.

One sheet, Assets/WizardsVRC/Textures/Hub/Sprites.png, 512 x 512: sixteen rows of sixteen cells, 32 texels each; the lower half is eight
circles of 128. A sprite has no colour of its own. Red says how much of the effect's colour is there, green how white-hot it is, and
alpha where there's anything at all (Shaders/PSXHubFx.shader puts them together), so one flame does for a hearth and a ghost's candle.

    python3 build.py sprites
"""
import math
import os

import numpy as np

N = 32
# name -> (column, row, frames): frames lie side by side
AT = {}
ROWS = [
    [('flame', 8), ('smoke', 4), ('steam', 4)],
    [('spark', 4), ('star', 2), ('heart', 2), ('note', 3), ('zzz', 1), ('bubble', 2), ('drop', 2)],
    [('splash', 4), ('snow', 3), ('leaf', 4), ('petal', 4), ('dot', 1)],
    [('feather', 4), ('moth', 4), ('bee', 2), ('bird', 4), ('fish', 2)],
    [('rune', 8), ('coin', 4), ('confetti', 4)],
    [('page', 4), ('bolt', 4), ('swirl', 4), ('eye', 4)],
    [('halo', 1), ('ring', 1), ('ray', 1), ('bang', 1), ('what', 1), ('paw', 1), ('moon', 1), ('sun', 1), ('suit', 4), ('crumb', 1), ('ember', 2), ('web', 1)],
    [('ghost', 4), ('pop', 4), ('gear', 2), ('crown', 1), ('key', 1), ('shell', 1), ('tear', 1), ('wisp', 2)],
]
for _r, _row in enumerate(ROWS):
    _c = 0
    for _n, _k in _row:
        AT[_n] = (_c, _r, _k); _c += _k
    assert _c <= 16, _row
CIRCLES = ('star', 'runes', 'sun', 'moon', 'petals', 'gears', 'compass', 'swirl')          # 128 texels each, in the lower half


def _grid(n=N):
    c = (np.arange(n) + .5) / n * 2 - 1
    x, y = np.meshgrid(c, -c); return x, y          # (y up)


def _soft(d, w=.07):
    return np.clip(.5 - d / w, 0, 1)


def _poly(x, y, pts):
    """Signed distance to a closed outline (in under 0)."""
    p = np.stack([x, y], -1); v = np.array(pts, float); d = np.full(x.shape, 1e9); s = np.ones(x.shape)
    for i in range(len(v)):
        a, b = v[i], v[i - 1]; e = b - a; w = p - a; t = np.clip((w @ e) / (e @ e), 0, 1); q = w - t[..., None] * e; d = np.minimum(d, (q ** 2).sum(-1))
        c0, c1, c2 = p[..., 1] >= a[1], p[..., 1] < b[1], e[0] * w[..., 1] > e[1] * w[..., 0]; s = np.where(c0 & c1 & c2 | ~c0 & ~c1 & ~c2, -s, s)
    return s * np.sqrt(d)


def _seg(x, y, a, b, r):
    a, b = np.array(a, float), np.array(b, float); e = b - a; wx, wy = x - a[0], y - a[1]; t = np.clip((wx * e[0] + wy * e[1]) / max(1e-9, e @ e), 0, 1); return np.hypot(wx - t * e[0], wy - t * e[1]) - r


def _arc(x, y, r, w, a0=0., a1=360.):
    a = (np.degrees(np.arctan2(y, x)) - a0) % 360; d = np.abs(np.hypot(x, y) - r) - w; return np.where(a <= (a1 - a0) % 360.0001 if a1 - a0 < 360 else True, d, 9)


def _turn(x, y, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); return x * c + y * s, y * c - x * s


def _starpts(n, r0, r1, a0=90):
    return [((r0 if k % 2 == 0 else r1) * math.cos(math.radians(a0 + 180 * k / n)), (r0 if k % 2 == 0 else r1) * math.sin(math.radians(a0 + 180 * k / n))) for k in range(2 * n)]


def _noise(x, y, f, s):
    from .paint import noise
    return noise(np.stack([x.ravel(), y.ravel(), np.full(x.size, s * 1.7)], 1), f, s).reshape(x.shape)


def draw(name, k, n):
    """(tint, hot, cover) of frame k of n, each 32 x 32, 0 to 1."""
    x, y = _grid(); Z = np.zeros((N, N)); u = k / n; full = np.ones((N, N))
    if name == 'flame':
        w = .20 * np.sin(u * math.tau + (y + 1) * 3.2) * np.clip((y + 1) / 2, 0, 1) + .08 * np.sin(2 * u * math.tau + y * 6); t = np.clip((y + .96) / (1.80 + .16 * math.sin(u * math.tau * 2)), 0, 1.2); wide = .56 * np.sqrt(np.clip(t * 5, 0, 1)) * np.clip(1 - t, 0, 1) ** .62
        d = np.abs(x - w) - wide; a = _soft(d, .10) * (y > -.97); t2 = np.clip((y + .90) / 1.05, 0, 1.2); hot = _soft(np.abs(x - w * .7) - .34 * np.sqrt(np.clip(t2 * 5, 0, 1)) * np.clip(1 - t2, 0, 1) ** .7, .10)
        lick = _soft(np.hypot((x - .34 * math.sin(u * math.tau + 1)) / .10, (y - .50 - .45 * u) / .15) - 1, .4) * (1 - u); return np.clip(.62 + .5 * (1 - t), 0, 1), hot * a, np.maximum(a, lick)
    if name == 'smoke':                  # a puff: soft lobes heaped together, each a little lighter on its crown (they turn, so nothing in them has a hard side)
        a, tint, top = Z, full * .9, Z - 9
        for j in range(8):
            b = j * 2.4 + k * 1.7; r = 0 if j == 0 else .30 + .10 * math.sin(j * 1.9 + k); cx, cy = r * math.cos(b), r * math.sin(b); q = .46 if j == 0 else .30 + .07 * math.sin(j * 2.7 + k * 2); d = np.hypot(x - cx, y - cy) / q; h = 1 - d; tint = np.where(h > top, np.clip(.82 + .20 * np.clip(1 - np.hypot(x - cx * .82, y - cy * .82) / q, 0, 1), 0, 1), tint); top = np.maximum(top, h); a = np.maximum(a, np.clip(h * 2.1, 0, 1))
        a = a * np.clip((.98 - np.hypot(x, y)) * 5, 0, 1); a = a * (.86 + .28 * _noise(x, y, 4.5, k + 3)); return tint, Z, np.clip(a, 0, 1) * .92
    if name == 'steam':
        w = .34 * np.sin(y * 3.0 + u * math.tau); d = np.abs(x - w) - .20 * np.cos(y * 1.45) * (.8 + .3 * math.sin(u * math.tau)); return full, Z, _soft(d, .22) * .62 * (np.abs(y) < .97)
    if name == 'spark':
        r = (1.0, .72, .48, .30)[k]; d = np.sqrt(np.abs(x) / r) + np.sqrt(np.abs(y) / r) - 1; a = _soft(d, .16); return full, _soft(np.hypot(x, y) - .20 * r, .12), a
    if name == 'star':
        X, Y = _turn(x, y, 18 * k); a = _soft(_poly(X, Y, _starpts(5, .92, .42)), .09); return np.where(Y + .5 * X > 0, 1, .8), _soft(_poly(X, Y, _starpts(5, .50, .22)), .2) * .7, a
    if name == 'heart':
        s = (.92, .72)[k]; X, Y = np.abs(x) / s, y / s + .10; d = np.where(X + Y > .72, np.hypot(X - .36, Y - .36) - .50, np.maximum(X + np.abs(Y + 0.0) * 0 - Y * 0 - .86, (X - Y * .92 - .80) * .72)); d = np.where((Y < .36) & (X + Y <= .72), (X * 1.05 - Y - .86) * .70, d); a = _soft(d * s, .09); return np.where(x - y > .35, .72, 1), _soft(np.hypot(x + .34 * s, y - .30 * s) - .15 * s, .12) * .8, a
    if name == 'note':
        if k == 0:
            d = np.minimum(np.hypot((x + .28) / 1.25, y + .52) - .26, _seg(x, y, (.02, -.45), (.02, .72), .07)); d = np.minimum(d, _seg(x, y, (.02, .72), (.50, .28), .09))
        elif k == 1:
            d = np.minimum(np.hypot((x + .52) / 1.2, y + .55) - .22, np.hypot((x - .40) / 1.2, y + .40) - .22); d = np.minimum(d, np.minimum(_seg(x, y, (-.28, -.5), (-.28, .58), .06), _seg(x, y, (.63, -.35), (.63, .74), .06))); d = np.minimum(d, _seg(x, y, (-.28, .56), (.63, .72), .11))
        else:
            d = _seg(x, y, (.05, -.85), (.05, .85), .055); d = np.minimum(d, _arc(x, y + .22, .30, .06)); d = np.minimum(d, _arc(x - .06, y - .50, .22, .06)); d = np.minimum(d, _seg(x, y, (-.24, -.10), (.24, .40), .055)); d = np.minimum(d, np.hypot(x + .10, y + .80) - .12)
        return full, Z, _soft(d, .09)
    if name == 'zzz':
        d = np.minimum(np.minimum(_seg(x, y, (-.55, .60), (.55, .60), .11), _seg(x, y, (.50, .55), (-.50, -.55), .11)), _seg(x, y, (-.55, -.60), (.55, -.60), .11)); return full, Z, _soft(d, .09)
    if name == 'bubble':
        r = (.88, .60)[k]; q = np.hypot(x, y); a = np.maximum(_soft(np.abs(q - r + .06) - .07, .08), _soft(q - r + .05, .1) * .22); g = _soft(np.hypot(x + r * .42, y - r * .45) - r * .17, .1); return np.where(x + y > 0, 1, .8), g, np.maximum(a, g)
    if name == 'drop':
        s = (1., .7)[k]; Y = y / s; X = x / s; d = np.where(Y > -.2, np.abs(X) - .44 * np.clip((.92 - Y) / 1.12, 0, 1) ** 1.3, np.hypot(X, Y + .30) - .50); d = np.where(Y > .92, 1, d); return np.where(X > .1, .7, 1), _soft(np.hypot(X + .17, Y + .32) - .13, .1), _soft(d * s, .1)
    if name == 'splash':
        a = Z
        for j in range(7):
            b = math.radians(18 + 24 * j); q = .30 + .62 * (k + 1) / 4; a = np.maximum(a, _soft(np.hypot(x - q * math.cos(b), y + .75 - q * 1.35 * math.sin(b) + .9 * (k / 4) ** 2) - (.15 - .025 * k), .08))
        a = np.maximum(a, _soft(np.abs(np.hypot(x / (.35 + .16 * k), (y + .80) / (.12 + .03 * k)) - 1) - .22, .3)); return full, a * .35, a
    if name == 'snow':
        d = np.full((N, N), 9.)
        for j in range(3):
            X, Y = _turn(x, y, j * 60); d = np.minimum(d, _seg(X, Y, (-.88, 0), (.88, 0), .055))
            for q in (-1, 1):
                for g in (-1, 1):
                    d = np.minimum(d, _seg(X, Y, (q * (.45, .58, .34)[k], 0), (q * (.72, .86, .62)[k], g * .26), .05))
        return full, _soft(np.hypot(x, y) - .2, .2), _soft(d, .09)
    if name in ('leaf', 'petal', 'feather'):
        X, Y = _turn(x, y, (20, 65, 110, 155)[k]); thin = (1., .72, .38, .72)[k]
        if name == 'leaf':
            d = np.abs(X) / thin - .50 * np.cos(np.clip(Y / .92, -1, 1) * math.pi / 2) ** .8; rib = np.abs(X) < .07
        elif name == 'petal':
            d = np.abs(X) / thin - .58 * np.clip(np.cos(np.clip((Y - .12) / .82, -1, 1) * math.pi / 2), 0, 1) ** .55; rib = Z > 1
        else:
            d = np.abs(X - .12 * Y * Y) / thin - .24 * np.clip(np.cos(np.clip((Y - .1) / .84, -1, 1) * math.pi / 2), 0, 1) ** .45 - .04 * np.sign(np.sin(Y * 22 + np.abs(X) * 9)) * (np.abs(X) > .1); d = np.minimum(d, _seg(X, Y, (.05, -.96), (0, .4), .04)); rib = np.abs(X - .12 * Y * Y) < .045
        return np.where(rib, .55, np.where(X > 0, .82, 1)), Z, _soft(d, .10)
    if name == 'dot':
        return full, _soft(np.hypot(x, y) - .35, .3), _soft(np.hypot(x, y) - .72, .5)
    if name == 'moth':                                  # wings: up, out, down, out
        o = (.52, .90, .66, .90)[k]; up = (.70, .30, -.42, .30)[k]; d = np.minimum(_poly(np.abs(x), y, [(.05, .10), (o, up + .22), (o * .96, up - .22), (.05, -.12)]), _poly(np.abs(x), y, [(.05, -.02), (o * .66, up * .4 - .28), (o * .40, up * .3 - .55), (.05, -.28)])); body = np.hypot(x / .11, y / .40) - 1; ink = np.where(np.hypot(np.abs(x) - o * .72, y - up * .78) < .13, .35, 1); return np.where(body < 0, .45, ink), Z, np.maximum(_soft(d, .08), _soft(body * .11, .06))
    if name == 'bee':
        body = np.hypot(x / .52, (y + .08) / .34) - 1; w = np.hypot((x + .06) / .26, (y - (.46, .22)[k]) / (.34, .16)[k]) - 1; a = np.maximum(_soft(body * .3, .08), _soft(w * .2, .08) * .7); return np.where(body < 0, np.where(np.sin(x * 11 + .6) > .1, 1, .16), 1), np.where(body < 0, 0, _soft(w * .2, .1) * .8), a
    if name == 'bird':
        up = (.62, .12, -.42, .12)[k]; d = np.minimum(np.minimum(_seg(np.abs(x), y, (0, 0), (.48, up), .13), _seg(np.abs(x), y, (.48, up), (.92, up * .62), .07)), np.hypot(x / .17, y / .30) * .2 - .2); return np.where(np.abs(x) < .16, .8, 1), Z, _soft(d, .09)
    if name == 'fish':
        X = x - .10; b = np.hypot(X / .62, y / .36) - 1; tail = _poly(x, y, [(-.42, 0), (-.94, .42 - .12 * k), (-.78, 0), (-.94, -.30 - .12 * k)]); eye = np.hypot(x - .46, y - .08) < .08; return np.where(eye, .1, np.where(y < -.08, .75, 1)), _soft(np.hypot((X - .05) / .4, (y - .14) / .10) - 1, .5) * .5 * ~eye, np.maximum(_soft(b * .35, .08), _soft(tail, .08))
    if name == 'rune':
        S = [[((-.4, -.8), (-.4, .8)), ((-.4, .8), (.4, .3)), ((.4, .3), (-.4, 0))], [((0, -.8), (0, .8)), ((-.5, .3), (0, .8)), ((.5, .3), (0, .8))], [((-.45, -.8), (-.45, .8)), ((.45, -.8), (.45, .8)), ((-.45, .3), (.45, -.3))], [((-.5, .5), (0, 0)), ((0, 0), (.5, .5)), ((0, 0), (0, -.8)), ((-.3, -.45), (.3, -.45))],
             [((0, .85), (.55, 0)), ((.55, 0), (0, -.85)), ((0, -.85), (-.55, 0)), ((-.55, 0), (0, .85)), ((0, .3), (0, -.3))], [((-.5, .8), (.5, .3)), ((.5, .3), (-.5, -.2)), ((-.5, -.2), (.5, -.8))], [((0, -.85), (0, .85)), ((-.5, .55), (.5, -.1)), ((.5, .55), (-.5, -.1))], [((-.5, -.8), (-.5, .3)), ((-.5, .3), (0, .8)), ((0, .8), (.5, .3)), ((.5, .3), (.5, -.8)), ((-.5, -.2), (.5, -.2))]][k]
        d = np.full((N, N), 9.)
        for a, b in S:
            d = np.minimum(d, _seg(x, y, a, b, .085))
        return full, _soft(d + .06, .08), _soft(d, .10)
    if name == 'coin':
        w = (1., .68, .16, .68)[k]; q = np.hypot(x / w, y); a = _soft((q - .82) * w, .08); return np.where(q > .62, .72, 1), np.where(np.abs(x / w + .2) + np.abs(y - .1) * .5 < .24, .75, 0) * (k != 2) + (k == 2) * .4, a
    if name == 'confetti':
        X, Y = _turn(x, y, (12, 48, 80, 130)[k]); w = (.62, .34, .12, .34)[k]; return np.where(k == 1, .7, 1) * full, Z, _soft(np.maximum(np.abs(X) - .56, np.abs(Y + .1 * np.sin(X * 4)) - w * .8), .08)
    if name == 'page':
        X, Y = _turn(x, y, (8, 34, 70, 140)[k]); w = (.62, .46, .16, .46)[k]; Y2 = Y - .14 * np.sin(X * 2.2 + k); d = np.maximum(np.abs(X) - .78, np.abs(Y2) - w); return np.where((np.abs(np.sin(Y2 * 14)) < .32) & (np.abs(X) < .58) & (w > .3), .45, 1), Z, _soft(d, .08)
    if name == 'bolt':
        r = np.random.default_rng(40 + k); p = [(r.uniform(-.2, .2), .96)] + [(r.uniform(-.55, .55), .96 - .32 * j) for j in range(1, 6)] + [(r.uniform(-.2, .2), -.96)]; d = np.full((N, N), 9.)
        for a, b in zip(p, p[1:]):
            d = np.minimum(d, _seg(x, y, a, b, .055))
        d = np.minimum(d, _seg(x, y, p[2], (p[2][0] + r.uniform(-.6, .6), p[2][1] - .4), .035)); return full, _soft(d + .02, .07), np.maximum(_soft(d, .08), _soft(d - .06, .2) * .4)
    if name == 'swirl':
        q = np.hypot(x, y); a = np.arctan2(y, x) - u * math.tau / 2; g = np.cos(2 * (a + 3.2 * q)); m = _soft(np.where(g > .35, 0, .3) + np.maximum(0, q - .9) * 3 - .05, .25) * np.clip(1.25 - q, 0, 1); return full, _soft(q - .18, .2), m
    if name == 'eye':
        o = (1., .55, .10, .55)[k]; lid = np.abs(y) - .52 * o * np.clip(1 - (x / .92) ** 2, 0, 1); a = _soft(lid, .08); iris = np.hypot(x, y) < .36; return np.where(np.hypot(x / .55, y) < .18, 0, np.where(iris, 1, .92)), np.where(iris, _soft(np.hypot(x + .12, y - .14) - .07, .06), .85), a
    q = np.hypot(x, y)
    if name == 'halo':
        a = np.clip(1 - q, 0, 1) ** 2.1; return full, np.clip(1 - q * 2.4, 0, 1) ** 1.5 * .55, a
    if name == 'ring':
        a = np.clip(1 - np.abs(q - .80) / .17, 0, 1) ** 1.2; return full, a * .3, a
    if name == 'ray':
        a = np.clip(1 - np.abs(x) / .95, 0, 1) ** 1.3 * np.clip((1 - y) / 1.9, 0, 1) ** .9 * np.clip((y + 1) * 3, 0, 1); return full, Z, a
    if name == 'bang':
        d = np.minimum(np.maximum(np.abs(x) - (.15 + .08 * (y + .2)), np.abs(y - .28) - .62), np.hypot(x, y + .72) - .19); return full, Z, _soft(d, .08)
    if name == 'what':
        d = np.minimum(np.minimum(_arc(x, y - .34, .40, .12, -80, 170), _seg(x, y, (.07, -.05), (0, -.34), .12)), np.hypot(x, y + .74) - .17); return full, Z, _soft(d, .08)
    if name == 'paw':
        d = np.hypot(x / 1.2, y + .34) - .38
        for px, py, r in ((-.58, .10, .19), (-.22, .52, .21), (.22, .52, .21), (.58, .10, .19)):
            d = np.minimum(d, np.hypot(x - px, y - py) - r)
        return full, Z, _soft(d, .08)
    if name == 'moon':
        return np.where(x < -.35, 1, .85), Z, _soft(np.maximum(q - .86, .72 - np.hypot(x - .42, y - .16)), .09)
    if name == 'sun':
        a = np.arctan2(y, x); d = np.minimum(q - .44, np.maximum(q - .92, np.maximum(.55 - q, np.abs(np.sin(a * 4)) * q - .16))); return full, _soft(q - .30, .2) * .6, _soft(d, .09)
    if name == 'suit':
        if k == 0:
            r, h, a = draw('heart', 0, 2); return r, Z, a
        if k == 1:
            r, h, a = draw('heart', 0, 2); a = np.maximum(a[::-1] * (y > -.62), _soft(_poly(x, y, [(0, -.2), (.30, -.92), (-.30, -.92)]), .08)); return full, Z, a
        if k == 2:
            return np.where(x > 0, .8, 1), Z, _soft((np.abs(x) / .66 + np.abs(y) / .94 - 1) * .5, .08)
        d = np.minimum(np.minimum(np.hypot(x, y - .42) - .36, np.hypot(np.abs(x) - .44, y + .16) - .36), _poly(x, y, [(0, .1), (.28, -.92), (-.28, -.92)])); return full, Z, _soft(d, .08)
    if name == 'crumb':
        return np.where(x + y > 0, 1, .7), Z, _soft(_poly(x, y, [(-.5, -.2), (-.1, -.55), (.5, -.3), (.42, .35), (-.15, .5)]), .1)
    if name == 'ember':
        r = (.42, .26)[k]; return full, _soft(q - r * .5, .2), np.maximum(_soft(q - r, .16), np.clip(1 - q / .95, 0, 1) ** 2 * .5)
    if name == 'web':
        d = np.full((N, N), 9.)
        for j in range(4):
            X, Y = _turn(x, y, j * 45); d = np.minimum(d, np.abs(Y) - .02 + np.maximum(0, q - .95))
        for r in (.3, .58, .86):
            a = np.arctan2(y, x) % (math.pi / 4) - math.pi / 8; d = np.minimum(d, np.abs(q * (1 + .16 * np.cos(a * 8)) - r) - .025)
        return full, Z, _soft(d, .08) * .8
    if name == 'ghost':
        w = .10 * np.sin(u * math.tau + y * 5); X = x - w; d = np.where(y > .1, np.hypot(X, (y - .1) / 1.25) - .56, np.abs(X) - .56 - .06 * np.sin(y * 9 + u * math.tau)); d = np.maximum(d, -y - .66 - .14 * np.sin(X * 9 + u * math.tau)); face = (np.hypot(np.abs(X) - .22, (y - .26) / 1.5) < .10) | (np.hypot(X, (y + .02) / 1.4) < .09); return np.where(face, .12, 1), np.where(face, 0, .25), _soft(d, .1) * .9
    if name == 'pop':
        r = .30 + .60 * (k + 1) / 4; a = _soft(np.abs(q - r) - .10 * (1 - k / 4) - .03, .1) * (np.sin(np.arctan2(y, x) * 9 + k) > -.35 + .3 * k); return full, a * .6, a
    if name == 'gear':
        a = np.arctan2(y, x) + k * math.pi / 8; d = np.maximum(q - .66 - .20 * (np.cos(a * 8) > .1), .24 - q); return np.where((q > .42) & (q < .52), .65, 1), Z, _soft(d, .08)
    if name == 'crown':
        return np.where(y < -.32, .75, 1), Z, _soft(_poly(x, y, [(-.80, -.62), (.80, -.62), (.88, .52), (.42, .0), (0, .74), (-.42, .0), (-.88, .52)]), .08)
    if name == 'key':
        d = np.minimum(_arc(x, y - .46, .30, .10), _seg(x, y, (0, .18), (0, -.86), .09)); d = np.minimum(d, np.minimum(_seg(x, y, (0, -.80), (.36, -.80), .08), _seg(x, y, (0, -.50), (.28, -.50), .08))); return full, Z, _soft(d, .08)
    if name == 'shell':
        d = np.maximum(np.hypot(x / .90, (y + .30) / 1.12) - 1, -y - .62); return np.where(np.abs(np.sin(np.arctan2(x, y + .75) * 6)) < .30, .62, 1), Z, _soft(d * .8, .08)
    if name == 'tear':
        r, h, a = draw('drop', 0, 2); return r, h, a
    if name == 'wisp':
        w = .28 * np.sin(y * 2.6 + k * math.pi); d = np.abs(x - w * np.clip(.4 - y, 0, 1)) - .42 * np.clip((y + .95) / 1.4, 0, 1) ** .9 * np.sqrt(np.clip((.92 - y) * 2.0, 0, 1)); return full, _soft(np.hypot(x, y - .30) - .20, .3) * .8, _soft(d, .22) * .9
    raise KeyError(name)


def circle(name):
    """(tint, hot, cover), 128 x 128: magic as it's drawn on a floor."""
    x, y = _grid(128); q = np.hypot(x, y); d = np.full(x.shape, 9.); line = .011; ang = np.arctan2(y, x)
    rim = lambda r, w=line: np.abs(q - r) - w

    def ticks(n, r0, r1, w=line, off=0.):
        a = (np.degrees(ang) + off) % (360 / n) - 180 / n; return np.where((q > r0) & (q < r1), np.abs(np.radians(a)) * q - w, 9)

    def glyphs(n, r, s, first=0):
        e = np.full(x.shape, 9.)
        for j in range(n):
            a = math.tau * j / n; X, Y = x - r * math.cos(a), y - r * math.sin(a); X, Y = _turn(X, Y, math.degrees(a) - 90); X, Y = X / s, Y / s; near = (np.abs(X) < 1.2) & (np.abs(Y) < 1.2); g = np.full(x.shape, 9.)
            S = [[((-.4, -.8), (-.4, .8)), ((-.4, .8), (.4, .3)), ((.4, .3), (-.4, 0))], [((0, -.8), (0, .8)), ((-.5, .3), (0, .8)), ((.5, .3), (0, .8))], [((-.45, -.8), (-.45, .8)), ((.45, -.8), (.45, .8)), ((-.45, .3), (.45, -.3))], [((-.5, .5), (0, 0)), ((0, 0), (.5, .5)), ((0, 0), (0, -.8))], [((0, .85), (.55, 0)), ((.55, 0), (0, -.85)), ((0, -.85), (-.55, 0)), ((-.55, 0), (0, .85))], [((-.5, .8), (.5, .3)), ((.5, .3), (-.5, -.2)), ((-.5, -.2), (.5, -.8))]][(j + first) % 6]
            for a_, b_ in S:
                g = np.minimum(g, _seg(X, Y, a_, b_, .10))
            e = np.where(near, np.minimum(e, g * s), e)
        return e
    if name == 'star':
        for f in (0, 1):
            p = [(.74 * math.cos(math.radians(90 + f * 360 / 7 + 360 * 3 * k / 7)), .74 * math.sin(math.radians(90 + f * 360 / 7 + 360 * 3 * k / 7))) for k in range(7)]
        for k in range(7):
            d = np.minimum(d, _seg(x, y, p[k], p[(k + 1) % 7], line))
        d = np.minimum(np.minimum(d, rim(.76)), np.minimum(rim(.95, .018), rim(.24))); d = np.minimum(d, ticks(28, .79, .91, .008))
    elif name == 'runes':
        d = np.minimum(np.minimum(rim(.96, .018), rim(.70)), glyphs(12, .83, .085)); d = np.minimum(d, np.minimum(rim(.42), glyphs(6, .56, .10, 2))); d = np.minimum(d, np.minimum(_poly(x, y, _starpts(4, .40, .12)), 9)); d = np.where(q < .40, np.abs(_poly(x, y, _starpts(4, .40, .13))) - line, d)
    elif name == 'sun':
        d = np.minimum(np.abs(_poly(x, y, _starpts(12, .93, .60))) - line, np.minimum(rim(.50), rim(.97, .016))); d = np.minimum(d, np.abs(_poly(x, y, _starpts(8, .46, .24))) - line); d = np.minimum(d, q - .10)
    elif name == 'moon':
        d = np.minimum(rim(.96, .018), rim(.80)); c = np.maximum(q - .56, .46 - np.hypot(x - .24, y - .08)); d = np.minimum(d, np.abs(c) - line)
        for j in range(12):
            a = math.tau * j / 12; X, Y = x - .88 * math.cos(a), y - .88 * math.sin(a); d = np.minimum(d, np.sqrt(np.abs(X)) + np.sqrt(np.abs(Y)) - .25 if j % 3 == 0 else np.hypot(X, Y) - .020)
        d = np.minimum(d, np.where(np.hypot(x - .34, y - .10) < .3, np.sqrt(np.abs(x - .34)) + np.sqrt(np.abs(y - .10)) - .42, 9))
    elif name == 'petals':
        r = .34 + .34 * np.abs(np.cos(ang * 4)); d = np.minimum(np.abs(q - r) * .7 - line, np.minimum(rim(.96, .016), np.abs(q - (.72 + .18 * np.abs(np.cos(ang * 8 + math.pi / 2)))) * .6 - line)); d = np.minimum(d, np.minimum(rim(.18), q - .06))
    elif name == 'gears':
        d = np.minimum(np.abs(q - .84 - .06 * np.sign(np.cos(ang * 18))) - .014, np.minimum(rim(.70), rim(.30)))
        for j in range(3):
            a = math.tau * j / 3 + .5; X, Y = x - .50 * math.cos(a), y - .50 * math.sin(a); Q = np.hypot(X, Y); d = np.minimum(d, np.minimum(np.abs(Q - .15 - .022 * np.sign(np.cos(np.arctan2(Y, X) * 8))) - .010, np.abs(Q - .05) - .008))
        d = np.minimum(d, ticks(6, .06, .30, .012))
    elif name == 'compass':
        d = np.minimum(np.abs(_poly(x, y, _starpts(4, .92, .16))) - line, np.abs(_poly(*_turn(x, y, 45), _starpts(4, .62, .16))) - line); d = np.minimum(d, np.minimum(rim(.97, .016), rim(.68))); d = np.minimum(d, ticks(72, .90, .95, .006)); d = np.minimum(d, q - .05)
    else:
        for j in range(5):
            a = ang - math.tau * j / 5; e = np.abs((a - 2.6 * q + math.pi) % math.tau - math.pi) * q * .72; d = np.minimum(d, np.where((q > .10) & (q < .92), e - .016 * (1.2 - q), 9))
        d = np.minimum(d, np.minimum(rim(.96, .016), rim(.10)))
    a = _soft(d, .018); glow = np.clip(1 - d / .055, 0, 1) ** 2 * .30; return np.ones_like(x), a * .35, np.clip(np.maximum(a, glow), 0, 1) * (q < .995)


def sheet():
    S = np.zeros((512, 512, 4), np.uint8)
    for name, (c, r, n) in AT.items():
        for k in range(n):
            t, h, a = draw(name, k, n); q = np.stack([t, h, np.zeros((N, N)), a], -1); S[r * N:(r + 1) * N, (c + k) * N:(c + k + 1) * N] = np.round(np.clip(q, 0, 1) * 15) / 15 * 255
    for i, name in enumerate(CIRCLES):
        t, h, a = circle(name); q = np.stack([t, h, np.zeros((128, 128)), a], -1); y, x = 256 + i // 4 * 128, i % 4 * 128; S[y:y + 128, x:x + 128] = np.round(np.clip(q, 0, 1) * 15) / 15 * 255
    return S


def cell(name):
    """Where a sprite is on the sheet: (u, v of its bottom left corner, wide and high, frames), 0 to 1, rows counted from the bottom as the game does."""
    if name[0] == 'O':                                  # O + a circle's name
        i = CIRCLES.index(name[1:]); return i % 4 / 4, 1 - (256 + (i // 4 + 1) * 128) / 512, .25, 1
    c, r, n = AT[name]; return c / 16, 1 - (r + 1) / 16, 1 / 16, n


def write(root):
    from PIL import Image
    p = os.path.join(root, 'Assets', 'WizardsVRC', 'Textures', 'Hub', 'Sprites.png'); Image.fromarray(sheet(), 'RGBA').save(p); return p
