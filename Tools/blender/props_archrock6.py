"""World 2's hub, part 6 (family Archrock): the small things the town's magic keeps in the air, and the last of what stands out of doors."""
import math

import numpy as np

from land import noise, panel
from people import dk, lt
from props import prop
from props_archrock import F, NOON, RING, RIVER_E, RIVER_W, TAU, mats
from props_archrock2 import star
from props_archrock4 import cushion, disc, hat, jar, lantern, leg4, two
from props_starfall2 import crescent
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec
from walls import Hole, door, wall, win


# ------------------------------------------------------------------ things in the air
@prop(F, 64, ground=None)
def BadgeAir(s):
    """A marshal's star, turning, .5 m, its own light behind it. Glow."""
    mats(s, 99); s.slab(star(.25), .05, 'gold', bulge=.05); s.ringtube((0, 0, 0), .11, .014, 'brassy', n=10, k=3); [s.blob((.25 * math.sin(a), .25 * math.cos(a), 0), .028, 'gold', n=5, k=3) for a in np.arange(5) * TAU / 5]; s.ringtube((0, 0, 0), .34, .012, 'spirit', n=16, k=3)


@prop(F, 64, ground=None)
def BloomAir(s):
    """A cactus flower that has taken off, .4 m. Petal, Glow."""
    mats(s, 99)
    for k in range(7):
        a = k * TAU / 7; d = vec(math.cos(a), 0, math.sin(a)); o = vec(-d[2], 0, d[0]); two(s, np.array([d * .03, d * .14 + o * .06 + [0, .04, 0], d * .21 + [0, .09, 0], d * .14 - o * .06 + [0, .04, 0]]), [(0, 1, 2, 3)], 'blossom', .008)
    s.blob((0, .03, 0), (.05, .04, .05), 'spirit', n=6, k=4); [s.spike((0, .04, 0), (.07 * math.cos(a), .13, .07 * math.sin(a)), .008, 'gold', n=3, steps=1) for a in np.arange(4) * TAU / 4 + .3]


@prop(F, 64, ground=None)
def BubbleAir(s):
    """A bubble with a bit of the spring in it, .35 m: a thin ring or two of light, nothing between. Glow."""
    mats(s, 99); [s.ringtube((0, 0, 0), .17, .008, 'spirit', n=12, k=3, rot=r) for r in ((0, 0, 0), (0, 70, 30))]; s.blob((-.07, .08, -.08), (.03, .02, .03), 'white', n=5, k=3); s.blob((.05, -.09, .05), .016, 'spirit', n=5, k=3)


@prop(F, 64, ground=None)
def CoinAir(s):
    """Four coins that count themselves, .4 m."""
    mats(s, 99)
    for k in range(4):
        with s.at((.03 * math.sin(k * 2), -.12 + .09 * k, .03 * math.cos(k * 2)), (14 * math.sin(k * 2), 0, 14 * math.cos(k * 3))):
            s.tube([(0, 0, 0), (0, .03, 0)], [.10, .10], 'gold', n=10); s.belt((0, .015, 0), .10, .10, .03, .006, 'brassy', n=10)


@prop(F, 64, ground=None)
def DiceAir(s):
    """A die the size of a loaf, .22 m, its corners rubbed round, never the same way up. Paint."""
    mats(s, 99); s.rubbed((0, 0, 0), (.22, .22, .22), .034, 'pad', rot=(24, 30, 12))
    with s.at((0, 0, 0), (24, 30, 12)):
        dots = {1: [(0, 0)], 2: [(-.05, -.05), (.05, .05)], 3: [(-.05, -.05), (0, 0), (.05, .05)], 5: [(-.05, -.05), (.05, .05), (-.05, .05), (.05, -.05), (0, 0)]}
        for n, m in ((1, lambda a, b: (a, .110, b)), (3, lambda a, b: (a, b, -.110)), (5, lambda a, b: (.110, a, b)), (2, lambda a, b: (-.110, a, b)), (3, lambda a, b: (a, b, .110)), (2, lambda a, b: (a, -.110, b))):
            [s.blob(m(a, b), .018, 'night', n=5, k=3) for a, b in dots[n]]


@prop(F, 64, n=3, ground=None)
def GemAir(s, i):
    """A cut stone on nothing, .3 m: 0 tall, 1 round, 2 a cluster. Crystal."""
    mats(s, 99)
    if i == 2:
        s.gem((0, 0, 0), .07, .26, 'crystal', n=5); s.gem((.09, -.03, .03), .045, .17, 'crystal', n=5, rot=(0, 0, -24)); s.gem((-.08, -.04, -.03), .04, .15, 'crystal', n=5, rot=(0, 0, 26))
    else:
        s.gem((0, 0, 0), (.08, .13)[i], (.32, .20)[i], 'crystal', n=(6, 8)[i])


@prop(F, 64, ground=None)
def LooseWand(s):
    """A wand trying itself out, .6 m, sparks off its tip. Glow."""
    mats(s, 99); s.tube([(0, 0, -.30), (0, .012, -.10), (.01, 0, .10), (0, .01, .30)], [.026, .020, .015, .009], 'dark', n=5); s.tube([(0, 0, -.31), (0, .006, -.16)], [.030, .024], 'hide', n=6); s.blob((0, 0, -.33), .034, 'brassy', n=6, k=4); s.blob((0, .01, .33), .035, 'spirit', n=6, k=4)
    [s.blob((.09 * math.sin(k * 2.1), .05 + .06 * k, .38 + .06 * math.cos(k * 1.7)), .016 - .002 * k, 'spirit', n=4, k=3) for k in range(5)]; s.slab(star(.05), .012, 'spirit', c=(0, .01, .44))


@prop(F, 64, ground=None)
def MugAir(s):
    """A glass polishing itself, a cloth going round it. Fabric."""
    mats(s, 99); s.tube([(0, -.10, 0), (0, .10, 0)], [.062, .075], 'glass', n=8); s.belt((0, .10, 0), .075, .075, .014, .006, 'white', n=8); s.ringtube((.09, 0, 0), .045, .010, 'glass', n=7, k=3, rot=(0, 0, 0), arc=240); s.sheet(lambda u, v: vec(.11 * math.cos(TAU * (.15 + .5 * u)), -.09 + .16 * v + .03 * math.sin(u * 9), .11 * math.sin(TAU * (.15 + .5 * u))), 5, 2, .012, 'cloth')


@prop(F, 64, n=2, ground=None)
def NoteAir(s, i):
    """A note somebody played, .35 m, still sounding: 0 one, 1 a pair joined. Glow."""
    mats(s, 99)
    for x in ((0,), (-.09, .09))[i]:
        s.blob((x - .03, -.13, 0), (.055, .040, .030), 'spirit', n=7, k=4, rot=(0, 0, 24)); s.box((x + .018, .03, 0), (.018, .32, .018), 'spirit')
    if i:
        s.box((.018, .18, 0), (.20, .045, .020), 'spirit', rot=(0, 0, 8))
    else:
        s.tube(bend([(.02, .19, 0), (.08, .13, 0), (.09, .05, 0)], 4), [.018, .016, .012, .010, .004], 'spirit', n=4)


@prop(F, 64, ground=None)
def PageAir(s):
    """A page on its way somewhere, .35 m, bent by the air."""
    mats(s, 99); V = [(-.12 + .24 * u, .05 * math.sin(3 * v + u), -.16 + .32 * v) for v in np.linspace(0, 1, 4) for u in (0, .5, 1)]; f = [(3 * a + b, 3 * a + b + 1, 3 * a + b + 4, 3 * a + b + 3) for a in range(3) for b in range(2)]; two(s, V, f, 'page', .006)
    [s.box((0, .05 * math.sin(3 * v + .5) + .006, -.16 + .32 * v), (.17 if k % 3 else .11, .004, .012), 'night') for k, v in enumerate(np.linspace(.15, .85, 6))]


@prop(F, 64, ground=None)
def PlateAir(s):
    """A painted plate finding its own way to the table, .3 m. Paint."""
    mats(s, 99); s.lathe([(.02, 0), (.09, .004), (.15, .035), (.145, .045), (.09, .018), (.0, .014)], 'white', n=12); s.belt((0, .038, 0), .148, .148, .014, .003, 'pad', n=12); s.slab(star(.06, 6, .5), .006, 'pad', c=(0, .020, 0), rot=(90, 0, 0))


@prop(F, 64, ground=None)
def TicketAir(s):
    """A string of tickets, .8 m, on its way to the next person. Paint."""
    mats(s, 99); p = lambda t: vec(-.40 + .80 * t, .09 * math.sin(t * 7), .10 * math.sin(t * 5))
    for k in range(5):
        a, b = p(k / 5 + .012), p((k + 1) / 5 - .012); two(s, np.array([a + [0, 0, -.05], b + [0, 0, -.05], b + [0, 0, .05], a + [0, 0, .05]]), [(0, 1, 2, 3)], ('pad', 'page')[k % 2], .006); s.slab(star(.022), .005, ('page', 'pad')[k % 2], c=(a + b) / 2 + [0, .006, 0], rot=(90, 0, 0))


@prop(F, 64, ground=None)
def TowelAir(s):
    """A towel holding itself out for you, .9 m wide. Fabric, Paint."""
    mats(s, 99); g = lambda u, v: vec(-.45 + .90 * u, .55 - .95 * v, .07 * math.sin(u * 8) * (.3 + v)); [s.sheet(lambda u, v, a=a, b=b: g(u, a + (b - a) * v), 6, n, .02, m) for a, b, n, m in ((0, .78, 3, 'cloth'), (.78, .86, 1, 'pad'), (.86, 1, 1, 'cloth'))]


@prop(F, 64, ground=None)
def WaterSpill(s):
    """Water coming over an edge, 1.6 m wide, .55 down, its foot white. It comes towards +z. Glow."""
    mats(s, 99); n = 6; V = [(-.8 + 1.6 * k / n, y + .02 * math.sin(k * 2.3), z + .03 * math.sin(k * 1.9)) for y, z in ((.02, -.30), (.0, .02), (-.16, .14), (-.55, .20)) for k in range(n + 1)]; f = [(r * (n + 1) + k, (r + 1) * (n + 1) + k, (r + 1) * (n + 1) + k + 1, r * (n + 1) + k + 1) for r in range(3) for k in range(n)]; two(s, V, f, 'spirit', .02); [s.blob((-.7 + .24 * k, -.52, .26 + .05 * math.sin(k * 3)), (.13, .06, .10), 'white', n=6, k=3) for k in range(7)]


# ------------------------------------------------------------------ out of doors
@prop(F, 128, ground=None)
def WagonBalloon(s):
    """A wagon that found another way west: a prairie wagon's bed hung under a patchwork balloon, 12 m to the top. Floor at y 0 (3.2 x 1.7 inside), its gate at -z. Fabric, Paint, Glow."""
    mats(s, 99); H = 7.6; R = 3.7; n = 12; prof = [(-3.9, .75), (-2.9, 1.75), (-1.5, 3.0), (0, 3.7), (1.5, 3.45), (2.7, 2.35), (3.45, .9), (3.6, .05)]
    for k in range(n):                          # gores of three cloths, seams of rope
        a0, a1 = k * TAU / n, (k + 1) * TAU / n; V = [(r * math.cos(a), H + y, r * math.sin(a)) for y, r in prof for a in (a0, a1)]
        for j in range(len(prof) - 1):
            q = [V[2 * j], V[2 * j + 2], V[2 * j + 3], V[2 * j + 1]]; s.mesh(np.array(q), [(0, 1, 2, 3)], ('cloth', 'pad', 'white', 'cloth', 'page', 'pad')[(k + (j in (2, 3))) % 6], orient=False)
        if k % 2 == 0:
            s.tube([(r * 1.01 * math.cos(a0), H + y, r * 1.01 * math.sin(a0)) for y, r in prof], .035, 'rope', n=3)
    s.rings([s.ring((0, y, 0), r, r, n) for y, r in ((H - 3.9, .75), (H - 3.9, .60), (H - 3.2, 1.2))], 'night', cap0=False, cap1=False); [s.belt((0, H + y, 0), r + .02, r + .02, .16, .02, 'gold', n=n) for y, r in ((-2.9, 1.77), (0, 3.7))]; s.slab(star(.55), .06, 'gold', c=(0, H + .1, -3.74)); s.blob((0, H + 3.7, 0), .16, 'gold', n=6, k=4)
    for q in (-1, 1):                           # ropes down to the wagon
        for z in (-1, 1):
            s.tube([(q * .55, H - 3.8, z * .45), (q * .80, .95, z * 1.6)], .028, 'rope', n=4); s.tube([(q * 1.70, H - 2.9, z * .55), (q * .86, 1.0, z * .9)], .022, 'rope', n=3)
    s.box((0, -.06, 0), (1.9, .12, 3.4), 'plank'); s.box((0, -.20, 0), (1.5, .16, 3.0), 'wood'); [s.box((q * .92, .48, 0), (.07, .96, 3.4), 'plank', rot=(0, 0, -q * 5)) for q in (-1, 1)]; s.box((0, .48, 1.68), (1.8, .96, .07), 'plank', rot=(5, 0, 0)); [s.box((q * .66, .48, -1.68), (.52, .96, .07), 'plank') for q in (-1, 1)]; [s.box((q * .97, .99, 0), (.10, .08, 3.5), 'pad') for q in (-1, 1)]
    for q in (-1, 1):                           # its wheels, kept for old times' sake
        for z in (-1.15, 1.15):
            s.ringtube((q * 1.10, -.20, z), .55, .05, 'pad', n=12, k=4, rot=(0, 90, 0)); [s.tube([(q * 1.10, -.20, z), (q * 1.10, -.20 + .53 * math.sin(a), z + .53 * math.cos(a))], .028, 'wood', n=3) for a in np.arange(6) * TAU / 6]; s.blob((q * 1.12, -.20, z), .09, 'iron', n=6, k=4)
    s.box((0, .42, 1.30), (1.6, .12, .46), 'plank'); cushion(s, (0, .52, 1.30), 1.5, .14, .44, 'cloth'); [lantern(s, (q * .98, 1.0, -1.72), .34) for q in (-1, 1)]; s.tube([(0, 2.5, 0), (0, 2.9, 0)], [.24, .30], 'brassy', n=8); s.blob((0, 3.2, 0), (.18, .40, .18), 'spirit', n=6, k=5); [s.tube([(q * .55, 3.7, z * .45), (0, 2.8, 0)], .02, 'iron', n=3) for q in (-1, 1) for z in (-1, 1)]
    [s.blob((q * 1.14, .42, z), (.16, .26, .20), m, n=6, k=4) for q, z, m in ((-1, -.3, 'sandy'), (-1, .3, 'sandy'), (1, .1, 'sandy'))]


@prop(F, 64, ground=None)
def WaterTower(s):
    """The town's water, 8.5 m: a tank on four braced legs with a star on it, a cone of shingles, a ladder and a spout over the drop. Paint, @Roof, Glow."""
    mats(s, 99); H = 4.6
    for a in (-1, 1):
        for b in (-1, 1):
            s.tube([(a * 1.75, -.1, b * 1.75), (a * 1.25, H, b * 1.25)], [.17, .14], 'pole', n=6)
        for k in (0, 1):
            y0, y1 = .25 + 2.1 * k, .25 + 2.1 * (k + 1); w0, w1 = 1.75 - .5 * y0 / H, 1.75 - .5 * y1 / H
            for q in (-1, 1):
                s.tube([(-q * w0, y0, a * w0), (q * w1, y1, a * w1)], .05, 'pole', n=4) if q == (-1) ** k else s.tube([(a * w0, y0, q * w0), (a * w1, y1, -q * w1)], .05, 'pole', n=4)
            s.box((0, y1, a * w1), (2 * w1, .14, .12), 'twood'); s.box((a * w1, y1, 0), (.12, .14, 2 * w1), 'twood')
    s.tube([(0, H, 0), (0, H + .16, 0)], [1.95, 1.95], 'plank', n=14); s.rings([s.ring((0, y, 0), r, r, 14) for y, r in ((H + .16, 1.62), (H + 1.5, 1.70), (H + 2.7, 1.62))], 'plank', cap0=False, cap1=False); [s.belt((0, H + y, 0), r, r, .09, .03, 'iron', n=14) for y, r in ((.45, 1.66), (1.4, 1.71), (2.35, 1.66))]
    s.slab(star(.55), .05, 'pad', c=(0, H + 1.45, -1.74)); s.rings([s.ring((0, y, 0), r, r, 14) for y, r in ((H + 2.62, 1.95), (H + 2.70, 1.95), (H + 3.9, .05))], 'troof', cap0=False, cap1=False); s.blob((0, H + 3.95, 0), .12, 'gold', n=6, k=4)
    [s.tube([(q * .24, 0, -2.20), (q * .24, H + 2.4, -1.80)], .035, 'pole', n=4) for q in (-1, 1)]; [s.box((0, .3 + .42 * k, -2.18 + .4 * (.3 + .42 * k) / (H + 2.4)), (.46, .045, .045), 'wood') for k in range(16)]; s.tube([(1.5, H + .5, 0), (2.3, H + .35, 0), (2.7, H - .5, 0)], [.10, .10, .13], 'tin', n=7); [s.blob((2.72, H - .8 - .55 * k, 0), (.05, .09, .05), 'spirit', n=5, k=3) for k in range(5)]; lantern(s, (1.35, 1.6, -1.6), .34)


@prop(F, 64, ground=None)
def WindPump(s):
    """A wind pump's tower, 9 m, its tail to -z, and the trough it fills; the wheel (WindVanes) hangs at (0, 9, .75), facing +z. Paint."""
    mats(s, 99); H = 8.7
    for a in (-1, 1):
        for b in (-1, 1):
            s.tube([(a * 1.25, -.1, b * 1.25), (a * .16, H, b * .16)], [.09, .06], 'pole', n=5)
        for k in range(4):
            y0, y1 = 2.0 * k + .2, 2.0 * (k + 1) + .2; w0, w1 = 1.25 - 1.09 * y0 / H, 1.25 - 1.09 * y1 / H; s.box((0, y1, a * w1), (2 * w1, .08, .06), 'wood'); s.box((a * w1, y1, 0), (.06, .08, 2 * w1), 'wood'); s.tube([(-w0, y0, a * w0), (w1, y1, a * w1)], .025, 'iron', n=3); s.tube([(a * w0, y0, w0), (a * w1, y1, -w1)], .025, 'iron', n=3)
    s.tube([(0, H - .1, 0), (0, H + .5, 0)], [.14, .12], 'iron', n=6); s.tube([(0, 9.0, .72), (0, 9.0, -1.4)], .06, 'iron', n=5); s.slab([(-.1, -.35), (.9, -.55), (.7, 0), (.9, .55), (-.1, .35)], .04, 'pad', c=(0, 9.0, -1.5), rot=(0, 90, 0)); s.slab(star(.24), .05, 'gold', c=(.04, 9.0, -1.85), rot=(0, 90, 0)); s.tube([(0, .4, 0), (0, H - .2, 0)], .03, 'iron', n=4)
    s.tube([(0, .1, 0), (0, .75, 0)], [.13, .11], 'rustm', n=7); s.tube([(0, .62, 0), (0, .62, .9), (0, .5, 1.0)], .05, 'rustm', n=5); s.box((0, .28, 1.5), (1.9, .10, .80), 'plank'); [s.box((0, .42, 1.5 + q * .40), (1.9, .38, .06), 'plank') for q in (-1, 1)]; [s.box((q * .95, .42, 1.5), (.06, .38, .80), 'plank') for q in (-1, 1)]; s.box((0, .52, 1.5), (1.8, .02, .74), 'glass')


@prop(F, 64, ground=None)
def WindVanes(s):
    """A wind pump's wheel, 3 m across, facing +z, turning about z. Paint."""
    mats(s, 99); s.ringtube((0, 0, 0), .52, .025, 'iron', n=12, k=3); s.ringtube((0, 0, 0), 1.18, .025, 'iron', n=16, k=3); s.tube([(0, 0, -.12), (0, 0, .10)], .10, 'iron', n=7)
    for k in range(14):
        with s.at((0, 0, 0), (0, 0, k * 360 / 14)):
            two(s, np.array([(-.07, .46, .03), (.07, .46, -.05), (.17, 1.5, -.08), (-.17, 1.5, .08)]), [(0, 1, 2, 3)], ('pad', 'white')[k % 2], .012); k % 2 or s.box((0, .55, 0), (.03, 1.1, .03), 'iron')


@prop(F, 64, ground=None)
def StarHut(s):
    """The star-watcher's hut: a drum of mud brick 3.6 m in radius with a wooden dome slit open to the north sky, a door at the south (-z) and three round windows. Slots @Adobe, @Paper, @Floor, Paint, Glow."""
    mats(s, 5); R, H, n, t = 3.6, 3.1, 24, .34; step = TAU / n; pt = lambda r, a, y: (r * math.sin(a), y, -r * math.cos(a))
    for k in range(n):                          # its wall: a way in where k is -1..0; round windows at three
        a0, a1 = (k - .5) * step, (k + .5) * step
        if k == 0:                              # over the door
            for r, m, fl in ((R, 'tadobe', 0), (R - t, 'tpaper', 1)):
                q = [pt(r, a0, 2.35), pt(r, a1, 2.35), pt(r, a1, H), pt(r, a0, H)]; s.mesh(np.array(q[::-1] if fl else q)[::-1], [(0, 1, 2, 3)], m, orient=False)
            s.mesh(np.array([pt(R, a0, 2.35), pt(R - t, a0, 2.35), pt(R - t, a1, 2.35), pt(R, a1, 2.35)]), [(0, 1, 2, 3)], 'ttrim', orient=False)
            for a, w in ((a0, 1), (a1, 0)):
                q = [pt(R, a, 0), pt(R - t, a, 0), pt(R - t, a, 2.35), pt(R, a, 2.35)]; s.mesh(np.array(q if w else q[::-1]), [(0, 1, 2, 3)], 'ttrim', orient=False)
            continue
        for r, m, fl in ((R, 'tadobe', 0), (R - t, 'tpaper', 1)):
            q = [pt(r, a0, -.3 if not fl else 0), pt(r, a1, -.3 if not fl else 0), pt(r, a1, H), pt(r, a0, H)]; s.mesh(np.array(q[::-1] if fl else q)[::-1], [(0, 1, 2, 3)], m, orient=False)
        if k in (5, 12, 19):
            a = k * step
            for r, e in ((R + .03, 1), (R - t - .03, -1)):
                with s.at(pt(r, a, 1.75), (0, -math.degrees(a), 0)):
                    s.ringtube((0, 0, 0), .42, .07, 'twood', n=12, k=4); s.slab([(.40 * math.cos(b), .40 * math.sin(b)) for b in np.linspace(0, TAU, 13)[:-1]], .02, 'glow'); s.box((0, 0, -.02 * e), (.80, .05, .05), 'wood'); s.box((0, 0, -.02 * e), (.05, .80, .05), 'wood')
        elif k % 3 == 1:
            a = k * step; p = pt(R + .02, a, H - .35); q = pt(R + .55, a, H - .35); s.tube([p, q], .09, 'pole', n=6)
    s.rings([s.ring((0, y, 0), r, r, n) for y, r in ((H - .02, R + .12), (H + .20, R + .12), (H + .20, R - t - .06), (H - .02, R - t - .06))], 'twood', cap0=False, cap1=False)
    s.rings([s.ring((0, y, 0), r, r, n) for y, r in ((.0, R - t), (.012, .0))], 'tfloor', cap0=False)
    g0 = 13                                     # the dome: ribs and boards, open where it looks north (+z) and up
    for k in range(n):
        a0, a1 = (k - .5) * step, (k + .5) * step; T = np.linspace(0, math.pi / 2, 7)
        for j in range(6):
            if k in (g0 - 2, g0 - 1, g0) and .4 < T[j] + .1 and k == g0 - 1:
                continue
            r0, r1, y0, y1 = (R - .02) * math.cos(T[j]), (R - .02) * math.cos(T[j + 1]), H + .18 + 3.0 * math.sin(T[j]), H + .18 + 3.0 * math.sin(T[j + 1])
            for d, fl, m in ((0, 0, ('pad', 'pad', 'white')[k % 3]), (.14, 1, 'plank')):
                q = [pt(r0 - d, a0, y0 - d * .6), pt(r0 - d, a1, y0 - d * .6), pt(max(r1 - d, 0), a1, y1 - d), pt(max(r1 - d, 0), a0, y1 - d)]; q = q[:3] if j == 5 else q; s.mesh(np.array(q[::-1] if fl else q)[::-1], [tuple(range(len(q)))], m, orient=False)
    for k in (g0 - 1.5, g0 - .5):               # rails either side of the slit
        s.tube([pt((R + .02) * math.cos(b), k * step, H + .20 + 3.02 * math.sin(b)) for b in np.linspace(.30, math.pi / 2, 7)], .07, 'brassy', n=5)
    s.blob((0, H + 3.25, 0), .16, 'gold', n=7, k=5); s.slab(crescent(.30), .06, 'gold', c=(0, 2.75, -R - .08)); [lantern(s, (q * .85, 2.0, -R - .16), .34) for q in (-1, 1)]; s.box((0, -.06, -R - .5), (1.8, .16, 1.0), 'tstone')


@prop(F, 64, ground=None)
def RopeRail(s):
    """3 m of rail along x where there's a drop: posts of peeled wood, two ropes, a lantern on every other one's top is for the hub to hang."""
    mats(s, 99); [s.tube([(x, -.25, 0), (x, 1.10, 0)], [.07, .06], 'pole', n=6) or s.blob((x, 1.13, 0), (.075, .05, .075), 'twood', n=6, k=3) for x in (-1.5, 0)]; [s.tube([(x, h - .07 * math.sin((x % 1.5) / 1.5 * math.pi), 0) for x in np.linspace(-1.5, 1.5, 9)], .028, 'rope', n=4) for h in (.98, .52)]


@prop(F, 64, ground=None)
def LanternLine(s):
    """Lanterns on a line between two houses, 9 m along x, sagging .9: nine of them, paper and tin. Glow, Paint."""
    mats(s, 99); f = lambda t: -.9 * (1 - (2 * t - 1) ** 2); s.tube([(-4.5 + 9 * t, f(t), 0) for t in np.linspace(0, 1, 13)], .018, 'rope', n=3)
    for k in range(9):
        t = (k + .5) / 9; x, y = -4.5 + 9 * t, f(t)
        if k % 3 == 1:
            s.rings([s.ring((x, y + h, 0), r, r, 7) for h, r in ((-.56, .06), (-.46, .15), (-.30, .19), (-.16, .13), (-.10, .05))], 'spirit'); s.belt((x, y - .12, 0), .08, .08, .04, .01, 'pad', n=7)
        else:
            lantern(s, (x, y - .44, 0), .34, 'lampg'); s.tube([(x, y, 0), (x, y - .10, 0)], .012, 'iron', n=3)


@prop(F, 64, ground=None)
def LongLine(s):
    """Lanterns all the way from the roofs to the steamer: 18.9 m along x, falling 2.4 and sagging 2, sixteen of them. Glow, Paint."""
    mats(s, 99); f = lambda t: -2.4 * t - 2.0 * (1 - (2 * t - 1) ** 2); s.tube([(18.9 * t, f(t), 0) for t in np.linspace(0, 1, 19)], .022, 'rope', n=3)
    for k in range(16):
        t = (k + .5) / 16; x, y = 18.9 * t, f(t)
        if k % 3 == 1:
            s.rings([s.ring((x, y + h, 0), r, r, 7) for h, r in ((-.66, .07), (-.54, .19), (-.35, .24), (-.18, .16), (-.10, .06))], 'spirit'); s.belt((x, y - .13, 0), .09, .09, .05, .01, 'pad', n=7)
        else:
            lantern(s, (x, y - .52, 0), .42, 'lampg'); s.tube([(x, y, 0), (x, y - .10, 0)], .012, 'iron', n=3)


@prop(F, 64)
def HeartCactus(s):
    """Two old saguaros that grew into each other: a heart 3.4 m high to stand in and have your picture taken. Leaf, Petal."""
    mats(s, 99); A = [(0, 0), (-.55, .9), (-1.15, 1.75), (-1.25, 2.55), (-.78, 3.10), (-.22, 2.95), (0, 2.45)]
    for q in (-1, 1):
        P = bend([(q * x + q * .10, y, 0) for x, y in A], 15); r = [.30 - .10 * abs(2 * t - .8) * (t > .4) for t in np.linspace(0, 1, len(P))]; r[-1] = .10; s.tube(P, r, 'leaf', n=8, section=None); [s.tube([p + [q * .0, 0, -.93 * rr], n_ + [0, 0, -.93 * rn]], .018, 'tuft', n=3) for p, n_, rr, rn in zip(P[:-1], P[1:], r[:-1], r[1:])]
        B = bend([(q * .95, 1.25, 0), (q * 1.45, 1.25, .10), (q * 1.62, 1.75, .12)], 5); s.tube(B, [.14 - .07 * (t > .9) for t in np.linspace(0, 1, len(B))], 'leaf', n=7); [[s.spike((q * x, y, z), (q * x + .13 * math.cos(a), y + .12, z + .13 * math.sin(a)), .05, 'blossom', n=4, steps=1, flat=(1, .4)) for a in np.arange(5) * TAU / 5] and s.blob((q * x, y + .06, z), .05, 'gold', n=5, k=3) for x, y, z in ((.95, 3.22, 0), (.45, 3.28, -.05), (1.62, 1.92, .12), (1.36, 2.8, -.1))]
    [s.blob((x, .06, z), (.26, .12, .22), 'sandy', n=6, k=3) for x, z in ((-.6, .3), (.5, .35), (.1, -.42), (-.45, -.3), (.65, -.25))]


@prop(F, 64, ground=None)
def BaitShed(s):
    """The ferryman's landing, now a landing on sand: a hut on stilts with a porch, 3.4 x 3, its floor at .9, a painted fish for a sign. Faces +z. @Wall, @Roof, Paint, Glow."""
    mats(s, 4); W, D, H, y = 3.0, 2.2, 2.3, .9; [s.tube([(a, -.4, b), (a, y, b)], .11, 'pole', n=6) for a in (-1.4, 0, 1.4) for b in (-1.2, .2, 1.6)]; s.box((0, y - .06, .25), (3.4, .12, 3.4), 'tdeck'); s.box((0, y - .20, 1.9), (3.4, .20, .10), 'twood')
    P = [(-W / 2, .4), (-W / 2, .4 - D + .6), (W / 2, .4 - D + .6), (W / 2, .4)]; x0, x1, z0, z1 = -W / 2, W / 2, -1.3, .4; wall(s, (x1, z1), (x0, z1), H, y, .12, [Hole('door', .8, 0, .95, 2.0), Hole('win', 2.1, .9, .8, .8)], inn='tpaper'); wall(s, (x0, z1), (x0, z0), H, y, .12, [Hole('win', .85, .9, .7, .8)], inn='tpaper'); wall(s, (x0, z0), (x1, z0), H, y, .12, [], inn='tpaper'); wall(s, (x1, z0), (x1, z1), H, y, .12, [Hole('win', .85, .9, .7, .8)], inn='tpaper')
    for q, (za, zb, ya, yb) in enumerate(((-1.7, -.35, H + .0, H + .95), (-.35, 2.0, H + .95, H - .15))):
        V = np.array([(-1.9, y + ya, za), (1.9, y + ya, za), (1.9, y + yb, zb), (-1.9, y + yb, zb)]); two(s, V[::-1], [(0, 1, 2, 3)], 'troof', .08, 'twood')
    [s.tube([(q * 1.55, y, 1.8), (q * 1.55, y + H - .1, 1.8)], .06, 'pole', n=5) for q in (-1, 1)]; [s.box((0, .18 + .24 * k, 2.6 - .28 * k), (1.2, .08, .30), 'plank') for k in range(3)]; lantern(s, (1.2, y + 1.7, 1.75), .34); s.slab([(-.5, 0), (-.2, .18), (.2, .16), (.42, .02), (.62, .20), (.62, -.20), (.42, -.02), (.2, -.14), (-.2, -.16)], .05, 'pad', c=(-.9, y + 2.02, 1.86)); [s.tube([(-1.2 + .3 * k, y, 1.2), (-1.35 + .3 * k, y + 1.9, .46)], .018, 'wood', n=3) for k in range(3)]


@prop(F, 64, ground=None)
def SandRaft(s):
    """A raft that never got its cargo off, 3.6 x 2.6: logs, a mast with a patched sail, a carpet and two crates to sit on. Fabric, @Cloth, Glow."""
    mats(s, 99); [s.tube([(-1.8 + .06 * math.sin(k * 3), .16, -1.15 + .33 * k), (1.8 + .08 * math.sin(k * 5), .16, -1.15 + .33 * k)], [.17, .16], 'pole', n=6) for k in range(8)]; [s.box((x, .34, 0), (.12, .06, 2.6), 'wood') for x in (-1.3, 1.3)]; s.box((.1, .345, 0), (2.0, .02, 1.5), 'tcloth')
    s.tube([(-1.35, .2, 0), (-1.30, 3.4, 0)], [.08, .05], 'pole', n=6); s.tube([(-1.32, 3.0, -1.0), (-1.32, 3.1, 1.0)], .04, 'pole', n=5); s.sheet(lambda u, v: vec(-1.30 + .45 * math.sin(v * 2.8) * math.sin(u * math.pi), 3.05 - 2.0 * v, -.95 + 1.9 * u), 4, 4, .02, 'cloth'); s.box((1.25, .56, -.75), (.55, .42, .50), 'plank'); s.box((1.2, .56, .80), (.50, .42, .50), 'plank'); lantern(s, (1.25, .78, -.75), .30)


# ------------------------------------------------------------------ what people hang on their walls (backs at z 0, facing +z, their middles at the origin)
def frame(s, w, h, mat='dark', t=.07, d=.05):
    [s.box((0, q * (h / 2 + t / 2), d / 2), (w + 2 * t, t, d), mat) for q in (-1, 1)]; [s.box((q * (w / 2 + t / 2), 0, d / 2), (t, h, d), mat) for q in (-1, 1)]


def patch(s, pts, z, mat):
    P = np.array([(x, y, z) for x, y in pts], float); s.mesh(P, [tuple(range(len(P)))], mat, orient=False)


@prop(F, 64, n=16, ground=None)
def WallThing(s, i):
    """Something for a bare wall: 0 a woven hanging, 1 a picture of a mesa, 2 a picture of the steamer afloat, 3 paddles and a life ring, 4 a shelf of jars and a cactus, 5 a wagon wheel with lanterns, 6 a copper sun, 7 a map of the river, 8 a great clock, 9 a shelf of books, 10 a quilt, 11 a guitar, a rope and a hat, 12 a brass trout that sings, 13 pennants, 14 a family's pictures, 15 peppers and herbs on a rack.
    @Cloth, Paint, Fabric, Glow, Leaf."""
    mats(s, 99)
    if i == 0:
        s.tube([(-1.0, 1.05, .06), (1.0, 1.05, .06)], .035, 'pole', n=5); s.sheet(lambda u, v: vec(-.85 + 1.7 * u, 1.03 - 1.95 * v, .045 + .02 * math.sin(u * 7)), 4, 2, .02, 'tcloth'); [s.box((-.80 + .16 * k, -1.02, .045), (.03, .20, .015), 'rope') for k in range(11)]; [s.blob((q * 1.02, 1.05, .06), .06, 'brassy', n=6, k=4) for q in (-1, 1)]
    elif i in (1, 2):
        frame(s, 1.7, 1.15, 'dark'); X = lambda *p: [(x * .85, y * .575) for x, y in p]
        if i == 1:
            patch(s, X((-1, -.2), (1, -.2), (1, 1), (-1, 1)), .012, 'duskb'); patch(s, X((-1, -.2), (1, -.2), (1, .35), (-1, .2)), .015, 'red'); s.slab([(.20 * math.cos(a), .20 * math.sin(a)) for a in np.linspace(0, TAU, 13)[:-1]], .01, 'gold', c=(.35, .12, .018)); patch(s, X((-.85, -.3), (-.05, -.3), (-.15, .45), (-.68, .50)), .026, 'clay'); patch(s, X((.25, -.3), (.95, -.3), (.80, .20), (.42, .16)), .026, 'rustm'); patch(s, X((-1, -1), (1, -1), (1, -.15), (.1, -.28), (-1, -.1)), .030, 'sandy'); [s.box((x * .85, y * .575, .036), (.03, .22 * k, .012), 'leafy') for x, y, k in ((-.6, -.45, 1), (.62, -.6, 1.3))]
        else:
            patch(s, X((-1, -1), (1, -1), (1, 1), (-1, 1)), .012, 'skyb'); patch(s, X((-1, -1), (1, -1), (1, -.25), (-1, -.30)), .016, 'seab'); [s.box((0, y, .024), (w, h, .012), m) for y, w, h, m in ((-.20, 1.1, .12, 'white'), (-.08, .95, .10, 'white'), (.03, .75, .10, 'white'), (.10, .30, .08, 'white'), (-.27, 1.2, .05, 'red'), (-.02, .98, .02, 'red'))]; [s.box((x, .22, .026), (.05, .26, .012), 'night') for x in (-.18, .0)]; s.blob((.12, .42, .03), (.26, .09, .015), 'page', n=8, k=3); s.slab([(.15 * math.cos(a), .15 * math.sin(a)) for a in np.linspace(0, TAU, 11)[:-1]], .012, 'red', c=(-.62, -.18, .028)); patch(s, X((-1, .28), (-.5, .55), (.1, .3), (.6, .5), (1, .3), (1, .22), (-1, .2)), .018, 'clay')
    elif i == 3:
        [s.tube([(-q * .72, -.75, .05 + .03 * (q > 0)), (q * .55, .55, .05 + .03 * (q > 0))], .028, 'wood', n=5) or s.box((q * .72, .74, .05 + .03 * (q > 0)), (.20, .62, .03), 'pad', rot=(0, 0, -q * 44)) for q in (-1, 1)]; s.ringtube((0, 0, .10), .42, .10, 'white', n=14, k=6); [s.belt((.42 * math.cos(a), .42 * math.sin(a), .10), .115, .115, .14, .008, 'pad', n=7, tilt=euler(0, 0, math.degrees(a))) for a in np.arange(4) * TAU / 4 + .4]
    elif i == 4:
        s.box((0, -.10, .14), (1.7, .05, .28), 'plank'); [s.box((q * .70, -.24, .10), (.05, .26, .20), 'wood') for q in (-1, 1)]; [jar(s, (x, -.07, .13), h, .08, m, 'brass') for x, h, m in ((-.62, .30, 'pad'), (-.38, .24, 'cloth'), (-.16, .32, 'glow'))]; s.tube([(.12, -.07, .14), (.12, .06, .14)], [.07, .10], 'clay', n=7); s.blob((.12, .17, .14), (.08, .15, .08), 'leaf', n=7, k=5); s.blob((.12, .33, .14), .035, 'pad', n=5, k=3); s.tube([(.40, -.07, .14), (.40, .10, .14)], .035, 'page', n=6); s.blob((.40, .15, .14), (.025, .05, .025), 'flame', n=5, k=3); s.box((.66, .03, .14), (.22, .20, .14), 'dark'); s.slab(star(.07), .02, 'gold', c=(.66, .03, .22))
    elif i == 5:
        s.ringtube((0, 0, .08), .78, .05, 'wood', n=18, k=4); [s.tube([(0, 0, .08), (.78 * math.cos(a), .78 * math.sin(a), .08)], .03, 'wood', n=4) for a in np.arange(8) * TAU / 8]; s.blob((0, 0, .10), (.14, .14, .10), 'iron', n=8, k=4); [lantern(s, (.78 * math.cos(a), .78 * math.sin(a) - .34, .16), .28) for a in (.25, 1.57, 2.89)]
    elif i == 6:
        s.blob((0, 0, .04), (.42, .42, .10), 'brassy', n=14, k=5)
        for k in range(16):
            a = k * TAU / 16; r = (.78, .62)[k % 2]; d = vec(math.cos(a), math.sin(a), 0); o = vec(-d[1], d[0], 0) * .07; V = np.array([d * .40 - o + [0, 0, .03], d * r + [0, 0, .02], d * .40 + o + [0, 0, .03], d * .5 + [0, 0, .06]]); s.mesh(V, [(0, 1, 3), (3, 1, 2)], ('gold', 'rustm')[k % 2], orient=False)
        [s.blob((q * .15, .08, .13), (.06, .035, .02), 'spirit', n=6, k=3) for q in (-1, 1)]; s.tube(bend([(-.16, -.12, .12), (0, -.18, .14), (.16, -.12, .12)], 5), .018, 'dark', n=4); s.spike((0, .02, .13), (0, -.06, .19), .03, 'brassy', n=4, steps=1)
    elif i == 7:
        O = [(-.95, -.55), (-.6, -.62), (-.2, -.56), (.3, -.64), (.7, -.56), (.97, -.60), (.92, -.1), (.99, .3), (.90, .62), (.4, .56), (-.1, .64), (-.6, .57), (-.98, .60), (-.92, .1)]; s.slab(O, .02, 'sandy', c=(0, 0, .02)); p = bend([(-.8, -.42, 0), (-.45, -.1, 0), (-.2, -.25, 0), (.1, .12, 0), (.42, .05, 0), (.62, .40, 0)], 12); s.tube([(x, y, .036) for x, y, _ in p], .025, 'seab', n=3); [s.slab(o, .012, m, c=(x, y, .038)) for o, m, x, y in ((star(.09), 'red', .10, .20), (crescent(.08), 'dark', -.55, .30), ([(-.10, 0), (0, .16), (.10, 0)], 'clay', .55, -.30), ([(-.08, 0), (0, .12), (.08, 0)], 'clay', .38, -.34), (star(.06, 4, .3), 'gold', -.72, -.02))]; [s.blob((x, y, .03), .035, 'brassy', n=5, k=3) for x, y in ((-.90, .52), (.86, .54), (-.88, -.48), (.90, -.52))]
    elif i == 8:
        s.tube([(0, 0, 0), (0, 0, .12)], [.55, .55], 'gold', n=16); s.slab([(.47 * math.cos(a), .47 * math.sin(a)) for a in np.linspace(0, TAU, 17)[:-1]], .02, 'page', c=(0, 0, .125)); [s.box((.40 * math.sin(a), .40 * math.cos(a), .14), (.03, .08, .012), 'night', rot=(0, 0, -math.degrees(a))) for a in np.arange(12) * TAU / 12]; s.box((.08, .10, .148), (.04, .28, .01), 'night', rot=(0, 0, -40)); s.box((-.13, .06, .150), (.03, .38, .01), 'night', rot=(0, 0, 66)); s.blob((0, 0, .15), .035, 'red', n=6, k=3); s.tube([(0, .55, .06), (0, .68, .06)], .06, 'gold', n=6); s.ringtube((0, .78, .06), .10, .022, 'gold', n=10, k=3)
    elif i == 9:
        [s.box((0, y, .14), (1.6, .05, .28), 'plank') for y in (-.35, .20)]; [s.box((q * .80, -.05, .14), (.05, .70, .28), 'plank') for q in (-1, 1)]; r = np.random.default_rng(3)
        for y in (-.32, .23):
            x = -.72
            while x < .58:
                w, h = r.uniform(.05, .09), r.uniform(.26, .38); s.box((x + w / 2, y + h / 2, .14), (w * .92, h, .20), ('pad', 'cloth', 'night', 'leafy', 'seab', 'clay')[int(r.integers(6))], rot=(0, 0, 8 if r.random() < .15 else 0)); x += w
        lantern(s, (.68, .23, .14), .30)
    elif i == 10:
        n = 6; q = 1.8 / n; M = ('pad', 'cloth', 'white', 'seab', 'gold', 'clay')
        for a in range(n):
            for b in range(n):
                x, y = -.9 + q * a, .9 - q * (b + 1); d = (a + b) % 2; P = [(x, y), (x + q, y), (x + q, y + q), (x, y + q)]; k, j = M[(a * 2 + b) % 6], M[(a + b * 3 + 2) % 6]; k2 = j if j != k else 'white'; w = lambda p: (*p, .03 + .015 * math.sin(p[0] * 5 + p[1] * 3)); T = ((0, 1, 2), (0, 2, 3)) if d else ((0, 1, 3), (1, 2, 3)); [s.mesh(np.array([w(P[c]) for c in t]), [(0, 1, 2)], m, orient=False) for t, m in zip(T, (k, k2))]
        [s.box((0, e * .93, .035), (1.92, .06, .03), 'pad') for e in (-1, 1)]; [s.box((e * .93, 0, .035), (.06, 1.8, .03), 'pad') for e in (-1, 1)]; s.tube([(-1.0, .98, .06), (1.0, .98, .06)], .03, 'pole', n=5)
    elif i == 11:
        s.box((0, .55, .03), (1.6, .14, .05), 'plank'); [s.tube([(x, .55, .04), (x, .58, .18)], .022, 'wood', n=4) for x in (-.62, 0, .62)]; s.blob((-.62, -.40, .10), (.24, .28, .07), 'clay', n=10, k=4); s.blob((-.62, -.08, .10), (.18, .20, .065), 'clay', n=10, k=4); s.box((-.62, .28, .12), (.07, .70, .04), 'dark'); s.tube([(-.62, -.24, .165), (-.62, -.24, .175)], .07, 'night', n=8); s.ringtube((0, .22, .10), .28, .03, 'rope', n=12, k=4); s.ringtube((.03, .19, .15), .26, .03, 'rope', n=12, k=4)
        with s.at((.62, .42, .14), (70, 0, 0)):
            hat(s, (0, 0, 0), .26, 'hide', 'red')
    elif i == 12:
        s.slab([(.78 * math.copysign(abs(math.cos(a)) ** .7, math.cos(a)), .42 * math.copysign(abs(math.sin(a)) ** .7, math.sin(a))) for a in np.linspace(0, TAU, 19)[:-1]], .05, 'dark', c=(0, 0, .025)); s.tube(bend([(-.50, -.06, .12), (-.2, .02, .16), (.2, .02, .16), (.45, .08, .14)], 6), [.05, .12, .16, .17, .16, .13, .10], 'brassy', n=8); [s.slab([(0, 0), (-.20, .16), (-.16, 0), (-.20, -.16)], .03, 'rustm', c=(-.50, -.06, .12)), s.slab([(0, 0), (.22, 0), (.06, .14)], .025, 'rustm', c=(-.06, .14, .16))]; s.blob((.42, .13, .23), .035, 'spirit', n=6, k=4); s.ringtube((.56, .07, .14), .055, .018, 'rustm', n=8, k=3, rot=(0, 90, 0)); s.box((0, -.30, .056), (.50, .10, .02), 'gold')
    elif i == 13:
        f = lambda t: .25 - .35 * (1 - (2 * t - 1) ** 2); s.tube([(-1.3 + 2.6 * t, f(t), .04) for t in np.linspace(0, 1, 9)], .015, 'rope', n=3)
        for k in range(9):
            t = (k + .5) / 9; x, y = -1.3 + 2.6 * t, f(t); two(s, np.array([(x - .12, y, .05), (x + .12, y, .05), (x, y - .38, .06)]), [(2, 1, 0)], ('pad', 'cloth', 'white', 'seab')[k % 4], .012)
    elif i == 14:
        for x, y, w, h, m in ((-.55, .28, .40, .50, 'page'), (-.05, .36, .44, .34, 'skyb'), (.52, .24, .42, .56, 'page'), (-.60, -.32, .46, .36, 'sandy'), (-.05, -.22, .38, .50, 'page'), (.48, -.36, .48, .34, 'duskb')):
            with s.at((x, y, 0), (0, 0, 2.5 * math.sin(x * 9 + y * 5))):
                frame(s, w, h, ('dark', 'gold', 'wood')[int(abs(x * 7 + y * 3)) % 3], .04, .04); patch(s, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], .012, m); m == 'page' and [s.blob((0, .04, .02), (.09, .10, .012), 'hide', n=7, k=3), s.blob((0, -h * .36, .02), (.14, .12, .012), 'pad', n=7, k=3), [s.spike((q * .05, .11, .02), (q * .08, .21, .02), .03, 'hide', n=4, steps=1) for q in (-1, 1)]]
    else:
        s.box((0, .55, .06), (1.7, .07, .07), 'wood')
        for k, x in enumerate(np.linspace(-.72, .72, 7)):
            if k % 2 == 0:
                [s.spike((x + .05 * math.sin(j * 2.4), .46 - .10 * j, .08 + .04 * math.cos(j * 2.4)), (x + .14 * math.sin(j * 2.4), .30 - .10 * j, .09 + .05 * math.cos(j * 2.4)), .030, 'pad' if (j + k) % 3 else 'cloth', n=4, steps=1) for j in range(8)]; s.tube([(x, .55, .08), (x, -.30, .08)], .010, 'rope', n=3)
            else:
                s.tube([(x, .55, .08), (x, .40, .08)], .010, 'rope', n=3); [s.spike((x, .40, .08), (x + .13 * math.sin(j * 1.05), -.05 - .06 * (j % 2), .08 + .05 * math.cos(j * 2)), .022, 'leaf', n=4, steps=1) for j in range(-3, 4)]


# ------------------------------------------------------------------ the river's ghost
@prop(F, 64, ground=None)
def GhostRiver(s):
    """What's left of the river: a sheet of its light over the whole bed, bank to bank, at y 0 (the hub's own place), parting round the steamer and the two places people fight. @Water."""
    mats(s, 99); ring = lambda z, r, n=22: [(r * math.cos(a), z + r * math.sin(a)) for a in np.linspace(0, TAU, n + 1)[:-1]]
    O = [(x + .5, z) for x, z in RIVER_W] + [(x - .5, z) for x, z in RIVER_E[::-1]]; O = [(max(-16.6, min(16.6, x)) if z < -80 else x, z) for x, z in O]
    hull = [(0, -46.6), (5.4, -41), (8.2, -34), (8.3, -10), (8.3, 20), (7.0, 25.6), (-7.0, 25.6), (-8.3, 20), (-8.3, -10), (-8.2, -34), (-5.4, -41)]
    panel(s, [q for q in O if q[1] < 60.4], [ring(NOON, 11.2), ring(RING, 10.6), hull], lambda x, z: (x, 0, z), 'twater', (4.2, 4.2), flip=True)


@prop(F, 64, ground=None)
def PoolDisc(s):
    """Water, a round of it 1 m in radius (it's stretched to fit). @Water."""
    mats(s, 99); n = 20; s.rings([s.ring((0, 0, 0), r, r, n) for r in (.001, .5, 1.0)], 'twater', cap0=False, cap1=False)


# ------------------------------------------------------------------ what the game puts here itself
@prop(F, 64)
def NoonPost(s):
    """The noon circle's post, 7 m: two timbers strapped together, a board for the hour (3.6 x .9, its middle at y 4.6, facing -z), a clock that's always right twice a day, a brass sun over it. Paint."""
    mats(s, 99); [s.box((q * .16, 3.0, 0), (.26, 6.2, .26), 'pole', rot=(0, 0, -q * .6), bevel=.03) for q in (-1, 1)]; [s.box((0, y, 0), (.72, .14, .36), 'iron') for y in (.5, 2.2, 3.7, 5.4)]
    for a in np.arange(7) * TAU / 7:
        s.blob((.52 * math.cos(a), .14, .52 * math.sin(a)), (.26, .20, .22), 'sandy', n=7, k=4)
    s.box((0, 4.6, -.24), (3.7, .95, .10), 'plank', bevel=.02); [s.box((0, 4.6 + q * .50, -.26), (3.86, .10, .14), 'pad') for q in (-1, 1)]; [s.box((q * 1.88, 4.6, -.26), (.10, 1.06, .14), 'pad') for q in (-1, 1)]; [s.tube([(q * 1.7, 5.1, -.2), (q * .2, 5.75, -.05)], .03, 'iron', n=4) for q in (-1, 1)]
    s.tube([(0, 6.35, -.16), (0, 6.35, .16)], [.62, .62], 'wood', n=16); s.slab([(.54 * math.cos(a), .54 * math.sin(a)) for a in np.linspace(0, TAU, 17)[:-1]], .03, 'page', c=(0, 6.35, -.175)); [s.box((.45 * math.sin(a), 6.35 + .45 * math.cos(a), -.20), (.035, .10, .02), 'night', rot=(0, 0, -math.degrees(a))) for a in np.arange(12) * TAU / 12]; s.box((0, 6.52, -.205), (.05, .36, .02), 'night'); s.box((.02, 6.57, -.215), (.03, .44, .015), 'red', rot=(0, 0, -3)); s.ringtube((0, 6.35, -.18), .58, .05, 'brassy', n=16, k=4)
    for k in range(9):
        a = math.pi * k / 8; s.spike((.62 * math.cos(a), 6.35 + .62 * math.sin(a), 0), ((.98 if k % 2 else 1.22) * math.cos(a), 6.35 + (.98 if k % 2 else 1.22) * math.sin(a), 0), .08, 'gold', n=4, steps=1, flat=(1, .5))
    lantern(s, (-1.7, 3.55, -.30), .42); lantern(s, (1.7, 3.55, -.30), .42)


@prop(F, 64, ground=None)
def NoonSun(s):
    """High noon itself: a sun with a hard stare, 6 m across, hung over the circle while it lasts. Glow."""
    mats(s, 99)
    for f in (1, -1):                           # a face to either side
        with s.at((0, 0, 0), (0, 0 if f > 0 else 180, 0)):
            s.blob((0, 0, .10), (1.45, 1.45, .55), 'spirit', n=16, k=7); [s.box((q * .52, .34, .62), (.52, .16, .10), 'rustm', rot=(0, 0, q * 16)) for q in (-1, 1)]; [s.blob((q * .50, .12, .62), (.18, .10, .06), 'white', n=7, k=3) for q in (-1, 1)]; [s.blob((q * .48, .11, .68), (.07, .08, .03), 'night', n=6, k=3) for q in (-1, 1)]; s.tube(bend([(-.45, -.48, .56), (0, -.40, .66), (.45, -.48, .56)], 6), .05, 'rustm', n=4)
    for k in range(16):
        a = k * TAU / 16; d = vec(math.cos(a), math.sin(a), 0); s.spike(d * 1.40, d * (3.0 if k % 2 == 0 else 2.2), .30 if k % 2 == 0 else .22, 'gold' if k % 2 else 'spirit', n=4, steps=2, flat=(1, .6), curl=(.18 * -d[1], .18 * d[0], 0))


# ------------------------------------------------------------------ what lines and lamps are tied up with (lay_hang.py)
@prop(F, 16, n=2, ground=None)
def Tie(s, i):
    """0 a metre of rope along z, from 0; 1 what it's made fast to at the far end: a horseshoe nail and a turn or two of the rope, its back at z 0."""
    mats(s, 99)
    if i == 0:
        s.tube([(0, 0, 0), (0, 0, 1)], .013, 'rope', n=4, cap0=False, cap1=False)
    else:
        s.tube([(0, 0, .02), (0, 0, -.045), (0, .012, -.062)], [.013, .011, .016], 'rustm', n=5); s.ringtube((0, 0, -.022), .022, .011, 'rope', n=8, k=4); s.tube([(0, -.018, -.022), (.014, -.075, -.026)], [.010, .004], 'rope', n=4)
