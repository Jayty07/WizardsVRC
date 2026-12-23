"""Magic: the shapes spells, duel rings and floating things are made of (family Fx: one material each, @Fx, which the game's scripts swap as
they like; most fit a box a metre across, centred, unless they say otherwise), and what a wizard casts with (family Tool, painted; +Z is
away from the hand, the gems apart so they can take a school's colour)."""
import math

import numpy as np

from people import dk, lt
from props import prop
from props_green import card
from psxkit.paint import C
from psxkit.sculpt import bend, euler, lerp, vec

X, W = 'Fx', 'Tool'
TAU = math.tau


def fx(s):
    s.paint('fx', 'tile', C(1, 1, 1), slot='@Fx'); s.step = 99


def star(n, r0, r1, turn=0.0):
    return [((r0 if k % 2 == 0 else r1) * math.sin(k * math.pi / n + turn), (r0 if k % 2 == 0 else r1) * math.cos(k * math.pi / n + turn)) for k in range(2 * n)]


def flat(s, outline, y=0.0, hole=None):
    """A flat shape lying on the ground, facing up (outline (x, z)); hole: an inner outline with as many points."""
    o = np.array([(x, y, z) for x, z in outline]); n = len(o)
    if hole is None:
        v = np.concatenate([o, [o.mean(0)]]); f = [(n, k, (k + 1) % n) for k in range(n)]
    else:
        v = np.concatenate([o, [(x, y, z) for x, z in hole]]); f = [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    a = np.cross(v[f[0][1]] - v[f[0][0]], v[f[0][2]] - v[f[0][0]])
    s.mesh(v, f if a[1] > 0 else [q[::-1] for q in f], 'fx', orient=False)


# ------------------------------------------------------------------ the charms that circle a duellist (thousands of them: few faces)
@prop(X, 16, ground=None)
def Shield(s):
    """A round buckler with a beast's brow: a horned ridge over a boss. Faces +Z."""
    fx(s); P = [(-.40, .30), (-.52, .54), (-.24, .42), (0, .48), (.24, .42), (.52, .54), (.40, .30), (.42, -.04), (.24, -.34), (0, -.54), (-.24, -.34), (-.42, -.04)]
    n = len(P); v = [(x, y, .02) for x, y in P] + [(x * .62, y * .62, .10) for x, y in P] + [(0, .02, .24), (0, 0, -.06)]
    s.mesh(np.array(v), [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)] + [(n + k, n + (k + 1) % n, 2 * n) for k in range(n)] + [((k + 1) % n, k, 2 * n + 1) for k in range(n)], 'fx', crease=20)


@prop(X, 16, ground=None)
def Blade(s):
    """A leaf-bladed short sword, waisted, with a crescent guard, point up."""
    fx(s); sec = [(-.05, .055, .02), (.10, .045, .018), (.34, .105, .022), (.50, .075, .016), (.70, .004, .003)]
    s.rings([[(w, y, 0), (0, y, d), (-w, y, 0), (0, y, -d)] for y, w, d in sec], 'fx', cap0=False, crease=10)
    s.rings([[(x, y + .035, 0), (x, y, .04), (x, y - .035, 0), (x, y, -.04)] for x, y in ((-.24, .06), (-.13, -.07), (.13, -.07), (.24, .06))], 'fx', crease=20)
    s.rings([[(w, y, 0), (0, y, w), (-w, y, 0), (0, y, -w)] for y, w in ((-.09, .030), (-.30, .026), (-.33, .055), (-.40, .02))], 'fx', cap0=False, crease=20)


@prop(X, 16, ground=None)
def Trap(s):
    """A gaping jaw of a trap lying open: two toothed crescents on a hinge plate."""
    fx(s)
    for q in (-1, 1):
        A = [q * a for a in (.22, .62, 1.05, 1.50, 1.92, 2.35, 2.90)]; out = [(.46 * math.sin(a), .02 + .06 * math.sin(abs(a)), .46 * math.cos(a)) for a in A]; inn = [(.35 * math.sin(a), .06 + .10 * math.sin(abs(a)), .35 * math.cos(a)) for a in A]
        v = out + inn + [(x, y - .07, z) for x, y, z in out]; n = len(A); f = [(k, k + 1, n + k + 1, n + k) for k in range(n - 1)] + [(2 * n + k, 2 * n + k + 1, k + 1, k) for k in range(n - 1)]
        s.mesh(np.array(v), f if q > 0 else [x[::-1] for x in f], 'fx', orient=False)
        s.mesh(np.array([v[i] for i in range(n)] + inn), [x[::-1] for x in (f[:n - 1] if q > 0 else [y[::-1] for y in f[:n - 1]])], 'fx', orient=False)
        for k in range(1, n - 1):
            p = np.array(inn[k]); d = vec(math.sin(A[k]), 0, math.cos(A[k])); t = vec(d[2], 0, -d[0]) * .055
            s.mesh(np.array([p - t + d * .05, p + t + d * .05, p - d * .03, p + [0, .24, 0] - d * .07]), [(0, 1, 3), (1, 2, 3), (2, 0, 3)], 'fx')
    s.box((0, .02, 0), (.16, .05, .62), 'fx')


# ------------------------------------------------------------------ gems and motes
@prop(X, 16, ground=None)
def Pip(s):
    """A cut stone with a waist: three-sided top, twisted against its bottom."""
    fx(s); T = lambda r, y, a0: [(r * math.sin(a0 + k * TAU / 4), y, r * math.cos(a0 + k * TAU / 4)) for k in range(4)]
    v = [(0, .5, 0)] + T(.5, .12, 0) + T(.34, -.08, .785) + [(0, -.5, 0)]
    s.mesh(np.array(v), [(0, 1 + (k + 1) % 4, 1 + k) for k in range(4)] + [(1 + k, 1 + (k + 1) % 4, 5 + k) for k in range(4)] + [(5 + k, 1 + (k + 1) % 4, 5 + (k + 1) % 4) for k in range(4)] + [(9, 5 + k, 5 + (k + 1) % 4) for k in range(4)], 'fx', crease=5)


@prop(X, 16, ground=None)
def Mote(s):
    """A four-pointed star, thin as a snowflake."""
    fx(s); P = star(4, .5, .13); v = [(x, y, 0) for x, y in P] + [(0, 0, .12), (0, 0, -.12)]
    s.mesh(np.array(v), [(k, (k + 1) % 8, 8) for k in range(8)] + [((k + 1) % 8, k, 9) for k in range(8)], 'fx', crease=5)


@prop(X, 16, ground=None)
def Shard(s):
    """A splinter of crystal, bevelled at both ends, not quite straight."""
    fx(s); s.rings([[(r * math.cos(a) + dx, y, r * math.sin(a)) for a in np.linspace(0, TAU, 6)[:-1]] for y, r, dx in ((-.5, .02, .06), (-.26, .36, 0), (.12, .46, 0), (.34, .26, .04), (.5, .02, .10))], 'fx', cap0=False, crease=8)


@prop(X, 16, ground=None)
def Orb(s):
    """A ball of power: a swirl of ridges wound round it like a shell, tufts of fire at its poles."""
    fx(s); n = 10
    s.rings([[(.5 * math.sin(p) * (1 + .16 * math.cos(3 * (k * TAU / n + p * 1.2))) * math.cos(k * TAU / n), .5 * math.cos(p), .5 * math.sin(p) * (1 + .16 * math.cos(3 * (k * TAU / n + p * 1.2))) * math.sin(k * TAU / n)) for k in range(n)] for p in (3.10, 2.55, 2.0, 1.45, .9, .4, .04)], 'fx', cap0=False, crease=30)


@prop(X, 16, ground=None)
def Burst(s):
    """A flash: a star of long and short spikes every way."""
    fx(s); r = np.random.default_rng(3); g = (1 + 5 ** .5) / 2; D = [np.array(d, float) / np.linalg.norm(d) for d in ((0, 1, g), (0, -1, g), (0, 1, -g), (0, -1, -g), (1, g, 0), (-1, g, 0), (1, -g, 0), (-1, -g, 0), (g, 0, 1), (g, 0, -1), (-g, 0, 1), (-g, 0, -1))]
    s.blob((0, 0, 0), .24, 'fx', n=7, k=4)
    for k, d in enumerate(D):
        s.spike(d * .16, d * (.5 if k % 2 else .36), .085, 'fx', n=4, steps=1)


@prop(X, 16, ground=None)
def Heart(s):
    """Health: a plump heart, a glint of a facet on it."""
    fx(s); P = [(0, .26), (.14, .42), (.32, .42), (.46, .26), (.44, .04), (.26, -.22), (0, -.48), (-.26, -.22), (-.44, .04), (-.46, .26), (-.32, .42), (-.14, .42)]
    n = len(P); v = [(x, y, 0) for x, y in P] + [(x * .62, y * .62 + .02, .17) for x, y in P] + [(x * .62, y * .62 + .02, -.17) for x, y in P] + [(0, .02, .22), (0, .02, -.22)]
    s.mesh(np.array(v), [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)] + [(n + k, 3 * n, n + (k + 1) % n) for k in range(n)] + [((k + 1) % n, 2 * n + (k + 1) % n, 2 * n + k, k) for k in range(n)] + [(2 * n + (k + 1) % n, 3 * n + 1, 2 * n + k) for k in range(n)], 'fx', crease=30)


@prop(X, 16, ground=None)
def Drop(s):
    """Mana: a great drop with a crescent moon held in its curl."""
    fx(s); s.rings([s.ring((dx, y, 0), r, r, 8) for y, r, dx in ((-.46, .02, 0), (-.40, .20, 0), (-.20, .33, 0), (.02, .28, 0), (.22, .14, .02), (.40, .05, .09), (.50, .01, .18))], 'fx', cap0=False, crease=50)
    P = [(.44 * math.cos(a), .44 * math.sin(a) - .06) for a in np.linspace(-2.6, .5, 7)] + [(.35 * math.cos(a) + .03, .35 * math.sin(a) - .03) for a in np.linspace(.3, -2.4, 6)]
    s.slab(P, .10, 'fx')


@prop(X, 16, ground=None)
def Cage(s):
    """Two crossed hoops with bosses, for a floating thing to turn in: a metre across."""
    fx(s); s.ringtube((0, 0, 0), .47, .03, 'fx', n=12, k=4, rot=(68, 0, 12)); s.ringtube((0, 0, 0), .47, .03, 'fx', n=12, k=4, rot=(-68, 0, 12))


# ------------------------------------------------------------------ the schools' own shapes: 0 fire, 1 ice, 2 storm, 3 life, 4 death, 5 myth, 6 balance
def emblem(s, i):
    """A school's sign as a solid thing about a metre tall, facing +-Z."""
    if i == 0:              # a flame with two licks
        for x, h, w, c in ((0, .5, .30, .10), (.20, .16, .16, .16), (-.22, .06, .15, -.12)):
            s.rings([s.ring((x + dx * c * 4, y, 0), r * w / .3, r * .55 * w / .3, 7) for y, r, dx in ((-.5, .05, 0), (-.36, .24, 0), (-.12, .28, .05), (lerp(-.12, h, .5), .17, .02), (lerp(-.12, h, .8), .08, .16), (h, .008, .32))], 'fx', cap0=False, crease=40)
    elif i == 1:            # a snowflake
        for k in range(6):
            with s.at((0, 0, 0), (0, 0, 60 * k)):
                s.rings([[(w, y, 0), (0, y, d), (-w, y, 0), (0, y, -d)] for y, w, d in ((.0, .07, .06), (.34, .045, .04), (.5, .004, .004))], 'fx', cap0=False, crease=10)
                for q in (-1, 1):
                    s.mesh(np.array([(0, .22, .02), (0, .22, -.02), (q * .16, .38, 0), (0, .30, .015), (0, .30, -.015)]), [(0, 2, 3), (1, 4, 2), (0, 1, 2), (3, 2, 4)], 'fx', orient=False)
    elif i == 2:            # a thunderbolt
        P = [(.10, .5), (-.30, -.04), (-.03, .0), (-.20, -.5), (.32, .12), (.04, .10), (.30, .5)]; s.slab(P, .16, 'fx')
    elif i == 3:            # a leaf with a curl to it
        s.sheet(lambda u, v: vec((v - .5) * .72 * math.sin(math.pi * min(1, u * .92 + .06)) ** .8, lerp(-.36, .5, u), .16 * math.sin(u * 3) - .22 * abs(v - .5)), 6, 2, .05, 'fx'); s.tube([(0, -.5, .02), (0, -.36, .0), (0, .1, .16), (0, .46, .05)], [.035, .03, .025, .004], 'fx', n=4)
    elif i == 4:            # a scythe's crescent round a skull's empty eye
        P = [(.48 * math.cos(a), .48 * math.sin(a)) for a in np.linspace(-1.9, 1.7, 9)] + [(.40 * math.cos(a) - .16, .36 * math.sin(a)) for a in np.linspace(1.5, -1.7, 8)]; s.slab(P, .14, 'fx'); s.blob((-.10, .02, 0), (.15, .17, .13), 'fx', n=7, k=4); s.box((-.10, -.16, 0), (.16, .12, .13), 'fx', taper=(1.1, 1))
    elif i == 5:            # a horned star
        s.slab(star(5, .40, .17), .16, 'fx', c=(0, -.08, 0))
        for q in (-1, 1):
            s.tube([(q * .10, .14, 0), (q * .34, .22, 0), (q * .42, .42, 0), (q * .28, .52, 0)], [.07, .06, .04, .004], 'fx', n=5)
    else:                   # scales: a bar, two pans, a sun over them
        s.tube([(0, -.5, 0), (0, .20, 0)], [.06, .035], 'fx', n=5); s.tube([(-.40, .14, 0), (0, .22, 0), (.40, .14, 0)], .035, 'fx', n=4); s.slab([(.20 * math.sin(a), .20 * math.cos(a)) for a in np.linspace(0, TAU, 9)[:-1]], .10, 'fx', c=(0, .36, 0)); s.box((0, -.47, 0), (.36, .06, .20), 'fx')
        for q in (-1, 1):
            s.lathe([(0, -.24), (.13, -.18), (.16, -.10)], 'fx', n=7) if False else s.rings([s.ring((q * .40, y, 0), r, r, 7) for y, r in ((-.22, .02), (-.17, .12), (-.10, .16))], 'fx', cap0=False)
            s.tube([(q * .40, .13, 0), (q * .40, -.10, 0)], .012, 'fx', n=3)


@prop(X, 16, n=7, ground=None)
def Rune(s, i):
    fx(s); emblem(s, i)


@prop(X, 16, n=7, ground=None)
def Bolt(s, i):
    """What each school throws, flying along +Z, 1.2 m long."""
    fx(s)
    if i == 0:              # a comet of fire
        s.blob((0, 0, .30), (.28, .28, .30), 'fx', n=8, k=5)
        for k in range(6):
            a = k * TAU / 6; d = vec(math.cos(a), math.sin(a), 0); s.spike(d * .16 + [0, 0, .22], d * (.20 + .10 * (k % 2)) + [0, 0, -.60 + .25 * (k % 2)], .13, 'fx', n=4, steps=2, curl=tuple(vec(-d[1], d[0], 0) * .08))
    elif i == 1:            # a lance of ice with a collar of shards
        s.rings([[(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, TAU, 7)[:-1]] for z, r in ((-.6, .03), (-.2, .13), (.1, .16), (.7, .005))], 'fx', cap0=False, crease=8)
        for k in range(5):
            a = k * TAU / 5; d = vec(math.cos(a), math.sin(a), 0); s.spike(d * .08 + [0, 0, .0], d * .34 + [0, 0, -.30], .06, 'fx', n=4, steps=1)
    elif i == 2:            # a jag of lightning, forked
        for P, w in (([(0, 0, .65), (.12, .08, .30), (-.10, -.05, .12), (.10, .06, -.18), (-.05, 0, -.60)], .085), ([(-.10, -.05, .12), (-.30, -.14, -.05), (-.22, -.10, -.32)], .05), ([(.10, .06, -.18), (.30, .16, -.30), (.26, .2, -.52)], .045)):
            s.tube(P, [w * .15] + [w] * (len(P) - 2) + [w * .1], 'fx', n=4, crease=10)
    elif i == 3:            # a dart of three leaves round a thorn
        s.spike((0, 0, -.2), (0, 0, .65), .10, 'fx', n=5, steps=2)
        for k in range(3):
            with s.at((0, 0, 0), (0, 0, 120 * k)):
                s.sheet(lambda u, v: vec((v - .5) * .34 * math.sin(math.pi * min(1, u * .9 + .08)), .06 + .32 * math.sin(u * 2.2), .25 - .85 * u), 4, 2, .03, 'fx')
    elif i == 4:            # a screaming skull with a tail
        s.blob((0, .04, .30), (.24, .25, .26), 'fx', n=8, k=5); s.box((0, -.20, .36), (.24, .14, .22), 'fx', rot=(24, 0, 0), taper=(1, .8))
        for q in (-1, 1):
            s.blob((q * .10, .05, .52), (.06, .07, .04), 'fx', n=5, k=3)
        for k in range(3):
            a = k * 2.1 + .5; s.spike((.10 * math.cos(a), .10 * math.sin(a), .12), (.16 * math.cos(a), .16 * math.sin(a), -.60 + .1 * k), .11, 'fx', n=5, steps=2, curl=(.06, .08, 0))
    elif i == 5:            # a charging horned star
        with s.at((0, 0, .15)):
            s.slab(star(5, .36, .15), .16, 'fx')
        for q in (-1, 1):
            s.tube([(q * .12, .12, .20), (q * .34, .20, .34), (q * .30, .16, .64)], [.07, .06, .005], 'fx', n=5)
        s.spike((0, 0, .1), (0, 0, -.6), .12, 'fx', n=5, steps=2)
    else:                   # a spinning sun-disc, sand streaming off it
        s.rings([[(.30 * q * math.cos(a), .30 * q * math.sin(a), z) for a in np.linspace(0, TAU, 11)[:-1]] for z, q in ((.10, .2), (.16, .8), (.22, 1), (.28, .8), (.34, .2))], 'fx', crease=30); s.ringtube((0, 0, .22), .42, .03, 'fx', n=12, k=3)
        for k in range(5):
            a = k * TAU / 5; s.spike((.28 * math.cos(a), .28 * math.sin(a), .2), (.38 * math.cos(a + .6), .38 * math.sin(a + .6), -.55 + .12 * (k % 3)), .07, 'fx', n=4, steps=2, curl=(0, .04, 0))


# ------------------------------------------------------------------ on the ground, and columns (feet at y 0)
@prop(X, 16, ground=None)
def Sigil(s):
    """A summoning circle: a broken rim, a seven-pointed star, ticks between. Radius 1, flat, seen from above."""
    fx(s); n = 28
    for k in range(4):
        a = [k * TAU / 4 + .10 + j * (TAU / 4 - .20) / 6 for j in range(7)]; s.mesh(np.array([(r * math.sin(t), 0, r * math.cos(t)) for r in (1.0, .90) for t in a]), [(j, j + 1, 8 + j, 7 + j) for j in range(6)], 'fx', orient=False)
    P = [(.80 * math.sin(k * 3 * TAU / 7), .80 * math.cos(k * 3 * TAU / 7)) for k in range(8)]
    for (x0, z0), (x1, z1) in zip(P[:-1], P[1:]):
        d = np.array([x1 - x0, z1 - z0]); d /= np.linalg.norm(d); q = np.array([-d[1], d[0]]) * .035; s.mesh(np.array([(x0 + q[0], .002, z0 + q[1]), (x0 - q[0], .002, z0 - q[1]), (x1 - q[0], .002, z1 - q[1]), (x1 + q[0], .002, z1 + q[1])]), [(0, 1, 2, 3)], 'fx', orient=False)
    for k in range(7):
        a = (k + .5) * TAU / 7; c = np.array([math.sin(a), math.cos(a)]); t = np.array([c[1], -c[0]]); flat(s, [tuple(c * .86), tuple(c * .76 + t * .05), tuple(c * .66), tuple(c * .76 - t * .05)], .004)


@prop(X, 16, ground=None)
def SigilStar(s):
    """The bright middle of a circle: an eight-pointed star with a hole, radius 1."""
    fx(s); flat(s, star(8, 1, .58), 0, [(x * .45, z * .45) for x, z in star(8, .9, .9)]); flat(s, star(4, .34, .12), .002)


@prop(X, 16, ground=None)
def Shock(s):
    """A ring racing outwards: a low wave, its crest torn to points. Radius 1, a fifth of a metre high."""
    fx(s); n = 24; A = [k * TAU / n for k in range(n)]; R = lambda r, y, j=0: [(r * math.sin(a + j), y, r * math.cos(a + j)) for a in A]
    crest = [((1.0 if k % 2 else .90) * math.sin(a), .20 if k % 2 else .08, (1.0 if k % 2 else .90) * math.cos(a)) for k, a in enumerate(A)]
    s.rings([R(.66, 0), R(.80, .03), crest, R(.99, 0)], 'fx', cap0=False, cap1=False, crease=30)


@prop(X, 16, ground=None)
def Beam(s):
    """A column of light, fluted and flaring to a torn top: radius .5, 1 m tall."""
    fx(s); n = 14; s.rings([[(r * (1 + .10 * (-1) ** k) * math.cos(k * TAU / n + y * .5), y + (.10 * (k % 2) if y > .9 else 0) - (.10 if y > .9 else 0), r * (1 + .10 * (-1) ** k) * math.sin(k * TAU / n + y * .5)) for k in range(n)] for y, r in ((0, .50), (.10, .40), (.6, .36), (1.0, .46))], 'fx', cap0=False, cap1=False, crease=30)


@prop(X, 16, ground=None)
def Curtain(s):
    """The light that rises round a duel ring: a ring of blades of light, open above. Radius .5, 1 m tall."""
    fx(s); n = 26
    for k in range(n):
        a, b = k * TAU / n, (k + .72) * TAU / n; m = (a + b) / 2; h = (1.0, .62, .84, .5)[k % 4]
        v = np.array([(.5 * math.sin(a), 0, .5 * math.cos(a)), (.5 * math.sin(b), 0, .5 * math.cos(b)), (.505 * math.sin(m + .02), h, .505 * math.cos(m + .02))]); s.mesh(v, [(0, 1, 2)], 'fx', orient=False); s.mesh(v, [(2, 1, 0)], 'fx', orient=False)


@prop(X, 16, ground=None)
def Petal(s):
    """One petal lying out along +Z from the origin, 1.1 m, cupped."""
    fx(s); s.sheet(lambda u, v: vec((v - .5) * .66 * math.sin(math.pi * min(1, u * .82 + .14)), .04 + .26 * u * u + .30 * abs(v - .5) ** 1.5, .12 + 1.05 * u), 4, 3, .03, 'fx')


@prop(X, 16, ground=None)
def Swirl(s):
    """A whirlpool standing up, facing +-Z: five arms wound into its eye. A metre across."""
    fx(s)
    for k in range(5):
        P = [(lerp(.06, .5, u) * math.cos(k * TAU / 5 + u * 2.6), lerp(.06, .5, u) * math.sin(k * TAU / 5 + u * 2.6), .10 * (1 - u)) for u in np.linspace(0, 1, 7)]
        s.tube(P, [.03, .07, .085, .08, .065, .04, .004], 'fx', n=4, flat=(1, .45), up=(0, 0, 1))
    s.blob((0, 0, .02), (.13, .13, .10), 'fx', n=7, k=4)


@prop(X, 16, n=3, ground=None)
def Flame(s, i):
    """A tongue of flame from its foot at y 0, 1 m tall and about .6 across (outer, middle and core wear three colours)."""
    fx(s); tw = (.5, -.6, .35)[i]
    s.rings([[((r * (1 + .18 * math.cos(3 * a + y * 4))) * math.cos(a + tw * y * 2) + dx, y, r * (1 + .18 * math.cos(3 * a + y * 4)) * math.sin(a + tw * y * 2)) for a in np.linspace(0, TAU, 8)[:-1]] for y, r, dx in ((0, .16, 0), (.12, .27, 0), (.30, .29, .02 * tw), (.52, .20, .10 * tw), (.74, .10, .04 * tw), (.90, .045, -.10 * tw), (1.0, .004, -.02 * tw))], 'fx', cap0=False, crease=40)
    if i != 2:
        s.spike((.18 * (-1) ** i, .16, .05), (.36 * (-1) ** i, .60, .08), .10, 'fx', n=4, steps=2, curl=(.06, .02, 0))


@prop(X, 16, ground=None)
def FoldBody(s):
    """A conjured helper's body: a stout little spirit with paws and a tail, its feet at y 0, 1.5 m to the neck. Faces +Z."""
    fx(s); s.rings([s.ring((0, y, z), rx, rz, 9) for y, rx, rz, z in ((.02, .20, .18, 0), (.16, .34, .30, 0), (.55, .40, .36, .02), (.95, .33, .29, .02), (1.25, .24, .20, .0), (1.42, .15, .14, .02))], 'fx', crease=50)
    for q in (-1, 1):
        s.tube([(q * .24, 1.16, .02), (q * .46, .88, .10), (q * .42, .62, .28)], [.11, .10, .08], 'fx', n=6); s.blob((q * .42, .56, .33), (.12, .11, .13), 'fx', n=6, k=4); s.blob((q * .20, .07, .14), (.17, .09, .24), 'fx', n=7, k=4)
    s.tube([(0, .35, -.28), (0, .42, -.58), (.05, .72, -.78), (.02, 1.02, -.70)], [.10, .15, .16, .01], 'fx', n=6)


@prop(X, 16, ground=None)
def FoldHead(s):
    """The helper's head: long ears, a muzzle, two sockets; its chin at y 1.42 as it sits on the body."""
    fx(s)
    with s.at((0, 1.72, .05)):
        s.blob((0, 0, 0), (.30, .28, .28), 'fx', n=9, k=6, crease=50); s.blob((0, -.10, .25), (.15, .11, .16), 'fx', n=7, k=4)
        for q in (-1, 1):
            s.tube([(q * .14, .20, -.02), (q * .26, .48, -.06), (q * .30, .74, -.02), (q * .22, .92, .06)], [.07, .11, .09, .005], 'fx', n=5, flat=(1, .5)); s.blob((q * .115, .05, .23), (.06, .075, .05), 'fx', n=6, k=3)


@prop(X, 16, ground=None)
def GripBar(s):
    """The bar under a hand of cards: a carved baton along x, 1 m long, thick in the middle."""
    fx(s); s.tube([(x, 0, 0) for x in (-.5, -.42, -.36, -.30, -.12, 0, .12, .30, .36, .42, .5)], [.06, .10, .10, .055, .075, .09, .075, .055, .10, .10, .06], 'fx', n=8)


# ------------------------------------------------------------------ what a wizard casts with
def tool(s):
    s.paint('wood', 'wood', C(.42, .27, .17), grain='t'); s.paint('dark', 'wood', C(.22, .15, .13), grain='t'); s.paint('wrap', 'cloth', C(.36, .16, .18), folds=7, along='t'); s.paint('gold', 'metal', C(.98, .77, .30)); s.paint('steel', 'metal', C(.82, .86, .92)); s.paint('silver', 'metal', C(.88, .90, .95)); s.paint('cork', 'plain', C(.76, .58, .38), brush=.8); s.paint('ebony', 'wood', C(.15, .12, .14), grain='t'); s.paint('gun', 'metal', C(.36, .39, .47)); s.paint('glassy', 'glow', C(.80, .95, .90), hot=C(1, 1, .95)); s.paint('leather', 'leather', C(.36, .22, .15)); s.paint('fx', 'tile', C(1, 1, 1), slot='@Core'); s.step = 99; s.fine = .3      # (small enough that the finest strokes are a millimetre thick)


@prop(W, 64, ground=None)
def Wand(s):
    """A crooked hazel wand: a knot for a pommel, a vine of gold up it, a claw at the end for the gem."""
    tool(s); P = bend([(0, 0, -.10), (.004, .003, -.02), (-.004, -.002, .08), (.004, .003, .17), (0, 0, .232)], 9); s.tube(P, [.011, .013, .014, .0125, .0105, .009, .0082, .0075, .007, .008], 'wood', n=7); s.blob((0, 0, -.104), (.015, .015, .013), 'dark', n=7, k=4)
    s.tube([(.0125 * math.cos(a) * lerp(1.1, .75, k / 17), .0125 * math.sin(a) * lerp(1.1, .75, k / 17), .02 + .20 * k / 17) for k, a in enumerate(np.linspace(0, 12, 18))], .0022, 'gold', n=3)
    for z in (.004, .016):
        s.tube([(0, 0, z - .003), (0, 0, z + .003)], .016, 'gold', n=9)
    for k in range(4):
        a = k * TAU / 4; d = vec(math.cos(a), math.sin(a), 0); s.tube([d * .006 + [0, 0, .228], d * .017 + [0, 0, .240], d * .015 + [0, 0, .262]], [.003, .0026, .0008], 'gold', n=4)


@prop(W, 16, ground=None)
def WandGem(s):
    """The wand's gem, at .255 out."""
    tool(s); s.rings([[(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, TAU, 7)[:-1]] for z, r in ((.232, .002), (.246, .012), (.258, .0135), (.284, .001))], 'fx', cap0=False, crease=8)


@prop(W, 64, ground=None)
def Sabre(s):
    """The Runecutter Saber: a curved blade with a clipped point, a shell guard and knuckle bow, a wrapped grip. The rune line is apart."""
    tool(s); Z = [.03, .15, .30, .45, .60, .74, .82, .87]; B = [0, .001, .004, .010, .020, .034, .044, .054]; H = [.017, .017, .0165, .016, .0165, .019, .014, .001]
    s.rings([[(0, b - h, z), (.0030, b - h * .1, z), (.0026, b + h * .8, z), (0, b + h, z), (-.0026, b + h * .8, z), (-.0030, b - h * .1, z)] for z, b, h in zip(Z, B, H)], 'steel', crease=8)
    s.tube([(0, 0, -.085), (0, -.002, -.04), (0, 0, .015)], [.0125, .0155, .0125], 'wrap', n=8); s.lathe([(0, 0)], 'gold') if False else s.tube([(0, 0, -.115), (0, 0, -.108), (0, 0, -.095), (0, 0, -.086)], [.006, .017, .016, .010], 'gold', n=8)
    s.rings([[(.052 * q * math.cos(a), .030 * q * math.sin(a) - .004, z + .012 * (1 - q)) for a in np.linspace(0, TAU, 11)[:-1]] for z, q in ((.014, .3), (.012, .9), (.018, 1.0), (.026, .8), (.030, .3))], 'gold', crease=30)
    s.tube(bend([(0, -.028, .018), (0, -.052, -.01), (0, -.050, -.06), (0, -.018, -.098)], 6), [.0055, .006, .0055, .005, .005, .0045, .004], 'gold', n=5); s.tube([(0, .024, .02), (0, .044, .028), (0, .052, .018)], [.005, .0045, .002], 'gold', n=5)


@prop(W, 16, ground=None)
def SabreRunes(s):
    """Seven little runes down both faces of the sabre."""
    tool(s); Z = [.03, .15, .30, .45, .60, .74]; B = [0, .001, .004, .010, .020, .034]
    for k in range(7):
        z = .10 + .088 * k; b = np.interp(z, Z, B)
        for q in (-1, 1):
            P = [[(-.006, -.014), (0, .012), (.006, -.014)], [(-.006, .010), (.006, 0), (-.006, -.010)], [(0, -.013), (0, .013)], [(-.006, .012), (.004, .012), (-.004, -.012), (.006, -.012)]][k % 4]
            s.tube([(q * .0036, b + x, z + y) for x, y in P], .0013, 'fx', n=3, up=(1, 0, .01))


@prop(W, 64, ground=None)
def Baton(s):
    """The Conductor's Baton: a turned cork bulb, a silver collar, a slim ebony stick ending in a silver treble curl."""
    tool(s); s.tube([(0, 0, z) for z in (-.085, -.078, -.055, -.025, .0, .015)], [.005, .012, .0165, .0125, .0095, .0085], 'cork', n=9); s.tube([(0, 0, .013), (0, 0, .020), (0, 0, .027), (0, 0, .033)], [.0095, .011, .0095, .006], 'silver', n=9); s.tube([(0, 0, .03), (.0012, 0, .19), (0, 0, .345)], [.0048, .0040, .0028], 'ebony', n=6)
    s.tube([(0, .010 * math.sin(a), .352 + .012 * (1 - math.cos(a)) * .8) for a in np.linspace(0, 5.2, 11)], [.0026] * 10 + [.0008], 'silver', n=4)


@prop(W, 16, ground=None)
def BatonSpark(s):
    tool(s)
    with s.at((0, 0, .388)):
        P = star(4, .013, .0045); v = [(x, y, 0) for x, y in P] + [(0, 0, .006), (0, 0, -.006)]; s.mesh(np.array(v), [(k, (k + 1) % 8, 8) for k in range(8)] + [((k + 1) % 8, k, 9) for k in range(8)], 'fx', crease=5)


@prop(W, 64, ground=None)
def Lantern(s):
    """The Wisp Lantern: a crook of brass on a leather grip, a little caged lamp held out at its end."""
    tool(s); s.tube([(0, 0, -.08), (0, 0, -.035), (0, 0, .015)], [.0115, .0145, .0115], 'leather', n=8); s.tube([(0, 0, -.095), (0, 0, -.086), (0, 0, -.078)], [.004, .013, .010], 'gold', n=8); s.tube(bend([(0, 0, .01), (0, .002, .14), (0, .012, .26), (0, .034, .31), (0, .040, .37), (0, .030, .40)], 9), [.0065, .006, .0058, .0055, .005, .005, .0048, .0045, .004, .003], 'gold', n=6)
    L = lambda y, r: s.ring((0, y, .37), r, r, 8)
    s.rings([L(-.042, .004), L(-.036, .024), L(-.030, .034), L(-.026, .034)], 'gold', cap1=True); s.rings([L(.024, .036), L(.030, .036), L(.040, .020), L(.046, .008), L(.052, .003)], 'gold')
    for k in range(6):
        a = k * TAU / 6; d = vec(math.cos(a), 0, math.sin(a)); s.tube([vec(0, -.028, .37) + d * .030, vec(0, 0, .37) + d * .036, vec(0, .026, .37) + d * .031], .0024, 'gold', n=4)


@prop(W, 16, ground=None)
def LanternWisp(s):
    """The lantern's flame: a wisp with a face's worth of points."""
    tool(s)
    with s.at((0, -.024, .37), scale=.048):
        s.rings([[((r * (1 + .18 * math.cos(3 * a + y * 4))) * math.cos(a + y) + .05 * math.sin(y * 5), y, r * (1 + .18 * math.cos(3 * a + y * 4)) * math.sin(a + y)) for a in np.linspace(0, TAU, 8)[:-1]] for y, r in ((0, .16), (.16, .34), (.40, .32), (.66, .16), (.86, .06), (1.0, .004))], 'fx', cap0=False, crease=40)


@prop(W, 64, ground=None)
def Sidearm(s):
    """The Dominion sidearm: a boar-snouted barrel with brass jowls, a plated frame, a raked grip bound in leather. Its cell is apart."""
    tool(s); s.box((0, .022, .015), (.036, .050, .150), 'gun', taper=(.8, .96), bevel=.004); s.box((0, .046, -.040), (.030, .020, .050), 'gun', rot=(-14, 0, 0), bevel=.003)
    s.tube([(0, .030, z) for z in (.07, .085, .17, .205, .215, .235)], [.0165, .013, .0118, .013, .0185, .0195], 'ebony', n=9, cap1='dark'); s.tube([(0, .030, .222), (0, .030, .2365)], .011, 'dark', n=8)
    for z in (.098, .186):
        s.tube([(0, .030, z - .006), (0, .030, z), (0, .030, z + .006)], [.0145, .0175, .0145], 'gold', n=9)
    s.tube([(0, .008, .075), (0, .010, .16)], .007, 'gun', n=6)
    for q in (-1, 1):
        s.tube([(q * .013, .020, .214), (q * .024, .026, .236), (q * .022, .044, .246)], [.0055, .005, .001], 'gold', n=5); s.slab([(-.03, -.012), (.03, -.012), (.02, .012), (-.02, .012)], .004, 'gold', c=(q * .0185, .022, .032), rot=(0, 90, 0))
    s.rings([[(q * w, y + .006 * abs(q) * 0, z + dz) for q, dz in ((-1, -.012), (-1, .014), (0, .021), (1, .014), (1, -.012), (0, -.021))] for y, z, w in ((.004, -.022, .0135), (-.030, -.030, .0145), (-.066, -.042, .0135), (-.094, -.052, .0165), (-.100, -.054, .013))], 'leather', crease=30)
    s.tube(bend([(0, -.002, .042), (0, -.026, .036), (0, -.030, .004), (0, -.014, -.014)], 5), .0032, 'gun', n=4); s.spike((0, .0, .012), (0, -.022, .006), .004, 'gold', n=4, curl=(0, 0, .004)); s.spike((0, .055, .078), (0, .067, .072), .004, 'gold', n=4)


@prop(W, 16, ground=None)
def SidearmCell(s):
    tool(s); s.tube([(-.0215, .024, -.022), (.0215, .024, -.022)], .0125, 'fx', n=8); s.tube([(-.0235, .024, -.022), (.0235, .024, -.022)], .006, 'fx', n=6)


@prop(X, 16, ground=None)
def Card(s):
    """A picture's card: 1 x 1 m, its face to -Z, the picture right way up as you look at it."""
    fx(s); s.mesh(np.array([(-.5, -.5, 0), (-.5, .5, 0), (.5, .5, 0), (.5, -.5, 0)]), [(0, 1, 2, 3)], 'fx', st=[[(0, 0), (0, 1), (1, 1), (1, 0)]], orient=False, crease=1)


@prop(X, 16, ground=None)
def Bubble(s):
    """A smooth ball a metre across, to look out of from inside."""
    fx(s); s.blob((0, 0, 0), .5, 'fx', n=14, k=9, crease=80)


@prop(X, 16, ground=None)
def Veil(s):
    """A curtain of light to step through, 1 x 1 m, centred, pleated and drawn to a point at the top corners; seen from both sides."""
    fx(s)
    for z, o in ((.02, 1), (-.02, -1)):
        V = [((u - .5) * (1 - .22 * max(0, v - .72) / .28), v - .5, z + .05 * math.sin(u * 25 + v * 3)) for v in (0, .35, .72, 1) for u in np.linspace(0, 1, 9)]; f = [(j * 9 + i, j * 9 + i + 1, j * 9 + i + 10, j * 9 + i + 9) for j in range(3) for i in range(8)]
        s.mesh(np.array(V), f if o > 0 else [q[::-1] for q in f], 'fx', orient=False, crease=10)


@prop(X, 16, ground=None)
def Scroll(s):
    """A sign's end: a curl of gold growing out along +X, .4 long and .5 tall."""
    fx(s); s.tube([(.02 + (.05 + .16 * u) + .10 * math.cos(3.6 * u * 2) * u, .22 * math.sin(3.6 * u * 1.9) * (1 - .35 * u), 0) for u in np.linspace(0, 1, 10)], [.055, .055, .05, .05, .045, .04, .035, .03, .025, .01], 'fx', n=5); s.tube([(0, -.22, 0), (.05, 0, 0), (0, .22, 0)], [.02, .05, .02], 'fx', n=5)


@prop(X, 16, ground=None)
def Crest(s):
    """A sign's crown: a star between two wings, .5 wide, its foot at y 0, facing +-Z."""
    fx(s); s.slab([((.15 if k % 2 == 0 else .065) * math.sin(k * math.pi / 5), .17 + (.15 if k % 2 == 0 else .065) * math.cos(k * math.pi / 5)) for k in range(10)], .06, 'fx')
    for q in (-1, 1):
        s.slab([(q * .05, .02), (q * .30, .05), (q * .36, .22), (q * .24, .13), (q * .21, .22), (q * .14, .10)], .045, 'fx')
