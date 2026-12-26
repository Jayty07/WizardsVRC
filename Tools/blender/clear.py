"""Is anything standing on a stair, or in a wall? stairs(L) and walls(L) look at every small thing of a layout (a hub's or a street's), where it stands, against
the big things round it (floors, stairs, walls, houses, rock). tidy() moves them over, or leaves them out.

    python3 Tools/blender/clear.py street LanternRow
    python3 Tools/blender/clear.py hub Starfall"""
import math
import re
import sys

import numpy as np

import apart
from hublay import rot

SMALL = 6.5                 # nothing bigger than this is a prop
AIRY = re.compile(r'Firefly|Spill|Falls|RailRun|Track|Hoodoo|Buoy|Moth|Butterfly|Mote|Pollen|Bird|Cloud|Vine|Ivy|Moss|Root|Web|Grass|Tuft|Fern|Reed|Boulder|Rock\d|Stone\d|Rubble|Crag|Seaweed|Puddle|Rug|Carpet|Runner|Mat\b|Light|Glow|Beam|Shaft')


def cloud(T, n=90, seed=1):
    """Places spread over a thing's surface, and what share of it each stands for."""
    a = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1); g = np.random.default_rng(seed); c = np.cumsum(a); k = np.minimum(np.searchsorted(c, (np.arange(n) + g.random(n)) / n * c[-1]), len(T) - 1); u, v = g.random((2, n)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]; return T[k, 0] + (T[k, 1] - T[k, 0]) * u[:, None] + (T[k, 2] - T[k, 0]) * v[:, None]


def things(L, skip=None):
    """(number, its triangles) for each small thing, and the numbers of the big ones."""
    small, big = [], []
    for i in apart.drawn(L):
        q = L.items[i]; T = apart.shape(q['model'])
        if not len(T):
            continue
        e = np.ptp(T.reshape(-1, 3), axis=0) * np.abs(q['scale'])
        (big if e.max() > SMALL or skip and skip(q) else small).append(i)
    return small, big


def stairs(L, w=None, small=None):
    """[(thing's number, how much of it is over which stair, where)] of everything in the way of somebody on a stair: the boxes named StairWalk (sloping along the steps), and a street's own flights and bridges."""
    out, small = [], things(L)[0] if small is None else small; P = {i: cloud(apart.placed(L.items[i]), 120) for i in small}; mid = {i: p.mean(0) for i, p in P.items()}; r = {i: float(np.linalg.norm(p - mid[i], axis=1).max()) for i, p in P.items()}; M = np.array([mid[i] for i in small]).reshape(-1, 3); R_ = np.array([r[i] for i in small])

    def note(i, on, what, least):
        if on.sum() >= max(3, least * len(on)):
            out.append((i, float(on.mean()), what, np.array(L.items[i]['pos'], float)))
    for q in L.items:
        if q['k'] != 'b' or q['name'] != 'StairWalk':
            continue
        R = rot(q['turn']); h = np.array(q['size'], float) / 2; c = np.array(q['pos'], float); top = c + R @ np.array([0, h[1], 0]); up = R @ np.array([0, 1.0, 0])
        if up[1] < .3 or up[1] > .9995:                     # (level ones are landings)
            continue
        for k in np.nonzero(np.linalg.norm(M - c, axis=1) < np.linalg.norm(h) + R_ + 2)[0]:
            i = small[k]; a = (P[i] - c) @ R; y = ((P[i] - top) @ up) / up[1]; note(i, (np.abs(a[:, 0]) < h[0] - .20) & (np.abs(a[:, 2]) < h[2] - .12) & (y > .10) & (y < 2.3), 'the stair at (%.1f, %.1f, %.1f)' % tuple(c), .07)
    if w is not None:
        from shapely import contains_xy, points
        from shapely.geometry import LineString
        for q in w.flights + w.bridges:
            area = q.P.buffer(-.34); l = LineString(q.line); x0, z0, x1, z1 = q.P.bounds
            for k in np.nonzero((M[:, 0] > x0 - R_) & (M[:, 0] < x1 + R_) & (M[:, 2] > z0 - R_) & (M[:, 2] < z1 + R_))[0]:
                i = small[k]; on = contains_xy(area, P[i][:, 0], P[i][:, 2])
                if L.items[i]['model'].startswith(w.key + '/') or on.sum() < 3:
                    continue
                y = np.full(len(on), -9.0); y[on] = P[i][on][:, 1] - np.array([q.y(l.project(g)) for g in points(P[i][on][:, [0, 2]])]); note(i, (y > .12) & (y < 2.3), q.name, .03)
    return out


def floating(L, small=None, reach=.16):
    """[(thing's number, where)] of everything that touches nothing: no floor under it, no wall behind it, no shelf, no ceiling."""
    from psxkit import native
    every = [i for i, q in enumerate(L.items) if q['k'] == 'm' and 'x' not in q['flags']]; small = things(L)[0] if small is None else small; P = {i: apart.placed(L.items[i]) for i in every}; own = np.repeat(every, [len(P[i]) for i in every]); T = np.concatenate([P[i] for i in every]); mid = T.reshape(-1, 3).mean(0); g = np.random.default_rng(5); O, D, W = [], [], []
    for i in small:
        t = P[i]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); a = np.linalg.norm(n, axis=1); k = np.unique(np.concatenate([np.argsort(t[:, :, 1].min(1))[:14], g.choice(len(t), min(len(t), 90), p=a / a.sum())])); v = t[k].reshape(-1, 3); m = np.repeat(n[k] / (a[k][:, None] + 1e-15), 3, 0); c = t[k].mean(1); v = np.concatenate([v * .96 + np.repeat(c, 3, 0) * .04, c]); m = np.concatenate([m, n[k] / (a[k][:, None] + 1e-15)])
        for d in (m, np.broadcast_to([0, -1.0, 0], m.shape), -m):
            O.append(v); D.append(d); W.append(np.full(len(v), i))
    O, D, W = np.concatenate(O) - mid, np.concatenate(D), np.concatenate(W); who, dist = native.cast(T - mid, O - D * .05, D, reach + .05, own, W); held = who >= 0; touch = set(W[held].tolist()); low = [i for i in small if i not in touch]
    if low:                                                 # (a foot that's under the ground stands on it all right)
        F = [P[i].reshape(-1, 3) for i in low]; F = [v[np.argsort(v[:, 1])[:24]] for v in F]; W = np.repeat(low, [len(v) for v in F]); who, dist = native.cast(T - mid, np.concatenate(F) - mid, np.array([0, 1.0, 0]), 1.4, own, W); touch |= set(W[who >= 0].tolist())
    return [(i, np.array(L.items[i]['pos'], float)) for i in small if i not in touch]


def _looks(looks=26):
    k = np.arange(looks) + .5; z = 1 - 2 * k / looks; a = k * math.pi * (3 - 5 ** .5); return np.stack([np.sqrt(1 - z * z) * np.cos(a), z, np.sqrt(1 - z * z) * np.sin(a)], 1)


def buried(T, P, looks=26):
    """Which of these places (n, 3) are in something: whoever stood there would mostly see the backs of what's round it. T: the triangles of the big things."""
    from psxkit import native
    mid = T.reshape(-1, 3).mean(0); s = native.sides(T - mid, P - mid, _looks(looks)); return (s[:, 1] > 2 * s[:, 0]) & (s[:, 1] >= looks * .3)


def walls(L, w=None, share=.14, only=None, T=None):
    """[(thing's number, how much of it is in something, where)], and with 'only' (the numbers of the ones to look at) every place on it that is."""
    small, big = things(L) if T is None else (sorted(only), [])
    if only is not None:
        small = [i for i in small if i in only]
    if not small or T is None and not big:
        return []
    T = np.concatenate([apart.placed(L.items[i]) for i in big]) if T is None else T; P = [cloud(apart.placed(L.items[i]), 60) for i in small]; size = [float(np.ptp(p, axis=0).max()) for p in P]; P = [p + (p.mean(0) - p) * .06 for p in P]; inn = buried(T, np.concatenate(P)).reshape(-1, 60); out = []
    for j, i in enumerate(small):
        f = inn[j].mean()
        if f > share and f * size[j] > .12:                 # (a candle's foot may sink a finger into its table)
            out.append((i, float(f), P[j][inn[j]].mean(0)) + ((P[j][inn[j]],) if only is not None else ()))
    return sorted(out, key=lambda q: -q[1])


DECOR = ('Fronts', 'Rails', 'Kerbs', 'Lots', 'Yards', 'Fields', 'Dress', 'Woods', 'Lamps')         # (put down by the armful, so any one of them can move over, or go)


def tidy(w, groups=DECOR, say=False):
    """A street's bits and pieces, off its stairs and out of its walls: each is moved over till it's clear, or left out. Returns (moved, left out)."""
    from shapely import contains_xy
    L = w.L; mine = {i for i in things(L)[0] if L.items[i]['group'] in groups and not AIRY.search(L.items[i]['model'])}; gone = {i for i, *_ in stairs(L, w, sorted(mine))} | {i for i, _ in floating(L, sorted(mine))}; moved, up, todo = {}, {}, mine - gone; shut = w.mouths(.5); big = np.concatenate([apart.placed(L.items[i]) for i in things(L)[1]])
    for turn in range(7):
        hit = walls(L, w, .12, only=todo, T=big)
        if not hit:
            break
        todo = set()
        for i, f, c, at in hit:
            q = L.items[i]; P = apart.placed(q).reshape(-1, 3); lo, hi = P.min(0), P.max(0); mid = (lo + hi) / 2; d = (mid - c)[[0, 2]]; l = float(np.linalg.norm(d)); r = float(min(hi[0] - lo[0], hi[2] - lo[2]))
            fl = w.floor_at(q['pos'][0], q['pos'][2]) or w.floor_at(mid[0], mid[2]); deep = float(at[:, 1].max() - lo[1])
            if deep < .36 and f < .7 and up.get(i, 0) < .42 and hi[1] - lo[1] > .2:          # (only its foot is in something, a boardwalk or a step: it stands on that)
                q['pos'] = np.array(q['pos'], float) + [0, deep + .012, 0]; up[i] = up.get(i, 0) + deep; moved.setdefault(i, 0); todo.add(i); continue
            if turn == 6 or f > .8 or l < .02 or moved.get(i, 0) > max(1.0, .8 * r):
                if f > .24:
                    gone.add(i)
                continue
            to = np.array(q['pos'], float); step = max(.10, min(.45, f * r)); to[[0, 2]] += d / l * step; far = mid[[0, 2]] + d / l * (step + r * .3)
            if fl is not None and (not contains_xy(fl.A, *far) or fl.pave and contains_xy(fl.R, *far) and not contains_xy(fl.R, mid[0], mid[2]) or contains_xy(shut, *far)):
                if f > .24:
                    gone.add(i)
                continue
            q['pos'] = to; moved[i] = moved.get(i, 0) + step; todo.add(i)
    # (its light goes with a lamp that goes)
    lit = [np.array(L.items[i]['pos']) for i in gone if 'Lamp' in L.items[i]['model'] or 'Lantern' in L.items[i]['model']]
    keep = [q for i, q in enumerate(L.items) if i not in gone and not (q['k'] == 'p' and any(np.hypot(*(np.array(q['pos']) - p)[[0, 2]]) < .8 and 0 < q['pos'][1] - p[1] < 6 for p in lit))]
    if say:
        import collections
        print('  tidied: %d moved over, %d left out %s' % (len(set(moved) - gone), len(gone), dict(collections.Counter(L.items[i]['model'] for i in gone).most_common(8))), flush=True)
    L.items[:] = keep; return len(set(moved) - gone), len(gone)


HUNG = re.compile(r'WallBit|BeastSkull|NetFloats|Picture|Ladder|Range$|Hearth$|Niche|VaultDoor|FossilSlab|NameBoard|Banner|Board(Big|Small)|WallThing|Clock|Sconce|Lantern(?!String)|WallLamp|Mirror|Painting|Portrait|Shelf|WallNiche|WandRack|Ristra|Telegraph|Rack')          # (on a wall)
STRUNG = re.compile(r'LanternString|Cord|PaperLine|PaperLights|FlagLine|Laundry|WashLine|WashingLine|Bunting|Chandelier|Pendant|HangLamp|Canopy|Curtain|Swag|Cloud|Mobile|Awning|Sail|Rope|Bridge')          # (off lines and beams)
PLANTED = re.compile(r'^(Green|Land|Crag)/|GlowCaps|Crystal|Meadow|GhostReed|Shroom|Coral|Kelp|Heap|Pebble|Drift|Driftwood')          # (its foot's in the ground, and may be)


def tidy_town(L, say=True, rounds=3):
    """A town's bits and pieces: whatever hangs in the air comes down onto what's under it (or back to its wall), what's in a wall comes out of it, and what's in the way on a stair goes, with whatever lies on it."""
    from psxkit import native
    down = back = out = 0; gone = set(); D8 = np.array([(math.sin(math.tau * k / 16), 0, math.cos(math.tau * k / 16)) for k in range(16)])

    def with_it(i):
        """What lies on a thing, and the lamps, seats and boxes that are its own."""
        P = apart.placed(L.items[i]).reshape(-1, 3); lo, hi = P.min(0) - [.05, 0, .05], P.max(0) + [.05, .30, .05]; own = [i]
        for j, q in enumerate(L.items):
            p = np.array(q['pos'], float)
            if j == i or j in gone or not (lo[0] < p[0] < hi[0] and lo[2] < p[2] < hi[2]):
                continue
            if q['k'] == 'm' and j in small and p[1] > lo[1] + .35 * (hi[1] - lo[1]) and p[1] < hi[1] or q['k'] == 'k' and q['kind'] in ('seat', 'mug', 'fire') and lo[1] - .2 < p[1] < hi[1] or q['k'] == 'p' and lo[1] < p[1] < hi[1] + .8 or q['k'] == 'b' and q['name'] not in ('StairWalk', 'StairSide') and max(q['size']) < 2.2 and lo[1] < p[1] < hi[1]:
                own.append(j)
        return own

    def shift(i, d):
        for j in with_it(i):
            L.items[j]['pos'] = np.array(L.items[j]['pos'], float) + d
    small = set(things(L)[0]); moved_ = set()
    for i, f, n, p in stairs(L, None, sorted(small)):       # ---- off the stairs
        gone.update(j for j in with_it(i) if L.items[j]['k'] != 'k')
    small -= gone
    for _ in range(rounds):                                 # ---- nothing in the air
        up = [i for i, _p in floating(L, sorted(small - gone)) if not STRUNG.search(L.items[i]['model'])]
        if not up:
            break
        every = [i for i, q in enumerate(L.items) if q['k'] == 'm' and 'x' not in q['flags'] and i not in gone]; P = {i: apart.placed(L.items[i]) for i in every}; own = np.repeat(every, [len(P[i]) for i in every]); T = np.concatenate([P[i] for i in every]); mid = T.reshape(-1, 3).mean(0); O, D, W, plan = [], [], [], {}
        for i in up:
            v = P[i].reshape(-1, 3); lo, hi = v.min(0), v.max(0)
            if HUNG.search(L.items[i]['model']):
                R = rot(L.items[i]['turn']); c = (lo + hi) / 2; d = -(R @ np.array([0, 0, 1.0])); o = np.array([c + R @ np.array([x, y, 0]) for x in (-.15, 0, .15) for y in (-.15, .15)]); plan[i] = (d, float(((v - c) @ d).max()))
            else:
                foot = v[v[:, 1] < lo[1] + .06]; c = foot.mean(0); o = np.concatenate([foot[:: max(1, len(foot) // 10)] * .9 + c * .1, [c]]) + [0, .10, 0]; d = np.array([0, -1.0, 0]); plan[i] = (d, .10)
            O.append(o); D.append(np.broadcast_to(d, o.shape)); W.append(np.full(len(o), i))
        O, D, W = np.concatenate(O), np.concatenate(D), np.concatenate(W); who, dist = native.cast(T - mid, O - mid, D, 1.6, own, W); ok = who >= 0; n0 = down + back
        for i in sorted(up, key=lambda i: L.items[i]['pos'][1]):
            if i in gone:
                continue
            k = W == i; d, deep = plan[i]; hung = d[1] == 0 or abs(d[1]) < .9
            if ok[k].mean() > .3:
                far = float(np.median(dist[k & ok])) if hung else float(dist[k & ok].min()); shift(i, d * max(0.0, far - deep + (.02 if hung else -.004))); back += hung; down += not hung; moved_.add(i)
            elif not ok[k].any() or 'Litter' in L.items[i]['model']:          # (nothing for it to come down on, no wall behind it)
                gone.update(j for j in with_it(i) if L.items[j]['k'] != 'k')
        if down + back == n0:
            break
    big = np.concatenate([apart.placed(L.items[i]) for i in things(L)[1]]); left = []         # ---- nothing in the walls
    for i, f, c, at in walls(L, None, .16, only=small - gone, T=big):
        m = L.items[i]['model']
        if not (AIRY.search(m) or PLANTED.search(m) and f < .7 or HUNG.search(m) and f < .6 or STRUNG.search(m)):
            left.append(i)
    todo = set(left); steps = [(far, d) for far in (.12, .25, .40, .60, .85) for d in D8]
    if left:
        P = [cloud(apart.placed(L.items[i]), 40) for i in left]; P = [p + (p.mean(0) - p) * .06 for p in P]; F = buried(big, np.concatenate([p + d * far for p in P for far, d in steps]), 20).reshape(len(left), len(steps), 40).mean(2); foot = [p[p[:, 1] < p[:, 1].min() + .12].mean(0) for p in P]
        who, dist = native.cast(big, np.array([f + d * far + [0, .35, 0] for f in foot for far, d in steps]), np.array([0, -1.0, 0]), 1.0); level = (np.abs(dist - .35) < .14).reshape(len(left), len(steps))
        for j, i in enumerate(left):
            k = next((k for k in range(len(steps)) if F[j, k] < .06 and level[j, k]), None)
            if k is not None:
                shift(i, steps[k][1] * steps[k][0]); out += 1; todo.discard(i)
    n1 = len(gone); share = {i: f for i, f, *_ in walls(L, None, .0, only=todo, T=big)} if todo else {}
    for i in list(todo):                                    # (no room for it anywhere near)
        if share.get(i, 0) > .24:
            gone.update(j for j in with_it(i) if L.items[j]['k'] != 'k' or L.items[j]['kind'] == 'seat'); todo.discard(i)
    if say:
        import collections
        print('  tidied: %d let down, %d put back on their walls, %d brought out of walls; %d left out (%s); %d still in a wall: %s' % (down, back, out, len(gone), ', '.join('%s x%d' % kv for kv in collections.Counter(L.items[i]['model'] for i in gone if L.items[i]['k'] == 'm').most_common(16)), len(todo), ', '.join('%s at (%.0f, %.0f, %.0f)' % (L.items[i]['model'], *L.items[i]['pos']) for i in sorted(todo)[:40])), flush=True)
    L.items[:] = [q for j, q in enumerate(L.items) if j not in gone]; return len(todo)


if __name__ == '__main__':
    import collections
    import importlib
    for name in sys.argv[2:]:
        m = importlib.import_module(('way_' if sys.argv[1] == 'street' else 'lay_') + name.lower()).layout(); L, w = (m.L, m) if sys.argv[1] == 'street' else (m, None); A, B = stairs(L, w), walls(L, w); print('%s: %d things on stairs, %d in walls' % (name, len(A), len(B)))
        for i, f, n, p in A:
            q = L.items[i]; print('  on   %-34s %s, %d%% of it, at (%.1f, %.1f, %.1f)' % (q['group'] + ':' + q['model'], n, f * 100, *p))
        for i, p in floating(L):
            q = L.items[i]; print('  up   %-34s touches nothing, at (%.1f, %.1f, %.1f)' % (q['group'] + ':' + q['model'], *p))
        for i, f, p in B:
            q = L.items[i]; AIRY.search(q['model']) and f < .8 or print('  in   %-34s %3d%% at (%.1f, %.1f, %.1f), stands at (%.1f, %.1f, %.1f)' % (q['group'] + ':' + q['model'], f * 100, *p, *q['pos']))
