"""The stages: what each school opens in the middle of the ring for its creature to stand on. Four metres across as they're made here (the game makes
them as big as the spell and its creature want), their tops at height 0; low before and behind, where the film looks on from, and taller at the sides."""
from performance import *          # noqa: F401,F403  (the moves)
from spellkit import *             # noqa: F401,F403  (the workshop)
from spellkit import SETS, Star, shot
from stars_life import bloom


def stage(look, name, **about):
    def keep(fn):
        def build(b):
            b.pieces = []; b.s.flies = True; b.j('Disc', 'Bob', (0, 0, 0)); fn(b); return b
        st = Star(1000 + look, name, **{'tall': 1, 'texels': 384, **about}); st.build = build; st.play = lambda m, st=st: opens(m); SETS[look] = st; return fn
    return keep


def opens(m):
    """The disc spreads, what stands on it comes up round it one after another; at the end it all goes back."""
    P = sorted((j for j in m.bones if j.startswith('P') and j[1:].isdigit()), key=lambda j: int(j[1:])); n = max(1, len(P)); a, i, l = m.arrive, m.idle, m.leave
    a.k('Disc', sx=[(0, .02), (.34, 1.06), (.44, .98), (.52, 1)], sz=[(0, .02), (.34, 1.06), (.44, .98), (.52, 1)], ry=[(0, -120), (.5, 0)]); l.k('Disc', sx=[(.42, 1), (.52, 1.05), (1, .02)], sz=[(.42, 1), (.52, 1.05), (1, .02)], ry=[(.42, 0), (1, 140)])
    for q, j in enumerate(P):
        u = .22 + .42 * q / n; a.k(j, y=[(0, -1.9), (u, -1.9), (u + .22, .07), (u + .30, 0)], s=[(0, .05), (u, .4), (u + .22, 1.04), (u + .30, 1)]); v = .34 * (1 - q / n); l.k(j, y=[(v, 0), (v + .08, .05), (v + .40, -1.9), (1, -1.9)], s=[(v, 1), (v + .40, .4), (1, .05)])
    for q, j in enumerate(x for x in m.bones if x.startswith('Float')):          # what hangs in the air over it
        a.k(j, s=[(0, .02), (.5, .02), (.75, 1.15), (.86, 1)], y=[(.5, -.5), (.78, 0)]); i.w(j, y=(.05, 1, q * .37), rz=(5, 1, q * .29)); i.k(j, ry=[(0, 0), (1, 360 if q % 2 else -360)]); l.k(j, s=[(.05, 1), (.3, 1.2), (.5, .02), (1, .02)])
    for q, j in enumerate(x for x in m.bones if x.startswith('Sway')):
        i.w(j, rz=(3.5, 1, q * .31), rx=(3, 1, q * .23))


def ring_of(b, n, r=1.55, start=0, spread=360, skip=None):
    """Places round it: (joint, angle from ahead in degrees, point, how tall a thing may be there)."""
    for i in range(n):
        a = start + spread * i / n; t = math.radians(a); f = abs((a + 180) % 360 - 180); j = b.j('P%d' % len(b.pieces), 'Bob', (math.sin(t) * r, 0, -math.cos(t) * r)); b.pieces.append(j); yield j, a, np.array([math.sin(t) * r, 0, -math.cos(t) * r]), (.30 if f < 62 else 1.0 if f < 128 else .42)


def disc(b, mat, rim, r=1.95, n=26, wave=.05, deep=.07, inner=None):
    """Its floor: a plate with a rough edge, its top at 0."""
    R = [r * (1 + wave * math.sin(i * 2.4) + wave * .6 * math.sin(i * 5.1 + 1)) for i in range(n)]; P = lambda k, y: [(math.sin(i * math.tau / n) * R[i] * k, y, math.cos(i * math.tau / n) * R[i] * k) for i in range(n)]; b.s.rings([P(.96, -deep), P(1.0, -deep * .4), P(.95, 0), P(.55, .0)], [rim, rim, mat], cap0=False, cap1=True, bone='Disc') if False else None
    b.s.rings([P(1.02, -deep), P(1.0, -deep * .35), P(.94, 0), P(.55, .004), P(.18, .004)], mat, bone='Disc'); return R


@stage(0, 'Fire')
def _(b):
    s = b.s; s.paint('crust', 'stone', C(.26, .20, .22), crack=3.4); s.paint('lava', 'glow', C(1, .42, .08), hot=C(1, .9, .42), cool=C(.84, .12, .04)); s.paint('col', 'stone', C(.34, .27, .30), crack=5.); disc(b, 'crust', 'crust'); s.ringtube((0, .0, 0), 1.72, .055, 'lava', n=30, k=4, rot=(90, 0, 0), sy=1, bone='Disc'); s.ringtube((0, .0, 0), .95, .030, 'lava', n=24, k=4, rot=(90, 0, 0), bone='Disc')
    for i in range(9):
        a = i * math.tau / 9; s.tube([(math.sin(a) * .97, .006, math.cos(a) * .97), (math.sin(a + .10) * 1.30, .010, math.cos(a + .10) * 1.30), (math.sin(a - .04) * 1.70, .006, math.cos(a - .04) * 1.70)], [.020, .034, .026], 'lava', n=4, bone='Disc', flat=(1, .5))
    for j, a, p, h in ring_of(b, 15, 1.62, 12):
        for q in range(3):              # columns of basalt, broken off at every height
            t = q * 2.1 + a; c = p + [.13 * math.sin(t), 0, .13 * math.cos(t)]; k = h * (.95 - .26 * q) * (.72 + .28 * math.sin(a * 1.7)); s.loft([((c[0], -.05, c[2]), .115, .115), ((c[0], k, c[2]), .105, .105), ((c[0], k + .015, c[2]), .085, .085)], 'col', n=6, bone=j)
        if h > .9:
            s.blob(p + [0, .03, 0], (.24, .03, .24), 'lava', n=8, k=2, bone=j); b.shed('flames', j, p + [0, h * .8, 0], 'all', r=.10, k=.9, rate=12)
    b.shed('embers', 'Disc', (0, .05, 0), 'all', r=1.5, k=.9, rate=26); b.shed('smoke', 'Disc', (0, .05, 0), 'all', r=1.6, k=.8, rate=6)


@stage(1, 'Ice')
def _(b):
    s = b.s; s.paint('ice', 'gem', C(.62, .88, 1)); s.paint('iceB', 'gem', C(.34, .66, .98)); s.paint('snow', 'plain', C(.64, .75, .92), brush=.10, edge=.3); disc(b, 'snow', 'iceB', wave=.09)
    for i in range(7):                  # cracks of blue in the snow
        a = i * math.tau / 7 + .3; s.slab([(-.05, .5), (.05, .5), (.11, .95), (.03, 1.5), (-.06, 1.05)], .012, 'iceB', c=(0, .004, 0), rot=euler(0, math.degrees(a), 0) @ euler(90, 0, 0), bone='Disc')
    for j, a, p, h in ring_of(b, 14, 1.60, 6):
        for q in range(4):
            t = q * 1.7 + a; k = h * (1.05 - .20 * q) * (.75 + .25 * math.sin(a * 2.3)); c = p + [.15 * math.sin(t), 0, .15 * math.cos(t)]; s.gem(c + [0, k * .35, 0], .085 + .06 * h, k, 'ice' if q % 2 else 'iceB', n=6, rot=(math.degrees(.30 * math.cos(t)), 0, -math.degrees(.30 * math.sin(t))), bone=j)
        s.blob(p + [0, .0, 0], (.27, .10, .27), 'snow', n=9, k=3, bone=j)
    b.shed('snow', 'Bob', (0, 1.6, 0), 'all', r=1.9, k=1., rate=34); b.shed('mist', 'Disc', (0, .06, 0), 'all', r=1.6, k=1.1, rate=14)


@stage(2, 'Storm')
def _(b):
    s = b.s; s.paint('cloud', 'plain', C(.42, .39, .62), brush=.30, edge=.5); s.paint('cloudB', 'plain', C(.64, .60, .84), brush=.30, edge=.5); s.paint('volt', 'glow', C(1, .92, .40), hot=C(1, 1, .92), cool=C(.70, .45, 1)); s.paint('brass', 'metal', C(.94, .72, .30)); disc(b, 'cloud', 'cloudB', r=1.6)
    for i in range(18):                 # a floor of thundercloud
        a = i * 2.4; r = 1.62 * math.sqrt((i + 4) / 22); s.blob((math.sin(a) * r, -.10 - .05 * (i % 2), math.cos(a) * r), (.44, .16, .44), 'cloudB' if i % 3 else 'cloud', n=9, k=4, bone='Disc')
    for i in range(5):
        a = i * math.tau / 5; P = [np.array([math.sin(a + d) * r, .055, math.cos(a + d) * r]) for r, d in ((.35, 0), (.66, .16), (.80, -.06), (1.24, .14), (1.40, -.02), (1.80, .10))]; s.tube(P, [.045, .05, .045, .04, .03, .008], 'volt', n=4, flat=(1, .4), bone='Disc')
    for j, a, p, h in ring_of(b, 8, 1.66, 22.5):
        if h > .9:                      # lightning rods, with what they've caught
            s.lathe([(.12, 0), (.14, .05), (.05, .12), (.035, .16)], 'brass', n=8, bone=j) if False else s.loft([((p[0], 0, p[2]), .14, .14), ((p[0], .10, p[2]), .10, .10), ((p[0], .16, p[2]), .035, .035), ((p[0], 1.16, p[2]), .025, .025)], 'brass', n=8, bone=j); [s.loft([((p[0], y - .025, p[2]), .035, .035), ((p[0], y - .008, p[2]), .105, .105), ((p[0], y + .012, p[2]), .105, .105), ((p[0], y + .035, p[2]), .030, .030)], 'brass', n=10, bone=j) for y in (.45, .75, 1.02)]; s.blob(p + [0, 1.24, 0], .085, 'volt', n=9, k=5, bone=j); b.shed('bolts', j, p + [0, 1.24, 0], 'all', r=.12, k=.7, rate=9)
        else:
            s.blob(p + [0, .02, 0], (.34, .20, .30), 'cloudB', n=9, k=4, bone=j); s.blob(p * .92 + [.2, .02, .1], (.24, .15, .24), 'cloud', n=8, k=4, bone=j)
    b.shed('smoke', 'Disc', (0, .05, 0), 'all', r=1.7, k=1.3, rate=12, colour=((.42, .38, .62), (.70, .66, .88))); b.shed('bolts', 'Disc', (0, .2, 0), 'all', r=1.5, k=.8, rate=7)


@stage(3, 'Life')
def _(b):
    s = b.s; s.paint('turf', 'fur', C(.34, .62, .24)); s.paint('leafA', 'leaf', C(.30, .66, .24), color2=C(.68, .92, .34)); s.paint('leafB', 'leaf', C(.20, .48, .20), color2=C(.40, .74, .28)); s.paint('bark', 'wood', C(.42, .28, .17)); s.paint('petal', 'leaf', C(1, .55, .74), color2=C(1, .88, .94), veins=False); s.paint('petalB', 'leaf', C(1, .84, .42), color2=C(1, .97, .78), veins=False); s.paint('sap', 'glow', C(.62, 1, .42), hot=C(1, 1, .8), cool=C(.20, .74, .30)); s.paint('cap', 'mushroom', C(.90, .26, .24)); s.paint('stem', 'plain', C(.96, .92, .80)); disc(b, 'turf', 'bark')
    for i in range(16):
        a = i * 2.4; r = 1.7 * math.sqrt((i + 3) / 19); bloom(s, (math.sin(a) * r, .0, math.cos(a) * r), .10 + .03 * (i % 3), 5, 'petal' if i % 2 else 'petalB', 'sap', bone='Disc')
    for i, (j, a, p, h) in enumerate(ring_of(b, 13, 1.62, 8)):
        if h > .9 and i % 2:            # great toadstools at the sides
            s.tube(bend([p, p + [.04, h * .45, .02], p + [0, h * .85, 0]], 3), [.10, .075, .065, .06], 'stem', n=8, bone=j); s.loft([(p + [0, h * .80, 0], .08, .08), (p + [0, h * .78, 0], .34, .34), (p + [0, h * .92, 0], .27, .27), (p + [0, h * 1.02, 0], .10, .10)], 'cap', n=11, bone=j)
        else:                           # ferns and flowers
            for q in range(6):
                t = q * math.tau / 6 + a; L = .30 + .55 * h; s.slab([(-.03, 0), (.03, 0), (.09, .40 * L), (.05, .80 * L), (0, L), (-.05, .80 * L), (-.09, .40 * L)], .012, 'leafA' if q % 2 else 'leafB', c=p, rot=euler(0, math.degrees(t), 0) @ euler(34 + 10 * (q % 2), 0, 0), bone=j, bulge=.01)
            bloom(s, p + [0, .22 + .4 * h, 0], .16, 6, 'petal' if i % 3 else 'petalB', 'sap', (p[0] * .3, 1, p[2] * .3), j, rows=2); s.tube([p, p + [0, .22 + .4 * h, 0]], [.02, .016], 'bark', n=4, bone=j)
    b.shed('petals', 'Bob', (0, .8, 0), 'all', r=1.9, k=.9, rate=16); b.shed('sparkle', 'Disc', (0, .1, 0), 'all', r=1.7, k=.8, rate=16, colour=((.6, 1, .5), (1, 1, .7)), up=.5)


@stage(4, 'Death')
def _(b):
    s = b.s; s.paint('earth', 'stone', C(.24, .21, .25), crack=2.6); s.paint('grave', 'stone', C(.50, .50, .56), crack=4.); s.paint('iron', 'metal', C(.24, .24, .30)); s.paint('soul', 'glow', C(.45, 1, .72), hot=C(.92, 1, .95), cool=C(.10, .60, .46)); s.paint('bone', 'plain', C(.90, .87, .76), edge=.5); s.paint('wax', 'plain', C(.92, .88, .78), edge=.3); disc(b, 'earth', 'earth', wave=.08)
    for i in range(6):
        a = i * math.tau / 6 + .2; s.tube([(math.sin(a) * .7, .004, math.cos(a) * .7), (math.sin(a + .16) * 1.1, .008, math.cos(a + .16) * 1.1), (math.sin(a - .05) * 1.7, .004, math.cos(a - .05) * 1.7)], [.012, .032, .014], 'soul', n=4, bone='Disc', flat=(1, .5))
    for i, (j, a, p, h) in enumerate(ring_of(b, 13, 1.62, 10)):
        R = euler(0, -a, 0)
        if h > .9:                      # headstones that lean, railings between
            if i % 2:
                s.slab([(-.22, 0), (.22, 0), (.22, .62), (.15, .80), (0, .88), (-.15, .80), (-.22, .62)], .12, 'grave', c=p, rot=R @ euler(-7, 0, 9 * math.sin(a)), bone=j, bulge=.01); s.gem(p + R @ np.array([0, .56, .08]), .055, .16, 'soul', n=5, bone=j)
            else:
                for x in (-.18, 0, .18):
                    q = p + R @ np.array([x, 0, 0]); s.tube([q, q + [0, .78, 0]], .018, 'iron', n=5, bone=j); s.spike(q + [0, .76, 0], q + [0, .94, 0], .042, 'iron', n=4, steps=1, bone=j)
                [s.tube([p + R @ np.array([-.24, y, 0]), p + R @ np.array([.24, y, 0])], .015, 'iron', n=4, bone=j) for y in (.18, .62)]
        elif i % 2:                     # candles stuck in skulls
            s.blob(p + [0, .10, 0], (.12, .11, .13), 'bone', n=9, k=5, bone=j); [s.blob(p + R @ np.array([x * .045, .10, .115]), (.03, .034, .02), 'iron', n=6, k=3, bone=j) for x in (-1, 1)]; s.tube([p + [0, .19, 0], p + [0, .30, 0]], .032, 'wax', n=6, bone=j); s.spike(p + [0, .29, 0], p + [0, .42, 0], .026, 'soul', n=5, bone=j); b.shed('souls', j, p + [0, .36, 0], 'all', r=.02, k=.4, rate=6)
        else:
            [s.tube([p + [x, 0, .05 * x], p + [x * 1.4, .14 + .05 * k, 0], p + [x * .8, .24 + .05 * k, .06]], [.022, .020, .006], 'bone', n=5, bone=j) for k, x in enumerate((-.14, -.05, .05, .14))]
    b.shed('mist', 'Disc', (0, .06, 0), 'all', r=1.8, k=1.3, rate=18, colour=((.40, .62, .58), (.72, .90, .84))); b.shed('souls', 'Disc', (0, .1, 0), 'all', r=1.6, k=.8, rate=7)


@stage(5, 'Myth')
def _(b):
    s = b.s; s.paint('marble', 'stone', C(.64, .60, .56), crack=2.4); s.paint('marbleB', 'stone', C(.50, .43, .38), crack=3.); s.paint('gold', 'metal', C(.96, .76, .30)); s.paint('leafA', 'leaf', C(.36, .60, .26), color2=C(.66, .82, .38)); s.paint('sunny', 'glow', C(1, .84, .36), hot=C(1, 1, .86), cool=C(.96, .48, .14)); disc(b, 'marble', 'marbleB', wave=.03); s.ringtube((0, .0, 0), 1.45, .035, 'gold', n=32, k=4, rot=(90, 0, 0), bone='Disc'); s.ringtube((0, .0, 0), .72, .028, 'gold', n=24, k=4, rot=(90, 0, 0), bone='Disc')
    for i in range(12):                 # a sun laid in the floor
        a = i * 30; s.slab([(-.09, .76), (.09, .76), (0, 1.36 if i % 2 == 0 else 1.12)], .014, 'gold' if i % 2 == 0 else 'marbleB', c=(0, .004, 0), rot=euler(0, a, 0) @ euler(90, 0, 0), bone='Disc')
    for i, (j, a, p, h) in enumerate(ring_of(b, 10, 1.66, 18)):
        if h > .9:                      # columns, what's left of them
            k = .85 + .25 * math.sin(i * 2.2); s.loft([(p + [0, .0, 0], .20, .20), (p + [0, .08, 0], .20, .20), (p + [0, .10, 0], .15, .15), (p + [0, k, 0], .13, .13), (p + [.02, k + .06, 0], .09, .10)], 'marble', n=10, bone=j); [s.tube([p + [math.sin(t) * .14, .12, math.cos(t) * .14], p + [math.sin(t) * .125, k - .03, math.cos(t) * .125]], .014, 'marbleB', n=3, bone=j) for t in np.linspace(0, math.tau, 9)[:-1]]
            [s.slab([(0, 0), (.045, .06), (0, .16), (-.045, .06)], .008, 'leafA', c=p + [math.sin(t * 1.3) * .155, .16 + t * .11, math.cos(t * 1.3) * .155], rot=(0, math.degrees(t * 1.3), 50), bone=j) for t in range(7)]
        else:                           # low braziers, fallen drums
            if i % 2:
                s.loft([(p, .07, .07), (p + [0, .10, 0], .05, .05), (p + [0, .15, 0], .16, .16), (p + [0, .22, 0], .19, .19), (p + [0, .19, 0], .14, .14)], 'gold', n=10, bone=j); s.spike(p + [0, .18, 0], p + [0, .40, 0], .10, 'sunny', n=6, bone=j); b.shed('flames', j, p + [0, .26, 0], 'all', r=.06, k=.55, rate=12, colour=((1, .7, .2), (1, .9, .5)))
            else:
                s.loft([(p + [-.16, .13, 0], .13, .13, dict(tilt=(0, 0, 90))), (p + [.16, .13, 0], .13, .13, dict(tilt=(0, 0, 90)))], 'marble', n=10, bone=j)
    b.shed('sparkle', 'Bob', (0, .7, 0), 'all', r=1.8, k=.9, rate=18); b.shed('dust', 'Disc', (0, .05, 0), 'arrive leave', r=1.6, k=1., rate=26, colour=((.85, .80, .70), (1, .96, .86)))


@stage(6, 'Balance')
def _(b):
    s = b.s; s.paint('sand', 'plain', C(.70, .54, .33), brush=.3); s.paint('block', 'masonry', C(.64, .49, .32)); s.paint('gold', 'metal', C(.96, .76, .30)); s.paint('teal', 'plain', C(.22, .66, .66), edge=.4); s.paint('shine', 'glow', C(1, .86, .42), hot=C(1, 1, .9), cool=C(.92, .52, .18)); disc(b, 'sand', 'block', wave=.06); [s.ringtube((0, .0, 0), r, .022, m, n=30, k=4, rot=(90, 0, 0), bone='Disc') for r, m in ((1.50, 'gold'), (1.38, 'teal'), (.70, 'gold'))]
    for i in range(8):
        a = i * 45; s.slab([(-.05, .74), (.05, .74), (.03, 1.32), (-.03, 1.32)], .012, 'teal' if i % 2 else 'gold', c=(0, .004, 0), rot=euler(0, a, 0) @ euler(90, 0, 0), bone='Disc')
    for i, (j, a, p, h) in enumerate(ring_of(b, 10, 1.66, 18)):
        if h > .9:                      # obelisks, alight at the tip
            k = 1.0 + .12 * math.sin(i * 2.); s.box(p + [0, .05, 0], (.34, .10, .34), 'block', bevel=.02, bone=j); s.box(p + [0, .10 + k * .45, 0], (.20, k * .90, .20), 'block', taper=(.66, .66), bone=j); s.gem(p + [0, .12 + k * .95, 0], .085, .26, 'shine', n=4, bone=j); [s.box(p + [0, y, 0], (.205 - .06 * y, .04, .205 - .06 * y), 'teal', bone=j) for y in (.34, .62)]; b.shed('sparkle', j, p + [0, .12 + k, 0], 'all', r=.06, k=.8, rate=6)
        else:                           # dunes, a half-buried step
            s.blob(p + [0, -.02, 0], (.42, .13 + .06 * (i % 2), .28), 'sand', n=10, k=4, rot=(0, -a, 0), bone=j); s.box(p * .9 + [0, .03, 0], (.24, .08, .16), 'block', rot=(0, -a + 12, 4), bevel=.02, bone=j)
    b.shed('sand', 'Disc', (0, .08, 0), 'all', r=1.8, k=1., rate=50); b.shed('swirls', 'Disc', (0, .2, 0), 'arrive leave', r=1.2, k=1.4, rate=12, colour=((1, .80, .46), (1, .95, .75)))


@stage(7, 'General')
def _(b):
    s = b.s; s.paint('rug', 'velvet', C(.30, .20, .56)); s.paint('gold', 'metal', C(.96, .78, .36)); s.paint('starry', 'glow', C(1, .92, .60), hot=C(1, 1, 1), cool=C(.8, .7, 1)); s.paint('page', 'paper', C(.98, .93, .78)); s.paint('cover', 'leather', C(.52, .20, .24)); s.paint('coverB', 'leather', C(.20, .36, .50)); s.paint('wax', 'plain', C(.94, .90, .80), edge=.3); s.paint('wood', 'wood', C(.44, .28, .18)); disc(b, 'rug', 'gold', wave=0); [s.ringtube((0, .0, 0), r, .030, 'gold', n=32, k=4, rot=(90, 0, 0), bone='Disc') for r in (1.78, 1.30)]
    for i in range(8):                  # moons and stars woven in it
        t = i * math.tau / 8; [s.slab([(-.30 * .13, 0), (0, -.30 * .13), (.30 * .13, 0), (0, .15)], .010, 'starry', c=(math.sin(t) * 1.54, .006, math.cos(t) * 1.54), rot=euler(90, 0, 0) @ euler(0, 0, 72 * k), bone='Disc') for k in range(5)]
    [s.slab([(-.12, .10), (.12, .10), (0, 1.12)], .012, 'starry' if k % 2 else 'gold', c=(0, .005, 0), rot=euler(0, 45 * k, 0) @ euler(90, 0, 0), bone='Disc') for k in range(8)]
    for i, (j, a, p, h) in enumerate(ring_of(b, 11, 1.64, 16)):
        if h > .9:                      # stacks of books, a candle on top
            y = 0
            for q in range(5):
                d = .075 + .02 * (q % 2); R = (0, a + 23 * q, 0); s.box(p + [0, y + d / 2, 0], (.40 - .03 * q, d, .30 - .02 * q), 'cover' if q % 2 else 'coverB', rot=R, bevel=.01, bone=j); s.box(p + [0, y + d / 2, 0], (.37 - .03 * q, d * .7, .31 - .02 * q), 'page', rot=R, bone=j); y += d
            s.tube([p + [0, y, 0], p + [0, y + .22, 0]], .040, 'wax', n=7, bone=j); s.spike(p + [0, y + .21, 0], p + [0, y + .36, 0], .030, 'starry', n=5, bone=j); b.shed('flames', j, p + [0, y + .27, 0], 'all', r=.01, k=.28, rate=9)
        else:
            [s.tube([p + [x * .10, 0, z], p + [x * .10, .10 + .08 * k, z]], .034, 'wax', n=6, bone=j) or s.spike(p + [x * .10, .09 + .08 * k, z], p + [x * .10, .20 + .08 * k, z], .024, 'starry', n=5, bone=j) for k, (x, z) in enumerate(((-1, .02), (0, -.05), (1, .04)))]
    for i, a in enumerate((98, 261.5)): # lecterns between the stacks, a book open on each, and what's read out of it going up
        t = math.radians(a); p = np.array([math.sin(t) * 1.62, 0, -math.cos(t) * 1.62]); j = b.j('P%d' % len(b.pieces), 'Bob', p); b.pieces.append(j)
        with s.at(p, (0, -a, 0), bone=j):
            s.box((0, .03, 0), (.36, .06, .30), 'wood', bevel=.015); s.tube([(0, .05, 0), (0, .16, 0), (0, .74, 0), (0, .90, 0)], [.060, .034, .034, .055], 'wood', n=6); s.box((0, .92, 0), (.52, .035, .38), 'wood', rot=(26, 0, 0), bevel=.012); s.box((0, .845, .180), (.52, .045, .025), 'wood', rot=(26, 0, 0))
            for x in (-1, 1):
                q = euler(26, 0, 0); s.box(q @ np.array([x * .122, .034, .01]) + [0, .92, 0], (.25, .026, .31), 'cover' if i % 2 else 'coverB', rot=q @ euler(0, 0, x * 7), bevel=.006); s.box(q @ np.array([x * .118, .056, .01]) + [0, .92, 0], (.225, .034, .285), 'page', rot=q @ euler(0, 0, x * 7))
        b.shed('runes', j, p + [0, 1.05, 0], 'all', way=(0, 1, 0), cone=22, r=.08, k=.8, rate=6)
    b.shed('stars', 'Bob', (0, .6, 0), 'all', r=1.8, k=.8, rate=14)


@stage(8, 'Tech')
def _(b):
    s = b.s; s.paint('deck', 'metal', C(.30, .32, .40)); s.paint('shell', 'metal', C(.82, .85, .90)); s.paint('cyan', 'glow', C(.25, .95, 1), hot=C(1, 1, 1), cool=C(.05, .50, .85)); s.paint('pink', 'glow', C(1, .30, .62), hot=C(1, .9, .95), cool=C(.75, .08, .38)); s.paint('dark', 'plain', C(.09, .10, .15), edge=.4); disc(b, 'deck', 'shell', n=6, wave=0); [s.ringtube((0, .0, 0), r, .022, m, n=6 if r > 1.2 else 26, k=4, rot=(90, 0, 0), bone='Disc') for r, m in ((1.62, 'cyan'), (.86, 'pink'), (.74, 'cyan'))]
    for i in range(6):                  # circuit lines out to its corners
        a = i * math.tau / 6; P = [np.array([math.sin(a + d) * r, .008, math.cos(a + d) * r]) for r, d in ((.88, 0), (1.12, 0), (1.22, .10), (1.58, .10))]; s.tube(P, .016, 'cyan' if i % 2 else 'pink', n=4, bone='Disc'); [s.box((math.sin(a + .32) * r, .008, math.cos(a + .32) * r), (.16, .02, .07), 'shell', rot=(0, math.degrees(a + .32), 0), bone='Disc') for r in (1.0, 1.16, 1.32)]
    for i, (j, a, p, h) in enumerate(ring_of(b, 10, 1.62, 18)):
        R = euler(0, -a, 0)
        if h > .9:                      # pylons with rings of light, server stacks
            s.box(p + [0, .5, 0], (.26, 1.0, .26), 'shell', rot=(0, -a, 0), bevel=.04, taper=(.76, .76), bone=j); [s.box(p + R @ np.array([0, .22 + .17 * q, .118 - .008 * q]), (.15, .07, .02), 'cyan' if (q + i) % 2 else 'pink', rot=(0, -a, 0), bone=j) for q in range(4)]; s.ringtube(p + [0, 1.10, 0], .13, .022, 'cyan', n=12, k=4, rot=(90, 0, 0), bone=j); s.blob(p + [0, 1.10, 0], .060, 'pink', n=8, k=4, bone=j); s.tube([p + [0, .98, 0], p + [0, 1.08, 0]], .030, 'shell', n=6, bone=j); [s.box(p + [0, 1.10, 0], (.25, .014, .022), 'shell', rot=(0, 90 * q - a, 0), bone=j) for q in (0, 1)]; b.shed('sparkle', j, p + [0, 1.1, 0], 'all', r=.06, k=.7, rate=6, colour=((.3, 1, 1), (1, .5, .8)))
        else:
            s.box(p + [0, .07, 0], (.36, .14, .20), 'dark', rot=(0, -a, 0), bevel=.03, bone=j); s.box(p + R @ np.array([0, .145, 0]), (.26, .02, .10), 'cyan' if i % 2 else 'pink', rot=(0, -a, 0), bone=j)
    for i in range(3):                  # signs of light turning on their masts
        a = math.radians((-108, 108, 71)[i]); h = 1.22 + .24 * i; c = np.array([math.sin(a) * 1.58, h, -math.cos(a) * 1.58]); n = b.j('Float%d' % i, 'Bob', c); s.ringtube(c, .20, .018, 'cyan' if i % 2 else 'pink', n=6, k=3, bone=n); s.gem(c, .055, .15, 'cyan', n=4, bone=n); s.tube([c + [0, .20, 0], c + [0, -.18, 0]], .008, 'shell', n=4, bone=n); s.tube([c + [0, -.18, 0], c + [0, -.26, 0], c + [0, -h - .14, 0]], [.034, .020, .024], 'shell', n=6, bone=n); s.box((c[0], .03, c[2]), (.20, .07, .20), 'dark', rot=(0, math.degrees(a), 0), bevel=.02, bone='Disc')
    b.shed('confetti', 'Bob', (0, .5, 0), 'all', r=1.8, k=.7, rate=16, colour=((.3, 1, 1), (1, .35, .65)), gravity=0., up=.5, speed=(.1, .4))


@stage(9, 'Sunfire', texels=512)
def _(b):
    """Sunfire Wyrm's own: its caster stays on it, and the wyrm winds about them and lies down on it, so nothing on it stands higher than a hand."""
    s = b.s; s.paint('glass', 'stone', C(.17, .12, .15), crack=4.); s.paint('plate', 'stone', C(.30, .20, .20), crack=3.); s.paint('lava', 'glow', C(1, .46, .08), hot=C(1, .92, .46), cool=C(.84, .12, .04)); s.paint('sun', 'metal', C(.98, .66, .20)); disc(b, 'glass', 'glass', wave=.03)
    s.ringtube((0, .002, 0), .50, .030, 'sun', n=28, k=4, rot=(90, 0, 0), bone='Disc'); s.ringtube((0, .0, 0), 1.10, .026, 'lava', n=34, k=4, rot=(90, 0, 0), bone='Disc'); s.ringtube((0, .0, 0), 1.46, .040, 'sun', n=36, k=4, rot=(90, 0, 0), bone='Disc')
    for i in range(16):                 # the sun: its rays by turns gold and molten, long and short
        a = i * 22.5; k = 1.06 if i % 2 == 0 else .84; w = .085 if i % 2 == 0 else .060; s.slab([(-w, .54), (w, .54), (w * .5, .5 * (.54 + k)), (0, k), (-w * .5, .5 * (.54 + k))], .014, 'sun' if i % 2 == 0 else 'lava', c=(0, .003, 0), rot=euler(0, a, 0) @ euler(90, 0, 0), bone='Disc')
    for i in range(24):                 # what runs round between the two rings, broken like a river of coals
        a = i * math.tau / 24; r = 1.28 + .05 * math.sin(i * 2.3); s.slab([(-.13, -.045), (.02, -.065), (.13, -.030), (.10, .055), (-.05, .060)], .012, 'lava', c=(math.sin(a) * r, .003, math.cos(a) * r), rot=euler(0, math.degrees(a) + 6 * math.sin(i * 1.7), 0) @ euler(90, 0, 0), bone='Disc')
    for j, a, p, h in ring_of(b, 18, 1.74, 10):          # plates of glass prised up all along the edge, fire under them
        w = 1 + .25 * math.sin(a * 3.1); s.box(p + [0, .015, 0], (.44 * w, .07, .30), 'plate', rot=(9, -a, 5 * math.sin(a * 1.3)), bevel=.02, bone=j); s.blob(p * .985 + [0, .0, 0], (.20 * w, .03, .19), 'lava', n=8, k=2, bone=j)
        if len(b.pieces) % 2 == 0:
            b.shed('flames', j, p + [0, .05, 0], 'all', r=.12, k=.62, rate=9)
    b.shed('embers', 'Disc', (0, .05, 0), 'all', r=1.6, k=.9, rate=30)


# ------------------------------------------------------------------ what bursts out of the floor round who's hit (SpellCinematic: IMPACT_SPIKES), a metre tall, in the schools that have it
@shot(1000)
def _(s):
    """A clump of basalt driven up, split by what drove it."""
    s.paint('col', 'stone', C(.32, .24, .27), crack=5.); s.paint('lava', 'glow', C(1, .46, .08), hot=C(1, .92, .46), cool=C(.84, .12, .04))
    for i, (x, z, r, h, lx, lz) in enumerate(((0, 0, .15, .92, .03, -.02), (.17, .06, .11, .62, .10, .04), (-.15, .09, .12, .70, -.09, .05), (.03, -.17, .11, .48, .02, -.10), (-.09, -.14, .09, .34, -.07, -.08))):
        s.loft([((x, -.06, z), r * 1.12, r * 1.12), ((x + lx * .5, h * .55, z + lz * .5), r, r), ((x + lx, h * .84, z + lz), r * .86, r * .86), ((x + lx * 1.25, h, z + lz * 1.25), r * .16, r * .22)], 'col', n=6, phase=.3 * i)
        q = .7 * i; s.tube([(x + lx * .1 + r * 1.05 * math.sin(q), .02, z + r * 1.05 * math.cos(q)), (x + lx * .4 + r * 1.02 * math.sin(q + .25), h * .34, z + lz * .4 + r * 1.02 * math.cos(q + .25)), (x + lx * .7 + r * .97 * math.sin(q - .10), h * .66, z + lz * .7 + r * .97 * math.cos(q - .10))], [.028, .020, .008], 'lava', n=4)
    s.blob((0, .0, 0), (.36, .075, .34), 'col', n=9, k=3); s.blob((.02, .035, .02), (.25, .060, .24), 'lava', n=8, k=3)


@shot(1001)
def _(s):
    """Ice: long crystals leaning out of one root, snow about their feet."""
    s.paint('ice', 'gem', C(.62, .88, 1)); s.paint('iceB', 'gem', C(.34, .66, .98)); s.paint('snow', 'plain', C(.70, .80, .95), brush=.10, edge=.3)
    for i, (x, z, r, h, ax, az) in enumerate(((0, 0, .13, 1.02, 0, 0), (.13, .05, .085, .74, 6, -16), (-.13, .06, .09, .66, 5, 18), (.05, -.13, .08, .56, -17, -5), (-.07, -.11, .065, .44, -14, 9), (.17, -.07, .055, .36, -8, -24))):
        R = euler(ax, 20 * i, az); s.gem(np.array([x, -.04, z]) + R @ np.array([0, h * .38, 0]), r, h, 'ice' if i % 2 == 0 else 'iceB', n=6, rot=(ax, 20 * i, az), low=.42)
    s.blob((0, .0, 0), (.32, .085, .30), 'snow', n=9, k=3)


@shot(1003)
def _(s):
    """A thorn: a root as thick as an arm, coming up in a curl to a point, thorned all the way, in leaf."""
    s.paint('bark', 'wood', C(.36, .24, .16)); s.paint('thorn', 'plain', C(.82, .74, .50), edge=.4); s.paint('leafA', 'leaf', C(.30, .62, .22), color2=C(.62, .86, .32)); s.paint('petal', 'plain', C(1, .56, .76), edge=.5); s.paint('sun', 'plain', C(1, .84, .30)); s.paint('soil', 'plain', C(.34, .25, .18), brush=.3)
    for i, (P, r) in enumerate((([(.02, -.05, .03), (.13, .26, .06), (.03, .56, -.03), (-.05, .82, .02), (.03, 1.02, .0)], .115), ([(-.13, -.05, .0), (-.23, .20, .05), (-.15, .44, .10), (-.21, .64, .04)], .075), ([(.12, -.05, -.10), (.24, .14, -.13), (.20, .36, -.07), (.28, .50, -.10)], .065))):
        Q = np.array(P, float); s.tube(Q, [r, r * .86, r * .66, r * .40, .006][:len(P) - 1] + [.006], 'bark', n=7)
        for k in range(1, 4 * (len(P) - 1)):
            t = k / 4.; j = int(t); f = t - j; j = min(j, len(P) - 2); c = Q[j] * (1 - f) + Q[j + 1] * f; w = r * (1 - .72 * t / (len(P) - 1)); a = k * 2.3 + i; d = np.array([math.sin(a), .25, math.cos(a)]); s.spike(c + d * w * .6, c + d * (w + .075 + .05 * (k % 2)), w * .30, 'thorn', n=4, steps=2, curl=(0, .02, 0))
        for t, a in (((1.3, 40), (2.2, 165), (2.9, 290)), ((1.4, 215),), ((1.2, 80),))[i]:          # leaves, each on its stalk of the root
            j = int(t); f = t - j; c = Q[j] * (1 - f) + Q[j + 1] * f; w = r * (1 - .72 * t / (len(P) - 1)); q = math.radians(a); s.slab([(-.012, 0), (.012, 0), (.055, .06), (.045, .14), (0, .21), (-.045, .14), (-.055, .06)], .010, 'leafA', c=c + np.array([math.sin(q), 0, math.cos(q)]) * w * .7, rot=(38, a, 0))
    for k in range(5):
        a = k * 72; s.slab([(0, 0), (.040, .045), (0, .10), (-.040, .045)], .010, 'petal', c=(-.20, .66, .04), rot=(62, a, 0))
    s.blob((-.20, .67, .04), .026, 'sun', n=6, k=3); s.blob((0, .0, 0), (.34, .07, .30), 'soil', n=9, k=3)
