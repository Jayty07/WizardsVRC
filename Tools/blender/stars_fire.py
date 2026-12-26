"""Fire's creatures."""
import math

import numpy as np

from performance import *          # noqa: F401,F403  (the moves)
from spellkit import *             # noqa: F401,F403  (the workshop)

RED, ORANGE, GOLD, COAL = C(.92, .22, .10), C(1, .48, .12), C(1, .80, .28), C(.20, .14, .16)


def flames(b):
    b.paint('flame', 'glow', C(1, .50, .10), hot=C(1, .92, .45), cool=C(.95, .20, .06)); b.paint('hot', 'glow', C(1, .82, .30), hot=C(1, 1, .8)); b.paint('coal', 'stone', COAL, crack=6.); b.paint('dark', 'plain', C(.16, .10, .12))


# ------------------------------------------------------------------ 106: Pyre Hawk
@star(106, 'Pyre Hawk', tall=2.9, does='dive', voice='Beast', pitch=1.2)
def hawk(b):
    b.coat('Falcon', skin=[.70, .15, .08], belly=[1, .56, .18], mark=[.22, .06, .08], eyes=[1, .90, .3], brows=22); flames(b)
    b.paint('quillA', 'leaf', C(.98, .40, .10), color2=C(1, .84, .30), veins=False); b.paint('quillB', 'leaf', C(.80, .16, .08), color2=C(1, .52, .14), veins=False); b.paint('covert', 'leaf', C(.66, .12, .08), color2=C(.95, .34, .10), veins=False)
    b.trunk([(.46, 1.02, .05, .05, .05), (.36, 1.03, .12, .11, .11), (.14, 1.06, .21, .19, .20), (-.10, 1.12, .25, .22, .25), (-.30, 1.20, .20, .19, .20), (-.40, 1.28, .11, .11, .11)], 'skin', (0, 1.04, .20), (0, 1.12, -.10))
    b.neck([(0, 1.18, -.26), (0, 1.30, -.38), (0, 1.40, -.46)], [.20, .18, .165, .15], 'skin'); put = b.head((0, 1.42, -.46), (6, 0, 0), .98)
    b.spike(put((0, .235, -.30)), put((0, .10, -.345)), .040, 'beak', n=6, steps=2, curl=(0, 0, .035), bone='Head')           # a hook of a beak
    for side, x in SIDES:
        b.feathered(side, (.15, 1.22, -.14), 1.28, .56, ('skin', ['quillA', 'quillB'], 'covert'), rows=(10, 9), arm=.062)
        b.leg('', side, [(.11, .98, .04), (.12, .80, -.05), (.12, .62, .03), (.12, .50, .02)], [.085, .070, .036, .030], 'skin', foot='talon', r=.050, pad='beak', parent='Hips')
        for i in range(3):              # flames licking off its shoulders
            b.spike((x * (.16 + .10 * i), 1.29, -.10 + .05 * i), (x * (.20 + .13 * i), 1.52 - .05 * i, .10 + .06 * i), .055, 'flame', n=5, steps=2, curl=(0, .03, -.02), bone='Wing' + side)
    P = b.tail([(0, 1.03, .38), (0, 1.02, .66), (0, .96, .98)], [.10, .075, .05], 'skin', joints=2, loose=(.16, .24, .001))
    for i in range(7):                  # a fan of a tail
        a = (i - 3) / 3; d = euler(4 - 6 * abs(a), 0, 0); b.slab([(-.05, 0), (.05, 0), (.075, .42), (.0, .62 - .10 * abs(a)), (-.075, .42)], .016, 'quillA' if i % 2 else 'quillB', c=(a * .05, 1.0, .62), rot=euler(90, 0, 0) @ euler(0, 0, -a * 30) @ euler(-8 * abs(a), 0, 0), bulge=.005, bone='Tail2')
    for i in range(5):                  # a burning crest, blown back
        for x in (0,) if i % 2 == 0 else (-.07, .07):
            b.spike((x, 1.785 - .055 * i, -.52 + .085 * i), (x * 2.2, 2.10 - .10 * i, -.16 + .16 * i), .055, 'flame', n=5, steps=3, curl=(0, .05, -.03), bone='Head')
    for side, x in SIDES:               # its feathers' ends are alight
        b.shed('flames', 'Wing3' + side, (x * 1.15, 1.20, .05), 'arrive show idle attack leave', r=.22, k=.72, rate=20)
        b.shed('embers', 'Wing2' + side, (x * .75, 1.22, .10), 'arrive show idle attack strike leave', r=.30, rate=12)
    b.shed('flames', 'Tail2', (0, .96, 1.10), 'arrive show idle attack strike leave', r=.12, k=.8, rate=22); b.shed('flames', 'Jaw', put((0, .16, -.36)), 'show attack leave', (.52, .72), way=(0, -.1, -1), cone=16, r=.05, k=.8, rate=70, speed=(3.0, 5.0), up=.4)
    b.shed('flames', 'Chest', (0, 1.12, -.20), 'attack', (.52, 1), r=.42, k=1.35, rate=110, life=(.30, .55)); b.shed('smoke', 'Chest', (0, 1.12, .1), 'attack', (.55, 1), r=.3, rate=26); b.shed('embers', 'Hips', (0, 1., 0), 'strike', (0, .5), r=.4, k=1.4, rate=140, speed=(2., 5.))
    b.s.flies = True; return b


@moves(106)
def _(m):
    a = m.arrive                         # comes round out of the sky in a wide turn and pulls up over the ring, wings thrown open
    a.k('Bob', y=[(0, 5.2), (.45, 2.2), (.72, .2), (.88, .62), (1, .45)], z=[(0, -5.5), (.35, -3.4), (.72, .5), (1, 0)], x=[(0, -3.2), (.40, -1.5), (.72, .1), (1, 0)], rx=[(0, 30), (.45, 34), (.70, 6), (.82, -34), (1, 0)], rz=[(0, 34), (.45, 26), (.72, -8), (1, 0)], ry=[(0, 36), (.45, 26), (.75, 0), (1, 0)])
    a.both('Wing*', rz=[(0, 10), (.45, 4), (.70, 20), (.80, 58), (.92, -14), (1, 8)], ry=[(0, 24), (.55, 34), (.72, 0), (1, 0)]); a.both('Wing2*', rz=[(0, -6), (.70, 6), (.82, 24), (.94, -16), (1, 0)]); a.both('Leg*', rx=[(0, 60), (.65, 60), (.80, -30), (1, 0)])
    s = m.show                           # climbs and burns, screams, spreads itself
    s.k('Bob', y=[(0, .45), (.10, .30), (.30, 1.15), (.44, 1.0), (.52, .72), (.62, .85), (.80, 1.05), (1, .70)], ry=[(0, 0), (.08, 0), (.34, 360), (1, 360)], rx=[(0, 0), (.12, -14), (.32, -8), (.46, 10), (.55, -16), (.74, -22), (1, 0)])
    flap(s.during(0, .42), 7, amp=46, mid=10, bob=.06); s.both('Wing*', rz=[(.42, 0), (.50, 30), (.58, 46), (.90, 40), (1, 0)], ry=[(.44, 0), (.56, -16), (.92, -16), (1, 0)]); flap(s.during(.60, .95), 9, amp=7, mid=0, env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], bob=0)
    roar(s, .60, .16, up=24, jaw=30); roar(s, .84, .14, up=30, jaw=34); s.both('Leg*', rx=[(0, 10), (.45, 20), (.56, -34), (.92, -30), (1, 10)]); s.k('Neck', ry=[(0, 0), (.40, 0), (.46, 26), (.52, 0), (1, 0)])
    i = m.idle; i.k('Bob', y=.70); flap(i, 3, amp=30, mid=12, bob=.09); i.w('Head', rx=(4, 3, .3), ry=(8, 1)); i.both('Leg*', rx=16)
    t = m.attack                         # up, over, wings shut, and down on it
    t.k('Bob', y=[(0, .70), (.10, .45), (.38, 3.0), (.50, 3.2), (.60, 3.0), (1, .35)], rx=[(0, 0), (.08, 10), (.24, -42), (.42, -20), (.54, 46), (.92, 54), (.98, 20), (1, 6)], rz=[(.5, 0), (.92, 360), (1, 360)])
    flap(t.during(0, .42), 4, amp=48, mid=8, bob=0); t.both('Wing*', rz=[(.42, 0), (.52, -10), (.92, -14), (1, 50)], ry=[(.44, 0), (.56, 58), (.92, 62), (1, -10)]); t.both('Wing2*', ry=[(.46, 0), (.58, 34), (.92, 36), (1, 0)]); t.both('Leg*', rx=[(0, 16), (.5, 60), (.84, 60), (.97, -58), (1, -62)]); t.k('Jaw', rx=[(.5, 0), (.6, 24), (1, 34)])
    k = m.strike; k.k('Bob', y=[(0, .35), (.15, .15), (.5, 1.1), (1, 1.6)], rx=[(0, 6), (.2, -26), (.6, -12), (1, 0)]); flap(k, 3, amp=50, mid=14, bob=.04); k.both('Leg*', rx=[(0, -62), (.2, -40), (.6, 20), (1, 20)]); k.k('Jaw', rx=[(0, 34), (.3, 20), (.5, 0)])
    l = m.leave                          # a scream over its shoulder, and off up into the sky
    l.k('Bob', y=[(0, 1.6), (.25, 1.3), (.45, 1.7), (1, 8.5)], z=[(.35, 0), (1, 6.5)], rx=[(0, 0), (.3, 8), (.45, -30), (1, -52)], ry=[(0, 0), (.3, 26), (.5, 0), (1, -20)]); flap(l, 6, amp=48, mid=10, bob=0); roar(l, .24, .16, up=16, jaw=32); l.k('Neck', ry=[(0, 0), (.16, -34), (.32, -34), (.48, 0)]); l.both('Leg*', rx=[(0, 20), (1, 60)])


# ------------------------------------------------------------------ 100: Ember Lance
@hold('EmberLance', long_=True)
def _(self, H, x):
    s = self.s; s.paint('iron', 'metal', C(.34, .30, .34)); s.paint('flame', 'glow', C(1, .50, .10), hot=C(1, .92, .45), cool=C(.95, .20, .06)); s.paint('hot', 'glow', C(1, .82, .30), hot=C(1, 1, .8)); t = self.pole(H, .10, 2.30, .034, knots=False)
    s.lathe([(.036, -.40), (.062, -.34), (.100, -.16), (.085, -.02), (.034, .02)], 'iron', n=8, c=None) if False else None; y = t[1]
    with s.at((t[0], y, t[2])):
        s.lathe([(.034, -.46), (.13, -.40), (.10, -.36), (.044, -.26)], 'iron', n=9); s.lathe([(.040, -.14), (.105, -.06), (.120, .06), (.075, .28), (.0, .62)], 'flame', n=8)
        for i in range(6):
            a = i * math.tau / 6; s.spike((math.sin(a) * .08, -.06, math.cos(a) * .08), (math.sin(a) * .20, .20 + .10 * (i % 2), math.cos(a) * .20), .046, 'flame', n=4, steps=2, curl=(0, 0, 0))


@star(100, 'Ember Lance', tall=2.2, does='charge', voice='Biped', pitch=1.3)
def squire(b):
    b = figure('Spell_100', species='Lizard', build='Slim', reptile=0, skin=[.92, .36, .12], belly=[1, .80, .42], mark=[.36, .10, .10], hair=[.98, .62, .18], outfit='Tunic', main=[.52, .10, .10], second=[.30, .22, .24], trim=[1, .76, .26], hat='Helmet', hatColor=[.40, .32, .34],
                  scarf=True, extra=[1, .62, .16], right='EmberLance', left='Shield', gem=[1, .6, .15], eyes=[1, .9, .3], brows=9)
    t = b.held('R'); b.shed('flames', 'HandR', t, 'arrive show idle attack strike leave', r=.06, k=.62, rate=26); b.shed('embers', 'HandR', t, 'arrive show idle attack strike', r=.08, k=.9, rate=16)
    b.shed('flames', 'HandR', t, 'attack', (.5, 1), r=.14, k=1.1, rate=70); b.shed('dust', 'Hips', (0, .06, .2), 'attack', (.5, 1), r=.2, k=.7, rate=26); b.shed('sparks', 'HandR', t, 'strike', (0, .3), r=.1, k=1.4, rate=160); b.shed('flames', 'Jaw', b.at('Jaw') + [0, 0, -.22], 'show', (.44, .60), way=(0, .1, -1), cone=14, r=.03, k=.55, rate=60, speed=(3., 4.6), up=.4)
    return b


@moves(100)
def _(m):
    a = m.arrive; hop(rise(a, 0, .5, 2.4), .52, .80, .55, turn=360); a.k('ArmR', rx=[(0, -120), (.5, -110), (.70, -60), (.9, 0)]); a.k('ArmL', rx=[(0, -90), (.7, -50), (1, 0)]); a.k('Head', rx=[(0, 20), (.5, -10), (.84, 14), (1, 0)]); a.grip('R', rx=[(0, 0), (.6, 0), (.8, 20), (.9, -4), (1, 0)])
    s = m.show; hop(s, .06, .16, .35); s.k('ArmR', rx=[(0, 0), (.20, -20), (.30, -150), (.58, -150), (.70, -62), (1, -50)], rz=[(.2, 0), (.3, 14), (.6, 10), (.7, 0)]); s.k('ForeR', rx=[(0, 0), (.3, -20), (.7, -34), (1, -40)]); s.grip('R', on=None, rx=[(0, 0), (.20, 0), (.30, 90), (.60, 90), (.72, 82), (1, 86)], ry=[(.28, 0), (.58, 1080), (1, 1080)])
    s.k('Chest', ry=[(0, 0), (.3, -18), (.55, 14), (.74, -24), (1, -20)], rx=[(0, 0), (.3, -8), (.62, -6), (.76, 14), (1, 10)]); s.k('ArmL', rx=[(0, 0), (.5, -20), (.72, -80), (1, -76)], ry=[(.6, 0), (.75, -24), (1, -20)]); roar(s, .46, .14, jaw=30); s.foot('R', [(.60, (0, 0, 0)), (.66, (0, .22, -.2)), (.72, (.05, 0, -.42)), (1, (.05, 0, -.42))]); s.k('Hips', y=[(.60, 0), (.74, -.16), (1, -.15)]); stomp(s, 'L', .82, .22, (0, 0, .10)); s.k('Head', ry=[(0, 0), (.08, 20), (.2, -20), (.3, 0)])
    i = m.idle; breathe(i, 2, 1.4); i.k('Hips', y=-.12); i.k('ArmR', rx=-50); i.k('ForeR', rx=-40); i.grip('R', on=None, rx=[(0, 86), (.5, 82), (1, 86)]); i.k('ArmL', rx=-76, ry=-20); i.k('Chest', ry=-20, rx=10); i.foot('R', [(0, (.05, 0, -.42))])
    t = m.attack; gait(t.during(.14, 1), 5, .62, .20, env=[(0, 0), (.15, 1), (.85, 1), (1, .3)], dip=.05); t.k('ArmR', rx=[(0, -50), (.30, -16), (.5, -40), (.88, -36), (1, -80)], z=[(.86, 0), (1, .16)]); t.k('ForeR', rx=[(0, -40), (.30, -70), (.88, -50), (1, 0)]); t.grip('R', on=None, rx=[(0, 86), (.30, 74), (.5, 88), (.88, 90), (1, 90)]); t.k('ArmL', rx=-76, ry=-20)
    t.k('Chest', rx=[(0, 10), (.14, -4), (.4, 26), (.9, 28), (1, 14)], ry=[(0, -20), (.86, -26), (1, 26)]); t.k('Jaw', rx=[(.3, 0), (.45, 24), (1, 30)]); t.k('Hips', y=[(0, -.12), (1, -.10)])
    k = m.strike; k.k('ArmR', rx=[(0, -80), (.3, -90), (.7, -150), (1, -150)]); k.grip('R', on=None, rx=[(0, 90), (.35, 90), (.7, 0), (1, 0)], ry=[(.35, 0), (1, 720)]); k.k('Chest', ry=[(0, 26), (.5, 0), (1, 0)], rx=[(0, 14), (.4, -8), (1, -6)]); k.k('Jaw', rx=[(0, 30), (.5, 0)]); hop(k, .45, .75, .3)
    l = m.leave; l.k('ArmR', rx=[(0, -150), (.35, -150), (.5, -40), (1, 0)]); l.grip('R', on=None, rx=0); l.k('ArmL', rx=[(0, 0), (.15, -140), (.38, -140), (.5, 0)], rz=[(.12, 0), (.18, 14), (.24, -14), (.30, 14), (.36, 0)]); l.k('Chest', rx=[(.40, 0), (.55, 38), (.66, 34), (.8, 0)]); l.k('Head', rx=[(.4, 0), (.55, 20), (.8, 0)]); sink(l, .62, 1, 2.6); l.k('Bob', ry=[(.6, 0), (1, 720)])


# ------------------------------------------------------------------ 101: Smoldering Brand
@hold('Brand', long_=True)
def _(self, H, x):
    s = self.s; s.paint('iron', 'metal', C(.34, .30, .34)); flames(s); t = self.pole(H, .30, 1.62, .030, knots=False)
    with s.at((t[0], t[1] + .02, t[2])):
        s.ringtube((0, .16, 0), .17, .040, 'hot', n=14, k=5); s.ringtube((0, .16, 0), .17, .052, 'flame', n=14, k=4, arc=350)
        for i in range(5):
            a = i * math.tau / 5; s.spike((math.sin(a) * .05, .16 + math.cos(a) * .05, 0), (math.sin(a) * .15, .16 + math.cos(a) * .15, 0), .040, 'hot', n=4, steps=1)


@star(101, 'Smoldering Brand', tall=2.2, does='stay', voice='Biped', pitch=.85)
def smith(b):
    b = figure('Spell_101', species='Badger', build='Stout', skin=[.36, .33, .36], belly=[.92, .88, .82], mark=[.14, .12, .15], hair=[.9, .88, .84], outfit='Vest', main=[.42, .22, .13], second=[.72, .64, .56], trim=[.86, .60, .24], hat='Kerchief', hatColor=[.78, .16, .10], right='Brand', left='Hammer', beard='Full', gem=[1, .6, .15], eyes=[1, .8, .3], brows=12)
    t = b.held('R'); b.shed('flames', 'HandR', t, 'arrive show idle attack strike', r=.10, k=.62, rate=24); b.shed('embers', 'HandR', t, 'show idle attack strike', r=.12, rate=14); b.shed('sparks', 'HandR', t, 'show', (.16, .19), r=.05, k=1.3, rate=420); b.shed('sparks', 'HandR', t, 'show', (.28, .31), r=.05, k=1.5, rate=480); b.shed('sparks', 'HandR', t, 'show', (.40, .43), r=.05, k=1.9, rate=600)
    b.shed('smoke', 'HandR', t, 'show idle', r=.08, k=.6, rate=6); b.shed('flames', 'HandR', t, 'show attack', (.50, .92), r=.18, k=1.2, rate=60); return b


@shot(101)
def _(s):
    flames(s); s.paint('iron', 'metal', C(.34, .30, .34)); s.tube([(0, 0, .55), (0, 0, -.10)], [.030, .030], 'iron', n=6)
    with s.at((0, 0, -.28), euler(90, 0, 0)):
        s.ringtube((0, 0, 0), .20, .050, 'flame', n=14, k=5, rot=(90, 0, 0)); [s.spike((math.sin(i * math.tau / 5) * .04, 0, math.cos(i * math.tau / 5) * .04), (math.sin(i * math.tau / 5) * .19, 0, math.cos(i * math.tau / 5) * .19), .045, 'hot', n=4, steps=1) for i in range(5)]


@moves(101)
def _(m):
    a = enter(m, 'rise'); a.k('ArmL', rx=[(0, -150), (.6, -140), (.86, 0)]); a.k('Head', rx=[(0, 16), (.7, -14), (1, 0)])
    s = m.show                           # three blows on the glowing brand, a look at it, and it's swung alight round his head
    s.k('ArmR', rx=[(0, 0), (.08, -62), (.46, -62), (.56, -150), (.86, -150), (1, -30)], rz=[(0, 0), (.08, -30), (.46, -30), (.56, 10), (1, 0)]); s.k('ForeR', rx=[(0, 0), (.08, -34), (.46, -34), (.56, -10), (1, -10)]); s.grip('R', on=None, rx=[(0, 0), (.08, 58), (.46, 58), (.54, 86), (.84, 86), (.94, 0), (1, 0)], ry=[(.54, 0), (.86, 1440), (1, 1440)], rz=[(0, 0), (.08, -24), (.46, -24), (.54, 0), (1, 0)])
    s.k('ArmL', rx=[(0, 0), (.10, -170), (.14, -176), (.165, -66), (.22, -170), (.26, -176), (.285, -66), (.34, -178), (.38, -186), (.405, -62), (.48, -20), (.56, -60), (.86, -60), (1, 0)], ry=[(.08, 0), (.12, 26), (.44, 26), (.52, 0)]); s.k('Chest', rx=[(0, 0), (.13, -6), (.165, 15), (.25, -6), (.285, 16), (.37, -12), (.405, 22), (.50, 0), (.60, -8), (1, 0)]); s.k('Head', rx=[(.10, 0), (.165, 12), (.44, 8), (.50, 0)])
    roar(s, .60, .16, jaw=30); s.foot('L', [(.50, (0, 0, 0)), (.55, (0, .14, .15)), (.60, (-.05, 0, .24)), (.90, (-.05, 0, .24)), (1, (0, 0, 0))]); s.k('Hips', y=[(.5, 0), (.62, -.07), (.9, -.07), (1, 0)])
    i = m.idle; breathe(i, 2, 1.6); i.k('ArmL', rx=[(0, -10), (.25, -34), (.5, -10), (.75, -34), (1, -10)]); i.k('ArmR', rx=-30); i.grip('R', on=None, rx=6)
    t = m.attack; hurl(t, 'R', .5, .34, 34); t.grip('R', on='HandR' if False else None, rx=[(0, 0), (.30, -40), (.44, -110), (.52, 80), (.72, 60), (1, 6)]); t.foot('L', [(.30, (0, 0, 0)), (.40, (0, .22, .2)), (.48, (0, 0, .36)), (.8, (0, 0, .36)), (.95, (0, 0, 0))]); t.k('Jaw', rx=[(.42, 0), (.5, 30), (.68, 26), (.8, 0)])
    k = m.strike; k.k('ArmL', rx=[(0, 0), (.2, -160), (.5, -160), (.9, 0)]); hop(k, .16, .44, .22); k.k('Jaw', rx=[(.1, 0), (.25, 26), (.6, 20), (.8, 0)])
    l = away(m, 'sink', .5); l = m.leave; l.k('ArmL', rx=[(0, 0), (.14, -160), (.34, -160), (.5, 0)], rz=[(.14, 0), (.19, 20), (.25, -20), (.31, 20), (.37, 0)]); l.k('Chest', rx=[(.34, 0), (.46, 26), (.60, 0)]); l.grip('R', on=None, rx=0)


# ------------------------------------------------------------------ 104: Cinder Rain
@star(104, 'Cinder Rain', tall=2.9, does='stay', voice='Beast', pitch=.62, see=1)
def volcano(b):
    b.coat('Tortoise', skin=[.52, .36, .30], belly=[.86, .56, .34], mark=[.24, .16, .16], eyes=[1, .75, .2], brows=16); flames(b); b.paint('rock', 'stone', C(.33, .25, .27), crack=5.); b.paint('rock2', 'stone', C(.22, .17, .20), crack=4.); b.paint('lava', 'glow', C(1, .42, .08), hot=C(1, .86, .35), cool=C(.86, .14, .04))
    b.quad(H=.92, L=1.65, G=.50, neck=(.22, .40), nr=(.50, .40, .36), k=1.15, legs=(.21, .19, .17, .165), foot='pad', r=.17, stance=1.35, haunch=False, tuck=.7, digi=.3, shape=[(.52, 0, .5, .4, .5), (.40, 0, .9, .8, .8), (.0, 0, 1.0, .9, .9), (-.36, 0, .92, .84, .84), (-.52, 0, .5, .5, .5)])
    b.j('Cone', 'Chest', (0, 1.20, .05)); up = lambda p: [('Chest', 1.0)] if p[1] < 1.35 else [('Cone', min(1., (p[1] - 1.35) / .25)), ('Chest', 1 - min(1., (p[1] - 1.35) / .25))]
    b.s.loft([((0, .78, .02), .98, 1.12), ((0, .92, .02), 1.04, 1.18), ((0, 1.12, .03), .92, 1.04), ((0, 1.40, .04), .66, .74), ((0, 1.76, .05), .44, .48), ((0, 2.12, .05), .29, .31), ((0, 2.20, .05), .27, .29), ((0, 2.10, .05), .19, .20)], 'rock', n=14, bone=up, shape=lambda p: p * np.array([1 + .05 * math.sin(p[1] * 9 + p[0] * 7), 1, 1 + .05 * math.cos(p[1] * 8 + p[2] * 6)])) if False else b.s.loft([((0, .78, .02), .98, 1.12), ((0, .92, .02), 1.04, 1.18), ((0, 1.12, .03), .92, 1.04), ((0, 1.40, .04), .66, .74), ((0, 1.76, .05), .44, .48), ((0, 2.12, .05), .29, .31), ((0, 2.20, .05), .27, .29), ((0, 2.10, .05), .19, .20)], 'rock', n=14, bone=up)
    b.s.blob((0, 2.11, .05), (.21, .045, .22), 'hot', n=10, k=3, bone='Cone')
    for i in range(7):                  # lava down its sides, in runs that fork
        a = i * math.tau / 7 + .3; R = lambda y: float(np.interp(y, [.9, 1.12, 1.40, 1.76, 2.12, 2.2], [1.06, .96, .70, .46, .30, .285])); P = [(math.sin(a + .10 * math.sin(y * 7 + i)) * R(y) * .985, y, .04 + math.cos(a + .10 * math.sin(y * 7 + i)) * R(y) * 1.08) for y in np.linspace(2.20, 1.0 + .16 * (i % 3), 6)]; b.s.tube(P, [.040, .050, .046, .055, .045, .06], 'lava', n=5, bone=up, flat=(1.2, .7))
    for i in range(9):                  # crags round the rim of its shell
        a = i * math.tau / 9 + .2; p = np.array([math.sin(a) * .96, .90, .02 + math.cos(a) * 1.08]); b.s.spike(p, p * [1.16, 1, 1.14] + [0, .14 + .08 * (i % 2), 0], .13, 'rock2', n=5, steps=1, bone='Chest')
    b.tail([(0, .86, .84), (0, .74, 1.06), (0, .60, 1.26)], [.15, .10, .03], 'skin', joints=2)
    b.mark('mouth', 'Cone', (0, 2.25, .05)); c = (0, 2.16, .05); b.shed('smoke', 'Cone', c, 'arrive show idle attack strike leave', way=(0, 1, 0), cone=14, r=.14, k=1.2, rate=11); b.shed('embers', 'Cone', c, 'show idle attack strike', way=(0, 1, 0), cone=30, r=.14, rate=20, speed=(1, 2.6))
    b.shed('flames', 'Cone', c, 'show', (.50, .80), way=(0, 1, 0), cone=16, r=.16, k=1.7, rate=90, speed=(2.2, 4.5)); b.shed('sparks', 'Cone', c, 'show', (.50, .78), way=(0, 1, 0), cone=38, r=.12, k=1.7, rate=130); b.shed('flames', 'Cone', c, 'attack', (.47, 1), way=(0, 1, 0), cone=14, r=.16, k=1.7, rate=90, speed=(2.4, 5.)); b.shed('sparks', 'Cone', c, 'attack', (.47, .8), way=(0, 1, 0), cone=32, r=.12, k=1.8, rate=140); b.shed('dust', 'Hips', (0, .08, 0), 'show', (.22, .34), r=.8, k=1.2, rate=60)
    return b


@shot(104)
def _(s):
    flames(s); s.paint('rock', 'stone', C(.26, .19, .20), crack=4.); s.blob((0, 0, 0), (.20, .19, .24), 'rock', n=7, k=4, shape=lambda p: p * (1 + .16 * math.sin(p[0] * 23 + p[1] * 17)))
    for i in range(6):
        a = i * math.tau / 6; s.spike((math.sin(a) * .15, math.cos(a) * .15, .05), (math.sin(a) * .20, math.cos(a) * .20, .62 + .14 * (i % 2)), .085, 'flame', n=5, steps=2)
    s.blob((0, 0, -.13), (.15, .15, .13), 'hot', n=7, k=3)


@moves(104)
def _(m):
    a = enter(m, 'rise'); a.k('Head', rx=[(0, 30), (.6, 30), (.85, -14), (1, 0)]); a.k('Neck', z=[(0, -.3), (.6, -.3), (.85, .04), (1, 0)])
    s = m.show; gait(s.during(0, .20), 1, .30, .16, 'walk', env=[(0, 0), (.2, 1), (.8, 1), (1, 0)], dip=.02); stomp(s, 'FL', .25, .34, (0, 0, .06)); stomp(s, 'FR', .33, .34, (0, 0, .06)); s.during(.34, .52).w('Cone', env=[(0, 0), (1, 1)], x=(.022, 11), z=(.018, 9)); s.k('Cone', sy=[(.30, 1), (.40, .92), (.48, .84), (.53, 1.20), (.60, 1.08), (.76, 1.12), (.84, 1)], sx=[(.30, 1), (.48, 1.12), (.53, .92), (.76, .98), (.84, 1)])
    roar(s, .60, .24, up=30, jaw=34); s.k('Hips', rx=[(.44, 0), (.50, 4), (.55, -7), (.74, -6), (.84, 0)]); shakeoff(s, .84, .98, 9, 3)
    i = m.idle; breathe(i, 2, 1.2); i.w('Cone', sy=(.03, 2, 0)); i.w('Tail', ry=(14, 1))
    t = m.attack; t.k('Bob', y=[(0, 0), (.34, -.12), (.46, -.14), (.52, .12), (.62, 0)]); t.air([(.45, 0), (.50, .6), (.58, 0)]); t.k('Cone', sy=[(0, 1), (.36, .82), (.46, .76), (.51, 1.28), (.64, 1.10), (.9, 1.08), (1, 1)], sx=[(0, 1), (.46, 1.16), (.51, .90), (.7, .97), (1, 1)]); t.during(.10, .46).w('Cone', env=[(0, 0), (1, 1)], x=(.03, 9), z=(.02, 7)); t.k('Head', rx=[(0, 0), (.40, 26), (.52, -26), (.9, -20), (1, 0)]); t.k('Jaw', rx=[(.44, 0), (.52, 32), (.9, 26), (1, 0)]); t.k('Hips', rx=[(.1, 0), (.42, 7), (.52, -8), (.9, -5), (1, 0)])
    k = m.strike; k.w('Cone', env=[(0, 1), (1, 0)], x=(.02, 8), sy=(.05, 3)); roar(k, .4, .3, up=20, jaw=26); breathe(k, 1)
    l = away(m, 'sink', .42); l = m.leave; roar(l, .20, .16, up=22, jaw=32); l.k('Neck', z=[(.36, 0), (.52, -.34), (1, -.34)]); l.k('Head', rx=[(.4, 0), (.55, 24), (1, 24)])


# ------------------------------------------------------------------ 108: Stoke the Embers
@star(108, 'Stoke the Embers', tall=2.2, does='stay', voice='Deep', pitch=1.1, see=1)
def toad(b):
    b.coat('Toad', skin=[.44, .16, .16], belly=[1, .66, .30], mark=[.95, .42, .12], eyes=[1, .85, .3]); flames(b); b.paint('brass', 'metal', C(.90, .64, .26)); b.paint('hide', 'leather', C(.40, .22, .14)); b.paint('lava', 'glow', C(1, .46, .10), hot=C(1, .9, .4), cool=C(.88, .18, .05))
    b.trunk([(.72, .56, .16, .16, .16), (.60, .60, .40, .30, .34), (.30, .70, .62, .44, .48), (-.02, .80, .66, .50, .52), (-.30, .90, .56, .44, .44), (-.46, .96, .36, .30, .30)], 'skin', (0, .66, .34), (0, .84, -.20), n=13)
    b.j('Throat', 'Chest', (0, .72, -.42)); b.s.blob((0, .66, -.42), (.42, .36, .32), 'belly', n=12, k=6, bone='Throat'); put = b.head((0, 1.08, -.40), (-6, 0, 0), 1.75)
    if 'Neck' not in b.s.bones and 'Head' not in b.s.bones:
        b.j('Head', 'Chest', (0, 1.08, -.40)); b.s.bones['Jaw'] = ('Head', b.s.bones['Jaw'][1]); b.s.bones = {k: b.s.bones[k] for k in sorted(b.s.bones, key=lambda k: k == 'Jaw')}
    for side, x in SIDES:
        b.leg('F', side, [(.44, .78, -.30), (.58, .46, -.26), (.52, .16, -.40), (.52, .06, -.42)], [.15, .12, .085, .08], 'skin', foot='paw', r=.12, toes=4); b.leg('B', side, [(.50, .60, .40), (.86, .66, -.02), (.66, .16, .34), (.68, .06, .24)], [.24, .20, .11, .10], 'skin', foot='paw', r=.15, toes=4, haunch=((.62, .52, .26), (.24, .32, .34)))
        for i in range(4):              # glowing warts down its back
            b.s.blob((x * (.31 + .10 * (i % 2)), 1.215 - .075 * i, -.10 + .20 * i), .075 - .008 * i, 'lava', n=7, k=3, bone='Chest' if i < 2 else 'Hips')
    # the bellows it wears on its back: two boards, a pleated bag between them, a nozzle over its head
    b.j('Bellows', 'Chest', (0, 1.28, .30))
    for y, k in ((1.24, 'Chest'), (1.66, 'Bellows')):
        b.s.slab([(-.30, -.36), (.30, -.36), (.34, .20), (.10, .44), (-.10, .44), (-.34, .20)], .05, 'hide', c=(0, y, .14), rot=euler(-90, 0, 0), bone=k); b.s.belt((0, y - .02, .14), .34, .38, .05, .02, 'brass', n=10, bone=k)
    b.s.loft([((0, 1.26, .14), .30, .34), ((0, 1.33, .14), .22, .27), ((0, 1.40, .14), .31, .35), ((0, 1.47, .14), .22, .27), ((0, 1.54, .14), .31, .35), ((0, 1.65, .14), .27, .31)], 'hide', n=10, bone=across([('Chest', -9), ('Bellows', 1.44)], 1, .3))
    b.s.tube([(0, 1.34, -.18), (0, 1.46, -.36), (0, 1.62, -.52)], [.07, .055, .06], 'brass', n=7, bone='Chest'); b.s.lathe([(.06, 0), (.10, .10), (.085, .12)], 'brass', n=8, bone='Chest') if False else None
    nose = (0, 1.66, -.55); b.shed('flames', 'Chest', nose, 'show', (.14, .40), way=(0, .6, -.8), cone=12, r=.04, k=.8, rate=30, speed=(1.4, 2.6)); b.shed('smoke', 'Chest', nose, 'idle show', way=(0, .8, -.6), cone=12, r=.04, k=.5, rate=5)
    m = put((0, .16, -.30)); b.shed('flames', 'Head', m, 'show', (.52, .74), way=(0, .15, -1), cone=20, r=.14, k=1.5, rate=120, speed=(3., 6.), up=.6); b.shed('embers', 'Head', m, 'show attack', (.50, .80), way=(0, .2, -1), cone=30, r=.14, k=1.4, rate=70, speed=(2., 6.)); b.shed('flames', 'Head', m, 'attack', (.49, .86), way=(0, 0, -1), cone=18, r=.16, k=1.7, rate=130, speed=(4., 8.), up=.4); b.shed('dust', 'Hips', (0, .08, 0), 'arrive', (.62, .74), r=.5, k=1.2, rate=110)
    return b


@shot(108)
def _(s):
    flames(s)
    for k, (r, z, mat) in enumerate(((.30, -.10, 'hot'), (.42, .10, 'flame'))):
        s.blob((0, 0, z), (r, r * .8, r * .75), mat, n=10, k=5)
    for i in range(9):
        a = i * math.tau / 9; s.spike((math.sin(a) * .30, math.cos(a) * .24, .12), (math.sin(a) * .42, math.cos(a) * .34, .80 + .22 * (i % 2)), .13, 'flame', n=5, steps=2, curl=(math.sin(a) * .05, math.cos(a) * .05, 0))


@moves(108)
def _(m):
    a = enter(m, 'drop', high=2); a.k('Throat', s=[(0, .8), (.60, .8), (.68, 1.35), (.82, 1)])
    s = m.show                           # the bellows pump, its throat swells and swells, and out it comes
    s.k('Bellows', y=[(0, 0), (.06, .10), (.12, -.20), (.20, .12), (.26, -.22), (.33, .14), (.39, -.24), (.47, .10), (.54, -.24), (.80, -.10), (1, 0)]); s.k('Throat', s=[(0, 1), (.10, 1), (.14, 1.18), (.22, 1.14), (.28, 1.42), (.35, 1.36), (.42, 1.75), (.50, 1.92), (.56, .82), (.72, .78), (.84, 1), (1, 1)]); s.k('Hips', rx=[(.10, 0), (.46, -12), (.54, 8), (.72, 6), (.84, 0)], y=[(.1, 0), (.46, .05), (.54, -.08), (.8, 0)])
    roar(s, .62, .20, up=10, jaw=34, chest=5); s.k('Head', ry=[(.0, 0), (.06, -14), (.12, 0), (.18, 14), (.24, 0)]); hop(s, .86, .96, .30)
    i = m.idle; breathe(i, 2, 1.2); i.w('Throat', s=(.10, 4, 0, .06)); i.w('Bellows', y=(.05, 2))
    t = m.attack; t.k('Bellows', y=[(0, 0), (.30, .16), (.44, .18), (.54, -.24), (.9, -.2), (1, 0)]); t.k('Throat', s=[(0, 1), (.20, 1.4), (.44, 2.0), (.53, .80), (.86, .76), (1, 1)]); spit(t, .5, .32, .34, jaw=36, back=14); t.k('Hips', rx=[(.1, 0), (.44, -15), (.53, 10), (.86, 7), (1, 0)], z=[(.1, 0), (.44, -.14), (.53, .10), (.9, .05), (1, 0)])
    k = m.strike; hop(k, .20, .46, .32); hop(k, .56, .82, .24); k.k('Throat', s=[(0, 1), (.3, 1.3), (.5, 1), (.7, 1.25), (1, 1)])
    l = away(m, 'leap', .42); l = m.leave; roar(l, .20, .14, up=12, jaw=34); l.k('Throat', s=[(0, 1), (.12, 1.5), (.28, .9), (.4, 1)])


# ------------------------------------------------------------------ 109: Wildfire Oath
@star(109, 'Wildfire Oath', tall=2.3, does='stay', voice='Beast', pitch=1.25, see=.92)
def fox(b):
    b.coat('Fox', skin=[1, .46, .12], belly=[1, .92, .78], mark=[.70, .20, .08], hair=[1, .78, .30], eyes=[1, .9, .35], brows=10); flames(b); b.paint('tip', 'fur', C(1, .84, .42)); b.paint('band', 'metal', C(1, .78, .30))
    b.quad(H=.98, L=1.12, G=.235, neck=(.40, .26), nr=(.92, .78, .70), k=.98, legs=(.098, .070, .046, .044), foot='paw', r=.075, hump=.03, tuck=.72)
    for i in range(7):                  # a ruff of flame
        a = math.radians(-105 + 35 * i); b.s.spike((math.sin(a) * .16, 1.22 + .15 * math.cos(a), -.60), (math.sin(a) * .34, 1.20 + .32 * math.cos(a), -.46), .085, 'flame' if i % 2 else 'tip', n=5, steps=2, bone='Neck', curl=(0, 0, -.03))
    for i, (x, h) in enumerate(((-.62, 1.62), (0, 1.98), (.62, 1.62))):
        P = [(x * .12, 1.04, .56), (x * .45, 1.12, .86), (x * .85, h * .86, 1.08), (x, h, .98), (x * .92, h + .30, .78)]; n = 'Tail' + 'ABC'[i]; b.tail(P, [.060, .115, .165, .150, .02], 'skin', joints=3, n=9, steps=10, name=n, loose=(.08, .20, .0005)); e = np.array(P[-1]); top = n + '3'
        for q in range(5):
            a = q * math.tau / 5; c = np.array(P[3]) + [math.sin(a) * .09, 0, math.cos(a) * .09]; b.s.spike(c, e + [math.sin(a) * .15, .10 + .10 * (q % 2), math.cos(a) * .12], .085, 'flame', n=5, steps=2, bone=top)
        b.s.spike(np.array(P[3]) + [0, .05, 0], e + [0, .30, -.03], .11, 'hot', n=6, steps=2, bone=top); b.shed('flames', top, e, 'arrive show idle attack strike leave', r=.12, k=.85, rate=20); b.shed('embers', top, e, 'show attack strike', r=.14, rate=10); b.shed('flames', top, e, 'attack', (.40, .60), r=.16, k=1.4, rate=70)
    for side, x in SIDES:
        b.s.belt((x * .165, .20, -.42 if True else 0), .062, .062, .05, .014, 'band', n=8, bone='FootF' + side); b.shed('embers', 'FootF' + side, (x * .16, .05, -.42), 'show', (.05, .5), r=.08, rate=14)
    b.shed('sparkle', 'Head', b.put((0, .30, -.2)), 'show', (.50, .72), r=.4, rate=26); return b


@shot(109)
def _(s):
    flames(s); s.blob((0, 0, -.06), (.17, .17, .19), 'hot', n=9, k=5)
    for i in range(7):
        a = i * math.tau / 7; s.spike((math.sin(a) * .12, math.cos(a) * .12, -.02), (math.sin(a + .7) * .10, math.cos(a + .7) * .10, .72 + .14 * (i % 2)), .10, 'flame', n=5, steps=3, curl=(math.sin(a) * .10, math.cos(a) * .10, 0))


@moves(109)
def _(m):
    a = enter(m, 'gallop'); a.k('Head', ry=[(.7, 0), (.82, 22), (.92, -10), (1, 0)])
    s = m.show                           # it dances round its own fire, sits back and howls with its tails fanned out
    s.k('Bob', ry=[(0, 0), (.40, 360), (1, 360)], z=[(0, 0), (.05, .25), (.35, .25), (.42, 0)]); gait(s.during(0, .42), 5, .42, .26, 'trot', env=[(0, 0), (.12, 1), (.88, 1), (1, 0)], dip=.06); s.k('Head', rz=[(0, 0), (.1, 14), (.3, -12), (.42, 0)])
    s.k('Hips', rx=[(.44, 0), (.52, -26), (.78, -26), (.88, 0)], y=[(.44, 0), (.52, -.20), (.78, -.20), (.88, 0)]); roar(s, .62, .22, up=44, jaw=24, chest=4)
    for n, f in (('TailA', -1), ('TailB', 0), ('TailC', 1)):
        s.k(n, rz=[(.46, 0), (.56, 26 * -f), (.78, 26 * -f), (.9, 0)], rx=[(.46, 0), (.56, 14), (.78, 14), (.9, 0)]); s.w(n, rz=(7, 5, .1 * f), rx=(5, 4, .2 * f)); m.idle.w(n, rz=(8, 1, .25 * f), rx=(6, 1, .3 + .2 * f)); m.attack.k(n, rx=[(0, 0), (.30, 20), (.46, 34), (.54, -40), (.75, -22), (1, 0)], rz=[(.2, 0), (.44, 22 * -f), (.56, 0)])
    breathe(m.idle, 2, 1.1)
    t = m.attack; hop(t, .30, .56, .42, .16, 0, 360); t.k('Head', rx=[(0, 0), (.26, 18), (.44, 6), (.56, -16), (.8, 0)]); t.k('Jaw', rx=[(.46, 0), (.54, 26), (.74, 0)])
    k = m.strike; hop(k, .14, .40, .30); k.k('Head', rz=[(.4, 0), (.6, 16), (.9, 0)]); k.w('TailB', rx=(12, 2))
    l = away(m, 'gallop', .40); l = m.leave; roar(l, .20, .14, up=26, jaw=24)


# ------------------------------------------------------------------ 110: Molten Behemoth
@star(110, 'Molten Behemoth', tall=3.3, does='stay', voice='Construct', pitch=.6, see=.95)
def behemoth(b):
    b.coat('Rhino', skin=[.27, .20, .22], belly=[1, .50, .16], mark=[.15, .11, .13], horn=[1, .66, .22], eyes=[1, .9, .3], brows=20); flames(b); b.paint('lava', 'glow', C(1, .42, .08), hot=C(1, .88, .38), cool=C(.86, .14, .04)); b.paint('plate', 'stone', C(.30, .22, .24), crack=4.); b.s.paints['skin'] = dict(kind='stone', color=np.array([.27, .20, .22]), crack=5.); b.paint('hornlava', 'glow', C(1, .70, .22), hot=C(1, .97, .7), cool=C(1, .34, .06))
    b.quad(H=1.28, L=1.75, G=.46, neck=(.16, .42), nr=(1.0, .84, .72), k=1.75, legs=(.23, .21, .175, .17), foot='pad', r=.185, hump=.24, stance=1.12, tuck=.9, digi=.7, haunch=True, tilt=(10, 0, 0))
    for i, (z, y, r) in enumerate(((-.62, 1.92, .30), (-.34, 2.02, .36), (-.02, 1.92, .33), (.28, 1.78, .29), (.54, 1.62, .22))):     # slabs of rock along its back, fire between them
        k = 'Chest' if z < .1 else 'Hips'; b.s.box((0, y - .10, z), (r * 1.9, .26, .24), 'plate', rot=(-10 + 12 * i, 0, 0), bevel=.05, taper=(.72, .8), bone=k); b.s.spike((0, y - .02, z + .02), (0, y + .34 - .03 * i, z + .16), .13, 'plate', n=5, steps=1, bone=k)
        for x in (-1, 1):
            b.s.spike((x * r * .72, y - .06, z), (x * r * 1.15, y + .20, z + .12), .10, 'plate', n=5, steps=1, bone=k)
        if i < 4:
            b.s.blob((0, y - .06, z + .14), (r * .92, .11, .10), 'lava', n=9, k=3, bone=k)
    for side, x in SIDES:
        for i in range(4):              # cracks of light over its ribs and shoulders
            z = -.56 + .34 * i; P = [(x * (.41 + .02 * math.sin(i)), 1.62 - .05 * i, z), (x * (.46 - .01 * i), 1.40 - .04 * i, z + .07), (x * (.43 - .01 * i), 1.18 - .03 * i, z + .01), (x * .33, .98, z + .06)]; b.s.tube(P, [.012, .034, .030, .010], 'lava', n=5, bone='Chest' if i < 2 else 'Hips', flat=(1, .6))
        b.s.belt((x * .309, .52, -.62), .20, .20, .16, .035, 'plate', n=8, bone='ShinF' + side) if False else None
        for g, z in (('F', -.66), ('B', .67)):
            b.s.blob((x * .31, .36, z), (.215, .055, .215), 'lava', n=9, k=3, bone='Foot%s%s' % (g, side))
    b.tail([(0, 1.36, .98), (0, 1.10, 1.20), (0, .82, 1.28)], [.11, .075, .05], 'skin', joints=2); b.s.spike((0, .84, 1.26), (0, .58, 1.36), .12, 'plate', n=5, bone='Tail2')
    b.shed('smoke', 'Chest', (0, 2.1, -.1), 'show idle attack strike', r=.35, k=1.1, rate=8); b.shed('embers', 'Chest', (0, 2.0, 0), 'arrive show idle attack strike', r=.55, k=1.1, rate=18); b.shed('flames', 'Chest', (0, 2.05, 0), 'show attack', (.46, .8), r=.45, k=1.4, rate=50); n = b.put((0, .16, -.42)); b.shed('smoke', 'Head', n, 'show idle', (0, .5), way=(0, -.2, -1), cone=18, r=.06, k=.7, rate=9, speed=(1.2, 2.4)); b.shed('flames', 'Head', n, 'show', (.56, .74), way=(0, .1, -1), cone=18, r=.12, k=1.3, rate=80, speed=(3., 5.5))
    b.shed('dust', 'Hips', (0, .08, -.5), 'show', (.24, .36), r=.8, k=1.6, rate=90); b.shed('sparks', 'Hips', (0, .15, -.9), 'attack', (.49, .56), r=.4, k=2.2, rate=700); b.shed('dust', 'Hips', (0, .08, -.8), 'attack', (.49, .62), r=.6, k=2.0, rate=170); b.shed('flames', 'Hips', (0, .1, -.95), 'attack', (.49, .74), r=.5, k=1.6, rate=100); return b


@moves(110)
def _(m):
    a = enter(m, 'rise'); a.k('Head', rx=[(0, 26), (.6, 22), (.82, -16), (1, 0)]); shakeoff(a, .76, 1, 10, 3)
    s = m.show; s.k('Head', rx=[(0, 0), (.06, 20), (.16, 20), (.22, 0)]); [s.foot('FR', [(u, (0, 0, 0)), (u + .03, (0, .26, .20)), (u + .055, (0, .04, .16)), (u + .09, (0, 0, -.16)), (u + .11, (0, 0, 0))], [(u, 0), (u + .03, 30), (u + .06, 0)]) for u in (.02, .125)]; stomp(s, 'FL', .27, .55, (0, 0, .1)); stomp(s, 'FR', .34, .55, (0, 0, .1))
    s.k('Head', ry=[(.24, 0), (.30, 12), (.37, -12), (.43, 0)]); roar(s, .64, .24, up=30, jaw=30); rear(s, .76, .94, 26, -.10)
    i = m.idle; breathe(i, 2, 1.6); i.foot('FR', [(0, (0, 0, 0)), (.18, (0, .20, .16)), (.30, (0, .03, .12)), (.46, (0, 0, -.14)), (.58, (0, 0, 0)), (1, (0, 0, 0))]); i.w('Tail', ry=(16, 2))
    t = m.attack; rear(t, .06, .50, 40, -.14); t.k('Hips', rx=[(.44, 0), (.50, 9), (.62, 7), (.80, 0)], y=[(.46, 0), (.51, -.16), (.64, -.12), (.82, 0)]); t.k('Head', rx=[(.05, 0), (.30, -22), (.46, -10), (.51, 30), (.66, 24), (.86, 0)]); t.k('Jaw', rx=[(.20, 0), (.30, 26), (.44, 24), (.5, 0)])
    k = m.strike; roar(k, .42, .34, up=22, jaw=28); breathe(k, 1)
    l = away(m, 'sink', .40); l = m.leave; roar(l, .20, .16, up=20, jaw=28); shakeoff(l, .30, .44, 10, 2)


@shot(110)
def _(s):
    flames(s); s.paint('rock', 'stone', C(.26, .19, .20), crack=4.); s.paint('lava', 'glow', C(1, .42, .08), hot=C(1, .88, .38), cool=C(.86, .14, .04))
    for i, (x, z, h) in enumerate(((0, -.28, .62), (-.20, -.02, .46), (.20, .06, .50), (0, .28, .38), (-.12, .46, .24), (.14, .48, .22))):       # rock thrown up out of the ground as it runs, fire behind it
        s.spike((x, -.22, z), (x * 1.3, h - .10, z - .14), .15, 'rock', n=5, steps=2); s.spike((x * .8, -.18, z + .10), (x, h * .8, z + .12), .10, 'flame', n=5, steps=2)
    s.blob((0, -.20, .08), (.30, .07, .52), 'lava', n=9, k=3)


# ------------------------------------------------------------------ 230: Phoenix Ascendant
@star(230, 'Phoenix Ascendant', tall=3.5, does='passing', voice='Spirit', pitch=1.15, see=.92)
def phoenix(b):
    b.coat('Eagle', skin=[.95, .34, .08], belly=[1, .72, .22], mark=[.62, .08, .10], hair=[1, .5, .2], eyes=[.7, .95, 1], brows=14); flames(b); b.paint('quillA', 'leaf', C(1, .74, .22), color2=C(1, .30, .16), veins=False); b.paint('quillB', 'leaf', C(.96, .36, .14), color2=C(.72, .12, .30), veins=False); b.paint('covert', 'leaf', C(1, .88, .46), color2=C(1, .58, .18), veins=False); b.paint('eyeA', 'gem', C(.35, .85, 1)); b.paint('band', 'metal', C(1, .84, .42))
    b.trunk([(.50, 1.30, .06, .06, .06), (.38, 1.31, .15, .14, .14), (.12, 1.35, .24, .22, .23), (-.14, 1.43, .28, .25, .27), (-.34, 1.54, .22, .21, .22), (-.44, 1.63, .13, .13, .13)], 'skin', (0, 1.32, .22), (0, 1.42, -.12), n=13)
    b.neck([(0, 1.52, -.28), (0, 1.78, -.46), (0, 2.02, -.44), (0, 2.20, -.52)], [.21, .165, .13, .125], 'skin', names=('Neck', 'Neck2'), steps=9); put = b.head((0, 2.22, -.52), (4, 0, 0), .86)
    for side, x in SIDES:
        b.feathered(side, (.17, 1.56, -.16), 1.75, .74, ('skin', ['quillA', 'quillB'], 'covert'), rows=(12, 10), arm=.072); b.leg('', side, [(.13, 1.26, .05), (.14, 1.02, -.07), (.14, .78, .04), (.14, .62, .02)], [.10, .080, .040, .034], 'skin', foot='talon', r=.058, pad='band', parent='Hips')
        b.shed('flames', 'Wing3' + side, (x * 1.55, 1.50, .06), 'arrive show idle attack strike leave', r=.30, k=.8, rate=24); b.shed('sparkle', 'Wing2' + side, (x * 1.0, 1.50, .1), 'arrive show idle attack strike leave', r=.4, rate=10)
    for i in range(5):                  # its train: five long plumes, each with an eye of blue
        f = (i - 2) / 2; P = [(f * .06, 1.30, .46), (f * .30, 1.22, .92), (f * .62, .98, 1.40), (f * .86, .96, 1.86 - .12 * abs(f))]; n = 'Plume' + 'ABCDE'[i]; b.tail(P, [.030, .026, .022, .012], 'band', joints=3, n=5, steps=8, name=n, loose=(.06, .16, .0004)); e = np.array(P[-1])
        for q in range(6):
            u = .30 + .115 * q; p = curve([(j / 3, np.array(v)) for j, v in enumerate(P)], u); w = .10 + .05 * math.sin(q); jn = n + ('' if u < .34 else '2' if u < .67 else '3'); [b.s.slab([(0, 0), (.05, .06), (.03, .26 + w), (0, .32 + w), (-.03, .24 + w)], .010, 'quillA' if (q + i) % 2 else 'quillB', c=p, rot=euler(74, 0, 0) @ euler(0, 0, z), bone=jn) for z in (-34, 34)]
        b.s.slab([(0, -.10), (.13, .06), (.12, .22), (0, .38), (-.12, .22), (-.13, .06)], .014, 'quillA', c=e, rot=euler(80, 0, 0), bone=n + '3', bulge=.01); b.s.blob(e + [0, .022, .10], (.055, .018, .070), 'eyeA', n=8, k=3, bone=n + '3'); b.shed('embers', n + '3', e + [0, 0, .1], 'arrive show idle attack strike leave', r=.08, rate=8)
    for i in range(9):                  # a collar of flame
        a = i * math.tau / 9; b.s.spike((math.sin(a) * .12, 2.06 + .05 * math.cos(a), -.46 + .02 * math.cos(a)), (math.sin(a) * .25, 1.86 + .02 * (i % 2), -.44 + math.cos(a) * .12), .055, 'flame' if i % 2 else 'hot', n=4, steps=2, bone='Neck2', curl=(math.sin(a) * .03, 0, 0))
    for i in range(3):                  # three crest plumes
        x = (i - 1) * .07; b.s.tube([put((x, .48, .02)), put((x * 1.8, .72, .12)), put((x * 2.6, .90, .30))], [.016, .012, .008], 'band', n=4, bone='Head'); b.s.gem(put((x * 2.6, .92, .30)), .05, .12, 'eyeA' if i == 1 else 'hot', n=5, bone='Head')
    b.shed('glow', 'Chest', (0, 1.45, -.1), 'show attack', (.42, 1), r=.1, k=1.7, rate=9); b.shed('flames', 'Chest', (0, 1.45, 0), 'attack strike', (.5, 1), r=.5, k=1.5, rate=100, life=(.3, .6)); b.shed('embers', 'Chest', (0, 1.4, 0), 'show', (.48, .8), r=.9, k=1.4, rate=70); b.shed('feathers', 'Hips', (0, 1.4, .2), 'show attack strike', r=.7, k=.8, rate=7, colour=((1, .5, .15), (1, .85, .4))); return b


@moves(230)
def _(m):
    a = m.arrive                         # it's born: a ball of its own wings, turning up out of the fire, thrown open
    grow(a, 0, .42); a.k('Bob', y=[(0, -.9), (.55, .55), (.72, .95), (1, .70)], ry=[(0, -900), (.60, 0), (1, 0)]); a.both('Wing*', ry=[(0, -78), (.52, -78), (.70, 14), (1, 0)], rz=[(0, 16), (.52, 14), (.70, 44), (.86, -4), (1, 6)]); a.both('Wing2*', ry=[(0, -70), (.52, -70), (.70, 6), (1, 0)]); a.k('Neck', rx=[(0, 46), (.50, 46), (.72, -18), (1, 0)]); a.k('Head', rx=[(0, 40), (.50, 40), (.74, -16), (1, 0)])
    s = m.show; s.k('Bob', y=[(0, .70), (.12, .55), (.34, 1.35), (.44, 1.2), (.60, 1.5), (.84, 1.45), (1, .8)], rx=[(0, 0), (.14, -12), (.34, 4), (.52, -16), (.80, -18), (1, 0)], ry=[(.04, 0), (.40, -360), (1, -360)]); flap(s.during(0, .46), 6, amp=44, mid=10, bob=.07); s.both('Wing*', rz=[(.46, 0), (.54, 42), (.84, 38), (1, 0)], ry=[(.46, 0), (.56, -14), (.84, -14), (1, 0)]); flap(s.during(.56, .96), 7, amp=8, mid=0, env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], bob=0); roar(s, .60, .24, up=24, jaw=28); s.both('Leg*', rx=[(0, 20), (.5, 30), (.6, -18), (.9, -10), (1, 20)])
    i = m.idle; i.k('Bob', y=.8); flap(i, 2, amp=30, mid=12, bob=.12); i.w('Neck', rx=(4, 2, .3)); i.w('Head', ry=(8, 1)); i.both('Leg*', rx=24)
    t = m.attack; t.k('Bob', y=[(0, .8), (.16, .5), (.42, 2.2), (.52, 2.1), (.86, .30), (1, .30)], rx=[(0, 0), (.14, 12), (.36, -34), (.54, 24), (.86, 30), (1, 12)], rz=[(.50, 0), (.80, -360), (1, -360)]); flap(t.during(0, .46), 4, amp=48, mid=8, bob=0); t.both('Wing*', ry=[(.46, 0), (.58, 44), (.92, 40), (1, 10)], rz=[(.46, 0), (.60, 0), (1, 6)]); t.both('Leg*', rx=[(0, 24), (.5, 70), (1, 70)]); t.k('Neck', rx=[(.44, 0), (.60, 24), (.9, 20), (1, 6)]); t.k('Jaw', rx=[(.5, 0), (.6, 26), (1, 24)])
    k = m.strike; k.k('Bob', y=[(0, .30), (.5, 1.6), (1, 1.4)], rx=[(0, 12), (.4, -22), (1, 0)]); flap(k, 3, amp=46, mid=12, bob=0); k.both('Leg*', rx=[(0, 70), (1, 30)])
    l = m.leave; l.k('Bob', y=[(0, 1.4), (.3, 1.1), (1, 8.5)], ry=[(.30, 0), (1, 900)], rx=[(0, 0), (.3, 6), (.5, -20), (1, -30)]); flap(l, 5, amp=46, mid=12, bob=0); roar(l, .22, .14, up=20, jaw=28); shrink(l, .74, 1); l.both('Leg*', rx=30)
