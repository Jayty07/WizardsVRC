"""Starfall Castle's counters, desks and hearths (family Hall): each kept by somebody, and no two alike. The boards that hold a script's words keep their size and their place."""
import math

import numpy as np

from fine import *
from hall_books import READ
from hall_elements import FORGE
from hall_grotto import SEA
from hall_inn import INN
from hall_kit import *
from hall_market import FAIR
from hall_rows import FERN, FROST, MYTH
from hall_cafe import CAKE
from hall_spirits import EVEN, SAGA
from hall_stars import SKY
from hall_tree import TREE
from hall_upper import CATS, DOZE
from props import prop


def arc_(cx, cy, r, a0, a1, n=8):
    """Points round part of a circle (degrees)."""
    return [(cx + r * math.cos(a), cy + r * math.sin(a)) for a in np.radians(np.linspace(a0, a1, n))]


def key_(s, p, q, mat='gold', tag=None, bone=None, yaw=0):
    """A key hanging from p, q long, a tag beside it."""
    p = np.array(p, float)
    with s.at(p, (0, yaw, 0), bone=bone):
        s.ringtube((0, -q * .16, 0), q * .16, q * .045, mat, n=8, k=4); s.tube([(0, -q * .32, 0), (0, -q, 0)], q * .045, mat, n=4); [block(s, (q * .10, y, 0), (q * .16, q * .07, q * .06), mat, 0) for y in (-q * .82, -q * .95)]
        if tag:
            layers(s, [(-q * .13, -.0), (q * .13, 0), (q * .13, -q * .42), (0, -q * .54), (-q * .13, -q * .42)], [(0, -q * .02), (0, q * .02)], tag, (-q * .10, -q * .26, q * .07), (0, 0, -9))


# ------------------------------------------------------------------ hearths
@prop('Hall', n=2, solid=.9, dens=27)
def MawHearth(s, i):
    """A fireplace 5.6 wide and 4.6 high, its back at z 0, whose mouth is somebody's: 2.7 wide and 2.4 high. 0 a lion, with the mantel on his brow, 1 a bear, who's asleep and has been since the first frost."""
    (FORGE, DOZE)[i].on(s); s.paint('st', 'stone', C(('#d8b8a8', '#a890a8')[i]), crack=3.5); s.paint('st2', 'stone', C(('#b88a7a', '#8a7090')[i]), crack=4.); s.paint('tooth', 'plain', C('#fff4e0')); s.paint('soot', 'stone', C('#2a2028'), crack=5); s.paint('ember', 'glow', C('#ff8a30'), hot=C('#fff0a0')); s.paint('fl', 'glow', C('#ffb040'), hot=C('#fff8d0'))
    O = [(-1.36, .06)] + [(-1.36, 1.2)] + arc_(0, 1.3, 1.36, 168, 12, 9)[0:] + [(1.36, 1.2), (1.36, .06)]; O[2:-2] = [(x, 1.30 + (y - 1.30) * .84) for x, y in O[2:-2]]
    out = [(-2.45, .06), (-2.55, 1.3), (-2.45, 2.5), (-2.0, 3.35), (-1.1, 3.62), (0, 3.70), (1.1, 3.62), (2.0, 3.35), (2.45, 2.5), (2.55, 1.3), (2.45, .06)]; n = len(O); from_ = [np.array(out[0]) if k == 0 else np.array(out[-1]) if k == n - 1 else np.array([np.interp(k / (n - 1), np.linspace(0, 1, len(out)), [p[c] for p in out]) for c in (0, 1)]) for k in range(n)]
    I_ = [np.array(p) for p in O]; R = [[(x, y, .02) for x, y in from_], [(x, y, 1.10) for x, y in from_], [(x * .93, y * .985, 1.42) for x, y in from_], [(x * 1.06, y * 1.03, 1.50) for x, y in I_], [(x, y, 1.40) for x, y in I_], [(x * .96, y * .97, .34) for x, y in I_]]; s.rings(R, ['st2', 'st', 'st', 'st2', 'soot'], closed=False, cap0=False, cap1=False, crease=46)
    s.mesh([(x * .97, y * .98, .35) for x, y in I_], [tuple(range(n))[::-1]], 'soot', orient=False); block(s, (0, .06, 1.10), (5.3, .13, 2.20), 'st2', .04); block(s, (0, .155, .85), (2.8, .10, 1.10), 'soot', .02); r = np.random.default_rng(i)
    for k in range(7):                                   # the fire
        x = -.72 + .24 * k; a = .5 * (-1) ** k; s.tube([(x - .30 * math.cos(a), .24 + .05 * (k % 3), .86 - .28 * math.sin(a)), (x + .30 * math.cos(a), .30 + .06 * (k % 2), .86 + .28 * math.sin(a))], .070, 'woody', n=6)
    [ball(s, (r.uniform(-.8, .8), .25, r.uniform(.6, 1.15)), (.10, .06, .09), 'ember', n=6, k=4) for _ in range(12)]
    for k, x in enumerate((-.52, -.18, .16, .50)):
        f = s.joint('Flame%d' % k, (x, .26, .84)); s.move(f, 1.1 + .17 * k, None, .2 * k, tall=[1, 1.22, .86, 1.10, .94, 1], rz=[0, 6, -5, 4, 0]); layers(s, sized(FLAMES, .24, .46 + .10 * (k in (1, 2))), [(.03, -.10), (0, 0), (.03, .10)], 'fl', (x, .66 + .06 * (k in (1, 2)), .84), crown=.04, sink=.04, bone=f)
    if i == 0:
        s.paint('mane', 'velvet', C('#d8682a')); s.paint('mane2', 'velvet', C('#ffb050')); s.paint('face', 'velvet', C('#f0b060')); s.paint('muz', 'velvet', C('#ffe8c0'))
        for k, a in enumerate(np.linspace(196, -16, 17)):    # the mane, in two rows of flames
            c, d = math.cos(math.radians(a)), math.sin(math.radians(a))
            for j, (q, L, m) in enumerate(((2.18, .92, 'mane'), (1.98, .66, 'mane2'))):
                b = np.array([c * q * 1.02, 1.95 + d * q * .82, 1.30 + .12 * j]); e = b + np.array([c * L * .72, d * L * .74, .10 - .16 * j]); w = s.joint('Lock%d%d' % (k, j), b); s.move(w, 3.2, None, k * .11 + j * .4, rz=[0, 5, 0, -5]); s.tube([b - [c * .30, d * .26, .10], (b + e) / 2 + [-.12 * d, .10 * c, .06], e], [(0, .24), (.5, .20), (1, .012)], m, n=6, flat=(1, .42), bone=w, crease=50)
        s.tube([(-1.02, 2.62, 1.50), (0, 2.98, 1.62), (1.02, 2.62, 1.50)], [.26, .40, .26], 'face', n=9); ball(s, (0, 2.62, 1.70), (.52, .42, .34), 'muz', n=13, k=7); ball(s, (0, 2.86, 1.98), (.24, .15, .14), 'nose', n=10, k=6); s.tube([(0, 2.96, 1.72), (0, 3.38, 1.52)], [.20, .24], 'face', n=8); [s.tube([(q * .30, 2.52, 1.96), (q * 1.02, 2.60 + .14 * m, 2.12), (q * 1.50, 2.50 + .22 * m, 2.06)], [.012, .010, .004], 'white', n=3) for q in (-1, 1) for m in range(3)]
        for q in (-1, 1):
            [s.tube([(q * x, y, 1.50), (q * x * .97, y - l, 1.60)], [(0, w_), (1, .012)], 'tooth', n=6) for x, y, l, w_ in ((.92, 2.28, .52, .13), (.56, 2.40, .22, .09), (.24, 2.44, .20, .09))]; s.tube([(q * 1.02, .18, 1.40), (q * 1.00, .52, 1.54)], [(0, .12), (1, .012)], 'tooth', n=6)
            e = s.joint('Ear%d' % (q > 0), (q * 1.20, 3.42, 1.30)); s.move(e, 5.0, .6, .3 * q, rz=[0, 12 * q, -5 * q, 0]); ball(s, (q * 1.28, 3.50, 1.32), (.30, .32, .13), 'face', n=10, k=6, bone=e); ball(s, (q * 1.28, 3.48, 1.42), (.18, .20, .08), 'muz', n=8, k=5, bone=e); s.tube([(q * .34, 3.40, 1.70), (q * .70, 3.44, 1.72), (q * 1.02, 3.26, 1.60)], [.05, .085, .04], 'mane', n=6)
            ball(s, (q * 1.96, .20, 1.62), (.46, .20, .56), 'face', n=11, k=6); [ball(s, (q * 1.96 + t * .24, .15, 2.12), (.13, .12, .12), 'muz', n=8, k=5) for t in (-1, 0, 1)]
        eyes(s, (0, 3.14, 1.70), 1.36, .215, '#ffb830', 'face', every=5.0, sleepy=.12); top = 3.86; block(s, (0, 3.92, .92), (4.9, .17, 1.70), 'woodx', .04); [s.tube([(q * 2.0, 3.84, .9), (q * 2.12, 3.20, .5)], .12, 'woodt', n=6) for q in (-1, 1)]
    else:
        s.paint('fur_', 'velvet', C('#8a6048')); s.paint('fur2', 'velvet', C('#a87a58')); s.paint('muz', 'velvet', C('#e8c8a0')); b = s.joint('Head', (0, 2.5, 1.2)); breathe(s, b, 5.0, .022)
        s.tube(bend([(-1.72, 2.42, 1.34), (-1.0, 3.30, 1.40), (0, 3.52, 1.44), (1.0, 3.30, 1.40), (1.72, 2.42, 1.34)], 9), [(0, .30), (.5, .56), (1, .30)], 'fur_', n=9, crease=80); ball(s, (0, 2.74, 1.66), (.74, .46, .52), 'muz', n=14, k=8, bone=b); ball(s, (0, 3.00, 2.10), (.30, .20, .17), 'nose', n=11, k=6, bone=b); [ball(s, (q * .10, 2.99, 2.255), (.055, .040, .03), 'ink', n=6, k=4, bone=b) for q in (-1, 1)]; s.tube([(0, 2.84, 2.16), (0, 2.62, 2.16)], .020, 'ink', n=4, bone=b); s.tube([(-.44, 2.60, 1.94), (0, 2.55, 2.12), (.44, 2.60, 1.94)], .022, 'ink', n=5, bone=b)
        for q in (-1, 1):
            [s.tube([(q * x, y, 1.50), (q * x, y - l, 1.60)], [(0, w_), (1, .012)], 'tooth', n=6) for x, y, l, w_ in ((.90, 2.30, .44, .13), (.50, 2.42, .18, .08))]
            e = s.joint('Ear%d' % (q > 0), (q * 1.22, 3.72, 1.24)); s.move(e, 7.0, .8, .3 * (q > 0), rz=[0, 14 * q, -6 * q, 8 * q, 0]); ball(s, (q * 1.30, 3.80, 1.24), (.36, .36, .16), 'fur_', n=11, k=6, bone=e); ball(s, (q * 1.30, 3.78, 1.36), (.22, .22, .09), 'fur2', n=9, k=5, bone=e)
            s.tube([(q * .52, 3.16, 1.86), (q * .74, 3.08, 1.90), (q * .98, 3.16, 1.80)], .032, 'ink', n=5); s.tube([(q * .50, 3.44, 1.84), (q * .80, 3.50, 1.80), (q * 1.06, 3.38, 1.70)], [.05, .08, .04], 'fur2', n=6)
            s.tube([(q * 2.30, 1.50, 1.10), (q * 2.36, .80, 1.50), (q * 1.96, .30, 1.72)], [.46, .42, .36], 'fur_', n=9, crease=80); ball(s, (q * 1.90, .25, 1.92), (.44, .22, .42), 'fur_', n=11, k=6); [ball(s, (q * 1.90 + t * .22, .17, 2.30), (.075, .05, .14), 'ink', n=6, k=4) for t in (-1, 0, 1)]
        top = 4.10; block(s, (0, 4.14, .80), (4.9, .17, 1.46), 'woodx', .04); [s.tube([(q * 2.06, 4.06, .8), (q * 2.14, 3.30, .45)], .12, 'woodt', n=6) for q in (-1, 1)]; s.fx('smoke', (0, 3.0, 2.3), 'Head', n=2, size=.16, rise=.5, alpha=.35); s.fx('zzz', (.5, 3.4, 2.1), 'Head', n=3, size=.22, rise=1.0)
    y = top + .145                                       # what's on the mantel
    books(s, (-1.72, y - .010, .95), 3, seed=i, w=.34, d=.44); candle(s, (1.90, y - .005, 1.0), .34, .050, 'gold'); candle(s, (1.66, y - .005, .80), .22, .045, 'gold'); turned(s, [(.10, 0), (.16, .10), (.13, .26), (.07, .33), (.10, .38)], 'pot', (.95, y - .005, .92), n=11); [s.tube([(.95, y + .34, .92), (.95 + d, y + .72, .92 + e_)], [.012, .030], 'petal', n=5) for d, e_ in ((-.12, .05), (.02, -.05), (.14, .06))]
    board(s, oval(.30, .34, 16, (0, .34)), .16, 'woodt', (0, y - .02, .95)); layers(s, sized(oval(1, 1, 16), .235), [(0, 0), (.01, .02)], 'white', (0, y + .33, 1.03)); s.ringtube((0, y + .33, 1.05), .24, .020, 'gold', n=16, k=4)
    for k, (l, ev) in enumerate(((.17, 12.0), (.11, 60.0))):
        h = s.joint('Hand%d' % k, (0, y + .33, 1.06)); s.move(h, ev, None, rz=[0, -360]); s.tube([(0, y + .33, 1.060 + .008 * k), (0, y + .33 + l, 1.060 + .008 * k)], [.012, .006], 'ink', n=3, bone=h)
    s.fx('sparks', (0, .7, .9), n=9, spread=.7, rise=1.7); s.fx('halo', (0, .9, 1.2), size=4.6, alpha=.42, colour='#ff9a40')


@prop('Hall', solid=.9, dens=30)
def KettleStove(s):
    """The common room's fire, 1.9 across and 7 m high: a round hearth to sit about, a copper hat over it mended a good deal, and eight kettles going slowly round the chimney, all of them nearly boiling."""
    CATS.on(s); s.paint('cop', 'gilt', C('#e8855a'), deep=(.42, .16, .14)); s.paint('patch', 'gilt', C('#ffc070'), deep=(.45, .24, .10)); s.paint('fl', 'glow', C('#ffb040'), hot=C('#fff8d0')); s.paint('ember', 'glow', C('#ff8a30'), hot=C('#fff0a0')); s.paint('hs', 'stone', C('#d8c0b8'), crack=4.)
    turned(s, [(.90, 0), (.95, .10), (.86, .16), (.84, .44), (.98, .50), (.98, .60), (.70, .60), (.64, .42), (0, .40)], 'hs', n=20, crease=26); [ball(s, (math.cos(a) * .92, .30, math.sin(a) * .92 * 1.0), (.10, .13, .10), 'hs', n=6, k=4) for a in np.linspace(0, TAU, 13)[:-1]]
    for k in range(5):
        a = k * TAU / 5 + .3; s.tube([(.46 * math.cos(a), .44, .46 * math.sin(a)), (-.12 * math.cos(a), .60, -.12 * math.sin(a))], .075, 'woody', n=6)
    [ball(s, (math.cos(a) * r, .43, math.sin(a) * r), (.08, .05, .08), 'ember', n=6, k=4) for a, r in ((0, .3), (1, .5), (2.2, .35), (3.1, .5), (4.2, .3), (5.2, .5))]
    for k in range(4):
        a = k * TAU / 4 + .4; r = .16; f = s.joint('Flame%d' % k, (r * math.cos(a), .46, r * math.sin(a))); s.move(f, 1.0 + .16 * k, None, .2 * k, tall=[1, 1.25, .85, 1.12, .92, 1], rz=[0, 6, -6, 4, 0]); layers(s, sized(FLAMES, .17, .30 + .06 * (k % 2)), [(.02, -.07), (0, 0), (.02, .07)], 'fl', (r * math.cos(a), .72 + .05 * (k % 2), r * math.sin(a)), (0, 40 * k, 0), crown=.03, sink=.03, bone=f)
    for k in range(4):                                   # the legs, and the hat they hold
        a = k * TAU / 4 + .78; s.tube(bend([(math.cos(a) * .86, .56, math.sin(a) * .86), (math.cos(a) * 1.02, 1.30, math.sin(a) * 1.02), (math.cos(a) * 1.13, 2.06, math.sin(a) * 1.13)], 5), .038, 'iron', n=6); ball(s, (math.cos(a) * .86, .60, math.sin(a) * .86), (.08, .05, .08), 'iron', n=7, k=4)
    H = [(1.12, 1.98), (1.20, 2.02), (1.16, 2.10), (.86, 2.34), (.62, 2.80), (.44, 3.30), (.30, 3.70), (.30, 3.80)]; turned(s, H, 'cop', n=18, crease=40, cap0=False, cap1=False); turned(s, [(.30, 3.80), (.42, 3.30), (.60, 2.80), (.84, 2.32), (1.10, 1.98)], 'iron', n=18, crease=40, cap0=False, cap1=False); s.ringtube((0, 2.05, 0), 1.19, .035, 'gold', n=20, k=4, rot=(90, 0, 0)); s.ringtube((0, 3.30, 0), .455, .050, 'cloth', n=16, k=4, rot=(90, 0, 0))
    for a, y, q in ((.5, 2.62, .20), (2.0, 2.50, .24), (3.4, 2.78, .17), (4.6, 2.55, .22), (5.5, 2.90, .15)):     # patches, riveted on
        rr = np.interp(y, [h[1] for h in H[3:]], [h[0] for h in H[3:]]); n_ = np.array([math.cos(a), .55, math.sin(a)]); n_ /= np.linalg.norm(n_)
        with s.at((math.cos(a) * rr, y, math.sin(a) * rr), (-28, 90 - math.degrees(a), 0)):
            layers(s, [(-q, -q * .8), (q * .9, -q), (q, q * .8), (-q * .8, q)], [(0, -.03), (.01, .022)], 'patch', crease=24); [ball(s, (x * q * .72, y_ * q * .66, .026), .018, 'gold', n=5, k=3) for x in (-1, 1) for y_ in (-1, 1)]
    turned(s, [(.325, 3.72), (.325, 3.80), (.25, 3.92), (.25, 6.90), (.40, 6.94), (.40, 7.02)], 'cop', n=14, crease=30); [s.ringtube((0, y, 0), .262, .030, 'gold', n=14, k=4, rot=(90, 0, 0)) for y in (4.0, 5.1, 6.2)]
    K = s.joint('Ring', (0, 4.6, 0)); s.move(K, 48.0, None, ry=[0, 360]); s.ringtube((0, 4.62, 0), .272, .040, 'iron', n=14, k=4, rot=(90, 0, 0), bone=K); C_ = ('#5a9ad8', '#e8604a', '#ffd060', '#5ab08a', '#b87ad8', '#f0f0f0', '#e88ab8', '#7ac0d8')
    for k in range(8):
        a = TAU * k / 8; c, d = math.cos(a), math.sin(a); y = 4.62; s.paint('k%d' % k, 'glaze', C(C_[k])); s.tube([(c * .28, y, d * .28), (c * .78, y + .10, d * .78), (c * .92, y + .02, d * .92)], [.022, .018, .014], 'iron', n=5, bone=K); j = s.joint('Kettle%d' % k, (c * .92, y, d * .92), 'Ring'); s.move(j, 3.2 + .2 * (k % 3), None, k * .6, rz=[0, 6, 0, -6]); q = .15 + .03 * (k % 3); y0 = y - .16 - q * 1.9
        with s.at((c * .92, y0, d * .92), (0, -math.degrees(a) + 40 * k, 0), bone=j):
            turned(s, [(q * .80, 0), (q, q * .35), (q * .92, q * .9), (q * .50, q * 1.25), (0, q * 1.28)], 'k%d' % k, n=11); s.tube(bend([(q * .8, q * .5, 0), (q * 1.4, q * .8, 0), (q * 1.55, q * 1.35, 0)], 4), [(0, q * .24), (1, q * .13)], 'k%d' % k, n=6); s.tube(bend([(-q * .75, q * .95, 0), (-q * .4, q * 1.85, 0), (q * .4, q * 1.85, 0), (q * .75, q * .95, 0)], 6), .014, 'gold', n=5); s.tube([(0, q * 1.74, 0), (0, y - y0 - .0, 0)], .008, 'iron', n=4)
            l = s.joint('Lid%d' % k, (0, q * 1.26, 0), 'Kettle%d' % k); s.move(l, 1.3 + .1 * k, .6, k * .3, rz=[0, 14, -10, 8, 0]); turned(s, [(q * .46, q * 1.24), (q * .34, q * 1.40), (0, q * 1.44)], 'gold', n=9, bone=l); ball(s, (0, q * 1.52, 0), q * .13, 'k%d' % k, n=6, k=4, bone=l); s.fx('steam', (q * 1.55, q * 1.4, 0), 'Kettle%d' % k, n=1, size=.12, rise=.35)
    W = s.joint('Big', (0, 2.05, 0)); s.move(W, 4.4, None, rz=[0, 4, 0, -4], rx=[2, 0, -2, 0]); s.tube([(0, 2.90, 0), (0, 1.80, 0)], .020, 'iron', n=5); s.tube([(-.62, 2.86, 0), (.62, 2.86, 0)], .030, 'iron', n=5); s.tube(bend([(-.24, 1.42, 0), (-.16, 1.84, 0), (.16, 1.84, 0), (.24, 1.42, 0)], 7), .022, 'iron', n=6, bone=W); turned(s, [(.26, 1.02), (.34, 1.10), (.32, 1.32), (.18, 1.46), (.17, 1.50), (0, 1.52)], 'iron', n=14, bone=W, crease=50); s.tube(bend([(.28, 1.14, 0), (.50, 1.24, 0), (.54, 1.44, 0)], 4), [(0, .075), (1, .042)], 'iron', n=7, bone=W); ball(s, (0, 1.55, 0), .045, 'gold', n=7, k=4, bone=W); s.fx('steam', (.55, 1.48, 0), 'Big', n=4, size=.20, rise=.7)
    for k, a in enumerate((.2, 1.9, 3.5, 5.0)):          # mugs keeping warm on the rim
        p = np.array([math.cos(a) * .84, .598, math.sin(a) * .84]); turned(s, [(.050, 0), (.055, .10), (.045, .10), (.042, .03), (0, .03)], 'k%d' % (k * 2 % 8), p, n=9); s.ringtube(p + [math.cos(a) * .065, .055, math.sin(a) * .065], .030, .010, 'k%d' % (k * 2 % 8), n=8, k=3, rot=(0, -math.degrees(a), 0))
    s.fx('sparks', (0, .8, 0), n=7, spread=.4, rise=1.1); s.fx('halo', (0, 1.0, 0), size=3.4, alpha=.40, colour='#ff9a40')


# ------------------------------------------------------------------ the inn
@prop('Hall', solid=.9, dens=30)
def LogDesk(s):
    """The inn's desk: a fallen oak 7.2 long, planed flat on top at 1.1, that was somebody's before it was an inn's. The somebodies still live in it, and hand up the keys. Facing +z."""
    TREE.on(s); s.paint('bark', 'oak', C('#7a5236'), grain='x'); s.paint('cut', 'plain', C('#e8c088'), brush=.3); s.paint('ring', 'plain', C('#b8804a')); s.paint('sq', 'velvet', C('#d8703a')); s.paint('sqb', 'velvet', C('#ffe8c8')); s.paint('moss', 'foliage', C('#7ab048'), color2=C('#c8e080')); s.paint('door0', 'glaze', C('#e8604a')); s.paint('door1', 'glaze', C('#5a9ad8')); s.paint('door2', 'glaze', C('#ffc850')); X = np.linspace(-3.45, 3.45, 9); r = np.random.default_rng(6); S_ = [(math.cos(a), math.sin(a)) for a in np.linspace(math.radians(-128), math.radians(150), 11)]; R = []
    for k, x in enumerate(X):
        q = .62 + .04 * math.sin(k * 1.9); R.append([(x, .56 + d * q * 1.0 if .56 + d * q < 1.06 else 1.06, .06 + c * q * .92 + .10 * math.sin(k * 1.3)) for c, d in S_])
    s.rings([[(x, max(.0, y), z) for x, y, z in ring] for ring in R], 'bark', closed=False, cap0=False, cap1=False, crease=60); [layers(s, [(z, y) for _, y, z in ring], [(0, -.02), (0, .02)], 'cut', (ring[0][0], 0, 0), (0, -90, 0), crease=20) for ring in (R[0], R[-1])]
    for q, ring in ((-1, R[0]), (1, R[-1])):             # its years
        [s.tube([(q * 3.474, .56 + math.sin(a) * w, .06 + math.cos(a) * w * .92) for a in np.linspace(0, TAU, 13)], .012, 'ring', n=3, cap0=False, cap1=False) for w in (.14, .28, .42)]
    front = lambda x: float(np.interp(x, X, [.06 + (.62 + .04 * math.sin(k * 1.9)) * .92 + .10 * math.sin(k * 1.3) for k in range(9)]))
    board(s, oval(3.72, .56, 22, power=6), .075, 'plank', (0, 1.105, .02), (-90, 0, 0), bevel=.02); block(s, (0, .52, -.42), (6.7, 1.02, .05), 'dplank', .01)
    for q in (-1, 1):                                    # a branch at each end, with a lamp on it
        P = bend([(q * 3.2, .8, .2), (q * 3.66, 1.3, .18), (q * 3.60, 1.9, .10), (q * 3.24, 2.14, .06)], 7); s.tube(P, [(0, .15), (1, .035)], 'bark', n=7, crease=80); l = s.joint('Lamp%d' % (q > 0), P[-1]); s.move(l, 4.0, None, .5 * (q > 0), rz=[0, 6, 0, -6]); e = np.array(P[-1]); s.tube([e, e - [0, .12, 0]], .008, 'gold', n=3, bone=l); turned(s, [(.02, -.10), (.13, -.18), (.14, -.24), (.02, -.22)][::-1], 'gold', e, n=9, bone=l); ball(s, e - [0, .30, 0], (.10, .12, .10), 'glow', n=9, k=5, bone=l); lit(s, tuple(e - [0, .3, 0]), 1.4, l, .4); [blade(s, P[k], np.array(P[k]) + d, .12, 'leaf', .2, None, 3) for k, d in ((3, (q * .20, .16, .06)), (4, (q * .10, .22, -.08)), (5, (-q * .10, .24, .06)))]
    for k, (x, m) in enumerate(((-2.2, 'door0'), (-.55, 'door1'), (1.6, 'door2'))):      # three front doors
        z = front(x) + .025; s.ringtube((x, .50, z - .02), .235, .050, 'woodt', n=14, k=4); ball(s, (x - .215, .50, z + .015), .040, 'iron', n=6, k=4); layers(s, sized(oval(1, 1, 14), .21), [(0, 0), (0, .012)], 'night', (x, .50, z - .03)); d = s.joint('Door%d' % k, (x - .20, .50, z + .02)); s.move(d, 9.0 + k, 3.4, 2.2 * k, ry=[0, -70, -76, -70, 0]); layers(s, sized(oval(1, 1, 14), .20), [(0, -.006), (.01, .030)], m, (x, .50, z), bone=d); s.tube([(x - .215, .43, z + .015), (x - .215, .57, z + .015)], .022, 'gold', n=5, bone=d); ball(s, (x + .13, .50, z + .045), .020, 'gold', n=6, k=4, bone=d); s.stamp('leaf', (x, .55, z + .032), .16, '#fff4d0', only=m)
        a = s.joint('Who%d' % k, (x, .42, z - .10)); s.move(a, 9.0 + k, 3.4, 2.2 * k, z=[-.05, .02, .06, .02, -.05]); ball(s, (x, .47, z - .07), (.105, .100, .095), 'sq', n=9, k=5, bone=a); ball(s, (x, .435, z + .005), (.060, .050, .045), 'sqb', n=8, k=4, bone=a); ball(s, (x, .455, z + .050), .016, 'nose', n=5, k=3, bone=a); [s.tube([(x + q * .055, .55, z - .07), (x + q * .065, .62, z - .08)], [(0, .026), (1, .003)], 'sq', n=4, bone=a) for q in (-1, 1)]; [ball(s, (x + q * .040, .495, z + .012), .015, 'ink', n=5, k=3, bone=a) for q in (-1, 1)]
    [ball(s, (x, 1.10, z), (w, .06, d), 'moss', n=8, k=4) for x, z, w, d in ((-3.3, .34, .30, .16), (3.1, .40, .36, .14), (.7, .50, .30, .08))]
    for x, h, w in ((-3.05, .20, .10), (-2.86, .13, .07), (2.72, .18, .09), (2.92, .12, .06), (.62, .12, .07)):
        z = front(x) + .04; s.tube([(x, .22, z - .24), (x, .20, z - .06), (x, .16 + h, z)], .022, 'sqb', n=5); turned(s, [(w, .15 + h), (w * .8, .19 + h), (0, .23 + h)], 'glow', (x, 0, z), n=8, cap0=True)
    # the bell, the book, the quill, and a squirrel on the desk who takes your name
    b = s.joint('Bell', (.9, 1.18, .24)); s.move(b, 6.0, .5, tall=[1, .80, 1.10, 1]); turned(s, [(.10, 1.145), (.105, 1.16), (0, 1.162)], 'woodt', (.9, 0, .24), n=11); turned(s, [(.085, 1.158), (.080, 1.20), (.045, 1.235), (0, 1.245)], 'gold', (.9, 0, .24), n=11, bone=b); ball(s, (.9, 1.255, .24), .015, 'gold', n=6, k=4, bone=b); tome(s, (-.05, 1.143, .16), (.62, .10, .44), 2, (0, 8, 0), open_=True); q_ = s.joint('Quill', (.22, 1.25, .20)); s.move(q_, 2.2, None, x=[-.30, -.10, -.22, .0, -.30], rz=[0, 6, -4, 5, 0]); blade(s, (.22, 1.235, .22), (.36, 1.56, .10), .09, 'white', .15, q_, 3)
    f = s.joint('Clerk', (-1.25, 1.14, 0)); s.look(f, 6, 40, 16); s.move(f, 4.0, None, tall=[1, 1.05, 1, .98]); ball(s, (-1.25, 1.33, -.02), (.135, .19, .125), 'sq', n=11, k=7, bone=f); ball(s, (-1.25, 1.31, .07), (.090, .14, .065), 'sqb', n=9, k=5, bone=f); ball(s, (-1.25, 1.60, .01), (.125, .115, .120), 'sq', n=11, k=6, bone=f); ball(s, (-1.25, 1.565, .105), (.065, .050, .045), 'sqb', n=8, k=5, bone=f); ball(s, (-1.25, 1.585, .15), .017, 'nose', n=5, k=4, bone=f); [s.tube([(-1.25 + q * .07, 1.69, 0), (-1.25 + q * .085, 1.79, -.01)], [(0, .032), (1, .004)], 'sq', n=5, bone=f) for q in (-1, 1)]; [ball(s, (-1.25 + q * .052, 1.625, .108), .019, 'ink', n=6, k=4, bone=f) for q in (-1, 1)]; t = s.joint('Brush', (-1.25, 1.20, -.13), 'Clerk'); s.move(t, 2.6, None, rz=[0, 8, 0, -8]); s.tube(bend([(-1.25, 1.18, -.10), (-1.25, 1.26, -.34), (-1.25, 1.62, -.36), (-1.25, 1.84, -.22), (-1.25, 1.80, -.10)], 7), [(0, .04), (.4, .12), (.8, .13), (1, .05)], 'sq', n=8, bone=t, crease=80); s.ringtube((-1.25, 1.455, .02), .115, .022, 'cloth', n=10, k=4, rot=(80, 0, 0), bone=f)
    [s.tube([(-1.25 + q * .10, 1.40, .06), (-1.25 + q * .15, 1.30, .14), (-1.25 + q * .034, 1.275, .172)], [.035, .030, .028], 'sq', n=5, bone=f) for q in (-1, 1)]; key_(s, (-1.25, 1.325, .128), .17, 'gold', None, f, 90); [key_(s, (1.70 + .26 * k, 1.090, .580), .20, 'gold', ('cloth', 'accent', 'leaf')[k], s.joint('Tag%d' % k, (1.70 + .26 * k, 1.09, .58))) for k in range(3)]; [s.move(s_, 3.0 + .3 * k, None, k, rz=[0, 7, 0, -7]) for k, s_ in enumerate(('Tag0', 'Tag1', 'Tag2'))]
    s.fx('leaves', (3.3, 2.2, .1), n=2, spread=.3, rise=1.0); s.fx('fireflies', (0, 1.5, .3), n=5, spread=1.6, rise=.3)


@prop('Hall', solid=.9, dens=30)
def PigeonHoles(s):
    """A wall of pigeonholes, 7.5 wide, 3 high and .55 deep, its back at z 0: keys in most of them, letters in some, and pigeons. A clock like a sunrise over it."""
    INN.on(s); s.paint('pg', 'velvet', C('#a8b0c8')); s.paint('pg2', 'velvet', C('#7a6aa8')); s.paint('beak', 'glaze', C('#f0a040')); s.paint('env', 'paper', C('#fff4dc')); s.paint('hole', 'plain', C('#3a2430')); W, D = 7.5, .52; s.mesh([(-W / 2, 0, .02), (W / 2, 0, .02), (W / 2, 2.86, .02), (-W / 2, 2.86, .02)], [(0, 1, 2, 3)], 'hole', orient=False); r = np.random.default_rng(2)
    [block(s, (0, .06 + .70 * k, D / 2 + .01), (W, .085, D), 'woodx', .014) for k in range(5)]; [block(s, (-W / 2 + .05 + (W - .10) / 8 * k, 1.44, D / 2), (.085, 2.78, D - .03), 'woody', .012) for k in range(9)]; cw = (W - .10) / 8
    for row in range(4):
        for k in range(8):
            x, y = -W / 2 + .05 + cw * (k + .5), .105 + .70 * row; what = (row * 5 + k * 3) % 8; [block(s, (x + q * (cw / 2 - .07), y + .55, D - .03), (.09, .09, .03), 'woodx', .01, (0, 0, 45)) for q in (-1, 1)]
            if what in (0, 3):                           # somebody in
                n = '%d%d' % (row, k); j = s.joint('Pg' + n, (x, y, .30)); s.look(j, 5, 50, 14); s.move(j, 5.0 + .4 * k, 2.2, .5 * k + row, z=[-.05, .10, .13, .10, -.05]); s.move(j, 2.1, None, .3 * k, tall=[1, 1.05, 1]); ball(s, (x, y + .18, .26), (.15, .17, .19), 'pg', n=9, k=6, bone=j); ball(s, (x, y + .28, .33), (.10, .12, .10), 'pg2', n=8, k=5, bone=j); ball(s, (x, y + .405, .37), (.085, .080, .088), 'pg', n=9, k=5, bone=j); s.tube([(x, y + .40, .44), (x, y + .385, .52)], [(0, .026), (1, .004)], 'beak', n=5, bone=j); [(ball(s, (x + q * .062, y + .425, .415), .022, 'glow', n=6, k=4, bone=j), ball(s, (x + q * .070, y + .427, .428), .012, 'ink', n=5, k=3, bone=j)) for q in (-1, 1)]; [s.tube([(x + q * .05, y - .002, .30), (x + q * .05, y + .06, .28)], .014, 'beak', n=4, bone=j) for q in (-1, 1)]
            elif what in (1, 4, 6):                      # a key on its hook
                j = s.joint('Key%d%d' % (row, k), (x, y + .575, .44)); s.move(j, 3.4 + .17 * k, None, k + row, rz=[0, 5, 0, -5]); s.tube([(x, y + .63, .44), (x, y + .545, .44)], .011, 'gold', n=4); key_(s, (x, y + .565, .44), .34, ('gold', 'copper', 'silver')[(row + k) % 3], ('cloth', 'accent', 'leaf', 'cloth2')[(row * 3 + k) % 4], j)
            elif what in (2, 7):
                [block(s, (x - .10 + .10 * m, y + .128, .30 + .03 * m), (.30, .24, .014), 'env', 0, (-12, 0, -8 + 9 * m)) for m in range(2)]; ball(s, (x, y + .138, .342), (.026, .026, .012), 'red', n=6, k=3)
            else:
                books(s, (x, y - .008, .28), 3, seed=row * 8 + k, w=.30, d=.34)
    block(s, (0, 2.93, D / 2 + .03), (W + .14, .09, D + .10), 'darkx', .02); [ball(s, (q * W / 2, 3.03, .3), .10, 'gold', n=9, k=5) for q in (-1, 1)]
    layers(s, [(1.05 * math.cos(a), 1.05 * math.sin(a)) for a in np.linspace(0, math.pi, 13)], [(.03, -.06), (0, -.03), (0, .03), (.03, .06)], 'woodt', (0, 2.96, .30)); g = s.joint('Rays', (0, 2.98, .28)); s.move(g, 6.0, None, big=[1, 1.04, 1]); [layers(s, [(-.08, .86), (.08, .86), (.10, 1.02), (0, 1.02 + (.42 if k % 2 else .26)), (-.10, 1.02)], [(0, -.02), (0, .02)], 'gold', (0, 2.96, .28), (0, 0, a), bone=g) for k, a in enumerate(np.linspace(-84, 84, 13))]; layers(s, sized(oval(1, 1, 18), .42), [(0, 0), (.01, .02)], 'white', (0, 3.46, .36)); s.ringtube((0, 3.46, .38), .43, .030, 'gold', n=18, k=4); [ball(s, (math.sin(a) * .35, 3.46 + math.cos(a) * .35, .385), .020, 'ink', n=5, k=3) for a in np.linspace(0, TAU, 13)[:-1]]
    for k, (l, ev) in enumerate(((.30, 12.0), (.20, 60.0))):
        h = s.joint('Hand%d' % k, (0, 3.46, .39)); s.move(h, ev, None, rz=[0, -360]); s.tube([(0, 3.46, .392 + .010 * k), (0, 3.46 + l, .392 + .010 * k)], [.018, .008], 'ink', n=4, bone=h)
    s.fx('feathers', (1.4, 2.2, .5), n=2, spread=.6, rise=1.4); s.fx('feathers', (-2.2, 2.6, .5), n=2, spread=.5, rise=1.4)


# ------------------------------------------------------------------ shops
@prop('Hall', solid=.85)
def MimicCounter(s):
    """A shop's counter, 2.5 wide, that doesn't let you leave without paying: a chest with its lid shut, more or less, and today's bottles set out on it."""
    SAGA.on(s); s.paint('chest', 'oak', C('#a8582a'), grain='x', planks=4); s.paint('tooth', 'plain', C('#fff4e0')); s.paint('tongue', 'velvet', C('#ff6a8a')); s.paint('mouth', 'plain', C('#3a1424')); [s.paint('v%d' % k, 'glass', C(c), glow=.6) for k, c in enumerate(('#ff5a7a', '#6ad0ff', '#8af060', '#ffc050', '#c080ff'))]
    block(s, (0, .36, 0), (2.30, .66, .82), 'chest', .03); [block(s, (q * x, .36, 0), (.12, .70, .87), 'gold', .012) for q in (-1, 1) for x in (.52, 1.10)]; [ball(s, (q * 1.0, .055, z), (.11, .055, .11), 'gold', n=8, k=4) for q in (-1, 1) for z in (-.30, .30)]
    L = s.joint('Lid', (0, .72, -.40)); s.move(L, 6.0, 2.4, rx=[0, -4, -5, -2, -4.5, 0]); s.move(L, 2.0, 1.2, near=2.0, rx=[0, -5, -1, -5, 0]); block(s, (0, .72, .0), (2.20, .10, .74), 'mouth', .01)
    [ball(s, (q * .80, .745, -.42), (.085, .060, .060), 'gold', n=8, k=5) for q in (-1, 1)]; [ball(s, (q * .80, .765, -.42), (.060, .070, .055), 'iron', n=7, k=4, bone=L) for q in (-1, 1)]
    [s.tube([(x, .70, .395), (x + .01, .79 + .03 * (k % 2), .43)], [(0, .046), (1, .004)], 'tooth', n=4) for k, x in enumerate(np.linspace(-1.0, 1.0, 11))]
    with s.at((0, 0, 0), bone=L):
        s.rings([[(x, y, z) for y, z in ((.80, -.42), (.80, .42), (.94, .46), (1.04, .40), (1.06, .0), (1.04, -.40), (.94, -.44))] for x in (-1.18, 1.18)], 'chest', crease=30); [s.rings([[(q * x + d, y, z) for y, z in ((.79, -.44), (.79, .44), (.94, .485), (1.055, .42), (1.075, .0), (1.055, -.42), (.94, -.465))] for d in (-.06, .06)], 'gold', crease=30) for q in (-1, 1) for x in (.52, 1.10)]; [s.tube([(x, .82, .43), (x + .01, .72 - .03 * (k % 2), .455)], [(0, .046), (1, .004)], 'tooth', n=4) for k, x in enumerate(np.linspace(-.9, .9, 10))]
        eyes(s, (0, .945, .47), .36, .075, '#8af060', 'chest', parent='Lid', every=3.6); block(s, (0, 1.095, -.02), (2.44, .045, .92), 'cloth', .01); [tassel(s, (q * 1.20, 1.08, z), .11, 'trim') for q in (-1, 1) for z in (-.44, .42)]
        for k, (x, z, kind, q, h) in enumerate(((-.96, .10, 'round', .10, .30), (-.74, -.16, 'cone', .10, .34), (-.60, .18, 'round', .075, .22), (-.40, -.08, 'cone', .075, .27), (.98, -.10, 'round', .11, .33))):
            bottle(s, (x, 1.115, z), kind, q, h, 'v%d' % k)
        c = np.array([.30, 1.115, -.06]); turned(s, [(.13, 0), (.12, .03), (.03, .06), (.022, .44), (0, .46)], 'gold', c, n=11); B = s.joint('Beam', c + [0, .44, 0], 'Lid'); s.move(B, 5.0, None, rz=[0, 9, -3, -9, 3, 0]); s.tube([c + [-.30, .44, 0], c + [0, .47, 0], c + [.30, .44, 0]], [.010, .018, .010], 'gold', n=5, bone=B)
        for q in (-1, 1):
            p = s.joint('Pan%d' % (q > 0), c + [q * .30, .44, 0], 'Beam'); s.move(p, 5.0, None, rz=[0, -9, 3, 9, -3, 0]); [s.tube([c + [q * .30, .44, 0], c + [q * .30 + a, .20, b]], .004, 'gold', n=3, bone=p) for a, b in ((.08, 0), (-.045, .07), (-.045, -.07))]; turned(s, [(.02, .165), (.07, .175), (.095, .205), (.08, .195), (0, .185)], 'gold', c + [q * .30, 0, 0], n=11, bone=p); ball(s, c + [q * .30, .225, 0], .045, 'gem' if q < 0 else 'glow', n=7, k=4, bone=p)
    t = s.joint('Tongue', (.62, .74, .40)); s.move(t, 6.0, 2.4, z=[-.30, .02, .05, .02, -.02, -.30]); s.tube(bend([(.62, .745, .10), (.62, .745, .42), (.66, .60, .56), (.64, .44, .55)], 6), [(0, .10), (.6, .10), (1, .04)], 'tongue', n=8, flat=(1, .30), bone=t, crease=80); s.fx('coins', (0, .9, .5), n=3, spread=.4, rise=.3); s.fx('bubbles', (-.75, 1.5, 0), n=4, spread=.25, rise=.4)


@prop('Hall', solid=.9)
def RavenDesk(s):
    """Where cards are sold, 2.4 wide: nobody's ever worked out how it's like a raven, but this one is. He keeps a pack in the air between his wings, on a wire."""
    READ.on(s); s.paint('rav', 'velvet', C('#2c2844')); s.paint('ravq', 'velvet', C('#4a4470')); s.paint('beak', 'glaze', C('#5a5468')); s.paint('cardb', 'velvet', C('#6a3a9a'), motif='star', motif_size=.09, motif_color='#ffd870'); s.paint('cardf', 'paper', C('#fff6e0')); s.paint('edge', 'gilt', C('#ffd060'))
    O = oval(1.16, .46, 20, power=5); s.rings([[(x * k, y, z * k) for x, z in O] for y, k in ((0, .94), (.06, .94), (.10, .88), (.90, .92), (.98, 1.0))], ['darkx', 'darkx', 'planky', 'planky'], cap1='darkx', crease=30); board(s, oval(1.26, .54, 22, power=5), .07, 'woodx', (0, 1.02, 0), (-90, 0, 0), bevel=.02); s.tube([(x, 1.02, z) for x, z in oval(1.265, .545, 22, power=5) + oval(1.265, .545, 22, power=5)[:2]], .018, 'gold', n=4, cap0=False, cap1=False)
    [layers(s, sized(q, .17), [(0, 0), (.012, .026)], 'gold', (x, .50, .43 if abs(x) < .1 else .415)) for q, x in ((star(1, .45), 0), (MOON, -.62), (HEART, .62))]; [s.tube([(x, .14, .425 - .05 * (abs(x) > .8)), (x, .90, .44 - .05 * (abs(x) > .8))], .022, 'gold', n=4) for x in (-.92, -.32, .32, .92)]
    for k, (x, n) in enumerate(((-.96, 4), (.98, 6))):   # packs, gilt-edged
        [block(s, (x, 1.068 + .036 * j, .10), (.20, .034, .30), 'cardb' if j % 2 else 'edge', .004, (0, 9 * math.sin(j * 5 + k), 0)) for j in range(n)]
    b = s.joint('Raven', (0, 1.06, -.12)); s.move(b, 3.0, None, tall=[1, 1.03, 1, .98]); s.look(b, 5, 20, 8); ball(s, (0, 1.36, -.14), (.21, .30, .20), 'rav', n=12, k=7, bone=b); h = s.joint('Head', (0, 1.62, -.10), 'Raven'); s.look(h, 5, 40, 20); s.move(h, 5.4, 1.0, rz=[0, 14, 14, -8, 0]); ball(s, (0, 1.71, -.08), (.145, .135, .150), 'rav', n=11, k=7, bone=h); s.tube([(0, 1.70, .04), (0, 1.69, .17), (0, 1.63, .27)], [.055, .042, .006], 'beak', n=7, bone=h); [(ball(s, (q * .085, 1.745, .030), .034, 'glow', n=8, k=5, bone=h), ball(s, (q * .092, 1.747, .054), .018, 'ink', n=6, k=4, bone=h)) for q in (-1, 1)]; s.ringtube((.090, 1.745, .056), .046, .007, 'gold', n=10, k=3, bone=h); s.tube([(.13, 1.72, .05), (.16, 1.50, .10), (.09, 1.36, .07)], .005, 'gold', n=3, bone=h); [s.tube([(q * .08, 1.06, -.06), (q * .08, 1.14, -.10)], .020, 'beak', n=5) for q in (-1, 1)]
    s.tube([(0, 1.20, -.26), (0, 1.10, -.44), (0, 1.04, -.58)], [.12, .09, .05], 'ravq', n=6, flat=(1.4, .35), bone=b)
    for q in (-1, 1):
        w = s.joint('Wing%d' % (q > 0), (q * .17, 1.50, -.12), 'Raven'); s.move(w, 3.0, None, rz=[0, 8 * q, 0, -5 * q]); s.tube([(q * .15, 1.50, -.12), (q * .48, 1.64, -.02), (q * .66, 1.52, .16)], [.075, .060, .030], 'rav', n=6, bone=w); [blade(s, np.array([q * (.30 + .08 * m), 1.58 - .008 * m, -.06 + .05 * m]), np.array([q * (.36 + .13 * m), 1.18 + .04 * m, -.06 + .07 * m]), .13, 'ravq' if m % 2 else 'rav', .05, w, 3) for m in range(5)]
    A = bend([(-.64, 1.52, .17), (-.36, 1.92, .20), (0, 2.06, .20), (.36, 1.92, .20), (.64, 1.52, .17)], 12); c = s.joint('Arc', (0, 1.5, .18), 'Raven'); s.move(c, 3.0, None, y=[0, .03, 0, -.02]); s.tube(A, .0055, 'gold', n=3, bone=c)
    for k in range(9):                                   # the pack, going over
        u = (k + .5) / 9 * (len(A) - 1); m = int(u); p = np.array(A[m]) * (1 - u + m) + np.array(A[m + 1]) * (u - m); d = np.array(A[m + 1]) - np.array(A[m]); a = math.degrees(math.atan2(d[1], d[0])); j = s.joint('Card%d' % k, p, 'Arc'); s.move(j, 3.6, 1.0, .22 * k, ry=[0, 180, 360]); layers(s, oval(.062, .092, 10, power=9), [(0, -.004), (0, .004)], 'edge', p, (0, 0, a), front='cardb', back='cardf', bone=j)
    s.fx('sparkle', (0, 1.95, .2), n=5, spread=.45, rise=.2); s.fx('feathers', (0, 1.6, -.1), n=2, spread=.3, rise=.6, colour='#6a60a0')


@prop('Hall', n=2, solid=.95)
def CakeParade(s, i):
    """The Golden Crumb's counter, 3 m wide, front +z, top at 1.24. 0 three round tables that turn, under glass, 1 a sugar railway: the cakes go by."""
    CAKE.on(s); s.paint('gls', 'glass', C('#e8f8ff')); s.paint('ic0', 'glaze', C('#ff9ac0')); s.paint('ic1', 'glaze', C('#fff4e8')); s.paint('ic2', 'glaze', C('#8a4a30')); s.paint('ic3', 'glaze', C('#a8e0c8')); s.paint('ic4', 'glaze', C('#ffd870')); s.paint('sp', 'plain', C('#f0c890'), brush=.2); s.paint('ch', 'glaze', C('#e83a4a')); s.paint('stripe', 'velvet', C(('#ff8ab8', '#8ac8f0')[i]), motif='stripes', motif_size=.14, motif_color='#fff8f0'); s.paint('bulb', 'glow', C('#ffe890'), hot=C('#ffffff')); r = np.random.default_rng(i + 3)

    def cake(p, q, kind, m, bone=None):
        """0 a tall iced one with a cherry, 1 a slice, 2 a bun with cream, 3 a ring."""
        p = np.array(p, float)
        if kind == 0:
            turned(s, [(q, 0), (q, q * .55), (q * .72, q * .60), (q * .72, q * 1.05), (0, q * 1.10)], m, p, n=11, bone=bone, crease=30); [ball(s, p + [math.cos(a) * q * .90, q * .58, math.sin(a) * q * .90], q * .15, 'ic1', n=5, k=3, bone=bone) for a in np.linspace(0, TAU, 7)[:-1]]; ball(s, p + [0, q * 1.18, 0], q * .18, 'ch', n=7, k=4, bone=bone)
        elif kind == 1:
            a = r.uniform(0, 6); T = [(0, 0)] + [(math.cos(a + t) * q * 1.4, math.sin(a + t) * q * 1.4) for t in (-.42, -.14, .14, .42)]; [s.rings([[p + [x, y0, z] for x, z in T], [p + [x, y1, z] for x, z in T]], mm, crease=20, bone=bone) for y0, y1, mm in ((0, q * .32, 'sp'), (q * .32, q * .44, 'ic1'), (q * .44, q * .72, 'sp'), (q * .72, q * .88, m))]; ball(s, p + [math.cos(a) * q * 1.0, q * .98, math.sin(a) * q * 1.0], q * .16, 'ch', n=6, k=4, bone=bone)
        elif kind == 2:
            turned(s, [(q * .60, 0), (q * .82, q * .55)], 'sp', p, n=9, bone=bone); turned(s, [(q * .86, q * .50), (q * .80, q * .72), (q * .50, q * .95), (q * .16, q * 1.25), (0, q * 1.30)], m, p, n=9, bone=bone); ball(s, p + [q * .2, q * 1.02, q * .3], q * .13, 'ch', n=5, k=4, bone=bone)
        else:
            s.ringtube(p + [0, q * .34, 0], q * .62, q * .34, 'sp', n=11, k=6, rot=(90, 0, 0), bone=bone); s.ringtube(p + [0, q * .44, 0], q * .62, q * .30, m, n=11, k=6, rot=(90, 0, 0), bone=bone); [s.tube([p + [math.cos(a) * q * .62 - .008, q * .715, math.sin(a) * q * .62], p + [math.cos(a) * q * .62 + .008, q * .715, math.sin(a) * q * .62 + .01]], q * .035, ('ch', 'ic3', 'ic4')[k % 3], n=3, bone=bone) for k, a in enumerate(np.linspace(0, TAU, 8)[:-1])]
    block(s, (0, .24, 0), (2.92, .46, .84), 'stripe', .02); block(s, (0, .035, 0), (3.02, .07, .94), 'darkx', .015); s.tube([(-1.47, .475, .43), (1.47, .475, .43)], .024, 'gold', n=5); [ball(s, (x, .40, .435), .022, 'bulb', n=5, k=3) for x in np.linspace(-1.35, 1.35, 10)]
    [block(s, (q * 1.45, .84, -.04), (.065, .77, .76), 'woodt', .012) for q in (-1, 1)]; block(s, (0, 1.235, -.14), (3.04, .065, .62), 'woodx', .018); G = [(.42, .49), (.45, .72), (.38, .98), (.17, 1.21)]; [s.mesh([(-1.42, y0, z0), (1.42, y0, z0), (1.42, y1, z1), (-1.42, y1, z1)], [(0, 1, 2, 3)], 'gls', orient=False) for (z0, y0), (z1, y1) in zip(G, G[1:])] if False else None
    for q in (-1, -.34, .34, 1):                         # brass ribs where the glass goes
        s.tube([(q * 1.42, y, z) for z, y in G], .013, 'gold', n=4)
    [s.tube([(-1.42, y, z), (1.42, y, z)], .010, 'gold', n=4) for z, y in G[1:3]]; s.mesh([(-1.42, .48, -.40), (1.42, .48, -.40), (1.42, 1.21, -.40), (-1.42, 1.21, -.40)], [(0, 1, 2, 3)], 'ic1', orient=False); s.mesh([(-1.45, .48, -.41), (1.45, .48, -.41), (1.45, 1.21, -.41), (-1.45, 1.21, -.41)], [(3, 2, 1, 0)], 'plank', orient=False); M = ('ic0', 'ic2', 'ic3', 'ic4', 'ic1')
    if i == 0:
        for k, x in enumerate((-.94, 0, .94)):
            j = s.joint('Table%d' % k, (x, .48, -.02)); spin(s, j, 11.0 + 2 * k, way=(-1) ** k); turned(s, [(.05, .46), (.04, .62), (.03, .80), (.03, .98)], 'gold', (x, 0, -.02), n=8, bone=j); [turned(s, [(R_, y), (R_ + .012, y + .012), (R_, y + .024), (0, y + .024)], 'ic1', (x, 0, -.02), n=16, bone=j) for R_, y in ((.375, .49), (.27, .76))]; [cake((x + math.cos(a) * .255, .512, -.02 + math.sin(a) * .255), .085, (m + k) % 4, M[(m * 2 + k) % 5], j) for m, a in enumerate(np.linspace(0, TAU, 7)[:-1])]; [cake((x + math.cos(a) * .165, .782, -.02 + math.sin(a) * .165), .066, (m + k + 1) % 4, M[(m + k) % 5], j) for m, a in enumerate(np.linspace(.4, TAU + .4, 5)[:-1])]; cake((x, .975, -.02), .075, 0, M[k], j)
    else:
        for z in (.10, -.02):
            s.tube([(-1.38, .493, z), (1.38, .493, z)], .013, 'silver', n=4)
        [block(s, (x, .477, .04), (.05, .022, .24), 'ic2', 0) for x in np.linspace(-1.32, 1.32, 19)]; T = s.joint('Train', (0, .501, .04)); s.move(T, 16.0, None, x=[-.42, .42, .42, -.42, -.42]); c = np.array([.66, .501, .04]); block(s, c + [-.01, .045, 0], (.36, .035, .155), 'ic2', .006, bone=T)
        s.tube([c + [-.14, .085, 0], c + [.14, .085, 0]], .062, 'ch', n=9, bone=T); block(s, c + [-.17, .11, 0], (.14, .17, .15), 'ic4', .012, bone=T); block(s, c + [-.17, .205, 0], (.18, .022, .18), 'ic0', .006, bone=T); turned(s, [(.020, .13), (.022, .19), (.036, .22)], 'gold', c + [.09, 0, 0], n=8, bone=T); s.fx('steam', tuple(c + [.09, .24, 0]), 'Train', n=3, size=.07, rise=.2); ball(s, c + [.145, .09, 0], (.02, .035, .035), 'bulb', n=7, k=4, bone=T); [ball(s, c + [x, .03, z], (.036, .036, .014), 'gold', n=8, k=4, bone=T) for x in (-.17, -.02, .10) for z in (-.07, .07)]
        for k in range(4):
            p = np.array([.33 - .33 * k, .501, .04]); block(s, p + [0, .055, 0], (.27, .035, .19), M[(k + 1) % 5], .008, bone=T); s.tube([p + [.13, .05, 0], p + [.20, .05, 0]], .010, 'gold', n=4, bone=T); [ball(s, p + [x, .034, z], (.038, .040, .022), 'gold', n=8, k=4, bone=T) for x in (-.08, .08) for z in (-.07, .07)]; cake(p + [0, .072, 0], .088, (0, 3, 1, 2)[k], M[k], T)
        for m, (y, n_) in enumerate(((.86, 9),)):
            block(s, (0, y, -.24), (2.86, .026, .28), 'gls', .006); [s.tube([(q * 1.38, y - .012, -.12), (q * 1.38, y - .012, -.36)], .012, 'gold', n=4) for q in (-1, 1)]; [cake((x, y + .012, -.24), .080, (k * 3 + 1) % 4, M[(k * 2) % 5]) for k, x in enumerate(np.linspace(-1.2, 1.2, n_))]
    # on the top: a till like a gingerbread house, and somebody's nose over the edge
    t = np.array([-1.12, 1.268, -.14]); block(s, t + [0, .13, 0], (.42, .26, .34), 'sp', .01); [s.mesh([t + p for p in ((-.25, .23, .21), (.25, .23, .21), (.25, .46, 0), (-.25, .46, 0))], [(0, 1, 2, 3)], 'ic2', crease=20, orient=False), s.mesh([t + p for p in ((.25, .23, -.21), (-.25, .23, -.21), (-.25, .46, 0), (.25, .46, 0))], [(0, 1, 2, 3)], 'ic2', crease=20, orient=False), [s.mesh([t + p for p in ((q * .205, .25, .195), (q * .205, .25, -.195), (q * .205, .462, 0))], [(0, 1, 2) if q > 0 else (2, 1, 0)], 'sp', orient=False) for q in (-1, 1)]]; s.tube([t + [-.25, .235, .205], t + [.25, .235, .205]], .020, 'ic1', n=5); [ball(s, t + [x, .12, .178], .026, ('ch', 'ic3', 'ic4')[k], n=6, k=4) for k, x in enumerate((-.12, 0, .12))]; D = s.joint('Drawer', t + [0, .05, .17]); s.move(D, 7.0, 1.6, z=[0, .10, .10, 0]); block(s, t + [0, .045, .075], (.30, .06, .23), 'woodx', .006, bone=D); ball(s, t + [0, .045, .20], .014, 'gold', n=5, k=3, bone=D)
    [cake((x, 1.266, -.14), .13, k_, m) for x, k_, m in ((-.52, 0, M[(1 + i) % 5]), (.02, 3, 'ic0'), (.50, 0, M[(3 + i) % 5]))]; s.paint('mus', 'velvet', C('#b0a0a8')); m_ = s.joint('Mouse', (1.08, 1.26, -.30)); s.move(m_, 5.0, None, y=[0, 0, -.20, -.20, 0, 0], ry=[0, 24, 24, -24, -24, 0]); ball(s, (1.08, 1.36, -.32), (.085, .10, .080), 'mus', n=9, k=6, bone=m_); ball(s, (1.08, 1.485, -.29), (.075, .065, .080), 'mus', n=9, k=5, bone=m_); [ball(s, (1.08 + q * .072, 1.55, -.30), (.050, .052, .016), 'mus', n=8, k=4, bone=m_) for q in (-1, 1)]; ball(s, (1.08, 1.475, -.21), .014, 'ch', n=5, k=3, bone=m_); [ball(s, (1.08 + q * .034, 1.50, -.222), .012, 'ink', n=5, k=3, bone=m_) for q in (-1, 1)]; s.fx('crumbs', (1.08, 1.46, -.2), n=4, spread=.10); s.fx('halo', (0, .85, .3), size=2.2, alpha=.18, colour='#ffe0b0')


@prop('Hall', solid=.9, dens=30)
def OwlBooth(s):
    """The theatre's ticket booth: a barn owl 4.6 high, a lit window with a brass grille in her front at 1.8, and a sill to put your money on. She looks to see who's with you."""
    EVEN.on(s); s.paint('ow', 'velvet', C('#c8884a'), motif='feather', motif_size=.26, motif_color='#9a5a2a'); s.paint('owf', 'velvet', C('#fff0d8')); s.paint('owd', 'velvet', C('#8a5230')); s.paint('beak', 'glaze', C('#f0a030')); s.paint('lit_', 'glow', C('#ffdc8a'), hot=C('#fff8d8')); s.paint('tick', 'paper', C('#ff9ab8'))
    n = 18; E = lambda rx, rz, y, dz=0: [(math.sin(a) * rx, y, math.cos(a) * rz + dz) for a in np.linspace(0, TAU, n + 1)[:-1]]; block(s, (0, .08, 0), (2.7, .16, 1.9), 'stone', .03); s.rings([E(1.12, .74, .14), E(1.34, .92, .7), E(1.38, .96, 1.6), E(1.20, .86, 2.5), E(.94, .72, 2.86)], 'ow', cap0=False, cap1=True, crease=60)
    layers(s, loop([(-.74, -1.02), (.74, -1.02), (.90, .10), (.72, .96), (0, 1.16), (-.72, .96), (-.90, .10)], 2), [(0, -.12), (.02, .05)], 'owf', (0, 1.48, .92), crease=40)
    A = [(-.52, 0), (.52, 0)] + arc_(0, .46, .52, 0, 180, 9); layers(s, [(x * 1.18, y * 1.10 - .06) for x, y in A], [(0, -.05), (0, .05), (.03, .08)], 'woodt', (0, 1.36, .97)); layers(s, A, [(0, .070), (0, .090)], 'lit_', (0, 1.36, .97)); [s.tube([(-.42 + .21 * k, 1.36, 1.085), (-.42 + .21 * k, 1.36 + .46 + math.sqrt(max(0, .52 ** 2 - (-.42 + .21 * k) ** 2)), 1.085)], .015, 'gold', n=4) for k in range(5)]; s.tube([(-.50, 1.74, 1.09), (.50, 1.74, 1.09)], .015, 'gold', n=4); block(s, (0, 1.30, 1.10), (1.42, .085, .42), 'woodx', .016); [s.tube([(q * .56, 1.26, 1.20), (q * .56, .98, .98)], .045, 'woodt', n=6) for q in (-1, 1)]; layers(s, sized(oval(1, 1, 12, power=6), .62, .15), [(0, 0), (.012, .03)], 'gold', (0, .80, .97)); [layers(s, sized(star(1, .45), .075), [(0, .03), (.004, .044)], 'cloth', (x, .80, .97)) for x in (-.36, 0, .36)]
    h = s.joint('Head', (0, 2.86, 0)); s.look(h, 9, 55, 10); s.move(h, 8.0, 1.6, ry=[0, 34, 34, -30, -30, 0]); s.rings([E(.90, .70, 2.80), E(1.16, .88, 3.16), E(1.14, .86, 3.60), E(.80, .62, 3.94), E(.24, .20, 4.06)], 'ow', cap0=True, cap1=True, crease=60, bone=h); layers(s, loop([(0, -.62), (.52, -.50), (.88, -.02), (.62, .46), (.20, .42), (0, .22), (-.20, .42), (-.62, .46), (-.88, -.02), (-.52, -.50)], 2), [(0, -.30), (0, .0), (.05, .06)], 'owf', (0, 3.36, .80), crease=40, bone=h); [s.tube([(q * .62, 3.84, .02), (q * .98, 4.42, .06)], [(0, .24), (1, .02)], 'owd', n=6, flat=(1, .5), bone=h) for q in (-1, 1)]; s.tube([(0, 3.34, .82), (0, 3.20, 1.02), (0, 3.02, .94)], [.10, .085, .008], 'beak', n=7, bone=h)
    with s.at((0, 0, 0), bone=h):
        eyes(s, (0, 3.44, .84), .80, .215, '#ffb830', 'owf', parent='Head', every=3.8)
    for q in (-1, 1):
        w = s.joint('Wing%d' % (q > 0), (q * 1.10, 2.56, 0)); s.move(w, 6.0, None, .4 * (q > 0), rz=[0, 3 * q, 0, -1 * q]); layers(s, [(0, .1), (.50, -.10), (.66, -.9), (.44, -1.6), (.10, -2.02), (-.16, -1.4), (-.30, -.4)][::1], [(.05, -.10), (0, 0), (.05, .08)], 'owd', (q * 1.32, 2.50, -.04), (0, q * 90, q * 5), bone=w); [s.tube([(q * (.36 + t * .16), .14, 1.02), (q * (.36 + t * .16), .05, 1.24)], [.075, .03], 'beak', n=6) for t in (-1, 0, 1)]
    t = s.joint('Ticket', (.30, 1.36, 1.20)); s.move(t, 5.0, 2.6, z=[-.24, -.12, 0, .02, -.24]); s.sheet(lambda u, v: np.array([.30 + (u - .5) * .13, 1.350 - .16 * max(0, v - .55) ** 1.4 * 3, 1.08 + .32 * v]), 3, 6, .006, 'tick', crease=70, bone=t); s.tube([(0, 4.05, 0), (0, 4.30, 0)], .03, 'gold', n=6, bone=h); layers(s, sized(MOON, .20), [(.012, -.03), (0, 0), (.012, .03)], 'glow', (.03, 4.44, 0), (0, 0, -20), bone=h)
    s.fx('halo', (0, 1.75, 1.2), size=2.2, alpha=.40, colour='#ffdc8a'); s.fx('feathers', (0, 3.2, .9), n=2, spread=.6, rise=1.8); s.fx('sparkle', (0, 4.4, 0), 'Head', n=3, spread=.2, rise=.1)


@prop('Hall', solid=True, dens=30)
def WormDesk(s):
    """The librarian's desk: a ring 2 m in radius and 1.1 high with a gap at the back, whose front is the spines of books too big to lend. A bookworm in spectacles does the stamping. The keeper sits in the middle, facing +z."""
    READ.on(s); s.paint('worm', 'velvet', C('#9ad05a')); s.paint('wormb', 'velvet', C('#f0f4b8')); f = lambda r, a, y: (r * math.cos(a), y, -r * math.sin(a)); A = np.linspace(math.radians(-215), math.radians(35), 15); s.rings([[f(r, a, y) for r, y in ((1.36, 0), (1.36, 1.0), (1.84, 1.0), (1.84, 0))] for a in A], 'darky', crease=20)
    s.rings([[f(r, a, y) for r, y in ((1.28, 1.0), (1.28, 1.08), (2.06, 1.08), (2.06, 1.0))] for a in A], 'woodx', crease=20); s.tube([f(2.065, a, 1.04) for a in A], .024, 'gold', n=4); s.rings([[f(r, a, y) for r, y in ((1.80, 0), (1.80, .10), (2.0, .10), (2.0, 0))] for a in A], 'darkx', crease=20)
    a = A[0] + .03; k = 0; rr = np.random.default_rng(5)
    while a < A[-1] - .05:                               # the spines
        w = min(rr.uniform(.085, .15), A[-1] - .02 - a); h = rr.uniform(.72, .88); m = 'b%d' % ((k * 3 + 1) % 8); R1 = 1.955 + .02 * (k % 2)
        with s.at(f(1.86, a + w / 2, .10), (0, math.degrees(a + w / 2) + 90, 0)):
            q = w * 1.90 / 2 - .008; s.rings([[(x, y, z) for x, z in ((-q, -.04), (-q, .06), (-q * .6, .105), (q * .6, .105), (q, .06), (q, -.04))] for y in (0, h)], m, crease=34); [block(s, (0, y * h, .088), (q * 1.7, .030, .055), 'gold', .004) for y in (.12, .30, .72, .90)]; layers(s, sized((star(1, .45), MOON, HEART, LEAFO, DIAMOND)[k % 5], min(.075, q * .7)), [(0, .10), (.003, .118)], 'gold', (0, h * .52, 0))
        a += w; k += 1
    for a, m in ((math.radians(8), 0), (math.radians(-188), 1)):          # two green lamps
        p = np.array(f(1.66, a, 1.08)); turned(s, [(.13, 0), (.12, .03), (.03, .05), (.024, .40), (0, .42)], 'gold', p, n=11); layers(s, [(-.20, 0), (.20, 0), (.13, .13), (-.13, .13)], [(0, -.12), (0, .12)], 'leaf', p + [0, .36, 0], (0, math.degrees(a) + 90, 0)); ball(s, p + [0, .345, 0], (.12, .035, .08), 'glow', n=8, k=4); s.fx('halo', tuple(p + [0, .3, 0]), size=1.3, alpha=.42)
    for a, n, sd in ((math.radians(-28), 6, 1), (math.radians(-160), 4, 4), (math.radians(-122), 7, 7)):
        books(s, f(1.68, a, 1.076), n, seed=sd, w=.30, d=.38)
    c = np.array(f(1.70, math.radians(-88), 1.08)); s.tube(bend([c + [-.52, .015, .02], c + [-.26, .07, -.10], c + [-.02, .08, -.02], c + [.10, .30, -.04], c + [.02, .54, .02]], 9), [(0, .03), (.25, .085), (1, .095)], 'worm', n=9, crease=80); w = s.joint('Worm', c + [.03, .50, 0]); s.look(w, 5, 40, 16); s.move(w, 4.0, 1.4, rx=[0, 16, 16, 0], y=[0, -.05, -.05, 0]); ball(s, c + [.02, .62, .04], (.135, .125, .130), 'worm', n=11, k=7, bone=w); ball(s, c + [.02, .585, .13], (.075, .050, .050), 'wormb', n=8, k=5, bone=w); [s.ringtube(c + [.02 + q * .060, .655, .160], .050, .009, 'gold', n=10, k=4, bone=w) for q in (-1, 1)]; [ball(s, c + [.02 + q * .058, .655, .140], .026, 'ink', n=7, k=4, bone=w) for q in (-1, 1)]; [s.tube([c + [.02 + q * .05, .73, .02], c + [.02 + q * .09, .84, .0]], [.012, .008], 'worm', n=4, bone=w) for q in (-1, 1)]; [ball(s, c + [.02 + q * .092, .85, 0], .022, 'glow', n=6, k=4, bone=w) for q in (-1, 1)]
    st = s.joint('Stamp', c + [.30, .012, .115]); s.move(st, 4.0, 1.4, rx=[0, -26, -26, 0, 0]); turned(s, [(.055, .012), (.055, .05), (.022, .07), (.030, .16), (0, .18)], 'red', c + [.30, 0, .06], n=9, bone=st); block(s, c + [.30, .006, .06], (.22, .012, .28), 'blank', .002); tome(s, c + [.62, 0, .02], (.44, .08, .34), 3, (0, -14, 0), open_=True)
    s.fx('letters', tuple(c + [.62, .15, .02]), n=4, spread=.2, rise=.6); s.fx('dust', (0, 1.8, 1.6), n=5, spread=1.0, rise=.5)


# ------------------------------------------------------------------ boards with a script's words on them
@prop('Hall', n=2, solid=True, dens=32)
def KeyDesk(s, i):
    """Where you're given a room of your own: a counter, and over it a slate to press (2.36 x 1.74, its middle 1.98 up, its face at z -.01), with the dorms' keys all round it. 4 m wide, facing +z. 0 two trees that keep them for leaves, an owl over all, 1 a fisherman's catch, and the gull who thinks they're hers."""
    (TREE, SEA)[i].on(s); s.paint('slate', 'plain', C('#1c1826'), brush=.1); s.paint('beak', 'glaze', C('#f0a030')); T = ('cloth', 'accent', 'leaf', 'cloth2', 'trim', 'b4'); r = np.random.default_rng(i + 1)
    block(s, (0, .06, .06), (3.62, .12, .74), 'darkx', .02); block(s, (0, .46, .04), (3.46, .74, .64), 'planky' if i == 0 else 'plank', .02); block(s, (0, .855, .06), (3.80, .08, .84), 'woodx', .025); block(s, (0, 1.93, -.10), (2.62, 2.10, .10), 'darkx', .02); layers(s, [(-1.24, -.93), (1.24, -.93), (1.24, .93), (-1.24, .93)], [(0, -.06), (0, -.010)], 'slate', (0, 1.98, 0))
    [block(s, (0, 1.98 + e * .955, -.03), (2.66, .085, .16), 'gold', .02) for e in (-1, 1)]; [block(s, (q * 1.285, 1.98, -.03), (.085, 1.98, .16), 'gold', .02) for q in (-1, 1)]
    for j in range(3):                                   # little drawers, one of which can't wait
        for k in range(8):
            x, y = -1.50 + .428 * k, .235 + .225 * j; d = s.joint('Drawer', (x, y, .36)) if (j, k) == (1, 5) else None; d and s.move(d, 6.0, 1.4, z=[0, .10, .02, .12, 0]); block(s, (x, y, .365 if d is None else .285), (.385, .19, .035 if d is None else .195), 'woodx' if (j + k) % 2 else 'palex', .010, bone=d); ball(s, (x, y, .392), .022, 'gold', n=6, k=4, bone=d)
    b = s.joint('Bell', (1.42, .92, .26)); s.move(b, 7.0, .5, tall=[1, .80, 1.10, 1]); turned(s, [(.10, .895), (.105, .91), (0, .912)], 'woodt', (1.42, 0, .26), n=11); turned(s, [(.085, .908), (.080, .95), (.045, .985), (0, .995)], 'gold', (1.42, 0, .26), n=11, bone=b); ball(s, (1.42, 1.005, .26), .015, 'gold', n=6, k=4, bone=b); tome(s, (-1.12, .895, .24), (.52, .08, .34), 1, (0, 6, 0), open_=True); q_ = s.joint('Quill', (-.86, .98, .26)); s.move(q_, 2.4, None, x=[-.26, -.10, -.18, 0, -.26], rz=[0, 6, -4, 5, 0]); blade(s, (-.90, .966, .28), (-.78, 1.27, .18), .08, 'white', .15, q_, 3)
    if i == 0:
        s.paint('moss', 'foliage', C('#8ac858'), color2=C('#d8f090'))
        for q in (-1, 1):
            P = bend([(q * 1.62, 0, .10), (q * 1.70, .9, .02), (q * 1.56, 1.9, -.04), (q * 1.62, 2.8, -.06), (q * 1.20, 3.42, -.06), (q * .42, 3.62, -.06)], 13); s.tube(P, [(0, .20), (.3, .13), (.8, .09), (1, .05)], 'woody', n=8, crease=80); [s.tube([(q * 1.64, .16, .08), (q * (1.64 + math.cos(a) * .34), .02, .10 + math.sin(a) * .34)], [.09, .02], 'woody', n=6) for a in (.4, 1.5, 2.6)]
            for k, (m, L, u) in enumerate(((3, .42, .22), (5, .30, .22), (6, .46, .30), (8, .40, .30), (9, .50, .16))):
                p = np.array(P[m]); e = p + np.array([q * L * (1 if k % 2 == 0 else .5), u, .10 + .05 * (k % 2)]); s.tube([p, (p + e) / 2 + [0, .06, .02], e], [.045, .032, .014], 'woody', n=5); [blade(s, e, e + np.array([math.cos(t) * .20, math.sin(t) * .16, .05]), .13, 'leaf', .2, None, 3) for t in (.3, 1.6, 2.8)]
                for g in range(2):
                    c = p + (e - p) * (.55 + .4 * g) + [0, .02 if g else .05, .0]; j = s.joint('Key%d%d%d' % (q > 0, k, g), c); s.move(j, 3.0 + .23 * k, None, k + g, rz=[0, 8, 0, -8]); key_(s, c, .24, ('gold', 'copper', 'silver')[(k + g) % 3], T[(k * 2 + g) % 6], j)
        [ball(s, (x, y, z), (w, w * .60, w * .62), 'moss', n=9, k=5) for x, y, z, w in ((-1.34, 3.42, -.08, .42), (-.72, 3.66, -.10, .46), (.0, 3.76, -.10, .44), (.72, 3.66, -.10, .46), (1.34, 3.42, -.08, .42), (-1.78, 2.98, -.06, .34), (1.78, 2.98, -.06, .34))]; bird(s, (0, 3.98, -.06), .19, 'cloth2', name='Owl', iris='#ffb830', tail=.6); key_(s, (0, 3.965, .165), .20, 'gold', 'cloth'); s.fx('leaves', (0, 3.6, .2), n=4, spread=1.3, rise=2.4); s.fx('fireflies', (0, 3.2, .3), n=6, spread=1.4, rise=.4)
    else:
        s.paint('net', 'rope', C('#c8b088')); s.paint('gull', 'velvet', C('#fbfbff')); s.paint('gw', 'velvet', C('#a8b0c8'))
        for q in (-1, 1):
            s.tube([(q * 1.62, 0, .08), (q * 1.60, 3.30, -.06)], [.085, .070], 'woody', n=7); [s.ringtube((q * 1.61, y, .04 - .02 * y), .095, .020, 'rope', n=9, k=4, rot=(90, 0, 0)) for y in (1.0, 1.06, 2.9, 2.96)]; ball(s, (q * 1.60, 3.36, -.06), .105, 'cloth2', n=9, k=6)
            a_ = [(q * 1.98, .30, .20), (q * 1.98, .96, .10)]; s.tube(a_, .035, 'iron', n=6); s.tube(bend([(q * 1.98 - .26, .52, .20), (q * 1.98 - .12, .28, .23), (q * 1.98, .24, .24), (q * 1.98 + .12, .28, .23), (q * 1.98 + .26, .52, .20)], 7), .034, 'iron', n=6); s.ringtube((q * 1.98, 1.03, .09), .070, .020, 'iron', n=10, k=4); s.tube([(q * 1.98, 1.10, .09), (q * 1.80, 1.30, .04), (q * 1.62, 1.40, .02)], .018, 'rope', n=4); s.tube([(q * 1.98, .24, .24), (q * 1.98, .0, .22)], .03, 'iron', n=5)
            for k in range(2):                           # a net of keys down either side
                for m in range(7):
                    c = np.array([q * (1.42 + .34 * k + .04 * (m % 2)), 2.86 - .27 * m, .05]); j = s.joint('Key%d%d%d' % (q > 0, k, m), c); s.move(j, 3.2 + .19 * m, None, k * 2 + m, rz=[0, 7, 0, -7]); key_(s, c, .215, ('gold', 'copper', 'silver')[(k + m) % 3], T[(k * 3 + m) % 6], j)
            [s.tube([(q * (1.34 + .56 * u), 2.94 - .30 * m, .035), (q * (1.34 + .56 * ((u + .5) % 1)), 2.94 - .30 * (m + 1), .035)], .007, 'net', n=3) for m in range(7) for u in (0, .5)]; [s.tube([(q * 1.32, 2.96 - .02 - .272 * m, .035), (q * 1.92, 2.94 - .272 * m, .035)], .008, 'net', n=3) for m in range(8)]
        s.tube(bend([(-1.62, 3.10, -.05), (-.8, 3.34, -.02), (0, 3.42, 0), (.8, 3.34, -.02), (1.62, 3.10, -.05)], 10), .085, 'woodx', n=8); layers(s, sized(SHELL, .40), [(.03, -.05), (0, 0), (.03, .06)], 'accent', (0, 3.62, .02), crown=.04); [layers(s, sized(star(1, .5), .15), [(.01, -.02), (0, 0), (.02, .03)], 'cloth2', (q * .74, 3.46, .04), (0, 0, q * 18), crown=.02) for q in (-1, 1)]
        with s.at((0, -.065, 0)):
            g = s.joint('Gull', (1.02, 3.44, -.02)); s.look(g, 7, 60, 20); s.move(g, 5.0, 1.0, rz=[0, 7, -5, 0]); ball(s, (1.02, 3.60, -.03), (.13, .12, .20), 'gull', n=10, k=6, bone=g); ball(s, (1.02, 3.78, .09), (.085, .085, .090), 'gull', n=10, k=6, bone=g); s.tube([(1.02, 3.77, .16), (1.02, 3.755, .25), (1.02, 3.73, .285)], [.030, .024, .006], 'beak', n=6, bone=g); [ball(s, (1.02 + q * .058, 3.80, .135), .014, 'ink', n=5, k=3, bone=g) for q in (-1, 1)]; [s.tube([(1.02 + q * .11, 3.64, .02), (1.02 + q * .13, 3.62, -.16), (1.02 + q * .05, 3.60, -.36)], [.05, .06, .008], 'gw', n=6, flat=(.5, 1), bone=g) for q in (-1, 1)]; [s.tube([(1.02 + q * .05, 3.42, -.02), (1.02 + q * .05, 3.52, -.02)], .012, 'beak', n=4) for q in (-1, 1)]; key_(s, (1.02, 3.755, .265), .20, 'gold', 'cloth', g)
        s.fx('bubbles', (0, 3.5, .1), n=4, spread=1.2, rise=.6)
    for q in (-1, 1):                                    # a lantern each side of the slate
        l = s.joint('Lantern%d' % (q > 0), (q * 1.46, 3.02 if i else 2.98, .30)); s.move(l, 4.0, None, .5 * (q > 0), rz=[0, 6, 0, -6]); s.tube([(q * 1.58, 3.06 if i else 3.02, -.02), (q * 1.46, 3.08 if i else 3.04, .30)], .020, 'gold', n=5); y = 3.06 if i else 3.02; s.tube([(q * 1.46, y, .30), (q * 1.46, y - .08, .30)], .008, 'gold', n=3, bone=l); turned(s, [(.02, y - .06), (.10, y - .12), (.10, y - .15), (.02, y - .14)][::-1], 'gold', (q * 1.46, 0, .30), n=8, bone=l); ball(s, (q * 1.46, y - .24, .30), (.080, .10, .080), 'glow', n=8, k=5, bone=l); turned(s, [(.03, y - .37), (.075, y - .35), (.085, y - .32)], 'gold', (q * 1.46, 0, .30), n=8, bone=l); lit(s, (q * 1.46, y - .24, .30), 1.2, l, .4)


@prop('Hall', solid=.7, dens=36)
def HeronStand(s):
    """The settings' stand: two brass herons hold up a slate (1.66 x 1.30, its middle 1.66 up, its face at z -.03), with a cog, a moon and a speaking-horn over it for what it changes. 2.4 wide, 3 high, facing +z."""
    SKY.on(s); s.paint('slate', 'plain', C('#1c1826'), brush=.1); s.paint('her', 'gilt', C('#7ac8c0'), deep=(.10, .34, .38)); s.paint('herq', 'gilt', C('#ffc850')); s.paint('teal', 'glaze', C('#3a9a92')); turned(s, [(1.06, 0), (1.10, .04), (1.04, .10), (.90, .13), (0, .13)], 'stone', n=18, sz=.52)
    block(s, (0, 1.66, -.105), (1.80, 1.44, .09), 'darkx', .02); layers(s, [(-.86, -.68), (.86, -.68), (.86, .68), (-.86, .68)], [(0, -.07), (0, -.030)], 'slate', (0, 1.66, 0)); [block(s, (0, 1.66 + e * .715, -.03), (1.92, .075, .15), 'gold', .018) for e in (-1, 1)]; [block(s, (q * .915, 1.66, -.03), (.075, 1.44, .15), 'gold', .018) for q in (-1, 1)]; s.tube([(0, .10, -.10), (0, 1.0, -.12)], .055, 'gold', n=7)
    for q in (-1, 1):
        x = q * 1.16; [s.tube([(q * .92 + d, .10, z), (q * .98 + d, .50, z), (x - q * .06, .86, -.10)], [.020, .017, .022], 'herq', n=5) for d, z in ((0, .06), (q * .06, -.16))]; [s.tube([(q * .92 + d, .125, z), (q * .92 + d + a, .115, z + b)], .012, 'herq', n=4) for d, z in ((0, .06), (q * .06, -.16)) for a, b in ((.07, .08), (-.07, .08), (0, .11))]; b = s.joint('Heron%d' % (q > 0), (x, .95, -.10)); s.move(b, 5.0, None, .4 * (q > 0), rz=[0, 1.5 * q, 0, -1.5 * q]); s.tube([(x + q * .30, .78, -.16), (x + q * .08, .92, -.12), (x - q * .06, 1.06, -.08)], [(0, .02), (.5, .16), (1, .12)], 'her', n=9, bone=b, crease=70); [blade(s, (x + q * .02, 1.00 - .04 * k, -.10 + z), (x + q * (.34 + .05 * k), .72 - .05 * k, -.14 + z), .12, 'herq' if k % 2 else 'her', .1, b, 3) for k, z in enumerate((.09, -.09, .05))]
        N = bend([(x - q * .04, 1.08, -.08), (x + q * .16, 1.42, -.06), (x + q * .02, 1.86, -.04), (x + q * .10, 2.20, -.02), (x - q * .02, 2.42, 0)], 9); s.tube(N, [(0, .085), (.4, .050), (1, .052)], 'her', n=7, bone=b, crease=80); ball(s, (x - q * .05, 2.47, .0), (.10, .070, .065), 'her', n=9, k=5, bone=b); s.tube([(x - q * .13, 2.46, 0), (x - q * .32, 2.41, -.01), (q * .90, 2.35, -.03)], [.030, .020, .010], 'herq', n=5, bone=b); [ball(s, (x - q * .08, 2.495, z), .014, 'ink', n=5, k=3, bone=b) for z in (-.058, .058)]; [s.tube([(x, 2.50, 0), (x + q * .22, 2.56 + .06 * k, -.02 * k)], [.012, .003], 'herq', n=3, bone=b) for k in range(2)]
    c = s.joint('Cog', (-.50, 2.60, -.02)); s.move(c, 8.0, None, rz=[0, 360]); g = [(math.cos(TAU * (k + e) / 9) * w, math.sin(TAU * (k + e) / 9) * w) for k in range(9) for w, e in ((.13, 0), (.13, .34), (.18, .42), (.18, .74))]; layers(s, g, [(0, -.03), (0, .03)], 'steel', (-.50, 2.60, -.02), bone=c, crease=20); s.tube([(-.50, 2.60, -.08), (-.50, 2.60, .04)], .045, 'gold', n=8); s.tube([(-.50, 2.40, -.05), (-.50, 2.60, -.05)], .022, 'gold', n=5)
    m = s.joint('Moon', (0, 2.42, -.02)); s.move(m, 6.0, None, rz=[0, 9, 0, -9]); s.tube([(0, 2.40, -.03), (0, 2.60, -.02)], .018, 'gold', n=5, bone=m); layers(s, sized(MOON, .22), [(.015, -.04), (0, 0), (.015, .04)], 'glow', (.03, 2.78, -.02), (0, 0, -20), bone=m); s.fx('halo', (0, 2.78, 0), 'Moon', size=1.1, alpha=.4)
    h = s.joint('Horn', (.46, 2.56, -.02)); s.move(h, 2.6, None, big=[1, 1.10, .97, 1]); s.tube([(.46, 2.40, -.05), (.46, 2.56, -.03)], .022, 'gold', n=5); turned(s, [(.030, 0), (.036, .10), (.060, .20), (.13, .30), (.12, .30), (.05, .20)], 'teal', (.36, 2.56, -.02), (0, 0, -78), n=11, bone=h, cap0=True, cap1=False); s.fx('notes', (.72, 2.66, 0), n=2, spread=.06, rise=.5, size=.10)


@prop('Hall', solid=.5, dens=36)
def LostPost(s):
    """A signpost 3.6 high, read looking along +z: the upper board points right (its middle at .35, 2.62), the lower one left (at -.35, 2.02), each 2.3 x .46 with its face at z -.15. The tree it was hasn't noticed, and a fox with a lantern is waiting at the foot of it for whoever's lost."""
    TREE.on(s); s.paint('beak', 'glaze', C('#f0a030')); s.paint('sgn', 'glaze', C('#4a44b8')); s.paint('fx_', 'velvet', C('#ff8a3a')); s.paint('fxw', 'velvet', C('#fff4e4')); P = bend([(.04, 0, .06), (-.06, .9, .02), (.06, 1.8, .0), (-.02, 2.9, .02), (.10, 3.40, .04)], 9); s.tube(P, [(0, .17), (.3, .12), (.8, .105), (1, .05)], 'woody', n=8, crease=80); [s.tube([(.02, .20, .06), (.02 + math.cos(a) * .42, .02, .06 + math.sin(a) * .42)], [.10, .025], 'woody', n=6) for a in (.3, 1.5, 2.6, 3.9, 5.2)]
    for q, y in ((1, 2.62), (-1, 2.02)):
        O = [(-1.15, -.23), (.92, -.23), (1.24, 0), (.92, .23), (-1.15, .23), (-1.03, 0)]; j = s.joint('Board%d' % (q > 0), (0, y, -.08)); s.move(j, 7.0, None, .5 * (q > 0), rz=[0, .5, 0, -.5])
        with s.at((q * .35, y, -.10), (0, 0, q * 1.6)):
            layers(s, [(q * a, b) for a, b in O][::q], [(.015, .055), (0, .035), (0, -.035), (.015, -.040)][::-1], 'woodx', crease=26); layers(s, [(q * a * .955, b * .80) for a, b in O][::q], [(0, -.0475), (0, -.030)], 'sgn'); [ball(s, (q * x, 0, -.050), .030, 'gold', n=6, k=4) for x in (1.06,)]
    for k, (y, d) in enumerate(((2.98, (-.42, .34, .06)), (3.12, (.46, .30, -.04)), (3.30, (-.14, .46, .10)), (1.45, (.36, .22, .12)))):
        p = np.array([np.interp(y, [a[1] for a in P], [a[c] for a in P]) for c in (0, 1, 2)]); e = p + d; s.tube([p, (p + e) / 2 + [0, .04, 0], e], [.045, .030, .012], 'woody', n=5); j = s.joint('Twig%d' % k, e); s.move(j, 3.4 + .4 * k, None, k, rz=[0, 8, 0, -8]); [blade(s, e, e + np.array([math.cos(t) * .19, .10 + math.sin(t) * .10, math.sin(t * 2) * .10]), .12, 'leaf', .2, j, 3) for t in (.2, 1.4, 2.6, 4.0)]
    bird(s, (.95, 2.862, -.09), .080, 'cloth', name='Robin', tail=.9)
    f = np.array([.62, 0, -.30]); b = s.joint('Fox', f); s.look(b, 7, 30, 6); breathe(s, b, 3.8, .03); s.tube([f + [.02, .10, .16], f + [0, .30, .04], f + [0, .52, -.06], f + [0, .60, -.08]], [.13, .15, .10, .08], 'fx_', n=9, bone=b, crease=80); ball(s, f + [0, .38, -.09], (.085, .15, .07), 'fxw', n=9, k=5, bone=b); [s.tube([f + [q * .07, .34, -.10], f + [q * .075, 0, -.14]], [.040, .036], 'fx_', n=6, bone=b) for q in (-1, 1)]; h = s.joint('FHead', f + [0, .56, -.06], 'Fox'); s.look(h, 7, 40, 24); s.move(h, 6.0, 1.2, rz=[0, 12, 12, 0]); ball(s, f + [0, .64, -.09], (.125, .105, .115), 'fx_', n=11, k=6, bone=h); s.tube([f + [0, .62, -.16], f + [0, .595, -.30]], [.062, .018], 'fxw', n=7, bone=h); ball(s, f + [0, .600, -.305], .021, 'nose', n=6, k=4, bone=h); [s.tube([f + [q * .072, .71, -.06], f + [q * .098, .86, -.05]], [(0, .050), (1, .004)], 'fx_', n=5, bone=h) for q in (-1, 1)]; [ball(s, f + [q * .052, .665, -.182], .017, 'ink', n=6, k=4, bone=h) for q in (-1, 1)]
    t = s.joint('Brush', f + [.04, .14, .20], 'Fox'); s.move(t, 3.0, None, ry=[0, 14, 0, -14]); s.tube(bend([f + [.03, .10, .18], f + [.20, .09, .34], f + [.42, .13, .30], f + [.52, .20, .16]], 6), [(0, .04), (.5, .095), (.8, .085), (1, .01)], 'fx_', n=8, bone=t, crease=80); ball(s, f + [.52, .195, .17], (.055, .05, .06), 'fxw', n=7, k=4, bone=t)
    l = f + [-.34, 0, -.12]; s.tube([l + [0, 0, 0], l + [0, .08, 0]], [.10, .09], 'gold', n=9); ball(s, l + [0, .185, 0], (.080, .115, .080), 'glow', n=9, k=5); [s.tube([l + [math.cos(a) * .088, .07, math.sin(a) * .088], l + [math.cos(a) * .088, .30, math.sin(a) * .088]], .010, 'gold', n=4) for a in np.linspace(.4, TAU + .4, 5)[:-1]]; turned(s, [(.10, .29), (.05, .36), (.015, .39)], 'gold', l, n=9, cap0=True); s.ringtube(l + [0, .43, 0], .045, .009, 'gold', n=9, k=4); lit(s, tuple(l + [0, .2, 0]), 1.6, None, .45); s.fx('moths', tuple(l + [0, .4, 0]), n=2, spread=.25, rise=.2); s.fx('leaves', (0, 3.3, 0), n=3, spread=.4, rise=2.0)
