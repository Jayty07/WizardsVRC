"""Winter's Wrath. A ring of standing stones on the tundra, at night. You feel it before you see it; then it walks out of the snow with the northern lights
for a mane, and it's as tall as the stones are. It calls the lights down closer. When it stamps they freeze where they hang; and then they fall."""
from psxkit.shop import *

NAME = 'WintersWrath'


def mammoth():
    s = Sculpt('Mammoth'); s.about = True; s.crease = 54; rng = np.random.RandomState(3)
    s.paint('hide', 'fur', C(.34, .40, .56), len=.10); s.paint('wool', 'hair', C(.40, .47, .66), long=.20); s.paint('woolB', 'hair', C(.28, .33, .50), long=.20); s.paint('woolC', 'hair', C(.62, .72, .90), long=.20); s.paint('ivory', 'plain', C(.98, .95, .84), edge=.4); s.paint('skin', 'skin', C(.36, .36, .48)); s.paint('nail', 'plain', C(.80, .80, .84)); s.paint('gold', 'gilt', C(1, .80, .34)); s.paint('rune', 'glow', C(.42, 1, .82), hot=C(.96, 1, 1), cool=C(.14, .62, .78)); s.paint('mouth', 'plain', C(.46, .20, .30)); s.paint('ice', 'gem', C(.70, .94, 1)); s.paint('la', 'glow', C(.30, 1, .66), hot=C(.90, 1, .90), cool=C(.10, .56, .62)); s.paint('lb', 'glow', C(.36, .80, 1), hot=C(.94, 1, 1), cool=C(.18, .32, .92)); s.paint('lc', 'glow', C(.80, .50, 1), hot=C(1, .90, 1), cool=C(.40, .16, .86))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, 1.66, .85)), ('Chest', 'Hips', (0, 1.90, -.20)), ('Neck', 'Chest', (0, 2.20, -.98)), ('Head', 'Neck', (0, 2.36, -1.30)), ('Jaw', 'Head', (0, 2.02, -1.46)), ('Eye', 'Head', (0, 2.38, -1.80))):
        s.bone(n, at, up)
    B = [(0, 1.60, 1.42), (0, 1.64, 1.05), (0, 1.70, .50), (0, 1.86, -.10), (0, 2.06, -.62), (0, 2.18, -1.00), (0, 2.28, -1.34)]; bw = chain([(0, 1.62, 1.2), (0, 1.88, -.20), (0, 2.20, -.98), (0, 2.36, -1.30)], ['Hips', 'Chest', 'Neck', 'Head'], soft=.35); s.tube(bend(B, 14), even([.30, .60, .76, .86, .80, .60, .44]), 'hide', n=15, bone=bw)
    s.blob((0, 2.66, -.55), (.42, .40, .56), 'hide', n=12, k=6, bone='Chest')
    # head: a high dome, and all of it forehead
    s.blob((0, 2.44, -1.50), (.42, .56, .44), 'hide', n=14, k=9, bone='Head'); s.blob((0, 2.86, -1.40), (.30, .30, .30), 'woolB', n=11, k=6, bone='Head'); along(s, [(-1.42, 1.98, .26, .06, .10), (-1.66, 1.94, .20, .05, .10), (-1.86, 1.96, .10, .04, .06)], 'hide', n=10, bone='Jaw'); s.blob((0, 2.02, -1.66), (.17, .04, .20), 'mouth', n=9, k=3, bone='Head')
    for i in range(16):                 # a fringe over its brow, and a topknot
        a = math.radians(-100 + 200 * i / 15); p = vec(math.sin(a) * .28, 2.98 - .05 * abs(math.sin(a)), -1.42 - math.cos(a) * .22); s.spike(p, p + [math.sin(a) * .22, -.34 - .10 * (i % 3), -math.cos(a) * .20], .085, 'wool' if i % 3 else 'woolC', n=5, steps=2, bone='Head', curl=(0, -.04, 0))
    [s.spike((x * .10, 3.02, -1.40), (x * .24, 3.36 - .08 * abs(x), -1.18), .10, 'woolC' if x == 0 else 'wool', n=6, steps=2, bone='Head', curl=(0, .04, .06)) for x in (-1, 0, 1)]
    T = [(0, 2.22, -1.86), (0, 1.86, -2.08), (0, 1.42, -2.14), (0, 1.00, -2.10), (0, .64, -2.12), (0, .40, -2.28)]; N = ['Trunk%d' % i for i in range(5)]; [s.bone(n, T[i], 'Head' if i == 0 else N[i - 1]) for i, n in enumerate(N)]; tw = chain(T, N, soft=.42, root='Head'); s.tube([(0, 2.34, -1.66)] + bend(T, 13), even([.26, .24, .19, .155, .125, .105, .090]), 'hide', n=10, bone=tw); s.bone('Tip', T[-1], N[4])
    for i in range(9):                  # rings on it, of ice
        c = curve([(k / 5, vec(*p)) for k, p in enumerate(T)], .10 + .095 * i); r = curve([(0, .235), (1, .10)], .10 + .095 * i); s.tube([c + [math.sin(a) * r, .0, -math.cos(a) * r] for a in np.linspace(-1.5, 1.5, 7)], .016, 'woolC', n=4, bone=tw)
    s.spike(T[-1], vec(*T[-1]) + [0, .02, -.10], .05, 'skin', n=6, steps=1, bone=N[4])
    eyes(s, (.318, 2.36, -1.725), .046, (.46, 1, .86), lid=.64, bone='Head', out=.80, tilt=6)
    for side, x in SIDES:
        P = [vec(x * .24, 2.02, -1.74), vec(x * .40, 1.52, -2.04), vec(x * .66, 1.18, -2.52), vec(x * .72, 1.24, -3.02), vec(x * .50, 1.62, -3.32), vec(x * .22, 2.02, -3.30)]; s.tube(bend(P, 13), even([.125, .120, .108, .088, .060, .008]), 'ivory', n=9, bone='Head')
        for u, m in ((.16, 'gold'), (.24, 'gold'), (.52, 'rune'), (.70, 'gold')):
            c = curve([(k / 5, p) for k, p in enumerate(P)], u); d = curve([(k / 5, p) for k, p in enumerate(P)], u + .02) - c; d /= np.linalg.norm(d); r = curve([(0, .125), (.4, .114), (.8, .066), (1, .01)], u) + .012; e1 = np.cross(d, [0, 0, 1.]); e1 /= np.linalg.norm(e1); e2 = np.cross(d, e1); s.tube([c + e1 * math.sin(a) * r + e2 * math.cos(a) * r for a in np.linspace(0, TAU, 11)], .022, m, n=5, bone='Head')
        n = 'Ear' + side; e = vec(x * .40, 2.56, -1.34); s.bone(n, e, 'Head'); s.sheet(lambda u, v, e=e, x=x: e + vec(x * (.02 + .30 * v), .13 * (1 - u * 2) * (1 - .3 * v) - .20 * v * u, .02 + .16 * v + .05 * math.sin(u * 3)), 4, 5, .05, 'hide', bone=n); [s.spike(e + [x * .24, .04 - .13 * k, .12], e + [x * .36, -.18 - .12 * k, .18], .06, 'wool', n=5, steps=2, bone=n) for k in range(3)]
        for nm, H, K, A, R, up in (('F', (x * .50, 1.62, -.50), (x * .54, .92, -.62), (x * .54, .20, -.52), (.36, .27, .235), 'Chest'), ('B', (x * .46, 1.50, 1.02), (x * .50, .86, .92), (x * .50, .20, 1.12), (.38, .26, .23), 'Hips')):
            G = ['Leg' + nm + side, 'Shin' + nm + side, 'Foot' + nm + side]; [s.bone(g, p, u) for g, p, u in zip(G, (H, K, A), (up, G[0], G[1]))]; s.tube(bend([H, K, A], 6), even(list(R) + [.235]), 'hide', n=11, bone=chain([H, K, A], G, soft=.25)); s.loft([((A[0], 0, A[2] - .03), .275, .29), ((A[0], .14, A[2] - .03), .27, .28), ((A[0], .26, A[2]), .225, .225)], 'hide', n=11, bone=G[2]); [s.blob((A[0] + math.sin(q) * .25, .07, A[2] - .03 - math.cos(q) * .265), (.062, .062, .036), 'nail', n=7, k=4, rot=(0, -math.degrees(q), 0), bone=G[2]) for q in (-.8, -.27, .27, .8)]
            for k in range(8):          # feathers on its shins
                q = TAU * k / 8; c = lerp(vec(*K), vec(*A), .35 + .14 * (k % 2)); s.spike(c + [math.sin(q) * .22, 0, math.cos(q) * .22], c + [math.sin(q) * .33, -.46, math.cos(q) * .33], .10, 'woolB' if k % 2 else 'wool', n=5, steps=2, bone=G[1])
        # wool, in three curtains down its side, the last nearly to the ground
        for j, (y, L, m, r) in enumerate(((2.30, .72, 'wool', .115), (1.86, .74, 'woolB', .125), (1.46, .72, 'wool', .125))):
            for k in range(9 + j % 2):
                z = 1.36 - .245 * k + .08 * (j % 2); b = curve([(-1.0, .60), (-.62, .82), (-.10, .87), (.50, .77), (1.05, .62), (1.42, .34)], z); cy = curve([(-1.0, 2.18), (-.62, 2.06), (-.10, 1.86), (.50, 1.70), (1.05, 1.64), (1.42, 1.60)], z); q = float(np.clip((y + .10 * (z < 0) - cy) / b, -.95, .95)); p = vec(x * b * math.sqrt(1 - q * q) * .97, cy + q * b, z); s.spike(p, p + [x * (.16 - .05 * j), -L * (1 + .16 * math.sin(k * 2.2)), .10], r, 'woolC' if (k + j) % 5 == 0 else m, n=5, steps=3, bone=bw(p)[0][0], curl=(x * .06, 0, .04))
        P = [vec(x * .84, 2.10, -.42) + vec(0, math.sin(a) * r, math.cos(a) * r) + vec(x * (.055 - .10 * r), 0, 0) for a, r in ((q * .62, .045 + .020 * q) for q in range(15))]; s.tube(P, [.012] + [.026] * 13 + [.006], 'rune', n=4, bone='Chest')          # a mark on its shoulder that somebody made
    for k in range(9):                  # a beard of it under the chest, and under the chin
        x = (k - 4) * .13; s.spike((x, 1.46 + .10 * abs(k - 4) / 4, -.86), (x * 1.1, .78 + .14 * abs(k - 4) / 4, -.92), .125, 'woolC' if k % 3 == 1 else 'wool', n=5, steps=3, bone='Chest', curl=(0, 0, -.05))
    [s.spike((x, 1.95, -1.52), (x * 1.2, 1.56 + abs(x) * .6, -1.60), .085, 'woolB', n=5, steps=2, bone='Jaw') for x in (-.16, -.05, .06, .17)]
    [s.spike((.0 + .10 * math.sin(k * 2.1), 3.02 - .055 * k - .012 * k * k, -.78 + .20 * k), (.20 * math.sin(k * 2.1), 3.22 - .06 * k - .012 * k * k, -.42 + .20 * k), .13, 'woolC' if k % 2 else 'wool', n=5, steps=2, bone='Chest' if k < 5 else 'Hips') for k in range(10)]
    s.bone('TailA', (0, 1.92, 1.46), 'Hips'); s.bone('TailB', (0, 1.52, 1.62), 'TailA'); s.tube([(0, 1.94, 1.38), (0, 1.74, 1.58), (0, 1.46, 1.62)], [.08, .055, .040], 'hide', n=7, bone=chain([(0, 1.92, 1.46), (0, 1.52, 1.62)], ['TailA', 'TailB'], soft=.3)); s.spike((0, 1.50, 1.62), (0, 1.08, 1.66), .085, 'wool', n=6, steps=3, bone='TailB')
    # the lights: five ribbons of them off the crest of its neck, going back over it
    for i in range(5):
        f = i - 2; m = ('la', 'lb', 'lc')[(i * 2) % 3]; A_ = [vec(f * .10, 2.94 + .04 * (2 - abs(f)), -.86), vec(f * .30, 3.44 - .06 * abs(f), -.40), vec(f * .46, 3.62 - .10 * abs(f), .26), vec(f * .56, 3.40 - .06 * abs(f), .94), vec(f * .60, 3.16, 1.62)]; J = ['Mane%d%s' % (i, q) for q in 'abc']; [s.bone(n, A_[k], 'Chest' if k == 0 else J[k - 1]) for k, n in enumerate(J)]; s.tube(bend(A_, 11), even([.04, .16, .20, .15, .01]), m, n=6, flat=(.20, 1), bone=chain(A_, J + [J[2]], soft=.4, root='Chest'))
    return s


def moving_(s):
    legs = dict(('%s%s' % (a, b), ('Leg%s%s' % (a, b), 'Shin%s%s' % (a, b), 'Foot%s%s' % (a, b))) for a in 'FB' for b in 'LR'); T = ['Trunk%d' % i for i in range(5)]
    r = Reel(s, dict(Walk=1.2, Call=5.0, Wait=3.0, Stamp=3.2, Turn=2.8), loops=('Walk', 'Wait'), legs=legs, springs=[(['TailA', 'TailB'], (.10, .20, .002))] + [(['Mane%d%s' % (i, q) for q in 'abc'], (.06, .13, .0004)) for i in range(5)])
    trunk = lambda c, kv, f=(.6, .8, 1., 1., .9): [c.k(j, rx=[(t, v * f[i]) for t, v in kv]) for i, j in enumerate(T)]; sway = lambda c, n, amp=1., e=None: [(c.w(j, e, ry=(9 * amp, n, .07 * i)), c.w(j, e, rx=(6 * amp, n, .3 + .07 * i))) for i, j in enumerate(T)]

    def pace(c, n, stride, a=0., b=1.):         # four beats: hind, fore, on one side, then the other
        for g, ph in (('BL', 0), ('FL', .25), ('BR', .5), ('FR', .75)):
            K, P = [], []
            for i in range(24 * n + 1):
                u = (i / 24 + ph) % 1.; t = a + (b - a) * i / (24 * n)
                if u < .62:
                    K.append((t, (0, 0, stride * (.31 - u)))); P.append((t, 0))
                else:
                    v = (u - .62) / .38; K.append((t, (0, .30 * math.sin(math.pi * v), stride * (-.31 + .62 * (.5 - .5 * math.cos(math.pi * v)))))); P.append((t, 24 * math.sin(math.tau * v)))
            c.foot(g, K, P)
    w = r['Walk']; pace(w, 1, 1.9); w.w('Hips', y=(.035, 2, .1, -.05), rz=(3, 1, .1), ry=(4, 1, .35)); w.w('Chest', rz=(4, 1, .6), ry=(4, 1, .85)); w.w('Neck', rx=(5, 2, .2, 8)); w.w('Head', rx=(4, 2, .4, 4)); sway(w, 1, 1.4); w.wboth('Ear', ry=(12, 2))
    # ---- it stops; paws (.12); feels the ground with its trunk; goes up on its hind legs (.38) and tells the sky (.40 to .62); comes down, and the stones jump (.70); shakes itself; its trunk goes up again, listening
    c = r['Call']; c.foot('FR', [(.03, (0, 0, 0)), (.07, (0, .34, .12)), (.11, (0, .02, .20)), (.16, (0, .02, -.24)), (.20, (0, 0, 0))]); c.k('Neck', rx=[(0, 0), (.08, 16), (.18, 14), (.27, 22), (.38, -14), (.62, -12), (.70, 20), (.80, 4), (1, 0)]); c.k('Head', rx=[(0, 0), (.08, 10), (.18, 12), (.27, 12), (.38, -22), (.62, -20), (.70, 12), (.80, 0)]); trunk(c, [(0, 0), (.10, 12), (.18, 14), (.27, 26), (.36, -52), (.42, -58), (.60, -54), (.70, 16), (.80, 0), (.90, -34), (1, 0)])
    c.k('Hips', rx=[(.26, 0), (.30, 5), (.40, -34), (.60, -32), (.70, 7), (.76, 0)], y=[(.26, 0), (.30, -.10), (.40, -.02), (.60, -.02), (.70, -.20), (.78, 0)], z=[(.28, 0), (.40, -.34), (.60, -.32), (.70, .02), (.8, 0)]); [c.foot(g, [(.31, (0, 0, 0)), (.40, (0, 1.10 + .24 * k, .30 + .18 * k)), (.48, (0, 1.30 - .20 * k, .42)), (.56, (0, 1.12 + .22 * k, .34)), (.62, (0, 1.1, .30)), (.70, (0, 0, 0))], [(.31, 0), (.40, 44), (.60, 40), (.70, 0)]) for k, g in enumerate(('FL', 'FR'))]
    c.k('Jaw', rx=[(.34, 0), (.40, 30), (.60, 26), (.66, 0), (.86, 0), (.90, 12), (.96, 0)]); c.during(.40, .62).w('Trunk2', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], rx=(6, 8)); c.both('Ear', ry=[(.3, 0), (.38, -46), (.62, -40), (.70, 26), (.8, 0)]); c.during(.72, .88).w('Neck', env=[(0, 0), (.2, 1), (.8, 1), (1, 0)], rz=(9, 4)); c.during(.72, .88).w('Chest', env=[(0, 0), (.2, 1), (.8, 1), (1, 0)], ry=(4, 4, .3), rz=(3, 4, .1))
    i = r['Wait']; i.k('Chest', s=[(0, 1), (.5, 1.02), (1, 1)]); sway(i, 1); i.w('Neck', ry=(6, 1), rx=(3, 2)); i.wboth('Ear', ry=(16, 2)); i.k('Hips', y=[(0, 0), (.5, -.03), (1, 0)])
    # ---- trunk up (.14), and the lights come down to it; a foot up, held (.30 to .52); and down with the whole of it (.58). It holds there with its head low while they fall
    t = r['Stamp']; trunk(t, [(0, 0), (.14, -56), (.44, -62), (.58, 20), (.90, 10), (1, 0)]); t.k('Neck', rx=[(0, 0), (.14, -14), (.50, -18), (.585, 26), (.90, 20), (1, 0)]); t.k('Head', rx=[(0, 0), (.14, -16), (.50, -18), (.585, 14), (.90, 10), (1, 0)]); t.k('Hips', rx=[(.10, 0), (.30, -16), (.52, -19), (.585, 9), (.72, 3), (.95, 0)], y=[(.10, 0), (.30, .0), (.52, .02), (.585, -.24), (.72, -.12), (.95, 0)], z=[(.10, 0), (.40, -.30), (.52, -.32), (.585, .10), (.8, 0)]); [t.foot(g, [(.14, (0, 0, 0)), (.30, (0, .74 + .24 * k, .20)), (.52, (0, .90 + .20 * k, .26)), (.585, (0, 0, .12)), (.90, (0, 0, .12)), (1, (0, 0, 0))], [(.14, 0), (.30, 34), (.52, 36), (.585, 0)]) for k, g in enumerate(('FL', 'FR'))]
    t.k('Jaw', rx=[(.10, 0), (.18, 22), (.46, 18), (.58, 0)]); t.both('Ear', ry=[(.1, 0), (.24, -44), (.54, -40), (.60, 34), (.8, 0)]); t.during(.60, .90).w('Hips', env=[(0, 1), (1, 0)], y=(.03, 7))
    # ---- it goes the way it came
    q = r['Turn']; pace(q, 2, 1.5, .0, 1.); q.w('Hips', y=(.035, 4, .1, -.05), rz=(3, 2, .1)); q.k('Chest', ry=[(0, 0), (.2, 14), (.6, 10), (1, 0)]); q.k('Neck', ry=[(0, 0), (.14, 24), (.5, 14), (1, 0)], rx=8); q.w('Head', rx=(4, 4, .4, 4)); trunk(q, [(0, 0), (.06, -20), (.16, -46), (.26, -40), (.40, 0), (1, 0)]); q.k('Jaw', rx=[(.10, 0), (.16, 20), (.24, 0)])
    return r.after('Call', 'Walk', .3).into('Call', 'Wait').like('Stamp', 'Wait').after('Turn', 'Stamp')


def tundra():
    s = Sculpt('Tundra'); s.crease = 44; rng = np.random.RandomState(17)
    s.paint('snow', 'plain', C(.86, .92, 1), brush=.12, edge=.2); s.paint('drift', 'plain', C(.74, .84, .98), brush=.12, edge=.2); s.paint('grass', 'plain', C(.52, .54, .48)); s.paint('stone', 'stone', C(.40, .44, .56), crack=3.); s.paint('stoneB', 'stone', C(.32, .36, .48), crack=3.); s.paint('lichen', 'plain', C(.62, .70, .52), brush=.2); s.paint('rune', 'glow', C(.42, 1, .82), hot=C(.96, 1, 1), cool=C(.14, .62, .78)); s.paint('bone', 'plain', C(.92, .90, .80))
    s.bone('Land', (0, 0, 0)); n = 34; o = [1 + .06 * math.sin(3 * a + 2) + .04 * math.sin(8 * a) for a in np.linspace(0, TAU, n + 1)[:-1]]; ring = lambda R, y: [(math.sin(a) * R * k, y, -.2 + math.cos(a) * R * .96 * k) for a, k in zip(np.linspace(0, TAU, n + 1)[:-1], o)]; s.rings([ring(3.5, -.02), ring(3.2, .045), ring(2.4, .07), ring(.02, .075)], 'snow', cap0=False, bone='Land')
    for i in range(18):
        a, r = rng.uniform(0, TAU), rng.uniform(1.5, 3.1); s.blob((math.sin(a) * r, .05, -.2 + math.cos(a) * r), (.42, .075, .24), 'drift', n=8, k=4, rot=(0, math.degrees(a) + 80, 0), bone='Land')
    for i in range(16):                 # dead grass coming through
        a, r = rng.uniform(0, TAU), rng.uniform(1.2, 3.0); c = vec(math.sin(a) * r, .05, -.2 + math.cos(a) * r); [s.slab([(-.012, 0), (.012, 0), (.004, .24 + .10 * rng.rand())], .006, 'grass', c=c + [rng.uniform(-.06, .06), 0, rng.uniform(-.06, .06)], rot=(rng.uniform(-26, 26), rng.uniform(0, 180), rng.uniform(-26, 26)), bone='Land') for k in range(5)]
    c = vec(2.35, .08, 1.35); s.tube([c + [-.50, .05, .0], c + [0, .10, .05], c + [.40, .34, .02], c + [.55, .62, -.05]], [.02, .06, .05, .008], 'bone', n=6, bone='Land'); [s.tube([c + [-.34 + .17 * k, .0, -.32], c + [-.36 + .17 * k, .34, -.24], c + [-.34 + .17 * k, .40, .0]], [.016, .024, .010], 'bone', n=5, bone='Land') for k in range(4)]          # (somebody who came before)
    for i, (a, h) in enumerate(((50, 1.6), (84, 2.4), (116, 2.2), (150, 2.9), (210, 2.7), (244, 2.3), (276, 2.5), (310, 1.7))):          # the stones: eight, leaning in a little, each with its mark
        R = 3.05; p = vec(math.sin(math.radians(a)) * R, .02, -.2 + math.cos(math.radians(a)) * R); n_ = 'Stone%d' % i; s.bone(n_, p); w, d = rng.uniform(.34, .44), rng.uniform(.20, .27); inn = -vec(math.sin(math.radians(a)), 0, math.cos(math.radians(a))); g = np.cross([0, 1, 0], inn); lean = inn * .10 * h; Q = lambda x, y, z: p + g * x + vec(0, y, 0) + inn * z + lean * max(0, y / h) ** 1.4
        L = []
        for k, (v, f) in enumerate(((-.12, 1.10), (.25, 1.05), (.60, .96), (.85, .80), (1.0, .46))):
            L.append([Q(w * f * math.copysign(abs(math.cos(q)) ** .55, math.cos(q)) + .05 * math.sin(k * 2 + i), v * h, d * f * math.copysign(abs(math.sin(q)) ** .55, math.sin(q))) for q in np.linspace(0, TAU, 9)[:-1]])
        s.rings(L, 'stone' if i % 2 else 'stoneB', cap0=False, bone=n_); s.blob(p + [0, .02, 0], (w * 1.5, .17, d * 2.2), 'snow', n=9, k=4, rot=(0, a, 0), bone=n_); s.blob(Q(0, h * 1.0, 0), (w * .50, .07, d * .55), 'snow', n=8, k=3, rot=(0, a, 0), bone=n_); s.blob(Q(-w * .75, h * .5, d * .55), (.10, .20, .06), 'lichen', n=7, k=4, rot=(0, a, 0), bone=n_)
        m = 'Mark%d' % i; f0 = lambda x, y: Q(x, y, d * (1.02 if y < h * .62 else .93)) + inn * .012; y0 = h * .60; s.bone(m, f0(0, y0), n_)
        shape = (([(math.sin(q * .7) * (.03 + .017 * q), math.cos(q * .7) * (.03 + .017 * q)) for q in range(13)],), ([(-.16, -.2), (0, .2), (.16, -.2)], [(-.08, 0), (.08, 0)]), ([(0, -.24), (0, .24)], [(-.15, .08), (0, .24), (.15, .08)]), ([(-.15, -.18), (.15, .18)], [(-.15, .18), (.15, -.18)]))[i % 4]
        [s.tube([f0(x, y0 + y) for x, y in q], .022, 'rune', n=4, bone=m) for q in shape]
    return s


def lights():
    """The aurora. Three curtains of it, hung one behind the other, each in eight folds that the film can shake."""
    s = Sculpt('Lights'); s.about = False; rng = np.random.RandomState(44)
    s.paint('la', 'glow', C(.24, .96, .62), hot=C(.86, 1, .86), cool=C(.06, .44, .56)); s.paint('lb', 'glow', C(.30, .74, 1), hot=C(.90, 1, 1), cool=C(.14, .24, .84)); s.paint('lc', 'glow', C(.76, .44, 1), hot=C(1, .86, 1), cool=C(.32, .10, .74))
    for c, (y, z, W, m) in enumerate(((5.0, -2.2, 6.2, 'la'), (5.8, -3.6, 7.6, 'lb'), (6.4, -5.0, 8.6, 'lc'))):
        P = lambda u, c=c, y=y, z=z, W=W: vec((u - .5) * W, y + .35 * math.sin(u * 5 + c), z + .55 * math.sin(u * 7.5 + c * 1.9))
        for f in range(8):
            u0 = f / 8; p = P(u0 + .0625); n = 'Fold%d' % (c * 8 + f); s.bone(n, p)
            for k in range(5):          # streaks: bright at the foot, gone at the top
                u = u0 + (k + .5) / 40; q = P(u); h = 1.5 + .8 * math.sin(u * 13 + c) + .5 * rng.rand(); s.tube([q + [0, -.10, 0], q + [0, .10, 0], q + [.02, h * .45, 0], q + [.05, h, 0]], [.02, .115, .075, .004], m if (k + f) % 4 else ('la', 'lb', 'lc')[(c + 1) % 3], n=4, flat=(1, .35), bone=n)
    return s


def fang():
    """A piece of the sky, when it's frozen: twice a man's height, point down."""
    s = Sculpt('Fang'); s.crease = 34; s.paint('ice', 'gem', C(.60, .92, 1)); s.paint('green', 'gem', C(.46, .98, .78)); s.paint('violet', 'gem', C(.74, .60, 1)); s.paint('lb', 'glow', C(.50, .94, 1), hot=C(1, 1, 1), cool=C(.24, .56, 1)); s.tube([(0, 0, 0), (.02, .70, 0), (-.02, 1.9, .02), (0, 2.7, 0), (.04, 3.1, 0)], [.004, .15, .30, .26, .05], 'ice', n=6)
    for i, a in enumerate(np.linspace(0, TAU, 7)[:-1]):
        o = vec(math.sin(a), 0, math.cos(a)); h = (.9, 1.3, 1.1, 1.5, 1.0, 1.4)[i]; s.tube([o * .22 + [0, 2.6 - h, 0], o * .26 + [0, 2.6 - h * .55, 0], o * .22 + [0, 2.75, 0]], [.004, .105, .06], 'green' if i % 2 else 'violet', n=5)
    [s.tube([(math.sin(a) * r, y, math.cos(a) * r) for a in np.linspace(q, q + 2.4, 6)], [.004, .022, .028, .028, .022, .004], 'lb', n=4) for y, r, q in ((1.2, .235, 0), (1.75, .305, 2), (2.3, .31, 4))]; return s


def peak():
    """What it leaves standing: a mountain, on a small scale, with whoever it was halfway up."""
    s = Sculpt('Peak'); s.crease = 34; rng = np.random.RandomState(29); s.paint('ice', 'gem', C(.58, .88, 1)); s.paint('iceB', 'gem', C(.32, .62, .98)); s.paint('green', 'gem', C(.46, .98, .78)); s.paint('snow', 'plain', C(.95, .98, 1), brush=.1)
    for i in range(22):
        ring_ = 0 if i < 8 else 1; n = 8 if ring_ == 0 else 14; a = TAU * (i if i < 8 else i - 8) / n + .2 * ring_; R = .62 + .52 * ring_; h = (1.9 if ring_ == 0 else .95) * (.72 + .5 * rng.rand()); o = vec(math.sin(a), 0, math.cos(a)); s.spike(o * R + [0, -.05, 0], o * (R - (.16 if ring_ == 0 else -.22)) + [0, h, 0], .30 - .06 * ring_, ('ice', 'iceB', 'ice', 'green')[i % 4], n=5, steps=2)
    [s.blob((math.sin(a) * 1.22, .0, math.cos(a) * 1.22), (.44, .16, .40), 'snow', n=8, k=4) for a in np.linspace(0, TAU, 10)[:-1]]; return s


def make(shelf):
    shelf.put(mammoth(), tall=3.45, texels=512, reel=moving_); shelf.put(tundra(), texels=512); shelf.put(lights(), texels=128, ground=None); shelf.put(fang(), texels=96, ground=None); shelf.put(peak(), texels=160)


def sounds(desk):
    crack = lambda f, b=9000: lay((0, hiss(.10, 700, b) * fall(.10, .022), 1), (.004, thump(.3, f, .05, 2), .9), (.02, bell(1250, .4, (1, 1.61, 2.7), half=.05), .35))
    desk.put('Tread', room(lay((0, thump(.9, 38, .18, 3.2), 1.4), (.01, hiss(.3, 80, 900) * fall(.3, .07), .9), (.04, hiss(.3, 1200, 5000) * fall(.3, .07), .25)), .9, .3), .19); w = lambda d: (moving(d, [(0, 200), (.5, 420), (1, 220)], [(0, 1100), (.5, 2600), (1, 1300)]) + .35 * sum(tone(d, (0, f), (.5, f * 1.18), (1, f * .96), shake=.03) for f in (290, 440)) * .4) * env(d, (0, 0), (d * .3, 1), (d * .7, .9), (d, 0)); desk.put('Wind', w(3.4), .12)
    desk.put('Lights', room(lay(*[(.16 * i, tone(2.6, f, shake=.004) * env(2.6, (0, 0), (.7, .5), (2.6, 0)), .5) for i, f in enumerate((196, 294, 392, 494, 587, 740))], (.3, bell(1175, 2.2, (1, 1.5, 2.01), half=.5), .25), (.9, bell(1480, 2.0, (1, 1.5, 2.01), half=.5), .2)), 2.0, .5), .13)
    trumpet = lambda d, a, b, c_: lay((0, sum(tone(d, (0, a * k), (.12, b * k), (.7, b * k * 1.06), (1, c_ * k), shake=.018) / k ** .8 for k in (1, 2, 3, 4, 5)) * env(d, (0, 0), (.06, 1), (d * .8, .9), (d, 0)), 1), (0, throat(d, [(0, a * .5), (.12, b * .5), (1, c_ * .5)], 'ah', to='oh', breath=.5, size=1.9) * env(d, (0, 0), (.06, 1), (d, 0)), .9), (0, moving(d, [(0, 500), (1, 300)], [(0, 4200), (1, 2400)]) * env(d, (0, 0), (.05, .8), (d, 0)), .5)); desk.put('Trumpet', room(trumpet(1.25, 190, 330, 220), 2.0, .5), .24); desk.put('Snort', lay((0, moving(.5, [(0, 200), (1, 90)], [(0, 1800), (1, 500)]) * env(.5, (0, 0), (.05, 1), (.5, 0)), 1), (0, tone(.5, (0, 82), (1, 60), shake=.08) * env(.5, (0, 0), (.05, .6), (.5, 0)), .7)), .14)
    desk.put('Quake', room(lay((0, thump(1.6, 32, .36, 3.4), 1.7), (0, hiss(1.2, 50, 2200) * fall(1.2, .22), 1), (.06, crack(52), .8), (.20, thump(.5, 60, .1, 2), .5), (.3, thump(.5, 54, .1, 2), .4)), 1.6, .4), .25); desk.put('Freeze', room(lay(*[(.05 * i, lay((0, bell(700 + 190 * i, .9, (1, 1.61, 2.7), half=.14), .6), (0, crack(130 + 14 * i), .5)), .55) for i in range(8)]), 1.4, .4), .18)
    desk.put('Falls', (tone(.7, (0, 1700), (1, 420)) + .3 * tone(.7, (0, 3400), (1, 840)) + .5 * moving(.7, [(0, 1500), (1, 500)], [(0, 7000), (1, 2600)])) * env(.7, (0, 0), (.3, .7), (.66, 1), (.7, 0)), .09); desk.put('Strike', room(lay((0, crack(46, 11000), 1.4), (0, thump(1.0, 42, .20, 3), 1.2), (.04, crack(70), .9), (.09, crack(92), .6), *[(.12 + .06 * i, bell(1200 + 300 * ((i * 3) % 5), .4, (1, 1.61, 2.7), half=.06), .3) for i in range(8)]), 1.4, .35), .24)
