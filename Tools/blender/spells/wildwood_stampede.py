"""Wildwood Stampede. A field gate, with a wood behind it, and a road sign to say what the wood does. An oak with horns, pines in skirts, birches with legs
like ostriches; and one seedling in a pot, who's coming too."""
from psxkit.shop import *

NAME = 'WildwoodStampede'
SIX = {'FL': (-35, 1), 'FR': (35, 1), 'ML': (-92, 1), 'MR': (92, 1), 'BL': (-146, 1), 'BR': (146, 1)}


def tree(name, seed):
    s = Sculpt(name); s.about = True; s.crease = 50; s.paint('bark', 'wood', C(.42, .29, .20)); s.paint('barkB', 'wood', C(.30, .20, .15)); s.paint('leafA', 'leaf', C(.20, .48, .20), color2=C(.46, .70, .26)); s.paint('leafB', 'leaf', C(.14, .36, .18), color2=C(.32, .56, .24)); s.paint('mass', 'foliage', C(.16, .38, .18)); s.paint('eye', 'glow', C(1, .78, .20), hot=C(1, 1, .70), cool=C(.98, .52, .10)); s.paint('dark', 'plain', C(.07, .05, .05), edge=0.); s.paint('horn', 'wood', C(.80, .66, .46)); s.paint('soil', 'plain', C(.26, .18, .13)); s.paint('acorn', 'plain', C(.80, .56, .24)); return s, np.random.RandomState(seed)


def rooted(s, legs, hip, knee, tip, fat, mat='bark'):
    """The bits it runs on. hip, knee, tip: (how far out, how high)."""
    for g, (deg, w) in legs.items():
        a = math.radians(deg); o = vec(-math.sin(a), 0, -math.cos(a)); P = [o * r + [0, y, 0] for r, y in (hip, knee, tip)]; G = ['Leg' + g, 'Shin' + g, 'Foot' + g]; [s.bone(b, tuple(p), u) for b, p, u in zip(G, P, ('Hips', G[0], G[1]))]; q = bend([o * hip[0] * .4 + [0, hip[1] + .06, 0]] + P, 10); s.tube(q, [fat * (1.15 - .85 * i / (len(q) - 1)) * (1 + .10 * math.sin(i * 2.6 + deg)) for i in range(len(q))], mat, n=7, bone=chain(P, G, soft=.25, root='Hips')); e = P[2]; side = vec(o[2], 0, -o[0])
        for d in (-1, .1, 1): s.tube([e + [0, .02, 0], e + o * .07 + side * d * .06 + [0, .010, 0], e + o * .15 + side * d * .13 + [0, .012, 0]], [fat * .32, fat * .24, .006], mat, n=5, bone=G[2])


def leafy(s, rng, c, r, n, bone, mats=('leafA', 'leafB'), size=.17, flat=1.):
    c = vec(*c); s.blob(c, (r * .86, r * .78 * flat, r * .86), 'mass', n=9, k=6, bone=bone)
    for k in range(n):
        y = 1 - 2 * (k + .5) / n; a = k * 2.39996 + r; d = vec(math.cos(a) * math.sqrt(1 - y * y), y, math.sin(a) * math.sqrt(1 - y * y)); w = np.cross(d, rng.normal(size=3)); w /= np.linalg.norm(w); L = size * rng.uniform(.8, 1.25); s.sheet(lambda u, v, d=d, w=w, L=L: c + d * vec(1, flat, 1) * r * .72 + (d * .75 + np.cross(d, w) * .7) * L * v + w * (u - .5) * L * .72 * math.sin(math.pi * min(1, .14 + .84 * v)), 1, 3, .010, mats[k % 2], bone=bone)


def face(s, y, z, x, r, tilt=0.):
    """Two knots in the bark with something behind them. The joint's at their height, so they shut to a line."""
    s.bone('Eyes', (0, y, z), 'Trunk'); s.bone('Mouth', (0, y - r * 3.1, z), 'Trunk')
    for sd in (1, -1):
        c = vec(sd * x, y, z + abs(x) * .28); E = [c + [r * 1.32 * math.cos(b), r * 1.05 * math.sin(b), 0] for b in np.linspace(0, TAU, 13)]; s.tube(E, r * .26, 'bark', n=5, bone='Trunk'); s.slab([(math.cos(b) * r * 1.1, math.sin(b) * r * .82) for b in np.linspace(0, TAU, 13)[:-1]], .012, 'dark', c=tuple(c + [0, 0, .006]), bone='Trunk'); s.slab([(math.cos(b) * r * .98, math.sin(b) * r * .78) for b in np.linspace(0, TAU, 13)[:-1]], .014, 'eye', c=tuple(c - [0, 0, .012]), bone='Eyes'); s.slab([(math.cos(b) * r * .30, math.sin(b) * r * .52) for b in np.linspace(0, TAU, 9)[:-1]], .012, 'dark', c=tuple(c + [-sd * r * .22, 0, -.022]), bone='Eyes')
        s.tube([c + [-sd * r * 1.5, r * (.75 - tilt), -.03], c + [0, r * 1.25, -.05], c + [sd * r * 1.6, r * (1.15 + tilt * .6), -.02]], [r * .22, r * .42, r * .16], 'barkB', n=6, bone='Trunk')
    m = vec(0, y - r * 3.1, z - .005); s.slab([(-r * 1.5, .10 * r), (-r * .7, r * .34), (0, r * .20), (r * .8, r * .36), (r * 1.5, .06 * r), (r * .7, -r * .30), (0, -r * .16), (-r * .8, -r * .32)], .022, 'dark', c=tuple(m), bone='Mouth')


def oak():
    s, rng = tree('Oak', 4)
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, .66, 0)), ('Trunk', 'Hips', (0, .78, 0)), ('Crown', 'Trunk', (0, 1.66, 0))): s.bone(n, at, up)
    rooted(s, SIX, (.20, .66), (.52, .56), (.66, .025), .135); nw = chain([(0, .6, 0), (0, .9, 0), (0, 1.75, 0)], ['Hips', 'Trunk', 'Crown'], soft=.3); lump = lambda y, r: [vec(math.sin(a) * r * (1 + .07 * math.sin(5 * a + y * 3)), y, math.cos(a) * r * (1 + .07 * math.sin(5 * a + y * 3))) for a in np.linspace(0, TAU, 17)[:-1]]; s.rings([lump(y, r) for y, r in ((.52, .16), (.60, .32), (.74, .345), (.95, .30), (1.2, .275), (1.45, .29), (1.62, .33), (1.76, .24))], 'bark', bone=nw); face(s, 1.22, -.300, .125, .072, .35)
    for P, r in (([(0, 1.6, 0), (.10, 2.0, .08), (-.02, 2.5, .10)], (.20, .15, .06)), ([(.12, 1.6, .05), (.50, 1.95, .16), (.82, 2.25, .10)], (.16, .11, .04)), ([(-.12, 1.6, .05), (-.52, 1.92, .16), (-.80, 2.28, .12)], (.16, .11, .04))): s.tube(bend(P, 6), even(list(r)), 'bark', n=8, bone='Crown')
    for x in (1, -1):                    # a pair of boughs with nothing on them, in front
        P = bend([(x * .20, 1.62, -.08), (x * .62, 1.66, -.22), (x * .86, 1.80, -.52), (x * .78, 2.06, -.80), (x * .66, 2.24, -.90)], 11); s.tube(P[:8], even([.145, .125, .105, .085]), 'bark', n=8, bone='Crown'); s.tube(P[7:], even([.085, .060, .012]), 'horn', n=8, bone='Crown'); [s.tube([P[i], P[i] + [x * .07, .10, .03], P[i] + [x * .10, .20, -.02]], [.030, .020, .006], 'bark', n=5, bone='Crown') for i in (3, 6)]
    for c, r, n in (((0, 2.55, .12), .50, 40), ((.62, 2.32, .20), .44, 34), ((-.62, 2.34, .22), .44, 34), ((.30, 2.80, .20), .36, 26), ((-.34, 2.84, .16), .36, 26), ((.0, 2.36, .56), .46, 32), ((0, 2.18, -.18), .30, 22), ((.98, 2.40, .14), .28, 20), ((-.98, 2.42, .16), .28, 20)): leafy(s, rng, c, r, n, 'Crown')
    for k in range(14):
        a = rng.uniform(0, TAU); p = vec(math.sin(a) * rng.uniform(.3, .8), rng.uniform(2.02, 2.2), .15 + math.cos(a) * .45); s.tube([p + [0, .24, 0], p], .006, 'bark', n=3, bone='Crown'); s.blob(p - [0, .02, 0], (.030, .042, .030), 'acorn', n=7, k=4, bone='Crown'); s.blob(p + [0, .012, 0], (.034, .020, .034), 'barkB', n=7, k=3, bone='Crown')
    s.blob((.30, 1.02, .10), (.05, .07, .09), 'leafB', n=7, k=4, bone='Trunk'); [s.blob((math.sin(a) * .33, .72 + .05 * math.sin(a * 3), math.cos(a) * .33), (.10, .05, .08), 'mass', n=7, k=4, bone='Hips') for a in (.6, 2.4, 4.0)]; return s


def pine():
    s, rng = tree('Pine', 7); s.paint('needle', 'leaf', C(.10, .34, .30), color2=C(.22, .56, .42)); s.paint('needleB', 'leaf', C(.08, .28, .26), color2=C(.18, .48, .38))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, .60, 0)), ('Trunk', 'Hips', (0, .70, 0)), ('Tier0', 'Trunk', (0, 1.22, 0)), ('Tier1', 'Tier0', (0, 1.62, 0)), ('Tier2', 'Tier1', (0, 2.02, 0)), ('Tier3', 'Tier2', (0, 2.42, 0))): s.bone(n, at, up)
    rooted(s, {g: SIX[g] for g in ('FL', 'FR', 'BL', 'BR')}, (.12, .60), (.36, .52), (.46, .025), .090); s.tube([(0, .50, 0), (0, .62, 0), (0, .9, 0), (0, 1.3, 0), (0, 2.0, 0), (0, 2.7, 0)], [.10, .185, .165, .14, .09, .03], 'bark', n=11, bone=chain([(0, .5, 0), (0, .7, 0), (0, 1.22, 0), (0, 1.62, 0), (0, 2.02, 0), (0, 2.6, 0)], ['Hips', 'Trunk', 'Tier0', 'Tier1', 'Tier2'], soft=.3)); face(s, 1.00, -.165, .074, .046, .1)
    for j, (y0, y1, r, m) in enumerate(((1.18, 1.72, .72, 15), (1.56, 2.10, .60, 13), (1.96, 2.46, .46, 11), (2.36, 2.98, .32, 9))):
        ring = lambda v, k=0., y0=y0, y1=y1, r=r, m=m: [vec(math.sin(a) * rr, lerp(y1, y0, v) - .10 * v * v * (.5 + .5 * math.cos(m * a)) + k, math.cos(a) * rr) for a in np.linspace(0, TAU, 2 * m + 1)[:-1] for rr in (r * (.06 + .94 * v ** .85) * (1 + .13 * v * math.cos(m * a)),)]; s.rings([ring(0), ring(.35), ring(.7), ring(1.), ring(.96, .05), ring(.4, .02)], ['needle', 'needleB', 'needle', 'needleB', 'needleB'] if j % 2 else ['needleB', 'needle', 'needleB', 'needleB', 'needleB'], cap1=False, bone='Tier%d' % j)
        for k in range(m): a = TAU * k / m; d = vec(math.sin(a), 0, math.cos(a)); w = vec(math.cos(a), 0, -math.sin(a)); q = d * r * 1.04 + [0, y0 - .06, 0]; s.sheet(lambda u, v, q=q, d=d, w=w: q + d * .14 * v - vec(0, .09 * v * v, 0) + w * (u - .5) * .15 * (1 - .9 * v), 1, 2, .012, 'needle', bone='Tier%d' % j)
        s.blob((0, y0 + .14, 0), (r * .66, .10, r * .66), 'needleB', n=11, k=4, bone='Tier%d' % j)
        if j < 3: [s.tube([(math.sin(a) * r * .72, y0 + .04, math.cos(a) * r * .72), (math.sin(a) * r * .74, y0 - .15, math.cos(a) * r * .74)], [.034, .018], 'acorn', n=7, bone='Tier%d' % j) for a in (.9 + j, 2.9 + j, 5.0 + j)]
    return s


def birch():
    s, rng = tree('Birch', 11); s.paint('white', 'wood', C(.92, .90, .84)); s.paint('gold', 'leaf', C(.62, .72, .22), color2=C(.92, .84, .36)); s.paint('lime', 'leaf', C(.48, .66, .22), color2=C(.76, .84, .34)); s.paint('mass', 'foliage', C(.50, .62, .24))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, .92, 0)), ('Trunk', 'Hips', (0, 1.02, 0)), ('Crown', 'Trunk', (0, 1.86, 0))): s.bone(n, at, up)
    rooted(s, {g: SIX[g] for g in ('ML', 'MR')} | {'BB': (180, 1)}, (.08, .92), (.22, .60), (.24, .025), .070, 'white'); P = bend([(0, .84, 0), (.01, 1.2, -.02), (-.02, 1.6, .02), (.02, 2.1, 0), (0, 2.55, .03)], 12); s.tube(P, even([.10, .115, .10, .085, .070, .045, .02]), 'white', n=10, bone=chain([(0, .84, 0), (0, 1.1, 0), (0, 1.95, 0)], ['Hips', 'Trunk', 'Crown'], soft=.3)); face(s, 1.42, -.098, .052, .036, .0)
    for k in range(13): y = .98 + .085 * k; a = rng.uniform(-2.6, 2.6) + (math.pi if abs(y - 1.38) > .14 else 0) * (k % 2); s.sheet(lambda u, v, y=y, a=a: vec(math.sin(a + (u - .5) * 1.1) * -.112 * (1 - .16 * (y - 1)), y + (v - .5) * .026 * math.sin(math.pi * (.1 + .8 * u)), -math.cos(a + (u - .5) * 1.1) * .112 * (1 - .16 * (y - 1))), 4, 1, .006, 'dark', bone='Trunk')
    for i, (a, L, h) in enumerate(((.4, .42, 1.95), (2.3, .46, 2.05), (4.2, .44, 2.12), (5.5, .36, 2.28), (1.4, .34, 2.34), (3.3, .32, 2.42))): d = vec(math.sin(a), 0, math.cos(a)); q = vec(0, h, 0); s.tube([q, q + d * L * .6 + [0, .22, 0], q + d * L + [0, .16, 0]], [.035, .024, .010], 'white', n=6, bone='Crown'); leafy(s, rng, q + d * L * .9 + [0, .17, 0], .25, 18, 'Crown', ('gold', 'lime'), .13); [s.tube([q + d * L * .95 + w, q + d * (L + .10) + w * 1.6 - [0, .22, 0], q + d * (L + .10) + w * 1.8 - [0, .46, 0]], [.040, .036, .008], ('gold', 'lime')[j % 2], n=5, flat=(1, .5), bone='Crown') for j, w in enumerate((vec(d[2], 0, -d[0]) * .13, vec(d[2], 0, -d[0]) * -.13, d * .06))]
    leafy(s, rng, (0, 2.62, .02), .30, 26, 'Crown', ('gold', 'lime'), .14); return s


def seedling():
    s, rng = tree('Seedling', 2); s.paint('clay', 'glaze', C(.86, .44, .26)); s.paint('band', 'glaze', C(.98, .86, .62)); s.paint('sprout', 'plain', C(.54, .70, .28)); s.paint('new', 'leaf', C(.42, .72, .24), color2=C(.80, .92, .42)); s.bone('Bob', (0, 0, 0)); s.bone('Hips', (0, .10, 0), 'Bob'); s.bone('Trunk', (0, .28, 0), 'Hips'); s.bone('Crown', (0, .56, 0), 'Trunk')
    s.lathe([(.10, .0), (.155, .22), (.185, .225), (.190, .285), (.160, .290), (.150, .262), (.002, .262)], 'clay', n=16, bone='Hips'); s.lathe([(.136, .12), (.142, .12), (.150, .155), (.143, .155)], 'band', n=16, cap0=False, cap1=False, bone='Hips'); s.blob((0, .262, 0), (.148, .028, .148), 'soil', n=12, k=4, bone='Hips'); s.tube([(0, .25, 0), (0, .34, -.01), (0, .46, -.005), (0, .58, 0)], [.050, .066, .064, .030], 'sprout', n=10, bone=chain([(0, .28, 0), (0, .42, 0), (0, .60, 0)], ['Trunk', 'Crown'], soft=.3)); face(s, .445, -.066, .036, .026, -.1)
    for k in range(5): a = TAU * k / 5 + .3; d = vec(math.sin(a), .75, math.cos(a)); w = vec(math.cos(a), 0, -math.sin(a)); s.bone('Leaf%d' % k, (0, .58, 0), 'Crown'); s.sheet(lambda u, v, d=d, w=w: vec(0, .575, 0) + d * .26 * v - vec(0, .16 * v * v, 0) + w * (u - .5) * .15 * math.sin(math.pi * min(1, .08 + .90 * v)), 2, 5, .010, 'new', bone='Leaf%d' % k)
    s.sheet(lambda u, v: vec((u - .5) * .10 * math.sin(math.pi * min(1, .1 + .88 * v)), .57 + .20 * v, .02 * math.sin(v * 3)), 2, 4, .010, 'new', bone='Crown'); return s


def running(legs, reach, lift, sway, secs, extra=()):
    def reel(s):
        G = {g: ('Leg' + g, 'Shin' + g, 'Foot' + g) for g in legs}; top = ['Tier0'] if 'Tier0' in s.bones else ['Crown']; r = Reel(s, dict(Rooted=3.2, Up=1.7, Strain=2.2, Run=secs, **dict(extra)), loops=('Rooted', 'Strain', 'Run'), legs=G)
        c = r['Rooted']; c.w('Trunk', rz=(1.4, 1)); [c.w(b, rz=(2.6, 1, .12), rx=(1.6, 1, .3)) for b in top]
        u = r['Up']
        for k, g in enumerate(legs): a = .06 + .10 * k; u.foot(g, [(0, (0, -.02, 0)), (a, (0, -.02, 0)), (a + .10, (0, lift * 1.4, .05)), (a + .20, (0, 0, 0))])
        u.k('Hips', rz=[(0, 0)] + [(.12 + .10 * k, 5 * (-1) ** k) for k in range(len(legs))] + [(.80, 0)], rx=[(0, 0), (.4, 6), (.7, -6), (.84, 2), (1, 0)]); [u.k(b, rz=[(.70, 0)] + [(.74 + .03 * k, 7 * (-1) ** k * (1 - k / 9)) for k in range(8)] + [(1, 0)]) for b in top]
        w = r['Strain']; w.k('Hips', rx=13, z=.06); w.w('Hips', rz=(3, 2), y=(.020, 2)); [w.w(b, rx=(5, 2, .2), rz=(3, 1)) for b in top]
        for k, g in enumerate(legs): a = (k * .37) % .8; w.foot(g, [(0, (0, 0, 0)), (a, (0, 0, 0)), (a + .07, (0, lift * .6, .06)), (a + .14, (0, 0, .03)), (min(.999, a + .19), (0, 0, 0)), (1, (0, 0, 0))])
        n = r['Run']; N = 10
        for k, g in enumerate(legs):
            path = []
            for j in range(N + 1):
                ph = (j / N + (.5 if k % 3 in (1, 2) and len(legs) != 6 or len(legs) == 6 and g in ('FL', 'MR', 'BL') else 0) + (.12 if g[0] == 'B' else 0)) % 1; path.append((j / N, (0, 0, lerp(reach, -reach, ph / .5)) if ph < .5 else (0, lift * math.sin(math.pi * (ph - .5) / .5), lerp(-reach, reach, (1 - math.cos(math.pi * (ph - .5) / .5)) / 2))))
            n.foot(g, path)
        n.k('Hips', rx=14); n.w('Hips', y=(.075, 2), rz=(4, 1), ry=(6, 1, .2)); n.w('Trunk', rx=(5, 2, .15)); [n.w(b, rx=(-sway, 2, .28), rz=(5, 1, .3)) for b in top]
        if 'Tier0' in s.bones: [n.w('Tier%d' % i, rx=(-sway * .8, 2, .30 + .06 * i)) for i in (1, 2, 3)]
        if 'Paw' in dict(extra):         # it's somebody's idea of a bull
            p = r['Paw']; p.foot('FR', [(0, (0, 0, 0)), (.10, (0, .16, .20)), (.18, (0, .02, .22)), (.32, (0, .01, -.22)), (.40, (0, .16, .16)), (.47, (0, .02, .22)), (.62, (0, .01, -.24)), (.72, (0, .08, 0)), (.80, (0, 0, 0))]); p.k('Hips', rx=[(0, 0), (.10, 10), (.62, 15), (.80, 13), (1, 13)], z=[(0, 0), (.8, 0), (1, .06)]); p.k('Trunk', rx=[(0, 0), (.14, 12), (.62, 14), (.84, 4), (1, 0)], ry=[(.2, 0), (.3, 7), (.45, -7), (.6, 0)])
        return r
    return reel


def hopping(s):
    r = Reel(s, dict(Rooted=3.2, Hop=.44, Paw=1.4, Puff=1.6, Kick=.9), loops=('Rooted', 'Hop', 'Puff'), flies=True, springs=[(['Leaf%d' % k], (.12, .16, .003)) for k in range(5)]); r['Rooted'].w('Crown', rz=(5, 1)); r['Rooted'].w('Trunk', rz=(2, 1, .1)); h = r['Hop']; h.k('Bob', y=[(0, 0), (.14, 0), (.5, .24), (.86, 0), (1, 0)]); h.k('Hips', rx=[(0, 0), (.14, 12), (.5, 14), (.86, -8), (1, 0)], sy=[(0, .92), (.14, .92), (.30, 1.08), (.7, 1.04), (.92, .88), (1, .92)], sx=[(0, 1.05), (.3, .95), (.92, 1.06), (1, 1.05)], sz=[(0, 1.05), (.3, .95), (.92, 1.06), (1, 1.05)])
    p = r['Paw']; p.k('Hips', rx=[(0, 0), (.12, 16), (.24, 10), (.36, 18), (.50, 10), (.62, 18), (.80, 12), (1, 12)], z=[(0, 0), (.10, .10), (.24, -.10), (.34, .10), (.50, -.10), (.60, .10), (.80, 0), (1, 0)], y=[(0, 0), (.06, .06), (.12, 0), (.27, .06), (.36, 0), (.54, .06), (.62, 0)]); p.k('Trunk', rx=[(0, 0), (.2, 14), (1, 12)]); u = r['Puff']; u.w('Hips', sy=(.06, 3), rx=(3, 3, .2)); u.w('Crown', rx=(10, 3, .1)); u.k('Trunk', rx=16); k = r['Kick']; k.k('Bob', y=[(0, 0), (.16, 0), (.40, .20), (.52, .16), (.74, 0)], z=[(0, .0), (.16, -.10), (.44, .30), (.52, .28), (.80, 0)]); k.k('Hips', rx=[(0, 0), (.16, 16), (.44, -52), (.56, -40), (.76, 6), (.9, 0)]); return r


def field():
    """x right, z ahead. The fence goes round the front of it at 1.15; the gate's in the middle."""
    s = Sculpt('Field'); s.crease = 44; rng = np.random.RandomState(21); s.paint('grass', 'foliage', C(.44, .60, .26)); s.paint('mud', 'plain', C(.42, .31, .21), brush=.12); s.paint('oak', 'wood', C(.58, .46, .34)); s.paint('dark', 'wood', C(.40, .30, .22)); s.paint('iron', 'metal', C(.30, .30, .34)); s.paint('blade', 'leaf', C(.36, .58, .22), color2=C(.66, .78, .36)); s.paint('red', 'glaze', C(.86, .12, .14)); s.paint('white', 'glaze', C(.97, .97, .95)); s.paint('black', 'plain', C(.08, .08, .10), edge=0.); s.paint('daisy', 'plain', C(1, 1, .96)); s.paint('gold', 'plain', C(1, .82, .26)); s.paint('moss', 'foliage', C(.36, .52, .26)); s.bone('Floor', (0, 0, 0)); edge = lambda a: 1 + .035 * math.sin(5 * a) + .025 * math.sin(8 * a + 1)
    s.rings([[vec(math.sin(a) * r * edge(a), y, math.cos(a) * r * .96 * edge(a)) for a in np.linspace(0, TAU, 41)[:-1]] for r, y in ((2.80, -.03), (2.68, .05), (1.4, .07), (.02, .075))], 'grass', cap0=False, bone='Floor'); s.slab([(math.sin(a) * (.62 + .10 * math.sin(3 * a)) * (1 + .5 * max(0, math.cos(a))), math.cos(a) * (.80 + .08 * math.sin(4 * a + 1))) for a in np.linspace(0, TAU, 25)[:-1]][::-1], .02, 'mud', c=(0, .072, 1.45), rot=(90, 0, 0), bone='Floor')
    def bar(a, b, r, m, bone): a, b = vec(*a), vec(*b); s.tube([a, lerp(a, b, .5) + [0, rng.uniform(-.012, .012), 0], b], [r, r * 1.06, r * .95], m, n=6, flat=(1, .62), bone=bone)
    X = [(-2.42, .25), (-2.05, .80), (-1.45, 1.10), (-.84, 1.18)]
    for sg in (-1, 1):
        P = [vec(-sg * x, 0, z) for x, z in X]
        for i, p in enumerate(P):
            H = .92 if i < 3 else 1.22; w = .055 if i < 3 else .085; s.loft([((p[0], -.02, p[2]), w, w), ((p[0], .5, p[2]), w * 1.03, w * 1.03), ((p[0], H, p[2]), w * .95, w * .95), ((p[0], H + .05, p[2]), w * .4, w * .4)], 'dark' if i == 3 else 'oak', n=8, bone='Floor'); s.blob((p[0] + .03, H * .9, p[2] + .02), (.05, .025, .05), 'moss', n=7, k=3, bone='Floor')
        for i in range(3): [bar(P[i] + [0, y + rng.uniform(-.02, .02), .05], P[i + 1] + [0, y + rng.uniform(-.02, .02), .05], .045, 'oak', 'Floor') for y in (.30, .55, .80)]
        g = 'Gate' + ('R' if sg > 0 else 'L'); h = vec(sg * .76, .10, 1.18); s.bone(g, h); [bar((sg * .74, y, 1.18), (sg * .03, y - .01, 1.18), .040, 'oak', g) for y in (.24, .42, .60, .78, .98)]; bar((sg * .72, .20, 1.212), (sg * .06, .96, 1.212), .038, 'dark', g); [bar((sg * x, .16, 1.15), (sg * x, 1.06, 1.15), .046, 'oak', g) for x in (.72, .06)]; [s.box((sg * .74, y, 1.215), (.16, .035, .02), 'iron', bone=g) for y in (.42, .88)]
    s.bone('Latch', (.05, .80, 1.225), 'GateR'); s.box((-.02, .80, 1.232), (.24, .038, .024), 'iron', bevel=.004, bone='Latch'); s.tube([(.06, .80, 1.24), (.10, .80, 1.29), (.10, .74, 1.29)], .011, 'iron', n=5, bone='Latch'); s.box((-.08, .77, 1.225), (.05, .075, .030), 'iron', bone='GateL')
    # the sign: mind the trees
    q = vec(-1.42, 0, 1.92); s.bone('Sign', tuple(q)); s.tube([q, q + [0, 1.30, 0]], .034, 'white', n=8, bone='Sign'); [s.tube([q + [0, y, 0], q + [0, y + .12, 0]], .0355, 'black', n=8, bone='Sign') for y in (.10, .36, .62)]; c = q + [0, 1.42, .045]; T = lambda r: [(0, r), (-.87 * r, -.5 * r), (.87 * r, -.5 * r)]; s.slab(T(.40), .026, 'red', c=tuple(c), bone='Sign'); s.slab(T(.27), .012, 'white', c=tuple(c + [0, -.004, .018]), bone='Sign'); k = c + [0, -.012, .028]; blot = lambda x, y, w, h, r=0: s.slab([(math.cos(b) * w * math.cos(r) - math.sin(b) * h * math.sin(r), math.cos(b) * w * math.sin(r) + math.sin(b) * h * math.cos(r)) for b in np.linspace(0, TAU, 11)[:-1]], .008, 'black', c=tuple(k + [x, y, 0]), bone='Sign'); blot(.024, .058, .066, .050); blot(.055, .040, .034, .030); blot(-.018, .042, .036, .030); blot(.006, -.012, .014, .046, -.3); [blot(x, y, .042, .009, r) for x, y, r in ((.034, -.070, -.8), (.062, -.108, 1.2), (-.036, -.062, .5), (-.082, -.080, .2))]; [blot(-.12, y, .026, .005) for y in (.05, .015, -.02)]
    for j in range(70):
        a = rng.uniform(0, TAU); r = rng.uniform(1.5, 2.62) * edge(a); p = vec(math.sin(a) * r, .055, math.cos(a) * r * .96)
        if abs(p[0]) < .8 and p[2] > .6: continue
        for _ in range(4): b = rng.uniform(0, TAU); s.spike(p, p + [math.sin(b) * .05, rng.uniform(.09, .19), math.cos(b) * .05], .013, 'blade', n=3, steps=1, bone='Floor', flat=(1.4, .5))
        if j % 7 == 0: h = p + [0, .17, 0]; s.tube([p, h], .006, 'blade', n=3, bone='Floor'); [s.blob(h + [math.cos(b) * .030, 0, math.sin(b) * .030], (.020, .008, .020), 'daisy', n=5, k=3, bone='Floor') for b in np.linspace(0, TAU, 6)[:-1]]; s.blob(h + [0, .006, 0], .014, 'gold', n=6, k=3, bone='Floor')
    return s


def heap():
    """What a wood leaves on you. 1 is as far as it goes out."""
    s, rng = tree('Heap', 6); s.paint('gold', 'leaf', C(.70, .72, .22), color2=C(.94, .84, .36)); s.crease = 60
    for k in range(11): a = TAU * k / 11; r = .62 + .10 * math.sin(k * 2.1); s.blob((math.sin(a) * r, .08, math.cos(a) * r), (.26, .20 + .06 * math.sin(k * 1.7), .24), 'mass', n=9, k=5)
    for k in range(120):
        a = rng.uniform(0, TAU); r = rng.uniform(.34, .98); y = max(.02, .28 * math.cos((r - .62) * 3.6)) + rng.uniform(0, .04); p = vec(math.sin(a) * r, y, math.cos(a) * r); d = vec(rng.normal(), rng.uniform(0, .7), rng.normal()); d /= np.linalg.norm(d); w = np.cross(d, [0, 1, 0]); w /= np.linalg.norm(w) + 1e-9; s.sheet(lambda u, v, p=p, d=d, w=w: p + d * .17 * v + w * (u - .5) * .12 * math.sin(math.pi * min(1, .14 + .84 * v)), 1, 3, .010, ('leafA', 'gold', 'leafB')[k % 3])
    for a in (.5, 2.2, 3.9, 5.4): p = vec(math.sin(a) * .6, .12, math.cos(a) * .6); q = p + [math.sin(a + 1) * .30, .52, math.cos(a + 1) * .30]; s.tube([p, lerp(p, q, .5) + [.03, 0, 0], q], [.026, .018, .008], 'bark', n=5); s.tube([lerp(p, q, .5) + [.03, 0, 0], lerp(p, q, .7) + [.12, .10, -.05]], [.013, .005], 'bark', n=4)
    return s


def prints():
    s = Sculpt('Prints'); s.paint('mud', 'plain', C(.34, .25, .18), brush=.10); rng = np.random.RandomState(8)
    for k in range(13):
        p = vec(rng.uniform(-.95, .95), .006, -.85 + 1.7 * k / 12); y = rng.uniform(-.3, .3)
        for d in (-.5, 0, .5): a = y + d; s.slab([(0, 0), (.028, .05), (.016, .14), (0, .17), (-.016, .14), (-.028, .05)][::-1], .010, 'mud', c=tuple(p), rot=(90, math.degrees(a), 0))
    return s


def make(shelf):
    A = ('FL', 'FR', 'ML', 'MR', 'BL', 'BR'); shelf.put(oak(), texels=384, reel=running(A, .34, .24, 9, .56, dict(Paw=1.9).items())); shelf.put(pine(), texels=256, reel=running(('FL', 'FR', 'BL', 'BR'), .30, .22, 8, .50)); shelf.put(birch(), texels=256, reel=running(('ML', 'MR', 'BB'), .42, .34, 11, .54)); shelf.put(seedling(), texels=128, reel=hopping, ground=None); shelf.put(field(), texels=512, ground=None); shelf.put(heap(), texels=192, ground=None); shelf.put(prints(), texels=48, ground=None)


def sounds(desk):
    rng = np.random.RandomState(14); wood = lambda f=300, k=1.: lay((0, thump(.12, f, .022, 1.5), 1), (0, hiss(.02, f * 3, f * 12) * fall(.02, .005), .5 * k)); creak = lambda d, f0, f1: sum(np.sign(tone(d, (0, f0 * q), (1, f1 * q))) for q in (1, 1.51)) * moving(d, [(0, 300), (1, 500)], [(0, 1500), (1, 2600)]) * env(d, (0, 0), (.1 * d, 1), (.8 * d, .8), (d, 0)); hoo = lambda f: throat(.38, [(0, f), (.5, f * .97), (1, f * .9)], 'oo', breath=.2, size=.9) * env(.38, (0, 0), (.06, 1), (.38, 0)); desk.put('Wind', lay((0, moving(3.4, [(0, 200), (.5, 420), (1, 220)], [(0, 900), (.5, 2200), (1, 1000)]) * env(3.4, (0, 0), (1.2, .8), (3.4, 0)), .8), (.5, hoo(330), .5), (1.0, hoo(330), .4), (1.22, hoo(290), .5)), .08)
    desk.put('Eyes', lay(*[(t, lay((0, creak(.16, 160 + 30 * i, 240 + 40 * i), .6), (.06, wood(700 + 90 * i), .8)), 1) for i, t in enumerate((0, .28, .42, .52, .60, .67))]), .09); desk.put('Lean', lay((0, creak(1.1, 70, 120), 1), (.2, creak(.9, 96, 150), .7), (.0, hiss(1.1, 1200, 6000) * env(1.1, (0, 0), (.6, .4), (1.1, 0)), .5)), .11); desk.put('Roots', lay(*[(.02 + .16 * k, lay((0, thump(.2, 110 + 12 * (k % 3), .04, 2.0), 1), (.01, hiss(.12, 400, 2600) * fall(.12, .035), .7), (0, blip_(k), .4)), 1) for k in range(8)]), .13)
    desk.put('Paw', lay(*[(t, hiss(.26, 300, 2200) * env(.26, (0, 0), (.05, .6), (.2, 1), (.26, 0)), v) for t, v in ((.16, 1), (.72, 1))], (.0, wood(180), .6), (.56, wood(170), .6)), .10); desk.put('Snort', lay((0, moving(.5, [(0, 200), (1, 120)], [(0, 1800), (1, 700)]) * env(.5, (0, 0), (.04, 1), (.5, 0)), 1), (0, throat(.42, [(0, 74), (1, 56)], 'mm', breath=.6, size=2.) * env(.42, (0, 0), (.05, 1), (.42, 0)), .8)), .12); desk.put('Rattle', lay(*[(.075 * k + .01 * (k % 3), lay((0, wood(420), 1), (0, bell(1900, .08, (1, 1.7), half=.015), .4)), .5 + .5 * (k % 2)) for k in range(11)]), .09)
    desk.put('Burst', room(lay((0, thump(.5, 80, .10, 1.8), 1), (0, wood(260, 2), 1), (.03, wood(340, 2), .9), (.02, hiss(.35, 500, 5000) * fall(.35, .08), .7), (.12, creak(.3, 260, 420), .5)), .8, .3), .19); desk.put('Run', lay(*[(float(t), lay((0, thump(.16, float(f), .035, 1.6), 1), (0, hiss(.03, 700, 3400) * fall(.03, .008), .4)), float(v)) for t, f, v in zip(np.sort(rng.uniform(0, 3.5, 92)), rng.uniform(62, 150, 92), rng.uniform(.35, 1, 92))], (0, moving(3.7, [(0, 40), (1, 50)], [(0, 260), (.5, 420), (1, 200)]) * env(3.7, (0, 0), (.4, 1), (2.8, .9), (3.7, 0)), .8), (0, hiss(3.7, 1500, 7000) * env(3.7, (0, 0), (.4, .3), (3.0, .25), (3.7, 0)), .5)), .19)
    desk.put('Over', moving(.6, [(0, 150), (.5, 700), (1, 120)], [(0, 900), (.5, 4200), (1, 600)]) * env(.6, (0, 0), (.3, 1), (.6, 0)), .12); desk.put('Crash', room(lay((0, thump(.7, 66, .16, 1.8), 1), *[(.02 + .05 * k, wood(float(f), 2), .8 - .07 * k) for k, f in enumerate(rng.uniform(150, 520, 9))], (0, hiss(.9, 900, 6500) * fall(.9, .22), .7)), 1.0, .3), .22); pot = lambda f=620: lay((0, bell(f, .16, (1, 2.3, 3.9), half=.022), 1), (0, thump(.08, 240, .015, 1.4), .7)); desk.put('Pot', lay(*[(.44 * k + .02, pot(600 + 25 * (k % 2)), 1) for k in range(3)]), .09); desk.put('Tok', pot(560), .10)
    desk.put('Bonk', lay((0, pot(480), 1), (.0, thump(.18, 150, .03, 1.8), .9), (.02, bell(1320, .4, (1, 2, 3.1), half=.07), .4)), .13); desk.put('Shut', lay((0, creak(.7, 180, 330), .6), (.72, wood(280, 2), 1), (.80, bell(1500, .12, (1, 1.8), half=.02), .6)), .10); wh = lambda f, d: tone(d, f, shake=.012) * env(d, (0, 0), (.04, 1), (d * .8, .7), (d, 0)); desk.put('Whistle', room(lay(*[(t, lay((0, wh(f, d), 1), (0, hiss(d, 1800, 4200) * env(d, (0, 0), (.05, .1), (d, 0)), .5)), 1) for t, f, d in ((0, 1174, .16), (.20, 1318, .16), (.40, 1174, .16), (.60, 988, .30), (1.0, 880, .14), (1.18, 988, .40))]), .8, .3), .06)


def blip_(k):
    return tone(.10, (0, 180 + 30 * (k % 3)), (1, 420)) * env(.10, (0, 0), (.01, 1), (.10, 0))
