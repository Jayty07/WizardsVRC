"""Leaves no bare floor: finds the emptiest spot in a room (or a garden), puts something there, and goes on until nowhere is further from
something than a stride or two. Ways through are kept clear, stairs and doors too, and nothing is stood half on a step."""
import json
import math
import os

import numpy as np

from floors import inside

HERE = os.path.dirname(os.path.abspath(__file__))
_sizes, _reg = {}, None
CACHE = os.path.join(HERE, 'sizes.json')          # how big each model is (kept, so that a layout doesn't have to build them all to ask)


def size(model):
    """(lowest corner, highest corner) of a model, feet at y 0."""
    global _reg
    if not _sizes and os.path.exists(CACHE):
        _sizes.update(json.load(open(CACHE)))
    if model not in _sizes:
        import props
        from psxkit.sculpt import Sculpt
        if _reg is None:
            _reg = props.load()
        fam, name = model.split('/')
        for n, make, *_ in _reg[fam]:
            if n == name:
                s = Sculpt(name); s.hewn = 0; make(s); v = np.array(s.v, float).reshape(-1, 3) if len(s.v) else np.zeros((1, 3)); _sizes[model] = [[round(float(q), 2) for q in v.min(0)], [round(float(q), 2) for q in v.max(0)]]; break
        else:
            raise KeyError(model)
        with open(CACHE, 'w') as f:
            json.dump(dict(sorted(_sizes.items())), f, indent=0)
    return _sizes[model]


FLAT = ('Rug0', 'Rug1', 'HearthRug0', 'HearthRug1', 'OfficeRug', 'RuneRing0', 'RuneRing1', 'RuneRing2')
SKIN = ('Party', 'Dorm', 'Headland', 'Floor', 'CanalWater', 'GrottoWater', 'Spill', 'SeaWall', 'CommonsStair', 'PromStair', 'GrandStair', 'CanalBridge', 'Walls', 'Shell', 'Front', 'Back', 'High', 'Upper', 'Roof', 'Garden', 'Ground', 'Outer', 'Cliff', 'Arcade', 'Rail', 'Tree', 'RootStair', 'BankStair', 'StairTower', 'SpiralWalk', 'Limbs', 'Bough', 'CanopyDeck', 'CrowNest', 'SkyBridge', 'Grotto', 'Gatehouse', 'Causeway', 'SeaWall', 'Turret', 'Keep', 'LanternString', 'Festoon')
SKIN2 = ('Shell', 'Floor', 'Canyon', 'Desert', 'Arch', 'Falls', 'Steam', 'Well', 'CliffFront', 'CliffNook', 'Chimney', 'HangWalk', 'Crown', 'RopeBridge', 'Gangway', 'BowStage', 'Platform', 'FlagLine', 'PepperLights', 'PaperLine', 'HangLamps', 'LongBanner', 'Carriage', 'RailRun', 'GhostFall', 'Ramada', 'WheelFrame', 'Culvert')          # (Archrock's)
SKIN3 = ('Shell', 'Floor', 'Shaft', 'Belts', 'CogBody', 'CogRim', 'CogRail', 'CogStay', 'Cables', 'Way0', 'Way1', 'Way2', 'Way3', 'Way4', 'Way5', 'Way6', 'Way7', 'Way8', 'Way9', 'Lake', 'Massif', 'Derrick', 'Drill', 'Hotel', 'Palace', 'Library', 'Glasshouse', 'Hangar', 'Canteen', 'Shop', 'Den', 'Rim', 'Ring',
         'Lift', 'Nest', 'Gallery', 'Sill', 'Jetty', 'Tunnel', 'NeonRibs', 'Needle', 'Wall', 'Fan', 'Spout', 'Gold', 'Vein', 'Bucket', 'Airship', 'Mat', 'Bulbs', 'Pendant', 'Washing', 'Dangle', 'PipeArch', 'MirrorBall', 'SkyTub', 'CapStem', 'Chain', 'ClockHand', 'SongNote')          # (Bigdig's)
skin = lambda model: model.startswith('Archrock') and model.split('/')[1].startswith(SKIN2) or model.startswith('Bigdig') and model.split('/')[1].startswith(SKIN3)


def turned(q):
    from hublay import rot
    return rot(q['turn'])


class Space:
    """A floor to fill, in the frame it's asked for in. y(x, z): the floor's height there, or None where there isn't one."""
    def __init__(self, L, y, lo, hi, wall=None, step=.45, group=None, reach=1e9):
        self.L, self.y, self.O, self.keep, self.wall, self.flat = L, y, [], [], wall, .03; m, o = L._at[-1]          # (flat: how uneven the ground may be under something)
        X, Z = np.meshgrid(np.arange(lo[0], hi[0] + .01, step), np.arange(lo[1], hi[1] + .01, step)); P = np.stack([X.ravel(), Z.ravel()], 1); h = [y(x, z) for x, z in P]; ok = np.array([q is not None for q in h]); self.P, self.h = P[ok], np.array([q for q in h if q is not None], float)
        lo3 = np.array([lo[0] - 3, lo[1] - 3]); hi3 = np.array([hi[0] + 3, hi[1] + 3])
        for q in L.items:
            if q['k'] == 'k' and q['kind'] in ('npc', 'shop', 'professor'):         # (somebody stands there)
                p = (q['pos'] - o) @ m; self.O.append((p[0], p[2], 1, 0, .5, .5, p[1] - .5, p[1] + 2))
            if q['k'] == 'b' and q['name'] in ('Trunk',) or q['k'] == 'm':
                p = (q['pos'] - o) @ m
                if p[0] < lo3[0] or p[0] > hi3[0] or p[2] < lo3[1] or p[2] > hi3[1]:
                    continue
                self.take(q, p, m)
        self.D = np.full(len(self.P), 9.0)
        for k in self.O:
            self.D = np.minimum(self.D, self.far(k))

    def take(self, q, p, m):
        """An obstacle from something already laid out."""
        from hublay import rot
        if q['k'] == 'b':
            self.O.append((p[0], p[2], 0, 1, .4, .4, p[1] - 1, p[1] + 2)); return
        name = q['model'].split('/')[1]
        if name in FLAT or 'Rug' in name or name.startswith(SKIN) and q['model'].startswith('Starfall') and not name.startswith('FloorCushion') or skin(q['model']) or q['model'].startswith(('Archrock', 'Bigdig')) and 'l' in q['flags'] or 'l' in q['flags'] and q['name'] in ('Drift', 'Flutter', 'Spin', 'Cloud', 'FloatingBook', 'Flock', 'Sway', 'Post', 'School'):
            return
        a, b = (np.array(v) * q['scale'] for v in size(q['model'])); r = m.T @ rot(q['turn']); c = p + r @ ((a + b) / 2); ax = r @ np.array([1.0, 0, 0]); n = math.hypot(ax[0], ax[2])
        if n < .3:
            return
        self.O.append((c[0], c[2], ax[0] / n, -ax[2] / n, (b[0] - a[0]) / 2, (b[2] - a[2]) / 2, p[1] + a[1], p[1] + b[1]))

    def far(self, k):
        """How far each spot is from an obstacle (if it's one at that spot's height)."""
        x, z, c, s, w, d, y0, y1 = k; dx, dz = self.P[:, 0] - x, self.P[:, 1] - z; u, v = np.abs(dx * c - dz * s) - w, np.abs(dx * s + dz * c) - d; r = np.hypot(np.maximum(u, 0), np.maximum(v, 0)); r[(y1 < self.h + .12) | (y0 > self.h + 1.7)] = 9.0; return r

    def way(self, pts, w=1.1):
        """A way to be kept clear, w either side of a line of (x, z); one point: a disc."""
        self.keep.append((np.array(pts, float), w))

    def clear(self, x, z):
        """How far (x, z) is outside the nearest way."""
        out = 9.0
        for P, w in self.keep:
            if len(P) == 1:
                out = min(out, math.hypot(x - P[0][0], z - P[0][1]) - w); continue
            for a, b in zip(P, P[1:]):
                d = b - a; t = max(0, min(1, ((x - a[0]) * d[0] + (z - a[1]) * d[1]) / max(1e-9, d @ d))); out = min(out, math.hypot(x - a[0] - d[0] * t, z - a[1] - d[1] * t) - w)
        return out

    def level(self, x, z, r):
        """Is the floor flat for r round here?"""
        h = self.y(x, z); return h is not None and all((lambda q: q is not None and abs(q - h) < self.flat)(self.y(x + r * math.cos(a), z + r * math.sin(a))) for a in np.linspace(0, math.tau, 9)[:-1])

    def run(self, put, gap=1.6, most=60, seed=0):
        """put(x, z, room, k): stands something at (x, z), where there's 'room' metres to the nearest thing, and says how far it reaches (0 = nothing suited)."""
        cl = np.array([self.clear(x, z) for x, z in self.P]); wall = np.array([self.wall(x, z) for x, z in self.P]) if self.wall else np.full(len(self.P), 9.0); dead = cl < .35; n = 0
        while n < most:
            D = np.minimum(self.D, np.minimum(wall + .55, cl + .55)); D[dead] = 0; i = int(np.argmax(D))
            if D[i] < gap:
                break
            x, z = self.P[i]; r = 0
            for want in (2.6, 1.9, 1.3, .8, .5):
                if want > D[i] - .45 or not self.level(x, z, min(want, 1.6)):
                    continue
                r = put(x, z, want, n + seed)
                if r:
                    break
            if r:
                n += 1; near = np.abs(self.h - self.h[i]) < 1.7; self.D[near] = np.minimum(self.D, np.hypot(self.P[:, 0] - x, self.P[:, 1] - z) - r)[near]
            else:
                dead |= np.hypot(self.P[:, 0] - x, self.P[:, 1] - z) < .5
        return n


_slots = {}


def slots(model):
    """The names of the slots a model has ('Paint', '@Cloth'...), kept in slots.json so that a layout needn't build them all to ask."""
    global _reg
    f = os.path.join(HERE, 'slots.json')
    if not _slots and os.path.exists(f):
        _slots.update(json.load(open(f)))
    if model not in _slots:
        import bpy  # noqa: F401 (some models are cut with its mathutils)
        import props
        from psxkit.sculpt import Sculpt
        if _reg is None:
            _reg = props.load()
        fam, name = model.split('/')
        for n, make, *_ in _reg[fam]:
            if n == name:
                s = Sculpt(name); s.hewn = 0; make(s); used = set(s.fmat); _slots[model] = sorted({v for k, v in s.slots.items() if k in used}); break
        else:
            raise KeyError(model)
        with open(f, 'w') as o:
            json.dump(dict(sorted(_slots.items())), o, indent=0)
    return _slots[model]
