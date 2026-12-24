"""Ground in terraces with cliffs between them, and walls with holes cut in them, for any hub.

A Land is a list of patches on the plan, each at a height and with a surface; where two overlap the later one wins. It is cut into
triangles once, so that the parts it's modelled in (a hub draws only what it can see) meet exactly. The cliffs are laid down in beds,
shelf over hollow, the way a river leaves them; they never lean out over their own top edge or start short of their foot, so there's
nothing to see through. Places are the hub's own metres: x east, z north, y up."""
import math

import numpy as np

from floors import inside


# ------------------------------------------------------------------ a little noise, the same wherever it's asked from
def _h(x, y, z, s):
    n = (int(x) * 374761393 + int(y) * 668265263 + int(z) * 2147483647 + s * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.0


def noise(x, y=0.0, z=0.0, seed=0):
    """Smooth noise, 0..1, one lump a metre."""
    fx, fy, fz = math.floor(x), math.floor(y), math.floor(z); u, v, w = x - fx, y - fy, z - fz; u, v, w = (q * q * (3 - 2 * q) for q in (u, v, w)); o = 0.0
    for i in (0, 1):
        for j in (0, 1):
            for k in (0, 1):
                o += (u if i else 1 - u) * (v if j else 1 - v) * (w if k else 1 - w) * _h(fx + i, fy + j, fz + k, seed)
    return o


def fine(poly, step, closed=True):
    """The same outline with no side longer than step."""
    out, n = [], len(poly)
    for i in range(n if closed else n - 1):
        a, b = np.array(poly[i], float), np.array(poly[(i + 1) % n], float); m = max(1, math.ceil(np.linalg.norm(b - a) / step - 1e-6)); out += [tuple(a + (b - a) * k / m) for k in range(m)]
    return out if closed else out + [tuple(poly[-1])]


def rough(line, amp, step=3.0, seed=0, ends=True):
    """A line of (x, z) broken up as rock breaks: in steps of about 'step', each knocked up to amp off it (its ends stay put)."""
    P = fine(line, step, closed=False); out = []
    for i, (x, z) in enumerate(P):
        k = 0 if ends and i in (0, len(P) - 1) else amp; out.append((x + k * (2 * noise(x * .31, z * .31, 0, seed) - 1), z + k * (2 * noise(x * .31, z * .31, 7, seed + 1) - 1)))
    return out


# ------------------------------------------------------------------ walls with holes in them
def cdt(polys, holes, cuts=(3.0, 3.0), keep=None):
    """Triangles (as three (u, v) each, anticlockwise) of the first outline less the holes, no side much longer than the cuts."""
    import bpy  # noqa: F401 (mathutils comes with it)
    from mathutils import Vector
    from mathutils.geometry import delaunay_2d_cdt
    V, E = [], []

    def loop(p):
        i = len(V); V.extend(Vector(q) for q in p); E.extend((i + k, i + (k + 1) % len(p)) for k in range(len(p)))
    [loop(p) for p in polys]; [loop(p) for p in holes]; O = np.array(polys[0], float); lo, hi = O.min(0), O.max(0)
    for k in range(2):
        if cuts[k]:
            for c in np.arange(math.ceil(lo[k] / cuts[k] + .02) * cuts[k], hi[k] - .05, cuts[k]):
                a, b = [0, 0], [0, 0]; a[k] = b[k] = c + .013; a[1 - k], b[1 - k] = lo[1 - k] - .01, hi[1 - k] + .01; i = len(V); V.extend([Vector(a), Vector(b)]); E.append((i, i + 1))
    v, _, T, *_ = delaunay_2d_cdt(V, E, [], 0, 1e-4); v = [(q[0], q[1]) for q in v]; out = []
    for f in T:
        c = (sum(v[i][0] for i in f) / 3, sum(v[i][1] for i in f) / 3); a = (v[f[1]][0] - v[f[0]][0]) * (v[f[2]][1] - v[f[0]][1]) - (v[f[2]][0] - v[f[0]][0]) * (v[f[1]][1] - v[f[0]][1])
        if abs(a) < 1e-7 or not inside(polys[0], *c) or any(inside(h, *c) for h in holes):
            continue
        out.append([v[i] for i in (f if a > 0 else f[::-1])])
    return out


def panel(s, outline, holes, to, mat, cuts=(3.0, 3.0), st=None, flip=False):
    """A flat (or, if 'to' bends it, curved) wall: outline and holes in (u, v), to(u, v) the place. It faces the side u x v points to (x x y = z); flip: the other."""
    V, F, S = [], [], []; at = {}
    for t in cdt([outline], holes, cuts):
        f = []
        for q in t:
            k = (round(q[0], 4), round(q[1], 4))
            if k not in at:
                at[k] = len(V); V.append(to(*q))
            f.append(at[k])
        F.append(tuple(f[::-1] if flip else f)); S.append([st(*q) for q in (t[::-1] if flip else t)] if st else None)
    if F:
        s.mesh(np.array(V, float), F, mat, st=S if st else None, orient=False)


def hole(u, v, w, h, arch=0.0, n=6):
    """A doorway's or window's outline: middle of its foot (u, v), w wide, h high, of which the top 'arch' metres are a curve."""
    if arch <= 0:
        return [(u - w / 2, v), (u + w / 2, v), (u + w / 2, v + h), (u - w / 2, v + h)]
    return [(u - w / 2, v), (u + w / 2, v)] + [(u + w / 2 * math.cos(math.pi * k / n), v + h - arch + arch * math.sin(math.pi * k / n)) for k in range(n + 1)]


def reveal(s, h, to, d, mat, sill=True, close=False, flip=False):
    """The inside faces of a hole through a wall (its outline anticlockwise): to(u, v, w) with w from 0 (the face u x v points to) to d behind it."""
    n = len(h)
    for i in range(n):
        a, b = h[i], h[(i + 1) % n]
        if not sill and abs(a[1] - b[1]) < 1e-6 and i == 0:
            continue
        s.mesh(np.array([to(*a, 0), to(*b, 0), to(*b, d), to(*a, d)]), [(3, 2, 1, 0) if flip else (0, 1, 2, 3)], mat, orient=False)
    if close:
        panel(s, h, [], lambda u, v: to(u, v, d), close, (0, 0), flip=flip)


# ------------------------------------------------------------------ the land
class Land:
    def __init__(self, outline, h, top, side, beds, step=3.2, cut=3.6):
        """beds: [(from this height up, how far this bed stands out, its paint)], lowest first. A height where terraces lie should have a bed that stands out 0."""
        self.P, self.beds, self.step, self.cut_at = [(h, [tuple(p) for p in outline], top, side)], beds, step, cut; self.skips, self.gone, self.calm, self._t = [], [], [], None; self.shelf = {}          # calm: (x, z, r) where the rock's cut flat (round a doorway)

    def area(self, h, poly, top=None, side=None):
        self.P.append((h, [tuple(p) for p in poly], top or self.P[0][2], side or self.P[0][3])); self._t = None; return self

    def skip(self, x0, x1, y0, y1, z0, z1, of=None):
        """No cliff wanted here: something's built against it that hides it. of: only cliffs of ground this high."""
        self.skips.append((min(x0, x1), max(x0, x1), y0, y1, min(z0, z1), max(z0, z1), of)); return self

    def bare(self, x0, x1, z0, z1):
        """No ground wanted here: something with a floor of its own stands on it."""
        self.gone.append((min(x0, x1), max(x0, x1), min(z0, z1), max(z0, z1))); return self

    def patch(self, x, z):
        for p in reversed(self.P):
            if inside(p[1], x, z):
                return p
        return None

    def y(self, x, z):
        p = self.patch(x, z); return None if p is None else p[0]

    # ---- the cliffs' own shape
    def out(self, x, y, z):
        """How far the rock stands out from its line at height y."""
        lo = None
        for h, o, _ in self.beds:
            if h > y + 1e-6:
                break
            lo = o
        if not lo:
            return 0.0
        k = min([1.0] + [min(1.0, max(0.0, (math.hypot(x - a, z - b) - r) / 3.0)) for a, b, r in self.calm]); return k * max(0.0, lo * (.35 + 1.1 * noise(x * .13, y * .06, z * .13, 3)) + .55 * (noise(x * .37, y * .5, z * .37, 5) - .42))

    def cut(self):
        """Triangles of every patch, and the edges where the height changes."""
        if self._t is not None:
            return self._t
        import bpy  # noqa: F401
        from mathutils import Vector
        from mathutils.geometry import delaunay_2d_cdt
        V, E = [], []

        def loop(p):
            i = len(V); V.extend(Vector(q) for q in p); E.extend((i + k, i + (k + 1) % len(p)) for k in range(len(p)))
        [loop(fine(p[1], self.step)) for p in self.P]; [loop([(a, e), (b, e), (b, g), (a, g)]) for a, b, e, g in self.gone]; O = np.array(self.P[0][1]); lo, hi = O.min(0), O.max(0)
        for k in range(2):
            for c in np.arange(math.ceil(lo[k] / self.cut_at + .02) * self.cut_at, hi[k] - .05, self.cut_at):
                a, b = [0, 0], [0, 0]; a[k] = b[k] = c + .013; a[1 - k], b[1 - k] = lo[1 - k] - .01, hi[1 - k] + .01; i = len(V); V.extend([Vector(a), Vector(b)]); E.append((i, i + 1))
        v, _, T, *_ = delaunay_2d_cdt(V, E, [], 0, 2e-3); v = np.array([(q[0], q[1]) for q in v]); tri, edge = [], {}
        for f in T:
            c = v[list(f)].mean(0); a = (v[f[1]][0] - v[f[0]][0]) * (v[f[2]][1] - v[f[0]][1]) - (v[f[2]][0] - v[f[0]][0]) * (v[f[1]][1] - v[f[0]][1])
            if abs(a) < 1e-6:
                continue
            p = self.patch(*c)
            if p is None:
                continue
            f = tuple(f) if a < 0 else tuple(f)[::-1]; t = len(tri); tri.append((f, p, c))          # (x, z on the plan: clockwise looks up)
            for j in range(3):
                edge.setdefault(tuple(sorted((f[j], f[(j + 1) % 3]))), []).append((t, f[j], f[(j + 1) % 3]))
        wall, way = [], {}
        for q in edge.values():
            if len(q) != 2 or abs(tri[q[0][0]][1][0] - tri[q[1][0]][1][0]) < 1e-4:
                continue
            q = q if tri[q[0][0]][1][0] > tri[q[1][0]][1][0] else q[::-1]; t, a, b = q[0]; n = np.array([v[a][1] - v[b][1], v[b][0] - v[a][0]]); n = n / (np.linalg.norm(n) + 1e-9)
            wall.append((a, b, tri[t][1], tri[q[1][0]][1], n)); [way.setdefault(c, []).append(n) for c in (a, b)]
        push = {}
        for c, ns in way.items():
            m = sum(ns); l = np.linalg.norm(m); m = m / l if l > .2 else ns[0]; push[c] = m * min(1.35, 1 / max(.5, min(abs(float(m @ n)) for n in ns)))
        self._t = (v, tri, wall, push); return self._t

    def lift(self, x, z, h, top):
        """Ground that isn't quite flat (the hub gives a surface a way to roll)."""
        f = self.shelf.get(top); return h + f(x, z) if f else h

    def build(self, s, x0=-1e9, x1=1e9, z0=-1e9, z1=1e9, ground=True, cliffs=True):
        """The part of it whose middle lies in this square."""
        v, tri, wall, push = self.cut(); tops = {}
        within = lambda c: x0 <= c[0] < x1 and z0 <= c[1] < z1
        if ground:
            for f, p, c in tri:
                if not within(c) or any(a <= c[0] <= b and e <= c[1] <= g for a, b, e, g in self.gone):
                    continue
                vs, fs, at = tops.setdefault(p[2], ([], [], {})); g = []
                for i in f:
                    k = (i, p[0])
                    if k not in at:
                        at[k] = len(vs); vs.append((v[i][0], self.lift(v[i][0], v[i][1], p[0], p[2]), v[i][1]))
                    g.append(at[k])
                fs.append(tuple(g))
            for m, (vs, fs, _) in tops.items():
                s.mesh(np.array(vs), fs, m, orient=False)
        if not cliffs:
            return
        out = {}
        for a, b, hi, lo, n in wall:
            if not within((v[a] + v[b]) / 2) or not hi[3]:
                continue
            foot, head = lo[0] - (.7 if lo[2] in self.shelf else 0), hi[0]; Y = [foot] + [h for h, *_ in self.beds if foot + .05 < h < head - .05] + [head]; flat = hi[3] != self.P[0][3]
            for y, y2 in zip(Y, Y[1:]):
                c = ((v[a][0] + v[b][0]) / 2, (y + y2) / 2, (v[a][1] + v[b][1]) / 2)
                if any(q[0] <= c[0] <= q[1] and q[2] <= c[1] <= q[3] and q[4] <= c[2] <= q[5] and (q[6] is None or q[6] == hi[0]) for q in self.skips):
                    continue
                mat = hi[3] if flat else self.paint(c[1]); vs, fs, at = out.setdefault(mat, ([], [], {})); g = []
                for i, h in ((a, y), (a, y2), (b, y2), (b, y)):
                    k = (i, round(h, 3))
                    if k not in at:
                        o = 0.0 if flat else self.out(v[i][0], h, v[i][1]); at[k] = len(vs); p = v[i] + push[i] * o; vs.append((p[0], h if h < head else self.lift(v[i][0], v[i][1], head, hi[2]), p[1]))
                    g.append(at[k])
                fs.append(tuple(g[::-1]))
        for m, (vs, fs, _) in out.items():
            s.mesh(np.array(vs), fs, m, orient=False)

    def paint(self, y):
        m = self.beds[0][2]
        for h, _, p in self.beds:
            if h > y:
                break
            m = p
        return m
