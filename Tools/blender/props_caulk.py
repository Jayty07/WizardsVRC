"""Where two big pieces of a hub or a street don't quite meet there's a crack, and you see the sky through the floor. These are pieces cut to fit such holes
(family Caulk, a model for each part of each place), from caulk.json: found by looking round from everywhere you can walk, and each cut to the shape of its hole as it's
seen from where it shows most. put(L) lays them in."""
import json
import os

import numpy as np

import props

HERE = os.path.dirname(os.path.abspath(__file__)); PATH = os.path.join(HERE, 'caulk.json'); ALL = json.load(open(PATH)) if os.path.exists(PATH) else {}


def _middle(l):
    v = np.concatenate([np.array(q['v'], float) for q in l]); return np.round((v.min(0) + v.max(0)) / 2, 1)


def _tiles(l):
    return sorted({q['w'] for q in l})


def _model(l):
    def make(s):
        c = _middle(l); T = _tiles(l)
        for i, t in enumerate(T):
            s.paint('p%d' % i, 'tile', (1.0, 1.0, 1.0), slot='@P%d' % i)
        for q in l:
            v = np.array(q['v'], float) - c; f = [tuple(t) for t in q['f']]; m = 'p%d' % T.index(q['w']); n = np.zeros((len(v), 3))
            for a, b, d in f:
                n[[a, b, d]] += np.cross(v[b] - v[a], v[d] - v[a])
            n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; s.mesh(v, f, m, orient=False); s.mesh(v - n * .0016, [t[::-1] for t in f], m, orient=False)          # (seen from both sides)
    return make


for _place, _groups in ALL.items():
    for _k, (_g, _l) in enumerate(sorted(_groups.items())):
        props.REGISTRY.setdefault('Caulk', []).append(('%s%d' % (_place, _k), _model(_l), 16, dict(ground=None)))


def put(L):
    """The patches of the place L is a layout of."""
    n = 0
    for k, (g, l) in enumerate(sorted(ALL.get(L.name, {}).items())):
        L.items.append(dict(k='m', model='Caulk/%s%d' % (L.name, k), pos=_middle(l), turn=np.zeros(3), scale=np.ones(3), flags='', name='', slots={'P%d' % i: t for i, t in enumerate(_tiles(l))}, group=g)); n += len(l)
    if n:
        print('  %d holes filled' % n, flush=True)
