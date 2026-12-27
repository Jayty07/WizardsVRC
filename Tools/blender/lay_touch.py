"""Nothing that's laid out hangs in the air. A script puts a barrel 'at the floor', and the floor turns out to be three centimetres lower; a picture 'on
the wall', and the wall's a hand further back. touch(L) goes over any layout (a hub's or a street's) when it's done: what stands on its own feet is let
down onto what's really under it, and whatever still touches nothing that's joined to the ground is moved, the shortest way, up to what's nearest.
What's too far off for that is left, and named.

    python3 lay_touch.py Archrock          what would move, and what still hangs after"""
import collections
import ctypes
import hashlib
import os
import subprocess
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); _lib = None; NEAR = .004


def lib():
    global _lib
    if _lib is None:
        src = os.path.join(HERE, 'lay_touch.c'); out = os.path.join(tempfile.gettempdir(), 'wizardsvrc_touch_%s.so' % hashlib.md5(open(src, 'rb').read()).hexdigest()[:10])
        if not os.path.exists(out):
            subprocess.check_call(['cc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', '-w', src, '-o', out + '.%d' % os.getpid(), '-lm']); os.replace(out + '.%d' % os.getpid(), out)
        _lib = ctypes.CDLL(out)
    return _lib


def _p(a, t):
    a = np.ascontiguousarray(a, t); return a, a.ctypes.data_as(ctypes.c_void_p)


def stands(model, known={}):
    """Whether a model stands on its own feet (or hangs on something, or lies where it's put)."""
    if not known:
        import props
        for f, l in props.load().items():
            for e in l:
                known[f + '/' + e[0]] = e[3].get('ground', 'foot') == 'foot'
    return known.get(model, False)


def touch(L, still=(), rounds=7, reach=.45, say=True):
    """still: groups that stay where they are (the ground, whatever's built on it by the metre)."""
    import apart
    which = apart.drawn(L); I = [L.items[i] for i in which]; n = len(I); P = [apart.placed(q).astype(np.float32) for q in I]; first = np.concatenate([[0], np.cumsum([len(p) for p in P])]).astype(np.int32); own = np.repeat(np.arange(n), [len(p) for p in P])
    size = np.array([np.ptp(p.reshape(-1, 3), axis=0) if len(p) else np.zeros(3) for p in P]); fixed = np.array([q['group'] in still or 'v' in q['flags'] for q in I]) | (size.max(1) > 14); foot = np.array([stands(q['model']) for q in I]) & ~fixed & (size.min(1) > 0); start = [np.array(q['pos'], float) for q in I]; T = np.concatenate(P); left = []
    for turn in range(rounds):
        t, tp = _p(T, np.float32); o, op = _p(own, np.int32); lib().plant(tp, op, len(own)); go = np.zeros((n, 3))
        # what stands: how far down is what's under its feet
        pts, who = [], []
        for i in np.nonzero(foot)[0]:
            v = P[i].reshape(-1, 3); low = np.unique(np.round(v[v[:, 1] < v[:, 1].min() + .015], 2), axis=0); low[:, 1] = v[:, 1].min()
            if len(low) > 20:
                low = low[np.linspace(0, len(low) - 1, 20).astype(int)]
            m = low.mean(0); low = m + (low - m) * .96; pts.append(low); who += [i] * len(low)
        if pts:
            pts = np.concatenate(pts); a, ap = _p(pts + [0, .10, 0], np.float32); d, dp = _p(np.tile([0, -1, 0], (len(pts), 1)), np.float32); w, wp = _p(who, np.int32); far = np.zeros(len(pts), np.float32); hit = np.zeros(len(pts), np.int32)
            lib().look(ap, dp, wp, len(pts), ctypes.c_float(.70), far.ctypes.data_as(ctypes.c_void_p), hit.ctypes.data_as(ctypes.c_void_p)); drop = np.full(n, 9.0); np.minimum.at(drop, w, far - .10)
            for i in np.nonzero(foot)[0]:
                if NEAR < drop[i] < .59:
                    go[i, 1] = -drop[i] - .001
        # what's joined to the ground, and what isn't
        f, fp = _p(first, np.int32); lot = np.zeros(n, np.int32); lib().clumps(fp, n, ctypes.c_float(NEAR), lot.ctypes.data_as(ctypes.c_void_p)); tris = np.bincount(lot, np.diff(first), n); wide = np.zeros(n); np.maximum.at(wide, lot, size.max(1)); held = {int(k) for k in np.nonzero((wide > 25) | (tris == tris.max()))[0]} | {int(lot[i]) for i in np.nonzero([q['group'] in still for q in I])[0]}
        off = np.array([int(k) not in held for k in lot]); s, sp = _p(~off, np.int32); c, cp = _p(lot, np.int32); gap = np.zeros(n, np.float32); way = np.zeros((n, 3), np.float32); near = np.zeros(n, np.int32)
        lib().ways(fp, n, cp, sp, ctypes.c_float(1.5), gap.ctypes.data_as(ctypes.c_void_p), way.ctypes.data_as(ctypes.c_void_p), near.ctypes.data_as(ctypes.c_void_p)); left = []; lots = collections.defaultdict(list)
        for i in np.nonzero(off)[0]:
            lots[int(lot[i])].append(i)
        for k, L_ in lots.items():
            if np.abs(go[L_]).max() > 0:                # (some of it's on its way down already)
                continue
            i = min(L_, key=lambda j: gap[j]); g = float(gap[i])
            if g > 9:
                left.append((99.0, i, None)); continue
            u = way[i] / max(g, 1e-9); v = np.concatenate([P[j].reshape(-1, 3) for j in L_]); thick = float(np.ptp(v @ u))
            if thick < .035 and g < .022:               # (a sheet, lying on it as near as makes no difference)
                continue
            if g > reach or fixed[L_].any():
                left.append((g, i, int(near[i]))); continue
            go[L_] = u * (g - .010 if thick < .035 else g + .0015)
        if not np.abs(go).max():
            break
        for i in np.nonzero(np.abs(go).max(1) > 0)[0]:
            P[i] = P[i] + go[i].astype(np.float32); T[first[i]:first[i + 1]] = P[i]; I[i]['pos'] = np.array(I[i]['pos'], float) + go[i]
    far = np.array([np.linalg.norm(np.array(q['pos'], float) - s) for q, s in zip(I, start)])
    if say:
        print('  %d pieces let down or pushed up to what holds them (%d of them more than 10 cm); %d still hang by themselves' % ((far > .0005).sum(), (far > .10).sum(), len(left)), flush=True)
        by = collections.defaultdict(list); [by[I[i]['model']].append((g, I[i])) for g, i, _ in left]
        for m, l in sorted(by.items(), key=lambda e: -len(e[1])):
            print('     %s: %d, %s m off, e.g. in %s at %s' % (m, len(l), ' '.join('%.2f' % g for g, _ in sorted(l, key=lambda x: x[0])[:4]), l[0][1]['group'], ' '.join('%.1f' % x for x in l[0][1]['pos'])), flush=True)
    return [(g, I[i], I[j] if j is not None else None) for g, i, j in left]


def leave_out(L, left, small=('Street/', 'Green/', 'Land/', 'Room/', 'Town/', 'Archrock/', 'Bigdig/', 'Keep/Deadwood', 'Sight/')):
    """What still hangs after touch(), if it's only something that was strewn about: the place does without it."""
    out = {id(q) for _, q, _ in left if q['model'].startswith(small)}; n = len(L.items); L.items[:] = [q for q in L.items if id(q) not in out]
    if n > len(L.items):
        print('  %d of those left out: %s' % (n - len(L.items), ' '.join(sorted(q['model'] for _, q, _ in left if id(q) in out))), flush=True)


if __name__ == '__main__':
    import importlib
    sys.path.insert(0, HERE)
    import apart
    import clear
    n = sys.argv[1]; L = importlib.import_module('lay_' + n.lower()).layout(); clear.tidy_town(L); apart.apart(L); clear.rings(L); touch(L); print(len(apart.pairs(L, apart.drawn(L))), 'places share a plane after')
