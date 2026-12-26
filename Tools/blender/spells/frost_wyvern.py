"""Frost Wyvern. It sleeps the winter through in an icicle, under an arch of ice that grew there round it. Half of it is a bat: the ears, the ruff, the way it
looks at things. It comes out of the icicle all at once; and wherever it drags its claws the ground stands up behind it in blades."""
from psxkit.shop import *

NAME = 'FrostWyvern'


def wyvern():
    s = Sculpt('Wyvern'); s.about = True; s.crease = 52
    s.paint('hide', 'scales', C(.56, .74, .95), size=.07); s.paint('back', 'scales', C(.24, .40, .72), size=.07); s.paint('belly', 'fur', C(.93, .97, 1)); s.paint('ruff', 'hair', C(.98, .99, 1), long=.16); s.paint('web', 'leaf', C(.42, .54, .90), color2=C(.80, .92, 1), tip=.8); s.paint('arm', 'skin', C(.28, .44, .78)); s.paint('claw', 'plain', C(.10, .14, .28)); s.paint('ice', 'gem', C(.66, .92, 1)); s.paint('iceB', 'gem', C(.36, .72, 1)); s.paint('pink', 'skin', C(.92, .66, .78)); s.paint('mouth', 'plain', C(.62, .20, .38)); s.paint('tooth', 'plain', C(1, 1, 1)); s.paint('nose', 'plain', C(.12, .14, .26))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, 1.28, .42)), ('Chest', 'Hips', (0, 1.44, -.04)), ('Neck', 'Chest', (0, 1.64, -.40)), ('Neck2', 'Neck', (0, 1.90, -.56)), ('Head', 'Neck2', (0, 2.12, -.66)), ('Jaw', 'Head', (0, 2.10, -.80)), ('Muzzle', 'Head', (0, 2.13, -1.14))):
        s.bone(n, at, up)
    B = [(0, 1.27, .78), (0, 1.28, .46), (0, 1.38, .10), (0, 1.52, -.22), (0, 1.68, -.44), (0, 1.92, -.57), (0, 2.12, -.66)]; bw = chain([(0, 1.28, .60), (0, 1.40, -.02), (0, 1.64, -.40), (0, 1.90, -.56), (0, 2.12, -.66)], ['Hips', 'Chest', 'Neck', 'Neck2', 'Head'], soft=.4); s.tube(bend(B, 14), even([.11, .20, .215, .285, .205, .135, .130]), 'hide', n=13, bone=bw); s.blob((0, 1.40, -.20), (.215, .24, .27), 'belly', n=11, k=7, rot=(-28, 0, 0), bone='Chest')
    # a ruff, thickest at the breast: four rows of tufts
    for j, (y, z, r, L, n) in enumerate(((1.86, -.545, .115, .26, 11), (1.72, -.475, .165, .30, 12), (1.60, -.40, .215, .32, 13), (1.50, -.31, .250, .28, 12))):
        for k in range(n):
            a = TAU * (k + .5 * (j % 2)) / n; o = vec(math.sin(a), .30 * -math.cos(a), -math.cos(a) * .95); p = vec(0, y, z) + o * r * [1, 1, .9]; d = o * .55 + vec(0, -.72, .20); d /= np.linalg.norm(d); s.spike(p, p + d * L * (1.15 if math.cos(a) > .2 else .85), .062, 'ruff', n=5, steps=2, curl=tuple(-o * .03), bone='Neck' if j < 2 else 'Chest')
    P = [(0, 2.04, -.46), (0, 1.86, -.39), (0, 1.78, -.18), (0, 1.66, .10), (0, 1.52, .40)]          # a row of ice down its back
    for i in range(11):
        c = curve([(k / 4, vec(*p)) for k, p in enumerate(P)], i / 10); h = .13 + .13 * math.sin(math.pi * (i + 1.5) / 12); s.spike(c - [0, .05, 0], c + [0, h, h * .55], .042, 'ice' if i % 2 else 'iceB', n=5, steps=1, flat=(.6, 1), bone=bw(c)[0][0])
    T = [(0, 1.27, .70), (0, 1.20, 1.14), (0, 1.06, 1.56), (0, .98, 1.98), (0, 1.06, 2.40), (0, 1.22, 2.74)]; tw = chain(T[:-1] + [T[-1]], ['Tail0', 'Tail1', 'Tail2', 'Tail3', 'Tail4'], soft=.4, root='Hips')
    for i in range(5):
        s.bone('Tail%d' % i, T[i], 'Hips' if i == 0 else 'Tail%d' % (i - 1))
    s.tube(bend(T, 15), even([.125, .098, .078, .062, .046, .022]), 'hide', n=8, bone=tw); [s.spike(curve([(k / 5, vec(*p)) for k, p in enumerate(T)], q) + [0, .03, 0], curve([(k / 5, vec(*p)) for k, p in enumerate(T)], q) + [0, .16, .10], .030, 'iceB', n=5, steps=1, bone=tw(curve([(k / 5, vec(*p)) for k, p in enumerate(T)], q))[0][0]) for q in (.12, .26, .40, .54, .68, .80)]
    for q in (-1, -.5, 0, .5, 1):       # a fan of blades to finish it
        e = vec(0, 1.20, 2.68); s.tube([e, e + [q * .16, .06, .16], e + [q * .30, .16 - .10 * abs(q), .46 - .14 * abs(q)]], [.030, .062, .004], 'ice' if q in (-1, 0, 1) else 'iceB', n=5, flat=(1, .5), bone='Tail4')
    for side, x in SIDES:
        H, K, A, F = (x * .17, 1.24, .42), (x * .28, .82, .08), (x * .25, .42, .40), (x * .25, .10, .20); G = ['Leg' + side, 'Shin' + side, 'Foot' + side]; s.bone(G[0], H, 'Hips'); s.bone(G[1], K, G[0]); s.bone(G[2], F, G[1]); lw = chain([H, K, A, F], [G[0], G[1], G[1], G[2]], soft=.2); s.tube(bend([H, K], 3), even([.175, .150, .085]), 'hide', n=9, bone=lw); s.tube([K, lerp(vec(*K), vec(*A), .5), A], [.088, .068, .050], 'hide', n=8, bone=G[1]); s.tube([A, lerp(vec(*A), vec(*F), .6), F], [.052, .044, .056], 'arm', n=7, bone=lw); s.spike(vec(*K) + [0, .02, -.06], vec(*K) + [x * .02, .10, -.22], .034, 'iceB', n=5, steps=1, bone=G[0])
        for q in (-28, 0, 28, 180):     # feet made for hanging by
            a = math.radians(q) ; d = vec(math.sin(a) * 1, 0, -math.cos(a)); k = .72 if q == 180 else 1; f = vec(*F); s.tube([f, f + d * .13 * k + [0, .015, 0], f + d * .23 * k + [0, -.055, 0]], [.044, .040, .026], 'arm', n=6, bone=G[2]); s.spike(f + d * .22 * k + [0, -.045, 0], f + d * .33 * k + [0, -.100, 0], .024, 'claw', n=5, steps=2, bone=G[2], curl=(0, .02, 0))
        # wings: an arm, a thumb with a hook on it, four fingers, and the web between them
        S, E, W = vec(x * .22, 1.58, -.24), vec(x * .92, 1.98, -.04), vec(x * 1.52, 1.86, -.50); tips = [vec(x * 3.02, 1.98, -.62), vec(x * 2.88, 1.76, .34), vec(x * 2.28, 1.62, 1.02), vec(x * 1.46, 1.52, 1.24)]; J = ['Wing' + side, 'Wing2' + side, 'Wing3' + side]; s.bone('Sling' + side, S, 'Chest'); s.bone(J[0], S, 'Sling' + side); s.bone(J[1], E, J[0]); s.bone(J[2], W, J[1]); aw = chain([S, E, W], [J[0], J[1], J[2]], soft=.2, root='Chest'); s.tube(bend([S, E, W], 7), even([.105, .080, .058]), 'arm', n=8, bone=aw)
        s.tube([W, W + vec(x * .02, .10, -.10), W + vec(x * -.02, .16, -.20)], [.036, .030, .018], 'arm', n=6, bone=J[2]); s.spike(W + vec(x * -.02, .15, -.18), W + vec(-x * .05, .07, -.34), .026, 'claw', n=5, steps=2, bone=J[2]); mids = [lerp(W, t_, .52) + vec(0, .10, 0) for t_ in tips]; N = ['Fin%d%s' % (i, side) for i in range(4)]
        finger = lambda i, v: curve([(0, W), (.52, mids[i]), (1, tips[i])], v)
        for i in range(4):
            s.bone(N[i], W, J[2]); s.tube([finger(i, v) for v in np.linspace(0, 1, 6)], [.044, .036, .034, .026, .019, .008], 'arm', n=6, bone=N[i]); s.spike(finger(i, .985), tips[i] + (tips[i] - mids[i]) * .10, .013, 'claw', n=4, steps=1, bone=N[i])
        ang = [math.atan2((t_ - W)[2], (t_ - W)[0] * x) for t_ in tips]

        def spread(p, W=W, ang=ang, N=N, x=x):
            a = math.atan2(p[2] - W[2], (p[0] - W[0]) * x); i = int(np.clip(np.searchsorted(ang, a) - 1, 0, 2)); u = float(np.clip((a - ang[i]) / (ang[i + 1] - ang[i]), 0, 1)); return [(N[i], 1 - u), (N[i + 1], u)] if .001 < u < .999 else [(N[i + 1 if u > .5 else i], 1.)]
        for i in range(3):
            s.sheet(lambda u, v, i=i: lerp(finger(i, v * (1 - .20 * math.sin(math.pi * u))), finger(i + 1, v * (1 - .20 * math.sin(math.pi * u))), u) + vec(0, -.10 * math.sin(math.pi * u) * math.sin(math.pi * min(1, v * 1.1)), 0), 5, 6, .012, 'web', bone=spread)
        hip = vec(x * .13, 1.32, .62); arm_ = lambda u: curve([(0, S + vec(0, -.06, .06)), (.5, E + vec(0, -.05, .02)), (1, W)], u); tail_ = lambda u: curve([(0, hip), (.5, vec(x * .74, 1.36, .88)), (1, tips[3])], u)

        def inner(p, S=S, E=E, W=W, x=x, N=N, J=J, side=side):
            u = float(np.clip((abs(p[0]) - .13) / 1.36, 0, 1)); v = float(np.clip((p[2] + .30) / 1.4, 0, 1)); o = [((J[0] if u < .55 else J[1]), (1 - v) * (1 - max(0, u - .85) / .15)), (N[3], v * u ** .8 + (1 - v) * max(0, u - .85) / .15), ('Hips' if v > .4 else 'Chest', v * (1 - u ** .8))]; return [(a, b) for a, b in o if b > .01]
        s.sheet(lambda u, v: lerp(arm_(u), tail_(u) + vec(0, 0, -.16 * math.sin(math.pi * u)), v) + vec(0, -.12 * math.sin(math.pi * v) * math.sin(math.pi * u), 0), 7, 5, .012, 'web', bone=inner); s.spike(E + vec(0, .03, .02), E + vec(x * -.04, .20, .12), .034, 'iceB', n=5, steps=1, bone=J[0])
        for i in range(4):              # frost off the back edge of them
            u = .15 + .22 * i; p = tail_(u) + vec(0, 0, -.16 * math.sin(math.pi * u) + .01); s.spike(p, p - vec(0, .16 + .06 * (i % 2), -.05), .020, 'ice', n=4, steps=1, bone=lambda q, p=p: inner(p))
        # ears it could shelter under
        n = 'Ear' + side; e = vec(x * .115, 2.27, -.66); s.bone(n, e, 'Head'); R = euler(-16, x * 26, -x * 30); s.sheet(lambda u, v, e=e, R=R: e + R @ vec((u - .5) * .30 * math.sin(math.pi * min(1, .16 + v * .84)) ** .8, v * .52, .070 * (1 - (2 * u - 1) ** 2) * (1 - v * .5)), 6, 6, .022, 'back', bone=n); s.sheet(lambda u, v, e=e, R=R: e + R @ vec((u - .5) * .215 * math.sin(math.pi * min(1, .16 + v * .80)) ** .8, .03 + v * .42, .052 * (1 - (2 * u - 1) ** 2) * (1 - v * .5) - .012), 5, 5, .010, 'pink', bone=n)
    along(s, [(-.50, 2.17, .08, .08, .08), (-.58, 2.18, .165, .135, .125), (-.72, 2.20, .185, .150, .115), (-.86, 2.175, .150, .110, .070), (-.98, 2.145, .115, .072, .044), (-1.09, 2.135, .098, .060, .036), (-1.15, 2.13, .060, .036, .024)], 'hide', n=14, bone='Head'); along(s, [(-.70, 2.075, .125, .020, .050), (-.86, 2.070, .112, .018, .046), (-1.00, 2.078, .086, .016, .036), (-1.09, 2.086, .056, .012, .024)], 'belly', n=10, bone='Jaw'); s.blob((0, 2.092, -.90), (.088, .016, .16), 'mouth', n=9, k=3, bone='Head'); s.blob((0, 2.175, -1.135), (.052, .030, .034), 'nose', n=8, k=4, bone='Head')
    eyes(s, (.118, 2.225, -.825), .056, (1, .74, .24), lid=.74, bone='Head', out=.52)
    for x in (-1, 1):
        s.spike((x * .074, 2.105, -1.05), (x * .080, 1.995, -1.07), .018, 'tooth', n=5, steps=2, bone='Head'); [s.spike((x * (.10 - .015 * k), 2.082, -.90 - .055 * k), (x * (.10 - .015 * k), 2.122, -.905 - .055 * k), .010, 'tooth', n=4, steps=1, bone='Jaw') for k in range(3)]; s.tube([(x * .05, 2.285, -.90), (x * .115, 2.315, -.85), (x * .170, 2.275, -.74)], [.014, .028, .010], 'back', n=5, bone='Head'); [s.spike((x * (.14 + .02 * k), 2.13 - .03 * k, -.74 + .05 * k), (x * (.29 + .02 * k), 2.10 - .07 * k, -.60 + .07 * k), .040, 'ruff', n=5, steps=2, bone='Head') for k in range(3)]; s.spike((x * .045, 2.30, -.74), (x * .075, 2.50, -.58), .032, 'ice', n=5, steps=2, bone='Head', curl=(0, .02, .03))
    s.spike((0, 2.165, -1.13), (0, 2.02, -1.16), .016, 'ice', n=5, steps=1, bone='Head'); return s


def flying(s):
    r = Reel(s, dict(Out=1.0, Fly=.72, Land=.8, Scream=2.8, Wait=2.6, Drop=2.7), loops=('Fly', 'Wait'), legs=dict(L=('LegL', 'ShinL', 'FootL'), R=('LegR', 'ShinR', 'FootR')), springs=[(['Tail0', 'Tail1', 'Tail2', 'Tail3', 'Tail4'], (.08, .16, .0012))])
    # (shut, the way a bat shuts them: upper arm back, forearm forward again, fingers back, and the whole of it hung down its side)
    fold = lambda c, kv: (c.both('Sling', rz=[(t, -66 * k) for t, k in kv]), c.both('Wing', ry=[(t, 58 * k) for t, k in kv]), c.both('Wing2', ry=[(t, -112 * k) for t, k in kv]), [c.both('Fin%d' % i, ry=[(t, (150, 113, 80, 50)[i] * k) for t, k in kv]) for i in range(4)])
    beat = lambda c, n, far=40, mid=6, e=None: (c.wboth('Wing', e, rz=(far, n, 0, mid)), c.wboth('Wing2', e, rz=(far * .55, n, -.14, 0)), c.wboth('Wing3', e, rz=(far * .45, n, -.24, 0)), c.wboth('Fin3', e, ry=(6, n, -.1)), c.w('Bob', e, y=(.13, n, .45)))
    tuck = lambda c, v=1: (c.both('Leg', rx=62 * v), c.both('Shin', rx=26 * v), c.both('Foot', rx=20 * v))
    # curled up small; everything it has goes out at once, and it shakes the bits off
    a = r['Out']; a.air(1); fold(a, [(0, 1), (.10, 1.05), (.30, -.05), (1, 0)]); a.both('Wing', rz=[(.10, 0), (.32, 52), (.52, -26), (.74, 40), (1, 6)]); a.both('Wing2', rz=[(.3, 0), (.46, 16), (.62, -18), (.82, 14), (1, 0)]); a.k('Neck', rx=[(0, 70), (.10, 74), (.30, -20), (.6, 6), (1, 0)]); a.k('Neck2', rx=[(0, 40), (.10, 44), (.32, -10), (1, 0)]); a.k('Head', rx=[(0, 30), (.12, 30), (.34, -24), (.7, 0)], rz=[(.40, 0), (.50, 24), (.62, -24), (.74, 18), (.86, 0)]); a.k('Jaw', rx=[(.12, 0), (.30, 34), (.56, 26), (.7, 0)]); a.both('Leg', rx=[(0, -46), (.12, -46), (.34, 30), (1, 62)]); a.both('Shin', rx=[(0, 60), (.12, 60), (.34, 0), (1, 26)]); a.both('Ear', rz=[(0, 0), (.12, 0), (.30, 26), (.5, -10), (.8, 0)]); [a.k('Tail%d' % i, rx=[(0, 38), (.12, 40), (.32, -10), (.6, 0)]) for i in range(5)]
    f = r['Fly']; f.air(1); beat(f, 1); tuck(f); f.w('Neck', rx=(3, 1, .3, 24)); f.k('Head', rx=-24); f.w('Tail1', rx=(5, 1, .2))
    # feet first, wings cupped behind it like a sail; they bite; it folds
    l = r['Land']; l.air([(0, 1), (.36, 1), (.46, 0)]); l.both('Wing', rz=[(0, 6), (.22, 54), (.46, 40), (.66, 10), (1, 0)], ry=[(0, 0), (.24, -30), (.46, -20), (.7, 0)]); l.both('Wing2', rz=[(0, 0), (.24, 20), (.5, 6), (1, 0)]); fold(l, [(.46, 0), (.78, 1.04), (1, 1)]); l.both('Leg', rx=[(0, 62), (.26, -40), (.44, -6), (.5, 0)]); l.both('Shin', rx=[(0, 26), (.26, -16), (.46, 0)]); l.k('Bob', rx=[(0, 0), (.24, -30), (.46, -6), (.7, 0)]); l.k('Hips', y=[(.40, 0), (.52, -.24), (.74, -.02), (1, -.08)]); l.k('Neck', rx=[(0, 24), (.24, 40), (.5, 16), (1, 0)]); l.k('Head', rx=[(0, -24), (.24, -40), (.5, 14), (1, 0)])
    # it looks one way and then the other; up, and out with everything, and tells them (.36 to .66); then folds, and leans down to see how they liked it
    b = r['Scream']; fold(b, [(0, 1), (.20, 1.05), (.34, 0), (.70, 0), (.86, 1), (1, 1)]); b.both('Wing', rz=[(.20, 0), (.34, 60), (.44, 50), (.54, 58), (.66, 50), (.82, 0)], ry=[(.2, 0), (.34, -14), (.68, -10), (.8, 0)]); b.both('Wing2', rz=[(.2, 0), (.36, 14), (.68, 12), (.8, 0)]); b.during(.36, .66).wboth('Wing3', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], rz=(5, 8)); b.k('Neck', ry=[(0, 0), (.06, 26), (.10, 26), (.16, -26), (.20, 0)], rx=[(.18, 0), (.26, 26), (.36, -26), (.66, -22), (.78, 10), (.90, 50), (1, 0)]); b.k('Neck2', rx=[(.18, 0), (.26, 20), (.36, -16), (.66, -14), (.80, 6), (.90, 14), (1, 0)]); b.k('Head', rx=[(.18, 0), (.26, 20), (.36, -22), (.66, -18), (.80, 0), (.90, 6), (1, 0)], rz=[(.86, 0), (.92, 26), (.97, 26), (1, 0)]); b.k('Jaw', rx=[(.30, 0), (.37, 42), (.62, 36), (.69, 0)]); b.during(.36, .66).w('Head', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], rz=(3, 9)); b.both('Ear', rz=[(.02, 0), (.06, 18), (.14, -8), (.26, 0), (.36, -34), (.66, -30), (.8, 0)], rx=[(.26, 0), (.36, 30), (.66, 26), (.8, 0)]); b.k('Hips', y=[(0, -.08), (.24, -.18), (.36, .10), (.66, .08), (.82, -.08), (1, -.08)], rx=[(.2, 0), (.36, -18), (.66, -16), (.82, 0), (.91, 16), (1, 0)])
    w = r['Wait']; fold(w, [(0, 1), (.5, .94), (1, 1)]); w.k('Hips', y=[(0, -.08), (.5, -.05), (1, -.08)]); w.w('Neck', ry=(12, 1)); w.k('Head', rz=[(0, 0), (.5, 0), (.58, 20), (.80, 20), (.88, 0), (1, 0)]); w.k('EarL', rz=[(.2, 0), (.24, 22), (.28, 0), (.32, 22), (.36, 0)]); w.k('EarR', rz=[(.62, 0), (.66, -22), (.70, 0)]); w.w('Tail1', ry=(12, 1, .2)); w.w('Tail2', ry=(14, 1, .1))
    # springs (.12); two strokes up; shuts its wings and falls (.34 to .46); opens them a yard off the ground with its feet down (.50 to .78); and up over whoever it is, at the end of its claws
    d = r['Drop']; fold(d, [(0, 1), (.10, 1), (.16, 0), (.33, 0), (.38, .62), (.45, .62), (.51, 0), (1, 0)]); d.k('Hips', y=[(0, -.08), (.09, -.34), (.14, .10), (.2, 0)]); d.air([(.10, 0), (.13, 1), (1, 1)]); d.both('Wing', rz=[(.10, 0), (.16, 64), (.21, -34), (.27, 52), (.33, -10), (.38, 10), (.45, 10), (.51, 34), (.60, 16), (.76, 22), (.81, 66), (.88, -40), (.95, 50), (1, 40)]); d.both('Wing2', rz=[(.13, 0), (.18, 18), (.23, -20), (.29, 16), (.35, 0), (.5, 0), (.56, 10), (.76, 8), (.83, 24), (.90, -22), (.97, 16), (1, 10)]); d.both('Leg', rx=[(.13, 0), (.24, 62), (.44, 62), (.53, -30), (.76, -38), (.86, 20), (1, 50)]); d.both('Shin', rx=[(.13, 0), (.24, 26), (.44, 26), (.53, -26), (.76, -26), (.9, 20)]); d.both('Foot', rx=[(.44, 0), (.54, -30), (.76, -36), (.86, 10)]); d.k('Neck', rx=[(.12, 0), (.22, 10), (.36, 30), (.46, 30), (.56, 14), (.76, 6), (.86, -16), (1, 20)]); d.k('Head', rx=[(.12, 0), (.36, -16), (.56, -14), (.76, -4), (.9, -20)]); d.k('Jaw', rx=[(.50, 0), (.58, 30), (.84, 38), (.94, 0)]); d.both('Ear', rx=[(.14, 0), (.24, 36), (1, 30)])
    return r.after('Fly', 'Out', .16).after('Scream', 'Land').into('Scream', 'Wait').like('Drop', 'Wait')


def arch():
    """x to its right, z ahead: the arch stands across the way it flies."""
    s = Sculpt('Arch'); s.crease = 36; rng = np.random.RandomState(9)
    s.paint('ice', 'gem', C(.62, .88, 1)); s.paint('iceB', 'gem', C(.34, .66, .98)); s.paint('core', 'marble', C(.52, .76, .95), color2=C(.92, .99, 1)); s.paint('rink', 'marble', C(.46, .70, .92), color2=C(.88, .97, 1)); s.paint('snow', 'plain', C(.95, .98, 1), brush=.1, edge=.3); s.paint('amber', 'glow', C(1, .72, .22), hot=C(1, .98, .72), cool=C(1, .40, .08))
    s.bone('Floor', (0, 0, 0)); n = 30; o = [1 + .07 * math.sin(4 * a + 1) + .05 * math.sin(9 * a) for a in np.linspace(0, TAU, n + 1)[:-1]]; ring = lambda k, y: [(math.sin(a) * 2.95 * k * q, y, -.35 + math.cos(a) * 2.75 * k * q) for a, q in zip(np.linspace(0, TAU, n + 1)[:-1], o)]; s.rings([ring(1, -.01), ring(.97, .045), ring(.02, .055)], 'rink', cap0=False, bone='Floor')
    for i in range(7):
        a = rng.uniform(0, TAU); p = vec(math.sin(a) * .5, .056, -.35 + math.cos(a) * .5); Q = [p]
        for k in range(5):
            a += rng.uniform(-.5, .5); Q.append(Q[-1] + vec(math.sin(a), 0, math.cos(a)) * .42)
        s.tube(Q, [.004, .016, .013, .011, .008, .002], 'snow', n=4, flat=(1, .3), bone='Floor')
    M = 14                              # the arch: fourteen blocks, thrust out of each other like a crystal's
    A = lambda u: vec(math.cos(math.pi * (1 - u)) * 1.95 * (1 - .10 * math.sin(math.pi * u)), math.sin(math.pi * u) ** .80 * 2.80, -1.15 + .14 * math.sin(3 * math.pi * u))
    for i in range(M):
        u0, u1 = i / M, (i + 1) / M; p, q = A(u0), A(u1); m = lerp(p, q, .5); d = q - p; d /= np.linalg.norm(d); r = .50 - .16 * math.sin(math.pi * (i + .5) / M); n_ = 'Block%d' % i; s.bone(n_, m); s.tube([p - d * .10, p + d * .05, q - d * .02, q + d * .14], [r * .72, r, r * .92, r * .55], 'core', n=7, bone=n_, up=(0, 0, 1)); out = m - vec(0, .8, -1.15); out[2] = 0; out /= np.linalg.norm(out)
        for k in range(3):              # blades standing off the outside of it, and icicles under
            z = (k - 1) * .24; s.spike(m + out * r * .55 + [0, 0, z], m + out * (r + .42 + .22 * rng.rand()) + d * rng.uniform(-.2, .2) + [0, 0, z * 1.8], .13, 'ice' if (i + k) % 2 else 'iceB', n=5, steps=1, bone=n_)
        if 2 < i < M - 3:
            for k in range(4):
                c = lerp(p, q, (k + .5) / 4) + [0, -r * .70, rng.uniform(-.2, .2)]; s.spike(c, c - [0, rng.uniform(.18, .62), 0], .050, 'ice', n=5, steps=1, bone=n_)
        elif i in (0, M - 1):
            [s.blob(vec(p[0] if i == 0 else q[0], .02, -1.15) + [math.sin(w) * .5, 0, math.cos(w) * .5], (.34, .20, .32), 'snow', n=8, k=4, bone=n_) for w in np.linspace(0, TAU, 6)[:-1]]
        s.blob(m + out * r * .80, (.24, .10, .26), 'snow', n=8, k=4, bone=n_) if 3 < i < M - 4 else None
    for i, (a, R, h) in enumerate(((38, 2.65, 1.7), (92, 2.75, 2.2), (146, 2.7, 1.35), (212, 2.75, 1.7), (268, 2.8, 2.5), (318, 2.6, 1.45))):          # spires for it to go in and out of
        c = vec(math.sin(math.radians(a)) * R, .03, -.35 + math.cos(math.radians(a)) * R); n_ = 'Spire%d' % i; s.bone(n_, c); lean = vec(rng.uniform(-.1, .1), 0, rng.uniform(-.1, .1)); s.tube([c, c + [0, h * .45, 0] + lean, c + [0, h * .74, 0] + lean * 1.6], [.30, .25, .17], 'iceB', n=6, bone=n_); t_ = 'Tip%d' % i; e = c + [0, h * .74, 0] + lean * 1.6; s.bone(t_, e, n_); s.spike(e - [0, .04, 0], e + [lean[0], h * .30, lean[2]], .172, 'ice', n=6, steps=2, bone=t_)
        for k in range(4):
            q = TAU * k / 4 + i; g = c + vec(math.sin(q) * .24, 0, math.cos(q) * .24); s.spike(g, g + [math.sin(q) * .16, h * (.28 + .10 * (k % 2)), math.cos(q) * .16], .13, 'ice' if k % 2 else 'iceB', n=5, steps=1, bone=n_)
        s.blob(c, (.46, .12, .42), 'snow', n=9, k=4, bone=n_)
    # and what hangs from the middle of it: an icicle as long as a man, in seven pieces, with somebody in
    top = vec(0, 2.52, -1.15); s.bone('Icicle', top); prof = [(0, .30), (.30, .46), (.8, .45), (1.25, .34), (1.60, .17), (1.90, .02)]
    for i in range(6):
        a0, a1 = TAU * (i + .02) / 6, TAU * (i + .98) / 6; am = (a0 + a1) / 2; n_ = 'Husk%d' % i; s.bone(n_, top + vec(math.sin(am) * .25, -.80, math.cos(am) * .25), 'Icicle'); s.sheet(lambda u, v, a0=a0, a1=a1: top + vec(math.sin(lerp(a0, a1, u)) * curve(prof, v * 1.90) * (1 + .06 * math.sin(v * 14 + a0 * 3)), -v * 1.90, math.cos(lerp(a0, a1, u)) * curve(prof, v * 1.90) * (1 + .06 * math.sin(v * 14 + a0 * 3))), 3, 9, .05, 'ice' if i % 2 else 'iceB', bone=n_)
    s.bone('Glare', top + vec(0, -.98, .42), 'Icicle')          # (two eyes, open, in the ice)
    for x in (-1, 1):
        s.slab([(-.075, .0), (-.02, .036), (.055, .030), (.078, .0), (.03, -.026), (-.04, -.024)], .05, 'amber', c=top + vec(x * .105, -.96, .425), rot=(-6, x * 14, x * 14), bone='Glare')
    return s


def blade():
    """What stands up out of the ground behind it."""
    s = Sculpt('Blade'); s.crease = 34; s.paint('ice', 'gem', C(.66, .91, 1)); s.paint('iceB', 'gem', C(.36, .70, 1)); s.paint('snow', 'plain', C(.95, .98, 1), brush=.1)
    for i, (x, z, h, r, lx, lz) in enumerate(((0, 0, 1.15, .17, .05, -.34), (.24, .06, .80, .13, .26, -.20), (-.25, .04, .88, .13, -.26, -.24), (.09, -.18, .60, .11, .12, -.36), (-.12, .20, .52, .11, -.10, -.02), (.36, -.10, .42, .09, .34, -.16), (-.38, -.08, .46, .09, -.32, -.18))):
        s.spike((x, -.05, z), (x + lx * .55, h, z + lz * .7), r, 'ice' if i % 2 else 'iceB', n=5, steps=2)
    s.blob((0, 0, 0), (.46, .10, .34), 'snow', n=9, k=4); return s


def wall():
    """What's waiting at the end of the row."""
    s = Sculpt('Wall'); s.crease = 34; rng = np.random.RandomState(21); s.paint('ice', 'gem', C(.68, .93, 1)); s.paint('iceB', 'gem', C(.34, .70, 1)); s.paint('snow', 'plain', C(.95, .98, 1), brush=.1)
    for i in range(19):                 # (z on from it; x across: a fan, tallest in the middle, shut round behind them)
        a = math.radians(-118 + 236 * i / 18); R = .82; p = vec(math.sin(a) * R, -.05, math.cos(a) * R * .95); h = (2.6 - 1.25 * abs(a) / 2.06) * (.80 + .35 * rng.rand()); s.spike(p, p + [math.sin(a) * .42 * h * .45, h, math.cos(a) * .42 * h * .45], .23, 'ice' if i % 2 else 'iceB', n=5, steps=2)
    for i in range(12):
        a = math.radians(-160 + 320 * i / 11); p = vec(math.sin(a) * .62, -.03, math.cos(a) * .60); h = rng.uniform(.35, .85); s.spike(p, p + [math.sin(a) * .20 * h, h, math.cos(a) * .20 * h], .11, 'iceB' if i % 2 else 'ice', n=5, steps=1)
    [s.blob((math.sin(a) * .95, .0, math.cos(a) * .92), (.38, .13, .34), 'snow', n=8, k=4) for a in np.linspace(-2.4, 2.4, 9)]; return s


def make(shelf):
    shelf.put(wyvern(), tall=2.8, texels=512, reel=flying); shelf.put(arch(), texels=384); shelf.put(blade(), texels=96); shelf.put(wall(), texels=192)


def sounds(desk):
    snap = lambda f, b=9000: lay((0, hiss(.12, 900, b) * fall(.12, .025), 1), (.005, thump(.3, f, .05, 2), 1), (.02, bell(1300, .5, (1, 1.61, 2.7), half=.06), .4))
    desk.put('Grow', room(lay(*[(.06 * i, snap(95 + 14 * (i % 4)), .45 + .05 * i) for i in range(9)], (0, moving(.8, [(0, 800), (1, 2600)], [(0, 3000), (1, 9000)]) * env(.8, (0, 0), (.6, .5), (.8, 0)), 1)), 1.0, .3), .19); desk.put('Meet', room(lay((0, snap(60), 1.2), (0, thump(.7, 44, .14, 3), 1)), 1.1, .3), .20)
    desk.put('Eyes', lay((0, tone(1.0, (0, 196), (1, 208), shake=.01) * env(1.0, (0, 0), (.1, .6), (1.0, 0)), 1), (0, tone(1.0, (0, 277), (1, 262), shake=.01) * env(1.0, (0, 0), (.15, .5), (1.0, 0)), 1), (0, bell(1100, .9, (1, 1.5), half=.2), .5)), .10)
    desk.put('Burst', room(lay((0, snap(55, 11000), 1.3), (.03, snap(80), .9), (.07, snap(110), .7), (.05, hiss(.9, 2500, 11000) * fall(.9, .2), .7), *[(.12 + .05 * i, bell(1500 + 310 * ((i * 3) % 5), .4, (1, 1.61, 2.7), half=.06), .35) for i in range(9)]), 1.1, .3), .23)
    voice = lambda d, f0, f1, f2, sz: lay((0, throat(d, [(0, f0), (.18, f1), (.7, f1 * .92), (1, f2)], 'ee', to='ah', breath=.35, size=sz) * env(d, (0, 0), (.06, 1), (d * .75, .8), (d, 0)), 1), (0, tone(d, (0, f0 * 3), (.18, f1 * 3.02), (1, f2 * 3), shake=.02) * env(d, (0, 0), (.1, .4), (d, 0)), .5), (0, moving(d, [(0, 1800), (1, 1200)], [(0, 6500), (1, 4000)]) * env(d, (0, 0), (.06, .5), (d, 0)), .6))
    desk.put('Scream', room(voice(1.25, 260, 520, 300, 1.0), 1.7, .45), .24); desk.put('Chirp', room(voice(.36, 420, 610, 480, .8), .7, .25), .13); desk.put('Cry', room(voice(.8, 240, 440, 260, 1.1), 1.2, .35), .18)
    desk.put('Flap', moving(.34, [(0, 80), (.4, 420), (1, 100)], [(0, 500), (.4, 2600), (1, 500)]) * env(.34, (0, 0), (.13, 1), (.34, 0)), .14); desk.put('Swoop', moving(1.1, [(0, 200), (.6, 1100), (1, 300)], [(0, 900), (.6, 6000), (1, 1200)]) * env(1.1, (0, 0), (.62, 1), (1.1, 0)), .17)
    desk.put('Grip', lay((0, snap(140), 1), (.07, snap(170), .7), (.12, hiss(.4, 1800, 8000) * fall(.4, .09), .4)), .17); desk.put('Scrape', lay((0, moving(.9, [(0, 1500), (1, 2600)], [(0, 5000), (1, 9500)]) * env(.9, (0, 0), (.08, 1), (.8, .8), (.9, 0)) * (1 + .6 * np.sign(np.sin(span(.9) * 180))), 1), (0, hiss(.9, 100, 500) * env(.9, (0, 0), (.1, .5), (.9, 0)), 1)), .13)
    desk.put('Row', lay(*[(.085 * i, snap(88 + 10 * (i % 3)), .4 + .06 * i) for i in range(11)]), .20); desk.put('Wall', room(lay((0, snap(42, 11000), 1.4), (.02, thump(1.1, 38, .22, 3), 1.2), (.05, snap(70), .8), (.10, snap(95), .6), (.1, hiss(1.2, 2000, 10000) * fall(1.2, .25), .6)), 1.4, .35), .25); desk.put('Fall', room(lay(*[(.07 * i + .02 * (i % 3), snap(70 + 18 * (i % 5)), .5) for i in range(12)]), 1.2, .3), .19)
