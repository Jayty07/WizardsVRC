"""Floors with ups and downs: pits, terraces, stairs, lofts, for a room of any hub.

A Floor is a list of patches, each a shape on the plan at a height; where two overlap the later one wins. build() turns that into a model
(tops, risers with a lip along the edge, stairs, lofts on posts, balustrades) and y(x, z) says how high the floor is, so that a layout can
stand its furniture on it. Places are the room's own metres: x along the front wall, z into the room."""
import math

import numpy as np

from psxkit.sculpt import bend


def disc(x, z, r, n=16, phase=.5):
    return [(x + r * math.cos(math.tau * (k + phase) / n), z + r * math.sin(math.tau * (k + phase) / n)) for k in range(n)]


def rect(x0, x1, z0, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def sector(x, z, r0, r1, a0, a1, n=8):
    """Part of a ring: angles in degrees, 0 = +z, 90 = +x."""
    A = np.radians(np.linspace(a0, a1, n + 1)); return [(x + r1 * math.sin(a), z + r1 * math.cos(a)) for a in A] + [(x + r0 * math.sin(a), z + r0 * math.cos(a)) for a in A[::-1]]


def inside(poly, x, z):
    c, n = False, len(poly)
    for i in range(n):
        (x0, z0), (x1, z1) = poly[i], poly[i - 1]
        if (z0 > z) != (z1 > z) and x < (x1 - x0) * (z - z0) / (z1 - z0) + x0:
            c = not c
    return c


class Floor:
    def __init__(self, outline, top='tfloor', side='tside'):
        self.outline, self.P, self.D, self.R, self.F, self.C, self.ramps, self.walls = [tuple(p) for p in outline], [], [], [], [], [], [], []
        self.top, self.side, self.rim, self.base, self.holes = top, side, False, True, []         # rim: it stands on open ground, so its outside edge needs a face too; base: it has a ground of its own (not only lofts); holes: right through that

    def __repr__(self):
        return repr((self.rim, self.outline, self.P, self.D, self.R, self.F, self.C, self.walls))

    # ---- what it's made of
    def area(self, h, poly, top=None, side=None):
        self.P.append((h, [tuple(p) for p in poly], top or self.top, side or self.side)); return self

    def stair(self, a, b, w, h0, h1, top='tstep', side=None, rise=.24):
        """Steps in the floor, w wide, from a (at h0) to b (at h1): a solid flight, a smooth ramp laid over it to walk on."""
        a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d); d /= l; n = np.array([-d[1], d[0]]) * w / 2; m = max(1, int(round(abs(h1 - h0) / rise)))
        for k in range(m):
            p, q = a + d * l * k / m, a + d * l * (k + 1) / m; self.area(h0 + (h1 - h0) * (k + 1) / m if h1 > h0 else h0 + (h1 - h0) * k / m, [p - n, q - n, q + n, p + n], top, side)
        self.ramps.append((a, b, w, h0, h1)); return self

    def deck(self, y, poly, thick=.28, top='tdeck', under='twood', side='twood', holes=()):
        """A loft: a floor with a room under it."""
        self.D.append((y, [tuple(p) for p in poly], thick, top, under, side, [[tuple(p) for p in q] for q in holes])); return self

    def flight(self, a, b, w, y0, y1, top='tstep', side='twood', rail=(1, 1), rise=.24):
        """Open stairs between two heights, on strings, a handrail on the sides asked for (left, right of the way up)."""
        self.F.append((tuple(a), tuple(b), w, y0, y1, top, side, tuple(rail), rise)); self.ramps.append((np.array(a, float), np.array(b, float), w, y0, y1)); return self

    def rail(self, pts, y, h=.95, kind='wood', gap=.42):
        """A balustrade along a line of (x, z)."""
        self.R.append((tuple(tuple(p) for p in pts), y, h, kind, gap)); return self

    def post(self, x, z, y0, y1, w=.26, m='twood'):
        self.C.append((x, z, y0, y1, w, m)); return self

    def wall(self, a, b, y, h, t=.18, m='tpaper', cap='twood'):
        """A partition, or half a one."""
        self.walls.append((tuple(a), tuple(b), y, h, t, m, cap)); return self

    # ---- asking it things
    def y(self, x, z):
        for h, poly, *_ in reversed(self.P):
            if inside(poly, x, z):
                return h
        return 0.0

    def patch(self, x, z):
        for p in reversed(self.P):
            if inside(p[1], x, z):
                return p
        return (0.0, None, self.top, self.side)

    def boxes(self):
        """The ramps as boxes: (middle, size, turn), to go in front of the player's feet and not the eye."""
        out = []
        for a, b, w, y0, y1 in self.ramps:
            d = b - a; l = float(np.linalg.norm(d)); yaw = math.degrees(math.atan2(d[0], d[1])); r = y1 - y0; L = math.hypot(l, r); pitch = -math.degrees(math.atan2(r, l)); m = (a + b) / 2; up = np.array([-(d[0] / l) * r / L, l / L, -(d[1] / l) * r / L])
            out.append((np.array([m[0], (y0 + y1) / 2 + .06, m[1]]) - up * .1, (w, .2, L), (pitch, yaw, 0)))
        return out

    # ---- as a model
    def build(self, s, cut=3.0, lip=.09):
        import bpy  # noqa: F401 (mathutils comes with it)
        from mathutils import Vector
        from mathutils.geometry import delaunay_2d_cdt
        V, E = [], []

        def loop(poly):
            i = len(V); V.extend(Vector(p) for p in poly); E.extend((i + k, i + (k + 1) % len(poly)) for k in range(len(poly)))
        loop(self.outline); [loop(p[1]) for p in self.P]; [loop(h) for h in self.holes]; O = np.array(self.outline); lo, hi = O.min(0), O.max(0)
        for k in range(2 if self.base else 0):
            for c in np.arange(math.ceil(lo[k] / cut + .02) * cut, hi[k] - .05, cut):
                a, b = [0, 0], [0, 0]; a[k] = b[k] = c + .013; a[1 - k], b[1 - k] = lo[1 - k] - .01, hi[1 - k] + .01; i = len(V); V.extend([Vector(a), Vector(b)]); E.append((i, i + 1))
        v, _, T, *_ = delaunay_2d_cdt(V, E, [], 0, 1e-4); v = [(q[0], q[1]) for q in v]; H, tops, edge = {}, {}, {}
        for t, f in enumerate(T if self.base else []):
            c = (sum(v[i][0] for i in f) / 3, sum(v[i][1] for i in f) / 3); a = (v[f[1]][0] - v[f[0]][0]) * (v[f[2]][1] - v[f[0]][1]) - (v[f[2]][0] - v[f[0]][0]) * (v[f[1]][1] - v[f[0]][1])
            if abs(a) < 1e-7 or not inside(self.outline, *c) or any(inside(h, *c) for h in self.holes):
                continue
            H[t] = self.patch(*c); f = f if a < 0 else f[::-1]          # (x, z on the plan: clockwise is face up)
            vs, fs = tops.setdefault(H[t][2], ([], [])); i = len(vs); vs.extend((v[j][0], H[t][0], v[j][1]) for j in f); fs.append((i, i + 1, i + 2))
            for j in range(3):
                edge.setdefault(tuple(sorted((f[j], f[(j + 1) % 3]))), []).append((t, f[j], f[(j + 1) % 3]))
        for m, (vs, fs) in tops.items():
            s.mesh(np.array(vs), fs, m, orient=False)
        E, at = [], {}
        for q in edge.values():
            (t, a, b), h1 = q[0], 0.0
            if len(q) == 2:
                h1 = H[q[1][0]][0]
            h0 = H[t][0]
            if abs(h0 - h1) < 1e-4 or len(q) == 1 and h0 > 0 and not self.rim:
                continue
            if h0 < h1:                                                 # look at it from the high side
                (a, b), h0, h1, mat = (b, a), h1, h0, H[q[1][0]][3] if len(q) == 2 else self.side
            else:
                mat = H[t][3]
            n = np.array([v[a][1] - v[b][1], v[b][0] - v[a][0]]); n = n / (np.linalg.norm(n) + 1e-9); E.append((a, b, h0, h1, mat, n))
            if h0 - h1 > lip + .03:
                [at.setdefault((c, round(h0, 3)), []).append(n) for c in (a, b)]
        for a, b, h0, h1, mat, n in E:
            (x0, z0), (x1, z1) = v[a], v[b]; s.mesh(np.array([(x0, h1, z0), (x0, h0, z0), (x1, h0, z1), (x1, h1, z1)]), [(3, 2, 1, 0)], mat, orient=False)          # (the whole height: behind the lip as well)
            if h0 - h1 > lip + .03:
                y, o = h0 - lip, []
                for c in (a, b):                                        # its lip, standing out over the step below, and meeting its neighbour's round a corner
                    m = [q for q in at[c, round(h0, 3)] if q @ n < .999]; o.append((n + m[0]) / (1 + n @ m[0]) * .035 if len(m) == 1 and m[0] @ n > -.5 else n * .035)
                P = [(x0 + o[0][0], y, z0 + o[0][1]), (x0 + o[0][0], h0 + .004, z0 + o[0][1]), (x1 + o[1][0], h0 + .004, z1 + o[1][1]), (x1 + o[1][0], y, z1 + o[1][1])]
                s.mesh(np.array(P + [(x0, h0 + .004, z0), (x1, h0 + .004, z1), (x0, y, z0), (x1, y, z1)]), [(3, 2, 1, 0), (2, 5, 4, 1), (7, 3, 0, 6)], 'ttrim', orient=False)
        for y, poly, th, top, under, side, holes in self.D:             # lofts
            if under == 'twood' and th > .2:                            # (one you walk under: boards on joists)
                under = 'tdeck'; self.joists(s, y - th, poly, holes)
            V, E = [], []; loop(poly); [loop(q) for q in holes]; v, _, T, *_ = delaunay_2d_cdt(V, E, [], 0, 1e-4); v = [(q[0], q[1]) for q in v]
            for f in T:
                c = (sum(v[i][0] for i in f) / 3, sum(v[i][1] for i in f) / 3); a = (v[f[1]][0] - v[f[0]][0]) * (v[f[2]][1] - v[f[0]][1]) - (v[f[2]][0] - v[f[0]][0]) * (v[f[1]][1] - v[f[0]][1])
                if abs(a) < 1e-7 or not inside(poly, *c) or any(inside(q, *c) for q in holes):
                    continue
                f = f if a < 0 else f[::-1]; s.mesh(np.array([(v[j][0], y, v[j][1]) for j in f]), [(0, 1, 2)], top, orient=False); s.mesh(np.array([(v[j][0], y - th, v[j][1]) for j in f]), [(2, 1, 0)], under, orient=False)
            for ring, q in [(poly, 1)] + [(h, -1) for h in holes]:
                area = sum(ring[k - 1][0] * ring[k][1] - ring[k][0] * ring[k - 1][1] for k in range(len(ring))); R = ring if (area > 0) == (q > 0) else ring[::-1]
                for (x0, z0), (x1, z1) in zip(R, R[1:] + R[:1]):
                    s.mesh(np.array([(x0, y - th, z0), (x0, y, z0), (x1, y, z1), (x1, y - th, z1)]), [(0, 1, 2, 3)], side, orient=False)
        for a, b, w, y0, y1, top, side, rail, rise in self.F:           # open stairs
            a, b = np.array(a), np.array(b); d = b - a; l = np.linalg.norm(d); d = d / l; m = max(2, int(round((y1 - y0) / rise))); yaw = math.degrees(math.atan2(d[0], d[1])); n = np.array([d[1], -d[0]])
            for k in range(m):
                c = a + d * l * (k + .5) / m; s.box((c[0], y0 + (y1 - y0) * (k + 1) / m - .04, c[1]), (w, .08, l / m + .07), top, rot=(0, yaw, 0))
            for q, on in ((-1, rail[0]), (1, rail[1])):
                p0, p1 = a + n * q * (w / 2 - .02), b + n * q * (w / 2 - .02); pitch = -math.degrees(math.atan2(y1 - y0, l)); c = (p0 + p1) / 2; s.box((c[0], (y0 + y1) / 2 - .06, c[1]), (.09, .34, math.hypot(l, y1 - y0) + .1), side, rot=(pitch, yaw, 0))
                if on:
                    self.balustrade(s, [tuple(p0), tuple(p1)], y0 + .1, .92, 'wood', .5, y1 + .1)
        for pts, y, h, kind, gap in self.R:
            self.balustrade(s, pts, y, h, kind, gap)
        for x, z, y0, y1, w, m in self.C:
            s.box((x, (y0 + y1) / 2, z), (w, y1 - y0, w), m); s.box((x, y0 + .12, z), (w + .12, .24, w + .12), m); s.box((x, y1 - .12, z), (w + .16, .24, w + .16), m)
        for a, b, y, h, t, m, cap in self.walls:
            a, b = np.array(a), np.array(b); d = b - a; l = float(np.linalg.norm(d)); yaw = math.degrees(math.atan2(d[0], d[1])); c = (a + b) / 2; s.box((c[0], y + h / 2, c[1]), (t, h, l), m, rot=(0, yaw, 0))
            if cap:
                s.box((c[0], y + h + .04, c[1]), (t + .12, .09, l + .12), cap, rot=(0, yaw, 0)); s.box((c[0], y + .10, c[1]), (t + .08, .20, l + .04), cap, rot=(0, yaw, 0))

    def joists(self, s, y, ring, holes=(), deep=.17, wide=.12, gap=.94):
        """What holds a loft up, seen from the room under it (its boards' underside is at y): a beam along its every edge, joists from one to the other the short way."""
        loops = [np.array(r, float) for r in [ring] + list(holes)]; lo, hi = loops[0].min(0), loops[0].max(0); k = 0 if hi[0] - lo[0] > hi[1] - lo[1] else 1
        on = lambda p: inside(ring, *p) and not any(inside(h, *p) for h in holes)

        def bar(p, q, w, h):
            d = (q - p) / np.linalg.norm(q - p); n = np.array([d[1], -d[0]]) * w / 2; P = np.array([(c[0] + e * n[0], y - (h if f else -.003), c[1] + e * n[1]) for c in (p, q) for e, f in ((-1, 0), (-1, 1), (1, 1), (1, 0))])
            for f, want in (((0, 1, 5, 4), (-n[0], 0, -n[1])), ((1, 2, 6, 5), (0, -1, 0)), ((2, 3, 7, 6), (n[0], 0, n[1])), ((0, 1, 2, 3), (-d[0], 0, -d[1])), ((4, 5, 6, 7), (d[0], 0, d[1]))):
                v = P[list(f)]; o = np.cross(v[1] - v[0], v[2] - v[0]) @ np.array(want) >= 0; s.mesh(v, [(0, 1, 2, 3) if o else (3, 2, 1, 0)], 'twood', orient=False)
        for c in np.arange(lo[k] + gap * .62, hi[k] - .3, gap):
            t = sorted(a[1 - k] + (b[1 - k] - a[1 - k]) * (c - a[k]) / (b[k] - a[k]) for r in loops for a, b in zip(r, np.roll(r, -1, 0)) if (a[k] > c) != (b[k] > c))
            for t0, t1 in zip(t[::2], t[1::2]):
                if t1 - t0 > .7:
                    p, q = np.zeros(2), np.zeros(2); p[k] = q[k] = c; p[1 - k], q[1 - k] = t0 + .06, t1 - .06; bar(p, q, wide, deep)
        n = 0
        for r in loops:
            for a, b in zip(r, np.roll(r, -1, 0)):
                l = np.linalg.norm(b - a)
                if l < .9:
                    continue
                d = (b - a) / l; m = np.array([d[1], -d[0]]); m = m if on((a + b) / 2 + m * .1) else -m; bar(a + d * .05 + m * .20, b - d * .05 + m * .20, .17, .20 + .011 * (n % 3)); n += 1

    def balustrade(self, s, pts, y, h, kind, gap, y1=None):
        top, bar, ball = {'wood': ('twood', 'twood', 'gold'), 'gold': ('gold', 'gold', 'gold'), 'iron': ('iron', 'iron', 'gold'), 'stone': ('ttrim', 'ttrim', 'ttrim')}[kind]; P = np.array(pts, float); acc = 0; tot = sum(np.linalg.norm(b - a) for a, b in zip(P, P[1:])); y1 = y if y1 is None else y1
        for a, b in zip(P, P[1:]):
            l = np.linalg.norm(b - a); f = lambda u, e=0.0: (a[0] + (b[0] - a[0]) * u, y + (y1 - y) * (acc + l * u) / tot + e, a[1] + (b[1] - a[1]) * u); n = max(1, int(round(l / gap)))
            s.tube([f(0, h), f(1, h)], .055, top, n=5); s.tube([f(0, .12), f(1, .12)], .035, bar, n=4)
            for k in range(1, n):
                s.tube([f(k / n, .12), f(k / n, h)], .024 if kind != 'stone' else .06, bar, n=4)
            for u in (0, 1):
                s.tube([f(u, -.02), f(u, h + .10)], .065, top, n=5); s.blob(f(u, h + .17), .085, ball, n=6, k=4)
            acc += l
