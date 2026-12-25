"""Indoors (family Room): furniture, lamps, books and the clutter of offices, classrooms and taverns. Fronts face +Z, wall pieces stand on z = 0.
Bowed legs, crooked backs and paws for feet: nothing here is straight. Slots: Paint (a cushion, a banner, a bottle), Glow, Flame, Crystal, Glass;
tiles @Stone, @Wall, @Trim, @Wood, @Cloth."""
import math

import numpy as np

from people import dk, lt
from props import prop
from props_green import card, clump, flower, greens
from props_town import beam, panes, quad
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec

R = 'Room'
TAU = math.tau
WALL = [((-20, -20, -9), (20, 30, -.02))]
BOOKS = (C(.62, .16, .14), C(.17, .28, .60), C(.20, .46, .26), C(.52, .33, .16), C(.44, .19, .50), C(.78, .60, .24), C(.13, .40, .44))


def kit(s):
    s.paint('wood', 'wood', C(.50, .31, .18), grain='x'); s.paint('woody', 'wood', C(.50, .31, .18), grain='y'); s.paint('woodt', 'wood', C(.50, .31, .18), grain='t'); s.paint('dark', 'wood', C(.33, .20, .13), grain='x'); s.paint('darky', 'wood', C(.33, .20, .13), grain='y'); s.paint('darkt', 'wood', C(.33, .20, .13), grain='t')
    s.paint('gold', 'metal', C(.98, .76, .28)); s.paint('brass', 'metal', C(.86, .64, .28)); s.paint('iron', 'metal', C(.28, .27, .33)); s.paint('steel', 'metal', C(.66, .68, .74)); s.paint('ink', 'plain', C(.08, .07, .09)); s.paint('page', 'paper', C(.96, .91, .78)); s.paint('wax', 'plain', C(.96, .92, .80), brush=.3); s.paint('bone', 'plain', C(.93, .89, .77)); s.paint('white', 'plain', C(.96, .95, .97), brush=.25)
    s.paint('cloth', 'cloth', C(.95, .95, .95), folds=2, slot='Paint'); s.paint('pad', 'cloth', C(.96, .96, .96), slot='Paint', brush=.3); s.paint('paint', 'plain', C(.95, .95, .95), slot='Paint', brush=.3); s.paint('flame', 'glow', C(1, .62, .18), hot=C(1, .96, .66)); s.paint('glow', 'glow', C(1, 1, 1), slot='Glow', cool=C(.80, .72, .66)); s.paint('glass', 'glow', C(1, 1, 1), slot='Glass', cool=C(.72, .66, .70)); s.paint('crystal', 'gem', C(.92, .95, 1), slot='Crystal', glow=.6)
    s.paint('leather', 'leather', C(.50, .20, .13)); s.paint('stone', 'stone', C(.68, .65, .66), crack=5.0); s.paint('coal', 'stone', C(.16, .14, .17), crack=9); s.paint('ember', 'glow', C(1, .42, .10), hot=C(1, .90, .5)); s.paint('fur', 'fur', C(.84, .52, .24), color2=C(.66, .38, .16)); s.paint('red', 'plain', C(.80, .18, .16))
    for n in ('Stone', 'Wall', 'Trim', 'Wood', 'Cloth', 'Gold'):
        s.paint('t' + n.lower(), 'tile', C(1, 1, 1), slot='@' + n)
    for i, c in enumerate(BOOKS):
        s.paint('b%d' % i, 'cloth', c, trims=((.12, .17, C(.92, .74, .32)), (.80, .85, C(.92, .74, .32))))
    s.step = 2.4


def candle(s, p, h=.22, r=.035, holder=None):
    """A candle standing at p, wax run down one side, burning; holder: the paint of its dish."""
    p = np.array(p, float)
    if holder:
        s.lathe([(r * 2.6, 0), (r * 2.9, r * .6), (r * 1.2, r * .5), (r * 1.3, r * 1.4)], holder, n=8) if p is None else None
        with s.at(p):
            s.lathe([(r * 2.4, 0), (r * 3.0, r * .8), (r * 1.4, r * .7), (r * 1.5, r * 1.6)], holder, n=8)
    s.tube([p + [0, r * .5, 0], p + [r * .15, h * .6, 0], p + [0, h, 0]], [r * 1.15, r * .95, r], 'wax', n=6); s.tube([p + [r * .9, h, 0], p + [r * 1.1, h * .55, 0]], [r * .35, r * .5], 'wax', n=4)
    s.tube([p + [0, h + r * .2, 0], p + [0, h + r * 1.4, 0], p + [r * .3, h + r * 4.0, 0]], [r * .35, r * .8, .0005], 'flame', n=5)


def paw(s, p, r, mat, turn=0.0):
    with s.at(p, (0, turn, 0)):
        s.blob((0, r * .5, r * .25), (r, r * .55, r * 1.25), mat, n=6, k=3)


def leg(s, top, foot, r, mat='darkt', foot_mat='brass'):
    """A bowed leg ending in a paw."""
    a, b = np.array(top, float), np.array(foot, float); o = b - a; o = np.array([o[0], 0, o[2]]); L = np.linalg.norm(o); d = o / L if L > 1e-6 else np.zeros(3); h = a[1] - b[1]
    s.tube(bend([a, a + d * h * .16 + [0, -h * .30, 0], b - d * h * .05 + [0, h * .22, 0], b + [0, r * .3, 0]], 5), [r * 1.35, r * 1.5, r * 1.1, r * .75, r * .7, r * .9], mat, n=5)
    paw(s, b, r * 1.15, foot_mat, math.degrees(math.atan2(d[0], d[2])))


def shelf(s, x0, x1, y, z, d, h0, h1, seed, curios=.10, front=1):
    """A row of books standing on y, their spines at z (facing +Z), d deep: some lean, some lie flat, and here and there a curio."""
    r = np.random.default_rng(seed); x = x0
    while x < x1 - .06:
        q = r.random()
        if q < curios and x < x1 - .5:
            c = x + .19; k = r.integers(0, 4)
            if k == 0:
                s.lathe([(.07, y), (.10, y + .03), (.105, y + .17), (.05, y + .23), (.06, y + .28)], 'glow', n=7) if False else None
                with s.at((c, y, z - .12)):
                    s.lathe([(.07, 0), (.10, .03), (.105, .17), (.05, .23), (.06, .27)], 'glow', n=7, cap1='wood')
            elif k == 1:
                with s.at((c, y, z - .13)):
                    s.lathe([(.10, 0), (.03, .05), (.03, .10)], 'brass', n=6); s.blob((0, .23, 0), .125, 'b1', n=8, k=5, rot=(0, 0, 20)); s.ringtube((0, .23, 0), .15, .010, 'brass', n=9, k=3, arc=200, rot=(0, 0, 70))
            elif k == 2:
                candle(s, (c, y, z - .10), .20, .03, 'brass')
            else:
                with s.at((c, y, z - .12)):
                    s.blob((0, .11, 0), (.09, .11, .11), 'bone', n=7, k=4); s.spike((0, .08, .06), (0, .03, .20), .05, 'bone', n=5, steps=1); [s.blob((t * .05, .12, .09), (.028, .032, .02), 'ink', n=5, k=3) for t in (-1, 1)]; [s.spike((t * .05, .18, 0), (t * .15, .28, -.02), .02, 'bone', n=4, steps=2, curl=(t * .03, 0, 0)) for t in (-1, 1)]
            x += .40; continue
        if q < curios + .10 and x < x1 - .5:
            for k in range(r.integers(2, 5)):
                s.box((x + .20, y + .035 + k * .072, z - .16), (.36 + .04 * r.random(), .068, .27), 'b%d' % r.integers(0, 7), rot=(0, r.uniform(-9, 9), 0))
            x += .45; continue
        w, h, dp = r.uniform(.06, .13), r.uniform(h0, h1), r.uniform(.7, 1.0) * d; m = 'b%d' % r.integers(0, 7)
        if q > .93 and x < x1 - .4:
            a = 15; s.box((x + h * .13 + w * .5, y + h * .5, z - dp / 2), (w, h, dp), m, rot=(0, 0, a)); x += w + h * .28
        else:
            s.box((x + w / 2, y + h / 2, z - dp / 2 - .02 * r.random()), (w - .006, h, dp), m, rot=(0, 0, r.uniform(-1.2, 1.2))); x += w + .006


def open_book(s, c, w=.6, d=.40, rot=(0, 0, 0), cover='b1'):
    """Lying open, its spine along z: covers, fat pages curling at the edge."""
    with s.at(c, rot):
        for q in (-1, 1):
            s.sheet(lambda u, v, q=q: vec(q * u * w / 2, .012 + .05 * math.sin(u * 2.6) * (1 - u * .4), (v - .5) * d), 3, 1, .035, 'page'); s.box((q * w * .26, .004, 0), (w * .53, .014, d * 1.08), cover, rot=(0, 0, q * 2))


# ------------------------------------------------------------------ seats (the sitter faces +Z)
@prop(R, 64)
def BarStool(s):
    """A saddle on three kangaroo legs with a brass foot-ring: the seat at .78."""
    kit(s); s.rings([s.ring((0, y, 0), w, w * .92, 11, shape=lambda a, p, y=y: p * [1, 1, 1] + vec(0, .02 * math.cos(2 * a), 0)) for y, w in ((.69, .10), (.70, .24), (.75, .29), (.80, .28), (.785, .16), (.775, .02))], 'wood', crease=40)
    for k in range(3):
        a = k * TAU / 3 + .5; d = vec(math.sin(a), 0, math.cos(a)); leg(s, d * .15 + [0, .72, 0], d * .29, .034)
    s.ringtube((0, .27, 0), .235, .016, 'brass', n=12, k=5, rot=(90, 0, 0))


@prop(R, 64)
def Stool(s):
    """A milking stool grown up: a slab with a bite out of it on three splayed legs, the seat at .60."""
    kit(s); s.rings([s.ring((0, y, 0), w, w, 10, shape=lambda a, p: p * (1 + .05 * math.cos(3 * a))) for y, w in ((.52, .25), (.54, .28), (.60, .28), (.61, .24))], 'wood', crease=30)
    for k in range(3):
        a = k * TAU / 3 + .2; d = vec(math.sin(a), 0, math.cos(a)); s.tube([d * .12 + [0, .55, 0], d * .22 + [0, .26, 0], d * .28 + [0, .02, 0]], [.038, .046, .034], 'darkt', n=6)
    for k in range(3):
        a, b = [k * TAU / 3 + .2, (k + 1) * TAU / 3 + .2]; s.tube([vec(math.sin(a) * .215, .27, math.cos(a) * .215), vec(math.sin(b) * .215, .24, math.cos(b) * .215)], .016, 'woodt', n=4)


@prop(R, 64)
def LogSeat(s):
    """A log with an axe-cut seat, a knot and a shelf of fungus: 1.25 m long, .5 high."""
    kit(s); s.paint('bark', 'wood', C(.38, .26, .17), grain='x', gf=5); s.paint('cut', 'wood', C(.80, .60, .38), grain='y')
    with s.at((0, .24, 0), (0, 0, 90)):
        s.rings([s.ring((0, y, 0), w, w, 10, shape=lambda a, p, y=y: np.array([min(p[0] * (1 + .06 * math.sin(a * 5 + y * 3)), .25), p[1], p[2] * (1 + .06 * math.sin(a * 4))])) for y, w in ((-.62, .24), (-.2, .26), (.25, .25), (.62, .27))], 'bark', cap0='cut', cap1='cut', crease=40)
    s.blob((-.42, .30, .22), (.10, .09, .08), 'bark', n=6, k=3)
    for x, y, r in ((.40, .22, .11), (.46, .32, .08)):
        s.lathe([(r, 0), (r * .9, .03), (0, .06)], 'wax', n=8) if False else s.blob((x, y, .25), (r, .025, r * .8), 'wax', n=8, k=3)


@prop(R, 64)
def SeatBench(s):
    """A piano bench on lyre legs, its cushion buttoned: 1.1 m long, seat at .56."""
    kit(s); s.box((0, .47, 0), (1.10, .07, .40), 'dark', bevel=.02); s.rings([s.ring((0, y, 0), w * .53, w * .20, 12, power=4) for y, w in ((.50, .98), (.55, 1.03), (.59, .94), (.60, .5))], 'pad', crease=45)
    for q in (-1, 1):
        for z in (-1, 1):
            s.tube(bend([(q * .40, .45, 0), (q * .40, .30, z * .17), (q * .40, .14, z * .06), (q * .40, .03, z * .19)], 5), .024, 'darkt', n=5); paw(s, (q * .40, 0, z * .19), .035, 'brass', 0 if z > 0 else 180)
    s.tube([(-.40, .16, 0), (.40, .16, 0)], .018, 'brass', n=5)
    for x in (-.32, 0, .32):
        s.blob((x, .60, 0), (.03, .012, .03), 'gold', n=6, k=3)


@prop(R, 64)
def SideChair(s):
    """A crooked dining chair: .65 wide, a heart cut from its splat, seat at .48."""
    kit(s); s.box((0, .40, 0), (.60, .07, .56), 'dark', bevel=.02, taper=(.96, .96)); s.rings([s.ring((0, y, .01), w * .28, w * .26, 10, power=4) for y, w in ((.43, 1.0), (.48, 1.04), (.51, .9), (.52, .4))], 'pad', crease=45)
    for q in (-1, 1):
        leg(s, (q * .25, .40, .23), (q * .29, 0, .28), .028); s.tube([(q * .26, .40, -.24), (q * .28, 0, -.31)], [.036, .028], 'darkt', n=5); s.tube(bend([(q * .26, .38, -.25), (q * .29, .80, -.30), (q * .24, 1.12, -.34)], 4), [.034, .032, .030, .028, .024], 'darkt', n=5); s.blob((q * .24, 1.15, -.34), .038, 'gold', n=6, k=4)
    s.slab([(-.25, .92), (-.13, 1.02), (0, 1.13), (.13, 1.02), (.25, .92), (.22, .82), (0, .88), (-.22, .82)], .045, 'wood', c=(0, 0, -.32), rot=(-4, 0, 0)); s.slab([(-.07, .50), (.07, .50), (.11, .70), (.06, .90), (-.06, .90), (-.11, .70)], .03, 'wood', c=(0, 0, -.29), rot=(-4, 0, 0)); s.blob((0, .72, -.285), (.035, .04, .03), 'gold', n=6, k=3)


@prop(R, 64)
def ArmChair(s):
    """A wing chair with ears like a bat's, on lion's paws: .85 wide, seat at .48, 1.35 tall."""
    kit(s); s.rings([s.ring((0, y, 0), w * .42, w * .34, 12, power=4) for y, w in ((.14, .92), (.20, 1.0), (.36, 1.0), (.38, .9))], 'pad', crease=45); s.rings([s.ring((0, y, .05), w * .31, w * .28, 11, power=4) for y, w in ((.36, .98), (.44, 1.06), (.50, 1.0), (.52, .5))], 'pad', crease=50)
    s.slab([(-.40, .36), (-.44, .80), (-.52, 1.22), (-.44, 1.36), (-.30, 1.22), (0, 1.32), (.30, 1.22), (.44, 1.36), (.52, 1.22), (.44, .80), (.40, .36)], .20, 'pad', c=(0, 0, -.28), rot=(-7, 0, 0), bulge=.06)
    for q in (-1, 1):
        s.slab([(-.28, .36), (.24, .36), (.30, .58), (.24, .70), (-.04, .70), (-.16, .98), (-.30, 1.10)], .13, 'pad', c=(q * .39, 0, 0), rot=(0, 90, 0), bulge=.025); s.tube([(q * .40, .67, -.18), (q * .41, .70, .10), (q * .40, .64, .29)], [.075, .085, .07], 'pad', n=7); s.lathe([(.05, 0), (.03, .02), (0, .03)], 'gold', n=7) if False else s.blob((q * .40, .64, .36), (.045, .045, .02), 'gold', n=7, k=3)
        paw(s, (q * .34, 0, .26), .06, 'brass'); paw(s, (q * .34, 0, -.26), .06, 'brass', 180); [s.tube([(q * .34, .05, z), (q * .34, .16, z)], .04, 'darkt', n=5) for z in (-.26, .26)]
    for x, y in ((-.18, .72), (0, .84), (.18, .72), (0, 1.08)):
        s.blob((x, y, -.115 - (y - .72) * .14), (.024, .024, .012), 'gold', n=6, k=3)


@prop(R, 64)
def Couch(s):
    """A camel-backed settee with rolled arms: 1.5 wide, seat at .48, 1.2 tall."""
    kit(s); s.rings([s.ring((0, y, 0), w * .76, w * .34, 14, power=5) for y, w in ((.14, .94), (.20, 1.0), (.36, 1.0), (.38, .9))], 'pad', crease=45)
    for q in (-1, 1):
        s.rings([s.ring((q * .32, y, .06), w * .31, w * .27, 10, power=4) for y, w in ((.36, .98), (.44, 1.04), (.50, .98), (.52, .5))], 'pad', crease=50)
        s.slab([(-.30, .20), (.26, .20), (.32, .56), (.22, .72), (-.28, .66)], .15, 'pad', c=(q * .72, 0, 0), rot=(0, 90, 0), bulge=.03); s.tube([(q * .74, .66, -.22), (q * .76, .70, .08), (q * .74, .64, .30)], [.09, .10, .085], 'pad', n=8); s.blob((q * .74, .64, .385), (.055, .055, .02), 'gold', n=7, k=3)
        for z in (-.24, .26):
            paw(s, (q * .62, 0, z), .06, 'brass', 0 if z > 0 else 180); s.tube([(q * .62, .05, z), (q * .62, .16, z)], .04, 'darkt', n=5)
        s.blob((q * .56, .66, .02), (.17, .16, .07), 'b5', n=8, k=4, power=3, rot=(-20, -25 * q, 45))
    s.slab([(-.74, .36), (-.76, .80), (-.60, .98), (-.38, .92), (-.18, 1.08), (0, 1.16), (.18, 1.08), (.38, .92), (.60, .98), (.76, .80), (.74, .36)], .19, 'pad', c=(0, 0, -.28), rot=(-8, 0, 0), bulge=.05)
    s.tube(bend([(-.78, .80, -.36), (-.60, 1.0, -.39), (-.38, .94, -.385), (0, 1.18, -.42), (.38, .94, -.385), (.60, 1.0, -.39), (.78, .80, -.36)], 12), .03, 'darkt', n=5); s.slab([(0, .12), (.06, .03), (.14, 0), (.05, -.04), (0, -.10), (-.05, -.04), (-.14, 0), (-.06, .03)], .04, 'gold', c=(0, 1.20, -.40))
    for x, y in ((-.45, .72), (-.15, .80), (.15, .80), (.45, .72)):
        s.blob((x, y, -.135 - (y - .72) * .14), (.026, .026, .012), 'gold', n=6, k=3)


@prop(R, 64)
def GardenBench(s):
    """A backless bench of twisted branches with a cushion: 1.3 wide, seat at .48."""
    kit(s); s.box((0, .40, 0), (1.24, .06, .50), 'wood', bevel=.02); s.rings([s.ring((0, y, 0), w * .61, w * .24, 12, power=5) for y, w in ((.43, .98), (.47, 1.02), (.50, .94), (.51, .5))], 'pad', crease=45)
    for q in (-1, 1):
        for z in (-1, 1):
            s.tube(bend([(q * .48, .40, z * .16), (q * .60, .24, z * .10), (q * .50, .10, z * .20), (q * .58, 0, z * .24)], 5), [.04, .045, .04, .036, .036, .05], 'darkt', n=5)
        s.tube([(q * .56, .18, -.17), (q * .52, .22, .17)], .02, 'woodt', n=4)
    s.tube(bend([(-.55, .20, 0), (0, .32, .02), (.55, .20, 0)], 4), .022, 'woodt', n=4)


@prop(R, 64)
def TubChair(s):
    """A leather tub chair, brass-nailed: .75 across, seat at .55 (it stands a little high)."""
    kit(s); arc = np.linspace(-2.35, 2.35, 11); H = lambda a: .74 + .30 * math.cos(a / 2) ** 2
    for m, r0, r1 in (('pad', .30, .40),):
        rows = []
        for a in arc:
            d = vec(math.sin(a), 0, -math.cos(a)); rows.append([d * r1 * .92 + [0, .14, 0], d * r1 + [0, .40, 0], d * (r1 + .05) + [0, H(a) - .05, 0], d * (r1 - .01) + [0, H(a), 0], d * (r0 - .01) + [0, H(a) - .05, 0], d * r0 + [0, .40, 0], d * r0 * .92 + [0, .14, 0]])
        s.rings(rows, m, crease=50)
    s.rings([s.ring((0, y, .02), w, w, 11) for y, w in ((.16, .32), (.42, .33), (.52, .32), (.56, .26), (.57, .05))], 'pad', crease=45)
    for a in arc[::2]:
        d = vec(math.sin(a), 0, -math.cos(a)); s.blob(d * .462 + [0, H(a) - .10, 0], .016, 'gold', n=5, k=3)
    for k in range(4):
        a = k * TAU / 4 + .78; s.lathe([(.03, 0), (.045, .06), (.03, .15)], 'brass', n=6) if False else s.tube([(math.sin(a) * .28, .16, math.cos(a) * .28), (math.sin(a) * .31, 0, math.cos(a) * .31)], [.04, .026], 'brass', n=6)


@prop(R, 96)
def HeadChair(s):
    """The Headmaster's chair: a back like a folded pair of wings, a moon at its top, 2.9 m tall, seat at .62."""
    kit(s); s.rings([s.ring((0, y, 0), w * .52, w * .44, 10, power=5) for y, w in ((.40, .9), (.46, 1.0), (.56, 1.0), (.58, .9))], 'darky', crease=25); s.rings([s.ring((0, y, .03), w * .46, w * .38, 11, power=4) for y, w in ((.56, .98), (.63, 1.04), (.68, .92), (.69, .4))], 'pad', crease=45)
    for q in (-1, 1):
        s.slab([(0, .5), (q * .52, .5), (q * .50, 1.2), (q * .62, 1.9), (q * .52, 2.55), (q * .30, 2.30), (q * .12, 2.62), (0, 2.40)], .11, 'darky', c=(0, 0, -.40), rot=(-3, 0, 0)); s.slab([(q * .05, .72), (q * .38, .72), (q * .38, 1.25), (q * .46, 1.85), (q * .28, 2.12), (q * .05, 2.22)], .05, 'pad', c=(0, 0, -.335), rot=(-3, 0, 0), bulge=.05)
        for k in range(4):
            s.tube([(q * .52, 1.30 + .28 * k, -.34), (q * .30, 1.12 + .30 * k, -.30)], [.022, .014], 'gold', n=4)
        s.tube(bend([(q * .48, 1.10, -.36), (q * .53, 1.02, -.05), (q * .52, .98, .36), (q * .56, .84, .44)], 6), [.05, .05, .055, .06, .055, .045, .03], 'darkt', n=6); s.tube([(q * .50, .52, .30), (q * .52, .96, .30)], [.045, .035], 'darkt', n=6); s.blob((q * .53, .96, .42), (.06, .06, .07), 'gold', n=7, k=4)
        leg(s, (q * .44, .42, .34), (q * .50, 0, .42), .045); leg(s, (q * .44, .42, -.34), (q * .50, 0, -.44), .045)
    moon = [(.24 * math.cos(a), .24 * math.sin(a)) for a in np.linspace(.9, TAU - .9, 11)] + [(.10 + .17 * math.cos(a), .17 * math.sin(a)) for a in np.linspace(TAU - 1.3, 1.3, 9)]
    s.slab(moon, .07, 'gold', c=(0, 2.72, -.46), rot=(0, 0, 90)); s.gem((0, 2.80, -.45), .07, .20, 'crystal', n=6)


# ------------------------------------------------------------------ tables, desks, lecterns
@prop(R, 64)
def RoundTable(s):
    """A tavern table on one fat turned leg and three paws: 1.3 across, .86 high."""
    kit(s); s.paint('top', 'wood', C(.58, .37, .21), grain='x', planks=5); s.rings([s.ring((0, y, 0), w, w, 14, shape=lambda a, p: p * (1 + .012 * math.sin(a * 5))) for y, w in ((.78, .57), (.80, .65), (.85, .66), (.862, .63))], 'top', crease=30); s.lathe([(.30, .78), (.12, .70), (.09, .60), (.15, .50), (.17, .42), (.10, .32), (.13, .24), (.16, .14), (.06, .10)], 'darkt', n=9)
    for k in range(3):
        a = k * TAU / 3 + .3; d = vec(math.sin(a), 0, math.cos(a)); s.tube(bend([d * .08 + [0, .24, 0], d * .22 + [0, .24, 0], d * .40 + [0, .04, 0]], 4), [.055, .06, .05, .04, .04], 'darkt', n=5); paw(s, d * .40, .05, 'brass', math.degrees(a))
    s.belt((0, .82, 0), .665, .665, .035, .008, 'brass', n=14)


@prop(R, 64)
def TeaTable(s):
    """A pie-crust table with tea for two: .75 across, .63 high."""
    kit(s); s.rings([s.ring((0, y, 0), w, w, 16, shape=lambda a, p: p * (1 + .035 * math.cos(8 * a))) for y, w in ((.58, .33), (.60, .38), (.645, .39), (.63, .35), (.625, .02))], 'wood', crease=40); s.lathe([(.12, .59), (.04, .54), (.035, .42), (.07, .34), (.035, .24), (.06, .14), (.03, .10)], 'darkt', n=8)
    for k in range(3):
        a = k * TAU / 3; d = vec(math.sin(a), 0, math.cos(a)); leg(s, d * .03 + [0, .20, 0], d * .26, .022)
    with s.at((0, .63, -.02)):          # a teapot like a fat bird
        s.blob((0, .10, 0), (.115, .10, .115), 'white', n=9, k=5); s.tube(bend([(0, .09, .09), (0, .11, .17), (0, .19, .20)], 4), [.035, .026, .02, .016, .018], 'white', n=6); s.tube(bend([(0, .16, -.09), (0, .19, -.18), (0, .08, -.19), (0, .05, -.10)], 5), .013, 'white', n=5); s.lathe([(.06, .185), (.05, .205), (.015, .215), (.018, .235), (0, .245)], 'gold', n=8); s.belt((0, .10, 0), .117, .117, .014, .003, 'gold', n=9)
    for x, z in ((.20, .17), (-.21, .14)):
        with s.at((x, .63, z)):
            s.lathe([(.03, 0), (.085, .012), (.085, .016), (.03, .010)], 'white', n=9); s.lathe([(.026, .012), (.05, .04), (.055, .075), (.048, .075), (.044, .06)], 'white', n=9, cap1='b3'); s.ringtube((.062, .045, 0), .02, .006, 'white', n=6, k=3)


@prop(R, 64)
def Lectern(s):
    """An eagle in brass on a turned post, its back spread to hold a book open: the book at 1.2, tipped towards the reader at -Z."""
    kit(s); s.lathe([(.30, 0), (.28, .06), (.12, .10), (.09, .20), (.13, .34), (.07, .48), (.10, .62), (.16, .70), (.17, .75), (.08, .78)], 'darkt', n=8)
    s.blob((0, .92, .06), (.12, .17, .11), 'brass', n=8, k=5); s.blob((0, 1.09, .20), (.075, .08, .09), 'brass', n=7, k=4); s.spike((0, 1.09, .27), (0, 1.03, .35), .032, 'gold', n=5, steps=2, curl=(0, .02, .01))
    for q in (-1, 1):
        s.slab([(0, -.05), (q * .18, .02), (q * .42, .16), (q * .46, .10), (q * .40, -.02), (q * .42, -.10), (q * .32, -.10), (q * .30, -.20), (q * .20, -.16), (q * .10, -.24), (0, -.20)], .05, 'brass', c=(0, 1.17, .04), rot=(-62, 0, 0)); s.blob((q * .035, 1.11, .265), .014, 'ink', n=5, k=3); s.tube([(q * .05, .80, .06), (q * .06, .76, .14)], [.03, .02], 'gold', n=5)
    open_book(s, (0, 1.17, -.02), .62, .42, (-25, 0, 0), 'b0')


@prop(R, 64, n=2)
def ClassDesk(s, i):
    """A pupils' desk for two, 1.9 x .85, .84 high, facing +Z: scroll-ended, scratched, with a book, parchment, quill and ink (1: a frog in a jar)."""
    kit(s); s.paint('top', 'wood', C(.60, .39, .23), grain='x', planks=5); s.box((0, .80, 0), (1.92, .075, .86), 'top', bevel=.02); s.box((0, .845, .38), (1.86, .035, .06), 'dark', bevel=.01)
    for q in (-1, 1):
        s.slab([(-.36, 0), (-.28, .06), (-.10, .08), (.10, .08), (.28, .06), (.36, 0), (.40, .10), (.26, .22), (.20, .46), (.30, .64), (.38, .77), (-.38, .77), (-.30, .64), (-.20, .46), (-.26, .22), (-.40, .10)], .075, 'darky', c=(q * .82, 0, 0), rot=(0, 90, 0))
        s.blob((q * .86, .42, 0), (.012, .07, .07), 'brass', n=8, k=3)
    s.slab([(-.80, .38), (.80, .38), (.80, .72), (.40, .68), (0, .72), (-.40, .68), (-.80, .72)], .045, 'wood', c=(0, 0, .30)); s.paint('school', 'cloth', C(.95, .95, .95), slot='Paint', trims=((.1, .16, C(.9, .72, .3)), (.84, .90, C(.9, .72, .3))))
    s.box((-.46, .885, .02), (.40, .085, .29), 'school', rot=(0, -14 + 26 * i, 0), bevel=.012); s.box((-.44, .880, .015), (.385, .06, .30), 'page', rot=(0, -14 + 26 * i, 0))
    s.sheet(lambda u, v: vec(.02 + .36 * u, .843 + .035 * (2 * v - 1) ** 6, .16 - .34 * v), 1, 4, .006, 'page')
    for k in range(4):
        s.box((.18 - .02 * (k % 2), .850, .10 - .06 * k), (.24 - .05 * (k % 3), .004, .014), 'ink')
    with s.at((.64, .84, .16)):
        s.lathe([(.055, 0), (.065, .04), (.03, .065), (.04, .08)], 'ink', n=7); s.tube(bend([(.0, .05, 0), (.03, .20, -.03), (.12, .33, -.06)], 3), [.006, .010, .006, .002], 'white', n=3); s.slab([(0, 0), (.05, .08), (.06, .20), (0, .28), (-.02, .14)], .006, 'white', c=(.045, .14, -.03), rot=(0, 20, -22))
    if i == 1:
        s.paint('jar', 'glass', C(.62, .80, .78)); s.paint('frog', 'plain', C(.42, .70, .26))
        with s.at((.42, .84, -.22)):
            s.lathe([(.07, 0), (.085, .02), (.085, .16), (.06, .19)], 'jar', n=8, cap1='wood'); s.lathe([(.065, .19), (.065, .22)], 'wood', n=8); s.blob((0, .045, .055), (.05, .035, .045), 'frog', n=7, k=3); [s.blob((q * .025, .08, .07), .014, 'gold', n=5, k=3) for q in (-1, 1)]


@prop(R, 64)
def ClassChair(s):
    """A pupil's chair, its back a pair of round ears: seat at .48, facing +Z."""
    kit(s); s.rings([s.ring((0, y, 0), w * .29, w * .25, 9, power=3) for y, w in ((.42, .94), (.45, 1.02), (.48, 1.0), (.485, .9))], 'wood', crease=30); s.slab([(-.20, .62), (-.30, .82), (-.26, 1.02), (-.12, 1.02), (0, .90), (.12, 1.02), (.26, 1.02), (.30, .82), (.20, .62)], .05, 'wood', c=(0, 0, -.25), rot=(-6, 0, 0))
    for q in (-1, 1):
        s.tube([(q * .20, .44, .18), (q * .25, 0, .23)], [.036, .026], 'darkt', n=5); s.tube([(q * .20, .44, -.18), (q * .25, 0, -.27)], [.036, .026], 'darkt', n=5); s.tube([(q * .17, .46, -.20), (q * .16, .68, -.27)], .026, 'darkt', n=5)
    s.tube([(-.23, .16, 0), (.23, .16, 0)], .016, 'woodt', n=4); [s.tube([(q * .235, .16, -.22), (q * .235, .16, .20)], .016, 'woodt', n=4) for q in (-1, 1)]


@prop(R, 96)
def TeachersDesk(s):
    """What a professor stands behind: a bow-fronted desk on lion's feet with a beast's face carved on it, 1.3 wide, 1.2 high, a globe, books and a candle on it. The class is at -Z."""
    kit(s); s.rings([[(.62 * a * w, y, -.34 * b * w if b < 0 else -(.34 + bulge * (1 - a * a)) * b * w) for a, b in ((-1, -1), (1, -1), (1, .7), (.6, 1), (0, 1), (-.6, 1), (-1, .7))] for y, w, bulge in ((.12, 1.0, .10), (.18, 1.06, .10), (.24, .98, .10), (.98, .94, .10), (1.04, 1.02, .10), (1.12, 1.10, .10), (1.17, 1.10, .10))], 'darky', crease=22)
    for q in (-1, 1):
        for z in (-.28, .28):
            paw(s, (q * .52, 0, z), .08, 'brass', 0 if z > 0 else 180)
    with s.at((0, .62, -.41)):
        s.blob((0, 0, 0), (.17, .19, .09), 'gold', n=9, k=5); s.blob((0, -.07, -.09), (.07, .055, .06), 'gold', n=7, k=4)
        for q in (-1, 1):
            s.blob((q * .07, .04, -.075), (.028, .02, .02), 'ink', n=5, k=3); s.spike((q * .11, .13, -.02), (q * .25, .27, -.03), .05, 'gold', n=5, steps=3, curl=(q * .07, -.02, 0))
        for k in range(7):
            a = math.pi * (k / 6) + math.pi; s.spike((.13 * math.cos(a), .15 * math.sin(a), 0), (.25 * math.cos(a), .27 * math.sin(a), .01), .045, 'gold', n=4, steps=1)
    open_book(s, (0, 1.18, .02), .52, .36, (0, 180, 0), 'b4'); candle(s, (-.50, 1.17, .05), .22, .035, 'brass')
    for k, m in enumerate(('b2', 'b0', 'b5')):
        s.box((.47, 1.205 + .07 * k, .02), (.24, .068, .32), m, rot=(0, 12 - 17 * k, 0), bevel=.01)


# ------------------------------------------------------------------ books and boards
@prop(R, 256, n=2)
def BookcaseBig(s, i):
    """The Headmaster's bookcases: 4.8 wide, 5.8 tall to its horned crown, five shelves crammed full. Its back is z 0."""
    kit(s); W, H = 4.7, 5.6; quad(s, (-W / 2, 0, .03), (W / 2, 0, .03), (W / 2, H, .03), (-W / 2, H, .03), 'dark')
    for q in (-1, 1):
        s.rings([[(q * 2.36 + a * w, y, z) for a, z in ((-1, 0), (-1, d), (1, d), (1, 0))] for y, w, d in ((0, .16, .66), (.30, .15, .64), (.36, .10, .56), (5.0, .09, .56), (5.2, .15, .64), (5.6, .17, .68))], 'darky', closed=False, cap0=False, cap1=False, crease=20)
        for k in range(5):
            s.belt((q * 2.36, .9 + k * .95, .56), .12, .05, .06, .02, 'gold', n=7)
    ys = (.20, 1.24, 2.28, 3.32, 4.36)
    for k, y in enumerate(ys):
        s.box((0, y - .04, .29), (W - .18, .08, .56), 'dark', sag=-.03); shelf(s, -2.22, 2.22, y, .50, .36, .58, .86, 17 * i + k + 3)
    s.box((0, .08, .32), (W + .1, .16, .64), 'dark'); s.slab([(-2.55, 5.55), (2.55, 5.55), (2.62, 5.72), (1.9, 5.74), (1.2, 5.88), (.6, 5.80), (0, 6.10), (-.6, 5.80), (-1.2, 5.88), (-1.9, 5.74), (-2.62, 5.72)], .66, 'dark', c=(0, 0, .34)); s.tube([(-2.5, 5.52, .69), (2.5, 5.52, .69)], .035, 'gold', n=4)
    s.slab([(.16 * math.cos(a) * (1 if k % 2 else .5), .16 * math.sin(a) * (1 if k % 2 else .5)) for k, a in enumerate(np.linspace(0, TAU, 17)[:-1])], .06, 'gold', c=(0, 5.86, .69))


@prop(R, 128, n=2)
def BookShelf(s, i):
    """A tavern bookshelf, 1.4 wide and 2.6 tall, leaning a little, its top like a hat's brim. Its back is z 0."""
    kit(s); quad(s, (-.66, 0, .02), (.66, 0, .02), (.70, 2.5, .02), (-.70, 2.5, .02), 'dark')
    for q in (-1, 1):
        s.box((q * .67, 1.25, .21), (.07, 2.5, .42), 'darky', rot=(0, 0, -1.2 * q)); paw(s, (q * .62, 0, .34), .06, 'brass')
    for k in range(5):
        y = .16 + .47 * k; s.box((0, y - .025, .21), (1.30, .05, .40), 'dark', sag=-.02); shelf(s, -.61, .61, y, .37, .27, .27, .40, 31 * i + k + 90, .12)
    s.slab([(-.80, 2.48), (.80, 2.48), (.86, 2.60), (.45, 2.62), (0, 2.80), (-.45, 2.62), (-.86, 2.60)], .46, 'dark', c=(0, 0, .24)); s.blob((0, 2.66, .47), (.05, .05, .02), 'gold', n=6, k=3)


def tome(s, c, w, h, t, m, yaw=0.0):
    """A book lying down: boards that overhang the leaves, a round spine with two ribs (towards -x). w across, h along z, t thick; c is under its middle."""
    with s.at(c, (0, yaw, 0)):
        s.box((.006, t * .50, 0), (w * .94, t * .74, h * .94), 'page'); [s.box((.01, t * y, 0), (w, t * .13, h), m) for y in (.065, .935)]; x = -w / 2 + .012
        s.rings([[(x - d, y * t, z) for d, y in ((-.02, .0), (.018, .10), (.034, .50), (.018, .90), (-.02, 1.0))] for z in (-h / 2, h / 2)], m, crease=60); [s.tube([(x - .012, t * .08, z), (x - .040, t * .50, z), (x - .012, t * .92, z)], .011, 'gold', n=3) for z in (-h * .27, h * .27)]


@prop(R, 64, n=2)
def BookPile(s, i):
    """Books stacked by somebody in a hurry (1: with one left open on top): .55 m."""
    kit(s); r = np.random.default_rng(5 + i); y = 0; s.paint('page', 'plain', C(.94, .90, .78), brush=.3)
    for k in range(5):
        h = r.uniform(.07, .11); tome(s, (r.uniform(-.03, .03), y, r.uniform(-.03, .03)), .38 * r.uniform(.88, 1.06), .52 * r.uniform(.88, 1.04), h - .002, 'b%d' % ((k * 3 + i) % 7), r.uniform(-24, 24) + 180 * (k % 2)); y += h
    if i:
        open_book(s, (0, y, 0), .56, .40, (0, 30, 0), 'b4')
    else:
        candle(s, (.03, y, 0), .10, .035)


@prop(R, 64)
def OpenBook(s):
    """A book lying open, .6 x .4, its spine along z."""
    kit(s); s.paint('b1', 'cloth', C(.95, .95, .95), slot='Paint'); open_book(s, (0, 0, 0), .62, .42)


@prop(R, 64, ground=None)
def Tome(s):
    """A book flying: open like a bird's wings, pages riffling, a ribbon trailing. .9 across, centred."""
    kit(s); s.paint('b1', 'cloth', C(.95, .95, .95), slot='Paint', trims=((.1, .16, C(.9, .72, .3)), (.84, .90, C(.9, .72, .3))))
    for q in (-1, 1):
        s.sheet(lambda u, v, q=q: vec(q * u * .44, .10 * math.sin(u * 2.4) + .10 * u * u, (v - .5) * .52), 3, 1, .02, 'b1'); s.sheet(lambda u, v, q=q: vec(q * u * .41, .05 + .13 * math.sin(u * 2.3) + .08 * u, (v - .5) * .47), 3, 1, .06, 'page'); s.sheet(lambda u, v, q=q: vec(q * u * .30, .07 + .30 * u - .08 * u * u, (v - .5) * .46), 2, 1, .006, 'page')
    s.tube([(0, -.02, -.28), (0, -.02, .28)], .035, 'b1', n=5); s.sheet(lambda u, v: vec(.03 * (u - .5) * 2 + .04 * math.sin(v * 6), -.02 - .34 * v, -.27 - .05 * v), 1, 4, .008, 'red')


@prop(R, 128, behind=WALL)
def ChalkBoard(s):
    """A chalkboard 8 m wide in a carved frame, chalk drawings half rubbed out, a ledge with chalk and a duster under it. Centred, 2.9 tall, facing +Z."""
    kit(s); s.paint('slate', 'plain', C(.16, .28, .23), brush=.35); quad(s, (-3.9, -1.3, .05), (3.9, -1.3, .05), (3.9, 1.3, .05), (-3.9, 1.3, .05), 'slate')
    for a, b in (((-4.0, 1.38), (4.0, 1.38)), ((-4.0, -1.38), (4.0, -1.38)), ((-4.0, -1.45), (-4.0, 1.45)), ((4.0, -1.45), (4.0, 1.45))):
        beam(s, a, b, .22, .12, 'wood')
    for q in (-1, 1):
        for y in (-1.38, 1.38):
            s.blob((q * 4.0, y, .10), (.17, .17, .08), 'gold', n=8, k=4)
    s.slab([(-.9, 0), (-.45, .10), (-.2, .34), (0, .24), (.2, .34), (.45, .10), (.9, 0)], .12, 'wood', c=(0, 1.46, .07)); s.box((0, -1.52, .14), (8.0, .06, .24), 'wood', bevel=.01); s.box((2.4, -1.45, .16), (.34, .08, .13), 'b3', bevel=.01)
    for k, x in enumerate((-2.0, -1.8, .7, 1.0)):
        s.tube([(x, -1.475, .16), (x + .13, -1.475, .14 + .02 * (k % 2))], .018, 'white', n=5)

    def chalk(t, names):
        m = t.mat == names.index('slate'); x, y = t.P[:, 0], t.P[:, 1]; L = np.zeros(len(x), bool)
        for cx, cy, q in ((-2.5, .2, .85), (2.6, .1, .75)):
            d = np.hypot(x - cx, y - cy); L |= np.abs(d - q) < .035; L |= np.abs(d - q * .45) < .03; a = np.arctan2(y - cy, x - cx); L |= (d < q) & (np.abs(np.sin(a * 3)) * d < .035)
        for k in range(5):
            yy = .85 - .36 * k; L |= (np.abs(x) < 1.25 - .28 * (k % 3)) & (np.abs(y - yy - .06 * np.sign(np.sin(x * 21 + k * 2)) * (np.sin(x * 13 + k) > -.3)) < .035) & (np.sin(x * 9 + k * 1.7) > -.75)
        t.rgb[m & L] = C(.80, .86, .80)
    s.decal(chalk)


# ------------------------------------------------------------------ the Headmaster's office
@prop(R, 128)
def HeadDesk(s):
    """The Headmaster's desk: 3.4 x 1.4, its top at 1.02, held up by two crouching beasts; he sits at -Z. Papers, sealed letters, ink and quill, tea,
    a candle, an hourglass, books, a stand of claws at (-1.15, 1.12, -.15) for the orb."""
    kit(s); s.paint('top', 'wood', C(.40, .24, .15), grain='x', planks=3); s.paint('baize', 'cloth', C(.18, .36, .30), brush=.3)
    s.rings([[(1.72 * a * w, y, .70 * b * w) for a, b in ((-1, -1), (-.4, -.88), (.4, -.88), (1, -1), (1, 1), (.5, 1.08), (-.5, 1.08), (-1, 1))] for y, w in ((.88, .95), (.92, 1.01), (.98, 1.02), (1.015, .99))], 'top', crease=25); s.box((0, 1.016, -.05), (1.9, .010, .82), 'baize'); s.tube([(-1.70, .90, .70), (0, .90, .77), (1.70, .90, .70)], .03, 'gold', n=4)
    for q in (-1, 1):       # beasts for legs: chests to the visitor, wings along the sides
        x = q * 1.24
        s.rings([[(x + a * w, y, z0 + (b * d)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d, z0 in ((0, .40, .58, -.02), (.12, .40, .58, -.02), (.18, .34, .52, -.02), (.80, .36, .54, -.02), (.90, .42, .60, 0))], 'darky', cap0=False, crease=20)
        s.blob((x, .44, .52), (.24, .34, .18), 'gold', n=9, k=5); s.blob((x, .74, .66), (.15, .15, .15), 'gold', n=8, k=5); s.blob((x, .70, .80), (.075, .06, .07), 'gold', n=7, k=4)
        for e in (-1, 1):
            s.blob((x + e * .06, .78, .785), (.022, .022, .015), 'ink', n=5, k=3); s.spike((x + e * .08, .85, .62), (x + e * .15, .98, .60), .045, 'gold', n=4, steps=1); s.tube([(x + e * .13, .34, .62), (x + e * .14, .10, .72)], [.07, .05], 'gold', n=6); paw(s, (x + e * .14, 0, .74), .075, 'gold')
        for d in range(3):
            y = .28 + d * .24; s.box((x, y, -.565), (.62, .19, .05), 'dark', bevel=.012); s.blob((x, y, -.61), .03, 'gold', n=6, k=4)
    s.slab([(-.86, .20), (.86, .20), (.86, .86), (-.86, .86)], .06, 'wood', c=(0, 0, .60)); s.slab([((.26 if k % 2 == 0 else .11) * math.sin(k * math.pi / 8), (.26 if k % 2 == 0 else .11) * math.cos(k * math.pi / 8)) for k in range(16)], .05, 'gold', c=(0, .54, .65))
    with s.at((-1.15, 1.02, -.15)):
        s.lathe([(.15, 0), (.13, .03), (.06, .05), (.05, .10)], 'brass', n=9)
        for k in range(3):
            a = k * TAU / 3; d = vec(math.sin(a), 0, math.cos(a)); s.tube(bend([d * .04 + [0, .08, 0], d * .15 + [0, .12, 0], d * .17 + [0, .26, 0]], 4), [.018, .018, .016, .012, .003], 'brass', n=4)
    for k in range(5):
        s.sheet(lambda u, v, k=k: vec((u - .5) * .40, .004 + .007 * k + .02 * (abs(2 * u - 1) ** 5) * (k == 4), (v - .5) * .54), 2, 1, .004, 'page') if False else s.box((.34 + .02 * k, 1.026 + .007 * k, .14), (.42, .005, .56), 'page', rot=(0, -9 + 7 * k, 0))
    for k in range(3):
        s.box((-.70, 1.03 + .014 * k, .42), (.30, .012, .20), 'page', rot=(0, 10 - 9 * k, 0))
    s.lathe([(.04, 0), (.035, .012), (0, .014)], 'red', n=7) if False else s.blob((-.70, 1.072, .42), (.038, .010, .038), 'red', n=7, k=3)
    open_book(s, (-.28, 1.022, .05), .60, .42, (0, 174, 0), 'b1')
    with s.at((.86, 1.02, .22)):
        s.lathe([(.07, 0), (.08, .05), (.035, .09), (.045, .11)], 'ink', n=8); s.tube(bend([(0, .08, 0), (.03, .30, -.02), (.14, .52, -.05)], 3), [.007, .010, .007, .002], 'white', n=3); s.slab([(0, 0), (.06, .10), (.07, .26), (0, .36), (-.03, .18)], .008, 'white', c=(.05, .20, -.03), rot=(0, 20, -22))
    with s.at((1.16, 1.02, .42)):
        s.lathe([(.05, 0), (.11, .015), (.11, .02), (.04, .012)], 'white', n=9); s.lathe([(.035, .015), (.06, .05), (.068, .10), (.06, .10), (.055, .085)], 'white', n=9, cap1='b3'); s.ringtube((.075, .06, 0), .025, .008, 'white', n=6, k=3)
    candle(s, (1.42, 1.02, -.35), .24, .035, 'brass')
    for k in range(4):
        s.box((1.32, 1.065 + .08 * k, .06), (.34, .076, .48), 'b%d' % ((k * 3 + 2) % 7), rot=(0, 11 * k - 14, 0), bevel=.01)
    with s.at((-1.48, 1.02, .34)):
        s.paint('sand', 'plain', C(.94, .80, .48)); [s.lathe([(.085, y), (.095, y + .012), (.085, y + .026)], 'brass', n=8) for y in (0, .33)]; s.lathe([(.06, .026), (.068, .08), (.012, .175), (.066, .28), (.06, .33)], 'white', n=8); s.lathe([(.069, .028), (.070, .06), (0, .11)], 'sand', n=8); [s.tube([(.08 * math.cos(a), .02, .08 * math.sin(a)), (.08 * math.cos(a), .34, .08 * math.sin(a))], .010, 'brass', n=4) for a in (.5, 2.6, 4.7)]


@prop(R, 96, behind=WALL)
def OfficeWindow(s):
    """The tall window between the bookcases: a pointed arch of leaded glass 3 m wide and 4.6 tall in a carved frame, a boxed seat with cushions under it. The floor is y 0."""
    kit(s); panes(s, 0, 1.55, 3.0, 4.5, .06, 6, 9, 'point', lead=.07)
    for q in (-1, 1):
        beam(s, (q * 1.60, .6), (q * 1.60, 4.4), .24, .22, 'wood'); beam(s, (q * 1.60, 4.3), (q * .98, 5.50), .24, .22, 'wood'); beam(s, (q * 1.02, 5.42), (0, 6.16), .24, .22, 'wood'); s.blob((q * 1.60, 4.36, .16), (.19, .19, .12), 'gold', n=8, k=4)
        s.tube([(q * .75, 1.55, .09), (q * .75, 4.9, .09)], .045, 'darkt', n=4); s.blob((q * 1.12, .98, .34), (.30, .26, .13), 'b5' if q < 0 else 'b6', n=9, k=5, power=3.2, rot=(-14, -18 * q, 12 * q))
    s.tube([(0, 1.55, .09), (0, 5.9, .09)], .05, 'darkt', n=4); [s.tube([(-1.5, y, .09), (1.5, y, .09)], .04, 'darkt', n=4) for y in (2.9, 4.2)]
    s.slab([(.22 * math.cos(a), .22 * math.sin(a)) for a in np.linspace(0, TAU, 13)[:-1]], .12, 'gold', c=(0, 5.02, .10)); s.gem((0, 5.02, .19), .13, .30, 'crystal', n=6)
    s.rings([[(1.66 * a * w, y, .02 + d * b) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, w, d in ((0, 1.02, .95), (.10, 1.02, .95), (.14, .97, .88), (.50, .97, .88), (.60, 1.03, .98))], 'dark', crease=20); s.rings([s.ring((0, y, .48), w * 1.58, w * .42, 14, power=6) for y, w in ((.58, .97), (.66, 1.0), (.74, .97), (.76, .6))], 'pad', crease=45); [s.slab([(-.30, -.14), (.30, -.14), (.30, .14), (-.30, .14)], .03, 'wood', c=(x, .32, .925)) for x in (-1.0, 0, 1.0)]


@prop(R, 64, ground=None)
def Crest(s):
    """A school's shield: .8 x 1.0, gold-rimmed, a boss of its own colour, a ribbon under it. Centred, back at z 0."""
    kit(s); O = [(-.36, .36), (-.16, .42), (0, .50), (.16, .42), (.36, .36), (.38, .02), (.24, -.30), (0, -.50), (-.24, -.30), (-.38, .02)]; s.slab(O, .06, 'gold', c=(0, 0, .03)); s.slab([(x * .82, y * .82) for x, y in O], .06, 'paint', c=(0, 0, .055), bulge=.03)
    s.slab([((.19 if k % 2 == 0 else .08) * math.sin(k * math.pi / 6), (.19 if k % 2 == 0 else .08) * math.cos(k * math.pi / 6)) for k in range(12)], .05, 'gold', c=(0, .02, .11)); s.sheet(lambda u, v: vec((u - .5) * .78, -.42 - .13 * (1 - (2 * u - 1) ** 2) - .10 * v, .10 + .02 * math.sin(u * 9)), 6, 1, .02, 'white')


@prop(R, 64)
def LibraryLadder(s):
    """Leans on the right-hand bookcase: 5 m, crooked rails, one rung mended with rope. Climbs towards -Z."""
    kit(s); s.paint('rope', 'rope', C(.74, .58, .36))
    with s.at((0, 0, 0), (-10.5, 0, 0)):
        for q in (-1, 1):
            s.tube(bend([(q * .34, 0, 0), (q * .30, 1.8, 0), (q * .31, 3.4, 0), (q * .24, 5.0, 0)], 5), [.045, .042, .040, .038, .036, .034], 'darkt', n=5); s.blob((q * .24, 5.02, 0), .05, 'gold', n=6, k=4)
        for k in range(12):
            y = .30 + .40 * k; w = .32 - .013 * k * .5; s.tube([(-w, y + .015 * math.sin(k * 5), 0), (w, y - .015 * math.sin(k * 3), 0)], .028, 'woodt', n=5)
        for q in (-1, 1):
            s.belt((q * .30, 1.90, 0), .06, .06, .12, .015, 'rope', n=7)


@prop(R, 128)
def Hearth(s):
    """The office fireplace: 3.5 wide, two stone owls for jambs, a mantel at 2.62 with a clock, candles, keepsakes; the fire burns 1.4 wide at z .5. Its back is z 0."""
    kit(s); s.step = 99
    for q in (-1, 1):
        x = q * 1.30
        s.rings([[(x + a * w, y, z) for a, z in ((-1, 0), (-1, d), (1, d), (1, 0))] for y, w, d in ((0, .36, .86), (.22, .36, .86), (.28, .29, .74), (2.0, .27, .72), (2.10, .36, .86), (2.5, .38, .90))], 'stone', closed=False, cap0=False, cap1=False, crease=20)
        s.blob((x, .92, .72), (.24, .46, .22), 'stone', n=9, k=5); s.blob((x, 1.52, .78), (.24, .22, .20), 'stone', n=9, k=5)
        for e in (-1, 1):
            s.blob((x + e * .09, 1.56, .93), (.075, .075, .04), 'gold', n=8, k=3); s.blob((x + e * .09, 1.56, .965), (.03, .03, .02), 'ink', n=5, k=3); s.spike((x + e * .14, 1.68, .78), (x + e * .22, 1.90, .76), .06, 'stone', n=4, steps=1); s.slab([(0, .32), (e * .10, .30), (e * .12, -.10), (e * .03, -.36)], .07, 'stone', c=(x + e * .20, .94, .82), rot=(0, e * 28, 0)); s.spike((x + e * .08, .50, .82), (x + e * .09, .42, .98), .05, 'gold', n=4, steps=1)
        s.spike((x, 1.50, .95), (x, 1.40, 1.02), .035, 'gold', n=4, steps=1)
    s.paint('soot', 'plain', C(.10, .08, .09), brush=.5); quad(s, (-1.0, 0, .04), (1.0, 0, .04), (1.0, 2.2, .04), (-1.0, 2.2, .04), 'soot'); [quad(s, (q * 1.02, 0, .04), (q * 1.02, 2.2, .04), (q * 1.02, 2.2, .74), (q * 1.02, 0, .74), 'soot') for q in (-1, 1)]
    s.slab([(-1.05, 2.5), (1.05, 2.5), (1.05, 1.62), (.80, 1.96), (.42, 2.14), (0, 2.20), (-.42, 2.14), (-.80, 1.96), (-1.05, 1.62)], .78, 'stone', c=(0, 0, .39)); s.slab([(-.16, .26), (.16, .26), (.10, -.12), (-.10, -.12)], .12, 'stone', c=(0, 2.26, .82)); s.gem((0, 2.36, .90), .08, .24, 'crystal', n=6)
    s.rings([[(1.78 * a * w, y, d * b) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, w, d in ((2.48, .98, .94), (2.54, 1.02, 1.04), (2.62, 1.0, 1.0))], 'dark', crease=20); s.box((0, .05, .80), (3.4, .10, 1.5), 'stone', bevel=.02)
    for z in (.34, .52, .70):
        s.tube(bend([(-.62, .32, z), (-.5, .24, z), (.5, .24, z), (.62, .32, z)], 5), .025, 'iron', n=4)
    for x in (-.5, .5):
        s.tube([(x, .24, .34), (x, .24, .80), (x, .46, .84)], .03, 'iron', n=5); s.blob((x, .50, .85), .05, 'brass', n=6, k=4); s.tube([(x, .24, .74), (x, .08, .80)], .025, 'iron', n=4)
    with s.at((0, 2.62, .50)):          # the clock: a round face in a pair of folded wings
        s.slab([(-.34, 0), (.34, 0), (.30, .14), (.40, .50), (.16, .44), (0, .72), (-.16, .44), (-.40, .50), (-.30, .14)], .20, 'darky', c=(0, 0, 0)); s.lathe([(.19, 0), (.21, .03), (.17, .035)], 'gold', n=12, cap1='page') if False else None
        s.rings([[(q * math.cos(a), .30 + q * math.sin(a), z) for a in np.linspace(0, TAU, 13)[:-1]] for z, q in ((.09, .20), (.13, .21), (.14, .17), (.125, .165))], 'gold', cap0=False, cap1='page', crease=25); s.box((.02, .34, .13), (.018, .11, .008), 'ink', rot=(0, 0, -20)); s.box((-.04, .32, .13), (.018, .10, .008), 'ink', rot=(0, 0, 65))
    for x in (-1.2, 1.2):
        candle(s, (x, 2.62, .50), .36, .035, 'brass')
    with s.at((1.50, 2.62, .46)):
        s.lathe([(.07, 0), (.12, .10), (.10, .22), (.045, .30), (.07, .36)], 'b1', n=9)
        for k in range(3):
            a = k * 2.1; s.tube([(0, .3, 0), (.10 * math.cos(a), .60, .06 * math.sin(a)), (.20 * math.cos(a), .78, .10 * math.sin(a))], [.010, .008, .004], 'b2', n=3); s.blob((.20 * math.cos(a), .80, .10 * math.sin(a)), (.05, .04, .05), 'red', n=6, k=3)
    for x, w, h, m in ((-.72, .34, .28, 'b6'), (.74, .26, .32, 'b3')):
        with s.at((x, 2.62 + h / 2, .44), (-9, 6 if x < 0 else -8, 0)):
            s.box((0, 0, 0), (w, h, .04), 'gold', bevel=.01); s.box((0, 0, .022), (w * .76, h * .74, .012), m); s.blob((0, -.02, .03), (w * .18, h * .22, .01), 'fur', n=6, k=3)


@prop(R, 48)
def HearthHood(s):
    """The chimney breast over a hearth, a metre of it (stretched to the ceiling): 3 m wide at the foot, drawing in. Its back is z 0."""
    kit(s); s.rings([[(1.5 * a * w, y, .62 * b * d) for a, b in ((-1, 0), (-1, .8), (-.8, 1), (.8, 1), (1, .8), (1, 0))] for y, w, d in ((0, 1.0, 1.0), (.10, 1.0, 1.0), (.14, .90, .88), (.55, .74, .80), (.92, .70, .78), (.94, .78, .90), (1.0, .78, .90))], 'tstone', closed=False, cap0=False, cap1=False, crease=20)


@prop(R, 128, ground=None)
def Portrait(s):
    """The first Headmaster over the mantel: an old badger in a starry robe and a tall bent hat, in a gilded frame. 1.6 x 2.2, centred, its back z 0."""
    kit(s); s.paint('ground', 'plain', C(.16, .27, .25), brush=.5); s.paint('robe', 'cloth', C(.31, .22, .55), motif='stars', motif_size=.16); s.paint('badger', 'fur', C(.30, .30, .34), color2=C(.20, .20, .24)); s.paint('stripe', 'fur', C(.94, .93, .90), color2=C(.82, .82, .84))
    quad(s, (-.62, -.88, .03), (.62, -.88, .03), (.62, .88, .03), (-.62, .88, .03), 'ground')
    for a, b in (((-.72, -.94), (.72, -.94)), ((-.72, .94), (.72, .94)), ((-.70, -1.0), (-.70, 1.0)), ((.70, -1.0), (.70, 1.0))):
        beam(s, a, b, .19, .12, 'gold')
    for q in (-1, 1):
        for e in (-1, 1):
            s.blob((q * .72, e * .96, .08), (.15, .15, .08), 'gold', n=8, k=4); s.spike((q * .78, e * 1.0, .06), (q * .92, e * 1.14, .06), .06, 'gold', n=4, steps=2, curl=(q * .02, -e * .04, 0))
    s.slab([(-.34, 0), (-.10, .12), (0, .26), (.10, .12), (.34, 0)], .08, 'gold', c=(0, 1.00, .06))
    with s.at((0, 0, .06), scale=(1, 1, .22) if False else 1.0):
        s.rings([s.ring((0, y, 0), w, .05, 12) for y, w in ((-.86, .52), (-.50, .46), (-.24, .34), (-.10, .14))], 'robe', crease=50); s.blob((0, .10, .02), (.23, .24, .07), 'badger', n=10, k=6); s.blob((0, .08, .055), (.075, .23, .04), 'stripe', n=8, k=5)
        for q in (-1, 1):
            s.blob((q * .17, .06, .045), (.06, .20, .035), 'stripe', n=7, k=5); s.blob((q * .19, .29, .01), (.06, .06, .03), 'stripe', n=6, k=4); s.blob((q * .095, .12, .085), (.022, .022, .012), 'ink', n=5, k=3); s.tube([(q * .03, -.02, .09), (q * .20, -.05, .07), (q * .30, .01, .05)], [.03, .02, .004], 'white', n=4)
        s.blob((0, -.01, .095), (.042, .032, .02), 'ink', n=6, k=3); s.tube(bend([(0, -.06, .07), (.02, -.34, .07), (-.03, -.62, .06)], 4), [.10, .12, .09, .05, .004], 'white', n=6, flat=(1, .35))
        s.rings([s.ring((x, y, .02), w, .05, 10) for x, y, w in ((0, .28, .36), (0, .31, .37), (0, .33, .21), (.04, .52, .15), (.12, .70, .08), (.24, .78, .01))], 'robe', crease=40); s.belt((0, .355, .02), .205, .05, .05, .01, 'gold', n=10)


@prop(R, 64)
def FireIrons(s):
    """Poker, tongs, brush and shovel on a twisted stand: 1.05 m."""
    kit(s); s.lathe([(.16, 0), (.15, .03), (.05, .06), (.03, .10)], 'iron', n=9); s.tube([(0, .05, 0), (0, .92, 0)], .018, 'iron', n=5); s.ringtube((0, .98, 0), .055, .012, 'brass', n=8, k=4); s.ringtube((0, .82, 0), .12, .010, 'iron', n=10, k=3, rot=(90, 0, 0))
    for k in range(4):
        a = k * TAU / 4; d = vec(math.sin(a), 0, math.cos(a)) * .13; s.tube([d + [0, .16, 0], d * .95 + [0, .92, 0]], .011, 'brass', n=4); s.blob(d * .95 + [0, .95, 0], .026, 'brass', n=5, k=3)
        if k == 0:
            s.slab([(-.05, 0), (.05, 0), (.06, .14), (-.06, .14)], .02, 'iron', c=d + [0, .08, 0])
        elif k == 1:
            s.lathe([(.03, .07), (.045, .12), (.02, .20)], 'fur', n=6) if False else s.tube([d + [0, .07, 0], d + [0, .20, 0]], [.045, .022], 'fur', n=6)
        elif k == 2:
            s.spike(d + [0, .18, 0], d * 1.5 + [0, .10, 0], .014, 'iron', n=4, steps=1)


@prop(R, 64)
def FireLogs(s):
    """Split logs stacked for the fire: .75 m wide, .62 high, their ends to +Z."""
    kit(s); s.paint('bark', 'wood', C(.40, .27, .18), grain='z'); s.paint('cut', 'wood', C(.82, .62, .40), grain='x'); r = np.random.default_rng(2)
    for row, n in enumerate((3, 2, 1)):
        for k in range(n):
            q = r.uniform(.11, .13)
            with s.at(((k - (n - 1) / 2) * .25, .12 + row * .20, r.uniform(-.03, .03)), (90, 0, r.uniform(0, 90))):
                s.rings([s.ring((0, y, 0), q, q, 7, shape=lambda a, p: p * (1 + .08 * math.sin(a * 3))) for y in (-.36, .36)], 'bark', cap0='cut', cap1='cut', crease=30)


@prop(R, 128)
def PotionCabinet(s):
    """A cabinet of potions with a crooked gable and an eye in it: 1.8 wide, 2.9 tall, open shelves over a cupboard. Its back is z 0."""
    kit(s); cols = dict(p0=C(.96, .30, .36), p1=C(.36, .80, .98), p2=C(.52, .95, .42), p3=C(1, .80, .28), p4=C(.80, .46, 1), p5=C(1, .55, .80)); [s.paint(k, 'glow', c, hot=lt(c, .6)) for k, c in cols.items()]; r = np.random.default_rng(8)
    quad(s, (-.84, 0, .02), (.84, 0, .02), (.84, 2.5, .02), (-.84, 2.5, .02), 'dark')
    s.rings([[(.88 * a * w, y, .56 * b * w) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, w in ((.05, 1.04), (.12, 1.04), (.16, .98), (.60, .98), (.66, 1.05), (.70, 1.05))], 'darky', cap0=False, crease=20)
    for q in (-1, 1):
        s.slab([(q * .03, .20), (q * .74, .20), (q * .74, .56), (q * .40, .60), (q * .03, .56)], .05, 'wood', c=(0, 0, .555)); s.blob((q * .11, .40, .60), .028, 'gold', n=6, k=4); s.box((q * .86, 1.58, .27), (.08, 1.84, .50), 'darky', rot=(0, 0, -1.0 * q)); [paw(s, (q * .74, 0, z), .06, 'brass') for z in (.48,)]
    s.slab([(-1.0, 2.46), (1.0, 2.46), (1.04, 2.58), (.55, 2.62), (.10, 2.98), (-.10, 2.98), (-.55, 2.62), (-1.04, 2.58)], .60, 'darky', c=(0, 0, .30)); s.blob((0, 2.70, .60), (.13, .10, .05), 'white', n=9, k=4); s.blob((0, 2.70, .64), (.055, .055, .03), 'p2', n=7, k=3); s.blob((0, 2.70, .665), (.015, .045, .01), 'ink', n=5, k=3)
    for y in (.70, 1.24, 1.82):
        if y > .8:
            s.box((0, y - .025, .27), (1.64, .05, .46), 'dark', sag=-.02)
        x = -.72
        while x < .66:
            m = 'p%d' % r.integers(0, 6); k = r.integers(0, 4); w = r.uniform(.055, .085); h = r.uniform(.22, .38); z = r.uniform(.22, .36)
            with s.at((x + w, y, z), (0, 0, r.uniform(-4, 4))):
                if k == 0:
                    s.lathe([(w * .6, 0), (w, .03), (w, h * .5), (w * .35, h * .72), (w * .35, h * .92)], m, n=7, cap1='wood'); s.lathe([(w * .4, h * .92), (w * .4, h)], 'wood', n=5)
                elif k == 1:
                    s.blob((0, w * 1.15, 0), w * 1.2, m, n=8, k=5); s.tube([(0, w * 2.1, 0), (0, w * 3.2, 0)], w * .32, m, n=5); s.tube([(0, w * 3.2, 0), (0, w * 3.7, 0)], w * .38, 'wood', n=5)
                elif k == 2:
                    s.lathe([(w * 1.1, 0), (w * 1.1, .02), (w * .3, h * .66), (w * .3, h * .85), (w * .45, h * .87)], m, n=6, cap1='wood')
                else:
                    s.tube(bend([(0, 0, 0), (0, h * .4, 0), (w * .5, h * .7, 0), (0, h, 0)], 4), [w * .95, w * .9, w * .5, w * .32, w * .36], m, n=6, cap1='wood')
            x += 2 * w + r.uniform(.03, .08)
    for y in (.72, 2.44):
        s.tube([(-.82, y, .53), (.82, y, .53)], .02, 'gold', n=4)


@prop(R, 64)
def OrreryStand(s):
    """The orrery's table and stand: three storks hold up a top 1.1 across at .86; on it a brass base, post and a ring of signs at 1.31. Its sun burns at 1.46."""
    kit(s); s.paint('sun', 'glow', C(1, .74, .24), hot=C(1, .96, .7)); s.rings([s.ring((0, y, 0), w, w, 14, shape=lambda a, p: p * (1 + .03 * math.cos(7 * a))) for y, w in ((.78, .48), (.80, .55), (.85, .56), (.86, .53))], 'wood', crease=30); s.lathe([(.20, .79), (.08, .70), (.07, .40), (.12, .30), (.06, .22)], 'darkt', n=8)
    for k in range(3):
        a = k * TAU / 3 + .4; d = vec(math.sin(a), 0, math.cos(a)); leg(s, d * .06 + [0, .36, 0], d * .40, .035); s.tube(bend([d * .10 + [0, .44, 0], d * .30 + [0, .56, 0], d * .24 + [0, .78, 0]], 4), [.02, .026, .022, .018, .016], 'brass', n=4)
    s.lathe([(.18, .86), (.17, .90), (.05, .94), (.02, 1.0), (.018, 1.34)], 'brass', n=9); s.blob((0, 1.46, 0), .10, 'sun', n=8, k=5)
    for k in range(8):
        a = k * TAU / 8; d = vec(math.cos(a), 0, math.sin(a)); s.spike(d * .09 + [0, 1.46, 0], d * .17 + [0, 1.46, 0], .022, 'gold', n=4, steps=1); s.blob(d * .43 + [0, 1.335, 0], .022, 'gold', n=5, k=3)
    s.ringtube((0, 1.31, 0), .43, .012, 'brass', n=18, k=4, rot=(90, 0, 0)); [s.tube([(0, 1.31, 0), (.43 * math.cos(a), 1.31, .43 * math.sin(a))], .008, 'brass', n=3) for a in (.3, 2.4, 4.5)]


@prop(R, 32, n=3, ground=None)
def OrreryArm(s, i):
    """A world on its arm (+Z): .2, .3 and .4 m out. 0 a sea with a moon, 1 a ringed one, 2 a green one with a forest."""
    kit(s); s.fine = .2; L = (.20, .30, .40)[i]; r = (.032, .040, .046)[i]; s.paint('w', 'plain', (C(.34, .56, .92), C(.90, .50, .32), C(.50, .80, .42))[i], brush=.7); s.tube([(0, 0, 0), (0, 0, L * .7), (0, .02, L), (0, .08, L)], .007, 'brass', n=4); s.blob((0, .08 + r, L), r, 'w', n=8, k=5); s.blob((0, 0, 0), .018, 'brass', n=5, k=3)
    if i == 0:
        s.blob((.055, .13, L), .012, 'white', n=5, k=3)
    elif i == 1:
        s.ringtube((0, .08 + r, L), r * 1.55, .005, 'gold', n=12, k=3, rot=(68, 14, 0))
    else:
        [s.spike((r * .8 * math.cos(a), .08 + r + .02, L + r * .8 * math.sin(a)), (r * 1.4 * math.cos(a), .08 + r + .05, L + r * 1.4 * math.sin(a)), .013, 'b2', n=4, steps=1) for a in (0, 1.5, 3.1, 4.4)]


@prop(R, 128, ground=None)
def StarChart(s):
    """A sky map on a rod: 2.3 x 1.6, curling at the foot, beasts drawn among its stars. Centred, its back z 0."""
    kit(s); s.paint('sky', 'cloth', C(.13, .17, .38), motif='stars', motif_size=.17, folds=0); s.sheet(lambda u, v: vec((u - .5) * 2.2, .76 - 1.54 * v, .04 + .05 * max(0, v - .85) * 6 * (v - .85) * 6 + .012 * math.sin(u * 8)), 4, 6, .012, 'sky')
    for y in (.80, -.80):
        s.tube([(-1.18, y, .05), (1.18, y, .05)], .035, 'darkt', n=6); [s.blob((q * 1.20, y, .05), (.05, .06, .06), 'gold', n=6, k=4) for q in (-1, 1)]

    def lines(t, names):
        m = t.mat == names.index('sky'); x, y = t.P[:, 0], t.P[:, 1]; L = np.zeros(len(x), bool)
        for pts in ([(-.95, .3), (-.7, .5), (-.4, .42), (-.2, .15), (-.45, -.1), (-.8, 0), (-.95, .3)], [(.1, -.5), (.35, -.2), (.7, -.25), (.95, .1), (.6, .4), (.35, -.2)], [(.2, .55), (.5, .62), (.85, .5)]):
            for (ax, ay), (bx, by) in zip(pts[:-1], pts[1:]):
                dx, dy = bx - ax, by - ay; u = np.clip(((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy), 0, 1); L |= np.hypot(x - ax - u * dx, y - ay - u * dy) < .012; L |= np.abs(x - ax) + np.abs(y - ay) < .05
        d = np.hypot(x, y); L |= np.abs(d - .70) < .008; t.rgb[m & L] = C(.95, .82, .46)
    s.decal(lines)


@prop(R, 96)
def TallClock(s):
    """A grandfather clock like a thin old man in a hat: 3.3 m, its face at 2.45, a dark window for the pendulum to swing in (its pivot 1.9 up, .30 out). Its back is z 0."""
    kit(s); Q = [(-1, 0), (1, 0), (1, .8), (.75, 1), (-.75, 1), (-1, .8)]; s.rings([[(a * w, y, .02 + b * d) for a, b in Q] for y, w, d in ((0, .44, .56), (.14, .44, .56), (.20, .39, .50), (.52, .38, .49), (.62, .42, .53), (.72, .32, .42), (1.9, .29, .40), (2.02, .39, .52), (2.10, .42, .55), (2.80, .40, .54), (2.90, .46, .60), (2.96, .46, .60))], 'darky', crease=22)
    s.rings([s.ring((x, y, .28), w, w * .72, 8) for x, y, w in ((0, 2.95, .40), (0, 3.02, .36), (.02, 3.14, .20), (.06, 3.26, .10), (.14, 3.34, .01))], 'dark', crease=30); s.blob((.14, 3.35, .28), .045, 'gold', n=6, k=4); quad(s, (-.20, .90, .425), (.20, .90, .425), (.20, 1.86, .425), (-.20, 1.86, .425), 'ink')
    for a, b in (((-.22, .88), (-.22, 1.88)), ((.22, .88), (.22, 1.88)), ((-.24, .88), (.24, .88)), ((-.24, 1.88), (.24, 1.88))):
        beam(s, a, b, .05, .03, 'gold', z=.42)
    s.rings([[(q * math.cos(a), 2.45 + q * math.sin(a), z) for a in np.linspace(0, TAU, 17)[:-1]] for z, q in ((.55, .30), (.60, .31), (.61, .26), (.59, .255))], 'gold', cap0=False, cap1='page', crease=25)
    for k in range(12):
        a = k * TAU / 12; s.box((.21 * math.sin(a), 2.45 + .21 * math.cos(a), .595), (.018, .05, .008), 'ink', rot=(0, 0, -30 * k))
    s.box((.05, 2.49, .600), (.022, .14, .008), 'ink', rot=(0, 0, -50)); s.box((-.03, 2.53, .604), (.016, .20, .008), 'ink', rot=(0, 0, 18)); s.blob((0, 2.45, .605), .02, 'gold', n=6, k=3)
    for q in (-1, 1):
        s.blob((q * .30, 2.18, .57), (.05, .05, .03), 'gold', n=6, k=3); paw(s, (q * .34, 0, .52), .06, 'brass')


@prop(R, 32, ground=None)
def ClockPendulum(s):
    """The pendulum: its pivot at the origin, a sun's face for a bob .85 down."""
    kit(s); s.tube([(0, 0, 0), (0, -.75, 0)], .011, 'brass', n=4); s.rings([[(q * math.cos(a), -.85 + q * math.sin(a), z) for a in np.linspace(0, TAU, 13)[:-1]] for z, q in ((-.012, .08), (0, .095), (.014, .08), (.022, .02))], 'gold', crease=30); [s.spike((.08 * math.cos(a), -.85 + .08 * math.sin(a), 0), (.135 * math.cos(a), -.85 + .135 * math.sin(a), 0), .02, 'gold', n=4, steps=1) for a in np.linspace(0, TAU, 9)[:-1]]


@prop(R, 64)
def CoatStand(s):
    """A bare little tree of a coat stand with a cloak over one branch and a bent hat on top: 2.7 m."""
    kit(s); s.paint('hat', 'cloth', C(.27, .22, .50), motif='stars', motif_size=.12)
    for k in range(4):
        a = k * TAU / 4; d = vec(math.sin(a), 0, math.cos(a)); s.tube(bend([[0, .34, 0], d * .14 + [0, .20, 0], d * .36 + [0, .02, 0]], 4), [.045, .04, .034, .03, .03], 'darkt', n=5)
        b = a + .7; e = vec(math.sin(b), 0, math.cos(b)); s.tube(bend([[0, 1.66 + .08 * k, 0], e * .16 + [0, 1.76 + .06 * k, 0], e * .24 + [0, 1.94 + .05 * k, 0]], 3), [.03, .026, .02, .012], 'darkt', n=5); s.blob(e * .24 + [0, 1.96 + .05 * k, 0], .026, 'brass', n=5, k=3)
    s.tube(bend([(0, .10, 0), (.03, .9, 0), (-.02, 1.6, .02), (0, 2.12, 0)], 5), [.055, .048, .044, .042, .038, .034], 'darkt', n=6)
    b = .7 + 2 * TAU / 4; e = vec(math.sin(b), 0, math.cos(b)); f = vec(e[2], 0, -e[0])
    s.rings([[e * (.20 + dz * math.cos(a) * w) + f * w * 1.0 * math.sin(a) * (1 + .16 * math.cos(a * 6)) + [0, y, 0] for a in np.linspace(0, TAU, 15)[:-1]] for y, w, dz in ((.42, .34, .55), (.80, .28, .55), (1.40, .20, .6), (1.80, .11, .8), (1.92, .05, 1))], 'cloth', cap0=False, crease=60); s.belt(e * .20 + [0, 1.82, 0], .13, .11, .07, .02, 'gold', n=9)
    s.rings([s.ring((x, y, 0), w, w, 12, tilt=None) for x, y, w in ((0, 2.10, .30), (0, 2.13, .32), (0, 2.16, .18), (.02, 2.36, .13), (.08, 2.54, .08), (.20, 2.64, .01))], 'hat', crease=35); s.belt((0, 2.19, 0), .182, .182, .05, .012, 'gold', n=10)


@prop(R, 64)
def OwlPerch(s):
    """The owl's perch: a turned pole on a foot, a cup of nuts, the bar at 1.6."""
    kit(s); s.lathe([(.26, 0), (.25, .05), (.10, .09), (.05, .16), (.04, .50), (.07, .58), (.04, .66), (.032, 1.56), (.05, 1.60)], 'darkt', n=8); s.tube(bend([(-.36, 1.64, 0), (-.18, 1.59, 0), (.18, 1.59, 0), (.36, 1.64, 0)], 5), .030, 'brass', n=6); [s.blob((q * .37, 1.65, 0), .045, 'gold', n=6, k=4) for q in (-1, 1)]; s.lathe([(.02, 1.36), (.07, 1.40), (.08, 1.45), (.07, 1.45)], 'brass', n=7) if False else None
    with s.at((.12, 1.30, 0)):
        s.lathe([(.02, 0), (.06, .03), (.07, .08), (.06, .08)], 'brass', n=7, cap1='b3'); s.tube([(-.10, .02, 0), (0, .01, 0)], .012, 'brass', n=4)


@prop(R, 64, ground=None)
def OwlBody(s):
    """The office owl from the neck down, facing -Z, its feet at the origin."""
    kit(s); s.paint('plume', 'scales', C(.56, .42, .30)); s.paint('chest', 'scales', C(.88, .78, .60)); s.blob((0, .22, .01), (.16, .24, .15), 'plume', n=10, k=6, rot=(8, 0, 0)); s.blob((0, .20, -.05), (.125, .19, .11), 'chest', n=9, k=5)
    for q in (-1, 1):
        s.slab([(0, .16), (.10, .12), (.13, -.04), (.10, -.20), (.05, -.28), (0, -.20), (-.04, -.04)], .05, 'plume', c=(q * .145, .24, .03), rot=(6, 90, 5 * q), bulge=.02)
        for t in (-1, 0, 1):
            s.spike((q * .06, .02, -.05), (q * .06 + t * .03, -.02, -.11), .016, 'gold', n=4, steps=1)
    for t in (-1, 0, 1):
        s.slab([(-.035, 0), (.035, 0), (.03, -.22), (0, -.25), (-.03, -.22)], .015, 'plume', c=(t * .045, .08, .13), rot=(28, 0, t * 8))


@prop(R, 64, ground=None)
def OwlHead(s):
    """The owl's head (it turns on its own): the neck at the origin, facing -Z."""
    kit(s); s.paint('plume', 'scales', C(.56, .42, .30)); s.paint('chest', 'plain', C(.90, .81, .64), brush=.5); s.paint('eye', 'glow', C(1, .68, .12), hot=C(1, .9, .45)); s.blob((0, .09, 0), (.155, .135, .14), 'plume', n=10, k=6)
    for q in (-1, 1):
        s.rings([[(q * .062 + w * math.cos(a), .10 + w * math.sin(a), z) for a in np.linspace(0, TAU, 12)[:-1]] for z, w in ((-.10, .078), (-.135, .070), (-.125, .046))], 'chest', cap0=False, cap1='eye', crease=40); s.blob((q * .060, .10, -.128), (.022, .024, .012), 'ink', n=6, k=3); s.spike((q * .08, .19, -.03), (q * .15, .32, -.01), .042, 'plume', n=5, steps=2, curl=(q * .02, 0, 0))
    s.spike((0, .085, -.13), (0, .03, -.165), .024, 'gold', n=5, steps=2, curl=(0, 0, -.012))


@prop(R, 64, ground=None)
def CatBody(s):
    """The office cat asleep: the curled body that breathes (its middle at the origin, on the floor), nose to -X."""
    kit(s); s.paint('cat', 'fur', C(.90, .57, .25), color2=C(.70, .40, .15)); s.paint('pale', 'fur', C(.98, .92, .82), color2=C(.90, .80, .66)); s.blob((.02, .13, 0), (.28, .15, .21), 'cat', n=11, k=6, rot=(0, 15, 0)); s.blob((.17, .12, -.06), (.14, .13, .13), 'cat', n=8, k=5); s.blob((-.14, .09, -.09), (.13, .09, .11), 'pale', n=8, k=4)


@prop(R, 64, ground=None)
def CatHead(s):
    """The cat's head on its paws and the tail curled round: placed at the cat's own origin."""
    kit(s); s.paint('cat', 'fur', C(.90, .57, .25), color2=C(.70, .40, .15)); s.paint('pale', 'fur', C(.98, .92, .82), color2=C(.90, .80, .66)); s.blob((-.27, .13, -.10), (.105, .092, .10), 'cat', n=9, k=5, rot=(0, 0, -12)); s.blob((-.355, .10, -.105), (.045, .038, .05), 'pale', n=7, k=4); s.blob((-.398, .112, -.105), (.012, .010, .014), 'red', n=5, k=3)
    for z in (-1, 1):
        s.slab([(-.04, 0), (.04, 0), (.012, .095)], .022, 'cat', c=(-.25, .195, -.10 + z * .062), rot=(0, 74, 0)); s.tube([(-.352, .145, -.10 + z * .028), (-.350, .138, -.10 + z * .05), (-.335, .147, -.10 + z * .07)], .006, 'ink', n=3); s.tube([(-.12, .05, -.10 + z * .06), (-.30, .035, -.10 + z * .06)], [.045, .036], 'pale', n=6)
    s.tube(bend([(.26, .06, .02), (.28, .05, -.16), (.08, .05, -.28), (-.14, .05, -.30)], 6), [.05, .05, .048, .046, .044, .042, .040], 'cat', n=6)


@prop(R, 32, ground=None)
def CatTail(s):
    """The tip of the cat's tail: its pivot at the origin, lying along -X, the end of it curled up."""
    kit(s); s.paint('pale', 'fur', C(.98, .92, .82), color2=C(.90, .80, .66)); s.tube(bend([(.05, 0, 0), (-.05, -.005, 0), (-.13, .01, .02), (-.19, .06, .05), (-.18, .12, .05), (-.14, .14, .04)], 8), [.036, .040, .043, .044, .043, .040, .034, .024, .004], 'pale', n=6)


@prop(R, 64)
def Trunk(s):
    """A travelling trunk with a domed lid and a face its straps make by accident: 1.3 x .75, .95 high."""
    kit(s); s.rings([[(.60 * a * w, y, .36 * b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.04, .96), (.60, 1.02), (.62, 1.06), (.68, 1.06))], 'leather', crease=20); s.rings([[(x, .68 + .28 * math.sin(a), .375 * math.cos(a)) for a in np.linspace(0, math.pi, 8)] for x in (-.63, -.60, .60, .63)], 'leather', closed=False, cap0=False, cap1=False, crease=35)
    for q in (-1, 1):
        s.mesh(np.array([(q * .63, .68 + .28 * math.sin(a), .375 * math.cos(a)) for a in np.linspace(0, math.pi, 8)]), [tuple(range(8))], 'leather', orient=False); s.tube([(q * .36, .06, .37), (q * .36, .66, .395)] + [(q * .36, .69 + .29 * math.sin(a), .39 * math.cos(a)) for a in np.linspace(.1, math.pi - .1, 6)] + [(q * .36, .66, -.395), (q * .36, .06, -.37)], .032, 'brass', n=4, flat=(1.4, .6)); s.blob((q * .36, .74, .40), (.05, .05, .02), 'gold', n=6, k=3)
        for z in (-1, 1):
            s.blob((q * .60, .07, z * .35), (.07, .08, .06), 'brass', n=6, k=3); s.blob((q * .62, .64, z * .37), (.06, .07, .05), 'brass', n=6, k=3)
        s.tube(bend([(q * .62, .46, .10), (q * .70, .36, .06), (q * .70, .36, -.06), (q * .62, .46, -.10)], 5), .02, 'leather', n=5)
    s.slab([(-.08, .10), (.08, .10), (.09, -.06), (0, -.12), (-.09, -.06)], .05, 'gold', c=(0, .64, .40)); s.blob((0, .62, .43), (.018, .03, .01), 'ink', n=5, k=3)


@prop(R, 64)
def ScrollBasket(s):
    """A basket of scrolls: .55 across, .95 to the tallest."""
    kit(s); s.paint('wicker', 'wicker', C(.72, .56, .32)); s.rings([s.ring((0, y, 0), w, w, 11) for y, w in ((0, .20), (.22, .29), (.44, .25), (.50, .29), (.50, .24), (.38, .22))], 'wicker', cap1='ink', crease=40); s.ringtube((0, .50, 0), .275, .025, 'wicker', n=12, k=4, rot=(90, 0, 0)); r = np.random.default_rng(3)
    for k in range(7):
        a = k * 2.4; d = vec(math.cos(a), 0, math.sin(a)) * .15 * math.sqrt(k / 6); t = d * r.uniform(1.3, 1.9) + [0, r.uniform(.72, .95), 0]; s.tube([d + [0, .30, 0], t], .042, 'page', n=7); s.tube([d * .9 + (t - d) * .55 + [0, .12, 0], d * .9 + (t - d) * .62 + [0, .12, 0]], .047, 'red', n=7) if k % 2 else None


@prop(R, 128)
def OfficeRug(s):
    """The office carpet, 7.6 x 6.4: midnight blue, bordered in gold, a compass star, tassels at both ends."""
    kit(s); s.paint('rug', 'cloth', C(.20, .18, .50), brush=.25); s.paint('edge', 'cloth', C(.76, .58, .24), brush=.25); s.box((0, .018, 0), (7.4, .036, 6.0), 'rug')

    def pattern(t, names):
        m = (t.mat == names.index('rug')) & (t.N[:, 1] > .5); x, z = t.P[:, 0], t.P[:, 2]; d = np.minimum(3.7 - np.abs(x), 3.0 - np.abs(z)); g = C(.80, .62, .26); r = np.hypot(x, z); a = np.arctan2(z, x)
        on = (d < .30) & ~((d > .10) & (d < .20) & (np.sin((x + z) * 7) > 0)); on |= np.abs(d - .55) < .035; on |= r < .42 + 1.2 * np.maximum(0, np.abs(np.cos(a * 4)) - .72) / .28 * np.where(np.abs(np.cos(a * 2)) > .7, 1, .55); on |= np.abs(r - 1.95) < .04; on |= (np.abs(r - 2.15) < .07) & (np.sin(a * 24) > .2)
        k = m & on; t.rgb[k] = t.rgb[k] * 0 + g * (.86 + .28 * (np.sin(x[k] * 40) * np.sin(z[k] * 40) > 0))[:, None] * .9; c = m & (r < .36); t.rgb[c] = C(.52, .42, .84)
    s.decal(pattern)
    for q in (-1, 1):
        for k in range(20):
            z = -2.85 + 5.7 * k / 19; s.spike((q * 3.68, .02, z), (q * 3.88, .012, z + .03 * (k % 3 - 1)), .05, 'edge', n=4, steps=1, flat=(1, .3))


@prop(R, 96, n=2)
def HearthRug(s, i):
    """0 a woven rug 1.8 x 2.8 with a zigzag; 1 a round one 5.2 across with a fringe."""
    kit(s); s.paint('rug', 'cloth', C(.60, .17, .16), brush=.25); s.paint('edge', 'cloth', C(.80, .62, .28), brush=.25)
    if i == 0:
        s.box((0, .018, 0), (1.8, .036, 2.6), 'rug')
    else:
        s.rings([s.ring((0, y, 0), w, w, 24) for y, w in ((0, 2.5), (.03, 2.48), (.032, .02))], 'rug', cap0=False)

    def pattern(t, names):
        m = (t.mat == names.index('rug')) & (t.N[:, 1] > .4); x, z = t.P[:, 0], t.P[:, 2]; g = C(.88, .70, .32); k2 = C(.26, .16, .30)
        if i == 0:
            u = np.abs(((x * 2.2) % 1) - .5) * .5; band = (np.abs(z) % .65); on = np.abs(band - .12 - u) < .045; on2 = np.abs(band - .30 - u) < .06; e = np.abs(x) > .80
        else:
            r = np.hypot(x, z); a = np.arctan2(z, x); on = (np.abs(r - 2.15) < .06) | (np.abs(r - 1.0 - .22 * np.abs(((a * 12 / TAU) % 1) - .5) * 4 * .5) < .07); on2 = np.abs(r - 1.65 - .10 * np.sin(a * 16)) < .10; e = r < .45
        t.rgb[m & on] = g * .92; t.rgb[m & on2] = k2; t.rgb[m & e] = g * .8
    s.decal(pattern)
    if i == 0:
        for q in (-1, 1):
            for k in range(9):
                x = -.80 + 1.6 * k / 8; s.spike((x, .02, q * 1.28), (x + .02 * (k % 3 - 1), .012, q * 1.44), .045, 'edge', n=4, steps=1, flat=(1, .3))
    else:
        for k in range(40):
            a = k * TAU / 40; s.spike((2.46 * math.cos(a), .016, 2.46 * math.sin(a)), (2.64 * math.cos(a + .02), .010, 2.64 * math.sin(a + .02)), .06, 'edge', n=4, steps=1, flat=(1, .25))


# ------------------------------------------------------------------ lights
@prop(R, 64, ground=None)
def Chandelier(s):
    """Eight candles on swans' necks round a brass urn: 2.1 across, the candles standing at y 0, the hook .62 up."""
    kit(s); s.lathe([(0, -.34), (.05, -.28), (.03, -.22), (.15, -.06), (.17, .04), (.08, .16), (.06, .30), (.10, .36), (.03, .44), (.02, .62)], 'brass', n=9)
    for k in range(8):
        a = k * TAU / 8; d = vec(math.sin(a), 0, math.cos(a)); s.tube(bend([d * .12 + [0, .02, 0], d * .45 + [0, -.24, 0], d * .82 + [0, -.18, 0], d * .95 + [0, -.03, 0]], 6), [.026, .024, .022, .02, .02, .018, .016], 'brass', n=5); s.tube(bend([d * .30 + [0, -.12, 0], d * .34 + [0, .10, 0], d * .20 + [0, .12, 0]], 3), .012, 'brass', n=3)
        candle(s, d * .95, .22, .034, 'brass')
    s.gem((0, -.42, 0), .06, .20, 'crystal', n=6)


@prop(R, 64, ground=None)
def ChandelierArc(s):
    """A tenth of the tavern's great ring of light: an arc of gilded antler 36 degrees round a circle of 9.2 m (its middle the origin), two candles on it, points and drops of glass."""
    kit(s); P = lambda a, r=9.2, y=0.0: vec(r * math.sin(a), y, r * math.cos(a)); A = np.radians(np.linspace(-18, 18, 9)); s.tube([P(a, 9.2, .05 * math.sin(k * 1.57)) for k, a in enumerate(A)], [.11, .10, .115, .10, .11, .10, .115, .10, .11], 'gold', n=6, power=2.6)
    for q in (-9, 9):
        a = math.radians(q); candle(s, P(a, 9.2, .10), .30, .055, 'gold')
        for e in (-1, 1):
            s.spike(P(a + e * .035, 9.2, .05), P(a + e * .09, 9.45, .52), .06, 'gold', n=5, steps=3, curl=(0, -.06, 0))
    for k in range(5):
        a = math.radians(-16 + 8 * k); s.tube([P(a, 9.2, -.06), P(a, 9.2, -.24)], .008, 'iron', n=3); s.gem(P(a, 9.2, -.36), .055, .22, 'crystal', n=5)


@prop(R, 32)
def Candlestick(s):
    """A candle in a dish, .22 tall."""
    kit(s); candle(s, (0, 0, 0), .24, .035, 'brass'); s.ringtube((.12, .05, 0), .035, .010, 'brass', n=7, k=3)


@prop(R, 32)
def FloatCandle(s):
    """A candle with no hand to hold it: .42 with its flame, wax hanging in drips."""
    kit(s); candle(s, (0, .06, 0), .24, .036); [s.spike((.03 * math.cos(a), .08, .03 * math.sin(a)), (.035 * math.cos(a), -.03 - .03 * k, .035 * math.sin(a)), .014, 'wax', n=4, steps=1) for k, a in enumerate((.3, 2.2, 4.4))]


@prop(R, 64, ground=None)
def HangLantern(s):
    """A lantern on a chain, a bat's wings for its cap: the hook at y 0, the light 1 m down, .5 across."""
    kit(s)
    for k in range(6):
        s.ringtube((0, -.06 - .10 * k, 0), .038, .012, 'iron', n=7, k=3, rot=(0, 90 * (k % 2), 0), sy=1.5)
    with s.at((0, -1.02, 0)):
        s.lathe([(.20, .24), (.24, .28), (.10, .36), (.05, .42)], 'iron', n=6, cap0='iron'); s.lathe([(.12, -.24), (.17, -.12), (.19, .12), (.17, .24)], 'glow', n=6); s.lathe([(0, -.42), (.05, -.36), (.16, -.28), (.15, -.23)], 'iron', n=6)
        for k in range(6):
            a = k * TAU / 6; d = vec(math.cos(a), 0, math.sin(a)); s.tube([d * .135 + [0, -.25, 0], d * .20 + [0, .12, 0], d * .20 + [0, .26, 0]], .014, 'iron', n=3)
            if k % 3 == 0:
                s.slab([(0, 0), (.10, .10), (.24, .10), (.20, .02), (.24, -.05), (.12, -.04)], .02, 'iron', c=d * .16 + [0, .30, 0], rot=(0, -math.degrees(a), 0))


@prop(R, 64)
def PostLantern(s):
    """A lantern post 3.3 m tall for beside a door: a mole of a base, a twisted stem, the light at 3.0."""
    kit(s); s.lathe([(.24, 0), (.24, .10), (.14, .18), (.10, .30), (.12, .40), (.075, .48)], 'darkt', n=8); s.rings([s.ring((.02 * math.sin(y * 3), y, 0), .075, .075, 6, phase=y * 1.2) for y in np.linspace(.45, 2.5, 8)], 'darkt', cap0=False, crease=20); s.lathe([(.06, 2.48), (.14, 2.56), (.16, 2.62), (.07, 2.66)], 'gold', n=8)
    with s.at((0, 2.98, 0)):
        s.lathe([(.17, .24), (.27, .27), (.14, .40), (.05, .52), (.02, .64), (0, .66)], 'gold', n=6, cap0='gold'); s.lathe([(.11, -.32), (.19, -.14), (.20, .12), (.17, .25)], 'glow', n=6)
        for k in range(6):
            a = k * TAU / 6; d = vec(math.cos(a), 0, math.sin(a)); s.tube([d * .12 + [0, -.32, 0], d * .205 + [0, -.10, 0], d * .20 + [0, .25, 0]], .014, 'darkt', n=3)


@prop(R, 64, ground=None)
def Sconce(s):
    """A clawed hand of brass holding up a glowing stone: on the wall z 0, the stone at (0, .12, .30)."""
    kit(s); s.slab([(-.07, -.24), (.07, -.24), (.10, .02), (0, .16), (-.10, .02)], .04, 'brass', c=(0, 0, .02)); s.tube(bend([(0, -.14, .03), (0, -.20, .20), (0, -.08, .30)], 4), [.035, .032, .03, .04, .05], 'brass', n=6)
    for k in range(4):
        a = k * TAU / 4 + .4; d = vec(math.sin(a), 0, math.cos(a)); s.tube(bend([vec(0, -.08, .30) + d * .03, vec(0, .0, .30) + d * .12, vec(0, .18, .30) + d * .09], 3), [.02, .022, .016, .004], 'brass', n=4)
    s.gem((0, .10, .30), .10, .34, 'crystal', n=6, low=.4)


@prop(R, 32, ground=None)
def ChainLink(s):
    """A metre of chain, hanging from y 0."""
    kit(s); [s.ringtube((0, -.0625 - .125 * k, 0), .042, .015, 'iron', n=7, k=3, rot=(0, 90 * (k % 2) + 8, 0), sy=1.75) for k in range(8)]


# ------------------------------------------------------------------ the tavern's own
@prop(R, 64)
def Mug(s):
    """A staved mug with a horn for a handle, foam slopping over: .2 tall (it's picked up)."""
    kit(s); s.paint('stave', 'wood', C(.62, .42, .25), grain='y', planks=22); s.rings([s.ring((0, y, 0), w, w, 9) for y, w in ((0, .078), (.02, .085), (.10, .078), (.19, .083), (.205, .078), (.19, .068))], 'stave', cap1='white', crease=30); [s.belt((0, y, 0), .086, .086, .022, .006, 'steel', n=9) for y in (.04, .15)]; s.blob((0, .195, 0), (.074, .032, .074), 'white', n=8, k=4); s.blob((-.05, .19, .045), (.03, .035, .03), 'white', n=6, k=4); s.tube(bend([(.075, .16, 0), (.15, .15, 0), (.14, .06, 0), (.08, .045, 0)], 5), [.016, .018, .018, .016, .013, .010], 'bone', n=5)


@prop(R, 64, n=4)
def Bottle(s, i):
    """Bottles behind a bar, .44 tall: squat, tall, twisted and flat-bellied, corked, glass in the slot's colour."""
    kit(s); s.paint('pane', 'glow', C(1, 1, 1), slot='Paint', cool=C(.55, .55, .62)); P = [[(.07, 0), (.105, .03), (.10, .16), (.04, .24), (.032, .34), (.042, .36)], [(.06, 0), (.07, .02), (.065, .26), (.028, .32), (.026, .40), (.036, .42)], [(.075, 0), (.09, .04), (.05, .14), (.085, .22), (.03, .30), (.028, .38), (.038, .40)], [(.06, 0), (.12, .10), (.11, .18), (.035, .25), (.03, .35), (.04, .37)]][i]; top = P[-1][1]
    s.lathe(P, 'pane', n=8, sz=.55 if i == 3 else 1.0); s.tube([(0, top - .01, 0), (0, top + .05, 0)], .024, 'wood', n=6); s.sheet(lambda u, v: vec(math.sin((u - .5) * 1.6) * (P[1][0] + .004), .07 + .09 * (1 - v), math.cos((u - .5) * 1.6) * (P[1][0] + .006) * (.55 if i == 3 else 1)), 2, 1, .004, 'page')


@prop(R, 64)
def BeerTap(s):
    """A swan of brass pouring from its beak, a turned handle on its head: .85 tall, pouring to +Z."""
    kit(s); s.lathe([(.12, 0), (.11, .03), (.06, .05), (.05, .10)], 'brass', n=9); s.tube(bend([(0, .08, 0), (0, .26, -.09), (0, .46, -.03), (0, .52, .12), (0, .42, .20)], 8), [.055, .058, .054, .05, .046, .044, .044, .036, .026], 'brass', n=7); s.blob((0, .49, .11), (.06, .055, .08), 'brass', n=7, k=4); [s.blob((q * .045, .51, .14), .013, 'ink', n=5, k=3) for q in (-1, 1)]; s.lathe([(.02, .54), (.045, .60), (.025, .68), (.05, .78), (.03, .85), (0, .86)], 'darkt', n=7)


@prop(R, 64)
def Keg(s):
    """Two kegs one on the other in a cradle, taps to +Z: .95 wide, 1.95 tall."""
    kit(s); s.paint('stave', 'wood', C(.52, .33, .20), grain='z', planks=9); s.paint('end', 'wood', C(.70, .48, .29), grain='y', planks=8)
    for j, y in enumerate((.52, 1.46)):
        with s.at((0, y, 0), (90, 0, 6 * j)):
            s.rings([s.ring((0, z, 0), w, w, 11) for z, w in ((-.44, .38), (-.20, .45), (.20, .45), (.44, .38), (.44, .33), (.40, .32))], 'stave', cap0='end', cap1='end', crease=30); [s.belt((0, z, 0), w, w, .07, .016, 'iron', n=11) for z, w in ((-.34, .415), (-.14, .455), (.14, .455), (.34, .415))]
        s.tube([(0, y - .20, .40), (0, y - .20, .54), (0, y - .27, .55)], .026, 'brass', n=5); s.box((0, y - .13, .50), (.12, .03, .03), 'brass'); s.blob((0, y + .06, .41), (.05, .05, .03), 'brass', n=6, k=3)
    for z in (-.26, .26):
        s.slab([(-.50, 0), (.50, 0), (.50, .26), (.36, .20), (.20, .11), (0, .08), (-.20, .11), (-.36, .20), (-.50, .26)], .10, 'dark', c=(0, 0, z)); s.slab([(-.30, .94), (.30, .94), (.36, 1.16), (.18, 1.04), (-.18, 1.04), (-.36, 1.16)], .08, 'dark', c=(0, 0, z))


@prop(R, 64)
def FernUrn(s):
    """A two-handled urn with a fern pouring out of it: 1.9 tall, 1.5 across the fronds."""
    kit(s); greens(s); s.lathe([(.34, 0), (.34, .08), (.18, .14), (.14, .24), (.36, .44), (.46, .68), (.42, .84), (.48, .92), (.46, .96), (.36, .92)], 'stone', n=11, cap1='ink')
    for q in (-1, 1):
        s.tube(bend([(q * .42, .52, 0), (q * .66, .62, 0), (q * .62, .90, 0), (q * .44, .86, 0)], 6), .045, 'stone', n=5)
    for k in range(13):
        a = k * 2.4; d = vec(math.cos(a), 0, math.sin(a)); L = .55 + .2 * (k % 3); h = 1.7 - .22 * (k % 4)
        s.tube(bend([[0, .85, 0], d * L * .5 + [0, h, 0], d * L + [0, h - .28 - .1 * (k % 2), 0]], 4), [.02, .10, .13, .09, .004], 'blade', n=4, flat=(1, .18))


@prop(R, 64)
def BoardStand(s):
    """An inn's welcome board on a post carved like a heron's leg: the board 1.6 x 1.0 at 1.75, facing +Z (its face at z .06)."""
    kit(s); s.paint('slate', 'plain', C(.17, .15, .19), brush=.35); s.lathe([(.32, 0), (.30, .07), (.10, .12), (.07, .24)], 'darkt', n=8); s.tube(bend([(0, .10, -.02), (.02, .70, -.02), (-.02, 1.0, -.02), (0, 1.35, -.02)], 4), [.06, .05, .065, .05, .06], 'darkt', n=6); s.box((0, 1.75, 0), (1.62, 1.02, .08), 'slate')
    for a, b in (((-.86, 2.27), (.86, 2.30)), ((-.86, 1.24), (.86, 1.22)), ((-.83, 1.18), (-.84, 2.34)), ((.83, 1.18), (.84, 2.34))):
        beam(s, a, b, .11, .12, 'wood', z=-.05)
    s.slab([(-.36, 0), (-.20, .16), (-.06, .12), (0, .26), (.06, .12), (.20, .16), (.36, 0)], .08, 'gold', c=(0, 2.33, .0))


@prop(R, 64)
def ControlDesk(s):
    """A lectern for a panel of buttons: a frog holds the desk up. The desk is 1.18 x .74, its middle at 1.27, tipped 35 degrees back from upright; you stand at -Z."""
    kit(s); s.paint('frog', 'plain', C(.40, .62, .30), brush=.5); s.lathe([(.40, 0), (.38, .10), (.22, .14)], 'darkt', n=9); s.blob((0, .42, .04), (.27, .32, .24), 'frog', n=9, k=5); s.blob((0, .38, -.12), (.19, .24, .12), 'wax', n=8, k=4); s.blob((0, .74, -.02), (.25, .15, .21), 'frog', n=9, k=5)
    for q in (-1, 1):
        s.blob((q * .14, .87, -.08), .07, 'frog', n=7, k=4); s.blob((q * .14, .88, -.14), (.035, .035, .02), 'gold', n=6, k=3); s.tube(bend([(q * .22, .50, .02), (q * .42, .60, .02), (q * .38, 1.06, .06)], 4), [.07, .06, .05, .045, .05], 'frog', n=6); s.blob((q * .22, .22, -.10), (.13, .12, .20), 'frog', n=7, k=4); paw(s, (q * .26, .12, -.28), .08, 'frog', 180)
    with s.at((0, 1.30, .05), (35, 0, 0)):
        s.box((0, 0, .03), (1.20, .76, .06), 'dark', bevel=.015); [s.tube([(q * .60, -.38, 0), (q * .60, .38, 0)], .028, 'gold', n=5) for q in (-1, 1)]; [s.tube([(-.60, q * .38, 0), (.60, q * .38, 0)], .028, 'gold', n=5) for q in (-1, 1)]


@prop(R, 64, ground=None)
def PictureFrame(s):
    """A gilded frame round a screen 6 x 3.375 (its opening clear, its back closed 12 cm behind): shells at the corners, a comet over the top. The picture hangs at z 0, seen from +Z."""
    kit(s); quad(s, (-3.05, -1.75, -.06), (3.05, -1.75, -.06), (3.05, 1.75, -.06), (-3.05, 1.75, -.06), 'ink'); quad(s, (3.25, -1.95, -.14), (-3.25, -1.95, -.14), (-3.25, 1.95, -.14), (3.25, 1.95, -.14), 'dark')
    for a, b in (((-3.25, 1.83), (3.25, 1.83)), ((-3.25, -1.83), (3.25, -1.83)), ((-3.14, -1.9), (-3.14, 1.9)), ((3.14, -1.9), (3.14, 1.9))):
        beam(s, a, b, .28, .24, 'dark', z=-.14); beam(s, tuple(np.array(a) * .985), tuple(np.array(b) * .985), .08, .29, 'gold', z=-.14)
    for q in (-1, 1):
        for e in (-1, 1):
            for k in range(5):
                a = math.radians(45 + (k - 2) * 34); d = vec(q * math.cos(a), e * math.sin(a), 0); s.spike(vec(q * 3.12, e * 1.82, .06), vec(q * 3.12, e * 1.82, .06) + d * .46, .10, 'gold', n=4, steps=2)
            s.blob((q * 3.12, e * 1.82, .10), .14, 'gold', n=7, k=4)
    s.slab([(-1.1, 0), (-.5, .16), (-.25, .10), (0, .30), (.25, .10), (.5, .16), (1.1, 0)], .16, 'gold', c=(0, 1.94, 0)); s.gem((0, 2.30, .0), .16, .50, 'crystal', n=6)


@prop(R, 96)
def Bed(s):
    """An inn bed: a headboard like a sleeping moon at +Z, bowed posts, a quilt half thrown back. 1.75 x 2.3, sleeping at .65."""
    kit(s); s.paint('linen', 'cloth', C(.95, .92, .85), folds=3); s.rings([[(.80 * a * w, y, 1.06 * b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.22, 1.0), (.26, 1.05), (.40, 1.05), (.42, 1.0))], 'dark', crease=20)
    s.rings([s.ring((0, y, .02), .80 * w, 1.05 * w, 14, power=7) for y, w in ((.40, .97), (.46, 1.0), (.58, 1.0), (.64, .95), (.655, .5))], 'linen', crease=45); s.sheet(lambda u, v: vec((u - .5) * 1.84 * (1 - .02 * math.sin(v * 9)), .70 - .34 * max(0, abs(2 * u - 1) - .84) / .16 + .02 * math.sin(u * 9 + v * 5), -1.12 + 1.45 * v), 8, 5, .06, 'cloth'); s.tube([(-.84, .72, .36), (0, .74, .40), (.84, .72, .34)], .07, 'linen', n=6)
    s.blob((-.02, .74, .80), (.60, .13, .23), 'linen', n=10, k=5, power=3, rot=(-8, 0, 2)); s.slab([(-.94, .10), (.94, .10), (.96, .90), (.80, 1.20), (.45, 1.30), (.20, 1.52), (-.20, 1.52), (-.45, 1.30), (-.80, 1.20), (-.96, .90)], .10, 'dark', c=(0, 0, 1.14))
    moon = [(.24 * math.cos(a), .24 * math.sin(a)) for a in np.linspace(.9, TAU - .9, 10)] + [(.10 + .17 * math.cos(a), .17 * math.sin(a)) for a in np.linspace(TAU - 1.3, 1.3, 8)]; s.slab(moon, .04, 'gold', c=(0, 1.16, 1.07), rot=(0, 180, 20))
    for q in (-1, 1):
        s.tube(bend([(q * .88, 0, 1.12), (q * .94, .6, 1.14), (q * .90, 1.34, 1.14)], 4), [.06, .05, .055, .05, .045], 'darkt', n=6); s.blob((q * .90, 1.40, 1.14), .07, 'gold', n=7, k=4); s.tube([(q * .86, 0, -1.10), (q * .90, .74, -1.12)], [.06, .05], 'darkt', n=6); s.blob((q * .90, .79, -1.12), .065, 'gold', n=7, k=4)
    s.slab([(-.90, .14), (.90, .14), (.90, .56), (.40, .64), (0, .56), (-.40, .64), (-.90, .56)], .07, 'dark', c=(0, 0, -1.12))


@prop(R, 64)
def Nightstand(s):
    """A bedside cupboard with a candle, a book and somebody's spectacles: .5 wide, .62 high, its front bellied, its legs bent like a hound's, a moon cut for each handle."""
    kit(s); B = [(-.25, .21), (.25, .21), (.25, -.13), (.17, -.19), (0, -.225), (-.17, -.19), (-.25, -.13)]; s.rings([[(x * w, y, z * (w if z < 0 else 1)) for x, z in B] for y, w in ((.15, .90), (.19, 1.0), (.33, 1.06), (.50, .98), (.54, .98), (.565, 1.13), (.615, 1.13))], 'woody', crease=22)
    for y0, y1 in ((.215, .345), (.375, .495)):          # two drawers, following the belly of it
        F = lambda y, o: [(x * 1.02, y, z * (1 + .06 * math.sin((y - .19) / .31 * math.pi)) - o) for x, z in ((-.20, -.165), (-.10, -.205), (0, -.222), (.10, -.205), (.20, -.165))]; V = np.array([F(y0, .004), F(y0 + .012, .016), F(y1 - .012, .016), F(y1, .004)]); s.mesh(V.reshape(-1, 3), [(j * 5 + k, j * 5 + k + 1, j * 5 + k + 6, j * 5 + k + 5) for j in range(3) for k in range(4)], 'dark', orient=False, crease=30); ym = (y0 + y1) / 2; s.tube([(.034 * math.cos(a), ym + .034 * math.sin(a), -.254) for a in np.linspace(.6, 5.1, 7)], [.003, .009, .012, .013, .012, .009, .003], 'brass', n=4)
    for q in (-1, 1):
        for z in (-1, 1):
            s.tube(bend([(q * .19, .20, z * .15), (q * .245, .13, z * .185), (q * .205, .05, z * .160), (q * .235, .0, z * .185)], 5), [.036, .036, .028, .020, .018, .028], 'darkt', n=5)
    candle(s, (-.12, .615, .06), .20, .03, 'brass'); s.paint('page', 'plain', C(.94, .90, .78), brush=.3); tome(s, (.10, .615, .02), .17, .24, .045, 'b1', 14); [s.ringtube((.07 + .06 * k, .668, -.03), .024, .005, 'brass', n=7, k=3, rot=(82, 0, 0)) for k in (0, 1)]


@prop(R, 64)
def WritingDesk(s):
    """A desk for a rented room: 1.6 x .72, .81 high on deer's legs, a row of pigeonholes along its back (+Z), a lamp and letters. You sit at -Z."""
    kit(s); s.box((0, .775, 0), (1.62, .065, .74), 'wood', bevel=.015); s.box((0, .70, 0), (1.46, .10, .60), 'dark')
    for q in (-1, 1):
        for z in (-1, 1):
            leg(s, (q * .70, .74, z * .28), (q * .74, 0, z * .32), .030)
        s.box((q * .38, .70, -.305), (.50, .075, .025), 'wood', bevel=.008); s.blob((q * .38, .70, -.33), .018, 'brass', n=5, k=3)
    s.lathe([(.08, .81), (.07, .84), (.02, .87), (.018, 1.0)], 'brass', n=8) if False else None
    with s.at((.62, .81, .12)):
        s.lathe([(.085, 0), (.075, .03), (.022, .05), (.018, .18)], 'brass', n=8); s.lathe([(.055, .15), (.085, .20), (.075, .30), (.045, .36)], 'glow', n=7); s.lathe([(.055, .35), (.03, .40), (0, .43)], 'brass', n=7)
    s.box((-.52, .82, .02), (.26, .006, .34), 'page', rot=(0, 12, 0)); s.box((-.50, .827, -.02), (.24, .006, .30), 'page', rot=(0, -8, 0)); [s.box((-.66, .84 + .05 * k, .24), (.22, .048, .16), 'b%d' % (k + 2), rot=(0, 9 * k - 6, 0)) for k in range(3)]


@prop(R, 64, ground=None, behind=WALL)
def Window(s):
    """An inn window seen from inside or out: 1.3 x 1.7 lit panes in a bowed frame, a hood like an eyebrow, a sill. Centred, the wall at z 0."""
    kit(s); panes(s, 0, -.85, 1.3, 1.7, .05, 3, 4, 'round', lead=.045); pts = [((.72) * math.cos(a), .20 + .72 * math.sin(a)) for a in np.linspace(0, math.pi, 7)]
    for p, q in zip(pts[:-1], pts[1:]):
        beam(s, p, q, .15, .13, 'dark', ends=False)
    for q in (-1, 1):
        beam(s, (q * .72, -.88), (q * .72, .22), .15, .13, 'dark'); s.blob((q * .72, .20, .09), (.10, .10, .07), 'gold', n=6, k=3)
    s.box((0, -.92, .13), (1.66, .11, .28), 'wood', bevel=.015); s.slab([(-.09, -.12), (.09, -.12), (.12, .12), (-.12, .12)], .14, 'gold', c=(0, .95, .09))


@prop(R, 48)
def Doorway(s):
    """A carved doorway for a room off a gallery, both sides of a wall .3 thick (z -.15 to .15): the hole 1.2 x 2.5, posts like leaning trees, a crooked lintel with an owl on it."""
    kit(s)
    for q in (-1, 1):
        s.rings([[(q * .68 + a * w + q * .05 * math.sin(y * 1.6), y, b * .24) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, .15), (.18, .12), (.9, .08), (1.7, .085), (2.4, .12), (2.56, .14))], 'darky', cap0=False, crease=25)
    s.slab([(-.96, 2.46), (.96, 2.46), (1.06, 2.70), (.55, 2.68), (.20, 2.84), (-.20, 2.84), (-.55, 2.68), (-1.06, 2.70)], .50, 'dark', c=(0, 0, 0))
    for z in (-1, 1):
        s.tube([(-.90, 2.50, z * .26), (.90, 2.50, z * .26)], .025, 'gold', n=4)
        s.slab([((.12 if k % 2 == 0 else .05) * math.sin(k * math.pi / 5), (.12 if k % 2 == 0 else .05) * math.cos(k * math.pi / 5)) for k in range(10)], .04, 'gold', c=(0, 2.68, z * .27))


@prop(R, 32)
def Baluster(s):
    """A gallery's rail post, turned like a string of pears: .95 tall."""
    kit(s); s.lathe([(.06, 0), (.06, .06), (.03, .10), (.055, .26), (.025, .42), (.03, .48), (.025, .54), (.05, .70), (.025, .84), (.05, .90), (.05, .95)], 'gold', n=6)


@prop(R, 96)
def GreatHearth(s):
    """The tavern's fireplace: a dragon's head with its jaws open round the fire. 5 m wide, the mantel at 3.9, 1.7 deep; the mouth 2.7 wide and 2.4 high. Its back is z 0."""
    kit(s); s.step = 1.6
    for q in (-1, 1):
        s.rings([[(q * 1.95 + a * w, y, z) for a, z in ((-1, 0), (-1, d), (-.5, d + .12), (.5, d + .12), (1, d), (1, 0))] for y, w, d in ((0, .62, 1.6), (.35, .60, 1.55), (.45, .50, 1.35), (2.3, .46, 1.3), (2.7, .60, 1.55))], 'tstone', closed=False, cap0=False, cap1=False, crease=20)
        s.spike((q * 1.32, .95, 1.42), (q * 1.12, 0.35, 1.62), .18, 'bone', n=6, steps=2, curl=(q * .04, 0, .05)); s.blob((q * 1.30, 3.02, 1.60), (.42, .30, .26), 'tstone', n=9, k=5); s.blob((q * 1.28, 3.0, 1.80), (.20, .15, .10), 'ember', n=8, k=4); s.blob((q * 1.28, 3.0, 1.885), (.035, .12, .03), 'ink', n=5, k=3)
        s.tube(bend([(q * 2.1, 2.9, 1.2), (q * 2.6, 3.2, 1.3), (q * 2.9, 3.0, 1.7), (q * 2.7, 2.6, 1.9)], 6), [.30, .28, .24, .18, .12, .06, .01], 'tstone', n=7)
        s.blob((q * .40, 3.16, 1.98), (.15, .12, .14), 'tstone', n=7, k=4); s.blob((q * .40, 3.16, 2.09), (.06, .07, .04), 'ink', n=6, k=3)
    s.rings([[(1.95 * a, y, .0 + d) for a, d in zip((-1, -.6, 0, .6, 1), (1.2 * k, 1.55 * k, 1.78 * k, 1.55 * k, 1.2 * k))] for y, k in ((2.42, 1.02), (2.60, 1.10), (3.1, 1.06), (3.5, .92), (3.7, .90))], 'tstone', closed=False, cap0=False, cap1=False, crease=25)
    for k in range(7):
        x = -1.35 + .45 * k; h = .42 if k % 2 == 0 else .28; s.spike((x, 2.50, 1.40 + .32 * (1 - (x / 1.4) ** 2)), (x * .97, 2.50 - h, 1.42 + .30 * (1 - (x / 1.4) ** 2)), .13, 'bone', n=5, steps=1)
    s.paint('soot', 'plain', C(.09, .07, .08), brush=.5); quad(s, (-1.5, 0, .10), (1.5, 0, .10), (1.5, 2.6, .10), (-1.5, 2.6, .10), 'soot'); [quad(s, (q * 1.45, 0, .1), (q * 1.45, 2.6, .1), (q * 1.45, 2.6, 1.4), (q * 1.45, 0, 1.4), 'soot') for q in (-1, 1)]; quad(s, (-1.5, 2.55, .1), (1.5, 2.55, .1), (1.5, 2.55, 1.5), (-1.5, 2.55, 1.5), 'soot')
    s.rings([[(2.5 * a * w, y, 1.85 * b * w) for a, b in ((-1, 0), (1, 0), (1, 1), (-1, 1))] for y, w in ((3.66, .96), (3.74, 1.02), (3.92, 1.0))], 'dark', crease=20); s.box((0, .04, 1.0), (4.8, .10, 2.4), 'stone', bevel=.02)
    for x, h in ((-2.0, .34), (-1.5, .22), (1.7, .30)):
        candle(s, (x, 3.92, .9), h, .06, 'brass')
    s.lathe([(.12, 3.92), (.20, 4.08), (.10, 4.30), (.14, 4.36)], 'b1', n=8) if False else None
    with s.at((.9, 3.92, .85)):
        s.lathe([(.10, 0), (.20, .16), (.09, .38), (.13, .44)], 'b6', n=9)
    s.blob((-.2, 4.10, .9), (.22, .20, .26), 'bone', n=8, k=5); [s.spike((-.2 + q * .14, 4.20, .85), (-.2 + q * .42, 4.42, .80), .07, 'bone', n=5, steps=2, curl=(q * .06, 0, 0)) for q in (-1, 1)]; [s.blob((-.2 + q * .08, 4.13, 1.12), (.05, .06, .03), 'ink', n=6, k=3) for q in (-1, 1)]


@prop(R, 48)
def HearthFuel(s):
    """What a hearth's fire burns on: a bed of coals and crossed logs, charred. 2 x .9, .45 high."""
    kit(s); s.paint('bark', 'wood', C(.36, .23, .15), grain='x'); s.paint('char', 'wood', C(.16, .11, .10), grain='x'); r = np.random.default_rng(3); s.blob((0, .02, .05), (1.0, .16, .45), 'ember', n=12, k=4)
    for k in range(16):
        a = k * 2.4; q = math.sqrt((k + .5) / 16); s.blob((.92 * q * math.cos(a), .12 - .06 * q, .05 + .40 * q * math.sin(a)), (.10, .07, .09), 'coal' if k % 3 else 'ember', n=5, k=3, rot=(20 * k, 0, 13 * k))
    for (x0, z0), (x1, z1), y in (((-.92, -.28), (.90, .02), .20), ((-.88, .36), (.92, .10), .24), ((-.60, .0), (.70, -.20), .38)):
        s.tube([(x0, y, z0), ((x0 + x1) / 2, y + .02, (z0 + z1) / 2), (x1, y - .02, z1)], [.15, .13, .14], 'bark' if y > .22 else 'char', n=7, cap0='ember', cap1='ember')


@prop(R, 64)
def StormOrrery(s):
    """The Storm nook's engine: a drum of dark wood, a copper post coiled in wire, three arms with cups for the sparks. The core glows at 1.6; the arms reach .6, .85 and 1.1 at 1.45, 1.6 and 1.75."""
    kit(s); s.paint('copper', 'metal', C(.80, .48, .28)); s.lathe([(.40, 0), (.40, .10), (.32, .16), (.30, .80), (.37, .86), (.37, .96), (.20, 1.0)], 'darkt', n=10); [s.belt((0, y, 0), .315, .315, .06, .02, 'copper', n=10) for y in (.30, .66)]; s.tube([(0, .98, 0), (0, 1.36, 0)], .035, 'copper', n=6); s.tube([(.07 * math.cos(a), 1.0 + .34 * a / 19, .07 * math.sin(a)) for a in np.linspace(0, 19, 20)], .013, 'gold', n=3); s.blob((0, 1.6, 0), .24, 'crystal', n=9, k=5)
    for k in range(3):
        a = k * TAU / 3; d = vec(math.sin(a), 0, math.cos(a)); L = .6 + .25 * k; y = 1.6 + (k - 1) * .15; s.tube(bend([d * .18 + [0, 1.6, 0], d * L * .6 + [0, y - .10, 0], d * L + [0, y - .08, 0]], 4), .02, 'copper', n=4)
        for e in range(3):
            b = e * TAU / 3; s.tube([d * L + [0, y - .10, 0], d * L + [.08 * math.cos(b), y - .03, .08 * math.sin(b)], d * L + [.06 * math.cos(b), y + .05, .06 * math.sin(b)]], [.012, .012, .004], 'copper', n=3)


@prop(R, 48)
def TreeRing(s):
    """A ring of garden stones with moss and mushrooms round a tree's foot: 1.9 across, .5 high."""
    kit(s); greens(s); s.rings([s.ring((0, y, 0), w, w, 12) for y, w in ((.05, .80), (.42, .78), (.46, .02))], 'moss', cap0=False)
    for k in range(11):
        a = k * TAU / 11; s.blob((.86 * math.cos(a), .20 + .03 * (k % 3), .86 * math.sin(a)), (.26, .26 + .04 * (k % 2), .17), 'rock', n=6, k=3, power=2.8, rot=(0, -math.degrees(a) + 90, 6 * (k % 3 - 1)), crease=25)
    for k in range(5):
        a = k * 1.3; flower(s, (.5 * math.cos(a), .44, .5 * math.sin(a)), .30, .12, k % 2)
    for x, z, h in ((.42, -.35, .20), (.52, -.25, .13)):
        s.tube([(x, .44, z), (x, .44 + h, z)], [.035, .028], 'stalk', n=5); s.blob((x, .44 + h, z), (.09, .05, .09), 'cap', n=7, k=3)


@prop(R, 64)
def Altar(s):
    """Death's altar: a slab on two weeping stones under a fringed cloth, a stag's skull between candles. 1.9 x .9, 1 m high, its front at -Z."""
    kit(s)
    for q in (-1, 1):
        s.rings([[(q * .60 + a * w, y, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((0, .30, .38), (.10, .30, .38), (.18, .20, .28), (.70, .19, .27), (.84, .28, .36))], 'stone', cap0=False, crease=20); s.blob((q * .60, .52, -.26), (.10, .13, .07), 'stone', n=7, k=4); [s.blob((q * .60 + e * .04, .55, -.325), (.02, .028, .012), 'ink', n=5, k=3) for e in (-1, 1)]
    s.box((0, .91, 0), (1.80, .14, .80), 'stone', bevel=.02); s.sheet(lambda u, v: vec((u - .5) * 1.30, 1.0 - .52 * max(0, v - .55) / .45, .40 - .86 * min(v, .55) / .55 - .03 * (v > .55)), 4, 6, .02, 'cloth'); [s.spike((-.60 + .15 * k, .50, -.50), (-.60 + .15 * k, .38, -.50), .04, 'gold', n=4, steps=1) for k in range(9)]
    with s.at((0, 1.0, -.05)):
        s.blob((0, .16, 0), (.12, .14, .15), 'bone', n=8, k=5); s.tube([(0, .14, -.08), (0, .07, -.24), (0, .05, -.34)], [.09, .06, .045], 'bone', n=6)
        for q in (-1, 1):
            s.blob((q * .07, .17, -.11), (.035, .04, .03), 'glow', n=6, k=3); s.tube(bend([(q * .07, .27, .02), (q * .30, .44, .05), (q * .34, .80, 0)], 5), [.03, .028, .024, .02, .016, .004], 'bone', n=5); s.spike((q * .25, .42, .04), (q * .46, .58, .02), .02, 'bone', n=4, steps=1); s.spike((q * .33, .60, .03), (q * .50, .78, .02), .018, 'bone', n=4, steps=1)
    for x, z, h in ((-.75, .20, .30), (-.55, -.14, .40), (.55, .18, .42), (.75, -.12, .30)):
        candle(s, (x, .98, z), h, .042)


@prop(R, 64)
def Bust(s):
    """A marble bust of a scholar tortoise in spectacles on a fluted pillar: 1.95 m, facing -Z."""
    kit(s); s.paint('marble', 'stone', C(.92, .90, .87), crack=2.2); s.rings([s.ring((0, y, 0), w, w, 16, shape=lambda a, p, y=y: p * (1 + (.05 if .15 < y < 1.0 else 0) * math.cos(8 * a))) for y, w in ((0, .32), (.10, .32), (.16, .24), (.95, .21), (1.02, .30), (1.10, .31))], 'marble', cap0=False, crease=30)
    s.rings([s.ring((0, y, .02), w, d, 11) for y, w, d in ((1.10, .13, .11), (1.18, .12, .10), (1.24, .30, .17), (1.36, .28, .17), (1.44, .12, .11))], 'marble', crease=40); s.tube([(0, 1.38, .02), (0, 1.55, -.02), (0, 1.66, -.04)], [.11, .10, .12], 'marble', n=8); s.blob((0, 1.74, -.05), (.17, .16, .19), 'marble', n=9, k=5); s.blob((0, 1.68, -.19), (.10, .08, .10), 'marble', n=8, k=4); s.spike((0, 1.70, -.27), (0, 1.63, -.32), .035, 'marble', n=4, steps=1); s.tube([(-.07, 1.635, -.27), (0, 1.62, -.295), (.07, 1.635, -.27)], .008, 'ink', n=3)
    for q in (-1, 1):
        s.ringtube((q * .075, 1.76, -.225), .05, .010, 'gold', n=9, k=3); s.blob((q * .075, 1.76, -.215), .018, 'ink', n=5, k=3); s.tube([(q * .12, 1.77, -.22), (q * .17, 1.78, -.05)], .008, 'gold', n=3)
    s.sheet(lambda u, v: vec(.29 * math.sin((u - .5) * 2.4), 1.40 - .10 * v, -.04 - .16 * math.cos((u - .5) * 2.4)), 6, 1, .03, 'marble')


@prop(R, 48, ground=None)
def Scales(s):
    """Golden scales, a serpent and a heron for the two arms: 1.8 across, the beam at y 0, a post .6 down to a wall bracket, the pans .52 down."""
    kit(s); s.tube([(0, -.62, .02), (0, .14, 0)], [.045, .03], 'gold', n=6); s.slab([(-.14, -.72), (.14, -.72), (.10, -.52), (0, -.44), (-.10, -.52)], .06, 'gold', c=(0, 0, .04)); s.tube(bend([(-.88, .10, 0), (-.6, -.05, 0), (0, .06, 0), (.6, -.05, 0), (.88, .10, 0)], 9), [.02, .035, .04, .05, .055, .055, .05, .04, .035, .02], 'gold', n=6); s.blob((0, .20, 0), .07, 'gold', n=7, k=4)
    for q in (-1, 1):
        s.ringtube((q * .87, .02, 0), .04, .012, 'gold', n=7, k=3)
        for k in range(3):
            a = k * TAU / 3; s.tube([(q * .87, -.02, 0), (q * .87 + .23 * math.cos(a), -.50, .23 * math.sin(a))], .008, 'gold', n=3)
        with s.at((q * .87, 0, 0)):
            s.lathe([(0, -.58), (.14, -.56), (.24, -.50), (.25, -.48), (.22, -.49), (0, -.54)], 'gold', n=11)
    s.gem((.87, -.40, 0), .08, .20, 'crystal', n=6); s.blob((-.87, -.49, 0), (.13, .06, .11), 'bone', n=7, k=3)


@prop(R, 64, ground=None, behind=WALL)
def MirrorFrame(s):
    """A tall mirror's frame: two gilded fish leaping round an opening 3.4 x 3.0. Centred, the wall z 0, the glass at z .08."""
    kit(s); quad(s, (-1.72, -1.52, .03), (1.72, -1.52, .03), (1.72, 1.52, .03), (-1.72, 1.52, .03), 'ink')
    for q in (-1, 1):
        s.tube(bend([(q * .15, -1.66, .08), (q * 1.5, -1.70, .08), (q * 1.88, -1.0, .08), (q * 1.80, .6, .08), (q * 1.62, 1.55, .08), (q * .45, 1.76, .08)], 12), [.03, .08, .12, .15, .16, .15, .15, .14, .14, .16, .17, .15, .10], 'gold', n=7, flat=(1, .7)); s.blob((q * .42, 1.80, .10), (.24, .17, .13), 'gold', n=9, k=5, rot=(0, 0, q * -14)); s.blob((q * .36, 1.86, .21), (.04, .04, .03), 'ink', n=6, k=3)
        for (x, y), a in (((1.92, -.4), -20), ((1.88, .7), 20), ((1.2, 1.80), 70)):
            s.slab([(-.12, 0), (.12, 0), (.18, .30), (.04, .22), (-.08, .32)], .05, 'gold', c=(q * x, y, .08), rot=(0, 0, q * (a - 90)))
        s.slab([(0, 0), (.30, .16), (.22, -.02), (.32, -.20)], .06, 'gold', c=(q * .02, -1.66, .08), rot=(0, 0 if q > 0 else 180, 0))
    s.gem((0, 1.86, .12), .10, .34, 'crystal', n=6)


# ------------------------------------------------------------------ what the seven classrooms keep in their corners
@prop(R, 32)
def LavaTrough(s):
    """Four metres of a channel of lava through a kerb of cracked basalt, .9 wide, .2 high (stretched across a wall)."""
    kit(s); s.paint('lava', 'glow', C(1, .36, .06), hot=C(1, .88, .34)); s.paint('basalt', 'stone', C(.30, .26, .30), crack=6); quad(s, (-2, .10, -.3), (-2, .10, .3), (2, .10, .3), (2, .10, -.3), 'lava'); r = np.random.default_rng(4)
    for z in (-1, 1):
        for k in range(8):
            s.box((-1.75 + .5 * k, .09, z * .38), (.50, .20 + .05 * r.random(), .20 + .06 * r.random()), 'basalt', rot=(r.uniform(-4, 4), r.uniform(-6, 6), r.uniform(-4, 4)))
    for k in range(6):
        s.blob((-1.7 + .68 * k, .10, .14 * (-1) ** k), (.15, .04, .10), 'basalt', n=6, k=3)


@prop(R, 32)
def SnowDrift(s):
    """A drift blown into a corner, a fir's top and a frozen boot sticking out: 2.2 across, .8 high."""
    kit(s); s.paint('snow', 'plain', C(.94, .96, 1), brush=.35); s.rings([s.ring((x, y, z), w, w * .9, 12, shape=lambda a, p: p * (1 + .10 * math.sin(a * 3 + 1))) for x, y, z, w in ((0, 0, 0, 1.12), (.02, .22, 0, .95), (.10, .46, .05, .62), (.18, .66, .08, .30), (.30, .76, .10, .03))], 'snow', cap0=False, crease=60); s.blob((-.66, .06, .40), (.42, .24, .34), 'snow', n=9, k=4)
    for k in range(3):
        s.spike((.5 + .1 * k, .2, -.4), (.72 + .12 * k, .62 - .1 * k, -.52 + .1 * k), .05, 'b2', n=4, steps=2)


@prop(R, 48, n=2, ground=None)
def Icicles(s, i):
    """Icicles from a beam: a cluster 1 m across, 1.1 long, from y 0."""
    kit(s); r = np.random.default_rng(7 + i)
    for k in range(6):
        a = k * 2.4; q = .40 * math.sqrt(k / 5); L = (1.1, .7, .9, .5, .65, .4)[k]; p = vec(q * math.cos(a), 0, q * math.sin(a)); s.tube([p + [0, .05, 0], p + [.01, -L * .25, 0], p + [.03 * math.cos(k), -L * .62, .02], p + [.01, -L, 0]], [.11, .075, .045, .001], 'crystal', n=5)
    s.blob((0, .02, 0), (.52, .07, .50), 'white', n=9, k=3)


@prop(R, 48)
def StormRod(s):
    """A catcher of lightning: a glass-footed mast wound with copper, two horns with a gap between them: 3.0 m, the spark's place at 3.1."""
    kit(s); s.paint('copper', 'metal', C(.80, .48, .28), rust=C(.36, .62, .54), rust_at=.62); s.lathe([(.46, 0), (.46, .10), (.30, .16), (.24, .30), (.30, .40), (.18, .48)], 'darkt', n=9); [s.lathe([(.16, y), (.25, y + .05), (.25, y + .10), (.14, y + .15)], 'white', n=9) for y in (.48, .66, .84)]; s.tube([(0, .9, 0), (0, 2.5, 0)], [.08, .06], 'copper', n=7); s.tube([(.15 * math.cos(a), 1.05 + 1.2 * a / 31.4, .15 * math.sin(a)) for a in np.linspace(0, 31.4, 34)], .028, 'copper', n=4)
    s.lathe([(.06, 2.44), (.22, 2.52), (.24, 2.60), (.06, 2.68)], 'brass', n=9)
    for q in (-1, 1):
        s.tube(bend([(q * .08, 2.6, 0), (q * .42, 2.76, 0), (q * .44, 3.2, 0), (q * .20, 3.42, 0)], 6), [.06, .055, .05, .045, .038, .028, .004], 'brass', n=6)


@prop(R, 32, ground=None)
def Cloud(s):
    """A thundercloud that has got indoors, frowning a little: 2.7 across, centred."""
    kit(s); s.paint('puff', 'plain', C(.95, .95, 1), slot='Paint', brush=.5)
    for x, y, z, r in ((0, .05, 0, .72), (-.75, -.04, .1, .55), (.78, -.02, -.05, .58), (.30, .28, .15, .50), (-.35, .24, -.15, .48), (.10, -.06, .52, .42), (-.2, -.08, -.5, .40)):
        s.blob((x, y, z), (r, r * .62, r), 'puff', n=9, k=5, crease=70, shape=lambda p: p * [1, 1 if p[1] > 0 else .55, 1])


@prop(R, 48)
def BeastStatue(s):
    """A gilded griffin sitting up on a plinth: 3 m, facing +Z."""
    kit(s); s.rings([[(a * w, y, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, .64), (.14, .64), (.20, .54), (.80, .52), (.88, .62), (1.0, .62))], 'stone', cap0=False, crease=20); s.slab([((.24 if k % 2 == 0 else .10) * math.sin(k * math.pi / 6), (.24 if k % 2 == 0 else .10) * math.cos(k * math.pi / 6)) for k in range(12)], .05, 'gold', c=(0, .50, .54))
    s.rings([s.ring((0, y, z), w, d, 9) for y, z, w, d in ((1.02, -.20, .34, .30), (1.30, -.14, .38, .34), (1.70, .02, .30, .30), (2.02, .12, .22, .22))], 'gold', crease=50); s.blob((0, 2.22, .20), (.20, .20, .22), 'gold', n=9, k=5); s.tube(bend([(0, 2.22, .36), (0, 2.22, .56), (0, 2.06, .60)], 3), [.11, .09, .06, .01], 'gold', n=6)
    for q in (-1, 1):
        s.tube([(q * .20, 1.62, .22), (q * .22, 1.30, .36), (q * .21, 1.04, .40)], [.13, .09, .08], 'gold', n=6); paw(s, (q * .21, 1.0, .42), .10, 'gold'); s.blob((q * .32, 1.18, -.06), (.17, .20, .28), 'gold', n=8, k=4); paw(s, (q * .36, 1.0, .16), .09, 'gold'); s.blob((q * .12, 2.29, .35), (.035, .035, .025), 'glow', n=6, k=3); s.spike((q * .12, 2.36, .14), (q * .20, 2.64, .04), .06, 'gold', n=5, steps=2)
        s.slab([(0, 0), (.30, .34), (.42, .90), (.28, .72), (.24, .96), (.12, .70), (.02, .84), (-.04, .50), (-.20, .52), (-.12, .20)], .07, 'gold', c=(q * .22, 1.62, -.16), rot=(-12, q * (90 - 28), 0))
    s.tube(bend([(0, 1.05, -.42), (.36, 1.06, -.52), (.56, 1.30, -.30), (.46, 1.56, -.24)], 6), [.07, .06, .055, .05, .045, .05, .09], 'gold', n=5)


@prop(R, 32)
def SandTemple(s):
    """A step-temple made of sand, one corner slumping, a shell on its top: 1.8 across, 1.65 high."""
    kit(s); s.paint('sand', 'plain', C(.93, .80, .54), brush=.6); sq = ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0)); K = ((0, .95), (.34, .84), (.36, .66), (.70, .58), (.72, .42), (1.04, .36), (1.06, .24), (1.36, .20))
    s.rings([[((a * w - (.14 * (k < 5) if a > 0 and b > 0 else 0)), y - (.10 if a > 0 and b > 0 and k else 0), b * w - (.14 * (k < 5) if a > 0 and b > 0 else 0)) for a, b in sq] for k, (y, w) in enumerate(K)], 'sand', cap0=False, crease=18); s.blob((.82, .04, .82), (.42, .16, .40), 'sand', n=8, k=3); s.box((0, .22, .93), (.26, .40, .06), 'ink'); s.slab([(0, 0), (.14, .10), (.12, .26), (0, .32), (-.12, .26), (-.14, .10)], .08, 'gold', c=(0, 1.34, 0), bulge=.04)


@prop(R, 48)
def GiantHourglass(s):
    """An hourglass as tall as its keeper: 2.1 m, two serpents for posts, sand in the slot's colour, the last of it falling."""
    kit(s); s.paint('pane', 'glass', C(.80, .90, .96)); s.paint('sand', 'glow', C(1, 1, 1), slot='Glow', cool=C(.7, .6, .55)); [s.lathe([(.44, y), (.52, y + .05), (.52, y + .12), (.42, y + .17)], 'dark', n=11) for y in (0, 1.92)]; s.lathe([(.32, .17), (.40, .40), (.36, .74), (.07, 1.04), (.36, 1.34), (.40, 1.68), (.32, 1.92)], 'pane', n=11, cap0=False, cap1=False); s.lathe([(.405, .172), (.41, .34), (.24, .50), (.02, .74)], 'sand', n=11); s.lathe([(.08, 1.06), (.30, 1.28), (.374, 1.38), (.10, 1.36)], 'sand', n=11); s.tube([(0, .72, 0), (0, 1.05, 0)], .016, 'sand', n=4)
    for q in (-1, 1):
        P = [(q * (.46 + .05 * math.sin(k * 1.4)), .14 + 1.80 * k / 10, .09 * math.cos(k * 1.4)) for k in range(11)]; s.tube(P, [.03, .045, .05, .05, .05, .05, .05, .05, .05, .045, .035], 'gold', n=5); s.blob((q * .46, 1.90, .10), (.06, .05, .09), 'gold', n=6, k=4)


@prop(R, 64, ground=None)
def BeastSkull(s):
    """A drifting skull, a cat's, ghost-light in its eyes: .5 m, centred, facing -Z."""
    kit(s); s.blob((0, .06, .03), (.21, .20, .23), 'bone', n=10, k=6); s.blob((0, -.04, -.17), (.13, .10, .13), 'bone', n=8, k=5); s.slab([(0, .035), (.03, -.02), (-.03, -.02)], .02, 'ink', c=(0, -.02, -.295))
    for q in (-1, 1):
        s.blob((q * .09, .07, -.165), (.065, .06, .05), 'ink', n=7, k=4); s.blob((q * .09, .07, -.19), .030, 'glow', n=6, k=3); s.tube(bend([(q * .13, -.02, -.12), (q * .21, .0, -.03), (q * .19, .0, .10)], 3), [.03, .026, .024, .02], 'bone', n=5); s.spike((q * .06, -.10, -.25), (q * .055, -.22, -.26), .022, 'white', n=5, steps=1); s.spike((q * .13, .20, .03), (q * .20, .35, .03), .05, 'bone', n=5, steps=1)
    s.slab([(-.11, 0), (.11, 0), (.06, -.05), (-.06, -.05)], .22, 'bone', c=(0, -.18, -.12), rot=(12, 0, 0)); [s.spike((q * .05, -.17, -.22), (q * .05, -.11, -.23), .016, 'white', n=4, steps=1) for q in (-1, 1)]


@prop(R, 64, ground=None)
def DriftLeaf(s):
    """A leaf as long as your arm, adrift: .75 m, curled, veined, a snail asleep on it. Lying flat, centred."""
    kit(s); greens(s); O = [(0, -.36), (.10, -.30), (.17, -.12), (.18, .06), (.11, .24), (0, .40)]
    s.sheet(lambda u, v: vec((u - .5) * 2 * np.interp(v, [0, .15, .4, .7, 1], [.012, .12, .19, .13, .01]), .10 * (2 * u - 1) ** 2 * (1 - .3 * v) + .10 * (v - .5) ** 2, (v - .5) * .78), 4, 6, .012, 'blade'); s.tube([(0, .03, -.38), (0, .0, 0), (0, .025, .38)], [.012, .010, .004], 'tuft', n=4); s.blob((.05, .06, .06), (.05, .05, .035), 'b3', n=7, k=4); s.tube([(.05, .025, .02), (.05, .025, .14), (.05, .05, .17)], [.015, .02, .014], 'wax', n=5)


@prop(R, 64, ground=None)
def BalanceRing(s):
    """The four elements' stones turning on a gold hoop round a bead: .9 across, lying flat, centred."""
    kit(s); s.ringtube((0, 0, 0), .40, .022, 'gold', n=16, k=4, rot=(90, 0, 0)); s.blob((0, 0, 0), .09, 'gold', n=7, k=4); s.ringtube((0, 0, 0), .20, .012, 'gold', n=12, k=3)
    for k in range(4):
        a = k * TAU / 4; d = vec(math.cos(a), 0, math.sin(a)); s.gem(d * .40, .085, .30, 'crystal', n=6); s.tube([d * .10, d * .34], .010, 'gold', n=3)


@prop(R, 32, ground=None)
def WallRod(s):
    """A picture's or a banner's rod by itself, 1.9 wide, with acorns at its ends: the wall z 0, the rod at y 0, z .07."""
    kit(s); s.tube([(-.88, 0, .07), (.88, 0, .07)], .035, 'gold', n=6)
    for q in (-1, 1):
        s.blob((q * .92, 0, .07), (.08, .065, .065), 'gold', n=7, k=4); s.spike((q * .98, 0, .07), (q * 1.08, 0, .07), .03, 'gold', n=5, steps=1); s.tube([(q * .6, 0, 0), (q * .6, .03, .07)], .022, 'iron', n=4)


@prop(R, 64)
def DeskBell(s):
    """A bell to ring for service: a brass snail with a bell for a shell, .42 long, .36 high."""
    kit(s); s.lathe([(.17, 0), (.17, .03), (.05, .05), (.05, .08)], 'darkt', n=9); s.lathe([(.17, .10), (.17, .13), (.14, .22), (.08, .29), (.02, .31)], 'brass', n=11, cap0='ink'); s.blob((0, .33, 0), .032, 'gold', n=6, k=4); s.tube(bend([(-.10, .05, 0), (.10, .045, 0), (.21, .08, 0), (.25, .18, 0)], 5), [.02, .05, .055, .05, .045, .042], 'gold', n=6)
    for q in (-1, 1):
        s.tube([(.25, .19, q * .02), (.29, .27, q * .05)], .010, 'gold', n=4); s.blob((.295, .28, q * .052), .016, 'ink', n=5, k=3)
