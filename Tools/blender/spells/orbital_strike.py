"""Orbital Strike. Whoever casts it does it themselves: a box with an aerial that goes on and on, a button with a lid on it, and a pair of dark glasses. There's somebody at the other end of the aerial, and they were asleep."""
from double import double, hold, moves, shut
from psxkit.shop import *

NAME = 'OrbitalStrike'
ARRIVES, SHOWS, REST = 2.6, 5.0, 8.5
TILT = 22
P = vec(-.10, 1.14, .34)                                       # where they hold the box
LEN = .30                                                      # each of the aerial's four


def tilt(deg):
    a = math.radians(deg); return np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])


def remote():
    """In a left hand, upright, its face (-z) towards whoever's got it. The aerial's at the top right corner: four lengths of it, each in the one before (A1 to A4: up by .30 and they're out)."""
    s = Sculpt('Remote'); s.crease = 40; s.fine = .4; s.paint('case', 'metal', C(.36, .40, .52)); s.paint('edge', 'plain', C(.98, .76, .24), brush=.12); s.paint('dark', 'plain', C(.14, .13, .19)); s.paint('steel', 'metal', C(.78, .82, .92)); s.paint('grip', 'leather', C(.26, .20, .24)); s.paint('red', 'plain', C(.94, .16, .18)); s.paint('cream', 'plain', C(.97, .93, .82), edge=.2); s.paint('clear', 'plain', C(.98, .50, .40), brush=.05)
    s.paint('screen', 'glow', C(.10, .46, .34), hot=C(.2, .7, .5), cool=C(.03, .20, .16)); s.paint('blip', 'glow', C(.6, 1, .6), hot=C(1, 1, 1), cool=C(.4, 1, .5)); s.paint('lamp', 'glow', C(1, .30, .24), hot=C(1, .9, .8), cool=C(.9, .1, .1)); s.bone('Remote', (0, 0, 0)); B = dict(bone='Remote')
    s.box((0, .030, 0), (.170, .200, .062), 'case', bevel=.014, **B); s.box((0, .030, .002), (.178, .188, .030), 'edge', bevel=.008, **B); s.box((0, -.082, .002), (.110, .040, .050), 'grip', bevel=.012, **B); [s.blob((x * .070, .030 + y * .084, -.0305), (.0055, .0055, .003), 'steel', n=8, k=4, **B) for x in (1, -1) for y in (1, -1)]
    # a round screen, and something on it; a stick; and the button, under its lid, with stripes round it
    s.tube([(-.034, .078, -.026), (-.034, .078, -.036)], .0405, 'dark', n=22, **B); s.tube([(-.034, .078, -.034), (-.034, .078, -.0372)], .0335, 'screen', n=22, **B)
    s.bone('Sweep', (-.034, .078, -.0378), 'Remote'); s.box((-.034, .093, -.0380), (.0024, .030, .0014), 'blip', bone='Sweep'); [(s.bone('Blip%d' % k, (-.034 + x, .078 + y, -.0380), 'Remote'), s.blob((-.034 + x, .078 + y, -.0380), (.0040, .0040, .0014), 'blip', n=8, k=4, bone='Blip%d' % k)) for k, (x, y) in enumerate(((-.014, .012), (.010, .017), (.017, -.003), (-.006, -.016)))]
    s.tube([(.044, .076, -.028), (.044, .076, -.036)], [.022, .016], 'dark', n=14, **B); s.bone('Joy', (.044, .076, -.034), 'Remote'); s.tube([(.044, .076, -.034), (.044, .076, -.058)], .0042, 'steel', n=7, bone='Joy'); s.blob((.044, .076, -.062), (.0105, .0105, .0095), 'red', n=11, k=7, bone='Joy')
    s.box((0, -.012, -.031), (.150, .066, .006), 'edge', bevel=.003, **B); [s.box((-.066 + .0265 * k, -.012, -.0345), (.0095, .064, .002), 'dark', rot=(0, 0, -24), **B) for k in range(6) if k not in (2, 3)]; s.tube([(0, -.012, -.030), (0, -.012, -.038)], .0275, 'dark', n=18, **B); s.bone('Go', (0, -.012, -.038), 'Remote'); s.tube([(0, -.012, -.036), (0, -.012, -.047), (0, -.012, -.050)], [.0215, .0215, .0170], 'red', n=18, bone='Go')
    s.bone('Flap', (0, .022, -.036), 'Remote'); F = dict(bone='Flap'); s.box((0, -.012, -.0575), (.064, .066, .005), 'clear', bevel=.002, **F); [s.box((x * .0305, -.012, -.047), (.004, .066, .020), 'clear', bevel=.0015, **F) for x in (1, -1)]; s.box((0, -.0445, -.048), (.064, .004, .020), 'clear', bevel=.0015, **F); s.tube([(-.034, .022, -.037), (.034, .022, -.037)], .0044, 'steel', n=8, **F); s.box((0, -.050, -.056), (.022, .009, .006), 'steel', bevel=.002, **F)
    # the aerial
    a = vec(.062, .130, 0); s.tube([a, a + [0, .016, 0]], [.013, .011], 'dark', n=11, **B); up = 'Remote'
    for k in range(4): b = 'A%d' % (k + 1); r = .0070 - .0013 * k; s.bone(b, tuple(a), up); s.tube([a + [0, .002, 0], a + [0, LEN + .012, 0]], r, 'steel', n=8, bone=b); s.tube([a + [0, LEN + .004, 0], a + [0, LEN + .012, 0]], r * 1.35, 'steel', n=8, bone=b); up = b
    s.bone('Tip', tuple(a + [0, LEN + .012, 0]), 'A4'); s.blob(a + [0, LEN + .022, 0], (.0125, .0125, .0125), 'lamp', n=11, k=8, bone='Tip'); return s


def shades():
    """0's the bridge of a nose; they look along z. Their arms fold (ArmL, ArmR)."""
    s = Sculpt('Shades'); s.crease = 46; s.fine = .4; s.paint('glass', 'plain', C(.07, .06, .11), edge=0.); s.paint('shine', 'glow', C(.75, .85, 1), hot=C(1, 1, 1), cool=C(.5, .6, 1)); s.paint('gold', 'gilt', C(1, .80, .38)); s.bone('Shades', (0, 0, 0)); S = dict(bone='Shades')
    for x in (1, -1):
        Q = [(.012, .014), (.066, .018), (.070, -.002), (.060, -.026), (.036, -.031), (.018, -.020)]; q = [(x * u, v) for u, v in Q]; s.slab(q[::x], .0050, 'glass', c=(0, 0, .004), bone='Shades'); s.tube([(u, v, .005) for u, v in q] + [(q[0][0], q[0][1], .005)], .0028, 'gold', n=5, **S); s.tube([(x * .024, -.012, .0074), (x * .040, .008, .0074)], .0018, 'shine', n=4, **S); s.tube([(x * .034, -.017, .0074), (x * .044, -.004, .0074)], .0011, 'shine', n=4, **S)
        b = 'Arm' + 'LR'[x > 0]; s.bone(b, (x * .070, .012, .002), 'Shades'); s.tube(bend([(x * .070, .012, .002), (x * .074, .012, -.050), (x * .074, .006, -.100), (x * .073, -.012, -.122)], 7), .0030, 'gold', n=5, bone=b)
    s.tube([(-.014, .012, .005), (0, .016, .007), (.014, .012, .005)], .0030, 'gold', n=6, **S); return s


def watcher():
    """The one at the other end: a barrel of gold foil with one great eye (it looks along z), two pairs of blue panels, folded, and a tray for its tea. It's got a mask on. A metre and a half long."""
    s = Sculpt('Watcher'); s.crease = 42; s.paint('foil', 'gilt', C(1, .80, .40)); s.paint('steel', 'metal', C(.74, .78, .88)); s.paint('dark', 'plain', C(.16, .15, .22)); s.paint('cell', 'metal', C(.20, .34, .80)); s.paint('white', 'plain', C(.98, .97, .95), edge=.1); s.paint('iris', 'glow', C(.30, .85, 1), hot=C(.9, 1, 1), cool=C(.1, .4, .9)); s.paint('pupil', 'plain', C(.05, .04, .08), edge=0.); s.paint('mask', 'cloth', C(.52, .30, .72)); s.paint('lash', 'plain', C(1, .92, .74), edge=0.); s.paint('lid', 'gilt', C(.94, .66, .34)); s.bone('Watcher', (0, 0, 0)); B = dict(bone='Watcher')
    with s.at((0, 0, 0), (90, 0, 0), bone='Watcher'): s.lathe([(.05, -.72), (.24, -.70), (.36, -.60), (.42, -.44), (.42, .34), (.46, .40), (.46, .52), (.41, .56), (.38, .50)], 'foil', n=20); s.lathe([(.425, -.30), (.445, -.27), (.445, -.21), (.425, -.18)], 'steel', n=20, cap0=False, cap1=False); s.lathe([(.425, .14), (.445, .17), (.445, .23), (.425, .26)], 'steel', n=20, cap0=False, cap1=False); s.lathe([(.39, .44), (.001, .46)], 'dark', n=20, cap0=False)
    s.blob((0, 0, .36), (.37, .37, .22), 'white', n=20, k=12, **B); s.bone('Pupil', (0, 0, .36), 'Watcher')
    with s.at((0, 0, 0), (90, 0, 0), bone='Pupil'): s.lathe([(.175, .555), (.170, .572), (.090, .592), (.001, .596)], 'iris', n=20, cap0=False); s.lathe([(.090, .592), (.084, .602), (.001, .606)], 'pupil', n=16, cap0=False)
    s.blob((.055, .060, .600), (.026, .030, .012), 'white', n=9, k=6, bone='Pupil')
    for q, y in (('U', 1), ('D', -1)):              # its eyelids: half a bowl each, over the eye
        s.bone('Lid' + q, (0, 0, .36), 'Watcher'); s.rings([[(math.cos(a) * .395 * math.cos(e), y * math.sin(e) * .395, .36 + math.sin(a) * math.cos(e) * .250) for a in np.linspace(0, math.pi, 13)] for e in np.linspace(.02, 1.50, 7)][::1 if y > 0 else -1], 'lid', bone='Lid' + q, closed=False, cap0=False, cap1=False)
    # (the mask: two arcs of lashes sewn on it, a frill, and what holds it on)
    s.bone('Mask', (0, .02, .56), 'Watcher'); K = dict(bone='Mask'); s.slab([(-.37, .10), (-.22, .20), (0, .17), (.22, .20), (.37, .10), (.36, -.10), (.20, -.21), (.05, -.12), (-.05, -.12), (-.20, -.21), (-.36, -.10)], .070, 'mask', c=(0, .01, .615), **K); [s.tube(bend([(x * .18 - .095, .015, .656), (x * .18, -.055, .658), (x * .18 + .095, .015, .656)], 7), .011, 'lash', n=5, **K) for x in (1, -1)]; [s.tube([(x * .18 + u, -.040 + abs(u) * .35, .656), (x * .18 + u * 1.5, -.085 + abs(u) * .3, .655)], .0075, 'lash', n=4, **K) for x in (1, -1) for u in (-.06, 0, .06)]
    [s.tube(bend([(x * .355, .02, .615), (x * .47, .03, .50), (x * .50, .03, .20)], 6), .018, 'mask', n=6, **K) for x in (1, -1)]
    # its panels, two each side: one on the other, up against it, till it wakes
    for q, x in SIDES:
        s.tube([(x * .42, 0, -.05), (x * .56, 0, -.05)], .035, 'steel', n=9, **B); s.bone('Pan' + q, (x * .56, 0, -.05), 'Watcher'); s.bone('Far' + q, (x * 1.06, 0, -.05), 'Pan' + q)
        for b, x0 in (('Pan' + q, .57), ('Far' + q, 1.07)): cx = x * (x0 + .24); s.box((cx, 0, -.05), (.48, .030, .52), 'steel', bevel=.008, bone=b); [s.box((cx + .152 * i, 0, -.05 + .165 * j), (.140, .040, .150), 'cell', bevel=.006, bone=b) for i in (-1, 0, 1) for j in (-1, 0, 1)]
    # a dish on its back; a tray on an arm, for its cup
    s.tube([(0, .40, -.36), (0, .58, -.40)], .022, 'steel', n=8, **B)
    with s.at((0, .60, -.41), (-38, 0, 0), bone='Watcher'): s.lathe([(.02, -.03), (.13, 0), (.20, .07), (.205, .085), (.19, .08), (.12, .02), (.001, .0)], 'white', n=16); s.tube([(0, 0, 0), (0, .15, 0)], .010, 'steel', n=6); s.blob((0, .16, 0), (.024, .024, .024), 'foil', n=9, k=6)
    s.bone('Tray', (.36, -.30, .30), 'Watcher'); s.tube(bend([(.30, -.30, .24), (.44, -.36, .40), (.50, -.30, .58)], 7), .016, 'steel', n=7, bone='Tray'); s.tube([(.50, -.302, .60), (.50, -.290, .60)], [.105, .118], 'steel', n=16, bone='Tray'); return s


def cup():
    """Its tea. Its foot's at 0; a hand high."""
    s = Sculpt('Cup'); s.crease = 46; s.fine = .5; s.paint('china', 'plain', C(.97, .96, .94), edge=.2); s.paint('blue', 'plain', C(.28, .44, .86), brush=.1); s.paint('gold', 'gilt', C(1, .80, .40)); s.bone('Cup', (0, 0, 0)); s.lathe([(.026, 0), (.030, .006), (.024, .012), (.040, .030), (.050, .058), (.053, .084), (.049, .084), (.044, .056), (.030, .024), (.001, .020)], 'china', n=18, bone='Cup'); s.lathe([(.0440, .043), (.0466, .0455), (.0503, .056), (.0518, .0645), (.0500, .067)], 'blue', n=18, bone='Cup', cap0=False, cap1=False); s.ringtube((0, .0845, 0), .0510, .0022, 'gold', n=18, k=4, rot=(90, 0, 0), bone='Cup'); s.tube(bend([(.046, .068, 0), (.080, .066, 0), (.076, .034, 0), (.040, .030, 0)], 8), .0050, 'china', n=6, bone='Cup'); return s


def heavens():
    """Somewhere to be, nine metres round, seen from inside: night, stars, and what it's all going on above."""
    s = Sculpt('Heavens'); s.crease = 80; s.paint('night', 'glow', C(.055, .050, .150), hot=C(.10, .08, .24), cool=C(.03, .03, .09)); s.paint('star', 'glow', C(1, 1, .92), hot=C(1, 1, 1), cool=C(.9, .92, 1)); s.paint('pink', 'glow', C(.34, .16, .44), hot=C(.46, .24, .58), cool=C(.20, .10, .32)); n, k = 18, 10; R = 9.0
    V = [(R * math.sin(p) * math.cos(a), R * math.cos(p), R * math.sin(p) * math.sin(a)) for p in np.linspace(.001, math.pi - .001, k) for a in np.arange(n) * TAU / n]; F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]; g = np.random.RandomState(31)
    c = vec(*V[F[0][0]]); a, b, d = (vec(*V[q]) for q in F[40][:3]); m = (a + b + d) / 3; inward = np.cross(b - a, d - a) @ m < 0; F = [f if inward else f[::-1] for f in F]; band = lambda f: abs(np.mean([V[q] for q in f], 0) @ (vec(.35, .80, .48) / np.linalg.norm([.35, .80, .48]))) < 1.7; [s.mesh(np.array(V), [f for f in F if band(f) == w], m_, orient=False) for w, m_ in ((False, 'night'), (True, 'pink'))]
    for q in range(120):
        u = g.uniform(-1, 1); a = g.uniform(0, TAU); p = vec(math.sqrt(1 - u * u) * math.cos(a), u, math.sqrt(1 - u * u) * math.sin(a)) * 8.6; w = g.choice([.028, .036, .050, .075], p=[.45, .3, .18, .07]); s.blob(p, (w, w, w), 'star', n=4, k=3)
    return s


def world():
    """What it goes round: the top of it, its middle five metres down."""
    s = Sculpt('World'); s.crease = 80; s.paint('sea', 'plain', C(.24, .52, .88), brush=.2); s.paint('land', 'plain', C(.44, .76, .42), brush=.3); s.paint('sand', 'plain', C(.92, .82, .54), brush=.2); s.paint('cloud', 'plain', C(.98, .98, 1), edge=.1); s.paint('air', 'glow', C(.50, .80, 1), hot=C(.8, .95, 1), cool=C(.2, .5, 1)); g = np.random.RandomState(4); n, k = 30, 11; R = 4.2; c = vec(0, -5.6, 0)
    pt_ = lambda p, a, r=R: c + vec(math.sin(p) * math.cos(a), math.cos(p), math.sin(p) * math.sin(a)) * r; V = [pt_(p, a) for p in np.linspace(.001, 1.75, k) for a in np.arange(n) * TAU / n]; F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k - 1) for j in range(n)]; a, b, d = (vec(*V[q]) for q in F[40][:3]); F = [f if np.cross(b - a, d - a) @ ((a + b + d) / 3 - c) > 0 else f[::-1] for f in F]
    H = lambda f: (lambda q: math.sin(q[0] * 1.3 + 1) + math.sin(q[2] * 1.7 + 2) + math.sin((q[0] + q[2]) * .9))(np.mean([V[i] for i in f], 0)); [s.mesh(np.array(V), [f for f in F if lo <= H(f) < hi], m, orient=False) for lo, hi, m in ((-9, .55, 'sea'), (.55, .85, 'sand'), (.85, 9, 'land'))]
    for q in range(16): p, a = g.uniform(.15, 1.2), g.uniform(0, TAU); [s.blob(pt_(p + .05 * i, a + .10 * i / max(.3, math.sin(p)), R + .06), (.24 - .04 * abs(i), .07, .15), 'cloud', n=8, k=5) for i in (-1, 0, 1)]
    return s


def reticle():
    """On the floor, a metre from the middle: where it's going to be."""
    s = Sculpt('Reticle'); s.crease = 50; s.paint('red', 'glow', C(1, .22, .20), hot=C(1, .85, .75), cool=C(.9, .08, .1)); [s.rings([[(math.cos(a) * r, y, math.sin(a) * r) for r, y in ((.90, 0), (.92, .014), (1.0, .014), (1.02, 0))] for a in np.linspace(b + .12, b + TAU / 4 - .12, 8)], 'red') for b in np.arange(4) * TAU / 4 + TAU / 8]; [s.box((math.sin(a) * .84, .008, math.cos(a) * .84), (.050, .014, .44), 'red', rot=(0, math.degrees(a), 0), bevel=.002) for a in np.arange(4) * TAU / 4]; s.blob((0, .008, 0), (.05, .010, .05), 'red', n=10, k=4); return s


def ripple():
    """What runs out along the floor from it: a ring, a metre from the middle."""
    s = Sculpt('Ripple'); s.crease = 60; s.paint('fire', 'glow', C(1, .80, .40), hot=C(1, 1, .85), cool=C(1, .50, .18)); n = 32; s.rings([[(math.cos(a) * r * (1 + .012 * (j % 2)), y, math.sin(a) * r * (1 + .012 * (j % 2))) for j, a in enumerate(np.arange(n) * TAU / n)] for r, y in ((.90, 0), (.96, .035), (1.0, .055), (1.03, 0))], 'fire', cap0=False, cap1=False); return s


def ray():
    """Straight up from 0, a metre of it, one across."""
    s = Sculpt('Ray'); s.crease = 70; s.paint('core', 'glow', C(1, 1, .95), hot=C(1, 1, 1), cool=C(1, .95, .8)); s.paint('gold', 'glow', C(1, .80, .36), hot=C(1, 1, .8), cool=C(1, .55, .15)); s.tube([(0, 0, 0), (0, 1, 0)], .26, 'core', n=9, cap0=False, cap1=False); [s.tube([(math.cos(a + z * 7) * .42, z, math.sin(a + z * 7) * .42) for z in np.linspace(0, 1, 21)], .060, 'gold', n=4) for a in np.arange(4) * TAU / 4]; return s


def dome():
    """What goes up when it comes down: half a ball, a metre, with a crown of flames round the foot of it."""
    s = Sculpt('Dome'); s.crease = 60; s.paint('fire', 'glow', C(1, .62, .20), hot=C(1, 1, .75), cool=C(1, .28, .08)); s.paint('core', 'glow', C(1, .96, .80), hot=C(1, 1, 1), cool=C(1, .85, .45)); n = 18; s.rings([[(math.cos(a) * r * (1 + .05 * (j % 2)), y * (1 + .05 * ((j + i) % 2)), math.sin(a) * r * (1 + .05 * (j % 2))) for j, a in enumerate(np.arange(n) * TAU / n)] for i, (r, y) in enumerate(((1, 0), (.98, .24), (.86, .52), (.62, .80), (.30, .96)))], 'core', cap0=False)
    [s.tube([(math.cos(a) * .95, 0, math.sin(a) * .95), (math.cos(a) * 1.22, .22, math.sin(a) * 1.22), (math.cos(a + .1) * 1.42, .60 + .14 * (j % 3), math.sin(a + .1) * 1.42)], [.16, .13, .004], 'fire', n=5) for j, a in enumerate(np.arange(13) * TAU / 13)]; return s


def scorch():
    """What's left on the floor: a metre round, and still hot in the cracks."""
    s = Sculpt('Scorch'); s.crease = 50; s.paint('soot', 'plain', C(.13, .11, .14), brush=.4); s.paint('hot', 'glow', C(1, .46, .14), hot=C(1, .9, .5), cool=C(.9, .15, .05)); g = np.random.RandomState(9); n = 22; r = [1 + g.uniform(-.16, .16) for _ in range(n)]; s.rings([[(math.cos(a) * r[j] * k, y, math.sin(a) * r[j] * k) for j, a in enumerate(np.arange(n) * TAU / n)] for k, y in ((1.02, 0), (.90, .010), (.40, .016), (.08, .017))], 'soot', cap0=False)
    for a in np.arange(7) * TAU / 7 + .2: q = [vec(math.cos(a) * .10, .020, math.sin(a) * .10)]; [q.append(q[-1] + vec(math.cos(a + g.uniform(-.6, .6)), 0, math.sin(a + g.uniform(-.6, .6))) * .19) for _ in range(4)]; s.tube([vec(p[0], .019 - .004 * i / 4, p[2]) for i, p in enumerate(q)], [.020, .017, .013, .009, .002], 'hot', n=4)
    return s


def walking(s):
    """The double's moves."""
    d = ARRIVES + SHOWS; r = moves(s, dict(Dial=d, Wait=1.6, Walk=REST), loops=('Wait',)); T = lambda *k: [(a / d, v) for a, v in k]; a = r['Dial']; HL, HR = vec(-.245, .845, .035), vec(.245, .845, .035); R = tilt(TILT); at = lambda x, y, z: P + R @ vec(x, y, z); TOP = at(.062, .165, 0); up = lambda h: TOP + R @ vec(0, h, 0) * [1, 1, .4]; J, F, G = at(.044, .070, -.062) + [.02, 0, -.055], at(0, -.060, -.075) + [.01, -.015, -.045], at(0, -.012, -.055) + [.012, .010, -.095]
    a.foot('L', T((0, (0, 0, 0)), (1, (0, 0, 0)))); a.foot('R', T((0, (0, 0, 0)), (.5, (0, 0, 0)), (.64, (.04, .04, 0)), (.78, (.07, 0, .02)), (d, (.07, 0, .02))))
    # up; and up; and up; a word with somebody; one of these, two of those; and the lid
    a.hand('L', T((0, HL), (.08, HL), (.32, vec(-.25, .92, -.09)), (.62, P), (.84, P), (1.06, P + [0, .014, 0]), (1.2, P), (1.28, P), (1.48, P + [0, .018, 0]), (1.62, P), (1.72, P), (2.0, P + [0, .026, .004]), (2.2, P), (6.95, P), (7.08, P + [0, .010, 0]), (7.2, P), (d, P)))
    a.hand('R', T((0, HR), (.44, HR), (.80, up(.02)), (1.08, up(.36)), (1.26, up(.12)), (1.30, up(.12)), (1.52, up(.58)), (1.70, up(.32)), (1.74, up(.32)), (2.02, up(.66)), (2.14, up(.62) + [.10, 0, 0]), (2.42, vec(.20, 1.16, .24)), (4.80, vec(.20, 1.14, .22)), (5.0, J), (5.12, J + [.012, .006, 0]), (5.24, J + [-.006, .012, 0]), (5.36, J + [-.010, -.006, 0]), (5.48, J), (5.72, vec(.12, 1.24, .15)), (5.84, vec(.12, 1.23, .14)), (6.04, vec(.24, 1.42, .30)), (6.12, vec(.22, 1.44, .30)), (6.36, vec(.085, 1.575, .165)), (6.50, vec(.085, 1.575, .160)), (6.72, vec(.20, 1.34, .26)), (6.92, F), (7.00, F), (7.12, F + [0, .075, -.030]), (7.24, vec(.05, 1.16, .13)), (7.40, G), (d, G)))
    hold(a, 'L', rx=T((0, 80), (.08, 80), (.62, TILT), (d, TILT))); hold(a, 'R', rx=T((0, 80), (.44, 80), (.80, 0), (2.02, -10), (2.42, 20), (4.80, 20), (5.0, 8), (5.48, 8), (5.72, 40), (6.04, 10), (6.36, -8), (6.50, -8), (6.72, 20), (6.92, -10), (7.12, -20), (7.40, 6), (d, 6)), ry=T((0, 0), (5.48, 0), (5.72, -60), (6.04, -50), (6.36, -30), (6.72, -10), (6.92, 0)), rz=T((0, 0), (.80, 0), (2.42, 30), (5.0, 60), (5.48, 60), (5.72, 0), (6.04, 0), (6.72, 30), (6.92, 40), (7.40, 62), (d, 62)))
    shut(a, 'L', T((0, .15), (.2, .15), (.36, .85), (d, .85))); shut(a, 'R', T((0, .15), (.70, .2), (.82, .85), (1.08, .85), (1.14, .3), (1.28, .85), (1.52, .85), (1.58, .3), (1.72, .85), (2.02, .85), (2.12, .2), (4.8, .3), (4.98, .8), (5.48, .8), (5.7, .2), (5.84, .85), (6.50, .85), (6.62, .2), (6.92, .5), (7.24, .8), (d, .85)), point=T((0, .15), (.82, .8), (2.02, .8), (4.98, .5), (5.84, .7), (6.62, .1), (6.92, .1), (d, 0)))
    a.k('Hips', y=T((0, 0), (.80, -.03), (1.08, .012), (1.28, -.02), (1.52, .014), (1.72, -.02), (2.02, .020), (2.3, 0), (d, 0)), ry=T((0, 0), (.32, -8), (.62, 0), (d, 0)))
    a.k('Chest', rx=T((0, 0), (.62, 4), (.80, 7), (1.08, -2), (1.28, 5), (1.52, -5), (1.72, 4), (2.02, -9), (2.4, -2), (2.7, -5), (4.8, -4), (5.0, 5), (5.5, 5), (6.04, 0), (6.36, -3), (6.7, -4), (6.92, 6), (d, 6)), ry=T((0, 0), (.32, -10), (.62, 0), (d, 0)))
    a.k('Head', rx=T((0, 0), (.62, 14), (.80, 12), (1.08, -6), (1.28, 4), (1.52, -14), (1.72, -6), (2.02, -22), (2.6, -26), (4.7, -26), (4.95, 16), (5.48, 16), (5.72, 8), (6.04, 4), (6.36, 6), (6.50, -4), (6.72, -5), (6.92, 18), (d, 17)), ry=T((0, 0), (.80, 6), (2.02, 8), (4.7, 6), (4.95, 0), (5.5, 0), (6.04, 10), (6.36, 0), (d, 0)), rz=T((0, 0), (6.50, 0), (6.62, 5), (6.80, 5), (6.95, 0)))
    w = r['Wait']; w.foot('L', [(0, (0, 0, 0)), (1, (0, 0, 0))]); w.foot('R', [(0, (.07, 0, .02)), (1, (.07, 0, .02))]); w.k('Chest', rx=[(0, 6), (.5, 4.5), (1, 6)]); w.k('Head', rx=[(0, 17), (.5, 14), (1, 17)]); w.w('Chest', rz=(.8, 1)); w.hand('L', [(0, P), (1, P)]); w.hand('R', [(0, G), (.25, G + [.008, .006, 0]), (.5, G + [0, .014, 0]), (.75, G + [-.008, .006, 0]), (1, G)]); hold(w, 'L', rx=TILT); hold(w, 'R', rx=6, rz=62); shut(w, 'L', .85); shut(w, 'R', .85, point=0)
    # press; round they turn; and off they walk
    d = REST; T = lambda *k: [(a / d, v) for a, v in k]; f = r['Walk']
    def go(v, yaw, z): c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); return vec(c * v[0] + s_ * v[2], v[1], -s_ * v[0] + c * v[2] + z)
    TURN = [(.34, 0), (.46, 40), (.58, 90), (.70, 140), (.84, 180), (6.20, 180), (6.42, 215), (6.60, 238), (7.40, 238), (7.62, 200), (7.80, 180), (d, 180)]; ALONG = [(.34, 0), (.95, -.02), (1.35, -.17), (1.80, -.51), (2.25, -.85), (2.70, -1.19), (3.00, -1.40), (3.20, -1.54), (3.60, -1.64), (d, -1.64)]; yaw = lambda t_: float(np.interp(t_, *zip(*TURN))); z_ = lambda t_: float(np.interp(t_, *zip(*ALONG))); on = lambda t_, v: (t_, go(v, yaw(t_), z_(t_)))
    def feet(q, x, ks): S = vec(x * .09, .085, -.02); f.foot(q, T(*[(t_, go(S + [ox, u, 0], y, z) - S) for t_, y, z, u, ox in ks]), turn=T(*[(t_, y) for t_, y, z, u, ox in ks]))
    feet('L', -1, [(0, 0, 0, 0, 0), (.36, 0, 0, 0, 0), (.47, 60, 0, .05, 0), (.58, 110, 0, 0, 0), (.72, 110, 0, 0, 0), (.80, 150, 0, .04, 0), (.88, 180, 0, 0, 0), (1.40, 180, 0, 0, 0), (1.60, 180, -.36, .07, 0), (1.80, 180, -.68, 0, 0), (2.30, 180, -.68, 0, 0), (2.50, 180, -1.04, .07, 0), (2.70, 180, -1.36, 0, 0), (3.28, 180, -1.36, 0, 0), (3.44, 180, -1.52, .05, 0), (3.60, 180, -1.64, 0, 0), (6.36, 180, -1.64, 0, 0), (6.46, 210, -1.62, .04, 0), (6.56, 236, -1.60, 0, 0), (7.52, 236, -1.60, 0, 0), (7.62, 200, -1.62, .04, 0), (7.72, 180, -1.64, 0, 0), (d, 180, -1.64, 0, 0)])
    feet('R', 1, [(0, 0, .02, 0, .07), (.50, 0, .02, 0, .07), (.61, 90, 0, .05, .03), (.72, 170, 0, 0, 0), (.95, 180, 0, 0, 0), (1.15, 180, -.18, .07, 0), (1.35, 180, -.34, 0, 0), (1.85, 180, -.34, 0, 0), (2.05, 180, -.70, .07, 0), (2.25, 180, -1.02, 0, 0), (2.80, 180, -1.02, 0, 0), (3.00, 180, -1.40, .07, 0), (3.20, 180, -1.70, 0, 0), (6.24, 180, -1.66, 0, 0), (6.34, 205, -1.68, .04, .02), (6.44, 232, -1.70, 0, .04), (7.62, 232, -1.70, 0, .04), (7.72, 200, -1.68, .04, .02), (7.82, 180, -1.66, 0, 0), (d, 180, -1.66, 0, 0)])
    SIDE_ = vec(-.285, .955, .085); f.hand('L', T((0, P), (.20, P), (.30, P + [0, .01, 0]), on(.46, vec(-.22, 1.06, .26)), on(.58, vec(-.27, .99, .17)), on(.70, SIDE_), on(.84, SIDE_), on(1.35, SIDE_ + [0, .01, -.07]), on(1.80, SIDE_ + [0, .01, .09]), on(2.25, SIDE_ + [0, .01, -.07]), on(2.70, SIDE_ + [0, .01, .09]), on(3.0, SIDE_ + [-.03, .04, .10]), on(3.2, SIDE_ + [-.02, .02, .04]), on(3.6, SIDE_), on(4.88, SIDE_), on(4.96, SIDE_ + [-.02, -.05, .02]), on(5.3, SIDE_), on(6.20, SIDE_), on(6.42, SIDE_), on(6.60, SIDE_), on(7.40, SIDE_), on(7.62, vec(-.20, 1.02, .24)), on(7.80, vec(-.08, 1.08, .34)), on(8.22, vec(-.08, 1.08, .34)), on(d, vec(-.08, 1.08, .34))))
    LOW = vec(.255, .87, .03); FACE = vec(.095, 1.555, .155); HEAD = vec(.10, 1.70, .02); f.hand('R', T((0, G), (.08, G + [0, .012, -.014]), (.14, G + [0, -.002, .030]), (.24, G), on(.46, vec(.22, .98, .16)), on(.58, vec(.25, .90, .08)), on(.70, LOW), on(.84, LOW), on(1.35, LOW + [0, .02, .13]), on(1.80, LOW + [0, .01, -.11]), on(2.25, LOW + [0, .02, .13]), on(2.55, LOW + [0, .01, .02]), on(2.92, FACE), on(3.30, FACE + [0, .012, 0]), on(3.40, FACE), on(3.72, LOW + [0, .05, .10]), on(3.95, LOW), on(4.90, LOW), on(5.08, vec(.27, 1.10, .20)), on(5.26, HEAD), on(5.36, HEAD + [.02, .012, .03]), on(5.46, HEAD), on(5.56, HEAD + [.02, .012, .03]), on(5.68, HEAD), on(5.95, vec(.24, 1.10, .16)), on(6.20, LOW + [0, .04, .04]), on(6.42, vec(.20, 1.36, .22)), on(6.60, FACE), on(6.82, FACE + [0, .085, -.02]), on(7.22, FACE + [0, .085, -.02]), on(7.38, FACE), on(7.48, FACE), on(7.62, vec(.12, 1.70, .26)), on(7.80, vec(.02, 1.90, .33)), on(8.20, vec(-.02, 1.34, .36)), on(8.30, vec(-.01, 1.36, .35)), on(d, vec(.02, 1.36, .34))))
    hold(f, 'L', rx=T((0, TILT), (.30, TILT), (.70, 4), (2.9, 4), (3.05, 16), (3.3, 0), (3.6, 2), (7.40, 2), (7.80, 12), (d, 12)), ry=T(*TURN)); hold(f, 'R', rx=T((0, 6), (.24, 6), (.60, 60), (.84, 80), (2.55, 80), (2.92, -10), (3.40, -10), (3.95, 80), (4.90, 80), (5.26, -30), (5.68, -30), (6.20, 80), (6.60, -10), (7.48, -10), (7.80, 70), (8.30, 70), (d, 70)), ry=T(*[(t_, v + (-40 if 2.8 < t_ < 3.5 or 6.55 < t_ < 7.5 else 0)) for t_, v in [(0, 0)] + TURN[:5] + [(2.55, 180), (2.92, 180), (3.40, 180), (3.72, 180), (6.20, 180), (6.42, 215), (6.60, 238), (7.40, 238), (7.62, 200), (7.80, 180), (d, 180)]]), rz=T((0, 62), (.30, 62), (.60, 0), (7.48, 0), (7.80, 80), (d, 80)))
    shut(f, 'L', T((0, .85), (d, .85))); shut(f, 'R', T((0, .85), (.3, .6), (.6, .3), (2.6, .3), (2.9, .8), (3.4, .8), (3.8, .25), (5.1, .2), (5.7, .2), (6.3, .3), (6.58, .85), (7.45, .85), (7.6, .1), (8.2, .1), (d, .15)), point=T((0, 0), (.3, .2), (.6, .3), (2.6, .3), (2.9, 0), (3.4, 0), (3.8, .25), (6.3, .3), (6.58, .6), (7.45, .6), (7.6, .1), (d, .15)))
    f.k('Hips', ry=T((0, 0), *TURN), z=T((0, 0), *ALONG), y=T((0, 0), (.58, -.04), (.90, 0), (1.15, .012), (1.35, -.022), (1.60, .012), (1.80, -.022), (2.05, .012), (2.25, -.022), (2.50, .012), (2.70, -.022), (3.0, .012), (3.2, -.03), (3.6, 0), (4.88, 0), (4.95, -.055), (5.2, 0), (6.4, -.02), (6.6, 0), (d, 0)), rz=T((0, 0), (.95, 0), (1.35, 3), (1.80, -3), (2.25, 3), (2.70, -3), (3.2, 2), (3.6, 0), (3.9, 2.5), (4.8, 2.5), (5.1, 0)))
    f.k('Chest', rx=T((0, 6), (.30, 3), (.84, -3), (2.95, -3), (3.06, 8), (3.3, 0), (3.9, -4), (4.86, -4), (4.95, 12), (5.25, 6), (5.8, 2), (6.0, -6), (6.4, 0), (6.8, 2), (7.6, 0), (7.8, 5), (d, 4)), ry=T((0, 0), (.95, 0), (1.35, -7), (1.80, 7), (2.25, -7), (2.70, 6), (3.2, 0), (6.20, 0), (6.60, 14), (7.40, 14), (7.7, 0)), rz=T((0, 0), (3.6, 0), (3.9, -3), (4.8, -3), (5.1, 0)))
    f.k('Head', rx=T((0, 17), (.30, 10), (.60, 0), (2.9, 1), (3.06, 7), (3.3, -3), (4.0, -6), (4.86, -7), (4.94, 24), (5.10, 14), (5.40, 24), (5.72, 22), (5.95, -26), (6.16, -24), (6.40, 0), (6.8, 2), (7.3, 6), (7.45, 0), (7.80, -8), (8.20, 10), (d, 4)), ry=T((0, 0), (6.20, 0), (6.45, 28), (6.60, 44), (7.35, 44), (7.62, 0), (d, 0)), rz=T((0, 0), (5.0, 0), (5.1, 6), (5.4, -4), (5.8, 0), (6.9, 0), (7.02, 7), (7.32, 7), (7.5, 0))); return r


def make(shelf):
    shelf.put(double(), texels=128, reel=walking, apart=True); shelf.put(remote(), texels=256, ground=None, apart=True); shelf.put(shades(), texels=64, ground=None, apart=True); shelf.put(watcher(), texels=128, ground=None, apart=True); shelf.put(cup(), texels=64); shelf.put(heavens(), texels=128, ground=None); shelf.put(world(), texels=64, ground=None); shelf.put(reticle(), texels=32); shelf.put(ripple(), texels=32); shelf.put(ray(), texels=32, ground=None); shelf.put(dome(), texels=32); shelf.put(scorch(), texels=32)


def sounds(desk):
    N = lambda m: 440 * 2 ** ((m - 69) / 12); rng = np.random.RandomState(13); tin = lambda f, d_=.4, h=.05: bell(f, d_, (1, 2.35, 3.8, 5.3), half=h); tick = lambda f=1800: lay((0, hiss(.010, 2400, 9000) * fall(.010, .003), 1), (0, tin(f, .06, .010), .5)); sq = lambda m, d_=.08: tone(d_, (0, N(m)), (1, N(m)), shape='square') * env(d_, (0, 0), (.004, .8), (d_ * .7, .5), (d_, 0)) * .5
    desk.put('Swish', moving(.22, [(0, 500), (1, 1700)], [(0, 2600), (1, 6000)]) * env(.22, (0, 0), (.10, 1), (.22, 0)), .06); [desk.put('Up%d' % k, lay((0, moving(.26, [(0, 1600 + 300 * k), (1, 3200 + 400 * k)], [(0, 5200), (1, 9500)]) * env(.26, (0, 0), (.04, .8), (.22, .9), (.26, 0)), .7), (0, tone(.26, (0, 500 + 160 * k), (1, 900 + 260 * k)) * env(.26, (0, 0), (.05, .3), (.26, .5)), .5), (.26, tick(1500 + 250 * k), 1.1)), .08) for k in range(3)]
    desk.put('Ping', room(lay((0, bell(N(93), 1.2, (1, 2.0, 3.0), half=.22), 1), (.34, bell(N(93), .9, (1, 2.0, 3.0), half=.18), .45), (.68, bell(N(93), .7, (1, 2.0, 3.0), half=.15), .2)), 1.2, .5), .08); desk.put('Snore', lay((0, tone(.62, (0, 92), (.5, 120), (1, 86), shape='saw') * env(.62, (0, 0), (.3, .7), (.62, 0)) * (.5 + .5 * np.sign(np.sin(TAU * 26 * span(.62)))), .8), (.66, moving(.5, [(0, 900), (1, 400)], [(0, 2800), (1, 1400)]) * env(.5, (0, 0), (.1, .7), (.5, 0)), .6)), .05)
    desk.put('Wake', lay((0, tone(.16, (0, 300), (1, 1100)) * env(.16, (0, 0), (.03, 1), (.16, 0)), 1), (.10, sq(79, .08), .8), (.20, sq(86, .12), .8)), .08); desk.put('Panel', lay((0, moving(.20, [(0, 500), (1, 1500)], [(0, 2600), (1, 6000)]) * env(.20, (0, 0), (.14, 1), (.20, 0)), .8), (.19, thump(.12, 170, .02, 1.6), 1), (.19, tick(900), 1)), .10); desk.put('Oops', lay((0, tin(2100, .4, .06), .8), (.10, tone(.7, (0, 1500), (1, 420)) * env(.7, (0, 0), (.06, .6), (.7, 0)), .7)), .06)
    desk.put('Lock', lay(*[(.13 * k, sq(84, .06), .8) for k in range(3)], (.42, sq(91, .26), .9)), .06); desk.put('Flick', lay((0, tick(2400), 1), (.05, tick(3100), .7)), .07); desk.put('Cool', lay((0, bell(N(96), .9, (1, 2.76, 5.4), half=.16), .8), (.06, bell(N(103), .8, (1, 2.76, 5.4), half=.14), .6)), .06); desk.put('Flap', lay((0, tick(1300), 1), (.06, tick(1700), .7)), .09); desk.put('Click', lay((0, thump(.06, 300, .010, 1.6), 1), (0, tick(1000), 1.1), (.09, tick(1500), .6)), .12)
    desk.put('Charge', tone(.80, (0, 160), (1, 1500), shape='saw') * env(.80, (0, 0), (.1, .4), (.76, 1), (.80, 0)) * .7 + tone(.80, (0, 320), (1, 3000)) * env(.80, (0, 0), (.4, .3), (.76, .8), (.80, 0)) * .4, .07); [desk.put('Strike%d' % k, room(lay((0, tone(.22, (0, 2600 - 200 * k), (1, 200), shape='saw') * fall(.22, .06), .8), (.03, thump(.6, 74 - 4 * k, .09, 2.2), 1.4), (.03, hiss(.5, 500, 9000) * fall(.5, .07), 1.0)), .8, .3), .17) for k in range(2)]
    desk.put('Great', room(lay((0, thump(1.6, 44, .30, 2.4), 1.6), (0, hiss(1.4, 300, 11000) * fall(1.4, .18), 1.1), (.02, tone(.9, (0, 1900), (1, 60), shape='saw') * fall(.9, .16), .5), (.10, moving(2.4, [(0, 700), (1, 90)], [(0, 6000), (1, 500)]) * env(2.4, (0, 0), (.04, 1), (2.4, 0)), .9)), 1.8, .35), .32); desk.put('Wind', moving(1.4, [(0, 300), (.3, 700), (1, 200)], [(0, 2400), (.3, 5000), (1, 1200)]) * env(1.4, (0, 0), (.15, 1), (1.4, 0)), .09)
    desk.put('Step', lay((0, thump(.09, 120, .018, 1.6), 1), (.01, hiss(.05, 600, 4000) * fall(.05, .012), .4)), .07); desk.put('Falls', tone(.55, (0, 1800), (1, 620)) * env(.55, (0, 0), (.1, .6), (.5, .9), (.55, 0)), .05); desk.put('Clonk', room(lay((0, thump(.10, 340, .018, 1.5), 1.1), (0, tin(1500, .5, .07), 1), (.36, tin(1750, .3, .04), .6), (.52, tin(1900, .2, .03), .4), (.60, tin(1950, .2, .02), .3)), .4, .2), .12); desk.put('Mm', lay((0, sq(55, .16), .8), (.20, sq(52, .30), .8)), .05)
    desk.put('Down', lay(*[(.075 * k, tick(2300 - 260 * k), 1) for k in range(4)], (0, moving(.32, [(0, 3000), (1, 1400)], [(0, 9000), (1, 5000)]) * env(.32, (0, 0), (.05, .7), (.32, 0)), .6)), .08); desk.put('Embers', hiss(1.4, 1200, 7000) * env(1.4, (0, 0), (.2, .5), (1.4, 0)) * (.4 + .6 * (rng.rand(len(span(1.4))) > .97)), .05)
