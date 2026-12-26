"""Skyfall Leviathan. A rock with a lighthouse on it, a keeper, and the mast of a wreck sticking out of the water behind: and all three of them belong
to the same fish. She's an angler. The lighthouse is the bait."""
from psxkit.shop import *

NAME = 'SkyfallLeviathan'
STALK = [(0, 1.38, .10), (0, 2.00, .15), (0, 2.52, .60), (0, 2.58, 1.22), (0, 2.22, 1.72)]
ISLE = vec(0, 2.05, 1.80)


def fish():
    """x to her right, z ahead. 0 is the waterline when she's up: what's under it is under it."""
    s = Sculpt('Fish'); s.crease = 50; rng = np.random.RandomState(21)
    s.paint('hide', 'skin', C(.30, .20, .38)); s.paint('skinB', 'skin', C(.42, .28, .46)); s.paint('pale', 'skin', C(.72, .58, .66)); s.paint('gum', 'plain', C(.62, .16, .28)); s.paint('maw', 'plain', C(.16, .04, .10), edge=0.); s.paint('tooth', 'glaze', C(.95, .96, .80)); s.paint('volt', 'glow', C(.42, 1, .82), hot=C(.92, 1, .96), cool=C(.10, .46, .62)); s.paint('fin', 'leaf', C(.46, .22, .46), color2=C(.80, .36, .50), veins=False); s.paint('shellA', 'stone', C(.80, .78, .70), crack=0.); s.paint('weed', 'leaf', C(.18, .42, .30), color2=C(.34, .58, .34), veins=False)
    s.paint('rock', 'stone', C(.42, .40, .48)); s.paint('grass', 'foliage', C(.34, .56, .34)); s.paint('white', 'plain', C(.96, .94, .90), brush=.08); s.paint('red', 'glaze', C(.86, .20, .20)); s.paint('iron', 'metal', C(.18, .20, .26)); s.paint('lamp', 'glow', C(1, .90, .52), hot=C(1, 1, .92), cool=C(1, .66, .28)); s.paint('oak', 'wood', C(.48, .34, .28)); s.paint('sail', 'cloth', C(.78, .74, .68)); s.paint('oil', 'cloth', C(1, .78, .16)); s.paint('fur', 'fur', C(.52, .38, .30)); s.paint('dark', 'plain', C(.06, .05, .08), edge=0.); s.paint('rope', 'rope', C(.82, .72, .52))
    s.bone('Fish', (0, 0, 0)); s.bone('Jaw', (0, -.02, -.85), 'Fish'); s.bone('Tongue', (0, -.20, -.40), 'Jaw')
    along(s, [(-2.45, .22, .28, .30, .34), (-2.05, .28, .72, .62, .72), (-1.45, .36, 1.18, .98, .95), (-.80, .42, 1.46, 1.10, .72), (-.10, .46, 1.50, .98, .36), (.45, .50, 1.32, .72, .22), (.80, .52, 1.05, .42, .16), (.98, .52, .72, .20, .10)], 'hide', n=22, bone='Fish'); along(s, [(-1.5, .32, .9, .10, .80), (-.80, .30, 1.30, .10, .50), (0, .30, 1.30, .10, .34), (.55, .34, 1.10, .08, .20), (.88, .36, .78, .06, .10)], 'maw', n=16, bone='Fish')
    along(s, [(-1.25, -.22, .90, .10, .60), (-.70, -.28, 1.30, .12, .62), (0, -.34, 1.44, .10, .58), (.55, -.32, 1.34, .10, .46), (.95, -.26, 1.05, .10, .32), (1.18, -.18, .70, .08, .18)], 'skinB', n=20, bone='Jaw'); s.sheet(lambda u, v: vec((u - .5) * 2.2 * math.sin(math.pi * min(1, .25 + .62 * (1 - v))) , -.23 + .05 * math.cos((u - .5) * 3), lerp(-.8, .98, v)), 8, 6, .02, 'gum', bone='Jaw'); s.blob((0, -.17, .10), (.52, .10, .72), 'pale', n=12, k=5, bone='Tongue')
    R1 = lambda a: vec(math.sin(a) * 1.28, .30, .04 + math.cos(a) * .90); R2 = lambda a: vec(math.sin(a) * 1.30, -.25, .16 + math.cos(a) * .98)
    s.tube([R1(a) for a in np.linspace(-1.75, 1.75, 19)], .085, 'pale', n=6, bone='Fish'); s.tube([R2(a) for a in np.linspace(-1.75, 1.75, 19)], .095, 'pale', n=6, bone='Jaw')
    for k, a in enumerate(np.linspace(-1.55, 1.55, 15)):
        L = .30 + .24 * abs(math.sin(k * 2.3)) + (.14 if k % 5 == 2 else 0); p = R1(a); o = vec(math.sin(a), 0, math.cos(a)); s.tube([p, p + o * .05 - [0, L * .55, 0], p - o * .03 - [0, L, 0]], [.052, .036, .002], 'tooth', n=5, bone='Fish'); p = R2(a + .10); L = .34 + .26 * abs(math.sin(k * 1.7 + 1)) + (.18 if k % 6 == 1 else 0); s.tube([p, p + o * .06 + [0, L * .55, 0], p - o * .02 + [0, L, 0]], [.056, .038, .002], 'tooth', n=5, bone='Jaw')
    # small eyes, a long way apart, that don't agree
    for x, n in ((1, 'EyeR'), (-1, 'EyeL')):
        e = vec(x * .92, 1.08, .34); s.bone(n, e, 'Fish'); s.blob(e, .165, 'pale', n=12, k=7, bone='Fish'); s.blob(e + [x * .045, .02, .060], .135, 'volt', n=12, k=7, bone=n); s.blob(e + [x * .085, .02, .165], (.050, .062, .036), 'dark', n=8, k=5, bone=n); s.blob(e + [x * .01, .11, .02], (.185, .080, .185), 'hide', n=11, k=5, rot=(-14, 0, -x * 20), bone='Fish')
    for i in range(34):                  # warts, barnacles, and lights along her sides
        a, z = rng.uniform(-1.4, 1.4), rng.uniform(-1.9, .5); hx = curve([(-2.05, .72), (-1.45, 1.18), (-.80, 1.46), (-.10, 1.50), (.45, 1.32), (.80, 1.05)], z); up = curve([(-2.05, .62), (-1.45, .98), (-.80, 1.10), (-.10, .98), (.45, .72), (.80, .42)], z); k = (abs(math.sin(a)) ** 2.3 + abs(math.cos(a)) ** 2.3) ** (-1 / 2.3); p = vec(math.sin(a) * k * hx, .40 + math.cos(a) * k * up, z); r = rng.uniform(.03, .09)
        if i % 3 == 0:
            s.tube([p - vec(p[0], p[1] - .4, 0) * .03, p + vec(p[0], p[1] - .4, 0) * .06], [r * 1.1, r * .55], 'shellA', n=7, bone='Fish')
        else:
            s.blob(p, (r, r, r), 'volt' if i % 3 == 1 and abs(a) > .8 else 'skinB', n=7, k=4, bone='Fish')
    for x, n in ((1, 'FinR'), (-1, 'FinL')):
        o = vec(x * 1.36, .10, -.95); s.bone(n, o, 'Fish'); s.sheet(lambda u, v, x=x, o=o: o + vec(x * v * (.95 - .30 * u), .10 + .10 * math.sin(v * 3) - .22 * u * v, lerp(.24, -.55, u) * (1 + .5 * v) + .05 * math.sin(u * 19) * v), 8, 4, .030, 'fin', bone=n); [s.tube([o + [0, .05, lerp(.22, -.50, u)], o + vec(x * (.97 - .30 * u), .12 - .22 * u, lerp(.24, -.55, u) * 1.5)], [.040, .012], 'skinB', n=5, bone=n) for u in (0, .33, .66, 1)]
    s.bone('Back', (0, 1.25, -1.3), 'Fish'); s.sheet(lambda u, v: vec(.04 * math.sin(u * 9), 1.02 - .34 * u + v * (.52 - .10 * u) * (.7 + .3 * abs(math.cos(u * 11))), lerp(-.95, -2.20, u) - .16 * v), 12, 2, .025, 'fin', bone='Back')
    # what's left of a ship that came to look at the light
    m0 = vec(-.55, 1.15, -.85); s.bone('Mast', m0, 'Fish'); top = m0 + vec(-.34, 1.95, -.38); s.tube([m0 - [0, .3, 0], lerp(m0, top, .5), top], [.085, .070, .045], 'oak', n=8, bone='Mast'); y0 = lerp(m0, top, .70); s.tube([y0 + [-.72, .16, .06], y0 + [.62, -.14, -.05]], [.036, .040], 'oak', n=6, bone='Mast'); s.sheet(lambda u, v: y0 + vec(lerp(-.66, .54, u), lerp(.14, -.12, u) - v * (.72 - .30 * abs(math.sin(u * 8 + 1)) - .15 * u), .05 + .16 * math.sin(math.pi * u) * v), 10, 4, .012, 'sail', bone='Mast'); [s.tube([lerp(m0, top, .95), y0 + [x, .14 - .24 * (x + .66), .04]], .008, 'rope', n=3, bone='Mast') for x in (-.62, .5)]; s.tube([(q[0], q[1], q[2]) for q in (lerp(m0, top, .5) + [0, 0, .07], m0 + [.35, .28, .55], m0 + [.60, .02, .86])], .010, 'rope', n=3, bone='Mast')
    with s.at(lerp(m0, top, .84), (11, 0, 10)):
        s.lathe([(.05, -.02), (.15, 0), (.19, .20), (.17, .20), (.13, .02)], 'oak', n=9, bone='Mast')
    for i in range(9):
        a = rng.uniform(-1.2, 1.2); p = vec(math.sin(a) * 1.3, .75, rng.uniform(-1.5, .1)); s.sheet(lambda u, v, p=p, a=a: p + vec(math.sin(a) * .16 * v + (u - .5) * .07 * (1 - .5 * v), -.60 * v + .10, .03 * math.sin(v * 9)), 1, 5, .010, 'weed', bone='Fish')
    # the stalk; and at the end of it, what you were meant to see
    for k in range(4):
        s.bone('Stalk%d' % k, STALK[k], 'Fish' if k == 0 else 'Stalk%d' % (k - 1))
    s.tube(bend(STALK, 14), [.150, .125, .105, .092, .084, .078, .074, .070, .068, .066, .066, .070, .080, .095, .12], 'skinB', n=9, bone=chain(STALK, ['Stalk0', 'Stalk1', 'Stalk2', 'Stalk3'], root='Fish')); I = ISLE; s.bone('Isle', I + [0, .15, -.08], 'Stalk3')
    rr = lambda a, k: 1 + .10 * math.sin(3 * a + k) + .08 * math.sin(5 * a + 2 * k); lay_ = lambda y, r, k: [I + vec(math.sin(a) * r * rr(a, k), y + .03 * math.sin(4 * a + k), math.cos(a) * r * .92 * rr(a, k)) for a in np.linspace(0, TAU, 19)[:-1]]; s.rings([lay_(y, r, k) for y, r, k in ((-.42, .10, 0), (-.33, .36, 0), (-.16, .56, 0), (0, .70, .5), (.09, .72, .9), (.17, .58, 1.2), (.25, .44, 1.4), (.28, .02, 1.4))], ['volt', 'pale', 'rock', 'rock', 'rock', 'rock', 'grass'], bone='Isle'); [s.tube([I + [math.sin(a) * .30, -.32, math.cos(a) * .28], I + [math.sin(a) * .40, -.52, math.cos(a) * .37], I + [math.sin(a + .3) * .36, -.74, math.cos(a + .3) * .34]], [.028, .020, .004], 'pale', n=5, bone='Isle') for a in np.linspace(.3, TAU, 8)[:-1]]; [s.blob(I + [math.sin(a) * .60, .14, math.cos(a) * .54], (.13, .11, .12), 'rock', n=6, k=4, rot=(20 * i, 40 * i, 0), bone='Isle') for i, a in enumerate((.9, 2.1, 3.6, 4.9))]
    L = I + vec(-.12, .24, -.06)
    with s.at(L):
        for i, (y0_, y1, r0, r1) in enumerate(((0, .20, .175, .160), (.20, .40, .160, .145), (.40, .60, .145, .130), (.60, .78, .130, .118))):
            s.lathe([(r0, y0_), (r1, y1)], 'red' if i % 2 else 'white', n=14, cap0=i == 0, cap1=i == 3, bone='Isle')
        s.lathe([(.118, .78), (.185, .80), (.185, .825), (.10, .83)], 'iron', n=14, bone='Isle'); [s.tube([(math.sin(a) * .172, .82, math.cos(a) * .172), (math.sin(a) * .172, .905, math.cos(a) * .172)], .007, 'iron', n=3, bone='Isle') for a in np.linspace(0, TAU, 11)[:-1]]; s.tube([(math.sin(a) * .172, .905, math.cos(a) * .172) for a in np.linspace(0, TAU, 15)], .008, 'iron', n=3, bone='Isle'); [s.tube([(math.sin(a) * .098, .83, math.cos(a) * .098), (math.sin(a) * .098, 1.01, math.cos(a) * .098)], .009, 'iron', n=3, bone='Isle') for a in np.linspace(0, TAU, 7)[:-1]]; s.lathe([(.125, 1.0), (.115, 1.03), (.05, 1.12), (.018, 1.14), (.018, 1.20), (.001, 1.23)], 'red', n=12, bone='Isle'); s.box((.02, .085, .166), (.075, .15, .02), 'oak', bevel=.004, bone='Isle'); [s.box((0, y, z), (.036, .055, .02), 'dark', bone='Isle') for y, z in ((.48, .138), (.68, .123))]
    s.bone('Lamp', L + [0, .92, 0], 'Isle'); s.blob(L + [0, .92, 0], (.066, .078, .066), 'lamp', n=9, k=6, bone='Lamp'); s.bone('Beam', L + [0, .92, 0], 'Isle'); [s.tube([L + [0, .92, 0], L + [0, .92, z * 1.6]], [.030, .17], 'lamp', n=9, flat=(1, .45), cap1=False, bone='Beam') for z in (1, -1)]
    # the keeper: an otter in oilskins, with a rod. (He's been here for years.)
    K = I + vec(.36, .20, .26); s.bone('Keeper', K, 'Isle'); s.bone('KHead', K + [0, .235, .01], 'Keeper'); s.bone('KRod', K + [.05, .16, .06], 'Keeper'); s.loft([(K, .085, .080), (K + [0, .10, 0], .080, .072), (K + [0, .20, 0], .052, .048), (K + [0, .22, 0], .03, .03)], 'oil', n=10, bone='Keeper'); s.blob(K + [0, .265, .012], (.052, .050, .055), 'fur', n=9, k=6, bone='KHead'); s.blob(K + [0, .253, .058], (.030, .022, .026), 'white', n=7, k=4, bone='KHead'); s.blob(K + [0, .262, .084], .009, 'dark', n=5, k=3, bone='KHead'); [s.blob(K + [x * .022, .284, .056], .0075, 'dark', n=5, k=3, bone='KHead') for x in (1, -1)]; s.loft([(K + [0, .292, -.008], .082, .092), (K + [0, .300, -.006], .060, .062), (K + [0, .345, 0], .044, .046), (K + [0, .355, 0], .01, .01)], 'oil', n=11, bone='KHead'); [s.tube([K + [x * .055, .175, 0], K + [x * .07, .14, .05], K + [.045 + x * .02, .155, .085]], [.026, .024, .018], 'oil', n=6, bone='Keeper') for x in (1, -1)]; [s.tube([K + [x * .04, .02, .05], K + [x * .045, .00, .13]], [.026, .024], 'oil', n=6, bone='Keeper') for x in (1, -1)]; e = K + vec(.16, .46, .46); s.tube([K + [.045, .14, .06], lerp(K + [.045, .14, .06], e, .5) + [0, .02, 0], e], [.009, .007, .004], 'oak', n=4, bone='KRod'); s.tube([e, e - [0, .62, -.02]], .0035, 'white', n=3, bone='KRod')
    return s


def sea():
    """Three rings of it and a middle: each goes up and down by itself."""
    s = Sculpt('Sea'); s.crease = 40; rng = np.random.RandomState(4); s.paint('deep', 'glaze', C(.10, .22, .42), color2=C(.22, .44, .64)); s.paint('mid', 'glaze', C(.14, .32, .54), color2=C(.34, .60, .76)); s.paint('foam', 'plain', C(.90, .96, 1), brush=.06)
    n = 40; A = np.linspace(0, TAU, n + 1)[:-1]
    for i, (r0, r1, m) in enumerate(((.02, 1.62, 'deep'), (1.50, 2.36, 'mid'), (2.24, 3.02, 'deep'), (2.90, 3.62, 'mid'))):
        b = 'Swell%d' % i; s.bone(b, (0, 0, 0)); w = lambda a, r, i=i: .050 * math.sin(a * (5 + 2 * i) + i) + .035 * math.sin(a * (9 + i) - r * 5); rs = [[vec(math.sin(a) * r, .10 + (w(a, r) + .10 * math.sin(math.pi * k) * (1 if i else .3)) * (0 if r < .1 else 1), math.cos(a) * r) for a in A] for k, r in ((k, lerp(r0, r1, k)) for k in np.linspace(0, 1, 5))]; edge = [vec(math.sin(a) * (r1 + .05), -.06, math.cos(a) * (r1 + .05)) for a in A]; s.rings(rs + [edge], m, cap0=False, cap1=False, bone=b)
        for j in range(5 + 4 * i):       # white horses
            a = TAU * j / (5 + 4 * i) + rng.uniform(0, .3); r = lerp(r0, r1, .55) if i else rng.uniform(.6, 1.3); L = .22 + .14 * rng.rand(); P = lambda u, a=a, r=r, L=L: vec(math.sin(a + (u - .5) * L * 2 / max(r, .5)) * r, .13 + w(a, r) + .10 * (1 if i else .3), math.cos(a + (u - .5) * L * 2 / max(r, .5)) * r); s.tube([P(u) for u in np.linspace(0, 1, 6)], [.004, .030, .044, .040, .026, .004], 'foam', n=5, flat=(1, .55), bone=b)
    return s


def crown():
    """A great deal of water, going up and falling outwards. 2 m across at the foot, 3.4 m tall."""
    s = Sculpt('Crown'); rng = np.random.RandomState(8); s.paint('water', 'glaze', C(.22, .46, .72), color2=C(.60, .84, .94)); s.paint('foam', 'plain', C(.93, .98, 1), brush=.05)
    for k in range(34):                  # tongues of it, short ones outside and long ones in, no two alike; and drops on their way off the ends
        a = TAU * k / 34 + rng.uniform(-.06, .06); far = k % 2; H = rng.uniform(.8, 1.7) if far else rng.uniform(1.6, 3.3); o = vec(math.sin(a), 0, math.cos(a)); c = vec(math.cos(a), 0, -math.sin(a)); q = 1.02 if far else .84; b = rng.uniform(-.22, .22); out = rng.uniform(.7, 1.15) * (1.15 if far else .85); P = [o * q, o * (q + .05) + c * b * .2 + [0, .33 * H, 0], o * (q + .16 * out) + c * b * .5 + [0, .70 * H, 0], o * (q + .42 * out) + c * b * .8 + [0, .96 * H, 0], o * (q + .74 * out) + c * b + [0, .94 * H, 0], o * (q + .98 * out) + c * b * 1.1 + [0, .76 * H, 0]]; w = rng.uniform(.75, 1.15); s.tube(bend(P, 9), [x * w for x in (.20, .165, .135, .115, .10, .092, .082, .066, .040, .002)], ('water', 'foam', 'water', 'water', 'foam')[k % 5], n=6, flat=(1.1, .65)); e = P[4]; s.tube([e, e + o * .13 + [0, .15, 0], e + o * .20 + [0, .17, 0]], [.05, .032, .045], 'foam', n=5)
    [s.blob((math.sin(a) * 1.12, .10, math.cos(a) * 1.12), (.40, .17, .34), 'foam', n=8, k=4, rot=(0, math.degrees(a), 0)) for a in np.linspace(0, TAU, 15)[:-1]]; return s


def shadow():
    s = Sculpt('Shadow'); s.paint('dark', 'plain', C(.05, .04, .10), edge=0., brush=0.); s.rings([[(math.sin(a) * (1 + .05 * math.sin(3 * a)) * k, y, math.cos(a) * (1.1 + .05 * math.sin(4 * a)) * k) for a in np.linspace(0, TAU, 29)[:-1]] for k, y in ((1, 0), (.96, .012), (.02, .014))], 'dark', cap0=False); return s


def make(shelf):
    shelf.put(fish(), texels=768, ground=None, free=('Beam', 'KRod')); shelf.put(sea(), texels=256, ground=None); shelf.put(crown(), texels=128, ground=None); shelf.put(shadow(), texels=16, ground=None)


def sounds(desk):
    desk.put('Sea', moving(5.0, [(0, 90), (.3, 260), (.6, 110), (1, 200)], [(0, 900), (.3, 3400), (.6, 1100), (1, 2400)]) * env(5.0, (0, 0), (.8, 1), (2.0, .5), (3.2, .9), (5.0, 0)), .10); horn = sum(tone(1.3, 116 * k, shake=.004) / k ** 1.3 for k in (1, 2, 3, 4, 5)) * env(1.3, (0, 0), (.12, 1), (1.0, .9), (1.3, 0)); desk.put('Horn', room(horn, 1.6, .5), .13); desk.put('Bell', room(lay((0, bell(660, 1.2, (1, 2.0, 2.76, 4.1), half=.30), 1), (.42, bell(660, 1.2, (1, 2.0, 2.76, 4.1), half=.30), .8)), 1.0, .3), .09)
    desk.put('Swell', room(moving(2.2, [(0, 30), (1, 60)], [(0, 200), (1, 900)]) * env(2.2, (0, 0), (1.8, 1), (2.2, .4)), 1.0, .4), .18); desk.put('Roar', room(lay((0, throat(1.7, [(0, 52), (.25, 84), (.6, 74), (1, 40)], 'ah', to='oh', breath=.55, size=2.4) * env(1.7, (0, 0), (.15, 1), (1.2, .9), (1.7, 0)), 1.2), (0, moving(1.7, [(0, 60), (1, 90)], [(0, 500), (.3, 1500), (1, 400)]) * env(1.7, (0, 0), (.2, .7), (1.7, 0)), 1)), 1.4, .4), .22)
    wash = lambda d: moving(d, [(0, 160), (.1, 500), (1, 200)], [(0, 2600), (.1, 9000), (1, 1500)]) * env(d, (0, 0), (.04, 1), (d * .4, .6), (d, 0)); desk.put('Splash', room(lay((0, wash(1.5), 1.2), (0, thump(.7, 52, .14, 2.6), 1.3)), .9, .3), .20); desk.put('Crash', room(lay((0, wash(2.2), 1.3), (0, thump(1.3, 34, .28, 3), 1.7), (.02, hiss(.1, 800, 10000) * fall(.1, .03), 1.2), (.35, wash(1.6), .6)), 1.6, .4), .28)
    desk.put('Fall', lay((0, tone(1.2, (0, 900), (1, 190), shake=.01) * env(1.2, (0, 0), (.2, .5), (1.2, 1)), .35), (0, moving(1.2, [(0, 200), (1, 500)], [(0, 1000), (1, 5200)]) * env(1.2, (0, 0), (1.1, 1), (1.2, 0)), 1)), .14); desk.put('Gulp', lay((0, thump(.4, 95, .09, 2.2), 1.3), (.02, tone(.24, (0, 300), (1, 90)) * fall(.24, .08), .8), (0, hiss(.05, 600, 5000) * fall(.05, .012), .9)), .22); desk.put('Pop', lay((0, tone(.12, (0, 220), (1, 760)) * env(.12, (0, 0), (.03, 1), (.12, 0)), 1.2), (.06, wash(.5), .5)), .13); desk.put('Thunder', room(lay((0, hiss(.08, 900, 11000) * fall(.08, .02), .8), (.05, moving(1.8, [(0, 50), (1, 36)], [(0, 1600), (1, 220)]) * fall(1.8, .5), 1.5)), 1.8, .5), .17)
