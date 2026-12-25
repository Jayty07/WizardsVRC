"""The land itself: trees, hedges and garden walls, street lamps, crags and hills, and what stands past the edge of the map.
Most of it wears the street's own tiles: @Leaf, @Bark, @Needle, @Skin (cactus), @Rock, @Top (what lies on top of the rock: sand, grass),
@Wall, @Roof, @Trim, @Stone, @Metal. Painted parts take Glow (the street's lamplight), Paint and Neon."""
import math

import numpy as np

import props_crag as K
from props import prop
from props_green import card, rnd
from props_town import beam, block, panel, panes, quad
from people import dk, lt
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec

L, F = 'Land', 'Far'
TILES = ('Leaf', 'Bark', 'Needle', 'Skin', 'Rock', 'Top', 'Wall', 'Roof', 'Trim', 'Stone', 'Metal')


def land(s, step=99):
    for n in TILES:
        s.paint(n.lower(), 'tile', C(1, 1, 1), slot='@' + n)
    s.paint('glow', 'glow', C(1, 1, 1), slot='Glow', cool=C(.74, .66, .62)); s.paint('paint', 'plain', C(.95, .95, .95), slot='Paint', brush=.3); s.paint('neon', 'glow', C(1, 1, 1), slot='Neon'); s.paint('iron', 'metal', C(.30, .29, .36)); s.paint('brass', 'metal', C(.90, .66, .26)); s.paint('wood', 'wood', C(.50, .34, .21), grain='t')
    s.paint('white', 'plain', C(.95, .92, .86), brush=.3); s.paint('ember', 'glow', C(1, .5, .15), hot=C(1, .95, .6)); s.paint('dark', 'plain', C(.10, .08, .11)); s.paint('petal', 'leaf', C(.84, .84, .88), color2=C(1, 1, 1), slot='Petal', veins=True); s.paint('heart', 'plain', C(.98, .78, .26)); s.paint('cloth', 'cloth', C(.94, .90, .80), folds=4)
    s.step = step


def puff(s, c, r, k=.13, squash=.78, n=9, tufts=6, mat='leaf', droop=.5):
    """A cushion of leaves: rounded on top, ragged underneath, a few sprigs breaking its edge."""
    ph = s.rng.uniform(0, 6, 3); c = np.array(c, float)
    s.blob(c, (r, r * squash, r), mat, n=n, k=5, crease=60, shape=lambda p: p * (1 + k * math.sin(p[0] / r * 2.7 + ph[0]) * math.cos(p[2] / r * 2.9 + ph[1])) * [1, 1 if p[1] > 0 else droop, 1])
    for i in range(tufts):
        a = ph[2] + i * math.tau / max(1, tufts); d = vec(math.cos(a), 0, math.sin(a))
        s.spike(c + d * r * .74 + [0, r * .02, 0], c + d * r * 1.20 + [0, -r * (.26 + .14 * (i % 2)), 0], r * .30, mat, n=4, steps=1, flat=(1, .45), crease=60)


def trunk(s, path, radii, mat='bark', n=7, roots=4):
    s.tube(path, radii, mat, n=n, crease=60); p = np.array(path[0], float); r = radii[0]
    for i in range(roots):
        a = i * math.tau / roots + .4; d = vec(math.cos(a), 0, math.sin(a))
        s.tube([p + d * r * .3 + [0, r * 1.5, 0], p + d * r * 1.25 + [0, r * .45, 0], p + d * r * 2.3 + [0, -.05, 0]], [r * .45, r * .36, .03], mat, n=4, crease=60)


# ------------------------------------------------------------------ trees (their trunks at the origin; a street's are 0.8 to 1.3 times this)
@prop(L, 16, n=5)
def Tree(s, i):
    """0 an old oak leaning on its elbow, 1 an egg on a crooked stem, 2 a wind-swept parasol, 3 three tiers clipped by nobody, 4 a willow."""
    land(s)
    if i == 0:
        trunk(s, bend([(0, 0, 0), (.15, 1.2, .05), (-.15, 2.3, 0), (.1, 3.3, 0)], 5), [.46, .36, .32, .32, .30, .24]); s.tube(bend([(-.08, 2.1, 0), (.9, 2.9, .15), (1.5, 3.7, .2)], 3), [.20, .17, .14, .10], 'bark', n=5); s.tube([(0, 2.6, 0), (-.9, 3.4, -.4)], [.17, .09], 'bark', n=5)
        puff(s, (.1, 5.0, .1), 1.85); puff(s, (1.6, 4.15, .3), 1.25, tufts=5); puff(s, (-1.4, 4.05, -.5), 1.35, tufts=5); puff(s, (-.3, 3.9, 1.3), 1.0, tufts=4)
    elif i == 1:
        trunk(s, bend([(0, 0, 0), (-.25, 1.0, 0), (.2, 2.1, 0), (0, 3.0, 0)], 5), [.34, .26, .23, .22, .20, .18])
        s.blob((.05, 4.7, 0), (1.55, 2.25, 1.55), 'leaf', n=10, k=6, crease=60, shape=lambda p: p * [1 + .22 * (p[1] < 0) * (1 + p[1] / 2.25), 1, 1 + .22 * (p[1] < 0) * (1 + p[1] / 2.25)] * (1 + .07 * math.sin(p[1] * 5)))
        for k in range(8):
            a = k * .785; s.spike((1.35 * math.cos(a), 3.35, 1.35 * math.sin(a)), (1.75 * math.cos(a), 2.70 - .2 * (k % 2), 1.75 * math.sin(a)), .42, 'leaf', n=4, steps=1, flat=(1, .45), crease=60)
        s.spike((.05, 6.7, 0), (.55, 7.5, .1), .36, 'leaf', n=5, steps=2, curl=(-.1, .1, 0), crease=60)
    elif i == 2:
        P = bend([(0, 0, 0), (.1, 1.3, 0), (.75, 2.5, 0), (1.35, 3.6, 0)], 5); trunk(s, P, [.40, .31, .27, .24, .20, .16]); s.tube([P[3], (-.4, 3.5, .5)], [.16, .08], 'bark', n=5); s.tube([P[4], (1.9, 3.4, -.9)], [.14, .07], 'bark', n=5)
        for c, r in (((1.4, 4.2, 0), 1.9), ((-.35, 3.95, .6), 1.25), ((2.4, 3.8, -1.0), 1.05)):
            puff(s, c, r, squash=.42, tufts=7, droop=.35)
    elif i == 3:
        trunk(s, [(0, 0, 0), (.05, 1.6, 0), (-.05, 5.4, 0)], [.36, .25, .10])
        for k, (y, r, x) in enumerate(((2.6, 1.75, .1), (3.95, 1.35, -.18), (5.15, .95, .12))):
            puff(s, (x, y, 0), r, squash=.50, tufts=8 - k, droop=.35, n=9)
        s.spike((.05, 5.4, 0), (.3, 6.5, 0), .30, 'leaf', n=5, steps=2, curl=(-.15, .1, 0), crease=60)
    else:
        trunk(s, bend([(0, 0, 0), (-.2, 1.3, .1), (.2, 2.6, 0), (0, 3.6, 0)], 4), [.50, .38, .34, .30, .22]); puff(s, (0, 4.4, 0), 1.9, squash=.62, tufts=0)
        for k in range(13):
            a = k * math.tau / 13; r = 1.55 + .25 * (k % 2); h = 1.0 + .5 * ((k * 5) % 4) / 3; d = vec(math.cos(a), 0, math.sin(a))
            s.tube([d * r * .80 + [0, 4.6, 0], d * r * 1.12 + [0, 3.7, 0], d * r * 1.18 + [0, h + .9, 0], d * r * 1.10 + [0, h, 0]], [.30, .36, .26, .02], 'leaf', n=4, flat=(1, .4), crease=60)


@prop(L, 16, n=2)
def Birch(s, i):
    """Slim and pale-barked (its @Bark is birch), a flame of leaves."""
    land(s); x = .35 * (-1) ** i
    trunk(s, bend([(0, 0, 0), (x * .3, 2, 0), (x, 4.4, .05), (x * .8, 6.4, 0)], 5), [.21, .16, .14, .12, .09, .05], n=6, roots=3)
    for y, dx in ((2.9, 1), (3.7, -1)):
        s.tube([(x * .5, y, 0), (x * .5 + dx * .7, y + .8, .1)], [.07, .03], 'bark', n=4)
    for c, r, q in (((x, 5.3, 0), 1.15, 1.0), ((x + .7, 4.1, .1), .75, .8), ((x - .7, 4.8, -.1), .75, .85), ((x, 6.8, 0), .7, 1.35)):
        puff(s, c, r, squash=q, tufts=4, n=7)


@prop(L, 16, n=3)
def Conifer(s, i):
    """Skirts of needles hung on a bent spar: 0 broad, 1 tall, 2 snapped off at the top. About 7 m."""
    land(s); tall, n = ((6.6, 4), (8.2, 5), (5.6, 4))[i]; lean = (.25, -.35, .15)[i]
    trunk(s, [(0, 0, 0), (lean * .3, tall * .4, 0), (lean, tall * (.9 if i < 2 else 1.02), 0)], [.32, .22, .05 if i < 2 else .11], n=6, roots=3)
    for k in range(n):
        u = k / (n - 1); y = lerp(1.35, tall * .78, u); r = lerp(2.05 if i != 1 else 1.75, .62, u ** .85); h = lerp(2.1, 1.7, u); cx = lean * (y / tall); m = 9
        ph = k * .7
        rim = [vec(cx + r * (1.12 if j % 2 else .80) * math.cos(j * math.pi / m + ph), y - (.42 if j % 2 else .06), r * (1.12 if j % 2 else .80) * math.sin(j * math.pi / m + ph)) for j in range(2 * m)]
        top = vec(cx + lean * .2, y + h, 0) if not (i == 2 and k == n - 1) else vec(cx + .5, y + h * .5, .2); under = vec(cx, y + .18, 0)
        v = np.array(rim + [top, under]); f = [(j, (j + 1) % (2 * m), 2 * m) for j in range(2 * m)] + [((j + 1) % (2 * m), j, 2 * m + 1) for j in range(0, 2 * m)]
        s.mesh(v, f, 'needle', crease=50)


@prop(L, 16, n=3)
def Saguaro(s, i):
    """Ribbed and stout, arms up like something being robbed: 0 two arms, 1 one with a wave, 2 a young barrel of one with a crown of blooms."""
    land(s); H = (5.2, 5.6, 3.4)[i]; rib = lambda a, p: p * (1 + .13 * math.cos(a * 7))
    def limb(P, R, n=14):
        s.tube(P, R, 'skin', n=n, section=[(math.cos(a) * (1 + .16 * math.cos(a * n / 2)), math.sin(a) * (1 + .16 * math.cos(a * n / 2))) for a in np.linspace(0, math.tau, n + 1)[:-1]], crease=70)
    limb([(0, -.05, 0), (0, .5, 0), (.05, H * .5, 0), (0, H * .88, 0), (0, H * .97, 0), (0, H, 0)], [.36, .42, .48, .44, .28, .06])
    if i < 2:
        for q, y, up in ((1, 1.9, 1.9), (-1, 2.6, 1.5))[:2 - i] if i == 0 else ((1, 2.2, 1.2), (-1, 3.2, .8)):
            limb(bend([(q * .2, y, 0), (q * .95, y + .05, 0), (q * 1.32, y + .55, 0), (q * (1.34 if i == 0 or q < 0 else 1.75), y + up, 0)], 5) + [(q * (1.32 if i == 0 or q < 0 else 1.85), y + up + .20, 0)], [.24, .27, .28, .28, .27, .24, .05], n=10)
    for k in range(5 if i == 2 else 3):
        a = k * 2.2; s.blob((.24 * math.cos(a), H * .97, .24 * math.sin(a)), (.13, .10, .13), 'petal', n=5, k=3)


@prop(L, 16, n=3)
def Stalagmite(s, i):
    """Rock that dripped: a leaning cluster, about 5 m."""
    land(s); r = np.random.default_rng(31 + i)
    for k in range(4 if i < 2 else 3):
        a = r.uniform(0, 6.28); d = 0 if k == 0 else r.uniform(.7, 1.2); h = 5.0 if k == 0 else r.uniform(1.2, 2.8); w = (1.05 if k == 0 else .55); x, z = d * math.cos(a), d * math.sin(a); ln = r.uniform(-.35, .35)
        s.rings([s.ring((x + ln * u * u, h * u - .05, z), w * q * (1 + .2 * r.random()), w * q, 7, phase=u * 2) for u, q in ((0, 1.25), (.14, .82), (.30, .74), (.42, .54), (.62, .44), (.80, .26), (1, .03))], 'rock', cap0=False, crease=24)


@prop(L, 48)
def PipeStack(s):
    """Three brass risers off one manifold, a red wheel on it, steam-stained. About 5 m."""
    land(s); s.paint('red', 'metal', C(.80, .16, .14)); s.paint('grate', 'metal', C(.34, .30, .30))
    s.lathe([(1.05, 0), (1.05, .18), (.92, .24), (.86, .24)], 'grate', n=9, cap1='grate')
    for k, (h, a) in enumerate(((2.6, 0), (3.9, 2.1), (5.2, 4.2))):
        x, z = .48 * math.cos(a), .48 * math.sin(a); s.tube(bend([(x, .2, z), (x, h * .5, z), (x * 1.05, h - .5, z * 1.05), (x * (1 if k else 2.0), h, z * (1 if k else 2.0))], 4), [.28, .28, .28, .28, .30], 'brass', n=8, cap1='dark'); s.belt((x, h * .62, z), .30, .30, .20, .05, 'grate', n=8)
        s.belt((x, .55, z), .30, .30, .16, .06, 'grate', n=8)
    s.tube([(-.62, 1.25, .62), (.72, 1.25, .62)], .15, 'brass', n=6); s.ringtube((.05, 1.35, .98), .36, .05, 'red', n=11, k=4); s.tube([(.05, 1.35, .6), (.05, 1.35, 1.0)], .05, 'grate', n=5)
    for k in range(3):
        a = k * math.pi / 3; s.tube([(.05 + .33 * math.cos(a), 1.35 + .33 * math.sin(a), .98), (.05 - .33 * math.cos(a), 1.35 - .33 * math.sin(a), .98)], .03, 'red', n=3)


@prop(L, 16, n=2)
def Fern(s, i):
    land(s)
    for k in range(7 + i):
        a = k * math.tau / (7 + i) + .3 * i; d = vec(math.cos(a), 0, math.sin(a)); q = vec(-d[2], 0, d[0]); ln = .85 + .25 * (k % 2)
        P = [d * .04, d * ln * .45 + [0, .52, 0], d * ln * .85 + [0, .50, 0], d * ln * 1.12 + [0, .26, 0]]; w = (.05, .19, .14, .0)
        for (p, a_), (r, b_) in zip(zip(P[:-1], w[:-1]), zip(P[1:], w[1:])):
            m = [p - q * a_, p + q * a_, r + q * b_, r - q * b_] if b_ > 0 else [p - q * a_, p + q * a_, r]
            s.mesh(np.array(m), [tuple(range(len(m)))], 'leaf', orient=False); s.mesh(np.array(m), [tuple(range(len(m)))[::-1]], 'leaf', orient=False)


@prop(L, 48)
def Log(s):
    """A mossy fallen trunk, about 3 m along x, hollow at one end."""
    land(s); s.paint('ring', 'wood', C(.78, .60, .40), grain='r'); s.paint('fuzz', 'foliage', C(.34, .50, .20), color2=C(.52, .66, .28))
    s.tube([(-1.5, .34, .05), (-.4, .37, -.03), (.7, .34, .03), (1.5, .38, 0)], [.40, .35, .36, .33], 'bark', n=8, cap0='dark', cap1='ring', crease=60); s.tube([(.3, .55, 0), (.55, 1.0, .12)], [.13, .08], 'bark', n=5, cap1='ring')
    s.sheet(lambda u, v: vec(lerp(-1.1, .1, u), .34 + .39 * math.cos((v - .5) * 1.9), .39 * math.sin((v - .5) * 1.9)), 3, 3, .04, 'fuzz')
    for k in range(3):
        s.slab([(.13 * math.cos(a), .13 * math.sin(a)) for a in np.linspace(0, math.pi, 5)], .04, 'white', c=(-.8 + .22 * k, .42 + .1 * (k % 2), .37), rot=(90, 0, 0))


@prop(L, 64)
def Stump(s):
    """What's left of a big tree: broken off ragged, hollow, somebody's lamp lit in it behind a round door, shelves of fungus up one side."""
    land(s); s.paint('ring', 'wood', C(.80, .62, .42), grain='r'); s.paint('shelf', 'plain', C(.94, .62, .34), brush=.4); s.paint('gill', 'plain', C(.97, .90, .76), brush=.3); g = np.random.default_rng(3); n = 10; A = np.arange(n) * math.tau / n; q = 1 + g.uniform(-.09, .09, n); T = (.62, .84, .58, .98, 1.30, 1.06, .70, .90, .56, .74)
    P = lambda k, r, y: (r * q[k] * math.cos(A[k]), y, r * q[k] * math.sin(A[k])); s.rings([[P(k, r, y) for k in range(n)] for r, y in ((.60, 0), (.50, .14), (.44, .36))] + [[P(k, .42, T[k]) for k in range(n)], [P(k, .31, T[k] - .05) for k in range(n)], [P(k, .27, .34) for k in range(n)]], ['bark', 'bark', 'bark', 'ring', 'ring'], cap0=False, cap1='dark', crease=30)
    for k in range(6): a = k * 1.05 + .3; d = vec(math.cos(a), 0, math.sin(a)); l = .52 + .16 * (k % 3); s.tube([d * .38 + (0, .30, 0), d * (.38 + l * .45) + (0, .12, 0), d * (.38 + l) + (.05 * (-1) ** k, .02, 0)], [.15, .10, .02], 'bark', n=5, crease=40)
    with s.at((0, 0, 0), (0, 200, 0)):          # the door
        D = [(-.13, .06), (.13, .06), (.15, .24), (.09, .37), (-.09, .37), (-.15, .24)]; s.slab(D, .10, 'wood', c=(0, 0, .47)); s.tube([(x, y, .52) for x, y in D[1:] + D[:1]], .025, 'bark', n=4); s.blob((.08, .20, .53), .018, 'brass', n=5, k=3); s.box((.27, .44, .42), (.11, .13, .06), 'glow', rot=(0, 28, 0))
    for y, a, r in ((.34, 1.1, .20), (.50, 1.35, .16), (.66, 1.0, .13), (.24, 1.9, .15)): c = vec(.42 * math.cos(a), y, .42 * math.sin(a)); s.rings([[c + vec(r * w * math.cos(b), h, r * w * math.sin(b)) for b in np.arange(7) * math.tau / 7] for w, h in ((.55, -.05), (1.0, 0), (.80, .05), (.2, .07))], ['gill', 'shelf', 'shelf'], cap0='gill', crease=30)


# ------------------------------------------------------------------ raised beds and low walls ('=' on the map): 4 m sides, corners, and what fills them
def bed(name, side, corner, n=2, texels=32):
    def S(s, i=0):
        land(s, 2.0); side(s, i)
    def K(s):
        land(s, 2.0); corner(s)
    S.__name__, K.__name__ = 'Bed' + name, 'Bed' + name + '_K'
    prop(L, texels, n=n)(S) if n > 1 else prop(L, texels)(S); prop(L, texels)(K)


def stones(s, y0, y1, d=.62, mat='stone', x0=-2.0, x1=2.0, seed=0, big=.62):
    """A dry-stone face: coping stones laid crooked along the top."""
    r = np.random.default_rng(77 + seed); x = x0
    while x < x1 - .05:
        w = min(x1 - x, r.uniform(big * .8, big * 1.35)); w = x1 - x if x1 - x - w < .25 else w
        s.box((x + w / 2, (y0 + y1) / 2 + r.uniform(-.03, .03), -d / 2 + .10 + r.uniform(-.03, .03)), (w * .97, y1 - y0, d), mat, rot=(r.uniform(-3, 3), r.uniform(-4, 4), r.uniform(-3, 3)), taper=(.94, .9)); x += w


def hedge_corner(s):
    """The hedge's end, clipped into a cat that sits and watches the street, its tail round its feet."""
    s.rings([s.ring((-.28, y, -.28), r, r, 8, power=3.4, phase=.5) for y, r in ((0, .50), (.40, .55), (1.05, .52), (1.22, .44))], 'leaf', cap0=False, crease=60)
    with s.at((-.28, 1.14, -.28), (0, -135, 0)):          # looking out over the corner
        s.rings([s.ring((0, y, z), a, b, 8) for y, z, a, b in ((0, .04, .40, .42), (.24, .02, .38, .38), (.52, -.06, .25, .25), (.70, -.10, .19, .20), (.84, -.13, .25, .24), (1.02, -.13, .25, .23), (1.14, -.11, .13, .12))], 'leaf', cap0=False, crease=60)
        [s.spike((q * .15, 1.02, -.10), (q * .21, 1.40, -.08), .10, 'leaf', n=4, steps=1, flat=(1, .6)) for q in (-1, 1)]; s.tube(bend([(.20, .10, .34), (.44, .08, .16), (.40, .08, -.22), (.10, .10, -.42)], 5), [.10, .11, .11, .10, .08, .03], 'leaf', n=5, crease=60)


def stone_corner(s):
    """A cairn: whoever passes puts another stone on it."""
    g = np.random.default_rng(6); y = 0
    for k, (h, r) in enumerate(((.52, .50), (.40, .45), (.36, .40), (.26, .46), (.24, .31), (.20, .22), (.17, .13))):
        q = g.uniform(.86, 1.12, 7); x, z = -.26 + g.uniform(-.05, .05), -.26 + g.uniform(-.05, .05); a = g.uniform(0, 6); t = euler(g.uniform(-7, 7), 0, g.uniform(-7, 7)) if k else np.eye(3)
        s.rings([[vec(x, y + h * .5, z) + t @ vec(r * w * q[j] * math.cos(a + j * math.tau / 7), h * (u - .5), r * w * q[j] * math.sin(a + j * math.tau / 7)) for j in range(7)] for u, w in ((0, .82), (.34, 1.0), (.74, .96), (1.0, .66))], 'stone', cap0=k > 0, crease=14); y += h * .94


def pile_corner(s):
    """Three piles lashed together at three heights, a net float slung from them."""
    for x, z, h, r, a in ((-.34, -.36, 1.98, .23, 2), (-.02, -.36, 1.62, .19, 0), (-.30, -.04, 1.38, .19, 0)):
        s.tube([(x, 0, z), (x * .96, h * .6, z * .96), (x * .90, h, z * .90)], [r * 1.06, r, r * .92], 'trim', n=6, cap0=False, cap1='trim', crease=50); s.rings([s.ring((x * .90, h + y, z * .90), r * q, r * q, 6) for y, q in ((-.05, 1.04), (.06, 1.10), (.12, .84), (.20, .10))], 'iron', cap0=False, crease=20)
    for y in (.98, 1.09): s.tube([(-.24 + .46 * math.cos(a), y + .03 * math.sin(a * 2), -.24 + .46 * math.sin(a)) for a in np.linspace(0, math.tau, 9)], .055, 'cloth', n=4)
    s.tube([(.10, 1.02, .10), (.16, .74, .16)], .025, 'cloth', n=3); s.blob((.17, .58, .17), .17, 'glow', n=7, k=4); [s.tube([(.17 + .18 * math.cos(a), .58, .17 + .18 * math.sin(a)), (.17 + .02 * math.cos(a), .77, .17 + .02 * math.sin(a))], .018, 'cloth', n=3) for a in np.arange(4) * math.tau / 4]


def brick_corner(s):
    """A brick pier with a little bottle oven for a cap, its fire in."""
    R = lambda y, w, p=1.0: [(-.24 + a * w, y, -.24 + b * w) for a, b in ((-1, -p), (-p, -1), (p, -1), (1, -p), (1, p), (p, 1), (-p, 1), (-1, p))]
    s.rings([R(y, w, .78) for y, w in ((0, .50), (.12, .50), (.18, .43), (1.12, .42), (1.20, .50), (1.34, .50))], ['stone', 'stone', 'wall', 'stone', 'stone'], cap0=False, cap1='stone', crease=20); s.rings([R(y, w, .5) for y, w in ((1.34, .37), (1.56, .41), (1.80, .37), (2.06, .24), (2.30, .13), (2.42, .12), (2.46, .17), (2.54, .17))], 'wall', cap0=False, cap1='dark', crease=30)
    for a in (0, 90, 180, 270):
        with s.at((-.24, 1.40, -.24), (0, a, 0)): s.slab([(-.09, 0), (.09, 0), (.09, .13), (0, .21), (-.09, .13)], .06, 'ember', c=(0, 0, .385))


def fence_corner(s):
    """The corner post, that never did stand straight: a boot stuck on it to keep the rain out of the wood, a rope hung over a peg."""
    s.tube([(-.12, 0, -.12), (-.16, .7, -.10), (-.10, 1.45, -.12), (-.08, 1.80, -.10)], [.22, .19, .17, .15], 'trim', n=6, cap0=False, cap1='trim', crease=40); s.tube([(-.10, 1.28, .02), (-.08, 1.36, .22)], .035, 'wood', n=4)
    for k in range(3): s.tube([(-.08 + (.15 + .02 * k) * math.cos(a), 1.12 - .22 * math.cos(a * 1.0 + 1.57) ** 2 + .20 * math.sin(a), .13 + .025 * k) for a in np.linspace(0, math.tau, 9)], .024, 'cloth', n=3)
    with s.at((-.08, 1.60, -.10), (0, 38, 5)): s.rings([s.ring((0, y, z), a, b, 7) for y, z, a, b in ((0, 0, .20, .22), (.10, 0, .18, .20), (.42, 0, .15, .16), (.60, .03, .15, .20), (.70, .10, .14, .27), (.80, .14, .13, .30))], 'wood', cap0=False, crease=35); s.slab([(-.13, -.16), (.13, -.16), (.13, .10), (.15, .32), (.06, .48), (-.06, .48), (-.15, .32), (-.13, .10)], .05, 'dark', c=(0, .83, 0), rot=(90, 0, 0)); s.box((0, .89, -.09), (.22, .10, .14), 'dark')


def iron_corner(s):
    """A riveted pylon, drawn in at the waist, three claws at its top round a ball of something lit."""
    c = lambda y, w, p=.62: [(-.16 + a * w, y, -.16 + b * w) for a, b in ((-1, -p), (-p, -1), (p, -1), (1, -p), (1, p), (p, 1), (-p, 1), (-1, p))]
    s.rings([c(y, w) for y, w in ((0, .40), (.14, .40), (.24, .28), (.75, .19), (1.18, .22), (1.30, .33), (1.42, .33), (1.50, .20))], 'metal', cap0=False, crease=24); s.rings([c(y, w) for y, w in ((.68, .20), (.68, .25), (.80, .25), (.80, .20))], 'brass', cap0=False, cap1=False, crease=20)
    s.blob((-.16, 1.80, -.16), .19, 'neon', n=7, k=4); [s.tube(bend([(-.16 + .16 * math.cos(a), 1.46, -.16 + .16 * math.sin(a)), (-.16 + .34 * math.cos(a), 1.70, -.16 + .34 * math.sin(a)), (-.16 + .26 * math.cos(a), 1.98, -.16 + .26 * math.sin(a)), (-.16 + .08 * math.cos(a), 2.12, -.16 + .08 * math.sin(a))], 5), [.055, .06, .055, .045, .03, .006], 'brass', n=4, crease=30) for a in np.arange(3) * math.tau / 3 + .5]


def hedge_side(s, i):
    prof = [(.02, 0), (.10, .35), (.16, .75), (.10, 1.10), (-.10, 1.36), (-.45, 1.42), (-.78, 1.30)]; r = np.random.default_rng(5 + i); nx = 5
    V = [[vec(lerp(-2, 2, k / nx), y + (0 if k in (0, nx) else r.uniform(-.09, .09)) * (y > .5), z + (0 if k in (0, nx) else r.uniform(-.07, .07))) for z, y in prof] for k in range(nx + 1)]
    for k in range(nx):
        for j in range(len(prof) - 1):
            quad(s, V[k][j], V[k + 1][j], V[k + 1][j + 1], V[k][j + 1], 'leaf')
    if i == 0:
        for x in (-1.2, .1, 1.3):
            s.spike((x, 1.2, 0), (x + .1, 1.66, .06), .15, 'leaf', n=4, steps=1, flat=(1, .5))
    else:
        s.tube([(0, 0, .02), (0, 1.3, -.05)], .001, 'leaf', n=3) if False else s.blob((.4, 1.42, -.40), (.44, .40, .44), 'leaf', n=8, k=5, crease=60)


bed('Hedge', hedge_side, hedge_corner)


def stone_side(s, i):
    r = np.random.default_rng(9 + i)
    P = [(-2, 0), (-.7, .06 * r.random()), (.7, .06 * r.random()), (2, 0)]
    for (a, za), (b, zb) in zip(P[:-1], P[1:]):
        quad(s, (a, 0, .06), (b, 0, .06), (b, 1.10, zb), (a, 1.10, za), 'stone')
    stones(s, 1.06, 1.40, .66, seed=i)
    if i:                   # a stone stands proud, and one has rolled off
        s.box((-.6, .55, .08), (.8, .42, .24), 'stone', rot=(0, 0, 3), taper=(.9, .8)); s.box((.8, .15, .42), (.46, .30, .38), 'stone', rot=(4, 30, 5), taper=(.85, .85))


bed('Stone', stone_side, stone_corner)


def pile_side(s, i):
    r = np.random.default_rng(3 + i)
    for k in range(6):      # a bulkhead of pilings
        x = -1.67 + .667 * k; h = 1.22 + .22 * r.random(); s.tube([(x, 0, -.10), (x + .02, h, -.08)], [.33, .30], 'trim', n=6, cap1='trim', crease=60)
    for y in (.45, 1.0):
        s.box((0, y, .24), (4.02, .20, .10), 'trim', rot=(0, 0, .6 * (-1) ** i))
    quad(s, (-2, 1.28, -.3), (2, 1.28, -.3), (2, 1.32, -.8), (-2, 1.32, -.8), 'trim')
    if i:
        s.ringtube((.6, .72, .33), .30, .07, 'cloth', n=10, k=4)


bed('Pile', pile_side, pile_corner)


def brick_side(s, i):
    for a, b, z in ((-2, -1.7, .12), (-1.7, 1.7, 0), (1.7, 2, .12)):
        quad(s, (a, 0, z + .04), (b, 0, z + .04), (b, 1.15, z), (a, 1.15, z), 'wall')
        for x, q in ((a, -1), (b, 1)):
            if z > .05 and abs(x) < 1.9:
                quad(s, *((x, 0, 0), (x, 0, z + .04), (x, 1.15, z), (x, 1.15, 0))[::1 if q > 0 else -1], 'wall')
    s.box((0, 1.24, -.22), (4.02, .20, .78), 'stone', rot=(0, 0, .5 * (-1) ** i)); s.box((0, 1.38, -.22), (3.9, .10, .50), 'stone')
    if i:                   # an iron grating, a glow behind it
        s.mesh(np.array([(-.75, .25, .03), (.75, .25, .03), (.75, .85, .02), (-.75, .85, .02)]), [(0, 1, 2, 3)], 'ember', orient=False)
        for k in range(6):
            s.tube([(-.65 + .26 * k, .22, .05), (-.65 + .26 * k, .88, .05)], .035, 'iron', n=4)
        s.box((0, .90, .05), (1.8, .12, .14), 'stone'); s.box((0, .18, .05), (1.8, .12, .14), 'stone')


bed('Brick', brick_side, brick_corner)


def fence_side(s, i):
    for y, w in ((.22, .40), (.66, .40), (1.10, .40)):       # planks holding back the dirt, posts in front, a rail on top
        beam(s, (-2, y), (2, y + .03 * (-1) ** (i + int(y * 5))), w, .08, 'trim', ends=False)
    for x in (-1.35, 1.35) if i else (0,):
        s.tube([(x, 0, .16), (x + .04, 1.72, .14)], [.15, .12], 'trim', n=6, cap1='trim')
    s.tube([(-2.05, 1.52, .14), (2.05, 1.50, .14)], .08, 'trim', n=5); quad(s, (-2, 1.30, .08), (2, 1.30, .08), (2, 1.34, -.75), (-2, 1.34, -.75), 'top')
    if i:
        s.ringtube((.2, 1.05, .20), .46, .05, 'wood', n=13, k=4); [s.tube([(.2 + .42 * math.cos(a), 1.05 + .42 * math.sin(a), .20), (.2 - .42 * math.cos(a), 1.05 - .42 * math.sin(a), .20)], .025, 'wood', n=3) for a in (0, 1.05, 2.1)]


bed('Fence', fence_side, fence_corner)


def ledge_side(s, i):
    r = np.random.default_rng(21 + i); nx = 4; Y = (0, .45, .95, 1.36)
    V = [[vec(lerp(-2, 2, k / nx), y + (0 if k in (0, nx) or y == 0 else r.uniform(-.10, .10)), (.10 if k in (0, nx) else r.uniform(-.12, .34)) * (1.2 - y * .7)) for y in Y] for k in range(nx + 1)]
    for k in range(nx):
        for j in range(3):
            a, b, c, d = V[k][j], V[k + 1][j], V[k + 1][j + 1], V[k][j + 1]
            s.mesh(np.array([a, b, c, d]), [(0, 1, 2), (0, 2, 3)] if (k + j) % 2 else [(0, 1, 3), (1, 2, 3)], 'rock', orient=False, crease=12)
        quad(s, V[k][3], V[k + 1][3], V[k + 1][3] * [1, 0, 0] + [0, 1.36, -.8], V[k][3] * [1, 0, 0] + [0, 1.36, -.8], 'rock')
    s.box((.5 - i, .16, .36), (.55, .36, .42), 'rock', rot=(5, 30, 8), taper=(.7, .7), crease=12)


bed('Ledge', ledge_side, lambda s: s.rings([[(-.25 + a * w + .05 * k, y, -.25 + b * w) for a, b in ((-1, -.7), (.3, -1), (1, -.1), (.7, 1), (-.6, .9))] for k, (y, w) in enumerate(((0, .52), (.6, .46), (1.3, .44), (1.7, .22)))], 'rock', cap0=False, crease=12))


def iron_side(s, i):
    panel(s, -2, 2, 0, 1.25, .02, 'metal'); beam(s, (-2, .10), (2, .10), .20, .10, 'metal', ends=False); beam(s, (-2, 1.24), (2, 1.24), .20, .14, 'metal', ends=False); quad(s, (-2, 1.34, .14), (2, 1.34, .14), (2, 1.34, -.75), (-2, 1.34, -.75), 'metal')
    for x in (-1, 1):
        beam(s, (x, 0), (x, 1.3), .24, .13, 'metal'); s.tube([(x, 1.3, 0), (x, 1.78, 0)], .05, 'brass', n=5)
    s.tube([(-2.0, 1.76, 0), (2.0, 1.76, 0)], .06, 'brass', n=6)
    if i:
        for k in range(5):  # hazard stripes on one panel
            s.slab([(-.34, -.16), (-.10, -.16), (.34, .16), (.10, .16)], .03, 'heart' if k % 2 else 'dark', c=(-.62 + .30 * k, .68, .04))


bed('Iron', iron_side, iron_corner)


@prop(L, 16, ground=None)
def BedTop(s):
    """What fills a bed: 8 x 8 m of ground, humped a little in the middle, its edge at y 0."""
    land(s); r = np.random.default_rng(4); n = 4
    H = np.zeros((n + 1, n + 1)); H[1:n, 1:n] = .10 + .10 * r.random((n - 1, n - 1))
    for y in range(n):
        for x in range(n):
            P = lambda a, b: (-4 + 2 * a, H[b, a], -4 + 2 * b); s.mesh(np.array([P(x, y), P(x, y + 1), P(x + 1, y + 1), P(x + 1, y)]), [(0, 1, 2), (0, 2, 3)], 'top', orient=False, crease=60)


# ------------------------------------------------------------------ street lamps: 4 m, the light at 3.4 to 3.7 m
def lantern(s, c, r=.20, h=.42, cap='iron', n=6, mat='glow'):
    x, y, z = c
    with s.at((x, y, z)):
        s.lathe([(r * .7, -h / 2), (r, -h * .30), (r * 1.08, h * .30), (r * .8, h / 2)], mat, n=n, cap0=cap); s.lathe([(r * 1.35, h * .42), (r * .9, h * .62), (r * .30, h * .92), (r * .12, h * 1.15), (0, h * 1.2)], cap, n=n, cap0=cap)
        s.lathe([(0, -h * .72), (r * .4, -h * .62), (r * .85, -h * .48)], cap, n=n, cap1=False)


@prop(L, 64)
def LampTimber(s):
    """A town lamp: an iron stem on a stone foot, bent over like a bluebell."""
    land(s); s.lathe([(.32, 0), (.30, .16), (.20, .30), (.16, .34)], 'stone', n=8, cap1='stone'); s.tube(bend([(0, .3, 0), (0, 2.6, 0), (.05, 3.9, 0), (.42, 4.3, 0), (.72, 4.02, 0)], 9), [.075, .07, .06, .055, .05, .045, .04, .035, .03, .03], 'iron', n=6); s.belt((0, 1.2, 0), .08, .08, .14, .05, 'brass', n=7)
    s.tube(bend([(0, 3.2, 0), (.34, 3.35, 0), (.36, 3.75, 0), (.12, 3.78, 0)], 6), .022, 'iron', n=3); lantern(s, (.72, 3.55, 0), .21, .48)


@prop(L, 64)
def LampPetal(s):
    """A garden lamp grown rather than made: a green stem, two leaves, a glowing bud."""
    land(s); s.paint('stem', 'plain', C(.34, .56, .26)); s.tube(bend([(0, -.05, 0), (.10, 1.2, 0), (-.05, 2.6, 0), (.05, 3.35, 0)], 6), [.13, .10, .08, .07, .06, .055, .05], 'stem', n=6)
    for q, y in ((1, .9), (-1, 1.5)):
        with s.at((0, y, 0), (0, 0 if q > 0 else 180, 0)):
            s.sheet(lambda u, v: vec(.05 + 1.0 * u, .55 * math.sin(u * 2.6) + .10 * abs(v - .5), (v - .5) * .46 * math.sin(math.pi * min(1, u + .08))), 4, 2, .03, 'stem')
    s.lathe([(.05, 3.3), (.24, 3.42), (.30, 3.66), (.22, 3.92), (.06, 4.08), (0, 4.1)], 'glow', n=8)
    for k in range(5):
        a = k * math.tau / 5; d = vec(math.cos(a), 0, math.sin(a)); s.tube([d * .05 + [.05, 3.28, 0], d * .34 + [.05, 3.46, 0], d * .40 + [.05, 3.78, 0], d * .52 + [.05, 3.98, 0]], [.10, .15, .12, .01], 'petal', n=4, flat=(1, .3))


@prop(L, 64)
def LampQuay(s):
    """A mooring post with a ship's lamp swung off a gaff, rope round it."""
    land(s); s.tube([(0, 0, 0), (.04, 2.2, 0), (0, 3.95, 0)], [.17, .14, .11], 'trim', n=7, cap1='trim'); s.tube([(-.25, 3.35, 0), (.85, 4.05, 0)], [.06, .045], 'trim', n=5); s.tube([(.02, 2.9, 0), (.45, 3.78, 0)], .035, 'iron', n=4); s.tube([(.80, 4.0, 0), (.80, 3.82, 0)], .015, 'iron', n=3); lantern(s, (.80, 3.48, 0), .20, .44, 'brass', 7)
    for k in range(4):
        s.ringtube((.03, .85 + .085 * k, 0), .185, .04, 'cloth', n=9, k=4, rot=(90, 0, 0))


@prop(L, 64)
def LampKiln(s):
    """A fire basket on a chimney-brick pier."""
    land(s); s.rings([[(a * w, y, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, .34), (.4, .28), (2.55, .22), (2.6, .32), (2.8, .32))], 'wall', cap1='stone', cap0=False)
    s.lathe([(.12, 2.8), (.20, 2.95), (.36, 3.15), (.42, 3.5)], 'iron', n=7, cap1=False) if False else None
    for k in range(7):
        a = k * math.tau / 7; d = vec(math.cos(a), 0, math.sin(a)); s.tube([d * .12 + [0, 2.8, 0], d * .36 + [0, 3.10, 0], d * .42 + [0, 3.55, 0], d * .50 + [0, 3.66, 0]], .03, 'iron', n=4)
    s.ringtube((0, 3.40, 0), .42, .03, 'iron', n=10, k=4, rot=(90, 0, 0)); s.blob((0, 3.18, 0), (.33, .16, .33), 'ember', n=8, k=3)
    for k, (x, h) in enumerate(((0, .85), (.14, .55), (-.13, .62))):
        s.spike((x, 3.2, .08 * (k - 1)), (x * 1.6 + .05, 3.2 + h, .05), .17, 'glow', n=5, steps=3, curl=(.08, 0, .05))


@prop(L, 64)
def LampGrim(s):
    """A black iron claw holding a corpse-light."""
    land(s); s.lathe([(.34, 0), (.30, .22), (.18, .4)], 'stone', n=6, cap1='stone'); s.tube(bend([(0, .3, 0), (-.10, 1.6, 0), (.10, 2.6, 0), (0, 3.1, 0)], 6), [.08, .07, .06, .06, .06, .07, .09], 'iron', n=5)
    for k in range(4):
        a = k * math.tau / 4 + .4; d = vec(math.cos(a), 0, math.sin(a)); s.tube([d * .04 + [0, 3.05, 0], d * .34 + [0, 3.25, 0], d * .38 + [0, 3.62, 0], d * .12 + [0, 3.98, 0]], [.055, .05, .04, .005], 'iron', n=4)
    s.gem((0, 3.56, 0), .21, .62, 'glow', n=6); s.spike((0, 1.4, 0), (.42, 1.72, 0), .05, 'iron', n=4, curl=(0, .1, 0)); s.spike((0, 2.1, 0), (-.36, 2.42, 0), .045, 'iron', n=4, curl=(0, .1, 0))


@prop(L, 64)
def LampLodge(s):
    """A forked bough stuck in the ground, a lantern in the fork's end."""
    land(s); s.tube(bend([(0, -.05, 0), (.08, 1.4, 0), (-.05, 2.7, 0), (.35, 3.7, 0), (.85, 4.0, 0)], 7), [.15, .12, .11, .10, .08, .07, .055, .04], 'bark', n=6); s.tube([(-.04, 2.6, 0), (-.42, 3.5, .08), (-.36, 4.05, .1)], [.08, .05, .012], 'bark', n=5); s.tube([(.82, 3.98, 0), (.82, 3.76, 0)], .012, 'cloth', n=3); lantern(s, (.82, 3.45, 0), .19, .42, 'wood', 6)
    for k in range(3):
        s.box((.18 * math.cos(k * 2.1), .08, .18 * math.sin(k * 2.1)), (.26, .20, .24), 'stone', rot=(0, k * 40, 5))


@prop(L, 64)
def LampFront(s):
    """A square post, a crosspiece and an oil lamp under a tin hat."""
    land(s); s.box((0, 1.95, 0), (.22, 3.9, .22), 'trim', taper=(.85, .85)); s.box((.34, 3.72, 0), (1.15, .15, .14), 'trim'); s.tube([(.05, 3.1, 0), (.58, 3.68, 0)], .045, 'trim', n=4); s.tube([(.72, 3.66, 0), (.72, 3.52, 0)], .012, 'iron', n=3)
    with s.at((.72, 3.22, 0)):
        s.lathe([(.12, -.20), (.13, -.10), (.06, -.05)], 'iron', n=7, cap0='iron'); s.lathe([(.08, -.05), (.14, .06), (.10, .17), (.07, .22)], 'glow', n=7); s.lathe([(.34, .19), (.10, .30), (.05, .34), (0, .34)], 'paint', n=9, cap0='paint')
    s.box((0, .8, .13), (.46, .62, .03), 'white', rot=(0, 0, -5)); s.box((0, .92, .15), (.30, .07, .02), 'dark', rot=(0, 0, -5))


@prop(L, 64)
def LampPueblo(s):
    """An adobe pier with a pierced clay lamp on top."""
    land(s); s.paint('clay', 'plain', C(.80, .44, .28), brush=.3); s.rings([s.ring((0, y, 0), w, w, 8, power=3.5) for y, w in ((0, .42), (.3, .36), (1.9, .26), (2.7, .24), (2.85, .32), (2.95, .30))], 'wall', cap0=False, crease=50); s.lathe([(.16, 2.95), (.30, 3.10), (.38, 3.38), (.30, 3.70), (.14, 3.88), (.10, 4.02), (.16, 4.10)], 'clay', n=10, cap1='glow')

    def holes(t, names):
        m = (t.mat == names.index('clay')) & (t.P[:, 1] > 3.02) & (t.P[:, 1] < 3.86); a = np.arctan2(t.P[:, 0], t.P[:, 2]) / math.tau * 10; b = (t.P[:, 1] - 3.02) / .21; a = a + .5 * (np.floor(b) % 2)
        on = m & (np.hypot((a - np.floor(a) - .5) * 1.1, b - np.floor(b) - .5) < .27); t.rgb[on] = C(1, .86, .5); t.glow[on] = 1
    s.decal(holes)
    for k in range(3):
        a = k * 2.1; s.tube([(.2 * math.cos(a), 2.5, .2 * math.sin(a)), (.46 * math.cos(a), 2.52, .46 * math.sin(a))], .06, 'trim', n=5)


@prop(L, 64)
def LampCrag(s):
    """A miner's lamp hooked on a leaning prop."""
    land(s); s.tube([(-.35, 0, 0), (.05, 3.9, 0)], [.17, .13], 'trim', n=6, cap1='trim'); s.tube([(.55, 0, .1), (.0, 2.9, 0)], [.13, .10], 'trim', n=6); s.tube([(-.05, 3.45, 0), (.62, 3.72, 0)], .05, 'iron', n=4); s.tube([(.6, 3.7, 0), (.6, 3.5, 0)], .012, 'iron', n=3); lantern(s, (.6, 3.16, 0), .17, .40, 'brass', 7)
    s.belt((.0, 2.9, 0), .17, .17, .20, .04, 'cloth', n=7)


@prop(L, 64)
def LampRust(s):
    """A crook of brass pipe, a neon coil in a cage hung from it."""
    land(s); s.lathe([(.34, 0), (.34, .12), (.22, .18)], 'iron', n=6, cap1='iron'); s.tube(bend([(0, .1, 0), (0, 2.6, 0), (0, 4.0, 0), (.36, 4.36, 0), (.74, 4.1, 0), (.74, 3.9, 0)], 11), .085, 'brass', n=7); s.belt((0, 1.5, 0), .10, .10, .18, .05, 'iron', n=7); s.belt((0, 3.4, 0), .10, .10, .14, .05, 'iron', n=7)
    s.lathe([(.10, 3.92), (.26, 3.84), (.30, 3.72)], 'iron', n=8, cap0='iron', cap1='iron') if False else s.blob((.74, 3.86, 0), (.27, .12, .27), 'iron', n=8, k=3); s.tube([(.74 + .13 * math.cos(a), 3.80 - .55 * a / 22, .13 * math.sin(a)) for a in np.linspace(0, 22, 26)], .045, 'neon', n=4)
    for k in range(4):
        a = k * math.pi / 2 + .5; d = vec(math.cos(a), 0, math.sin(a)); s.tube([vec(.74, 3.80, 0) + d * .22, vec(.74, 3.50, 0) + d * .28, vec(.74, 3.15, 0) + d * .10], .018, 'iron', n=3)


# ------------------------------------------------------------------ rock and hills (unit sizes the game scales: feet at y 0)
def crag(s, seed, spires, n=8, mat='rock', cap=None, steps=(0, .14, .30, .50, .70, .86, 1.0), taper=1.0):
    r = np.random.default_rng(seed)
    for k, (x, z, w, h) in enumerate(spires):
        ph = r.uniform(0, 6); q = r.uniform(.82, 1.16, (len(steps), n)); lx, lz = r.uniform(-.18, .18, 2) * w
        W = [1.0, .90, .80, .66, .50, .32, .07]
        rings = [[(x + lx * u + w * W[j] ** taper * q[j][i] * math.cos(i * math.tau / n + ph + j * .12), h * u * (1 + (0 if j in (0,) else .05 * (q[j][i] - 1))) - .02, z + lz * u + w * W[j] ** taper * q[j][i] * math.sin(i * math.tau / n + ph + j * .12)) for i in range(n)] for j, u in enumerate(steps)]
        s.rings(rings, mat, cap0=False, crease=14)


def spire(s, path, R, seed, n=6, beds=5, m='rock', lean=.5, step=.26, flat=(1.0, 1.0), crease=14, top=None):
    """K.horn() as it looks from the far side of town: two rings to a bed of rock, its foot set in and its brow out."""
    from psxkit.sculpt import curve
    g = np.random.default_rng(seed); ang = (np.arange(n) + g.uniform(-.28, .28, n)) * math.tau / n; jit = 1 + g.uniform(-.14, .14, n); A = np.array(bend(path, 40)); T = np.gradient(A, axis=0); ts = np.linspace(0, 1, beds + 1); ts[1:-1] += g.uniform(-.2, .2, beds - 1) / beds
    def ring(t, q, v=0.0):
        i = min(int(t * 40), 40); d = T[i] / np.linalg.norm(T[i]); a, b = K.frame(lerp(vec(0, 1, 0), d, lean)); r = curve(R, t); return [A[i] + (a * math.cos(ang[k]) * flat[0] + b * math.sin(ang[k]) * flat[1]) * r * jit[k] * q * (1 + g.uniform(-.05, .05)) + vec(0, g.uniform(-v, v), 0) for k in range(n)]
    L = np.linalg.norm(np.diff(A, axis=0), axis=1).sum() / beds; rows = []
    for i in range(beds): rows += [ring(ts[i], 1 - step * .6 if i else 1.05, 0), ring(ts[i + 1] - .02 * (i < beds - 1), 1 + step * .4 * (i < beds - 1), .10 * L * (i < beds - 1))]
    s.rings(rows, m, cap0=False, cap1=top or True, crease=crease)


def shelf(s, c, R, tiers, seed, n=9, hang=.5, lip=.16, crease=14):
    """K.cake() likewise: tiers of (foot, brow, how wide, (x, z) how far it has slid), each a wall hollowed under its brow with ground on it that hangs over in rags."""
    g = np.random.default_rng(seed); ang = (np.arange(n) + g.uniform(-.28, .28, n)) * math.tau / n; jit = 1 + g.uniform(-.15, .15, n)
    for y0, y1, w, (dx, dz) in tiers:
        j = jit * (1 + g.uniform(-.05, .05, n)); h = y1 - y0; e = 1 + g.uniform(-.05, .05, n); P = lambda k, q, y, out=0.0: (c[0] + dx + (R[0] * w * j[k] * q + out) * math.cos(ang[k]), y, c[1] + dz + (R[1] * w * j[k] * q + out) * math.sin(ang[k]))
        s.rings([[P(k, 1.04 * e[k], y0) for k in range(n)], [P(k, .90, y0 + .60 * h + g.uniform(-.08, .08) * h) for k in range(n)], [P(k, 1.0, y1) for k in range(n)]], 'rock', cap0=False, cap1=False, crease=crease)
        s.rings([[P(k, 1.0, y1 - hang * (1.0 if k % 2 else .2) * g.uniform(.7, 1.1), .06) for k in range(n)], [P(k, 1.0, y1 + lip * .4, lip) for k in range(n)], [P(k, .93, y1 + lip) for k in range(n)]], 'top', cap0=False, cap1='top', crease=30)


@prop(F, 8, n=3)
def Crag(s, i):
    """Rock that stands up by itself, 10 m tall, 8 to 10 across: 0 a hooked horn, two smaller ones leaning after it; 1 a claw, two blades that nearly meet over nothing; 2 an arch the weather has opened under a spire."""
    land(s)
    if i == 0:
        spire(s, [(-.4, 0, 0), (-.5, 3.6, 0), (.5, 7.2, 0), (3.2, 10, .3)], [(0, 2.8), (.30, 2.1), (.62, 1.45), (.86, .72), (1, .10)], 40, 7, 6, lean=.7); spire(s, [(2.6, 0, 1.0), (2.8, 2.4, 1.0), (3.4, 4.6, 1.1), (4.8, 6.0, 1.3)], [(0, 1.9), (.4, 1.3), (.8, .55), (1, .08)], 41, 6, 4, lean=.6); spire(s, [(-2.8, 0, -.8), (-2.9, 1.8, -.8), (-2.2, 3.6, -.7)], [(0, 1.7), (.5, 1.0), (1, .10)], 42, 6, 3, lean=.4)
    elif i == 1:
        spire(s, [(-2.4, 0, 0), (-3.2, 3.2, 0), (-2.8, 6.8, 0), (-.5, 10, .1)], [(0, 2.4), (.30, 1.8), (.62, 1.3), (.86, .66), (1, .08)], 43, 7, 6, lean=.7, flat=(1, .8)); spire(s, [(2.4, 0, .5), (3.3, 2.8, .5), (3.0, 5.6, .4), (1.0, 8.2, .2)], [(0, 2.2), (.30, 1.7), (.62, 1.15), (.86, .58), (1, .08)], 44, 6, 5, lean=.7, flat=(1, .8))
    else:
        spire(s, [(3.0, 0, 0), (3.3, 2.6, 0), (2.0, 4.9, 0), (-.6, 5.4, 0), (-2.4, 4.0, 0)], [(0, 1.8), (.3, 1.3), (.6, 1.05), (1, 1.5)], 46, 6, 6, lean=1.0, step=.2); spire(s, [(-2.8, 0, .1), (-2.7, 3.4, .2), (-2.3, 7.2, .1), (-1.0, 10, 0)], [(0, 2.4), (.35, 1.8), (.7, .95), (1, .08)], 47, 7, 6, lean=.5)


@prop(F, 8, n=2)
def Rock(s, i):
    """A boulder as big as a house: about 1 x 1 x 1 m, its foot sunk (scaled up by the game): 0 split down the middle, one half slipped, 1 a slab that came to rest against another."""
    land(s); r = np.random.default_rng(60 + i)
    def lump(c, R, n, tilt, lv=((-.16, .78), (.40, 1.0), (.94, .44))):
        t = euler(*tilt); q = r.uniform(.84, 1.14, (len(lv), n)); s.rings([[vec(*c) + t @ vec(R[0] * w * q[j][k] * math.cos(k * math.tau / n + .3 * j), R[1] * y, R[2] * w * q[j][k] * math.sin(k * math.tau / n + .3 * j)) for k in range(n)] for j, (y, w) in enumerate(lv)], 'rock', cap0=False, crease=12)
    if i == 0: lump((-.18, 0, 0), (.36, 1.02, .46), 6, (0, 20, 9)); lump((.26, 0, .05), (.27, .74, .38), 5, (0, -10, -16))
    else: lump((.10, 0, .02), (.42, .72, .46), 6, (4, 0, -6)); lump((-.26, -.04, -.06), (.20, 1.12, .40), 5, (0, 14, -24))


@prop(F, 8, n=2)
def Hill(s, i):
    """A green hill, 10 across and 4 tall: 0 blown over into a curl at the top like a wave, 1 two backs, one asleep against the other, sheep-walks round them."""
    land(s); k = dict(m='top', step=.12, crease=40)
    if i == 0: spire(s, [(-.6, -.1, 0), (-.7, 1.4, 0), (.2, 3.1, 0), (1.9, 4.0, .1), (3.1, 3.5, .2), (2.9, 2.8, .25)], [(0, 5.0), (.18, 3.9), (.40, 2.2), (.62, 1.05), (.82, .52), (1, .08)], 70, 9, 6, lean=.8, flat=(1, .92), **k)
    else: spire(s, [(-1.3, -.1, 0), (-1.4, 1.6, 0), (-1.0, 3.0, 0), (-.3, 4.0, .1)], [(0, 3.9), (.35, 3.2), (.70, 1.9), (.90, .8), (1, .10)], 71, 9, 4, lean=.4, **k); spire(s, [(2.2, -.1, .6), (2.2, 1.2, .6), (1.7, 2.4, .5)], [(0, 3.0), (.45, 2.3), (.80, 1.1), (1, .12)], 72, 8, 3, lean=.4, **k)


@prop(F, 8, n=4)
def Butte(s, i):
    """Banded desert rock, 10 m tall and about 10 across: 0 a mesa with a lower step and a pillar left standing off it, 1 a chimney with a balanced cap, 2 twin fins with a window worn through between them, 3 a long stepped table with an overhang."""
    land(s)
    if i == 0:
        shelf(s, (-.5, 0), (4.5, 4.2), [(-.1, 3.4, 1.0, (0, 0)), (3.2, 7.4, .80, (-.2, .1)), (7.2, 10.0, .66, (-.3, .1))], 80, 9); spire(s, [(4.2, 0, .8), (4.3, 3.0, .8), (4.2, 5.8, .8)], [(0, 1.5), (.35, .86), (.62, .58), (.76, .95), (1, .55)], 81, 6, 5, lean=.1)
    elif i == 1:
        spire(s, [(0, -.1, 0), (.2, 4.0, 0), (-.1, 8.0, 0)], [(0, 4.0), (.18, 2.5), (.36, 1.7), (.62, 1.45), (.86, .80), (1, .70)], 82, 8, 6, lean=.1); r = np.random.default_rng(3); q = r.uniform(.84, 1.14, (4, 8)); s.rings([[(-.1 + 2.5 * w * q[j][m] * math.cos(m * math.tau / 8), y + .10 * math.sin(m * 2), 2.2 * w * q[j][m] * math.sin(m * math.tau / 8)) for m in range(8)] for j, (y, w) in enumerate(((7.9, .32), (8.5, .95), (9.3, 1.0), (10, .45)))], 'rock', cap0=False, crease=12)
    elif i == 2:
        for x, h, w, sd in ((-2.5, 10, 1.9, 83), (2.7, 8.2, 1.7, 84)): spire(s, [(x, -.1, 0), (x * 1.06, h * .4, 0), (x * .92, h * .75, .1), (x * .66, h, .1)], [(0, w * 1.5), (.2, w * 1.02), (.6, w * .84), (.88, w * .6), (1, w * .34)], sd, 7, 6, step=.22, lean=.35, flat=(.72, 1.5), top='top')
        spire(s, [(-2.6, 5.4, 0), (-1.2, 6.6, 0), (1.0, 6.6, 0), (2.6, 5.4, 0)], [(0, 1.2), (.5, .72), (1, 1.2)], 85, 6, 3, step=.14, lean=1.0, flat=(1, 1.3)); spire(s, [(-3.2, -.1, 0), (0, 1.2, 0), (3.2, -.1, 0)], [(0, 1.8), (.5, 1.5), (1, 1.8)], 86, 6, 3, step=.14, lean=1.0, flat=(1, 1.4))
    else: shelf(s, (0, 0), (6.2, 4.0), [(-.1, 2.6, 1.0, (0, 0)), (2.4, 5.4, .78, (-.7, .2)), (5.2, 7.8, .66, (-1.3, .2)), (7.6, 10.0, .40, (-1.9, .1))], 87, 9)


@prop(F, 8, n=2)
def Islet(s, i):
    """An islet: 10 across, its shoulders of rock at 3 m and turf hanging over them (4 m), 0 with an arch the sea has made at one end, 1 with stacks standing off it. Waterline at y 0."""
    land(s); shelf(s, (0, 0), (3.9, 3.4), [(-2.5, 1.5, 1.0, (0, 0)), (1.3, 3.3, .82, (-.1, 0))], 110 + i, 9, hang=.7, lip=.22); s.rings([[(-.1 + w * math.cos(a), y, w * .9 * math.sin(a)) for a in np.arange(7) * math.tau / 7] for y, w in ((3.4, 2.1), (3.75, 1.6), (4.0, .5))], 'top', cap0=False, crease=60)
    if i == 0: spire(s, [(2.6, .9, .3), (4.0, 2.2, .3), (5.2, 1.4, .3), (5.4, -2.0, .3)], [(0, 1.0), (.35, .72), (.65, .72), (1, 1.0)], 112, 6, 5, step=.16, lean=1.0)
    else: spire(s, [(4.4, -2.2, 1.0), (4.5, .4, 1.0), (4.8, 2.6, .9)], [(0, 1.1), (.5, .72), (1, .14)], 113, 6, 4, lean=.3); spire(s, [(-4.3, -2.2, -1.2), (-4.4, .2, -1.2), (-4.3, 1.8, -1.1)], [(0, 1.0), (.5, .66), (1, .3)], 114, 6, 3, lean=.3, top='top')


@prop(F, 8, n=2)
def Terrace(s, i):
    """What the neighbourhood stands on: a cliff all the way round, 10.4 x 10.4 and 10 m tall (the game stretches it, mostly upwards), in beds, every one hollowed under its brow, clefts down it and buttresses between them, and the island's own ground on top, flat, hanging over the edge in rags."""
    land(s); g = np.random.default_rng(120 + i); n = 12; Y = np.array([0, 2.9, 6.1, 9.5]); Y[1:-1] += g.uniform(-.4, .4, 2); O = []
    for k in range(n):          # round a square, three steps a side
        a, b = divmod(k, 3); u = -1 + (0, .62, 1.38)[b]; p = [(u, 1), (1, -u), (-u, -1), (-1, u)][a]; O.append(np.array(p) * (.95 if b == 0 else 1.0))
    cleft = set(g.choice([k for k in range(n) if k % 3], 3, replace=False)); dent = [(.17 + .08 * g.random() if k in cleft else .07 * g.random()) if k % 3 else .03 * g.random() for k in range(n)]
    waist = lambda y: 1 - .075 * math.sin(math.pi * min(1, y / 9.6)); P = lambda k, q, y, d=1.0: vec(O[k][0] * 5.05 * q * waist(y) * (1 - dent[k] * d), y, O[k][1] * 5.05 * q * waist(y) * (1 - dent[k] * d)); rows = []
    for b in range(3):
        w = 1 + g.uniform(-.025, .025, n); v = g.uniform(-.3, .3, n) if b < 2 else np.zeros(n); d = 1.0 if b < 2 else .45; rows += [[P(k, (.92 if b else 1.0) * w[k], Y[b] + (.08 + rows[-1][k][1] - Y[b] if b else 0)) for k in range(n)], [P(k, .995, Y[b + 1] + (v[k] - .25 if b < 2 else .06), d) for k in range(n)]]
    s.rings(rows, 'rock', cap0=False, cap1=False, crease=14); f = [(.8 if k % 2 else .16) * g.uniform(.6, 1.1) for k in range(n)]
    s.rings([[P(k, 1.0, 9.6 - f[k], .45) for k in range(n)], [P(k, 1.035, 9.86, .40) for k in range(n)], [P(k, .985, 10, .3) for k in range(n)]], 'top', cap0=False, cap1='top', crease=30)


@prop(F, 8, n=2, ground=None)
def Pool(s, i):
    """A spill of something, 10 m across, dead flat."""
    land(s); r = np.random.default_rng(130 + i); q = r.uniform(.72, 1.1, 14)
    p = np.array([(5 * q[k] * math.cos(k * math.tau / 14), 0, 5 * q[k] * math.sin(k * math.tau / 14)) for k in range(14)]); s.mesh(np.concatenate([p, [[0, 0, 0]]]), [(14, (k + 1) % 14, k) for k in range(14)], 'top', orient=False)


# ------------------------------------------------------------------ what stands out there
@prop(F, 48, n=2)
def GiantFlower(s, i):
    """A flower as tall as a house (8 m): 0 a nodding daisy, 1 a tulip."""
    land(s); s.paint('stem', 'plain', C(.36, .60, .27)); s.tube(bend([(0, -.1, 0), (.5, 2.6, 0), (-.1, 5.2, 0), (.35, 7.2, .1)], 7), [.32, .27, .24, .22, .20, .18, .16, .15], 'stem', n=6)
    for q, y in ((1, 1.0), (-1, 2.3)):
        with s.at((0, y, 0), (0, 0 if q > 0 else 170, 0)):
            s.sheet(lambda u, v: vec(.1 + 2.6 * u, 1.5 * math.sin(u * 2.7) + .3 * abs(v - .5), (v - .5) * 1.3 * math.sin(math.pi * min(1, u + .06))), 5, 2, .06, 'stem')
    if i == 0:
        with s.at((.42, 7.3, .1), (0, 0, -34)):
            for k in range(9):
                with s.at((0, 0, 0), (0, k * 40, 0)):
                    s.sheet(lambda u, v: vec((v - .5) * 1.05 * (math.sin(math.pi * min(1, u * .82 + .14))), .28 + .34 * math.sin(u * 2.4) - .35 * u * u, .35 + 1.9 * u), 3, 2, .06, 'petal')
            s.blob((0, .28, 0), (.72, .38, .72), 'heart', n=10, k=4)
    else:
        for k in range(6):
            with s.at((.35, 7.0, .1), (0, k * 60, 0)):
                s.sheet(lambda u, v: vec((v - .5) * 1.35 * math.sin(math.pi * min(1, u * .80 + .16)), 2.6 * u, .16 + .95 * math.sin(u * 2.5) + .06 * (k % 2)), 4, 2, .07, 'petal')


@prop(F, 48)
def LanternTower(s):
    """A slender tower with a gallery and a lamp room under a witch's hat: 26 m."""
    land(s, 3.0); s.rings([s.ring((.25 * math.sin(y / 9), y, 0), r, r, 8) for y, r in ((0, 2.5), (1.2, 1.95), (1.4, 1.75), (8, 1.45), (14, 1.35), (18.6, 1.3), (19.4, 2.05), (19.8, 2.05))], 'wall', cap0=False, cap1='trim', crease=30)
    cx = .25 * math.sin(20 / 9)
    for y in (4.5, 9.5, 14.5):
        a = y; s.box((.25 * math.sin(y / 9) + 1.42 * math.sin(a), y, 1.42 * math.cos(a)), (.62, 1.3, .34), 'glow', rot=(0, math.degrees(a), 0))
    for k in range(8):
        a = k * math.tau / 8; s.tube([(cx + 1.9 * math.cos(a), 19.8, 1.9 * math.sin(a)), (cx + 1.9 * math.cos(a), 20.7, 1.9 * math.sin(a))], .06, 'iron', n=3)
    s.ringtube((cx, 20.7, 0), 1.9, .07, 'iron', n=12, k=4, rot=(90, 0, 0)); s.lathe([(1.05, 19.8), (1.15, 20.2), (1.15, 22.0), (1.0, 22.3)], 'glow', n=8) if False else s.rings([s.ring((cx, y, 0), r, r, 8) for y, r in ((19.8, 1.05), (20.2, 1.15), (22.2, 1.15))], 'glow', cap0=False)
    s.rings([s.ring((cx + dx, y, 0), r, r, 8) for y, r, dx in ((21.9, 2.2, 0), (22.4, 1.75, 0), (23.8, .95, .05), (25.2, .42, .25), (26.6, .06, .8))], 'roof', cap0='trim', crease=30); s.blob((cx + .85, 26.7, 0), .16, 'brass', n=6, k=4)


@prop(F, 32)
def Smokestack(s):
    """A brick works chimney with a crown, soot down its side: 20 m."""
    land(s, 3.0); s.rings([s.ring((0, y, 0), r, r, 9) for y, r in ((0, 1.9), (1.4, 1.6), (1.6, 1.35), (10, 1.05), (17.6, .86), (18.2, 1.25), (18.9, 1.25), (19.1, 1.0), (20, 1.0))], 'wall', cap0=False, cap1='ember', crease=30)
    for y, r in ((6, 1.24), (12, 1.05)):
        s.belt((0, y, 0), r, r, .35, .08, 'iron', n=9)
    for k in range(18):
        s.box((0, 1.8 + .9 * k, lerp(1.36, .90, k / 17) + .06), (.42, .07, .12), 'iron')


@prop(F, 48)
def RuinedTower(s):
    """A broken keep tower, one side of it gone, a tree in it: 12 m."""
    land(s, 3.0); n = 12; r = np.random.default_rng(8); top = [12, 11.2, 11.8, 9.0, 6.4, 5.2, 5.8, 7.6, 10.2, 11.0, 12.2, 11.4]
    for k in range(n):
        a, b = k * math.tau / n, (k + 1) * math.tau / n; h0, h1 = top[k], top[(k + 1) % n]
        for q, w0, w1 in ((1, 3.4, 2.9), (-1, 2.5, 2.3)):
            P = lambda t, y, h: vec(math.cos(t) * lerp(w0, w1, y / 12), y, math.sin(t) * lerp(w0, w1, y / 12))
            f = [P(a, 0, h0), P(b, 0, h1), P(b, h1, h1), P(a, h0, h0)]; quad(s, *(f[::-1] if q > 0 else f), 'wall')
        i0, i1, o0, o1 = [vec(math.cos(t) * lerp(w0, w1, h / 12), h, math.sin(t) * lerp(w0, w1, h / 12)) for t, h, w0, w1 in ((a, h0, 2.5, 2.3), (b, h1, 2.5, 2.3), (a, h0, 3.4, 2.9), (b, h1, 3.4, 2.9))]
        quad(s, i0, i1, o1, o0, 'wall')
    for k in range(7):
        a = 2.2 + .28 * k; s.box((math.cos(a) * r.uniform(3.6, 5.2), .3, math.sin(a) * r.uniform(3.6, 5.2)), r.uniform(.6, 1.4, 3), 'wall', rot=(r.uniform(-20, 20), r.uniform(0, 90), 10))
    s.tube(bend([(0, 0, 0), (.3, 4, .2), (-.4, 8, 0), (.2, 10.5, .4)], 5), [.4, .32, .26, .2, .12, .04], 'bark', n=5)
    for d, y in (((1.8, 2.0, .6), 7), ((-1.6, 1.8, -.5), 8.2), ((.6, 1.6, -1.6), 9)):
        s.tube([(0, y, 0), vec(*d) + [0, y, 0]], [.13, .02], 'bark', n=4)


@prop(F, 48)
def Lighthouse(s):
    """On its own rock: a striped tapering tower, a gallery, the lamp: 28 m from the sea."""
    land(s, 3.0); crag(s, 7, [(0, 0, 8.0, 5.2), (4.5, 2.0, 3.6, 3.4), (-4.6, -1.5, 3.4, 2.6)], n=9, taper=.6)
    prof = [(3.6, 2.7), (4.4, 2.35), (8, 2.05), (12, 1.8), (16, 1.6), (20, 1.45)]
    for k, ((y0, r0), (y1, r1)) in enumerate(zip(prof[:-1], prof[1:])):
        s.rings([s.ring((0, y0, 0), r0, r0, 10), s.ring((0, y1, 0), r1, r1, 10)], 'paint' if k % 2 else 'white', cap0=False, cap1=False, crease=40)
    s.lathe([(1.45, 20), (2.1, 20.5), (2.1, 20.8)], 'white', n=10, cap1='iron'); s.ringtube((0, 21.6, 0), 2.0, .06, 'iron', n=12, k=4, rot=(90, 0, 0))
    for k in range(8):
        a = k * math.tau / 8; s.tube([(2 * math.cos(a), 20.8, 2 * math.sin(a)), (2 * math.cos(a), 21.6, 2 * math.sin(a))], .05, 'iron', n=3)
    s.lathe([(1.15, 20.8), (1.15, 23.2)], 'glow', n=8, cap1=False); s.lathe([(1.6, 23.1), (1.3, 23.7), (.5, 24.8), (.2, 25.2), (.25, 25.5), (0, 25.8)], 'paint', n=10, cap0='paint'); s.tube([(0, 25.6, 0), (0, 27.4, 0)], .05, 'iron', n=3)
    s.box((0, 4.9, 2.35), (1.0, 2.0, .3), 'wood')
    for y, a in ((9, .5), (13.5, 2.2), (17.5, 4.0)):
        r = np.interp(y, [p[0] for p in prof], [p[1] for p in prof]); s.box((r * math.sin(a), y, r * math.cos(a)), (.5, .9, .24), 'glow', rot=(0, math.degrees(a), 0))


@prop(F, 64)
def SailBoat(s):
    """A tubby fishing smack under a patched brown sail: 7 m long, waterline at y 0, its bow to +Z."""
    land(s); s.paint('hull', 'wood', C(.55, .34, .20), grain='z', planks=4); s.paint('deck', 'wood', C(.72, .54, .34), grain='z', planks=5)
    S = [(-3.3, .95, 1.35), (-2.4, 1.15, 1.20), (0, 1.30, 1.10), (1.9, 1.00, 1.30), (3.1, .42, 1.65), (3.8, .04, 1.95)]
    rows = [[(-w, h, z), (-w * .82, .25, z * .97), (0, -.55, z * .86), (w * .82, .25, z * .97), (w, h, z)] for z, w, h in S]
    s.rings(rows, 'hull', closed=False, cap0='hull', cap1=False); s.rings([[(-w * .93, h - .22, z), (w * .93, h - .22, z)] for z, w, h in S[:-1]], 'deck', closed=False, cap0=False, cap1=False)
    for q in (-1, 1):
        s.tube([(q * w, h + .03, z) for z, w, h in S], .07, 'paint', n=4)
    s.tube([(0, .6, .4), (.05, 7.6, .2)], [.12, .06], 'wood', n=6); s.tube([(0, 1.9, .3), (0, 2.1, -3.0)], [.07, .05], 'wood', n=5); s.tube([(0, 6.6, .3), (0, 7.2, -1.7)], .05, 'wood', n=4); s.tube([(0, 1.7, 3.4), (0, 2.5, 5.2)], [.08, .04], 'wood', n=5)
    s.sheet(lambda u, v: vec(.55 * math.sin(math.pi * u) * math.sin(math.pi * (.15 + .7 * v)), lerp(lerp(2.0, 2.15, u), lerp(6.6, 7.15, u), v), lerp(.15, lerp(-2.9, -1.6, v), u)), 4, 4, .04, 'cloth'); s.sheet(lambda u, v: vec(.25 * math.sin(math.pi * u), lerp(lerp(1.8, 2.4, u), 6.9, v), lerp(lerp(.6, 5.0, u), .35, v)), 3, 3, .03, 'cloth')
    s.box((0, 1.35, -1.9), (1.2, .85, 1.1), 'paint', bevel=.05); s.box((0, 1.82, -1.9), (1.4, .10, 1.3), 'deck'); card(s, [(0, 0), (0, .42), (.9, .21)], 'paint', at=(.05, 7.2, .2), rot=(0, -60, 0)); [s.ringtube((q * 1.22, .85, -.2), .24, .08, 'dark', n=9, k=4, rot=(0, 90, 0)) for q in (-1, 1)]


@prop(F, 48)
def BuoySea(s):
    land(s); s.lathe([(.30, -.6), (.75, -.3), (.80, .25), (.62, .5), (.30, .62)], 'paint', n=9, cap1='paint')
    for k in range(3):
        a = k * 2.094; s.tube([(.50 * math.cos(a), .5, .50 * math.sin(a)), (.14 * math.cos(a), 1.9, .14 * math.sin(a))], .045, 'iron', n=4)
    s.ringtube((0, 1.25, 0), .32, .03, 'iron', n=8, k=3, rot=(90, 0, 0)); s.lathe([(.16, 1.9), (.18, 2.0), (.18, 2.25), (.05, 2.42), (0, 2.44)], 'glow', n=7, cap0='iron')


@prop(F, 48)
def Windmill(s):
    """A prairie wind pump: four splayed legs, a tin daisy of a wheel, a tail with a bite out of it. 10 m, its wheel to +Z."""
    land(s); H = 8.6
    for a in range(4):
        x, z = (1 if a % 2 else -1), (1 if a < 2 else -1); s.tube([(x * 1.35, 0, z * 1.35), (x * .22, H, z * .22)], [.12, .08], 'trim', n=4)
    for y0, y1 in ((.6, 3.2), (3.2, 5.6), (5.6, 7.6)):
        w0, w1 = lerp(1.35, .22, y0 / H), lerp(1.35, .22, y1 / H)
        for k in range(4):
            with s.at((0, 0, 0), (0, 90 * k, 0)):
                s.tube([(-w0, y0, w0), (w1, y1, w1)], .045, 'trim', n=3); s.tube([(-w1, y1, w1), (w1, y1, w1)], .05, 'trim', n=3)
    s.box((0, H + .1, 0), (.9, .16, .9), 'trim'); s.tube([(0, H + .75, -.5), (0, H + .75, .75)], .16, 'iron', n=7); s.tube([(0, H + .1, 0), (0, H + .7, 0)], .12, 'iron', n=6)
    for k in range(14):
        with s.at((0, H + .75, .72), (0, 0, k * 360 / 14)):
            s.sheet(lambda u, v: vec((v - .5) * lerp(.16, .52, u), .40 + 1.45 * u, .16 * (v - .5)), 1, 1, .02, 'white' if k % 7 else 'paint')
    s.ringtube((0, H + .75, .72), 1.35, .03, 'iron', n=18, k=3); s.blob((0, H + .75, .80), (.20, .20, .14), 'iron', n=7, k=4); s.tube([(0, H + .75, -.4), (0, H + .85, -2.0)], .05, 'iron', n=4); s.slab([(-1.0, -.55), (.55, -.42), (.55, .42), (-1.0, .60), (-.62, .05)], .04, 'paint', c=(0, H + .85, -2.2), rot=(0, 90, 0)) if False else s.slab([(.55, -.42), (-1.0, -.55), (-.62, .05), (-1.0, .60), (.55, .42)], .04, 'paint', c=(0, H + .85, -2.4), rot=(0, -90, 0))


@prop(F, 48)
def WaterTower(s):
    """A stave tank on six crooked legs, a cone hat, a spout on a chain: 11 m."""
    land(s, 3.0)
    for k in range(6):
        a = k * math.tau / 6 + .3; d = vec(math.cos(a), 0, math.sin(a)); e = vec(math.cos(a + 1.047), 0, math.sin(a + 1.047)); s.tube([d * 2.35, d * 1.95 + [0, 3, 0], d * 1.75 + [0, 6.0, 0]], [.19, .16, .15], 'trim', n=5); s.tube([d * 2.2 + [0, .9, 0], e * 1.85 + [0, 4.6, 0]], .06, 'trim', n=3); s.tube([d * 2.0 + [0, 3.1, 0], e * 2.0 + [0, 3.1, 0]], .08, 'trim', n=4)
    s.lathe([(2.55, 5.95), (2.55, 6.2)], 'trim', n=12, cap0='trim', cap1='trim'); s.rings([s.ring((.05 * (y - 6), y, 0), r, r, 12) for y, r in ((6.2, 2.05), (7.6, 2.18), (9.6, 2.02))], 'trim', cap0=False, crease=20); s.rings([s.ring((.18 + dx, y, 0), r, r, 12) for y, r, dx in ((9.45, 2.5, 0), (9.7, 2.3, 0), (11.0, .5, .05), (11.4, .12, .1), (11.7, .14, .1))], 'roof', cap0='trim', crease=20)
    for y in (6.7, 7.8, 8.9):
        s.belt((.05 * (y - 6), y, 0), 2.16, 2.16, .14, .05, 'iron', n=12)
    s.tube(bend([(2.0, 6.5, 0), (2.7, 6.4, 0), (3.1, 5.4, 0), (3.2, 4.4, 0)], 5), [.18, .18, .19, .21, .24, .28], 'iron', n=7, cap1='dark'); s.tube([(2.1, 8.4, .1), (3.0, 5.6, .1)], .025, 'iron', n=3)


@prop(F, 48)
def Crane(s):
    """A rail-iron crane, 26 m, its jib out along +Z with a crate on the chain."""
    land(s, 4.0); H = 24
    for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        s.tube([(x * 1.5, 0, z * 1.5), (x * .85, H, z * .85)], [.22, .16], 'iron', n=4)
    for k in range(7):
        y0, y1 = 3.3 * k + .4, 3.3 * k + 3.7; w0, w1 = lerp(1.5, .85, y0 / H), lerp(1.5, .85, y1 / H)
        for j in range(4):
            with s.at((0, 0, 0), (0, 90 * j, 0)):
                s.tube([(-w0 * (-1) ** k, y0, w0), (w1 * (-1) ** k, y1, w1)], .08, 'iron', n=3); s.tube([(-w1, y1, w1), (w1, y1, w1)], .07, 'iron', n=3)
    s.box((0, H - .5, .6), (2.8, 2.2, 3.0), 'wall', taper=(.86, .9)); s.box((0, H + .72, .6), (3.2, .22, 3.4), 'roof'); s.box((0, H - .2, 2.15), (1.9, .9, .1), 'glow'); s.box((0, H + .1, -3.4), (2.0, 1.7, 1.6), 'metal')
    for q in (-1, 1):
        s.tube([(q * .7, H + .9, -3.6), (q * .45, H + 2.6, 15)], .11, 'iron', n=4)
    s.tube([(0, H + 3.6, 1.0), (0, H + 3.5, 15)], .10, 'iron', n=4); s.tube([(0, H + .8, .2), (0, H + 5.6, .4)], .14, 'iron', n=4); s.tube([(0, H + 5.6, .4), (0, H + 3.4, 14.6)], .04, 'iron', n=3); s.tube([(0, H + 5.6, .4), (0, H + .9, -3.6)], .05, 'iron', n=3)
    for k in range(8):
        z = 1.5 + 1.75 * k; y = H + lerp(1.4, 2.6, z / 15); s.tube([(.55, y, z), (0, H + 3.55, z + .9), (-.55, y, z)], .05, 'iron', n=3)
    s.tube([(0, H + 2.6, 13), (0, H - 6.6, 13)], .06, 'iron', n=3); s.ringtube((0, H - 6.9, 13), .32, .09, 'brass', n=8, k=4, arc=290, rot=(0, 90, 0)); s.box((0, H - 9.2, 13), (2.6, 2.1, 2.6), 'trim', rot=(0, 14, 3)); [s.tube([(x, H - 8.1, 13 + z), (0, H - 7.2, 13)], .04, 'iron', n=3) for x, z in ((-1.1, -1.1), (1.1, 1.1), (1.1, -1.1), (-1.1, 1.1))]


@prop(F, 64)
def GearTower(s):
    """A works tower with a cogwheel as tall as it is, turned to +Z: 24 m."""
    land(s, 3.5); s.rings([[(a * w, y, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, 3.1), (1.0, 2.6), (13.2, 2.2), (13.6, 2.7), (14.4, 2.7))], 'wall', cap0=False, cap1='roof', crease=20)
    for y in (3, 7, 11):
        for k in range(4):
            with s.at((0, y, 0), (0, 90 * k, 0)):
                panes(s, 0, 0, 1.3, 1.3, lerp(2.62, 2.25, y / 13) + .06, 2, 2, 'port', mat='glow'); s.ringtube((0, .65, lerp(2.62, 2.25, y / 13) + .06), .74, .10, 'brass', n=10, k=4)
    c, R, T = (0, 17.6, 1.4), 5.2, 14; pts = []
    for k in range(T):
        for da, rr in ((-.30, R), (-.18, R * 1.16), (.18, R * 1.16), (.30, R)):
            a = (k + .5 + da) * math.tau / T; pts.append((rr * math.sin(a), rr * math.cos(a)))
    inner = [(3.9 * math.sin(a), 3.9 * math.cos(a)) for a in np.linspace(0, math.tau, 4 * T + 1)[:-1]]
    m = len(pts); v = [(c[0] + x, c[1] + y, c[2] + z) for z in (.45, -.45) for ring in (pts, inner) for x, y in ring]; f = []
    for k in range(m):
        q = (k + 1) % m; f += [(k, q, m + q, m + k), (2 * m + k, 3 * m + k, 3 * m + q, 2 * m + q), (k, 2 * m + k, 2 * m + q, q), (m + k, m + q, 3 * m + q, 3 * m + k)]
    s.mesh(np.array(v), f, 'brass', crease=30)
    for k in range(3):
        with s.at(c, (0, 0, 60 * k)):
            s.box((0, 0, 0), (8.0, .7, .5), 'brass')
    s.lathe([(0, 0)], 'iron') if False else s.tube([(0, 17.6, -.6), (0, 17.6, 2.4)], [1.0, .9], 'iron', n=9); [s.tube([(q * 1.8, 14.3, 0), (0, 17.6, .2)], [.42, .34], 'iron', n=5) for q in (-1, 1)]


@prop(F, 64)
def Billboard(s):
    """A neon hoarding on a trestle, 12 m wide and 9 tall, its face to +Z: a fish, or a boot, nobody's sure."""
    land(s, 3.0)
    for x in (-4, 0, 4):
        s.tube([(x, 0, 0), (x, 8.6, 0)], .22, 'iron', n=5); s.tube([(x, 0, -2.4), (x, 6.4, -.1)], .14, 'iron', n=4)
    s.box((0, 5.9, .25), (12, 5.0, .3), 'metal'); s.box((0, 8.55, .3), (12.5, .34, .6), 'iron'); s.box((0, 3.3, .3), (12.5, .34, .6), 'iron')
    P = [(-4.6, 6.0), (-3.2, 7.4), (0, 7.8), (2.6, 6.8), (4.8, 7.7), (4.3, 6.0), (4.8, 4.3), (2.6, 5.2), (0, 4.2), (-3.2, 4.6), (-4.6, 6.0)]
    s.tube([(x, y, .60) for x, y in P], .16, 'neon', n=5); s.ringtube((-2.7, 6.4, .6), .42, .12, 'glow', n=9, k=4); [s.tube([(-.6 + .9 * k, 7.0, .6), (-.1 + .9 * k, 6.0, .6), (-.6 + .9 * k, 5.0, .6)], .10, 'glow', n=4) for k in range(3)]
    for k in range(9):
        s.blob((-5.6 + 1.4 * k, 8.8, .5), .20, 'glow', n=6, k=4)


