"""Fire, ice and storm: three classrooms' worth of heat, cold and noise (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop

FORGE = Wear(wood='#7a3f2c', dark='#2f2026', cloth='#c83a20', cloth2='#ff9a2a', trim='#ffd070', metal='#ffb040', motif='bolt', glow='#ff9a40', accent='#ff5a2a', leaf='#8a9a3a', stone='#6a5560', paint='#ffe0b0')
FROST = Wear(wood='#8aa8c8', dark='#4a6a94', cloth='#5ab0e0', cloth2='#e8f6ff', trim='#ffffff', metal='#d8f0ff', motif='snow', motif_size=.17, motif_color='#e8faff', glow='#b8f0ff', accent='#5a8ae0', leaf='#6ab8a8', stone='#c8e0f4', paint='#f4fbff')
GALE = Wear(wood='#4a4a7a', dark='#26244a', cloth='#5a4ac0', cloth2='#ffd84a', trim='#ffe88a', metal='#e89a50', motif='bolt', motif_size=.18, motif_color='#ffe070', glow='#d8c8ff', accent='#8a7aff', leaf='#5a9a8a', stone='#8a88b0', paint='#e8e4ff')
BOLT = [(-.10, 1), (.52, 1), (.16, .22), (.60, .22), (-.34, -1), (-.06, -.14), (-.52, -.14)]


@prop('Hall', sit=[(0, .02, 0, .52)], solid=.85)
def AnvilStool(s):
    """An anvil with a cushion on, still warm."""
    FORGE.on(s); s.paint('hot', 'glow', C('#ff7a20'), hot=C('#ffe070'), cool=C('#b82a10')); turned(s, [(.21, 0), (.215, .03), (.19, .05), (.19, .20), (.205, .22)], 'planky', n=16); [s.belt((0, y, 0), .188, .188, .03, .016, 'iron', n=16) for y in (.075, .18)]; block(s, (0, .245, 0), (.36, .05, .26), 'iron', .012); board(s, [(-.12, 0), (.12, 0), (.08, .05), (.08, .11), (.17, .17), (-.17, .17), (-.08, .11), (-.08, .05)], .17, 'iron', (0, .26, 0), bevel=.012); block(s, (0, .445, 0), (.46, .06, .22), 'steel', .012); s.tube([(.22, .445, 0), (.34, .452, 0), (.46, .462, 0)], [.070, .050, .010], 'steel', n=9, crease=60); s.tube([(.38, .456, 0), (.455, .462, 0)], [.043, .012], 'hot', n=8); j = cushion(s, (-.01, .505, 0), (.40, .08, .28), 'cloth2', power=4.0, pipe='pipe', button='gold'); s.fx('sparks', (.42, .48, 0), n=5, spread=.05, rise=.45); s.fx('halo', (.42, .47, 0), size=.7, alpha=.40)


@prop('Hall', n=2, sit=[(0, .02, 0, .49)], solid=.88)
def EmberChair(s, i):
    """An armchair forged, not upholstered, with coals under the seat to keep you warm."""
    FORGE.on(s); s.paint('coal', 'glow', C('#ff6a1a'), hot=C('#ffd860'), cool=C('#8a1a10'), glow=.8); s.paint('emb', 'velvet', C(('#c83a20', '#e88a1a')[i]), motif='diamonds', motif_size=.14, motif_color=('#e85a2a', '#ffb040')[i]); w, d = .74, .68; legs(s, w * .88, d * .86, .30, .030, style='claw', mat='iron', foot_mat='gold'); block(s, (0, .29, 0), (w, .05, d), 'iron', .014); r = np.random.default_rng(i); [boulder(s, (r.uniform(-.27, .27), .335, r.uniform(-.24, .24)), r.uniform(.05, .08), 'coal', k, 7, 5) for k in range(12)]; [s.tube([(-w * .47, .39, z), (w * .47, .39, z)], .012, 'iron', n=5) for z in np.linspace(-.26, .26, 7)]; [s.tube([(q * w * .46, .30, z), (q * w * .46, .42, z)], .022, 'iron', n=6) for q in (-1, 1) for z in (-.30, .30)]; [s.tube([(q * w * .46, .40, -.30), (q * w * .46, .40, .30)], .016, 'iron', n=6) for q in (-1, 1)]; cushion(s, (0, .455, .02), (.62, .12, .58), 'emb', power=4., pipe='pipe', button='gold')
    P = (sized(FLAMES, .33, .40), sized(loop([(-1, -.9), (1, -.9), (.9, .3), (.5, .9), (0, 1.1), (-.5, .9), (-.9, .3)], 2), .32, .38))[i]
    with s.at((0, .88, -.30), (-9, 0, 0)):
        pad(s, [(x * .80, y * .80) for x, y in P], .07, 'emb', plump=.04, back='iron'); s.tube([(x, y, 0) for x, y in P] + [(P[0][0], P[0][1], 0)], .017, 'iron', n=6, crease=80); [s.tube([(x * .78, y * .78, 0), (x, y, 0)], .012, 'gold', n=5) for x, y in P[::3]]
    for q in (-1, 1):
        cane(s, [(q * .30, .28, -.30), (q * .27, .50, -.31), (q * .19, .74, -.295)], .018, 'iron', 6, 6); cane(s, [(q * .34, .40, .30), (q * .40, .62, .30), (q * .38, .70, .10), (q * .30, .70, -.30)], .020, 'iron', 9, 7); j = s.joint('Torch%d' % (q > 0), (q * .40, .66, .28)); turned(s, [(.018, .64), (.045, .68), (.052, .72), (.035, .72)], 'gold', (q * .395, 0, .28), n=9); s.fx('flame', (q * .395, .74, .28), size=.15)
    s.fx('halo', (0, .34, .2), size=1.3, alpha=.40); s.fx('sparks', (0, .40, .1), n=5, spread=.28, rise=.6)


@prop('Hall', solid=.6)
def SalamanderLamp(s):
    """A salamander wound round an iron post, breathing the light."""
    FORGE.on(s); s.paint('sal', 'scales', C('#f0641e')); s.paint('salb', 'plain', C('#ffd070')); s.paint('bowlg', 'glow', C('#ffb040'), hot=C('#fff4b0')); turned(s, [(.24, 0), (.25, .03), (.15, .07), (.055, .10)], 'iron', n=16); s.tube([(0, .08, 0), (0, 1.40, 0)], .034, 'iron', n=9); [s.belt((0, y, 0), .034, .034, .05, .012, 'gold', n=9) for y in (.14, .78, 1.34)]; turned(s, [(.05, 1.38), (.13, 1.46), (.205, 1.56), (.21, 1.59), (.18, 1.58), (.10, 1.50), (0, 1.49)], 'iron', n=18); ball(s, (0, 1.55, 0), (.165, .05, .165), 'bowlg', n=14, k=6); T = np.linspace(0, 1, 30); P = [(math.sin(TAU * 2.1 * t + 2.2) * (.075 + .02 * t), .10 + 1.02 * t, math.cos(TAU * 2.1 * t + 2.2) * (.075 + .02 * t)) for t in T]; s.tube(P, [(0, .008), (.35, .034), (.75, .060), (1, .050)], 'sal', n=10, crease=80); h = s.joint('Head', P[-1]); s.look(h, 4.0, 40, 16); s.move(h, 4.4, None, rx=[0, 7, -3, 5], ry=[0, 14, 0, -12]); e = np.array(P[-1])
    with s.at(e, (0, 0, 0), bone=h):
        s.tube([(0, -.02, 0), (0, .06, .05), (0, .10, .13)], [.052, .052, .058], 'sal', n=10, crease=80); ball(s, (0, .115, .17), (.070, .052, .085), 'sal', n=12, k=7); ball(s, (0, .098, .235), (.050, .030, .050), 'sal', n=10, k=6); [ball(s, (q * .045, .150, .160), .024, 'salb', n=8, k=5) for q in (-1, 1)]; [ball(s, (q * .054, .154, .176), .012, 'ink', n=6, k=4) for q in (-1, 1)]; [blade(s, (0, .14 - .05 * k, .10 - .07 * k), (0, .23 - .05 * k, .04 - .08 * k), .06, 'cloth2', .1, n=2) for k in range(2)]; s.fx('flame', (0, .10, .30), size=.16); s.fx('smoke', (0, .16, .30), n=2, rise=.4, size=.12, spread=.02)
    for k, (t, q) in enumerate(((20, 1), (20, -1), (12, 1), (12, -1))):
        p = np.array(P[t]); a = math.atan2(p[0], p[2]) + q * .9; s.tube([p, p + np.array([math.sin(a), .1, math.cos(a)]) * .09, (math.sin(a + q * .7) * .040, p[1] + .05, math.cos(a + q * .7) * .040)], [.022, .017, .014], 'sal', n=6)
    s.fx('flame', (0, 1.62, 0), size=.42); s.fx('flame', (.07, 1.60, .05), size=.26, life=.66); s.fx('flame', (-.07, 1.60, .03), size=.24, life=.58); lit(s, (0, 1.68, 0), 2.1, alpha=.46); s.fx('sparks', (0, 1.6, 0), n=6, spread=.14, rise=.9)


@prop('Hall', solid=.85)
def BellowsBeast(s):
    """A pair of bellows who has been fed up of being picked up, and stands by the fire puffing on his own."""
    FORGE.on(s); O = loop([(0, -.42), (.20, -.34), (.34, -.06), (.28, .24), (.10, .36), (0, .38), (-.10, .36), (-.28, .24), (-.34, -.06), (-.20, -.34)], 2); y0 = .34; [s.tube([(x, .33, z), (x * 1.2, .12, z * 1.12), (x * 1.2, .03, z * 1.2)], [.042, .032, .032], 'iron', n=7) for x in (-.17, .17) for z in (-.20, .16)]; [ball(s, (x * 1.2, .030, z * 1.2 + .03), (.052, .030, .070), 'iron', n=8, k=5) for x in (-.17, .17) for z in (-.20, .16)]; board(s, [(x, -z) for x, z in O], .05, 'woodx', (0, y0, 0), (90, 0, 0), .012); j = s.joint('Puff', (0, y0, -.38)); s.move(j, 2.6, None, rx=[-4, -17, -8, 0]); n = len(O)
    ring = lambda k, y: [(x * k, y, z * k + (1 - k) * -.02) for x, z in O]; s.rings([ring(k, y0 + y) for k, y in ((.95, .0), (1.03, .05), (.86, .09), (1.03, .13), (.86, .17), (1.03, .21), (.95, .26))], 'leather', cap0=False, cap1=False, crease=30, bone=lambda p: [('Puff', float(np.clip((p[1] - y0) / .26, 0, 1)))]); board(s, [(x, -z) for x, z in O], .05, 'woodx', (0, y0 + .26, 0), (90, 0, 0), .012, bone=j)
    s.tube([(0, y0 + .02, .34), (0, y0 + .05, .50), (0, y0 + .05, .66)], [.075, .050, .034], 'gold', n=10, crease=60); s.tube([(0, y0 + .05, .64), (0, y0 + .05, .67)], .044, 'gold', n=10)
    with s.at((0, y0 + .29, .16), bone=j):
        [ball(s, (q * .10, .035, .02), .062, 'eyew', n=10, k=6) for q in (-1, 1)]; [ball(s, (q * .105, .045, .066), .030, 'ink', n=8, k=5) for q in (-1, 1)]; [s.tube([(q * .035, .070, .046), (q * .10, .094, .046), (q * .165, .060, .025)], [.014, .020, .012], 'iron', n=5) for q in (-1, 1)]
    t = s.joint('Handle', (0, y0 + .26, -.36), 'Puff'); wag(s, t, 'ry', 12, 1.6); s.tube([(0, y0 + .26, -.34), (0, y0 + .32, -.52), (0, y0 + .36, -.62)], [.030, .024, .034], 'darkz', n=7, bone=t); s.fx('smoke', (0, y0 + .05, .72), n=4, rise=.5, spread=.05, size=.22); s.fx('sparks', (0, y0 + .05, .70), n=6, spread=.16, rise=.4)


@prop('Hall', sit=[(-.40, .05, 0, .50), (.40, .05, 0, .50)], solid=.9)
def BearSofa(s):
    """A polar bear lying down, who's happy to be a sofa till spring. His breath smokes."""
    FROST.on(s); fur(s, 'bearw', '#f4f8ff', freq=11.); s.paint('muzzle', 'fur', C('#e0ecf8')); b = s.joint('Body', (0, 0, 0)); breathe(s, b, 5.6, .035); s.move(b, 5.6, None, tall=[1, 1.03, 1.02, .99])
    with s.at((0, 0, 0), bone=b):
        ball(s, (0, .30, -.26), (.92, .40, .34), 'bearw', n=20, k=10, power=2.6); ball(s, (0, .24, .05), (.86, .24, .46), 'bearw', n=20, k=8, power=3.0); ball(s, (-.72, .32, -.10), (.34, .34, .42), 'bearw', n=14, k=8); [cushion(s, (x, .455, .12), (.66, .15, .62), 'cloth', name='Seat%d' % k, power=3.6, pipe='pipe', button='silver') for k, x in enumerate((-.38, .36))]; ball(s, (0, .60, -.34), (.86, .30, .22), 'bearw', n=20, k=8, power=2.8)
        [(ball(s, (x, .11, z), (.17, .11, .22), 'bearw', n=11, k=6), [ball(s, (x + t, .06, z + .19), .034, 'nose', n=6, k=4) for t in (-.07, 0, .07)]) for x, z in ((-.70, .42), (.62, .44))]; ball(s, (-1.02, .36, -.26), .10, 'bearw', n=9, k=6)
    h = head(s, (.88, .30, .20), .30, 'bearw', 'muzzle', 'round', '#3a6ab0', parent='Body', name='Head', sleepy=.45, face=24, turn=(34, 12), snout_=1.15, ear=.9); s.fx('steam', (1.02, .44, .62), 'Head', n=3, rise=.3, size=.14); s.fx('zzz', (1.0, .95, .3), n=2, near=-3.0); s.fx('snow', (0, 1.2, 0), n=8, spread=.9, rise=1.0)


@prop('Hall', solid=.5)
def IceLantern(s):
    """A lantern of ice with the light frozen in; it drips, and the drips freeze."""
    FROST.on(s); s.paint('ice', 'glass', C('#a8e0ff'), glow=.35); s.paint('core', 'glow', C('#a0f0ff'), hot=C('#ffffff'), cool=C('#4aa0e8')); boulder(s, (0, .05, 0), (.26, .11, .24), 'paint', 3); cane(s, [(0, .05, 0), (.03, .60, 0), (-.02, 1.10, 0), (0, 1.36, 0)], [(0, .060), (.5, .040), (1, .045)], 'ice', 8, 7); board(s, sized(star(1, .55, 6), .14), .05, 'ice', (0, 1.38, 0), (90, 0, 0), .010); j = s.joint('Core', (0, 1.42, 0)); breathe(s, j, 3.0, .05); s.loft([((0, 1.40, 0), .05, .05), ((0, 1.52, 0), .095, .095), ((0, 1.72, 0), .060, .060), ((0, 1.80, 0), .012, .012)], 'core', n=6, crease=20, bone=j)
    for k in range(6):
        a = TAU * k / 6; d = np.array([math.sin(a), 0, math.cos(a)]); s.tube([d * .125 + [0, 1.37, 0], d * .150 + [0, 1.58, 0], d * .115 + [0, 1.86, 0]], [.026, .022, .016], 'ice', n=5, crease=30); s.tube([d * .13 + [0, 1.37, 0], d * .135 + [0, 1.24 - .05 * (k % 2), 0]], [.020, .002], 'ice', n=5, crease=30)
    s.rings([s.ring((0, y, 0), q, q, 6) for y, q in ((1.84, .14), (1.88, .17), (1.96, .09), (2.06, .015))], 'ice', crease=20); [s.tube([(math.sin(a) * .135, 1.88, math.cos(a) * .135), (math.sin(a) * .150, 1.76 - .03 * (k % 2), math.cos(a) * .150)], [.020, .002], 'ice', n=5, crease=30) for k, a in enumerate(np.linspace(0, TAU, 13)[:-1])]; lit(s, (0, 1.60, 0), 2.0, alpha=.44, colour='#a8f0ff'); s.fx('snow', (0, 1.7, 0), n=6, spread=.40, rise=1.4); s.fx('drips', (.12, 1.2, .06), n=1, rise=1.1); s.fx('sparkle', (0, 1.6, 0), n=4, spread=.22, rise=.3, colour='#ffffff')


@prop('Hall', n=2, solid=.7)
def Penguin(s, i):
    """A penguin in a scarf (or a hat), shifting from foot to foot and bowing to visitors."""
    FROST.on(s); fur(s, 'black', '#2a3454', freq=18.); s.paint('beak', 'glaze', C('#ff9a30')); k = (1.0, .74)[i]; s.paint('knit_', 'knit', C(('#e8463a', '#f0a030')[i]))
    with s.at((0, 0, 0), scale=k):
        for n, q in enumerate((-1, 1)):
            f = s.joint('Foot%d' % n, (q * .11, .0, 0)); s.move(f, 1.7, None, n * .85, rx=[0, -9, 0, 0]); ball(s, (q * .11, .030, .07), (.085, .030, .13), 'beak', n=10, k=5, bone=f); s.tube([(q * .10, .04, 0), (q * .09, .16, 0)], .04, 'beak', n=6)
        b = s.joint('Body', (0, .08, 0)); s.move(b, 1.7, None, rz=[0, 5, 0, -5]); s.move(b, 3.0, 1.4, near=2.6, rx=[0, 22, 24, 6, 0])
        with s.at((0, 0, 0), bone=b):
            s.loft([((0, .08, 0), .17, .15), ((0, .16, .0), .25, .22), ((0, .38, .01), .275, .24), ((0, .62, .0), .215, .19), ((0, .76, 0), .155, .15)], 'black', n=16, crease=80); ball(s, (0, .38, .075), (.205, .30, .185), 'paint', n=14, k=9); s.tube([(0, .14, -.19), (0, .06, -.30)], [.07, .015], 'black', n=6, flat=(1, .5))
            for n, q in enumerate((-1, 1)):
                w = s.joint('Flip%d' % n, (q * .215, .64, 0), 'Body'); s.move(w, 1.7, None, rz=[q * 10, q * 24, q * 10, q * 24]); s.tube([(q * .20, .65, 0), (q * .30, .48, .01), (q * .33, .28, .02)], [.055, .060, .014], 'black', n=8, flat=(.45, 1), bone=w, crease=80)
            h = s.joint('Head', (0, .76, 0), 'Body'); s.look(h, 5.0, 55, 14); s.move(h, 4.6, None, ry=[0, 16, 0, -16])
            with s.at((0, .90, .01), bone=h):
                ball(s, (0, 0, 0), (.165, .160, .160), 'black', n=15, k=9); [ball(s, (q * .062, -.005, .085), (.075, .080, .085), 'paint', n=11, k=7) for q in (-1, 1)]; eyes(s, (0, .022, .150), .125, .030, '#3a80d0', 'black', parent='Head', every=3.5); s.tube([(0, -.02, .14), (0, -.035, .215), (0, -.045, .255)], [.034, .022, .005], 'beak', n=7, crease=70, flat=(1.2, .7))
                if i:
                    s.rings([s.ring((0, y, -.01), q, q, 14) for y, q in ((.085, .165), (.11, .172), (.20, .125), (.245, .05))], 'knit_', crease=80); ball(s, (0, .265, -.01), .045, 'trim', n=8, k=6)
            s.ringtube((0, .755, 0), .145, .040, 'knit_', n=16, k=6, rot=(90, 0, 0), crease=80); t = s.joint('Scarf', (.10, .74, .12), 'Body'); s.move(t, 2.1, None, rx=[0, -12, 0, 6], rz=[4, 0, -4, 0]); s.tube([(.09, .75, .12), (.12, .60, .24), (.13, .44, .28)], [.036, .040, .042], 'knit_', n=6, flat=(1.2, .4), bone=t)
    s.fx('snow', (0, 1.2 * k, 0), n=3, spread=.3, rise=.9); s.fx('hearts', (0, 1.15 * k, .1), n=1, near=2.2)


@prop('Hall', solid=.8)
def SnowGlobe(s):
    """A snow globe with a village in it, where it's always just about to stop."""
    FROST.on(s); s.paint('globe', 'glass', C('#d0f0ff'), glow=.12); turned(s, [(.40, 0), (.42, .04), (.38, .10), (.34, .14), (.36, .22), (.41, .30), (.40, .34), (.33, .36)], 'woodt', n=22); [s.belt((0, y, 0), q, q, .03, .010, 'silver', n=22) for y, q in ((.05, .418), (.31, .41))]; s.stamp('snow', (0, .20, .36), .13, '#ffffff', relief=.5); ball(s, (0, .37, 0), (.31, .07, .31), 'paint', n=18, k=6); j = s.joint('Turn', (0, .40, 0)); spin(s, j, 26.)
    with s.at((0, .40, 0), bone=j):
        for x, z, a, c, k in ((-.12, .06, 20, 'red', 1.), (.13, .02, -30, 'accent', .85), (.0, -.14, 80, 'cloth2', .9)):
            with s.at((x, 0, z), (0, a, 0), k):
                block(s, (0, .05, 0), (.12, .12, .10), 'wax', .004); board(s, [(-.08, 0), (.08, 0), (0, .085)], .13, c, (0, .10, 0), bevel=.006); s.box((.03, .16, .0), (.022, .06, .022), 'darky'); s.box((0, .055, .052), (.030, .035, .006), 'glow')
        for x, z, h in ((.05, .16, .16), (-.20, -.06, .20), (.21, -.10, .15), (-.02, .02, .24)):
            [s.rings([s.ring((x, y + h * .22 * k, z), q, q, 8) for y, q in ((.02, h * .30 * (1 - .22 * k)), (h * .40, .004))], 'leaf', crease=30) for k in range(3)]; s.tube([(x, -.02, z), (x, .06, z)], .010, 'darky', n=5)
    [s.rings([[(math.sin(a) * .335 * math.cos(e), .63 + .335 * math.sin(e), math.cos(a) * .335 * math.cos(e)) for a in np.linspace(b, b + .16, 3)] for e in np.linspace(-.85, 1.35, 9)], 'globe', closed=False, cap0=False, cap1=False, orient=False, crease=80) for b in (.35, 1.5, 3.6, 5.2)]; [s.ringtube((0, .63, 0), .336, .006, 'silver', n=26, k=3, rot=(0, a, 0), crease=80) for a in (10, 70, 130)]; ball(s, (0, .975, 0), .030, 'silver', n=8, k=5); s.fx('snow', (0, .92, 0), n=12, spread=.24, rise=.46, size=.045); s.fx('halo', (0, .62, 0), size=1.3, alpha=.34, colour='#c0ecff'); s.fx('sparkle', (0, .7, 0), n=3, spread=.25, rise=.2, colour='#ffffff')


@prop('Hall', ground=None, fix='ceiling')
def IcicleChandelier(s):
    """A chandelier that grew from the ceiling down over one very cold night."""
    FROST.on(s); s.paint('ice', 'glass', C('#a8e0ff'), glow=.4); s.paint('core', 'glow', C('#a0f0ff'), hot=C('#ffffff'), cool=C('#4aa0e8')); turned(s, [(.02, -.34), (.07, -.24), (.16, -.08), (.30, -.02), (.32, 0)], 'ice', n=14, crease=30); j = s.joint('Sway', (0, -.28, 0)); s.move(j, 5.4, None, rz=[0, 1.6, 0, -1.6], rx=[1, 0, -1, 0]); s.tube([(0, -.26, 0), (0, -1.26, 0)], [.045, .030], 'ice', n=7, crease=30, bone=j)
    for l, (y, R, n) in enumerate(((-.62, .40, 6), (-.98, .66, 9))):
        s.ringtube((0, y, 0), R, .026, 'ice', n=22, k=5, rot=(90, 0, 0), crease=40, bone=j)
        for k in range(n):
            a = TAU * k / n + .3 * l; d = np.array([math.sin(a), 0, math.cos(a)]); s.tube([(0, y + .14, 0), d * R * .5 + [0, y + .02, 0], d * R + [0, y, 0]], [.018, .014, .016], 'ice', n=5, crease=30, bone=j) if k % (1 + l) == 0 else None; L = .20 + .16 * ((k * .618 + l * .3) % 1); s.tube([d * R + [0, y, 0], d * R + [0, y - L * .5, 0], d * R + [0, y - L, 0]], [.030, .018, .002], 'ice', n=6, crease=30, bone=j); s.loft([(d * R + [0, y + .01, 0], .020, .020), (d * R + [0, y + .07, 0], .030, .030), (d * R + [0, y + .15, 0], .004, .004)], 'core', n=6, crease=30, bone=j)
    s.tube([(0, -1.24, 0), (0, -1.42, 0), (0, -1.62, 0)], [.060, .036, .002], 'core', n=7, crease=30, bone=j); s.fx('halo', (0, -.95, 0), size=3.0, alpha=.36, colour='#b0f0ff'); s.fx('snow', (0, -1.0, 0), n=12, spread=.8, rise=2.2); s.fx('drips', (.3, -1.2, .4), n=2, rise=2.6, spread=.3); s.fx('sparkle', (0, -.9, 0), n=6, spread=.7, rise=.3, colour='#ffffff')


@prop('Hall', n=2, sit=[(0, .02, 0, .46)], solid=.85)
def SledChair(s, i):
    """A chair on a sledge's runners, with bells."""
    FROST.on(s); c = ('#5ab0e0', '#e85a6a')[i]; s.paint('sc', 'velvet', C(c), motif='snow', motif_size=.16, motif_color='#ffffff'); s.paint('red_', 'glaze', C(('#e8463a', '#3a7ad0')[i]))
    for q in (-1, 1):
        s.tube(bend([(q * .24, .022, -.42), (q * .24, .022, .10), (q * .24, .05, .38), (q * .24, .22, .50), (q * .24, .30, .42), (q * .24, .26, .37)], 14), .022, 'gold', n=6, crease=80); [s.tube([(q * .24, .03, z), (q * .20, .39, z * .8)], .020, 'red_', n=6) for z in (-.26, .22)]
    board(s, loop([(-.26, -.26), (.26, -.26), (.28, .18), (0, .28), (-.28, .18)], 3), .045, 'red_', (0, .40, 0), (90, 0, 0), .012); cushion(s, (0, .455, 0), (.50, .10, .48), 'sc', power=3.4, pipe='pipe', button='silver'); [s.tube([(q * .20, .40, -.22), (q * .21, .74, -.29), (q * .15, 1.02, -.32)], [.022, .019, .016], 'red_', n=7) for q in (-1, 1)]; pad(s, (sized(loop(star(1, .74, 6), 2), .27), sized(HEART, .26, .27))[i], .055, 'sc', (0, .84, -.30), (-9, 0, 0), .03, back='red_'); j = s.joint('Bells', (0, .62, -.255)); s.move(j, 2.0, None, rz=[0, 4, 0, -4]); s.tube(bend([(-.22, .64, -.255), (0, .56, -.225), (.22, .64, -.255)], 6), .010, 'leather', n=5, bone=j); [ball(s, (x, .545 + .065 * (x / .16) ** 2, -.225 - .02 * abs(x) / .16), .026, 'gold', n=8, k=6, bone=j) for x in (-.16, -.055, .055, .16)]; s.fx('snow', (0, .1, -.4), n=4, spread=.3, rise=.1); s.fx('sparkle', (0, .56, -.2), n=2, near=2., spread=.2, rise=.03)


@prop('Hall', solid=.6)
def CoilLamp(s):
    """A coil with a brass ball on top that's never quite discharged."""
    GALE.on(s); s.paint('orb_', 'glow', C('#c8b0ff'), hot=C('#ffffff'), cool=C('#7a5af0')); turned(s, [(.26, 0), (.27, .04), (.22, .08), (.20, .16), (.22, .20)], 'darkt', n=18); [s.belt((0, y, 0), .235 if y < .1 else .212, .235 if y < .1 else .212, .025, .010, 'gold', n=18) for y in (.10, .18)]; s.tube([(0, .16, 0), (0, 1.40, 0)], .075, 'china', n=12); s.tube([(math.sin(a) * .088, .24 + 1.05 * a / (TAU * 15), math.cos(a) * .088) for a in np.linspace(0, TAU * 15, 121)], .014, 'copper', n=5, crease=80); turned(s, [(.10, 1.36), (.16, 1.39), (.16, 1.42), (.06, 1.45), (.04, 1.52)], 'gold', n=16); j = s.joint('Ball', (0, 1.50, 0)); s.move(j, .5, .22, big=[1, 1.05, 1]); ball(s, (0, 1.64, 0), .155, 'orb_', n=16, k=10, bone=j); s.ringtube((0, 1.64, 0), .170, .012, 'gold', n=20, k=4, rot=(90, 0, 0), crease=80); [s.tube([(math.sin(a) * .15, 1.42, math.cos(a) * .15), (math.sin(a) * .19, 1.54, math.cos(a) * .19), (math.sin(a) * .172, 1.64, math.cos(a) * .172)], .008, 'gold', n=4) for a in np.linspace(0, TAU, 5)[:-1]]; s.fx('bolts', (0, 1.68, 0), n=4, spread=.24, rise=.20, size=.42); s.fx('bolts', (0, .9, .12), n=2, spread=.10, rise=.4, size=.22); lit(s, (0, 1.64, 0), 2.0, alpha=.44, colour='#c0a8ff')


@prop('Hall', n=2, sit=[(0, 0, 0, .47)], solid=.85)
def ThunderStool(s, i):
    """A stool that's a small thundercloud, tethered: it grumbles, and rains on the floor when it's put out."""
    GALE.on(s); s.paint('cloudc', 'velvet', C(('#8a86b8', '#6a6aa0')[i])); s.paint('boltg', 'glow', C('#ffe050'), hot=C('#fffbd0')); turned(s, [(.20, 0), (.21, .02), (.16, .045), (.05, .06)], 'copper', n=16); [board(s, sized(BOLT, .11, .165), .030, 'boltg', (math.sin(a) * .10, .19, math.cos(a) * .10), (0, math.degrees(a), 0), .006) for a in np.linspace(0, TAU, 4)[:-1] + .3 + i]; s.tube([(0, .05, 0), (0, .34, 0)], .026, 'copper', n=8); j = s.joint('Cloud', (0, .30, 0)); s.move(j, 3.6 + i, None, tall=[1, 1.04, 1, .97], rz=[0, 2, 0, -2]); s.press(j, .55, .15); r = np.random.default_rng(i + 1)
    with s.at((0, 0, 0), bone=j):
        ball(s, (0, .375, 0), (.235, .085, .235), 'cloudc', n=16, k=7); [ball(s, (math.sin(a) * .175, .36 + .015 * (k % 2), math.cos(a) * .175), r.uniform(.085, .105), 'cloudc', n=10, k=7) for k, a in enumerate(np.linspace(0, TAU, 9)[:-1])]; pillow(s, (0, .445, 0), (.38, .07, .38), 'cloth2', power=2.0, pipe='pipe', button='gold')
    s.fx('bolts', (0, .34, .2), n=2, spread=.2, rise=.05, size=.22); s.fx('drips', (0, .32, 0), n=5, spread=.20, rise=.30, size=.035); s.fx('ring', (0, .02, 0), n=1, size=.6, alpha=.4)


@prop('Hall', solid=.85)
def StormJars(s):
    """A rack of jars with a storm in each, labelled by the month."""
    GALE.on(s); cs = ('#c8a8ff', '#8ad0ff', '#ffe070'); [s.paint('storm%d' % k, 'glow', C(c), hot=C('#ffffff'), cool=dk(c, .5), glow=.6) for k, c in enumerate(cs)]; w = 1.22; [block(s, (q * w / 2, .70, 0), (.05, 1.40, .30), 'darky', .010) for q in (-1, 1)]; [block(s, (0, y, 0), (w, .04, .30), 'woodx', .010) for y in (.10, .56, 1.02)]; block(s, (0, 1.40, 0), (w + .10, .05, .36), 'darkx', .012); [ball(s, (q * w / 2, 1.44, 0), .040, 'gold', n=9, k=6) for q in (-1, 1)]; n = 0
    for y in (.12, .58, 1.04):
        for k in range(3):
            x = (k - 1) * .36; m = n % 3; turned(s, [(.10, 0), (.115, .02), (.115, .20), (.08, .25), (.07, .27)], 'glass', (x, y, 0), n=14); j = s.joint('Storm%d' % n, (x, y + .06, 0)); s.move(j, 1.6 + .17 * n, None, n, tall=[1, 1.08, .95, 1.05], ry=[0, 30, 60, 20]); ball(s, (x, y + .13, 0), (.121, .080, .121), 'storm%d' % m, n=11, k=6, bone=j); turned(s, [(.078, .262), (.085, .275), (.085, .295), (.03, .30), (.02, .33)], 'copper', (x, y, 0), n=12); ball(s, (x, y + .34, 0), .024, 'gold', n=8, k=5); n % 2 == 0 and s.fx('bolts', (x, y + .15, .10), n=2, size=.16, spread=.05, rise=.06, colour=cs[m], life=.5 + .07 * n); block(s, (x, y + .09, .115), (.075, .045, .006), 'blank', .001); n += 1
    s.fx('halo', (0, .75, .1), size=1.7, alpha=.28, colour='#b8a0ff'); s.fx('bolts', (0, 1.45, 0), n=2, spread=.55, rise=.05, size=.30)


@prop('Hall', solid=.7)
def WeatherCock(s):
    """A weathercock indoors, pointing out the draughts."""
    GALE.on(s); s.paint('cock', 'gilt', C('#f0a850')); turned(s, [(.26, 0), (.27, .03), (.12, .08), (.05, .12)], 'stone', n=18); s.tube([(0, .10, 0), (0, 1.62, 0)], [.030, .018], 'copper', n=8); ball(s, (0, .86, 0), .055, 'copper', n=10, k=6); [(s.tube([(0, .98, 0), (math.sin(a) * .34, .98, math.cos(a) * .34)], .010, 'copper', n=5), ball(s, (math.sin(a) * .36, .98, math.cos(a) * .36), .034, ('gold', 'silver')[k % 2], n=8, k=6)) for k, a in enumerate(np.linspace(0, TAU, 5)[:-1])]; j = s.joint('Vane', (0, 1.28, 0)); s.move(j, 6.4, 3.4, ry=[0, 80, 58, 190, 172, 181, 90, 0]); s.tube([(-.46, 1.28, 0), (.46, 1.28, 0)], .012, 'copper', n=6, bone=j); board(s, [(0, -.06), (.13, 0), (0, .06)], .016, 'cock', (.44, 1.28, 0), bevel=.003, bone=j); board(s, [(0, -.07), (.05, 0), (0, .07), (-.10, .07), (-.05, 0), (-.10, -.07)], .014, 'cock', (-.44, 1.28, 0), bevel=.003, bone=j); s.belt((0, 1.28, 0), .024, .024, .06, .010, 'gold', n=9, bone=j); C_ = loop([(-.10, .0), (.10, .0), (.20, .16), (.22, .30), (.30, .32), (.23, .38), (.20, .46), (.13, .46), (.10, .34), (.02, .22), (-.10, .22), (-.22, .42), (-.34, .40), (-.36, .22), (-.28, .08)], 2); board(s, C_, .040, 'cock', (0, 1.30, 0), bevel=.010, bone=j); [ball(s, (.17, 1.68, z), .014, 'ink', n=6, k=4, bone=j) for z in (-.022, .022)]; [ball(s, (x, 1.30 + y, 0), (.030, .034, .016), 'red', n=7, k=5, bone=j) for x, y in ((.13, .475), (.17, .485), (.205, .465))]; s.fx('swirl', (0, 1.0, .1), size=.5, alpha=.4); s.fx('bolts', (0, 1.85, 0), n=2, spread=.1, rise=.1, size=.34); s.fx('dust', (0, 1.3, 0), n=6, spread=.6, colour='#d8d0ff')


@prop('Hall', sit=[(-.42, .02, 0, .47), (.42, .02, 0, .47)], solid=.9)
def CloudSofa(s):
    """A sofa that looks like rain: a cloud in a copper frame that sinks when you sit, and flashes when you get up."""
    GALE.on(s); s.paint('cloudc', 'velvet', C('#a8a4d8')); w, d = 1.78, .78; legs(s, w * .84, d * .72, .22, .034, style='scroll', mat='copper', foot_mat='copper'); block(s, (0, .215, 0), (w * .92, .05, d * .84), 'copper', .016); r = np.random.default_rng(5); b = s.joint('Back', (0, .40, -.28)); s.move(b, 5.0, None, tall=[1, 1.035, 1.01, .98])
    for k, x in enumerate((-.42, .42)):
        j = s.joint('Seat%d' % k, (x, .24, .06)); s.press(j, .62, .26); s.move(j, 4.4, None, k * 1.3, tall=[1, 1.03, 1, .985]); [ball(s, (x + a, .345 + (.02 if abs(a) < .1 else 0), z), (.215, .125, .20), 'cloudc', n=12, k=7, bone=j) for a in (-.24, 0, .24) for z in (-.10, .17)]
    [ball(s, (x, .30, z), (.17, .10, .16), 'cloudc', n=10, k=6) for x in (-.72, -.36, 0, .36, .72) for z in (-.20, .20)]
    with s.at((0, 0, 0), bone=b):
        [ball(s, (x, .62 + .13 * math.cos(x * 1.7) + r.uniform(-.02, .03), -.27 + r.uniform(-.02, .02)), (.24, .22, .17), 'cloudc', n=13, k=8) for x in np.linspace(-.74, .74, 6)]; [ball(s, (x, .86 + .05 * math.cos(x * 3), -.28), (.21, .16, .14), 'cloudc', n=12, k=7) for x in (-.44, -.10, .26)]; [ball(s, (x, .42, -.26), (.22, .17, .16), 'cloudc', n=10, k=6) for x in np.linspace(-.72, .72, 6)]
    [ball(s, (q * .82, .50 - .05 * k, -.08 + .24 * k), (.135, .15, .15), 'cloudc', n=11, k=7) for q in (-1, 1) for k in range(3)]; [pillow(s, (x, .60, -.08), (.36, .13, .36), m, (70, 0, a), pipe='pipe', button='gold') for x, m, a in ((-.55, 'cloth2', 12), (.55, 'cloth', -10))]; s.fx('bolts', (0, .28, .30), n=3, spread=.7, rise=.04, size=.26); s.fx('drips', (0, .20, .1), n=6, spread=.7, rise=.19, size=.03); s.fx('bolts', (0, 1.0, -.2), n=1, near=-1.6, size=.5)
