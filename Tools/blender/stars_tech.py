"""Tech's machines."""
from performance import *          # noqa: F401,F403  (the moves)
from spellkit import *             # noqa: F401,F403  (the workshop)

CYAN, HOTPINK, SHELL_, DARK = C(.25, .95, 1), C(1, .30, .62), C(.86, .88, .92), C(.16, .18, .24)


def tech(b):
    b.paint('shell', 'metal', C(.82, .85, .90)); b.paint('shellB', 'metal', C(.94, .52, .20)); b.paint('gun', 'metal', C(.28, .30, .38)); b.paint('dark', 'plain', C(.09, .10, .15), edge=.4); b.paint('rubber', 'plain', C(.14, .14, .18), edge=.5); b.paint('cyan', 'glow', CYAN, hot=C(1, 1, 1), cool=C(.05, .50, .85)); b.paint('pink', 'glow', HOTPINK, hot=C(1, .9, .95), cool=C(.75, .08, .38)); b.paint('lime', 'glow', C(.55, 1, .30), hot=C(1, 1, .9), cool=C(.12, .70, .20)); b.paint('screen', 'plain', C(.05, .12, .16), brush=.04, edge=0)


def face(b, c, w, h, bone, mood='flat', col=(.3, 1, 1)):
    """A lit face on a screen: two eyes and a mouth of light."""
    c = np.array(c, float); col = C(*col)

    def f(t, names):
        m = t.mat == names.index('screen'); d = (t.P - c) / np.array([w, h, 1.]); near = m & (np.abs(d[:, 0]) < 1) & (np.abs(d[:, 1]) < 1); x, y = d[:, 0], d[:, 1]
        eye = (np.abs(np.abs(x) - .42) < .15) & (np.abs(y - .22) < .26); lid = y > .22 + .22 - .9 * (.62 - np.abs(x)) if mood == 'angry' else y > 9; mouth = (np.abs(x) < .34) & (np.abs(y + .46 + (.35 * x * x * (1 if mood == 'angry' else -2.4))) < .06); line = near & (np.abs((t.P[:, 1] * 60) % 1 - .5) < .12)
        t.rgb[line] = t.rgb[line] * .6; q = near & ((eye & ~lid) | mouth); t.rgb[q] = col; t.glow[q] = 1.
    b.s.decal(f)


def base(b, sp='Otter'):
    b.coat(sp, skin=[.8, .8, .85], belly=[.9, .9, .9], mark=[.3, .3, .35], eyes=[.3, 1, 1], brows=0); tech(b); return b.s


# ------------------------------------------------------------------ 300: Sidearm Burst
@star(300, 'Sidearm Burst', tall=2.2, does='stay', voice='Machine', pitch=1.35, see=1)
def gunslinger(b):
    s = base(b); s.flies = True; b.j('Hips', 'Bob', (0, .95, 0)); b.j('Chest', 'Hips', (0, 1.05, 0)); b.j('Head', 'Chest', (0, 1.50, 0)); s.paint('hatA', 'leather', C(.42, .26, .16)); s.paint('hatB', 'cloth', C(.86, .20, .30))
    s.loft([((0, .70, 0), .10, .10), ((0, .78, 0), .24, .22), ((0, 1.02, 0), .34, .30), ((0, 1.26, 0), .32, .28), ((0, 1.40, 0), .16, .15)], 'shell', n=12, bone='Chest'); s.belt((0, .92, 0), .335, .300, .09, .02, 'hatA', n=12, bone='Chest'); s.box((0, .92, -.31), (.12, .10, .03), 'shellB', bevel=.01, bone='Chest'); s.gem((0, 1.14, -.29), .06, .12, 'cyan', n=6, bone='Chest'); s.blob((0, .70, 0), (.13, .05, .13), 'cyan', n=10, k=3, bone='Chest')
    s.tube([(0, 1.38, 0), (0, 1.52, 0)], .055, 'gun', n=7, bone='Head'); s.rubbed((0, 1.68, 0), (.52, .38, .36), .08, 'shell', bone='Head'); s.box((0, 1.68, -.185), (.40, .26, .03), 'screen', bevel=.02, bone='Head'); face(b, (0, 1.68, -.20), .20, .13, 'Head'); b.mark('eye', 'Head', (0, 1.68, -.2))
    s.loft([((0, 1.88, .0), .46, .40), ((0, 1.90, .0), .50, .44), ((0, 1.94, 0), .47, .41), ((0, 1.95, 0), .25, .22)], 'hatA', n=14, bone='Head', shape=lambda p: p) if False else s.loft([((0, 1.84, .0), .46, .40), ((0, 1.86, .0), .50, .44), ((0, 1.90, 0), .47, .41), ((0, 1.91, 0), .25, .22)], 'hatA', n=14, bone='Head'); s.loft([((0, 1.89, 0), .235, .215), ((0, 2.04, 0), .225, .20), ((0, 2.14, .0), .19, .15), ((0, 2.11, 0), .10, .08)], 'hatA', n=12, bone='Head'); s.belt((0, 1.94, 0), .235, .215, .05, .012, 'hatB', n=12, bone='Head')
    s.loft([((0, 1.42, 0), .22, .20), ((0, 1.36, 0), .30, .26), ((0, 1.30, -.06), .20, .24)], 'hatB', n=9, bone='Chest')
    for side, x in SIDES:
        S = np.array([x * .40, 1.24, 0]); s.blob(S, .10, 'shellB', n=9, k=5, bone='Chest'); b.arm(side, S, S + [x * .12, -.26, .02], S + [x * .06, -.42, -.18], (.060, .052, .046, .050), 'gun', 'fist'); H = S + [x * .06, -.46, -.23]; b.j('Gun' + side, 'Hand' + side, H); s.box(H + [0, .0, .0], (.05, .15, .07), 'hatA', rot=(-14, 0, 0), bevel=.01, bone='Gun' + side); s.box(H + [0, .10, -.12], (.07, .09, .32), 'shell', bevel=.015, bone='Gun' + side); s.tube([H + [0, .115, -.24], H + [0, .115, -.44]], .030, 'gun', n=7, bone='Gun' + side); s.blob(H + [0, .115, -.45], .026, 'cyan', n=6, k=3, bone='Gun' + side); s.loft([(H + [0, .10, -.10], .052, .052, dict(tilt=(90, 0, 0))), (H + [0, .10, -.02], .052, .052, dict(tilt=(90, 0, 0)))], 'shellB', n=6, bone='Gun' + side)
        t = H + [0, .115, -.50]; b.shed('pops', 'Gun' + side, t, 'show', (.70, .86), way=(0, 0, -1), cone=8, r=.01, k=1.1, rate=16, colour=((.4, 1, 1), (1, 1, 1))); b.shed('pops', 'Gun' + side, t, 'attack', (.48, .92), way=(0, 0, -1), cone=8, r=.01, k=1.5, rate=22, colour=((.4, 1, 1), (1, 1, 1))); b.shed('sparks', 'Gun' + side, t, 'attack', (.48, .92), way=(0, 0, -1), cone=24, r=.02, k=1., rate=90, speed=(3., 7.), colour=((.4, .95, 1), (1, 1, 1))); b.shed('smoke', 'Gun' + side, t, 'show strike', (.80, 1), way=(0, 1, 0), cone=10, r=.01, k=.5, rate=12)
    b.shed('glow', 'Chest', (0, .66, 0), 'arrive show idle attack strike leave', r=.02, k=.7, rate=9, colour=((.2, .9, 1), (.7, 1, 1))); b.shed('dust', 'Bob', (0, .1, 0), 'arrive show idle attack strike leave', r=.3, k=.7, rate=8, colour=((.5, .8, .9), (.8, .95, 1))); b.mark('mouth', 'Chest', (0, 1.05, -.8)); return b


@shot(300)
def _(s):
    tech(s); s.tube([(0, 0, .45), (0, 0, -.18)], [.030, .070], 'cyan', n=6); s.spike((0, 0, -.16), (0, 0, -.42), .072, 'cyan', n=6, steps=1); s.ringtube((0, 0, -.02), .12, .018, 'cyan', n=10, k=3)


@moves(300)
def _(m):
    spin = lambda c, side, a, z, n: c.k('Gun' + side, rx=[(a, 0), (z, 360 * n), (1, 360 * n)])
    a = m.arrive; a.k('Bob', y=[(0, 5), (.50, .10), (.60, -.18), (.74, .12), (1, .05)], ry=[(0, -360), (.55, 0)]); a.k('Head', y=[(.55, 0), (.62, -.06), (.72, .05), (.8, 0)]); a.both('Arm*', rx=[(.6, 0), (.74, -30), (1, 0)])
    for c in m.every():                  # (its guns point where it looks, however it holds its arms)
        c.grip('R', on='Chest', rx=0); c.grip('L', on='Chest', rx=0)
    s = m.show; s.w('Bob', y=(.035, 5, 0, .05)); s.k('ArmR', rx=[(0, 0), (.06, 24), (.10, -64), (.34, -64), (.42, -20), (.48, -150), (.60, -150), (.66, -90), (.90, -90), (1, 0)]); s.k('ArmL', rx=[(.10, 0), (.16, 24), (.20, -64), (.40, -64), (.48, -150), (.60, -150), (.66, -90), (.90, -90), (1, 0)]); spin(s, 'R', .10, .34, 5); spin(s, 'L', .20, .42, 5); s.k('Head', ry=[(.06, 0), (.12, -24), (.20, -24), (.26, 24), (.34, 24), (.42, 0)], rx=[(.44, 0), (.50, -14), (.60, -14), (.66, 6), (.90, 6), (1, 0)]); s.k('Bob', ry=[(.44, 0), (.60, 720), (1, 720)], y=[(.46, 0), (.54, .5), (.62, 0)]); [s.k('Arm' + d, rx=[(t, 0), (t + .008, -24), (t + .035, 0)]) or s.k('Gun' + d, rx=[(t, 0), (t + .008, -30), (t + .035, 0)]) for i, t in enumerate(np.linspace(.70, .86, 6)) for d in ('RL'[i % 2],)]; m.cries.append(.72)
    i = m.idle; i.w('Bob', y=(.05, 2, 0, .05)); i.both('Arm*', rx=[(0, -10), (.5, -20), (1, -10)]); i.k('Head', ry=[(0, 0), (.2, 20), (.4, 20), (.55, -20), (.8, -20), (1, 0)]); spin(i, 'R', .1, .6, 2)
    t = m.attack; t.both('Arm*', rx=[(0, -10), (.20, 30), (.40, -92), (.94, -92), (1, -10)]); [t.k('Arm' + d, rx=[(u, 0), (u + .012, -26), (u + .05, 0)]) or t.k('Gun' + d, rx=[(u, 0), (u + .012, -32), (u + .05, 0)]) for q, u in enumerate(np.linspace(.49, .90, 8)) for d in ('RL'[q % 2],)]; t.k('Bob', y=.05, z=[(.46, 0), (.60, -.16), (.92, -.22), (1, 0)]); t.k('Head', rx=[(.2, 0), (.42, 8), (.92, 8), (1, 0)]); t.k('Hips', rx=[(.3, 0), (.5, -6), (.92, -8), (1, 0)])
    k = m.strike; k.k('Bob', y=.05); k.both('Arm*', rx=[(0, -10), (.2, -120), (.6, -120), (1, -10)]); k.both('Fore*', rx=[(0, 0), (.2, -40), (.6, -40), (1, 0)]); k.k('Head', rx=[(0, 0), (.25, 10), (.6, 10), (1, 0)])
    l = m.leave; l.k('ArmR', rx=[(0, -10), (.12, -130), (.24, -130), (.34, -30), (.46, 20), (1, 20)]); l.k('ArmL', rx=[(0, -10), (.34, -10), (.46, 20), (1, 20)]); l.k('Head', rx=[(.06, 0), (.16, 18), (.26, 18), (.36, 0)]); spin(l, 'R', .26, .46, 3); l.k('Bob', y=[(0, .05), (.42, .05), (.50, -.15), (1, 7)], ry=[(.5, 0), (1, 540)]); shrink(l, .84, 1)


# ------------------------------------------------------------------ 301: Taser Dart
@star(301, 'Taser Dart', tall=2.0, does='stay', voice='Machine', pitch=1.6, see=1)
def wasp(b):
    s = base(b); s.flies = True; s.paint('stripe', 'metal', C(.98, .78, .16)); b.trunk([(.18, 1.10, .16, .15, .16), (.02, 1.14, .22, .20, .20), (-.20, 1.20, .22, .21, .20), (-.34, 1.24, .14, .14, .14)], 'stripe', (0, 1.12, .12), (0, 1.18, -.14), n=11, power=2.8)
    b.j('Neck', 'Chest', (0, 1.24, -.32)); b.j('Head', 'Neck', (0, 1.26, -.42)); s.rubbed((0, 1.28, -.50), (.42, .32, .28), .09, 'shell', bone='Head'); [s.blob((x * .19, 1.31, -.55), (.115, .15, .115), 'cyan', n=10, k=6, bone='Head') for x in (-1, 1)]; [s.spike((x * .07, 1.16, -.62), (x * .02, 1.06, -.70), .035, 'gun', n=4, bone='Head') for x in (-1, 1)]; b.mark('eye', 'Head', (0, 1.30, -.6))
    for side, x in SIDES:
        b.tail([(x * .10, 1.42, -.54), (x * .18, 1.62, -.60), (x * .26, 1.72, -.76)], [.014, .012, .010], 'gun', joints=2, n=4, steps=5, root='Head', name='Feeler' + side, loose=(.12, .2, 0)); s.blob((x * .26, 1.72, -.76), .030, 'pink', n=6, k=4, bone='Feeler%s2' % side)
        for nm, z, L in (('Wing', -.12, .92), ('Fin', .06, .62)):
            n = b.j(nm + side, 'Chest', (x * .12, 1.36, z)); o = [(0, -.03), (.30 * L, -.10), (.86 * L, -.09), (L, .02), (.84 * L, .13), (.30 * L, .11), (0, .03)]; o = [(q[0] * x, q[1]) for q in o]; s.slab(o if x > 0 else o[::-1], .012, 'cyan' if nm == 'Wing' else 'shell', c=(x * .12, 1.36, z), rot=(-90 + 8, 0, x * 10), bone=n)
        for i in range(3):              # folded legs
            z = -.22 + .16 * i; P = [(x * .15, 1.04, z), (x * .34, .92, z + .04), (x * .26, .70, z - .02), (x * .22, .64, z - .06)]; n = b.j('Claw%d%s' % (i, side), 'Chest', P[0]); s.tube([np.array(p) for p in P], [.028, .024, .018, .006], 'gun', n=5, bone=n)
    P = [(0, 1.08, .26), (0, .96, .50), (0, .74, .66), (0, .50, .60), (0, .36, .40)]; Q = b.tail(P, [.16, .23, .23, .16, .05], 'stripe', joints=3, n=11, steps=9, loose=None, name='Tail'); [s.ringtube(Q[i], (.17, .225, .24, .235, .205, .15)[j], .032, 'gun', n=12, k=4, rot=(90 - (20, 36, 58, 80, 104, 130)[j], 0, 0), bone='Tail' + ('' if i < 3 else '2' if i < 6 else '3')) for j, i in enumerate((1, 2, 3, 4, 6, 7))]; s.spike((0, .38, .42), (0, .16, .14), .055, 'shell', n=6, steps=1, bone='Tail3'); s.blob((0, .17, .15), .040, 'pink', n=7, k=4, bone='Tail3')
    st = (0, .16, .13); b.shed('bolts', 'Tail3', st, 'show idle', r=.08, k=.45, rate=14, colour=((.4, .95, 1), (1, .6, .9))); b.shed('bolts', 'Tail3', st, 'attack', (.2, .7), r=.12, k=.8, rate=50, colour=((.4, .95, 1), (1, .6, .9))); b.shed('sparks', 'Tail3', st, 'show attack', (.5, .62), r=.03, k=1.2, rate=220, colour=((.4, .95, 1), (1, .7, .95))); b.shed('smoke', 'Hips', (0, 1.1, .2), 'arrive leave', r=.1, k=.6, rate=16); b.mark('mouth', 'Tail3', st); return b


@shot(301)
def _(s):
    tech(s); s.tube([(0, 0, .30), (0, 0, -.12)], .045, 'gun', n=7); s.ringtube((0, 0, .10), .07, .020, 'pink', n=9, k=4); [s.spike((x * .03, 0, -.10), (x * .05, 0, -.42), .020, 'shell', n=4, steps=1) for x in (-1, 1)]; [s.slab([(0, 0), (.10, .06), (.10, .18), (0, .14)], .010, 'cyan', c=(0, 0, .16), rot=euler(0, 0, 90 * k + 45) @ euler(90, 0, 0)) for k in range(4)]; P = [(math.sin(i * 2.2) * .10, math.cos(i * 1.7) * .10, -.40 + .15 * i) for i in range(8)]; s.tube(P, [.012] * 7 + [.003], 'cyan', n=4)


@moves(301)
def _(m):
    buzz = lambda c, n, env=None: (c.wboth('Wing*', env, rz=(44, n, 0, 8)), c.wboth('Fin*', env, rz=(44, n, .5, 8)))
    curl = lambda c, ks: [c.k(j, rx=[(t, v * f) for t, v in ks]) for j, f in (('Tail', .5), ('Tail2', .8), ('Tail3', .8))]      # its sting brought round under it, forward
    a = m.arrive; a.k('Bob', x=[(0, 3.2), (.20, -1.6), (.38, 1.1), (.54, -.4), (.66, 0)], y=[(0, 1.6), (.20, .4), (.38, 1.0), (.54, .1), (.66, .2), (1, .10)], z=[(0, -2.4), (.5, -.4), (.66, 0)], rz=[(0, 26), (.20, -24), (.38, 20), (.6, 0)], ry=[(0, -60), (.2, 60), (.38, -50), (.6, 0)]); buzz(a, 22)
    s = m.show; buzz(s, 53); s.w('Bob', y=(.03, 9, 0, .10), x=(.02, 7)); s.k('Head', rz=[(0, 0), (.05, 24), (.12, 24), (.14, -24), (.22, -24), (.26, 0)]); s.k('Bob', x=[(.24, 0), (.27, .9), (.33, .9), (.36, -.9), (.42, -.9), (.45, 0)], ry=[(.24, 0), (.27, -40), (.33, -40), (.36, 40), (.42, 40), (.46, 0)], y=[(.46, 0), (.56, .45), (.84, .40), (.96, 0)], rx=[(.46, 0), (.56, -34), (.84, -30), (.96, 0)]); curl(s, [(0, 0), (.46, 0), (.56, 46), (.62, 40), (.66, 52), (.84, 46), (.96, 0)]); [s.both('Claw%d*' % i, rx=[(.46, 0), (.56, -40 + 16 * i), (.84, -36 + 16 * i), (.96, 0)], rz=[(.46, 0), (.56, 20), (.84, 20), (.96, 0)]) for i in range(3)]; m.cries.append(.58)
    i = m.idle; buzz(i, 26); i.w('Bob', y=(.05, 3, 0, .10), x=(.05, 2)); i.k('Head', rz=[(0, 0), (.2, 16), (.4, 16), (.5, -16), (.8, -16), (.9, 0)]); curl(i, [(0, 0), (.5, 8), (1, 0)])
    t = m.attack; buzz(t, 24); t.k('Bob', y=[(0, .10), (.30, .55), (.46, .6), (.54, .25), (1, .10)], z=[(0, 0), (.44, -.5), (.52, .45), (.66, .2), (1, 0)], rx=[(0, 0), (.30, -30), (.46, -36), (.54, -46), (.76, -20), (1, 0)]); curl(t, [(0, 0), (.30, 40), (.46, 34), (.51, 62), (.70, 46), (1, 0)])
    k = m.strike; buzz(k, 13); k.k('Bob', y=.10, rz=[(0, 0), (.5, 360), (1, 360)], x=[(0, 0), (.25, .4), (.5, 0)]); k.k('Head', rz=[(.5, 0), (.65, 16), (.85, 0)])
    l = m.leave; buzz(l, 17); l.k('Head', rx=[(.04, 0), (.10, 24), (.16, 0), (.22, 24), (.28, 0)]); l.k('Bob', y=[(0, .1), (.34, .1), (.42, -.2), (1, 6.5)], x=[(.34, 0), (.52, .9), (.70, -.8), (1, 1.6)], z=[(.4, 0), (1, 5)], ry=[(.34, 0), (.5, 50), (.7, -50), (1, 40)]); shrink(l, .84, 1)


# ------------------------------------------------------------------ 304: Firewall Breach
@star(304, 'Firewall Breach', tall=2.3, does='charge', voice='Machine', pitch=1.1, see=1)
def spider(b):
    s = base(b); s.flies = True; c = np.array([0, 1.15, 0]); b.j('Hips', 'Bob', (0, 1.05, 0)); b.j('Chest', 'Hips', c); b.j('Head', 'Chest', c + [0, .05, -.30]); s.blob(c, (.42, .38, .42), 'gun', n=12, k=7, bone='Chest', power=2.6) if False else s.blob(c, (.42, .38, .42), 'gun', n=12, k=7, bone='Chest')
    for i in range(14):                 # knobs all over it, like the thing it's named for
        y = 1 - 2 * (i + .5) / 14; a = i * 2.4; d = np.array([math.sin(a) * math.sqrt(1 - y * y), y, math.cos(a) * math.sqrt(1 - y * y)])
        if d[2] < -.72:
            continue
        p = c + d * [.40, .36, .40]; n = b.j('Knob%d' % i, 'Chest', p); s.tube([p, p + d * .16], [.045, .030], 'shell', n=6, bone=n); s.blob(p + d * .20, .062, 'pink', n=8, k=4, bone=n)
    s.rubbed(c + [0, .02, -.36], (.52, .40, .16), .07, 'shell', bone='Head'); s.box(c + [0, .02, -.445], (.42, .29, .03), 'screen', bevel=.02, bone='Head'); face(b, c + [0, .02, -.46], .21, .145, 'Head', 'angry', (1, .35, .65)); b.mark('eye', 'Head', c + [0, .02, -.46]); b.mark('mouth', 'Head', c + [0, -.1, -.5])
    for i in range(3):                  # rings of its own bad code
        n = b.j('Code%d' % i, 'Chest', c); s.ringtube(c, .60 + .10 * i, .012, 'pink' if i % 2 else 'cyan', n=22, k=3, rot=(90 + 24 * (i - 1), 0, 30 * (i - 1)), bone=n); [s.box(c + euler(24 * (i - 1), 0, 30 * (i - 1)) @ np.array([math.sin(a), 0, math.cos(a)]) * (.60 + .10 * i), (.06, .05, .03), 'pink' if i % 2 else 'cyan', rot=(0, math.degrees(a), 0), bone=n) for a in np.linspace(0, math.tau, 6 + i)[:-1]]; [s.tube([c + euler(24 * (i - 1), 0, 30 * (i - 1)) @ np.array([q * k, 0, 0]) for k in (.38, .60 + .10 * i)], .011, 'shell', n=4, bone=n) for q in (-1, 1)]
    for i in range(8):                  # eight legs, each of three lengths
        side = 1 if i % 2 else -1; q = i // 2; a = math.radians(38 + 35 * q) * side; d = np.array([math.sin(a), 0, -math.cos(a)]); P = [c + d * .36 + [0, -.10, 0], c + d * .86 + [0, .50, 0], c + d * 1.30 + [0, -.36, 0], c + d * 1.52 + [0, -1.13, 0]]; n = 'Leg' + 'ABCDEFGH'[i]; j1, j2, j3 = b.j(n, 'Chest', P[0]), b.j(n + '2', n, P[1]), b.j(n + '3', n + '2', P[2]); w = chain(P, [j1, j2, j3], soft=.10); s.tube(P[:2], [.055, .045], 'shell', n=6, bone=j1); s.tube(P[1:3], [.045, .036], 'gun', n=6, bone=j2); s.spike(P[2], P[3], .040, 'shell', n=6, steps=1, bone=j3); [s.blob(p, r, 'pink', n=7, k=4, bone=j) for p, r, j in ((P[1], .066, j2), (P[2], .052, j3))]
    b.shed('confetti', 'Chest', c, 'arrive show idle attack strike leave', r=.6, k=.8, rate=16, colour=((1, .3, .6), (.3, 1, 1)), gravity=0., up=.5, speed=(.2, .8)); b.shed('bolts', 'Chest', c, 'show attack', (.48, 1), r=.6, k=.9, rate=30, colour=((1, .4, .7), (.4, 1, 1))); b.shed('confetti', 'Chest', c, 'attack', (.5, 1), r=.5, k=1.1, rate=90, colour=((1, .3, .6), (.3, 1, 1)), gravity=0.); b.shed('confetti', 'Chest', c + [0, -.3, -.6], 'strike', (0, .3), r=.4, k=1.6, rate=500, speed=(3., 7.), colour=((1, .3, .6), (.3, 1, 1))); b.shed('bolts', 'Chest', c + [0, -.3, -.6], 'strike', (0, .4), r=.6, k=1.6, rate=70, colour=((1, .4, .7), (.4, 1, 1))); return b


LEGS8 = ['Leg' + q for q in 'ABCDEFGH']


def crawl(c, n, amp=1.0, env=None):
    """Eight legs going, two sets by turns."""
    for i, j in enumerate(LEGS8):
        side = 1 if i % 2 else -1; q = i // 2; a = math.radians(38 + 35 * q) * side; ph = (.5 if (i // 2 + i) % 2 else 0) + q * .06; f = (-math.cos(a), -math.sin(a)); c.w(j, env, ry=(13 * amp, n, ph), rx=(13 * amp * -f[0], n, ph + .25, 0), rz=(13 * amp * f[1], n, ph + .25, 0))


@moves(304)
def _(m):
    glitch = lambda c, a, z, n, w=.5: c.k('Bob', x=[(a, 0)] + [q for i in range(n) for q in ((a + (z - a) * (i + .02) / n, w * (1, -1, .5, -.7, .3)[i % 5]), (a + (z - a) * (i + .98) / n, w * (1, -1, .5, -.7, .3)[i % 5]))] + [(z, 0)]); code = lambda c, k: [c.k('Code%d' % i, ry=[(0, 0), (1, 360 * (1, -2, 1)[i] * k)]) for i in range(3)]; rearup = lambda c, ks: [(c.k(LEGS8[i], rx=[(t, -74 * v) for t, v in ks]), c.k(LEGS8[i] + '2', rx=[(t, 40 * v) for t, v in ks])) for i in (0, 1)]
    a = m.arrive; a.k('Bob', s=[(0, .02), (.05, .5), (.08, .5), (.085, .15), (.14, .8), (.20, .8), (.205, .3), (.30, 1.1), (.42, 1)], y=[(0, .8), (.30, .8), (.46, -.12), (.56, .03), (.64, 0)]); glitch(a, .04, .34, 6, .9); code(a, 1); crawl(a, 2, 1., [(0, 0), (.6, 0), (.7, 1), (.9, 1), (1, 0)])
    s = m.show; code(s, 3); crawl(s, 6, .9, [(0, 0), (.03, 1), (.20, 1), (.24, 0)]); s.k('Bob', ry=[(.02, 0), (.12, 70), (.20, -70), (.28, 0)]); glitch(s, .30, .44, 7, .8); [s.k('Knob%d' % i, s=[(.44, 1), (.54 + .008 * i, 1.7), (.62, 1.2), (.70, 1.7), (.78, 1.2), (.86, 1.6), (.95, 1)]) for i in range(14) if 'Knob%d' % i in m.bones]; s.k('Hips', rx=[(.44, 0), (.54, -26), (.86, -24), (.96, 0)], y=[(.44, 0), (.50, -.14), (.56, .20), (.86, .18), (.97, 0)]); rearup(s, [(.46, 0), (.55, 1), (.62, .7), (.70, 1), (.78, .7), (.86, 1), (.96, 0)]); s.k('Head', rz=[(.10, 0), (.15, 18), (.21, -18), (.27, 0)]); m.cries.append(.58)
    i = m.idle; code(i, 1); i.w('Hips', y=(.035, 3)); i.w('Head', rz=(7, 1)); [i.k(j, rx=[(q * .1, 0), (q * .1 + .06, -9), (q * .1 + .12, 0)]) for q, j in enumerate(LEGS8)]
    t = m.attack; code(t, 3); t.k('Hips', y=[(0, 0), (.38, -.34), (.46, -.38), (.52, .10), (.60, 0)], rx=[(0, 0), (.40, 8), (.54, 10), (.90, 6), (1, -20)]); crawl(t.during(.46, 1), 5, 1.7, [(0, 0), (.1, 1), (.9, 1), (1, .2)]); glitch(t, .54, .92, 6, .9); rearup(t, [(.84, 0), (.96, 1), (1, .4)])
    k = m.strike; code(k, 1); rearup(k, [(0, .4), (.10, -.3), (.24, .8), (.36, -.3), (.50, .8), (.62, -.2), (1, 0)]); k.k('Hips', rx=[(0, -20), (.10, 12), (.24, -12), (.36, 12), (.50, -12), (.7, 0)])
    l = m.leave; code(l, 2); l.k('Head', rz=[(.02, 0), (.08, 18), (.14, -18), (.20, 18), (.28, 0)]); glitch(l, .34, .92, 9, 1.0); l.k('Bob', s=[(.40, 1), (.46, .7), (.50, 1.05), (.56, .5), (.60, .85), (.68, .3), (.74, .55), (.84, .15), (.95, .02)], y=[(.40, 0), (.9, .8)])


# ------------------------------------------------------------------ 306: Railgun
@star(306, 'Railgun', tall=2.7, does='stay', voice='Machine', pitch=.7, see=1)
def railgun(b):
    s = base(b); s.flies = True; b.j('Hips', 'Bob', (0, .62, 0)); b.j('Chest', 'Hips', (0, .98, .10)); b.j('Head', 'Chest', (0, 1.42, .06)); s.paint('hazard', 'plain', C(.96, .76, .16), edge=.4)
    s.box((0, .60, .05), (.92, .40, 1.30), 'shell', bevel=.08, bone='Hips', taper=(.86, .9)); s.box((0, .84, .10), (.70, .12, .90), 'gun', bevel=.03, bone='Hips'); [s.box((x * .30, .82, -.56), (.16, .10, .06), 'cyan', bevel=.02, bone='Hips') for x in (-1, 1)]
    for side, x in SIDES:               # its tracks: a belt of pads over five wheels
        n = b.j('Track' + side, 'Hips', (x * .60, .34, .05)); prof = []
        for i in range(22):
            a = i * math.tau / 22; z, y = math.cos(a), math.sin(a); L = .62; q = np.array([x * .60, .34 + y * .28, .05 + z * .28 + (L if z > 0 else -L) * min(1, abs(z) * 3)]); s.box(q, (.30, .055, .15), 'rubber', rot=(math.degrees(math.atan2(z, y)), 0, 0), bevel=.01, bone=n)
        for i in range(5):
            w = b.j('Wheel%d%s' % (i, side), 'Hips', (x * .60, .30, -.52 + .285 * i)); c = np.array([x * .60, .30, -.52 + .285 * i]); s.loft([(c + [-.13, 0, 0], .15, .15, dict(tilt=(0, 0, 90))), (c + [.13, 0, 0], .15, .15, dict(tilt=(0, 0, 90)))], 'gun', n=9, bone=w); s.box(c + [x * .14, 0, 0], (.02, .20, .05), 'hazard', bone=w); s.box(c + [x * .14, 0, 0], (.02, .05, .20), 'hazard', bone=w)
        s.box((x * .62, .68, .05), (.40, .05, 1.36), 'shellB', bevel=.02, bone='Hips'); s.box((x * .46, .36, .05), (.20, .14, 1.16), 'gun', bone='Hips')
    s.lathe([(.36, 0), (.40, .05), (.36, .12), (.26, .16)], 'gun', n=14, bone='Chest') if False else s.loft([((0, .90, .10), .38, .38), ((0, .98, .10), .40, .40), ((0, 1.06, .10), .30, .30)], 'gun', n=14, bone='Chest'); s.box((0, 1.22, .16), (.54, .36, .60), 'shell', bevel=.07, bone='Chest', taper=(.86, .86))
    s.rubbed((0, 1.60, .10), (.40, .30, .30), .07, 'shell', bone='Head'); s.tube([(0, 1.36, .10), (0, 1.48, .10)], .06, 'gun', n=7, bone='Head'); s.blob((0, 1.61, -.06), (.115, .115, .06), 'dark', n=12, k=5, bone='Head'); s.blob((0, 1.61, -.10), (.070, .070, .045), 'cyan', n=10, k=5, bone='Head'); b.mark('eye', 'Head', (0, 1.6, -.1)); [s.tube([(x * .16, 1.74, .16), (x * .20, 2.00, .22)], [.014, .008], 'gun', n=4, bone='Head') for x in (-1, 1)]; [s.blob((x * .20, 2.01, .22), .026, 'pink', n=6, k=4, bone='Head') for x in (-1, 1)]
    b.j('Rail', 'Chest', (.0, 1.26, -.10))
    for x in (-1, 1):                   # two long rails, coils round them, and what crackles between
        s.box((x * .115, 1.26, -.98), (.075, .16, 1.70), 'gun', bevel=.02, bone='Rail'); s.box((x * .160, 1.26, -.98), (.02, .06, 1.60), 'cyan', bone='Rail')
    for i in range(6):
        n = b.j('Coil%d' % i, 'Rail', (0, 1.26, -.42 - .24 * i)); s.ringtube((0, 1.26, -.42 - .24 * i), .19, .035, 'shellB' if i % 2 else 'shell', n=12, k=5, bone=n)
    s.tube([(0, 1.26, -.20), (0, 1.26, -1.70)], .022, 'cyan', n=5, bone='Rail'); s.box((0, 1.26, -.12), (.34, .30, .36), 'shell', bevel=.05, bone='Rail'); t = (0, 1.26, -1.90); b.mark('mouth', 'Rail', t)
    [s.tube([(x * .24, 1.08, .40), (x * .30, 1.40, .50), (x * .34, 1.60, .56)], [.05, .045, .055], 'gun', n=7, bone='Chest') for x in (-1, 1)]; [b.shed('smoke', 'Chest', (x * .34, 1.64, .56), 'arrive show idle attack strike leave', way=(0, 1, 0), cone=10, r=.02, k=.7, rate=7) for x in (-1, 1)]
    b.shed('bolts', 'Rail', (0, 1.26, -1.1), 'show attack', (.20, .92), r=.18, k=.8, rate=26, colour=((.3, .9, 1), (1, 1, 1))); b.shed('glow', 'Rail', t, 'attack', (.10, .92), r=.02, k=1.6, rate=16, colour=((.2, .9, 1), (.8, 1, 1))); b.shed('sparks', 'Rail', t, 'attack', (.48, .92), way=(0, 0, -1), cone=30, r=.05, k=1.5, rate=160, speed=(4., 9.), colour=((.4, .95, 1), (1, 1, 1))); b.shed('dust', 'Hips', (0, .06, .7), 'show', (.02, .34), r=.4, k=1., rate=34); b.shed('smoke', 'Rail', t, 'strike', (0, 1), way=(0, 1, 0), cone=14, r=.06, k=.9, rate=26); return b


@moves(306)
def _(m):
    roll = lambda c, a, z, n, f=(1, 1): [(c.k('Wheel%d%s' % (i, d), rx=[(a, 0), (z, 360 * n * g), (1, 360 * n * g)]), None) for i in range(5) for d, g in (('L', f[0]), ('R', f[1]))]; charge = lambda c, ks, n=5: [c.w('Coil%d' % i, env=ks, sx=(.20, n, -i / 6), sy=(.20, n, -i / 6)) for i in range(6)]
    a = m.arrive; a.k('Bob', z=[(0, -6), (.56, .25), (.66, 0)], rx=[(.50, 0), (.60, 9), (.70, -3), (.78, 0)]); roll(a, 0, .60, 4); a.w('Hips', env=[(0, 1), (.55, 1), (.62, .2)], y=(.018, 19)); a.k('Head', y=[(0, -.34), (.66, -.34), (.82, .05), (.9, 0)], ry=[(.80, 0), (.88, 30), (.96, -20), (1, 0)]); a.k('Rail', z=[(0, -.9), (.62, -.9), (.84, 0)])
    s = m.show; s.w('Hips', y=(.008, 31)); s.k('Bob', ry=[(.02, 0), (.14, 90), (.20, 90), (.34, 360), (1, 360)]); roll(s, .02, .34, 4, (1, -1)); s.k('Head', ry=[(.04, 0), (.12, -50), (.22, 40), (.34, 0), (.38, 24), (.42, -24), (.46, 0)], y=[(.44, 0), (.52, .10), (.86, .10), (.95, 0)]); s.k('Rail', rx=[(.34, 0), (.42, -34), (.80, -30), (.94, 0)], ry=[(.40, 0), (.44, 20), (.50, -20), (.56, 0)]); charge(s, [(.44, 0), (.56, 1), (.84, 1.4), (.90, 0)], 14); s.k('Hips', rx=[(.50, 0), (.56, 4), (.86, 4), (.95, 0)]); m.cries.append(.60); s.k('Chest', y=[(.44, 0), (.54, .08), (.86, .08), (.95, 0)])
    i = m.idle; i.w('Hips', y=(.008, 15)); i.k('Head', ry=[(0, 0), (.2, 34), (.45, 34), (.6, -34), (.85, -34), (1, 0)]); i.w('Rail', rx=(2.5, 1)); charge(i, [(0, .3), (1, .3)], 2)
    t = m.attack; t.w('Hips', y=(.010, 25)); t.k('Head', rx=[(0, 0), (.3, 10), (.9, 10), (1, 0)]); charge(t, [(0, 0), (.10, .5), (.48, 1.6), (.53, .4), (.9, .4), (1, 0)], 11); t.k('Rail', z=[(0, 0), (.44, -.12), (.50, -.12), (.52, -.42), (.60, -.30), (.90, -.26), (1, 0)], rx=[(.50, 0), (.525, -9), (.62, 0)]); t.k('Bob', z=[(.50, 0), (.53, -.34), (.90, -.44), (1, 0)], rx=[(.50, 0), (.53, -8), (.66, -2), (.9, -2), (1, 0)]); roll(t, .50, .60, -1); t.during(.52, .92).w('Rail', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], x=(.010, 13))
    k = m.strike; k.w('Hips', y=(.008, 9)); k.k('Rail', rx=[(0, 0), (.25, -20), (.7, -20), (1, 0)]); k.k('Head', rx=[(0, 0), (.3, -8), (.45, 8), (.6, -8), (.75, 0)])
    l = m.leave; l.w('Hips', y=(.010, 15)); l.k('Head', rx=[(.02, 0), (.09, 16), (.16, 0), (.22, 16), (.30, 0)], y=[(.34, 0), (.48, -.34), (1, -.34)]); l.k('Rail', z=[(.34, 0), (.48, -.9), (1, -.9)]); l.k('Bob', ry=[(.38, 0), (.62, 180)], z=[(.58, 0), (1, -8)], s=[(.86, 1), (1, .04)]); roll(l, .38, 1, 5)


# ------------------------------------------------------------------ 307: Gatling Storm
@star(307, 'Gatling Storm', tall=3.1, does='stay', voice='Machine', pitch=.6, see=1)
def gatling(b):
    s = base(b); s.paint('hazard', 'plain', C(.96, .76, .16), edge=.4); s.paint('brass', 'metal', C(.94, .74, .30)); b.j('Hips', 'Bob', (0, 1.10, .04)); b.j('Chest', 'Hips', (0, 1.30, 0)); b.j('Head', 'Chest', (0, 1.96, -.24)); s.loft([((0, 1.00, .04), .26, .24), ((0, 1.10, .04), .32, .28), ((0, 1.24, .02), .28, .26)], 'gun', n=10, bone='Hips')
    s.box((0, 1.62, 0), (1.00, .70, .78), 'shell', bevel=.13, bone='Chest', taper=(.88, .90)); s.box((0, 1.60, -.40), (.54, .40, .06), 'shellB', bevel=.03, bone='Chest'); [s.box((x * .15, 1.60, -.44), (.05, .30, .02), 'hazard', rot=(0, 0, 24), bone='Chest') for x in (-1, 0, 1)]; s.box((0, 1.66, .46), (.66, .54, .30), 'gun', bevel=.05, bone='Chest')
    s.rubbed((0, 2.08, -.22), (.50, .30, .36), .08, 'shell', bone='Head'); s.box((0, 2.08, -.415), (.38, .13, .03), 'screen', bevel=.015, bone='Head'); s.box((0, 2.08, -.432), (.30, .045, .012), 'pink', bone='Head'); b.mark('eye', 'Head', (0, 2.08, -.4)); s.tube([(.18, 2.2, -.12), (.24, 2.52, -.06)], [.012, .008], 'gun', n=4, bone='Head'); s.blob((.24, 2.53, -.06), .028, 'pink', n=6, k=4, bone='Head')
    for side, x in SIDES:
        b.leg('', side, [(.30, 1.04, .04), (.42, .72, -.20), (.38, .30, .12), (.38, .12, .02)], [.13, .12, .10, .095], 'gun', foot='none', parent='Hips'); [s.box(np.array(p) * [x, 1, 1], z, 'shell', rot=r, bevel=.04, bone=j + side) for p, z, r, j in (((.38, .86, -.10), (.24, .36, .26), (30, 0, 0), 'Leg'), ((.40, .50, -.04), (.22, .40, .24), (-34, 0, 0), 'Shin'))]; s.box((x * .38, .08, -.06), (.34, .14, .58), 'shellB', bevel=.04, bone='Foot' + side); [s.box((x * .38 + q * .11, .07, -.38), (.08, .10, .12), 'gun', bevel=.02, bone='Foot' + side) for q in (-1, 0, 1)]
        S = np.array([x * .62, 1.76, 0]); a = b.j('Arm' + side, 'Chest', S); s.blob(S, (.17, .19, .19), 'shellB', n=10, k=5, bone=a); s.box(S + [x * .16, -.04, -.06], (.26, .30, .50), 'shell', bevel=.06, bone=a); g = S + [x * .16, -.06, -.40]; n = b.j('Barrel' + side, a, g); s.loft([(g + [0, 0, .10], .15, .15, dict(tilt=(-90, 0, 0))), (g + [0, 0, -.02], .16, .16, dict(tilt=(-90, 0, 0)))], 'gun', n=10, bone=n)
        for q in range(6):              # six barrels each
            t = q * math.tau / 6; o = np.array([math.sin(t) * .095, math.cos(t) * .095, 0]); s.tube([g + o, g + o + [0, 0, -.72]], .030, 'gun', n=6, bone=n); s.ringtube(g + o + [0, 0, -.72], .024, .012, 'brass', n=6, k=3, bone=n)
        [s.ringtube(g + [0, 0, z], .125, .022, 'hazard' if z < -.5 else 'shell', n=12, k=4, bone=n) for z in (-.26, -.60)]; t = g + [0, 0, -.80]
        s.tube(bend([S + [x * .16, .12, .06], S + [x * .10, .34, .22], np.array([x * .30, 1.92, .46])], 6), .055, 'brass', n=5, flat=(1.4, .6), bone=a if False else 'Chest')
        b.shed('pops', a, t, 'show', (.62, .84), way=(0, 0, -1), cone=8, r=.05, k=1.2, rate=30, colour=((1, .8, .4), (1, 1, .9))); b.shed('pops', a, t, 'attack', (.48, .94), way=(0, 0, -1), cone=8, r=.06, k=1.7, rate=40, colour=((1, .8, .4), (1, 1, .9))); b.shed('sparks', a, t, 'attack', (.48, .94), way=(0, 0, -1), cone=16, r=.05, k=1.3, rate=130, speed=(5., 10.)); b.shed('coins', a, S + [x * .30, 0, -.1], 'show attack', (.50, .94), way=(x, .6, .2), cone=16, r=.02, k=.7, rate=30, colour=((.95, .74, .30), (1, .9, .5))); b.shed('smoke', a, t, 'strike', way=(0, 1, 0), cone=14, r=.08, k=.9, rate=20)
    b.shed('smoke', 'Chest', (0, 1.96, .56), 'arrive show idle attack strike leave', way=(0, 1, .2), cone=10, r=.1, k=.8, rate=8); b.shed('dust', 'Bob', (0, .08, 0), 'arrive', (.55, .70), r=.7, k=1.7, rate=150); b.mark('mouth', 'Chest', (0, 1.68, -1.25)); return b


@shot(307)
def _(s):
    tech(s); s.paint('tracer', 'glow', C(1, .74, .30), hot=C(1, 1, .9), cool=C(1, .36, .10)); s.tube([(0, 0, .60), (0, 0, -.10)], [.012, .055], 'tracer', n=6); s.spike((0, 0, -.08), (0, 0, -.30), .058, 'tracer', n=6, steps=1)


@moves(307)
def _(m):
    spin = lambda c, ks: [c.k('Barrel' + d, rz=[(t, 360 * v * f) for t, v in ks]) for d, f in (('L', 1), ('R', -1))]
    a = enter(m, 'drop'); spin(a, [(0, 0), (1, 1)]); a.k('Head', y=[(.54, 0), (.60, -.08), (.72, .03), (.8, 0)], ry=[(.74, 0), (.82, 30), (.92, -30), (1, 0)]); a.both('Arm*', rx=[(0, 40), (.58, 40), (.72, -8), (1, 0)])
    s = m.show; spin(s, [(0, 0), (.20, 0), (.60, 6), (.86, 20), (1, 21)]); stomp(s, 'L', .10, .34, (0, 0, .10)); stomp(s, 'R', .20, .34, (0, 0, .10)); s.both('Arm*', rx=[(.22, 0), (.30, -70), (.38, -70), (.46, 0), (.56, 0), (.62, -40), (.86, -40), (.95, 0)], rz=[(.56, 0), (.62, 24), (.86, 24), (.95, 0)]); s.k('Hips', ry=[(.44, 0), (.50, 50), (.58, -50), (.64, 0), (.70, 26), (.78, -26), (.86, 0)], y=[(.50, 0), (.58, -.08), (.86, -.08), (.95, 0)]); s.during(.62, .85).w('Chest', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], x=(.016, 15), y=(.010, 21)); s.k('Head', ry=[(.44, 0), (.50, -30), (.58, 30), (.64, 0)]); m.cries.append(.62)
    i = m.idle; spin(i, [(0, 0), (1, 1)]); breathe(i, 3, .7); i.k('Head', ry=[(0, 0), (.2, 34), (.45, 34), (.6, -34), (.85, -34), (1, 0)]); i.both('Arm*', rx=[(0, 0), (.5, 5), (1, 0)])
    t = m.attack; spin(t, [(0, 0), (.10, 0), (.46, 5), (.94, 17), (1, 18)]); t.foot('R', [(.10, (0, 0, 0)), (.18, (.05, .2, -.16)), (.26, (.08, 0, -.32)), (.92, (.08, 0, -.32)), (1, (0, 0, 0))]); t.k('Hips', y=[(.10, 0), (.28, -.14), (.92, -.14), (1, 0)], rx=[(.1, 0), (.28, 4), (.50, -2), (.92, -4), (1, 0)]); t.both('Arm*', rx=[(0, 0), (.24, 10), (.44, 0), (.94, 0), (1, 0)]); t.during(.49, .94).w('Chest', env=[(0, 0), (.06, 1), (.94, 1), (1, 0)], x=(.020, 19), y=(.012, 26), ry=(5, 2)); t.during(.49, .94).w('Head', env=[(0, 0), (.06, 1), (.94, 1), (1, 0)], y=(.014, 23)); t.k('Bob', z=[(.48, 0), (.56, -.10), (.92, -.20), (1, 0)])
    k = m.strike; spin(k, [(0, 0), (.5, 3), (1, 4)]); k.both('Arm*', rx=[(0, 0), (.3, -60), (.7, -60), (1, 0)]); k.k('Head', rx=[(.2, 0), (.35, 12), (.5, -4), (.65, 12), (.8, 0)])
    l = m.leave; spin(l, [(0, 0), (.4, 1), (1, 10)]); l.k('ArmR', rx=[(.02, 0), (.12, -120), (.30, -120), (.42, 0)], rz=[(.10, 0), (.15, 16), (.20, -10), (.26, 16), (.32, 0)]); l.k('Hips', y=[(.40, 0), (.50, -.22), (.56, 0)]); l.k('Bob', y=[(.50, 0), (1, 9)], ry=[(.6, 0), (1, 180)]); l.air([(.50, 0), (.56, 1)]); shrink(l, .86, 1)


# ------------------------------------------------------------------ 312: Zero-Day Exploit
@star(312, 'Zero-Day Exploit', tall=3.7, does='stay', voice='Machine', pitch=.8, see=1)
def cablehydra(b):
    s = base(b); s.flies = True; b.j('Hips', 'Bob', (0, .50, 0)); b.j('Chest', 'Hips', (0, 1.04, .06)); s.box((0, .50, .06), (1.10, .92, .92), 'gun', bevel=.05, bone='Hips'); s.box((0, .98, .06), (1.18, .08, 1.00), 'shell', bevel=.02, bone='Hips')
    for q in range(5):                  # a rack of servers for a body, its lights running
        y = .18 + .16 * q; s.box((0, y, -.42), (.98, .12, .06), 'shell' if q % 2 else 'dark', bevel=.012, bone='Hips'); [s.box((-.40 + .115 * i, y, -.456), (.05, .035, .014), ('cyan', 'pink', 'lime')[(i + q) % 3], bone='Hips') for i in range(8)]
    [s.box((x * .565, .50, .06), (.05, .80, .80), 'shellB', bevel=.02, bone='Hips') for x in (-1, 1)]; [s.ringtube((x * .595, .52, .06), .22, .04, 'shell', n=14, k=4, rot=(0, 90, 0), bone='Hips') for x in (-1, 1)]
    look = (('', 0, 0, 'cyan', (.3, 1, 1), 'angry'), ('L', .56, -.36, 'pink', (1, .35, .65), 'angry'), ('R', -.56, -.36, 'lime', (.55, 1, .3), 'angry'), ('M', .30, -.90, 'lime', (.55, 1, .3), 'flat'), ('N', -.30, -.90, 'pink', (1, .35, .65), 'flat'))
    for n, x, dy, col, rgb, mood in look:
        P = [(x * .40, 1.00, .08), (x * 1.10, 1.62 + dy * .4, .26), (x * 1.50, 2.26 + dy, .02), (x * 1.55, 2.60 + dy, -.42)]; b.neck(P, [.085, .080, .075, .070], 'rubber', names=('Neck' + n, 'Neck2' + n), head='Head' + n, steps=9, n=7); Q = [curve([(i / 3, np.array(p)) for i, p in enumerate(P)], u) for u in (.18, .34, .5, .66, .82)]; [s.ringtube(q, .092, .022, col if i % 2 else 'shell', n=9, k=4, rot=(90 - (6, 20, 46, 66, 80)[i], 0, 0), bone='Neck' + n if i < 2 else 'Neck2' + n) for i, q in enumerate(Q)]
        e = np.array(P[-1]); k = 1.0 if not n else .80 if n in 'LR' else .60; s.rubbed(e + [0, .02, -.16 * k], (.46 * k, .38 * k, .40 * k), .07 * k, 'shell', bone='Head' + n); s.box(e + [0, .03 * k, -.365 * k], (.36 * k, .26 * k, .03), 'screen', bevel=.015, bone='Head' + n); face(b, e + [0, .03 * k, -.385 * k], .18 * k, .13 * k, 'Head' + n, mood, rgb); j = b.j('Jaw' + n, 'Head' + n, e + [0, -.17 * k, -.06 * k]); s.box(e + [0, -.22 * k, -.18 * k], (.38 * k, .06 * k, .36 * k), 'gun', bevel=.015, bone=j); [s.spike(e + [q * .13 * k, -.19 * k, -.33 * k], e + [q * .13 * k, -.10 * k, -.36 * k], .028 * k, 'shell', n=4, steps=1, bone=j) for q in (-1, 0, 1)]
        [s.tube([e + [q * .12 * k, .20 * k, -.12 * k], e + [q * .20 * k, .40 * k, -.04 * k]], [.018 * k, .010 * k], 'gun', n=4, bone='Head' + n) for q in (-1, 1)]; m_ = e + [0, -.12 * k, -.45 * k]; c = [rgb, tuple(lt(C(*rgb), .5))]; b.shed('confetti', 'Head' + n, m_, 'show', (.54, .84), way=(0, 0, -1), cone=18, r=.05, k=1.2 * k, rate=46, speed=(2., 5.), gravity=0., colour=c); b.shed('confetti', 'Head' + n, m_, 'attack', (.48, .92), way=(0, 0, -1), cone=16, r=.06, k=1.5 * k, rate=70, speed=(4., 9.), gravity=0., colour=c)
        if not n:
            b.mark('eye', 'Head', e + [0, 0, -.38]); b.mark('mouth', 'Head', m_)
    for i in range(6):                  # plugs dragging behind it
        a = math.radians(-60 + 24 * i); P = [(math.sin(a) * .4, .22, .50), (math.sin(a) * .8, .10, .50 + math.cos(a) * .50), (math.sin(a) * 1.2, .05, .50 + math.cos(a) * 1.0)]; b.tail(P, [.045, .040, .040], 'rubber', joints=2, n=5, steps=5, name='Cable' + 'ABCDEF'[i], loose=None); s.box(P[-1], (.10, .08, .16), ('cyan', 'pink', 'lime')[i % 3], rot=(0, math.degrees(a), 0), bevel=.015, bone='Cable%s2' % 'ABCDEF'[i])
    b.shed('bolts', 'Hips', (0, .9, 0), 'arrive show idle attack strike leave', r=.8, k=.9, rate=12, colour=((.4, .95, 1), (1, .5, .8))); b.shed('confetti', 'Hips', (0, .8, 0), 'arrive show idle attack strike leave', r=.8, k=.8, rate=14, colour=((.3, 1, 1), (1, .35, .65)), gravity=0., up=.6, speed=(.2, .8)); return b


@shot(312)
def _(s):
    tech(s); rng = np.random.RandomState(4)      # a wall of corrupt blocks
    for i in range(16):
        x, y = -.45 + .30 * (i % 4), -.36 + .26 * (i // 4); d = .10 + .16 * rng.rand(); s.box((x + .04 * rng.randn(), y + .03 * rng.randn(), .10 * rng.randn()), (d * 1.6, d, d), ('cyan', 'pink', 'lime', 'dark')[rng.randint(4)], bevel=.01)


@moves(312)
def _(m):
    H = ('', 'L', 'R', 'M', 'N'); C6 = 'ABCDEF'

    def sway(c, n, amp=1.0, env=None):
        for i, h in enumerate(H):
            c.w('Neck' + h, env, ry=(8 * amp, n, i / 5), rx=(6 * amp, n, i / 5 + .3), rz=(5 * amp, n, i / 5 + .1)); c.w('Neck2' + h, env, ry=(10 * amp, n, i / 5 + .15), rx=(6 * amp, n, i / 5 + .45))
        [c.w('Cable' + q, env, ry=(8 * amp, n, i / 6)) for i, q in enumerate(C6)]
    jit = lambda c, a, z, n, w=.12: c.k('Bob', x=[(a, 0)] + [q for i in range(n) for q in ((a + (z - a) * (i + .04) / n, w * (1, -1, .6, -.4)[i % 4]), (a + (z - a) * (i + .96) / n, w * (1, -1, .6, -.4)[i % 4]))] + [(z, 0)])
    a = m.arrive; a.k('Bob', y=[(0, 5), (.26, 0), (.30, .16), (.36, 0)]); [a.k('Neck' + h, s=[(0, .05), (.34 + .08 * i, .05), (.50 + .08 * i, 1.12), (.58 + .08 * i, 1)], rx=[(.34 + .08 * i, 30), (.56 + .08 * i, -8), (.66 + .08 * i, 0)]) for i, h in enumerate(H)]; [a.k('Cable' + q, s=[(0, .05), (.36, .05), (.50, 1)]) for q in C6]; sway(a, 1, 1, [(0, 0), (.7, 0), (1, 1)]); [a.k('Jaw' + h, rx=[(.50 + .08 * i, 0), (.55 + .08 * i, 30), (.64 + .08 * i, 0)]) for i, h in enumerate(H)]
    s = m.show; sway(s, 4, 1.1, [(0, 1), (.46, 1), (.54, .3), (.84, .3), (1, 1)]); [s.k('Head' + h, rz=[(.04 + .05 * i, 0), (.08 + .05 * i, 24), (.13 + .05 * i, -24), (.18 + .05 * i, 0)]) for i, h in enumerate(H)]; [s.k('Jaw' + h, rx=[(t, 0), (t + .02, 24), (t + .04, 0)]) for h, t in (('L', .10), ('R', .16), ('M', .22), ('N', .28), ('', .34))]; jit(s, .42, .52, 8); [(s.k('Neck' + h, rx=[(.46, 0), (.54 + .012 * i, 20), (.60 + .012 * i, -14), (.84, -10), (.95, 0)]), s.k('Head' + h, rx=[(.46, 0), (.54 + .012 * i, 14), (.60 + .012 * i, -20), (.84, -16), (.95, 0)]), s.k('Jaw' + h, rx=[(.55 + .012 * i, 0), (.61 + .012 * i, 40), (.68, 24), (.74, 40), (.84, 34), (.90, 0)])) for i, h in enumerate(H)]; m.cries.append(.61)
    i = m.idle; sway(i, 1, 1.3); [i.k('Jaw' + h, rx=[(.15 * q, 0), (.15 * q + .05, 20), (.15 * q + .10, 0)]) for q, h in enumerate(H)]
    t = m.attack; sway(t, 2, 1.0, [(0, 1), (.2, .3), (.9, .3), (1, 1)]); [(t.k('Neck' + h, rx=[(.05, 0), (.42, -26), (.53, 28), (.92, 24), (1, 0)]), t.k('Neck2' + h, rx=[(.05, 0), (.42, -16), (.53, 16), (.92, 14), (1, 0)]), t.k('Head' + h, rx=[(.05, 0), (.42, 20), (.53, -30), (.92, -26), (1, 0)]), t.k('Jaw' + h, rx=[(.45, 0), (.52, 42), (.92, 38), (.98, 0)])) for h in H]; jit(t, .30, .48, 9); t.k('Hips', rx=[(.1, 0), (.42, -5), (.53, 5), (.92, 4), (1, 0)])
    k = m.strike; sway(k, 2, 1.4); [k.k('Head' + h, rx=[(.1, 0), (.2, 14), (.3, -6), (.4, 14), (.5, -6), (.6, 0)]) for h in H]; [k.k('Jaw' + h, rx=[(.1, 0), (.2, 24), (.3, 4), (.4, 24), (.5, 4), (.6, 0)]) for h in H]
    l = m.leave; sway(l, 2); [l.k('Head' + h, rz=[(.02, 0), (.10, 22), (.18, -22), (.26, 22), (.34, 0)]) for h in H]; [l.k('Neck' + h, s=[(.38 + .05 * i, 1), (.52 + .05 * i, .04), (1, .04)]) for i, h in enumerate(H)]; [l.k('Cable' + q, s=[(.40, 1), (.54, .04), (1, .04)]) for q in C6]; jit(l, .60, .96, 9, .3); l.k('Bob', s=[(.70, 1), (.74, .6), (.80, .9), (.86, .3), (.92, .5), (.97, .02)])


# ------------------------------------------------------------------ 313: Orbital Strike
@star(313, 'Orbital Strike', tall=3.4, does='stay', voice='Machine', pitch=.9, see=1)
def satellite(b):
    s = base(b); s.flies = True; s.paint('foil', 'metal', C(.98, .78, .32)); s.paint('solar', 'gem', C(.14, .24, .62)); c = np.array([0, 1.70, 0]); b.j('Hips', 'Bob', c); b.j('Chest', 'Hips', c); b.j('Head', 'Chest', c + [0, -.05, -.30])
    s.loft([(c + [0, -.52, 0], .30, .30), (c + [0, -.44, 0], .40, .40), (c + [0, .34, 0], .40, .40), (c + [0, .46, 0], .28, .28)], 'foil', n=8, bone='Chest'); [s.belt(c + [0, y, 0], .41, .41, .08, .02, 'shell', n=8, bone='Chest') for y in (-.38, .28)]; [s.box(c + [math.sin(a) * .395, -.05, math.cos(a) * .395], (.20, .30, .02), 'shell' if i % 2 else 'gun', rot=(0, math.degrees(a), 0), bone='Chest') for i, a in enumerate(np.linspace(0, math.tau, 9)[:-1]) if i != 4]
    s.rubbed(c + [0, -.04, -.40], (.50, .40, .16), .07, 'shell', bone='Head'); s.box(c + [0, -.04, -.485], (.40, .29, .03), 'screen', bevel=.02, bone='Head'); face(b, c + [0, -.04, -.50], .20, .145, 'Head', 'flat', (.55, 1, .4)); b.mark('eye', 'Head', c + [0, -.04, -.5])
    b.j('Dish', 'Chest', c + [0, .48, 0]); s.tube([c + [0, .44, 0], c + [0, .66, .02]], .045, 'gun', n=6, bone='Dish'); d = c + [0, .84, -.04]; s.loft([(d + [0, -.20, .10], .08, .08, dict(tilt=(-40, 0, 0))), (d + [0, -.10, .02], .34, .34, dict(tilt=(-40, 0, 0))), (d + [0, .02, -.07], .52, .52, dict(tilt=(-40, 0, 0))), (d + [0, .0, -.055], .48, .48, dict(tilt=(-40, 0, 0))), (d + [0, -.14, .05], .10, .10, dict(tilt=(-40, 0, 0)))], 'shell', n=14, bone='Dish'); s.tube([d + [0, -.12, .04], d + [0, .28, -.30]], [.018, .012], 'gun', n=4, bone='Dish'); s.blob(d + [0, .29, -.31], .055, 'pink', n=8, k=5, bone='Dish')
    for side, x in SIDES:               # wings of solar cells that fold up, and little arms to wave
        n1 = b.j('Wing' + side, 'Chest', c + [x * .42, .02, .05]); s.tube([c + [x * .40, .02, .05], c + [x * .62, .02, .05]], .035, 'gun', n=6, bone=n1); up = n1
        for q in range(3):
            n = n1 if q == 0 else b.j('Wing%d%s' % (q + 1, side), up, c + [x * (.60 + .52 * q), .02, .05]); up = n; p = c + [x * (.86 + .52 * q), .02, .05]; s.box(p, (.48, .72, .035), 'shell', bevel=.01, bone=n); [s.box(p + [(i - .5) * .22, (j - 1) * .225, z], (.20, .205, .012), 'solar', bone=n) for i in (0, 1) for j in (0, 1, 2) for z in (-.022, .022)]; q and [s.tube([p + [-x * .32, y, 0], p + [-x * .18, y, 0]], .018, 'gun', n=5, bone=n) for y in (-.22, .22)]
        S = c + [x * .34, -.34, -.22]; b.arm(side, S, S + [x * .16, -.14, -.06], S + [x * .10, -.24, -.24], (.040, .034, .030, .034), 'gun', 'fist')
    n = b.j('Cannon', 'Chest', c + [0, -.52, 0]); s.loft([(c + [0, -.50, 0], .22, .22), (c + [0, -.70, 0], .20, .20), (c + [0, -.92, 0], .12, .12), (c + [0, -1.02, 0], .16, .16), (c + [0, -.98, 0], .10, .10)], 'gun', n=10, bone=n); [s.ringtube(c + [0, y, 0], r, .025, 'pink', n=12, k=4, rot=(90, 0, 0), bone=n) for y, r in ((-.68, .215), (-.84, .165))]; t = c + [0, -1.04, 0]; s.blob(t + [0, .04, 0], .085, 'cyan', n=8, k=4, bone=n); b.mark('mouth', 'Cannon', t)
    h = b.j('Target', 'Bob', (0, .06, 0)); [s.ringtube((0, .06, 0), r, .016, 'pink', n=26, k=3, rot=(90, 0, 0), bone=h) for r in (.42, .86)]; [s.box((math.sin(a) * .86, .06, math.cos(a) * .86), (.05, .02, .34), 'pink', rot=(0, math.degrees(a), 0), bone=h) for a in np.linspace(0, math.tau, 5)[:-1]]
    b.shed('glow', 'Cannon', t, 'show idle attack', r=.02, k=.8, rate=9, colour=((.2, .9, 1), (.8, 1, 1))); b.shed('sparks', 'Cannon', t, 'show', (.56, .84), way=(0, -1, 0), cone=10, r=.03, k=1.2, rate=120, speed=(4., 7.), colour=((.4, .95, 1), (1, 1, 1))); b.shed('glow', 'Cannon', t, 'attack', (.2, .92), r=.02, k=1.6, rate=14, colour=((.2, .9, 1), (.8, 1, 1))); b.shed('sparkle', 'Dish', d + [0, .29, -.31], 'show idle attack', r=.05, k=1., rate=10, colour=((1, .4, .7), (1, 1, 1))); b.shed('dust', 'Hips', c + [0, -.5, .3], 'arrive leave', way=(0, -1, 0), cone=16, r=.1, k=.9, rate=40, colour=((.6, .85, 1), (1, 1, 1))); return b


@shot(313)
def _(s):
    tech(s); s.tube([(0, 0, 1.0), (0, 0, -.55)], [.050, .14], 'cyan', n=8); s.spike((0, 0, -.50), (0, 0, -.95), .15, 'cyan', n=8, steps=1); [s.ringtube((0, 0, z), .22, .026, 'pink', n=14, k=3) for z in (-.30, .10, .50)]


@moves(313)
def _(m):
    fold = lambda c, ks: ([c.k('Wing' + d, ry=[(t, 84 * f * v) for t, v in ks]) for d, f in (('L', 1), ('R', -1))], [c.k('Wing%d%s' % (q, d), ry=[(t, (-168 if q == 2 else 168) * f * v) for t, v in ks]) for q in (2, 3) for d, f in (('L', 1), ('R', -1))]); aim = lambda c, ks, n=1: c.k('Target', s=[(t, max(.02, v)) for t, v in ks], ry=[(0, 0), (1, 90 * n)])
    a = m.arrive; a.k('Bob', y=[(0, 7), (.52, .25), (.70, -.10), (.86, .06), (1, 0)], ry=[(0, 720), (.60, 0), (1, 0)]); a.k('Target', y=[(0, -7), (.52, -.25), (.70, .10), (.86, -.06), (1, 0)], s=[(0, .02), (.7, .02), (.9, 1.1), (1, 1)]); fold(a, [(0, 1), (.56, 1), (.84, -.04), (.92, 0)]); a.k('Dish', rx=[(.6, 60), (.86, -8), (1, 0)]); a.k('ArmR', rx=[(.74, 0), (.82, -110), (.94, -110), (1, 0)])
    s = m.show; s.w('Bob', y=(.05, 3)); s.w('Target', y=(-.05, 3)); s.k('ArmR', rx=[(0, 0), (.05, -130), (.18, -130), (.24, 0)], rz=[(.05, 0), (.08, 26), (.11, -10), (.14, 26), (.17, 0)]); s.k('Dish', ry=[(.18, 0), (.30, 180), (.40, 90), (.48, 360), (1, 360)], rx=[(.18, 0), (.26, 24), (.40, -14), (.48, 0)]); s.k('Head', ry=[(.20, 0), (.28, 24), (.38, -24), (.46, 0)], rx=[(.48, 0), (.55, 22), (.86, 20), (.95, 0)]); s.k('Chest', ry=[(.48, 0), (.60, 0), (.86, 0), (1, 0)]); [s.k('Wing' + d, rz=[(.46, 0), (.56, 16 * f), (.86, 14 * f), (.96, 0)]) for d, f in (('R', 1), ('L', -1))]; s.k('Cannon', y=[(.46, 0), (.55, -.16), (.86, -.14), (.95, 0)], s=[(.46, 1), (.55, 1.25), (.86, 1.2), (.95, 1)]); s.k('Bob', y=[(.46, 0), (.56, .35), (.86, .32), (.97, 0)]); s.k('Target', y=[(.46, 0), (.56, -.35), (.86, -.32), (.97, 0)]); aim(s, [(0, 1), (.46, 1), (.54, 1.5), (.60, .7), (.68, 1.2), (.76, .8), (.86, 1), (1, 1)], 6); m.cries.append(.58)
    i = m.idle; i.w('Bob', y=(.07, 1)); i.w('Target', y=(-.07, 1)); aim(i, [(0, 1), (.25, 1.08), (.5, 1), (.75, 1.08), (1, 1)], 1); i.k('Dish', ry=[(0, 0), (.3, 40), (.7, -40), (1, 0)]); i.k('Head', ry=[(0, 0), (.3, -16), (.7, 16), (1, 0)])
    t = m.attack; t.k('Bob', y=[(0, 0), (.42, .5), (.52, .72), (.62, .5), (1, 0)]); t.k('Target', y=[(0, 0), (.42, -.5), (.52, -.72), (.62, -.5), (1, 0)]); aim(t, [(0, 1), (.30, 1.7), (.46, .35), (.51, 2.0), (.7, 1.2), (1, 1)], 5); t.k('Cannon', y=[(0, 0), (.42, -.22), (.50, -.24), (.52, .16), (.60, -.1), (1, 0)], s=[(0, 1), (.46, 1.45), (.53, 1.1), (1, 1)]); t.k('Chest', ry=[(0, 0), (.48, 360), (1, 360)]); t.k('Dish', rx=[(0, 0), (.4, -30), (.9, -30), (1, 0)]); [t.k('Wing' + d, rz=[(0, 0), (.44, 22 * f), (.53, -10 * f), (.7, 8 * f), (1, 0)]) for d, f in (('R', 1), ('L', -1))]; t.k('ArmR', rx=[(.1, 0), (.34, -90), (.5, -90), (.53, -40), (.8, 0)]); t.during(.52, .9).w('Hips', env=[(0, 0), (.1, 1), (.9, .4), (1, 0)], x=(.012, 11))
    k = m.strike; k.w('Bob', y=(.05, 1)); aim(k, [(0, 1), (1, 1)], 1); k.both('Arm*', rx=[(0, 0), (.2, -140), (.6, -140), (1, 0)]); k.k('Head', rz=[(0, 0), (.25, 16), (.5, -16), (.75, 0)])
    l = m.leave; l.k('ArmR', rx=[(0, 0), (.08, -130), (.32, -130), (.42, 0)], rz=[(.08, 0), (.13, 26), (.18, -10), (.23, 26), (.28, -10), (.32, 0)]); fold(l, [(.34, 0), (.56, 1), (1, 1)]); aim(l, [(0, 1), (.36, 1), (.52, .02), (1, .02)], 2); l.k('Bob', y=[(.50, 0), (.58, -.2), (1, 8.5)], ry=[(.54, 0), (1, 900)]); shrink(l, .86, 1)
