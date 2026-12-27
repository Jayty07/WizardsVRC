"""What streets have to look at and click on (family Sight): quest props, chests, shop counters, a railway and its trains, the saloon's, the hotel's
and the tavern's own pieces, and what lies on the sea floor. Fronts face +Z; wall pieces stand on z = 0. Slots: Paint, Glow, Glass, Neon, Crystal,
Leaf, Petal; tiles @Stone, @Wall, @Trim, @Roof, @Gold, @Wood, @Metal, @Rock."""
import math

import numpy as np

from people import dk, lt
from props import prop
from props_green import greens
from props_rooms import candle, kit, open_book, paw
from props_street import cog, wheel
from props_town import beam, panes, quad
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec

S = 'Sight'
TAU = math.tau
WALL = [((-20, -20, -9), (20, 30, -.02))]


def mats(s, step=2.6):
    kit(s)
    for n in ('Roof', 'Metal', 'Rock'):
        s.paint('t' + n.lower(), 'tile', C(1, 1, 1), slot='@' + n)
    s.paint('neon', 'glow', C(1, 1, 1), slot='Neon', cool=C(.85, .8, .9)); s.paint('coin', 'metal', C(1, .82, .30)); s.paint('rust', 'metal', C(.56, .34, .22), rust=C(.40, .22, .15), rust_at=.5); s.paint('rock', 'stone', C(.64, .60, .58), crack=4); s.paint('sandrock', 'stone', C(.80, .60, .42), crack=4); s.paint('soil', 'plain', C(.42, .30, .21), brush=.8); s.paint('sackc', 'cloth', C(.80, .68, .48), folds=4, patches=True)
    s.paint('hull', 'metal', C(.95, .95, .95), slot='Paint'); s.paint('trim', 'metal', C(.95, .95, .95), slot='Trim'); s.paint('board', 'wood', C(.72, .53, .35), grain='x', planks=4); s.paint('boardy', 'wood', C(.72, .53, .35), grain='y', planks=5); s.step = step


def poly(r, n, turn=0.0, inner=None):
    return [((r if k % 2 == 0 or inner is None else inner) * math.sin(k * TAU / n + turn), (r if k % 2 == 0 or inner is None else inner) * math.cos(k * TAU / n + turn)) for k in range(n)]


def pane(s, a, b, c, d, t, mat, under):
    """A thick sheet, a b c d going round as seen from outside: its top one paint, its underside and edges another."""
    P = np.array([a, b, c, d], float); n = np.cross(P[1] - P[0], P[2] - P[0]); n /= np.linalg.norm(n); s.rings([P - n * t, P], under, cap0=under, cap1=mat, crease=20)


def disc(s, c, r, d, rim, face, n=14, r1=None):
    """A plate standing up, facing +Z: rim and face."""
    x, y, z = c; r1 = r1 or r * .82
    s.rings([[(x + q * math.cos(a), y + q * math.sin(a), z + e) for a in np.linspace(0, TAU, n + 1)[:-1]] for e, q in ((-d / 2, r * .96), (0, r), (d / 2, r), (d / 2 + .02, r1), (d / 2, r1 * .98))], rim, cap1=face, crease=25)


# ------------------------------------------------------------------ what quests are made of
@prop(S, 64)
def QuestLamp(s):
    """A street lamp that has gone out: a crane-necked post with an empty cage at 4.3 for the flame to come back to."""
    mats(s); s.lathe([(.36, 0), (.34, .14), (.20, .26), (.16, .42), (.20, .50), (.11, .60)], 'stone', n=9); s.tube(bend([(0, .5, 0), (.05, 1.7, 0), (-.05, 2.7, 0), (0, 3.62, 0)], 6), [.10, .09, .082, .078, .075, .072, .08], 'iron', n=7); s.lathe([(.07, 3.56), (.26, 3.72), (.30, 3.80), (.12, 3.84)], 'iron', n=8)
    for k in range(6):
        a = k * TAU / 6; d = vec(math.cos(a), 0, math.sin(a)); s.tube(bend([d * .24 + [0, 3.78, 0], d * .44 + [0, 4.20, 0], d * .34 + [0, 4.74, 0]], 4), .026, 'iron', n=4)
    s.lathe([(.46, 4.70), (.50, 4.76), (.28, 4.92), (.08, 5.14), (.04, 5.30), (0, 5.34)], 'iron', n=6, cap0='iron')
    for q in (-1, 1):
        s.tube(bend([(q * .05, 3.0, 0), (q * .42, 3.1, 0), (q * .40, 3.5, 0), (q * .20, 3.42, 0)], 6), .024, 'iron', n=4)


@prop(S, 64)
def Pedestal(s):
    """A toad of stone with its mouth open to the sky, to hold something precious: .75 across, .66 high."""
    mats(s); s.lathe([(.40, 0), (.40, .07), (.32, .10)], 'stone', n=9); s.blob((0, .30, .0), (.34, .25, .32), 'stone', n=10, k=5); s.lathe([(.22, .42), (.31, .54), (.29, .62), (.20, .60), (.05, .54)], 'stone', n=10)
    for q in (-1, 1):
        s.blob((q * .17, .52, .22), (.08, .09, .08), 'stone', n=7, k=4); s.blob((q * .17, .54, .285), (.04, .045, .025), 'gold', n=6, k=3); paw(s, (q * .24, .08, .24), .10, 'stone'); s.blob((q * .30, .22, -.08), (.13, .14, .20), 'stone', n=7, k=4)


@prop(S, 96, ground=None)
def Relic(s):
    """Something precious, shining: a crescent and a star bound in gold wire round a glowing stone. .7 m, centred."""
    mats(s); s.gem((0, 0, 0), .17, .46, 'glow', n=7); moon = [(.33 * math.cos(a), .33 * math.sin(a)) for a in np.linspace(.75, TAU - .75, 13)] + [(.10 + .27 * math.cos(a), .27 * math.sin(a)) for a in np.linspace(TAU - 1.05, 1.05, 11)]
    s.slab(moon, .07, 'gold', c=(-.02, 0, 0), rot=(0, 0, 150)); s.slab(poly(.13, 10, 0, .055), .06, 'gold', c=(.20, .23, 0)); s.ringtube((0, 0, 0), .26, .016, 'gold', n=14, k=4, rot=(70, 0, 20)); s.ringtube((0, 0, 0), .26, .016, 'gold', n=14, k=4, rot=(60, 80, 0))


@prop(S, 64)
def SignPost(s):
    """A leaning signpost, a crow on it reading over your shoulder: the board 1.7 x .65 at 2, facing +Z."""
    mats(s); s.tube(bend([(0, 0, -.03), (.06, .9, -.03), (-.03, 1.8, -.03), (.03, 2.55, -.03)], 5), [.12, .095, .085, .08, .075, .07], 'darkt', n=6); s.blob((.05, .04, 0), (.28, .11, .24), 'rock', n=7, k=3); s.slab([(-.84, -.30), (.66, -.34), (.92, -.02), (.70, .32), (-.82, .34), (-.74, .02)], .09, 'board', c=(0, 2.0, .06), rot=(0, 0, 2))
    [s.blob((x, y, .115), .025, 'iron', n=5, k=3) for x, y in ((-.64, 2.2), (-.64, 1.8), (.6, 1.82), (.6, 2.22))]
    with s.at((.03, 2.55, 0), (0, 20, 0)):
        s.blob((0, .17, -.02), (.10, .12, .15), 'ink', n=7, k=4, rot=(-24, 0, 0)); s.blob((0, .31, .06), (.075, .075, .08), 'ink', n=7, k=4); s.spike((0, .30, .12), (0, .27, .25), .03, 'gold', n=4, steps=1); s.slab([(-.05, 0), (.05, 0), (.04, -.24), (-.04, -.24)], .025, 'ink', c=(0, .16, -.12), rot=(-60, 180, 0)); [s.blob((q * .045, .33, .11), .015, 'gold', n=5, k=3) for q in (-1, 1)]


@prop(S, 64)
def Totem(s):
    """An old station of warding: a stone cap on a pillar with a rune's hollow, 1.7 m, for a crystal to hang over."""
    mats(s); s.rings([[(a * w, y, b * w) for a, b in ((-1, -.4), (-.4, -1), (.4, -1), (1, -.4), (1, .4), (.4, 1), (-.4, 1), (-1, .4))] for y, w in ((0, .62), (.16, .60), (.22, .44), (.9, .36), (1.24, .38), (1.32, .54), (1.46, .56), (1.52, .40))], 'stone', cap0=False, crease=20)
    for k in range(4):
        with s.at((0, 0, 0), (0, 90 * k, 0)):
            s.slab(poly(.17, 8, .39, .08), .05, 'glow', c=(0, .74, .39)); s.spike((.30, 1.44, .30), (.44, 1.78, .44), .10, 'stone', n=4, steps=2, curl=(.04, 0, .04))


# ------------------------------------------------------------------ treasure (a chest's front is +Z; its lid's hinge is at (0, .94, -.43))
@prop(S, 64, n=3)
def ChestBox(s, i):
    """A chest without its lid, on its feet at y .30, brim-full of coins: 0 an oaken one with a face of iron teeth, 1 a strongbox bound in rope and brass, 2 a steel one with a dial."""
    mats(s); m = ('darky', 'boardy', 'steel')[i]; b = ('iron', 'brass', 'brass')[i]; s.rings([[(.70 * a * w, y, .43 * e * w) for a, e in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.36, .90), (.50, .95), (.90, 1.02), (.94, 1.02), (.94, .92), (.86, .90))], m, cap1='coin', crease=20)
    for q in (-1, 1):
        for z in (-1, 1):
            paw(s, (q * .55, .29, z * .34), .10, b, 0 if z > 0 else 180); s.tube([(q * .665, .42, z * .40), (q * .715, .93, z * .435)], .045, b, n=4)
        s.tube([(q * .36, .38, .40), (q * .38, .92, .445)], .04, b, n=4, flat=(1.4, .7)); s.tube(bend([(q * .70, .80, .12), (q * .82, .64, .10), (q * .82, .64, -.10), (q * .70, .80, -.12)], 5), .028, 'rope' if i == 1 and False else b, n=5)
    r = np.random.default_rng(2 + i)
    for k in range(12):
        a = k * 2.4; q = math.sqrt((k + .5) / 12); s.lathe([(.055, 0), (.06, .012), (.055, .024)], 'coin', n=7) if False else None
        with s.at((.55 * q * math.cos(a), .90 + .05 * (1 - q), .28 * q * math.sin(a)), (r.uniform(-50, 50), 0, r.uniform(-50, 50))):
            s.rings([s.ring((0, y, 0), .065, .065, 7) for y in (-.012, .012)], 'coin')
    s.blob((0, .84, 0), (.56, .12, .30), 'coin', n=10, k=4); s.gem((.24, .98, .06), .06, .16, 'crystal', n=6, rot=(20, 0, 30))
    if i == 0:
        [s.spike((-.27 + .18 * k, .93, .44), (-.27 + .18 * k, .80, .48), .05, 'bone', n=4, steps=1) for k in range(4)]
    elif i == 1:
        s.paint('rope', 'rope', C(.74, .58, .36)); s.belt((0, .62, 0), .72, .46, .06, .03, 'rope', n=12, power=9)
    else:
        disc(s, (0, .66, .44), .15, .05, 'brass', 'page', 12); [s.tube([(0, .66, .50), (.17 * math.cos(a), .66 + .17 * math.sin(a), .50)], .018, 'brass', n=4) for a in (.5, 2.6, 4.7)]


@prop(S, 64, n=3, ground=None)
def ChestLid(s, i):
    """The chests' lids: the hinge at the origin, the front .87 on, domed; 0 has eyes and upper teeth, 1 a lock like a bull's nose, 2 a riveted dome."""
    mats(s); m = ('darky', 'boardy', 'steel')[i]; b = ('iron', 'brass', 'brass')[i]; A = np.linspace(0, math.pi, 7); arc = lambda x, k=1.0: [(x, .02 + .30 * k * math.sin(a), .435 - .455 * k * math.cos(a)) for a in A]
    s.rings([arc(x) for x in (-.73, -.70, .70, .73)], m, closed=False, cap0=False, cap1=False, crease=35); [s.mesh(np.array(arc(q * .73)), [tuple(range(7))], m, orient=False) for q in (-1, 1)]; quad(s, (-.72, .02, -.02), (.72, .02, -.02), (.72, .02, .89), (-.72, .02, .89), m)
    for x in (-.70, -.37, .37, .70):
        s.tube(arc(x, 1.03), .038, b, n=4, flat=(1.4, .7))
    if i == 0:
        [s.blob((q * .20, .24, .74), (.10, .09, .07), 'gold', n=8, k=4) for q in (-1, 1)]; [s.blob((q * .20, .24, .80), (.035, .05, .03), 'ink', n=6, k=3) for q in (-1, 1)]; [s.spike((-.36 + .18 * k, .03, .88), (-.36 + .18 * k, -.12, .92), .05, 'bone', n=4, steps=1) for k in range(5)]
    else:
        s.slab([(-.12, .12), (.12, .12), (.14, -.06), (0, -.18), (-.14, -.06)], .07, 'gold', c=(0, .02, .92)); s.blob((0, .0, .965), (.025, .045, .012), 'ink', n=5, k=3)
        if i == 2:
            [s.blob((x, .02 + .30 * math.sin(a), .435 - .455 * math.cos(a)), .03, 'brass', n=5, k=3) for x in (-.54, -.18, .18, .54) for a in (.9, 2.24)]


@prop(S, 64)
def ChestPlinth(s):
    """Two steps of old stone with roots growing over them: 1.95 x 1.35, .30 high."""
    mats(s); greens(s); s.box((0, .07, 0), (1.95, .15, 1.35), 'stone', bevel=.024); s.box((0, .22, 0), (1.70, .16, 1.12), 'stone', bevel=.024); s.tube(bend([(-1.0, .02, .2), (-.86, .20, .5), (-.5, .16, .62), (-.3, .06, .74)], 6), [.05, .05, .045, .04, .035, .03, .01], 'darkt', n=5); s.blob((.82, .14, .52), (.18, .05, .14), 'moss', n=7, k=3)


# ------------------------------------------------------------------ shops
def counter(s, w, d, h=1.1):
    """A shop's counter: its front bellied and winding, the corners carved as two swans with their necks bent, a brass rail under the lip."""
    n = 9; F = [(w / 2 * u, d / 2 * (.90 + .10 * math.cos(u * math.pi * 1.5))) for u in np.linspace(1, -1, n)]; O = [(-w / 2, -d / 2), (w / 2, -d / 2)] + F
    s.rings([[(x * k, y, z * (q if z > 0 else k)) for x, z in O] for y, k, q in ((0, .97, 1.0), (.10, .97, 1.0), (.14, .93, .90), (.42, .94, 1.0), (.78, .92, .86), (h - .10, .97, .98), (h, 1.06, 1.08), (h + .07, 1.06, 1.08))], 'boardy', cap0=False, cap1='wood', crease=24)
    for q in (-1, 1):
        x, z = q * (w / 2 - .20), d / 2 - .02; s.tube(bend([(x, .10, z + .02), (x + q * .10, .30, z + .10), (x - q * .02, .56, z + .08), (x + q * .07, .82, z + .06), (x + q * .02, .98, z + .13), (x - q * .10, .96, z + .16)], 9), [.09, .12, .13, .10, .075, .06, .055, .055, .06, .03], 'dark', n=6, crease=40); s.spike((x - q * .08, .965, z + .155), (x - q * .22, .90, z + .18), .04, 'gold', n=4, steps=1); s.blob((x - q * .02, 1.0, z + .19), .018, 'gold', n=5, k=3); s.rings([[(x + a * .13 * k, y, z + b * .10 * k + .03) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, k in ((0, 1.0), (.09, 1.0), (.13, .7))], 'dark', cap0=False, crease=20)
    s.tube([(x * 1.0, h - .10, z * 1.02 + .02) for x, z in F], .028, 'gold', n=4)


@prop(S, 128)
def ShopCounter(s):
    """A shop's counter with an awning's worth of goods: potions, a lantern, a bolt of cloth, scales, a cat's bell. 2.3 wide, 1.17 high."""
    mats(s); counter(s, 2.2, .82); T = 1.17; cols = dict(p0=C(.96, .30, .36), p1=C(.40, .82, .98), p2=C(.56, .95, .42)); [s.paint(k, 'glow', c, hot=lt(c, .6)) for k, c in cols.items()]
    for k, (x, z, m) in enumerate(((-.90, .10, 'p0'), (-.70, -.14, 'p1'), (-.62, .20, 'p2'))):
        with s.at((x, T, z)):
            s.blob((0, .11, 0), .115, m, n=8, k=5); s.tube([(0, .20, 0), (0, .33, 0)], .035, m, n=6); s.tube([(0, .32, 0), (0, .38, 0)], .04, 'wood', n=6)
    with s.at((-.05, T, 0)):
        s.lathe([(.10, 0), (.09, .03), (.025, .05), (.02, .42)], 'brass', n=8); s.tube(bend([(-.26, .40, 0), (0, .46, 0), (.26, .40, 0)], 4), .018, 'brass', n=5)
        for q in (-1, 1):
            [s.tube([(q * .26, .40, 0), (q * .26 + .09 * math.cos(a), .14, .09 * math.sin(a))], .005, 'brass', n=3) for a in (0, 2.1, 4.2)]; s.lathe([(0, .11), (.09, .13), (.10, .15)], 'brass', n=8, cap1='coin') if q > 0 else s.lathe([(0, .11), (.09, .13), (.10, .15)], 'brass', n=8, cap1='brass')
    with s.at((.62, T + .11, -.08), (0, 14, 90)):
        s.rings([s.ring((0, y, 0), .11, .11, 9) for y in (-.32, .32)], 'pad', cap0='page', cap1='page')
    s.box((.62, T + .03, .20), (.42, .06, .20), 'b1', rot=(0, -8, 0), bevel=.01); s.gem((.92, T + .16, .20), .08, .30, 'crystal', n=6)


@prop(S, 128)
def CardCounter(s):
    """The Library's card counter: stacks of gold-edged cards, a fan of them, a spellbook open on a rest. 2.3 wide, 1.17 high."""
    mats(s); counter(s, 2.2, .82); T = 1.17; s.paint('card', 'plain', C(.36, .24, .56), brush=.2)
    for k, (x, n) in enumerate(((-.82, 5), (-.52, 8), (-.22, 11))):
        for j in range(n):
            s.box((x + .008 * math.sin(j * 3), T + .010 + .016 * j, -.02), (.21, .013, .31), 'gold' if j % 2 else 'page', rot=(0, 10 * k - 8 + 3 * math.sin(j * 5), 0))
        s.box((x, T + .010 + .016 * n, -.02), (.21, .012, .31), 'card', rot=(0, 10 * k - 8, 0)); s.box((x, T + .018 + .016 * n, -.02), (.09, .006, .09), 'gold', rot=(0, 45, 0))
    for k in range(5):
        with s.at((.16, T + .02, .20), (0, 0, 0)):
            s.box((0, .012 * k, .0), (.17, .008, .26), 'page' if k % 2 else 'card', rot=(0, -44 + 20 * k, 0))
    s.slab([(-.36, 0), (.36, 0), (.30, .24), (-.30, .24)], .05, 'dark', c=(.68, T, -.10), rot=(-22, 0, 0)); open_book(s, (.68, T + .16, .02), .66, .42, (32, 180, 0), 'b4')


# ------------------------------------------------------------------ the kobolds' claims
@prop(S, 64)
def DigHole(s):
    """A hole freshly dug, 2 m across, a rampart of spoil round it, a ladder's head sticking out: 3 m over all."""
    mats(s); r = np.random.default_rng(6); n = 13; W = lambda y, w, j: [((w + .10 * r.random()) * math.cos(k * TAU / n), y + (.10 * r.random() if j else 0), (w + .10 * r.random()) * math.sin(k * TAU / n)) for k in range(n)]
    s.rings([W(-.01, 1.52, 0), W(.20, 1.28, 1), W(.24, 1.08, 1), W(.03, .92, 0)], 'soil', cap0=False, cap1='ink', crease=50)
    for k in range(7):
        a = k * 2.4 + .4; s.blob((1.34 * math.cos(a), .12, 1.34 * math.sin(a)), (.17, .12, .15), 'rock', n=6, k=3, power=2.6, crease=25)
    with s.at((-.3, 0, -.45), (-16, 0, 0)):
        for q in (-1, 1):
            s.tube([(q * .24, 0, 0), (q * .22, 1.36, 0)], .036, 'woodt', n=5)
        [s.tube([(-.24, y, 0), (.24, y + .02, 0)], .028, 'woodt', n=5) for y in (.38, .74, 1.10)]


@prop(S, 64)
def DirtHeap(s):
    """The spoil heap with a shovel stuck in it and a hard hat on the handle: 2.6 x 1.8, 1.7 to the hat."""
    mats(s); s.rings([s.ring((x, y, z), w, w * .78, 11, shape=lambda a, p: p * (1 + .10 * math.sin(a * 3))) for x, y, z, w in ((0, 0, 0, 1.25), (-.05, .28, 0, 1.02), (-.12, .60, 0, .60), (-.14, .86, 0, .20), (-.14, .90, 0, .02))], 'soil', cap0=False, crease=55); s.blob((.70, .18, .34), (.48, .30, .40), 'soil', n=8, k=4)
    for k in range(6):
        a = k * 2.4; s.blob((.95 * math.cos(a), .16 + .1 * (k % 2), .66 * math.sin(a)), (.12, .09, .11), 'rock', n=5, k=3)
    s.tube([(.30, .42, .42), (.52, 1.48, .56)], .034, 'woodt', n=5); s.slab([(-.15, 0), (.15, 0), (.17, -.26), (0, -.42), (-.17, -.26)], .04, 'steel', c=(.32, .52, .43), rot=(-6, 0, -12)); s.lathe([(.05, 0)], 'woodt') if False else None
    with s.at((.53, 1.50, .57), (8, 0, -14)):
        s.lathe([(.25, 0), (.24, .03), (.17, .05), (.15, .14), (0, .20)], 'gold', n=9, cap0='ink'); s.blob((0, .10, .15), (.045, .045, .04), 'flame', n=6, k=3)


@prop(S, 64)
def KoboldCart(s):
    """A kobold's ore cart, one wheel too big, gold showing in the load and a pick hooked on the side: 1.5 x 1.1, 1.3 high."""
    mats(s); s.rings([[(.66 * a * w, y, .43 * b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.34, .80), (.40, .84), (.90, 1.06), (.92, 1.0), (.84, .96))], 'boardy', cap1='soil', crease=20); s.belt((0, .82, 0), .715, .48, .07, .02, 'iron', n=12, power=14); s.belt((0, .48, 0), .60, .39, .06, .02, 'iron', n=12, power=14)
    for x, r in ((-.42, .24), (.42, .30)):
        for z in (-1, 1):
            wheel(s, (x, r, z * .50), r, axis='z', spokes=5, rim='rust', tyre='iron', w=.07)
        s.tube([(x, r, -.52), (x, r, .52)], .03, 'iron', n=5)
    s.blob((0, .86, 0), (.58, .22, .36), 'soil', n=10, k=4)
    for k in range(9):
        a = k * 2.4; q = math.sqrt((k + .5) / 9); s.blob((.46 * q * math.cos(a), 1.04 - .10 * q, .28 * q * math.sin(a)), (.09, .06, .08), 'coin' if k % 2 else 'rock', n=6, k=3, power=2.6, crease=25)
    with s.at((.74, .72, .12), (0, 0, 16)):
        s.tube([(0, -.55, 0), (0, .55, 0)], .03, 'woodt', n=5); s.tube(bend([(-.36, .38, 0), (0, .53, 0), (.36, .38, 0)], 5), [.006, .035, .05, .05, .035, .006], 'steel', n=4)


@prop(S, 96)
def PanCrate(s):
    """A keg stood on end for a table: a gold pan with colour in it, a mug, a map held down with a rock. .8 across, .7 high."""
    mats(s); n = 12; s.rings([s.ring((0, y, 0), r, r, n) for y, r in ((0, .27), (.06, .29), (.30, .345), (.54, .29), (.585, .275))], 'boardy', cap0=False, crease=22); [s.rings([s.ring((0, y + a, 0), r + b, r + b, n) for a, b in ((-.03, 0), (-.03, .014), (.03, .014), (.03, 0))], 'iron', cap0=False, cap1=False, crease=20) for y, r in ((.08, .297), (.20, .332), (.40, .332), (.51, .300))]; s.tube([(0, .30, .335), (0, .30, .40)], [.035, .025], 'dark', n=6)
    for k in range(4): x = -.27 + .18 * k; l = math.sqrt(max(.01, .385 ** 2 - x * x)) * (1.0 + .05 * (-1) ** k); s.box((x, .605, .01 * (-1) ** k), (.172, .035, 2 * l), 'dark' if k % 2 else 'boardy', bevel=.008)
    s.lathe([(.12, .62), (.24, .69), (.26, .70), (.23, .68), (.10, .64)], 'iron', n=11, cap1='soil'); [s.blob((.07 * math.cos(k * 2.1), .655, .07 * math.sin(k * 2.1)), .026, 'coin', n=5, k=3) for k in range(4)]; s.box((.17, .628, -.21), (.30, .01, .20), 'page', rot=(0, 14, 0)); s.blob((.24, .65, -.22), (.05, .035, .045), 'rock', n=5, k=3)
    with s.at((-.24, .622, .18), (0, 40, 0)): s.lathe([(.042, 0), (.050, .02), (.046, .10), (.040, .09)], 'iron', n=8, cap1='soil'); s.tube(bend([(.046, .085, 0), (.085, .075, 0), (.080, .035, 0), (.046, .025, 0)], 4), .009, 'iron', n=4)


@prop(S, 64)
def ClaimLamp(s):
    """A lantern on a hook held up by a crooked mine timber: 2.3 m, the light .42 out along +X at 1.85."""
    mats(s); s.box((0, 1.1, 0), (.17, 2.2, .15), 'darky', rot=(0, 0, 3), bevel=.024); s.tube(bend([(-.08, 2.10, 0), (.18, 2.32, 0), (.42, 2.22, 0), (.42, 2.10, 0)], 5), .032, 'iron', n=5); s.blob((0, .06, 0), (.26, .12, .24), 'rock', n=7, k=3)
    with s.at((.42, 1.86, 0)):
        s.lathe([(.13, .14), (.15, .17), (.06, .25), (.02, .28)], 'iron', n=6, cap0='iron'); s.lathe([(.09, -.15), (.13, -.06), (.13, .08), (.11, .14)], 'glow', n=6); s.lathe([(.13, -.20), (.14, -.16), (.10, -.14)], 'iron', n=6)


@prop(S, 64)
def ClaimSign(s):
    """A company's sign nailed together from a coffin lid and hope: the board 1.8 x .75 at 1.5, facing +Z (its face at z .05)."""
    mats(s); s.tube([(-.55, 0, -.03), (-.50, 1.86, -.03)], .06, 'darkt', n=5); s.tube([(.58, 0, -.03), (.50, 1.80, -.03)], .06, 'darkt', n=5); s.slab([(-.90, -.30), (-.80, -.40), (.84, -.36), (.92, .30), (.76, .40), (.10, .36), (-.88, .38)], .08, 'board', c=(0, 1.5, .01), rot=(0, 0, 1)); [s.blob((x, y, .055), .024, 'iron', n=5, k=3) for x, y in ((-.52, 1.76), (.50, 1.74), (-.54, 1.25), (.53, 1.24))]
    s.blob((.78, 1.95, .0), (.09, .08, .05), 'bone', n=6, k=4); [s.blob((.78 + q * .035, 1.96, .045), .018, 'ink', n=5, k=3) for q in (-1, 1)]


# ------------------------------------------------------------------ Bigdig's street corners
@prop(S, 64)
def NeonSign(s):
    """A neon sign on two pipes: a lizard with dice for a back, winking. 3.3 x 1.7 at 3.6, facing +Z."""
    mats(s)
    for q in (-1, 1):
        s.tube([(q * 1.28, 0, -.02), (q * 1.30, 2.9, -.02), (q * 1.24, 4.5, -.02)], [.12, .09, .08], 'rust', n=7); s.lathe([(.24, 0)], 'iron') if False else s.blob((q * 1.28, .04, -.02), (.24, .09, .24), 'iron', n=8, k=3); s.belt((q * 1.29, 1.5, -.02), .11, .11, .09, .03, 'iron', n=7)
    s.slab([(-1.62, -.70), (-1.40, -.84), (1.40, -.84), (1.62, -.70), (1.62, .60), (1.2, .84), (-1.2, .84), (-1.62, .60)], .16, 'iron', c=(0, 3.6, .04)); O = [(-1.50, -.66), (-1.34, -.74), (1.34, -.74), (1.50, -.66), (1.50, .56), (1.12, .74), (-1.12, .74), (-1.50, .56), (-1.50, -.66)]
    s.tube([(x, 3.6 + y, .17) for x, y in O], .038, 'neon', n=4); s.tube([(x, 3.6 + y, .17) for x, y, _ in bend([(-1.2, -.34, 0), (-.9, -.44, 0), (-.5, .10, 0), (.1, .30, 0), (.62, .16, 0), (.95, .28, 0), (1.12, .05, 0), (.80, -.10, 0)], 12)], .045, 'glow', n=4)
    for x, y in ((-.30, -.08), (.42, .02)):
        s.tube([(x, 3.6 + y, .17), (x - .12, 3.6 + y - .26, .17), (x + .08, 3.6 + y - .34, .17)], .036, 'glow', n=4)
    s.tube([(.86, 3.68, .18), (.98, 3.72, .18)], .03, 'neon', n=4)
    for k, x in enumerate((-.52, -.10)):
        s.slab([(-.15, -.15), (.15, -.15), (.15, .15), (-.15, .15)], .05, 'neon', c=(x, 4.06 + .04 * k, .17), rot=(0, 0, 18 - 30 * k))


@prop(S, 64)
def BlastBarrel(s):
    """A barrel of blasting powder with a grinning skull stencilled on it, a fuse curling from its bung: .88 across, 1.2 high."""
    mats(s); s.paint('red', 'wood', C(.80, .17, .13), grain='y', planks=11); s.paint('yellow', 'plain', C(.97, .80, .20)); st = dict(shape=lambda a, p: p * (1 + .014 * math.cos(a * 11))); s.loft([((0, 0, 0), .35, .35, st), ((0, .3, 0), .42, .42, st), ((0, .6, 0), .44, .44, st), ((0, .9, 0), .42, .42, st), ((0, 1.2, 0), .35, .35, st), ((0, 1.2, 0), .30, .30), ((0, 1.15, 0), .29, .29)], 'red', n=11, cap1='dark')
    for y, r in ((.13, .385), (1.07, .385)):
        s.belt((0, y, 0), r, r, .07, .02, 'iron', n=11)
    s.belt((0, .60, 0), .438, .438, .34, .012, 'yellow', n=11); s.blob((0, .65, .43), (.11, .10, .04), 'ink', n=8, k=4); s.blob((0, .545, .43), (.07, .045, .035), 'ink', n=6, k=3); [s.blob((q * .042, .65, .468), (.026, .03, .01), 'yellow', n=6, k=3) for q in (-1, 1)]; s.tube(bend([(0, 1.14, 0), (.04, 1.32, .02), (.16, 1.36, .06), (.14, 1.48, .10)], 6), .022, 'page', n=4); s.blob((.14, 1.50, .10), .045, 'flame', n=6, k=3)


@prop(S, 96)
def GoldPile(s):
    """A heap of singing gold with a crown, a chalice, gems and a pick stuck in it: 2.6 across, 2.2 to the pick."""
    mats(s); r = np.random.default_rng(4); s.rings([s.ring((x, y, 0), w, w * .92, 13, shape=lambda a, p: p * (1 + .09 * math.sin(a * 4 + 1))) for x, y, w in ((0, 0, 1.30), (0, .28, 1.08), (.05, .62, .66), (.08, .86, .26), (.08, .92, .03))], 'coin', cap0=False, crease=40)
    for k in range(18):
        a = k * 2.4; q = math.sqrt((k + .5) / 18); s.blob((1.12 * q * math.cos(a), .84 - .74 * q, 1.02 * q * math.sin(a)), (.16, .10, .14), 'coin', n=6, k=3, power=2.8, crease=20, rot=(r.uniform(-40, 40), r.uniform(0, 180), 0))
    for k, (x, y, z) in enumerate(((.62, .60, .42), (-.55, .62, .50), (-.10, .72, .72), (.85, .34, -.2))):
        s.gem((x, y, z), .11, .32, 'crystal', n=6, rot=(20 * k - 30, 0, 25 - 20 * k))
    with s.at((-.55, .82, -.10), (-16, 0, 20)):
        s.rings([[((.20 + .03 * (y > .1)) * math.cos(a), y + (.09 if j % 2 == 0 and y > .1 else 0), (.20 + .03 * (y > .1)) * math.sin(a)) for j, a in enumerate(np.linspace(0, TAU, 13)[:-1])] for y in (0, .12)], 'gold', cap0='coin', cap1='ink', crease=20); [s.blob((.225 * math.cos(a), .06, .225 * math.sin(a)), .03, 'crystal', n=5, k=3) for a in np.linspace(0, TAU, 7)[:-1]]
    with s.at((.30, .84, .34), (24, 0, -30)):
        s.lathe([(.11, 0), (.09, .02), (.025, .05), (.025, .14), (.10, .22), (.12, .34), (.10, .34), (.07, .24)], 'gold', n=9)
    with s.at((.20, .7, -.15), (0, 0, -16)):
        s.tube([(0, 0, 0), (0, 1.40, 0)], .05, 'woodt', n=6); s.tube(bend([(-.56, 1.12, 0), (0, 1.34, 0), (.56, 1.12, 0)], 6), [.01, .05, .075, .08, .075, .05, .01], 'steel', n=4)


@prop(S, 96)
def SlotMachine(s):
    """A one-armed bandit shaped like a toad in a waistcoat: reels in its belly, coins for a tongue, a lever for an arm. 1.2 wide, 2.4 high."""
    mats(s); s.paint('toad', 'plain', C(.72, .17, .22), brush=.4); s.rings([[(a * w, y, .40 * b * d) for a, b in ((-1, -1), (1, -1), (1, .6), (.7, 1), (-.7, 1), (-1, .6))] for y, w, d in ((0, .56, 1.05), (.14, .56, 1.05), (.20, .48, .92), (.70, .50, .95), (1.74, .48, .92), (1.86, .56, 1.04), (1.94, .54, 1.0))], 'toad', crease=22)
    s.box((0, 1.42, .37), (.86, .60, .06), 'gold', bevel=.02); [s.rings([[(x + e, 1.42 + .24 * math.sin(a), .36 + .09 * math.cos(a)) for a in np.linspace(-1.5, 1.5, 6)] for e in (-.11, .11)], 'page', closed=False, cap0=False, cap1=False, crease=60) for x in (-.26, 0, .26)]; [s.slab(poly(.075, 10, 0, .035), .02, m, c=(x, 1.42, .46)) for x, m in ((-.26, 'red'), (0, 'neon'), (.26, 'red'))]; s.box((0, 1.42, .465), (.80, .018, .01), 'red')
    s.rings([[(.34 * a, .72 + .10 * b, .38 + e) for a, b in ((-1, .6), (-.6, 1), (.6, 1), (1, .6), (.7, -1), (-.7, -1))] for e in (0, .10, .10, .02)], 'gold', cap0=False, cap1='ink') if False else s.box((0, .76, .42), (.66, .16, .16), 'ink'); s.slab([(-.36, .10), (-.30, -.10), (.30, -.10), (.36, .10)], .07, 'gold', c=(0, .74, .52)); [s.blob((-.18 + .12 * k, .82, .47), (.055, .03, .05), 'coin', n=6, k=3) for k in range(4)]; s.slab([(-.12, 0), (.12, 0), (.10, -.30), (0, -.36), (-.10, -.30)], .03, 'coin', c=(0, .72, .56), rot=(-8, 0, 0))
    for q in (-1, 1):
        s.blob((q * .28, 2.02, .20), (.19, .19, .19), 'toad', n=8, k=5); s.blob((q * .28, 2.05, .33), (.11, .11, .08), 'glow', n=8, k=4); s.blob((q * .28, 2.05, .40), (.075, .025, .02), 'ink', n=6, k=3); paw(s, (q * .36, 0, .40), .14, 'gold'); s.tube([(q * .54, .2, .28), (q * .52, 1.8, .26)], .028, 'gold', n=4)
    s.tube(bend([(.52, 1.10, 0), (.74, 1.16, .02), (.76, 1.70, .02)], 5), [.055, .05, .04, .035, .035, .035], 'brass', n=6); s.blob((.76, 1.80, .02), .115, 'red', n=8, k=5); s.lathe([(.12, 1.94), (.17, 2.0), (.15, 2.16), (.08, 2.28), (0, 2.32)], 'neon', n=8)


@prop(S, 96)
def CardTable(s):
    """A card table with a game walked away from: green baize, a gold-studded rim, cards, chips, a revolver of a candle, four velvet stools drawn up. 3.3 across, 4.7 with the stools."""
    mats(s); s.paint('baize', 'cloth', C(.13, .48, .27), brush=.35); s.rings([s.ring((0, y, 0), w, w, 16) for y, w in ((.84, 1.40), (.86, 1.62), (.96, 1.66), (1.02, 1.60), (1.00, 1.48))], 'wood', cap1='baize', crease=30); [s.blob((1.655 * math.cos(a), .94, 1.655 * math.sin(a)), .03, 'gold', n=5, k=3) for a in np.linspace(0, TAU, 17)[:-1]]; s.lathe([(.60, 0), (.56, .10), (.26, .20), (.18, .40), (.24, .60), (.50, .86)], 'darkt', n=9)
    for k in range(4):
        a = k * TAU / 4; d = vec(math.sin(a), 0, math.cos(a)); f = vec(d[2], 0, -d[0])
        for j in range(3):
            s.box(d * 1.05 + f * (.15 * (j - 1)) + [0, 1.012 + .004 * j, 0], (.15, .008, .22), 'page' if (k + j) % 3 else 'b0', rot=(0, math.degrees(a) + 16 * (1 - j), 0))
        for j, m in enumerate(('red', 'gold', 'b1')):
            h = .05 + .035 * ((k + j) % 4); c = d * 1.12 + f * (.40 + .15 * j); s.rings([s.ring((c[0], y, c[2]), .062, .062, 8) for y in (1.0, 1.0 + h)], m)
        c = d * 2.12; s.lathe([(.17, 0), (.16, .04), (.05, .08), (.045, .54)], 'brass', n=7) if False else None
        with s.at(c):
            s.lathe([(.18, 0), (.17, .04), (.06, .08), (.05, .52)], 'brass', n=8); s.rings([s.ring((0, y, 0), w, w, 10) for y, w in ((.52, .22), (.56, .27), (.66, .28), (.70, .22), (.71, .03))], 'pad', crease=45)
    for k in range(6):
        s.box((.12 * (k % 3) - .12, 1.012 + .003 * k, .10 * (k // 3) - .05), (.14, .008, .20), 'page', rot=(0, 37 * k, 0))
    candle(s, (.36, 1.0, -.25), .22, .04, 'brass')


@prop(S, 96)
def Roulette(s):
    """A roulette wheel in a bowl on lions' feet, its spindle a mermaid's tail, and behind it (z -2.1) the betting table with its cloth. The wheel is 2.3 across, 1.16 high."""
    mats(s); s.paint('baize', 'cloth', C(.13, .48, .27), brush=.35); s.paint('black', 'plain', C(.12, .10, .13), brush=.3); s.lathe([(.62, .10), (.70, .20), (.55, .34), (.72, .56), (1.06, .92), (1.15, 1.06), (1.16, 1.14), (1.06, 1.17), (1.0, 1.10)], 'wood', n=16, cap1='brass')
    for k in range(4):
        a = k * TAU / 4 + .78; paw(s, (.58 * math.sin(a), 0, .58 * math.cos(a)), .13, 'brass', math.degrees(a)); s.tube([(.55 * math.sin(a), .10, .55 * math.cos(a)), (.50 * math.sin(a), .34, .50 * math.cos(a))], .08, 'brass', n=5)
    for k in range(16):
        a0, a1 = k * TAU / 16, (k + .92) * TAU / 16; P = lambda r, a, y: (r * math.cos(a), y, r * math.sin(a)); s.mesh(np.array([P(.98, a0, 1.125), P(.98, a1, 1.125), P(.46, a1, 1.06), P(.46, a0, 1.06)]), [(3, 2, 1, 0)], 'red' if k % 2 else 'black', orient=False)
    s.lathe([(.44, 1.07), (.30, 1.13), (.10, 1.17), (.07, 1.28), (.11, 1.34), (.03, 1.42)], 'gold', n=10); [s.tube([(0, 1.24, 0), (.24 * math.cos(a), 1.25, .24 * math.sin(a))], .022, 'gold', n=4) for a in (0, 1.57, 3.14, 4.71)]; s.blob((.62, 1.15, .34), .05, 'white', n=6, k=4)
    with s.at((0, 0, -2.1)):
        s.rings([[(1.30 * a * w, y, .70 * b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.80, .96), (.88, 1.02), (1.0, 1.02), (1.03, .97), (1.01, .94))], 'wood', cap1='baize', crease=20)
        for q in (-1, 1):
            for z in (-1, 1):
                s.lathe([(.05, 0), (.08, .1), (.05, .3), (.10, .56), (.07, .82)], 'darkt', n=7) if False else s.tube([(q * 1.08, 0, z * .50), (q * 1.12, .34, z * .54), (q * 1.06, .84, z * .50)], [.06, .10, .08], 'darkt', n=6)
        for k in range(12):
            s.box((-.95 + .38 * (k % 6), 1.016, -.22 + .44 * (k // 6)), (.33, .010, .38), 'red' if (k + k // 6) % 2 else 'black')
        for k, m in enumerate(('gold', 'b1', 'gold', 'red')):
            s.rings([s.ring((-.80 + .52 * k, y, .1 * (-1) ** k), .07, .07, 8) for y in (1.02, 1.08 + .05 * k)], m)


# ------------------------------------------------------------------ the railway
@prop(S, 32)
def Track(s):
    """Four metres of narrow railway along Z: ten sleepers no two alike on a low bed of stones, spiked rails 1.5 apart."""
    mats(s, 99); s.paint('gravel', 'stone', C(.55, .48, .43), crack=12); s.rings([[(x, y, z) for x, y in ((-1.55, -.02), (-1.15, .075), (1.15, .075), (1.55, -.02))] for z in (-2, 2)], 'gravel', closed=False, cap0=False, cap1=False, orient=False) if False else quad(s, (-1.15, .07, -2), (-1.15, .07, 2), (1.15, .07, 2), (1.15, .07, -2), 'gravel')
    for q in (-1, 1):
        quad(s, *(((q * 1.15, .07, -2), (q * 1.15, .07, 2), (q * 1.55, -.02, 2), (q * 1.55, -.02, -2)) if q > 0 else ((q * 1.55, -.02, -2), (q * 1.55, -.02, 2), (q * 1.15, .07, 2), (q * 1.15, .07, -2))), 'gravel')
    r = np.random.default_rng(5)
    for k in range(6):
        s.box((r.uniform(-.06, .06), .10, -1.67 + .667 * k), (2.3 + r.uniform(-.1, .1), .11, .24), 'dark', rot=(0, r.uniform(-4, 4), 0), bevel=.02)
    for q in (-1, 1):
        s.rings([[(q * .75 + x, y, z) for x, y in ((-.075, .15), (-.03, .18), (-.05, .26), (.05, .26), (.03, .18), (.075, .15))] for z in (-2, 2)], 'steel', closed=False, cap0=False, cap1=False, crease=20)


@prop(S, 64)
def Locomotive(s):
    """A steam engine 7.5 long pointing +Z, armoured, with a catfish's face: whiskers of brass, a lamp for an eye. Slots Paint (its iron), Trim, Glow."""
    mats(s, 99); L = 7.5; B = 1.95
    s.rings([[(q * math.cos(a), B + q * math.sin(a), z) for a in np.linspace(0, TAU, 13)[:-1]] for z, q in ((-1.7, .98), (.4, 1.0), (.5, 1.05), (.6, 1.0), (2.3, .95), (2.9, .92), (3.1, .98), (3.3, .80), (3.42, .30))], 'hull', cap0=False, cap1='trim', crease=30); s.ringtube((0, B, 3.16), .97, .06, 'trim', n=14, k=4)
    for z in (-1.1, 1.5):
        s.ringtube((0, B, z), .98, .05, 'trim', n=14, k=4)
    s.lathe([(.26, 0), (.24, .5), (.34, .72), (.52, 1.02), (.56, 1.16), (.42, 1.18), (.38, 1.02)], 'hull', n=11, cap1='ink') if False else None
    with s.at((0, 2.75, 2.05)):
        s.lathe([(.30, 0), (.24, .20), (.24, .62), (.40, .84), (.62, 1.10), (.64, 1.24), (.46, 1.28), (.40, 1.10)], 'hull', n=11, cap1='ink'); s.ringtube((0, 1.20, 0), .63, .05, 'trim', n=12, k=4, rot=(90, 0, 0))
    with s.at((0, 2.86, .2)):
        s.lathe([(.46, 0), (.48, .20), (.34, .46), (.10, .58), (.06, .70), (0, .72)], 'trim', n=10)
    with s.at((0, 2.86, -1.0)):
        s.lathe([(.10, 0), (.08, .24), (.16, .32), (.10, .46), (0, .48)], 'trim', n=8)
    s.rings([[(.34 * math.cos(a), 2.42 + .34 * math.sin(a), z) for a in np.linspace(0, TAU, 11)[:-1]] for z, w in ((3.2, 1), (3.62, 1))], 'trim', cap1='glow', crease=20); s.slab([(-.42, .16), (.42, .16), (.30, .34), (-.30, .34)], .50, 'trim', c=(0, 2.42, 3.40))
    for q in (-1, 1):       # whiskers, eyes, lips
        s.tube(bend([(q * .55, 1.62, 3.28), (q * 1.05, 1.42, 3.70), (q * 1.40, 1.62, 3.55), (q * 1.62, 1.40, 3.30)], 7), [.05, .05, .045, .04, .035, .03, .022, .01], 'trim', n=5); s.blob((q * .62, 2.42, 3.10), (.18, .18, .16), 'trim', n=8, k=4); s.blob((q * .64, 2.44, 3.24), (.09, .09, .05), 'ink', n=6, k=3)
    s.tube(bend([(-.70, 1.52, 3.18), (-.3, 1.32, 3.42), (.3, 1.32, 3.42), (.70, 1.52, 3.18)], 6), .06, 'trim', n=5)
    s.rings([[(1.20 * a * w, y, -2.45 + .98 * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.95, .96), (1.1, 1.0), (3.45, .98), (3.55, 1.0))], 'hull', crease=20); s.rings([[(x, 3.52 + .34 * math.cos(x * 1.12), z) for x in np.linspace(-1.42, 1.42, 7)] for z in (-3.75, -1.18)], 'trim', closed=False, cap0=False, cap1=False, crease=40); s.rings([[(x, 3.44 + .34 * math.cos(x * 1.12), z) for x in np.linspace(1.42, -1.42, 7)] for z in (-3.75, -1.18)], 'trim', closed=False, cap0=False, cap1=False, crease=40)
    for q in (-1, 1):
        with s.at((q * 1.205, 0, -2.45), (0, 90 * q, 0)):
            panes(s, 0, 2.1, 1.1, 1.05, .01, 2, 2, 'round', mat='glow'); s.tube([(-.62, 2.06, .03), (.62, 2.06, .03)], .04, 'trim', n=4)
        s.slab([(-1.2, 0), (2.9, 0), (2.7, .60), (2.1, .78), (1.5, .60), (.4, .84), (-.6, .60), (-1.2, .74)], .10, 'hull', c=(q * 1.08, 1.02, 0), rot=(0, -90, 0)); [s.blob((q * 1.14, 1.14, z), .045, 'trim', n=5, k=3) for z in np.linspace(-1.0, 2.6, 8)]
        for z, r in ((2.25, .62), (.45, .74), (-1.45, .74)):
            wheel(s, (q * 1.18, r, z), r, axis='x', spokes=7, rim='hull', tyre='hull', hub='trim', w=.14)
        s.tube([(q * 1.34, .62, 2.25), (q * 1.36, .56, .45), (q * 1.34, .62, -1.45)], .055, 'trim', n=5); s.box((q * 1.24, 1.0, 2.75), (.30, .42, .95), 'hull', bevel=.02)
    s.box((0, .74, -.2), (1.7, .34, 7.1), 'hull')
    with s.at((0, 0, -3.43), (0, 180, 0)):        # the cab's back: the footplate's door, two round windows, the coal in its bunker, a red lamp
        s.box((0, 1.95, .02), (.86, 1.9, .06), 'ink'); s.slab([(-.50, 2.82), (.50, 2.82), (.44, 3.06), (0, 3.18), (-.44, 3.06)], .10, 'trim', c=(0, 0, .05)); [s.tube([(q * .47, 1.0, .06), (q * .47, 2.86, .06)], .05, 'trim', n=5) for q in (-1, 1)]; [disc(s, (q * .84, 2.55, .02), .24, .10, 'trim', 'glow', 12) for q in (-1, 1)]; s.blob((0, 1.35, .05), (.30, .24, .06), 'glow', n=9, k=4)
        s.rings([[(1.12 * a * w, y, .04 + .62 * b) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, w in ((.80, .96), (1.30, 1.0), (1.38, 1.04))], 'hull', cap1='coal', crease=20); [s.blob((-.8 + .32 * k, 1.42 + .05 * (k % 2), .34 + .10 * (k % 3 - 1)), (.20, .15, .18), 'coal', n=6, k=3, power=2.6, crease=25) for k in range(6)]; s.blob((.78, 3.15, .08), (.09, .11, .08), 'red', n=7, k=4)
    for k in range(9):          # the cowcatcher's comb
        x = -1.08 + .27 * k; s.tube([(x, .86, 3.45), (x * .55, .12, 4.45 - .5 * abs(x))], [.05, .035], 'trim', n=4)
    s.tube(bend([(-1.15, .14, 3.75), (0, .10, 4.45), (1.15, .14, 3.75)], 4), .06, 'trim', n=5)


@prop(S, 64)
def CattleCar(s):
    """A slatted cattle car, 6 long, along Z: a bull's skull on its door, straw through the slats, one board kicked out."""
    mats(s, 99); s.paint('straw', 'fur', C(.90, .74, .36), color2=C(.72, .54, .22)); quad(s, (-1.18, 1.05, -2.9), (-1.18, 3.3, -2.9), (-1.18, 3.3, 2.9), (-1.18, 1.05, 2.9), 'ink') if False else s.box((0, 2.15, 0), (2.30, 2.2, 5.7), 'ink')
    for q in (-1, 1):
        for k in range(5):
            y = 1.20 + .48 * k; a, b = (-2.95, 2.95) if not (k == 2 and q > 0) else (-2.95, .8); s.box((q * 1.22, y, (a + b) / 2), (.10, .30, b - a), 'board', rot=(0, 0, 1.2 * (k % 2)), bevel=.02)
        for z in (-2.9, -1.0, 1.0, 2.9):
            s.box((q * 1.28, 2.18, z), (.12, 2.44, .20), 'darky', bevel=.02)
        for e in (-1, 1):
            s.box((q * 1.31, 2.2, 0), (.06, 2.7, .16), 'darky', rot=(42 * e, 0, 0), bevel=.015)
        for z in (-1.95, 1.95):
            wheel(s, (q * .98, .48, z), .48, axis='x', spokes=6, rim='rust', tyre='iron', hub='iron', w=.14); s.box((q * 1.12, .62, z), (.16, .34, .60), 'iron', bevel=.02)
        for k in range(3):
            s.spike((q * 1.2, 1.44 + .48 * k, -1.8 + 1.5 * k), (q * 1.52, 1.26 + .48 * k, -1.7 + 1.5 * k), .10, 'straw', n=4, steps=1)
    for z in (-2.95, 2.95):
        for k in range(5):
            s.box((0, 1.20 + .48 * k, z), (2.44, .30, .10), 'board', bevel=.02)
    s.rings([[(x, 3.36 + .30 * math.cos(x * 1.05), z) for x in np.linspace(-1.48, 1.48, 7)] for z in (-3.15, 3.15)], 'rust', closed=False, cap0=False, cap1=False, crease=40); s.rings([[(x, 3.28 + .30 * math.cos(x * 1.05), z) for x in np.linspace(1.48, -1.48, 7)] for z in (-3.15, 3.15)], 'rust', closed=False, cap0=False, cap1=False, crease=40); s.box((0, .92, 0), (2.5, .26, 6.0), 'dark', bevel=.02)
    for z in (-3.0, 3.0):
        with s.at((0, 2.5, z * 1.02), (0, 0 if z > 0 else 180, 0)):
            s.blob((0, .02, .04), (.20, .20, .10), 'bone', n=8, k=4); s.blob((0, -.22, .05), (.12, .17, .08), 'bone', n=7, k=4); [s.tube(bend([(q * .16, .10, .04), (q * .46, .14, .06), (q * .62, .40, .06)], 4), [.06, .055, .04, .025, .004], 'bone', n=5) for q in (-1, 1)]; [s.blob((q * .09, .02, .12), (.045, .05, .03), 'ink', n=6, k=3) for q in (-1, 1)]


@prop(S, 64)
def Stagecoach(s):
    """A stagecoach slung on straps between high wheels, pointing +Z: a crest on its door, trunks on its roof, a driver's bench. 2.3 wide, 4.4 long with the tongue, 3.6 high."""
    mats(s, 99); s.paint('red', 'wood', C(.72, .17, .14), grain='x', planks=3)
    s.rings([[(.92 * a * w, y, z0 + 1.25 * b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d, z0 in ((1.05, .72, .62, 0), (1.25, .88, .84, 0), (1.70, 1.0, 1.0, 0), (2.10, .98, .98, 0), (2.70, .94, .92, 0), (2.78, .98, .96, 0))], 'red', crease=30); s.box((0, 2.86, 0), (2.0, .10, 2.6), 'dark', bevel=.02)
    for q in (-1, 1):
        for z in (-.80, .0, .80):
            with s.at((q * .925, 0, z), (0, 90 * q, 0)):
                quad(s, (-.24, 2.02, .03), (.24, 2.02, .03), (.24, 2.56, .02), (-.24, 2.56, .02), 'ink'); s.slab([(-.28, 2.42), (.28, 2.42), (.28, 2.62), (-.28, 2.62)], .04, 'leather', c=(0, 0, .04))
        with s.at((q * .925, 0, 0), (0, 90 * q, 0)):
            s.slab([(-.34, 1.36), (.34, 1.36), (.36, 1.94), (-.36, 1.94)], .05, 'red', c=(0, 0, .03)); s.slab(poly(.17, 10, 0, .08), .03, 'gold', c=(0, 1.66, .07)); s.blob((.28, 1.74, .08), .035, 'gold', n=6, k=3)
        s.tube(bend([(q * .70, 1.10, -1.75), (q * .74, .92, 0), (q * .70, 1.10, 1.75)], 6), .05, 'leather', n=5); wheel(s, (q * 1.08, .80, -1.25), .80, axis='x', spokes=10, rim='gold', tyre='iron', hub='iron', w=.10); wheel(s, (q * 1.08, .60, 1.45), .60, axis='x', spokes=8, rim='gold', tyre='iron', hub='iron', w=.10); s.lathe([(.08, 0)], 'glow') if False else None
        with s.at((q * 1.0, 2.55, 1.18)):
            s.lathe([(.08, -.14), (.10, 0), (.09, .14)], 'glow', n=6); s.lathe([(.12, .14), (.05, .24), (0, .28)], 'brass', n=6); s.lathe([(.05, -.22), (.10, -.14)], 'brass', n=6)
    for z, r in ((-1.25, .80), (1.45, .60)):
        s.tube([(-1.08, r, z), (1.08, r, z)], .06, 'iron', n=5); s.box((0, r + .16, z), (1.5, .20, .22), 'dark', bevel=.02)
    s.box((0, .84, .1), (.24, .16, 3.4), 'dark', bevel=.02); s.box((0, 2.20, 1.62), (1.5, .12, .60), 'dark', bevel=.02); s.slab([(-.78, 0), (.78, 0), (.84, .50), (-.84, .50)], .10, 'leather', c=(0, 2.24, 1.36), rot=(-10, 0, 0)); s.slab([(-.76, 0), (.76, 0), (.70, .62), (-.70, .62)], .08, 'dark', c=(0, 1.56, 2.02), rot=(16, 0, 0)); s.tube([(0, .84, 1.6), (0, .70, 3.6)], [.08, .06], 'darkt', n=5); s.tube([(-.62, .72, 3.30), (.62, .72, 3.30)], .05, 'darkt', n=5)
    s.box((-.32, 3.12, -.35), (1.0, .42, .62), 'leather', rot=(0, 6, 0), bevel=.024); [s.box((-.32 + x, 3.12, -.35), (.08, .45, .66), 'brass', rot=(0, 6, 0)) for x in (-.3, .3)]; s.box((.46, 3.06, .42), (.62, .30, .50), 'b6', rot=(0, -12, 0), bevel=.02); s.blob((-.4, 3.06, .62), (.36, .20, .26), 'sackc', n=8, k=4)
    s.slab([(-.95, -.30), (.95, -.30), (.80, .30), (-.80, .30)], .55, 'leather', c=(0, 1.62, -1.55))


@prop(S, 64)
def TicketBooth(s):
    """A country station's ticket booth: a barn owl's face of a gable over a lit window with a brass grille and a ledge. 2.9 wide, 4 high, 1.7 deep; the window is at 1.8, z .85."""
    mats(s); s.box((0, 1.55, 0), (2.4, 3.1, 1.6), 'twall'); s.box((0, .12, 0), (2.56, .24, 1.74), 'dark', bevel=.02)
    for q in (-1, 1):
        for z in (-1, 1):
            s.box((q * 1.18, 1.55, z * .78), (.18, 3.1, .18), 'darky', bevel=.02)
    panes(s, 0, 1.38, 1.3, 1.10, .83, 1, 1, 'round'); [s.tube([(-.52 + .26 * k, 1.40, .87), (-.52 + .26 * k, 2.10 + .30 * (1 - ((k - 2) / 2.2) ** 2), .87)], .018, 'brass', n=4) for k in range(5)]; s.box((0, 1.33, .98), (1.6, .09, .40), 'wood', bevel=.015); [s.slab([(0, 0), (.24, 0), (0, -.28)], .08, 'dark', c=(q * .6, 1.28, .82), rot=(0, -90, 0)) for q in (-1, 1)]
    for q in (-1, 1):
        beam(s, (q * .76, 1.32), (q * .76, 1.95), .14, .10, 'dark', z=.80)
        Y = lambda x: 3.05 + (1.62 - abs(x)) * .78 - .10 * math.sin(abs(x) * 2) + .08
        for x0, x1 in ((0, .8), (.8, 1.62)):
            P = [(q * x0, Y(x0), 1.15), (q * x1, Y(x1), 1.15), (q * x1, Y(x1), -1.05), (q * x0, Y(x0), -1.05)]; pane(s, *(P if q > 0 else P[::-1]), .09, 'troof', 'dark')
    s.mesh(np.array([(-1.2, 3.05, .80), (1.2, 3.05, .80), (.62, 3.82, .80), (0, 4.24, .80), (-.62, 3.82, .80)]), [(0, 1, 2, 3, 4)], 'twall', orient=False); s.mesh(np.array([(-1.2, 3.05, -.80), (1.2, 3.05, -.80), (.62, 3.82, -.80), (0, 4.24, -.80), (-.62, 3.82, -.80)]), [(4, 3, 2, 1, 0)], 'twall', orient=False)
    disc(s, (0, 3.42, .82), .32, .06, 'dark', 'page', 14); s.box((.03, 3.50, .88), (.03, .18, .02), 'ink', rot=(0, 0, -14)); s.box((.07, 3.40, .88), (.16, .03, .02), 'ink', rot=(0, 0, -10)); s.tube([(0, 4.30, 1.10), (0, 4.75, 1.10)], .03, 'iron', n=4); s.slab([(-.26, 0), (.10, .06), (.30, 0), (.10, -.06)], .03, 'iron', c=(0, 4.70, 1.10))


@prop(S, 64)
def BountyBoard(s):
    """A wanted board under a shingled lid, a buzzard on it: three posters (a coyote, a toad, a crow). 3.8 wide, 3.2 high, facing +Z."""
    mats(s)
    for q in (-1, 1):
        s.tube(bend([(q * 1.70, 0, 0), (q * 1.74, 1.2, 0), (q * 1.66, 2.8, 0)], 4), [.15, .125, .12, .115, .11], 'darkt', n=6)
    for k in range(5):
        s.box((.03 * (-1) ** k, .98 + .38 * k, 0), (3.5 + .1 * (k % 2), .35, .10), 'board', rot=(0, 0, .8 * (-1) ** k), bevel=.02)
    pane(s, (-2.05, 2.72, .62), (2.05, 2.72, .62), (2.0, 3.10, 0), (-2.0, 3.10, 0), .06, 'troof', 'dark'); pane(s, (2.05, 2.72, -.62), (-2.05, 2.72, -.62), (-2.0, 3.10, 0), (2.0, 3.10, 0), .06, 'troof', 'dark')
    s.tube([(-2.08, 2.70, .62), (2.08, 2.70, .62)], .04, 'darkt', n=4)
    s.paint('fur1', 'fur', C(.62, .46, .30), color2=C(.46, .33, .22)); s.paint('frog', 'plain', C(.40, .60, .28), brush=.4)
    for k, x in enumerate((-1.15, 0, 1.15)):
        with s.at((x, 1.72, .07), (0, 0, (1 - k) * 4)):
            s.box((0, 0, 0), (.95, 1.36, .02), 'page', bevel=.012); s.box((0, .52, .014), (.72, .13, .01), 'ink'); s.box((0, -.46, .014), (.60, .06, .01), 'ink'); s.box((0, -.57, .014), (.42, .05, .01), 'ink'); s.blob((0, .56, .02), .03, 'iron', n=5, k=3) if False else None
            m = ('fur1', 'frog', 'ink')[k]; s.blob((0, .04, .02), (.24, .24 if k != 1 else .19, .05), m, n=9, k=5)
            if k == 0:
                [s.slab([(-.06, 0), (.07, 0), (.02, .26)], .03, m, c=(q * .15, .18, .03), rot=(0, 0, -12 * q)) for q in (-1, 1)]; s.blob((0, -.07, .06), (.10, .10, .05), 'page', n=7, k=4); s.blob((0, -.04, .10), (.035, .028, .02), 'ink', n=5, k=3)
            elif k == 1:
                [s.blob((q * .13, .20, .03), (.075, .075, .04), m, n=7, k=4) for q in (-1, 1)]; s.tube([(-.17, -.02, .065), (0, -.07, .075), (.17, -.02, .065)], .012, 'ink', n=3)
            else:
                s.spike((0, .02, .05), (.0, -.12, .16), .06, 'gold', n=4, steps=1); s.slab([(-.32, 0), (.32, 0), (.18, .06), (.14, .22), (-.14, .22), (-.18, .06)], .03, 'fur1', c=(0, .18, .05))
            [s.blob((q * (.09 if k != 1 else .13), .08 if k != 1 else .21, .072), .026, 'gold', n=6, k=3) for q in (-1, 1)]
    with s.at((1.35, 3.08, 0), (0, 200, 0)):
        s.blob((0, .22, 0), (.15, .19, .17), 'ink', n=8, k=5); s.tube(bend([(0, .32, .10), (0, .52, .16), (0, .50, .26)], 3), [.06, .045, .045, .05], 'red', n=6); s.spike((0, .50, .30), (0, .42, .42), .035, 'gold', n=4, steps=1); [s.slab([(0, .14), (.10, .10), (.10, -.22), (0, -.12)], .05, 'ink', c=(q * .13, .22, -.02), rot=(0, 90, 0)) for q in (-1, 1)]


@prop(S, 64)
def StopSign(s):
    """A whistle stop's sign: a white board on a post under two crossed arms, a tin whistle hung from it. The board is 2.2 x .9 at 2.6."""
    mats(s); s.tube(bend([(0, 0, -.06), (.05, 1.4, -.06), (0, 3.5, -.06)], 4), [.13, .11, .10, .095, .09], 'darkt', n=6); s.blob((0, .05, -.04), (.34, .13, .30), 'rock', n=7, k=3); s.slab([(-1.1, -.42), (1.08, -.45), (1.14, .42), (.0, .50), (-1.12, .44)], .10, 'page', c=(0, 2.6, .02))
    for e in (-1, 1):
        s.box((0, 3.62, .02 + .03 * e), (2.1, .24, .06), 'red' if e > 0 else 'page', rot=(0, 0, 26 * e), bevel=.012)
    s.tube([(.78, 2.18, .05), (.78, 1.98, .06)], .01, 'ink', n=3); s.tube([(.62, 1.92, .06), (.94, 1.92, .06)], .05, 'brass', n=7); s.blob((.94, 1.90, .06), (.075, .085, .075), 'brass', n=7, k=4)


# ------------------------------------------------------------------ the desert's own
@prop(S, 32, n=2)
def StandingStone(s, i):
    """A stone the desert people set up: 0 a lean blade with a spiral on it, 1 a hunched one with a hole through its shoulder and a lizard on it. 4.6 m."""
    mats(s, 99); r = np.random.default_rng(12 + i); n = 9; q = r.uniform(.85, 1.15, n); R = lambda y, w, d, x: [(x + w * q[k] * math.cos(k * TAU / n), y, d * q[k] * math.sin(k * TAU / n)) for k in range(n)]
    s.rings([R(-.1, .92, .62, 0), R(.5, .84, .56, .02), R(1.8, .74, .50, .06 if i == 0 else -.1), R(3.2, .66, .44, .16 if i == 0 else -.22), R(4.1, .46 if i == 0 else .62, .34, .26 if i == 0 else -.40), R(4.6, .10 if i == 0 else .34, .10 if i == 0 else .22, .36 if i == 0 else -.62)], 'trock', cap0=False, crease=22)
    P = [(.06 + (.05 + .024 * k) * math.cos(k * .8), 2.7 + (.05 + .024 * k) * math.sin(k * .8), .545 - .012 * abs(k - 6)) for k in range(15)]; s.tube(P, .034, 'glow', n=4)
    for k in range(5):
        a = k * 1.3 + i; s.blob((1.05 * math.cos(a), .06, .85 * math.sin(a)), (.26, .17, .22), 'trock', n=6, k=3, power=2.6, crease=25)
    if i:
        s.paint('liz', 'scales', C(.36, .66, .52)); s.tube(bend([(-.30, 3.9, .42), (-.42, 4.3, .34), (-.60, 4.62, .16), (-.72, 4.56, -.16)], 6), [.04, .075, .085, .08, .06, .035, .004], 'liz', n=6); s.blob((-.28, 3.82, .46), (.075, .10, .06), 'liz', n=7, k=4)


@prop(S, 32)
def GraveMound(s):
    """A grave's mound ringed with stones, its foot 2.2 m along +Z, a hat left on it."""
    mats(s); s.rings([s.ring((0, y, 1.1), w * .55, w * 1.1, 11) for y, w in ((-.02, 1.05), (.18, .85), (.28, .4), (.29, .02))], 'soil', cap0=False, crease=60)
    for k in range(11):
        a = k * TAU / 11; s.blob((.62 * math.cos(a), .06, 1.1 + 1.18 * math.sin(a)), (.13, .10, .12), 'rock', n=5, k=3)
    s.lathe([(.26, .28)], 'leather') if False else None
    with s.at((.05, .27, 1.35), (6, 0, -4)):
        s.lathe([(.27, 0), (.28, .02), (.14, .03), (.13, .16), (.10, .18), (0, .15)], 'leather', n=9, cap0='leather')


@prop(S, 32)
def DrillRig(s):
    """A drill rig: four rusted legs drawn together like a stork's, a mosquito of a drill, a boiler on wheels at x 1.9 with a fire in it. 9.6 m."""
    mats(s, 99); H = 9.2; P = lambda qx, qz, y: vec(qx * lerp(1.55, .28, y / H), y, qz * lerp(1.55, .28, y / H)); s.box((0, .15, 0), (3.4, .30, 3.4), 'dark', bevel=.024)
    for qx in (-1, 1):
        for qz in (-1, 1):
            s.tube([P(qx, qz, .2), P(qx, qz, H)], [.13, .08], 'rust', n=4)
    for k in range(5):
        y0, y1 = .3 + 1.75 * k, .3 + 1.75 * (k + 1)
        for a in range(4):
            c0, c1 = [((-1, -1), (1, -1), (1, 1), (-1, 1))[(a + e) % 4] for e in (0, 1)]; s.tube([P(*c0, y1), P(*c1, y1)], .055, 'rust', n=4); s.tube([P(*c0, y0), P(*c1, y1)] if (a + k) % 2 else [P(*c1, y0), P(*c0, y1)], .04, 'iron', n=3)
    s.lathe([(.44, H), (.46, H + .14), (.14, H + .30), (.05, H + .6), (0, H + .66)], 'rust', n=8); s.tube([(0, H, 0), (0, 1.5, 0)], .13, 'steel', n=7); s.box((0, 5.2, 0), (.70, .9, .70), 'iron', bevel=.024); s.lathe([(0, .30), (.12, .75), (.34, 1.0), (.30, 1.3), (.42, 1.5), (.18, 1.75)], 'steel', n=8)
    for k in range(3):
        a = k * TAU / 3; s.spike((.30 * math.cos(a), 1.2, .30 * math.sin(a)), (.12 * math.cos(a), .32, .12 * math.sin(a)), .10, 'steel', n=4, steps=2, curl=(.18 * math.cos(a), 0, .18 * math.sin(a)))
    with s.at((2.3, 0, 0)):
        s.lathe([(.60, .30), (.72, .42), (.74, 1.6), (.60, 1.9), (.30, 2.06), (.22, 2.7), (.34, 2.9), (.26, 2.92)], 'iron', n=11); [s.belt((0, y, 0), .745, .745, .09, .03, 'rust', n=11) for y in (.6, 1.5)]
        disc(s, (0, 1.0, .72), .34, .08, 'brass', 'flame', 12); [s.tube([(-.26, .86 + .14 * k, .80), (.26, .86 + .14 * k, .80)], .022, 'iron', n=4) for k in range(3)]
        [wheel(s, (q * .56, .32, z), .32, axis='x', spokes=6, rim='rust', tyre='iron', w=.09) for q in (-1, 1) for z in (-.45, .45)]
    s.tube(bend([(1.7, 1.75, 0), (1.0, 2.6, 0), (.40, 4.8, 0)], 6), .07, 'iron', n=5)


@prop(S, 64)
def WaterPump(s):
    """A hand pump like a heron bent to drink, pouring to +Z into a hollow log: on a round of flagstones 2.4 across, 2.5 high."""
    mats(s); s.rings([s.ring((0, y, 0), w, w, 11, shape=lambda a, p: p * (1 + .04 * math.sin(a * 5))) for y, w in ((-.02, 1.26), (.14, 1.22), (.20, 1.10), (.20, .02))], 'stone', cap0=False, crease=25); s.lathe([(.34, .20), (.30, .30), (.17, .38), (.15, .95), (.22, 1.05), (.22, 1.55), (.15, 1.66), (.17, 1.9), (.07, 2.0)], 'iron', n=9)
    s.tube(bend([(0, 1.35, .12), (0, 1.50, .38), (0, 1.42, .66), (0, 1.16, .74)], 6), [.11, .10, .095, .09, .085, .08, .09], 'iron', n=7); s.tube(bend([(0, 1.95, .10), (0, 2.42, -.25), (0, 2.20, -.75), (0, 1.62, -1.02)], 7), [.045, .05, .05, .045, .042, .04, .045, .055], 'iron', n=5); s.blob((0, 1.58, -1.04), .08, 'brass', n=7, k=4); s.belt((0, 1.30, 0), .225, .225, .10, .025, 'brass', n=9)
    s.paint('bark', 'wood', C(.40, .28, .18), grain='x'); s.paint('wet', 'glass', C(.30, .55, .66))
    with s.at((0, .48, 1.05)):
        s.rings([[(x, .30 * math.sin(a) * 1.0, .36 * math.cos(a)) for a in np.linspace(-math.pi - .25, .25, 9)] for x in (-.88, .88)], 'bark', closed=False, cap0=False, cap1=False, crease=40); s.rings([[(x, .22 * math.sin(a), .28 * math.cos(a)) for a in np.linspace(.2, -math.pi - .2, 9)] for x in (-.86, .86)], 'wood', closed=False, cap0=False, cap1=False, crease=40); [s.mesh(np.array([(q * .87, .30 * math.sin(a), .36 * math.cos(a)) for a in np.linspace(-math.pi, 0, 8)]), [tuple(range(8))], 'wood', orient=False) for q in (-1, 1)]; quad(s, (-.86, -.02, -.27), (-.86, -.02, .27), (.86, -.02, .27), (.86, -.02, -.27), 'wet'); s.tube([(0, .62, -.31), (0, .1, -.30)], .03, 'wet', n=5)


# ------------------------------------------------------------------ the ghost train and the car you ride in
@prop(S, 32)
def PassengerCar(s):
    """An old Pullman 24 m long and 9 wide, its ribs showing, windows lit, a skull-latched door at the front (+Z). Slots Paint (its boards), Trim (its iron), Glow."""
    mats(s, 99); s.rings([[(x * w, y, z) for x, y in ((-4.5, 1.0), (4.5, 1.0), (4.7, 2.6), (4.5, 6.6), (3.6, 7.6), (2.6, 7.7), (2.4, 8.5), (0, 8.8), (-2.4, 8.5), (-2.6, 7.7), (-3.6, 7.6), (-4.5, 6.6), (-4.7, 2.6))] for z, w in ((-12, .97), (-11.6, 1), (11.6, 1), (12, .97))], 'hull', crease=20)
    for z in np.linspace(-11.8, 11.8, 9):
        s.tube([(-4.75, 1.0, z), (-4.95, 2.6, z), (-4.75, 6.7, z), (-3.7, 7.85, z), (0, 8.95, z), (3.7, 7.85, z), (4.75, 6.7, z), (4.95, 2.6, z), (4.75, 1.0, z)], .16, 'trim', n=4)
    for q in (-1, 1):
        for k in range(8):
            with s.at((q * 4.62, 0, -10.3 + 2.95 * k), (0, 90 * q, 0)):
                panes(s, 0, 3.0, 1.7, 2.6, .10, 2, 3, 'round', mat='glow', lead=.12)
        s.tube([(q * 4.9, 2.4, -12), (q * 4.9, 2.4, 12)], .14, 'trim', n=4); s.tube([(q * 4.7, 6.75, -12.4), (q * 4.7, 6.75, 12.4)], .20, 'trim', n=4)
        for z in (-9.0, -6.6, 6.6, 9.0):
            wheel(s, (q * 3.0, -.2, z), 1.2, axis='x', spokes=8, rim='trim', tyre='trim', hub='trim', w=.35)
    with s.at((0, 0, 12.02)):
        panes(s, 0, 1.3, 2.0, 4.0, .05, 2, 4, 'round', mat='glow', lead=.12); s.blob((0, 5.9, .2), (.55, .55, .35), 'bone', n=9, k=5); s.blob((0, 5.45, .28), (.32, .26, .26), 'bone', n=8, k=4); [s.blob((q * .20, 5.95, .48), (.14, .15, .10), 'ink', n=7, k=4) for q in (-1, 1)]
        for q in (-1, 1):
            s.tube([(q * 1.7, 1.0, .5), (q * 1.8, 6.3, .5)], .10, 'trim', n=5); s.tube([(q * 1.7, 2.4, .5), (q * 4.2, 2.4, .5)], .08, 'trim', n=4)


@prop(S, 32)
def TrainWheel(s):
    """A cart's big spoked wheel, 2.2 across, its axle along X."""
    mats(s); wheel(s, (0, 0, 0), 1.1, axis='x', spokes=8, rim='hull', tyre='hull', hub='trim', w=.26)


@prop(S, 32)
def CouplingBar(s):
    """Two hooks and a shackle between carriages: 2.6 long along Z."""
    mats(s); [s.tube(bend([(0, 0, q * 1.3), (0, .05, q * .5), (0, .32, q * .10), (0, .10, -q * .12)], 5), [.20, .17, .15, .14, .12, .06], 'hull', n=6) for q in (-1, 1)]; s.ringtube((0, .02, 0), .30, .08, 'hull', n=9, k=4, sy=1.5); [s.blob((0, 0, q * 1.2), (.42, .34, .16), 'hull', n=9, k=4) for q in (-1, 1)]


@prop(S, 32)
def TelegraphPole(s):
    """A leaning telegraph pole, glass caps on two arms, a crow on the wire's end: 10 m."""
    mats(s, 99); s.tube([(0, 0, 0), (.08, 5, 0), (.02, 10, 0)], [.24, .19, .14], 'darkt', n=6)
    for y, w in ((9.3, 1.3), (8.5, 1.0)):
        s.box((0, y, .12), (2 * w, .16, .14), 'dark', rot=(0, 0, 2), bevel=.02); [s.lathe([(.07, y + .06), (.09, y + .18), (.04, y + .28)], 'glow', n=6) if False else s.blob((q * w * e, y + .20, .12), (.07, .13, .07), 'glow', n=6, k=3) for q in (-1, 1) for e in (.5, .92)]
    s.blob((.55, 9.62, .12), (.10, .13, .17), 'ink', n=6, k=4); s.blob((.55, 9.78, .24), .08, 'ink', n=6, k=3); s.spike((.55, 9.78, .30), (.55, 9.74, .44), .03, 'gold', n=4, steps=1)


@prop(S, 64)
def TrainBay(s):
    """One window's worth of a carriage's side seen from inside (+Z is into the car): 2.4 wide, 3 high, wainscot, a round-topped open window .85 to 2.2 with a rolled blind, luggage rack over it. The wall is z -.1 to .1."""
    mats(s, 99)
    for z, f in ((.10, 1), (-.10, -1)):
        P = [(-1.2, 0), (1.2, 0), (1.2, .9), (.95, .9), (-.95, .9), (-1.2, .9)]
        for (x0, y0, x1, y1) in ((-1.2, 0, 1.2, .9), (-1.2, .9, -.92, 3.0), (.92, .9, 1.2, 3.0), (-.92, 2.25, .92, 3.0)):
            quad(s, *(((x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)) if f > 0 else ((x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z))), 'boardy' if y1 <= .9 else 'board')
    for a, b in (((-.98, .9), (.98, .9)), ((-.98, 2.25), (.98, 2.25)), ((-.92, .85), (-.92, 2.3)), ((.92, .85), (.92, 2.3))):
        s.tube([(a[0], a[1], 0), (b[0], b[1], 0)], .13, 'darkt', n=4, power=8, phase=.5)
    s.slab([(-.80, 0), (.80, 0), (.80, -.32), (.40, -.40), (0, -.32), (-.40, -.40), (-.80, -.32)], .03, 'pad', c=(0, 2.18, .06)); s.tube([(-.86, 2.20, .10), (.86, 2.20, .10)], .05, 'brass', n=6)
    for x in (-1.0, 0, 1.0):
        s.tube(bend([(x, 2.78, .10), (x, 2.62, .30), (x, 2.70, .52)], 3), .022, 'brass', n=4)
    [s.tube([(-1.2, 2.66 + .02 * k, .26 + .12 * k), (1.2, 2.66 + .02 * k, .26 + .12 * k)], .014, 'brass', n=4) for k in range(3)]; s.box((-1.2, 1.5, .12), (.16, 3.0, .08), 'darky', bevel=.01); s.tube([(-1.2, .86, .13), (1.2, .86, .13)], .03, 'brass', n=4)


@prop(S, 64)
def TrainSeat(s):
    """A plush seat on iron swans, along X (you look out along +Z), 1.6 wide, 1.25 high, .9 deep: a rolled front, a back quilted in channels that goes up in three waves, wings at the ends to sleep against."""
    mats(s); X = np.linspace(-.78, .78, 11); s.rings([[(x, y + .012 * math.cos(x * 12), z) for y, z in ((.33, -.34), (.34, .30), (.36, .41), (.44, .46), (.52, .42), (.545, .28), (.52, -.10), (.49, -.36))] for x in X], 'pad', crease=50)
    top = lambda x: 1.07 + .10 * abs(math.cos(x * 5.9)) + .07 * math.cos(x * 1.9); s.rings([[(x, .46, -.44 + .0), (x, .46, -.26), (x, lerp(.46, top(x), .55), -.31 - .030 * math.cos(x * 24)), (x, top(x) - .03, -.37 - .024 * math.cos(x * 24)), (x, top(x), -.43), (x, top(x) - .05, -.49)] for x in np.linspace(-.80, .80, 13)], 'pad', crease=50); [s.blob((x, .82, -.305), .018, 'brass', n=5, k=3) for x in (-.52, -.26, 0, .26, .52)]
    for q in (-1, 1):
        s.slab([(-.50, .44), (.34, .44), (.40, .56), (.30, .66), (.04, .68), (-.16, .84), (-.22, 1.10), (-.36, 1.16), (-.50, 1.06)], .10, 'pad', c=(q * .80, 0, 0), rot=(0, -90, 0), bulge=.02, crease=40); s.tube(bend([(q * .80, .67, .34), (q * .80, .715, .16), (q * .80, .72, -.04), (q * .80, .88, -.16)], 5), .030, 'wood', n=5); s.blob((q * .80, .66, .37), .045, 'brass', n=6, k=4)
        s.tube(bend([(q * .72, .34, .26), (q * .78, .22, .34), (q * .66, .10, .24), (q * .74, 0, .36)], 6), [.04, .045, .04, .035, .035, .04, .05], 'iron', n=5); s.tube(bend([(q * .72, .34, -.30), (q * .74, .16, -.34), (q * .74, 0, -.40)], 3), [.035, .03, .03, .04], 'iron', n=5)
    s.tube([(-.72, .12, .28), (.72, .12, .28)], .022, 'iron', n=4)


# ------------------------------------------------------------------ under the sea
@prop(S, 32, n=2)
def SunkPillar(s, i):
    """A drowned temple's pillar, 6 m to its break, barnacled, an eel (0) or a starfish (1) on it."""
    mats(s, 99); F = lambda y, w, x=0: s.ring((x, y, 0), w, w, 14, shape=lambda a, p: p * (1 + .05 * math.cos(7 * a))); s.rings([[(a * .95, y, b * .95) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y in (0, .35)], 'tstone', cap0=False, crease=20)
    n = 14; r = np.random.default_rng(3 + i); s.rings([F(.35, .82), F(.6, .66), F(3.0, .62), F(4.9, .58)] + [[(p[0] * w, 5.2 + (.9 * r.random() - .1) + e, p[2] * w) for p in F(0, .58)] for w, e in ((1, 0),)], 'tstone', cap0=False, crease=30); greens(s)
    for k in range(9):
        a = k * 2.4; y = .7 + .5 * k; s.lathe([(.12, 0)], 'bone') if False else s.blob((.64 * math.cos(a), y, .64 * math.sin(a)), (.12, .10, .12), 'bone', n=6, k=3)
    if i == 0:
        s.paint('eel', 'plain', C(.30, .62, .56), brush=.5); s.tube([(.74 * math.cos(a), 1.2 + .42 * a, .74 * math.sin(a)) for a in np.linspace(0, 7.4, 15)] + [(.95, 4.7, .75)], [.04] + [.13] * 13 + [.14, .08], 'eel', n=6)
    else:
        s.slab(poly(.42, 10, .2, .17), .10, 'red', c=(0, 3.4, .66), bulge=.03)
    s.blob((0, 1.5, -.6), (.34, .6, .14), 'moss', n=7, k=4); s.blob((.5, 4.4, .3), (.26, .4, .24), 'moss', n=7, k=4)


@prop(S, 32)
def FallenPillar(s):
    """Three drums of a fallen pillar with a crab living in them, 5 m along X."""
    mats(s, 99)
    for x, L, z, t in ((-1.7, 1.9, 0, 0), (.3, 1.7, .25, 12), (2.1, 1.1, -.1, -20)):
        with s.at((x, .56, z), (0, t, 90)):
            s.rings([s.ring((0, y, 0), w, w, 14, shape=lambda a, p: p * (1 + .05 * math.cos(7 * a))) for y, w in ((-L / 2, .58), (-L / 2 + .1, .62), (L / 2 - .1, .62), (L / 2, .56))], 'tstone', crease=30)
    s.blob((1.25, .30, .55), (.26, .15, .20), 'red', n=9, k=4)
    for q in (-1, 1):
        s.tube([(1.25 + q * .2, .32, .66), (1.25 + q * .42, .42, .86), (1.25 + q * .26, .48, 1.02)], [.05, .05, .07], 'red', n=5); s.blob((1.25 + q * .08, .48, .70), .04, 'ink', n=5, k=3); [s.tube([(1.25 + q * .2, .28, .5 + .1 * k), (1.25 + q * .5, .34, .46 + .14 * k), (1.25 + q * .60, .02, .44 + .16 * k)], .02, 'red', n=3) for k in range(3)]


@prop(S, 32, n=2)
def Kelp(s, i):
    """A stand of kelp 8 m high, bladders on its stalks, swaying the same way."""
    mats(s); s.paint('kelp', 'leaf', C(.70, .74, .60), color2=C(1, 1, .8), slot='Leaf', veins=False); r = np.random.default_rng(9 + i)
    for k in range(5):
        a = k * 2.4; x, z = .8 * math.cos(a), .8 * math.sin(a); H = r.uniform(5.2, 8.0); P = [(x + .5 * math.sin(u * 5 + k) * u, H * u, z + .4 * math.cos(u * 4 + k) * u) for u in np.linspace(0, 1, 9)]; s.tube(P, [.09, .085, .08, .075, .07, .06, .05, .04, .005], 'kelp', n=4)
        for j in range(1, 8):
            p = np.array(P[j]); b = j * 2.2 + k; d = vec(math.cos(b), .25, math.sin(b)); s.spike(p, p + d * r.uniform(.9, 1.3) + [0, .3, 0], .24, 'kelp', n=4, steps=2, curl=(0, .2, 0), flat=(1, .2)); s.blob(p + d * .14, .10, 'gold', n=5, k=3) if j % 2 else None


@prop(S, 32, n=3)
def Coral(s, i):
    """0 a fan like a peacock's tail 2 m high, 1 a stag's coral, 2 a brain with tubes growing out of it."""
    mats(s); s.paint('coral', 'plain', C(.95, .95, .95), slot='Paint', brush=.6)
    if i == 0:
        s.slab([(-.10, 0), (.10, 0), (.16, .4), (.70, .7), (1.0, 1.2), (.86, 1.5), (.70, 1.36), (.60, 1.86), (.34, 1.62), (.10, 2.1), (-.10, 1.7), (-.40, 1.98), (-.52, 1.5), (-.86, 1.66), (-.80, 1.2), (-1.06, 1.0), (-.60, .6), (-.16, .4)], .10, 'coral', bulge=.03); [s.tube(bend([(0, .1, .06), (.35 * math.sin(a), .9, .07), (.85 * math.sin(a), .3 + 1.4 * math.cos(a) * .95, .06)], 3), [.05, .04, .03, .015], 'coral', n=4) for a in (-.9, -.45, 0, .45, .9)]; s.blob((0, .02, 0), (.34, .14, .28), 'rock', n=7, k=3)
    elif i == 1:
        def grow(p, d, L, w, k):
            q = p + d * L; s.tube([p, (p + q) / 2 + [.04, 0, .03], q], [w, w * .85, w * .72], 'coral', n=5)
            if k == 0:
                s.blob(q, w * .85, 'white', n=5, k=3); return
            for e in (0, 1):
                t = d + vec(math.sin(2.1 * k + 3.1 * e), .35, math.cos(2.3 * k + 3.1 * e)) * .62; grow(q, t / np.linalg.norm(t), L * .72, w * .74, k - 1)
        for a in (0, 2.1, 4.2):
            d = vec(.45 * math.cos(a), 1, .45 * math.sin(a)); grow(vec(.1 * math.cos(a), 0, .1 * math.sin(a)), d / np.linalg.norm(d), .62, .13, 2)
    else:
        s.blob((0, .30, 0), (.72, .56, .66), 'coral', n=12, k=6, shape=lambda p: p * (1 + .06 * math.sin(p[0] * 14 + 3 * math.sin(p[2] * 6))), crease=60)
        for k in range(5):
            a = k * 1.3; h = .7 + .28 * (k % 3); p = vec(.62 * math.cos(a), 0, .56 * math.sin(a)); s.lathe([(.10, 0)], 'coral') if False else s.tube([p, p * 1.12 + [0, h * .6, 0], p * 1.2 + [0, h, 0], p * 1.2 + [0, h - .06, 0]], [.11, .12, .16, .09], 'coral', n=7, cap1='ink')


@prop(S, 32)
def Wreck(s):
    """The bones of a ship 24 m long lying on its keel along Z, bow (+Z) reared, ribs like a whale's, half its planks gone, a fish-tailed figurehead, a broken mast."""
    mats(s, 99); K = lambda z: .5 + .012 * max(0, z) ** 2.05 + .006 * max(0, -z) ** 2; B = lambda z: 3.6 * math.sqrt(max(.02, 1 - (z / 12.8) ** 2)); s.tube([(0, K(z), z) for z in np.linspace(-11, 12, 12)], [.40] * 12, 'darkt', n=4)
    Q = lambda z, u, q: (q * B(z) * math.sin(u * 1.5) ** .8, K(z) + 4.4 * (1 - math.cos(u * 1.5)) * 1.0, z)
    for k, z in enumerate(np.linspace(-10, 10, 11)):
        for q in (-1, 1):
            top = (1.0, .72, .95, .5, 1.0, .86, .62, 1.0, .9, .55, 1.0)[k] if q > 0 else (1.0, .9, .6, 1.0, .8, .45, .95, .7, 1.0, .85, .9)[k]; s.tube([Q(z, u, q) for u in np.linspace(.02, top, 6)], [.24, .22, .20, .18, .16, .12], 'darkt', n=4)
    for q in (-1, 1):
        for j, u in enumerate((.20, .36, .52, .70, .88)):
            for z0, z1 in (((-10, -1), (3, 10)), ((-8, 4), (6, 10)), ((-10, -4), (-1, 9)), ((-6, 1), (4, 8)), ((-10, -6), (2, 9)))[(j + (q > 0)) % 5]:
                Z = np.linspace(z0, z1, 6); w = .10; s.rings([[Q(z, u - w, q), Q(z, u + w * .8, q)] for z in Z], 'board', closed=False, cap0=False, cap1=False, orient=False); s.rings([[Q(z, u + w * .8, q), Q(z, u - w, q)] for z in Z], 'dark', closed=False, cap0=False, cap1=False, orient=False)
    s.rings([[(x, 4.0 + .1 * math.sin(x * 3), z) for x in np.linspace(-2.9, 2.9, 5)] for z in (3.5, 5, 7.5)], 'board', closed=False, cap0=False, cap1=False, orient=False); s.tube([(0, 1.0, -2), (1.2, 4.5, -2.2), (2.2, 7.4, -2.4)], [.44, .40, .34], 'darkt', n=7); s.tube([(4.6, .5, -5.0), (8.6, .9, 1.5)], [.34, .24], 'darkt', n=7); s.tube([(6.2, .5, -1.0), (7.8, 1.3, -3.4)], .14, 'darkt', n=5)
    s.blob((0, K(12) + 1.0, 12.6), (.34, .62, .34), 'gold', n=8, k=5); s.blob((0, K(12) + 1.8, 12.9), (.26, .28, .28), 'gold', n=8, k=5); s.spike((0, K(12) + 1.76, 13.1), (0, K(12) + 1.66, 13.5), .12, 'gold', n=5, steps=1); s.tube(bend([(0, K(12) + .5, 12.5), (0, K(12) - .3, 12.4), (0, K(12) - 1.0, 11.8)], 3), [.32, .26, .18, .10], 'gold', n=6)


# ------------------------------------------------------------------ the ways to a secret
@prop(S, 32)
def BellCrane(s):
    """A dockside derrick, its arm out over the water (+Z): post at (-1.6, 0, .2), 6.4 m, a chain hanging at (-.6, .., 2.9) down to 3.4."""
    mats(s, 99); s.box((-1.6, .20, .2), (1.4, .40, 1.4), 'dark', bevel=.024); s.box((-1.6, 3.1, .2), (.46, 6.2, .46), 'darky', bevel=.024); s.box((-1.05, 6.05, 1.55), (.36, .38, 3.9), 'darkt', rot=(-4, 20, 0), bevel=.024); s.tube([(-1.6, 4.0, .3), (-1.0, 5.85, 1.7)], .13, 'darkt', n=5); s.tube([(-1.6, 6.4, .1), (-.62, 6.2, 3.1)], .03, 'iron', n=4); s.blob((-1.6, 6.35, .2), (.30, .18, .30), 'iron', n=7, k=3)
    cog(s, (-1.3, 1.4, .2), .42, .10, (0, 90, 0), 'rust', 10); s.tube([(-1.25, 1.4, .2), (-1.0, 1.4, .2), (-1.0, 1.75, .35)], .04, 'iron', n=5); disc(s, (-.62, 6.0, 2.98), .24, .12, 'iron', 'brass', 10)
    [s.ringtube((-.6, 5.75 - .22 * k, 2.9), .07, .025, 'iron', n=7, k=3, rot=(0, 90 * (k % 2), 0), sy=1.7) for k in range(11)]


@prop(S, 64, ground=None)
def DivingBell(s):
    """A brass diving bell like an anglerfish: a lamp on its brow, three round eyes, a skirt of lead weights. 2.2 across, from y -1.05 to 1.9."""
    mats(s); s.paint('port', 'glow', C(.62, .90, 1), hot=C(.9, 1, 1)); s.lathe([(1.08, -1.05), (1.12, -.90), (.96, -.78), (.90, .30), (.94, .40), (.84, .90), (.52, 1.32), (.18, 1.48), (.10, 1.62)], 'brass', n=14, cap0='ink'); s.ringtube((0, 1.72, 0), .16, .045, 'iron', n=9, k=4); [s.belt((0, y, 0), r, r, .10, .03, 'iron', n=14) for y, r in ((-.70, .955), (.36, .925))]
    for k in range(3):
        a = math.radians(180 + 120 * k)
        with s.at((.90 * math.sin(a), .16 if k else .22, .90 * math.cos(a)), (0, math.degrees(a), 0)):
            disc(s, (0, 0, .02), .32, .14, 'iron', 'port', 12); [s.blob((.27 * math.cos(b), .27 * math.sin(b), .10), .035, 'brass', n=5, k=3) for b in np.linspace(0, TAU, 9)[:-1]]
    for k in range(10):
        a = k * TAU / 10; s.box((1.08 * math.sin(a), -1.0, 1.08 * math.cos(a)), (.30, .26, .16), 'iron', rot=(0, math.degrees(a), 0), bevel=.02)
    s.tube(bend([(0, 1.1, -.70), (0, 1.75, -1.0), (0, 1.55, -1.42)], 5), [.06, .055, .045, .035, .03, .03], 'brass', n=5); s.blob((0, 1.42, -1.45), .13, 'flame', n=8, k=5); [s.spike((-.36 + .18 * k, -.30, -.90 + .06 * abs(k - 2)), (-.36 + .18 * k, -.52, -.94 + .06 * abs(k - 2)), .07, 'bone', n=4, steps=1) for k in range(5)]


@prop(S, 64)
def BellFrame(s):
    """An abandoned station's bell frame: two posts carved as herons, a shingled hood, a rope: 3.6 m, the bell hanging from (0, 2.7, 0)."""
    mats(s)
    for q in (-1, 1):
        s.tube(bend([(q * 1.15, 0, 0), (q * 1.10, 1.2, 0), (q * 1.18, 2.3, 0), (q * .95, 2.95, 0)], 6), [.17, .14, .13, .13, .13, .12, .10], 'darkt', n=6); s.spike((q * .96, 2.92, 0), (q * .50, 2.86, 0), .09, 'darkt', n=5, steps=2); s.blob((q * .92, 3.0, .08), .03, 'gold', n=5, k=3); s.box((q * 1.15, .10, 0), (.40, .20, .90), 'dark', bevel=.02)
        P = [(0, 3.62, .62), (q * 1.45, 3.02, .66), (q * 1.45, 3.02, -.66), (0, 3.62, -.62)]; pane(s, *(P if q > 0 else P[::-1]), .07, 'troof', 'dark')
    s.tube([(-1.05, 2.86, 0), (1.05, 2.86, 0)], .10, 'darkt', n=6); s.tube([(0, 3.62, -.66), (0, 3.62, .66)], .06, 'darkt', n=5)


@prop(S, 64, ground=None)
def StationBell(s):
    """A bronze bell with a horse's mane cast round its lip: it hangs from the origin, 1.15 m, a rope on its clapper."""
    mats(s); s.ringtube((0, -.05, 0), .11, .035, 'iron', n=8, k=4); s.lathe([(.10, -.14), (.26, -.20), (.36, -.40), (.42, -.75), (.60, -1.0), (.64, -1.08), (.56, -1.06), (.40, -.78)], 'brass', n=13, cap1='ink'); [s.belt((0, y, 0), r, r, .05, .02, 'gold', n=13) for y, r in ((-.46, .375), (-.92, .53))]; s.tube([(0, -.7, 0), (0, -1.16, 0)], .035, 'iron', n=5); s.blob((0, -1.18, 0), .11, 'iron', n=7, k=4); s.paint('rope', 'rope', C(.74, .58, .36)); s.tube([(0, -1.24, 0), (.04, -1.7, .02), (0, -1.95, 0)], .022, 'rope', n=4); s.blob((0, -1.98, 0), .055, 'rope', n=5, k=3)


# ------------------------------------------------------------------ falling water's rocks
@prop(S, 32, n=2)
def SpringRock(s, i):
    """A waterfall's shoulder: stacked, mossy, ferny rock, 2 wide, 3 tall and 4 long along Z (stretched to fit); 1 the back wall, 4 wide, 3.4 tall, 1.6 deep."""
    mats(s, 99); greens(s); r = np.random.default_rng(20 + i)
    L = [((0, .55, 0), (1.15, .75, 2.1)), ((.1, 1.4, -.5), (.95, .65, 1.4)), ((-.1, 2.15, -.7), (.75, .60, 1.05)), ((.2, .6, 1.4), (.9, .6, .8))] if i == 0 else [((-1.2, .8, 0), (1.1, 1.0, .85)), ((1.1, .9, 0), (1.2, 1.1, .85)), ((-.2, 2.0, -.1), (1.3, .95, .8)), ((1.3, 2.5, -.1), (.8, .8, .7)), ((0, .4, .2), (1.2, .6, .7))]
    for c, q in L:
        ph = r.uniform(0, 6, 3); s.blob(c, q, 'trock', n=9, k=5, power=3.0, crease=20, shape=lambda p, ph=ph: p * (1 + .10 * math.sin(p[0] * 3 + ph[0]) * math.cos(p[1] * 3 + ph[1])))
        s.blob((c[0], c[1] + q[1] * .86, c[2]), (q[0] * .72, .14, q[2] * .72), 'moss', n=9, k=3)
    for k in range(5):
        a = k * 1.3; p = np.array(L[k % len(L)][0]) + [.5 * math.cos(a), L[k % len(L)][1][1] * .9, .5 * math.sin(a)]; [s.spike(p, p + vec(math.cos(b), .7, math.sin(b)) * .55, .08, 'blade', n=4, steps=2, curl=(0, .12, 0), flat=(1, .3)) for b in (0, 1.6, 3.1, 4.7)]


# ------------------------------------------------------------------ the saloon and the hotel
@prop(S, 64, ground=None)
def BatwingDoor(s):
    """One leaf of a saloon's swing doors, a bat's wing carved through it: its hinge at x 0, 1.45 wide to +X, 1.75 tall, centred on y."""
    mats(s); s.slab([(0, -.84), (1.42, -.80), (1.46, .50), (1.28, .74), (1.02, .60), (.78, .86), (.50, .66), (.24, .92), (0, .84)], .07, 'boardy'); s.slab([(.12, -.66), (1.30, -.62), (1.32, .34), (1.0, .44), (.72, .60), (.40, .50), (.12, .66)], .10, 'dark'); [s.tube([(.14, -.5 + .20 * k, .06), (1.30, -.44 + .16 * k, .06)], .035, 'woodt', n=4) for k in range(5)]; [s.tube([(.14, -.5 + .20 * k, -.06), (1.30, -.44 + .16 * k, -.06)], .035, 'woodt', n=4) for k in range(5)]; [s.belt((.04, y, 0), .07, .07, .12, .02, 'brass', n=7) for y in (-.6, .6)]


@prop(S, 64)
def Piano(s):
    """A player piano with a walrus moustache of a music rest, candles on swing arms, a paper roll with holes in it: 2.6 wide, 2.35 tall, played from +Z; its keybed is empty (the keys move by themselves) at y 1.02, z .45 to .85."""
    mats(s); s.rings([[(1.30 * a * w, y, .02 + .44 * b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((0, 1.0, 1.0), (.14, 1.0, 1.0), (.18, .97, .95), (2.10, .97, .92), (2.18, 1.02, 1.0), (2.28, 1.02, 1.0))], 'darky', crease=20); s.slab([(-1.30, 0), (1.30, 0), (1.34, .06), (.5, .10), (0, .24), (-.5, .10), (-1.34, .06)], .20, 'dark', c=(0, 2.26, .30))
    s.box((0, .94, .66), (2.6, .14, .46), 'dark', bevel=.02); s.box((0, 1.10, .44), (2.4, .20, .06), 'dark', bevel=.01); s.box((0, 1.0, .895), (2.6, .10, .05), 'gold')
    for q in (-1, 1):
        s.box((q * 1.24, 1.06, .66), (.14, .20, .48), 'dark', bevel=.02); s.tube(bend([(q * 1.14, .88, .80), (q * 1.18, .5, .92), (q * 1.12, .10, .70)], 4), [.08, .10, .08, .06, .06], 'darkt', n=6); paw(s, (q * 1.12, 0, .70), .10, 'brass')
        s.tube(bend([(q * .90, 1.62, .44), (q * .96, 1.58, .66), (q * .84, 1.62, .78)], 4), .02, 'brass', n=4); candle(s, (q * .84, 1.63, .78), .18, .03, 'brass'); s.slab([(0, 0), (q * .30, .12), (q * .62, .02), (q * .72, .16), (q * .46, .26), (q * .16, .22), (0, .12)], .05, 'gold', c=(0, 1.26, .47))
    s.box((0, 1.78, .44), (1.24, .50, .05), 'ink'); s.box((0, 1.78, .47), (.92, .46, .03), 'page')
    for k in range(18):
        s.box((-.38 + .045 * ((k * 7) % 18), 1.62 + .02 * k, .488), (.03, .05 + .03 * (k % 3), .006), 'ink')
    for x in (-.18, 0, .18):
        s.box((x, .12, .60), (.09, .04, .26), 'brass', bevel=.01)


@prop(S, 32, n=2, ground=None)
def PianoKey(s, i):
    """A key, .15 wide and .34 long, centred: 0 ivory, worn round at the front, its lip turned under, 1 ebony, sloped off."""
    mats(s); R = lambda z, w, y0, y1, e=.008: [(-w, y0, z), (w, y0, z), (w, y1 - e, z), (w - e, y1, z), (-w + e, y1, z), (-w, y1 - e, z)]
    s.rings([R(-.165, .0715, -.025, .025), R(.135, .0715, -.025, .025), R(.158, .066, -.022, .020), R(.168, .056, -.004, .010)], 'white', crease=40) if i == 0 else s.rings([R(-.16, .050, -.01, .062), R(.03, .048, -.01, .060), R(.058, .044, -.01, .040), R(.066, .040, -.01, -.002)], 'ink', crease=30)


@prop(S, 64)
def Stove(s):
    """A pot-bellied stove that is one: a boar of black iron, its snout the door, embers in its mouth. 1.5 across, 2.1 to its collar; the fire is at (0, .65, .55)."""
    mats(s)
    for k in range(4):
        a = k * TAU / 4 + .78; s.tube(bend([(.42 * math.cos(a), .46, .42 * math.sin(a)), (.66 * math.cos(a), .30, .66 * math.sin(a)), (.56 * math.cos(a), .04, .56 * math.sin(a))], 4), [.09, .08, .06, .05, .07], 'iron', n=6); s.blob((.58 * math.cos(a), .05, .58 * math.sin(a)), (.11, .07, .11), 'iron', n=6, k=3)
    s.lathe([(.40, .36), (.58, .48), (.74, .86), (.74, 1.14), (.58, 1.52), (.44, 1.66), (.56, 1.74), (.54, 1.82), (.24, 1.92), (.19, 2.1)], 'iron', n=13); [s.belt((0, y, 0), r, r, .06, .025, 'brass', n=13) for y, r in ((.50, .60), (1.50, .60))]
    s.rings([[(q * .34 * math.cos(a), .68 + q * .24 * math.sin(a), z) for a in np.linspace(0, TAU, 13)[:-1]] for z, q in ((.50, 1.25), (.80, 1.1), (.84, 1.0), (.74, .85))], 'iron', cap0=False, cap1='ember', crease=25)
    for q in (-1, 1):
        s.spike((q * .30, .60, .78), (q * .42, .98, .98), .06, 'bone', n=5, steps=3, curl=(q * .06, -.05, .06)); s.blob((q * .26, 1.24, .64), (.08, .07, .05), 'ember', n=7, k=4); s.slab([(-.10, 0), (.12, 0), (.06, .26)], .05, 'iron', c=(q * .44, 1.58, .30), rot=(0, q * 30, -q * 14))
    s.tube([(0, 1.06, .70), (0, 1.02, .92)], [.19, .17], 'iron', n=9); [s.blob((q * .06, 1.02, .93), .035, 'ink', n=6, k=3) for q in (-1, 1)]


@prop(S, 32, ground=None)
def StovePipe(s):
    """A metre of stove pipe, .36 across, a collar and a rivet's dribble of rust: from y 0 up."""
    mats(s); s.lathe([(.17, 0), (.21, .02), (.21, .10), (.17, .12), (.165, 1.0)], 'iron', n=9, cap0=False, cap1=False)


@prop(S, 64, ground=None)
def WheelChandelier(s):
    """A wagon wheel hung flat with four oil lamps on it, horseshoes under them: 2.5 across, the wheel at y 0, four chains to a ring 1.1 up."""
    mats(s)
    with s.at((0, 0, 0), (0, 0, 90)):
        wheel(s, (0, 0, 0), 1.22, axis='x', spokes=8, rim='darkt', tyre='iron', hub='iron', w=.13)
    for k in range(4):
        a = k * TAU / 4; d = vec(math.cos(a), 0, math.sin(a)); s.tube([d * 1.10 + [0, .05, 0], [0, 1.1, 0]], .018, 'iron', n=4)
        with s.at(d * 1.10):
            s.lathe([(.10, .07), (.13, .10), (.12, .20), (.05, .24)], 'brass', n=8); s.lathe([(.05, .24), (.09, .32), (.08, .44), (.045, .56)], 'glow', n=7); s.lathe([(.16, .58), (.05, .66), (0, .68)], 'brass', n=8, cap0='brass')
            s.ringtube((0, -.22, 0), .10, .022, 'iron', n=9, k=4, arc=290, rot=(0, math.degrees(-a), 125), sy=1.2)
    s.ringtube((0, 1.18, 0), .09, .025, 'iron', n=8, k=4)


@prop(S, 64)
def CheckerTable(s):
    """A square bar table with a checkerboard let into it and a game half played: 1.6 across, 1.06 high."""
    mats(s); s.paint('felt', 'plain', C(.72, .16, .15), brush=.25); s.paint('creamp', 'plain', C(.94, .88, .74), brush=.25); s.box((0, 1.0, 0), (1.62, .09, 1.62), 'wood', bevel=.02); s.lathe([(.46, 0), (.44, .07), (.16, .14), (.10, .36), (.17, .56), (.10, .74), (.30, .96)], 'darkt', n=8)
    for i in range(8):
        for j in range(8):
            s.mesh(np.array([(-.60 + .15 * i, 1.049, -.60 + .15 * j), (-.45 + .15 * i, 1.049, -.60 + .15 * j), (-.45 + .15 * i, 1.049, -.45 + .15 * j), (-.60 + .15 * i, 1.049, -.45 + .15 * j)]), [(3, 2, 1, 0)], 'felt' if (i + j) % 2 else 'creamp', orient=False)
    for k, (i, j) in enumerate(((1, 0), (3, 0), (5, 0), (2, 1), (6, 1), (4, 3), (0, 7), (2, 7), (6, 7), (1, 6), (5, 6), (3, 4))):
        s.rings([s.ring((-.525 + .15 * i, y, -.525 + .15 * j), .055, .055, 7) for y in (1.05, 1.085)], 'ink' if k < 6 else 'b0')


@prop(S, 32)
def Trough(s):
    """A horse trough hollowed from a log on two rockers, green at the edge, a frog on it: 2.7 long, .85 high."""
    mats(s); s.paint('bark', 'wood', C(.42, .29, .19), grain='x', gf=5); s.paint('wet', 'glass', C(.30, .52, .60)); s.rings([[(x, .46 + .42 * w * math.sin(a), .48 * w * math.cos(a)) for a in np.linspace(-math.pi - .15, .15, 10)] for x, w in ((-1.32, .94), (-.5, 1.02), (.5, 1.0), (1.32, .96))], 'bark', closed=False, cap0=False, cap1=False, crease=40); s.rings([[(x, .46 + .30 * math.sin(a), .38 * math.cos(a)) for a in np.linspace(.15, -math.pi - .15, 9)] for x in (-1.28, 1.28)], 'wood', closed=False, cap0=False, cap1=False, crease=40)
    [s.mesh(np.array([(q * 1.31, .46 + .40 * math.sin(a), .46 * math.cos(a)) for a in np.linspace(-math.pi, 0, 9)]), [tuple(range(9))], 'wood', orient=False) for q in (-1, 1)]; quad(s, (-1.28, .40, -.38), (-1.28, .40, .38), (1.28, .40, .38), (1.28, .40, -.38), 'wet'); [s.slab([(-.56, 0), (.56, 0), (.60, .30), (.30, .14), (0, .08), (-.30, .14), (-.60, .30)], .20, 'dark', c=(x, 0, 0), rot=(0, 90, 0)) for x in (-.85, .85)]
    s.paint('frog', 'plain', C(.42, .66, .28), brush=.5); s.blob((.9, .60, .44), (.12, .08, .10), 'frog', n=7, k=4); [s.blob((.9 + q * .05, .68, .50), .03, 'frog', n=5, k=3) for q in (-1, 1)]


@prop(S, 32)
def HitchRail(s):
    """A hitching rail polished by reins, two posts with horses' heads: 3.3 wide, 1.2 high."""
    mats(s)
    for q in (-1, 1):
        s.tube([(q * 1.40, 0, 0), (q * 1.40, 1.05, 0)], [.13, .11], 'darkt', n=6); s.tube(bend([(q * 1.40, 1.0, 0), (q * 1.40, 1.30, .03), (q * 1.40, 1.36, .20), (q * 1.40, 1.22, .34)], 4), [.11, .10, .09, .075, .06], 'darkt', n=6); [s.slab([(-.03, 0), (.03, 0), (0, .10)], .03, 'dark', c=(q * 1.40 + e * .05, 1.40, .04)) for e in (-1, 1)]; s.ringtube((q * 1.40, .82, .13), .07, .014, 'iron', n=8, k=3)
    s.tube(bend([(-1.40, .96, 0), (0, .90, .02), (1.40, .98, 0)], 4), .075, 'woodt', n=7)


@prop(S, 32, ground=None)
def StageCurtain(s):
    """A swag of red velvet at a stage's side: 1.7 wide, 5.6 long from y 0 down, tied back with a gold rope a third of the way up; the stage's middle is to +X."""
    mats(s); W = lambda v: (1.7 if v < .15 else 1.7 - 1.0 * math.sin(min(1, (v - .15) / .5) * math.pi / 2) if v < .65 else .70 + .55 * (v - .65) / .35); s.sheet(lambda u, v: vec((u - .5) * 2 * .85 if v < .01 else -.85 + u * W(v), -5.6 * v, .16 * math.sin(u * 15 + .6 * math.sin(v * 4)) * (.6 + .5 * (v > .5))), 10, 8, .05, 'pad'); s.belt((-.50, -3.64, 0), .40, .22, .12, .05, 'gold', n=10); s.spike((-.20, -3.70, .22), (-.12, -4.25, .24), .10, 'gold', n=6, steps=2)


@prop(S, 32, ground=None)
def StageValance(s):
    """Three metres of scalloped velvet valance fringed with gold: .95 deep from y .45 to -.5 (repeated along a stage)."""
    mats(s); N = 12; s.sheet(lambda u, v: vec((u - .5) * 3.0, .45 - (.60 + .34 * abs(math.sin(u * math.pi * 2))) * v, .10 + .06 * math.sin(u * 38) * (.3 + v)), N, 3, .05, 'pad'); [s.spike(((k + .5) / N * 3 - 1.5, -.13 - .34 * abs(math.sin((k + .5) / N * math.pi * 2)), .12), ((k + .5) / N * 3 - 1.5, -.28 - .34 * abs(math.sin((k + .5) / N * math.pi * 2)), .12), .06, 'gold', n=4, steps=1) for k in range(N)]; s.tube([(-1.5, .44, .12), (1.5, .44, .12)], .06, 'gold', n=5)


@prop(S, 64)
def Footlight(s):
    """A footlight in a scallop shell, shining towards -Z: .5 wide, .34 high."""
    mats(s); s.slab([(-.12, 0), (.12, 0)] + [(.26 * math.cos(a) * (1 if k % 2 else .92), .10 + .24 * math.sin(a) * (1 if k % 2 else .90)) for k, a in enumerate(np.linspace(-.1, math.pi + .1, 11))], .05, 'brass', c=(0, 0, .06), bulge=.05); s.blob((0, .14, -.02), (.10, .10, .08), 'glow', n=8, k=4); s.box((0, .02, 0), (.40, .05, .22), 'iron', bevel=.01)


@prop(S, 64)
def BarBack(s):
    """Three metres of a bar's back wall: three shelves of bottles between carved herons, 2.5 tall, .5 deep; its back is z 0 (repeated along the bar)."""
    mats(s); cols = [C(.36, .74, .44), C(.95, .60, .22), C(.40, .56, .96), C(.86, .28, .36), C(.92, .86, .60)]; [s.paint('g%d' % k, 'glow', c, cool=c * .45, hot=lt(c, .5)) for k, c in enumerate(cols)]; r = np.random.default_rng(11); quad(s, (-1.5, .1, .02), (1.5, .1, .02), (1.5, 2.45, .02), (-1.5, 2.45, .02), 'dark')
    for k, y in enumerate((.60, 1.32, 2.04)):
        s.box((0, y - .04, .25), (3.0, .07, .48), 'wood', bevel=.012); x = -1.30
        while x < 1.32:
            h = r.uniform(.28, .46); w = r.uniform(.055, .085); m = 'g%d' % r.integers(0, 5); q = r.integers(0, 3)
            with s.at((x, y, .24 + r.uniform(-.06, .06))):
                P = [[(w, 0), (w * 1.1, h * .5), (w * .35, h * .70), (w * .35, h)], [(w * 1.3, 0), (w * 1.3, h * .28), (w * .3, h * .52), (w * .3, h * .9)], [(w * .8, 0), (w * .9, h * .62), (w * .4, h * .74), (w * .4, h)]][q]; s.lathe(P, m, n=6, cap1='wood')
            x += w * 2 + r.uniform(.05, .13)
    for q in (-1, 1):
        s.tube(bend([(q * 1.44, 0, .28), (q * 1.46, .9, .40), (q * 1.44, 1.7, .30), (q * 1.45, 2.4, .34)], 5), [.07, .06, .06, .055, .05, .06], 'darkt', n=5)
    s.slab([(-1.5, 2.42), (1.5, 2.42), (1.5, 2.58), (.6, 2.54), (0, 2.72), (-.6, 2.54), (-1.5, 2.58)], .50, 'dark', c=(0, 0, .25)); s.tube([(-1.5, 2.44, .52), (1.5, 2.44, .52)], .025, 'gold', n=4)


@prop(S, 64)
def BarFront(s):
    """Two metres of bar counter seen from the drinkers' side (+Z): bellied panels, a brass rail on lions' paws, a polished top at 1.28. 1 m deep over all, centred on z 0."""
    mats(s); s.rings([[(x, y, z) for y, z in ((0, .36), (.12, .40), (.18, .32), (.60, .44), (1.02, .34), (1.12, .44), (1.20, .46))] for x in (-1.0, 0, 1.0)], 'boardy', closed=False, cap0=False, cap1=False, crease=30, orient=False); quad(s, (1.0, 0, -.42), (-1.0, 0, -.42), (-1.0, 1.2, -.42), (1.0, 1.2, -.42), 'dark')
    s.rings([[(x, y, z) for y, z in ((1.18, -.52), (1.18, .56), (1.23, .62), (1.28, .58), (1.29, -.50), (1.24, -.56))] for x in (-1.0, 1.0)], 'wood', closed=True, cap0=False, cap1=False, crease=25)
    for x in (-1.0, 1.0):
        s.slab([(-.06, 0), (.06, 0), (.09, .16), (.05, .60), (.09, 1.0), (.06, 1.16), (-.06, 1.16), (-.09, 1.0), (-.05, .60), (-.09, .16)], .12, 'dark', c=(x, 0, .42))
    s.slab(poly(.20, 8, 0, .10), .05, 'gold', c=(0, .62, .45)); s.tube([(-1.0, .24, .66), (1.0, .24, .66)], .035, 'brass', n=6); s.tube(bend([(0, .24, .66), (0, .14, .60), (0, .10, .42)], 3), .03, 'brass', n=5); paw(s, (0, 0, .60), .07, 'brass'); s.tube(bend([(0, .04, .58), (0, .13, .60), (0, .24, .66)], 3), .028, 'brass', n=5)


@prop(S, 64)
def RailSection(s):
    """Two metres of gallery railing: vase-shaped balusters between a newel's halves, a rounded rail: 1.12 high, along X, centred."""
    mats(s); s.tube([(-1, 1.06, 0), (1, 1.06, 0)], .06, 'woodt', n=6); s.box((0, .10, 0), (2.0, .08, .10), 'dark')
    for k in range(7):
        x = -.857 + .2857 * k; s.tube([(x, .12, 0), (x, .28, 0), (x, .46, 0), (x, .74, 0), (x, 1.03, 0)], [.03, .06, .03, .045, .025], 'woodt', n=5)
    for q in (-1, 1):
        s.box((q * .97, .56, 0), (.06, 1.12, .14), 'darky'); s.blob((q * 1.0, 1.18, 0), (.06, .08, .07), 'brass', n=6, k=4)


@prop(S, 32)
def GalleryPost(s):
    """A post under a gallery, 5 m: a palm of carved wood opening at its top (stretched)."""
    mats(s); s.lathe([(.26, 0), (.26, .14), (.16, .24), (.12, .8), (.11, 4.0), (.15, 4.25), (.22, 4.7), (.30, 4.95), (.30, 5.0)], 'darkt', n=8); [s.belt((0, y, 0), r, r, .08, .025, 'brass', n=8) for y, r in ((.70, .13), (4.1, .13))]
    for k in range(4):
        a = k * TAU / 4; d = vec(math.cos(a), 0, math.sin(a)); s.tube(bend([d * .12 + [0, 4.0, 0], d * .24 + [0, 4.4, 0], d * .58 + [0, 4.92, 0]], 3), [.05, .055, .05, .04], 'darkt', n=5)


@prop(S, 32)
def FalseFront(s):
    """A saloon's false front, 10 wide and 6 tall from y 0 (stretched): boards, a stepped and scrolled top with a longhorn over it, a cornice on brackets, frames for a sign 7 x 1.6 at y 2.6. Its back is z 0."""
    mats(s); O = [(-5, 0), (5, 0), (5, 4.2), (4.2, 4.2), (4.0, 4.9), (2.4, 4.9), (2.0, 5.7), (.9, 6.1), (0, 6.2), (-.9, 6.1), (-2.0, 5.7), (-2.4, 4.9), (-4.0, 4.9), (-4.2, 4.2), (-5, 4.2)]; s.mesh(np.array([(x, y, .30) for x, y in O]), [tuple(range(len(O)))], 'twall', orient=False); s.mesh(np.array([(x, y, .0) for x, y in O]), [tuple(range(len(O)))[::-1]], 'dark', orient=False)
    T = O[2:]; [s.rings([[(a[0], a[1] + e, z) for z, e in ((-.10, -.05), (.62, -.05), (.70, .14), (-.10, .20))], [(b[0], b[1] + e, z) for z, e in ((-.10, -.05), (.62, -.05), (.70, .14), (-.10, .20))]], 'ttrim', cap0=True, cap1=True, crease=20) for a, b in zip(T[:-1], T[1:])]
    [quad(s, *(((q * 5, 0, .30), (q * 5, 0, 0), (q * 5, 4.2, 0), (q * 5, 4.2, .30)) if q > 0 else ((q * 5, 0, 0), (q * 5, 0, .30), (q * 5, 4.2, .30), (q * 5, 4.2, 0))), 'twall') for q in (-1, 1)]
    for a, b in (((-3.7, 1.7), (3.7, 1.7)), ((-3.7, 3.55), (3.7, 3.55)), ((-3.6, 1.6), (-3.6, 3.6)), ((3.6, 1.6), (3.6, 3.6))):
        beam(s, a, b, .20, .14, 'ttrim', z=.30)
    for x in (-4.6, -4.2, 4.2, 4.6):
        s.slab([(0, 0), (.50, 0), (.42, -.24), (.14, -.60), (0, -.70)], .16, 'dark', c=(x, 4.12, .28), rot=(0, -90, 0))
    with s.at((0, 5.1, .42)):
        s.blob((0, 0, 0), (.36, .34, .18), 'bone', n=9, k=5); s.blob((0, -.40, .05), (.21, .30, .15), 'bone', n=8, k=5); [s.blob((q * .17, .0, .15), (.08, .09, .05), 'ink', n=7, k=4) for q in (-1, 1)]; [s.tube(bend([(q * .28, .16, 0), (q * .95, .10, .06), (q * 1.45, .30, .06), (q * 1.70, .70, .04)], 6), [.12, .11, .10, .085, .06, .035, .005], 'bone', n=6) for q in (-1, 1)]


# ---- the hotel's
@prop(S, 64, n=2, ground=None)
def HotelWindow(s, i):
    """A grand hotel's window, 1.7 x 2.2 in a brass shell of a frame with a fishtailed keystone, a box of ferns under it (1: a striped blind half down). Centred, the wall z 0."""
    mats(s); greens(s); panes(s, 0, -1.0, 1.5, 2.1, .06, 2, 4, 'round', lead=.06); pts = [(.80 * math.cos(a), .35 + .80 * math.sin(a)) for a in np.linspace(0, math.pi, 7)]; [beam(s, p, q, .14, .16, 'brass', ends=False) for p, q in zip(pts[:-1], pts[1:])]
    for q in (-1, 1):
        beam(s, (q * .80, -1.05), (q * .80, .36), .14, .16, 'brass')
    s.slab([(-.14, -.14), (.14, -.14), (.22, .22), (0, .12), (-.22, .22)], .18, 'gold', c=(0, 1.22, .12)); s.box((0, -1.10, .16), (1.9, .12, .34), 'brass', bevel=.015)
    if i == 0:
        s.box((0, -1.0, .24), (1.5, .20, .26), 'dark', bevel=.015); [s.spike((-.6 + .2 * k, -.92, .24), (-.72 + .24 * k, -.62 - .1 * (k % 2), .44), .07, 'blade', n=4, steps=2, curl=(0, .10, 0), flat=(1, .3)) for k in range(7)]
    else:
        s.sheet(lambda u, v: vec((u - .5) * 1.62, .72 - .75 * v, .10 + .55 * v), 6, 2, .03, 'pad'); [s.spike((-.675 + .27 * k, -.03, .65), (-.675 + .27 * k, -.17, .66), .07, 'gold', n=4, steps=1) for k in range(6)]


@prop(S, 32)
def Marquee(s):
    """A hotel's canopy over its door: a scallop shell of glass and brass 8 wide and 3.5 deep at 5 m, held up by two seahorses, bulbs round its lip. Its back is z 0."""
    mats(s, 99); A = np.linspace(-1, 1, 11); rim = lambda k: vec(4.0 * math.sin(k * 1.35) / math.sin(1.35), 0, 1.4 + 2.1 * math.cos(k * 1.5) * 1.0 - .15)
    R0 = [vec(k * 3.6, 5.9, .02) for k in A]; R1 = [rim(k) + [0, 5.15 - .10 * (j % 2), 0] for j, k in enumerate(A)]; R2 = [rim(k) + [0, 4.80 - .10 * (j % 2), .02] for j, k in enumerate(A)]; R3 = [vec(k * 3.7, 4.9, .02) for k in A]
    s.rings([R0, [(a + b) / 2 + [0, .28 - .12 * (j % 2), 0] for j, (a, b) in enumerate(zip(R0, R1))], R1, R2, R3], ['hull', 'hull', 'gold', 'dark'], closed=False, cap0=False, cap1=False, crease=20); [s.tube([R0[j], (R0[j] + R1[j]) / 2 + [0, .30 - .12 * (j % 2), 0], R1[j]], .05, 'gold', n=4) for j in range(11)]
    for j in range(20):
        k = -1 + 2 * (j + .5) / 20; s.blob(rim(k) + [0, 4.93, .07], .11, 'neon' if j % 2 else 'glow', n=6, k=4)
    for q in (-1, 1):
        x = q * 3.3; s.tube(bend([(x, 0, 2.2), (x + q * .10, .9, 2.35), (x - q * .10, 2.2, 2.05), (x + q * .06, 3.4, 2.4), (x, 4.2, 2.1), (x, 4.75, 2.25)], 12), [.16, .13, .12, .14, .18, .22, .24, .24, .20, .17, .15, .14, .13], 'brass', n=7); s.tube(bend([(x, .2, 2.2), (x, .1, 2.75), (x, .5, 2.95), (x, .62, 2.62)], 6), [.15, .13, .11, .09, .07, .05, .02], 'brass', n=6); s.blob((x, 4.45, 2.30), (.17, .20, .22), 'brass', n=8, k=5); s.tube([(x, 4.42, 2.45), (x, 4.24, 2.80)], [.10, .06], 'brass', n=6); s.blob((x + q * .12, 4.52, 2.42), .045, 'ink', n=6, k=3); [s.spike((x, 2.5 + .45 * j, 1.95), (x, 2.7 + .45 * j, 1.66), .09, 'gold', n=4, steps=1) for j in range(4)]


@prop(S, 32)
def BladeSign(s):
    """A hotel's blade sign, an upright swordfish 9.5 m tall standing out from the wall (z 0) to 2.7, neon down both edges: blank sides 1.7 wide from y .8 to 8 for the letters, at x +-.21."""
    mats(s, 99); O = [(.55, 0), (1.9, .25), (2.5, 1.2), (2.55, 6.8), (2.2, 8.2), (1.75, 9.0), (1.55, 10.4), (1.35, 9.0), (.85, 8.2), (.52, 6.8), (.50, 1.0)]; [s.mesh(np.array([(q * .20, y, z) for z, y in O]), [tuple(range(len(O))) if q < 0 else tuple(range(len(O)))[::-1]], 'iron', orient=False) for q in (-1, 1)]; s.rings([[(q * .20, y, z) for q in (-1, 1)] for z, y in O + O[:1]], 'brass', closed=False, cap0=False, cap1=False, orient=False)
    for q in (-1, 1):
        s.tube([(q * .23, y, 1.53 + (z - 1.53) * .90) for z, y in O[1:]], .055, 'neon', n=4); s.blob((q * .22, 8.35, 1.62), (.05, .17, .17), 'glow', n=8, k=4)
        s.slab([(0, 0), (.9, .5), (.55, -.2), (.8, -.9), (0, -.5)], .06, 'brass', c=(q * .0, .3, 2.0), rot=(0, -90, 0)) if q > 0 else None
    for y in (1.2, 6.9):
        s.tube([(0, y, 0), (0, y, .6)], .10, 'brass', n=6); s.tube([(0, y + .8, 0), (0, y + .1, .55)], .05, 'brass', n=5)


@prop(S, 32)
def FrontDesk(s):
    """A hotel's front desk, 8 m long and bowed to the lobby (+Z), like the hull of a brass boat: its top at 1.28, waves of neon under its lip."""
    mats(s, 99); X = np.linspace(-4, 4, 9); Z = lambda x: .55 + .35 * math.cos(x / 4 * math.pi / 2); prof = ((0, -.10), (.14, -.06), (.20, -.20), (.62, .0), (1.02, -.12), (1.16, .06), (1.24, .10)); s.rings([[(x, y, Z(x) + z) for y, z in prof] for x in X], 'boardy', closed=False, cap0=False, cap1=False, crease=30, orient=False); quad(s, (4, 0, -.5), (-4, 0, -.5), (-4, 1.24, -.5), (4, 1.24, -.5), 'dark')
    s.rings([[(x, 1.22, -.62), (x, 1.22, Z(x) + .16), (x, 1.30, Z(x) + .20), (x, 1.32, -.62)] for x in X], 'tmetal', closed=True, crease=20); [quad(s, *(((q * 4, 0, .45), (q * 4, 0, -.5), (q * 4, 1.24, -.5), (q * 4, 1.24, .45)) if q > 0 else ((q * 4, 0, -.5), (q * 4, 0, .45), (q * 4, 1.24, .45), (q * 4, 1.24, -.5))), 'boardy') for q in (-1, 1)]
    s.tube([(x, 1.06 + .05 * math.sin(x * 5), Z(x) + .02) for x in np.linspace(-3.9, 3.9, 27)], .035, 'neon', n=4)
    for x in X[1:-1:2]:
        s.slab([(0, .30), (.26, .10), (.20, -.20), (0, -.34), (-.20, -.20), (-.26, .10)], .06, 'gold', c=(x, .62, Z(x) + .03), bulge=.03)
    for q in (-1, 1):
        s.blob((q * 4.0, .66, .40), (.20, .60, .20), 'gold', n=8, k=5)
    s.box((-1.5, 1.35, .25), (.62, .06, .44), 'b0', rot=(0, 8, 0), bevel=.01); s.box((-1.5, 1.385, .25), (.56, .02, .40), 'page', rot=(0, 8, 0)); s.tube([(-1.1, 1.36, .30), (-1.02, 1.66, .20)], [.012, .004], 'white', n=4)


@prop(S, 64)
def KeyRack(s):
    """A wall of pigeonholes, a numbered key hanging in most, letters in some: 7.5 wide, 3 tall, .5 deep, a clock like a rising sun over it. Its back is z 0."""
    mats(s); quad(s, (-3.7, 0, .03), (3.7, 0, .03), (3.7, 2.8, .03), (-3.7, 2.8, .03), 'dark'); [s.box((0, .70 * k, .25), (7.5, .08, .50), 'wood') for k in range(5)]; [s.box((-3.7 + .925 * k, 1.4, .25), (.08, 2.8, .48), 'woody') for k in range(9)]
    for r in range(4):
        for k in range(8):
            x, y = -3.24 + .925 * k, .70 * r
            if (r * 5 + k * 3) % 4:
                s.ringtube((x + .1, y + .46, .40), .06, .016, 'brass', n=7, k=3); s.box((x + .1, y + .27, .40), (.035, .28, .025), 'brass'); s.box((x + .14, y + .17, .40), (.07, .05, .025), 'brass')
            if (r + k) % 3 == 0:
                s.box((x - .14, y + .24, .30), (.30, .40, .03), 'page', rot=(-10, 0, 8))
    s.slab([(.55 * math.cos(a) * (1 if k % 2 else .74), .55 * math.sin(a) * (1 if k % 2 else .74)) for k, a in enumerate(np.linspace(0, TAU, 25)[:-1])], .08, 'gold', c=(0, 3.35, .20)); disc(s, (0, 3.35, .24), .36, .06, 'brass', 'page', 14); s.box((.03, 3.45, .31), (.03, .22, .02), 'ink', rot=(0, 0, -16)); s.box((-.07, 3.33, .31), (.16, .03, .02), 'ink', rot=(0, 0, 12))


@prop(S, 64)
def LuggageCart(s):
    """A bellhop's cart, a brass hoop over a mound of cases, a hatbox and a birdcage: 1.4 wide, 2.2 tall."""
    mats(s); s.rings([s.ring((0, y, 0), w * .70, w * .46, 12, power=6) for y, w in ((.24, .97), (.28, 1.0), (.34, 1.0), (.36, .94))], 'b0', crease=30); s.belt((0, .30, 0), .71, .47, .05, .02, 'brass', n=12, power=6); [wheel(s, (x, .12, z), .12, axis='x', spokes=4, rim='iron', tyre='iron', w=.05) for x in (-.5, .5) for z in (-.3, .3)]; s.tube(bend([(-.62, .30, 0), (-.66, 1.5, 0), (-.4, 2.12, 0), (0, 2.24, 0), (.4, 2.12, 0), (.66, 1.5, 0), (.62, .30, 0)], 14), .032, 'brass', n=6); s.blob((0, 2.30, 0), .06, 'gold', n=7, k=4)
    for c, z, m, a in (((0, .56, 0), (1.0, .38, .60), 'leather', 0), ((-.06, .90, .02), (.84, .30, .52), 'b2', 6)):
        s.box(c, z, m, rot=(0, a, 0), bevel=.024); [s.box((c[0] + q * z[0] * .28, c[1], c[2]), (.07, z[1] + .02, z[2] + .02), 'brass', rot=(0, a, 0)) for q in (-1, 1)]; s.tube(bend([(c[0] - .12, c[1], z[2] / 2), (c[0], c[1] - .05, z[2] / 2 + .08), (c[0] + .12, c[1], z[2] / 2)], 3), .02, 'brass', n=4)
    s.lathe([(.20, 1.05), (.21, 1.28), (.225, 1.28), (.225, 1.34), (0, 1.36)], 'pad', n=11) if False else None
    with s.at((-.24, 1.05, .0)):
        s.lathe([(.20, 0), (.20, .22), (.22, .22), (.22, .29), (.02, .30)], 'pad', n=11)
    with s.at((.26, 1.05, 0)):
        s.lathe([(.16, 0), (.17, .04)], 'brass', n=9, cap1='brass'); [s.tube(bend([(.16 * math.cos(a), .04, .16 * math.sin(a)), (.16 * math.cos(a), .30, .16 * math.sin(a)), (0, .46, 0)], 3), .008, 'brass', n=3) for a in np.linspace(0, TAU, 9)[:-1]]; s.blob((0, .18, 0), (.05, .06, .08), 'flame', n=6, k=4); s.ringtube((0, .50, 0), .035, .008, 'brass', n=6, k=3)


@prop(S, 64)
def RoomDoor(s):
    """A hotel room's door in its frame on a wall (z 0): 1.2 x 2.4, four panels, a peephole in a fish's eye, a knob, a shell of a lamp beside it at x .95, a plate for the number at 2.05."""
    mats(s); s.box((0, 1.2, .05), (1.2, 2.4, .07), 'boardy'); [s.box((q * .27, y, .10), (.40, h, .03), 'dark', bevel=.01) for q in (-1, 1) for y, h in ((.62, .76), (1.46, .62))]; s.box((0, 2.05, .10), (.44, .20, .03), 'brass', bevel=.01); s.blob((.47, 1.12, .14), .05, 'gold', n=7, k=4); s.blob((0, 1.66, .10), (.05, .035, .02), 'gold', n=7, k=3)
    for q in (-1, 1):
        s.box((q * .68, 1.24, .08), (.16, 2.50, .16), 'dark', bevel=.02)
    s.slab([(-.86, 0), (.86, 0), (.92, .14), (.4, .16), (0, .32), (-.4, .16), (-.92, .14)], .20, 'dark', c=(0, 2.46, .10)); s.blob((0, 2.62, .20), (.09, .09, .04), 'gold', n=7, k=3)
    s.tube([(.95, 1.60, .02), (.95, 1.62, .18)], .025, 'brass', n=5); s.slab([(-.07, -.14), (.07, -.14)] + [(.17 * math.cos(a), .02 + .17 * math.sin(a)) for a in np.linspace(.1, math.pi - .1, 6)], .04, 'glow', c=(.95, 1.74, .18), bulge=.05)


@prop(S, 32)
def CageLift(s):
    """An open iron lift shaft 14 m tall and 2.5 square, wrought like seaweed, its brass car stuck at 7.5 with a kobold's boot sticking out."""
    mats(s, 99); H = 14
    for qx in (-1, 1):
        for qz in (-1, 1):
            s.tube([(qx * 1.22, 0, qz * 1.22), (qx * 1.22, H, qz * 1.22)], .09, 'brass', n=5)
    for k in range(8):
        y = .15 + 1.95 * k; [s.tube([(-1.22, y, q * 1.22), (1.22, y, q * 1.22)], .06, 'brass', n=4) for q in (-1, 1)]; [s.tube([(q * 1.22, y, -1.22), (q * 1.22, y, 1.22)], .06, 'brass', n=4) for q in (-1, 1)]
        if k < 7:
            for a in range(4):
                if a == 0 and k == 0:
                    continue
                with s.at((0, y, 0), (0, 90 * a, 0)):
                    [s.tube(bend([(q * .2, 0, 1.22), (q * 1.05, .65, 1.22), (q * .15, 1.30, 1.22), (q * .8, 1.95, 1.22)], 5), .035, 'iron', n=3) for q in (-1, 1)]
    s.rings([[(1.02 * a * w, y, 1.02 * b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((6.2, .95), (6.35, 1.0), (8.7, 1.0), (8.9, 1.04), (9.3, .5), (9.5, .1))], 'boardy', crease=20)
    with s.at((0, 6.4, 1.03)):
        panes(s, 0, .3, 1.3, 1.9, .03, 2, 3, 'round', mat='neon'); s.tube([(.3, .02, 0), (.34, -.04, .5), (.36, .16, .62)], [.10, .09, .07], 'leather', n=6)
    s.tube([(0, 9.4, 0), (0, H, 0)], .05, 'iron', n=5); s.box((0, H, 0), (2.7, .2, 2.7), 'iron')


@prop(S, 64, ground=None)
def CrystalChandelier(s):
    """A hotel's chandelier: a jellyfish of gilt and glass, two rings of lamps, tentacles of drops: 3.2 across, 3.4 from its hook (y 1.0) to its tip."""
    mats(s); s.lathe([(.05, 1.0), (.08, .70), (.30, .62), (.75, .40), (1.0, .10), (1.05, -.04), (.90, -.02), (.40, .22)], 'gold', n=14, cap1=False); s.ringtube((0, -.02, 0), 1.55, .06, 'gold', n=20, k=5, rot=(90, 0, 0)); s.ringtube((0, -.85, 0), .95, .05, 'gold', n=16, k=4, rot=(90, 0, 0)); [s.tube(bend([(.9 * math.cos(a), .10, .9 * math.sin(a)), (1.2 * math.cos(a), .16, 1.2 * math.sin(a)), (1.55 * math.cos(a), 0, 1.55 * math.sin(a))], 3), .035, 'gold', n=4) for a in np.linspace(0, TAU, 7)[:-1]]
    for k in range(10):
        a = k * TAU / 10; d = vec(math.cos(a), 0, math.sin(a)); s.lathe([(.05, 0)], 'gold') if False else s.blob(d * 1.55 + [0, .06, 0], (.10, .05, .10), 'gold', n=6, k=3); s.blob(d * 1.55 + [0, .22, 0], (.09, .14, .09), 'glow', n=7, k=4); s.gem(d * 1.55 + [0, -.26, 0], .065, .30, 'crystal', n=5)
    for k in range(8):
        a = k * TAU / 8 + .2; d = vec(math.cos(a), 0, math.sin(a)); s.tube([d * .95 + [0, -.80, 0], d * 1.02 + [0, -.05, 0]], .018, 'gold', n=3); s.gem(d * .95 + [0, -1.16, 0], .07, .42, 'crystal', n=5); s.tube([d * .95 + [0, -.9, 0], d * .55 + [0, -1.45, 0], [0, -1.7, 0]], .016, 'crystal', n=3)
    s.gem((0, -1.15, 0), .30, 1.3, 'crystal', n=8); s.gem((0, -2.1, 0), .12, .6, 'crystal', n=6)


@prop(S, 32)
def ShroomPot(s):
    """A brass urn of glowing cave mushrooms by a door: 1.1 across, 2.2 tall."""
    mats(s); s.lathe([(.34, 0), (.36, .08), (.20, .16), (.24, .26), (.50, .52), (.56, .78), (.60, .82), (.52, .84), (.48, .74)], 'brass', n=11, cap1='soil')
    for x, z, h, r in ((0, -.05, 1.25, .46), (.26, .12, .82, .32), (-.28, .10, .62, .28), (.05, .30, .40, .20)):
        s.tube(bend([(x * .6, .74, z * .6), (x * 1.1, .74 + h * .5, z), (x, .74 + h, z)], 4), [.08, .065, .055, .05, .06], 'bone', n=6); s.lathe([(r * .3, 0)], 'neon') if False else None
        with s.at((x, .74 + h, z)):
            s.lathe([(r * .35, -.02), (r, -.04), (r * 1.04, .02), (r * .82, .20 * r / .46 + .06), (r * .40, .34 * r / .46 + .06), (0, .38 * r / .46 + .06)], 'neon', n=10)


@prop(S, 32)
def HotelPenthouse(s):
    """What's on a hotel's roof: a crooked penthouse of riveted plate with a pagoda's double roof, lit windows, an aerial: 8 x 7, 8 m to its ridge."""
    mats(s, 99); s.rings([[(4.0 * a * w + dx, y, 3.5 * b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, dx in ((0, 1.0, 0), (4.4, .96, .15))], 'twall', cap0=False, crease=20)
    for y, w, h, dx in ((4.3, 1.22, 1.6, .15), (6.2, .82, 1.8, .22)):
        s.rings([[(4.0 * a * q + dx, yy + (.45 if a and b else 0) * (q > w * .9), 3.5 * b * q) for a, b in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))] for yy, q in ((y - .05, w * .96), (y, w), (y + h * .35, w * .72), (y + h, w * .46))], 'troof', cap0='dark', crease=20)
    s.rings([[(4.0 * a * .55 + .2, y, 3.5 * b * .55) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y in (5.4, 6.5)], 'twall', cap0=False, cap1=False, crease=20); s.tube([(.3, 7.9, 0), (.3, 10.2, 0)], [.10, .05], 'iron', n=5); [s.tube([(-.7 + .3, 8.9 + .4 * k, 0), (.7 + .3, 8.9 + .4 * k, 0)], .03, 'iron', n=4) for k in range(3)]; s.blob((.3, 10.25, 0), .16, 'neon', n=7, k=4)
    for k in range(4):
        with s.at((0, 0, 0), (0, 90 * k, 0)):
            z = 3.47 if k % 2 == 0 else 3.95; [panes(s, x, 1.3, 1.3, 1.9, z + .06, 2, 3, 'round') for x in ((-1.9, 0, 1.9) if k % 2 == 0 else (-1.3, 1.3))]


# ------------------------------------------------------------------ the Crystal Tap's outside (a tower 45 m round, built of 48 bays)
@prop(S, 32, behind=WALL)
def TavernBay(s):
    """One bay, 3 wide and 12.6 tall, of the tavern's wall (on its outer face, z 0): a battered foot, a course of carved hops at the gallery (6.6), a cornice on toads' heads."""
    mats(s, 3.0); beam(s, (-1.5, .45), (1.5, .45), .90, .42, 'tstone', ends=False); beam(s, (-1.5, 1.0), (1.5, 1.0), .22, .30, 'tstone', ends=False); beam(s, (-1.5, 6.6), (1.5, 6.6), .40, .24, 'tstone', ends=False); beam(s, (-1.5, 12.45), (1.5, 12.45), .60, .72, 'tstone', ends=False); beam(s, (-1.5, 12.05), (1.5, 12.05), .20, .60, 'gold', ends=False)
    for x in (-.75, .75):
        s.rings([[(x + a * w, y, z) for a, z in ((-1, 0), (-1, d), (0, d + .06), (1, d), (1, 0))] for y, w, d in ((11.1, .10, .06), (11.35, .20, .26), (11.75, .26, .46), (11.95, .28, .54))], 'tstone', closed=False, cap0=False, cap1=False, crease=30); [s.blob((x + q * .13, 11.84, .52), (.06, .06, .05), 'gold', n=6, k=3) for q in (-1, 1)]
    for k in range(4):
        x = -1.125 + .75 * k; s.blob((x, 6.6, .26), (.17, .13, .08), 'gold' if k % 2 else 'tstone', n=7, k=3)


@prop(S, 32, behind=WALL)
def TavernPilaster(s):
    """A pilaster between bays, 12 tall: a vine-wrapped trunk of stone with a ram's head for a capital."""
    mats(s, 3.0); s.rings([[(a * w, y, z) for a, z in ((-1, 0), (-1, d), (-.4, d + .10), (.4, d + .10), (1, d), (1, 0))] for y, w, d in ((0, .58, .62), (1.1, .52, .56), (1.3, .36, .36), (6.3, .33, .33), (6.6, .42, .46), (6.9, .33, .33), (10.6, .30, .30), (10.9, .44, .46), (11.3, .46, .50))], 'tstone', closed=False, cap0=False, cap1=False, crease=22)
    s.blob((0, 11.45, .58), (.30, .32, .26), 'tstone', n=8, k=5); s.blob((0, 11.22, .80), (.17, .18, .16), 'tstone', n=7, k=4); [s.tube([(q * (.24 + .20 * math.sin(a)), 11.62 - .24 * (1 - math.cos(a)), .62 + .05 * a) for a in np.linspace(0, 4.6, 8)], [.12, .12, .11, .10, .085, .07, .05, .02], 'gold', n=5) for q in (-1, 1)]
    s.tube([(.40 * math.sin(y * 1.1), y, .40 + .12 * math.cos(y * 1.1)) for y in np.linspace(1.3, 10.6, 18)], .055, 'gold', n=4)


@prop(S, 32, n=2)
def DrumBay(s, i):
    """A bay of the upper drum, 1.9 wide and 6.2 tall: 0 blind, 1 with a tall lit window under a shell hood; both corbelled at the top. The wall is z 0."""
    mats(s, 3.0); beam(s, (-.95, 6.05), (.95, 6.05), .42, .55, 'tstone', ends=False); beam(s, (-.95, 5.74), (.95, 5.74), .14, .42, 'gold', ends=False); beam(s, (-.95, .2), (.95, .2), .40, .20, 'tstone', ends=False)
    if i:
        panes(s, 0, 1.4, 1.35, 3.1, .06, 2, 5, 'point', lead=.07); [beam(s, (q * .75, 1.3), (q * .75, 3.35), .18, .16, 'tstone') for q in (-1, 1)]; [beam(s, (q * .75, 3.3), (0, 4.75), .20, .18, 'tstone') for q in (-1, 1)]; s.box((0, 1.28, .16), (1.8, .16, .34), 'tstone'); s.slab([(-.12, 0), (.12, 0), (.20, .30), (0, .48), (-.20, .30)], .16, 'gold', c=(0, 4.62, .12))
    else:
        s.rings([[(a * w, y, z) for a, z in ((-1, 0), (-.7, d), (.7, d), (1, 0))] for y, w, d in ((.4, .34, .30), (4.6, .26, .22), (5.3, .40, .40), (5.7, .46, .50))], 'tstone', closed=False, cap0=False, cap1=False, crease=22)


@prop(S, 32, ground=None)
def EaveBay(s):
    """Three metres of eave: scalloped bargeboard and rafters' ends carved as birds' heads, hanging from y 0; out is +Z, the roof's edge at z 0."""
    mats(s, 3.0); N = 12; s.sheet(lambda u, v: vec((u - .5) * 3.0, -(.30 + .16 * abs(math.sin(u * math.pi * 4))) * v + .06, .04), N, 1, .06, 'gold')
    for x in (-1.0, 0, 1.0):
        s.box((x, -.12, -.42), (.16, .22, 1.0), 'dark'); s.blob((x, -.16, .16), (.12, .14, .18), 'dark', n=7, k=4); s.spike((x, -.18, .30), (x, -.30, .48), .06, 'gold', n=4, steps=1)


@prop(S, 32)
def OculusCrown(s):
    """The crown round the tavern's open top: a gilded ring 4.6 in radius, eight tall flames of gold leaning in to the crystal's light, bells between them. Its foot is y 0, 3.2 tall."""
    mats(s, 99); s.rings([s.ring((0, y, 0), w, w, 32) for y, w in ((-.1, 4.95), (.30, 5.05), (.55, 4.85), (.60, 4.55), (.30, 4.35), (-.15, 4.45), (-.1, 4.95))], 'tgold', cap0=False, cap1=False, crease=30)
    for k in range(8):
        a = k * TAU / 8; d = vec(math.cos(a), 0, math.sin(a)); s.tube(bend([d * 4.7 + [0, .4, 0], d * 5.2 + [0, 1.4, 0], d * 4.7 + [0, 2.4, 0], d * 4.1 + [0, 3.2, 0]], 6), [.34, .36, .32, .25, .16, .08, .005], 'tgold', n=6, flat=(1.0, .5)); s.gem(d * 4.72 + [0, .85, 0], .20, .55, 'crystal', n=6)
        b = a + TAU / 16; e = vec(math.cos(b), 0, math.sin(b)); s.tube(bend([e * 4.7 + [0, .5, 0], e * 4.9 + [0, 1.25, 0], e * 4.4 + [0, 1.2, 0]], 4), .06, 'tgold', n=5)
        with s.at(e * 4.4 + [0, 1.16, 0]):
            s.lathe([(.04, 0), (.12, -.08), (.16, -.28), (.24, -.40), (.20, -.40)], 'gold', n=8, cap1='ink')


@prop(S, 32)
def RoofFlag(s):
    """A flag on a turret's pole, streaming to +X: 3.6 tall, the cloth 1.7 long, swallow-tailed, a gold comet on it."""
    mats(s); s.lathe([(.22, 0), (.20, .12), (.09, .20)], 'gold', n=7); s.tube([(0, .1, 0), (0, 3.3, 0)], [.07, .05], 'darkt', n=5); s.slab(poly(.20, 10, 0, .09), .07, 'gold', c=(0, 3.48, 0)); s.sheet(lambda u, v: vec(1.75 * u * (1 - .22 * (1 - abs(2 * v - 1)) * (u > .7)), 3.12 - .95 * v + .10 * math.sin(u * 6), .13 * math.sin(u * 7) * u), 7, 4, .03, 'pad'); s.slab(poly(.22, 10, 0, .09), .04, 'gold', c=(.62, 2.70, .10))


@prop(S, 32, ground=None)
def Keystone(s):
    """An arch's keystone: a gilded hare's face between two sprays of hops: .7 wide, .95 tall, centred, its back z 0."""
    mats(s); s.slab([(-.30, .44), (.30, .44), (.19, -.44), (-.19, -.44)], .16, 'gold', c=(0, 0, .08)); s.blob((0, -.02, .19), (.18, .19, .12), 'gold', n=9, k=5); s.blob((0, -.10, .30), (.08, .065, .05), 'gold', n=7, k=4)
    for q in (-1, 1):
        s.blob((q * .09, .05, .285), (.028, .032, .02), 'ink', n=5, k=3); s.slab([(-.05, 0), (.05, 0), (.07, .22), (0, .44), (-.06, .22)], .05, 'gold', c=(q * .09, .13, .17), rot=(0, 0, -14 * q)); [s.blob((q * (.28 + .10 * k), -.20 + .14 * k, .06), (.10, .08, .06), 'gold', n=6, k=3) for k in range(3)]


@prop(S, 64)
def ReedOrgan(s):
    """A gramophone horn on a cabinet, for a jukebox: 1.2 wide, 2 m to the horn's lip, singing to +Z."""
    mats(s); s.rings([[(.55 * a * w, y, .34 * b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.10, 1.0), (.16, 1.05), (.22, .95), (.84, .95), (.92, 1.06), (.98, 1.06))], 'darky', crease=20); [paw(s, (q * .46, 0, z), .08, 'brass', 0 if z > 0 else 180) for q in (-1, 1) for z in (-.24, .24)]; s.slab(poly(.20, 12, 0, .10), .04, 'gold', c=(0, .54, .34)); s.rings([s.ring((0, y, 0), .24, .24, 12) for y in (.98, 1.02)], 'ink'); s.tube(bend([(.32, .98, -.20), (.34, 1.34, -.30), (.05, 1.50, -.20), (0, 1.62, .20), (0, 1.66, .52)], 8), [.05, .045, .05, .06, .08, .12, .20, .34, .52], 'brass', n=11, cap1='ink')
