"""Verdant Bloom. A flower bed, from very low down, at the time of day when nobody's up. Harvest mice do sleep in tulips. This one has a bluebell for a
nightcap, and there's a dandelion by her bed for emergencies."""
from psxkit.shop import *

NAME = 'VerdantBloom'
CUP = vec(0, 1.42, 0)


def mouse():
    """She sits on 0. What's of her below that is in bed."""
    s = Sculpt('Mouse'); s.about = True; s.crease = 58
    s.paint('fur', 'fur', C(.92, .64, .36)); s.paint('hide', 'fur', C(.80, .50, .28)); s.paint('pale', 'fur', C(1, .95, .86)); s.paint('pink', 'plain', C(1, .68, .70)); s.paint('nose', 'plain', C(.92, .40, .48)); s.paint('gown', 'cloth', C(.96, .97, 1)); s.paint('stripe', 'cloth', C(.50, .66, .92)); s.paint('bell', 'leaf', C(.40, .44, .92), color2=C(.66, .66, 1), veins=False); s.paint('stem', 'plain', C(.42, .66, .34)); s.paint('yolk', 'plain', C(1, .88, .40)); s.paint('mouth', 'plain', C(.74, .24, .32)); s.paint('tooth', 'plain', C(1, 1, 1))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, .16, .02)), ('Chest', 'Hips', (0, .40, .02)), ('Head', 'Chest', (0, .64, .0)), ('Jaw', 'Head', (0, .68, -.17)), ('EarL', 'Head', (.17, .95, .02)), ('EarR', 'Head', (-.17, .95, .02)), ('Cap', 'Head', (0, 1.00, .06)), ('Tip', 'Cap', (0, 1.16, .20)), ('Tail0', 'Hips', (0, .10, .22)), ('Tail1', 'Tail0', (.0, .10, .50)), ('Tail2', 'Tail1', (.0, .28, .70))):
        s.bone(n, at, up)
    W = chain([(0, .16, .02), (0, .40, .02), (0, .64, 0)], ['Hips', 'Chest', 'Head'], soft=.4); rx = lambda y: curve([(-.02, .24), (.12, .285), (.28, .265), (.44, .20), (.58, .13), (.66, .10)], y); s.rings([[(math.sin(a) * rx(y), y, .02 - math.cos(a) * rx(y) * .96) for a in np.linspace(0, TAU, 17)[:-1]] for y in (-.02, .06, .16, .28, .40, .50, .58, .66)], ['stripe', 'gown', 'stripe', 'gown', 'stripe', 'gown', 'fur'], bone=W)
    n = 22; s.rings([[(math.sin(a) * r, y, .02 - math.cos(a) * r) for a, r in ((a, r0 + (.018 if j % 2 else 0)) for j, a in enumerate(np.linspace(0, TAU, n + 1)[:-1]))] for y, r0 in ((.575, .135), (.550, .190), (.535, .205), (.550, .15))], 'gown', bone='Chest'); [s.blob((0, y, -.02 - rx(y) * .96 + .012), (.018, .018, .010), 'yolk', n=6, k=3, bone='Chest') for y in (.30, .42)]
    # a head as big as the rest of her
    s.blob((0, .80, -.01), (.225, .205, .215), 'fur', n=16, k=9, bone='Head'); [s.blob((x * .10, .745, -.13), (.105, .085, .095), 'pale', n=10, k=6, bone='Head') for x in (1, -1)]; along(s, [(-.16, .755, .085, .055, .045), (-.225, .752, .055, .038, .030), (-.262, .755, .022, .018, .014)], 'pale', n=10, bone='Head'); s.blob((0, .775, -.262), (.026, .021, .020), 'nose', n=8, k=5, bone='Head'); s.blob((0, .712, -.175), (.036, .010, .040), 'mouth', n=8, k=3, bone='Head'); along(s, [(-.13, .702, .050, .010, .022), (-.18, .700, .038, .008, .018), (-.215, .705, .014, .006, .010)], 'pale', n=8, bone='Jaw'); [s.box((x * .010, .706, -.214), (.017, .028, .008), 'tooth', bone='Head') for x in (1, -1)]; eyes(s, (.108, .838, -.172), .040, (.16, .10, .10), lid=.66, bone='Head', out=.46)
    for x, n in ((1, 'EarL'), (-1, 'EarR')):
        s.blob((x * .215, 1.02, .03), (.125, .130, .032), 'fur', n=13, k=7, rot=(0, 0, -x * 12), bone=n); s.blob((x * .217, 1.015, .008), (.090, .095, .020), 'pink', n=11, k=6, rot=(0, 0, -x * 12), bone=n); [s.tube([(x * .05, .752, -.225), (x * .20, .765 - .03 * k, -.24), (x * .32, .760 - .055 * k, -.20)], [.0045, .0035, .001], 'pale', n=3, bone='Head') for k in range(3)]
    # the bluebell
    m = 24; F = lambda a, v: (lambda r, y, z: vec(math.sin(a) * r, y + (.055 * (.5 + .5 * math.cos(a * 6)) * (1 - v) ** 3), z - math.cos(a) * r))(curve([(0, .205), (.3, .165), (.6, .120), (.85, .080), (1, .03)], v), .955 + .24 * v - .02 * v * v, .035 + .14 * v * v); s.rings([[F(a, v) for a in np.linspace(0, TAU, m + 1)[:-1]] for v in np.linspace(0, 1, 7)], 'bell', cap0=False, bone='Cap'); s.tube([(0, 1.17, .17), (0, 1.22, .24), (0, 1.18, .33), (0, 1.09, .37)], [.030, .024, .018, .014], 'stem', n=6, bone='Tip'); s.blob((0, 1.055, .375), (.034, .042, .034), 'yolk', n=8, k=5, bone='Tip')
    T = [(0, .10, .22), (0, .06, .42), (0, .12, .58), (0, .28, .70), (0, .46, .70), (0, .54, .60)]; s.tube(bend(T, 14), [.030, .028, .026, .024, .022, .021, .020, .018, .017, .016, .014, .012, .010, .008, .004], 'pink', n=6, bone=chain([(0, .10, .22), (0, .10, .50), (0, .28, .70), (0, .56, .60)], ['Tail0', 'Tail1', 'Tail2'], root='Hips'))
    for side, x in SIDES:
        S, E, H = (x * .165, .49, .0), (x * .285, .36, -.05), (x * .27, .26, -.20); M = ['Arm' + side, 'Fore' + side, 'Hand' + side]; [s.bone(b, p, u) for b, p, u in zip(M, (S, E, H), ('Chest', M[0], M[1]))]; aw = chain([S, E, H], M, soft=.25, root='Chest'); s.tube(bend([S, E, lerp(vec(*E), vec(*H), .55)], 6), [.072, .070, .068, .070, .074, .080, .084], ['stripe', 'gown', 'stripe', 'gown', 'stripe', 'gown'], n=9, bone=aw); s.tube([lerp(vec(*E), vec(*H), .4), H], [.036, .030], 'fur', n=7, bone=M[1]); h = vec(*H); s.blob(h, (.036, .032, .036), 'pink', n=8, k=5, bone=M[2]); [s.tube([h + [x * (-.016 + .016 * q), 0, -.02], h + [x * (-.022 + .022 * q), -.005, -.055]], [.012, .006], 'pink', n=5, bone=M[2]) for q in range(3)]
        L, F_ = (x * .13, .08, -.10), (x * .15, .03, -.34); [s.bone(b, p, u) for b, p, u in (('Leg' + side, L, 'Hips'), ('Foot' + side, F_, 'Leg' + side))]; s.tube([L, lerp(vec(*L), vec(*F_), .5) + [0, .03, 0], F_], [.09, .075, .055], 'fur', n=8, bone='Leg' + side); s.blob(vec(*F_) + [0, .05, -.03], (.055, .085, .035), 'pink', n=9, k=5, bone='Foot' + side); [s.blob(vec(*F_) + [x * (-.03 + .03 * q), .125, -.04], (.018, .024, .016), 'pink', n=6, k=4, bone='Foot' + side) for q in range(3)]
    return s


def waking(s):
    r = Reel(s, dict(Wake=1.6, Rise=5.0, Wait=2.8, Puff=2.6, After=1.8, Bed=2.8), loops=('Wait',), arms=dict(L=('ArmL', 'ForeL', 'HandL'), R=('ArmR', 'ForeR', 'HandR')), flies=True, springs=[(['Tip'], (.10, .15, .004)), (['EarL'], (.14, .2, .002)), (['EarR'], (.14, .2, .002)), (['Tail1', 'Tail2'], (.1, .15, .002))])

    def curl(c, kv):                     # curled up on her side: 1
        c.k('Hips', rz=[(t, -66 * v) for t, v in kv], y=[(t, .06 * v) for t, v in kv], x=[(t, -.10 * v) for t, v in kv]); c.k('Chest', rx=[(t, 38 * v) for t, v in kv]); c.k('Head', rx=[(t, 34 * v) for t, v in kv], rz=[(t, 26 * v) for t, v in kv]); c.both('Leg', rx=[(t, -74 * v) for t, v in kv]); c.both('Arm', rx=[(t, -70 * v) for t, v in kv]); c.both('Fore', rx=[(t, -60 * v) for t, v in kv]); c.k('Tail0', ry=[(t, 100 * v) for t, v in kv])
    w = r['Wake']; curl(w, [(0, 1), (.42, 1), (.60, .72), (.84, 0), (1, 0)]); w.k('Chest', sy=[(0, 1), (.10, 1.05), (.22, 1), (.32, 1.05), (.42, 1), (1, 1)]); w.k('Head', ry=[(.60, 0), (.72, 24), (.84, -16), (.96, 0)]); w.k('EarR', rx=[(.10, 0), (.13, 40), (.17, -10), (.22, 0)])
    # a stretch that starts at her toes; a yawn; a rub of her eyes; and somebody over there doesn't look well
    a = r['Rise']; a.both('Arm', rx=[(0, 0), (.06, -60), (.14, -166), (.27, -172), (.34, -30), (.40, -106), (.50, -106), (.56, 0), (.66, -20), (.74, -96), (1, -88)], rz=[(0, 0), (.06, 30), (.14, 34), (.27, 26), (.34, 20), (.40, -14), (.50, -14), (.56, 0)]); a.both('Fore', rx=[(0, 0), (.14, -20), (.27, -12), (.34, -20), (.40, -106), (.50, -106), (.56, -20), (.66, -30), (.74, -50), (1, -50)]); a.during(.40, .50).wboth('Fore', env=[(0, 0), (.15, 1), (.85, 1), (1, 0)], rz=(16, 3)); a.k('Chest', rx=[(0, 0), (.14, -16), (.27, -14), (.34, 6), (.56, 0), (.62, 0), (.68, 14), (1, 8)], rz=[(.14, 0), (.19, 8), (.24, -8), (.29, 0)], sy=[(0, 1), (.14, 1.10), (.27, 1.08), (.34, 1)]); a.k('Head', rx=[(0, 0), (.14, -30), (.27, -26), (.34, 10), (.50, 8), (.56, 0), (.68, 6), (1, 0)], ry=[(.52, 0), (.57, -30), (.60, -30), (.64, 0), (1, 0)]); a.k('Jaw', rx=[(.10, 0), (.16, 52), (.26, 46), (.33, 0), (.60, 0), (.64, 26), (.72, 6), (.8, 0)]); a.both('Ear', rx=[(.12, 0), (.16, 40), (.27, 36), (.33, 0), (.60, 0), (.63, -20), (.7, 0)]); a.k('Hips', y=[(.60, 0), (.635, .10), (.68, 0)])
    i = r['Wait']; i.both('Arm', rx=-88); i.both('Fore', rx=-50); i.w('Chest', rx=(3, 1), rz=(4, 1, .25)); i.w('Head', rz=(6, 1, .1), ry=(12, 1)); i.w('EarL', rx=(10, 2)); i.w('EarR', rx=(10, 2, .3)); i.w('Hips', y=(.008, 2))
    # in; and in; and more in; and out (.50 to .82)
    p = r['Puff']; p.both('Arm', rx=[(0, -88), (.40, -100), (.52, -84), (1, -80)]); p.both('Fore', rx=[(0, -50), (.40, -74), (.52, -40), (1, -44)]); p.k('Chest', rx=[(0, 8), (.16, -6), (.24, -4), (.42, -20), (.52, 18), (.82, 24), (1, 8)], sx=[(0, 1), (.16, 1.06), (.24, 1.05), (.42, 1.20), (.52, 1.02), (.82, .94), (1, 1)], sz=[(0, 1), (.16, 1.06), (.24, 1.05), (.42, 1.20), (.52, 1.02), (.82, .94), (1, 1)]); p.k('Head', rx=[(0, 0), (.42, -22), (.52, 10), (.82, 16), (1, 0)], sx=[(.24, 1), (.42, 1.10), (.52, 1.04), (.82, 1)], sz=[(.24, 1), (.42, 1.06), (.54, 1)]); p.k('Jaw', rx=[(0, 0), (.10, 20), (.20, 4), (.26, 24), (.42, 0), (.50, 0), (.54, 16), (.80, 14), (.88, 0)]); p.both('Ear', rx=[(.40, 0), (.54, -34), (.80, -26), (.92, 0)])
    q = r['After']; q.both('Arm', rx=[(0, -80), (.20, -70), (.36, -112), (.70, -112), (1, -30)], rz=[(0, 0), (.36, -20), (.7, -20), (1, 0)]); q.both('Fore', rx=[(0, -44), (.36, -96), (.70, -96), (1, -30)]); q.k('Head', rz=[(.2, 0), (.4, 14), (.7, 14), (.9, 0)], rx=[(0, 0), (.4, -6), (1, 0)]); q.k('Hips', y=[(.30, 0), (.38, .05), (.46, 0), (.54, .05), (.62, 0)])
    b = r['Bed']; curl(b, [(0, 0), (.44, 0), (.72, 1), (1, 1)]); b.k('ArmR', rx=[(0, -30), (.10, -150), (.24, -150), (.34, 0)], rz=[(0, 0), (.10, 30), (.24, 30), (.34, 0)]); b.during(.08, .26).w('ForeR', env=[(0, 0), (.2, 1), (.8, 1), (1, 0)], rz=(24, 3)); b.k('Jaw', rx=[(.28, 0), (.36, 46), (.44, 36), (.50, 0)]); b.k('Head', rx=[(.26, 0), (.36, -22), (.50, 0)]); b.k('Chest', sy=[(.72, 1), (.84, 1.05), (1, 1)])
    return r.after('Rise', 'Wake').after('Wait', 'Rise').after('Puff', 'Wait').after('After', 'Puff').after('Bed', 'After')


def bed():
    """x right, z ahead. Tulips you'd need a ladder for; hers is the middle one."""
    s = Sculpt('Bed'); s.crease = 48; rng = np.random.RandomState(3)
    s.paint('soil', 'plain', C(.40, .27, .20), brush=.16); s.paint('stem', 'plain', C(.42, .66, .32), brush=.1); s.paint('leaf', 'leaf', C(.28, .56, .28), color2=C(.52, .76, .40)); s.paint('blade', 'leaf', C(.36, .64, .28), color2=C(.66, .86, .40), veins=False); s.paint('petA', 'leaf', C(.98, .42, .52), color2=C(1, .80, .72), veins=False); s.paint('petB', 'leaf', C(1, .76, .28), color2=C(1, .94, .62), veins=False); s.paint('petC', 'leaf', C(.66, .44, .92), color2=C(.90, .78, 1), veins=False); s.paint('white', 'plain', C(1, 1, .98)); s.paint('yolk', 'plain', C(1, .82, .26)); s.paint('dew', 'glass', C(.72, .90, 1)); s.paint('fluff', 'plain', C(.97, .97, .94), edge=.1); s.paint('seed', 'plain', C(.52, .38, .26)); s.paint('red', 'glaze', C(.90, .16, .14)); s.paint('dark', 'plain', C(.07, .05, .07)); s.paint('tin', 'metal', C(.48, .66, .70)); s.paint('brass', 'metal', C(.94, .74, .38)); s.paint('pebble', 'stone', C(.62, .60, .58), crack=0.)
    n = 30; s.bone('Earth', (0, 0, 0)); s.rings([[vec(math.sin(a) * r * (1 + .06 * math.sin(4 * a + 1)), y + .03 * math.sin(6 * a + r * 5), math.cos(a) * r * .93 * (1 + .06 * math.sin(4 * a + 1))) for a in np.linspace(0, TAU, n + 1)[:-1]] for r, y in ((2.7, -.05), (2.4, .10), (1.7, .16), (.8, .20), (.02, .20))], 'soil', cap0=False, bone='Earth'); [s.blob((math.sin(a) * r, .13, math.cos(a) * r * .93), rng.uniform(.05, .13), 'pebble' if i % 3 == 0 else 'soil', n=7, k=4, bone='Earth') for i, (a, r) in enumerate((rng.uniform(0, TAU), rng.uniform(.5, 2.4)) for _ in range(46))]
    # hers: a stem in three lengths, two leaves, six petals that open
    P = [vec(.05, .10, -.05), vec(-.04, .55, -.04), vec(.02, 1.0, 0), CUP]; [s.bone('Stem%d' % k, P[k], None if k == 0 else 'Stem%d' % (k - 1)) for k in range(3)]; s.bone('Cup', CUP, 'Stem2'); s.tube(bend(P, 9), [.085, .080, .076, .072, .070, .070, .072, .080, .10, .16], 'stem', n=9, bone=chain(P, ['Stem0', 'Stem1', 'Stem2'], root='Stem0'))
    for i in range(6):                   # (shut, as she likes it)
        a = TAU * i / 6; inn = i % 2; m = 'Petal%d' % i; o = vec(math.sin(a), 0, math.cos(a)); c = vec(o[2], 0, -o[0]); b = CUP + o * .10 + [0, .02, 0]; s.bone(m, b, 'Cup'); R_ = lambda v, inn=inn: curve([(0, .12), (.18, .46), (.45, .58), (.75, .44), (1, .09)], v) * (.95 if inn else 1.02); sp = lambda v: curve([(0, .50), (.3, .66), (.65, .60), (.9, .32), (1, .04)], v); f = lambda u, v, a=a, R_=R_: CUP + vec(math.sin(a + (u - .5) * 2 * sp(v)) * R_(v), 1.12 * v, math.cos(a + (u - .5) * 2 * sp(v)) * R_(v)); s.sheet(f, 6, 9, .022, 'petA', bone=m)
    s.blob(CUP + [0, .05, 0], (.30, .09, .30), 'yolk', n=14, k=5, bone='Cup')
    def leaf(b, d, L, w, m, bn, curlv=.35):
        d = np.array(d, float); d /= np.linalg.norm(d); q = np.cross([0, 1, 0], d); q /= np.linalg.norm(q); s.sheet(lambda u, v: np.array(b) + d * (.16 + .70 * v) * L * v + vec(0, L * (1.15 * v - curlv * 1.6 * v ** 3), 0) + q * (u - .5) * w * math.sin(math.pi * min(1, .16 + .84 * v)) + vec(0, .10 * w * (2 * u - 1) ** 2, 0), 4, 8, .016, m, bone=bn)
    leaf((.05, .12, -.02), (1, 0, .4), 1.15, .34, 'leaf', 'Stem0'); leaf((.02, .12, -.06), (-1, 0, .1), 1.0, .32, 'leaf', 'Stem0', .45)
    for k, (x, z, h, m) in enumerate(((-1.55, -.75, 2.25, 'petB'), (1.45, -.95, 2.55, 'petC'), (-.75, -1.65, 2.75, 'petA'), (.62, -1.75, 2.1, 'petB'), (2.02, .10, 1.65, 'petA'), (-2.08, .28, 1.5, 'petC'))):      # the neighbours, still asleep
        n_ = 'Tulip%d' % k; b = vec(x, .10, z); s.bone(n_, b); t_ = b + vec(.10 * math.sin(k * 2.), h * .66, .06); s.tube(bend([b, lerp(b, t_, .5) + [.06 * math.cos(k), 0, .03], t_], 6), [.060, .056, .052, .050, .050, .054, .09], 'stem', n=8, bone=n_); leaf(b, (math.sin(k * 1.9 + .6), 0, math.cos(k * 1.9 + .6)), h * .52, .26, 'leaf', n_); leaf(b, (math.sin(k * 1.9 + 3.6), 0, math.cos(k * 1.9 + 3.6)), h * .44, .24, 'leaf', n_, .5); H = h * .34
        for i in range(6):
            a = TAU * i / 6 + k; q = .98 if i % 2 else 1.03; s.sheet(lambda u, v, a=a, q=q: t_ + vec(math.sin(a + (u - .5) * 2 * curve([(0, .5), (.3, .66), (.65, .60), (.9, .34), (1, .05)], v)) * curve([(0, .10), (.2, .30), (.48, .37), (.78, .27), (1, .06)], v) * q, H * v, math.cos(a + (u - .5) * 2 * curve([(0, .5), (.3, .66), (.65, .60), (.9, .34), (1, .05)], v)) * curve([(0, .10), (.2, .30), (.48, .37), (.78, .27), (1, .06)], v) * q), 4, 6, .018, m, bone=n_)
    # the dandelion she keeps by her
    D = [vec(.74, .12, .42), vec(.70, .80, .50), vec(.52, 1.55, .58), vec(.36, 2.02, .66)]; s.bone('Dand', D[0]); s.bone('Neck', D[2], 'Dand'); s.tube(bend(D, 8), [.034, .032, .030, .029, .028, .027, .026, .026, .030], 'stem', n=7, bone=chain([D[0], D[2], D[3]], ['Dand', 'Neck'], soft=.4)); s.bone('Clock', D[3] + [0, .02, 0], 'Neck'); s.blob(D[3] + [0, .02, 0], (.050, .040, .050), 'seed', n=9, k=5, bone='Neck')
    for i in range(46):                  # its clock: every one of them a stalk and a star
        y = 1 - 2 * (i + .5) / 46; q = math.sqrt(1 - y * y); a = i * 2.39996; d = vec(q * math.cos(a), y, q * math.sin(a)); c = D[3] + [0, .02, 0]; e = c + d * .21; s.tube([c + d * .03, e], .0042, 'fluff', n=3, bone='Clock'); u1 = np.cross(d, [.3, 1, .2]); u1 /= np.linalg.norm(u1); u2 = np.cross(d, u1)
        for b_ in np.linspace(0, TAU, 6)[:-1]:
            w_ = (u1 * math.cos(b_) + u2 * math.sin(b_)) * .062 + d * .026; s.tube([e, e + w_], [.0040, .0012], 'fluff', n=3, bone='Clock')
    leaf(D[0], (.9, 0, .6), .55, .16, 'leaf', 'Dand', .7); leaf(D[0], (.2, 0, 1), .45, .15, 'leaf', 'Dand', .8)
    for k in range(9):                   # grass, with the dew on it
        a = TAU * k / 9 + .3; r = 1.55 + .55 * math.sin(k * 2.3) ** 2; b = vec(math.sin(a) * r, .10, math.cos(a) * r * .9)
        if abs(math.sin(a)) < .62 and math.cos(a) > 0:
            continue
        n_ = 'Grass%d' % k; s.bone(n_, b)
        for j in range(4):
            d = vec(math.sin(a * 3 + j * 1.7), 0, math.cos(a * 3 + j * 1.7)); L = rng.uniform(.8, 1.5); leaf(b + d * .06, d, L, .10, 'blade', n_, .5)
            if j == 0:
                s.blob(b + d * .06 + d * (.16 + .7 * .62) * L * .62 + vec(0, L * (1.15 * .62 - .8 * .62 ** 3) + .035, 0), (.042, .038, .042), 'dew', n=8, k=5, bone=n_)
    for k, (x, z, h) in enumerate(((-1.05, .95, .55), (1.42, .92, .70), (-1.75, 1.05, .42), (.95, 1.55, .38))):       # daisies
        n_ = 'Daisy%d' % k; b = vec(x, .12, z); s.bone(n_, b); t_ = b + vec(.05 * math.sin(k * 3), h, .10); s.tube([b, lerp(b, t_, .5) + [.03, 0, 0], t_], [.022, .019, .020], 'stem', n=6, bone=n_); f3 = euler(38, 20 * math.sin(k * 2), 0)
        for i in range(13):
            a = TAU * i / 13; o = f3 @ vec(math.sin(a), .10, math.cos(a)); c = f3 @ vec(math.cos(a), 0, -math.sin(a)); s.sheet(lambda u, v, o=o, c=c: t_ + o * (.05 + .19 * v) + c * (u - .5) * .075 * math.sin(math.pi * min(1, .22 + .72 * v)), 1, 3, .010, 'white', bone=n_)
        s.blob(t_ + f3 @ vec(0, .02, 0), (.068, .046, .068), 'yolk', n=10, k=5, rot=(38, 20 * math.sin(k * 2), 0), bone=n_)
    # a ladybird, and the end of a watering can that somebody'll be cross about
    L = vec(-.62, .22, 1.22); s.bone('Lady', L); s.blob(L + [0, .05, 0], (.105, .085, .125), 'red', n=12, k=6, bone='Lady'); s.blob(L + [0, .04, .12], (.055, .048, .045), 'dark', n=8, k=5, bone='Lady'); s.box(L + [0, .125, -.01], (.008, .02, .20), 'dark', bone='Lady'); [s.blob(L + [x * .055, .108 - abs(z) * .25, z], (.022, .012, .022), 'dark', n=6, k=3, bone='Lady') for x in (1, -1) for z in (.05, -.05)]; [s.tube([L + [x * .03, .07, .15], L + [x * .06, .12, .20]], .005, 'dark', n=3, bone='Lady') for x in (1, -1)]; [s.tube([L + [x * .08, .03, z], L + [x * .15, .0, z * 1.4]], .009, 'dark', n=4, bone='Lady') for x in (1, -1) for z in (-.07, 0, .07)]
    K = vec(-1.95, .12, -1.35); s.bone('Can', K)
    with s.at(K, (0, 38, 90)):
        s.lathe([(.44, -.42), (.48, -.38), (.48, .34), (.44, .40), (.30, .42)], 'tin', n=20, cap1=False, bone='Can'); s.lathe([(.29, .41), (.42, .36), (.44, -.34), (.02, -.36)], 'dark', n=20, cap0=False, cap1=False, bone='Can'); s.tube([(.44, -.28, 0), (.86, .10, 0), (1.06, .52, 0)], [.10, .075, .06], 'tin', n=10, bone='Can'); s.tube([(1.02, .46, 0), (1.10, .60, 0), (1.13, .66, 0)], [.06, .15, .16], 'brass', n=14, bone='Can'); s.tube([(-.46, -.20, 0), (-.80, -.05, 0), (-.82, .30, 0), (-.42, .36, 0)], .036, 'tin', n=7, bone='Can')
    return s


def seed():
    """One of its seeds, under its parachute. Hangs from 0."""
    s = Sculpt('Seed'); s.paint('fluff', 'plain', C(1, 1, .96), edge=0.); s.paint('seed', 'plain', C(.52, .38, .26)); s.paint('glow', 'glow', C(.72, 1, .52), hot=C(1, 1, .9), cool=C(.36, .86, .42)); s.tube([(0, 0, 0), (0, -.34, 0)], .008, 'fluff', n=4); s.tube([(0, -.32, 0), (0, -.40, 0), (0, -.46, 0)], [.010, .026, .004], 'seed', n=6); s.blob((0, -.40, 0), .036, 'glow', n=8, k=5)
    for i in range(14):
        a = TAU * i / 14; e = vec(math.sin(a) * .21, .11 + .02 * (i % 2), math.cos(a) * .21); s.tube([(0, 0, 0), e * .55 + [0, -.015, 0], e], [.008, .006, .002], 'fluff', n=3); [s.tube([e * .7, e * .7 + vec(math.cos(a) * d * .05, .035, -math.sin(a) * d * .05)], [.004, .001], 'fluff', n=3) for d in (1, -1)]
    return s


def posy():
    """What they turn into, all round somebody's feet: ten flowers, a joint each."""
    s = Sculpt('Posy'); s.crease = 50; rng = np.random.RandomState(8); s.paint('stem', 'plain', C(.42, .66, .32), brush=.1); s.paint('leaf', 'leaf', C(.28, .56, .28), color2=C(.52, .76, .40)); s.paint('pa', 'leaf', C(.98, .42, .52), color2=C(1, .80, .72), veins=False); s.paint('pb', 'leaf', C(1, .80, .30), color2=C(1, .96, .66), veins=False); s.paint('pc', 'leaf', C(.66, .50, .96), color2=C(.92, .82, 1), veins=False); s.paint('white', 'plain', C(1, 1, .98)); s.paint('yolk', 'plain', C(1, .82, .26)); s.paint('glow', 'glow', C(.80, 1, .60), hot=C(1, 1, .92), cool=C(.40, .90, .46))
    for k in range(10):
        a = TAU * k / 10; r = .88 + .12 * math.sin(k * 2.6); b = vec(math.sin(a) * r, 0, math.cos(a) * r); m = 'Bud%d' % k; s.bone(m, b); h = .55 + .30 * abs(math.sin(k * 1.9)); o = b / np.linalg.norm(b); t_ = b + o * .10 + [0, h, 0]; s.tube([b, lerp(b, t_, .5) + o * -.03, t_], [.028, .023, .024], 'stem', n=6, bone=m); c = vec(o[2], 0, -o[0])
        for d in (1, -1):
            s.sheet(lambda u, v, d=d: b + (o * .3 + c * d) * .30 * v + vec(0, .34 * v - .20 * v * v, 0) + o * (u - .5) * .11 * math.sin(math.pi * min(1, .15 + .85 * v)), 2, 4, .010, 'leaf', bone=m)
        if k % 2:                        # tulips and daisies, turn about
            [s.sheet(lambda u, v, q=q: t_ + vec(math.sin(q + (u - .5) * 1.25 * math.sin(math.pi * min(1, .25 + .7 * v))) * curve([(0, .04), (.3, .125), (.7, .125), (1, .10)], v), .24 * v, math.cos(q + (u - .5) * 1.25 * math.sin(math.pi * min(1, .25 + .7 * v))) * curve([(0, .04), (.3, .125), (.7, .125), (1, .10)], v)), 3, 4, .012, ('pa', 'pb', 'pc')[k // 2 % 3], bone=m) for q in np.linspace(0, TAU, 7)[:-1]]; s.blob(t_ + [0, .10, 0], .05, 'glow', n=8, k=5, bone=m)
        else:
            f3 = np.stack([c, (o * .55 + vec(0, .83, 0)) / np.linalg.norm(o * .55 + vec(0, .83, 0)), np.cross(c, (o * .55 + vec(0, .83, 0)) / np.linalg.norm(o * .55 + vec(0, .83, 0)))], 1); [s.sheet(lambda u, v, q=q: t_ + f3 @ (vec(math.sin(q), .10, math.cos(q)) * (.03 + .15 * v) + vec(math.cos(q), 0, -math.sin(q)) * (u - .5) * .068 * math.sin(math.pi * min(1, .22 + .72 * v))), 1, 3, .010, 'white', bone=m) for q in np.linspace(0, TAU, 12)[:-1]]; s.blob(t_ + f3 @ vec(0, .03, 0), (.055, .055, .055), 'yolk', n=9, k=5, bone=m)
    return s


def make(shelf):
    shelf.put(mouse(), tall=1.20, texels=384, reel=waking, ground=None); shelf.put(bed(), texels=512, ground=None, free=('Clock',)); shelf.put(seed(), texels=48, ground=None); shelf.put(posy(), texels=192, ground=None)


def sounds(desk):
    rng = np.random.RandomState(4); chirp = lambda f, d=.09: tone(d, (0, f), (.5, f * 1.28), (1, f * .98)) * env(d, (0, 0), (d * .2, 1), (d, 0)); desk.put('Dawn', lay((0, hiss(4.5, 300, 1500) * env(4.5, (0, 0), (1.5, .5), (4.5, 0)), .25), *[(float(t), chirp(float(f)), float(v)) for t, f, v in zip(sorted(rng.uniform(.2, 4.2, 22)), rng.choice((2100, 2350, 2640, 2800, 3150), 22), rng.uniform(.15, .5, 22))]), .07); desk.put('Snore', lay((0, throat(.7, [(0, 210), (1, 250)], 'mm', breath=1.1, size=.5) * env(.7, (0, 0), (.4, 1), (.7, 0)), 1), (.85, tone(.6, (0, 900), (1, 520), shake=.02) * env(.6, (0, 0), (.15, .5), (.6, 0)), .5)), .06); desk.put('Drip', lay((0, tone(.12, (0, 700), (1, 1700)) * env(.12, (0, 0), (.01, 1), (.12, 0)), 1), (.10, tone(.10, (0, 1100), (1, 2100)) * env(.10, (0, 0), (.01, 1), (.10, 0)), .4)), .12)
    pad = lambda fs, d: sum(tone(d, f, shake=.004) for f in fs) * env(d, (0, 0), (d * .3, 1), (d, 0)); desk.put('Open', room(lay((0, pad((392, 494, 587), 1.6), .4), *[(.10 * i, bell(784 * 2 ** (k / 12), .8, (1, 2, 3.01), half=.18), .5) for i, k in enumerate((0, 4, 7, 11, 14, 19))]), 1.0, .35), .11); desk.put('Yawn', throat(1.1, [(0, 520), (.35, 860), (1, 400)], 'ah', to='oh', breath=.55, size=.45) * env(1.1, (0, 0), (.3, 1), (1.1, 0)), .09); desk.put('Oh', throat(.28, [(0, 700), (1, 980)], 'oh', breath=.3, size=.42) * env(.28, (0, 0), (.03, 1), (.28, 0)), .09)
    desk.put('In', moving(1.0, [(0, 700), (1, 1500)], [(0, 2600), (1, 6000)]) * env(1.0, (0, 0), (.40, .6), (.46, .2), (.95, 1), (1.0, 0)), .08); desk.put('Puff', lay((0, moving(1.0, [(0, 900), (1, 400)], [(0, 6500), (1, 2200)]) * env(1.0, (0, 0), (.08, 1), (.7, .7), (1.0, 0)), 1), *[(.08 * i, bell(1568 * 2 ** (k / 12), .5, (1, 2.01), half=.10), .18) for i, k in enumerate((0, 2, 4, 7, 9, 12, 14, 16))]), .13); desk.put('Land', room(lay(*[(.055 * i, lay((0, bell(660 * 2 ** (k / 12), .9, (1, 2, 3.01, 4.2), half=.20), .7), (0, tone(.10, (0, 300), (1, 620)) * env(.10, (0, 0), (.02, 1), (.10, 0)), .6)), .8) for i, k in enumerate((0, 4, 7, 12, 7, 11, 14, 19, 16, 24))]), 1.2, .4), .15); desk.put('Shut', lay(*[(.16 * i, hiss(.14, 300, 2400) * env(.14, (0, 0), (.05, 1), (.14, 0)), .8) for i in range(6)], (.9, bell(392, 1.0, (1, 2, 3.01), half=.25), .4)), .09)
