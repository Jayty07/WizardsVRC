"""The smaller great pieces of Starfall Castle's classrooms, and what stands about in its gardens and its grotto (family Hall)."""
import math

import numpy as np

from fine import *
from hall_books import READ
from hall_elements import FORGE, GALE
from hall_garden3 import along
from hall_grotto import SEA
from hall_inn import INN
from hall_kit import *
from hall_market import FAIR
from hall_rows import FERN, FROST, MYTH
from hall_spirits import EVEN, SAGA, TOMB
from hall_stars import SKY
from hall_tree import TREE
from hall_upper import CATS, DOZE
from props import prop


def dome(s, c, r, m, n=12, k=4, bone=None):
    """Half a ball, flat side down at c."""
    s.rings([[(c[0] + math.cos(a) * r[0] * math.cos(b), c[1] + r[1] * math.sin(b), c[2] + math.sin(a) * r[2] * math.cos(b)) for a in np.linspace(0, TAU, n + 1)[:-1]] for b in np.linspace(0, math.pi / 2 * .97, k + 1)], m, cap0=False, crease=70, bone=bone)


# ------------------------------------------------------------------ in the classrooms
@prop('Hall', solid=.8, dens=30)
def PopUpBook(s):
    """A pop-up book as big as a cart, 3.4 wide, open on the floor and facing +z: the castle stands up, lies down and stands up again, and the paper dragon never does catch the paper knight."""
    MYTH.on(s); s.paint('pp', 'paper', C('#fff8e4')); s.paint('p0', 'plain', C('#8ac8e8'), brush=.15); s.paint('p1', 'plain', C('#ff9ac0'), brush=.15); s.paint('p2', 'plain', C('#a88ae0'), brush=.15); s.paint('p3', 'plain', C('#fff0d0'), brush=.1); s.paint('p4', 'plain', C('#7ac068'), brush=.15); s.paint('p5', 'plain', C('#ff8a4a'), brush=.15); s.paint('p6', 'plain', C('#4a5ab0'), brush=.15); s.paint('cov', 'leather', C('#a83a4a'))
    block(s, (0, .035, 0), (3.5, .07, 2.44), 'cov', .02); [ball(s, (q * 1.72, .05, z), (.06, .05, .06), 'gold', n=7, k=4) for q in (-1, 1) for z in (-1.18, 1.18)]
    for q in (-1, 1):
        [s.sheet(lambda u, v, q=q, k=k: np.array([q * (.01 + (1.66 - .03 * k) * u), .080 + .040 * k + (.09 + .02 * k) * math.sin(min(1, u * 1.5) * math.pi) ** .8 * (1 - u * .5), -1.14 + 2.28 * v]), 8, 3, .036, 'pp', crease=60) for k in range(3)]
    def cut(P, m, c, bone=None, t=.022, yaw=0):
        layers(s, P, [(0, -t / 2), (0, t / 2)], m, c, (0, yaw, 0), bone=bone, crease=20)
    y = .20; W = s.joint('Castle', (0, y, -.45)); s.move(W, 12.0, None, rx=[0, 0, 0, -84, -84, 0, 4, 0]); cren = [(-.95, 0), (-.95, .92), (-.80, .92), (-.80, .78), (-.62, .78), (-.62, .92), (-.45, .92), (-.45, .74), (-.24, .74), (-.24, .60), (.24, .60), (.24, .74), (.45, .74), (.45, .92), (.62, .92), (.62, .78), (.80, .78), (.80, .92), (.95, .92), (.95, 0)]; cut(cren[::-1], 'p3', (0, y - .02, -.45), W)
    for x, h, m, m2, z in ((-.80, 1.18, 'p0', 'p6', -.49), (.80, 1.05, 'p1', 'p6', -.49), (0, 1.62, 'p2', 'p5', -.53)):
        cut([(-.17, 0), (.17, 0), (.17, h), (-.17, h)], m, (x, y - .02, z), W, .06); cut([(-.27, h - .02), (.27, h - .02), (0, h + .62)], m2, (x, y - .02, z), W, .06); cut([(-.05, h * .62), (.05, h * .62), (.05, h * .62 + .16), (0, h * .62 + .22), (-.05, h * .62 + .16)], 'glow', (x, y - .02, z + .034), W)
    cut([(-.20, 0), (.20, 0), (.20, .30), (.12, .44), (0, .50), (-.12, .44), (-.20, .30)], 'p6', (0, y - .02, -.432), W); [cut([(-.012, 0), (.012, 0), (.012, .30), (-.012, .30)], 'gold', (x, y, -.415), W) for x in (-.10, 0, .10)]
    for k, (x, z, h) in enumerate(((-1.36, -.30, .84), (-1.12, .10, .62), (1.38, -.35, .90), (1.10, .05, .66), (-.62, -.12, .46), (.66, -.16, .50))):          # paper trees, that lie down with it
        t = s.joint('Tree%d' % k, (x, y + .02, z)); s.move(t, 12.0, None, .12 * k, rx=[0, 0, 0, -80, -80, 0, 6, 0]); T = [(-.05, 0), (.05, 0), (.05, h * .22), (.30 * h / .8, h * .22), (.10 * h, h * .52), (.22 * h / .8, h * .52), (0, h), (-.22 * h / .8, h * .52), (-.10 * h, h * .52), (-.30 * h / .8, h * .22), (-.05, h * .22)]; cut(T, 'p4' if k % 2 else 'leaf', (x, y - .06, z), t); cut([(a * .82, b) for a, b in T], 'p4' if k % 2 == 0 else 'leaf', (x, y - .06, z), t, .022, 90)
    M = s.joint('Moon', (-.95, 1.9, -.58), 'Castle'); s.move(M, 5.0, None, rz=[0, 12, 0, -12]); s.tube([(-.80, 1.72, -.52), (-1.02, 2.02, -.58), (-1.18, 2.16, -.58)], .010, 'gold', n=3, bone=W); layers(s, sized(MOON, .20), [(0, -.012), (0, .012)], 'glow', (-1.20, 2.20, -.58), (0, 0, -20), bone=W)
    R = s.joint('Round', (0, y + .02, .42)); s.move(R, 9.0, None, ry=[0, 360]); s.tube([(0, .14, .42), (0, y + .10, .42)], .05, 'gold', n=7, bone=R)          # the chase, on wires
    for a, what in ((0, 'dragon'), (math.pi * .72, 'knight')):
        c, d = math.sin(a), math.cos(a); p = np.array([c * .52, y + .16, .42 + d * .52]); s.tube([(0, y + .08, .42), p + [0, .04, 0]], .009, 'gold', n=3, bone=R)
        with s.at(p, (0, math.degrees(a) + 90, 0), bone=R):
            if what == 'dragon':
                D = [(-.52, .06), (-.34, .02), (-.16, -.04), (.06, -.06), (.20, .02), (.30, .16), (.44, .14), (.46, .24), (.30, .32), (.16, .20), (.10, .16), (.02, .44), (-.10, .30), (-.22, .42), (-.24, .20), (-.36, .14)]; layers(s, D, [(0, -.012), (0, .012)], 'p5', crease=20); [ball(s, (.34, .24, z), .018, 'ink', n=5, k=3) for z in (-.012, .012)]; [layers(s, [(-.06, -.12), (0, -.12), (.02, .0), (-.06, .0)], [(0, -.010), (0, .010)], 'p1', (x, 0, 0), crease=20) for x in (-.04, .14)]
            else:
                layers(s, [(-.16, -.10), (-.10, -.10), (-.08, .02), (.08, .02), (.10, -.10), (.16, -.10), (.15, .10), (.22, .22), (.16, .26), (.08, .14), (-.14, .14)], [(0, -.012), (0, .012)], 'p3', crease=20); layers(s, [(-.06, .12), (.05, .12), (.06, .30), (.02, .40), (-.04, .40), (-.07, .30)], [(0, -.016), (0, .016)], 'p0', crease=20); s.tube([(-.04, .24, .02), (.34, .34, .02)], .008, 'gold', n=3)
    s.fx('pages', (0, 1.0, .4), n=3, spread=.9, rise=.5); s.fx('stars', (-1.2, 2.2, -.5), n=3, spread=.3, rise=.4); s.fx('sparkle', (0, 1.4, -.4), n=5, spread=1.1, rise=1.0)


@prop('Hall', solid=.8, dens=28)
def IglooBear(s):
    """A snow house to sit in, 3.3 across and 2.2 high, its way in at +z between two white paws: it's been here so long that a bear has grown on it, or the other way about. She lets anybody in who's cold."""
    FROST.on(s); s.paint('bear', 'velvet', C('#fdfdff')); s.paint('bear2', 'velvet', C('#d8e4f8')); s.paint('brick', 'plain', C('#e8f4ff'), brush=.12); s.paint('inn', 'plain', C('#a8c8e8'), brush=.2); s.paint('rugx', 'velvet', C('#c84a72')); s.paint('warm', 'glow', C('#ffcf80'), hot=C('#fff4d0')); N, K = 14, 6; f = lambda r, a, b, h=1.28: np.array([r * math.cos(a) * math.sin(b), r * math.sin(a) * h, r * math.cos(a) * math.cos(b)])
    for j in range(K):                                   # the dome, laid in courses, in and out
        a0, a1 = math.pi / 2 * j / K, math.pi / 2 * (j + 1) / K
        for k in range(N):
            o = .5 if j % 2 else 0; b0, b1 = TAU * (k + o) / N, TAU * (k + 1 + o) / N; m = (b0 + b1) / 2; d = abs((m + math.pi) % TAU - math.pi)
            if j < 3 and d < .46:
                continue
            q = 1.62 + .025 * ((j * 3 + k) % 3); P = [f(q, a0, b0), f(q, a0, b1), f(q, a1, b1), f(q, a1, b0)]; I = [f(1.46, a0, b0), f(1.46, a0, b1), f(1.46, a1, b1), f(1.46, a1, b0)]; s.mesh(P + I, [(0, 1, 2, 3), (5, 4, 7, 6), (1, 0, 4, 5), (3, 2, 6, 7), (0, 3, 7, 4), (2, 1, 5, 6)], 'brick' if (j + k) % 4 else 'bear2', crease=24, orient=False)
    A = np.linspace(-.1, math.pi + .1, 10); R = lambda r, z: [(math.cos(a) * r, max(0, math.sin(a) * r * 1.22), z) for a in A]; s.rings([R(.66, 1.30), R(.66, 2.06), R(.86, 2.06), R(.86, 1.24)], ['inn', 'brick', 'brick'], closed=False, cap0=False, cap1=False, crease=34); s.rings([[(math.cos(a) * r, .015, math.sin(a) * r) for a in np.linspace(0, TAU, 15)[:-1]] for r in (1.44, .02)], 'rugx', cap0=False, cap1=False); [s.tube([(math.cos(a) * r, .022, math.sin(a) * r) for a in np.linspace(0, TAU, 15)], .018, m, n=3, cap0=False, cap1=False) for r, m in ((1.30, 'trim'), (.9, 'accent'))]
    b = s.joint('Bear', (0, 1.6, 0)); breathe(s, b, 5.4, .025); ball(s, (0, 1.62, -.62), (1.10, .62, 1.00), 'bear', n=14, k=8, bone=b); ball(s, (0, 1.96, -.30), (.70, .30, .70), 'bear', n=12, k=6, bone=b)
    h = s.joint('Head', (0, 1.95, .62), 'Bear'); s.look(h, 7, 20, 10); s.move(h, 5.4, None, rz=[0, 2.5, 0, -2.5]); ball(s, (0, 1.98, .78), (.50, .40, .46), 'bear', n=14, k=8, bone=h); ball(s, (0, 1.86, 1.18), (.24, .17, .20), 'bear2', n=11, k=6, bone=h); ball(s, (0, 1.95, 1.355), (.085, .060, .05), 'nose', n=8, k=5, bone=h); s.tube([(-.10, 1.80, 1.35), (0, 1.775, 1.375), (.10, 1.80, 1.35)], .012, 'ink', n=4, bone=h)
    [(ball(s, (q * .36, 2.32, .72), (.15, .15, .075), 'bear', n=9, k=5, bone=h), ball(s, (q * .36, 2.31, .775), (.09, .09, .045), 'accent', n=8, k=4, bone=h)) for q in (-1, 1)]
    with s.at((0, 0, 0), bone=h):
        eyes(s, (0, 2.07, 1.17), .34, .058, '#4a9ad8', 'bear', parent='Head', every=4.6, sleepy=.55)
    for q in (-1, 1):
        s.tube(bend([(q * .86, 1.72, .30), (q * 1.22, 1.20, 1.20), (q * 1.14, .42, 1.92), (q * 1.12, .17, 2.24)], 7), [(0, .34), (.6, .27), (1, .25)], 'bear', n=9, crease=80); ball(s, (q * 1.12, .17, 2.34), (.28, .17, .30), 'bear', n=10, k=5); [ball(s, (q * 1.12 + t * .13, .14, 2.60), (.055, .045, .05), 'nose', n=6, k=4) for t in (-1, 0, 1)]; ball(s, (q * 1.20, .30, -1.10), (.46, .34, .50), 'bear', n=10, k=6)
        l = s.joint('Lamp%d' % (q > 0), (q * .74, 1.02, 2.10)); s.move(l, 3.8, None, .5 * (q > 0), rz=[0, 7, 0, -7]); s.tube([(q * .60, .66, 2.00), (q * .66, .92, 2.06), (q * .74, 1.00, 2.10)], .016, 'gold', n=4); s.tube([(q * .74, 1.0, 2.10), (q * .74, .90, 2.10)], .007, 'gold', n=3, bone=l); ball(s, (q * .74, .80, 2.10), (.075, .10, .075), 'warm', n=8, k=5, bone=l); lit(s, (q * .74, .80, 2.10), 1.0, l, .4)
    ball(s, (0, 1.30, -1.62), (.22, .20, .16), 'bear', n=8, k=5); s.tube([(0, 1.86, 0), (0, 1.52, 0)], .010, 'rope', n=3); ball(s, (0, 1.42, 0), (.10, .12, .10), 'warm', n=9, k=5); s.fx('halo', (0, 1.0, .2), size=2.4, alpha=.40, colour='#ffd890'); s.fx('zzz', (.4, 2.4, .9), 'Head', n=3, size=.14, rise=.8); s.fx('snow', (0, 3.0, .4), n=6, spread=1.4, rise=2.4)


@prop('Hall', n=3, solid=.7)
def SnowFolk(s, i):
    """Somebody made of snow, 1.9 m: 0 a gentleman who raises his hat to you, 1 a hare in a scarf, who'd rather be thrown, 2 a very small dragon somebody spent all break on."""
    FROST.on(s); s.paint('snow', 'plain', C('#f8fbff'), brush=.12); s.paint('snow2', 'plain', C('#d8e8fc'), brush=.15); s.paint('carrot', 'glaze', C('#ff8a30')); s.paint('coal', 'plain', C('#2a2430')); s.paint('hatb', 'velvet', C('#3a2a4a')); s.paint('scarf', 'velvet', C('#e8405a'), motif='stripes', motif_size=.12, motif_color='#ffffff'); s.paint('twig', 'plain', C('#7a5236')); ball(s, (0, .035, 0), (.62, .07, .56), 'snow2', n=12, k=4)
    if i == 0:
        ball(s, (0, .44, 0), (.50, .46, .48), 'snow', n=13, k=8); ball(s, (0, 1.02, 0), (.36, .34, .35), 'snow', n=12, k=7); h = s.joint('Head', (0, 1.30, 0)); s.look(h, 6, 40, 14); ball(s, (0, 1.50, 0), (.27, .26, .26), 'snow', n=12, k=7, bone=h); s.tube([(0, 1.48, .22), (.02, 1.45, .52)], [(0, .052), (1, .008)], 'carrot', n=6, bone=h); [ball(s, (q * .10, 1.57, .225), .034, 'coal', n=6, k=4, bone=h) for q in (-1, 1)]; [ball(s, (.13 * math.sin(a), 1.44 - .06 * math.cos(a), .235 - .02 * abs(math.sin(a))), .018, 'coal', n=5, k=3, bone=h) for a in np.linspace(-1.2, 1.2, 5)]; [ball(s, (0, y, z), .036, 'coal', n=6, k=4) for y, z in ((1.16, .325), (1.0, .350), (.84, .33))]
        s.ringtube((0, 1.28, 0), .25, .068, 'scarf', n=13, k=5, rot=(90, 0, 0)); e = s.joint('Scarf', (.18, 1.24, .20)); s.move(e, 3.0, None, rx=[0, 9, 0, -6]); s.tube([(.17, 1.26, .20), (.22, 1.06, .34), (.24, .82, .36)], [.055, .07, .075], 'scarf', n=5, flat=(1.2, .35), bone=e)
        a = s.joint('Arm', (.32, 1.10, 0)); s.move(a, 6.0, 2.0, rz=[0, -22, -30, -26, 0]); s.move(a, 2.6, 2.0, near=2.6, rz=[0, -26, -34, -26, 0]); s.tube([(.30, 1.08, .0), (.58, 1.36, .04), (.44, 1.70, .06)], [.030, .024, .018], 'twig', n=5, bone=a); t = s.joint('Hat', (.40, 1.74, .06), 'Arm'); s.move(t, 6.0, 2.0, rz=[0, 9, 14, 9, 0]); turned(s, [(.36, 1.72), (.37, 1.745), (.22, 1.75), (.23, 2.10), (.20, 2.13), (0, 2.13)], 'hatb', n=13, bone=t, crease=30); s.ringtube((0, 1.79, 0), .228, .030, 'scarf', n=13, k=4, rot=(90, 0, 0), bone=t); s.tube([(.44, 1.70, .06), (.34, 1.735, .06)], .016, 'twig', n=4, bone=t); s.tube([(-.30, 1.06, 0), (-.62, .92, .16)], [.030, .020], 'twig', n=5); s.tube([(-.60, 0, .20), (-.62, .95, .16), (-.63, 1.40, .14)], .020, 'twig', n=5); [s.tube([(-.63, 1.36, .14), (-.63 + .10 * math.cos(q), 1.68, .14 + .10 * math.sin(q))], [.020, .034], 'straw', n=4) for q in np.linspace(0, TAU, 6)[:-1]]
    elif i == 1:
        ball(s, (0, .42, -.02), (.46, .44, .50), 'snow', n=13, k=8); ball(s, (0, .94, .04), (.32, .32, .32), 'snow', n=12, k=7); h = s.joint('Head', (0, 1.14, .06)); s.look(h, 6, 40, 18); s.move(h, 5.0, 1.0, rz=[0, 8, -6, 0]); ball(s, (0, 1.34, .10), (.27, .24, .28), 'snow', n=12, k=7, bone=h); [ball(s, (q * .09, 1.26, .32), (.095, .075, .07), 'snow2', n=8, k=5, bone=h) for q in (-1, 1)]; ball(s, (0, 1.315, .385), (.040, .030, .025), 'accent', n=6, k=4, bone=h); [ball(s, (q * .13, 1.42, .30), .034, 'coal', n=6, k=4, bone=h) for q in (-1, 1)]; [block(s, (q * .022, 1.185, .355), (.038, .07, .02), 'snow', .004, bone=h) for q in (-1, 1)]
        for q in (-1, 1):
            e = s.joint('Ear%d' % (q > 0), (q * .12, 1.52, .04), 'Head'); s.move(e, 3.2, .8, .4 * (q > 0), rz=[0, -14 * q, 8 * q, 0]); s.tube([(q * .11, 1.50, .05), (q * .16, 1.82, .0), (q * (.15 if q < 0 else .34), 2.10 if q < 0 else 2.00, .02)], [(0, .07), (.5, .088), (1, .02)], 'snow', n=7, flat=(1.1, .55), bone=e); s.tube([(q * .115, 1.56, .085), (q * .158, 1.82, .045)], [.028, .040], 'accent', n=5, flat=(1, .4), bone=e); [s.tube([(q * .06, 1.27, .37), (q * (.30 + .02 * m), 1.30 - .05 * m, .42)], .006, 'twig', n=3, bone=h) for m in range(2)]; ball(s, (q * .22, .09, .44), (.15, .09, .22), 'snow', n=9, k=5); a = s.joint('Paw%d' % (q > 0), (q * .26, 1.0, .18)); s.move(a, 2.8, None, .3 * (q > 0), rx=[0, 14, 0, -8]); s.tube([(q * .26, 1.02, .16), (q * .30, .86, .36), (q * .085, .86, .46)], [.085, .075, .065], 'snow', n=7, bone=a)
        ball(s, (0, .90, .47), .12, 'snow2', n=9, k=6); s.ringtube((0, 1.13, .06), .25, .062, 'scarf', n=13, k=5, rot=(84, 0, 0)); s.tube([(-.20, 1.10, .22), (-.28, .90, .36), (-.27, .68, .42)], [.055, .068, .072], 'scarf', n=5, flat=(1.2, .35)); ball(s, (0, .40, -.52), .14, 'snow', n=9, k=5)
    else:
        P = bend([(-.50, .13, -.24), (-.10, .20, -.46), (.42, .22, -.26), (.46, .30, .20), (.06, .46, .34), (-.10, .86, .22), (0, 1.22, .22)], 13); s.tube(P, [(0, .05), (.3, .20), (.6, .27), (.8, .21), (1, .17)], 'snow', n=9, crease=80); h = s.joint('Head', P[-1]); s.look(h, 6, 44, 20); s.move(h, 4.6, None, rz=[0, 6, 0, -6]); ball(s, (0, 1.36, .28), (.22, .185, .25), 'snow', n=12, k=7, bone=h); ball(s, (0, 1.31, .50), (.145, .10, .14), 'snow2', n=9, k=5, bone=h); [ball(s, (q * .11, 1.44, .44), .034, 'coal', n=6, k=4, bone=h) for q in (-1, 1)]; [ball(s, (q * .05, 1.35, .625), .016, 'coal', n=5, k=3, bone=h) for q in (-1, 1)]; [s.tube([(q * .10, 1.50, .20), (q * .20, 1.72, .08)], [(0, .046), (1, .006)], 'carrot', n=5, bone=h) for q in (-1, 1)]
        [s.tube([np.array(P[k]) + [0, .07, 0] if k < 9 else np.array(P[k]) + [0, .06, -.16], (np.array(P[k]) + [0, .33, 0]) if k < 9 else np.array(P[k]) + [0, .13, -.29]], [(0, .055), (1, .006)], 'snow2', n=4) for k in range(2, 12)]
        for q in (-1, 1):
            w = s.joint('Wing%d' % (q > 0), (q * .16, .74, .16)); s.move(w, 2.2, None, rz=[0, 16 * q, 0, -8 * q]); s.tube([(q * .10, .72, .20), (q * .42, .96, .06), (q * .74, 1.02, .0)], [.028, .020, .010], 'twig', n=4, bone=w); [s.tube([(q * .42, .96, .06), (q * x, y, .04)], [.016, .006], 'twig', n=3, bone=w) for x, y in ((.52, .66), (.74, .80))]
        s.ringtube((0, 1.10, .22), .175, .050, 'scarf', n=12, k=5, rot=(90, 0, 0)); e = s.joint('Scarf', (.12, 1.08, .34)); s.move(e, 3.0, None, rx=[0, 9, 0, -6]); s.tube([(.11, 1.10, .34), (.15, .92, .44), (.16, .72, .44)], [.045, .055, .06], 'scarf', n=5, flat=(1.2, .35), bone=e); s.fx('steam', (0, 1.33, .68), 'Head', n=2, size=.10, rise=.35)
    s.fx('snow', (0, 2.2, 0), n=5, spread=.5, rise=1.9)


@prop('Hall', n=2, solid=.8)
def SandCastle(s, i):
    """A sandcastle 2.1 m across that keeps its shape by being told it's doing well: 0 towers, turned out of buckets, a crab in the gate, 1 a spiral one with a road up it, and a snail who's nearly at the top."""
    SEA.on(s); s.paint('sand', 'plain', C('#f0cc88'), brush=.22); s.paint('sand2', 'plain', C('#d8a868'), brush=.22); s.paint('crab', 'glaze', C('#ff6a4a')); s.paint('flag', 'velvet', C(('#5a8ae0', '#e8507a')[i])); s.paint('wat', 'glaze', C('#6ac8e0'))
    turned(s, [(1.05, 0), (1.02, .07), (.90, .13), (0, .15)], 'sand2', n=18, crease=60)
    if i == 0:
        s.ringtube((0, .125, 0), .92, .055, 'wat', n=20, k=4, rot=(90, 0, 0), arc=360); n = 4
        for k in range(4):                               # walls and corner towers
            a = TAU * k / 4 + math.pi / 4; p = np.array([math.cos(a) * .66, 0, math.sin(a) * .66]); turned(s, [(.21, .10), (.17, .62), (.20, .66), (.20, .70)], 'sand', p, n=11, crease=34); [block(s, p + [math.cos(t) * .165, .735, math.sin(t) * .165], (.075, .085, .075), 'sand', .006, (0, -math.degrees(t), 0)) for t in np.linspace(0, TAU, 6)[:-1]]; q = np.array([math.cos(a + TAU / 4) * .66, 0, math.sin(a + TAU / 4) * .66]); m = (p + q) / 2; d = math.degrees(math.atan2(q[2] - p[2], q[0] - p[0])); block(s, m + [0, .30, 0], (.92, .42, .12), 'sand', .01, (0, -d, 0)); [block(s, p + (q - p) * u + [0, .545, 0], (.09, .08, .12), 'sand', .006, (0, -d, 0)) for u in (.30, .43, .57, .70)]
        turned(s, [(.32, .12), (.27, .98), (.32, 1.04), (.32, 1.10)], 'sand', n=13, crease=34); [block(s, (math.cos(t) * .275, 1.14, math.sin(t) * .275), (.10, .10, .09), 'sand', .006, (0, -math.degrees(t), 0)) for t in np.linspace(0, TAU, 8)[:-1]]; turned(s, [(.20, 1.06), (.17, 1.40), (.20, 1.44), (.10, 1.60), (0, 1.76)], 'sand', n=11, crease=34); layers(s, [(-.13, 0), (.13, 0), (.13, .20), (.07, .30), (0, .33), (-.07, .30), (-.13, .20)], [(0, -.02), (0, .02)], 'night', (0, .12, .505)); [ball(s, (x, y, z), .035, 'accent', n=6, k=4) for x, y, z in ((-.22, .42, .535), (.22, .42, .535), (0, .82, .29), (.18, .66, .245), (-.18, .66, .245))]
        F, c = (0, 1.74, 0), np.array([0, .17, .66]); b = s.joint('Crab', c); s.move(b, 6.0, 3.0, x=[0, .16, .16, -.14, -.14, 0], y=[0, .008, 0, .008, 0]); ball(s, c + [0, .06, 0], (.10, .055, .075), 'crab', n=9, k=5, bone=b); [(ball(s, c + [q * .13, .085, .06], (.045, .035, .05), 'crab', n=7, k=4, bone=b), ball(s, c + [q * .035, .135, .045], .018, 'eyew', n=5, k=4, bone=b), ball(s, c + [q * .036, .138, .060], .009, 'ink', n=4, k=3, bone=b), [s.tube([c + [q * .08, .05, z], c + [q * .16, .06, z], c + [q * .19, -.02, z]], .012, 'crab', n=4, bone=b) for z in (-.04, 0, .04)], s.tube([c + [q * .08, .06, .03], c + [q * .13, .08, .05]], .014, 'crab', n=4, bone=b)) for q in (-1, 1)]
    else:
        T = np.linspace(0, 3 * TAU, 46); R_ = lambda t: .82 - .62 * t / (3 * TAU); s.rings([[(math.cos(a) * (.88 - .70 * y / 1.62), .10 + y, math.sin(a) * (.88 - .70 * y / 1.62)) for a in np.linspace(0, TAU, 15)[:-1]] for y in np.linspace(0, 1.62, 5)], 'sand', crease=60); s.tube([(math.cos(t) * (R_(t) + .02), .16 + 1.42 * t / (3 * TAU), math.sin(t) * (R_(t) + .02)) for t in T], .075, 'sand2', n=5, flat=(1.3, .55)); [block(s, (math.cos(t) * (R_(t) + .07), .205 + 1.42 * t / (3 * TAU), math.sin(t) * (R_(t) + .07)), (.05, .085, .05), 'sand', .004, (0, -math.degrees(t), 0)) for t in T[2::3]]
        for k, (a, y) in enumerate(((.4, .42), (2.4, .62), (4.2, .86), (5.8, .34), (1.4, 1.02))):
            r = .88 - .70 * y / 1.62; layers(s, [(-.06, 0), (.06, 0), (.06, .10), (0, .16), (-.06, .10)], [(0, -.03), (0, .012)], 'night', (math.cos(a) * r, .10 + y, math.sin(a) * r), (0, 90 - math.degrees(a), 0))
        turned(s, [(.20, 1.66), (.17, 1.98), (.21, 2.02), (.11, 2.14), (0, 2.28)], 'sand', n=11, crease=34); F = (0, 2.26, 0); t = 2.15 * TAU; c = np.array([math.cos(t) * (R_(t) + .03), .205 + 1.42 * t / (3 * TAU), math.sin(t) * (R_(t) + .03)]); b = s.joint('Snail', c); s.move(b, 7.0, None, tall=[1, 1.08, 1, .95])
        with s.at(c, (0, -math.degrees(t), 0), bone=b):
            s.tube([(0, .02, -.14), (0, .03, 0), (0, .035, .12), (0, .10, .17)], [.012, .040, .036, .034], 'cloth2', n=6); curl(s, (.0, .115, -.02), .085, .036, 'accent', turns=1.4, rot=(0, 90, 0)); [(s.tube([(q * .015, .12, .175), (q * .035, .20, .20)], .008, 'cloth2', n=4), ball(s, (q * .036, .205, .202), .014, 'ink', n=5, k=3)) for q in (-1, 1)]
    f = s.joint('Flag', np.array(F) + [0, .30, 0]); s.move(f, 2.0, None, ry=[0, 24, 0, -24]); s.tube([np.array(F) - [0, .06, 0], np.array(F) + [0, .44, 0]], .012, 'woody', n=4); s.mesh([np.array(F) + [0, .43, 0], np.array(F) + [.28, .34, .02], np.array(F) + [0, .24, 0]], [(0, 1, 2), (2, 1, 0)], 'flag', orient=False, bone=f)
    c = np.array([-.72, .12, .74] if i == 0 else [-.64, .10, .64]); turned(s, [(.10, 0), (.14, .21), (.145, .235), (.125, .235), (.09, .02), (0, .02)], 'cloth', c, n=11); s.tube(bend([c + [-.13, .20, 0], c + [0, .37, .04], c + [.13, .20, 0]], 5), .008, 'white', n=3); s.tube([(.62, .125, .68), (.90, .30, .50)], [.020, .016], 'accent', n=5); ball(s, (.58, .125, .71), (.075, .030, .055), 'steel', n=7, k=3); s.fx('glints', (0, 1.2, .3), n=4, spread=.6, rise=.6); s.fx('crumbs', (0, .9, .4), n=4, spread=.5, rise=.2, colour='#f0d090')


@prop('Hall', n=2, solid=.8)
def StormBottle(s, i):
    """Weather, kept for lessons, 2.2 m high in its stand: 0 a storm at sea with a ship in it, 1 a cloud that's learning, and does what it's shown."""
    GALE.on(s); s.paint('gl', 'glass', C('#a8d8f8'), glow=.25); s.paint('sea', 'glaze', C('#2a6a9a')); s.paint('foam', 'plain', C('#e8f8ff')); s.paint('cl', 'velvet', C(('#6a628a', '#d8d4f0')[i])); s.paint('bolt', 'glow', C('#ffe860'), hot=C('#ffffff')); s.paint('hull', 'glaze', C('#a8503a')); s.paint('sail', 'velvet', C('#fff4dc'))
    turned(s, [(.62, 0), (.66, .05), (.60, .12), (.30, .20), (.24, .34), (.46, .48), (.50, .54)], 'gold', n=16); [s.tube(bend([(math.cos(a) * .46, .50, math.sin(a) * .46), (math.cos(a) * .76, .96, math.sin(a) * .76), (math.cos(a) * .62, 1.46, math.sin(a) * .62), (math.cos(a) * .225, 1.76, math.sin(a) * .225)], 6), .024, 'gold', n=5) for a in (.5, 1.55, 2.6, 3.65, 4.7, 5.75)]; s.ringtube((0, .98, 0), .755, .024, 'gold', n=18, k=4, rot=(90, 0, 0)); turned(s, [(.24, 1.70), (.24, 1.90), (.29, 1.94), (.29, 2.0), (0, 2.0)], 'gold', n=12); ball(s, (0, 2.10, 0), .115, 'woodt', n=9, k=6); s.tube([(0, 1.98, 0), (0, 2.08, 0)], .06, 'woodt', n=7)
    s.rings([s.ring((0, y, 0), q, q, 14) for y, q in ((.54, .34), (.62, .54), (.80, .67))], 'sea', cap0=True, cap1=False, crease=80); w = s.joint('Sea', (0, .84, 0)); s.move(w, 3.0, None, rx=[0, 5, 0, -5], rz=[4, 0, -4, 0]); s.rings([s.ring((0, .80, 0), .665, .665, 14), s.ring((0, .86, 0), .66, .66, 14), s.ring((0, .84, 0), .02, .02, 14)], 'sea', cap0=False, cap1=False, bone=w, crease=60); [ball(s, (math.cos(a) * q, .865, math.sin(a) * q), (.13, .035, .06), 'foam', n=7, k=4, bone=w) for a, q in ((.3, .42), (1.6, .50), (2.9, .38), (4.0, .52), (5.2, .44))]
    c = s.joint('Cloud', (0, 1.44, 0)); s.move(c, 5.0, None, ry=[0, 20, 0, -20], big=[1, 1.04, 1, .98]); [ball(s, (x, y, z), (q, q * .72, q * .9), 'cl', n=9, k=5, bone=c) for x, y, z, q in ((0, 1.46, 0, .28), (-.24, 1.40, .06, .20), (.24, 1.41, -.04, .21), (.06, 1.38, .22, .18), (-.06, 1.40, -.22, .18))]; s.tube([(0, 1.56, 0), (0, 1.78, 0)], .012, 'gold', n=4)
    if i == 0:
        b = s.joint('Ship', (0, .88, 0), 'Sea'); s.move(b, 2.2, None, rx=[0, 11, 0, -13], rz=[6, 0, -8, 0], y=[0, .04, 0, -.02]); s.rings([[(x * q, y, z) for x, z in ((-.10, -.17), (.10, -.17), (.11, .06), (0, .22), (-.11, .06))] for y, q in ((.84, .55), (.96, 1.0))], 'hull', bone=b, crease=30); [s.tube([(0, .92, z), (0, 1.20, z)], .011, 'woody', n=4, bone=b) for z in (-.08, .06)]; [s.sheet(lambda u, v, z=z: np.array([(u - .5) * .20, 1.01 + .15 * v, z + .010 + .05 * math.sin(u * math.pi) * math.sin(v * math.pi)]), 4, 4, .006, 'sail', crease=70, bone=b) for z in (-.08, .06)]; [s.tube([(-.105, y, z + .008), (.105, y, z + .008)], .007, 'woody', n=4, bone=b) for z in (-.08, .06) for y in (1.012, 1.158)]
        for k, (x, z) in enumerate(((-.24, .16), (.22, .10), (.05, -.24))):
            j = s.joint('Bolt%d' % k, (x, 1.32, z), 'Cloud'); s.move(j, 2.6 + .7 * k, .5, .8 * k, tall=[.40, 1, .40, 1, .40]); layers(s, [(0, 0), (.05, -.12), (.02, -.12), (.07, -.30), (-.03, -.16), (.0, -.16), (-.04, 0)], [(0, -.006), (0, .006)], 'bolt', (x, 1.33, z), bone=j)
        s.fx('drips', (0, 1.28, 0), n=6, spread=.32, rise=.36)
    else:
        with s.at((0, 0, 0), bone=c):
            eyes(s, (0, 1.47, .26), .19, .046, '#6a5ae0', 'cl', parent='Cloud', every=3.2); s.tube([(-.05, 1.395, .345), (0, 1.38, .365), (.05, 1.395, .345)], .010, 'ink', n=4)
        for k, col_ in enumerate(('#ff6a6a', '#ffb84a', '#ffe860', '#7ae07a', '#6ab0ff', '#b08aff')):          # what it was shown today
            s.paint('rb%d' % k, 'glow', C(col_)); r_ = s.joint('Bow', (0, .84, 0)) if k == 0 else 'Bow'; k == 0 and s.move(r_, 6.0, None, big=[1, 1.03, 1, .98]); s.tube([(math.cos(a) * (.50 - .030 * k), .86 + math.sin(a) * (.40 - .026 * k), .02) for a in np.linspace(0, math.pi, 10)], .017, 'rb%d' % k, n=4, bone='Bow')
        s.fx('sparkle', (0, 1.1, .1), n=5, spread=.4, rise=.3, size=.08)
    s.fx('bolts', (0, 1.5, 0), n=2 if i == 0 else 1, size=.30, spread=.22, rise=.1); s.fx('halo', (0, 1.2, 0), size=2.0, alpha=.30, colour='#a8b8ff'); [s.ringtube((0, y, 0), q, .010, 'gl', n=16, k=3, rot=(90, 0, 0)) for y, q in ((1.30, .69),)]


@prop('Hall', n=2, solid=.8)
def RainButt(s, i):
    """A water butt with a cloud of its own, on a string so that it can't get lost: 0 a duck lives in it, 1 a frog under a leaf, who says it's the wrong sort of rain."""
    GALE.on(s); s.paint('stv', 'oak', C('#9a6238'), grain='y', planks=9); s.paint('wat', 'glaze', C('#6ab8e8')); s.paint('cl', 'velvet', C('#c8c4e8')); s.paint('duck', 'velvet', C('#ffe07a')); s.paint('beak', 'glaze', C('#ff9a3a')); s.paint('frog', 'glaze', C('#6ac050'))
    turned(s, [(.34, 0), (.42, .30), (.44, .52), (.42, .78), (.37, 1.02), (.33, 1.02), (.34, .90)], 'stv', n=15, crease=34, cap1=False); [s.ringtube((0, y, 0), q, .022, 'iron', n=15, k=4, rot=(90, 0, 0)) for y, q in ((.16, .385), (.86, .405), (.52, .445))]; w = s.joint('Water', (0, .92, 0)); s.move(w, 2.4, None, y=[0, .008, 0, -.008]); turned(s, [(.355, .90), (.345, .925), (0, .93)], 'wat', n=13, bone=w); s.fx('splash', (.12, .95, .08), n=1, size=.16); s.fx('ring', (0, .945, 0), n=2, size=.5, life=2.0, alpha=.6)
    c = s.joint('Cloud', (.0, 1.72, 0)); s.move(c, 5.0, None, x=[0, .05, 0, -.05], y=[0, .03, 0, .02]); [ball(s, (x, y, z), (q, q * .68, q * .85), 'cl', n=10, k=6, bone=c) for x, y, z, q in ((0, 1.80, 0, .27), (-.27, 1.74, .03, .20), (.27, 1.75, -.02, .21), (.08, 1.72, .19, .17), (-.08, 1.90, -.04, .19))]; s.tube(bend([(.40, .98, 0), (.52, 1.30, .05), (.40, 1.56, .02), (.29, 1.75, 0)], 6), .010, 'rope', n=3); s.tube([(.40, 1.03, -.03), (.44, .98, 0), (.40, .93, .03)], .014, 'rope', n=4); s.tube([(.335, .99, 0), (.43, .98, 0)], .022, 'iron', n=5); s.tube([(.40, .985, 0), (.42, 1.06, .01)], .010, 'rope', n=4)
    s.fx('drips', (0, 1.62, 0), 'Cloud', n=7, spread=.26, rise=.62, size=.06)
    if i == 0:
        d = s.joint('Duck', (0, .92, 0)); s.move(d, 9.0, None, ry=[0, 360]); p = np.array([.13, .93, 0]); ball(s, p + [0, .055, 0], (.105, .080, .15), 'duck', n=10, k=6, bone=d); ball(s, p + [0, .175, .10], (.075, .072, .075), 'duck', n=9, k=6, bone=d); s.tube([p + [0, .17, .16], p + [0, .162, .225]], [.030, .020], 'beak', n=6, flat=(1.3, .5), bone=d); [ball(s, p + [q * .045, .195, .145], .011, 'ink', n=5, k=3, bone=d) for q in (-1, 1)]; s.tube([p + [0, .08, -.12], p + [0, .16, -.19]], [(0, .055), (1, .008)], 'duck', n=5, bone=d)
    else:
        f = s.joint('Frog', (-.30, 1.02, .14)); s.look(f, 5, 40, 10); s.move(f, 3.4, None, tall=[1, 1.07, 1]); p = np.array([-.30, 1.00, .14]); ball(s, p + [0, .075, 0], (.095, .075, .10), 'frog', n=9, k=6, bone=f); [(ball(s, p + [q * .048, .145, .040], .034, 'frog', n=7, k=5, bone=f), ball(s, p + [q * .050, .150, .066], .020, 'ink', n=6, k=4, bone=f), s.tube([p + [q * .07, .05, -.02], p + [q * .14, .02, .05]], [.035, .020], 'frog', n=5, bone=f)) for q in (-1, 1)]; s.tube([p + [-.05, .078, .092], p + [0, .068, .102], p + [.05, .078, .092]], .006, 'ink', n=3, bone=f); s.tube([p + [.10, .02, .03], p + [.10, .30, .02]], .009, 'stem', n=4, bone=f); [blade(s, p + [.10, .30, .02], p + [.10 + math.cos(a) * .19, .27, .02 + math.sin(a) * .19], .15, 'leaf', .12, f, 3) for a in np.linspace(0, TAU, 6)[:-1]]


@prop('Hall', n=3, solid=.7)
def CoalImps(s, i):
    """A heap of coal, 1.3 across, that some of has eyes: 0 with a shovel in it, 1 with a kettle on it, 2 in its bucket, or it was."""
    FORGE.on(s); s.paint('coal', 'stone', C('#38303e'), crack=6); s.paint('coal2', 'stone', C('#4c4254'), crack=6); s.paint('em', 'glow', C('#ff8a30'), hot=C('#fff0a0')); r = np.random.default_rng(i * 5 + 2); dome(s, (0, 0, 0), (.64, .38, .56), 'coal', 12, 4)
    for k in range(17):
        a, q = k * 2.4, .56 * math.sqrt((k + .5) / 17); y = .10 + .27 * (1 - (q / .62) ** 2); w = r.uniform(.10, .17); boulder(s, (math.cos(a) * q, y, math.sin(a) * q * .88), (w, w * .8, w), 'coal2' if k % 3 == 0 else 'coal', seed=k + i * 20, n=7, k=4, rough=.22)
    [ball(s, (r.uniform(-.4, .4), .28 + r.uniform(-.04, .06), r.uniform(-.3, .3)), .05, 'em', n=5, k=4) for _ in range(5)]
    for k, (x, z) in enumerate(((-.34, .40), (.26, .46), (.0, .10))[:3 if i else 2]):          # the ones that look back
        y = .17 if z > .3 else .40; j = s.joint('Imp%d' % k, (x, y, z)); s.move(j, 3.0 + .7 * k, 1.0, .8 * k, tall=[1, 1.16, .88, 1.08, 1], rz=[0, 9, -9, 0]); s.look(j, 4, 40, 10); ball(s, (x, y + .05, z), (.145, .135, .13), 'coal2', n=9, k=6, bone=j); [(ball(s, (x + q * .050, y + .075, z + .112), .035, 'em', n=7, k=4, bone=j), ball(s, (x + q * .052, y + .075, z + .140), .015, 'ink', n=5, k=3, bone=j)) for q in (-1, 1)]; [s.tube([(x + q * .05, y + .15, z), (x + q * .09, y + .24, z - .02)], [(0, .026), (1, .003)], 'coal', n=4, bone=j) for q in (-1, 1)]; s.tube([(x - .035, y + .015, z + .122), (x, y + .002, z + .130), (x + .035, y + .015, z + .122)], .007, 'em', n=3, bone=j)
    if i == 0:
        s.tube([(.10, .34, -.10), (.34, 1.04, -.24)], .022, 'woody', n=5); s.tube([(.28, 1.05, -.25), (.40, 1.03, -.23)], .024, 'woody', n=5); s.rings([[(.10 + x, .34 + y, -.10 + z) for x, y, z in P] for P in (((-.12, -.18, .02), (.08, -.20, .04), (.13, .02, -.02), (-.07, .04, -.03)), ((-.11, -.18, .045), (.075, -.20, .065), (.12, .02, .005), (-.06, .04, -.005)))], 'iron', crease=30)
    elif i == 1:
        t = s.joint('Kettle', (0, .44, -.24)); s.move(t, 1.8, .7, rz=[0, 5, -5, 3, 0]); p = np.array([0, .32, -.24]); turned(s, [(.16, 0), (.21, .07), (.19, .20), (.10, .27), (0, .28)], 'copper', p, n=12, bone=t); s.tube(bend([p + [.17, .09, 0], p + [.30, .16, 0], p + [.32, .27, 0]], 4), [(0, .045), (1, .026)], 'copper', n=6, bone=t); s.tube(bend([p + [-.15, .20, 0], p + [-.08, .42, 0], p + [.08, .42, 0], p + [.15, .20, 0]], 6), .014, 'iron', n=4, bone=t); ball(s, p + [0, .30, 0], .028, 'gold', n=6, k=4, bone=t); s.fx('steam', tuple(p + [.33, .30, 0]), 'Kettle', n=3, size=.12)
    else:
        with s.at((.42, .20, -.22), (0, 30, -62)):
            turned(s, [(.17, 0), (.23, .34), (.245, .36), (.22, .36), (.16, .02), (0, .02)], 'iron', n=12); s.ringtube((0, .30, 0), .235, .014, 'gold', n=12, k=4, rot=(90, 0, 0)); s.tube(bend([(-.22, .34, 0), (-.16, .52, .06), (.16, .52, .06), (.22, .34, 0)], 6), .012, 'iron', n=4)
    s.fx('sparks', (0, .4, 0), n=5, spread=.4, rise=.9); s.fx('smoke', (.1, .45, 0), n=2, size=.14, rise=.7, alpha=.3); s.fx('halo', (0, .35, .1), size=1.6, alpha=.34, colour='#ff8a40')


@prop('Hall', n=2, solid=True, dens=28)
def FrostSlide(s, i):
    """A slide, from 4.0 up (at z 0) down to the floor at z 6.6, curling a little, 1.3 wide inside: 0 ice, down which a seal goes over and over, 1 honey-coloured stone with water in it, and an otter."""
    (FROST, SEA)[i].on(s); s.paint('ice', 'glaze', C(('#a0dcff', '#ffcc80')[i])); s.paint('ice2', 'glaze', C(('#6ab8f0', '#d89848')[i])); s.paint('lip', 'plain', C(('#fbfdff', '#fff0d0')[i]), brush=.1); s.paint('seal', 'glaze', C(('#8a94b8', '#a8704a')[i])); s.paint('seal2', 'velvet', C(('#e8ecf8', '#f0d8b0')[i])); s.paint('wat', 'glaze', C('#6ac8e0')); f = lambda u: np.array([1.6 * math.sin(u * math.pi) * (1 - u * .3), 4.0 * (1 - u) ** 1.35 + .06, 6.6 * u]); w = [(-.78, .55), (-.62, .12), (0, 0), (.62, .12), (.78, .55)]; U = np.linspace(0, 1, 17)
    for dy, m in ((0, 'ice'), (-.10, 'ice2')):
        s.mesh([f(u) + [x, y + dy, 0] for u in U for x, y in w], [(q + 5, q + 6, q + 1, q) if dy == 0 else (q, q + 1, q + 6, q + 5) for k in range(16) for q in range(k * 5, k * 5 + 4)], m, orient=False, crease=80)
    s.mesh([f(0) + [x, y, 0] for x, y in w] + [f(0) + [x, y - .10, 0] for x, y in w[::-1]], [tuple(range(10))], 'ice2', orient=False); s.mesh([f(1) + [x, y, 0] for x, y in w] + [f(1) + [x, y - .10, 0] for x, y in w[::-1]], [tuple(range(10))[::-1]], 'ice2', orient=False)
    [s.tube([f(u) + [q * .80, .55, 0] for u in np.linspace(0, 1, 14)], [(0, .11), (.5, .14), (1, .10)], 'lip', n=6) for q in (-1, 1)]; r = np.random.default_rng(3 + i)
    for u in (.10, .26, .42, .58):                       # what holds it up
        p = f(u); [s.tube(bend([(p[0] + q * .58, 0, p[2] - .34), (p[0] + q * .52, p[1] * .5, p[2] - .30), (p[0] + q * .56, p[1] - .28, p[2] - .19), (p[0] + q * .56, p[1] - .01, p[2])], 5), [(0, .24), (.5, .13), (1, .15)], 'ice2' if i == 0 else 'rock', n=6, crease=20) for q in (-1, 1)]
    if i == 0:
        [s.tube([f(u) + [q * .84, .50, 0], f(u) + [q * .86, .50 - l, 0]], [(0, .055), (1, .004)], 'ice', n=4) for q in (-1, 1) for u, l in ((.08, .5), (.20, .38), (.32, .46), (.45, .34), (.60, .3))]
    else:
        [blade(s, f(u) + [q * .84, .60, 0], f(u) + [q * (1.04 + .1 * (k % 2)), .84, .10 * (-1) ** k], .16, 'leaf', .2, None, 3) for q in (-1, 1) for k, u in enumerate((.06, .18, .31, .44, .57, .70, .83))]
    go = lambda q: min(1, max(0, (q - .10) / .74)) ** 1.4; ease = lambda q, a, b: float(np.clip((q - a) / (b - a), 0, 1)); surf = lambda u, x: f(u) + [x, float(np.interp(abs(x), [0, .62, .78], [0, .12, .55])), 0]
    def way(q):                                          # which way it's facing: down the slope, and round with it
        u = go(q); d = f(min(1, u + .02)) - f(max(0, u - .02)); d[1] *= 1 - ease(q, .82, .92); y, p = math.atan2(d[0], d[2]), -math.atan2(d[1], math.hypot(d[0], d[2])); R = np.array([[math.cos(y), 0, math.sin(y)], [0, 1, 0], [-math.sin(y), 0, math.cos(y)]]) @ np.array([[1, 0, 0], [0, math.cos(p), -math.sin(p)], [0, math.sin(p), math.cos(p)]]); w_ = math.acos(np.clip((np.trace(R) - 1) / 2, -1, 1)); return np.degrees(np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]]) * (w_ / max(1e-6, 2 * math.sin(w_))))
    a = s.joint('Rider', f(0)); s.move(a, 9.0, 5.2, x=lambda q: f(go(q))[0], y=lambda q: f(go(q))[1] - f(0)[1] + (.18 if i == 0 else 0) * ease(q, .82, .95), z=lambda q: 6.6 * go(q) + .42 * ease(q, .82, .95), rx=lambda q: way(q)[0], ry=lambda q: way(q)[1], rz=lambda q: way(q)[2], big=lambda q: .06 + .94 * ease(q, .0, .10) * (1 - ease(q, .90, .99))); c = f(0) + [0, -.035, .0]
    H = [surf(.055 + math.sin(b) * .055, math.cos(b) * .40) + [0, .010, 0] for b in np.linspace(0, TAU, 13)]; s.mesh(H[:-1] + [surf(.055, 0) + [0, .012, 0]], [((k + 1) % 12, k, 12) for k in range(12)], 'night' if i == 0 else 'wat', orient=False); s.tube(H, .035, 'lip', n=5, cap0=False, cap1=False)
    s.tube([c + [0, .13, -.52], c + [0, .16, -.20], c + [0, .20, .16], c + [0, .32, .40]], [.06, .17, .19, .13], 'seal', n=9, bone=a, crease=80); ball(s, c + [0, .10, .06], (.15, .09, .30), 'seal2', n=9, k=5, bone=a); ball(s, c + [0, .40, .47], (.135, .125, .15), 'seal', n=11, k=7, bone=a); ball(s, c + [0, .365, .58], (.085, .060, .065), 'seal2', n=8, k=5, bone=a); ball(s, c + [0, .395, .635], .026, 'nose', n=6, k=4, bone=a); [ball(s, c + [q * .068, .445, .575], .020, 'ink', n=6, k=4, bone=a) for q in (-1, 1)]; [s.tube([c + [q * .14, .14, .16], c + [q * .36, .08, .10]], [(0, .06), (1, .03)], 'seal', n=6, flat=(1.4, .5), bone=a) for q in (-1, 1)]
    [s.tube([c + [q * .02, .13, -.50], c + [q * .16, .14, -.74]], [(0, .05), (1, .045)], 'seal', n=5, flat=(1.4, .45), bone=a) for q in (-1, 1)] if i == 0 else s.tube([c + [0, .13, -.48], c + [0, .12, -.96]], [(0, .07), (1, .02)], 'seal', n=6, bone=a)
    (dome(s, f(1) + [0, -.06, .46], (1.0, .24, .60), 'lip', 13, 4) if i == 0 else (turned(s, [(1.0, 0), (1.02, .07), (.90, .13), (.80, .08)], 'rock', f(1) + [0, -.06, .60], n=15, crease=30, cap1=False), turned(s, [(.86, .07), (0, .075)], 'wat', f(1) + [0, -.06, .60], n=15), s.fx('ring', tuple(f(1) + [0, .05, .60]), n=2, size=1.3, life=2.6, alpha=.5))); s.fx('snow' if i == 0 else 'bubbles', tuple(f(.95) + [0, .4, .2]), n=6, spread=.5, rise=.5); s.fx('sparkle', tuple(f(.4) + [0, .5, 0]), n=6, spread=1.4, rise=1.2, size=.12, colour=('#c8f0ff', '#ffe8b0')[i])


# ------------------------------------------------------------------ in the gardens
@prop('Hall', solid=.8, dens=26)
def Founder(s):
    """Whoever founded the place, 4.4 m high in stone: an old stag in a cloak, his staff, and a star held up in his hand that really is one. Birds have the antlers. Facing +z."""
    SKY.on(s); s.paint('straw', 'straw', C('#d8a850')); s.paint('st', 'marble', C('#d8ccd8')); s.paint('st2', 'stone', C('#b0a0b8'), crack=4.); s.paint('moss', 'foliage', C('#8ab868'), color2=C('#c8e090')); s.paint('beak', 'glaze', C('#f0a030')); s.paint('starr', 'glow', C('#ffe08a'), hot=C('#ffffff'))
    turned(s, [(1.05, 0), (1.10, .08), (1.00, .20), (.86, .28), (.84, .86), (.98, .96), (.98, 1.06), (0, 1.06)], 'st2', n=8, crease=20, rot=(0, 22.5, 0)); layers(s, sized(oval(1, 1, 12, power=6), .46, .20), [(0, -.02), (.015, .03)], 'gold', (0, .58, .780)); [s.tube([(-.32, y, .812), (.32 - .1 * k, y, .812)], .010, 'st2', n=3) for k, y in enumerate((.66, .58, .50))]; [ball(s, (math.cos(a) * .92, 1.04, math.sin(a) * .92), (.22, .06, .16), 'moss', n=7, k=4) for a in (2.2, 3.6, 5.6)]
    f = lambda a, p, y: p * (1 + (.09 if y < 2.0 else .03) * math.cos(a * 6)); s.rings([s.ring((x, y, z), rx, rz, 13, shape=lambda a, p, y=y: f(a, p, y)) for y, rx, rz, x, z in ((1.04, .76, .70, 0, 0), (1.45, .62, .56, 0, 0), (2.05, .44, .40, .02, .02), (2.50, .46, .38, .02, .04), (2.86, .38, .30, 0, .06), (3.05, .19, .19, 0, .10), (3.26, .16, .17, 0, .13))], 'st', cap0=False, crease=60)
    h = s.joint('Head', (0, 3.22, .13)); s.look(h, 9, 12, 6); ball(s, (0, 3.40, .20), (.185, .185, .23), 'st', n=12, k=7, bone=h); s.tube([(0, 3.38, .34), (0, 3.31, .60)], [.125, .078], 'st', n=8, bone=h); ball(s, (0, 3.345, .625), (.052, .042, .034), 'st2', n=7, k=4, bone=h); [ball(s, (q * .115, 3.44, .325), (.026, .030, .022), 'st2', n=6, k=4, bone=h) for q in (-1, 1)]; [s.tube([(q * .16, 3.46, .12), (q * .40, 3.50, .06)], [(0, .055), (.5, .070), (1, .008)], 'st', n=6, flat=(1, .5), bone=h) for q in (-1, 1)]; s.tube([(0, 3.24, .46), (0, 3.04, .50), (.02, 2.80, .44)], [.10, .085, .012], 'st', n=6, bone=h)
    for q in (-1, 1):                                    # antlers
        A = bend([(q * .09, 3.54, .16), (q * .26, 3.82, .02), (q * .52, 4.06, .0), (q * .58, 4.40, .10)], 7); s.tube(A, [(0, .044), (1, .012)], 'st', n=6, bone=h, crease=80); [s.tube([A[k], np.array(A[k]) + d], [(0, .028), (1, .006)], 'st', n=5, bone=h) for k, d in ((2, (-q * .02, .30, .14)), (3, (q * .24, .20, .08)), (5, (-q * .14, .30, .06)))]
    s.tube(bend([(-.40, 2.74, .06), (-.66, 2.40, .22), (-.60, 2.06, .50)], 5), [(0, .155), (.5, .13), (1, .12)], 'st', n=8, crease=80); ball(s, (-.60, 2.05, .54), (.09, .10, .09), 'st', n=8, k=5); s.tube([(-.62, 1.06, .62), (-.60, 2.10, .56), (-.56, 3.10, .50)], [.034, .030, .028], 'st2', n=6); s.tube(bend([(-.56, 3.08, .50), (-.52, 3.36, .48), (-.72, 3.44, .52), (-.78, 3.26, .54), (-.66, 3.20, .53)], 7), [(0, .030), (1, .012)], 'st2', n=6)
    s.tube(bend([(.40, 2.74, .06), (.74, 2.82, .20), (.82, 3.26, .35)], 5), [(0, .155), (.5, .13), (1, .115)], 'st', n=8, crease=80); ball(s, (.82, 3.33, .36), (.11, .10, .11), 'st', n=9, k=5); c = np.array([.82, 3.58, .37]); w = s.joint('Star', c); s.move(w, 9.0, None, ry=[0, 360]); layers(s, sized(star(1, .46), .26), [(.05, -.07), (0, 0), (.05, .07)], 'starr', c, crown=.03, sink=.03, bone=w); s.tube([c - [0, .24, 0], c - [0, .10, 0]], .020, 'gold', n=5); s.fx('halo', tuple(c), 'Star', size=1.8, alpha=.55, colour='#ffe08a'); s.fx('stars', tuple(c + [0, .2, 0]), n=5, spread=.3, rise=.8)
    [s.rings([[(math.cos(a) * r_ * 1.0, y, .02 + math.sin(a) * r_ * .9) for a in np.linspace(0, TAU, 14)[:-1]] for y, r_ in ((2.52, .47), (2.62, .465))], 'gold', cap0=False, cap1=False, crease=40)]
    with s.at((0, 0, 0), bone=h):
        turned(s, [(.02, -.05), (.085, -.02), (.115, .05), (.10, .07), (.06, .02), (0, .01)], 'straw', (.58, 4.40, .10), n=9); bird(s, (.58, 4.388, .10), .105, 'cloth', name='Robin', parent='Head'); bird(s, (-.52, 4.065, .0), .095, 'accent', name='Wren', face=180, parent='Head')
    s.fx('leaves', (0, 4.2, .2), n=2, spread=.6, rise=2.4)


@prop('Hall', solid=.8, dens=30)
def RuneStone(s):
    """The stone in the middle of the training yard, 2.6 m: it turns a quarter as it goes up, and its runes light one after another for whoever's score it was. A gem at the top in three gold claws, going round."""
    SKY.on(s); s.paint('st', 'stone', C('#a8a0c8'), crack=3.5); s.paint('st2', 'stone', C('#8a80a8'), crack=4.); s.paint('ru', 'glow', C('#7ad8ff'), hot=C('#ffffff')); s.paint('gm', 'gem', C('#6ac8ff'), glow=.7); turned(s, [(.92, 0), (.96, .06), (.86, .16), (.74, .20), (0, .20)], 'st2', n=8, crease=20); Y = [(.18, .56, 0), (.70, .46, 14), (1.30, .40, 34), (1.85, .36, 62), (2.10, .30, 78)]
    with fully(s):
        s.rings([[(math.cos(math.radians(float(np.interp(y, [q[0] for q in Y], [q[2] for q in Y]))) + a) * float(np.interp(y, [q[0] for q in Y], [q[1] for q in Y])), y, math.sin(math.radians(float(np.interp(y, [q[0] for q in Y], [q[2] for q in Y]))) + a) * float(np.interp(y, [q[0] for q in Y], [q[1] for q in Y]))) for a in np.linspace(0, TAU, 5)[:-1]] for y in np.linspace(.18, 2.10, 14)], 'st', crease=18)
    for k in range(4):                                   # it stands on four paws, and they've been there a while
        a = TAU * k / 4 + .1; d, e = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)]); s.tube([d * .40 + [0, .62, 0], d * .56 + [0, .36, 0], d * .74 + [0, .26, 0]], [(0, .10), (.6, .17), (1, .13)], 'st2', n=8, crease=80); ball(s, d * .78 + [0, .25, 0], (.17, .10, .17), 'st2', n=9, k=5); [ball(s, d * .92 + e * .10 * q + [0, .225, 0], (.055, .055, .055), 'st2', n=6, k=4) for q in (-1, 0, 1)]
    for k in range(8):                                   # the runes, two to a face
        y = .72 + .15 * k; w, t = float(np.interp(y, [q[0] for q in Y], [q[1] for q in Y])), float(np.interp(y, [q[0] for q in Y], [q[2] for q in Y])); a = math.radians(t + 45 + 90 * (k % 4)); j = s.joint('Rune%d' % k, (math.cos(a) * w * .70, y, math.sin(a) * w * .70)); s.move(j, 6.4, 1.2, .8 * k, big=[1, 1.35, 1.35, 1])
        with s.at((math.cos(a) * w * .705, y, math.sin(a) * w * .705), (0, 90 - math.degrees(a), 0), bone=j):
            layers(s, sized((star(1, .4, 4), MOON, DIAMOND, star(1, .5, 3), LEAFO, star(1, .45, 6), CROWN, star(1, .4))[k], .125), [(0, -.07), (.004, .014)], 'ru'); s.fx('sparkle', (0, 0, .05), n=1, spread=.05, rise=.05, size=.14, colour='#a8e8ff')
    for k in range(3):
        a = TAU * k / 3 + .4; s.tube(bend([(math.cos(a) * .22, 2.02, math.sin(a) * .22), (math.cos(a) * .40, 2.24, math.sin(a) * .40), (math.cos(a) * .32, 2.50, math.sin(a) * .32), (math.cos(a) * .13, 2.58, math.sin(a) * .13)], 6), [(0, .065), (1, .016)], 'gold', n=6)
    g = s.joint('Gem', (0, 2.40, 0)); s.move(g, 7.0, None, ry=[0, 360]); s.rings([s.ring((0, y, 0), q, q, 6) for y, q in ((2.10, .02), (2.32, .165), (2.48, .165), (2.66, .02))], 'gm', bone=g, crease=16); s.tube([(0, 2.06, 0), (0, 2.16, 0)], .05, 'gold', n=6); s.fx('halo', (0, 2.42, 0), 'Gem', size=1.6, alpha=.5, colour='#8ad8ff'); s.fx('runes', (0, 1.5, 0), n=6, spread=.85, rise=.1, size=.16); [ball(s, (math.cos(a) * .80, .20, math.sin(a) * .80), (.16, .05, .12), 'leafy', n=7, k=4) for a in (.6, 2.5, 4.4)]


@prop('Hall', n=2, solid=.2, dens=24)
def TeaHouse(s, i):
    """Somewhere to sit out of the sun, 6 m across and 5.4 high, its way in at -z: 0 seven toadstools that agreed to share a cap, 1 a bluebell upside down, on stalks. Lanterns in both, and somebody asleep on the roof of one."""
    (TREE, EVEN)[i].on(s); s.paint('flr', 'oak', C('#c89868'), grain='x', planks=5); s.paint('cap', 'velvet', C(('#e8505a', '#7a6ae8')[i])); s.paint('capu', 'velvet', C(('#fff0d8', '#c8c0ff')[i])); s.paint('dotw', 'velvet', C('#fff8ec')); s.paint('stalk', 'velvet', C(('#fff4e0', '#7ab868')[i])); s.paint('st', 'stone', C('#c8bcd0'), crack=4.)
    turned(s, [(3.02, 0), (3.06, .04), (2.98, .10)], 'st', n=16, crease=24, cap0=False, cap1=False); s.rings([s.ring((0, .10, 0), 2.98, 2.98, 16), s.ring((0, .105, 0), .02, .02, 16)], 'flr', cap0=False, cap1=False); n = 8
    for k in range(8):
        a = TAU * k / 8 - math.pi / 2; c, d = math.cos(a), math.sin(a)
        if k == 0:
            continue
        if i == 0:
            s.tube(bend([(c * 2.60, .08, d * 2.60), (c * 2.70, 1.2, d * 2.70), (c * 2.42, 2.36, d * 2.42)], 5), [(0, .20), (.5, .13), (1, .19)], 'stalk', n=8, crease=80); s.tube([(c * 2.60, .08, d * 2.60), (c * 2.60, .22, d * 2.60)], [.26, .19], 'stalk', n=9); [turned(s, [(.20, 1.70), (.26, 1.62), (.14, 1.78)][::-1], 'capu', (c * 2.645, 0, d * 2.645), n=9)] if k % 2 else None
        else:
            s.tube(bend([(c * 2.66, .06, d * 2.66), (c * 2.80, 1.5, d * 2.80), (c * 2.54, 3.14, d * 2.54)], 7), [(0, .11), (1, .075)], 'stalk', n=7, crease=80); [blade(s, (c * 2.68, .5 + .6 * m, d * 2.68), (c * (2.96 + .10 * m) - d * .30 * (-1) ** m, .96 + .6 * m, d * (2.96 + .10 * m) + c * .30 * (-1) ** m), .24, 'leaf', .2, None, 3) for m in range(3)]
        if k not in (4,):                                # a rail between
            b = a + TAU / 8
            if k < 7:
                P = [np.array([math.cos(t) * 2.64, .62 - .07 * math.sin((t - a) / (b - a) * math.pi), math.sin(t) * 2.64]) for t in np.linspace(a, b, 5)]; s.tube(P, .048, 'woody', n=6); [s.tube([(math.cos(t) * 2.64, .10, math.sin(t) * 2.64), (math.cos(t) * 2.64, .60, math.sin(t) * 2.64)], .028, 'woody', n=5) for t in np.linspace(a, b, 6)[1:-1]]
    if i == 0:
        s.rings([s.ring((0, y, 0), q, q, 22) for y, q in ((2.22, 2.10), (2.12, 2.96), (2.24, 3.36), (2.52, 3.44), (3.10, 3.16), (3.80, 2.46), (4.36, 1.50), (4.62, .50), (4.66, .02))], ['capu', 'capu', 'cap', 'cap', 'cap', 'cap', 'cap', 'cap'], cap0=False, cap1=False, crease=60); s.mesh([(math.cos(a) * q, y, math.sin(a) * q) for y, q in ((2.22, 2.12), (2.95, 1.66), (3.36, .80)) for a in np.linspace(0, TAU, 17)[:-1]] + [(0, 3.48, 0)], [(r_ * 16 + k, r_ * 16 + (k + 1) % 16, (r_ + 1) * 16 + (k + 1) % 16, (r_ + 1) * 16 + k) for r_ in range(2) for k in range(16)] + [(32 + k, 32 + (k + 1) % 16, 48) for k in range(16)], 'capu', orient=False, crease=60)
        for k in range(19):                              # its spots
            a, u = k * 2.4, (.92, .70, .46, .30)[k % 4]; q = 3.36 * u; y = float(np.interp(q, (.5, 1.5, 2.46, 3.16, 3.44), (4.62, 4.36, 3.80, 3.10, 2.52))); tilt = math.degrees(math.atan2(float(np.interp(q - .1, (.5, 1.5, 2.46, 3.16, 3.44), (4.62, 4.36, 3.80, 3.10, 2.52))) - float(np.interp(q + .1, (.5, 1.5, 2.46, 3.16, 3.44), (4.62, 4.36, 3.80, 3.10, 2.52))), .2))
            with s.at((math.cos(a) * q, y - .03, math.sin(a) * q), (tilt, 90 - math.degrees(a), 0)):
                ball(s, (0, 0, 0), (.46 - .07 * (k % 3), .12, .46 - .07 * (k % 3)), 'dotw', n=9, k=4)
        turned(s, [(.10, 4.60), (.14, 4.66), (.05, 4.76), (.04, 4.98)], 'gold', n=9); ball(s, (0, 5.05, 0), .10, 'gold', n=8, k=5); s.paint('cat', 'velvet', C('#e89a50')); c = np.array([-1.35, 4.24, 1.10]); b = s.joint('Cat', c); breathe(s, b, 4.0, .06); s.tube([c + [.34, .10, -.16], c + [.18, .16, .06], c + [-.12, .15, .10], c + [-.32, .06, .0]], [.11, .18, .17, .12], 'cat', n=8, bone=b, crease=80); ball(s, c + [-.36, .12, -.10], (.13, .11, .12), 'cat', n=10, k=6, bone=b); [s.tube([c + [-.40 + q * .06, .20, -.10], c + [-.41 + q * .08, .30, -.10]], [(0, .038), (1, .004)], 'cat', n=4, bone=b) for q in (-1, 1)]; s.fx('zzz', tuple(c + [-.4, .3, 0]), n=3, size=.13)
    else:
        P = 8; prof = ((5.10, .10), (4.96, .70), (4.50, 1.55), (3.90, 2.10), (3.20, 2.40), (2.72, 2.72), (2.44, 3.36)); R = [[(math.cos(a) * q * (1 + (.10 if y < 3 else .03) * math.cos(a * P)), y + (.16 * (1 - math.cos(a * P)) if y < 2.6 else 0), math.sin(a) * q * (1 + (.10 if y < 3 else .03) * math.cos(a * P))) for a in np.linspace(0, TAU, 25)[:-1]] for y, q in prof]; I = [[(x * .97, y - .05, z * .97) for x, y, z in r_] for r_ in R]; s.rings(R + I[::-1], ['cap'] * 6 + ['capu'] + ['capu'] * 6, cap0=True, cap1=True, crease=60); [s.tube([(math.cos(a) * q * 1.0, y + .02, math.sin(a) * q) for y, q in ((4.98, .66), (4.52, 1.58), (3.90, 2.15), (3.20, 2.46), (2.74, 2.90), (2.48, 3.62))], [(0, .03), (.5, .05), (1, .02)], 'capu', n=4) for a in np.linspace(0, TAU, P + 1)[:-1]]
        s.tube(bend([(0, 5.06, 0), (.06, 5.34, 0), (.34, 5.52, .05), (.56, 5.40, .08)], 6), [(0, .12), (1, .03)], 'stalk', n=7); [blade(s, (0, 5.08, 0), (math.cos(a) * .72, 5.02, math.sin(a) * .72), .34, 'leaf', .22, None, 3) for a in np.linspace(.3, TAU + .3, 6)[:-1]]
        [(s.tube([(math.cos(a) * .10, 5.05, math.sin(a) * .10), (math.cos(a) * .42, 3.96, math.sin(a) * .42)], .018, 'capu', n=4), ball(s, (math.cos(a) * .43, 3.90, math.sin(a) * .43), (.06, .10, .06), 'gold', n=7, k=4)) for a in (.4, 1.45, 2.5, 3.55, 4.6, 5.65)]
    y = 3.40 if i == 0 else 3.94; L_ = s.joint('Lantern', (0, y, 0)); s.move(L_, 4.4, None, rx=[0, 4, 0, -4], rz=[3, 0, -3, 0]); s.tube([(0, y + (.10 if i == 0 else 1.15), 0), (0, 2.96, 0)], .012, 'gold', n=4, bone=L_); turned(s, [(.03, 2.98), (.22, 2.84), (.24, 2.76), (.04, 2.80)][::-1], 'gold', n=10, bone=L_); ball(s, (0, 2.58, 0), (.19, .22, .19), 'glow', n=11, k=6, bone=L_); turned(s, [(.05, 2.30), (.17, 2.36), (.19, 2.42)], 'gold', n=10, bone=L_); lit(s, (0, 2.56, 0), 3.0, L_, .42)
    s.fx('moths', (0, 2.5, 0), n=4, spread=.8, rise=.3); s.fx('petals' if i else 'dust', (0, 2.4, 0), n=6, spread=2.6, rise=1.8)


@prop('Hall', solid=.8, dens=30)
def WishingWell(s):
    """The market's well, 2 m across and 3.4 high: somebody lives down it, comes up with the bucket to see who's wished, and goes back to think about it."""
    TREE.on(s); s.paint('stn', 'stone', C('#c8bcc8'), crack=3.); s.paint('roof', 'glaze', C('#d84a4a')); s.paint('wat', 'glaze', C('#5ab0d8')); s.paint('imp', 'velvet', C('#7ac0a0')); s.paint('impb', 'velvet', C('#e8f8d8')); turned(s, [(1.02, 0), (1.06, .06), (.94, .12), (.92, .74), (1.02, .80), (1.02, .92), (.72, .92), (.70, .30)], 'stn', n=16, crease=26, cap1=False); [block(s, (math.cos(a) * .955, .22 + .19 * (k % 3), math.sin(a) * .955), (.28, .15, .10), 'stn', .02, (0, 90 - math.degrees(a), 0)) for k, a in enumerate(np.linspace(0, TAU, 14)[:-1])]; turned(s, [(.71, .48), (0, .49)], 'wat', n=14); s.fx('ring', (0, .52, 0), n=2, size=1.1, life=2.4, alpha=.5)
    for q in (-1, 1):
        s.tube(bend([(q * .86, .80, 0), (q * .94, 1.6, .03), (q * .84, 3.19, 0)], 6), [(0, .095), (.5, .080), (1, .090)], 'woody', n=7, crease=80); s.tube([(q * .84, 2.30, 0), (q * .84, 2.66, .58)], .05, 'woody', n=6); s.tube([(q * .84, 2.30, 0), (q * .84, 2.66, -.58)], .05, 'woody', n=6)
    s.tube([(-.98, 1.72, 0), (.98, 1.72, 0)], .055, 'woodx', n=7); W = s.joint('Windlass', (0, 1.72, 0)); s.move(W, 12.0, None, rx=[0, 0, 540, 540, 0]); turned(s, [(.13, -.62), (.13, .62)], 'woodx', (0, 1.72, 0), (0, 0, 90), n=9, bone=W); [s.ringtube((x, 1.72, 0), .140, .026, 'rope', n=11, k=4, rot=(0, 90, 0), bone=W) for x in np.linspace(-.28, .28, 6)]; s.tube([(1.0, 1.72, 0), (1.08, 1.72, 0), (1.08, 1.42, 0), (1.28, 1.42, 0)], .026, 'iron', n=5, bone=W); s.tube([(.60, 1.72, 0), (1.04, 1.72, 0)], .034, 'iron', n=5, bone=W)
    B = s.joint('Bucket', (0, 1.0, 0)); s.move(B, 12.0, None, y=[-.36, -.36, .10, .10, -.36]); s.tube([(0, 1.70, .13), (0, 1.02, .13)], .016, 'rope', n=4); s.tube([(0, 1.30, .13), (0, 1.02, .10), (0, .98, 0)], .016, 'rope', n=4, bone=B); p = np.array([0, .60, 0]); turned(s, [(.19, 0), (.24, .30), (.25, .32), (.22, .32), (.18, .03), (0, .03)], 'woody', p, n=12, bone=B); [s.ringtube(p + [0, y, 0], r_, .014, 'iron', n=12, k=4, rot=(90, 0, 0), bone=B) for y, r_ in ((.06, .205), (.24, .235))]; s.tube(bend([p + [-.23, .30, 0], p + [-.12, .46, 0], p + [.12, .46, 0], p + [.23, .30, 0]], 6), .012, 'iron', n=4, bone=B)
    h = s.joint('Imp', p + [0, .30, 0], 'Bucket'); s.look(h, 5, 60, 20); s.move(h, 12.0, None, y=[-.10, -.10, .02, .02, -.10]); ball(s, p + [0, .40, .02], (.15, .135, .14), 'imp', n=11, k=7, bone=h); ball(s, p + [0, .365, .12], (.085, .060, .055), 'impb', n=8, k=5, bone=h); [s.tube([p + [q * .12, .42, 0], p + [q * .30, .50, -.03]], [(0, .055), (1, .006)], 'imp', n=5, flat=(1, .5), bone=h) for q in (-1, 1)]; ball(s, p + [0, .20, 0], (.13, .14, .12), 'imp', n=9, k=5, bone=h); s.tube([p + [0, .52, 0], p + [.03, .62, .02], p + [.08, .64, .03]], [.026, .018, .022], 'leaf', n=5, bone=h)
    with s.at((0, 0, 0), bone=h):
        eyes(s, tuple(p + [0, .435, .125]), .105, .034, '#ffb830', 'imp', parent='Imp', every=3.2)
    R = lambda z0, y0, z1, y1, m: s.mesh([(-1.16, y0, z0), (1.16, y0, z0), (1.02, y1, z1), (-1.02, y1, z1)], [(0, 1, 2, 3), (3, 2, 1, 0)], m, orient=False)
    for g in (-1, 1):                                    # shingles, course by course
        for k in range(5):
            z0, y0 = g * (.92 - .17 * k), 2.318 + .165 * k; N = 9; [layers(s, [(-.135, 0), (.135, 0), (.135, .20), (-.135, .20)], [(.008, -.012), (0, .012)], 'roof', (-1.12 + 2.24 * (m + .5 * (k % 2)) / (N - .5), y0, z0 + g * .02), (-46, 0 if g > 0 else 180, 0)) for m in range(N)]
        P = [np.array(v, float) for v in ((-1.14, 2.34, g * .90), (1.14, 2.34, g * .90), (1.14, 3.22, 0), (-1.14, 3.22, 0))]; Q = [v - [0, .05, 0] for v in P]; s.mesh(P + Q, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (3, 7, 4, 0)][::1] if g > 0 else [(3, 2, 1, 0), (4, 5, 6, 7), (1, 5, 4, 0), (2, 6, 5, 1), (0, 4, 7, 3)], 'woodx', orient=False)
    s.tube([(-1.22, 3.22, 0), (1.22, 3.22, 0)], .06, 'woodx', n=6); [ball(s, (q * 1.24, 3.22, 0), .085, 'gold', n=8, k=5) for q in (-1, 1)]; [s.mesh([(q * 1.10, 2.36, -.88), (q * 1.10, 2.36, .88), (q * 1.10, 3.20, 0)], [(0, 1, 2), (2, 1, 0)], 'planky', orient=False) for q in (-1, 1)]; [ball(s, (math.cos(a) * 1.02, .05, math.sin(a) * 1.02), (.22, .07, .16), 'leafy', n=7, k=4) for a in (.5, 2.2, 3.9, 5.2)]; s.fx('coins', (.3, 1.0, .5), n=3, spread=.3, rise=.3); s.fx('sparkle', (0, .8, 0), n=5, spread=.5, rise=.4)


@prop('Hall', n=2, solid=.7)
def HayMound(s, i):
    """Hay: 0 a bale and a heap with a fork in it, and something in the heap that sneezes, 1 two bales with a hen on them, and she isn't moving."""
    FERN.on(s); s.paint('hay', 'straw', C('#e8c058')); s.paint('hay2', 'straw', C('#c89a3a')); s.paint('hen', 'velvet', C('#fff4e4')); s.paint('comb', 'glaze', C('#e8404a')); s.paint('beak', 'glaze', C('#f0a030'))
    def bale(c, yaw, r=.52, L=1.0):
        with s.at(c, (0, yaw, 0)):
            turned(s, [(r * .62, -L / 2), (r * .95, -L / 2 + .01), (r, -L * .40), (r, L * .40), (r * .95, L / 2 - .01), (r * .62, L / 2)], 'hay', rot=(0, 0, 90), n=14, crease=40); [s.ringtube((x, 0, 0), r * 1.005, .015, 'rope', n=14, k=4, rot=(0, 90, 0)) for x in (-L * .24, L * .24)]; [curl(s, (q * L * .502, 0, 0), r * .70, .035, 'hay2', turns=2.2, rot=(0, 90 * q, 0)) for q in (-1, 1)]
    if i == 0:
        bale((-.62, .51, 0), 14); dome(s, (.66, 0, .06), (.70, .72, .60), 'hay', 13, 6); r = np.random.default_rng(3); [s.tube([(.66 + math.cos(a) * q * .58, .16 + .52 * math.sqrt(1 - q * q) - .05, .06 + math.sin(a) * q * .50), (.66 + math.cos(a) * (q * .58 + .16), .26 + .52 * math.sqrt(1 - q * q), .06 + math.sin(a) * (q * .50 + .16))], .012, 'hay2', n=3) for a, q in ((r.uniform(0, 6.3), r.uniform(.2, .9)) for _ in range(16))]; s.tube([(.86, .48, -.12), (1.10, 1.52, -.30)], .022, 'woody', n=5); [s.tube(bend([(.86, .50, -.12), (.86 + d, .44, -.10), (.84 + d, .20, -.05)], 3), .010, 'steel', n=4) for d in (-.10, 0, .10)]
        e = s.joint('Who', (.60, .40, .54)); s.move(e, 5.0, 1.0, z=[0, .02, -.05, .12, 0], y=[0, .02, 0, .03, 0]); ball(s, (.60, .36, .50), (.12, .10, .10), 'accent', n=9, k=5, bone=e); ball(s, (.60, .34, .605), .034, 'nose', n=6, k=4, bone=e); [ball(s, (.60 + q * .055, .41, .578), .020, 'eyew', n=6, k=4, bone=e) for q in (-1, 1)]; [ball(s, (.60 + q * .056, .411, .594), .010, 'ink', n=5, k=3, bone=e) for q in (-1, 1)]; [s.tube([(.60 + q * .06, .44, .49), (.60 + q * .10, .56, .46)], [(0, .035), (1, .010)], 'accent', n=5, bone=e) for q in (-1, 1)]; s.fx('crumbs', (.60, .4, .7), n=5, spread=.14, rise=.3, colour='#f0d070')
    else:
        bale((-.10, .51, .28), 4, L=1.3); bale((.06, .51, -.72), -5, L=1.2); bale((.0, 1.32, -.22), 2, .46, 1.1); c = np.array([.05, 1.77, -.22]); turned(s, [(.10, -.02), (.24, .02), (.26, .08), (.18, .06), (0, .03)], 'hay2', c, n=11); h = s.joint('Hen', c); s.move(h, 4.0, None, tall=[1, 1.05, 1, .98]); ball(s, c + [0, .16, 0], (.20, .16, .16), 'hen', n=11, k=6, bone=h); [blade(s, c + [-.14, .20, z], c + [-.38, .40, z * 1.6], .13, 'hen', .1, h, 3) for z in (-.05, 0, .05)]; g = s.joint('HHead', c + [.13, .24, 0], 'Hen'); s.look(g, 5, 60, 20); s.move(g, 3.0, .6, rz=[0, -14, 0]); s.tube([c + [.12, .20, 0], c + [.20, .38, 0]], [.09, .065], 'hen', n=7, bone=g); ball(s, c + [.21, .41, 0], .075, 'hen', n=9, k=6, bone=g); s.tube([c + [.27, .41, 0], c + [.35, .395, 0]], [(0, .024), (1, .004)], 'beak', n=5, bone=g); [ball(s, c + [.17 + .035 * k, .485 - .01 * abs(k - 1), 0], .026, 'comb', n=5, k=4, bone=g) for k in range(3)]; [ball(s, c + [.245, .43, z], .011, 'ink', n=5, k=3, bone=g) for z in (-.058, .058)]; s.fx('feathers', tuple(c + [0, .2, 0]), n=2, spread=.2, rise=.6)
    [s.tube([(math.cos(a) * q, .012, math.sin(a) * q), (math.cos(a) * q + .18 * math.cos(a * 3), .014, math.sin(a) * q + .18 * math.sin(a * 3))], .010, 'hay2', n=3) for a, q in zip(np.linspace(.3, 6.2, 9), (.9, 1.05, .85, 1.0, .95, 1.1, .9, 1.0, .95))]; s.fx('dust', (0, .8, .2), n=5, spread=.8, rise=.5, colour='#ffe8a0')


@prop('Hall', n=4, solid=.7, dens=28)
def CaveSpire(s, i):
    """What water makes in ten thousand years, up to 4.6 m high, and who's moved in: 0 a tall one, lit from inside, 1 three, with bats, 2 a comb of them, a glow-worm along the top, 3 somebody's house, with a door that opens and a chimney."""
    TOMB.on(s); s.paint('sp', 'stone', C(('#8a7cb0', '#7a80b8', '#9a7ca8', '#8078a8')[i]), crack=2.6); s.paint('sp2', 'stone', C(('#a898c8', '#98a0d0', '#b898c0', '#a098c0')[i]), crack=3.2); s.paint('gl', 'glow', C(('#7ae0ff', '#c8a0ff', '#a8ffb8', '#ffd080')[i]), hot=C('#ffffff')); r = np.random.default_rng(i * 9 + 1)
    def spine_(x, z, h, seed):                           # where its middle is, so far up
        return lambda t: np.array([x + .05 * h * math.sin(t * 3 + seed), t * h, z + .03 * h * math.cos(t * 4 + seed)])
    wide = lambda w, t: w * (1 - t) ** .62 * (1 - .28 * math.sin(math.pi * min(1, t * 1.15)))

    def tiers(mid, width, h, K, m, n, seed, tip=True):          # tier on tier, each run down over the last
        q = np.random.default_rng(seed + 40); T = np.concatenate([[0], np.sort((np.arange(1, K) + q.uniform(-.28, .28, K - 1)) / K * .92), [1.0]]); R = []
        for k in range(K):
            t0, t1 = T[k], T[k + 1]; last = k == K - 1; R += [(max(0, t0 - (0 if k == 0 else .05 / max(h, 1))), width(t0) * (1.0 if k == 0 else 1.10)), (t0 + (t1 - t0) * .4, width(t0 + (t1 - t0) * .4)), (t1, width(min(t1, .985)) * (.5 if last and tip else 1.0 if last else .90))]
        s.rings([[mid(t) + [math.cos(a) * r_ * (1 + .11 * math.sin(a * 5 + seed) + .06 * math.sin(a * 2 + k)), (0 if t <= 0 or t >= 1 else r_ * (.13 * math.sin(a * 3 + k * 2.1) if k % 3 != 1 else 0)), math.sin(a) * r_ * (1 + .11 * math.sin(a * 5 + seed) + .06 * math.cos(a * 3 + k))] for a in np.linspace(0, TAU, n + 1)[:-1]] for k, (t, r_) in enumerate(R)], [m if k % 3 else 'sp2' for k in range(len(R) - 1)] if m == 'sp' else m, cap0=False, crease=50)

    def spire(x, z, h, w, m='sp', n=8, seed=0):
        tiers(spine_(x, z, h, seed), lambda t: wide(w, t), h, max(2, int(round(h * 1.05 + .6))), m, n, seed)
    if i == 0:
        spire(0, 0, 4.4, 1.05, seed=2, n=10); spire(1.05, .35, 1.7, .48, 'sp2', seed=3); spire(-.95, .45, 1.2, .42, 'sp2', seed=4); j = s.joint('Glow', (0, 2.0, 0)); s.move(j, 5.0, None, big=[1, 1.03, 1, .98])
        for k, (a, y) in enumerate(((.9, .7), (1.9, 1.2), (1.2, 1.9), (2.4, 2.4), (.5, 1.5), (1.6, 2.9))):          # cracks with the light coming through
            w = wide(1.05, y / 4.4); c = np.array([.22 * math.sin(y / 4.4 * 3 + 2) + math.cos(a) * w * .92, y, .13 * math.cos(y / 4.4 * 4 + 2) + math.sin(a) * w * .92]); s.tube([c - [0, .26, 0], c + [.03, 0, 0], c + [-.02, .26, 0]], [(0, .010), (.5, .075), (1, .010)], 'gl', n=5, bone=j)
        s.fx('halo', (0, 1.9, .5), size=3.6, alpha=.34, colour='#7ae0ff'); s.fx('drips', (.1, 4.4, 0), n=2, spread=.1, rise=2.0)
    elif i == 1:
        spire(0, 0, 3.4, .80, seed=5, n=9); spire(.85, .30, 2.3, .55, 'sp2', seed=6); spire(-.75, .40, 1.9, .52, seed=7)
        for k, (S, u, a) in enumerate((((0, 0, 3.4, .80, 5), .56, .9), ((0, 0, 3.4, .80, 5), .66, 1.9), ((-.75, .40, 1.9, .52, 7), .74, 1.2))):          # bats, by their feet
            o = spine_(*S[:3], S[4])(u); r_ = wide(S[3], u); x, y, z = o + [math.cos(a) * (r_ + .15), 0, math.sin(a) * (r_ + .15)]; s.tube([o + [0, .10, 0], o + [math.cos(a) * r_, .07, math.sin(a) * r_], (x, y - .005, z)], [.10, .075, .030], 'sp2', n=6)
            b = s.joint('Bat%d' % k, (x, y, z)); s.move(b, 3.4 + .5 * k, None, k, rz=[0, 7, 0, -7]); ball(s, (x, y - .13, z), (.075, .13, .07), 'night', n=8, k=5, bone=b); ball(s, (x, y - .27, z + .02), .06, 'night', n=8, k=5, bone=b); [s.tube([(x + q * .03, y - .31, z + .02), (x + q * .055, y - .38, z + .02)], [(0, .026), (1, .003)], 'night', n=4, bone=b) for q in (-1, 1)]; [ball(s, (x + q * .022, y - .275, z + .074), .011, 'gl', n=5, k=3, bone=b) for q in (-1, 1)]; [layers(s, [(0, 0), (q * .10, -.02), (q * .13, -.16), (q * .07, -.13), (q * .05, -.22), (0, -.20)][::q], [(0, -.006), (0, .006)], 'cloth', (x + q * .03, y - .04, z + .035), bone=b) for q in (-1, 1)]; s.tube([(x, y + .01, z), (x, y - .04, z)], .012, 'night', n=4, bone=b)
        s.fx('birds', (0, 3.4, 0), n=2, spread=1.0, rise=.5, size=.14, colour='#5a4a80'); s.fx('wisps', (0, .5, .7), n=2, spread=.5, rise=.6)
    elif i == 2:
        H = (1.2, 1.9, 2.7, 3.2, 2.5, 1.7, 1.1); [spire(-1.35 + .45 * k, .14 * math.sin(k * 2), h, .40, 'sp' if k % 2 else 'sp2', n=7, seed=k) for k, h in enumerate(H)]; P = bend([(-.98, 1.86, .24), (-.45, 2.40, .22), (.05, 2.70, .20), (.55, 2.36, .22), (.96, 1.72, .24)], 13); w = s.joint('Worm', (0, 2.2, .2)); s.move(w, 4.0, None, y=[0, .02, 0, -.02], rz=[0, 1.4, 0, -1.4]); s.tube(P, [(0, .03), (.2, .095), (.9, .10), (1, .085)], 'gl', n=7, bone=w, crease=80); [ball(s, P[k], (.125, .115, .115), 'accent' if k % 4 else 'gl', n=8, k=5, bone=w) for k in range(1, 12, 2)]; h = s.joint('WHead', P[-1], 'Worm'); s.look(h, 5, 50, 20); c = np.array(P[-1]) + [.05, -.05, .06]; ball(s, c, .125, 'gl', n=10, k=6, bone=h); [(ball(s, c + [q * .05, .035, .095], .026, 'ink', n=6, k=4, bone=h), s.tube([c + [q * .04, .10, 0], c + [q * .08, .22, .02]], .010, 'accent', n=4, bone=h), ball(s, c + [q * .082, .23, .02], .024, 'gl', n=6, k=4, bone=h)) for q in (-1, 1)]; s.fx('halo', (0, 2.4, .4), size=2.6, alpha=.40, colour='#a8ffb8')
    else:
        M, W = (lambda t: np.array([.10 * math.sin(t * 5), t * 3.7, .06 * math.cos(t * 4)])), (lambda t: float(np.interp(t, (0, .16, .34, .50, .66, .82, 1), (1.12, .96, .90, .84, .62, .32, .03)))); tiers(M, W, 3.7, 4, 'sp', 11, 3); spire(1.12, .45, 1.4, .42, 'sp2', seed=8); s.tube([(-.42, 2.3, .1), (-.56, 2.85, .12)], [.13, .11], 'rock', n=7); s.ringtube((-.56, 2.86, .12), .11, .035, 'rock', n=8, k=4, rot=(96, 0, 0))
        with s.at((.05, .02, 1.07), (-7, 0, 0)):
            O = [(-.24, 0), (.24, 0)] + [(math.cos(a) * .24, .46 + math.sin(a) * .24) for a in np.linspace(0, math.pi, 7)]; layers(s, [(x * 1.25, y * 1.12) for x, y in O], [(0, -.30), (0, .06), (.02, .09)], 'sp2'); layers(s, O, [(0, .070), (0, .085)], 'gl'); d = s.joint('Door', (-.22, .3, .10)); s.move(d, 8.0, 2.6, ry=[0, -58, -62, -56, 0]); layers(s, O, [(0, .088), (0, .112), (.015, .124)], 'accent', bone=d); ball(s, (.15, .32, .135), .022, 'gold', n=6, k=4, bone=d)
        for x, y in ((-.34, 1.42), (.36, 1.66), (.02, 2.12)):          # windows, with somebody's light on
            u = y / 3.7; o = M(u); r_ = W(u); z = o[2] + math.sqrt(max(.01, r_ * r_ - (x - o[0]) ** 2)); a_ = math.degrees(math.atan2(x - o[0], z - o[2]))
            with s.at((x, y, z - .03), (-10, a_, 0)):
                layers(s, sized(oval(1, 1, 9), .17, .20), [(0, -.12), (0, .04)], 'sp2'); layers(s, sized(oval(1, 1, 9), .12, .15), [(0, .035), (0, .052)], 'gl'); s.tube([(-.12, 0, .056), (.12, 0, .056)], .012, 'woodx', n=4); s.tube([(0, -.15, .056), (0, .15, .056)], .012, 'woodx', n=4)
        s.fx('smoke', (-.57, 2.95, .12), n=3, size=.16, rise=.8, alpha=.4); s.fx('halo', (0, .6, 1.2), size=1.8, alpha=.4, colour='#ffd080')
    for k in range(6):                                   # little ones round the foot, and mushrooms with a light in them
        a = k * 1.05 + i; q = 1.25 + .2 * (k % 2) if i != 2 else 1.7 - .5 * abs(math.sin(a)); x, z = math.cos(a) * q, math.sin(a) * q * (.9 if i != 2 else .45); (spire(x, z, .34 + .16 * (k % 3), .15, 'sp2', 6, k) if k % 2 else (s.tube([(x, 0, z), (x + .02, .20, z)], .026, 'sp2', n=5), turned(s, [(.10, .18), (.075, .25), (0, .29)], 'gl', (x + .02, 0, z), n=8, cap0=True)))


@prop('Hall', n=4, ground=None, loose=True, shade=False)
def WaterLily(s, i):
    """Lilies, 2.2 m across, on the water (y 0): 0 with a frog, 1 a dragonfly, 2 a duckling asleep in the biggest flower, 3 candles somebody's floated out on them."""
    SEA.on(s); s.paint('pad', 'leaf', C(('#5ab060', '#6ab84a', '#4aa878', '#7ab850')[i]), color2=C('#c8e890')); s.paint('padu', 'plain', C('#8a5a6a')); s.paint('pet', 'velvet', C(('#ff9ac8', '#ffffff', '#ffd070', '#c8a0ff')[i])); s.paint('pet2', 'velvet', C(('#ffd0e4', '#ffe0f0', '#fff0c0', '#ecdcff')[i])); s.paint('frog', 'glaze', C('#7ac850')); r = np.random.default_rng(i + 7); n = 7 + i % 2; js = [s.joint('Bob%d' % k, (math.cos(k * 2.1) * .6, 0, math.sin(k * 2.1) * .6)) for k in range(3)]; [s.move(j, 4.0 + .5 * k, None, k, y=[0, .018, 0, -.012], rx=[0, 1.6, 0, -1.6], rz=[1.4, 0, -1.4, 0]) for k, j in enumerate(js)]; C_ = []
    for k in range(n):
        a = k * 2.4 + i; q = .34 * math.sqrt(k * 1.35); w = .20 + .085 * ((k * 5 + i) % 3); c = np.array([math.cos(a) * q * 1.12, .012 + .006 * k, math.sin(a) * q]); b = js[k % 3]; C_.append((c, w, b)); m = 12; A = np.linspace(a + .26, a + TAU - .26, m); V = [c + [math.cos(t) * w, .016 + .012 * math.sin(t * 3), math.sin(t) * w] for t in A] + [c + [math.cos(a) * w * .12, 0, math.sin(a) * w * .12]]; s.mesh(V, [(j_ + 1, j_, m) for j_ in range(m - 1)], 'pad', orient=False, bone=b); s.mesh([v - [0, .004, 0] for v in V], [(j_, j_ + 1, m) for j_ in range(m - 1)], 'padu', orient=False, bone=b)
        if k % 3 == 0 or (i == 2 and k == 1):            # a flower: two rings of petals and a heart
            f = c + [0, .02, 0]; R = .20 if (i == 2 and k == 0) else .125; [blade(s, f + [math.cos(t) * R * .20, .0, math.sin(t) * R * .20], f + [math.cos(t) * R, R * .50, math.sin(t) * R], R * .62, 'pet', .28, b, 3) for t in np.linspace(0, TAU, 8)[:-1]]; [blade(s, f + [math.cos(t) * R * .12, .01, math.sin(t) * R * .12], f + [math.cos(t) * R * .62, R * .85, math.sin(t) * R * .62], R * .48, 'pet2', .2, b, 3) for t in np.linspace(.4, TAU + .4, 6)[:-1]]; (not (i == 2 and k == 0)) and ball(s, f + [0, R * .28, 0], (R * .28, R * .24, R * .28), 'gold', n=7, k=4, bone=b)
    c, w, b = C_[0 if i == 2 else 2]; p = c + [0, .02, 0]
    if i == 0:
        f = s.joint('Frog', p, 'Bob2'); s.look(f, 5, 60, 10); s.move(f, 4.0, None, tall=[1, 1.08, 1, .97]); ball(s, p + [0, .06, 0], (.090, .070, .100), 'frog', n=9, k=6, bone=f); [(ball(s, p + [q * .045, .125, .045], .032, 'frog', n=7, k=5, bone=f), ball(s, p + [q * .047, .130, .070], .019, 'ink', n=6, k=4, bone=f), s.tube([p + [q * .07, .05, -.05], p + [q * .13, .04, .02], p + [q * .10, .005, .06]], [.034, .024, .014], 'frog', n=5, bone=f)) for q in (-1, 1)]; s.fx('bubbles', tuple(p + [.3, 0, .2]), n=3, spread=.1, rise=.3)
    elif i == 1:
        d = s.joint('Fly', p + [0, .16, 0], 'Bob2'); s.move(d, 6.0, None, ry=[0, 24, 0, -24]); s.tube([p, p + [.02, .15, 0]], .008, 'stem', n=4, bone=b); s.tube([p + [.02, .16, .08], p + [.02, .17, 0], p + [.02, .185, -.20]], [.018, .016, .006], 'accent', n=5, bone=d); ball(s, p + [.02, .165, .10], .026, 'glow', n=7, k=4, bone=d)
        for q in (-1, 1):
            g = s.joint('W%d' % (q > 0), p + [.02, .18, .02], 'Fly'); s.move(g, .30, None, rz=[0, 34 * q, 0, -14 * q]); [s.tube([p + [.02, .18, z], p + [.02 + q * .20, .20, z + dz]], [(0, .010), (.6, .034), (1, .008)], 'glass', n=4, flat=(1, .12), bone=g) for z, dz in ((.04, .04), (0, -.05))]
    elif i == 2:
        s.paint('duck', 'velvet', C('#ffe07a')); s.paint('beak', 'glaze', C('#ff9a3a')); f = s.joint('Duck', p, 'Bob0'); breathe(s, f, 3.4, .07); ball(s, p + [0, .075, 0], (.095, .065, .110), 'duck', n=9, k=6, bone=f); ball(s, p + [.03, .125, .055], (.056, .050, .056), 'duck', n=9, k=5, bone=f); s.tube([p + [.055, .115, .095], p + [.085, .105, .13]], [.020, .010], 'beak', n=5, bone=f); s.fx('zzz', tuple(p + [.05, .2, .06]), n=2, size=.07)
    else:
        for k in (1, 2, 4, 5):
            c, w, b = C_[k]; p = c + [w * .1, .018, 0]; s.tube([p, p + [0, .05 + .02 * (k % 2), 0]], .030, 'wax', n=7, bone=b); s.fx('flame', tuple(p + [0, .10 + .02 * (k % 2), 0]), 'Bob%d' % (k % 3), size=.07); s.fx('halo', tuple(p + [0, .10, 0]), 'Bob%d' % (k % 3), size=.8, alpha=.4)
    s.fx('fireflies', (0, .35, 0), n=2, spread=.8, rise=.2) if i in (1, 3) else None


@prop('Hall', n=2)
def ReedBed(s, i):
    """Reeds at the water's edge, 1.9 m: 0 bulrushes, a wren's nest slung between two, 1 pampas, with the moon in it, or something round and lit."""
    FERN.on(s); s.paint('rd', 'leaf', C(('#7aa850', '#a8b868')[i]), color2=C('#d8e898'), veins=False); s.paint('bul', 'velvet', C('#8a5230')); s.paint('plume', 'velvet', C('#fff0e0')); s.paint('beak', 'glaze', C('#f0a030')); r = np.random.default_rng(i + 2); js = [s.joint('Sway%d' % k, (math.cos(k * 2.1) * .2, 0, math.sin(k * 2.1) * .2)) for k in range(3)]; [s.move(j, 4.2 + .4 * k, None, k * .9, rz=[0, 4, 0, -4], rx=[3, 0, -3, 0]) for k, j in enumerate(js)]; ball(s, (0, .01, 0), (.52, .07, .46), 'soil', n=10, k=4)
    for k in range(20):
        a = k * 2.4; q = .42 * math.sqrt((k + .4) / 20); p = np.array([math.cos(a) * q, .0, math.sin(a) * q]); h = r.uniform(1.0, 1.8); e = p * [1.5, 0, 1.5] + [0, h, 0]; b = js[k % 3]
        if k % 2 == 0:
            s.tube([p, (p + e) / 2 + [.02, 0, 0], e], [.014, .012, .008], 'rd', n=4, bone=b); (s.tube([e - [0, .04, 0], e + [0, .10, 0], e + [0, .22, 0]], [.026, .034, .024], 'bul', n=6, bone=b), s.tube([e + [0, .21, 0], e + [0, .34, 0]], [.008, .003], 'rd', n=3, bone=b)) if i == 0 else s.tube(bend([e - [0, .06, 0], e + [.03, .20, 0], e + [.14, .44, .02]], 5), [(0, .02), (.45, .085), (1, .008)], 'plume', n=6, bone=b)
        else:
            blade(s, p, e * [1.25, .84, 1.25], .11, 'rd', .16, b, 4)
    if i == 0:
        n_ = np.array([.05, .86, .20]); b = s.joint('Nest', n_, 'Sway0'); s.move(b, 3.4, None, rz=[0, 5, 0, -5]); turned(s, [(.03, -.12), (.10, -.07), (.13, .02), (.12, .06), (.09, .03), (0, -.02)], 'straw', n_, n=10, bone=b); [s.tube([n_ + [q * .11, .03, 0], n_ + [q * .20, .22, -.12]], .010, 'straw', n=4, bone=b) for q in (-1, 1)]; s.tube([n_ + [-.20, .22, -.12], n_ + [.20, .22, -.12]], .012, 'rd', n=4, bone=b); s.tube([(0, .02, .06), n_ + [0, .22, -.12], n_ + [0, .5, -.16]], .014, 'rd', n=4, bone='Sway0'); ball(s, n_ + [0, .045, 0], (.055, .055, .065), 'cloth2', n=8, k=5, bone=b); ball(s, n_ + [0, .115, .035], .042, 'cloth2', n=8, k=5, bone=b); s.tube([n_ + [0, .115, .07], n_ + [0, .110, .105]], [(0, .012), (1, .002)], 'beak', n=4, bone=b); [ball(s, n_ + [q * .022, .13, .067], .009, 'ink', n=4, k=3, bone=b) for q in (-1, 1)]; s.fx('notes', tuple(n_ + [0, .2, .05]), n=1, size=.08)
    else:
        m = np.array([0, .74, .10]); b = s.joint('Orb', m, 'Sway1'); s.move(b, 5.0, None, y=[0, .02, 0, -.02]); s.tube([(0, .02, .04), (.02, .5, .08), m], [.014, .012, .010], 'rd', n=4, bone='Sway1'); ball(s, m, .13, 'glow', n=11, k=7, bone=b); [blade(s, m - [0, .11, 0], m + [math.cos(a) * .13, -.02, math.sin(a) * .13], .08, 'rd', .2, b, 3) for a in np.linspace(0, TAU, 6)[:-1]]; lit(s, tuple(m), 1.4, b, .42)
    s.fx('fireflies', (0, 1.0, .1), n=3, spread=.5, rise=.5)


@prop('Hall', n=2)
def RootKnot(s, i):
    """Roots of the great tree come up for air, 2.6 m of them: 0 knotted round a lantern nobody's come back for, 1 with a row of somebody's front doors."""
    TREE.on(s); r = np.random.default_rng(i + 1); s.paint('rt', 'oak', C('#8a6040'), grain='x'); P = []
    for k in range(5 + i):
        a = TAU * k / (5 + i) + .4 * math.sin(k * 3 + i); L = 1.15 + .25 * math.sin(k * 2.0 + i); d, e = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)]); Q = bend([(0, .16, 0), d * .34 * L + [0, .34 + .10 * (k % 2), 0], d * .72 * L + e * .16 * (-1) ** k + [0, .10, 0], d * 1.02 * L + e * .06 + [0, .20 * (k % 2) + .02, 0], d * 1.26 * L - e * .10 * (-1) ** k + [0, -.03, 0]], 10); s.tube(Q, [(0, .17), (.5, .11), (1, .02)], 'rt', n=7, crease=80); P.append(Q)
    ball(s, (0, .22, 0), (.26, .20, .24), 'rt', n=10, k=6); [ball(s, np.array(P[k][m]) + [0, .06, 0], (.13, .05, .11), 'leafy', n=7, k=4) for k, m in ((0, 3), (2, 6), (3, 3))]
    if i == 0:
        c = np.array([.05, .36, .02]); s.tube([c, c + [0, .06, 0]], [.11, .10], 'gold', n=8); b = s.joint('Lamp', c + [0, .2, 0]); s.move(b, 3.0, None, big=[1, 1.05, 1, .97]); ball(s, c + [0, .19, 0], (.085, .125, .085), 'glow', n=9, k=5, bone=b); [s.tube([c + [math.cos(a) * .095, .05, math.sin(a) * .095], c + [math.cos(a) * .095, .32, math.sin(a) * .095]], .010, 'gold', n=4) for a in np.linspace(.4, TAU + .4, 5)[:-1]]; turned(s, [(.115, .31), (.05, .40), (.015, .43)], 'gold', c, n=8, cap0=True); lit(s, tuple(c + [0, .2, 0]), 1.6, None, .45); s.fx('moths', tuple(c + [0, .3, 0]), n=2, spread=.25, rise=.2); s.tube(bend([c + [-.13, -.04, .04], c + [-.02, .10, .14], c + [.13, .06, .05], c + [.10, .16, -.10], c + [-.10, .14, -.08]], 8), [(0, .040), (1, .010)], 'rt', n=5)
    else:
        for k, (x, z, y, m, w) in enumerate(((.0, .24, .02, 'cloth', .11), (.34, .22, .0, 'accent', .085), (-.33, .20, .0, 'cloth2', .085))):
            ball(s, (x, y + .16, z - .06), (w * 1.7, .24, .16), 'rt', n=9, k=5); O = [(-w, 0), (w, 0)] + [(math.cos(a) * w, w * 1.6 + math.sin(a) * w) for a in np.linspace(0, math.pi, 6)]; layers(s, [(p * 1.22, q * 1.10) for p, q in O], [(0, -.06), (0, .045)], 'woodx', (x, y, z + .07)); layers(s, O, [(0, .046), (0, .052)], 'glow', (x, y, z + .07)); d = s.joint('Door%d' % k, (x - w * .9, y + .1, z + .13)); s.move(d, 7.0 + k, 2.4, 1.7 * k, ry=[0, -54, -60, -52, 0]); layers(s, O, [(0, .054), (.004, .074)], m, (x, y, z + .07), bone=d); ball(s, (x + w * .6, y + w * 1.2, z + .152), .010, 'gold', n=5, k=3, bone=d)
        s.tube([(.10, .36, .06), (.12, .50, .05)], [.034, .028], 'rock', n=6); s.fx('smoke', (.12, .54, .05), n=2, size=.07, rise=.4, alpha=.4); s.fx('fireflies', (0, .5, .3), n=3, spread=.5, rise=.2)


@prop('Hall', ground=None, fix='ceiling')
def TapSign(s):
    """The Crystal Tap's sign, 2.8 wide, hung from y 0: a tankard of crystals, brimming, and a moth who comes for them. Facing both ways."""
    INN.on(s); s.paint('cr', 'gem', C('#7ad0ff'), glow=.7); s.paint('bd', 'velvet', C('#8a3a8a')); j = s.joint('Board', (0, -.03, 0)); s.move(j, 5.0, None, rx=[0, 3.5, 0, -3.5]); [(s.ringtube((q * .8, -.045, 0), .045, .014, 'iron', n=9, k=4), s.tube([(q * .8, -.05, 0), (q * .8, -.68, 0)], .022, 'iron', n=5, bone=j)) for q in (-1, 1)]; O = [(-1.40, -1.0), (-1.05, -1.75), (0, -2.05), (1.05, -1.75), (1.40, -1.0), (1.30, -.52), (.62, -.66), (0, -.50), (-.62, -.66), (-1.30, -.52)]; layers(s, O, [(.03, -.085), (0, -.05), (0, .05), (.03, .085)], 'woodx', bone=j); [layers(s, [(x * .88, -1.22 + (y + 1.22) * .84) for x, y in O], [(0, 0), (0, .016)], 'bd', (0, 0, g * .080), (0, 0 if g > 0 else 180, 0), bone=j) for g in (-1, 1)]; [ball(s, (q * 1.28, -.55, 0), .075, 'gold', n=8, k=5, bone=j) for q in (-1, 1)]
    turned(s, [(.36, -1.74), (.40, -1.69), (.35, -1.10), (.40, -1.05), (.40, -.98), (.33, -.98), (.32, -1.06), (0, -1.06)], 'gold', n=14, bone=j); s.ringtube((.46, -1.38, 0), .21, .052, 'gold', n=12, k=5, bone=j); [s.ringtube((0, y, 0), r_, .020, 'woodt', n=14, k=4, rot=(90, 0, 0), bone=j) for y, r_ in ((-1.56, .392), (-1.22, .362))]; layers(s, sized(star(1, .45), .13), [(0, .34), (.008, .40)], 'cr', (0, -1.40, 0), bone=j); layers(s, sized(star(1, .45), .13), [(0, -.40), (.0, -.34)], 'cr', (0, -1.40, 0), bone=j)
    for k, (x, z, h, q, r_) in enumerate(((-.17, .05, .50, .10, 14), (.04, .10, .66, .12, 0), (.21, -.02, .48, .10, -17), (-.05, -.13, .56, .11, 6), (.12, -.16, .38, .08, -10))):
        with s.at((x, -1.06, z), (0, 0, r_), bone=j):
            s.rings([s.ring((0, y, 0), w, w, 6) for y, w in ((-.02, q * .7), (h * .62, q), (h, .01))], 'cr', crease=16)
    m = s.joint('Moth', (.04, -.41, .10), 'Board'); s.paint('mw', 'velvet', C('#ffe8b0')); s.move(m, 6.0, None, ry=[0, 30, 0, -30]); s.tube([(.04, -.43, .10), (.04, -.36, .10), (.04, -.33, .12)], [.014, .024, .018], 'mw', n=5, bone=m)
    for q in (-1, 1):
        w = s.joint('Wing%d' % (q > 0), (.04, -.36, .10), 'Moth'); s.move(w, 1.1, None, rz=[0, 40 * q, 10 * q, 0]); layers(s, [(0, 0), (.16, .06), (.20, -.04), (.10, -.12)] if q > 0 else [(0, 0), (-.10, -.12), (-.20, -.04), (-.16, .06)], [(0, -.004), (0, .004)], 'mw', (.04, -.36, .10), (-90, 0, 0), bone=w)
    s.fx('sparkle', (0, -.6, 0), n=5, spread=.35, rise=.3, size=.14, colour='#c8f0ff'); s.fx('halo', (0, -.9, 0), 'Board', size=2.0, alpha=.35, colour='#8ad8ff')


@prop('Hall', solid=.8)
def KegDen(s):
    """Two kegs in a cradle, 2.2 high, taps to +z: a dormouse has the top one, and the tap of the bottom one drips into her cup."""
    INN.on(s); s.paint('stv', 'oak', C('#a8683a'), grain='z', planks=9); s.paint('end', 'oak', C('#d89a5a'), grain='y', planks=7); s.paint('dm', 'velvet', C('#d8a070')); s.paint('dmb', 'velvet', C('#fff0dc'))
    for j, y in enumerate((.56, 1.50)):
        with s.at((0, y, 0), (90, 0, 6 * j)):
            turned(s, [(.36, -.46), (.42, -.40), (.48, -.18), (.48, .18), (.42, .40), (.36, .46), (.33, .46), (.32, .41), (0, .41)], 'stv', n=14, crease=34, cap0=True); turned(s, [(.325, .412), (0, .416)], 'end', n=12); [s.ringtube((0, z, 0), w, .022, 'iron', n=14, k=4, rot=(90, 0, 0)) for z, w in ((-.34, .445), (-.12, .485), (.12, .485), (.34, .445))]
        if j == 0:
            s.tube([(0, y - .20, .38), (0, y - .20, .56), (0, y - .27, .58)], .028, 'gold', n=6); t = s.joint('Tap', (0, y - .16, .50)); s.move(t, 5.0, .8, ry=[0, 40, 40, 0]); s.tube([(0, y - .20, .50), (0, y - .10, .50)], .014, 'gold', n=5, bone=t); s.tube([(-.07, y - .10, .50), (.07, y - .10, .50)], .016, 'gold', n=5, bone=t)
    [s.tube(bend([(-.56, .34, z), (-.36, .13, z), (0, .07, z), (.36, .13, z), (.56, .34, z)], 7), .055, 'woodx', n=6) for z in (-.28, .28)]; [block(s, (q * .34, .035, 0), (.12, .07, .86), 'darkz', .01) for q in (-1, 1)]; [s.tube([(q * .44, .92, z), (q * .30, 1.12, z)], .050, 'woodx', n=5) for q in (-1, 1) for z in (-.24, .24)]; [s.tube([(q * .50, .30, z), (q * .47, 1.05, z)], .035, 'woody', n=5) for q in (-1, 1) for z in (-.28, .28)]
    c = np.array([.0, 0, .60]); turned(s, [(.075, .0), (.09, .13), (.075, .13), (.065, .02), (0, .02)], 'pot', c, n=10); s.fx('drips', (0, .27, .585), n=1, spread=.01, rise=.16); layers(s, sized(oval(1, 1, 12), .16), [(0, 0), (0, .006)], 'night', (0, 1.52, .414)); s.ringtube((0, 1.52, .424), .165, .026, 'gold', n=13, k=4); m = s.joint('Mouse', (0, 1.44, .36)); s.look(m, 5, 40, 14); s.move(m, 6.0, None, z=[0, .05, .05, 0, -.03, 0]); ball(s, (0, 1.48, .36), (.12, .11, .12), 'dm', n=9, k=6, bone=m); ball(s, (0, 1.535, .465), (.095, .085, .09), 'dm', n=10, k=6, bone=m); ball(s, (0, 1.515, .535), (.045, .035, .035), 'dmb', n=7, k=4, bone=m); ball(s, (0, 1.525, .570), .012, 'nose', n=5, k=3, bone=m); [(ball(s, (q * .075, 1.605, .455), (.042, .045, .016), 'dm', n=7, k=4, bone=m), ball(s, (q * .038, 1.555, .540), .013, 'ink', n=5, k=3, bone=m), ball(s, (q * .062, 1.405, .438), (.032, .030, .034), 'dmb', n=6, k=4, bone=m)) for q in (-1, 1)]; [ball(s, (x, 1.985, z), (w, .10, w), 'cloth', n=8, k=4) for x, z, w in ((0, -.05, .16),)]; s.fx('hearts', (0, 1.75, .5), n=1, near=2.0); s.fx('bubbles', (0, .16, .6), n=2, spread=.04, rise=.2)


@prop('Hall', solid=.8, dens=30)
def FrogBellows(s):
    """The forge's bellows, 2 m high: a bullfrog in leather, who breathes in slowly and out down a brass pipe into the coals at +z. He's been here longer than the fire."""
    FORGE.on(s); s.paint('hide', 'leather', C('#a8582c')); s.paint('belly', 'leather', C('#e8a868')); s.paint('rib', 'oak', C('#7a4a2a'), grain='x'); s.paint('em', 'glow', C('#ff9a30'), hot=C('#fff0a0')); s.paint('ston', 'stone', C('#8a7a88'), crack=4.)
    turned(s, [(1.02, 0), (1.06, .06), (.96, .16), (.90, .20), (0, .20)], 'ston', (0, 0, -.25), n=14, crease=26); b = s.joint('Body', (0, .20, -.35)); s.move(b, 5.0, None, tall=[1, 1.08, 1.13, 1.04, .96, .98]); ball(s, (0, .92, -.38), (.82, .78, .80), 'hide', n=16, k=9, bone=b); ball(s, (0, 1.42, .06), (.66, .40, .54), 'hide', n=14, k=8, bone=b)
    g = s.joint('Throat', (0, 1.06, .22), 'Body'); s.move(g, 5.0, None, big=[.92, 1.10, 1.20, 1.02, .84, .86]); ball(s, (0, .98, .30), (.60, .46, .48), 'belly', n=14, k=8, bone=g); [s.ringtube((0, .98, .30 + z), w, .024, 'gold', n=16, k=4, rot=(8, 0, 0), bone=g) for z, w in ((.14, .56), (.28, .46))]
    s.tube([(-.42, 1.31, .42), (-.16, 1.25, .60), (.16, 1.25, .60), (.42, 1.31, .42)], .035, 'night', n=5, bone=b); s.tube(bend([(0, 1.24, .52), (0, 1.16, .84), (0, .78, 1.06), (0, .42, 1.24)], 7), [(0, .13), (.5, .085), (1, .060)], 'gold', n=9, crease=80, bone=b); [s.ringtube((0, y, z), w, .024, 'copper', n=10, k=4, rot=(r_, 0, 0), bone=b) for y, z, w, r_ in ((1.20, .72, .115, 12), (.80, 1.05, .095, 56))]
    for q in (-1, 1):
        ball(s, (q * .36, 1.74, .16), (.22, .22, .21), 'hide', n=11, k=7, bone=b); ball(s, (q * .37, 1.76, .29), (.155, .15, .11), 'em', n=10, k=6, bone=b); l = s.joint('Lid%d' % (q > 0), (q * .36, 1.76, .22), 'Body'); s.move(l, 5.0, .6, .3 * (q > 0), rx=[0, 58, 0]); s.tube([(q * .29, 1.765, .400), (q * .45, 1.765, .400)], .024, 'ink', n=5, bone=b); ball(s, (q * .36, 1.85, .20), (.225, .14, .20), 'hide', n=10, k=5, bone=l)
        s.tube(bend([(q * .62, .92, -.30), (q * 1.02, .62, -.10), (q * .92, .26, .14)], 6), [(0, .34), (.6, .20), (1, .14)], 'hide', n=9, crease=80); s.tube(bend([(q * .52, 1.0, .20), (q * .70, .58, .46), (q * .54, .26, .60)], 6), [(0, .19), (.6, .125), (1, .10)], 'hide', n=8, crease=80); [s.tube([(q * .54, .24, .58), (q * .54 + d * .15, .215, .80 - .05 * abs(d))], [.060, .042], 'hide', n=6) for d in (-1, 0, 1)]; [s.tube([(q * .92, .24, .12), (q * .92 + d * .16, .215, .38 - .05 * abs(d))], [.075, .05], 'hide', n=6) for d in (-1, 0, 1)]
    for k, (y, w) in enumerate(((.62, .80), (.92, .845), (1.22, .76))):          # his hoops, that the leather's nailed to
        s.ringtube((0, y, -.38), w, .042, 'rib', n=18, k=5, rot=(90, 0, 0), bone=b); [ball(s, (math.cos(a) * w * 1.05, y, -.38 + math.sin(a) * w * 1.05), .034, 'gold', n=5, k=3, bone=b) for a in np.linspace(2.6, 6.8, 9)]
    h = s.joint('Handle', (0, 1.66, -.70), 'Body'); s.move(h, 5.0, None, rx=[0, -12, -18, -6, 6, 3]); s.tube([(0, 1.50, -.62), (0, 1.86, -.98), (0, 1.98, -1.36)], [.050, .042, .040], 'rib', n=6, bone=h); s.tube([(-.24, 1.98, -1.34), (.24, 1.98, -1.34)], .040, 'gold', n=6, bone=h); turned(s, [(.30, 0), (.34, .06), (.26, .16), (.22, .14)], 'ston', (0, 0, 1.34), n=10, crease=26, cap1=False); [ball(s, (math.cos(a) * .14, .13, 1.34 + math.sin(a) * .14), .085, 'em', n=6, k=4) for a in np.linspace(0, TAU, 6)[:-1]]; ball(s, (0, .15, 1.34), .10, 'em', n=6, k=4)
    s.fx('sparks', (0, .24, 1.34), n=8, spread=.22, rise=1.1); s.fx('flame', (0, .30, 1.34), n=1, size=.55); s.fx('halo', (0, .5, 1.3), size=1.9, alpha=.42, colour='#ff9a40'); s.fx('smoke', (0, 1.0, 1.34), n=3, size=.18, rise=.9, alpha=.3)


@prop('Hall', n=2, ground=None, loose=True)
def RideCarpet(s, i):
    """A carpet to sit on, 2 x 2.8 m at y 0, that would be off if it weren't tied to a weight on the floor (0: 1.5 m down, 1: .5): cushions at the back of it, a lamp at the front, everything rippling."""
    (FAIR, SKY)[i].on(s); H = (1.5, .5)[i]; w, l = .96, 1.36; K = (('#2a7a72', '#3a9a92', '#ffd070', '#e8604c'), ('#5a3ab0', '#7a5ad8', '#ffd070', '#ff9ae0'))[i]; b = s.joint('Carpet', (0, 0, 0)); s.move(b, 3.6, None, y=[0, .020, 0, -.020], rz=[0, 1.4, 0, -1.4]); names = ['B1', 'Carpet', 'Carpet', 'F1', 'F2']; marks = (-1.36, -.82, .52, .92, 1.36)
    for n, z, up, k, by in (('F1', .60, 'Carpet', 0, 10), ('F2', 1.02, 'F1', .35, 16), ('B1', -.92, 'Carpet', .75, 12)):
        j = s.joint(n, (0, 0, z), up); s.move(j, 1.8, None, k, rx=[0, by, 0, -by])
    s.paint('pile', 'velvet', C('#ffffff')); s.sheet(lambda u, v: ((u - .5) * 2 * w, .16 * max(0, (.5 - v) * 2 - .62) ** 1.5 * 4, (.5 - v) * 2 * l), 6, 14, .030, 'pile', edge='trim', bone=along(names, marks))

    def fn(x, z, T):
        d = np.minimum(w - np.abs(x), l - np.abs(z)); k = ((np.floor(x / .24) + np.floor(z / .24)) % 2) == 0; r = np.abs(x) + np.abs(z) * .75; m = np.where((np.floor(r / .17) % 2 == 0)[:, None], C(K[0]), C(K[1])); m = np.where((np.abs(r - .50) < .05)[:, None], C(K[2]), m); m = np.where((r < .20)[:, None], C(K[3]), m); m = np.where((d < .22)[:, None], np.where(k[:, None], C(K[3]), C(K[0])), m); m = np.where((d < .05)[:, None] | (np.abs(d - .22) < .022)[:, None], C(K[2]), m); return m, wool(x, z)
    painted(s, 'pile', fn); [tassel(s, (q * (w - .03), 0, -l * .985), .18, 'trim', 'TasB%d' % (q > 0), 'B1') for q in (-1, 1)]; [s.tube([(x, 0, -(l - .01)), (x + .01, -.03, -(l + .09))], [.016, .009], 'trim', n=4, bone='B1') for x in np.linspace(-w + .14, w - .14, 11)]
    with s.at((0, .012, 0), bone='Carpet'):
        for k, (x, z, a, m) in enumerate(((-.44, -.42, 12, 'cloth'), (.42, -.46, -14, 'accent'), (0, .10, 4, 'cloth2'))):
            with s.at((x, .085, z), (0, a, 0)):
                pillow(s, (0, 0, 0), (.64, .18, .58), m, pipe='trim')
    p = np.array([.70, .02, .40]); s.tube([p, p + [0, .62, 0], p + [-.04, .78, 0], p + [-.20, .80, 0]], .022, 'gold', n=5, bone='Carpet'); ball(s, p, (.09, .035, .09), 'gold', n=8, k=4, bone='Carpet'); L_ = s.joint('Lamp', p + [-.20, .80, 0], 'Carpet'); s.move(L_, 2.6, None, rz=[0, 9, 0, -9]); s.tube([p + [-.20, .80, 0], p + [-.20, .68, 0]], .008, 'gold', n=3, bone=L_); turned(s, [(.02, .70), (.085, .64), (.02, .62)][::-1], 'gold', p + [-.20, 0, 0], n=8, bone=L_); ball(s, p + [-.20, .555, 0], (.075, .085, .075), 'glow', n=9, k=5, bone=L_); lit(s, tuple(p + [-.20, .55, 0]), 1.6, L_, .42)
    a = np.array([-.80, 0, .30]); c = np.array([-1.02, -H, .46]); s.ringtube(a + [-.02, .03, 0], .055, .014, 'gold', n=9, k=4, bone='Carpet'); s.tube(bend([a + [-.03, .0, 0], (a + c) / 2 + [-.10, -.10 * H, .05], c + [0, .30 * min(1, H), 0], c + [0, .10, 0]], 9), .016, 'rope', n=4, bone='Carpet'); turned(s, [(.17, 0), (.19, .03), (.17, .13), (.11, .17), (0, .18)], 'iron', c, n=10); layers(s, sized(star(1, .5), .09), [(0, -.01), (.004, .012)], 'gold', c + [0, .085, .176], (-8, 0, 0)); s.fx('glints', (0, -.05, -1.2), 'B1', n=5, spread=.8, rise=-.3, colour=K[2]); s.fx('ring', (0, -H + .03, 0), n=2, size=1.8, life=3.0, alpha=.22)


@prop('Hall', solid=.8, dens=36)
def ToastFire(s):
    """A camp fire in a ring of stones, 1.9 m across (the fire at its middle), and three hedgehogs with something on sticks. It's nearly done. It's been nearly done for some time."""
    FERN.on(s); s.paint('stn', 'stone', C('#a89aa8'), crack=5.); s.paint('hog', 'velvet', C('#8a5a3a')); s.paint('hogf', 'velvet', C('#ffe0b8')); s.paint('em', 'glow', C('#ff9a30'), hot=C('#fff0a0')); s.paint('mm', 'velvet', C('#fff8f0')); s.paint('mmt', 'velvet', C('#e8a860')); s.paint('char', 'oak', C('#4a3230')); turned(s, [(.62, 0), (.56, .05), (0, .06)], 'soil', n=14)
    [boulder(s, (math.cos(a) * .60, .07, math.sin(a) * .60), (.125 + .02 * (k % 3), .10 + .015 * (k % 2), .11), 'stn', seed=k, n=8, k=5) for k, a in enumerate(np.linspace(0, TAU, 13)[:-1])]; [s.tube([(math.cos(a) * .36, .05, math.sin(a) * .36), (math.cos(a) * -.05, .42, math.sin(a) * -.05)], [.055, .040], 'char', n=6) for a in np.linspace(.2, TAU + .2, 7)[:-1]]; [ball(s, (math.cos(a) * .15, .08, math.sin(a) * .15), .07, 'em', n=6, k=4) for a in np.linspace(0, TAU, 6)[:-1]]
    s.fx('flame', (0, .34, 0), n=2, size=.62, spread=.08); s.fx('sparks', (0, .5, 0), n=7, spread=.18, rise=1.2); s.fx('halo', (0, .45, 0), size=2.8, alpha=.45, colour='#ffa040'); s.fx('smoke', (0, .9, 0), n=3, size=.18, rise=1.1, alpha=.28)
    for k, a in enumerate((.5, 2.4, 4.6)):
        d = np.array([math.cos(a), 0, math.sin(a)]); y = 270 - math.degrees(a)
        with s.at(d * .92, (0, y, 0)):
            j = s.joint('Hog%d' % k, (0, 0, 0)); s.look(j, 3, 30, 8); s.move(j, 4.0 + .6 * k, None, k, tall=[1, 1.05, 1, .98]); ball(s, (0, .15, -.03), (.145, .145, .14), 'hog', n=10, k=6, bone=j); ball(s, (0, .125, .05), (.105, .110, .09), 'hogf', n=9, k=5, bone=j); ball(s, (0, .285, .04), (.088, .080, .088), 'hogf', n=9, k=6, bone=j); s.tube([(0, .275, .10), (0, .265, .165)], [(0, .040), (1, .014)], 'hogf', n=6, bone=j); ball(s, (0, .268, .170), .016, 'nose', n=5, k=3, bone=j); [ball(s, (q * .036, .305, .112), .012, 'ink', n=5, k=3, bone=j) for q in (-1, 1)]; [ball(s, (q * .070, .345, .03), (.026, .028, .012), 'hog', n=6, k=4, bone=j) for q in (-1, 1)]
            for m in range(16):                          # prickles
                u, v = m * 2.4, .25 + .70 * (m / 16); n_ = np.array([math.sin(u) * math.sqrt(1 - v * v), v * .9 - .15, -abs(math.cos(u)) * math.sqrt(1 - v * v)]); o = np.array([0, .19, -.03]) + n_ * [.135, .17, .125]; s.tube([o, o + n_ / np.linalg.norm(n_) * .07], [(0, .024), (1, .002)], 'hog', n=3, bone=j)
            t = s.joint('Stick%d' % k, (.09, .16, .10), 'Hog%d' % k); s.move(t, 5.0 + k, 2.4, k, rx=[0, -5, 3, 0], rz=[0, 0, 0, 0]); s.tube([(.10, .12, .02), (.10, .165, .13)], [.032, .024], 'hogf', n=5, bone=t); s.tube([(.10, .14, .06), (.03, .42, .62)], .008, 'woody', n=4, bone=t); s.tube([(.040, .385, .555), (.028, .43, .635)], .036, 'mm' if k else 'mmt', n=7, bone=t)
    c = np.array([.98, 0, -.50]); turned(s, [(.10, 0), (.115, .14), (.10, .14), (.09, .02), (0, .02)], 'cloth', c, n=10); [ball(s, c + [x, .14, z], .036, 'mm', n=6, k=4) for x, z in ((-.03, .02), (.04, -.01), (0, -.05), (.01, .05))]
