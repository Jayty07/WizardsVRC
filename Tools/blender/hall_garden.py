"""The castle's gardens, terraces and sky: sixteen flowers, a seat, a lamp and a curiosity for each garden, clipped beasts, balloons and birds (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from hall_grotto import SEA
from hall_life import GROW
from hall_market import FAIR
from hall_spirits import EVEN, SAGA
from hall_stars import SKY
from hall_tree import TREE
from hall_upper import FOX
from props import prop


BIG = 1.7


def beds(s, n, R, fn, high=.4, by=5, every=4.2, squash=.86, seed=0):
    """n plants over a patch R across, none taller than high: fn(k, foot, bone, rng). Three clumps lean out of step, each all of a piece (a shear: whatever touches at rest touches as it leans), their feet staying put."""
    n = max(4, math.ceil(n * .55)); high *= BIG         # (few and fat: a patch is a handful of big plain flowers, each swollen about its own foot)
    js = [s.joint('Sway%d' % k, (math.sin(k * 2.1) * R * .5, 0, math.cos(k * 2.1) * R * .5)) for k in range(3)]; r = np.random.default_rng(40 + seed); D = math.tan(math.radians(by)) * high
    for k, j in enumerate(js):
        s.move(j, every + .37 * k, None, k * .9, x=[0, D, 0, -D * .8], z=[D * .5, 0, -D * .5, 0])
    for k in range(n):
        a = k * 2.39996 + r.uniform(-.25, .25); q = R * math.sqrt((k + .55) / n); p = np.array([math.sin(a) * q, 0, math.cos(a) * q * squash]); v0 = len(s.v); fn(k, p, lean_(('Sway%d' % (int((math.degrees(a) % 360) // 120))), high / BIG), r)
        for m in range(v0, len(s.v)):
            s.v[m] = p + (np.array(s.v[m], float) - p) * BIG


def lean_(name, high):
    return lambda v: [(name, max(0.0, min(1.0, v[1] / high)))]


def stem(s, p, h, bone, lean=(0, 0), r=.008, mat='stem'):
    """A flower's stem, straight; returns where its head goes (a little of it carries on into the head)."""
    h *= .70; e = p + np.array([lean[0], h, lean[1]]); s.tube([p - [0, .02, 0], e + (e - p) * (.014 / h)], [r * 2.0, r * 1.5], mat, n=4, crease=80, bone=bone); return e


def petal(s, a, b, w, mat, bone=None, up=(0, 1, 0), dip=0.0):
    """The least that's still a leaf or a petal: a kite from a to b, seen from both sides."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; u = np.cross(d, np.array(up, float)); n = np.linalg.norm(u); u = u / n if n > 1e-6 else np.array([1., 0, 0]); m = a + d * .52 + np.array(up, float) * dip; s.mesh([a, m - u * w / 2, b, m + u * w / 2], [(0, 1, 2), (0, 2, 3), (2, 1, 0), (3, 2, 0)], mat, orient=False, bone=bone)


def fan(s, e, r, n, mat, heart='gold', face=(0, 1, 0), bone=None, cup=.2, notch=.60, core=.26, back=True):
    """An open flower, its petals one star: from both sides, with a heart."""
    f = np.array(face, float); f /= np.linalg.norm(f); u = np.cross(f, [0, 0, 1.] if abs(f[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); w = np.cross(f, u); e = np.array(e, float); ring = [e + (u * math.sin(math.pi * k / n) + w * math.cos(math.pi * k / n)) * r * (notch if k % 2 else 1) + f * r * cup * (.7 if k % 2 else 1) for k in range(2 * n)]; m = 2 * n
    s.mesh([e] + ring, [(0, 1 + (k + 1) % m, 1 + k) for k in range(m)] + ([(0, 1 + k, 1 + (k + 1) % m) for k in range(m)] if back else []), mat, orient=False, bone=bone)
    if core:
        c = [e + (u * math.sin(TAU * k / 5) + w * math.cos(TAU * k / 5)) * r * core + f * r * (cup * core + .02) for k in range(5)]; s.mesh([e + f * r * .22] + c, [t for k in range(5) for t in ((0, 1 + k, 1 + (k + 1) % 5), (0, 1 + (k + 1) % 5, 1 + k))][::1], heart, orient=False, bone=bone)


@prop('Hall', n=16, shade=False)
def Bloom(s, i):
    """A patch of one sort of flower: 0 tulips 1 poppies 2 lavender 3 daisies 4 foxgloves 5 marigolds 6 irises 7 snowdrops 8 roses 9 forget-me-nots 10 sunflowers 11 dandelions 12 alliums 13 lilies 14 snapdragons 15 moonflowers. (There are hundreds: none over 700 triangles.)"""
    GROW.on(s); s.paint('lf', 'velvet', C(('#5ab04a', '#6aa84a', '#8aa878', '#5ab83a', '#5a9a4a', '#6ab03a', '#5a9a6a', '#7ab84a', '#4a8a3a', '#5aa84a', '#5aa03a', '#6ab83a', '#6a9a5a', '#5aa85a', '#6aa84a', '#4a8a7a')[i])); U = np.array([0, 1., 0]); round_ = lambda a: np.array([math.sin(a), 0, math.cos(a)])
    pt3 = lambda c, m='velvet', **k: [s.paint('f%d' % q, m, C(x), **k) for q, x in enumerate(c)]; low = lambda k, p, n, L, w, b: [petal(s, p + U * .005, p + round_(k + TAU * m / n) * L + U * L * .55, w, 'lf', b, dip=L * .22) for m in range(n)]
    if i == 0:
        pt3(('#ff5a6a', '#ffd04a', '#f08ad8'), 'glaze')

        def one(k, p, b, r):
            e = stem(s, p, r.uniform(.30, .44), b, (r.uniform(-.04, .04), r.uniform(-.04, .04))); q = r.uniform(.038, .048); s.rings([s.ring(e + U * y, z, z, 5, phase=.5 * (m % 2)) for m, (y, z) in enumerate(((-.01, .012), (.035, q), (.075, q * 1.05), (.118, q * .78)))], 'f%d' % (k % 3), cap1=False, crease=30, bone=b); s.rings([s.ring(e + U * y, z, z, 5, phase=.5) for y, z in ((.117, q * .77), (.04, q * .3))], 'f%d' % (k % 3), cap0=False, orient=False, crease=30, bone=b); [petal(s, p, p + round_(k + 2.6 * m) * .11 + U * .25, .065, 'lf', b, dip=.02) for m in (0, 1)]
        beds(s, 12, .72, one, .60, seed=i)
    elif i == 1:
        pt3(('#ff4a3a', '#ff7a4a', '#e83a5a'))

        def one(k, p, b, r):
            e = stem(s, p, r.uniform(.30, .50), b, (r.uniform(-.06, .06), r.uniform(-.06, .06)), .007); fan(s, e, r.uniform(.075, .095), 4, 'f%d' % (k % 3), 'ink', (r.uniform(-.4, .4), 1, r.uniform(-.1, .6)), b, .42, .86); k % 2 == 0 and low(k, p, 3, .13, .035, b)
        beds(s, 13, .74, one, .60, 7, 3.4, seed=i); s.fx('petals', (0, .4, 0), n=1, spread=.5, rise=.3, colour='#ff5a4a')
    elif i == 2:
        pt3(('#8a6ae0', '#a07af0', '#7a5ad0'))

        def one(k, p, b, r):
            e = stem(s, p, r.uniform(.24, .34), b, (p[0] * .22, p[2] * .22), .006); d = np.array([p[0] * .10, 1, p[2] * .10]); s.tube([e + d * t for t in (-.02, .04, .10, .20)], [.010, .026, .022, .004], 'f%d' % (k % 3), n=4, crease=30, bone=b)
        beds(s, 17, .66, one, .60, 6, 3.8, seed=i); [petal(s, (0, 0, 0), round_(a * 1.26) * (.26 + .10 * (a % 3)) + U * (.16 + .04 * (a % 2)), .085, 'lf') for a in range(5)]; s.fx('bees', (0, .5, 0), n=1, spread=.5); s.fx('dust', (0, .4, 0), n=2, spread=.5, colour='#d8c0ff')
    elif i == 3:
        def one(k, p, b, r):
            e = stem(s, p, r.uniform(.22, .38), b, (r.uniform(-.05, .05), r.uniform(-.05, .05)), .006); fan(s, e, r.uniform(.062, .082), 7, 'white', 'gold', (r.uniform(-.3, .3), 1, r.uniform(0, .7)), b, .12, .52); k % 3 == 0 and low(k, p, 3, .12, .040, b)
        beds(s, 13, .72, one, .48, 5, 4.0, seed=i)
    elif i == 4:
        pt3(('#d86ad0', '#f09ae0', '#a85ad8'))

        def one(k, p, b, r):
            h = r.uniform(.55, .80) * .70; e = stem(s, p, h / .70, b, (r.uniform(-.03, .03), r.uniform(-.03, .03)), .011); low(k, p, 4, .22, .10, b)
            for m in range(7):
                y = h * (.42 + .085 * m); q = 1.15 - .11 * m; o = p + (e - p) * (y / h); d = round_(m * 2.4 + k); s.tube([o, o + d * .045 * q - U * .004, o + d * .082 * q - U * .042 * q], [.009, .022 * q, .034 * q], 'f%d' % (k % 3), n=4, crease=50, bone=b)
        beds(s, 5, .56, one, .90, 4, 4.6, seed=i); s.fx('bees', (0, .7, 0), n=1, spread=.4)
    elif i == 5:
        pt3(('#ff9a1a', '#ffc02a', '#f07a1a'))

        def one(k, p, b, r):
            e = stem(s, p, r.uniform(.16, .30), b, (r.uniform(-.03, .03), r.uniform(-.03, .03)), .009); q = r.uniform(.050, .066); s.rings([[e + np.array([math.sin(t) * w * (1 + .14 * (m % 2)), y + .010 * (m % 2), math.cos(t) * w * (1 + .14 * (m % 2))]) for m, t in enumerate(np.linspace(0, TAU, 9)[:-1])] for y, w in ((-.012, q * .35), (.010, q), (.040, q * .62))], 'f%d' % (k % 3), crease=20, bone=b); k % 2 == 0 and low(k, p, 4, .13, .050, b)
        beds(s, 13, .68, one, .40, 4, 4.4, seed=i)
    elif i == 6:
        pt3(('#6a5ae8', '#8a7af8', '#4a4ad0'))

        def one(k, p, b, r):
            e = stem(s, p, r.uniform(.36, .50), b, (r.uniform(-.03, .03), r.uniform(-.03, .03)), .010); [petal(s, p, p + round_(k + 2 * m) * .10 + U * r.uniform(.26, .36), .045, 'lf', b) for m in range(3)]; [(petal(s, e, e + round_(TAU * m / 3 + k) * .115 - U * .050, .080, 'f%d' % (k % 3), b, dip=.035), petal(s, e, e + round_(TAU * (m + .5) / 3 + k) * .050 + U * .115, .060, 'f%d' % ((k + 1) % 3), b, up=round_(TAU * (m + .5) / 3 + k), dip=.02), petal(s, e + U * .004, e + round_(TAU * m / 3 + k) * .070 + U * .012, .022, 'gold', b, dip=.012)) for m in range(3)]
        beds(s, 9, .66, one, .68, 4, 4.8, seed=i)
    elif i == 7:
        def one(k, p, b, r):
            a = r.uniform(0, TAU); d = round_(a); h = r.uniform(.17, .25); P = [p - U * .02, p + U * h * .85, p + U * h + d * .045, p + U * (h - .022) + d * .070]; s.tube(P, .010, 'stem', n=3, crease=80, bone=b); e = P[-1]; s.rings([s.ring(e - U * y, q, q, 5) for y, q in ((-.006, .006), (.020, .028), (.060, .022))], 'white', crease=40, bone=b); petal(s, p, p - d * .06 + U * h * .9, .030, 'lf', b, up=d)
        beds(s, 16, .64, one, .28, 6, 3.6, seed=i); s.fx('sparkle', (0, .2, 0), n=2, spread=.5, rise=.08, colour='#ffffff', size=.06)
    elif i == 8:
        s.paint('bush', 'leaves', C('#3f8a3a'), color2=C('#7ab85a'), size=.18); pt3(('#ff6a9a', '#ffd8e0', '#d8304a')); [ball(s, c, q, 'bush', n=9, k=5) for c, q in (((0, .20, 0), (.46, .30, .40)), ((.34, .14, .14), (.30, .22, .27)), ((-.36, .15, -.08), (.30, .23, .28)))]; j = s.joint('Heads', (0, 0, 0)); s.move(j, 4.6, None, tall=[1, 1.03, 1, .985])
        for k in range(12):
            q = math.sqrt((k + .5) / 12); d = round_(k * 2.4) * [q * .50, 0, q * .33]; y = .20 + .28 * math.sqrt(max(0, 1 - q * q * .9)); e = d + U * y; w = .056 + .012 * (k % 3); s.rings([[e + np.array([math.sin(t + m2 * .5) * w * f, yy, math.cos(t + m2 * .5) * w * f]) for t in np.linspace(0, TAU, 7)[:-1]] for m2, (yy, f) in enumerate(((-.05, .5), (.012, 1.0), (.045, .60), (.036, .15)))], 'f%d' % (k % 3 if k % 5 else 2), crease=30, bone=j)
        s.fx('petals', (0, .5, 0), n=1, spread=.5, rise=.4)
    elif i == 9:
        s.paint('mat', 'leaves', C('#5aa85a'), color2=C('#9ad87a'), size=.13); M = ((0, 0, .50), (.42, .12, .34), (-.40, -.10, .36), (-.12, .36, .30)); [ball(s, (x, .02, z), (r, .11, r * .85), 'mat', n=8, k=4) for x, z, r in M]; pt3(('#6ab0ff', '#8ac8ff', '#5a90f0')); j = s.joint('Tops', (0, 0, 0)); s.move(j, 4.0, None, tall=[1, 1.05, 1, .98])
        for k in range(34):
            q = .68 * math.sqrt((k + .5) / 34); x, z = math.sin(k * 2.4) * q, math.cos(k * 2.4) * q * .8; y = max(.02 + .11 * math.sqrt(1 - ((x - cx) / R_) ** 2 - ((z - cz) / (R_ * .85)) ** 2) if ((x - cx) / R_) ** 2 + ((z - cz) / (R_ * .85)) ** 2 < .92 else 0 for cx, cz, R_ in M)
            if y > .03:
                fan(s, (x, y + .012, z), .042, 5, 'f%d' % (k % 3), 'gold', (x * .6, 1, z * .6), j, .1, .62, 0, back=False); s.mesh([(x - .007, y - .05, z), (x + .007, y - .05, z), (x, y + .013, z)], [(0, 1, 2), (2, 1, 0)], 'lf', orient=False, bone=j)
        s.fx('sparkle', (0, .14, 0), n=2, spread=.5, rise=.04, colour='#c8e8ff', size=.06)
    elif i == 10:
        for k, (x, z, h) in enumerate(((-.32, -.10, 1.02), (.10, -.24, 1.22), (.40, .06, .90), (-.06, .22, .74), (-.52, .22, .58))):
            j = s.joint('Sun%d' % k, (x, 0, z)); s.move(j, 4.4 + .3 * k, None, k, x=[0, .07, 0, -.06]); b = lean_(j, h); f = s.joint('Face%d' % k, (x, h, z + .02), 'Sun%d' % k); s.look(f, 7.0, 50, 20); s.tube([(x, -.02, z), (x, h, z + .02)], .018, 'stem', n=4, crease=80, bone=b); [petal(s, (x, h * q, z + .02 * q), (x + e * .22, h * q + .06, z + .08), .13, 'lf', b, dip=.03) for q, e in ((.30, 1), (.46, -1), (.62, 1))]; r = .15 + .02 * (k % 2); fan(s, (x, h, z + .030), r, 11, 'gold', 'woodx', (0, .15, 1), f, .10, .62, 0); fan(s, (x, h, z + .034), r * .72, 9, 'cloth2', 'woodx', (0, .15, 1), f, .16, .62, 0, back=False); ball(s, (x, h, z + .040), (r * .42, r * .42, .030), 'darkx', n=8, k=3, bone=f)
        s.fx('bees', (0, 1.0, .1), n=1, spread=.4)
    elif i == 11:
        s.paint('puff', 'velvet', C('#ffffff'))

        def one(k, p, b, r):
            e = stem(s, p, r.uniform(.16, .34), b, (r.uniform(-.04, .04), r.uniform(-.04, .04)), .007); ball(s, e, r.uniform(.044, .056), 'puff', n=6, k=4, bone=b, crease=20) if k % 5 < 3 else fan(s, e, .050, 9, 'gold', 'cloth2', (0, 1, .3), b, .25, .7); k % 3 == 0 and low(k, p, 5, .16, .05, None)
        beds(s, 12, .72, one, .44, 5, 3.4, seed=i); s.fx('feathers', (0, .35, 0), n=2, spread=.6, rise=.7, size=.05, colour='#ffffff'); s.fx('dust', (0, .3, 0), n=3, spread=.6, colour='#ffffff')
    elif i == 12:
        pt3(('#b07af0', '#d89af8', '#8a5ae0'), 'fur')

        def one(k, p, b, r):
            h = r.uniform(.48, .86); e = stem(s, p, h, b, (r.uniform(-.03, .03), r.uniform(-.03, .03)), .010); q = r.uniform(.075, .105); ball(s, e + U * q * .7, q, 'f%d' % (k % 3), n=8, k=5, bone=b, crease=20); low(k, p, 4, .20, .045, None)
        beds(s, 8, .60, one, 1.10, 5, 4.2, seed=i); s.fx('sparkle', (0, .7, 0), n=2, spread=.4, rise=.2, colour='#e8c8ff')
    elif i == 13:
        pt3(('#ffb08a', '#fff0e0', '#ff9ab0'))

        def one(k, p, b, r):
            h = r.uniform(.42, .62); d = round_(r.uniform(0, TAU)); e = stem(s, p, h, b, tuple((d * .06)[[0, 2]]), .010); f = d * .8 + U * .55; f /= np.linalg.norm(f); u = np.cross(f, U); u /= np.linalg.norm(u); w = np.cross(u, f)
            for m, t in enumerate(np.linspace(0, TAU, 7)[:-1]):
                o = u * math.cos(t) + w * math.sin(t); petal(s, e, e + f * .080 + o * .105, .062, 'f%d' % (k % 3), b, up=f, dip=.022)
            s.tube([e, e + f * .11], [.004, .010], 'gold', n=3, bone=b); [petal(s, p + (e - p) * q, p + (e - p) * q + U * .07 + round_(q * 19 + k) * .16, .040, 'lf', b, dip=.02) for q in (.12, .28, .44, .60)]
        beds(s, 9, .62, one, .85, 4, 4.8, seed=i)
    elif i == 14:
        pt3(('#ff7a8a', '#ffc04a', '#ff9ad0'))
        for k in range(4):
            a, q = k * 2.4, .54 * math.sqrt((k + .5) / 4); x, z = math.sin(a) * q, math.cos(a) * q * .8; h = .46 + .20 * ((k * .618) % 1); j = s.joint('Dragon%d' % k, (x, 0, z)); s.move(j, 4.0 + .2 * k, None, k, x=[0, .05, 0, -.05]); b = lean_(j, .85); s.tube([(x, -.02, z), (x, h, z)], [.026, .014], 'stem', n=4, crease=80, bone=b); low(k, np.array([x, 0, z]), 4, .24, .085, b)
            for m in range(4):
                w = 2.1 - .30 * m; o = np.array([x, h * (.46 + .17 * m), z]); d = round_(m * 2.4 + k); ball(s, o + d * .022 * w, (.032 * w, .026 * w, .032 * w), 'f%d' % (k % 3), n=5, k=3, bone=b); petal(s, o + d * .036 * w, o + d * .074 * w - U * .022 * w, .046 * w, 'f%d' % ((k + 1) % 3), b, dip=.010)
        s.fx('pops', (0, .5, 0), n=1, spread=.4, near=2.0, size=.10, colour='#ffb0c0')
    else:
        s.paint('mf', 'glow', C('#c8dcff'), hot=C('#ffffff'), cool=C('#8aa8f0'), glow=.55)

        def one(k, p, b, r):
            e = stem(s, p, r.uniform(.24, .46), b, (r.uniform(-.05, .05), r.uniform(-.05, .05)), .008, 'lf'); fan(s, e, r.uniform(.090, .115), 5, 'mf', 'gold', (r.uniform(-.4, .4), 1, r.uniform(0, .5)), b, .30, .72, .18); low(k, p, 3, .16, .080, b)
        beds(s, 10, .68, one, .60, 5, 4.6, seed=i); s.fx('halo', (0, .35, 0), size=2.0, alpha=.34, colour='#b0c8ff'); s.fx('moths', (0, .6, 0), n=1, spread=.5, colour='#d0e0ff')


@prop('Hall', n=4, shade=False)
def Grasses(s, i):
    """0 feather grass 1 ferns 2 clover 3 bulrushes."""
    GROW.on(s); s.paint('lf', 'leaf' if i == 1 else 'velvet', C(('#a8b85a', '#4a9a3a', '#4aa84a', '#6a9a4a')[i]), **(dict(color2=C('#a0d860')) if i == 1 else {})); U = np.array([0, 1., 0]); round_ = lambda a: np.array([math.sin(a), 0, math.cos(a)])
    if i == 0:
        s.paint('plume', 'fur', C('#fff0d0'))

        def one(k, p, b, r):
            e = stem(s, p * .3, r.uniform(.60, .86), b, (p[0] * .9, p[2] * .9), .006, 'lf'); d = np.array([p[0] * .35, .18, p[2] * .35]); s.tube([e - d * .05, e + d * .5, e + d], [.008, .030, .004], 'plume', n=4, bone=b); [petal(s, p * .2, p * (.7 + .3 * m) + U * r.uniform(.30, .55), .026, 'lf', b, dip=.05) for m in (0, 1, 2)]
        beds(s, 11, .50, one, 1.15, 8, 3.6); s.fx('dust', (0, .8, 0), n=2, spread=.4, colour='#fff0c0')
    elif i == 1:
        fronds(s, (0, 0, 0), 8, .72, .24, 'lf', 'Fern', None, .55, 2, lean_=6)
    elif i == 2:
        s.paint('mat', 'leaves', C('#4aa84a'), color2=C('#8ad87a'), size=.13); [ball(s, (x, .005, z), (r, .055, r * .85), 'mat', n=8, k=4) for x, z, r in ((0, 0, .46), (.38, .16, .32), (-.36, -.14, .34))]; s.paint('ck', 'fur', C('#f0d0f8'))

        def one(k, p, b, r):
            e = stem(s, p, r.uniform(.12, .20), b, (0, 0), .006)
            if k % 4 == 3:
                ball(s, e + U * .012, .030, 'ck', n=6, k=4, bone=b); return
            n = 4 if k == 6 else 3; [petal(s, e, e + round_(TAU * m / n + k) * .075 + U * .020, .072, 'lf', b, dip=.006) for m in range(n)]
        beds(s, 17, .66, one, .26, 5, 4.0); s.fx('sparkle', (0, .16, 0), n=1, spread=.4, rise=.02, colour='#d8ffb0', size=.08)
    else:
        s.paint('tail', 'velvet', C('#7a4a2a'))

        def one(k, p, b, r):
            e = stem(s, p * .5, r.uniform(.85, 1.2), b, (p[0] * .3, p[2] * .3), .009); s.tube([e - U * .01, e + U * .02, e + U * .15, e + U * .17], [.008, .026, .026, .008], 'tail', n=6, bone=b); s.tube([e + U * .16, e + U * .23], [.004, .002], 'stem', n=3, bone=b); [petal(s, p * .4, p * (.6 + .5 * m) + round_(k + m) * .06 + U * r.uniform(.6, 1.0), .034, 'lf', b, dip=.03) for m in (0, 1, 2)]
        beds(s, 6, .34, one, 1.5, 3, 4.6); s.fx('fireflies', (0, .9, 0), n=2, spread=.4)


HEART = [(0, -1), (.52, -.40), (.98, .18), (.92, .66), (.52, .88), (.14, .70), (0, .48), (-.14, .70), (-.52, .88), (-.92, .66), (-.98, .18), (-.52, -.40)]


# ------------------------------------------------------------------ seats: 0 a log and its hedgehog 1 a snail 2 a wheelbarrow 3 half a boat 4 a tortoise 5 a stone dragon 6 a leaf 7 toadstools
@prop('Hall', n=8, solid=.85, sit=[(-.42, .02, 0, .50), (.42, .02, 0, .50)])
def GardenSeat(s, i):
    """A garden bench for two that was something else first, or still is."""
    W = (GROW, FAIR, FOX, SEA, GROW, SAGA, TREE, EVEN)[i]; W.on(s)
    if i == 0:
        s.tube([(-.86, .26, 0), (-.40, .25, .01), (.10, .27, 0), (.86, .25, 0)], [.235, .240, .232, .245], 'woodt', n=13, crease=60, flat=(1, .95)); [ball(s, (q * .87, .258, 0), (.022, .20, .20), 'pale' + 'x', n=13, k=5) for q in (-1, 1)]; s.paint('moss', 'velvet', C('#6ab04a')); block(s, (0, .465, .02), (1.50, .055, .34), 'moss', .02); [s.tube([(q * .52, .16, .10), (q * .56, 0, .22)], [.09, .11], 'woodt', n=8) for q in (-1, 1)]; [s.tube([(q * .52, .16, -.10), (q * .56, 0, -.22)], [.09, .11], 'woodt', n=8) for q in (-1, 1)]
        s.tube([(.50, .34, -.10), (.62, .56, -.20), (.60, .72, -.24)], [.075, .055, .045], 'woodt', n=8); [blade(s, (.60, .70, -.24), (.60 + q * .16, .84, -.22), .10, 'leaf', .15, n=3) for q in (-1, 0, 1)]; fur(s, 'spine', '#6a4a34', freq=9.); s.paint('face', 'fur', C('#f0d8b0')); b = s.joint('Hog', (0, .48, -.10)); breathe(s, b, 3.4, .07); ball(s, (0, .565, -.10), (.13, .095, .10), 'spine', n=12, k=8, bone=b, crease=20); [s.tube([(math.sin(a) * .11 * math.cos(e), .565 + math.sin(e) * .085, -.10 + math.cos(a) * .085 * math.cos(e)), (math.sin(a) * .165 * math.cos(e), .575 + math.sin(e) * .135, -.10 + math.cos(a) * .135 * math.cos(e))], [.012, .001], 'spine', n=4, bone=b) for a in np.linspace(.9, TAU - .9, 9) for e in (.25, .8)]; ball(s, (0, .540, -.005), (.055, .048, .050), 'face', n=9, k=6, bone=b); ball(s, (0, .540, .048), .013, 'nose', n=6, k=4, bone=b); [s.tube([(q * .030 - .012, .560, .033), (q * .030 + .012, .560, .033)], .004, 'ink', n=4, bone=b) for q in (-1, 1)]; s.fx('zzz', (0, .72, -.05), n=2, rise=.4); s.fx('leaves', (.6, .8, -.2), n=1, spread=.2, rise=.4)
    elif i == 1:
        s.paint('slug', 'velvet', C('#f0c890')); s.paint('shellp', 'shell', C('#e87a9a'), color2=C('#fff0c0')); s.tube([(-1.02, .035, 0), (-.70, .10, 0), (-.10, .14, 0), (.55, .14, 0), (.82, .26, 0), (.92, .46, 0), (.95, .62, 0)], [.03, .10, .14, .14, .13, .115, .125], 'slug', n=13, crease=80, flat=(1, 1.0))
        block(s, (-.10, .035, 0), (1.60, .07, .56), 'slug', .030); block(s, (0, .30, 0), (1.36, .30, .46), 'shellp', .10); cushion(s, (0, .455, .02), (1.40, .10, .52), 'cloth', power=5.0, pipe='pipe'); curlx = [((math.cos(t) * (.40 - .055 * t)) - .02, .82 + math.sin(t) * (.40 - .055 * t), -.24) for t in np.linspace(-1.5, 5.2, 30)]; s.tube(curlx, [(0, .115), (1, .045)], 'shellp', n=9, crease=80); s.tube([(-.45, .42, -.22), (.45, .42, -.22)], .10, 'shellp', n=9)
        for k, q in enumerate((-1, 1)):
            j = s.joint('Horn%d' % k, (.97, .70, q * .06)); s.move(j, 3.4 + .4 * k, None, k, rx=[0, q * 9, 0, q * -5], tall=[1, 1.05, 1, .96]); s.tube([(.95, .58, q * .05), (1.00, .86, q * .11)], [.026, .014], 'slug', n=6, bone=j); ball(s, (1.00, .88, q * .11), .040, 'eyew', n=9, k=6, bone=j); ball(s, (1.028, .885, q * .11 + .012), .022, 'ink', n=7, k=5, bone=j)
        s.tube(bend([(1.045, .57, -.07), (1.075, .54, 0), (1.045, .57, .07)], 5), .008, 'nose', n=4); s.fx('sparkle', (-.9, .05, 0), n=3, spread=.3, rise=.03)
    elif i == 2:
        board(s, [(-.86, .30), (.70, .30), (.98, .74), (-.80, .74)], .04, 'planky', (0, 0, .36), (0, 0, 0), .008); board(s, [(-.86, .30), (.70, .30), (.98, .74), (-.80, .74)][::1], .04, 'planky', (0, 0, -.36), (0, 0, 0), .008); s.mesh([(-.86, .31, -.36), (.70, .31, -.36), (.70, .31, .36), (-.86, .31, .36)], [(0, 3, 2, 1), (0, 1, 2, 3)], 'woodx', orient=False); s.mesh([(.70, .31, -.36), (.97, .73, -.36), (.97, .73, .36), (.70, .31, .36)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'woody', orient=False); [s.tube([(-1.30, .56, q * .30), (-.80, .42, q * .33), (.60, .20, q * .26), (.98, .21, q * .10)], .026, 'darkx', n=7) for q in (-1, 1)]; [s.tube([(-.62, .38, q * .33), (-.70, 0, q * .38)], .028, 'darkt', n=7) for q in (-1, 1)]
        w = s.joint('Wheel', (.98, .21, 0)); s.move(w, 8.0, .6, rz=[0, 5, -4, 0]); s.ringtube((.98, .21, 0), .19, .022, 'iron', n=18, k=6, crease=80, bone=w); [s.tube([(.98, .21, 0), (.98 + math.sin(a) * .185, .21 + math.cos(a) * .185, 0)], .012, 'darkt', n=5, bone=w) for a in np.linspace(0, TAU, 7)[:-1]]; s.tube([(.98, .21, -.11), (.98, .21, .11)], .022, 'iron', n=7, bone=w); cushion(s, (-.06, .415, 0), (1.44, .22, .62), 'cloth', power=5.0, pipe='pipe'); pillow(s, (-.62, .575, -.12), (.34, .30, .14), 'cloth2', (-14, 20, 8), pipe='pipe'); y = pot(s, 'cup', .10, .16, 'pot', (.62, .52, -.18), n=12); s.tube([(.62, .33, -.18), (.62, .54, -.18)], .07, 'pot', n=10); j = s.joint('Posy', (.62, y, -.18)); s.move(j, 3.8, None, rz=[0, 7, 0, -7]); [(s.tube([(.62, y - .01, -.18), (.62 + math.sin(a) * .10, y + .20, -.18 + math.cos(a) * .10)], .006, 'stem', n=4, bone=j), flower(s, (.62 + math.sin(a) * .10, y + .20, -.18 + math.cos(a) * .10), .055, 6, ('petal', 'gold')[k % 2], 'cloth', (math.sin(a), 1, math.cos(a)), j)) for k, a in enumerate(np.linspace(0, TAU, 6)[:-1])]; s.fx('bees', (.62, y + .3, -.1), n=1, spread=.3)
    elif i == 3:
        s.paint('hull', 'oak', C('#4a9aa8'), planks=8); Z = np.linspace(0, 1, 7); sec = lambda t, o=0.0: [(math.sin(a) * (.86 - o) * (1 - t ** 2.4) ** .8, .10 + t * 1.75, .30 - math.cos(a) * (.62 - o) * (1 - .35 * t * t) + .30 * t * t) for a in np.linspace(-1.57, 1.57, 11)]; s.rings([sec(t) for t in Z], 'hull', closed=False, cap0=False, cap1=False, orient=False, crease=70); s.rings([sec(t, .035)[::-1] for t in Z], 'hull', closed=False, cap0=False, cap1=False, orient=False, crease=70); [s.tube([sec(t)[k] for t in Z], .034, 'trim', n=6, crease=80) for k in (0, 10)]; s.tube([sec(t)[5] for t in Z], .035, 'darkt', n=6); s.tube([sec(0)[k] for k in range(11)], .034, 'trim', n=6, crease=80)
        block(s, (0, .40, .06), (1.60, .05, .46), 'woodx', .010); block(s, (0, .20, .26), (1.56, .40, .04), 'hull', .006); cushion(s, (0, .455, .06), (1.44, .10, .44), 'cloth', power=5.0, pipe='pipe'); [pillow(s, (q * .48, .62, -.10), (.34, .30, .13), ('cloth2', 'accent')[q > 0], (-14, 0, q * 9), pipe='pipe') for q in (-1, 1)]; j = s.joint('Lamp', (0, 1.85, .59)); wag(s, j, 'rz', 8, 3.2); s.tube([(0, 1.86, .59), (0, 1.60, .59)], .006, 'brass', n=4, bone=j); turned(s, [(.05, 1.34), (.075, 1.37), (.080, 1.50), (.05, 1.57), (.02, 1.62)], 'pane', (0, 0, .59), n=10, bone=j); lit(s, (0, 1.46, .61), 1.5, j); s.fx('bubbles', (0, .6, .3), n=3, spread=.6, rise=.8); s.tube([(.70, .10, .32), (.80, .0, .36)], .03, 'darkt', n=5)
    elif i == 4:
        s.paint('tort', 'scales', C('#8aa85a')); s.paint('shl', 'masonry', C('#a87a4a')); s.rings([s.ring((0, y, 0), a, b, 22) for y, a, b in ((.14, .74, .40), (.20, .82, .46), (.30, .80, .45), (.42, .70, .38))], 'shl', crease=60); s.rings([s.ring((0, y, 0), a, b, 22) for y, a, b in ((.10, .60, .32), (.15, .76, .42))], 'pale' + 'x', crease=60); cushion(s, (0, .455, .02), (1.32, .11, .60), 'cloth', power=3.0, pipe='pipe'); [s.tube([(q * .52, .20, z), (q * .66, .07, z * 1.25), (q * .70, .0, z * 1.35)], [.11, .10, .115], 'tort', n=9, crease=80) for q in (-1, 1) for z in (-.30, .30)]; h = s.joint('Neck', (.72, .24, 0)); s.move(h, 7.0, 2.6, .4, x=[0, .0, -.12, -.12, .02, 0]); s.look(s.joint('Head', (.98, .40, 0), 'Neck'), 5., 40, 20); s.tube([(.62, .24, 0), (.86, .28, 0), (.98, .40, 0)], [.10, .085, .08], 'tort', n=9, crease=80, bone=h)
        with s.at((0, 0, 0), bone='Head'):
            ball(s, (1.03, .44, 0), (.135, .105, .105), 'tort', n=12, k=8); [ball(s, (1.07, .475, q * .080), (.032, .032, .022), 'eyew', n=9, k=5) for q in (-1, 1)]; [ball(s, (1.085, .478, q * .096), (.015, .017, .010), 'ink', n=7, k=4) for q in (-1, 1)]; s.tube(bend([(1.12, .405, -.075), (1.168, .400, 0), (1.12, .405, .075)], 5), .007, 'nose', n=4); s.paint('strawh', 'straw', C('#f0d070')); turned(s, [(.17, 0), (.175, .010), (.085, .022), (.080, .075), (0, .090)], 'strawh', (1.01, .535, 0), n=16); s.belt((1.01, .563, 0), .088, .088, .024, .006, 'cloth', n=14)
        s.tube([(-.78, .20, 0), (-.94, .12, 0), (-1.02, .10, .04)], [.05, .030, .006], 'tort', n=7); s.fx('hearts', (1.05, .70, 0), n=1, near=2.0)
    elif i == 5:
        s.paint('drs', 'stone', C('#a8a0b8')); s.paint('mossy', 'velvet', C('#7ab05a')); s.tube([(-.92, .20, -.05), (-.50, .23, 0), (.10, .24, 0), (.62, .23, 0)], [.17, .235, .24, .20], 'drs', n=13, crease=60); block(s, (0, .44, .02), (1.42, .07, .46), 'drs', .02); cushion(s, (0, .485, .02), (1.36, .07, .44), 'cloth', power=6.0, pipe='pipe'); [s.tube([(x, .24, z * .5), (x + .02, .10, z), (x + .09, .035, z * 1.15)], [.10, .075, .055], 'drs', n=8) for x in (-.55, .52) for z in (-.24, .24)]; n = s.joint('Neck', (.62, .24, 0)); s.move(n, 6.0, None, rz=[0, 2.0, 0, -1.5]); s.tube(bend([(.56, .24, 0), (.86, .34, 0), (.98, .60, 0), (.94, .84, 0)], 8), [(0, .17), (.6, .115), (1, .095)], 'drs', n=11, crease=70, bone=n); hd = s.joint('Head', (.95, .88, 0), 'Neck'); s.look(hd, 5., 40, 18)
        with s.at((.95, .88, 0), (0, 90, 0), bone=hd):
            ball(s, (0, .02, .02), (.115, .100, .125), 'drs', n=11, k=7); s.tube([(0, .0, .10), (0, -.02, .25)], [.080, .058], 'drs', n=9, flat=(1.1, .85)); [ball(s, (q * .055, .060, .095), .026, 'glow', n=8, k=5) for q in (-1, 1)]; [ball(s, (q * .058, .060, .115), .012, 'ink', n=6, k=4) for q in (-1, 1)]; [s.tube([(q * .055, .09, -.02), (q * .095, .20, -.12)], [.030, .004], 'drs', n=6) for q in (-1, 1)]; [ball(s, (q * .024, .0, .252), .012, 'ink', n=5, k=3) for q in (-1, 1)]; s.fx('smoke', (0, .0, .32), n=2, rise=.35, size=.12, spread=.03)
        t = s.joint('Tail', (-.90, .20, -.05)); s.move(t, 3.6, None, ry=[0, 12, 0, -10]); s.tube(bend([(-.86, .20, -.05), (-1.10, .13, .04), (-1.18, .07, .26), (-1.02, .06, .44)], 9), [(0, .15), (1, .022)], 'drs', n=9, crease=70, bone=t); s.tube([(-1.04, .06, .42), (-.90, .06, .50)], [.05, .004], 'drs', n=5, flat=(1.4, .5), bone=t); [s.tube([(x, .46, -.20), (x, .62 + .03 * (k % 2), -.27)], [.055, .006], 'drs', n=5, flat=(1.3, .6)) for k, x in enumerate((-.62, -.36, -.10, .16, .42))]; [ball(s, (x, y, z), (.12, .03, .07), 'mossy', n=9, k=4) for x, y, z in ((-.80, .335, .06), (.60, .40, .06))]
    elif i == 6:
        s.paint('big', 'leaf', C('#5ab84a'), color2=C('#c0f080')); j = s.joint('Leaf', (0, .40, 0)); s.move(j, 5.0, None, rz=[0, 1.6, 0, -1.6]); n = 9; R_ = []
        for u in np.linspace(-1, 1, 13):
            w = .52 * (1 - abs(u) ** 2.6) + .015; y = .43 + .42 * abs(u) ** 2.4; R_.append([(u * 1.12, y + .16 * (v * w / .52) ** 2 * 1.4 + (.34 * max(0, -v) ** 2 * (1 - u * u)), v * w + .02) for v in np.linspace(-1, 1, n)])
        s.rings(R_, 'big', closed=False, cap0=False, cap1=False, orient=False, crease=80, bone=j); s.rings([[(x, y - .030, z) for x, y, z in r][::-1] for r in R_], 'big', closed=False, cap0=False, cap1=False, orient=False, crease=80, bone=j); s.tube([(r[n // 2][0], r[n // 2][1] - .012, r[n // 2][2]) for r in R_], .024, 'stem', n=6, crease=80, bone=j)
        for q in (-1, 1):
            s.tube(bend([(q * .62, 0, -.06), (q * 1.02, .22, -.10), (q * 1.28, .62, -.04), (q * 1.20, .98, .02), (q * 1.10, .84, .02)], 9), [(0, .060), (1, .022)], 'stem', n=9, crease=80); [blade(s, (q * 1.10, .30, -.08), (q * (1.10 + .30 * e), .52, .10 * e), .14, 'leaf', .2, n=3) for e in (1, -.5)]; turned(s, [(.16, 0), (.12, .05), (.05, .08)], 'stem', (q * .62, 0, -.06), n=10)
        s.tube([(0, .39, 0), (.02, .20, -.02), (0, 0, 0)], [.050, .045, .075], 'stem', n=9); s.paint('ldy', 'glaze', C('#e8303a')); l = s.joint('Lady', (.70, .62, .10), 'Leaf'); s.move(l, 9.0, None, ry=[0, 30, -20, 0], tall=[1, 1, 1, 1]); ball(s, (.70, .615, .10), (.055, .042, .060), 'ldy', n=9, k=6, bone=l); ball(s, (.70, .612, .155), (.028, .026, .022), 'ink', n=7, k=5, bone=l); [ball(s, (.70 + x, .648, .10 + z), (.012, .006, .012), 'ink', n=6, k=3, bone=l) for x, z in ((-.024, .02), (.024, .02), (0, -.022))]; s.fx('drips', (1.12, .84, .02), n=1, rise=.5, spread=.01); s.fx('fireflies', (0, .8, 0), n=3, spread=.8)
    else:
        s.paint('cap0', 'velvet', C('#e8503a'), motif='dots', motif_size=.17, motif_color='#fff8ec'); s.paint('cap1', 'velvet', C('#e8b03a'), motif='dots', motif_size=.15, motif_color='#fff8ec'); s.paint('stalkm', 'fur', C('#fff0d8'))
        for k, q in enumerate((-1, 1)):
            j = s.joint('Cap%d' % k, (q * .44, .34, 0)); s.press(j, .16) if hasattr(s, 'press') and False else s.move(j, 4.6 + .5 * k, None, k, tall=[1, 1.03, 1, .98]); s.rings([s.ring((q * .44, y, 0), r, r, 16) for y, r in ((0, .20), (.05, .155), (.24, .13), (.36, .15))], 'stalkm', crease=80); s.rings([s.ring((q * .44, y, .02), r, r * .98, 20) for y, r in ((.34, .14), (.33, .40), (.38, .435), (.45, .36), (.50, .16), (.508, .02))], 'cap%d' % k, crease=60, bone=j)
        for k, (x, z, h, r) in enumerate(((-.98, -.12, .26, .13), (1.00, .10, .34, .15), (.02, -.30, .78, .24))):
            j = s.joint('Little%d' % k, (x, 0, z)); s.move(j, 3.6 + .4 * k, None, k, rz=[0, 3, 0, -3]); s.tube([(x, -.01, z), (x, h, z)], [r * .42, r * .28], 'stalkm', n=8, bone=j); s.rings([s.ring((x, h + y, z), w, w, 14) for y, w in ((.0, r * .3), (-.01, r * .96), (.03, r), (.10, r * .62), (.13, r * .05))], 'cap%d' % (k % 2), crease=60, bone=j)
        s.fx('dust', (0, .6, 0), n=5, spread=.9, colour='#ffe8b0'); s.fx('fireflies', (0, .7, 0), n=2, spread=.8)


# ------------------------------------------------------------------ lamps for the long walks: 0 a heron 1 a snowdrop 2 a hare on a bulrush 3 a hung moon
@prop('Hall', n=4, solid=.5)
def WalkLamp(s, i):
    """A tall lamp for a walk, about 3.4 m."""
    W = (EVEN, SKY, FOX, SKY)[i]; W.on(s)
    if i == 0:
        s.paint('verd', 'gilt', C('#6ab8a0')); boulder(s, (0, .10, 0), (.42, .16, .36), 'rock', 3); [s.tube([(q * .06, .20, 0), (q * .05, 1.10, -.02), (q * .05, 1.16, -.02), (q * .04, 1.70, .02)], [.022, .018, .026, .030], 'gold', n=6) for q in (-1, 1)]; [s.tube([(q * .06, .235, 0), (q * .06 + e, .225, .16)], [.016, .008], 'gold', n=5) for q in (-1, 1) for e in (-.05, 0, .05)]; b = s.joint('Bird', (0, 1.70, 0)); breathe(s, b, 5.0, .02); s.tube([(0, 1.62, -.52), (0, 1.76, -.30), (0, 1.92, .0), (0, 2.02, .22)], [.03, .15, .22, .13], 'verd', n=12, crease=80, bone=b); [s.tube([(q * .15, 1.98, .10), (q * .20, 1.82, -.20), (q * .10, 1.60, -.62)], [.09, .13, .02], 'verd', n=8, flat=(.5, 1.1), bone=b) for q in (-1, 1)]
        h = s.joint('Neck', (0, 2.04, .22), 'Bird'); s.move(h, 6.0, None, rx=[0, 2.5, 0, -2.0], ry=[0, 6, 0, -6]); s.tube(bend([(0, 1.98, .16), (0, 2.26, .40), (0, 2.62, .24), (0, 2.96, .30), (0, 3.10, .46)], 12), [(0, .115), (.4, .065), (1, .060)], 'verd', n=9, crease=80, bone=h); ball(s, (0, 3.13, .50), (.075, .070, .11), 'verd', n=10, k=7, bone=h); s.tube([(0, 3.12, .58), (0, 3.06, .94)], [.036, .008], 'gold', n=7, bone=h); [ball(s, (q * .062, 3.155, .54), .018, 'glow', n=7, k=5, bone=h) for q in (-1, 1)]; [s.tube([(q * .02, 3.18, .44), (q * .05, 3.22, .16), (q * .04, 3.14, -.06)], [.018, .012, .002], 'verd', n=4, bone=h) for q in (-1, 1)]
        l = s.joint('Lantern', (0, 3.08, .84), h); wag(s, l, 'rx', 9, 3.4); s.tube([(0, 3.09, .84), (0, 2.90, .84)], .007, 'gold', n=4, bone=l); turned(s, [(.03, 2.92), (.12, 2.86), (.13, 2.84), (.11, 2.83)], 'gold', (0, 0, .84), n=10, bone=l); turned(s, [(.06, 2.50), (.10, 2.54), (.115, 2.68), (.10, 2.84)], 'pane', (0, 0, .84), n=10, bone=l); turned(s, [(.02, 2.44), (.07, 2.49), (.075, 2.52)], 'gold', (0, 0, .84), n=10, bone=l); lit(s, (0, 2.68, .84), 3.4, l, .46); s.fx('moths', (0, 2.7, .84), n=2, spread=.35)
    elif i == 1:
        s.paint('gr', 'leaf', C('#4a9a6a'), color2=C('#a0e0a0')); s.paint('bellg', 'glow', C('#eaf4ff'), hot=C('#ffffff'), cool=C('#a8c8f8'), glow=.6); turned(s, [(.30, 0), (.26, .06), (.12, .12), (.07, .20)], 'stone', n=16); [blade(s, (math.sin(a) * .06, .10, math.cos(a) * .06), (math.sin(a) * .36, 1.0 + .3 * (k % 2), math.cos(a) * .36), .17, 'gr', .15, n=5) for k, a in enumerate(np.linspace(0, TAU, 6)[:-1])]
        for k, (a, h, r) in enumerate(((.4, 3.3, .62), (2.6, 2.75, .54), (4.6, 2.3, .46))):
            j = s.joint('Stem%d' % k, (0, .1, 0)); s.move(j, 5.0 + .6 * k, None, k, rz=[0, 1.2, 0, -1.2]); d = np.array([math.sin(a), 0, math.cos(a)]); P = bend([(0, .10, 0), d * .04 + [0, h * .6, 0], d * r * .35 + [0, h, 0], d * r * .85 + [0, h + .02, 0], d * r + [0, h - .20, 0]], 13); s.tube(P, [(0, .050), (.6, .032), (1, .014)], 'gr', n=8, crease=80, bone=j); b = s.joint('Bell%d' % k, P[-1], j); wag(s, b, 'rz', 6, 3.0 + .5 * k); e = np.array(P[-1]); ball(s, e, .035, 'gr', n=8, k=5, bone=b); [blade(s, e + [0, .01, 0], e + np.array([math.sin(t) * .19, -.40, math.cos(t) * .19]), .24, 'bellg', -.30, b, n=5, fold=.35) for t in np.linspace(0, TAU, 4)[:-1] + a]; s.rings([s.ring(e - [0, y, 0], q, q, 10) for y, q in ((.0, .03), (.10, .09), (.22, .085))], 'bellg', crease=70, bone=b); s.tube([e - [0, .2, 0], e - [0, .30, 0]], [.02, .034], 'gold', n=6, bone=b); lit(s, e - [0, .26, 0], 2.6, b, .42)
        s.fx('sparkle', (0, 2.4, 0), n=4, spread=.6, rise=.8, colour='#e8f4ff'); s.fx('fireflies', (0, 1.6, 0), n=3, spread=.7)
    elif i == 2:
        fur(s, 'hare', '#c89a64', freq=16.); s.paint('tail', 'velvet', C('#7a4a2a')); s.paint('gr', 'leaf', C('#6a9a4a'), color2=C('#c0d880')); boulder(s, (0, .06, 0), (.36, .13, .34), 'rock', 5); [blade(s, (0, .08, 0), (math.sin(a) * .42, .9 + .35 * (k % 3), math.cos(a) * .42), .09, 'gr', .2, n=4) for k, a in enumerate(np.linspace(0, TAU, 8)[:-1])]; s.tube([(0, .05, 0), (.03, 1.2, 0), (0, 2.06, 0)], [.045, .036, .030], 'gr', n=8); s.tube([(0, 2.00, 0), (0, 2.06, 0), (0, 2.42, 0), (0, 2.48, 0)], [.04, .13, .13, .06], 'tail', n=13, crease=60)
        b = s.joint('Hare', (0, 2.44, 0)); breathe(s, b, 3.8, .03); s.loft([((0, 2.42, -.02), .13, .13), ((0, 2.56, -.03), .14, .15), ((0, 2.72, 0), .10, .10), ((0, 2.80, .01), .07, .07)], 'hare', n=11, crease=80, bone=b); [ball(s, (q * .11, 2.47, .07), (.055, .045, .10), 'hare', n=9, k=6, bone=b) for q in (-1, 1)]; hd = s.joint('Head', (0, 2.84, .02), 'Hare'); s.look(hd, 7.0, 40, 24); ball(s, (0, 2.88, .04), (.092, .085, .105), 'hare', n=11, k=7, bone=hd); ball(s, (0, 2.855, .125), (.045, .035, .040), 'white', n=8, k=5, bone=hd); ball(s, (0, 2.870, .160), .012, 'nose', n=6, k=4, bone=hd); [(ball(s, (q * .055, 2.905, .115), .020, 'eyew', n=8, k=5, bone=hd), ball(s, (q * .058, 2.907, .131), .011, 'ink', n=6, k=4, bone=hd)) for q in (-1, 1)]
        for k, q in enumerate((-1, 1)):
            e = s.joint('Ear%d' % k, (q * .035, 2.94, .01), 'Head'); s.move(e, 5.0, .5, k * .3, rz=[0, q * -16, 0], rx=[0, 10, 0]); s.tube([(q * .035, 2.93, .01), (q * .065, 3.12, -.02), (q * .085, 3.28, -.03)], [.022, .034, .006], 'hare', n=7, flat=(1, .45), bone=e)
        s.tube([(.09, 2.68, .05), (.17, 2.66, .16), (.22, 2.74, .24)], [.035, .030, .028], 'hare', n=7, bone=b); s.tube([(.21, 2.40, .22), (.23, 3.20, .26), (.23, 3.32, .36), (.23, 3.24, .46)], [.016, .014, .012, .010], 'darkt', n=6, bone=b); l = s.joint('Lantern', (.23, 3.25, .46), 'Hare'); wag(s, l, 'rx', 10, 3.0); s.tube([(.23, 3.26, .46), (.23, 3.10, .46)], .006, 'brass', n=4, bone=l); s.paint('plan', 'glow', C('#ff9a40'), hot=C('#fff0a0'), glow=.6); s.rings([s.ring((.23, y, .46), q, q, 12) for y, q in ((3.12, .05), (3.08, .13), (2.98, .165), (2.88, .13), (2.84, .05))], 'plan', crease=60, bone=l); lit(s, (.23, 2.98, .47), 3.0, l, .46); s.fx('fireflies', (0, 2.2, 0), n=4, spread=.8)
    else:
        s.paint('moonm', 'glow', C('#ffe890'), hot=C('#ffffff'), cool=C('#e8b850'), glow=.6); turned(s, [(.32, 0), (.32, .05), (.20, .10), (.10, .16), (.075, .30)], 'gold', n=18); s.tube([(0, .25, 0), (0, 1.5, 0), (0, 2.5, 0)], [.050, .036, .030], 'darkt', n=9); [turned(s, [(.05, 0), (.075, .03), (.05, .06)], 'gold', (0, y, 0), n=12) for y in (.9, 1.7, 2.4)]; s.tube(bend([(0, 2.44, 0), (.0, 2.95, 0), (.14, 3.35, 0), (.52, 3.48, 0), (.80, 3.28, 0), (.74, 3.12, 0)], 14), [(0, .032), (1, .012)], 'darkt', n=8, crease=80); [s.tube(bend([(0, y, 0), (q * .16, y + .10, 0), (q * .26, y - .02, 0), (q * .18, y - .08, 0)], 7), [(0, .020), (1, .007)], 'gold', n=6, crease=80) for q, y in ((-1, 2.5), (1, 1.75), (-1, 1.0))]
        m = s.joint('Moon', (.60, 3.45, 0)); wag(s, m, 'rz', 4, 4.4); s.tube([(.60, 3.46, 0), (.60, 3.12, 0)], .007, 'gold', n=4, bone=m); MO = [(math.sin(t) * .40, math.cos(t) * .40) for t in np.linspace(.35, math.pi - .35, 13)] + [(math.sin(t) * .30 - .02, math.cos(t) * .34) for t in np.linspace(math.pi - .50, .50, 11)]; s.tube([(.60 + math.cos(t) * .34 - .10, 2.80 + math.sin(t) * .34, 0) for t in np.linspace(-2.1, 2.1, 17)], [(0, .004), (.25, .065), (.5, .092), (.75, .065), (1, .004)], 'moonm', n=9, crease=80, bone=m)
        for k, (x, L) in enumerate(((.70, .30), (.52, .46), (.36, .26))):
            t = s.joint('Star%d' % k, (x, 2.62 - .05 * k, 0), 'Moon'); s.move(t, 2.8 + .4 * k, None, k, rz=[0, 9, 0, -9], ry=[0, 30, 0, -30]); y0 = (2.60, 2.46, 2.52)[k]; s.tube([(x, y0 + .02, 0), (x, y0 - L, 0)], .004, 'gold', n=3, bone=t); layers(s, sized(star(1, .5), .075), [(.006, -.016), (0, 0), (.006, .016)], 'glow', (x, y0 - L - .05, 0), bone=t)
        lit(s, (.60, 2.80, 0), 3.4, m, .46); s.fx('stars', (.5, 2.7, 0), n=3, spread=.4, rise=.5); s.fx('sparkle', (.5, 2.4, 0), n=4, spread=.4, rise=.4)
