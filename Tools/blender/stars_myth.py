"""Myth's creatures."""
from performance import *          # noqa: F401,F403  (the moves)
from spellkit import *             # noqa: F401,F403  (the workshop)

GOLD, SUN, WINE, STONE = C(.95, .74, .28), C(1, .90, .48), C(.52, .18, .40), C(.66, .60, .52)


def myth(b):
    b.paint('gold', 'metal', GOLD); b.paint('rock', 'stone', STONE, crack=4.); b.paint('rockB', 'stone', C(.48, .43, .40), crack=4.); b.paint('sunny', 'glow', C(1, .84, .36), hot=C(1, 1, .86), cool=C(.96, .48, .14)); b.paint('dark', 'plain', C(.10, .07, .10)); b.paint('iron', 'metal', C(.46, .46, .54)); b.paint('jade', 'gem', C(.36, .88, .70))


# ------------------------------------------------------------------ 160: Mirage Dart
@star(160, 'Mirage Dart', tall=2.2, does='stay', voice='Biped', pitch=1.5, see=.95)
def jester(b):
    def cap(a):                         # a jester's cap, a bell on each of its horns
        s = a.s; myth(s); s.paint('motley', 'cloth', C(.86, .20, .30)); s.paint('motleyB', 'cloth', C(.98, .82, .34)); k = a.skull; h = a.hs
        s.blob(k + vec(0, .40, .02) * h, (.215 * h, .13 * h, .22 * h), 'motley', n=10, k=4, bone='Head')
        for i, (x, z) in enumerate(((-.30, -.02), (.30, -.02), (0, .26))):
            P = bend([k + vec(x * .4, .42, .02 + z * .4) * h, k + vec(x * .9, .60, .02 + z * .9) * h, k + vec(x * 1.4, .50, .02 + z * 1.4) * h, k + vec(x * 1.5, .32, .02 + z * 1.5) * h], 6); s.tube(P, [.12 * h, .11 * h, .095 * h, .075 * h, .055 * h, .035 * h, .02 * h], 'motley' if i == 1 else 'motleyB', n=7, bone='Head'); s.blob(P[-1] + [0, -.03, 0], .045 * h, 'gold', n=7, k=4, bone='Head')
    b = figure('Spell_160', species='Weasel', build='Slim', skin=[.78, .56, .34], belly=[1, .92, .76], mark=[.46, .30, .18], hair=[.6, .4, .24], outfit='Tunic', main=[.88, .22, .32], second=[.30, .20, .46], trim=[1, .84, .36], hat='None', scarf=True, extra=[.98, .82, .34], right='None', left='None', gem=[.4, .9, .7], eyes=[.4, .9, .7], brows=10, more=cap)
    s = b.s; mid = b.at('Chest') + [0, .34, -.46]
    for i in range(3):                  # three darts, and there are never only three
        n = 'Dart%d' % i; b.j(n, 'Chest', mid); dart(s, mid, n); b.shed('sparkle', n, mid, 'show idle', r=.03, k=.7, rate=9)
    b.shed('suits', 'Hips', b.at('Hips') + [0, .3, 0], 'show attack', (.44, .9), r=.7, k=1., rate=22); b.shed('confetti', 'Hips', b.at('Hips') + [0, .3, 0], 'arrive leave', r=.4, k=1., rate=46); b.shed('sparkle', 'Chest', mid, 'attack', (.46, .6), r=.2, k=1.3, rate=120); return b


def dart(s, c, bone=None, k=1.0):
    kw = dict(bone=bone) if bone else {}; c = np.array(c, float); s.tube([c + [0, 0, .20 * k], c + [0, 0, -.14 * k]], .016 * k, 'gold', n=6, **kw); s.spike(c + [0, 0, -.12 * k], c + [0, 0, -.36 * k], .042 * k, 'jade', n=5, steps=1, **kw)
    for q in range(3):
        s.slab([(0, 0), (.09 * k, .05 * k), (.09 * k, .17 * k), (0, .13 * k)], .008 * k, 'motley' if 'motley' in s.paints else 'gold', c=c + [0, 0, .10 * k], rot=euler(0, 0, 120 * q) @ euler(90, 0, 0), **kw)


@shot(160)
def _(s):
    myth(s); s.paint('motley', 'cloth', C(.86, .20, .30)); dart(s, (0, 0, 0), None, 1.9)


@moves(160)
def _(m):
    def ring(c, turns, ks=None, r=(.36, .40)):
        for i in range(3):
            c.w('Dart%d' % i, ks, x=(r[0], turns, i / 3), y=(r[1], turns, i / 3 + .25, .10))
    a = enter(m, 'whirl', spin=540); ring(a, 2, [(0, 0), (.6, 0), (.9, 1), (1, 1)]); a.k('ArmR', rx=[(.6, 0), (.76, -160), (1, 0)], rz=[(.6, 0), (.76, 40), (1, 0)])
    s = m.show; ring(s, 6, [(0, 1), (.40, 1), (.46, 0), (.90, 0), (1, 1)]); s.wboth('Arm*', env=[(0, 1), (.40, 1), (.46, 0)], odd=True, rx=(18, 6, 0, -62), rz=(8, 6, .2, 6)); s.both('Fore*', rx=[(0, -30), (.40, -30), (.48, 0), (.92, 0), (1, -30)])
    s.k('Bob', ry=[(.42, 0), (.52, 720), (1, 720)], x=[(.44, 0), (.50, 0), (.505, 1.1), (.60, 1.1), (.605, -1.1), (.70, -1.1), (.705, 0), (1, 0)], s=[(.47, 1), (.50, .04), (.505, .04), (.535, 1.05), (.57, 1), (.60, .04), (.605, .04), (.635, 1.05), (.67, 1), (.70, .04), (.705, .04), (.735, 1.08), (.78, 1)]); m.cries.append(.56); [s.k('Dart%d' % i, x=[(.74, 0), (.80, .52 * (i - 1)), (.90, .52 * (i - 1)), (1, 0)], y=[(.74, 0), (.80, .56 - .20 * abs(i - 1)), (.90, .56 - .20 * abs(i - 1)), (1, 0)], rz=[(.74, 0), (.90, 720), (1, 720)]) for i in range(3)]; s.both('Arm*', rx=[(.72, 0), (.78, -60), (.90, -60), (1, 0)], rz=[(.72, 0), (.78, 66), (.90, 66), (1, 0)]); s.k('Head', rz=[(.52, 0), (.55, 18), (.62, -18), (.72, 0), (.80, 14), (.92, 0)]); s.k('Jaw', rx=[(.74, 0), (.79, 22), (.90, 20), (.96, 0)])
    i = m.idle; ring(i, 2); i.wboth('Arm*', odd=True, rx=(18, 2, 0, -62), rz=(8, 2, .2, 6)); i.both('Fore*', rx=-30); i.w('Head', rz=(8, 1)); i.w('Hips', rz=(3, 2))
    t = m.attack; ring(t, 1, [(0, 1), (.22, 1), (.36, 0), (1, 0)]); hurl(t, 'R', .5, .32, 44); [t.k('Dart%d' % q, s=[(.49, 1), (.51, .02), (.90, .02), (1, 1)], z=[(.34, 0), (.46, -.34), (.5, .2), (.9, 0)]) for q in range(3)]; t.foot('L', [(.30, (0, 0, 0)), (.38, (0, .34, .2)), (.48, (0, 0, .34)), (.8, (0, 0, .34)), (.95, (0, 0, 0))]); t.k('Hips', ry=[(.2, 0), (.42, 30), (.54, -26), (.9, 0)])
    k = m.strike; ring(k, 1, [(0, 0), (.6, .5), (1, 1)]); twirl(k, .05, .45, 1, .3); k.air([(.05, 0), (.12, 1), (.38, 1), (.45, 0)]); k.both('Arm*', rx=[(.45, 0), (.6, -120), (.8, -120), (1, 0)], rz=[(.45, 0), (.6, 20), (.8, 20), (1, 0)])
    l = m.leave; ring(l, 1, [(0, 1), (.2, 0), (1, 0)]); l.k('Chest', rx=[(.06, 0), (.20, 46), (.32, 44), (.44, 0)]); l.k('ArmR', rx=[(.06, 0), (.20, -50), (.32, -50), (.44, 0)], rz=[(.06, 0), (.20, 60), (.32, 60), (.44, 0)]); l.k('ArmL', rx=[(.06, 0), (.20, 50), (.32, 50), (.44, 0)]); l.foot('R', [(.06, (0, 0, 0)), (.18, (.05, 0, -.30)), (.32, (.05, 0, -.30)), (.44, (0, 0, 0))]); l.k('Bob', x=[(.46, 0), (.62, 0), (.625, 1.0), (1, 1.0)], s=[(.50, 1), (.62, .04), (.625, .04), (.70, 1), (.82, 1.05), (.97, .02)], ry=[(.46, 0), (.62, 540), (.82, 540), (1, 1080)])


# ------------------------------------------------------------------ 161: Mirage Lancer
@star(161, 'Mirage Lancer', tall=2.7, does='charge', voice='Construct', pitch=1.1, see=.86)
def lancer(b):
    b = figure('Spell_161', species='Hollow', build='Tall', skin=[.12, .08, .10], belly=[.14, .10, .12], outfit='Armor', main=[.92, .74, .36], trim=[1, .95, .70], second=[.98, .90, .62], right='LightSpear', left='Shield', cape=True, extra=[.70, .24, .50], hat='PlumedHelmet', hatColor=[.94, .76, .36], gem=[1, .95, .6], eyes=[1, .95, .6], glowEyes=True); myth(b.s); s = b.s
    t = b.held('R'); b.shed('sparkle', 'HandR', t, 'arrive show idle attack strike', r=.08, k=1., rate=18); b.shed('glow', 'HandR', t, 'show attack', r=.02, k=.7, rate=9); b.shed('swirls', 'Hips', b.at('Hips'), 'arrive leave', r=.5, k=1.4, rate=16, colour=((1, .86, .5), (1, 1, .85))); b.shed('dust', 'Hips', b.at('Hips') + [0, -.8, .2], 'attack', (.5, 1), r=.25, k=.8, rate=30, colour=((.85, .72, .48), (1, .92, .72))); b.shed('sparks', 'HandR', t, 'strike', (0, .3), r=.1, k=1.8, rate=260); b.shed('sparkle', 'Chest', b.at('Chest'), 'show attack', (.40, .7), r=.6, k=1.2, rate=60); return b


@moves(161)
def _(m):
    a = m.arrive                         # it shimmers in at three places before it settles on one
    a.k('Bob', x=[(0, -1.6), (.22, -1.6), (.225, 1.6), (.46, 1.6), (.465, 0), (1, 0)], s=[(0, .02), (.07, 1), (.15, 1), (.22, .02), (.225, .02), (.30, 1), (.39, 1), (.46, .02), (.465, .02), (.60, 1.06), (.70, 1)]); a.k('ArmR', rx=[(.5, -150), (.70, -150), (.84, 0)] if False else [(0, 0), (.50, 0), (.66, -40), (.80, 0)]); a.k('ArmL', rx=[(.5, 0), (.66, -70), (.84, 0)])
    s = m.show; s.k('ArmR', rx=[(0, 0), (.08, -100), (.36, -100), (.46, -160), (.62, -164), (.72, -56), (.94, -50), (1, -40)], rz=[(0, 0), (.08, 26), (.36, 26), (.46, 10), (.7, 0)]); s.grip('R', on=None, rx=[(0, 0), (.08, 0), (.62, 0), (.74, 84), (1, 84)], rz=[(.06, 0), (.10, 0), (.36, -1080), (.44, -1080), (1, -1080)]); s.k('ForeR', rx=[(0, 0), (.72, 0), (.80, -36), (1, -40)]); s.k('ArmL', rx=[(0, 0), (.38, 0), (.46, -60), (.62, -64), (.72, -80), (1, -76)], ry=[(.6, 0), (.74, -20), (1, -18)]); s.k('Chest', ry=[(0, 0), (.10, -16), (.36, 10), (.46, 0), (.72, -24), (1, -20)], rx=[(.40, 0), (.48, -10), (.62, -10), (.74, 12), (1, 10)]); s.foot('R', [(.62, (0, 0, 0)), (.68, (0, .2, -.2)), (.74, (.05, 0, -.44)), (1, (.05, 0, -.44))]); s.k('Hips', y=[(.62, 0), (.76, -.16), (1, -.14)]); s.k('Head', rx=[(.42, 0), (.50, -14), (.62, -14), (.72, 0)]); m.cries.append(.54); stomp(s, 'L', .86, .2, (0, 0, .10))
    i = m.idle; breathe(i, 2, 1.1); i.k('Hips', y=-.12); i.k('ArmR', rx=-40); i.k('ForeR', rx=-40); i.grip('R', on=None, rx=[(0, 84), (.5, 81), (1, 84)]); i.k('ArmL', rx=-76, ry=-18); i.k('Chest', ry=-20, rx=10); i.foot('R', [(0, (.05, 0, -.44))])
    t = m.attack; gait(t.during(.20, 1), 4, .74, .22, env=[(0, 0), (.15, 1), (.85, 1), (1, .2)], dip=.05); t.k('ArmR', rx=[(0, -40), (.40, -10), (.55, -40), (.88, -36), (1, -84)], z=[(.86, 0), (1, .18)]); t.k('ForeR', rx=[(0, -40), (.40, -74), (.88, -46), (1, 0)]); t.grip('R', on=None, rx=[(0, 84), (.40, 72), (.55, 90), (1, 90)]); t.k('ArmL', rx=-76, ry=-18); t.k('Chest', rx=[(0, 10), (.40, -4), (.56, 24), (.9, 26), (1, 12)], ry=[(0, -20), (.86, -26), (1, 28)]); t.k('Bob', x=[(.60, 0), (.64, 0), (.645, 1.3), (.76, 1.3), (.765, -1.0), (.88, -1.0), (.885, 0), (1, 0)], s=[(.60, 1), (.64, .05), (.645, .05), (.68, 1), (.725, 1), (.76, .05), (.765, .05), (.80, 1), (.845, 1), (.88, .05), (.885, .05), (.92, 1.04), (1, 1)])
    k = m.strike; k.k('ArmR', rx=[(0, -84), (.3, -90), (.7, -30), (1, 0)]); k.grip('R', on=None, rx=[(0, 90), (.35, 90), (.75, 0), (1, 0)]); k.k('Chest', ry=[(0, 28), (.6, 0)], rx=[(0, 12), (.6, 0)]); k.foot('L', [(0, (0, 0, .22)), (.6, (0, 0, .22)), (.9, (0, 0, 0))]); k.k('ArmL', rx=[(0, -20), (.6, 0)])
    l = m.leave; l.k('ArmR', rx=[(.04, 0), (.16, -90), (.32, -90), (.44, 0)], ry=[(.04, 0), (.16, -20), (.32, -20), (.44, 0)]); l.grip('R', on=None, rx=0); l.k('Chest', rx=[(.10, 0), (.20, 16), (.32, 16), (.42, 0)]); l.k('Bob', x=[(.46, 0), (.60, 0), (.605, 1.4), (.78, 1.4), (.785, -1.4), (1, -1.4)], s=[(.48, 1), (.60, .03), (.605, .03), (.66, .9), (.72, .9), (.78, .03), (.785, .03), (.84, .7), (.90, .7), (1, .02)])


# ------------------------------------------------------------------ 165: Chimera's Roar
@star(165, "Chimera's Roar", tall=3.1, does='stay', voice='Beast', pitch=.7, see=.9)
def chimera(b):
    b.coat('Lioness', skin=[.90, .62, .28], belly=[1, .88, .62], mark=[.56, .32, .14], hair=[.66, .24, .12], eyes=[1, .9, .4], brows=16); myth(b); b.paint('mane', 'hair', C(.66, .22, .14)); b.paint('scaleS', 'scales', C(.30, .62, .36)); b.paint('scaleB', 'scales', C(.86, .88, .50))
    b.quad(H=1.18, L=1.46, G=.36, neck=(.30, .40), nr=(1.0, .86, .70), k=1.42, legs=(.155, .115, .080, .074), foot='paw', r=.125, hump=.10, tuck=.84, tilt=(4, 0, 0))
    for q, (r0, r1, n, z) in enumerate(((.26, .56, 13, .02), (.22, .46, 11, .16))):       # a mane like a sunflower
        c = b.at('Head') + [0, .14, .04 + z]
        for i in range(n):
            a = i * math.tau / n + q * .2; b.s.spike(c + [math.sin(a) * r0, math.cos(a) * r0, 0], c + [math.sin(a) * r1, math.cos(a) * r1 * (1.05 if math.cos(a) < 0 else .9), .16], .115, 'mane', n=5, steps=2, bone='Head', curl=(0, 0, -.05))
    # a goat out of its shoulders
    g = np.array([.0, 1.62, .02]); b.neck([g + [.0, -.11, -.01], g + [.0, .30, .06], g + [.0, .56, -.06]], [.23, .15, .125], 'mark', names=('GNeck',), head='Goat', root='Chest'); b.other('Goat', tuple(g + [0, .58, -.06]), (6, 0, 0), .95, 'Goat', 'GJaw', skin=[.92, .90, .86], belly=[1, 1, 1], mark=[.60, .54, .50], horn=[.40, .30, .26], hair=[.9, .88, .84], eyes=[.4, 1, .7], brows=10)
    # a snake for a tail
    P = [(0, 1.24, .82), (.12, 1.34, 1.20), (-.10, 1.66, 1.42), (.02, 2.06, 1.30), (0, 2.18, 1.00)]; b.neck(P, [.10, .115, .11, .095, .085], 'scaleS', names=('Snake', 'Snake2', 'Snake3'), head='Asp', root='Hips', steps=11, n=8); b.other('Lizard', (0, 2.16, 1.02), (10, 0, 0), .62, 'Asp', 'AJaw', tag='3', reptile=0, skin=[.32, .66, .38], belly=[.88, .90, .52], mark=[.14, .34, .22], eyes=[1, .85, .3], brows=12)
    n = b.put((0, .14, -.40)); b.shed('dust', 'Head', n, 'show', (.52, .80), way=(0, 0, -1), cone=20, r=.1, k=1.6, rate=60, speed=(3., 6.), colour=((1, .82, .40), (1, .96, .75))); b.shed('flames', 'Head', n, 'attack', (.49, .90), way=(0, 0, -1), cone=18, r=.12, k=1.6, rate=90, speed=(4., 8.)); b.shed('bolts', 'Goat', g + [0, .7, -.4], 'show attack', (.48, .88), way=(0, 0, -1), cone=18, r=.08, k=1.1, rate=40, speed=(1., 4.)); b.shed('drips', 'Asp', (0, 2.1, .74), 'show attack', (.44, .90), way=(0, -.3, -1), cone=16, r=.04, k=1.2, rate=46, speed=(2., 5.), colour=((.4, 1, .3), (.8, 1, .4))); b.shed('dust', 'Hips', (0, .06, -.5), 'show', (.24, .4), r=.6, k=1.3, rate=70); return b


@shot(165)
def _(s):
    myth(s)
    for k in range(3):                  # a roar you can see: three arcs of it
        s.ringtube((0, 0, .24 * k), .34 + .10 * k, .060 - .010 * k, 'sunny', n=16, k=4, arc=360, sy=.8)
    s.blob((0, 0, -.12), (.16, .14, .18), 'sunny', n=8, k=4)


@moves(165)
def _(m):
    snake = lambda c, n, amp=1.0, env=None: [c.w(j, env, ry=(16 * amp, n, .13 * i), rx=(7 * amp, n, .3 + .13 * i)) for i, j in enumerate(('Snake', 'Snake2', 'Snake3'))]
    a = enter(m, 'leap'); snake(a, 2); a.k('GNeck', rx=[(.5, 0), (.66, 26), (.84, -10), (1, 0)]); a.k('Head', rx=[(.6, 0), (.70, 18), (.86, -8), (1, 0)])
    s = m.show; snake(s, 4); s.k('Head', ry=[(0, 0), (.08, -26), (.18, -26), (.24, 0)]); s.k('Goat', ry=[(0, 0), (.10, 34), (.16, 34), (.24, 0)]); s.k('GJaw', rx=[(.10, 0), (.13, 24), (.17, 20), (.22, 0)]); s.k('Jaw', rx=[(.02, 0), (.06, 14), (.10, 0)]); s.k('Asp', ry=[(.18, 0), (.24, 40), (.30, -40), (.38, 0)]); s.k('AJaw', rx=[(.22, 0), (.26, 34), (.32, 30), (.38, 0)]); stomp(s, 'FL', .32, .42, (0, 0, .08)); stomp(s, 'FR', .41, .42, (0, 0, .08))      # they bicker; then all three at once
    roar(s, .67, .26, up=24, jaw=40); s.k('GNeck', rx=[(.46, 0), (.54, 20), (.60, -24), (.80, -20), (.92, 0)]); s.k('GJaw', rx=[(.54, 0), (.60, 32), (.79, 28), (.85, 0)]); s.k('Snake', rx=[(.46, 0), (.60, 26), (.80, 22), (.92, 0)]); s.k('AJaw', rx=[(.52, 0), (.60, 44), (.79, 40), (.85, 0)]); s.k('Hips', rx=[(.46, 0), (.60, -9), (.80, -8), (.92, 0)])
    i = m.idle; breathe(i, 2, 1.5); snake(i, 1); i.w('GNeck', ry=(10, 1, .3)); i.k('GJaw', rx=[(0, 0), (.25, 9), (.30, 0), (.35, 9), (.40, 0), (1, 0)]); i.k('AJaw', rx=[(.6, 0), (.66, 24), (.76, 0)])
    t = m.attack; snake(t, 2); spit(t, .5, .34, .40, jaw=42, back=18); t.k('Hips', rx=[(.1, 0), (.42, -10), (.53, 7), (.90, 5), (1, 0)], z=[(.1, 0), (.42, -.16), (.53, .12), (.9, .08), (1, 0)]); t.k('GNeck', rx=[(.1, 0), (.42, -20), (.53, 26), (.9, 22), (1, 0)]); t.k('GJaw', rx=[(.46, 0), (.52, 34), (.9, 30), (.97, 0)]); t.k('Snake3', rx=[(.1, 0), (.42, -26), (.53, 30), (.9, 26), (1, 0)]); t.k('AJaw', rx=[(.46, 0), (.52, 46), (.9, 42), (.97, 0)])
    k = m.strike; snake(k, 2); shakeoff(k, .1, .7, 14, 4); k.k('Goat', rz=[(.2, 0), (.4, 16), (.7, 0)])
    l = m.leave; snake(l, 2); roar(l, .20, .16, up=20, jaw=36); l.k('GJaw', rx=[(.12, 0), (.18, 30), (.28, 26), (.34, 0)]); l.k('AJaw', rx=[(.12, 0), (.18, 40), (.28, 36), (.34, 0)]); away(m, 'leap', .42)


# ------------------------------------------------------------------ 166: Stone Basilisk
@star(166, 'Stone Basilisk', tall=2.7, does='stay', voice='Deep', pitch=.7, see=.95)
def basilisk(b):
    b.coat('Lizard', reptile=3, skin=[.44, .52, .36], belly=[.82, .78, .58], mark=[.24, .30, .22], eyes=[1, .86, .3], brows=20); myth(b)
    b.quad(H=.86, L=1.90, G=.40, neck=(.50, .34), nr=(.92, .78, .70), k=1.75, legs=(.17, .135, .095, .088), foot='paw', r=.135, hump=.08, tuck=.9, stance=1.45, digi=.5, necks=2)
    for i in range(9):                  # it's turning to stone itself: slabs down its back, and a crown
        z = -.80 + .22 * i; r = (.20, .27, .31, .33, .32, .29, .25, .20, .15)[i]; jn = 'Chest' if i < 4 else 'Hips'; b.s.box((0, 1.24 - .012 * i * i, z), (r * 1.9, .13, .21), 'rock' if i % 2 else 'rockB', rot=(-8, 0, 0), bevel=.03, taper=(.82, .9), bone=jn); b.s.spike((0, 1.28 - .012 * i * i, z), (0, 1.60 - .02 * i * i * .8, z + .14), .10, 'rock', n=5, steps=1, flat=(.5, 1), bone=jn)
    for i in range(7):
        a = math.radians(-78 + 26 * i); p = b.put((math.sin(a) * .185, .345 + .08 * math.cos(a), .06)); b.s.spike(p, p + [math.sin(a) * .26, .16 + .24 * math.cos(a), .10], .070, 'rockB' if i % 2 else 'gold', n=5, steps=1, bone='Head')
    P = b.tail([(0, .86, 1.10), (.20, .66, 1.60), (.10, .40, 2.06), (-.30, .26, 2.36), (-.66, .32, 2.30)], [.24, .19, .13, .085, .02], 'skin', joints=4, n=9, steps=12, loose=(.09, .2, .002)); [b.s.box(p + [0, .16 - .012 * i, 0], (.17 - .012 * i, .08, .13), 'rock', bevel=.02, bone='Tail' + ('' if i < 3 else str(min(4, 1 + i // 3)))) for i, p in enumerate(P[1:-2:2])]
    e = b.put((0, .30, -.36)); b.mark('mouth', 'Head', e); b.shed('glow', 'Head', e, 'show', (.50, .84), r=.02, k=1.5, rate=14, colour=((1, .8, .3), (1, 1, .7))); b.shed('glow', 'Head', e, 'attack', (.30, .92), r=.02, k=1.8, rate=16, colour=((1, .8, .3), (1, 1, .7))); b.shed('sparkle', 'Head', e, 'show attack', (.5, .9), r=.25, k=1.2, rate=40); b.shed('dust', 'Hips', (0, .8, 0), 'arrive show idle', r=.7, k=.8, rate=6, colour=((.66, .60, .50), (.85, .80, .68))); b.shed('crumb' if False else 'ice', 'Chest', (0, 1.3, -.3), 'show attack', (.5, .7), r=.5, k=1.1, rate=60, colour=((.60, .55, .48), (.80, .75, .66))); return b


@moves(166)
def _(m):
    a = enter(m, 'rise', high=1.6); a.k('Neck', rx=[(0, 50), (.6, 40), (.84, -14), (1, 0)]); a.k('Head', ry=[(.7, 0), (.82, 30), (.92, -24), (1, 0)])
    s = m.show; gait(s.during(0, .26), 2, .34, .16, 'walk', env=[(0, 0), (.2, 1), (.8, 1), (1, 0)], dip=.02, sway=6); s.k('Neck', ry=[(0, 0), (.08, 30), (.18, -30), (.28, 0)], rx=[(.28, 0), (.40, 30), (.48, 34), (.56, -18), (.84, -14), (.95, 0)]); s.k('Neck2', ry=[(0, 0), (.08, 20), (.18, -20), (.28, 0)], rx=[(.28, 0), (.40, 20), (.56, -10), (.84, -8), (.95, 0)]); s.k('Jaw', rx=[(.10, 0), (.13, 16), (.16, 0), (.20, 14), (.23, 0)]); roar(s, .68, .26, up=6, jaw=34, chest=6); s.w('Tail', ry=(22, 3)); stomp(s, 'FL', .56, .30, (0, 0, .08)); s.k('Head', s=[(.52, 1), (.58, 1.10), (.84, 1.08), (.94, 1)])
    i = m.idle; breathe(i, 2, 1.4); i.w('Neck', ry=(14, 1)); i.w('Head', rz=(6, 1, .25)); i.w('Tail', ry=(18, 1)); i.k('Jaw', rx=[(.4, 0), (.45, 12), (.52, 0)])
    t = m.attack; t.k('Neck', rx=[(0, 0), (.38, -24), (.46, -26), (.53, 20), (.90, 16), (1, 0)]); t.k('Neck2', rx=[(0, 0), (.38, -12), (.53, 10), (.9, 8), (1, 0)]); t.k('Head', rx=[(0, 0), (.38, 26), (.46, 28), (.53, -20), (.9, -16), (1, 0)], s=[(.40, 1), (.52, 1.12), (.9, 1.08), (1, 1)]); t.k('Hips', y=[(0, 0), (.40, -.12), (.53, -.04), (.9, -.03), (1, 0)]); t.during(.5, .92).w('Neck2', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], ry=(3, 4)); t.k('Jaw', rx=[(.48, 0), (.56, 22), (.88, 20), (.95, 0)]); t.w('Tail', ry=(20, 2))
    k = m.strike; k.k('Head', rz=[(0, 0), (.2, 18), (.5, -18), (.8, 0)]); k.k('Jaw', rx=[(.2, 0), (.3, 14), (.4, 0), (.5, 14), (.6, 0)]); k.w('Tail', ry=(20, 2))
    l = m.leave; roar(l, .20, .15, up=16, jaw=32); away(m, 'sink', .42, high=1.8)


# ------------------------------------------------------------------ 168: Sundering Gaze
@star(168, 'Sundering Gaze', tall=3.4, does='stay', voice='Construct', pitch=.8, see=1)
def idol(b):
    b.coat('Owl', skin=[.6, .55, .48], belly=[.8, .74, .62], mark=[.4, .36, .32], eyes=[1, .84, .3], brows=5); myth(b); s = b.s; s.flies = True; s.paint('paintA', 'stone', C(.76, .34, .26), crack=3.); s.paint('paintB', 'stone', C(.26, .56, .58), crack=3.); s.paint('white', 'plain', C(.98, .95, .86), brush=.08)
    b.j('Hips', 'Bob', (0, .40, 0)); b.j('Chest', 'Hips', (0, 1.02, 0)); b.j('Head', 'Chest', (0, 1.62, 0))       # three drums of stone, each of which turns by itself
    s.loft([((0, .06, 0), .50, .46), ((0, .16, 0), .60, .56), ((0, .52, 0), .56, .52), ((0, .62, 0), .48, .44)], 'rockB', n=8, power=3.2, bone='Hips'); s.loft([((0, .70, 0), .52, .48), ((0, .80, 0), .62, .56), ((0, 1.36, 0), .60, .54), ((0, 1.46, 0), .50, .46)], 'rock', n=8, power=3.2, bone='Chest'); s.loft([((0, 1.54, 0), .56, .50), ((0, 1.64, 0), .70, .60), ((0, 2.42, 0), .74, .62), ((0, 2.60, 0), .60, .52), ((0, 2.66, 0), .40, .36)], 'rock', n=8, power=3.2, bone='Head')
    for y, r, jn, p in ((.34, .60, 'Hips', 'paintA'), (1.08, .63, 'Chest', 'paintB')):       # carved bands: steps and suns
        for i in range(8):
            a = i * math.tau / 8; R = r * (1.0 if i % 2 == 0 else 1.10); s.box((math.sin(a) * R * .92, y, math.cos(a) * R * .86), (.20, .20, .07), p if i % 2 else 'gold', rot=(0, math.degrees(a), 0), bevel=.02, bone=jn)
    c = np.array([0, 2.04, -.52]); b.j('Eye', 'Head', c); s.ringtube(c + [0, 0, -.02], .43, .085, 'gold', n=20, k=5, bone='Head'); s.blob(c, (.38, .38, .22), 'white', n=16, k=7, bone='Eye', detail=2.4)

    def look(t, names):                 # its one great eye
        m = t.mat == names.index('white'); d = (t.P - c) / np.array([.38, .38, .22]); r = np.hypot(d[:, 0], d[:, 1]); f = m & (np.linalg.norm(d, axis=1) < 1.4) & (d[:, 2] < 0); a = np.arctan2(d[:, 1], d[:, 0]); ray = np.sin(a * 12) > .2
        t.rgb[f & (r < .80)] = C(.70, .20, .16); t.rgb[f & (r < .74)] = C(1, .74, .26); t.rgb[f & (r < .74) & (r > .44) & ray] = C(1, .92, .56); t.rgb[f & (np.abs(d[:, 0]) * 2.1 + np.abs(d[:, 1]) * .62 < .46)] = C(.05, .03, .05); t.rgb[f & (np.hypot(d[:, 0] - .28, d[:, 1] - .30) < .12)] = C(1, 1, 1)
    s.decal(look)
    for q, nm in ((1, 'LidU'), (-1, 'LidD')):
        n = b.j(nm, 'Head', c); s.blob(c + [0, 0, -.015], (.42, .42, .27), 'paintA', n=14, k=6, bone=n, shape=lambda p, q=q: np.array([p[0], max(p[1], .20) if q > 0 else min(p[1], -.24), p[2]]))
    b.mark('eye', 'Head', c); b.mark('mouth', 'Head', c + [0, 0, -.30]); s.loft([((0, 1.66, -.56), .10, .06), ((0, 1.80, -.62), .15, .10), ((0, 1.90, -.60), .08, .06)], 'gold', n=6, bone='Head'); s.spike((0, 1.76, -.66), (0, 1.58, -.72), .09, 'gold', n=5, bone='Head')
    for side, x in SIDES:               # ears of stone, wings of slabs on stubs of arms
        s.spike((x * .46, 2.56, .0), (x * .66, 3.10, .04), .20, 'rock', n=5, steps=2, bone='Head'); s.spike((x * .47, 2.58, -.08), (x * .62, 2.92, -.08), .11, 'paintB', n=4, steps=1, bone='Head')
        n = b.j('Wing' + side, 'Chest', (x * .74, 1.36, .06))
        for i in range(5):
            y = 1.52 - .10 * i; L = (.72, .92, .86, .66, .44)[i]; s.box((x * (.80 + L / 2), y - .10 * i * .6, .08 + .02 * i), (L, .17, .10), ('rock', 'paintA', 'rock', 'paintB', 'rockB')[i], rot=(0, x * -10, x * (12 - 13 * i)), bevel=.03, taper=(.9, .8), bone=n)
        s.gem((x * .82, 1.40, -.02), .07, .22, 'sunny', n=6, bone=n); s.box((x * .70, 1.33, .07), (.40, .15, .17), 'rockB', bevel=.03, bone=n)          # (the arm they're hung on)
    for jn, y in (('Hips', .66), ('Chest', 1.50)):
        s.loft([((0, y - .05, 0), .34, .32), ((0, y + .05, 0), .34, .32)], 'sunny', n=10, bone=jn)
    b.shed('glow', 'Eye', c, 'show', (.50, .84), r=.02, k=2., rate=14, colour=((1, .7, .25), (1, .95, .6))); b.shed('glow', 'Eye', c, 'attack', (.28, .92), r=.02, k=2.3, rate=16, colour=((1, .7, .25), (1, .95, .6))); b.shed('runes', 'Chest', (0, 1.1, 0), 'arrive show idle attack strike leave', r=.9, k=1., rate=8); b.shed('eyes', 'Head', c, 'show', (.54, .86), r=.9, k=1.1, rate=12); b.shed('dust', 'Bob', (0, .1, 0), 'arrive', (.55, .70), r=.6, k=1.5, rate=120); return b


@moves(168)
def _(m):
    lids = lambda c, ks: (c.k('LidU', rx=[(t, v) for t, v in ks]), c.k('LidD', rx=[(t, -v * .75) for t, v in ks]))
    a = m.arrive                         # its drums fall one on another, and it opens its eye
    a.k('Hips', y=[(0, 7), (.16, 7), (.36, 0), (.39, .06), (.42, 0)]); a.k('Chest', y=[(0, 0), (.24, 3.0), (.52, 0), (.55, .06), (.58, 0)] if False else [(0, 2.0), (.30, 2.0), (.50, 0), (.53, .05), (.56, 0)], ry=[(0, 180), (.56, 0)]); a.k('Head', y=[(0, 2.4), (.44, 2.4), (.64, 0), (.67, .05), (.70, 0)], ry=[(0, -180), (.70, 0)]); lids(a, [(0, 60), (.80, 60), (.92, -8), (1, 0)]); a.both('Wing*', x=[(0, 2.4), (.62, 2.4), (.80, 0)], rz=[(0, 60), (.62, 60), (.86, 0)])
    s = m.show; s.w('Bob', y=(.05, 3, 0, .08)); s.k('Hips', ry=[(.04, 0), (.12, 90), (.22, 90), (.30, 180), (.40, 180), (.48, 360), (1, 360)]); s.k('Chest', ry=[(.08, 0), (.16, -180), (.26, -180), (.34, -360), (1, -360)]); s.k('Head', ry=[(.14, 0), (.22, 180), (.32, 180), (.42, 0)] if False else [(.12, 0), (.20, 60), (.28, -60), (.36, 0)]); lids(s, [(0, 0), (.06, 58), (.09, 0), (.40, 20), (.50, 60), (.57, -36), (.84, -32), (.93, 0)]); s.k('Eye', ry=[(0, 0), (.14, 24), (.20, 24), (.24, -24), (.32, -24), (.38, 0)], s=[(.50, 1), (.58, 1.16), (.84, 1.12), (.94, 1)]); s.both('Wing*', rz=[(.40, 0), (.50, -26), (.60, 46), (.84, 40), (.95, 0)], x=[(.50, 0), (.60, .22), (.84, .2), (.95, 0)]); s.k('Chest', y=[(.48, 0), (.58, .16), (.84, .14), (.95, 0)]); s.k('Head', y=[(.48, 0), (.58, .22), (.84, .20), (.95, 0)]); m.cries.append(.62)
    i = m.idle; i.w('Bob', y=(.07, 1, 0, .08)); i.w('Chest', ry=(7, 1), y=(.02, 2)); i.w('Head', ry=(-9, 1)); i.wboth('Wing*', rz=(8, 1)); lids(i, [(0, 0), (.5, 0), (.54, 58), (.58, 0), (1, 0)]); i.w('Eye', ry=(14, 1, .2))
    t = m.attack; lids(t, [(0, 0), (.26, 34), (.44, 42), (.51, -38), (.90, -32), (1, 0)]); t.k('Eye', s=[(.40, 1), (.52, 1.22), (.90, 1.14), (1, 1)]); t.k('Head', rx=[(0, 0), (.40, -14), (.52, 8), (.9, 6), (1, 0)], y=[(0, 0), (.44, .24), (.9, .2), (1, 0)]); t.k('Hips', ry=[(0, 0), (1, 720)]); t.k('Chest', ry=[(0, 0), (1, -720)], y=[(0, 0), (.44, .16), (.9, .14), (1, 0)]); t.both('Wing*', rz=[(0, 0), (.40, 50), (.9, 44), (1, 0)], x=[(0, 0), (.42, .3), (.9, .26), (1, 0)]); t.k('Bob', y=.08); t.during(.5, .92).w('Head', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], x=(.012, 12))
    k = m.strike; k.k('Bob', y=.08); lids(k, [(0, 0), (.15, 58), (.25, 0), (.5, 26), (.9, 26), (1, 0)]); k.k('Head', rz=[(0, 0), (.4, 10), (.8, 0)]); k.k('Chest', ry=[(0, 0), (.6, 180), (1, 360)])
    l = m.leave; lids(l, [(0, 0), (.12, 0), (.16, 58), (.24, 58), (.28, 0), (.44, 0), (.54, 60), (1, 60)]); l.k('Hips', ry=[(.40, 0), (1, 720)]); l.k('Chest', ry=[(.40, 0), (1, -900)]); l.k('Head', ry=[(.40, 0), (1, 1080)]); l.k('Bob', y=[(0, .08), (.44, .1), (1, -3.9)]); l.both('Wing*', rz=[(.44, 0), (.7, -60)], x=[(.44, 0), (.7, -.3)])


# ------------------------------------------------------------------ 169: Riddle of Iron
@star(169, 'Riddle of Iron', tall=3.0, does='leap', voice='Machine', pitch=.7, see=.98)
def riddle(b):
    b.coat('Lioness', skin=[.46, .46, .54], belly=[.72, .72, .80], mark=[.26, .26, .32], hair=[.9, .7, .3], eyes=[1, .84, .3], brows=14); myth(b); s = b.s; s.paints['skin'] = dict(kind='metal', color=np.array([.50, .50, .58])); s.paints['face'] = dict(kind='metal', color=np.array([.80, .64, .32])); b.paint('plateA', 'metal', C(.42, .42, .50)); b.paint('plateB', 'metal', C(.62, .46, .30))
    # a cube in three layers, each of them nine blocks, that turn against each other
    b.j('Hips', 'Bob', (0, .92, .22)); b.j('Chest', 'Hips', (0, 1.02, -.10)); names = []; sz, gap = .36, .385; c0 = np.array([0, 1.12, .22])
    for q, z in enumerate((-1, 0, 1)):
        n = b.j('Layer' + 'ABC'[q], 'Hips' if q else 'Chest', c0 + [0, 0, z * gap]); names.append(n); s.box(c0 + [0, 0, z * gap], (2 * gap + .20, 2 * gap + .20, .20), 'iron', bone=n)       # (the plate its nine blocks are bolted to)
        for ix in (-1, 0, 1):
            for iy in (-1, 0, 1):
                p = c0 + [ix * gap, iy * gap, z * gap]; s.box(p, (sz, sz, sz), 'plateA' if (ix + iy + z) % 2 else 'plateB', bevel=.035, bone=n)
                if abs(ix) == 1:
                    s.gem(p + [ix * sz * .5, 0, 0], .045, .08, 'sunny' if (iy + z) % 2 else 'jade', n=6, rot=(0, 0, -90 * ix), bone=n)
                if iy == 1:
                    s.gem(p + [0, sz * .5, 0], .045, .08, 'sunny' if (ix + z) % 2 else 'jade', n=6, bone=n)
    s.box(c0, (.24, .24, 2 * gap + .28), 'iron', bone='Hips')            # (and the axle they turn on)
    b.neck([(0, 1.30, -.30), (0, 1.62, -.62), (0, 1.86, -.70)], [.24, .20, .18], 'iron', names=('Neck',)); b.put = b.head((0, 1.88, -.70), (4, 0, 0), 1.35); p = b.put
    for x in (-1, 1):                   # a headdress of plates
        for i in range(4):
            s.box(p((x * (.24 + .035 * i), .42 - .16 * i, .06 + .02 * i)), (.12, .22, .30), 'gold' if i % 2 else 'plateA', rot=(0, 0, x * (10 + 6 * i)), bevel=.02, bone='Head')
    s.box(p((0, .52, -.02)), (.40, .10, .42), 'gold', rot=(-8, 0, 0), bevel=.03, bone='Head'); s.gem(p((0, .50, -.26)), .05, .14, 'sunny', n=6, bone='Head')
    for side, x in SIDES:
        b.leg('F', side, [(.44, .86, -.34), (.50, .48, -.30), (.48, .16, -.42), (.48, .07, -.46)], [.15, .12, .10, .10], 'iron', foot='paw', r=.135, claw='gold'); b.leg('B', side, [(.46, .82, .66), (.54, .52, .46), (.50, .22, .74), (.50, .07, .64)], [.17, .13, .10, .10], 'iron', foot='paw', r=.135, claw='gold')
        [s.ringtube(np.array([x * .49, .46, z]), .135, .03, 'gold', n=8, k=4, rot=(90, 0, 0), bone='ShinF' + side if z < 0 else 'ShinB' + side) for z in (-.31, .50)]
    b.tail([(0, 1.0, .74), (0, 1.10, 1.24), (.10, 1.44, 1.46), (.05, 1.74, 1.36)], [.05, .045, .040, .035], 'iron', joints=3, n=6, steps=8, loose=(.10, .2, .001)); s.gem((.05, 1.84, 1.34), .10, .28, 'sunny', n=6, bone='Tail3')
    b.shed('gears', 'Hips', (0, 1.1, .2), 'show attack', (.16, .50), r=.5, k=.9, rate=12); b.shed('sparks', 'Hips', (0, 1.1, .2), 'show', (.10, .52), r=.6, k=1., rate=40); b.shed('smoke', 'Hips', (0, .9, .5), 'arrive show idle strike', r=.4, k=.8, rate=6); b.shed('glow', 'Head', b.at('Head') + [0, .2, -.4], 'show attack', (.52, .9), r=.02, k=1.3, rate=10, colour=((1, .7, .25), (1, .95, .6))); b.shed('dust', 'Bob', (0, .08, 0), 'arrive', (.50, .62), r=.7, k=1.6, rate=160); b.shed('sparks', 'Bob', (0, .4, -.6), 'strike', (0, .2), r=.6, k=2.2, rate=700); b.shed('dust', 'Bob', (0, .1, -.4), 'strike', (0, .3), r=.7, k=1.7, rate=140); return b


@moves(169)
def _(m):
    L = ('LayerA', 'LayerB', 'LayerC'); turn = lambda c, seq: [c.k(j, rz=ks) for j, ks in zip(L, seq)]
    hide = lambda c, ks: ([c.k('Neck', z=[(t, -.46 * v) for t, v in ks], y=[(t, -.40 * v) for t, v in ks], s=[(t, 1 - .97 * v) for t, v in ks])], [c.k('Leg' + g, s=[(t, 1 - .97 * v) for t, v in ks]) for g in ('FL', 'FR', 'BL', 'BR')], c.k('Tail', s=[(t, 1 - .97 * v) for t, v in ks]))       # 1: shut up in its box
    a = m.arrive; hide(a, [(0, 1), (.62, 1), (.80, 0), (1, 0)]); a.k('Bob', y=[(0, 6.5), (.14, 6.5), (.50, -.52), (.55, -.40), (.60, -.52), (.64, -.52), (.80, .06), (.88, 0)], ry=[(0, -200), (.50, 0)], rz=[(0, 90), (.50, 0)]); turn(a, ([(.56, 0), (.68, 180), (1, 180)], [(.60, 0), (.74, -180), (1, -180)], [(.64, 0), (.80, 180), (1, 180)])); a.air([(0, 1), (.70, 1), (.82, 0)]); a.k('Head', rx=[(.74, 24), (.88, -10), (1, 0)])
    s = m.show; turn(s, ([(.08, 0), (.16, 90), (.24, 90), (.32, 180), (.44, 180), (.52, 360), (1, 360)], [(.12, 0), (.20, -90), (.28, -90), (.36, -180), (.46, -180), (.54, -360), (1, -360)], [(.10, 0), (.18, 90), (.26, 90), (.34, 270), (.45, 270), (.53, 360), (1, 360)])); s.k('Head', rz=[(0, 0), (.10, 20), (.22, 20), (.28, -20), (.40, -20), (.46, 0)]); s.k('Jaw', rx=[(.12, 0), (.16, 16), (.20, 0), (.30, 16), (.34, 0)]); roar(s, .68, .24, up=24, jaw=34); [s.k(j, z=[(.52, 0), (.60, d), (.80, d), (.92, 0)]) for j, d in zip(L, (.10, 0, -.10))]; stomp(s, 'FL', .57, .36, (0, 0, .08)); s.k('Hips', y=[(0, 0), (.06, .06), (.52, .06), (.60, 0)])
    i = m.idle; breathe(i, 2, 1.1); turn(i, ([(.1, 0), (.3, 90), (.5, 90), (.7, 0)], [(0, 0), (1, 0)], [(.3, 0), (.5, -90), (.7, -90), (.9, 0)])); i.w('Head', rz=(7, 1)); i.w('Tail', ry=(18, 1))
    t = m.attack; t.k('Hips', y=[(0, 0), (.40, -.26), (.47, -.28), (.54, .06), (.62, 0)], rx=[(0, 0), (.42, 5), (.54, -8), (.8, 0)]); t.k('Head', rx=[(0, 0), (.42, 14), (.6, -10), (.9, 0)]); t.air([(.48, 0), (.54, 1), (1, 1)]); hide(t, [(.60, 0), (.80, 1), (1, 1)]); turn(t, ([(.54, 0), (1, 720)], [(.54, 0), (1, -720)], [(.54, 0), (1, 720)])); t.k('Bob', rx=[(.54, 0), (.96, 360), (1, 360)], y=[(.9, 0), (1, -.52)]); t.k('Jaw', rx=[(.46, 0), (.54, 26), (.7, 0)])
    k = m.strike; hide(k, [(0, 1), (.48, 1), (.74, 0), (1, 0)]); k.k('Bob', y=[(0, -.52), (.50, -.52), (.76, .05), (.88, 0)], x=[(.08, 0), (.12, .05), (.16, -.05), (.20, .05), (.24, -.05), (.28, 0)]); k.air([(0, 1), (.62, 1), (.76, 0)]); turn(k, ([(.1, 0), (.4, 180), (1, 180)], [(.1, 0), (.45, -180), (1, -180)], [(.1, 0), (.5, 180), (1, 180)])); [k.k(j, s=[(0, 1), (.06, 1.10), (.2, 1)]) for j in L]
    l = m.leave; roar(l, .20, .15, up=18, jaw=30); hide(l, [(.36, 0), (.54, 1), (1, 1)]); l.air([(.34, 0), (.46, 1), (1, 1)]); l.k('Bob', y=[(.40, 0), (.54, -.50), (.66, -.50), (1, 3.5)], ry=[(.54, 0), (1, 720)]); turn(l, ([(.5, 0), (1, 720)], [(.5, 0), (1, -720)], [(.5, 0), (1, 720)])); shrink(l, .68, 1)


# ------------------------------------------------------------------ 170: Fabled Hydra
@star(170, 'Fabled Hydra', tall=3.8, does='stay', voice='Beast', pitch=.65, see=1)
def hydra(b):
    look = dict(reptile=3, skin=[.62, .26, .52], belly=[1, .84, .56], mark=[.36, .12, .34], horn=[1, .86, .5], eyes=[1, .92, .4], brows=18); b.coat('Lizard', **look); myth(b)
    b.quad(H=1.00, L=1.50, G=.46, legs=(.20, .165, .115, .108), foot='paw', r=.150, hump=.12, tuck=.95, stance=1.25, digi=.5, head=False)
    for n_, x, y, k in (('', 0, 0, 1.30), ('L', .42, -.24, 1.06), ('R', -.42, -.24, 1.06)):       # three necks
        P = [(x * .55, 1.42, -.56), (x * 1.35, 1.92 + y * .5, -.92), (x * 1.70, 2.42 + y, -.78), (x * 1.95, 2.66 + y, -1.02)]; r = np.array([.27, .20, .165, .155]) * (1 if not n_ else .82); b.neck(P, r, 'skin', names=('Neck' + n_, 'Neck2' + n_), head='Head' + n_, steps=10, n=9); put = b.head((P[-1][0], P[-1][1] + .02, P[-1][2]), (8, x * -34, 0), k, joint='Head' + n_, jaw='Jaw' + n_, eye=not n_)
        for i in range(5):              # fins like sails down the back of each
            p = curve([(j / 3, np.array(q)) for j, q in enumerate(P)], .10 + .19 * i); b.s.spike(p + [0, .10, .10], p + [x * .1, .30, .34], .10, 'jade' if not n_ else 'gold', n=4, steps=1, flat=(.3, 1), bone=('Neck' if i < 3 else 'Neck2') + n_)
        q = put((0, .15, -.36)); jn = 'Head' + n_
        for kind, c in {'': (('dust', ((1, .82, .36), (1, .96, .7))),), 'L': (('flames', ((1, .36, .10), (1, .7, .2))),), 'R': (('mist', ((.4, .9, 1), (.85, 1, 1))),)}[n_]:
            b.shed(kind, jn, q, 'show', (.54, .80), way=(-math.sin(math.radians(x * 34)) * .6 if False else x * .5, .1, -1), cone=14, r=.07, k=1.3, rate=60, speed=(3., 6.), colour=c); b.shed(kind, jn, q, 'attack', (.49, .90), way=(0, 0, -1), cone=14, r=.08, k=1.5, rate=80, speed=(4., 8.), colour=c)
    b.tail([(0, 1.00, .88), (0, .84, 1.34), (.16, .58, 1.80), (.46, .44, 2.12), (.80, .52, 2.26)], [.28, .21, .15, .10, .02], 'skin', joints=4, n=9, steps=12, loose=(.09, .2, .002)); b.spikes([(0, 1.46, -.30), (0, 1.50, .0), (0, 1.42, .40), (0, 1.28, .80), (0, 1.06, 1.24)], .34, .12, 'jade', bone=chain([(0, 1.4, -.3), (0, 1.3, .4), (0, 1.0, 1.1)], ['Chest', 'Hips', 'Tail']), flat=(.3, 1)); b.shed('dust', 'Hips', (0, .08, -.3), 'show', (.26, .40), r=.7, k=1.5, rate=80); b.shed('sparkle', 'Chest', (0, 1.9, -.6), 'show attack', r=1.0, k=1.1, rate=16); return b


@shot(170)
def _(s):
    myth(s); s.paint('fire', 'glow', C(1, .40, .12), hot=C(1, .9, .5), cool=C(.8, .1, .1)); s.paint('cold', 'glow', C(.40, .86, 1), hot=C(1, 1, 1), cool=C(.2, .4, .9))
    for q, mat in enumerate(('sunny', 'fire', 'cold')):
        a0 = q * math.tau / 3; P = [(math.sin(a0 + t * 4) * (.05 + .16 * t), math.cos(a0 + t * 4) * (.05 + .16 * t), -.25 + 1.0 * t) for t in np.linspace(0, 1, 9)]; s.tube(P, [.06, .12, .13, .12, .10, .08, .06, .035, .004], mat, n=6)


@moves(170)
def _(m):
    HEADS = ('', 'L', 'R')

    def sway(c, n, amp=1.0, env=None):
        for i, h in enumerate(HEADS):
            c.w('Neck' + h, env, ry=(9 * amp, n, i / 3), rx=(5 * amp, n, i / 3 + .3)); c.w('Neck2' + h, env, ry=(8 * amp, n, i / 3 + .15), rx=(5 * amp, n, i / 3 + .45))
    a = enter(m, 'rise'); [a.k('Neck' + h, rx=[(0, 60), (.44 + .10 * i, 54), (.66 + .10 * i, -16), (.80 + .10 * i, 0)]) for i, h in enumerate(HEADS)]; [a.k('Jaw' + h, rx=[(.52 + .10 * i, 0), (.62 + .10 * i, 26), (.74 + .10 * i, 0)]) for i, h in enumerate(HEADS)]
    s = m.show; sway(s, 4, 1.2, [(0, 1), (.46, 1), (.54, .3), (.84, .3), (1, 1)]); s.k('HeadL', ry=[(0, 0), (.08, -40), (.18, -40), (.26, 0)]); s.k('HeadR', ry=[(0, 0), (.10, 40), (.18, 40), (.26, 0)]); s.k('JawL', rx=[(.08, 0), (.11, 28), (.14, 0)]); s.k('JawR', rx=[(.12, 0), (.15, 28), (.18, 0)]); s.k('Head', rx=[(.16, 0), (.20, 22), (.28, 22), (.34, 0)]); stomp(s, 'FL', .31, .44, (0, 0, .08)); stomp(s, 'FR', .39, .44, (0, 0, .08))
    m.cries += [.60, .74]; [(s.k('Neck' + h, rx=[(.46, 0), (.53 + .03 * i, 18), (.59 + .03 * i, -16), (.82, -12), (.94, 0)]), s.k('Head' + h, rx=[(.46, 0), (.53 + .03 * i, 14), (.59 + .03 * i, -22), (.82, -18), (.94, 0)]), s.k('Jaw' + h, rx=[(.54 + .03 * i, 0), (.60 + .03 * i, 36), (.80, 32), (.87, 0)])) for i, h in enumerate(HEADS)]; s.k('Hips', rx=[(.46, 0), (.60, -7), (.82, -6), (.94, 0)]); s.w('Tail', ry=(20, 3))
    i = m.idle; breathe(i, 2, 1.3); sway(i, 1, 1.4); i.k('JawL', rx=[(.2, 0), (.26, 20), (.32, 0)]); i.k('JawR', rx=[(.6, 0), (.66, 20), (.72, 0)]); i.w('Tail', ry=(18, 1))
    t = m.attack; sway(t, 2, 1.0, [(0, 1), (.2, .3), (.9, .3), (1, 1)]); [(t.k('Neck' + h, rx=[(.05, 0), (.42, -24), (.53, 26), (.90, 22), (1, 0)]), t.k('Neck2' + h, rx=[(.05, 0), (.42, -14), (.53, 12), (.9, 10), (1, 0)]), t.k('Head' + h, rx=[(.05, 0), (.42, 18), (.53, -24), (.9, -20), (1, 0)], ry=[(.2, 0), (.5, f), (.9, f), (1, 0)]), t.k('Jaw' + h, rx=[(.45, 0), (.52, 36), (.90, 32), (.97, 0)])) for h, f in zip(HEADS, (0, 24, -24))]; t.k('Hips', rx=[(.1, 0), (.42, -8), (.53, 6), (.9, 5), (1, 0)], z=[(.1, 0), (.42, -.14), (.53, .10), (.9, .06), (1, 0)]); t.w('Tail', ry=(20, 2))
    k = m.strike; sway(k, 2, 1.4); [k.k('Jaw' + h, rx=[(.1 + .16 * i, 0), (.2 + .16 * i, 26), (.34 + .16 * i, 0)]) for i, h in enumerate(HEADS)]; k.w('Tail', ry=(20, 2))
    l = m.leave; sway(l, 2); [(l.k('Head' + h, rx=[(.04, 0), (.16, -20), (.28, -18), (.38, 0)]), l.k('Jaw' + h, rx=[(.08, 0), (.16, 32), (.28, 28), (.34, 0)])) for h in HEADS]; away(m, 'sink', .42)


# ------------------------------------------------------------------ 171: Titan of Legends
@star(171, 'Titan of Legends', tall=4.1, does='leap', voice='Construct', pitch=.55, see=.84)
def titan(b):
    b = figure('Spell_171', species='Stag', build='Hulking', skin=[.93, .74, .32], belly=[1, .90, .58], mark=[.8, .56, .2], horn=[1, .92, .6], outfit='Armor', main=[.80, .58, .22], second=[.95, .80, .44], trim=[.99, .95, .74], right='Sledge', left='TowerShield', cape=True, extra=[.52, .20, .46], hat='Circlet', hatColor=[1, .95, .7], eyes=[1, 1, .7], glowEyes=True, brows=12, gem=[1, .9, .5]); myth(b.s); t = b.held('R')
    b.shed('sparkle', 'Chest', b.at('Chest') + [0, .3, 0], 'arrive show idle attack strike leave', r=.8, k=1.1, rate=16); b.shed('glow', 'HandR', t, 'show attack', (.40, .92), r=.05, k=1.6, rate=10); b.shed('sparks', 'HandR', t, 'show', (.40, .80), r=.12, k=1.2, rate=80); b.shed('runes', 'Hips', b.at('Hips'), 'show', (.44, .9), r=.9, k=1.2, rate=14); b.shed('dust', 'Bob', (0, .08, 0), 'arrive', (.55, .70), r=.7, k=1.8, rate=160); b.shed('dust', 'Bob', (0, .08, -.7), 'strike', (0, .3), r=.8, k=2.2, rate=180); b.shed('sparks', 'Bob', (0, .2, -.9), 'strike', (0, .16), r=.6, k=2.4, rate=900); return b


@moves(171)
def _(m):
    a = enter(m, 'drop'); a.k('ArmR', rx=[(0, -170), (.50, -160), (.62, -30), (1, 0)]); a.k('ArmL', rx=[(0, -60), (.6, -60), (.9, 0)]); a.k('Chest', rx=[(.5, 0), (.62, 26), (.86, 0)]); a.k('Head', rx=[(.5, 0), (.62, 18), (.86, -6), (1, 0)])
    s = m.show; s.k('ArmL', rx=[(0, 0), (.05, -50), (.10, -56), (.13, -20), (.36, -16), (.44, 0)]); s.k('Hips', y=[(.08, 0), (.13, -.08), (.20, 0)]); s.k('ArmR', rx=[(0, 0), (.16, 0), (.24, -86), (.40, -90), (.50, -176), (.82, -172), (.94, 0)], rz=[(.16, 0), (.24, 30), (.40, 30), (.50, 14), (.94, 0)]); s.grip('R', on=None, rx=[(0, 0), (.20, 0), (.44, 720), (1, 720)], rz=[(0, 0), (1, 0)]); s.k('Chest', ry=[(.18, 0), (.28, -16), (.42, 10), (.50, 0)], rx=[(.44, 0), (.52, -12), (.82, -10), (.93, 0)]); roar(s, .67, .26, up=18, jaw=28, chest=2); stomp(s, 'L', .52, .30, (0, 0, .1)); s.k('ArmL', rx=[(.48, 0), (.56, -60), (.82, -56), (.94, 0)], rz=[(.48, 0), (.56, -46), (.82, -44), (.94, 0)])
    i = m.idle; breathe(i, 2, 1.6); i.k('ArmR', rx=[(0, -8), (.5, 2), (1, -8)]); i.k('ArmL', rx=-14); i.w('Head', ry=(6, 1))
    t = m.attack; t.k('Hips', y=[(0, 0), (.36, -.26), (.46, -.30), (.53, .04), (.62, 0)], rx=[(0, 0), (.42, 12), (.54, -10), (.84, -16), (1, 8)]); t.k('ArmR', rx=[(0, -8), (.42, 40), (.58, -170), (.90, -204), (1, -66)], rz=[(0, 0), (.6, 10), (1, -10)]); t.k('ArmL', rx=[(0, -14), (.42, 20), (.60, -60), (1, 10)]); t.k('Chest', rx=[(.5, 0), (.84, -22), (1, 28)], ry=[(.5, 0), (.84, -20), (1, 14)]); t.air([(.48, 0), (.54, 1), (1, 1)]); t.both('Leg*', rx=[(.50, 0), (.68, -46), (.92, -26), (1, 0)]); t.both('Shin*', rx=[(.50, 0), (.68, 70), (.94, 26), (1, 0)]); t.k('Jaw', rx=[(.50, 0), (.6, 28), (1, 26)])
    k = m.strike; k.k('ArmR', rx=[(0, -66), (.10, -36), (.5, -40), (.95, -8)], rz=[(0, -10), (.9, 0)]); k.k('Chest', rx=[(0, 28), (.10, 36), (.5, 30), (.9, 0)], ry=[(0, 14), (.9, 0)]); k.k('Hips', y=[(0, 0), (.10, -.20), (.5, -.14), (.9, 0)], rx=[(0, 8), (.9, 0)]); k.k('Head', rx=[(0, 0), (.1, -26), (.5, -22), (.9, 0)]); k.k('ArmL', rx=[(0, 10), (.5, 24), (1, 0)])
    l = m.leave; l.k('ArmR', rx=[(0, -8), (.12, -160), (.36, -160), (.48, 0)], rz=[(.04, 0), (.12, 20), (.36, 20), (.48, 0)]); roar(l, .24, .16, up=16, jaw=26, chest=6); l.k('Bob', y=[(.44, 0), (.52, -.14), (1, 9)], ry=[(.5, 0), (1, 360)]); l.k('Hips', y=[(.40, 0), (.50, -.2), (.56, 0)]); l.air([(.50, 0), (.56, 1)]); shrink(l, .84, 1)
