"""Skybreaker Roc. Her nest's made of ships, and there's an egg in it. When she's after something she goes up till there isn't any more up, and then she
does what her chick's just done: taps, taps again, and puts her beak through. The sky's only a shell."""
from psxkit.shop import *

NAME = 'SkybreakerRoc'


def roc():
    s = Sculpt('Roc'); s.about = True; s.crease = 46; rng = np.random.RandomState(7)
    s.paint('storm', 'fur', C(.34, .34, .54)); s.paint('hide', 'fur', C(.24, .23, .42)); s.paint('slate', 'fur', C(.48, .50, .72)); s.paint('pale', 'fur', C(.86, .88, .98)); s.paint('gold', 'plain', C(1, .78, .30)); s.paint('beak', 'glaze', C(1, .74, .26)); s.paint('horn', 'glaze', C(.20, .16, .26)); s.paint('leg', 'scales', C(.95, .70, .28), size=.04); s.paint('volt', 'glow', C(1, .92, .42), hot=C(1, 1, .94), cool=C(.66, .52, 1)); s.paint('mouth', 'plain', C(.80, .26, .36))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, 1.00, .25)), ('Chest', 'Hips', (0, 1.34, -.10)), ('Neck', 'Chest', (0, 1.72, -.30)), ('Head', 'Neck', (0, 2.12, -.42)), ('Jaw', 'Head', (0, 2.16, -.56)), ('Tail', 'Hips', (0, .95, .66))):
        s.bone(n, at, up)
    B = [(0, .90, .80), (0, 1.00, .42), (0, 1.22, .06), (0, 1.48, -.18), (0, 1.76, -.32), (0, 2.04, -.40), (0, 2.22, -.44)]; bw = chain([(0, 1.00, .25), (0, 1.34, -.10), (0, 1.72, -.30), (0, 2.12, -.42)], ['Hips', 'Chest', 'Neck', 'Head'], soft=.4); PB = bend(B, 14); RB = lambda u: curve([(0, .16), (.18, .37), (.38, .50), (.55, .45), (.72, .30), (.88, .235), (1, .20)], u); s.tube(PB, [RB(i / 14) for i in range(15)], 'storm', n=16, bone=bw)
    for k, (u, m, L) in enumerate(((.30, 'storm', .20), (.40, 'slate', .20), (.50, 'storm', .20), (.59, 'slate', .19), (.67, 'pale', .20), (.75, 'pale', .22), (.83, 'slate', .16), (.90, 'hide', .13))):
        c = curve([(i / 14, p) for i, p in enumerate(PB)], u); d = curve([(i / 14, p) for i, p in enumerate(PB)], u - .06) - c; d /= np.linalg.norm(d); a1 = np.cross(d, [1, 0, 0]); a1 /= np.linalg.norm(a1); r0 = RB(u) * .99; n = 26        # her feathers, in courses: each ends in points
        ring = lambda v, k=k, c=c, d=d, a1=a1, r0=r0, L=L, n=n: [c + d * L * v * (1 if (j + k) % 2 else .60) + (vec(1, 0, 0) * math.sin(TAU * j / n) + a1 * math.cos(TAU * j / n)) * (r0 + .055 * v * (1 if (j + k) % 2 else .5)) for j in range(n)]; s.rings([ring(0), ring(.55), ring(1.)], m, cap0=False, cap1=False, bone=bw)
    # her head: a hook, a frown, and three bolts for a crest
    s.blob((0, 2.24, -.46), (.205, .200, .245), 'pale', n=15, k=9, bone='Head'); along(s, [(-.60, 2.240, .125, .095, .055), (-.76, 2.235, .100, .085, .045), (-.92, 2.205, .068, .070, .055), (-1.02, 2.140, .038, .058, .075), (-1.045, 2.060, .014, .030, .050)], ['beak', 'beak', 'beak', 'horn'], n=11, bone='Head'); along(s, [(-.56, 2.175, .105, .02, .055), (-.72, 2.155, .080, .02, .046), (-.86, 2.140, .045, .015, .030), (-.93, 2.140, .012, .008, .012)], 'beak', n=10, bone='Jaw'); s.blob((0, 2.178, -.68), (.078, .010, .17), 'mouth', n=9, k=3, bone='Head'); eyes(s, (.128, 2.285, -.610), .052, (1, .80, .22), lid=.70, bone='Head', out=.60, tilt=20)
    for i, (x, h, b) in enumerate(((0, .52, .30), (.09, .40, .34), (-.09, .40, .34))):
        p = vec(x, 2.40, -.42); s.bone('Crest%d' % i, p, 'Head'); s.tube([p - [0, .06, 0], p + [x * .5 + .05, .38 * h, .30 * b], p + [x * .5 - .06, .50 * h, .38 * b], p + [x * 1.6 + .04, h, b]], [.050, .052, .044, .002], 'volt', n=4, flat=(1, .6), bone='Crest%d' % i)
    # wings, made spread: four lengths of arm, three courses of feathers
    for x, sd in ((1, 'L'), (-1, 'R')):
        J = [vec(x * .34, 1.52, -.08), vec(x * 1.12, 1.66, .02), vec(x * 1.92, 1.62, -.10), vec(x * 2.60, 1.56, .00), vec(x * 3.05, 1.52, .10)]; n = ['Wing%s%d' % (sd, i) for i in range(4)]; [s.bone(b, p, 'Chest' if i == 0 else n[i - 1]) for i, (b, p) in enumerate(zip(n, J))]; ww = chain(J, n, soft=.30, root='Chest'); s.tube(bend([vec(x * .10, 1.46, -.08)] + J, 14), [.20, .19, .17, .15, .135, .125, .115, .105, .095, .085, .078, .07, .06, .05, .035], 'storm', n=9, bone=ww); arm = lambda u: curve([(i / 4, p) for i, p in enumerate(J)], u)
        for c, (u0, u1, cnt, L0, L1, w, m, dy, fan) in enumerate(((.02, 1.00, 19, .95, 1.45, .135, ('storm', 'hide'), -.030, 1.), (.02, .96, 17, .62, .82, .115, ('slate', 'storm'), .000, .9), (.03, .93, 15, .34, .42, .095, ('pale', 'slate'), .030, .8))):
            for i in range(cnt):
                u = lerp(u0, u1, i / (cnt - 1)); p = arm(u) + [0, dy, .02]; a = math.radians(lerp(6, 74, max(0, (u - .45) / .55) ** 1.25 * fan)); L = lerp(L0, L1, u ** 1.4) * (1 + .05 * math.sin(i * 2.1)); d = vec(x * math.sin(a), -.05 - .06 * u, math.cos(a)); q = np.cross([0, 1, 0], d); q /= np.linalg.norm(q); s.sheet(lambda uu, v, p=p, d=d, q=q, L=L, w=w: p + d * L * v + q * (uu - .5) * w * (.85 + .5 * math.sin(math.pi * min(1, v * .9 + .1))) * (1 if v < .85 else (1 - v) / .15 * .75 + .25) - vec(0, .035 * (2 * uu - 1) ** 2, 0), 2, 5, .014, m[i % 2], bone=ww)
                if c == 0 and i % 3 == 2:
                    s.tube([p + d * L * .30, p + d * L * .52 + q * .025, p + d * L * .56 - q * .025, p + d * L * .92], [.004, .018, .016, .002], 'volt', n=4, flat=(1, .5), bone=ww)
    for i in range(9):                   # the fan of her tail
        a = math.radians(lerp(-52, 52, i / 8)); d = vec(math.sin(a), -.16, math.cos(a)); q = np.cross([0, 1, 0], d); q /= np.linalg.norm(q); p = vec(math.sin(a) * .10, .93 + .006 * (i % 2), .72); L = 1.15 - .25 * abs(math.sin(a)); s.sheet(lambda u, v, p=p, d=d, q=q, L=L: p + d * L * v + q * (u - .5) * (.12 + .13 * v) * (1 if v < .88 else .75) - vec(0, .03 * (2 * u - 1) ** 2, 0), 2, 5, .016, 'hide' if i % 2 else 'storm', bone='Tail'); s.sheet(lambda u, v, p=p, d=d, q=q, L=L: p + d * L * lerp(.78, .90, v) + q * (u - .5) * .215 + vec(0, .012, 0), 2, 1, .010, 'gold', bone='Tail')
    for side, x in SIDES:
        L, K, F = (x * .22, 1.00, .16), (x * .27, .56, -.02), (x * .27, .11, .12); G = ['Leg' + side, 'Shin' + side, 'Foot' + side]; [s.bone(b, p, u) for b, p, u in zip(G, (L, K, F), ('Hips', G[0], G[1]))]; w = chain([L, K, F], G, soft=.2, root='Hips'); s.tube(bend([L, lerp(vec(*L), vec(*K), .6), K], 5), [.21, .205, .175, .125, .085, .06], 'slate', n=10, bone=w); s.tube(bend([K, F], 4), [.055, .048, .046, .048, .055], 'leg', n=7, bone=w)
        for dx, dz in ((-.13, -.26), (.02, -.31), (.16, -.24), (0, .20)):
            t_ = vec(*F) + [dx * x, -.075, dz]; s.tube([vec(*F) + [0, -.02, 0], vec(*F) + [dx * x * .6, -.045, dz * .6], t_], [.045, .040, .032], 'leg', n=6, bone=G[2]); s.spike(t_ - [0, -.005, 0], t_ + [dx * x * .25, -.035, dz * .42], .030, 'horn', n=5, steps=2, curl=(0, .03, 0), bone=G[2])
    return s


def flying(s):
    r = Reel(s, dict(Land=1.6, Show=5.0, Wait=2.8, Rise=1.4, Fly=.9), loops=('Wait', 'Fly'), legs=dict(L=('LegL', 'ShinL', 'FootL'), R=('LegR', 'ShinR', 'FootR')), springs=[(['Crest0'], (.12, .18, .002)), (['Crest1'], (.12, .18, .002)), (['Crest2'], (.12, .18, .002))])

    def fold(c, kv):                     # 1: shut, 0: spread
        for j, (y, z) in enumerate(((62, -30), (-138, 0), (146, -10), (16, 0))):
            c.both('Wing*%d' % j, ry=[(t, y * v) for t, v in kv], rz=[(t, z * v) for t, v in kv])

    def beat(c, kv):                     # up (degrees)
        for j, k in enumerate((.62, .30, .26, .20)):
            c.both('Wing*%d' % j, rz=[(t, v * k) for t, v in kv])
    a = r['Land']; a.air([(0, 1), (.38, 1), (.50, 0), (1, 0)]); fold(a, [(0, .1), (.52, 0), (.70, .3), (.92, 1), (1, 1)]); beat(a, [(0, 60), (.12, -30), (.26, 66), (.40, -34), (.52, 58), (.66, 46), (.88, 0), (1, 0)]); a.k('Hips', rx=[(0, -46), (.40, -42), (.58, 12), (.74, -4), (1, 0)], y=[(.40, 0), (.56, -.22), (.74, .03), (.9, 0)]); a.both('Leg', rx=[(0, -50), (.40, -60), (.52, 0)]); a.both('Shin', rx=[(0, 30), (.40, 20), (.52, 0)]); a.k('Tail', rx=[(0, 34), (.45, 40), (.66, -10), (.9, 0)]); a.k('Neck', rx=[(0, 40), (.5, 34), (.7, -6), (1, 0)])
    # preens; sees to the small one; and stands up in all of it
    q = r['Show']; fold(q, [(0, 1), (.42, 1), (.54, .15), (.58, 0), (.76, 0), (.86, .9), (.90, 1), (1, 1)]); beat(q, [(0, 0), (.42, 0), (.56, 40), (.60, 62), (.64, 52), (.76, 58), (.86, 0), (1, 0)]); q.during(.60, .76).wboth('Wing*2', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], rz=(4, 9)); q.k('Neck', rx=[(0, 0), (.05, 20), (.17, 26), (.22, 0), (.27, 52), (.40, 50), (.46, 10), (.56, -24), (.76, -18), (.86, 0), (1, 6)], ry=[(0, 0), (.05, 70), (.17, 74), (.22, 0)]); q.k('Head', rx=[(0, 0), (.05, 44), (.17, 50), (.22, 0), (.27, 20), (.40, 22), (.46, 0), (.56, -20), (.76, -16), (.86, 0), (1, 6)], rz=[(.24, 0), (.29, 24), (.33, 24), (.36, -20), (.40, -20), (.44, 0)], ry=[(.05, 30), (.17, 34), (.22, 0)]); q.during(.06, .17).w('Head', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], rx=(9, 5)); q.k('Jaw', rx=[(.56, 0), (.60, 40), (.74, 36), (.79, 0)]); q.during(.60, .75).w('Jaw', rx=(5, 7)); q.k('Hips', y=[(.40, 0), (.50, -.10), (.60, .08), (.76, .05), (.88, 0)], rx=[(.46, 0), (.58, -16), (.76, -13), (.88, 0)]); q.k('Tail', rx=[(.46, 0), (.58, 24), (.76, 20), (.88, 0)])
    w = r['Wait']; fold(w, [(0, 1), (1, 1)]); w.w('Chest', rx=(1.5, 1)); w.k('Neck', ry=[(0, 0), (.10, 0), (.14, 34), (.40, 34), (.44, -30), (.70, -30), (.74, 0), (1, 0)], rx=[(0, 6), (1, 6)]); w.k('Head', rz=[(0, 0), (.20, 0), (.24, 16), (.36, 16), (.40, 0), (.50, 0), (.54, -16), (.66, -16), (.70, 0), (1, 0)], rx=[(0, 6), (1, 6)])
    u = r['Rise']; u.air([(0, 0), (.34, 0), (.42, 1), (1, 1)]); fold(u, [(0, 1), (.26, .1), (.32, 0), (1, 0)]); beat(u, [(0, 0), (.30, 66), (.44, -40), (.60, 58), (.72, -40), (.86, 56), (1, -36)]); u.k('Hips', y=[(0, 0), (.28, -.34), (.40, .10), (.5, 0)], rx=[(0, 0), (.28, 16), (.44, -34), (1, -46)]); u.both('Leg', rx=[(.40, 0), (.60, 46), (1, 60)]); u.both('Shin', rx=[(.40, 0), (.60, 30), (1, 40)]); u.k('Neck', rx=[(0, 6), (.28, 24), (.44, 20), (1, 30)]); u.k('Tail', rx=[(.3, 0), (.44, 26), (1, 6)])
    f = r['Fly']; f.air(1); beat(f, [(0, -36), (.30, 40), (.48, 58), (.62, 50), (1, -36)]); f.both('Leg', rx=60); f.both('Shin', rx=40); f.k('Hips', rx=-14, y=[(0, .10), (.45, -.10), (1, .10)]); f.k('Neck', rx=16); f.k('Tail', rx=6); f.both('Wing*2', ry=[(0, 0), (.25, 16), (.5, 0), (1, 0)])
    return r.after('Show', 'Land').after('Wait', 'Show').after('Rise', 'Wait')


def chick():
    s = Sculpt('Chick'); s.about = True; s.crease = 60; s.paint('fluff', 'fur', C(.76, .76, .96)); s.paint('hide', 'fur', C(.56, .56, .80)); s.paint('pale', 'fur', C(.96, .96, 1)); s.paint('beak', 'glaze', C(1, .76, .30)); s.paint('mouth', 'plain', C(.90, .30, .36)); s.paint('shell', 'glaze', C(.90, .92, .98)); s.paint('spot', 'glaze', C(.48, .50, .78)); s.paint('inside', 'plain', C(.98, .96, .92)); s.paint('volt', 'glow', C(1, .92, .42), hot=C(1, 1, .94), cool=C(.66, .52, 1))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Body', 'Bob', (0, .20, 0)), ('Head', 'Body', (0, .50, -.02)), ('Jaw', 'Head', (0, .60, -.20)), ('Lid', 'Head', (0, .84, .0)), ('FlapL', 'Body', (.27, .36, .0)), ('FlapR', 'Body', (-.27, .36, .0))):
        s.bone(n, at, up)
    s.blob((0, .27, .02), (.31, .28, .30), 'fluff', n=14, k=8, bone='Body'); s.blob((0, .24, -.10), (.23, .21, .22), 'pale', n=12, k=7, bone='Body'); s.blob((0, .63, -.02), (.245, .225, .235), 'fluff', n=14, k=8, bone='Head')
    for k in range(18):
        a, h = k * 2.4, .2 + .5 * (k / 18); s.spike((math.sin(a) * .26, h, math.cos(a) * .25), (math.sin(a) * .36, h + .05, math.cos(a) * .34), .045, 'hide' if k % 3 == 0 else 'fluff', n=4, steps=1, bone='Body' if h < .45 else 'Head')
    along(s, [(-.20, .625, .125, .075, .02), (-.29, .620, .100, .055, .015), (-.37, .605, .045, .030, .012), (-.40, .595, .012, .010, .006)], 'beak', n=10, bone='Head'); along(s, [(-.18, .595, .120, .015, .060), (-.28, .590, .095, .012, .045), (-.35, .592, .040, .008, .020)], 'beak', n=10, bone='Jaw'); s.blob((0, .600, -.25), (.085, .010, .09), 'mouth', n=9, k=3, bone='Head'); eyes(s, (.115, .700, -.175), .056, (.40, .34, .80), bone='Head', out=.42); [s.spike((x * .02, .845, .03), (x * .05, .95 + .02 * abs(x), .04), .016, 'volt', n=4, steps=1, bone='Head') for x in (-1, 0, 1)]
    for x, n in ((1, 'FlapL'), (-1, 'FlapR')):
        [s.sheet(lambda u, v, k=k: vec(x * (.26 + .20 * v), .37 - .10 * k * v - .03 * v, (u - .5) * .15 * (1 - .4 * v) + .03 * k), 2, 3, .014, 'hide' if k % 2 else 'fluff', bone=n) for k in range(3)]
    E = lambda a, v: (lambda r, y: vec(math.sin(a) * r, y + (.045 * (-1) ** int(round(a / TAU * 14)) if v == 0 else 0), math.cos(a) * r))(.30 * math.cos(v * math.pi / 2) ** .8 + .002, .76 + .30 * math.sin(v * math.pi / 2)); s.rings([[E(TAU * j / 14, v) for j in range(14)] for v in (0, .3, .55, .78, .93, 1)], 'shell', cap0=False, cap1=False, bone='Lid'); s.rings([[E(TAU * j / 14, v) * [.94, .985, .94] for j in range(14)][::-1] for v in (0, .5, .95)], 'inside', cap0=False, cap1=False, bone='Lid'); [s.blob(E(a, v), (.05, .04, .05), 'spot', n=7, k=3, bone='Lid') for a, v in ((.5, .45), (2.2, .35), (3.7, .5), (5.2, .4), (1.4, .75), (4.4, .72))]
    return s


def cheeping(s):
    r = Reel(s, dict(Hatch=1.5, Beg=.5, Duck=1.2, Sleep=2.0), loops=('Beg',), flies=True); h = r['Hatch']; h.k('Body', y=[(0, -.42), (.50, -.42), (.60, .10), (.70, -.03), (.80, 0), (1, 0)], sy=[(.5, .8), (.60, 1.16), (.72, .94), (.85, 1)]); h.k('Head', ry=[(.62, 0), (.72, 40), (.84, -40), (.94, 0)], rx=[(.6, -20), (.74, 0)]); h.k('Jaw', rx=[(.56, 0), (.62, 40), (.72, 0), (.86, 0), (.91, 36), (.97, 0)]); h.both('Flap', rz=[(.55, 0), (.62, 50), (.70, 0), (.90, 0), (.94, 40), (1, 0)]); h.k('Lid', rz=[(.60, 0), (.68, 12), (.80, -8), (.9, 0)])
    b = r['Beg']; b.k('Jaw', rx=[(0, 0), (.20, 46), (.44, 40), (.60, 0), (1, 0)]); b.k('Head', rx=[(0, 0), (.25, -34), (.6, -24), (1, 0)]); b.k('Body', y=[(0, 0), (.25, .07), (.5, 0), (1, 0)]); b.wboth('Flap', rz=(30, 3, 0, 24))
    d = r['Duck']; d.k('Body', y=[(0, 0), (.12, -.26), (.70, -.26), (.84, 0), (1, 0)], sy=[(0, 1), (.12, .84), (.7, .84), (.84, 1)]); d.k('Head', rx=[(0, 0), (.12, 30), (.6, 30), (.74, 0)], ry=[(.70, 0), (.80, 30), (.90, -30), (1, 0)]); d.k('Lid', y=[(0, 0), (.12, -.14), (.68, -.14), (.80, 0)]); d.w('Body', env=[(.1, 1), (.65, 1), (.7, 0)], x=(.012, 14))
    z = r['Sleep']; z.k('Jaw', rx=[(.04, 0), (.16, 52), (.30, 44), (.38, 0)]); z.k('Head', rx=[(0, 0), (.16, -30), (.38, 10), (.60, 34), (1, 34)], rz=[(.38, 0), (.60, 14), (1, 14)]); z.k('Body', y=[(.40, 0), (.62, -.22), (1, -.22)], sy=[(.6, 1), (.75, .96), (.9, 1), (1, .98)]); z.k('Lid', y=[(.46, 0), (.66, -.17), (1, -.17)], rx=[(.46, 0), (.66, 10), (1, 10)]); return r.after('Sleep', 'Beg')


def crag():
    """x right, z ahead. The top of a mountain, and on it what she's made of everybody who ever sailed near it."""
    s = Sculpt('Crag'); s.crease = 38; rng = np.random.RandomState(11); s.paint('rock', 'stone', C(.44, .43, .56)); s.paint('rockB', 'stone', C(.34, .33, .46)); s.paint('snow', 'plain', C(.94, .96, 1), brush=.05); s.paint('oak', 'wood', C(.56, .40, .28)); s.paint('dark', 'wood', C(.34, .24, .20)); s.paint('rope', 'rope', C(.86, .76, .54)); s.paint('sail', 'cloth', C(.92, .88, .78)); s.paint('red', 'cloth', C(.80, .24, .26)); s.paint('gold', 'gilt', C(1, .80, .36)); s.paint('iron', 'metal', C(.24, .26, .34)); s.paint('shell', 'glaze', C(.90, .92, .98)); s.paint('spot', 'glaze', C(.48, .50, .78)); s.paint('inside', 'plain', C(.98, .96, .92)); s.paint('down', 'fur', C(.82, .82, .96))
    s.bone('Rock', (0, 0, 0)); n = 22; prof = [(-.04, 2.75), (.22, 2.45), (.46, 2.12), (.70, 1.86), (.86, 1.66), (.90, 1.20), (.90, .02)]; f = lambda a, k: 1 + .10 * math.sin(3 * a + k * .7) + .07 * math.sin(7 * a - k); s.rings([[vec(math.sin(a) * r * f(a, k), y + .05 * math.sin(5 * a + 2 * k) * (1 if 0 < k < 5 else 0), math.cos(a) * r * .92 * f(a, k)) for a in np.linspace(0, TAU, n + 1)[:-1]] for k, (y, r) in enumerate(prof)], ['rockB', 'rock', 'rockB', 'rock', 'snow', 'snow'], cap0=False, bone='Rock')
    for i in range(15):                  # broken teeth round it
        a = TAU * i / 15 + rng.uniform(-.1, .1); r = rng.uniform(1.95, 2.45); h = rng.uniform(.35, .8) * (1.5 if abs(a - math.pi) < 1.1 else .8); c = vec(math.sin(a) * r, 0, math.cos(a) * r * .92); q = rng.uniform(.18, .32); s.rings([[c + [math.sin(b) * q * k * rng.uniform(.8, 1.15), y, math.cos(b) * q * k * rng.uniform(.8, 1.15)] for b in np.linspace(0, TAU, 7)[:-1]] for y, k in ((-.05, 1.2), (h * .5, .95), (h * .85, .55), (h, .08))], ['rock', 'rock', 'snow'], bone='Rock')
    s.bone('Nest', (0, .88, .25)); N = vec(0, .88, .25)
    for i in range(46):                  # spars and masts, laid round and woven
        a = TAU * i / 46 * 3 + rng.uniform(-.1, .1); lay_ = i / 46; r = 1.02 + .26 * math.sin(lay_ * 9) * .5 + rng.uniform(-.08, .08); y = .05 + .42 * lay_; L = rng.uniform(.65, 1.25); c = N + vec(math.sin(a) * r, y, math.cos(a) * r * .92); d = vec(math.cos(a), rng.uniform(-.14, .20), -math.sin(a)); s.tube([c - d * L * .6, c + d * L * .6], [.052, .036], ('oak', 'dark', 'oak')[i % 3], n=6, bone='Nest')
    [s.tube([N + vec(math.sin(a) * 1.05, .1, math.cos(a) * .97), N + vec(math.sin(a + .12) * 1.55, .62 + .5 * k % .4, math.cos(a + .12) * 1.42), N + vec(math.sin(a + .16) * 1.75, .85 + .5 * k % .4, math.cos(a + .16) * 1.62)], [.060, .048, .030], 'oak', n=6, bone='Nest') for k, a in enumerate((1.9, 2.6, 3.7, 4.5))]; s.blob(N + [0, .06, 0], (.92, .16, .85), 'down', n=16, k=5, bone='Nest'); [s.blob(N + [math.sin(a) * .78, .17, math.cos(a) * .70], (.20, .10, .17), 'down', n=8, k=4, bone='Nest') for a in np.linspace(0, TAU, 12)[:-1]]
    W = N + vec(-1.12, .34, .62); s.tube([W + vec(math.cos(a) * .27, math.sin(a) * .27, .04) for a in np.linspace(0, TAU, 21)], .030, 'oak', n=6, bone='Nest'); s.blob(W + [0, 0, .04], (.065, .065, .05), 'gold', n=9, k=5, bone='Nest'); [s.tube([W + [math.cos(a) * .05, math.sin(a) * .05, .04], W + [math.cos(a) * .37, math.sin(a) * .37, .04]], [.018, .022], 'oak', n=5, bone='Nest') for a in np.linspace(0, TAU, 9)[:-1]]
    A = N + vec(1.16, .22, .66); s.tube([A + [0, .42, 0], A + [.04, -.20, .04]], [.030, .034], 'iron', n=6, bone='Nest'); s.tube([A + [-.26, .02, .02], A + [-.15, -.16, .03], A + [.04, -.22, .04], A + [.22, -.13, .05], A + [.31, .06, .05]], [.006, .036, .044, .036, .006], 'iron', n=6, bone='Nest'); s.tube([A + [math.cos(a) * .06, .47 + math.sin(a) * .06, 0] for a in np.linspace(0, TAU, 11)], .014, 'iron', n=4, bone='Nest'); s.tube([A + [-.13, .33, 0], A + [.13, .33, 0]], .018, 'iron', n=5, bone='Nest')
    m0 = N + vec(1.30, .20, -.62); s.bone('Pole', m0, 'Nest'); m1 = m0 + vec(.30, 1.75, -.20); s.tube([m0 - [0, .25, 0], m1], [.060, .034], 'oak', n=7, bone='Pole'); s.bone('Rag', lerp(m0, m1, .80), 'Pole'); g = lerp(m0, m1, .80); s.sheet(lambda u, v: g + vec(.03 + .95 * u, .16 - .36 * v * (1 - .35 * u) - .10 * u, .06 * math.sin(u * 8)), 9, 3, .012, 'red', bone='Rag'); s.sheet(lambda u, v: N + vec(lerp(-.95, -.10, u), .40 - .52 * v + .06 * math.sin(u * 7), .98 + .22 * v + .05 * math.sin(u * 9 + v * 4)), 8, 4, .014, 'sail', bone='Nest')
    s.bone('Egg', N + [0, .14, .10], 'Nest'); c = N + vec(0, .14, .10); E = lambda a, v: (lambda r, y: c + vec(math.sin(a) * r, y + (.045 * (-1) ** int(round(a / TAU * 14)) if v == 1 else 0), math.cos(a) * r))(.20 + .135 * math.sin(v * math.pi / 2), -.05 + .36 * v); s.rings([[E(TAU * j / 14, v) for j in range(14)] for v in (0, .25, .5, .75, 1)], 'shell', cap1=False, bone='Egg'); s.rings([[c + (E(TAU * j / 14, v) - c) * [.93, .99, .93] + [0, .01, 0] for j in range(14)][::-1] for v in (0, .5, 1)], 'inside', cap0=False, cap1=False, bone='Egg'); [s.blob(E(a, v), (.05, .04, .05), 'spot', n=7, k=3, bone='Egg') for a, v in ((.6, .5), (1.9, .6), (3.1, .45), (4.3, .6), (5.5, .5))]; return s


def crack(k):
    """How far it's got: the lines of it, on a piece of sky facing +z, k of 3."""
    s = Sculpt('Crack%d' % k); rng = np.random.RandomState(5); s.paint('volt', 'glow', C(1, .94, .60), hot=C(1, 1, 1), cool=C(.70, .60, 1)); arms = 9
    for i in range(arms):
        a0 = TAU * i / arms + .17 * math.sin(i * 3.); L = (.62, 1.10, 1.62)[k] * (.75 + .35 * math.sin(i * 1.7) ** 2); P = [vec(0, 0, 0)]; a = a0; r = 0
        for j in range(3 + 2 * k):
            r += L / (3 + 2 * k); a = a0 + .16 * (-1) ** j * (1 + .3 * math.sin(i + j)); P.append(vec(math.cos(a) * r, math.sin(a) * r, 0))
        s.tube(P, [.030 * (1 - j / len(P)) + .003 for j in range(len(P))], 'volt', n=4, flat=(1, .5))
        if k and i % 2 == 0:
            q = P[len(P) // 2]; d = vec(math.cos(a0 + .7), math.sin(a0 + .7), 0); s.tube([q, q + d * L * .18, q + d * L * .22 + [.05, -.03, 0], q + d * L * .42], [.016, .013, .011, .002], 'volt', n=4, flat=(1, .5))
    for r_ in ((), (.34,), (.42, .86))[k]:
        for i in range(arms):
            a, b = TAU * i / arms, TAU * (i + 1) / arms; s.tube([(math.cos(q) * r_ * (1 + .08 * math.sin(q * 7)), math.sin(q) * r_ * (1 + .08 * math.sin(q * 7)), 0) for q in (a, (a + b) / 2 + .06, b)], .011, 'volt', n=4, flat=(1, .5)) if (i + int(r_ * 10)) % 3 else None
    return s


def hole():
    """The hole in it, facing +z: what's the other side, and an edge like an egg's."""
    s = Sculpt('Hole'); s.crease = 20; rng = np.random.RandomState(9); s.paint('night', 'plain', C(.07, .04, .16), edge=0., brush=.0); s.paint('shell', 'glaze', C(.62, .56, .88)); s.paint('rim', 'glow', C(1, .94, .60), hot=C(1, 1, 1), cool=C(.70, .60, 1)); s.paint('star', 'glow', C(1, 1, .90), hot=C(1, 1, 1), cool=C(.7, .8, 1)); n = 22; R_ = [1.22 * (1 + (.16 if i % 2 else -.10) + rng.uniform(-.05, .05)) for i in range(n)]; P = lambda i, k, z: vec(math.cos(TAU * i / n) * R_[i % n] * k, math.sin(TAU * i / n) * R_[i % n] * k, z)
    s.rings([[P(i, k, z) for i in range(n)] for k, z in ((.02, -.10), (1.03, -.10), (1.03, -.02), (.02, -.02))], 'night', cap0=False, cap1=False); s.tube([P(i, 1.02, 0) for i in range(n + 1)], .036, 'rim', n=4, flat=(1, .6))
    for i in range(n):                   # (bits of shell that haven't come away)
        if i % 3 != 1:
            a, b, c = P(i, 1.0, .01), P(i + 1, 1.0, .01), P(i, 1.24 + .1 * rng.rand(), .10); s.mesh([a, b, c, a - [0, 0, .04], b - [0, 0, .04], c - [0, 0, .04]], [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], 'shell')
    [s.blob((math.cos(a) * r, math.sin(a) * r, -.01), .012 + .014 * rng.rand(), 'star', n=5, k=3) for a, r in ((rng.uniform(0, TAU), rng.uniform(.3, .95)) for _ in range(22))]; return s


def shard():
    """A bit of sky, with a star on it."""
    s = Sculpt('Shard'); s.crease = 20; s.paint('sky', 'glaze', C(.44, .38, .78)); s.paint('shell', 'glaze', C(.90, .88, 1)); s.paint('star', 'glow', C(1, 1, .8), hot=C(1, 1, 1), cool=C(.8, .8, 1)); V = [vec(-.30, -.22, 0), vec(.26, -.28, .03), vec(.34, .08, .05), vec(.02, .34, .03), vec(-.28, .14, .0)]; s.mesh(V + [v - [0, 0, .05] for v in V], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5) for i in range(5)], 'sky'); s.mesh([v * [.96, .96, 1] - [0, 0, .052] for v in V] + [v * [.96, .96, 1] - [0, 0, .060] for v in V], [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(i, i + 5, (i + 1) % 5 + 5, (i + 1) % 5) for i in range(5)], 'shell'); s.mesh([vec(.03 + math.sin(a) * r, .02 + math.cos(a) * r, .034) for a, r in ((TAU * k / 10, .085 if k % 2 == 0 else .036) for k in range(10))] + [vec(.03, .02, .056)] + [vec(.03, .02, .01)], [(k, (k + 1) % 10, 10) for k in range(10)] + [((k + 1) % 10, k, 11) for k in range(10)], 'star'); return s


def peck():
    """As much of her as comes through: along +z from 0, 2.1 m of it. The beak's open."""
    s = Sculpt('Peck'); s.crease = 46; s.paint('slate', 'fur', C(.48, .50, .72)); s.paint('storm', 'fur', C(.34, .34, .54)); s.paint('hide', 'fur', C(.24, .23, .42)); s.paint('pale', 'fur', C(.86, .88, .98)); s.paint('beak', 'glaze', C(1, .74, .26)); s.paint('horn', 'glaze', C(.20, .16, .26)); s.paint('mouth', 'plain', C(.80, .26, .36)); s.paint('volt', 'glow', C(1, .92, .42), hot=C(1, 1, .94), cool=C(.66, .52, 1)); s.paint('eyeball', 'plain', C(.98, .96, .90), brush=0, edge=0); s.paint('gold', 'glaze', C(1, .80, .22)); s.paint('dark', 'plain', C(.05, .03, .08), edge=0.)
    s.bone('Neck', (0, 0, 0)); s.bone('Up', (0, .02, 1.10), 'Neck'); s.bone('Down', (0, -.06, 1.10), 'Neck'); s.tube([(0, 0, -.1), (0, 0, .3), (0, 0, .7), (0, .02, 1.0)], [.50, .44, .37, .34], 'storm', n=16, bone='Neck')
    for k, (z, r, m) in enumerate(((.20, .50, 'slate'), (.42, .46, 'storm'), (.62, .43, 'pale'), (.82, .41, 'pale'))):
        n = 24; ring = lambda v: [(math.sin(TAU * j / n) * (r + .06 * v * (1 if (j + k) % 2 else .5)), math.cos(TAU * j / n) * (r + .06 * v * (1 if (j + k) % 2 else .5)), z + .12 - .32 * v * (1 if (j + k) % 2 else .6)) for j in range(n)]; s.rings([ring(0), ring(.5), ring(1)], m, cap0=False, cap1=False, bone='Neck')
    s.blob((0, .05, 1.08), (.36, .35, .40), 'pale', n=18, k=10, bone='Neck'); along(s, [(1.26, .07, .22, .16, .07), (1.52, .07, .18, .15, .07), (1.80, .02, .12, .125, .09), (1.98, -.08, .07, .10, .12), (2.06, -.22, .025, .05, .08)], ['beak', 'beak', 'beak', 'horn'], n=13, bone='Up'); along(s, [(1.24, -.08, .19, .03, .10), (1.50, -.11, .145, .03, .085), (1.74, -.13, .08, .025, .055), (1.86, -.13, .02, .012, .02)], 'beak', n=12, bone='Down'); s.blob((0, -.03, 1.42), (.14, .02, .28), 'mouth', n=10, k=3, bone='Down')
    for x in (1, -1):
        e = vec(x * .235, .14, 1.30); s.blob(e, .095, 'eyeball', n=11, k=7, bone='Neck'); s.blob(e + [x * .040, 0, .045], (.068, .076, .066), 'gold', n=9, k=6, bone='Neck'); s.blob(e + [x * .072, 0, .085], (.034, .046, .034), 'dark', n=8, k=5, bone='Neck'); s.blob(e + [x * .01, .065, .0], (.125, .055, .13), 'hide', n=10, k=5, rot=(-12, 0, -x * 24), bone='Neck')
    [s.tube([(x, .32, 1.10), (x * 1.4 + .06, .50, .92), (x * 1.4 - .05, .56, .84), (x * 2.2, .78 - abs(x), .55)], [.07, .07, .055, .002], 'volt', n=4, flat=(1, .6), bone='Neck') for x in (0, .12, -.12)]; return s


def bolt():
    """Two strands of it, wound together: 5 m, straight down to 0; and it spreads out over the floor like roots."""
    s = Sculpt('Strike'); rng = np.random.RandomState(4); s.paint('volt', 'glow', C(1, .94, .50), hot=C(1, 1, .96), cool=C(.74, .56, 1)); s.paint('vio', 'glow', C(.74, .58, 1), hot=C(1, .96, 1), cool=C(.40, .24, .94))
    for k, m in ((0, 'volt'), (1, 'vio')):
        P = [vec(math.sin(1.05 * j + math.pi * k) * .30 * (.4 + .06 * j) + rng.uniform(-.05, .05), .5 * j, math.cos(1.05 * j + math.pi * k) * .22 * (.4 + .06 * j)) for j in range(11)]; s.tube(P, [.02, .10, .12, .125, .13, .13, .14, .14, .15, .16, .17], m, n=5)
        for j in (3, 5, 7, 8):
            d = 1 if (j + k) % 2 else -1; s.tube([P[j], P[j] + [d * .30, .02, .1], P[j] + [d * .42, -.24, .14], P[j] + [d * .74, -.30, .2], P[j] + [d * .82, -.62, .22]], [.07, .055, .045, .03, .002], m, n=4)
    for i in range(9):
        a = TAU * i / 9; b = a + rng.uniform(-.3, .3); s.tube([(0, .06, 0), (math.sin(a) * .45, .12, math.cos(a) * .45), (math.sin(b) * .95, .05, math.cos(b) * .95), (math.sin(a) * 1.35, .09, math.cos(a) * 1.35)], [.09, .06, .04, .002], 'volt' if i % 2 else 'vio', n=4); s.tube([(math.sin(b) * .95, .05, math.cos(b) * .95), (math.sin(b + .45) * 1.2, .06, math.cos(b + .45) * 1.2)], [.035, .002], 'vio', n=4)
    return s


def plaster():
    s = Sculpt('Plaster'); s.paint('strip', 'cloth', C(.98, .78, .60)); s.paint('pad', 'cloth', C(1, .92, .82)); s.paint('dot', 'plain', C(.80, .56, .42)); O = [(math.copysign(.62, math.cos(a)) + .17 * math.cos(a), .17 * math.sin(a)) for a in np.linspace(math.pi / 2, math.pi / 2 - TAU, 21)[:-1]]; s.rings([[(x, y, z) for x, y in O] for z in (-.012, .022)], 'strip'); s.box((0, 0, .026), (.38, .30, .022), 'pad'); [s.blob((sx * .52 + dx * .09, dy * .08, .024), (.016, .016, .006), 'dot', n=6, k=3) for sx in (1, -1) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]; return s


def shade():
    """All there is of her to begin with. Flat, her head ahead (+z), 6 m across."""
    s = Sculpt('Shade'); s.paint('dark', 'plain', C(.05, .04, .10), edge=0., brush=0.); W = [(0, 1.05), (.16, .86), (.20, .50), (.55, .46), (1.3, .66), (2.1, .58), (2.9, .10), (3.05, -.35), (2.75, -.12), (2.62, -.52), (2.35, -.22), (2.18, -.62), (1.92, -.28), (1.70, -.60), (1.45, -.26), (1.2, -.50), (.95, -.22), (.62, -.40), (.28, -.42), (.24, -.80), (.52, -1.55), (.20, -1.50), (0, -1.66)]; H = W + [(-x, z) for x, z in W[-2:0:-1]]; s.mesh([(x, .010, z) for x, z in H], [(k, k + 1, len(H) - k - 1, (len(H) - k) % len(H)) if 0 < k < len(W) - 2 else (0, 1, len(H) - 1) if k == 0 else (len(W) - 2, len(W) - 1, len(W)) for k in range(len(W) - 1)], 'dark', orient=False); s.mesh([(x, .010, z) for x, z in H], [(k, k + 1, len(H) - k - 1, (len(H) - k) % len(H))[::-1] if 0 < k < len(W) - 2 else (0, 1, len(H) - 1)[::-1] if k == 0 else (len(W) - 2, len(W) - 1, len(W))[::-1] for k in range(len(W) - 1)], 'dark', orient=False); return s


def make(shelf):
    shelf.put(roc(), texels=768, reel=flying); shelf.put(chick(), texels=192, reel=cheeping, ground=None); shelf.put(crag(), texels=512, ground=None); [shelf.put(crack(k), texels=48, ground=None) for k in range(3)]; shelf.put(hole(), texels=128, ground=None); shelf.put(shard(), texels=48, ground=None); shelf.put(peck(), texels=256, ground=None); shelf.put(bolt(), texels=96, ground=None); shelf.put(plaster(), texels=64, ground=None); shelf.put(shade(), texels=16, ground=None)


def sounds(desk):
    wind = lambda d, a: moving(d, [(0, 140), (.4, 420), (1, 160)], [(0, 900), (.4, 2600), (1, 900)]) * env(d, (0, 0), (d * .4, a), (d, 0)); desk.put('Wind', wind(3.6, 1), .09); flap = moving(.42, [(0, 60), (.4, 260), (1, 90)], [(0, 500), (.4, 2200), (1, 400)]) * env(.42, (0, 0), (.14, 1), (.42, 0)); desk.put('Flap', lay((0, flap, 1), (.04, thump(.3, 60, .06, 2), .8)), .15); desk.put('Down', room(lay((0, thump(.6, 52, .11, 2.4), 1.3), (0, hiss(.3, 100, 1300) * fall(.3, .08), 1)), .7, .3), .18)
    tok = lambda f: lay((0, bell(f, .10, (1, 1.8, 2.9), half=.010), .9), (0, thump(.09, 240, .016, 2), 1), (.004, hiss(.03, 1500, 8000) * fall(.03, .007), .6)); desk.put('Tap', tok(1250), .10); desk.put('Knock', room(lay((0, tok(620), 1), (0, thump(.5, 70, .09, 2), 1.3)), 1.4, .5), .21); cr = lambda n, q: lay(*[(float(t), tok(900 + 260 * (i % 5)), .5 + .1 * (i % 4)) for i, t in enumerate(np.cumsum(np.random.RandomState(q).uniform(.012, .05, n)))]); desk.put('Hatch', cr(9, 3), .11); desk.put('Crackle', room(cr(16, 5), 1.0, .35), .14)
    peep = lambda f: tone(.12, (0, f), (.5, f * 1.35), (1, f * 1.05)) * env(.12, (0, 0), (.02, 1), (.12, 0)); desk.put('Cheep', lay((0, peep(2300), 1), (.17, peep(2500), 1)), .08); desk.put('Yawn', tone(.6, (0, 1500), (.4, 2100), (1, 1100), shake=.01) * env(.6, (0, 0), (.2, 1), (.6, 0)), .06)
    desk.put('Cry', room(lay((0, throat(1.3, [(0, 620), (.12, 1050), (.5, 980), (1, 520)], 'eh', to='ah', breath=.5, size=.8) * env(1.3, (0, 0), (.05, 1), (.8, .9), (1.3, 0)), 1), (0, throat(1.3, [(0, 150), (.12, 262), (.5, 245), (1, 130)], 'ah', breath=.4, size=1.6) * env(1.3, (0, 0), (.08, 1), (1.3, 0)), .8)), 1.6, .5), .20); desk.put('Smash', room(lay((0, thump(1.3, 38, .28, 3.2), 1.7), (0, hiss(.12, 900, 12000) * fall(.12, .03), 1.3), (0, cr(30, 8), 1.1), (.05, moving(2.0, [(0, 60), (1, 36)], [(0, 4000), (.2, 1100), (1, 220)]) * fall(2.0, .55), 1.4)), 2.0, .45), .31); desk.put('Tinkle', lay(*[(.07 * i + .02 * (i % 3), bell(1800 + 340 * ((i * 5) % 7), .3, (1, 2.7, 4.1), half=.05), .7 - .05 * i) for i in range(10)]), .10); desk.put('Slap', lay((0, hiss(.05, 500, 5000) * fall(.05, .012), 1), (0, thump(.10, 180, .02, 2), 1)), .15)
