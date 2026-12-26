"""Sunfire Wyrm's court. The wyrm itself is older than any of this (props_wyrm.py: its head, its jaw, its lengths of body; Scripts/SunfireWyrm.cs flies it).
Here is the place its caster calls it up in: a sun laid in black slate for them to stand on, whose rays lift as it goes by, lamps for it to light, and
behind them another sun on a mast, which comes up when it rears and opens when it roars. And what it leaves of the floor under whoever it breathes on."""
from psxkit.shop import *

NAME = 'SunfireWyrm'
LAMPS = (-98, -62, -28, 28, 62, 98)


def at(deg, r, y=0.):
    a = math.radians(deg); return vec(math.sin(a) * r, y, math.cos(a) * r)


def flat(deg):
    return euler(0, deg, 0) @ euler(90, 0, 0)


def coil(s, c, R, mat, turns=1.6, thick=.06, hand=1, lie=False, bone=None, start=0., up=(0, 1, 0), side=(1, 0, 0), n=17):
    """A curl of cloud: out from its middle, thickening."""
    up, side = vec(*up), vec(*side); P, W = [], []
    for i in range(n):
        u = i / (n - 1); a = start + hand * TAU * turns * u; r = R * (.10 + .90 * u ** .85); P.append(c + side * math.cos(a) * r + up * math.sin(a) * r); W.append(thick * (.45 + .75 * math.sin(math.pi * min(1, .12 + u * .80))))
    s.tube(P, W, mat, n=6, bone=bone); return P[-1]


def court():
    s = Sculpt('Court'); s.crease = 40
    s.paint('slate', 'stone', C(.16, .13, .17), crack=2.); s.paint('slateB', 'stone', C(.24, .17, .20), crack=2.); s.paint('gold', 'metal', C(1, .78, .30)); s.paint('goldD', 'metal', C(.80, .50, .18)); s.paint('molten', 'glow', C(1, .50, .10), hot=C(1, .95, .55), cool=C(.88, .16, .04)); s.paint('amber', 'glow', C(1, .70, .20), hot=C(1, .98, .70), cool=C(.98, .36, .06)); s.paint('lac', 'wood', C(.62, .10, .09), edge=.7); s.paint('lacD', 'wood', C(.40, .06, .08)); s.paint('jade', 'gem', C(.16, .58, .46)); s.paint('coal', 'glow', C(1, .42, .08), hot=C(1, .92, .5), cool=C(.7, .10, .03))
    s.bone('Disc', (0, 0, 0)); ring = lambda r, y, n=40: [at(360 * i / n, r, y) for i in range(n)]
    s.rings([ring(2.16, -.03), ring(2.15, .006), ring(.02, .010)], 'slate', cap0=False, bone='Disc')
    for r0, r1, m, y in ((2.08, 2.17, 'gold', .016), (1.42, 1.50, 'gold', .017), (.66, .72, 'gold', .018)):
        s.rings([ring(r0, .004), ring(r0, y), ring(r1, y), ring(r1, .0)], m, cap0=False, cap1=False, bone='Disc')
    for i in range(16):                 # the sun they stand on
        k = 1.36 if i % 2 == 0 else 1.10; w = .100 if i % 2 == 0 else .070; s.slab([(-w, .74), (w, .74), (w * .62, .5 * (.74 + k)), (0, k), (-w * .62, .5 * (.74 + k))], .012, 'gold' if i % 2 == 0 else 'molten', c=(0, .012, 0), rot=flat(i * 22.5), bone='Disc')
    for i in range(8):
        s.slab([(-.05, .30), (.05, .30), (.085, .44), (0, .60), (-.085, .44)], .012, 'molten', c=(0, .012, 0), rot=flat(i * 45 + 22.5), bone='Disc')
    s.loft([((0, .008, 0), .22, .22), ((0, .018, 0), .21, .21), ((0, .021, 0), .02, .02)], 'gold', n=16, bone='Disc')
    for i in range(12):                 # clouds let into the slate between the rings, each tailing off along it
        a = i * 30 + 8; c = at(a, 1.79, .010); o, t_ = at(a, 1), at(a + 90, 1); coil(s, c, .155, 'gold', 1.35, .017, hand=1 if i % 2 else -1, bone='Disc', up=t_, side=o, n=13); s.tube([c + t_ * .14 * (1 if i % 2 else -1), c + t_ * .30 + o * .06, c + t_ * .46 - o * .02], [.016, .012, .004], 'gold', n=5, bone='Disc')
    for i in range(16):                 # its rays, hinged where they leave the rim; one over from another in length
        a = i * 22.5; n = 'Ray%d' % i; L = .96 if i % 2 == 0 else .66; w = .165 if i % 2 == 0 else .115; s.bone(n, at(a, 2.17, .012)); R = flat(a); s.slab([(-w * .62, .0), (w * .62, .0), (w, L * .34), (w * .52, L * .72), (0, L), (-w * .52, L * .72), (-w, L * .34)], .030, 'gold' if i % 2 == 0 else 'goldD', c=at(a, 2.17, .016), rot=R, bulge=.008, bone=n); s.slab([(-w * .16, L * .10), (w * .16, L * .10), (w * .30, L * .36), (0, L * .80), (-w * .30, L * .36)], .014, 'molten', c=at(a, 2.17, .038), rot=R, bone=n); s.blob(at(a, 2.19, .016), (.070, .034, .070), 'goldD', n=8, k=4, bone=n)
    for i, a in enumerate(LAMPS):       # lamps on feet of cloud, waiting to be lit
        n = 'Lamp%d' % i; c = at(a, 3.42); s.bone(n, c)
        for k in range(3):
            q = a + 120 * k; o = at(q, 1); e = coil(s, c + o * .235 + [0, .098, 0], .085, 'goldD', 1.3, .024, hand=-1, bone=n, side=o, n=11); s.tube([c + o * .16 + [0, .07, 0], c + o * .10 + [0, .20, 0], c + o * .15 + [0, .33, 0]], [.028, .034, .022], 'goldD', n=6, bone=n)
        s.loft([(c + [0, .20, 0], .055, .055), (c + [0, .27, 0], .085, .085), (c + [0, .33, 0], .20, .20), (c + [0, .42, 0], .27, .27), (c + [0, .475, 0], .285, .285), (c + [0, .48, 0], .24, .24), (c + [0, .43, 0], .20, .20), (c + [0, .41, 0], .02, .02)], 'lac', n=14, bone=n); s.ringtube(c + [0, .478, 0], .272, .018, 'gold', n=18, k=5, rot=(90, 0, 0), bone=n); s.ringtube(c + [0, .335, 0], .205, .014, 'gold', n=16, k=5, rot=(90, 0, 0), bone=n)
        for k in range(6):
            s.gem(c + at(a + 60 * k, .262, .405), .024, .045, 'jade', n=5, bone=n)
        m = 'Coal%d' % i; s.bone(m, c + [0, .40, 0], n); s.blob(c + [0, .425, 0], (.19, .055, .19), 'coal', n=11, k=4, bone=m); [s.spike(c + at(a + 72 * k, .10, .42), c + at(a + 72 * k + 20, .05, .60 + .05 * (k % 2)), .045, 'amber', n=5, steps=2, bone=m) for k in range(5)]
    # the other sun: a mast that comes up out of a drum of lacquer between two great clouds
    g = vec(0, 0, -5.3); s.bone('Gate', g)
    s.loft([(g, .64, .52), (g + [0, .10, 0], .64, .52), (g + [0, .12, 0], .56, .45), (g + [0, .20, 0], .54, .43), (g + [0, .22, 0], .44, .36), (g + [0, .86, 0], .37, .31), (g + [0, .88, 0], .42, .35), (g + [0, .98, 0], .42, .35), (g + [0, 1.0, 0], .20, .17)], 'lac', n=10, bone='Gate')
    for y, r in ((.11, .60), (.21, .50), (.87, .40), (.99, .36)):
        s.ringtube(g + [0, y, 0], r, .026, 'gold', n=20, k=5, rot=(90, 0, 0), flat=(1, 1), bone='Gate') if False else s.tube([g + at(a, 1, 0) * [r * 1.02, 1, r * .85] + [0, y, 0] for a in range(0, 361, 24)], .024, 'gold', n=5, bone='Gate')
    for x in (-1, 1):                   # clouds: a big curl, one leaning on it, and one going off along the ground
        coil(s, g + [x * .92, .56, .02], .50, 'gold', 1.55, .085, hand=-x, bone='Gate', side=(x, 0, 0), start=math.pi * .5, n=21); coil(s, g + [x * 1.62, .34, .06], .30, 'goldD', 1.45, .062, hand=-x, bone='Gate', side=(x, 0, 0), start=math.pi * .5); coil(s, g + [x * .52, .96, .10], .24, 'goldD', 1.35, .050, hand=x, bone='Gate', side=(x, 0, 0), start=-math.pi * .4); s.tube([g + [x * 1.80, .07, .05], g + [x * 2.10, .10, .08], g + [x * 2.45, .05, .12]], [.060, .045, .012], 'goldD', n=6, bone='Gate'); s.tube([g + [x * .30, .10, .16], g + [x * .85, .07, .20], g + [x * 1.35, .06, .18]], [.05, .066, .03], 'gold', n=6, bone='Gate'); s.gem(g + [x * .92, .56, .10], .085, .12, 'jade', n=7, bone='Gate')
    # (the mast is drawn as it stands when it's down; it's three metres long and most of that is under the floor)
    c = g + [0, 2.05, 0]; s.bone('Mast', c, 'Gate'); s.loft([(c + [0, -4.0, 0], .10, .10), (c + [0, -1.35, 0], .095, .095)], 'lacD', n=9, bone='Mast'); [s.ringtube(c + [0, -1.45 - .42 * k, 0], .098, .018, 'gold', n=12, k=4, rot=(90, 0, 0), bone='Mast') for k in range(6)]; s.loft([(c + [0, -1.36, 0], .095, .095), (c + [0, -1.30, 0], .16, .13), (c + [0, -1.22, 0], .19, .14), (c + [0, -1.14, 0], .11, .09)], 'gold', n=10, bone='Mast')
    s.bone('Sun', c, 'Mast'); s.ringtube(c, 1.17, .070, 'gold', n=40, k=7, bone='Sun'); s.ringtube(c, .60, .032, 'gold', n=28, k=5, bone='Sun')
    disc = lambda r, z, n=30: [c + [math.sin(TAU * i / n) * r, math.cos(TAU * i / n) * r, z] for i in range(n)]
    s.rings([disc(.02, .070), disc(.62, .050), disc(1.15, .012), disc(1.15, -.012), disc(.62, -.050), disc(.02, -.070)], 'amber', cap0=True, bone='Sun')
    for i in range(10):                 # vanes across it, curved, so that it's seen to turn
        a = TAU * i / 10; P = [c + [math.sin(a + .75 * u ** 1.2) * lerp(.60, 1.15, u), math.cos(a + .75 * u ** 1.2) * lerp(.60, 1.15, u), 0] for u in np.linspace(0, 1, 6)]; s.tube(P, [.046, .052, .050, .046, .042, .036], 'gold', n=6, bone='Sun'); s.gem(c + [math.sin(a + .22) * .30, math.cos(a + .22) * .30, .072], .050, .05, 'gold', n=6, rot=(90, 0, 0), bone='Sun')
    s.blob(c + [0, 0, 0], (.15, .15, .105), 'gold', n=12, k=6, bone='Sun')
    for i in range(16):                 # and its rays, which it keeps in till it's told: straight ones and licking ones by turns
        a = TAU * i / 16; n = 'Beam%d' % i; o, t_ = vec(math.sin(a), math.cos(a), 0), vec(math.cos(a), -math.sin(a), 0); p = c + o * 1.20; s.bone(n, p, 'Mast')
        if i % 2 == 0:
            s.slab([(-.105, -.02), (.105, -.02), (.060, .46), (0, .98), (-.060, .46)], .050, 'gold', c=p, rot=np.stack([t_, o, np.cross(t_, o)], 1), bulge=.018, bone=n)
        else:
            s.tube([p - o * .02, p + o * .20 + t_ * .055, p + o * .42 - t_ * .045, p + o * .62 + t_ * .05, p + o * .76], [.075, .066, .050, .032, .004], 'amber', n=6, bone=n)
    return s


def wave():
    """A ring of flame that runs out across the floor each time it comes round: a metre across the middle of it, drawn out by the film."""
    s = Sculpt('Wave'); s.paint('fire', 'glow', C(1, .56, .12), hot=C(1, .98, .64), cool=C(.96, .20, .04)); s.crease = 60; n = 26
    for i in range(n):
        a = 360 * i / n; h = .26 + .10 * math.sin(i * 2.4); o = at(a, 1); s.spike(at(a, .96, 0), at(a + 5, 1.10, h), .085, 'fire', n=5, steps=3, curl=tuple(o * .10)); s.spike(at(a + 7, 1.02, 0), at(a + 11, 1.20, h * .55), .055, 'fire', n=4, steps=2, curl=tuple(o * .06))
    s.ringtube((0, .018, 0), 1.0, .050, 'fire', n=34, k=4, rot=(90, 0, 0)); return s


def melt():
    """The floor after: glass, with a crust going hard round the edge of it and what was thrown up set where it stood."""
    s = Sculpt('Melt'); s.crease = 38; rng = np.random.RandomState(6); s.paint('crust', 'stone', C(.17, .12, .14), crack=4.); s.paint('melt', 'glow', C(1, .46, .08), hot=C(1, .95, .55), cool=C(.86, .14, .03)); s.paint('glass', 'glass', C(.96, .46, .14), alpha=1.)
    n = 22; R = [1.0 + .10 * math.sin(3 * TAU * i / n) + .07 * math.sin(5 * TAU * i / n + 1) for i in range(n)]; ring = lambda k, y: [at(360 * i / n, k * R[i], y) for i in range(n)]
    s.rings([ring(1.06, -.01), ring(.98, .045), ring(.80, .050), ring(.72, .020), ring(.02, .026)], 'melt', cap0=False)
    for i in range(n):
        a = 360 * (i + .5) / n; r = .92 * (R[i] + R[(i + 1) % n]) / 2; k = .8 + .5 * rng.rand(); s.box(at(a, r, .035), (.20 * k, .075, .17), 'crust', rot=(rng.uniform(-14, 6), a, rng.uniform(-9, 9)), bevel=.022)
    for i in range(6):
        a, r = 60 * i + rng.uniform(-14, 14), rng.uniform(.25, .60); s.box(at(a, r, .026), (.22, .045, .16), 'crust', rot=(rng.uniform(-7, 7), rng.uniform(0, 180), rng.uniform(-7, 7)), bevel=.02)
    for i in range(9):
        a = 40 * i + rng.uniform(-10, 10); h = rng.uniform(.28, .62); s.spike(at(a, .86, .02), at(a + 3, .86 + .42 * h, h), .070, 'glass', n=5, steps=2); s.spike(at(a + 9, .92, .02), at(a + 14, .95 + .20 * h, h * .45), .045, 'glass', n=4, steps=2)
    return s


def make(shelf):
    shelf.put(court(), texels=384); shelf.put(wave(), texels=64, ground=None); shelf.put(melt(), texels=128)


def sounds(desk):
    def gong(f, d, bright):             # one for each time round, each higher
        return room(lay((0, bell(f, d, (1, 1.48, 2.03, 2.76, 3.41, 4.2), half=.9), 1), (0, bell(f * 1.006, d, (1, 1.51, 2.1), half=.7), .6), (0, thump(.3, f * .8, .05, 2), .8), (.01, hiss(d, 900, bright) * fall(d, .35), .35)), 1.6, .35)
    desk.put('Gong1', gong(98, 3.0, 4000), .17); desk.put('Gong2', gong(131, 3.0, 5000), .17); desk.put('Gong3', gong(175, 3.2, 6500), .18)
    desk.put('Out', room(lay((0, moving(.9, [(0, 100), (.5, 700), (1, 200)], [(0, 600), (.45, 9000), (1, 1400)]) * env(.9, (0, 0), (.28, 1), (.9, 0)), 1), (.16, thump(.9, 46, .20, 3), 1.3), (.16, hiss(.9, 200, 7000) * fall(.9, .12), .9)), 1.0, .3), .22)
    desk.put('Past', moving(.75, [(0, 160), (.45, 900), (1, 180)], [(0, 700), (.45, 5200), (1, 900)]) * env(.75, (0, 0), (.32, 1), (.75, 0)), .13)
    chord = lambda d, fs, w=.004: sum(tone(d, f * k, shake=w) / (k ** 1.1) for f in fs for k in (1, 2, 3)) * env(d, (0, 0), (.5, 1), (d * .7, .8), (d, 0))
    desk.put('Opens', room(lay((0, chord(2.6, (147, 220, 294, 370)), .5), (.0, moving(2.4, [(0, 200), (1, 700)], [(0, 1200), (1, 8000)]) * env(2.4, (0, 0), (1.4, .5), (2.4, 0)), .5), (0, bell(294, 2.2, (1, 2.01, 3.03), half=.6), .5)), 1.6, .4), .15)
    desk.put('Through', room(lay((0, thump(.9, 52, .16, 3), 1.2), (0, hiss(.9, 200, 8000) * fall(.9, .10), 1), (.03, moving(.8, [(0, 300), (1, 100)], [(0, 7000), (1, 700)]) * fall(.8, .25), .8)), .9, .3), .22)
    desk.put('Lands', room(lay((0, thump(1.4, 38, .30, 3), 1.3), (0, hiss(1.4, 120, 6500) * fall(1.4, .22), 1), (.10, hiss(1.2, 2500, 9500) * fall(1.2, .3), .5), (0, bell(110, 1.8, (1, 1.48, 2.03), half=.5), .4)), 1.5, .35), .24)
    desk.put('Gone', moving(2.0, [(0, 500), (1, 2200)], [(0, 6000), (1, 9000)]) * env(2.0, (0, 0), (.25, 1), (2.0, 0)), .10)
