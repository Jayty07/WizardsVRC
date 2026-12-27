"""What stands along a street (ways.py): houses out of the town's kits (Models/Town), lamps, trees, and the odds and ends that say somebody lives here."""
import math

import numpy as np
from shapely import contains_xy
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union

import fill
from ways import KERB, at, length, toward, walk, yaw

# how many ground floors, upper floors and roofs each kit has (WizardsVRCSceneBuilder.Houses.cs has the same table)
KITS = dict(Timber=(3, 3, 3), Petal=(3, 2, 3), Quay=(3, 2, 3), Kiln=(3, 2, 3), Lodge=(2, 1, 2), Grim=(3, 2, 3), Front=(3, 2, 2), Pueblo=(3, 1, 3), Rust=(3, 3, 5))
GROUND, UPPER = 4.0, 3.5
# where each ground floor has its door (x) and windows, so that nothing's put down before them: (x, half its width, 1 = a door)
FRONTS = dict(Timber_G0=((.3, .95, 1), (-2.35, 1.2, 0), (2.75, 1.1, 0)), Timber_G1=((-1.35, 1.95, 1), (1.75, .95, 1)), Timber_G2=((-1.7, 1.5, 1), (1.9, 1.4, 0)), Petal_G0=((0, 1.35, 1), (-2.5, 1.2, 0), (2.5, 1.2, 0)), Petal_G1=((-1.7, 2.0, 1), (2.2, 1.2, 0)),
              Petal_G2=((0, 1.2, 0), (-2.7, .7, 0), (2.7, .7, 0)), Lodge_G0=((1.5, 1.6, 1), (-1.7, 1.4, 0)), Lodge_G1=((0, .8, 0), (-2, 1.2, 0), (2, 1.2, 0)), Quay_G0=((0, 2.5, 1),), Quay_G1=((-2.4, 1.0, 1), (.1, 1.3, 0), (2.6, 1.3, 0)), Quay_G2=((2.6, 1.0, 1), (-1.15, 2.3, 1)),
              Kiln_G0=((-1.4, 1.9, 1), (2.0, 1.0, 1)), Kiln_G1=((-2, 1.3, 0), (2, 1.3, 0)), Kiln_G2=((0, 3.6, 1),), Grim_G0=((0, 1.3, 1), (-2.4, .55, 0), (2.4, .55, 0)), Grim_G1=((-2.2, .9, 0), (0, .9, 0), (2.2, .9, 0)), Grim_G2=((0, 2.5, 1),),
              Front_G0=((0, 1.1, 1), (-2.3, .9, 0), (2.3, .9, 0)), Front_G1=((0, 1.2, 1), (-2.6, .9, 0), (2.6, .9, 0)), Front_G2=((-2.5, 1.1, 1), (1.2, 1.9, 0)), Pueblo_G0=((.2, 1.1, 1), (-2.4, .6, 0), (2.6, .6, 0)), Pueblo_G1=((-1.6, 1.6, 1), (1.8, .6, 0)), Pueblo_G2=((1.4, .9, 1), (-2.2, .6, 0)), Rust_G0=((0, 1.4, 1), (-2.6, .8, 0), (2.6, .8, 0)), Rust_G1=((2.75, 1.0, 1), (-.9, 2.6, 1)), Rust_G2=((0, 2.9, 1),))
# where you sit on a thing: (x, z, how high, which way)
SEATS = {'Castle/Bench': ((-.42, .05, .48, 0), (.42, .05, .48, 0)), 'Room/SeatBench': ((0, 0, .48, 0),), 'Room/GardenBench': ((-.4, .05, .46, 0), (.4, .05, .46, 0)), 'Starfall/Bench2': ((-.45, .05, .46, 0), (.45, .05, .46, 0)), 'Archrock/PlankBench': ((-.45, .05, .46, 0), (.45, .05, .46, 0)), 'Archrock/StationBench': ((-.6, .05, .46, 0), (.6, .05, .46, 0)), 'Archrock/RockChair': ((0, .05, .46, 0),),
             'Bigdig/Bench0': ((-.45, .05, .46, 0), (.45, .05, .46, 0)), 'Bigdig/Bench1': ((-.45, .05, .46, 0), (.45, .05, .46, 0)), 'Bigdig/Bench2': ((-.45, .05, .46, 0), (.45, .05, .46, 0)), 'Room/LogSeat': ((0, 0, .46, 0),)}
# the windows of each upper floor that flowers can hang under: (x, the sill's height)
UPPERS = dict(Timber_U0=((-1.55, .95), (1.55, .95)), Timber_U1=((2.15, .95),), Timber_U2=((-2.6, 1.25), (-.87, 1.25), (.87, 1.25), (2.6, 1.25)), Petal_U0=((-1.9, 1.0), (1.9, 1.0)), Quay_U0=((-2.0, 1.0), (2.0, 1.0)), Kiln_U0=((-2.0, 1.0), (2.0, 1.0)), Front_U0=((-2.2, 1.0), (2.2, 1.0)))


def pick(kit, part, n, roll):
    return 'Town/%s_%s%s' % (kit, part, '' if n < 2 else min(n - 1, int(roll * n)))


def houses(w, kit, walls, roofs, paints, glass='#ffd080*0.9', trims=('Beams',), stones=('Footing',), back=True, lit=.82, only=None):
    """Raises every house the plan has (Way.terrace): its front to the street, sides where they show, a crooked roof of its own."""
    L = w.L; L.group = 'Houses'; G, U, R = KITS[kit]; steps = unary_union([w.stair_] + [q.P for q in w.bridges]); close = lambda e, along, wide, o: LineString([tuple(e - along * wide / 2 + o * .7), tuple(e + along * wide / 2 + o * .7)]).distance(steps) < 1.0
    for i, h in enumerate(w.houses_):
        if h.get('up') is None or h.get('built') or only is not None and h['floor'] not in only:
            continue
        h['built'] = True; r = h['roll']; a, b = np.array(h['a']), np.array(h['b']); n = np.array(h['n']); u = (b - a) / (np.linalg.norm(b - a) + 1e-9); t = yaw(n); y = h['y']; up = h['up']; W, D = h['w'], h['d']; f = (a + b) / 2; c = f - n * D / 2; s = W / 8; top = GROUND + UPPER * up; h['top'] = y + top; h['c'] = c; h['yaw'] = t
        wear = dict(Wall=walls[int(r[0] * len(walls))], Roof=roofs[int(r[1] * len(roofs))], Trim=trims[int(r[5] * len(trims))], Stone=stones[int(r[5] * len(stones))], Glass=glass, Paint=paints[int(r[2] * len(paints))], Neon='#ff4fae*0.4'); h['wear'] = wear

        def put(model, p, turn, scale):
            k = {q.lstrip('@'): wear[q.lstrip('@')] for q in fill.slots(model) if q.lstrip('@') in wear}; L.put(model, (p[0], p[2], p[1]), turn, scale, **k)
        g = pick(kit, 'G', G, r[3]); h['front'] = g.split('/')[1]; put(g, (*f, y), t, (s, 1, min(1, s)))
        h['ups'] = []; h['kit'] = kit
        for k in range(up):
            q = (r[4] * 7.3 + k * .37 + i * .11) % 1; m = pick(kit, 'U', U, q / lit) if q < lit else 'Town/%s_C' % kit; h['ups'].append(m.split('/')[1]); put(m, (*f, y + GROUND + UPPER * k), t, (s, 1, min(1, s)))
        for side in (-1, 1):                                # (hidden as high as the house next door goes)
            e = f + u * side * W / 2 - n * D / 2; o = u * side; nb = next((g_ for g_ in w.houses_ if g_ is not h and g_['P'].buffer(.4).contains(Point(*(e + o * .9))) and abs(g_['y'] - y) < .3 and abs(np.dot(g_['n'], n)) > .93), None); hid = GROUND + UPPER * nb['up'] if nb is not None and nb.get('up') is not None else 0
            if hid < 1:
                put('Town/%s_B' % kit, (*e, y), yaw(o), (D / 8, 1, 1))
            tight = any(g_ is not h and g_['P'].distance(Point(*(e + o * 1.7))) < 1.9 for g_ in w.houses_) or close(e, n, D, o)          # (nothing juts out at a neighbour's elbow, nor over a stair or a bridge)
            for k in range(up):
                if GROUND + UPPER * (k + 1) > hid + .1:
                    q = (r[4] * 3.1 + k * .53 + side * .2) % 1; put(pick(kit, 'U', U, q * 2.4) if q < .4 and not tight else 'Town/%s_C' % kit, (*e, y + GROUND + UPPER * k), yaw(o), (D / 8, 1, 1))
        if back:
            e = f - n * D; flat = close(e, u, W, -n); put('Town/%s_B' % kit, (*e, y), t + 180, (s, 1, 1)); [put('Town/%s_%s' % (kit, 'C' if (k + i) % 3 or flat else 'U' + ('0' if U > 1 else '')), (*e, y + GROUND + UPPER * k), t + 180, (s, 1, 1)) for k in range(up)]
        across = (int(r[1] * 97) + i) % 2; sx, sz = (D / 8, W / 8) if across else (W / 8, D / 8); put(pick(kit, 'R', R, (r[2] * 5.7) % 1), (*c, y + top), t + (90 if across else 0) + (180 if r[4] > .5 else 0), (sx, min(1.15, max(sx, sz)), sz)); L.box((c[0], y + (top + 2) / 2, c[1]), (W, top + 2, D), yaw=t, name='House'); kit == 'Front' and put('Town/Front_F%d' % int(r[3] * 3.99), (*(f + n * .02), y + top), t, (s, 1, min(1, s)))


def signs_of(h):
    """Where a house's door is: (place in front of it, the way it faces, (half its width))."""
    out = []; n = np.array(h['n']); f = (np.array(h['a']) + np.array(h['b'])) / 2; right = np.array([n[1], -n[0]])
    for x, half, door in FRONTS.get(h.get('front'), ()):
        out.append((f + right * x * h['w'] / 8, h['yaw'], half * h['w'] / 8, door))
    return out


class Dress:
    """Puts things down where there's room: keeps off roads, stairs, doors, people, and whatever's been put down already."""
    def __init__(self, w, seed=0):
        self.w, self.g, self.at_, self.n = w, np.random.default_rng(seed + 31), [], 0; self.no = unary_union([w.mouths(1.0), w.gateway(), w.lanes()])
        for h in w.houses_:
            for p, t, half, door in signs_of(h):
                if door:
                    n = np.array(h['n']); self.hold(p + n * 1.0, half + .35)

    def hold(self, p, r):
        self.at_.append((float(p[0]), float(p[1]), float(r)))

    def free(self, p, r):
        return all((p[0] - x) ** 2 + (p[1] - z) ** 2 > (r + q) ** 2 for x, z, q in self.at_)

    def put(self, model, p, t=0.0, r=.6, y=None, scale=1.0, solid=None, hold=True, group='Dress', **k):
        """At p on whatever floor's there."""
        L = self.w.L; y = self.w.y(*p) if y is None else y
        if y is None:
            y = float(self.w.height(np.array([p[0]]), np.array([p[1]]))[0])
        L.group = group; has = fill.slots(model); L.put(model, (p[0], y, p[1]), t, scale, solid=solid, **{q: v for q, v in k.items() if q in ('loose', 'name', 'turn') or q in has or '@' + q in has}); self.n += 1
        if hold:
            self.hold(p, r)

    def verge(self, f, side=.75):
        """The line down the middle of a floor's pavement: [(x, z)] rings, the road on the left... (kerb lamps and trees stand along it)."""
        out = []
        for p in ([f.R] if f.R.geom_type == 'Polygon' else list(f.R.geoms)):
            q = p.buffer(side); q = q if q.geom_type == 'Polygon' else max(q.geoms, key=lambda a: a.area); out.append(list(q.exterior.coords))
        return out

    def lamps(self, f, model, every=15.0, glow='#ffc870*1', light='#ffb860', reach=13, strong=1.5, high=3.5, solid=.35, side=.62, turn=180, **k):
        """Lamps along the kerb, their light over the road."""
        w = self.w; n0 = 0
        for c in self.verge(f, side):
            l = length(c); m = max(1, round(l / every))
            for i in range(m):
                p, d = at(c, l * (i + .5) / m)
                if not contains_xy(f.V, *p) or contains_xy(self.no, *p) or not self.free(p, .45):
                    continue
                n = np.array([d[1], -d[0]]); road = np.array(f.R.exterior.interpolate(f.R.exterior.project(Point(*p))).coords[0] if f.R.geom_type == 'Polygon' else p) - p; t = yaw(road) if np.linalg.norm(road) > .05 else yaw(-n); self.put(model, p, t + turn, .5, solid=solid, Glow=glow, group='Lamps', **k); y = f.y + KERB; w.L.group = 'Lamps'; w.L.lamp((p[0], y + high, p[1]), light, reach, strong); n0 += 1
        return n0


    # ---- things by the armful. An item: 'Family/Model', or (that, dict of its slots and: sc size (one, or low and high), solid, low (metres off the ground), out (faces outward), often (how often it's picked), turn (extra degrees), any (any way round))
    OWN = ('sc', 'solid', 'low', 'out', 'often', 'turn', 'any', 'tall', 'loose', 'name', 'pad')

    def _items(self, items):
        out = []
        for q in items:
            m, k = q if isinstance(q, tuple) else (q, {}); lo, hi = (np.array(v, float) for v in fill.size(m)); out.append((m, k if lo[1] > -.2 * (hi[1] - lo[1]) or 'low' in k else dict(k, low=-lo[1]), hi - lo, (lo + hi) / 2))          # (one that hangs from its shelf stands on its foot here)
        w = np.array([k.get('often', 1.0) for _, k, _, _ in out]); return out, w / w.sum()

    def _size(self, q):
        sc = q[1].get('sc', (.92, 1.1)); return float(self.g.uniform(*sc)) if isinstance(sc, tuple) else float(sc)

    def _lay(self, q, p, t, y, sc, group):
        """Puts one down with its middle at p. (Things a wizard would stub a toe on are solid, big ones all through.)"""
        m, k, size, mid = q; t = t + k.get('turn', 0) + (180 if k.get('out') else 0); a = math.radians(t); o = np.array([mid[0] * math.cos(a) + mid[2] * math.sin(a), mid[2] * math.cos(a) - mid[0] * math.sin(a)]) * sc; W, D, H = size[0] * sc, size[2] * sc, size[1] * sc; solid = k.get('solid', .9 if H > .45 and min(W, D) > .22 else None)
        s = {q_: (v[int(self.g.integers(len(v)))] if isinstance(v, (list, tuple)) else v) for q_, v in k.items() if q_ not in self.OWN or q_ in ('loose', 'name')}
        self.put(m, (p[0] - o[0], p[1] - o[1]), t, max(W, D) / 2, y=y + k.get('low', 0), scale=sc, solid=solid, hold=False, group=group, **s)
        for x, z, h, turn in SEATS.get(m, ()):              # (somewhere to sit)
            self.w.L.mark('seat', (p[0] - o[0] + (x * math.cos(a) + z * math.sin(a)) * sc, y, p[1] - o[1] + (z * math.cos(a) - x * math.sin(a)) * sc), t + turn, h=h * sc)

    def fronts(self, f, items, share=.72, gap=(.25, 1.6), seed=0, group='Fronts'):
        """Along the house fronts of a floor, backs to the wall, never before a door: what each house keeps on its step."""
        w, g = self.w, self.g; Q, W = self._items(items); n0 = self.n; edge = fill_marks(w)
        for h in w.houses_:
            if h['floor'] != f.name or h.get('front') is None:
                continue
            n = np.array(h['n']); m = (np.array(h['a']) + np.array(h['b'])) / 2; right = np.array([n[1], -n[0]]); half = h['w'] / 2 - .25; D = sorted((x * h['w'] / 8, r * h['w'] / 8, d) for x, r, d in FRONTS.get(h['front'], ())); s = -half + g.uniform(*gap) * .5
            while s < half - .35:
                door = next(((x, r) for x, r, d in D if d and x - r - .15 < s < x + r + .15), None)
                if door:
                    s = door[0] + door[1] + .2; continue
                stop = min([x - r - .15 for x, r, d in D if d and x > s] + [half]); q = Q[int(g.choice(len(Q), p=W))]; sc = self._size(q); wide, deep = q[2][0] * sc, q[2][2] * sc
                if q[1].get('turn', 0) % 180:
                    wide, deep = deep, wide
                if g.random() > share or s + wide > stop:
                    s += g.uniform(.5, 1.1) if s + wide <= stop else max(.4, wide * .3); continue
                win = any(not d and x - r < s + wide and x + r > s for x, r, d in D)
                if win and q[2][1] * sc > 1.15 or q[2][1] * sc > 3.4:
                    s += .35; continue
                p = m + right * (s + wide / 2) + n * (deep / 2 + .14); r = max(wide, deep) / 2
                if deep > 1.9 or not contains_xy(f.A, *(p + n * deep / 2)) or contains_xy(f.R, *(p + n * (deep / 2 + .9))) or contains_xy(self.no, *p) or not self.free(p, r * .8) or any(math.hypot(p[0] - a, p[1] - b) < c + r for a, b, c in edge):
                    s += .5; continue
                self._lay(q, p, h['yaw'], h['y'] + (.24 if h['kit'] == 'Front' else 0), sc, group); self.hold(p, r); s += wide + g.uniform(*gap)          # (a boardwalk's that much higher)
        return self.n - n0

    def rails(self, f, items, every=(3.0, 7.0), group='Rails', kinds=('drop', 'level', 'bank'), inset=.62):
        """Along the rails and banks of a floor, backs to them (or, 'out', looking over)."""
        w, g = self.w, self.g; Q, W = self._items(items); n0 = self.n; edge = fill_marks(w)
        for r_ in w.runs:
            if r_['floor'] != f.name or r_['what'] not in kinds:
                continue
            l = length(r_['line']); s = g.uniform(1.0, 2.6)
            while s < l - 1.0:
                q = Q[int(g.choice(len(Q), p=W))]; sc = self._size(q); wide, deep = q[2][0] * sc, q[2][2] * sc; p, d = at(r_['line'], s + wide / 2); n = np.array([-d[1], d[0]]); c = p + n * (inset + deep / 2); r = max(wide, deep) / 2; s += wide + g.uniform(*every)
                if not contains_xy(f.A, *(c + n * deep / 2)) or f.pave and contains_xy(f.R, *(c + n * (deep / 2 + .8))) or contains_xy(self.no, *c) or not self.free(c, r * .85) or any(math.hypot(c[0] - a, c[1] - b) < e + r for a, b, e in edge):
                    continue
                self._lay(q, c, yaw(n), r_['y'], sc, group); self.hold(c, r)
        return self.n - n0

    def kerbs(self, f, items, every=(5.0, 11.0), side=.78, group='Kerbs'):
        """Along the kerb, on the pavement side: trees in tubs, posts, planters."""
        w, g = self.w, self.g; Q, W = self._items(items); n0 = self.n; edge = fill_marks(w)
        for c in self.verge(f, side):
            l = length(c); s = g.uniform(0, 4)
            while s < l:
                q = Q[int(g.choice(len(Q), p=W))]; sc = self._size(q); p, d = at(c, s); r = max(q[2][0], q[2][2]) * sc / 2; r = min(r, .6) if q[2][1] * sc > 2.2 else r; s += g.uniform(*every)
                if r > 1.0 or not contains_xy(f.V, *p) or contains_xy(self.no, *p) or not self.free(p, r + .1) or any(math.hypot(p[0] - a, p[1] - b) < e + r for a, b, e in edge) or contains_xy(f.R.buffer(max(0, r - .1)), *p):
                    continue
                self._lay(q, p, yaw(np.array([-d[1], d[0]])), f.y + KERB, sc, group); self.hold(p, r + .1)
        return self.n - n0

    def scatter(self, poly, y, items, gap=1.5, most=60, ways=(), edge=.35, group='Yards', face=None, clear=1.15):
        """Fills a piece of ground (a court, a garden): each thing goes where it's emptiest, until nowhere's further than 'gap' from something. ways: lines kept clear."""
        if poly.is_empty:
            return 0
        w, g = self.w, self.g; Q, W = self._items(items); n0 = self.n; x0, z0, x1, z1 = poly.bounds; X, Z = np.meshgrid(np.arange(x0, x1 + .01, .4), np.arange(z0, z1 + .01, .4)); P = np.stack([X.ravel(), Z.ravel()], 1); P = P[contains_xy(poly, P[:, 0], P[:, 1])]
        if not len(P):
            return 0
        rim = poly.boundary; D = np.array([rim.distance(Point(*p)) for p in P]) - edge + .5; stay = [LineString(l).buffer(clear) if len(l) > 1 else Point(*l[0]).buffer(clear) for l in ways]; stay = unary_union(stay + [self.no]) if stay else self.no; K = np.array([stay.distance(Point(*p)) for p in P]) if not stay.is_empty else np.full(len(P), 9.0)
        for a, b, r in self.at_ + fill_marks(w):
            if x0 - 6 < a < x1 + 6 and z0 - 6 < b < z1 + 6:
                D = np.minimum(D, np.hypot(P[:, 0] - a, P[:, 1] - b) - r)
        D = np.minimum(D, K); mid = np.array([poly.centroid.x, poly.centroid.y]); k = 0
        while k < most and len(P):
            i = int(np.argmax(D)); room = D[i]
            if room < gap * .5:
                break
            p = P[i]; fits = [j for j, q in enumerate(Q) if max(q[2][0], q[2][2]) / 2 * .95 < room - .08]
            if not fits:
                D[np.hypot(P[:, 0] - p[0], P[:, 1] - p[1]) < .7] = 0; continue
            big = max(max(Q[j][2][0], Q[j][2][2]) for j in fits); c = np.array([W[j] * (1.0 if max(Q[j][2][0], Q[j][2][2]) > big * .45 else .25) for j in fits]); q = Q[fits[int(g.choice(len(fits), p=c / c.sum()))]]; sc = self._size(q); r = max(q[2][0], q[2][2]) * sc / 2; t = g.uniform(0, 360) if q[1].get('any') else yaw((face if face is not None else mid) - p) + g.uniform(-14, 14); self._lay(q, p, t, y, sc, group); self.hold(p, r); D = np.minimum(D, np.hypot(P[:, 0] - p[0], P[:, 1] - p[1]) - r); k += 1
        return self.n - n0

    def court(self, f, items, gap=1.6, most=60, **k):
        """Fills a court (or a square's pavement), its ways through kept clear."""
        w = self.w; ends = [q.end(far)[0] for q in w.flights + w.bridges for far in (0, 1) if q.on[far] == f.name]; P = f.V if f.pave else f.R; c = P.centroid; ways = [[tuple(e), (c.x, c.y)] for e in ends] if not f.pave else []; return self.scatter(P if not hasattr(P, 'geoms') else max(P.geoms, key=lambda a: a.area), f.y + (KERB if f.pave else 0), items, gap, most, ways, **k)

    def walls(self, f, lamp='Street/WallLantern', lamps=.8, boxes=('Ways/SillBox0', 'Ways/SillBox1'), box=.55, ivy=('Green/Ivy0', 'Green/Ivy1'), climb=.22, bits=(), bit=.3, flags=(), flag=.18, glow='#ffc070*1', light='#ffb060', **k):
        """What hangs on the fronts of a floor's houses: a lamp by the door, flowers under the windows, ivy up a corner, a flag off an upper floor."""
        w, L, g = self.w, self.w.L, self.g; n0 = self.n; F_ = UPPERS
        for h in w.houses_:
            if h['floor'] != f.name or h.get('front') is None:
                continue
            n = np.array(h['n']); m = (np.array(h['a']) + np.array(h['b'])) / 2; right = np.array([n[1], -n[0]]); sc = h['w'] / 8; y = h['y']; t = h['yaw']; L.group = 'Walls'; full = []

            def hang(model, x, up, out=.06, s_=1.0, loose=False, name='', **q):
                has = fill.slots(model); p = m + right * x + n * out; L.put(model, (p[0], y + up, p[1]), t, s_, loose=loose, name=name, **{a: (v[int(g.integers(len(v)))] if isinstance(v, (list, tuple)) else v) for a, v in {**k, **q}.items() if a in has or '@' + a in has}); self.n += 1; full.append(x)
            for x, r, door in FRONTS.get(h['front'], ()):
                if door and lamp and g.random() < lamps and abs(x * sc) + r * sc + .35 < h['w'] / 2:
                    side = 1 if x <= 0 else -1; hang(lamp, x * sc + side * (r * sc + .28), 2.55, Globe=glow, Glow=glow); p = m + right * (x * sc) + n * 1.2
                    if g.random() < .5:
                        L.lamp((p[0], y + 2.6, p[1]), light, 7, .9)
                elif not door and boxes and g.random() < box:
                    hang(boxes[int(g.integers(len(boxes)))], x * sc, 1.02 if h['kit'] != 'Rust' else .8, s_=(min(1.25, r * sc), 1, 1))
            for i, u in enumerate(h.get('ups', ())):
                for x, up in F_.get(u, ()):
                    if boxes and g.random() < box:
                        hang(boxes[int(g.integers(len(boxes)))], x * sc, GROUND + UPPER * i + up - .12, s_=(.95, 1, 1))
                if flags and g.random() < flag:
                    hang(flags[int(g.integers(len(flags)))], g.uniform(-.2, .2) * h['w'], GROUND + UPPER * i + 3.0, .12)
            if ivy and g.random() < climb:
                hang(ivy[int(g.integers(len(ivy)))], g.choice([-1, 1]) * (h['w'] / 2 - .85), 0, .04, s_=(1, g.uniform(.8, 1.15), 1))
            if bits and g.random() < bit:
                x = g.uniform(-.35, .35) * h['w']
                if all(abs(x - q) > 1.3 for q in full) and all(abs(x - a * sc) > r * sc + .8 for a, r, d in FRONTS.get(h['front'], ())):
                    hang(bits[int(g.integers(len(bits)))], x, 2.1, .05)
        return self.n - n0

    def afloat(self, items, n=10, group='Afloat', seed=0, edge=1.6):
        """Things on the water: moored, or bobbing."""
        w, g = self.w, np.random.default_rng(seed + 71); Q, W = self._items(items); done = []
        for poly, y, bed in w.waters:
            P = poly.buffer(-edge); x0, z0, x1, z1 = P.bounds if not P.is_empty else (0, 0, 0, 0); k = 0
            for _ in range(n * 12):
                p = g.uniform((x0, z0), (x1, z1)); q = Q[int(g.choice(len(Q), p=W))]; sc = self._size(q); r = max(q[2][0], q[2][2]) * sc / 2
                if k >= n or P.is_empty:
                    break
                if not contains_xy(P, *p) or any(math.hypot(p[0] - a, p[1] - b) < r + c + .5 for a, b, c in done):
                    continue
                done.append((*p, r)); k += 1; self._lay(q, p, g.uniform(0, 360), y, sc, group)
        return len(done)

    def lots(self, items, trees=(), gap=1.5, deep=7.0, most=9, group='Lots'):
        """The gardens in the gaps between houses, where a rail or a hedge runs along the pavement."""
        w = self.w; n0 = self.n; taken = unary_union([h['P'].buffer(.5) for h in w.houses_] + [f.A.buffer(.8) for f in w.floors.values()] + [q.P.buffer(.8) for q in w.flights + w.bridges] + [p.buffer(.6) for p, _, _ in w.waters] + [w.mountain()] or [Polygon()])
        for r in w.runs:
            if r['what'] != 'level' or length(r['line']) < 3.0:
                continue
            P = np.array(walk(r['line'], 1.0)); d = P[-1] - P[0]; n = np.array([d[1], -d[0]]) / (np.linalg.norm(d) + 1e-9); lot = Polygon([tuple(p) for p in P] + [tuple(p + n * deep) for p in P[::-1]]).buffer(0).difference(taken); lot = lot if lot.geom_type == 'Polygon' else max(getattr(lot, 'geoms', [Polygon()]), key=lambda a: a.area)
            if lot.is_empty or lot.area < 6:
                continue
            c = np.array([lot.centroid.x, lot.centroid.y]); y = float(w.height(np.array([c[0]]), np.array([c[1]]))[0])
            if abs(y - r['y']) < .4:
                self.scatter(lot.buffer(-.2), y, list(trees) + list(items) if len(trees) else items, gap, most, group=group, face=(P[0] + P[-1]) / 2)
        return self.n - n0

    def air(self, kinds, n, over=None, high=(7.2, 13.0), group='Air', seed=0):
        """Loose things over the roads (or a shape of your own), clear of the fights. kinds: (model, what it does: a charm's name, its slots and sc)."""
        w, g = self.w, np.random.default_rng(seed + 61); F = [f for f in w.floors.values()] if over is None else over; made = 0; gate = w.gateway(); A = np.array([f.A.area for f in F])
        while made < n:
            f = F[int(g.choice(len(F), p=A / A.sum()))]; x0, z0, x1, z1 = f.A.bounds; p = g.uniform((x0 - 3, z0 - 3), (x1 + 3, z1 + 3))
            if not contains_xy(f.A.buffer(3), *p) or contains_xy(gate, *p):
                continue
            m, charm, k = kinds[int(g.integers(len(kinds)))]; k = dict(k); sc = k.pop('sc', (.8, 1.3)); sc = float(g.uniform(*sc)) if isinstance(sc, tuple) else sc; hi = k.pop('high', high); has = fill.slots(m); w.L.group = group; w.L.put(m, (p[0], f.y + g.uniform(*hi), p[1]), g.uniform(0, 360), sc, loose=True, name=charm, **{q: (v[int(g.integers(len(v)))] if isinstance(v, (list, tuple)) else v) for q, v in k.items() if q in has or '@' + q in has}); made += 1
        return made


def fill_marks(w):
    """What the marks keep clear: [(x, z, r)], and the way in front of each."""
    out = []
    for m in w.marks:
        out.append((m['x'], m['z'], m['room']))
        if m['kind'] in ('npc', 'point', 'cache', 'dig', 'sigil'):
            a = math.radians(m['yaw']); out.append((m['x'] + math.sin(a) * (m['room'] + .6), m['z'] + math.cos(a) * (m['room'] + .6), .8))
    return out


# ------------------------------------------------------------------ what a street's surfaces are
def shade(c, k):
    """A colour made lighter or darker."""
    r, g, b = (int(c[i:i + 2], 16) for i in (1, 3, 5)); return '#%02x%02x%02x' % tuple(max(0, min(255, round(v * k))) for v in (r, g, b))


def mix(a, b, t):
    p, q = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b)); return '#%02x%02x%02x' % tuple(round(x + (y - x) * t) for x, y in zip(p, q))


def surfaces(L, road=('Terrain/Cobble', '#c8b4bc', 2.4), walk=('Terrain/Flagstone', '#d8c8cc', 2.6), wall=('Terrain/StoneWall', '#b8a4b4', 2.6), rock=('Terrain/MountainRock', '#a08c94', 6.0), lawn=('Terrain/Grass', '#8fb070', 3.2), yard=('Terrain/Dirt', '#a08878', 3.0),
             trim=('Hub/CastleStone', '#f0dce0', 2.8), wood=('Street/Timber', '#8a6450', 1.4), metal=('Street/Metal', '#6a6470', 2.0), court=None, path=None, **more):
    """The tiles the ground's own models wear (ways_ground.TILES), and what goes with them."""
    t = L.tile; sh = lambda q, k, m=1.0: (q[0], shade(q[1], k), q[2] * m); court = court or ('Hub/Herringbone', shade(walk[1], .95), 2.6); path = path or sh(road, 1.05, .8)
    S = dict(Road=road, Gutter=sh(road, .72, .8), Kerb=sh(trim, .95, .45), Walk=walk, Step=sh(walk, 1.08), Riser=sh(wall, .78, .5), Court=court, Lawn=lawn, Yard=yard, Bed=sh(rock, .55), Wall=wall, Rock=rock, Trim=trim, Metal=metal, Wood=wood, Plank=('Hub/Decking', shade(wood[1], 1.35), 2.4), Deck=('Terrain/DeckPlate', '#a89c98', 2.6), Under=sh(wall, .55),
             Inlay=('Hub/RingPave', '#ffffff', 3.0), Inlay2=('Hub/StarMosaic', '#ffffff', 4.0), Path=path, Sand=('Terrain/DesertSand', '#f0d8a8', 3.2), Snow=('Terrain/MountainSnow', '#eef4ff', 4.0), Soil=('Terrain/Dirt', '#7a5c4c', 2.4), Glass=('Hub/Marble', '#a8d8e8', 3.0)); S.update({k: v for k, v in more.items() if isinstance(v, tuple)})
    for k, (pic, c, m, *g) in S.items():
        t('W' + k, pic, c, m, *(g or [0]))
    L.wear(**{k: 'W' + k for k in S}); t('Water', 'Hub/Ripple', '#6fd0f0', 3.0, .25); L.wear(Water='Water'); t('Lava', 'Hub/Lode', '#ffb070', 5.0, .75); L.wear(Lava='Lava'); t('CactusT', 'Street/Cactus', '#9ac078', 1.2); L.wear(Skin='CactusT')
    # what the things on it wear
    t('Beams', 'Street/Timber', shade(wood[1], 1.05), 1.4); t('Footing', 'Terrain/StoneWall', shade(wall[1], 1.02), 1.8); t('Bark', 'Street/Bark', '#9a7460', 1.4); t('Leaves', 'Street/Leaves', '#7aa85a', 2.2); t('Needles', 'Street/Leaves', '#4a8a68', 1.8); t('HedgeT', 'Street/Hedge', '#6a9a58', 1.6); t('Gold', 'Hub/Marble', '#ffd070', 2.0, .12); t('Rugs', 'Hub/Woven', '#ffffff', 2.4)
    L.wear(Stone='Footing', Bark='Bark', Leaf='Leaves', Needle='Needles', Hedge='HedgeT', Gold='Gold', Cloth='Rugs', Floor='WWalk', Rail='WWood', Back='WWall', Adobe='WWall', Roof='WWood', Hull='WPlank', Side='WWall', Brick='WWall'); L.look.update(Leaf='#7ab050', Petal='#ff9ab8', Tuft='#8ab85a', Pot='#c87850', Glow='#ffd080*1', Glass='#ffd080*0.9', Paint='#a84848', Fabric='#6a5ad0', Globe='#ffd890*1', Crystal='#8ad0ff*0.6', Rock='#a8949c', Roof='#6a4a8a', Flame='#ffa040*1.2', Metal='#8a8490', Charm='#a8c8ff*1', Neon='#ff4fae*0.5')


def daylight(L, sun, light, sky, horizon, ground, bounce='#524084*0.3', fill=None, filllight=None, warm=None, skysun=None):
    for k, v in dict(sun=sun, sunlight=light, sky=sky, horizon=horizon, ground=ground, bounce=bounce, fill=fill, filllight=filllight, warm=warm, skysun=skysun).items():
        if v:
            L.say(k, v)


# ------------------------------------------------------------------ behind the street
def neighbours(w, kit, walls, roofs, paints, glass='#ffd080*0.7', every=(10.5, 16.0), storeys=(0, 2), most=90, seed=0, keep=.86, inset=5.2):
    """More of the town, up on the terraces behind: houses that look out over the ones in front. Seen, never reached."""
    L = w.L; L.group = 'Behind'; g = np.random.default_rng(seed + 77); G, U, R = KITS[kit]; busy = [(h['P'].centroid.x, h['P'].centroid.y, max(h['w'], h['d']) * .62) for h in w.houses_]; n0 = 0; walked = unary_union([w.ground_.buffer(3.5), w.stair_.buffer(3.0), w.mountain((-40, 46), 34, -6), w.spans(5.6)] + w.lonely); spots = []          # (lonely: where nobody's built, however good the view)
    for v, p in w.levels[1:]:
        q = p.buffer(-inset, quad_segs=3)
        for part in ([q] if q.geom_type == 'Polygon' else list(getattr(q, 'geoms', []))):
            if part.is_empty:
                continue
            for r in [part.exterior] + list(part.interiors):
                c = list(r.coords); c = c if r.is_ccw else c[::-1]; hole = r is not part.exterior; l = length(c); s = g.uniform(0, 5)
                while s < l:
                    a, d = at(c, s); n = np.array([d[1], -d[0]]) * (-1 if hole else 1); spots.append((v, a, n)); s += g.uniform(*every)
    order = list(g.permutation(len(spots))); w.behind_ = getattr(w, 'behind_', [])
    for i in order:
        v, a, n = spots[i]
        if n0 >= most or g.random() > keep:
            continue
        W, D = g.uniform(6.6, 9.0), g.uniform(6.8, 8.4); t = yaw(n); u = np.array([n[1], -n[0]]); C = np.array([a + u * e * W / 2 + n * f * D / 2 for e in (-1, 0, 1) for f in (-1, 0, 1)]); h = w.height(C[:, 0], C[:, 1])
        if not np.all(np.abs(h - v) < .06) or contains_xy(walked, a[0], a[1]) or any((a[0] - x) ** 2 + (a[1] - z) ** 2 < (r + max(W, D) * .58) ** 2 for x, z, r in busy):
            continue
        busy.append((a[0], a[1], max(W, D) * .6)); n0 += 1; up = int(g.integers(storeys[0], storeys[1] + 1)); top = GROUND + UPPER * up; wear = dict(Wall=walls[int(g.integers(len(walls)))], Roof=roofs[int(g.integers(len(roofs)))], Trim='Beams', Stone='Footing', Glass=glass, Paint=paints[int(g.integers(len(paints)))], Neon='#ff4fae*0.4')

        def put(model, p, turn, scale):
            L.put(model, (p[0], p[2], p[1]), turn, scale, **{q.lstrip('@'): wear[q.lstrip('@')] for q in fill.slots(model) if q.lstrip('@') in wear})
        for e, wide, o in ((n * D / 2, W, n), (u * W / 2, D, u), (-u * W / 2, D, -u), (-n * D / 2, W, -n)):
            put(pick(kit, 'G', G, g.random()) if o is n else 'Town/%s_B' % kit, (*(a + e), v), yaw(o), (wide / 8, 1, 1)); [put(pick(kit, 'U', U, g.random()) if o is n or g.random() < .3 else 'Town/%s_C' % kit, (*(a + e), v + GROUND + UPPER * k), yaw(o), (wide / 8, 1, 1)) for k in range(up)]
        w.behind_.append((*a, v, t, W, D, top, wear['Roof'])); across = g.random() < .5; put(pick(kit, 'R', R, g.random()), (*a, v + top), t + (90 if across else 0), ((D if across else W) / 8, max(W, D) / 8, (W if across else D) / 8)); kit == 'Front' and put('Town/Front_F%d' % g.integers(4), (*(a + n * D / 2), v + top), t, (W / 8, 1, 1))
    w.behind = busy; return n0


def woods(w, kinds, n=150, seed=0, scale=(.8, 1.5), away=2.6, tops=None, **k):
    """Trees on whatever ground nobody walks on, thicker further out."""
    L = w.L; L.group = 'Woods'; g = np.random.default_rng(seed + 99); busy = [(x, z, r) for x, z, r in getattr(w, 'behind', [])] + [(h['P'].centroid.x, h['P'].centroid.y, max(h['w'], h['d']) * .66) for h in w.houses_]; no = w.ground_.buffer(away).union(w.stair_.buffer(away)).union(w.mountain((-40, 46), 34, -6)); x0, z0, x1, z1 = w.outline.bounds; made = 0; O = w.outline.buffer(-3.5); wet = [p.buffer(1.5) for p, y, b in w.waters]
    for q in w.bridges:
        no = no.union(q.P.buffer(2.6))
    w.trees_ = getattr(w, 'trees_', [])
    X, Z = g.uniform(x0, x1, n * 14), g.uniform(z0, z1, n * 14); on = contains_xy(O, X, Z) & ~contains_xy(no, X, Z)
    for p in wet:
        on &= ~contains_xy(p, X, Z)
    X, Z = X[on], Z[on]; Y = np.stack([w.height(X + a, Z + b) for a, b in ((0, 0), (1.1, 0), (-1.1, 0), (0, 1.1), (0, -1.1))]); flat = np.nanmax(Y, 0) - np.nanmin(Y, 0) < .08
    for x, z, y, ok in zip(X, Z, Y[0], flat):
        if made >= n:
            break
        s = g.uniform(*scale); r = 1.7 * s
        if not ok or any((x - a) ** 2 + (z - b) ** 2 < (r + q) ** 2 for a, b, q in busy):
            continue
        m = kinds[int(g.integers(len(kinds)))]; m, ex = m if isinstance(m, tuple) else (m, {}); s *= ex.get('sc', 1.0); r = max(1.7 * s, ex.get('r', 0) * s); has = fill.slots(m)
        if ex.get('sc') and (any((x - a) ** 2 + (z - b) ** 2 < (r + q) ** 2 for a, b, q in busy) or contains_xy(no.buffer(r - 1.7), x, z)):
            continue          # (something bigger than a tree wants more room)
        busy.append((x, z, r)); made += 1; leaf = {**k, **ex}.get('Leaf', 'Leaves'); w.trees_.append((x, z, y, s, leaf if isinstance(leaf, str) else leaf[made % len(leaf)])); L.put(m, (x, y, z), g.uniform(0, 360), s * np.array([1, g.uniform(.9, 1.2), 1]), **{q: (v[int(g.integers(len(v)))] if isinstance(v, (list, tuple)) else v) for q, v in {**k, **ex}.items() if q in has or '@' + q in has})
    w.behind = busy; return made


# ------------------------------------------------------------------ over the street
def cord(L, a, b, sag, beads, every=1.5, group='Strings', **k):
    """A line hung between two places (x, y, z) with something on it. beads: models, by turns."""
    a, b = np.array(a, float), np.array(b, float); L.group = group; l = np.linalg.norm(b - a); n = max(4, round(l / 2.2)); P = [a + (b - a) * t - np.array([0, sag * 4 * t * (1 - t), 0]) for t in np.linspace(0, 1, n + 1)]
    for p, q in zip(P, P[1:]):
        d = q - p; m = np.linalg.norm(d); L.put('Street/Cord', (p + q) / 2, turn=(-math.degrees(math.asin(d[1] / m)), yaw((d[0], d[2])), 0), scale=(1, 1, m))
    m = max(1, round(l / every))
    for i in range(1, m):
        t = i / m; p = a + (b - a) * t - np.array([0, sag * 4 * t * (1 - t) + .02, 0]); q = beads[i % len(beads)]; q, ex = q if isinstance(q, tuple) else (q, {}); has = fill.slots(q); L.put(q, p, yaw((b[0] - a[0], b[2] - a[2])) + 90, 1.0 if 'sc' not in ex else ex['sc'], **{c: v for c, v in {**k, **ex}.items() if c in has or '@' + c in has})


def strings(w, f, beads, every=17.0, high=(7.6, 9.2), sag=1.2, seed=0, lit=None, **k):
    """Lines of lanterns (or washing, or flags) across a road from house to house."""
    g = np.random.default_rng(seed + 5); H = [h for h in w.houses_ if h['floor'] == f.name and h.get('top') and h['top'] - .5 > f.y + 6.9 + sag * .6]; done = []; n = 0
    for l in f.lines:
        s = g.uniform(6, 12); m = length(l)
        while s < m:
            p, d = at(l, s); r = np.array([d[1], -d[0]]); ends = []
            for side in (-1, 1):
                ray = LineString([tuple(p), tuple(p + r * side * 26)]); hit = [(ray.intersection(h['P']).distance(Point(*p)), h) for h in H if ray.intersects(h['P'])]
                if hit:
                    q, h = min(hit, key=lambda a: a[0]); y = min(h['top'] - .5, f.y + g.uniform(*high)); ends.append((*(p + r * side * (q - .05)), y))
            if len(ends) == 2 and all((p[0] - x) ** 2 + (p[1] - z) ** 2 > (every * .7) ** 2 for x, z in done):
                (x0, z0, y0), (x1, z1, y1) = ends; cord(w.L, (x0, y0, z0), (x1, y1, z1), sag, beads, **k); done.append(tuple(p)); n += 1
                if lit:
                    w.L.group = 'Strings'; w.L.lamp((p[0], (y0 + y1) / 2 - sag, p[1]), *lit)
            s += every * g.uniform(.8, 1.2)
    return n


# ------------------------------------------------------------------ a whole street at once
def dress(w, kit, walls, roofs, paints, fronts=(), kerbs=(), rails=(), lots=(), trees=(), courts=None, lamp='Land/LampTimber', storeys=(1, 3), over=None, houses_=True, near=True, rail='stone', wood=(), n_wood=150, glow='#ffc870*1', light='#ffb860', glass='#ffd080*0.9', every=15.0, bits=(), flags=(), hang=None, strings_=None, lit=None, air=(), n_air=170, share=.85, gap=(.2, 1.0), seed=1, before=None, under='pile', extra=None, behind=None, lamps=True, walls_=True, rise=None, build=None, own=None, **look):
    """Everything the streets have in common, in the order it has to be done: houses along the floors (over: {floor: how its own are; None for none}), the lie of the land, rails, then what stands on it all.
    before(w): set pieces that everything else keeps clear of. extra(d): what's only here, before the small things. Returns the Dress."""
    F, L, over = w.floors, w.L, over or {}
    if houses_:
        for i, f in enumerate(F.values()):
            k = over.get(f.name, {})
            if f.body == 'ground' and k is not None:
                w.terrace(f, seed=seed * 13 + i * 3, **{**dict(storeys=storeys), **k})
    w.country(**({'rise': rise} if rise else {}), seed=seed); w.raise_ground(rail, under)
    if build:
        build(w)
    if isinstance(kit, dict):                               # (a kit for some floors, another for the rest: walls and roofs then go by kit)
        for k in dict.fromkeys(kit.values()):
            houses(w, k, walls[k], roofs[k], paints, glass=glass, only=[f for f in F if kit.get(f, kit['']) == k], **look.get('house', {}))
        kit = kit['']; walls, roofs = walls[kit], roofs[kit]
    elif not build or look.get('both'):
        houses(w, kit, walls, roofs, paints, glass=glass, **look.get('house', {}))
    if near:
        neighbours(w, kit, walls, roofs, paints, seed=seed + 3, **(behind or {}))
    d = Dress(w, seed); d.wear = paints; before and before(w, d); paved = [f for f in F.values() if f.pave]; bare = [f for f in F.values() if not f.pave]
    if lamps:
        [d.lamps(f, lamp, every, *(own or {}).get(f.name, (glow, light))) for f in paved]
    extra and extra(w, d)
    import clear
    clear.room(w)
    for f in paved:
        fronts and d.fronts(f, fronts, share, gap); rails and d.rails(f, rails); kerbs and d.kerbs(f, kerbs)
    if walls_:
        for f in F.values():
            f.body == 'ground' and d.walls(f, bits=bits, flags=flags, **(hang or {}))
    for n, (items, gp) in (courts or {}).items():
        d.court(F[n], items, gp)
    lots and d.lots(lots, trees)
    wood and woods(w, wood, n_wood, seed + 2, **look.get('woods', {}))
    if strings_:
        for f in paved:
            strings(w, f, strings_, seed=len(f.name) + seed, lit=lit)
    air and d.air(air, n_air); return d


# ------------------------------------------------------------------ rails, and what stands on them
def siding(w, d, stock, line, y, off, a, b, cars=(), lead=1.0):
    """Track beside a road, off metres to its right, from a to b metres along it, and what stands on it (names in stock: {name: (model, how long it is or None, size, its slots)}; None: a gap to walk through)."""
    L = w.L; s = a; w.walked.add('Sight/Track')
    while s < b:
        p, u = at(line, s + 2); n = np.array([u[1], -u[0]]); q = p + n * off; L.group = 'Track'; L.put('Sight/Track', (q[0], y, q[1]), yaw(u), (1.0, 1, 1.03)); d.hold(q, 1.9); s += 4
    s = a + lead
    for c in cars:
        if c is None:
            s += 4.2; continue
        m, long_, sc, k = stock[c]; lo, hi = fill.size(m); long_ = long_ or (hi[2] - lo[2]) * sc + .9
        if s + long_ > b:
            break
        p, u = at(line, s + long_ / 2); n = np.array([u[1], -u[0]]); q = p + n * off; L.group = 'Trains'; mid = (hi[2] + lo[2]) / 2 * sc; has = fill.slots(m); L.put(m, (q[0] - u[0] * mid, y + .20, q[1] - u[1] * mid), yaw(u), sc, solid=True, **{x: v for x, v in k.items() if x in has}); s += long_


def sconces(w, q, model='Street/WallLantern', every=6.0, high=3.2, glow='#ffd080*1.2', light='#ffc070', reach=11, strong=1.5):
    """Lamps up both walls of a stair that goes through a house."""
    L = w.L; n0 = max(1, round(q.L / every))
    for i in range(n0):
        s = q.L * (i + .5) / n0; p, u = at(q.line, s); r = np.array([u[1], -u[0]]); y = q.y(s) + high
        for e in (-1, 1):
            c = p + r * e * (q.w / 2 - .04); L.group = 'Hung'; L.put(model, (c[0], y, c[1]), yaw(-r * e), 1.15, solid=None, Glow=glow)
        L.lamp((p[0], y + .8, p[1]), light, reach, strong)


def hung(w, d, model, x, z, y, scale=1.0, chain='Casino/Chain', long_=8.1, light='#ffd080', reach=22, strong=1.8, **k):
    """A chandelier on a chain from the ceiling (w.lid), its foot at y."""
    L = w.L; lo, hi = fill.size(model); top = y + hi[1] * scale - .15; up = w.lid.at(x, z) - top + .3; L.group = 'Hung'; L.put(model, (x, y, z), 17 * x, scale, solid=None, **k); up > .2 and L.put(chain, (x, top, z), 0, (1, up / long_, 1), solid=None); L.lamp((x, y - .6, z), light, reach, strong); w.walked |= {model, chain}


def billboard(w, d, p, y, to, k, text, sc=1.0, size=.62, **wear):
    """One of Bigdig's great lit boards at p, turned to a place, and what it says there (two or three short lines)."""
    L = w.L; q = np.array(to, float) - p; f = yaw(q); q /= np.linalg.norm(q); L.group = 'Yards'; L.put('Bigdig/Billboard%d' % (k % 4), (p[0], y, p[1]), f + 180, sc, solid=.6, **wear); L.mark('sign', (p[0] + q[0] * .24 * sc, y + 4.1 * sc, p[1] + q[1] * .24 * sc), f + 180, text=text, size=size * sc, bare=1); L.lamp((p[0] + q[0] * 3, y + 4.4 * sc, p[1] + q[1] * 3), '#ffd8a0', 10, 1.1); d.hold(p, 4.6 * sc)


# ------------------------------------------------------------------ castle walls instead of houses
def bays(w, high=(0, 2), turrets=.22, wear=None, warm=(), seed=0, feet=(0, 0, 1, 1, 2, 3, 4, 5, 6, 6, 7, 7), hang=True):
    """A castle's own walls (Models/Keep) round a floor, where a town would have houses: bays 9 m high and more, whatever's in them, a parapet over them, and a tower at a joint now and then."""
    L = w.L; g = np.random.default_rng(seed + 41); wear = wear or {}; H = [h for h in w.houses_ if h.get('up') is not None and not h.get('built')]

    def put(m, p, y, t, sc=(1, 1, 1), **k):
        L.group = 'Houses'; has = fill.slots(m); L.put(m, (p[0], y, p[1]), t, sc, **{a: v for a, v in {**wear, **k}.items() if a in has or '@' + a in has})
    towers, piers = [], []; steps = unary_union([w.stair_] + [q.P for q in w.bridges]); aside = lambda q, u, r: u * max(0.0, min(3.0, r - steps.distance(Point(*q))))          # (nothing's corner stands on a stair: it moves over, along its own wall)
    for i, h in enumerate(H):
        h['built'] = True; a, b = np.array(h['a']), np.array(h['b']); n = np.array(h['n']); u = (b - a) / (np.linalg.norm(b - a) + 1e-9); t = yaw(n); y = h['y']; W, D = h['w'], h['d']; f = (a + b) / 2; s = W / 8; k = max(1, int(g.integers(high[0], high[1] + 1))); top = 9 + 3 * k; h['top'] = y + top; h['c'] = f - n * D / 2; h['yaw'] = t; h['wear'] = dict(Roof=wear.get('Slate', '#3a3450')); foot = int(feet[int(g.integers(len(feet)))]); h['foot'] = foot
        put('Keep/Foot%d' % foot, f, y, t, (s, 1, 1)); [put('Keep/Rise%d' % (g.random() > .6), f, y + 9 + 3 * q, t, (s, 1, 1)) for q in range(k - 1)]; r = g.random(); put('Keep/Crown%d' % (0 if r < .46 else 1 if r < .68 else 2 if r < .84 else 3), f, y + top, t, (s, 1, 1)); put('Keep/Top%d' % (g.random() < .12), h['c'], y + top, t, (s, 1, D / 8))
        for o, wide, e in ((u, D, f + u * W / 2 - n * D / 2), (-u, D, f - u * W / 2 - n * D / 2), (-n, W, f - n * D)):
            if not any(q is not h and q['P'].buffer(.3).contains(Point(*(e + o * .8))) and q['y'] + 9 + 3 * high[1] > y + top for q in H):
                put('Keep/Back', e, y, yaw(o), (wide / 8 * (1.14 if o is not u and wide == W else 1), top, 1))
        for q in (a, b):                                    # (a pier where a row of them stops short)
            if min([float(np.hypot(*(q - np.array(o[e])))) for o in H if o is not h for e in ('a', 'b')] or [9]) > .9 and not any(np.hypot(*(q - o)) < 3.4 for o in piers):
                piers.append(q); c = q - n * 1.6 + aside(q, u if q is a else -u, 1.9); put('Keep/Quoin', c, y, t, (1, (top - 1.5) / 12, 1)); put('Keep/Pinnacle%d' % (g.random() < .4), c, y + top - 1.5, t); L.box((c[0], y + top / 2, c[1]), (3.3, top, 3.3), yaw=t, name='House')
        L.box((h['c'][0], y + top / 2, h['c'][1]), (W, top, D), yaw=t, name='House')
        if hang:
            at_ = lambda x, up, out: (f + np.array([n[1], -n[0]]) * x + n * out, y + up)
            if foot == 6:
                p, yy = at_(0, 0, 1.25); put('Keep/King%d' % g.integers(3), p, yy, t)
            elif foot == 7:
                q = g.random()
                if q < .5:
                    p, yy = at_(0, 8.25, .34); put('Keep/Banner%d' % g.integers(3), p, yy, t)
                else:
                    [put('Keep/Armour%d' % g.integers(3), *at_(e * 2.15, 0, 1.25), t - 8 * e) for e in (-1, 1)]
            elif foot in (0, 2) and g.random() < .4:
                p, yy = at_(2.1 if g.random() < .5 else -2.1, 7.7, .34); put('Keep/Cage', p, yy, t)
            elif g.random() < .35:
                p, yy = at_(2 if g.random() < .5 else -2, 2.55, .36); put('Keep/Creeper%d' % g.integers(2), p, yy, t)
            if g.random() < .7:
                p, yy = at_(-W / 2 + .3, 4.2, .4); put('Keep/Sconce%d' % (1 if h['floor'] in warm else 0), p, yy, t, **(dict(Glow='#ffb060*1.2') if h['floor'] in warm else {})); q = p + n * 1.2; L.lamp((q[0], yy + .6, q[1]), '#ffb060' if h['floor'] in warm else wear.get('light', '#9a80ff'), 11, 1.5)
        if g.random() < turrets and all(np.hypot(*(a - q)) > 17 for q in towers):
            towers.append(a); c = a - n * 1.7 + aside(a, u, 2.9); th = 12 + 3 * int(g.integers(1, 5)); put('Keep/Turret%d' % (g.random() > .7), c, y, t); [put('Keep/TurretRise', c, y + 12 + 3 * q, t + 90 * q) for q in range((th - 12) // 3)]; put('Keep/TurretHead%d' % (0 if g.random() < .6 else g.integers(1, 4)), c, y + th, t + 40 * g.random()); L.box((c[0], y + 6, c[1]), (4.6, 12, 4.6), yaw=t + 45, name='House'); L.box((c[0], y + 6, c[1]), (4.6, 12, 4.6), yaw=t, name='House')


def ribs(w, line, wide, every=15.0, first=6.0, lost=.35, seed=0, y=0.0, skip=(), **wear):
    """Arches over a road, their feet on its pavements: what's left of a hall's roof. (Clear of anybody under them.)"""
    g = np.random.default_rng(seed + 9); l = length(line); s = first; w.walked |= {'Keep/Rib2', 'Keep/Rib5'}
    while s < l - 3:
        p, d = at(line, s); m = 'Keep/Rib5' if g.random() < lost else 'Keep/Rib2'; s += every
        if any(math.hypot(p[0] - a, p[1] - b) < r for a, b, r in skip):
            continue
        w.L.group = 'Ribs'; has = fill.slots(m); w.L.put(m, (p[0], y, p[1]), yaw(d) + (180 if g.random() < .5 else 0), (wide / 24.6, 1.12, 1), **{a: v for a, v in wear.items() if a in has or '@' + a in has}); n = np.array([d[1], -d[0]]); [w.L.box((*(p + n * q * (wide / 2 - .7))[:1], y + 3.5, (p + n * q * (wide / 2 - .7))[1]), (1.8, 7, 1.8), yaw=yaw(d), name='Rib') for q in (-1, 1)]


def panels(w, f, items, every=(1.0, 6.0), kinds=('bank',), group='Faces', seed=0, share=.8, bend=.7, lamp=None, **k):
    """Big things with their backs to the walls of a floor: lengths of shored rock, side tunnels, plate. An item: model, or (model, dict(sc, often, sink: how far back into the wall, solid, and its slots))."""
    L, g = w.L, np.random.default_rng(seed + 51); out = []; Q = [(q, {}) if isinstance(q, str) else q for q in items]; W = np.array([e.get('often', 1.0) for _, e in Q]); W = W / W.sum(); shut = w.mouths(1.2); marks = fill_marks(w)
    for r in w.runs:
        if r['floor'] != f.name or r['what'] not in kinds:
            continue
        P = r['line']; l = length(P); s = g.uniform(.3, 2.0)
        while s < l - 2.5:
            m, e = Q[int(g.choice(len(Q), p=W))]; lo, hi = fill.size(m); sc = e.get('sc', 1.0); wide = (hi[0] - lo[0]) * sc
            if s + wide > l or g.random() > share:
                s += g.uniform(1.0, 3.0); continue
            a, b = at(P, s)[0], at(P, s + wide)[0]; u = (b - a) / (np.linalg.norm(b - a) + 1e-9); n = np.array([-u[1], u[0]]); c = (a + b) / 2; mid = [at(P, s + wide * t)[0] for t in (.25, .5, .75)]; off = [float((q - a) @ n) for q in mid]; box = LineString([tuple(a), tuple(b)]).buffer(1.0)
            if max(map(abs, off)) > bend or box.intersects(shut) or any(math.hypot(c[0] - x, c[1] - z) < wide / 2 + q for x, z, q in marks):
                s += 1.2; continue
            p = c - n * (e.get('sink', .25) + max(0, -min(off + [0]))); y = r['y'] - e.get('drop', .05); L.group = group; has = fill.slots(m); L.put(m, (p[0], y, p[1]), yaw(n), (sc, sc * e.get('tall', 1.0), sc), solid=e.get('solid', None), **{q: (v[int(g.integers(len(v)))] if isinstance(v, (list, tuple)) else v) for q, v in {**k, **e}.items() if q in has or '@' + q in has}); out.append((p, n, m)); w.no_ = getattr(w, 'no_', []) + [(c[0] + n[0] * .8, c[1] + n[1] * .8, wide * .42)]
            if lamp and (e.get('lit') or g.random() < .3):
                q = p + n * 1.4; L.lamp((q[0], y + e.get('at', 3.2), q[1]), *lamp)
            s += wide + g.uniform(*every)
    return out


def plating(w, f, items, comb=(), kinds=('bank',), high=10.0, group='Faces', seed=0, sink=.02, skip=None, lamp=None, tall=None, least=1.2, **k):
    """A floor's walls plated from end to end: lengths of wall (8 m models, stretched a little so that they meet), and something along the top of them. tall: how much they're stretched upward (else as high as the wall is)."""
    L, g = w.L, np.random.default_rng(seed + 57)
    for r in w.runs:
        if r['floor'] != f.name or r['what'] not in kinds:
            continue
        P = r['line']; l = length(P); m = max(1, round(l / 8.0)); drop = abs(r['drop'])
        if l < least:
            continue
        for i in range(m):
            a, b = np.array(at(P, l * i / m)[0]), np.array(at(P, l * (i + 1) / m)[0]); u = (b - a) / (np.linalg.norm(b - a) + 1e-9); n = np.array([-u[1], u[0]]); mid = at(P, l * (i + .5) / m)[0]; c = (a + b) / 2; back = float((mid - c) @ n); back = max(0.0, back) if tall else min(0.0, back); q = c - n * sink + n * back; wide = float(np.linalg.norm(b - a)) / 8.0 * 1.012
            if skip and skip(*q):
                continue
            L.group = group; t = yaw(n)
            for (kit, y, up) in ((items, r['y'] - .05, tall or (drop + .25) / high), (comb, r['y'] - .05 + (high * tall if tall else drop + .25), 1.0)):
                if not kit:
                    continue
                Q = [(z, {}) if isinstance(z, str) else z for z in kit]; W = np.array([e.get('often', 1.0) for _, e in Q]); mdl, e = Q[int(g.choice(len(Q), p=W / W.sum()))]; has = fill.slots(mdl); L.put(mdl, (q[0], y, q[1]), t, (wide, up, 1.0), solid=None, **{x: v for x, v in {**k, **e}.items() if x in has or '@' + x in has})
                if lamp and kit is items and (e.get('lit') or g.random() < .25):
                    p = q + n * 2.2; L.lamp((p[0], y + 4.5, p[1]), *lamp)
