"""What hangs, hangs from something. A lamp's made with its hook at y 0, and a line of flags with an end each side; a script puts them 'under the ceiling' and
'between the roofs', and the ceiling's half a metre higher and the roofs are a stride further off. hang(L) goes over a layout when everything in it is where it stays:
  a lamp goes up to what's over it, or gets a rope that does (and if there's nothing over it, it goes to where there is);
  a line's made fast at both ends, with as much more rope as that takes.
What there's nothing for is left out, and named. (What it's tied with is the place's own: Archrock/Tie0 is a metre of it, along z; Tie1's what holds it at the end.)

    python3 lay_hang.py Archrock          what it would do"""
import collections
import ctypes
import math
import sys

import numpy as np

import apart
from hublay import angles, rot
from lay_touch import _p, lib

# lines, by their two ends; and what hangs from whatever's over it
LINES = ('Archrock/FlagLine', 'Archrock/LanternLine', 'Archrock/LongLine', 'Archrock/PaperLine', 'Archrock/PepperLights', 'Bigdig/Bulbs0', 'Bigdig/Bulbs1', 'Bigdig/Bulbs2', 'Bigdig/Washing0', 'Bigdig/Washing1', 'Starfall/Festoon')
OVER = ('Archrock/HangLamps0', 'Archrock/HangLamps1', 'Sight/WheelChandelier', 'Bigdig/Pendant0', 'Bigdig/Pendant1', 'Bigdig/Pendant2', 'Bigdig/Pendant3', 'Bigdig/MirrorBall', 'Starfall/LanternString', 'Street/Ristra') + tuple('Starfall/Hang%d' % k for k in range(7))
OWN = {'Archrock': 'Archrock/Tie%d', 'Bigdig': 'Bigdig/Tie%d', 'Starfall': 'Starfall/Tie%d'}
_holds = {}


def holds(model):
    """Where a model's held, in its own space: a line by its two ends, anything else wherever its top is."""
    if model not in _holds:
        P = apart.placed(dict(k='m', model=model, pos=np.zeros(3), turn=np.zeros(3), scale=np.ones(3), flags='', slots={})).reshape(-1, 3)
        if model in LINES:
            _holds[model] = [P[P[:, 0] < P[:, 0].min() + .03].mean(0), P[P[:, 0] > P[:, 0].max() - .03].mean(0)]
        else:
            lots = []
            for v in P[P[:, 1] > P[:, 1].max() - .03]:
                near = [q for q in lots if math.hypot(q[0][0] - v[0], q[0][2] - v[2]) < .16]
                near[0].append(v) if near else lots.append([v])
            _holds[model] = [np.mean(q, 0) for q in lots][:6]
    return _holds[model]


def fan(n):
    k = np.arange(n); y = 1 - 2 * (k + .5) / n; r = np.sqrt(1 - y * y); a = k * math.pi * (3 - math.sqrt(5)); return np.stack([r * np.cos(a), y, r * np.sin(a)], 1)


FAN = fan(260); AROUND = np.array([(math.sin(a), 0, math.cos(a)) for a in np.arange(48) * math.tau / 48]); UP = np.array([[0., 1, 0]])


def see(p, D, own, far):
    """How far it is from p, each way of D, to the next thing that isn't itself."""
    n = len(D); a, ap = _p(np.repeat([p], n, 0), np.float32); d, dp = _p(D, np.float32); w, wp = _p(np.full(n, own), np.int32); out = np.zeros(n, np.float32); hit = np.zeros(n, np.int32)
    lib().look(ap, dp, wp, n, ctypes.c_float(far), out.ctypes.data_as(ctypes.c_void_p), hit.ctypes.data_as(ctypes.c_void_p)); out[hit < 0] = 99; return out


def facing(u):
    """The turn that takes z to u."""
    return np.array([-math.degrees(math.asin(max(-1, min(1, u[1])))), math.degrees(math.atan2(u[0], u[2])), 0.0])


def hang(L, say=True):
    tie = OWN.get(L.name, 'Street/Tie%d'); still = apart.drawn(L); P = [apart.placed(L.items[i]).astype(np.float32) for i in still]; T = np.concatenate(P); o = np.repeat(still, [len(p) for p in P]).astype(np.int32); t, tp = _p(T, np.float32); o, op = _p(o, np.int32); lib().plant(tp, op, len(o))
    done = collections.Counter(); ropes = []; out = []

    def rope(q, a, u, d):
        ropes.append(dict(k='m', model=tie % 0, pos=np.array(a, float), turn=facing(u), scale=np.array([1.0, 1.0, d + .012]), flags='', name='', slots={}, group=q['group'])); ropes.append(dict(k='m', model=tie % 1, pos=np.array(a, float) + np.array(u) * d, turn=facing(u), scale=np.ones(3), flags='', name='', slots={}, group=q['group']))
    for i, q in enumerate(L.items):
        if q['k'] != 'm' or q['model'] not in LINES + OVER or 'x' in q['flags']:
            continue
        m = q['model']; R = rot(q['turn']); at = lambda: [np.array(q['pos'], float) + R @ (h * np.array(q['scale'], float)) for h in holds(m)]
        if m in LINES:
            A = at(); way = A[1] - A[0]; way /= np.linalg.norm(way); found = []
            for a, w in zip(A, (-way, way)):
                d = see(a, FAN, i, 9.0); k = d * (1.6 - .6 * np.clip(FAN @ w, -1, 1)) * (1 + .5 * np.clip(-FAN[:, 1], 0, 1)); k[d > 90] = 99; j = int(k.argmin()); found.append((a, FAN[j], float(d[j])))
            if max(d for _, _, d in found) > 90:
                out.append((i, m, q['pos'], q['group'])); continue
            for a, u, d in found:
                if d > .014:
                    rope(q, a, u, d); done['ends made fast'] += 1
        else:
            up = [float(see(a, UP, i, 7.0)[0]) for a in at()]
            if max(up) > 90:                # nothing over it: the nearest place there is something, at about that height
                best = None; p0 = np.array(q['pos'], float)
                for r in np.arange(.4, 3.7, .4):
                    for u in AROUND[::4]:
                        q['pos'] = p0 + u * r; v = [float(see(a - [0, .8, 0], UP, i, 2.4)[0]) - .8 for a in at()]
                        if max(v) - min(v) < .05 and -.7 < min(v) < 1.5 and see(q['pos'] - np.array([0, 1.6, 0]), AROUND[::4], i, 1.2).min() > 90:
                            best = (q['pos'], v); break
                    if best:
                        break
                if best is None:
                    q['pos'] = p0; out.append((i, m, q['pos'], q['group'])); continue
                q['pos'] = np.array(best[0]) + [0, min(best[1]) - .003, 0]; done['put where there is something over them'] += 1; continue
            if min(up) < .36 and max(up) - min(up) < .05:
                q['pos'] = np.array(q['pos'], float) + [0, min(up) - .003, 0]; done['put up to what is over them'] += min(up) > .01
            else:
                [rope(q, a, UP[0], d) for a, d in zip(at(), up) if d > .014]; done['given a rope'] += 1
    for i, *_ in sorted(out, reverse=True):
        del L.items[i]
    L.items += ropes
    if say:
        print('  what hangs: ' + ', '.join('%d %s' % (n, w) for w, n in sorted(done.items())) + ('; nothing to hang it on: ' + ', '.join('%s in %s at %s' % (m, g, ' '.join('%.0f' % x for x in p)) for _, m, p, g in out[:8]) if out else ''), flush=True)
    return done, out


if __name__ == '__main__':
    import importlib

    import clear
    import lay_touch
    n = sys.argv[1]; L = importlib.import_module('lay_' + n.lower()).layout(); clear.tidy_town(L); clear.ways(L); lay_touch.touch(L); hang(L)
