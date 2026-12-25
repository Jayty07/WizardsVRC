"""World 3's hub, part 4 (family Bigdig): what goblins sit on, eat off, keep things on, hang up and light their rooms with. Nothing here was bought: it was a boiler,
a tractor, a tram or a drum first. Things face +z; what hangs on a wall has its back at z 0."""
import math

import numpy as np

from people import dk, lt
from props import prop
from props_archrock4 import cushion
from props_bigdig import F, TAU, dish, gear, horn, mats
from props_bigdig2 import gauge, lampy, wheel
from psxkit.paint import C
from psxkit.sculpt import bend, curve, lerp, vec

BACK = (0, 180, 0)          # (turns what's drawn facing -z round to face +z)


def bolts(s, pts, r=.028, mat='gold'):
    [s.blob(p, r, mat, n=4, k=3) for p in pts]


def cogfoot(s, x, z, r=.16, w=.07, y=None, rot=(0, 0, 0), mat='brass'):
    gear(s, (x, r if y is None else y, z), r, w, mat, 8, rot=rot)


def bottle(s, c, h=.30, r=.05, mat='bulb'):
    x, y, z = c; s.lathe([(r, y), (r * 1.05, y + h * .1), (r, y + h * .55), (r * .35, y + h * .72), (r * .35, y + h)], mat, n=6) if (x, z) == (0, 0) else _at(s, (x, 0, z), lambda: s.lathe([(r, y), (r * 1.05, y + h * .1), (r, y + h * .55), (r * .35, y + h * .72), (r * .35, y + h)], mat, n=6))


def _at(s, p, f):
    with s.at(p):
        f()


def mug(s, c, r=.055, mat='tin'):
    x, y, z = c; s.tube([(x, y, z), (x, y + r * 2.1, z)], [r * .92, r], mat, n=7); s.ringtube((x + r * 1.1, y + r, z), r * .55, r * .18, mat, n=6, k=3); s.tube([(x, y + r * 2.0, z), (x, y + r * 2.5, z)], [r * .92, r * .7], 'cream', n=7)


def tin(s, c, r=.09, h=.24, mat='enam'):
    x, y, z = c; R = lambda h_, q: [(x + q * math.sin(a), y + h_, z + q * math.cos(a)) for a in np.arange(7) * TAU / 7]; s.rings([R(0, r), R(h * .28, r), R(h * .30, r * 1.05), R(h * .72, r * 1.05), R(h * .74, r), R(h, r)], [mat, mat, 'cream', mat, mat], cap0=False, cap1='steel')


def screw(s, a, b, r=.03, mat='steel'):
    s.tube([a, b], [r, r * .3], mat, n=5); s.blob(a, (r * 1.8, r * 1.8, r * 1.8), mat, n=6, k=3)


# ------------------------------------------------------------------ to sit on
@prop(F, 64, n=3)
def Settle(s, i):
    """A boiler cut in half along its length and quilted: 0 a settee, 2.3 across, 1 an armchair, 2 a corner of the same that curves (it faces the inside of the bend). @Quilt; Paint (the boiler)."""
    mats(s, 99)
    if i < 2:
        w = (1.15, .56)[i]; P = [(-.46, .20), (-.52, .45), (-.50, .80), (-.40, 1.04), (-.30, 1.10), (-.26, 1.02), (-.36, .78), (-.36, .46), (.34, .44), (.44, .40), (.44, .22), (.20, .12), (-.20, .10)]
        s.rings([[(x, y, z) for z, y in P] for x in (-w, w)], 'enam', crease=35); [s.rings([[(x + e, y * 1.02, z * 1.04) for z, y in P] for e in (-.05, .05)], 'brass', crease=30) for x in (-w, w)]
        n = 3 if i == 0 else 1
        for k in range(n):
            x = -w + .08 + (2 * w - .16) * (k + .5) / n; q = (2 * w - .16) / n; s.sheet(lambda u, v: vec(x + (u - .5) * q * .97, *( (1.02 - .56 * v / .55, -.30 - .03 * math.sin(math.pi * v / .55) + .05 * math.sin(math.pi * u)) if v < .55 else (.47 + .05 * math.sin(math.pi * u) * math.sin(math.pi * (v - .55) / .45), -.30 + .72 * (v - .55) / .45))), 4, 7, .06, 'tquilt')
        for q in (-1, 1):                       # its arms are pipe ends; it stands on cogs
            s.tube(bend([(q * (w + .02), .46, -.34), (q * (w + .06), .74, -.10), (q * (w + .06), .74, .34)], 4), .085, 'brass', n=7); s.tube([(q * (w + .06), .74, .34), (q * (w + .06), .74, .40)], .115, 'copper', n=8); s.tube([(q * (w + .06), .74, .30), (q * (w + .02), .20, .30)], .045, 'brass', n=5); [cogfoot(s, q * (w - .12), z, .13, .08, rot=(0, 90, 0)) for z in (-.30, .28)]
    else:
        A = np.linspace(-38, 38, 9); D = lambda a, r, y: (r * math.sin(math.radians(a)), y, 2.2 - r * math.cos(math.radians(a)))          # (the bend's middle is 2.2 in front of it)
        P = [(2.66, .20), (2.72, .45), (2.70, .80), (2.60, 1.04), (2.50, 1.10), (2.46, 1.02), (2.56, .78), (2.56, .46), (1.86, .44), (1.76, .40), (1.76, .22), (2.0, .12), (2.4, .10)]
        s.rings([[D(a, r, y) for r, y in P] for a in A], 'enam', crease=35); [s.rings([[D(a + e, r, y) for r, y in P] for e in (-1.2, 1.2)], 'brass', crease=30) for a in (-38, 38)]
        s.sheet(lambda u, v: vec(*D(-37 + 74 * u, *((2.50 + .03 * math.sin(math.pi * v / .5) - .04 * abs(math.sin(math.pi * u * 4)), 1.02 - .56 * v / .5) if v < .5 else (2.50 - .72 * (v - .5) / .5, .47 + .04 * abs(math.sin(math.pi * u * 4)) * math.sin(math.pi * (v - .5) / .5))))), 12, 6, .05, 'tquilt'); [cogfoot(s, D(a, 2.2, 0)[0], D(a, 2.2, 0)[2], .13, .08, rot=(0, 90 - a, 0)) for a in (-28, 0, 28)]


@prop(F, 64, n=3)
def Pew(s, i):
    """0 a tram's bench, slatted, with brass handles, for two; 1 a plank on two cogwheels, 2 across; 2 a palace seat for two, plush, that's older than the palace. Paint, Fabric."""
    mats(s, 99)
    if i == 0:
        for q in (-1, 1):
            s.tube(bend([(q * .62, .02, .30), (q * .62, .30, .22), (q * .62, .44, .28), (q * .62, .46, -.20), (q * .62, .80, -.30), (q * .62, 1.10, -.36)], 8), .040, 'iron', n=5); s.tube([(q * .62, .02, -.34), (q * .62, .44, -.18)], .040, 'iron', n=5); s.tube(bend([(q * .62, .96, -.33), (q * .56, 1.18, -.38), (q * .36, 1.18, -.38)], 5), .030, 'brass', n=5); s.box((q * .62, .02, 0), (.10, .04, .80), 'iron')
        [s.box((0, .47, -.18 + .125 * k), (1.30, .035, .10), 'enam' if k % 2 else 'plank') for k in range(4)]; [s.box((0, .62 + .13 * k, -.245 - .035 * k), (1.30, .10, .035), 'enam' if k % 2 else 'plank', rot=(-14, 0, 0)) for k in range(4)]
    elif i == 1:
        [gear(s, (q * .72, .24, 0), .27, .12, 'brass' if q < 0 else 'copper', 10, rot=(0, 90, 0), spokes=4) for q in (-1, 1)]; s.box((0, .49, 0), (2.1, .08, .46), 'plank', bevel=.02); s.box((0, .28, 0), (1.44, .06, .06), 'iron'); bolts(s, [(q * .72 + e * .1, .54, z) for q in (-1, 1) for e in (-1, 1) for z in (-.12, .12)])
    else:
        for x in (-.60, 0, .60):
            s.box((x, .33, .02), (.09, .66, .52), 'walnuty', bevel=.02); s.box((x, .68, .06), (.13, .07, .58), 'brass', bevel=.02)
        for x in (-.30, .30):
            cushion(s, (x, .44, .08), .52, .16, .54, 'cloth'); s.slab([(-.25, -.36), (.25, -.36), (.27, .20), (.18, .36), (0, .42), (-.18, .36), (-.27, .20)], .12, 'cloth', c=(x, .86, -.24), rot=(-10, 180, 0), edge='brass', bulge=.05); s.tube([(x, 0, -.10), (x, .38, -.05)], [.13, .07], 'iron', n=7)


def goblin_crate(s, c, w, h, a, seed=0, lid=True):
    """A goblin's idea of a crate: boards of any length nailed round a box that bulges, posts through the corners, a strap that has given up."""
    g = np.random.default_rng(seed + 40)
    with s.at(c, (0, a, 0)):
        s.rings([[(x * w * .46 * q, y, z * w * .46 * q) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, q in ((0, .96), (h * .5, 1.05), (h * .97, .98))], 'night', crease=20); n = 3; b = h / n
        for k in range(n):
            q = (.985, 1.06, 1.0)[k]
            for j in range(4):
                with s.at((0, 0, 0), (0, 90 * j, 0)): s.box((g.uniform(-.03, .03) * w, b * (k + .5), w * .475 * q), (w * g.uniform(.90, 1.08), b * .86, .045), 'plank', rot=(g.uniform(-3, 3), 0, g.uniform(-3.5, 3.5)))
        for x in (-1, 1):
            for z in (-1, 1): s.tube([(x * w * .45, -.0, z * w * .45), (x * w * .50, h * .5, z * w * .50), (x * w * .46, h * g.uniform(1.03, 1.14), z * w * .46)], [.055, .06, .045], 'walnut', n=5)
        if lid: [s.box((w * (k / 3 - .333), h * 1.0 + .02 + .02 * (k == 2), 0), (w * .32, .05, w * g.uniform(.98, 1.12)), 'plank', rot=(0, g.uniform(-4, 4), g.uniform(-2, 2) + 4 * (k == 2))) for k in range(3)]
        s.tube([(-w * .52, h * .70, w * .50), (-w * .2, h * .73, w * .555), (w * .2, h * .69, w * .555), (w * .52, h * .74, w * .50)], .018, 'iron', n=4)


@prop(F, 64, n=4)
def Perch(s, i):
    """0 an oil drum with a cushion; 1 a tractor's seat on a spring (for a bar, .80 up); 2 a sack of something soft; 3 a crate with a blanket. Paint, Fabric."""
    mats(s, 99)
    if i == 0:
        s.lathe([(.28, 0), (.30, .03), (.28, .06), (.28, .20), (.30, .23), (.28, .26), (.28, .40), (.30, .43), (.27, .45)], 'enam', n=12); cushion(s, (0, .49, 0), .54, .14, .54, 'cloth'); s.tube([(.16, .30, .27), (.16, .30, .30)], .05, 'brass', n=6)
    elif i == 1:
        s.lathe([(.27, 0), (.28, .05), (.08, .10), (.06, .16)], 'iron', n=10); s.tube([(0, .1, 0), (0, .70, 0)], .035, 'steel', n=5); s.tube([(.10 * math.cos(k * .9), .16 + .0155 * k, .10 * math.sin(k * .9)) for k in range(33)], .020, 'copper', n=4)
        s.sheet(lambda u, v: vec((u - .5) * (.50 - .16 * v), .78 + .12 * (2 * abs(u - .5)) ** 2 * (1 - .6 * v) + (.16 * (1 - v / .3) ** 2 if v < .3 else 0), -.22 + .46 * v), 6, 6, .035, 'enam'); s.ringtube((0, .30, 0), .22, .022, 'brass', n=10, k=4, rot=(90, 0, 0)); [s.tube([(0, .24, 0), (.22 * math.cos(a), .30, .22 * math.sin(a))], .014, 'iron', n=3) for a in (0, 2.1, 4.2)]
    elif i == 2:
        s.blob((0, .22, 0), (.42, .25, .40), 'cloth', n=10, k=5, shape=lambda p: vec(p[0], max(p[1], -.20) + (.05 if p[1] > .1 and p[2] < 0 else 0), p[2])); s.blob((0, .42, -.24), (.32, .26, .16), 'cloth', n=8, k=4); s.belt((-.20, .66, -.30), .06, .06, .06, .02, 'rope', n=6, tilt=(20, 0, 30)); s.spike((-.20, .62, -.30), (-.28, .82, -.36), .09, 'cloth', n=5)
    else:
        goblin_crate(s, (0, 0, 0), .54, .44, 0, 3); s.sheet(lambda u, v: vec((u - .5) * (.46 + .06 * math.sin(v * 9)), .505 + .012 * math.sin(u * 9 + v * 4) - max(0, abs(v - .5) - .24) * 1.25, (v - .5) * 1.0 if abs(v - .5) < .24 else math.copysign(.30 + .05 * abs(v - .5) + .015 * math.sin(u * 14), v - .5)), 4, 8, .02, 'cloth')


@prop(F, 64, n=2)
def Hammock(s, i):
    """A hammock between two pipes with lamps on, 2.8 long; 0 patchwork, 1 fishing net with a sleeping bag in it. Fabric, Paint, Glow."""
    mats(s, 99)
    for q in (-1, 1):
        s.tube([(q * 1.4, 0, 0), (q * 1.36, 1.0, 0), (q * 1.42, 1.9, 0)], .06, 'copper', n=6); _at(s, (q * 1.4, 0, 0), lambda: s.lathe([(.24, 0), (.24, .05), (.08, .10)], 'iron', n=8)); s.tube(bend([(q * 1.42, 1.86, 0), (q * 1.42, 2.06, 0), (q * 1.22, 2.10, 0)], 3), .03, 'brass', n=4); s.blob((q * 1.20, 1.98, 0), (.10, .12, .10), 'bulb', n=7, k=4)
    f = lambda u, v: vec(-1.12 + 2.24 * u, .92 - .46 * math.sin(math.pi * u) + .34 * (2 * v - 1) ** 2 * (.45 + .55 * math.sin(math.pi * u)), (v - .5) * (.18 + .84 * math.sin(math.pi * u)))
    s.sheet(f, 8, 5, .035, 'cloth' if i == 0 else 'rope'); [s.tube([(q * 1.38, 1.28, 0), tuple(f((q + 1) / 2, v))], .014, 'rope', n=3) for q in (-1, 1) for v in (0, .5, 1)]
    if i == 0:
        for k, (u, v) in enumerate(((.3, .35), (.55, .7), (.72, .3))):
            c = f(u, v); s.box(tuple(c + [0, .03, 0]), (.30, .03, .26), 'enam', rot=(0, 20 * k, 0))
        cushion(s, (-.62, .80, 0), .36, .14, .44, 'cream', rot=(0, 0, -22))
    else:
        s.blob((.1, .60, 0), (.80, .16, .30), 'enam', n=9, k=4); cushion(s, (-.72, .82, 0), .30, .14, .40, 'cream', rot=(0, 0, -24))


@prop(F, 64)
def TubSeat(s):
    """Half an enamel bath with a hide in it. Paint."""
    mats(s, 99); P = [(-.60, 0), (-.58, .44), (-.44, .66), (-.2, .72)]
    rows = []
    for t in np.linspace(0, 1, 9):
        a = math.radians(-150 + 300 * t); k = .5 - .5 * math.cos(a); rows.append([(r * math.sin(a) * .92, y * (1 + .55 * k) if y > .3 else y, -r * math.cos(a) * .80 + .06) for r, y in ((.34, .14), (.50, .22), (.56, .48), (.62, .60), (.56, .62), (.48, .48), (.42, .30))])
    s.rings(rows, 'enam', closed=False, cap0=False, cap1=False, crease=60); s.rings([r[::-1] for r in rows], 'enam', closed=False, cap0=False, cap1=False, crease=60); s.lathe([(.36, .13), (.44, .18), (.44, .32)], 'enam', n=12); cushion(s, (0, .42, .06), .82, .20, .74, 'hide'); cushion(s, (0, .74, -.26), .66, .44, .16, 'hide', rot=(-14, 0, 0)); [s.blob((q * .30, .08, z), (.08, .10, .08), 'brass', n=6, k=4) for q in (-1, 1) for z in (-.26, .32)]


@prop(F, 64)
def Bunk(s):
    """Two beds in a rack of pipes, each with its own lamp and somebody's boots under. 2.1 x 1, 2.2 high. Paint, Fabric, Glow."""
    mats(s, 99)
    for x in (-1.02, 1.02):
        for z in (-.46, .46):
            s.tube([(x, 0, z), (x, 2.15, z)], .045, 'brass', n=6); s.blob((x, 2.2, z), .07, 'gold', n=6, k=4)
        [s.tube([(x, y, -.46), (x, y, .46)], .03, 'brass', n=4) for y in (.75, 1.55, 2.0)]
    for y, m, c in ((.44, 'enam', 'cream'), (1.42, 'cloth', 'cream')):
        s.box((0, y - .06, 0), (2.04, .06, .92), 'iron'); s.box((0, y + .06, 0), (1.98, .18, .88), 'cream', bevel=.05); s.sheet(lambda u, v: vec(-.42 + 1.42 * u, y + .175 + .02 * math.sin(u * 11) if v < .74 else y + .17 - (v - .74) * 1.6, -.44 + v / .74 * .90 if v < .74 else .475), 5, 6, .03, m); cushion(s, (-.76, y + .20, 0), .38, .14, .62, c); s.tube([(-1.0, y + .62, -.40), (-.82, y + .72, -.30)], .02, 'iron', n=4); s.blob((-.80, y + .68, -.28), (.07, .09, .07), 'bulb', n=6, k=4)
    [s.tube([(.55 + .24 * k, 0, .30), (.55 + .24 * k, .26, .26)], .075, 'hide', n=6) or s.blob((.55 + .24 * k, .06, .42), (.08, .07, .14), 'hide', n=6, k=3) for k in range(2)]; [s.tube([(1.10, .2 + .3 * k, .20), (1.10, .2 + .3 * k, -.20)], .022, 'steel', n=4) for k in range(6)]


# ------------------------------------------------------------------ to put things on
@prop(F, 64, n=4)
def CogTable(s, i):
    """A cogwheel with glass let into it, on a pipe: 0 low (for a settee), 1 for four to eat at, bare but for a lamp, 2 the same with supper on, 3 the same with somebody's game on. Glow, Paint."""
    mats(s, 99); r, h = ((.62, .44), (.72, .76), (.72, .76), (.72, .76))[i]
    with s.at((0, h, 0), (90, 0, 0)):
        gear(s, (0, 0, 0), r, .07, ('brass', 'copper', 'brass', 'steel')[i], 14, spokes=0)
    s.tube([(0, h + .036, 0), (0, h + .050, 0)], r * .80, 'glass' if i == 0 else 'plank', n=14); s.tube([(0, .05, 0), (0, h - .03, 0)], [.10, .07], 'iron', n=7); s.lathe([(r * .55, 0), (r * .52, .05), (.10, .12)], 'iron', n=10); wheel(s, (0, h * .55, -.06), .15, 'enam', BACK); y = h + .05
    if i == 1:
        _at(s, (0, y, 0), lambda: (s.lathe([(.10, 0), (.11, .03), (.04, .06)], 'brass', n=8), s.lathe([(.075, .06), (.085, .16), (.05, .27)], 'bulb', n=7), s.lathe([(.06, .27), (.02, .33)], 'brass', n=7)))
    elif i == 2:
        for k, a in enumerate((.3, 1.9, 3.4, 5.0)):
            x, z = .42 * math.cos(a), .42 * math.sin(a); s.tube([(x, y, z), (x, y + .02, z)], [.13, .15], 'tin', n=9); s.blob((x, y + .05, z), (.08, .05, .07), ('clay', 'gold', 'verdi', 'clay')[k], n=6, k=3); mug(s, (x * .62 + .12, y, z * .62), .045, ('tin', 'copper')[k % 2])
        bottle(s, (0, y, 0), .34, .055)
    elif i == 3:
        s.box((0, y + .015, 0), (.62, .03, .62), 'cream', rot=(0, 18, 0)); [s.box((-.21 + .14 * (k % 4), y + .035, -.21 + .14 * (k // 4)), (.12, .01, .12), 'enam', rot=(0, 18, 0)) for k in range(16) if (k + k // 4) % 2]
        for k in range(7):
            a = k * 2.4; screw(s, (.24 * math.cos(a), y + .16, .24 * math.sin(a)), (.24 * math.cos(a), y + .03, .24 * math.sin(a)), .024, ('gold', 'iron')[k % 2])
        mug(s, (.50, y, .28), .05); mug(s, (-.46, y, -.36), .05, 'copper')


@prop(F, 64, n=3)
def LongTable(s, i):
    """A tram's floor on trestles of pipe, 2.4 x .9: 0 bare, 1 laid, 2 a workbench's worth of works. Glow, Paint."""
    mats(s, 99); s.box((0, .78, 0), (2.4, .08, .90), 'plank', bevel=.02); [s.box((0, .78, q * .46), (2.44, .11, .04), 'brass') for q in (-1, 1)]; [s.box((q * 1.21, .78, 0), (.04, .11, .94), 'brass') for q in (-1, 1)]
    for q in (-1, 1):
        s.tube([(q * .88, 0, -.36), (q * .88, .74, 0), (q * .88, 0, .36)], .045, 'copper', n=6); s.tube([(q * .88, .22, -.26), (q * .88, .22, .26)], .03, 'copper', n=5)
    s.tube([(-.88, .22, 0), (.88, .22, 0)], .03, 'copper', n=5); y = .82; r = np.random.default_rng(i)
    if i == 1:
        for x in (-.85, -.28, .28, .85):
            for z in (-.28, .28):
                s.tube([(x, y, z), (x, y + .02, z)], [.12, .14], 'tin', n=8); s.blob((x, y + .045, z), (.07, .045, .06), ('clay', 'gold', 'verdi')[int(r.integers(3))], n=6, k=3)
            mug(s, (x + .20, y, .10), .045, ('tin', 'copper')[int(x > 0)])
        _at(s, (0, y, 0), lambda: s.lathe([(.16, 0), (.20, .10), (.17, .20), (.05, .26)], 'steel', n=10)); bottle(s, (-.56, y, 0), .32, .05); bottle(s, (.56, y, 0), .30, .05, 'neon')
    elif i == 2:
        gear(s, (-.8, y + .20, -.05), .22, .06, 'brass', 10); gear(s, (-.55, y + .10, .18), .13, .05, 'copper', 8, rot=(80, 10, 0)); s.box((.2, y + .10, -.05), (.44, .20, .34), 'enam', bevel=.02); [s.tube([(.06 + .14 * k, y + .20, -.05), (.06 + .14 * k, y + .32, -.05)], .045, 'bulb', n=6) for k in range(3)]; gauge(s, .2, y + .10, .07, .12, 30)
        [s.tube([(x, y + .02, z), (x + .08, y + .02, z + .03)], .016, 'steel', n=4) for x, z in ((-.2, .30), (.0, .34), (.6, .30), (.75, .22))]
        s.tube([(.85, y + .02, .1), (1.05, y + .02, -.28)], .022, 'steel', n=4); s.box((1.07, y + .03, -.31), (.12, .05, .07), 'steel', rot=(0, -25, 0)); mug(s, (.62, y, -.28), .05)


@prop(F, 64, n=3)
def Bar(s, i):
    """A length of bar, 2 across and 1.1 high, copper on top, riveted down the front (+z), a rail for your boots: 0 plain, 1 with three taps and a drip, 2 a corner post with a lamp, its foot spread like a hoof (.5 across). Paint, Glow, Neon."""
    mats(s, 99); w = 2.0
    if i < 2:
        s.box((0, .52, 0), (w, 1.02, .52), 'enam'); s.box((0, 1.08, .03), (w, .09, .74), 'copper', bevel=.02); s.box((0, .06, .02), (w, .12, .58), 'iron'); s.box((0, .98, .27), (w, .09, .06), 'brass')
        for x in (-.75, -.25, .25, .75):
            s.box((x, .54, .27), (.42, .66, .03), 'enam2'); bolts(s, [(x + a * .17, .54 + b * .28, .295) for a in (-1, 1) for b in (-1, 1)], .024)
        s.tube([(-1.0, .20, .44), (1.0, .20, .44)], .035, 'brass', n=5); [s.tube([(x, .20, .44), (x, .20, .27)], .025, 'brass', n=4) for x in (-.7, .7)]
        s.box((0, .60, -.30), (1.9, .05, .10), 'plank')
    if i == 1:
        for k, x in enumerate((-.45, 0, .45)):
            s.tube(bend([(x, 1.12, -.10), (x, 1.52, -.10), (x, 1.60, -.02), (x, 1.54, .12)], 5), .035, 'brass', n=6); s.tube([(x, 1.60, -.08), (x, 1.84, -.12)], [.02, .035], ('neon', 'bulb', 'neon2')[k], n=6)
        s.tube([(-.62, 1.50, -.10), (.62, 1.50, -.10)], .045, 'copper', n=6); s.box((0, 1.135, .06), (1.2, .02, .20), 'iron')
    if i == 2:
        Q = lambda y, a, b, p=.58: [(x * a, y, .02 + z * b) for x, z in ((-1, -p), (-p, -1), (p, -1), (1, -p), (1, p), (p, 1), (-p, 1), (-1, p))]
        s.rings([Q(y, a, b) for y, a, b in ((0, .30, .33), (.12, .30, .33), (.20, .22, .24), (.52, .17, .19), (.84, .21, .23), (.98, .29, .33))], ['iron', 'enam', 'enam', 'enam', 'brass'], cap0=False, crease=26); s.rings([Q(y, a, b) for y, a, b in ((1.03, .30, .37), (1.06, .33, .40), (1.10, .33, .40), (1.13, .30, .37))], 'copper', crease=24); s.rings([Q(y, a, b) for y, a, b in ((.48, .175, .195), (.49, .215, .235), (.56, .215, .235), (.57, .175, .195))], 'brass', cap0=False, cap1=False, crease=24)
        s.rings([Q(y, a, a) for y, a in ((1.13, .17), (1.20, .11), (1.32, .10), (1.42, .17), (1.47, .17))], 'brass', cap0=False, crease=26); s.blob((0, 1.66, .02), (.17, .20, .17), 'bulb', n=8, k=5); [s.tube(bend([(.17 * math.cos(a), 1.46, .02 + .17 * math.sin(a)), (.22 * math.cos(a), 1.68, .02 + .22 * math.sin(a)), (0, 1.92, .02)], 4), .014, 'iron', n=3) for a in np.arange(4) * TAU / 4]; s.spike((0, 1.90, .02), (.03, 2.06, .02), .035, 'brass', n=5)


@prop(F, 64)
def BackBar(s):
    """What's behind a bar: 2.6 across, 2.6 high: a mirror's place, bottles with light in them, barrels in a rack, a neon mug. Paint, Glow, Neon, Neon2."""
    mats(s, 99); s.box((0, .48, .24), (2.6, .96, .46), 'plank'); s.box((0, .99, .25), (2.66, .07, .52), 'copper'); s.box((0, 1.80, .06), (2.5, 1.55, .10), 'enam'); [s.box((q * 1.26, 1.8, .16), (.12, 1.7, .30), 'brass') for q in (-1, 1)]; s.box((0, 2.66, .16), (2.7, .12, .34), 'brass'); r = np.random.default_rng(5)
    for x in (-.80, 0, .80):                    # barrels on their sides, a tap in each
        s.tube([(x, .50, .20), (x, .50, .50)], [.34, .32], 'walnut', n=11); s.belt((x, .50, .44), .335, .335, .05, .012, 'iron', n=11, tilt=(90, 0, 0)); s.tube([(x, .34, .50), (x, .34, .60)], .03, 'brass', n=5); s.tube([(x, .34, .58), (x, .26, .60)], .02, 'brass', n=4)
    for y in (1.34, 1.84):
        s.box((0, y, .20), (2.4, .04, .24), 'walnut')
        for k in range(15):
            x = -1.10 + .157 * k
            if y > 1.6 or abs(x) > .42:
                bottle(s, (x, y + .02, .20), r.uniform(.24, .36), r.uniform(.035, .055), ('bulb', 'neon', 'neon2', 'verdi', 'clay')[int(r.integers(5))])
    P = [(-.16, -.16), (.12, -.16), (.12, .14), (-.16, .14), (-.16, -.16)]; s.tube([(x, 1.58 + y, .14) for x, y in P], .018, 'neon2', n=4); s.tube([(.12, 1.66, .14), (.22, 1.64, .14), (.22, 1.50, .14), (.12, 1.48, .14)], .018, 'neon2', n=4); [s.blob((x, 1.76, .14), .05, 'neon', n=6, k=4) for x in (-.12, -.02, .08)]


@prop(F, 64, n=5)
def Shelf(s, i):
    """Shelves of pipe and plank, 2.4 x .5, 2.6 high: 0 tins and jars, 1 cogs, springs and lamps, 2 potions, 3 cloth and hats in boxes, 4 books and rolled plans. Paint, Fabric, Glow, Neon, Neon2, Pot."""
    mats(s, 99); r = np.random.default_rng(20 + i)
    for x in (-1.16, 1.16):
        for z in (.06, .46):
            s.tube([(x, 0, z), (x, 2.62, z)], .035, 'copper', n=5); s.blob((x, 2.65, z), .055, 'brass', n=5, k=3)
        s.tube([(x, 2.45, .06), (x, 2.45, .46)], .022, 'copper', n=4)
    s.box((0, 1.32, .035), (2.32, 2.5, .03), 'enam')
    for j, y in enumerate((.24, .84, 1.44, 2.02)):
        s.box((0, y, .26), (2.36, .05, .46), 'plank'); x = -1.06; top = (.55, .55, .52, .52)[j]
        while x < .98:
            if i == 0:
                k = int(r.integers(4)); w = .22; tin(s, (x + .11, y + .025, .26), .09, r.uniform(.2, .30), ('enam', 'enam2', 'verdi', 'copper')[k]) if k < 3 else bottle(s, (x + .11, y + .025, .26), .34, .07); (r.random() < .35 and k < 3) and tin(s, (x + .11, y + .30, .26), .08, .18, 'enam2')
            elif i == 1:
                k = int(r.integers(4)); w = (.36, .26, .24, .30)[k]
                if k == 0:
                    gear(s, (x + .18, y + .19, .22), .16, .06, ('brass', 'copper', 'steel')[int(r.integers(3))], 9, rot=(-14, 0, 0))
                elif k == 1:
                    s.tube([(x + .12 + .07 * math.cos(q * .9), y + .03 + .011 * q, .26 + .07 * math.sin(q * .9)) for q in range(30)], .014, 'steel', n=3)
                elif k == 2:
                    _at(s, (x + .11, y + .025, .26), lambda: (s.lathe([(.05, 0), (.06, .10)], 'brass', n=6), s.lathe([(.055, .10), (.09, .20), (.05, .32), (.01, .34)], 'bulb', n=7)))
                else:
                    s.box((x + .14, y + .10, .26), (.25, .15, .30), 'walnut'); [s.blob((x + .07 + .07 * q, y + .19, .26), .045, ('gold', 'steel', 'copper')[q], n=5, k=3) for q in range(3)]
            elif i == 2:
                h = r.uniform(.22, .42); q = r.uniform(.05, .10); w = q * 2 + .05; bottle(s, (x + q + .02, y + .025, .26), h, q, ('bulb', 'neon', 'neon2', 'bulb', 'verdi')[int(r.integers(5))]); s.blob((x + q + .02, y + .03 + h, .26), q * .45, 'walnut', n=5, k=3)
            elif i == 3:
                if r.random() < .55:
                    w = .44; n = int(r.integers(2, 5)); [s.box((x + .21, y + .06 + .09 * q, .26), (.40, .08, .34), ('enam', 'cloth', 'cream', 'verdi', 'enam2')[int(r.integers(5))], bevel=.02) for q in range(n)]
                else:
                    w = .38; _at(s, (x + .18, y + .025, .26), lambda: (s.tube([(0, 0, 0), (0, .20, 0)], .17, ('enam', 'enam2')[int(r.integers(2))], n=10), s.tube([(0, .17, 0), (0, .23, 0)], .18, 'cream', n=10)))
            else:
                w = r.uniform(.05, .10); h = r.uniform(.28, .42)
                if r.random() < .14:
                    w = .26; [s.tube([(x + .06 + .07 * (q % 3), y + .06 + .06 * (q // 3), .10), (x + .06 + .07 * (q % 3), y + .06 + .06 * (q // 3), .44)], .032, 'cream', n=6) for q in range(6)]
                else:
                    s.box((x + w / 2, y + .025 + h / 2, .26), (w * .94, h, .30), ('enam', 'cloth', 'verdi', 'hide', 'skyb', 'walnut')[int(r.integers(6))], rot=(0, 0, 9 if r.random() < .12 else 0))
            x += w + .02


@prop(F, 64, n=3)
def Till(s, i):
    """A shop's counter, 2 across, 1.05 high (you stand at +z): 0 with a cash engine, 1 glass-topped with treasure under, 2 with scales and a lamp. Paint, Fabric, Glow, Crystal."""
    mats(s, 99); s.box((0, .48, 0), (2.0, .94, .62), 'enam'); s.box((0, .06, .02), (2.04, .12, .68), 'iron'); s.box((0, 1.0, .02), (2.12, .09, .76), 'plank', bevel=.02); [s.box((x, .50, .32), (.86, .66, .03), 'enam2') for x in (-.5, .5)]; [gear(s, (x, .50, .35), .20, .04, 'brass', 10, BACK, spokes=5) for x in (-.5, .5)]; y = 1.05
    if i == 0:
        s.box((-.45, y + .17, 0), (.52, .34, .44), 'brass', bevel=.05); s.box((-.45, y + .46, -.06), (.46, .28, .20), 'brass', bevel=.05, shear=(0, -.05)); s.box((-.45, y + .47, .055), (.34, .15, .02), 'bulb'); [s.tube([(-.62 + .085 * k, y + .30 + .04 * (k % 2), .22), (-.62 + .085 * k, y + .32 + .04 * (k % 2), .28)], .028, 'cream', n=6) for k in range(5)]; s.tube(bend([(-.18, y + .15, 0), (-.08, y + .18, .02), (-.08, y + .36, .08)], 3), .018, 'steel', n=4); s.blob((-.08, y + .38, .08), .045, 'enam', n=6, k=4); s.box((-.45, y + .06, .26), (.44, .08, .10), 'walnut')
        s.box((.50, y + .03, .05), (.44, .05, .32), 'hide'); bottle(s, (.80, y, -.10), .26, .05); [s.tube([(.30 + .05 * k, y + .055 + .006 * k, .10), (.30 + .05 * k, y + .07 + .006 * k, .10)], .05, 'gold', n=8) for k in range(4)]
    elif i == 1:
        s.box((0, y - .005, .02), (1.8, .02, .52), 'glass'); [s.gem((-.75 + .25 * k, y + .09, .02 + .10 * (-1) ** k), .055, .15, ('crystal', 'gold')[k % 2], n=6, rot=(0, 0, 12 * (-1) ** k)) for k in range(7)]; [s.ringtube((-.62 + .5 * k, y + .05, .16), .05, .014, 'gold', n=9, k=3, rot=(70, 0, 0)) for k in range(3)]; _at(s, (.84, y, -.16), lambda: (s.lathe([(.09, 0), (.03, .03), (.02, .34)], 'brass', n=7), s.lathe([(.13, .32), (.06, .44)], 'enam', n=8), s.blob((0, .32, 0), (.08, .05, .08), 'bulb', n=7, k=3)))
    else:
        _at(s, (-.40, y, 0), lambda: (s.lathe([(.16, 0), (.17, .04), (.05, .08), (.03, .50)], 'brass', n=8), s.tube([(-.34, .46, 0), (0, .52, 0), (.34, .56, 0)], .02, 'brass', n=4), [(s.tube([(x, h, 0), (x - .10, h - .26, 0)], .006, 'gold', n=3), s.tube([(x, h, 0), (x + .10, h - .26, 0)], .006, 'gold', n=3), s.tube([(x, h - .28, 0), (x, h - .25, 0)], [.06, .13], 'gold', n=8)) for x, h in ((-.34, .46), (.34, .56))]))
        [s.blob((.36 + .10 * k, y + .05, .10 - .1 * (k % 2)), .055, 'gold', n=6, k=3) for k in range(3)]; bottle(s, (.82, y, -.12), .30, .05, 'neon')


@prop(F, 64, n=3)
def Bench(s, i):
    """A maker's bench, 2 x .8: 0 a clockmaker's (a big loupe on an arm, a clock with its back off), 1 a valve-blower's (sparks in glass), 2 a tinsmith's (a vice, shears, half a robot's head). Paint, Glow, Neon, Neon2."""
    mats(s, 99); s.box((0, .86, 0), (2.0, .10, .80), 'plank', bevel=.02); [s.box((q * .90, .42, p * .30), (.12, .82, .12), 'walnuty') for q in (-1, 1) for p in (-1, 1)]; s.box((0, .22, 0), (1.80, .05, .60), 'plank'); s.box((-.5, .70, .30), (.70, .20, .16), 'walnut'); s.blob((-.5, .70, .39), .035, 'brass', n=5, k=3); y = .91
    s.box((.45, .36, -.05), (.60, .24, .40), 'enam', bevel=.02); [tin(s, (-.7 + .22 * k, .245, 0), .08, .20, ('enam2', 'verdi', 'copper')[k]) for k in range(3)]
    if i == 0:
        with s.at((-.45, y + .26, -.05), (-20, 180, 0)):
            s.tube([(0, 0, .10), (0, 0, -.06)], [.28, .28], 'brass', n=14); gear(s, (-.07, .06, -.09), .13, .04, 'copper', 9); gear(s, (.12, -.07, -.09), .09, .04, 'steel', 8); s.tube([(.06 + .05 * math.cos(q * .8) * (1 - q / 26), .13 + .05 * math.sin(q * .8) * (1 - q / 26), -.10) for q in range(24)], .008, 'gold', n=3)
        s.tube(bend([(.55, y, -.28), (.50, y + .60, -.26), (.10, y + .72, .0), (-.10, y + .52, .14)], 7), .022, 'brass', n=5); s.ringtube((-.14, y + .46, .18), .13, .022, 'brass', n=12, k=4, rot=(50, 0, 0)); [s.tube([(.3 + .14 * k, y + .02, .18), (.38 + .14 * k, y + .02, .26)], .014, 'steel', n=4) for k in range(4)]; _at(s, (.78, y, -.2), lambda: (s.lathe([(.08, 0), (.08, .06)], 'iron', n=8), s.blob((0, .16, 0), (.08, .10, .08), 'bulb', n=7, k=4)))
    elif i == 1:
        for k, x in enumerate((-.62, -.12, .38)):
            h = (.52, .68, .46)[k]; _at(s, (x, y, -.08), lambda: (s.lathe([(.11, 0), (.12, .08), (.09, .10)], 'brass', n=9), s.lathe([(.10, .10), (.15, .24), (.13, h * .8), (.04, h)], 'glass', n=9), s.tube([(-.05, .1, 0), (-.05, h * .6, 0), (.05, h * .6, 0), (.05, .1, 0)], .008, 'steel', n=3)))
            [s.tube(bend([(x + .16 * math.cos(a), y + h * .55, -.08 + .16 * math.sin(a)), (x + .24 * math.cos(a + .3), y + h * .75, -.08 + .24 * math.sin(a + .3)), (x + .20 * math.cos(a + .8), y + h * .95, -.08 + .20 * math.sin(a + .8))], 3), .010, ('neon', 'neon2')[k % 2], n=3) for a in (.5, 3.4)]
        s.tube([(.74, y + .03, .16), (.96, y + .03, -.10)], .03, 'brass', n=5); s.spike((.74, y + .03, .16), (.62, y + .05, .30), .035, 'neon', n=5)
    else:
        s.box((-.70, y + .12, .24), (.20, .24, .26), 'iron', bevel=.02); s.box((-.70, y + .24, .42), (.22, .10, .08), 'iron'); s.tube([(-.70, y + .14, .40), (-.70, y + .14, .62)], .02, 'steel', n=5); s.tube([(-.80, y + .14, .60), (-.60, y + .14, .60)], .014, 'steel', n=4)
        with s.at((.10, y, -.05), (0, 14, 0)):
            s.box((0, .20, 0), (.44, .36, .36), 'enam', bevel=.06); [s.tube([(q * .11, .23, .17), (q * .11, .23, .22)], .07, 'brass', n=9) for q in (-1, 1)]; s.blob((-.11, .23, .21), .05, 'bulb', n=7, k=4); s.box((0, .08, .185), (.24, .05, .02), 'night'); s.tube([(.14, .38, 0), (.18, .60, 0)], .012, 'steel', n=4); s.blob((.18, .62, 0), .035, 'neon2', n=5, k=3); [s.tube([(q * .22, .20, 0), (q * .28, .20, 0)], .07, 'steel', n=8) for q in (-1, 1)]
        s.tube([(.55, y + .02, .22), (.88, y + .02, .02)], .018, 'enam', n=4); s.tube([(.55, y + .02, .10), (.90, y + .02, .16)], .018, 'enam', n=4); [gear(s, (.62 + .18 * k, y + .025, -.24), .08, .04, ('brass', 'copper')[k], 8, rot=(90, 0, 0)) for k in range(2)]


# ------------------------------------------------------------------ to see by
@prop(F, 64, n=3)
def StreetLamp(s, i):
    """A lamp for out of doors, 3.6 high: 0 a bent pipe with an enamel shade, 1 three bulbs on a cog, 2 a valve as tall as you on a stand. Paint, Glow, Neon."""
    mats(s, 99); s.lathe([(.26, 0), (.28, .08), (.16, .14), (.13, .42), (.09, .50)], 'iron', n=9)
    if i == 0:
        s.tube(bend([(0, .4, 0), (0, 2.6, 0), (.06, 3.4, 0), (.42, 3.62, 0), (.72, 3.36, 0)], 9), [(0, .07), (1, .05)], 'enam', n=6); _at(s, (.74, 3.1, 0), lambda: (s.lathe([(.44, 0), (.38, .10), (.10, .28), (.05, .34)], 'enam', n=10, cap0=False), dish(s, [(.05, .33), (.10, .27), (.38, .09), (.44, 0)][::-1], 'cream', 10), s.blob((0, .04, 0), (.20, .16, .20), 'bulb', n=8, k=5))); s.belt((0, 1.4, 0), .085, .085, .10, .02, 'brass', n=7); wheel(s, (0, 1.2, .07), .13, 'enam2', BACK)
    elif i == 1:
        s.tube([(0, .4, 0), (0, 3.0, 0)], [.075, .055], 'copper', n=6); gear(s, (0, 3.0, 0), .52, .09, 'brass', 12, rot=(90, 0, 0), spokes=5)
        for k in range(3):
            a = TAU * k / 3; x, z = .44 * math.sin(a), .44 * math.cos(a); s.tube([(x, 3.04, z), (x, 3.20, z)], .07, 'iron', n=6); s.blob((x, 3.36, z), (.15, .19, .15), 'bulb', n=8, k=5)
        s.blob((0, 3.16, 0), (.10, .14, .10), 'gold', n=7, k=4)
    else:
        s.lathe([(.22, .5), (.24, .9), (.20, .95)], 'brass', n=9); G = [(.17, .95), (.27, 1.4), (.27, 2.5), (.16, 2.95), (.05, 3.1)]; [s.tube([(r * math.cos(a), y, r * math.sin(a)) for r, y in G], .018, 'steel', n=4) for a in np.arange(6) * TAU / 6]; [s.ringtube((0, y, 0), .27, .018, 'steel', n=12, k=3, rot=(90, 0, 0)) for y in (1.4, 1.95, 2.5)]; s.tube([(.11 * math.cos(k * .8), 1.0 + .042 * k, .11 * math.sin(k * .8)) for k in range(40)], .035, 'neon', n=4); s.lathe([(.07, 3.08), (.09, 3.2), (.02, 3.45)], 'enam', n=7)


@prop(F, 64, n=4, ground=None)
def Pendant(s, i):
    """A light that hangs, its hook at y 0: 0 an enamel shade on 1.4 of chain, 1 a cog of six bulbs 1.6 down, 2 a cluster of valves, 3 a chandelier of pipes and gauges 2.2 across, 2 down. Paint, Glow, Neon."""
    mats(s, 99); L = (1.4, 1.6, 1.2, 2.0)[i]; s.tube([(0, 0, 0), (0, -L + .1, 0)], .022, 'iron', n=4)
    if i == 0:
        _at(s, (0, -L - .1, 0), lambda: (s.lathe([(.46, 0), (.40, .10), (.12, .26), (.06, .36)], 'enam', n=11, cap0=False), dish(s, [(.06, .35), (.12, .25), (.40, .09), (.46, 0)][::-1], 'cream', 11), s.blob((0, .02, 0), (.18, .15, .18), 'bulb', n=8, k=5)))
    elif i == 1:
        gear(s, (0, -L, 0), .80, .10, 'brass', 16, rot=(90, 0, 0), spokes=6); [s.tube([(.70 * math.sin(a), -L, .70 * math.cos(a)), (0, -L + .75, 0)], .014, 'iron', n=3) for a in np.arange(3) * TAU / 3]
        for k in range(6):
            a = TAU * (k + .5) / 6; x, z = .62 * math.sin(a), .62 * math.cos(a); s.tube([(x, -L - .04, z), (x, -L - .16, z)], .06, 'iron', n=6); s.blob((x, -L - .28, z), (.12, .15, .12), 'bulb', n=7, k=5)
    elif i == 2:
        for k in range(5):
            a = k * 2.4; r = .05 + .09 * k; h = -L + .3 - .22 * ((k * 2) % 5) / 2; x, z = r * math.sin(a), r * math.cos(a); s.tube([(0, -.4, 0), (x, h, z)], .012, 'iron', n=3); s.tube([(x, h, z), (x, h - .10, z)], .06, 'brass', n=6); _at(s, (x, h - .42, z), lambda: s.lathe([(.02, 0), (.10, .06), (.11, .20), (.05, .33)], ('bulb', 'neon', 'bulb')[k % 3], n=7))
    else:
        for r, y, n in ((1.1, -L, 10), (.62, -L + .55, 6)):
            s.ringtube((0, y, 0), r, .055, 'copper', n=24, k=5, rot=(90, 0, 0)); [s.tube([(r * math.sin(a), y, r * math.cos(a)), (0, y + .9, 0)], .020, 'brass', n=4) for a in np.arange(4) * TAU / 4]
            for k in range(n):
                a = TAU * k / n; x, z = r * math.sin(a), r * math.cos(a); s.tube([(x, y, z), (x, y + .12, z)], [.05, .09], 'brass', n=6); s.blob((x, y + .24, z), (.10, .14, .10), 'bulb', n=7, k=4)
        with s.at((0, -L - .25, 0)):
            s.lathe([(.05, -.30), (.24, -.12), (.26, .06), (.12, .22), (.06, .50)], 'brass', n=10)
        [gauge(s, .0, -L - .28, .13, -.26, 20)]


@prop(F, 64, n=3)
def TableLamp(s, i):
    """0 a diver's helmet with a light on inside, 1 a jar of slow wax, 2 a bulb held up by a hand of spanners. .5 to .7 high. Glow, Neon, Paint."""
    mats(s, 99)
    if i == 0:
        s.lathe([(.24, 0), (.26, .06), (.20, .12)], 'copper', n=10); s.blob((0, .34, 0), (.24, .25, .24), 'copper', n=11, k=7); s.tube([(0, .34, .20), (0, .34, .26)], .13, 'brass', n=11); s.blob((0, .34, .25), (.105, .105, .03), 'bulb', n=10, k=3); [s.tube([(q * .20, .36, .04), (q * .26, .36, .05)], .09, 'brass', n=9) or s.blob((q * .255, .36, .05), (.02, .065, .065), 'bulb', n=8, k=3) for q in (-1, 1)]; s.tube([(0, .58, 0), (0, .66, 0)], .05, 'brass', n=6)
    elif i == 1:
        s.lathe([(.13, 0), (.15, .10), (.08, .18), (.09, .20)], 'brass', n=9); s.lathe([(.09, .20), (.14, .34), (.10, .62), (.07, .68)], 'neon', n=9); s.lathe([(.08, .68), (.10, .72), (.03, .80)], 'brass', n=9); [s.blob((.05 * math.cos(k * 2), .30 + .11 * k, .11), (.045, .06, .02), 'cream', n=6, k=3) for k in range(3)]
    else:
        s.lathe([(.16, 0), (.17, .04), (.05, .09)], 'iron', n=9); s.tube([(0, .08, 0), (0, .30, 0)], .03, 'steel', n=5); [s.tube(bend([(0, .28, 0), (.12 * math.cos(a), .34, .12 * math.sin(a)), (.13 * math.cos(a), .50, .13 * math.sin(a))], 4), .018, 'steel', n=4) for a in np.arange(4) * TAU / 4]; s.blob((0, .50, 0), (.12, .15, .12), 'bulb', n=8, k=5); s.tube([(0, .32, 0), (0, .40, 0)], .05, 'brass', n=6)


@prop(F, 64, n=3, ground=None)
def Bulbs(s, i):
    """Bulbs on a sagging wire, from (-l, 0, 0) to (l, 0, 0): 0 5 m of it, 1 9 m, 2 14 m. Glow."""
    mats(s, 99); l, n, sag = ((2.5, 7, .45), (4.5, 12, .85), (7.0, 18, 1.4))[i]; f = lambda t: (-l + 2 * l * t, -sag * 4 * t * (1 - t), 0); s.tube([f(t) for t in np.linspace(0, 1, n + 1)], .018, 'iron', n=3)
    for k in range(n):
        x, y, z = f((k + .5) / n); s.tube([(x, y, z), (x, y - .07, z)], .035, 'iron', n=5); s.blob((x, y - .16, z), (.075, .10, .075), 'bulb', n=6, k=4)


@prop(F, 64, n=10, ground=None)
def NeonSign(s, i):
    """A shape in neon tube on a frame, about 1.6 across, its back at z 0: 0 an arrow, 1 a frothing mug, 2 a cog, 3 a bolt of lightning, 4 a star that's laughing, 5 an eye, 6 a note, 7 a fish, 8 a toadstool, 9 a pick and hammer. Neon, Neon2, Paint."""
    mats(s, 99); a_, b_ = 'neon', 'neon2'; T = lambda P, m, r=.035, z=.14: s.tube([(x, y, z) for x, y in P], r, m, n=5); O = lambda cx, cy, r, m, n=16, a0=0, a1=360: T([(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in np.linspace(a0, a1, n + 1)], m)
    s.box((0, .15, .035), (1.3, .05, .05), 'iron'); s.box((0, -.35, .035), (1.3, .05, .05), 'iron'); [s.box((q * .45, -.10, .03), (.05, .95, .05), 'iron') for q in (-1, 1)]; [s.tube([(q * .45, y, .04), (q * .45, y, .13)], .02, 'cream', n=4) for q in (-1, 1) for y in (.15, -.35)]
    if i == 0:
        T([(-.8, .16), (.2, .16), (.2, .42), (.8, 0), (.2, -.42), (.2, -.16), (-.8, -.16), (-.8, .16)], a_); T([(-.62, 0), (.40, 0)], b_)
    elif i == 1:
        T([(-.42, .26), (-.34, -.62), (.30, -.62), (.38, .26)], a_); O(.42, -.14, .26, a_, 8, 75, -80); [O(x, .34, .19, b_, 8, 0, 200) for x in (-.30, 0, .28)]; T([(-.10, -.45), (-.13, .1)], b_, .025); T([(.12, -.45), (.14, .1)], b_, .025)
    elif i == 2:
        T([(math.sin(q) * r, math.cos(q) * r) for q, r in [(TAU * (k + d) / 10, w) for k in range(10) for d, w in ((-.30, .56), (-.18, .74), (.18, .74), (.30, .56))] + [(-.30 * TAU / 10, .56)]], a_); O(0, 0, .28, b_, 14)
    elif i == 3:
        T([(.10, .85), (-.42, -.06), (-.02, -.06), (-.22, -.85), (.42, .18), (.04, .18), (.30, .85), (.10, .85)], a_); T([(-.62, .5), (-.42, .3)], b_); T([(.66, -.4), (.46, -.26)], b_)
    elif i == 4:
        T([(math.sin(q) * r, math.cos(q) * r) for q, r in [(TAU * k / 10, .80 if k % 2 == 0 else .40) for k in range(11)]], a_); [O(q * .14, .10, .05, b_, 6) for q in (-1, 1)]; O(0, -.02, .20, b_, 8, 200, 340)
    elif i == 5:
        T(bend([(-.85, 0, 0), (-.40, .42, 0), (.40, .42, 0), (.85, 0, 0)], 10)[:] and [(p[0], p[1]) for p in bend([(-.85, 0, 0), (-.40, .42, 0), (.40, .42, 0), (.85, 0, 0)], 10)], a_); T([(p[0], p[1]) for p in bend([(-.85, 0, 0), (-.40, -.42, 0), (.40, -.42, 0), (.85, 0, 0)], 10)], a_); O(0, 0, .28, b_, 14); s.blob((0, 0, .12), (.13, .13, .05), b_, n=9, k=4)
    elif i == 6:
        O(-.34, -.46, .20, a_, 10); O(.34, -.34, .20, a_, 10); T([(-.14, -.46), (-.14, .56), (.54, .72), (.54, -.34)], a_); T([(-.14, .36), (.54, .52)], b_)
    elif i == 7:
        T([(p[0], p[1]) for p in bend([(-.42, 0, 0), (0, .36, 0), (.42, .34, 0), (.84, 0, 0), (.42, -.34, 0), (0, -.36, 0), (-.42, 0, 0)], 16)], a_); T([(-.42, 0), (-.82, .36), (-.70, 0), (-.82, -.36), (-.42, 0)], a_); O(.52, .08, .06, b_, 6); [O(.18 - .22 * k, 0, .18, b_, 6, -50, 50) for k in range(2)]
    elif i == 8:
        T([(p[0], p[1]) for p in bend([(-.72, .0, 0), (-.50, .58, 0), (0, .80, 0), (.50, .58, 0), (.72, 0, 0)], 10)] + [(-.72, 0)], b_); T([(-.20, 0), (-.26, -.72), (.26, -.72), (.20, 0)], a_); [O(x, y, r, a_, 8) for x, y, r in ((-.28, .32, .11), (.18, .46, .13), (.42, .18, .07))]
    else:
        T([(-.58, -.70), (.46, .56)], a_); T([(p[0], p[1]) for p in bend([(.06, .84, 0), (.42, .66, 0), (.66, .22, 0)], 6)], b_); T([(.58, -.70), (-.38, .44)], a_); T([(-.70, .44), (-.34, .78), (-.10, .54), (-.46, .20), (-.70, .44)], b_)


# ------------------------------------------------------------------ for bare walls
@prop(F, 64, n=18, ground=None)
def WallBit(s, i):
    """Something for a bare wall: 0 a bank of gauges, 1 crossed shovels and a lamp helmet, 2 a clock with too many hands, 3 a shelf of teapots, 4 a stuffed cog-fish, 5 a rack of spanners, 6 a print of the drill, 7 a porthole with a light behind, 8 a goblin mask of scrap,
    9 bunting and a horn, 10 a noticeboard of dockets, 11 a propeller, 12 pipes with a valve on, 13 a map of the shafts, 14 a blanket of patches, 15 cogs that nearly mesh, 16 a hat rail, 17 a bell and its pull. Paint, Fabric, Glow, Neon, Neon2."""
    mats(s, 99); f = lambda: s.at((0, 0, 0), BACK)
    if i == 0:
        s.box((0, 0, .03), (1.5, .95, .06), 'walnut', bevel=.02)
        with f():
            [gauge(s, x, y, r, -.06, a) for x, y, r, a in ((-.42, .14, .26, -40), (.18, .20, .20, 10), (.56, .10, .15, 60), (.02, -.24, .17, 80), (.42, -.24, .13, -70))]
        s.tube([(-.62, -.46, .08), (-.62, -.28, .08), (-.15, -.28, .08)], .025, 'copper', n=5); s.blob((-.42, -.34, .10), .05, 'neon2', n=6, k=4)
    elif i == 1:
        for q in (-1, 1):
            s.tube([(-q * .55, -.62, .06 + .03 * q), (q * .42, .42, .06 + .03 * q)], .028, 'plank', n=5); s.slab([(-.14, -.20), (.14, -.20), (.16, .10), (0, .26), (-.16, .10)], .03, 'steel', c=(q * .56, .57, .06 + .03 * q), rot=(0, 0, -q * 43))
        s.blob((0, .02, .10), (.28, .20, .20), 'enam', n=10, k=6, shape=lambda p: vec(p[0], max(p[1], -.04), p[2])); s.tube([(0, .08, .28), (0, .08, .36)], .07, 'brass', n=8); s.blob((0, .08, .36), (.055, .055, .02), 'bulb', n=7, k=3)
    elif i == 2:
        with f():
            s.tube([(0, 0, 0), (0, 0, -.10)], [.56, .56], 'brass', n=18); s.tube([(0, 0, -.09), (0, 0, -.12)], [.48, .48], 'cream', n=18); [s.box((.40 * math.sin(a), .40 * math.cos(a), -.13), (.03, .09, .015), 'night', rot=(0, 0, -math.degrees(a))) for a in np.arange(12) * TAU / 12]
            for k, (a, l, m) in enumerate(((20, .36, 'enam'), (115, .30, 'verdi'), (200, .24, 'night'), (285, .38, 'enam2'), (330, .16, 'gold'))):
                s.box((math.sin(math.radians(a)) * l / 2, math.cos(math.radians(a)) * l / 2, -.14 - .008 * k), (.03, l, .012), m, rot=(0, 0, -a))
            s.blob((0, 0, -.18), .05, 'gold', n=7, k=4)
    elif i == 3:
        s.box((0, -.22, .15), (1.5, .05, .30), 'plank'); [s.tube([(q * .62, -.24, .24), (q * .62, -.46, .02)], .025, 'iron', n=4) for q in (-1, 1)]
        for k, x in enumerate((-.50, 0, .50)):
            m = ('enam', 'copper', 'enam2')[k]; r = (.15, .18, .14)[k]; s.blob((x, -.19 + r, .15), (r, r * .95, r * .9), m, n=9, k=6); s.blob((x, -.17 + r * 2, .15), .03, 'brass', n=5, k=3); s.tube(bend([(x + r * .8, -.20 + r, .15), (x + r * 1.5, -.16 + r, .15), (x + r * 1.7, -.10 + r * 1.6, .15)], 3), [.045, .03, .025, .02], m, n=5); s.ringtube((x - r * 1.05, -.19 + r, .15), r * .55, .018, m, n=8, k=3)
    elif i == 4:
        s.slab([(math.cos(a) * .72, math.sin(a) * .42) for a in np.linspace(0, TAU, 17)[:-1]], .05, 'walnut', c=(0, 0, .03)); s.tube([(-.42, 0, .14), (-.20, .02, .16), (.15, .02, .17), (.42, 0, .16), (.54, 0, .15)], [(0, .05), (.3, .19), (.6, .20), (.85, .14), (1, .04)], 'copper', n=9, flat=(.55, 1.0), up=(0, 0, 1)); s.slab([(0, 0), (-.26, .22), (-.18, 0), (-.26, -.22)], .03, 'brass', c=(-.42, 0, .14)); gear(s, (.0, .02, .28), .10, .03, 'gold', 8, BACK); s.blob((.36, .06, .27), .045, 'bulb', n=7, k=4); [s.box((-.05 + .12 * k, .24 - .02 * k, .15), (.09, .10, .02), 'brass', rot=(0, 0, 20)) for k in range(2)]
    elif i == 5:
        s.box((0, .34, .04), (1.5, .10, .08), 'plank'); s.box((0, -.34, .03), (1.5, .06, .06), 'plank')
        for k in range(6):
            x = -.60 + .24 * k; l = .56 - .05 * k; s.box((x, .30 - l / 2, .10), (.045, l, .02), 'steel'); s.ringtube((x, .30 - l - .03, .10), .055, .018, 'steel', n=8, k=3, arc=300, rot=(0, 0, 120)); s.tube([(x, .32, .06), (x, .32, .13)], .012, 'brass', n=4)
    elif i == 6:
        s.box((0, 0, .025), (1.0, 1.4, .05), 'brass'); s.box((0, 0, .045), (.88, 1.28, .03), 'cream'); s.box((0, .05, .066), (.09, .85, .012), 'night'); s.slab([(-.20, .20), (.20, .20), (0, -.24)], .012, 'enam', c=(0, -.44, .068)); [s.box((0, .38 - .15 * k, .076), (.30, .035, .012), 'copper', rot=(0, 0, 18)) for k in range(5)]; [s.tube([(q * .34, .52, .066), (q * .05, .56, .066)], .012, 'night', n=3) for q in (-1, 1)]; [s.tube([(q * .40, -.10, .066), (q * .06, .58, .066)], .014, 'night', n=3) for q in (-1, 1)]; s.box((0, -.10 - .46, .07), (.66, .03, .01), 'gold')
    elif i == 7:
        with f():
            s.tube([(0, 0, 0), (0, 0, -.10)], [.46, .46], 'brass', n=16); s.tube([(0, 0, -.08), (0, 0, -.12)], [.34, .34], 'bulb', n=14); [s.blob((.40 * math.cos(a), .40 * math.sin(a), -.12), .035, 'iron', n=5, k=3) for a in np.arange(8) * TAU / 8]; [s.tube([(-.34, y, -.13), (.34, y, -.13)], .02, 'iron', n=4) for y in (-.12, .12)]
    elif i == 8:
        s.slab([(-.32, -.10), (-.20, -.46), (0, -.56), (.20, -.46), (.32, -.10), (.34, .22), (.20, .44), (-.20, .44), (-.34, .22)], .10, 'copper', c=(0, 0, .10), bulge=.10); [s.slab([(0, -.10), (.46, .22), (.10, .22)], .05, 'steel', c=(q * .32, .02, .08), rot=(0, 0 if q > 0 else 180, 0)) for q in (-1, 1)]; [s.tube([(q * .15, .10, .18), (q * .15, .10, .27)], .09, 'brass', n=9) for q in (-1, 1)]; [s.blob((q * .15, .10, .26), (.065, .065, .03), 'bulb', n=8, k=3) for q in (-1, 1)]; s.spike((0, 0, .20), (0, -.16, .38), .07, 'copper', n=5, steps=1); s.box((0, -.30, .22), (.26, .06, .03), 'night'); [s.spike((x, -.30 + .03 * q, .24), (x, -.30 - .05 * q, .25), .022, 'cream', n=4, steps=1) for x, q in ((-.08, 1), (.02, -1), (.09, 1))]; bolts(s, [(q * .24, y, .17) for q in (-1, 1) for y in (.32, -.18)])
    elif i == 9:
        P = lambda t: (-.95 + 1.9 * t, .36 - .30 * 4 * t * (1 - t), .05); s.tube([P(t) for t in np.linspace(0, 1, 9)], .012, 'rope', n=3)
        for k in range(8):
            x, y, z = P((k + .5) / 8); s.mesh(np.array([(x - .10, y, z), (x + .10, y, z), (x, y - .24, z + .01), (x, y - .10, z - .015)]), [(0, 2, 1)], ('enam', 'enam2', 'cream')[k % 3], orient=False)
        horn(s, bend([(-.34, -.42, .08), (0, -.38, .10), (.22, -.30, .16)], 5), [.02, .03, .04, .06, .10, .17]); s.blob((-.38, -.43, .08), (.07, .06, .06), 'rubber', n=7, k=4)
    elif i == 10:
        s.box((0, 0, .025), (1.5, 1.05, .05), 'walnut'); s.box((0, 0, .045), (1.36, .92, .02), 'clay'); r = np.random.default_rng(4)
        for k in range(9):
            x, y = -.50 + .24 * (k % 5) + .06 * (k // 5), .22 - .40 * (k // 5); s.box((x, y, .06 + .003 * k), (r.uniform(.16, .24), r.uniform(.22, .32), .006), ('cream', 'cream', 'enam2', 'skyb')[int(r.integers(4))], rot=(0, 0, r.uniform(-9, 9))); s.blob((x, y + .11, .075), .018, ('enam', 'gold')[k % 2], n=4, k=3)
    elif i == 11:
        s.tube([(0, 0, .02), (0, 0, .20)], [.12, .09], 'brass', n=9); s.blob((0, 0, .22), (.09, .09, .10), 'gold', n=8, k=4)
        for k in range(3):
            a = TAU * k / 3 + .4
            with s.at((0, 0, .12), (0, 0, math.degrees(a))):
                s.sheet(lambda u, v: vec((u - .5) * .30 * math.sin(math.pi * min(1, .25 + v * .75)) + .05, .06 + .72 * v, (u - .5) * .16), 3, 5, .03, ('plank', 'plank')[0]); s.box((.05, .74, 0), (.20, .08, .05), 'brass')
    elif i == 12:
        s.tube(bend([(-.70, -.75, .12), (-.70, .10, .12), (-.60, .30, .12), (-.40, .34, .12), (.75, .34, .12)], 10), .075, 'copper', n=7); s.tube([(-.30, -.75, .10), (-.30, .16, .10), (.75, .16, .10)], .05, 'verdi', n=6); [s.belt((x, .34, .12), .09, .09, .08, .02, 'brass', n=7, tilt=(0, 0, 90)) for x in (-.1, .55)]; s.belt((-.70, -.30, .12), .09, .09, .08, .02, 'brass', n=7); wheel(s, (.22, .34, .18), .17, 'enam', BACK)
        with f():
            gauge(s, -.45, -.18, .17, -.06, 30)
        s.tube([(.45, .16, .10), (.45, -.02, .08)], .03, 'verdi', n=5)
    elif i == 13:
        O = [(-.95, -.55), (-.4, -.60), (.2, -.55), (.7, -.62), (.97, -.50), (.92, .1), (.98, .55), (.3, .60), (-.3, .55), (-.98, .62), (-.93, .0)]; s.slab(O, .02, 'cream', c=(0, 0, .02)); s.box((0, .05, .036), (.07, 1.0, .01), 'enam')
        for k, (x, y, r) in enumerate(((-.45, .30, .16), (.42, .20, .15), (-.35, -.10, .12), (.34, -.22, .13), (0, .40, .13), (-.1, -.38, .11))):
            s.ringtube((x, y, .036), r, .012, ('night', 'copper')[k % 2], n=12, k=3); s.tube([(x, y, .036), (0, y * .8, .036)], .008, 'night', n=3)
        s.tube([(-.8, -.42, .036), (.8, -.42, .036)], .02, 'gold', n=4); [s.box((q * .97, 0, .03), (.05, 1.25, .05), 'walnut') for q in (-1, 1)]
    elif i == 14:
        n = 5; q = 1.7 / n; M = ('enam', 'cloth', 'cream', 'verdi', 'clay', 'skyb')
        for a in range(n):
            for b in range(4):
                x, y = -.85 + q * a, .70 - q * (b + 1); w = lambda p: (*p, .03 + .015 * math.sin(p[0] * 5 + p[1] * 3)); s.mesh(np.array([w(p) for p in ((x, y), (x + q, y), (x + q, y + q), (x, y + q))]), [(0, 1, 2), (0, 2, 3)], M[(a * 2 + b * 3) % 6], orient=False); (a + b) % 2 and gear(s, (x + q / 2, y + q / 2, .055), q * .30, .015, M[(a + b * 2 + 1) % 6], 8, BACK)
        s.tube([(-.95, .74, .05), (.95, .74, .05)], .03, 'copper', n=5); [s.blob((e * .97, .74, .05), .05, 'brass', n=6, k=4) for e in (-1, 1)]
    elif i == 15:
        [gear(s, (x, y, z), r, .07, m, n, BACK, spokes=k) for x, y, z, r, m, n, k in ((-.42, .10, .06, .42, 'brass', 14, 5), (.26, -.16, .06, .32, 'copper', 11, 0), (.60, .30, .06, .24, 'steel', 9, 0), (-.05, .52, .10, .20, 'gold', 8, 0), (.02, -.50, .09, .16, 'brass', 7, 0))]
    elif i == 16:
        s.box((0, .10, .03), (1.7, .16, .06), 'plank', bevel=.01)
        for k, x in enumerate((-.62, -.20, .22, .62)):
            s.tube([(x, .08, .05), (x, .08, .18), (x, .14, .20)], .018, 'brass', n=4)
            if k != 2:
                with s.at((x, -.02, .16), (64, 0, 0)):
                    m = ('enam', 'hide', 0, 'enam2')[k]; s.lathe([(.22, -.02), (.23, .02), (.13, .04), (.12, .20), (.02, .23)], m, n=9); s.belt((0, .07, 0), .125, .125, .04, .01, 'gold', n=9)
            else:
                s.sheet(lambda u, v: vec(x + (u - .5) * .26 * (1 - .4 * math.sin(math.pi * v)), .10 - .72 * v, .16 + .03 * math.sin(u * 9 + v * 4)), 4, 5, .02, 'cloth')
    else:
        s.tube(bend([(0, .55, .02), (0, .62, .30), (0, .50, .42)], 4), .03, 'iron', n=5); _at(s, (0, .06, .42), lambda: s.lathe([(.26, 0), (.24, .05), (.17, .22), (.12, .36), (.03, .42)], 'gold', n=11)); s.blob((0, .05, .42), .05, 'iron', n=6, k=4); s.tube([(.05, .50, .42), (.30, .42, .40), (.32, -.45, .40)], .012, 'rope', n=3); s.blob((.32, -.50, .40), (.05, .07, .05), 'enam', n=6, k=4); s.box((0, .55, .02), (.22, .30, .04), 'brass')
