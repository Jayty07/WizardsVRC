"""Winter's Bastion. A hill in the snow with a village on it no higher than your knee, and over the village a castle. The lights come on in it one after
another; the last two are its eyes. Its gate is its mouth, its curtain walls are its arms, and it's had enough of being besieged."""
from psxkit.shop import *

NAME = 'WintersBastion'


def castle():
    s = Sculpt('Castle'); s.about = True; s.crease = 38; rng = np.random.RandomState(2)
    s.paint('stone', 'masonry', C(.62, .70, .84), size=(.20, .095)); s.paint('stoneB', 'masonry', C(.50, .58, .74), size=(.17, .085)); s.paint('dress', 'stone', C(.80, .87, .96)); s.paint('roof', 'tiles', C(.17, .32, .62)); s.paint('snow', 'plain', C(.96, .98, 1), brush=.1, edge=.3); s.paint('oak', 'wood', C(.34, .22, .18)); s.paint('iron', 'metal', C(.26, .29, .38)); s.paint('gold', 'gilt', C(1, .82, .36)); s.paint('dark', 'plain', C(.05, .06, .13), brush=.2); s.paint('lit', 'glow', C(1, .74, .30), hot=C(1, .98, .74), cool=C(1, .44, .12)); s.paint('eye', 'glow', C(.55, .92, 1), hot=C(1, 1, 1), cool=C(.24, .62, 1)); s.paint('chill', 'gem', C(.56, .90, 1)); s.paint('banner', 'cloth', C(.80, .16, .22)); s.paint('ice', 'gem', C(.72, .95, 1))
    s.bone('Bob', (0, 0, 0)); s.bone('Keep', (0, .62, 0), 'Bob'); K = 'Keep'; W, D = .86, .66
    box = lambda c, d, m, **k: s.box(c, d, m, **k)
    s.loft([((0, .52, 0), W * 1.10, D * 1.12), ((0, .66, 0), W * 1.08, D * 1.10), ((0, .95, 0), W, D), ((0, 2.30, 0), W * .93, D * .93), ((0, 2.38, 0), W * 1.06, D * 1.08), ((0, 2.58, 0), W * 1.06, D * 1.08)], 'stone', n=8, power=7, bone=K); s.loft([((0, 2.575, 0), W * 1.0, D * 1.0), ((0, 2.60, 0), W * .98, D * .98)], 'snow', n=8, power=7, bone=K)
    for i in range(7):                  # corbels under the parapet, and merlons on it with snow on them
        x = -W + .14 + i * (2 * W - .28) / 6
        for z in (-1, 1):
            box((x, 2.32, z * D * 1.00), (.075, .13, .12), 'dress', bone=K); (i % 2 == 0) and (box((x, 2.67, z * D * 1.02), (.20, .20, .12), 'stone', bone=K), s.blob((x, 2.775, z * D * 1.02), (.115, .042, .075), 'snow', n=7, k=3, bone=K))
    for z in (-.40, 0, .40):
        for x in (-1, 1):
            box((x * W * 1.01, 2.67, z), (.12, .20, .20), 'stone', bone=K); s.blob((x * W * 1.01, 2.775, z), (.075, .042, .115), 'snow', n=7, k=3, bone=K)

    def turret(c, r, h, cone, bone, m='stoneB', roof=True):
        c = vec(*c); s.loft([(c, r, r), (c + [0, h * .78, 0], r * .94, r * .94), (c + [0, h * .84, 0], r * 1.18, r * 1.18), (c + [0, h, 0], r * 1.18, r * 1.18)], m, n=10, bone=bone)
        if roof:
            e = c + [0, h, 0]; s.loft([(e + [0, -.02, 0], r * 1.42, r * 1.42), (e + [0, cone * .34, 0], r * .84, r * .84), (e + [0, cone, 0], .008, .008)], 'roof', n=10, bone=bone); s.blob(e + [r * .25, cone * .30, r * .20], (r * .80, cone * .17, r * .78), 'snow', n=9, k=4, bone=bone); s.tube([e + [0, cone * .92, 0], e + [0, cone + .16, 0]], .012, 'gold', n=5, bone=bone); s.blob(e + [0, cone + .16, 0], .026, 'gold', n=6, k=4, bone=bone); [s.spike(e + [math.sin(a) * r * 1.36, -.02, math.cos(a) * r * 1.36], e + [math.sin(a) * r * 1.36, -.12 - .09 * (k % 2), math.cos(a) * r * 1.36], .016, 'ice', n=4, steps=1, bone=bone) for k, a in enumerate(np.linspace(0, TAU, 8)[:-1])]
    for x in (-1, 1):                   # pepper-pots at the two front corners, hung out over nothing on a corbel
        s.loft([((x * W * .98, 1.92, -D * .96), .03, .03), ((x * W * .98, 2.12, -D * .96), .20, .20), ((x * W * .98, 2.16, -D * .96), .20, .20)], 'dress', n=10, bone=K); turret((x * W * .98, 2.15, -D * .96), .185, .56, .52, K)
    # the belfry, with the bell in it, and the beacon on top of all
    turret((0, 2.56, .10), .34, .22, 0, K, 'stone', roof=False); [box((math.sin(a) * .29, 2.98, .10 + math.cos(a) * .29), (.085, .44, .085), 'dress', rot=(0, math.degrees(a), 0), bone=K) for a in np.linspace(0, TAU, 7)[:-1]]; s.loft([((0, 3.18, .10), .39, .39), ((0, 3.25, .10), .39, .39)], 'dress', n=10, bone=K); s.loft([((0, 3.24, .10), .46, .46), ((0, 3.44, .10), .26, .26), ((0, 3.56, .10), .15, .15), ((0, 3.60, .10), .15, .15)], 'roof', n=10, bone=K); s.blob((.10, 3.40, .16), (.25, .085, .24), 'snow', n=9, k=4, bone=K)
    s.bone('Bell', (0, 3.18, .10), K); s.tube([(0, 3.20, .10), (0, 3.08, .10)], .014, 'iron', n=5, bone='Bell'); s.loft([((0, 3.10, .10), .03, .03), ((0, 3.07, .10), .085, .085), ((0, 2.92, .10), .115, .115), ((0, 2.84, .10), .165, .165), ((0, 2.85, .10), .13, .13), ((0, 3.00, .10), .05, .05)], 'gold', n=11, bone='Bell'); s.tube([(0, 2.98, .10), (0, 2.82, .10)], [.010, .030], 'iron', n=6, bone='Bell')
    s.bone('Beacon', (0, 3.78, .10), K); s.gem((0, 3.78, .10), .115, .42, 'chill', n=6, bone='Beacon'); [s.tube([(math.sin(a) * .13, 3.58, .10 + math.cos(a) * .13), (math.sin(a) * .17, 3.72, .10 + math.cos(a) * .17), (math.sin(a) * .125, 3.86, .10 + math.cos(a) * .125)], [.016, .014, .010], 'gold', n=4, bone=K) for a in np.linspace(0, TAU, 5)[:-1]]
    for i, (x, z, h) in enumerate(((-.62, .45, 3.42), (.62, .45, 3.55))):        # flags at the back
        p = vec(x, 2.58, z); s.tube([p, (x, h, z)], [.018, .012], 'oak', n=5, bone=K); m = 'Flag%d' % i; s.bone(m, (x, h - .14, z), K); s.sheet(lambda u, v, x=x, z=z, h=h: vec(x + .012 + .46 * u, h - .02 - .24 * v + (.10 * (v - .5)) * u * -1, z + .035 * math.sin(u * 6)), 6, 2, .012, 'banner', bone=m)
    # its face. A gate for a mouth: a hole with an arch to it, an iron grille that's its top teeth, a drawbridge that's its bottom lip
    f = -D * 1.0; gw, gh = .33, .80; arch_ = [(-gw, 0), (-gw, gh * .62), (-gw * .80, gh * .84), (0, gh), (gw * .80, gh * .84), (gw, gh * .62), (gw, 0)]; s.slab([(x, y) for x, y in arch_], .10, 'dark', c=(0, .74, f - .035), rot=(0, 180, 0), bone=K); s.bone('Throat', (0, 1.05, f + .05), K)
    for i in range(9):                  # the stones round it
        a = math.radians(-100 + 25 * i); r = .43; x, y = math.sin(a) * r * .95, 1.16 + math.cos(a) * r * .98; box((x, y, f - .055), (.155, .135, .15), 'dress', rot=(0, 0, math.degrees(a) * 1), bone=K)
    [box((x, .84 + .12 * k, f - .055), (.13, .115, .15), 'dress', bone=K) for x in (-.42, .42) for k in range(3)]
    s.bone('Grille', (0, 1.52, f - .092), K)
    for i in range(5):
        x = -.26 + .13 * i; s.tube([(x, 1.50 - .10 * abs(i - 2) / 2, f - .10), (x, .98, f - .10)], .020, 'iron', n=5, bone='Grille'); s.spike((x, .99, f - .10), (x, .82, f - .10), .032, 'iron', n=5, steps=1, bone='Grille')
    [s.tube([(-.29, y, f - .10), (.29, y, f - .10)], .017, 'iron', n=5, bone='Grille') for y in (1.08, 1.24, 1.38)]
    s.bone('Bridge', (0, .745, f - .135), K); [box((-.27 + .135 * i, 1.08, f - .155), (.128, .68, .05), 'oak', bevel=.008, bone='Bridge') for i in range(5)]; [box((0, y, f - .190), (.70, .055, .025), 'iron', bone='Bridge') for y in (.86, 1.30)]
    [s.blob((x, y, f - .207), .020, 'iron', n=5, k=3, bone='Bridge') for x in (-.27, 0, .27) for y in (.86, 1.30)]
    for x in (-1, 1):                   # eyes: tall windows, with a hood of stone over each and shutters it can narrow them with
        c = vec(x * .36, 1.86, f + .015); s.slab([(-.13, -.17), (-.13, .07), (0, .19), (.13, .07), (.13, -.17)], .05, 'dark', c=c + [0, 0, -.015], rot=(0, 180, 0), bone=K); n = 'Eye' + 'LR'[x < 0]; s.bone(n, c, K); s.slab([(-.105, -.14), (-.105, .055), (0, .15), (.105, .055), (.105, -.14)], .04, 'eye', c=c + [0, 0, -.040], rot=(0, 180, 0), bone=n); s.box(c + [0, -.205, -.05], (.34, .06, .12), 'dress', bone=K); m = 'Lid' + 'LR'[x < 0]; s.bone(m, c + [0, .22, -.06], K); s.box(c + [0, .235, -.085], (.36, .075, .13), 'dress', rot=(0, 0, x * -15), bevel=.012, bone=m); s.blob(c + [0, .285, -.085], (.17, .035, .07), 'snow', n=8, k=3, rot=(0, 0, x * -15), bone=m); s.box(c + [0, .12, -.075], (.27, .19, .03), 'oak', rot=(0, 0, x * -15), bone=m)
    s.slab([(-.05, .10), (.05, .10), (.075, -.10), (0, -.15), (-.075, -.10)], .07, 'dress', c=(0, 1.72, f - .03), rot=(0, 180, 0), bone=K)
    P = [(-.62, 1.30, 0), (.62, 1.30, 0), (-.62, .96, 0), (.62, .96, 0), (0, 2.12, 0), (-.14, 2.12, 0), (.14, 2.12, 0)]; j = 0           # windows
    for x, y, _ in P:
        c = vec(x, y, f * curve([(.9, 1.0), (2.3, .94)], y) - .010); s.bone('Pane%d' % j, c, K); s.box(c, (.095, .155, .03), 'dark', bone=K); s.box(c + [0, -.095, -.01], (.15, .035, .06), 'dress', bone=K); s.slab([(-.032, -.058), (-.032, .03), (0, .060), (.032, .03), (.032, -.058)], .02, 'lit', c=c + [0, 0, -.018], rot=(0, 180, 0), bone='Pane%d' % j); j += 1
    for side, x in SIDES:
        # arms: a length of wall with a walk along it, and the tower at the end of that; it stands on them
        S, E, H = vec(x * .80, 1.46, .0), vec(x * 1.46, 1.52, .0), vec(x * 1.52, .30, -.02); A = ['Arm' + side, 'Fore' + side, 'Hand' + side]; [s.bone(n, p, u) for n, p, u in zip(A, (S, E, H), (K, A[0], A[1]))]
        s.blob(S + [x * .05, 0, 0], (.24, .30, .28), 'stoneB', n=10, k=6, bone=A[0]); s.box(lerp(S, E, .52) + [0, -.02, 0], (.62, .44, .30), 'stone', rot=(0, 0, x * 5), bevel=.02, bone=A[0]); [s.box(lerp(S, E, .30 + .28 * k) + [0, .26, z], (.12, .13, .07), 'stone', rot=(0, 0, x * 5), bone=A[0]) for k in range(3) for z in (-.12, .12)]; s.box(lerp(S, E, .52) + [0, .20, 0], (.60, .03, .22), 'snow', rot=(0, 0, x * 5), bone=A[0])
        T = lambda y: E + (H - E) * ((1.52 - y) / 1.22); s.loft([(T(0.02), .44, .44), (T(.10), .43, .43), (T(.26), .335, .335), (T(1.40), .295, .295), (T(1.52), .375, .375), (T(1.76), .375, .375)], 'stoneB', n=11, bone=chain([E, H], A[1:], soft=.12))
        for k in range(5):              # its knuckles are buttresses
            a = math.radians(-90 * 0 + 72 * k + 180); o = vec(math.sin(a), 0, math.cos(a)); c = T(.12) + o * .38; s.box(c, (.15, .26, .20), 'dress', rot=(0, math.degrees(a), 0), bevel=.03, bone=A[2]); s.blob(c + [0, .13, 0], (.075, .035, .09), 'snow', n=6, k=3, bone=A[2])
        e = T(1.76); [s.box(e + [math.sin(a) * .335, .07, math.cos(a) * .335], (.13, .15, .08), 'stoneB', rot=(0, math.degrees(a), 0), bone=A[1]) for a in np.linspace(0, TAU, 8)[:-1]]; s.loft([(e + [0, -.02, 0], .25, .25), (e + [0, .16, 0], .245, .245), (e + [0, .17, 0], .42, .42), (e + [0, .40, 0], .23, .23), (e + [0, .86, 0], .008, .008)], 'roof', n=11, bone=A[1]); s.blob(e + [x * .06, .36, .06], (.24, .10, .23), 'snow', n=9, k=4, bone=A[1]); s.tube([e + [0, .82, 0], e + [0, 1.0, 0]], .013, 'gold', n=5, bone=A[1]); s.blob(e + [0, 1.0, 0], .030, 'gold', n=6, k=4, bone=A[1])
        for k, (y, a) in enumerate(((1.16, 0), (.80, 24 * x))):
            o = vec(math.sin(math.radians(a)), 0, -math.cos(math.radians(a))); r = curve([(.26, .335), (1.40, .295)], y); c = T(y) + o * (r - .012); s.bone('Pane%d' % j, c, A[1]); s.box(c, (.085, .15, .04), 'dark', rot=(0, -a, 0), bone=A[1]); s.slab([(-.028, -.052), (-.028, .025), (0, .055), (.028, .025), (.028, -.052)], .02, 'lit', c=c + o * .020, rot=(0, 180 - a, 0), bone='Pane%d' % j); j += 1
        L, Q, F = (x * .42, .62, .0), (x * .46, .36, -.03), (x * .46, .10, .0); G = ['Leg' + side, 'Shin' + side, 'Foot' + side]; [s.bone(n, p, u) for n, p, u in zip(G, (L, Q, F), (K, G[0], G[1]))]; s.tube([L, Q, F], [.30, .27, .27], 'stoneB', n=10, bone=chain([L, Q, F], G, soft=.3)); s.loft([((x * .46, 0, -.02), .37, .39), ((x * .46, .10, -.02), .36, .38), ((x * .46, .19, .0), .27, .28)], 'dress', n=10, bone=G[2])
    s.sockets = j; return s


def waking(s):
    r = Reel(s, dict(Rise=5.0, Wait=2.8, Beam=2.8, Sit=2.6), loops=('Wait',), root='Keep', legs=dict(L=('LegL', 'ShinL', 'FootL'), R=('LegR', 'ShinR', 'FootR')), arms=dict(L=('ArmL', 'ForeL', 'HandL'), R=('ArmR', 'ForeR', 'HandR')), springs=[(['Bell'], (.05, .10, .002)), (['Flag0'], (.10, .16, .0)), (['Flag1'], (.10, .16, .0))])
    low = -.50; closed = lambda c, kv: (c.k('Bridge', rx=[(t, 104 * v) for t, v in kv]), c.k('Grille', y=[(t, .34 * v) for t, v in kv]))        # (0 shut; 1 the bridge down and the grille up)
    # ---- it looks about it with its eyes; yawns; gets its towers under it and pushes; shakes the snow off; beats its walls so that the bell goes; and bellows
    b = r['Rise']; b.k('Keep', y=[(0, low), (.26, low), (.30, low - .05), (.42, .05), (.46, -.02), (.50, 0)]); b.k('Lid' + 'L', y=[(0, -.10), (.04, -.10), (.06, 0), (.09, 0), (.10, -.16), (.115, 0), (.16, -.12), (.24, -.12), (.28, 0), (.42, -.09), (.50, 0), (.78, 0), (.82, -.07), (.95, -.07), (1, -.05)]); b.k('LidR', y=[(0, -.10), (.04, -.10), (.06, 0), (.09, 0), (.10, -.16), (.115, 0), (.16, -.12), (.24, -.12), (.28, 0), (.42, -.09), (.50, 0), (.78, 0), (.82, -.07), (.95, -.07), (1, -.05)])
    closed(b, [(0, 0), (.13, 0), (.19, .55), (.24, .55), (.28, 0), (.76, 0), (.80, 1), (.92, .95), (.97, .0), (1, 0)]); b.k('Keep', rx=[(.12, 0), (.19, -7), (.24, -7), (.28, 3), (.36, 9), (.44, -2), (.50, 0), (.74, 0), (.77, 8), (.82, -14), (.92, -12), (1, 0)], rz=[(.28, 0), (.34, 5), (.40, -5), (.45, 0)])
    b.during(.50, .60).w('Keep', env=[(0, 0), (.2, 1), (.8, 1), (1, 0)], ry=(9, 4), rz=(4, 4, .25))
    b.both('Arm', rz=[(0, 0), (.30, 0), (.40, -8), (.48, 6), (.60, 10), (.64, 4), (.76, 4), (.82, 50), (.92, 46), (1, 8)], rx=[(.28, 0), (.36, 10), (.46, 0), (.61, 0), (.75, 0), (.82, -20), (.92, -16), (1, 0)]); b.both('Fore', rz=[(0, 0), (.40, 6), (.50, -10), (.60, -12), (.76, -8), (.82, 24), (.92, 20), (1, -10)]); b.both('Bob', rz=0) if False else None
    for i, t_ in enumerate((.635, .675, .715, .75)):          # (the beating: right, left, right, left)
        q = 'R' if i % 2 == 0 else 'L'; g = 1 if q == 'R' else -1; b.k('Arm' + q, rz=[(t_ - .055, 0), (t_ - .022, 26 * g), (t_, -10 * g), (t_ + .03, 0)], ry=[(t_ - .06, 0), (t_ - .022, 10 * g), (t_, -46 * g), (t_ + .035, 0)]); b.k('Fore' + q, ry=[(t_ - .055, 0), (t_ - .02, 0), (t_, -34 * g), (t_ + .035, 0)], rx=[(t_ - .06, 0), (t_ - .02, -50), (t_, -64), (t_ + .04, 0)]); b.k('Keep', rz=[(t_ - .02, 0), (t_, 2.4 * g), (t_ + .03, 0)], y=[(t_ - .01, 0), (t_ + .006, -.03), (t_ + .03, 0)])
    b.foot('L', [(.86, (0, 0, 0)), (.90, (0, .20, .08)), (.935, (0, 0, .12)), (1, (0, 0, 0))]); b.during(.80, .92).w('Keep', env=[(0, 0), (.2, 1), (.8, 1), (1, 0)], rz=(1.6, 7)); b.k('Beacon', ry=[(0, 0), (1, 720)])
    w = r['Wait']; w.k('Keep', y=[(0, 0), (.5, -.045), (1, 0)]); w.w('Keep', ry=(4, 1), rz=(1.5, 1, .25)); w.both('Arm', rz=[(0, 8), (.5, 3), (1, 8)]); w.both('Fore', rz=-10); w.k('LidL LidR', y=[(0, -.05), (.44, -.05), (.47, -.17), (.50, -.05), (1, -.05)]); w.k('Beacon', ry=[(0, 0), (1, 360)])
    # ---- plants its towers either side of it; leans back while it fills; and lets go, with everything it's got behind it (.50 to .92)
    t = r['Beam']; t.both('Arm', rz=[(0, 8), (.10, 34), (.18, -4), (1, -4)], rx=[(0, 0), (.10, -20), (.18, -16), (.92, -16), (1, 0)]); t.both('Fore', rz=[(0, -10), (.10, 6), (.18, 4), (1, -4)], rx=[(0, 0), (.18, 14), (.92, 14), (1, 0)]); closed(t, [(0, 0), (.30, .12), (.44, .10), (.485, 1.06), (.92, 1), (.98, .1), (1, 0)]); t.k('Keep', rx=[(0, 0), (.18, 3), (.42, -15), (.47, -16), (.51, 13), (.60, 6), (.92, 5), (1, 0)], y=[(0, 0), (.16, .05), (.19, -.06), (.42, .06), (.51, -.08), (.92, -.05), (1, 0)], z=[(.2, 0), (.42, -.14), (.505, .22), (.62, .02), (.92, -.06), (1, 0)])
    t.during(.20, .47).w('Keep', env=[(0, 0), (.6, .6), (1, 1)], rz=(1.2, 9), x=(.012, 11)); t.during(.50, .92).w('Keep', env=[(0, 0), (.05, 1), (.9, 1), (1, 0)], x=(.018, 17), z=(.02, 13)); t.k('LidL LidR', y=[(0, -.05), (.20, -.15), (.44, -.17), (.49, 0), (.90, -.03), (1, -.05)]); t.k('Beacon', ry=[(0, 0), (.45, 1440), (1, 1800)], s=[(0, 1), (.42, 1.5), (.50, .8), (1, 1)])
    # ---- satisfied; it lets itself down, joint by joint; its eyes go last
    q = r['Sit']; q.k('Keep', y=[(0, 0), (.12, .04), (.36, low), (.40, low + .03), (.44, low), (1, low)], rx=[(0, 0), (.14, -5), (.34, 4), (.44, 0)], rz=[(.1, 0), (.2, 3), (.30, -3), (.4, 0)]); q.both('Arm', rz=[(0, 8), (.14, 24), (.34, 0), (1, 0)]); q.both('Fore', rz=[(0, -10), (.34, 0), (1, 0)]); closed(q, [(0, 0), (.10, .40), (.20, .30), (.28, 0), (1, 0)]); q.k('LidL LidR', y=[(0, -.05), (.12, -.10), (.24, 0), (.48, -.10), (.52, -.17), (.55, -.10), (.70, -.24), (1, -.24)])
    return r.into('Rise', 'Wait').like('Beam', 'Wait').after('Sit', 'Beam')


def hill():
    """x to its right, z ahead. A village for scale: its doors are a hand high."""
    s = Sculpt('Hill'); s.crease = 44; rng = np.random.RandomState(31)
    s.paint('snow', 'plain', C(.93, .96, 1), brush=.12, edge=.2); s.paint('drift', 'plain', C(.82, .90, 1), brush=.12, edge=.2); s.paint('wallA', 'masonry', C(.90, .84, .76), size=(.10, .05)); s.paint('wallB', 'wood', C(.58, .36, .26)); s.paint('tile', 'tiles', C(.52, .20, .20)); s.paint('tileB', 'tiles', C(.24, .34, .54)); s.paint('oak', 'wood', C(.36, .24, .18)); s.paint('pine', 'foliage', C(.14, .34, .32)); s.paint('road', 'stone', C(.62, .66, .76)); s.paint('lit', 'glow', C(1, .74, .30), hot=C(1, .98, .74), cool=C(1, .44, .12)); s.paint('ice', 'marble', C(.60, .82, .96), color2=C(.94, .99, 1))
    s.bone('Mound', (0, 0, 0)); n = 32; o = [1 + .05 * math.sin(3 * a + 1) + .04 * math.sin(8 * a) for a in np.linspace(0, TAU, n + 1)[:-1]]; ring = lambda R, y, z=0.: [(math.sin(a) * R * k, y, z + math.cos(a) * R * .94 * k) for a, k in zip(np.linspace(0, TAU, n + 1)[:-1], o)]; H = lambda r: curve([(0, .26), (.9, .24), (1.7, .17), (2.3, .09), (2.75, -.02)], r)
    s.rings([ring(2.75, -.02), ring(2.30, .09), ring(1.70, .17), ring(.90, .24), ring(.02, .26)], 'snow', cap0=False, bone='Mound'); s.rings([ring(.42, .0), ring(.42, .0)], 'snow', bone='Mound') if False else None
    ground = lambda x, z: H(math.hypot(x, z / .94))
    for i in range(12):                 # drifts on it
        a, r = rng.uniform(0, TAU), rng.uniform(1.5, 2.4); s.blob((math.sin(a) * r, H(r) - .02, math.cos(a) * r), (.34, .08, .22), 'drift', n=8, k=4, rot=(0, math.degrees(a) + 90, 0), bone='Mound')
    W_ = [vec(.02, 0, 1.0), vec(.10, 0, 1.45), vec(-.12, 0, 1.95), vec(.12, 0, 2.55)]          # the road up to the gate
    for i in range(13):
        c = curve([(k / 3, p) for k, p in enumerate(W_)], i / 12); s.slab([(-.15, -.05), (-.04, -.07), (.12, -.06), (.16, .03), (.05, .07), (-.12, .06)], .02, 'road', c=(c[0], ground(c[0], c[2]) + .012, c[2]), rot=(90, 40 * math.sin(i * 1.7) * .3, 0), bone='Mound')
    # houses, each with its light; five of them, and a church
    for i, (x, z, a, w, d, h) in enumerate(((-.66, 1.42, 24, .30, .24, .20), (.62, 1.36, -20, .26, .30, .22), (-.98, 1.86, 40, .24, .24, .17), (.88, 1.86, -34, .30, .24, .18), (.42, 2.02, -8, .22, .22, .16), (-1.42, 1.20, 60, .26, .26, .19))):
        n_ = 'House%d' % i; g = vec(x, ground(x, z) - .02, z); s.bone(n_, g); R = euler(0, a, 0); at = lambda p: g + R @ vec(*p); s.box(at((0, h * .5, 0)), (w, h, d), 'wallA' if i % 2 else 'wallB', rot=(0, a, 0), bone=n_); s.slab([(-w * .64, -.01), (w * .64, -.01), (0, h * .92)], d * 1.22, 'tile' if i % 2 else 'tileB', c=at((0, h, 0)), rot=(0, a, 0), bone=n_); s.slab([(-w * .50, h * .22), (0, h * .98), (w * .50, h * .22), (w * .34, h * .30), (0, h * .80), (-w * .34, h * .30)], d * 1.25, 'snow', c=at((0, h * 1.02, 0)), rot=(0, a, 0), bone=n_)
        s.box(at((w * .24, h * 1.58, -d * .20)), (.045, .13, .045), 'wallA', rot=(0, a, 0), bone=n_); s.box(at((-w * .20, h * .36, d * .5)), (.070, .125, .012), 'oak', rot=(0, a, 0), bone=n_); m = 'Light%d' % i; s.bone(m, at((w * .20, h * .52, d * .5)), n_); s.box(at((w * .20, h * .52, d * .505)), (.062, .062, .014), 'lit', rot=(0, a, 0), bone=m)
    for i, (x, z, h) in enumerate(((-1.55, 1.75, .62), (-1.92, 1.05, .80), (1.45, 1.55, .70), (1.82, .92, .88), (1.22, 2.18, .50), (-.40, 2.35, .46), (2.12, .10, .74), (-2.16, .20, .92), (-1.75, -.85, .70), (1.80, -.80, .82))):       # pines
        g = vec(x, ground(x, z) - .03, z); n_ = 'Pine%d' % i; s.bone(n_, g); s.tube([g, g + [0, h * .3, 0]], h * .045, 'oak', n=5, bone=n_)
        for k in range(3):
            y0 = h * (.16 + .25 * k); s.loft([(g + [0, y0, 0], h * (.27 - .06 * k), h * (.27 - .06 * k)), (g + [0, y0 + h * .10, 0], h * (.17 - .04 * k), h * (.17 - .04 * k)), (g + [0, y0 + h * .36, 0], .004, .004)], 'pine', n=8, phase=k * .4, bone=n_); s.blob(g + [h * .03, y0 + h * .13, h * .03], (h * (.155 - .035 * k), h * .045, h * (.155 - .035 * k)), 'snow', n=7, k=3, bone=n_)
    s.bone('Fence', (0, 0, 0))          # the palisade, with a gap for the road
    for i in range(40):
        a = math.radians(14 + 332 * i / 39); r = 2.44; x, z = math.sin(a) * r * (1 + .05 * math.sin(3 * a + 1)), math.cos(a) * r * .94 * (1 + .05 * math.sin(3 * a + 1)); y = ground(x, z) - .05
        s.tube([(x, y, z), (x, y + .24 + .03 * math.sin(i * 2.7), z), (x, y + .31 + .03 * math.sin(i * 2.7), z)], [.026, .024, .003], 'oak', n=5, bone='Fence')
    [s.tube([(math.sin(a) * 2.44 * (1 + .05 * math.sin(3 * a + 1)), ground(math.sin(a) * 2.44, math.cos(a) * 2.30) + h_, math.cos(a) * 2.44 * .94 * (1 + .05 * math.sin(3 * a + 1))) for a in np.radians(np.linspace(14, 346, 30))], .010, 'oak', n=4, bone='Fence') for h_ in (.06, .15)]
    s.bone('Cover', (0, .05, 0))        # what buries it in the end: the same hill, with nothing sticking out of it but the lie of the roofs
    bury = lambda a, r: vec(math.sin(a) * r, 0, math.cos(a) * r); s.rings([[bury(a, 2.35 * k) + [0, .02, 0] for a, k in zip(np.linspace(0, TAU, n + 1)[:-1], o)], [bury(a, 1.95 * k) + [0, .55 + .10 * math.sin(2 * a), 0] for a, k in zip(np.linspace(0, TAU, n + 1)[:-1], o)], [bury(a, 1.45 * k) + [0, 1.45 + .22 * math.cos(2 * a + math.pi), 0] for a, k in zip(np.linspace(0, TAU, n + 1)[:-1], o)], [bury(a, .85) + [0, 2.35 + .10 * math.sin(3 * a), 0] for a in np.linspace(0, TAU, n + 1)[:-1]], [bury(a, .36) + [0, 3.15, 0] for a in np.linspace(0, TAU, n + 1)[:-1]], [bury(a, .02) + [0, 3.36, 0] for a in np.linspace(0, TAU, n + 1)[:-1]]], 'snow', cap0=False, bone='Cover'); return s


def beam():
    """A metre of it, along z: a core and three strands wound on it."""
    s = Sculpt('Beam'); s.paint('chill', 'glow', C(.55, .90, 1), hot=C(1, 1, 1), cool=C(.24, .56, 1)); s.paint('white', 'glow', C(.92, .99, 1), hot=C(1, 1, 1), cool=C(.70, .94, 1)); s.tube([(0, 0, z) for z in np.linspace(0, 1, 5)], .105, 'white', n=8)
    for k in range(3):
        s.tube([(math.sin(TAU * (z * 2 + k / 3)) * .165, math.cos(TAU * (z * 2 + k / 3)) * .165, z) for z in np.linspace(0, 1, 17)], .042, 'chill', n=5)
    return s


def fort():
    """Its opinion of whoever it was: a keep of their own to be shut up in."""
    s = Sculpt('Fort'); s.crease = 38; s.paint('ice', 'gem', C(.64, .91, 1)); s.paint('iceB', 'gem', C(.38, .72, 1)); s.paint('snow', 'plain', C(.96, .99, 1), brush=.1); s.paint('flag', 'cloth', C(.80, .16, .22)); s.paint('oak', 'wood', C(.36, .24, .18)); s.bone('Walls', (0, 0, 0))
    for i in range(4):
        a = TAU * (i + .5) / 4; c = vec(math.sin(a) * .98, 0, math.cos(a) * .98); n = 'Tower%d' % i; s.bone(n, c); s.loft([(c + [0, -.04, 0], .29, .29), (c + [0, .22, 0], .25, .25), (c + [0, 1.36, 0], .225, .225), (c + [0, 1.44, 0], .30, .30), (c + [0, 1.62, 0], .30, .30)], 'ice' if i % 2 else 'iceB', n=8, bone=n); [s.box(c + [math.sin(b) * .25, 1.69, math.cos(b) * .25], (.12, .15, .09), 'ice', rot=(0, math.degrees(b), 0), bone=n) for b in np.linspace(0, TAU, 6)[:-1]]; s.blob(c + [0, 1.63, 0], (.22, .05, .22), 'snow', n=8, k=3, bone=n)
        if i in (1, 2):                 # (the two behind have flags on)
            s.tube([c + [0, 1.60, 0], c + [0, 2.35, 0]], .014, 'oak', n=5, bone=n); s.slab([(0, 0), (.40, -.10), (0, -.22)], .012, 'flag', c=c + [.01, 2.33, 0], bone=n)
    for i in range(4):                  # walls between, the front one breast high
        a = TAU * i / 4; h = .62 if i == 0 else 1.10; o, g = vec(math.sin(a), 0, math.cos(a)), vec(math.cos(a), 0, -math.sin(a)); s.box(o * .70 + [0, h * .5 - .03, 0], (1.14, h, .20), 'iceB' if i % 2 else 'ice', rot=(0, math.degrees(a), 0), bevel=.03, bone='Walls'); [s.box(o * .70 + g * (-.40 + .267 * k) + [0, h + .05, 0], (.14, .15, .20), 'ice', rot=(0, math.degrees(a), 0), bevel=.02, bone='Walls') for k in range(4)]; s.blob(o * .92, (.46, .15, .30), 'snow', n=9, k=4, rot=(0, math.degrees(a), 0), bone='Walls')
    [s.gem(vec(math.sin(q) * .40, .22, math.cos(q) * .40), .13, .72, 'iceB' if k % 2 else 'ice', n=5, rot=(14 * math.cos(q), 0, -14 * math.sin(q)), bone='Walls') for k, q in enumerate(np.linspace(0, TAU, 8)[:-1])]; return s


def make(shelf):
    panes = tuple('Pane%d' % i for i in range(11)); shelf.put(castle(), tall=3.98, texels=512, reel=waking, free=panes + ('EyeL', 'EyeR')); shelf.put(hill(), texels=384); shelf.put(beam(), texels=64, ground=None); shelf.put(fort(), texels=192)


def sounds(desk):
    ding = lambda f, d=1.3: lay((0, bell(f, d, (1, 2.01, 3.02, 4.1), half=.30), 1), (0, tone(d, f * 2) * env(d, (0, .14), (d, 0)), .5)); T_ = (392, 494, 587, 494, 659, 784, 587, 784, 880, 988, 1175); desk.put('Lights', room(lay(*[(.115 * i, ding(f), .55) for i, f in enumerate(T_)], (1.42, ding(1568, 1.8), .8), (1.42, ding(1175, 1.8), .7)), 1.4, .35), .15)
    desk.put('Heave', room(lay((0, moving(1.6, [(0, 60), (.5, 200), (1, 90)], [(0, 360), (.5, 900), (1, 420)]) * env(1.6, (0, 0), (.5, 1), (1.2, .8), (1.6, 0)), 1.2), *[(.1 + .17 * i, lay((0, thump(.3, 80 + 14 * (i % 3), .05, 2), 1), (0, hiss(.12, 300, 3000) * fall(.12, .03), .6)), .5) for i in range(8)]), 1.0, .3), .20)
    desk.put('Stone', lay((0, thump(.5, 58, .10, 2.4), 1.2), (0, hiss(.22, 200, 2800) * fall(.22, .05), .9), (.07, hiss(.3, 500, 4000) * fall(.3, .08), .35)), .20); desk.put('Dong', room(lay((0, bell(220, 3.2, (1, 1.19, 1.5, 2.0, 2.52, 3.01, 4.03), half=1.0), 1), (0, thump(.2, 180, .03, 2), .5)), 2.0, .4), .15); desk.put('Shake', lay(*[(.05 * i, hiss(.18, 400 + 60 * i, 5000) * fall(.18, .05), .7) for i in range(9)], (.25, hiss(1.0, 1200, 7000) * fall(1.0, .25), .6)), .11)
    desk.put('Chain', lay(*[(.045 * i, bell(900 + 90 * ((i * 5) % 7), .12, (1, 1.7, 2.9), half=.018), .6) for i in range(9)], (.42, thump(.4, 95, .06, 2), 1.2), (.42, hiss(.15, 300, 3500) * fall(.15, .04), .8)), .15); desk.put('Yawn', room(throat(1.0, [(0, 70), (.4, 96), (1, 52)], 'ah', to='oh', breath=.4, size=2.4) * env(1.0, (0, 0), (.25, 1), (1.0, 0)), 1.2, .35), .15)
    desk.put('Bellow', room(lay((0, throat(1.0, [(0, 60), (.2, 92), (.8, 80), (1, 48)], 'oh', to='ah', breath=.35, size=2.6) * env(1.0, (0, 0), (.08, 1), (.8, .9), (1.0, 0)), 1.2), (0, sum(tone(1.0, f, shake=.008) / k for k, f in ((1, 98), (2, 147), (3, 196))) * env(1.0, (0, 0), (.1, .6), (1.0, 0)), .6), (0, hiss(1.0, 80, 900) * env(1.0, (0, 0), (.1, .5), (1.0, 0)), .8)), 1.8, .45), .24); desk.put('Birds', lay(*[(.06 * i, moving(.10, [(0, 1200), (1, 500)], [(0, 5000), (1, 2600)]) * env(.10, (0, 0), (.02, 1), (.10, 0)), .7) for i in range(16)]), .08)
    desk.put('Fill', lay((0, tone(1.25, (0, 110), (1, 660), shake=.012) * env(1.25, (0, 0), (1.15, 1), (1.25, 0)), .8), (0, tone(1.25, (0, 165), (1, 990), shake=.012) * env(1.25, (0, 0), (1.15, .7), (1.25, 0)), .6), (0, moving(1.25, [(0, 200), (1, 2000)], [(0, 900), (1, 9000)]) * env(1.25, (0, 0), (1.15, .8), (1.25, 0)), .8)), .14)
    desk.put('Beam', room(lay((0, thump(.7, 62, .14, 3), 1.3), (0, sum(tone(1.3, f, shake=.02) for f in (330, 495, 662, 880)) * env(1.3, (0, 0), (.02, .4), (1.0, .35), (1.3, 0)), .8), (0, moving(1.3, [(0, 1500), (1, 900)], [(0, 10500), (1, 7000)]) * env(1.3, (0, 0), (.02, 1), (1.0, .7), (1.3, 0)), .9)), 1.0, .3), .22)
    desk.put('Fort', room(lay(*[(.05 * i, lay((0, thump(.35, 90 + 18 * i, .05, 2), 1), (0, bell(1150 + 240 * i, .6, (1, 1.61, 2.7), half=.09), .5), (0, hiss(.12, 1200, 9000) * fall(.12, .03), .7)), .8) for i in range(6)], (.34, thump(.7, 50, .13, 3), 1.2)), 1.2, .3), .23); desk.put('Settle', room(lay((0, moving(1.0, [(0, 90), (1, 50)], [(0, 700), (1, 260)]) * env(1.0, (0, 0), (.3, 1), (1.0, 0)), 1), (.85, thump(.6, 50, .12, 3), 1.2), (.9, hiss(1.2, 800, 6000) * fall(1.2, .3), .5)), 1.0, .3), .19)
