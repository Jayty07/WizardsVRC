"""The ground of a street (ways.py) as models: floors, kerbs, steps, the walls and cliffs between heights, bridges and what holds them up, and the
rails along every drop. All of it wears the game's own tiles, cut in squares so that what's out of sight needn't be drawn."""
import math

import numpy as np
from shapely import contains_xy
from shapely.geometry import LineString, Point, Polygon

from land import fine, noise
from ways import KERB, at, length, parts, walk, yaw

SQUARE = 44.0
TILES = ('Road', 'Gutter', 'Kerb', 'Walk', 'Step', 'Riser', 'Court', 'Lawn', 'Yard', 'Bed', 'Wall', 'Rock', 'Trim', 'Metal', 'Wood', 'Plank', 'Deck', 'Under', 'Inlay', 'Inlay2', 'Path', 'Sand', 'Snow', 'Soil', 'Glass', 'Water', 'Lava')


def mats(s, step=99.0):
    for n in TILES:
        s.paint('t' + n, 'tile', (1, 1, 1), slot='@' + n)
    s.step = step


class Cut:
    """Patches cut into triangles once, whoever asks for which part of them. deck: how thick (a floor in the air), or None (the land)."""
    def __init__(self, patches, mesh=3.2, grid=5.0, deck=None, sheer=(), plain=None, over=()):
        # sheer: floors whose walls stand straight up (something of its own goes in front of them). over: stairs and bridges, which no rock leans over. plain: rooms, {floor or stair: (its wainscot's tile or None, its wall's)}: flat, papered walls
        self.plain = plain or {}
        import bpy  # noqa: F401 (mathutils comes with it)
        from mathutils import Vector
        from mathutils.geometry import delaunay_2d_cdt
        V, E = [], []

        def loop(c):
            c = fine([tuple(q) for q in c[:-1]], mesh); i = len(V); V.extend(Vector(q) for q in c); E.extend((i + k, i + (k + 1) % len(c)) for k in range(len(c)))
        for p in patches:
            loop(p['P'].exterior.coords); [loop(r.coords) for r in p['P'].interiors]
        X = np.array([(v[0], v[1]) for v in V]); lo, hi = X.min(0), X.max(0)
        for k in range(2):
            for c in np.arange(math.ceil(lo[k] / grid + .02) * grid, hi[k] - .05, grid):
                a, b = [0, 0], [0, 0]; a[k] = b[k] = c + .013; a[1 - k], b[1 - k] = lo[1 - k] - .01, hi[1 - k] + .01; i = len(V); V.extend([Vector(a), Vector(b)]); E.append((i, i + 1))
        v, _, T, *_ = delaunay_2d_cdt(V, E, [], 0, 2e-3); self.v = v = np.array([(q[0], q[1]) for q in v]); T = np.array([t for t in T if len(t) == 3]); c = v[T].mean(1); a = (v[T[:, 1], 0] - v[T[:, 0], 0]) * (v[T[:, 2], 1] - v[T[:, 0], 1]) - (v[T[:, 2], 0] - v[T[:, 0], 0]) * (v[T[:, 1], 1] - v[T[:, 0], 1])
        own = np.full(len(T), -1)
        for i, p in enumerate(patches):
            own[contains_xy(p['P'], c[:, 0], c[:, 1])] = i
        # (a sliver along a seam belongs to neither side by its middle, and would stand up as a fin of whatever's under both: it goes with what's next to it)
        side = np.stack([np.linalg.norm(v[T[:, (j + 1) % 3]] - v[T[:, j]], axis=1) for j in range(3)], 1); long_ = side.argmax(1); thin = np.abs(a) / (side.max(1) + 1e-9) < .012; by = {}
        for t in range(len(T)):
            for j in range(3):
                by.setdefault((min(T[t][j], T[t][(j + 1) % 3]), max(T[t][j], T[t][(j + 1) % 3])), []).append(t)
        for _ in range(6):
            done = True
            for t in np.nonzero(thin)[0]:
                j = long_[t]; o = [q for q in by[(min(T[t][j], T[t][(j + 1) % 3]), max(T[t][j], T[t][(j + 1) % 3]))] if q != t]
                if o and own[o[0]] != own[t] and not (thin[o[0]] and long_[o[0]] == j and False):
                    own[t] = own[o[0]]; done = False
            if done:
                break
        ok = (np.abs(a) > 1e-7) & (own >= 0); T, c, own, a = T[ok], c[ok], own[ok], a[ok]; T[a > 0] = T[a > 0][:, ::-1]          # (on the plan, clockwise looks up)
        self.T, self.c, self.own, self.patches, self.deck = T, c, own, patches, deck; self._h = {}; edge = {}
        for t, f in enumerate(T):
            for j in range(3):
                edge.setdefault((min(f[j], f[(j + 1) % 3]), max(f[j], f[(j + 1) % 3])), []).append((t, f[j], f[(j + 1) % 3]))
        self.walls, way = [], {}
        for q in edge.values():
            if len(q) == 1:
                if deck is not None:
                    t, i, j = q[0]; n = self._n(i, j); self.walls.append((i, j, own[t], None, n)); [way.setdefault((k, own[t]), []).append(n) for k in (i, j)]
                continue
            (t0, i, j), (t1, *_) = q[0], q[1]; p0, p1 = own[t0], own[t1]
            if p0 == p1:
                continue
            d = max(self.h(i, p0) - self.h(i, p1), self.h(j, p0) - self.h(j, p1), key=abs)
            if abs(d) < .012:
                continue
            if d < 0:
                (t0, i, j), p0, p1 = q[1], p1, p0
            n = self._n(i, j); self.walls.append((i, j, p0, p1, n)); [way.setdefault((k, round(self.h(k, p0), 1)), []).append(n) for k in (i, j)] if abs(d) > .5 else None
        self.push = {}
        for k, ns in way.items():
            m = sum(ns); l = np.linalg.norm(m); m = m / l if l > .2 else ns[0]; self.push[k] = m * min(1.3, 1 / max(.55, min(abs(float(m @ n)) for n in ns)))

        self.still = {}                                     # (it doesn't lean out so far over somebody's way; two faces that share a corner agree about it there)
        for i, j, p0, p1, n in self.walls:
            for k in (i, j) if p1 is not None else ():
                q = (k, round(self.h(k, p0), 1)); self.still[q] = min(self.still.get(q, 1.0), 1.0 if self.patches[p1]['own'] in ('country', 'hill', 'pad', 'water', 'sea') else .06 if self.patches[p1]['own'] in sheer else .20 if self.patches[p1]['side'] == 'step' or self.patches[p1]['fn'] else .42)          # (least of all on a stair)
        self.room = {}                                      # (how far each corner can lean out before the faces either side of it fold over each other)
        for i, j, p0, p1, n in self.walls:
            ki, kj = (i, round(self.h(i, p0), 1)), (j, round(self.h(j, p0), 1))
            if p1 is not None and ki in self.push and kj in self.push:
                d = v[j] - v[i]; l = np.linalg.norm(d) + 1e-9; k = -float((self.push[kj] - self.push[ki]) @ d) / l; lim = .7 * l / k if k > 1e-6 else 99.0
                for q in (ki, kj):
                    self.room[q] = min(self.room.get(q, 99.0), lim)
        from shapely import distance as far_, points as at_
        for q in over:
            line = LineString(q.line); d = far_(line, at_(v)); near = d < q.w / 2 + 4.0; stair = hasattr(q, 'steps'); up, into = (.2, -.35) if stair else (1.6, .30)          # (over the edge of a stair it may, a little)
            for i, j, p0, p1, n in self.walls:
                for k in (i, j) if p1 is not None and near[i] | near[j] else ():
                    y = q.y(line.project(Point(v[k])))
                    if self.h(k, p0) > y - up and self.h(k, p1) < y + 2.4:
                        e = (k, round(self.h(k, p0), 1)); self.room[e] = min(self.room.get(e, 99.0), max(.05, float(d[k]) - q.w / 2 - into))
        ends = {}
        for i, j, p0, p1, n in self.walls:                  # (where walls of two kinds or heights meet, each needs a cheek: they lean and bulge differently)
            if p1 is not None:
                for k in (i, j):
                    d = self.h(k, p0) - self.h(k, p1); ends.setdefault(k, []).append((round(self.h(k, p0), 1), round(self.h(k, p1), 1), self.patches[p0]['side'], self.patches[p1]['own'] == 'sea', self.plain.get(self.patches[p1]['own'])) if d > .45 else ('low',))
        self.odd = {k for k, e in ends.items() if len(e) != 2 or e[0] != e[1]}; self.cheeks = {}
        from scipy.spatial import cKDTree
        lips = {}                                           # (a wall that stands near the lip of another bulges out over it: it wants an underside)
        for i, j, p0, p1, n in self.walls:
            if p1 is not None and self.h(i, p0) - self.h(i, p1) > .5:
                lips.setdefault(round(self.h(i, p0), 1), set()).update((i, j))
        self.lips = {y: cKDTree(v[sorted(k)]) for y, k in lips.items()}
        self.under = {}; cells = {}                         # (where the undersides of two walls meet in a corner they lie over each other: each slopes in a little differently)
        for i, j, p0, p1, n in self.walls:
            if p1 is not None and self.lips.get(round(self.h(i, p1), 1)) is not None:
                c = (v[i] + v[j]) / 2; y = round(self.h(i, p1), 1); q = (math.floor(c[0] / 5), math.floor(c[1] / 5)); used = {e[2] for a in (-1, 0, 1) for b in (-1, 0, 1) for e in cells.get((q[0] + a, q[1] + b, y), ()) if (e[0] - c[0]) ** 2 + (e[1] - c[1]) ** 2 < 24.9}; k = next(m for m in range(99) if m not in used); self.under[(i, j)] = k; cells.setdefault((*q, y), []).append((c[0], c[1], k))

    def _n(self, i, j):
        a, b = self.v[i], self.v[j]; n = np.array([a[1] - b[1], b[0] - a[0]]); return n / (np.linalg.norm(n) + 1e-9)

    def h(self, i, p):
        k = (i, p); y = self._h.get(k)
        if y is None:
            q = self.patches[p]; y = self._h[k] = q['fn'](*self.v[i]) if q['fn'] else q['y']
        return y

    def squares(self):
        k = np.floor(self.c / SQUARE).astype(int); tops = np.array([self.patches[p]['top'] is not None for p in self.own]); return sorted({tuple(q) for q in k[tops]})

    # ---- building a square of it
    def build(self, s, sq):
        inn = lambda c: math.floor(c[0] / SQUARE) == sq[0] and math.floor(c[1] / SQUARE) == sq[1]; k = np.floor(self.c / SQUARE).astype(int); on = np.nonzero((k == np.array(sq)).all(1))[0]; tops = {}
        for t in on:
            p = self.own[t]; m = self.patches[p]['top']
            if m is None:
                continue
            for mm, dy, turn in ((m, 0, 1), ('Under', -self.deck, -1)) if self.deck is not None else ((m, 0, 1),):
                vs, fs, ats = tops.setdefault(mm, ([], [], {})); g = []
                for i in self.T[t]:
                    y = self.h(i, p) + dy if dy == 0 else self.patches[p]['base'] + dy; q = (i, round(y, 3))
                    if q not in ats:
                        ats[q] = len(vs); vs.append((self.v[i][0], y, self.v[i][1]))
                    g.append(ats[q])
                fs.append(tuple(g[::turn]))
        for m, (vs, fs, _) in tops.items():
            s.mesh(np.array(vs), fs, 't' + m, orient=False, crease=30)
        out = {}; self.cheeks = {}
        for i, j, p0, p1, n in self.walls:
            if inn((self.v[i] + self.v[j]) / 2):
                self._wall(out, i, j, p0, p1, n)
        for (m, crease), (vs, fs, _) in out.items():
            s.mesh(np.array(vs), fs, 't' + m, orient=False, crease=crease)

    def _quad(self, out, m, P, n, crease=35, keep=None):
        """keep: its corners are in the right order already (True), or the wrong one (False); otherwise n says which way it looks."""
        vs, fs, ats = out.setdefault((m, crease), ([], [], {})); g = []
        for q in P:
            k = tuple(round(float(x), 3) for x in q)
            if k not in ats:
                ats[k] = len(vs); vs.append(k)
            if ats[k] not in g:
                g.append(ats[k])
        if len(g) < 3:
            return
        if keep is not None:
            fs.append(tuple(g if keep else g[::-1])); return
        a, b, c = (np.array(vs[g[k]]) for k in (0, 1, 2)); c = np.array(vs[g[-1]]) if np.linalg.norm(np.cross(b - a, c - a)) < 1e-7 else c; w = np.cross(b - a, c - a); fs.append(tuple(g if w[0] * n[0] + w[2] * n[1] + w[1] * (n[2] if len(n) > 2 else 0) > 0 else g[::-1]))

    def _wall(self, out, i, j, p0, p1, n):
        H = self.patches[p0]; a, b = self.v[i], self.v[j]; ha, hb = self.h(i, p0), self.h(j, p0)
        if p1 is None:                                      # a floor in the air: its edge
            base = H['base']; [self._quad(out, 'Trim', [(a[0], y0, a[1]), (a[0], y1a, a[1]), (b[0], y1b, b[1]), (b[0], y0, b[1])], n) for y0, y1a, y1b in ((base - self.deck, ha, hb),)]; return
        la, lb = self.h(i, p1), self.h(j, p1); d = max(ha - la, hb - lb); side = H['side']
        if d < .5:
            m = 'Riser' if side == 'step' or self.patches[p1]['side'] == 'step' else 'Kerb' if H['top'] in ('Kerb', 'Walk', 'Road', 'Gutter') else 'Wall'; self._quad(out, m, [(a[0], la, a[1]), (a[0], ha, a[1]), (b[0], hb, b[1]), (b[0], lb, b[1])], n); return
        pa, pb = self.push.get((i, round(ha, 1)), n), self.push.get((j, round(hb, 1)), n); low = self.patches[p1]; rock = side == 'rock' or side == 'wall' and low['own'] == 'sea' and d > 7
        if side == 'rock' and (low['own'] in self.plain or self.plain and np.linalg.norm(b - a) < .2):
            R = lambda q, w, top, foot, _s, room: self._plain(q, w, top, foot, *self.plain.get(low['own'], (None, 'Wall')), room)
        elif side == 'rock':
            R = self._rock
        elif rock:
            R = lambda *q: self._quay(*q[:4], q[5])
        else:
            R = lambda *q: self._mason(*q[:4])
        ka, kb = (i, round(ha, 1)), (j, round(hb, 1)); ra, rb = R(a, pa, ha, la, self.still.get(ka, 1.0), self.room.get(ka, 99.0)), R(b, pb, hb, lb, self.still.get(kb, 1.0), self.room.get(kb, 99.0)); near = self.lips.get(round(la, 1))
        if near is not None and near.query((a + b) / 2)[0] < 3.2:
            e = .010 + .009 * min(6, self.under.get((i, j), 0)); ra, rb = [((a[0], la - e, a[1]), ra[0][1])] + ra, [((b[0], lb - e, b[1]), rb[0][1])] + rb
        t = (b - a) / (np.linalg.norm(b - a) + 1e-9)
        for k, r, p, u in ((i, ra, a, -t), (j, rb, b, t)):
            if k in self.odd:
                w = self.push.get((k, round(ha if k == i else hb, 1)), n); had = self.cheeks.setdefault((k, float(w[0] * u[1] - w[1] * u[0]) > 0), [])
                for (q, m), (q1, _) in zip(r, r[1:]):
                    lo, hi = min(q[1], q1[1]), max(q[1], q1[1]); bare = [(lo, hi)]
                    for a0, b0 in had:                      # (three walls to a corner: two of them would shut the same side of it, so the second only does what the first didn't)
                        bare = [c for y0, y1 in bare for c in ((y0, min(y1, a0)), (max(y0, b0), y1)) if c[1] - c[0] > .012]
                    if hi - lo > 1e-6:
                        had.append((lo, hi))
                    for y0, y1 in bare:
                        c, e = (tuple(q[j] + (q1[j] - q[j]) * (y - q[1]) / (q1[1] - q[1]) for j in range(3)) for y in ((y0, y1) if q[1] <= q1[1] else (y1, y0))); math.hypot(c[0] - p[0], c[2] - p[1]) + math.hypot(e[0] - p[0], e[2] - p[1]) > .03 and self._quad(out, m, [(p[0], c[1], p[1]), c, e, (p[0], e[1], p[1])], (u[0], u[1]), 1)
        if len(ra) != len(rb):
            m = max(len(ra), len(rb)); ra, rb = ([r[min(k, len(r) - 1)] for k in range(m)] for r in (ra, rb))
        for (qa, ma), (qb, _), (qa1, _), (qb1, _) in zip(ra, rb, ra[1:], rb[1:]):
            self._quad(out, ma, [qa, qa1, qb1, qb], n, 22 if ma == 'Rock' else 35, (b[1] - a[1]) * n[0] - (b[0] - a[0]) * n[1] > 0)          # (an overhang looks down, but it's still the outside)

    @staticmethod
    def _mason(p, push, top, foot):
        """Laid stone, leaning a little into the bank it holds, on a footing that stands out."""
        d = top - foot; bat = .055; f = lambda y, o=0.0: (p[0] + push[0] * (bat * (top - y) + o), y, p[1] + push[1] * (bat * (top - y) + o)); rows = [(f(foot, .16), 'Wall'), (f(foot + .55, .16), 'Wall'), (f(foot + .62, .02), 'Wall')] if d > 1.8 else [(f(foot), 'Wall')]; y0 = foot + .62 if d > 1.8 else foot; n = max(1, round((top - y0) / 2.6)); return rows + [(f(y0 + (top - y0) * k / n), 'Wall') for k in range(1, n + 1)]

    @staticmethod
    def _plain(p, push, top, foot, dado, paper, room=99.0):
        """A room's wall: wainscot to the hip, a rail, then paper to the ceiling (or, where there's no wainscot, paper all the way)."""
        f = lambda y, o=0.0: (p[0] + push[0] * min(o, room), y, p[1] + push[1] * min(o, room)); return [(f(foot, .05), dado), (f(foot + 1.18, .05), 'Trim'), (f(foot + 1.20, .11), 'Trim'), (f(foot + 1.34, .11), 'Trim'), (f(foot + 1.36), paper), (f(top), paper)] if dado and top - foot > 2.4 else [(f(foot), paper), (f(top), paper)]

    @staticmethod
    def _bed(p, push, y, top, foot):
        k = min(1, max(0, (top - y) / 1.0)); u = (y / 2.4 + .8 * noise(p[0] * .05, p[1] * .05, 0, 9)) % 1.0; o = .15 + .95 * u ** 1.6 + 1.5 * (noise(p[0] * .11, y * .10, p[1] * .11, 3) - .3) + .5 * noise(p[0] * .33, y * .4, p[1] * .33, 5) + .05 * max(0, top - y); return max(0.0, o) * k

    @classmethod
    def _rock(cls, p, push, top, foot, calm=1.0, room=99.0):
        d = top - foot; n = max(2, min(14, round(d / (1.25 if d < 12 else 1.9)))); return [((p[0] + push[0] * o, y, p[1] + push[1] * o), 'Rock') for y in np.linspace(foot, top, n + 1) for o in (min(cls._bed(p, push, y, top, foot) * calm, room),)]

    @classmethod
    def _quay(cls, p, push, top, foot, room=99.0):
        """Laid stone on top of living rock: a street at the edge of a cliff."""
        m = top - 4.6; r = cls._rock(p, push, m, foot, 1.0, room); return [((q[0] + push[0] * .3, q[1], q[2] + push[1] * .3), t) for q, t in r] + cls._mason(p, push, top, m)[0 if False else 0:]


# ------------------------------------------------------------------ along an edge
def dense(line, step):
    return walk(line, step)


def frames(P):
    """For a line of (x, y, z): the way it runs on the plan at each point, and the way to its right."""
    P = np.array(P, float); d = np.gradient(P[:, [0, 2]], axis=0) if len(P) > 1 else np.array([[0, 1.0]]); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; return P, d, np.stack([d[:, 1], -d[:, 0]], 1)


def sweep(s, P, section, mat, closed=True, cap=True, crease=30):
    """A section, [(to the right, up)] going round it, drawn along a line of (x, y, z)."""
    P, d, r = frames(P); n = len(section); V = [(p[0] + q[0] * a, p[1] + b, p[2] + q[1] * a) for p, q in zip(P, r) for a, b in section]; m = len(P); f = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n if closed else n - 1)]
    if not closed:                                          # (nobody looks at which way round it goes when it's open, so it has to be right: outwards)
        f = [q[::-1] for q in f]
    if cap and closed:
        f += [tuple(range(n))[::-1], tuple((m - 1) * n + k for k in range(n))]
    s.mesh(np.array(V), f, mat, crease=crease, orient=closed)


def rail(s, P, style, seed=0, posts=True, ends=(True, True)):
    """A rail along a line of (x, y, z) where there's a drop (or down the side of a stair), a little in from the edge. Its own look for every street.
    ends: whether it has a post of its own at its first end (where one stretch goes on from another, the other's stands there already)."""
    P = np.array(P, float); L = length(P[:, [0, 2]])
    if L < .5:
        return
    f = RAILS[style]; f(s, P, L, seed, ends)


def along(P, L, s):
    p, d = at(P[:, [0, 2]], s); D = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P[:, [0, 2]], axis=0), axis=1))]); return np.array([p[0], np.interp(s, D, P[:, 1]), p[1]]), d


def rail_stone(s, P, L, seed, ends):
    """Town: a plinth, turned balusters and a broad rail between stone posts, some with a star on them."""
    n = max(1, round(L / 3.1)); sweep(s, P, [(-.17, .0), (-.17, .20), (.17, .20), (.17, .0)], 'tTrim', closed=False); sweep(s, P, [(-.19, .92), (-.14, 1.06), (.14, 1.06), (.19, .92)], 'tTrim')
    for k in range(n + 1):
        p, d = along(P, L, L * k / n)
        if k or ends[0]:
            with s.at(p, (0, yaw(d), 0)):
                s.rings([[(a * w, y, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, y in ((.25, -.1), (.25, .16), (.20, .24), (.20, 1.04), (.27, 1.12), (.27, 1.22), (.10, 1.40))], 'tTrim', cap0=False)
        if k == n:
            break
        m = max(2, round(L / n / .52))
        for j in range(1, m):
            q, _ = along(P, L, L * (k + j / m) / n)
            with s.at(q):
                s.lathe([(.075, .20), (.05, .30), (.095, .50), (.045, .74), (.075, .92)], 'tTrim', n=5, cap0=False, cap1=False)


def rail_rope(s, P, L, seed, ends):
    """Docks: tarred posts with a rope slung between them and another under it."""
    n = max(1, round(L / 2.7)); g = np.random.default_rng(seed); Q = [along(P, L, L * k / n)[0] for k in range(n + 1)]
    for q in Q[0 if ends[0] else 1:]:
        h = g.uniform(1.0, 1.2); s.tube([q - (0, .3, 0), q + (g.uniform(-.05, .05), h, g.uniform(-.05, .05))], [.14, .12], 'tWood', n=6); s.belt(tuple(q + (0, .86, 0)), .15, .15, .10, .035, 'tTrim', n=6)
    for a, b in zip(Q, Q[1:]):
        [s.tube([a * (1 - t) + b * t + np.array([0, y - sag * 4 * t * (1 - t), 0]) for t in np.linspace(0, 1, 6)], .038, 'tTrim', n=4) for y, sag in ((.90, .20), (.50, .14))]


def rail_iron(s, P, L, seed, ends):
    """Forges: iron uprights with spear points, two bars, a hoop here and there."""
    n = max(1, round(L / 2.4)); sweep(s, P, [(-.10, 0), (-.10, .14), (.10, .14), (.10, 0)], 'tTrim', closed=False)
    for y in (.52, 1.0):
        sweep(s, [q + (0, y, 0) for q in P], [(-.03, -.03), (-.03, .03), (.03, .03), (.03, -.03)], 'tMetal')
    for k in range(n + 1):
        p, d = along(P, L, L * k / n); (k or ends[0]) and (s.tube([p, p + (0, 1.16, 0)], [.075, .06], 'tMetal', n=5), s.gem(p + (0, 1.27, 0), .10, .30, 'tMetal', n=4))
        if k < n:
            for j in range(1, 5):
                q, _ = along(P, L, L * (k + j / 5) / n); s.tube([q + (0, .14, 0), q + (0, 1.0, 0)], .022, 'tMetal', n=3)


def rail_trellis(s, P, L, seed, ends):
    """Gardens: white posts with round caps, a rail, and laths crossed between."""
    n = max(1, round(L / 2.2)); Q = [along(P, L, L * k / n) for k in range(n + 1)]
    for p, d in Q[0 if ends[0] else 1:]:
        s.tube([p - (0, .2, 0), p + (0, 1.05, 0)], [.10, .085], 'tWood', n=6); s.blob(p + (0, 1.15, 0), .14, 'tTrim', n=6, k=4)
    for (a, _), (b, _) in zip(Q, Q[1:]):
        s.tube([a + (0, .96, 0), b + (0, .96, 0)], .06, 'tWood', n=5); s.tube([a + (0, .16, 0), b + (0, .16, 0)], .05, 'tWood', n=4); m = 3
        for k in range(m):
            u, w = k / m, (k + 1) / m; lo, hi = np.array([0, .18, 0]), np.array([0, .94, 0]); s.tube([a * (1 - u) + b * u + lo, a * (1 - w) + b * w + hi], .024, 'tTrim', n=3); s.tube([a * (1 - u) + b * u + hi, a * (1 - w) + b * w + lo], .024, 'tTrim', n=3)


def rail_branch(s, P, L, seed, ends):
    """The grove: crooked boughs pegged together with the bark still on."""
    n = max(1, round(L / 2.3)); g = np.random.default_rng(seed); Q = [along(P, L, L * k / n)[0] for k in range(n + 1)]
    for q in Q[0 if ends[0] else 1:]:
        s.tube([q - (0, .3, 0), q + (g.uniform(-.08, .08), .6, g.uniform(-.08, .08)), q + (g.uniform(-.12, .12), g.uniform(1.05, 1.3), g.uniform(-.12, .12))], [.15, .12, .08], 'tWood', n=5)
    for a, b in zip(Q, Q[1:]):
        for y in (.92, .46):
            s.tube([a + (0, y + g.uniform(-.05, .08), 0), (a + b) / 2 + (g.uniform(-.08, .08), y + g.uniform(-.10, .10), g.uniform(-.08, .08)), b + (0, y + g.uniform(-.05, .08), 0)], [.075, .06, .05], 'tWood', n=5)


def rail_merlon(s, P, L, seed, ends):
    """The keep: a breastwork, its teeth knocked about."""
    g = np.random.default_rng(seed); sweep(s, P, [(-.26, -.1), (-.26, .62), (.26, .62), (.26, -.1)], 'tWall'); sweep(s, P, [(-.33, .60), (-.33, .74), (.33, .74), (.33, .60)], 'tTrim'); n = max(1, round(L / 1.9))
    for k in range(n):
        if g.random() < .16:
            continue
        p, d = along(P, L, L * (k + .5) / n); h = g.choice([.62, .60, .56, .34]); s.box(p + (0, .72 + h / 2, 0), (.50, h, .98), 'tWall', rot=(g.uniform(-2, 2), yaw(d), g.uniform(-2, 2)), taper=(.94, .94)); s.box(p + (0, .76 + h, 0), (.60, .12, 1.08), 'tTrim', rot=(0, yaw(d), 0)) if h > .5 else None


def rail_split(s, P, L, seed, ends):
    """Dustwind: split rails through weathered posts."""
    n = max(1, round(L / 2.6)); g = np.random.default_rng(seed); Q = [along(P, L, L * k / n)[0] for k in range(n + 1)]
    for q in Q[0 if ends[0] else 1:]:
        s.box(q + (0, .52, 0), (.22, 1.45, .20), 'tWood', rot=(g.uniform(-4, 4), g.uniform(0, 90), g.uniform(-4, 4)), taper=(.8, .8))
    for a, b in zip(Q, Q[1:]):
        for y in (.96, .58, .22):
            s.tube([a + (0, y + g.uniform(-.05, .05), 0), b + (0, y + g.uniform(-.05, .05), 0)], [.075, .06], 'tPlank', n=4, phase=.5)


def rail_adobe(s, P, L, seed, ends):
    """Dustwind's old town: a low mud wall, its top worn round and stepped."""
    g = np.random.default_rng(seed); n = max(2, round(L / 1.1)); Q = [along(P, L, L * k / n)[0] for k in range(n + 1)]; h = [1.02 + .22 * ((k // 3) % 2) + g.uniform(-.05, .05) for k in range(n + 1)]; P2, d, r = frames(Q)
    s.rings([[tuple(p + (q[0] * a, b * k + (0 if b < .8 else 0), q[1] * a)) for a, b in ((-.27, -.1), (-.24, .55), (-.19, .92), (0, 1.0), (.19, .92), (.24, .55), (.27, -.1))] for p, q, k in zip(P2, r, h)], 'tWall', crease=50)


def rail_pipe(s, P, L, seed, ends):
    """Bigdig: gas pipe, elbows and flanges."""
    n = max(1, round(L / 2.6)); Q = [along(P, L, L * k / n)[0] for k in range(n + 1)]
    for q in Q[0 if ends[0] else 1:]:
        s.tube([q, q + (0, 1.08, 0)], .055, 'tMetal', n=6); s.belt(tuple(q + (0, .04, 0)), .06, .06, .08, .07, 'tTrim', n=6); s.belt(tuple(q + (0, 1.02, 0)), .06, .06, .14, .035, 'tTrim', n=6)
    for y, r in ((1.02, .055), (.55, .04)):
        s.tube([tuple(q + (0, y, 0)) for q in P], r, 'tMetal', n=5); s.tube([tuple(q + (0, .06, 0)) for q in P], .05, 'tTrim', n=4) if y > 1 else None


def rail_grate(s, P, L, seed, ends):
    """Bigdig: stamped plates bolted between posts, a warning stripe along the top."""
    n = max(1, round(L / 2.2)); Q = [along(P, L, L * k / n) for k in range(n + 1)]
    for p, d in Q[0 if ends[0] else 1:]:
        s.box(p + (0, .52, 0), (.14, 1.16, .14), 'tMetal', rot=(0, yaw(d), 0))
    for (a, d), (b, _) in zip(Q, Q[1:]):
        m = (a + b) / 2; l = math.hypot(b[0] - a[0], b[2] - a[2]); q = yaw((b[0] - a[0], b[2] - a[2])); t = -math.degrees(math.atan2(b[1] - a[1], l)); s.box(m + (0, .48, 0), (.05, .62, l - .30), 'tDeck', rot=(t, q, 0)); s.box(m + (0, 1.0, 0), (.11, .12, l), 'tTrim', rot=(t, q, 0))


RAILS = dict(stone=rail_stone, rope=rail_rope, iron=rail_iron, trellis=rail_trellis, branch=rail_branch, merlon=rail_merlon, split=rail_split, adobe=rail_adobe, pipe=rail_pipe, grate=rail_grate)


def coping(s, P, w=.46):
    """The stones along the top of a wall. The line's a hand in from the edge, the drop on its right."""
    sweep(s, P, [(-.30, .0), (-.30, .10), (.34, .10), (.34, -.20), (.20, -.20)], 'tTrim', closed=False)


# ------------------------------------------------------------------ in the air
def feet(way, q, every=9.5, clear=.9):
    """Where a bridge may put a foot down: evenly, but never on a road, a stair or in somebody's house. [(metres along, ground's height)]"""
    S = np.arange(0, q.L + .01, .5); P = np.array([at(q.line, s)[0] for s in S]); y = way.height(P[:, 0], P[:, 1]); bad = np.zeros(len(S), bool); r = q.w / 2 + clear
    for f in way.floors.values():
        if f.body == 'ground' or f.y < min(q.y(s) for s in (0, q.L / 2, q.L)):
            bad |= contains_xy(f.R.buffer(r), P[:, 0], P[:, 1])
    for g in way.flights:
        if g is not q:
            bad |= contains_xy(g.P.buffer(r), P[:, 0], P[:, 1])
    for h in way.houses_:
        bad |= contains_xy(h['P'].buffer(.3), P[:, 0], P[:, 1])
    ok = [k for k in range(len(S)) if not bad[k] and y[k] == y[k] and q.y(S[k]) - y[k] > 1.6]; n = max(1, round(q.L / every)); out = []
    for i in range(1, n):
        c = [k for k in ok if abs(S[k] - q.L * i / n) < every * .45 and (not out or S[k] - out[-1][0] > 4)]
        if c:
            k = min(c, key=lambda k: abs(S[k] - q.L * i / n)); out.append((float(S[k]), float(y[k])))
    return out


def edge_line(q, side, inset=.24, step=1.0):
    """The line of a bridge's or a stair's side as (x, y, z). side: 1 the right as you go, -1 the left."""
    out = []; m = max(1, round(q.L / step))
    for s in np.linspace(0, q.L, m + 1):
        p, d = at(q.line, s); n = np.array([d[1], -d[0]]) * side * (q.w / 2 - inset); out.append((p[0] + n[0], q.y(s), p[1] + n[1]))
    return out


def bridge(s, way, q, style):
    with s.at((0, .021, 0)):                                # (a finger's breadth over the floors it lies on at either end)
        (dict(stone=bridge_stone, timber=bridge_timber, iron=bridge_iron, rope=bridge_rope)[q.look])(s, way, q); hw = q.w / 2
        for side in (-1, 1):
            P = edge_line(q, side); rail(s, P if side > 0 else P, style, seed=int(q.L * 10) + side)


def _strip(s, q, S, y0, y1, side, mat, crease=30):
    """The upright face of a bridge's side between two heights that change along it."""
    V, f = [], []
    for k, u in enumerate(S):
        p, d = at(q.line, u); n = np.array([d[1], -d[0]]) * side * q.w / 2; V += [(p[0] + n[0], y0(u), p[1] + n[1]), (p[0] + n[0], y1(u), p[1] + n[1])]
        if k:
            a = 2 * k; f.append((a - 2, a - 1, a + 1, a) if side > 0 else (a, a + 1, a - 1, a - 2))
    s.mesh(np.array(V), f, mat, orient=False, crease=crease)


def _across(s, q, S, y, mat, up, w=None, crease=30):
    V, f = [], []; w = (w or q.w) / 2
    for k, u in enumerate(S):
        p, d = at(q.line, u); n = np.array([d[1], -d[0]]) * w; V += [(p[0] - n[0], y(u), p[1] - n[1]), (p[0] + n[0], y(u), p[1] + n[1])]
        if k:
            a = 2 * k; f.append((a - 2, a, a + 1, a - 1) if up else (a - 1, a + 1, a, a - 2))
    s.mesh(np.array(V), f, mat, orient=False, crease=crease)


def bridge_stone(s, way, q):
    """Arches of laid stone from pier to pier, a round of voussoirs over each."""
    F = [(0.0, None)] + feet(way, q, 10.5) + [(q.L, None)]; S = np.arange(0, q.L + .01, max(.6, q.L / round(q.L / 1.0))); _across(s, q, S, q.y, 'tWalk', True)
    for (a, _), (b, _) in zip(F, F[1:]):
        w0, w1 = a + (.75 if a else .2), b - (.75 if b < q.L else .2); l = w1 - w0; n = max(6, round(l / .9)); U = np.linspace(w0, w1, n + 1); lows = [y for s0, y in (F[k] for k in range(len(F))) if y is not None and s0 in (a, b)]
        P = np.array([at(q.line, u)[0] for u in U]); g = np.nan_to_num(way.height(P[:, 0], P[:, 1]), nan=-99); top = min(q.y(u) for u in U) - .62; r = min(l / 2, max(.6, top - (max(lows) + 1.4 if lows else top - l * .32))); r = min(r, l * .42 if l > 12 else l * .5); spring = top - r; I = lambda u, spring=spring, r=r, w0=w0, l=l: spring + r * math.sqrt(max(0.0, 1 - (2 * (u - w0) / l - 1) ** 2))
        for side in (-1, 1):
            _strip(s, q, U, I, q.y, side, 'tWall'); V, f = [], []
            for k, u in enumerate(U):                       # the arch's own ring of stones, standing a little out
                p, d = at(q.line, u); m = np.array([d[1], -d[0]]) * side; o = q.w / 2 + .09; t = (2 * (u - w0) / l - 1); e = .42; V += [(p[0] + m[0] * o, I(u) - .02, p[1] + m[1] * o), (p[0] + m[0] * o + d[0] * t * e * .8, I(u) + e * (1 - .55 * abs(t)) + .10, p[1] + m[1] * o + d[1] * t * e * .8)]
                if k:
                    c = 2 * k; f.append((c - 2, c - 1, c + 1, c) if side > 0 else (c, c + 1, c - 1, c - 2))
            s.mesh(np.array(V), f, 'tTrim', orient=False, crease=25)
        _across(s, q, U, I, 'tUnder', False)
        for u0, u1, y in ((0.0 if not a else a - .75, w0, spring), (w1, q.L if b == q.L else b + .75, spring)):
            [_strip(s, q, [u0, u1], lambda u, y=y: y - (0 if u0 and u1 < q.L else 3.0), q.y, side, 'tWall') for side in (-1, 1)] if u1 - u0 > .01 else None
    for a, y in F[1:-1]:                                    # piers: a foot, a shaft, a cap under the springing, a rib up the outside
        p, d = at(q.line, a); t = yaw(d); h = q.y(a)
        with s.at((p[0], 0, p[1]), (0, t, 0)):
            w = q.w / 2; s.rings([[(a_ * (w + o), yy, b_ * (.75 + o)) for a_, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for yy, o in ((y - .6, .42), (y + .5, .42), (y + .75, .12), (h - .7, .0))], 'tWall', cap0=False, cap1=False, crease=20); s.box((0, h - .55, 0), (q.w + .5, .30, 1.9), 'tTrim')
            for k in (-1, 1):
                s.rings([[(k * (w + o0), yy, -.42), (k * (w + o1), yy, 0), (k * (w + o0), yy, .42)][::k] for yy, o0, o1 in ((y - .6, .3, .95), (h - 2.2, .1, .62), (h - .7, .0, .1))], 'tWall', cap0=False, cap1=False, closed=False, crease=15)


def bridge_timber(s, way, q):
    """Planks on beams, on trestles braced crosswise."""
    F = feet(way, q, 6.5, .5); S = np.linspace(0, q.L, max(2, round(q.L / 1.1)) + 1); _across(s, q, S, q.y, 'tPlank', True); _across(s, q, S, lambda u: q.y(u) - .16, 'tUnder', False); [_strip(s, q, S, lambda u: q.y(u) - .16, q.y, side, 'tWood') for side in (-1, 1)]
    for k in (-1, 0, 1):
        P = [(at(q.line, u)[0][0] + at(q.line, u)[1][1] * k * (q.w / 2 - .35), q.y(u) - .34, at(q.line, u)[0][1] - at(q.line, u)[1][0] * k * (q.w / 2 - .35)) for u in S]; sweep(s, P, [(-.12, -.18), (-.12, .18), (.12, .18), (.12, -.18)], 'tWood')
    for a, y in F:
        p, d = at(q.line, a); h = q.y(a) - .5
        with s.at((p[0], 0, p[1]), (0, yaw(d), 0)):
            w = q.w / 2 - .2; [s.tube([(k * (w + min(1.2, (h - y) * .10)), y - .5, 0), (k * w, h, 0)], [.20, .16], 'tWood', n=6) for k in (-1, 1)]; s.box((0, h, 0), (q.w + .3, .26, .26), 'tWood'); n = max(1, round((h - y) / 3.4))
            for j in range(n):
                y0, y1 = y + .4 + (h - y - .6) * j / n, y + .4 + (h - y - .6) * (j + 1) / n; [s.tube([(-k * w, y0, .12 * k), (k * w, y1, .12 * k)], .08, 'tWood', n=4) for k in (-1, 1)]


def bridge_iron(s, way, q):
    """Riveted plate on lattice girders, on iron legs."""
    F = feet(way, q, 11.0, .5); S = np.linspace(0, q.L, max(2, round(q.L / 1.4)) + 1); _across(s, q, S, q.y, 'tDeck', True); _across(s, q, S, lambda u: q.y(u) - .14, 'tUnder', False); [_strip(s, q, S, lambda u: q.y(u) - .14, q.y, side, 'tMetal') for side in (-1, 1)]
    for side in (-1, 1):
        for y, r in ((-.16, .09), (-1.05, .09)):
            sweep(s, [(x, h + y, z) for x, h, z in edge_line(q, side, .08, 1.4)], [(-r, -r), (-r, r), (r, r), (r, -r)], 'tMetal')
        P = edge_line(q, side, .08, 1.4)
        for k in range(len(P) - 1):
            a, b = np.array(P[k]), np.array(P[k + 1]); up, dn = np.array([0, -.2, 0]), np.array([0, -1.0, 0]); s.tube([a + (up if k % 2 else dn), b + (dn if k % 2 else up)], .045, 'tMetal', n=4)
    for a, y in F:
        p, d = at(q.line, a); h = q.y(a) - 1.1
        with s.at((p[0], 0, p[1]), (0, yaw(d), 0)):
            w = q.w / 2 - .25; [s.tube([(k * (w + .5), y - .5, 0), (k * w, h, 0)], [.24, .18], 'tMetal', n=8) for k in (-1, 1)]; s.box((0, h, 0), (q.w + .2, .30, .34), 'tTrim'); [s.belt((k * (w + .5 * (1 - u)), y + (h - y) * u, 0), .26, .26, .16, .06, 'tTrim', n=8) for k in (-1, 1) for u in (.05, .5, .95)]; s.tube([(-w, y + 1.0, 0), (w, h - .4, 0)], .06, 'tMetal', n=4); s.tube([(w, y + 1.0, 0), (-w, h - .4, 0)], .06, 'tMetal', n=4)


def bridge_rope(s, way, q):
    """Slats on two ropes, sagging."""
    n = max(4, round(q.L / .62)); g = np.random.default_rng(int(q.L * 7))
    for k in range(n):
        p, d = at(q.line, q.L * (k + .5) / n); s.box((p[0], q.y(q.L * (k + .5) / n) - .05, p[1]), (q.w - .2 + g.uniform(-.12, .12), .09, .46), 'tPlank', rot=(-math.degrees(math.atan2(q.y(q.L * (k + 1) / n) - q.y(q.L * k / n), q.L / n)), yaw(d) + g.uniform(-3, 3), g.uniform(-2, 2)))
    for side in (-1, 1):
        s.tube([(x, y - .10, z) for x, y, z in edge_line(q, side, .15)], .06, 'tTrim', n=5)


def legs(s, way, f, style):
    """What holds a floor up in the air: piles along its rim and under its middle, never on a road below."""
    P = f.all; x0, z0, x1, z1 = P.bounds; g = 6.2 if style == 'pile' else 9.0; pts = []
    for c in way.rim(f):
        pts += [(p[0] - 0, p[1]) for p in walk(c, g * .62)[:-1]]
    X, Z = np.meshgrid(np.arange(x0 + g / 2, x1, g), np.arange(z0 + g / 2, z1, g)); on = contains_xy(P.buffer(-g * .55), X.ravel(), Z.ravel()); pts += [(a, b) for a, b in zip(X.ravel()[on], Z.ravel()[on])]; pts = np.array(pts); y = way.height(pts[:, 0], pts[:, 1]); q = way.taken(f.y)
    for (a, b), h in zip(pts, y):
        if h != h or f.y - h < 1.2 or contains_xy(q, a, b):
            continue
        if style == 'pile':
            s.tube([(a, h - 1, b), (a + .1, f.y - .45, b)], [.27, .21], 'tWood', n=6); s.belt((a + .06, f.y - 1.5, b), .23, .23, .22, .05, 'tTrim', n=6)
        elif style == 'iron':
            s.tube([(a, h - 1, b), (a, f.y - .55, b)], .30, 'tMetal', n=8); [s.belt((a, h + (f.y - h) * u, b), .31, .31, .25, .07, 'tTrim', n=8) for u in (.04, .5, .93)]
        else:
            s.rings([[(a + p * w, yy, b + r * w) for p, r in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for yy, w in ((h - 1, .85), (h + .7, .85), (h + .9, .62), (f.y - 1.3, .62), (f.y - .5, 1.05))], 'tWall', cap0=False, cap1=False)


# ------------------------------------------------------------------ water, and what else runs
def pool(s, poly, y, mat, grid=6.0):
    """Its surface, flat at y, in squares small enough for its waves."""
    from shapely.geometry import box
    from shapely.ops import triangulate
    V, F, at_ = [], [], {}
    x0, z0, x1, z1 = poly.bounds

    def corner(q):
        k = (round(q[0], 2), round(q[1], 2))
        if k not in at_:
            at_[k] = len(V); V.append((k[0], y, k[1]))
        return at_[k]
    for i in range(math.floor(x0 / grid), math.ceil(x1 / grid)):
        for j in range(math.floor(z0 / grid), math.ceil(z1 / grid)):
            c = poly.intersection(box(i * grid, j * grid, (i + 1) * grid, (j + 1) * grid))
            for q in parts(c):
                T = [q] if len(q.exterior.coords) == 4 and not q.interiors else [t for t in triangulate(q) if q.contains(t.representative_point())] if q.interiors or q.convex_hull.area > q.area * 1.001 else None
                if T is None:                              # (already as simple as it gets: a fan)
                    P = list(q.exterior.coords)[:-1]; T = [Polygon([P[0], P[k], P[k + 1]]) for k in range(1, len(P) - 1)]
                for t in T:
                    P = list(t.exterior.coords)[:3]; a = (P[1][0] - P[0][0]) * (P[2][1] - P[0][1]) - (P[2][0] - P[0][0]) * (P[1][1] - P[0][1])
                    if abs(a) > 1e-3:
                        g = [corner(v) for v in P]; g = g[::-1] if a > 0 else g; len(set(g)) == 3 and F.append(tuple(g))
    if F:
        s.mesh(np.array(V), F, mat, orient=False)


def fall(s, a, b, y0, y1, toward, mat, out=1.0, seed=0):
    """A sheet of it over an edge from a to b, y0 down to y1, coming out towards a place."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; w = np.linalg.norm(d); d /= w; n = np.array([d[1], -d[0]]); n = n if (np.array(toward) - (a + b) / 2) @ n > 0 else -n; m = max(3, round((y0 - y1) / 1.7)); k = max(3, round(w / 1.3)); g = np.random.default_rng(seed); wob = g.uniform(-.28, .28, (m + 3, k + 1)); rows = []
    for i in range(m + 3):
        t = max(0, i - 2) / m; y = (y0 + .16, y0 + .12, y0 - .10)[i] if i < 3 else y0 - (y0 - y1) * t; o = (-2.2, -.2, .7)[i] if i < 3 else .7 + out * (1.6 * t ** .6); rows.append([(*(a + d * w * (j / k * (1 - .10 * t) + .05 * t) + n * (o + (wob[i, j] if i > 2 else 0))), y) for j in range(k + 1)])
    V = [(x, y, z) for r in rows for x, z, y in r]; F = []
    for i in range(m + 2):
        for j in range(k):
            q = [i * (k + 1) + j, i * (k + 1) + j + 1, (i + 1) * (k + 1) + j + 1, (i + 1) * (k + 1) + j]; P = [np.array(V[v]) for v in q[:3]]; c = np.cross(P[1] - P[0], P[2] - P[0]); F.append(tuple(q) if c[0] * n[0] + c[2] * n[1] + c[1] * .6 > 0 else tuple(q[::-1]))
    s.mesh(np.array(V), F, mat, orient=False, crease=60)


# ------------------------------------------------------------------ underground
class Lid:
    """The roof of what's underground: a skin of rock over all of it, low at the walls, higher over the middle of the caves, following the stairs down."""
    def __init__(self, way, hole, low=10.2, high=5.2, cell=2.6):
        self.way, self.hole, self.cell, self.low, self.high = way, hole, cell, low, high; x0, z0, x1, z1 = hole.bounds; self.X = np.arange(x0 - 4, x1 + 4 + cell, cell); self.Z = np.arange(z0 - 4, z1 + 4 + cell, cell); GX, GZ = np.meshgrid(self.X, self.Z); x, z = GX.ravel(), GZ.ravel(); y = np.full(len(x), np.nan)
        for f in way.floors.values():
            if f.cave:
                y[contains_xy(f.A.buffer(.2), x, z)] = f.y
        for q in way.flights:
            if q.cave:
                l = LineString(q.line); on = contains_xy(q.P.buffer(.4), x, z); y[on] = [q.y(l.project(Point(a, b))) for a, b in zip(x[on], z[on])]
        for q in way.bridges:
            if q.cave:
                l = LineString(q.line); on = contains_xy(q.P.buffer(1.2), x, z); y[on] = [max(b, q.y(l.project(Point(*a)))) if b == b else q.y(l.project(Point(*a))) for a, b in zip(zip(x[on], z[on]), y[on])]
        for f, p, _y in way.nooks():
            on = contains_xy(f.A.buffer(.9), x, z); y[on] = np.fmax(y[on], f.y - 4.0)
        from scipy.ndimage import distance_transform_edt, gaussian_filter
        sky = np.zeros(len(x), bool)
        for p in way.open_:
            sky |= contains_xy(p, x, z)
        y[sky] = np.nan; shape = GX.shape; no = np.isnan(y).reshape(shape); d, (iz, ix) = distance_transform_edt(no, return_indices=True); y = np.where(no, 0, y.reshape(shape))[iz, ix]; y = np.maximum(gaussian_filter(y, 2.2), y); inn = distance_transform_edt(~no) * cell; n = np.array([noise(a * .09, b * .09, 0, 21) for a, b in zip(x, z)]).reshape(shape); m = np.array([noise(a * .31, b * .31, 5, 22) for a, b in zip(x, z)]).reshape(shape)
        self.Y = y + low + high * np.clip(inn / 11.0, 0, 1) ** .8 + 2.4 * (n - .4) + 1.5 * (m - .5) * np.clip(inn / 3, 0, 1); self.inside = (d * cell < 3.4) & ~sky.reshape(shape); self.wall = inn

    def at(self, x, z):
        """How high the roof is over a place."""
        i = int(np.clip(round((z - self.Z[0]) / self.cell), 0, len(self.Z) - 1)); j = int(np.clip(round((x - self.X[0]) / self.cell), 0, len(self.X) - 1)); return float(self.Y[i, j])

    def squares(self):
        out = set()
        for i in range(len(self.Z) - 1):
            for j in range(len(self.X) - 1):
                if self.inside[i:i + 2, j:j + 2].all():
                    out.add((math.floor(self.X[j] / SQUARE), math.floor(self.Z[i] / SQUARE)))
        return sorted(out)

    def build(self, s, sq):
        V, F, at_ = [], [], {}

        def c(i, j):
            if (i, j) not in at_:
                at_[i, j] = len(V); V.append((self.X[j], self.Y[i, j], self.Z[i]))
            return at_[i, j]
        for i in range(len(self.Z) - 1):
            for j in range(len(self.X) - 1):
                if (math.floor(self.X[j] / SQUARE), math.floor(self.Z[i] / SQUARE)) == sq and self.inside[i:i + 2, j:j + 2].all():
                    F.append((c(i, j), c(i, j + 1), c(i + 1, j + 1), c(i + 1, j)) if (i + j) % 2 else (c(i, j + 1), c(i + 1, j + 1), c(i + 1, j), c(i, j)))          # (it looks down)
        s.mesh(np.array(V), F, 'tRock', orient=False, crease=24)


class Hall(Lid):
    """The ceilings of a place that's all rooms: over each floor and stair a vault of its own, papered, and a tin roof on the other side of it for whoever sees it from out there.
    way.halls: {floor or stair: (how high over the floor it starts at the walls, how much higher it is in the middle, its tile)}; '' for the rest."""
    def __init__(self, way, hole, cell=2.2):
        from scipy.ndimage import distance_transform_edt
        self.way, self.hole, self.cell = way, hole, cell; x0, z0, x1, z1 = hole.bounds; self.X = np.arange(x0 - 5, x1 + 5 + cell, cell); self.Z = np.arange(z0 - 5, z1 + 5 + cell, cell); GX, GZ = np.meshgrid(self.X, self.Z); x, z = GX.ravel(), GZ.ravel(); y = np.full(len(x), np.nan); who = np.full(len(x), -1); look = []
        for q in sorted(way.flights, key=lambda q: q.name):
            if q.cave:
                l = LineString(q.line); on = contains_xy(q.P.buffer(.4, cap_style='flat'), x, z); y[on] = [q.y(l.project(Point(a, b))) for a, b in zip(x[on], z[on])]; who[on] = len(look); look.append(way.halls.get(q.name, way.halls['']))
        for f in way.floors.values():
            if f.cave:
                on = contains_xy(f.A.buffer(.2), x, z); y[on] = f.y; who[on] = len(look); look.append(way.halls.get(f.name, way.halls['']))
        shape = GX.shape; no = np.isnan(y).reshape(shape); d, (iz, ix) = distance_transform_edt(no, return_indices=True); who = who.reshape(shape); rise = np.zeros(shape); base = np.zeros(shape)
        for k, (low, high, _t) in enumerate(look):          # (each comes down to its own walls, and to the ways out of it)
            on = who == k; inn = distance_transform_edt(np.pad(on, 1))[1:-1, 1:-1] * cell; r = max(cell, float(inn.max())); t = np.clip((inn - cell) / max(cell, r - cell), 0, 1); rise[on] = high * np.sqrt(np.clip(1 - (1 - t[on]) ** 2, 0, 1)); base[on] = low
        self.Y = (np.where(no, 0, y.reshape(shape)) + base + rise)[iz, ix]; self.inside = d * cell < 3.4; self.who = who[iz, ix]; self.tiles = [t for _a, _b, t in look]

    def build(self, s, sq):
        V, at_, F, top = [], {}, {}, []

        def c(i, j, up=0.0):
            if (i, j, up) not in at_:
                at_[i, j, up] = len(V); V.append((self.X[j], self.Y[i, j] + up, self.Z[i]))
            return at_[i, j, up]
        for i in range(len(self.Z) - 1):
            for j in range(len(self.X) - 1):
                if (math.floor(self.X[j] / SQUARE), math.floor(self.Z[i] / SQUARE)) == sq and self.inside[i:i + 2, j:j + 2].all():
                    k = max((self.Y[a, b], int(self.who[a, b])) for a in (i, i + 1) for b in (j, j + 1))[1]; q = ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)) if (i + j) % 2 else ((i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j)); F.setdefault(self.tiles[k], []).append(tuple(c(*p) for p in q)); top.append(tuple(c(*p, .35) for p in (q[0], q[3], q[2], q[1])))          # (cut along the same diagonal, or it would dip under the ceiling)

        for t, f in list(F.items()) + [('Metal', top)]:
            used = sorted({i for q in f for i in q}); at = {i: k for k, i in enumerate(used)}; s.mesh(np.array([V[i] for i in used]), [tuple(at[i] for i in q) for q in f], 't' + t, orient=False, crease=30)
