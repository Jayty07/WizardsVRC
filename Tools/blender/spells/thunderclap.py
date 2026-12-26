"""Thunderclap. A festival tower that comes in on its own cloud, a ring of eight drums, and a tanuki who's one drum more than that: the biggest of them
is his belly, and he keeps it for last."""
from psxkit.shop import *

NAME = 'Thunderclap'
RING = [130, 96, 62, 28]                         # where the drums are, each side, up from the bottom (degrees from the top)
AT = lambda a, r=1.16: vec(math.sin(math.radians(a)) * r, 1.36 + math.cos(math.radians(a)) * r, -.52)


def swirl(c, r, out, n=3, turn=0.):
    """Three commas chasing each other, as a list of (path, radii), lying in the x-y plane at c."""
    L = []
    for k in range(n):
        a0 = TAU * k / n + turn; P = [c + vec(math.cos(a0 + u * 2.3) * r * (.42 + .44 * u), math.sin(a0 + u * 2.3) * r * (.42 + .44 * u), out) for u in np.linspace(0, 1, 7)]; L.append((P, [r * x for x in (.20, .23, .20, .15, .10, .06, .01)]))
    return L


def tanuki():
    s = Sculpt('Tanuki'); s.about = True; s.crease = 56
    s.paint('fur', 'fur', C(.58, .42, .30)); s.paint('hide', 'fur', C(.24, .17, .16)); s.paint('dark', 'fur', C(.22, .16, .15)); s.paint('cream', 'fur', C(.96, .88, .72)); s.paint('coat', 'cloth', C(.18, .20, .56)); s.paint('hem', 'cloth', C(.98, .96, .92)); s.paint('red', 'cloth', C(.86, .18, .20)); s.paint('oak', 'wood', C(.80, .62, .40)); s.paint('nose', 'plain', C(.10, .07, .09)); s.paint('mouth', 'plain', C(.56, .16, .20)); s.paint('leaf', 'leaf', C(.42, .74, .26), color2=C(.72, .90, .34)); s.paint('volt', 'glow', C(1, .90, .34), hot=C(1, 1, .9), cool=C(.62, .46, 1)); s.paint('tooth', 'plain', C(1, 1, .96))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, .58, .02)), ('Belly', 'Hips', (0, .84, -.10)), ('Chest', 'Hips', (0, 1.10, .0)), ('Neck', 'Chest', (0, 1.36, -.02)), ('Head', 'Neck', (0, 1.44, -.03)), ('Jaw', 'Head', (0, 1.50, -.18)), ('EarL', 'Head', (.17, 1.80, .0)), ('EarR', 'Head', (-.17, 1.80, .0)), ('Leaf', 'Head', (0, 1.845, -.05)), ('Tail1', 'Hips', (0, .60, .34)), ('Tail2', 'Tail1', (0, .62, .72)), ('Tail3', 'Tail2', (0, .86, 1.02))):
        s.bone(n, at, up)
    W = chain([(0, .58, .02), (0, 1.10, 0), (0, 1.38, -.02)], ['Hips', 'Chest', 'Neck'], soft=.4); s.loft([((0, .44, .02), .24, .22), ((0, .56, .01), .39, .36), ((0, .76, -.02), .47, .46), ((0, .94, -.02), .46, .45), ((0, 1.12, .0), .39, .36), ((0, 1.28, .01), .30, .26), ((0, 1.40, .0), .19, .18)], 'fur', n=16, bone=W); s.blob((0, .84, -.17), (.41, .40, .385), 'cream', n=16, k=9, bone='Belly'); s.blob((0, .80, -.552), (.022, .026, .012), 'hide', n=6, k=3, bone='Belly')
    # his festival coat, open down the front, a mark on its back; a sash that doesn't go all the way round any more
    prof = [(.60, .505, .490), (.78, .515, .505), (.96, .500, .485), (1.12, .430, .395), (1.27, .345, .300), (1.375, .215, .200)]; rx = lambda y: curve([(a, b) for a, b, _ in prof], y); rz = lambda y: curve([(a, c) for a, _, c in prof], y); P = lambda a, y, k=0.: vec(math.sin(a) * (rx(y) + k), y, -math.cos(a) * (rz(y) + k))
    s.sheet(lambda u, v: P(math.radians(lerp(lerp(58, 30, v), 360 - lerp(58, 30, v), u)), lerp(.60, 1.375, v)), 24, 8, .022, 'coat', bone=W); s.sheet(lambda u, v: P(math.radians(lerp(58, 302, u)), lerp(.60, .69, v), .012), 22, 1, .016, 'hem', bone=W)
    for x in (1, -1):
        s.sheet(lambda u, v, x=x: P(x * math.radians(lerp(58, 30, v) + lerp(-1, 11, u)), lerp(.60, 1.375, v), .014), 1, 8, .016, 'hem', bone=W)
    for q, r in swirl(vec(0, 0, 0), .20, 0.):
        s.tube([P(math.pi - p[0] / .47, .98 + p[1], .020) for p in q], [k * .85 for k in r], 'hem', n=5, flat=(1, .35), bone=W)
    s.tube([(math.sin(a) * .285, .565 + .02 * math.cos(a), .01 - math.cos(a) * .265 * 1.38) for a in np.linspace(.75, TAU - .75, 17)], .040, 'red', n=6, flat=(1, 1.3), bone='Hips')
    for x in (1, -1):
        s.tube([(x * .20, .555, -.28), (x * .24, .46, -.36), (x * .22, .34, -.37)], [.038, .044, .030], 'red', n=5, flat=(1, .5), bone='Hips')
    # the tail he's never managed to hide
    T = [(0, .60, .30), (0, .56, .50), (0, .62, .74), (0, .84, 1.00), (0, 1.12, 1.06)]; tw = chain([(0, .60, .34), (0, .62, .72), (0, .86, 1.02), (0, 1.15, 1.06)], ['Tail1', 'Tail2', 'Tail3'], root='Hips'); PT = bend(T, 12); R_ = [.08, .15, .19, .215, .23, .24, .24, .235, .22, .195, .15, .09, .002]
    for a, b, m in ((0, 5, 'fur'), (5, 7, 'dark'), (7, 9, 'fur'), (9, 12, 'dark')):
        s.tube(PT[a:b + 1], R_[a:b + 1], m, n=10, bone=tw)
    # his head: broad, a mask, whiskers of fur at his cheeks
    s.blob((0, 1.62, -.02), (.255, .215, .225), 'fur', n=16, k=9, bone='Head'); [s.blob((x * .215, 1.555, -.02), (.105, .125, .13), 'cream', n=9, k=6, rot=(0, 0, x * 20), bone='Head') for x in (1, -1)]; [s.spike((x * .24, 1.55 - .06 * k, .02), (x * (.37 - .03 * k), 1.50 - .09 * k, .06), .055, 'cream', n=5, steps=1, bone='Head') for x in (1, -1) for k in range(3)]; [s.blob((x * .105, 1.625, -.185), (.092, .072, .055), 'dark', n=10, k=5, rot=(0, x * -14, x * -24), bone='Head') for x in (1, -1)]
    along(s, [(-.16, 1.565, .115, .070, .055), (-.25, 1.550, .090, .055, .040), (-.325, 1.545, .055, .036, .028), (-.345, 1.545, .020, .015, .012)], 'cream', n=11, bone='Head'); s.blob((0, 1.578, -.340), (.036, .026, .022), 'nose', n=8, k=5, bone='Head'); s.blob((0, 1.520, -.215), (.070, .012, .085), 'mouth', n=9, k=3, bone='Head'); along(s, [(-.13, 1.508, .085, .014, .040), (-.22, 1.505, .070, .012, .034), (-.30, 1.512, .036, .010, .020)], 'cream', n=9, bone='Jaw'); [s.spike((x * .050, 1.515, -.27), (x * .050, 1.545, -.275), .010, 'tooth', n=4, steps=1, bone='Jaw') for x in (1, -1)]
    eyes(s, (.100, 1.645, -.225), .040, (.98, .72, .20), lid=.62, bone='Head', out=.42); [s.blob((x * .105, 1.735, -.185), (.045, .020, .020), 'cream', n=7, k=3, rot=(0, 0, x * 12), bone='Head') for x in (1, -1)]
    for x, n in ((1, 'EarL'), (-1, 'EarR')):
        s.blob((x * .185, 1.835, .0), (.075, .082, .035), 'dark', n=9, k=6, bone=n); s.blob((x * .185, 1.830, -.022), (.045, .052, .022), 'cream', n=8, k=5, bone=n)
    # a rope of a headband, tied in front; and the leaf that does the magic
    B = [vec(math.sin(a) * .232, 1.745 + .012 * math.cos(a), -.02 - math.cos(a) * .205) for a in np.linspace(0, TAU, 25)]; s.tube(B, .030, 'hem', n=6, bone='Head'); [s.tube([lerp(B[i], B[i + 1], .1) + [0, .026, 0], lerp(B[i], B[i + 1], .9) - [0, .026, 0]], [.017, .017], 'red', n=4, bone='Head') for i in range(0, 24, 2)]; s.blob((0, 1.765, -.235), (.036, .030, .026), 'hem', n=7, k=4, bone='Head'); [s.spike((0, 1.765, -.24), (x * .10, 1.83, -.25), .024, 'red' if x > 0 else 'hem', n=4, steps=2, bone='Head') for x in (1, -1)]
    s.sheet(lambda u, v: vec((u - .5) * .15 * math.sin(math.pi * min(1, .08 + v * .92)) ** .7, 1.838 + .025 * math.sin(v * 3) + .012 * abs(u - .5), .05 - .22 * v), 4, 6, .008, 'leaf', bone='Leaf'); s.tube([(0, 1.838, .05), (0, 1.850, .10)], [.008, .005], 'leaf', n=4, bone='Leaf')
    for side, x in SIDES:
        S, E, H = (x * .33, 1.255, .0), (x * .50, 1.02, .05), (x * .54, .78, -.06); A = ['Arm' + side, 'Fore' + side, 'Hand' + side]; [s.bone(n, p, u) for n, p, u in zip(A, (S, E, H), ('Chest', A[0], A[1]))]; aw = chain([S, E, H], A, soft=.25, root='Chest'); s.tube(bend([S, E, H], 7), even([.105, .098, .085, .070]), 'fur', n=9, bone=aw); mid = lerp(vec(*S), vec(*E), .72); s.tube([vec(*S) + [-x * .05, .05, 0], vec(*S) + [x * .02, .01, 0], mid], [.120, .145, .165], 'coat', n=11, bone=aw, cap1=False); s.tube([lerp(vec(*S), mid, .84), lerp(vec(*S), mid, 1.02)], [.166, .172], 'hem', n=11, bone=aw); h = vec(*H); s.blob(h + [0, -.05, -.02], (.078, .070, .080), 'dark', n=10, k=6, bone=A[2]); [s.blob(h + [x * (-.045 + .030 * q), -.075, -.085], (.021, .026, .026), 'dark', n=6, k=4, bone=A[2]) for q in range(4)]
        n = 'Bat' + side; s.bone(n, h + [0, -.05, -.02], A[2]); s.tube([h + [0, -.05, .15], h + [0, -.05, -.10], h + [0, -.05, -.44]], [.026, .024, .020], 'oak', n=7, bone=n); s.belt(h + [0, -.05, -.40], .023, .023, .03, .004, 'red', n=7, tilt=(90, 0, 0), bone=n)
        L, K, F = (x * .18, .56, .02), (x * .235, .33, -.06), (x * .235, .13, .03); G = ['Leg' + side, 'Shin' + side, 'Foot' + side]; [s.bone(n, p, u) for n, p, u in zip(G, (L, K, F), ('Hips', G[0], G[1]))]; s.tube(bend([L, K, F], 6), even([.19, .165, .115, .085]), 'fur', n=10, bone=chain([L, K, F], G, soft=.25, root='Hips')); s.loft([((x * .235, .085, .10), .055, .040), ((x * .240, .100, .02), .088, .062), ((x * .245, .085, -.10), .100, .055), ((x * .245, .072, -.19), .080, .036), ((x * .245, .070, -.225), .03, .012)], 'dark', n=10, bone=G[2]); s.box((x * .245, .055, -.05), (.17, .022, .36), 'oak', bevel=.005, bone=G[2]); [s.box((x * .245, .022, z), (.15, .044, .035), 'oak', bone=G[2]) for z in (.05, -.12)]; [s.tube([(x * .245, .075, -.17), (x * (.245 + .085 * q), .110, -.06), (x * (.245 + .080 * q), .065, .02)], .013, 'red', n=5, bone=G[2]) for q in (1, -1)]
    return s


def drumming(s):
    r = Reel(s, dict(Poof=.9, Play=5.0, Wait=1.0, Call=2.6, Boom=1.4, Drop=2.0), loops=('Wait',), legs=dict(L=('LegL', 'ShinL', 'FootL'), R=('LegR', 'ShinR', 'FootR')), arms=dict(L=('ArmL', 'ForeL', 'HandL'), R=('ArmR', 'ForeR', 'HandR')), springs=[(['Tail1', 'Tail2', 'Tail3'], (.07, .13, .003)), (['EarL'], (.14, .2, .002)), (['EarR'], (.14, .2, .002)), (['Leaf'], (.1, .14, .002))])
    X = dict(R=1, L=-1)

    def hit(c, side, t, a, T, big=1.):   # a stroke on the drum at angle a (degrees from the top): off, back, on, and off again
        d = AT(a); q = vec(d[0] * .66, 1.30 + (d[1] - 1.36) * .60, -.04); x = X[side]; away = q + vec(-.10, .06, .34) * big; f = 1 / T; return [(t - .17 * f, vec(x * (q[0] - .12), q[1], .34)), (t - .085 * f, vec(x * away[0], away[1], away[2])), (t, vec(x * q[0], q[1], q[2])), (t + .05 * f, vec(x * q[0], q[1], q[2] + .05)), (t + .16 * f, vec(x * (q[0] - .10), q[1] - .05, .30))]

    def tilt(side, t, a, T):             # and how the stick lies through it: along to the drum's face
        d = AT(a); x = X[side]; ry = x * (52 + 10 * math.sin(math.radians(a))); rx = -(d[1] - 1.36) * 46; f = 1 / T; return [(t - .17 * f, (-40, 0)), (t - .085 * f, (-62, x * 14)), (t, (rx, ry * 1.55)), (t + .05 * f, (rx, ry * 1.5)), (t + .16 * f, (-34, x * 10))]

    def play(c, beats, T, rest=(.52, 1.02, .34)):
        for side in 'RL':
            x = X[side]; K, G_ = [(0, vec(x * rest[0], rest[1], rest[2]))], [(0, (-30, x * 8))]
            for t, a in sorted(beats[side]):
                new = hit(c, side, t, a, T) if a is not None else [(t - .13 / T, vec(x * .62, 1.05, .52)), (t, vec(x * .30, .92, .60)), (t + .10 / T, vec(x * .56, .98, .56))]; g = tilt(side, t, a, T) if a is not None else [(t - .13 / T, (-10, -x * 40)), (t, (10, -x * 72)), (t + .10 / T, (-10, -x * 40))]
                K = [k for k in K if k[0] < new[0][0] - .004] + new; G_ = [k for k in G_ if k[0] < g[0][0] - .004] + g
            K.append((1, vec(x * rest[0], rest[1], rest[2]))); G_.append((1, (-30, x * 8))); K = [k for k in K if 0 <= k[0] <= 1]; G_ = [k for k in G_ if 0 <= k[0] <= 1]; c.hand(side, K); c.grip(side, on=None, rx=[(t, v[0]) for t, v in G_], ry=[(t, v[1]) for t, v in G_])
    a = r['Poof']; a.k('Bob', sx=[(0, .4), (.16, 1.22), (.34, .92), (.55, 1.04), (.8, 1)], sy=[(0, .3), (.16, .72), (.34, 1.16), (.55, .97), (.8, 1)], sz=[(0, .4), (.16, 1.22), (.34, .92), (.55, 1.04), (.8, 1)]); a.k('Hips', y=[(0, -.18), (.30, .02), (1, 0)]); a.both('Arm', rx=[(0, 0), (.30, -60), (.7, -40), (1, -20)], rz=[(0, 0), (.30, 84), (.75, 76), (1, 20)]); a.both('Fore', rx=[(0, -30), (.3, -26), (1, -70)]); a.k('Jaw', rx=[(.20, 0), (.34, 30), (.75, 24), (.95, 0)]); a.k('Neck', rx=[(0, 20), (.30, -14), (.8, -8), (1, 0)]); a.w('Belly', env=[(.2, 1), (1, 0)], y=(.03, 4), rx=(6, 4))
    # the piece: down the ring in pairs, his own belly twice, a stick thrown up and caught, and the ring again at the run
    p = r['Play']; T = 5.; play(p, dict(R=[(.10, 62), (.25, 96), (.40, 28), (.60, None), (.65, None), (.80, 96), (.85, 62), (.90, 130)], L=[(.20, 62), (.30, 96), (.40, 28), (.60, None), (.65, None), (.825, 96), (.875, 62), (.90, 130)]), T)
    for t, x in ((.10, 1), (.20, -1), (.25, 1), (.30, -1)):
        p.k('Chest', ry=[(t - .05, 0), (t - .015, -16 * x), (t, 22 * x), (t + .05, 0)], rz=[(t - .03, 0), (t, -8 * x), (t + .05, 0)])
    p.k('Hips', y=[(.05, 0), (.075, .05), (.10, -.05), (.14, 0), (.175, .04), (.20, -.05), (.24, 0), (.34, .02), (.38, .10), (.40, -.10), (.46, 0), (.57, 0), (.60, -.05), (.625, 0), (.65, -.05), (.69, 0), (.78, 0), (.865, .10), (.90, -.12), (1, -.06)], rx=[(.36, 0), (.38, -8), (.41, 6), (.46, 0), (.56, 0), (.58, -10), (.68, -8), (.74, 0), (.86, -8), (.90, 14), (1, 10)]); p.k('Neck', rx=[(.36, 0), (.39, -18), (.42, 8), (.48, -20), (.55, -22), (.60, 16), (.65, 16), (.72, 0), (.90, 10), (1, 4)], rz=[(.08, 0), (.10, 12), (.20, -12), (.25, 12), (.30, -12), (.36, 0), (.64, 0), (.70, 16), (.76, 0)], ry=[(.08, 0), (.10, 18), (.20, -18), (.25, 18), (.30, -18), (.36, 0)]); p.k('Jaw', rx=[(.38, 0), (.41, 30), (.50, 22), (.55, 0), (.60, 24), (.72, 20), (.78, 0), (.89, 0), (.91, 26), (.97, 8), (1, 0)])
    p.during(.60, .76).w('Belly', env=[(0, 0), (.02, 1), (.3, .5), (.33, 1), (1, 0)], y=(.045, 6), rx=(9, 6), z=(.035, 6, .25)); p.k('Belly', sz=[(.58, 1), (.605, .80), (.625, 1.12), (.65, .82), (.675, 1.10), (.71, 1)]); p.foot('R', [(.46, (0, 0, 0)), (.49, (0, .16, .05)), (.52, (0, 0, 0)), (.55, (0, .16, .05)), (.58, (0, 0, 0))])
    w = r['Wait']; play(w, dict(R=[(.25, 96)], L=[(.75, 96)]), 1.0); w.k('Hips', y=[(0, 0), (.25, -.03), (.5, 0), (.75, -.03), (1, 0)]); w.k('Neck', rz=[(0, 0), (.25, 8), (.5, 0), (.75, -8), (1, 0)]); w.w('Belly', y=(.012, 2))
    # clicks his sticks; up the ring, faster and faster; into the air; and everything he has on the biggest drum there is
    c = r['Call']; T = 2.6; play(c, dict(R=[(.32, 130), (.42, 96), (.50, 62), (.57, 28)], L=[(.36, 130), (.46, 96), (.54, 62), (.60, 28)]), T); K0 = lambda x: [(0, vec(x * .40, 1.45, .40)), (.06, vec(x * .30, 1.90, .30)), (.10, vec(x * .05, 1.98, .34)), (.13, vec(x * .22, 1.96, .32)), (.16, vec(x * .05, 1.98, .34)), (.22, vec(x * .40, 1.3, .36))]
    for side in 'RL':
        x = X[side]; P_, on, wt = c.hands[side]; g0 = c.t; k1 = np.stack([keys([(a, q[i]) for a, q in K0(x)], g0) for i in range(3)], 1); k2 = np.stack([keys([(a, q[i]) for a, q in [(.60, vec(x * .60, 1.5, .1)), (.72, vec(x * .34, 2.02, .06)), (.88, vec(x * .36, 2.06, -.02)), (.94, vec(x * .46, 1.6, .56)), (1, vec(x * .30, .94, .60))]], g0) for i in range(3)], 1); m1, m2 = (g0 < .22)[:, None], (g0 > .635)[:, None]; c.hands[side] = (np.where(m1, k1, np.where(m2, k2, P_)), on, wt); G1 = turns_(g0, [(0, -40, 0), (.06, -80, -x * 20), (.10, -70, -x * 58), (.13, -80, -x * 26), (.16, -70, -x * 58), (.22, -34, x * 10)]); G2 = turns_(g0, [(.60, -40, x * 20), (.72, -110, x * 6), (.88, -122, x * 6), (.94, -60, -x * 30), (1, 14, -x * 66)]); o, R0 = c.grips[side]; c.grips[side] = (o, np.where(m1[:, :, None], G1, np.where(m2[:, :, None], G2, R0)))
    c.k('Hips', y=[(0, 0), (.10, .03), (.20, 0), (.60, 0), (.70, -.16), (.80, .10), (.94, .10), (1, -.08)], rx=[(.62, 0), (.72, 14), (.84, -16), (.92, -12), (1, 18)]); c.k('Bob', y=[(.72, 0), (.86, .62), (.90, .60), (1, 0)]); c.air([(.73, 0), (.78, 1), (.96, 1), (1, 0)]); c.k('Chest', ry=[(.28, 0), (.32, 12), (.36, -12), (.42, 14), (.46, -14), (.50, 14), (.54, -14), (.58, 0)]); c.k('Neck', rx=[(0, 0), (.08, -16), (.2, 0), (.72, 0), (.84, -26), (.94, 0), (1, 20)]); c.k('Jaw', rx=[(.68, 0), (.76, 44), (.94, 46), (1, 30)]); c.both('Leg', rx=[(.74, 0), (.86, -34), (.98, 0)]); c.both('Shin', rx=[(.74, 0), (.86, 62), (.98, 0)])
    # it was louder than he meant
    b = r['Boom']; b.both('Arm', rx=[(0, -50), (.10, -30), (.6, -20), (1, -10)], rz=[(0, 0), (.10, 74), (.55, 64), (1, 24)]); b.both('Fore', rx=[(0, -70), (.12, -30), (1, -50)]); b.w('Belly', env=[(0, 1), (.4, .6), (1, 0)], y=(.030, 7), rx=(8, 7), z=(.045, 7, .25)); b.k('Belly', sz=[(0, .74), (.06, 1.20), (.14, .90), (.24, 1.06), (.4, 1)]); b.k('Hips', y=[(0, -.08), (.10, -.12), (.3, 0), (1, 0)], rx=[(0, 18), (.12, -14), (.5, -8), (1, 0)]); b.k('Neck', rx=[(0, 20), (.10, -20), (.5, -10), (.66, 8), (1, 0)], ry=[(.55, 0), (.66, 26), (.78, 26), (.88, -18), (1, 0)]); b.k('Jaw', rx=[(0, 30), (.08, 46), (.5, 34), (.62, 4), (1, 0)]); b.both('Ear', rz=[(0, 0), (.08, 46), (.5, 38), (.8, 0)])
    # both sticks out at arm's length, and let go (.30); a nod; the leaf, and he isn't there (.90)
    d = r['Drop']; d.both('Arm', rx=[(0, -10), (.18, -84), (.48, -84), (.62, 0), (1, 0)], rz=[(0, 24), (.18, 10), (.48, 10), (.62, 26), (.72, 30), (1, 30)]); d.both('Fore', rx=[(0, -50), (.18, -8), (.48, -8), (.62, -76), (1, -76)], ry=[(.5, 0), (.62, -50), (1, -50)]); d.both('Hand', rx=[(.24, 0), (.32, 34), (.5, 20), (.6, 0)]); d.k('Hips', rx=[(0, 0), (.18, -6), (.5, -8), (1, -8)], ry=[(.50, 0), (.64, 30), (1, 30)]); d.k('Neck', rx=[(0, 0), (.20, 10), (.34, -14), (.52, -16), (.60, 6), (.66, -14), (1, -14)], ry=[(.56, 0), (.66, -34), (1, -34)]); d.both('Bat', sx=[(.299, 1), (.305, .001), (1, .001)], sy=[(.299, 1), (.305, .001), (1, .001)], sz=[(.299, 1), (.305, .001), (1, .001)]); d.w('Belly', y=(.008, 3)); d.k('Jaw', rx=[(.5, 0), (.62, 16), (.8, 10), (1, 10)])
    return r.after('Play', 'Poof').after('Wait', 'Play').after('Call', 'Play').after('Boom', 'Call', .12).after('Drop', 'Boom')


def turns_(t, ks):
    from psxkit.keys import turns
    f = lambda i: keys([(k[0], k[i]) for k in ks], t); return turns(f(1), f(2), 0 * t)


def stage():
    """x to his right, z ahead. The tower on its cloud, and the ring behind him."""
    s = Sculpt('Stage'); s.crease = 44; rng = np.random.RandomState(4)
    s.paint('oak', 'wood', C(.62, .40, .24)); s.paint('dark', 'wood', C(.36, .20, .16)); s.paint('red', 'cloth', C(.86, .18, .20)); s.paint('white', 'cloth', C(.98, .96, .90)); s.paint('lac', 'glaze', C(.74, .12, .14)); s.paint('skin', 'paper', C(.97, .90, .76)); s.paint('gold', 'metal', C(1, .80, .34)); s.paint('volt', 'glow', C(1, .90, .34), hot=C(1, 1, .9), cool=C(.62, .46, 1)); s.paint('lamp', 'glow', C(1, .74, .36), hot=C(1, .95, .74), cool=C(.96, .36, .16)); s.paint('rope', 'rope', C(.90, .78, .52)); s.paint('cloud', 'plain', C(.62, .60, .78), brush=.10); s.paint('pale', 'plain', C(.86, .84, .96), brush=.08); s.paint('ink', 'cloth', C(.14, .12, .26))
    s.bone('Deck', (0, 0, 0)); [s.box((-1.65 + .30 * i, .56, 0), (.288, .06, 2.60), 'oak', bevel=.010, bone='Deck') for i in range(12)]; [s.box((0, .50, z), (3.62, .09, .10), 'dark', bevel=.01, bone='Deck') for z in (-1.24, 1.24)]; [s.box((x, .50, 0), (.10, .09, 2.56), 'dark', bevel=.01, bone='Deck') for x in (-1.76, 1.76)]; [s.box((x, .24, z), (.13, .52, .13), 'dark', bevel=.012, bone='Deck') for x in (-1.72, 0, 1.72) for z in (-1.2, 1.2)]
    for a, b, k in (((-1.80, 1.31), (1.80, 1.31), 15), ((1.83, 1.28), (1.83, -1.28), 11), ((-1.83, -1.28), (-1.83, 1.28), 11)):       # its skirt, in stripes, and the scallops over it
        for i in range(k):
            p, q = lerp(vec(*a), vec(*b), i / k), lerp(vec(*a), vec(*b), (i + 1) / k); m = 'red' if i % 2 else 'white'; s.sheet(lambda u, v, p=p, q=q, i=i: (lambda c, w: vec(c[0], .52 - .47 * v, c[1]) + (vec(0, 0, 1) if a[1] == b[1] else vec(math.copysign(1, a[0]), 0, 0)) * (.03 * math.sin(math.pi * w) + .045 * v))(lerp(p, q, u), u), 3, 3, .012, m, bone='Deck')
        for i in range(k // 2 + 1):
            p, q = lerp(vec(*a), vec(*b), i / (k // 2 + 1)), lerp(vec(*a), vec(*b), (i + 1) / (k // 2 + 1)); s.sheet(lambda u, v, p=p, q=q: (lambda c: vec(c[0], .585 - (.05 + .13 * math.sin(math.pi * u)) * v, c[1]) + (vec(0, 0, 1) if a[1] == b[1] else vec(math.copysign(1, a[0]), 0, 0)) * .035)(lerp(p, q, u)), 5, 2, .014, 'ink' if i % 2 else 'red', bone='Deck')
    # tall posts at the back with a banner each, short ones in front with a lamp; strings of lanterns between
    P4 = [vec(x, .5, z) for x, z in ((-1.72, -1.16), (1.72, -1.16), (-1.70, 1.14), (1.70, 1.14))]; H4 = (3.05, 3.05, 1.02, 1.02)
    for i, (p, h) in enumerate(zip(P4, H4)):
        s.tube([p, p + [0, h - .5, 0]], [.055, .045], 'lac', n=8, bone='Deck'); s.blob((p[0], h + .03, p[2]), (.075, .06, .075), 'gold', n=9, k=5, bone='Deck'); s.belt((p[0], h - .18, p[2]), .050, .050, .05, .010, 'gold', n=8, bone='Deck')
    for i, x in ((0, -1), (1, 1)):
        n = 'Flag%d' % i; s.bone(n, (x * 1.78, 2.78, -1.16), 'Deck'); s.tube([(x * 1.70, 2.78, -1.16), (x * 2.24, 2.78, -1.16)], .018, 'dark', n=5, bone='Deck'); s.sheet(lambda u, v, x=x: vec(x * lerp(1.80, 2.20, u), 2.77 - 1.75 * v, -1.16 + .04 * math.sin(v * 7 + u)), 2, 9, .012, 'red' if x > 0 else 'ink', bone=n); [s.tube([vec(q[0], q[1], -1.16 + .034 + .04 * math.sin((2.77 - q[1]) / 1.75 * 7 + .5)) for q in Q], [k * .8 for k in R_], 'white', n=4, flat=(1, .4), bone=n) for c in (2.42, 1.98, 1.54) for Q, R_ in swirl(vec(x * 2.0, c, 0), .15, 0.)]
    k = 0
    for a, b, n in ((P4[0] + [0, 2.46, 0], P4[1] + [0, 2.46, 0], 6), (P4[0] + [0, 2.46, 0], P4[2] + [0, .46, 0], 3), (P4[1] + [0, 2.46, 0], P4[3] + [0, .46, 0], 3)):
        sag = .34 if n == 6 else .30; f = lambda u: lerp(a, b, u) + vec(0, -sag * 4 * u * (1 - u), 0); s.tube([f(u) for u in np.linspace(0, 1, 13)], .010, 'rope', n=4, bone='Deck')
        for i in range(n):
            c = f((i + .5) / n); m = 'Lamp%d' % k; s.bone(m, c, 'Deck'); s.tube([c + [0, .01, 0], c + [0, -.06, 0]], .008, 'rope', n=4, bone=m); s.loft([(c + [0, -.33, 0], .055, .055), (c + [0, -.29, 0], .095, .095), (c + [0, -.19, 0], .125, .125), (c + [0, -.09, 0], .095, .095), (c + [0, -.05, 0], .055, .055)], 'lamp' if k % 2 else 'white', n=10, bone=m); [s.belt(c + [0, y, 0], r_, r_, .035, .010, 'ink', n=10, bone=m) for y, r_ in ((-.055, .056), (-.33, .056))]; k += 1
    # the ring of drums, on its two feet
    s.bone('Hoop', (0, .59, -.62), 'Deck'); O = lambda a, r=1.16: vec(math.sin(a) * r, 1.95 + math.cos(a) * r, -.70); s.tube([O(a) for a in np.linspace(math.radians(-152), math.radians(152), 33)], .042, 'lac', n=7, bone='Hoop'); [s.tube([O(math.radians(x * 152)), (x * .60, .76, -.70), (x * .74, .62, -.70)], [.042, .045, .050], 'lac', n=7, bone='Hoop') for x in (1, -1)]; [s.box((x * .74, .625, -.70), (.18, .07, .62), 'dark', bevel=.015, bone='Hoop') for x in (1, -1)]; s.tube([(-.74, .66, -.70), (.74, .66, -.70)], .030, 'dark', n=6, bone='Hoop')
    for i, a in enumerate([x * d for d in RING for x in (1, -1)]):
        c = AT(a) + vec(0, .59, 0); m = 'Drum%d' % i; s.bone(m, c, 'Hoop')
        with s.at(c, (90, 0, 0)):
            s.lathe([(.19, -.17), (.232, -.10), (.243, 0), (.232, .10), (.19, .17)], 'lac', n=14, bone=m); s.lathe([(.186, .168), (.192, .180), (.150, .188), (.001, .190)], 'skin', n=14, cap0=False, bone=m); s.lathe([(.186, -.168), (.192, -.180), (.001, -.186)], 'skin', n=14, cap0=False, bone=m); [s.blob((math.sin(q) * .206, .140, math.cos(q) * .206), .014, 'gold', n=5, k=3, bone=m) for q in np.linspace(0, TAU, 13)[:-1]]
        s.tube([c + [0, 0, -.12], c * [1, 1, 0] + [0, 0, -.70]], .05, 'dark', n=6, bone=m); g = 'Glow%d' % i; s.bone(g, c + [0, 0, .185], m); [s.tube(Q, [k_ * .9 for k_ in R_], 'volt', n=4, flat=(1, .4), bone=g) for Q, R_ in swirl(c + [0, 0, .192], .165, 0.)]
    for i in range(12):                  # what it all came in on
        a = TAU * i / 12 + .1; r_ = 2.05 + .16 * math.sin(i * 2.7); c = vec(math.sin(a) * r_ * 1.08, .12, math.cos(a) * r_ * .90); m = 'Puff%d' % i; s.bone(m, c); [s.blob(c + [rng.uniform(-.34, .34), rng.uniform(-.10, .16), rng.uniform(-.28, .28)], (rng.uniform(.30, .46), rng.uniform(.22, .33), rng.uniform(.30, .42)), 'pale' if j % 3 == 0 else 'cloud', n=9, k=5, bone=m) for j in range(5)]
    return s


def head():
    """What gathers over each of them: a cloud with a drum's mark on its underside. The middle of it is at 0."""
    s = Sculpt('Gathering'); s.crease = 60; rng = np.random.RandomState(12); s.paint('low', 'plain', C(.26, .24, .40), brush=.10); s.paint('mid', 'plain', C(.42, .40, .60), brush=.10); s.paint('top', 'plain', C(.68, .66, .86), brush=.08); s.paint('volt', 'glow', C(1, .90, .34), hot=C(1, 1, .9), cool=C(.62, .46, 1))
    for i in range(11):
        a = TAU * i / 11; s.blob((math.sin(a) * .84, rng.uniform(-.06, .06), math.cos(a) * .78), (rng.uniform(.34, .48), rng.uniform(.22, .30), rng.uniform(.34, .46)), 'low' if i % 3 else 'mid', n=9, k=5)
    [s.blob((rng.uniform(-.5, .5), .24 + .08 * j % .2, rng.uniform(-.45, .45)), (rng.uniform(.36, .52), rng.uniform(.26, .36), rng.uniform(.36, .50)), 'top' if j > 3 else 'mid', n=9, k=5) for j in range(8)]; s.blob((0, 0, 0), (.80, .20, .76), 'low', n=12, k=5)
    for k in range(3):
        a0 = TAU * k / 3; s.tube([(math.cos(a0 + u * 2.3) * .55 * (.4 + .5 * u), -.20 + .02 * u, math.sin(a0 + u * 2.3) * .55 * (.4 + .5 * u)) for u in np.linspace(0, 1, 7)], [.10, .115, .10, .075, .05, .03, .004], 'volt', n=5, flat=(1, .5))
    return s


def zigzag():
    """The way they're drawn on a screen: broad, flat, and turning in corners. It comes down from 4.2 m to nothing at 0."""
    s = Sculpt('Zigzag'); s.paint('volt', 'glow', C(1, .90, .34), hot=C(1, 1, .92), cool=C(1, .62, .20)); s.paint('edge', 'glow', C(.70, .52, 1), hot=C(.96, .90, 1), cool=C(.36, .18, .86)); X_ = [(0, 0), (.34, .62), (-.12, .70), (.36, 1.52), (-.20, 1.62), (.30, 2.50), (-.26, 2.62), (.16, 3.40), (-.10, 4.20)]; w = [.0, .10, .12, .15, .16, .19, .20, .23, .26]
    for m, k, z in (('edge', 1.55, 0.), ('volt', 1., 0.)):
        s.tube([(x, y, z) for x, y in X_], [max(.001, a * k) for a in w], m, n=4, flat=(1, .32 if m == 'volt' else .16), up=(0, 0, 1))
    for i, d in ((2, -1), (4, -1), (5, 1), (6, -1)):
        x, y = X_[i]; s.tube([(x, y, 0), (x + d * .34, y - .16, .06), (x + d * .30, y - .42, .08), (x + d * .66, y - .72, .10)], [.07, .055, .045, .001], 'edge', n=4, flat=(1, .5))
    [s.tube([(0, .04, 0), (math.sin(a) * .42, .13, math.cos(a) * .42), (math.sin(a + .35) * .70, .03, math.cos(a + .35) * .70), (math.sin(a + .1) * 1.12, .08, math.cos(a + .1) * 1.12)], [.09, .065, .045, .001], 'volt' if i % 2 else 'edge', n=4) for i, a in enumerate(np.linspace(0, TAU, 8)[:-1])]; return s


def leaf():
    s = Sculpt('Leaflet'); s.paint('leaf', 'leaf', C(.42, .74, .26), color2=C(.72, .90, .34)); s.sheet(lambda u, v: vec((u - .5) * .20 * math.sin(math.pi * min(1, .08 + v * .92)) ** .7, .035 * math.sin(v * 3) + .02 * abs(u - .5), .14 - .28 * v), 4, 7, .008, 'leaf'); s.tube([(0, 0, .14), (0, .012, .21)], [.009, .005], 'leaf', n=4); return s


def bat():
    s = Sculpt('Stick'); s.paint('oak', 'wood', C(.80, .62, .40)); s.paint('red', 'cloth', C(.86, .18, .20)); s.tube([(0, 0, -.30), (0, 0, 0), (0, 0, .29)], [.020, .024, .026], 'oak', n=7); s.belt((0, 0, -.26), .023, .023, .03, .004, 'red', n=7, tilt=(90, 0, 0)); return s


def make(shelf):
    shelf.put(tanuki(), texels=512, reel=drumming); shelf.put(stage(), texels=512); shelf.put(head(), texels=192, ground=None); shelf.put(zigzag(), texels=96, ground=None); shelf.put(leaf(), texels=48, ground=None); shelf.put(bat(), texels=48, ground=None)


def sounds(desk):
    don = lambda f, d, w: lay((0, thump(d, f, d * .22, 1.6), 1.3), (0, tone(d, (0, f * 2.02), (.1, f * 1.9), (1, f * 1.86)) * fall(d, d * .16), .5), (0, hiss(.03, 300, 3400) * fall(.03, .008), w)); desk.put('Don', room(don(92, .6, .7), .7, .28), .17); desk.put('Tan', room(don(148, .4, .8), .5, .24), .15); desk.put('Great', room(don(56, 1.4, .8), 1.6, .4), .24)
    ka = lay((0, bell(1450, .10, (1, 1.62, 2.3), half=.012), 1), (0, hiss(.02, 1500, 9000) * fall(.02, .005), .6)); desk.put('Ka', lay((0, ka, 1), (.16, ka, .9)), .12); desk.put('Belly', room(lay((0, tone(.34, (0, 210), (.2, 128), (1, 108)) * fall(.34, .09), 1), (0, tone(.34, (0, 420), (.2, 260), (1, 214)) * fall(.34, .05), .35), (0, hiss(.02, 300, 2600) * fall(.02, .006), .7)), .4, .2), .16)
    desk.put('Poof', lay((0, hiss(.42, 500, 5200) * env(.42, (0, 0), (.03, 1), (.42, 0)), 1), (0, thump(.2, 170, .05, 2), .8), (.05, tone(.24, (0, 500), (1, 1100)) * fall(.24, .06), .35)), .13); desk.put('Yoo', room(throat(.95, [(0, 230), (.25, 300), (.7, 330), (1, 520)], 'ee', to='oh', breath=.25, size=.95) * env(.95, (0, 0), (.08, 1), (.80, 1), (.95, 0)), .7, .3), .16)
    clap = lambda q, w: lay((0, hiss(.09, 1000, 12000) * fall(.09, .02), w), (0, thump(1.4, 40, .30, 3.4), 1.6), (.03, moving(q, [(0, 60), (1, 38)], [(0, 4200), (.15, 1100), (1, 240)]) * fall(q, q * .30), 1.5)); desk.put('Clap', room(lay((0, clap(2.0, 1.6), 1), (.16, clap(1.4, .5), .5), (0, don(56, 1.2, .8), 1.)), 2.0, .45), .30)
    tock = lambda f: lay((0, bell(f, .12, (1, 1.55, 2.4), half=.014), 1), (0, thump(.05, 200, .012, 2), .5)); desk.put('Clatter', lay(*[(t, tock(f), v) for t, f, v in ((0, 920, 1), (.05, 1100, .8), (.21, 980, .6), (.27, 1160, .5), (.36, 1010, .4), (.42, 1190, .3), (.47, 1040, .2))]), .12); desk.put('Drift', moving(1.4, [(0, 120), (.5, 320), (1, 100)], [(0, 700), (.5, 1900), (1, 500)]) * env(1.4, (0, 0), (.5, 1), (1.4, 0)), .10); desk.put('Rumble', room(moving(1.6, [(0, 30), (1, 44)], [(0, 180), (1, 420)]) * env(1.6, (0, 0), (1.2, 1), (1.6, .8)), 1., .4), .16)
