"""Two pieces of a layout with a face in the same plane, one over the other, flicker through each other when they're drawn. apart(L) finds them, in any
layout (a hub's or a street's), and moves the smaller one a few millimetres: out of the other if it's in front, further in if it's behind. (Within one
piece that's seen to when it's finished: psxkit/finish.py, part_flats.)

    python3 Tools/blender/apart.py street LanternRow        what would move, and what still flickers after"""
import ctypes
import hashlib
import inspect
import os
import re
import sys
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LIFT, GAP = .009, .006
_shape, _reg, _hash = {}, None, {}


def _key(path):
    if path not in _hash:
        _hash[path] = hashlib.md5(open(path, 'rb').read()).hexdigest()
    return _hash[path]


def shape(model, fresh=False):
    """A model's triangles as the game gets them, (n, 3, 3), in its own metres. Kept from one time to the next beside the system's other temporary files."""
    global _reg
    if model in _shape and not fresh:
        return _shape[model]
    import build
    import props
    from psxkit import finish
    from psxkit.sculpt import Sculpt
    if _reg is None:
        _reg = props.load()
    fam, name = model.split('/'); _, make, _tx, o = next((e for e in _reg.get(fam, ()) if e[0] == name), (None,) * 4)
    if make is None:
        raise KeyError('no model ' + model)
    own = os.path.exists(os.path.join(HERE, 'way_%s.py' % fam.lower())); f = make
    while getattr(f, '__closure__', None) and any(callable(c.cell_contents) and getattr(c.cell_contents, '__module__', '').startswith('props') for c in f.__closure__):
        f = next(c.cell_contents for c in f.__closure__ if callable(c.cell_contents) and getattr(c.cell_contents, '__module__', '').startswith('props'))
    src = inspect.getsourcefile(f); kit = [os.path.join(HERE, 'psxkit', q) for q in ('sculpt.py', 'finish.py', 'native.c')]; out = os.path.join(tempfile.gettempdir(), 'wizardsvrc_shapes'); os.makedirs(out, exist_ok=True)
    path = os.path.join(out, '%s_%s_%s.npy' % (fam, name, hashlib.md5(''.join(_key(q) for q in [src] + kit).encode()).hexdigest()[:12]))
    if not own and os.path.exists(path):
        T = np.load(path)
    else:
        s = Sculpt(name); s.hewn = .026; s.thrift = 1.0 if own or fam in build.LEAN else 0.0; make(s); s.bones = {}
        if any(s.floose) and fam in ('Town', 'Arch', 'Land', 'Far', 'Castle', 'Fx', 'Room', 'Sight', 'Works', 'Crag') and name != 'Card':
            finish.face_out(s, o.get('behind') or build.shut(fam, name), fam == 'Town')
        if not own and fam in build.LEAN:
            finish.drop_hidden(s, o.get('ground', 'foot'))
        finish.part_flats(s); v, polys, _st, _src = finish._polys(s); T = np.array([v[[q[0], q[k], q[k + 1]]] for q in polys for k in range(1, len(q) - 1)], np.float32).reshape(-1, 3, 3)
        if not own:
            for q in os.listdir(out):
                if q.startswith('%s_%s_' % (fam, name)) and len(q) == len(os.path.basename(path)):
                    os.remove(os.path.join(out, q))
            np.save(path, T)
    _shape[model] = T
    return T


def placed(q):
    """The triangles of one thing of a layout, where it stands."""
    from hublay import rot
    T = shape(q['model']).astype(float) * np.array(q['scale'], float); T = T @ rot(q['turn']).T + q['pos']; return T[:, ::-1] if np.prod(np.sign(q['scale'])) < 0 else T


def drawn(L):
    """What stands still and is seen."""
    return [i for i, q in enumerate(L.items) if q['k'] == 'm' and 'x' not in q['flags'] and 'l' not in q['flags']]


def pairs(L, which, gap=GAP):
    """[(one, the other, how much is covered, how far the other is in front, the way they face, where)] of things (by their number in L.items) with a face in one plane."""
    from psxkit import native
    P = [placed(L.items[i]) for i in which]; own = np.repeat(which, [len(p) for p in P]); T = np.concatenate(P); mid = T.reshape(-1, 3).mean(0); T = T - mid; pair, got = native.flats(T, gap, least=3e-4, most=3000000)
    a, b = own[pair[:, 0]], own[pair[:, 1]]; k = a != b; pair, got, a, b = pair[k], got[k], a[k], b[k]; t = T[pair[:, 0]]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-15; out = {}
    for i in range(len(a)):
        s = 1 if a[i] < b[i] else -1; key = (min(a[i], b[i]), max(a[i], b[i]), *np.round(n[i] * 4).astype(int)); e = out.setdefault(key, [0.0, 0.0, np.zeros(3), None]); e[0] += got[i, 0]; e[1] += got[i, 0] * got[i, 1] * s; e[2] = e[2] + n[i] * got[i, 0]
        if e[3] is None or got[i, 0] > e[3][0]:
            e[3] = (got[i, 0], got[i, 2:5] + mid)
    return [(k[0], k[1], e[0], e[1] / e[0], e[2] / (np.linalg.norm(e[2]) + 1e-15), e[3][1]) for k, e in out.items()]


def apart(L, still=(), rounds=4, say=True, least=.002):
    """Moves things a few millimetres until none has a face in another's. still: groups that stay where they are (the ground, whatever's built on it by the metre)."""
    which = drawn(L); big = {}; first, moved = None, {}
    for i in which:
        T = shape(L.items[i]['model']); big[i] = float(np.prod(np.ptp(T.reshape(-1, 3), axis=0) * np.abs(L.items[i]['scale']) + .05)) if len(T) else 0.0
    todo = which
    for _ in range(rounds):
        hit = [h for h in pairs(L, todo) if h[2] > least]
        if first is None:
            first = hit
        if not hit:
            break
        # (who's in front stays in front, or the smaller is put there; then everyone gives way until all of it holds at once)
        off, rule = {}, []
        for a, b, area, d, n, c in sorted(hit, key=lambda h: -h[2]):
            fa, fb = L.items[a]['group'] in still, L.items[b]['group'] in still
            if fa and fb:
                continue
            m = b if fa or not fb and (big[b], -b) < (big[a], -a) else a; front = (b if d > 0 else a) if abs(d) > 4e-4 else m; back = a if front == b else b; rule.append((front, back, abs(d) if abs(d) > 4e-4 else (d if front == b else -d), n, m))
        for _i in range(40):
            calm = True
            for f, b, d, n, m in rule:
                need = LIFT - d - float((off.get(f, 0) - off.get(b, 0)) @ n) if f in off or b in off else LIFT - d
                if need > 2e-4:
                    calm = False; off[m] = off.get(m, np.zeros(3)) + n * (need if m == f else -need); l = np.linalg.norm(off[m]); off[m] *= min(1.0, .06 / l)
            if calm:
                break
        if not off:
            break
        for i, v in off.items():
            l = np.linalg.norm(v); L.items[i]['pos'] = np.array(L.items[i]['pos'], float) + v; moved[i] = moved.get(i, 0) + l
        # (only what moved, and what's near it, needs looking at again)
        near = np.array([L.items[i]['pos'] for i in off]); size = {i: float(np.linalg.norm(np.ptp(shape(L.items[i]['model']).reshape(-1, 3), axis=0) * np.abs(L.items[i]['scale']))) if len(shape(L.items[i]['model'])) else 0 for i in which}; r = max(size[i] for i in off)
        todo = [i for i in which if i in off or np.linalg.norm(near - L.items[i]['pos'], axis=1).min() < size[i] + r]
    left = [h for h in pairs(L, which) if h[2] > least]
    if say:
        print('  %d places where two pieces shared a plane (%.0f m2): %d pieces moved a little, %d places left (%.1f m2)' % (len(first or []), sum(h[2] for h in first or []), len(moved), len(left), sum(h[2] for h in left)), flush=True)
    return left


if __name__ == '__main__':
    import collections
    import importlib
    import time
    kind, names = sys.argv[1], sys.argv[2:]
    for name in names:
        m = importlib.import_module(('way_' if kind == 'street' else 'lay_') + name.lower()).layout(); L = m.L if kind == 'street' else m; t = time.time(); print(name); left = apart(L, ('Ground', 'Roof', 'Water') if kind == 'street' else ()); by = collections.Counter(); eg = {}
        for a, b, area, d, n, c in left:
            k = tuple(sorted(re.sub(r'(/[A-Z])\d+$', r'\1*', L.items[i]['group'] + ':' + L.items[i]['model']) for i in (a, b))); by[k] += area; eg.setdefault(k, (np.round(c, 2).tolist(), np.round(n, 2).tolist(), round(d * 1000, 1)))
        for k, v in by.most_common(14):
            print('    %.2f m2  %s & %s  at %s facing %s, %.1f mm' % (v, *k, *eg[k]))
        print('  %.0fs' % (time.time() - t), flush=True)
