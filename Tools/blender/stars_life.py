"""Life's creatures."""
from performance import *          # noqa: F401,F403  (the moves)
from spellkit import *             # noqa: F401,F403  (the workshop)

GREEN, SPRING, MOSS, BARK, PINK, CREAM = C(.30, .66, .24), C(.68, .92, .34), C(.24, .44, .18), C(.42, .28, .17), C(1, .55, .74), C(1, .96, .84)


def green(b):
    b.paint('leafA', 'leaf', GREEN, color2=SPRING); b.paint('leafB', 'leaf', MOSS, color2=GREEN); b.paint('bark', 'wood', BARK); b.paint('barkB', 'wood', C(.30, .20, .13)); b.paint('moss', 'fur', C(.34, .56, .22)); b.paint('petal', 'leaf', PINK, color2=C(1, .88, .94), veins=False); b.paint('petalB', 'leaf', C(1, .84, .42), color2=C(1, .97, .78), veins=False); b.paint('sap', 'glow', C(.62, 1, .42), hot=C(1, 1, .8), cool=C(.20, .74, .30)); b.paint('gold', 'metal', C(1, .82, .38))


def bloom(s, at, r, n=6, mat='petal', heart='sap', up=(0, 1, 0), bone=None, rows=1, cup=30, tilt=0.0):
    """A flower: petals round a heart, facing 'up'."""
    up = np.array(up, float); up /= np.linalg.norm(up); a = np.cross(up, [0, 0, 1.0] if abs(up[2]) < .9 else [1.0, 0, 0]); a /= np.linalg.norm(a); c = np.cross(up, a); F = np.stack([a, up, c], 1); at = np.array(at, float); kw = dict(bone=bone) if bone else {}
    for q in range(rows):
        k = 1 - .28 * q
        for i in range(n):
            t = (i + .5 * (q % 2)) * 360 / n + tilt; s.slab([(-.10 * r * k, .08 * r), (.10 * r * k, .08 * r), (.34 * r * k, .55 * r * k), (.20 * r * k, .95 * r * k), (0, 1.04 * r * k), (-.20 * r * k, .95 * r * k), (-.34 * r * k, .55 * r * k)], .030 * r + .004, mat, c=at + up * (.05 * r * q), rot=F @ euler(0, t, 0) @ euler(90 - cup - 16 * q, 0, 0), bulge=.05 * r, **kw)
    s.blob(at + up * .07 * r, .22 * r, heart, n=8, k=4, **kw)


# ------------------------------------------------------------------ 136: Thorn Volley
@hold('ThornBow', long_=True)
def _(self, H, x):
    s = self.s; green(s); P = bend([H + [0, -.62, .06], H + [0, -.40, -.16], H + [0, 0, -.10], H + [0, .40, -.16], H + [0, .62, .06]], 12); s.tube(P, [.014, .026, .034, .036, .034, .030, .032, .030, .034, .036, .034, .026, .014], 'bark', n=6); s.tube([P[0], H + [0, 0, .10], P[-1]], .006, 'gold', n=4)
    for i in (2, 4, 8, 10):
        s.spike(P[i], P[i] + [.02, .03 * (1 if i > 6 else -1), -.12], .020, 'leafB', n=4, steps=1)
    [s.slab([(0, 0), (.05, .08), (0, .18), (-.05, .08)], .008, 'leafA', c=P[i], rot=(30, 90 * k, 20)) for i, k in ((0, 1), (12, 3), (12, 2))]


@star(136, 'Thorn Volley', tall=2.0, does='stay', voice='Biped', pitch=1.3, see=1)
def archer(b):
    b = figure('Spell_136', species='Hedgehog', build='Small', skin=[.66, .48, .30], belly=[1, .90, .72], mark=[.36, .24, .16], hair=[.46, .32, .20], outfit='Tunic', main=[.24, .52, .22], second=[.52, .36, .22], trim=[1, .84, .36], hat='Ranger', hatColor=[.26, .50, .20], cape=True, extra=[.42, .24, .14], right='None', left='ThornBow', gem=[.6, 1, .4], eyes=[.4, .8, .3], brows=9)
    s = b.s; green(s); q = b.at('Chest') + [.10, .44, .26]; s.loft([(q + [-.10, -.34, 0], .070, .070), (q, .085, .085), (q + [.008, .03, 0], .095, .095)], 'bark', n=8, bone='Chest')
    for i in range(5):                  # thorns for arrows in its quiver, one on the string
        a = i * 1.26; p = q + [.045 * math.sin(a), .0, .045 * math.cos(a)]; s.tube([p, p + [.03, .20, .01]], .010, 'bark', n=4, bone='Chest'); s.slab([(0, 0), (.04, .05), (0, .13), (-.04, .05)], .006, 'leafA', c=p + [.028, .16, .01], rot=(0, 60 * i, 0), bone='Chest')
    h = b.at('HandL'); b.j('Arrow', 'HandL', h); s.tube([h + [0, .0, .42], h + [0, .0, -.34]], .013, 'bark', n=5, bone='Arrow'); s.spike(h + [0, 0, -.30], h + [0, 0, -.52], .036, 'sap', n=5, steps=1, bone='Arrow'); [s.slab([(0, 0), (.05, .03), (.05, .14), (0, .12)], .006, 'leafA', c=h + [0, 0, .28], rot=euler(0, 0, 120 * k) @ euler(90, 0, 0), bone='Arrow') for k in range(3)]
    b.shed('leaves', 'Hips', b.at('Hips'), 'arrive show leave', r=.6, k=.9, rate=14); b.shed('sparkle', 'Arrow', h + [0, 0, -.45], 'show idle attack', r=.05, k=.8, rate=12, colour=((.6, 1, .4), (1, 1, .7))); b.shed('leaves', 'Arrow', h + [0, 0, -.2], 'attack', (.47, .60), way=(0, 0, -1), cone=30, r=.1, k=1.1, rate=150, speed=(2., 5.)); return b


@shot(136)
def _(s):
    green(s); s.tube([(0, 0, .55), (0, 0, -.30)], .022, 'bark', n=5); s.spike((0, 0, -.24), (0, 0, -.62), .075, 'sap', n=6, steps=2)
    for k in range(3):
        s.slab([(0, 0), (.12, .06), (.12, .30), (0, .24)], .012, 'leafA', c=(0, 0, .26), rot=euler(0, 0, 120 * k) @ euler(90, 0, 0)); s.spike((0, 0, -.05 + .1 * k), (.13 * math.sin(k * 2.1), .13 * math.cos(k * 2.1), .05 + .1 * k), .025, 'leafB', n=4, steps=1)


@moves(136)
def _(m):
    def draw(c, a, z, up=0.0, k=1.0):   # bow arm out before it, side on, the string drawn to its cheek; let go at z
        c.k('Hips', ry=[(a, 0), (a + .06, 62), (z + .05, 62), (z + .12, 0)]); c.k('Head', ry=[(a, 0), (a + .06, -58), (z + .05, -58), (z + .12, 0)]); c.k('ArmL', rx=[(a, 0), (a + .06, -10), (z + .05, -10), (z + .12, 0)], rz=[(a, 0), (a + .06, -72 - up), (z + .05, -72 - up), (z + .12, 0)]); c.k('ForeL', rx=[(a, 0), (a + .06, 8), (z + .05, 8), (z + .12, 0)]); c.grip('L', on=None, rx=[(a, 0), (a + .06, -up), (z + .05, -up), (z + .12, 0)])
        c.k('ArmR', rz=[(a, 0), (a + .05, -40), (z - .005, 66 + up), (z + .02, 84 + up), (z + .06, 70), (z + .12, 0)], rx=[(a, 0), (a + .05, -70), (z - .01, 6), (z + .06, 10), (z + .12, 0)]); c.k('ForeR', rx=[(a, 0), (a + .05, -20), (z - .01, -4), (z + .12, 0)], ry=[(a, 0), (z - .01, 0)], rz=[(a, 0), (a + .06, -30), (z - .005, -118), (z + .02, -60), (z + .12, 0)])
        c.k('Arrow', z=[(a, 0), (a + .05, 0), (z - .005, -.24 * k), (z + .01, .5), (z + .02, 1.4), (min(1, z + .09), 1.4), (min(1, z + .13), 0)], s=[(z, 1), (z + .02, .02), (min(1, z + .14), .02), (min(1, z + .16), 1)]); c.k('Chest', rx=[(a, 0), (a + .06, 0), (z, -4), (z + .12, 0)])
    a = enter(m, 'leap'); a.k('ArmL', rx=[(.66, 0), (.80, -30), (1, 0)])
    s = m.show; draw(s, .06, .22, 10); draw(s, .30, .44, 24); s.k('Hips', y=[(.50, 0), (.55, -.10), (.60, 0)]); twirl(s, .52, .62, 1, .55); s.air([(.52, 0), (.545, 1), (.60, 1), (.62, 0)]); draw(s, .66, .86, 4, 1.2); m.cries.append(.76); s.w('Bob', env=[(.68, 0), (.72, 1), (.84, 1), (.86, 0)], x=(.006, 30))
    i = m.idle; breathe(i, 2, 1.2); i.k('Hips', ry=30); i.k('Head', ry=-26); i.k('ArmL', rx=-24); i.k('ForeL', rx=-20); i.grip('L', on=None, rx=-6)
    t = m.attack; draw(t, .08, .5, 2, 1.3); t.w('Bob', env=[(.30, 0), (.40, 1), (.49, 1), (.5, 0)], x=(.007, 26)); t.foot('L', [(.08, (0, 0, 0)), (.16, (0, .10, .16)), (.22, (0, 0, .30)), (.80, (0, 0, .30)), (.95, (0, 0, 0))])
    k = m.strike; hop(k, .15, .45, .34); k.k('ArmL', rx=[(0, 0), (.25, -160), (.6, -150), (1, 0)]); k.k('ArmR', rx=[(0, 0), (.25, -60), (.6, -60), (1, 0)], rz=[(0, 0), (.25, 20), (1, 0)])
    l = m.leave; l.k('Chest', rx=[(.08, 0), (.22, 34), (.32, 30), (.44, 0)]); l.k('ArmR', rx=[(.08, 0), (.22, -70), (.32, -70), (.44, 0)], ry=[(.08, 0), (.22, -60), (.32, -60), (.44, 0)]); away(m, 'leap', .44)


# ------------------------------------------------------------------ 137: Verdant Bloom (it mends)
@star(137, 'Verdant Bloom', tall=2.2, card=.60, does='stay', voice='Spirit', pitch=1.5, see=1)
def dormouse(b):
    b.coat('Mouse', skin=[.94, .70, .42], belly=[1, .95, .82], mark=[.70, .46, .28], eyes=[.35, .24, .2], brows=4); green(b); b.paint('stem', 'plain', C(.42, .72, .28)); b.s.flies = True
    b.j('Hips', 'Bob', (0, .95, 0)); b.j('Chest', 'Hips', (0, 1.18, 0)); b.s.tube(bend([(0, 0, .05), (.10, .32, .10), (-.05, .62, .04), (0, .92, 0)], 7), even([.09, .07, .06, .075]), 'stem', n=7, bone=across([('Bob', -9), ('Hips', .5)], 1, .5))
    for i in range(4):                  # leaves at its foot
        a = i * 90 + 20; b.s.slab([(0, 0), (.20, .22), (.16, .60), (0, .86), (-.16, .60), (-.20, .22)], .025, 'leafA' if i % 2 else 'leafB', c=(0, .10, .04), rot=euler(0, a, 0) @ euler(62, 0, 0), bulge=.03, bone='Bob')
    for q, (n, r, cup) in enumerate(((7, .98, 6), (7, .84, 34), (5, .66, 58))):      # the flower it lives in: three rounds of petals that open and shut
        for i in range(n):
            t = (i + .5 * q) * math.tau / n; d = np.array([math.sin(t), 0, math.cos(t)]); jn = b.j('Petal%s%d' % ('ABC'[q], i), 'Hips', np.array([0, .96, 0]) + d * .10); R = euler(0, math.degrees(t), 0) @ euler(90 - cup, 0, 0); b.s.slab([(-.09, 0), (.09, 0), (.27 * r, .42 * r), (.19 * r, .84 * r), (0, 1.0 * r), (-.19 * r, .84 * r), (-.27 * r, .42 * r)], .03, 'petal' if q != 1 else 'petalB', c=np.array([0, .96, 0]) + d * .08, rot=R, bulge=.05, bone=jn)
    b.s.blob((0, 1.00, 0), (.26, .12, .26), 'petalB', n=10, k=4, bone='Hips'); b.s.loft([((0, 1.02, .02), .20, .19), ((0, 1.22, .02), .25, .23), ((0, 1.42, .0), .21, .19), ((0, 1.56, -.02), .13, .12)], 'skin', n=10, bone='Chest'); b.s.blob((0, 1.24, -.10), (.19, .22, .16), 'belly', n=9, k=5, bone='Chest'); b.j('Head', 'Chest', (0, 1.52, -.02)); b.put = b.head((0, 1.54, -.03), (0, 0, 0), .98)
    for side, x in SIDES:
        S = np.array([x * .18, 1.44, -.02]); b.arm(side, S, S + [x * .14, -.14, -.08], S + [x * .04, -.10, -.26], (.055, .046, .038, .036), 'skin', 'none'); b.shed('petals', 'Hand' + side, S + [x * .04, -.10, -.3], 'show', (.40, .86), r=.1, k=.9, rate=26)
    bloom(b.s, b.put((.16, .52, -.06)), .13, 5, 'petal', 'sap', (.4, 1, -.3), 'Head'); b.tail([(0, 1.08, .20), (.10, 1.0, .46), (.34, 1.02, .60), (.44, 1.20, .50)], [.05, .07, .09, .03], 'skin', joints=2, root='Hips', loose=(.10, .2, .001)); b.mark('mouth', 'Chest', (0, 1.6, -.3))
    b.shed('petals', 'Hips', (0, 1.3, 0), 'arrive show idle attack strike leave', r=.8, k=.9, rate=12); b.shed('sparkle', 'Hips', (0, 1.2, 0), 'show attack strike', r=.7, k=1.1, rate=24, colour=((.7, 1, .5), (1, 1, .8))); b.shed('hearts', 'Chest', (0, 1.5, 0), 'show attack', (.46, .9), r=.5, k=.9, rate=12); b.shed('glow', 'Hips', (0, 1.1, 0), 'show attack', (.45, .9), r=.05, k=1.6, rate=9, colour=((.5, 1, .5), (1, 1, .7))); return b


@shot(137)
def _(s):
    green(s); bloom(s, (0, 0, 0), .34, 6, 'petal', 'sap', (0, 0, -1), rows=2, cup=20)


@moves(137)
def _(m):
    P = [('Petal%s%d' % ('ABC'[q], i), (i + .5 * q) * math.tau / n, q) for q, n in enumerate((7, 7, 5)) for i in range(n)]

    def shut(c, ks):                    # 1: folded up into a bud, 0: as it's made, under 0: wide open
        for n, t, q in P:
            f = (math.cos(t) * -1, math.sin(t) * -1 * -1); c.k(n, rx=[(u, -(62, 40, 20)[q] * v * f[0]) for u, v in ks], rz=[(u, -(62, 40, 20)[q] * v * f[1]) for u, v in ks])
    a = m.arrive; grow(a, 0, .62); shut(a, [(0, 1.1), (.62, 1.1), (.84, -.15), (1, 0)]); a.k('Hips', ry=[(0, -300), (.62, 0), (1, 0)]); a.k('Chest', y=[(0, -.35), (.70, -.35), (.90, .05), (1, 0)], s=[(0, .3), (.70, .5), (.90, 1.05), (1, 1)]); a.k('Head', rx=[(.6, 40), (.88, -8), (1, 0)])
    s = m.show; s.k('Head', rx=[(0, 0), (.08, -20), (.14, -22), (.20, 10), (.26, 0)]); s.k('Jaw', rx=[(.02, 0), (.08, 30), (.14, 28), (.20, 0)]); s.both('Arm*', rx=[(0, 0), (.08, -120), (.16, -120), (.24, 0)], rz=[(0, 0), (.08, 30), (.16, 30), (.24, 0)])      # a yawn; it wakes, sways, and flings the flower open
    s.w('Hips', env=[(.18, 0), (.26, 1), (.44, 1), (.52, 0)], rz=(12, 3)); s.w('Head', env=[(.18, 0), (.26, 1), (.44, 1), (.52, 0)], rz=(-14, 3)); shut(s, [(.40, 0), (.52, .75), (.60, -.45), (.86, -.35), (.96, 0)]); s.k('Chest', y=[(.40, 0), (.52, -.14), (.60, .16), (.84, .10), (.95, 0)]); s.both('Arm*', rx=[(.42, 0), (.52, -40), (.60, -168), (.86, -160), (.96, 0)], rz=[(.42, 0), (.52, -10), (.60, 34), (.86, 34), (.96, 0)]); twirl(s, .58, .88, 1); m.cries.append(.60)
    i = m.idle; i.w('Hips', rz=(5, 1), ry=(8, 1, .2)); breathe(i, 2, 1.2); [i.w(n, rx=(3, 2, t / 6)) for n, t, q in P]
    t = m.attack; shut(t, [(0, 0), (.42, .8), (.52, -.5), (.84, -.3), (1, 0)]); t.k('Chest', y=[(0, 0), (.42, -.14), (.52, .18), (.84, .08), (1, 0)]); cast(t, .5, .36, -150, -110); t.k('Hips', ry=[(.1, 0), (.42, -50), (.56, 360), (1, 360)])
    k = m.strike; k.both('Arm*', rx=[(0, 0), (.2, -130), (.7, -130), (1, 0)], rz=[(0, 0), (.2, 20), (.32, -10), (.44, 20), (.56, -10), (.7, 20), (1, 0)]); k.w('Hips', rz=(7, 2))
    l = m.leave; l.k('ArmR', rx=[(0, 0), (.10, -150), (.34, -150), (.46, 0)], rz=[(.10, 0), (.16, 24), (.22, -14), (.28, 24), (.34, 0)]); shut(l, [(.36, 0), (.62, 1.1), (1, 1.1)]); l.k('Chest', y=[(.38, 0), (.58, -.35), (1, -.35)], s=[(.38, 1), (.60, .5), (1, .3)]); l.k('Hips', ry=[(.5, 0), (1, 500)]); shrink(l, .60, 1)


# ------------------------------------------------------------------ 140: Rejuvenate (it mends)
@star(140, 'Rejuvenate', tall=2.6, does='stay', voice='Spirit', pitch=1.25, see=.95)
def doe(b):
    b.coat('Doe', skin=[.97, .97, .94], belly=[1, 1, 1], mark=[.80, .88, .74], hair=[.9, 1, .8], eyes=[.45, .95, .5], brows=4); green(b)
    b.quad(H=1.18, L=1.16, G=.255, neck=(.56, .28), nr=(.86, .62, .52), k=.98, legs=(.098, .064, .036, .034), foot='hoof', r=.055, hump=.0, tuck=.80, necks=2)
    for side, x in SIDES:               # antlers of living branches, in flower
        q = b.put((x * .08, .46, .02)); P = bend([q, q + [x * .14, .22, .08], q + [x * .30, .42, .06], q + [x * .34, .68, -.02]], 6); b.s.tube(P, [.028, .025, .022, .018, .014, .010, .005], 'bark', n=5, bone='Head')
        for i, d in ((2, (.16, .10, -.10)), (3, (-.05, .20, .10)), (5, (.16, .10, .04))):
            e = P[i] + np.array([d[0] * x, d[1], d[2]]); b.s.tube([P[i], e], [.014, .006], 'bark', n=4, bone='Head'); bloom(b.s, e, .085, 5, 'petal' if i != 3 else 'petalB', 'sap', (x * .3, 1, -.2), 'Head')
        b.s.slab([(0, 0), (.05, .07), (0, .16), (-.05, .07)], .008, 'leafA', c=P[6], rot=(20, 40, 0), bone='Head'); b.shed('petals', 'Head', P[4], 'arrive show idle attack strike leave', r=.2, k=.8, rate=5)
        for z, bn in ((-.40, 'Chest'), (-.05, 'Chest'), (.34, 'Hips')):
            b.s.blob((x * .252, 1.24, z), (.02, .045, .045), 'sap', n=7, k=3, bone=bn)
        for g, z in (('F', -.46), ('B', .46)):
            b.shed('leaves', 'Foot' + g + side, (x * .17, .06, z), 'show attack', r=.05, k=.7, rate=9); b.shed('sparkle', 'Foot' + g + side, (x * .17, .06, z), 'arrive show attack leave', r=.05, k=.8, rate=8, colour=((.6, 1, .5), (1, 1, .8)))
    for i in range(9):                  # a collar of leaves and flowers
        a = i * math.tau / 9; c = np.array([math.sin(a) * .20, 1.50 + .10 * math.cos(a), -.62 - .05 * math.cos(a)]); b.s.slab([(0, 0), (.07, .09), (0, .22), (-.07, .09)], .010, 'leafA' if i % 2 else 'leafB', c=c, rot=euler(0, 0, -math.degrees(a)) @ euler(-24, 0, 0), bone='Neck')
    b.tail([(0, 1.30, .66), (0, 1.32, .80), (0, 1.22, .88)], [.05, .075, .02], 'skin', joints=1, steps=4); b.shed('glow', 'Chest', (0, 1.3, -.2), 'show attack', (.44, .9), r=.05, k=1.8, rate=9, colour=((.5, 1, .55), (1, 1, .8))); b.shed('hearts', 'Chest', (0, 1.6, 0), 'show attack', (.48, .9), r=.7, rate=9); b.mark('mouth', 'Chest', (0, 1.4, -.7)); return b


@shot(140)
def _(s):
    green(s)
    for i in range(10):                 # a rolling wreath
        a = i * math.tau / 10; c = np.array([math.sin(a) * .38, math.cos(a) * .38, 0]); s.slab([(0, -.12), (.10, .0), (0, .20), (-.10, .0)], .016, 'leafA' if i % 2 else 'leafB', c=c, rot=(0, 0, -math.degrees(a) - 70))
        if i % 3 == 0:
            bloom(s, c + [0, 0, -.04], .13, 5, 'petal', 'sap', (0, 0, -1))
    s.ringtube((0, 0, 0), .37, .022, 'bark', n=16, k=4)


@moves(140)
def _(m):
    a = m.arrive; grow(a, 0, .3); gait(a.during(0, .70), 3, .55, .34, 'trot', env=[(0, 1), (.85, 1), (1, 0)], dip=.05); a.k('Bob', z=[(0, -5), (.70, 0)]); a.k('Neck', rx=[(.6, 0), (.80, 34), (1, 0)]); a.k('Head', rx=[(.6, 0), (.80, 14), (1, 0)])
    s = m.show; s.k('Neck', rx=[(0, 0), (.08, 54), (.18, 56), (.26, 0), (.50, 0), (.60, -14), (.82, -12), (.94, 0)]); s.k('Neck2', rx=[(0, 0), (.08, 30), (.18, 32), (.26, 0)]); s.k('Head', ry=[(.10, 0), (.13, 14), (.16, -14), (.19, 0)]); gait(s.during(.24, .50), 3, .46, .42, 'trot', env=[(0, 0), (.15, 1), (.85, 1), (1, 0)], dip=.06); s.k('Bob', ry=[(.24, 0), (.50, 360), (1, 360)]); rear(s, .54, .88, 32, -.10); roar(s, .70, .20, up=10, jaw=12, chest=0)
    i = m.idle; breathe(i, 2, 1.2); i.w('Neck', ry=(12, 1)); i.w('Tail', ry=(24, 3)); i.foot('FL', [(0, (0, 0, 0)), (.2, (0, .14, .04)), (.5, (0, .14, .04)), (.7, (0, 0, 0)), (1, (0, 0, 0))])
    t = m.attack; rear(t, .06, .50, 26, -.08); t.k('Neck', rx=[(.05, 0), (.36, -20), (.52, 40), (.74, 34), (.95, 0)]); t.k('Head', rx=[(.05, 0), (.36, -10), (.52, 26), (.74, 22), (.95, 0)]); t.k('Hips', y=[(.46, 0), (.52, -.08), (.74, -.06), (.9, 0)])
    k = m.strike; k.k('Neck', rx=[(0, 0), (.3, -16), (.7, -10), (1, 0)]); k.w('Head', rz=(6, 2)); breathe(k, 1)
    l = m.leave; l.k('Neck', rx=[(0, 0), (.14, 46), (.28, 46), (.42, 0)]); l.foot('FL', [(.04, (0, 0, 0)), (.14, (0, .10, .26)), (.28, (0, .10, .26)), (.42, (0, 0, 0))]); l.k('Hips', y=[(.04, 0), (.16, -.14), (.28, -.14), (.42, 0)]); away(m, 'leap', .46)


# ------------------------------------------------------------------ 142: Grove Stag
@star(142, 'Grove Stag', tall=3.6, does='charge', voice='Beast', pitch=.7, see=.78)
def stag(b):
    b.coat('Stag', skin=[.46, .32, .20], belly=[.86, .76, .54], mark=[.26, .18, .12], hair=[.34, .56, .22], horn=[.50, .36, .22], eyes=[.6, 1, .4], brows=16); green(b)
    b.quad(H=1.34, L=1.46, G=.35, neck=(.58, .38), nr=(1.0, .78, .62), k=1.28, legs=(.145, .095, .058, .054), foot='hoof', r=.082, hump=.12, tuck=.88, necks=2)
    for side, x in SIDES:               # a wood of its own for antlers
        q = b.put((x * .08, .48, .04)); P = bend([q, q + [x * .24, .26, .14], q + [x * .56, .50, .10], q + [x * .74, .92, -.10]], 7); b.s.tube(P, [.062, .056, .050, .044, .036, .026, .016, .006], 'bark', n=6, bone='Head')
        for i, d, L in ((1, (.10, .30, -.22), 1), (3, (-.10, .36, -.10), 1), (4, (.26, .22, .12), 1), (5, (-.06, .34, .10), .8)):
            e = P[i] + np.array([d[0] * x, d[1], d[2]]) * L; b.s.tube(bend([P[i], (P[i] + e) / 2 + [x * .04, 0, 0], e], 3), [.036, .028, .018, .006], 'bark', n=5, bone='Head'); [b.s.blob(e + [.05 * math.sin(k * 2.1), -.01 + .05 * (k % 2), .05 * math.cos(k * 2.1)], .10, 'leafA' if k % 2 else 'leafB', n=7, k=3, bone='Head') for k in range(3)]
        [b.s.blob(P[7] + [.07 * math.sin(k * 1.6), .05 * (k % 2), .07 * math.cos(k * 1.6)], .12, 'leafA' if k % 2 else 'leafB', n=7, k=3, bone='Head') for k in range(4)]; b.shed('leaves', 'Head', P[6], 'arrive show idle attack strike leave', r=.4, k=1., rate=7); b.shed('sparkle', 'Head', P[4], 'show attack', r=.5, k=1., rate=10, colour=((.6, 1, .4), (1, 1, .7)))
    for i in range(12):                 # a mantle of moss and leaves over its shoulders
        a = math.radians(-100 + 200 * i / 11); z = -.50 + .07 * (i % 3); b.s.slab([(0, .02), (.12, -.10), (.10, -.30), (0, -.42), (-.10, -.30), (-.12, -.10)], .016, ('leafA', 'leafB', 'moss')[i % 3], c=(math.sin(a) * .35, 1.52 + .34 * math.cos(a), z), rot=euler(0, 0, -math.degrees(a)) @ euler(18, 0, 0), bone='Chest')
    b.s.tube(bend([(0, 1.80, -.42), (0, 1.80, 0), (0, 1.68, .50)], 5), [.10, .17, .19, .18, .14, .05], 'moss', n=8, flat=(1.5, .6), bone=across([('Chest', -9), ('Hips', .1)], 2, .3))
    for z, x, bn in ((-.2, .15, 'Chest'), (.05, -.12, 'Chest'), (.30, .10, 'Hips')):      # mushrooms, a flower
        b.s.tube([(x, 1.82, z), (x, 1.94, z)], .024, 'belly', n=5, bone=bn); b.s.blob((x, 1.95, z), (.07, .045, .07), 'petal', n=8, k=3, bone=bn)
    b.tail([(0, 1.50, .82), (0, 1.40, .98), (0, 1.24, 1.0)], [.06, .09, .02], 'hair' if 'hair' in b.s.paints else 'moss', joints=1, steps=4)
    b.shed('dust', 'Hips', (0, .08, -.3), 'show attack', (.24, 1), r=.5, k=1.2, rate=26); b.shed('leaves', 'Hips', (0, .5, .4), 'attack', (.5, 1), r=.6, k=1.3, rate=70); n = b.put((0, .16, -.42)); b.shed('mist', 'Head', n, 'show idle', way=(0, -.2, -1), cone=16, r=.04, k=.6, rate=8, speed=(1., 2.)); b.shed('leaves', 'Hips', (0, .6, -.8), 'strike', (0, .3), r=.6, k=1.4, rate=260, speed=(2., 6.)); b.shed('dust', 'Hips', (0, .1, -.6), 'strike', (0, .3), r=.6, k=1.8, rate=130); return b


@moves(142)
def _(m):
    a = enter(m, 'gallop'); a.k('Neck', rx=[(.5, 0), (.70, -14), (.86, 6), (1, 0)]); shakeoff(a, .78, 1, 10, 3)
    s = m.show; paw_ = lambda c, u, g='FR': c.foot(g, [(u, (0, 0, 0)), (u + .03, (0, .30, .24)), (u + .055, (0, .04, .20)), (u + .09, (0, 0, -.18)), (u + .11, (0, 0, 0))], [(u, 0), (u + .03, 30), (u + .06, 0)])
    s.k('Neck', rx=[(0, 0), (.06, 30), (.30, 34), (.38, 0), (.50, 0), (.62, -10), (.90, 0)], ry=[(.06, 0), (.12, 16), (.20, -16), (.28, 0)]); [paw_(s, u) for u in (.05, .16)]; paw_(s, .27, 'FL'); rear(s, .46, .80, 40, -.14); roar(s, .62, .20, up=16, jaw=24, chest=3); stomp(s, 'FL', .92, .3, (0, 0, .08))
    i = m.idle; breathe(i, 2, 1.4); paw_(i, .2); i.w('Neck', ry=(8, 1)); i.w('Tail', ry=(20, 3))
    t = m.attack; t.k('Neck', rx=[(0, 0), (.24, -16), (.46, 12), (.60, 46), (.94, 50), (1, 30)]); t.k('Neck2', rx=[(.44, 0), (.60, 16), (1, 16)]); t.k('Head', rx=[(.44, 0), (.60, 26), (.94, 30), (1, 6)]); [paw_(t, u) for u in (.06, .22)]; t.k('Hips', y=[(.34, 0), (.46, -.12), (.54, 0)]); gait(t.during(.47, 1), 3, 1.0, .40, 'gallop', env=[(0, 0), (.12, 1), (1, 1)], dip=.10, run=11)
    k = m.strike; k.k('Neck', rx=[(0, 30), (.18, -34), (.5, -20), (1, 0)]); k.k('Neck2', rx=[(0, 16), (.2, -8), (1, 0)]); k.k('Head', rx=[(0, 6), (.18, -26), (.6, 0)]); k.k('Hips', rx=[(0, 0), (.16, -14), (.45, 0)]); k.foot('FL', [(0, (0, 0, 0)), (.16, (0, .34, .1)), (.42, (0, 0, 0))]); k.foot('FR', [(0, (0, 0, 0)), (.16, (0, .28, .16)), (.45, (0, 0, 0))])
    l = m.leave; roar(l, .20, .16, up=18, jaw=24, chest=3); away(m, 'gallop', .42)


# ------------------------------------------------------------------ 144: Wellspring (it mends)
@star(144, 'Wellspring', tall=2.4, card=.32, does='stay', voice='Biped', pitch=1.2, see=.92)
def spring(b):
    b = figure('Spell_144', species='Otter', build='Stout', skin=[.56, .40, .28], belly=[.98, .88, .70], mark=[.36, .25, .18], hair=[.5, .36, .26], outfit='Robe', main=[.20, .56, .60], second=[.92, .98, .92], trim=[1, .86, .42], hat='FlowerCrown', hatColor=[1, .6, .78], sash=True, extra=[.52, .86, .50], right='None', left='None', beard='Short', gem=[.4, .9, 1], eyes=[.3, .6, .4], brows=6)
    s = b.s; green(s); s.paint('water', 'gem', C(.42, .84, .98)); s.paint('foam', 'plain', C(.94, 1, 1), brush=.1); s.paint('jar', 'plain', C(.88, .58, .38), edge=.4); s.paint('jarB', 'plain', C(.24, .52, .60), edge=.4); h = np.array([0, 1.36, -.52]); b.j('Urn', 'Chest', h)
    s.lathe([(.07, -.26), (.15, -.24), (.24, -.08), (.25, .04), (.18, .18), (.11, .24), (.15, .31), (.13, .32), (.09, .24)], 'jar', n=12, c=None) if False else s.loft([((h[0], h[1] + y, h[2]), r, r) for r, y in ((.09, -.26), (.16, -.23), (.245, -.08), (.25, .04), (.18, .18), (.11, .24), (.16, .32), (.10, .30))], 'jar', n=12, bone='Urn'); s.belt(h + [0, .0, 0], .252, .252, .07, .012, 'jarB', n=12, bone='Urn'); s.blob(h + [0, .30, 0], (.115, .04, .115), 'water', n=10, k=3, bone='Urn')
    for x in (-1, 1):
        s.ringtube(h + [x * .235, .12, 0], .07, .018, 'jar', n=8, k=4, bone='Urn')
    for i in range(6):                  # beads of the spring that ring him
        a = i * math.tau / 6; n = 'Bead%d' % i; b.j(n, 'Hips', (0, 1.10, 0)); s.blob((0, 1.10, 0), (.085, .10, .085), 'water', n=8, k=5, bone=n); b.shed('drips', n, (0, 1.06, 0), 'show idle attack', r=.03, k=.7, rate=5)
    s.loft([((0, .02, 0), .86, .86), ((0, .10, 0), .98, .98), ((0, .22, 0), 1.02, 1.02), ((0, .24, 0), .92, .92), ((0, .14, 0), .86, .86)], 'jarB', n=16, bone='Bob'); s.blob((0, .17, 0), (.90, .035, .90), 'water', n=16, k=3, bone='Bob')
    for i in range(5):
        a = i * math.tau / 5 + .3; p = np.array([math.sin(a) * .74, .20, math.cos(a) * .74]); s.blob(p, (.13, .02, .13), 'leafA', n=8, k=2, bone='Bob'); bloom(s, p + [0, .02, 0], .11, 6, 'petal', 'petalB', bone='Bob') if i % 2 == 0 else None
    t = h + [0, .34, 0]; b.shed('drips', 'Urn', t, 'arrive show idle strike leave', way=(0, 1, 0), cone=14, r=.05, k=1., rate=20, speed=(1.4, 2.4)); b.shed('drips', 'Urn', t, 'show attack', (.46, .86), way=(0, 1, 0), cone=20, r=.06, k=1.5, rate=190, speed=(3.4, 6.)); b.shed('splash', 'Bob', (0, .24, 0), 'arrive show idle attack strike leave', r=.7, k=.9, rate=7); b.shed('bubbles', 'Bob', (0, .3, 0), 'arrive show idle attack strike leave', r=.8, k=.9, rate=9); b.shed('sparkle', 'Urn', t, 'show attack', (.4, .9), r=.4, k=1.2, rate=40, colour=((.6, 1, .8), (1, 1, 1))); b.mark('mouth', 'Urn', t); return b


@shot(144)
def _(s):
    green(s); s.paint('water', 'gem', C(.42, .84, .98)); s.paint('foam', 'plain', C(.94, 1, 1), brush=.1); s.loft([((0, 0, -.18), .02, .02, dict(tilt=(90, 0, 0))), ((0, 0, -.12), .13, .13, dict(tilt=(90, 0, 0))), ((0, 0, .02), .19, .19, dict(tilt=(90, 0, 0))), ((0, 0, .20), .12, .12, dict(tilt=(90, 0, 0))), ((0, 0, .46), .01, .01, dict(tilt=(90, 0, 0)))], 'water', n=10); s.blob((-.06, .08, -.08), .045, 'foam', n=6, k=3); [s.slab([(0, 0), (.06, .08), (0, .20), (-.06, .08)], .010, 'leafA', c=(.10 * math.sin(a), .10 * math.cos(a), .16), rot=euler(0, 0, -math.degrees(a)) @ euler(60, 0, 0)) for a in (0, 2.1, 4.2)]


@moves(144)
def _(m):
    def ring(c, turns, r=.72, y=.0, env=None):
        for i in range(6):
            c.w('Bead%d' % i, env, x=(r, turns, i / 6), z=(r, turns, i / 6 + .25), y=(.12, turns * 2, i / 3, y))
    def hug(c, ks, lift=0):             # both hands to the urn, wherever it goes
        c.both('Arm*', rx=[(t, -54 - 44 * v) for t, v in ks], ry=[(t, -22) for t, v in ks]); c.both('Fore*', rx=[(t, -30 + 18 * v) for t, v in ks], ry=[(t, -30) for t, v in ks])
    a = enter(m, 'rise', high=1.6); ring(a, 1, .72, 0, [(0, 0), (.6, 0), (1, 1)]); hug(a, [(0, 0), (1, 0)]); a.k('Urn', y=[(0, 0), (.6, 0), (.78, .10), (1, 0)])
    s = m.show; ring(s, 4, .74, 0, [(0, 1), (.46, 1), (.56, 1.5), (.84, 1.5), (1, 1)]); hug(s, [(0, 0), (.06, 0), (.12, .3), (.18, -.2), (.24, .3), (.30, -.2), (.36, 0), (.46, -.25), (.56, 1.7), (.84, 1.6), (.96, 0), (1, 0)]); s.k('Urn', y=[(0, 0), (.06, 0), (.12, .14), (.18, -.06), (.24, .14), (.30, -.06), (.36, 0), (.46, -.12), (.56, .78), (.84, .74), (.96, 0), (1, 0)], z=[(.46, 0), (.56, .12), (.84, .12), (.96, 0)], rz=[(.04, 0), (.12, 10), (.18, -10), (.24, 10), (.30, -10), (.36, 0)], ry=[(.5, 0), (.90, 360), (1, 360)]); s.k('Head', rx=[(0, 0), (.08, 24), (.16, 24), (.22, 0), (.46, 0), (.56, -20), (.84, -18), (.95, 0)], rz=[(.2, 0), (.28, 12), (.36, 0)]); s.k('Jaw', rx=[(.52, 0), (.58, 20), (.82, 18), (.9, 0)]); s.w('Hips', env=[(0, 0), (.06, 1), (.36, 1), (.42, 0)], rz=(4, 4)); m.cries.append(.60)
    i = m.idle; ring(i, 1); hug(i, [(0, 0), (.5, .1), (1, 0)]); breathe(i, 2, 1.3); i.w('Urn', y=(.03, 2)); i.w('Head', rz=(5, 1))
    t = m.attack; ring(t, 3, .74, 0, [(0, 1), (.42, .45), (.54, 1.8), (.8, 1.2), (1, 1)]); hug(t, [(0, 0), (.34, -.3), (.44, -.3), (.52, 1.6), (.80, 1.4), (1, 0)]); t.k('Urn', y=[(0, 0), (.34, -.12), (.44, -.14), (.52, .74), (.80, .64), (1, 0)], z=[(.44, 0), (.52, .22), (.8, .18), (1, 0)], rx=[(.44, 0), (.52, 26), (.80, 22), (1, 0)]); t.k('Chest', rx=[(.1, 0), (.42, -12), (.52, 12), (.8, 8), (1, 0)]); t.k('Jaw', rx=[(.46, 0), (.54, 22), (.8, 0)])
    k = m.strike; ring(k, 1); hug(k, [(0, 0), (1, 0)]); hop(k, .2, .5, .16); k.k('Head', rz=[(0, 0), (.3, 12), (.6, -12), (1, 0)])
    l = m.leave; ring(l, 2, .72, 0, [(0, 1), (.5, 1), (.8, 0), (1, 0)]); hug(l, [(0, 0), (1, 0)]); l.k('Head', rx=[(0, 0), (.14, 22), (.30, 22), (.42, 0)]); l.k('Chest', rx=[(0, 0), (.14, 16), (.30, 16), (.42, 0)]); away(m, 'sink', .44, high=1.6)


# ------------------------------------------------------------------ 145: Bloom of Renewal (it mends)
@star(145, 'Bloom of Renewal', tall=3.2, does='stay', voice='Spirit', pitch=1.3, see=.62)
def peacock(b):
    b.coat('Songbird', skin=[.16, .54, .52], belly=[.42, .84, .60], mark=[.10, .30, .40], hair=[1, .62, .80], eyes=[1, .86, .4], brows=6); green(b); b.paint('legs', 'skin', C(.92, .70, .36)); b.paint('quillA', 'leaf', C(.30, .70, .40), color2=C(.86, .96, .46), veins=False); b.paint('covert', 'leaf', C(.22, .60, .58), color2=C(.42, .84, .62), veins=False)
    b.trunk([(.44, .98, .08, .08, .08), (.30, .99, .18, .16, .17), (.06, 1.02, .25, .23, .25), (-.16, 1.08, .26, .24, .27), (-.32, 1.16, .19, .19, .20), (-.40, 1.24, .12, .12, .12)], 'skin', (0, 1.0, .16), (0, 1.08, -.14), n=12); b.neck([(0, 1.16, -.26), (0, 1.40, -.44), (0, 1.62, -.40), (0, 1.76, -.46)], [.18, .115, .09, .092], 'skin', names=('Neck', 'Neck2'), steps=8); put = b.head((0, 1.76, -.46), (4, 0, 0), .72)
    for side, x in SIDES:
        b.feathered(side, (.18, 1.18, -.12), .86, .46, ('skin', ['quillA'], 'covert'), rows=(8, 7), arm=.045); b.leg('', side, [(.12, .94, .05), (.13, .62, -.05), (.13, .20, .08), (.13, .08, .04)], [.085, .042, .026, .024], 'legs', foot='talon', r=.046, pad='legs', parent='Hips')
    for i in range(3):                  # flowers for a crest
        x = (i - 1) * .06; e = put((x * 2.6, .80 - .10 * abs(i - 1), .04)); b.s.tube([put((x, .46, -.02)), e], .010, 'bark', n=4, bone='Head'); bloom(b.s, e, .085, 5, 'petal' if i != 1 else 'petalB', 'sap', (x * 2, 1, -.4), 'Head')
    b.j('Fan', 'Hips', (0, 1.04, .36))
    for i in range(11):                 # its fan: a spray of blossoming stems
        f = (i - 5) / 5; n = b.j('Stem' + 'ABCDEFGHIJK'[i], 'Fan', (0, 1.04, .38)); a = math.radians(84 * f); L = 1.52 - .16 * abs(f); e = np.array([math.sin(a) * L, 1.04 + math.cos(a) * L, .52]); q = np.array([math.sin(a) * L * .5, 1.04 + math.cos(a) * L * .5, .50]); b.s.tube([np.array([0, 1.04, .38]), q, e], [.022, .016, .010], 'bark', n=4, bone=n); bloom(b.s, e, .23, 6, 'petal' if i % 2 else 'petalB', 'sap', (0, .1, -1), n, rows=2, cup=16)
        for u in (.40, .62, .80):
            p = lerp(np.array([0, 1.04, .38]), e, u) + [0, 0, .04]; [b.s.slab([(0, 0), (.07, .10), (0, .28), (-.07, .10)], .010, 'leafA' if i % 2 else 'leafB', c=p, rot=euler(0, 0, -math.degrees(a) + z), bone=n) for z in (-42, 42)]
        if i % 2 == 0:
            b.shed('petals', n, e, 'show attack strike', r=.14, k=.9, rate=6)
    b.shed('sparkle', 'Fan', (0, 1.9, .5), 'show attack', r=1.0, k=1.2, rate=30, colour=((.7, 1, .5), (1, .8, .95))); b.shed('hearts', 'Chest', (0, 1.4, 0), 'show attack', (.5, .9), r=.8, rate=9); b.shed('petals', 'Hips', (0, 1.0, 0), 'arrive idle leave', r=.7, k=.9, rate=14); b.mark('mouth', 'Chest', (0, 1.5, -.6)); return b


@shot(145)
def _(s):
    green(s); bloom(s, (0, 0, -.1), .30, 6, 'petalB', 'sap', (0, 0, -1), rows=2, cup=34)
    for k in range(2):
        s.tube([(math.sin(t * 7 + k * 3.14) * (.05 + .14 * t), math.cos(t * 7 + k * 3.14) * (.05 + .14 * t), .75 * t) for t in np.linspace(0, 1, 9)], [.014, .020, .022, .022, .020, .016, .012, .008, .003], 'bark', n=4)
        [s.slab([(0, 0), (.05, .07), (0, .18), (-.05, .07)], .008, 'leafA', c=(math.sin(t * 7 + k * 3.14) * .15, math.cos(t * 7 + k * 3.14) * .15, .75 * t), rot=(20, 90 * k, 60 * t)) for t in (.4, .7)]


@moves(145)
def _(m):
    S = ['Stem' + q for q in 'ABCDEFGHIJK']

    def fan(c, ks):                     # 0: folded behind it, a train; 1: spread as it's made
        for i, j in enumerate(S):
            f = (i - 5) / 5; c.k(j, rz=[(t, -84 * f * (1 - v) * -1) for t, v in ks])
        c.k('Fan', rx=[(t, -96 * (1 - v)) for t, v in ks])
    a = m.arrive; gait(a.during(0, .74), 4, .30, .16, env=[(0, 1), (.9, 1), (1, 0)], dip=.02); a.k('Bob', z=[(0, -3.2), (.74, 0)]); grow(a, 0, .3); fan(a, [(0, 0), (1, 0)]); a.both('Wing*', ry=74, rz=-16); a.both('Wing2*', ry=40); a.w('Neck', env=[(0, 1), (.7, 1), (.8, 0)], rx=(10, 4, .2)); shakeoff(a, .78, 1, 12, 3)
    s = m.show; fan(s, [(0, 0), (.10, 0), (.24, 1.06), (.30, 1), (.94, 1), (1, 1)]); s.both('Wing*', ry=[(0, 74), (.10, 74), (.24, 20), (.50, 46), (.60, 0), (.86, 0), (.96, 56), (1, 56)], rz=[(0, -16), (.10, -16), (.24, 10), (.50, -6), (.60, 34), (.86, 28), (.96, -10), (1, -10)]); s.both('Wing2*', ry=[(0, 40), (.12, 40), (.24, 0), (.9, 0), (1, 30)]); s.k('Bob', ry=[(.28, 0), (.40, 34), (.52, -34), (.60, 0)]); [s.w(j, env=[(.24, 0), (.30, 1), (.94, 1), (1, .3)], rz=(2.6, 14, i * .5), rx=(3, 5, i / 11)) for i, j in enumerate(S)]; gait(s.during(.28, .56), 4, .20, .16, env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], dip=.02); roar(s, .68, .24, up=20, jaw=18, chest=6)
    i = m.idle; fan(i, [(0, 1), (1, 1)]); i.both('Wing*', ry=56, rz=-10); i.both('Wing2*', ry=30); breathe(i, 2, 1.3); [i.w(j, rz=(1.4, 2, q / 11), rx=(3, 1, q / 11)) for q, j in enumerate(S)]; i.w('Neck', ry=(14, 1))
    t = m.attack; fan(t, [(0, 1), (.40, .45), (.52, 1.12), (.62, 1), (1, 1)]); t.both('Wing*', ry=[(0, 56), (.20, 0), (.44, -20), (.54, 40), (.8, 30), (1, 56)], rz=[(0, -10), (.20, 20), (.44, 40), (.54, -10), (1, -10)]); t.both('Wing2*', ry=[(0, 30), (.2, 0), (.8, 0), (1, 30)]); t.k('Bob', ry=[(.06, 0), (.46, 360), (1, 360)], y=[(.10, 0), (.30, .4), (.50, 0)]); t.air([(.1, 0), (.16, 1), (.46, 1), (.5, 0)]); t.k('Chest', rx=[(.2, 0), (.44, -14), (.54, 20), (.8, 12), (1, 0)]); t.k('Neck', rx=[(.2, 0), (.44, -16), (.54, 24), (.8, 10), (1, 0)])
    k = m.strike; fan(k, [(0, 1), (1, 1)]); k.both('Wing*', ry=[(0, 56), (.3, 10), (.7, 10), (1, 56)], rz=[(0, -10), (.3, 26), (.7, 22), (1, -10)]); k.both('Wing2*', ry=[(0, 30), (.3, 0), (.7, 0), (1, 30)]); [k.w(j, rz=(2.6, 5, q * .5)) for q, j in enumerate(S)]
    l = m.leave; fan(l, [(0, 1), (.20, 1), (.44, 0), (1, 0)]); l.both('Wing*', ry=[(0, 56), (1, 74)], rz=[(0, -10), (1, -16)]); l.both('Wing2*', ry=[(0, 30), (1, 40)]); l.k('Neck', rx=[(0, 0), (.12, 40), (.26, 40), (.40, 0)]); l.k('Chest', rx=[(0, 0), (.12, 18), (.26, 18), (.40, 0)]); away(m, 'whirl', .46)


# ------------------------------------------------------------------ 146: Wildwood Stampede
def woodboar(s, k=1.0, bone=None):
    """One of its herd, running: carved of branches."""
    green(s); kw = dict(bone=bone) if bone else {}; along(s, [(.46 * k, .52 * k, .10 * k, .10 * k, .10 * k), (.30 * k, .54 * k, .22 * k, .20 * k, .20 * k), (-.02 * k, .58 * k, .26 * k, .24 * k, .24 * k), (-.28 * k, .56 * k, .22 * k, .20 * k, .20 * k), (-.44 * k, .50 * k, .15 * k, .14 * k, .13 * k), (-.62 * k, .44 * k, .10 * k, .09 * k, .08 * k)], 'bark', n=8, **kw)
    for x in (-1, 1):
        s.spike((x * .08 * k, .40 * k, -.54 * k), (x * .17 * k, .56 * k, -.70 * k), .030 * k, 'belly' if 'belly' in s.paints else 'gold', n=5, curl=(x * .03, 0, -.03), **kw); s.blob((x * .125 * k, .60 * k, -.40 * k), .034 * k, 'sap', n=6, k=3, **kw); s.slab([(0, 0), (.06 * k, .08 * k), (0, .20 * k), (-.06 * k, .08 * k)], .012, 'leafA', c=(x * .12 * k, .68 * k, -.28 * k), rot=(-20, x * 40, x * -40), **kw)
        for z, d in ((-.24, -.20), (.26, .22)):
            s.tube([(x * .15 * k, .42 * k, z * k), (x * .17 * k, .24 * k, (z + d * .7) * k), (x * .16 * k, .08 * k, (z + d * 1.7) * k)], [.075 * k, .050 * k, .030 * k], 'barkB', n=6, **kw)
    for i in range(6):
        s.blob((0 + .07 * math.sin(i * 2), (.78 + .03 * (i % 2)) * k, (-.26 + .12 * i) * k), .11 * k, 'leafA' if i % 2 else 'leafB', n=7, k=3, **kw)


@star(146, 'Wildwood Stampede', tall=3.1, does='stay', voice='Beast', pitch=.55, see=.92)
def aurochs(b):
    b.coat('Ox', skin=[.44, .30, .19], belly=[.74, .58, .38], mark=[.24, .16, .11], hair=[.34, .56, .22], horn=[.86, .74, .50], eyes=[.6, 1, .4], brows=18); green(b); b.s.paints['skin'] = dict(kind='wood', color=np.array([.46, .31, .20]))
    b.quad(H=1.24, L=1.62, G=.46, neck=(.10, .40), nr=(.96, .80, .66), k=1.55, legs=(.20, .145, .098, .092), foot='hoof', r=.125, hump=.34, tuck=.92, tilt=(14, 0, 0), stance=1.05)
    for side, x in SIDES:               # horns that never stopped growing
        q = b.put((x * .22, .46, .04)); P = bend([q, q + [x * .34, .02, .02], q + [x * .62, .24, -.10], q + [x * .66, .62, -.20]], 6); b.s.tube(P, [.095, .090, .080, .066, .050, .032, .006], 'bark', n=7, bone='Head'); [b.s.slab([(0, 0), (.07, .10), (0, .24), (-.07, .10)], .010, 'leafA' if i % 2 else 'leafB', c=P[i], rot=(20 * i, 50 * i, x * -30), bone='Head') for i in (3, 4, 5, 6)]
        for i in range(3):
            z = -.50 + .52 * i; b.s.tube([(x * .42, 1.62 - .10 * i, z), (x * .50, 1.30 - .06 * i, z + .10), (x * .42, .98, z + .04)], [.03, .05, .02], 'barkB', n=5, bone='Chest' if i < 2 else 'Hips')
    for i in range(15):                 # a thicket on its shoulders
        a = i * 2.4; r = .42 * math.sqrt(i / 15); b.s.blob((math.sin(a) * r, 2.00 - .5 * r, -.40 + math.cos(a) * r * 1.3), .20 - .05 * r, 'leafA' if i % 3 else 'leafB', n=8, k=4, bone='Chest')
    for x, z in ((.16, -.62), (-.20, -.24), (.05, .0)):
        bloom(b.s, (x, 2.16, z), .15, 6, 'petal' if x > 0 else 'petalB', 'sap', (x, 1, -.2), 'Chest')
    b.tail([(0, 1.36, .94), (0, 1.06, 1.12), (0, .70, 1.14)], [.05, .035, .10], 'barkB', joints=2, loose=(.09, .2, .002)); b.shed('leaves', 'Chest', (0, 1.9, -.3), 'arrive show idle attack strike leave', r=.6, k=1.1, rate=12); n = b.put((0, .10, -.52)); b.shed('mist', 'Head', n, 'show idle attack', way=(0, -.3, -1), cone=18, r=.05, k=.8, rate=14, speed=(1.4, 2.6)); b.shed('dust', 'Hips', (0, .08, -.5), 'show', (.08, .46), r=.7, k=1.4, rate=60); b.shed('dust', 'Hips', (0, .08, -.8), 'attack', (.49, 1), r=.9, k=1.9, rate=90); b.shed('leaves', 'Hips', (0, .4, -.6), 'attack', (.49, .9), r=1.0, k=1.4, rate=110, speed=(1.5, 4.)); return b


@shot(146)
def _(s):
    woodboar(s, 1.15); s.warp(lambda p: p - np.array([0, .60, 0]))


@moves(146)
def _(m):
    a = enter(m, 'gallop'); shakeoff(a, .74, 1, 10, 3); paw_ = lambda c, u, g='FR': c.foot(g, [(u, (0, 0, 0)), (u + .03, (0, .26, .22)), (u + .055, (0, .04, .18)), (u + .09, (0, 0, -.18)), (u + .11, (0, 0, 0))], [(u, 0), (u + .03, 30), (u + .06, 0)])
    s = m.show; s.k('Head', rx=[(0, 0), (.05, 26), (.34, 28), (.40, 0)], ry=[(.05, 0), (.12, 14), (.20, -14), (.28, 14), (.36, 0)]); [paw_(s, u, g) for u, g in ((.04, 'FR'), (.14, 'FL'), (.24, 'FR'))]; stomp(s, 'FL', .42, .5, (0, 0, .1)); stomp(s, 'FR', .50, .5, (0, 0, .1)); roar(s, .66, .26, up=32, jaw=28); rear(s, .80, .96, 20, -.08); s.w('Tail', ry=(20, 5))
    i = m.idle; breathe(i, 2, 1.6); paw_(i, .22); i.w('Tail', ry=(24, 2)); i.w('Head', ry=(6, 1))
    t = m.attack; rear(t, .06, .50, 36, -.12); t.k('Hips', rx=[(.44, 0), (.50, 9), (.60, 6), (.80, 0)], y=[(.46, 0), (.51, -.14), (.66, -.08), (.84, 0)]); t.k('Head', rx=[(.05, 0), (.28, -26), (.46, -10), (.52, 24), (.62, -20), (.88, -16), (1, 0)]); t.k('Jaw', rx=[(.12, 0), (.24, 26), (.44, 20), (.50, 0), (.58, 0), (.64, 28), (.88, 24), (1, 0)])
    k = m.strike; stomp(k, 'FL', .3, .4, (0, 0, .08)); stomp(k, 'FR', .62, .4, (0, 0, .08)); k.k('Head', rx=[(0, 0), (.3, 16), (.6, -8), (1, 0)])
    l = m.leave; roar(l, .20, .16, up=26, jaw=26); away(m, 'gallop', .42)


# ------------------------------------------------------------------ 147: Verdant Titan
@star(147, 'Verdant Titan', tall=4.1, does='stay', voice='Construct', pitch=.5, see=.98)
def titan(b):
    b.coat('Bear', skin=[.42, .29, .19], belly=[.62, .46, .30], mark=[.24, .16, .11], eyes=[.6, 1, .4], brows=5); green(b); b.paint('hollow', 'plain', C(.10, .07, .06)); b.paint('stone', 'stone', C(.52, .52, .50), crack=5.); s = b.s
    b.j('Hips', 'Bob', (0, 1.22, 0)); b.j('Chest', 'Hips', (0, 1.62, 0)); b.j('Head', 'Chest', (0, 2.34, -.16)); b.j('Jaw', 'Head', (0, 2.30, -.36)); w = across([('Hips', -9), ('Chest', 1.50)], 1, .4)
    s.loft([((0, 1.02, 0), .34, .32), ((0, 1.22, 0), .46, .42), ((0, 1.55, -.02), .50, .44), ((0, 1.92, -.04), .64, .52), ((0, 2.22, -.06), .60, .48), ((0, 2.42, -.08), .36, .34)], 'bark', n=12, bone=w, shape=lambda p: p * np.array([1 + .06 * math.sin(math.atan2(p[0], p[2]) * 5), 1, 1 + .06 * math.sin(math.atan2(p[0], p[2]) * 5)])) if False else s.loft([((0, 1.02, 0), .34, .32), ((0, 1.22, 0), .46, .42), ((0, 1.55, -.02), .50, .44), ((0, 1.92, -.04), .64, .52), ((0, 2.22, -.06), .60, .48), ((0, 2.42, -.08), .36, .34)], 'bark', n=11, bone=w)
    s.loft([((0, 2.24, -.18), .26, .24), ((0, 2.42, -.20), .33, .30), ((0, 2.66, -.18), .34, .32), ((0, 2.88, -.12), .28, .28), ((0, 3.00, -.08), .16, .18)], 'bark', n=10, bone='Head'); s.box((0, 2.44, -.50), (.30, .10, .10), 'hollow', bevel=.03, bone='Head'); s.loft([((0, 2.20, -.34), .15, .10), ((0, 2.30, -.38), .20, .15), ((0, 2.38, -.38), .20, .15)], 'barkB', n=8, bone='Jaw')
    for i in range(7):                  # a beard of moss and roots
        x = (i - 3) * .062; s.tube([(x, 2.28, -.46), (x * 1.15, 2.06 - .03 * abs(3 - i) * -1, -.52), (x * .9, 1.86 + .05 * abs(3 - i), -.46)], [.036, .045, .006], 'moss', n=5, bone='Jaw')
    for x in (-1, 1):
        s.blob((x * .135, 2.64, -.455), (.080, .055, .05), 'hollow', n=8, k=3, bone='Head'); s.blob((x * .135, 2.635, -.480), (.045, .040, .030), 'sap', n=7, k=3, bone='Head'); s.tube([(x * .05, 2.70, -.50), (x * .15, 2.75, -.51), (x * .28, 2.72, -.43)], [.03, .045, .02], 'barkB', n=5, bone='Head')
    s.tube([(0, 2.68, -.48), (0, 2.58, -.58), (0, 2.51, -.55)], [.04, .06, .05], 'barkB', n=6, bone='Head'); b.mark('eye', 'Head', (0, 2.64, -.45))
    for i in range(20):                 # its crown of leaves
        a = i * 2.4; r = .62 * math.sqrt(i / 20); s.blob((math.sin(a) * r, 3.20 - .62 * r + .06 * (i % 2), -.02 + math.cos(a) * r), .27 - .10 * r, 'leafA' if i % 3 else 'leafB', n=8, k=4, bone='Head')
    for side, x in SIDES:
        b.leg('', side, [(.26, 1.14, 0), (.32, .70, -.08), (.32, .24, .02), (.32, .10, 0)], [.24, .20, .20, .24], 'bark', foot='none', parent='Hips', n=9)
        for q in range(5):              # roots for toes
            a = math.radians(-150 + 75 * q); e = np.array([x * .32 + math.sin(a) * .40, .03, math.cos(a) * .40]); s.tube([(x * .32, .16, 0), (x * .32 + math.sin(a) * .22, .13, math.cos(a) * .22), e], [.11, .08, .012], 'barkB', n=5, bone='Foot' + side)
        S = np.array([x * .62, 2.16, -.04]); b.arm(side, S, S + [x * .30, -.50, .03], S + [x * .28, -1.02, -.22], (.21, .17, .16, .19), 'bark', 'fist'); [s.blob(S + [x * .06 * math.sin(k), .14 + .04 * (k % 2), .14 * math.cos(k * 1.6)], .19, 'leafA' if k % 2 else 'leafB', n=7, k=4, bone='Arm' + side) for k in range(4)]; bloom(s, S + [x * .16, .22, -.14], .15, 6, 'petal', 'sap', (x * .5, 1, -.6), 'Arm' + side); b.shed('leaves', 'Hand' + side, S + [x * .28, -1.1, -.2], 'arrive show idle attack strike leave', r=.2, k=.9, rate=6)
    n = b.j('Rock', 'Bob', (0, .46, -1.05)); s.blob((0, .46, -1.05), (.56, .48, .52), 'stone', n=9, k=5, bone=n); s.blob((0, .75, -1.02), (.44, .22, .42), 'moss', n=9, k=4, bone=n); s.tube([(.10, .89, -1.0), (.14, 1.13, -1.0)], [.05, .035], 'bark', n=5, bone=n); [s.blob((.14 + .10 * math.sin(k * 2.1), 1.23 + .05 * (k % 2), -1.0 + .10 * math.cos(k * 2.1)), .14, 'leafA' if k % 2 else 'leafB', n=7, k=3, bone=n) for k in range(3)]
    b.mark('mouth', 'Rock', (0, .61, -1.05)); b.shed('leaves', 'Head', (0, 3.1, 0), 'arrive show idle attack strike leave', r=.7, k=1.2, rate=10); b.shed('dust', 'Hips', (0, .08, -.4), 'show', (.20, .36), r=.8, k=1.8, rate=90); b.shed('dust', 'Rock', (0, .2, -1.05), 'attack', (.10, .30), r=.5, k=1.6, rate=100); b.shed('sparkle', 'Head', (0, 2.6, -.5), 'show attack', (.45, .85), r=.4, k=1.2, rate=24, colour=((.5, 1, .4), (1, 1, .7))); b.shed('leaves', 'Head', (0, 3.0, 0), 'show', (.52, .82), r=.9, k=1.4, rate=70); return b


@shot(147)
def _(s):
    green(s); s.paint('stone', 'stone', C(.52, .52, .50), crack=5.); s.blob((0, 0, 0), (.56, .48, .52), 'stone', n=9, k=5); s.blob((0, .29, .03), (.44, .22, .42), 'moss', n=9, k=4); s.tube([(.10, .43, .05), (.14, .67, .05)], [.05, .035], 'bark', n=5); [s.blob((.14 + .10 * math.sin(k * 2.1), .77 + .05 * (k % 2), .05 + .10 * math.cos(k * 2.1)), .14, 'leafA' if k % 2 else 'leafB', n=7, k=3) for k in range(3)]


@moves(147)
def _(m):
    away_ = lambda c: c.k('Rock', s=.02, y=-1.4)
    a = enter(m, 'rise'); away_(a); a.both('Arm*', rx=[(0, -170), (.55, -160), (.80, 0)], rz=[(0, 12), (.8, 0)]); a.k('Head', ry=[(.70, 0), (.80, 16), (.90, -12), (1, 0)])
    s = m.show; away_(s); stomp(s, 'L', .24, .42, (0, 0, .10)); stomp(s, 'R', .36, .42, (0, 0, .10)); s.both('Arm*', rx=[(.40, 0), (.50, -40), (.60, -30), (.82, -30), (.95, 0)], rz=[(.40, 0), (.50, 10), (.60, 84), (.82, 78), (.95, 0)]); s.both('Fore*', rz=[(.40, 0), (.60, 50), (.82, 46), (.95, 0)]); roar(s, .68, .26, up=18, jaw=30, chest=10); s.k('Hips', y=[(.44, 0), (.54, -.10), (.62, .02), (.9, 0)]); s.during(.56, .86).w('Head', env=[(0, 0), (.2, 1), (.8, 1), (1, 0)], rz=(3, 7))
    i = m.idle; away_(i); breathe(i, 2, 1.7); i.both('Arm*', rx=[(0, -6), (.5, 6), (1, -6)], rz=6); i.w('Head', ry=(6, 1))
    t = m.attack; t.k('Rock', y=[(0, -1.4), (.12, -1.3), (.24, .0), (.30, .10), (.42, 2.55), (.46, 2.62), (.51, 1.9), (.52, 1.9), (.60, -1.4), (1, -1.4)], z=[(0, 0), (.30, 0), (.42, -.92), (.46, -1.10), (.51, .9), (.60, 0)], s=[(0, .3), (.14, 1), (.505, 1), (.53, .02), (1, .02)], rx=[(.30, 0), (.51, 60)])
    t.both('Arm*', rx=[(0, 0), (.18, -58), (.30, -54), (.42, -176), (.46, -182), (.52, -80), (.66, -40), (.92, 0)], rz=[(0, 0), (.18, -12), (.42, 6), (.52, -4), (.92, 0)]); t.both('Fore*', rx=[(0, 0), (.18, -16), (.42, -20), (.52, 0)]); t.k('Chest', rx=[(0, 0), (.18, 36), (.28, 36), (.42, -12), (.46, -16), (.53, 30), (.70, 22), (.95, 0)]); t.k('Hips', y=[(0, 0), (.18, -.20), (.28, -.20), (.42, .02), (.53, -.10), (.92, 0)]); t.k('Head', rx=[(0, 0), (.18, -20), (.42, 0), (.53, -14), (.92, 0)]); t.k('Jaw', rx=[(.40, 0), (.50, 26), (.66, 0)])
    k = m.strike; away_(k); k.k('ArmR', rx=[(0, 0), (.3, -140), (.7, -140), (1, 0)]); k.w('ForeR', env=[(.2, 0), (.35, 1), (.7, 1), (.8, 0)], rx=(24, 3, 0, -30)); roar(k, .5, .3, up=10, jaw=26, chest=4)
    l = m.leave; away_(l); l.k('Chest', rx=[(.04, 0), (.18, 30), (.30, 30), (.42, 0)]); l.k('ArmR', rx=[(.04, 0), (.18, -60), (.30, -60), (.42, 0)], ry=[(.04, 0), (.18, -40), (.30, -40), (.42, 0)]); away(m, 'sink', .44)


# ------------------------------------------------------------------ 233: Celestial Bloom (it mends)
@star(233, 'Celestial Bloom', tall=3.4, does='stay', voice='Spirit', pitch=1.35, see=.95)
def moth(b):
    b.coat('Mouse', skin=[.96, .94, 1], belly=[1, 1, 1], mark=[.74, .80, .96], hair=[1, .96, .86], eyes=[.3, .2, .5], brows=0); green(b); s = b.s; s.flies = True; s.paint('wingA', 'leaf', C(.30, .34, .80), color2=C(.62, .94, .78), veins=False); s.paint('wingB', 'leaf', C(.56, .40, .86), color2=C(1, .74, .90), veins=False); s.paint('starry', 'glow', C(1, .94, .62), hot=C(1, 1, 1), cool=C(.7, .9, 1)); s.paint('fluff', 'fur', C(1, .97, .92)); s.paint('gown', 'leaf', C(.44, .84, .66), color2=C(.90, 1, .84), veins=False); s.paint('eye', 'gem', C(.24, .16, .50))
    b.j('Hips', 'Bob', (0, 1.30, 0)); b.j('Chest', 'Hips', (0, 1.56, 0)); b.j('Head', 'Chest', (0, 1.98, -.02)); s.loft([((0, 1.24, 0), .13, .12), ((0, 1.42, 0), .15, .14), ((0, 1.66, 0), .20, .17), ((0, 1.84, 0), .17, .15), ((0, 1.96, 0), .08, .08)], 'skin', n=10, bone=across([('Hips', -9), ('Chest', 1.48)], 1, .2)); s.blob((0, 1.88, -.02), (.28, .15, .25), 'fluff', n=12, k=5, bone='Chest')
    s.blob((0, 2.18, -.04), (.22, .21, .20), 'skin', n=12, k=6, bone='Head'); [s.blob((x * .125, 2.19, -.185), (.075, .095, .055), 'eye', n=9, k=5, rot=(0, x * 24, x * -14), bone='Head') for x in (-1, 1)]; [s.blob((x * .145, 2.225, -.235), .018, 'foam' if 'foam' in s.paints else 'fluff', n=5, k=3, bone='Head') for x in (-1, 1)]; b.mark('eye', 'Head', (0, 2.18, -.2)); b.mark('mouth', 'Chest', (0, 1.7, -.5)); s.blob((0, 2.08, -.215), (.026, .012, .02), 'petal', n=6, k=2, bone='Head')
    for i in range(5):                  # a crown of stars
        a = math.radians(-60 + 30 * i); s.gem((math.sin(a) * .20, 2.36 + .05 * math.cos(a * 2), -.06), .035, .15 - .02 * abs(i - 2), 'starry', n=5, bone='Head')
    for side, x in SIDES:
        P = [np.array([x * .07, 2.34, -.10]), np.array([x * .20, 2.60, -.20]), np.array([x * .42, 2.76, -.16])]; b.tail(P, [.012, .010, .004], 'gold', joints=2, n=4, steps=6, root='Head', name='Feeler' + side, loose=(.12, .2, 0)); [s.slab([(0, 0), (.028, .05), (0, .15), (-.028, .05)], .006, 'fluff', c=lerp(P[0], P[2], u) + [0, .06 * math.sin(u * 3.1), -.04 * math.sin(u * 3.1)], rot=(0, 0, z - x * 40), bone='Feeler' + side + ('' if u < .5 else '2')) for u in (.35, .55, .75, .95) for z in (-60, 60)]
        S = np.array([x * .20, 1.80, 0]); b.arm(side, S, S + [x * .16, -.22, -.02], S + [x * .16, -.36, -.22], (.055, .042, .032, .030), 'skin', 'none'); s.blob(S + [x * .16, -.37, -.25], .045, 'skin', n=7, k=4, bone='Hand' + side); s.blob(S + [x * .16, -.32, -.18], (.065, .05, .065), 'fluff', n=8, k=3, bone='Hand' + side)
        for nm, root, mat, pts, tilt in (('Wing', (.10, 1.80, .12), 'wingA', [(0, 0), (.30, .34), (.86, .92), (1.40, 1.02), (1.52, .70), (1.24, .22), (.70, -.06), (.24, -.10)], 0), ('Fin', (.08, 1.62, .14), 'wingB', [(0, .04), (.56, .10), (.98, -.18), (1.06, -.62), (.82, -.92), (.66, -1.24), (.46, -.86), (.18, -.42)], 0)):
            n = b.j(nm + side, 'Chest', (root[0] * x, root[1], root[2])); o = [(p[0] * x, p[1]) for p in pts]; s.slab(o if x > 0 else o[::-1], .016, mat, c=(root[0] * x, root[1], root[2]), bone=n, bulge=.006)
            for q, (u, v, r) in enumerate(((1.10, .66, .17), (.62, .40, .10), (1.32, .86, .06), (.86, .74, .055)) if nm == 'Wing' else ((.74, -.42, .14), (.44, -.24, .07), (.72, -.92, .06))):       # stars set in them
                for z in (-1, 1):
                    c = np.array([(root[0] + u) * x, root[1] + v, root[2] + z * .014]); [s.slab([(-.30 * r, 0), (0, -.30 * r), (.30 * r, 0), (0, 1.0 * r)], .006, 'starry', c=c, rot=(0, 0, 72 * k), bone=n) for k in range(5)]
            b.shed('sparkle', n, (root[0] * x + x * 1.1, root[1] + (.6 if nm == 'Wing' else -.6), root[2]), 'arrive show idle attack strike leave', r=.4, k=1., rate=8, colour=((1, .95, .6), (.7, .9, 1)))
    for q in range(3):                  # a gown of long petals
        for i in range(8):
            a = (i + .5 * (q % 2)) * math.tau / 8; n = b.j('Gown%d%d' % (q, i), 'Hips', (math.sin(a) * .08, 1.32 - .06 * q, math.cos(a) * .08)) if q == 2 else 'Hips'; s.slab([(-.05, 0), (.05, 0), (.14, -.34), (.10, -.74 - .14 * q), (0, -.92 - .16 * q), (-.10, -.74 - .14 * q), (-.14, -.34)], .014, ('petal', 'gown', 'wingB')[q], c=(math.sin(a) * .10, 1.34 - .05 * q, math.cos(a) * .10), rot=euler(0, math.degrees(a), 0) @ euler(-(38 - 12 * q), 0, 0), bone=n, bulge=.012)
    b.shed('stars', 'Hips', (0, .7, 0), 'arrive show idle attack strike leave', r=.5, k=1., rate=14); b.shed('petals', 'Hips', (0, .8, 0), 'show attack strike', r=.8, k=1., rate=14); b.shed('glow', 'Chest', (0, 1.9, .1), 'show attack', (.46, .9), r=.05, k=1.9, rate=9, colour=((.6, 1, .8), (1, 1, .8))); b.shed('stars', 'Chest', (0, 1.9, 0), 'show attack', (.48, .9), r=1.2, k=1.3, rate=60); b.shed('hearts', 'Chest', (0, 1.6, 0), 'attack', (.48, .9), r=.8, rate=12); return b


@shot(233)
def _(s):
    green(s); s.paint('starry', 'glow', C(1, .94, .62), hot=C(1, 1, 1), cool=C(.7, .9, 1)); [s.slab([(-.10, 0), (0, -.10), (.10, 0), (0, .34)], .05, 'starry', c=(0, 0, 0), rot=(0, 0, 72 * k), bulge=.02) for k in range(5)]; bloom(s, (0, 0, .05), .30, 5, 'petal', 'sap', (0, 0, 1), cup=16)


@moves(233)
def _(m):
    def beat(c, n, amp=30, env=None, mid=0):
        c.wboth('Wing*', env, ry=(amp, n, 0, mid)); c.wboth('Fin*', env, ry=(amp * .8, n, -.10, mid))
    a = m.arrive; a.k('Bob', y=[(0, 6.), (.60, .1), (.78, -.08), (1, .10)], ry=[(0, -540), (.66, 0), (1, 0)]); beat(a, 6, 34); a.both('Arm*', rx=[(0, -120), (.6, -110), (.86, 0)])
    s = m.show; s.w('Bob', y=(.07, 4, 0, .10)); beat(s, 6, 26, [(0, 1), (.10, 1), (.16, 0), (.30, 0), (.36, 1), (1, 1)]); s.both('Wing*', ry=[(.08, 0), (.16, -70), (.30, -72), (.40, 14), (.86, 10), (1, 0)]); s.both('Fin*', ry=[(.08, 0), (.17, -66), (.30, -68), (.41, 12), (.86, 8), (1, 0)]); s.k('Head', rx=[(.08, 0), (.17, 24), (.30, 24), (.40, -14), (.50, 0), (.60, -16), (.84, -14), (.95, 0)]); s.k('Bob', ry=[(.38, 0), (.58, 360), (1, 360)], y=[(.38, 0), (.52, .5), (.84, .45), (.96, 0)]); s.both('Arm*', rx=[(.10, 0), (.18, -70), (.30, -70), (.44, 0), (.56, -30), (.84, -30), (.96, 0)], rz=[(.10, 0), (.18, -20), (.30, -20), (.56, 74), (.84, 70), (.96, 0)]); m.cries.append(.60)
    i = m.idle; i.w('Bob', y=(.09, 1, 0, .10)); beat(i, 2, 22); i.both('Arm*', rx=-10, rz=[(0, 12), (.5, 22), (1, 12)]); i.w('Head', rz=(5, 1))
    t = m.attack; t.k('Bob', y=[(0, .1), (.40, .75), (.56, .35), (1, .1)]); beat(t, 5, 28, [(0, 1), (.30, .3), (.5, .3), (.7, 1), (1, 1)]); t.both('Wing*', ry=[(.1, 0), (.42, -46), (.54, 26), (.8, 10), (1, 0)]); t.both('Fin*', ry=[(.1, 0), (.43, -44), (.55, 22), (.8, 8), (1, 0)]); cast(t, .5, .38, -172, -96)
    k = m.strike; k.w('Bob', y=(.06, 2, 0, .1)); beat(k, 3, 26); k.both('Arm*', rx=[(0, 0), (.3, -40), (.7, -40), (1, 0)], rz=[(0, 0), (.3, 50), (.7, 50), (1, 0)])
    l = m.leave; beat(l, 6, 34); l.k('Chest', rx=[(.04, 0), (.18, 26), (.30, 26), (.42, 0)]); l.k('ArmR', rx=[(.04, 0), (.18, -60), (.30, -60), (.42, 0)], ry=[(.04, 0), (.18, -46), (.30, -46), (.42, 0)]); l.k('ArmL', rz=[(.04, 0), (.18, -56), (.30, -56), (.42, 0)]); l.k('Bob', y=[(0, .1), (.38, 0), (1, 8)], ry=[(.40, 0), (1, 720)]); shrink(l, .72, 1)
