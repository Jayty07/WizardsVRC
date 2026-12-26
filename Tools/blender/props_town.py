"""The towns' buildings, in pieces the game puts together a map cell at a time (WizardsVRCSceneBuilder.Houses.cs):

    <Style>_G<k>   a cell's ground floor on one side: 8 m wide, 4 m tall, its wall on z = 0 facing +Z, its foot at y 0
    <Style>_U<k>   the floor above: 8 m wide, 3.5 m tall
    <Style>_B, _C  a plain ground floor and upper floor, for sides nobody walks past
    <Style>_R<k>   the roof over one 8 x 8 m cell, its eaves at y 0, its ridge along z (so its gables face +-Z)

Walls, roofs, trim and footings wear the street's own tiling materials (@Wall, @Roof, @Trim, @Stone); windows, doors and small
things are painted. The Glass slot is the street's window light, Paint its accent, Neon the undercity's signs.
"""
import math

import numpy as np

from props import prop
from props_green import card, rnd
from people import dk, lt
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec

T = 'Town'
G, U = 4.0, 3.5


def mats(s, wood=C(.46, .31, .20)):
    for n in ('Wall', 'Trim', 'Roof', 'Stone'):
        s.paint(n.lower(), 'tile', C(1, 1, 1), slot='@' + n)
    s.paint('glass', 'glow', C(1, 1, 1), slot='Glass', cool=C(.72, .66, .70)); s.paint('door', 'wood', wood, grain='y', planks=5); s.paint('wood', 'wood', wood, grain='x'); s.paint('dark', 'plain', C(.10, .08, .11)); s.paint('iron', 'metal', C(.30, .30, .36)); s.paint('brass', 'metal', C(.90, .66, .26))
    s.paint('paint', 'plain', C(.96, .96, .96), slot='Paint', brush=.25); s.paint('neon', 'glow', C(1, 1, 1), slot='Neon'); s.paint('board', 'wood', C(.88, .76, .55), grain='x', planks=3); s.paint('ember', 'glow', C(1, .5, .15), hot=C(1, .95, .6)); s.paint('cloth', 'cloth', C(.94, .90, .78), folds=3, slot='Paint'); s.paint('cream', 'cloth', C(.95, .90, .76), folds=3)
    s.step = 2.7


def quad(s, a, b, c, d, mat):
    """One face, a b c d going round as you look at it from outside."""
    s.mesh(np.array([a, b, c, d], float), [(0, 1, 2, 3)], mat, orient=False)


def panel(s, x0, x1, y0, y1, z=0.0, mat='wall'):
    """A piece of wall facing +Z."""
    quad(s, (x0, y0, z), (x0, y1, z), (x1, y1, z), (x1, y0, z), mat) if False else quad(s, (x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z), mat)


def beam(s, a, b, w, d, mat='trim', z=0.0, ends=True):
    """A timber lying on the wall from a to b (x, y), w wide, standing d out of it: only the faces you can see."""
    a, b = np.array(a, float), np.array(b, float); t = b - a; L = np.linalg.norm(t); t /= L; n = np.array([-t[1], t[0]]) * w / 2
    P = lambda p, q, zz: (p[0] + n[0] * q, p[1] + n[1] * q, zz)
    e = d * .72
    v = [P(a, -1, z), P(a, -.82, z + d), P(a, .82, z + d), P(a, 1, z), P(b, -1, z), P(b, -.82, z + d), P(b, .82, z + d), P(b, 1, z)]
    f = [(1, 5, 6, 2), (0, 4, 5, 1), (2, 6, 7, 3)]
    if ends:
        f += [(0, 1, 2, 3), (4, 7, 6, 5)]
    v = np.array(v); want = np.array([0, 0, 1.0]); q = f[0]
    if np.dot(np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]]), want) < 0:
        f = [k[::-1] for k in f]
    s.mesh(v, f, mat, orient=False)


def block(s, c, size, mat, rot=(0, 0, 0), taper=(1, 1), rough=.0):
    s.box(c, size, mat, rot=rot, taper=taper, bevel=rough)


def panes(s, x, y, w, h, z=.05, nx=2, ny=3, top='flat', mat='glass', lead=.05):
    """A lit window: its leaded panes painted on, its outline flat, round, pointed or a porthole."""
    if top == 'round':
        out = [(-w / 2, 0), (w / 2, 0)] + [(w / 2 * math.cos(a), h - w / 2 + w / 2 * math.sin(a)) for a in np.linspace(0, math.pi, 7)]
    elif top == 'point':
        out = [(-w / 2, 0), (w / 2, 0), (w / 2, h * .62), (w * .30, h * .86), (0, h), (-w * .30, h * .86), (-w / 2, h * .62)]
    elif top == 'port':
        out = [(w / 2 * math.cos(a), h / 2 + h / 2 * math.sin(a)) for a in np.linspace(0, math.tau, 11)[:-1]]
    else:
        out = [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
    p = np.array([(x + a, y + b, z) for a, b in out]); f = tuple(range(len(p)))
    if np.cross(p[1] - p[0], p[2] - p[0])[2] < 0:
        f = f[::-1]
    s.mesh(p, [f], mat, orient=False, detail=1.7)

    def leading(t, names):
        m = (t.mat == names.index(mat)) & (np.abs(t.P[:, 0] - x) < w / 2 + .01) & (t.P[:, 1] > y - .01) & (t.P[:, 1] < y + h + .01) & (np.abs(t.P[:, 2] - z) < .02)
        u, v = (t.P[:, 0] - x + w / 2) / w * nx, (t.P[:, 1] - y) / h * ny
        on = m & ((np.abs(u - np.round(u)) * w / nx < lead / 2) | (np.abs(v - np.round(v)) * h / ny < lead / 2))
        t.rgb[on] = C(.20, .14, .13); t.glow[on] = 0
        t.rgb[m & ~on] *= (.80 + .20 * ((np.floor(u) + np.floor(v)) % 2))[m & ~on][:, None]
    s.decal(leading)


def window(s, x, y, w=1.15, h=1.45, style='box', shutters=True, nx=2, ny=3, top='flat', z=0.0, trim='trim'):
    panes(s, x, y, w, h, z + .05, nx, ny, top)
    b = .13
    if top == 'round':
        pts = [(x + (w / 2 + b / 2) * math.cos(a), y + h - w / 2 + (w / 2 + b / 2) * math.sin(a)) for a in np.linspace(0, math.pi, 6)]
        for p, q in zip(pts[:-1], pts[1:]):
            beam(s, p, q, b, .13, trim, z, ends=False)
        for k in (-1, 1):
            beam(s, (x + k * (w / 2 + b / 2), y), (x + k * (w / 2 + b / 2), y + h - w / 2), b, .13, trim, z)
    elif top == 'point':
        for k in (-1, 1):
            beam(s, (x + k * (w / 2 + b / 2), y), (x + k * (w / 2 + b / 2), y + h * .62), b, .13, trim, z); beam(s, (x + k * (w / 2 + b / 2), y + h * .60), (x + k * (w * .30 + b / 2), y + h * .87), b, .13, trim, z); beam(s, (x + k * (w * .30 + b / 2), y + h * .85), (x, y + h + b * .6), b, .13, trim, z)
    else:
        for k in (-1, 1):
            beam(s, (x + k * (w / 2 + b / 2), y), (x + k * (w / 2 + b / 2), y + h), b, .13, trim, z)
        beam(s, (x - w / 2 - b * 1.5, y + h + b * .5), (x + w / 2 + b * 1.5, y + h + b * .5 + .05), b * 1.3, .20, trim, z)
    block(s, (x, y - .06, z + .13), (w + .42, .12, .26), trim)
    if shutters:
        for k in (-1, 1):
            quad(s, *[(x + k * (w / 2 + b + (.05 if e == 0 else .52)), yy, z + (.05 if e == 0 else .17)) for e, yy in (((1, y), (0, y), (0, y + h), (1, y + h)) if k > 0 else ((0, y), (1, y), (1, y + h), (0, y + h)))], 'paint')


def doorway(s, x, w=1.35, h=2.5, z=0.0, arch=True, lamp=True, mat='door'):
    """A plank door in a heavy frame, a step in front."""
    out = [(-w / 2, 0), (w / 2, 0), (w / 2, h * .80), (w * .28, h * .96), (0, h), (-w * .28, h * .96), (-w / 2, h * .80)] if arch else [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)]
    p = np.array([(x + a, .12 + b, z + .06) for a, b in out]); s.mesh(p, [tuple(range(len(p)))], mat, orient=False, detail=1.5) if np.cross(p[1] - p[0], p[2] - p[0])[2] > 0 else s.mesh(p, [tuple(range(len(p)))[::-1]], mat, orient=False, detail=1.5)
    for k in (-1, 1):
        beam(s, (x + k * (w / 2 + .10), 0), (x + k * (w / 2 + .10), .12 + h * (.82 if arch else 1)), .24, .20, 'trim', z)
        if arch:
            beam(s, (x + k * (w / 2 + .12), .12 + h * .78), (x - k * .06, .12 + h + .12), .24, .20, 'trim', z)
    if not arch:
        beam(s, (x - w / 2 - .3, h + .24), (x + w / 2 + .3, h + .28), .26, .24, 'trim', z)
    s.blob((x + w * .30, 1.22, z + .12), (.06, .06, .05), 'brass', n=6, k=3)
    for y in (.75, 1.85):
        quad(s, (x + w * .12, y, z + .075), (x - w * .46, y, z + .075), (x - w * .46, y + .10, z + .075), (x + w * .12, y + .10, z + .075), 'iron')
    block(s, (x, .06, z + .34), (w + .7, .12, .62), 'stone')


def footing(s, h=.55, d=.14, x0=-4, x1=4, mat='stone'):
    beam(s, (x0, h / 2), (x1, h / 2), h, d, mat, ends=False)


def hang_sign(s, x, y, kind=0):
    """A shop's sign on an iron arm."""
    s.tube([(x, y, 0), (x, y + .05, .55), (x, y, 1.05)], [.03, .025, .02], 'iron', n=4); s.tube([(x, y - .34, .0), (x, y - .02, .55)], .018, 'iron', n=3)
    out = [[(-.42, 0), (.42, 0), (.36, -.52), (0, -.68), (-.36, -.52)], [(.38 * math.sin(a), -.38 + .38 * math.cos(a)) for a in np.linspace(0, math.tau, 9)[:-1]], [(-.40, -.06), (.40, 0), (.40, -.56), (-.40, -.62)]][kind % 3]
    with s.at((x, y - .10, .62), (0, 90, 0)):
        s.slab(out, .07, 'board'); s.slab([(a * .55, -.32 + (b + .32) * .55) for a, b in out], .09, 'paint')


# ------------------------------------------------------------------ roofs
def gable(s, pitch=4.2, over=.55, sag=.22, flare=0.0, end=.50, half=4.0, thick=.16, wall=True, ridge=True, mat='roof', along=4, clip=0.0, skew=0.0):
    """Two slopes with a sagging, slightly skewed ridge along z, and the gable walls under it. flare: the eaves kick out like a bell."""
    def P(u, v, side):          # u along z -1..1, v 0 ridge .. 1 eave
        z = u * (4 + end)
        y = pitch - sag * (1 - u * u) - clip * max(0, abs(u) - .55) / .45 * pitch
        x = skew * math.sin(u * 2.2)
        yy = lerp(y, -.30, v) - flare * pitch * math.sin(v * math.pi) * .30
        xx = lerp(x, side * (half + over), v)
        return vec(xx, yy, z)
    vs = (0, .55, 1.0) if flare else (0, 1.0)
    for side in (-1, 1):
        for a, b in zip(vs[:-1], vs[1:]):
            for k in range(along):
                u0, u1 = -1 + 2 * k / along, -1 + 2 * (k + 1) / along
                q = [P(u0, a, side), P(u0, b, side), P(u1, b, side), P(u1, a, side)]
                quad(s, *(q if side < 0 else q[::-1]), mat); quad(s, *[p - [0, thick, 0] for p in (q[::-1] if side < 0 else q)], 'trim')      # (and its underside)
        for k in range(along):          # the eave's thick edge
            u0, u1 = -1 + 2 * k / along, -1 + 2 * (k + 1) / along
            a, b = P(u0, 1, side), P(u1, 1, side); dn = vec(-side * .12, -thick * 1.3, 0)
            q = [a, a + dn, b + dn, b]
            quad(s, *(q if side < 0 else q[::-1]), mat)
        for u in (-1, 1):               # bargeboards up the gable ends
            for a, b in zip(vs[:-1], vs[1:]):
                p, q = P(u, a, side), P(u, b, side); dn = vec(0, -.34, 0); out = vec(0, .05, 0)
                f = [p + out, q + out, q + dn, p + dn]
                quad(s, *(f if side * u > 0 else f[::-1]), 'trim')
    if ridge:
        s.tube([P(-1.02, 0, 1) + [0, .05, 0]] + [P(-1 + 2 * k / along, 0, 1) + [0, .05, 0] for k in range(1, along)] + [P(1.02, 0, 1) + [0, .05, 0]], .16, mat, n=5)
    if wall:
        for u in (-1, 1):
            top = pitch * (1 - (clip if clip else 0) * .9) - .15
            q = [(-half * 1.0, -.02, u * 4.0), (half * 1.0, -.02, u * 4.0), (.25, top, u * 4.0), (-.25, top, u * 4.0)]
            quad(s, *(q if u > 0 else q[::-1]), 'wall')
    return P


def on_gable(s, u):
    """Things on a gable's face: in that face's own frame (x across, y up, z out)."""
    return s.at((0, 0, 4.0 * u), (0, 0 if u > 0 else 180, 0))


def dormer(s, x, z, y, w=1.7, h=1.5, d=2.0, style='gable'):
    """A window standing out of the slope on side sign(x), looking out along x."""
    k = 1 if x > 0 else -1
    with s.at((x, y, z), (0, 90 * k, 0)):
        panel(s, -w / 2, w / 2, 0, h, 0); panes(s, 0, .28, w * .56, h * .72, .05, 2, 2)
        for q in (-1, 1):
            quad(s, *(((q * w / 2, 0, 0), (q * w / 2, 0, -d), (q * w / 2, h, -d), (q * w / 2, h, 0)) if q < 0 else ((q * w / 2, 0, -d), (q * w / 2, 0, 0), (q * w / 2, h, 0), (q * w / 2, h, -d)))[::-1], 'wall'); beam(s, (q * w * .42, 0), (q * w * .42, h), .16, .10)
        r = .85
        for q in (-1, 1):
            f = [(0, h + r, .30), (q * (w / 2 + .28), h - .12, .30), (q * (w / 2 + .28), h - .12, -d), (0, h + r, -d - 1.0)]
            quad(s, *(f if q < 0 else f[::-1]), 'roof'); beam(s, (q * (w / 2 + .25), h - .16), (0, h + r - .08), .18, .10, 'trim', .22)
        quad(s, (-w / 2, h, 0), (w / 2, h, 0), (.08, h + r - .15, 0), (-.08, h + r - .15, 0), 'wall')


def stack(s, x, z, y0, y1, w=.85, pots=2, lean=.05, mat='stone'):
    """A leaning chimney with a corbelled cap and pots."""
    s.rings([[(x + lean * (y - y0) + a * k, y, z + b * k) for a, b in ((-w / 2, -w / 2), (w / 2, -w / 2), (w / 2, w / 2), (-w / 2, w / 2))] for y, k in ((y0, 1.08), (lerp(y0, y1, .5), .96), (y1 - .45, .92), (y1 - .40, 1.18), (y1 - .12, 1.18), (y1 - .08, .9), (y1, .9))], mat, cap0=False)
    for k in range(pots):
        px = x + lean * (y1 - y0) + (k - (pots - 1) / 2) * w * .46
        with s.at((px, y1, z)):
            s.lathe([(.13, 0), (.11, .30), (.15, .34), (.13, .46)], 'brass' if False else 'board', n=7, cap1='dark')


def vane(s, p, kind=0):
    """A weathervane: 0 a cockerel, 1 a fish, 2 a moon."""
    p = np.array(p, float)
    s.tube([p, p + [0, 1.35, 0]], [.035, .018], 'iron', n=4); s.tube([p + [-.42, .62, 0], p + [.42, .62, 0]], .016, 'iron', n=3); s.blob(p + [0, .30, 0], .10, 'brass', n=7, k=4)
    out = [[(-.40, .0), (-.10, -.06), (.16, -.04), (.30, .16), (.42, .14), (.34, .26), (.22, .30), (.10, .12), (-.12, .12), (-.30, .34), (-.46, .20)], [(-.45, .18), (-.28, .04), (.10, -.06), (.42, .04), (.10, .16), (-.28, .06), (-.45, -.10)],
           [(.30 * math.sin(a), .10 + .30 * math.cos(a)) for a in np.linspace(.5, 5.8, 9)] + [(.12 + .20 * math.sin(a), .10 + .20 * math.cos(a)) for a in np.linspace(5.2, 1.1, 6)]][kind]
    s.slab(out, .03, 'brass', c=p + [0, 1.02, 0])


def finial(s, p, h=.8, mat='trim'):
    p = np.array(p, float)
    s.tube([p, p + [0, h * .30, 0], p + [0, h * .42, 0], p + [0, h * .60, 0], p + [0, h, 0]], [.09, .07, .13, .07, .01], mat, n=5)


# ================================================================== Timber: Lantern Row's half-timbered townhouses
def frame(s, h, posts=(-4, 0, 4), braces=True, sill=True):
    for x in posts:
        beam(s, (x, 0), (x + .03, h), .30 if abs(x) == 4 else .24, .13)
    beam(s, (-4, h - .13), (4, h - .11), .28, .18, ends=False)
    if sill:
        beam(s, (-4, .12), (4, .14), .24, .15, ends=False)
    if braces:
        for a, b in (((-3.9, .25), (-2.9, h - .3)), ((3.9, .25), (2.9, h - .3))):
            beam(s, a, b, .19, .10)


@prop(T, 64, n=3)
def Timber_G(s, i):
    mats(s); panel(s, -4, 4, 0, G); footing(s); frame(s, G, (-4, 4), braces=False, sill=False)
    if i == 0:              # a door between two windows
        doorway(s, .3); window(s, -2.35, 1.15); window(s, 2.75, 1.15, w=1.0); hang_sign(s, 1.72, 3.1, 0) if False else beam(s, (-1.1, 0), (-1.1, G), .22, .12)
    elif i == 1:            # a shop: a bowed window full of light, its own door
        with s.at((-1.35, .75, 0)):
            P = [(-1.75, 0), (-1.15, .55), (1.15, .55), (1.75, 0)]
            for (a, za), (b, zb) in zip(P[:-1], P[1:]):
                quad(s, (b, -.75, zb), (a, -.75, za), (a, 0, za), (b, 0, zb), 'wall'); quad(s, (b, 0, zb), (a, 0, za), (a, 1.75, za), (b, 1.75, zb), 'glass'); quad(s, (b, 1.75, zb), (a, 1.75, za), (a * .55, 2.35, .0), (b * .55, 2.35, .0), 'roof')
            for x, z in P:
                s.tube([(x, -.05, z), (x, 1.80, z)], .06, 'trim', n=4)
            s.slab([(-1.85, -.05), (-1.2, -.68), (1.2, -.68), (1.85, -.05)], .10, 'trim', c=(0, 0, 0), rot=(90, 0, 0)); s.slab([(-1.85, -.05), (-1.2, -.68), (1.2, -.68), (1.85, -.05)], .10, 'trim', c=(0, 1.78, 0), rot=(90, 0, 0))

            def bars(t, names):
                m = (t.mat == names.index('glass')) & (t.P[:, 0] < .6); u = (t.P[:, 0] + 1.35) / .42; v = (t.P[:, 1] - .75) / .58
                on = m & ((np.abs(u - np.round(u)) < .09) | (np.abs(v - np.round(v)) < .07)); t.rgb[on] = C(.2, .14, .13); t.glow[on] = 0
            s.decal(bars)
        doorway(s, 1.75); hang_sign(s, .72, 3.35, 1)
    else:                   # an arch through to a yard, and a window
        out = [(-1.2, 0), (1.2, 0), (1.2, 1.9), (.85, 2.6), (0, 2.95), (-.85, 2.6), (-1.2, 1.9)]; p = np.array([(-1.7 + a, b, .04) for a, b in out]); s.mesh(p, [tuple(range(len(p)))], 'dark', orient=False)
        for k in range(6):
            a, b = out[(k + 1) % 7], out[(k + 2) % 7]; beam(s, (-1.7 + a[0], a[1]), (-1.7 + b[0], b[1]), .34, .22, 'stone')
        for x in (-2.35, -1.7, -1.05):
            beam(s, (x, 0), (x, 2.35), .08, .06, 'trim', .05)
        window(s, 1.9, 1.2, w=1.5, nx=3)


@prop(T, 64, n=3)
def Timber_U(s, i):
    mats(s); panel(s, -4, 4, 0, U); frame(s, U, (-4, 4) if i == 2 else (-4, 0, 4))
    if i == 0:
        window(s, -1.55, .95); window(s, 1.55, .95)
    elif i == 1:            # an oriel on brackets
        window(s, 2.15, .95, w=1.0); beam(s, (-.5, .3), (.5, U - .3), .16, .10)
        with s.at((-1.9, .55, 0)):
            for a, b in (((-.95, 0), (-.65, .62)), ((-.65, .62), (.65, .62)), ((.65, .62), (.95, 0))):
                quad(s, (b[0], -.0, b[1]), (a[0], .0, a[1]), (a[0], .55, a[1]), (b[0], .55, b[1]), 'wall'); quad(s, (b[0], .55, b[1]), (a[0], .55, a[1]), (a[0], 1.95, a[1]), (b[0], 1.95, b[1]), 'glass'); quad(s, (b[0] * 1.15, 1.92, b[1] * 1.2), (a[0] * 1.15, 1.92, a[1] * 1.2), (0, 2.95, .02), (0, 2.95, .02), 'roof') if False else s.mesh(np.array([(b[0] * 1.15, 1.92, b[1] * 1.2), (a[0] * 1.15, 1.92, a[1] * 1.2), (0, 2.85, .02)]), [(0, 1, 2)], 'roof', orient=False)
                quad(s, (a[0], 0, a[1]), (b[0], 0, b[1]), (b[0] * .3, -.75, 0), (a[0] * .3, -.75, 0), 'trim')
            for x, z in ((-.95, 0), (-.65, .62), (.65, .62), (.95, 0)):
                s.tube([(x, 0, z), (x, 1.95, z)], .055, 'trim', n=4)

            def bars(t, names):
                m = (t.mat == names.index('glass')) & (t.P[:, 0] < 0); u = (t.P[:, 0] + 1.9) / .43; v = (t.P[:, 1] - 1.1) / .47
                on = m & ((np.abs(u - np.round(u)) < .08) | (np.abs(v - np.round(v)) < .07)); t.rgb[on] = C(.2, .14, .13); t.glow[on] = 0
            s.decal(bars)
    else:                   # a gallery of small lights under herringbone braces
        for x in (-2.6, -.87, .87, 2.6):
            window(s, x, 1.25, w=.95, h=1.15, shutters=False, ny=2)
        for k in range(6):
            x = -3.6 + 1.2 * k; beam(s, (x, .28), (x + .6, 1.05), .13, .08); beam(s, (x + 1.2, .28), (x + .6, 1.05), .13, .08)


@prop(T, 32)
def Timber_B(s):
    mats(s); panel(s, -4, 4, 0, G); footing(s); frame(s, G, sill=False)


@prop(T, 32)
def Timber_C(s):
    mats(s); panel(s, -4, 4, 0, U); frame(s, U)


@prop(T, 64, n=3, ground=None)
def Timber_R(s, i):
    mats(s)
    if i == 0:
        gable(s, 4.6, sag=.35, skew=.15); dormer(s, 2.55, .2, .9)
    elif i == 1:
        gable(s, 5.4, sag=.25, skew=-.2, clip=.0); stack(s, -2.1, -1.6, .6, 5.9, lean=.04)
    else:
        gable(s, 4.4, sag=.30, clip=.42, skew=.1); vane(s, (0, 4.05, 0), 0); dormer(s, -2.6, .9, .7, w=1.4); dormer(s, 2.6, -.9, .7, w=1.4)
    for u in (-1, 1):
        with on_gable(s, u):
            for a, b in (((-3.2, .14), (3.2, .14)), ((0, .2), (0, 3.2)), ((-1.9, .2), (-1.1, 1.9)), ((1.9, .2), (1.1, 1.9)), ((-1.6, 1.9), (1.6, 1.9))):
                beam(s, a, b, .20, .10)
            if i != 2:
                panes(s, 0, 2.05, .8, .95, .12, 2, 2, 'round')


# ================================================================== Petal: Sunpetal's garden cottages, all curves
@prop(T, 64, n=3)
def Petal_G(s, i):
    mats(s, C(.62, .42, .26)); panel(s, -4, 4, 0, G); footing(s, .75, .20)
    for x in (-4, 4):
        s.tube([(x, 0, .02), (x + .05, G * .5, .10), (x, G, .02)], [.30, .24, .22], 'stone', n=6)
    if i == 0:
        doorway(s, 0, 1.5, 2.6); window(s, -2.5, 1.2, top='round', h=1.6); window(s, 2.5, 1.2, top='round', h=1.6)
        for k in range(7):  # a hood like a petal over the door
            pass
        s.sheet(lambda u, v: vec((u - .5) * 2.6 * (1 - .25 * v), 3.45 - .75 * (2 * u - 1) ** 2 - .10 * v, .95 * (1 - v)), 4, 1, .10, 'roof')
        for x in (-1.1, 1.1):
            s.tube(bend([(x, 2.35, .04), (x, 2.5, .5), (x, 2.75, .75)], 2), .06, 'trim', n=4)
    elif i == 1:
        window(s, -1.7, 1.15, w=2.2, h=1.7, nx=4, top='flat', shutters=False); window(s, 2.2, 1.2, top='round', h=1.6)
        s.tube(bend([(-3.4, .1, .20), (-3.55, 1.6, .22), (-2.6, 3.2, .20), (-.9, 3.6, .18), (.7, 3.3, .18)], 7), [.10, .09, .08, .07, .06, .05, .04, .01], 'door', n=5)
        for k in range(9):
            u = k / 8; p = curve([(0, (-3.5, 1.2, .3)), (.4, (-2.9, 3.0, .3)), (.7, (-1.2, 3.6, .3)), (1, (.6, 3.3, .3))], u); s.blob(p + [0, .05 * (-1) ** k, 0], (.30, .22, .16), 'paint', n=6, k=3)
    else:
        panes(s, 0, 1.3, 1.7, 1.7, .05, 4, 4, 'port'); s.ringtube((0, 2.15, .06), .95, .13, 'trim', n=14, k=5)
        for x in (-2.7, 2.7):
            window(s, x, 1.2, top='round', w=1.0, h=1.6, shutters=False)


@prop(T, 64, n=2)
def Petal_U(s, i):
    mats(s, C(.62, .42, .26)); panel(s, -4, 4, 0, U); beam(s, (-4, .12), (4, .12), .26, .16, ends=False)
    for x in (-4, 4):
        s.tube([(x, 0, .02), (x, U, .02)], .20, 'stone', n=5)
    if i == 0:
        window(s, -1.7, .85, top='round', h=1.7); window(s, 1.7, .85, top='round', h=1.7)
    else:                   # a balcony of bent wood
        window(s, 0, .55, top='round', w=1.7, h=2.2, nx=3, shutters=True)
        s.slab([(-1.6, 0), (1.6, 0), (1.25, -.85), (.5, -1.05), (-.5, -1.05), (-1.25, -.85)], .14, 'trim', c=(0, .38, 0), rot=(90, 0, 0))
        for k in range(9):
            a = math.pi * k / 8; x, z = 1.45 * math.cos(a), .98 * math.sin(a); s.tube([(x, .42, z), (x * 1.06, .78, z * 1.08), (x, 1.12, z)], .035, 'trim', n=3)
        s.tube([(1.5 * math.cos(math.pi * k / 8), 1.14, 1.0 * math.sin(math.pi * k / 8)) for k in range(9)], .06, 'trim', n=4)


@prop(T, 32)
def Petal_B(s):
    mats(s); panel(s, -4, 4, 0, G); footing(s, .75, .20)
    for x in (-4, 4):
        s.tube([(x, 0, .02), (x + .05, G * .5, .10), (x, G, .02)], [.30, .24, .22], 'stone', n=6)
    panes(s, 0, 1.6, .9, .9, .05, 2, 2, 'port'); s.ringtube((0, 2.05, .06), .50, .09, 'trim', n=10, k=4)


@prop(T, 32)
def Petal_C(s):
    mats(s); panel(s, -4, 4, 0, U); beam(s, (-4, .12), (4, .12), .26, .16, ends=False)
    for x in (-4, 4):
        s.tube([(x, 0, .02), (x, U, .02)], .20, 'stone', n=5)


@prop(T, 64, n=3, ground=None)
def Petal_R(s, i):
    """0 a deep swooping gable, 1 a bell of a roof like an upturned flower, 2 a snail's twist."""
    mats(s)
    if i == 0:
        gable(s, 4.4, over=.8, sag=.5, flare=.55, end=.7); stack(s, 2.0, 1.4, 1.0, 5.2, lean=-.06, pots=1)
        for u in (-1, 1):
            with on_gable(s, u):
                panes(s, 0, .9, 1.1, 1.5, .06, 2, 3, 'round'); s.ringtube((0, 1.85, .06), .60, .09, 'trim', n=10, k=4) if False else beam(s, (-1.2, .72), (1.2, .72), .16, .14)
        return
    n = 12
    sq = lambda r, y, tw=0.0, lob=0.0, cx=0.0: s.ring((cx, y, 0), r, r, n, power=lerp(6, 2, np.clip(y / 2.5, 0, 1)), tilt=(0, tw, 0), shape=lambda a, p: p * (1 + lob * math.cos(a * 6)))
    if i == 1:
        s.rings([sq(4.95, -.45, 0, .02), sq(4.70, -.15), sq(3.55, .75, 0, .03), sq(2.55, 1.8, 0, .04), sq(1.55, 3.3, 0, .03), sq(.70, 4.7), sq(.26, 5.4)], 'roof', cap0='trim'); s.lathe([(.26, 5.35), (.42, 5.5), (.30, 5.8), (.08, 6.0), (.05, 6.5), (0, 6.8)], 'paint', n=8)
        for k in range(4):
            a = k * math.pi / 2
            with s.at((2.75 * math.sin(a), 1.0, 2.75 * math.cos(a)), (0, math.degrees(a), 0)):
                panes(s, 0, 0, .85, 1.1, .32, 2, 2, 'round'); s.sheet(lambda u, v: vec((u - .5) * 1.5, 1.35 - .8 * (2 * u - 1) ** 2, .55 - 1.6 * v), 4, 1, .10, 'roof')
    else:
        P = [(0, -.42, 4.95), (0, .1, 4.5), (.1, .9, 3.4), (.35, 1.9, 2.5), (.8, 3.0, 1.7), (1.4, 4.0, 1.0), (1.9, 4.6, .5), (2.0, 5.2, .16)]
        s.rings([sq(r, y, 9 * k, .02, x) for k, (x, y, r) in enumerate(P)], 'roof', cap0='trim'); s.blob((2.0, 5.35, 0), .24, 'brass', n=7, k=4); stack(s, -2.3, -.9, .4, 4.2, lean=-.10, pots=1)


# ================================================================== Lodge: Thornhollow's stone and log lodges
@prop(T, 64, n=2)
def Lodge_G(s, i):
    mats(s); panel(s, -4, 4, 0, G)
    for x in (-4, 4):
        s.tube([(x, 0, .05), (x, G, .05)], [.34, .28], 'trim', n=6)
    for k in range(3 if i else 4):
        s.tube([(-4.3, G - .22 - .42 * k, .10), (4.3, G - .22 - .42 * k, .10)], .21, 'trim', n=6) if k < 2 else None
    if i == 0:
        doorway(s, 1.5, 1.6, 2.5); window(s, -1.7, 1.1, w=1.5, nx=3)
        for x in (.45, 2.6):
            s.tube(bend([(x, 0, .9), (x, 1.6, .95), (x + .1, 2.7, .9)], 3), .10, 'trim', n=5)
        s.sheet(lambda u, v: vec(-.0 + lerp(-.1, 3.1, u), 2.75 + .35 * v - .08 * math.sin(u * 3.1), 1.25 * (1 - v)), 3, 1, .10, 'roof')
    else:
        window(s, -2.0, 1.1); window(s, 2.0, 1.1); beam(s, (0, 0), (0, 3.1), .5, .24, 'stone'); s.slab([(-.45, .0), (.45, .0), (.30, .55), (0, .42), (-.30, .55)], .10, 'board', c=(0, 2.35, .30))      # a pair of antlers
        for q in (-1, 1):
            P = bend([(q * .12, 2.75, .34), (q * .50, 3.05, .42), (q * .72, 3.45, .36)], 3); s.tube(P, [.05, .045, .03, .004], 'board', n=4); s.spike(P[1], P[1] + [q * .02, .34, .06], .03, 'board', n=4)


@prop(T, 32)
def Lodge_U(s):
    mats(s); panel(s, -4, 4, 0, U, mat='trim') if False else panel(s, -4, 4, 0, U)
    for k in range(8):
        beam(s, (-4.2, .22 + .44 * k), (4.2, .22 + .44 * k), .44, .24, ends=False)
    window(s, -1.7, .9, z=.24); window(s, 1.7, .9, z=.24)


@prop(T, 32)
def Lodge_B(s):
    mats(s); panel(s, -4, 4, 0, G)
    for x in (-4, 4):
        s.tube([(x, 0, .05), (x, G, .05)], [.34, .28], 'trim', n=6)


@prop(T, 32)
def Lodge_C(s):
    mats(s); panel(s, -4, 4, 0, U)
    for k in range(8):
        beam(s, (-4.2, .22 + .44 * k), (4.2, .22 + .44 * k), .44, .24, ends=False)


@prop(T, 64, n=2, ground=None)
def Lodge_R(s, i):
    """A tall A of a roof, its rafters crossed like horns over the ridge."""
    mats(s); P = gable(s, 6.2 if i == 0 else 5.2, over=.9, sag=.25, end=.9, skew=.1 * (-1) ** i)
    h = 6.2 if i == 0 else 5.2
    for u in (-1, 1):
        for q in (-1, 1):
            s.tube([(q * 3.2, h * .32, u * 4.95), (-q * .55, h + .75, u * 5.0)], [.15, .11], 'trim', n=5); s.spike((-q * .55, h + .75, u * 5.0), (-q * 1.0, h + 1.35, u * 5.1), .11, 'trim', n=5, curl=(0, .1, 0))
        with on_gable(s, u):
            for k in range(3):
                w = 3.5 - 1.0 * k; s.tube([(-w, .35 + 1.15 * k, .04), (w, .35 + 1.15 * k, .04)], .17, 'trim', n=5)
            panes(s, 0, 1.75, 1.0, 1.3, .14, 2, 3, 'point')
    stack(s, 2.2, -1.2, 1.0, h + .6, w=1.1, pots=0)


# ================================================================== Quay: Tidewatch's net lofts
@prop(T, 64, n=3)
def Quay_G(s, i):
    mats(s); panel(s, -4, 4, 0, G); footing(s, .7, .18)
    for x in (-4, -1.33, 1.33, 4):
        beam(s, (x, 0), (x, G), .26, .16)
    beam(s, (-4, G - .14), (4, G - .14), .28, .20, ends=False)
    if i == 0:              # loft doors, big enough for a boat
        for q in (-1, 1):
            quad(s, (q * 1.2 + (1.15 if q > 0 else 1.15), .12, .09), (q * 1.2 - 1.15, .12, .09), (q * 1.2 - 1.15, 3.0, .09), (q * 1.2 + 1.15, 3.0, .09), 'door'); beam(s, (q * .15, .3), (q * 2.3, 2.8), .20, .08, 'trim', .09); beam(s, (q * .1, 2.75), (q * 2.35, 2.75), .20, .08, 'trim', .09); beam(s, (q * .1, .40), (q * 2.35, .40), .20, .08, 'trim', .09)
        for x in (-3.2, 3.2):
            panes(s, x, 1.6, .85, .85, .05, 2, 2, 'port'); s.ringtube((x, 2.02, .06), .48, .08, 'brass', n=10, k=4)
    elif i == 1:
        doorway(s, -2.4, arch=False); window(s, .1, 1.2, w=1.35); window(s, 2.6, 1.2, w=1.35); hang_sign(s, -1.25, 3.2, 2)
    else:                   # a stall hatch let down on chains
        doorway(s, 2.6, arch=False); s.mesh(np.array([(.9, 1.2, .05), (-3.2, 1.2, .05), (-3.2, 2.7, .05), (.9, 2.7, .05)]), [(0, 1, 2, 3)], 'dark', orient=False); s.box((-1.15, 1.14, .52), (4.1, .10, 1.0), 'wood'); s.box((-1.15, 3.0, .50), (4.3, .08, 1.15), 'paint', rot=(24, 0, 0))
        for k in range(6):
            s.blob((-2.8 + .68 * k, 1.30, .55), (.26, .16, .30), 'board' if k % 2 else 'paint', n=6, k=3)


@prop(T, 64, n=2)
def Quay_U(s, i):
    mats(s); panel(s, -4, 4, 0, U)
    for x in (-4, 0, 4) if i == 0 else (-4, 4):
        beam(s, (x, 0), (x, U), .24, .14)
    beam(s, (-4, .10), (4, .10), .30, .22, ends=False)
    if i == 0:
        window(s, -2.0, .95, w=1.3); window(s, 2.0, .95, w=1.3)
    else:                   # a loading door under a hoist
        quad(s, (.95, .25, .07), (-.95, .25, .07), (-.95, 2.65, .07), (.95, 2.65, .07), 'door'); beam(s, (-1.08, .2), (-1.08, 2.75), .22, .14); beam(s, (1.08, .2), (1.08, 2.75), .22, .14); beam(s, (-1.3, 2.80), (1.3, 2.80), .26, .20)
        s.box((0, 3.18, .85), (.22, .24, 1.75), 'trim'); s.tube([(0, 3.05, 1.55), (0, 1.35, 1.55)], .025, 'iron', n=3); s.box((0, 1.0, 1.55), (.62, .62, .62), 'board', bevel=.02); window(s, -2.7, .95, w=.95); window(s, 2.7, .95, w=.95)


@prop(T, 32)
def Quay_B(s):
    mats(s); panel(s, -4, 4, 0, G); footing(s, .7, .18)
    for x in (-4, -1.33, 1.33, 4):
        beam(s, (x, 0), (x, G), .26, .16)


@prop(T, 32)
def Quay_C(s):
    mats(s); panel(s, -4, 4, 0, U); beam(s, (-4, .10), (4, .10), .30, .22, ends=False)
    for x in (-4, 0, 4):
        beam(s, (x, 0), (x, U), .24, .14)


@prop(T, 64, n=3, ground=None)
def Quay_R(s, i):
    """0 a narrow steep gable with a ship's prow, 1 a hump-backed gambrel, 2 a lookout's cabin on the ridge."""
    mats(s)
    if i == 0:
        gable(s, 5.8, over=.4, sag=.15, skew=.1)
        for u in (-1, 1):
            s.tube(bend([(0, 5.2, u * 4.4), (0, 5.9, u * 5.1), (0, 6.6, u * 5.3), (0, 6.9, u * 5.0)], 4), [.22, .20, .17, .13, .05], 'trim', n=6)
            with on_gable(s, u):
                panes(s, 0, 1.4, 1.1, 1.1, .06, 2, 2, 'port'); s.ringtube((0, 1.95, .06), .60, .09, 'brass', n=11, k=4); beam(s, (-3.6, .12), (3.6, .12), .24, .14); beam(s, (0, 2.7), (0, 5.0), .20, .12)
        return
    prof = [(-4.5, -.35), (-3.6, 2.4), (-1.6, 3.9), (0, 4.3), (1.6, 3.9), (3.6, 2.4), (4.5, -.35)]
    for k in range(6):
        a, b = prof[k], prof[k + 1]
        for j in range(3):
            z0, z1 = -4.5 + 3 * j, -1.5 + 3 * j; quad(s, (b[0], b[1], z0), (a[0], a[1], z0), (a[0], a[1], z1), (b[0], b[1], z1), 'roof'); quad(s, *[(q[0] * .96, q[1] - .16, z) for q, z in ((a, z0), (b, z0), (b, z1), (a, z1))], 'trim')
        for u in (-1, 1):
            f = [(a[0], a[1] + .05, u * 4.52), (b[0], b[1] + .05, u * 4.52), (b[0] * .95, b[1] - .32, u * 4.52), (a[0] * .95, a[1] - .32, u * 4.52)]; quad(s, *(f[::-1] if u > 0 else f), 'trim')
    for u in (-1, 1):
        p = np.array([(-4, 0, 4 * u), (4, 0, 4 * u), (3.4, 2.2, 4 * u), (1.5, 3.7, 4 * u), (-1.5, 3.7, 4 * u), (-3.4, 2.2, 4 * u)]); s.mesh(p, [tuple(range(6)) if u > 0 else tuple(range(5, -1, -1))], 'wall', orient=False)
        with on_gable(s, u):
            window(s, 0, .9, w=1.4, h=1.6, nx=3)
    if i == 1:
        dormer(s, 3.2, .2, .9, w=1.9, h=1.3, d=1.4); stack(s, -1.9, -2.2, 3.0, 5.6, pots=1)
    else:
        s.box((0, 5.0, 0), (2.3, 1.7, 2.3), 'wall', taper=(.9, .9))
        for k in range(4):
            with s.at((0, 0, 0), (0, 90 * k, 0)):
                panes(s, 0, 4.7, 1.2, .95, 1.17, 3, 2)
        s.rings([[(q * x, y, q * z) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, y in ((1.65, 5.70), (.9, 6.4), (.05, 7.0))], 'roof', cap0='trim'); vane(s, (0, 6.95, 0), 1)


# ================================================================== Kiln: the forge street's brick works
@prop(T, 64, n=3)
def Kiln_G(s, i):
    mats(s); panel(s, -4, 4, 0, G); footing(s, .5, .22)
    for x in (-4, 4) if i != 1 else (-4, 0, 4):
        s.rings([[(x + a * w, y, b) for a, b in ((-1, 0), (-1, d), (1, d), (1, 0))] for y, w, d in ((0, .42, .62), (1.3, .38, .50), (G - .5, .32, .26), (G, .32, .22))], 'wall', closed=False, cap0=False, cap1=False) if False else beam(s, (x, 0), (x, G), .70, .34, 'wall')
    beam(s, (-4, G - .16), (4, G - .16), .32, .30, 'stone', ends=False)
    if i == 0:              # a furnace mouth behind bars, and a door
        out = [(-1.4, 0), (1.4, 0), (1.4, 1.5), (.95, 2.3), (0, 2.65), (-.95, 2.3), (-1.4, 1.5)]; p = np.array([(-1.4 + a, .2 + b, .03) for a, b in out]); s.mesh(p, [tuple(range(7))], 'ember', orient=False)
        for k in range(6):
            a, b = out[(k + 1) % 7], out[(k + 2) % 7]; beam(s, (-1.4 + a[0], .2 + a[1]), (-1.4 + b[0], .2 + b[1]), .38, .28, 'stone')
        for k in range(5):
            beam(s, (-2.4 + .5 * k, .2), (-2.4 + .5 * k, 2.4), .09, .10, 'iron', .04)
        doorway(s, 2.0, arch=False)
    elif i == 1:
        for x in (-2, 2):
            window(s, x, 1.0, w=1.9, h=2.2, nx=4, ny=4, top='round', shutters=False, trim='stone')
    else:                   # a workshop open behind a roller of canvas, tools up
        s.mesh(np.array([(3.2, .2, .02), (-3.2, .2, .02), (-3.2, 2.9, .02), (3.2, 2.9, .02)]), [(0, 1, 2, 3)], 'dark', orient=False); beam(s, (-3.5, 3.05), (3.5, 3.05), .34, .34, 'trim'); s.tube([(-3.3, 2.85, .26), (3.3, 2.85, .26)], .20, 'cloth', n=7)
        s.box((-1.6, .55, .55), (1.3, .9, .7), 'stone', bevel=.0); s.box((-1.6, 1.15, .55), (1.0, .30, .42), 'iron'); s.spike((-1.1, 1.18, .55), (-.55, 1.22, .55), .16, 'iron', n=5, steps=1)
        for k in range(4):
            s.tube([(.6 + .5 * k, 2.4, .12), (.62 + .5 * k, 1.6, .14)], .03, 'door', n=3); s.box((.6 + .5 * k, 2.35, .16), (.28, .16, .14), 'iron')
        with s.at((2.3, 0, .70)):
            s.lathe([(.42, 0), (.55, .12), (.62, .55), (.68, .60), (.60, .60)], 'stone', n=8, cap1='dark')
            for k in range(7):
                a = k * 2.4; s.blob((.36 * math.sin(a) * (k > 0), .62 + .10 * (k == 0), .36 * math.cos(a) * (k > 0)), (.20, .15, .18), 'ember' if k % 3 else 'dark', n=5, k=3)


@prop(T, 64, n=2)
def Kiln_U(s, i):
    mats(s); panel(s, -4, 4, 0, U)
    for x in (-4, 4):
        beam(s, (x, 0), (x, U), .60, .26, 'wall')
    beam(s, (-4, U - .12), (4, U - .12), .26, .30, 'stone', ends=False)
    if i == 0:
        for x in (-2.2, 0, 2.2):
            window(s, x, .7, w=1.3, h=1.9, nx=3, ny=4, top='round', shutters=False, trim='stone')
    else:
        window(s, -1.9, .8, w=1.6, h=1.6, nx=4, ny=3, shutters=False, trim='stone')
        s.tube(bend([(1.4, -.2, .30), (1.4, 1.2, .34), (2.4, 1.9, .34), (2.4, 3.3, .30)], 6), .22, 'iron', n=7); s.belt((1.4, .6, .32), .23, .23, .14, .04, 'brass', n=7); s.belt((2.4, 2.8, .32), .23, .23, .14, .04, 'brass', n=7)


@prop(T, 32)
def Kiln_B(s):
    mats(s); panel(s, -4, 4, 0, G); footing(s, .5, .22); beam(s, (-4, G - .16), (4, G - .16), .32, .30, 'stone', ends=False)
    for x in (-4, 4):
        beam(s, (x, 0), (x, G), .70, .34, 'wall')


@prop(T, 32)
def Kiln_C(s):
    mats(s); panel(s, -4, 4, 0, U); beam(s, (-4, U - .12), (4, U - .12), .26, .30, 'stone', ends=False)
    for x in (-4, 4):
        beam(s, (x, 0), (x, U), .60, .26, 'wall')


@prop(T, 64, n=3, ground=None)
def Kiln_R(s, i):
    """0 a saw-toothed works roof with glowing lights, 1 a bottle kiln breaking through a low gable, 2 a gable and a great flue."""
    mats(s)
    if i == 0:
        for k in range(2):
            z0 = -4.3 + 4.3 * k; z1 = z0 + 4.3
            quad(s, (4.35, -.2, z0), (-4.35, -.2, z0), (-4.35, 2.6, z1 - .25), (4.35, 2.6, z1 - .25), 'roof') if False else quad(s, (-4.35, -.2, z0), (4.35, -.2, z0), (4.35, 2.6, z1 - .25), (-4.35, 2.6, z1 - .25), 'roof') if False else None
            f = [(-4.35, -.2, z0), (-4.35, 2.6, z1 - .25), (4.35, 2.6, z1 - .25), (4.35, -.2, z0)]; quad(s, *f, 'roof'); quad(s, *[(a, b - .14, c) for a, b, c in f], 'trim')
            with s.at((0, 0, z1 - .20)):
                panel(s, -4.2, 4.2, -.1, 2.55, 0, 'wall')
                for x in (-2.6, 0, 2.6):
                    panes(s, x, .5, 2.0, 1.6, .05, 4, 3)
                beam(s, (-4.4, 2.6), (4.4, 2.6), .26, .24)
            for q in (-1, 1):
                p = np.array([(q * 4.2, -.1, z0), (q * 4.2, -.1, z1 - .2), (q * 4.2, 2.5, z1 - .2)]); s.mesh(p, [(0, 1, 2) if q < 0 else (0, 2, 1)], 'wall', orient=False)
        s.tube(bend([(-2.8, 1.0, -1.0), (-2.8, 4.4, -1.0), (-2.7, 5.2, -1.0)], 3), [.34, .30, .30, .42], 'iron', n=8, cap1='ember')
    elif i == 1:
        gable(s, 2.6, sag=.1, ridge=False); s.lathe([(2.35, .3), (2.45, 1.4), (2.2, 2.9), (1.45, 4.6), (1.0, 6.0), (.95, 6.9), (1.18, 7.1), (1.12, 7.4), (.80, 7.4)], 'wall', n=13, cap0=False, cap1='ember')
        for y, r in ((1.2, 2.47), (3.0, 2.22), (5.4, 1.20)):
            s.belt((0, y, 0), r, r, .20, .07, 'iron', n=13)
    else:
        gable(s, 3.4, sag=.12, skew=.1); s.rings([[(2.1 + a * w, y, -1.4 + b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.4, .95), (3.0, .82), (6.4, .66), (6.5, .86), (7.0, .86), (7.05, .60))], 'wall', cap0=False, cap1='ember')
        for y in (2.2, 4.6):
            s.box((2.1, y, -1.4), (1.85 - .06 * y, .22, 1.85 - .06 * y), 'iron')
        dormer(s, -2.6, .6, .5, w=2.0, h=1.2)


# ================================================================== Grim: the Hollow Keep's bailey
@prop(T, 64, n=3)
def Grim_G(s, i):
    mats(s, C(.34, .27, .24)); panel(s, -4, 4, 0, G)
    for x in (-4, 4):
        s.rings([[(x - .55, y, 0), (x - .55 * k, y, d), (x + .55 * k, y, d), (x + .55, y, 0)] for y, d, k in ((0, 1.0, 1), (1.7, .72, .9), (1.75, .5, .9), (G, .34, .8))], 'stone', closed=False, cap0=False, cap1=False)
    if i == 0:
        for q in (0,):
            doorway(s, 0, 1.8, 3.0)
        for x in (-2.4, 2.4):
            window(s, x, 1.5, w=.6, h=1.8, nx=1, ny=3, top='point', shutters=False, trim='stone')
    elif i == 1:            # a blind arcade
        for x in (-2.2, 0, 2.2):
            window(s, x, 1.0, w=1.3, h=2.3, nx=3, ny=4, top='point', shutters=False, trim='stone')
    else:                   # a breach, boarded
        p = np.array([(-1.6, .3, .03), (.9, .2, .03), (1.5, 1.4, .03), (.8, 2.6, .03), (-.4, 2.9, .03), (-1.9, 1.8, .03)]); s.mesh(p, [tuple(range(6))], 'dark', orient=False); beam(s, (-2.2, .8), (1.9, 1.3), .30, .12, 'trim'); beam(s, (-2.1, 2.2), (1.6, 1.7), .28, .14, 'trim')
        for k in range(5):
            s.box((-1.7 + .8 * k, .22, .55 + .2 * (k % 2)), (.6, .44, .5), 'stone', rot=(10 * k, 30 * k, 8), bevel=.0)


@prop(T, 64, n=2)
def Grim_U(s, i):
    mats(s); panel(s, -4, 4, 0, U); beam(s, (-4, .14), (4, .14), .28, .24, 'stone', ends=False)
    for x in (-4, 4):
        beam(s, (x, 0), (x, U), .80, .32, 'stone')
    if i == 0:
        for x in (-2.0, 2.0):
            window(s, x, .7, w=.95, h=2.1, nx=2, ny=4, top='point', shutters=False, trim='stone')
    else:                   # a garderobe on corbels
        s.box((1.2, 1.7, .55), (1.9, 2.4, 1.1), 'wall')
        for x in (.55, 1.2, 1.85):
            s.rings([[(x - .18, y, 0), (x - .18, y, d), (x + .18, y, d), (x + .18, y, 0)] for y, d in ((-.2, .15), (.5, 1.05))], 'stone', closed=False)
        panes(s, 1.2, 1.4, .42, 1.1, 1.13, 1, 2, 'point'); s.rings([[(1.2 - 1.1 * q, y, 0), (1.2 - 1.1 * q, y, 1.25 * q), (1.2 + 1.1 * q, y, 1.25 * q), (1.2 + 1.1 * q, y, 0)] for y, q in ((2.9, 1), (3.5, .2))], 'roof', closed=False); window(s, -2.0, .8, w=.6, h=1.8, nx=1, ny=3, top='point', shutters=False, trim='stone')


@prop(T, 32)
def Grim_B(s):
    mats(s); panel(s, -4, 4, 0, G)
    for x in (-4, 4):
        s.rings([[(x - .55, y, 0), (x - .55 * k, y, d), (x + .55 * k, y, d), (x + .55, y, 0)] for y, d, k in ((0, 1.0, 1), (1.7, .72, .9), (1.75, .5, .9), (G, .34, .8))], 'stone', closed=False, cap0=False, cap1=False)


@prop(T, 32)
def Grim_C(s):
    mats(s); panel(s, -4, 4, 0, U); beam(s, (-4, .14), (4, .14), .28, .24, 'stone', ends=False)
    for x in (-4, 4):
        beam(s, (x, 0), (x, U), .80, .32, 'stone')


def merlons(s, half=4.25, y=0.0, h=1.0, n=4, mat='wall', broken=()):
    for k in range(4):
        with s.at((0, y, 0), (0, 90 * k, 0)):
            beam(s, (-half, .30), (half, .30), .60, .20, mat, half - .15, ends=False); quad(s, (-half, .60, half - .15), (half, .60, half - .15), (half, .60, half - .75), (-half, .60, half - .75), mat); quad(s, (-half, 0, half - .75), (half, 0, half - .75), (half, .60, half - .75), (-half, .60, half - .75), mat)
            for j in range(n):
                if (k * n + j) in broken:
                    continue
                x = -half + (j + .5) * 2 * half / n; s.box((x, .60 + h / 2, half - .40), (half / n * 1.05, h, .62), mat, taper=(.9, .8))


@prop(T, 64, n=3, ground=None)
def Grim_R(s, i):
    """0 battlements, some gone, 1 a tall slate hip like a witch's hat, 2 a broken roof, its ribs showing."""
    mats(s)
    if i == 0:
        quad(s, (-4.2, .06, -4.2), (-4.2, .06, 4.2), (4.2, .06, 4.2), (4.2, .06, -4.2), 'stone'); merlons(s, broken=(3, 9, 10)); s.box((-2.2, .7, 1.2), (1.6, 1.3, 1.6), 'stone'); panes(s, 0, 0, .01, .01) if False else None; s.rings([[(q * x - 2.2, y, q * z + 1.2) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, y in ((1.05, 1.35), (.05, 2.5))], 'roof', cap0=False)
    elif i == 1:
        s.rings([[(q * x + sx, y, q * z) for x, z in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))] for q, y, sx in ((4.7, -.35, 0), (3.6, .7, 0), (2.1, 3.0, .05), (1.0, 5.4, .2), (.25, 7.6, .55), (.03, 8.4, .8))], 'roof', cap0='trim'); finial(s, (.75, 8.1, 0), 1.1, 'iron')
        for k in range(4):
            with s.at((0, 0, 0), (0, 90 * k, 0)):
                panel(s, -.6, .6, .7, 2.0, 3.45); panes(s, 0, .85, .55, 1.0, 3.5, 1, 2, 'point')
                for q in (-1, 1):
                    f = [(0, 2.9, 3.6), (q * .8, 1.9, 3.6), (q * .8, 1.9, 2.3), (0, 2.9, 1.9)]; quad(s, *(f if q < 0 else f[::-1]), 'roof')
    else:
        for u in (-1, 1):
            p = np.array([(-4, 0, 4 * u), (4, 0, 4 * u), (1.2, 2.9, 4 * u), (.3, 2.5, 4 * u), (-.6, 3.6, 4 * u), (-1.3, 2.7, 4 * u)]); s.mesh(p, [tuple(range(6)) if u > 0 else tuple(range(5, -1, -1))], 'wall', orient=False)
        for k in range(4):
            z = -3.4 + 2.27 * k
            for q in (-1, 1):
                if (k, q) == (2, 1):
                    continue
                s.tube([(q * 4.3, -.1, z), (q * .1, 4.2, z)], [.15, .12], 'trim', n=4)
        for z0, z1, v in ((-4.5, -1.6, 1.0), (-1.6, .8, .55)):
            quad(s, (0, 4.3, z0), (-4.6, -.35, z0), (-4.6, -.35, z1), (0, 4.3, z1), 'roof') if v == 1 else quad(s, (-2.0, 2.3, z0), (-4.6, -.35, z0), (-4.6, -.35, z1), (-2.6, 1.7, z1), 'roof')
        quad(s, (4.6, -.35, 1.2), (4.6, -.35, 4.5), (1.4, 2.9, 4.5), (.9, 3.4, 1.6), 'roof') if False else quad(s, *[(4.6, -.35, 1.2), (.9, 3.4, 1.6), (1.4, 2.9, 4.5), (4.6, -.35, 4.5)], 'roof'); s.tube([(0, 4.25, -4.4), (0, 4.2, 1.4)], .15, 'trim', n=5); quad(s, (-4, .02, -4), (-4, .02, 4), (4, .02, 4), (4, .02, -4), 'dark')


# ================================================================== Front: the boomtowns' false fronts
@prop(T, 64, n=3)
def Front_G(s, i):
    """A board front with its boardwalk and porch (the porch reaches 2.9 m out, its roof 3.4 m up)."""
    mats(s); panel(s, -4, 4, 0, G)
    s.box((0, .12, 1.45), (8.0, .24, 2.9), 'trim')
    for x in (-3.8, -1.3, 1.3, 3.8) if i != 1 else (-3.8, 0, 3.8):
        s.tube([(x, .2, 2.62), (x + .03, 1.8, 2.60), (x, 3.25, 2.62)], [.12, .10, .11], 'trim', n=5)
        for q in (-1, 1):
            if abs(x + q * .7) < 4:
                s.tube([(x, 2.55, 2.62), (x + q * .62, 3.18, 2.62)], .06, 'trim', n=4)
    quad(s, (-4, 3.18, 2.95), (4, 3.18, 2.95), (4, 3.86, .0), (-4, 3.86, .0), 'roof'); quad(s, (4, 3.10, 2.95), (-4, 3.10, 2.95), (-4, 3.18, 2.95), (4, 3.18, 2.95), 'trim') if False else beam(s, (-4, 3.16), (4, 3.16), .20, .06, 'trim', 2.92, ends=False)
    quad(s, (-4, 3.12, 2.9), (-4, 3.80, 0), (4, 3.80, 0), (4, 3.12, 2.9), 'trim')
    if i == 0:
        doorway(s, 0, arch=False, h=2.4); window(s, -2.3, 1.1, w=1.5, h=1.6, nx=3, shutters=False); window(s, 2.3, 1.1, w=1.5, h=1.6, nx=3, shutters=False)
    elif i == 1:            # batwing doors, a trough and a hitching rail
        for q in (-1, 1):
            quad(s, *([(q * .70, .85, .35), (q * .06, .85, .10), (q * .06, 1.95, .10), (q * .70, 1.75, .35)] if q < 0 else [(q * .06, .85, .10), (q * .70, .85, .35), (q * .70, 1.75, .35), (q * .06, 1.95, .10)])[::-1 if False else 1], 'door'); beam(s, (q * .85, 0), (q * .85, 2.5), .22, .18)
        s.mesh(np.array([(.75, .2, .02), (-.75, .2, .02), (-.75, 2.4, .02), (.75, 2.4, .02)]), [(0, 1, 2, 3)], 'glass', orient=False); beam(s, (-1.1, 2.55), (1.1, 2.55), .24, .2); window(s, -2.6, 1.1, w=1.7, h=1.5, nx=4, shutters=False); window(s, 2.6, 1.1, w=1.7, h=1.5, nx=4, shutters=False)
    else:
        doorway(s, -2.5, arch=False, h=2.4); window(s, 1.2, .9, w=3.6, h=1.9, nx=6, ny=3, shutters=False)
        s.box((2.4, .55, 2.0), (1.3, .60, .5), 'door', bevel=.02); s.blob((-3.4, .62, .7), (.28, .40, .28), 'board', n=8, k=4)


@prop(T, 64, n=2)
def Front_U(s, i):
    mats(s); panel(s, -4, 4, 0, U)
    for x in (-4, 4):
        beam(s, (x, 0), (x, U), .26, .14)
    if i == 0:
        window(s, -2.1, .8, w=1.1, h=1.7); window(s, 2.1, .8, w=1.1, h=1.7); s.box((0, 1.6, .10), (1.9, 1.1, .10), 'board'); s.box((0, 1.6, .14), (1.55, .16, .06), 'paint'); s.box((0, 1.28, .14), (1.1, .12, .06), 'paint')
    else:                   # a balcony on the porch roof
        s.box((0, .10, .65), (7.6, .12, 1.3), 'trim'); beam(s, (-3.8, .95), (3.8, .95), .10, .06, 'trim', 1.25)
        for k in range(13):
            s.tube([(-3.75 + .625 * k, .12, 1.28), (-3.75 + .625 * k, .95, 1.28)], .03, 'trim', n=3)
        window(s, -2.3, .7, w=1.1, h=1.8, shutters=False); window(s, 2.3, .7, w=1.1, h=1.8, shutters=False); quad(s, (.55, .15, .05), (-.55, .15, .05), (-.55, 2.3, .05), (.55, 2.3, .05), 'door'); beam(s, (-.75, 2.42), (.75, 2.42), .2, .16)


@prop(T, 32)
def Front_B(s):
    mats(s); panel(s, -4, 4, 0, G); beam(s, (-4, .16), (4, .16), .32, .10, 'trim', ends=False)
    for x in (-4, 4):
        beam(s, (x, 0), (x, G), .26, .14)
    panes(s, .4, 1.4, .9, 1.1, .05, 2, 2); beam(s, (-.2, 1.3), (1.0, 1.3), .12, .14)


@prop(T, 32)
def Front_C(s):
    mats(s); panel(s, -4, 4, 0, U)
    for x in (-4, 4):
        beam(s, (x, 0), (x, U), .26, .14)


@prop(T, 64, n=4)
def Front_F(s, i):
    """The false front standing up past the eaves (foot at y 0): 0 stepped, 1 a swan-necked scroll, 2 a round pediment, 3 a leaning square one, propped."""
    mats(s)
    out = [[(-4, 0), (4, 0), (4, 1.5), (2.6, 1.5), (2.6, 2.4), (1.2, 2.4), (1.2, 3.1), (-1.2, 3.1), (-1.2, 2.4), (-2.6, 2.4), (-2.6, 1.5), (-4, 1.5)], [(-4, 0), (4, 0), (4, 1.4), (3.2, 1.5), (2.4, 2.1), (1.4, 3.0), (.6, 3.1), (0, 2.5), (-.6, 3.1), (-1.4, 3.0), (-2.4, 2.1), (-3.2, 1.5), (-4, 1.4)],
           [(-4, 0), (4, 0), (4, 1.5), (2.4, 1.6), (2.05, 2.5), (1.2, 3.1), (0, 3.35), (-1.2, 3.1), (-2.05, 2.5), (-2.4, 1.6), (-4, 1.5)], [(-4, 0), (4, 0), (4.05, 2.7), (-3.95, 2.3)]][i]
    s.slab(out, .24, 'wall', c=(0, 0, -.02))
    top = [q for q in out if q[1] > 0.1]
    for a, b in zip(top[:-1], top[1:]):
        if abs(a[0] - b[0]) > .3:
            s.box(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + .06, .10), (math.hypot(a[0] - b[0], a[1] - b[1]) + .22, .20, .55), 'trim', rot=(0, 0, math.degrees(math.atan2(a[1] - b[1], a[0] - b[0]))))
    s.box((0, 1.05, .14), (5.2, .95, .10), 'board'); s.box((0, 1.20, .20), (4.2, .24, .05), 'paint'); s.box((0, .86, .20), (3.0, .16, .05), 'paint')
    for x in (-3, 3):
        s.tube([(x, 1.3, -.1), (x, .02, -1.6)], .07, 'trim', n=4)
    if i == 2:
        s.slab([(.42 * math.sin(k * math.pi / 5) * (1 if k % 2 == 0 else .42), .42 * math.cos(k * math.pi / 5) * (1 if k % 2 == 0 else .42)) for k in range(10)], .10, 'paint', c=(0, 2.45, .16))
    elif i == 1:
        s.blob((0, 2.75, .05), .22, 'brass', n=7, k=4)


@prop(T, 48, n=2, ground=None)
def Front_R(s, i):
    mats(s); gable(s, 1.9, over=.35, sag=.12, end=.15, ridge=True)
    if i:
        s.tube([(1.9, .6, 1.2), (1.9, 2.6, 1.2)], .16, 'iron', n=7); s.lathe([(.30, 2.55), (.05, 2.9), (0, 2.92)], 'iron', n=7) if False else s.blob((1.9, 2.85, 1.2), (.30, .12, .30), 'iron', n=8, k=3)


# ================================================================== Pueblo: the desert's adobe
@prop(T, 64, n=3)
def Pueblo_G(s, i):
    mats(s, C(.40, .56, .56)); s.step = 2.0
    n = 6                   # a wall leaning in as it goes up, soft at the corners
    for k in range(n):
        x0, x1 = -4 + 8 * k / n, -4 + 8 * (k + 1) / n; b = lambda x, y: .28 * (1 - y / G) * (1 - .3 * (x / 4) ** 2) + .05 * math.sin(x * 1.7 + y)
        for y0, y1 in ((0, 1.6), (1.6, G)):
            quad(s, (x1, y0, b(x1, y0)), (x0, y0, b(x0, y0)), (x0, y1, b(x0, y1)), (x1, y1, b(x1, y1)), 'wall')
    for k in range(5):      # roof beams poking out
        s.tube([(-3.2 + 1.6 * k, G - .62, -.1), (-3.2 + 1.6 * k + .04, G - .66, .62)], .14, 'trim', n=6)
    if i == 0:
        doorway(s, .2, 1.3, 2.3, z=.31, arch=False); window(s, -2.4, 1.3, w=.85, h=1.0, nx=2, ny=2, z=.22); window(s, 2.6, 1.3, w=.85, h=1.0, nx=2, ny=2, z=.22)
    elif i == 1:            # a deep niche with a bench, a blanket on it
        window(s, 1.8, 1.25, w=.9, h=1.1, nx=2, ny=2, z=.22); s.box((-1.6, .30, .55), (2.8, .60, .9), 'wall', bevel=.0); s.sheet(lambda u, v: vec(-2.1 + 1.1 * u, .64 - (0 if v < .5 else (v - .5) * 1.0), .15 + min(v * 1.75, .88) + .02), 1, 4, .03, 'cloth')
        out = [(-1.1, 0), (1.1, 0), (1.1, 1.3), (.6, 1.85), (-.6, 1.85), (-1.1, 1.3)]; p = np.array([(-1.6 + a, .7 + b, .31) for a, b in out]); s.mesh(p, [tuple(range(6))], 'dark', orient=False)
    else:                   # a ladder up to the roof
        window(s, -2.2, 1.3, w=.85, h=1.0, nx=2, ny=2, z=.22)
        for x in (1.0, 1.75):
            s.tube([(x, 0, 1.15), (x + .05, G + 1.0, .02)], .055, 'trim', n=4)
        for k in range(10):
            u = .08 + .095 * k; s.tube([(.95, (G + 1) * u, lerp(1.15, .02, u)), (1.85, (G + 1) * u, lerp(1.15, .02, u))], .035, 'trim', n=3)


@prop(T, 48)
def Pueblo_U(s):
    mats(s, C(.40, .56, .56)); s.step = 2.0; panel(s, -4, 4, 0, U)
    for k in range(5):
        s.tube([(-3.2 + 1.6 * k, U - .62, -.1), (-3.2 + 1.6 * k, U - .66, .55)], .13, 'trim', n=6)
    window(s, -1.8, 1.0, w=.85, h=1.1, nx=2, ny=2); window(s, 1.8, 1.0, w=.85, h=1.1, nx=2, ny=2)


@prop(T, 32)
def Pueblo_B(s):
    mats(s); s.step = 2.0; panel(s, -4, 4, 0, G)
    for k in range(5):
        s.tube([(-3.2 + 1.6 * k, G - .62, -.1), (-3.2 + 1.6 * k, G - .66, .5)], .13, 'trim', n=6)


@prop(T, 32)
def Pueblo_C(s):
    mats(s); s.step = 2.0; panel(s, -4, 4, 0, U)


@prop(T, 64, n=3, ground=None)
def Pueblo_R(s, i):
    """A flat roof in a soft parapet: 0 stepped corners and jars, 1 a room set back with a ladder, 2 a bell arch."""
    mats(s); s.step = 2.0
    quad(s, (-4, .12, -4), (-4, .12, 4), (4, .12, 4), (4, .12, -4), 'roof')
    for k in range(4):
        with s.at((0, 0, 0), (0, 90 * k, 0)):
            P = [(-4.0, 1.25), (-3.2, 1.2), (-2.6, .75), (0, .62), (2.6, .75), (3.2, 1.2), (4.0, 1.25)]
            for (a, ya), (b, yb) in zip(P[:-1], P[1:]):
                quad(s, (b, -.05, 4.06), (a, -.05, 4.06), (a, ya, 3.95), (b, yb, 3.95), 'wall'); quad(s, (b, yb, 3.95), (a, ya, 3.95), (a, ya, 3.50), (b, yb, 3.50), 'wall'); quad(s, (a, .1, 3.45), (b, .1, 3.45), (b, yb, 3.50), (a, ya, 3.50), 'wall')
    if i == 0:
        for x, z, h in ((-2.2, 1.5, 1.0), (-1.4, 2.1, .7), (2.3, -1.8, .9)):
            with s.at((x, .1, z), scale=h):
                s.lathe([(.2, 0), (.42, .4), (.36, .72), (.18, .86), (.24, 1.0)], 'paint', n=9, cap1='dark')
        s.sheet(lambda u, v: vec(lerp(-.6, 2.4, u), 2.1 - .3 * math.sin(u * 3.1), lerp(.2, 2.6, v)), 3, 2, .05, 'cloth')
        for x, z in ((-.6, .2), (2.4, .2), (-.6, 2.6), (2.4, 2.6)):
            s.tube([(x, .1, z), (x, 2.15, z)], .06, 'trim', n=4)
    elif i == 1:
        s.box((.9, 1.5, -.9), (4.2, 2.9, 4.0), 'wall', taper=(.93, .93))
        for k in range(4):
            with s.at((.9, 0, -.9), (0, 90 * k, 0)):
                panes(s, .7, 1.2, .7, .8, 2.08 if k % 2 == 0 else 2.16, 2, 2)
        s.box((.9, 3.05, -.9), (4.2, .35, 4.0), 'wall', taper=(.96, .96)); s.tube([(-2.4, .1, .9), (-1.1, 3.6, .2)], .05, 'trim', n=4); s.tube([(-2.0, .1, 1.4), (-.7, 3.6, .7)], .05, 'trim', n=4)
    else:
        for q in (-1, 1):
            s.box((q * 1.25, 1.5, 2.9), (.75, 3.0, .75), 'wall', taper=(.9, .9))
        P = bend([(-1.25, 3.0, 2.9), (-.8, 3.9, 2.9), (0, 4.3, 2.9), (.8, 3.9, 2.9), (1.25, 3.0, 2.9)], 6); s.tube(P, .36, 'wall', n=6); s.lathe([(.0, 2.1), (.42, 2.1), (.36, 2.4), (.28, 2.8), (.10, 3.0), (0, 3.02)], 'brass') if False else None
        with s.at((0, 2.0, 2.9)):
            s.lathe([(.40, 0), (.36, .10), (.27, .52), (.18, .72), (.05, .80)], 'brass', n=10, cap0='dark')
        s.tube([(0, 2.8, 2.9), (0, 4.0, 2.9)], .03, 'iron', n=3)


# ================================================================== Crag: the mines' walls of living rock
def rock_face(s, seed, h=10.0, props=False):
    mats(s); s.step = 99
    r = np.random.default_rng(seed); nx, ny = 6, 6
    D = np.zeros((ny + 1, nx + 1))
    for y in range(ny + 1):
        for x in range(1, nx):
            D[y, x] = -.30 + .85 * r.random() * (1 - .3 * (y == 0))
    P = lambda x, y: (-4 + 8 * x / nx + (0 if x in (0, nx) else .35 * (((x * 7 + y * 5 + seed) % 5) / 5 - .4)), h * y / ny + (0 if y in (0, ny) else .5 * (((x * 3 + y * 11 + seed) % 7) / 7 - .5)), D[y, x])
    for y in range(ny):
        for x in range(nx):
            a, b, c, d = P(x + 1, y), P(x, y), P(x, y + 1), P(x + 1, y + 1)
            s.mesh(np.array([a, b, c, d]), [(0, 1, 2), (0, 2, 3)] if (x + y) % 2 else [(0, 1, 3), (1, 2, 3)], 'wall', orient=False, crease=12)


@prop(T, 32, n=3)
def Crag_G(s, i):
    """10 m of rock face (scaled to the wall's height by the game): 0 bare, 1 seamed with a ledge, 2 propped with timbers and a lamp."""
    rock_face(s, 3 + i * 5)
    if i == 1:
        for x, y in ((-2.2, 2.4), (-.6, 3.1), (1.2, 2.7), (2.7, 3.4)):
            s.box((x, y, .35), (1.9, .45, .9), 'wall', rot=(0, 10 * x, 5 * (-1) ** int(y * 10)), bevel=.0)
    elif i == 2:
        for x in (-3.2, 3.2):
            s.tube([(x, 0, .62), (x + .08, 2.4, .58), (x, 4.7, .55)], [.30, .26, .27], 'trim', n=6); s.tube([(x, 3.4, .58), (x * .62, 4.75, .58)], .14, 'trim', n=5)
        s.tube([(-4.0, 4.85, .55), (0, 4.95, .60), (4.0, 4.82, .55)], .29, 'trim', n=6); s.tube([(.4, 4.7, .75), (.4, 4.1, .80)], .02, 'iron', n=3); s.lathe([(.05, 3.5), (.17, 3.6), (.17, 3.95), (.05, 4.1)], 'glass') if False else None
        with s.at((.4, 3.55, .80)):
            s.lathe([(.12, 0), (.16, .08), (.16, .42), (.05, .56)], 'glass', n=6, cap0='iron')
            s.lathe([(.22, .42), (.06, .60), (0, .62)], 'iron', n=6)


@prop(T, 16, ground=None, n=2)
def Crag_R(s, i):
    """Lumpy rock over one cell, its edge at y 0."""
    mats(s); s.step = 99
    r = np.random.default_rng(11 + i); n = 5
    H = np.zeros((n + 1, n + 1))
    for y in range(1, n):
        for x in range(1, n):
            H[y, x] = 1.0 + 2.6 * r.random() * math.sin(math.pi * x / n) * math.sin(math.pi * y / n)
    P = lambda x, y: (-4 + 8 * x / n, H[y, x], -4 + 8 * y / n)
    for y in range(n):
        for x in range(n):
            s.mesh(np.array([P(x, y), P(x, y + 1), P(x + 1, y + 1), P(x + 1, y)]), [(0, 1, 2), (0, 2, 3)] if (x + y) % 2 else [(0, 1, 3), (1, 2, 3)], 'wall', orient=False, crease=12)


# ================================================================== Rust: Bigdig's stacked iron
@prop(T, 64, n=3)
def Rust_G(s, i):
    """A corrugated shopfront: 0 a door under an awning, 1 a hatch bar with stools, 2 a roller shutter half up."""
    mats(s); panel(s, -4, 4, 0, G); beam(s, (-4, .18), (4, .18), .36, .14, 'roof', ends=False)
    for x in (-4, 4):
        beam(s, (x, 0), (x, G), .44, .22, 'roof')
    port = lambda x, y, r=.62: (panes(s, x, y - r, 2 * r, 2 * r, .10, 2, 2, 'port'), s.ringtube((x, y, .10), r + .06, .10, 'brass', n=12, k=5), [s.blob((x + (r + .06) * math.sin(a), y + (r + .06) * math.cos(a), .20), .035, 'iron', n=4, k=2) for a in np.linspace(0, math.tau, 7)[:-1]])
    if i == 0:
        doorway(s, 0, 1.6, 2.6, arch=False); port(-2.6, 2.0); port(2.6, 2.0)
        for k in range(6):
            x = -1.75 + .7 * k; quad(s, (x - .35, 3.0 - .05 * (k % 2), 1.55), (x + .35, 3.0 - .05 * (k % 2), 1.55), (x + .35, 3.65, .02), (x - .35, 3.65, .02), 'cloth' if k % 2 else 'cream'); s.mesh(np.array([(x - .35, 3.0, 1.55), (x, 2.72, 1.55), (x + .35, 3.0, 1.55)]), [(0, 1, 2)], 'cloth' if k % 2 else 'cream', orient=False)
            quad(s, (x + .35, 2.98, 1.53), (x - .35, 2.98, 1.53), (x - .35, 3.62, .02), (x + .35, 3.62, .02), 'cream')
    elif i == 1:
        s.mesh(np.array([(1.4, 1.2, .05), (-3.2, 1.2, .05), (-3.2, 2.7, .05), (1.4, 2.7, .05)]), [(0, 1, 2, 3)], 'glass', orient=False, detail=1.6); s.box((-.9, 1.12, .35), (4.8, .14, .75), 'brass'); s.box((-.9, 2.95, .55), (5.0, .10, 1.2), 'roof', rot=(18, 0, 0)); doorway(s, 2.75, 1.25, 2.5, arch=False)
        for k in range(4):
            x = -2.6 + 1.15 * k; s.tube([(x, 0, 1.05), (x, .68, 1.05)], .05, 'iron', n=5); s.blob((x, .74, 1.05), (.24, .08, .24), 'paint', n=8, k=3)
        for k in range(6):
            s.lathe([(.09, 0)], 'neon') if False else s.blob((-2.9 + .75 * k, 1.36, .22), (.10, .17, .10), 'neon' if k % 2 else 'paint', n=6, k=4)
    else:
        s.mesh(np.array([(2.6, .1, .03), (-2.6, .1, .03), (-2.6, 1.5, .03), (2.6, 1.5, .03)]), [(0, 1, 2, 3)], 'dark', orient=False)
        for k in range(6):
            beam(s, (-2.6, 1.5 + .28 * k), (2.6, 1.5 + .28 * k), .27, .12, 'roof', .02)
        s.tube([(-2.8, 3.3, .22), (2.8, 3.3, .22)], .24, 'roof', n=7)
        for x in (-2.75, 2.75):
            beam(s, (x, 0), (x, 3.4), .26, .22, 'roof')
        for x, z in ((-1.6, .5), (-.4, .7), (1.2, .5)):
            s.box((x, .42, z), (.8, .8, .7), 'board', rot=(0, 20 * x, 0), bevel=.02)
        port(3.45, 2.2, .3) if False else None
    beam(s, (-3.7, G - .28), (3.7, G - .28), .16, .14, 'neon', .06)


@prop(T, 64, n=3)
def Rust_U(s, i):
    """An upper floor hung 1.2 m out over the street on struts."""
    mats(s); o = 1.2; quad(s, (3.8, 0, o), (-3.8, 0, o), (-3.8, U, o), (3.8, U, o), 'wall'); quad(s, (-3.8, 0, 0), (-3.8, 0, o), (3.8, 0, o), (3.8, 0, 0), 'roof')
    quad(s, (-3.8, U, 0), (3.8, U, 0), (3.8, U, o), (-3.8, U, o), 'roof')
    for q in (-1, 1):
        f = [(q * 3.8, 0, o), (q * 3.8, 0, 0), (q * 3.8, U, 0), (q * 3.8, U, o)]; quad(s, *(f[::-1] if q < 0 else f), 'wall'); s.tube([(q * 2.9, -1.2, .04), (q * 2.9, .05, 1.1)], .11, 'iron', n=5); beam(s, (q * 3.75, 0), (q * 3.75, U), .30, .10, 'roof', o); a, b = max(q * 3.8, q * 4), min(q * 3.8, q * 4); quad(s, (a, 0, 0), (b, 0, 0), (b, U, 0), (a, U, 0), 'wall'); beam(s, (q * 4.02, 0), (q * 4.02, U), .36, .18, 'roof')          # (and the corner behind it shut)
    beam(s, (-3.8, .14), (3.8, .14), .28, .12, 'roof', o); beam(s, (-3.8, U - .14), (3.8, U - .14), .28, .12, 'roof', o)
    port = lambda x, y, r=.55: (panes(s, x, y - r, 2 * r, 2 * r, o + .08, 2, 2, 'port'), s.ringtube((x, y, o + .08), r + .06, .09, 'brass', n=11, k=4))
    if i == 0:
        port(-2.1, 1.75); port(0, 1.75); port(2.1, 1.75)
    elif i == 1:            # one great round window and an air fan
        port(-1.5, 1.8, 1.05); s.lathe([(0, 0)], 'iron') if False else s.ringtube((2.1, 1.8, o + .10), .75, .12, 'iron', n=11, k=4); s.mesh(np.array([(2.1 + .75 * math.cos(a), 1.8 + .75 * math.sin(a), o + .03) for a in np.linspace(0, math.tau, 11)[:-1]]), [tuple(range(10))], 'dark', orient=False)
        for k in range(4):
            a = k * math.pi / 2 + .4; s.slab([(-.08, .1), (.08, .1), (.22, .66), (-.10, .68)], .04, 'brass', c=(2.1, 1.8, o + .10), rot=(0, 24, math.degrees(a)))
    else:                   # washing out on a line, a crooked patch
        port(-2.2, 1.9); port(2.2, 1.9); s.box((0, 1.7, o + .04), (1.7, 1.9, .06), 'roof', rot=(0, 0, 6)); s.tube(bend([(-3.4, 1.0, o + .5), (0, .72, o + .7), (3.4, 1.0, o + .5)], 4), .015, 'iron', n=3)
        for k in range(5):
            x = -2.6 + 1.2 * k; s.sheet(lambda u, v, x=x: vec(x + (u - .5) * .7, .80 - .62 * v, o + .62 + .06 * math.sin(v * 5 + x)), 1, 2, .02, 'cloth' if k % 2 else 'cream')


@prop(T, 32)
def Rust_B(s):
    mats(s); panel(s, -4, 4, 0, G); beam(s, (-4, .18), (4, .18), .36, .14, 'roof', ends=False)
    for x in (-4, 0, 4):
        beam(s, (x, 0), (x, G), .40, .18, 'roof')


@prop(T, 32)
def Rust_C(s):
    mats(s); panel(s, -4, 4, 0, U); beam(s, (-4, .14), (4, .14), .30, .16, 'roof', ends=False)
    for x in (-4, 4):
        beam(s, (x, 0), (x, U), .40, .18, 'roof')


@prop(T, 64, n=5, ground=None)
def Rust_R(s, i):
    """0 a water tank on legs, 1 a smoking stack, 2 an organ of pipes, 3 a crooked cabin, 4 a dish and a tangle of cable."""
    mats(s); quad(s, (-4.1, .18, -4.1), (-4.1, .18, 4.1), (4.1, .18, 4.1), (4.1, .18, -4.1), 'roof')
    for k in range(4):
        with s.at((0, 0, 0), (0, 90 * k, 0)):
            beam(s, (-4.2, .05), (4.2, .05), .55, .16, 'roof', 4.0, ends=False)
    if i == 0:
        for a in range(4):
            s.tube([((-1.3 if a % 2 else 1.3), .1, (-1.3 if a < 2 else 1.3)), ((-.95 if a % 2 else .95), 2.0, (-.95 if a < 2 else .95))], .10, 'iron', n=5)
        s.lathe([(1.35, 1.9), (1.45, 2.0), (1.45, 4.1), (1.55, 4.15), (.8, 4.85), (.15, 5.15), (0, 5.2)], 'wall', n=12)
        for y in (2.3, 3.8):
            s.belt((0, y, 0), 1.46, 1.46, .16, .05, 'brass', n=12)
        s.tube(bend([(.9, 2.0, .9), (1.6, 1.2, 1.6), (2.4, .2, 2.4)], 4), .10, 'brass', n=6)
    elif i == 1:
        s.lathe([(1.0, .1), (.85, .8), (.62, 1.2), (.55, 5.6), (.78, 5.8), (.78, 6.1), (.56, 6.1)], 'iron', n=11, cap1='ember')
        for y, r in ((2.4, .61), (4.2, .59)):
            s.belt((0, y, 0), r, r, .22, .06, 'brass', n=11)
        for k in range(3):
            a = k * 2.094; s.tube([(.56 * math.sin(a), 4.2, .56 * math.cos(a)), (3.2 * math.sin(a), .2, 3.2 * math.cos(a))], .025, 'iron', n=3)
    elif i == 2:
        for k in range(5):
            h = 1.6 + .75 * k; x = -1.8 + .85 * k; s.tube([(x, .1, -.6), (x, h, -.6)], [.30, .30], 'brass', n=8, cap1='dark'); s.belt((x, h - .15, -.6), .31, .31, .16, .05, 'iron', n=8)
        s.tube(bend([(-2.0, .7, .5), (-.5, .75, .7), (1.4, .7, .5), (2.4, 1.0, -.4), (2.6, 2.4, -.8)], 7), .24, 'brass', n=7); s.box((-2.4, .8, 1.8), (1.6, 1.3, 1.2), 'roof')
    elif i == 3:
        with s.at((.3, .15, -.4), (0, 14, 6)):
            s.box((0, 1.45, 0), (4.4, 2.9, 3.8), 'wall', taper=(1.08, 1.05)); s.box((0, 3.05, 0), (5.2, .26, 4.6), 'roof', rot=(0, 0, 4)); [(panes(s, q * 1.1, 1.0, 1.1, 1.1, 2.02, 2, 2, 'port'), s.ringtube((q * 1.1, 1.55, 2.02), .60, .09, 'brass', n=10, k=4)) for q in (-1, 1)]; s.tube([(1.6, 3.1, -1.0), (1.7, 4.4, -1.0)], .16, 'iron', n=6, cap1='ember')
    else:
        s.tube([(0, .1, 0), (0, 1.9, 0)], [.22, .14], 'iron', n=6); P = euler(-50, 30, 0)
        with s.at((0, 2.4, 0), P):
            s.lathe([(0, 0), (.8, .10), (1.5, .42), (1.85, .80), (1.80, .84), (1.4, .50), (0, .12)], 'roof', n=13); s.tube([(0, .1, 0), (0, 1.3, 0)], .05, 'brass', n=4); s.blob((0, 1.35, 0), .12, 'neon', n=6, k=4)
        for x, z, h in ((-2.6, 2.2, 3.0), (2.4, -2.5, 2.4)):
            s.tube([(x, .1, z), (x, h, z)], .05, 'iron', n=4); [s.tube([(x - .5 + .1 * k, h - .3 * k, z), (x + .5 - .1 * k, h - .3 * k, z)], .02, 'iron', n=3) for k in range(3)]


@prop(T, 32, ground=None)
def Rust_P(s):
    """A plain roof, for the middle of a block: a plate, a hatch and a cowl."""
    mats(s); quad(s, (-4.1, .18, -4.1), (-4.1, .18, 4.1), (4.1, .18, 4.1), (4.1, .18, -4.1), 'roof')
    for k in range(4):
        with s.at((0, 0, 0), (0, 90 * k, 0)):
            beam(s, (-4.2, .05), (4.2, .05), .55, .16, 'roof', 4.0, ends=False)
    s.box((-1.4, .5, 1.2), (1.7, .7, 1.5), 'wall', taper=(.8, .9)); s.tube([(1.8, .1, -1.5), (1.8, 1.3, -1.5), (1.8, 1.7, -1.1)], [.30, .28, .40], 'brass', n=6, cap1='dark')


@prop(T, 64, ground=None)
def Rust_Sign(s):
    """A neon blade standing out over the street: its wall end at z 0, its middle at y 0, lit on both sides."""
    mats(s)
    for y in (-1.1, 1.1):
        s.tube([(0, y, 0), (0, y, .8)], .06, 'iron', n=4)
    with s.at((0, 0, 1.55), (0, 90, 0)):
        out = [(-.75, -1.35), (.75, -1.6), (.75, 1.35), (.30, 1.75), (-.75, 1.45)]; s.slab(out, .18, 'iron')
        for q in (-1, 1):
            card(s, [(a * .78, b * .82) for a, b in out], 'dark', at=(0, 0, q * .10), rot=(0, 0 if q < 0 else 180, 0), back=False)
            for k in range(4):
                y = 1.0 - .62 * k; pts = [[(-.35, .2), (.3, .2), (-.3, -.2), (.35, -.2)], [(-.35, -.2), (0, .22), (.35, -.2)], [(-.3, .2), (-.3, -.2), (.3, -.2), (.3, .2)], [(-.35, 0), (.35, 0)]][k]
                s.tube([(a, y + b, q * .15) for a, b in pts], .045, 'neon', n=4)


@prop(T, 48, ground=None)
def Rust_Pipe(s):
    """A brass riser up a corner, 4 m of it from y 0, a red valve at head height."""
    mats(s); s.paint('red', 'metal', C(.80, .16, .14))
    s.tube([(0, 0, .28), (.03, 2, .30), (0, 4, .28)], .17, 'brass', n=7)
    for y in (.5, 2.6):
        s.belt((0, y, .28), .18, .18, .14, .04, 'iron', n=7); s.box((0, y, .10), (.44, .14, .10), 'iron')
    s.ringtube((0, 1.55, .58), .26, .04, 'red', n=10, k=4); s.tube([(0, 1.55, .40), (0, 1.55, .60)], .04, 'iron', n=5)
    for k in range(3):
        a = k * math.pi / 3; s.tube([(.24 * math.cos(a), 1.55 + .24 * math.sin(a), .58), (-.24 * math.cos(a), 1.55 - .24 * math.sin(a), .58)], .02, 'red', n=3)
