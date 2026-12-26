"""How a spell's creature moves: its performance, written as poses and beats and turned into the curves the game plays.

Six clips a creature, one for each beat of a spell (SPELL_ANIMATIONS.md): Arrive, Show, Idle, Attack, Strike, Leave. Every clip but Idle is
timed from 0 to 1 (the game plays it as long as the beat lasts; SECONDS is what it's about). In Attack, .5 is the moment it lets go or sets off,
1 the moment it hits.

    m = Moves(bones, legs=..., springs=...)
    a = m.show                       # one clip
    a.k('Head', rx=[(0, 0), (.3, -25), (.6, 10), (1, 0)])        keys: a value at a time, run smoothly together
    a.w('WingL', rz=(30, 6))                                     a wave: how far, how many times (phase, middle), under an envelope
    a.foot('FL', [(.2, (0, 0, 0)), (.3, (0, .4, .2)), (.4, (0, 0, .5))])     where a foot goes; the leg follows
    a.air([(.1, 0), (.2, 1), (.4, 1), (.5, 0)])                  0: its feet stay where they stand; 1: they go with the body

Turns are the game's own (rx over 0 tips forward, ry turns to its right, rz lifts its right side), in degrees; steps in the model's metres, x to
its right, z ahead. What hangs loose (tails, ears, manes, capes: 'springs') trails after the rest by itself. The curves are fitted with as few keys
as hold their shape."""
import base64
import math

import numpy as np

from psxkit.sculpt import euler

CLIPS = ('Arrive', 'Show', 'Idle', 'Attack', 'Strike', 'Leave')
SECONDS = dict(Arrive=2.0, Show=5.0, Idle=2.4, Attack=2.2, Strike=1.1, Leave=1.5)
CHANNELS = ('rx', 'ry', 'rz', 'x', 'y', 'z', 'sx', 'sy', 'sz')
FPS = 30


# ------------------------------------------------------------------ curves
def keys(kv, t):
    """A curve through (time, value) keys that never overshoots them. A plain list of values is spread evenly."""
    if np.ndim(kv) == 0:
        return np.full(len(t), float(kv))
    kv = list(kv)
    if not isinstance(kv[0], (tuple, list, np.ndarray)):
        kv = [(i / (len(kv) - 1), v) for i, v in enumerate(kv)]
    T = np.array([k[0] for k in kv], float); V = np.array([k[1] for k in kv], float); n = len(T)
    if n == 1:
        return np.full(len(t), V[0])
    T = T + np.arange(n) * 1e-7; d = np.diff(V) / np.diff(T); m = np.zeros(n)
    for i in range(1, n - 1):
        if d[i - 1] * d[i] > 0:
            a, b = T[i] - T[i - 1], T[i + 1] - T[i]; m[i] = (a + b) / ((b * 2 + a) / 3 / d[i - 1] + (b + a * 2) / 3 / d[i]) if False else 3 * (a + b) / ((2 * b + a) / d[i - 1] + (b + 2 * a) / d[i])
    i = np.clip(np.searchsorted(T, t, side='right') - 1, 0, n - 2); h = T[i + 1] - T[i]; u = np.clip((t - T[i]) / h, 0, 1)
    return (2 * u ** 3 - 3 * u ** 2 + 1) * V[i] + (u ** 3 - 2 * u ** 2 + u) * h * m[i] + (-2 * u ** 3 + 3 * u ** 2) * V[i + 1] + (u ** 3 - u ** 2) * h * m[i + 1]


def fit(t, v, tol):
    """The fewest (time, value, slope) keys whose curve stays within tol of these samples."""
    if np.ptp(v) < tol:
        return [(t[0], float(v.mean()), 0.0)]
    s = np.gradient(v, t); keep = {0, len(t) - 1}
    todo = [(0, len(t) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        h = t[b] - t[a]; u = (t[a:b + 1] - t[a]) / h
        c = (2 * u ** 3 - 3 * u ** 2 + 1) * v[a] + (u ** 3 - 2 * u ** 2 + u) * h * s[a] + (-2 * u ** 3 + 3 * u ** 2) * v[b] + (u ** 3 - u ** 2) * h * s[b]
        e = np.abs(c - v[a:b + 1]); k = int(e.argmax())
        if e[k] > tol:
            k = a + min(max(k, 1), b - a - 1); keep.add(k); todo += [(a, k), (k, b)]
    return [(t[i], float(v[i]), float(s[i])) for i in sorted(keep)]


# ------------------------------------------------------------------ turns
def turns(rx, ry, rz):
    """Unity's Quaternion.Euler for many at once: n x 3 x 3."""
    x, y, z = np.radians(rx), np.radians(ry), np.radians(rz); cx, sx, cy, sy, cz, sz = np.cos(x), np.sin(x), np.cos(y), np.sin(y), np.cos(z), np.sin(z)
    return np.stack([np.stack([cy * cz + sy * sx * sz, -cy * sz + sy * sx * cz, sy * cx], -1), np.stack([cx * sz, cx * cz, -sx], -1), np.stack([-sy * cz + cy * sx * sz, sy * sz + cy * sx * cz, cy * cx], -1)], -2)


def angles(R):
    """The same turns as (rx, ry, rz) degrees, run on from one to the next without a jump."""
    x = np.arcsin(np.clip(-R[:, 1, 2], -1, 1)); y = np.arctan2(R[:, 0, 2], R[:, 2, 2]); z = np.arctan2(R[:, 1, 0], R[:, 1, 1]); out = np.degrees(np.stack([x, y, z], 1))
    for i in range(1, len(out)):
        a = out[i]; b = np.array([180 - a[0], a[1] + 180, a[2] + 180]); best = None
        for q in (a, b):
            q = q + 360 * np.round((out[i - 1] - q) / 360); e = np.abs(q - out[i - 1]).sum()
            if best is None or e < best[0]:
                best = (e, q)
        out[i] = best[1]
    return out


def frame(a, n):
    """An upright set of axes: along a, about n (n x 3 each)."""
    a = a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12); c = np.cross(n, a); c = c / (np.linalg.norm(c, axis=-1, keepdims=True) + 1e-12); return np.stack([a, np.cross(a, c), c], -1)


def swing(a, b):
    """The least turn that takes direction a to direction b (n x 3 each)."""
    a = a / (np.linalg.norm(a, axis=-1, keepdims=True) + 1e-12); b = b / (np.linalg.norm(b, axis=-1, keepdims=True) + 1e-12); v = np.cross(a, b); c = (a * b).sum(-1); k = np.zeros(a.shape[:-1] + (3, 3)); k[..., 0, 1], k[..., 0, 2], k[..., 1, 0] = -v[..., 2], v[..., 1], v[..., 2]
    k[..., 1, 2], k[..., 2, 0], k[..., 2, 1] = -v[..., 0], -v[..., 1], v[..., 0]; return np.eye(3) + k + k @ k / (1 + np.maximum(c, -.999))[..., None, None]


# ------------------------------------------------------------------ one clip
class Clip:
    def __init__(self, m, name):
        self.m, self.name, self.loops = m, name, name == 'Idle'; self.n = int(round(SECONDS[name] * FPS)) + 1; self.t = np.linspace(0, 1, self.n); self.add, self.times, self.feet, self.hands, self.grips, self.box, self.win = {}, {}, {}, {}, {}, {'air': None}, (0., 1.)

    def during(self, a, b):
        """What follows is timed 0 to 1 from a to b of the clip."""
        c = Clip.__new__(Clip); c.__dict__ = dict(self.__dict__); c.win = (self.win[0] + (self.win[1] - self.win[0]) * a, self.win[0] + (self.win[1] - self.win[0]) * b); return c

    @property
    def carried(self):
        return self.box['air']

    @carried.setter
    def carried(self, v):
        self.box['air'] = v

    def _t(self):
        return np.clip((self.t - self.win[0]) / max(1e-6, self.win[1] - self.win[0]), 0, 1)

    def _put(self, joint, ch, v):
        if joint == 'Jaw' and joint not in self.m.bones:
            return                           # (it has no mouth to open)
        if joint not in self.m.bones:
            raise KeyError('%s: no joint %s (it has %s)' % (self.name, joint, ' '.join(self.m.bones)))
        ks = ('sx', 'sy', 'sz') if ch == 's' else (ch,)
        for c in ks:
            if c[0] == 's':
                self.times[joint, c] = self.times.get((joint, c), 1.0) * v
            else:
                self.add[joint, c] = self.add.get((joint, c), 0.0) + v

    def k(self, joint, **ch):
        """Keys on a joint (or several: 'WingL WingR'; a channel with a - before its name is turned round for the second of a pair)."""
        for j in joint.split():
            for c, v in ch.items():
                self._put(j, c, keys(v, self._t()))
        return self

    def both(self, joint, **ch):
        """The same on the left and the right one, as in a mirror: 'Wing' is WingL and WingR. (Given for the right.)"""
        for side, f in (('R', 1), ('L', -1)):
            for c, v in ch.items():
                g = f if c in ('ry', 'rz', 'x') else 1; self._put(joint.replace('*', side) if '*' in joint else joint + side, c, keys(v, self._t()) * g)
        return self

    def w(self, joint, env=None, **ch):
        """Waves: rx=(how far, how many times[, phase 0-1[, middle]]). env: keys that scale them."""
        t = self._t(); e = 1.0 if env is None else keys(env, t)
        inside = (self.t >= self.win[0] - 1e-9) & (self.t <= self.win[1] + 1e-9)
        for j in joint.split():
            for c, v in ch.items():
                amp, n = v[0], v[1]; ph = v[2] if len(v) > 2 else 0; mid = v[3] if len(v) > 3 else 0; q = (mid + amp * np.sin((t * n + ph) * math.tau)) * e
                if self.win != (0., 1.):
                    q = np.where(inside, q, 0 if env is not None else q)
                self._put(j, c, q if c[0] != 's' else 1 + q)
        return self

    def wboth(self, joint, env=None, odd=False, **ch):
        """Waves on the left and right one, together or (odd) by turns."""
        for side, f in (('R', 1), ('L', -1)):
            d = {}
            for c, v in ch.items():
                v = list(v) + [0] * (4 - len(v)); g = f if c in ('ry', 'rz', 'x') else 1; d[c] = (v[0] * g, v[1], v[2] + (.5 if odd and f < 0 else 0), v[3] * g)
            self.w(joint.replace('*', side) if '*' in joint else joint + side, env, **d)
        return self

    def foot(self, leg, path, pitch=None):
        """Where a foot goes from where it stands: keys (time, (x, y, z)). pitch: keys, its toes down by so many degrees."""
        t = self._t(); P = np.stack([keys([(a, p[i]) for a, p in path], t) for i in range(3)], 1); self.feet[leg] = self.feet.get(leg, 0) + P
        if pitch is not None:
            self.feet[leg, 'pitch'] = self.feet.get((leg, 'pitch'), 0) + keys(pitch, t)
        return self

    def air(self, kv):
        """1: its feet go with its body; 0: they stand where they are."""
        self.carried = keys(kv, self._t()); return self

    def hand(self, side, path, on=None, weight=None):
        """Where a hand goes (in the frame of the joint 'on', or of the ground): keys (time, (x, y, z)). weight: keys, how much of that rather than the arm's own keys."""
        t = self._t(); self.hands[side] = (np.stack([keys([(a, p[i]) for a, p in path], t) for i in range(3)], 1), on, np.ones(self.n) if weight is None else keys(weight, t)); return self

    def grip(self, side, on='Chest', **ch):
        """How what it holds points, whatever its arm is doing: turns from upright, in the frame of 'on' (None: the ground's)."""
        t = self._t(); self.grips[side] = (on, turns(*[(keys(ch[c], t) if c in ch else np.zeros(self.n)) for c in ('rx', 'ry', 'rz')])); return self

    # -------------------------------------------------------------- working it out
    def solve(self):
        m, n = self.m, self.n; P0 = m.at; local = {}; step = {}; big = {}
        ch = lambda j, c: self.add.get((j, c), 0.0) + np.zeros(n)
        for j in m.bones:
            local[j] = turns(ch(j, 'rx'), ch(j, 'ry'), ch(j, 'rz')); step[j] = np.stack([ch(j, c) for c in 'xyz'], 1); big[j] = np.stack([self.times.get((j, c), 1.0) * np.ones(n) for c in ('sx', 'sy', 'sz')], 1)
        W, O, S = {}, {}, {}

        def place(j):
            """World turn, place and size of a joint, from its parent's."""
            p = m.bones[j][0]; off = P0[j] - (P0[p] if p else 0) + step[j]
            if p:
                O[j] = O[p] + np.einsum('nij,nj->ni', W[p], off * S[p]); W[j] = W[p] @ local[j]; S[j] = S[p] * big[j]
            else:
                O[j] = off; W[j] = local[j]; S[j] = big[j]
        for j in m.order:
            place(j)

        def two(chain, target, pole=None, keep=None, mix_=None):
            """Bends a limb of two lengths so that its end is at target (n x 3)."""
            a, b, c = chain[:3]; up = m.bones[a][0]; sc = S[a].mean(1)[:, None]; u1, u2 = P0[b] - P0[a], P0[c] - P0[b]; l1, l2 = np.linalg.norm(u1), np.linalg.norm(u2); r = P0[c] - P0[a]; e0 = r / np.linalg.norm(r); p0 = u1 - e0 * (u1 @ e0)
            if np.linalg.norm(p0) < .02 * l1:
                p0 = np.array(m.pole.get(a, (0, 0, 1.0 if 'Leg' in a else -1.0))); p0 = p0 - e0 * (p0 @ e0)
            p0 = p0 / np.linalg.norm(p0); n0 = np.cross(e0, p0); A = O[a]; d = (target - A) / sc; dist = np.linalg.norm(d, axis=1); far = np.clip(dist, abs(l1 - l2) + .02 * l1, (l1 + l2) * .999); e = d / (dist[:, None] + 1e-9)
            pw = np.einsum('nij,j->ni', W[up], p0) if pole is None else pole; pw = pw - e * (pw * e).sum(1)[:, None]; pw = pw / (np.linalg.norm(pw, axis=1)[:, None] + 1e-9); nw = np.cross(e, pw); ca = np.clip((l1 ** 2 + far ** 2 - l2 ** 2) / (2 * l1 * far), -1, 1); sa = np.sqrt(1 - ca ** 2)
            v1 = e * (ca * l1)[:, None] + pw * (sa * l1)[:, None]; v2 = e * far[:, None] - v1; one = np.ones((n, 1)); R1 = frame(v1, nw) @ np.swapaxes(frame(one * u1, one * n0), 1, 2); R2 = frame(v2, nw) @ np.swapaxes(frame(one * u2, one * n0), 1, 2)
            if mix_ is not None:            # (part its own keys, part this)
                R1 = blend(W[a], R1, mix_); R2 = blend(W[b], R2, mix_)
            local[a] = np.swapaxes(W[up], 1, 2) @ R1; place(a); q = m.bones[b][0]; local[b] = np.swapaxes(W[q], 1, 2) @ R2; place(b); place(c)
            if keep is not None:
                local[c] = np.swapaxes(W[b], 1, 2) @ keep; place(c)
            for j in m.order:                # whatever hangs on them goes along
                if j not in (a, b, c) and any(x in m.above(j) for x in (a, b, c)):
                    place(j)

        body = m.root
        for leg, chain in m.legs.items():
            foot = chain[2]; stand = np.array(P0[foot]) + self.feet.get(leg, 0) * np.ones((n, 1)); w = np.zeros(n) if self.carried is None else self.carried; w = np.clip(w, 0, 1)[:, None]
            if m.flies and self.carried is None:
                continue                     # (nothing of it stands: its legs hang as they're keyed)
            hung = O[foot].copy(); target = stand * (1 - w) + (hung + self.feet.get(leg, 0) * np.ones((n, 1))) * w
            pitch = self.feet.get((leg, 'pitch'), 0.0) + np.zeros(n); flat = blend(np.tile(np.eye(3), (n, 1, 1)), W[body], w[:, 0]) @ turns(pitch, 0 * pitch, 0 * pitch); two(chain, target, keep=flat)
        for side, (path, on, w) in self.hands.items():
            chain = m.arms[side]
            if on:
                path = O[on] + np.einsum('nij,nj->ni', W[on], (path - P0[on]) * S[on]) if on != 'rest' else O[chain[2]] + path
            two(chain, path, mix_=w)
        for side, (on, R) in self.grips.items():
            h = m.arms[side][2]; f = m.bones[h][0]; local[h] = np.swapaxes(W[f], 1, 2) @ (W[on] @ R if on else R); place(h)
            for j in m.order:
                if h in m.above(j):
                    place(j)
        for chain, k in m.springs:
            self.trail(chain, k, local, W, O, S, place)
        self.local, self.step, self.big, self.W, self.O, self.S = local, step, big, W, O, S; self.done = True

    def stand(self):
        """Every joint's place in the model's own space, from its own turn, step and size."""
        m = self.m
        for j in m.order:
            p = m.bones[j][0]; off = m.at[j] - (m.at[p] if p else 0) + self.step[j]
            if p:
                self.O[j] = self.O[p] + np.einsum('nij,nj->ni', self.W[p], off * self.S[p]); self.W[j] = self.W[p] @ self.local[j]; self.S[j] = self.S[p] * self.big[j]
            else:
                self.O[j] = off; self.W[j] = self.local[j]; self.S[j] = self.big[j]

    def trail(self, chain, k, local, W, O, S, place):
        """What hangs loose: each length of it is pulled back to where it should lie and lags behind."""
        m, n = self.m, self.n; P0 = m.at; dt = 1 / FPS; stiff, drag, fall = k; sub = 4; pre = 45 if not self.loops else 3 * n; ends = [c for c in chain]; tips = []
        for i, j in enumerate(chain):
            nxt = chain[i + 1] if i + 1 < len(chain) else None; tips.append((P0[nxt] - P0[j]) if nxt else m.tips.get(j, (P0[j] - P0[m.bones[j][0]]) * .8))
        for i, j in enumerate(chain):
            p = m.bones[j][0]; off = P0[j] - P0[p] + 0.0; own = local[j].copy(); H = O[p] + np.einsum('nij,nj->ni', W[p], (off + self.stepof(j)) * S[p]); B = W[p] @ own; L = float(np.linalg.norm(tips[i])); d0 = tips[i] / max(1e-6, L); L = L * float(S[p].mean()); rest = H + np.einsum('nij,j->ni', B, d0) * L
            c = rest[0].copy(); v = np.zeros(3); out = np.zeros((n, 3)); seq = list(range(n)) if not self.loops else list(range(n - 1)) * 3 + [0]
            for q in range(pre if not self.loops else 0):
                c = c + (rest[0] - c) * .2
            last = {}
            for z, f in enumerate(seq):
                g = (f + 1) % (n - 1) if self.loops else min(f + 1, n - 1); out[f] = c
                for s in range(sub):
                    u = (s + 1) / sub; r = rest[f] * (1 - u) + rest[g] * u; h = H[f] * (1 - u) + H[g] * u; v = v * (1 - drag) + (r - c) * stiff + np.array([0, -fall, 0]); c = c + v / sub; a = c - h; c = h + a / (np.linalg.norm(a) + 1e-9) * L
            if self.loops:
                out[-1] = out[0]
            now = out - H; R = swing(np.einsum('nij,j->ni', B, d0), now) @ B; lim = math.cos(math.radians(m.most.get(j, 75))); local[j] = np.swapaxes(W[p], 1, 2) @ R; place(j)
            for q in m.order:
                if j in m.above(q):
                    place(q)

    def stepof(self, j):
        return np.stack([self.add.get((j, c), 0.0) + np.zeros(self.n) for c in 'xyz'], 1)

    def curves(self, tol=.5, near=.003):
        """What the game needs: {joint: {channel: keys}}."""
        out = {}
        for j in self.m.order:
            A = angles(self.local[j]); d = {}
            for i, c in enumerate(('rx', 'ry', 'rz')):
                if np.abs(A[:, i]).max() > .05:
                    d[c] = fit(self.t, A[:, i], tol)
            for i, c in enumerate('xyz'):
                if np.abs(self.step[j][:, i]).max() > 1e-4:
                    d[c] = fit(self.t, self.step[j][:, i], near)
            for i, c in enumerate(('sx', 'sy', 'sz')):
                if np.abs(self.big[j][:, i] - 1).max() > 1e-3:
                    d[c] = fit(self.t, self.big[j][:, i], .006)
            if d:
                out[j] = d
        return out

    def pose(self, f):
        """Every joint's (turn, place, size) in the model's own space at sample f, for a picture."""
        return {j: (self.W[j][f], self.O[j][f], self.S[j][f]) for j in self.m.order}


def blend(A, B, w):
    """Part way from turns A to turns B."""
    R = np.swapaxes(A, 1, 2) @ B; tr = np.clip((np.trace(R, axis1=1, axis2=2) - 1) / 2, -1, 1); an = np.arccos(tr); ax = np.stack([R[:, 2, 1] - R[:, 1, 2], R[:, 0, 2] - R[:, 2, 0], R[:, 1, 0] - R[:, 0, 1]], 1); ax = ax / (np.linalg.norm(ax, axis=1)[:, None] + 1e-9)
    a = an * w; K = np.zeros((len(a), 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -ax[:, 2], ax[:, 1], ax[:, 2], -ax[:, 0], -ax[:, 1], ax[:, 0]
    return A @ (np.eye(3) + np.sin(a)[:, None, None] * K + (1 - np.cos(a))[:, None, None] * K @ K)


# ------------------------------------------------------------------ all of a creature's
class Moves:
    """bones: joint -> (parent, place) in the game's own space. legs: 'FL' -> (hip, knee, foot). arms: 'L' -> (shoulder, elbow, hand). springs: [(joints, (pull, drag, weight))]."""

    def __init__(self, bones, legs=None, arms=None, springs=(), flies=False, root='Hips', tips=None):
        self.bones = {b: (p, np.array(q, float)) for b, (p, q) in bones.items()}; self.at = {b: q for b, (p, q) in self.bones.items()}; self.order = []
        while len(self.order) < len(self.bones):
            for b, (p, _) in self.bones.items():
                if b not in self.order and (p is None or p in self.order):
                    self.order.append(b)
        self.legs, self.arms, self.springs, self.flies, self.root = legs or {}, arms or {}, list(springs), flies, root; self.tips = {k: np.array(v, float) for k, v in (tips or {}).items()}; self.pole, self.most, self.cries = {}, {}, []
        self.clips = {c: Clip(self, c) for c in CLIPS}
        self.arrive, self.show, self.idle, self.attack, self.strike, self.leave = (self.clips[c] for c in CLIPS)

    def above(self, j):
        out = []; p = self.bones[j][0]
        while p:
            out.append(p); p = self.bones[p][0]
        return out

    def every(self):
        return [self.clips[c] for c in CLIPS]

    def solve(self):
        """Works every clip out, and runs each on into the next: Show ends as Idle begins, and the others begin as the one before them ends."""
        for c in self.every():
            c.solve()
        self.join(self.show, self.idle, end=True); self.join(self.attack, self.idle)
        for a, b in ((self.arrive, self.show), (self.attack, self.strike), (self.strike, self.leave)):
            self.join(b, a, last=True)
        for c in self.every():
            c.stand()

    def join(self, c, other, end=False, last=False, seconds=.24):
        """The start of a clip (or its end) taken from another's first moment (or its last)."""
        n = c.n; k = max(2, int(round(seconds * FPS))); w = np.ones(n); x = np.arange(k) / k; w[:k] = x * x * (3 - 2 * x); w = w[::-1] if end else w; f = -1 if last else 0
        for j in self.order:
            c.local[j] = blend(np.tile(other.local[j][f], (n, 1, 1)), c.local[j], w); c.step[j] = other.step[j][f] * (1 - w[:, None]) + c.step[j] * w[:, None]; c.big[j] = other.big[j][f] * (1 - w[:, None]) + c.big[j] * w[:, None]

    def path(self, j):
        return '/'.join(reversed([j] + self.above(j)))

    def lines(self):
        """For the game (Stars.txt): the joints that move, then each clip's curves."""
        cs = {c: self.clips[c].curves() for c in CLIPS}; used = [j for j in self.order if any(j in q for q in cs.values())]; out = ['j|' + '|'.join(self.path(j) for j in used)]
        rest = {ch: 1.0 if ch[0] == 's' else 0.0 for ch in CHANNELS}; every = {(j, ch) for q in cs.values() for j, d in q.items() for ch in d}; self.count = 0
        for c in CLIPS:
            out.append('c|%s|%g|%d' % (c, SECONDS[c], self.clips[c].loops))
            for j in used:
                for i, ch in enumerate(CHANNELS):
                    if (j, ch) not in every:
                        continue
                    ks = cs[c].get(j, {}).get(ch) or [(0.0, rest[ch], 0.0)]; self.count += len(ks); a = np.array(ks, np.float64); a = a.astype('<f2').tobytes(); out.append('k|%d|%d|%s' % (used.index(j), i, base64.b64encode(a).decode()))
        return out


# ------------------------------------------------------------------ whole ways of moving, for any creature jointed as spellkit.py joints them
def breathe(c, n=2, amp=1.0, chest='Chest', head='Head'):
    """Alive, standing still."""
    b = c.m.bones
    c.w('Bob' if c.m.flies else 'Hips', y=(.012 * amp, n, 0, -.012 * amp))
    if chest in b:
        c.w(chest, rx=(1.6 * amp, n, .1))
    if head in b:
        c.w(head, rx=(2.2 * amp, n, .3), ry=(5 * amp, max(1, n // 2), .1))
    return c


def flap(c, n, amp=38, mid=8, env=None, bob=.10, fold=26, wing='Wing'):
    """Beats its wings: n times, the outer part a little after the inner; its body rises on every stroke."""
    b = c.m.bones; c.wboth(wing, env, rz=(amp, n, 0, mid))
    if wing + '2R' in b or wing + '2L' in b:
        for side, f in (('R', 1), ('L', -1)):
            c.w('%s2%s' % (wing, side), env, rz=(fold * f, n, -.17, -fold * .25 * f))
            if '%s3%s' % (wing, side) in b:
                c.w('%s3%s' % (wing, side), env, rz=(fold * f, n, -.30, -fold * .2 * f))
    if bob:
        c.w('Bob', env, y=(bob, n, .45))
    return c


def gait(c, steps, stride=.5, lift=.22, kind='trot', env=None, dip=.05, sway=3.0, run=0.0):
    """On the spot (the game carries it along): n strides of its legs, four or two. env: how much of it, over the clip."""
    if env is None and c.win != (0., 1.):
        env = [(0, 0), (.1, 1), (.9, 1), (1, 0)]
    t = c._t(); e = np.ones(c.n) if env is None else keys(env, t); legs = list(c.m.legs)
    off = {'walk': dict(FL=0, BR=.25, FR=.5, BL=.75), 'trot': dict(FL=0, BR=.02, FR=.5, BL=.52), 'gallop': dict(FL=0, FR=.12, BL=.55, BR=.66), 'bound': dict(FL=0, FR=.04, BL=.5, BR=.54)}[kind]; off.update(L=0, R=.5)
    for g in legs:
        u = (t * steps + off[g]) % 1; down = .5 if kind in ('walk', 'trot') else .38; z = np.where(u < down, stride * (.5 - u / down), stride * (-.5 + (u - down) / (1 - down))); y = np.where(u < down, 0, lift * np.sin(np.clip((u - down) / (1 - down), 0, 1) * math.pi))
        P = np.stack([0 * z, y, z], 1) * e[:, None]; c.feet[g] = c.feet.get(g, 0) + P; c.feet[g, 'pitch'] = c.feet.get((g, 'pitch'), 0) + np.where(u < down, 0, 42 * np.sin(np.clip((u - down) / (1 - down), 0, 1) * math.pi)) * e
    twice = 2 if kind in ('walk', 'trot') else 1
    c.w('Bob', env, y=(dip, steps * twice, .2, 0 if twice == 2 else dip * .6))
    if kind in ('gallop', 'bound'):
        c.w('Hips', env, rx=(run or 9, steps, .08))
        if 'Chest' in c.m.bones:
            c.w('Chest', env, rx=(-(run or 9) * .8, steps, .15))
        c.w('Head', env, rx=(-(run or 9) * .5, steps, .2))
    else:
        c.w('Hips', env, rz=(sway, steps, 0), ry=(sway * .8, steps, .25))
    return c


def roar(c, at=.5, long=.3, up=26, jaw=38, shake=2.4, chest=10):
    """Head down, then flung up with its mouth wide, shuddering; and down again. at: when it's loudest; long: how long it holds."""
    if c.name == 'Show':
        c.m.cries.append(c.win[0] + (c.win[1] - c.win[0]) * at)
    a, b = at - long / 2, at + long / 2; pre, post = max(0, a - .14), min(1, b + .12); b_ = c.m.bones
    c.k('Head', rx=[(pre, 0), (max(pre + .01, a - .05), up * .55), (a + .03, -up), (b, -up * .85), (post, 0)])
    if 'Neck' in b_:
        c.k('Neck', rx=[(pre, 0), (max(pre + .01, a - .05), up * .5), (a + .02, -up * .6), (b, -up * .5), (post, 0)])
    if 'Jaw' in b_:
        c.k('Jaw', rx=[(max(pre, a - .03), 0), (a + .03, jaw), (b - .02, jaw * .9), (min(1, b + .05), 0)])
    if 'Chest' in b_:
        c.k('Chest', rx=[(pre, 0), (max(pre + .01, a - .05), chest * .7), (a + .03, -chest), (b, -chest * .7), (post, 0)])
    n = max(3, int(round(long * SECONDS[c.name] * 11))); c.during(a + .02, b).w('Head', env=[(0, 0), (.1, 1), (.8, .8), (1, 0)], rz=(shake, n), ry=(shake * .7, n * .7)); return c


def stomp(c, leg, at, high=.45, out=(0, 0, .12)):
    """Lifts a foot and drives it down at this moment."""
    c.foot(leg, [(at - .13, (0, 0, 0)), (at - .05, (out[0], high, out[2] * 1.4)), (at - .03, (out[0], high, out[2] * 1.4)), (at, out), (min(1, at + .16), out), (min(1, at + .24), (0, 0, 0))], [(at - .13, 0), (at - .06, 25), (at, 0)])
    c.k('Bob', y=[(at - .05, 0), (at - .02, .04), (at + .015, -.07), (min(1, at + .12), 0)]); return c


def hop(c, a, b, high=.6, squash=.14, ahead=0.0, turn=0.0):
    """Crouches, springs at a, lands at b."""
    d = b - a; pre = max(0, a - d * .35); post = min(1, b + d * .4)
    c.k('Bob', y=[(pre, 0), (a, -.10 * high ** .5), (a + d * .5, high), (b, 0), (b + d * .12, -.13 * high ** .5), (post, 0)], z=[(a, 0), (b, ahead)], ry=[(a, 0), (b, turn)])
    c.k('Hips', sy=[(pre, 1), (a, 1 - squash), (a + d * .25, 1 + squash * .8), (b, 1 + squash * .3), (b + d * .12, 1 - squash * 1.1), (post, 1)], sx=[(pre, 1), (a, 1 + squash * .5), (a + d * .25, 1 - squash * .35), (b + d * .12, 1 + squash * .55), (post, 1)])
    w = keys([(a, 0), (a + d * .12, 1), (b - d * .10, 1), (b, 0)], c._t()); c.carried = w if c.carried is None else np.maximum(c.carried, w); return c


def rear(c, a, b, deg=38, back=-.12):
    """Up on its hind legs from a to b, front feet pawing."""
    d = min(.16, (b - a) * .3)
    c.k('Hips', rx=[(a, 0), (a + d * .4, deg * .12), (a + d, -deg), (b - d, -deg * .92), (b - d * .15, deg * .10), (min(1, b + d * .4), 0)], z=[(a, 0), (a + d, back), (b - d, back), (b, 0)])
    for g, ph in (('FL', 0), ('FR', .5)):
        t = c._t(); on = keys([(a + d * .3, 0), (a + d * .8, 1), (b - d * .8, 1), (b - d * .05, 0)], t); n = max(1.0, (b - a) * SECONDS[c.name] * 1.5); q = np.stack([0 * t, .72 * np.sin(math.radians(deg)) + .16 * np.sin((t * n + ph) * math.tau), .06 + .16 * np.cos((t * n + ph) * math.tau)], 1) * on[:, None]
        c.feet[g] = c.feet.get(g, 0) + q; c.feet[g, 'pitch'] = c.feet.get((g, 'pitch'), 0) + 55 * on
    return c


def sink(c, a, b, depth):
    """Down through the floor (or, back to front, up out of it)."""
    c.k('Bob', y=[(a, 0), (a + (b - a) * .25, depth * .02), (b, -depth)]); w = keys([(a, 0), (a + .02, 1), (1, 1)], c._t()); c.carried = w if c.carried is None else np.maximum(c.carried, w); return c


def rise(c, a, b, depth, over=.06):
    """Up out of the floor, a little too far, and down on its feet."""
    c.k('Bob', y=[(0, -depth), (a, -depth), (a + (b - a) * .78, over * depth), (b, 0)]); w = keys([(0, 1), (a + (b - a) * .80, 1), (b, 0)], c._t()); c.carried = w if c.carried is None else np.maximum(c.carried, w); return c


def drop(c, a, b, high, squash=.2):
    """Falls out of the sky and lands at b."""
    e = min(1, b + .22); c.k('Bob', y=[(0, high), (a, high), (a + (b - a) * .55, high * .42), (b, 0), (b + .05, -.10), (e, 0)]); c.k('Hips', sy=[(a, 1 + squash * .5), (b - .01, 1 + squash * .6), (b + .05, 1 - squash), ((b + e) / 2 + .02, 1 + squash * .25), (e, 1)], sx=[(a, 1 - squash * .2), (b, 1 - squash * .2), (b + .05, 1 + squash * .5), (e, 1)])
    w = keys([(0, 1), (b - .03, 1), (b, 0)], c._t()); c.carried = w if c.carried is None else np.maximum(c.carried, w); return c


def grow(c, a, b, joint='Bob', small=.03):
    """From nothing to its full size, with a bounce."""
    c.k(joint, s=[(0, small), (a, small), (a + (b - a) * .7, 1.12), (a + (b - a) * .86, .96), (b, 1)]); return c


def shrink(c, a, b, joint='Bob', small=.02):
    c.k(joint, s=[(a, 1), (a + (b - a) * .25, 1.07), (b, small)]); return c


# ------------------------------------------------------------------ coming, going, and letting fly
def enter(m, how, to=1.0, high=None, spin=360):
    """A way to arrive, done by 'to' of the clip: rise (up out of the floor), drop (out of the sky), leap (in from behind, over), gallop (runs in), whirl (spins up out of nothing), unfold (from a ball of itself)."""
    a = m.arrive if to >= .999 else m.arrive.during(0, to); H = high or m.high; up = [(0, 1), (.62, 1), (.72, 0)]
    if how == 'rise':
        rise(a, .02, .72, H * 1.15); a.w('Bob', env=[(0, 1), (.6, .7), (.74, 0)], x=(.03, 13), rz=(1.4, 9))
    elif how == 'drop':
        drop(a, .12, .56, 6.5)
    elif how == 'leap':
        a.k('Bob', z=[(0, -5.6), (.16, -5.2), (.62, 0)], y=[(0, 0), (.16, .1), (.40, 2.6), (.62, 0), (.68, -.10), (.82, 0)], rx=[(.12, 0), (.24, -24), (.44, 0), (.58, 18), (.72, 0)]); a.k('Hips', sy=[(.55, 1.06), (.64, 1.04), (.69, .84), (.80, 1.05), (.90, 1)]); a.air([(0, 0), (.16, 0), (.22, 1), (.56, 1), (.63, 0)])
    elif how == 'gallop':
        gait(a.during(0, .62), 4, .9, .34, 'gallop', env=[(0, 1), (.8, 1), (1, 0)], dip=.10, run=11); a.k('Bob', z=[(0, -7.5), (.55, -.35), (.68, .10), (.80, 0)], rx=[(.50, 0), (.60, -9), (.72, 3), (.82, 0)])
    elif how == 'whirl':
        grow(a, .04, .74); a.k('Bob', ry=[(0, -spin * 3), (.70, 0), (1, 0)], y=[(0, .1), (.40, .75), (.68, 0), (1, 0)]); a.air([(0, 1), (.60, 1), (.70, 0)])
    elif how == 'unfold':
        grow(a, .0, .50); a.k('Hips', sy=[(0, .5), (.42, .55), (.66, 1.12), (.78, .96), (.88, 1)], sx=[(0, 1.3), (.42, 1.25), (.66, .93), (.80, 1)]); a.k('Head', rx=[(0, 60), (.42, 56), (.64, -18), (.80, 0)])
    return a


def away(m, how, frm=.5, high=None, spin=720):
    """A way to go, from 'frm' of the clip on: sink, leap (off over whoever's watching), gallop (turns and runs), whirl (spins into nothing), melt (into a puddle), fly (up and off)."""
    l = m.leave.during(frm, 1); H = high or m.high
    if how == 'sink':
        sink(l, .05, 1, H * 1.15); l.w('Bob', env=[(0, 0), (.1, 1), (1, 1)], x=(.03, 9))
    elif how == 'leap':
        l.k('Bob', z=[(.12, 0), (1, 6.5)], y=[(0, 0), (.12, -.12), (.62, 3.0), (1, 5.0)], rx=[(0, 0), (.20, -26), (.7, -6)], s=[(.7, 1), (1, .05)]); l.air([(.1, 0), (.2, 1)]); l.k('Hips', sy=[(0, 1), (.10, .84), (.24, 1.12), (.5, 1)])
    elif how == 'gallop':
        gait(l.during(.1, 1), 4, .9, .34, 'gallop', env=[(0, 0), (.2, 1), (1, 1)], dip=.10, run=11); l.k('Bob', ry=[(0, 0), (.36, 180)], z=[(.14, 0), (1, -8)], s=[(.8, 1), (1, .05)])
    elif how == 'whirl':
        l.k('Bob', ry=[(0, 0), (1, spin)], y=[(0, 0), (.3, .10), (1, 1.1)]); shrink(l, .15, 1); l.air([(0, 0), (.2, 1)])
    elif how == 'melt':
        l.k('Hips', sy=[(0, 1), (.2, 1.08), (.85, .06), (1, .02)], sx=[(0, 1), (.85, 1.6), (1, .05)], sz=[(0, 1), (.85, 1.6), (1, .05)], y=[(.1, 0), (.85, -m.at[m.root][1] * .92)]); l.air([(0, 0), (.3, 1)])
    elif how == 'fly':
        l.k('Bob', y=[(0, 0), (.12, -.15), (1, 7.5)], z=[(.1, 0), (1, 6)], rx=[(0, 0), (.2, -26), (1, -46)]); l.air([(0, 0), (.15, 1)])
    return l


def hurl(c, side='R', at=.5, wind=.30, twist=30):
    """Winds up and throws overarm: it's let go at this moment."""
    a, f = max(0, at - wind), 1 if side == 'R' else -1; o = 'L' if side == 'R' else 'R'
    c.k('Arm' + side, rx=[(a, 0), (at - .14, -196), (at - .07, -200), (at, -84), (at + .09, -14), (min(1, at + .34), 0)], rz=[(a, 0), (at - .12, 24 * f), (at + .05, 0)]); c.k('Fore' + side, rx=[(a, 0), (at - .10, -86), (at, -10), (at + .2, 0)])
    c.k('Chest', ry=[(a, 0), (at - .09, 26 * f * twist / 30), (at + .06, -30 * f * twist / 30), (min(1, at + .36), 0)], rx=[(a, 0), (at - .09, -14), (at + .05, 20), (min(1, at + .36), 0)]); c.k('Arm' + o, rx=[(a, 0), (at - .09, -76), (at + .06, 20), (min(1, at + .3), 0)]); return c


def cast(c, at=.5, wind=.34, up=-168, out=-88):
    """Both arms up, gathering it, and thrown out before it."""
    a = max(0, at - wind); e = min(1, at + .40)
    c.both('Arm*', rx=[(a, 0), (at - .10, up), (at - .05, up - 6), (at + .03, out), (at + .22, out), (e, 0)], rz=[(a, 0), (at - .1, 16), (at + .03, 4), (e, 0)]); c.both('Fore*', rx=[(a, 0), (at - .1, -26), (at + .03, 0), (e, 0)])
    c.k('Chest', rx=[(a, 0), (at - .07, -15), (at + .04, 18), (at + .22, 12), (e, 0)]); c.k('Head', rx=[(a, 0), (at - .07, -12), (at + .05, -8), (e, 0)]); return c


def spit(c, at=.5, wind=.30, hold=.26, jaw=36, back=16, neck='Neck'):
    """Draws its head back and lets go with its mouth wide: a breath, a beam, a roar with something in it."""
    a, e = max(0, at - wind), min(1, at + hold); z = min(1, e + .16); n = neck in c.m.bones
    if n:
        c.k(neck, rx=[(a, 0), (at - .06, -back), (at + .03, back * 1.1), (e, back), (z, 0)])
    c.k('Head', rx=[(a, 0), (at - .06, back * .6), (at + .03, -back * (.7 if n else 0)), (e, -back * (.6 if n else 0)), (z, 0)]); c.k('Chest', rx=[(a, 0), (at - .06, -8), (at + .03, 9), (e, 7), (z, 0)])
    if 'Jaw' in c.m.bones:
        c.k('Jaw', rx=[(a, 0), (at - .05, jaw * .15), (at + .02, jaw), (e, jaw), (z, 0)])
    c.during(at, e).w('Head', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], rz=(1.5, 5), ry=(1.2, 4)); return c


def slam(c, at=.5, wind=.34, deep=.16):
    """Both fists (or what they hold) up over its head and down on the ground."""
    a, e = max(0, at - wind), min(1, at + .36)
    c.both('Arm*', rx=[(a, 0), (at - .12, -184), (at - .06, -190), (at, -44), (at + .16, -40), (e, 0)], rz=[(a, 0), (at - .1, 10), (at, -8), (e, 0)]); c.k('Chest', rx=[(a, 0), (at - .08, -20), (at, 46), (at + .16, 42), (e, 0)]); c.k('Head', rx=[(a, 0), (at - .08, -14), (at, -28), (at + .16, -26), (e, 0)])
    c.k('Hips', y=[(a, 0), (at - .08, .04), (at, -deep), (at + .16, -deep * .9), (e, 0)]); return c


def twirl(c, a, b, turns=1, high=0.0):
    """Spins on the spot."""
    c.k('Bob', ry=[(a, 0), (b, 360 * turns)], **({'y': [(a, 0), ((a + b) / 2, high), (b, 0)]} if high else {})); return c


def shakeoff(c, a, b, deg=14, n=4):
    """Shakes itself out, from its head to its tail."""
    c.during(a, b).w('Head', env=[(0, 0), (.2, 1), (.7, 1), (1, 0)], rz=(deg, n)); c.during(a, b).w('Chest', env=[(0, 0), (.3, 1), (.8, 1), (1, 0)], rz=(deg * .4, n, .8)); return c
