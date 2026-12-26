"""Phoenix Ascendant. A nest of ash in a ring of burnt trees, with an egg in it. The egg is the best part of a day old and has been dead for years. It
cracks. What comes out has done this before: she stands in her own fire, sings, goes over every one of them in one long pass, and burns down to a feather."""
from psxkit.shop import *

NAME = 'PhoenixAscendant'
STREAM = 3


def phoenix():
    s = Sculpt('Phoenix'); s.about = True; s.crease = 45
    s.paint('down', 'fur', C(1, .72, .22), len=.05); s.paint('rose', 'fur', C(.98, .38, .16), len=.05); s.paint('a', 'leaf', C(1, .62, .14), color2=C(1, .95, .55), veins=False, tip=.5); s.paint('b', 'leaf', C(.92, .22, .20), color2=C(1, .66, .20), veins=False, tip=.5); s.paint('c', 'leaf', C(.62, .10, .36), color2=C(1, .42, .22), veins=False, tip=.5); s.paint('eyeA', 'gem', C(.20, .74, .82)); s.paint('gold', 'metal', C(1, .86, .42)); s.paint('beak', 'metal', C(1, .82, .36)); s.paint('shank', 'metal', C(.98, .76, .32)); s.paint('hide', 'fur', C(.86, .28, .20)); s.paint('mouth', 'plain', C(.80, .20, .18)); s.paint('fire', 'glow', C(1, .62, .16), hot=C(1, .99, .72), cool=C(1, .26, .05))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, 1.20, .10)), ('Chest', 'Hips', (0, 1.36, -.16)), ('Neck', 'Chest', (0, 1.58, -.36)), ('Neck2', 'Neck', (0, 1.92, -.40)), ('Head', 'Neck2', (0, 2.20, -.46)), ('Jaw', 'Head', (0, 2.215, -.55)), ('Eye', 'Head', (0, 2.27, -.60))):
        s.bone(n, at, up)
    s.tube(bend([(0, 1.12, .52), (0, 1.18, .18), (0, 1.34, -.14), (0, 1.58, -.36), (0, 1.92, -.40), (0, 2.20, -.46)], 14), even([.05, .19, .235, .130, .074, .070]), 'down', n=12, bone=chain([(0, 1.14, .40), (0, 1.32, -.12), (0, 1.58, -.36), (0, 1.92, -.40), (0, 2.20, -.46)], ['Hips', 'Chest', 'Neck', 'Neck2', 'Head'], soft=.4)); s.blob((0, 1.30, -.25), (.18, .25, .16), 'rose', n=10, k=6, rot=(20, 0, 0), bone='Chest')

    def quill(p, d, n, w, L, mat, bone, lift=12):          # one lying on her: it points along d, its face is n, and its end stands off a little
        n = vec(*n) / np.linalg.norm(n); d = vec(*d) - n * np.dot(d, n); d /= np.linalg.norm(d); a = math.radians(lift); d, n = d * math.cos(a) + n * math.sin(a), n * math.cos(a) - d * math.sin(a); s.slab([(-w * .30, -.01), (w * .30, -.01), (w * .52, L * .42), (w * .34, L * .78), (0, L), (-w * .34, L * .78), (-w * .52, L * .42)], .010, mat, c=vec(*p), rot=np.stack([np.cross(d, n), d, n], 1), bulge=.004, bone=bone)

    # her neck and breast in rows, gold at the throat and going down through red to the purple of her wings; the last row on the neck is long and loose
    spine = [(0, vec(0, 2.14, -.445), .070), (.42, vec(0, 1.86, -.395), .078), (.72, vec(0, 1.64, -.375), .118), (1, vec(0, 1.46, -.25), .195)]; at_ = lambda u: (curve([(k, p) for k, p, _ in spine], u), curve([(k, r_) for k, _, r_ in spine], u))
    for j in range(9):
        u = .02 + .108 * j; p, r_ = at_(u); t_ = at_(min(1, u + .04))[0] - at_(max(0, u - .04))[0]; t_ /= np.linalg.norm(t_); f = np.cross(t_, [1., 0, 0]); f /= np.linalg.norm(f); f = -f if f[2] > 0 else f; n = 9 + j // 2; L = .13 + .012 * j + (.13 if j == 6 else 0); m = 'aaabababc'[j]
        for k in range(n):
            a = TAU * (k + .5 * (j % 2)) / n; o = f * math.cos(a) + vec(1, 0, 0) * math.sin(a); quill(p + o * r_ * .94, t_, o, .062 + .010 * j, L, m if j != 6 or k % 2 else 'b', 'Neck2' if u < .40 else 'Neck' if u < .74 else 'Chest', 10 if j != 6 else 24)
    for j in range(6):
        q = math.radians(-6 + 27 * j)
        for k in range(-3 + j % 2, 4):
            a = math.radians(25 * (k - .5 * (j % 2))); o = vec(math.sin(a), -math.sin(q) * math.cos(a), -math.cos(q) * math.cos(a)); quill(vec(0, 1.30, -.17 + .035 * max(0, j - 3)) + o * [.215, .245, .245], (0, -math.cos(q), math.sin(q)), o, .115, .20, 'cbb'[(j + k) % 3], 'Chest', 9)

    def plume(root, out, back, w, L, mat, bone, drop, k=1.0):
        d = vec(out, -drop, back); d /= np.linalg.norm(d); n = vec(0, 1, 0) - d * d[1]; n /= np.linalg.norm(n); c = np.cross(d, n); R = np.stack([c, d, n], 1)
        if np.linalg.det(R) < 0:
            R[:, 0] *= -1
        s.slab([(-w * .35, -.02), (w * .35, -.02), (w * .55, L * .45), (w * .50, L * .75), (w * .16, L * .96), (0, L * k), (-w * .30, L * .92), (-w * .55, L * .66), (-w * .50, L * .35)], .014, mat, c=root, rot=R, bulge=.006, bone=bone)
    for side, x in SIDES:               # wings far too big for her
        S, E, W, T = vec(x * .16, 1.48, -.18), vec(x * .80, 1.82, -.26), vec(x * 1.52, 1.84, -.08), vec(x * 2.02, 1.66, .20); J = ['Wing' + side, 'Wing2' + side, 'Wing3' + side]; [s.bone(n, p, u) for n, p, u in zip(J, (S, E, W), ('Chest', J[0], J[1]))]; path = lambda u: curve([(0, S), (.34, E), (.74, W), (1, T)], u); s.tube(bend([S, E, W, T], 8), even([.078, .058, .042, .016]), 'c', n=8, bone=chain([S, E, W, T], J + [J[2]], soft=.3, root='Chest')); at = lambda u: J[0] if u < .30 else J[1] if u < .70 else J[2]; s.bone('Tip' + side, T + vec(x * .55, -.1, .45), J[2])
        for i in range(19):
            u = (i + .3) / 19; a = math.radians(6 + 80 * max(0, (u - .46) / .54) ** 1.15); L = lerp(.62, .82, u / .6) if u < .6 else lerp(.86, 1.34, math.sin((u - .6) / .4 * 1.9)); plume(path(u) + [0, -.014, 0], math.sin(a) * x, math.cos(a), .150, L, 'abc'[i % 3], at(u), .10 + .10 * u)
        for i in range(15):
            u = (i + .3) / 15 * .97; a = math.radians(6 + 64 * max(0, (u - .46) / .54)); plume(path(u) + [0, .030, 0], math.sin(a) * x, math.cos(a), .135, .42, 'a' if i % 2 else 'b', at(u), .06)
        for i in range(12):
            u = (i + .4) / 12 * .94; a = math.radians(6 + 50 * max(0, (u - .46) / .54)); plume(path(u) + [0, .058, -.012], math.sin(a) * x, math.cos(a), .115, .23, 'c', at(u), .02)
        for i in range(17):             # and over the front edge of it, so that no arm shows
            u = .02 + .058 * i; g = path(min(1, u + .05)) - path(max(0, u - .05)); g /= np.linalg.norm(g); f = np.cross(g, [0, 1., 0]) * x; f = f if f[2] < 0 else -f; w_ = .125 - .045 * u; quill(path(u) + f * .030 + [0, .035, 0], g * .80 - f * .55, vec(0, 1, 0) + f * .55, w_, .20, 'a' if i % 2 else 'b', at(u), 7); quill(path(u) + f * .045 + [0, -.012, 0], g * .85 - f * .2, f + vec(0, -.55, 0), w_, .19, 'b' if i % 3 else 'c', at(u), 6)
        for i in range(5):              # gold along it
            u = .12 + .17 * i; s.gem(path(u) + [0, .078 - .03 * u, -.045], .030, .060, 'gold', n=5, bone=at(u))
        H, K, F = vec(x * .10, 1.12, .10), vec(x * .125, .72, -.04), vec(x * .125, .30, .06); G = ['Leg' + side, 'Shin' + side, 'Foot' + side]; [s.bone(n, p, u) for n, p, u in zip(G, (H, K, F), ('Hips', G[0], G[1]))]; w = chain([H, K, F], G, soft=.22); s.tube([H, K, lerp(K, F, .22)], [.095, .062, .036], 'rose', n=8, bone=w); [quill(lerp(H, K, .10 + .26 * j) + vec(math.sin(TAU * (k + .5 * (j % 2)) / 7), 0, math.cos(TAU * (k + .5 * (j % 2)) / 7)) * (.088 - .010 * j), (0, -1, .0), (math.sin(TAU * (k + .5 * (j % 2)) / 7), .05, math.cos(TAU * (k + .5 * (j % 2)) / 7)), .088, .19 - .01 * j, 'cba'[j % 3], G[0], 11) for j in range(4) for k in range(7)]; s.tube([K, F, F - vec(0, .24, 0)], [.036, .026, .030], 'shank', n=6, bone=w); f = vec(x * .125, .045, .06)
        for q in (-36, 0, 36, 180):
            a = math.radians(q); d = vec(math.sin(a), 0, -math.cos(a)); k = .7 if q == 180 else 1; s.tube([f + [0, .02, 0], f + d * .13 * k + [0, .028, 0], f + d * .25 * k + [0, -.010, 0]], [.026, .024, .010], 'shank', n=5, bone=G[2])
    # a train of five long feathers, each with an eye at the end of it and a flame past that
    for i in range(5):
        a = math.radians(-26 + 13 * i); N = ['Train%d%s' % (i, q) for q in ('', 'b', 'c')]; P = [vec(math.sin(a) * .05, 1.14 + .015 * (i % 2), .46), vec(math.sin(a) * .55, 1.02, .46 + math.cos(a) * .62), vec(math.sin(a) * 1.10, .74, .46 + math.cos(a) * 1.20), vec(math.sin(a) * 1.50, .60 + .10 * (i % 2), .46 + math.cos(a) * 1.80)]; [s.bone(n, p, u) for n, p, u in zip(N, P, ['Hips'] + N)]; w = chain(P[:3] + [P[3]], N, soft=.4, root='Hips'); s.tube(bend(P, 8), even([.030, .024, .018, .012]), 'gold', n=5, bone=w)
        for j in range(9):
            u = .10 + .09 * j; c = curve([(k / 3, q) for k, q in enumerate(P)], u); t_ = curve([(k / 3, q) for k, q in enumerate(P)], min(1, u + .05)) - c; t_ /= np.linalg.norm(t_)
            for x in (-1, 1):
                o = np.cross([0, 1, 0], t_) * x; plume(c, (o * .8 + t_ * .7)[0], (o * .8 + t_ * .7)[2], .07, .24 + .03 * j, 'b' if (i + j) % 2 else 'c', w(c)[0][0], .10)
        e = P[3]; s.blob(e, (.135, .030, .165), 'a', n=11, k=4, bone=N[2]); s.blob(e + [0, .018, 0], (.092, .026, .115), 'c', n=10, k=4, bone=N[2]); s.blob(e + [0, .032, 0], (.052, .024, .068), 'eyeA', n=9, k=4, bone=N[2]); d = P[3] - P[2]; d /= np.linalg.norm(d); [s.spike(e + d * .12, e + d * (.42 + .10 * k) + vec(q * .10, .05 * k, 0), .045, 'fire', n=5, steps=2, bone=N[2]) for k, q in ((1, 0), (0, -1), (0, 1))]
    # small fine head on all that; a crest of three flames on wires
    along(s, [(-.34, 2.24, .05, .05, .05), (-.40, 2.255, .098, .092, .085), (-.50, 2.262, .108, .092, .080), (-.59, 2.250, .082, .066, .055), (-.64, 2.240, .050, .042, .034)], 'down', n=12, bone='Head'); s.tube([(0, 2.243, -.62), (0, 2.235, -.72), (0, 2.190, -.81)], [.044, .032, .007], 'beak', n=7, bone='Head'); s.tube([(0, 2.208, -.60), (0, 2.198, -.69), (0, 2.180, -.75)], [.028, .018, .004], 'beak', n=7, flat=(1, .6), bone='Jaw'); s.blob((0, 2.217, -.64), (.024, .006, .05), 'mouth', n=6, k=3, bone='Head')
    eyes(s, (.080, 2.280, -.560), .035, (.24, .86, .92), lid=.66, bone='Head', out=.50, tilt=12); [quill((x * .088, 2.262 + .030 * k, -.545 + .02 * k), (x * .35, -.35 + .5 * k, 1), (x, .1, -.15), .060, .20, 'c' if k == 1 else 'b', 'Head', 8) for x in (-1, 1) for k in range(3)]
    for i, q in enumerate((-1, 0, 1)):
        P = [vec(q * .02, 2.33, -.44), vec(q * .06, 2.50, -.36), vec(q * .13, 2.62, -.20 + .04 * abs(q))]; s.tube(P, [.012, .009, .007], 'gold', n=4, bone='Head'); s.spike(P[2] + [0, -.05, 0], P[2] + [q * .04, .20, .08], .048, 'fire', n=6, steps=3, bone='Head', curl=(0, .0, .03))
    for x in (-1, 1):
        s.tube([(x * .085, 2.30, -.58), (x * .12, 2.315, -.48), (x * .10, 2.30, -.36)], [.010, .018, .004], 'gold', n=4, bone='Head')
    return s


def rising(s):
    B = ['Train%d%s' % (i, q) for i in range(5) for q in ('',)]
    r = Reel(s, dict(Hatch=2.4, Sing=5.0, Hover=2.0, Pass=2.8, Ash=2.0), loops=('Hover',), legs=dict(L=('LegL', 'ShinL', 'FootL'), R=('LegR', 'ShinR', 'FootR')), springs=[(['Train%d' % i, 'Train%db' % i, 'Train%dc' % i], (.09, .16, .0018)) for i in range(5)])
    shut = lambda c, kv: (c.both('Wing', ry=[(t, 52 * k) for t, k in kv], rz=[(t, -40 * k) for t, k in kv]), c.both('Wing2', ry=[(t, -120 * k) for t, k in kv]), c.both('Wing3', ry=[(t, 126 * k) for t, k in kv]))

    def row(c, n, far, e=None, mid=8):
        c.wboth('Wing', e, rz=(far, n, 0, mid)); c.wboth('Wing2', e, rz=(far * .5, n, -.13, 0)); c.wboth('Wing3', e, rz=(far * .55, n, -.25, 0)); c.w('Bob', e, y=(.09, n, .42)); c.w('Neck', e, rx=(5, n, .5))
    # rolled up like a bud (till .34); she unrolls from the middle out: neck, head, one wing, the other
    a = r['Hatch']; shut(a, [(0, 1.05), (.44, 1.05), (.70, .10), (1, 0)]); a.k('Neck', rx=[(0, 78), (.36, 74), (.58, -16), (.80, 0)]); a.k('Neck2', rx=[(0, 66), (.40, 62), (.62, -18), (.86, 0)]); a.k('Head', rx=[(0, 40), (.42, 40), (.66, -34), (.92, -6), (1, 0)]); a.both('Leg', rx=[(0, -50), (.36, -50), (.60, 0)]); a.both('Shin', rx=[(0, 90), (.36, 90), (.60, 0)]); a.k('Hips', rx=[(0, 24), (.40, 20), (.62, -12), (.84, 0)], y=[(0, -.50), (.36, -.46), (.64, .06), (.84, 0)]); a.air([(0, 1), (.60, 1), (.70, 0)]); a.both('Wing', rz=[(.44, 0), (.72, 46), (.92, 34), (1, 30)]); a.k('Bob', s=[(0, .30), (.34, .36), (.62, 1.04), (.76, 1)])
    # a phrase, a longer one, a last one with everything open; each lifts her a little off the nest
    b = r['Sing']
    for t0, L, up in ((.10, .12, .7), (.30, .16, .85), (.58, .30, 1.0)):
        b.k('Neck', rx=[(t0 - .08, 0), (t0 - .02, 20 * up), (t0 + .05, -22 * up), (t0 + L, -18 * up), (t0 + L + .08, 0)]); b.k('Neck2', rx=[(t0 - .08, 0), (t0, 18 * up), (t0 + .07, -26 * up), (t0 + L, -22 * up), (t0 + L + .08, 0)]); b.k('Head', rx=[(t0 - .08, 0), (t0, 20 * up), (t0 + .07, -26 * up), (t0 + L, -24 * up), (t0 + L + .08, 0)]); b.k('Jaw', rx=[(t0, 0), (t0 + .04, 26), (t0 + L * .5, 16), (t0 + L * .8, 26), (t0 + L + .02, 0)]); b.during(t0, t0 + L).w('Head', env=[(0, 0), (.2, 1), (.9, 1), (1, 0)], rz=(5 * up, 3), ry=(6 * up, 2))
    b.both('Wing', rz=[(0, 30), (.08, 14), (.18, 44), (.27, 12), (.40, 50), (.52, 4), (.66, 62), (.88, 58), (1, 30)]); b.both('Wing2', rz=[(.52, 0), (.68, 16), (.88, 14), (1, 0)]); b.both('Wing', ry=[(0, 0), (.08, 10), (.18, 0), (.27, 12), (.4, 0), (.52, 16), (.66, -6), (1, 0)]); b.k('Bob', y=[(.52, 0), (.68, .55), (.88, .50), (1, 0)]); b.air([(.53, 0), (.60, 1), (.92, 1), (.98, 0)]); b.k('Bob', ry=[(.0, 0), (.14, -14), (.36, 14), (.56, 0)])
    for i in range(5):
        a_ = (i - 2) * 11; b.k('Train%d' % i, ry=[(.52, 0), (.66, a_), (.90, a_), (1, 0)], rx=[(.52, 0), (.68, 40), (.90, 36), (1, 0)])
    i = r['Hover']; row(i, 2, 22, mid=26); i.w('Head', ry=(8, 1)); i.air(1); i.both('Leg', rx=16)
    # gathers (.14), three great strokes, and then she hardly moves a feather till she's through the last of them
    p = r['Pass']; p.both('Wing', rz=[(0, 26), (.08, 50), (.14, 60), (.20, -24), (.25, 40), (.31, -22), (.36, 40), (.42, -18), (.50, 10), (.80, 14), (.90, 30), (1, 20)]); p.both('Wing2', rz=[(.10, 0), (.17, 20), (.23, -20), (.28, 18), (.34, -18), (.39, 16), (.46, -12), (.55, -6), (1, 0)]); p.both('Wing3', rz=[(.12, 0), (.19, 24), (.25, -22), (.30, 20), (.36, -20), (.41, 16), (.50, -14), (.60, -10), (1, 0)]); p.k('Bob', rx=[(0, 0), (.10, -20), (.20, 14), (.50, 24), (.62, 10), (.90, -6), (1, -18)], rz=[(.44, 0), (.60, -26), (.76, 22), (.94, 0)]); p.both('Leg', rx=[(.10, 10), (.24, 84), (1, 84)]); p.k('Neck', rx=[(.1, 0), (.24, 34), (1, 30)]); p.k('Neck2', rx=[(.1, 0), (.24, -10), (1, -14)]); p.k('Head', rx=[(.1, 0), (.24, -24), (1, -20)]); p.k('Jaw', rx=[(.46, 0), (.52, 28), (.86, 26), (.94, 0)]); p.air(1)
    # she comes in over the nest, folds, and it burns her down
    l = r['Ash']; l.both('Wing', rz=[(0, 20), (.16, 60), (.34, 66), (.62, 10)]); shut(l, [(.36, 0), (.66, 1), (1, 1)]); l.k('Bob', rx=[(0, -18), (.20, 0)], s=[(.42, 1), (.60, .92), (.86, .12), (1, .02)]); l.k('Neck', rx=[(0, 30), (.18, -30), (.40, -26), (.66, 70)]); l.k('Neck2', rx=[(0, -14), (.18, -26), (.40, -22), (.66, 60)]); l.k('Head', rx=[(0, -20), (.18, -20), (.4, -16), (.66, 36)]); l.k('Jaw', rx=[(.12, 0), (.20, 26), (.36, 22), (.44, 0)]); l.both('Leg', rx=[(0, 84), (.20, 0), (.50, 0), (.70, -40)]); l.air(1)
    return r.after('Sing', 'Hatch').into('Sing', 'Hover').like('Pass', 'Hover').after('Ash', 'Pass', seconds=.12)


def nest():
    s = Sculpt('Nest'); s.crease = 46; rng = np.random.RandomState(18)
    s.paint('ash', 'stone', C(.52, .48, .50), crack=0.); s.paint('ashB', 'stone', C(.40, .36, .40), crack=0.); s.paint('char', 'wood', C(.17, .13, .14)); s.paint('charB', 'wood', C(.25, .18, .17)); s.paint('ember', 'glow', C(1, .40, .08), hot=C(1, .90, .45), cool=C(.80, .10, .02)); s.paint('gold', 'metal', C(1, .82, .36)); s.paint('bone', 'plain', C(.90, .86, .76), brush=.1); s.paint('shard', 'plain', C(.98, .80, .46), edge=.4); s.paint('shardB', 'plain', C(.92, .36, .22), edge=.4)
    s.bone('Ash', (0, 0, 0)); O = [1 + .07 * math.sin(3 * a) + .05 * math.sin(7 * a) for a in np.linspace(0, TAU, 31)[:-1]]; rr = lambda k, y: [(math.sin(a) * 2.6 * k * o, y, math.cos(a) * 2.6 * k * o) for a, o in zip(np.linspace(0, TAU, 31)[:-1], O)]; s.rings([rr(1, -.02), rr(.97, .03), rr(.80, .09), rr(.56, .12), rr(.30, .13), rr(.02, .14)], 'ash', cap0=False, bone='Ash')
    for i in range(16):
        a, r_ = rng.uniform(0, TAU), rng.uniform(1.0, 2.35); s.blob((math.sin(a) * r_, .08, math.cos(a) * r_), (.20, .05, .16), 'ashB', n=7, k=3, bone='Ash')
    s.bone('Nest', (0, .12, 0))        # laid in three courses, the way a stork does it, with whatever was lying about
    for c, (R, y, n) in enumerate(((.92, .14, 13), (.98, .27, 12), (.94, .41, 11))):
        for i in range(n):
            a = TAU * (i + .5 * c) / n; g = vec(math.cos(a), 0, -math.sin(a)); p = vec(math.sin(a) * R, .10 + y, math.cos(a) * R); L = .36 + .10 * rng.rand(); tilt = vec(0, .10 * rng.randn(), 0); s.tube([p - g * L - tilt, p + vec(math.sin(a) * .06, .02, math.cos(a) * .06), p + g * L + tilt], [.030, .068, .026], 'char' if (i + c) % 3 else 'charB', n=6, bone='Nest')
    for i in range(9):
        a = TAU * i / 9 + .2; d = vec(math.sin(a), 0, math.cos(a)); s.tube([d * .90 + [0, .42, 0], d * 1.15 + [0, .70 + .10 * (i % 3), 0]], [.030, .008], 'char', n=5, bone='Nest'); s.blob(d * (.70 + .05 * (i % 2)) + [0, .30, 0], (.11, .06, .09), 'ember', n=7, k=4, bone='Nest')
    s.loft([((0, .10, 0), .88, .88), ((0, .30, 0), .80, .80), ((0, .26, 0), .50, .50), ((0, .24, 0), .05, .05)], 'ashB', n=15, bone='Nest'); [s.tube([(math.sin(a) * .8, .40, math.cos(a) * .8), (math.sin(a + .3) * 1.05, .62, math.cos(a + .3) * 1.05)], [.035, .02], 'gold', n=6, bone='Nest') for a in (.9, 3.4)]
    for i, (a, R, h) in enumerate(((.55, 2.15, 2.3), (1.75, 2.30, 1.7), (2.75, 2.20, 2.7), (3.75, 2.25, 2.1), (4.85, 2.25, 2.5), (5.75, 2.20, 1.6))):       # a ring of what used to be trees, all leaning in
        n = 'Tree%d' % i; c = vec(math.sin(a) * R, .02, math.cos(a) * R); i_ = -c / np.linalg.norm(c); s.bone(n, c); P = [c, c + i_ * .08 + [0, h * .4, 0], c + i_ * .30 + [0, h * .75, 0], c + i_ * .62 + [0, h, 0]]; s.tube(bend(P, 6), even([.17, .12, .08, .012]), 'char', n=7, bone=n)
        for q, sd in ((.34, 1), (.52, -1), (.70, 1)):
            b = curve([(k / 3, vec(*p)) for k, p in enumerate(P)], q); o = np.cross([0, 1, 0], i_) * sd; s.tube([b, b + o * .26 + [0, .20, 0], b + o * .34 + i_ * .1 + [0, .52, 0]], [.055, .034, .006], 'char', n=5, bone=n); s.tube([b + o * .26 + [0, .20, 0], b + o * .52 + [0, .30, 0]], [.026, .005], 'charB', n=4, bone=n)
        s.tube([c + o * .05 + i_ * .15 + [0, .1, 0], c + i_ * .16 + [0, h * .24, 0], c + i_ * .15 + o * .03 + [0, h * .40, 0]], [.010, .022, .006], 'ember', n=4, bone=n)
    # the egg: five staves of shell, and what shows between them
    e = vec(0, .22, 0); s.bone('Egg', e, 'Nest'); prof = [(.0, .10), (.12, .27), (.34, .37), (.60, .33), (.82, .20), (.94, .05)]
    for i in range(5):
        n = 'Shell%d' % i; a0, a1 = TAU * (i + .03) / 5, TAU * (i + .97) / 5; am = (a0 + a1) / 2; s.bone(n, e + vec(math.sin(am) * .20, .03, math.cos(am) * .20), 'Egg'); s.sheet(lambda u, v, a0=a0, a1=a1: e + vec(math.sin(lerp(a0, a1, u) + .10 * math.sin(v * 9) * (1 if .1 < v < .95 else 0)) * curve(prof, v * .94), v * .94, math.cos(lerp(a0, a1, u) + .10 * math.sin(v * 9) * (1 if .1 < v < .95 else 0)) * curve(prof, v * .94)), 4, 7, .022, 'shard' if i % 2 else 'shardB', edge='gold', bone=n)
    s.bone('Yolk', e + [0, .40, 0], 'Egg'); s.loft([(e + [0, y, 0], r_ * .90, r_ * .90) for y, r_ in prof], 'ember', n=12, bone='Yolk'); return s


def feather():
    """All that's left."""
    s = Sculpt('Feather'); s.paint('a', 'leaf', C(1, .56, .14), color2=C(1, .95, .55), tip=.5); s.paint('gold', 'metal', C(1, .86, .42)); s.paint('fire', 'glow', C(1, .62, .16), hot=C(1, .99, .72), cool=C(1, .26, .05)); s.slab([(-.02, -.30), (.02, -.30), (.085, -.10), (.105, .12), (.06, .30), (0, .42), (-.08, .28), (-.11, .08), (-.07, -.12)], .016, 'a', rot=(8, 0, 0), bulge=.02); s.tube([(0, -.46, .02), (0, -.1, .012), (0, .36, -.02)], [.013, .011, .004], 'gold', n=5); s.spike((0, .36, -.03), (.02, .52, -.03), .030, 'fire', n=5, steps=2); return s


def make(shelf):
    shelf.put(phoenix(), tall=2.75, texels=384, reel=rising, free=('Yolk',)); shelf.put(nest(), texels=384); shelf.put(feather(), texels=64, ground=None)


def sounds(desk):
    def phrase(notes, dur):             # a voice and a glass harp, one on top of the other
        bits, at = [], 0
        for f, d in zip(notes, dur):
            bits.append((at, throat(d + .12, [(0, f * .97), (.2, f), (1, f * 1.01)], 'oo', to='ee', breath=.10, size=.62) * env(d + .12, (0, 0), (.05, 1), (d, .8), (d + .12, 0)), .8)); bits.append((at, tone(d + .5, f * 2, shake=.004) * env(d + .5, (0, 0), (.04, .5), (d, .3), (d + .5, 0)), .5)); bits.append((at, tone(d + .3, f, shake=.004) * env(d + .3, (0, 0), (.04, .5), (d + .3, 0)), .5)); at += d * .92
        return room(lay(*bits), 1.8, .4)
    desk.put('Song', phrase((587, 784, 740, 587), (.16, .22, .16, .34)), .15); desk.put('Song2', phrase((659, 880, 988, 880, 784), (.14, .16, .30, .16, .34)), .16); desk.put('Song3', phrase((784, 988, 1175, 1319, 1175, 1568), (.16, .16, .22, .30, .20, .90)), .19)
    desk.put('Crack', lay((0, bell(1900, .25, (1, 1.7, 2.9), half=.015), 1), (.07, bell(1500, .25, (1, 1.7, 2.9), half=.02), .8), (.20, bell(2300, .2, (1, 1.6), half=.012), .6), (0, hiss(.2, 2000, 9000) * fall(.2, .02), .5)), .13)
    desk.put('Pillar', room(lay((0, thump(1.0, 50, .22, 3), 1.2), (0, moving(2.4, [(0, 150), (.2, 700), (1, 140)], [(0, 1500), (.2, 8000), (1, 900)]) * env(2.4, (0, 0), (.12, 1), (1.4, .6), (2.4, 0)), 1), (.1, tone(2.0, (0, 220), (.4, 660), (1, 880), shake=.004) * env(2.0, (0, 0), (.6, .22), (2.0, 0)), 1)), 1.4, .35), .22)
    desk.put('Sweep', moving(1.5, [(0, 120), (.6, 900), (1, 200)], [(0, 700), (.6, 7000), (1, 1200)]) * env(1.5, (0, 0), (.9, 1), (1.5, 0)), .18); boom = lambda f: lay((0, thump(.7, f, .14, 3), 1.2), (0, hiss(.8, 250, 7000) * fall(.8, .09), 1)); desk.put('Bloom', room(lay((0, boom(58), 1), (.06, boom(66), .9), (.12, boom(54), .9), (.18, boom(72), .8), (.1, tone(1.6, 1175, shake=.004) * env(1.6, (0, .18), (1.6, 0)), 1)), 1.2, .3), .24)
    desk.put('Embers', moving(2.0, [(0, 2500), (1, 3500)], [(0, 9000), (1, 10000)]) * env(2.0, (0, 0), (.3, .8), (2.0, 0)) * (np.abs(noise(2.0)) > 1.6), .07)
