"""Where two big pieces of a hub or a street don't quite meet there's a crack, and you see the sky through the floor. These are pieces cut to fit such holes
(family Caulk, a model for each part of each place), from caulk.json: found by looking round from everywhere you can walk, and each cut to the shape of its hole as it's
seen from where it shows most. Under a street there's a sheet of earth as well, a hand and a half below its ground (the part called Under), so that any gap too
small to have been noticed shows that. put(L) lays them all in."""
import json
import os

import numpy as np

import props

HERE = os.path.dirname(os.path.abspath(__file__)); PATH = os.path.join(HERE, 'caulk.json'); ALL = json.load(open(PATH)) if os.path.exists(PATH) else {}


# Where the gap is wide enough to walk up to: (which part of the hub, what it wears, its corners in order).
_R = lambda x, z0, z1, y0, y1, y2: [(x, y0, z0), (x, y0, z1), (x * 1.004, y1, z1), (x * 1.004, y2, z0)]
HAND = {
    'Archrock': [
        ('Canyon', 'Rock2', [(-35.35, 4.4, 68.40), (-33.95, 4.4, 67.42), (-33.95, 12.8, 67.42), (-35.35, 12.8, 68.40)]),         # behind the falls' two ends, where their rock stops short of the canyon's
        ('Canyon', 'Rock2', [(35.35, 4.4, 68.60), (34.05, 4.4, 67.55), (34.05, 12.8, 67.55), (35.35, 12.8, 68.60)]),
        ('Canyon', 'Rock2', [(-28.30, 4.4, -67.20), (-27.02, 4.4, -63.35), (-27.02, 15.2, -63.35), (-28.30, 15.2, -67.20)]),      # by the barber's buttress
        ('Canyon', 'Rock2', _R(-46.4, 15.9, 20.3, 18.0, 31.4, 32.8)), ('Canyon', 'Rock2', _R(46.4, 15.9, 20.3, 18.0, 31.8, 32.5)),            # beside the feet of the great arch, up on the roofs
        ('Canyon', 'Rock2', _R(-46.4, -9.0, -3.7, 18.0, 32.6, 31.3)), ('Canyon', 'Rock2', _R(46.4, -9.0, -3.7, 18.0, 32.2, 31.6)),
        *[('Town', 'Pave', [(q * 38.35, 19.985, 43.46), (q * 46.15, 19.985, 43.46), (q * 46.15, 19.985, 44.22), (q * 38.35, 19.985, 44.22)]) for q in (-1, 1)],            # between the roofs' two far stairwells and the terrace beyond
    ],
}
for _h, _l in HAND.items():
    for _g, _w, _v in _l:
        ALL.setdefault(_h, {}).setdefault(_g, []).append(dict(w=_w, v=[list(p) for p in _v], f=[[0, k, k + 1] for k in range(1, len(_v) - 1)]))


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
            n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; s.mesh(v, f, m, orient=False); q.get('one') or s.mesh(v - n * .0016, [t[::-1] for t in f], m, orient=False)          # (seen from both sides, but for the earth under a street)
    return make


for _place, _groups in ALL.items():
    for _k, (_g, _l) in enumerate(sorted(_groups.items())):
        props.REGISTRY.setdefault('Caulk', []).append(('%s%d' % (_place, _k), _model(_l), 16, dict(ground=None)))


def put(L):
    """The patches of the place L is a layout of."""
    n = 0; wears = lambda t: t if t in L.tiles else L.look.get('@' + t, t)          # (some go by what the place calls it: its Rock, whichever rock that is)
    for k, (g, l) in enumerate(sorted(ALL.get(L.name, {}).items())):
        L.items.append(dict(k='m', model='Caulk/%s%d' % (L.name, k), pos=_middle(l), turn=np.zeros(3), scale=np.ones(3), flags='', name='', slots={'P%d' % i: wears(t) for i, t in enumerate(_tiles(l))}, group=g)); n += len(l)
    if n:
        print('  %d holes filled' % n, flush=True)
