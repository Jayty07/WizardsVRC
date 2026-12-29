"""Streets laid out free of any grid: roads that wind and climb, squares, courts, stairs, bridges, and the houses along them.

A Way is one zone. Its script (way_lanternrow.py...) says where the floors are and at what height, which stairs and bridges join them, and what
stands where; this turns that into ground (models of its own, Models/<Zone>/G0...), a paper for the game to build from (WorldData/Streets/<Zone>.txt,
the same as a hub's: hublay.py) and the map the arrows and the book go by.

What holds for every one of them:
  - a floor is dead flat, one height from edge to edge. Enemies only ever walk on floors, never on a stair, a slope or a pavement, and a duelling
    ring fits anywhere along their beat with nothing low over it. check() fails the build otherwise.
  - pavements run along both sides of a road, a kerb higher than it: that's where people, doors and quest things are, out of the enemies' reach.
  - height changes between floors (stairs, slopes), beside them (terraces, courts, high walks) and over them (bridges, well clear).
  - every stair and bridge can be walked, in the middle and by either side: no rock, house or prop is in the way (clear.walked).
  - the way in is level with the street right up to its tunnel; nothing comes up through the tunnel's floor, stands in it or goes across it.
x east, z north, y up, in metres from the middle of the zone."""
import json
import math
import os

import numpy as np
from shapely import contains_xy, set_precision
from shapely.geometry import LineString, MultiPolygon, Point, Polygon
from shapely.ops import nearest_points, unary_union
from shapely.strtree import STRtree

from hublay import Lay

KERB = .22                  # how much higher the pavement is than its road
RING = 8.6                  # what a duelling ring needs clear all round its middle
CLEAR = 6.5                 # how high over a floor with enemies on it something may pass
GRAIN = .05                 # every outline is kept to this, so that neighbours meet exactly


# ------------------------------------------------------------------ lines and shapes on the plan
def spline(P, step=2.0, closed=False):
    """A smooth line through the points, a point every 'step' metres."""
    P = [np.array(p[:2], float) for p in P]
    if len(P) < 3 and not closed:
        a, b = P; n = max(1, round(np.linalg.norm(b - a) / step)); return [tuple(a + (b - a) * k / n) for k in range(n + 1)]
    Q = [P[-1]] + P + P[:2] if closed else [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; out = []
    for i in range(1, len(Q) - 2):
        p0, p1, p2, p3 = Q[i - 1:i + 3]; t0 = 0.0; t1 = t0 + max(1e-6, np.linalg.norm(p1 - p0) ** .5); t2 = t1 + max(1e-6, np.linalg.norm(p2 - p1) ** .5); t3 = t2 + max(1e-6, np.linalg.norm(p3 - p2) ** .5)
        for t in np.linspace(t1, t2, 24, endpoint=False):
            a1 = (t1 - t) / (t1 - t0) * p0 + (t - t0) / (t1 - t0) * p1; a2 = (t2 - t) / (t2 - t1) * p1 + (t - t1) / (t2 - t1) * p2; a3 = (t3 - t) / (t3 - t2) * p2 + (t - t2) / (t3 - t2) * p3
            b1 = (t2 - t) / (t2 - t0) * a1 + (t - t0) / (t2 - t0) * a2; b2 = (t3 - t) / (t3 - t1) * a2 + (t - t1) / (t3 - t1) * a3; out.append((t2 - t) / (t2 - t1) * b1 + (t - t1) / (t2 - t1) * b2)
    out.append(P[0] if closed else P[-1]); return walk(out, step)


def walk(line, step):
    """The same line, a point every 'step' metres (its ends kept)."""
    P = np.array(line, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); n = max(1, round(d[-1] / step)); s = np.linspace(0, d[-1], n + 1); return [(np.interp(q, d, P[:, 0]), np.interp(q, d, P[:, 1])) for q in s]


def length(line):
    P = np.array(line, float); return float(np.linalg.norm(np.diff(P, axis=0), axis=1).sum())


def at(line, s):
    """(place, way it runs) s metres along a line."""
    P = np.array(line, float); d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s = min(max(s, 0), d[-1]); i = min(int(np.searchsorted(d, s, side='right')) - 1, len(P) - 2); u = P[i + 1] - P[i]; l = np.linalg.norm(u); return P[i] + u * (s - d[i]) / max(l, 1e-9), u / max(l, 1e-9)


def yaw(d):
    """Unity's turn that looks along (x, z)."""
    return math.degrees(math.atan2(d[0], d[1]))


def toward(a, b):
    return yaw((b[0] - a[0], b[1] - a[1]))


def blob(x, z, r, wob=0.0, seed=0, n=0, sx=1.0, sz=1.0):
    n = n or max(10, round(math.tau * r / 2.2)); g = np.random.default_rng(seed); h = [(g.uniform(0, math.tau), g.uniform(.4, 1)) for _ in range(3)]
    return Polygon([(x + sx * r * (1 + wob * sum(b * math.sin((k + 2) * t + a) for k, (a, b) in enumerate(h)) / 1.6) * math.cos(t), z + sz * r * (1 + wob * sum(b * math.sin((k + 2) * t + a) for k, (a, b) in enumerate(h)) / 1.6) * math.sin(t)) for t in np.arange(n) * math.tau / n])


def polar(c, r, a):
    """The place r metres from c on compass bearing a (0 north, 90 east)."""
    return (c[0] + r * math.sin(math.radians(a)), c[1] + r * math.cos(math.radians(a)))


def arc(c, r, a, b, r1=None, step=7.0):
    """Places along a bend round c, from bearing a to b (past 360 or below 0 to go the long way), r metres out (or from r to r1)."""
    n = max(2, round(abs(b - a) * math.pi / 180 * r / step)); r1 = r if r1 is None else r1; return [polar(c, r + (r1 - r) * k / n, a + (b - a) * k / n) for k in range(n + 1)]


def wedge(c, r0, r1, a, b):
    """The ground between two bends round c."""
    return Polygon(arc(c, r0, a, b, step=3.0) + arc(c, r1, a, b, step=3.0)[::-1]).buffer(0)


def grain(p):
    try:
        return set_precision(p if p.is_valid else p.buffer(0), GRAIN)
    except Exception:                                       # (a tight bend can fold over itself)
        return set_precision(p.buffer(.01).buffer(-.01), GRAIN)


def parts(p):
    """Its polygons, crumbs left out."""
    if p.is_empty:
        return []
    return [q for q in (p.geoms if hasattr(p, 'geoms') else [p]) if isinstance(q, Polygon) and q.area > .05]


def soft(p, r):
    """Corners rounded, nooks filled: r metres."""
    return p.buffer(r, quad_segs=4).buffer(-2 * r, quad_segs=4).buffer(r, quad_segs=4)


# ------------------------------------------------------------------ what a street's made of
class Floor:
    """One level: 'road' (where enemies may walk) with pavements round it, or a court with none. body: 'ground', or 'deck' (it stands on legs over whatever's under it). cave: it's underground, rock all round it and a roof over it."""
    def __init__(self, way, name, y, pave=3.6, body='ground', top=None, road=None, fronts=True, edge='rail', legs=True, cave=False):
        self.lane, self.legs, self.cave = road or 'Road', legs, cave; self.way, self.name, self.y, self.pave, self.body, self.top, self.fronts, self.edge = way, name, float(y), pave, body, top, fronts, edge; self.shapes, self.cuts, self.bare, self.lines, self.R, self.V, self.A = [], [], [], [], None, None, None

    def road(self, pts, w=19.0, cap='round'):
        """A stretch of road along a smooth line, w wide."""
        l = spline(pts, 2.0); self.lines.append(l); self.shapes.append(LineString(l).buffer(w / 2, quad_segs=5, cap_style=cap)); return self

    def round(self, x, z, r, wob=0.0, seed=0, sx=1.0, sz=1.0):
        self.shapes.append(blob(x, z, r, wob, seed, sx=sx, sz=sz)); return self

    def shape(self, pts, smooth=False):
        self.shapes.append(Polygon(spline(pts, 2.0, True)[:-1] if smooth else pts).buffer(0)); return self

    def cut(self, poly):
        """An island in it: a well, a tree, a statue's plinth."""
        self.cuts.append(poly); return self

    def nopave(self, poly):
        self.bare.append(poly); return self

    def settle(self, mouths):
        R = soft(unary_union(self.shapes), 1.2); V = R.buffer(self.pave, quad_segs=5).difference(R) if self.pave else Polygon()
        if self.bare:
            V = V.difference(unary_union(self.bare))
        for m in mouths:                                    # (a stair's foot goes through the pavement to the road)
            R = R.union(m.intersection(R.union(V).buffer(.4))); V = V.difference(m)
        C = unary_union(self.cuts) if self.cuts else Polygon(); self.R = grain(R.difference(C)); self.V = grain(V.difference(self.R).difference(C)); self.A = grain(self.R.union(self.V).buffer(.03).buffer(-.03)); self.all = grain(unary_union([self.A, C])); return self


class Flight:
    """Steps along a line, from y0 at its start to y1 at its end. rests: where along it (0-1) there's a landing 1.6 m deep. kind: 'stair', or 'ramp' for a slope without steps."""
    def __init__(self, way, name, pts, w, y0, y1, rests=(), kind='stair', body='ground', top='Step', rise=.19, edge='rail', cave=False):
        self.cave = cave; self.way, self.name, self.w, self.y0, self.y1, self.kind, self.body, self.top, self.edge, self.rise, self.rests = way, name, w, float(y0), float(y1), kind, body, top, edge, rise, rests; self.lay(spline(pts, .5))

    def lay(self, line):
        rise, rests = self.rise, self.rests; self.line = line; self.L = length(self.line); self.P = LineString(self.line).buffer(self.w / 2, cap_style='flat', join_style='round', quad_segs=4)
        n = max(1, round(abs(self.y1 - self.y0) / rise)); self.n = n; self.rest = sorted(rests); run = self.L - 1.6 * len(self.rest); self.tread = run / n; self.steps = []; s, k = 0.0, 0; up = self.y1 >= self.y0; todo = [r * self.L for r in self.rest]
        while k < n:
            y = self.y0 + (self.y1 - self.y0) * (k + 1) / n if up else self.y0 + (self.y1 - self.y0) * k / n; d = self.tread
            if todo and s + d > todo[0]:
                d += 1.6; todo.pop(0)
            self.steps.append((s, min(self.L, s + d), y)); s += d; k += 1

    def slice(self, s0, s1, grow=0.0):
        """The piece of it between s0 and s1 metres along."""
        m = max(1, math.ceil((s1 - s0) / 1.2)); l, r = [], []
        for q in np.linspace(s0, s1, m + 1):
            p, d = at(self.line, q); n = np.array([-d[1], d[0]]) * (self.w / 2 + grow); l.append(tuple(p + n)); r.append(tuple(p - n))
        return Polygon(l + r[::-1])

    def y(self, s):
        return self.y0 + (self.y1 - self.y0) * min(1, max(0, s / self.L))

    def end(self, far):
        """(place, way out of it) at its start or its far end."""
        p, d = at(self.line, self.L if far else 0); return p, d if far else -d

    def mouth(self, far, deep):
        p, d = self.end(far); n = np.array([-d[1], d[0]]) * self.w / 2; a, b = p - d * .3, p + d * deep; return Polygon([a + n, b + n, b - n, a - n])


class Bridge:
    """A walk in the air along a line: ys = heights along it (evenly spread, smoothed), or one. hump: how much its middle's arched. cave: part of it goes through the rock between two caves, in a passage of its own."""
    def __init__(self, way, name, pts, w, ys, hump=0.0, legs=True, look='stone', edge='rail', cave=False):
        self.cave = cave; self.way, self.name, self.w, self.hump, self.legs, self.look, self.edge = way, name, w, hump, legs, look, edge; self.ys = [float(q) for q in np.atleast_1d(ys)]; self.lay(spline(pts, 1.2))

    def lay(self, line):
        self.line = line; self.L = length(self.line); self.P = LineString(self.line).buffer(self.w / 2, cap_style='flat', join_style='round', quad_segs=4)

    def slice(self, s0, s1, grow=0.0):
        """The strip under it between s0 and s1 metres along."""
        from shapely.ops import substring
        return substring(LineString(self.line), s0, max(s1, s0 + .1)).buffer(self.w / 2 + grow, cap_style='flat', join_style='round', quad_segs=4)

    def y(self, s):
        t = min(1, max(0, s / self.L)); k = np.linspace(0, 1, len(self.ys)) if len(self.ys) > 1 else [0, 1]; v = self.ys if len(self.ys) > 1 else self.ys * 2; return float(np.interp(t, k, v)) + self.hump * 4 * t * (1 - t)

    def end(self, far):
        p, d = at(self.line, self.L if far else 0); return p, d if far else -d

    def mouth(self, far, deep):
        p, d = self.end(far); n = np.array([-d[1], d[0]]) * self.w / 2; a, b = p - d * .3, p + d * deep; return Polygon([a + n, b + n, b - n, a - n])


class Way:
    """A zone in the making. See the top of this file, and any way_*.py."""
    def __init__(self, key, title, world, W=248.0, H=288.0, sea=-16.0, margin=44.0):
        self.key, self.title, self.world, self.W, self.H, self.sea, self.margin = key, title, world, W, H, sea, margin; self.floors, self.flights, self.bridges, self.F = {}, [], [], {}
        self.L = Lay(key, 'way_%s.py' % key.lower()); self.hill_near = []; self.sheer, self.lonely = set(), []; self.halls, self.plain = None, {}; self.wet, self.falls = [], []; self.cavern, self.open_ = 15.0, []; self.waters, self.views, self.hills, self.clear, self.beats, self.rings, self.solids, self.pads, self.keep, self.edges, self.houses_ = [], [], [], [], {}, {}, [], [], [], [], []; self.mouth_ = None; self.walked = set(); self.settled = False; self.fails = []; self.marks, self.spots, self.over = [], {}, []; self.L.keep = []; self.spec = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'specs', 'zones.json'))).get(key, {})

    # ---- saying what's there
    def floor(self, name, y, **k):
        f = self.floors[name] = Floor(self, name, y, **k); return f

    def stairs(self, name, a, b, pts, w=8.0, **k):
        """Steps from floor a to floor b (their names, or a height) along pts."""
        y = [self.floors[q].y if q in self.floors else float(q) for q in (a, b)]; f = Flight(self, name, pts, w, *y, **k); f.on = (a, b); self.flights.append(f); self.F[name] = f; return f

    def bridge(self, name, a, b, pts, w=4.4, hump=0.0, ys=None, **k):
        y = [self.floors[q].y if q in self.floors else float(q) for q in (a, b)]; f = Bridge(self, name, pts, w, ys or y, hump, **k); f.on = (a, b); self.bridges.append(f); self.F[name] = f; return f

    def water(self, poly, y, bed=1.6, of='Water'):
        """Water with its surface at y, 'bed' deep. (of: what it is, 'Lava' for the other thing.)"""
        self.waters.append((poly, y, bed)); self.wet.append(of); return self

    def fall(self, a, b, y0, y1, toward, of='Water', out=1.0):
        """Water over an edge: the lip from a to b, y0 down to y1, coming out towards a place."""
        self.falls.append((a, b, y0, y1, toward, of, out)); return self

    # ---- what bridges go over, and through
    def spans(self, grow=1.0, over=None, high=0.0):
        """The strips of ground under the bridges; with over, only as far as their decks are less than 'high' above that height (or under it)."""
        out = []
        for q in self.bridges:
            S = np.linspace(0, q.L, max(2, math.ceil(q.L / 1.2) + 1)); on = [over is None or q.y(s) - over < high for s in S]; k = 0
            while k < len(S):
                if not on[k]:
                    k += 1; continue
                e = k
                while e + 1 < len(S) and on[e + 1]:
                    e += 1
                out.append(q.slice(S[max(0, k - 1)], S[min(len(S) - 1, e + 1)], grow)); k = e + 1
        return unary_union(out or [Polygon()])

    def headroom(self, box, y):
        """How far over a height the lowest bridge over a piece of ground is (99 with none over it)."""
        low = 99.0
        for q in self.bridges:
            c = q.P.buffer(1.2).intersection(box)
            if not c.is_empty and c.area > .01:
                l = LineString(q.line); s = [l.project(Point(a)) for g in parts(c) for a in g.exterior.coords] or [l.project(c.centroid)]; low = min([low] + [q.y(v) - y for v in np.linspace(min(s), max(s), 9)])
        return low

    def bores(self):
        """[(bridge, the rock it goes through)]: as much of one between two caves as isn't in either."""
        room = unary_union([f.A for f in self.floors.values() if f.cave] + [q.P for q in self.flights if q.cave] or [Polygon()]); return [(q, q.slice(0, q.L, .9).difference(room)) for q in self.bridges if q.cave]

    def nooks(self):
        """[(platform, the rock it reaches into, how high the cave's floor is under it)]: a loft at the side of a cave has a hollow of its own."""
        caves = [f for f in self.floors.values() if f.cave]; room = unary_union([f.A for f in caves] + [q.P for q in self.flights if q.cave] or [Polygon()]); out = []
        for f in self.floors.values():
            low = [g.y + (KERB if g.pave else 0) for g in caves if g.y < f.y and g.A.distance(f.A) < 1]
            if f.body != 'ground' and low:
                out.append((f, f.A.buffer(.7).difference(room), max(low)))
        return out

    def cuttings(self):
        """[(bridge, the ground that's dug out for it)]: a bridge that goes through a hill does so in a cutting, open to the sky, its floor just under the deck."""
        out = []
        for q in self.bridges:
            S = np.linspace(0, q.L, max(2, math.ceil(q.L / 1.2) + 1)); dug = []
            for v, p in self.levels + [(y, p) for p, y, top in self.hills if top] + [(y, p) for p, y in self.pads]:
                on = [v > q.y(s) - .30 for s in S]; k = 0
                while k < len(S):
                    if not on[k]:
                        k += 1; continue
                    e = k
                    while e + 1 < len(S) and on[e + 1]:
                        e += 1
                    dug.append(q.slice(S[max(0, k - 1)], S[min(len(S) - 1, e + 1)], .95).intersection(p.buffer(.4))); k = e + 1          # (a little past the hill's edge: a hair of it left there would stand up like a sheet of paper)
            dug = unary_union([d for d in dug if not d.is_empty] or [Polygon()]); dug.is_empty or out.append((q, dug))
        return out

    def view(self, poly):
        """Nothing's built here: the ground falls to the sea (or the desert, or the dark), and whoever stands at the edge sees out."""
        self.views.append(poly); return self

    def hill(self, poly, y, top=None, near=0.0):
        """The ground stands at y here, whatever's near (or only this far away from floors and houses)."""
        self.hills.append((poly, y, top)); self.hill_near.append(near); return self

    def daylight(self, poly):
        """Where a cave's open to the sky after all (its mouth)."""
        self.open_.append(poly); return self

    def nohouse(self, poly):
        self.clear.append(poly); return self

    def _out(self, name, where, side, line=0):
        """From the middle of a floor outward: (where it starts, which way). where: how far along its road (0 to 1), on its right (side 1) or left (-1); or, over 1, a compass bearing from the middle of it."""
        f = self.floors[name]
        if f.lines and where <= 1:
            p, d = at(f.lines[line], length(f.lines[line]) * where); return p, np.array([d[1], -d[0]]) * side
        c = unary_union(f.shapes[:1] if not f.lines else f.shapes).centroid; a = math.radians(where); return np.array([c.x, c.y]), np.array([math.sin(a), math.cos(a)])

    def beside(self, name, where, side=1, r=8.6, into=.6, line=0):
        """The middle of something round, r across its half, that leans on a floor's edge there (a court, a claim)."""
        f = self.floors[name]; p, n = self._out(name, where, side, line); A = soft(unary_union(f.shapes), 1.2).buffer(f.pave, quad_segs=5) if f.pave else soft(unary_union(f.shapes), 1.2); s = next(s for s in np.arange(1.0, 90, .1) if not contains_xy(A, *(p + n * s))); return tuple(p + n * (s + r - into))

    def edge(self, name, where, side=1, back=1.4, line=0, turn=0.0):
        """(x, z, yaw) of a place on a floor's pavement, that far from its outer edge, facing the road."""
        f = self.floors[name]; p, n = self._out(name, where, side, line); s = next(s for s in np.arange(1.0, 90, .1) if not contains_xy(f.A, *(p + n * s))) if f.lines and where <= 1 else next(s for s in np.arange(90, 0, -.1) if contains_xy(f.A, *(p + n * s))); q = p + n * (s - back); return float(q[0]), float(q[1]), yaw(-n) + turn

    def mouth(self, x, z, turn, y=0.0):
        """Where the tunnel opens; turn = the way INTO the mountain."""
        self.mouth_ = (x, z, turn, y); return self

    def beat(self, n, floor, pts, loop=False):
        """Where the enemies of encounter n walk, on a floor: round and round (loop) or there and back. pts: places, or (which road of the floor's, from, to), a stretch of its middle (0 to 1)."""
        if isinstance(pts[0], (int, float)):
            i, a, b = pts; l = self.floors[floor].lines[i]; m = length(l); k = max(2, round(abs(b - a) * m / 6.0)); pts = [tuple(at(l, m * (a + (b - a) * j / k))[0]) for j in range(k + 1)]
        self.beats[n] = (floor, [(float(p[0]), float(p[1])) for p in pts], loop); return self

    def lanes(self, wide=None):
        """The ground the fights need: every beat, a ring's width either side."""
        return unary_union([(LineString(pts + ([pts[0]] if loop else [])) if len(pts) > 1 else Point(*pts[0])).buffer((wide or RING) + .1) for _f, pts, loop in self.beats.values()] or [Polygon()])

    def ring(self, n, x, z):
        """Where encounter n's own ring lies (more are found along its beat)."""
        self.rings[n] = (x, z); return self

    # ---- working it out
    def settle(self):
        """The floors' real outlines, once every stair and bridge that opens on them is known (each is first made to end just where its floors do)."""
        area = {f.name: soft(unary_union(f.shapes), 1.2).buffer(f.pave, quad_segs=5) if f.pave else soft(unary_union(f.shapes), 1.2) for f in self.floors.values()}
        for q in self.flights + self.bridges:
            P = np.array(q.line); a, b = P[0] + (P[0] - P[1]) / np.linalg.norm(P[0] - P[1]) * 7, P[-1] + (P[-1] - P[-2]) / np.linalg.norm(P[-1] - P[-2]) * 7; l = LineString([tuple(a)] + [tuple(p) for p in P] + [tuple(b)]); s0, s1 = 7.0, l.length - 7.0; mid = l.interpolate(l.length / 2)
            for far, n in enumerate(q.on):
                if n not in area:
                    continue
                S = np.arange(0, l.length + .01, .05); X = np.array([l.interpolate(v).coords[0] for v in S]); on = contains_xy(area[n].buffer(-.02), X[:, 0], X[:, 1]); half = S <= l.length * .62 if not far else S >= l.length * .38; k = np.nonzero(on & half)[0]
                if not len(k):
                    self.fails.append('%s never reaches %s' % (q.name, n)); continue
                if far:
                    s1 = S[k[0]]
                else:
                    s0 = S[k[-1]]
            if s1 - s0 < 1:
                self.fails.append('%s has no room between its floors' % q.name); continue
            from shapely.ops import substring
            q.lay(walk(list(substring(l, s0, s1).coords), .5 if isinstance(q, Flight) else 1.2))
        for q in self.bridges:                              # (a bridge comes in a kerb's height over the road it lands on, no more)
            for far in (0, -1):
                f = self.floors.get(q.on[far])
                if f is not None and len(q.ys) > 1 and KERB < q.ys[far] - f.y < .5:
                    q.ys[far] = f.y + .20
        door = Point(self.mouth_[0], self.mouth_[1]) if self.mouth_ else None; home = min((f for f in self.floors.values() if abs(f.y - self.mouth_[3]) < .4), key=lambda f: area[f.name].distance(door), default=None) if door else None          # (the floor the tunnel comes out on)
        for f in self.floors.values():
            m = [q.mouth(far, f.pave + 1.6 if f.pave else 1.0) for q in self.flights + self.bridges for far in (0, 1) if q.on[far] == f.name]; f.settle(m + ([self.doorway()] if f is home else []))
        self.settled = True; self.ground_ = unary_union([f.A for f in self.floors.values() if f.body == 'ground']); self.stair_ = unary_union([f.P for f in self.flights if f.body == 'ground'] or [Polygon()]); return self

    def floor_at(self, x, z, body=None):
        """The floor (its highest, if one stands over another) at a place."""
        best = None
        for f in self.floors.values():
            if (body is None or f.body == body) and (best is None or f.y > best.y) and contains_xy(f.A, x, z):
                best = f
        return best

    def y(self, x, z, name=None):
        """How high you stand there: a floor's road, or its pavement a kerb higher."""
        f = self.floors[name] if name else self.floor_at(x, z)
        if f is None:
            return None
        return f.y + (KERB if f.pave and contains_xy(f.V, x, z) else 0.0)

    def mountain(self, wide=(-34, 40), deep=30, front=-1.0):
        """The ground the mountain over the tunnel takes up."""
        if not self.mouth_:
            return Polygon()
        x, z, t, _ = self.mouth_; a = math.radians(t); e, r = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)]); p = np.array([x, z]); return Polygon([tuple(p + e * s + r * l) for s, l in ((front, wide[0]), (front, wide[1]), (deep, wide[1]), (deep, wide[0]))])

    def gateway(self, grow=.95):
        """The way in: the tunnel's mouth, the stones round it, the arch with the street's name on it, a few steps this side of it, and all the ground inside its mountain. Nothing's put down there."""
        if not self.mouth_:
            return Polygon()
        x, z, t, _ = self.mouth_; a = math.radians(t); e, r = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)]); p = np.array([x, z]); box = lambda u0, u1, v: Polygon([tuple(p + e * u + r * l) for u, l in ((u0, -v), (u0, v), (u1, v), (u1, -v))])
        return unary_union([box(-8, 10, 2.5).buffer(grow), box(-2.5, 1, 5.6).buffer(grow), box(-6.6, -5.4, 4.2).buffer(.6), box(.4, 34, 38)])

    def doorway(self, back=6.0, on=40.0, v=2.55):
        """The way through the tunnel: as wide as it is, from the street's own road right into the rock. No kerb or rail goes across it."""
        if not self.mouth_:
            return Polygon()
        x, z, t, _ = self.mouth_; a = math.radians(t); e, r = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)]); p = np.array([x, z]); return Polygon([tuple(p + e * u + r * l) for u, l in ((-back, -v), (-back, v), (on, v), (on, -v))])

    # ---- houses along the pavements
    def mouths(self, grow=.8):
        """Every way on and off: the tunnel's, all the stairs, and the ends of the bridges (with the first steps of their decks: a floor's edge can run out under one at a slant)."""
        ends = [q.slice(*(s if not far else (q.L - s[1], q.L))) for q in self.bridges for far in (0, 1) for s in ((0, min(3.5, q.L / 2)),)]; return unary_union([p.buffer(grow, cap_style='flat') for p in ends] + [self.doorway().buffer(grow, cap_style='flat')] + [q.P.buffer(grow, cap_style='flat') for q in self.flights] + [q.mouth(far, 1.2).buffer(grow) for q in self.flights + self.bridges for far in (0, 1)] or [Polygon()])

    def others(self, f):
        """Everything walked on but this floor (and what hangs over it)."""
        return unary_union([g.A for g in self.floors.values() if g is not f and g.body == 'ground'] + [q.P for q in self.flights if q.body == 'ground'] + [w[0] for w in self.waters] or [Polygon()])

    def rim(self, f):
        """The outside edge of a floor: [(line, closed)], outward on its right as you go."""
        out = []
        for p in parts(f.A):
            for k, r in enumerate([p.exterior] + list(p.interiors)):
                c = list(r.coords); ccw = Polygon(c).exterior.is_ccw; c = c if ccw == (k == 0) else c[::-1]; out.append(c)          # (anticlockwise round the outside, clockwise round a hole: the floor's on the left)
        return out

    def terrace(self, f, wide=(6.8, 9.4), deep=8.4, storeys=(1, 3), gap=.10, lot=(3.0, 5.0), seed=0, kinds=None, bar=None):
        """Houses along a floor's edge wherever there's room behind it, shoulder to shoulder, now and then (gap: how often) an open lot (lot: how wide). Each is kept in self.houses_."""
        g = np.random.default_rng(seed + 17); shut = self.mouths(); there = self.others(f).buffer(.4); bare = unary_union(self.views + self.clear + [self.mountain(), self.spans(1.4, f.y, 11.6)] + ([bar] if bar is not None else []) or [Polygon()]); n0 = len(self.houses_)          # (11.6: a ground floor, its roof, and the bridge over it)
        for c in self.rim(f):
            P = np.array(walk(c, .5)); m = len(P) - 1; d = np.roll(P[:-1], -1, 0) - P[:-1]; d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; N = np.stack([d[:, 1], -d[:, 0]], 1); q = P[:-1] + N * 2.2
            ok = ~contains_xy(shut, P[:-1, 0], P[:-1, 1]) & ~contains_xy(bare, q[:, 0], q[:, 1]) & ~contains_xy(there, q[:, 0], q[:, 1])
            if not ok.any():
                continue
            s0 = 0 if ok.all() else int(np.nonzero(~ok)[0][0]); order = [(s0 + k) % m for k in range(m)]; k = 0
            while k < m:
                if not ok[order[k]]:
                    k += 1; continue
                e = k
                while e < m and ok[order[e]]:
                    e += 1
                self._row(f, P, order[k:e], g, wide, deep, storeys, gap, there, kinds, lot); k = e
        return self.houses_[n0:]

    def _row(self, f, P, idx, g, wide, deep, storeys, gap, there, kinds, lot=(3.0, 5.0)):
        run = len(idx) * .5; i = 0
        if run < 4.6:
            return
        first = True
        while True:
            left = (len(idx) - i) * .5
            if left < 4.6:
                return
            if not first and g.random() < gap and left > 9 + lot[1]:
                i += int(g.uniform(*lot) / .5); first = True; continue
            w = min(g.uniform(*wide), left); w = left if left - w < 4.6 and left <= wide[1] * 1.12 else w if left - w >= 4.6 else left / 2; j = min(len(idx) - 1, i + int(round(w / .5))); a, b = P[idx[i]], P[idx[j]]; u = b - a; l = np.linalg.norm(u)
            if l < 3.6:
                i = j + 1; continue
            u /= l; n = np.array([u[1], -u[0]]); out = max(0.0, max(float((P[idx[k]] - a) @ n) for k in range(i, j + 1)))
            for dp in (deep, deep * .78, deep * .6):
                Q = [a + n * (out + .02), b + n * (out + .02), b + n * (out + dp), a + n * (out + dp)]; box = Polygon(Q); inner = box.buffer(-.25)
                if inner.intersects(there) or inner.intersects(f.A) or inner.intersects(self.mountain()):
                    continue
                if any(h['P'].intersects(inner) and h['P'].intersection(inner).area > .20 * inner.area for h in self.houses_):
                    continue
                up = int(g.integers(storeys[0], storeys[1] + 1)); up = min(up, math.floor((self.headroom(box, f.y) - 11.6) / 3.5))          # (no higher than fits under a bridge)
                if up < 0:
                    continue
                self.houses_.append(dict(P=box, a=Q[0], b=Q[1], n=-n, w=l, d=dp, y=f.y + (KERB if f.pave else 0), floor=f.name, up=up, roll=g.random(6), kind=kinds[int(g.integers(len(kinds)))] if kinds else None)); break
            i = j; first = False

    # ---- the lie of the land between and behind
    def country(self, rise=((13.5, 4.6), (25.0, 10.0), (36.0, 15.5)), res=1.5, seed=0):
        """Heights where nobody walks: level with the nearest floor as far back as its houses go, then up behind them in terraces; nothing where there's a view."""
        from scipy.ndimage import distance_transform_edt
        X = np.arange(-self.W / 2 - self.margin - 6, self.W / 2 + self.margin + 6, res); Z = np.arange(-self.H / 2 - self.margin - 6, self.H / 2 + self.margin + 6, res); GX, GZ = np.meshgrid(X, Z); x, z = GX.ravel(), GZ.ravel(); own = np.full(len(x), np.nan)
        src = [(f.A, f.y + (KERB if f.pave else 0)) for f in self.floors.values() if f.body == 'ground'] + [(h['P'], h['y']) for h in self.houses_ if self.floors[h['floor']].body == 'ground'] + [(p, y) for p, y in self.pads]
        for p, y in sorted(src, key=lambda q: q[1]):
            own[contains_xy(p, x, z)] = y
        if self.mouth_:                                     # (the mountain over the tunnel stands on ground of its own)
            mx, mz, t, y = self.mouth_; a = math.radians(t); e, r = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)]); s, l = (x - mx) * e[0] + (z - mz) * e[1], (x - mx) * r[0] + (z - mz) * r[1]; own[(s > -.5) & (s < 26) & (l > -16) & (l < 22)] = y
        d, (iz, ix) = distance_transform_edt(np.isnan(own).reshape(GX.shape), return_indices=True); d = d.ravel() * res; h = own.reshape(GX.shape)[iz, ix].ravel(); g = h.copy(); rng = np.random.default_rng(seed + 5); wob = 2.2 * np.sin(x * .061 + 1.3 * seed) * np.sin(z * .053 + seed) + 1.4 * np.sin(x * .13 + z * .11)
        for far, up in rise:
            g = np.where(d + wob > far, h + up, g)
        for (p, y, top), near in zip(self.hills, self.hill_near):
            g[contains_xy(p, x, z) & (d >= near)] = y
        for f in self.floors.values():                      # (a platform stands clear of the ground: no hill comes up to it, let alone through it)
            if f.body != 'ground':
                on = contains_xy(f.A.buffer(3.4), x, z) & np.isnan(own); g[on] = np.minimum(g[on], f.y - 3.0)
        out = d > self.margin + wob * 1.6
        for v in self.views:
            out |= contains_xy(v, x, z) & np.isnan(own)
        g[out] = -1e9; self.levels = []; cell = res / 2 + .01
        bores, nooks = self.bores(), self.nooks(); under = [f.A for f in self.floors.values() if f.cave] + [q.P for q in self.flights if q.cave] + [p for _, p in bores] + [p for _, p, _y in nooks]
        if under:                                           # (underground: rock straight up from the edge of everything, as high as the roof and a bit)
            hole = unary_union(under).difference(unary_union(self.open_ or [Polygon()])); dug = np.zeros(len(x), bool); dug[contains_xy(hole, x, z)] = True
            for q in self.flights:
                if q.cave:
                    on = contains_xy(q.P, x, z); way_ = LineString(q.line); h[on] = [round(q.y(way_.project(Point(a, b)))) for a, b in zip(x[on], z[on])]; own[on] = h[on]
            for q, p in bores:
                on = contains_xy(p, x, z); way_ = LineString(q.line); h[on] = [round(q.y(way_.project(Point(a, b)))) for a, b in zip(x[on], z[on])]; own[on] = h[on]
            for _, p, y in nooks:
                on = contains_xy(p, x, z); own[on] = h[on] = g[on] = y
            d2, (iz, ix) = distance_transform_edt(np.isnan(own).reshape(GX.shape), return_indices=True); near = dug.reshape(GX.shape)[iz, ix].ravel(); d2 = d2.ravel() * res; h2 = np.where(np.isnan(own), 0, own).reshape(GX.shape)[iz, ix].ravel(); rock = near & (d2 > .1) & (d2 < 30); g[rock] = np.round(h2[rock] / 3.5) * 3.5 + self.cavern
            for (p, y, top), near in zip(self.hills, self.hill_near):
                on = contains_xy(p, x, z) & ~dug & (d >= near); g[on] = y
        if self.mouth_:                                     # (nothing rises in front of the tunnel's rock, nor inside it)
            g[(s > -1) & (s < 30) & (l > -44) & (l < 46) & ~out] = np.minimum(g[(s > -1) & (s < 30) & (l > -44) & (l < 46) & ~out], self.mouth_[3])
        vals = sorted({round(float(q), 2) for q in np.unique(g) if q > -1e8})
        while True:                                          # (heights that are nearly the same are the same)
            near = next((i for i in range(len(vals) - 1) if vals[i + 1] - vals[i] < .9 and not any(abs(vals[i + 1] - y) < .02 for _, y in src)), None)
            if near is None:
                break
            g = np.where(np.abs(g - vals[near + 1]) < .02, vals[near], g); vals.pop(near + 1)
        for v in vals:
            on = (g >= v - .02).reshape(GX.shape); boxes = []
            for j in range(on.shape[0]):
                r = np.concatenate([[0], on[j].astype(int), [0]]); e = np.nonzero(np.diff(r))[0]
                for a, b in zip(e[::2], e[1::2]):
                    boxes.append(Polygon([(X[a] - cell, Z[j] - cell), (X[b - 1] + cell, Z[j] - cell), (X[b - 1] + cell, Z[j] + cell), (X[a] - cell, Z[j] + cell)]))
            p = soft(unary_union(boxes), 2.4).simplify(.45); p = unary_union([q for q in parts(p) if q.area > 25]); self.levels.append((v, grain(p)))
        from shapely import snap
        from shapely.geometry import MultiPoint
        for k in range(len(self.levels) - 1, 0, -1):        # (where two terraces end at the same edge it's the very same line: with a hair between them there would be two cliffs in one place)
            (v, low), high = self.levels[k - 1], self.levels[k][1]; left = low.difference(high); wide = left.buffer(-.4).buffer(.41, join_style='mitre').intersection(left); low = grain(unary_union([high] + [p for p in parts(wide) if p.area > .5])); rim = unary_union([p.boundary for p in parts(high)] or [Point(1e6, 1e6)])
            near = [c for p in parts(low) for r in [p.exterior] + list(p.interiors) for c in r.coords if rim.distance(Point(c)) < .06]
            for j in range(k, len(self.levels) if near else k):
                self.levels[j] = (self.levels[j][0], unary_union(parts(snap(self.levels[j][1], MultiPoint(near), .06))))
            self.levels[k - 1] = (v, low)
        self.outline = self.levels[0][1]; return self

    # ---- everything on the plan, in the order it's laid down (the last wins)
    def patches(self):
        out = []

        def lay(poly, y, top, side, own='', fn=None):
            for q in parts(poly):
                out.append(dict(P=q, y=y, top=top, side=side, own=own, fn=fn))
        T = self.tops; lay(self.outline.buffer(9), self.sea - 3, None, None, 'sea')
        for k, (v, p) in enumerate(self.levels):
            lay(p, v, T.get('country', 'Lawn'), 'rock', 'country')
        for p, y, top in self.hills:
            if top:
                lay(grain(p), y, top, 'rock', 'hill')
        if self.plain:                                      # (a room's walls stand right at its edge, as high as the hill it's in)
            out_ = unary_union([f.A for f in self.floors.values() if f.cave] + [q.P for q in self.flights if q.cave]).buffer(-.06)
            if self.mouth_:
                mx, mz, t, _y = self.mouth_; e, r = np.array([math.sin(math.radians(t)), math.cos(math.radians(t))]), np.array([math.cos(math.radians(t)), -math.sin(math.radians(t))]); m = np.array([mx, mz]); out_ = out_.union(Polygon([tuple(m + e * a + r * b) for a, b in ((-1, -46), (-1, 46), (40, 46), (40, -46))]))
            rims = [(max([y + self.cavern, y + sum(self.halls.get(q.name, self.halls[''])[:2]) + .9] + [b for p, b, _t in self.hills if p.contains(P.representative_point())]), P) for q, P, y in [(f, f.A, f.y) for f in self.floors.values() if f.name in self.plain] + [(q, q.P, max(q.y0, q.y1)) for q in self.flights if q.name in self.plain]]
            for y, P in sorted(rims, key=lambda q: q[0]):   # (where a low way goes into a high hall, the hall's wall goes on over it)
                lay(grain(P.buffer(3.4, join_style='mitre').difference(out_)), y, T.get('country', 'Lawn'), 'rock', 'country')
        for h in self.houses_:
            if self.floors[h['floor']].body == 'ground':
                lay(grain(h['P'].buffer(.5, join_style='mitre')).difference(self.ground_), h['y'], 'Yard', 'yard', 'pad')
        for p, y in self.pads:
            lay(grain(p).difference(self.ground_), y, 'Yard', 'yard', 'pad')
        for q, p in self.cuttings():
            l = LineString(q.line); lay(grain(p), None, T.get('country', 'Yard'), 'rock', 'cut', lambda x, z, q=q, l=l: q.y(l.project(Point(x, z))) - .62)
        for p, y, bed in self.waters:
            lay(grain(p), y - bed, 'Bed', 'quay', 'water')
        for f in self.floors.values():
            if f.body == 'ground':
                self._floor(lay, f)
        for q in self.flights:
            if q.body == 'ground':
                self._flight(lay, q)
        # ---- gaps a hand wide between any of these would be fins of whatever's behind, as high as that is: they're filled, level with what's next to them
        laid = [q for q in out if q['own'] not in ('sea', 'country', 'hill')]; whole = unary_union([q['P'] for q in laid]); tree = STRtree([q['P'] for q in laid]) if laid else None
        wide = 1.1 if self.plain else .42; gaps = whole.buffer(wide, join_style='mitre').buffer(-wide, join_style='mitre').difference(whole) if laid else Polygon()          # (indoors a corner's filled out further: walls that are papered don't have crannies)
        for q in [q for q in getattr(gaps, 'geoms', [gaps]) if isinstance(q, Polygon) and q.area > 1e-5]:
            if q.area > 4 and q.buffer(-.2).area > .3 * q.area:
                continue
            near = [laid[i] for i in tree.query(q.buffer(.05))]; near = [n for n in near if n['P'].distance(q) < .05] or [laid[int(tree.nearest(q))]]; c = q.representative_point(); n = max(near, key=lambda n: n['P'].intersection(q.buffer(.06)).area); y = n['fn'](c.x, c.y) if n['fn'] else n['y']; top = (self.floors[n['own']].top or 'Walk') if n['own'] in self.floors else n['top']; out.append(dict(P=q.buffer(.012, join_style='mitre'), y=y, top=top if self.plain else n['top'] if n['top'] in ('Yard', 'Walk', 'Court', 'Bed', 'Plank') else 'Yard', side='yard', own=n['own'] if self.plain else 'pad', fn=None))
        return out

    def _floor(self, lay, f):
        if f.pave:
            lay(f.V, f.y + KERB, f.top or 'Walk', 'wall', f.name); lay(grain(f.R.buffer(.34, quad_segs=5)).intersection(f.V), f.y + KERB, 'Kerb', 'wall', f.name); lay(f.R, f.y, f.lane, 'kerb', f.name)
            if f.lane == 'Road':
                inner = grain(f.R.buffer(-.75)); lay(grain(f.R.difference(inner)), f.y, 'Gutter', 'kerb', f.name)
        else:
            lay(f.R, f.y, f.top or 'Court', 'wall', f.name)
        for p, top, exact in getattr(f, 'inlays', []):
            lay(p if exact else grain(p).intersection(f.R), f.y, top, 'kerb', f.name)

    def _flight(self, lay, q):
        if q.kind == 'ramp':
            l = LineString(q.line); lay(grain(q.P), None, 'Road' if q.top == 'Step' else q.top, 'wall', q.name, lambda x, z: q.y(l.project(Point(x, z)))); return
        for s0, s1, y in q.steps:
            lay(grain(q.slice(s0, s1)), y, q.top, 'step', q.name)

    def height(self, x, z):
        """The ground's height at places (arrays), whoever's it is."""
        y = np.full(len(x), np.nan)
        for p in self.patched:
            on = contains_xy(p['P'], x, z)
            if on.any():
                y[on] = [p['fn'](a, b) for a, b in zip(x[on], z[on])] if p['fn'] else p['y']
        return y

    def taken(self, y=1e9):
        """Ground that must stay clear (roads and stairs lower than y)."""
        return unary_union([f.R.buffer(.6) for f in self.floors.values() if f.y < y - 1] + [q.P.buffer(.5) for q in self.flights if min(q.y0, q.y1) < y - 1] or [Polygon()])

    # ---- the edges of things: what's there for somebody who walks up to one
    def edge_runs(self):
        """[(what, line of (x, z) with the drop on its right, height, how far down)] what: house, drop, bank (the ground's higher), level (an open lot), floor (another floor, level with it)."""
        fronts = unary_union([LineString([h['a'], h['b']]).buffer(1.0, cap_style='flat') for h in self.houses_] or [Polygon()]); shut = self.mouths(.12); out = []
        for f in self.floors.values():
            y0 = f.y + (KERB if f.pave else 0)
            for c in self.rim(f):
                P = np.array(walk(c, .5)); m = len(P) - 1; d = np.roll(P[:-1], -1, 0) - P[:-1]; d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; N = np.stack([d[:, 1], -d[:, 0]], 1); q = P[:-1] + N * 1.3; h = np.nan_to_num(self.height(q[:, 0], q[:, 1]), nan=-999.0); mouth = contains_xy(shut, P[:-1, 0], P[:-1, 1]); house = contains_xy(fronts, q[:, 0] - N[:, 0] * .8, q[:, 1] - N[:, 1] * .8); by = np.zeros(m, bool)
                for g in self.floors.values():
                    if g is not f and abs(g.y - f.y) < .3 and g.body == f.body:
                        by |= contains_xy(g.A.buffer(.2), q[:, 0], q[:, 1])
                k = np.where(mouth, 'mouth', np.where(house, 'house', np.where(by, 'floor', np.where(y0 - h > .55, 'drop', np.where(h - y0 > .55, 'bank', 'level'))))); a = 0; roll = next((i for i in range(m) if k[i] != k[i - 1]), 0); order = [(roll + i) % m for i in range(m)]
                while a < m:
                    b = a
                    while b + 1 < m and k[order[b + 1]] == k[order[a]]:
                        b += 1
                    pts = [tuple(P[order[i]]) for i in range(a, b + 1)] + [tuple(P[order[b] + 1])]; dr = [y0 - h[order[i]] for i in range(a, b + 1)]
                    if k[order[a]] != 'mouth':              # (it starts and stops right where the way out does, not half a metre into it nor half a metre short)
                        if contains_xy(shut, *pts[-1]):
                            pts[-1] = lip(shut, pts[-2], pts[-1])
                        if k[order[a] - 1] == 'mouth' and m > 1:
                            pts = [lip(shut, pts[0], tuple(P[order[a] - 1]))] + pts
                    out.append(dict(what=str(k[order[a]]), line=pts, y=y0, drop=float(np.median(dr)), floor=f.name)); a = b + 1
        return out

    def sides(self, q):
        """The same for the two sides of a stair (or a slope): [(line of (x, y, z), drop?)] for every stretch that needs a rail."""
        out = []
        for side in (-1, 1):
            m = max(2, round(q.L / .5)); S = np.linspace(0, q.L, m + 1); P, O = [], []
            for s in S:
                p, d = at(q.line, s); n = np.array([d[1], -d[0]]) * side; P.append((*(p + n * (q.w / 2 - .22)), q.y(s))); O.append(p + n * (q.w / 2 + .55))
            O = np.array(O); h = np.nan_to_num(self.height(O[:, 0], O[:, 1]), nan=-999.0); need = np.array([p[2] - y > .32 for p, y in zip(P, h)]); a = 0
            while a <= m:
                if not need[a]:
                    a += 1; continue
                b = a
                while b < m and need[b + 1]:
                    b += 1
                if b - a >= 2:
                    out.append((side, [(P[i][0], P[i][2], P[i][1]) for i in range(max(0, a - 1), min(m, b + 1) + 1)]))
                a = b + 1
        return out

    # ---- from plan to models
    def raise_ground(self, rail='stone', under='pile', mesh=3.2):
        """Cuts the ground, puts its models in the register (Models/<Zone>/...) and lays them on the paper, with everything you bump into."""
        import ways_ground as W
        from props import REGISTRY
        self.patched = self.patches(); self.cut = W.Cut(self.patched, mesh, sheer=self.sheer, plain=self.plain, over=self.bridges + [q for q in self.flights if q.body == 'ground']); reg = REGISTRY[self.key] = []; L = self.L; here = lambda name, make: (reg.append((name, make, 16, dict(ground=None))), name)[1]

        def model(fn, step=99.0):
            def make(s):
                W.mats(s, step); fn(s)
            return make
        L.group = 'Ground'
        for i, sq in enumerate(self.cut.squares()):
            L.put(self.key + '/' + here('G%d' % i, model(lambda s, sq=sq: self.cut.build(s, sq), 6.5)), solid=True)
        n = 0
        for f in self.floors.values():
            if f.body == 'ground':
                continue
            P = []; self._floor(lambda poly, y, top, side, own='', fn=None: P.extend(dict(P=q, y=y, top=top, side=side, own=own, fn=fn, base=f.y) for q in parts(poly)), f); c = W.Cut(P, mesh, deck=.55)
            for sq in c.squares():
                L.put(self.key + '/' + here('D%d' % n, model(lambda s, c=c, sq=sq: c.build(s, sq), 6.5)), solid=True); n += 1
            if f.legs:
                L.put(self.key + '/' + here('L%d' % n, model(lambda s, f=f: W.legs(s, self, f, under))), solid=True)
        # ---- a roof over what's underground
        under = [f.A for f in self.floors.values() if f.cave] + [q.P for q in self.flights if q.cave] + [p for _, p in self.bores()] + [p for _, p, _y in self.nooks()]
        if under:
            L.group = 'Roof'; hole = unary_union(under).difference(unary_union(self.open_ or [Polygon()])).buffer(.05); lid = (W.Hall if self.halls else W.Lid)(self, hole)
            for i, sq in enumerate(lid.squares()):
                L.put(self.key + '/' + here('R%d' % i, model(lambda s, sq=sq: lid.build(s, sq))))
            self.lid = lid
        # ---- what's wet
        L.group = 'Water'
        for i, ((p, y, _), of) in enumerate(zip(self.waters, self.wet)):
            L.put(self.key + '/' + here('W%d' % i, model(lambda s, p=p, y=y, of=of: W.pool(s, grain(p.difference(unary_union([f.R.buffer(-.4) for f in self.floors.values() if f.body == 'ground']))), y, 't' + of))))
            of == 'Lava' and [L.lamp((q.x, y + 1.2, q.y), '#ff8a30', 13, 1.5) for g in parts(p) for q in [g.exterior.interpolate(k * 11.0) for k in range(int(g.exterior.length / 11.0))]]
        for i, (a, b, y0, y1, to, of, out) in enumerate(self.falls):
            L.put(self.key + '/' + here('F%d' % i, model(lambda s, i=i, q=(a, b, y0, y1, to, 't' + of, out): W.fall(s, *q, seed=i)))); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); d = np.array(to, float) - m; d /= np.linalg.norm(d); w = math.hypot(b[0] - a[0], b[1] - a[1]); self.L.mark('mist' if of == 'Water' else 'sparks', (m[0] + d[0] * 2.6, y1 + .4, m[1] + d[1] * 2.6), 0, r=max(1.5, w * .6), colour='#e8f4ff' if of == 'Water' else '#ffa040')
        # ---- rails and copings, a stretch at a time, gathered by square
        jobs = {}; put = lambda p, fn: jobs.setdefault((math.floor(p[0] / W.SQUARE), math.floor(p[1] / W.SQUARE)), []).append(fn); self.runs = self.edge_runs(); L.group = 'Edges'
        for r in self.runs:
            if r['what'] in ('mouth', 'floor'):
                continue
            P = r['line']; l = length(P)
            if l < .4:
                continue
            if r['what'] == 'drop':
                m = max(1, round(l / 12.0)); Q = walk(P, max(.6, min(1.6, l / 2)))
                inset = LineString(Q); Q = [tuple(np.array(at(Q, l * k / max(1, round(l / 1.6)))[0]) + _left(Q, l * k / max(1, round(l / 1.6))) * .27) for k in range(max(1, round(l / 1.6)) + 1)]; far = _left(P, l / 2) * -2.6 + np.array(at(P, l / 2)[0]); walked = self.floor_at(*far) is not None or contains_xy(self.stair_, *far)
                for k in range(m):
                    a, b = round(k * (len(Q) - 1) / m), round((k + 1) * (len(Q) - 1) / m); seg = [(x, r['y'], z) for x, z in Q[a:b + 1]]
                    if len(seg) > 1:
                        put(Q[(a + b) // 2], lambda s, seg=seg, k=k: (W.coping(s, seg), W.rail(s, [(x, y + .10, z) for x, y, z in seg], rail, seed=int(abs(seg[0][0] * 7 + seg[0][2] * 3)), ends=(k == 0 and math.hypot(Q[0][0] - Q[-1][0], Q[0][1] - Q[-1][1]) > .3, True))))
                self.fence(Q, r['y'], 1.3 if walked else 4.4, 'Rail')
            else:
                if r['what'] == 'level':
                    r['far'] = [tuple(np.array(at(P, l * k / 8)[0]) - _left(P, l * k / 8) * 1.2) for k in range(9)]
                    if l > 1.6:
                        Q = [tuple(np.array(at(P, l * k / max(1, round(l / 1.6)))[0]) + _left(P, l * k / max(1, round(l / 1.6))) * .05) for k in range(max(1, round(l / 1.6)) + 1)]; put(Q[len(Q) // 2], lambda s, Q=Q, y=r['y']: W.rail(s, [(x, y, z) for x, z in Q], rail, seed=len(Q)))
                Q = walk(P, min(2.4, max(.5, l / 2))); self.fence([tuple(np.array(at(Q, l * k / max(1, round(l / 2.4)))[0]) - _left(Q, l * k / max(1, round(l / 2.4))) * .24) for k in range(max(1, round(l / 2.4)) + 1)], r['y'], 4.4, 'Edge')
        for q in self.flights:
            for side, P in self.sides(q):
                P = P if side > 0 else P[::-1]; c = P[len(P) // 2]; put((c[0], c[2]), lambda s, P=P: W.rail(s, P, rail, seed=len(P)))
                for a, b in zip(P[::4], P[4::4] + ([P[-1]] if (len(P) - 1) % 4 else [])):
                    self.slant(a, b, 1.25)
        for i, k in enumerate(sorted(jobs)):
            L.put(self.key + '/' + here('E%d' % i, model(lambda s, k=k: [fn(s) for fn in jobs[k]])))
        # ---- bridges, and the smooth slopes you really walk on
        L.group = 'Bridges'
        for i, q in enumerate(self.bridges):
            L.put(self.key + '/' + here('B%d' % i, model(lambda s, q=q: W.bridge(s, self, q, q.edge if q.edge != 'rail' else rail))), solid=q.look == 'stone' or None)
            for side in (-1, 1):
                P = W.edge_line(q, side, .10, 2.4); [self.slant(a, b, 1.35) for a, b in zip(P, P[1:])]
            for a, y in W.feet(self, q, dict(stone=10.5, timber=6.5, iron=11.0, rope=9e9)[q.look], .9 if q.look == 'stone' else .5):
                p, d = at(q.line, a); h = q.y(a) - .6 - y; L.box((p[0], y + h / 2, p[1]), (q.w + .3, h, 1.6 if q.look == 'stone' else .5), yaw=yaw(d), name='Pier')
        if self.flights or self.bridges:
            L.put(self.key + '/' + here('X', model(self._slopes)), solid='only')
        return self

    def fence(self, Q, y, h, name):
        """Something along a line of (x, z) that can't be walked through."""
        for a, b in zip(Q, Q[1:]):
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            if l > .05:
                self.L.box(((a[0] + b[0]) / 2, y + h / 2, (a[1] + b[1]) / 2), (.22, h, l + .16), yaw=toward(a, b), name=name)

    # ---- who and what stands where (marks for the game's builder: WizardsVRCSceneBuilder.Streets.cs)
    def mark(self, kind, x, z, yaw=0.0, y=None, room=1.2, **kw):
        """room: how much is kept clear round it."""
        y = self.y(x, z) if y is None else y
        if y is None:
            self.fails.append('%s %s stands on nothing at (%.1f, %.1f)' % (kind, kw, x, z)); y = 0.0
        self.marks.append(dict(kind=kind, x=x, z=z, y=y, yaw=yaw, room=room, kw=kw)); self.L.group = 'Marks'; self.L.mark(kind, (x, y, z), yaw, **kw); return self

    def person(self, symbol, x, z, yaw):
        """One of the zone's people, by their symbol in the zone's data, facing yaw."""
        return self.mark('npc', x, z, yaw, room=1.5, key=symbol)

    def thing(self, symbol, *places, room=1.3, **kw):
        """A quest point (or a decoration the zone's data has): (x, z, yaw) for each of it."""
        p = self.spec.get('points', {}).get(symbol)
        if p is None:
            self.fails.append('the zone has no point %r' % symbol); return self
        for q in places:
            self.mark('explore' if p['kind'] == 'Explore' else 'point', q[0], q[1], q[2] if len(q) > 2 else 0.0, room=.1 if p['kind'] == 'Explore' else room, key=p['key'], symbol=symbol, **kw)
        return self

    def tower(self, x, z, yaw, r=4.4, ahead=9.5):
        """The boss's tower, its door looking along yaw, and its four-pad sigil that far in front of it."""
        a = math.radians(yaw); self.mark('tower', x, z, yaw, room=r + 1.6, r=r); return self.mark('sigil', x + math.sin(a) * ahead, z + math.cos(a) * ahead, yaw, room=4.4)

    def cache(self, *places):
        for x, z, yaw in places:
            self.mark('cache', x, z, yaw, room=1.7)
        return self

    def dig(self, x, z, yaw):
        """A kobold crew's claim, if this street has one: its front along yaw."""
        return self.mark('dig', x, z, yaw, room=3.6)

    # ---- where rings lie
    def find_spots(self):
        """Each fight's own ring, near the middle of its beat, and as many more along the beats as fit without touching."""
        taken, far = [], 2 * RING + 2
        lines = {n: walk(p + [p[0]] if loop else p, 1.0) for n, (f, p, loop) in self.beats.items()}; ok = {n: [q for q in l if self.floors[self.beats[n][0]].R.buffer(.12).contains(Point(q).buffer(RING))] for n, l in lines.items()}; free = lambda q, y: all(math.hypot(q[0] - a, q[1] - b) >= far or abs(y - c) > 4 for a, b, c in taken)
        for n, l in ok.items():
            y = self.floors[self.beats[n][0]].y; self.spots[n] = []; m = self.rings.get(n)
            if not l:
                self.fails.append('fight %d: no room for a ring anywhere along its beat' % n); continue
            D = np.concatenate([[0], np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(l, l[1:])])]); k = 1 + int(D[-1] / (far + .1)) if m is None else 1; want = [D[-1] / 2] if k == 1 else list(np.linspace(0, D[-1], k)); want.sort(key=lambda d: abs(d - D[-1] / 2)); c = [m] if m else [l[int(np.argmin(np.abs(D - d)))] for d in want]
            for q in c:
                if free(q, y):
                    self.spots[n].append(q); taken.append((*q, y))
            if not self.spots[n]:
                q = next((q for q in sorted(l, key=lambda q: math.hypot(q[0] - l[len(l) // 2][0], q[1] - l[len(l) // 2][1])) if free(q, y)), None)
                if q is None:
                    self.fails.append('fight %d: no room for a ring of its own along its beat' % n); continue
                self.spots[n].append(q); taken.append((*q, y))
        for n, l in ok.items():
            y = self.floors[self.beats[n][0]].y
            for q in l:
                if free(q, y):
                    self.spots[n].append(q); taken.append((*q, y))
        self.L.group = 'Marks'
        for n, (f, p, loop) in sorted(self.beats.items()):
            y = self.floors[f].y; self.L.mark('patrol', (p[0][0], y, p[0][1]), 0, n=str(n), loop=int(loop), **({'inner': 1} if n in getattr(self, 'inner', ()) else {}), path='/'.join('%.2f,%.2f,%.2f' % (x, y, z) for x, z in p))
            for i, q in enumerate(self.spots[n]):
                self.L.mark('spot', (q[0], y, q[1]), 0, n=str(n), i=i)
        return self

    def pave(self, seal, rings='Inlay', runner='Path', width=2.4, r0=7.3, r1=8.2):
        """Patterns let into the road, dead flat: a ring wherever a duel may form with the street's own seal in its middle (Models/Ways/Seal<n>), and a band of other stone down the middle of every road."""
        from props_ways import SEAL_N, SEAL_R
        for f in self.floors.values():
            f.inlays = []; R = f.R.buffer(-1.2) if f.R is not None else Polygon()
            if runner and f.pave:
                f.inlays += [(LineString(l).buffer(width / 2, cap_style='flat', quad_segs=4).intersection(R), runner, False) for l in f.lines]
        self.L.group = 'Seals'
        for n, ps in self.spots.items():
            f = self.floors[self.beats[n][0]]; l = LineString(self.beats[n][1])
            for x, z in ps:
                c = Point(x, z); d = l.project(c); a, b = l.interpolate(max(0, d - 1)), l.interpolate(min(l.length, d + 1)); t = round(toward((a.x, a.y), (b.x, b.y)) / 15) * 15
                if rings:
                    f.inlays.append((c.buffer(r1 + .5, quad_segs=9), f.lane, False)); f.inlays.append((c.buffer(r1, quad_segs=9).difference(c.buffer(r0, quad_segs=9)), rings, False))
                f.inlays.append((Polygon([(x + SEAL_R * math.sin(k * math.tau / SEAL_N), z + SEAL_R * math.cos(k * math.tau / SEAL_N)) for k in range(SEAL_N)]), None, True)); self.L.put('Ways/Seal%d' % seal, (x, f.y, z), t, solid=True)
        return self

    def close(self, around='sea', level=None, orbs=8):
        """The last of it: the way in, what lies all round ('sea', 'desert', 'none' in an open world) and how high, and the orbs that drift along the pavements."""
        if not os.environ.get('WAY_QUICK'):
            import clear
            clear.tidy(self, say=True); clear.open_ways(self)
        self.L.group = 'Marks'
        if self.mouth_:
            x, z, t, y = self.mouth_; self.L.mark('mouth', (x, y, z), t)
        self.L.say('around', around); self.L.say('level', '%g' % (self.sea if level is None else level)); F = sorted((f for f in self.floors.values() if f.pave and f.body == 'ground'), key=lambda f: -f.R.area); n = 0
        for k in range(2):
            for f in F:
                if n >= orbs or k and f.R.area < 900:
                    continue
                c = max(parts(f.R.buffer(min(1.9, f.pave * .55))), key=lambda p: p.area).exterior.simplify(.5); m = max(3, round(c.length / 9.0)); P = [c.interpolate((i / m + (k * .5 + n * .17)) % 1, normalized=True) for i in range(m)]; self.L.mark('orb', (P[0].x, f.y + KERB, P[0].y), 0, mana=n % 2, path='/'.join('%.2f,%.2f,%.2f' % (p.x, f.y + KERB, p.y) for p in P)); n += 1
        return self

    # ---- does it hold?
    def check(self):
        """Everything a street has to be (see the top of this file). Returns what's wrong with it: nothing, or it isn't built."""
        import fill
        bad = list(self.fails); sp = self.spec; boss = {n for n, e in sp.get('fights', {}).items() if e['boss'] and not sp['dungeon']}
        for n, e in sp.get('fights', {}).items():
            if n not in boss and int(n) not in self.beats and not e['arena']:
                bad.append('fight %s (%s) has no beat' % (n, e['key']))
        have = {}
        for m in self.marks:
            if m['kind'] in ('npc', 'point', 'explore'):
                k = m['kw']['key'] if m['kind'] == 'npc' else m['kw']['symbol']; have[k] = have.get(k, 0) + 1
        bad += ['%s has no place' % p['name'] for k, p in sp.get('people', {}).items() if k not in have] + ['%s has %d of %d places' % (p['key'], have.get(k, 0), p.get('need', 1)) for k, p in sp.get('points', {}).items() if p['kind'] != 'Decoration' and have.get(k, 0) < max(1, p.get('need', 1))]
        if boss and not any(m['kind'] == 'tower' for m in self.marks):
            bad.append('no tower for the boss')
        # ---- the beats: dead flat, on the road, with room for a ring all along and nothing low over it
        lanes = {}
        for n, (f, p, loop) in self.beats.items():
            f = self.floors[f]; l = walk(p + [p[0]] if loop else p, 1.0); lanes[n] = (LineString(l), f); R = f.R.buffer(.15); out = [q for q in l if not R.contains(Point(q).buffer(RING))]
            if out:
                bad.append('beat %d on %s (%g): a ring sticks out of the road at %d of %d places, first (%.0f, %.0f)' % (n, f.name, f.y, len(out), len(l), *out[0]))
            for q in self.flights:
                if q.P.intersects(lanes[n][0].buffer(2.0)):
                    bad.append('beat %d walks into the %s' % (n, q.name))
        for q in self.bridges:
            for n, (l, f) in lanes.items():
                c = q.P.intersection(l.buffer(RING))
                if not c.is_empty and min(q.ys) > f.y:
                    s = LineString(q.line); y = min(q.y(s.project(Point(a))) for a in c.exterior.coords) if hasattr(c, 'exterior') else min(q.ys); under = .5 if q.look != 'stone' else .8
                    if y - under - f.y < CLEAR:
                        bad.append('the %s bridge hangs %.1f m over beat %d' % (q.name, y - under - f.y, n))
        tall = [(LineString(l.coords).buffer(RING), f, n) for n, (l, f) in lanes.items()]
        for q in self.L.items:
            if q['k'] != 'm' or q['model'].startswith((self.key + '/', 'Ways/Seal')) or q['model'] in self.walked or 'l' in q['flags']:
                continue
            for a, f, n in tall:
                if abs(q['pos'][0] - a.centroid.x) > 90 or not contains_xy(a, q['pos'][0], q['pos'][2]):
                    continue
                lo, hi = (np.array(v) * q['scale'] for v in fill.size(q['model'])); y0, y1 = q['pos'][1] + min(lo[1], hi[1]), q['pos'][1] + max(lo[1], hi[1])
                if y1 > f.y + .06 and y0 < f.y + CLEAR - .8:
                    bad.append('%s stands in the way of beat %d at (%.0f, %.0f)' % (q['model'], n, q['pos'][0], q['pos'][2]))
        # ---- everywhere can be got to
        at_ = [f.name for f in self.floors.values() if self.mouth_ and f.A.buffer(1.5).contains(Point(self.mouth_[0], self.mouth_[1]))]; seen, todo = set(at_), list(at_); ways_ = [q for q in self.flights + self.bridges]
        while todo:
            a = todo.pop(); fa = self.floors[a]
            for g in self.floors.values():
                if g.name not in seen and g.body == fa.body and abs(g.y - fa.y) < .3 and g.A.distance(fa.A) < .3:
                    seen.add(g.name); todo.append(g.name)
            for q in ways_:
                for x, y in (q.on, q.on[::-1]):
                    if x == a and y in self.floors and y not in seen:
                        seen.add(y); todo.append(y)
        bad += ['nobody can get to ' + f for f in self.floors if f not in seen]
        for q in ways_:
            for far in (0, 1):
                f = self.floors.get(q.on[far])
                if f is not None and f.A.distance(Point(q.end(far)[0])) > .5:
                    bad.append('%s ends %.1f m short of %s' % (q.name, f.A.distance(Point(q.end(far)[0])), f.name))
        for q in self.flights:
            if abs(q.y1 - q.y0) / q.L > .84:
                bad.append('%s is too steep' % q.name)
        for q in self.bridges:
            for far in (0, 1):
                f = self.floors.get(q.on[far])
                if f is not None and abs(q.y(q.L * far) - f.y) > .30:
                    bad.append('%s ends %.1f m over or under %s' % (q.name, q.y(q.L * far) - f.y, f.name))
        for f in self.floors.values():                      # ---- no ground comes up through a platform
            if f.body != 'ground':
                own = f.A.buffer(-.5).difference(self.ground_.union(self.stair_).buffer(.5)); X = np.array([a for p in parts(own) for a in p.exterior.coords] + [(f.A.centroid.x, f.A.centroid.y)]); h = self.height(X[:, 0], X[:, 1]); np.nanmax(h) > f.y - .4 and bad.append('the ground comes up through %s (%.1f over it)' % (f.name, np.nanmax(h) - f.y))
        # ---- somebody goes up every stair and over every bridge, in the middle and by either side, and nothing's in their way
        import clear
        bad += ['%s is blocked %s, %.0f m along at (%.0f, %.1f, %.0f), by %s' % b for b in clear.walked(self)]
        # ---- the way in: level with the street up to the tunnel, nothing up through the tunnel's own floor, and nothing across it
        if self.mouth_:
            x, z, t, my = self.mouth_; a = math.radians(t); e, r = np.array([math.sin(a), math.cos(a)]), np.array([math.cos(a), -math.sin(a)]); q = np.array([[x, z] + e * u + r * v for u in np.arange(-5, 9.1, .5) for v in (-1.9, -.9, 0, .9, 1.9)])
            off = np.nan_to_num(self.height(q[:, 0], q[:, 1]), nan=my - 9) - my; off = np.where((q - [x, z]) @ e < .6, np.abs(off), off); way = self.doorway(5, 9, 2.1); k = int(np.argmax(off))
            if off[k] > .04:
                bad.append('the way in steps %.2f m at (%.0f, %.0f)' % (off[k], *q[k]))
            bad += ['a rail goes across the way in, at (%.0f, %.0f)' % (x, z) for w in self.runs if w['what'] in ('drop', 'level', 'bank') and LineString(w['line']).intersects(way)]
            bad += ['%s stands in the way in, at (%.0f, %.0f)' % (w['model'], w['pos'][0], w['pos'][2]) for w in self.L.items if w['k'] == 'm' and w['flags'][:1] in ('b', 'c') and w['flags'] and not w['model'].startswith((self.key + '/', 'Ways/Seal', 'Ways/Mouth')) and contains_xy(way, w['pos'][0], w['pos'][2])]
        # ---- and nothing's walled in by what's been put down
        solid = [Point(q['pos'][0], q['pos'][2]).buffer(max(.15, self._fat(q))) for q in self.L.items if q['k'] == 'm' and q['flags'][:1] in 'bc' and q['flags'] and not q['model'].startswith((self.key + '/', 'Ways/Seal')) and q['group'] not in ('Houses', 'Behind', 'Woods') and q['model'] not in self.walked]
        block = unary_union(solid).buffer(.32) if solid else Polygon()
        for f in self.floors.values():
            free = parts(f.A.buffer(-.35).difference(block)); doors = [q.end(far)[0] for q in ways_ for far in (0, 1) if q.on[far] == f.name]; goals = [('the way to ' + str(i), d) for i, d in enumerate(doors)] + [(m['kind'] + ' ' + str(m['kw'].get('key', '')), (m['x'] + math.sin(math.radians(m['yaw'])) * (m['room'] + .5), m['z'] + math.cos(math.radians(m['yaw'])) * (m['room'] + .5))) for m in self.marks if m['kind'] not in ('tower', 'explore') and abs(m['y'] - f.y) < .5 and contains_xy(f.A, m['x'], m['z'])]
            if not free or not goals:
                continue
            of = [min(range(len(free)), key=lambda i: free[i].distance(Point(p))) for _, p in goals]; main = max(set(of), key=of.count)
            bad += ['%s: %s is shut in at (%.0f, %.0f)' % (f.name, w, *p) for (w, p), i in zip(goals, of) if i != main or free[i].distance(Point(p)) > 1.6]
        return bad

    @staticmethod
    def _fat(q):
        import fill
        lo, hi = (np.array(v) * q['scale'] for v in fill.size(q['model'])); return min(hi[0] - lo[0], hi[2] - lo[2]) / 2 * (float(q['flags'][1:].rstrip('l')) if q['flags'][0] == 'b' else 1)

    # ---- the map the arrows and the book go by
    def raster(self, cell=2.0, step=.5):
        """(rows, heights): the street as squares, north at the top: ' ' nothing, # ground nobody walks on, . road or stairs, ',' pavement and courts, ~ water, and everybody's own symbols. (Bridges are only in chart().)"""
        nx, nz = int(round(self.W / cell)), int(round(self.H / cell)); X = (np.arange(nx) + .5) * cell - self.W / 2; Z = self.H / 2 - (np.arange(nz) + .5) * cell; GX, GZ = np.meshgrid(X, Z); x, z = GX.ravel(), GZ.ravel(); y = self.height(x, z); c = np.where(contains_xy(self.outline, x, z) & (np.nan_to_num(y, nan=-999.0) > self.sea - 1), '#', ' '); y = np.nan_to_num(y, nan=0.0)
        for p, h, bed in self.waters:
            on = contains_xy(p, x, z); c[on] = '~'; y[on] = h
        for f in sorted(self.floors.values(), key=lambda f: f.y):
            on = contains_xy(f.A.buffer(.6), x, z); c[on] = '.' if f.pave else ','; y[on] = f.y; on = contains_xy(f.V, x, z) if f.pave else np.zeros(len(x), bool); c[on] = ','
        for q in self.flights:
            on = contains_xy(q.P, x, z); l = LineString(q.line); on &= np.array([not o or q.y(l.project(Point(a, b))) >= h - .6 for o, a, b, h in zip(on, x, z, y)]); c[on] = '.'; y[on] = [q.y(l.project(Point(a, b))) for a, b in zip(x[on], z[on])]
        c, y = c.reshape(nz, nx), y.reshape(nz, nx); at_ = lambda a, b: (min(nz - 1, max(0, int((self.H / 2 - b) / cell))), min(nx - 1, max(0, int((a + self.W / 2) / cell))))
        for n, (f, p, loop) in self.beats.items():
            for q in walk(p + [p[0]] if loop else p, cell / 2):
                c[at_(*q)] = chr(96 + n)
        for n, ps in self.spots.items():
            for q in ps[:1]:
                c[at_(*q)] = str(n)
        for m in self.marks:
            k = m['kw'].get('key') if m['kind'] == 'npc' else m['kw'].get('symbol') if m['kind'] in ('point', 'explore') else {'cache': '$'}.get(m['kind']); i = at_(m['x'], m['z'])
            if k:
                c[i] = k; y[i] = m['y']
        for n, e in self.spec.get('fights', {}).items():
            t = next((m for m in self.marks if m['kind'] == 'sigil'), None)
            if e['boss'] and int(n) not in self.beats and t:
                c[at_(t['x'], t['z'])] = n
        if self.mouth_:
            a = math.radians(self.mouth_[2]); p = (self.mouth_[0] - math.sin(a) * cell, self.mouth_[1] - math.cos(a) * cell); c[at_(*p)] = 'S'; y[at_(*p)] = self.mouth_[3]
        return [''.join(r) for r in c], [[int(round(v / step)) for v in r] for r in y], cell, step

    def chart(self):
        """What's drawn on its map in the book besides the ground: houses, trees, bridges, the tower (WizardsVRCSceneBuilder.StreetMaps.cs)."""
        hue = lambda q: self.L.tiles[q][1].split('*')[0] if q in self.L.tiles else str(q).split('*')[0]; out = []
        for h in self.houses_:
            if h.get('c') is not None:
                out.append('o|h|%.1f|%.1f|%.2f|%.0f|%.1f|%.1f|%.1f|%s' % (*h['c'], h['y'], h['yaw'], h['w'], h['d'], h['top'] - h['y'], hue(h['wear']['Roof'])))
        for x, z, y, t, w, d, top, roof in getattr(self, 'behind_', []):
            out.append('o|h|%.1f|%.1f|%.2f|%.0f|%.1f|%.1f|%.1f|%s' % (x, z, y, t, w, d, top, hue(roof)))
        out += ['o|t|%.1f|%.1f|%.2f|%.2f|%s' % (x, z, y, s, hue(leaf)) for x, z, y, s, leaf in getattr(self, 'trees_', [])]
        for q in self.bridges:
            out.append('o|b|%.1f|%s' % (q.w, '/'.join('%.1f,%.2f,%.1f' % (p[0], q.y(s), p[1]) for s in np.linspace(0, q.L, max(3, round(q.L / 4))) for p in [at(q.line, s)[0]])))
        for m in self.marks:
            if m['kind'] == 'tower':
                out.append('o|k|%.1f|%.1f|%.2f|%.1f|%.0f|%s' % (m['x'], m['z'], m['y'], m['kw']['r'], 8 * m['kw']['r'], '#5a4684'))
        return out

    def slant(self, a, b, h):
        l = math.hypot(b[0] - a[0], b[2] - a[2])
        if l > .05:
            self.L.box(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + h / 2 - .1, (a[2] + b[2]) / 2), (.2, h + .2, math.hypot(l, b[1] - a[1]) + .1), turn=(-math.degrees(math.atan2(b[1] - a[1], l)), toward((a[0], a[2]), (b[0], b[2])), 0), name='Rail')

    def _slopes(self, s):
        for q in self.flights + self.bridges:
            up = isinstance(q, Flight) and q.kind == 'stair' and q.body == 'ground'; m = max(2, round(q.L / .8)); V, f = [], []; t = q.tread if up else 0; w = q.w / 2 - (.02 if up else .0)
            for k, u in enumerate(np.linspace(0, q.L, m + 1)):
                p, d = at(q.line, u); n = np.array([d[1], -d[0]]) * w; hi = max(q.y0, q.y1) if up else 0; lo = min(q.y0, q.y1) if up else 0; y = q.y(u) if not up else min(hi, max(lo, q.y(u + t if q.y1 > q.y0 else u - t))); V += [(p[0] - n[0], y + .012, p[1] - n[1]), (p[0] + n[0], y + .012, p[1] + n[1])]
                if k:
                    a = 2 * k; f.append((a - 2, a, a + 1, a - 1))
            s.mesh(np.array(V), f, 'tStep', orient=False)


def lip(shut, a, b):
    """Where the way from a (outside a shape) to b (inside it) meets its edge."""
    a, b = np.array(a, float), np.array(b, float); lo, hi = 0.0, 1.0
    for _ in range(12):
        t = (lo + hi) / 2; lo, hi = (lo, t) if contains_xy(shut, *(a + (b - a) * t)) else (t, hi)
    return tuple(a + (b - a) * lo)


def _left(line, s):
    """The way to the left of a line, s metres along (into the floor, for an edge)."""
    _, d = at(line, s); return np.array([-d[1], d[0]])
