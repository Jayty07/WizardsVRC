"""Hand-painted looking PlayStation textures, worked out a texel at a time from where each texel lies on the model.

Every paint starts from one colour and a "how light" number: open sky or a crease (ambient occlusion), a worn light edge, a
soft top light, blotches of brushwork, all in a handful of steps. Shadows lean purple and lights lean warm, as the PS1's
bright platformers painted theirs. What makes cloth cloth or wood wood is laid over that.
"""
import math

import numpy as np

SHADOW = np.array([0.13, 0.05, 0.22])
WARM = np.array([1.0, 0.95, 0.72])


def C(*a):
    if len(a) == 1 and isinstance(a[0], str):
        h = a[0].lstrip('#')
        return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
    return np.array(a[0] if len(a) == 1 else a, float)[:3]


def mix(a, b, t):
    t = np.asarray(t, float)
    if t.ndim:
        t = t[:, None]
    return np.asarray(a) + (np.asarray(b) - np.asarray(a)) * t


def _hash(ix, iy, iz):
    n = (ix.astype(np.int64) * 374761393 + iy.astype(np.int64) * 668265263 + iz.astype(np.int64) * 2147483647) & 0xffffffff
    n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff
    return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def noise(P, freq, seed=0.0):
    """Smooth noise 0..1 at 'freq' (a number or one per axis) bumps a metre."""
    q = np.asarray(P, float) * freq + 31.7 + seed * 17.13
    if q.ndim == 1:
        q = np.stack([q, q * 0, q * 0], 1)
    i = np.floor(q).astype(np.int64); f = q - i; f = f * f * (3 - 2 * f)
    x, y, z = i.T
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out = out + w * _hash(x + dx, y + dy, z + dz)
    return out


def cell(a, b=0, c=0):
    """A steady random 0..1 for each whole-number cell."""
    a = np.floor(np.asarray(a, float)).astype(np.int64)
    z = np.zeros_like(a)
    return _hash(a, np.floor(np.asarray(b, float)).astype(np.int64) + z, np.floor(np.asarray(c, float)).astype(np.int64) + z)


def ss(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ramp(col, x):
    """The colour at lightness x: -1 deep shade, 0 itself, 1 full light."""
    col = np.asarray(col, float)
    if col.ndim == 1:
        col = np.broadcast_to(col, (len(x), 3))
    d = np.clip(-x, 0, 1.2)[:, None]
    l = np.clip(x, 0, 1.2)[:, None]
    lum = col @ np.array([0.3, 0.59, 0.11])
    dark = col * 0.24 + SHADOW * (0.25 + 0.55 * lum)[:, None]
    lite = 1 - (1 - col) * (1 - 0.62 * WARM)
    lite = np.maximum(lite, col)
    return col + (dark - col) * np.minimum(d, 1.0) + (lite - col) * np.minimum(l, 1.0) * 0.85


class Texels:
    """What a paint is given: P where, N which way, st along and round its part, ao open sky 0..1, edge worn edges -1..1,
    face the flat facing, fid the face's number; and rgb / glow to fill."""

    def __init__(self, **k):
        self.__dict__.update(k)

    def take(self, m):
        return Texels(**{k: v[m] for k, v in self.__dict__.items()})


def light(t, brush=0.2, freq=9.0, edge=0.55, top=0.12, ao=1.25, steps=0.11, seed=0.0, grad=None):
    x = (t.ao - 0.80) * ao + np.clip(t.edge, -0.7, 1) * edge + t.N[:, 1] * top
    x += (noise(t.P, freq, seed) - 0.5) * brush * 1.6 + (noise(t.P, freq * 2.7, seed + 3) - 0.5) * brush * 0.7
    if grad is not None:
        x += grad
    if steps:
        x = np.round(x / steps + (noise(t.P, freq * 5, seed + 9) - 0.5) * 0.5) * steps
    return x


def _band(st, lo, hi):
    return (st >= lo) & (st <= hi)


# ------------------------------------------------------------------ kinds of paint: (texels, spec) -> rgb, glow

def p_plain(t, s):
    return ramp(s['color'], light(t, s.get('brush', 0.2), s.get('freq', 9.0), s.get('edge', 0.55)))


def p_skin(t, s):
    x = light(t, 0.13, 7.0, 0.25, 0.14, 1.15)
    c = np.broadcast_to(s['color'], (len(x), 3)).copy()
    if 'belly' in s:
        k = ss(0.15, 0.55, s.get('front', -1) * t.N[:, 2] + (noise(t.P, 10) - 0.5) * 0.35 - 0.15 * t.N[:, 1])
        c = mix(c, s['belly'], k)
    if 'spots' in s:
        k = noise(t.P, s.get('spotfreq', 16.0), 5) > 0.68
        c = mix(c, s['spots'], np.where(k & (t.N[:, 2] * s.get('front', -1) < 0.45), 0.75, 0))
    if 'stripes' in s:
        k = np.sin((t.P[:, 1] * 1.0 + 0.25 * noise(t.P, 8)) * s.get('stripefreq', 60.0)) > 0.45
        c = mix(c, s['stripes'], np.where(k & (t.N[:, 2] * s.get('front', -1) < 0.3), 0.7, 0))
    return ramp(c, x)


def p_scales(t, s):
    """Overlapping scales, or a lizard's pebbled hide."""
    f = s.get('freq', 26.0)
    if s.get('axis') == 2:          # (a body that lies along z, its head at +z)
        v = -t.P[:, 2] * f; u = np.arctan2(t.N[:, 0], t.N[:, 1]) * 0.16 * f + 0.5 * (np.floor(v) % 2)
    else:
        u = np.arctan2(t.N[:, 0], t.N[:, 2]) * 0.16 * f + 0.5 * (np.floor(t.P[:, 1] * f) % 2)
        v = t.P[:, 1] * f
    fu, fv = u - np.floor(u) - 0.5, v - np.floor(v)
    arc = fv - (1 - np.sqrt(np.clip(1 - 4 * fu * fu, 0, 1))) * 0.45
    x = light(t, 0.14, 8.0, 0.3) + np.where(arc < 0.12, -0.2, 0.05) + (cell(u, v) - 0.5) * 0.16
    c = np.broadcast_to(s['color'], (len(x), 3)).copy()
    if 'belly' in s:
        k = ss(0.25, 0.6, s.get('front', -1) * t.N[:, 2] + (noise(t.P, 9) - 0.5) * 0.3)
        c = mix(c, s['belly'], k)
        x = np.where(k > 0.5, x + np.where(fv < 0.2, -0.14, 0.03), x)
    if 'spots' in s:
        c = mix(c, s['spots'], np.where((noise(t.P, s.get('spotfreq', 12.0), 5) > 0.66) & (s.get('front', -1) * t.N[:, 2] < 0.4), 0.8, 0))
    return ramp(c, x)


def p_fur(t, s):
    f = s.get('freq', 40.0)
    st = noise(t.P, (f, f * 0.22, f), 2)
    x = light(t, 0.12, 8.0, 0.35) + (st - 0.5) * 0.75
    c = np.broadcast_to(s['color'], (len(x), 3)).copy()
    if 'belly' in s:
        c = mix(c, s['belly'], ss(0.2, 0.6, s.get('front', -1) * t.N[:, 2] + (st - 0.5) * 0.5))
    if 'patch' in s:
        c = mix(c, s['patch'], (noise(t.P, s.get('patchfreq', 5.0), 8) > 0.6) * 1.0)
    return ramp(c, x)


def p_hair(t, s):
    f = s.get('strands', 9.0)
    st = noise(np.stack([t.st[:, 0] * f, t.st[:, 1] * 1.6, t.fid * 0.0], 1), 1.6, 4)
    x = light(t, 0.1, 8.0, 0.5, 0.2) + (st - 0.5) * 0.9
    c = np.broadcast_to(s['color'], (len(x), 3)).copy()
    if 'color2' in s:
        c = mix(c, s['color2'], (noise(np.stack([t.st[:, 0] * 3.0, t.st[:, 1] * 0.7, t.st[:, 0] * 0], 1), 1.5, 7) > 0.5) * 1.0)
    return ramp(c, x)


def p_cloth(t, s):
    """Cloth with folds and trimmed hems. trims: [(t0, t1, colour), ...] along the part; motif near the hem."""
    x = light(t, s.get('brush', 0.17), 8.0, s.get('edge', 0.4))
    folds = s.get('folds', 0)
    along = t.st[:, 1]
    if folds:
        deep = s.get('fold', 0.34) * (ss(0.0, 1.0, along) if s.get('fold_from', 1) else 1 - ss(0.0, 1.0, along))
        w = np.sin(t.st[:, 0] * math.tau * folds + 1.3 * np.sin(along * 3.0) + 2.0 * noise(t.P, 3.0))
        x = x + np.where(w > 0.35, 0.5, np.where(w < -0.45, -0.8, 0.0)) * deep
    c = np.broadcast_to(s['color'], (len(x), 3)).copy()
    if 'fade' in s:      # another colour towards one end
        c = mix(c, s['fade'], ss(s.get('fade0', 0.4), s.get('fade1', 1.0), along if not s.get('fade_flip') else 1 - along))
    if 'stripes' in s:
        k = np.floor(t.st[:, 0] * s.get('stripe_n', 10)) % 2 == 0 if s.get('stripe_way', 'up') == 'up' else np.floor(along * s.get('stripe_n', 8)) % 2 == 0
        c = np.where(k[:, None], C(s['stripes']), c)
    if 'check' in s:
        n = s.get('check_n', 12)
        k = (np.floor(t.st[:, 0] * n) + np.floor(along * n * s.get('check_h', 0.6))) % 2 == 0
        c = np.where(k[:, None], C(s['check']), c)
    motif = s.get('motif')
    if motif:
        mc = C(s.get('motif_color', (0.95, 0.76, 0.3)))
        a, b = s.get('motif_at', (0.7, 0.9)) if motif != 'stars' else (0, 1)
        n = s.get('motif_n', 8)
        u, v = t.st[:, 0] * n, (along - a) / max(1e-6, b - a)
        fu = u - np.floor(u) - 0.5
        inside = (v > 0) & (v < 1)
        if motif == 'zigzag':
            on = inside & (np.abs(v - (0.2 + 1.2 * np.abs(fu))) < 0.17)
        elif motif == 'diamonds':
            on = inside & (np.abs(fu) * 2 + np.abs(v - 0.5) * 2 < 0.7)
        elif motif == 'waves':
            on = inside & (np.abs(v - 0.5 - 0.28 * np.sin(u * math.tau)) < 0.16)
        elif motif == 'dots':
            on = inside & ((fu * 2) ** 2 + ((v - 0.5) * 2) ** 2 < 0.35)
        elif motif == 'leaves':
            on = inside & (np.abs(fu) < 0.33 * np.sin(np.clip(v, 0, 1) * math.pi)) & (np.abs(fu) > 0.045)
        else:            # stars scattered over it all
            g = s.get('motif_size', 0.13)
            q = t.P / g
            cx, cy = np.floor(q[:, 0] + q[:, 2] * 0.6), np.floor(q[:, 1])
            ox, oy = q[:, 0] + q[:, 2] * 0.6 - cx - 0.3 - 0.4 * cell(cx, cy, 1), q[:, 1] - cy - 0.3 - 0.4 * cell(cx, cy, 2)
            r = 0.10 + 0.14 * cell(cx, cy, 4)
            on = (np.sqrt(np.abs(ox)) + np.sqrt(np.abs(oy)) < np.sqrt(r) * 1.35) & (cell(cx, cy, 3) > 0.35)
        c = np.where(on[:, None], mc, c)
        x = np.where(on, np.maximum(x, -0.1) + 0.05, x)
    for a, b, tc in s.get('trims', ()):
        on = _band(along, a, b)
        rim = _band(along, a - 0.012, a) | _band(along, b, b + 0.012)
        c = np.where(on[:, None], C(tc), c)
        x = np.where(on, np.maximum(x, -0.55) + 0.08, np.where(rim, x - 0.45, x))
    if 'seam' in s:      # a trim down the front: (centre of s, half width, colour)
        m, hw, tc = s['seam']
        d = np.abs((t.st[:, 0] - m + 0.5) % 1.0 - 0.5)
        c = np.where((d < hw)[:, None], C(tc), c)
        x = np.where(d < hw, np.maximum(x, -0.4) + 0.05, np.where(d < hw + 0.015, x - 0.4, x))
    if s.get('patches'):
        k = noise(t.P, 6.0, 12) > 0.7
        c = np.where(k[:, None], mix(c, (0.75, 0.6, 0.4), 0.45), c)
    return ramp(c, x)


def p_leather(t, s):
    x = light(t, 0.26, 10.0, 0.75) + np.where(noise(t.P, 34.0, 4) > 0.7, -0.14, 0)
    if s.get('stitch'):
        k = (np.abs(t.st[:, 0] - 0.5) > 0.42) & ((t.st[:, 1] * s['stitch']) % 1 < 0.5)
        return np.where(k[:, None], ramp((0.85, 0.7, 0.45), x), ramp(s['color'], x))
    return ramp(s['color'], x)


def _axis(s, default=1):
    return {'x': 0, 'y': 1, 'z': 2}.get(s.get('grain'), default)


def p_wood(t, s):
    """Planks: grain along an axis ('x', 'y', 'z') or along the part ('t'); planks: how many across a metre."""
    if s.get('grain') == 't':
        along, across = t.st[:, 1] * s.get('len', 1.0), t.st[:, 0] * s.get('round', 0.8)
    else:
        a = _axis(s)
        o = [k for k in range(3) if k != a]
        n = np.abs(t.face)
        along = t.P[:, a]
        across = np.where(n[:, o[0]] > n[:, o[1]], t.P[:, o[1]], t.P[:, o[0]])
    n = s.get('planks', 0)
    x = light(t, 0.12, 7.0, 0.8, 0.12)
    pid = 0
    if n:
        u = across * n + 0.37
        pid = np.floor(u)
        fu = u - pid
        gap = np.minimum(fu, 1 - fu) / n
        x = x + np.where(gap < s.get('gap', 0.011), -0.75, np.where(gap < s.get('gap', 0.011) * 2.4, 0.18, 0)) + (cell(pid, 0, 5) - 0.5) * 0.34
    g = noise(np.stack([along * min(1.2, s.get('gf', 1.2)), across * 9.0, pid * 7.3 + along * 0], 1), 1.0, 6)          # (broad long streaks: a grain finer than the texels is only noise)
    ring = np.abs((across * 3.6 + 0.5 * g + pid * 0.37) % 1 - 0.5)
    x = x + np.where(g > 0.60, 0.15, np.where(g < 0.38, -0.15, 0)) + np.where(ring < 0.05, -0.17, 0)
    c = np.broadcast_to(s['color'], (len(x), 3)).copy()
    if 'moss' in s:
        c = np.where(((noise(t.P, 6.0, 15) > 0.6) & (t.N[:, 1] > 0.1))[:, None], C(s['moss']), c)
    if 'band' in s:      # painted bands along the part: [(t0, t1, colour)]
        for a, b, tc in s['band']:
            c = np.where(_band(t.st[:, 1], a, b)[:, None], C(tc), c)
    return ramp(c, x)


def p_metal(t, s):
    """Beaten metal: a hard light band and a dark one from which way it faces, worn edges, scratches, rivets, rust."""
    h = t.N[:, 1] * 0.75 + t.N[:, 0] * 0.35 - t.N[:, 2] * 0.3
    x = light(t, 0.14, 8.0, 0.95, 0.0, 1.2)
    x = x + np.where(h > 0.55, 0.32, np.where(h > 0.25, 0.1, np.where(h < -0.5, -0.32, np.where(h < -0.1, -0.12, 0))))
    x = x + np.where(np.abs(noise(t.P, (18.0, 60.0, 18.0), 8) - 0.5) < 0.02, 0.2, 0)
    c = np.broadcast_to(s['color'], (len(x), 3)).copy()
    if 'rust' in s:
        k = noise(t.P, 7.0, 9) * 0.7 + noise(t.P, 22.0, 10) * 0.3 + (0.8 - t.ao) * 0.5
        c = np.where((k > s.get('rust_at', 0.6))[:, None], C(s['rust']), c)
        x = np.where(k > s.get('rust_at', 0.6), x * 0.6 - 0.08, x)
    if 'rivets' in s:    # along the part's length: (how many round, [t, ...])
        n, rows = s['rivets']
        for r in rows:
            u = t.st[:, 0] * n
            d = np.hypot((u - np.floor(u) - 0.5) / n * 1.6, (t.st[:, 1] - r))
            x = np.where(d < 0.028, 0.45, np.where(d < 0.05, x - 0.35, x))
    if 'panel' in s:
        k = s['panel']
        d = np.minimum(*(np.abs((q * f) % 1 - 0.5) for q, f in ((t.st[:, 0], k[0]), (t.st[:, 1], k[1]))))
        x = np.where(d < 0.035, x - 0.5, x)
    for a, b, tc in s.get('trims', ()):
        on = _band(t.st[:, 1], a, b)
        c = np.where(on[:, None], C(tc), c)
    return ramp(c, x)


def p_stone(t, s):
    x = light(t, 0.38, 6.5, 0.7, 0.18) + (noise(t.P, 17.0, 3) - 0.5) * 0.35
    crack = np.abs(noise(t.P, s.get('crack', 4.2), 11) - 0.5) + np.abs(noise(t.P, 13.0, 12) - 0.5) * 0.18
    x = np.where(crack < 0.022, x - 0.55, np.where(crack < 0.045, x + 0.12, x))
    c = np.broadcast_to(s['color'], (len(x), 3)).copy()
    if 'moss' in s:
        k = noise(t.P, 5.5, 15) * 0.6 + noise(t.P, 17.0, 16) * 0.2 + t.N[:, 1] * 0.35
        c = np.where((k > 0.56)[:, None], C(s['moss']), c)
    if 'veins' in s:
        k = np.abs(noise(t.P, 7.0, 21) - 0.5) < 0.035
        c = np.where(k[:, None], C(s['veins']), c); x = np.where(k, x + 0.3, x)
    return ramp(c, x)


def p_masonry(t, s):
    """Courses of stones or bricks laid in the world: size (long, high) in metres."""
    bw, bh = s.get('size', (0.5, 0.25))
    n = np.abs(t.face)
    if s.get('round'):       # courses round a tower: s round it, 'round' stones a course
        u, v = t.st[:, 0] * s['round'], t.P[:, 1] / bh
    else:
        u = np.where(n[:, 0] > n[:, 2], t.P[:, 2], t.P[:, 0]) / bw
        v = np.where(n[:, 1] > 0.75, t.P[:, 2], t.P[:, 1]) / bh
    row = np.floor(v)
    u = u + 0.5 * (row % 2) + 0.13 * cell(row, 3)
    col = np.floor(u)
    fu, fv = u - col, v - row
    du, dv = np.minimum(fu, 1 - fu) * bw, np.minimum(fv, 1 - fv) * bh
    g = np.minimum(du, dv)
    gap = s.get('gap', 0.022)
    x = light(t, 0.2, 7.0, 0.6, 0.12) + (cell(col, row, 2) - 0.5) * 0.45 + (noise(t.P, 15.0, 3) - 0.5) * 0.3
    x = np.where(g < gap, -0.8, np.where((g < gap * 2.4) & ((fv > 0.6) | (fu < 0.4)), x + 0.22, x))
    c = np.broadcast_to(s['color'], (len(x), 3)).copy()
    if 'color2' in s:
        c = np.where((cell(col, row, 7) > 0.68)[:, None], C(s['color2']), c)
    if 'moss' in s:
        c = np.where((noise(t.P, 3.0, 15) * 0.7 + noise(t.P, 12.0, 16) * 0.3 > 0.62)[:, None], C(s['moss']), c)
    return ramp(c, x)


def p_tiles(t, s):
    """Roof tiles or shingles running down a slope: size (wide, long)."""
    bw, bh = s.get('size', (0.35, 0.4))
    if s.get('round'):
        u, v = t.st[:, 0] * s['round'], t.st[:, 1] * s.get('rows', 8)
    elif s.get('st'):
        u, v = t.st[:, 0] * s['st'][0], t.st[:, 1] * s['st'][1]
    else:
        n = np.abs(t.face)
        u = np.where(n[:, 0] > n[:, 2], t.P[:, 2], t.P[:, 0]) / bw
        v = t.P[:, 1] / bh / 0.75
    row = np.floor(v); u = u + 0.5 * (row % 2); col = np.floor(u)
    fu, fv = u - col - 0.5, v - row
    cut = fv - (1 - np.sqrt(np.clip(1 - (2 * fu) ** 2, 0, 1))) * 0.35 if s.get('scallop', True) else fv
    x = light(t, 0.16, 6.0, 0.5, 0.1) + (cell(col, row, 2) - 0.5) * 0.5
    x = np.where((cut < 0.1) | (np.abs(fu) > 0.455), x - 0.75, np.where(cut < 0.3, x + 0.2, x))
    c = np.broadcast_to(s['color'], (len(x), 3)).copy()
    if 'color2' in s:
        c = np.where((cell(col, row, 7) > 0.72)[:, None], C(s['color2']), c)
    return ramp(c, x)


def p_leaf(t, s):
    """A leaf or petal: a light rib up the middle, veins off it, paler at the tip."""
    u, v = t.st[:, 0] - 0.5, t.st[:, 1]
    x = light(t, 0.16, 12.0, 0.35, 0.25) + (v - 0.45) * s.get('tip', 0.55)
    x = np.where(np.abs(u) < 0.045, x + 0.3, x)
    if s.get('veins', True):
        x = np.where((np.abs(((v - np.abs(u) * 1.1) * 6) % 1 - 0.5) < 0.09), x + s.get('vein', 0.12), x)
    c = np.broadcast_to(s['color'], (len(x), 3)).copy()
    if 'color2' in s:
        c = mix(c, s['color2'], ss(s.get('c0', 0.45), s.get('c1', 1.0), v))
    return ramp(c, x)


def p_foliage(t, s):
    """A mass of leaves: a few broad clumps of light and dark, light at the top and dark underneath."""
    f = min(5.0, s.get('freq', 11.0) * 0.45)
    a, b = noise(t.P, f, 2), noise(t.P, f * 2.0, 5)
    x = light(t, 0.05, 4.0, 0.25, 0.36, 1.0, steps=0) + np.where(a > 0.60, 0.20, np.where(a < 0.38, -0.22, 0)) + np.where(b > 0.68, 0.10, np.where(b < 0.32, -0.08, 0))
    x = np.round(x / 0.13) * 0.13
    c = np.broadcast_to(s['color'], (len(x), 3)).copy()
    if 'color2' in s:
        c = np.where((x + (noise(t.P, f * 0.7, 9) - 0.5) * 0.8 > (s.get('c2_at', 0.66) - 0.66) + 0.14)[:, None], mix(c, C(s['color2']), 0.8), c)
    if 'blooms' in s:
        k = noise(t.P, min(9.0, s.get('bloomfreq', 19.0)), 13) > s.get('bloom_at', 0.76)
        c = np.where(k[:, None], C(s['blooms']), c); x = np.where(k, 0.2, x)
    return ramp(c, x)


def p_leaves(t, s):
    """Leafage, a leaf at a time: they lie over one another like tiles, each with a rib, a lit tip and a dark rim, and where
    there's none it's dark behind. size: how long a leaf is (metres); wide: its width to its length; stray: how far they turn
    out of the plumb; blooms, bloom_at: some of them are flowers."""
    L = s.get('size', 0.17); h = L * 0.5; w = h * s.get('wide', 0.62); g = L * s.get('gap', 0.52); P, N = t.P, t.N; n = len(P)
    up = np.array([0.0, 1.0, 0.0]) - N * N[:, 1:2]; k = np.linalg.norm(up, axis=1)
    flat = np.array([0.8, 0.0, 0.6]) - N * (N @ np.array([0.8, 0.0, 0.6]))[:, None]
    up = np.where((k < 0.25)[:, None], flat, up); up /= np.maximum(np.linalg.norm(up, axis=1), 1e-6)[:, None]; side = np.cross(N, up)
    q = P / g + 31.7; i0 = np.floor(q).astype(np.int64); best = np.full(n, -1e9); hue = np.zeros(n); rim = np.ones(n); along = np.zeros(n); rib = np.ones(n); is_ = np.zeros(n, bool); bl = np.zeros(n)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = i0 + (dx, dy, dz); r = [_hash(c[:, 0] + 7 * m, c[:, 1] - 5 * m, c[:, 2] + 3 * m) for m in range(1, 7)]
                at = (c + 0.12 + 0.76 * np.stack(r[:3], 1) - 31.7) * g; o = P - at; deep = np.einsum('ij,ij->i', o, N) / (g * 0.75)
                a, b = np.einsum('ij,ij->i', o, side), np.einsum('ij,ij->i', o, up); f = (r[3] - 0.5) * s.get('stray', 1.5); ca, sa = np.cos(f), np.sin(f); a, b = a * ca + b * sa, b * ca - a * sa
                sz = (0.80 + 0.35 * r[4]) * np.sqrt(np.clip(1 - 0.5 * deep ** 2, 0.2, 1)); u = b / (h * sz); width = w * sz * np.sqrt(np.clip(1 - u * u, 0, 1)) * (1 + 0.40 * u)
                on = (np.abs(deep) < 1) & (np.abs(u) < 1) & (np.abs(a) < width); rank = at[:, 1] * N[:, 1].clip(0, 1) * 0 + np.einsum('ij,ij->i', at, up) + 0.45 * L * r[5]
                up_ = on & (rank > best); best = np.where(up_, rank, best); hue = np.where(up_, r[4], hue); bl = np.where(up_, r[5], bl); along = np.where(up_, u, along); rim = np.where(up_, np.abs(a) / np.maximum(width, 1e-6), rim); rib = np.where(up_, np.abs(a) / w, rib); is_ |= up_
    broad = noise(P, s.get('clump', 2.4) * 0.8, 4) - 0.5            # (a few broad tones, bright on top and dark underneath, and the leaves only just drawn on them: at 30 to 50 texels a metre more is only noise)
    x = light(t, 0.05, 3.0, 0.2, 0.34, 1.0, steps=0) + broad * 0.55 + np.where(is_, (hue - 0.5) * 0.16 - along * 0.15 - np.where((rim > 0.76) | (along < -0.86), 0.13, 0), -0.34)
    x = np.round(x / 0.16) * 0.16; c = np.broadcast_to(s['color'], (n, 3)).copy()
    if 'color2' in s:
        c = np.where((x + broad * 0.6 > 0.06)[:, None], mix(c, C(s['color2']), 0.75), c)
    if 'blooms' in s:
        k = is_ & (bl > s.get('bloom_at', 0.80)); c = np.where(k[:, None], C(s['blooms']), c); x = np.where(k, np.maximum(x, 0) + 0.1, x)
    return ramp(c, x)


def p_gem(t, s):
    """Cut crystal: every facet its own brightness, a glint, a glow of its own."""
    k = cell(t.fid * 1.0, 3, 1)
    x = (k - 0.42) * 1.5 + t.N[:, 1] * 0.25 + np.clip(t.edge, 0, 1) * 0.8 + (t.st[:, 1] - 0.5) * 0.3
    t.glow[:] = s.get('glow', 0.55) * np.clip(0.75 + x * 0.4, 0.2, 1)
    return ramp(s['color'], np.round(x / 0.14) * 0.14)


def p_glow(t, s):
    """Fire, lamplight, magic: bright in the middle."""
    x = (noise(t.P, s.get('freq', 9.0), 2) - 0.5) * 0.7 + np.clip(t.edge, -1, 0) * 0.2
    c = mix(s['color'], s.get('hot', C(1, 0.96, 0.75)), ss(0.35, 1.0, t.ao * 0.4 + noise(t.P, 5.0, 4) * 0.8 - 0.1))
    if 'cool' in s:
        c = mix(c, s['cool'], ss(0.45, 1.0, t.st[:, 1]))
    t.glow[:] = s.get('glow', 1.0)
    return ramp(c, x)


def p_glass(t, s):
    d = (t.P[:, 0] + t.P[:, 1] * 1.3 + t.P[:, 2]) * s.get('glint', 5.0)
    x = light(t, 0.1, 6.0, 0.6) + np.where((d % 1) < 0.16, 0.6, np.where((d % 1) < 0.24, 0.3, 0))
    t.glow[:] = s.get('glow', 0.0)
    return ramp(s['color'], x)


def p_paper(t, s):
    x = light(t, 0.16, 9.0, 0.35)
    n = s.get('lines', 0)
    if n:
        v = t.st[:, 1] * n
        on = ((v % 1) < 0.42) & (np.abs(t.st[:, 0] - 0.5) < 0.38 - 0.18 * cell(v, 4)) & (noise(t.P, 70.0, 2) > 0.34) & (t.st[:, 1] > 0.1) & (t.st[:, 1] < 0.92)
        x = np.where(on, -0.7, x)
    return ramp(s['color'], x)


def p_rope(t, s):
    u = t.st[:, 0] + t.st[:, 1] * s.get('turns', 14.0)
    k = (u * 2) % 1
    return ramp(s['color'], light(t, 0.14, 12.0, 0.2) + np.where(k < 0.25, -0.55, np.where(k > 0.6, 0.2, 0)))


def p_straw(t, s):
    a = _axis(s)
    sc = np.full(3, 42.0); sc[a] = 4.0
    x = light(t, 0.12, 8.0, 0.45) + (noise(t.P, sc, 2) - 0.5) * 1.25
    return ramp(s['color'], x)


def p_wicker(t, s):
    n, m = s.get('weave', (14, 8))
    u, v = t.st[:, 0] * n, t.st[:, 1] * m
    k = (np.floor(u) + np.floor(v)) % 2
    fu, fv = u % 1, v % 1
    x = light(t, 0.12, 9.0, 0.4) + np.where(k == 0, 0.16, -0.12) + np.where((fv < 0.16) | ((k == 0) & (fu < 0.12)), -0.5, 0)
    return ramp(s['color'], x)


def p_mushroom(t, s):
    x = light(t, 0.16, 9.0, 0.3, 0.28)
    c = np.broadcast_to(s['color'], (len(x), 3)).copy()
    f = s.get('dots', 9.0)
    g = np.floor(np.stack([t.P[:, 0], t.P[:, 2]], 1) * f + 0.5)
    r = np.hypot(t.P[:, 0] * f - g[:, 0] + (cell(g[:, 0], g[:, 1]) - 0.5) * 0.4, t.P[:, 2] * f - g[:, 1] + (cell(g[:, 1], g[:, 0]) - 0.5) * 0.4)
    k = (r < 0.17 + 0.16 * cell(g[:, 0], g[:, 1], 3)) & (t.N[:, 1] > 0.05)
    c = np.where(k[:, None], C(s.get('dot', (0.98, 0.95, 0.85))), c)
    under = t.N[:, 1] < -0.2
    ang = np.arctan2(t.P[:, 0], t.P[:, 2]) * 11
    c = np.where(under[:, None], C(s.get('gills', (0.9, 0.8, 0.65))), c)
    x = np.where(under, x + 0.35 + np.where(np.sin(ang) > 0.3, -0.35, 0.05), x)
    t.glow[:] = s.get('glow', 0.0)
    return ramp(c, x)


def p_shell(t, s):
    """A tortoise's plates, a crab's back."""
    f = s.get('freq', 7.0)
    q = t.P * f
    best = np.full(len(q), 9.0); second = np.full(len(q), 9.0); who = np.zeros(len(q))
    base = np.floor(q)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                g = base + (dx, dy, dz)
                p = g + 0.5 + (np.stack([cell(*g.T), cell(*(g + 7).T), cell(*(g + 13).T)], 1) - 0.5) * 0.7
                d = np.linalg.norm(q - p, axis=1)
                near = d < best
                second = np.where(near, best, np.minimum(second, d)); who = np.where(near, cell(*(g + 3).T), who); best = np.where(near, d, best)
    x = light(t, 0.16, 7.0, 0.4) + np.where(second - best < 0.12, -0.75, np.where(second - best < 0.24, 0.24, 0)) + (who - 0.5) * 0.35
    return ramp(s['color'], x)


# ------------------------------------------------------------------ finer work, for things made to be seen close to
_STAMPS = {}


def stamp(name, u, v, frame=0):
    """How much of a little picture (psxkit/sprites.py) covers u, v (-1 to 1 across it, v up)."""
    k = (name, frame)
    if k not in _STAMPS:
        from . import sprites
        _STAMPS[k] = np.clip(sprites.draw(name, frame, sprites.AT[name][2])[2], 0, 1)
    a = _STAMPS[k]; n = len(a); x = np.floor((np.asarray(u) + 1) / 2 * n).astype(int); y = np.floor((1 - np.asarray(v)) / 2 * n).astype(int); on = (x >= 0) & (x < n) & (y >= 0) & (y < n)
    return np.where(on, a[np.clip(y, 0, n - 1), np.clip(x, 0, n - 1)], 0.0)


def flatwise(t):
    """Each texel's place on the flat it lies in: metres across and up, whichever way its face looks."""
    n = np.abs(t.face); x = np.where((n[:, 0] > n[:, 1]) & (n[:, 0] >= n[:, 2]), t.P[:, 2], t.P[:, 0]); y = np.where((n[:, 1] >= n[:, 0]) & (n[:, 1] >= n[:, 2]), t.P[:, 2], t.P[:, 1]); return x, y


def pattern(t, s, x, c):
    """What's woven into cloth or painted on a pot: motif = a sprite's name, or stripes, checks, tartan, diamonds, dots, scallops, waves, quilt, vines."""
    m = s.get('motif')
    if not m:
        return x, c
    mc, size = C(s.get('motif_color', (.95, .78, .35))), s.get('motif_size', .14); u, v = flatwise(t); a, b = (t.st[:, 0] * s['around'], t.P[:, 1] / size) if 'around' in s else (u / size, v / size); w = np.zeros(len(x))
    if m == 'stripes':
        w = ((a * 1.0) % 1 < s.get('motif_w', .42)) * 1.0; e = np.abs((a % 1) - s.get('motif_w', .42)) < .05; x = np.where(e, x - .12, x)
    elif m == 'bands':
        w = ((b * 1.0) % 1 < s.get('motif_w', .42)) * 1.0
    elif m == 'checks':
        w = ((np.floor(a) + np.floor(b)) % 2 == 0) * 1.0
    elif m == 'tartan':
        p, q = a % 1, b % 1; w = np.clip((p < .36) * .5 + (q < .36) * .5, 0, 1); thin = (np.abs(p - .68) < .05) | (np.abs(q - .68) < .05); c = np.where(thin[:, None], C(s.get('motif2', (1, .92, .7))), c); w = np.where(thin, 0, w)
    elif m == 'diamonds':
        p, q = (a + b) % 1, (a - b) % 1; w = ((p < .5) == (q < .5)) * 1.0; line = (np.minimum(np.abs(p - .5), np.minimum(p, 1 - p)) < .035) | (np.minimum(np.abs(q - .5), np.minimum(q, 1 - q)) < .035); x = np.where(line, x - .25, x)
    elif m == 'dots':
        row = np.floor(b); fu, fv = (a + .5 * (row % 2)) % 1 - .5, b - row - .5; w = (np.hypot(fu, fv) < s.get('motif_w', .22)) * 1.0
    elif m == 'scallops':
        row = np.floor(b); fu, fv = (a + .5 * (row % 2)) % 1 - .5, b - row; d = fv + np.sqrt(np.clip(.25 - fu * fu, 0, 1)) * 0 ; r = np.hypot(fu, fv - .0); w = ((r > .38) & (r < .52)) * 1.0; x = np.where(r < .38, x + (.5 - r) * .3, x)
    elif m == 'waves':
        w = (np.abs((b + .22 * np.sin(a * math.tau)) % 1 - .5) < s.get('motif_w', .14)) * 1.0
    elif m == 'quilt':
        i, j = np.floor(a), np.floor(b); fu, fv = a - i, b - j; cols = np.array([C(q) for q in s['patches']]); k = np.floor(cell(i, j, 3) * len(cols)).astype(int) % len(cols); c = cols[k]; kind = np.floor(cell(i, j, 8) * 5)
        w = np.where(kind == 0, (np.hypot(fu - .5, fv - .5) < .2), np.where(kind == 1, ((fu * 4) % 1 < .4), np.where(kind == 2, (np.abs(fu - .5) + np.abs(fv - .5) < .3), np.where(kind == 3, ((np.floor(fu * 4) + np.floor(fv * 4)) % 2 == 0), False)))) * .55
        g = np.minimum(np.minimum(fu, 1 - fu), np.minimum(fv, 1 - fv)); x = np.where(g < .045, x - .42, np.where((g < .13) & (g > .075) & (((fu + fv) * 11) % 1 < .55), x + .5, x))
    elif m == 'vines':
        k = b + .20 * np.sin(a * math.tau); r = np.abs(k % 1 - .5); leaf = ((a * 4) % 1 < .55) & (r < .26 * np.sin(((a * 4) % 1) / .55 * math.pi)); w = ((r < .045) | leaf) * 1.0
    else:                               # little pictures, set out like bricks, each turned its own way if they may
        row = np.floor(b); q = a + .5 * (row % 2); col = np.floor(q); fu, fv = (q - col - .5) * 2 / s.get('motif_w', .62), (b - row - .5) * 2 / s.get('motif_w', .62)
        if s.get('motif_turn'):
            r = cell(col, row, 6) * math.tau; fu, fv = fu * np.cos(r) + fv * np.sin(r), fv * np.cos(r) - fu * np.sin(r)
        w = stamp(m, fu, fv, s.get('motif_frame', 0))
    up = s.get('motif_when')            # (only where the cloth looks up, or only on the sides)
    if up is not None:
        w = np.where((t.N[:, 1] > .35) == bool(up), w, 0)
    return np.where(w > .4, x + s.get('motif_lift', .05), x), mix(c, mc, np.clip(w, 0, 1) * s.get('motif_strong', 1.0))


def trimmed(t, s, x, c):
    """Bands of another colour along the part, each with a dark line either side: hems, braid, painted rims."""
    along = t.st[:, 1]
    for a, b, tc in s.get('trims', ()):
        on = _band(along, a, b); rim = _band(along, a - .014, a) | _band(along, b, b + .014); c = np.where(on[:, None], C(tc), c); x = np.where(on, np.maximum(x, -.5) + .1, np.where(rim, x - .4, x))
    return x, c


def p_velvet(t, s):
    """Upholstery: plush that's dark in the folds and pale where it's rubbed; pulled in at its buttons (tufts: [(x, y, z), ...]), stitched along its seams."""
    x = light(t, .13, 6.0, .34, .20, 1.35, .07) + .10 * (noise(t.P, (9., 30., 9.), 4) - .5)
    c = np.broadcast_to(s['color'], (len(x), 3)).copy()
    if 'fade' in s:
        c = mix(c, s['fade'], ss(s.get('fade0', 0.), s.get('fade1', 1.), t.st[:, 1]))
    x, c = pattern(t, s, x, c); x, c = trimmed(t, s, x, c)
    for q in s.get('tufts', ()):
        d = t.P - np.array(q[:3], float); r = np.linalg.norm(d, axis=1); w = q[3] if len(q) > 3 else .10; a = np.arctan2(d[:, 1], d[:, 0] + d[:, 2]); x = x - .62 * np.clip(1 - r / (w * .55), 0, 1) - .24 * np.clip(1 - r / (w * 1.7), 0, 1) * (np.cos(a * 4) > .55) + .16 * np.clip(1 - np.abs(r - w) / (w * .5), 0, 1)
    return ramp(c, np.round(x / .09) * .09)


def p_oak(t, s):
    """Furniture wood: long grain with a lazy wave in it, a knot here and there, dark in the corners and rubbed pale along its edges. grain: x, y, z or t (along the part)."""
    if s.get('grain') == 't':
        along, across = t.st[:, 1] * s.get('len', 1.0), t.st[:, 0] * s.get('round', .5)
    else:
        a = _axis(s); o = [k for k in range(3) if k != a]; n = np.abs(t.face); along = t.P[:, a]; across = np.where(n[:, o[0]] > n[:, o[1]], t.P[:, o[1]], t.P[:, o[0]])
    x = light(t, .10, 5.0, .85, .14, 1.35, .07); c = np.broadcast_to(s['color'], (len(x), 3)).copy(); pid = np.zeros(len(x)); n = s.get('planks', 0)
    if n:
        u = across * n + .37; pid = np.floor(u); f = u - pid; g = np.minimum(f, 1 - f) / n; x = x + np.where(g < .010, -.8, np.where(g < .026, .16, 0)) + (cell(pid, 0, 5) - .5) * .30
        ends = (along * s.get('board', .9) + cell(pid, 4) * 7) % 1; x = np.where(ends < .012, x - .7, x)
    wave = .030 * np.sin(along * 7.0 + pid * 2.1) + .018 * noise(np.stack([along * 3, across * 6, pid], 1), 1., 3); kx, ky = np.floor(along * 1.7 + pid * .37), np.floor(across * 5.); has = cell(kx, ky, 11) > .82; dx, dy = (along * 1.7 + pid * .37 - kx - .5) / 1.7, (across * 5. - ky - .5) / 5.; r = np.hypot(dx * .45, dy); ring = np.where(has, np.exp(-(r / .045) ** 2) * .055, 0)
    y = across + wave + ring * np.sign(dy); g = noise(np.stack([along * .9, y * 9.0, pid * 5.3], 1), 1., 6); line = np.abs((y * 3.4 + .5 * g + pid * .37) % 1 - .5)         # (broad long streaks and a dark line or two: at 30 to 50 texels a metre a fine grain is only noise)
    x = x + np.where(g > .60, .13, np.where(g < .38, -.13, 0)) + np.where(line < .045, -.20, 0) + np.where(has & (r < .026), -.42, 0); c = mix(c, c * np.array([1.08, .94, .80]), np.clip(noise(np.stack([along * .7, across * 3.5, pid * 3.], 1), 1., 9) * 1.4 - .4, 0, 1))
    x, c = trimmed(t, s, x, c)
    return ramp(c, np.round(x / .08) * .08)


def p_glaze(t, s):
    """Glazed pottery: smooth, a bright patch of sky on its shoulder, its pattern under the glaze, a darker foot."""
    x = light(t, .07, 4.0, .30, .22, 1.2, .05); c = np.broadcast_to(s['color'], (len(x), 3)).copy(); x, c = pattern(t, s, x, c); x, c = trimmed(t, s, x, c)
    k = t.N @ np.array([-.45, .72, .53]); x = x + np.where(k > .965, .75, np.where(k > .90, .28, 0)) - .20 * np.clip(-t.N[:, 1], 0, 1)
    return ramp(c, x)


def p_knit(t, s):
    """Knitting: rows of little Vs."""
    n, r = s.get('stitch', .028), s.get('row', .024); u, v = flatwise(t); a = u / n; f = a - np.floor(a) - .5; b = (v + np.abs(f) * n * .9) / r; g = b - np.floor(b); x = light(t, .10, 6., .3, .18) + np.where(g < .24, -.34, .06) + np.where(np.abs(f) < .07, -.22, 0) - np.where(np.abs(f) > .43, .22, 0); c = np.broadcast_to(s['color'], (len(x), 3)).copy()
    k = s.get('bands')
    if k:
        j = np.floor(b / s.get('band', 5)).astype(int); c = np.array([C(q) for q in k])[j % len(k)]
    x, c = pattern(t, s, x, c); return ramp(c, x)


def p_gilt(t, s):
    """Gold leaf on carving: warm shade in the hollows, a hard bright line along what sticks out."""
    h = t.N @ np.array([-.38, .80, .46]); x = light(t, .10, 7., 1.05, 0., 1.4, .08) + np.where(h > .82, .55, np.where(h > .45, .18, np.where(h < -.45, -.42, np.where(h < -.05, -.16, 0)))); c = np.broadcast_to(s['color'], (len(x), 3)).copy(); c = mix(c, C(s.get('deep', (.72, .34, .10))), np.clip(-x * .9, 0, .8)); x, c = trimmed(t, s, x, c); return ramp(c, x)


def p_marble(t, s):
    """Polished stone: clouds in it, a few long veins, a sheen on what looks up."""
    q = noise(t.P, 2.6, 3); v1 = np.abs(noise(t.P + .25 * q[:, None], s.get('vein', 3.4), 11) - .5); x = light(t, .12, 5., .8, .22, 1.2, .06) + (q - .5) * .28; c = mix(np.broadcast_to(s['color'], (len(x), 3)), s.get('cloud', (.80, .72, .86)), np.clip(noise(t.P, 5., 5) * 1.6 - .6, 0, 1) * .5); k = v1 < s.get('width', .018); c = np.where(k[:, None], C(s.get('veins', (.62, .52, .70))), c); x = np.where(k, x - .12, x); x, c = pattern(t, s, x, c); x, c = trimmed(t, s, x, c); return ramp(c, x)


KINDS = {k[2:]: v for k, v in globals().items() if k.startswith('p_')}


def paint(t, mats, names):
    """Fills t.rgb and t.glow, a paint at a time."""
    for i, n in enumerate(names):
        m = t.mat == i
        if not m.any():
            continue
        s = mats[n]
        sub = t.take(m)
        t.rgb[m] = KINDS[s['kind']](sub, s)
        t.glow[m] = sub.glow
