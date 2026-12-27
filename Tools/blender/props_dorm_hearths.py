"""The hearths of the dorm rooms, in their eight styles (family Dorm), and the logs that burn in all of them (the flames are the game's own, and move:
WizardsVRCSceneBuilder.HubDorms.cs). A hearth's whole front is one piece, from the edge of the mouth out to the wall, so there's never a way to see round behind it."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop
from props_dorm import HEARTH, TOP
from props_dorm_seats import dressed
from props_starfall import quadz

F = 'Dorm'
FIRE = (0, .30, .45)            # where it burns, in a hearth's own frame (z out from the wall)


def ray(O, c, a):
    """Where a line from c at bearing a leaves an outline."""
    d = vec(math.cos(a), math.sin(a), 0); best = 0
    for (x0, y0), (x1, y1) in zip(O, list(O[1:]) + [O[0]]):
        ex, ey = x1 - x0, y1 - y0; den = d[0] * ey - d[1] * ex
        if abs(den) < 1e-9:
            continue
        t = ((x0 - c[0]) * ey - (y0 - c[1]) * ex) / den; u = ((x0 - c[0]) * d[1] - (y0 - c[1]) * d[0]) / den
        if t > 0 and -1e-6 <= u <= 1 + 1e-6:
            best = max(best, t)
    return (c[0] + d[0] * best, c[1] + d[1] * best)


def arch(w, h, y=.10, kind='round', n=12):
    """The outline of a mouth: w wide, h high from y."""
    x = w / 2
    if kind == 'round': r = min(x, h * .62); T = [(x * math.cos(a), y + h - r + r * math.sin(a)) for a in np.linspace(0, math.pi, n)]
    elif kind == 'low': T = [(x * math.cos(a), y + h * .80 + h * .20 * math.sin(a)) for a in np.linspace(0, math.pi, n)]
    elif kind == 'point': T = [(x * (1 - t) ** .0 * (1 - t ** 1.9), y + h * .45 + h * .55 * t) for t in np.linspace(0, 1, n // 2 + 1)]; T += [(-a, b) for a, b in T[-2::-1]]
    else: return [(math.cos(a) * x, max(y, y + h * .5 + math.sin(a) * h * .56)) for a in np.linspace(0, TAU, 2 * n + 1)[:-1]]
    return [(-x, y), (x, y)] + T


def front(s, outer, hole, mat, deep=.70, bulge=None, c=(0, .55), back=.07, steps=6, lip=.02, soot='soot', wall=0.0, even=0):
    """A hearth's front: from the wall (outer, an outline) to the edge of its mouth (hole), and the mouth itself, closed at the back. bulge(t): how far out it is, 0 at the outline to 1 at the mouth (None: square-shouldered)."""
    A = sorted({round(math.atan2(y - c[1], x - c[0]) % TAU, 4) for x, y in list(outer) + list(hole)} | {round(TAU * k / even, 4) for k in range(even)}) if even or True else []; A = [a for k, a in enumerate(A) if k == 0 or a - A[k - 1] > .012]
    P = [ray(outer, c, a) for a in A]; Q = [ray(hole, c, a) for a in A]; mix = lambda t: [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t) for p, q in zip(P, Q)]
    if bulge is None: R = [[(x, y, wall) for x, y in P], [(x, y, deep - .02) for x, y in P], [(x, y, deep) for x, y in mix(.05)], [(x, y, deep) for x, y in mix(1 - lip)], [(x, y, deep - .02) for x, y in Q]]
    else: R = [[(x, y, wall + (deep - wall) * bulge(t)) for x, y in mix(t)] for t in np.linspace(0, 1, steps + 1)]
    s.rings(R, mat, cap0=False, cap1=False, crease=50); z1 = R[-1][0][2]; n = len(Q)
    for k in range(n):
        (x0, y0), (x1, y1) = Q[k], Q[(k + 1) % n]; quadz(s, [(x0, y0, back), (x1, y1, back), (x1, y1, z1), (x0, y0, z1)], soot, (c[0] - (x0 + x1) / 2, c[1] - (y0 + y1) / 2, 0)); quadz(s, [(x0, y0, back), (x1, y1, back), (c[0], c[1], back)], soot, (0, 0, 1))


def rim(s, hole, z, r, mat, n=8, out=.5):
    """A moulding round a mouth (its foot left open where it's on the floor)."""
    m = np.mean(hole, axis=0); P = [(x + (x - m[0]) * out * r / max(.2, abs(x - m[0]) + abs(y - m[1])) * 2, y + (y - m[1]) * out * r / max(.2, abs(x - m[0]) + abs(y - m[1])) * 2, z) for x, y in hole[1:]] + [(hole[0][0], hole[0][1], z)]; s.tube(P, r, mat, n=n, crease=80)


def breast(s, secs, mat, z0=0.0, **kw):
    """A chimney up the wall: (y, half its width, how far out), foot to top."""
    s.rings([[(-w, y, z0), (-w, y, d - .03), (-w + .03, y, d), (w - .03, y, d), (w, y, d - .03), (w, y, z0)] for y, w, d in secs], mat, crease=kw.pop('crease', 35), **kw)


def base(s, w, d, mat, h=.10, power=6.0, z=0.0):
    """What it stands on."""
    n = 30; O = [(math.copysign(abs(math.cos(a)) ** (2 / power), math.cos(a)) * w / 2, math.copysign(abs(math.sin(a)) ** (2 / power), math.sin(a)) * d) for a in np.linspace(0, math.pi, n)]; s.rings([[(x * q, y, z + b * q) for x, b in O] for y, q in ((0, 1.0), (h - .025, 1.0), (h, .975))], mat, crease=40)


def ivy(s, pts, n, L=.13, seed=0, bloom=None):
    """A stem laid along something, and leaves off it."""
    r = np.random.default_rng(seed); P = bend(pts, 8 * (len(pts) - 1)); s.tube(P, .010, 'stem', n=5, crease=80)
    for k in range(n):
        p = P[int((k + .5) / n * (len(P) - 1))]; a = k * 2.4 + r.uniform(-.3, .3); d = vec(math.sin(a) * .9, math.cos(a) * .7 + .15, .55); d /= np.linalg.norm(d); blade(s, p, p + d * L * r.uniform(.8, 1.2), L * .72, 'leaf', .18)
        if bloom and k % 4 == 1: flower(s, p + d * L * .42 + vec(0, 0, .02), .052, 6, bloom, 'gold', (d[0], .4, .9))


@prop(F, 64, fix='dorm')
def DormFire(s):
    """What burns in any hearth: three logs across a pair of dogs, a bed of embers. Slot Glow."""
    s.paint('bark', 'oak', C('#6a4630')); s.paint('cut', 'oak', C('#d8a068'), grain='z'); s.paint('ember', 'glow', C('#ff7a26'), hot=C('#ffd46a'), cool=C('#a82a10'), glow=.9, slot='Glow'); s.paint('iron', 'metal', C(.20, .19, .24)); s.paint('ash', 'stone', C(.32, .29, .30)); s.crease = 50
    with s.at(*HEARTH):
        for q in (-1, 1): s.tube([(q * .27, .245, .22), (q * .27, .245, .66)], .016, 'iron', n=7); s.tube([(q * .27, .245, .66), (q * .27, .33, .68)], .015, 'iron', n=7); s.blob((q * .27, .345, .68), .024, 'iron', n=9, k=6); [s.tube([(q * .27, .245, z), (q * .27, 0, z)], .014, 'iron', n=6) for z in (.24, .64)]
        [s.tube([(-x, .305 + .02 * e, z + e), (0, .31, z), (x, .305 - .02 * e, z - e)], [r * .94, r, r * .92], 'bark', n=11, cap0='cut', cap1='cut', crease=50) for x, z, r, e in ((.40, .36, .062, .03), (.38, .50, .058, -.03))]; s.tube([(-.30, .395, .40), (.02, .405, .44), (.33, .39, .47)], [.050, .056, .048], 'bark', n=11, cap0='cut', cap1='cut', crease=50)
        r = np.random.default_rng(3); s.rings([s.ring((0, y, .44), a, b, 18) for y, a, b in ((.06, .43, .24), (.17, .41, .225), (.225, .30, .15), (.245, .12, .06))], 'ash', crease=50); [s.blob((r.uniform(-.30, .30), .215 + .025 * r.random(), .44 + r.uniform(-.13, .13)), r.uniform(.028, .045), 'ember', n=7, k=5) for k in range(13)]


def _scholar(s):
    s.paint('warm', 'stone', C('#d2bfa8'), crack=4.); s.paint('warmd', 'stone', C('#a8947e'), crack=5.); hole = arch(1.04, .98, .10, 'round', 14); base(s, 2.60, 1.14, 'warmd'); front(s, [(-1.10, .06), (1.10, .06), (1.10, 1.34), (-1.10, 1.34)], hole, 'warm', .68)
    for k in range(9):                                                  # the arch, stone by stone
        a = math.pi * (k + .5) / 9; p = vec(math.cos(a) * .625, .56 + math.sin(a) * .625, .69); block(s, p, (.205, .175 if k != 4 else .27, .10 if k != 4 else .15), 'warmd' if k % 2 else 'warm', .022, (0, 0, math.degrees(a) - 90))
    [block(s, (q * .625, .10 + .115 + .225 * k, .69), (.20, .215, .10), 'warm' if (k + (q > 0)) % 2 else 'warmd', .022) for q in (-1, 1) for k in range(2)]
    for q in (-1, 1):                                                   # corbels, curled over
        block(s, (q * .98, .70, .70), (.22, 1.20, .12), 'warm', .025); block(s, (q * .98, .16, .715), (.28, .13, .17), 'warmd', .022); s.tube([(q * .98, 1.02, .79), (q * .98, 1.16, .86), (q * .98, 1.30, .90)], [.075, .095, .105], 'warm', n=12, crease=60); s.tube([(q * .98 - .10, 1.255, .885), (q * .98 + .10, 1.255, .885)], .070, 'warmd', n=12, crease=60)
    block(s, (0, 1.385, .47), (2.62, .10, .96), 'darkx', .022); block(s, (0, 1.455, .47), (2.50, .055, .90), 'woodx', .016); breast(s, ((1.46, .92, .60), (1.80, .80, .56), (2.7, .66, .46), (TOP, .62, .43)), 'warm'); block(s, (0, 3.44, .24), (1.44, .16, .50), 'warmd', .03)
    s.paint('crest', 'gilt', C('#ffd060')); y = 1.482
    with s.at((0, y, .55)):                                             # the clock
        turned(s, [(.15, 0), (.155, .03), (.12, .05), (.115, .09)], 'darkt', n=20); turned(s, [(.128, -.055), (.142, -.03), (.142, .035), (.128, .055)], 'gold', at=(0, .225, 0), rot=(90, 0, 0), n=24); s.blob((0, .225, .052), (.112, .112, .008), 'white', n=20, k=3); s.box((0, .258, .062), (.010, .070, .005), 'ink'); s.box((.026, .235, .062), (.055, .010, .005), 'ink'); ball(s, (0, .385, 0), .026, 'gold', n=10, k=6)
    for q in (-1, 1): turned(s, [(.062, 0), (.066, .014), (.022, .032), (.018, .12), (.034, .15), (.034, .165)], 'brass', at=(q * .62, y, .52), n=14); candle(s, (q * .62, y + .163, .52), .16, .020)
    books(s, (-1.02, y, .50), 3, 11, .17, .23, 12); s.tube([(1.02, y, .50), (1.02, y + .05, .50)], .018, 'brass', n=8); turned(s, [(.075, 0), (.07, .015), (.02, .02)], 'brass', at=(1.02, y, .50), n=14); s.paint('globe', 'marble', C('#4a90c8')); ball(s, (1.02, y + .15, .50), .105, 'globe', n=16, k=10); s.tube([(1.02 + .118 * math.sin(a), y + .15 + .118 * math.cos(a), .50) for a in np.linspace(.15, math.pi - .15, 12)], .008, 'brass', n=5)
    with s.at((1.16, .10, .90)):                                        # poker, brush and shovel, in their stand
        turned(s, [(.10, 0), (.105, .02), (.03, .035)], 'iron', n=16); s.tube([(0, .02, 0), (0, .66, 0)], .012, 'brass', n=7); ball(s, (0, .68, 0), .026, 'brass', n=10, k=6); s.tube([(math.cos(a) * .072, .56, math.sin(a) * .072) for a in np.linspace(0, TAU, 17)], .008, 'brass', n=5, cap0=False, cap1=False); s.tube([(-.072, .56, 0), (.072, .56, 0)], .008, 'brass', n=5); s.tube([(0, .56, -.072), (0, .56, .072)], .008, 'brass', n=5)
        for a, m in ((.5, 'poker'), (2.6, 'brush'), (4.7, 'shovel')):
            x, z = math.cos(a) * .072, math.sin(a) * .072; s.tube([(x, .60, z), (x * 1.1, .12, z * 1.1)], .008, 'iron', n=6); ball(s, (x, .61, z), .015, 'brass', n=8, k=5)
            if m == 'brush': s.tube([(x * 1.05, .20, z * 1.05), (x * 1.15, .06, z * 1.15)], [.016, .034], 'darkt', n=9)
            if m == 'shovel': s.slab([(-.035, 0), (.035, 0), (.04, -.09), (0, -.105), (-.04, -.09)], .010, 'iron', c=(x * 1.1, .15, z * 1.1), rot=(0, 90 - math.degrees(a), 0))


def _oven(s):
    s.paint('clayo', 'plain', C('#d88a5a'), brush=.6); s.paint('clayd', 'stone', C('#a8623c'), crack=3.); s.paint('flat', 'stone', C('#a8a498'), crack=5.); hole = arch(.98, .92, .10, 'round', 14); base(s, 2.60, 1.14, 'flat', power=3.0)
    O = [(-1.24, .05), (1.24, .05), (1.27, .40), (1.18, .92), (.96, 1.42), (.62, 1.82), (.30, 1.98), (0, 2.02), (-.30, 1.98), (-.62, 1.82), (-.96, 1.42), (-1.18, .92), (-1.27, .40)]; Z = lambda t: math.sqrt(max(0, 1 - (1 - t) ** 2.3)); front(s, O, hole, 'clayo', .80, Z, steps=7)
    A = [(x, y) for x, y in hole[1:]] + [hole[0]]
    for k in range(13):                                                 # flat stones round its mouth
        a = math.pi * (k + .5) / 13; rr = .575 + .015 * math.sin(k * 3.1); boulder(s, (math.cos(a) * rr, .50 + math.sin(a) * (rr - .02), .80), (.085, .070, .075), 'flat', k, 10, 6, .10)
    [boulder(s, (q * .575, .16 + .17 * k, .80), (.09, .085, .08), 'flat', 20 + k + 3 * (q > 0), 10, 6, .10) for q in (-1, 1) for k in range(2)]
    f = bend([(0, 1.86, .34), (-.05, 2.35, .32), (.08, 2.95, .27), (.02, 3.7, .25), (0, TOP, .25)], 14); s.tube(f, [.30 - .10 * min(1, k / 5) + .012 * math.sin(k * 2.2) for k in range(len(f))], 'clayo', n=16, crease=70); [s.belt(tuple(f[k]), .225, .225, .07, .025, 'clayd', n=16) for k in (3, 9)]
    ivy(s, [(-1.20, .10, .20), (-1.18, .70, .32), (-.98, 1.22, .36), (-.62, 1.70, .34), (-.24, 2.02, .36), (.16, 2.5, .46), (-.12, 3.1, .40)], 26, .15, 1, 'petal'); ivy(s, [(1.22, .10, .18), (1.17, .66, .34), (1.00, 1.16, .38), (.70, 1.56, .40)], 14, .14, 2, 'petal')
    s.paint('capr', 'glaze', C('#e8553a'))
    for x, y, z, r in ((-.72, .10, 1.02, .085), (-.86, .10, .93, .060), (.60, 1.62, .42, .070), (.73, 1.50, .43, .050)):
        s.tube([(x, y - .03, z), (x + .01, y + r * 1.5, z)], [r * .36, r * .30], 'white', n=9); s.rings([s.ring((x + .01, y + r * 1.5 + a * r, z), r * b, r * b, 14) for a, b in ((-.12, .4), (-.02, 1.0), (.30, .86), (.60, .5), (.70, .06))], 'capr', crease=60)
    s.paint('bark', 'oak', C('#7a543a')); s.paint('cut', 'oak', C('#e0b078'), grain='z')
    with s.at((.88, .10, .93), (0, 24, 0)): [s.tube([(-.19, .060 + y, z), (.19, .060 + y, z)], .060, 'bark', n=10, cap0='cut', cap1='cut', crease=50) for y, z in ((0, -.116), (0, 0), (0, .116), (.100, -.058), (.100, .058), (.200, 0))]


def _stove(s):
    s.paint('cast', 'metal', C('#3a4250')); s.paint('castd', 'metal', C('#2a303c')); s.paint('deckst', 'marble', C('#9ab0b8')); hole = [(math.cos(a) * .36, .60 + math.sin(a) * .33) for a in np.linspace(0, TAU, 25)[:-1]]; base(s, 2.50, 1.20, 'deckst')
    O = loop([(-.40, .20), (.40, .20), (.60, .34), (.68, .62), (.62, .92), (.46, 1.12), (-.46, 1.12), (-.62, .92), (-.68, .62), (-.60, .34)], 3)
    front(s, O, hole, 'cast', .92, lambda t: math.sqrt(max(0, 1 - (1 - t) ** 2.4)), c=(0, .62), steps=6, wall=.40, back=.16); s.rings([[(x, y, .41) for x, y in O], [(x * .93, .62 + (y - .62) * .93, .14) for x, y in O], [(x * .5, .62 + (y - .62) * .5, .07) for x, y in O]], 'castd', cap0=False, crease=60)
    s.tube([(x, y, .925) for x, y in hole + hole[:1]], .034, 'brass', n=10, cap0=False, cap1=False, crease=80); turned(s, [(.40, 1.08), (.50, 1.12), (.50, 1.155), (.44, 1.18), (.26, 1.19)], 'castd', at=(0, 0, .46), n=26); [cane(s, [(q * .44, .30, .46 + e * .24), (q * .56, .20, .46 + e * .34), (q * .52, .10, .46 + e * .38)], [(0, .050), (1, .030)], 'castd', 7, 8) for q in (-1, 1) for e in (-1, 1)]
    turned(s, [(.18, 1.17), (.17, 1.24), (.155, 1.26), (.155, TOP)], 'cast', at=(0, 0, .40), n=18); [turned(s, [(.165, y - .045), (.185, y - .03), (.185, y + .03), (.165, y + .045)], 'brass', at=(0, 0, .40), n=18) for y in (1.30, 2.35, 3.45)]
    with s.at((.372, .60, .93), (0, -64, 0)):                             # its door, standing open: a porthole
        turned(s, [(.255, -.012), (.36, -.018), (.372, 0), (.36, .018), (.27, .024), (.255, .012), (.255, -.012)], 'brass', at=(.37, 0, 0), rot=(90, 0, 0), n=26); s.paint('hotglass', 'glass', C('#ffb060'), glow=.5); s.blob((.37, 0, 0), (.272, .272, .010), 'hotglass', n=22, k=3); [s.blob((.37 + math.cos(a) * .312, math.sin(a) * .312, .022), (.017, .017, .008), 'gold', n=8, k=3) for a in np.linspace(0, TAU, 9)[:-1]]; s.tube([(.0, -.10, 0), (.0, .10, 0)], .030, 'brass', n=9); s.tube([(.70, -.05, .0), (.70, -.05, .06), (.70, .06, .06)], .014, 'darkt', n=7)
    block(s, (0, 1.74, .22), (2.44, .065, .44), 'woodx', .014)
    for q in (-1, 1): cane(s, [(q * .98, 1.32, .01), (q * .98, 1.52, .06), (q * .98, 1.715, .34)], .028, 'darkt', 10, 8); s.tube([(q * .98, 1.28, .015), (q * .98, 1.72, .015)], .028, 'darkt', n=8)
    y = 1.772; s.paint('cu', 'gilt', C('#e08a52'), deep=(.42, .16, .12))
    with s.at((-.72, y, .23), (0, 20, 0)): turned(s, [(.10, 0), (.135, .02), (.150, .07), (.125, .13), (.07, .16), (.05, .165)], 'cu', n=18); turned(s, [(.055, .162), (.04, .178), (.01, .184)], 'cu', n=14); ball(s, (0, .195, 0), .015, 'darkt', n=8, k=5); cane(s, [(.12, .08, 0), (.20, .10, 0), (.235, .165, 0)], [(0, .026), (1, .013)], 'cu', 7, 8); cane(s, [(-.10, .13, 0), (-.08, .26, 0), (.08, .26, 0), (.10, .13, 0)], .010, 'darkt', 12, 6)
    with s.at((.74, y, .24)): s.paint('shellp', 'glaze', C('#ffb8a0')); scallop(s, .13, 'shellp', 9, 150, rot=(-18, 0, 0), at=(0, -.020, 0)); s.box((0, .022, .005), (.13, .046, .09), 'darkx', bevel=.008)
    turned(s, [(.05, 0), (.055, .01), (.038, .06), (.045, .13), (.030, .15), (.022, .19)], 'glass', at=(.36, y, .22), n=14); ball(s, (.36, y + .205, .22), .022, 'darkt', n=8, k=5)
    with s.at((-.92, .10, .86)):                                          # a copper bucket, with sea-coal
        turned(s, [(.13, 0), (.172, .25), (.180, .262), (.165, .262), (.160, .235), (0, .235)], 'cu', n=20); [boulder(s, (math.cos(a) * r, .25 + .02 * (k % 2), math.sin(a) * r), .050, 'castd', k, 8, 5) for k, (a, r) in enumerate(((0, .0), (.9, .09), (2.2, .10), (3.4, .09), (4.5, .10), (5.6, .09)))]; cane(s, [(-.172, .25, 0), (-.12, .40, 0), (.12, .40, 0), (.172, .25, 0)], .008, 'brass', 14, 6)


def _moon(s):
    """A crescent lying round a round mouth, its horns up either side; night above it, all the way to the ceiling."""
    s.paint('nightst', 'marble', C('#3a4390')); s.paint('nightd', 'marble', C('#262a5e')); s.paint('moonm', 'gilt', C('#ffd766'), deep=(.62, .36, .10)); s.paint('starg', 'gilt', C('#fff0a8'), deep=(.70, .46, .14)); base(s, 2.60, 1.16, 'nightd', power=2.3); s.tube([(math.cos(a) * 1.30 * .985, .098, math.sin(a) * 1.16 * .985) for a in np.linspace(.0, math.pi, 40)], .020, 'moonm', n=7, crease=80)
    c = (0, .74); hole = [(c[0] + math.cos(a) * .56, max(.20, c[1] + math.sin(a) * .56)) for a in np.linspace(0, TAU, 37)[:-1]]
    O = [(-1.02, .06), (1.02, .06), (1.04, .60), (1.00, 1.20), (.90, 1.62), (-.90, 1.62), (-1.00, 1.20), (-1.04, .60)]; front(s, O, hole, 'nightst', .62, c=c); breast(s, ((1.60, .905, .60), (1.90, .74, .54), (2.60, .60, .46), (TOP, .56, .43)), 'nightst')
    n = 41; T = np.linspace(math.radians(118), math.radians(422), n); wd = lambda t: math.sin(math.pi * (t - T[0]) / (T[-1] - T[0])) ** .75; R0 = .585          # the crescent: fattest under the fire, a point at each horn
    ring = lambda t: [(c[0] + math.cos(t) * (R0 + (.022 + .285 * wd(t)) * u), c[1] + math.sin(t) * (R0 + (.022 + .285 * wd(t)) * u), .60 + (.02 + .20 * wd(t)) * v) for u, v in ((0, 0), (.02, .55), (.16, .90), (.42, 1.0), (.72, .86), (.95, .45), (1.0, 0))]; s.rings([ring(t) for t in T], 'moonm', closed=False, crease=80)
    with s.at((c[0] - .395, c[1] - .565, .60 + .19)):                      # the man in it, asleep, down on the left where it's broad
        pass
    s.paint('lash', 'plain', C('#8a5a1a')); s.paint('blush', 'plain', C('#ff9a6a')); a0 = math.radians(236)
    on = lambda t, u, up=0.0: vec(c[0] + math.cos(t) * (R0 + (.022 + .285 * wd(t)) * u), c[1] + math.sin(t) * (R0 + (.022 + .285 * wd(t)) * u), .60 + (.02 + .20 * wd(t)) * float(np.interp(u, (0, .02, .16, .42, .72, .95, 1), (0, .55, .90, 1.0, .86, .45, 0))) + up)
    for e in (-1, 1):                                                   # the man in it, fast asleep, down on the left where it's broad
        s.tube([on(a0 + e * .17 + d * .070, .40 + .11 * (1 - (d ** 2)), .001) for d in np.linspace(-1, 1, 7)], .0085, 'lash', n=6, crease=80); s.blob(on(a0 + e * .30, .60, -.004), (.030, .030, .012), 'blush', n=10, k=4)
    s.tube([on(a0 + d * .055, .66 + .10 * (1 - d ** 2), .001) for d in np.linspace(-1, 1, 7)], .0080, 'lash', n=6, crease=80)
    with s.at((0, 1.44, .625)):                                         # a star between its horns
        pad(s, star(.20, .092, 5), .045, 'starg', (0, 0, .008), plump=.035, back='starg', crease=50)
    for q, x, y, r in ((-1, .74, 1.40, .075), (1, .74, 1.40, .075), (-1, .83, .24, .060), (1, .83, .24, .060)): pad(s, star(r, r * .45, 5), .020, 'starg', (q * x, y, .628), (0, 0, 12 * q), plump=.014, back='starg', crease=50)
    P = [(-.30, 2.10), (-.12, 2.34), (.10, 2.28), (.26, 2.52), (.16, 2.84), (-.10, 2.96), (-.26, 2.74), (-.12, 2.34)]; D = lambda y: float(np.interp(y, (1.90, 2.60, TOP), (.54, .46, .43))); s.tube([(x, y, D(y) + .002) for x, y in P], .0065, 'moonm', n=4, crease=80)          # a constellation up the chimney (it's a kettle)
    [pad(s, star(r, r * .42, 5), .016, 'starg', (x, y, D(y) + .010), (0, 0, 20 * k), plump=.012, back='starg', crease=50) for k, ((x, y), r) in enumerate(zip(P[:-1], (.055, .070, .050, .060, .075, .050, .060)))]
    s.rings([[(x, y, .02 + (z - .02) * k) for x, z in ((-1.24, .02), (-1.22, .58), (-1.06, .74), (-.60, .80), (0, .83), (.60, .80), (1.06, .74), (1.22, .58), (1.24, .02))] for y, k in ((1.665, .95), (1.68, 1.0), (1.735, 1.0), (1.75, .97))], 'darkx', crease=40); y = 1.75
    turned(s, [(.09, 0), (.095, .015), (.03, .035), (.024, .10), (.05, .13)], 'moonm', at=(-.78, y, .44), n=16); s.paint('orb', 'glow', C(1, 1, 1), hot=C(1, 1, 1), slot='Glow'); ball(s, (-.78, y + .235, .44), .115, 'orb', n=18, k=11)
    with s.at((.78, y, .44), (0, -24, 0)):                              # a little brass telescope
        turned(s, [(.085, 0), (.09, .014), (.02, .03)], 'moonm', n=14); s.tube([(0, .02, 0), (0, .17, 0)], .012, 'moonm', n=7); s.tube([(0, .13, -.15), (0, .185, 0), (0, .215, .08)], [.022, .026, .028], 'nightd', n=12, crease=40); s.tube([(0, .215, .08), (0, .255, .19)], [.036, .040], 'moonm', n=12, crease=40); s.tube([(0, .122, -.17), (0, .132, -.14)], .028, 'moonm', n=12)


def _dragon(s):
    s.paint('scale', 'scales', C('#c23a26'), belly=C('#f0a04a'), freq=13.); s.paint('scaled', 'scales', C('#8a2018'), freq=13.); s.paint('hornm', 'plain', C('#f0dcae'), brush=.3); s.paint('tooth', 'plain', C('#fff4dc')); s.paint('lipm', 'velvet', C('#7a1a16')); hole = loop([(-.54, .20), (.54, .20), (.60, .50), (.50, .86), (.22, 1.00), (-.22, 1.00), (-.50, .86), (-.60, .50)], 3)
    s.rings([[(math.cos(a) * 1.30 * q, y, math.sin(a) * 1.12 * q) for a in np.linspace(0, math.pi, 28)] for y, q in ((0, 1.0), (.09, 1.02), (.17, .96), (.20, .80))], 'scale', crease=60)          # its lower jaw, on the floor
    O = loop([(-1.12, .08), (1.12, .08), (1.24, .60), (1.18, 1.20), (.92, 1.72), (.46, 2.06), (-.46, 2.06), (-.92, 1.72), (-1.18, 1.20), (-1.24, .60)], 3); front(s, O, hole, 'scale', .86, lambda t: math.sqrt(max(0, 1 - (1 - t) ** 2.2)), c=(0, .60), steps=7); s.tube([(x * 1.03, .60 + (y - .60) * 1.03, .862) for x, y in hole + hole[:1]], .045, 'lipm', n=9, cap0=False, cap1=False, crease=80)
    s.blob((0, 1.20, .84), (.50, .22, .34), 'scale', n=20, k=11, power=2.4); s.blob((0, 1.32, .98), (.36, .14, .26), 'scale', n=18, k=9)           # the muzzle
    for q in (-1, 1):
        s.blob((q * .19, 1.36, 1.17), (.10, .085, .085), 'scale', n=13, k=8); s.blob((q * .20, 1.37, 1.235), (.042, .034, .024), 'soot', n=10, k=5); s.blob((q * .52, 1.60, .70), (.20, .20, .17), 'scale', n=14, k=9)
        with s.at((q * .54, 1.61, .80), (0, q * 16, 0)): s.paint('irisd', 'gem', C('#ffb428'), glow=.6); ball(s, (0, 0, 0), .135, 'irisd', n=16, k=10); s.blob((0, 0, .105), (.026, .090, .036), 'ink', n=10, k=6); s.blob((q * -.03, .050, .118), (.020, .020, .012), 'white', n=7, k=4); s.rings([[(math.sin(b) * math.cos(a) * r, math.sin(a) * r, math.cos(b) * math.cos(a) * r) for b in np.linspace(-1.7, 1.7, 12)] for a, r in ((.32, .137), (.30, .158), (.70, .158), (1.15, .158), (1.5, .158))], 'scaled', closed=False, cap0=False, cap1=False, orient=False, crease=80)
        cane(s, [(q * .60, 1.80, .44), (q * .86, 2.06, .46), (q * 1.02, 2.40, .42), (q * .98, 2.74, .34)], [(0, .120), (.5, .080), (1, .018)], 'hornm', 14, 11)
        for k, (y, l) in enumerate(((1.30, .34), (1.00, .30), (.72, .24))):          # a frill of soft fins behind the cheek
            s.slab([(0, .10), (q * l * .7, .15), (q * l, .02), (q * l * .72, -.09), (0, -.11)], .045, 'scaled', c=(q * 1.10, y, .20), rot=(0, q * -22, q * (26 - 14 * k)), bulge=.015)
        [s.spike((q * x, 1.02 - .10 * (x / .45) ** 2, .90), (q * x, .88 - .12 * (x / .45) ** 2, .915), .044, 'tooth', n=8, steps=3) for x in (.12, .30, .45)]; [s.spike((q * x, .19, .93 - .10 * x), (q * x, .32, .945 - .10 * x), .040, 'tooth', n=8, steps=3) for x in (.22, .42)]
    breast(s, ((1.95, .52, .52), (2.5, .46, .46), (TOP, .44, .42)), 'scaled'); [s.slab([(-.13, 0), (.13, 0), (.10, .14), (0, .26), (-.10, .14)], .05, 'scale', c=(0, y, d), rot=(-14, 0, 0), bulge=.02) for y, d in ((2.10, .53), (2.46, .50), (2.82, .48), (3.18, .47), (3.54, .46), (3.90, .455), (4.26, .45))]


def _ice(s):
    s.paint('iced', 'marble', C('#6ab4ee')); s.paint('icel', 'marble', C('#b4e2ff')); s.paint('snowy', 'plain', C('#ffffff'), brush=.15); hole = arch(1.06, .98, .10, 'round', 14); base(s, 2.60, 1.14, 'icel'); front(s, [(-1.14, .06), (1.14, .06), (1.14, 1.36), (-1.14, 1.36)], hole, 'iced', .70); rim(s, hole, .705, .070, 'icel', 10)
    for q in (-1, 1): turned(s, [(.17, .09), (.175, .16), (.135, .20), (.125, .70), (.135, 1.12), (.175, 1.18), (.18, 1.28)], 'icel', at=(q * .92, 0, .72), n=18)
    block(s, (0, 1.41, .46), (2.64, .14, .98), 'icel', .035, crease=60); breast(s, ((1.46, .90, .58), (1.85, .78, .54), (2.7, .64, .46), (TOP, .60, .43)), 'iced')
    r = np.random.default_rng(4)
    for x0, x1, z, w, y in ((-1.32, 1.32, .50, .44, 1.475), ):               # snow along the mantel, hanging over its edge
        X = np.linspace(x0, x1, 23); s.rings([[(x, y - .04 - (.05 + .05 * abs(math.sin(k * 1.9))) * 1.0, .955), (x, y - .01, 1.00), (x, y + .055 + .018 * math.sin(k * 1.3), .93), (x, y + .070 + .014 * math.sin(k * 2.1), .60), (x, y + .02, .02), (x, y - .03, .02)] for k, x in enumerate(X)], 'snowy', crease=80)
    [s.spike((x, 1.40, .952), (x, 1.40 - l, .952), .030, 'icel', n=8, steps=3) for x, l in ((-1.05, .20), (-.80, .28), (-.42, .17), (.30, .22), (.62, .30), (1.08, .18))]
    with s.at((0, 2.50, .492), (-5, 0, 0)):                               # a snowflake cut in the breast
        for a in range(0, 180, 60):
            with s.at((0, 0, .012), (0, 0, a)): block(s, (0, 0, 0), (.055, .86, .035), 'icel', .012); [block(s, (q * .062, e * .27, 0), (.045, .17, .033), 'icel', .010, (0, 0, -q * e * 48)) for q in (-1, 1) for e in (-1, 1)]
    y = 1.545; s.paint('scarf', 'velvet', C('#e8484a'), motif='stripes', motif_size=.05, motif_color='#ffffff')
    with s.at((.62, y - .02, .62), (0, -16, 0)):
        ball(s, (0, .115, 0), .135, 'snowy', n=16, k=10); ball(s, (0, .300, 0), .095, 'snowy', n=14, k=9); s.belt((0, .212, 0), .083, .083, .040, .020, 'scarf', n=14); s.tube([(.05, .205, .07), (.075, .13, .125), (.07, .06, .150)], [.022, .026, .020], 'scarf', n=7, flat=(1, .5)); s.spike((0, .30, .085), (.01, .290, .185), .017, 'accent', n=7, steps=2); [ball(s, (q * .034, .328, .083), .011, 'ink', n=7, k=4) for q in (-1, 1)]; turned(s, [(.10, .372), (.10, .382), (.062, .385), (.060, .47), (0, .47)], 'ink', n=16); s.belt((0, .398, 0), .062, .062, .022, .007, 'scarf', n=16)
    [(turned(s, [(.05, 0), (.03, .02), (.028, .07), (.042, .085)], 'icel', at=(x, y - .03, .60), n=12), candle(s, (x, y + .050, .60), h, .022)) for x, h in ((-.86, .20), (-.70, .13), (-1.00, .12))]


def _gothic(s):
    s.paint('slate', 'stone', C('#4a4258'), crack=4.); s.paint('slated', 'stone', C('#322b40'), crack=4.); s.paint('bat', 'fur', C('#5a4468'), freq=16.); s.paint('batw', 'velvet', C('#3a2448')); hole = arch(1.04, 1.12, .10, 'point', 16); base(s, 2.60, 1.14, 'slated'); front(s, [(-1.14, .06), (1.14, .06), (1.14, 1.56), (-1.14, 1.56)], hole, 'slate', .68, c=(0, .60)); rim(s, hole, .69, .060, 'slated', 9); rim(s, [(x * 1.20, .10 + (y - .10) * 1.13) for x, y in hole], .685, .038, 'slated', 8)
    for q in (-1, 1): block(s, (q * 1.00, .78, .70), (.26, 1.40, .16), 'slate', .03); block(s, (q * 1.00, .18, .725), (.33, .16, .22), 'slated', .03); [block(s, (q * 1.00, y, .785), (.13, .30, .02), 'slated', .009) for y in (.56, 1.02)]
    block(s, (0, 1.61, .46), (2.60, .11, .96), 'slated', .03); block(s, (0, 1.69, .46), (2.46, .06, .90), 'darkx', .016); breast(s, ((1.71, .86, .56), (2.2, .70, .50), (3.0, .56, .44), (TOP, .54, .42)), 'slate')
    O = [(x * .72, y) for x, y in arch(1.0, 1.05, 0, 'point', 14)]; board(s, O, .06, 'slated', (0, 1.98, .528), (-5.5, 0, 0), .015); s.paint('panep', 'glass', C('#a86ae0'), glow=.8); board(s, [(x * .78, .10 + y * .80) for x, y in O], .05, 'panep', (0, 1.98, .540), (-5.5, 0, 0), .010); s.tube([(0, 2.06, .558), (0, 2.86, .482)], .014, 'slated', n=6); s.tube([(-.27, 2.40, .526), (.27, 2.40, .526)], .014, 'slated', n=6); y = 1.72
    for q in (-1, 1):                                                   # two bats, wrapped up in themselves, asleep on the ends of it
        with s.at((q * 1.02, y, .56), (0, q * -14, 0)):
            s.blob((0, .145, 0), (.105, .15, .095), 'bat', n=15, k=9); s.blob((0, .315, .015), (.092, .085, .085), 'bat', n=14, k=9); [s.tube([(e * .045, .36, 0), (e * .080, .44, -.01), (e * .092, .49, -.015)], [.040, .032, .006], 'bat', n=8, flat=(1, .45), crease=70) for e in (-1, 1)]; [s.tube([(e * .052, .323, .0835), (e * .034, .313, .0925), (e * .018, .323, .0965)], .0060, 'ink', n=5, crease=80) for e in (-1, 1)]; s.blob((0, .293, .098), (.014, .010, .008), 'nose', n=7, k=4)
            [s.sheet(lambda u, v, e=e: vec(e * (.118 * math.cos(u * 2.0 - .35)), .02 + .235 * v - .03 * abs(math.sin(u * 7)) * (1 - v), .112 * math.sin(u * 2.0 - .35) + .006), 6, 4, .014, 'batw') for e in (-1, 1)]; [s.blob((e * .035, .010, .06), (.026, .014, .034), 'nose', n=8, k=4) for e in (-1, 1)]
    for x, h in ((-.62, .22), (-.49, .13), (-.38, .27), (.40, .16), (.53, .25), (.66, .11)): turned(s, [(.045, 0), (.047, .010), (.030, .020)], 'iron', at=(x, y - .002, .58 + .05 * math.sin(9 * x)), n=12); candle(s, (x, y + .014, .58 + .05 * math.sin(9 * x)), h, .026)
    s.paint('skullm', 'plain', C('#e8dcc0')); s.blob((0, y + .085, .56), (.085, .080, .095), 'skullm', n=15, k=9); s.blob((0, y + .030, .615), (.052, .034, .045), 'skullm', n=11, k=6); [s.blob((e * .034, y + .080, .640), (.021, .024, .014), 'ink', n=9, k=5) for e in (-1, 1)]; s.blob((0, y + .048, .652), (.009, .013, .007), 'ink', n=6, k=4)


def _engine(s):
    s.paint('cop', 'gilt', C('#d8814a'), deep=(.40, .16, .12)); s.paint('copd', 'gilt', C('#a85c34'), deep=(.30, .12, .10)); hole = [(math.cos(a) * .50, max(.18, .68 + math.sin(a) * .50)) for a in np.linspace(0, TAU, 33)[:-1]]; s.paint('plate', 'metal', C('#4a4652')); base(s, 2.50, 1.20, 'plate')
    O = loop([(-.78, .08), (.78, .08), (.86, .30), (.86, 1.60), (.72, 1.95), (.40, 2.12), (-.40, 2.12), (-.72, 1.95), (-.86, 1.60), (-.86, .30)], 3); front(s, O, hole, 'cop', .84, lambda t: math.sqrt(max(0, 1 - (1 - t) ** 3.2)), c=(0, .72), steps=7); s.tube([(x, y, .845) for x, y in hole + hole[:1]], .050, 'brass', n=12, cap0=False, cap1=False, crease=80); [s.blob((math.cos(a) * .505, .68 + math.sin(a) * .505, .893), (.016, .016, .008), 'gold', n=8, k=3) for a in np.linspace(-.9, math.pi + .9, 15)]
    zf = lambda x, y: .84 * math.sqrt(max(0, 1 - (1 - min(1, max(0, 1 - max(0, math.hypot(x, y - .72) - .5) / max(.05, math.hypot(*(np.array(ray(O, (0, .72), math.atan2(y - .72, x))) - (0, .72))) - .5)))) ** 3.2))
    for y in (1.36, 1.86): X = np.linspace(-.80 + .12 * (y > 1.8), .80 - .12 * (y > 1.8), 15); s.tube([(x, y, zf(x, y) + .004) for x in X], .024, 'brass', n=7, crease=80)
    turned(s, [(.36, 2.02), (.30, 2.16), (.22, 2.24), (.215, TOP)], 'cop', at=(0, 0, .34), n=22); [turned(s, [(.225, y - .05), (.25, y - .03), (.25, y + .03), (.225, y + .05)], 'brass', at=(0, 0, .34), n=22) for y in (2.36, 3.30, 4.2)]
    with s.at((0, 1.60, zf(0, 1.60) - .015)):                            # how hot it is
        turned(s, [(.165, 0), (.172, .03), (.160, .055), (.140, .048), (0, .048)], 'brass', rot=(90, 0, 0), n=24); s.blob((0, 0, .050), (.138, .138, .006), 'white', n=22, k=3); [s.box((math.sin(a) * .112, math.cos(a) * .112, .056), (.007, .022, .004), 'ink', rot=(0, 0, -math.degrees(a))) for a in np.linspace(-2.2, 2.2, 9)]; s.box((.034, .034, .060), (.012, .105, .005), 'red', rot=(0, 0, -45)); ball(s, (0, 0, .058), .016, 'brass', n=8, k=5)
    cog = lambda r, n, k=.12: [(q * math.cos(a), q * math.sin(a)) for j in range(n) for q, a in ((r * (1 - k), TAU * (j - .30) / n), (r, TAU * (j - .16) / n), (r, TAU * (j + .16) / n), (r * (1 - k), TAU * (j + .30) / n))]
    for x, y, r, n, m in ((-1.02, 2.30, .31, 14, 'brass'), (-.70, 2.72, .235, 11, 'copd'), (.98, 2.42, .36, 16, 'copd'), (.66, 2.90, .22, 10, 'brass')):          # clockwork up the wall, on spindles
        board(s, cog(r, n), .05, m, (x, y, .13), (0, 0, 9 * n % 20), .010); s.tube([(x, y, .0), (x, y, .175)], .030, 'iron', n=9); s.tube([(x + math.cos(a) * r * .56, y + math.sin(a) * r * .56, .158) for a in np.linspace(0, TAU, 21)], .012, 'gold', n=6, cap0=False, cap1=False, crease=80)
    for q in (-1, 1):
        cane(s, [(q * .80, 1.50, .42), (q * 1.02, 1.50, .40), (q * 1.12, 1.36, .38), (q * 1.12, .30, .38), (q * 1.12, .08, .38)], .048, 'copd', 18, 10); [s.belt((q * 1.12, y, .38), .052, .052, .07, .016, 'brass', n=12) for y in (.16, .74, 1.24)]
        with s.at((q * 1.12, .90, .445)): s.tube([(0, 0, -.05), (0, 0, .03)], .015, 'brass', n=7); s.tube([(math.cos(a) * .10, math.sin(a) * .10, .03) for a in np.linspace(0, TAU, 21)], .014, 'red', n=7, cap0=False, cap1=False, crease=80); [s.tube([(-math.cos(a) * .10, -math.sin(a) * .10, .03), (math.cos(a) * .10, math.sin(a) * .10, .03)], .009, 'red', n=5) for a in (.4, .4 + math.pi / 3, .4 + math.tau / 3)]


HEARTHS = (_scholar, _oven, _stove, _moon, _dragon, _ice, _gothic, _engine)


@prop(F, 128, n=8, fix='dorm')
def DormHearth(s, i):
    """A fireplace against the right wall, about 2.6 wide, its fire .45 out from the wall and .3 up: 0 stone with a clock on the mantel, 1 a clay oven grown over, 2 a ship's stove, 3 a crescent moon round the mouth of it, 4 a dragon's open mouth, 5 ice with snow along the mantel, 6 a black pointed arch, 7 a boiler. Slots Timber, Glow."""
    dressed(s, i); s.paint('soot', 'stone', C(.13, .11, .13), crack=6.)
    with s.at(*HEARTH):
        HEARTHS[i](s)
