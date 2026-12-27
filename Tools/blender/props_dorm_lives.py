"""What everything in a private room does by itself, and what comes off it (family Dorm).

The things are modelled in props_dorm.py, props_dorm_hearths.py, props_dorm_seats.py and props_dorm_board.py, each standing where it belongs in the room.
Here each of them is given joints once it's made: take() hangs whatever loose parts of it lie in a box on one, flow() does it by degrees, so that a curtain hangs still at
its rail and moves at its hem. Places are in the thing's own frame, the one it was modelled in. No two of them do the same."""
import inspect
import math

import numpy as np

import props
from props_dorm import BED, D, DESK, HEARTH, SOFA, STEP, STORE, TOP, W, WALLS, _window

FRAMES = dict(Desk=DESK, Store=STORE, Hearth=HEARTH, Sofa=SOFA, Fire=HEARTH)


# ------------------------------------------------------------------ taking hold of a part
def loose(s):
    """The loose parts of what's been modelled so far: [(what it's painted with, its corners)]."""
    if getattr(s, '_loose', (0, 0))[0] == len(s.v):
        return s._loose[1]
    up = list(range(len(s.v)))

    def top(i):
        while up[i] != i:
            up[i] = up[up[i]]; i = up[i]
        return i
    for f in s.f:
        a = top(f[0])
        for i in f[1:]:
            up[top(i)] = a
    mat = {}; [mat.setdefault(top(f[0]), m) for f, m in zip(s.f, s.fmat)]; by = {}
    for i in range(len(up)):
        by.setdefault(top(i), []).append(i)
    s._loose = (len(s.v), [(mat[k], np.array(v)) for k, v in by.items() if k in mat]); return s._loose[1]


def here(s):
    """Every corner, in the frame that holds now."""
    m = np.linalg.inv(s._m[-1]); v = np.array(s.v, float); return v @ m[:3, :3].T + m[:3, 3]


def found(s, lo, hi, m=None, size=None):
    """The loose parts whose middles lie in a box (made of m, if it's said: a name or a few; and no bigger than size)."""
    V = here(s); lo, hi = np.minimum(lo, hi) - 1e-6, np.maximum(lo, hi) + 1e-6; m = (m,) if isinstance(m, str) else m; out = []
    for w, ix in loose(s):
        q = V[ix]; a, b = q.min(0), q.max(0); c = (a + b) / 2
        if (c >= lo).all() and (c <= hi).all() and (m is None or w in m) and (size is None or (b - a).max() <= size):
            out.append(ix)
    return V, out


def take(s, j, lo, hi, m=None, size=None, need=True):
    V, P = found(s, lo, hi, m, size)
    if need and not P:
        raise ValueError('%s: nothing for %s to hold in %s .. %s (%s)' % (s.name, j, lo, hi, m))
    for ix in P:
        for i in ix:
            s.w[i] = [(j, 1.0)]
    return j


def flow(s, j, lo, hi, still, moves, axis=1, m=None, by=None, soft=1.4):
    """By degrees: not at all at 'still' along an axis, all of it at 'moves'. by: the joint it's still on (none: it keeps where it stood)."""
    V, P = found(s, lo, hi, m)
    if not P:
        raise ValueError('%s: nothing for %s to hold in %s .. %s (%s)' % (s.name, j, lo, hi, m))
    for ix in P:
        for i in ix:
            k = float(np.clip((V[i][axis] - still) / (moves - still), 0, 1)) ** soft; s.w[i] = [(j, 1.0)] if k > .996 else [(by or 'Root', 1.0 - k), (j, k)] if k > .004 else [(by or 'Root', 1.0)]
    return j


def joint(s, name, at, lo=None, hi=None, m=None, parent=None, rot=(0, 0, 0), size=None):
    """A joint, and what it holds."""
    j = s.joint(name, at, parent, rot); lo is None or take(s, j, lo, hi, m, size); return j


def hub(s, at, r=.02, m='gold', bone=None):
    """The pin a thing turns on: something for both of them to be touching, however far round it's got."""
    s.blob(at, (r, r, r), m, n=7, k=5, bone=bone)


# ------------------------------------------------------------------ the beds
def Bed(s, i):
    (bx, by, bz), bt = BED
    with s.at((bx + (0, 0, .24, .02, 0, 0, .12, 0)[i], by, bz), bt):
        if i == 0:                                  # the night on its tester comes out; its curtains breathe
            for k, (q, g) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))):
                j = s.joint('Curtain%d' % k, (q * 1.02, 2.3, g * 1.2)); flow(s, j, (q * 1.02 - .25, .9, g * 1.2 - .25), (q * 1.02 + .25, 1.7, g * 1.2 + .25), 2.3, .5, m='pad'); s.move(j, 6.4 + k * .7, None, k * 1.1, rx=[0, 1.6 * g, .3, -1.0 * g], rz=[.6, -1.4 * q, 0, 1.0 * q])
            s.fx('sparkle', (0, 2.12, 0), n=9, spread=.95, rise=.10, size=.09); s.fx('dust', (0, 1.5, 0), n=6, spread=.9, rise=.6)
        elif i == 1:                                # the toadstool over it takes a breath
            j = s.joint('Cap', (0, 1.72, -1.1)); take(s, j, (-1.6, 1.6, -2.2), (1.6, 2.8, .4), ('pad', 'white', 'glow')); s.move(j, 7.0, None, tall=[1, 1.05, 1.01, .97], rz=[0, 1.2, 0, -1.2]); s.fx('fireflies', (0, 1.35, -.2), n=6, spread=.8, rise=.35); s.fx('dust', (0, 1.6, -.6), n=5, spread=.8, rise=.3, colour='#ffd8f0')
        elif i == 2:                                # it's still afloat, as far as it knows
            j = s.joint('Boat', (0, .12, 0)); take(s, j, (-2, .13, -2), (2, 3.4, 2)); s.move(j, 6.5, None, rz=[0, 1.5, 0, -1.5], rx=[.6, 0, -.6, 0], y=[0, .012, 0, .012]); k = s.joint('Sail', (0, 2.7, -1.30), 'Boat'); flow(s, k, (-1.2, 1.2, -1.6), (1.2, 2.72, -.8), 2.68, 1.5, m='pad', by='Boat'); s.move(k, 5.2, None, rx=[0, -5, -1, 3])
            p = joint(s, 'Pennant', (0, 2.95, -1.38), (-.1, 2.6, -1.7), (.7, 3.2, -1.0), 'red', 'Boat'); s.move(p, 1.7, None, ry=[-14, 10, -4, 16]); s.fx('splash', (0, .08, 1.40), n=2, size=.34); s.fx('drips', (1.1, .5, .4), n=2)
        elif i == 3:                                # slung from the ceiling by its horns
            j = s.joint('Moon', (0, TOP - STEP, .05)); flow(s, j, (-1.2, .3, -1.6), (1.2, 4.0, 1.7), TOP - STEP, 2.6, soft=.6); take(s, 'Root', (-1, 0, -.6), (1, .2, .7), 'timbd'); s.move(j, 7.5, None, rx=[1.1, 0, -1.1, 0]); s.fx('stars', (0, 1.1, .1), n=6, spread=.8, rise=.9); s.fx('sparkle', (0, 1.7, .3), n=5, spread=1.0, rise=.5)
        elif i == 4:                                # four of them on watch
            for k, (q, g, h) in enumerate(((-1, -1, 1.5), (1, -1, 1.5), (-1, 1, .95), (1, 1, .95))):
                j = joint(s, 'Head%d' % k, (q * 1.02, h, g * 1.2), (q * 1.02 - .2, h + .02, g * 1.2 - .2), (q * 1.02 + .2, h + .5, g * 1.2 + .5)); s.move(j, 8.0 + k * 1.3, 3.0, k * 2.1, rx=[0, -16, -16, 8, 0], ry=[0, 20 * q, 20 * q, -8, 0]); s.look(j, 3.0, 50, 10); s.fx('sparks', (q * 1.02, h + .2, g * 1.2 + .42), bone=j, n=3, size=.035, rise=.4)
            s.fx('halo', (0, 1.2, -1.05), size=.7, colour='Glow')
        elif i == 5:                                # whatever pulled it has only just stopped
            j = joint(s, 'Sleigh', (0, 0, 0), (-2, .02, -2), (2, 3, 2)); s.move(j, 9.0, 2.6, z=[0, .05, -.03, .015, 0], rx=[0, -.8, .5, 0, 0]); s.fx('snow', (0, 1.9, .1), n=12, spread=1.1, rise=1.2); s.fx('sparkle', (0, 1.5, -1.1), n=5, spread=.8, rise=.3, colour='#d0f4ff')
        elif i == 6:                                # it folds its wings in its sleep, and out again
            for q in (-1, 1):
                j = s.joint('Wing%d' % (q > 0), (q * .06, 1.2, -1.26)); take(s, j, (q * .18, .5, -1.40), (q * 1.6, 2.6, -1.10), ('velvet', 'gold')); s.move(j, 9.0, 4.5, ry=[0, 34 * q, 40 * q, 30 * q, -6 * q, 0], tall=[1, .96, .96, 1.02, 1])
            h = joint(s, 'Head', (0, 1.76, -1.17), (-.25, 1.78, -1.4), (.25, 2.3, -.9), ('timbd', 'glow')); s.move(h, 6.0, 2.0, 1.0, rz=[0, 12, -6, 0]); s.look(h, 4.0, 55, 15); [s.fx('flame', (q * 1.0, .88, 1.06), size=.12) for q in (-1, 1)]
        else:                                       # wound up for the night
            for k, (x, y, z, r, a) in enumerate(((-.42, 1.18, -1.2, .46, 1), (.36, 1.40, -1.18, .34, -1), (.62, .86, -1.2, .26, 1), (-.35, .72, 1.22, .24, -1), (.20, .74, 1.2, .30, 1))):
                j = joint(s, 'Gear%d' % k, (x, y, z), (x - .06, y - .06, z - .03), (x + .06, y + .06, z + .08)); s.move(j, 26 * r, None, rz=[0, 360 * a])
            h = joint(s, 'Hand', (-1.12, .72, .3), (-1.2, .66, .2), (-1.05, .82, .42), 'red', rot=(0, -90, 0)); s.move(h, 12.0, None, rz=[0, -360]); s.fx('steam', (.80, 2.32, -.80), n=4, size=.14)


# ------------------------------------------------------------------ the desks
def _quill(s, y=.76):
    """The feather in the ink: it can't keep still when it's thought of something."""
    j = joint(s, 'Quill', (.42, y + .06, .24), (.43, y + .08, .20), (.56, y + .34, .32), ('white', 'lime', 'sky', 'amber', 'red', 'char', 'tan'), size=.45); s.move(j, 7.0, 3.2, rz=[0, 15, 4, 17, 6, 13, 0], rx=[0, 6, -5, 7, -3, 4, 0]); return j


def Desk(s, i):
    with s.at(*DESK):
        if i == 0:
            j = joint(s, 'Owl', (.62, 1.54, .14), (.45, 1.52, 0), (.8, 1.78, .32), size=.4); s.move(j, 6.0, 2.4, ry=[0, 70, 70, -40, 0], rz=[0, 0, 14, 0, 0]); s.look(j, 3.5, 100, 20); _quill(s); s.fx('letters', (.02, .82, .46), n=3, spread=.12, rise=.3); s.fx('notes', (.62, 1.75, .25), n=1, rise=.3, size=.09)
        elif i == 1:
            j = s.joint('Bough', (-.80, .9, .1)); flow(s, j, (-1.0, .9, -.2), (1.0, 2.4, .5), .8, 1.9); s.move(j, 6.0, None, rz=[0, 1.4, 0, -1.6]); k = joint(s, 'Lamp', (.3, 1.9, .24), (.15, 1.35, .1), (.45, 1.85, .4), ('rope', 'glow'), 'Bough'); s.move(k, 3.6, None, rz=[0, 9, 0, -9], rx=[4, 0, -4, 0]); s.fx('leaves', (.1, 1.85, .25), n=3, spread=.5, rise=1.0); s.fx('moths', (.3, 1.5, .24), n=2, spread=.25); _quill(s, .73)
        elif i == 2:
            j = joint(s, 'Globe', (.70, 1.06, .22), (.5, .90, 0), (.9, 1.24, .42), ('blue', 'lime'), rot=(0, 0, -20)); s.move(j, 14.0, None, ry=[0, 360]); f = joint(s, 'Starfish', (.05, 1.44, .12), (-.1, 1.44, 0), (.2, 1.64, .3), 'coral'); s.move(f, 8.0, 1.6, rz=[0, 18, -14, 10, 0], tall=[1, 1.08, .94, 1.04, 1]); s.fx('bubbles', (-.30, 1.66, .13), n=4, spread=.03, rise=.35)
        elif i == 3:
            hub(s, (.62, 1.045, .22), .032, 'brass'); s.tube([(.62, .770, .22), (.62, .800, .22)], .155, 'timbt', n=11, cap1='timb'); j = joint(s, 'Scope', (.62, 1.045, .22), (.4, 1.05, -.1), (.85, 1.35, .5), ('brass', 'gold')); s.move(j, 11.0, None, ry=[-24, 10, 34, 4], rx=[0, -8, 4, 6]); k = joint(s, 'Stars', (0, 1.7, .05), (-1, 1.4, -.1), (1.1, 2.2, .2), ('glow', 'gold')); s.move(k, 6.0, None, y=[0, .05, 0, -.05], rz=[0, 1.5, 0, -1.5]); s.fx('stars', (0, 1.55, .12), n=5, spread=.7, rise=.5); _quill(s)
        elif i == 4:                                # the hammer has the next thing to be getting on with
            with s.at((.68, .75, .30), (0, -20, 0)):
                j = joint(s, 'Hammer', (-.14, .25, -.06), (-.24, .22, -.16), (.12, .34, .12), ('wood', 'iron'), size=.35); s.move(j, 5.0, 2.6, rx=[0, 8, 0, 8, 0, 7, 0, 0], rz=[0, -12, 0, -12, 0, -10, 0, 0])
            s.fx('sparks', (.64, .98, .30), n=5, rise=.35, size=.04); s.fx('halo', (.62, 1.36, .14), size=.5, colour='Glow'); _quill(s)
            for k, x in enumerate((-.6, -.3, 0, .3)):
                t = joint(s, 'Tool%d' % k, (x, 1.50, .11), (x - .10, .95, .05), (x + .10, 1.46, .2)); s.move(t, 4.0 + .6 * k, None, k * .8, rz=[0, 4, 0, -4])
        elif i == 5:                                # it only ever snows in there
            s.fx('snow', (.70, 1.04, .26), n=7, spread=.09, rise=.16, size=.022, life=2.2); j = joint(s, 'Castle', (.70, .89, .26), (.6, .87, .16), (.8, 1.08, .36), ('cream', 'red')); s.move(j, 16.0, None, ry=[0, 360]); k = joint(s, 'Orb', (.35, 1.325, .12), (.25, 1.32, 0), (.45, 1.52, .3), 'glow'); s.move(k, 5.0, None, tall=[1, 1.10, 1, .94]); s.fx('sparkle', (0, 1.6, .12), n=5, spread=.8, rise=.3, colour='#d0f4ff'); _quill(s)
        elif i == 6:                                # it reads over your shoulder, and has things to say
            h = joint(s, 'Skull', (.62, .80, .20), (.54, .84, .05), (.80, 1.42, .40), size=.35); s.move(h, 9.0, 3.0, ry=[0, -26, -26, 14, 0], rx=[0, 6, 0, 6, 0]); s.look(h, 3.0, 60, 12); j = joint(s, 'Jaw', (.62, .82, .20), (.5, .76, .1), (.74, .83, .36), 'bone', size=.2); s.move(j, 7.0, 1.6, y=[0, -.02, 0, -.02, 0, -.024, 0, 0]); s.fx('flame', (.62, 1.18, .22), size=.10, bone=h); [s.fx('flame', (-.74 + .11 * k, .99 + .08 * (k % 2), .16 + .05 * (k % 2)), size=.09) for k in range(3)]; s.fx('ghosts', (.62, 1.05, .22), n=1, rise=.5, size=.14)
        else:
            for k, (x, y, r, a) in enumerate(((-.55, 1.60, .24, 1), (-.20, 1.40, .17, -1), (.10, 1.66, .20, 1))):
                j = joint(s, 'Gear%d' % k, (x, y, .10), (x - .05, y - .05, .05), (x + .05, y + .05, .18)); s.move(j, 30 * r, None, rz=[0, 360 * a])
            j = joint(s, 'Lamp', (-.42, 1.33, .40), (-.55, 1.05, .28), (-.25, 1.32, .55), ('brass', 'glow')); s.move(j, 5.0, None, rx=[0, 8, 0, -6], rz=[4, 0, -4, 0]); s.fx('gears', (-.2, 1.7, .16), n=2, spread=.3, rise=.35, size=.07); s.fx('sparks', (.70, .95, .72), n=3, size=.03, rise=.25); _quill(s, .77)


# ------------------------------------------------------------------ what things are kept in
def Store(s, i):
    with s.at(*STORE):
        if i == 0:                                  # the ladder goes where it's wanted
            j = joint(s, 'Ladder', (.76, 3.1, .5), (.5, .3, .45), (1.05, 3.1, 1.0), 'timbt'); s.move(j, 17.0, 6.0, x=[0, -.35, -.95, -.95, -.5, -.95, 0]); V, P = found(s, (-1.56, 2.0, .1), (-.1, 2.45, .5), size=.45); b = P[len(P) // 2]; c = (V[b].min(0) + V[b].max(0)) / 2; k = s.joint('Book', c)
            for x in b:
                s.w[x] = [(k, 1.0)]
            s.move(k, 9.0, 3.4, z=[0, .10, .02, .14, .15, .15, .04, 0]); s.fx('dust', (c[0], c[1], c[2] + .3), n=5, spread=.3, rise=.4); s.fx('letters', (c[0], c[1] + .1, c[2] + .35), n=2, spread=.1, rise=.3)
        elif i == 1:
            for k, (x, m) in enumerate(((-.26, 'wplum'), (0, 'cloth'), (.25, 'wamber'))):
                j = joint(s, 'Coat%d' % k, (x, 1.84, .84), (x - .14, 1.1, .7), (x + .14, 1.6, 1.0), m); s.move(j, 4.6 + .5 * k, None, k * 1.3, rz=[0, 4, 0, -4], x=[0, .03, 0, -.03])
            j = s.joint('Crown', (0, 2.7, .36)); take(s, j, (-1.4, 2.6, 0), (1.4, 3.6, .8)); s.move(j, 6.5, None, big=[1, 1.03, 1, .985], ry=[0, 2, 0, -2]); s.fx('leaves', (0, 2.8, .7), n=4, spread=1.0, rise=1.6); s.fx('eyes', (0, 2.02, .84), size=.16, life=4.2)
        elif i == 2:                                # there's something in that chest
            with s.at((-1.32, 0, .42), (0, 6, 0)):
                j = joint(s, 'Lid', (0, .42, -.26), (-.5, .30, -.3), (.5, .7, .3), 'timb', size=.95); take(s, j, (-.1, .28, .2), (.1, .5, .4), 'gold'); s.move(j, 10.0, 3.0, rx=[0, -30, -34, -30, -34, 0]); s.fx('glints', (0, .46, .05), n=6, spread=.25, rise=.5); s.fx('coins', (0, .46, .08), n=3, spread=.2, rise=.35)
            h = joint(s, 'Helm', (1.30, 1.42, .10), (.6, .8, 0), (2.0, 2.1, .16), ('timb', 'timbt', 'gold'), size=1.3); s.move(h, 12.0, 6.0, rz=[0, 50, 38, -70, -64, 10, 0]); s.fx('bubbles', (0, 1.0, .5), n=5, spread=.5, rise=1.1); s.fx('drips', (-1.4, 1.1, .2), n=2)
        elif i == 3:                                # every world going round at its own pace
            n = 0
            for q in (-1, 1):
                s.tube([(q * 1.66, 0, .27), (q * 1.66, .06, .27)], [.060, .042], 'gold', n=8)
                for l, y in enumerate((.30, 1.05, 1.80, 2.45)):
                    m = (l * 2 + (q > 0)) % 5
                    if m != 1:
                        j = joint(s, 'World%d' % n, (q * 1.32, y + .25, .26), (q * 1.32 - .3, y + .1, 0), (q * 1.32 + .3, y + .45, .55), ('coral', 'gold', 'sky', 'glow', 'lime', 'cream')); s.move(j, 7.0 + 2.3 * n, None, ry=[0, 360 if n % 2 else -360]); n += 1
            c = joint(s, 'Crescent', (-.05, 1.95, .55), (-.4, 1.6, .5), (.5, 2.45, .62), ('gold', 'glow'), size=1.0); s.move(c, 7.0, None, rz=[0, 7, 0, -7]); s.fx('stars', (0, 1.4, .62), n=5, spread=.5, rise=1.0); s.fx('moons', (1.32, 2.0, .3), n=2, spread=.34)
        elif i == 4:
            for k, x in enumerate((-1.35, -1.0, -.62, -.2, .25, .62, 1.0, 1.34)):
                j = joint(s, 'Tool%d' % k, (x, 2.36, .22), (x - .13, 1.4, .18), (x + .13, 2.27, .34)); s.move(j, 3.8 + .37 * k, None, k * .9, rz=[0, 5, 0, -4])
            l = s.joint('Lid', (-.72, .78, .06)); take(s, l, (-1.0, .70, .2), (-.4, .90, .5), 'timb', size=1.7); s.move(l, 9.0, 2.0, 3.0, rx=[0, -7, -2, -9, -1, 0]); s.fx('coins', (-.72, .95, .62), n=4, spread=.4, rise=.35); s.fx('glints', (.95, 1.3, .3), n=5, spread=.5, rise=.4, colour='Glow'); s.fx('sparks', (.95, .16, .45), n=3, size=.03, rise=.3)
        elif i == 5:                                # they were never told it was winter
            for k, (x, y) in enumerate([(q * .84 - .42 + .42 * j, y) for q in (-1, 1) for y in (.42, 1.52) for j in range(3)]):
                if k % 2 == 0:
                    f = joint(s, 'Flower%d' % (k // 2), (x, y - .16, .545), (x - .2, y - .2, .45), (x + .2, y + .5, .65), size=.5); s.move(f, 8.0 + k * .5, 4.0, k * .7, big=[1, 1.16, 1.18, 1.05, 1], rz=[0, 5, -5, 0, 0])
            s.fx('snow', (0, 2.3, .55), n=12, spread=1.4, rise=1.9); s.fx('sparkle', (0, 1.3, .6), n=6, spread=1.3, rise=.9, colour='#d0f4ff'); s.fx('petals', (.84, 1.6, .6), n=2, spread=.4, rise=1.0)
        elif i == 6:                                # what's in the middle one isn't quite finished with it
            j = s.joint('Middle', (-.42, 1.2, .03)); take(s, j, (-.6, .02, -.1), (.6, 3.3, .9)); s.move(j, 11.0, 2.2, ry=[0, -5, 1.5, -4, .5, 0]); n = 0
            for k, (x, h) in enumerate(((-1.12, .92), (0, 1.12), (1.12, .92))):
                for l, y in enumerate((.50, 1.05, 1.60, 2.05)):
                    m = (k * 2 + l) % 6; b = 'Middle' if k == 1 else None; Y = .06 + y * h
                    if m == 0:
                        t = joint(s, 'Skull%d' % n, (x, Y + .04, .54), (x - .15, Y + .02, .4), (x + .15, Y + .34, .75), ('bone', 'ink'), b); s.move(t, 7.0 + n, 2.4, n * 2.0, ry=[0, 24, -20, 0], rx=[0, 0, 8, 0]); s.look(t, 2.6, 55); n += 1
                    elif m == 2:
                        [s.fx('flame', (x - .16 + .16 * q, Y + (.24 + .08 * (q == 1)) * h, .56), bone=b, size=.08) for q in range(3)]
                    elif m == 4:
                        t = s.joint('Snake%d' % n, (x, Y + .04, .54), b); flow(s, t, (x - .3, Y, .4), (x + .2, Y + .5, .7), Y + .04, Y + .34 * h, m='char', by=b); s.move(t, 4.4, None, rz=[0, 10, 0, -10], rx=[6, 0, -4, 0]); n += 1
            s.fx('ghosts', (0, 1.4, .7), n=1, rise=.9); s.fx('eyes', (0, 2.30, .66), size=.14, colour='#ff7a7a', life=5.0)
        else:                                       # what it's all for nobody can say, but it's in good order
            for k, (x, y, r, a) in enumerate(((-1.1, 2.86, .34, 1), (-.62, 2.74, .22, -1), (.9, 2.80, .28, 1))):
                j = joint(s, 'Gear%d' % k, (x, y, .28), (x - .06, y - .06, .2), (x + .06, y + .06, .4)); s.move(j, 24 * r, None, rz=[0, 360 * a])
            h = joint(s, 'Hand', (.12, 2.80, .33), (.10, 2.78, .325), (.24, 2.92, .35), 'red'); hub(s, (.12, 2.80, .326), .022); s.move(h, 20.0, None, rz=[0, -360]); s.fx('steam', (1.55, 2.62, .36), n=4, size=.13); s.fx('steam', (.2, 3.9, .18), n=3, size=.11)
            for k, x in enumerate((-1.26, -.42, .42, 1.26)):
                j = joint(s, 'Wheel%d' % k, (x + .24, 1.25, .56), (x + .18, 1.18, .5), (x + .30, 1.32, .62), 'steel'); s.move(j, 7.0 + k, 1.4, k * 1.7, rz=[0, 200, 180, 360])


# ------------------------------------------------------------------ the light
def _table(s, i):
    """The two that stand on tables, by the bed and by the door."""
    for n, ((x, y, z), h) in enumerate((((-4.78, STEP, 5.98), .62), ((-4.72, 0, .62), 1.0))):
        with s.at((x, y + h, z)):
            t = lambda name, at, lo, hi, m=None: joint(s, '%s%d' % (name, n), at, lo, hi, m); R = (-.3, -.3), (.3, .3)
            if i == 0: s.fx('halo', (0, .30, 0), size=.55, colour='Glow')
            elif i == 1: j = t('Cap', (0, .20, 0), (-.2, .19, -.2), (.2, .4, .2), 'glow'); s.move(j, 4.4, None, n, tall=[1, 1.08, 1, .95]); s.fx('dust', (0, .3, 0), n=4, spread=.2, rise=.25, colour='#d8ffd0')
            elif i == 2: j = t('Light', (0, .30, 0), (-.1, .31, -.1), (.1, .50, .1), ('glow', 'red')); s.move(j, 3.0, None, n, tall=[1, 1.10, .96, 1.05]); s.fx('ray', (0, .35, 0), size=.4, rise=.5, colour='Glow', alpha=.25)
            elif i == 3: j = t('Star', (0, .30, 0), (-.25, .15, -.25), (.25, .5, .25), 'glow'); s.move(j, 7.0, None, n, ry=[0, 360]); s.fx('sparkle', (0, .32, 0), n=3, spread=.2, rise=.1)
            elif i == 4: j = t('Egg', (0, .10, 0), (-.2, .08, -.2), (.2, .45, .2), ('glow', 'red')); s.move(j, 6.0, 1.2, n * 2.0, rz=[0, 9, -8, 5, 0]); s.fx('sparks', (0, .3, 0), n=2, size=.03, rise=.3)
            elif i == 5: s.fx('sparkle', (0, .35, 0), n=4, spread=.16, rise=.2, colour='#c8f0ff'); s.fx('halo', (0, .22, 0), size=.6, colour='Glow')
            elif i == 6: j = t('Skull', (0, .03, 0), (-.2, .02, -.2), (.2, .55, .2)); s.move(j, 8.0, 2.0, n * 3.0, ry=[0, 24, -18, 0]); s.look(j, 2.6, 50); s.fx('flame', (0, .42, 0), size=.10, bone=j)
            else: j = t('Rings', (0, .19, 0), (-.05, .15, -.05), (.05, .24, .05), 'brass'); s.move(j, 5.0, None, n, ry=[0, 360]); s.fx('bolts', (0, .2, 0), n=1, size=.12, colour='Glow')


def Lamp(s, i):
    with s.at((1.35, TOP, 2.9)):
        if i == 0:
            j = joint(s, 'Wheel', (0, -.70, 0), (-1, -1.6, -1), (1, -.72, 1)); s.move(j, 9.0, None, ry=[0, 14, 0, -14], rx=[.8, 0, -.8, 0]); [s.fx('flame', (.62 * math.cos(a), -.83, .62 * math.sin(a)), bone=j, size=.13) for a in np.linspace(0, math.tau, 9)[:-1]]; s.fx('halo', (0, -.95, 0), bone=j, size=1.5, colour='Glow')
        elif i == 1:
            for k, (x, z, l) in enumerate(((0, 0, 1.1), (.34, .10, .75), (-.30, .18, .9), (.10, -.34, .6), (-.22, -.24, 1.3))):
                j = s.joint('Jar%d' % k, (x * .4, 0, z * .4)); flow(s, j, (x - .12, -l - .4, z - .12), (x + .12, -l + .05, z + .12), 0, -.02); V, P = found(s, (x * .4 - .2, -l * .62, z * .4 - .2), (x + .2, -l * .38, z + .2), 'rope')
                for ix in P:
                    if abs((V[ix].min(0)[1] + l)) < .02:
                        for v in ix:
                            s.w[v] = [(j, 1.0)] if V[v][1] < -.05 else [('Root', 1.0)]
                s.move(j, 3.4 + .4 * k, None, k * .9, rx=[0, 3, 0, -3], rz=[2.5, 0, -2.5, 0]); s.fx('fireflies', (x, -l - .18, z), bone=j, n=3, spread=.06, rise=.05, size=.045, colour='Glow')
            s.fx('leaves', (0, -.1, 0), n=2, spread=.4, rise=1.2)
        elif i == 2:
            j = joint(s, 'Lantern', (0, 0, 0), (-.26, -1.4, -.26), (.26, -.2, .26), ('rope', 'brass', 'glow')); s.move(j, 5.0, None, rz=[0, 5, 0, -5], rx=[3, 0, -3, 0]); s.fx('halo', (0, -1.0, 0), bone=j, size=1.2, colour='Glow'); s.fx('moths', (0, -1.0, 0), n=2, spread=.4)
            for k, (x, z, l) in enumerate(((.55, .2, .7), (-.5, .3, .9), (.1, -.55, .6))):
                hub(s, (x, -l, z), .036, 'rope'); f = joint(s, 'Float%d' % k, (x, -l, z), (x - .05, -l - .2, z - .05), (x + .05, -l - .05, z + .05)); s.move(f, 6.0 + k, None, k, ry=[0, 40, 0, -40])
        elif i == 3:
            j = joint(s, 'Ring', (0, -.45, 0), (-1, -1.6, -1), (1, -.25, 1)); s.move(j, 60.0, None, ry=[0, 360]); s.fx('sparkle', (0, -1.0, 0), n=8, spread=.8, rise=.35, colour='Glow'); s.fx('halo', (0, -1.0, 0), size=1.4, colour='Glow')
        elif i == 4:
            for k, (x, z, l) in enumerate(((-.42, 0, .9), (.42, .1, 1.1))):
                j = joint(s, 'Basket%d' % k, (x, -.10, z), (x - .3, -l - .8, z - .3), (x + .3, -.12, z + .3)); s.move(j, 4.8 + .7 * k, None, k * 1.4, rz=[0, 3, 0, -3], rx=[2, 0, -2, 0]); s.fx('flame', (x, -l - .34, z), bone=j, size=.42, colour='Glow'); s.fx('sparks', (x, -l - .2, z), bone=j, n=4); s.fx('halo', (x, -l - .2, z), bone=j, size=1.1, colour='Glow')
        elif i == 5:
            j = joint(s, 'Flake', (0, -.80, 0), (-1, -1.6, -1), (1, -.30, 1)); s.move(j, 40.0, None, ry=[0, 360]); s.fx('snow', (0, -1.1, 0), n=9, spread=.8, rise=1.4); s.fx('halo', (0, -.95, 0), size=1.3, colour='Glow'); s.fx('sparkle', (0, -1.0, 0), n=5, spread=.7, rise=.2, colour='#d0f4ff')
        elif i == 6:
            [s.fx('flame', (.62 * math.cos(a), -.70, .62 * math.sin(a)), size=.12) for a in np.linspace(0, math.tau, 7)[:-1]]; s.fx('halo', (0, -.9, 0), size=1.4, colour='Glow')
            for k, ((x, y, z, a), every) in enumerate(zip(((-.7, -.5, .3, 30), (.6, -.35, -.35, 200), (.2, -.7, .75, 100)), (9.0, 12.0, 7.5))):          # round and round it, for as long as it's lit
                j = joint(s, 'Bat%d' % k, (0, y, 0), (x - .10, y - .10, z - .10), (x + .10, y + .12, z + .10), ('char', 'glow')); s.move(j, every, None, ry=[0, 360 if k % 2 else -360], y=[0, .10, 0, -.10]); s.tube([(0, y + .17, 0), (x * .55, y + .20, z * .55), (x, y + .04, z)], .006, 'iron', n=4, bone=j)
                with s.at((x, y, z), (0, a, 0)):
                    for q in (-1, 1):
                        w = joint(s, 'Wing%d%d' % (k, q > 0), (0, .02, 0), (q * .02, -.1, -.05), (q * .3, .15, .05), 'plum', 'Bat%d' % k); s.move(w, .42, None, k * .1, rz=[-30 * q, 42 * q])
        else:
            for k, (x, l) in enumerate(((-.62, .75), (0, 1.05), (.62, .6))):
                j = joint(s, 'Bulb%d' % k, (x, -l - .02, 0), (x - .15, -l - .40, -.15), (x + .15, -l - .06, .15)); s.move(j, 4.0 + .8 * k, 1.6, k * 1.3, rz=[0, 6, -5, 3, 0], big=[1, 1.05, 1, 1.03, 1]); s.fx('halo', (x, -l - .22, 0), bone=j, size=.7, colour='Glow'); s.fx('bolts', (x, -l - .22, 0), bone=j, n=1, size=.10, colour='Glow')
            g = joint(s, 'Gear', (0, -.22, .10), (-.05, -.27, .05), (.05, -.17, .2)); s.move(g, 6.0, None, rz=[0, 360]); s.fx('steam', (.62, -.02, .06), n=3, size=.10, rise=.2)
    _table(s, i)


# ------------------------------------------------------------------ on the walls
def Art(s, i):
    at = lambda k: s.at(*WALLS[k])

    def swings(name, where, lo, hi, top, by=4, every=4.5, m=None, shift=0.0, **k):
        """Something hung up by its top."""
        with at(where):
            j = joint(s, name, top, lo, hi, m); s.move(j, every, None, shift, **(k or dict(rz=[0, by, 0, -by]))); return j
    if i == 0:
        with at('portrait'):                        # his eyes follow you: they always do
            for q in (-1, 1):
                j = joint(s, 'Eye%d' % (q > 0), (q * .08, .04, .05), (q * .08 - .02, .02, .052), (q * .08 + .02, .06, .056), 'ink'); s.move(j, 6.0, 2.6, x=[0, .026, .026, -.026, -.026, 0])
        with at('side'):
            for k, x in enumerate((-.20, .20)):
                j = s.joint('Pennant%d' % k, (x, (.42, .30)[k], .04)); flow(s, j, (x - .18, -.6, 0), (x + .18, .3, .12), (.42, .30)[k], -.4); s.move(j, 4.0 + k * .6, None, k, rx=[0, -7, 0, -3], rz=[0, 3, 0, -3])
        swings('Scarf', 'door', (.1, -.6, .05), (.4, .1, .2), (.22, .30, .14), m=('red', 'amber'))
        for k in range(9):
            x, y = -1.2 + .30 * k, .16 - .10 * math.sin(math.pi * k / 8); swings('Flag%d' % k, 'wide', (x - .02, y - .14, 0), (x + .02, y - .10, .1), (x, y, .05), m=('pad', 'gold', 'white'), every=3.4 + .2 * (k % 4), shift=k * .4, rx=[0, -9, 0, -3])
        with at('desk'): s.fx('sparkle', (.55, -.22, .06), n=2, spread=.06, rise=.04); s.fx('dust', (0, 0, .3), n=4, spread=.5, rise=.3)
    elif i == 1:
        for k, x in enumerate((-.24, 0, .24)):
            swings('Herbs%d' % k, 'side', (x - .11, -.4, .03), (x + .11, .39, .2), (x, .40, .07), 5, 4.0 + .5 * k, shift=k * 1.1)
        with at('desk'): j = joint(s, 'Wreath', (0, .34, .05), (-.6, -.6, -.1), (.6, .6, .3)); s.move(j, 7.0, None, rz=[0, 2.5, 0, -2.5]); s.fx('bees', (0, 0, .25), n=2, spread=.4); s.fx('petals', (0, -.2, .12), n=2, spread=.3, rise=.7)
        with at('wide'): [s.tube([(-1.3 + .26 * k, .14 - .07 * math.sin(k * 1.3), .06), (-1.3 + .26 * k, .05 - .07 * math.sin(k * 1.3), .06)], .008, 'green', n=4) for k in range(1, 11, 2)]          # (every light on a stalk)
        swings('Ivy', 'wide', (-1.5, -.2, 0), (1.5, .5, .2), (0, .14, .06), rx=[0, -5, 0, 1])
        with at('wide'): [s.fx('sparkle', (-1.3 + .26 * k, .04 - .07 * math.sin(k * 1.3), .10), n=1, spread=.03, rise=.03, colour='Glow') for k in range(1, 11, 2)]
    elif i == 2:
        with at('portrait'): s.box((0, -.075, .048), (.42, .012, .012), 'dark'); s.box((0, .225, .048), (.05, .012, .012), 'dark'); j = joint(s, 'Ship', (0, -.16, .05), (-.3, -.24, .044), (.3, .4, .06), ('wood', 'dark', 'white', 'cream')); s.move(j, 4.6, None, rz=[0, 6, 0, -6], y=[0, .012, 0, -.012])
        with at('desk'): j = joint(s, 'Fish', (-.04, 0, .10), (-.5, -.2, .08), (.6, .3, .2), ('teal', 'sky', 'ink')); s.move(j, 9.0, 1.5, rz=[0, 14, -14, 12, -8, 0], y=[0, .10, 0, .05, 0, 0]); s.fx('drips', (0, -.12, .16), n=2, spread=.25)          # (it got away again)
        swings('Oilskins', 'door', (-.4, -.4, .05), (.4, .5, .3), (0, .36, .08), 3); swings('Net', 'wide', (-1.4, -.4, 0), (1.4, .4, .3), (0, .18, .05), rx=[0, -7, 0, 0])
        with at('door'): s.fx('drips', (0, -.50, .13), n=3, spread=.2, rise=.4)
        with at('tall'): j = joint(s, 'Ring', (0, .38, .05), (-.4, -.5, 0), (.4, .5, .2)); s.move(j, 5.5, None, rz=[0, 4, 0, -4])
    elif i == 3:
        with at('side'): j = joint(s, 'Rays', (0, 0, .045), (-.5, -.5, .02), (.5, .5, .06), 'gold', size=.5); s.move(j, 24.0, None, rz=[0, 360]); s.fx('halo', (0, 0, .12), size=.8, colour='#ffd070')
        swings('Cloak', 'door', (-.4, -.7, .05), (.4, .34, .3), (0, .36, .10), 3)
        with at('wide'):
            for k, x in enumerate(np.linspace(-1.1, 1.1, 8)):
                j = joint(s, 'Star%d' % k, (x, .10, .045), (x - .07, -.4, 0), (x + .07, .08, .1)); s.move(j, 3.4 + .3 * k, None, k * .7, rz=[0, 9, 0, -9])
        with at('portrait'): s.fx('sparkle', (0, 0, .08), n=6, spread=.34, rise=.35, colour='Glow')
        with at('desk'): s.fx('stars', (0, 0, .10), n=3, spread=.5, rise=.3)
        with at('tall'): s.fx('moons', (0, .1, .12), n=2, spread=.2, size=.07)
    elif i == 4:
        with at('desk'): j = s.joint('Dragon', (-.62, -.10, .05)); flow(s, j, (-.8, -.4, 0), (1.1, .5, .2), -.62, .7, axis=0); s.move(j, 6.0, None, rz=[0, 3, 0, -3]); s.fx('sparks', (.98, .14, .08), n=4, rise=.25, size=.035); s.fx('smoke', (.80, .22, .10), n=2, size=.10, rise=.4)
        with at('side'): s.fx('flame', (0, .14, .13), size=.40, colour='Glow'); s.fx('sparks', (0, .3, .13), n=3, rise=.5); s.fx('halo', (0, .25, .14), size=.9, colour='Glow')
        swings('Chain', 'wide', (-1.4, -.3, 0), (1.4, .3, .15), (0, .16, .06), rx=[0, -5, 0, 0]); swings('Apron', 'door', (-.4, -.6, .04), (.4, .3, .2), (0, .34, .06), 2.5)
        with at('portrait'): s.fx('glints', (0, 0, .16), n=3, spread=.25, rise=.3)
        for k, y in enumerate((.36, 0, -.36)):
            swings('Shoe%d' % k, 'tall', (-.2, y - .2, 0), (.2, y + .2, .12), (0, y + .16, .05), 5, 3.6 + k * .4, shift=k)
    elif i == 5:
        swings('Coat', 'door', (-.45, -.5, .05), (.45, .34, .3), (0, .34, .10), 3); swings('Wreath', 'side', (-.6, -.6, -.1), (.6, .6, .3), (0, .28, .05), 2.5, 6.0)
        with at('portrait'): s.fx('snow', (0, .28, .08), n=6, spread=.42, rise=.6, size=.035)
        with at('wide'): s.fx('drips', (0, -.12, .08), n=4, spread=1.1, rise=.5, colour='#c0ecff'); s.fx('sparkle', (0, 0, .1), n=5, spread=1.1, rise=.15, colour='#d0f4ff')
        for q in (-1, 1):
            swings('Shoe%d' % (q > 0), 'tall', (q * .24 - .2, -.6, 0), (q * .24 + .2, .5, .1), (q * .24, .36, .05), 3, 5.0, shift=q)
        with at('desk'): s.fx('sparkle', (0, .2, .16), n=4, spread=.5, rise=.2, colour='#e8f8ff')
    elif i == 6:
        with at('desk'):                            # off they go
            _, P = found(s, (-1, -.3, .0), (1, .4, .2), ('char', 'glow')); back = s._m[-1][:3, :3] @ np.array([0, 0, -.036])          # (flat to the wall, all of them)
            for v in np.concatenate(P):
                s.v[v] = np.array(s.v[v], float) + back
            for k, (x, y, a, r) in enumerate(((-.52, .10, 8, 1.0), (-.12, -.06, -6, 1.25), (.32, .12, 10, .9), (.60, -.10, -12, .75))):
                j = joint(s, 'Bat%d' % k, (x, y, 0), (x - .12, y - .1, -.03), (x + .12, y + .16, .14)); s.move(j, 5.0 + k * .8, 2.4, k * 1.1, rz=[0, 5, -5, 4, 0], tall=[1, .86, 1.08, .86, 1.06, .9, 1])
        with at('wide'): t = [1, 2.2, 2.2, 1.6, 2.3, 1]; j = joint(s, 'Thread', (.9, .12, .06), (.88, -.10, .02), (.92, .0, .2), 'white', size=.5); s.move(j, 9.0, 4.0, tall=t); b = joint(s, 'Spider', (.9, -.28, .08), (.7, -.45, .02), (1.1, -.16, .2), 'char', size=.2); s.move(b, 9.0, 4.0, y=[-.36 * (q - 1) for q in t]); hub(s, (.9, -.24, .08), .016, 'char', 'Spider')
        swings('Cloak', 'door', (-.45, -.7, .05), (.45, .34, .35), (0, .36, .10), 3.5)
        with at('portrait'):
            for q in (-1, 1):
                j = joint(s, 'Eye%d' % (q > 0), (q * .06, .08, .046), (q * .06 - .02, .05, .05), (q * .06 + .02, .11, .056), 'glow'); s.move(j, 6.0, .5, 1.0, big=[1, .2, .2, 1])
        with at('side'): s.fx('wisps', (0, .1, .14), n=2, spread=.12, rise=.5, colour='#c0a0ff'); j = joint(s, 'Mask', (0, -.2, .03), (-.3, -.4, 0), (.3, .6, .2)); s.move(j, 10.0, 2.0, rz=[0, 7, -5, 0])
        with at('tall'): s.fx('eyes', (.02, .16, .08), size=.13, life=6.0)
    else:
        with at('tall'):
            for k, y in enumerate((.40, .02, -.36)):
                s.tube([(0, y, 0), (0, y, .062)], .013, 'gold', n=6)
                for n, (m, every) in enumerate((('ink', 60.0 - 14 * k), ('red', 9.0 + 3 * k))):
                    lo, hi = (-.09, y - .03, .050), (.09, y + .12, .056)
                    V, P = found(s, lo, hi, m, .125)
                    P = [ix for ix in P if (V[ix].max(0) - V[ix].min(0)).max() > .05]; j = s.joint('Hand%d%d' % (k, n), (0, y, .05))
                    for ix in P:
                        for v in ix:
                            s.w[v] = [(j, 1.0)]
                    s.move(j, every, None, rz=[0, -360 if k != 1 else 360])
        with at('desk'):
            for k, (x, y, r, a) in enumerate(((-.50, 0, .24, 1), (-.15, .12, .16, -1), (.14, -.02, .20, 1), (.48, .08, .22, -1), (.76, -.08, .13, 1))):
                j = joint(s, 'Gear%d' % k, (x, y, .05), (x - .05, y - .05, 0), (x + .05, y + .05, .14)); s.move(j, 32 * r, None, rz=[0, 360 * a])
        with at('side'): hub(s, (.10, -.10, .058), .034, 'copper'); j = joint(s, 'Lever', (.10, -.10, .06), (.05, -.05, .08), (.18, .25, .3), ('steel', 'red')); s.move(j, 8.0, 2.0, rx=[0, 40, 40, 0]); s.fx('steam', (-.10, .22, .30), n=3, size=.10, rise=.3)
        with at('wide'): [s.fx('bolts', (x, -.06, .12), n=1, size=.09, colour='Glow') for x in (-.8, 0, .8)]
        with at('portrait'): s.fx('birds', (0, .1, .12), n=1, spread=.25, rise=.1, size=.08)


# ------------------------------------------------------------------ company
def Pet(s, i):
    for n, ((x, y, z), yaw) in enumerate((((-4.72, 0, 5.02), 0), ((4.62, 0, 4.86), 40))):          # the plants
        with s.at((x, y, z), (0, yaw, 0)):
            lo, hi = (-.7, .40, -.7), (.7, 2.4, .7)
            if i == 6:                              # they bite
                for k, (a, h2) in enumerate(((.4, .95), (2.6, .70), (4.6, .82)) if n else ((1.0, .85), (3.6, .6))):
                    p = np.array([.24 * math.cos(a), .36 + h2, .24 * math.sin(a)])
                    with s.at(p, (0, 90 - math.degrees(a), 0)):
                        for q in (-1, 1):
                            j = joint(s, 'Jaw%d%d%d' % (n, k, q > 0), (0, 0, 0), (-.12, q * .012, .04), (.12, q * .14, .26), ('plum', 'bone')); s.move(j, 5.0 + k * 1.1 + n * .6, 1.0, k * 1.7, rx=[0, -26 * q, 10 * q, -16 * q, 8 * q, 0]); s.nears[j] = dict(s.moves[j], reach=1.6, every=1.1, lasts=.8)
            else:
                j = s.joint('Plant%d' % n, (0, .36, 0)); flow(s, j, lo, hi, .38, 1.5); s.move(j, 5.0 + n * .8, None, n * 1.3, rz=[0, 3.2, 0, -3.0], rx=[1.5, 0, -1.8, 0])
            if i == 1: s.fx('petals', (0, 1.0, 0), n=2, spread=.3, rise=.8)
            elif i == 2: s.fx('bubbles', (0, .6, 0), n=4, spread=.2, rise=1.0)
            elif i == 3: s.fx('sparkle', (0, 1.3 + .3 * n, .05), n=3, spread=.25, rise=.2, colour='Glow')
            elif i == 4: s.fx('sparks', (0, .8, 0), n=4, spread=.2, rise=.7)
            elif i == 5: s.fx('snow', (0, 1.5, 0), n=5, spread=.4, rise=1.0)
            elif i == 7: s.fx('glints', (0, .9, 0), n=2, spread=.25, rise=.4)
    with s.at((4.42, 0, .84), (0, -38, 0)):
        if i == 0:
            b = joint(s, 'Owl', (0, 1.20, 0), (-.3, 1.22, -.3), (.3, 1.56, .3)); s.move(b, 4.2, None, tall=[1, 1.03, 1, .985]); h = joint(s, 'Head', (0, 1.58, .02), (-.3, 1.57, -.3), (.3, 2.0, .35), parent='Owl'); s.move(h, 7.0, 2.6, ry=[0, 80, 80, -60, -60, 0], rz=[0, 0, 16, 0, 0, 0]); s.look(h, 4.5, 120, 20); s.fx('feathers', (0, 1.4, 0), n=1, rise=1.1); s.fx('what', (0, 2.0, .05), life=9.0)
        elif i == 1:
            with s.at((-.14, .135, .04), (0, 20, 0)):
                j = joint(s, 'Rabbit', (0, -.015, 0), (-.2, .05, -.2), (.2, .42, .3)); s.move(j, 6.5, 1.0, tall=[1, 1.14, .90, 1.07, .97, 1]); [hub(s, (q * .042, .36, .078), .031, 'white', 'Rabbit') for q in (-1, 1)]; [s.move(joint(s, 'Ear%d' % (q > 0), (q * .04, .34, .08), (q * .01, .40, -.1), (q * .2, .7, .15), 'white', 'Rabbit'), 3.6 + q * .5, .9, q + 1.0, rz=[0, -22 * q, 6 * q, 0], rx=[0, 14, 0, 0]) for q in (-1, 1)]; s.look(j, 3.0, 40)
            with s.at((.20, .135, .06), (0, -24, 0)):
                k = joint(s, 'Hedgehog', (0, -.015, .02), (-.4, .0, -.4), (.4, .5, .5)); s.move(k, 5.0, 2.0, 2.0, rx=[0, 3, 0, 4, 0], tall=[1, 1.05, 1, 1.05, 1])
            s.fx('hearts', (0, .75, .05), n=1, life=5.0)
        elif i == 2:
            V, P = found(s, (-.45, .66, -.35), (.45, 1.3, .35), ('coral', 'white', 'ink')); down = s._m[-1][:3, :3] @ np.array([0, -.085, 0])          # (it sits on the sand)
            for ix in P:
                for v in ix:
                    s.v[v] = np.array(s.v[v], float) + down
            b = joint(s, 'Octopus', (0, .665, 0), (-.45, .60, -.35), (.45, 1.3, .35), ('coral', 'white', 'ink')); s.move(b, 4.0, None, tall=[1, 1.08, 1, .95]); s.look(b, 3.5, 30)
            V, P = found(s, (-.45, .60, -.35), (.45, .87, .35), 'coral'); P = [ix for ix in P if (V[ix].max(0) - V[ix].min(0))[1] < .28]
            for k, ix in enumerate(P):
                if k % 2:                           # (every other arm; it's leaning on the rest)
                    q = V[ix]; r = np.hypot(q[:, 0], q[:, 2]); a = np.argmin(r); j = s.joint('Arm%d' % k, tuple(q[a]), 'Octopus'); s.move(j, 3.2 + .3 * k, None, k * .8, ry=[0, 12, 0, -12], rz=[0, 10, 0, -8])
                    for v, w in zip(ix, np.clip((r - .10) / .22, 0, 1)):
                        s.w[v] = [('Octopus', 1.0 - w), (j, float(w))] if .004 < w < .996 else [(j, 1.0)] if w >= .996 else [('Octopus', 1.0)]
            s.fx('bubbles', (.28, .75, .10), n=5, spread=.06, rise=.5); s.fx('minnows', (0, 1.1, 0), n=2, spread=.25, rise=.08, size=.07)
        elif i == 3:
            j = joint(s, 'Cat', (0, .20, 0), (-.45, .22, -.4), (.45, .60, .45), ('navy', 'glow', 'ink')); s.move(j, 4.6, None, tall=[1, 1.06, 1, .99]); t = s.joint('Mobile', (-.50, 1.5, -.32)); take(s, t, (-.8, .4, -.5), (-.2, 1.6, -.1), ('glow', 'gold')); s.move(t, 11.0, None, ry=[0, 360]); s.fx('zzz', (.25, .55, .2), n=2); s.fx('stars', (0, .5, .05), n=3, spread=.25, rise=.5)
        elif i == 4:
            with s.at((0, .28, 0)):
                j = s.joint('Dragon', (0, .08, .10)); flow(s, j, (-.6, .0, -.5), (.7, 1.0, .6), .10, .34); s.move(j, 5.0, None, ry=[0, 7, 0, -7], rx=[2, 0, -2, 0]); h = s.joint('Head', (.10, .40, .10), 'Dragon'); take(s, h, (-.15, .40, -.15), (.35, .75, .50), ('red', 'gold', 'glow', 'flame', 'ember', 'amber'), size=.3); s.move(h, 6.5, 2.2, ry=[0, 26, 26, -20, 0], rz=[0, 0, 10, 0, 0]); s.look(h, 3.5, 60, 20); s.fx('smoke', (.12, .46, .32), bone=h, n=3, size=.10, rise=.4); s.fx('sparks', (.12, .43, .30), bone=h, n=3, size=.035, rise=.2)
            s.fx('sparks', (0, .35, 0), n=5, spread=.35, rise=.6)
        elif i == 5:
            for n, (x, z, a, k) in enumerate(((-.16, 0, 14, 1.0), (.24, .08, -20, .72))):
                with s.at((x, .10, z), (0, a, 0), k):
                    j = joint(s, 'Penguin%d' % n, (0, 0, 0), (-.3, -.02, -.3), (.3, .8, .4)); s.move(j, 5.0 + n, 2.4, n * 2.2, rz=[0, 9, -9, 9, -9, 0], y=[0, .02, 0, .02, 0, 0]); s.look(j, 4.0, 60)
                    for q in (-1, 1):
                        f = joint(s, 'Flipper%d%d' % (n, q > 0), (q * .16, .42, 0), (q * .14, .1, -.1), (q * .3, .45, .1), 'char', 'Penguin%d' % n); s.move(f, 5.0 + n, 2.4, n * 2.2, rz=[0, 40 * q, 8 * q, 44 * q, 8 * q, 0])
            s.fx('snow', (0, 1.2, 0), n=8, spread=.6, rise=1.0); s.fx('hearts', (0, 1.0, .1), n=1, life=6.0)
        elif i == 6:
            with s.at((0, .74, 0), (0, 0, 0), 1.15):
                h = joint(s, 'Head', (0, .38, .03), (-.2, .38, -.1), (.2, .7, .25), ('char', 'glow', 'ink')); s.move(h, 8.0, 2.4, ry=[0, 34, 34, -30, 0], rz=[0, 0, -10, 0, 0]); s.look(h, 4.5, 80, 20); t = s.joint('Tail', (.06, .04, -.12)); flow(s, t, (.05, .0, -.2), (.4, .2, .3), -.12, .20, axis=2, m='char'); s.move(t, 3.4, None, ry=[0, -16, 4, -22])
            s.fx('wisps', (0, 1.4, 0), n=2, spread=.2, rise=.6, colour='#b090ff'); s.fx('paws', (0, .02, .6), n=2, spread=.4, colour='#b090ff')
        else:
            h = joint(s, 'Head', (0, .56, .26), (-.3, .55, .22), (.3, .95, .75), ('copper', 'brass', 'ink', 'gold', 'glow')); s.move(h, 6.0, 1.8, rz=[0, 16, 16, -10, 0]); s.look(h, 4.0, 60, 15); t = joint(s, 'Tail', (0, .50, -.38), (-.1, .5, -.6), (.1, .85, -.38), ('steel', 'red')); s.move(t, .9, None, rz=[-22, 22]); k = joint(s, 'Key', (-.18, .48, 0), (-.5, .35, -.15), (-.2, .6, .15), 'gold', rot=(0, 90, 0)); s.move(k, 7.0, None, rz=[0, 360]); g = joint(s, 'Gear', (.18, .46, 0), (.13, .4, -.06), (.26, .52, .06), rot=(0, 90, 0)); s.move(g, 3.0, None, rz=[0, -360]); s.fx('steam', (0, .80, .36), bone=h, n=2, size=.08, rise=.25); s.fx('hearts', (0, 1.0, .4), n=1, life=6.0)


# ------------------------------------------------------------------ underfoot, and at the window
def Rug(s, i):
    c = (1.65, .03, 2.9)
    if i in (0, 3, 4, 7):                           # what's in the middle of it turns
        j = joint(s, 'Middle', c, (.6, .0295, 1.8), (2.7, .0305, 4.0)); V = here(s); [s.w.__setitem__(k, [(j, 1.0)]) for k in range(len(V)) if abs(V[k][1] - .030) < 4e-4]; s.move(j, (40.0, 60.0, 30.0, 24.0)[(0, 3, 4, 7).index(i)], None, ry=[0, 360 if i != 7 else -360])
    else:
        j = s.joint('Pile', c); V = here(s); r = np.hypot((V[:, 0] - c[0]) / 1.7, (V[:, 2] - c[2]) / 1.5)
        for k in range(len(V)):
            if V[k][1] < .1 and r[k] < .72:
                w = float(1 - r[k] / .72); s.w[k] = [('Root', 1 - w), (j, w)]
        s.move(j, 6.0 + i, None, big=[1, 1.0 + .012 * i, 1, 1.0])
    s.fx(*{0: ('suns', (1.65, .10, 2.9)), 1: ('leaves', (1.65, 1.0, 2.9)), 2: ('shells', (1.65, .08, 2.9)), 3: ('stars', (1.65, .08, 2.9)), 4: ('sparks', (1.65, .06, 2.9)), 5: ('snow', (1.65, 1.1, 2.9)), 6: ('eyes', (1.65, .30, 3.1)), 7: ('gears', (1.65, .06, 2.9))}[i], **{0: dict(size=.7, alpha=.5), 1: dict(n=4, spread=1.2, rise=.9), 2: dict(n=2, spread=1.0, rise=.4), 3: dict(n=5, spread=1.2, rise=.5), 4: dict(n=7, spread=1.2, rise=.5), 5: dict(n=9, spread=1.2, rise=1.0), 6: dict(size=.20, life=7.0, colour='#ff8a8a'), 7: dict(n=3, spread=.9, rise=.35)}[i])
    s.fx('dust', (-1.55, STEP + .15, 7.0), n=3, spread=.6, rise=.2)


def Drape(s, i):
    x0, x1, y0, y1 = _window(); z = D - .24; top = y1 + .16
    for q in (-1, 1):                               # a draught, one side and then the other
        x = x0 if q < 0 else x1
        if i in (0, 2, 3, 4, 5, 6):
            j = s.joint('Curtain%d' % (q > 0), (x, top, z)); m = {0: 'cloth', 3: 'pad'}.get(i, 'cloth'); V, P = found(s, (x - .8, .3, z - .2), (x + .8, top, z + .2), m)
            for ix in P:
                if (V[ix].max(0) - V[ix].min(0))[1] > .3 or i != 2:
                    for v in ix:
                        w = float(np.clip((top - .05 - V[v][1]) / (top - .6), 0, 1)) ** 1.5; s.w[v] = [('Root', 1 - w), (j, w)] if .004 < w < .996 else [(j, 1.0)] if w >= .996 else [('Root', 1.0)]
            tie = found(s, (q * 2.42 - .3, 1.5, z - .2), (q * 2.42 + .3, 1.95, z + .2), ('gold', 'white'))[1] if i in (0, 3, 5, 6) else []
            for ix in found(s, (q * 2.35 - .4, .8, z - .2), (q * 2.35 + .4, top - .3, z), 'glow')[1] if i == 3 else []:          # (the stars sewn on them)
                w = float(np.clip((top - .05 - V[ix][:, 1].mean()) / (top - .6), 0, 1)) ** 1.5; [s.w.__setitem__(int(v), [('Root', 1 - w), (j, w)]) for v in ix]
            for ix in tie:
                w = float(np.clip((top - .05 - 1.75) / (top - .6), 0, 1)) ** 1.5; [s.w.__setitem__(int(v), [('Root', 1 - w), (j, w)]) for v in ix]
            k = (1.0, 1.6, 1.4, 2.0, .9, .8, .7, 1.0)[i]; s.move(j, 6.0 + .6 * i + .5 * (q > 0), None, 1.3 * (q > 0), rx=[0, 2.2 * k, .3, -.8 * k], rz=[0, .8 * k * q, 0, -.6 * k * q])
    if i == 0: s.fx('dust', (0, 2.2, z - .5), n=7, spread=1.8, rise=1.0)
    elif i == 1:
        for k, (x, l) in enumerate(((-2.45, 2.3), (-2.1, 1.3), (-1.3, .7), (.2, .55), (1.4, .8), (2.15, 1.5), (2.5, 2.2))):
            j = s.joint('Vine%d' % k, (x, top, z)); V, P = found(s, (x - .16, top - l - .3, z - .15), (x + .16, top - .20, z + .15))
            for ix in P:
                for v in ix:
                    w = float(np.clip((top - V[v][1]) / l, 0, 1)); s.w[v] = [('Root', 1 - w), (j, w)] if .004 < w < .996 else [(j, 1.0)] if w >= .996 else [('Root', 1.0)]
            s.move(j, 4.4 + .4 * k, None, k * .8, rz=[0, 4, 0, -4], rx=[2, 0, -2, 0])
        s.fx('petals', (0, top - .3, z - .1), n=6, spread=2.2, rise=2.0); s.fx('moths', (0, top - .6, z - .3), n=2, spread=1.4)
    elif i == 2:
        j = s.joint('Sail', (0, top - .02, z)); V, P = found(s, (x0 - .1, top - 1.4, z - .3), (x1 + .1, top - .1, z + .02), ('cloth', 'padd')); P = [ix for ix in P if (V[ix].max(0) - V[ix].min(0))[0] > .4]
        for ix in P:
            for v in ix:
                w = float(np.clip((top - V[v][1]) / .8, 0, 1)); s.w[v] = [('Root', 1 - w), (j, w)] if .004 < w < .996 else [(j, 1.0)] if w >= .996 else [('Root', 1.0)]
        s.move(j, 5.6, None, rx=[0, 9, 2, -4]); s.fx('feathers', (0, top - .3, z - .3), n=2, spread=1.6, rise=2.0)
    elif i == 3: s.fx('stars', (0, top - .8, z - .1), n=8, spread=2.0, rise=.9); s.fx('sparkle', (0, 2.2, z - .1), n=8, spread=2.3, rise=1.0, colour='Glow')
    elif i == 4:
        for k, x in enumerate(np.linspace(-2.4, 2.4, 12)):
            j = joint(s, 'Tab%d' % k, (x, top - .06, z), (x - .1, top - .5, z - .1), (x + .1, top - .1, z + .1), ('pad', 'leather')); s.move(j, 3.0 + .25 * (k % 5), None, k * .5, rx=[0, 8, 0, -8])
        s.fx('sparks', (0, top - .4, z - .1), n=5, spread=2.2, rise=.4)
    elif i == 5: s.fx('drips', (0, top - .5, z), n=6, spread=2.4, rise=1.4, colour='#c0ecff'); s.fx('snow', (0, top - .2, z - .2), n=9, spread=2.3, rise=2.0); s.fx('sparkle', (0, top - .3, z), n=6, spread=2.4, rise=.2, colour='#d8f8ff')
    elif i == 6: s.fx('dust', (0, 2.0, z - .4), n=6, spread=1.8, rise=1.0, colour='#d0a0ff'); s.fx('moths', (0, top - .5, z - .3), n=2, spread=1.6, colour='#c0a8e8')
    else:                                           # it can't decide how much of the morning to let in
        j = s.joint('Blind', (0, top, z - .09)); V, P = found(s, (x0, top - 1.0, z - .2), (x1, top - .3, z), ('cloth', 'brass')); P = [ix for ix in P if (V[ix].max(0) - V[ix].min(0))[0] > 2.0]
        for ix in P:
            for v in ix:
                w = float(np.clip((top - .05 - V[v][1]) / .70, 0, 1)); s.w[v] = [('Root', 1 - w), (j, w)] if .004 < w < .996 else [(j, 1.0)] if w >= .996 else [('Root', 1.0)]
        s.move(j, 14.0, 6.0, y=[0, -.7, -.7, -1.1, -1.1, -.3, 0])
        for q in (-1, 1):
            s.tube([(q * (x1 + .22), top, z), (q * (x1 + .46), top, z)], .032, 'steel', n=7); s.box((q * (x1 + .46), top, (z + D) / 2), (.05, .12, D - z + .03), 'brass', bevel=.008); q > 0 and s.tube([(x1 + .38, top, z), (x1 + .38, top - .2, z - .05)], .012, 'steel', n=4)
            g = joint(s, 'Cog%d' % (q > 0), (q * (x1 + .38), top, z), (q * (x1 + .38) - .1, top - .05, z - .05), (q * (x1 + .38) + .1, top + .05, z + .05), ('brass', 'gold'), rot=(0, 90, 0)); s.move(g, 14.0, 6.0, rz=[0, 280, 280, 440, 440, 120, 0])
        s.fx('dust', (0, 1.8, z - .4), n=5, spread=1.6, rise=.8)


# ------------------------------------------------------------------ the hearths (the flames in them are the game's)
def Hearth(s, i):
    with s.at(*HEARTH):
        s.fx('sparks', (0, .5, .45), n=5, spread=.22, rise=.9, size=.035)
        if i == 0:
            for k, (m, every) in enumerate((('ink', 60.0), )):
                j = joint(s, 'Hand', (0, 1.707, .612), (-.02, 1.72, .60), (.05, 1.76, .63), 'ink', size=.10); s.move(j, every, None, rz=[0, -360])
            g = joint(s, 'Globe', (1.02, 1.632, .50), (.9, 1.55, .4), (1.14, 1.72, .6), 'globe', rot=(0, 0, -18)); s.move(g, 12.0, None, ry=[0, 360]); [s.fx('flame', (q * .62, 1.82, .52), size=.10) for q in (-1, 1)]; s.fx('smoke', (0, 1.15, .72), n=2, size=.12, rise=.4, alpha=.25)
        elif i == 1:
            for k, (x, y, z, r) in enumerate(((-.72, .10, 1.02, .085), (-.86, .10, .93, .060), (.60, 1.62, .42, .070), (.73, 1.50, .43, .050))):
                j = joint(s, 'Cap%d' % k, (x + .01, y + r * 1.4, z), (x - .06, y + r * 1.42, z - .06), (x + .08, y + r * 2.4, z + .06), 'capr'); s.move(j, 3.4 + .5 * k, None, k, tall=[1, 1.14, 1, .92])
            s.fx('leaves', (0, 2.0, .7), n=3, spread=.8, rise=1.4); s.fx('bees', (.2, 1.9, .7), n=2, spread=.5); s.fx('smoke', (0, 1.08, .82), n=2, size=.12, rise=.4, alpha=.25)
        elif i == 2:                                # the kettle's on
            j = joint(s, 'Kettle', (-.72, 1.772, .23), (-1.0, 1.775, 0), (-.4, 2.1, .5), size=.4); s.move(j, 6.0, 2.2, rz=[0, 2.4, -2.4, 2.4, -2.4, 2.4, -2.4, 0]); s.fx('steam', (-.49, 1.95, .16), n=5, size=.14); d = s.joint('Door', (.372, .60, .93)); take(s, d, (.36, .2, .9), (1.0, 1.0, 1.7), ('brass', 'hotglass', 'castd', 'gold', 'darkt'), size=.8); s.move(d, 9.0, None, ry=[0, 5, 0, -4]); s.fx('halo', (0, .6, 1.0), size=1.1, colour='#ff9a40')
        elif i == 3:                                # asleep, with a fire in his arms
            s.fx('zzz', (-.42, .42, .92), n=2, rise=.7); o = joint(s, 'Orb', (-.78, 1.985, .44), (-.9, 1.9, .3), (-.66, 2.1, .56), 'orb'); s.move(o, 5.0, None, y=[0, .04, 0, .015], big=[1, 1.04, 1, .98])
            with s.at((.78, 1.75, .44), (0, -24, 0)): t = joint(s, 'Scope', (0, .17, 0), (-.1, .10, -.2), (.1, .32, .25), ('nightd', 'moonm'), size=.3); s.move(t, 9.0, None, ry=[-30, 10, 40, 5], rx=[0, -10, 4, 6])
            s.fx('stars', (0, 1.6, .7), n=5, spread=.8, rise=.7); s.fx('sparkle', (0, 2.6, .55), n=6, spread=.35, rise=.5)
        elif i == 4:                                # it's not as asleep as it was
            for q in (-1, 1):
                j = joint(s, 'Eye%d' % (q > 0), (q * .54, 1.61, .80), (q * .54 - .1, 1.5, .86), (q * .54 + .1, 1.72, 1.0), ('ink', 'white'), size=.2); s.move(j, 7.0, 3.0, ry=[0, 16, 16, -16, -16, 0]); s.look(j, 4.0, 18); s.fx('smoke', (q * .20, 1.38, 1.27), n=3, size=.13, rise=.6)
            s.fx('halo', (0, .55, 1.0), size=1.4, colour='#ff7a30'); s.fx('sparks', (0, .6, 1.0), n=6, spread=.35, rise=1.2)
        elif i == 5:                                # the only snowman who's ever been fond of one
            h = joint(s, 'Head', (.62, 1.76, .62), (.45, 1.76, .4), (.8, 2.1, .9), ('snowy', 'accent', 'ink')); s.move(h, 7.0, 2.4, ry=[0, 24, 24, -24, 0], rz=[0, 8, 0, -8, 0]); s.look(h, 3.5, 60, 10); s.fx('drips', (0, 1.36, .95), n=5, spread=1.1, rise=.9, colour='#c0ecff'); s.fx('snow', (0, 2.4, .7), n=7, spread=1.0, rise=1.6); [s.fx('flame', (x, y, .5), size=.09) for x, y in ((-.67, 1.76), (-.83, 1.83), (-1.0, 1.74))]
        elif i == 6:                                # hung up by the mantel, and not altogether asleep
            for q in (-1, 1):
                j = joint(s, 'Bat%d' % (q > 0), (q * 1.02, 2.02, .56), (q * .86, 1.68, .4), (q * 1.18, 2.25, .75), ('bat', 'batw', 'nose', 'ink')); s.move(j, 5.0 + q * .6, None, q + 1.0, rz=[0, 4, 0, -4]); s.look(j, 3.0, 40)
                for e in (-1, 1):
                    x = q * 1.005 + e * .055; V, P = found(s, (x - .035, 1.78, .4), (x + .035, 1.90, .75), 'batw'); w = s.joint('Wing%d%d' % (q > 0, e > 0), (q * 1.005 + e * .02, 1.9, .58), 'Bat%d' % (q > 0)); [s.w.__setitem__(int(v), [(w, 1.0)]) for ix in P for v in ix]; s.move(w, 8.0 + q, 1.4, 2.0 + q, ry=[0, -34 * e, 6 * e, -24 * e, 0])
            [s.fx('flame', (x, y, .56), size=.09) for x, y in ((-.35, 2.02), (-.46, 1.88), (-.59, 1.97), (.43, 1.91), (.53, 1.99))]; s.fx('ghosts', (0, 1.9, .6), n=1, rise=.8); k = joint(s, 'Skull', (0, 1.72, .54), (-.2, 1.77, .4), (.2, 1.95, .75), ('skullm', 'ink')); s.move(k, 9.0, 2.0, ry=[0, 28, -28, 0]); s.look(k, 3.0, 60)
        else:
            for k, (x, y, r, a) in enumerate(((-1.02, 2.30, .31, 1), (-.70, 2.72, .235, -1), (.98, 2.42, .36, 1), (.66, 2.90, .22, -1))):
                j = joint(s, 'Gear%d' % k, (x, y, .13), (x - .06, y - .06, .05), (x + .06, y + .06, .22)); s.move(j, 26 * r, None, rz=[0, 360 * a])
            for q in (-1, 1):
                v = joint(s, 'Valve%d' % (q > 0), (q * 1.12, .90, .47), (q * 1.12 - .06, .84, .4), (q * 1.12 + .06, .96, .55), 'red'); s.move(v, 8.0 + q, 1.8, 2.0 * (q > 0), rz=[0, 160, 140, 0])
            n = joint(s, 'Needle', (0, 1.60, .70), (0, 1.60, .4), (.08, 1.67, .9), 'red', size=.15); s.move(n, 5.0, None, rz=[0, -26, 8, -14, 18]); s.fx('steam', (-.98, 1.6, .5), n=4, size=.16, rise=.7); s.fx('steam', (.98, 1.6, .5), n=4, size=.16, rise=.7); s.fx('halo', (0, .7, .95), size=1.1, colour='#ff9a40')


# ------------------------------------------------------------------ the seats
def Sofa(s, i):
    with s.at(*SOFA):
        y = .385 if i != 6 else .365; j = joint(s, 'Pot', (-.105, y, .148), (-.28, y + .02, 0), (.06, y + .30, .32), ('tp', 'gold'), size=.24); s.move(j, 11.0, 4.2, i * .7, rz=[0, -4, -15, -17, -15, 0, 0], rx=[0, 0, -4, -6, -4, 0, 0])          # (the pot sees to the cups by itself: over on the edge of its foot, and back)
        s.fx('steam', (.16, .44, -.10), n=2, size=.08, rise=.2); s.fx('steam', (.19, .44, .30), n=2, size=.08, rise=.2)
        if i == 0: p = joint(s, 'Pouf', (-1.52, 0, .2), (-1.9, .02, -.2), (-1.1, .6, .6)); s.move(p, 5.0, None, tall=[1, 1.04, 1, .98]); s.press(p, .8, .22); s.fx('dust', (0, 1.2, -1.2), n=6, spread=.9, rise=.5)
        elif i == 1:                                # a toadstool, who'd rather you asked
            p = s.joint('Stool', (-1.52, .20, .2)); take(s, p, (-1.95, .24, -.25), (-1.1, .8, .65)); s.move(p, 6.0, None, tall=[1, 1.06, 1, .95], rz=[0, 1.5, 0, -1.5]); s.press(p, .8, .35); s.fx('leaves', (.0, 1.1, -1.4), n=3, spread=.9, rise=.9); s.fx('fireflies', (.6, .7, -.6), n=4, spread=.9, rise=.3)
            for k, (x, y, z) in enumerate(((-.97, .42, -1.34), (1.55, .42, -.39))):
                c = joint(s, 'Cap%d' % k, (x, y - .02, z), (x - .02, y - .03, z - .02), (x + .02, y + .05, z + .02), 'capr'); s.move(c, 3.0 + k, None, k, tall=[1, 1.2, 1, .9])
        elif i == 2: p = joint(s, 'Barrel', (-1.52, 0, .2), (-1.9, .02, -.2), (-1.1, .6, .6)); s.move(p, 6.0, None, rz=[0, 1.6, 0, -1.6], ry=[0, 4, 0, -4]); s.fx('drips', (-.86, .30, -1.1), n=2, spread=.1); s.fx('shells', (.4, .35, -.6), n=1, spread=.8, rise=.3, life=5.0)
        elif i == 3:                                # it's only just come down
            p = joint(s, 'Puff', (-1.56, 0, .2), (-2.0, 0, -.3), (-1.1, .5, .7), size=.9); s.move(p, 6.0, None, tall=[1, 1.07, 1.02, .97]); s.press(p, .8, .3); n = 0
            for ix in found(s, (-1.1, 0, -1.9), (2.2, .4, .6), 'puff', .40)[1]:
                q = here(s)[ix]; c = (q.min(0) + q.max(0)) / 2; k = s.joint('Curl%d' % n, tuple(c)); [s.w.__setitem__(int(v), [(k, 1.0)]) for v in ix]; s.move(k, 4.0 + .43 * n, None, n * .7, big=[1, 1.08, 1.02, 1.05]); n += 1
            s.fx('stars', (0, .8, -1.4), n=5, spread=.9, rise=.6); s.fx('sparkle', (1.6, .7, .1), n=4, spread=.5, rise=.4)
        elif i == 4: p = joint(s, 'Brazier', (-1.52, 0, .2), (-1.9, .28, -.2), (-1.1, .6, .6)); s.move(p, 5.0, 1.6, tall=[1, 1.05, .98, 1.03, 1]); s.fx('sparks', (-1.52, .30, .2), n=5, spread=.34, rise=.6, size=.035); s.fx('halo', (-1.52, .18, .2), size=.9, colour='#ff8a40')
        elif i == 5: p = joint(s, 'Snowball', (-1.52, 0, .2), (-1.9, .02, -.2), (-1.1, .6, .6)); s.move(p, 7.0, 1.6, tall=[1, .92, 1.05, .98, 1]); s.press(p, .8, .25); s.fx('snow', (0, 1.5, -1.1), n=9, spread=1.1, rise=1.2); s.fx('sparkle', (0, .42, .1), n=3, spread=.4, rise=.08, colour='#d8f8ff')
        elif i == 6: p = joint(s, 'Pouf', (-1.52, 0, .2), (-1.9, .02, -.2), (-1.1, .6, .6)); s.move(p, 4.4, None, tall=[1, 1.05, 1, .97]); s.press(p, .8, .3); s.fx('wisps', (0, 1.1, -1.7), n=3, spread=.8, rise=.5, colour='#c0a0ff'); s.fx('eyes', (0, 1.25, -1.62), size=.16, life=7.0, colour='#ffb0b0')
        else:
            p = joint(s, 'Top', (-1.52, .27, .2), (-1.9, .28, -.2), (-1.1, .6, .6)); s.move(p, 8.0, 3.0, ry=[0, 180, 180, 360]); s.fx('steam', (-.93, .52, -1.10), n=3, size=.12, rise=.5); s.fx('steam', (1.67, .52, .62), n=3, size=.12, rise=.5); s.fx('gears', (0, .45, -1.0), n=1, spread=.6, rise=.3, life=5.0)


# ------------------------------------------------------------------ the door, and what the room comes with
def Crest(s, i):
    if i == 0:
        for q in (-1, 1): j = joint(s, 'Eye%d' % (q > 0), (q * .07, .07, .10), (q * .07 - .02, .05, .09), (q * .07 + .02, .09, .13), 'ink'); s.move(j, 5.0, 2.0, x=[0, .02, .02, -.02, 0], y=[0, 0, .015, 0, 0]); s.nears[j] = dict(code=-1, a=.5, b=.3, reach=4.0)
        s.fx('feathers', (0, 0, .12), n=1, life=9.0, rise=.7)
    elif i == 1: j = joint(s, 'Leaf', (0, -.24, .03), (-.3, -.3, 0), (.3, .3, .12)); s.move(j, 4.0, None, rz=[0, 6, 0, -6]); s.fx('leaves', (0, .1, .12), n=2, rise=.8, life=6.0)
    elif i == 2: j = joint(s, 'Shell', (0, -.18, .04), (-.3, -.16, 0), (.3, .4, .1), 'shell'); s.move(j, 6.0, 2.0, tall=[1, .94, 1.04, 1], rx=[0, 0, -8, 0]); s.fx('bubbles', (0, .1, .10), n=3, rise=.4)
    elif i == 3: j = joint(s, 'Star', (0, 0, .05), (-.3, -.3, 0), (.3, .3, .12)); s.move(j, 9.0, 2.6, rz=[0, 144, 144]); s.fx('stars', (0, 0, .12), n=3, spread=.15, rise=.4)
    elif i == 4: j = joint(s, 'Flame', (0, -.24, .03), (-.3, -.3, 0), (.3, .4, .12)); s.move(j, 1.6, None, tall=[1, 1.06, .97, 1.04, .96], rz=[0, 2, -1.5, 1, -2]); s.fx('sparks', (0, .15, .10), n=3, rise=.5, size=.035)
    elif i == 5: j = joint(s, 'Flake', (0, 0, .03), (-.3, -.3, 0), (.3, .3, .12)); s.move(j, 24.0, None, rz=[0, 360]); s.fx('snow', (0, .2, .12), n=4, spread=.2, rise=.7)
    elif i == 6:
        j = joint(s, 'Bat', (0, .02, .03), (-.4, -.3, 0), (.4, .3, .12)); s.move(j, 6.0, 1.4, y=[0, .04, 0, .03, 0], tall=[1, .8, 1.15, .85, 1.1, 1]); s.fx('wisps', (0, 0, .10), n=1, rise=.4, colour='#c0a0ff')
    else: j = joint(s, 'Cog', (0, 0, .03), (-.3, -.3, 0), (.3, .3, .12)); s.move(j, 7.0, None, rz=[0, 360]); s.fx('steam', (0, .2, .10), n=2, size=.08, rise=.3)


def Plate(s):
    j = s.joint('Board', (0, .46, .02)); take(s, j, (-.6, -.4, 0), (.6, .30, .12)); s.move(j, 6.0, None, rx=[0, -1.2, 0, -.4], rz=[0, .5, 0, -.5]); s.fx('glints', (.40, .1, .12), n=1, life=6.0, rise=.2)


def Door(s):
    s.fx('halo', (.93, 1.95, .08), size=.55, colour='Glow'); s.fx('halo', (.93, 1.95, -.08), size=.55, colour='Glow')


def Mirror(s):
    j = joint(s, 'Star', (0, 2.86, .08), (-.25, 2.6, 0), (.25, 3.1, .2), 'gold', size=.5); s.move(j, 10.0, 2.4, rz=[0, 72, 72]); s.fx('sparkle', (0, 1.6, .12), n=5, spread=1.0, rise=1.0)


def Board(s):
    j = joint(s, 'Palette', (0, .93, .05), (-.35, .95, .02), (.35, 1.3, .12)); s.move(j, 7.0, None, rz=[0, 3, 0, -3]); s.fx('sparkle', (0, 1.04, .12), n=4, spread=.25, rise=.12)


def Fire(s):
    with s.at(*HEARTH):
        s.fx('sparks', (0, .45, .45), n=6, spread=.20, rise=1.0, size=.035, colour='#ffb050'); s.fx('smoke', (0, .62, .42), n=3, size=.14, rise=.35, alpha=.3)


# ------------------------------------------------------------------ and all of them come to life as they're made
def _alive(name, make):
    kind = name[4:]; i = int(kind[-1]) if kind[-1].isdigit() else None; f = globals().get(kind[:-1] if i is not None else kind)
    if not callable(f) or getattr(make, 'alive', False):
        return make

    def made(s):
        make(s); f(s, i) if i is not None else f(s)
    made.__name__ = getattr(make, '__name__', name); made.__doc__ = make.__doc__; made.alive = True; made.draws = getattr(make, 'draws', make); made.salt = str(getattr(make, 'salt', '')) + ''.join(inspect.getsource(g) for g in (f, loose, here, found, take, flow, joint, hub) + dict(Lamp=(_table, ), Desk=(_quill, )).get(kind.rstrip('0123456789'), ())); return made


props.REGISTRY['Dorm'] = [(e[0], _alive(e[0], e[1])) + tuple(e[2:]) for e in props.REGISTRY.get('Dorm', [])]
