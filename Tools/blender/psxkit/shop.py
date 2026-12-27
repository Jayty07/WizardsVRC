"""The bench the spells are made at: the sculpting and painting tools (sculpt.py, paint.py), the keys on joints (keys.py), a few ways of saying which
joint moves what, a pair of painted eyeballs, and a shelf that finished models are put on for the game. Tools and nothing else: there is no body here, no
creature, no move, no stage and no effect. Every spell in Tools/blender/spells makes all of its own, in a file of its own, and takes nothing from another.

    from psxkit.shop import *

    def smith():
        s = Sculpt('Smith'); s.about = True          # (modelled facing -Z, turned about when it's finished; without it x is right and z ahead, as in the game)
        ...
        return s

    def make(shelf):                                 # build.py spells SmolderingBrand
        s = smith(); shelf.put(s, tall=2.2, reel=hammering(s))"""
import math
import os

import numpy as np

from psxkit.keys import Reel, keys
from psxkit.paint import C, mix, ss
from psxkit.sculpt import Sculpt, bend, curve, euler, lerp, vec
from psxkit.sound import band, bell, dirt, env, fall, hiss, lay, moving, noise, room, span, throat, thump, tone

SIDES = (('L', 1), ('R', -1))
TAU = math.tau


def dk(c, f):
    return C(c) * (1 - f)


def lt(c, f):
    return C(c) * (1 - f) + f


# ------------------------------------------------------------------ which joint moves what
def chain(pts, names, soft=.32, root=None, tip=None):
    """The joints of something long: names[i] from pts[i] on. soft: how much of a length its bend is spread over. root: what it grows out of."""
    P = np.array(pts, float); names = list(names)
    if root:
        P = np.concatenate([[P[0] - (P[1] - P[0]) * .5], P]); names = [root] + names
    if len(P) == len(names):
        P = np.concatenate([P, [P[-1] + (P[-1] - P[-2])]])
    D = P[1:] - P[:-1]; L = np.linalg.norm(D, axis=1) + 1e-9

    def w(p):
        u = np.clip(((p - P[:-1]) * D).sum(1) / L ** 2, 0, 1); d = np.linalg.norm(P[:-1] + D * u[:, None] - p, axis=1); i = int(d.argmin()); f = u[i]
        if f < soft and i > 0 and names[i - 1] != names[i]:
            k = .5 + .5 * f / soft; return [(names[i], k), (names[i - 1], 1 - k)]
        if f > 1 - soft and i + 1 < len(names) and names[i + 1] != names[i]:
            k = .5 + .5 * (1 - f) / soft; return [(names[i], k), (names[i + 1], 1 - k)]
        return [(names[i], 1.0)]
    return w


def across(cuts, axis=2, soft=.10):
    """Joints taking over from each other along an axis: cuts [(name, from here on), ...], the first from anywhere."""
    def w(p):
        x = p[axis]; out = {cuts[0][0]: 1.0}
        for n, at in cuts[1:]:
            k = float(np.clip((x - at) / soft * .5 + .5, 0, 1)); k = k * k * (3 - 2 * k); out = {a: q * (1 - k) for a, q in out.items()}; out[n] = k
        return [(a, q) for a, q in out.items() if q > 1e-3]
    return w


def sideways(side, cuts, soft=.12):
    """The same out along a wing: cuts [(name, metres from the middle), ...]."""
    f = across(cuts, 0, soft); return lambda p: f(np.array([abs(p[0]), p[1], p[2]]))


def even(r):
    """Radii given one a control point, as a tube of any number of steps wants them."""
    return r if np.ndim(r) == 0 or np.ndim(r[0]) else [(i / (len(r) - 1), x) for i, x in enumerate(r)]


# ------------------------------------------------------------------ a loft that lies along z
def along(s, secs, mat, n=10, bone=None, power=2.3):
    """A body along Z: (z, middle height, half width, up, down[, power])."""
    rs = []
    for q in secs:
        z, y, hx, up, dn = q[:5]; P = q[5] if len(q) > 5 else power
        r = []
        for j in range(n):
            a = j / n * math.tau; x, h = math.sin(a), math.cos(a)
            k = (abs(x) ** P + abs(h) ** P) ** (-1 / P)
            r.append((x * k * hx, y + h * k * (up if h > 0 else dn), z))
        rs.append(r)
    s.rings(rs, mat, bone=bone)


# ------------------------------------------------------------------ eyeballs
def eyes(s, c, r, iris, slit=False, lid=None, bone='Head', glow=0.0, out=.42, tilt=12):
    """A pair of painted eyeballs at (+-x, y, z), under heavy lids in the paint called hide."""
    iris = C(iris)
    s.paint('eyeball', 'plain', C(.98, .96, .90), brush=0, edge=0)
    cs = [(vec(x * c[0], c[1], c[2]), x) for x in (-1, 1)]
    for p, x in cs:
        s.blob(p, r, 'eyeball', n=8, k=5, bone=bone, detail=2.4)
        if lid:
            s.blob(p + [0, r * lid * .55, .004], (r * 1.13, r * 1.02, r * 1.10), 'hide', n=8, k=4, rot=(0, 0, tilt * x), shape=lambda q: np.array([q[0], max(q[1], r * (.42 - lid)), q[2]]), bone=bone)

    def f(t, names):
        m = t.mat == names.index('eyeball')
        for p, x in cs:
            d = t.P - p; n = d / (np.linalg.norm(d, axis=1)[:, None] + 1e-9)
            me = m & (np.linalg.norm(d, axis=1) < r * 1.2)
            fw = vec(x * out, 0, -1); fw /= np.linalg.norm(fw)
            sd = np.cross([0, 1, 0], fw); sd /= np.linalg.norm(sd); up = np.cross(fw, sd)
            u, v, w = n @ sd, n @ up, n @ fw
            a = np.hypot(u, v); fr = me & (w > 0)
            t.rgb[fr & (a < .84)] = dk(iris, .5); t.rgb[fr & (a < .74)] = iris; t.rgb[fr & (a < .74) & (v < -.15)] = lt(iris, .45)
            pup = (np.abs(u) * 2.6 + np.abs(v) * .9 < .55) if slit else a < .42
            t.rgb[fr & pup] = C(.04, .02, .05); t.rgb[fr & (np.hypot(u * x + .3, v - .33) < .2)] = C(1, 1, 1)
            if glow:
                t.glow[me & ~pup] = glow
    s.decal(f)


# ------------------------------------------------------------------ nothing hangs in the air
def snug(s, free=(), reach=.17, sink=.010, most=.50, say=None):
    """Nothing a model is made of hangs off it by a hair's breadth: whatever small thing came out a little way off the rest is moved up against it (a
    button, a horn, a spot on its side). free: joints (by the start of their names) whose things are meant to be apart: what it juggles, what circles
    it. Returns what's still apart: (what, where, how far, how big, whether it's inside something)."""
    from scipy.spatial import cKDTree
    from psxkit import rig
    V = np.array(s.v, float); T, piece, F = rig.pieces_of(s); n = int(piece.max()) + 1; rng = np.random.default_rng(3); mine, S, own = [], [], []

    def samples(P, step=.012):
        A, e, g = P[:, 0], P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; k = np.clip((np.linalg.norm(np.cross(e, g), axis=1) / 2 / step ** 2).astype(int) + 3, 3, 3000); i = np.repeat(np.arange(len(P)), k); u = rng.random((len(i), 2)); over = u.sum(1) > 1; u[over] = 1 - u[over]; return np.concatenate([A[i] + e[i] * u[:, :1] + g[i] * u[:, 1:], P.reshape(-1, 3)])

    def inside(q, P):                   # (how much of the sky round q the faces P shut out)
        a, b, c = P[:, 0] - q, P[:, 1] - q, P[:, 2] - q; la, lb, lc = (np.linalg.norm(x, axis=1) for x in (a, b, c)); return abs(np.sum(2 * np.arctan2(np.einsum('ij,ij->i', a, np.cross(b, c)), la * lb * lc + (a * b).sum(1) * lc + (b * c).sum(1) * la + (c * a).sum(1) * lb))) / (4 * math.pi) > .5
    for k in range(n):
        fs = np.unique(F[piece == k]); vs = np.unique(np.concatenate([np.array(s.f[f], int) for f in fs])); mine.append(vs); S.append(samples(V[T[piece == k]])); bs = {b for v in vs[:40] for b, w in s.w[v] if w > .3}; own.append((bs, sorted({s.fmat[f] for f in fs})))
    root = list(range(n))

    def top(a):
        while root[a] != a:
            a = root[a]
        return a
    lo = [x.min(0) for x in S]; hi = [x.max(0) for x in S]; trees = [cKDTree(x) for x in S]
    for a in range(n):
        for c in range(a + 1, n):
            if top(a) != top(c) and not (np.any(lo[a] > hi[c] + .01) or np.any(lo[c] > hi[a] + .01)):
                q, t = (a, c) if len(S[a]) < len(S[c]) else (c, a)
                if trees[t].query(S[q])[0].min() < .0085:
                    root[top(a)] = top(c)
    done, left = set(), []
    while True:
        R = np.array([top(k) for k in range(n)]); groups = sorted(set(R), key=lambda r: -sum(len(S[k]) for k in range(n) if R[k] == r)); apart = [r for r in groups[1:] if r not in done]
        if not apart:
            break
        r = apart[-1]; ks = [k for k in range(n) if R[k] == r]; rest = [k for k in range(n) if R[k] != r]; P = np.concatenate([S[k] for k in ks]); Q = np.concatenate([S[k] for k in rest]); d, i = cKDTree(Q).query(P); j = int(d.argmin()); far = float(d[j]); done.add(r); what = '/'.join(sorted({m for k in ks for m in own[k][1]}))[:44]; big = float(np.ptp(P, axis=0).max())
        if any(b.startswith(f) for k in ks for b in own[k][0] for f in free) or P[:, 1].min() < .035:
            continue
        within = inside(P.mean(0), V[T[np.isin(piece, rest)]])
        if within or far > reach or big > most:
            left.append((what, np.round(P.mean(0), 2).tolist(), round(far * 100, 1), round(big * 100), within)); continue
        step = (Q[i[j]] - P[j]); step = step * (1 + sink / max(far, 1e-6)); vs = np.unique(np.concatenate([mine[k] for k in ks])); V[vs] += step
        for v in vs:
            s.v[v] = type(s.v[v])(V[v]) if not isinstance(s.v[v], np.ndarray) else V[v].copy()
        for k in ks:
            S[k] = S[k] + step; trees[k] = cKDTree(S[k])
        near = int(np.searchsorted(np.cumsum([len(S[k]) for k in rest]), i[j], side='right')); root[top(r)] = top(rest[near]); done.discard(top(rest[near]))
        if say:
            say('%s at %s: %.1f cm in' % (what, np.round(P.mean(0), 2).tolist(), far * 100))
    return left


# ------------------------------------------------------------------ finished things
class Shelf:
    """Where a spell's finished models go: Models/Spells/<Spell>/<Model>.fbx, its picture, and (if it moves by keys) its clips, <Model>.txt."""

    def __init__(self, spell, folder=None, blend=None, only=None):
        self.spell, self.folder, self.blend, self.only, self.things, self.loose = spell, folder, blend, only, [], []

    def put(self, s, tall=None, texels=256, colours=64, reel=None, free=(), ground='foot', apart=False):
        """s: the sculpt. tall: how many metres high it's to be (else as it was modelled). texels: how big its picture. reel: a function that's given
        the sculpt (at its size) and returns its Reel. free: joints whose things are meant to be apart (or apart=True: all of it). ground: 'foot', it stands
        on its lowest point; None, it hangs."""
        from psxkit import finish
        if self.only and s.name not in self.only:
            return None
        if s.bones and not apart:
            self.loose += [(s.name,) + tuple(q) for q in snug(s, free)]
        V = np.array(s.v, float)
        if tall:
            s.size = tall / float(V[:, 1].max() - min(0, V[:, 1].min()))
        r = reel(s) if reel else None
        if r:
            r.solve()
        cs = list(r.clips.values()) if r else []; held = [(c, int(round(u * (c.n - 1)))) for c in cs for u in ((.5,) if len(cs) > 3 else (.25, .75))]; held = held[::-(-len(held) // 8)] if held else []           # (some moments of what it does, for how it's shaded)
        M = finish.make(s, texels, colours, keep_blend=self.blend is not None, ground=ground, poses=[(r.at, c.pose(f)) for c, f in held] if r else None); M.name = s.name; M.reel = r; self.things.append(M)
        if self.folder:
            os.makedirs(self.folder, exist_ok=True); png = os.path.join(self.folder, s.name + '.png'); finish.save_png(png, M.image); finish.write_fbx(os.path.join(self.folder, s.name + '.fbx'), M, s.name + '.png')
            if r:
                with open(os.path.join(self.folder, s.name + '.txt'), 'w', newline='\n') as f:
                    f.write('\n'.join(['# %s: what its %s does (Tools/blender/spells). Written by build.py spells: don\'t edit here.' % (self.spell, s.name)] + r.lines()) + '\n')
        lo, hi = M.v.min(0), M.v.max(0); print('  %-12s %5d tris  %d joints%s  %.2f x %.2f x %.2f m' % (s.name, M.tris, len(s.bones), '  %d keys' % r.count if r else '', *(hi - lo)), flush=True); return M
