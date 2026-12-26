"""World 2's hub, part 3 (family Archrock): the town's buildings. Each is modelled in its room's own frame: x along its front (to the right as you look at it from the
street), z in from the front wall, y 0 its floor; the street's planks are at y 0 too. The roof of one storey is the next one's street."""
import math

import numpy as np

from floors import Floor, rect
from land import cdt, hole, noise, panel, reveal
from people import dk, lt
from props import prop
from props_green import flower
from props_archrock import BANK, CELL, DEEP, F, FLOOR, FRONT, LEDGE, ROOMS, ROOST, SLOT, SOUTH, TAU, _band, mats
from props_starfall4 import DOOR, SEA, WALL_T
from props_archrock2 import star, wainscot
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec
from walls import Hole, along, beams, box_in, door, edge, fit, gaps, house, logs, wall, win

BASE = {1: BANK + .12, 2: LEDGE + .03, 3: ROOST + .03}          # the height of each storey's floors
NEXT = {1: LEDGE - BASE[1], 2: ROOST - BASE[2], 3: 7.6}         # ... and of the street on its roof, from there
STREET = 9.0                                    # how wide that street is


def size(name):
    if name in SOUTH:
        x0, x1, d = SOUTH[name]; return x1 - x0, d, 2
    q, st, z0, z1, d = ROOMS[name]; return z1 - z0, d, st


def notch(line, x0, x1, y):
    """A gap in a false front, for a way through on the roof behind it."""
    out, P = [], list(line)
    for (ax, ay), (bx, by) in zip(P, P[1:]):
        f = lambda x: ay + (by - ay) * (x - ax) / (bx - ax) if abs(bx - ax) > 1e-9 else by
        if not x0 < ax < x1:
            out.append((ax, ay))
        if ax <= x0 < bx:
            out += [(x0, f(x0)), (x0, y)]
        if ax < x1 <= bx:
            out += [(x1, y), (x1, f(x1))]
    if not x0 < P[-1][0] < x1:
        out.append(P[-1])
    else:
        out.append((P[-1][0], y))
    if x0 < P[0][0]:
        out = [(P[0][0], y)] + out
    return out


def prof(kind, w, y0, y1, n=7):
    """The line of a false front's top, left to right."""
    h = w / 2; d = y1 - y0
    if kind == 'flat':
        return [(-h, y1), (h, y1)]
    if kind == 'step':
        return [(-h, y0), (-h * .72, y0), (-h * .72, y0 + d * .45), (-h * .46, y0 + d * .45), (-h * .46, y1), (h * .46, y1), (h * .46, y0 + d * .45), (h * .72, y0 + d * .45), (h * .72, y0), (h, y0)]
    if kind == 'arch':
        return [(-h, y0), (-h * .70, y0)] + [(-h * .62 * math.cos(math.pi * k / n), y0 + .25 + (d - .25) * math.sin(math.pi * k / n)) for k in range(n + 1)] + [(h * .70, y0), (h, y0)]
    if kind == 'gable':
        return [(-h, y0), (-h * .80, y0), (-h * .80, y0 + .3), (0, y1), (h * .80, y0 + .3), (h * .80, y0), (h, y0)]
    if kind == 'mission':
        return [(-h, y0), (-h * .78, y0), (-h * .72, y0 + d * .16), (-h * .60, y0 + d * .22), (-h * .52, y0 + d * .44), (-h * .40, y0 + d * .52), (-h * .30, y0 + d * .80), (-h * .16, y0 + d * .95), (0, y1), (h * .16, y0 + d * .95), (h * .30, y0 + d * .80), (h * .40, y0 + d * .52), (h * .52, y0 + d * .44), (h * .60, y0 + d * .22), (h * .72, y0 + d * .16), (h * .78, y0), (h, y0)]
    if kind == 'barn':
        return [(-h, y0), (-h * .86, y0 + d * .12), (-h * .62, y0 + d * .66), (0, y1), (h * .62, y0 + d * .66), (h * .86, y0 + d * .12), (h, y0)]
    if kind == 'pueblo':
        return [(-h, y0 + d * .5), (-h * .74, y0 + d * .55), (-h * .72, y0 + d * .1), (-h * .30, y0), (-h * .28, y0 + d * .75), (-h * .1, y1), (h * .16, y0 + d * .92), (h * .18, y0 + d * .3), (h * .58, y0 + d * .24), (h * .60, y0 + d * .7), (h, y0 + d * .62)]
    if kind == 'crag':
        return [(-h + 2 * h * k / (2 * n), y0 + d * (.25 + .75 * noise(k * .83, 3.1, 0, 17)) * (.35 + .65 * math.sin(math.pi * k / (2 * n)) ** .5)) for k in range(2 * n + 1)]
    raise KeyError(kind)


def front(s, w, st, holes, top, cap='ttrim', t=.3, out='twall', inn='tpaper', H=7.1, plinth='tstone', **k):
    """The front wall: holes by x (left to right, as you face it), its top line, and the end of the street's planks behind it."""
    for o in holes:
        o.u = w / 2 - o.u
    wall(s, (w / 2, 0), (-w / 2, 0), H, 0, t, holes, out=out, inn=inn, ends=(.15, .15), profile=[(w / 2 - x, y) for x, y in top], cap=cap, **k)
    if plinth:
        for g0, g1 in gaps(-w / 2, w / 2, [(w / 2 - o.u - o.w / 2, w / 2 - o.u + o.w / 2) for o in holes if o.v < .05]):
            s.box(((g0 + g1) / 2, .12, -.05), (g1 - g0, .72, .14), plinth)
        s.box((0, -.13, -.03), (w, .26, .12), plinth)


def inner(s, w, d, H=7.1, skip='', paper='tpaper', ceil='tceil', z0=.3, **k):
    box_in(s, -w / 2 + .15, w / 2 - .15, z0, d, 0, H, paper, ceil, 's' + skip, **k)


def roof(s, w, st, z1=STREET + .1, mat='tdeck', sides=''):
    """The next storey's street, on this one's roof; sides: which of its walls stand clear (the side of a stairwell), w = left, e = right."""
    y = NEXT[st]; panel(s, [(-w / 2, .28), (w / 2, .28), (w / 2, z1), (-w / 2, z1)], [], lambda u, v: (u, y, v), mat, (3.2, 3.2), flip=True)
    for q, x in (('w', -w / 2), ('e', w / 2)):
        if q in sides:
            a, b = ((x, 0), (x, 14.0)) if q == 'w' else ((x, 14.0), (x, 0)); wall(s, a, b, y, -.15, .1, (), out='twall', inn=None)


def porch(s, x0, x1, y=3.5, deep=2.7, posts=None, mat='troof', slope=.45, wood='twood', post_=.16, gap=(), scallop=None, st=1):
    """A roof over the walk, on posts with brackets, and the planks under it. gap: (from, to) with no posts (a way in)."""
    w = x1 - x0; c = (x0 + x1) / 2; n = posts or max(2, round(w / 3.4) + 1)
    s.mesh(np.array([(x0 - .15, y + slope, -.02), (x1 + .15, y + slope, -.02), (x1 + .15, y, -deep - .2), (x0 - .15, y, -deep - .2)]), [(0, 1, 2, 3)], mat, orient=False); s.mesh(np.array([(x0 - .15, y + slope - .10, -.02), (x1 + .15, y + slope - .10, -.02), (x1 + .15, y - .10, -deep - .2), (x0 - .15, y - .10, -deep - .2)]), [(3, 2, 1, 0)], 'tceil', orient=False)
    s.box((c, y - .08, -deep - .19), (w + .3, .22, .07), wood); [s.mesh(np.array([(x, y + slope, -.02), (x, y, -deep - .2), (x, y - .10, -deep - .2), (x, y + slope - .10, -.02)]), [(0, 1, 2, 3) if x > c else (3, 2, 1, 0)], wood, orient=False) for x in (x0 - .15, x1 + .15)]
    s.box((c, y - .22, -deep), (w, .18, .16), wood)
    for k in range(n):
        x = x0 + .12 + (w - .24) * k / (n - 1)
        if any(a < x < b for a, b in gap):
            continue
        s.box((x, (y - .3) / 2, -deep), (post_, y - .3, post_), wood); s.box((x, .16, -deep), (post_ + .10, .32, post_ + .10), wood)
        for q in (-1, 1):
            if x0 - .1 < x + q * .5 < x1 + .1:
                s.box((x + q * .28, y - .52, -deep), (.10, .72, .10), wood, rot=(0, 0, q * -45))
    if scallop:
        m = round(w / .55)
        for k in range(m):
            x = x0 + w * (k + .5) / m; s.slab([(-w / m / 2, 0), (w / m / 2, 0), (w / m / 2, -.24), (0, -.40), (-w / m / 2, -.24)], .03, scallop, c=(x, y - .16, -deep - .24))


def planks(s, x0, x1, deep=3.0, y=0.0, mat='tdeck'):
    """The boardwalk before a house."""
    panel(s, [(x0, -deep), (x1, -deep), (x1, .02), (x0, .02)], [], lambda u, v: (u, y, v), mat, (3.2, 0), flip=True); s.mesh(np.array([(x0, y - .3, -deep), (x0, y, -deep), (x1, y, -deep), (x1, y - .3, -deep)]), [(0, 1, 2, 3)], 'twood', orient=False)
    [s.mesh(np.array([(x, y - .3, -deep), (x, y, -deep), (x, y, .02), (x, y - .3, .02)]), [(0, 1, 2, 3) if x > (x0 + x1) / 2 else (3, 2, 1, 0)], 'twood', orient=False) for x in (x0, x1)]


def signboard(s, x, y, w, h, z=-.12, mat='paint', trim='gold'):
    """Somewhere for the game to write a name."""
    s.box((x, y, z), (w, h, .10), mat); [s.box((x, y + q * h / 2, z - .02), (w + .12, .10, .14), trim) for q in (-1, 1)]; [s.box((x + q * w / 2, y, z - .02), (.10, h + .1, .14), trim) for q in (-1, 1)]


def vigas(s, w, y, n, out=.9, r=.13, skip=()):
    """Beam ends standing out of an adobe front."""
    for k in range(n):
        x = -w / 2 + w * (k + .5) / n
        if not any(a < x < b for a, b in skip):
            s.tube([(x, y, .1), (x, y, -out)], [r, r * .92], 'pole', n=6)


def cave(s, w, d, h, n=3.0, rough_=.55, seed=0, lamps=(), mat=None, z0=.3, floor=0.0):
    """The inside of a room hollowed out of the rock: its mouth fills the front wall's w x h, its far end is d in."""
    p = 2 / n; A = np.linspace(0, math.pi, 21); S = [0, .08, .18, .30, .44, .58, .72, .85, .94, 1]; rows = []
    for t in S:
        z = math.sin(t * math.pi / 2) ** p if t else 0; r = max(0, 1 - z ** n) ** (1 / n); row = []
        for a in A:
            x, y = w / 2 * r * math.copysign(abs(math.cos(a)) ** p, math.cos(a)), h * r * abs(math.sin(a)) ** p; P = np.array([x, y, z0 + (d - z0) * z]); k = min(1, t * 7) * min(1, y / 1.5) * (0 if t == 1 else 1); g = k * rough_ * (1.9 * noise(x * .28, y * .42, P[2] * .28, 60 + seed) + (.55 if int(y * 1.1) % 3 == 1 else 0) - .5); c = np.array([0, h * .35, d * .45]) - P; c /= np.linalg.norm(c); row.append(P + c * g)
        rows.append(row)
    m = len(A); V = np.array(rows).reshape(-1, 3); by = {}; mid = np.array([0, h * .3, d * .45])
    for a in range(len(S) - 1):
        for b in range(m - 1):
            f = (a * m + b, a * m + b + 1, (a + 1) * m + b + 1, (a + 1) * m + b); q = np.cross(V[f[2]] - V[f[0]], V[f[3]] - V[f[1]]); c = V[list(f)].mean(0)
            if q @ (mid - c) < 0:
                f = f[::-1]
            by.setdefault(mat or _band(c[1] + 7.5 + seed), []).append(f)
    for k, fs in by.items():
        s.mesh(V, fs, k, orient=False)


# ------------------------------------------------------------------ Main Street, on the west bank
def H_(kind, x, v, w, h, arch=0.0, **k):
    return Hole(kind, x, v, w, h, arch, **k)


@prop(F, 64, ground=None)
def ShellStore(s):
    """The Quickwater General Store: cream clapboard, a stepped front, windows full of things. Slots Paint (its board), Fabric (the awning's edge)."""
    mats(s, 8); w, d, st = size('Store'); front(s, w, st, [door(0, 2.4, 3.0, 0, hood=1), H_('big', -4.9, .75, 4.6, 2.35), H_('big', 4.9, .75, 4.6, 2.35)] + [win(x, 4.55, 1.1, 1.7, 0, shut='paint', hood=1) for x in (-5.6, 0, 5.6)], prof('step', w, 8.7, 11.4), frame='twood')
    inner(s, w, d); roof(s, w, st); porch(s, -w / 2 + .3, w / 2 - .3, 3.75, 2.8, gap=((-1.6, 1.6),), scallop='cloth'); planks(s, -w / 2, w / 2, 3.1); signboard(s, 0, 9.9, 7.0, 1.3); beams(s, -w / 2 + .15, w / 2 - .15, 7.1, .8, d - .4, 5, .24, .30)
    [s.box((x, 8.75, -.18), (.34, .5, .4), 'twood') for x in np.linspace(-w / 2 + .5, w / 2 - .5, 8)]


@prop(F, 64, ground=None)
def ShellBarber(s):
    """The Looking Glass: a barber's, a photographer's and a dentist's nobody uses. Red and white, a round-headed front with a great comb and scissors. Slot Paint."""
    mats(s, 8); w, d, st = size('Barber'); front(s, w, st, [door(-4.6, 1.6, 2.9, .5, hood=1), H_('big', .8, .7, 5.4, 2.6, .5), win(5.9, .9, 1.5, 2.3, .5)] + [win(x, 4.7, 1.2, 1.6, .5) for x in (-5.0, -1.7, 1.7, 5.0)], prof('arch', w, 8.8, 11.9), frame='twood')
    inner(s, w, d); roof(s, w, st); porch(s, -w / 2 + .3, w / 2 - .3, 3.85, 2.8, gap=((-5.8, -3.4),), mat='tcopper'); planks(s, -w / 2, w / 2, 3.1); signboard(s, 0, 8.4, 6.4, 1.1); logs_ = None
    for a in (28, -28):                         # scissors over the board
        with s.at((0, 10.15, -.16), (0, 0, a)):
            s.box((0, .55, 0), (.16, 1.5, .07), 'steel'); s.ringtube((0, -.55, 0), .30, .07, 'gold', n=9, k=4)
    s.blob((0, 10.2, -.24), .10, 'gold', n=7, k=4); beams(s, -w / 2 + .15, w / 2 - .15, 7.1, .8, d - .4, 4, .24, .30)


@prop(F, 64, ground=None)
def ShellSaddler(s):
    """The Saddler & Outfitter: brown boards, a hide-shaped board on its gable, an upstairs gallery. Slots Paint, Fabric."""
    mats(s, 8); w, d, st = size('Saddler'); front(s, w, st, [door(0, 2.2, 2.9, 0, hood=1), H_('big', -4.6, .8, 3.8, 2.2), H_('big', 4.6, .8, 3.8, 2.2), win(-3.2, 4.4, 1.1, 1.8, 0, shut='paint'), win(3.2, 4.4, 1.1, 1.8, 0, shut='paint'), win(0, 4.4, 1.1, 1.8, 0, shut='paint')], prof('gable', w, 8.6, 11.8), frame='twood')
    inner(s, w, d); roof(s, w, st, sides='w'); porch(s, -w / 2 + .3, w / 2 - .3, 3.65, 2.8, gap=((-1.5, 1.5),)); planks(s, -w / 2, w / 2, 3.1); beams(s, -w / 2 + .15, w / 2 - .15, 7.1, .8, d - .4, 5, .24, .30)
    s.slab([(0, 1.15), (.5, .95), (1.5, 1.25), (1.9, .85), (1.25, .45), (1.3, -.35), (1.75, -.95), (1.35, -1.2), (.6, -.85), (0, -1.35), (-.6, -.85), (-1.35, -1.2), (-1.75, -.95), (-1.3, -.35), (-1.25, .45), (-1.9, .85), (-1.5, 1.25), (-.5, .95)], .10, 'hide', c=(0, 9.7, -.14)); signboard(s, 0, 7.95, 7.4, .95, -.16)


@prop(F, 64, ground=None)
def ShellWand(s):
    """The Wandsmith's: indigo boards gone crooked, a round window like an eye, stars nailed on, a chimney with ideas of its own. Slots Paint, Glow, Glass."""
    mats(s, 8); w, d, st = size('Wand'); front(s, w, st, [door(-3.4, 1.6, 2.9, .6), H_('big', 2.0, .8, 5.2, 2.3, .7, grid=(5, 2)), H_('win', 0, 4.5, 2.2, 2.2, 1.1, grid=(4, 3)), win(-4.4, 4.7, .9, 1.6, .4), win(4.4, 4.7, .9, 1.6, .4)], prof('mission', w, 8.6, 12.4), frame='twood')
    inner(s, w, d); roof(s, w, st); porch(s, -w / 2 + .3, w / 2 - .3, 3.8, 2.8, gap=((-4.6, -2.2),), mat='tcopper'); planks(s, -w / 2, w / 2, 3.1); signboard(s, 0, 8.05, 5.6, .95, -.16)
    for x, y, r, a in ((0, 10.6, .85, 0), (-2.3, 9.75, .42, 14), (2.3, 9.75, .42, -14), (-3.9, 9.1, .28, 30), (3.9, 9.1, .28, -30), (0, 9.25, .24, 0)):
        s.slab(star(r), .09, 'gold', c=(x, y, -.10), rot=(0, 0, a))
    s.blob((0, 10.6, -.18), (.26, .26, .12), 'spirit', n=7, k=4); beams(s, -w / 2 + .15, w / 2 - .15, 7.1, .8, d - .4, 4, .26, .34)


@prop(F, 64, ground=None)
def ShellAssay(s):
    """The Assay Office: the only stone front in the row, columns and a pediment like a bank that means it. Slot Paint."""
    mats(s, 8); w, d, st = size('Assay'); front(s, w, st, [door(0, 1.9, 3.2, .7), win(-4.4, .9, 1.7, 2.6, .6, grid=(3, 3)), win(4.4, .9, 1.7, 2.6, .6, grid=(3, 3)), win(-4.4, 4.7, 1.3, 1.6), win(0, 4.7, 1.3, 1.6), win(4.4, 4.7, 1.3, 1.6)], prof('gable', w, 8.9, 11.6), out='tstone', frame='twood')
    inner(s, w, d); roof(s, w, st, sides='e'); planks(s, -w / 2, w / 2, 3.1, mat='tpave')
    for x in (-6.3, -2.2, 2.2, 6.3):
        s.box((x, .3, -.9), (.95, .6, .95), 'tstone'); s.tube([(x, .6, -.9), (x, .75, -.9), (x, 3.4, -.9), (x, 6.6, -.9), (x, 6.75, -.9)], [.40, .33, .33, .28, .40], 'ttrim', n=9); s.box((x, 6.95, -.9), (.85, .4, .85), 'ttrim')
    s.box((0, 7.35, -.75), (w, .5, 1.5), 'ttrim'); s.box((0, 7.72, -.80), (w + .3, .26, 1.7), 'twood'); signboard(s, 0, 7.36, 6.6, .42, -1.54, trim='gold'); s.ringtube((0, 9.9, -.12), .72, .10, 'gold', n=12, k=4); [s.box((0, 9.9, -.12), (1.2, .09, .06), 'gold', rot=(0, 0, a)) for a in (0, 60, 120)]
    beams(s, -w / 2 + .15, w / 2 - .15, 7.1, .8, d - .4, 4, .28, .34)


@prop(F, 64, ground=None)
def ShellMarshal(s):
    """The Marshal's office: thick adobe, barred windows, a star as big as a cartwheel. Slot Paint."""
    mats(s, 8); w, d, st = size('Marshal'); H = [door(-1.2, 1.9, 3.0, 0, hood=1), win(-5.6, 1.1, 1.7, 1.9, grid=(6, 1)), win(3.4, 1.1, 2.2, 1.9, grid=(3, 2)), win(7.2, 1.5, 1.4, 1.3, grid=(5, 1)), win(-5.6, 4.8, 1.1, 1.4), win(1.0, 4.8, 1.1, 1.4), win(6.4, 4.8, 1.1, 1.4)]
    front(s, w, st, H, prof('step', w, 8.6, 10.6), out='tadobe', frame='twood'); inner(s, w, d); roof(s, w, st, sides='w'); porch(s, -7.6, 5.6, 3.7, 2.8, gap=((-2.5, .3),)); planks(s, -w / 2, w / 2, 3.1); vigas(s, w, 7.5, 13); signboard(s, -1.0, 8.55, 7.2, .95, -.18)
    s.slab(star(1.0, 5, .5), .12, 'gold', c=(0, 9.75, -.14)); [s.blob((1.0 * math.sin(a) * 1.0, 9.75 + math.cos(a), -.16), .13, 'gold', n=6, k=4) for a in np.linspace(0, TAU, 6)[:-1]]; beams(s, -w / 2 + .15, w / 2 - .15, 7.1, .8, d - .4, 6, .28, .32)


# ------------------------------------------------------------------ the east bank
@prop(F, 64, ground=None)
def ShellBarn(s):
    """The livery barn: red boards, a way in you could drive a stagecoach through, a hay door over it with a hoist. Slots Paint, Fabric."""
    mats(s, 8); w, d, st = size('Barn'); front(s, w, st, [H_('gap', 0, 0, 5.6, 4.9, b=.24), H_('gap', 0, 5.35, 2.4, 1.6, b=.16), door(-9.4, 1.4, 2.6), win(-6.0, 1.3, 1.3, 1.3), win(6.0, 1.3, 1.3, 1.3), win(9.6, 1.3, 1.3, 1.3), win(-9.0, 4.7, 1.2, 1.2), win(9.0, 4.7, 1.2, 1.2)], prof('barn', w, 8.6, 13.0), frame='twood', plinth='tstone')
    inner(s, w, d, ceil='tceil'); roof(s, w, st, sides='w')
    for q in (-1, 1):                           # its doors, rolled back, crossed with white
        c = q * 4.55; s.box((c, 2.45, -.14), (2.9, 4.8, .10), 'paint'); [s.box((c + dx, 2.45 + dy, -.22), sz, 'twood', rot=(0, 0, a)) for dx, dy, sz, a in ((0, 2.3, (2.9, .2, .08), 0), (0, -2.3, (2.9, .2, .08), 0), (-1.35, 0, (.2, 4.8, .08), 0), (1.35, 0, (.2, 4.8, .08), 0), (0, 0, (.2, 5.2, .07), 29), (0, 0, (.2, 5.2, .07), -29))]
    s.box((0, 5.02, -.24), (12.4, .12, .10), 'iron'); s.box((0, 10.9, -.9), (.30, .34, 2.4), 'twood'); s.ringtube((0, 10.5, -1.8), .24, .06, 'iron', n=9, k=4); s.tube([(0, 10.3, -1.8), (.05, 8.4, -1.8)], .03, 'rope', n=3); s.ringtube((.05, 8.2, -1.8), .16, .05, 'iron', n=7, k=3, arc=270)
    signboard(s, 0, 8.7, 8.4, 1.0, -.16); [s.box((q * w * .43, 7.6, -.1), (.3, .3, .3), 'twood') for q in (-1, 1)]
    for z in (3.4, 7.0, 10.6):                  # its frame
        for q in (-1, 1):
            s.box((q * 7.4, 3.55, z), (.34, 7.1, .34), 'twood'); [s.box((q * 7.4 + k * .75, 6.0, z), (.18, 2.1, .18), 'twood', rot=(0, 0, k * -45)) for k in (-1, 1)]
        s.box((0, 6.85, z), (w - .3, .42, .34), 'twood')


@prop(F, 64, ground=None)
def ShellGames(s):
    """The Sidewinder: every game in the canyon, three wide arches, bulbs, and the snake it's named after asleep along the top. Slots Paint, Glow."""
    mats(s, 8); w, d, st = size('Games'); front(s, w, st, [H_('gap', 0, 0, 4.4, 4.2, 1.5, b=.2), H_('big', -6.9, .6, 4.6, 3.3, 1.4, grid=(3, 1)), H_('big', 6.9, .6, 4.6, 3.3, 1.4, grid=(3, 1))] + [H_('win', x, 5.0, 1.4, 1.4, .7, grid=(2, 2)) for x in (-8.4, -5.0, 5.0, 8.4)], prof('arch', w, 8.7, 11.0), frame='twood')
    inner(s, w, d); roof(s, w, st, sides='e'); planks(s, -w / 2, w / 2, 3.1); signboard(s, 0, 7.6, 8.6, 1.5, -.18)
    for k in range(26):
        x = -4.2 + 8.4 * k / 25; [s.blob((x, y, -.28), .07, 'glow', n=5, k=3) for y in (6.82, 8.38)]
    P = bend([(-10.4, 8.9, -.25), (-8.6, 9.5, -.35), (-6.8, 9.0, -.2), (-4.8, 10.2, -.35), (-2.4, 11.0, -.3), (.4, 11.5, -.35), (3.2, 11.1, -.3), (5.4, 10.1, -.4), (7.2, 9.2, -.3), (8.8, 9.7, -.45), (9.8, 10.5, -.7)], 34); n = len(P)
    s.tube(P, [.06 + .34 * min(1, k / 9) * (1 if k < n - 4 else .85) for k in range(n)], 'paint', n=8); [s.belt(tuple(P[k]), .40 * min(1, k / 9), .40 * min(1, k / 9), .20, .02, 'gold', n=8, tilt=(0, 0, 90)) for k in range(6, n - 3, 3)]
    s.blob((10.1, 10.8, -.85), (.55, .34, .48), 'paint', n=9, k=5); [s.blob((10.2 + .0, 11.02, -1.15 + q * .0), (.10, .10, .06), 'spirit', n=6, k=3) for q in (0,)]; [s.tube([(10.5, 10.75, -1.0), (10.95, 10.72, -1.15), (11.2, 10.72 + q * .12, -1.2)], .025, 'red', n=3) for q in (-1, 1)]; [s.ringtube((-10.5 - .14 * k, 8.85 - .03 * k, -.25), .10 - .012 * k, .05, 'gold', n=6, k=3, rot=(0, 90, 0)) for k in range(4)]
    beams(s, -w / 2 + .15, w / 2 - .15, 7.1, .8, d - .4, 5, .26, .34)


@prop(F, 64, ground=None)
def ShellFossil(s):
    """The Bone Room, under the arch's foot: a front of rough stone, and the jaws of what they found when they dug the cellar for a door. Slot Glow."""
    mats(s, 8); w, d, st = size('Fossil'); front(s, w, st, [H_('bare', 0, 0, 5.4, 4.6, 2.6), H_('win', -9.0, 1.0, 2.6, 3.0, 1.3, grid=(3, 3)), H_('win', 9.0, 1.0, 2.6, 3.0, 1.3, grid=(3, 3)), H_('win', -5.0, 5.0, 1.3, 1.3, .6), H_('win', 5.0, 5.0, 1.3, 1.3, .6)], prof('crag', w, 8.2, 10.6), out='tstone', frame='bone', cap='trock2')
    inner(s, w, d, paper='tpaper'); roof(s, w, st, sides='w'); planks(s, -w / 2, w / 2, 3.1, mat='tpave'); signboard(s, 0, 7.4, 6.4, 1.0, -.2)
    for q in (-1, 1):                           # the jaws: a bone round the way in, teeth all along it
        P = bend([(q * 3.3, -.1, -.7), (q * 3.15, 1.6, -.6), (q * 2.95, 3.0, -.6), (q * 2.2, 4.4, -.8), (q * .9, 5.25, -1.1), (0, 5.45, -1.2)], 12); s.tube(P, [.52, .50, .46, .42, .40, .42, .45, .48, .52, .55, .58, .6, .6], 'bone', n=8)
        for k in range(1, 11):
            p = np.array(P[k]); c = np.array([0, 2.2, -.7]); o = c - p; o[2] = 0; o /= np.linalg.norm(o); L_ = .62 + .28 * math.sin(k * 1.7); s.spike(p + o * .3, p + o * (.3 + L_), .17, 'bone', n=6, steps=2, curl=(0, -.06, 0))
        s.blob((q * 1.5, 5.75, -1.0), (.62, .42, .5), 'bone', n=8, k=5); s.blob((q * 1.62, 5.72, -1.42), (.26, .22, .14), 'night', n=8, k=4); s.blob((q * 1.62, 5.70, -1.50), (.10, .10, .06), 'spirit', n=6, k=3); s.spike((q * 2.1, 6.0, -.8), (q * 3.6, 6.9, -.5), .34, 'bone', n=7, curl=(0, .35, 0), steps=4)
    beams(s, -w / 2 + .15, w / 2 - .15, 7.1, .8, d - .4, 6, .3, .36)


@prop(F, 64, ground=None)
def ShellWardrobe(s):
    """The Silver Spur Wardrobe: a costume house that came with a travelling theatre and stayed. Pink, white, curly. Slots Paint, Fabric."""
    mats(s, 8); w, d, st = size('Wardrobe'); front(s, w, st, [H_('gap', 0, 0, 3.2, 3.8, 1.4, b=.2), H_('big', -5.8, .8, 3.8, 2.9, 1.0), H_('big', 5.8, .8, 3.8, 2.9, 1.0)] + [win(x, 4.9, 1.1, 1.7, .55, shut='paint') for x in (-7.0, -3.6, 3.6, 7.0)], prof('mission', w, 8.6, 12.2), frame='twood')
    inner(s, w, d); roof(s, w, st, sides='w'); planks(s, -w / 2, w / 2, 3.1); signboard(s, 0, 8.4, 6.6, 1.0, -.16); beams(s, -w / 2 + .15, w / 2 - .15, 7.1, .8, d - .4, 5, .24, .30)
    for x, z_ in ((-5.8, 0), (5.8, 0)):         # striped blinds over the windows
        s.sheet(lambda u, v, x=x: vec(x + (u - .5) * 4.6, 4.25 - .85 * v, -.05 - 1.5 * v), 10, 2, .04, 'cloth'); [s.slab([(-.23, 0), (.23, 0), (.23, -.18), (0, -.32), (-.23, -.18)], .03, 'paint', c=(x - 2.07 + .46 * k, 3.40, -1.56)) for k in range(10)]
    for q in (-1, 1):                           # a mask either side, one laughing and one not
        with s.at((q * 2.2, 10.0, -.16)):
            s.slab([(-.55, .62), (0, .74), (.55, .62), (.52, 0), (.30, -.52), (0, -.72), (-.30, -.52), (-.52, 0)], .12, 'gold', bulge=.10); [s.blob((e * .22, .18, -.17), (.13, .06, .05), 'night', n=6, k=3) for e in (-1, 1)]; s.tube([(-.28, -.22 + q * .06, -.17), (0, -.22 - q * .10, -.19), (.28, -.22 + q * .06, -.17)], .045, 'night', n=4)


# ------------------------------------------------------------------ the high street, on the ledge
@prop(F, 64, ground=None)
def ShellKitchen(s):
    """Grandma Juniper's Kitchen: pink adobe, three round arches open to the street, blue doors, peppers drying. Slots Paint, Fabric."""
    mats(s, 8); w, d, st = size('Kitchen'); front(s, w, st, [H_('gap', x, 0 if x == 0 else .9, 3.6, 3.7 if x == 0 else 2.8, 1.8, b=.16) for x in (-5.4, 0, 5.4)] + [win(x, 5.2, .9, 1.2) for x in (-6.4, -2.2, 2.2, 6.4)], prof('pueblo', w, 8.5, 9.9), out='tadobe', frame='tadobe', cap='tadobe')
    inner(s, w, d, paper='tpaper', skip='c'); panel(s, [(-w / 2 + .15, .3), (w / 2 - .15, .3), (w / 2 - .15, d), (-w / 2 + .15, d)], [], lambda u, v: (u, 7.1, v), 'tceil', (3, 3)); roof(s, w, st); vigas(s, w, 7.7, 12); logs(s, -w / 2 + .1, w / 2 - .1, 7.1, .6, d - .3, 9); signboard(s, 0, 6.6, 6.2, .85, -.16)


@prop(F, 64, ground=None)
def ShellPress(s):
    """The Archrock Echo: newspaper, print shop, paint shop. Ochre adobe, a wide studio window. Slots Paint, Fabric."""
    mats(s, 8); w, d, st = size('Press'); front(s, w, st, [door(-5.2, 1.7, 2.9, 0, hood=1), H_('big', 1.8, .8, 8.2, 3.6, grid=(6, 1))] + [win(x, 5.3, 1.0, 1.2) for x in (-5.2, -1.8, 1.8, 5.2)], prof('flat', w, 8.6, 8.8), out='tadobe', frame='twood', cap='tadobe')
    inner(s, w, d); roof(s, w, st, sides='e'); vigas(s, w, 7.6, 11); signboard(s, 0, 7.0, 7.0, .8, -.18); logs(s, -w / 2 + .1, w / 2 - .1, 7.1, .6, d - .3, 8)


@prop(F, 64, ground=None)
def ShellLodge(s):
    """The Story Well: the town's library, a hall the water hollowed out long ago. Its front is carved, and the carvings glow. Slot Glow."""
    mats(s, 8); w, d, st = size('Lodge'); front(s, w, st, [H_('gap', 0, 0, 3.4, 4.3, 1.7, b=.3), H_('win', -5.0, 1.2, 1.7, 2.6, .85, grid=(2, 3)), H_('win', 5.0, 1.2, 1.7, 2.6, .85, grid=(2, 3))], notch(prof('crag', w, 8.5, 9.8, 5), w / 2 - 2.3, w, NEXT[2]), out='trock', frame='ttrim', cap='trock2', inn='trock', plinth=None)
    cave(s, w - .3, d, 7.1, 3.4, .5, 1); roof(s, w, st, sides='w'); glyphs(s, [(-3.0, 5.6, 0), (-1.0, 6.2, 1), (1.0, 6.2, 2), (3.0, 5.6, 3), (-3.1, 3.4, 4), (3.1, 3.4, 5)], -.06, .8)


def glyphs(s, places, z, k=1.0, mat='spirit'):
    """Pictures pecked in the rock that glow: a sun, a river, a fish, a hand, a spiral, a lizard."""
    for x, y, g in places:
        with s.at((x, y, z), (0, 0, 0), k):
            t = lambda P, r=.05: s.tube([(a, b, 0) for a, b in P], r, mat, n=4, flat=(1, .5))
            if g % 6 == 0:
                s.ringtube((0, 0, 0), .34, .05, mat, n=10, k=4); [t([(.46 * math.cos(a), .46 * math.sin(a)), (.70 * math.cos(a), .70 * math.sin(a))]) for a in np.linspace(0, TAU, 9)[:-1]]
            elif g % 6 == 1:
                [t([(-.7 + .2 * i, y_ + .12 * (-1) ** i) for i in range(8)]) for y_ in (-.3, 0, .3)]
            elif g % 6 == 2:
                t([(-.6, 0), (-.25, .28), (.2, .22), (.45, 0), (.2, -.22), (-.25, -.28), (-.6, 0)]); t([(.45, 0), (.72, .26), (.72, -.26), (.45, 0)]); s.blob((-.3, .04, 0), .05, mat, n=5, k=3)
            elif g % 6 == 3:
                s.blob((0, -.16, 0), (.26, .28, .05), mat, n=8, k=4); [t([(.05 * f, .05), (.17 * f, .55 - .06 * abs(f))], .055) for f in (-1.6, -.5, .6, 1.6)]; t([(-.2, -.2), (-.52, .10)], .055)
            elif g % 6 == 4:
                t([(.06 * a * math.cos(a), .06 * a * math.sin(a)) for a in np.linspace(0, 3.6 * math.pi, 22)])
            else:
                t([(0, .62), (0, -.25), (.10, -.5), (-.05, -.78)], .06); s.blob((0, .66, 0), (.13, .16, .05), mat, n=6, k=3); [t([(0, y_), (q * .34, y_ + .10), (q * .42, y_ + r_)], .045) for q in (-1, 1) for y_, r_ in ((.32, .36), (-.18, -.22))]


@prop(F, 64, ground=None)
def ShellMusic(s):
    """The Singing Cave: the wind plays it, and so can you. A wide mouth, organ pipes of rock beside it. Slots Glow, Fabric."""
    mats(s, 8); w, d, st = size('Music'); front(s, w, st, [H_('gap', 0, 0, 6.4, 4.8, 2.4, b=.3), H_('win', -6.6, 1.4, 1.8, 2.8, .9, grid=(2, 3)), H_('win', 6.6, 1.4, 1.8, 2.8, .9, grid=(2, 3))], notch(prof('crag', w, 8.5, 9.9, 6), -w, -w / 2 + 2.3, NEXT[2]), out='trock', frame='ttrim', cap='trock2', inn='trock', plinth=None)
    cave(s, w - .3, d, 7.1, 3.2, .5, 4); roof(s, w, st, sides='e'); glyphs(s, [(-3.9, 5.7, 1), (0, 6.3, 0), (3.9, 5.7, 1)], -.06, .8)
    for q in (-1, 1):
        for k in range(5):
            x = q * (3.9 + .52 * k) if k < 3 else q * (8.0 + .42 * (k - 3)); h = 3.2 - .5 * k + (.9 if k > 2 else 0); s.tube([(x, -.1, -.45), (x, h * .6, -.42), (x, h, -.38)], [.27, .22, .20], 'trock2', n=7); s.blob((x, h, -.38), (.16, .05, .16), 'night', n=7, k=3)


@prop(F, 64, ground=None)
def ShellBath(s):
    """The Hot Spring: painted tiles, three arches, steam at every crack. Slots Paint, Fabric."""
    mats(s, 8); w, d, st = size('Bath'); front(s, w, st, [H_('gap', 0, 0, 3.8, 4.4, 1.9, b=.24)] + [H_('gap', x, 1.0, 3.0, 3.0, 1.5, b=.2) for x in (-9.0, -4.8, 4.8, 9.0)], prof('mission', w, 8.5, 11.8), out='tadobe', frame='ttile', cap='ttile', inn='tpaper')
    cave(s, w - .3, d, 7.1, 3.6, .5, 7); roof(s, w, st, sides='w'); signboard(s, 0, 7.3, 7.0, 1.0, -.18)
    for g0, g1 in ((-13.0, -1.95), (1.95, 13.0)):
        panel(s, [(g0, 0), (g1, 0), (g1, .95), (g0, .95)], [], lambda u, v: (u, v, -.06), 'ttile', (3, 0), flip=True); s.box(((g0 + g1) / 2, .98, -.10), (g1 - g0, .10, .20), 'ttrim')
    for k in range(3):                          # a shell over the door
        s.ringtube((0, 9.6, -.10), .5 + .32 * k, .07, 'gold', n=10, k=4, arc=180)
    [s.tube([(0, 9.6, -.10), (1.2 * math.cos(a), 9.6 + 1.2 * math.sin(a), -.12)], .05, 'gold', n=4) for a in np.linspace(.2, math.pi - .2, 6)]


@prop(F, 64, ground=None)
def ShellDepot(s):
    """Archrock's depot: green and cream boards, a long canopy over the platform, a clock turret that's always two minutes behind. Slots Paint, Glass, Glow."""
    mats(s, 8); w, d, st = size('Depot'); front(s, w, st, [H_('gap', 0, 0, 3.0, 3.6, 0, b=.2), H_('big', -5.6, .9, 3.6, 2.5, .7), H_('big', 5.6, .9, 3.6, 2.5, .7), door(-9.6, 1.3, 2.7), win(9.6, 1.0, 1.2, 1.9)] + [win(x, 5.1, 1.2, 1.2, .5) for x in (-8.2, -4.2, 4.2, 8.2)], notch(prof('gable', w, 8.6, 10.6), -w, -w / 2 + 2.3, NEXT[2]), frame='twood')
    inner(s, w, d); roof(s, w, st, sides='e'); porch(s, -w / 2 + .2, w / 2 - .2, 4.25, 3.4, posts=7, mat='tcopper', slope=.4, scallop='paint', post_=.20); signboard(s, 0, 7.4, 6.0, 1.0, -.16); beams(s, -w / 2 + .15, w / 2 - .15, 7.1, .8, d - .4, 6, .26, .34)
    y = 9.8; s.box((0, y + .9, .5), (3.0, 3.0, 2.2), 'twall'); [s.box((q * 1.5, y + .9, .5 + e * 1.1), (.24, 3.1, .24), 'twood') for q in (-1, 1) for e in (-1, 1)]; s.box((0, y + 2.45, .5), (3.6, .24, 2.8), 'twood')
    s.rings([[(q * a, y + h, .5 + e * b) for q, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for a, b, h in ((1.8, 1.4, 2.5), (1.1, .85, 3.5), (.12, .10, 5.0))], 'tcopper', crease=20); s.tube([(0, y + 4.9, .5), (0, y + 6.1, .5)], .05, 'gold', n=4); s.slab([(0, .2), (.6, .05), (.6, -.05), (0, -.2), (-.5, -.25), (-.35, 0), (-.5, .25)], .05, 'gold', c=(0, y + 5.7, .5))
    s.tube([(0, y + .95, -.64), (0, y + .95, -.74)], [1.02, 1.02], 'gold', n=16); s.tube([(0, y + .95, -.70), (0, y + .95, -.78)], [.90, .90], 'glass', n=16); [s.box((.72 * math.sin(a), y + .95 + .72 * math.cos(a), -.80), (.06, .16, .03), 'night', rot=(0, 0, -math.degrees(a))) for a in np.linspace(0, TAU, 13)[:-1]]; s.box((-.12, y + 1.15, -.81), (.09, .56, .03), 'night', rot=(0, 0, 32)); s.box((.22, y + 1.2, -.82), (.06, .78, .03), 'night', rot=(0, 0, -42))


@prop(F, 64, ground=None)
def ShellGarden(s):
    """The glass garden: iron ribs, panes, and a roof you can look down through from the street above. Slots Glass, Paint."""
    mats(s, 8); w, d, st = size('Garden'); front(s, w, st, [H_('gap', 0, 0, 3.0, 3.8, 1.5, b=.14)] + [H_('win', x, .8, 2.6, 5.4, 1.3, grid=(3, 6), b=.10) for x in (-7.2, -4.1, 4.1, 7.2)] + [H_('win', 0, 4.5, 3.0, 2.1, .9, grid=(4, 2), b=.10)], notch(prof('arch', w, 8.5, 9.9), w / 2 - 2.3, w, NEXT[2]), out='tmetal', frame='iron', cap='iron', inn='tmetal', plinth='tstone')
    X = rect(-6.6, 6.6, 1.6, 7.4); box_in(s, -w / 2 + .15, w / 2 - .15, .3, d, 0, 7.1, 'tpaper', 'tceil', 'sc'); panel(s, [(-w / 2 + .15, .3), (w / 2 - .15, .3), (w / 2 - .15, d), (-w / 2 + .15, d)], [X], lambda u, v: (u, 7.1, v), 'tceil', (3, 3)); y = NEXT[st]
    panel(s, [(-w / 2, .28), (w / 2, .28), (w / 2, STREET + .1), (-w / 2, STREET + .1)], [X], lambda u, v: (u, y, v), 'tdeck', (3.2, 3.2), flip=True)
    for a, b in zip(X, X[1:] + X[:1]):
        s.mesh(np.array([(a[0], 7.1, a[1]), (a[0], y + .5, a[1]), (b[0], y + .5, b[1]), (b[0], 7.1, b[1])]), [(3, 2, 1, 0)], 'tmetal', orient=False); s.mesh(np.array([(a[0], y, a[1]), (a[0], y + .5, a[1]), (b[0], y + .5, b[1]), (b[0], y, b[1])]) + np.array([(b[1] - a[1]) / math.dist(a, b) * .22, 0, -(b[0] - a[0]) / math.dist(a, b) * .22]), [(0, 1, 2, 3)], 'tstone', orient=False); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); s.box((m[0], y + .54, m[1]), (abs(b[0] - a[0]) + .5 if a[1] == b[1] else .5, .10, abs(b[1] - a[1]) + .5 if a[0] == b[0] else .5), 'iron')
    for q in (-1, 1):                           # the glass roof: a low ridge of ribs over the opening
        for k in range(12):
            x = -6.6 + 13.2 * k / 11; s.tube([(x, y + .56, 4.5 + q * 2.9), (x, y + 1.75, 4.5 + q * 1.3), (x, y + 2.15, 4.5)], .045, 'iron', n=4)
        [s.tube([(-6.6, y + h, 4.5 + q * z), (6.6, y + h, 4.5 + q * z)], .035, 'iron', n=4) for h, z in ((1.16, 2.1), (1.75, 1.3))]
    s.tube([(-6.8, y + 2.17, 4.5), (6.8, y + 2.17, 4.5)], .08, 'iron', n=5)


# ------------------------------------------------------------------ the stairs between
@prop(F, 64, n=4, ground=None)
def Well(s, i):
    """A stairwell between two houses: up, a landing, and back up to the next street. 0 boards, 1 the same with a gap in its upper rail for a rope bridge, 2 adobe, 3 the same with a gap. y 0 is the street below, as a room's floor would be."""
    mats(s, 8); st = 1 + i // 2; f = WELLS_[i]; f.build(s); y = NEXT[st]; h = SLOT / 2; m = ('twall', 'tadobe')[i // 2]
    box_in(s, -h + .042, h - .042, 0, 11.0, -.1, y, m, 'tceil', 'sc');          # (just inside the houses' own walls)
    panel(s, [(-h, 0), (h, 0), (h, 2.2), (-h, 2.2)], [], lambda u, v: (u, y - .3, v), 'tceil', (3, 3)); [s.box((0, y - .15, z), (SLOT, .3, .13), 'twood') for z in (2.2, -.33)]
    panel(s, [(-h, 8.9), (h, 8.9), (h, 11.05), (-h, 11.05)], [], lambda u, v: (u, y - .06, v), 'tceil', (3, 3)); s.box((0, y - .16, 8.92), (SLOT, .34, .20), 'twood')          # (what's over its landing: the next storey's floor)
    for q in (-1, 1):
        s.box((q * (h - .10), y / 2, .10), (.22, y, .22), 'twood'); s.box((q * (h - .6), y - .65, .10), (.14, 1.1, .14), 'twood', rot=(0, 0, q * 45))


def _well(st, open_):
    y = NEXT[st]; m = y / 2; f = Floor(rect(-SLOT / 2, SLOT / 2, -.35, 11.0), 'tdeck' if st == 1 else 'tpave', 'tside'); h = SLOT / 2
    f.area(m, rect(-h, h, 8.4, 11.0), 'tdeck', 'tside'); f.flight((-1.42, 2.6), (-1.42, 8.4), 2.5, 0, m, rail=(0, 1)); f.flight((1.42, 8.4), (1.42, 2.2), 2.5, m, y, rail=(1, 0))
    f.deck(y, rect(-h, h, -.35, 2.2), .3, 'tdeck', 'tceil', 'twood'); f.rail([(-h + .05, 2.12), (.1, 2.12)], y)
    [f.rail(p, y) for p in (([(-h, -.28), (-.95, -.28)], [(.95, -.28), (h, -.28)]) if open_ else ([(-h, -.28), (h, -.28)],))]; return f


WELLS_ = [_well(1, 0), _well(1, 1), _well(2, 0), _well(2, 1)]


# ------------------------------------------------------------------ where you arrive
@prop(F, 64, ground=None)
def ShellWelcome(s):
    """The Visitors' Rest: a front of logs and stone under the south cliff, a wide door, its porch hung with lanterns. Slots Paint, Fabric."""
    mats(s, 8); w, d, st = size('Welcome'); front(s, w, st, [H_('gap', 0, 0, 3.6, 3.8, 0, b=.24), H_('big', -5.4, .8, 3.8, 2.6), H_('big', 5.4, .8, 3.8, 2.6)] + [win(x, 5.0, 1.2, 1.3) for x in (-5.4, 0, 5.4)], prof('gable', w, 7.4, 9.6), frame='twood', cap='twood')
    inner(s, w, d); porch(s, -w / 2 + .3, w / 2 - .3, 4.2, 3.0, gap=((-2.2, 2.2),), scallop='cloth', post_=.24); signboard(s, 0, 6.9, 7.4, 1.1, -.18); beams(s, -w / 2 + .15, w / 2 - .15, 7.1, .8, d - .4, 4, .30, .36); [s.tube([(x, 0, -.10), (x, 7.0, -.10)], .24, 'pole', n=8) for x in (-w / 2 + .3, -2.6, 2.6, w / 2 - .3)]


@prop(F, 64, ground=None)
def ShellGlass(s):
    """The Hall of Mirages: mirrors, for anyone who has just arrived in a new skin. White adobe, a door like a keyhole. Slots Paint, Glow."""
    mats(s, 8); w, d, st = size('Glass'); front(s, w, st, [H_('gap', 0, 0, 3.6, 4.4, 1.8, b=.24)] + [H_('win', x, 1.0, 1.9, 3.0, .95, grid=(2, 3)) for x in (-6.2, -3.6, 3.6, 6.2)], prof('mission', w, 7.6, 10.2), out='tadobe', frame='ttile', cap='ttile')
    inner(s, w, d, paper='tpaper'); signboard(s, 0, 6.3, 6.6, 1.0, -.18); logs(s, -w / 2 + .1, w / 2 - .1, 7.1, .6, d - .3, 8); s.ringtube((0, 8.6, -.12), .62, .10, 'gold', n=12, k=4); s.blob((0, 8.6, -.10), (.46, .46, .08), 'spirit', n=12, k=3); [s.tube([(.76 * math.cos(a), 8.6 + .76 * math.sin(a), -.12), (1.05 * math.cos(a), 8.6 + 1.05 * math.sin(a), -.12)], .05, 'gold', n=4) for a in np.linspace(0, TAU, 13)[:-1]]


# ------------------------------------------------------------------ the cliff rooms, on the roost
@prop(F, 64, n=4, ground=None)
def CliffFront(s, i):
    """The front of a private room dug in the cliff, 12 m wide: stones and clay fitted under the overhang, a porch of poles over the door and its plate, a lit window, a ladder. The door's hole is where the room's own door hangs (props_starfall4.DOOR). Slots Paint, Glow, Glass."""
    mats(s, 8); w, h = CELL, 7.25; dx, dw, dh = DOOR; D = hole(dx, 0, dw, dh); m = ('tadobe', 'tstone', 'tadobe', 'tstone')[i]; top = 4.7
    line = [(-w / 2 + .2, 0), (w / 2 - .2, 0), (w / 2 - .2, 3.2)] + [(w / 2 - .5 - (w - 1.0) * k / 9, top + .55 * noise(k * .9 + 5 * i, 2.2, 0, 31) - .3) for k in range(10)] + [(-w / 2 + .2, 3.4)]
    win_ = hole(3.1, 1.05, 1.9, 1.7, .5 if i % 2 == 0 else 0)
    panel(s, line, [D, win_], lambda u, v: (u, v, 0), m, (3, 2.4), flip=True); panel(s, [(-w / 2, 0), (w / 2, 0), (w / 2, h), (-w / 2, h)], [D], lambda u, v: (u, v, .16), 'trock', (3, 2.4), flip=True)
    for k in range(len(line)):                  # the masonry's thickness against the rock
        a_, b_ = line[k], line[(k + 1) % len(line)]
        if a_[1] > 0 or b_[1] > 0:
            s.mesh(np.array([(*a_, 0), (*b_, 0), (*b_, .3), (*a_, .3)]), [(0, 1, 2, 3)], m, orient=False)
    reveal(s, D, lambda u, v, d_: (u, v, d_), WALL_T, 'ttrim', sill=False, flip=True); reveal(s, win_, lambda u, v, d_: (u, v, d_), .14, 'ttrim', flip=True); panel(s, win_, [], lambda u, v: (u, v, .13), 'glass', (0, 0), flip=True)
    [s.box((3.1 + x, 1.05 + .85, .06), (.06, 1.7, .06), 'twood') for x in (-.32, .32)]; s.box((3.1, 1.95, .06), (1.9, .06, .06), 'twood'); s.box((3.1, 1.0, -.08), (2.3, .10, .30), 'twood'); s.box((3.1, 2.86, -.03), (2.4, .20, .16), 'twood')
    [s.box((dx + q * (dw / 2 + .11), dh / 2, -.04), (.24, dh, .16), 'twood') for q in (-1, 1)]; s.box((dx, dh + .13, -.05), (dw + .8, .28, .20), 'twood')
    for x in (-w / 2, w / 2):                   # it stands a metre out from the cliff
        s.mesh(np.array([(x, 0, .16), (x, h, .16), (x, h, 1.5), (x, 0, 1.5)]), [(3, 2, 1, 0) if x < 0 else (0, 1, 2, 3)], 'trock', orient=False)
    s.mesh(np.array([(-w / 2, h, .16), (w / 2, h, .16), (w / 2, h, 1.5), (-w / 2, h, 1.5)]), [(3, 2, 1, 0)], 'trock2', orient=False)
    # the porch
    x0, x1 = -5.4, 1.3; [s.tube([(x, -.02, -2.1), (x, 3.32, -2.1)], [.12, .09], 'pole', n=6) for x in (x0 + .1, (x0 + x1) / 2 + .55, x1 - .1)]; s.tube([(x0 - .3, 3.36, -2.1), (x1 + .3, 3.36, -2.1)], .10, 'pole', n=6); n = 8
    [s.tube([(x0 + (x1 - x0) * (k + .5) / n, 3.62, .1), (x0 + (x1 - x0) * (k + .5) / n, 3.44, -2.6)], .07, 'pole', n=5) for k in range(n)]
    W = np.array([(x0 - .2, 3.74, .02), (x1 + .2, 3.74, .02), (x1 + .2, 3.54, -2.7), (x0 - .2, 3.54, -2.7)]); s.mesh(W, [(0, 1, 2, 3)] if np.cross(W[1] - W[0], W[2] - W[0])[1] > 0 else [(3, 2, 1, 0)], 'troof', orient=False); W = W - [0, .07, 0]; s.mesh(W, [(3, 2, 1, 0)] if np.cross(W[1] - W[0], W[2] - W[0])[1] > 0 else [(0, 1, 2, 3)], 'troof', orient=False)
    # beside it: a ladder to a ledge that goes nowhere, or a shelf with a lamp on it
    x = 5.1
    if i % 2 == 0:
        [s.tube([(x + d, 0, -.9), (x + d, 5.6, -.12)], .055, 'pole', n=5) for d in (-.32, .32)]; [s.tube([(x - .36, .5 + .55 * k, -.83 + .077 * k), (x + .36, .5 + .55 * k, -.83 + .077 * k)], .04, 'pole', n=4) for k in range(9)]
    else:
        s.box((x, 1.3, -.10), (1.2, .10, .44), 'ttrim'); s.box((x - .1, 1.52, -.14), (.24, .36, .24), 'spirit'); s.tube([(x + .32, 1.35, -.12), (x + .32, 1.62, -.12)], [.12, .08], 'clay', n=7)
    vigas(s, 9.0, 4.15, 7, .55, .10, skip=((-9, 1.6),)); glyphs(s, [(-3.0, 5.9, i), (0, 6.2, i + 2), (3.0, 5.9, i + 4)], .10, .72)


@prop(F, 64, n=2, ground=None)
def CliffNook(s, i):
    """What a cliff room's window looks out on: a crack in the canyon nobody's found from above, with a ghost of water in it, crystals, ferns that don't know it's a desert. 10 x 3.4 behind the room's end wall (the wall's face at z 0 here), from its floor up. Slots Leaf, Petal, Glow, Crystal."""
    mats(s, 99); W, H, D = 5.6, 5.4, 3.6; r = np.random.default_rng(3 + i); A = np.linspace(0, math.pi, 13); rows = []
    for t in (0, .25, .55, .8, 1.0):
        rows.append([(W * (1 - .30 * t ** 2) * math.cos(a) * (1 + .10 * noise(a * 3, t * 4, 0, 5 + i)), -.1 + H * (1 - .22 * t ** 2) * math.sin(a) ** .7 * (1 + .10 * noise(a * 3, t * 4, 2, 6 + i)), .3 + D * t) for a in A])
    n = len(A); V = np.array(rows).reshape(-1, 3); by = {}; mid = np.array([0, 1.8, 1.6])
    for a in range(4):
        for b in range(n - 1):
            f = (a * n + b, a * n + b + 1, (a + 1) * n + b + 1, (a + 1) * n + b); q = np.cross(V[f[2]] - V[f[0]], V[f[3]] - V[f[1]]); f = f if q @ (mid - V[list(f)].mean(0)) > 0 else f[::-1]; by.setdefault(('trock', 'trock3', 'trock2')[(a + b) % 3], []).append(f)
    back_ = list(range(4 * n, 5 * n)); c = len(V); V = np.concatenate([V, [[0, 1.6, D + .3]]])
    for b in range(n - 1):
        f = (4 * n + b, 4 * n + b + 1, c); q = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]); by.setdefault('trock', []).append(f if q[2] < 0 else f[::-1])
    for m, fs in by.items():
        s.mesh(V, fs, m, orient=False)
    s.mesh(np.array([(-W - .4, .3, .2), (W + .4, .3, .2), (W + .4, .3, D + .3), (-W - .4, .3, D + .3)]), [(3, 2, 1, 0)] if np.cross(np.array([1, 0, 0]), np.array([0, 0, 1]))[1] < 0 else [(0, 1, 2, 3)], 'tsand', orient=False)
    x = -1.2 if i else 1.1
    for k in range(5):
        s.sheet(lambda u, v, k=k: vec(x - .5 + .25 * k + (u - .5) * .16 + .05 * math.sin(v * 8 + k), 4.6 * (1 - v) + .3, D - .1 - .5 * v ** 2), 1, 6, .02, 'spirit')
    [s.blob((x + r.uniform(-.7, .7), .36, D - .9 + r.uniform(-.4, .3)), (.34, .10, .28), 'spirit', n=8, k=3) for _ in range(5)]; [s.gem((q * r.uniform(2.0, 4.2), .7, r.uniform(1.4, 2.9)), .16 + .10 * r.random(), 1.0 + .7 * r.random(), 'crystal', n=6, rot=(r.uniform(-18, 18), 0, q * -14)) for q in (-1, 1) for _ in range(3)]
    for k in range(6):
        p = (r.uniform(-3.6, 3.6), .3, r.uniform(.8, 2.4)); [s.tube(bend([p, (p[0] + .30 * math.cos(a), .3 + .55, p[2] + .30 * math.sin(a)), (p[0] + .62 * math.cos(a), .3 + .42, p[2] + .62 * math.sin(a))], 4), [.03, .05, .06, .045, .01], 'leafy', n=3, flat=(1.8, .3)) for a in np.linspace(0, TAU, 7)[:-1]]
    [flower(s, (r.uniform(-3.4, 3.4), .3, r.uniform(.6, 1.8)), .35 + .2 * r.random(), .11, k % 3) for k in range(7)]
