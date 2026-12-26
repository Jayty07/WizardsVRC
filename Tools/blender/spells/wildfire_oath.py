"""Wildfire Oath. A little shrine in an autumn wood. A fox comes up the steps lighting its lanterns, one with each of its three tails; sits, bows, and
means it: three rings of fire, one inside the other, and whoever they close on is sworn."""
from psxkit.shop import *

NAME = 'WildfireOath'


def fox():
    s = Sculpt('Fox'); s.about = True; s.crease = 48
    s.paint('red', 'fur', C(.95, .42, .13), len=.05); s.paint('white', 'fur', C(1, .95, .86), len=.05); s.paint('sock', 'fur', C(.20, .12, .12), len=.04); s.paint('hide', 'fur', C(.78, .30, .10)); s.paint('ear', 'fur', C(.98, .74, .60)); s.paint('nose', 'plain', C(.08, .06, .08)); s.paint('mouth', 'plain', C(.62, .16, .18)); s.paint('tooth', 'plain', C(1, .97, .9)); s.paint('cord', 'rope', C(.90, .18, .14)); s.paint('gold', 'metal', C(1, .80, .34)); s.paint('mask', 'plain', C(.99, .97, .92), brush=.05); s.paint('ink', 'plain', C(.82, .12, .10)); s.paint('fire', 'glow', C(1, .52, .10), hot=C(1, .95, .55), cool=C(.95, .16, .03)); s.paint('tail', 'fur', C(.93, .38, .11), len=.08)
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, .74, .42)), ('Chest', 'Hips', (0, .82, -.22)), ('Neck', 'Chest', (0, .94, -.44)), ('Head', 'Neck', (0, 1.18, -.60)), ('Jaw', 'Head', (0, 1.135, -.68)), ('Eye', 'Head', (0, 1.24, -.78))):
        s.bone(n, at, up)
    # deep in front, narrow as a hand behind
    along(s, [(.62, .72, .08, .09, .08), (.54, .74, .155, .15, .15), (.36, .76, .165, .155, .165), (.12, .78, .145, .145, .155), (-.12, .80, .175, .165, .225), (-.32, .83, .180, .165, .245), (-.44, .86, .12, .13, .16)], 'red', n=13, bone=across([('Chest', -9), ('Hips', .14)], 2, .34)); s.blob((0, .73, -.36), (.120, .20, .13), 'white', n=10, k=6, rot=(-14, 0, 0), bone='Chest')
    s.tube(bend([(0, .82, -.32), (0, .98, -.47), (0, 1.17, -.59)], 6), even([.165, .125, .105]), 'red', n=11, bone=chain([(0, .82, -.34), (0, .96, -.46), (0, 1.17, -.59)], ['Chest', 'Neck', 'Head'], soft=.4)); [s.spike((x * .05, 1.02 - .10 * i, -.545 + .05 * i), (x * .07, .86 - .10 * i, -.60 + .05 * i), .055, 'white', n=5, steps=2, bone='Neck' if i == 0 else 'Chest') for i in range(3) for x in (-1, 0, 1)]
    for g, z, H, up in (('F', -.30, .70, 'Chest'), ('B', .46, .70, 'Hips')):
        for side, x in SIDES:
            n = g + side
            A, K, F = ((x * .10, .70, -.28), (x * .115, .40, -.22), (x * .115, .10, -.28)) if g == 'F' else ((x * .10, .70, .42), (x * .125, .44, .30), (x * .120, .22, .56)); G = (F[0], .05, F[2] - (.02 if g == 'F' else .07)); [s.bone(q + n, p, u) for q, p, u in (('Leg', A, up), ('Shin', K, 'Leg' + n), ('Foot', F, 'Shin' + n))]; w = chain([A, K, F, G], ['Leg' + n, 'Shin' + n, 'Foot' + n], soft=.25)
            s.tube(bend([A, K], 3), even([.105, .070, .052] if g == 'F' else [.135, .100, .060]), 'red', n=9, bone=w); s.tube(bend([lerp(vec(*A), vec(*K), .80), K, F, G], 5), even([.054, .052, .036, .038]), 'sock', n=8, bone=w); s.blob((G[0], .036, G[2] - .035), (.050, .038, .075), 'sock', n=8, k=4, bone='Foot' + n)
    # three tails that end in fire
    for i, (sx, up_) in enumerate(((-1, .0), (0, .22), (1, .0))):
        P = [(sx * .03, .78, .58), (sx * .24, .92 + up_, .84), (sx * .48, 1.22 + up_, 1.02), (sx * .58, 1.60 + up_, .96), (sx * .50, 1.92 + up_, .74)]; N = ['Tail%d%s' % (i, q) for q in ('', 'b', 'c')]; J = [P[0], P[1], P[2]]; [s.bone(n, p, u) for n, p, u in zip(N, J, ['Hips'] + N)]; s.bone('Tip%d' % i, P[4], N[2]); w = chain([P[0], P[1], P[2], P[4]], N, soft=.4, root='Hips'); Q = bend([vec(*p) for p in P], 11); m = int(len(Q) * .72); s.tube(Q[:m + 1], even([.045, .085, .125, .150, .152]), 'tail', n=9, bone=w); s.tube(Q[m:], even([.154, .130, .085, .012]), 'white', n=9, bone=w); e = vec(*P[4]); [s.spike(e + [.05 * math.sin(a), -.08, .05 * math.cos(a)], e + [.03 * math.sin(a) + sx * -.05, .22 + .06 * (k % 2), .03 * math.cos(a) - .10], .062, 'fire', n=5, steps=2, bone=N[2]) for k, a in enumerate((0, 1.6, 3.1, 4.7))]
    # a sharp foxy face, all muzzle and ears, with a little painted mask on the side of its head
    along(s, [(-.48, 1.20, .06, .07, .06), (-.54, 1.215, .135, .110, .100), (-.68, 1.215, .150, .112, .095), (-.79, 1.185, .105, .080, .062), (-.90, 1.155, .058, .046, .034), (-1.00, 1.145, .034, .028, .022)], 'red', n=13, bone='Head', power=2.1); along(s, [(-.64, 1.125, .098, .016, .036), (-.78, 1.118, .070, .014, .030), (-.90, 1.120, .042, .010, .020), (-.965, 1.124, .018, .006, .010)], 'white', n=9, bone='Jaw'); s.blob((0, 1.134, -.80), (.062, .010, .13), 'mouth', n=8, k=3, bone='Head'); s.blob((0, 1.160, -1.008), (.024, .020, .018), 'nose', n=7, k=4, bone='Head')
    for x in (-1, 1):
        s.blob((x * .085, 1.150, -.70), (.075, .055, .10), 'white', n=8, k=5, bone='Head'); s.spike((x * .13, 1.17, -.62), (x * .235, 1.10, -.50), .055, 'white', n=5, steps=2, bone='Head'); s.spike((x * .040, 1.128, -.90), (x * .042, 1.085, -.905), .010, 'tooth', n=4, steps=1, bone='Head')
        e = 'Ear' + ('L' if x > 0 else 'R'); s.bone(e, (x * .095, 1.29, -.58), 'Head'); s.slab([(-.075, -.02), (.075, -.02), (.055, .13), (.010 * x, .27), (-.050, .14)], .045, 'red', c=(x * .100, 1.285, -.575), rot=(-6, x * -18, x * -16), back='sock', bulge=.02, bone=e); s.slab([(-.045, .0), (.045, .0), (.030, .11), (.008 * x, .20), (-.030, .11)], .014, 'ear', c=(x * .102, 1.290, -.602), rot=(-6, x * -18, x * -16), bone=e)
    eyes(s, (.082, 1.245, -.745), .036, (1, .74, .14), lid=.80, bone='Head', out=.50, tilt=24)

    def brow(T, names):
        x, y, z = np.abs(T.P[:, 0]), T.P[:, 1], T.P[:, 2]; m = T.mat == names.index('red'); T.rgb[m & (np.hypot((x - .055) / .022, (z + .70) / .036) < 1) & (y > 1.29)] = C(1, .95, .86); T.rgb[m & (y > 1.17) & (z < -.80) & (x < .030)] *= [.62, .50, .5]
    s.decal(brow)
    c = vec(.150, 1.285, -.560); R = euler(4, 62, -14); s.slab([(-.075, .05), (-.05, .115), (-.028, .072), (.028, .072), (.05, .115), (.075, .05), (.060, -.040), (0, -.100), (-.060, -.040)], .022, 'mask', c=c + [.035, .0, .01], rot=R, bulge=.018, bone='Head'); [s.box(c + [.035, 0, .01] + R @ vec(q * .030, .015, -.026), (.030, .008, .008), 'ink', rot=R @ euler(0, 0, q * 24), bone='Head') for q in (-1, 1)]; s.box(c + [.035, 0, .01] + R @ vec(0, -.052, -.026), (.020, .012, .008), 'ink', rot=R, bone='Head')
    s.ringtube((0, .945, -.415), .150, .020, 'cord', n=13, k=5, rot=(52, 0, 0), sy=1.05, bone='Neck'); s.blob((0, .845, -.545), .036, 'gold', n=8, k=5, bone='Neck'); [s.tube([(0, .85, -.54), (x * .05, .76, -.565), (x * .06, .66, -.545)], [.012, .012, .020], 'cord', n=5, bone='Neck') for x in (-1, 1)]; return s


def oath(s):
    F = ('FL', 'FR', 'BL', 'BR'); T = [(['Tail%d' % i, 'Tail%db' % i, 'Tail%dc' % i], (.11, .20, .0015)) for i in range(3)]
    r = Reel(s, dict(Trot=2.0, Bow=5.0, Sit=2.4, Whirl=2.2, Snuff=1.8), loops=('Sit',), legs={g: ('Leg' + g, 'Shin' + g, 'Foot' + g) for g in F}, springs=T + [(['EarL'], (.3, .2, .001)), (['EarR'], (.3, .2, .001))])

    def trot(c, n, long=.34, high=.13):
        for g in F:
            o = 0 if g in ('FL', 'BR') else .5; P = []
            for i in range(int(n * 8) + 1):
                k = i / 8; u = (k + o) % 1; P.append((k / n, (0, high * math.sin((u - .5) * TAU) if u > .5 else 0, long * (.5 - 2 * u) if u < .5 else long * (2 * (u - .5) - .5))))
            c.foot(g, P)
        c.w('Bob', y=(.022, n * 2, .1, .02)); c.w('Head', rx=(4, n * 2, .3)); c.w('Hips', rz=(2.5, n))
    def sat(c, kv):                     # sitting: its rump on the ground, forelegs straight
        c.k('Hips', rx=[(t, -44 * k) for t, k in kv], y=[(t, -.30 * k) for t, k in kv], z=[(t, .12 * k) for t, k in kv]); c.k('Chest', rx=[(t, 6 * k) for t, k in kv]); c.k('Neck', rx=[(t, 16 * k) for t, k in kv]); c.k('Head', rx=[(t, 22 * k) for t, k in kv]); [c.foot(g, [(t, (0, 0, .20 * k)) for t, k in kv]) for g in ('BL', 'BR')]; [c.foot(g, [(t, (0, 0, -.03 * k)) for t, k in kv]) for g in ('FL', 'FR')]
    a = r['Trot']; trot(a, 6); [a.k('Tail%d' % i, ry=[(t0 - .10, 0), (t0, d), (t0 + .08, 0)], rx=[(t0 - .10, 0), (t0, -24), (t0 + .08, 0)]) for i, t0, d in ((0, .22, -50), (2, .44, 50), (1, .66, -40))]; a.k('Head', ry=[(.10, 0), (.2, 26), (.30, 0), (.42, -26), (.52, 0), (.64, 24), (.76, 0)])
    # sits (.12); puts its nose to the ground to somebody unseen, twice (.18 to .42); the tails come up behind it one, two, three and stand burning
    b = r['Bow']; sat(b, [(0, 0), (.10, 1), (.16, 1), (.19, 0), (.42, 0), (.50, 1), (1, 1)]); down = [(.16, 0), (.22, 1), (.27, .55), (.33, 1), (.39, .9), (.44, 0)]; b.k('Chest', rx=[(t, 26 * k) for t, k in down], y=[(t, -.24 * k) for t, k in down]); b.k('Neck', rx=[(t, 40 * k) for t, k in down]); b.k('Head', rx=[(t, 6 * k) for t, k in down]); [b.foot(g, [(t, (0, 0, .30 * k)) for t, k in down]) for g in ('FL', 'FR')]
    for i, t0 in ((0, .52), (2, .59), (1, .66)):
        x = i - 1; b.k('Tail%d' % i, rx=[(t0, 0), (t0 + .06, 84), (.96, 78), (1, 66)], rz=[(t0, 0), (t0 + .06, x * 26), (1, x * 24)]); b.k('Tail%db' % i, rx=[(t0, 0), (t0 + .07, -16), (1, -14)]); b.k('Tail%dc' % i, rx=[(t0, 0), (t0 + .08, -34), (1, -30)])
    b.k('Head', rx=[(.70, 0), (.76, 10), (.80, -26), (.92, -24), (1, 0)]); b.k('Neck', rx=[(.70, 0), (.80, -14), (.92, -12), (1, 0)]); b.k('Jaw', rx=[(.77, 0), (.80, 30), (.91, 26), (.95, 0)]); b.w('EarL', rz=(3, 9)); b.k('EarR', ry=[(.45, 0), (.47, 40), (.49, 0), (.51, 34), (.53, 0)])
    i = r['Sit']; sat(i, [(0, 1), (1, 1)]); i.w('Chest', rx=(1.4, 2)); i.w('Head', ry=(8, 1)); [(i.k('Tail%d' % q, rx=66, rz=(q - 1) * 24), i.w('Tail%d' % q, ry=(9, 1, q / 3)), i.k('Tail%db' % q, rx=-14), i.k('Tail%dc' % q, rx=-30), i.w('Tail%dc' % q, rz=(10, 2, q / 3))) for q in range(3)]
    # up; it spins on the spot, three times round, and lets a ring go off its tails each time it faces them (.34, .50, .66)
    t = r['Whirl']; sat(t, [(0, 1), (.10, .6), (.17, 0)]); t.k('Bob', ry=[(0, 0), (.14, -26), (.20, 0), (.34, 360), (.50, 720), (.66, 1080), (.72, 1096), (.82, 1080)], y=[(.16, 0), (.22, .16), (.34, .30), (.50, .36), (.66, .28), (.74, 0), (.78, -.04), (.86, 0)]); t.air([(.15, 0), (.20, 1), (.70, 1), (.75, 0)]); [t.k('Tail%d' % q, rx=[(0, 66), (.18, -6), (.68, -6), (.84, 14), (1, 10)], rz=[(0, (q - 1) * 24), (.2, (q - 1) * 34), (.7, (q - 1) * 34), (1, (q - 1) * 12)]) for q in range(3)]; t.k('Hips', sy=[(.10, 1), (.15, .88), (.24, 1.06), (.70, 1), (.77, .90), (.86, 1)]); t.k('Head', rx=[(.2, 0), (.3, -10), (.66, -10), (.8, 6), (1, 0)])
    # one breath each, and the lanterns are out
    n = r['Snuff']; [(n.k('Head', ry=[(t0 - .10, 0), (t0, d), (t0 + .10, 0)], rx=[(t0 - .08, 0), (t0 - .03, -16), (t0 + .02, 12), (t0 + .10, 0)]), n.k('Jaw', rx=[(t0 - .03, 0), (t0, 16), (t0 + .06, 0)])) for t0, d in ((.16, 34), (.36, -34), (.56, 0))]; n.k('Bob', s=[(.66, 1), (.74, 1.06), (.94, .02), (1, .02)], ry=[(.66, 0), (1, 420)]); n.air([(.66, 0), (.72, 1)]); n.k('Bob', y=[(.68, 0), (.94, .5)])
    return r.after('Bow', 'Trot').into('Bow', 'Sit').like('Whirl', 'Sit').after('Snuff', 'Whirl')


def shrine():
    s = Sculpt('Shrine'); s.crease = 48; rng = np.random.RandomState(16)
    s.paint('moss', 'foliage', C(.42, .46, .20)); s.paint('earth', 'stone', C(.42, .31, .24), crack=0.); s.paint('step', 'stone', C(.60, .57, .54)); s.paint('stepB', 'stone', C(.50, .48, .47)); s.paint('lac', 'wood', C(.76, .20, .13)); s.paint('oak', 'wood', C(.42, .27, .18)); s.paint('roof', 'tiles', C(.30, .26, .34), size=(.10, .13)); s.paint('gold', 'metal', C(1, .80, .34)); s.paint('paper', 'glow', C(1, .78, .42), hot=C(1, .97, .8), cool=C(.95, .50, .20)); s.paint('dark', 'plain', C(.16, .11, .12)); s.paint('rope', 'rope', C(.93, .84, .62)); s.paint('fold', 'plain', C(.99, .97, .92), brush=.05); s.paint('bark', 'wood', C(.36, .25, .20)); s.paint('mapleA', 'foliage', C(.90, .30, .10)); s.paint('mapleB', 'foliage', C(.98, .56, .14)); s.paint('bell', 'metal', C(.90, .68, .30))
    s.bone('Ground', (0, 0, 0)); s.slab([(math.sin(a) * 2.35 * (1 + .10 * math.sin(3 * a) + .05 * rng.randn()), math.cos(a) * 2.45 * (1 + .08 * math.sin(4 * a + 1))) for a in np.linspace(0, TAU, 29)[:-1]], .12, 'moss', c=(0, .0, 0), rot=(90, 0, 0), bulge=.04, bone='Ground')
    for i in range(7):                  # flat stones up the middle
        z = 2.05 - .62 * i; s.slab([(math.cos(a) * (.40 + .05 * rng.randn()), math.sin(a) * (.27 + .03 * rng.randn())) for a in np.linspace(0, TAU, 10)[:-1]], .10, 'step' if i % 2 else 'stepB', c=(.06 * (-1) ** i, .060, z), rot=(90, 0, 0), bulge=.015, bone='Ground')
    q = vec(0, 0, -2.05); s.bone('House', q)            # the shrine: no bigger than a wardrobe, on three steps
    for k, (w, h, d) in enumerate(((1.70, .16, 1.10), (1.40, .32, .84), (1.14, .48, .62))):
        s.box(q + [0, h / 2 + .02, .30 - .14 * k - .10], (w, h, d), 'step' if k % 2 else 'stepB', bevel=.02, bone='House')
    s.box(q + [0, .98, -.08], (.92, .98, .60), 'oak', bevel=.012, bone='House'); [s.box(q + [x, .98, .22], (.09, 1.02, .09), 'lac', bevel=.01, bone='House') for x in (-.44, .44)]; [s.box(q + [x, .92, .232], (.33, .74, .03), 'lac', bevel=.01, bone='House') for x in (-.18, .18)]; [s.box(q + [x + .055 * j, .98, .255], (.016, .56, .012), 'gold', bone='House') for x in (-.18, .18) for j in (-1, 0, 1)]; s.box(q + [0, 1.44, .22], (1.02, .10, .10), 'lac', bevel=.01, bone='House')
    P = [(-1.0, .12), (-.72, .10), (-.40, .24), (0, .56), (.40, .24), (.72, .10), (1.0, .12)]
    for a, b in zip(P[:-1], P[1:]):     # a roof that sweeps up at the ends
        s.sheet(lambda u, v, a=a, b=b: q + vec(lerp(a[0], b[0], u), 1.46 + lerp(a[1], b[1], u) - (.02 if 0 < v < 1 else 0), lerp(-.60, .62, v)), 1, 3, .05, 'roof', bone='House')
    s.tube([q + [0, 2.05, -.66], q + [0, 2.03, 0], q + [0, 2.05, .70]], [.055, .05, .06], 'gold', n=7, bone='House'); [s.spike(q + [x * .98, 1.60, z], q + [x * 1.18, 1.80, z * 1.05], .05, 'gold', n=5, steps=2, bone='House', curl=(0, -.04, 0)) for x in (-1, 1) for z in (-.56, .58)]
    b = q + vec(0, 1.42, .50); s.bone('Bell', b, 'House'); s.tube([b + [0, .62, 0], b + [0, -.52, 0]], .022, 'rope', n=5, bone='Bell'); s.blob(b + [0, -.06, 0], .080, 'bell', n=10, k=6, bone='Bell'); s.box(b + [0, -.10, 0], (.13, .016, .03), 'dark', bone='Bell'); s.loft([(b + [0, -.52, 0], .03, .03), (b + [0, -.68, 0], .055, .055)], 'rope', n=7, bone='Bell')
    # the gate she comes in by: two posts, a lintel, a rope as thick as an arm with folded papers on it
    g = vec(0, 0, 1.70); s.bone('Gate', g)
    for x in (-1, 1):
        s.tube([g + [x * 1.22, 0, 0], g + [x * 1.10, 2.35, 0]], [.105, .085], 'lac', n=9, bone='Gate'); s.loft([(g + [x * 1.22, 0, 0], .17, .17), (g + [x * 1.21, .16, 0], .15, .15), (g + [x * 1.21, .20, 0], .11, .11)], 'dark', n=9, bone='Gate')
    s.box(g + [0, 2.02, 0], (2.44, .13, .11), 'lac', bevel=.015, bone='Gate'); s.tube(bend([g + [-1.55, 2.52, 0], g + [-.8, 2.40, 0], g + [.8, 2.40, 0], g + [1.55, 2.52, 0]], 8), [.095] * 9 if False else .095, 'dark', n=6, flat=(1.0, 1.0), bone='Gate'); s.tube(bend([g + [-1.50, 2.40, 0], g + [-.8, 2.30, 0], g + [.8, 2.30, 0], g + [1.50, 2.40, 0]], 8), .075, 'lac', n=6, bone='Gate'); s.box(g + [0, 2.18, .02], (.26, .30, .06), 'gold', bevel=.01, bone='Gate')
    R = bend([g + [-1.12, 1.90, .06], g + [-.5, 1.70, .08], g + [.5, 1.70, .08], g + [1.12, 1.90, .06]], 12); s.tube(R, even([.045, .085, .085, .045]), 'rope', n=8, bone='Gate')
    for i in range(4):
        n = 'Paper%d' % i; c = curve([(k / (len(R) - 1), p) for k, p in enumerate(R)], .2 + .2 * i); s.bone(n, c, 'Gate'); y = -.06
        for j in range(4):
            s.box(c + [.030 * (-1) ** j, y - .055, .01], (.085, .12, .008), 'fold', rot=(0, 0, 18 * (-1) ** j), bone=n); y -= .095
    # three lanterns of stone; each window waits for its flame
    for i, (x, z) in enumerate(((-1.45, .95), (1.45, .30), (-1.35, -.75))):
        n = 'Lamp%d' % i; c = vec(x, 0, z); s.bone(n, c); s.loft([(c, .24, .24), (c + [0, .10, 0], .22, .22), (c + [0, .14, 0], .10, .10), (c + [0, .70, 0], .085, .085), (c + [0, .76, 0], .19, .19), (c + [0, .84, 0], .20, .20)], 'step', n=6, bone=n); [s.box(c + euler(0, 60 * k, 0) @ vec(.145, 1.0, 0), (.045, .32, .06), 'stepB', rot=(0, 60 * k, 0), bone=n) for k in range(6)]; s.loft([(c + [0, 1.15, 0], .34, .34), (c + [0, 1.22, 0], .28, .28), (c + [0, 1.40, 0], .10, .10), (c + [0, 1.48, 0], .07, .07), (c + [0, 1.56, 0], .02, .02)], 'step', n=6, bone=n); s.blob(c + [.10, .20, .16], (.12, .07, .10), 'moss', n=7, k=4, bone=n)
        f = 'Wick%d' % i; s.bone(f, c + [0, .86, 0], n); s.loft([(c + [0, .86, 0], .105, .105), (c + [0, 1.14, 0], .105, .105)], 'paper', n=6, bone=f)
    for i, (x, z, h, m) in enumerate(((-2.05, -1.55, 2.5, 'mapleA'), (2.0, -1.25, 2.8, 'mapleB'), (2.15, 1.15, 1.9, 'mapleA'))):         # maples, turned
        n = 'Tree%d' % i; c = vec(x, 0, z); s.bone(n, c); s.tube(bend([c, c + [.10, h * .3, .06], c + [-.08, h * .55, 0], c + [.10, h * .8, .05]], 6), even([.14, .10, .08, .03]), 'bark', n=7, bone=n); [s.tube([c + [0, h * q, 0], c + [d * .55, h * (q + .20), .15 * d]], [.05, .02], 'bark', n=5, bone=n) for q, d in ((.42, 1), (.55, -1))]; g_ = 'Crown%d' % i; s.bone(g_, c + [0, h * .5, 0], n)
        for k in range(7):
            a = k * 2.4; r_ = .62 * math.sqrt((k + .4) / 7); s.blob(c + [math.sin(a) * r_, h * (.74 + .10 * (k % 3)), math.cos(a) * r_ * .9], (.46, .28, .42), m, n=8, k=5, bone=g_)
    for i in range(22):
        a, r_ = rng.uniform(0, TAU), rng.uniform(.8, 2.15); s.slab([(0, .06), (.05, 0), (0, -.06), (-.05, 0)], .006, 'mapleA' if i % 2 else 'mapleB', c=(math.sin(a) * r_, .085, math.cos(a) * r_), rot=(88, rng.uniform(0, 360), 0), bone='Ground')
    return s


def band():
    """A ring of wildfire, a metre across, flat: tongues all round it blown back the way it turns."""
    s = Sculpt('Band'); s.paint('fire', 'glow', C(1, .54, .12), hot=C(1, .97, .62), cool=C(.96, .18, .03)); s.ringtube((0, 0, 0), .50, .040, 'fire', n=26, k=5, rot=(90, 0, 0))
    for i in range(22):
        a = TAU * i / 22; d = vec(math.sin(a), 0, math.cos(a)); g = vec(math.cos(a), 0, -math.sin(a)); s.spike(d * .50, d * (.60 + .06 * (i % 2)) + g * -.17 + [0, .06 * (-1) ** i, 0], .050, 'fire', n=4, steps=2, curl=tuple(d * -.03))
    return s


def make(shelf):
    shelf.put(fox(), tall=2.30, texels=256, reel=oath); shelf.put(shrine(), texels=384); shelf.put(band(), texels=64, ground=None)


def sounds(desk):
    whoosh = lambda d, k=1: moving(d, [(0, 250 * k), (.4, 900 * k), (1, 200 * k)], [(0, 1200 * k), (.4, 6000), (1, 900 * k)]) * env(d, (0, 0), (d * .35, 1), (d, 0))
    desk.put('Lamp', lay((0, whoosh(.45), .8), (.05, bell(880, 1.4, (1, 2.0, 3.01, 4.2), half=.35), .5)), .14); desk.put('Bell', room(lay((0, bell(415, 2.6, (1, 2.0, 2.7, 4.1, 5.4), half=.8), 1), (0, bell(830, 1.0, (1, 1.51), half=.1), .3)), 1.6, .35), .15)
    desk.put('Bark', room(lay((0, throat(.18, [(0, 480), (.3, 760), (1, 420)], 'ah', breath=.4, growl=.3, size=.7) * env(.18, (0, 0), (.02, 1), (.18, 0)), 1), (.26, throat(.95, [(0, 520), (.25, 900), (.6, 860), (1, 380)], 'ah', to='oo', breath=.35, growl=.25, size=.7) * env(.95, (0, 0), (.05, 1), (.7, .8), (.95, 0)), 1)), .9, .3))
    desk.put('Ring', lay((0, whoosh(.7, 1.2), 1), (0, tone(.7, (0, 220), (.4, 660), (1, 440), shape='saw') * env(.7, (0, 0), (.2, .16), (.7, 0)), 1))); desk.put('Sworn', room(lay(*[(.14 * i, lay((0, thump(.4, 90 + 12 * i, .08), 1), (0, bell(520 * 1.26 ** i, 1.6, (1, 2.0, 2.9, 4.1), half=.4), .7), (0, whoosh(.3), .8)), .7 + .15 * i) for i in range(3)], (.42, moving(1.4, [(0, 300), (1, 90)], [(0, 7000), (1, 800)]) * env(1.4, (0, 1), (1.4, 0)), .9)), 1.0, .3), .22)
    desk.put('Puff', moving(.35, [(0, 900), (1, 300)], [(0, 6000), (1, 1500)]) * env(.35, (0, 0), (.05, 1), (.35, 0)), .11); desk.put('Leaves', moving(1.8, [(0, 1800), (.5, 2600), (1, 1500)], [(0, 7000), (.5, 9500), (1, 6000)]) * env(1.8, (0, 0), (.6, 1), (1.8, 0)) * (1 + .5 * np.sin(span(1.8) * 41)), .12)
