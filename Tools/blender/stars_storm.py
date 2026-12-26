"""Storm's creatures."""
from performance import *          # noqa: F401,F403  (the moves)
from spellkit import *             # noqa: F401,F403  (the workshop)

VIOLET, NIGHT, VOLT, BRASS = C(.44, .28, .80), C(.16, .13, .34), C(1, .92, .36), C(.94, .72, .30)


def storm(b):
    b.paint('volt', 'glow', C(1, .92, .40), hot=C(1, 1, .92), cool=C(.70, .45, 1)); b.paint('arc', 'glow', C(.66, .52, 1), hot=C(1, 1, 1), cool=C(.32, .20, .86)); b.paint('cloud', 'plain', C(.40, .37, .58), brush=.30, edge=.5); b.paint('cloudB', 'plain', C(.62, .58, .80), brush=.30, edge=.5); b.paint('brass', 'metal', BRASS); b.paint('dark', 'plain', C(.10, .08, .18))


def bolt(s, path, r, mat='volt', bone=None):
    """A streak of lightning: a zigzag blade along a path."""
    s.tube([np.array(p, float) for p in path], [r * (1 - .75 * i / (len(path) - 1)) for i in range(len(path))], mat, n=4, flat=(1, .45), **({'bone': bone} if bone else {}))


# ------------------------------------------------------------------ 124: Spark Lash
@star(124, 'Spark Lash', tall=2.2, does='stay', voice='Biped', pitch=1.2, see=1)
def tamer(b):
    b = figure('Spell_124', species='Cat', build='Slim', skin=[.34, .30, .52], belly=[.86, .82, .96], mark=[.18, .14, .32], hair=[.22, .18, .40], outfit='Coat', main=[.56, .18, .62], second=[.96, .92, .98], trim=[1, .84, .34], hat='Tophat', hatColor=[.20, .14, .36], coatLength=1.15, epaulettes=True, right='Baton', left='None', gem=[1, .9, .4], eyes=[1, .92, .35], brows=9)
    storm(b.s); t = b.held('R', 'tip'); P = [t, t + [.02, -.12, -.30], t + [.05, -.34, -.60], t + [.02, -.52, -.95], t + [-.06, -.58, -1.32], t + [-.12, -.50, -1.70]]
    b.tail(P, [.030, .028, .024, .020, .015, .006], 'volt', joints=5, n=5, steps=15, root='HandR', name='Whip', loose=(.055, .10, .0035)); b.shed('sparks', 'Whip5', P[-1], 'show idle attack strike', r=.04, k=.8, rate=16); b.shed('bolts', 'Whip3', P[3], 'show attack', r=.22, k=.8, rate=16)
    for a, z in ((.20, .24), (.36, .40), (.56, .60)):
        b.shed('sparks', 'Whip5', P[-1], 'show', (a, z), r=.05, k=1.6, rate=700); b.shed('pops', 'Whip5', P[-1], 'show', (a, z), r=.02, k=1.6, rate=40)
    b.shed('sparks', 'Whip5', P[-1], 'attack', (.47, .56), r=.06, k=1.8, rate=600); b.shed('sparkle', 'Chest', b.at('Chest') + [0, .3, 0], 'arrive leave', r=.6, rate=30); return b


@shot(124)
def _(s):
    storm(s); bolt(s, [(0, 0, .75), (.16, .06, .45), (-.10, -.04, .30), (.13, .05, .0), (-.06, -.02, -.16), (0, 0, -.62)][::-1], .10); [s.spike((x, 0, z), (x * 3.2, .05, z - .10), .035, 'arc', n=4, steps=1) for x, z in ((.10, .02), (-.08, .30), (.09, .46))]


@moves(124)
def _(m):
    a = enter(m, 'whirl'); a.both('Arm*', rz=[(0, 70), (.60, 70), (.80, 0)])
    s = m.show                           # cracks it left, right and over his head, tips his hat
    for t0, side in ((.20, 1), (.36, -1)):
        s.k('ArmR', rx=[(t0 - .13, 0), (t0 - .05, -168), (t0, -74), (t0 + .06, -40), (t0 + .08, 0)], ry=[(t0 - .10, 0), (t0 - .04, 46 * side), (t0 + .01, -34 * side), (t0 + .08, 0)]); s.k('ForeR', rx=[(t0 - .12, 0), (t0 - .05, -84), (t0, 0)]); s.k('Chest', ry=[(t0 - .12, 0), (t0 - .05, 24 * side), (t0 + .02, -26 * side), (t0 + .09, 0)], rx=[(t0 - .1, 0), (t0, 14), (t0 + .08, 0)])
    s.k('ArmR', rx=[(.42, 0), (.47, -176), (.66, -176), (.74, 0)], rz=[(.42, 0), (.47, 10), (.66, 10), (.74, 0)]); s.during(.45, .64).w('ArmR', env=[(0, 0), (.2, 1), (.9, 1), (1, 0)], rx=(26, 4), rz=(26, 4, .25)); twirl(s, .46, .62, 1); s.k('ArmL', rx=[(.72, 0), (.79, -146), (.92, -146), (1, 0)], rz=[(.72, 0), (.79, -30), (.92, -30), (1, 0)]); s.k('ForeL', rx=[(.72, 0), (.79, -70), (.92, -70), (1, 0)]); s.k('Head', rx=[(.76, 0), (.82, 16), (.90, 16), (.97, 0)], rz=[(.76, 0), (.82, 12), (.90, 12), (.97, 0)]); m.cries.append(.56); s.foot('L', [(.14, (0, 0, 0)), (.19, (0, .1, .2)), (.22, (0, 0, .28)), (.66, (0, 0, .28)), (.74, (0, 0, 0))])
    i = m.idle; breathe(i, 2, 1.1); i.k('ArmR', rx=-34); i.w('ArmR', rx=(12, 2), rz=(10, 2, .25)); i.k('ArmL', rx=8, rz=24); i.k('ForeL', rx=-60, rz=-40)
    t = m.attack; hurl(t, 'R', .5, .34, 40); t.k('ArmR', ry=[(.2, 0), (.42, 30), (.56, -20), (.8, 0)]); t.foot('L', [(.30, (0, 0, 0)), (.40, (0, .2, .24)), (.48, (0, 0, .44)), (.8, (0, 0, .44)), (.94, (0, 0, 0))]); t.k('Hips', y=[(.36, 0), (.5, -.12), (.78, -.10), (.94, 0)]); t.k('Jaw', rx=[(.44, 0), (.52, 20), (.7, 0)])
    k = m.strike; k.k('ArmR', rx=[(0, 0), (.3, -150), (.7, -150), (1, -34)]); k.w('ArmR', env=[(0, 0), (.3, 1), (.7, 1), (1, 0)], rx=(20, 3), rz=(20, 3, .25)); k.k('ArmL', rz=[(0, 0), (.4, 50), (1, 24)])
    l = m.leave; l.k('ArmL', rx=[(0, 0), (.14, -140), (.26, -140), (.40, -40), (.52, 0)], rz=[(.26, 0), (.40, 60), (.52, 0)]); l.k('Chest', rx=[(.24, 0), (.38, 40), (.48, 36), (.58, 0)]); l.k('ArmR', rx=[(.24, 0), (.38, 40), (.5, 40), (.6, 0)]); away(m, 'whirl', .58)


# ------------------------------------------------------------------ 125: Thunder Hare
@star(125, 'Thunder Hare', tall=2.5, does='charge', voice='Beast', pitch=1.35, see=.85)
def hare(b):
    b.coat('Rabbit', skin=[.52, .42, .86], belly=[.98, .94, 1], mark=[.30, .20, .60], eyes=[1, .95, .4], brows=12); storm(b)
    b.quad(H=.86, L=1.12, G=.27, neck=(.34, .20), nr=(.86, .74, .66), k=1.15, legs=(.105, .075, .050, .048), foot='paw', r=.082, hump=-.04, tuck=.80, back=(.17, .12, .060, .055))
    for side, x in SIDES:               # lightning for antlers, and running down its flanks
        q = b.put((x * .08, .46, .02)); bolt(b.s, [q, q + [x * .16, .16, .05], q + [x * .10, .26, .02], q + [x * .30, .46, .08], q + [x * .24, .56, .04], q + [x * .44, .82, .12]], .080, 'volt', 'Head'); bolt(b.s, [q + [x * .10, .26, .02], q + [x * .02, .38, -.10], q + [x * .10, .44, -.14], q + [x * .04, .62, -.26]], .050, 'volt', 'Head')
        for z0, bn in ((-.36, 'Chest'), (.30, 'Hips')):
            bolt(b.s, [(x * .262, 1.04, z0 - .10), (x * .285, .96, z0 + .02), (x * .280, .90, z0 - .05), (x * .27, .76, z0 + .12)], .034, 'volt', bn)
        b.shed('sparks', 'FootF' + side, (x * .18, .06, -.42), 'show attack', r=.05, k=.8, rate=22); b.shed('sparks', 'FootB' + side, (x * .18, .06, .46), 'show attack', r=.05, k=.9, rate=26)
    for i in range(6):                  # a thundercloud for a tail
        a = i * math.tau / 6; b.s.blob((math.sin(a) * .11, .98 + math.cos(a) * .10, .72 + .04 * (i % 2)), .11, 'cloudB' if i % 2 else 'cloud', n=7, k=4, bone='Hips')
    b.s.blob((0, .98, .80), .12, 'cloudB', n=7, k=4, bone='Hips'); b.shed('bolts', 'Head', b.put((0, .85, .05)), 'arrive show idle attack strike leave', r=.35, k=.8, rate=12); b.shed('bolts', 'Chest', (0, .9, 0), 'attack', (.48, 1), r=.6, k=1.4, rate=50); b.shed('sparks', 'Hips', (0, .3, .5), 'attack', (.5, 1), r=.4, k=1.2, rate=160); b.shed('smoke', 'Hips', (0, .98, .84), 'arrive attack leave', r=.1, k=.8, rate=20, colour=((.5, .45, .7), (.75, .7, .9))); b.shed('bolts', 'Hips', (0, .3, -.5), 'strike', (0, .3), r=.8, k=2.0, rate=60); return b


@moves(125)
def _(m):
    zig = lambda c, a, b, n, w: c.k('Bob', x=[(a, 0)] + [(a + (b - a) * (i + 1) / (n + 1), w * (1 if i % 2 else -1)) for i in range(n)] + [(b, 0)], ry=[(a, 0)] + [(a + (b - a) * (i + .5) / (n + 1), 34 * (1 if i % 2 else -1)) for i in range(n + 1)] + [(b, 0)])
    a = m.arrive; a.k('Bob', z=[(0, -7), (.60, 0)], y=[(0, 0), (.14, .9), (.26, 0), (.42, 1.1), (.58, 0)]); zig(a, 0, .60, 3, 1.5); gait(a.during(0, .62), 3, .8, .30, 'bound', env=[(0, 1), (.9, 1), (1, 0)], run=13); a.k('Hips', sy=[(.56, 1), (.64, .82), (.76, 1.08), (.86, 1)]); a.k('Head', ry=[(.70, 0), (.80, 26), (.90, -20), (1, 0)])
    s = m.show                           # a thump, a dash all round its stage, up on its haunches with the storm in its antlers
    [s.foot('BR', [(u, (0, 0, 0)), (u + .02, (0, .16, .02)), (u + .04, (0, 0, 0))]) for u in (.03, .08, .13)]; s.k('Bob', x=[(.18, 0), (.24, .9), (.30, 0), (.36, -.9), (.42, 0)], z=[(.18, 0), (.24, -.55), (.30, -1.0), (.36, -.55), (.42, 0)], ry=[(.18, 0), (.21, 130), (.24, 180), (.30, 270), (.36, 360), (.42, 360)]); gait(s.during(.17, .44), 5, .62, .28, 'bound', run=12)
    s.k('Hips', rx=[(.48, 0), (.56, -46), (.86, -46), (.95, 0)], y=[(.48, 0), (.56, -.08), (.86, -.08), (.95, 0)]); s.foot('FL', [(.48, (0, 0, 0)), (.57, (0, .62, .10)), (.86, (0, .62, .10)), (.95, (0, 0, 0))]); s.foot('FR', [(.48, (0, 0, 0)), (.57, (0, .56, .16)), (.86, (0, .56, .16)), (.95, (0, 0, 0))]); s.during(.56, .88).w('Head', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], rz=(5, 9)); s.k('Head', rx=[(.48, 0), (.57, 26), (.64, 14), (.86, 16), (.95, 0)]); roar(s, .70, .14, up=8, jaw=22, chest=0)
    i = m.idle; breathe(i, 3, 1.4); i.w('Head', rz=(5, 1)); i.foot('BR', [(0, (0, 0, 0)), (.10, (0, 0, 0)), (.15, (0, .14, .02)), (.20, (0, 0, 0)), (.30, (0, 0, 0)), (.35, (0, .14, .02)), (.40, (0, 0, 0)), (1, (0, 0, 0))])
    t = m.attack; t.k('Hips', y=[(0, 0), (.38, -.20), (.46, -.22), (.52, .06), (.6, 0)], rx=[(0, 0), (.40, 8), (.52, -8), (.6, 0)]); t.k('Head', rx=[(0, 0), (.4, -12), (.6, 18), (.94, 26), (1, 10)]); zig(t, .5, 1, 4, 1.35); t.k('Bob', y=[(.5, 0), (.58, .8), (.66, .05), (.74, .9), (.82, .05), (.92, .9), (1, .1)]); gait(t.during(.48, 1), 3, .9, .30, 'bound', env=[(0, 0), (.1, 1), (1, 1)], run=14)
    k = m.strike; k.k('Bob', y=[(0, .1), (.22, 1.3), (.5, 0)], rx=[(0, 0), (.26, -180), (.5, -360), (1, -360)]); k.k('Hips', sy=[(.46, 1), (.56, .82), (.7, 1.06), (.8, 1)]); k.air([(0, 1), (.42, 1), (.5, 0)])
    l = m.leave; l.k('Head', ry=[(0, 0), (.10, 30), (.22, -30), (.32, 0)]); l.k('Hips', y=[(.30, 0), (.40, -.18), (.46, .05), (.52, 0)]); l.k('Bob', z=[(.44, 0), (1, 9)], y=[(.44, 0), (.56, .9), (.68, 0), (.82, 1.0), (.96, 0)]); zig(l, .44, 1, 3, 1.3); gait(l.during(.42, 1), 3, .8, .3, 'bound', env=[(0, 0), (.1, 1), (1, 1)], run=13); shrink(l, .86, 1)


# ------------------------------------------------------------------ 128: Thunderclap
@hold('Beater')
def _(self, H, x):
    s = self.s; storm(s); s.tube([H + [0, .06, .10], H + [0, -.02, -.14], H + [0, -.06, -.40]], [.020, .020, .017], 'brass', n=6); s.blob(H + [0, -.065, -.46], .075, 'volt', n=8, k=5)


@star(128, 'Thunderclap', tall=2.7, does='stay', voice='Biped', pitch=.75, see=1)
def drummer(b):
    b = figure('Spell_128', species='Raccoon', build='Stout', skin=[.50, .47, .62], belly=[.94, .92, 1], mark=[.18, .14, .28], hair=[.3, .26, .46], outfit='Vest', main=[.34, .20, .62], second=[.50, .47, .62], trim=[1, .82, .32], hat='Kerchief', hatColor=[.98, .80, .26], sash=True, extra=[1, .82, .30], right='Beater', left='Beater', gem=[1, .9, .4], eyes=[1, .94, .4], brows=14)
    s = b.s; storm(s); s.paint('hide', 'plain', C(.96, .90, .76), brush=.12); s.paint('drumA', 'cloth', C(.52, .24, .78)); c = np.array([0, 1.58, .42]); R = .98; s.ringtube(c, R, .035, 'brass', n=22, k=5, bone='Chest', arc=300, rot=(0, 0, -60 + 180)) if False else s.ringtube(c, R, .035, 'brass', n=22, k=5, bone='Chest')
    for q in ((0, 1.5, .10), (.16, 1.36, .10), (-.16, 1.36, .10)):       # (what holds the ring to his back)
        s.tube([np.array(q), (np.array(q) + c) / 2, c + [q[0] * 2.2, (q[1] - 1.45) * 3.0, 0], c + [q[0] / .16 * R * .8 if q[0] else 0, R if not q[0] else -R * .6, 0]], .024, 'brass', n=5, bone='Chest')
    for i in range(7):                  # a ring of drums at his back
        a = math.radians(-114 + 38 * i); p = c + [math.sin(a) * R, math.cos(a) * R, 0]; n = 'Drum%d' % i; b.j(n, 'Chest', p); s.loft([((p[0], p[1], p[2] - .16), .150, .150, dict(tilt=(-90, 0, 0))), ((p[0], p[1], p[2]), .190, .190, dict(tilt=(-90, 0, 0))), ((p[0], p[1], p[2] + .16), .150, .150, dict(tilt=(-90, 0, 0)))], 'drumA', n=10, bone=n)
        s.blob(p + [0, 0, -.165], (.140, .140, .016), 'hide', n=10, k=3, bone=n); s.ringtube(p + [0, 0, -.16], .150, .020, 'brass', n=10, k=4, bone=n); bolt(s, [p + [.05, .09, -.186], p + [-.03, .01, -.186], p + [.03, .0, -.186], p + [-.05, -.09, -.186]], .022, 'volt', n)
    for i, (t0, dr) in enumerate(((.10, 1), (.16, 5), (.22, 2), (.27, 4), (.32, 1), (.36, 5), (.40, 2), (.44, 4), (.56, 3), (.70, 0), (.70, 6))):
        a = math.radians(-114 + 38 * dr); p = c + [math.sin(a) * R, math.cos(a) * R, -.2]; b.shed('pops', 'Drum%d' % dr, p, 'show', (t0, t0 + .03), r=.03, k=1.4 if i > 7 else .9, rate=60, colour=((1, .9, .4), (.8, .7, 1)))
    b.shed('bolts', 'Chest', c, 'show', (.54, .80), r=1.0, k=1.7, rate=46); b.shed('bolts', 'Chest', c, 'arrive idle strike leave', r=1.0, k=1., rate=8); b.shed('bolts', 'Chest', c + [0, .5, 0], 'attack', (.46, 1), r=1.1, k=1.8, rate=50); b.shed('notes', 'Chest', c, 'show', r=1.0, k=1., rate=9, colour=((1, .9, .4), (.75, .6, 1))); b.shed('smoke', 'Hips', b.at('Hips') + [0, -.7, 0], 'arrive show idle attack strike leave', r=.6, k=1.2, rate=10, colour=((.45, .42, .62), (.66, .62, .82))); return b


@shot(128)
def _(s):
    storm(s); bolt(s, [(0, 0, -1.0), (.12, .04, -.52), (-.10, -.03, -.40), (.16, .05, .10), (-.08, -.03, .22), (.06, .02, .95)], .13); [bolt(s, [p, p + np.array([x, .08, .26]), p + np.array([x * .6, .04, .34]), p + np.array([x * 1.6, .12, .62])], .05, 'arc') for p, x in ((np.array([.05, 0, -.45]), .20), (np.array([-.04, 0, .1]), -.22))]


@moves(128)
def _(m):
    beat = lambda c, side, t, up=-150, to=-70, w=.06: (c.k('Arm' + side, rx=[(t - w * 1.6, 0), (t - w * .7, up), (t, to), (t + w * .35, to - 16), (t + w * 1.2, 0)]), c.k('Fore' + side, rx=[(t - w * 1.6, 0), (t - w * .7, -60), (t, -6), (t + w * 1.2, 0)]))
    def drum(c, i, t, k=1.0):
        c.k('Drum%d' % i, s=[(t - .005, 1), (t + .012, 1 + .28 * k), (t + .05, 1)], z=[(t - .005, 0), (t + .012, .07 * k), (t + .05, 0)])
    a = enter(m, 'drop'); a.both('Arm*', rx=[(0, -150), (.5, -150), (.60, -40), (1, 0)]); [drum(a, i, .60 + .02 * i, 1.2) for i in range(7)]
    s = m.show
    for i, (t, dr) in enumerate(((.10, 1), (.16, 5), (.22, 2), (.27, 4), (.32, 1), (.36, 5), (.40, 2), (.44, 4))):       # quicker and quicker, side to side...
        beat(s, 'R' if dr < 3 else 'L', t, w=.045 if i < 4 else .034); drum(s, dr, t); s.k('Chest', ry=[(t - .03, 0), (t, 12 if dr < 3 else -12), (t + .03, 0)], rx=[(t - .02, 0), (t, 6), (t + .03, 0)])
    s.both('Arm*', rx=[(.46, 0), (.51, -188), (.54, -192), (.56, -96), (.60, -90), (.64, -186), (.68, -190), (.70, -100), (.84, -150), (.95, 0)], rz=[(.46, 0), (.52, 16), (.84, 30), (.95, 0)]); drum(s, 3, .56, 1.6); [drum(s, i, .70, 1.7) for i in range(7)]; hop(s, .50, .56, .24, .12); hop(s, .63, .70, .34, .14); roar(s, .78, .14, up=20, jaw=30)
    i = m.idle; breathe(i, 2, 1.2); [(beat(i, q, t, -96, -58, .08), drum(i, d, t, .7)) for q, t, d in (('R', .20, 2), ('L', .45, 4), ('R', .70, 2), ('L', .90, 4))]; i.w('Hips', rz=(3, 2))
    t = m.attack; slam(t, .5, .36, .14); [drum(t, i, .5 + .008 * i, 1.9) for i in range(7)]; [(beat(t, q, u, -130, -62, .03), drum(t, d, u, 1.1)) for q, u, d in (('R', .66, 1), ('L', .71, 5), ('R', .76, 2), ('L', .81, 4), ('R', .86, 1), ('L', .91, 5))]; t.k('Jaw', rx=[(.46, 0), (.52, 30), (.64, 0)])
    k = m.strike; [(beat(k, q, u, -150, -70, .06), drum(k, d, u, 1.4)) for q, u, d in (('R', .20, 2), ('L', .34, 4), ('R', .62, 1), ('L', .62, 5))]
    l = m.leave; l.k('ArmR', rx=[(0, 0), (.12, -170), (.36, -170), (.48, 0)]); l.grip('R', on=None, ry=[(.08, 0), (.40, 1440), (1, 1440)], rx=[(0, 0), (.10, -60), (.38, -60), (.5, 0)]); l.k('ArmL', rx=[(0, 0), (.12, -60), (.36, -60), (.48, 0)], rz=[(.1, 0), (.14, 50), (.36, 50), (.48, 0)]); l.k('Head', rx=[(.1, 0), (.16, -10), (.34, -10), (.46, 0)]); away(m, 'leap', .52)


# ------------------------------------------------------------------ 130: Skyfall Serpent
@star(130, 'Skyfall Serpent', tall=3.4, does='passing', voice='Beast', pitch=.95, see=1)
def serpent(b):
    b.coat('Draconian', skin=[.30, .24, .66], belly=[1, .88, .46], mark=[.16, .10, .40], horn=[1, .90, .50], eyes=[1, .95, .4], brows=18); storm(b); b.s.flies = True; b.j('Hips', 'Bob', (0, 1.30, .30)); b.j('Chest', 'Hips', (0, 1.42, -.10))
    b.neck([(0, 1.42, -.06), (.10, 1.90, -.24), (0, 2.42, -.34), (0, 2.66, -.62)], [.235, .225, .20, .175], 'skin', names=('Neck', 'Neck2', 'Neck3'), steps=11); b.put = b.head((0, 2.68, -.62), (8, 0, 0), 1.25)
    P = b.tail([(0, 1.50, -.10), (-.10, 1.02, .34), (.70, .60, .62), (1.06, .82, -.24), (.40, .46, -.92), (-.72, .52, -.70), (-1.16, .84, .14), (-.86, 1.10, .92), (-.10, 1.02, 1.42)], [.235, .24, .235, .225, .205, .18, .145, .10, .03], 'skin', joints=8, n=9, steps=26, root='Hips', name='Tail', loose=None)
    pts = [(0, 2.50, -.42), (.02, 2.42, -.18), (.10, 2.10, -.06), (.10, 1.74, .10), (0, 1.60, .16)]; b.spikes(pts, .34, .070, 'volt', bone=chain(pts[1:], ['Neck3', 'Neck2', 'Neck', 'Chest'], soft=.4), lean=.5)
    names = ['Tail' + ('' if i == 0 else str(i + 1)) for i in range(8)]
    for i in range(4, 25, 2):           # a crest of sparks all along it
        jn = names[min(7, i * 8 // 26)]; p = P[i] + [0, .20 * (1 - i / 30), 0]; b.s.spike(p, p + [0, .26 - .006 * i, .06], .060 - .001 * i, 'volt' if i % 4 == 0 else 'arc', n=4, steps=1, flat=(.45, 1), bone=jn)
    for side, x in SIDES:               # fins at its throat, whiskers
        n = b.j('Fin' + side, 'Neck3', (x * .16, 2.36, -.34)); b.s.slab([(0, -.05), (.34, .30), (.30, .10), (.46, .10), (.32, -.08), (.38, -.22), (0, -.16)] if x > 0 else [(0, -.05), (0, -.16), (-.38, -.22), (-.32, -.08), (-.46, .10), (-.30, .10), (-.34, .30)], .018, 'arc', c=(x * .15, 2.36, -.32), rot=(0, x * 24, 0), bone=n)
        q = b.put((x * .08, .16, -.44)); b.tail([q, q + [x * .16, -.10, -.10], q + [x * .30, -.32, .02], q + [x * .34, -.56, .16]], [.014, .012, .010, .003], 'volt', joints=3, n=4, steps=6, root='Head', name='Whisker' + side, loose=(.07, .16, .001))
    b.shed('bolts', 'Tail3', P[8], 'arrive show idle attack strike leave', r=.6, k=1.1, rate=12); b.shed('bolts', 'Neck2', (.1, 2.1, -.2), 'show idle attack', r=.5, k=.9, rate=10); b.shed('smoke', 'Tail6', P[18], 'arrive show idle attack strike leave', r=.7, k=1.3, rate=12, colour=((.42, .38, .62), (.66, .62, .84))); b.shed('bolts', 'Head', b.put((0, .16, -.5)), 'show attack', (.52, .82), way=(0, 0, -1), cone=20, r=.15, k=1.5, rate=60, speed=(2., 5.)); b.shed('sparks', 'Head', b.put((0, .16, -.5)), 'show attack', (.52, .82), way=(0, 0, -1), cone=24, r=.1, k=1.6, rate=160); return b


@moves(130)
def _(m):
    T = ['Tail'] + ['Tail%d' % i for i in range(2, 9)]; swim = lambda c, n, amp=1.0, env=None: ([c.w(j, env, ry=(9 * amp, n, -.09 * i), rx=(4 * amp, n, .25 - .09 * i)) for i, j in enumerate(T)], [c.w(j, env, ry=(6 * amp, n, .12 * i), rx=(4 * amp, n, .3 + .12 * i)) for i, j in enumerate(('Neck', 'Neck2', 'Neck3'))])
    a = m.arrive; a.k('Bob', y=[(0, 7.5), (.44, 1.0), (.62, -.15), (.80, .25), (1, .10)], ry=[(0, -720), (.62, 0), (1, 0)], x=[(0, 1.4), (.25, -1.0), (.44, .5), (.6, 0)], s=[(0, .5), (.4, 1)]); swim(a, 4, 1.5); a.k('Head', rx=[(0, 40), (.44, 34), (.64, -14), (1, 0)])
    s = m.show; s.w('Bob', y=(.08, 3, 0, .10)); swim(s, 4, 1.1); s.k('Neck2', rx=[(0, 0), (.12, 20), (.24, 20), (.34, -4), (.46, 26), (.56, -22), (.82, -18), (.94, 0)], ry=[(0, 0), (.12, 34), (.24, -34), (.34, 0)]); s.k('Bob', y=[(.40, 0), (.50, -.22), (.58, .46), (.82, .42), (.95, 0)]); roar(s, .66, .26, up=14, jaw=34, chest=4); s.both('Fin*', rz=[(.48, 0), (.58, 40), (.80, 36), (.94, 0)])
    i = m.idle; i.w('Bob', y=(.08, 1, 0, .10)); swim(i, 1, 1.1); i.wboth('Fin*', rz=(12, 2))
    t = m.attack; t.k('Bob', y=[(0, .1), (.30, 1.2), (.48, 1.5), (.82, .1), (1, .25)], rx=[(.40, 0), (.56, 22), (.86, 14), (1, 0)], ry=[(.10, 0), (.46, 360), (1, 360)], rz=[(.52, 0), (.94, 360), (1, 360)]); swim(t, 4, 1.6); t.k('Neck', rx=[(.42, 0), (.60, 44), (1, 40)]); t.k('Neck2', rx=[(.42, 0), (.60, 26), (1, 22)]); t.k('Head', rx=[(.42, 0), (.60, -34), (1, -30)]); t.k('Jaw', rx=[(.48, 0), (.58, 32), (1, 30)])
    k = m.strike; swim(k, 3, 1.6); k.k('Bob', y=[(0, .25), (.5, 1.4), (1, .8)], rx=[(0, 0), (.4, -20), (1, 0)]); k.k('Neck', rx=[(0, 40), (.6, 0)]); k.k('Jaw', rx=[(0, 30), (.3, 0)])
    l = m.leave; swim(l, 3, 1.5); roar(l, .20, .15, up=14, jaw=32); l.k('Bob', y=[(0, .8), (.34, .2), (1, 9)], ry=[(.34, 0), (1, 720)], s=[(.7, 1), (1, .2)])


# ------------------------------------------------------------------ 132: Gale Mark
@star(132, 'Gale Mark', tall=2.9, does='stay', voice='Spirit', pitch=1.2, see=.95)
def crane(b):
    b.coat('Raven', skin=[.92, .94, 1], belly=[1, 1, 1], mark=[.44, .32, .84], eyes=[1, .85, .35], brows=5); storm(b); b.s.paints['beak'] = dict(kind='plain', color=np.array([.98, .80, .34]), edge=.3); b.paint('legs', 'skin', C(.30, .24, .46)); b.paint('quillA', 'leaf', C(.95, .96, 1), color2=C(.52, .42, .92), veins=False); b.paint('quillB', 'leaf', C(.62, .52, .96), color2=C(.26, .18, .56), veins=False); b.paint('covert', 'leaf', C(1, 1, 1), color2=C(.84, .86, 1), veins=False); b.paint('crown', 'plain', C(.92, .26, .40))
    b.trunk([(.46, 1.50, .05, .05, .05), (.34, 1.51, .13, .12, .13), (.10, 1.54, .21, .19, .21), (-.12, 1.60, .24, .21, .24), (-.30, 1.68, .17, .17, .18), (-.38, 1.75, .10, .10, .10)], 'skin', (0, 1.52, .20), (0, 1.60, -.10), n=12); b.neck([(0, 1.68, -.24), (0, 1.94, -.46), (0, 2.22, -.40), (0, 2.46, -.50)], [.165, .095, .075, .080], 'skin', names=('Neck', 'Neck2'), steps=9); put = b.head((0, 2.46, -.50), (6, 0, 0), .62)
    b.s.spike(put((0, .20, -.34)), put((0, .12, -1.30)), .036, 'beak', n=6, steps=2, bone='Head'); b.s.spike(put((0, .16, -.34)), put((0, .10, -1.18)), .026, 'beak', n=5, steps=2, bone='Jaw'); b.s.blob(put((0, .50, -.10)), (.075, .045, .10), 'crown', n=8, k=4, bone='Head')
    for side, x in SIDES:
        b.feathered(side, (.15, 1.72, -.12), 1.42, .66, ('skin', ['quillA', 'quillB'], 'covert'), rows=(11, 9), arm=.055); b.leg('', side, [(.11, 1.46, .06), (.12, 1.02, -.04), (.12, .30, .12), (.12, .10, .08)], [.080, .040, .024, .022], 'legs', foot='talon', r=.052, pad='legs', parent='Hips'); b.shed('swirls', 'Wing3' + side, (x * 1.3, 1.8, 0), 'show attack', r=.2, k=.9, rate=9, colour=((.75, .7, 1), (1, 1, 1))); b.shed('feathers', 'Wing2' + side, (x * .9, 1.7, 0), 'arrive show attack leave', r=.4, k=.8, rate=5, colour=((.8, .75, 1), (1, 1, 1)))
        for i in range(3):              # ribbons of wind tied at its ankles
            pass
    for i in range(4):
        f = (i - 1.5) / 1.5; P = [(f * .08, 1.50, .42), (f * .22, 1.44, .74), (f * .34, 1.20, 1.04), (f * .40, .92, 1.16)]; b.tail(P, [.05, .07, .06, .01], 'quillB' if i % 2 else 'covert', joints=2, n=5, steps=6, flat=(1, .25), name='Plume%s' % 'ABCD'[i], loose=(.08, .18, .001))
    b.shed('swirls', 'Hips', (0, .4, 0), 'arrive show idle attack strike leave', r=.7, k=1.2, rate=5, colour=((.7, .65, 1), (1, 1, 1))); b.shed('bolts', 'Chest', (0, 1.7, 0), 'show attack', (.5, .8), r=1.0, k=1.1, rate=20); b.mark('mouth', 'Chest', (0, 1.75, -.5)); return b


@shot(132)
def _(s):
    storm(s); s.paint('quillA', 'leaf', C(.95, .96, 1), color2=C(.52, .42, .92), veins=False); s.slab([(0, -.55), (.11, -.10), (.10, .35), (.02, .62), (-.02, .62), (-.10, .35), (-.11, -.10)], .03, 'quillA', rot=(90, 0, 0), bulge=.02); s.tube([(0, .02, -.5), (0, .02, .72)], [.010, .016], 'volt', n=5)
    for k in range(2):
        s.tube([(math.sin(t * 7 + k * 3.14) * (.05 + .22 * t), math.cos(t * 7 + k * 3.14) * (.05 + .22 * t), -.45 + 1.1 * t) for t in np.linspace(0, 1, 10)], [.008, .02, .028, .03, .03, .028, .024, .018, .012, .003], 'arc', n=4)


@moves(132)
def _(m):
    a = m.arrive; a.k('Bob', y=[(0, 5.5), (.5, .5), (.66, .0), (1, 0)], z=[(0, -3.4), (.5, -.5), (.66, 0)], ry=[(0, -300), (.62, 0)]); flap(a.during(0, .70), 4, amp=42, mid=16, bob=0); a.both('Wing*', ry=[(.62, 0), (.86, 62), (1, 64)], rz=[(.62, 0), (.86, -8), (1, -10)]); a.both('Wing2*', ry=[(.62, 0), (.86, 50), (1, 52)]); a.both('Leg*', rx=[(0, 40), (.44, 40), (.62, 0)]); a.air([(0, 1), (.58, 1), (.66, 0)])
    fold = dict(ry=64, rz=-10); s = m.show               # a dance: one leg, a sweep of each wing, a whirl, both wings high
    s.both('Wing*', ry=[(0, 64), (.90, 64) if False else (.06, 64), (.12, 6), (.88, 6), (1, 64)], rz=[(0, -10), (.06, -10), (.12, 6), (.88, 6), (1, -10)]); s.both('Wing2*', ry=[(0, 52), (.06, 52), (.12, 0), (.88, 0), (1, 52)]); s.foot('R', [(.05, (0, 0, 0)), (.12, (0, .62, .10)), (.40, (0, .62, .10)), (.46, (0, 0, 0))]); s.k('WingL', rz=[(.12, 0), (.20, -58), (.28, 26), (.36, 0)]); s.k('WingR', rz=[(.20, 0), (.28, 58), (.36, -26), (.44, 0)]); s.k('Chest', rz=[(.12, 0), (.20, -12), (.28, 12), (.38, 0)]); s.k('Neck', ry=[(.12, 0), (.20, -30), (.28, 30), (.38, 0)]); twirl(s, .44, .58, 2, .55); s.air([(.44, 0), (.47, 1), (.55, 1), (.58, 0)])
    s.both('Wing*', rz=[(.56, 0), (.64, 56), (.84, 50), (.90, 0)]); s.k('Neck', rx=[(.56, 0), (.64, -24), (.84, -20), (.92, 0)]); roar(s, .70, .16, up=22, jaw=20, chest=6); flap(s.during(.62, .88), 5, amp=8, mid=0, env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], bob=0)
    i = m.idle; i.both('Wing*', ry=[(0, 64), (.5, 58), (1, 64)], rz=-10); i.both('Wing2*', ry=52); breathe(i, 2, 1.2); i.w('Neck', ry=(12, 1)); i.w('Neck2', rx=(6, 2, .2))
    t = m.attack; t.both('Wing*', ry=[(0, 64), (.16, 0), (.40, -10), (.52, 52), (.70, 44), (.84, 10), (1, 64)], rz=[(0, -10), (.16, 34), (.40, 62), (.52, -20), (.70, -16), (1, -10)]); t.both('Wing2*', ry=[(0, 52), (.16, 0), (.42, 0), (.52, 34), (.8, 20), (1, 52)]); t.k('Bob', y=[(.12, 0), (.40, .75), (.50, .50), (.62, .15), (.76, 0)], ry=[(.10, 0), (.42, 360), (1, 360)]); t.air([(.12, 0), (.18, 1), (.70, 1), (.76, 0)]); t.k('Chest', rx=[(.2, 0), (.42, -20), (.52, 26), (.72, 18), (.9, 0)]); t.k('Neck', rx=[(.2, 0), (.42, -14), (.52, 24), (.72, 18), (.9, 0)])
    k = m.strike; k.both('Wing*', ry=[(0, 64), (.3, 10), (.7, 10), (1, 64)], rz=[(0, -10), (.3, 40), (.7, 36), (1, -10)]); k.both('Wing2*', ry=[(0, 52), (.3, 0), (.7, 0), (1, 52)]); k.foot('L', [(.1, (0, 0, 0)), (.3, (0, .5, .1)), (.7, (0, .5, .1)), (.9, (0, 0, 0))])
    l = m.leave; l.both('Wing*', ry=[(0, 64), (.14, 14), (.34, 30), (.46, 0), (1, 0)], rz=[(0, -10), (.14, 0), (.34, -20), (.46, 10), (1, 10)]); l.both('Wing2*', ry=[(0, 52), (.14, 0)]); l.k('Chest', rx=[(.10, 0), (.24, 34), (.34, 30), (.44, 0)]); l.k('Neck', rx=[(.10, 0), (.24, 30), (.34, 26), (.44, 0)]); flap(l.during(.42, 1), 4, amp=46, mid=6, bob=0); away(m, 'fly', .44)


# ------------------------------------------------------------------ 134: Skyfall Leviathan
@star(134, 'Skyfall Leviathan', tall=3.7, does='dive', voice='Deep', pitch=.6, see=1)
def leviathan(b):
    b.coat('Lizard', reptile=4, skin=[.18, .34, .58], belly=[.80, .92, .92], mark=[.10, .16, .36], eyes=[1, .9, .4], brows=16); storm(b); b.paint('web', 'leather', C(.36, .62, .84)); b.paint('ivory', 'plain', C(.96, .94, .86), edge=.3); b.s.flies = True
    b.trunk([(1.02, 1.30, .14, .14, .14), (.72, 1.30, .36, .30, .32), (.28, 1.34, .60, .48, .52), (-.18, 1.42, .66, .54, .58), (-.56, 1.54, .48, .44, .46), (-.76, 1.66, .30, .28, .28)], 'skin', (0, 1.32, .44), (0, 1.44, -.24), n=14)
    b.neck([(0, 1.58, -.52), (0, 1.98, -.92), (0, 2.46, -.92), (0, 2.74, -1.12)], [.40, .27, .21, .20], 'skin', names=('Neck', 'Neck2', 'Neck3'), steps=10); put = b.put = b.head((0, 2.76, -1.10), (10, 0, 0), 1.55)
    for side, x in SIDES:
        for nm, root, L in (('Wing', (.50, 1.22, -.36), 1.30), ('Fin', (.44, 1.14, .52), .85)):       # four great paddles
            r = np.array(root); n = b.bones_of_wing(side, [r, r + [L * .48, -.08, .10 * L]], 'Chest' if nm == 'Wing' else 'Hips', nm); q = [r * [.85, 1, 1], r + [L * .48, -.06, .10 * L], r + [L * .82, -.12, .34 * L], r + [L, -.16, .66 * L]]; b.s.tube(bend([p * [x, 1, 1] for p in q], 6), [.20, .22, .20, .17, .13, .07, .01], 'skin', n=8, bone=sideways(side, [(n[0], 0), (n[1], r[0] + L * .48)], .2), flat=(1, .26), up=(0, 1, .01)); b.shed('drips', n[1], q[2] * [x, 1, 1], 'show attack', r=.2, k=1., rate=10); b.shed('mist', n[1], q[3] * [x, 1, 1], 'arrive show idle attack strike leave', r=.15, k=.9, rate=8)
        f = b.j('Gill' + side, 'Neck3', (x * .17, 2.62, -.96)); b.s.slab([(0, .10), (.30, .42), (.34, .16), (.52, .12), (.36, -.08), (.40, -.30), (0, -.18)] if x > 0 else [(0, .10), (0, -.18), (-.40, -.30), (-.36, -.08), (-.52, .12), (-.34, .16), (-.30, .42)], .022, 'web', c=(x * .16, 2.62, -.94), rot=(0, x * 30, 0), bone=f)
        b.s.spike(put((x * .14, .36, .05)), put((x * .34, .76, .34)), .05, 'ivory', n=6, steps=3, bone='Head', curl=(x * .05, 0, .03))
    P = b.tail([(0, 1.30, .94), (0, 1.22, 1.42), (0, 1.18, 1.92), (0, 1.30, 2.42)], [.17, .13, .085, .03], 'skin', joints=4, n=8, steps=11, loose=None); b.s.slab([(0, -.10), (.02, -.10), (.36, .34), (.12, .26), (0, .52), (-.12, .26), (-.36, .34)], .022, 'web', c=(0, 1.26, 2.26), rot=euler(80, 0, 0), bone='Tail4')
    pts = [(0, 2.96, -.92), (0, 2.56, -.72), (0, 2.12, -.72), (0, 1.96, -.44), (0, 1.94, -.04), (0, 1.80, .40), (0, 1.58, .86), (0, 1.40, 1.30), (0, 1.30, 1.70)]; b.spikes(pts, .50, .13, 'web', bone=chain([(0, 2.7, -.95), (0, 2.3, -.8), (0, 1.95, -.6), (0, 1.8, -.1), (0, 1.5, .5), (0, 1.35, 1.1), (0, 1.25, 1.5)], ['Neck3', 'Neck2', 'Neck', 'Chest', 'Hips', 'Tail', 'Tail2']), flat=(.22, 1), lean=.8)
    for i in range(5):
        for x in (-1, 1):
            b.s.blob((x * (.54, .645, .61, .48, .31)[i], 1.44 - .05 * i, -.42 + .30 * i), (.03, .060, .075), 'volt', n=7, k=3, bone='Chest' if i < 2 else 'Hips')
    b.s.blob(put((0, .52, -.06)), .055, 'volt', n=7, k=4, bone='Head'); b.shed('smoke', 'Hips', (0, .92, .1), 'arrive show idle attack strike leave', r=1.0, k=1.8, rate=16, colour=((.40, .38, .58), (.66, .64, .82))); b.shed('bolts', 'Chest', (0, 1.3, 0), 'arrive show idle attack strike leave', r=1.2, k=1.4, rate=12)
    n = put((0, .14, -.5)); b.shed('bolts', 'Head', n, 'show', (.54, .82), way=(0, 0, -1), cone=20, r=.2, k=1.8, rate=60, speed=(2., 5.)); b.shed('mist', 'Head', n, 'show', (.54, .82), way=(0, .1, -1), cone=18, r=.12, k=1.6, rate=60, speed=(3., 6.)); b.shed('bolts', 'Chest', (0, 1.4, 0), 'attack', (.5, 1), r=1.2, k=2., rate=70); b.shed('splash', 'Hips', (0, .3, -.4), 'strike', (0, .4), r=1.3, k=2.4, rate=60); b.shed('bolts', 'Hips', (0, .6, -.6), 'strike', (0, .4), r=1.2, k=2.2, rate=90); return b


@moves(134)
def _(m):
    swim = lambda c, n, amp=1.0, env=None: (c.wboth('Wing*', env, rz=(24 * amp, n, 0)), c.wboth('Wing2*', env, rz=(20 * amp, n, -.14)), c.wboth('Fin*', env, rz=(20 * amp, n, .42)), c.wboth('Fin2*', env, rz=(16 * amp, n, .28)), [c.w(j, env, ry=(8 * amp, n, -.12 * i), rx=(3 * amp, n, .2 - .1 * i)) for i, j in enumerate(('Tail', 'Tail2', 'Tail3', 'Tail4'))])
    a = m.arrive; a.k('Bob', y=[(0, -4.4), (.16, -3.4), (.46, 1.3), (.70, .30), (.86, .0), (1, .12)], rx=[(0, -50), (.34, -40), (.56, 8), (.78, 0)], ry=[(0, 180), (.52, 0)]); swim(a, 3, 1.3); a.k('Neck', rx=[(.30, 0), (.52, -26), (.74, 10), (.9, 0)]); a.k('Jaw', rx=[(.40, 0), (.5, 28), (.66, 0)])
    s = m.show; s.w('Bob', y=(.09, 3, 0, .12)); swim(s, 4); s.k('Neck', ry=[(0, 0), (.12, 34), (.26, -34), (.38, 0)], rx=[(.12, 14), (.26, 14), (.38, 0), (.48, 18), (.58, -20), (.82, -16), (.94, 0)] if False else [(0, 0), (.12, 14), (.26, 14), (.38, 0), (.48, 18), (.58, -20), (.82, -16), (.94, 0)]); s.k('Neck2', ry=[(0, 0), (.12, 24), (.26, -24), (.38, 0)]); s.k('Head', ry=[(0, 0), (.12, -20), (.26, 20), (.38, 0)]); roar(s, .67, .28, up=18, jaw=34, chest=6); s.both('Gill*', ry=[(.48, 0), (.58, -46), (.82, -42), (.94, 0)]); s.k('Bob', rx=[(.46, 0), (.58, -14), (.82, -12), (.94, 0)], y=[(.46, 0), (.58, .3), (.82, .26), (.95, 0)])
    i = m.idle; i.w('Bob', y=(.10, 1, 0, .12), rz=(3, 1, .2)); swim(i, 1); i.w('Neck', ry=(9, 1)); i.w('Neck2', ry=(9, 1, .15)); i.wboth('Gill*', ry=(12, 2))
    t = m.attack; t.k('Bob', y=[(0, .12), (.12, -.25), (.40, 2.6), (.50, 2.8), (.66, 2.4), (.95, .2), (1, -.1)], rx=[(0, 0), (.10, 8), (.28, -44), (.50, -10), (.66, 36), (.94, 30), (1, 10)]); swim(t, 4, 1.4); t.k('Neck', rx=[(.44, 0), (.62, 26), (.92, 20), (1, 8)]); t.k('Head', rx=[(.44, 0), (.62, -22), (.92, -22), (1, 0)]); t.k('Jaw', rx=[(.50, 0), (.62, 32), (.94, 36), (1, 6)]); t.both('Gill*', ry=[(.40, 0), (.55, -44), (1, -40)])
    k = m.strike; k.k('Bob', y=[(0, -.1), (.16, -.42), (.7, .25), (1, .15)], rx=[(0, 10), (.2, 16), (.6, -8), (1, 0)]); swim(k, 2, 1.2); k.k('Neck', rx=[(0, 8), (.3, 26), (.7, -10), (1, 0)]); k.k('Head', rz=[(0, 0), (.15, 20), (.3, -20), (.45, 16), (.6, 0)])
    l = m.leave; swim(l, 2, 1.4); roar(l, .20, .16, up=16, jaw=32); l.k('Bob', y=[(0, .15), (.34, .4), (.56, 1.4), (1, -5)], z=[(.34, 0), (1, 3)], rx=[(.30, 0), (.50, -26), (.74, 50), (1, 70)])


# ------------------------------------------------------------------ 135: Maelstrom Eye
@star(135, 'Maelstrom Eye', tall=3.2, does='stay', voice='Deep', pitch=.85, see=1)
def octopus(b):
    b.coat('Otter', skin=[.44, .26, .68], belly=[.86, .66, .92], mark=[.26, .14, .46], eyes=[1, .9, .3], brows=5); storm(b); b.s.paints['skin'] = dict(kind='skin', color=np.array([.46, .27, .72])); b.s.paints['belly'] = dict(kind='skin', color=np.array([.92, .72, .94])); b.paint('sea', 'gem', C(.30, .72, .96)); b.paint('foam', 'plain', C(.94, 1, 1), brush=.1); b.s.flies = True
    b.j('Hips', 'Bob', (0, 1.36, 0)); b.j('Head', 'Hips', (0, 1.56, 0)); b.s.loft([((0, 1.20, 0), .36, .36), ((0, 1.36, 0), .50, .48), ((0, 1.56, 0), .52, .50), ((0, 1.80, .02), .58, .56), ((0, 2.10, .10), .68, .66), ((0, 2.44, .22), .66, .66), ((0, 2.74, .36), .46, .48), ((0, 2.88, .44), .18, .20)], 'skin', n=14, bone=across([('Hips', -9), ('Head', 1.50)], 1, .3))
    c = np.array([0, 1.86, -.40]); b.j('Eye', 'Head', c); b.s.blob(c, (.34, .34, .30), 'foam', n=16, k=8, bone='Eye', detail=2.4)

    def look(t, names):                 # one great eye, a whirlpool in it
        m = t.mat == names.index('foam'); d = t.P - c; n = d / (np.linalg.norm(d, axis=1)[:, None] + 1e-9); me = m & (np.linalg.norm(d, axis=1) < .5) & (n[:, 2] < 0); r = np.hypot(n[:, 0], n[:, 1]); a = np.arctan2(n[:, 1], n[:, 0]); sw = np.sin(a * 3 + r * 17) > 0
        for lo, hi, col in ((.0, .80, C(.10, .30, .62)), (.0, .74, C(.34, .84, 1)), (.0, .20, C(.03, .04, .12))):
            q = me & (r >= lo) & (r < hi); t.rgb[q] = col
        q = me & (r < .74) & (r > .20) & sw; t.rgb[q] = C(.12, .46, .86); q = me & (r < .26) & (r > .18); t.rgb[q] = C(1, .92, .4); q = me & (np.hypot(n[:, 0] - .26, n[:, 1] - .30) < .13); t.rgb[q] = C(1, 1, 1)
    b.s.decal(look)
    for y, q in ((2.10, 1), (1.62, -1)):       # its lids
        n = b.j('Lid' + ('U' if q > 0 else 'D'), 'Head', c); b.s.blob(c + [0, .02 * q, .02], (.375, .36, .33), 'skin', n=14, k=6, shape=lambda p, q=q: np.array([p[0], max(p[1], .15) if q > 0 else min(p[1], -.20), p[2]]), bone=n)
    b.mark('eye', 'Head', c); b.mark('mouth', 'Head', c + [0, 0, -.35])
    for i in range(6):                  # spots over its crown
        a = i * 1.05 + .5; y = 2.66 - .14 * (i % 3); r = float(np.interp(y, [2.10, 2.44, 2.74, 2.88], [.67, .66, .47, .19])); b.s.blob((math.sin(a) * r, y, float(np.interp(y, [2.10, 2.44, 2.74, 2.88], [.10, .22, .36, .44])) + math.cos(a) * r), .075 + .02 * (i % 2), 'belly', n=8, k=4, bone='Head')
    for i in range(8):                  # eight arms curling out from under it
        a = (i + .5) * math.tau / 8; d = np.array([math.sin(a), 0, math.cos(a)]); n = 'Arm' + 'ABCDEFGH'[i]; up = .10 * (i % 2); P = [np.array([0, 1.30, 0]) + d * .30, np.array([0, .96, 0]) + d * .72, np.array([0, .66 + up, 0]) + d * 1.10, np.array([0, .84 + up * 2, 0]) + d * 1.46, np.array([0, 1.18 + up * 2, 0]) + d * 1.36]; b.tail(P, [.19, .15, .11, .07, .015], 'skin', joints=3, n=7, steps=9, name=n, loose=None)
        for q in range(4):
            u = .26 + .17 * q; p = curve([(j / 4, v) for j, v in enumerate(P)], u); b.s.blob(p + [0, -.95 * float(np.interp(u * 4, range(5), [.19, .15, .11, .07, .015])), 0], (.055 - .008 * q), 'belly', n=6, k=3, bone=n + ('' if u < .34 else '2' if u < .67 else '3'))
    b.j('Pool', 'Bob', (0, .10, 0)); b.s.ringtube((0, .12, 0), 1.10, .10, 'sea', n=22, k=4, rot=(90, 0, 0), bone='Pool'); b.s.ringtube((0, .16, 0), .72, .09, 'foam', n=18, k=4, rot=(90, 0, 0), bone='Pool'); b.s.blob((0, .08, 0), (1.05, .07, 1.05), 'sea', n=18, k=3, bone='Pool')
    b.shed('swirls', 'Pool', (0, .25, 0), 'arrive show idle attack strike leave', r=.7, k=1.6, rate=8, colour=((.4, .8, 1), (.9, 1, 1))); b.shed('splash', 'Pool', (0, .2, 0), 'arrive show idle attack strike leave', r=1.0, k=1.1, rate=8); b.shed('bolts', 'Head', (0, 2.2, .1), 'arrive show idle attack strike leave', r=.9, k=1.2, rate=9); b.shed('bubbles', 'Hips', (0, 1.2, 0), 'arrive show idle strike leave', r=.8, k=1., rate=12); b.shed('glow', 'Eye', c, 'show', (.52, .82), r=.03, k=1.6, rate=12, colour=((.4, .8, 1), (.9, 1, 1))); b.shed('glow', 'Eye', c, 'attack', (.2, .9), r=.03, k=1.8, rate=12, colour=((.4, .8, 1), (.9, 1, 1))); return b


@shot(135)
def _(s):
    storm(s); s.paint('sea', 'gem', C(.30, .72, .96)); s.paint('foam', 'plain', C(.94, 1, 1), brush=.1); s.blob((0, 0, 0), .20, 'sea', n=10, k=6)
    for k in range(3):
        s.tube([(math.sin(t * 6.3 + k * 2.09) * (.24 - .16 * t), math.cos(t * 6.3 + k * 2.09) * (.24 - .16 * t), -.05 + .75 * t) for t in np.linspace(0, 1, 9)], [.02, .05, .055, .05, .045, .04, .03, .02, .004], 'foam' if k else 'sea', n=5)


@moves(135)
def _(m):
    ARMS = ['Arm' + q for q in 'ABCDEFGH']

    def curl(c, n, amp=1.0, env=None):
        for i, j in enumerate(ARMS):
            a = (i + .5) / 8 * math.tau; f = (-math.cos(a), math.sin(a) * -1)     # (out from the middle, in the game's frame)
            for q, (jn, k) in enumerate(((j, .7), (j + '2', 1.0), (j + '3', 1.4))):
                c.w(jn, env, rx=(9 * amp * k * f[0], n, i / 8 - .12 * q), rz=(9 * amp * k * f[1], n, i / 8 - .12 * q))

    def out(c, ks, k2=.8):              # every arm lifted outwards
        for i, j in enumerate(ARMS):
            a = (i + .5) / 8 * math.tau; f = (-math.cos(a), math.sin(a) * -1); [c.k(jn, rx=[(t, v * k * f[0]) for t, v in ks], rz=[(t, v * k * f[1]) for t, v in ks]) for jn, k in ((j, 1.), (j + '2', k2))]
    lids = lambda c, ks: (c.k('LidU', rx=[(t, v) for t, v in ks]), c.k('LidD', rx=[(t, -v * .7) for t, v in ks])); spin = lambda c, n: c.k('Pool', ry=[(0, 0), (1, 360 * n)])
    a = m.arrive; a.k('Bob', y=[(0, -3.4), (.10, -3.2), (.50, .55), (.70, .0), (.86, .12), (1, .08)], ry=[(0, -540), (.6, 0), (1, 0)]); a.k('Pool', y=[(0, 3.4), (.10, 3.2), (.50, -.55), (.70, 0), (.86, -.12), (1, -.08)], s=[(0, .1), (.2, 1)]); curl(a, 3, 1.4); out(a, [(.20, 40), (.55, -40), (.8, 0)]); lids(a, [(0, 62), (.70, 62), (.84, -14), (1, 0)]); spin(a, 2)
    s = m.show; s.w('Bob', y=(.07, 3, 0, .08)); curl(s, 4); spin(s, 5); lids(s, [(0, 0), (.06, 40), (.09, 0), (.28, 26), (.44, 44), (.52, 60), (.57, -34), (.84, -30), (.92, 0), (.95, 40), (.98, 0)]); s.k('Eye', ry=[(0, 0), (.12, 26), (.18, 26), (.24, -26), (.32, -26), (.40, 0)], rx=[(.40, 0), (.56, 0)] if False else [(0, 0), (1, 0)], s=[(.52, 1), (.58, 1.16), (.84, 1.12), (.92, 1)]); s.k('Head', rx=[(.40, 0), (.52, 20), (.58, -14), (.84, -10), (.93, 0)], s=[(.40, 1), (.52, .92), (.58, 1.10), (.84, 1.06), (.93, 1)]); out(s, [(.38, 0), (.52, 34), (.60, -72), (.84, -64), (.95, 0)]); m.cries.append(.60); s.k('Bob', y=[(.50, 0), (.60, .40), (.84, .34), (.95, 0)]); s.k('Pool', y=[(.50, 0), (.60, -.40), (.84, -.34), (.95, 0)])
    i = m.idle; i.w('Bob', y=(.08, 1, 0, .08)); curl(i, 1); spin(i, 1); lids(i, [(0, 0), (.40, 0), (.44, 46), (.48, 0), (1, 0)]); i.w('Eye', ry=(12, 1))
    t = m.attack; curl(t, 3, 1.2); spin(t, 5); out(t, [(0, 0), (.36, -84), (.46, -88), (.54, 26), (.74, 10), (1, 0)]); lids(t, [(0, 0), (.36, 34), (.46, 40), (.52, -34), (.86, -26), (1, 0)]); t.k('Head', rx=[(0, 0), (.42, -18), (.53, 16), (.84, 10), (1, 0)], s=[(0, 1), (.42, 1.12), (.53, .95), (.8, 1)]); t.k('Eye', s=[(.40, 1), (.52, 1.2), (.86, 1.12), (1, 1)]); t.k('Bob', y=[(0, .08), (.42, .5), (.54, 0), (1, .08)]); t.k('Pool', y=[(0, -.08), (.42, -.5), (.54, 0), (1, -.08)])
    k = m.strike; curl(k, 2, 1.2); spin(k, 2); lids(k, [(0, 0), (.3, 30), (.7, 30), (1, 0)]); k.k('Head', rx=[(0, 0), (.25, 12), (.5, -8), (.75, 8), (1, 0)])
    l = m.leave; curl(l, 2, 1.3); spin(l, 5); lids(l, [(0, 0), (.10, 0), (.14, 62), (.24, 62), (.28, 0), (.50, 0), (.60, 62), (1, 62)]); l.k('Bob', y=[(0, .08), (.40, .30), (1, -3.6)], ry=[(.36, 0), (1, 900)]); l.k('Pool', y=[(0, -.08), (.40, -.30), (1, 3.6)], s=[(.7, 1), (1, .05)]); out(l, [(.36, 0), (.6, -70), (1, -96)])


# ------------------------------------------------------------------ 232: Skybreaker Roc
@star(232, 'Skybreaker Roc', tall=3.6, does='passing', voice='Beast', pitch=.6, see=.95)
def roc(b):
    b.coat('Eagle', skin=[.26, .23, .52], belly=[.62, .56, .88], mark=[.12, .10, .26], hair=[.9, .9, 1], eyes=[1, .95, .35], brows=24); storm(b); b.paint('quillA', 'leaf', C(.34, .30, .66), color2=C(.12, .10, .30), veins=False); b.paint('quillB', 'leaf', C(.98, .84, .36), color2=C(.80, .46, .20), veins=False); b.paint('covert', 'leaf', C(.56, .50, .86), color2=C(.30, .26, .56), veins=False); b.paint('mask', 'metal', BRASS)
    b.trunk([(.74, 1.30, .08, .08, .08), (.56, 1.32, .24, .21, .22), (.18, 1.38, .40, .35, .38), (-.18, 1.48, .46, .40, .44), (-.48, 1.62, .36, .33, .35), (-.64, 1.74, .22, .21, .21)], 'skin', (0, 1.36, .34), (0, 1.50, -.18), n=14); b.neck([(0, 1.66, -.42), (0, 1.88, -.62), (0, 2.02, -.80)], [.33, .27, .22], 'skin'); put = b.head((0, 2.04, -.80), (6, 0, 0), 1.55)
    b.s.slab([(-.16, .02), (.16, .02), (.20, .14), (.08, .26), (0, .44), (-.08, .26), (-.20, .14)], .04, 'mask', c=put((0, .30, -.27)), rot=(-20, 0, 0), bulge=.03, bone='Head'); b.s.gem(put((0, .46, -.31)), .05, .13, 'volt', n=6, bone='Head')
    for side, x in SIDES:
        b.feathered(side, (.30, 1.68, -.24), 2.25, 1.0, ('skin', ['quillA', 'quillA', 'quillB'], 'covert'), rows=(12, 10), arm=.115); b.leg('', side, [(.24, 1.24, .08), (.26, .86, -.10), (.26, .46, .06), (.26, .20, .02)], [.19, .15, .075, .066], 'skin', foot='talon', r=.105, pad='mask', parent='Hips', haunch=((.24, 1.10, .04), (.18, .26, .20)))
        for i in range(3):              # storm cloud heaped on its shoulders
            b.s.blob((x * (.34 + .16 * i), 1.86 + .04 * (i % 2), -.20 + .06 * i), (.20 - .03 * i, .15, .18), 'cloudB' if i % 2 else 'cloud', n=8, k=4, bone='Chest' if i < 1 else 'Wing' + side)
        b.shed('bolts', 'Wing3' + side, (x * 2.0, 1.7, 0), 'arrive show idle attack strike leave', r=.4, k=1.1, rate=12); b.shed('smoke', 'Wing2' + side, (x * 1.2, 1.7, .1), 'arrive show idle attack strike leave', r=.6, k=1.6, rate=8, colour=((.36, .34, .54), (.62, .60, .80)))
    P = b.tail([(0, 1.30, .66), (0, 1.26, 1.0)], [.12, .09], 'skin', joints=1, steps=3)
    for i in range(7):
        a = (i - 3) / 3; b.s.slab([(-.08, 0), (.08, 0), (.12, .60), (0, .92 - .14 * abs(a)), (-.12, .60)], .022, 'quillB' if i % 2 else 'quillA', c=(a * .08, 1.26, .92), rot=euler(90, 0, 0) @ euler(0, 0, -a * 28) @ euler(-8 * abs(a), 0, 0), bulge=.008, bone='Tail')
    n = put((0, .16, -.42)); b.shed('bolts', 'Head', n, 'show', (.54, .80), way=(0, 0, -1), cone=22, r=.15, k=1.7, rate=60, speed=(2., 5.)); b.shed('bolts', 'Chest', (0, 1.5, 0), 'attack strike', r=1.4, k=1.8, rate=46); b.shed('feathers', 'Hips', (0, 1.4, .3), 'show attack strike', r=1.0, k=1., rate=6, colour=((.4, .36, .7), (1, .86, .4))); return b


@moves(232)
def _(m):
    a = m.arrive; a.k('Bob', y=[(0, 7.5), (.40, 2.8), (.62, .25), (.74, -.10), (.86, .05), (1, 0)], z=[(0, -7), (.40, -3.4), (.64, 0)], rx=[(0, 34), (.36, 24), (.54, -34), (.72, 4), (.86, 0)]); flap(a.during(.10, .74), 3, amp=46, mid=12, bob=0); a.both('Wing*', ry=[(0, 30), (.30, 26), (.46, 0), (.72, 0), (.94, 58), (1, 58)], rz=[(.70, 0), (.90, -6), (1, -6)]); a.both('Wing2*', ry=[(.70, 0), (.94, 44), (1, 44)]); a.both('Leg*', rx=[(0, 60), (.44, 60), (.58, -30), (.70, 0)]); a.air([(0, 1), (.58, 1), (.68, 0)]); a.k('Hips', sy=[(.62, 1), (.70, .88), (.80, 1.03), (.9, 1)])
    s = m.show; s.both('Wing*', ry=[(0, 58), (.10, 58), (.20, 0), (.90, 0), (1, 58)], rz=[(0, -6), (.10, -6), (.20, 14), (.28, 4), (.40, 8), (.52, 0), (.58, 50), (.82, 44), (.92, 0), (1, -6)]); s.both('Wing2*', ry=[(0, 44), (.10, 44), (.20, 0), (.90, 0), (1, 44)], rz=[(.50, 0), (.58, 16), (.82, 12), (.92, 0)]); flap(s.during(.24, .50), 3, amp=30, mid=0, env=[(0, 0), (.15, 1), (.85, 1), (1, 0)], bob=.05); s.k('Neck', ry=[(0, 0), (.05, 30), (.10, 30), (.15, -30), (.20, 0)]); s.k('Bob', y=[(.24, 0), (.36, .55), (.48, .1), (.54, -.12), (.62, 0)]); s.air([(.24, 0), (.29, 1), (.44, 1), (.50, 0)]); roar(s, .67, .26, up=26, jaw=30); stomp(s, 'R', .58, .34, (0, 0, .1)); flap(s.during(.58, .84), 5, amp=6, mid=0, env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], bob=0)
    i = m.idle; i.both('Wing*', ry=[(0, 58), (.5, 52), (1, 58)], rz=-6); i.both('Wing2*', ry=44); breathe(i, 2, 1.6); i.k('Neck', ry=[(0, 0), (.16, 24), (.40, 24), (.48, -24), (.76, -24), (.86, 0)])
    t = m.attack; t.both('Wing*', ry=[(0, 58), (.12, 0), (.50, 0), (.60, 40), (.92, 34), (1, 6)], rz=[(0, -6), (.12, 44), (.18, 44), (.22, 0)]); t.both('Wing2*', ry=[(0, 44), (.12, 0), (.5, 0), (.6, 28), (1, 6)]); flap(t.during(.14, .54), 3, amp=50, mid=8, bob=0); t.k('Bob', y=[(0, 0), (.12, -.2), (.44, 3.0), (.54, 2.8), (.88, .45), (1, .4)], rx=[(0, 0), (.12, 10), (.30, -36), (.56, 26), (.88, 26), (1, 8)]); t.air([(.12, 0), (.18, 1)]); t.both('Leg*', rx=[(.14, 0), (.34, 60), (.80, 60), (.94, -46), (1, -50)]); t.k('Jaw', rx=[(.5, 0), (.6, 28), (1, 26)]); t.k('Neck', rx=[(.5, 0), (.62, 18), (1, 10)])
    k = m.strike; k.k('Bob', y=[(0, .4), (.5, 1.9), (1, .9)], rx=[(0, 8), (.4, -24), (1, 0)]); flap(k, 3, amp=48, mid=12, bob=0); k.both('Leg*', rx=[(0, -50), (.4, 40), (1, 40)]); k.air(1)
    l = m.leave; l.k('Bob', y=[(0, .9), (.26, .7), (1, 9)], z=[(.3, 0), (1, 6)], rx=[(0, 0), (.30, 6), (.46, -30), (1, -52)], ry=[(.3, 0), (1, 60)]); flap(l, 4, amp=50, mid=10, bob=0); roar(l, .20, .15, up=20, jaw=30); l.both('Leg*', rx=50); l.air(1)
