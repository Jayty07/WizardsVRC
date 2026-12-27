"""More of the castle's odds and ends, each where there used to be one that did for everywhere: jars, boats, hammocks, candles, snow and ice, somewhere to have your picture taken, hourglasses, long clocks,
market stalls, pinball, luggage, stone beds, chandeliers, forts of blankets, curtains, dummies, coils, busts, fire bowls, two great crystals (family Hall)."""
import math

import numpy as np

from fine import *
from hall_books import READ
from hall_carts import awning, wheel
from hall_elements import FORGE, FROST, GALE
from hall_games import PLAYS
from hall_grotto import SEA
from hall_inn import INN, bear
from hall_kit import *
from hall_market import BREW, FAIR
from hall_signs import SIGN, crescent_
from hall_spirits import EVEN, SAGA, TOMB
from hall_suites2 import HEART_
from hall_tree import TREE, birds_, twigs
from hall_upper import ARTS, CATS, DOZE, HAIL
from hall_mirrors import SWAN
from hall_theatre import PLAY
from props import prop


# ------------------------------------------------------------------ jars, and what's in them
@prop('Hall', n=6, solid=.85)
def Urn(s, i):
    """A jar the size of a small child: 0 two-handled, with a snake who's quite sure it's his, 1 blue and white, full of umbrellas, 2 mended with gold, 3 a round one with a lid that won't stay on, 4 tall, with the sea painted round it, 5 one that's all face."""
    BREW.on(s); q_ = np.random.default_rng(i); s.paint('jar', 'glaze', C(('#c8683a', '#f4f4fa', '#5a8a7a', '#8a4a8a', '#e0c090', '#b0583a')[i]), motif=('scallops', 'petal', None, 'dots', 'fish', None)[i], motif_size=.14, motif_color=('#4a2a30', '#3a5ac0', '#fff', '#f0b0d0', '#2a7a98', '#fff')[i], around=9); b = s.joint('Jar', (0, 0, 0)); s.move(b, 7.0 + i, .7, rz=[0, 1.6, -1.2, .6, 0])
    prof = ([(.17, 0), (.20, .02), (.34, .42), (.35, .60), (.24, .78), (.15, .84), (.155, .92), (.20, .98), (.17, .985), (.12, .92)], [(.20, 0), (.24, .02), (.30, .30), (.31, .62), (.22, .80), (.215, .88), (.25, .94), (.22, .945), (.18, .88)], [(.18, 0), (.21, .02), (.36, .36), (.33, .62), (.18, .80), (.17, .88), (.22, .96), (.19, .965), (.13, .88)], [(.16, 0), (.20, .02), (.36, .26), (.38, .44), (.30, .64), (.17, .72), (.17, .76), (.14, .77), (.12, .70)], [(.16, 0), (.19, .02), (.27, .40), (.29, .66), (.20, .86), (.13, .94), (.13, 1.02), (.17, 1.08), (.14, 1.085), (.10, 1.0)], [(.19, 0), (.23, .02), (.34, .34), (.36, .56), (.28, .78), (.20, .84), (.22, .92), (.19, .925), (.15, .84)])[i]; turned(s, prof, 'jar', n=22, bone=b)
    if i == 0:
        [s.tube(bend([(q * .15, .88, 0), (q * .34, .90, 0), (q * .38, .74, 0), (q * .29, .66, 0)], 7), .028, 'jar', n=7, bone=b) for q in (-1, 1)]; k = s.joint('Snake', (0, .92, 0), b); s.move(k, 4.2, None, tall=[1, 1.25, .86, 1.1], ry=[0, 24, 0, -24]); P = [(math.sin(u * 5.5) * .055, .80 + .46 * u, math.cos(u * 5.5) * .040) for u in np.linspace(0, 1, 11)]; s.tube(P, [(0, .042), (.8, .036), (1, .040)], 'leaf', n=8, bone=k, crease=70); ball(s, (P[-1][0], 1.285, P[-1][2] + .03), (.052, .036, .070), 'leaf', n=11, k=6, bone=k); [ball(s, (P[-1][0] + q * .030, 1.308, P[-1][2] + .06), .014, 'cloth2', n=7, k=4, bone=k) for q in (-1, 1)]; s.tube([(P[-1][0], 1.280, P[-1][2] + .09), (P[-1][0], 1.272, P[-1][2] + .16)], [.007, .002], 'red', n=4, bone=k)
    elif i == 1:
        for k in range(4):
            a = .6 + k * 1.6; d = np.array([math.sin(a), 0, math.cos(a)]); m = ('red', 'cloth2', 'accent', 'leaf')[k]; s.tube([d * .05 + [0, .30, 0], d * .15 + [0, .95, 0]], .010, 'iron', n=5, bone=b); s.tube([d * .13 + [0, .82, 0], d * .20 + [0, 1.14, 0], d * .235 + [0, 1.26, 0]], [.020, .052, .012], m, n=8, bone=b, crease=40); s.tube(bend([d * .235 + [0, 1.25, 0], d * .26 + [0, 1.38, 0], d * .34 + [0, 1.36, 0], d * .35 + [0, 1.29, 0]], 6), .014, ('woodx', 'gold', 'darkx', 'palex')[k], n=6, bone=b)
    elif i == 2:                               # the cracks are the best part
        R = lambda y: float(np.interp(y, [p[1] for p in prof[:6]], [p[0] for p in prof[:6]]))
        for k in range(5):
            a, y = k * 1.3, .80; P = []
            for m in range(7):
                P.append((math.sin(a) * (R(y) + .002), y, math.cos(a) * (R(y) + .002))); a += q_.uniform(-.22, .22); y -= .115
            s.tube(P, .010, 'gold', n=5, bone=b)
        turned(s, [(.186, .795), (.01, .81)], 'soil', n=16, bone=b); j = s.joint('Blossom', (0, .9, 0), b); s.move(j, 5.0, None, rz=[0, 2.5, 0, -2.5]); s.tube(bend([(0, .55, 0), (.05, 1.05, .02), (-.04, 1.42, .05), (.20, 1.72, .02)], 8), [(0, .026), (1, .008)], 'darkt', n=6, bone=j); [s.tube([((.012, -.030, .010)[k], 1.20 + .14 * k, .04), (q * .16, 1.34 + .14 * k, .06), (q * .26, 1.38 + .14 * k, .02)], [.012, .008, .003], 'darkt', n=5, bone=j) for k, q in enumerate((-1, 1, -1))]; [flower(s, p, .055, 5, 'cloth2' if k % 2 else 'petal', 'gold', (q_.uniform(-.5, .5), .6, .6), j, .4, 1) for k, p in enumerate(((.20, 1.72, .02), (-.26, 1.38, .02), (.26, 1.52, .02), (-.26, 1.66, .02), (-.16, 1.34, .06), (.16, 1.48, .06), (.06, 1.58, .04)))]; s.fx('petals', (0, 1.5, 0), n=2, spread=.3, rise=1.2)
    elif i == 3:
        l = s.joint('Lid', (0, .77, 0), b); s.move(l, 3.4, 1.1, tall=[1, 1.4, 1.1, 1.3, 1], rz=[0, 14, -10, 6, 0]); turned(s, [(.175, .765), (.18, .785), (.10, .83), (.02, .845)], 'jar', n=20, bone=l); ball(s, (0, .87, 0), .036, 'gold', n=9, k=6, bone=l); s.fx('wisps', (0, .82, 0), n=2, size=.12, rise=.5, spread=.08, colour='#d8a0ff'); [ball(s, (math.sin(a) * .372, .44, math.cos(a) * .372), (.030, .030, .012), 'gold', n=8, k=4, rot=(0, math.degrees(a), 0), bone=b) for a in np.linspace(0, TAU, 9)[:-1]]
    elif i == 4:
        [s.belt((0, y, 0), r, r, .026, .008, 'gold', n=22, bone=b) for y, r in ((.18, .232), (.84, .216))]; [s.tube(bend([(q * .13, .98, 0), (q * .26, 1.0, 0), (q * .27, .84, 0), (q * .205, .78, 0)], 6), .020, 'gold', n=6, bone=b) for q in (-1, 1)]; [stalk(s, [(0, .9, 0), (x * .4, 1.25, z * .4), (x, 1.62 - .1 * abs(x), z)], .010, bone=b) for x, z in ((.10, .04), (-.12, .02), (.02, -.10))]; [s.tube([(x, 1.60 - .1 * abs(x), z), (x * 1.3, 1.86 - .1 * abs(x), z * 1.3)], [.030, .012], 'palex', n=7, bone=b) for x, z in ((.10, .04), (-.12, .02), (.02, -.10))]
    else:
        [turned(s, [(.075, 0), (.085, .02), (.060, .03)], 'jar', at=(q * .13, .58, .32), rot=(84, q * 16, 0), n=14, bone=b) for q in (-1, 1)]; [ball(s, (q * .13, .58, .335), (.060, .060, .030), 'eyew', n=11, k=6, bone=b) for q in (-1, 1)]; p = s.joint('Look', (0, .58, .34), b); s.move(p, 5.0, 2.2, x=[0, .022, .022, -.022, 0]); [ball(s, (q * .13, .58, .362), (.026, .030, .012), 'nose', n=9, k=5, bone=p) for q in (-1, 1)]; s.tube([(0, .60, .33), (0, .47, .40)], [.035, .055], 'jar', n=8, bone=b); s.tube(bend([(-.12, .37, .325), (0, .33, .350), (.13, .39, .322)], 6), .016, 'nose', n=6, bone=b, crease=80); [ball(s, (q * .355, .52, .03), (.035, .080, .055), 'jar', n=9, k=6, bone=b) for q in (-1, 1)]; turned(s, [(.205, .845), (.01, .865)], 'soil', n=16, bone=b); [blade(s, (math.sin(a) * .10, .845, math.cos(a) * .10), (math.sin(a) * .30, 1.20 + .08 * (k % 3), math.cos(a) * .30), .13, 'leaf', .25, b) for k, a in enumerate(np.linspace(0, TAU, 9)[:-1])]


# ------------------------------------------------------------------ by the water
@prop('Hall', n=3, solid=.9)
def RowBoat(s, i):
    """A boat that's been brought up out of the wet: 0 blue, on its side to dry, the oars still in it, 1 upside down on trestles, being painted by nobody, 2 planted up with flowers, which it prefers."""
    SEA.on(s); s.paint('hull', 'oak', C(('#3a78b8', '#d8584a', '#e8d8b8')[i]), grain='z', planks=5); s.paint('inn', 'oak', C('#b08a5a'), grain='z', planks=5); W = [(-1.52, .02, .50), (-1.30, .20, .36), (-.80, .42, .16), (0, .52, .08), (.80, .44, .14), (1.25, .26, .28), (1.55, .03, .56)]          # (along, half width, how high its keel is)
    def boat():
        g = lambda t, k=1.0: [(t[1] * math.sin(a) * k, t[2] + (.60 + .10 * abs(t[0] / 1.5) ** 2 - t[2]) * (1 - math.cos(a)) ** .85 + (1 - k) * .3, t[0] * (1 - (1 - k) * .3)) for a in np.linspace(-math.pi / 2, math.pi / 2, 11)]
        s.sheet(lambda u, v: np.array(g(W[int(round(v * 6))])[int(round(u * 10))]), 11, 7, .035, 'hull', back='inn', crease=60)
        [s.tube([g(t)[k] for t in W], .032, 'gold' if i == 0 else 'woodz', n=6, crease=70) for k in (0, 10)]; s.tube([(0, t[2] - .02, t[0]) for t in W], .034, 'darkz', n=6, crease=70); [block(s, (0, .50, z), (w, .035, .20), 'woodx', .008) for z, w in ((-.55, .92), (.35, 1.0))]; ball(s, (0, .68, 1.56), .050, 'gold', n=9, k=6)
    if i == 0:
        with s.at((0, .0, 0), (0, 90, 26)):
            boat(); [(s.tube([(x, .528, -1.1), (x + .1, .545, 1.0)], .020, 'palez', n=6), layers(s, sized(oval(1, 1, 12), .075, .20), [(0, 0), (.006, .014)], 'hull', (x + .108, .546, 1.12), (90, 0, 0))) for x in (-.16, .06)]
        ball(s, (.35, .08, .44), (.17, .13, .15), 'rock', n=9, k=5); ball(s, (-.45, .08, .42), (.19, .13, .16), 'rock', n=9, k=5); birds_(s); bird(s, (.10, .782, -.248), .085, 'white', quill='steel', name='Gull', face=30); s.tube([(1.30, .52, .20), (1.62, .20, .40), (1.75, .014, .62)], .014, 'rope', n=5); s.fx('drips', (.3, .25, .3), n=2, spread=.5)
    elif i == 1:
        for x in (-.85, .85):
            [s.tube([(x + q * .03, .62, 0), (x, .0, q * .42)], .030, 'woody', n=6) for q in (-1, 1)]; s.tube([(x, .60, -.50), (x, .60, .50)], .036, 'woodz', n=7); s.tube([(x, .22, -.29), (x, .22, .29)], .022, 'woodz', n=6)
        with s.at((0, 1.20, 0), (180, 90, 0)):
            boat()
        turned(s, [(.09, 0), (.10, .01), (.10, .19), (.105, .20), (.095, .195)], 'steel', at=(.35, 0, .62), n=14); turned(s, [(.098, .165), (.01, .168)], 'hull', at=(.35, 0, .62), n=12); b = s.joint('Brush', (.1, .83, .50)); s.move(b, 2.0, None, x=[0, .28, 0, -.22], rz=[0, 8, 0, -8]); s.tube([(.10, .83, .49), (.10, .77, .68), (.10, .71, .80)], [.030, .022, .016], 'palex', n=6, bone=b); block(s, (.10, .830, .470), (.12, .06, .07), 'hull', .012, bone=b); s.fx('drips', (.35, .55, .45), n=1, size=.04, colour='#d8584a')
    else:
        with s.at((0, -.044, 0), (0, 90, 0)):
            boat()
        s.rings([[(math.cos(a) * r * 1.28, y, math.sin(a) * r * .44) for a in np.linspace(0, TAU, 17)[:-1]] for y, r in ((.44, .92), (.56, .90), (.62, .5), (.64, .04))], 'soil', crease=50); q_ = np.random.default_rng(3); j = s.joint('Blooms', (0, .5, 0)); s.move(j, 5.6, None, rz=[0, 1.2, 0, -1.2])
        for k in range(17):
            a, r = q_.uniform(0, TAU), q_.uniform(0, .86) ** .7; x, z = math.cos(a) * r * 1.2, math.sin(a) * r * .38; h = q_.uniform(.16, .38); s.tube([(x, .55, z), (x * 1.04, .60 + h, z * 1.1)], .008, 'stem', n=4, bone=j); flower(s, (x * 1.04, .60 + h, z * 1.1), q_.uniform(.065, .10), 6, ('petal', 'cloth', 'cloth2', 'accent')[k % 4], 'gold', (x * .3, 1, z * .6 + .2), j, .35, 1); k % 2 and blade(s, (x, .58, z), (x + q_.uniform(-.15, .15), .80, z + q_.uniform(-.15, .15)), .08, 'leaf', .2, j, n=3)
        [s.tube([(1.0 + .06 * k, .46, .10), (1.35, .30 - .05 * k, .40 + .03 * k), (1.40 + .05 * k, .04, .55)], [.012, .010, .005], 'stem', n=4) for k in range(3)]; s.fx('bees', (0, 1.0, 0), n=3, spread=.8, rise=.2)


@prop('Hall', n=2, solid=.8)
def RopePile(s, i):
    """Rope, coiled down properly: 0 with a cat in the middle of it, 1 round a bollard, with an octopus who's trying to learn the knot."""
    SEA.on(s); n = 66; s.tube([(math.sin(k * .40) * (.36 - .0008 * k + .012 * math.sin(k * 1.3)), .045 + .0055 * k, math.cos(k * .40) * (.36 - .0008 * k + .012 * math.sin(k * 1.3))) for k in range(n)], .048, 'rope', n=6, crease=70); s.tube(bend([(0, .045, .36), (.25, .04, .44), (.52, .04, .36), (.72, .035, .50)], 9), .046, 'rope', n=6, crease=70); ball(s, (.73, .037, .505), .056, 'rope', n=8, k=5)
    if i == 0:
        s.paint('gin', 'fur', C('#e8944a')); c = s.joint('Cat', (0, .06, 0)); s.move(c, 4.0, None, tall=[1, 1.06, 1, .98]); ball(s, (0, .20, 0), (.25, .17, .24), 'gin', n=15, k=8, bone=c); h = s.joint('Head', (.10, .34, .12), c); s.look(h, 4.0, 40, 10); ball(s, (.10, .40, .14), (.115, .10, .105), 'gin', n=13, k=8, bone=h); [s.tube([(.10 + q * .06, .47, .13), (.10 + q * .085, .555, .12)], [.036, .004], 'gin', n=5, bone=h) for q in (-1, 1)]; eyes(s, (.10, .415, .215), .042, .022, '#6aa83a', 'gin', name='Lid', parent=h, sleepy=.3); ball(s, (.10, .375, .235), (.040, .028, .024), 'white', n=8, k=5, bone=h); ball(s, (.10, .388, .256), .009, 'red', n=6, k=4, bone=h); t = s.joint('Tail', (-.18, .30, .08), c); s.move(t, 3.0, None, ry=[0, 14, 0, -18]); cane(s, [(-.16, .28, -.05), (-.30, .36, .08), (-.24, .42, .24), (-.10, .40, .30)], [(0, .040), (1, .024)], 'gin', 14, 8, bone=t)
    else:
        turned(s, [(.20, 0), (.21, .02), (.17, .10), (.16, .62), (.24, .70), (.24, .78), (.14, .83), (.01, .84)], 'iron', n=16); s.paint('oct', 'velvet', C('#c87ae0')); s.paint('oct2', 'plain', C('#f0d0ff')); o = s.joint('Octo', (0, .80, 0)); s.move(o, 3.6, None, tall=[1, 1.07, 1, .96], rz=[0, 3, 0, -3]); ball(s, (0, 1.0, 0), (.17, .19, .17), 'oct', n=15, k=9, bone=o); eyes(s, (0, .95, .150), .062, .034, '#4a2a6a', 'oct', name='Lid', parent=o); s.tube(bend([(-.032, .878, .122), (0, .864, .118), (.032, .882, .124)], 4), .008, 'ink', n=5, bone=o, crease=80)
        for k in range(6):
            a = .5 + k * TAU / 6; d = np.array([math.sin(a), 0, math.cos(a)]); j = s.joint('Arm%d' % k, d * .12 + [0, .86, 0], o); s.move(j, 2.8 + .2 * k, None, k * .4, rz=[0, 7, 0, -7], rx=[0, 5, 0, -5]); cane(s, [d * .08 + [0, .87, 0], d * .26 + [0, .84, 0], d * .30 + [0, .62 - .06 * (k % 3), 0], d * .42 + [0, .60 - .05 * (k % 3), 0]], [(0, .046), (1, .016)], 'oct', 10, 7, bone=j)
        s.tube(bend([(.34, .57, .0), (.42, .55, .01), (.55, .66, .0), (.50, .82, .08), (.37, .72, .12), (.44, .56, .02), (.62, .42, -.04)], 14), .022, 'rope', n=6, bone='Arm1'); s.fx('what', (0, 1.25, .1), n=1, size=.16)


@prop('Hall', n=3, solid=.35)
def Hammock(s, i):
    """Somewhere to swing: 0 striped, between two leaning palms with lamps in them, 1 a net, between two masts, with a cushion and a book left open, 2 a great leaf hung between two foxgloves. 4.4 along x, its middle .55 up."""
    (DOZE, SEA, TREE)[i].on(s); q_ = np.random.default_rng(i); j = s.joint('Bed', (0, 2.0, 0)); s.move(j, 4.6, None, rx=[0, 5, 0, -5]); f = lambda u: .56 + 1.02 * (2 * u - 1) ** 2 * .92
    if i == 2:
        s.paint('big', 'leaf', C('#5fae48'), color2=C('#a8e078')); s.sheet(lambda u, v: np.array([(u - .5) * 3.3, f(u) - .17 * math.cos((v - .5) * math.pi) * math.sin(math.pi * max(.06, min(.94, u))), (v - .5) * 1.25 * math.sin(math.pi * max(.07, min(.93, u))) ** .7]), 15, 7, .025, 'big', bone=j, crease=70); s.tube([((u - .5) * 3.3, f(u) - .165 * math.sin(math.pi * max(.06, min(.94, u))), 0) for u in np.linspace(0, 1, 13)], [(0, .020), (.5, .030), (1, .012)], 'stem', n=6, bone=j)
    else:
        s.paint('strip', 'velvet', C('#fff4ea'), motif='stripes', motif_size=.30, motif_color='#5a78d8', motif_w=.5); s.sheet(lambda u, v: np.array([(u - .5) * 2.9, f(.5 + (u - .5) * .88) - .20 * math.cos((v - .5) * math.pi), (v - .5) * (1.15 - .25 * abs(2 * u - 1) ** 3)]), 15, 7, .025, 'strip' if i == 0 else 'rope', bone=j, crease=70)
        for q in (-1, 1):
            s.tube([(q * 1.45, f(.5 + q * .44) + .0, -.46), (q * 1.45, f(.5 + q * .44) - .02, 0), (q * 1.45, f(.5 + q * .44) + .0, .46)], .022, 'woodz', n=6, bone=j); [s.tube([(q * 1.45, f(.5 + q * .44) - .02 * (abs(z) < .3), z), (q * 1.98, 1.66, 0)], .008, 'rope', n=4, bone=j) for z in (-.44, -.22, 0, .22, .44)]
    for k, q in enumerate((-1, 1)):
        if i == 0:                             # palms, or lamps that would like to be
            P = bend([(q * 2.20, 0, .0), (q * 2.10, .9, .0), (q * 1.98, 1.66, 0), (q * 2.12, 2.36, 0)], 9); s.tube(P, [(0, .11), (1, .065)], 'woodt', n=9, crease=40); [s.ringtube(P[m], .085 - .003 * m, .016, 'darkx', n=11, k=4, rot=(90, 0, 0)) for m in (1, 3, 5, 7)]; c = s.joint('Fronds%d' % k, P[-1]); s.move(c, 5.0, None, k * 2.1, rz=[0, 3, 0, -3]); [blade(s, P[-1], np.array(P[-1]) + [math.cos(a) * .72, .10 - .18 * (m % 2), math.sin(a) * .72], .20, 'leaf', .30, c, n=4) for m, a in enumerate(np.linspace(0, TAU, 9)[:-1])]; L = s.joint('Lamp%d' % k, np.array(P[-1]) + [-q * .22, .10, .16], c); p = np.array(P[-1]) + [-q * .22, .10, .16]; s.tube([P[-1], p, p + [0, -.18, 0]], .010, 'gold', n=5, bone=c); ball(s, p + [0, -.26, 0], (.085, .10, .085), 'glow', n=11, k=7, bone=L); lit(s, p + [0, -.26, 0], .9, L); turned(s, [(.13, 0), (.24, .02), (.20, .08), (.10, .12)], 'rock', at=(q * 2.20, 0, 0), n=12)
        elif i == 1:
            s.tube([(q * 2.16, 0, 0), (q * 1.98, 1.66, 0), (q * 1.92, 2.30, 0)], [.080, .066, .050], 'woody', n=9); s.tube([(q * 1.955 - .40, 2.02, 0), (q * 1.955 + .40, 2.02, 0)], .030, 'woodx', n=7); [s.ringtube((q * (2.13 - .036 * m), .30 + .33 * m, 0), .082, .018, ('red', 'white')[m % 2], n=11, k=4, rot=(90, 0, 0)) for m in range(5)]; turned(s, [(.15, 0), (.26, .02), (.22, .10), (.09, .14)], 'rock', at=(q * 2.16, 0, 0), n=12); g = s.joint('Flag%d' % k, (q * 1.92, 2.26, 0)); s.move(g, 2.4, None, k * .7, ry=[0, 20, -8, 12]); s.sheet(lambda u, v, q=q: np.array([q * 1.92 + .34 * u, 2.27 - .20 * v * (1 - u) - .07 * u, .03 * math.sin(u * 6)]), 6, 3, .012, ('cloth', 'cloth2')[k], bone=g, crease=60); s.tube([(q * 1.955 + .30, 2.02, 0), (q * 1.955 + .30, 1.86, 0)], .006, 'iron', n=4); ball(s, (q * 1.955 + .30, 1.78, 0), (.070, .085, .070), 'glow', n=10, k=6); lit(s, (q * 1.955 + .30, 1.78, 0), .8)
        else:
            s.paint('fox', 'leaf', C('#c86ad8'), color2=C('#f8d0ff'), veins=False); s.tube([(q * 1.56, 1.40, 0), (q * 1.66, 1.62, 0)], [.020, .030], 'stem', n=6, bone=j); ball(s, (q * 1.665, 1.625, 0), .075, 'stem', n=9, k=6, bone=j); g = s.joint('Glove%d' % k, (q * 2.12, 0, 0)); s.move(g, 5.0, None, k * 2.0, rz=[0, .8, 0, -.8]); P = bend([(q * 2.18, 0, 0), (q * 2.10, .9, 0), (q * 1.66, 1.62, 0), (q * 1.98, 2.10, 0), (q * 2.04, 2.66, 0)], 11); s.tube(P, [(0, .070), (.6, .050), (1, .012)], 'stem', n=8, bone=g)
            for m in range(10):
                p = np.array(P[min(11, 6 + m // 2)]); a = m * 2.4; d = np.array([math.sin(a), 0, math.cos(a)]); r = .105 - .006 * m; s.rings([[tuple(p + d * (r * 1.6 * t) + np.array([0, -.10 * t, 0]) + (np.array([d[2], 0, -d[0]]) * math.cos(b) + np.array([0, 1, 0]) * math.sin(b)) * r * w) for b in np.linspace(0, TAU, 11)[:-1]] for t, w in ((0, .16), (.35, .52), (.8, .60), (1.0, .82), (.92, .74), (.4, .40))], 'fox', crease=60, bone=g)
            [blade(s, (q * 2.17, .06, 0), (q * 2.17 + math.cos(a) * .60, .34, math.sin(a) * .60), .22, 'leaf', .3, g) for a in np.linspace(.3, TAU + .3, 7)[:-1]]
    if i == 0:
        pillow(s, (-.86, .80, 0), (.42, .14, .56), 'cloth2', (0, 0, 24), pipe='pipe'); s.sheet(lambda u, v: np.array([.15 + .95 * u, f(.5 + (.15 + .95 * u) / 3.3) - .165 * math.cos((v - .5) * 2.7) + .012 * math.sin(u * 9), (v - .5) * 1.02]), 7, 7, .030, 'cloth', bone=j, crease=60)
    elif i == 1:
        pillow(s, (-.86, .80, 0), (.42, .14, .56), 'cloth2', (0, 0, 24), pipe='pipe'); tome(s, (.42, .47, .0), (.26, .05, .20), 2, (0, 24, 6))
    s.fx(('petals', 'sparkle', 'fireflies')[i], (0, 1.6, 0), n=2, spread=1.2, rise=.8); s.fx('zzz', (-.6, 1.1, 0), n=1, size=.12)


# ------------------------------------------------------------------ candles, snow, ice
@prop('Hall', n=3, solid=.8)
def CandleBank(s, i):
    """Candles for whoever they're for: 0 an iron tree of them with ravens in it, 1 on a stair of skulls, run together, 2 floating their flames in a black basin, one for everybody who's ever sat here."""
    TOMB.on(s); q_ = np.random.default_rng(i); s.paint('bonec', 'plain', C('#e8e0d0'))
    if i == 0:
        s.tube(bend([(0, 0, 0), (.04, .4, 0), (-.03, .9, 0), (.0, 1.35, 0)], 8), [(0, .060), (1, .026)], 'iron', n=8); [s.tube(bend([(0, .10, 0), (math.cos(a) * .22, .05, math.sin(a) * .18), (math.cos(a) * .36, 0, math.sin(a) * .30)], 4), [(0, .040), (1, .012)], 'iron', n=6) for a in (.3, 1.7, 3.1, 4.6)]
        for k in range(9):
            q = (-1) ** k; y = .42 + .105 * k; x = q * (.68 - .055 * k); z = .12 * math.sin(k * 2.2); s.tube(bend([(0, y - .10, 0), (x * .6, y - .06, z * .6), (x, y + .10, z)], 6), [(0, .024), (1, .014)], 'iron', n=6); turned(s, [(.02, y + .09), (.055, y + .10), (.058, y + .115), (.02, y + .11)], 'iron', at=(x, 0, z), n=10); candle(s, (x, y + .10, z), .16 + .03 * (k % 3), .022, None, halo=.45)
        s.paint('rav', 'fur', C('#2a2438')); bird(s, (0, 1.345, 0), .080, 'rav', belly='rav', beak='iron', name='Raven', iris='#a0ffb0')
    elif i == 1:
        for r, (y, z, n) in enumerate(((0, .22, 5), (.24, .0, 4), (.48, -.20, 3))):
            block(s, (0, y + .12, z), (1.42 - .30 * r, .24, .26), 'rock', .025)
            for k in range(n):
                x = (k - (n - 1) / 2) * .27; c = np.array([x, y + .24, z]); ball(s, c + [0, .065, .01], (.075, .072, .082), 'bonec', n=10, k=6) if (k + r) % 2 == 0 else None; (k + r) % 2 == 0 and [ball(s, c + [q * .028, .065, .082], (.018, .020, .010), 'ink', n=7, k=4) for q in (-1, 1)]; h = c + [0, .125 if (k + r) % 2 == 0 else 0, 0]; candle(s, h, q_.uniform(.12, .24), .028, None, halo=.45); [ball(s, h + [math.cos(a) * .032, .005, math.sin(a) * .032], (.020, .012, .020), 'wax', n=6, k=4) for a in (.4, 2.4, 4.5)]
    else:
        turned(s, [(.30, 0), (.34, .02), (.16, .10), (.12, .34), (.20, .46), (.56, .62), (.60, .70), (.55, .70), (.40, .62), (.05, .58)], 'rock', n=26, crease=50); s.paint('dark_', 'glass', C('#3a2a6a'), glow=.3); turned(s, [(.52, .672), (.01, .676)], 'dark_', n=24)
        for k in range(11):
            a = k * 2.4; r = .10 + .036 * k; p = np.array([math.cos(a) * r, .670, math.sin(a) * r]); j = s.joint('Light%d' % k, p); s.move(j, 3.0 + .2 * k, None, k * .5, rz=[0, 5, 0, -5], x=[0, .006, 0, -.006]); layers(s, sized(oval(1, 1, 10), .045), [(0, 0), (.004, .010)], 'leaf', p, (-90, 0, 0), bone=j); candle(s, p + [0, .006, 0], .050 + .02 * (k % 3), .020, None, halo=.40, bone=j)
        [s.tube([(math.cos(a) * .58, .70, math.sin(a) * .58), (math.cos(a) * .60, .82, math.sin(a) * .60)], [.022, .004], 'iron', n=5) for a in np.linspace(0, TAU, 9)[:-1]]
    s.fx('wisps', (0, 1.0, 0), n=2, size=.12, spread=.4, rise=.5)


@prop('Hall', n=3, solid=.7)
def SnowHeap(s, i):
    """A drift: 0 with a pair of boots sticking out of it, 1 with a fir that's still coming up, 2 with somebody's igloo started, and a mitten."""
    FROST.on(s); s.paint('snowy', 'plain', C('#f6fbff'), brush=.14); q_ = np.random.default_rng(i); ph = q_.uniform(0, 6, 4); R = lambda a: 1 + .12 * math.sin(2 * a + ph[0]) + .07 * math.sin(3 * a + ph[1]) + .04 * math.sin(5 * a + ph[2]); s.rings([[(math.cos(a) * r * R(a), y, math.sin(a) * r * R(a) * .86) for a in np.linspace(0, TAU, 23)[:-1]] for r, y in ((1.02, -.02), (.96, .05), (.78, .22), (.52, .40), (.26, .52), (.03, .56))], 'snowy', cap0=False, crease=60); [ball(s, (math.cos(a) * 1.0, .02, math.sin(a) * .86), (q_.uniform(.08, .20), q_.uniform(.05, .10), q_.uniform(.08, .18)), 'snowy', n=9, k=5) for a in q_.uniform(0, TAU, 5)]
    if i == 0:
        for k, (x, z, t) in enumerate(((.14, .02, 16), (-.18, .12, -22))):
            j = s.joint('Boot%d' % k, (x, .46, z)); s.move(j, 5.0, 1.2, k * .3, rx=[0, 14, -10, 8, 0])
            with s.at((x, .44, z), (0, t, t), bone=j):
                s.tube([(0, 0, 0), (0, .34, 0)], [.085, .080], 'cloth', n=11); s.rings([s.ring((0, y, z_), a, c, 14) for y, a, c, z_ in ((.33, .085, .085, 0), (.38, .090, .15, .05), (.44, .088, .17, .07), (.455, .082, .16, .07))], 'cloth', crease=50); s.rings([s.ring((0, y, .07), a, c, 14) for y, a, c in ((.45, .095, .175), (.475, .095, .175), (.48, .085, .165))], 'darkx', crease=40); s.ringtube((0, .03, 0), .092, .028, 'white', n=13, k=5, rot=(90, 0, 0))
        s.fx('what', (0, 1.1, 0), n=1, size=.16)
    elif i == 1:
        j = s.joint('Fir', (.05, .45, -.05)); s.move(j, 5.4, None, rz=[0, 1.4, 0, -1.4]); s.tube([(.05, .40, -.05), (.05, 1.30, -.05)], [.055, .015], 'woodt', n=7, bone=j)
        for l, (y, r) in enumerate(((.58, .46), (.80, .36), (1.00, .26), (1.18, .16))):
            m = 11; s.rings([[(.05 + math.cos(TAU * k / m + l) * q * (1 + .12 * (k % 2) * f), y + h - .04 * (k % 2) * f, -.05 + math.sin(TAU * k / m + l) * q * (1 + .12 * (k % 2) * f)) for k in range(m)] for q, h, f in ((r * .92, .0, 1), (r, .015, 1), (r * .5, .16, .4), (.02, .30, 0))], 'leafy', crease=50, bone=j); s.rings([[(.05 + math.cos(TAU * k / m + l) * q, y + h, -.05 + math.sin(TAU * k / m + l) * q) for k in range(m)] for q, h in ((r * .78, .070), (r * .80, .095), (r * .40, .215), (.02, .315))], 'snowy', crease=60, bone=j)
        layers(s, sized(star(1, .46, 5), .09), [(0, -.02), (.008, .02)], 'glow', (.05, 1.50, -.05), bone=j); s.tube([(.05, 1.36, -.05), (.05, 1.46, -.05)], .010, 'gold', n=5, bone=j); lit(s, (.05, 1.50, -.03), .8, j)
    else:
        s.paint('blk', 'plain', C('#e4f2fc'), brush=.10)
        for r, (y, n, rr) in enumerate(((.08, 11, .56), (.27, 10, .53), (.455, 7, .46))):
            for k in range(n if r < 2 else 5):
                a = TAU * (k + .5 * (r % 2)) / n + .9
                if abs(((a - math.pi / 2 + math.pi) % TAU) - math.pi) < .42 and r < 2:
                    continue
                block(s, (.10 + math.cos(a) * rr, y + .10, math.sin(a) * rr * .95), (.17, .20, TAU * rr / n * .96), 'blk', .030, (0, -math.degrees(a), 14 + 6 * r))
        m = s.joint('Mitten', (-.62, .30, .42)); s.move(m, 4.0, None, rz=[0, 12, 0, -12]); s.tube([(-.62, .20, .42), (-.62, .47, .42)], .012, 'woody', n=5); [ball(s, p, r, 'cloth', n=10, k=6, bone=m) for p, r in (((-.62, .50, .42), (.070, .095, .045)), ((-.55, .46, .42), (.034, .050, .034)))]; s.ringtube((-.62, .415, .42), .046, .018, 'white', n=11, k=4, rot=(90, 0, 0), bone=m)
    s.fx('snow', (0, .9, 0), n=4, spread=.8, rise=.8, size=.05); s.fx('glints', (0, .4, .2), n=2, spread=.7, rise=.2)


@prop('Hall', n=3, fix='ceiling')
def IceFringe(s, i):
    """Icicles, hanging where the ceiling's let the winter in: 0 a rank of them, dripping, 1 round a frozen lantern, 2 with a bat in, asleep, in a scarf."""
    FROST.on(s); s.paint('icy', 'glass', C('#a8e4ff'), glow=.5); s.paint('snowy', 'plain', C('#f6fbff'), brush=.12); q_ = np.random.default_rng(i); s.rings([[(math.cos(a) * r * (1 + .14 * math.sin(3 * a + i)), y, math.sin(a) * r * .8 * (1 + .14 * math.sin(3 * a + i))) for a in np.linspace(0, TAU, 17)[:-1]] for r, y in ((.52, 0), (.50, -.05), (.32, -.11), (.03, -.13))], 'snowy', cap0=True, crease=60)
    for k in range(13):
        a = k * 2.4; r = .125 * math.sqrt(k + (1.2 if i else .2)); L = (1.0 - .062 * k) * q_.uniform(.65, 1.1) * (1 if i != 1 else .7); p = np.array([math.cos(a) * r, -.04, math.sin(a) * r * .8]); s.tube([p, p + [0, -L * .45, 0], p + [q_.uniform(-.015, .015), -L, 0]], [.060 - .002 * k, .034, .002], 'icy', n=6, crease=30)
    if i == 1:
        s.tube([(0, -.06, 0), (0, -.60, 0)], .010, 'silver', n=5); turned(s, [(.02, -.58), (.13, -.64), (.14, -.665)], 'silver', n=8, crease=30); turned(s, [(.10, -.66), (.12, -.80), (.10, -.94)], 'glow', n=8, crease=30); turned(s, [(.13, -.935), (.12, -.965), (.02, -1.0)], 'silver', n=8, crease=30); [s.tube([(math.cos(a) * .125, -.66, math.sin(a) * .125), (math.cos(a) * .115, -.94, math.sin(a) * .115)], .009, 'silver', n=4) for a in np.linspace(0, TAU, 5)[:-1]]; lit(s, (0, -.80, 0), 1.0); [s.tube([(math.cos(a) * .12, -.95, math.sin(a) * .12), (math.cos(a) * .12, -1.0 - .1 * (k % 3), math.sin(a) * .12)], [.014, .002], 'icy', n=5) for k, a in enumerate(np.linspace(0, TAU, 8)[:-1])]
    elif i == 2:
        s.paint('batc', 'fur', C('#5a4a7a')); b = s.joint('Bat', (0, -.10, .10)); s.move(b, 4.4, None, rz=[0, 6, 0, -6]); [s.tube([(q * .035, -.09, .12), (q * .035, -.24, .12)], .012, 'batc', n=5, bone=b) for q in (-1, 1)]; ball(s, (0, -.38, .12), (.085, .16, .075), 'batc', n=12, k=8, bone=b); h = s.joint('Head', (0, -.52, .12), b); s.look(h, 4.0, 40, 10); ball(s, (0, -.585, .125), (.080, .072, .075), 'batc', n=12, k=7, bone=h); [s.tube([(q * .050, -.62, .12), (q * .075, -.74, .11)], [.034, .003], 'batc', n=5, bone=h) for q in (-1, 1)]; [s.tube(bend([(q * .048, -.592, .188), (q * .030, -.584, .197), (q * .012, -.592, .198)], 4), .005, 'white', n=5, bone=h, crease=80) for q in (-1, 1)]; ball(s, (0, -.568, .198), .011, 'nose', n=6, k=4, bone=h); s.ringtube((0, -.515, .12), .060, .026, 'cloth', n=12, k=5, rot=(90, 0, 0), bone=b)
        for k, q in enumerate((-1, 1)):
            w = s.joint('Wing%d' % k, (q * .06, -.30, .13), b); s.move(w, 6.0, .7, rz=[0, q * 14, 0, q * 9, 0]); layers(s, loop([(0, .12), (q * .10, .06), (q * .115, -.08), (q * .07, -.19), (q * .02, -.12), (-q * .01, -.17)], 2)[::q], [(0, 0), (.004, .012)], 'darkx', (0, -.36, .195), (0, q * 26, 0), bone=w)
        s.fx('zzz', (.05, -.55, .2), n=1, size=.10, rise=.3)
    s.fx('drips', (0, -.95 if i != 1 else -1.05, 0), n=2, spread=.3, size=.045); s.fx('glints', (0, -.5, .2), n=2, spread=.35, rise=.3)


# ------------------------------------------------------------------ somewhere to have your picture taken
@prop('Hall', n=5, solid=.6, sit={0: [(.1, .12, 0, .88)], 1: [(0, 0, 0, .94)], 2: [(0, 0, 0, .99)], 3: [(0, .05, 0, .96)], 4: [(0, .34, 0, .89)]})
def PhotoSeat(s, i):
    """Somewhere to sit and be looked at, .95 up, 3.4 across: 0 the moon, on a cloud, 1 a flower that opens for you, 2 a swing hung from a star, 3 a teacup on its saucer, going round, 4 the lap of a stuffed bear."""
    (DOZE, TREE, SIGN, CATS, INN)[i].on(s); s.paint('cl', 'velvet', C('#eef0ff')); s.paint('cl2', 'velvet', C('#ccd2ff')); q_ = np.random.default_rng(i)
    if i == 0:
        [ball(s, (x, y, z), r, ('cl', 'cl2')[k % 2], n=13, k=8) for k, (x, y, z, r) in enumerate(((-1.0, .24, 0, (.58, .28, .48)), (-.2, .22, .22, (.60, .26, .44)), (.7, .26, 0, (.62, .30, .50)), (1.35, .20, .06, (.42, .22, .36)), (.2, .24, -.34, (.60, .28, .40)), (-1.55, .16, .04, (.34, .18, .30))))]; m = s.joint('Moon', (0, .40, 0)); s.move(m, 7.0, None, rz=[0, 1.2, 0, -1.2]); O = crescent_(1.62, .40, 25, 70); s.paint('moony', 'glow', C('#ffe48a'), hot=C('#fffbe0'))
        with s.at((-.05, 1.92, 0), (0, 0, 18), bone=m):
            board(s, O, .46, 'moony', bevel=.11); [ball(s, (math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r, .21), (q, q, .04), 'gold', n=11, k=4) for a, r, q in ((200, 1.36, .10), (150, 1.30, .07), (235, 1.40, .06), (120, 1.38, .05))]
        W = bend([(-.12, 3.48, 0), (.38, 3.62, 0), (.95, 3.24, 0)], 10); s.tube(W, [(0, .026), (1, .010)], 'gold', n=6, bone=m)
        for k, (x, y, L) in enumerate(((*W[6][:2], .60), (*W[10][:2], .95), (*W[3][:2], .42))):
            t = s.joint('Star%d' % k, (x, y, 0), m); s.move(t, 3.0 + .5 * k, None, k * .6, rz=[0, 9, 0, -9]); s.tube([(x, y + .01, 0), (x, y - L, 0)], .007, 'gold', n=4, bone=t); layers(s, sized(star(1, .48, 5), .13 - .02 * k), [(0, -.02), (.01, .03)], 'glow', (x, y - L - .08, 0), bone=t)
        pillow(s, (.1, .80, .12), (.80, .16, .50), 'cloth', pipe='pipe'); s.fx('stars', (0, 2.2, .2), n=4, spread=1.4, rise=.8)
    elif i == 1:
        s.paint('pet', 'leaf', C('#ff8ab8'), color2=C('#fff0f8'), veins=False); s.paint('big', 'leaf', C('#5fae48'), color2=C('#a8e078')); turned(s, [(.40, 0), (.30, .10), (.20, .40), (.30, .70)], 'stem', n=14); [blade(s, (math.sin(a) * .24, .04, math.cos(a) * .24), (math.sin(a) * 1.5, .42, math.cos(a) * .92), .62, 'big', .22, n=5) for a in np.linspace(.4, TAU + .4, 8)[:-1]]
        for l in range(2):
            for k in range(8):
                a = TAU * (k + .5 * l) / 8 + math.pi / 8; d = np.array([math.sin(a), 0, math.cos(a)]); back = max(0, -math.cos(a)); j = s.joint('Petal%d%d' % (l, k), d * .30 + [0, .70, 0]); s.move(j, 6.0, None, k * .3, rx=[0, 1.5 * math.cos(a), 0, -1.5 * math.cos(a)]); blade(s, d * .22 + [0, .66 + .03 * l, 0], d * (1.12 - .45 * back) + [0, .92 + 1.55 * back + .10 * l, 0], .74, 'pet', .16 + .10 * back, j, n=6)
        ball(s, (0, .78, 0), (.46, .16, .42), 'gold', n=18, k=8); [ball(s, (math.cos(a) * .34, .90, math.sin(a) * .30), .040, 'cloth2', n=7, k=4) for a in np.linspace(0, TAU, 12)[:-1]]; s.fx('petals', (0, 2.0, 0), n=5, spread=1.2, rise=1.6); s.fx('bees', (.4, 1.8, .3), n=2, spread=.7)
    elif i == 2:
        for q in (-1, 1):
            s.tube(bend([(q * 1.62, 0, .0), (q * 1.55, 1.4, 0), (q * 1.10, 2.75, 0), (0, 3.12, 0)], 10), [(0, .10), (1, .070)], 'woodt', n=9, crease=50); [s.tube([(q * 1.60, .26, 0), (q * 1.64, .0, g * .46)], [.055, .045], 'woodt', n=7) for g in (-1, 1)]; [blade(s, (q * (1.56 - .05 * k), 1.0 + .28 * k, .06), (q * (1.40 - .05 * k + .25 * (-1) ** k), 1.18 + .28 * k, .20), .13, 'leaf', .2, n=3) for k in range(6)]
        S = s.joint('Swing', (0, 3.06, 0)); s.move(S, 4.2, None, rx=[0, 5, 0, -5]); layers(s, sized(star(1, .52, 5), .54), [(0, -.09), (.05, .05), (.14, .11)], 'glow', (0, 3.02, 0)); lit(s, (0, 3.02, .14), 1.8, None, .3)
        for q in (-1, 1):
            s.tube([(q * .10, 3.02, 0), (q * .62, 1.70, 0), (q * .62, .90, 0)], .022, 'rope', n=6, bone=S); [flower(s, (q * (.62 - .52 * max(0, (y - 1.7) / 1.32)), y, .016), .08, 6, ('petal', 'cloth')[k % 2], 'gold', (q * .4, .3, 1), S, .4, 1) for k, y in enumerate((1.1, 1.45, 1.8, 2.2, 2.6))]
        block(s, (0, .885, 0), (1.42, .06, .48), 'woodx', .018, bone=S); s.fx('sparkle', (0, 2.6, .1), n=4, spread=.9, rise=.5)
        with s.at((0, 0, 0), bone=S):
            pillow(s, (0, .945, 0), (1.10, .10, .42), 'cloth', power=4.0, pipe='pipe')
    elif i == 3:
        s.paint('cup', 'glaze', C('#fff8f0'), motif='paw', motif_size=.26, motif_color='#4aa8c8', around=12); s.paint('teai', 'velvet', C('#c8803a')); turned(s, [(.60, 0), (.64, .03), (1.46, .16), (1.60, .24), (1.56, .26), (1.40, .20), (.60, .10)], 'cup', n=32); T = s.joint('Cup', (0, .10, 0)); s.move(T, 40.0, None, ry=[0, 360]); m = 28
        s.rings([[(math.sin(TAU * k / m) * r, y + b * (.5 - .5 * math.cos(TAU * k / m)), math.cos(TAU * k / m) * r) for k in range(m)] for r, y, b in ((.50, .10, 0), (.56, .18, 0), (.84, .52, 0), (.96, .92, .18), (1.0, 1.10, .52), (.955, 1.105, .52), (.88, .84, .18), (.80, .78, 0))], 'cup', crease=80); s.tube([(math.sin(TAU * k / m) * .978, 1.105 + .52 * (.5 - .5 * math.cos(TAU * k / m)), math.cos(TAU * k / m) * .978) for k in range(m + 1)], .030, 'gold', n=6, cap0=False, cap1=False, crease=80); cushion(s, (0, .84, .0), (1.60, .24, 1.60), 'teai', press=False, power=2.0, n=22); cane(s, [(.93, 1.20, -.22), (1.42, 1.24, -.28), (1.46, .74, -.24), (.88, .58, -.18)], [(0, .080), (.5, .064), (1, .072)], 'cup', 14, 9)
        s.tube([(-1.30, .24, .45), (-.95, .22, .92), (-.55, .20, 1.22)], [.034, .024, .030], 'gold', n=7); ball(s, (-.44, .20, 1.28), (.14, .03, .10), 'gold', n=12, k=5); [ball(s, (x, .24, z), r, 'white', n=6, k=4) for x, z, r in ((1.15, .75, .09), (1.02, .92, .08))]; s.fx('steam', (0, 1.5, 0), n=5, spread=.6, rise=.9, size=.30); s.fx('hearts', (0, 1.9, 0), n=2, spread=.5)
    else:
        bear(s, '#a8703e'); s.paint('tum', 'fur', C('#e8c890')); b = s.joint('Bear', (0, .3, -.3)); s.move(b, 5.0, None, tall=[1, 1.012, 1, .992]); s.rings([s.ring((0, y, z), a, c, 24) for y, a, c, z in ((0, .72, .56, -.30), (.10, .92, .72, -.30), (.60, .98, .76, -.32), (1.20, .84, .66, -.36), (1.70, .56, .46, -.38), (1.86, .36, .32, -.36))], 'bear', crease=50, bone=b)
        ball(s, (0, .95, .16), (.62, .64, .30), 'tum', n=18, k=10, bone=b); h = s.joint('Head', (0, 1.86, -.28), b); s.look(h, 6.0, 26, 10); ball(s, (0, 2.30, -.24), (.62, .56, .54), 'bear', n=20, k=12, bone=h); ball(s, (0, 2.16, .22), (.28, .22, .22), 'tum', n=14, k=8, bone=h); ball(s, (0, 2.25, .42), (.095, .070, .055), 'nose', n=10, k=6, bone=h); s.tube(bend([(-.12, 2.08, .40), (0, 2.04, .43), (.12, 2.08, .40)], 6), .016, 'nose', n=5, bone=h, crease=80); [ball(s, (q * .22, 2.40, .22), (.055, .065, .045), 'nose', n=10, k=6, bone=h) for q in (-1, 1)]; [(ball(s, (q * .48, 2.76, -.26), (.20, .20, .10), 'bear', n=13, k=7, bone=h), ball(s, (q * .48, 2.76, -.20), (.13, .13, .07), 'tum', n=11, k=6, bone=h)) for q in (-1, 1)]
        for q in (-1, 1):                      # legs out in front, arms ready
            s.tube([(q * .52, .34, .0), (q * .62, .36, .62)], [.36, .30], 'bear', n=13, bone=b); ball(s, (q * .62, .40, .74), (.31, .36, .17), 'bear', n=14, k=8, bone=b); ball(s, (q * .62, .40, .86), (.20, .24, .08), 'tum', n=12, k=6, bone=b); a = s.joint('Arm%d' % (q > 0), (q * .70, 1.42, -.24), b); s.move(a, 5.0, None, .5 * (q > 0), rz=[0, q * 3, 0, q * -3]); s.tube(bend([(q * .68, 1.42, -.22), (q * 1.04, 1.12, .02), (q * .98, .92, .40)], 6), [(0, .24), (1, .20)], 'bear', n=12, bone=a); ball(s, (q * .97, .92, .46), (.21, .20, .20), 'bear', n=12, k=8, bone=a)
        cushion(s, (0, .74, .34), (.80, .30, .62), 'cloth', press=False, power=3.0, pipe='pipe'); [layers(s, sized(loop([(0, 0), (1, .62), (1, -.62)], 3), .34, .24), [(0, -.02), (.02, .06)], 'cloth', (0, 1.72, .12), (0, 0 if q > 0 else 180, 0), bone=b, crease=70) for q in (-1, 1)]; ball(s, (0, 1.72, .16), .08, 'cloth2', n=10, k=6, bone=b); s.fx('hearts', (0, 2.9, 0), n=2, spread=.4, near=4.0)
