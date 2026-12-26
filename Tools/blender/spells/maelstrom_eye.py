"""Maelstrom Eye. A bowl of sea going round, a drowned temple in it that six arms put back up, and at the bottom of the bowl an eye. It has a plug, like
anything else that holds water; and when that's out there's nothing left but two crabs, who take it well."""
from psxkit.shop import *

NAME = 'MaelstromEye'
BOWL = [(3.45, .02), (3.22, .62), (2.98, .98), (2.62, .90), (2.10, .62), (1.55, .34), (1.05, .17), (.62, .12)]      # radius, height: from the outside, over the rim, down to the eye


def bowl():
    s = Sculpt('Bowl'); s.crease = 44; rng = np.random.RandomState(6); s.paint('wall', 'glaze', C(.12, .30, .44), color2=C(.30, .62, .70)); s.paint('sea', 'glaze', C(.07, .20, .34), color2=C(.18, .44, .56)); s.paint('deep', 'glaze', C(.05, .13, .28), color2=C(.14, .32, .50)); s.paint('foam', 'plain', C(.88, .97, .98), brush=.06)
    n = 48; A = np.linspace(0, TAU, n + 1)[:-1]; H = lambda r: curve(sorted((a, b) for a, b in BOWL[2:]), r) if r < 2.98 else curve(sorted((-a, b) for a, b in BOWL[:3]), -r); w = lambda a, r: .045 * math.sin(3 * a + 5 * r) + .030 * math.sin(7 * a - 4 * r)
    for i, (rs, m) in enumerate((((3.45, 3.34, 3.22, 3.10, 2.98, 2.80), 'wall'), ((2.86, 2.62, 2.36, 2.10, 1.90), 'sea'), ((1.96, 1.75, 1.55, 1.30, 1.05, .80, .60), 'deep'))):
        b = 'Ring%d' % i; s.bone(b, (0, 0, 0)); T_ = [[vec(math.sin(a) * r, max(-.02, H(r) + w(a, r) * min(1, r / 2) * (0 if r > 3.4 else 1)) - .02 * (k == 0 and i > 0), math.cos(a) * r) for a in A] for k, r in enumerate(rs)]; s.rings(T_ + ([[p - [0, .09, 0] for p in q] for q in T_[::-1]] if i else []), m, cap0=False, cap1=False, bone=b)      # (with an underside, or there's no telling which side's up)
        r0, r1 = (rs[1], rs[-1]) if i else (3.12, 2.84)
        for k in range(5 + i):           # its arms of foam, winding in
            a0 = TAU * k / (5 + i) + i; L = 1.5 + .4 * rng.rand(); P = []
            for u in np.linspace(0, 1, 15):
                r = lerp(r0, r1, u); a = a0 + L * u; P.append(vec(math.sin(a) * r, H(r) + w(a, r) * min(1, r / 2) + .022, math.cos(a) * r))
            s.tube(P, [.006 + .052 * math.sin(math.pi * min(1, .08 + u)) for u in np.linspace(0, 1, 15)], 'foam', n=5, flat=(1.3, .45), bone=b)
        if i == 0:                       # what's coming over the side
            for k in range(26):
                a = TAU * k / 26 + rng.uniform(-.05, .05); q = lambda r, y, a=a: vec(math.sin(a) * r, y, math.cos(a) * r); s.tube([q(3.10, .92), q(3.25, .70), q(3.38, .34), q(3.50, .03)], [.05, .075, .07, .09], 'foam' if k % 2 else 'wall', n=5, flat=(1.2, .5), bone=b)
    return s


def eye():
    """The ball's at 0, .98 m across the front, looking up (+y). Two lids; a brow of warts round it."""
    s = Sculpt('Eye'); s.crease = 54; rng = np.random.RandomState(3); s.paint('ball', 'glaze', C(.93, .92, .80)); s.paint('lid', 'skin', C(.42, .20, .40)); s.paint('wart', 'skin', C(.64, .32, .52)); s.paint('dark', 'plain', C(.05, .02, .07), edge=0., brush=0.); s.paint('iris', 'glow', C(1, .72, .16), hot=C(1, .98, .70), cool=C(.92, .22, .10)); s.paint('volt', 'glow', C(.50, .92, 1), hot=C(1, 1, 1), cool=C(.36, .30, 1)); s.paint('vein', 'plain', C(.86, .34, .36), edge=0.); s.paint('wet', 'plain', C(1, 1, 1), edge=0., brush=0.)
    s.bone('Socket', (0, 0, 0)); s.bone('Ball', (0, 0, 0), 'Socket'); s.bone('Pupil', (0, 0, 0), 'Ball'); s.bone('LidA', (0, 0, 0), 'Socket'); s.bone('LidB', (0, 0, 0), 'Socket'); R_ = .80; on = lambda t_, a, r=R_: vec(math.sin(t_) * math.sin(a) * r, math.cos(t_) * r, math.sin(t_) * math.cos(a) * r); s.blob((0, 0, 0), R_, 'ball', n=26, k=14, bone='Ball')
    for i in range(16):                  # red veins, in from the edge
        a = TAU * i / 16 + rng.uniform(-.1, .1); s.tube([on(lerp(1.25, .74, u), a + .10 * math.sin(u * 7 + i), R_ * 1.004) for u in np.linspace(0, 1, 6)], [.016, .013, .012, .009, .006, .001], 'vein', n=4, flat=(1, .4), bone='Ball')
    s.rings([[on(t_, a, R_ * k) for a in np.linspace(0, TAU, 31)[:-1]] for t_, k in ((.66, 1.002), (.62, 1.018), (.36, 1.022), (.02, 1.024))], 'iris', cap0=False, bone='Ball'); s.tube([on(.655, a, R_ * 1.010) for a in np.linspace(0, TAU, 33)], .022, 'dark', n=5, bone='Ball')
    for k in range(9):                   # a storm for an iris
        a0 = TAU * k / 9; s.tube([on(lerp(.60, .22, u), a0 + 1.3 * u, R_ * 1.026) for u in np.linspace(0, 1, 8)], [.006, .020, .026, .024, .020, .014, .008, .001], 'dark' if k % 3 == 0 else 'volt' if k % 3 == 1 else 'iris', n=4, flat=(1, .4), bone='Ball')
    s.rings([[on(t_, a, R_ * 1.030) * [.34 + .0 * t_, 1, 1.45] for a in np.linspace(0, TAU, 25)[:-1]] for t_ in (.30, .16, .01)], 'dark', cap0=False, bone='Pupil'); s.blob(on(.34, .7, R_ * 1.03), (.070, .020, .055), 'wet', n=9, k=4, rot=(18, 0, -14), bone='Ball'); s.blob(on(.20, 3.6, R_ * 1.04), (.030, .012, .024), 'wet', n=7, k=3, bone='Ball')
    for sd, n in ((1, 'LidA'), (-1, 'LidB')):        # half a shell each, shut: they part along x
        L = lambda t_, q, r: vec(math.cos(q) * r, math.sin(q) * math.sin(t_) * r, sd * math.sin(q) * math.cos(t_) * r); s.rings([[L(t_, q, .860 + .012 * math.sin(q * 9 + t_ * 5)) for q in np.linspace(.0, math.pi, 19)] for t_ in np.linspace(math.pi / 2, -.35, 8)], 'lid', closed=False, cap0=False, cap1=False, bone=n); s.rings([[L(t_, q, .815) for q in np.linspace(0, math.pi, 19)][::-1] for t_ in np.linspace(math.pi / 2, -.35, 5)], 'dark', closed=False, cap0=False, cap1=False, bone=n); s.tube([L(math.pi / 2, q, .842) for q in np.linspace(.02, math.pi - .02, 17)], .046, 'wart', n=6, bone=n)
        for k in range(9):               # lashes: they're little arms
            q = lerp(.45, math.pi - .45, k / 8); p = L(math.pi / 2, q, .86); s.tube([p, p + [math.cos(q) * .10, .13, sd * .05], p + [math.cos(q) * .16, .19, sd * .17], p + [math.cos(q) * .15, .15, sd * .25]], [.032, .024, .016, .002], 'wart', n=5, bone=n)
        for k in range(12):
            q, t_ = rng.uniform(.35, math.pi - .35), rng.uniform(.1, 1.25); s.blob(L(t_, q, .865), rng.uniform(.03, .07), 'wart', n=7, k=4, bone=n)
    for k in range(20):
        a = TAU * k / 20; s.blob((math.sin(a) * .90, -.10 + .05 * math.sin(k * 2.2), math.cos(a) * .90), (.17, .13 + .04 * (k % 2), .15), 'lid' if k % 2 else 'wart', n=8, k=5, rot=(0, math.degrees(a), 0), bone='Socket')
    return s


def arm():
    """One of the six: straight up from 0, 4 m of it in nine lengths, its suckers on the side towards +z."""
    s = Sculpt('Arm'); s.crease = 56; s.paint('skin', 'skin', C(.46, .20, .42)); s.paint('back', 'skin', C(.30, .12, .34)); s.paint('cup', 'plain', C(.96, .72, .74)); s.paint('hole', 'plain', C(.50, .20, .34), edge=0.); s.paint('spot', 'glow', C(.50, .92, 1), hot=C(1, 1, 1), cool=C(.36, .30, 1)); N = 9; y = [4.0 * (1 - (1 - i / N) ** 1.15) for i in range(N + 1)]
    for i in range(N):
        s.bone('J%d' % i, (0, y[i], 0), 'J%d' % (i - 1) if i else None)
    r = lambda h: curve([(0, .30), (.8, .235), (1.8, .17), (2.8, .105), (3.6, .055), (4.0, .012)], h); W = chain([(0, q, 0) for q in y], ['J%d' % i for i in range(N)], soft=.5); s.rings([[(math.sin(a) * r(h) * 1.04, h, math.cos(a) * r(h) * (.80 if math.cos(a) > 0 else 1.0)) for a in np.linspace(0, TAU, 13)[:-1]] for h in np.linspace(0, 4.0, 30)], 'skin', bone=W); s.rings([[(math.sin(a) * r(h) * 1.0, h, -abs(math.cos(a)) * r(h) * 1.06 - .002) for a in np.linspace(-1.1, 1.1, 7)] for h in np.linspace(.05, 3.7, 20)], 'back', closed=False, cap0=False, cap1=False, bone=W)
    h, k = .25, 0
    while h < 3.75:
        q = r(h)
        for x in (-1, 1):
            p = vec(x * q * .42, h + (.05 * q if x > 0 else 0), q * .80); c = q * .34; s.tube([p - [0, 0, c * .4], p + [0, 0, c * .35], p + [0, 0, c * .62]], [c * .8, c, c * .92], 'cup', n=8, bone=W); s.blob(p + [0, 0, c * .62], (c * .52, c * .52, c * .12), 'hole', n=7, k=3, bone=W)
        if k % 3 == 1:
            s.blob((0, h, -q * 1.05), (q * .16, q * .22, q * .10), 'spot', n=7, k=4, bone=W)
        h += q * .86; k += 1
    return s


def column():
    """A temple's: fluted, 2.3 m, weed on it, and a bowl on top that lightning lives in."""
    s = Sculpt('Column'); s.crease = 34; rng = np.random.RandomState(2); s.paint('stone', 'marble', C(.80, .84, .82), color2=C(.94, .97, .94)); s.paint('old', 'stone', C(.58, .66, .64)); s.paint('weed', 'leaf', C(.16, .44, .36), color2=C(.34, .66, .44), veins=False); s.paint('coral', 'plain', C(.98, .46, .42)); s.paint('bronze', 'metal', C(.42, .62, .52)); s.paint('volt', 'glow', C(.50, .92, 1), hot=C(1, 1, 1), cool=C(.36, .30, 1)); s.box((0, .07, 0), (.72, .14, .72), 'old', bevel=.02); s.lathe([(.34, .14), (.36, .19), (.33, .25), (.29, .27)], 'stone', n=16)
    fl = lambda a, r: r * (1 - .075 * (.5 + .5 * math.cos(a * 12))); s.rings([[(math.sin(a) * fl(a, r), y, math.cos(a) * fl(a, r)) for a in np.linspace(0, TAU, 49)[:-1]] for y, r in ((.27, .275), (.9, .272), (1.5, .255), (1.92, .235))], 'stone'); s.lathe([(.235, 1.92), (.26, 1.95), (.24, 1.99), (.33, 2.09), (.35, 2.12)], 'stone', n=16); s.box((0, 2.16, 0), (.72, .09, .72), 'old', bevel=.015)
    for x in (-1, 1):
        for z in (-1, 1):                # its curls
            c = vec(x * .33, 2.05, z * .33); s.tube([c + vec(-x * .16 * k, .06, -z * .16 * k) for k in (1, .5)] + [c + vec(x * math.sin(a) * r * .7, math.cos(a) * r - .02, z * math.sin(a) * r * .7) for a, r in ((.4, .075), (1.6, .07), (2.9, .06), (4.2, .045), (5.6, .025))], [.030, .034, .034, .030, .026, .022, .016], 'stone', n=6)
    s.lathe([(.10, 2.20), (.24, 2.24), (.33, 2.36), (.36, 2.38), (.33, 2.39), (.22, 2.28), (.001, 2.26)], 'bronze', n=16); [s.sheet(lambda u, v, a=a, h=h, L=L: vec(0, h - L * v, 0) + vec(math.cos(a), 0, -math.sin(a)) * ((u - .5) * .07 * (1 - .6 * v) + .03 * math.sin(v * 9 + a)) + vec(math.sin(a), 0, math.cos(a)) * (.232 + .030 * min(1, v * 3) + .012 * math.sin(v * 5)), 1, 6, .010, 'weed') for a, h, L in ((.6, 1.9, .9), (1.0, 1.95, .6), (3.4, 1.9, 1.1), (4.9, 1.5, .7), (2.2, .9, .6))]; c = vec(.24, .55, .18); [s.tube([c, c + [.07 * math.cos(k), .10, .08 * math.sin(k)], c + [.13 * math.cos(k), .22, .14 * math.sin(k)]], [.030, .024, .016], 'coral', n=5) for k in (.2, 1.2, 2.3)]
    return s


def ball():
    """Lightning, staying put."""
    s = Sculpt('Spark'); rng = np.random.RandomState(1); s.paint('volt', 'glow', C(.50, .92, 1), hot=C(1, 1, 1), cool=C(.36, .30, 1)); s.blob((0, 0, 0), .13, 'volt', n=10, k=7)
    for k in range(9):
        d = rng.normal(size=3); d /= np.linalg.norm(d); e = rng.normal(size=3) * .07; s.tube([d * .10, d * .20 + e, d * .28 - e * .6, d * .40 + e * .3], [.030, .022, .014, .001], 'volt', n=4)
    return s


def gulf():
    """What opens under each of them. 2 m across."""
    s = Sculpt('Gulf'); s.paint('sea', 'glaze', C(.07, .20, .34), color2=C(.18, .44, .56)); s.paint('dark', 'plain', C(.03, .05, .12), edge=0., brush=0.); s.paint('foam', 'plain', C(.88, .97, .98), brush=.06); A = np.linspace(0, TAU, 33)[:-1]; s.rings([[(math.sin(a) * r * (1 + .05 * math.sin(3 * a)), y, math.cos(a) * r * (1 + .05 * math.sin(3 * a))) for a in A] for r, y in ((1.05, 0), (.98, .12), (.80, .11), (.55, .05), (.36, .02))], 'sea', cap0=False, cap1=False); s.rings([[(math.sin(a) * r, y, math.cos(a) * r) for a in A] for r, y in ((.42, .022), (.01, .020))], 'dark', cap0=False)
    for k in range(6):
        a0 = TAU * k / 6; s.tube([(math.sin(a0 + 1.7 * u) * r, curve([(.36, .05), (.55, .08), (.80, .14), (.98, .15)], r), math.cos(a0 + 1.7 * u) * r) for u, r in ((u, lerp(.98, .38, u)) for u in np.linspace(0, 1, 11))], [.006 + .040 * math.sin(math.pi * min(1, .1 + u)) for u in np.linspace(0, 1, 11)], 'foam', n=4, flat=(1.3, .5))
    return s


def geyser():
    """And what comes up out of it: 4.4 m of sea twisted like a rope, with lightning down the middle."""
    s = Sculpt('Geyser'); s.paint('sea', 'glaze', C(.12, .34, .50), color2=C(.36, .72, .78)); s.paint('foam', 'plain', C(.90, .98, .98), brush=.06); s.paint('volt', 'glow', C(.50, .92, 1), hot=C(1, 1, 1), cool=C(.36, .30, 1)); R_ = lambda v: curve([(0, .74), (.12, .50), (.5, .42), (.8, .52), (1, .80)], v)
    for k in range(6):
        s.tube([(math.sin(TAU * (k / 6 + .9 * v)) * R_(v), 4.4 * v, math.cos(TAU * (k / 6 + .9 * v)) * R_(v)) for v in np.linspace(0, 1, 22)] + [(math.sin(TAU * (k / 6 + .98)) * 1.15, 4.35, math.cos(TAU * (k / 6 + .98)) * 1.15), (math.sin(TAU * (k / 6 + 1.03)) * 1.35, 4.05, math.cos(TAU * (k / 6 + 1.03)) * 1.35)], [.20 - .04 * math.sin(math.pi * v) for v in np.linspace(0, 1, 22)] + [.12, .01], 'foam' if k % 3 == 0 else 'sea', n=6, flat=(1, .6))
    for k in range(3):
        a = TAU * k / 3 + .5; s.tube([(math.sin(a + .9 * v) * (.62 + .20 * (-1) ** i), 4.3 * v, math.cos(a + .9 * v) * (.62 + .20 * (-1) ** i)) for i, v in enumerate(np.linspace(0, 1, 11))], [.001, .05, .055, .06, .06, .055, .06, .05, .05, .04, .001], 'volt', n=4)
    return s


def plug():
    s = Sculpt('Plug'); s.paint('rubber', 'plain', C(.14, .14, .18)); s.paint('steel', 'metal', C(.82, .86, .92)); s.lathe([(.20, 0), (.24, .04), (.27, .17), (.31, .18), (.31, .23), (.08, .25), (.001, .25)], 'rubber', n=16); s.tube([(math.sin(a) * .07, .30 + math.cos(a) * .07, 0) for a in np.linspace(0, TAU, 13)], .018, 'steel', n=5)
    for k in range(9):
        c = vec(0, .42 + .125 * k, 0); s.tube([c + (vec(math.sin(a) * .045, math.cos(a) * .075, 0) if k % 2 else vec(0, math.cos(a) * .075, math.sin(a) * .045)) for a in np.linspace(0, TAU, 11)], .015, 'steel', n=5)
    return s


def crab():
    """x to its right, z ahead. 0.6 m across the claws."""
    s = Sculpt('Crab'); s.paint('shell', 'glaze', C(.96, .36, .22)); s.paint('pale', 'plain', C(1, .78, .58)); s.paint('dark', 'plain', C(.05, .04, .07), edge=0.); s.paint('white', 'plain', C(1, 1, 1)); s.bone('Body', (0, .16, 0)); s.blob((0, .19, 0), (.20, .105, .145), 'shell', n=14, k=7, bone='Body'); s.blob((0, .155, .02), (.165, .07, .13), 'pale', n=12, k=5, bone='Body'); [s.blob((x, .275 - abs(x) * .3, -.02 + .04 * k), .018, 'pale', n=6, k=3, bone='Body') for k, x in enumerate((-.07, .02, .09))]; s.tube([(-.05, .165, .155), (0, .150, .163), (.05, .165, .155)], .007, 'dark', n=4, bone='Body')
    for x, n in ((1, 'R'), (-1, 'L')):
        s.bone('Eye' + n, (x * .055, .27, .10), 'Body'); s.tube([(x * .055, .25, .10), (x * .070, .36, .11)], .013, 'shell', n=5, bone='Eye' + n); s.blob((x * .072, .385, .115), .036, 'white', n=8, k=6, bone='Eye' + n); s.blob((x * .072, .388, .146), .017, 'dark', n=6, k=4, bone='Eye' + n); s.bone('Claw' + n, (x * .17, .19, .09), 'Body'); s.bone('Nip' + n, (x * .30, .37, .14), 'Claw' + n); s.tube([(x * .17, .19, .09), (x * .27, .23, .13), (x * .29, .32, .14)], [.030, .032, .036], 'shell', n=7, bone='Claw' + n); s.tube([(x * .29, .32, .14), (x * .325, .40, .14), (x * .315, .50, .14), (x * .275, .56, .14)], [.045, .062, .045, .004], 'shell', n=8, flat=(1, .7), bone='Claw' + n); s.tube([(x * .285, .36, .14), (x * .245, .43, .14), (x * .255, .52, .14)], [.034, .034, .003], 'pale', n=7, flat=(1, .7), bone='Nip' + n)
        for k in range(3):
            b = 'Leg%s%d' % (n, k); o = vec(x * .165, .15, .05 - .075 * k); s.bone(b, o, 'Body'); s.tube([o, o + [x * .12, .06, -.02 * k], o + [x * .19, -.03, -.03 * k], o + [x * .205, -.15, -.03 * k]], [.020, .021, .016, .004], 'shell', n=6, bone=b)
    return s


def make(shelf):
    shelf.put(bowl(), texels=384, ground=None); shelf.put(eye(), texels=384, ground=None, apart=True); shelf.put(arm(), texels=256, ground=None); shelf.put(column(), texels=256); shelf.put(ball(), texels=48, ground=None); shelf.put(gulf(), texels=96, ground=None); shelf.put(geyser(), texels=128, ground=None); shelf.put(plug(), texels=64, ground=None); shelf.put(crab(), texels=128)


def sounds(desk):
    whirl = lambda d: moving(d, [(0, 80), (.5, 240), (1, 90)], [(0, 700), (.5, 2400), (1, 800)]) * (1 + .4 * np.sin(span(d) * 3.1 * TAU)) * env(d, (0, 0), (.6, 1), (d - .8, .9), (d, 0)); desk.put('Whirl', whirl(6.0), .12); wash = lambda d: moving(d, [(0, 160), (.1, 500), (1, 200)], [(0, 2600), (.1, 8000), (1, 1500)]) * env(d, (0, 0), (.04, 1), (d * .4, .5), (d, 0)); desk.put('Rise', lay((0, wash(.8), 1), (0, throat(.5, [(0, 60), (1, 110)], 'oo', breath=.6, size=2) * env(.5, (0, 0), (.1, 1), (.5, 0)), .7)), .13)
    desk.put('Set', room(lay((0, thump(.6, 58, .10, 2.4), 1.4), (0, hiss(.25, 120, 1400) * fall(.25, .07), 1), (.02, bell(380, .2, (1, 1.7, 2.6), half=.03), .5)), .8, .3), .19); desk.put('Open', room(lay((0, moving(1.0, [(0, 200), (1, 500)], [(0, 900), (1, 2600)]) * env(1.0, (0, 0), (.3, 1), (1.0, 0)), .5), (.1, sum(tone(1.5, (0, f), (.3, f * 1.5), (1, f * 1.41), shake=.01) for f in (55, 82, 110)) * env(1.5, (0, 0), (.4, 1), (1.5, 0)), .8)), 1.4, .5), .18)
    buzz = lambda d, f: (np.sign(np.sin(span(d) * f * TAU)) * .45 + noise(d) * .4) * (np.abs(np.sin(span(d) * 43 * TAU)) > .3); desk.put('Arc', lay((0, buzz(.35, 130) * env(.35, (0, 0), (.01, 1), (.35, 0)), 1), (0, hiss(.05, 1500, 11000) * fall(.05, .012), .8)), .12); desk.put('Slap', room(lay((0, wash(1.0), 1.2), (0, thump(.7, 48, .13, 2.6), 1.5), (0, hiss(.04, 600, 7000) * fall(.04, .01), 1.3)), .9, .3), .22); desk.put('Suck', moving(1.5, [(0, 60), (1, 300)], [(0, 400), (1, 2600)]) * (1 + .5 * np.sin(np.cumsum(np.linspace(2, 14, len(span(1.5)))) / len(span(1.5)) * 1.5 * TAU)) * env(1.5, (0, 0), (1.2, 1), (1.5, .6)), .15)
    desk.put('Spouts', room(lay((0, thump(1.4, 36, .3, 3), 1.7), (0, hiss(.09, 900, 12000) * fall(.09, .02), 1.2), (0, wash(2.0), 1.3), (.05, buzz(1.1, 90) * env(1.1, (0, 0), (.02, 1), (1.1, 0)), .7), (.3, moving(1.8, [(0, 50), (1, 36)], [(0, 1500), (1, 240)]) * fall(1.8, .5), 1.2)), 1.9, .45), .30); desk.put('Plug', lay((0, tone(.14, (0, 150), (1, 620)) * env(.14, (0, 0), (.03, 1), (.14, 0)), 1.4), (.08, hiss(.08, 400, 4000) * fall(.08, .02), .8)), .18)
    glug = lambda f: tone(.16, (0, f), (.5, f * .7), (1, f * 1.5)) * env(.16, (0, 0), (.04, 1), (.16, 0)); desk.put('Drain', lay((0, moving(1.7, [(0, 200), (1, 500)], [(0, 3000), (1, 1400)]) * env(1.7, (0, 0), (.2, .7), (1.4, .8), (1.7, 0)), .7), *[(.10 * i + .012 * i * i, glug(170 + 21 * i), .9) for i in range(9)], (1.45, lay((0, throat(.35, [(0, 90), (1, 210)], 'oo', breath=.7, size=1.2) * env(.35, (0, 0), (.1, 1), (.35, 0)), 1)), .9)), .17)
    kick = thump(.18, 62, .04, 3.4); hat = hiss(.05, 5000, 12000) * fall(.05, .012); stab = lambda fs: sum(np.sign(np.sin(span(.13) * f * TAU)) for f in fs) / len(fs) * env(.13, (0, 0), (.005, 1), (.13, 0)); L = []
    for b in range(6):                   # six beats, for two
        q = .25 * b; L += [(q, kick, 1.2), (q + .125, hat, .5)]
    for q, f in ((0, 392), (.1875, 392), (.375, 466), (.5625, 392), (.75, 523), (.9375, 466), (1.125, 349), (1.3125, 392)):
        L.append((q, stab((f, f * 1.5)), .35))
    desk.put('Crabs', lay(*L), .13)
