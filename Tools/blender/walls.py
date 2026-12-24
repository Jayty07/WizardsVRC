"""Walls with doors and windows in them, for buildings you can walk into and look out of. A wall runs from a to b on the plan with the outside on
your left as you go (so go round a house clockwise), and is modelled in its own frame: x along it, y up, z out of doors."""
import contextlib
import math

import numpy as np

from land import hole, panel, reveal


@contextlib.contextmanager
def along(s, a, b, y=0.0):
    """The frame of a wall from a to b: x along it, y up from y, z out of doors. Gives its length."""
    d = np.array(b, float) - np.array(a, float); l = float(np.linalg.norm(d))
    with s.at((a[0], y, a[1]), (0, math.degrees(math.atan2(-d[1], d[0])), 0)):
        yield l


class Hole:
    """An opening: middle of its foot (u along the wall, v up), w wide, h high; arch: how much of the top is a curve.
    kind: 'win' (panes you can see through), 'lit' (panes with a light behind them), 'big' (a shop's window), 'door', 'gap' (nothing but its frame), 'bare' (not even that)."""
    def __init__(self, kind, u, v, w, h, arch=0.0, **kw):
        self.kind, self.u, self.v, self.w, self.h, self.arch, self.kw = kind, u, v, w, h, arch, kw

    def line(self, grow=0.0):
        return hole(self.u, self.v - (grow if self.v > .05 else 0), self.w + 2 * grow, self.h + grow + (grow if self.v > .05 else 0), self.arch + (grow if self.arch else 0))


def door(u, w=1.5, h=2.6, arch=0.0, **k):
    return Hole('door', u, 0, w, h, arch, **k)


def win(u, v=1.0, w=1.2, h=1.6, arch=0.0, kind='win', **k):
    return Hole(kind, u, v, w, h, arch, **k)


def wall(s, a, b, h, y=0.0, t=.22, holes=(), out='twall', inn='tpaper', trim='ttrim', frame='wood', ends=(None, None), top=None, cuts=(3.0, 3.0), profile=None, panes='glass', cap=None, skirt=None):
    """h: how high; profile: the line of its top instead ((x, y) from b's end to a's, like a false front). ends: how far short of a and b its inside stops
    (None = its own thickness; that's right for the corner of a house). out / inn: the paint of either face (None = no such face)."""
    with along(s, a, b, y) as l:
        e0, e1 = (t if q is None else q for q in ends); H = [o.line() for o in holes]; O = [(0, 0), (l, 0)] + ([(l, h), (0, h)] if profile is None else list(profile))
        if out:
            panel(s, O, H, lambda u, v: (u, v, 0), out, cuts)
        if inn:
            ih = h if profile is None else min(h, min(q[1] for q in profile)); panel(s, [(e0, 0), (l - e1, 0), (l - e1, ih), (e0, ih)], H, lambda u, v: (u, v, -t), inn, cuts, flip=True)
        for o, line in zip(holes, H):
            reveal(s, line, lambda u, v, w: (u, v, -w), t, trim, sill=o.v > .05); fit(s, o, t, frame, trim, panes)
        if profile is not None and cap:          # a moulding along the top of a false front
            P = [(l, 0)] + list(profile) + [(0, 0)]
            for p, q in zip(P[1:-1], P[2:-1]):
                edge(s, p, q, cap)
            for p, q in zip(P[1:-1], P[2:-1]):          # (and its thickness: it stands up against the sky)
                s.mesh(np.array([(*p, 0), (*q, 0), (*q, -t), (*p, -t)]), [(0, 1, 2, 3)], trim, orient=False)
            for u, f, hh in ((0, (0, 1, 2, 3), profile[-1][1]), (l, (3, 2, 1, 0), profile[0][1])):          # (its ends)
                s.mesh(np.array([(u, 0, 0), (u, hh, 0), (u, hh, -t), (u, 0, -t)]), [f], out or trim, orient=False)
            lo = min(h, min(q[1] for q in profile))          # (boarded behind, from where its inside stops)
            if inn and max(q[1] for q in profile) > lo + .05:
                bh = [(x, yy) for x, yy in profile]; panel(s, [(0, lo), (l, lo)] + bh, [], lambda u, v: (u, v, -t), 'tback' if 'tback' in s.paints else out, (0, 0), flip=True)
        elif top:
            s.mesh(np.array([(0, h, 0), (l, h, 0), (l - e1, h, -t), (e0, h, -t)]), [(0, 1, 2, 3)], top, orient=False)
        if skirt:                               # a skirting board indoors
            for g0, g1 in gaps(e0, l - e1, [(o.u - o.w / 2, o.u + o.w / 2) for o in holes if o.v < .05]):
                if g1 - g0 > .15:
                    s.box(((g0 + g1) / 2, .11, -t - .025), (g1 - g0, .22, .05), skirt)
    return l


def gaps(a, b, holes):
    """What's left of a to b between the holes."""
    out, x = [], a
    for p, q in sorted(holes):
        if p > x:
            out.append((x, p))
        x = max(x, q)
    if x < b:
        out.append((x, b))
    return out


def edge(s, p, q, mat, up=.14, deep=.22):
    """A moulding from p to q along the top of a wall."""
    d = np.array(q, float) - np.array(p, float); l = float(np.linalg.norm(d))
    if l < .02:
        return
    m = (np.array(p) + np.array(q)) / 2; s.box((m[0], m[1], .03), (l + .10, up, deep), mat, rot=(0, 0, math.degrees(math.atan2(d[1], d[0]))))


def fit(s, o, t, frame='wood', trim='ttrim', panes='glass'):
    """The joinery of an opening, in its wall's own frame."""
    k, kw = o.kind, o.kw; f = kw.get('frame', frame); w, h, u, v = o.w, o.h, o.u, o.v
    if k == 'bare':
        return
    b = kw.get('b', .13); z = .035; hh = h - o.arch
    for q in (-1, 1):                           # jambs, out of doors and in
        s.box((u + q * (w / 2 + b / 2 - .015), v + hh / 2, z - .02), (b, hh, .09), f)
        s.box((u + q * (w / 2 + b / 2 - .015), v + hh / 2, -t - .02), (b, hh, .07), f)
    if o.arch:
        n = 6; P = [(u + (w / 2 + b / 2 - .015) * math.cos(math.pi * i / n), v + hh + (o.arch + b / 2 - .015) * math.sin(math.pi * i / n)) for i in range(n + 1)]
        for p, q in zip(P, P[1:]):
            m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); l = math.dist(p, q); a = math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])); s.box((*m, z - .02), (l + .05, b, .09), f, rot=(0, 0, a)); s.box((*m, -t - .02), (l + .05, b, .07), f, rot=(0, 0, a))
    else:
        s.box((u, v + h + b / 2 - .015, z), (w + 2 * b + .10, b + .03, .13), f); s.box((u, v + h + b / 2 - .015, -t - .02), (w + 2 * b, b, .08), f)
        if kw.get('hood'):
            s.box((u, v + h + b + .06, z + .06), (w + 2 * b + .28, .09, .30), f)
    if v > .05:
        s.box((u, v - .05, z + .05), (w + 2 * b + .12, .10, .26), f); s.box((u, v - .04, -t - .05), (w + 2 * b, .08, .16), f)
    if k in ('win', 'lit', 'big'):
        nx, ny = kw.get('grid', (2, 2) if k != 'big' else (max(1, round(w / 1.3)), 1)); zz = -t * .55
        if k == 'lit':
            from land import panel as P_
            P_(s, o.line(), [], lambda a, c: (a, c, zz - .02), panes, (0, 0))
        for i in range(1, nx):
            s.box((u - w / 2 + w * i / nx, v + h / 2 - (o.arch * .12), zz), (.055, h - o.arch * .25, .05), f)
        for j in range(1, ny + (1 if k == 'big' else 0)):
            s.box((u, v + (h - o.arch) * j / ny if k != 'big' else v + h * .76, zz), (w, .055, .05), f)
    if kw.get('shut'):                          # shutters, folded back
        for q in (-1, 1):
            c = u + q * (w / 2 + b + w * .24); s.box((c, v + h * .5, z), (w * .46, h * .98, .05), kw['shut'])
            for j in range(4):
                s.box((c, v + h * (.16 + .225 * j), z + .035), (w * .36, .05, .03), kw['shut'])
    if k == 'door' and kw.get('leaf'):          # a door standing open, inwards, on its left or right post
        q = kw.get('side', -1); a = kw.get('ajar', 82); lw = w - .04
        with s.at((u + q * w / 2, v, -t), (0, q * a, 0)):
            c = -q * lw / 2; s.box((c, (h - o.arch * .4) / 2, 0), (lw, h - o.arch * .4 - .04, .07), kw['leaf'])
            for y0, y1 in ((.18, .44), (.50, .90)):
                s.box((c, h * (y0 + y1) / 2 * .97, .045), (lw * .62, h * (y1 - y0) * .9, .03), kw['leaf']); s.box((c, h * (y0 + y1) / 2 * .97, -.045), (lw * .62, h * (y1 - y0) * .9, .03), kw['leaf'])
            for z_ in (-1, 1):
                s.blob((c - q * lw * .40, h * .46, z_ * .09), .045, 'brass', n=6, k=4)


def house(s, outline, h, y=0.0, t=.22, holes=None, **k):
    """All the walls of a house, its outline going round clockwise; holes: {side number: [Hole, ...]}."""
    n = len(outline)
    for i in range(n):
        wall(s, outline[i], outline[(i + 1) % n], h, y, t, (holes or {}).get(i, ()), **k)


def box_in(s, x0, x1, z0, z1, y0, y1, paper='tpaper', ceil='tceil', skip='', cuts=(3.0, 3.0), holes=None):
    """The inside of a room, seen from within: skip any of w e s n (walls) and c (its ceiling). holes: {'w': [Hole...]} (u runs as you face the wall, from its left)."""
    holes = holes or {}; W, D, H = x1 - x0, z1 - z0, y1 - y0
    for k, a, r, l in (('n', (x0, z1), 180, W), ('s', (x1, z0), 0, W), ('e', (x1, z1), 270, D), ('w', (x0, z0), 90, D)):
        if k in skip:
            continue
        with s.at((a[0], y0, a[1]), (0, r, 0)):         # (you face the wall: its left end at the origin, x to the right, z towards you... turned so that x runs left to right)
            panel(s, [(0, 0), (-l, 0), (-l, H), (0, H)][::-1], [[(-p, q) for p, q in o.line()][::-1] for o in holes.get(k, ())], lambda u, v: (u, v, 0), paper, cuts)
    if 'c' not in skip:
        panel(s, [(x0, z0), (x1, z0), (x1, z1), (x0, z1)], [], lambda u, v: (u, y1, v), ceil, cuts)


def beams(s, x0, x1, y, z0, z1, n, w=.28, h=.34, mat='twood', ends=0.0):
    """Beams across a ceiling, from x0 to x1, n of them between z0 and z1."""
    for k in range(n):
        s.box(((x0 + x1) / 2, y - h / 2, z0 + (z1 - z0) * (k + .5) / n), (x1 - x0 + 2 * ends, h, w), mat)


def logs(s, x0, x1, y, z0, z1, n, r=.17, mat='pole', out=0.0):
    """Peeled logs across a ceiling of poles."""
    for k in range(n):
        z = z0 + (z1 - z0) * (k + .5) / n; s.tube([(x0 - out, y - r * .8, z), (x1 + out, y - r * .8, z)], [r * (.92 + .16 * ((k * 7) % 5) / 4)] * 2, mat, n=6)
