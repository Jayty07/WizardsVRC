"""Balance's creatures."""
from performance import *          # noqa: F401,F403  (the moves)
from spellkit import *             # noqa: F401,F403  (the workshop)

SAND, OCHRE, TEAL, NIGHT = C(.90, .74, .46), C(.80, .50, .22), C(.22, .66, .66), C(.12, .12, .34)


def balance(b):
    b.paint('gold', 'metal', C(.96, .76, .30)); b.paint('sand', 'plain', SAND, brush=.3); b.paint('sandB', 'plain', C(.78, .58, .34), brush=.3); b.paint('teal', 'plain', TEAL, edge=.4); b.paint('shine', 'glow', C(1, .86, .42), hot=C(1, 1, .9), cool=C(.92, .52, .18)); b.paint('dark', 'plain', C(.10, .08, .12)); b.paint('ivory', 'plain', C(.98, .94, .82), edge=.3); b.paint('night', 'plain', NIGHT, brush=.12, edge=.3); b.paint('starry', 'glow', C(1, .94, .66), hot=C(1, 1, 1), cool=C(.7, .8, 1))
    for i, c in enumerate((C(1, .30, .30), C(1, .66, .22), C(1, .95, .36), C(.36, .92, .42), C(.34, .66, 1), C(.70, .42, 1))):
        b.paint('hue%d' % i, 'glow', c, hot=lt(c, .6), cool=dk(c, .75))


# ------------------------------------------------------------------ 172: Prism Ray
@star(172, 'Prism Ray', tall=2.5, does='stay', voice='Beast', pitch=1.35, see=.95)
def chameleon(b):
    b.coat('Lizard', reptile=0, skin=[.30, .72, .60], belly=[1, .92, .62], mark=[.86, .46, .30], eyes=[1, .84, .3], brows=8); balance(b); s = b.s
    b.quad(H=.86, L=1.20, G=.32, neck=(.06, .30), nr=(.90, .84, .80), k=1.55, legs=(.125, .095, .070, .066), foot='paw', r=.095, hump=.10, tuck=.95, stance=1.3, digi=.8, haunch=False)
    for i in range(9):                  # a sail of prisms down its back, one for every colour
        z = -.52 + .135 * i; h = (.30, .44, .56, .64, .66, .60, .50, .38, .26)[i]; y = 1.18 + .05 * math.sin(i * .4); n = b.j('Sail%d' % i, 'Chest' if i < 4 else 'Hips', (0, y, z)); s.gem((0, y + h * .28, z), .085, h, 'hue%d' % (i % 6), n=6, rot=(8 - 2 * i, 0, 0), bone=n); b.shed('sparkle', n, (0, y + h * .7, z), 'show attack', r=.05, k=.9, rate=6)
    for x in (-1, 1):                   # turrets of eyes, that look where they please
        n = b.j('Look' + ('L' if x > 0 else 'R'), 'Head', b.put((x * .20, .32, -.08))); p = b.put((x * .20, .32, -.08)); s.loft([(p + [0, 0, 0], .13, .13, dict(tilt=(0, 0, -90 * x))), (p + [x * .08, 0, 0], .115, .115, dict(tilt=(0, 0, -90 * x))), (p + [x * .15, 0, -.01], .070, .070, dict(tilt=(0, 0, -90 * x)))], 'skin', n=9, bone=n); s.blob(p + [x * .16, 0, -.01], .055, 'shine', n=8, k=4, bone=n); s.blob(p + [x * .20, 0, -.015], .028, 'dark', n=6, k=3, bone=n)
    s.gem(b.put((0, .56, -.02)), .10, .36, 'shine', n=6, bone='Head'); P = [(0, .96, .62), (0, .92, .98), (0, 1.12, 1.30), (0, 1.48, 1.30), (0, 1.62, 1.02), (0, 1.40, .88), (0, 1.24, 1.02), (0, 1.32, 1.14)]; b.tail(P, [.17, .145, .12, .10, .085, .070, .055, .03], 'skin', joints=4, n=8, steps=18, loose=None)
    b.mark('mouth', 'Head', b.put((0, .62, -.1))); g = b.put((0, .60, -.02)); b.shed('glow', 'Head', g, 'show', (.50, .86), r=.02, k=1.6, rate=12); b.shed('glow', 'Head', g, 'attack', (.2, .92), r=.02, k=1.9, rate=14); [b.shed('sparkle', 'Head', g, 'show attack', (.5, .9), r=.25, k=1.2, rate=14, colour=(c, lt(C(*c), .5).tolist())) for c in ((1, .4, .4), (.4, 1, .5), (.5, .6, 1))]; return b


@moves(172)
def _(m):
    S = ['Sail%d' % i for i in range(9)]; ripple = lambda c, n, amp=.12, env=None: [c.w(j, env, sy=(amp, n, -i / 9), y=(.02, n, -i / 9)) for i, j in enumerate(S)]; look = lambda c, l, r: (c.k('LookL', ry=l[0], rz=l[1]), c.k('LookR', ry=r[0], rz=r[1])); curl = lambda c, ks: [c.k(j, rx=[(t, v * f) for t, v in ks]) for j, f in (('Tail', .5), ('Tail2', 1.), ('Tail3', 1.3), ('Tail4', 1.))]
    a = m.arrive; [a.k(j, s=[(0, .05), (.10 + .06 * i, .05), (.22 + .06 * i, 1.25), (.32 + .06 * i, 1)]) for i, j in enumerate(S)]; grow(a, .24, .62); a.k('Bob', ry=[(.2, -200), (.62, 0)]); curl(a, [(0, 30), (.6, 30), (.85, -6), (1, 0)]); a.w('Hips', env=[(.6, 0), (.7, 1), (1, .4)], z=(.03, 5))
    s = m.show; look(s, ([(0, 0), (.05, 40), (.12, 40), (.15, -40), (.22, -40), (.26, 0), (.46, 0), (.52, 30), (.86, 30), (.95, 0)], 0), ([(0, 0), (.07, 40), (.10, 40), (.17, -40), (.24, 0), (.46, 0), (.52, -30), (.86, -30), (.95, 0)], 0)); ripple(s, 5, .16); s.w('Hips', env=[(0, 1), (.40, 1), (.46, 0)], z=(.05, 6)); gait(s.during(.24, .46), 2, .22, .14, 'walk', env=[(0, 0), (.2, 1), (.8, 1), (1, 0)], dip=.01); curl(s, [(0, 0), (.44, 0), (.56, 34), (.86, 30), (1, 0)]); [s.k(j, s=[(.48 + .012 * i, 1), (.53 + .012 * i, 1.55), (.86, 1.45), (.96, 1)]) for i, j in enumerate(S)]; roar(s, .68, .24, up=18, jaw=30); s.k('Hips', rx=[(.46, 0), (.56, -12), (.84, -10), (.95, 0)])
    i = m.idle; ripple(i, 1); look(i, ([(0, 0), (.2, 40), (.5, 40), (.6, -30), (.8, -30), (1, 0)], 0), ([(0, 0), (.3, -40), (.4, 30), (.7, 30), (.85, 0)], 0)); i.w('Hips', z=(.03, 2)); curl(i, [(0, 0), (.5, 8), (1, 0)])
    t = m.attack; ripple(t, 4, .2); [t.k(j, s=[(0, 1), (.06 + .035 * i, 1), (.12 + .035 * i, 1.6), (.46, 1.5), (.52, 1.0), (1, 1)]) for i, j in enumerate(S[::-1])]; t.k('Neck', rx=[(0, 0), (.38, -22), (.46, -24), (.53, 18), (.9, 15), (1, 0)]); t.k('Head', rx=[(0, 0), (.38, 14), (.53, -4), (1, 0)]); t.k('Hips', y=[(0, 0), (.42, -.08), (.53, 0)]); t.k('Jaw', rx=[(.48, 0), (.55, 24), (.88, 22), (.95, 0)]); look(t, ([(.3, 0), (.44, 26), (.9, 26), (1, 0)], 0), ([(.3, 0), (.44, -26), (.9, -26), (1, 0)], 0)); curl(t, [(0, 0), (.42, 36), (.53, -14), (.9, -10), (1, 0)])
    k = m.strike; ripple(k, 2); k.k('Head', rz=[(0, 0), (.3, 16), (.6, -16), (.9, 0)]); look(k, ([(0, 0), (.3, 40), (.7, -40), (1, 0)], 0), ([(0, 0), (.3, -40), (.7, 40), (1, 0)], 0))
    l = m.leave; ripple(l, 3); l.k('Head', rx=[(.04, 0), (.16, 24), (.28, 24), (.40, 0)]); curl(l, [(.4, 0), (.6, 34), (1, 34)]); [l.k(j, s=[(.40 + .03 * i, 1), (.48 + .03 * i, 1.3), (.56 + .03 * i, .05)]) for i, j in enumerate(S)]; l.k('Bob', ry=[(.5, 0), (1, 400)]); shrink(l, .56, 1)


# ------------------------------------------------------------------ 173: Sand Djinn
@star(173, 'Sand Djinn', tall=3.4, does='stay', voice='Deep', pitch=.85, see=.98)
def djinn(b):
    b = figure('Spell_173', species='Caracal', build='Hulking', skin=[.80, .56, .34], belly=[.98, .86, .62], mark=[.42, .26, .2], outfit='Vest', main=[.52, .20, .34], second=[.80, .56, .34], trim=[.98, .80, .34], hat='Turban', hatColor=[.96, .90, .74], sash=True, extra=[.98, .74, .30], ghost=True, ghostly=[1, .82, .46], right='None', left='None', beard='Goatee', brows=9, eyes=[.4, 1, .9], glowEyes=True, gem=[1, .8, .4]); s = b.s; balance(s)
    h = b.at('Hips'); n = b.j('Lamp', 'Bob', (0, .10, -.10)); s.loft([((0, .02, -.10), .16, .16), ((0, .06, -.10), .08, .08), ((0, .12, -.10), .20, .16), ((0, .22, -.10), .27, .19), ((0, .30, -.10), .20, .15), ((0, .34, -.10), .07, .07)], 'gold', n=12, bone=n); s.tube([(.20, .20, -.10), (.36, .22, -.10), (.46, .34, -.10)], [.06, .04, .035], 'gold', n=6, bone=n); s.ringtube((-.30, .22, -.10), .09, .020, 'gold', n=9, k=4, bone=n)
    P = [np.array([0, h[1] - .42, .02]), np.array([.10, h[1] - .72, .0]), np.array([.30, .56, -.06]), np.array([.46, .36, -.10])]; s.tube(bend(P, 6), [.22, .19, .15, .11, .08, .05, .025], 'sand', n=8, bone=chain([P[0], P[1]], ['Tail', 'Lamp'], soft=.5))
    for i in range(4):                  # globes of sand that turn about him
        n = 'Globe%d' % i; c = b.at('Chest') + [0, .10, 0]; b.j(n, 'Hips', c); s.blob(c, (.17, .16, .17), 'sand' if i % 2 else 'sandB', n=9, k=5, bone=n); s.ringtube(c, .23, .020, 'gold', n=14, k=3, rot=(70, 0, 20), bone=n); b.shed('sand', n, c, 'arrive show idle attack strike leave', r=.14, k=.8, rate=12)
    for side, x in SIDES:
        [s.ringtube(b.at('Hand' + side) + [0, .06 + .06 * q, .02], .095, .020, 'gold', n=9, k=4, rot=(90, 0, 0), bone='Fore' + side) for q in range(2)]
    b.shed('sand', 'Lamp', (.46, .36, -.10), 'arrive show idle attack strike leave', r=.08, k=1., rate=26); b.shed('sand', 'Tail', h + [0, -.6, 0], 'show attack', r=.6, k=1.3, rate=60); b.shed('swirls', 'Hips', h, 'show attack', (.44, .9), r=.6, k=1.4, rate=14, colour=((1, .80, .46), (1, .95, .75))); b.shed('dust', 'Hips', h, 'arrive leave', r=.5, k=1.4, rate=24, colour=((.85, .68, .42), (1, .9, .66))); return b


@shot(173)
def _(s):
    balance(s); s.blob((0, 0, 0), (.21, .20, .22), 'sand', n=9, k=5); s.ringtube((0, 0, 0), .29, .028, 'gold', n=16, k=4, rot=(64, 0, 24)); [s.spike((.10 * math.sin(a), .10 * math.cos(a), .10), (.16 * math.sin(a + .6), .16 * math.cos(a + .6), .74), .10, 'sandB', n=5, steps=2) for a in (0, 2.1, 4.2)]


@moves(173)
def _(m):
    def ring(c, turns, r=.98, env=None, y=.0):
        for i in range(4):
            c.w('Globe%d' % i, env, x=(r, turns, i / 4), z=(r, turns, i / 4 + .25), y=(.14, turns * 2, i / 4, y))
    cross = lambda c, ks: (c.k('ArmR', rx=[(t, -52 * v) for t, v in ks], ry=[(t, -34 * v) for t, v in ks]), c.k('ArmL', rx=[(t, -44 * v) for t, v in ks], ry=[(t, 34 * v) for t, v in ks]), c.k('ForeR', rx=[(t, -40 * v) for t, v in ks], ry=[(t, -74 * v) for t, v in ks]), c.k('ForeL', rx=[(t, -40 * v) for t, v in ks], ry=[(t, 74 * v) for t, v in ks]))
    a = m.arrive; ring(a, 2, .98, [(0, 0), (.4, .1), (.85, 1), (1, 1)]); a.k('Lamp', x=[(.04, 0), (.08, .06), (.12, -.06), (.16, .06), (.20, -.06), (.24, 0)], y=[(0, .8), (.06, 0)]); a.k('Hips', s=[(0, .02), (.22, .02), (.62, 1.1), (.76, .97), (.88, 1)], y=[(0, -.9), (.22, -.9), (.62, .16), (.8, 0)], ry=[(.2, -720), (.70, 0), (1, 0)]); cross(a, [(0, 1), (.62, 1), (.76, 0), (.9, 1), (1, 1)])
    s = m.show; ring(s, 4, .98, [(0, 1), (.44, 1), (.54, .55), (.62, 1.55), (.84, 1.45), (1, 1)]); s.k('Bob', y=0); cross(s, [(0, 1), (.06, 1), (.12, 0), (.40, 0), (.46, 0), (.90, 0), (1, 1)]); s.k('ArmR', rx=[(.08, 0), (.14, -96), (.34, -100), (.42, 0)], ry=[(.08, 0), (.16, 24), (.24, -24), (.34, 24), (.42, 0)]); s.k('ArmL', rz=[(.08, 0), (.14, -30), (.34, -30), (.42, 0)]); s.both('Arm*', rx=[(.44, 0), (.52, -40), (.61, -150), (.84, -144), (.94, 0)], rz=[(.44, 0), (.52, -14), (.61, 48), (.84, 44), (.94, 0)]); s.k('Chest', rx=[(.44, 0), (.52, 18), (.61, -14), (.84, -11), (.95, 0)], s=[(.50, 1), (.60, 1.10), (.84, 1.08), (.95, 1)]); s.k('Hips', y=[(0, 0), (.44, 0), (.52, -.14), (.61, .30), (.84, .26), (.96, 0)]); roar(s, .69, .24, up=12, jaw=30, chest=0)
    i = m.idle; ring(i, 1); cross(i, [(0, 1), (1, 1)]); i.w('Hips', y=(.05, 1, 0, .02)); breathe(i, 2, 1.4); i.w('Head', ry=(8, 1))
    t = m.attack; ring(t, 3, .98, [(0, 1), (.40, .5), (.46, .45), (.54, 1.9), (.8, 1.3), (1, 1)]); cross(t, [(0, 1), (.12, 0), (.90, 0), (1, 1)]); cast(t, .5, .32, -160, -92); t.k('Hips', y=[(0, 0), (.42, .16), (.53, -.04), (1, 0)], z=[(.1, 0), (.42, -.18), (.53, .14), (.9, .08), (1, 0)]); t.k('Jaw', rx=[(.46, 0), (.54, 26), (.76, 0)])
    k = m.strike; ring(k, 1); cross(k, [(0, 1), (1, 1)]); k.k('Head', rx=[(0, 0), (.2, -12), (.35, 0), (.5, -12), (.65, 0)]); k.k('Jaw', rx=[(.1, 0), (.2, 20), (.35, 6), (.5, 20), (.65, 0)]); k.during(.1, .7).w('Chest', env=[(0, 0), (.2, 1), (.8, 1), (1, 0)], y=(.03, 5))
    l = m.leave; ring(l, 2, .98, [(0, 1), (.4, 1), (.76, 0), (1, 0)]); cross(l, [(0, 1), (.06, 0), (1, 0)]); l.k('ArmR', rx=[(.04, 0), (.14, -120), (.30, -120), (.42, 0)], rz=[(.12, 0), (.17, 20), (.22, -14), (.28, 20), (.34, 0)]); l.k('Hips', s=[(.38, 1), (.48, 1.05), (.84, .02), (1, .02)], y=[(.38, 0), (.84, -.95), (1, -.95)], ry=[(.38, 0), (.84, 1080), (1, 1080)]); l.k('Lamp', y=[(.86, 0), (.90, .10), (.94, 0)], s=[(.93, 1), (1, .03)])


# ------------------------------------------------------------------ 176: Sandstorm
@star(176, 'Sandstorm', tall=2.3, card=.14, does='stay', voice='Spirit', pitch=1.3, see=.92)
def dancer(b):
    b = figure('Spell_176', species='Caracal', build='Slim', skin=[.88, .62, .36], belly=[1, .92, .74], mark=[.40, .24, .18], hair=[.3, .2, .16], outfit='Dress', main=[.90, .52, .24], second=[.22, .62, .62], trim=[1, .84, .40], hat='Circlet', hatColor=[1, .84, .40], sash=True, extra=[.22, .64, .64], right='None', left='None', gem=[.3, .9, .9], eyes=[.35, .95, .85], brows=8); s = b.s; balance(s); s.paint('veil', 'leaf', C(1, .72, .34), color2=C(.24, .72, .72), veins=False)
    for side, x in SIDES:               # a long veil from each hand
        h = b.at('Hand' + side) + [0, -.08, -.04]; P = [h, h + [x * .22, -.10, .12], h + [x * .50, -.24, .30], h + [x * .80, -.44, .40], h + [x * 1.06, -.66, .62]]; b.tail(P, [.03, .13, .17, .17, .05], 'veil', joints=5, n=6, steps=12, flat=(.10, 1), up=(0, 1, .01), root='Hand' + side, name='Veil' + side, loose=(.055, .11, .0012)); b.shed('sand', 'Veil' + side + '4', P[3], 'arrive show idle attack strike leave', r=.15, k=.9, rate=26); s.ringtube(h + [0, .11, .03], .075, .016, 'gold', n=8, k=4, rot=(90, 0, 0), bone='Fore' + side)
    for i in range(3):                  # hoops of sand that rise about her as she spins
        n = b.j('Hoop%d' % i, 'Bob', (0, .10, 0)); s.ringtube((0, .10, 0), .62 + .10 * i, .045 - .008 * i, 'sand' if i % 2 else 'sandB', n=20, k=4, rot=(90, 0, 0), bone=n); b.shed('sand', n, (0, .12, 0), 'show attack', r=.7, k=1.1, rate=40)
    b.shed('swirls', 'Hips', b.at('Hips'), 'show attack', (.30, .92), r=.5, k=1.7, rate=16, colour=((1, .78, .42), (1, .95, .75))); b.shed('dust', 'Bob', (0, .1, 0), 'show attack', (.30, .92), r=.8, k=1.4, rate=36, colour=((.85, .66, .40), (1, .9, .66))); b.shed('sparkle', 'Chest', b.at('Chest'), 'arrive show leave', r=.7, rate=16); return b


@shot(176)
def _(s):
    balance(s)                          # a breaking wave of sand
    for i in range(5):
        x = (i - 2) * .20; h = .62 - .10 * abs(i - 2); s.tube(bend([np.array([x, -.30, .42]), np.array([x, h * .5, .18]), np.array([x * .95, h, -.12]), np.array([x * .85, h * .72, -.44])], 6), [.10, .16, .16, .14, .11, .07, .01], 'sand' if i % 2 else 'sandB', n=6)
    s.blob((0, -.22, .15), (.52, .16, .40), 'sandB', n=10, k=4)


@moves(176)
def _(m):
    hoops = lambda c, ks, n: [(c.k('Hoop%d' % i, y=[(t, v * (.55 + .62 * i)) for t, v in ks], sx=[(t, .30 + .70 * min(1, v)) for t, v in ks], sz=[(t, .30 + .70 * min(1, v)) for t, v in ks], sy=[(t, .02 + .98 * min(1, v * 2)) for t, v in ks]), c.w('Hoop%d' % i, rx=(7, n, i / 3), rz=(7, n, i / 3 + .25))) for i in range(3)]
    a = m.arrive; hoops(a, [(0, 1.4), (.50, 1), (.80, 0), (1, 0)], 3); grow(a, .10, .64); a.k('Bob', ry=[(0, -1440), (.70, 0), (1, 0)]); a.both('Arm*', rz=[(0, 84), (.62, 80), (.86, 0)]); a.k('Hips', rx=[(.72, 0), (.84, 8), (1, 0)])
    s = m.show; s.k('ArmR', rx=[(0, 0), (.07, -150), (.18, -150), (.26, -60), (.34, 0)], rz=[(0, 0), (.07, 10), (.18, 50), (.30, 0)]); s.k('ArmL', rx=[(.04, 0), (.13, -60), (.20, -150), (.28, -150), (.36, 0)], rz=[(.04, 0), (.13, -60), (.20, -10), (.28, -50), (.36, 0)]); s.w('Hips', env=[(0, 0), (.05, 1), (.30, 1), (.36, 0)], rz=(9, 4), ry=(10, 2)); s.k('Head', rz=[(.02, 0), (.10, 12), (.20, -12), (.30, 0)]); s.k('Bob', ry=[(.32, 0), (.44, 540), (.86, 2880), (1, 2880)], y=[(.40, 0), (.60, .45), (.80, .45), (.90, 0)]); hoops(s, [(0, 0), (.34, 0), (.60, 1), (.82, 1.05), (.94, 0), (1, 0)], 5); s.both('Arm*', rz=[(.32, 0), (.42, 86), (.60, 96), (.72, 150), (.82, 150), (.92, 40), (1, 0)], rx=[(.6, 0), (.72, 0)]); s.k('Chest', rx=[(.44, 0), (.60, -12), (.82, -14), (.92, 0)]); m.cries.append(.56)
    i = m.idle; hoops(i, [(0, 0), (1, 0)], 1); i.w('Hips', rz=(6, 2), ry=(8, 1)); i.wboth('Arm*', odd=True, rx=(18, 1, 0, -30), rz=(16, 1, .25, 34)); i.w('Head', rz=(-7, 2)); i.w('Hand', rx=0) if False else None
    t = m.attack; t.k('Bob', ry=[(0, 0), (.14, -30), (.48, 1080), (1, 1080)], y=[(.12, 0), (.36, .35), (.50, 0)]); hoops(t, [(0, 0), (.16, .2), (.40, 1.1), (.50, .8), (.58, 0), (1, 0)], 4); t.both('Arm*', rz=[(0, 34), (.20, 92), (.44, 110), (.52, 10), (.80, 14), (1, 34)], rx=[(0, -30), (.44, -20), (.52, -98), (.80, -90), (1, -30)]); t.k('Chest', rx=[(.1, 0), (.42, -12), (.53, 24), (.80, 16), (1, 0)]); t.foot('L', [(.48, (0, 0, 0)), (.53, (0, 0, .30)), (.82, (0, 0, .30)), (.95, (0, 0, 0))]) if m.legs else None
    k = m.strike; hoops(k, [(0, 0), (1, 0)], 1); k.k('Bob', ry=[(0, 0), (.5, 360), (1, 360)]); k.both('Arm*', rz=[(0, 34), (.4, 80), (1, 34)], rx=[(0, -30), (1, -30)])
    l = m.leave; hoops(l, [(0, 0), (.44, 0), (.70, 1), (1, 1.5)], 3); l.both('Arm*', rz=[(0, 34), (.16, 70), (.30, 70), (.44, 40), (.7, 100), (1, 150)], rx=[(0, -30), (.16, 20), (.30, 20), (.5, 0)]); l.k('Chest', rx=[(.04, 0), (.16, 34), (.30, 32), (.42, 0)]); l.k('Bob', ry=[(.40, 0), (1, 1440)]); shrink(l, .62, 1)


# ------------------------------------------------------------------ 178: Sphinx of Scales
def headdress(b, a='gold', c='teal', k=1.0):
    """Striped cloth down both sides of its face, a band across its brow."""
    s, p = b.s, b.put
    for x in (-1, 1):
        for i in range(7):
            s.box(p((x * (.20 + .030 * i - .004 * i * i), .46 - .085 * i, .06 + .015 * i)), (.10 * k, .085 * k, .26 * k), a if i % 2 else c, rot=(0, 0, x * (6 + 4 * i)), bevel=.012, bone='Head')
    [s.box(p((0, .53 - .02 * i, .02 + .075 * i)), (.40 * k, .055 * k, .085 * k), a if i % 2 else c, rot=(-14 + 16 * i, 0, 0), bevel=.012, bone='Head') for i in range(4)]; s.gem(p((0, .50, -.20)), .045, .15, 'shine', n=6, bone='Head')


@star(178, 'Sphinx of Scales', tall=3.1, does='stay', voice='Beast', pitch=.75, see=.98)
def scales(b):
    b.coat('Lioness', skin=[.86, .68, .40], belly=[.98, .90, .68], mark=[.52, .36, .20], hair=[.2, .16, .14], eyes=[.3, .9, .9], brows=8); balance(b); b.paint('quillA', 'leaf', C(1, .84, .42), color2=C(.22, .62, .64), veins=False); b.paint('quillB', 'leaf', C(.24, .64, .66), color2=C(.96, .90, .62), veins=False); b.paint('covert', 'leaf', C(.98, .92, .68), color2=C(.96, .74, .32), veins=False); s = b.s
    b.quad(H=1.02, L=1.40, G=.31, neck=(.40, .34), nr=(.96, .80, .68), k=1.30, legs=(.135, .100, .070, .066), foot='paw', r=.105, hump=.08, tuck=.84); headdress(b)
    s.belt(tuple(b.at('Neck') + [0, .02, .02]), .30, .30, .12, .02, 'gold', n=12, bone='Chest')
    for side, x in SIDES:
        b.feathered(side, (.18, 1.38, -.26), 1.15, .60, ('skin', ['quillA', 'quillB'], 'covert'), rows=(9, 8), arm=.055)
    # the scales, on a standard strapped to its shoulders: the beam slides up it as they're raised
    c = np.array([0, 2.62, -.40]); s.tube([(0, 1.34, -.36), (0, 1.90, -.40), c + [0, .46, 0]], [.050, .032, .022], 'gold', n=7, bone='Chest'); s.gem(c + [0, .52, 0], .055, .16, 'shine', n=6, bone='Chest'); s.loft([((0, 1.42, -.37), .11, .11), ((0, 1.50, -.375), .08, .08), ((0, 1.54, -.38), .045, .045)], 'gold', n=8, bone='Chest'); b.j('Beam', 'Chest', c); s.tube([c + [-.62, 0, 0], c, c + [.62, 0, 0]], [.020, .040, .020], 'gold', n=6, bone='Beam'); s.gem(c + [0, .08, 0], .08, .30, 'shine', n=6, bone='Beam')
    for side, x in SIDES:
        n = b.j('Pan' + side, 'Beam', c + [x * .62, 0, 0]); q = c + [x * .62, -.50, 0]; [s.tube([c + [x * .62, 0, 0], q + [.15 * math.sin(a), .02, .15 * math.cos(a)]], .008, 'gold', n=3, bone=n) for a in (0, 2.1, 4.2)]; s.loft([(q + [0, -.06, 0], .06, .06), (q + [0, -.03, 0], .17, .17), (q + [0, .03, 0], .22, .22), (q + [0, .0, 0], .16, .16)], 'gold', n=12, bone=n)
        if x > 0:
            s.slab([(0, -.05), (.05, .05), (.04, .26), (0, .36), (-.04, .26), (-.05, .05)], .012, 'covert', c=q + [0, .04, 0], rot=(-20, 0, 16), bone=n)
        else:
            s.blob(q + [0, .06, 0], (.09, .10, .09), 'shine', n=9, k=5, bone=n)
        b.shed('sparkle', n, q, 'show idle attack', r=.12, k=.9, rate=9)
    b.tail([(0, 1.14, .82), (0, 1.06, 1.20), (.05, 1.30, 1.44), (0, 1.56, 1.36)], [.055, .045, .040, .035], 'skin', joints=3, n=6, steps=8, loose=(.10, .2, .001)); s.blob((0, 1.62, 1.34), (.07, .12, .07), 'mark', n=7, k=4, bone='Tail3'); b.mark('mouth', 'Beam', c + [0, -.2, -.2]); b.shed('runes', 'Chest', (0, 1.6, 0), 'show attack', (.40, .92), r=1.0, k=1.1, rate=14); b.shed('glow', 'Beam', c, 'show attack', (.46, .92), r=.02, k=1.8, rate=10); b.shed('feathers', 'Chest', (0, 1.4, 0), 'arrive leave', r=.7, rate=12, colour=((1, .85, .5), (.5, .9, .9))); return b


@shot(178)
def _(s):
    balance(s); s.loft([((0, 0, -.30), .06, .06, dict(tilt=(-90, 0, 0))), ((0, 0, -.22), .22, .22, dict(tilt=(-90, 0, 0))), ((0, 0, .10), .26, .26, dict(tilt=(-90, 0, 0))), ((0, 0, .16), .20, .20, dict(tilt=(-90, 0, 0)))], 'gold', n=10); s.ringtube((0, 0, .20), .10, .03, 'gold', n=8, k=4, rot=(0, 90, 0)); s.gem((0, 0, -.30), .11, .34, 'shine', n=6, rot=(-90, 0, 0))


@moves(178)
def _(m):
    tip = lambda c, ks: (c.k('Beam', rz=ks), c.k('PanL', rz=[(t, -v) for t, v in ks]), c.k('PanR', rz=[(t, -v) for t, v in ks])); fold = lambda c, ks: (c.both('Wing*', ry=[(t, 58 * v) for t, v in ks], rz=[(t, 18 * v) for t, v in ks]), c.both('Wing2*', ry=[(t, 46 * v) for t, v in ks]))
    sit = lambda c, ks: (c.k('Hips', rx=[(t, -24 * v) for t, v in ks], y=[(t, -.18 * v) for t, v in ks]), c.k('Neck', rx=[(t, 14 * v) for t, v in ks]), c.k('Head', rx=[(t, 8 * v) for t, v in ks]))
    a = m.arrive; a.k('Bob', y=[(0, 6), (.46, .4), (.60, 0)], z=[(0, -4.5), (.46, -.6), (.60, 0)], rx=[(0, 24), (.40, 12), (.52, -14), (.62, 0)]); fold(a, [(0, 0), (.62, 0), (.84, 1), (1, 1)]); flap(a.during(0, .62), 3, amp=40, mid=14, bob=0); a.air([(0, 1), (.52, 1), (.60, 0)]); a.both('Leg*', rx=0) if False else None; sit(a, [(.66, 0), (.88, 1), (1, 1)]); a.k('Beam', s=[(0, .02), (.60, .02), (.80, 1.15), (.92, 1)], ry=[(.6, -360), (.9, 0)]); tip(a, [(.8, 0), (.88, 10), (.96, -5), (1, 0)])
    s = m.show; sit(s, [(0, 1), (.46, 1), (.56, 0), (.88, 0), (1, 1)]); fold(s, [(0, 1), (.46, 1), (.58, -.1), (.86, 0), (1, 1)]); s.both('Wing*', rz=[(.50, 0), (.60, 40), (.84, 34), (.94, 0)]); tip(s, [(0, 0), (.08, 22), (.16, 16), (.24, -24), (.32, -18), (.38, 14), (.42, -8), (.46, 0), (.60, 0), (.64, -26), (.86, -24), (1, 0)]); s.k('Head', ry=[(0, 0), (.08, -20), (.18, -20), (.24, 20), (.34, 20), (.42, 0)]); s.k('Beam', ry=[(.46, 0), (.60, 360), (1, 360)], y=[(.46, 0), (.60, .22), (.86, .2), (.97, 0)], s=[(.46, 1), (.60, 1.3), (.86, 1.25), (.97, 1)]); roar(s, .70, .22, up=20, jaw=26)
    i = m.idle; sit(i, [(0, 1), (1, 1)]); fold(i, [(0, 1), (.5, .94), (1, 1)]); tip(i, [(0, 0), (.25, 9), (.5, 0), (.75, -9), (1, 0)]); breathe(i, 2, 1.1); i.w('Tail', ry=(20, 1))
    t = m.attack; sit(t, [(0, 1), (.20, 0), (.90, 0), (1, 1)]); fold(t, [(0, 1), (.24, 0), (.8, 0), (1, 1)]); t.both('Wing*', rz=[(.16, 0), (.42, 48), (.53, -6), (.8, 0)]); tip(t, [(0, 0), (.40, -30), (.47, -32), (.52, 26), (.86, 20), (1, 0)]); t.k('Beam', y=[(.1, 0), (.42, .30), (.53, .10), (1, 0)], s=[(.1, 1), (.42, 1.5), (.8, 1.3), (1, 1)]); rear(t, .16, .52, 28, -.10); t.k('Head', rx=[(.46, 0), (.53, 14), (.8, 0)]); t.k('Jaw', rx=[(.46, 0), (.53, 24), (.74, 0)])
    k = m.strike; sit(k, [(0, 1), (1, 1)]); fold(k, [(0, 1), (1, 1)]); tip(k, [(0, 0), (.2, 20), (.4, -16), (.6, 10), (.8, -5), (1, 0)]); k.k('Head', rx=[(.2, 0), (.4, 12), (.7, 12), (1, 0)])
    l = m.leave; sit(l, [(0, 1), (.28, 1), (.40, 0), (1, 0)]); fold(l, [(0, 1), (.28, 1), (.42, 0), (1, 0)]); tip(l, [(0, 0), (.1, 12), (.2, -8), (.3, 0)]); l.k('Head', rx=[(.02, 0), (.12, 18), (.24, 18), (.34, 0)]); l.k('Beam', s=[(.30, 1), (.44, .02), (1, .02)]); flap(l.during(.42, 1), 4, amp=46, mid=10, bob=0); away(m, 'fly', .44)


# ------------------------------------------------------------------ 182: Sandstorm Sphinx
@star(182, 'Sandstorm Sphinx', tall=3.5, does='dive', voice='Beast', pitch=.6, see=.95)
def sphinx(b):
    b.coat('Cat', skin=[.17, .14, .20], belly=[.34, .28, .36], mark=[.09, .07, .12], hair=[.9, .7, .3], eyes=[1, .84, .3], brows=12); balance(b); b.paint('quillA', 'leaf', C(.96, .78, .44), color2=C(.70, .44, .20), veins=False); b.paint('quillB', 'leaf', C(.24, .19, .28), color2=C(.86, .64, .32), veins=False); b.paint('covert', 'leaf', C(1, .86, .54), color2=C(.86, .62, .30), veins=False); s = b.s
    b.quad(H=1.24, L=1.54, G=.36, neck=(.46, .36), nr=(.98, .80, .66), k=1.42, legs=(.155, .110, .074, .070), foot='paw', r=.112, hump=.10, tuck=.80); headdress(b, 'gold', 'night', 1.1)
    for z, jn, r in ((-.52, 'Chest', .385), (-.40, 'Chest', .39), (.42, 'Hips', .345)):
        s.belt((0, 1.26, z), r, r * 1.05, .07, .02, 'gold', n=14, bone=jn, tilt=(90, 0, 0)) if False else s.ringtube((0, 1.27 + (.06 if z < 0 else 0), z), r, .026, 'gold', n=16, k=4, sy=1.02, bone=jn)
    for side, x in SIDES:
        b.feathered(side, (.215, 1.68, -.26), 1.85, .92, ('skin', ['quillA', 'quillB'], 'covert'), rows=(11, 9), arm=.080); [s.ringtube(b.at('Foot%s%s' % (g, side)) + [0, .10, 0], .095, .022, 'gold', n=9, k=4, rot=(90, 0, 0), bone='Shin%s%s' % (g, side)) for g in 'FB']; b.shed('sand', 'Wing3' + side, (x * 1.7, 1.75, 0), 'arrive show idle attack strike leave', r=.4, k=1.1, rate=26)
    b.tail([(0, 1.36, .90), (0, 1.16, 1.32), (.06, 1.36, 1.66), (.02, 1.72, 1.62)], [.060, .050, .044, .040], 'skin', joints=3, n=6, steps=8, loose=(.10, .2, .001)); s.spike((.02, 1.70, 1.62), (.02, 2.02, 1.52), .07, 'gold', n=6, bone='Tail3')
    b.shed('swirls', 'Hips', (0, .8, 0), 'show', (.44, .9), r=1.0, k=1.9, rate=16, colour=((1, .78, .42), (1, .95, .75))); b.shed('sand', 'Hips', (0, .4, 0), 'show attack', r=1.3, k=1.3, rate=80); b.shed('dust', 'Chest', (0, 1.2, 0), 'attack', (.5, 1), r=.7, k=1.7, rate=60, colour=((.85, .66, .40), (1, .9, .66))); b.shed('dust', 'Bob', (0, .1, -.5), 'strike', (0, .35), r=.9, k=2.2, rate=170, colour=((.85, .66, .40), (1, .9, .66))); b.shed('sparks', 'Bob', (0, .3, -.8), 'strike', (0, .15), r=.6, k=2., rate=500); return b


@moves(182)
def _(m):
    fold = lambda c, ks: (c.both('Wing*', ry=[(t, 58 * v) for t, v in ks], rz=[(t, 16 * v) for t, v in ks]), c.both('Wing2*', ry=[(t, 48 * v) for t, v in ks]))
    a = enter(m, 'rise'); fold(a, [(0, 1.1), (.66, 1.1), (.80, -.1), (1, 1)]); a.both('Wing*', rz=[(.66, 0), (.82, 34), (.96, 0)]); shakeoff(a, .72, .96, 16, 4)
    s = m.show; fold(s, [(0, 1), (.08, 1), (.20, 0), (.90, 0), (1, 1)]); s.k('Head', ry=[(0, 0), (.05, 26), (.12, -26), (.18, 0)]); flap(s.during(.20, .52), 4, amp=40, mid=10, bob=.03, env=[(0, 0), (.12, 1), (.88, 1), (1, 0)]); s.k('Bob', y=[(.22, 0), (.36, .8), (.46, .6), (.54, 0)]); s.air([(.22, 0), (.27, 1), (.49, 1), (.54, 0)]); s.k('Hips', y=[(.53, 0), (.56, -.14), (.64, 0)]); s.both('Wing*', rz=[(.54, 0), (.62, 48), (.84, 42), (.94, 0)]); roar(s, .70, .22, up=26, jaw=34); s.k('Hips', rx=[(.56, 0), (.62, -10), (.84, -8), (.94, 0)])
    i = m.idle; fold(i, [(0, 1), (.5, .95), (1, 1)]); breathe(i, 2, 1.4); i.w('Tail', ry=(24, 1)); i.w('Head', ry=(9, 1))
    t = m.attack; fold(t, [(0, 1), (.10, 0), (.50, 0), (.62, .85), (.90, .8), (1, -.1)]); t.both('Wing*', rz=[(.04, 0), (.13, 48), (.18, 48), (.22, 0)]); flap(t.during(.14, .52), 3, amp=50, mid=8, bob=0); t.k('Bob', y=[(0, 0), (.12, -.16), (.42, 3.3), (.52, 3.4), (.64, 2.9), (1, .05)], rx=[(0, 0), (.12, 8), (.28, -36), (.54, 24), (.90, 34), (1, 6)]); t.air([(.12, 0), (.17, 1), (1, 1)]); [t.k('Leg' + g, rx=[(.16, 0), (.34, 40), (.80, 40), (.96, -54), (1, -44)]) for g in ('FL', 'FR')]; [t.k('Leg' + g, rx=[(.16, 0), (.34, 50), (.90, 50), (1, 20)]) for g in ('BL', 'BR')]; t.k('Jaw', rx=[(.5, 0), (.62, 32), (1, 28)])
    k = m.strike; fold(k, [(0, 0), (1, .2)]); k.both('Wing*', rz=[(0, 10), (.2, 44), (.7, 30), (1, 0)]); k.k('Hips', y=[(0, 0), (.10, -.24), (.4, -.10), (.7, 0)], rx=[(0, 4), (.12, 10), (.6, 0)]); roar(k, .55, .3, up=18, jaw=30)
    l = m.leave; fold(l, [(0, .2), (.12, 1), (.34, 1), (.46, 0), (1, 0)]); l.k('Head', rx=[(.02, 0), (.14, 20), (.28, 20), (.40, 0)]); flap(l.during(.44, 1), 4, amp=48, mid=10, bob=0); away(m, 'fly', .46)


# ------------------------------------------------------------------ 183: Grand Convergence
@star(183, 'Grand Convergence', tall=4.2, does='stay', voice='Deep', pitch=.5, see=1)
def cosmos(b):
    b.coat('Tortoise', skin=[.24, .30, .60], belly=[.72, .80, 1], mark=[.12, .14, .36], eyes=[1, .92, .55], brows=16); balance(b); s = b.s; b.paint('shell', 'gem', C(.18, .16, .46)); b.paint('sun', 'glow', C(1, .78, .32), hot=C(1, 1, .85), cool=C(1, .45, .15))
    b.quad(H=.96, L=1.80, G=.56, neck=(.30, .46), nr=(.48, .38, .34), k=1.30, legs=(.24, .215, .19, .185), foot='pad', r=.19, stance=1.35, haunch=False, tuck=.7, digi=.3, shape=[(.52, 0, .5, .4, .5), (.40, 0, .9, .8, .8), (.0, 0, 1.0, .9, .9), (-.36, 0, .92, .84, .84), (-.52, 0, .5, .5, .5)])
    s.loft([((0, .82, .02), 1.04, 1.20), ((0, .96, .02), 1.12, 1.28), ((0, 1.10, .02), 1.04, 1.20)], 'gold', n=18, bone='Chest'); s.loft([((0, 1.04, .02), 1.0, 1.16), ((0, 1.34, .03), .90, 1.04), ((0, 1.62, .04), .66, .78), ((0, 1.80, .05), .34, .42), ((0, 1.84, .05), .05, .06)], 'shell', n=16, bone='Chest')
    rng = np.random.RandomState(7)      # its shell is a night sky, with constellations joined up in gold
    pts = []
    for i in range(26):
        a = i * 2.4; u = math.sqrt((i + 1) / 27); y = float(np.interp(u, [0, .35, .66, .90, 1.], [1.84, 1.78, 1.60, 1.33, 1.10])); p = np.array([math.sin(a) * u * 1.0, y + .015, .03 + math.cos(a) * u * 1.16]); pts.append(p); r = .035 + .035 * rng.rand(); s.gem(p, r, r * 2.0, 'starry', n=4, bone='Chest')
    [s.tube([pts[i], (pts[i] + pts[j]) / 2 + [0, .05, 0], pts[j]], .010, 'gold', n=3, bone='Chest') for i, j in ((3, 11), (11, 19), (4, 12), (12, 7), (5, 13), (13, 21), (6, 14), (9, 17), (17, 25), (8, 16))]
    c = np.array([0, 2.62, .05]); s.tube([(0, 1.80, .05), c], [.055, .030], 'gold', n=7, bone='Chest'); s.loft([((0, 1.80, .05), .16, .18), ((0, 1.88, .05), .11, .12), ((0, 1.92, .05), .05, .05)], 'gold', n=10, bone='Chest'); b.j('Sun', 'Chest', c); s.blob(c, .26, 'sun', n=12, k=7, bone='Sun'); [s.spike(c + [math.sin(a) * .25, math.cos(a) * .25, 0], c + [math.sin(a) * .44, math.cos(a) * .44, 0], .06, 'sun', n=4, steps=1, flat=(1, .5), bone='Sun') for a in np.linspace(0, math.tau, 11)[:-1]]
    for i, (r, k, mat, tilt) in enumerate(((.62, .085, 'hue1', 12), (.92, .12, 'hue4', -16), (1.24, .15, 'hue5', 20), (1.56, .10, 'hue3', -8))):      # planets going round a sun over its back
        n = b.j('Orbit%d' % i, 'Chest', c); s.ringtube(c, r, .010, 'gold', n=26, k=3, rot=(90 + tilt, 0, tilt * .6), bone=n); a = i * 1.7; R = euler(tilt, 0, tilt * .6); p = c + R @ np.array([math.sin(a) * r, 0, math.cos(a) * r]); s.blob(p, k, mat, n=9, k=5, bone=n); s.tube([c, p], [.018, .010], 'gold', n=4, bone=n)          # (on an arm from the middle, as in any orrery)
        if i == 2:
            s.ringtube(p, k * 1.7, .020, 'gold', n=12, k=3, rot=(70, 0, 0), bone=n)
        b.shed('sparkle', n, p, 'arrive show idle attack strike leave', r=.08, k=.9, rate=6)
    b.tail([(0, .90, .96), (0, .74, 1.22), (0, .56, 1.44)], [.18, .11, .02], 'skin', joints=2); b.mark('mouth', 'Sun', c); b.shed('stars', 'Chest', (0, 2.2, 0), 'arrive show idle attack strike leave', r=1.5, k=1.1, rate=18); b.shed('glow', 'Sun', c, 'arrive show idle attack strike leave', r=.02, k=1.6, rate=8, colour=((1, .7, .3), (1, .9, .6))); b.shed('stars', 'Sun', c, 'show attack', (.48, .90), r=.4, k=1.5, rate=90, speed=(1.5, 4.)); b.shed('dust', 'Hips', (0, .08, 0), 'show', (.26, .42), r=1.0, k=1.6, rate=80, colour=((.45, .42, .75), (.75, .75, 1))); return b


@shot(183)
def _(s):
    balance(s); s.blob((0, 0, 0), .24, 'hue4', n=12, k=7); s.ringtube((0, 0, 0), .40, .035, 'gold', n=18, k=4, rot=(70, 0, 20)); [s.spike((.08 * math.sin(a), .08 * math.cos(a), .14), (.04 * math.sin(a), .04 * math.cos(a), .90), .11, 'starry', n=5, steps=2) for a in (0, 2.1, 4.2)]


@moves(183)
def _(m):
    turn = lambda c, k=1.0: ([c.k('Orbit%d' % i, ry=[(0, 0), (1, 360 * round((2, -1, 1, -1)[i] * k))]) for i in range(4)], c.k('Sun', rz=[(0, 0), (1, 360)]))
    a = enter(m, 'rise', high=2.4); turn(a); [a.k('Orbit%d' % i, s=[(0, .02), (.50 + .06 * i, .02), (.72 + .06 * i, 1.08), (.80 + .06 * i, 1)]) for i in range(4)]; a.k('Sun', s=[(0, .02), (.46, .02), (.62, 1.3), (.74, 1)]); a.k('Neck', z=[(0, -.3), (.62, -.3), (.86, .04), (1, 0)]); a.k('Head', rx=[(0, 24), (.62, 24), (.88, -10), (1, 0)])
    s = m.show; turn(s, 3); stomp(s, 'FL', .28, .36, (0, 0, .06)); stomp(s, 'FR', .38, .36, (0, 0, .06)); s.k('Neck', rx=[(0, 0), (.08, 24), (.20, 26), (.28, 0), (.50, 0), (.60, -14), (.86, -12), (.96, 0)]); s.k('Head', ry=[(.06, 0), (.12, 16), (.20, -16), (.26, 0)], rx=[(.50, 0), (.60, -20), (.86, -16), (.96, 0)]); s.k('Sun', y=[(.46, 0), (.60, .30), (.86, .28), (.97, 0)], s=[(.46, 1), (.54, .7), (.62, 1.7), (.70, 1.5), (.78, 1.7), (.86, 1.6), (.97, 1)]); [s.k('Orbit%d' % i, rx=[(.46, 0), (.62, (0, 60, -60, 90)[i]), (.86, (0, 60, -60, 90)[i]), (.97, 0)], y=[(.46, 0), (.60, .30), (.86, .28), (.97, 0)]) for i in range(4)]; roar(s, .70, .24, up=14, jaw=26, chest=0)
    i = m.idle; turn(i); breathe(i, 2, 1.1); i.w('Sun', s=(.05, 2)); i.w('Neck', ry=(8, 1))
    t = m.attack; turn(t, 4); t.k('Sun', y=[(0, 0), (.42, .5), (.52, .3), (1, 0)], s=[(0, 1), (.30, .7), (.46, .45), (.52, 2.2), (.66, 1.5), (1, 1)]); [t.k('Orbit%d' % i, s=[(0, 1), (.42, .42), (.47, .34), (.54, 1.35), (.7, 1.1), (1, 1)], y=[(0, 0), (.42, .5), (.52, .3), (1, 0)], rx=[(0, 0), (.42, (40, 70, -70, 90)[i]), (.6, (40, 70, -70, 90)[i]), (1, 0)]) for i in range(4)]; t.k('Hips', rx=[(.1, 0), (.42, 5), (.53, -7), (.8, -4), (1, 0)], y=[(.1, 0), (.42, -.10), (.53, .03), (1, 0)]); t.k('Head', rx=[(.1, 0), (.42, 18), (.53, -22), (.86, -16), (1, 0)]); t.k('Jaw', rx=[(.47, 0), (.54, 26), (.84, 22), (.94, 0)])
    k = m.strike; turn(k, 1); k.k('Sun', s=[(0, 1), (.3, 1.3), (.6, 1)]); breathe(k, 1); k.k('Head', rx=[(.1, 0), (.3, 14), (.6, 12), (.9, 0)])
    l = m.leave; turn(l, 2); l.k('Head', rx=[(.02, 0), (.14, 26), (.28, 26), (.40, 0)]); [l.k('Orbit%d' % i, s=[(.34 + .04 * i, 1), (.50 + .04 * i, .02), (1, .02)]) for i in range(4)]; l.k('Sun', s=[(.46, 1), (.56, 1.5), (.70, .02), (1, .02)]); away(m, 'sink', .46, high=2.4)


# ------------------------------------------------------------------ 236: Astral Scales
@star(236, 'Astral Scales', tall=2.7, does='stay', voice='Beast', pitch=1.1, see=.98)
def pangolin(b):
    b.coat('Weasel', skin=[.62, .56, .80], belly=[1, .92, .86], mark=[.34, .30, .56], eyes=[1, .88, .4], brows=8); balance(b); s = b.s; b.paint('plateA', 'gem', C(.22, .22, .56)); b.paint('plateB', 'gem', C(.36, .26, .66))
    b.upright(H=.66, T=.95, G=.42, arms=(.105, .085, .070, .066), legs=(.17, .13, .09, .085), foot='paw', r=.12, neck=.10, k=1.10, lean=-.16, reach=.80, stance=1.05)
    plate = lambda p, d, up, r, jn, k: s.slab([(-.45 * r, .0), (.45 * r, .0), (.52 * r, .55 * r), (.22 * r, .95 * r), (0, 1.12 * r), (-.22 * r, .95 * r), (-.52 * r, .55 * r)], .022, 'plateA' if k % 2 else 'plateB', c=p, rot=np.stack([np.cross(d, up), d, np.cross(np.cross(d, up), d)], 1), bulge=.02, bone=jn)
    for q in range(6):                  # its armour: rows of star-tipped scales from its brow to its tail
        y = 1.62 - .17 * q; n = 7 if q < 5 else 6
        for i in range(n):
            a = math.radians(-96 + 192 * (i + .5 * (q % 2)) / (n - .5)); R = .30 + .15 * math.sin((q + 1) / 6 * 2.6); o = np.array([math.sin(a), 0, math.cos(a)]); p = np.array([0, y, .02 - .10 * (y - .7)]) + o * R * np.array([1, 1, .95]); d = np.array([o[0] * .38, -.86, o[2] * .38]); d /= np.linalg.norm(d); up = o - d * (o @ d); up /= np.linalg.norm(up); plate(p, d, up, .27, 'Chest' if y > 1.0 else 'Hips', q + i); s.gem(p + d * .25 + up * .02, .022, .06, 'starry', n=4, bone='Chest' if y > 1.0 else 'Hips')
    for q in range(3):                  # over the top of its head
        for i in (-1, 0, 1):
            p = b.put((i * .13, .46 - .05 * abs(i), -.04 + .13 * q)); d = np.array([i * .2, -.1 - .25 * q, 1.]); d /= np.linalg.norm(d); up = np.array([i * .4, 1, 0.]); up = up - d * (up @ d); up /= np.linalg.norm(up); plate(p, d, up, .17, 'Head', q + i)
    T = [(0, .66, .32), (0, .40, .70), (0, .24, 1.16), (0, .30, 1.62), (0, .52, 1.92)]; P = b.tail(T, [.26, .22, .16, .10, .02], 'skin', joints=4, n=9, steps=12, loose=(.09, .2, .002))
    for i, p in enumerate(P[1:-1]):
        d = P[i + 2] - P[i]; d = d / np.linalg.norm(d)
        for x in (-1, 0, 1):
            up = np.array([x * .9, 1, 0.]); up = up - d * (up @ d); up /= np.linalg.norm(up); plate(p + up * (.20 - .016 * i), d, up, .23 - .012 * i, 'Tail' + ('' if i < 3 else str(min(4, 1 + i // 3))), i + x)
    for i in range(6):                  # loose ones that circle it
        n = 'Scale%d' % i; c = np.array([0, 1.30, 0]); b.j(n, 'Hips', c); s.slab([(-.05, -.10), (.05, -.10), (.09, .02), (.04, .12), (0, .17), (-.04, .12), (-.09, .02)], .02, 'plateB', c=c, bulge=.02, bone=n); s.gem(c + [0, .16, 0], .022, .07, 'starry', n=4, bone=n); b.shed('sparkle', n, c, 'show idle attack', r=.03, k=.7, rate=6, colour=((.8, .8, 1), (1, .95, .7)))
    b.shed('stars', 'Chest', (0, 1.3, .2), 'arrive show idle attack strike leave', r=.6, k=1., rate=14); b.shed('stars', 'Chest', (0, 1.3, 0), 'attack', (.47, .60), r=.3, k=1.4, rate=260, speed=(2., 6.)); b.mark('mouth', 'Chest', (0, 1.3, -.6)); return b


@shot(236)
def _(s):
    balance(s); s.paint('plateB', 'gem', C(.36, .26, .66)); s.slab([(-.12, -.30), (.12, -.30), (.20, .05), (.10, .30), (0, .46), (-.10, .30), (-.20, .05)], .05, 'plateB', rot=(90, 0, 0), bulge=.05) if False else s.slab([(-.12, -.30), (.12, -.30), (.20, .05), (.10, .30), (0, .46), (-.10, .30), (-.20, .05)], .05, 'plateB', rot=(-90, 0, 0), bulge=.05); s.gem((0, 0, -.44), .06, .26, 'starry', n=4, rot=(-90, 0, 0)); [s.spike((x, 0, .25), (x * .6, 0, .80), .06, 'starry', n=4, steps=2) for x in (-.08, .08)]


@moves(236)
def _(m):
    def ring(c, turns, r=.95, env=None):
        for i in range(6):
            c.w('Scale%d' % i, env, x=(r, turns, i / 6), z=(r, turns, i / 6 + .25), y=(.16, turns * 2, i / 3)); c.k('Scale%d' % i, ry=[(0, 0), (1, 360 * max(1, round(turns)) * 2)])
    ball = lambda c, ks: (c.k('Hips', rx=[(t, 38 * v) for t, v in ks], y=[(t, -.20 * v) for t, v in ks]), c.k('Chest', rx=[(t, 50 * v) for t, v in ks]), c.k('Neck', rx=[(t, 40 * v) for t, v in ks]), c.k('Head', rx=[(t, 44 * v) for t, v in ks]), c.both('Arm*', rx=[(t, -70 * v) for t, v in ks]), [c.k(j, rx=[(t, -56 * v) for t, v in ks]) for j in ('Tail', 'Tail2', 'Tail3')])
    a = m.arrive; ball(a, [(0, 1), (.60, 1), (.78, -.1), (.9, 0)]); a.k('Bob', z=[(0, -6), (.56, 0)], rx=[(0, -1080), (.58, 0)], y=[(0, .7), (.10, .2), (.22, .8), (.36, .15), (.46, .4), (.56, 0)]); a.air([(0, 1), (.58, 1), (.70, 0)]); ring(a, 1, .95, [(0, 0), (.66, 0), (1, 1)])
    s = m.show; ring(s, 4, .95, [(0, 1), (.44, 1), (.52, .35), (.60, 1.6), (.84, 1.5), (1, 1)]); s.k('Head', ry=[(0, 0), (.06, 30), (.14, -30), (.22, 0)], rx=[(.2, 0), (.24, 14), (.28, 0)]); s.both('Arm*', rx=[(0, 0), (.06, -40), (.22, -40), (.30, 0), (.46, 0), (.60, -130), (.84, -126), (.96, 0)], rz=[(.46, 0), (.60, 40), (.84, 36), (.96, 0)]); ball(s, [(0, 0), (.38, 0), (.47, .95), (.53, 1), (.61, -.22), (.84, -.18), (.95, 0)]); s.k('Bob', ry=[(.40, 0), (.56, 720), (1, 720)], y=[(.50, 0), (.58, .55), (.66, 0)]); s.air([(.48, 0), (.53, 1), (.63, 1), (.66, 0)]); roar(s, .73, .18, up=8, jaw=26, chest=0)
    i = m.idle; ring(i, 1); breathe(i, 2, 1.3); i.both('Arm*', rx=[(0, -30), (.5, -42), (1, -30)]); i.w('Tail', ry=(14, 1))
    t = m.attack; ring(t, 3, .95, [(0, 1), (.42, .4), (.52, .5), (.8, 1), (1, 1)]); [t.k('Scale%d' % i, s=[(.49, 1), (.51, .02), (.86, .02), (.96, 1)]) for i in range(6)]; ball(t, [(0, 0), (.36, .9), (.46, 1), (.53, -.25), (.8, -.12), (1, 0)]); t.k('Bob', ry=[(.10, 0), (.52, 1080), (1, 1080)], y=[(.40, 0), (.50, .5), (.62, 0)]); t.air([(.38, 0), (.43, 1), (.58, 1), (.62, 0)]); t.both('Arm*', rx=[(.48, 0), (.54, -96), (.8, -80), (1, -30)], rz=[(.48, 0), (.54, 30), (.8, 20), (1, 0)]); t.w('Tail', env=[(.5, 0), (.55, 1), (1, 0)], ry=(26, 2))
    k = m.strike; ring(k, 1); k.both('Arm*', rx=[(0, -30), (.3, -90), (.7, -90), (1, -30)]); k.k('Head', rz=[(0, 0), (.3, 14), (.6, -14), (1, 0)]); hop(k, .2, .46, .2)
    l = m.leave; ring(l, 2, .95, [(0, 1), (.5, .2), (1, .1)]); l.both('Arm*', rx=[(0, -30), (.12, -110), (.28, -110), (.40, 0)], rz=[(.10, 0), (.15, 20), (.20, -10), (.26, 20), (.34, 0)]); ball(l, [(.36, 0), (.52, 1), (1, 1)]); l.k('Bob', z=[(.50, 0), (1, 9)], rx=[(.50, 0), (1, 1440)], y=[(.50, 0), (.64, .5), (.78, .1), (.90, .5), (1, .1)]); l.air([(.42, 0), (.52, 1)])
