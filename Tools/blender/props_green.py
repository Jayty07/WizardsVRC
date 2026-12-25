"""Whatever grows (or lies about like it grew): the greenery and rocks of the streets. Fronts face +Z; wall pieces hang on z = 0.
Slots the streets colour: Leaf, Petal, Tuft, Rock, Cap (toadstools), Crystal, Pot."""
import math

import numpy as np

from people import dk, lt
from props import prop
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, hash_name, lerp, vec

G = 'Green'
W = C(.86, .86, .86)


def rnd(s, k=0):
    return np.random.default_rng(hash_name(s.name) % 99991 + k)


def greens(s):
    s.paint('leaf', 'foliage', C(.74, .78, .72), color2=C(1, 1, .84), slot='Leaf', freq=6.0); s.paint('blade', 'leaf', C(.66, .70, .62), color2=C(1, 1, .86), slot='Leaf', tip=.3); s.paint('tuft', 'leaf', C(.62, .66, .58), color2=C(1, 1, .84), slot='Tuft', veins=False, tip=.3)
    s.paint('petal', 'leaf', C(.84, .84, .88), color2=C(1, 1, 1), slot='Petal', veins=False); s.paint('heart', 'plain', C(.98, .80, .26)); s.paint('bark', 'wood', C(.46, .31, .19), grain='t'); s.paint('rock', 'stone', W, slot='Rock', crack=4.0); s.paint('moss', 'foliage', C(.34, .50, .20), color2=C(.52, .66, .28))
    s.paint('stalk', 'plain', C(.95, .90, .78)); s.paint('cap', 'mushroom', C(.96, .96, .96), slot='Cap'); s.paint('crystal', 'gem', C(.92, .95, 1), slot='Crystal', glow=.6)


def clump(s, c, r, mat='leaf', k=.16, n=8, b=5, squash=.8):
    """A knot of foliage: a lumpy ball whose leaves break its outline."""
    ph = s.rng.uniform(0, 6, 3)
    s.blob(c, (r, r * squash, r), mat, n=n, k=b, crease=35, shape=lambda p: p * (1 + k * math.sin(p[0] / r * 3.1 + ph[0]) * math.cos(p[2] / r * 3.3 + ph[1]) + k * .6 * math.sin(p[1] / r * 5 + ph[2])))
    for i in range(5 if r > .16 else 2):
        a = ph[0] + i * 1.257; e = .2 + .5 * (i % 3) / 2
        d = vec(math.cos(a) * math.cos(e), math.sin(e) * squash, math.sin(a) * math.cos(e))
        s.spike(np.array(c) + d * r * .8, np.array(c) + d * r * 1.28 + [0, r * .05, 0], r * .20, mat, n=4, steps=1, flat=(1, .5))


def card(s, pts, mat, at=None, rot=None, back=True, dome=0.0):
    """A petal or leaf cut from paper: the outline (x, y), its front to -Z, creased down the middle by dome. No edges, few triangles."""
    p = np.array([(x, y, 0.0) for x, y in pts]); n = len(p)
    lo, hi = p.min(0), p.max(0); st1 = [((x - lo[0]) / max(1e-6, hi[0] - lo[0]), (y - lo[1]) / max(1e-6, hi[1] - lo[1])) for x, y, _ in p]
    p[:, 2] += dome * np.abs(p[:, 0]) / max(1e-6, hi[0])
    f, st = [tuple(range(n))], [st1]
    v = p
    if back:
        v = np.concatenate([p, p + [0, 0, .004]]); f.append(tuple(range(2 * n - 1, n - 1, -1))); st.append(st1[::-1])
    a = np.cross(p[1] - p[0], p[2] - p[0])
    if a[2] > 0:                    # (the outline may be given either way round)
        f = [q[::-1] for q in f]; st = [q[::-1] for q in st]
    with s.at(at if at is not None else (0, 0, 0), rot if rot is not None else (0, 0, 0)):
        s.mesh(v, f, mat, st=st, orient=False)


def blade(s, foot, tip, w, mat='tuft', lean=0.0):
    foot, tip = np.array(foot, float), np.array(tip, float)
    mid = (foot + tip) / 2 + [0, np.linalg.norm(tip - foot) * .12, 0]
    s.tube([foot, mid, tip], [w, w * .8, .001], mat, n=3, flat=(1, .35), up=(tip - foot)[[2, 0, 1]])


def flower(s, p, h, r, k=0):
    """A bloom on a stem: 0 a cup, 1 a daisy, 2 a bell spire."""
    p = np.array(p, float); top = p + [s.rng.uniform(-.05, .05), h, s.rng.uniform(-.05, .05)]
    s.tube([p, (p + top) / 2 + [.015, 0, 0], top], [.014, .012, .010], 'tuft', n=3)
    blade(s, p + [0, h * .2, 0], p + [s.rng.uniform(-.14, .14), h * .55, s.rng.uniform(-.14, .14)], .035)
    if k == 1:
        for i in range(6):
            a = i * math.tau / 6
            with s.at(top, euler(62, i * 60, 0)):
                card(s, [(-.12 * r, 0), (.12 * r, 0), (.42 * r, .75 * r), (0, r), (-.42 * r, .75 * r)], 'petal')
        s.blob(top + [0, .01, 0], (.32 * r, .2 * r, .32 * r), 'heart', n=6, k=3)
    elif k == 0:
        for i in range(5):
            with s.at(top, euler(26, i * 72, 0)):
                card(s, [(-.2 * r, -.1 * r), (.2 * r, -.1 * r), (.5 * r, .6 * r), (0, 1.15 * r), (-.5 * r, .6 * r)], 'petal')
        s.blob(top + [0, .25 * r, 0], .22 * r, 'heart', n=5, k=3)
    else:
        for i in range(5):
            a = i * 2.4
            s.spike(top - [0, i * r * .55, 0], top - [0, i * r * .55 + r * .5, 0] + vec(math.sin(a), 0, math.cos(a)) * r * .55, r * .34, 'petal', n=5, steps=1)


# ------------------------------------------------------------------ grass and flowers
@prop(G, 32, n=3)
def Tuft(s, i):
    greens(s)
    n, lean, w = ((7, .22, .036), (9, .46, .048), (5, .10, .030))[i]
    r = rnd(s)
    for k in range(n):
        a = (k + r.uniform(0, .7)) / n * math.tau
        d = vec(math.cos(a), 0, math.sin(a)); f = d * r.uniform(.03, .13)
        blade(s, f, f + d * lean * r.uniform(.6, 1.5) + [0, r.uniform(.55, 1.0), 0], w * 1.35)


@prop(G, 48, n=3)
def Flowers(s, i):
    """A clump about 0.7 m across, 0.4 m tall."""
    greens(s)
    r = rnd(s)
    for k in range(8):
        a = r.uniform(0, 6.28); d = vec(math.cos(a), 0, math.sin(a)); f = d * r.uniform(.02, .2)
        blade(s, f, f + d * .16 + [0, r.uniform(.2, .34), 0], .045)
    for k in range((5, 6, 4)[i]):
        a = k * 2.4 + i; q = .10 + .22 * math.sqrt(k / 5)
        flower(s, (math.cos(a) * q, 0, math.sin(a) * q), r.uniform(.26, .46), (.10, .11, .11)[i], i)


@prop(G, 64, n=3)
def Bush(s, i):
    """About 1.1 m across, 0.85 tall."""
    greens(s)
    for c, r in (((0, .40, 0), .44), ((.36, .27, .16), .29), ((-.30, .30, -.22), .31), ((-.24, .22, .32), .24), ((.10, .62, -.10), .27))[: (5, 4, 3)[i]]:
        clump(s, np.array(c) * [1 if i != 1 else -1, 1 if i != 2 else .85, 1], r)
    s.tube([(0, 0, 0), (.02, .3, 0)], [.06, .04], 'bark', n=5)


@prop(G, 64, n=2)
def BushBloom(s, i):
    Bush(s, i)
    for k in range(9):
        a = k * 2.4; e = .25 + .13 * k
        d = vec(math.cos(a) * math.cos(e), math.sin(e) * .8, math.sin(a) * math.cos(e))
        p = vec(0, .36, 0) + d * .50
        for q in range(4):
            with s.at(p, euler(0, math.degrees(math.pi / 2 - a), 0) @ euler(90 - math.degrees(e), 0, 0) @ euler(0, q * 90, 0) @ euler(40, 0, 0)):
                card(s, [(-.02, 0), (.05, .06), (0, .10), (-.05, .06)], 'petal')


@prop(G, 96, n=2)
def HedgeMound(s, i):
    """A hedge top clipped by hand: 2.7 m across, 1.1 tall (0: a cushion with a topknot, 1: a snail's curl)."""
    greens(s)
    lump = lambda k: (lambda p: p * (1 + .05 * math.sin(p[0] * 9 + k) * math.cos(p[2] * 8)))
    if i == 0:
        s.blob((0, .12, 0), (1.34, .78, 1.16), 'leaf', n=12, k=6, shape=lump(0)); s.blob((.05, .86, 0), (.52, .36, .50), 'leaf', n=9, k=5, shape=lump(1)); s.spike((.05, 1.12, 0), (.16, 1.44, .02), .15, 'leaf', n=5)
    else:
        P = bend([(-1.25, .10, 0), (-.5, .55, 0), (.45, .75, 0), (.95, .45, 0), (.55, .22, 0)], 9)
        s.tube(P, [.25, .46, .58, .62, .60, .54, .46, .36, .26, .10], 'leaf', n=9)
    for k in range(7):
        a = k * 2.4; p = vec(math.cos(a) * .85, .62 - .03 * k, math.sin(a) * .72)
        s.blob(p, (.10, .07, .10), 'petal', n=5, k=3)


@prop(G, 64, n=2)
def Sunflowers(s, i):
    greens(s)
    s.paint('sun', 'leaf', C(.96, .66, .12), color2=C(1, .90, .34), veins=False); s.paint('seed', 'plain', C(.34, .20, .11), brush=.5)
    r = rnd(s)
    for k in range(3 + i):
        a = k * 2.2; b = vec(math.cos(a) * .32, 0, math.sin(a) * .30); h = (2.1, 1.6, 1.35, 1.8)[k]
        t = b + [.10 * math.cos(a), h, .12]
        s.tube(bend([b, b + [0, h * .5, -.05], t], 4), [.045, .040, .036, .032, .034], 'tuft', n=5)
        for y, q in ((.35, 1), (.6, -1)):
            with s.at(lerp(b, t, y), euler(0, 90 * q + 40 * k, 0) @ euler(58, 0, 0)):
                card(s, [(-.03, 0), (.03, 0), (.13, .16), (0, .38), (-.13, .16)], 'blade')
        with s.at(t, euler(62, 20 * (k - 1), 0)):
            for j in range(11):
                with s.at((0, 0, 0), euler(0, j * 360 / 11, 0) @ euler(84, 0, 0)):
                    card(s, [(-.05, .10), (.05, .10), (.075, .22), (0, .36), (-.075, .22)], 'sun')
            s.blob((0, .02, 0), (.17, .055, .17), 'seed', n=9, k=3)


# ------------------------------------------------------------------ rocks
@prop(G, 64, n=3)
def Boulder(s, i):
    """About a metre across: 0 a leaning tooth, 1 a cracked slab with a chip beside it, 2 a stack."""
    greens(s)
    def rock(c, r, seed, rot=(0, 0, 0)):
        ph = np.random.default_rng(seed).uniform(0, 6, 3)
        s.blob(c, r, 'rock', n=7, k=4, power=2.8, rot=rot, crease=24, shape=lambda p: np.array([p[0] * (1 + .16 * math.sin(p[1] / r[1] * 2 + ph[0])), max(p[1], -r[1] * .7), p[2] * (1 + .16 * math.cos(p[0] / r[0] * 2.4 + ph[1]))]))
    if i == 0:
        rock((0, .30, 0), (.48, .52, .42), 1, (8, 20, -16)); rock((.46, .12, .22), (.24, .17, .20), 2, (0, 50, 6))
    elif i == 1:
        rock((-.12, .20, 0), (.58, .30, .46), 3, (0, 0, 7)); rock((.42, .20, -.10), (.26, .32, .30), 4, (0, 30, -12)); rock((.10, .08, .46), (.16, .11, .14), 5)
    else:
        rock((0, .20, 0), (.54, .28, .48), 6); rock((.06, .52, -.02), (.38, .20, .34), 7, (4, 40, 8)); rock((-.42, .10, .32), (.20, .14, .18), 8)


@prop(G, 64, n=2)
def BoulderMossy(s, i):
    Boulder(s, i * 2)
    for c, r in (((-.05, .66 if i == 0 else .68, 0), (.30, .09, .26)), ((.22, .40, .20), (.18, .06, .15))):
        s.blob(c, r, 'moss', n=7, k=3, rot=(8, 0, -14 if i == 0 else 6))
    for k in range(4):
        blade(s, (-.4 + .2 * k, .0, .44), (-.45 + .22 * k, .24, .52), .04)


@prop(G, 48, n=2)
def Stalagmites(s, i):
    """Three teeth of dripped stone, the tallest 1.3 m."""
    greens(s)
    for (x, z, h, r) in (((0, 0, 1.30, .26), (.36, .16, .78, .19), (-.30, .22, .55, .16)), ((0, 0, 1.05, .30), (-.34, -.16, .92, .18), (.30, .26, .42, .15), (.14, -.34, .62, .14)))[i]:
        n = 6
        s.tube([(x + .03 * math.sin(k * 1.9), h * k / n, z + .03 * math.cos(k * 2.3)) for k in range(n + 1)], [r * (1.25 if k == 0 else (1 - k / n) ** .8 * (1.0 if k % 2 else .84)) + .004 for k in range(n + 1)], 'rock', n=7, crease=30)


@prop(G, 48, n=2)
def Crystals(s, i):
    """A cluster leaning out of a bed of rock, about 1 m tall."""
    greens(s)
    s.blob((0, .02, 0), (.44, .16, .40), 'rock', n=8, k=3, power=2.6, crease=24, shape=lambda p: p * (1 + .15 * math.sin(p[0] * 11)))
    for k in range(6 + i):
        a = k * 2.4 + i; t = 0 if k == 0 else 16 + 7 * k
        d = euler(0, math.degrees(a), 0) @ euler(t, 0, 0)
        h = (1.0, .74, .66, .52, .46, .36, .5)[k]
        s.gem(d @ vec(0, h * .42, 0) + vec(math.sin(a), 0, math.cos(a)) * .10 * (k > 0), .115 * (1.15 if k == 0 else .85), h, 'crystal', n=6, rot=d)


@prop(G, 64)
def OrePile(s):
    greens(s)
    r = rnd(s)
    s.blob((0, .0, 0), (.70, .48, .60), 'rock', n=9, k=4, power=2.4, crease=22, shape=lambda p: np.array([p[0], max(p[1], 0) * (1 + .22 * math.sin(p[0] * 9) * math.cos(p[2] * 8)), p[2]]))
    for k in range(7):
        a = k * 2.4; q = .30 + .05 * k
        s.blob((math.cos(a) * q, .36 - .035 * k, math.sin(a) * q * .85), (.15, .12, .13), 'rock', n=6, k=3, power=2.8, crease=20, rot=(20 * k, 40 * k, 0))
    for k in range(6):
        a = k * 2.4 + 1; q = .18 + .08 * k
        s.gem((math.cos(a) * q, .46 - .055 * k, math.sin(a) * q * .85), .075, .24, 'crystal', n=5, rot=(28 * math.sin(a), 0, -34 * math.cos(a)))


@prop(G, 48)
def WallCrystals(s):
    """Crystals out of a wall's face, about 1 m across, growing towards +Z."""
    greens(s)
    s.blob((0, 0, -.02), (.42, .36, .12), 'rock', n=8, k=4, power=2.6, crease=24, shape=lambda p: p * (1 + .18 * math.sin(p[0] * 9 + p[1] * 7)))
    for k in range(7):
        a = k * 2.4; q = .07 * k ** .7
        d = euler(90 - 9 * k * math.sin(a), 9 * k * math.cos(a), 0)
        h = .72 - .07 * k
        s.gem(vec(math.cos(a) * q, math.sin(a) * q, 0) + d @ vec(0, h * .4, 0), .10, h, 'crystal', n=6, rot=d)


# ------------------------------------------------------------------ toadstools and fungus
def shroom(s, p, h, r, lean=0.0, spots=True):
    p = np.array(p, float); t = p + [lean * h, h, 0]
    s.tube([p, (p + t) / 2 + [-lean * h * .3, 0, 0], t], [h * .17, h * .105, h * .12], 'stalk', n=5)
    with s.at(t, (0, 0, -math.degrees(lean) * .8)):
        s.lathe([(h * .10, .0), (r * .92, -.10 * r), (r, .02 * r), (r * .74, .52 * r), (0, .84 * r)], ['stalk', 'cap', 'cap', 'cap'], n=8, cap0=False)


@prop(G, 48, n=3)
def Shrooms(s, i):
    """A family of toadstools about 0.6 m across: a tall one, a fat one, their children (scale 1 = 0.42 m tall)."""
    greens(s)
    for x, z, h, r, l in (((0, 0, .36, .20, .12), (.22, .12, .22, .13, .25), (-.18, .14, .16, .10, -.2), (.06, .26, .11, .07, 0)), ((0, 0, .24, .26, 0), (.26, -.06, .30, .12, .3), (-.24, .10, .20, .11, -.3)),
                          ((0, 0, .42, .15, -.1), (.13, .10, .34, .12, .22), (-.14, .06, .27, .11, -.28), (.02, .20, .18, .09, .1), (.24, .16, .13, .07, .2)))[i]:
        shroom(s, (x, 0, z), h, r, l)


@prop(G, 64)
def FairyRing(s):
    greens(s)
    for k in range(9):
        a = (k + .2 * math.sin(k * 5)) / 9 * math.tau
        shroom(s, (math.cos(a) * .92, 0, math.sin(a) * .92), .16 + .07 * (k % 3), .10 + .03 * ((k * 2) % 3), .15 * math.sin(k * 3))
    for k in range(9):
        a = k * 2.4; d = vec(math.cos(a), 0, math.sin(a)); f = d * .05 * k ** .8
        blade(s, f, f + d * .12 + [0, .34 + .05 * (k % 3), 0], .05)


@prop(G, 48)
def Brackets(s):
    """Half-round shelves of fungus up a wall, 1.9 m of them."""
    greens(s)
    for x, y, r in ((0, .1, .26), (.22, .42, .20), (-.16, .70, .30), (.10, 1.10, .22), (-.24, 1.38, .16), (.06, 1.70, .19)):
        s.loft([((x, y - r * .30, 0), r * .30, r * .30), ((x, y - r * .05, 0), r * .98, r * .95), ((x, y + r * .06, 0), r, r), ((x, y + r * .26, 0), r * .72, r * .7), ((x, y + r * .34, 0), 0, 0)], ['stalk', 'cap', 'cap', 'cap'], n=10)


# ------------------------------------------------------------------ dry country
@prop(G, 48)
def BarrelCactus(s):
    """A ribbed barrel a metre tall with a crown of flowers and a pup at its foot."""
    greens(s)
    s.paint('cactus', 'cloth', C(.34, .56, .30), stripes=C(.52, .72, .38), stripe_n=11, brush=.2); s.paint('spine', 'plain', C(.96, .90, .70)); s.paint('bloom', 'leaf', C(.96, .30, .46), color2=C(1, .80, .40), veins=False)
    for c, k in (((0, 0, 0), 1.0), ((.44, 0, .22), .42)):
        with s.at(c, scale=k):
            rib = dict(shape=lambda a, p: p * (1 + .09 * math.cos(a * 11)))
            s.loft([((0, 0, 0), .30, .30, rib), ((0, .22, 0), .46, .46, rib), ((0, .52, 0), .50, .50, rib), ((0, .80, 0), .36, .36, rib), ((0, .90, 0), .12, .12), ((0, .86, 0), 0, 0)], 'cactus', n=22)
            for q in range(16):
                a = q * 2.4; y = .14 + .042 * q; rr = curve([(0, .34), (.45, .52), (.8, .40)], y)
                d = vec(math.sin(a), .3, math.cos(a))
                s.spike(vec(d[0] * rr, y, d[2] * rr), vec(d[0] * rr, y, d[2] * rr) + d * .11, .012, 'spine', n=3, steps=1)
            for q in range(4):
                with s.at((.10 * math.sin(q * 1.6), .88, .10 * math.cos(q * 1.6)), euler(0, q * 90, 0) @ euler(30, 0, 0)):
                    s.slab([(-.03, 0), (.03, 0), (.055, .09), (0, .16), (-.055, .09)], .02, 'bloom')


@prop(G, 48, n=2)
def PricklyPear(s, i):
    greens(s)
    s.paint('pad', 'skin', C(.36, .58, .34), belly=C(.50, .70, .40), spots=C(.80, .82, .56), spotfreq=30.0); s.paint('fruit', 'plain', C(.86, .20, .30))
    pads = (((0, 0, 0), 0, 0, 1.0), ((.05, .58, 0), 24, 30, .85), ((-.05, .56, .02), -34, -20, .8), ((.32, 1.02, .02), 8, 60, .62), ((.30, .0, .10), 42, 70, .72)) if i == 0 else \
           (((0, 0, 0), -8, 10, 1.05), ((-.10, .62, 0), 12, 80, .82), ((-.02, 1.08, .03), -22, 20, .7), ((.26, .02, -.06), 36, 40, .8), ((-.30, .02, .08), -38, -30, .7), ((.52, .34, -.04), 10, 10, .55))
    for p, tilt, yaw, k in pads:
        with s.at(p, euler(0, yaw, 0) @ euler(0, 0, -tilt), k):
            s.blob((0, .32, 0), (.27, .35, .075), 'pad', n=10, k=5)
            for q in (-1, 0, 1):
                if (q + i) % 2 == 0:
                    s.blob((q * .12, .64 - .05 * abs(q), 0), (.045, .07, .045), 'fruit', n=5, k=3)


@prop(G, 48)
def Agave(s):
    greens(s)
    s.paint('agave', 'leaf', C(.44, .56, .46), color2=C(.72, .78, .56), veins=False, tip=.6)
    for k in range(17):
        a = k * 2.4; e = math.radians(18 + 3.9 * k); ln = .86 - .012 * k
        d = vec(math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))
        s.tube([d * .06, d * ln * .5 + [0, -.02, 0], d * ln + [0, .06, 0]], [.075, .085, .002], 'agave', n=4, flat=(1, .35), up=(0, 1, .01))


@prop(G, 48)
def Sage(s):
    greens(s)
    s.paint('sage', 'foliage', C(.42, .56, .44), color2=C(.62, .72, .54)); s.paint('dry', 'leaf', C(.70, .58, .34), color2=C(.90, .80, .52), veins=False)
    for c, r in (((0, .24, 0), .34), ((.32, .18, .10), .24), ((-.26, .20, .18), .26), ((.02, .16, .32), .20)):
        clump(s, c, r, 'sage', .22)
    for k in range(6):
        a = k * 1.05; f = vec(math.cos(a) * .3, 0, math.sin(a) * .3)
        blade(s, f, f * 1.7 + [0, .44, 0], .035, 'dry')


@prop(G, 48)
def Tumbleweed(s):
    greens(s)
    s.paint('twig', 'wood', C(.74, .60, .36), grain='t'); s.paint('dark', 'plain', C(.36, .26, .15))
    s.blob((0, .44, 0), .26, 'dark', n=7, k=4)
    r = rnd(s)
    for k in range(11):
        m = euler(*r.uniform(0, 360, 3)); R = r.uniform(.34, .47); a0 = r.uniform(0, 6)
        s.tube([vec(0, .46, 0) + m @ vec(math.cos(a0 + q * .8) * R, math.sin(a0 + q * .8) * R, .05 * (-1) ** q) for q in range(6)], [.004, .022, .024, .022, .020, .003], 'twig', n=3)


# ------------------------------------------------------------------ trees' feet, water's edge
@prop(G, 48, n=2)
def Roots(s, i):
    """Roots spreading from a trunk at the origin."""
    greens(s)
    for k in range(4 + i):
        a = k * math.tau / (4 + i) + .4 * math.sin(k * 3); d = vec(math.cos(a), 0, math.sin(a)); sd = vec(-d[2], 0, d[0]); L = 1.15 + .3 * math.sin(k * 2)
        s.tube(bend([d * .12 + [0, .32, 0], d * .45 + [0, .16, 0] + sd * .06, d * L * .8 + [0, .05, 0] - sd * .10, d * (L + .25) + [0, -.06, 0] + sd * .08], 5), [.17, .14, .105, .075, .045, .01], 'bark', n=6)


@prop(G, 48, n=2)
def Reeds(s, i):
    greens(s)
    r = rnd(s)
    for k in range(9):
        a = r.uniform(0, 6.28); q = r.uniform(.04, .34); f = vec(math.cos(a) * q, -.15, math.sin(a) * q); h = r.uniform(1.0, 1.9)
        t = f + [math.cos(a) * .16, h, math.sin(a) * .16]
        s.tube([f, (f + t) / 2 + [0, .05, 0], t], [.030, .026, .002], 'tuft', n=3, flat=(1, .5))
        if k % 3 == i:
            s.tube([t - [0, .20, 0], t - [0, .16, 0], t + [0, .08, 0], t + [0, .11, 0]], [.012, .045, .045, .008], 'bark', n=6)


@prop(G, 48, n=2, ground=None)
def LilyPads(s, i):
    greens(s)
    for x, z, r in (((0, 0, .42), (.75, .35, .30), (-.55, .60, .34), (.30, -.72, .26)), ((0, 0, .36), (-.72, -.10, .40), (.55, .62, .28), (-.10, .80, .24), (.62, -.45, .33)))[i]:
        a0 = x * 5 + z
        ring = [(math.sin(a) * r, math.cos(a) * r) for a in np.linspace(a0 + .22, a0 + math.tau - .22, 9)] + [(0, 0)]
        with s.at((x, .02, z), (90, 0, 0)):
            card(s, ring, 'blade', back=False)
    for j in range(2):
        with s.at((0, .03, 0)):
            for q in range(6):
                with s.at((0, 0, 0), euler(0, q * 60 + 30 * j, 0) @ euler(64 - 34 * j, 0, 0)):
                    card(s, [(-.03, 0), (.03, 0), (.065, .10), (0, .19), (-.065, .10)], 'petal')
    s.blob((0, .06, 0), .035, 'heart', n=5, k=3)


@prop(G, 48, ground=None)
def Puddle(s):
    """Flat on the ground, a metre and a half across: ragged-edged, a sheen on it (the slot colours it)."""
    s.paint('pool', 'glass', C(.94, .96, 1), slot='Pool')
    ring = [(math.sin(a) * (.72 + .10 * math.sin(a * 3) + .06 * math.sin(a * 5 + 1)), math.cos(a) * (.56 + .09 * math.cos(a * 4))) for a in np.linspace(0, math.tau, 15)[:-1]]
    with s.at((0, .006, 0), (90, 0, 0)):
        s.slab(ring, .014, 'pool')


@prop(G, 48)
def Driftwood(s):
    s.paint('grey', 'wood', C(.72, .67, .58), grain='t')
    P = bend([(-.95, .13, .0), (-.35, .17, .10), (.30, .14, -.04), (.90, .28, .06)], 6)
    s.tube(P, [.06, .12, .145, .13, .11, .08, .03], 'grey', n=7); s.tube(bend([P[2], P[2] + [.10, .34, .14], P[2] + [.36, .50, .20]], 3), [.07, .05, .035, .01], 'grey', n=5); s.tube([P[4], P[4] + [.05, .22, -.22], P[4] + [.2, .26, -.40]], [.05, .035, .008], 'grey', n=5)


# ------------------------------------------------------------------ on walls
@prop(G, 96, n=2, ground=None)
def Ivy(s, i):
    """Ivy up a wall from its foot: 4 m tall (scaled to the wall), a metre and a half wide, on z = 0."""
    greens(s)
    r = rnd(s)
    stem = bend([(0, 0, .03), (.22 if i else -.18, 1.1, .03), (-.2 if i else .28, 2.4, .03), (.1, 3.9, .03)], 9)
    s.tube(stem, [.05, .045, .04, .036, .032, .028, .024, .02, .014, .004], 'bark', n=4)
    for k in range(30):
        u = k / 30; p = curve([(j / 9, q) for j, q in enumerate(stem)], u ** .85); w = lerp(.62, .22, u)
        c = p + [r.uniform(-w, w), r.uniform(-.14, .14), .05 + .05 * r.random()]; q = r.uniform(.17, .27)
        with s.at(c, euler(-14, r.uniform(-24, 24), r.uniform(-40, 40))):
            card(s, [(0, -.9 * q), (.62 * q, -.35 * q), (.9 * q, .30 * q), (.40 * q, .34 * q), (0, .85 * q), (-.40 * q, .34 * q), (-.9 * q, .30 * q), (-.62 * q, -.35 * q)], 'blade', rot=(0, 180, 0), back=False)
    for k in range(5):
        p = curve([(j / 9, q) for j, q in enumerate(stem)], .15 + .16 * k) + [.25 * (-1) ** k, 0, .13]
        for q in range(5):
            with s.at(p, euler(90, 0, 0) @ euler(0, q * 72, 0) @ euler(58, 0, 0)):
                card(s, [(-.02, 0), (.04, .06), (0, .10), (-.04, .06)], 'petal')


@prop(G, 48, ground=None)
def Drape(s):
    """Greenery spilling down the face of a low wall from its top (y 1.25), 1.6 m wide."""
    greens(s)
    for k, (x, ln) in enumerate(((-.62, .62), (-.32, .95), (0, .70), (.30, 1.05), (.60, .58))):
        P = bend([(x * .9, 1.28, -.06), (x, 1.22, .10), (x * 1.05, 1.22 - ln * .6, .09), (x * 1.0 + .05, 1.22 - ln, .07)], 4)
        s.tube(P, [.10, .20, .19, .13, .01], 'leaf', n=6, flat=(1.1, .5), up=(0, 0, 1))
    for k in range(4):
        s.blob((-.5 + .34 * k, 1.05 - .12 * (k % 2), .17), (.05, .05, .035), 'petal', n=5, k=3)


@prop(G, 64, ground=None)
def WindowBox(s):
    """On a sill: the box 1.25 m wide, its flowers and a trailer or two; its back on z = 0."""
    greens(s)
    s.paint('wood', 'wood', C(.56, .37, .22), grain='x')
    s.box((0, 0, .17), (1.25, .25, .30), 'wood', bevel=.025, taper=(1.06, 1.12)); s.box((0, -.02, .335), (1.06, .10, .02), 'petal', bevel=.01)
    for x in (-.45, .45):
        s.box((x, -.17, .11), (.07, .14, .20), 'wood', bevel=.015)
    for k in range(5):
        clump(s, (-.48 + .24 * k, .16 + .02 * (k % 2), .17), .15, k=.2, n=6, b=3)
        flower(s, (-.48 + .24 * k, .16, .20), .20, .075, k % 2)
    for x, ln in ((-.38, .42), (.24, .30)):
        s.tube(bend([(x, .14, .28), (x + .02, .02, .38), (x, -ln, .34)], 3), [.07, .10, .08, .01], 'leaf', n=5, flat=(1, .6), up=(0, 0, 1))


@prop(G, 64, ground=None)
def HangingBasket(s):
    """Hung from a bracket on the wall: the arm at y 0, the basket 0.55 out and 0.5 below."""
    greens(s)
    s.paint('iron', 'metal', C(.24, .23, .28)); s.paint('wick', 'wicker', C(.60, .42, .24))
    s.tube(bend([(0, .0, 0), (0, .10, .22), (0, .12, .42), (0, .0, .56)], 5), .022, 'iron', n=5); s.tube(bend([(0, -.34, 0), (0, -.20, .16), (0, .06, .30)], 3), .018, 'iron', n=4); s.slab([(-.05, -.42), (.05, -.42), (.05, .10), (-.05, .10)], .03, 'iron')
    for k in range(3):
        a = k * 2.094
        s.tube([(0, .0, .56), (math.sin(a) * .24, -.42, .56 + math.cos(a) * .24)], .010, 'iron', n=3)
    with s.at((0, -.74, .56)):
        s.lathe([(0, 0), (.13, .02), (.24, .16), (.27, .30), (.24, .31)], 'wick', n=10)
        for k in range(6):
            a = k * 1.047
            clump(s, (math.sin(a) * .17, .34, math.cos(a) * .17), .13, k=.2, n=6, b=4)
            flower(s, (math.sin(a + .4) * .16, .36, math.cos(a + .4) * .16), .12, .07, k % 2)
        for k in range(4):
            a = k * 1.571 + .3
            s.tube(bend([(math.sin(a) * .22, .32, math.cos(a) * .22), (math.sin(a) * .34, .16, math.cos(a) * .34), (math.sin(a) * .30, -.16, math.cos(a) * .30)], 3), [.05, .075, .06, .006], 'leaf', n=5)


# ------------------------------------------------------------------ in pots
def pot(s, i):
    """0 a rolled-rim pot, 1 an urn with lugs, 2 a square one gone round in the belly, on claws, a stud on each side. All about 0.75 m tall (their top is y = .62, .80, .52)."""
    s.paint('pot', 'stone', C(.94, .94, .94), slot='Pot', crack=9.0); s.paint('soil', 'plain', C(.24, .16, .11), brush=.6)
    if i == 0:
        s.lathe([(.24, 0), (.27, .03), (.33, .44), (.39, .47), (.41, .56), (.37, .62), (.31, .58)], 'pot', n=11, cap1='soil'); s.belt((0, .24, 0), .30, .30, .05, .012, 'pot', n=11); return .58
    if i == 1:
        s.lathe([(.17, 0), (.21, .04), (.15, .12), (.30, .30), (.38, .48), (.30, .66), (.27, .70), (.35, .78), (.30, .80)], 'pot', n=11, cap1='soil')
        for x in (-1, 1):
            s.tube(bend([(x * .36, .50, 0), (x * .50, .60, 0), (x * .44, .74, 0), (x * .31, .72, 0)], 5), .035, 'pot', n=5)
        return .78
    R = lambda y, w, p: [(a * w, y, b * w) for a, b in ((-1, -p), (-p, -1), (p, -1), (1, -p), (1, p), (p, 1), (-p, 1), (-1, p))]; s.rings([R(y, w, p) for y, w, p in ((.10, .22, .6), (.16, .33, .62), (.29, .385, .66), (.40, .345, .70), (.45, .335, .74), (.47, .40, .80), (.55, .40, .80), (.55, .33, .78), (.515, .33, .78))], ['pot'] * 8, cap1='soil', crease=30)
    for k in range(4):
        a = k * math.pi / 2; d = vec(math.cos(a + math.pi / 4), 0, math.sin(a + math.pi / 4)); s.tube([d * .30 + (0, .22, 0), d * .42 + (0, .12, 0), d * .40 + (0, .02, 0)], [.05, .06, .045], 'pot', n=5); s.blob(vec(math.cos(a), 0, math.sin(a)) * .385 + (0, .29, 0), (.06, .06, .06), 'pot', n=4, k=2, crease=10)
    return .52


@prop(G, 64, n=2)
def PotBush(s, i):
    greens(s); y = pot(s, i * 2)
    for c, r in (((0, .24, 0), .32), ((.20, .14, .14), .20), ((-.20, .16, -.10), .22), ((-.06, .12, .26), .18)):
        clump(s, np.array(c) + [0, y, 0], r)
    for k in range(5):
        a = k * 2.4; s.blob((math.cos(a) * .28, y + .32 + .04 * (k % 3), math.sin(a) * .28), .045, 'petal', n=5, k=3)


@prop(G, 64, n=2)
def PotFlowers(s, i):
    greens(s); y = pot(s, 1 - i)
    for k in range(9):
        a = k * 2.4; d = vec(math.cos(a), 0, math.sin(a))
        blade(s, d * .10 + [0, y, 0], d * .34 + [0, y + .24, 0], .055)
        flower(s, d * .04 * k ** .8 + [0, y, 0], .30 + .05 * (k % 3), .085, (i + k // 5) % 2)


@prop(G, 64, n=2)
def PotTopiary(s, i):
    """Clipped: 0 a hare up on its toes, listening, 1 a corkscrew."""
    greens(s); y = pot(s, 2 if i == 0 else 0)
    s.tube([(0, y - .05, 0), (.02, y + .5, 0), (0, y + 1.0, 0)], [.045, .035, .03], 'bark', n=5) if i else s.tube([(0, y - .05, 0), (0, y + .24, 0)], .045, 'bark', n=5)
    if i == 0:
        s.rings([s.ring((0, y + h, z), a, b, 9) for h, z, a, b in ((.14, .02, .14, .14), (.20, .03, .27, .28), (.40, .04, .30, .30), (.62, 0, .21, .22), (.76, -.04, .13, .14), (.84, -.07, .17, .19), (.96, -.09, .19, .23), (1.08, -.08, .13, .16), (1.13, -.06, .04, .05))], 'leaf', crease=60)
        for q in (-1, 1): s.tube(bend([(q * .06, y + 1.06, -.03), (q * .11, y + 1.28, .02), (q * .10, y + 1.52, .02 - .06 * q)], 4), [.045, .075, .080, .060, .012], 'leaf', n=5, flat=(1, .6)); s.blob((q * .13, y + .56, -.20), (.07, .06, .09), 'leaf', n=6, k=3); s.blob((q * .20, y + .24, -.12), (.11, .09, .18), 'leaf', n=6, k=3)
        s.blob((0, y + .30, .34), .10, 'leaf', n=6, k=3)
    else:
        P = [vec(math.cos(k * .9) * (.24 - .016 * k), y + .16 + .105 * k, math.sin(k * .9) * (.24 - .016 * k)) for k in range(13)]
        s.tube(P, [.02] + [.17 - .009 * k for k in range(11)] + [.01], 'leaf', n=7)


@prop(G, 48)
def PotAgave(s):
    greens(s); y = pot(s, 0)
    s.paint('agave', 'leaf', C(.44, .56, .46), color2=C(.72, .78, .56), veins=False, tip=.6)
    for k in range(13):
        a = k * 2.4; e = math.radians(20 + 5 * k); d = vec(math.cos(a) * math.cos(e), math.sin(e), math.sin(a) * math.cos(e))
        s.tube([d * .05 + [0, y, 0], d * .30 + [0, y, 0], d * .60 + [0, y + .04, 0]], [.06, .066, .002], 'agave', n=4, flat=(1, .35))


@prop(G, 48)
def PotCactus(s):
    greens(s); y = pot(s, 0)
    s.paint('cactus', 'cloth', C(.34, .56, .30), stripes=C(.52, .72, .38), stripe_n=9, brush=.2); s.paint('bloom', 'leaf', C(.96, .30, .46), color2=C(1, .8, .4), veins=False)
    rib = dict(shape=lambda a, p: p * (1 + .09 * math.cos(a * 9)))
    s.loft([((0, y, 0), .17, .17, rib), ((0, y + .25, 0), .22, .22, rib), ((0, y + .55, 0), .20, .20, rib), ((0, y + .72, 0), .08, .08)], 'cactus', n=18); s.tube(bend([(.18, y + .26, 0), (.34, y + .30, 0), (.36, y + .52, 0)], 3), [.08, .09, .085, .03], 'cactus', n=8)
    for q in range(5):
        with s.at((0, y + .70, 0), euler(0, q * 72, 0) @ euler(44, 0, 0)):
            s.slab([(-.02, 0), (.02, 0), (.045, .07), (0, .13), (-.045, .07)], .014, 'bloom')


@prop(G, 48)
def PotShrooms(s):
    greens(s); y = pot(s, 1)
    for x, z, h, r, l in ((0, 0, .34, .18, .1), (.15, .08, .22, .12, .3), (-.14, .08, .18, .11, -.3), (0, -.14, .26, .11, -.1)):
        shroom(s, (x, y, z), h, r, l)
