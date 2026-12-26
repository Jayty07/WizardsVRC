"""Bloom of Renewal. A peacock whose fan is a rose window, a peahen who's reading the paper, and what grows where the light falls."""
from psxkit.shop import *

NAME = 'BloomOfRenewal'
GLASS = (('ruby', C(.92, .12, .22), C(1, .62, .50)), ('amber', C(.98, .62, .10), C(1, .94, .60)), ('sapphire', C(.12, .34, .92), C(.52, .84, 1)), ('emerald', C(.08, .62, .36), C(.62, 1, .66)), ('violet', C(.52, .20, .80), C(.92, .68, 1)))
RIBS, STEP = 15, 15.5


def glazier(s):
    for n, deep, lit in GLASS:
        s.paint(n, 'glaze', C(*[c * .74 + .04 for c in deep]), brush=.05); s.paint(n + 'lit', 'glow', deep, hot=lit, cool=deep)


def turned(s, profile, mat, c=(0, 0, 0), **k):
    with s.at(vec(*c)):
        s.lathe(profile, mat, **k)


def peacock():
    s = Sculpt('Peacock'); s.about = True; s.crease = 56; rng = np.random.RandomState(9); glazier(s)
    s.paint('blue', 'scales', C(.10, .24, .72), color2=C(.16, .56, .80)); s.paint('hide', 'scales', C(.08, .18, .58)); s.paint('green', 'scales', C(.10, .50, .42), color2=C(.52, .72, .26)); s.paint('bars', 'fur', C(.88, .82, .70)); s.paint('rust', 'fur', C(.72, .40, .20)); s.paint('white', 'cloth', C(1, .98, .94)); s.paint('gold', 'gilt', C(.98, .78, .32)); s.paint('bill', 'glaze', C(.86, .82, .74)); s.paint('shank', 'skin', C(.62, .54, .46)); s.paint('lead', 'metal', C(.16, .15, .20)); s.paint('barb', 'leaf', C(.16, .50, .34), color2=C(.60, .72, .24)); s.paint('face', 'plain', C(.98, .98, 1), edge=0.)
    N = [(0, .98, -.20), (0, 1.16, -.29), (0, 1.36, -.25), (0, 1.55, -.24)]
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, .72, .04)), ('Chest', 'Hips', (0, .84, -.06)), ('Neck0', 'Chest', N[0]), ('Neck1', 'Neck0', N[1]), ('Neck2', 'Neck1', N[2]), ('Head', 'Neck2', N[3]), ('Jaw', 'Head', (0, 1.545, -.31)), ('Crest', 'Head', (0, 1.61, -.24)), ('Tail', 'Hips', (0, .82, .26))):
        s.bone(n, at, up)
    along(s, [(.40, .82, .05, .04, .04), (.30, .81, .125, .10, .10), (.12, .78, .19, .17, .17), (-.06, .80, .205, .20, .19), (-.20, .87, .165, .18, .17), (-.29, .94, .09, .10, .10), (-.33, .96, .03, .03, .03)], ['green', 'green', 'blue', 'blue', 'blue', 'blue'], n=16, bone=chain([(0, .78, .40), (0, .80, .0), (0, .92, -.30)], ['Hips', 'Chest'], soft=.4))
    s.tube([(0, .90, -.12)] + bend(N, 14), [.165] + [curve([(0, .140), (.3, .098), (.65, .072), (1, .060)], i / 14) for i in range(15)], 'blue', n=12, bone=chain(N, ['Neck0', 'Neck1', 'Neck2', 'Head'], soft=.45, root='Chest'))
    s.blob((0, 1.580, -.262), (.068, .066, .088), 'blue', n=12, k=8, bone='Head'); along(s, [(-.320, 1.572, .034, .026, .016), (-.375, 1.562, .024, .018, .012), (-.415, 1.540, .009, .008, .006)], 'bill', n=8, bone='Head'); along(s, [(-.315, 1.553, .028, .008, .016), (-.365, 1.546, .018, .006, .010), (-.392, 1.540, .006, .003, .004)], 'bill', n=7, bone='Jaw')
    for side, x in SIDES:
        s.blob((x * .052, 1.606, -.270), (.022, .012, .052), 'face', n=8, k=4, bone='Head'); s.blob((x * .054, 1.558, -.268), (.020, .010, .046), 'face', n=8, k=4, bone='Head')
    eyes(s, (.056, 1.583, -.290), .021, (.95, .62, .16), lid=.50, bone='Head', out=.62)
    for k in range(5):                   # his crown: five pins with a fan on each
        a = math.radians(-34 + 17 * k); b = vec(0, 1.635, -.245); d = vec(0, math.cos(a), -math.sin(a) * -1); q = b + d * (.13 + .02 * (k % 2)); s.tube([b, q], [.005, .004], 'lead', n=4, bone='Crest'); s.blob(q + d * .016, (.014, .022, .020), 'sapphirelit' if k % 2 else 'emeraldlit', n=7, k=4, bone='Crest')
    m = 34; rf = lambda v, k: [vec(math.sin(a) * (lerp(.130, .235, v) + .010 * math.sin(a * 17)), .985 + .040 * v * math.cos(a * 17) + k + .050 * math.cos(a), -.205 - math.cos(a) * (lerp(.130, .225, v) + .010 * math.sin(a * 17))) for a in np.linspace(0, TAU, m + 1)[:-1]]; s.rings([rf(0, .012), rf(.5, .012), rf(1, .012), rf(1, -.012), rf(.5, -.012), rf(0, -.012)], 'white', cap0=False, cap1=False, bone='Neck0'); s.blob((0, .905, -.350), (.030, .036, .018), 'amberlit', n=8, k=5, bone='Chest'); s.belt((0, .948, -.215), .158, .142, .022, .012, 'gold', n=16, bone='Chest')
    for side, x in SIDES:
        W = 'Wing' + side; s.bone(W, (x * .175, .90, -.12), 'Chest'); s.sheet(lambda u, v, x=x: vec(x * (.200 + .024 * math.sin(math.pi * v) - .05 * max(0, v - .7)), .915 - .10 * v - (.02 + .20 * u * math.sin(math.pi * (.16 + .74 * v))), -.16 + .50 * v), 5, 8, .020, 'bars', bone=W); [s.sheet(lambda u, v, x=x, k=k: vec(x * (.206 + .004 * k - .03 * v), .80 - .034 * k - .05 * v + (u - .5) * .045 * (1 - .4 * v), .10 + .34 * v + .012 * k), 1, 4, .010, 'rust', bone=W) for k in range(4)]
        L, K, F = (x * .095, .70, .06), (x * .100, .37, .12), (x * .100, .07, .02); G = ['Leg' + side, 'Shin' + side, 'Foot' + side]; [s.bone(b, p, u) for b, p, u in zip(G, (L, K, F), ('Hips', G[0], G[1]))]; s.tube(bend([L, lerp(vec(*L), vec(*K), .55), K], 5), even([.092, .084, .060, .036]), 'bars', n=9, bone=chain([L, K], [G[0]], soft=.2, root='Hips')); s.tube([K, lerp(vec(*K), vec(*F), .5), F], [.024, .018, .020], 'shank', n=7, bone=G[1]); s.spike((x * .100, .17, .075), (x * .100, .18, .125), .010, 'shank', n=4, steps=1, bone=G[1])
        f = vec(*F); [s.tube([f, f + [d * .5, -.035, -.06 + abs(d) * .2], f + [d, -.050, -.135 + abs(d) * .35]], [.020, .016, .008], 'shank', n=5, bone=G[2]) for d in (-.060, 0, .060)]; s.tube([f, f + [0, -.045, .065]], [.016, .008], 'shank', n=5, bone=G[2])
    # the window: fifteen lights of it on one pin. Shut, they lie one on another; so each has its own depth. Lit is the same glass with the sun behind it
    O = vec(0, .82, .26)
    for i in range(RIBS):
        P, L = 'Plume%d' % i, 'Lit%d' % i; s.bone(P, O, 'Tail'); s.bone(L, O, P); z = .011 * (i - (RIBS - 1) / 2) + .03; h = math.radians(STEP / 2)
        at = lambda r, a, d=0., z=z: O + vec(math.sin(a) * r, math.cos(a) * r, z + d); s.tube([at(.02, 0), at(.8, 0, .004), at(1.40, 0, .004)], [.014, .011, .006], 'gold', n=5, bone=P)
        s.sheet(lambda u, v, at=at: at(lerp(.24, 1.30 + .13 * math.cos((u - .5) * 3.0), v), (u - .5) * 2 * h * 1.02, .010), 4, 7, .004, 'lead', bone=P)
        c = [GLASS[(i + d) % 5][0] for d in (0, 2, 3, 1)] if i % 2 == 0 else [GLASS[(i + d) % 5][0] for d in (3, 1, 0, 2)]
        for bone, x_, dz in ((P, '', -.001), (L, 'lit', -.005)):
            s.sheet(lambda u, v, at=at, dz=dz: at(lerp(.29, .56, v), (u - .5) * 2 * h * .78, dz), 2, 2, .003, c[0] + x_, bone=bone)
            for r, w, m_ in ((.675, .062, c[1]), (.675, .028, c[3])): s.slab([(math.sin(a) * w, math.cos(a) * w) for a in np.linspace(0, TAU, 13)[:-1]], .004, m_ + x_, c=tuple(at(r, 0, dz - (.004 if w < .04 else 0))), rot=(0, 0, 0), bone=bone)
            s.sheet(lambda u, v, at=at, dz=dz: at(lerp(.79, 1.27 - .17 * abs(u - .5) ** 1.6 * 3.0, v), (u - .5) * 2 * h * .80, dz), 4, 5, .003, c[2] + x_, bone=bone)
            s.slab([(math.sin(a) * .052 * (1 + .2 * math.cos(a)), math.cos(a) * .070) for a in np.linspace(0, TAU, 13)[:-1]], .004, c[3] + x_, c=tuple(at(1.05, 0, dz - .004)), bone=bone); s.slab([(math.sin(a) * .024, math.cos(a) * .030) for a in np.linspace(0, TAU, 9)[:-1]], .004, 'sapphire' + x_, c=tuple(at(1.035, 0, dz - .008)), bone=bone)
        for d in (-1, 0, 1): s.sheet(lambda u, v, at=at, d=d: at(1.33 + (.17 - .04 * abs(d)) * v, d * .045 + (u - .5) * .050 * (1 - v * .85) + d * .02 * v, .006 + .002 * d), 1, 3, .004, 'barb', bone=P)
    return s


def strutting(s):
    r = Reel(s, dict(Strut=1.0, Show=5.0, Wait=2.6, Bow=2.0, Glad=1.5), loops=('Strut', 'Wait'), legs=dict(L=('LegL', 'ShinL', 'FootL'), R=('LegR', 'ShinR', 'FootR')), springs=[(['Crest'], (.12, .16, .004))])

    def neck(c, kv):                     # up and back (1), down and out (-1)
        c.k('Neck0', rx=[(t, -20 * v) for t, v in kv]); c.k('Neck1', rx=[(t, -14 * v) for t, v in kv]); c.k('Neck2', rx=[(t, 16 * v) for t, v in kv]); c.k('Head', rx=[(t, 18 * v) for t, v in kv])
    w = r['Strut']; w.foot('L', [(0, (0, 0, .17)), (.25, (0, 0, 0)), (.5, (0, 0, -.17)), (.64, (0, .16, -.10)), (.82, (0, .20, .14)), (1, (0, 0, .17))]); w.foot('R', [(0, (0, 0, -.17)), (.14, (0, .16, -.10)), (.32, (0, .20, .14)), (.5, (0, 0, .17)), (.75, (0, 0, 0)), (1, (0, 0, -.17))]); neck(w, [(0, .1), (.14, .9), (.30, .7), (.42, -.3), (.5, .1), (.64, .9), (.80, .7), (.92, -.3), (1, .1)]); w.w('Hips', y=(.016, 2, .1), rz=(4, 1)); w.k('Chest', rx=-6)
    h = r['Show']; neck(h, [(0, .1), (.05, .1), (.10, 1.2), (.17, 1.1), (.20, .3), (.31, .2), (.36, -.9), (.45, -1.1), (.53, 1.0), (.62, 1.2), (.8, .9), (1, 1.0)]); h.k('Head', ry=[(0, 0), (.18, 0), (.21, -58), (.31, -58), (.35, 0), (.66, 0), (.72, -44), (.82, -40), (.88, 0), (1, 0)], rz=[(.2, 0), (.24, 12), (.30, 12), (.34, 0)]); h.k('Jaw', rx=[(.09, 0), (.105, 22), (.125, 4), (.14, 24), (.16, 0)]); h.k('Chest', rx=[(0, 0), (.09, -12), (.17, -10), (.21, 0), (.31, 2), (.36, 16), (.45, 18), (.54, -14), (1, -12)]); h.k('Hips', y=[(0, 0), (.31, 0), (.36, -.085), (.45, -.095), (.52, .02), (.58, 0)], rz=[(.355, 0)] + [(.365 + .008 * k, 5 * (-1) ** k) for k in range(12)] + [(.47, 0)]); h.k('Crest', rx=[(.2, 0), (.24, 46), (.33, 46), (.44, 0)]); h.both('Wing', rz=[(.31, 0), (.36, 14), (.45, 18), (.54, 30), (.66, 22), (1, 20)], ry=[(.44, 0), (.54, 14), (1, 10)])
    i = r['Wait']; neck(i, [(0, 1.0), (.5, .8), (1, 1.0)]); i.w('Head', ry=(26, 1), rz=(3, 2)); i.k('Chest', rx=-12); i.w('Hips', y=(.010, 2), rz=(3, 1)); i.both('Wing', rz=20, ry=10)
    b = r['Bow']; neck(b, [(0, 1.0), (.10, 1.3), (.30, -1.2), (.86, -1.0), (1, -.2)]); b.k('Chest', rx=[(0, -12), (.10, -16), (.30, 30), (.86, 28), (1, 6)]); b.k('Hips', y=[(0, 0), (.30, -.07), (.86, -.06), (1, 0)], rx=[(0, 0), (.30, 10), (.86, 9), (1, 0)]); b.both('Wing', rz=[(0, 20), (.10, 12), (.30, 74), (.86, 66), (1, 10)], ry=[(0, 10), (.30, -20), (.86, -18), (1, 0)])
    g = r['Glad']; neck(g, [(0, .2), (.16, -.6), (.30, 1.3), (.52, 1.0), (.64, -.4), (.76, .8), (1, .5)]); g.k('Hips', y=[(0, 0), (.16, -.10), (.36, .30), (.54, -.08), (.62, -.02), (.72, .10), (.82, -.03), (.90, 0)]); [g.foot(q, [(0, (0, 0, 0)), (.20, (0, 0, 0)), (.36, (0, .30, .04)), (.52, (0, 0, 0)), (.62, (0, 0, 0)), (.72, (0, .10, 0)), (.81, (0, 0, 0))]) for q in 'LR']; g.both('Wing', rz=[(0, 0), (.16, 10), (.22, 96), (.27, 30), (.32, 98), (.37, 30), (.42, 92), (.48, 20), (.56, 0), (.66, 40), (.74, 0)]); g.k('Jaw', rx=[(.18, 0), (.24, 30), (.50, 24), (.56, 0)]); g.k('Head', ry=[(0, -50), (.14, -50), (.24, 0), (.58, 0), (.70, -46), (1, -46)])
    return r


def lady():
    """She's on her bench, with the paper up. In front of her's -z; the bench's feet are on 0."""
    s = Sculpt('Lady'); s.about = True; s.crease = 54; s.paint('dun', 'fur', C(.58, .44, .32), color2=C(.70, .56, .42)); s.paint('hide', 'fur', C(.44, .32, .24)); s.paint('green', 'scales', C(.22, .52, .40)); s.paint('cream', 'fur', C(.94, .88, .76)); s.paint('bill', 'glaze', C(.80, .72, .60)); s.paint('straw', 'straw', C(.94, .80, .46)); s.paint('band', 'cloth', C(.72, .20, .34)); s.paint('paper', 'paper', C(.96, .94, .86), brush=.04); s.paint('ink', 'plain', C(.24, .23, .26), edge=0.); s.paint('iron', 'metal', C(.86, .88, .90)); s.paint('oak', 'wood', C(.52, .36, .24)); s.paint('wire', 'gilt', C(.98, .80, .36)); s.paint('shank', 'skin', C(.60, .50, .42)); s.paint('shoe', 'glaze', C(.70, .18, .32)); s.paint('coral', 'cloth', C(.94, .52, .44)); glazier(s)
    s.bone('Seat', (0, 0, 0)); [s.box((0, .42, z), (1.06, .030, .085), 'oak', bevel=.006, bone='Seat') for z in (-.16, -.06, .04, .14)]; [s.box((0, y, .215 + .05 * k), (1.06, .075, .026), 'oak', bevel=.006, rot=(-12, 0, 0), bone='Seat') for k, y in enumerate((.58, .70, .82))]
    for x in (-.46, .46):
        s.tube([(x, .0, -.20), (x, .22, -.15), (x, .40, -.19)], [.022, .016, .020], 'iron', n=6, bone='Seat'); s.tube([(x, .0, .24), (x, .22, .16), (x, .42, .20), (x, .70, .285), (x, .90, .33)], [.022, .016, .018, .016, .020], 'iron', n=6, bone='Seat'); s.tube([(x, .40, -.20), (x, .40, .20)], .016, 'iron', n=6, bone='Seat'); s.tube([(x, .62, .26), (x, .66, .04), (x, .66, -.14), (x, .60, -.21), (x, .54, -.17), (x, .57, -.12)], .014, 'iron', n=6, bone='Seat')
    s.bone('Body', (0, .44, .06), 'Seat'); s.loft([((0, .435, .02), .165, .185), ((0, .52, .03), .195, .195), ((0, .66, .05), .180, .165), ((0, .80, .05), .135, .125), ((0, .90, .04), .080, .080)], ['dun', 'dun', 'dun', 'cream'], n=14, bone='Body'); s.sheet(lambda u, v: vec((u - .5) * .30 * (1 + .3 * v), .50 - .02 * v, .16 + .22 * v), 4, 3, .02, 'hide', bone='Body')
    s.bone('LHead', (0, 1.06, .02), 'Body'); s.tube(bend([(0, .84, .05), (0, .97, .01), (0, 1.10, .02)], 6), even([.090, .064, .056]), 'green', n=10, bone=chain([(0, .84, .05), (0, 1.02, .01), (0, 1.12, .02)], ['Body', 'LHead'], soft=.4)); s.blob((0, 1.150, -.010), (.092, .090, .104), 'dun', n=13, k=8, bone='LHead'); along(s, [(-.080, 1.138, .044, .032, .026), (-.150, 1.122, .032, .022, .018), (-.205, 1.092, .010, .009, .008)], 'bill', n=8, bone='LHead')
    eyes(s, (.062, 1.172, -.074), .028, (.40, .26, .14), lid=.62, bone='LHead', out=.48)
    for x in (1, -1):                    # half-moon spectacles; what she looks over
        q = vec(x * .050, 1.128, -.140); s.tube([q + vec(math.cos(a) * .036, math.sin(a) * .030, x * 0) for a in np.linspace(math.pi, TAU, 9)] + [q + [-.036, 0, 0]], .0045, 'wire', n=4, bone='LHead'); s.tube([q + [x * .036, 0, 0], (x * .094, 1.150, -.02)], .004, 'wire', n=4, bone='LHead')
    s.tube([(.016, 1.128, -.140), (0, 1.140, -.146), (-.016, 1.128, -.140)], .0045, 'wire', n=4, bone='LHead'); s.bone('Hat', (0, 1.235, .03), 'LHead'); turned(s, [(.002, 1.335), (.056, 1.331), (.082, 1.298), (.088, 1.244), (.158, 1.236), (.154, 1.222), (.002, 1.222)], 'straw', c=(0, 0, .035), n=18, bone='Hat'); turned(s, [(.0875, 1.244), (.094, 1.244), (.092, 1.272), (.0855, 1.272)], 'band', c=(0, 0, .035), n=18, cap0=False, cap1=False, bone='Hat'); [s.blob((.080 + .020 * math.cos(b), 1.262 + .020 * math.sin(b), -.012), (.016, .016, .014), 'coral', n=6, k=4, bone='Hat') for b in np.linspace(0, TAU, 6)[:-1]]; s.blob((.084, 1.262, -.022), .011, 'wire', n=6, k=4, bone='Hat')
    # (what's in it by the end)
    s.bone('Quill', (-.070, 1.268, .035), 'Hat'); q = vec(-.074, 1.255, .035); s.tube([q, q + [-.05, .14, .06], q + [-.13, .27, .15]], [.005, .004, .002], 'wire', n=4, bone='Quill'); s.sheet(lambda u, v: q + vec(-.03 - .12 * v - .02 * v * v, .10 + .24 * v, .035 + .15 * v) + vec(.62, .30, -.2) * ((u - .5) * .15 * math.sin(math.pi * min(1, .1 + .82 * v))), 4, 6, .006, 'emerald', bone='Quill'); c_ = q + [-.120, .272, .135]; s.blob(c_, (.034, .040, .018), 'amberlit', n=9, k=5, rot=(20, 0, 26), bone='Quill'); s.blob(c_ + [.002, -.002, -.012], (.018, .022, .014), 'sapphirelit', n=8, k=4, rot=(20, 0, 26), bone='Quill')
    for side, x in SIDES:                # feet that don't quite reach; wings that do
        l = 'Shank' + side; s.bone(l, (x * .085, .43, -.17), 'Seat'); s.tube([(x * .085, .45, -.02), (x * .085, .45, -.17), (x * .085, .30, -.22), (x * .085, .16, -.21)], [.055, .045, .020, .017], 'shank', n=7, bone=l); s.loft([((x * .085, .175, -.21), .024, .024), ((x * .085, .135, -.215), .032, .038), ((x * .085, .105, -.245), .036, .066), ((x * .085, .095, -.245), .034, .062)], 'shoe', n=9, bone=l)
    s.bone('Paper', (0, .80, -.20), 'Body')
    for side, x in SIDES:
        s.tube(bend([(x * .145, .80, .05), (x * .28, .70, -.10), (x * .31, .82, -.27)], 6), even([.062, .056, .034]), 'dun', n=8, bone=chain([(x * .145, .80, .05), (x * .28, .70, -.10), (x * .31, .82, -.27)], ['Body', 'Paper'], soft=.5)); [s.spike((x * .30, .82 + .024 * k, -.27), (x * .265, .83 + .032 * k, -.300), .013, 'hide', n=4, steps=1, bone='Paper') for k in (-1, 0, 1)]
        g = lambda u, v, x=x: vec(x * lerp(0, .34, u), .66 + .50 * v, -.33 + .075 * u + .012 * math.sin(u * 5) * v); s.sheet(g, 3, 3, .006, 'paper', bone='Paper'); e = lambda u, v, w, h, x=x, m='ink': s.sheet(lambda a, b: g(u + (a - .5) * w, v + (b - .5) * h) - vec(0, 0, .0052), 2, 1, .002, m, bone='Paper')
        e(.5, .92, .80, .055 if x < 0 else .03); [e(.28 + .44 * c, .80 - .056 * k, .36 if (k + c) % 4 else .24, .016) for c in (0, 1) for k in range(12) if not (x < 0 and k < 5) and not (x > 0 and c == 1 and k > 6)]
        if x < 0: e(.5, .66, .72, .24); s.blob(g(.5, .655) - vec(0, 0, .008), (.042, .050, .004), 'paper', n=10, k=3, bone='Paper')
        else: e(.72, .27, .34, .24); s.blob(g(.72, .27) - vec(0, 0, .008), (.040, .020, .004), 'paper', n=8, k=3, bone='Paper')
    return s


def garden():
    """x right, z ahead. His place is at (-.35, .1). Terrace, a round trellis with roses all over it, clipped box, two rose trees in tubs."""
    s = Sculpt('Garden'); s.crease = 44; rng = np.random.RandomState(12); s.paint('lawn', 'foliage', C(.40, .62, .28)); s.paint('flag', 'stone', C(.82, .76, .68)); s.paint('flagB', 'stone', C(.70, .60, .58)); s.paint('box', 'foliage', C(.18, .40, .20)); s.paint('boxB', 'leaf', C(.22, .48, .22), color2=C(.40, .64, .28)); s.paint('white', 'wood', C(.94, .92, .88)); s.paint('stem', 'wood', C(.38, .30, .20)); s.paint('leafA', 'leaf', C(.24, .50, .24), color2=C(.44, .68, .32)); s.paint('rose', 'plain', C(.96, .42, .54), brush=.14); s.paint('blush', 'plain', C(1, .78, .76), brush=.14); s.paint('wine', 'plain', C(.74, .10, .26), brush=.14); s.paint('tub', 'glaze', C(.22, .34, .66)); s.paint('gold', 'gilt', C(.98, .80, .36)); s.paint('soil', 'plain', C(.30, .22, .17))
    s.bone('Floor', (0, 0, 0)); s.rings([[vec(math.sin(a) * r, y, math.cos(a) * r * .92) for a in np.linspace(0, TAU, 37)[:-1]] for r, y in ((2.75, -.03), (2.66, .05), (1.3, .065), (.02, .07))], 'lawn', cap0=False, bone='Floor'); c0 = vec(-.35, 0, .1)
    for r0, r1, n, o in ((.06, .46, 6, 0), (.50, .90, 10, .2), (.94, 1.42, 14, 0)):
        for k in range(n):
            a0, a1 = TAU * (k + .03 + o) / n, TAU * (k + .97 + o) / n; P = [(math.sin(a) * r, math.cos(a) * r) for a, r in [(lerp(a0, a1, q), r1) for q in (0, .5, 1)] + [(lerp(a1, a0, q), r0) for q in ((0, .5, 1) if r0 > .1 else (0, 1))]]; s.slab(P[::-1], .030, 'flag' if (k + n // 4) % 2 else 'flagB', c=(c0[0], .078, c0[2]), rot=(90, 0, 0), bone='Floor')

    def bloom(p, r, m, bone, d=(0, 0, 1)):
        d = vec(*d); d /= np.linalg.norm(d); u = np.cross(d, [0, 1, .1]); u /= np.linalg.norm(u); w = np.cross(d, u); s.blob(p, (r * .72,) * 3, m, n=7, k=5, bone=bone); [s.blob(p + (u * math.cos(b) + w * math.sin(b)) * r * .62 + d * r * .10, (r * .52, r * .52, r * .40), m, n=6, k=4, bone=bone) for b in np.linspace(0, TAU, 6)[:-1]]; s.blob(p + d * r * .62, (r * .30,) * 3, 'wine' if m != 'wine' else 'rose', n=6, k=4, bone=bone)
    s.bone('Arch', (-.35, .05, -1.55)); q = vec(-.35, .90, -1.55); ring = lambda r, a: q + vec(math.sin(a) * r, math.cos(a) * r, 0); lim = math.radians(118)
    for r in (1.66, 1.98): s.tube([ring(r, a) for a in np.linspace(-lim, lim, 33)], .030, 'white', n=6, bone='Arch')
    for k in range(29):
        a = lerp(-lim, lim, k / 28); d = .11 if k < 28 else 0; s.tube([ring(1.66, a) + [0, 0, .01], ring(1.98, a + d) + [0, 0, .01]], .014, 'white', n=4, bone='Arch'); s.tube([ring(1.66, a + d) - [0, 0, .01], ring(1.98, a) - [0, 0, .01]], .014, 'white', n=4, bone='Arch')
    for sg in (-1, 1): e = ring(1.82, sg * lim); s.box((e[0], .10, -1.55), (.46, .16, .20), 'flag', bevel=.02, bone='Arch')
    for sg in (-1, 1):                   # up it, both sides, and nearly meeting
        V = [ring(1.82 + .13 * math.sin(k * 1.9 + sg), sg * lerp(lim, .10, k / 12)) + [0, 0, .05 * math.cos(k * 1.4)] for k in range(13)]; s.tube(bend(V, 26), even([.038, .030, .022, .010]), 'stem', n=6, bone='Arch')
        for j, p in enumerate(bend(V, 25)):
            for k in range(4):
                a = rng.uniform(0, TAU); d = vec(math.cos(a), math.sin(a), rng.uniform(-.3, .7)); d /= np.linalg.norm(d); w = np.cross(d, [0, 0, 1]); w /= np.linalg.norm(w) + 1e-9; L = rng.uniform(.13, .20); s.sheet(lambda u, v, p=p, d=d, w=w, L=L: p + d * L * v + w * (u - .5) * L * .72 * math.sin(math.pi * min(1, .12 + .86 * v)), 1, 3, .008, 'leafA', bone='Arch')
            if j % 2 == 0: bloom(p + [rng.uniform(-.10, .10), rng.uniform(-.08, .08), .09], rng.uniform(.075, .115), ('rose', 'blush', 'wine')[(j // 2) % 3], 'Arch', (rng.uniform(-.4, .4), .2, 1))
    for i, (a0, a1) in enumerate(((52, 78), (86, 128), (-78, -52), (-128, -86))):
        b = 'Box%d' % i; mid = math.radians((a0 + a1) / 2); s.bone(b, (math.sin(mid) * 2.36, .04, math.cos(mid) * 2.36 * .92)); A = np.linspace(math.radians(a0), math.radians(a1), 7); H = .34 if i % 2 == 0 else .52
        prof = lambda a: [vec(math.sin(a) * r, y, math.cos(a) * r * .92) for r, y in ((2.20, .03), (2.18, H - .04), (2.24, H), (2.48, H), (2.54, H - .04), (2.52, .03))]; s.rings([prof(a) for a in A], 'box', bone=b)
        for k in range(36):
            a = rng.uniform(A[0], A[-1]); r, y, o = ((2.175, rng.uniform(.06, H), (-1, .3)), (rng.uniform(2.22, 2.5), H, (0, 1)), (2.54, rng.uniform(.06, H), (1, .3)))[k % 3]; p = vec(math.sin(a) * r, y, math.cos(a) * r * .92); d = vec(math.sin(a) * o[0], o[1], math.cos(a) * o[0]); d /= np.linalg.norm(d); w = np.cross(d, rng.normal(size=3)); w /= np.linalg.norm(w); s.sheet(lambda u, v, p=p, d=d, w=w: p + (d * .4 + np.cross(d, w)) * .070 * v + w * (u - .5) * .060 * (1 - .7 * v), 1, 1, .008, 'boxB', bone=b)
        for a in (A[0], A[-1]):
            p = vec(math.sin(a) * 2.36, H + .13, math.cos(a) * 2.36 * .92); s.blob(p, .175, 'box', n=11, k=7, bone=b)
            for k in range(22):
                d = rng.normal(size=3); d /= np.linalg.norm(d); w = np.cross(d, rng.normal(size=3)); w /= np.linalg.norm(w); s.sheet(lambda u, v, p=p, d=d, w=w: p + d * .165 + (d * .4 + np.cross(d, w)) * .070 * v + w * (u - .5) * .060 * (1 - .7 * v), 1, 1, .008, 'boxB', bone=b)
    for i, (x, z) in enumerate(((-2.12, .55), (2.34, .72))):
        b = 'Tub%d' % i; p = vec(x, .07, z); s.bone(b, p); turned(s, [(.14, 0), (.19, .05), (.225, .27), (.245, .30), (.225, .33), (.195, .30), (.001, .28)], 'tub', c=tuple(p), n=16, bone=b); turned(s, [(.206, .14), (.214, .14), (.220, .17), (.212, .17)], 'gold', c=tuple(p), n=16, cap0=False, cap1=False, bone=b); s.tube(bend([p + [0, .27, 0], p + [.03, .55, .02], p + [0, .86, 0]], 5), .028, 'stem', n=7, bone=b); c = p + [0, 1.08, 0]; s.blob(c, .235, 'box', n=11, k=7, bone=b)
        for k in range(46):
            y = 1 - 2 * (k + .5) / 46; a = k * 2.39996; d = vec(math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)); w = np.cross(d, rng.normal(size=3)); w /= np.linalg.norm(w)
            if k % 4 == 1: bloom(c + d * .245, .070, ('rose', 'blush', 'wine')[(k // 4 + i) % 3], b, d)
            else: s.sheet(lambda u, v, d=d, w=w: c + d * .215 + (d * .5 + np.cross(d, w)) * .13 * v + w * (u - .5) * .10 * math.sin(math.pi * min(1, .15 + .8 * v)), 1, 2, .008, 'leafA', bone=b)
    return s


def light():
    """The window, on the floor: 1 m to its edge. All of it's thinner than a coin."""
    s = Sculpt('Light'); s.crease = 20; glazier(s)
    for k in range(15):
        a = TAU * k / 15; h = TAU / 15 / 2; c = [GLASS[(k + d) % 5][0] + 'lit' for d in ((0, 2, 3, 1) if k % 2 == 0 else (3, 1, 0, 2))]; P = lambda *q: [(math.sin(a + b * h) * r, math.cos(a + b * h) * r) for r, b in q][::-1]
        s.slab(P((.17, -.74), (.17, .74), (.40, .80), (.40, 0), (.40, -.80)), .012, c[0], c=(0, .012, 0), rot=(90, 0, 0), bone=None); s.slab([(math.sin(a) * .505 + math.sin(b) * .060, math.cos(a) * .505 + math.cos(b) * .060) for b in np.linspace(0, TAU, 11)[:-1]][::-1], .012, c[1], c=(0, .012, 0), rot=(90, 0, 0)); s.slab(P((.61, -.78), (.61, 0), (.61, .78), (.86, .80), (1.0, 0), (.86, -.80)), .012, c[2], c=(0, .012, 0), rot=(90, 0, 0))
    s.slab([(math.sin(b) * .13, math.cos(b) * .13) for b in np.linspace(0, TAU, 15)[:-1]][::-1], .012, 'amberlit', c=(0, .012, 0), rot=(90, 0, 0)); return s


def posy():
    s = Sculpt('Posy'); rng = np.random.RandomState(3); s.paint('leafA', 'leaf', C(.24, .54, .24), color2=C(.50, .74, .34)); s.paint('stem', 'plain', C(.30, .52, .24)); s.paint('gold', 'plain', C(1, .84, .30)); glazier(s)
    for k, (x, z, h, m) in enumerate(((0, 0, .34, 'ruby'), (.13, .06, .24, 'violet'), (-.11, .08, .27, 'amber'), (.02, -.13, .20, 'sapphire'))):
        p = vec(x * .4, 0, z * .4); q = vec(x, h, z); s.tube(bend([p, lerp(p, q, .5) + [0, .03, 0], q], 5), [.012, .011, .010, .009, .008, .008], 'stem', n=5); s.blob(q + [0, .012, 0], (.024, .018, .024), 'gold', n=7, k=4)
        for j in range(6):
            a = TAU * j / 6 + k; d = vec(math.cos(a), .32, math.sin(a)); w = vec(-math.sin(a), 0, math.cos(a)); s.sheet(lambda u, v, q=q, d=d, w=w: q + d * .095 * v + w * (u - .5) * .085 * math.sin(math.pi * min(1, .15 + .72 * v)), 2, 3, .006, m + 'lit')
        a = k * 2.1; d = vec(math.cos(a), .5, math.sin(a)); w = vec(-math.sin(a), 0, math.cos(a)); s.sheet(lambda u, v, p=p, d=d, w=w: p + d * .20 * v - vec(0, .10 * v * v, 0) + w * (u - .5) * .08 * math.sin(math.pi * min(1, .1 + .88 * v)), 2, 4, .006, 'leafA')
    return s


def blossom():
    """Open, as made. Petal k's hinged at its foot; shut (thrown in 88 degrees or so) they're a bud, taller than a man."""
    s = Sculpt('Blossom'); s.crease = 60; s.paint('petal', 'plain', C(.98, .48, .60), color2=C(1, .82, .78), brush=.10); s.paint('inner', 'plain', C(1, .72, .62), brush=.10); s.paint('vein', 'plain', C(.90, .26, .44)); s.paint('sepal', 'leaf', C(.24, .52, .26), color2=C(.52, .74, .34)); s.paint('gold', 'glow', C(1, .82, .30), hot=C(1, 1, .78), cool=C(1, .60, .20)); s.bone('Bed', (0, 0, 0))
    for ring, (n, r0, L, W, lift, m) in enumerate(((8, .50, 1.05, .70, .24, 'petal'), (8, .42, .78, .56, .40, 'inner'))):
        for k in range(n):
            a = TAU * (k + .5 * ring) / n; d, w = vec(math.sin(a), 0, math.cos(a)), vec(math.cos(a), 0, -math.sin(a)); b = 'P%d' % (ring * n + k); c = d * r0 + [0, .05 + .03 * ring, 0]; s.bone(b, c, 'Bed'); wide = lambda v: W * math.sin(math.pi * min(1, .14 + .70 * v)) ** .8 * (1 if v < .85 else 1 - 2.2 * (v - .85)); f = lambda u, v, o=0., c=c, d=d, w=w: c + d * L * v + w * (u - .5) * wide(v) + vec(0, lift * v ** 2.2 + .34 * wide(v) * (2 * abs(u - .5)) ** 2 * (1 - .5 * v) + .012 * (k % 2) + o, 0); s.sheet(f, 6, 7, .016, m, bone=b)
            [s.tube([f(.5 + q * .30 * v, v, .010) for v in (.06, .3, .55, .8)], [.012, .010, .007, .002], 'vein', n=4, flat=(1, .5), bone=b) for q in (-1, 0, 1)]
    for k in range(8):
        a = TAU * (k + .5) / 8; d, w = vec(math.sin(a), 0, math.cos(a)), vec(math.cos(a), 0, -math.sin(a)); s.sheet(lambda u, v, d=d, w=w: d * (.44 + 1.02 * v) + w * (u - .5) * .36 * math.sin(math.pi * min(1, .2 + .8 * v)) + vec(0, .035 + .05 * math.sin(math.pi * v), 0), 2, 5, .012, 'sepal', bone='Bed')
    for k in range(18):
        a = TAU * k / 18; d = vec(math.sin(a), 0, math.cos(a)); q = d * (.40 + .05 * (k % 2)) + [0, .20 + .05 * (k % 3), 0]; s.tube([d * .33 + [0, .02, 0], d * .37 + [0, .13, 0], q], [.008, .006, .005], 'sepal', n=4, bone='Bed'); s.blob(q, (.020, .026, .020), 'gold', n=6, k=4, bone='Bed')
    s.lathe([(.30, .02), (.34, .055), (.47, .06), (.52, .02)], 'sepal', n=24, cap0=False, cap1=False, bone='Bed'); return s


def make(shelf):
    p = peacock(); shelf.put(p, tall=1.75, texels=384, reel=strutting, free=tuple('Lit%d' % i for i in range(RIBS))); shelf.put(lady(), texels=256, free=('Quill',)); shelf.put(garden(), texels=512, ground=None); shelf.put(light(), texels=128, ground=None); shelf.put(posy(), texels=96, ground=None); shelf.put(blossom(), texels=256, ground=None)


def sounds(desk):
    rng = np.random.RandomState(6); tap = lambda f=2400: lay((0, hiss(.012, f * .6, f * 2.4) * fall(.012, .003), 1), (0, bell(f, .05, (1, 1.7), half=.008), .4)); desk.put('Steps', lay(*[(.5 * k + d, tap(1700 + 200 * (k % 2)), v) for k in range(5) for d, v in ((0, 1), (.035, .5))]), .07); desk.put('Ahem', lay((0, throat(.16, [(0, 210), (1, 180)], 'eh', breath=.5, size=.8) * env(.16, (0, 0), (.02, 1), (.16, 0)), .8), (.26, throat(.42, [(0, 180), (.4, 260), (1, 200)], 'mm', to='oh', breath=.4, size=.8) * env(.42, (0, 0), (.04, 1), (.42, 0)), 1)), .11)
    desk.put('Paper', lay(*[(float(t), hiss(.05, 1500, 8000) * fall(.05, .012), float(v)) for t, v in zip(np.sort(rng.uniform(0, .42, 13)), rng.uniform(.3, 1, 13))]), .07); desk.put('Rattle', lay(*[(.021 * k, hiss(.018, 2200, 7000) * fall(.018, .005), .4 + .6 * math.sin(math.pi * k / 30)) for k in range(30)]), .09); desk.put('Open', lay(*[(.055 * k, lay((0, tap(1500 + 90 * k), 1), (0, bell(523 * 2 ** ((0, 2, 4, 7, 9)[k % 5] / 12 + k // 5), .5, (1, 2, 3.2), half=.10), .35)), 1) for k in range(15)]), .10)
    chord = lambda ks, d, k0=.0: sum((tone(d, 220 * 2 ** (k / 12), shake=.004) + .5 * tone(d, 440 * 2 ** (k / 12), shake=.003) + .25 * tone(d, 660 * 2 ** (k / 12))) for k in ks); harp = lambda ks, gap, d: lay(*[(gap * i, bell(440 * 2 ** (k / 12), d, (1, 2, 3.01), half=.25), .6) for i, k in enumerate(ks)]); desk.put('Window', room(lay((0, chord((0, 4, 7, 12, 16), 3.0) * env(3.0, (0, 0), (.25, 1), (1.6, .7), (3.0, 0)), .5), (.0, harp((12, 16, 19, 24, 28), .05, 1.8), .8)), 1.6, .45), .16)
    desk.put('Glide', room(lay((0, chord((0, 7, 14), 2.4) * env(2.4, (0, 0), (1.6, .8), (2.4, 0)), .25), (0, harp((0, 4, 7, 9, 12, 16, 19, 21, 24, 28, 31), .19, .9), 1)), 1.2, .4), .12); desk.put('Bud', lay((0, moving(.5, [(0, 200), (1, 900)], [(0, 900), (1, 3600)]) * env(.5, (0, 0), (.3, 1), (.5, 0)), .8), (0, thump(.4, 90, .10, 1.2), .8)), .12); desk.put('Bloom', room(lay((0, thump(.6, 74, .16, 1.0), .7), (0, chord((5, 9, 12, 17), 2.2) * env(2.2, (0, 0), (.06, 1), (2.2, 0)), .4), (.02, harp((5, 9, 12, 17, 21, 24, 29), .045, 1.8), 1)), 1.5, .45), .17)
    desk.put('Shut', lay(*[(.018 * k, tap(2400 - 90 * k), .5 + .03 * k) for k in range(15)], (.27, lay((0, tap(900), 1), (0, thump(.10, 200, .02, 1.4), .8)), 1.6)), .10); desk.put('Hm', throat(.55, [(0, 330), (.35, 430), (1, 390)], 'mm', breath=.3, size=.55) * env(.55, (0, 0), (.06, 1), (.4, .7), (.55, 0)), .10); desk.put('Glad', lay((0, throat(.30, [(0, 520), (.5, 900), (1, 760)], 'ah', breath=.3, size=.6) * env(.30, (0, 0), (.03, 1), (.30, 0)), 1), (.34, throat(.34, [(0, 560), (.5, 980), (1, 700)], 'ah', breath=.3, size=.6) * env(.34, (0, 0), (.03, 1), (.34, 0)), .9), *[(.02 + .09 * k, hiss(.07, 300, 2200) * env(.07, (0, 0), (.03, 1), (.07, 0)), .5) for k in range(6)]), .11)
