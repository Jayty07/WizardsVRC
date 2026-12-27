"""Whoever casts a spell of machines does the whole of it themselves: goes to the middle of the ring, pulls the thing out and uses it. What they do is worked out on a double: a
body that's nobody's, with a person's joints and measures (1.65 m, its arms straight out, as the game asks of anybody it's to copy). It's never seen. The game puts its moves
on whoever is casting: a wizard's own avatar, or a monster's arms.

A tool, like the keys on joints: there isn't a move in here. Each spell makes a double for itself and does its own thing with it."""
import math

import numpy as np

from psxkit.keys import Reel, blend, keys, turns
from psxkit.paint import C
from psxkit.sculpt import Sculpt, vec

JOINTS = {'Hips': (None, (0, .92, 0)), 'Spine': ('Hips', (0, 1.03, 0)), 'Chest': ('Spine', (0, 1.17, 0)), 'Neck': ('Chest', (0, 1.42, 0)), 'Head': ('Neck', (0, 1.50, .01))}
for _q, _x in (('L', -1), ('R', 1)):
    JOINTS.update({'Shoulder' + _q: ('Chest', (_x * .05, 1.38, 0)), 'Arm' + _q: ('Shoulder' + _q, (_x * .17, 1.38, 0)), 'Fore' + _q: ('Arm' + _q, (_x * .435, 1.38, 0)), 'Hand' + _q: ('Fore' + _q, (_x * .685, 1.38, 0)), 'Tool' + _q: ('Hand' + _q, (_x * .765, 1.352, 0)), 'Fist' + _q: ('Hand' + _q, (_x * .72, 1.38, 0)),
                   'Leg' + _q: ('Hips', (_x * .09, .89, 0)), 'Shin' + _q: ('Leg' + _q, (_x * .09, .49, .005)), 'Foot' + _q: ('Shin' + _q, (_x * .09, .085, -.02)), 'Toe' + _q: ('Foot' + _q, (_x * .09, .02, .11))})
# How a hand turns, from straight out with its palm down, to hold something upright that points ahead: fingers ahead, thumb up, palm in.
HOLD = {'R': np.array([[0., 1, 0], [0, 0, 1], [1, 0, 0]]), 'L': np.array([[0., -1, 0], [0, 0, 1], [-1, 0, 0]])}
SIDE = dict(L=-1, R=1)


def double(name='Double'):
    s = Sculpt(name); s.crease = 60; s.paint('felt', 'cloth', C(.72, .74, .80)); s.paint('dark', 'plain', C(.24, .26, .34)); s.paint('face', 'plain', C(.94, .88, .78)); [s.bone(b, p, u) for b, (u, p) in JOINTS.items()]; J = {b: vec(*p) for b, (u, p) in JOINTS.items()}
    s.loft([((0, .86, 0), .155, .10), ((0, .95, 0), .165, .11), ((0, 1.05, 0), .135, .095)], 'dark', n=12, bone='Hips'); s.loft([((0, 1.03, 0), .135, .095), ((0, 1.17, 0), .150, .105)], 'felt', n=12, bone='Spine'); s.loft([((0, 1.16, 0), .150, .105), ((0, 1.30, 0), .175, .115), ((0, 1.41, 0), .120, .075)], 'felt', n=12, bone='Chest')
    s.tube([J['Neck'], J['Head']], .045, 'face', n=8, bone='Neck'); s.blob(J['Head'] + [0, .09, .01], (.090, .115, .105), 'face', n=14, k=9, bone='Head'); s.blob(J['Head'] + [0, .07, .115], (.018, .022, .026), 'face', n=8, k=5, bone='Head'); [s.blob(J['Head'] + [x * .036, .105, .100], (.013, .016, .010), 'dark', n=8, k=5, bone='Head') for x in (-1, 1)]
    for q, x in SIDE.items():
        s.blob(J['Arm' + q], .052, 'felt', n=10, k=6, bone='Shoulder' + q); s.tube([J['Arm' + q], J['Fore' + q]], [.046, .038], 'felt', n=9, bone='Arm' + q); s.blob(J['Fore' + q], .038, 'felt', n=9, k=6, bone='Fore' + q); s.tube([J['Fore' + q], J['Hand' + q]], [.037, .028], 'felt', n=9, bone='Fore' + q)
        s.blob(J['Hand' + q] + [x * .055, 0, 0], (.055, .018, .040), 'face', n=10, k=6, bone='Hand' + q); s.tube([J['Hand' + q] + [x * .035, 0, .030], J['Hand' + q] + [x * .075, -.006, .062]], [.013, .010], 'face', n=6, bone='Hand' + q); [s.blob(J[b + q], .004, 'dark', n=4, k=3, bone=b + q) for b in ('Tool', 'Fist')]
        s.tube([J['Leg' + q], J['Shin' + q]], [.075, .056], 'dark', n=10, bone='Leg' + q); s.blob(J['Shin' + q], .056, 'dark', n=10, k=6, bone='Shin' + q); s.tube([J['Shin' + q], J['Foot' + q]], [.055, .040], 'dark', n=9, bone='Shin' + q); s.blob(J['Foot' + q] + [0, -.035, .05], (.046, .048, .105), 'face', n=10, k=6, bone='Foot' + q); s.blob(J['Toe' + q] + [0, .015, .02], (.044, .032, .045), 'face', n=9, k=5, bone='Toe' + q)
    return s


def _euler(R):
    """rx, ry, rz of a turn, as keys give them."""
    best = None
    for rx in np.arange(-90, 91, 90):
        for ry in np.arange(-180, 181, 90):
            for rz in np.arange(-180, 181, 90):
                d = np.abs(turns(np.array([float(rx)]), np.array([float(ry)]), np.array([float(rz)]))[0] - R).max()
                if best is None or d < best[0]:
                    best = (d, (float(rx), float(ry), float(rz)))
    assert best[0] < 1e-6, best
    return best[1]


def moves(s, clips, loops=()):
    """The double's clips, to be written: r['Draw'].k('Hips', ...), .hand('R', ...), and hold() for how what's in a hand points."""
    r = Reel(s, clips, loops=loops, legs={q: ('Leg' + q, 'Shin' + q, 'Foot' + q) for q in 'LR'}, arms={q: ('Arm' + q, 'Fore' + q, 'Hand' + q) for q in 'LR'})
    for q, x in SIDE.items():
        r.pole['Arm' + q] = (x * .35, -.80, -.45); r.pole['Leg' + q] = (x * .10, 0, 1.0); e = _euler(HOLD[q].T)
        for c in clips:
            r[c].k('Tool' + q, rx=e[0], ry=e[1], rz=e[2])
    return r


def hold(c, side, on=None, **ch):
    """How what's in a hand points: turns (rx over 0: its nose down; ry: to the right; rz: its right side up) from upright and dead ahead, in the frame of the ground (or of a joint)."""
    t = c._t(); R = turns(*[(keys(ch[a], t) if a in ch else np.zeros(c.n)) for a in ('rx', 'ry', 'rz')]); c.grips[side] = (on, R @ HOLD[side]); return c


def shut(c, side, kv, point=None):
    """How far a hand's shut (keys: 0 open, 1 a fist). point: keys, its first finger out all the same."""
    c.k('Fist' + side, x=kv, **({} if point is None else dict(y=point))); return c


def easy(c, side, swing=0.0):
    """A hand with nothing to do hangs by its hip, its fingers down."""
    x = SIDE[side]; c.hand(side, [(0, vec(x * .245, .845, .035)), (.5, vec(x * (.245 + swing), .850, .045)), (1, vec(x * .245, .845, .035))]); c.grips[side] = (None, np.tile(turns(np.array([80.0]), np.array([0.0]), np.array([0.0]))[0] @ HOLD[side], (c.n, 1, 1))); return c
