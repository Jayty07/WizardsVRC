"""How a thing moves, and what comes off it. A prop is rigged like a character: joints of its own (Sculpt.joint), each with moves keyed on it, and
effects hung on them. The bones and weights go into its FBX and its .blend; the moves and effects into its family's Rigs.txt, which the game
plays in its hub's shader (Shaders/HubRig.cginc), so ten thousand of them cost no script and no animator.

A move is a go of so many seconds, then a rest, over and over: turns (rx ry rz, degrees), steps (x y z, metres) and swells (big; tall, which keeps
its bulk), each a few keys that are run smoothly together. With near=metres it's what the joint does when somebody comes that close; look, lean
and press answer to where they stand."""
import base64
import math

import numpy as np

from . import sprites
from .sculpt import curve

KEYS = 24
CHANNELS = ('rx', 'ry', 'rz', 'big', 'x', 'y', 'z', 'tall')
KINDS = ('rise', 'fall', 'orbit', 'twinkle', 'halo', 'flame', 'burst', 'ring', 'ray', 'circle', 'arc', 'swarm')
LOOK, LEAN, PRESS = -1, -2, -3


def closed(keys, t):
    """A smooth round of keys, the last running into the first."""
    n = len(keys); u = (t % 1) * n; i = int(u) % n; f = u - int(u); a, b, c, d = (keys[(i + k) % n] for k in (-1, 0, 1, 2)); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f * f + (3 * b - a - 3 * c + d) * f ** 3)


def sampled(keys, loop):
    out = np.zeros((KEYS, 8))
    for name, v in keys.items():
        j = CHANNELS.index(name); one = name in ('big', 'tall')
        for k in range(KEYS):
            u = k / (KEYS - 1)
            if callable(v):
                q = v(u)
            elif np.ndim(v) == 0:
                q = v
            elif loop:
                q = closed(list(v), u)
            else:
                q = curve([(i / (len(v) - 1), x) for i, x in enumerate(v)], u)
            out[k, j] = math.radians(q) if j < 3 else q - 1 if one else q
    return out


# what comes off things: sprite, how it goes, how many, how big (metres across), seconds, how wide, how high, two more by kind, how much it covers (0 light, 1 solid)
FX = dict(
    steam=dict(sprite='steam', kind='rise', n=4, size=.16, life=2.8, spread=.03, rise=.42, a=2.2, b=.0, solid=.35, colour='#ffffff', alpha=.55),
    smoke=dict(sprite='smoke', kind='rise', n=5, size=.20, life=3.6, spread=.05, rise=.9, a=2.8, b=.25, solid=.6, colour='#8a84a0', alpha=.5),
    flame=dict(sprite='flame', kind='flame', n=1, size=.20, life=.8, spread=0, rise=0, a=.10, b=0, solid=.25, colour='#ff9a30', alpha=1.),
    halo=dict(sprite='halo', kind='halo', n=1, size=.9, life=1.7, spread=0, rise=0, a=.05, b=.10, solid=0, colour='#ffc060', alpha=.40),
    sparks=dict(sprite='ember', kind='rise', n=6, size=.05, life=1.6, spread=.08, rise=.9, a=.3, b=0, solid=0, colour='#ffa040', alpha=1.),
    sparkle=dict(sprite='spark', kind='twinkle', n=5, size=.10, life=1.5, spread=.25, rise=.25, a=0, b=0, solid=0, colour='#fff0b0', alpha=1.),
    glints=dict(sprite='spark', kind='rise', n=5, size=.08, life=2.2, spread=.12, rise=.5, a=.4, b=1., solid=0, colour='#ffe890', alpha=1.),
    stars=dict(sprite='star', kind='rise', n=4, size=.09, life=2.6, spread=.14, rise=.55, a=.5, b=1.2, solid=.6, colour='#ffe070', alpha=1.),
    hearts=dict(sprite='heart', kind='rise', n=3, size=.10, life=2.4, spread=.10, rise=.55, a=1.3, b=.2, solid=.8, colour='#ff6a9a', alpha=1.),
    notes=dict(sprite='note', kind='rise', n=3, size=.13, life=2.6, spread=.14, rise=.7, a=1.2, b=.25, solid=.8, colour='#ffe070', alpha=1.),
    zzz=dict(sprite='zzz', kind='rise', n=3, size=.09, life=3.4, spread=.03, rise=.6, a=2.2, b=.3, solid=.8, colour='#bfe0ff', alpha=1.),
    bubbles=dict(sprite='bubble', kind='rise', n=5, size=.07, life=2.4, spread=.10, rise=.6, a=1.3, b=0, solid=.2, colour='#a0f0e0', alpha=.9),
    drips=dict(sprite='drop', kind='fall', n=2, size=.05, life=1.3, spread=.05, rise=.6, a=0, b=0, solid=.7, colour='#8fd8ff', alpha=1.),
    splash=dict(sprite='splash', kind='flame', n=1, size=.22, life=1.1, spread=0, rise=0, a=0, b=0, solid=.4, colour='#c0f0ff', alpha=.9),
    snow=dict(sprite='snow', kind='fall', n=7, size=.07, life=3.6, spread=.4, rise=.9, a=.12, b=.6, solid=.5, colour='#e8f8ff', alpha=1.),
    leaves=dict(sprite='leaf', kind='fall', n=4, size=.09, life=4.5, spread=.35, rise=1.1, a=.18, b=1.0, solid=1., colour='#8ed05a', alpha=1.),
    petals=dict(sprite='petal', kind='fall', n=5, size=.07, life=4.2, spread=.35, rise=1.0, a=.2, b=1.2, solid=1., colour='#ff9ac8', alpha=1.),
    feathers=dict(sprite='feather', kind='fall', n=3, size=.11, life=5., spread=.28, rise=.9, a=.24, b=.7, solid=1., colour='#ffffff', alpha=1.),
    confetti=dict(sprite='confetti', kind='fall', n=8, size=.05, life=3., spread=.4, rise=1.1, a=.1, b=3., solid=1., colour='#ff70a0', alpha=1.),
    pages=dict(sprite='page', kind='swarm', n=3, size=.16, life=7., spread=.5, rise=.25, a=1., b=0, solid=1., colour='#fff4d8', alpha=1.),
    coins=dict(sprite='coin', kind='burst', n=5, size=.07, life=2.4, spread=.22, rise=.55, a=.45, b=.9, solid=1., colour='#ffc840', alpha=1.),
    pops=dict(sprite='pop', kind='twinkle', n=3, size=.14, life=.9, spread=.2, rise=.1, a=0, b=0, solid=.3, colour='#ffffff', alpha=1.),
    crumbs=dict(sprite='crumb', kind='burst', n=5, size=.035, life=2.6, spread=.14, rise=.22, a=.35, b=1.0, solid=1., colour='#e0a860', alpha=1.),
    bolts=dict(sprite='bolt', kind='twinkle', n=3, size=.30, life=.55, spread=.10, rise=.12, a=0, b=0, solid=0, colour='#c0b0ff', alpha=1.),
    swirl=dict(sprite='swirl', kind='halo', n=1, size=.45, life=1.2, spread=0, rise=0, a=0, b=.05, solid=.2, colour='#a0c0ff', alpha=.9),
    runes=dict(sprite='rune', kind='orbit', n=6, size=.10, life=3., spread=.32, rise=.05, a=.7, b=.0, solid=.1, colour='#8fe0ff', alpha=1., mixed=1),
    letters=dict(sprite='rune', kind='rise', n=5, size=.08, life=2.8, spread=.12, rise=.55, a=1., b=.1, solid=.2, colour='#ffe080', alpha=1., mixed=1),
    moths=dict(sprite='moth', kind='swarm', n=3, size=.14, life=6., spread=.45, rise=.25, a=1., b=0, solid=1., colour='#ffd8a0', alpha=1.),
    bees=dict(sprite='bee', kind='swarm', n=3, size=.08, life=3.4, spread=.35, rise=.2, a=1., b=0, solid=1., colour='#ffc030', alpha=1.),
    birds=dict(sprite='bird', kind='swarm', n=3, size=.20, life=7., spread=1.2, rise=.4, a=1., b=0, solid=1., colour='#ffffff', alpha=1.),
    minnows=dict(sprite='fish', kind='swarm', n=4, size=.11, life=6., spread=.3, rise=.1, a=1., b=0, solid=1., colour='#ff9a50', alpha=1.),
    fireflies=dict(sprite='ember', kind='swarm', n=5, size=.07, life=6., spread=.5, rise=.35, a=1., b=0, solid=0, colour='#d8ff80', alpha=1.),
    wisps=dict(sprite='wisp', kind='rise', n=3, size=.18, life=3., spread=.12, rise=.6, a=.5, b=0, solid=0, colour='#90ffd0', alpha=.9),
    ghosts=dict(sprite='ghost', kind='rise', n=2, size=.22, life=4., spread=.15, rise=.7, a=1.2, b=0, solid=.5, colour='#c8ffe8', alpha=.8),
    dust=dict(sprite='dot', kind='swarm', n=5, size=.025, life=9., spread=.5, rise=.4, a=1., b=0, solid=.2, colour='#ffe8b8', alpha=.7),
    ray=dict(sprite='ray', kind='ray', n=1, size=.6, life=4., spread=0, rise=2., a=.12, b=0, solid=0, colour='#fff0b0', alpha=.35),
    ring=dict(sprite='ring', kind='ring', n=2, size=.7, life=2.2, spread=0, rise=0, a=.15, b=0, solid=0, colour='#a0f0ff', alpha=.9),
    circle=dict(sprite='Ostar', kind='circle', n=1, size=1.6, life=3., spread=0, rise=0, a=.25, b=.2, solid=0, colour='#8fc0ff', alpha=.9),
    bang=dict(sprite='bang', kind='rise', n=1, size=.16, life=1.6, spread=0, rise=.2, a=1.2, b=0, solid=1., colour='#ffe050', alpha=1.),
    what=dict(sprite='what', kind='rise', n=1, size=.16, life=2.4, spread=.02, rise=.3, a=1.2, b=0, solid=1., colour='#ffe050', alpha=1.),
    paws=dict(sprite='paw', kind='twinkle', n=3, size=.09, life=2.4, spread=.3, rise=.02, a=0, b=0, solid=.6, colour='#ffd0a0', alpha=.9),
    suits=dict(sprite='suit', kind='rise', n=4, size=.10, life=2.6, spread=.16, rise=.6, a=1., b=.6, solid=.9, colour='#ff5a5a', alpha=1., mixed=1),
    moons=dict(sprite='moon', kind='orbit', n=3, size=.10, life=4., spread=.30, rise=.05, a=.6, b=.3, solid=.7, colour='#fff0b0', alpha=1.),
    suns=dict(sprite='sun', kind='halo', n=1, size=.30, life=3., spread=0, rise=0, a=.6, b=.05, solid=.6, colour='#ffc040', alpha=1.),
    gears=dict(sprite='gear', kind='rise', n=3, size=.09, life=2.8, spread=.12, rise=.5, a=1., b=1.5, solid=1., colour='#e0a850', alpha=1.),
    shells=dict(sprite='shell', kind='rise', n=2, size=.09, life=3., spread=.12, rise=.35, a=1., b=.3, solid=1., colour='#ffc8b0', alpha=1.),
    crowns=dict(sprite='crown', kind='rise', n=1, size=.14, life=3., spread=.02, rise=.3, a=1., b=.1, solid=1., colour='#ffd050', alpha=1.),
    keys=dict(sprite='key', kind='orbit', n=3, size=.11, life=4., spread=.24, rise=.05, a=.8, b=0, solid=1., colour='#ffd050', alpha=1.),
    eyes=dict(sprite='eye', kind='halo', n=1, size=.12, life=3.6, spread=0, rise=0, a=0, b=0, solid=1., colour='#ffc030', alpha=1.),
    flight=dict(sprite='page', kind='arc', n=2, size=.14, life=4., spread=2., rise=.7, a=.5, b=0, solid=1., colour='#fff4d8', alpha=1.),
)


def effect(what, at, bone, rot, over):
    f = dict(FX[what]); f.update({k: v for k, v in over.items() if v is not None}); f.update(at=np.array(at, float), bone=bone, rot=np.array(rot, float)); return f


def quat(R):
    """A turn as Unity keeps it (x, y, z, w)."""
    t = R[0, 0] + R[1, 1] + R[2, 2]
    if t > 0:
        s = math.sqrt(t + 1) * 2; q = [(R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax([R[0, 0], R[1, 1], R[2, 2]])); j, k = (i + 1) % 3, (i + 2) % 3; s = math.sqrt(max(1e-12, 1 + R[i, i] - R[j, j] - R[k, k])) * 2; q = [0, 0, 0, (R[k, j] - R[j, k]) / s]; q[i] = s / 4; q[j] = (R[j, i] + R[i, j]) / s; q[k] = (R[k, i] + R[i, k]) / s
    return np.array(q)


def num(x):
    s = '%.4f' % float(x); s = s.rstrip('0').rstrip('.'); return '0' if s in ('', '-0', '-') else s


def nums(v):
    return ','.join(num(x) for x in v)


class Book:
    """A family's Rigs.txt in the making: every move once, however many joints make it."""

    def __init__(self):
        self.clips, self.lines = {}, []

    def clip(self, a):
        b = np.asarray(a, np.float16).astype('<f2').tobytes()
        return self.clips.setdefault(b, len(self.clips))

    def add(self, name, sc, shade=None):
        k = getattr(sc, 'size', 1.0); about = getattr(sc, 'about', False); f = np.array([-1., 1., -1.]) if about else np.ones(3); half = np.diag(f); out = []
        for b, (parent, pos) in sc.bones.items():
            if b == 'Root':
                continue
            R = half @ sc.rest.get(b, np.eye(3)); idle = sc.moves.get(b); near = sc.nears.get(b); i = [-1, 1, 1, 0]; n = [-9, 0, 0, 0]
            if idle:
                i = [self.clip(sampled(idle['keys'], idle['lasts'] is None)), idle['every'], idle['lasts'] or idle['every'], idle['shift']]
            if near:
                n = [self.clip(sampled(near['keys'], near['lasts'] is None)), near['every'], near['lasts'] or near['every'], near['reach'] * k] if near.get('keys') is not None else [near['code'], near['a'], near['b'], near['reach'] * k]
            out.append('b|%s|%s|%s|%s|%s|%s' % (b, '' if parent in (None, 'Root') else parent, nums(np.array(pos) * f * k), nums(quat(R)), nums(i), nums(n)))
        for e in sc.fxs:
            u, v, w, frames = sprites.cell(e['sprite']); R = half @ e['rot']
            out.append('e|%s|%s|%s|%s|%s|%s|%s|%s' % (KINDS.index(e['kind']), '' if e['bone'] in (None, 'Root') else e['bone'], nums(e['at'] * f * k), nums(quat(R)), nums([e['n'], u, v, w, frames, 0 if e.get('mixed') else frames / max(.05, e['life'] if e['kind'] in ('flame', 'halo') else .45), 1 if e.get('mixed') else 0]),
                                                      nums([e['life'], e['size'] * k, e['spread'] * k, e['rise'] * k, e['a'], e['b']]), nums([e['solid'], e.get('near', 0) * k]), '%s,%s' % (e['colour'], num(e['alpha']))))
        if shade is not None:
            r, a = shade; out.append('s|%s|%s' % (nums(r), base64.b64encode(a.tobytes()).decode()))
        if out:
            self.lines += ['m|' + name] + out

    def take(self, other):
        """Everything another book says, its moves numbered as this one numbers them."""
        said = {k: b for b, k in other.clips.items()}
        for l in other.lines:
            if l[:2] == 'b|':
                q = l.split('|')
                for i in (5, 6):
                    k, rest = q[i].split(',', 1)
                    if float(k) >= 0:
                        q[i] = '%d,%s' % (self.clips.setdefault(said[int(float(k))], len(self.clips)), rest)
                l = '|'.join(q)
            self.lines.append(l)

    def save(self, path, family):
        with open(path, 'w', newline='\n') as f:
            f.write('\n'.join(['# How the %s models move, what comes off them and the shade they stand in. Written by Tools/blender (psxkit/rig.py): don\'t edit here.' % family] + ['c|%s' % base64.b64encode(b).decode() for b in self.clips] + self.lines) + '\n')


SHADE = 24


def shade_of(m, foot, reach=.75, margin=.34, low=1.6):
    """How dark the floor is round a finished model that stands on it: ((x0, z0, x1, z1), 24 x 24 bytes), or None if there's nothing to see."""
    from . import native
    T = m.v[m.corner_v][m.tri_corner]; near = T[T[:, :, 1].min(1) < foot + low]
    if not len(near):
        return None
    lo, hi = near.reshape(-1, 3).min(0), near.reshape(-1, 3).max(0); w = max(hi[0] - lo[0], hi[2] - lo[2])
    if w > 7:
        return None
    g = min(margin, .10 + .30 * w); x0, x1, z0, z1 = lo[0] - g, hi[0] + g, lo[2] - g, hi[2] + g; u = (np.arange(SHADE) + .5) / SHADE; X, Z = np.meshgrid(x0 + (x1 - x0) * u, z0 + (z1 - z0) * u); P = np.stack([X.ravel(), np.full(X.size, foot + .004), Z.ravel()], 1)
    o = native.open_sky(near, P, np.tile([0., 1, 0], (len(P), 1)), 40, reach, foot).reshape(SHADE, SHADE); a = np.clip((.94 - o) * 1.25, 0, 1) ** 1.15; e = np.minimum(np.minimum(np.arange(SHADE), np.arange(SHADE)[::-1]) / 2.5, 1); a *= np.minimum(e[None], e[:, None])
    if a.max() < .06:
        return None
    return (x0, z0, x1, z1), np.round(np.clip(a, 0, 1) * 220).astype(np.uint8)


# ------------------------------------------------------------------ nothing may hang in the air
def spun(v, turn):
    a = float(np.linalg.norm(turn))
    if a < 1e-6:
        return v
    k = turn / a; return v * math.cos(a) + np.cross(k, v) * math.sin(a) + np.outer(v @ k, k) * (1 - math.cos(a))


def keyed(m, u):
    """A move at u (0 to 1) of its go: (turn, bigger, step, taller)."""
    a = m.get('_keys')
    if a is None:
        a = m['_keys'] = sampled(m['keys'], m['lasts'] is None)
    f = u * (KEYS - 1.001); k = int(f); q = a[k] + (a[k + 1] - a[k]) * (f - k); return q[:3].copy(), q[3], q[4:7].copy(), q[7]


def posed(sc, V, phase, company):
    """The sculpt's points as its joints hold them: phase(joint) -> 0 to 1; company: None, or where somebody stands as (bearing, how close 0 to 1)."""
    out = np.array(V, float); names = [b for b in sc.bones if b in sc.rest]
    if not names:
        return out
    hold = {}
    for b in names:
        t, big, go, tall = np.zeros(3), 0.0, np.zeros(3), 0.0
        if b in sc.moves:
            t, big, go, tall = keyed(sc.moves[b], phase(b))
        n = sc.nears.get(b)
        if n and company is not None:
            way, c = company
            if n.get('keys') is not None:
                q = keyed(n, phase(b)); t, big, go, tall = t + (q[0] - t) * c, big + (q[1] - big) * c, go + (q[2] - go) * c, tall + (q[3] - tall) * c
            else:
                R = sc.rest[b]; d = R.T @ np.array([math.sin(way), 0, math.cos(way)])
                if n['code'] == LOOK:
                    t[1] += float(np.clip(math.atan2(d[0], d[2]), -n['a'], n['a'])) * c; t[0] -= n['b'] * c * (1 if way > 0 else -1)
                elif n['code'] == LEAN:
                    t[0] += d[2] * n['a'] * c; t[2] -= d[0] * n['a'] * c
                else:
                    tall -= n['a'] * c
        hold[b] = (t, big, go, max(.05, 1 + tall))

    def moved(p, b):
        while b in hold:
            t, big, go, tall = hold[b]; R, at = sc.rest[b], np.array(sc.bones[b][1], float); l = (p - at) @ R; l = l * ((1 + big) * np.array([tall ** -.5, tall, tall ** -.5])); p = at + (spun(l, t) + go) @ R.T; b = sc.bones[b][0]
        return p
    groups = {}
    for i, w in enumerate(sc.w):
        q = sorted(((x, b) for b, x in w if b in hold and x > 1e-4), reverse=True)[:2]; rest = 1 - sum(x for x, _ in q)
        if q:
            groups.setdefault((q[0][1], q[1][1] if len(q) > 1 else None if rest < .004 else ''), []).append((i, (q[1][0] if len(q) > 1 else max(0., rest)) / (q[0][0] + (q[1][0] if len(q) > 1 else max(0., rest)))))
    for (a, b), l in groups.items():
        i = np.array([x[0] for x in l]); k = np.array([x[1] for x in l])[:, None]; p = moved(out[i], a) if False else moved(np.array(V, float)[i], a)
        if b is not None:
            p = p * (1 - k) + (moved(np.array(V, float)[i], b) if b else np.array(V, float)[i]) * k
        out[i] = p
    return out


def pieces_of(sc):
    """(triangles as point numbers, whose each one is): what's joined corner to corner is one piece."""
    V = np.array(sc.v, float); key = {}; same = np.zeros(len(V), int)
    for i, p in enumerate(np.round(V, 5)):
        same[i] = key.setdefault((sc_part(sc, i), tuple(p)), i)
    root = list(range(len(V)))

    def top(a):
        while root[a] != a:
            root[a] = root[root[a]]; a = root[a]
        return a
    T, F = [], []
    for n, q in enumerate(sc.f):
        q = [int(same[i]) for i in q]
        for k in range(1, len(q)):
            root[top(q[k])] = top(q[0])
        for k in range(1, len(q) - 1):
            T.append((q[0], q[k], q[k + 1])); F.append(n)
    ids = {}; piece = np.array([ids.setdefault(top(t[0]), len(ids)) for t in T], int); return np.array(T, int).reshape(-1, 3), piece, np.array(F, int)


def sc_part(sc, i):
    """(points at one place are one point only within a joint's own hold)"""
    w = sc.w[i]; return tuple(sorted((b, round(x, 3)) for b, x in w)) if w else ()


def afloat(sc, ground='foot', fix=None, times=10, near=.0025, floor=None):
    """What hangs in the air: every piece of a prop must touch the rest of it, and all of it the floor (or, by fix, the 'wall' behind it, the 'ceiling' over it, or nothing but itself), however its joints hold it (those that keep the same time are held together). Returns what doesn't, in words."""
    if not sc.f:
        return []
    V = np.array(sc.v, float); T, piece, F = pieces_of(sc); used = V[np.unique(T)]; lo, hi = used.min(0), used.max(0); bad = {}; r = np.random.default_rng(7); n = int(piece.max()) + 1; rigged = bool(sc.rest) and (sc.moves or sc.nears)
    for k in range(times if rigged else 1):
        beat = {}; ph = {b: (0.0 if k == 0 else (beat.setdefault(sc.moves[b]['every'], float(r.random())) + sc.moves[b]['shift'] / sc.moves[b]['every']) % 1 if b in sc.moves else float(r.random())) for b in sc.bones}; who = None if k % 2 == 0 else (float(r.uniform(-math.pi, math.pi)), 1.0); P = posed(sc, V, lambda b: ph[b], who) if rigged else V; root = np.asarray(native_touch(P[T], piece, near)); held = set(); P0 = P[T].reshape(len(T), 3, 3)
        if fix is None and ground == 'foot':
            on = P0[:, :, 1].min(1) < (lo[1] if floor is None else floor) + .006
        elif fix == 'wall':
            on = P0[:, :, 2].min(1) < lo[2] + .008
        elif fix == 'ceiling':
            on = P0[:, :, 1].max(1) > hi[1] - .008
        elif fix == 'dorm':                     # (anywhere on a dorm room's own walls, floors or ceiling: props_dorm.py)
            on = (abs(P0[:, :, 0]).max(1) > 5.185) | (P0[:, :, 2].min(1) < .012) | (P0[:, :, 2].max(1) > 8.985) | (P0[:, :, 1].min(1) < .008) | ((P0[:, :, 1].min(1) < .508) & (P0[:, :, 2].min(1) > 5.52)) | (P0[:, :, 1].max(1) > 4.69)
        else:                                   # (nothing to hold it but itself: it's one thing, whatever that is)
            count = np.bincount(root[piece]); on = root[piece] == int(count.argmax())
        held = set(root[piece[on]].tolist())
        for g in set(root.tolist()) - held:
            t = np.isin(piece, np.nonzero(root == g)[0]); q = P0[t].reshape(-1, 3); m = sorted({sc.fmat[f] for f in F[t]}); key = (tuple(np.round(V[T[t]].reshape(-1, 3).mean(0), 2)), tuple(m)); bad.setdefault(key, '%s of %s at (%.2f, %.2f, %.2f), %.0f x %.0f x %.0f cm%s' % ('a piece', '/'.join(m), *q.mean(0), *(np.ptp(q, axis=0) * 100), '' if k == 0 else ', as it moves'))
    return list(bad.values())


def native_touch(tris, piece, near):
    from . import native
    return native.touching(np.asarray(tris), piece, near)
