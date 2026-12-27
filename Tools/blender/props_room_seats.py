"""The seats that stand about in rooms all over the three worlds (families Room and Starfall): made to look as if you'd be glad to sink into them. What's
buttoned is buttoned down: the buttons are cloth, at the bottom of their dimples. Slot Paint is the upholstery."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop
from props_dorm_seats import quilt, roll
from props_starfall3 import candle as old_candle

R = 'Room'
SOFT = dict(thrift=.8, hewn=0.0)         # (rounder than the rest of their families, but there are hundreds of them about)
FINE_ = dict(thrift=.35, hewn=0.0)       # (and there's only the one of these)


def stuffed(s, wood='#7a4a2c', dark='#4c2c1c', trim='#e8c060'):
    """This lot's paints: the cloth is whatever colour it's asked for in."""
    Wear(wood=wood, dark=dark, trim=trim).on(s); c = C(.96, .96, .96)
    for n, k in (('cloth', 1.0), ('plush', .90), ('deep', .62), ('cloth2', .98)):
        s.paint(n, 'velvet', c * k, slot='Paint')
    return s


def tufted(s, w, h, mat, nx, ny, puff=.05, c=(0, 0, 0), rot=(0, 0, 0), top=None, bow=0.0):
    """Padding buttoned down, w by h from its foot at c, facing +z: a plump diamond is four faces, its folds run from button to button, and the buttons are painted in the bottom of them."""
    n = 'tufted%d' % len(s.paints); P, low = [], []
    for r in range(ny + 1):
        v = r / ny
        for q in range(2 * nx + 1):
            u = q / nx / 2; x = (u - .5) * w; rim = q in (0, 2 * nx) or r in (0, ny); down = (q + r) % 2 == 0; z = 0.0 if rim else puff * (.10 if down else 1.0); P.append((x, v * (h + (top(x) if top else 0)), z + bow * (2 * u - 1) ** 2)); down and not rim and low.append(len(P) - 1)
    F = []; W = 2 * nx + 1
    for r in range(ny):
        for q in range(2 * nx):
            a, b, d, e = r * W + q, r * W + q + 1, (r + 1) * W + q + 1, (r + 1) * W + q; F += [(a, b, d), (a, d, e)] if (q + r) % 2 == 0 else [(a, b, e), (b, d, e)]
    with s.at(c, rot):
        M = s._m[-1]; at = np.array(P)[low] @ M[:3, :3].T + M[:3, 3]; s.paints[n] = {**s.paints[mat], 'tufts': [(*p, .085) for p in at]}
        if mat in s.slots:
            s.slots[n] = s.slots[mat]
        k = len(s.f); s.mesh(np.array(P), F, n, orient=False, crease=80); s.floose[k:] = [False] * (len(s.f) - k)            # (it's the right way out already)


def plump(s, c, size, mat, rot=(0, 0, 0), n=14, power=3.6, pipe=None, dip=False):
    """A cushion in as few faces as will look soft: (wide, thick, deep). dip: drawn in to a button at its middle."""
    w, t, d = size; ring = lambda r, y: [(math.sin(TAU * j / n) * r * k * w / 2, y * t / 2, -math.cos(TAU * j / n) * r * k * d / 2) for j in range(n) for k in ((abs(math.sin(TAU * j / n)) ** power + abs(math.cos(TAU * j / n)) ** power) ** (-1 / power),)]
    with s.at(c, rot):
        s.rings([ring(.86, -.72), ring(1.0, -.10), ring(.97, .34), ring(.76, .84), ring(.40, 1.0)] + ([ring(.09, .74)] if dip else []), mat, cap0=True, cap1=True, crease=80)
        if pipe:
            e = ring(1.004, .10); s.tube(e + e[:1], .009 + .008 * min(w, d) * .5, pipe, n=3, cap0=False, cap1=False, crease=80)


def scroll(s, q, x, y, z0, z1, r, mat, trim):
    """The arm of a sofa along z, its front end rolled up like paper."""
    s.tube([(x, y, z0), (x, y + .006, (z0 + z1) / 2), (x, y, z1)], r, mat, n=10, crease=80); s.blob((x, y, z1), (r, r, .014), mat, n=10, k=3); e = [(x + q * math.cos(t) * r * .80 * (1 - t / 8.4), y + math.sin(t) * r * .80 * (1 - t / 8.4), z1 + .012) for t in np.linspace(0, 6.8, 11)]; s.tube(e, .0065, trim, n=3, crease=80)


def paws(s, w, d, h, mat='darkt', foot='gold'):
    for q in (-1, 1):
        for g in (-1, 1): s.tube([(q * w / 2, h, g * d / 2), (q * (w / 2 + .030), h * .55, g * (d / 2 + .030)), (q * (w / 2 + .012), .02, g * (d / 2 + .030))], [.036, .032, .020], mat, n=6, crease=60); s.blob((q * (w / 2 + .014), .022, g * (d / 2 + .038)), (.032, .022, .036), foot, n=7, k=4)


@prop(R, 128, **SOFT)
def ArmChair(s):
    """A wing chair, deep-buttoned, with a cushion that's been sat in: .95 wide, seat at .48, 1.30 tall."""
    stuffed(s); W = .60; x = .37; s.rings([s.ring((0, y, .01), .43 * q, .40 * q, 16, power=5) for y, q in ((.13, .95), (.18, 1.0), (.33, .98))], 'plush', crease=60); paws(s, .70, .62, .16); plump(s, (0, .395, .07), (W + .04, .19, .66), 'cloth', pipe='pipe')
    O = loop([(-.38, .28), (.38, .28), (.43, .76), (.43, 1.08), (.32, 1.24), (0, 1.30), (-.32, 1.24), (-.43, 1.08), (-.43, .76)], 2); board(s, O, .15, 'plush', (0, 0, -.33), (-6, 0, 0), .035, crease=70); tufted(s, W + .04, .72, 'cloth', 3, 5, .060, (0, .47, -.262), (-6.5, 0, 0), top=lambda q: -.10 * (q / .3) ** 2)
    with s.at((0, 0, -.33), (-6, 0, 0)): s.tube([(a, b, .070) for a, b in O if b > .84], .014, 'pipe', n=4, crease=80)
    for q in (-1, 1):                                                   # its wings, curling round from the back onto the arms
        board(s, loop([(-.34, .28), (.30, .28), (.345, .52), (.30, .66), (.02, .68), (-.12, .86), (-.17, 1.06), (-.28, 1.20), (-.42, 1.20)], 2), .105, 'plush', (q * x, 0, .02), (0, -90, 0), .032, crease=70); scroll(s, q, q * (x + .01), .655, -.10, .335, .064, 'cloth', 'pipe')


@prop(R, 128, **SOFT)
def Couch(s):
    """A settee for two with a camel's back and rolled arms: 1.62 wide, seat at .48, 1.12 tall."""
    stuffed(s); w = 1.24; x = .70; s.rings([s.ring((0, y, .01), (x + .07) * q, .40 * q, 18, power=6) for y, q in ((.13, .97), (.18, 1.0), (.33, .98))], 'plush', crease=60); paws(s, 1.36, .62, .16); [plump(s, (q * w / 4, .395, .06), (w / 2 - .006, .19, .66), 'cloth', power=4.4, pipe='pipe') for q in (-1, 1)]
    hump = lambda a: .10 * math.cos(a / .62 * math.pi * .5) ** 2 - .05 * (a / .62) ** 2; T = [(a, 1.02 + hump(a)) for a in np.linspace(.70, -.70, 9)]
    with s.at((0, 0, -.33), (-6, 0, 0)): board(s, [(-.70, .28), (.70, .28)] + T, .15, 'plush', (0, 0, 0), (0, 0, 0), .035, crease=70); s.tube([(a, b + .004, .010) for a, b in T], .058, 'cloth', n=8, crease=80); s.tube([(a, b - .050, .074) for a, b in T[1:-1]], .010, 'pipe', n=3, crease=80)
    tufted(s, w + .06, .50, 'cloth', 6, 4, .060, (0, .47, -.262), (-6.5, 0, 0), top=hump)
    for q in (-1, 1): block(s, (q * x, .42, .0), (.12, .44, .74), 'plush', .030, crease=60); scroll(s, q, q * (x + .005), .655, -.36, .375, .085, 'cloth', 'pipe')
    s.paint('scatter', 'velvet', C('#f0b84a')); [plump(s, (q * .47, .60, -.10), (.36, .13, .36), 'scatter', (66, q * -14, q * 9), n=10) for q in (-1, 1)]


@prop(R, 128, **SOFT)
def TubChair(s):
    """A tub to sink into: one roll of padding all the way round, fluted inside; .84 across, seat at .50."""
    stuffed(s); A = np.linspace(math.radians(-128), math.radians(128), 17); H = lambda a: .66 + .20 * math.cos(a / 2) ** 3; P = lambda a, r, y: (math.sin(a) * r, y, -math.cos(a) * r * .96); fl = lambda k: .022 * (k % 2)
    s.rings([[P(a, .345, .14), P(a, .400, .20), P(a, .405, H(a) - .05), P(a, .30, H(a) - .06), P(a, .285 - fl(k), .60), P(a, .275 - fl(k), .34), P(a, .275, .14)] for k, a in enumerate(A)], 'cloth', crease=80); s.tube([P(a, .352, H(a) - .035) for a in A], .072, 'cloth', n=8, crease=80); [s.blob(P(a, .352, H(a) - .035), .0725, 'cloth', n=8, k=5) for a in (A[0], A[-1])]
    s.rings([s.ring((0, y, .02), q, q, 16) for y, q in ((.13, .33), (.17, .355), (.36, .345))], 'plush', crease=60); plump(s, (0, .420, .045), (.60, .17, .62), 'cloth', power=2.3, pipe='pipe', dip=True); [s.tube([(math.sin(a) * .27, .15, math.cos(a) * .27), (math.sin(a) * .28, .07, math.cos(a) * .28), (math.sin(a) * .28, 0, math.cos(a) * .28)], [.034, .024, .026], 'darkt', n=6) for a in (.72, 2.42, 3.86, 5.56)]


@prop(R, 128, **SOFT)
def SeatBench(s):
    """A bench with a long soft cushion on lyre legs, drawn in at nine buttons: 1.1 m long, seat at .56."""
    stuffed(s); block(s, (0, .435, 0), (1.10, .06, .42), 'darkx', .012); s.rings([s.ring((0, y, 0), .55 * q, .21 * q, 16, power=6) for y, q in ((.455, .97), (.475, 1.0), (.512, .99))], 'plush', crease=60); s.paints['pad'] = {**s.paints['cloth'], 'tufts': [(x, .572, z, .070) for z in (-.075, .075) for x in (np.arange(5) * .20 - .40 if z < 0 else np.arange(4) * .20 - .30)]}; s.slots.update(pad=s.slots['cloth']) if 'cloth' in s.slots else None; plump(s, (0, .524, 0), (1.06, .10, .41), 'pad', n=20, power=5.0)
    e = [(math.copysign(abs(math.cos(a)) ** (1 / 3), math.cos(a)) * .55, .503, math.copysign(abs(math.sin(a)) ** (1 / 3), math.sin(a)) * .21) for a in np.linspace(0, TAU, 21)]; s.tube(e, .012, 'pipe', n=4, cap0=False, cap1=False, crease=80)
    for q in (-1, 1):
        for z in (-1, 1): s.tube(bend([(q * .42, .41, z * .03), (q * .42, .30, z * .155), (q * .42, .15, z * .075), (q * .42, .035, z * .175)], 7), [.026, .025, .024, .022, .022, .022, .024, .027], 'darkt', n=6, crease=70); s.blob((q * .42, .022, z * .178), (.034, .022, .036), 'gold', n=7, k=4)
        s.tube([(q * .42, .15, -.08), (q * .42, .15, .08)], .012, 'gold', n=5)
    s.tube([(-.42, .15, 0), (.42, .15, 0)], .016, 'darkt', n=6)


@prop(R, 128, **SOFT)
def SideChair(s):
    """A dining chair with a proper cushion: .56 wide, a heart in its splat, seat at .48."""
    stuffed(s); O = loop([(-.25, -.22), (.25, -.22), (.27, .20), (0, .25), (-.27, .20)], 1); board(s, O, .045, 'woodx', (0, .415, 0), (90, 0, 0), .010); plump(s, (0, .455, .005), (.52, .085, .48), 'cloth', power=3.0, pipe='pipe', n=12)
    for q in (-1, 1):
        s.tube([(q * .225, .41, .185), (q * .245, .28, .225), (q * .222, .10, .200), (q * .235, 0, .235)], [.030, .028, .021, .022], 'darkt', n=6, crease=70); s.tube([(q * .215, 0, -.27), (q * .215, .40, -.205), (q * .225, .74, -.235), (q * .205, 1.06, -.297)], [.021, .027, .024, .020], 'darkt', n=6, crease=70); s.blob((q * .204, 1.075, -.300), .029, 'darkt', n=7, k=5); s.tube([(q * .232, .22, .205), (q * .216, .22, -.235)], .012, 'darkt', n=4)
    board(s, loop([(-.235, 0), (.235, 0), (.21, .09), (.08, .125), (0, .105), (-.08, .125), (-.21, .09)], 1), .034, 'woodx', (0, .905, -.268), (-9, 0, 0), .007); block(s, (0, .56, -.222), (.44, .045, .030), 'woodx', .006, (-6, 0, 0)); board(s, loop([(-.055, 0), (.055, 0), (.10, .12), (.05, .36), (-.05, .36), (-.10, .12)], 1), .022, 'woody', (0, .565, -.226), (-6.5, 0, 0), .005)
    s.paint('heartc', 'velvet', C(.86, .86, .86), slot='Paint'); board(s, [HEART_[k] for k in range(len(HEART_))], .030, 'heartc', (0, .735, -.232), (-6.5, 0, 0), .004)


HEART_ = [(0, -.050), (.050, .008), (.044, .040), (.022, .046), (0, .028), (-.022, .046), (-.044, .040), (-.050, .008)]


@prop('Starfall', 160, **SOFT)
def Booth(s):
    """A curved seat round a table for five, padded all the way up its back, 3.4 wide, 1.9 deep, open to +z; the table laid in the middle. Sit at .5. Slots Paint, Glow."""
    stuffed(s); s.paint('glow', 'glow', C(1, 1, 1), hot=C(1, 1, 1), slot='Glow'); A = np.linspace(math.radians(-12), math.radians(192), 25); f = lambda r, a, y: (r * 1.12 * math.cos(a), y, -r * math.sin(a))
    s.rings([[f(1.03, a, 0), f(1.03, a, .36), f(1.52, a, .36), f(1.52, a, 0)] for a in A], 'darkx', crease=20); s.rings([[f(.99, a, .35), f(.965, a, .40), f(.975, a, .47), f(1.03, a, .505), f(1.16, a, .515), f(1.36, a, .505), f(1.36, a, .35)] for a in A], 'cloth', crease=60)
    flute = lambda k: .034 * (k % 2); s.rings([[f(1.40, a, .36), f(1.345 - flute(k), a, .52), f(1.355 - flute(k), a, .80), f(1.385, a, 1.00), f(1.50, a, 1.00), f(1.53, a, .36)] for k, a in enumerate(A)], 'cloth', crease=80); s.tube([f(1.445, a, 1.035) for a in A], .070, 'plush', n=13, crease=80); [s.blob(f(1.445, a, 1.035), .0705, 'plush', n=13, k=9) for a in (A[0], A[-1])]; s.tube([f(.978, a, .44) for a in A], .011, 'pipe', n=5, crease=80)
    turned(s, [(.30, 0), (.31, .02), (.12, .07), (.075, .16), (.085, .52), (.17, .66), (.30, .685)], 'darkt', n=20); turned(s, [(.60, .685), (.665, .70), (.675, .725), (.655, .745), (0, .745)], 'woodt', n=32); y = .745
    s.paint('chinac', 'glaze', C('#ff9a7a')); s.paint('chinat', 'glaze', C('#5ac0b0')); s.paint('teaq', 'plain', C(.62, .34, .14)); turned(s, [(.055, 0), (.06, .012), (.024, .025), (.020, .08), (.032, .10)], 'brass', at=(0, y, -.05), n=14); candle(s, (0, y + .098, -.05), .15, .020)
    for x, z, m in ((.30, .16, 'chinac'), (-.34, -.10, 'chinat')):
        with s.at((x, y, z), (0, 50 * x * 10, 0)): turned(s, [(.032, 0), (.074, .008), (.080, .014)], m, n=16); turned(s, [(.028, .012), (.044, .04), (.048, .078)], m, n=14, cap1='teaq'); cane(s, [(.044, .066, 0), (.076, .055, 0), (.040, .028, 0)], .007, m, 7, 6)
    with s.at((-.12, y, .30)): turned(s, [(.06, 0), (.125, .010), (.135, .020)], 'china', n=20); s.paint('bunq', 'plain', C('#d8924a'), brush=.5); s.paint('icingq', 'glaze', C('#fff0e0')); ball(s, (0, .050, 0), (.075, .045, .075), 'bunq', n=14, k=8); ball(s, (0, .076, 0), (.055, .026, .055), 'icingq', n=13, k=6); ball(s, (0, .105, 0), .014, 'red', n=8, k=5)


def tassel(s, p, way, mat='pipe', r=.020):
    """A short soft tassel lying on the floor from p, pointing 'way' (x, z)."""
    p = np.array(p, float); d = vec(way[0], 0, way[1]); d /= np.linalg.norm(d); y = p[1]; f = lambda t, h: p + d * t + [0, h - y, 0]
    s.tube([f(-.01, y), f(.03, y * .8), f(.05, r * 1.2)], r * .35, mat, n=3); s.blob(f(.062, r * 1.15), (r * .95, r * .95, r * .95), mat, n=6, k=4); s.tube([f(.070, r * 1.1), f(.150, r * .8)], [r * .62, r * 1.35], mat, n=6, flat=(1, .62), crease=60)


@prop('Starfall', 128, n=3, **SOFT)
def FloorCushion(s, i):
    """A cushion to flop on, a metre or so across: 0 round, gathered to a button, 1 square with tassels, 2 a heap of them. Slots Paint, Cloth."""
    stuffed(s); s.paint('other', 'velvet', C(.96, .96, .96), slot='Cloth'); s.paint('amberc', 'velvet', C('#e8a83a'))
    if i == 0:
        n = 20; k = lambda j: 1 - .020 * (j % 2 == 0); ring = lambda r, y, f=1.0: [(math.sin(TAU * j / n) * r, y * (1 + (k(j) - 1) * f), math.cos(TAU * j / n) * r) for j in range(n)]
        s.rings([ring(.46, .0, 0), ring(.555, .11, 0), ring(.535, .235, .3), ring(.42, .325), ring(.20, .325), ring(.05, .262, 0)], 'cloth', crease=70); s.blob((0, .264, 0), (.052, .016, .052), 'plush', n=8, k=4); s.tube([(math.sin(a) * .558, .140, math.cos(a) * .558) for a in np.linspace(0, TAU, 21)], .012, 'pipe', n=3, cap0=False, cap1=False, crease=80)
    elif i == 1:
        plump(s, (0, .15, 0), (1.0, .30, 1.0), 'other', (0, 12, 0), n=16, power=4.6, pipe='pipe', dip=True)
        for q in (-1, 1):
            for g in (-1, 1): a = math.radians(12); x, z = q * .475, g * .475; tassel(s, (x * math.cos(a) + z * math.sin(a), .13, -x * math.sin(a) + z * math.cos(a)), (q + g * .2, g - q * .2))
    else:
        for x, y, z, rx, ry, rz, m in ((0, .13, 0, 0, 10, 0, 'cloth'), (.74, .13, .20, 0, 50, 0, 'other'), (-.64, .13, .36, 0, -30, 0, 'amberc'), (.18, .13, .78, 0, 0, 0, 'other'), (.32, .36, .30, 5, 30, 4, 'cloth'), (-.32, .35, .12, -12, -20, 8, 'other'), (.04, .47, -.28, -46, 5, 0, 'cloth'), (.66, .44, -.10, -34, 40, 6, 'amberc')):
            plump(s, (x, y, z), (.84, .27, .84), m, (rx, ry, rz), n=12, power=4.0, pipe='pipe' if m == 'cloth' else None)


@prop('Starfall', 128, **SOFT)
def TheatreSeat(s):
    """A velvet love seat for the Lantern Theatre: 1.9 wide, padded all over, somewhere to put your cup in each arm, facing +z (seat .5). Slot Paint."""
    stuffed(s); x = .84; w = 1.52; hump = lambda a: .16 * math.cos(min(1, abs(a) / .92) * math.pi * .5) - .02; T = [(a, 1.24 + hump(a)) for a in np.linspace(.92, -.92, 9)]; block(s, (0, .17, .01), (1.72, .26, .80), 'darkx', .02); [s.blob((q * .78, .022, z), (.05, .022, .05), 'darkt', n=8, k=4) for q in (-1, 1) for z in (-.32, .34)]
    [plump(s, (q * w / 4, .405, .07), (w / 2 - .006, .20, .70), 'cloth', power=4.6, pipe='pipe') for q in (-1, 1)]
    with s.at((0, 0, -.37), (-9, 0, 0)): board(s, [(-.92, .28), (.92, .28)] + T, .16, 'plush', (0, 0, 0), (0, 0, 0), .035, crease=70); s.tube([(a, b + .004, .010) for a, b in T], .064, 'cloth', n=8, crease=80); s.tube([(a, b - .055, .078) for a, b in T[1:-1]], .010, 'pipe', n=3, crease=80)
    tufted(s, w + .10, .70, 'cloth', 6, 5, .060, (0, .49, -.302), (-9, 0, 0), top=hump)
    for q in (-1, 1):
        block(s, (q * x, .44, .02), (.17, .56, .80), 'plush', .035, crease=60); s.tube([(q * x, .735, -.36), (q * x, .750, 0), (q * x, .735, .38)], .098, 'cloth', n=10, flat=(1, .62), crease=80); s.blob((q * x, .735, .38), (.098, .061, .026), 'cloth', n=10, k=4)
        turned(s, [(.066, -.016), (.073, .004), (.066, .012), (.058, .011)], 'brass', at=(q * x, .803, .22), n=10, cap1='ink')


@prop(R, 160, **FINE_)
def HeadChair(s):
    """The Headmaster's chair: a back like a folded pair of wings, padded where he leans on it, a moon at its top, 2.9 m tall, seat at .62."""
    stuffed(s, wood='#5c3824', dark='#3a2218'); s.rings([s.ring((0, y, 0), w * .52, w * .44, 26, power=5) for y, w in ((.38, .94), (.42, 1.0), (.53, 1.0), (.56, .95))], 'darkx', crease=40); pillow(s, (0, .605, .04), (.92, .17, .74), 'cloth', power=4.0, pipe='pipe', button='deep', n=26)
    for q in (-1, 1):                                                   # each wing: three long feathers, one over the next
        for k, (O, z) in enumerate((([(0, .50), (.50, .50), (.49, 1.2), (.60, 1.85), (.52, 2.52), (.36, 2.10), (.20, 1.6), (0, 1.4)], -.435), ([(0, .52), (.44, .52), (.44, 1.3), (.45, 1.95), (.30, 2.42), (.18, 2.0), (0, 1.6)], -.405), ([(0, .54), (.38, .54), (.36, 1.5), (.27, 2.1), (.10, 2.60), (0, 2.42)], -.375))):
            P = loop([(q * a, b) for a, b in (O if q > 0 else O[::-1])], 2); board(s, P, .050, ('darky', 'woody', 'darky')[k], (0, 0, z), (-3, 0, 0), .010)
        cane(s, [(q * .46, 1.12, -.36), (q * .52, 1.05, -.05), (q * .51, 1.00, .30), (q * .54, .90, .43)], [(0, .040), (.5, .046), (1, .036)], 'darkt', 16, 11); s.blob((q * .545, .885, .435), (.052, .052, .052), 'darkt', n=13, k=8); cane(s, [(q * .49, .50, .28), (q * .515, .76, .33), (q * .51, 1.0, .30)], [(0, .044), (.5, .030), (1, .040)], 'darkt', 12, 10); pillow(s, (q * .515, 1.055, .06), (.11, .055, .40), 'cloth', power=3.0, n=16)
        for z in (.33, -.33): cane(s, [(q * .44, .44, z), (q * .48, .26, z * 1.10), (q * .455, .10, z * 1.06), (q * .49, .02, z * 1.24)], [(0, .050), (.4, .042), (1, .028)], 'darkt', 14, 10); ball(s, (q * .492, .024, z * 1.26), (.040, .024, .046), 'gold', n=11, k=6)
    quilt(s, .70, 1.30, 'cloth', 3, 6, .060, (0, .66, -.386), (-3, 0, 0), top=lambda a: -.30 * (a / .35) ** 2)
    moon = [(.24 * math.cos(a), .24 * math.sin(a)) for a in np.linspace(.9, TAU - .9, 21)] + [(.10 + .17 * math.cos(a), .17 * math.sin(a)) for a in np.linspace(TAU - 1.3, 1.3, 17)]
    board(s, moon, .060, 'gold', (0, 2.70, -.52), (0, 0, 90), .012); s.paint('crystalq', 'gem', C('#7ad8e8')); s.gem((0, 2.74, -.50), .055, .17, 'crystalq', n=6)


@prop('Archrock', 128, **FINE_)
def BarberChair(s):
    """A barber's chair: brass and porcelain, deep-buttoned leather, a lever nobody should touch; seat at .60. Paint."""
    stuffed(s); s.paint('porc', 'glaze', C('#f2ece0')); turned(s, [(.36, 0), (.365, .03), (.33, .075), (.16, .11), (.105, .17), (.095, .32), (.13, .40), (.21, .435)], 'porc', n=26, cap1='brass'); s.tube([(math.sin(a) * .352, .052, math.cos(a) * .352) for a in np.linspace(0, TAU, 33)], .012, 'brass', n=6, cap0=False, cap1=False, crease=80)
    block(s, (0, .465, .01), (.62, .08, .60), 'brass', .025); pillow(s, (0, .555, .03), (.62, .17, .62), 'cloth', power=4.2, pipe='pipe', button='deep', n=24)
    O = loop([(-.27, .52), (.27, .52), (.30, .95), (.24, 1.27), (0, 1.33), (-.24, 1.27), (-.30, .95)], 3); pad(s, O, .10, 'plush', (0, 0, -.235), (-10, 0, 0), plump=.015, back='brass', crease=70); quilt(s, .50, .70, 'cloth', 3, 5, .055, (0, .60, -.232), (-10, 0, 0), top=lambda a: -.06 * (a / .25) ** 2)
    s.tube([(0, 1.24, -.44), (0, 1.40, -.475)], .022, 'brass', n=9); pillow(s, (0, 1.455, -.455), (.36, .13, .20), 'cloth', (76, 0, 0), power=3.0, pipe='pipe', n=20)
    for q in (-1, 1):
        cane(s, [(q * .31, .50, .20), (q * .365, .66, .27), (q * .37, .80, .22), (q * .365, .84, 0), (q * .33, .82, -.26)], [(0, .022), (.5, .020), (1, .022)], 'brass', 18, 9); pillow(s, (q * .368, .855, .02), (.10, .055, .42), 'cloth', power=3.0, n=16)
    cane(s, [(0, .46, .30), (0, .30, .40), (0, .22, .50)], .026, 'brass', 8, 9); block(s, (0, .215, .53), (.42, .035, .24), 'brass', .012, (-14, 0, 0)); block(s, (0, .235, .53), (.36, .020, .18), 'darkx', .006, (-14, 0, 0))
    cane(s, [(.06, .27, -.04), (.36, .33, -.14), (.50, .50, -.22)], .015, 'brass', 10, 8); ball(s, (.505, .515, -.223), .034, 'red', n=12, k=8)


@prop('Bigdig', 128, **SOFT)
def TubSeat(s):
    """An enamel bath with one side cut away to sit in, its rim rolled, padded inside, on brass feet: 1.1 across, seat at .48. Paint (the enamel)."""
    stuffed(s); s.paint('enamel', 'glaze', C(.96, .96, .96), slot='Paint'); s.paint('hidec', 'velvet', C('#c88a4a')); s.paint('hided', 'velvet', C('#a86a34')); s.paint('inner', 'glaze', C('#f4efe2')); A = np.linspace(math.radians(-142), math.radians(142), 19); H = lambda a: .60 + .34 * (.5 + .5 * math.cos(a)) ** 1.5
    P = lambda a, r, y: (math.sin(a) * r * 1.04, y, -math.cos(a) * r * .92 + .02); s.rings([[P(a, .30, .15), P(a, .42, .19), P(a, .49, .32), P(a, .515, H(a) - .01), P(a, .490, H(a) - .01), P(a, .462, .34), P(a, .40, .225), P(a, .30, .20)] for a in A], 'enamel', crease=60)
    s.tube([P(a, .512, H(a)) for a in A], .036, 'enamel', n=7, crease=80); [s.blob(P(a, .512, H(a)), .0365, 'enamel', n=7, k=5) for a in (A[0], A[-1])]; s.rings([s.ring((0, y, .02), q * 1.04, q * .92, 18) for y, q in ((.135, .36), (.16, .41), (.33, .40))], 'enamel', crease=60)
    flute = lambda k: .034 * (k % 2); B = np.linspace(math.radians(-112), math.radians(112), 19); s.rings([[P(a, .475, .36), P(a, .478, H(a) - .05), P(a, .435, H(a) - .045), P(a, .400 - flute(k), H(a) - .14), P(a, .385 - flute(k), .56), P(a, .40, .36)] for k, a in enumerate(B)], 'hided', crease=80)
    plump(s, (0, .405, .055), (.80, .19, .74), 'hidec', power=2.5, pipe='hided', dip=True, n=16); plump(s, (0, .66, -.20), (.42, .15, .42), 'cloth2', (66, 0, 0), pipe='pipe', dip=True, n=12)
    for a in (.75, 2.39, 3.89, 5.53): cane(s, [(math.sin(a) * .34, .17, math.cos(a) * .30 + .02), (math.sin(a) * .42, .10, math.cos(a) * .37 + .02), (math.sin(a) * .40, .035, math.cos(a) * .35 + .02)], [(0, .036), (.5, .040), (1, .026)], 'brass', 8, 9); ball(s, (math.sin(a) * .41, .026, math.cos(a) * .36 + .02), (.044, .026, .044), 'brass', n=11, k=6)
