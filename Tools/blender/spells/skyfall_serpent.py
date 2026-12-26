"""Skyfall Serpent. A street corner in the rain, a hole in the clouds over it, and somebody very long who comes down through the one and goes away through
the puddle. He brings his own umbrella: it's at the other end of him."""
from psxkit.shop import *

NAME = 'SkyfallSerpent'
SEGS, STEP = 22, .40


def girth(i):
    """How thick he is at each of his lengths."""
    return curve([(0, .185), (.10, .215), (.35, .265), (.62, .235), (.86, .135), (1, .055)], i / (SEGS - 1))


def serpent():
    """Laid out straight along z with his head at 0, looking ahead (+z). Every length of him is a piece of its own: he's to go through holes."""
    s = Sculpt('Serpent'); s.crease = 52
    s.paint('hide', 'scales', C(.30, .52, .80), size=.05); s.paint('back', 'scales', C(.16, .26, .58), size=.05); s.paint('pale', 'skin', C(.93, .95, .98)); s.paint('fin', 'leaf', C(.92, .24, .38), color2=C(1, .56, .46), veins=False); s.paint('spine', 'plain', C(1, .72, .52)); s.paint('volt', 'glow', C(1, .92, .40), hot=C(1, 1, .92), cool=C(.52, .60, 1)); s.paint('gum', 'plain', C(.70, .24, .36)); s.paint('tooth', 'plain', C(1, 1, .95)); s.paint('dark', 'plain', C(.07, .06, .16))
    s.bone('Skull', (0, 0, 0)); s.bone('Jaw', (0, -.055, .02), 'Skull')
    along(s, [(-.24, .0, .165, .185, .165), (-.10, .025, .190, .200, .150), (.08, .040, .190, .185, .110), (.24, .020, .150, .130, .075), (.42, -.005, .112, .085, .050), (.56, -.012, .092, .068, .038), (.63, -.018, .050, .040, .024)], 'hide', n=14, bone='Skull'); along(s, [(-.16, .075, .130, .145, .05), (.06, .085, .135, .150, .05), (.22, .055, .100, .105, .04), (.44, .018, .055, .068, .03), (.55, .010, .030, .050, .02)], 'back', n=10, bone='Skull')
    along(s, [(-.10, -.085, .150, .035, .085), (.10, -.085, .140, .020, .075), (.28, -.080, .110, .014, .058), (.46, -.076, .085, .012, .044), (.57, -.072, .045, .010, .026)], 'pale', n=11, bone='Jaw'); s.blob((0, -.058, .27), (.085, .012, .27), 'gum', n=10, k=3, bone='Skull'); s.blob((0, -.070, .28), (.060, .012, .21), 'gum', n=9, k=3, bone='Jaw'); [s.spike((x * (.105 - .10 * (z - .2)), -.050, z), (x * (.100 - .10 * (z - .2)), -.110 + .02 * k, z + .005), .013, 'tooth', n=4, steps=1, bone='Skull') for x in (1, -1) for k, z in enumerate((.50, .40, .30))]
    # sleepy eyes, set wide; brows; nostrils; and the moustache of somebody who's been at sea
    s.paint('eyeball', 'plain', C(.98, .96, .86), brush=0, edge=0)
    for x in (1, -1):
        e = vec(x * .150, .115, .145); s.blob(e, .058, 'eyeball', n=10, k=6, bone='Skull', detail=2); s.blob(e + [x * .004, .020, .0], (.064, .052, .066), 'back', n=9, k=5, rot=(0, 0, -x * 16), bone='Skull'); s.blob(e + [x * .032, -.012, .036], (.022, .026, .022), 'dark', n=7, k=4, bone='Skull'); s.blob(e + [x * .050, .000, .044], .007, 'pale', n=5, k=3, bone='Skull'); s.tube([e + [-x * .04, .062, .05], e + [x * .02, .080, .03], e + [x * .07, .055, -.02]], [.012, .018, .006], 'pale', n=5, bone='Skull'); s.blob((x * .045, .040, .585), (.016, .012, .016), 'dark', n=6, k=3, bone='Skull')
        B = 'Barb' + ('L' if x < 0 else 'R'); P = [vec(x * .085, -.02, .52), vec(x * .26, -.05, .50), vec(x * .42, -.16, .40), vec(x * .50, -.34, .28)]; [s.bone(B + str(k), P[k], 'Skull' if k == 0 else B + str(k - 1)) for k in range(3)]; s.tube(bend(P, 9), [.030, .034, .032, .028, .024, .020, .016, .012, .008, .003], 'pale', n=6, bone=chain(P, [B + '0', B + '1', B + '2'], root='Skull')); s.spike((x * .165, -.02, -.10), (x * .33, -.10, -.34), .05, 'fin', n=5, steps=2, flat=(.35, 1), bone='Skull')
    for i in range(6):                   # his crest: a crown that's been slept in
        z = .16 - .072 * i; y = .20 + .012 * i; L = .34 + .20 * math.sin(math.pi * (i + 1) / 6.5); s.bone('Crest%d' % i, (0, y, z), 'Skull'); e = vec(0, y + L, z - .10 - .05 * i); s.tube([(0, y - .04, z), lerp(vec(0, y, z), e, .55) + [0, .02, .02], e], [.018, .013, .004], 'spine', n=5, bone='Crest%d' % i); s.sheet(lambda u, v, y=y, z=z, e=e: lerp(lerp(vec(0, y - .03, z), vec(0, y - .03, z - .085), u), lerp(e, e * [1, .80, 1] + [0, .03, -.05], u), v), 1, 3, .008, 'fin', bone='Crest%d' % i); s.blob(e, .018, 'volt', n=6, k=4, bone='Crest%d' % i)
    for i in range(SEGS):
        n = 'Seg%d' % i; c = vec(0, 0, -.30 - STEP * i); r, r1, r2 = girth(i), girth(max(0, i - .6)), girth(min(SEGS - 1, i + .75)); s.bone(n, c)
        with s.at(c):                    # a sleeve of him, its hem lapping over the next one
            along(s, [(.27, 0, r1 * .82, r1 * .88, r1 * .80), (.16, 0, r1 * .98, r1 * 1.06, r1 * .95), (-.04, 0, r * 1.0, r * 1.10, r * .97), (-.20, 0, r2 * 1.06, r2 * 1.16, r2 * 1.03), (-.27, 0, r2 * 1.10, r2 * 1.20, r2 * 1.06), (-.235, 0, r2 * .90, r2 * .98, r2 * .88)], 'hide' if i % 4 else 'back', n=12, bone=n)
            along(s, [(.20, -r * .30, r * .70, r * .1, r * .74), (0, -r * .30, r * .74, r * .1, r * .78), (-.262, -r2 * .30, r2 * .80, r2 * .1, r2 * .86)], 'pale', n=9, bone=n); [s.blob((x * r * 1.0, r * .18, -.02), (r * .10, r * .16, r * .22), 'volt', n=7, k=4, bone=n) for x in (1, -1) if i % 2 == 0 and i < SEGS - 2]
            h = r * (1.15 + .35 * math.sin(i * 1.9)) + .05
            s.sheet(lambda u, v, r=r, h=h: vec(0, r * .95 + v * h * (.80 + .20 * abs(math.cos(u * math.pi * 2))), lerp(.19, -.21, u) - .10 * v), 6, 2, .010, 'fin', bone=n); [s.tube([(0, r * .9, z), (0, r * .95 + h * 1.04, z - .10)], [.011, .004], 'spine', n=4, bone=n) for z in (.17, -.01, -.19)]
        if i == SEGS - 1:                # the end of him: a frill, and a grip
            t = c + vec(0, 0, -.27); [s.sheet(lambda u, v, a=a, t=t: t + vec(math.sin(a) * v * .17 * (1 - .3 * u), math.cos(a) * v * .17 * (1 - .3 * u), .06 - .20 * u - .12 * v), 3, 2, .008, 'fin', bone=n) for a in np.linspace(0, TAU, 6)[:-1]]
    return s


def corner():
    """x right, z ahead. Cobbles, a puddle in the middle of them, a lamp, a bench somebody's left a paper on, and a box for letters."""
    s = Sculpt('Corner'); s.crease = 42; rng = np.random.RandomState(3)
    s.paint('bed', 'plain', C(.24, .23, .32), brush=.1); s.paint('cobA', 'stone', C(.46, .46, .60), crack=0.); s.paint('cobB', 'stone', C(.36, .37, .52), crack=0.); s.paint('kerb', 'stone', C(.62, .62, .72)); s.paint('water', 'glaze', C(.28, .44, .70), color2=C(.62, .78, .96)); s.paint('shine', 'plain', C(.90, .96, 1), edge=0.); s.paint('iron', 'metal', C(.18, .22, .28)); s.paint('lamp', 'glow', C(1, .82, .42), hot=C(1, 1, .84), cool=C(1, .56, .20)); s.paint('oak', 'wood', C(.52, .34, .24)); s.paint('red', 'glaze', C(.84, .16, .18)); s.paint('brass', 'metal', C(.95, .76, .36)); s.paint('paper', 'paper', C(.96, .94, .86)); s.paint('ink', 'plain', C(.20, .20, .28), edge=0.)
    s.bone('Ground', (0, 0, 0)); s.loft([((0, -.02, 0), 2.62, 2.42), ((0, .05, 0), 2.55, 2.35), ((0, .055, 0), .02, .02)], 'bed', n=30, cap0=False, bone='Ground')
    for k, r in enumerate(np.arange(1.28, 2.42, .235)):
        n = int(TAU * r / .27)
        for i in range(n):
            a = TAU * (i + .5 * (k % 2)) / n; s.blob((math.sin(a) * r + rng.uniform(-.012, .012), .055 + rng.uniform(-.008, .012), math.cos(a) * r * .925), (.122, .040, .108), ('cobA', 'cobB')[int(rng.rand() * 2)], n=6, k=3, rot=(0, math.degrees(a), 0), power=3., bone='Ground')
    for i in range(26):                  # the kerb
        a, b = TAU * i / 26, TAU * (i + 1) / 26; P_ = lambda q, r: vec(math.sin(q) * r, 0, math.cos(q) * r * .925); c = lerp(P_(a, 2.50), P_(b, 2.50), .5); s.box(c + [0, .055, 0], (.585, .13, .17), 'kerb', rot=(0, math.degrees((a + b) / 2), 0), bevel=.022, bone='Ground')
    # the puddle: a ragged round one, and the light lying on it
    f = lambda a: 1.13 + .06 * math.sin(3 * a + 1) + .05 * math.sin(5 * a); s.rings([[(math.sin(a) * f(a) * k, y, math.cos(a) * f(a) * k * .925) for a in np.linspace(0, TAU, 37)[:-1]] for k, y in ((1.05, .055), (.97, .088), (.55, .092), (.02, .092))], 'water', cap0=False, bone='Ground'); [s.sheet(lambda u, v, a=a, L=L, r=r: (lambda q: vec(math.sin(q) * (r + .022 * (v - .5) * math.sin(math.pi * u)), .0945, math.cos(q) * (r + .022 * (v - .5) * math.sin(math.pi * u)) * .925))(a + L * u), 8, 1, .003, 'shine', bone='Ground') for a, L, r in ((.4, 1.1, .92), (3.3, .8, .85), (2.0, .6, .60), (5.1, .9, .52), (4.4, .4, .97))]
    # the lamp
    L = vec(-1.75, .05, -1.05); s.bone('Post', L, 'Ground')
    with s.at(L):
        s.lathe([(.17, 0), (.17, .10), (.12, .14), (.10, .42), (.075, .48), (.05, .56), (.042, 1.6), (.055, 1.64), (.040, 1.70), (.034, 2.62), (.075, 2.68), (.11, 2.74)], 'iron', n=10, bone='Post'); s.tube([(-.24, 2.40, 0), (.24, 2.40, 0)], .017, 'iron', n=5, bone='Post'); [s.blob((x * .25, 2.40, 0), .032, 'brass', n=7, k=4, bone='Post') for x in (1, -1)]; s.lathe([(.16, 3.09), (.21, 3.12), (.21, 3.15), (.10, 3.28), (.05, 3.31), (.05, 3.36), (.02, 3.42), (.002, 3.46)], 'iron', n=6, bone='Post'); [s.tube([(math.sin(a) * .118, 2.75, math.cos(a) * .118), (math.sin(a) * .185, 3.11, math.cos(a) * .185)], .013, 'iron', n=4, bone='Post') for a in np.linspace(0, TAU, 7)[:-1]]
    s.bone('Flame', L + [0, 2.90, 0], 'Post')
    with s.at(L):
        s.lathe([(.085, 2.76), (.120, 2.84), (.158, 3.06), (.060, 3.10)], 'lamp', n=6, bone='Flame')
    # the bench, and yesterday's paper
    B = vec(1.45, .06, -1.25); s.bone('Bench', B, 'Ground')
    with s.at(B, (0, -40, 0)):
        for x in (-.62, .62):
            s.tube([(x, 0, .20), (x, .22, .17), (x, .43, .20), (x, .45, .0), (x, .43, -.20), (x, .66, -.27), (x, .92, -.36)], [.030, .026, .026, .024, .026, .024, .020], 'iron', n=6, bone='Bench'); s.tube([(x, .43, -.18), (x, .20, -.16), (x, 0, -.24)], [.026, .024, .030], 'iron', n=6, bone='Bench'); s.tube([(x, .45, .20), (x, .62, .22), (x, .66, .06), (x, .64, -.24)], [.020, .022, .022, .018], 'iron', n=6, bone='Bench')
        [s.box((0, .465, z), (1.44, .032, .095), 'oak', bevel=.008, bone='Bench') for z in (-.15, -.04, .07, .18)]; [s.box((0, y, z), (1.44, .095, .030), 'oak', rot=(-18, 0, 0), bevel=.008, bone='Bench') for y, z in ((.60, -.215), (.72, -.255), (.84, -.295))]; s.sheet(lambda u, v: vec(lerp(-.42, -.02, u), .488 + .012 * math.sin(u * 9) + .010 * v, lerp(-.10, .17, v)), 8, 3, .010, 'paper', bone='Bench'); [s.box((-.22 + .10 * i, .512, -.03 + .06 * j), (.075, .006, .016), 'ink', bone='Bench') for i in (-1, 0, 1) for j in range(3)]
    X = vec(2.02, .06, .10); s.bone('Box', X, 'Ground')
    with s.at(X):
        s.lathe([(.22, 0), (.22, .07), (.19, .09), (.19, .98), (.225, 1.00), (.225, 1.06), (.18, 1.13), (.06, 1.18), (.002, 1.19)], 'red', n=14, bone='Box'); s.box((-.185, .86, .06), (.03, .030, .20), 'ink', rot=(0, -18, 0), bone='Box'); s.box((-.188, .66, .055), (.02, .17, .14), 'paper', rot=(0, -18, 0), bone='Box')
    return s


def ceiling():
    """The underneath of the weather, in pieces that come together round a hole. The middle of the hole is at 0."""
    s = Sculpt('Ceiling'); s.crease = 60; rng = np.random.RandomState(9); s.paint('low', 'plain', C(.46, .46, .64), brush=.10); s.paint('mid', 'plain', C(.62, .62, .80), brush=.10); s.paint('rim', 'plain', C(.90, .90, 1), brush=.06)
    for i in range(14):
        ring = i % 2; a = TAU * i / 14; r = 1.35 if ring == 0 else 2.20; c = vec(math.sin(a) * r, .04 * math.sin(i * 2.), math.cos(a) * r); n = 'Lump%d' % i; s.bone(n, c)
        for j in range(5):
            s.blob(c + [rng.uniform(-.42, .42), rng.uniform(-.12, .30), rng.uniform(-.42, .42)], (rng.uniform(.46, .66) * (1 + .22 * ring), rng.uniform(.26, .38), rng.uniform(.46, .64) * (1 + .22 * ring)), ('low', 'low', 'mid')[j % 3], n=9, k=5, bone=n)
        if ring == 0:                    # (the edge of the hole's lit from above)
            q = vec(math.sin(a) * .86, .20, math.cos(a) * .86); [s.blob(q + [math.cos(a) * d * .26, .05 * abs(d), -math.sin(a) * d * .26], (.24, .17, .24), 'rim', n=8, k=5, bone=n) for d in (-1, 0, 1)]
    return s


def spout():
    """Water going round and up: five ribbons of it, wide at the top, 5.3 m of them."""
    s = Sculpt('Spout'); s.paint('water', 'glaze', C(.40, .62, .90), color2=C(.80, .92, 1)); s.paint('foam', 'plain', C(.93, .97, 1), brush=.05); R_ = lambda y: curve([(0, .34), (.10, .17), (.35, .15), (.70, .22), (.90, .33), (1, .44)], y)
    for k in range(5):
        P = lambda v, d=0.: (lambda a, r: vec(math.sin(a) * r, 5.3 * v, math.cos(a) * r))(TAU * (k / 5 + 1.6 * v ** .8) + d, R_(v) + .03 * math.sin(v * 17 + k)); s.sheet(lambda u, v, P=P: P(v, (u - .5) * (.66 + .1 * math.sin(v * 11))), 3, 30, .014, 'water' if k % 2 else 'foam')
    return s


def brolly():
    """Yellow, with a duck for a handle. The end of its stick's at 0; it opens upwards."""
    s = Sculpt('Brolly'); s.crease = 40; s.paint('silk', 'cloth', C(1, .80, .20)); s.paint('hem', 'cloth', C(.98, .52, .16)); s.paint('oak', 'wood', C(.52, .34, .22)); s.paint('steel', 'metal', C(.80, .84, .90)); s.paint('duck', 'glaze', C(.98, .94, .86)); s.paint('bill', 'glaze', C(1, .60, .16)); s.paint('dark', 'plain', C(.06, .05, .08)); s.bone('Shaft', (0, 0, 0)); s.bone('Canopy', (0, .96, 0), 'Shaft')
    s.tube([(0, -.02, 0), (0, 1.02, 0)], [.018, .014], 'oak', n=6, bone='Shaft'); s.spike((0, 1.0, 0), (0, 1.13, 0), .014, 'steel', n=5, steps=1, bone='Shaft'); s.tube([(0, 0, 0), (0, -.10, 0), (0, -.16, .03)], [.020, .026, .030], 'duck', n=7, bone='Shaft'); s.blob((0, -.175, .055), (.050, .050, .058), 'duck', n=9, k=6, bone='Shaft'); along(s, [(.10, -.182, .030, .012, .014), (.15, -.184, .034, .009, .010), (.185, -.184, .018, .005, .006)], 'bill', n=8, bone='Shaft'); [s.blob((x * .040, -.158, .080), .011, 'dark', n=6, k=3, bone='Shaft') for x in (1, -1)]
    n = 8; top = lambda a, v: (lambda r, sc: vec(math.sin(a) * r * sc, 1.00 - .36 * v ** 1.9 + .035 * v ** 3 * abs(math.sin(a * n / 2)), math.cos(a) * r * sc))(.92 * v, 1 - .10 * v ** 2 * abs(math.sin(a * n / 2))); s.rings([[top(a, v) for a in np.linspace(0, TAU, n * 4 + 1)[:-1]] for v in (.01, .3, .55, .78, .94)], 'silk', cap0=True, cap1=False, bone='Canopy'); s.rings([[top(a, v) for a in np.linspace(0, TAU, n * 4 + 1)[:-1]] for v in (.94, 1.)], 'hem', cap0=False, cap1=False, bone='Canopy'); s.rings([[top(a, v) - [0, .012, 0] for a in np.linspace(0, TAU, n * 4 + 1)[:-1]][::-1] for v in (.01, .5, 1.)], 'silk', cap0=False, cap1=False, bone='Canopy')
    for i in range(n):
        a = TAU * i / n; s.tube([top(a, v) - [0, .020, 0] for v in np.linspace(.02, 1.02, 7)], .008, 'steel', n=4, bone='Canopy'); s.tube([(0, .60, 0), top(a, .55) - [0, .02, 0]], .006, 'steel', n=4, bone='Canopy'); s.blob(top(a, 1.02) - [0, .018, 0], .014, 'steel', n=5, k=3, bone='Canopy')
    return s


def pool():
    s = Sculpt('Pool'); s.paint('water', 'glaze', C(.28, .44, .70), color2=C(.62, .78, .96)); s.paint('shine', 'plain', C(.90, .96, 1), edge=0.); f = lambda a: 1 + .07 * math.sin(3 * a + 2) + .06 * math.sin(5 * a + 1); s.rings([[(math.sin(a) * f(a) * k, y, math.cos(a) * f(a) * k) for a in np.linspace(0, TAU, 33)[:-1]] for k, y in ((1.0, .0), (.94, .030), (.5, .034), (.02, .034))], 'water', cap0=False); [s.sheet(lambda u, v, a=a, L=L, r=r: (lambda q: vec(math.sin(q) * (r + .025 * (v - .5) * math.sin(math.pi * u)), .038, math.cos(q) * (r + .025 * (v - .5) * math.sin(math.pi * u))))(a + L * u), 8, 1, .003, 'shine') for a, L, r in ((.4, 1.2, .80), (3.3, .9, .72), (2.0, .7, .46), (5.1, .9, .36))]; return s


def burst():
    """All of a cloud's water at once: a column, and the crown it makes. 1 m across, 5 m tall; from 0 up."""
    s = Sculpt('Burst'); rng = np.random.RandomState(5); s.paint('water', 'glaze', C(.40, .62, .92), color2=C(.82, .94, 1)); s.paint('foam', 'plain', C(.95, .98, 1), brush=.05)
    for k in range(9):
        a = TAU * k / 9; r = .34 + .06 * (k % 2); s.tube([(math.sin(a + .5 * v) * r * (1 + .15 * math.sin(v * 9 + k)), 5 * v, math.cos(a + .5 * v) * r * (1 + .15 * math.sin(v * 9 + k))) for v in np.linspace(0, 1, 12)], [.20, .17, .15, .16, .14, .16, .15, .17, .16, .18, .18, .16], 'foam' if k % 3 == 0 else 'water', n=6)
    for k in range(14):
        a = TAU * k / 14 + .1; L = rng.uniform(.7, 1.15); d = vec(math.sin(a), 0, math.cos(a)); s.tube([d * .3, d * (.55 + .1 * L) + [0, .35 * L, 0], d * (.80 + .25 * L) + [0, .62 * L, 0], d * (1.05 + .3 * L) + [0, .60 * L, 0]], [.20, .15, .09, .01], 'water' if k % 2 else 'foam', n=6, flat=(1, .55))
    [s.blob((math.sin(a) * .62, .06, math.cos(a) * .62), (.30, .12, .30), 'foam', n=8, k=4) for a in np.linspace(0, TAU, 11)[:-1]]; return s


def make(shelf):
    shelf.put(serpent(), texels=512, ground=None, apart=True); shelf.put(corner(), texels=512); shelf.put(ceiling(), texels=192, ground=None, apart=True); shelf.put(spout(), texels=128, ground=None); shelf.put(brolly(), texels=160, ground=None); shelf.put(pool(), texels=64, ground=None); shelf.put(burst(), texels=128, ground=None)


def sounds(desk):
    drip = lambda f: tone(.09, (0, f), (1, f * 1.9)) * env(.09, (0, 0), (.01, 1), (.09, 0)); rng = np.random.RandomState(2); desk.put('Rain', lay((0, hiss(6.0, 1800, 9000) * env(6.0, (0, 0), (1.0, .5), (5.0, .5), (6.0, 0)), .6), *[(float(rng.uniform(0, 5.8)), drip(float(rng.uniform(700, 1700))), float(rng.uniform(.2, .6))) for _ in range(46)]), .09)
    desk.put('Slide', moving(1.5, [(0, 160), (.4, 420), (1, 180)], [(0, 1100), (.4, 3200), (1, 900)]) * env(1.5, (0, 0), (.3, 1), (1.1, .8), (1.5, 0)), .12); desk.put('Rush', moving(.9, [(0, 200), (.7, 900), (1, 400)], [(0, 1800), (.7, 7000), (1, 2400)]) * env(.9, (0, 0), (.6, 1), (.9, 0)), .14); desk.put('Fwup', lay((0, hiss(.16, 300, 4000) * env(.16, (0, 0), (.02, 1), (.16, 0)), 1), (0, thump(.16, 150, .03, 2), .9), (.03, hiss(.25, 2500, 9000) * fall(.25, .06), .35)), .13); desk.put('Shut', lay((0, hiss(.12, 400, 5000) * env(.12, (0, 0), (.08, 1), (.12, 0)), .8), (.10, bell(1900, .07, (1, 1.6), half=.012), .7)), .11)
    splash = lambda d: lay((0, moving(d, [(0, 300), (.2, 700), (1, 400)], [(0, 3000), (.2, 8000), (1, 2200)]) * env(d, (0, 0), (.05, 1), (d, 0)), 1), (0, thump(.3, 90, .06, 2), .8), *[(.12 + .07 * i, drip(500 + 170 * i), .35) for i in range(5)]); desk.put('Splash', splash(.9), .15); desk.put('Cloudburst', room(lay((0, moving(1.6, [(0, 90), (1, 200)], [(0, 6000), (1, 1600)]) * env(1.6, (0, 0), (.04, 1), (.6, .7), (1.6, 0)), 1.2), (0, thump(1.0, 46, .2, 2.4), 1.2), (.2, splash(1.0), .6)), 1.2, .35), .24)
    buzz = lambda d, f: (np.sign(np.sin(span(d) * f * TAU)) * .5 + noise(d) * .35) * (np.abs(np.sin(span(d) * 39 * TAU)) > .3); desk.put('Zap', room(lay((0, buzz(.75, 100) * env(.75, (0, 0), (.01, 1), (.6, .8), (.75, 0)), 1), (0, buzz(.75, 151) * env(.75, (0, 0), (.02, .7), (.75, 0)), .5), (0, hiss(.08, 1200, 12000) * fall(.08, .02), 1.2)), .8, .3), .22); desk.put('Hic', lay((0, throat(.13, [(0, 300), (1, 720)], 'ee', breath=.3, size=.8) * env(.13, (0, 0), (.02, 1), (.13, 0)), 1), (.10, buzz(.09, 210) * fall(.09, .03), .8)), .13)
    desk.put('Mmm', room(throat(.9, [(0, 105), (.4, 128), (1, 88)], 'mm', to='oo', breath=.25, size=1.5) * env(.9, (0, 0), (.15, 1), (.7, .8), (.9, 0)), .5, .3), .16); desk.put('Tug', lay((0, throat(.18, [(0, 150), (1, 190)], 'mm', breath=.5, size=1.4) * env(.18, (0, 0), (.04, 1), (.18, 0)), 1), (.02, hiss(.12, 500, 3000) * fall(.12, .04), .4)), .12); desk.put('Pop', lay((0, tone(.09, (0, 340), (1, 1250)) * env(.09, (0, 0), (.02, 1), (.09, 0)), 1.2), (.05, hiss(.10, 700, 6000) * fall(.10, .02), .6)), .15); desk.put('Rumble', room(moving(1.6, [(0, 34), (1, 50)], [(0, 260), (1, 480)]) * env(1.6, (0, 0), (.6, 1), (1.6, 0)), 1., .4), .15)
