"""Ember Lance. A salamander squire and the tilting yard he practises in: his striped tent, the rail, the pennants, and the quintain that always hits him
back. He's small and his armour isn't; the lance is taller than he is, and alight."""
from psxkit.shop import *

NAME = 'EmberLance'


def squire():
    s = Sculpt('Squire'); s.about = True; s.crease = 48
    s.paint('hide', 'skin', C(.97, .40, .10)); s.paint('skin', 'skin', C(.97, .40, .10)); s.paint('belly', 'skin', C(1, .80, .40)); s.paint('steel', 'metal', C(.72, .74, .82)); s.paint('dint', 'metal', C(.54, .56, .66)); s.paint('brass', 'metal', C(.98, .74, .28)); s.paint('tabard', 'cloth', C(.82, .14, .12)); s.paint('cream', 'cloth', C(.98, .92, .78)); s.paint('strap', 'leather', C(.36, .20, .13)); s.paint('mouth', 'plain', C(.40, .08, .12)); s.paint('dark', 'plain', C(.07, .06, .09))
    s.paint('fire', 'glow', C(1, .50, .10), hot=C(1, .94, .55), cool=C(.95, .16, .03))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, .50, 0)), ('Chest', 'Hips', (0, .72, 0)), ('Head', 'Chest', (0, 1.04, -.02)), ('Jaw', 'Head', (0, 1.12, .02)), ('Visor', 'Head', (0, 1.33, .02)), ('Plume', 'Head', (0, 1.52, .10)), ('Plume2', 'Plume', (0, 1.68, .24)), ('Eye', 'Head', (0, 1.28, -.22))):
        s.bone(n, at, up)
    trunk = across([('Hips', -9), ('Chest', .70)], 1, .2); s.loft([((0, .34, .02), .13, .12), ((0, .42, .01), .20, .18), ((0, .56, -.01), .225, .21), ((0, .74, 0), .205, .185), ((0, .92, .01), .19, .165), ((0, 1.04, .01), .13, .12), ((0, 1.14, 0), .12, .12)], 'skin', n=11, bone=trunk)
    s.loft([((0, .64, -.015), .225, .215), ((0, .78, -.03), .255, .255), ((0, .94, -.01), .245, .225), ((0, 1.03, .0), .17, .165)], 'steel', n=12, power=2.4, bone='Chest', cap0=False, cap1=False); s.belt((0, .64, -.015), .235, .222, .05, .018, 'brass', n=12, bone='Chest'); s.box((0, .83, -.283), (.045, .26, .02), 'brass', bevel=.008, bone='Chest')         # a breastplate made for somebody else
    s.sheet(lambda u, v: vec(math.sin(math.radians(lerp(-150, 150, u))) * lerp(.31, .235, v), lerp(.36, .62, v) + .03 * (int(u * 8.99) % 2) * (1 - v), -math.cos(math.radians(lerp(-150, 150, u))) * lerp(.30, .225, v)), 9, 3, .014, 'tabard', edge='brass', bone='Hips')
    P = [(0, .46, .16), (0, .30, .46), (0, .16, .78), (0, .14, 1.10), (0, .24, 1.36)]; T = ['Tail', 'Tail2', 'Tail3']; at = [P[0], P[1], P[3]]; [s.bone(n, a, u) for n, a, u in zip(T, at, ['Hips'] + T)]; s.tube(bend(P, 8), even([.13, .115, .085, .055, .012]), 'skin', n=9, flat=(.8, 1.15), bone=chain(at, T, soft=.4, root='Hips'))
    for side, x in SIDES:
        L, K, F = (x * .115, .44, .0), (x * .155, .25, -.07), (x * .150, .08, .02); w = chain([L, K, F], ['Leg' + side, 'Shin' + side, 'Foot' + side], soft=.3); s.bone('Leg' + side, L, 'Hips'); s.bone('Shin' + side, K, 'Leg' + side); s.bone('Foot' + side, F, 'Shin' + side); s.tube([L, K, F], [.105, .080, .055], 'skin', n=8, bone=w)
        for q in (-.09, 0, .09):
            s.tube([(x * .15 + q * .5, .035, .02), (x * .15 + q, .028, -.11), (x * .15 + q * 1.25, .024, -.17)], [.034, .028, .036], 'skin', n=5, bone='Foot' + side)
        s.blob((x * .160, .27, -.10), (.075, .080, .05), 'steel', n=8, k=4, bone='Shin' + side); s.blob((x * .160, .27, -.145), .020, 'brass', n=6, k=3, bone='Shin' + side)
        S, E, W = (x * .20, .95, .0), (x * .34, .76, .03), (x * .32, .66, -.15); w = chain([S, E, W], ['Arm' + side, 'Fore' + side, 'Hand' + side], soft=.3); s.bone('Arm' + side, S, 'Chest'); s.bone('Fore' + side, E, 'Arm' + side); s.bone('Hand' + side, W, 'Fore' + side); s.tube(bend([S, E, W], 4), even([.062, .056, .046]), 'skin', n=7, bone=w)
        s.blob((x * .235, .975, .0), (.130, .105, .135), 'steel', n=9, k=5, bone='Arm' + side, shape=lambda q: np.array([q[0], max(q[1], -.055), q[2]])); s.belt((x * .235, .925, .0), .128, .133, .03, .010, 'brass', n=9, bone='Arm' + side); H = vec(*W) + vec(-x * .015, -.015, -.065); s.blob(H, (.062, .056, .066), 'strap', n=8, k=4, bone='Hand' + side); s.tube([lerp(vec(*E), vec(*W), .4), lerp(vec(*E), vec(*W), .95)], [.072, .080], 'steel', n=8, bone='Fore' + side)
        if side == 'R':                 # the lance: striped to the guard, burning at the point
            s.bone('Lance', H, 'HandR'); s.tube([H + [0, 0, .62], H + [0, 0, .10], H + [0, 0, -1.70]], [.034, .044, .026], 'cream', n=8, bone='Lance'); q = [H + vec(.040 * math.sin(k * .9), .040 * math.cos(k * .9), .02 - .080 * k) * [1, 1, 1] for k in range(20)]; s.tube(q, [.017] * 20, 'tabard', n=4, bone='Lance'); s.loft([(H + [0, 0, -.07], .040, .040, dict(tilt=(90, 0, 0))), (H + [0, 0, -.10], .135, .135, dict(tilt=(90, 0, 0))), (H + [0, 0, -.13], .135, .135, dict(tilt=(90, 0, 0))), (H + [0, 0, -.22], .045, .045, dict(tilt=(90, 0, 0)))], 'brass', n=11, bone='Lance')
            e = H + vec(0, 0, -1.70); s.spike(e, e + [0, 0, -.30], .062, 'fire', n=7, steps=2, bone='Lance'); [s.spike(e + [.030 * math.sin(a), .030 * math.cos(a), .02], e + [.12 * math.sin(a), .12 * math.cos(a), .20], .036, 'fire', n=5, steps=2, bone='Lance') for a in (0, 1.57, 3.14, 4.71)]; s.bone('Point', e + [0, 0, -.12], 'Lance')
        else:
            c = H + vec(.055, .02, -.03); s.bone('Shield', H, 'HandL'); s.loft([(c + [-.035, 0, 0], .235, .235, dict(tilt=(0, 0, -90))), (c + [.02, 0, 0], .245, .245, dict(tilt=(0, 0, -90))), (c + [.065, 0, 0], .13, .13, dict(tilt=(0, 0, -90)))], 'tabard', n=13, bone='Shield'); s.ringtube(c + [.012, 0, 0], .245, .024, 'brass', n=15, k=5, rot=(0, 90, 0), bone='Shield'); s.spike(c + [.055, -.10, 0], c + [.075, .15, .0], .085, 'fire', n=6, steps=3, flat=(.35, 1), bone='Shield', curl=(0, 0, .04))
    # a broad flat head with eyes on top of it, inside a pot of a helmet whose visor won't stay up
    along(s, [(.24, 1.20, .08, .07, .07), (.16, 1.22, .19, .13, .11), (.02, 1.235, .235, .155, .12), (-.14, 1.215, .225, .115, .085), (-.27, 1.19, .175, .070, .052), (-.36, 1.18, .095, .035, .030)], 'skin', n=13, bone='Head'); along(s, [(.10, 1.135, .19, .03, .055), (-.08, 1.125, .212, .025, .050), (-.24, 1.128, .165, .022, .040), (-.335, 1.135, .080, .015, .022)], 'belly', n=11, bone='Jaw'); s.blob((0, 1.15, -.10), (.185, .018, .21), 'mouth', n=9, k=3, bone='Head'); [s.blob((x * .045, 1.215, -.352), .010, 'dark', n=5, k=3, bone='Head') for x in (-1, 1)]

    def spots(T, names):
        rng = np.random.RandomState(4); m = np.isin(T.mat, [names.index('skin')])
        for _ in range(34):
            a, y, z = rng.rand() * TAU, .1 + 1.25 * rng.rand(), -.3 + 1.6 * rng.rand(); p = vec(.22 * math.sin(a), y if z < .3 else .14 + .3 * rng.rand(), z if z > .3 else -.2 * math.cos(a)); T.rgb[m & (np.linalg.norm(T.P - p, axis=1) < .035 + .045 * rng.rand())] *= [.22, .20, .24]
    s.decal(spots); eyes(s, (.135, 1.345, -.13), .072, (.98, .86, .20), lid=.40, bone='Head', out=.35, tilt=4)
    s.blob((0, 1.30, .07), (.262, .225, .245), 'steel', n=14, k=8, bone='Head', shape=lambda q: np.array([q[0], q[1] if q[2] > -.03 else max(q[1], .115), min(q[2], .23)])); s.belt((0, 1.405, .055), .245, .235, .035, .012, 'brass', n=14, tilt=(-4, 0, 0), bone='Head'); [s.blob((x * .262, 1.33, .02), (.028, .042, .042), 'brass', n=8, k=4, bone='Head') for x in (-1, 1)]; s.box((0, 1.515, .06), (.035, .06, .30), 'brass', bevel=.01, bone='Head')
    s.sheet(lambda u, v: vec(math.sin(math.radians(lerp(-84, 84, u))) * (.285 + .02 * v), 1.50 + .10 * v - .012 * math.cos(math.radians(lerp(-84, 84, u))), .03 - math.cos(math.radians(lerp(-84, 84, u))) * (.275 - .10 * v)), 9, 2, .020, 'dint', edge='brass', bone='Visor'); [s.tube([(x * .28, 1.33, .02), (x * .292, 1.43, .02), (x * .285, 1.52, .02)], [.020, .022, .018], 'dint', n=5, bone='Visor') for x in (-1, 1)]
    s.tube(bend([(0, 1.53, .10), (0, 1.70, .20), (0, 1.74, .42), (0, 1.60, .62)], 6), even([.045, .085, .075, .006]), 'fire', n=7, flat=(.6, 1.1), bone=chain([(0, 1.52, .10), (0, 1.68, .24)], ['Plume', 'Plume2'], soft=.4, root='Head'))
    return s


def drill(s):
    r = Reel(s, dict(March=1.7, Drill=5.0, Ready=2.0, Tilt=2.0, Bow=1.6), loops=('Ready',), legs=dict(L=('LegL', 'ShinL', 'FootL'), R=('LegR', 'ShinR', 'FootR')), arms=dict(L=('ArmL', 'ForeL', 'HandL'), R=('ArmR', 'ForeR', 'HandR')), springs=[(['Tail', 'Tail2', 'Tail3'], (.12, .20, .003)), (['Plume', 'Plume2'], (.12, .16, .002))])

    def step(c, n, long, high, bounce):         # left, right, on the spot; the film carries him along
        for leg, o in (('L', 0), ('R', .5)):
            P, D = [], []
            for i in range(int(n * 8) + 1):
                k = i / 8; u = (k + o) % 1; P.append((k / n, (0, high * max(0, math.sin((u - .5) * TAU)) if u > .5 else 0, long * (.5 - u * 2) if u < .5 else long * ((u - .5) * 2 - .5)))); D.append((k / n, 34 * math.sin((u - .5) * TAU) if u > .5 else 0))
            c.foot(leg, P, D)
        c.w('Bob', y=(bounce, n * 2, .2, bounce)); c.w('Hips', ry=(6, n), rz=(3, n, .1)); c.w('Chest', ry=(-7, n))
    a = r['March']; step(a, 4, .34, .16, .022); a.k('ArmR', rx=[(0, -14), (.8, -14), (1, -26)]); a.k('ForeR', rx=-70); a.grip('R', on=None, rx=[(0, -84), (.86, -84), (1, -78)]); a.w('ArmL', rx=(24, 4, .5)); a.k('ForeL', rx=-34); a.k('Head', rx=[(0, -10), (.8, -12), (1, 0)]); a.w('Head', rz=(4, 4)); a.k('Visor', rx=[(0, 0), (.44, 0), (.50, 62), (.60, 62), (.68, 0), (1, 0)]); a.k('ArmL', rx=[(.52, 0), (.62, -110), (.72, 0)])
    # a flourish; a prod at the quintain (1.5 s); it comes round and fetches him one from behind (2.6 s); he shuts his visor on it, and means it
    b = r['Drill']; b.k('ArmR', rx=[(0, -26), (.06, -140), (.14, -150), (.22, -30), (.27, -60), (.30, -84), (.36, -60), (.50, -40), (.66, -40), (1, -30)], ry=[(.22, 0), (.27, 44), (.36, 40), (.46, 0)]); b.k('ForeR', rx=[(0, -70), (.08, -10), (.14, -10), (.24, -76), (.29, -6), (.34, -10), (.44, -60), (1, -58)]); b.grip('R', on=None, rx=[(0, -78), (.08, -100), (.14, -84), (.22, -20), (.27, 2), (.38, 4), (.46, -60), (.60, -70), (.70, -6), (.80, 0), (1, 2)], ry=[(.20, 0), (.27, 40), (.36, 42), (.44, 0)], rz=[(.04, 0), (.17, 360), (.18, 360)])
    b.k('Chest', ry=[(.20, 0), (.26, 34), (.36, 30), (.46, 0)], rx=[(0, 0), (.08, -10), (.16, 8), (.26, 6), (.30, 14), (.40, 0), (.52, 0), (.535, 34), (.60, 14), (.68, -4), (.80, 8), (1, 6)]); b.k('Head', rx=[(0, 0), (.08, -16), (.16, 14), (.24, 0), (.42, -8), (.50, -14), (.535, 40), (.60, -10), (.66, 0), (1, 4)], ry=[(.20, 0), (.27, 20), (.36, 30), (.44, -20), (.50, -26), (.54, 0), (1, 0)]); b.during(.55, .70).w('Head', env=[(0, 0), (.1, 1), (1, 0)], rz=(16, 3))
    b.k('Bob', z=[(.52, 0), (.545, .30), (.62, .34), (.72, 0)], y=[(.525, 0), (.55, .05), (.58, 0)]); b.foot('R', [(.525, (0, 0, 0)), (.55, (0, .14, .18)), (.58, (0, 0, .30)), (.66, (0, 0, .30)), (.71, (0, 0, 0))]); b.foot('L', [(.54, (0, 0, 0)), (.57, (0, .12, .16)), (.60, (0, 0, .28)), (.69, (0, 0, .28)), (.74, (0, 0, 0))])
    b.k('Visor', rx=[(0, 0), (.535, 0), (.56, 66), (.60, 50), (.63, 66), (1, 66)]); b.k('Jaw', rx=[(.05, 0), (.09, 24), (.14, 6), (.17, 0), (.53, 0), (.55, 28), (.62, 0)]); b.k('ArmL', rx=[(0, 0), (.08, 26), (.2, 0), (.54, -60), (.64, -30), (.74, -40), (1, -44)], rz=[(.52, 0), (.55, -50), (.64, 0)]); b.k('ForeL', rx=[(0, -20), (.72, -60), (1, -74)])
    for i in range(3):                          # pawing the ground like a horse
        u = .78 + .075 * i; b.foot('R', [(u, (0, 0, 0)), (u + .02, (0, .10, .12)), (u + .04, (0, .01, .04)), (u + .065, (0, 0, -.16)), (u + .075, (0, 0, 0))])
    i = r['Ready']; i.k('ArmR', rx=-30); i.k('ForeR', rx=-58); i.grip('R', on=None, rx=[(0, 2), (.5, -1), (1, 2)]); i.k('ArmL', rx=-44); i.k('ForeL', rx=-74); i.k('Visor', rx=66); i.w('Hips', y=(.014, 2, 0, -.014)); i.k('Chest', rx=6); i.k('Head', rx=4); i.w('Head', rz=(2, 1)); i.foot('R', [(.1, (0, 0, 0)), (.2, (0, .10, .12)), (.32, (0, .01, .04)), (.46, (0, 0, -.16)), (.55, (0, 0, 0))])
    # he runs (from .24 of it): lance down, tail straight out behind
    t = r['Tilt']; q = t.during(.22, 1); step(q, 5, .62, .22, .035); t.k('Bob', rx=[(0, 0), (.16, -8), (.28, 12), (1, 16)]); t.k('Hips', y=[(0, 0), (.16, -.09), (.26, 0)]); t.k('ArmR', rx=[(0, -30), (.18, 20), (.34, -28), (1, -40)]); t.k('ForeR', rx=[(0, -58), (.18, -96), (.34, -62), (1, -48)]); t.grip('R', on=None, rx=[(0, 2), (.18, -14), (.32, 2), (1, 3)]); t.k('ArmL', rx=-50); t.k('ForeL', rx=-80); t.k('Visor', rx=66); t.k('Head', rx=[(0, 4), (.3, -10), (1, -12)]); t.k('Jaw', rx=[(.24, 0), (.32, 26), (1, 30)])
    # visor up, a good look at what's left of the lance, a bow
    w = r['Bow']; w.k('Visor', rx=[(0, 66), (.14, 66), (.20, -4), (.26, 0), (1, 0)]); w.k('ArmL', rx=[(0, -50), (.12, -150), (.22, -150), (.34, -10), (.56, -60), (1, -60)], rz=[(.5, 0), (.6, 24), (1, 24)]); w.k('ForeL', rx=[(0, -80), (.12, -40), (.3, -20), (.6, -70), (1, -70)]); w.k('ArmR', rx=[(0, -40), (.30, -96), (.46, -96), (.60, 30), (1, 30)]); w.k('ForeR', rx=[(0, -48), (.3, -40), (.6, -10), (1, -10)]); w.grip('R', on=None, rx=[(0, 3), (.3, -30), (.46, -30), (.6, 10), (1, 10)])
    w.k('Head', rx=[(0, -12), (.20, 6), (.32, 16), (.46, 12), (.60, 30), (.84, 30), (1, 0)], rz=[(.3, 0), (.38, 16), (.5, 0)]); w.k('Chest', rx=[(.46, 0), (.62, 44), (.82, 44), (1, 0)]); w.foot('L', [(.5, (0, 0, 0)), (.58, (0, .06, -.14)), (.64, (0, 0, -.24)), (.86, (0, 0, -.24)), (.95, (0, 0, 0))])
    return r.after('Drill', 'March').into('Drill', 'Ready').like('Tilt', 'Ready').after('Bow', 'Tilt')


def yard():
    s = Sculpt('Yard'); s.crease = 46
    s.paint('sand', 'stone', C(.86, .68, .42), crack=0.); s.paint('red', 'cloth', C(.84, .15, .12)); s.paint('cream', 'cloth', C(.98, .92, .76)); s.paint('gold', 'metal', C(.98, .75, .28)); s.paint('oak', 'wood', C(.60, .40, .22)); s.paint('oakB', 'wood', C(.44, .28, .16)); s.paint('straw', 'straw', C(.92, .74, .34)); s.paint('sack', 'cloth', C(.80, .66, .44)); s.paint('rope', 'rope', C(.78, .62, .40)); s.paint('iron', 'metal', C(.36, .36, .42)); s.paint('flame', 'glow', C(1, .54, .12), hot=C(1, .95, .6), cool=C(.95, .2, .04)); s.paint('dark', 'plain', C(.10, .05, .06)); rng = np.random.RandomState(3)
    s.bone('Ground', (0, 0, 0)); s.slab([(math.sin(a) * 1.75 * (1 + .08 * rng.randn()), math.cos(a) * 1.0 * (2.55 + .12 * rng.randn()) + .95) for a in np.linspace(0, TAU, 25)[:-1]], .07, 'sand', c=(0, -.005, 0), rot=(90, 0, 0), bulge=.02, bone='Ground')
    for i in range(6):                  # the rail he runs beside, a length at a time
        z = -.45 + .92 * i; n = 'Rail%d' % i; s.bone(n, (.98, 0, z)); s.box((.98, .42, z + .46), (.07, .52, .90), 'cream' if i % 2 else 'red', bevel=.012, bone=n); s.box((.98, .71, z + .46), (.11, .06, .92), 'oak', bevel=.012, bone=n); s.box((.98, .38, z), (.10, .78, .10), 'oakB', bevel=.012, bone=n); s.blob((.98, .80, z), .060, 'gold', n=8, k=5, bone=n); s.slab([(-.19, .11), (.19, .11), (.19, -.05), (0, -.17), (-.19, -.05)], .02, 'red' if i % 2 else 'cream', c=(.935, .46, z + .46), rot=(0, 90, 0), bone=n)
    for i, (x, z) in enumerate(((-1.55, -1.0), (-1.70, 1.1), (1.72, -1.5), (1.80, 2.7))):      # pennants
        n = 'Pole%d' % i; s.bone(n, (x, 0, z)); s.tube([(x, 0, z), (x, 2.75, z)], [.038, .028], 'cream', n=7, bone=n); s.tube([(x + .036 * math.sin(k * 1.1), .1 + .098 * k, z + .036 * math.cos(k * 1.1)) for k in range(27)], [.013] * 27, 'red', n=4, bone=n); s.spike((x, 2.73, z), (x, 2.96, z), .05, 'gold', n=6, steps=1, bone=n); s.loft([((x, 0, z), .16, .16), ((x, .08, z), .13, .13), ((x, .12, z), .05, .05)], 'oakB', n=8, bone=n)
        f, g = 'Flag%d' % i, 'Tip%d' % i; s.bone(f, (x, 2.55, z), n); s.bone(g, (x + .42, 2.50, z), f); s.sheet(lambda u, v, x=x, z=z: vec(x + .02 + .92 * u, 2.68 - .16 * u - (.36 - .26 * u) * (1 - v) + .02 * math.sin(u * 7), z + .035 * math.sin(u * 8)), 7, 2, .012, 'red' if i % 2 else 'cream', bone=chain([(x, 2.55, z), (x + .42, 2.50, z)], [f, g], soft=.5))
    c = vec(-.10, 0, -2.45); s.bone('Tent', c); R = lambda a, y, k=1.0: c + vec(math.sin(a) * curve([(0, 1.18), (1.45, .98), (1.55, 1.14), (2.5, .30), (2.92, .05)], y) * k, y, math.cos(a) * curve([(0, 1.18), (1.45, .98), (1.55, 1.14), (2.5, .30), (2.92, .05)], y) * k)
    for i in range(12):                 # a round tent in stripes, its front laced open on two flaps
        a0, a1 = math.radians(30 + 25 * i), math.radians(55 + 25 * i); s.sheet(lambda u, v, a0=a0, a1=a1: R(lerp(a0, a1, u), 1.54 * v), 2, 3, .02, 'red' if i % 2 else 'cream', bone='Tent')
    for i in range(14):
        a0, a1 = TAU * i / 14, TAU * (i + 1) / 14; s.sheet(lambda u, v, a0=a0, a1=a1: R(lerp(a0, a1, u), 1.50 + 1.42 * v), 2, 5, .02, 'cream' if i % 2 else 'red', bone='Tent'); s.slab([(-.23, .02), (.23, .02), (.20, -.13), (0, -.24), (-.20, -.13)], .016, 'red' if i % 2 else 'cream', c=R((a0 + a1) / 2, 1.53, 1.02), rot=(0, math.degrees((a0 + a1) / 2), 0), bone='Tent')
    s.tube([c + [0, 2.66, 0], c + [0, 3.30, 0]], .028, 'gold', n=6, bone='Tent'); s.blob(c + [0, 3.32, 0], .065, 'gold', n=8, k=5, bone='Tent'); s.sheet(lambda u, v: c + vec(.02 + .50 * u, 3.26 - .04 * u - (.22 - .18 * u) * (1 - v), .03 * math.sin(u * 7)), 5, 1, .012, 'red', bone='Tent'); s.sheet(lambda u, v: c + vec(math.sin(lerp(-.52, .52, u)) * .90, 1.46 * v, math.cos(lerp(-.52, .52, u)) * .90 - .75), 3, 2, .02, 'dark', bone='Tent')
    for k, x in (('FlapL', -1), ('FlapR', 1)):
        s.bone(k, R(x * .53, .75), 'Tent'); s.sheet(lambda u, v, x=x: R(x * lerp(.53, .0, u), 1.46 * v, 1.015), 3, 3, .018, 'cream', edge='gold', bone=k)
    q = vec(-1.30, 0, .95); s.bone('Post', q); s.bone('Dummy', q + [0, 1.18, 0], 'Post')         # the quintain: a shield one end, a sack of sand the other, on a post it turns about
    s.tube([q, q + [0, 1.20, 0]], [.075, .060], 'oakB', n=8, bone='Post'); [s.box(q + euler(0, a, 0) @ vec(.20, .05, 0), (.46, .09, .10), 'oakB', rot=(0, a, 0), bevel=.012, bone='Post') for a in (0, 90, 180, 270)]; s.box(q + [0, 1.24, 0], (2.60, .10, .10), 'oak', bevel=.012, bone='Dummy'); s.blob(q + [0, 1.42, 0], (.19, .21, .19), 'sack', n=10, k=6, bone='Dummy'); s.loft([(q + [0, 1.50, 0], .21, .21), (q + [0, 1.55, 0], .20, .20), (q + [0, 1.70, 0], .11, .11), (q + [0, 1.72, 0], .02, .02)], 'iron', n=10, bone='Dummy'); [s.blob(q + [x * .07, 1.45, .175], .022, 'dark', n=6, k=3, bone='Dummy') for x in (-1, 1)]; s.tube([q + [-.07, 1.35, .17], q + [0, 1.32, .19], q + [.07, 1.35, .17]], .012, 'dark', n=4, bone='Dummy')
    s.slab([(-.20, .24), (.20, .24), (.20, -.06), (0, -.28), (-.20, -.06)], .05, 'red', c=q + [1.22, 1.20, .07], bulge=.02, edge='gold', bone='Dummy'); s.ringtube(q + [1.22, 1.24, .10], .10, .020, 'cream', n=10, k=4, bone='Dummy'); s.bone('Sack', q + [-1.25, 1.24, 0], 'Dummy'); s.tube([q + [-1.25, 1.34, 0], q + [-1.25, 1.12, 0]], .016, 'rope', n=5, bone='Sack'); s.loft([(q + [-1.25, 1.28, 0], .04, .04), (q + [-1.25, 1.24, 0], .035, .035), (q + [-1.25, 1.15, 0], .12, .12), (q + [-1.25, 1.0, 0], .15, .15), (q + [-1.25, .92, 0], .08, .08)], 'sack', n=9, bone='Sack')
    for i, (x, z) in enumerate(((-1.35, 2.9), (1.45, -.55))):                                  # torches in baskets, straw to sit on
        n = 'Torch%d' % i; s.bone(n, (x, 0, z)); s.tube([(x, 0, z), (x, 1.20, z)], .035, 'iron', n=6, bone=n); s.loft([((x, 1.18, z), .06, .06), ((x, 1.38, z), .16, .16), ((x, 1.40, z), .13, .13)], 'iron', n=8, bone=n); [s.tube([(x, .22, z), (x + .22 * math.sin(a), 0, z + .22 * math.cos(a))], .020, 'iron', n=4, bone=n) for a in (0, 2.1, 4.2)]; [s.spike((x + .06 * math.sin(a), 1.34, z + .06 * math.cos(a)), (x + .02 * math.sin(a), 1.62 + .10 * (k % 2), z + .02 * math.cos(a)), .075, 'flame', n=5, steps=2, bone=n) for k, a in enumerate((0, 1.6, 3.1, 4.7))]
    for i, (x, z, a) in enumerate(((-1.75, -.10, 20), (-1.55, .38, -12))):
        n = 'Bale%d' % i; s.bone(n, (x, 0, z)); s.box((x, .19, z), (.62, .38, .40), 'straw', rot=(0, a, 0), bevel=.04, bone=n); [s.belt(vec(x, .19, z) + euler(0, a, 0) @ vec(k, 0, 0), .195, .205, .03, .008, 'rope', n=4, tilt=euler(0, a, 0) @ euler(0, 0, 90), bone=n) for k in (-.16, .16)]
    return s


def make(shelf):
    shelf.put(squire(), tall=1.95, reel=drill); shelf.put(yard(), texels=384)


def sounds(desk):
    blow = lambda f, d: (tone(d, f, shape='saw', shake=.006) * .6 + tone(d, f * 2, shape='saw') * .3) * env(d, (0, 0), (.03, 1), (d - .08, .8), (d, 0))
    desk.put('Horn', room(lay((0, blow(392, .16), 1), (.18, blow(392, .16), 1), (.36, blow(523, .20), 1), (.56, blow(659, .75), 1), (.56, blow(523, .75), .7), (.56, blow(392, .75), .6)), 1.0, .3))
    desk.put('Bonk', lay((0, bell(430, .8, (1, 1.9, 3.1, 4.4), half=.10), 1), (0, thump(.25, 150, .05), 1), (.10, bell(980, .5, (1, 2.3), half=.05), .3)))
    desk.put('Visor', lay((0, bell(1500, .3, (1, 1.6, 2.9), half=.03), 1), (0, hiss(.05, 2000, 9000) * fall(.05, .01), .8), (.06, bell(1200, .3, (1, 1.7), half=.04), .5)))
    desk.put('Gallop', lay(*[(.17 * i, thump(.16, 90 - 6 * (i % 2), .03) + .5 * bell(2100, .16, (1, 1.5, 2.2), half=.012), .5 + .06 * i) for i in range(9)], (0, moving(1.6, [(0, 200), (1, 900)], [(0, 900), (1, 5000)]) * env(1.6, (0, 0), (1.5, .8), (1.6, 0)), .6)))
    desk.put('Yell', room(throat(1.2, [(0, 420), (.2, 620), (.7, 660), (1, 480)], 'ah', breath=.2, size=.75) * env(1.2, (0, 0), (.08, 1), (.9, .9), (1.2, 0)), .5, .2))
    desk.put('Shatter', room(lay((0, thump(.5, 80, .12), 1.3), (0, hiss(.5, 900, 7000) * fall(.5, .05), 1), *[(.02 + .045 * i, bell(700 + 180 * i, .3, (1, 1.4, 2.7), half=.02), .35) for i in range(7)], (.05, moving(1.2, [(0, 300), (1, 100)], [(0, 4000), (1, 700)]) * env(1.2, (0, .9), (1.2, 0)), .7)), .7, .25), .21)
