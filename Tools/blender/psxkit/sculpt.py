"""Shapes to model with. A Sculpt gathers parts (lofted bodies, tubes, blobs, turned solids, cut sheets, chamfered boxes), each with a
paint (paint.py), the bone(s) that move it and how finely it is textured. Everything is in the game's own space: metres,
Y up, and whichever way the game's model faces; finish.py turns it round for Blender and for the FBX.
"""
import contextlib
import math

import numpy as np


def vec(*a):
    return np.array(a, float)


def euler(x, y=0, z=0):
    """The same turn as Unity's Quaternion.Euler(x, y, z)."""
    x, y, z = map(math.radians, (x, y, z))
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return ry @ rx @ rz


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(a, b, x):
    t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def curve(keys, t):
    """A smooth curve through (t, value) keys, for radii and paths."""
    ts = [k[0] for k in keys]
    vs = np.array([np.atleast_1d(k[1]) for k in keys], float)
    t = min(max(t, ts[0]), ts[-1])
    i = max(0, min(len(ts) - 2, int(np.searchsorted(ts, t) - 1)))
    p0, p1, p2, p3 = vs[max(0, i - 1)], vs[i], vs[i + 1], vs[min(len(vs) - 1, i + 2)]
    u = (t - ts[i]) / max(1e-9, ts[i + 1] - ts[i])
    v = 0.5 * ((2 * p1) + (p2 - p0) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u * u + (3 * p1 - p0 - 3 * p2 + p3) * u ** 3)
    return v if len(v) > 1 else float(v[0])


def bend(points, steps):
    """A smooth path of steps + 1 points through a few control points."""
    n = len(points) - 1
    return [curve([(i / n, p) for i, p in enumerate(points)], k / steps) for k in range(steps + 1)]


class Sculpt:
    def __init__(self, name):
        self.name = name
        self.v, self.w = [], []                 # points; per point [(bone, weight), ...]
        self.f, self.fst = [], []               # faces (point indices); per corner (s, t)
        self.fmat, self.fdetail, self.fpart, self.fcrease = [], [], [], []
        self.floose = []                        # faces given without saying which side is out (see finish.face_out)
        self.paints, self.bones, self.decals = {}, {}, []
        self.slots = {}                         # paint name -> material slot, for parts the game colours itself
        self.parts = 0
        self._m = [np.eye(4)]
        self._bone, self._detail, self._crease = None, 1.0, 50.0
        self.hewn = 0.0                         # boxes with a bevel up to this are cut crooked instead of chamfered
        self.thrift = 0.0                       # over 0: small round things get as few sides as their size deserves (a knob needn't be a ball)
        self.sparing = False                    # as few triangles as will do: points and rings that hardly show are left out as well
        self.rng = np.random.default_rng(abs(hash_name(name)) % (2 ** 32))
        self.rest, self.moves, self.nears, self.fxs = {}, {}, {}, []           # (a prop's joints: how they lie, what they do, what they do when somebody's near, and what comes off it)

    # ------------------------------------------------------------ settings that hold for a while
    @contextlib.contextmanager
    def at(self, pos=(0, 0, 0), rot=(0, 0, 0), scale=1.0, bone=None, detail=None, crease=None):
        m = np.eye(4)
        r = rot if isinstance(rot, np.ndarray) and rot.shape == (3, 3) else euler(*rot)
        m[:3, :3] = r @ np.diag(np.broadcast_to(np.array(scale, float), 3))
        m[:3, 3] = pos
        keep = self._bone, self._detail, self._crease
        self._m.append(self._m[-1] @ m)
        if bone is not None:
            self._bone = bone
        if detail is not None:
            self._detail = detail
        if crease is not None:
            self._crease = crease
        try:
            yield self
        finally:
            self._m.pop()
            self._bone, self._detail, self._crease = keep

    def bone(self, name, pos, parent=None):
        self.bones[name] = (parent, np.array(pos, float))

    # ------------------------------------------------------------ a prop's rig (rig.py)
    def joint(self, name, pos=(0, 0, 0), parent=None, rot=(0, 0, 0)):
        """A joint of a prop, at a place in whatever frame holds now; its turns go about that frame's axes (turned by rot)."""
        m = self._m[-1]; R = m[:3, :3] / max(1e-9, float(np.cbrt(abs(np.linalg.det(m[:3, :3]))))); self.bones[name] = (parent, m[:3, :3] @ np.array(pos, float) + m[:3, 3]); self.rest[name] = R @ euler(*rot); return name

    def move(self, joint, every, lasts=None, shift=0.0, near=None, **keys):
        """What a joint does every so many seconds: a go of 'lasts' seconds, then rest (None: round and round). near: only when somebody's that close (metres)."""
        d = dict(every=float(every), lasts=None if lasts is None else float(lasts), shift=float(shift), keys=keys)
        if near:
            d['reach'] = float(near); self.nears[joint] = d
        else:
            self.moves[joint] = d

    def look(self, joint, reach=4.0, turn=50, nod=0):
        """It turns to whoever's near (degrees at most, left and right; up and down)."""
        self.nears[joint] = dict(code=-1, a=math.radians(turn), b=math.radians(nod), reach=float(reach))

    def lean(self, joint, reach=3.0, by=12):
        """It leans to whoever's near (or away from them, by under 0), degrees."""
        self.nears[joint] = dict(code=-2, a=math.radians(by), b=0.0, reach=float(reach))

    def press(self, joint, reach=.75, by=.35):
        """It gives under whoever's on it: this much flatter."""
        self.nears[joint] = dict(code=-3, a=float(by), b=0.0, reach=float(reach))

    def fx(self, what, at=(0, 0, 0), bone=None, rot=(0, 0, 0), **over):
        """Something that comes off it (rig.FX), from a place in the frame that holds now; it goes with a joint if it's given one (or one holds now)."""
        from . import rig
        m = self._m[-1]; k = float(np.cbrt(abs(np.linalg.det(m[:3, :3])))); b = bone if bone is not None else self._bone if isinstance(self._bone, str) else None
        self.fxs.append(rig.effect(what, m[:3, :3] @ np.array(at, float) + m[:3, 3], b, m[:3, :3] / max(1e-9, k) @ euler(*rot), over))

    def paint(self, name, kind, color=(0.5, 0.5, 0.5), slot=None, **kw):
        self.paints[name] = dict(kind=kind, color=np.array(color[:3], float), **kw)
        if slot:
            self.slots[name] = slot
        return name

    def decal(self, fn):
        """fn(texels) repaints over what's there: texels has P, N, st, mat, rgb, glow."""
        self.decals.append(fn)

    def stamp(self, picture, at, size, colour, normal=(0, 0, 1), up=(0, 1, 0), frame=0, deep=.05, relief=.5, only=None, turn=0.0):
        """A little picture (sprites.py) painted, or carved (relief), on whatever is at a place: size across, facing 'normal'."""
        from . import paint
        m = self._m[-1]; R = m[:3, :3] / max(1e-9, float(np.cbrt(abs(np.linalg.det(m[:3, :3]))))); c = m[:3, :3] @ np.array(at, float) + m[:3, 3]; k = float(np.cbrt(abs(np.linalg.det(m[:3, :3])))); n = R @ (np.array(normal, float) / np.linalg.norm(normal)); u = R @ np.array(up, float); u = u - n * (u @ n); u /= np.linalg.norm(u); r = np.cross(u, n); h = size * k / 2; col = None if colour is None else paint.C(colour); q = math.radians(turn); r, u = r * math.cos(q) + u * math.sin(q), u * math.cos(q) - r * math.sin(q)

        def on(T, names):
            d = T.P - c; a, b = d @ r / h, d @ u / h; near = (np.abs(d @ n) < deep * k + h * .25) & (T.N @ n > .15) & (np.abs(a) < 1.15) & (np.abs(b) < 1.15)
            if only is not None:
                near &= np.isin(T.mat, [names.index(x) for x in ([only] if isinstance(only, str) else only) if x in names])
            if not near.any():
                return
            w = paint.stamp(picture, a, b, frame); e = .16; hi, lo = paint.stamp(picture, a + e, b - e, frame), paint.stamp(picture, a - e, b + e, frame); x = relief * ((w > .4) & (lo < .4)) * 1.0 - relief * ((w > .4) & (hi < .4)) * 1.0 - relief * .7 * ((w < .4) & (lo > .4)); base = T.rgb if col is None else paint.mix(T.rgb, paint.ramp(np.broadcast_to(col, T.rgb.shape), x * 1.1 + np.clip(T.rgb.mean(1) * 1.4 - .75, -.35, .25)), np.clip(w * 1.4, 0, 1)); out = np.where((w > .4)[:, None] | (x != 0)[:, None], np.clip(base * (1 + (x * .8)[:, None]), 0, 1), T.rgb); T.rgb[near] = out[near]
        self.decals.append(on)

    # ------------------------------------------------------------ as many sides as it's big enough to need
    def _big(self, r):
        return float(r) * float(np.cbrt(abs(np.linalg.det(self._m[-1][:3, :3])))) / max(self.thrift, 1e-6)

    def _sides(self, n, r):
        if not self.thrift:
            return n
        r = self._big(r); return min(n, next((k for lim, k in ((.016, 3), (.050, 4), (.095, 5), (.17, 6), (.27, 7), (.40, 8), (.62, 10), (1.1, 12)) if r < lim), n))

    def _bands(self, k, r):
        if not self.thrift:
            return k
        r = self._big(r); return min(k, next((j for lim, j in ((.040, 2), (.13, 3), (.30, 4), (.75, 5)) if r < lim), k))

    def _straighten(self, P, R, r):
        """Leaves out the points of a path that hardly bend it, or swell it."""
        if not self.thrift or len(P) < 3:
            return P, R
        tol = .16 * r + .003 / max(1e-6, self._big(1) * self.thrift); Q = np.concatenate([P, np.array(R, float)[:, None] * 1.4], 1); keep = {0, len(P) - 1}; todo = [(0, len(P) - 1)]
        while todo:
            a, b = todo.pop()
            if b - a < 2:
                continue
            d = Q[b] - Q[a]; l = d @ d; t = np.clip((Q[a + 1:b] - Q[a]) @ d / l, 0, 1) if l > 1e-12 else np.zeros(b - a - 1); e = np.linalg.norm(Q[a + 1:b] - Q[a] - t[:, None] * d, axis=1); k = int(e.argmax())
            if e[k] > tol:
                keep.add(a + 1 + k); todo += [(a, a + 1 + k), (a + 1 + k, b)]
        i = sorted(keep); return P[i], [R[j] for j in i]

    def _plump(self, n, was):
        """How much wider a round thing has to be drawn once it has fewer sides, not to look thinner (nor to come away from what it leaned on)."""
        if not self.sparing or n >= was:
            return 1.0
        f = lambda k: 1 + .5 * (math.sqrt(math.pi / (k / 2 * math.sin(math.tau / k))) - 1)
        return f(n) / f(was)

    def _thin(self, R, mat, ts, closed):
        """Rings without the points, and without the rings, that hardly change the shape. (Only for what has to be very thrifty.)"""
        k, n = R.shape[:2]; r = .5 * float(np.linalg.norm(np.ptp(R, axis=1), axis=1).max()) / math.sqrt(2); w = 1 / max(1e-9, self._big(1) * self.thrift)
        low = self._sides(n, r) if closed else 2; tol = r * (.34 if self._big(r) < .05 else .26 if self._big(r) < .11 else .17) if closed else .003 * w + .05 * r; J = list(range(n))
        if closed and n >= 6 or not closed and n > 3:
            while len(J) > max(low, 3 if closed else 2):
                m = len(J); C = R[:, J]; a, b = np.roll(C, 1, 1), np.roll(C, -1, 1); d = b - a; l = (d * d).sum(2); u = np.clip(((C - a) * d).sum(2) / np.maximum(l, 1e-15), 0, 1); e = np.linalg.norm(C - a - u[:, :, None] * d, axis=2).max(0)
                if not closed:
                    e[0] = e[-1] = 1e9
                i = int(e.argmin())
                if e[i] > tol:
                    break
                J.pop(i)
            if len(J) < n:
                mid = R.mean(1, keepdims=True); q = np.linalg.norm(R - mid, axis=2); h = q.max(1); round_ = closed and (np.std(q, axis=1)[h > 1e-6] < .16 * h[h > 1e-6]).all(); R = R[:, J]
                if round_:
                    R = mid + (R - mid) * self._plump(len(J), n)
        if k > 2:
            Q = R.reshape(k, -1) / math.sqrt(R.shape[1]); keep = {0, k - 1} | ({i for i in range(1, k - 1) if mat[i - 1] != mat[i]} if isinstance(mat, (list, tuple)) else set()); todo = list(zip(sorted(keep), sorted(keep)[1:])); tol = .002 * w + (.12 if self._big(r) < .11 else .085) * r
            while todo:
                a, b = todo.pop()
                if b - a < 2:
                    continue
                d = Q[b] - Q[a]; l = d @ d; u = np.clip((Q[a + 1:b] - Q[a]) @ d / l, 0, 1) if l > 1e-15 else np.zeros(b - a - 1); e = np.linalg.norm(Q[a + 1:b] - Q[a] - u[:, None] * d, axis=1); i = int(e.argmax())
                if e[i] > tol:
                    keep.add(a + 1 + i); todo += [(a, a + 1 + i), (a + 1 + i, b)]
            wide = np.linalg.norm(np.ptp(R, axis=1), axis=1)
            if len(keep) == 2 and wide.argmax() not in (0, k - 1) and wide[[0, -1]].max() < .5 * wide.max():      # (a ball's still a ball)
                keep.add(int(wide.argmax()))
            if len(keep) < k:
                I = sorted(keep); R = R[I]
                if isinstance(mat, (list, tuple)):
                    mat = [mat[i] for i in I[:-1]]
                if ts is not None:
                    ts = [ts[i] for i in I]
        return R, mat, ts

    # ------------------------------------------------------------ the one way in
    def mesh(self, v, f, mat, st=None, bone=None, detail=None, crease=None, orient=True):
        v = np.asarray(v, float)
        m = self._m[-1]
        p = v @ m[:3, :3].T + m[:3, 3]
        f = [tuple(int(i) for i in q) for q in f]
        if st is None:
            lo, hi = v.min(0), v.max(0)
            span = np.maximum(hi - lo, 1e-6)
            st = [[((v[i, 0] - lo[0]) / span[0], (v[i, 1] - lo[1]) / span[1]) for i in q] for q in f]
        flip = False
        if orient:
            c = p.mean(0)
            vol = 0.0
            for q in f:
                a = p[q[0]] - c
                for k in range(1, len(q) - 1):
                    vol += np.dot(a, np.cross(p[q[k]] - c, p[q[k + 1]] - c))
            flip = vol < 0
        elif np.linalg.det(m[:3, :3]) < 0:
            flip = True
        if flip:
            f = [q[::-1] for q in f]
            st = [list(s)[::-1] for s in st]
        base = len(self.v)
        b = bone if bone is not None else self._bone
        for i in range(len(p)):
            self.v.append(p[i])
            w = b(p[i]) if callable(b) else b
            self.w.append([(w, 1.0)] if isinstance(w, str) else list(w or []))
        for q, s in zip(f, st):
            if len(set(q)) < 3:
                continue
            self.f.append(tuple(i + base for i in q))
            self.fst.append([tuple(x) for x in s])
            self.fmat.append(mat[len(self.f) % len(mat)] if isinstance(mat, list) else mat)
            self.fdetail.append(self._detail if detail is None else detail)
            self.fcrease.append(self._crease if crease is None else crease)
            self.fpart.append(self.parts)
            self.floose.append(not orient)
        self.parts += 1
        return base

    # ------------------------------------------------------------ bodies of rings
    def rings(self, rings, mat, cap0=True, cap1=True, closed=True, ts=None, **kw):
        """A skin over rings of points (each n x 3). mat: one paint, or one per band."""
        R = np.array(rings, float)
        if self.sparing:
            R, mat, ts = self._thin(R, mat, ts, closed)
        k, n = R.shape[:2]
        v = R.reshape(-1, 3)
        if ts is None:
            mid = R.mean(1)
            L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1))])
            ts = L / max(L[-1], 1e-9)
        groups = {}
        for i in range(k - 1):
            m = mat[i] if isinstance(mat, (list, tuple)) else mat
            for j in range(n if closed else n - 1):
                j1 = (j + 1) % n
                q = (i * n + j, i * n + j1, (i + 1) * n + j1, (i + 1) * n + j)
                s = ((j / n, ts[i]), ((j + 1) / n, ts[i]), ((j + 1) / n, ts[i + 1]), (j / n, ts[i + 1]))
                groups.setdefault(m, []).append((q, s))
        mats = mat if isinstance(mat, (list, tuple)) else [mat]
        if cap0:
            groups.setdefault(cap0 if isinstance(cap0, str) else mats[0], []).append((tuple(range(n))[::-1], [(j / n, 0.0) for j in range(n)][::-1]))
        if cap1:
            groups.setdefault(cap1 if isinstance(cap1, str) else mats[-1], []).append((tuple((k - 1) * n + j for j in range(n)), [(j / n, 1.0) for j in range(n)]))
        faces, sts, fm = [], [], []
        for m, items in groups.items():
            for q, s in items:
                # points that came together (a pole) leave a triangle
                qq, ss = [], []
                for a, b in zip(q, s):
                    if not any(np.allclose(v[a], v[c], atol=1e-7) for c in qq):
                        qq.append(a); ss.append(b)
                if len(qq) >= 3:
                    faces.append(tuple(qq)); sts.append(ss); fm.append(m)
        # weld the poles
        key, remap, keep = {}, {}, []
        for i, p in enumerate(v):
            t = tuple(np.round(p, 7))
            if t not in key:
                key[t] = len(keep); keep.append(p)
            remap[i] = key[t]
        faces = [tuple(remap[i] for i in q) for q in faces]
        start = len(self.f)
        self.mesh(np.array(keep), faces, fm[0], st=sts, **kw)
        # (faces with fewer than three points were dropped by mesh; none are here)
        for a, m in enumerate(fm):
            self.fmat[start + a] = m

    @staticmethod
    def ring(c, rx, rz, n=8, power=2.0, phase=0.0, tilt=None, shape=None):
        """A ring lying flat (its normal up): a circle (power 2) to a rounded box (power 4+)."""
        out = []
        for j in range(n):
            a = (j + phase) / n * math.tau
            x, z = math.sin(a), -math.cos(a)            # starts at the front (-Z), goes round by +X
            if power != 2.0:
                k = (abs(x) ** power + abs(z) ** power) ** (-1.0 / power)
                x, z = x * k, z * k
            p = np.array([x * rx, 0.0, z * rz])
            if shape is not None:
                p = np.array(shape(a, p), float)
            out.append(p)
        out = np.array(out)
        if tilt is not None:
            out = out @ (tilt if isinstance(tilt, np.ndarray) else euler(*tilt)).T
        return out + np.array(c, float)

    def loft(self, sections, mat, n=8, power=2.0, phase=0.0, **kw):
        """sections: (y or (x, y, z), rx, rz[, dict(tilt=, power=, shape=)])."""
        rs = []
        for s in sections:
            c = s[0] if np.ndim(s[0]) else (0, s[0], 0)
            o = dict(power=power, phase=phase)
            if len(s) > 3:
                o.update(s[3])
            rs.append(self.ring(c, max(s[1], 1e-4), max(s[2], 1e-4), n, **o))
        self.rings(rs, mat, **kw)

    def lathe(self, profile, mat, n=10, sx=1.0, sz=1.0, **kw):
        """profile: (radius, height) up the outside."""
        was = n; n = self._sides(n, max(r for r, _ in profile) * max(sx, sz)); f = self._plump(n, was); sx, sz = sx * f, sz * f
        kw.setdefault('cap0', profile[0][0] > 1e-3)
        kw.setdefault('cap1', profile[-1][0] > 1e-3)
        self.rings([self.ring((0, y, 0), max(r, 1e-5) * sx, max(r, 1e-5) * sz, n, phase=kw.get('phase', 0.0)) if r > 1e-3 else np.repeat([[0.0, y, 0.0]], n, 0)
                    for r, y in profile], mat, **{k: x for k, x in kw.items() if k != 'phase'})

    def blob(self, c, r, mat, n=8, k=5, power=2.0, rot=(0, 0, 0), shape=None, **kw):
        """A ball: radii r (a number or three), n round and k bands up."""
        r = np.broadcast_to(np.array(r, float), 3)
        was, wask = n, k; n, k = self._sides(n, max(r[0], r[2])), self._bands(k, max(r)); f = self._plump(n, was); r = r * [f, self._plump(2 * k, 2 * wask), f]
        rs = []
        for i in range(k + 1):
            a = -math.pi / 2 + math.pi * i / k
            y, m = math.sin(a), math.cos(a)
            if i in (0, k):
                rs.append(np.repeat([[0, y * r[1], 0]], n, 0))
            else:
                rs.append(self.ring((0, y * r[1], 0), m * r[0], m * r[2], n, power=power))
        rs = np.array(rs)
        if shape is not None:
            rs = np.array([[shape(p) for p in q] for q in rs])
        with self.at(c, rot):
            self.rings(rs, mat, cap0=False, cap1=False, **kw)

    def tube(self, path, radii, mat, n=6, section=None, flat=(1.0, 1.0), up=(0, 1, 0.01), twist=0.0, power=2.0, phase=0.0, **kw):
        """A tube along a path. radii: a number, a list, or (t, r) keys. flat: how wide and how thick against the radius."""
        P = np.array(path, float)
        k = len(P)
        if np.ndim(radii) == 0:
            R = [radii] * k
        elif np.ndim(radii[0]):
            R = [curve(radii, i / (k - 1)) for i in range(k)]
        else:
            R = list(radii)
        if self.thrift and section is None and not twist and np.ndim(kw.get('mat')) == 0 and not isinstance(mat, (list, tuple)):
            P, R = self._straighten(P, R, max(R)); k = len(P); was = n; n = self._sides(n, max(R) * max(flat)); f = self._plump(n, was); R = [r * f for r in R]
        T = np.gradient(P, axis=0)
        T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
        u = np.array(up, float)
        if abs(np.dot(u / np.linalg.norm(u), T[0])) > 0.97:
            u = np.array([0.02, 0.05, 1.0])
        side = np.cross(u, T[0]); side /= np.linalg.norm(side)
        rs = []
        for i in range(k):
            side = side - T[i] * np.dot(side, T[i]); side /= np.linalg.norm(side) + 1e-12
            nor = np.cross(T[i], side)
            tw = math.radians(twist) * i / max(1, k - 1)
            ring = []
            for j in range(n if section is None else len(section)):
                if section is None:
                    a = (j + phase) / n * math.tau
                    x, y = math.cos(a), math.sin(a)
                    if power != 2.0:
                        q = (abs(x) ** power + abs(y) ** power) ** (-1.0 / power)
                        x, y = x * q, y * q
                else:
                    x, y = section[j]
                x, y = x * flat[0], y * flat[1]
                x, y = x * math.cos(tw) - y * math.sin(tw), x * math.sin(tw) + y * math.cos(tw)
                ring.append(P[i] + (side * x + nor * y) * max(R[i], 1e-5))
            rs.append(ring)
        if R[0] < 2e-3 * getattr(self, 'fine', 1):
            rs[0] = [P[0]] * len(rs[0]); kw.setdefault('cap0', False)
        if R[-1] < 2e-3 * getattr(self, 'fine', 1):
            rs[-1] = [P[-1]] * len(rs[-1]); kw.setdefault('cap1', False)
        self.rings(rs, mat, **kw)

    def spike(self, base, tip, r, mat, n=5, curl=(0, 0, 0), steps=2, flat=(1.0, 1.0), **kw):
        """A horn, claw or thorn from base to tip, bowed out by curl at its middle."""
        a, b, c = np.array(base, float), np.array(tip, float), np.array(curl, float)
        path = [a + (b - a) * t + c * (4 * t * (1 - t)) for t in np.linspace(0, 1, steps + 1)]
        self.tube(path, [r * (1 - t) ** 0.8 for t in np.linspace(0, 1, steps + 1)], mat, n=n, flat=flat, **kw)

    # ------------------------------------------------------------ boxes and cut sheets
    def box(self, c, size, mat, rot=(0, 0, 0), bevel=0.0, taper=(1.0, 1.0), shear=(0.0, 0.0), sag=0.0, **kw):
        """A box, its long edges and top chamfered by 'bevel' (metres), its top drawn in by taper and slid by shear."""
        sx, sy, sz = [x / 2.0 for x in size]
        b = min(bevel, 0.45 * 2 * min(sx, sy, sz))
        rough = b if self.hewn and 0 < b <= self.hewn else 0.0        # (a small bevel on a prop: no chamfer, only a crooked cut)
        if rough or self.thrift and b > 0 and self._big(max(size)) < .55:       # (nor does anything small)
            b = 0.0

        def ring(y, ix, iz, f):
            kx, kz = lerp(1, taper[0], f), lerp(1, taper[1], f)
            ox, oz = shear[0] * f, shear[1] * f
            x, z = (sx - ix) * kx, (sz - iz) * kz
            if b <= 0:
                q = [(-x, -z), (x, -z), (x, z), (-x, z)]
            else:
                q = [(-x + b, -z), (x - b, -z), (x, -z + b), (x, z - b), (x - b, z), (-x + b, z), (-x, z - b), (-x, -z + b)]
            return [(p[0] + ox, y, p[1] + oz) for p in q]
        if b <= 0:
            rs = [ring(-sy, 0, 0, 0), ring(sy, 0, 0, 1)]
        else:
            f = b / (2 * sy)
            rs = [ring(-sy, b * 0.7, b * 0.7, 0), ring(-sy + b, 0, 0, f), ring(sy - b, 0, 0, 1 - f), ring(sy, b * 0.7, b * 0.7, 1)]
        if rough:
            rs = [[tuple(np.array(p) + self.rng.uniform(-rough, rough, 3)) for p in r] for r in rs]
        if sag:
            rs = [[(p[0], p[1] + sag * (1 - (p[0] / sx) ** 2), p[2]) for p in r] for r in rs]
        with self.at(c, rot):
            self.rings(rs, mat, **kw)

    def rubbed(self, c, size, b, mat, rot=(0, 0, 0), **kw):
        """A box with every edge and corner rubbed off by b: a die, a block that's been handled."""
        h = np.array(size, float) / 2; at, V = {}, []
        for a in range(3):
            for k in range(8):
                g = np.array([1 if k >> i & 1 else -1 for i in range(3)]); at[a, k] = len(V); V.append(g * np.where(np.arange(3) == a, h, h - b))
        F = [[at[a, k] for k in range(8) if (k >> a & 1) == q] for a in range(3) for q in (0, 1)]
        for a, d in ((0, 1), (0, 2), (1, 2)):
            o = 3 - a - d
            for p in (0, 1):
                for q in (0, 1):
                    k = p << a | q << d; F.append([at[a, k], at[d, k], at[d, k | 1 << o], at[a, k | 1 << o]])
        F += [[at[0, k], at[1, k], at[2, k]] for k in range(8)]; V, out = np.array(V), []
        for f in F:             # each goes round so that it faces out
            m = V[f].mean(0); u = V[f[0]] - m; u /= np.linalg.norm(u); w = np.cross(m / np.linalg.norm(m), u); f = sorted(f, key=lambda i: math.atan2((V[i] - m) @ w, (V[i] - m) @ u)); n = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); out.append(tuple(f if n @ m > 0 else f[::-1]))
        with self.at(c, rot):
            self.mesh(V, out, mat, **{**dict(crease=20), **kw})

    def slab(self, outline, thick, mat, c=(0, 0, 0), rot=(0, 0, 0), edge=None, back=None, bulge=0.0, inset=0.0, warp=None, **kw):
        """A sheet cut to an outline (x, y points going round), 'thick' deep in z. bulge: how far its middle swells out at the
        front and back. warp(p) bends it afterwards. edge / back: other paints for the rim and the back."""
        O = np.array(outline, float)
        n = len(O)
        mid = O.mean(0)
        lo, span = O.min(0), np.maximum(np.ptp(O, axis=0), 1e-6)
        st = lambda p: tuple((np.array(p[:2]) - lo) / span)
        v, f, m = [], [], []
        for z in (-thick / 2.0, thick / 2.0):
            v += [(x, y, z) for x, y in O]
        fr, bk = -thick / 2.0, thick / 2.0
        if inset > 0:
            I = mid + (O - mid) * (1 - inset)
            v += [(x, y, fr - bulge) for x, y in I] + [(x, y, bk + bulge) for x, y in I]
        else:
            v += [(mid[0], mid[1], fr - bulge), (mid[0], mid[1], bk + bulge)]
        for i in range(n):
            j = (i + 1) % n
            f.append((i, j, n + j, n + i)); m.append(edge or mat)
            if inset > 0:
                f.append((i, 2 * n + i, 2 * n + j, j)); m.append(mat)
                f.append((n + i, n + j, 3 * n + j, 3 * n + i)); m.append(back or mat)
            elif bulge > 0:
                f.append((i, 2 * n, j)); m.append(mat)
                f.append((n + i, n + j, 2 * n + 1)); m.append(back or mat)
        if inset > 0:
            f.append(tuple(2 * n + i for i in range(n))[::-1]); m.append(mat)
            f.append(tuple(3 * n + i for i in range(n))); m.append(back or mat)
        elif bulge <= 0:
            f.append(tuple(range(n))[::-1]); m.append(mat)
            f.append(tuple(n + i for i in range(n))); m.append(back or mat)
        v = np.array(v, float)
        sts = [[st(v[i]) for i in q] for q in f]
        if warp is not None:
            v = np.array([warp(p) for p in v], float)
        start = len(self.f)
        with self.at(c, rot):
            self.mesh(v, f, mat, st=sts, **kw)
        for a, x in enumerate(m):
            if start + a < len(self.fmat):
                self.fmat[start + a] = x

    def sheet(self, fn, nu, nv, thick, mat, back=None, edge=None, **kw):
        """Cloth: fn(u, v) -> point over 0..1 x 0..1 (v runs down), made two-sided with a rim. back: the lining's paint."""
        G = np.array([[fn(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)], float)
        du = np.gradient(G, axis=1); dv = np.gradient(G, axis=0)
        n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2)[..., None] + 1e-12
        A, B = (G + n * thick / 2).reshape(-1, 3), (G - n * thick / 2).reshape(-1, 3)
        w = nu + 1
        off = len(A)
        v = np.concatenate([A, B])
        f, st, m = [], [], []
        uv = lambda i, j: (i / nu, j / nv)
        for j in range(nv):
            for i in range(nu):
                a, b, c, d = j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i
                q = [uv(i, j), uv(i + 1, j), uv(i + 1, j + 1), uv(i, j + 1)]
                f.append((a, b, c, d)); st.append(q); m.append(mat)
                f.append((d + off, c + off, b + off, a + off)); st.append(q[::-1]); m.append(back or mat)
        rim = [(i, 0) for i in range(nu)] + [(nu, j) for j in range(nv)] + [(i, nv) for i in range(nu, 0, -1)] + [(0, j) for j in range(nv, 0, -1)]
        for k, (i, j) in enumerate(rim):
            i1, j1 = rim[(k + 1) % len(rim)]
            a, b = j * w + i, j1 * w + i1
            f.append((b, a, a + off, b + off)); st.append([uv(i1, j1), uv(i, j), uv(i, j), uv(i1, j1)]); m.append(edge or mat)
        start = len(self.f)
        kw.setdefault('orient', False)
        self.mesh(v, f, mat, st=st, **kw)
        for a, x in enumerate(m):
            self.fmat[start + a] = x

    def belt(self, c, rx, rz, width, thick, mat, n=10, tilt=None, power=2.0, **kw):
        """A band round something: outside, both rims and nothing inside."""
        n = self._sides(n, max(rx, rz) * 1.3)
        R = lambda y, o: self.ring((0, y, 0), rx + o, rz + o, n, power=power)
        rs = [R(-width / 2, -thick), R(-width / 2, thick), R(width / 2, thick), R(width / 2, -thick)]
        with self.at(c, tilt if tilt is not None else (0, 0, 0)):
            self.rings(rs, mat, cap0=False, cap1=False, **kw)

    def ringtube(self, c, R, r, mat, n=10, k=5, rot=(0, 0, 0), arc=360.0, sx=1.0, sy=1.0, **kw):
        """A ring (torus) standing in the XY plane, or part of one."""
        full = arc >= 359.9
        if self.thrift:
            n, k = max(3, self._sides(n, R * max(sx, sy) * 1.5)) if full else n, 3 if self._big(r) < .03 else min(k, 4 if self._big(r) < .09 else 5)
        rs = []
        steps = n if full else n + 1
        for i in range(steps):
            a = math.radians(arc) * i / n
            o = np.array([math.cos(a) * sx, math.sin(a) * sy, 0])
            rs.append([o * (R + r * math.cos(b)) + np.array([0, 0, r * math.sin(b)]) for b in [math.tau * j / k for j in range(k)]])
        with self.at(c, rot):
            if full:
                rs = np.array(rs)
                v = rs.reshape(-1, 3)
                f, st = [], []
                for i in range(n):
                    for j in range(k):
                        i1, j1 = (i + 1) % n, (j + 1) % k
                        f.append((i * k + j, i1 * k + j, i1 * k + j1, i * k + j1))
                        st.append([(j / k, i / n), (j / k, (i + 1) / n), ((j + 1) / k, (i + 1) / n), ((j + 1) / k, i / n)])
                self.mesh(v, f, mat, st=st, **kw)
            else:
                self.rings(rs, mat, **kw)

    def gem(self, c, r, h, mat, n=6, rot=(0, 0, 0), low=0.45, **kw):
        """A cut crystal: a girdle, a pointed top and a shorter pointed foot."""
        with self.at(c, rot, crease=5.0):
            self.lathe([(0, -h * low), (r, -h * 0.05), (r * 0.92, h * 0.12), (0, h * (1 - low))], mat, n=n, **kw)

    # ------------------------------------------------------------ after modelling
    def warp(self, fn, since=0):
        """Moves every point (from part 'since' on) by fn(p) -> p."""
        idx = sorted({i for q, p in zip(self.f, self.fpart) if p >= since for i in q})
        for i in idx:
            self.v[i] = np.array(fn(self.v[i]), float)

    def arrays(self):
        return np.array(self.v, float), self.f

    def tris(self):
        return sum(len(q) - 2 for q in self.f)


def hash_name(s):
    h = 2166136261
    for ch in s.encode('utf-8'):
        h = ((h ^ ch) * 16777619) & 0xffffffff
    return h
