"""Cinder Rain. What looks like a little volcano on an islet of black sand is asleep, and has a tortoise under it. It wakes up, it isn't pleased, and it goes
off: the cinders come down on every one of them."""
from psxkit.shop import *

NAME = 'CinderRain'


def tortoise():
    s = Sculpt('Tortoise'); s.about = True; s.crease = 52; rng = np.random.RandomState(8)
    s.paint('hide', 'scales', C(.40, .36, .34), freq=16.); s.paint('skin', 'scales', C(.46, .41, .37), freq=13.); s.paint('under', 'shell', C(.62, .50, .36)); s.paint('rock', 'stone', C(.27, .22, .25), crack=5.); s.paint('rockB', 'stone', C(.36, .29, .31), crack=6.); s.paint('ash', 'stone', C(.50, .46, .48)); s.paint('lava', 'glow', C(1, .44, .08), hot=C(1, .92, .45), cool=C(.86, .12, .02)); s.paint('beak', 'plain', C(.28, .24, .24), edge=.5); s.paint('mouth', 'plain', C(.52, .10, .08)); s.paint('claw', 'plain', C(.82, .76, .66)); s.paint('char', 'wood', C(.16, .12, .12))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, .72, 0)), ('Cone', 'Hips', (0, 1.10, .10)), ('Lake', 'Cone', (0, 2.12, .10)), ('Neck', 'Hips', (0, .74, -.92)), ('Neck2', 'Neck', (0, .92, -1.22)), ('Head', 'Neck2', (0, 1.10, -1.44)), ('Jaw', 'Head', (0, 1.06, -1.46)), ('Tail', 'Hips', (0, .52, 1.10)), ('Eye', 'Head', (0, 1.22, -1.66))):
        s.bone(n, at, up)
    # its under-shell, a rim of slabs, and the mountain on its back: a cone in three shelves with fire in its cracks
    s.loft([((0, .40, .05), .62, .78), ((0, .50, .05), .86, 1.04), ((0, .66, .05), .96, 1.16), ((0, .74, .05), .90, 1.10)], 'under', n=14, bone='Hips')
    for i in range(13):
        a = TAU * i / 13; s.box((math.sin(a) * .98, .76 + .03 * (i % 2), .05 + math.cos(a) * 1.18), (.50, .20, .26), 'rock' if i % 2 else 'rockB', rot=(-16, math.degrees(a), 0), bevel=.05, taper=(.8, .8), bone='Hips')
    J = lambda a, k: 1 + .13 * math.sin(a * 3 + k) + .07 * math.sin(a * 7 + k * 2)
    s.rings([[(math.sin(a) * r * J(a, y * 2.2), y + .03 * math.sin(a * 5 + y * 9), .10 + math.cos(a) * r * 1.16 * J(a, y * 2.2)) for a in np.linspace(0, TAU, 19)[:-1]] for y, r in ((.78, .95), (.98, .90), (1.10, .76), (1.38, .62), (1.48, .52), (1.80, .37), (2.10, .27), (2.24, .30), (2.26, .235), (2.10, .20))], 'rock', cap0=False, cap1=False, bone=across([('Hips', -9), ('Cone', 1.02)], 1, .1))
    s.blob((0, 2.12, .10), (.225, .06, .235), 'lava', n=12, k=4, bone='Lake'); [s.spike((math.sin(a) * .25, 2.20, .10 + math.cos(a) * .27), (math.sin(a) * .34, 2.36 + .06 * (i % 2), .10 + math.cos(a) * .36), .085, 'rockB', n=5, steps=1, bone='Cone') for i, a in enumerate(np.linspace(.3, TAU + .3, 8)[:-1])]
    for i, a in enumerate((.5, 1.55, 2.6, 3.7, 4.55, 5.6)):         # runnels down its sides
        P = []
        for y, r in ((2.22, .285), (1.95, .335), (1.66, .465), (1.44, .60), (1.20, .75), (1.0, .93)):
            b = a + .16 * math.sin(y * 6 + i); P.append((math.sin(b) * r * J(b, y * 2.2) * 1.01, y, .10 + math.cos(b) * r * 1.16 * J(b, y * 2.2) * 1.01))
        k = 4 + i % 3; s.tube(P[:k], [.050, .040, .046, .038, .030, .012][:k - 1] + [.012], 'lava', n=5, flat=(1, .6), bone='Cone')
    for a, y, r, h in ((.95, 1.12, .77, .34), (3.2, 1.12, .78, .42), (5.1, 1.42, .60, .30), (2.1, 1.44, .60, .26)):                   # burnt trees on its shelves
        p = vec(math.sin(a) * r, y - .06, .10 + math.cos(a) * r * 1.12); s.tube([p, p + [.02, h * .55, 0], p + [-.02, h, .02]], [.034, .024, .008], 'char', n=5, bone='Cone'); [s.tube([p + [0, h * k, 0], p + [q * .11, h * k + .10, .03]], [.016, .004], 'char', n=4, bone='Cone') for k, q in ((.45, 1), (.62, -1))]
    [s.blob((math.sin(a) * .86, 1.02 + .02 * i, .10 + math.cos(a) * .98), (.13, .08, .12), 'ash', n=7, k=4, bone='Hips') for i, a in enumerate((.2, 1.9, 2.9, 4.2, 5.9))]
    # neck in folds, a heavy hooked head, small sleepy eyes under brows of rock
    N = [(0, .70, -.80), (0, .78, -1.02), (0, .94, -1.24), (0, 1.10, -1.46)]; s.tube(bend(N, 7), even([.27, .235, .205, .20]), 'skin', n=11, bone=chain([(0, .74, -.92), (0, .92, -1.22), (0, 1.10, -1.44)], ['Neck', 'Neck2', 'Head'], soft=.4, root='Hips')); [s.ringtube(curve([(k / 3, vec(*p)) for k, p in enumerate(N)], u), .235 - .05 * u, .030, 'hide', n=11, k=5, rot=(52 - 20 * u, 0, 0), bone='Neck' if u < .5 else 'Neck2') for u in (.14, .30, .46, .62, .78)]
    along(s, [(-1.22, 1.14, .10, .09, .09), (-1.32, 1.155, .20, .15, .13), (-1.50, 1.165, .235, .165, .115), (-1.68, 1.135, .195, .125, .070), (-1.82, 1.105, .125, .080, .045), (-1.90, 1.08, .050, .045, .050)], 'skin', n=13, bone='Head'); s.spike((0, 1.12, -1.80), (0, .985, -1.93), .085, 'beak', n=7, steps=2, bone='Head', curl=(0, 0, -.03)); along(s, [(-1.36, 1.04, .165, .02, .055), (-1.55, 1.025, .195, .02, .060), (-1.72, 1.035, .150, .018, .045), (-1.84, 1.05, .070, .012, .025)], 'hide', n=11, bone='Jaw'); s.blob((0, 1.055, -1.60), (.165, .018, .20), 'mouth', n=9, k=3, bone='Head')
    eyes(s, (.165, 1.235, -1.625), .058, (1, .60, .12), lid=.92, bone='Head', out=.55, tilt=14)
    for x in (-1, 1):
        s.box((x * .165, 1.315, -1.615), (.17, .065, .16), 'rockB', rot=(8, x * 12, -x * 14), bevel=.02, bone='Head'); s.blob((x * .055, 1.155, -1.865), .014, 'mouth', n=5, k=3, bone='Head'); s.spike((x * .12, 1.27, -1.36), (x * .17, 1.42, -1.22), .06, 'rock', n=5, steps=1, bone='Head')
    s.spike((0, .55, 1.06), (0, .34, 1.62), .15, 'skin', n=8, steps=3, bone='Tail', curl=(0, .05, 0))
    for g, z, f in (('F', -.66, -.12), ('B', .74, .10)):
        for side, x in SIDES:           # legs like tree stumps
            n = g + side; A, K, F = (x * .70, .62, z), (x * .94, .40, z + f), (x * .93, .14, z + f * 1.4); s.bone('Leg' + n, A, 'Hips'); s.bone('Shin' + n, K, 'Leg' + n); s.bone('Foot' + n, F, 'Shin' + n); w = chain([A, K, F], ['Leg' + n, 'Shin' + n, 'Foot' + n], soft=.3); s.tube(bend([A, K, F, (F[0], .05, F[2])], 5), even([.25, .235, .205, .215]), 'skin', n=11, bone=w); [s.ringtube(lerp(vec(*A), vec(*F), u), .238 - .02 * u, .026, 'hide', n=10, k=5, rot=(90, 0, x * 20), bone=w(lerp(vec(*A), vec(*F), u))[0][0]) for u in (.50, .72)]
            for q in (-.6, -.2, .2, .6):
                c = vec(F[0] + math.sin(q * 1.2) * .19, .05, F[2] - math.cos(q * 1.2) * .19); s.spike(c, c + vec(math.sin(q * 1.2) * .11, -.035, -math.cos(q * 1.2) * .11), .048, 'claw', n=5, steps=1, bone='Foot' + n)
    return s


def waking(s):
    F = ('FL', 'FR', 'BL', 'BR'); r = Reel(s, dict(Wake=2.0, Grumble=5.0, Simmer=2.6, Erupt=2.4, Doze=1.6), loops=('Simmer',), legs={g: ('Leg' + g, 'Shin' + g, 'Foot' + g) for g in F})
    tuck = lambda c, *kv: [c.foot(g, [(t, (-.26 * k * (1 if g[1] == 'L' else -1) * -1, .16 * k, (-.42 if g[0] == 'F' else .42) * k)) for t, k in kv]) for g in F]       # legs drawn up under its rim
    a = r['Wake']; tuck(a, (0, 1), (.42, 1), (.62, .1), (.72, 0), (1, 0)); a.k('Neck', z=[(0, -.52), (.44, -.52), (.66, .02), (.80, 0)], rx=[(0, 24), (.44, 24), (.68, -14), (.84, 0)]); a.k('Neck2', z=[(0, -.26), (.44, -.26), (.66, 0)]); a.k('Head', z=[(0, -.20), (.44, -.20), (.62, 0)], rx=[(0, 20), (.5, 20), (.72, -22), (.90, 0)]); a.k('Hips', y=[(0, -.40), (.36, -.40), (.66, .06), (.80, 0)]); a.w('Hips', env=[(0, .5), (.40, 1), (.60, 0)], rz=(1.8, 17), rx=(1.2, 13)); a.during(.72, 1).w('Head', env=[(0, 0), (.2, 1), (1, 0)], rz=(12, 3))
    # it looks one way, looks the other, yawns till it creaks; something gives inside it, and it looks up at its own summit
    b = r['Grumble']; b.k('Neck', ry=[(0, 0), (.07, -26), (.15, -28), (.22, 24), (.30, 26), (.36, 0)], rx=[(.34, 0), (.42, 14), (.50, -16), (.58, -10), (.66, 0), (.74, -24), (1, -20)]); b.k('Neck2', ry=[(0, 0), (.08, -18), (.15, -18), (.23, 18), (.30, 18), (.36, 0)], rx=[(.40, 0), (.50, -14), (.60, 0), (.74, -22), (1, -18)]); b.k('Head', rx=[(.36, 0), (.42, 12), (.49, -24), (.56, -22), (.63, 6), (.74, -20), (1, -16)], rz=[(.07, 0), (.12, 8), (.17, 0), (.25, -8), (.31, 0)]); b.k('Jaw', rx=[(.40, 0), (.47, 40), (.55, 42), (.60, 0), (.64, 8), (.68, 0), (.78, 0), (.82, 16), (.95, 12), (1, 0)])
    b.during(.60, 1).w('Hips', env=[(0, 0), (.12, 1), (.3, .3), (.5, 1), (1, .8)], rz=(1.5, 16), y=(.018, 22)); b.k('Cone', sy=[(.58, 1), (.63, 1.09), (.67, .97), (.71, 1), (.80, 1), (.85, 1.13), (.90, .97), (1, 1.03)], sx=[(.58, 1), (.63, .96), (.71, 1), (.85, .95), (.92, 1.02), (1, 1)], sz=[(.58, 1), (.63, .96), (.71, 1), (.85, .95), (.92, 1.02), (1, 1)]); b.k('Lake', y=[(.58, 0), (.64, .16), (.70, .02), (.80, .02), (.86, .22), (1, .12)])
    b.foot('FR', [(.20, (0, 0, 0)), (.24, (0, .18, .10)), (.27, (0, 0, .12)), (.34, (0, 0, .12)), (.38, (0, 0, 0))])
    i = r['Simmer']; i.k('Neck', rx=[(0, -20), (.5, -14), (1, -20)]); i.k('Neck2', rx=-18); i.k('Head', rx=-16); i.w('Head', ry=(8, 1)); i.w('Hips', rz=(.8, 9)); i.w('Lake', y=(.06, 2, 0, .12)); i.w('Cone', sy=(.02, 2, 0, .02))
    # down on its haunches, everything drawn in (.30), and up it goes with a jolt that drives it into the ground
    t = r['Erupt']; t.k('Hips', y=[(0, 0), (.20, -.22), (.27, -.25), (.31, -.06), (.36, -.30), (.52, -.16), (.70, -.04), (1, 0)], rx=[(0, 0), (.2, 3), (.31, -5), (.38, 4), (.6, 0)]); t.k('Cone', sy=[(0, 1.03), (.22, .74), (.28, .72), (.31, 1.40), (.38, 1.12), (.48, 1.22), (.62, 1.04), (1, 1)], sx=[(0, 1), (.24, 1.14), (.31, .86), (.42, 1), (1, 1)], sz=[(0, 1), (.24, 1.14), (.31, .86), (.42, 1), (1, 1)]); t.k('Lake', y=[(0, .12), (.24, -.10), (.31, .42), (.5, .30), (1, 0)]); t.k('Neck', rx=[(0, -20), (.24, 26), (.31, 30), (.44, 16), (.62, -26), (1, -20)], z=[(0, 0), (.24, -.22), (.42, -.10), (.60, 0)]); t.k('Neck2', rx=[(0, -18), (.24, 16), (.60, -20), (1, -14)]); t.k('Head', rx=[(0, -16), (.24, 20), (.44, 14), (.62, -16), (1, 0)]); t.k('Jaw', rx=[(.26, 0), (.32, 34), (.56, 26), (.70, 0)]); t.during(.30, .75).w('Hips', env=[(0, 1), (1, 0)], rz=(2.4, 11))
    # a nod, a sigh, and back in it goes
    d = r['Doze']; d.k('Head', rx=[(0, 0), (.14, 16), (.24, 0), (.36, 14), (.60, 20)], z=[(.44, 0), (.66, -.20)]); d.k('Jaw', rx=[(.22, 0), (.30, 16), (.40, 0)]); d.k('Neck', rx=[(0, -20), (.40, 10), (.66, 24)], z=[(.40, 0), (.68, -.52)]); d.k('Neck2', rx=[(0, -14), (.40, 0)], z=[(.40, 0), (.68, -.26)]); tuck(d, (0, 0), (.36, 0), (.62, 1), (1, 1)); d.k('Hips', y=[(0, 0), (.36, .02), (.62, -.40), (.70, -.36), (.76, -.40), (1, -.40)])
    return r.after('Grumble', 'Wake').into('Grumble', 'Simmer').like('Erupt', 'Simmer').after('Doze', 'Erupt')


def islet():
    s = Sculpt('Islet'); s.crease = 60; rng = np.random.RandomState(21)
    s.paint('sand', 'stone', C(.17, .15, .19), crack=0.); s.paint('wet', 'stone', C(.11, .11, .16), crack=0.); s.paint('rock', 'stone', C(.25, .21, .25), crack=5.); s.paint('lava', 'glow', C(1, .44, .08), hot=C(1, .92, .45), cool=C(.86, .12, .02)); s.paint('char', 'wood', C(.20, .15, .15)); s.paint('foam', 'plain', C(.86, .90, .95), brush=.2); s.paint('shell', 'shell', C(.92, .66, .50)); s.paint('husk', 'wood', C(.30, .20, .14))
    s.bone('Beach', (0, 0, 0)); O = [1 + .09 * math.sin(3 * a + 1) + .06 * math.sin(5 * a) for a in np.linspace(0, TAU, 33)[:-1]]
    ring = lambda k, y: [(math.sin(a) * 2.55 * k * o, y, math.cos(a) * 2.85 * k * o) for a, o in zip(np.linspace(0, TAU, 33)[:-1], O)]
    s.rings([ring(1.0, -.02), ring(.985, .025), ring(.90, .055), ring(.70, .11), ring(.35, .10), ring(.02, .09)], 'sand', cap0=False, bone='Beach'); s.rings([ring(1.045, -.02), ring(1.04, .018), ring(.985, .022)], 'foam', cap0=False, cap1=False, bone='Beach')
    for i, a in enumerate((.35, 1.5, 2.75, 3.9, 5.2)):             # lava finding its way to the sea
        n = 'Run%d' % i; P = [vec(math.sin(a + .10 * math.sin(k * 2.2 + i)) * r * .92, .115 - .075 * max(0, (r - 1.6) / .95), math.cos(a + .10 * math.sin(k * 2.2 + i)) * r) for k, r in enumerate((1.05, 1.35, 1.65, 1.95, 2.25, 2.5))]; s.bone(n, P[0], 'Beach'); s.tube(P, [.05, .085, .065, .10, .075, .03], 'lava', n=6, flat=(1, .35), bone=n); [s.blob(p + [.12 * (-1) ** k, -.01, .05], (.10, .06, .09), 'rock', n=6, k=3, bone=n) for k, p in enumerate(P[1:-1])]
    for i, (x, z, h, k) in enumerate(((-1.95, .9, .62, .42), (-1.75, 1.45, .36, .34), (2.05, -.7, .74, .46), (1.70, -1.5, .40, .36), (-1.2, -2.15, .52, .40), (1.95, 1.35, .30, .28))):
        n = 'Rock%d' % i; s.bone(n, (x, 0, z)); s.spike((x, -.04, z), (x + .08 * rng.randn(), h, z + .08 * rng.randn()), k, 'rock', n=6, steps=2, bone=n); s.spike((x + k * .55, -.04, z + .1), (x + k * .8, h * .5, z + .15), k * .55, 'rock', n=5, steps=1, bone=n)
    for i, (x, z, d) in enumerate(((-1.55, 1.95, -1), (1.45, 2.05, 1))):                                   # what's left of two palms
        n = 'Palm%d' % i; s.bone(n, (x, .06, z)); P = [(x, .0, z), (x + d * .10, .8, z + .05), (x + d * .32, 1.55, z), (x + d * .62, 2.10, z - .05)]; s.tube(bend(P, 7), even([.12, .10, .085, .07]), 'char', n=7, bone=n); [s.ringtube(curve([(k / 3, vec(*p)) for k, p in enumerate(P)], u), .115 - .035 * u, .016, 'husk', n=8, k=4, rot=(90, 0, -d * 22 * u), bone=n) for u in (.12, .26, .40, .54, .68, .82)]; e = vec(*P[-1]); g = 'Frond%d' % i; s.bone(g, e, n)
        for k in range(6):
            a = k * TAU / 6 + .4; q = vec(math.sin(a), 0, math.cos(a)); s.tube([e, e + q * .36 + [0, .16, 0], e + q * .74 + [0, .02, 0], e + q * .90 + [0, -.28, 0]], [.026, .020, .014, .004], 'char', n=4, bone=g); [s.slab([(-.03, 0), (.03, 0), (0, -.24 - .04 * j)], .008, 'char', c=e + q * (.40 + .16 * j) + [0, .12 - .08 * j, 0], rot=(0, math.degrees(a) + 90, 0), bone=g) for j in range(3)]
        s.blob(e + [0, -.05, .06], .075, 'husk', n=7, k=5, bone=g)
    for x, z in ((.9, 2.35), (-.5, 2.5), (2.2, .4)):
        s.blob((x, .085, z), (.075, .045, .06), 'shell', n=8, k=4, bone='Beach')
    return s


def bomb():
    s = Sculpt('Bomb'); s.paint('rock', 'stone', C(.22, .17, .19), crack=5.); s.paint('lava', 'glow', C(1, .50, .10), hot=C(1, .95, .55), cool=C(.95, .16, .03)); s.blob((0, 0, 0), (.20, .18, .22), 'lava', n=9, k=6)
    for i in range(9):
        y = 1 - 2 * (i + .5) / 9; a = i * 2.4; r = math.sqrt(1 - y * y); d = vec(math.sin(a) * r, y, math.cos(a) * r); s.spike(d * .13, d * .285, .115, 'rock', n=5, steps=1)
    return s


def pit():
    """Where one of them came down."""
    s = Sculpt('Pit'); s.paint('rock', 'stone', C(.20, .17, .20), crack=5.); s.paint('lava', 'glow', C(1, .46, .08), hot=C(1, .92, .45), cool=C(.90, .12, .02)); rng = np.random.RandomState(6)
    s.slab([(math.cos(a) * .62, math.sin(a) * .62) for a in np.linspace(0, TAU, 15)[:-1]], .014, 'lava', c=(0, .010, 0), rot=(90, 0, 0))
    for i in range(12):
        a = TAU * i / 12 + .1 * rng.randn(); k = .64 + .05 * rng.randn(); s.box((math.sin(a) * k, .05, math.cos(a) * k), (.36, .15, .20 + .06 * rng.rand()), 'rock', rot=(-26 + 8 * rng.randn(), math.degrees(a), 6 * rng.randn()), bevel=.03, taper=(.8, .7))
    for a in (.4, 1.7, 3.1, 4.4, 5.5):
        s.tube([(math.sin(a) * .60, .014, math.cos(a) * .60), (math.sin(a + .12) * .86, .014, math.cos(a + .12) * .86), (math.sin(a) * 1.12, .012, math.cos(a) * 1.12)], [.05, .035, .006], 'lava', n=4, flat=(1, .3))
    return s


def make(shelf):
    shelf.put(tortoise(), tall=2.75, texels=384, reel=waking); shelf.put(islet(), texels=256); shelf.put(bomb(), texels=64, ground=None); shelf.put(pit(), texels=128)


def sounds(desk):
    rumble = lambda d: band(noise(d), 24, 130) * (1 + .5 * np.sin(span(d) * 17))
    desk.put('Wake', lay((0, rumble(2.0) * env(2.0, (0, .2), (1.1, 1), (2.0, 0)), 1), (.2, moving(1.6, [(0, 500), (1, 900)], [(0, 2500), (1, 5000)]) * env(1.6, (0, 0), (.6, .5), (1.6, 0)), .10)))
    desk.put('Yawn', room(throat(1.7, [(0, 70), (.3, 98), (.6, 104), (1, 48)], 'oh', to='ah', breath=.3, growl=.5, size=1.5, rate=19) * env(1.7, (0, 0), (.4, 1), (1.1, .9), (1.7, 0)), .7, .2))
    desk.put('Belch', lay((0, rumble(1.0) * fall(1.0, .2), 1), (0, moving(.8, [(0, 100), (1, 200)], [(0, 900), (1, 3000)]) * fall(.8, .15), .7), (.05, thump(.4, 62), 1)))
    desk.put('Erupt', room(lay((0, thump(1.0, 46, .24, 3), 1.5), (0, rumble(2.6) * env(2.6, (0, 1), (1.2, .6), (2.6, 0)), 1), (0, moving(2.2, [(0, 200), (.2, 500), (1, 120)], [(0, 9000), (.3, 5000), (1, 900)]) * env(2.2, (0, 1), (.3, .7), (2.2, 0)), .8)), 1.0, .3), .24)
    fallen = lambda f: lay((0, thump(.6, f, .12), 1.2), (0, hiss(.7, 700, 7000) * fall(.7, .07), .8))
    desk.put('Land', room(lay((0, fallen(64), 1), (.05, fallen(74), .8), (.13, fallen(58), .9), (.19, fallen(82), .7), (.1, moving(1.6, [(0, 2500), (1, 3500)], [(0, 8000), (1, 9000)]) * env(1.6, (0, .6), (1.6, 0)), .35)), .8, .25), .23)
    desk.put('Fall', moving(.9, [(0, 1400), (1, 260)], [(0, 3000), (1, 900)]) * env(.9, (0, .1), (.7, 1), (.9, .3)) + .4 * tone(.9, (0, 1500), (1, 300)) * env(.9, (0, 0), (.6, 1), (.9, 0)))
