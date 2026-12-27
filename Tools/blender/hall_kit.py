"""Furniture by the piece: seats, sofas, tables, lamps, shelves, rugs and plants whose shapes, woods and cloths a room chooses (its Wear, its outlines, its
feet), so that no two rooms' are alike. The rooms' own files (hall_*.py) add what makes each thing itself."""
import math

import numpy as np

from fine import *
from psxkit import paint as P_


def painted(s, mat, fn):
    """Paints a part by hand: fn(x, z, texels) -> (colours n x 3, light n) for its texels that look up."""
    def on(T, names):
        if mat not in names:
            return
        m = (T.mat == names.index(mat)) & (T.N[:, 1] > .5)
        if m.any():
            q = T.take(m); c, x = fn(q.P[:, 0], q.P[:, 2], q); T.rgb[m] = P_.ramp(np.asarray(c, float), np.asarray(x, float) + P_.light(q, .10, 7., .1, .0, .9))
    s.decal(on)


def pick(cols, k):
    return np.array([C(c) for c in cols])[np.asarray(k).astype(int) % len(cols)]


def wool(x, z):
    """The nap of a rug: little rows of knots."""
    return np.where((np.floor(x * 64) + np.floor(z * 64)) % 2 == 0, .05, -.07)


# ------------------------------------------------------------------ rugs
def rug(s, O, border, field, centre=None, thick=.018, fringe=None, corners=True, marks=(), dens=None):
    """A rug cut to an outline (x, z). border: [(metres in, colour), ...] from the edge; field(x, z) -> colour, or a colour; marks: [(picture, x, z, size, colour, turn), ...]; fringe: a paint, for tassels at its short ends."""
    s.paint('pile', 'velvet', C('#ffffff')); O = np.array(O, float); area = sum(O[i - 1][0] * O[i][1] - O[i][0] * O[i - 1][1] for i in range(len(O))); O = O if area > 0 else O[::-1]
    layers(s, [(x, -z) for x, z in O][::-1], [(0, 0), (0, thick * .6), (.012, thick)], 'pile', rot=(-90, 0, 0), crease=60)
    seg = [(O[i - 1], O[i]) for i in range(len(O))]

    def fn(x, z, T):
        d = np.full(len(x), 9.0)
        for a, b in seg:
            e = b - a; t = np.clip(((x - a[0]) * e[0] + (z - a[1]) * e[1]) / max(1e-9, e @ e), 0, 1); d = np.minimum(d, np.hypot(x - a[0] - t * e[0], z - a[1] - t * e[1]))
        c = field(x, z) if callable(field) else np.tile(C(field), (len(x), 1)); at = 0.0; lit = wool(x, z)
        for w, col in border:
            k = (d >= at) & (d < at + w); c = np.where(k[:, None], col(x, z) if callable(col) else C(col), c); lit = np.where(np.abs(d - at - w) < .010, lit - .25, lit); at += w
        return c, lit
    painted(s, 'pile', fn)
    for m in marks:
        n, x, z, size, col = m[:5]; s.stamp(n, (x, thick, z), size, col, (0, 1, 0), (0, 0, -1), deep=.03, relief=.15, turn=m[5] if len(m) > 5 else 0)
    if fringe:
        lo, hi = O.min(0), O.max(0)
        for q, x in ((-1, lo[0]), (1, hi[0])):
            j = s.joint('Fringe%d' % (q > 0), (x, .008, 0)); s.move(j, 3.8, None, q, rz=[0, q * 9, 0, q * 3]); n = max(4, int((hi[1] - lo[1]) / .085))
            for k in range(n + 1):
                z = lo[1] + .02 + (hi[1] - lo[1] - .04) * k / n; X = [a[0] + (b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) for a, b in seg if (a[1] - z) * (b[1] - z) < 0]; x = (max(X) if q > 0 else min(X)) if X else x; s.tube([(x - q * .01, thick * .5, z), (x + q * .085, .007, z + .006 * (k % 3 - 1))], [.011, .007], fringe, n=4, bone=j)


def bands(cols, w=.10, axis=0):
    return lambda x, z: pick(cols, np.floor((x if axis == 0 else z) / w))


def rings_(cols, w=.10, cx=0., cz=0.):
    return lambda x, z: pick(cols, np.floor(np.hypot(x - cx, z - cz) / w))


def rays(cols, n=16, cx=0., cz=0.):
    return lambda x, z: pick(cols, np.floor(np.arctan2(z - cz, x - cx) / TAU * n + n))


# ------------------------------------------------------------------ seats
def cushion(s, c, size, mat, press=True, name='Seat', **kw):
    """A loose cushion on a seat: it gives under whoever sits on it."""
    if press:
        j = s.joint(name, (c[0], c[1] - size[1] * .45, c[2])); s.press(j, .62, .30)
        with s.at((0, 0, 0), bone=j):
            pillow(s, c, size, mat, **kw)
        return j
    pillow(s, c, size, mat, **kw)


def stool(s, W, r=.20, h=.48, top='cloth', style='turned', n=3, wood='woodt', foot='gold', shape=2.0, puff=.09, ring=True, spinning=False):
    """A stool: a padded top on three or four legs. spinning: it turns a little, this way and that."""
    j = None
    if spinning:
        j = s.joint('Spin', (0, h * .8, 0)); s.move(j, 7.0, 2.2, ry=[0, 40, -25, 12, 0])
    with s.at((0, 0, 0), bone=j):
        s.rings([s.ring((0, y, 0), r * q, r * q, 16, power=shape) for y, q in ((h - puff - .045, .90), (h - puff - .03, 1.0), (h - puff - .008, 1.0), (h - puff, .95))], wood, crease=50); pillow(s, (0, h - puff * .45, 0), (r * 1.92, puff, r * 1.92), top, power=shape if shape > 2.5 else 2.0, n=16, pipe='pipe')
    for k in range(n):
        a = TAU * (k + .5) / n; d = np.array([math.sin(a), 0, math.cos(a)]); leg(s, d * r * .62 + [0, h - puff - .04, 0], d * r * 1.02, .020 + r * .05, mat=wood, foot_mat=foot, style=style)
    if ring:
        s.ringtube((0, h * .34, 0), r * .80, .011, foot or 'gold', n=16, k=4, rot=(90, 0, 0), crease=80)


def frame(s, w=.46, d=.44, h=.46, style='turned', wood='woodt', top='woodx', foot='gold', pad_='cloth', thick=.045, O=None, cush=.075, pipe='pipe', power=3.4, r=.024, rails=True, button=None):
    """A chair up to its seat: legs, rails, a shaped seat with a cushion. The back's the room's own business."""
    legs(s, w * .84, d * .84, h - .02, r, style=style, mat=wood, foot_mat=foot); board(s, O or loop([(-w * .48, -d * .47), (w * .48, -d * .47), (w * .52, d * .14), (w * .42, d * .49), (0, d * .54), (-w * .42, d * .49), (-w * .52, d * .14)], 2), thick, top, (0, h - thick * .5, 0), (90, 0, 0), .012)
    if rails and style in ('turned', 'taper', 'peg', 'twist'):
        [s.tube([(-w * .43, h * .32, z), (w * .43, h * .32, z)], r * .5, wood, n=5) for z in (d * .43, -d * .43)]
    if pad_:
        return cushion(s, (0, h + cush * .42, d * .01), (w * .90, cush, d * .90), pad_, pipe=pipe, power=power, button=button)


def posts(s, w, y0, y1, z0, z1, wood='woodt', r=.021, finial='gold', bow=.02, shape='ball'):
    for q in (-1, 1):
        cane(s, [(q * w / 2, y0, z0), (q * (w / 2 + bow), (y0 + y1) / 2, (z0 + z1) / 2 + .02), (q * w / 2, y1, z1)], [(0, r * 1.05), (.5, r * .88), (1, r)], wood, 6, 7)
        if finial:
            p = (q * w / 2, y1 + r * 1.0, z1 - .004)
            if shape == 'ball':
                ball(s, p, r * 1.35, finial, n=9, k=6)
            elif shape == 'point':
                turned(s, [(r * .8, -r), (r * 1.4, 0), (r * .9, r * 1.1), (r * 1.1, r * 1.7), (0, r * 4.2)], finial, p, n=8)
            elif shape == 'star':
                board(s, sized(star(1, .45), r * 2.4), .016, finial, (p[0], p[1] + r * 1.4, p[2]), bevel=.004)


def couch(s, w=1.6, d=.86, seat=.47, high=1.10, O=None, n=2, arm='roll', mat='cloth', cush='cloth2', wood='darkt', foot='gold', style='claw', lean=-8, tufts=(3, 2), rail=None, arm_h=.68, back=.17, skirt=False, plump=.06, breath=True, power=4.4, pillows=()):
    """A sofa (n seats) or an armchair (n = 1): O is its back's outline, x and y in metres from the middle of its seat's back edge at the floor."""
    b0 = .13 if not skirt else .02; s.rings([s.ring((0, y, 0), w / 2 * q, d / 2 * q, 24, power=5.5) for y, q in ((b0, .95), (b0 + .04, 1.0), (seat - .17, 1.0), (seat - .13, .965))], mat, crease=60)
    if not skirt:
        legs(s, w * .84, d * .74, b0 + .03, .030, .012, style=style, mat=wood, foot_mat=foot)
    inner = w - (.0 if arm == 'none' else .30); cw = inner / n
    for k in range(n):
        x = -inner / 2 + cw * (k + .5); cushion(s, (x, seat - .055, .045), (cw * .985, .17, d * .80), cush, name='Seat%d' % k, power=power, pipe='pipe', n=20)
    O = O or loop([(-w * .46, .30), (0, .28), (w * .46, .30), (w * .49, .70), (w * .40, high - .06), (0, high), (-w * .40, high - .06), (-w * .49, .70)], 3); z = -d / 2 + back * .62; j = s.joint('Back', (0, seat, z)) if breath else None; breath and breathe(s, j, 5.0, .02)
    with s.at((0, 0, 0), bone=j):
        T = []
        if tufts:
            nx, ny = tufts
            for r in range(ny):
                m = nx - r % 2
                for k in range(m):
                    y = seat + .20 + (high - seat - .30) * (r + .35) / max(1, ny); x = (k - (m - 1) / 2) * w * .76 / nx; T.append((x, y))
        s.paint('back', **{**s.paints[mat], 'kind': 'velvet', 'color': s.paints[mat]['color'], 'tufts': [(x, y, z + math.tan(math.radians(-lean)) * -(y - seat) + back * .5 + plump * .7, .085) for x, y in T]}); pad(s, [(x, y - seat) for x, y in O], back, 'back', (0, seat, z), (lean, 0, 0), plump=plump, back=mat)
        with s.at((0, seat, z), (lean, 0, 0)):
            for x, y in T:
                ball(s, (x, y - seat, back / 2 + plump * .57), (.018, .018, .008), mat, n=8, k=4)          # (cloth-covered, down in its dimple)
            if rail:
                e = [(x, y - seat, back * .02) for x, y in O if y > seat + .12]; e = sorted(e, key=lambda p: math.atan2(p[0], p[1] - .1)); s.tube(e, .024, rail, n=6, crease=80)
    for q in (-1, 1):
        x = q * (w / 2 - .085)
        if arm == 'roll':
            block(s, (x, (seat - .13 + arm_h) / 2, .03), (.15, arm_h - seat + .13, d * .86), mat, .04, crease=70); s.tube([(x, arm_h, -d * .36), (x + q * .012, arm_h + .01, 0), (x, arm_h, d * .47)], .098, mat, n=14, crease=80); [ball(s, (x, arm_h, d * .475), (.066, .066, .022), foot or 'gold', n=12, k=4)]
        elif arm == 'wing':
            board(s, loop([(-d * .40, seat - .16), (d * .42, seat - .16), (d * .46, arm_h), (d * .10, arm_h + .05), (-d * .16, high * .86), (-d * .40, high * .90)], 3), .13, mat, (x, 0, 0), (0, -90, 0), .045, crease=70); s.tube([(x, arm_h + .02, -d * .02), (x, arm_h + .03, d * .22), (x, arm_h - .02, d * .46)], [.070, .082, .072], mat, n=10, crease=80)
        elif arm == 'scroll':
            cane(s, [(x, seat - .18, d * .30), (x + q * .02, seat + .05, d * .47), (x, arm_h - .01, d * .44), (x, arm_h + .03, d * .10), (x, arm_h + .10, -d * .30)], [(0, .036), (.4, .032), (1, .028)], wood, 12, 8); curl_at = (x, arm_h - .055, d * .47)
            with s.at(curl_at, (0, 90, 0)):
                curl(s, (0, 0, 0), .062, .026, wood, 1.2, steps=11)
        elif arm == 'slab':
            block(s, (x, (b0 + arm_h) / 2 + .02, .02), (.17, arm_h - b0, d * .92), mat, .055, crease=70)
    for k, (x, m, a) in enumerate(pillows):
        pillow(s, (x, seat + .19, -d * .16), (.40, .14, .40), m, (72, 0, a), pipe='pipe', n=16)


# ------------------------------------------------------------------ tables, lamps, shelves
def table(s, r=.62, h=.76, O=None, top='woodx', rim='darkt', thick=.045, base='pedestal', wood='darkt', foot='gold', style='claw', n=3, stem=None):
    """A table: a shaped top on a pedestal with feet, on legs, or on whatever the room gives it (base None)."""
    if O is None:
        s.rings([s.ring((0, y, 0), q, q, 26) for y, q in ((h - thick, r * .93), (h - thick * .80, r), (h - thick * .22, r), (h, r * .975))], [rim, rim, rim], cap0=wood, cap1=top, crease=50)
    else:
        board(s, O, thick, top, (0, h - thick / 2, 0), (90, 0, 0), .010)
    if base == 'pedestal':
        turned(s, [(q * r * .115, h * y) for q, y in (stem or ((1.6, .16), (1.0, .22), (1.5, .30), (1.75, .40), (1.1, .52), (.85, .66), (1.25, .74), (1.0, .80), (2.6, .925), (2.6, .95)))], wood, n=12)
        for k in range(n):
            a = TAU * k / n + .5; d = np.array([math.sin(a), 0, math.cos(a)]); leg(s, d * r * .10 + [0, h * .26, 0], d * r * .66, .026 + r * .018, style=style, mat=wood, foot_mat=foot)
    elif base == 'legs':
        for k in range(n):
            a = TAU * (k + .5) / n; d = np.array([math.sin(a), 0, math.cos(a)]); leg(s, d * r * .72 + [0, h - thick, 0], d * r * .82, .030, style=style, mat=wood, foot_mat=foot)


def shade(s, r0, r1, h, mat, y, fringe=None, scallop=0, n=16, joint=None):
    """A lampshade, seen from inside as well; its lamp is an effect."""
    R = lambda r, yy: [(math.sin(TAU * k / n) * r, yy - (scallop * (k % 2) if r == r0 else 0), math.cos(TAU * k / n) * r) for k in range(n)]
    s.rings([R(r0, y), R(r0 * .55 + r1 * .45, y + h * .55), R(r1, y + h)], mat, cap0=False, cap1=False, orient=False, crease=80, bone=joint); s.rings([R(r1 - .004, y + h), R(r0 * .55 + r1 * .45 - .006, y + h * .55), R(r0 - .006, y)], 'pane', cap0=False, cap1=False, orient=False, crease=80, bone=joint)
    if fringe:
        [s.tube([(math.sin(TAU * k / n) * r0, y - (scallop * (k % 2)), math.cos(TAU * k / n) * r0), (math.sin(TAU * k / n) * r0 * 1.01, y - .045 - (scallop * (k % 2)), math.cos(TAU * k / n) * r0 * 1.01)], [.007, .011], fringe, n=4, bone=joint) for k in range(n)]


def lit(s, at, size=1.1, bone=None, alpha=.40, colour='Glow'):
    """A lamp's own glow."""
    s.fx('halo', at, bone=bone, size=size, alpha=alpha, colour=colour)


def carcass(s, w, h, d, shelves=4, wood='wood', dark='dark', feet='gold', top='crest', plinth=.10, back='dplanky', arch=False):
    """A cabinet's box, open in front: returns where its shelves are (y of each, and how high each gap is)."""
    t = .045; block(s, (0, plinth / 2, 0), (w + .06, plinth, d + .04), dark + 'x', .012); [block(s, (q * (w / 2 - t / 2), plinth + (h - plinth) / 2, 0), (t, h - plinth, d), wood + 'y', .008) for q in (-1, 1)]; s.mesh([(-w / 2 + t, plinth, -d / 2 + .02), (w / 2 - t, plinth, -d / 2 + .02), (w / 2 - t, h, -d / 2 + .02), (-w / 2 + t, h, -d / 2 + .02)], [(0, 1, 2, 3)], back, orient=False); s.mesh([(-w / 2, plinth, -d / 2 + .004), (w / 2, plinth, -d / 2 + .004), (w / 2, h, -d / 2 + .004), (-w / 2, h, -d / 2 + .004)], [(3, 2, 1, 0)], back, orient=False)
    gap = (h - plinth) / shelves; ys = [plinth + gap * k for k in range(shelves)]
    for y in ys + [h - t]:
        block(s, (0, y + (t * .5 if y > h - 2 * t else 0) - .0, .01), (w - 2 * t + .01, t * .7, d - .03), wood + 'x', .006)
    block(s, (0, h + .02, .01), (w + .08, .05, d + .06), dark + 'x', .014)
    if top == 'crest':
        board(s, mirror([(0, 0), (w * .42, 0), (w * .40, .07), (w * .20, .10), (w * .10, .20), (0, .23)]), .05, wood + 'x', (0, h + .045, d * .30), bevel=.012)
    return [(y + t * .35, gap - t * .7) for y in ys]


def bookrow(s, x0, x1, y, z, d, h, seed=0, lean=True, bone=None):
    """Books on a shelf, spines to +z."""
    r = np.random.default_rng(seed); x = x0
    while x < x1 - .03:
        w = min(r.uniform(.028, .062), x1 - x); q = h * r.uniform(.58, .90); a = 0
        if lean and r.random() < .10 and x + w + .05 < x1:
            a = r.uniform(6, 13); w += .02
        block(s, (x + w / 2, y + q / 2, z - d * .5), (w - .003, q, d * r.uniform(.80, .96)), 'b%d' % r.integers(8), 0, (0, 0, a), bone=bone); x += w


# ------------------------------------------------------------------ pots and plants
POTS = dict(belly=[(.46, 0), (.62, .06), (.92, .34), (1.0, .56), (.90, .80), (.80, .88), (.96, .97), (.94, 1.0), (.82, .98), (.80, .86)], tall=[(.52, 0), (.58, .05), (.80, .62), (.98, .94), (1.0, 1.0), (.88, 1.0), (.84, .88)], bowl=[(.40, 0), (.46, .10), (.36, .18), (.78, .44), (1.0, .82), (1.02, 1.0), (.92, 1.0), (.88, .84)], urn=[(.62, 0), (.66, .08), (.26, .20), (.34, .28), (.92, .54), (.98, .76), (.72, .88), (.98, 1.0), (.88, 1.0), (.66, .90)], tub=[(.82, 0), (.86, .08), (.96, .94), (1.0, 1.0), (.88, 1.0), (.86, .86)], cup=[(.58, 0), (.62, .05), (.88, .30), (1.0, .66), (1.02, 1.0), (.94, 1.0), (.92, .80)])


def pot(s, kind='belly', r=.22, h=.34, mat='pot', at=(0, 0, 0), n=16, soil=True, handles=None, joint=None):
    """Returns where its soil is."""
    with s.at(at, bone=joint):
        turned(s, [(q * r, y * h) for q, y in POTS[kind]], mat, n=n, cap1=False); y = h * (POTS[kind][-1][1] + .015); soil and s.lathe([(0, y + .004), (r * POTS[kind][-1][0] * 1.02, y)][::-1], 'soil', n=n, cap0=False)
        if handles:
            P = [(b, a) for a, b in POTS[kind] if a > .2]; P = P[:next((k + 1 for k in range(1, len(P)) if P[k][0] <= P[k - 1][0]), len(P))]; at_ = lambda y: float(np.interp(y, [p[0] for p in P], [p[1] for p in P])) * r
            for q in (-1, 1):
                cane(s, [(q * at_(.80) * .93, h * .80, 0), (q * r * 1.26, h * .88, 0), (q * r * 1.32, h * .60, 0), (q * at_(.40) * .93, h * .40, 0)], r * .09, handles, 9, 6)
    return at[1] + h * (POTS[kind][-1][1] + .015)


def flower(s, at, r, petals=6, mat='petal', heart='gold', face=(0, 1, .25), bone=None, cup=.25, layers_=1):
    """A bloom, facing somewhere."""
    f = np.array(face, float); f /= np.linalg.norm(f); yaw = math.degrees(math.atan2(f[0], f[2])); pitch = math.degrees(math.acos(max(-1, min(1, f[1]))))
    with s.at(at, (0, yaw, 0), bone=bone), s.at((0, 0, 0), (pitch, 0, 0)):
        for l in range(layers_):
            for k in range(petals):
                a = TAU * (k + .5 * l) / petals; q = r * (1 - .30 * l); blade(s, (math.sin(a) * r * .12, .004 + l * .012, math.cos(a) * r * .12), (math.sin(a) * q, r * cup * (1 + l), math.cos(a) * q), r * TAU / petals * .92, mat, -.10, n=3)
        ball(s, (0, r * .10, 0), (r * .24, r * .17, r * .24), heart, n=8, k=5)


def stalk(s, pts, r=.010, mat='stem', bone=None):
    cane(s, pts, [(0, r * 1.2), (1, r * .7)], mat, 6, 5, bone=bone)


# ------------------------------------------------------------------ odd shapes, and creatures
def boulder(s, c, r, mat, seed=0, n=12, k=7, rough=.16):
    """A stone, no two alike; what's under the floor is cut off flat."""
    r = np.broadcast_to(np.array(r, float), 3); q = np.random.default_rng(seed); w = q.uniform(-1, 1, (4, 3)) * 3.1; ph = q.uniform(0, 6.3, 4)

    def f(p):
        d = np.array(p) / r; m = 1 + rough * sum(math.sin(w[i] @ d + ph[i]) for i in range(4)) * .5; o = np.array(p) * m; o[1] = max(o[1], -c[1]); return o
    s.blob(c, r, mat, n=n, k=k, shape=f, crease=38)


def scallop(s, R, mat, ribs=9, arc=150, dish=.20, lip=.05, thick=.035, root=.16, back=None, rot=(0, 0, 0), at=(0, 0, 0), bone=None, wide=1.0):
    """A ribbed shell, standing open like a fan from its hinge at y 0, hollow side to +z."""
    n = ribs * 2; A = np.radians(np.linspace(-arc / 2, arc / 2, n + 1)); U = (0, .18, .45, .72, .92, 1.0); G = []
    for u in U:
        row = []
        for k, a in enumerate(A):
            q = root + (R - root) * u; q *= 1 - .10 * (abs(a) / math.radians(arc / 2)) ** 3; wave = (.5 if k % 2 else -.5) * R * .055 * (.25 + .75 * u); z = -dish * R * math.sin(math.pi * min(1, u * .72 + .06)) + dish * R * .62 * u * u + wave - .16 * R * (1 - math.cos(a)) * -1 * .8; row.append((math.sin(a) * q * wide, math.cos(a) * q + (R * lip * (1 if k % 2 else .2) if u == 1 else 0), z))
        G.append(row)
    G = np.array(G); nk = G.shape[1]; V = np.concatenate([G.reshape(-1, 3), G.reshape(-1, 3) - [0, 0, thick]]); o = len(V) // 2; F, S, M = [], [], []; st = lambda i, k: (k / (nk - 1), U[i])
    for i in range(len(U) - 1):
        for k in range(nk - 1):
            a, b, c, d = i * nk + k, i * nk + k + 1, (i + 1) * nk + k + 1, (i + 1) * nk + k; q = [st(i, k), st(i, k + 1), st(i + 1, k + 1), st(i + 1, k)]; F += [(d, c, b, a), (a + o, b + o, c + o, d + o)]; S += [q[::-1], q]; M += [mat, back or mat]
    rim = [(0, k) for k in range(nk)] + [(i, nk - 1) for i in range(1, len(U))] + [(len(U) - 1, k) for k in range(nk - 2, -1, -1)] + [(i, 0) for i in range(len(U) - 2, 0, -1)]
    for j, (i, k) in enumerate(rim):
        i1, k1 = rim[(j + 1) % len(rim)]; a, b = i * nk + k, i1 * nk + k1; F.append((a, b, b + o, a + o)); S.append([st(i, k), st(i1, k1), st(i1, k1), st(i, k)]); M.append(back or mat)
    start = len(s.f)
    with s.at(at, rot, bone=bone):
        s.mesh(V, F, mat, st=S, crease=50)
    for a, m in enumerate(M):
        s.fmat[start + a] = m


def head(s, at, r, coat, muzzle='muzzle', ears='round', iris='#6a3a1a', parent=None, name='Head', nose='nose', sleepy=0.0, snout_=1.0, turn=(38, 18), reach=5.0, wide=1.12, face=0, inner=None, ear=1.0, brow=None):
    """An animal's head, at = its neck: it looks at whoever comes near, blinks, and its ears twitch. ears: round, point, long, tuft, flop, none."""
    at = np.array(at, float); h = s.joint(name, at, parent, (0, face, 0)); s.look(h, reach, *turn); s.move(h, 7.3, None, rx=[3, -2, 4, -1], rz=[2, -3, 3, 0]) if not sleepy else s.move(h, 8.2, None, rx=[9, 12, 9, 11], rz=[3, 4, 3, 2])
    with s.at(at, (0, face, 0), bone=h), s.at((0, r * .72, r * .10)):
        ball(s, (0, 0, 0), (r * wide, r * .95, r * .95), coat, n=16, k=9)
        if snout_:
            ball(s, (0, -r * .27, r * .74 * snout_), (r * .47, r * .35, r * .42), muzzle, n=11, k=6); ball(s, (0, -r * .13, r * (.74 * snout_ + .36)), (r * .15, r * .11, r * .11), nose, n=7, k=5); [s.tube([(0, -r * .40, r * (.74 * snout_ + .36)), (q * r * .15, -r * .47, r * (.74 * snout_ + .27)), (q * r * .27, -r * .42, r * (.74 * snout_ + .14))], r * .025, 'nose', n=4) for q in (-1, 1)]
        eyes(s, (0, r * .14, r * .76), r * .78, r * .17, iris, coat, parent=name, every=4.4, sleepy=sleepy, name=name + 'Lid', tilt=12)
        if brow:
            [s.tube([(q * r * .22, r * .40, r * .84), (q * r * .42, r * .47, r * .76), (q * r * .60, r * .40, r * .64)], r * .045, brow, n=5, crease=80) for q in (-1, 1)]
        for k, q in enumerate((-1, 1)):
            if ears == 'none':
                break
            e = s.joint(name + 'Ear%d' % k, (q * r * .62, r * .62, -r * .05), name); s.move(e, 4.9 + k * 1.7, .5, rz=[0, q * -14, q * 6, q * -9, 0]); I = inner or muzzle; g = r * ear
            with s.at((q * r * .62, r * .62, -r * .05), bone=e):
                if ears == 'round':
                    ball(s, (q * g * .12, g * .22, 0), (g * .36, g * .38, g * .18), coat, n=12, k=6); ball(s, (q * g * .12, g * .20, g * .11), (g * .22, g * .24, g * .11), I, n=10, k=5)
                elif ears == 'point':
                    s.tube([(0, -g * .12, 0), (q * g * .10, g * .34, 0), (q * g * .16, g * .80, -g * .03)], [g * .36, g * .27, g * .03], coat, n=8, flat=(1, .45), crease=70); s.tube([(q * g * .01, g * .0, g * .13), (q * g * .10, g * .32, g * .10), (q * g * .15, g * .64, g * .02)], [g * .20, g * .15, g * .02], I, n=6, flat=(1, .3), crease=70)
                elif ears == 'long':
                    s.tube([(-q * g * .16, -g * .1, 0), (-q * g * .10, g * .55, 0), (q * g * .06, g * 1.15, -g * .06), (q * g * .16, g * 1.45, -g * .10)], [g * .18, g * .24, g * .22, g * .05], coat, n=8, flat=(1, .45), crease=70); s.tube([(-q * g * .14, g * .15, g * .07), (-q * g * .06, g * .7, g * .085), (q * g * .10, g * 1.25, g * .0)], [g * .09, g * .14, g * .05], I, n=6, flat=(1, .35), crease=70)
                elif ears == 'flop':
                    s.tube([(0, 0, 0), (q * g * .34, -g * .02, 0), (q * g * .52, -g * .42, g * .06), (q * g * .46, -g * .80, g * .08)], [g * .20, g * .26, g * .30, g * .12], coat, n=8, flat=(1, .4), crease=70)
                elif ears == 'tuft':
                    [blade(s, (q * d * g, 0, 0), (q * (g * .30 + d * g), g * (.62 - .3 * d), -g * .08), g * .26, coat, .12, n=3) for d in (0, .16, -.14)]
    return h


def feet(s, w, z, r, coat, pad_='nose', y=0.0, turn=14, parent=None):
    """Two soles, side by side, that wiggle."""
    for k, q in enumerate((-1, 1)):
        t = s.joint('Foot%d' % k, (q * w / 2, y + r * .3, z - r), parent); s.move(t, 5.2 + k * 1.3, 1.3, rz=[0, q * -10, q * 7, q * -5, 0])
        with s.at((q * w / 2, y + r * .92, z), (-10, q * turn, 0), bone=t):
            ball(s, (0, 0, 0), (r * .86, r, r * .74), coat, n=13, k=7); ball(s, (0, -r * .16, r * .54), (r * .46, r * .40, r * .24), pad_, n=9, k=5); [ball(s, (d * r, (.46 - abs(d) * .3) * r, r * .56), (r * .15, r * .17, r * .15), pad_, n=6, k=4) for d in (-.42, 0, .42)]


def fronds(s, at, n, L, w, mat, joint=None, parent=None, droop=.55, seed=0, every=5.2, lean_=None):
    """A palm's or a fern's: long leaves that go up and arch right over."""
    r = np.random.default_rng(seed); at = np.array(at, float); js = []
    if joint:
        for k in range(3):
            a = k * TAU / 3; j = s.joint(joint + str(k), at, parent); s.move(j, every * (1 + .11 * k), None, k * 1.9, rx=[0, 5 * math.cos(a), 0, -4], rz=[3, 0, -5 * math.sin(a), 0]); js.append(j)
            if lean_:
                s.lean(j, 2.6, lean_)
    for k in range(n):
        a = k * 2.39996 + r.uniform(-.15, .15); l = L * r.uniform(.8, 1.1); d = np.array([math.sin(a), 0, math.cos(a)]); up = .72 - .30 * ((k * .618) % 1); P = [at, at + d * l * .30 + [0, l * up * .72, 0], at + d * l * .66 + [0, l * up * .86, 0], at + d * l * .98 + [0, l * (up - droop) * .8, 0]]; path = bend(P, 6); x = np.cross(d, [0, 1, 0]); V, F, S = [], [], []
        for i, p in enumerate(path):
            t = i / 6; q = w * (.18 + .82 * math.sin(math.pi * min(1, .08 + .92 * t) ** .8)) * .5 if i < 6 else 0; V += [p - x * q + [0, q * .28, 0], p, p + x * q + [0, q * .28, 0]]
        for i in range(6):
            for c in (0, 1):
                f = (i * 3 + c, i * 3 + c + 1, i * 3 + c + 4, i * 3 + c + 3); g = [(c / 2, i / 6), ((c + 1) / 2, i / 6), ((c + 1) / 2, (i + 1) / 6), (c / 2, (i + 1) / 6)]; F += [f, f[::-1]]; S += [g, g[::-1]]
        s.mesh(np.array(V), F, mat, st=S, bone=js[k % 3] if js else None, orient=False, crease=60)


BOTTLES = dict(round=[(.55, 0), (.86, .06), (1.0, .24), (.92, .46), (.50, .60), (.30, .66), (.28, .90), (.40, .92), (.40, 1.0)], cone=[(.96, 0), (1.0, .05), (.72, .34), (.32, .62), (.28, .90), (.40, .92), (.40, 1.0)], tall=[(.80, 0), (.86, .04), (.86, .58), (.50, .72), (.36, .78), (.36, .93), (.48, .95), (.48, 1.0)], jar=[(.88, 0), (1.0, .06), (1.0, .74), (.84, .84), (.80, .92), (.90, .94), (.90, 1.0)], drop=[(.30, 0), (.66, .08), (1.0, .34), (.80, .58), (.36, .74), (.26, .80), (.26, .92), (.40, .94), (.40, 1.0)])


def bottle(s, at, kind, r, h, mat, cork='palet', bone=None, n=10):
    with s.at(at, bone=bone):
        turned(s, [(q * r, y * h) for q, y in BOTTLES[kind]], mat, n=n); q = BOTTLES[kind][-1][0] * r * .72; cork and turned(s, [(q, h * .97), (q * 1.05, h * 1.06), (q * .8, h * 1.08)], cork, n=8)


def hat(s, at, r, h, mat, band='gold', bend_=.25, bone=None, tilt=(0, 0, 0), brim=1.0):
    """A wizard's hat, its tip bent over."""
    with s.at(at, tilt, bone=bone):
        s.rings([s.ring((0, y, 0), r * q, r * q, 18) for q, y in ((.50, .004), (1.0 * brim, .0), (1.03 * brim, .010), (.98 * brim, .018), (.54, .024))], mat, cap0=False, cap1=False, crease=70); P = [(0, .01, 0), (0, h * .35, 0), (bend_ * h * .12, h * .66, 0), (bend_ * h * .75, h * .90, bend_ * h * .1), (bend_ * h * 1.35, h * .86, bend_ * h * .2)]; s.tube(bend(P, 8), [(0, r * .56), (.35, r * .37), (.7, r * .17), (1, r * .03)], mat, n=12, crease=80); s.belt((0, h * .09, 0), r * .52, r * .52, h * .10, .008, band, n=14)


def wing(s, at, L, w, mat, tip='white', side=1, n=5, bone=None, rot=(0, 0, 0), droop=.25):
    """A folded wing: a fan of feathers from one shoulder, out to one side."""
    with s.at(at, rot, bone=bone):
        for k in range(n):
            a = math.radians(-18 + 86 * k / (n - 1)); l = L * (1 - .34 * k / (n - 1)); d = np.array([side * math.cos(a), -math.sin(a) * .9, -.10 * k / n]); blade(s, (0, 0, .012 * k), d * l + [0, -droop * l * .3, .012 * k], w, mat if k % 2 == 0 else tip, .10, n=3)


def fish_(s, at, L, mat, fin='accent', bone=None, yaw=0):
    with s.at(at, (0, yaw, 0), bone=bone):
        ball(s, (0, 0, .06 * L), (L * .16, L * .23, L * .42), mat, n=12, k=8); s.mesh([(0, 0, -.30 * L), (0, .22 * L, -.56 * L), (0, 0, -.46 * L), (0, -.20 * L, -.56 * L)], [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], fin, orient=False); s.mesh([(0, .20 * L, .10 * L), (0, .36 * L, -.10 * L), (0, .14 * L, -.18 * L)], [(0, 1, 2), (2, 1, 0)], fin, orient=False); [ball(s, (q * L * .125, .05 * L, .27 * L), L * .045, 'eyew', n=7, k=4) for q in (-1, 1)]; [ball(s, (q * L * .150, .05 * L, .285 * L), L * .026, 'ink', n=6, k=4) for q in (-1, 1)]


def hung(s, y, top, mat='brass', link=.07, r=.010, plate=True, name='Hang', by=4, every=5.0, at=(0, 0)):
    """What a hanging thing hangs by: a plate on the ceiling (top), a chain down to y; returns the joint it all swings from."""
    if plate:
        s.lathe([(.035, top - .05), (.075, top - .035), (.105, top - .012), (.105, top)], mat, n=14)
    j = s.joint(name, (at[0], top - .03, at[1])); s.move(j, every, None, rz=[0, by, 0, -by], rx=[by * .6, 0, -by * .6, 0])
    with s.at((0, 0, 0), bone=j):
        chain(s, (at[0], top - .02, at[1]), (at[0], y, at[1]), mat, r, link)
    return j


def bird(s, at, r, coat, belly='white', beak='beak', quill=None, name='Bird', parent=None, face=0, crest=None, iris='#e8b030', long_=1.0, hooked=False, bone=None, tail=1.0):
    """A perching bird, at = where its feet are: it looks round at whoever comes, ruffles itself and flicks its tail."""
    with s.at(at, (0, face, 0), bone=bone):
        q_ = quill or coat; b = s.joint(name, (0, 0, 0), parent); s.move(b, 5.3, 1.2, tall=[1, 1.07, .95, 1.05, 1], rz=[0, 3, -4, 2, 0])
        for q in (-1, 1):
            s.tube([(q * r * .30, -.004, r * .02), (q * r * .30, r * .58, 0)], r * .075, beak, n=5, bone=b); [s.tube([(q * r * .30, r * .05, 0), (q * r * .30 + math.sin(a) * r * .30, 0, math.cos(a) * r * .34)], [r * .065, r * .03], beak, n=4, bone=b) for a in (-.5, 0, .5, math.pi)]
        with s.at((0, 0, 0), bone=b):
            ball(s, (0, r * 1.10, 0), (r * .76, r * .90, r * .88), coat, n=14, k=8); ball(s, (0, r * 1.0, r * .24), (r * .60, r * .74, r * .70), belly, n=12, k=7)
        t = s.joint(name + 'Tail', (0, r * .95, -r * .66), name); s.move(t, 3.4, .5, rx=[0, -16, 8, -6, 0]); [blade(s, (x * r * .5, r * 1.02, -r * .55), (x * r * 1.5, r * (.50 - .2 * (x == 0)), -r * (1.55 + .3 * (x == 0)) * tail), r * .42, q_, .05, t, n=3) for x in (-.34, 0, .34)]
        for k, q in enumerate((-1, 1)):
            w = s.joint(name + 'Wing%d' % k, (q * r * .60, r * 1.52, r * .1), name); s.move(w, 6.1 + k * .8, .7, rz=[0, q * 16, q * -2, q * 11, 0]); ball(s, (q * r * .64, r * 1.28, r * .02), (r * .22, r * .40, r * .52), coat, n=10, k=6, bone=w); [blade(s, (q * r * .70, r * (1.38 - .16 * m), r * (.20 - .10 * m)), (q * r * .66, r * (.86 - .14 * m), -r * (.72 + .22 * m)), r * .40, q_, .04, w, n=3) for m in range(3)]
        h = s.joint(name + 'Head', (0, r * 1.72 * long_, r * .12), name); s.look(h, 4.5, 60, 22); s.move(h, 4.1, None, ry=[0, 22, 20, -18, -20, 0], rx=[0, 6, 0, 3, 8, 0])
        long_ > 1.05 and s.tube([(0, r * 1.5, r * .1), (0, r * 1.75 * long_, r * .14)], [r * .5, r * .42], coat, n=10, bone=h)
        with s.at((0, r * 2.02 * long_, r * .16), bone=h):
            ball(s, (0, 0, 0), (r * .58, r * .56, r * .58), coat, n=14, k=8); s.tube(bend([(0, -r * .02, r * .44), (0, -r * .02, r * .74), (0, -r * (.34 if hooked else .10), r * (.88 if hooked else 1.04))], 4), [(0, r * .22), (.6, r * .13), (1, r * .03)], beak, n=7, crease=70)
            for q in (-1, 1):
                ball(s, (q * r * .34, r * .12, r * .38), r * .17, 'eyew', n=8, k=5); s.paint('iris' + iris[1:], 'glaze', C(iris)); ball(s, (q * r * .37, r * .13, r * .47), r * .115, 'iris' + iris[1:], n=7, k=5); ball(s, (q * r * .385, r * .135, r * .54), r * .06, 'ink', n=6, k=4)
            crest and [blade(s, (0, r * .42, r * (.10 - .14 * m)), (0, r * (.98 - .12 * m), -r * (.10 + .34 * m)), r * .26, crest, .06, n=3) for m in range(3)]
    return b


def sweets(s, mat, cols, size=.05, top=None, seed=0):
    """What's in a jar, seen through its side: painted balls, packed like bricks, up to a height."""
    def on(T, names):
        if mat not in names:
            return
        m = T.mat == names.index(mat)
        m = m & (T.P[:, 1] < top) if top is not None else m
        if not m.any():
            return
        P, N = T.P[m], T.N[m]; r = np.hypot(P[:, 0] - P[:, 0].mean(), P[:, 2] - P[:, 2].mean()); a = np.arctan2(N[:, 0], N[:, 2]); u = a * max(.02, float(np.median(r))) / size; v = P[:, 1] / (size * .86); row = np.floor(v); u = u + .5 * (row % 2); c = np.floor(u); d = np.hypot(u - c - .5, v - row - .5) * 2; k = ((c * 7 + row * 13 + seed) * 2654435761 % 4294967296 / 4294967296 * len(cols)).astype(int) % len(cols); T.rgb[m] = P_.ramp(pick(cols, k), np.where(d > 1.02, -.62, .22 - d * .42 + (np.hypot(u - c - .36, v - row - .66) < .16) * .7))
    s.decal(on)
