"""The castle and its grounds, and what towns put in their squares. Fronts face +Z. Tiles: @Wall, @Roof, @Trim, @Stone, @Gold, @Cloth (a banner's own
picture, 0..1 across it), @Symbol (a school's sign), @Bark, @Leaf, @Top, @Rock, @Water. Slots: Paint, Glass, Glow, Crystal, Petal, Leaf."""
import math

import numpy as np

from props import prop
from props_green import card, clump, flower, greens, rnd
from props_land import crag, lantern, puff, trunk
from props_town import beam, block, doorway, footing, panel, panes, quad, window
from people import dk, lt
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec

K = 'Castle'
WALL = [((-20, -20, -9), (20, 30, -.02))]        # what hangs on a wall has the wall behind it


def mats(s, step=2.7):
    for n in ('Wall', 'Roof', 'Trim', 'Stone', 'Gold', 'Cloth', 'Symbol', 'Bark', 'Leaf', 'Top', 'Rock', 'Water'):
        s.paint('t' + n.lower(), 'tile', C(1, 1, 1), slot='@' + n)
    s.paint('gold', 'metal', C(.98, .76, .28)); s.paint('iron', 'metal', C(.30, .29, .36)); s.paint('wood', 'wood', C(.52, .35, .21), grain='x'); s.paint('post', 'wood', C(.50, .33, .20), grain='y'); s.paint('dark', 'plain', C(.10, .08, .11)); s.paint('white', 'plain', C(.95, .92, .86), brush=.3); s.paint('stone', 'stone', C(.74, .71, .76), crack=3.0)
    s.paint('paint', 'plain', C(.95, .95, .95), slot='Paint', brush=.3); s.paint('cloth', 'cloth', C(.95, .95, .95), folds=3, slot='Paint'); s.paint('cream', 'cloth', C(.96, .92, .80), folds=3); s.paint('glass', 'glow', C(1, 1, 1), slot='Glass', cool=C(.72, .66, .70)); s.paint('glow', 'glow', C(1, 1, 1), slot='Glow', cool=C(.78, .70, .66)); s.paint('crystal', 'gem', C(.92, .95, 1), slot='Crystal', glow=.6)
    s.paint('soil', 'plain', C(.40, .28, .20), brush=.7); s.paint('ember', 'glow', C(1, .5, .15), hot=C(1, .95, .6)); s.step = step


# ------------------------------------------------------------------ the gardens
@prop(K, 64, n=2)
def FlowerBed(s, i):
    """2 x 2 m of turned earth ringed with odd stones, planted thick."""
    greens(s); s.paint('soil', 'plain', C(.40, .28, .20), brush=.7); s.paint('stone', 'stone', C(.74, .71, .74), crack=3.0); r = np.random.default_rng(3 + i)
    s.rings([s.ring((0, y, 0), w, w, 12, power=3.2) for y, w in ((.02, 1.0), (.22, .92), (.30, .55), (.31, .02))], 'soil', cap0=False)
    for k in range(13):
        a = k * math.tau / 13; q = 1 / max(abs(math.cos(a)), abs(math.sin(a))) ** .72; s.blob((q * .98 * math.cos(a), .10, q * .98 * math.sin(a)), (.24 + .05 * r.random(), .17 + .05 * r.random(), .20), 'stone', n=6, k=3, power=2.8, crease=25)
    for k in range(9):
        a = k * 2.4; d = .28 * math.sqrt(k + .5); flower(s, (d * math.cos(a), .24, d * math.sin(a)), r.uniform(.35, .75), r.uniform(.15, .22), (k + i) % 3)
    for k in range(4):
        a = k * 1.571 + .7; clump(s, (.60 * math.cos(a), .32, .60 * math.sin(a)), .20, n=6, b=3)


@prop(K, 64, n=2)
def GiantShroom(s, i):
    """A toadstool you can shelter under: 3.2 m tall and as wide."""
    s.paint('cap', 'mushroom', C(.96, .96, .96), slot='Cap'); s.paint('stalk', 'plain', C(.95, .90, .78), brush=.3); s.paint('gill', 'plain', C(.86, .78, .66)); s.paint('spot', 'plain', C(1, .99, .94))
    lx = (.18, -.25)[i]; s.rings([s.ring((lx * u, 2.3 * u, 0), w, w, 9) for u, w in ((-.03, .62), (.10, .48), (.35, .36), (.75, .30), (.95, .38))], 'stalk', cap0=False); s.rings([s.ring((lx * .75, 1.62, 0), .62, .62, 10), s.ring((lx * .8, 1.78, 0), .34, .34, 10)], 'gill', cap0=False)
    prof = [(.30, 2.12), (1.35, 1.98), (1.62, 2.06), (1.56, 2.36), (1.15, 2.86), (.60, 3.16), (0, 3.26)] if i == 0 else [(.30, 2.20), (1.0, 1.70), (1.22, 1.62), (1.14, 2.0), (.86, 2.7), (.52, 3.3), (.18, 3.72), (0, 3.78)]
    with s.at((lx, 0, 0), (0, 0, -6 * (-1) ** i)):
        s.lathe(prof[:2], 'gill', n=13, cap0=False, cap1=False); s.lathe(prof[1:], 'cap', n=13, cap0=False)
        for k in range(8):
            a = k * 2.4; u = .22 + .60 * ((k * 5) % 8) / 8; j = np.interp(u, np.linspace(0, 1, len(prof) - 2), [p[0] for p in prof[2:]]); y = np.interp(u, np.linspace(0, 1, len(prof) - 2), [p[1] for p in prof[2:]])
            s.blob((j * math.cos(a), y, j * math.sin(a)), (.21, .13, .21), 'spot', n=6, k=3)


@prop(K, 48, ground=None)
def VineStrand(s):
    """A hanging creeper, 2.5 m from y 0 down (the game stretches it)."""
    greens(s); P = bend([(0, 0, 0), (.10, -.8, .04), (-.08, -1.6, .03), (.03, -2.5, .06)], 7); s.tube(P, [.04, .036, .032, .03, .025, .02, .014, .005], 'bark', n=4)
    for k in range(11):
        u = (k + .5) / 11; p = np.array(P[0]) * 0 + [.08 * math.sin(u * 5), -2.45 * u, .05]
        with s.at(p, (20, -60 + 120 * (k % 2) + 15 * ((k * 3) % 4), 0)):
            card(s, [(0, 0), (.15, -.10), (.12, -.26), (0, -.38), (-.12, -.26), (-.15, -.10)], 'leaf', rot=(0, 180, 0), back=False, dome=.05)


@prop(K, 64)
def Planter(s):
    """A half-crate of a planter with a clipped bush and flowers spilling from it: 1.4 m."""
    greens(s); s.paint('wood', 'wood', C(.56, .37, .22), grain='x', planks=2); s.paint('iron', 'metal', C(.32, .30, .36)); s.paint('soil', 'plain', C(.36, .25, .18), brush=.6)
    s.rings([[(x * w, y, z * w) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, .52), (.62, .70), (.62, .58), (.52, .56))], 'wood', cap0=False, cap1='soil', crease=20)
    for y, w in ((.14, .56), (.50, .67)):
        for k in range(4):
            with s.at((0, 0, 0), (0, 90 * k, 0)):
                s.box((0, y, w + .015), (2 * w + .06, .09, .04), 'iron')
    clump(s, (0, .98, 0), .50, n=9, b=5, squash=.95); clump(s, (.05, 1.52, 0), .26, n=7, b=4)
    for k in range(8):
        a = k * .785; flower(s, (.44 * math.cos(a), .52, .44 * math.sin(a)), .28 + .1 * (k % 2), .15, k % 2)


@prop(K, 48, n=2)
def Crystal(s, i):
    """A cluster of crystal growing out of the ground, 1.6 m; 1 floats (points at both ends)."""
    mats(s)
    if i == 0:
        for k, (x, z, h, r, lx, lz) in enumerate(((0, 0, 1.6, .30, .08, 0), (.34, .1, .95, .19, .30, .05), (-.30, .18, .80, .17, -.28, .12), (.05, -.34, .70, .16, .02, -.25), (-.18, -.22, .5, .12, -.2, -.2))):
            s.rings([[(x + lx * u + r * w * math.cos(a + k), h * u - .05, z + lz * u + r * w * math.sin(a + k)) for a in np.linspace(0, math.tau, 7)[:-1]] for u, w in ((0, .80), (.70, 1.0), (1.0, .03))], 'crystal', cap0=False, crease=10)
    else:
        s.rings([[(r * math.cos(a), y, r * math.sin(a)) for a in np.linspace(0, math.tau, 7)[:-1]] for y, r in ((-.8, .02), (-.32, .36), (.18, .42), (.8, .02))], 'crystal', cap0=False, crease=10)
        for a, y in ((.6, -.1), (3.4, .15)):
            s.gem((.5 * math.cos(a), y, .5 * math.sin(a)), .10, .42, 'crystal', n=5, rot=(0, 0, 20))


@prop(K, 64)
def Bench(s):
    """A garden bench: two split logs of legs, a slab seat, a curled back. 1.8 m."""
    mats(s)
    for q in (-1, 1):
        s.slab([(-.26, 0), (.24, 0), (.20, .40), (-.18, .42), (-.30, .98), (-.40, .96)], .12, 'post', c=(q * .72, 0, 0), rot=(0, -90, 0)); s.blob((q * .72, .98, -.36), .10, 'post', n=7, k=4)
    for k in range(3):
        s.box((0, .46, -.16 + .17 * k), (1.8, .07, .155), 'wood', rot=(0, 0, .8 * (-1) ** k), bevel=.02)
    for k in range(2):
        s.box((0, .66 + .20 * k, -.29 - .035 * k), (1.7 - .1 * k, .13, .05), 'wood', rot=(-12, 0, .7 * (-1) ** k), bevel=.02)


# ------------------------------------------------------------------ duels
@prop(K, 64)
def Pylon(s):
    """The stone at each end of a duel ring's line: a squat pillar carved like a gripping paw, gold about its wrist, a gem in the palm. .62 m."""
    mats(s); s.rings([s.ring((0, y, 0), r, r, 8, phase=.5) for y, r in ((-.25, .36), (.02, .34), (.10, .25), (.30, .20), (.42, .23))], 'tstone', cap0=False, crease=30); s.rings([s.ring((0, y, 0), r, r, 8, phase=.5) for y, r in ((.27, .225), (.33, .245), (.38, .225))], 'tgold', cap0=False, cap1=False, crease=30)
    for k in range(4):
        a = k * math.tau / 4 + .785; d = vec(math.cos(a), 0, math.sin(a)); s.tube([d * .12 + [0, .38, 0], d * .29 + [0, .48, 0], d * .27 + [0, .60, 0], d * .17 + [0, .66, 0]], [.09, .085, .06, .01], 'tstone', n=5)
    s.gem((0, .54, 0), .13, .22, 'crystal', n=6)


# ------------------------------------------------------------------ round towers, in pieces of radius 1 (the game scales each to the tower)
N = 12


def tring(s, y, r, tw=0.0):
    return s.ring((0, y, 0), r, r, N, phase=.5 + tw)


@prop(K, 16)
def TowerFoot(s):
    """A battered foot, .9 tall, with boulders sunk in it."""
    mats(s, 99); s.rings([tring(s, y, r) for y, r in ((-.05, 1.34), (.10, 1.30), (.55, 1.10), (.90, 1.0))], 'twall', cap0=False, cap1=False, crease=30); r = np.random.default_rng(2)
    for k in range(6):
        a = k * 1.05 + .3; q = 1.24 + .06 * r.random(); s.blob((q * math.cos(a), .10, q * math.sin(a)), (.22, .18, .20), 'tstone', n=6, k=3, power=2.8, crease=20)
    s.rings([tring(s, y, r) for y, r in ((.84, 1.0), (.88, 1.06), (.96, 1.06), (1.0, 1.0))], 'tstone', cap0=False, cap1=False, crease=30)


@prop(K, 16, ground=None)
def TowerShaft(s):
    """The shaft: 1 tall, waisted like a chess piece."""
    mats(s, .34); s.rings([tring(s, y, r) for y, r in ((0, 1.0), (.25, .955), (.55, .93), (.82, .94), (1.0, .97))], 'twall', cap0=False, cap1=False, crease=40)


@prop(K, 16, ground=None)
def TowerCrown(s):
    """The gallery round its head: beaks of stone carrying a parapet, a gap-toothed row of merlons. About 1.3 tall, its floor at .55."""
    mats(s, 99); s.rings([tring(s, y, r) for y, r in ((-.10, .97), (.10, .99), (.34, 1.20), (.42, 1.26), (.78, 1.26))], 'twall', cap0=False, cap1=False, crease=30); s.rings([tring(s, y, r) for y, r in ((.78, 1.26), (.80, 1.10), (.55, 1.08), (.55, .02))], 'tstone', cap0=False, crease=20)
    for k in range(N):
        a = (k + .5) * math.tau / N; d = vec(math.cos(a), 0, math.sin(a)); t = vec(-d[2], 0, d[0])
        s.mesh(np.array([d * .96 + t * .09 + [0, -.10, 0], d * .96 - t * .09 + [0, -.10, 0], d * 1.30 - t * .10 + [0, .34, 0], d * 1.30 + t * .10 + [0, .34, 0], d * 1.0 - t * .10 + [0, .36, 0], d * 1.0 + t * .10 + [0, .36, 0]]), [(0, 1, 2, 3), (0, 3, 5), (1, 4, 2)], 'tstone', orient=False)
        if k % 2 == 0:
            with s.at(d * 1.18 + [0, .78, 0], (0, 90 - math.degrees(a), 0)):
                s.rings([[(x * w, y, z * q) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, q in ((0, .24, .085), (.34, .23, .08), (.36, .26, .10), (.46, .13, .02))], 'twall', cap0=False, crease=20)


def slit(s, w, h, z=0.0, mat='glow', frame='tstone', b=.13):
    p = np.array([(-w / 2, -h / 2, z + .04), (w / 2, -h / 2, z + .04), (w / 2, h * .22, z + .04), (0, h / 2, z + .04), (-w / 2, h * .22, z + .04)]); s.mesh(p, [tuple(range(5))], mat, orient=False)
    for k in (-1, 1):
        beam(s, (k * (w / 2 + b / 2), -h / 2), (k * (w / 2 + b / 2), h * .25), b, .12, frame, z); beam(s, (k * (w / 2 + b / 2), h * .22), (0, h / 2 + b * .7), b, .12, frame, z)
    block(s, (0, -h / 2 - .07, z + .10), (w + 3 * b, .14, .22), frame)


@prop(K, 48, ground=None, behind=WALL)
def TowerSlit(s):
    """A lit window in a pointed frame, .55 x 1.5, on z = 0."""
    mats(s); slit(s, .55, 1.5)


@prop(K, 16, n=3, ground=None)
def TowerRoof(s, i):
    """Over the gallery: radius 1.2 at y 0, 1 tall. 0 a wizard's hat, its tip fallen over, 1 a bulb like an onion, 2 a steep spire on a drum with four gables."""
    mats(s, 99)
    if i == 0:
        s.rings([s.ring((dx, y, .3 * dx), r, r, N, phase=.5) for y, r, dx in ((-.02, 1.24, 0), (.04, 1.06, 0), (.22, .72, .0), (.48, .42, .03), (.72, .22, .10), (.86, .12, .26), (.92, .05, .46), (.86, .015, .62))], 'troof', cap0='ttrim', crease=40); s.blob((.64, .84, .19), (.055, .030, .055), 'gold', n=6, k=4)
    elif i == 1:
        s.rings([tring(s, y, r) for y, r in ((-.02, 1.20), (.03, 1.0), (.08, .86), (.18, 1.0), (.32, 1.02), (.48, .80), (.62, .42), (.74, .18), (.86, .08), (.98, .02))], 'troof', cap0='ttrim', crease=50); s.lathe([(.05, .92), (.11, .95), (.05, .98), (.02, 1.06), (0, 1.10)], 'gold', n=7)
    else:
        s.rings([tring(s, y, r) for y, r in ((-.02, .98), (.20, .96))], 'twall', cap0=False, cap1=False, crease=30); s.rings([tring(s, y, r) for y, r in ((.16, 1.24), (.22, 1.04), (.52, .56), (.80, .20), (1.0, .02))], 'troof', cap0='ttrim', crease=40); s.lathe([(.03, .98), (.07, 1.0), (.02, 1.04), (0, 1.10)], 'gold', n=6)
        for k in range(4):
            with s.at((0, .20, 0), (0, 90 * k + 45, 0)):
                s.mesh(np.array([(-.26, 0, 1.02), (.26, 0, 1.02), (.26, .10, 1.0), (0, .22, .98), (-.26, .10, 1.0)]), [(0, 1, 2, 3, 4)], 'twall', orient=False); s.mesh(np.array([(-.10, .01, 1.035), (.10, .01, 1.035), (.10, .09, 1.025), (0, .13, 1.02), (-.10, .09, 1.025)]), [(0, 1, 2, 3, 4)], 'glow', orient=False)
                for q in (-1, 1):
                    s.mesh(np.array([(0, .25, 1.10), (q * .34, .08, 1.10), (q * .34, .08, .55), (0, .25, .40)]), [(0, 1, 2, 3)], 'troof', orient=False)


@prop(K, 48, ground=None)
def Pennant(s):
    """A forked pennant streaming off a pole; the pole's top at y 0, 1.7 m of it."""
    mats(s); s.tube([(0, -1.7, 0), (0, -.02, 0)], [.06, .04], 'gold', n=5); s.blob((0, .04, 0), .08, 'gold', n=6, k=4)
    f = lambda u, v: vec(.04 + 1.5 * u, -.12 - (.62 * (1 - .45 * u)) * v - .08 * u + .07 * math.sin(u * 6), .13 * math.sin(u * 7 + v) * u)
    s.sheet(lambda u, v: f(u * (1 - .34 * (1 - abs(2 * v - 1)) * (u > .99)), v), 5, 2, .03, 'cloth')


# ------------------------------------------------------------------ banners: @Cloth is a picture (u, v 0..1), else the cloth takes Paint
def hang(s, w, h, mat, wave=.06, tail=.30, y=0.0, nu=4, nv=5, z=.10):
    """A banner's cloth from y down, swallow-tailed, its picture right way up seen from +Z."""
    V, st, f = [], [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = i / nu, j / nv; drop = tail * (abs(2 * u - 1)) * v ** 3
            V.append((w * (.5 - u) * (1 - .05 * math.sin(v * 3)), y - (h - tail) * v - drop, z + wave * math.sin(u * 7 + v * 4) * (.3 + v))); st.append((u, 1 - (((h - tail) * v + drop) / h)))
    q = [(a, a + 1, a + nu + 2, a + nu + 1) for j in range(nv) for a in range(j * (nu + 1), j * (nu + 1) + nu)]
    s.mesh(np.array(V), q, mat, st=[[st[i] for i in p] for p in q], orient=False, crease=60); s.mesh(np.array(V) - [0, 0, .02], [p[::-1] for p in q], mat, st=[[st[i] for i in p[::-1]] for p in q], orient=False, crease=60)


def rod(s, w, y=0.0, z=.10):
    s.tube([(-w / 2, y, z), (w / 2, y, z)], .045, 'gold', n=6)
    for q in (-1, 1):
        s.blob((q * w / 2, y, z), (.10, .10, .10), 'gold', n=7, k=4); s.tube([(q * w * .32, y, 0), (q * w * .32, y + .05, z)], .025, 'iron', n=4)


@prop(K, 32, ground=None)
def BannerPicture(s):
    """A school's banner on its rod: 1.6 wide and 3.3 long, the rod at y 0, the wall at z 0."""
    mats(s); rod(s, 2.0); hang(s, 1.6, 3.3, 'tcloth')


@prop(K, 48, ground=None)
def BannerStar(s):
    """The castle's banner: plain cloth with a comet stitched on it. 1.7 x 3.7, the rod at y 0."""
    mats(s); rod(s, 2.1); hang(s, 1.7, 3.7, 'cloth'); s.slab([((.42 if k % 2 == 0 else .18) * math.sin(k * math.pi / 5), (.42 if k % 2 == 0 else .18) * math.cos(k * math.pi / 5)) for k in range(10)], .05, 'gold', c=(.05, -1.0, .24))
    for k in range(3):
        s.slab([(-.06, 0), (.06, 0), (.02, -1.0 + .18 * abs(k - 1))], .04, 'gold', c=(.26 * (k - 1), -1.5, .24), rot=(0, 0, 8 * (k - 1)))


@prop(K, 48)
def BannerPole(s):
    """A standard: a 5 m pole with a cloth hung from its crosspiece, a spearhead on top. The cloth faces +Z."""
    mats(s); s.lathe([(.26, 0), (.22, .14), (.10, .22)], 'tstone', n=7); s.tube([(0, .1, 0), (0, 4.9, 0)], [.085, .06], 'post', n=6); s.spike((0, 4.85, 0), (0, 5.45, 0), .12, 'gold', n=4, steps=1); s.blob((0, 4.86, 0), .11, 'gold', n=7, k=4)
    with s.at((0, 4.55, 0)):
        s.tube([(-.72, 0, .08), (.72, 0, .08)], .04, 'gold', n=5); hang(s, 1.3, 2.4, 'cloth', z=.12)


# ------------------------------------------------------------------ walls
@prop(K, 16, n=2)
def Curtain(s, i):
    """8 m of curtain wall, 4 thick and 10 to the walk (stretched to the wall's height), the same on both faces; 1 has a buttress and a loop."""
    mats(s, 3.4); quad(s, (-4, 10, -1.5), (-4, 10, 1.5), (4, 10, 1.5), (4, 10, -1.5), 'tstone')
    for q in (0, 180):
        with s.at((0, 0, 0), (0, q, 0)):
            for y0, y1, z0, z1 in ((0, 2.2, 2.5, 2.15), (2.2, 9.0, 2.0, 1.95), (9.0, 9.5, 2.05, 2.3), (9.5, 10.6, 2.3, 2.3)):
                quad(s, (-4, y0, z0), (4, y0, z0), (4, y1, z1), (-4, y1, z1), 'twall')
            quad(s, (-4, 2.2, 2.15), (4, 2.2, 2.15), (4, 2.2, 1.95), (-4, 2.2, 1.95), 'tstone'); quad(s, (-4, 10.6, 2.3), (4, 10.6, 2.3), (4, 10.6, 1.7), (-4, 10.6, 1.7), 'tstone'); quad(s, (4, 10, 1.7), (-4, 10, 1.7), (-4, 10.6, 1.7), (4, 10.6, 1.7), 'twall')
            for k in range(4):
                s.rings([[(-3 + 2 * k + x * w, y, 2.0 + z * d) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((10.55, .62, .34), (11.6, .58, .31), (11.65, .66, .38), (11.95, .30, .08))], 'twall', cap0=False, crease=20)
                block(s, (-3 + 2 * k + 1, 8.95, 2.08), (.36, .55, .42), 'tstone', taper=(1.1, 1.3))
            if i:
                s.rings([[(x * w, y, z) for x, z in ((-1, 1.9), (-1, d), (1, d), (1, 1.9))] for y, w, d in ((0, .95, 3.1), (4.6, .78, 2.75), (5.4, .72, 2.2), (7.0, .66, 2.02))], 'tstone', closed=False, cap0=False, cap1=False, crease=20)


@prop(K, 16)
def Merlon(s):
    """One tooth of a wall: 1 m wide, 1.2 tall, .7 thick, weathered to a ridge."""
    mats(s); s.rings([[(x * w, y, z * d) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((0, .50, .35), (.86, .47, .32), (.90, .54, .39), (1.20, .30, .06))], 'twall', cap0=False, crease=20)


# ------------------------------------------------------------------ the great halls: relief over plain walls (10 m tall), and their roofs
def gothic(s, x, y, w, h, nx=2, ny=5, frame='tstone', z=0.0, mat='glass'):
    window(s, x, y, w=w, h=h, nx=nx, ny=ny, top='point', shutters=False, trim=frame, z=z)
    panes(s, x, y, w, h, z + .05, nx, ny, 'point', mat=mat) if mat != 'glass' else None


@prop(K, 64, n=2, behind=WALL)
def HallSide(s, i):
    """8 m of a hall's side: buttresses, a carved foot, a tall window (0) or two slim ones over a blind arcade (1), a corbelled eave."""
    mats(s); beam(s, (-4, .45), (4, .45), .90, .22, 'tstone', ends=False); beam(s, (-4, 9.45), (4, 9.45), .55, .36, 'tstone', ends=False); beam(s, (-4, 8.95), (4, 8.95), .22, .20, 'tgold', ends=False)
    for x in (-4, 4):
        s.rings([[(x + a * w, y, z) for a, z in ((-1, 0), (-1, d), (1, d), (1, 0))] for y, w, d in ((0, .62, 1.35), (2.6, .55, 1.15), (3.1, .50, .75), (6.6, .44, .60), (7.3, .38, .12))], 'tstone', closed=False, cap0=False, cap1=False, crease=20)
    if i == 0:
        gothic(s, 0, 2.0, 2.2, 5.6, 4, 7)
    else:
        gothic(s, -1.5, 4.0, 1.1, 3.6, 2, 5); gothic(s, 1.5, 4.0, 1.1, 3.6, 2, 5)
        for x in (-2.1, -.7, .7, 2.1):
            beam(s, (x - .6, 1.1), (x - .6, 2.6), .16, .16, 'tstone'); beam(s, (x + .6, 1.1), (x + .6, 2.6), .16, .16, 'tstone'); beam(s, (x - .6, 2.55), (x, 3.25), .18, .16, 'tstone'); beam(s, (x + .6, 2.55), (x, 3.25), .18, .16, 'tstone')


@prop(K, 64, n=2, behind=WALL)
def HallFront(s, i):
    """A hall's front beside its door, 7 m wide: the same foot and eave, one buttress on the outer side (+X; 1: -X), two high windows, a lantern on the inner."""
    mats(s); q = 1 - 2 * i; beam(s, (-3.5, .45), (3.5, .45), .90, .22, 'tstone', ends=True); beam(s, (-3.5, 9.45), (3.5, 9.45), .55, .36, 'tstone', ends=False); beam(s, (-3.5, 8.95), (3.5, 8.95), .22, .20, 'tgold', ends=False)
    s.rings([[(3.2 * q + a * w, y, z) for a, z in ((-1, 0), (-1, d), (1, d), (1, 0))] for y, w, d in ((0, .72, 1.45), (3.0, .62, 1.2), (3.6, .55, .8), (7.6, .48, .6), (8.4, .42, .12))], 'tstone', closed=False, cap0=False, cap1=False, crease=20)
    gothic(s, .55 * q, 5.6, .95, 2.7, 2, 4); gothic(s, 1.95 * q, 5.6, .95, 2.7, 2, 4)
    s.tube(bend([(-2.55 * q, 3.35, 0), (-2.55 * q, 3.85, .35), (-2.55 * q, 3.75, .72)], 4), .05, 'gold', n=5); lantern(s, (-2.55 * q, 3.30, .74), .22, .55, 'gold', 6, mat='glass')


@prop(K, 64, behind=WALL)
def HallPorch(s):
    """The way in: three worn steps, two pillars twisted like rope, a steep gable with a round frame for the school's sign, a stone at its peak.
    The door hole is 4.24 wide and 5.6 tall, the wall z = 0, the porch 2 m deep; @Symbol is 1.5 m across at y 8.1."""
    mats(s)
    for k, (w, d) in enumerate(((8.4, 3.0), (7.4, 2.5))):
        s.box((0, .03 + .06 * k, d / 2), (w, .06, d), 'tstone', taper=(.99, .99))
    for q in (-1, 1):
        x = q * 2.95
        s.rings([[(x + a * w, y, 1.0 + b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.1, .58), (.45, .52), (.55, .40))], 'tstone', cap0=False, crease=20)
        s.rings([s.ring((x, .5 + 5.2 * u, 1.0), .34, .34, 10, shape=lambda a, p, u=u: p * (1 + .20 * math.cos(3 * a + u * 9))) for u in np.linspace(0, 1, 9)], 'tstone', cap0=False, cap1=False, crease=50)
        s.rings([[(x + a * w, y, 1.0 + b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((5.65, .36), (5.85, .55), (6.25, .60), (6.3, .50))], 'tgold', cap0=False, crease=20)
        s.box((q * 2.35, 2.8, .10), (.44, 5.6, .30), 'tstone')
    for k in range(7):          # the arch's stones
        a0, a1 = math.pi * k / 7, math.pi * (k + 1) / 7; P = lambda a, r: (r * 1.0 * math.cos(a), 4.35 + r * .72 * math.sin(a) * 1.0)
        beam(s, P(a0 + .02, 2.42), P(a1 - .02, 2.42), .52, .34 if k != 3 else .50, 'tstone' if k != 3 else 'tgold')
    s.box((0, 6.55, .95), (7.4, .62, 1.55), 'tstone'); s.box((0, 6.93, .97), (7.7, .16, 1.75), 'tgold')
    g = [(-3.75, 7.0), (3.75, 7.0), (.0, 10.7)]; s.mesh(np.array([(x, y, 1.55) for x, y in g]), [(0, 1, 2)], 'twall', orient=False); s.mesh(np.array([(x, y, 0) for x, y in g]), [(2, 1, 0)], 'twall', orient=False)
    for q in (-1, 1):
        quad(s, (0, 11.1, 1.95), (q * 4.25, 6.95, 1.95), (q * 4.25, 6.95, -.4), (0, 11.1, -.4), 'troof'); beam(s, (q * 4.2, 6.9), (0, 10.95), .34, .16, 'tstone', 1.8); s.tube([(q * 4.2, 6.95, 1.85), (q * 4.55, 6.8, 1.9), (q * 4.65, 7.15, 1.95), (q * 4.4, 7.25, 1.95)], [.14, .13, .10, .05], 'tgold', n=5)
    s.ringtube((0, 8.10, 1.62), .92, .13, 'tgold', n=16, k=5); V = [(-.80, 7.30, 1.64), (.80, 7.30, 1.64), (.80, 8.90, 1.64), (-.80, 8.90, 1.64)]; s.mesh(np.array(V), [(0, 1, 2, 3)], 'tsymbol', st=[[(1, 0), (0, 0), (0, 1), (1, 1)]], orient=False); s.mesh(np.array([(.80 * math.cos(a), 8.10 + .80 * math.sin(a), 1.58) for a in np.linspace(0, math.tau, 17)[:-1]]), [tuple(range(16))], 'dark', orient=False)
    s.gem((0, 11.55, .8), .30, .95, 'glass', n=6)


@prop(K, 64)
def DoorLeaf(s):
    """One leaf of a great door, hung at x 0 and 2.05 wide the way of -X, 5.2 tall: planks, iron straps shaped like claws, a ring. Its face to +Z."""
    mats(s); s.paint('planks', 'wood', C(.46, .29, .18), grain='y', planks=5); s.box((-1.02, 2.6, 0), (2.04, 5.2, .16), 'planks', bevel=.02)
    for y in (.9, 2.7, 4.4):
        for z in (.09, -.09):
            s.slab([(0, -.13), (0, .13), (-1.2, .09), (-1.62, .30), (-1.45, .05), (-1.78, 0), (-1.45, -.05), (-1.62, -.30), (-1.2, -.09)], .04, 'iron', c=(0, y, z))
    s.ringtube((-1.72, 2.2, .14), .15, .03, 'gold', n=9, k=4)


@prop(K, 64, behind=WALL)
def DoorShut(s):
    """A great door shut in its frame, 4.6 wide and 5.6 tall, on a wall at z 0."""
    mats(s); s.paint('planks', 'wood', C(.46, .29, .18), grain='y', planks=5)
    for q in (-1, 1):
        s.mesh(np.array([(q * .02, .05, .10), (q * 1.8, .05, .10), (q * 1.8, 3.8, .10), (q * 1.05, 4.9, .10), (q * .02, 5.25, .10)]), [(0, 1, 2, 3, 4)], 'planks', orient=False); beam(s, (q * 2.05, 0), (q * 2.05, 3.9), .50, .42, 'tstone'); beam(s, (q * 2.05, 3.75), (q * 1.15, 5.1), .50, .42, 'tstone'); beam(s, (q * 1.2, 5.05), (0, 5.55), .50, .42, 'tstone'); s.ringtube((q * .30, 2.2, .20), .17, .035, 'gold', n=9, k=4)
        for y in (.9, 2.7):
            s.slab([(q * 1.78, -.13), (q * 1.78, .13), (q * .8, .09), (q * .45, .30), (q * .58, .05), (q * .28, 0), (q * .58, -.05), (q * .45, -.30), (q * .8, -.09)], .05, 'iron', c=(0, y, .14))
    s.gem((0, 5.75, .42), .22, .5, 'tgold', n=6); s.box((0, .08, .65), (4.4, .16, 1.3), 'tstone'); s.box((0, .04, .95), (5.0, .08, 1.9), 'tstone')


def hip(s, w=7.0, d=6.0, h=6.0, sag=.35, flare=.5, ridge=.35, mat='troof', top=1.0):
    """A hipped roof with a kicked eave: 14 x 12, its ridge along x."""
    R = lambda q, y, rr=0.0: [(-w * q, y, -d * q), (0, y - sag * .4, -d * q), (w * q, y, -d * q), (w * q, y - .1, 0), (w * q, y, d * q), (0, y - sag * .4, d * q), (-w * q, y, d * q), (-w * q, y - .1, 0)]
    rs = [R(1.06, -.35)] + [R(q, y) for q, y in ((.86, .75), (.62, 2.1), (.38, 3.7))]; m = ridge
    rs.append([(-w * m, h * top, -.05), (0, h * top - sag, -.05), (w * m, h * top, -.05), (w * m + .05, h * top, 0), (w * m, h * top, .05), (0, h * top - sag, .05), (-w * m, h * top, .05), (-w * m - .05, h * top, 0)])
    s.rings(rs, mat, cap0='tstone', crease=22)


@prop(K, 32, n=9, ground=None)
def HallRoof(s, i):
    """The seven schools' roofs, the keep's (7) and the library's (8): 14 x 12 at the eaves (y 0), 6 to the ridge, what's on them higher.
    0 fire: a roof like banked coals, chimneys breathing. 1 ice: blades of blue slate and hanging ice. 2 storm: a copper dome, ribbed, with a
    catcher of lightning. 3 life: a thatched mound with a tree growing out of it. 4 death: a sagging back, bent spires. 5 myth: a stepped
    temple top with great horns. 6 balance: a pyramid with a sun poised on it. 7 a double hip with four gables. 8 a barrel with a glass eye."""
    mats(s, 99)
    if i == 0:
        hip(s, h=5.0, ridge=.42)
        for x, y1, r in ((-3.4, 7.4, .62), (0, 9.2, .85), (3.4, 6.8, .55)):
            s.rings([s.ring((x, y, 0), q * r, q * r, 8) for y, q in ((2.6, 1.6), (4.2, 1.35), (y1 - 1.0, 1.0), (y1 - .7, 1.45), (y1, 1.30), (y1, .85))], 'twall', cap0=False, cap1='ember', crease=30)
            for k in range(3):
                a = k * 2.1; s.spike((x + r * .4 * math.cos(a), y1 - .1, r * .4 * math.sin(a)), (x + r * .3 * math.cos(a) + .1, y1 + 1.0 + .3 * k, r * .3 * math.sin(a)), r * .42, 'ember', n=5, steps=2, curl=(.1, 0, .1))
    elif i == 1:
        hip(s, h=5.4, ridge=.30, sag=.1)
        for k, (x, z, h, r) in enumerate(((0, 0, 11.5, 1.05), (-3.6, 0, 8.2, .8), (3.6, .2, 7.6, .75), (-1.8, 2.2, 6.4, .6), (2.0, -2.2, 6.6, .6))):
            s.rings([[(x + r * q * math.cos(a + k), y, z + r * q * math.sin(a + k)) for a in np.linspace(0, math.tau, 7)[:-1]] for y, q in ((1.8, 1.5), (4.0, 1.25), (h - 2.0, .8), (h, .02))], 'crystal' if k else 'troof', cap0=False, crease=8)
        for k in range(18):
            u = k / 18 * 4; e = int(u); f = (u - e) * 2 - 1; x, z = [(f * 7, 6.3), (7.35, -f * 6), (-f * 7, -6.3), (-7.35, f * 6)][e]; s.spike((x, -.2, z), (x, -1.0 - .6 * ((k * 7) % 5) / 4, z), .20, 'crystal', n=4, steps=1)
    elif i == 2:
        s.rings([s.ring((0, y, 0), 7 * q, 6 * q, 16, power=p) for y, q, p in ((-.35, 1.06, 9), (.2, .95, 7), (.9, .80, 4), (2.6, .74, 2.6), (4.2, .60, 2), (5.4, .36, 2), (5.9, .12, 2))], 'troof', cap0='tstone', crease=35)
        for k in range(8):
            a = k * math.tau / 8 + .39; s.tube([(7 * q * math.cos(a), y, 6 * q * math.sin(a)) for y, q in ((.9, .82), (2.6, .76), (4.2, .62), (5.4, .38), (6.0, .10))], .16, 'tgold', n=4)
        s.tube([(0, 5.8, 0), (0, 11.6, 0)], [.24, .06], 'tgold', n=6); [s.ringtube((0, y, 0), r, .07, 'tgold', n=12, k=4, rot=(90, 0, 0)) for y, r in ((7.2, 1.3), (8.4, .95), (9.5, .62))]; s.blob((0, 11.7, 0), .42, 'glass', n=8, k=5)
        for k in range(3):
            a = k * 2.1; s.tube([(0, 11.6, 0), (.5 * math.cos(a), 11.0, .5 * math.sin(a)), (1.1 * math.cos(a), 10.6, 1.1 * math.sin(a)), (1.4 * math.cos(a), 9.4, 1.4 * math.sin(a))], [.05, .07, .05, .01], 'glass', n=4)
    elif i == 3:
        s.rings([s.ring((0, y, 0), 7 * q, 6 * q, 16, power=p, shape=lambda a, v, y=y: v * (1 + .03 * math.cos(a * 5 + y))) for y, q, p in ((-.6, 1.09, 9), (-.1, 1.05, 8), (1.4, .92, 4.5), (3.2, .72, 3), (4.6, .44, 2.4), (5.2, .18, 2))], 'troof', cap0='tstone', crease=60)
        trunk(s, bend([(0, 4.6, 0), (.4, 6.4, .1), (-.2, 8.2, 0), (.3, 9.6, 0)], 5), [.95, .62, .50, .42, .34, .22], 'tbark', n=8, roots=6)
        for q, y in ((1, 7.0), (-1, 7.8)):
            s.tube(bend([(0, y, 0), (q * 1.6, y + .9, .3), (q * 2.4, y + 1.9, .2)], 3), [.30, .24, .18, .10], 'tbark', n=5)
        puff(s, (.2, 11.0, 0), 2.6, mat='tleaf'); puff(s, (2.6, 9.6, .3), 1.7, mat='tleaf', tufts=5); puff(s, (-2.5, 10.3, 0), 1.8, mat='tleaf', tufts=5)
        for k in range(9):
            a = k * .7; s.spike((6.9 * math.cos(a) * 1.02, -.3, 5.9 * math.sin(a) * 1.05), (7.0 * math.cos(a) * 1.02, -1.5 - .4 * (k % 3), 6.0 * math.sin(a) * 1.05), .24, 'tleaf', n=4, steps=2, flat=(1, .5))
    elif i == 4:
        hip(s, h=5.6, ridge=.55, sag=1.6)
        for q in (-1, 1):
            s.rings([s.ring((q * (3.85 + dx), y, 0), r, r, 7) for y, r, dx in ((3.6, 1.1, 0), (5.6, .85, 0), (7.4, .5, .1), (8.8, .28, .5), (9.6, .10, 1.2), (9.5, .02, 1.7))], 'troof', cap0=False, crease=30)
        for k in range(7):
            x = -3.0 + k; y = 5.55 - 1.5 * (1 - (x / 3.4) ** 2); s.spike((x, y - .1, 0), (x + .1, y + .8 - .3 * (k % 2), 0), .16, 'iron', n=4, steps=2, curl=(.1, 0, 0))
        for z in (-1, 1):       # rose-eyed dormers, like sockets
            for x in (-2.4, 2.4):
                with s.at((x, 1.6, z * 4.2), (0, 0 if z > 0 else 180, 0)):
                    panes(s, 0, 0, 1.5, 1.9, .9, 2, 3, 'point'); s.sheet(lambda u, v: vec((u - .5) * 2.6, 2.6 - 2.0 * (2 * u - 1) ** 2 * .9, 1.2 - 2.6 * v), 4, 1, .14, 'troof')
    elif i == 5:
        for k, (q, y, h) in enumerate(((1.05, -.3, 1.1), (.86, .8, 1.2), (.66, 2.0, 1.2), (.46, 3.2, 1.3))):
            s.rings([[(7 * a * q * w, yy, 6 * b * q * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for yy, w in ((y, 1), (y + h * .7, .97), (y + h * .7, 1.03), (y + h, 1.02))], 'troof' if k % 2 else 'tstone', cap0='tstone', crease=15)
        s.box((0, 5.6, 0), (4.0, 2.4, 3.2), 'twall', taper=(.9, .9)); s.box((0, 7.0, 0), (4.6, .5, 3.8), 'tgold'); s.blob((0, 5.7, 1.55), (.62, .62, .25), 'glass', n=10, k=4)
        for q in (-1, 1):
            s.tube(bend([(q * 1.4, 7.0, 0), (q * 3.6, 7.6, 0), (q * 4.8, 9.2, .2), (q * 3.9, 11.2, .5)], 7), [.75, .70, .62, .52, .42, .30, .18, .02], 'tgold', n=8)
    elif i == 6:
        for z, x in ((0, 0),):
            s.rings([[(7 * a * q, y, 6 * b * q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, q in ((-.35, 1.06), (.25, 1.0), (.3, .92), (2.4, .62), (2.4, .66), (2.7, .66), (2.7, .56), (5.0, .18), (5.0, .22), (5.3, .22))], 'troof', cap0='tstone', cap1='tgold', crease=12)
        s.tube([(0, 5.2, 0), (0, 6.6, 0)], [.5, .25], 'tgold', n=8); s.rings([[(1.5 * q * math.cos(a), 8.1 + 1.5 * q * math.sin(a), z) for a in np.linspace(0, math.tau, 17)[:-1]] for z, q in ((-.3, .3), (-.2, 1), (.2, 1), (.3, .3))], 'tgold', crease=30); s.blob((0, 8.1, 0), (.72, .72, .55), 'glass', n=10, k=5)
        for k in range(12):
            a = k * math.tau / 12; s.spike((1.5 * math.cos(a), 8.1 + 1.5 * math.sin(a), 0), ((2.5 if k % 2 else 2.1) * math.cos(a), 8.1 + (2.5 if k % 2 else 2.1) * math.sin(a), 0), .20, 'tgold', n=4, steps=1)
        for q in (-1, 1):
            for z in (-1, 1):
                s.rings([[(q * 5.6 + a * w, y, z * 4.7 + b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.2, .6), (2.4, .42), (2.6, .5), (3.4, .02))], 'tstone', cap0=False, crease=12)
    elif i == 7:
        hip(s, h=3.6, ridge=.62, sag=.1); s.box((0, 3.9, 0), (8.4, 1.7, 6.6), 'twall', taper=(.97, .97))
        with s.at((0, 4.7, 0), scale=.68):
            hip(s, h=5.2, ridge=.30, sag=.2)
        for k in range(4):
            with s.at((0, 0, 0), (0, 90 * k, 0)):
                z = 5.0 if k % 2 == 0 else 5.9; panel(s, -1.4, 1.4, 0, 2.6, z, 'twall'); s.mesh(np.array([(-1.4, 2.6, z), (1.4, 2.6, z), (0, 4.4, z)]), [(0, 1, 2)], 'twall', orient=False); panes(s, 0, .5, 1.3, 2.4, z + .05, 2, 4, 'point')
                for q in (-1, 1):
                    quad(s, (0, 4.8, z + .4), (q * 1.95, 2.4, z + .4), (q * 1.95, 2.4, z - 3.4), (0, 4.8, z - 3.4), 'troof'); quad(s, (q * 1.4, 0, z), (q * 1.4, 0, z - 2), (q * 1.4, 2.6, z - 2), (q * 1.4, 2.6, z), 'twall')
    else:
        s.box((0, .6, 0), (13.4, 2.0, 11.7), 'twall')
        prof = [(6.6, -.35), (6.2, 1.2), (4.9, 3.1), (2.7, 4.6), (0, 5.2)]; prof = prof + [(-a, b) for a, b in prof[-2::-1]]
        s.rings([[(x, y, z) for z, y in prof] for x in (-7.4, -3.7, 0, 3.7, 7.4)], 'troof', closed=False, cap0='twall', cap1='twall', crease=30)
        for x in (-7.4, -3.7, 0, 3.7, 7.4):
            s.tube([(x, y + .06, z) for z, y in prof], .18, 'tgold', n=4)
        for q in (-1, 1):
            with s.at((0, 0, 0), (0, 90 * q, 0)):
                panes(s, 0, .6, 4.6, 3.6, 7.45, 6, 5, 'round'); s.ringtube((0, 2.4, 7.45), 0.01, .01, 'gold', n=4, k=3)
        s.rings([s.ring((0, y, 0), r, r, 12) for y, r in ((4.6, 2.0), (6.0, 1.9))], 'twall', cap0=False, cap1=False, crease=30); s.blob((0, 6.0, 0), (1.8, 1.6, 1.8), 'glass', n=12, k=6); s.ringtube((0, 6.05, 0), 1.9, .16, 'tgold', n=14, k=5, rot=(90, 0, 0)); s.spike((0, 7.5, 0), (0, 8.8, 0), .14, 'gold', n=5)


# ------------------------------------------------------------------ what flanks each school's door (about 2 m tall; front +Z)
@prop(K, 64, n=7)
def SchoolGuard(s, i):
    mats(s); s.paint('snow', 'plain', C(.95, .97, 1)); s.paint('copper', 'metal', C(.80, .48, .28)); s.paint('grave', 'stone', C(.50, .50, .56), crack=3); s.paint('bone', 'plain', C(.92, .90, .80), brush=.3); s.paint('sand', 'stone', C(.90, .76, .50), crack=2)
    if i == 0:              # a salamander curled round a fire bowl
        s.lathe([(.55, 0), (.45, .25), (.28, .5), (.30, .75), (.62, 1.05), (.66, 1.18)], 'iron', n=9, cap1='ember'); P = [(.52 * math.cos(a) * 1.05, .1 + .11 * a, .52 * math.sin(a) * 1.05) for a in np.linspace(.4, 6.6, 12)]; s.tube(P, [.02, .06, .09, .12, .14, .15, .15, .14, .12, .11, .13, .06], 'ember', n=6)
        for k in range(4):
            a = k * 1.6; s.spike((.25 * math.cos(a), 1.1, .25 * math.sin(a)), (.2 * math.cos(a) + .1, 1.9 + .2 * k, .2 * math.sin(a)), .20, 'ember', n=5, steps=3, curl=(.1, 0, .08))
    elif i == 1:            # a snow-capped shard with an owl's face frozen in
        for k, (x, z, h, r) in enumerate(((0, 0, 2.2, .42), (.5, .1, 1.3, .24), (-.45, .2, 1.1, .22))):
            s.rings([[(x + r * q * math.cos(a + k), y, z + r * q * math.sin(a + k)) for a in np.linspace(0, math.tau, 7)[:-1]] for y, q in ((0, .9), (h * .7, 1), (h, .03))], 'crystal', cap0=False, crease=8)
        s.blob((0, .02, 0), (1.05, .26, .9), 'snow', n=10, k=4); s.blob((.1, 1.95, 0), (.26, .10, .24), 'snow', n=7, k=3)
    elif i == 2:            # a coil and a ball of light
        s.lathe([(.5, 0), (.46, .2), (.24, .34)], 'tstone', n=8); s.tube([(0, .3, 0), (0, 2.2, 0)], [.13, .09], 'copper', n=7); s.tube([(.28 * math.cos(a) * (1 - a / 60), .45 + a * .058, .28 * math.sin(a) * (1 - a / 60)) for a in np.linspace(0, 26, 34)], .045, 'copper', n=4); s.blob((0, 2.45, 0), .32, 'glass', n=9, k=6)
        for k in range(4):
            a = k * 1.6; s.tube([(.3 * math.cos(a), 2.45, .3 * math.sin(a)), (.5 * math.cos(a + .3), 2.65, .5 * math.sin(a + .3)), (.62 * math.cos(a), 2.4, .62 * math.sin(a))], [.04, .035, .004], 'glass', n=4)
    elif i == 3:            # a stump with a sprouting crown, a snail on it
        greens(s); trunk(s, [(0, 0, 0), (.05, .5, 0), (0, .95, 0)], [.42, .34, .38], 'bark', n=8, roots=5); clump(s, (0, 1.35, 0), .55, 'leaf'); clump(s, (.4, 1.1, .2), .30, 'leaf'); clump(s, (-.35, 1.15, -.1), .32, 'leaf')
        for k in range(6):
            a = k * 1.05; flower(s, (.40 * math.cos(a), 1.45, .40 * math.sin(a)), .28, .20, k % 2)
    elif i == 4:            # a leaning headstone with a raven, a ghost light
        s.slab([(-.48, 0), (.48, 0), (.50, 1.1), (.30, 1.45), (0, 1.58), (-.30, 1.45), (-.50, 1.1)], .26, 'grave', rot=(-6, 0, 5)); s.box((0, .12, .05), (1.4, .26, .7), 'grave', rot=(0, 6, 0)); s.blob((-.18, 1.76, -.12), (.14, .15, .22), 'dark', n=7, k=4, rot=(-20, 0, 0)); s.blob((-.18, 1.92, .06), .10, 'dark', n=6, k=4); s.spike((-.18, 1.91, .13), (-.18, 1.88, .30), .045, 'gold', n=4, steps=1); s.blob((.55, 1.9, .35), (.16, .22, .16), 'glass', n=7, k=5); s.spike((.55, 2.0, .35), (.62, 2.5, .33), .13, 'glass', n=5, steps=2, curl=(-.08, 0, 0)); s.blob((.02, .28, .42), (.17, .16, .17), 'bone', n=7, k=5)
    elif i == 5:            # a horned lion on a plinth, all gold
        s.rings([[(a * w, y, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, .68), (.2, .60), (.75, .52), (.8, .62), (.95, .62))], 'tstone', cap0=False, crease=20); s.blob((0, 1.35, -.12), (.32, .42, .42), 'gold', n=8, k=5); s.blob((0, 1.85, .20), (.42, .42, .26), 'gold', n=10, k=5, shape=lambda p: p * (1 + .16 * math.sin(math.atan2(p[1], p[0]) * 7))); s.blob((0, 1.85, .38), (.25, .25, .24), 'gold', n=8, k=5); s.blob((0, 1.76, .58), (.14, .11, .12), 'gold', n=6, k=4)
        for q in (-1, 1):
            s.tube([(q * .16, 2.05, .30), (q * .42, 2.25, .30), (q * .50, 2.55, .40)], [.08, .06, .005], 'gold', n=5); s.tube([(q * .20, 1.35, .25), (q * .22, 1.02, .42), (q * .22, .98, .56)], [.12, .11, .10], 'gold', n=6)
    else:                   # an hourglass of sand under a sun
        s.lathe([(.55, 0), (.58, .14), (.46, .20), (.46, .26)], 'sand', n=8, cap1='sand'); s.lathe([(.44, 2.0), (.58, 2.06), (.55, 2.2), (.30, 2.32), (.10, 2.4)], 'sand', n=8, cap0='sand'); s.lathe([(.36, .28), (.38, .7), (.07, 1.14), (.38, 1.58), (.36, 2.0)], 'glass', n=8)
        for k in range(4):
            a = k * math.tau / 4 + .4; s.tube([(.46 * math.cos(a), .2, .46 * math.sin(a)), (.46 * math.cos(a), 2.05, .46 * math.sin(a))], .05, 'gold', n=5)
        s.slab([((.34 if k % 2 == 0 else .20) * math.sin(k * math.pi / 8), (.34 if k % 2 == 0 else .20) * math.cos(k * math.pi / 8)) for k in range(16)], .12, 'gold', c=(0, 2.72, 0))


@prop(K, 64, ground=None)
def BookSign(s):
    """The library's sign: five fat books leaning on each other on a bracket shelf. 3.2 wide, the shelf at y 0, the wall z 0."""
    mats(s); s.box((0, -.08, .34), (3.4, .16, .7), 'wood', bevel=.02); r = np.random.default_rng(2)
    for q in (-1, 1):
        s.tube(bend([(q * 1.3, -.15, .55), (q * 1.3, -.45, .25), (q * 1.3, -.75, .02)], 3), .06, 'iron', n=5)
    for k, c in enumerate(((.78, .24, .22), (.24, .38, .72), (.26, .58, .32), (.82, .60, .22), (.52, .28, .60))):
        s.paint('book%d' % k, 'leather', C(*c)); h = 1.1 + .25 * ((k * 3) % 5) / 4; x = -1.2 + .58 * k
        with s.at((x, 0, .36), (0, 0, (0, 0, -7, 9, 0)[k])):
            s.box((0, h / 2, 0), (.46, h, .56), 'book%d' % k, bevel=.03); s.box((0, h / 2, -.03), (.36, h - .10, .56), 'white')
            for y in (.22, h - .22):
                s.box((0, y, 0), (.49, .07, .58), 'gold')


@prop(K, 96, ground=None, behind=WALL)
def RoseWindow(s):
    """A wheel of stained glass, 4 m across, in a carved ring, on a wall at z 0."""
    mats(s); n = 12
    for k in range(n):
        a, b = k * math.tau / n, (k + 1) * math.tau / n
        for r0, r1, m in ((.45, 1.05, 'glass'), (1.1, 1.72, 'glass')):
            s.mesh(np.array([(r * math.cos(t), r * math.sin(t), .06) for r, t in ((r0, a + .03), (r1, a + .03), (r1, b - .03), (r0, b - .03))]), [(0, 1, 2, 3)], m, orient=False)
        s.tube([(.4 * math.cos(a), .4 * math.sin(a), .08), (1.8 * math.cos(a), 1.8 * math.sin(a), .08)], .06, 'tstone', n=4)
    s.mesh(np.array([(.40 * math.cos(t), .40 * math.sin(t), .06) for t in np.linspace(0, math.tau, 13)[:-1]]), [tuple(range(12))], 'glass', orient=False)
    for r, w in ((.42, .07), (1.08, .06), (1.88, .20)):
        s.ringtube((0, 0, .08), r, w, 'tstone', n=20, k=5)

    def tints(t, names):
        m = t.mat == names.index('glass'); a = np.floor(np.arctan2(t.P[:, 1], t.P[:, 0]) / math.tau * 12).astype(int) % 12; r = np.hypot(t.P[:, 0], t.P[:, 1]); pal = np.array([(.55, .65, 1), (1, .72, .55), (.70, 1, .80), (.90, .65, 1)])
        c = pal[(a + (r > 1.07)) % 4]; c[r < .42] = (1, .95, .7); t.rgb[m] *= c[m]
    s.decal(tints)


# ------------------------------------------------------------------ the squares
@prop(K, 96, n=3)
def Stall(s, i):
    """A market stall, 3.2 wide: 0 fruit, 1 pots and jars, 2 books and scrolls. Its counter to +Z."""
    mats(s); s.paint('fruit', 'plain', C(.90, .34, .24)); s.paint('fruit2', 'plain', C(.96, .74, .24)); s.paint('fruit3', 'plain', C(.52, .74, .28)); s.paint('clay', 'plain', C(.80, .46, .30), brush=.3); s.paint('blue', 'plain', C(.34, .52, .74), brush=.3)
    for x in (-1.45, 1.45):
        s.tube([(x, 0, .85), (x + .03, 2.3, .85)], [.09, .075], 'post', n=5); s.tube([(x, 0, -.85), (x - .03, 2.95, -.85)], [.09, .075], 'post', n=5); s.tube([(x, 2.3, .85), (x, 2.95, -.85)], .05, 'post', n=4)
    s.box((0, .92, .62), (3.2, .12, .95), 'wood', bevel=.02, rot=(0, 0, .8)); s.box((0, .45, .98), (3.0, .80, .06), 'wood', rot=(0, 0, -.6))
    for k in range(8):
        x0, x1 = -1.75 + .4375 * k, -1.3125 + .4375 * k; m = 'cloth' if k % 2 else 'cream'; F = lambda x, z: vec(x, lerp(3.05, 2.28, (z + 1.1) / 2.5) - .12 * math.sin((z + 1.1) / 2.5 * math.pi), z)
        for z0, z1 in ((-1.1, .1), (.1, 1.4)):
            quad(s, F(x0, z0), F(x0, z1), F(x1, z1), F(x1, z0), m)
        s.mesh(np.array([F(x0, 1.4), F(x1, 1.4), F((x0 + x1) / 2, 1.4) - [0, .30, 0]]), [(0, 2, 1)], m, orient=False); s.mesh(np.array([F(x0, 1.4), F(x1, 1.4), F((x0 + x1) / 2, 1.4) - [0, .30, 0]]), [(0, 1, 2)], m, orient=False)
        quad(s, *[F(x, z) - [0, .03, 0] for x, z in ((x0, -1.1), (x1, -1.1), (x1, 1.4), (x0, 1.4))], 'cream')
    if i == 0:
        for k, m in enumerate(('fruit', 'fruit2', 'fruit3')):
            s.rings([[(-1.0 + 1.0 * k + a * w, y, .62 + b * w) for a, b in ((-1, -.8), (1, -.8), (1, .8), (-1, .8))] for y, w in ((.98, .32), (1.14, .42), (1.14, .36), (1.06, .34))], 'wood', cap0=False, cap1='dark', crease=20)
            for j in range(9):
                s.blob((-1.0 + 1.0 * k + .21 * (j % 3 - 1), 1.16 + .10 * (j == 4), .62 + .20 * (j // 3 - 1)), .12, m, n=6, k=4)
    elif i == 1:
        for k in range(6):
            with s.at((-1.25 + .5 * k, .98, .62 + .18 * (-1) ** k), scale=.40 + .14 * ((k * 5) % 3)):
                s.lathe([(.22, 0), (.40, .35), (.34, .68), (.18, .85), (.25, 1.0)], ('clay', 'blue', 'paint')[k % 3], n=8, cap1='dark')
    else:
        for k in range(7):
            s.box((-1.2 + .4 * k, 1.03 + .06 * (k % 3), .60), (.30, .10 + .12 * (k % 3), .42), ('fruit', 'blue', 'paint', 'fruit3')[k % 4], rot=(0, 13 * k, 0), bevel=.015)
        for k in range(4):
            s.tube([(-.9 + .5 * k, 1.05, .98), (-.55 + .5 * k, 1.05, 1.02)], .06, 'cream', n=6)
    s.tube([(-1.45, 2.05, .85), (0, 1.88, .92), (1.45, 2.05, .85)], .012, 'dark', n=3); s.box((0, 1.70, .93), (.62, .34, .04), 'wood', rot=(0, 0, 3)); s.box((0, 1.72, .96), (.42, .07, .02), 'white', rot=(0, 0, 3))


@prop(K, 64)
def Gazebo(s):
    """A bandstand 6 m across: a stone floor, seven posts grown like saplings into the roof's ribs, a roof like an upturned bluebell. The way in is -Z."""
    mats(s, 2.0); s.rings([s.ring((0, y, 0), r, r, 8, phase=.5) for y, r in ((0, 3.15), (.22, 3.10), (.30, 3.0))], 'tstone', cap0=False, crease=20)
    for k in range(8):
        a = k * math.tau / 8 - math.pi / 2; d = vec(math.cos(a), 0, math.sin(a)); e = vec(math.cos(a + math.tau / 8), 0, math.sin(a + math.tau / 8))
        if k:
            s.tube(bend([d * 2.7 + [0, .25, 0], d * 2.62 + [0, 1.6, 0], d * 2.75 + [0, 2.9, 0], d * 2.2 + [0, 3.6, 0]], 5), [.15, .11, .10, .10, .09, .05], 'post', n=6)
        if k not in (0, 7):
            for y in (.75, 1.05):
                s.tube([d * 2.68 + [0, y, 0], (d + e) * 1.36 + [0, y + .06, 0], e * 2.68 + [0, y, 0]], .045, 'post', n=4)
    s.rings([s.ring((0, y, 0), r, r, 8, phase=.5) for y, r in ((2.86, 3.75), (3.1, 3.30), (3.7, 2.55), (4.6, 1.75), (5.4, .85), (5.9, .28), (6.2, .12))], 'troof', cap0='ttrim', crease=25); s.lathe([(.12, 6.1), (.26, 6.3), (.18, 6.5), (.05, 6.7), (0, 6.95)], 'gold', n=8)
    s.tube([(0, 5.0, 0), (0, 3.5, 0)], .02, 'iron', n=3); lantern(s, (0, 3.2, 0), .22, .5, 'gold', 7)


@prop(K, 64)
def TrainingDummy(s):
    """A sack-headed straw knight on a post, a target painted on him. 2 m, facing +Z."""
    mats(s); s.paint('straw', 'fur', C(.90, .74, .38), color2=C(.72, .54, .24)); s.paint('sack', 'cloth', C(.80, .70, .52), folds=2); s.paint('red', 'plain', C(.86, .24, .20)); s.tube([(0, 0, 0), (0, 2.1, -.05)], [.10, .08], 'post', n=6); s.tube([(-.75, 1.42, 0), (.75, 1.48, 0)], .07, 'post', n=5)
    s.rings([s.ring((0, y, 0), rx, rz, 9) for y, rx, rz in ((.78, .26, .20), (1.0, .36, .26), (1.35, .38, .26), (1.55, .22, .18))], 'sack', crease=40); s.blob((0, 1.86, .02), (.21, .25, .21), 'sack', n=8, k=5)
    for q in (-1, 1):
        for k in range(4):
            a = k * 1.6; s.spike((q * .72, 1.47, 0), (q * .95, 1.42 + .12 * math.sin(a), .12 * math.cos(a)), .05, 'straw', n=4, steps=1); s.spike((.10 * q, .82, .05 * (k - 1.5)), (.22 * q + .04 * k, .42, .1 * (k - 1.5)), .05, 'straw', n=4, steps=1)
        s.box((q * .08, 1.90, .20), (.07, .02, .03), 'dark', rot=(0, 0, 45)); s.box((q * .08, 1.90, .20), (.07, .02, .03), 'dark', rot=(0, 0, -45))
    for r, m, z in ((.27, 'white', .30), (.18, 'red', .31), (.08, 'white', .32)):
        s.slab([(r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, math.tau, 13)[:-1]], .03, m, c=(0, 1.22, z - .03))


@prop(K, 16)
def FloatIsle(s):
    """An island adrift in the air, 10 across, turf on top (at y 0), roots of rock hanging under it 10 m."""
    mats(s, 99); r = np.random.default_rng(5); n = 11; q = r.uniform(.86, 1.12, n)
    R = lambda y, w, j=0: [(5 * w * q[k] * math.cos(k * math.tau / n + j * .08), y, 5 * w * q[k] * math.sin(k * math.tau / n + j * .08)) for k in range(n)]
    s.rings([R(0, .02), R(.02, .7), R(-.10, 1.0), R(-.7, 1.03)], 'ttop', cap0=False, cap1=False, crease=40); s.rings([R(-.6, 1.0), R(-1.6, .92, 1), R(-3.2, .62, 2), R(-5.0, .46, 3), R(-7.4, .20, 4), R(-10, .02, 5)], 'trock', cap0=False, crease=16)
    for x, z, h in ((2.4, 1.0, 5.4), (-2.2, -1.4, 6.2)):
        s.rings([s.ring((x, y, z), w, w, 6) for y, w in ((-1.6, 1.3), (-3.4, .7), (-h, .03))], 'trock', cap0=False, crease=16)


@prop(K, 64)
def Fountain(s):
    """The square's fountain without its water, 9 m across: an eight-lobed basin with a rolled lip, a stem of three carp standing on their tails,
    a star of gold for the crystal to hang over. Water lies at y .7, 4 m out; the star is at 3.2."""
    mats(s, 1.6); L = lambda y, r, k=.05: s.ring((0, y, 0), r, r, 24, shape=lambda a, p: p * (1 + k * math.cos(8 * a)))
    s.rings([L(-.05, 4.55), L(.20, 4.45), (L(.30, 4.15)), L(.70, 4.25), L(.86, 4.55), L(1.02, 4.55), L(1.06, 4.30), L(.98, 4.02), L(.25, 3.92), L(.24, .02)], 'tstone', cap0=False, crease=30); s.rings([L(1.03, 4.45), L(1.12, 4.36), L(1.06, 4.24)], 'tgold', cap0=False, cap1=False, crease=30)
    s.lathe([(1.15, .2), (1.0, .55), (.62, .8), (.50, 1.0)], 'tstone', n=9)
    for k in range(3):
        a = k * math.tau / 3
        with s.at((0, 0, 0), (0, math.degrees(a), 0)):
            s.tube(bend([(0, .55, .85), (0, 1.1, 1.05), (0, 1.9, .72), (0, 2.6, .34)], 6), [.36, .42, .40, .34, .26, .18, .11], 'tstone', n=8); s.blob((0, .55, 1.12), (.30, .30, .34), 'tstone', n=8, k=5); s.blob((0, .56, 1.42), (.13, .10, .08), 'dark', n=6, k=3)
            for q in (-1, 1):
                s.blob((q * .22, .68, 1.26), (.07, .08, .06), 'tgold', n=6, k=3); s.slab([(0, .1), (q * .62, .34), (q * .42, -.06), (0, -.14)], .05, 'tstone', c=(q * .26, .98, 1.0), rot=(0, 20 * q, 0))
            s.slab([(0, 0), (.50, .52), (.16, .42), (0, .62), (-.16, .42), (-.50, .52)], .08, 'tstone', c=(0, 2.55, .34), rot=(-22, 0, 0))
    s.rings([[((1.6 if k % 2 == 0 else .75) * q * math.cos(k * math.pi / 8), y, (1.6 if k % 2 == 0 else .75) * q * math.sin(k * math.pi / 8)) for k in range(16)] for y, q in ((3.10, .4), (3.2, 1), (3.30, .4))], 'tgold', crease=15)


@prop(K, 16, ground=None)
def WaterJet(s):
    """A jet from the basin's edge leaping in to the middle: from (0, 0, 0) up 1.6 and 2.4 along +Z, feathering. @Water."""
    mats(s, 99); P = [(0, 1.6 * math.sin(math.pi * u * .92), 2.4 * u) for u in np.linspace(0, 1, 9)]; s.tube(P, [.07, .08, .085, .09, .10, .11, .13, .15, .17], 'twater', n=5, cap0=False, cap1=False, crease=60)


@prop(K, 64)
def StarCrystal(s):
    """The Starfall Crystal: a six-sided giant of a stone with smaller ones grown into its waist. 3.4 m, centred."""
    mats(s); s.rings([[(r * math.cos(a), y, r * math.sin(a)) for a in np.linspace(0, math.tau, 7)[:-1]] for y, r in ((-1.7, .03), (-.62, .80), (.42, .92), (1.7, .03))], 'crystal', cap0=False, crease=8)
    for k in range(5):
        a = k * 1.257 + .3; d = vec(math.cos(a), 0, math.sin(a)); up = .55 if k % 2 else -.45; s.rings([[tuple(d * (.45 + 1.0 * u) + [0, up * u * 1.4 - .1, 0] + (np.array([math.cos(b) * -d[2], math.sin(b), math.cos(b) * d[0]]) * r)) for b in np.linspace(0, math.tau, 6)[:-1]] for u, r in ((0, .22), (.6, .20), (1.0, .01))], 'crystal', cap0=False, crease=8)


@prop(K, 128)
def Statue(s):
    """The founder: an old stag in a mage's robe, leaning on a staff, a star held up in one hand, on a plinth cut like a tree stump. 6.6 m, facing +Z."""
    mats(s, 1.6); st = 'tstone'
    s.rings([[(a * w, y, b * w) for a, b in ((-1, -1), (0, -1.06), (1, -1), (1.06, 0), (1, 1), (0, 1.06), (-1, 1), (-1.06, 0))] for y, w in ((0, 1.35), (.25, 1.28), (.35, 1.08), (1.35, 1.0), (1.45, 1.18), (1.65, 1.18))], st, cap0=False, crease=20)
    with s.at((0, 1.65, 0), scale=1.18):
        s.rings([s.ring((x, y, z), rx, rz, 11, shape=lambda a, p, y=y: p * (1 + (.09 if y < 1.2 else .03) * math.cos(a * 6))) for y, rx, rz, x, z in ((0, .80, .74, 0, 0), (.5, .66, .60, 0, 0), (1.3, .46, .42, .02, 0), (1.9, .48, .40, .02, .02), (2.3, .40, .32, 0, .04), (2.5, .20, .20, 0, .08))], st, cap0=False, crease=50)
        s.tube([(0, 2.4, .06), (0, 2.75, .14)], [.18, .16], st, n=7); s.blob((0, 2.95, .20), (.22, .24, .26), st, n=9, k=5); s.tube([(0, 2.93, .32), (0, 2.84, .58), (0, 2.80, .70)], [.17, .12, .09], st, n=7); s.spike((0, 2.76, .50), (0, 2.25, .42), .13, st, n=5, steps=2)
        for q in (-1, 1):
            s.tube([(q * .16, 3.08, .10), (q * .42, 3.12, .0)], [.08, .01], st, n=5, flat=(1, .5)); P = bend([(q * .10, 3.14, .12), (q * .38, 3.50, .0), (q * .50, 3.95, .10), (q * .34, 4.25, .22)], 5); s.tube(P, [.07, .06, .055, .05, .035, .005], st, n=5)
            for a, b in ((1, (q * .28, .22, .22)), (2, (q * .30, .20, .12)), (3, (-q * .02, .28, .22))):
                s.spike(P[a], np.array(P[a]) + b, .045, st, n=4, steps=1)
        s.tube(bend([(-.40, 2.25, .05), (-.66, 1.75, .18), (-.58, 1.45, .55)], 3), [.19, .20, .22, .16], st, n=7); s.blob((-.57, 1.45, .60), (.10, .12, .10), st, n=6, k=4); s.tube([(-.60, 0, .62), (-.57, 1.5, .60), (-.54, 3.2, .58)], [.06, .055, .05], 'tgold', n=6); s.tube([(-.54 + .2 * math.sin(a), 3.35 - .2 * math.cos(a) * 1, .58) for a in np.linspace(-.2, 4.6, 8)], .05, 'tgold', n=5)
        s.tube(bend([(.40, 2.25, .05), (.80, 2.35, .25), (.92, 2.95, .42)], 3), [.19, .20, .17, .11], st, n=7); s.blob((.92, 3.02, .44), (.10, .11, .10), st, n=6, k=4); s.slab([((.30 if k % 2 == 0 else .12) * math.sin(k * math.pi / 5), (.30 if k % 2 == 0 else .12) * math.cos(k * math.pi / 5)) for k in range(10)], .10, 'tgold', c=(.92, 3.42, .46))


@prop(K, 16, ground=None)
def DuelFloor(s):
    """A duelling circle's floor, 10 m radius: a dish of flags with a gold inlay and a broken kerb with four ways in (N, E, S, W)."""
    mats(s, 2.4); R = lambda y, r, n=48: [(r * math.sin(k * math.tau / n), y, r * math.cos(k * math.tau / n)) for k in range(n)]
    s.rings([R(.07, .02), R(.07, 4.8), R(.07, 9.6), R(.05, 9.78), R(-.2, 9.8)], 'tstone', cap0=False, cap1=False, crease=30); s.rings([R(.075, 9.42), R(.105, 9.50), R(.105, 9.62), R(.075, 9.70)], 'tgold', cap0=False, cap1=False, crease=30)
    r = np.random.default_rng(4)
    for k in range(40):
        a = (k + .5) * math.tau / 40; near = min(abs((math.degrees(a) - g + 180) % 360 - 180) for g in (0, 90, 180, 270))
        if near < 13:
            continue
        s.box((9.25 * math.sin(a), .20, 9.25 * math.cos(a)), (1.42, .36 + .06 * r.random(), .52), 'tstone', rot=(r.uniform(-3, 3), math.degrees(a) + r.uniform(-3, 3), r.uniform(-3, 3)), taper=(.9, .8))
    for g in range(4):
        for q in (-1, 1):
            a = g * math.pi / 2 + q * .26; s.rings([s.ring((9.25 * math.sin(a), y, 9.25 * math.cos(a)), w, w, 6) for y, w in ((0, .42), (.5, .34), (.62, .40), (.95, .10))], 'tstone', cap0=False, crease=20)


# ------------------------------------------------------------------ gates and ways through
@prop(K, 64)
def ExitArch(s):
    """A way out: two leaning stones and a capstone with claws of gold, a hole 2.2 wide and 3.2 tall between them."""
    mats(s)
    for q in (-1, 1):
        s.rings([[(q * (1.10 + x0 + a * w), y, b * d) for a, b in ((0, -1), (1, -1), (1, 1), (0, 1))] for y, x0, w, d in ((0, 0, .62, .36), (1.2, .0, .48, .30), (2.6, .0, .46, .28), (3.3, -.12, .56, .30))], 'tstone', cap0=False, crease=16)
        s.tube(bend([(q * 1.45, 3.2, .1), (q * 1.9, 3.7, .1), (q * 1.6, 4.25, .1), (q * 1.1, 4.3, .1)], 5), [.13, .12, .10, .08, .05, .01], 'tgold', n=5)
    s.rings([[(x, y + .26 * (1 - (x / 1.9) ** 2), z) for y, z in ((3.2, -.38), (3.2, .38), (3.75, .32), (3.75, -.32))] for x in (-1.8, -.9, 0, .9, 1.8)], 'tstone', crease=16); s.gem((0, 3.78, .36), .20, .5, 'tgold', n=6)


@prop(K, 64)
def PortalArch(s):
    """A portal's frame, a hole 2.6 wide and 4.5 tall coming to a point: ribs of stone like crossed tusks, a gold star over them."""
    mats(s)
    for q in (-1, 1):
        s.rings([[(q * 1.62 + a * w, y, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, .55), (.45, .48), (.55, .34))], 'tstone', cap0=False, crease=20)
        s.tube(bend([(q * 1.62, .4, 0), (q * 1.62, 2.8, 0), (q * 1.35, 3.9, 0), (q * .55, 4.75, 0), (-q * .35, 5.35, 0)], 7), [.34, .31, .30, .30, .29, .27, .22, .05], 'tstone', n=7); s.tube(bend([(q * 1.62, 1.0, .30), (q * 1.62, 2.8, .30), (q * 1.32, 3.9, .28), (q * .5, 4.7, .25)], 5), .06, 'tgold', n=4)
    s.slab([((.46 if k % 2 == 0 else .19) * math.sin(k * math.pi / 5), (.46 if k % 2 == 0 else .19) * math.cos(k * math.pi / 5)) for k in range(10)], .20, 'tgold', c=(0, 5.5, .15)); s.box((0, .05, 0), (4.4, .10, 1.5), 'tstone')


@prop(K, 16)
def TownArch(s):
    """Two wind-worn pillars of banded rock leaning into a natural arch, a hole 3.8 wide and 5.6 tall, a boulder balanced on top."""
    mats(s, 99); r = np.random.default_rng(6); P = bend([(-2.75, -.1, 0), (-2.75, 2.6, 0), (-2.55, 5.0, 0), (0, 6.7, 0), (2.55, 5.0, 0), (2.8, 2.6, 0), (2.7, -.1, 0)], 13); W = [1.25, .95, .80, .85, .80, .75, .72, .70, .74, .80, .85, .82, .95, 1.3]
    s.tube(P, [w * r.uniform(.92, 1.06) for w in W], 'trock', n=8, crease=14, cap0=False, cap1=False); s.blob((.3, 7.75, .05), (1.3, .62, .9), 'trock', n=8, k=5, power=2.8, crease=14)
    for q in (-1, 1):
        s.blob((q * 3.6, .35, .5), (.8, .6, .7), 'trock', n=7, k=4, power=2.8, crease=14)
    s.gem((0, 6.65, .82), .30, .8, 'tgold', n=6)


@prop(K, 64, behind=[((-20, -20, .02), (20, 30, 9))])
def TunnelMouth(s):
    """The stone front of a street tunnel seen from -Z (the tunnel runs to +Z): a hole 5 wide and 5 tall between two piers of heavy courses, each stone laid a little out of true, a curled horn of rock on
    either pier, a lantern under it, and a crown of long and short arch stones with a traveller's star on the one that holds the rest. The game stretches it to the tunnel. Slots @Stone, @Gold, Glow."""
    mats(s, 2.4); g = np.random.default_rng(12); s.paint('iron', 'metal', C(.24, .23, .28))
    def stone(x, y0, y1, w, d, e=.07, k=.93):          # one stone of a pier: its edges worn, its back in the hill
        s.rings([[(x + a * w * q, y, z * q) for a, z in ((-1, 0), (-1, d), (1, d), (1, 0))] for y, q in ((y0, k), (y0 + e, 1.0), (y1 - e, 1.0), (y1, k))], 'tstone', closed=False, cap0=False, cap1=True, crease=20)
    with s.at((0, 0, 0), (0, 180, 0)):
        for q in (-1, 1):
            Y = (-.3, .62, 1.50, 2.28, 3.06, 3.74, 4.36)
            for j in range(6): u = j / 5; stone(q * (3.30 - .04 * u) + g.uniform(-.05, .05), Y[j], Y[j + 1] - .02, (.90 - .20 * u) * g.uniform(.95, 1.05), (1.42 - .40 * u) * g.uniform(.95, 1.05))
            stone(q * 3.26, 4.34, 4.62, .84, 1.16); stone(q * 3.26, 4.60, 4.98, .98, 1.32, .09)
            s.tube(bend([(q * 3.30, 4.9, .62), (q * 3.36, 5.8, .62), (q * 3.72, 6.7, .60), (q * 4.40, 7.35, .58), (q * 4.95, 7.25, .56)], 7), [.66, .60, .52, .42, .32, .21, .11, .02], 'tstone', n=6, cap0=False, crease=16); [s.rings([s.ring((q * (3.30 + .05 * k), y + a, .62), r + b, r + b, 6) for a, b in ((-.09, 0), (-.05, .09), (.05, .09), (.09, 0))], 'tgold', cap0=False, cap1=False, crease=20) for k, (y, r) in enumerate(((5.20, .64), (5.52, .61)))]
            s.tube([(q * 3.26, 4.05, 1.0), (q * 3.26, 4.12, 1.72), (q * 3.26, 3.95, 1.80)], .05, 'iron', n=4)
            with s.at((q * 3.26, 0, 1.80)): s.rings([s.ring((0, y, 0), r, r, 6) for y, r in ((3.96, .05), (3.80, .27), (3.72, .27))], 'iron', cap0=False, crease=20); s.rings([s.ring((0, y, 0), r, r, 6) for y, r in ((3.72, .17), (3.50, .22), (3.22, .15))], 'glow', cap0=False, crease=30); s.rings([s.ring((0, y, 0), r, r, 6) for y, r in ((3.24, .20), (3.16, .22), (3.04, .06))], 'iron', cap0='iron', crease=20)
        n = 11; I = lambda a: vec(2.52 * math.cos(a), 4.34 + .72 * math.sin(a)); N = lambda a: vec(.66 * math.cos(a), math.sin(a)) / math.hypot(.66 * math.cos(a), math.sin(a))
        for k in range(n):
            a0, a1 = math.pi * (k + .05) / n, math.pi * (k + .95) / n; key = k == n // 2; l = 1.62 if key else (1.18, .90)[k % 2] * g.uniform(.95, 1.05); w = .16 if key else 0; O = [I(a0), I(a1), I(a1) + N(a1 + w) * l, I(a0) + N(a0 - w) * l]
            s.slab([tuple(p) for p in O], 1.10 if key else (.92, .80)[k % 2], 'tstone', c=(0, 0, .56 if key else .46), inset=.12, bulge=.07, crease=16)
        c = (0, 5.86, 1.22); s.slab([((.50 if k % 4 == 0 else .30 if k % 2 == 0 else .13) * math.sin(k * math.tau / 16), (.50 if k % 4 == 0 else .30 if k % 2 == 0 else .13) * math.cos(k * math.tau / 16)) for k in range(16)], .10, 'tgold', c=c, bulge=.10, crease=10); s.tube([(c[0] + .40 * math.cos(a), c[1] + .40 * math.sin(a), c[2] - .01) for a in np.linspace(0, math.tau, 13)], .045, 'tgold', n=4)


@prop(K, 16, ground=None)
def Grille(s):
    """A portcullis, 5 x 5 m, centred: bars forged with a twist, points at the foot. Its middle at y 0."""
    mats(s); s.paint('tmetal', 'tile', C(1, 1, 1), slot='@Metal')
    for k in range(8):
        x = -2.19 + .625 * k; s.rings([[(x + .085 * math.cos(a + u * 5), -2.35 + 4.8 * u, .085 * math.sin(a + u * 5)) for a in np.linspace(0, math.tau, 5)[:-1]] for u in np.linspace(0, 1, 6)], 'tmetal', cap0=False, crease=10); s.spike((x, -2.3, 0), (x, -2.65, 0), .13, 'tmetal', n=4, steps=1)
    for k in range(5):
        y = -2.0 + 1.05 * k; s.box((0, y, 0), (4.95, .15, .13), 'tmetal')
        for j in range(8):
            s.blob((-2.19 + .625 * j, y, 0), (.13, .12, .13), 'tmetal', n=5, k=3)


@prop(K, 64)
def StreetArch(s):
    """The arch over a street's way in: two carved trunks 3.3 m out, a sagging beam 6 m up on crooked braces, lanterns swinging, chains for the sign."""
    mats(s)
    for q in (-1, 1):
        x = q * 3.3; s.tube(bend([(x, 0, 0), (x + q * .10, 2.4, 0), (x - q * .06, 4.6, 0), (x, 6.35, 0)], 5), [.34, .27, .25, .23, .22, .20], 'tbark', n=7); s.lathe([(.46, 0), (.44, .3), (.32, .5)], 'tstone', n=7) if False else [s.blob((x + .36 * math.cos(a), .12, .36 * math.sin(a)), (.22, .18, .2), 'tstone', n=6, k=3, power=2.8, crease=20) for a in (.3, 1.5, 2.8, 4.1, 5.3)]
        s.tube(bend([(x, 4.5, 0), (x - q * .5, 5.4, 0), (x - q * 1.3, 5.95, 0)], 3), [.14, .12, .11, .10], 'tbark', n=5); s.blob((x, 6.75, 0), (.26, .34, .26), 'tgold', n=8, k=5); s.spike((x, 7.0, 0), (x + .05, 7.6, 0), .12, 'tgold', n=5)
        s.tube([(x, 5.6, 0), (x + q * .7, 5.85, 0)], [.07, .05], 'iron', n=4); s.tube([(x + q * .66, 5.84, 0), (x + q * .66, 5.62, 0)], .015, 'iron', n=3); lantern(s, (x + q * .66, 5.25, 0), .21, .5, 'iron', 6)
        for k in range(4):
            s.ringtube((q * 1.6, 5.75 - .17 * k, 0), .07, .02, 'iron', n=6, k=3, rot=(0, 90 * (k % 2), 0))
    s.tube([(x, 6.10 - .16 * math.cos(x / 3.9 * 1.57), 0) for x in (-4.0, -2.6, -1.2, 0, 1.2, 2.6, 4.0)], [.17, .20, .20, .21, .20, .20, .17], 'tbark', n=7, cap0=True)


# ------------------------------------------------------------------ the boss towers (Unity metres at radius 5: the game stretches them sideways)
def boss(s, desert):
    mats(s, 3.0); s.paint('blazon', 'cloth', C(.92, .92, .92), folds=3, slot='Paint'); r = 5.0; n = 8; R = lambda y, q, ph=.5: s.ring((0, y, 0), r * q, r * q, n, phase=ph); ap = .924
    prof = ((-.3, 1.30), (1.1, 1.22), (2.2, 1.06), (9, .96), (20, .90), (26.0, .92))
    s.rings([R(y, q) for y, q in prof], 'twall', cap0=False, cap1=False, crease=20)
    w = lambda y: np.interp(y, [p[0] for p in prof], [p[1] for p in prof]) * r * ap
    for y in (7.5, 14.5, 21.5):
        q = w(y) / r / ap; s.rings([R(y + a, q * b) for a, b in ((-.35, 1.0), (-.2, 1.05), (.2, 1.05), (.35, 1.0))], 'tgold', cap0=False, cap1=False, crease=20)
    for k in range(n):          # ribs up the corners, a window on every other face of each storey
        a = (k + .5) * math.tau / n; d = vec(math.cos(a), 0, math.sin(a)); s.tube([d * (np.interp(y, [p[0] for p in prof], [p[1] for p in prof]) * r + .05) + [0, y, 0] for y in (0, 2.2, 9, 20, 27.4)], [.70, .55, .42, .36, .40], 'tstone', n=5)
        for j, y in enumerate((4.6, 11, 18, 24)):
            f = k + (0 if j % 2 == 0 else 1)
            if f % 2 and not (j == 0 and k == 2):
                b = f * 45; z = np.interp(y, [p[0] for p in prof], [p[1] for p in prof]) * r * ap
                with s.at((0, y, 0), (0, b, 0)):
                    slit(s, .70, 2.2, z - .02)
    s.rings([R(y, q) for y, q in ((25.4, .92), (26.6, 1.14), (27.2, 1.20), (28.3, 1.20), (28.3, 1.05), (27.3, 1.04), (27.3, .02))], 'tstone', cap0=False, crease=20)
    for k in range(16):
        a = k * math.tau / 16; e = 1.12 * r * ap / math.cos((a + math.pi / 8) % (math.pi / 4) - math.pi / 8)
        s.rings([[((e + z * dd) * math.sin(a) + x * ww * math.cos(a), y, (e + z * dd) * math.cos(a) - x * ww * math.sin(a)) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, ww, dd in ((28.2, .60, .40), (29.4, .55, .36), (29.45, .66, .46), (29.95, .25, .05))], 'tstone', cap0=False, crease=20)
    if desert:
        s.rings([R(y, q) for y, q in ((27.2, .78), (31.2, .70), (31.5, .86), (32.0, .84))], 'twall', cap0=False, cap1='tstone', crease=20); top = 32.0
        for q in (-1, 1):
            s.tube(bend([(q * 3.4, 31.8, 0), (q * 5.0, 32.8, 0), (q * 4.6, 34.6, 0), (q * 3.0, 35.4, 0)], 5), [.55, .52, .44, .34, .20, .03], 'tstone', n=6)
    else:
        s.rings([s.ring((dx, y, 0), r * q, r * q, n, phase=.5) for y, q, dx in ((29.0, 1.0, 0), (29.3, .92, 0), (32.0, .60, .05), (35.0, .30, .2), (37.0, .13, .5))], 'troof', cap0='tstone', crease=22); top = 37.0
        for k in range(4):
            with s.at((0, 30.4, 0), (0, 90 * k + 45, 0)):
                panes(s, 0, 0, 1.2, 1.6, 3.9, 2, 3, 'point', mat='glow'); [quad(s, (0, 2.5, 4.4), (q * 1.2, .7, 4.4), (q * 1.2, .7, 2.6), (0, 2.5, 1.9), 'troof') for q in (-1, 1)]
    cx = 0 if desert else .5
    for k in range(4):
        a = k * 1.571; d = vec(math.cos(a), 0, math.sin(a)); s.tube([vec(cx, top - .3, 0) + d * .3, vec(cx, top + .6, 0) + d * .9, vec(cx, top + 1.9, 0) + d * .75], [.16, .13, .02], 'tgold', n=5)
    s.rings([[(cx + q * math.cos(a), y, q * math.sin(a)) for a in np.linspace(0, math.tau, 7)[:-1]] for y, q in ((top + .1, .04), (top + 1.0, .62), (top + 1.7, .70), (top + 3.0, .03))], 'crystal', cap0=False, crease=8)
    # the way in, on +Z: a jaw of stone with a dark throat, a blazon over it
    z = w(2) ; s.mesh(np.array([(-1.15, .1, z + 1.05), (1.15, .1, z + 1.05), (1.15, 2.6, z + 1.05), (0, 3.9, z + 1.05), (-1.15, 2.6, z + 1.05)]), [(0, 1, 2, 3, 4)], 'dark', orient=False)
    for q in (-1, 1):
        s.rings([[(q * 1.6 + a * ww, y, z - .8 + b) for a, b in ((-1, 0), (-1, dd), (1, dd), (1, 0))] for y, ww, dd in ((0, .62, 2.3), (2.6, .52, 2.1), (3.0, .50, 2.05))], 'tstone', closed=False, cap0=False, cap1=False, crease=20); s.tube([(q * 1.6, 2.7, z + 1.05), (q * 1.1, 3.8, z + 1.1), (0, 4.5, z + 1.15)], [.50, .46, .42], 'tstone', n=6)
        for k in range(3):
            s.spike((q * (.35 + .38 * k), 3.55 - .38 * k, z + 1.15), (q * (.30 + .36 * k), 2.95 - .36 * k, z + 1.2), .13, 'tgold', n=4, steps=1)
    with s.at((0, 12.6, w(11) + .05)):
        rod(s, 2.4); hang(s, 2.0, 5.0, 'blazon', tail=.7)


@prop(K, 64)
def BossTower(s):
    boss(s, False)


@prop(K, 64)
def BossTowerDesert(s):
    boss(s, True)


# ------------------------------------------------------------------ inside the towers
@prop(K, 16)
def ChamberPillar(s):
    """A pillar 10 m tall, 1.2 thick, its foot a coil of tail and its head a spread of wings. Stretched to the room."""
    mats(s, 3.0); s.rings([s.ring((0, y, 0), r, r, 8, phase=.5) for y, r in ((0, .95), (.4, .90), (.5, .68), (1.0, .60), (8.4, .54), (8.7, .62), (9.3, .95), (10, 1.15))], 'tstone', cap0=False, cap1=False, crease=30); s.ringtube((0, .72, 0), .66, .15, 'tstone', n=12, k=5, rot=(82, 0, 0)); s.rings([s.ring((0, y, 0), r, r, 8, phase=.5) for y, r in ((8.35, .56), (8.5, .68), (8.65, .58))], 'tgold', cap0=False, cap1=False, crease=30)


@prop(K, 48, ground=None)
def Torch(s):
    """A torch in an iron fist on a wall at z 0 (it leans out to +Z): the fist at y 0, the flame's foot at y .62, .55 out."""
    mats(s); s.slab([(-.14, -.26), (.14, -.26), (.18, .2), (0, .34), (-.18, .2)], .06, 'iron', c=(0, 0, .03)); s.tube([(0, .0, .04), (0, .04, .28), (0, .10, .40)], [.05, .05, .06], 'iron', n=5); s.tube([(0, -.28, .30), (0, .56, .53)], [.045, .08], 'post', n=6); s.lathe([(.0, 0)], 'iron') if False else s.rings([s.ring((0, y, z), r, r, 7) for y, z, r in ((.42, .50, .08), (.52, .53, .14), (.64, .56, .16))], 'iron', cap1='ember', crease=30)


@prop(K, 64)
def FireBowl(s):
    """A brazier on three lion's paws, 1.05 to its coals."""
    mats(s); s.lathe([(.20, .36), (.52, .62), (.62, .92), (.68, .98), (.60, 1.0)], 'iron', n=10, cap1='ember')
    for k in range(3):
        a = k * 2.094 + .5; d = vec(math.cos(a), 0, math.sin(a)); s.tube([d * .34 + [0, .66, 0], d * .62 + [0, .42, 0], d * .48 + [0, .16, 0], d * .60 + [0, .05, 0]], [.09, .09, .07, .10], 'gold', n=6)
    for k in range(7):
        a = k * 2.4; q = .13 * math.sqrt(k); s.blob((q * math.cos(a) * 1.2, 1.02, q * math.sin(a) * 1.2), (.15, .11, .14), 'ember' if k % 3 else 'dark', n=5, k=3)


@prop(K, 96)
def Throne(s):
    """A boss's seat: a high back like folded wings, arms ending in claws round balls of crystal. 3.4 m, facing +Z."""
    mats(s); s.box((0, .16, 0), (2.8, .32, 2.2), 'tstone', taper=(.94, .94)); s.box((0, .62, -.05), (1.7, .66, 1.3), 'tgold', taper=(.95, .95)); s.box((0, 1.0, .05), (1.4, .16, 1.1), 'paint', bevel=.04)
    for q in (-1, 1):
        s.slab([(0, 0), (q * .85, .1), (q * 1.05, 1.5), (q * .95, 2.6), (q * .62, 2.0), (q * .45, 2.9), (q * .18, 2.2), (0, 2.5)], .20, 'tgold', c=(0, .95, -.68), rot=(-6, 0, 0)); s.box((q * .92, 1.32, .0), (.26, .22, 1.25), 'tgold', taper=(.9, 1)); s.box((q * .92, .85, .1), (.22, .8, .9), 'tgold'); s.gem((q * .92, 1.52, .62), .16, .34, 'crystal', n=6)
        for k in range(3):
            s.spike((q * .92 + .11 * (k - 1), 1.35, .62), (q * .92 + .06 * (k - 1), 1.62, .72), .045, 'tgold', n=4, steps=1)
    s.sheet(lambda u, v: vec((v - .5) * 1.1, 1.1 + 1.7 * u, -.52 - .12 * u + .04 * math.sin(v * 9)), 2, 3, .05, 'paint')


@prop(K, 64)
def Obelisk(s):
    """The stone in the middle of a sigil, 3 m: four-sided, twisted a quarter turn as it climbs, claws of gold at the top."""
    mats(s); s.rings([[(w * math.cos(a + tw), y, w * math.sin(a + tw)) for a in np.linspace(0, math.tau, 5)[:-1]] for y, w, tw in ((0, .95, .785), (.35, .86, .785), (.45, .64, .785), (1.3, .57, 1.18), (2.2, .50, 1.57), (2.75, .46, 1.75))], 'tstone', cap0=False, crease=18)
    for k in range(4):
        a = k * math.pi / 2 + .18; d = vec(math.cos(a), 0, math.sin(a)); s.tube([d * .38 + [0, 2.6, 0], d * .60 + [0, 3.0, 0], d * .52 + [0, 3.45, 0], d * .25 + [0, 3.6, 0]], [.12, .11, .07, .01], 'tgold', n=5)
