"""Death's creatures."""
from performance import *          # noqa: F401,F403  (the moves)
from spellkit import *             # noqa: F401,F403  (the workshop)

SOUL, BONE, GRAVE, PLUM = C(.45, 1, .72), C(.90, .87, .76), C(.17, .15, .22), C(.38, .22, .44)


def grave(b):
    b.paint('soul', 'glow', SOUL, hot=C(.92, 1, .95), cool=C(.10, .60, .46)); b.paint('bone', 'plain', BONE, brush=.12, edge=.5); b.paint('dark', 'plain', C(.08, .07, .11)); b.paint('iron', 'metal', C(.40, .42, .50)); b.paint('gold', 'metal', C(.92, .74, .32)); b.paint('shroud', 'cloth', C(.24, .20, .32)); b.paint('glim', 'glow', C(.72, .40, 1), hot=C(1, .9, 1), cool=C(.34, .10, .62))


# ------------------------------------------------------------------ 148: Shade Siphon
@star(148, 'Shade Siphon', tall=3.0, does='stay', voice='Beast', pitch=1.0, see=.98)
def shade(b):
    b.coat('Bat', skin=[.30, .22, .42], belly=[.62, .50, .72], mark=[.16, .11, .24], hair=[.44, .34, .58], eyes=[.55, 1, .7], brows=16); grave(b); b.paint('web', 'leather', C(.46, .22, .46)); b.s.flies = True
    b.j('Hips', 'Bob', (0, 1.24, 0)); b.j('Chest', 'Hips', (0, 1.48, 0)); b.s.loft([((0, .98, .05), .10, .10), ((0, 1.10, .03), .20, .19), ((0, 1.32, 0), .27, .25), ((0, 1.58, -.02), .30, .27), ((0, 1.78, -.03), .23, .21), ((0, 1.90, -.04), .14, .14)], 'skin', n=12, bone=across([('Hips', -9), ('Chest', 1.40)], 1, .3)); b.s.blob((0, 1.78, -.05), (.30, .15, .27), 'hair', n=11, k=4, bone='Chest'); b.j('Head', 'Chest', (0, 1.90, -.05)); b.put = b.head((0, 1.92, -.06), (0, 0, 0), 1.45)
    for side, x in SIDES:
        b.skinned(side, (.20, 1.72, .06), 1.72, 1.05, ('skin', 'web'), rise=.62, back=.12, fingers=5, r=.045, ragged=.10); b.leg('', side, [(.12, 1.06, .03), (.15, .86, -.06), (.14, .70, .06), (.14, .60, .03)], [.075, .050, .028, .026], 'skin', foot='talon', r=.040, parent='Hips'); b.shed('smoke', 'Wing3' + side, (x * 1.6, 1.7, .1), 'arrive show idle attack strike leave', r=.35, k=1., rate=8, colour=((.20, .14, .28), (.42, .28, .52)))
    n = b.put((0, .15, -.34)); b.shed('souls', 'Head', n, 'show', (.56, .82), way=(0, .2, -1), cone=30, r=.2, k=1.1, rate=30, speed=(1., 3.)); b.shed('swirls', 'Head', n, 'attack', (.44, .92), r=.1, k=1.3, rate=26, colour=((.4, 1, .7), (.8, .5, 1))); b.shed('souls', 'Chest', (0, 1.5, -.3), 'attack strike', r=.6, k=1.2, rate=26); b.shed('eyes', 'Chest', (0, 1.6, .3), 'show', (.10, .50), r=1.2, k=.9, rate=9, colour=((.5, 1, .7), (.8, 1, .9))); b.shed('smoke', 'Hips', (0, 1.0, 0), 'arrive show idle attack strike leave', r=.5, k=1.4, rate=12, colour=((.20, .14, .28), (.40, .26, .50))); return b


@moves(148)
def _(m):
    wrap = lambda c, ks: (c.both('Wing*', ry=[(t, -58 * v) for t, v in ks], rz=[(t, -26 * v) for t, v in ks]), c.both('Wing2*', ry=[(t, -74 * v) for t, v in ks]), c.both('Wing3*', ry=[(t, -40 * v) for t, v in ks]))
    a = m.arrive; a.k('Bob', y=[(0, 5.5), (.50, .4), (.70, .0), (1, .10)], rz=[(0, 180), (.30, 180), (.60, 0), (1, 0)]); wrap(a, [(0, 1), (.62, 1), (.80, -.2), (1, 0)]); a.k('Head', rx=[(.4, 30), (.78, -14), (1, 0)])
    s = m.show; s.w('Bob', y=(.07, 3, 0, .10)); wrap(s, [(0, 0), (.10, 1), (.46, 1), (.56, -.25), (.86, -.15), (1, 0)]); s.k('Head', ry=[(.10, 0), (.18, 36), (.28, -36), (.38, 0)], rx=[(.08, 0), (.14, 18), (.44, 24), (.56, -16), (.84, -10), (.95, 0)]); s.k('Bob', ry=[(.10, 0), (.48, 720), (1, 720)], y=[(.40, 0), (.50, -.20), (.60, .35), (.86, .3), (.97, 0)]); roar(s, .68, .24, up=6, jaw=34, chest=4); flap(s.during(.56, .90), 4, amp=16, mid=8, env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], bob=.04)
    i = m.idle; i.k('Bob', y=.14); flap(i, 2, amp=24, mid=10, bob=.09); i.w('Head', ry=(10, 1), rz=(6, 1, .25)); i.both('Leg*', rx=14)
    t = m.attack; t.k('Bob', y=[(0, .14), (.40, .5), (.52, .2), (1, .14)]); flap(t.during(0, .42), 3, amp=30, mid=16, bob=0); t.both('Wing*', rz=[(.40, 0), (.48, 34), (.90, 26), (1, 0)], ry=[(.40, 0), (.50, -34), (.90, -28), (1, 0)]); spit(t, .5, .30, .42, jaw=40, back=14); t.during(.5, .92).w('Chest', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], sx=(.05, 5), sz=(.05, 5)); t.both('Leg*', rx=[(0, 14), (.5, 40), (.9, 34), (1, 14)])
    k = m.strike; k.k('Bob', y=.14); flap(k, 2, amp=24, mid=10, bob=.05); k.k('Chest', s=[(0, 1), (.3, 1.16), (.8, 1.10), (1, 1)]); k.k('Head', rx=[(0, 0), (.25, -14), (.6, -8), (1, 0)])
    l = m.leave; wrap(l, [(0, 0), (.14, 0), (.34, 1), (1, 1)]); l.k('Head', rx=[(.10, 0), (.24, 20), (1, 24)]); l.k('Bob', y=[(0, .14), (.36, .2), (1, 1.4)], ry=[(.30, 0), (1, 1440)]); shrink(l, .44, 1)


# ------------------------------------------------------------------ 149: Grave Ghast
@star(149, 'Grave Ghast', tall=3.1, does='charge', voice='Spirit', pitch=.75, see=.98)
def ghast(b):
    b = figure('Spell_149', species='Hollow', build='Hulking', skin=[.10, .10, .16], belly=[.12, .12, .18], main=[.30, .36, .42], second=[.20, .24, .30], trim=[.46, .56, .58], outfit='Robe', hat='Hood', hatColor=[.24, .30, .36], ghost=True, ghostly=[.55, .95, .85], cape=True, extra=[.18, .22, .28], right='None', left='None', eyes=[.5, 1, .75], glowEyes=True, gem=[.4, 1, .7])
    s = b.s; grave(s)
    for side, x in SIDES:               # long claws of bone, and the chain of its grave trailing off its wrists
        h = b.at('Hand' + side) + [0, -.06, -.04]; [s.spike(h + [x * .03 * (i - 1.5), -.02, -.04], h + [x * .06 * (i - 1.5), -.30, -.20 - .03 * (i % 2)], .026, 'bone', n=5, steps=2, curl=(0, .04, -.05), bone='Hand' + side) for i in range(4)]; s.belt(h + [0, .10, .03], .085, .085, .06, .016, 'iron', n=8, bone='Hand' + side)
        P = [h + [x * .08, .08, .06], h + [x * .16, -.22, .16], h + [x * .20, -.55, .30], h + [x * .16, -.86, .52]]; b.tail(P, [.012, .012, .012, .010], 'iron', joints=3, n=4, steps=6, root='Hand' + side, name='Chain' + side, loose=(.05, .10, .006)); Q = bend([np.array(p) for p in P], 9); [s.ringtube(q, .042, .012, 'iron', n=7, k=3, rot=(0, 90 * (i % 2), 0), bone='Chain' + side + ('' if i < 3 else '2' if i < 6 else '3')) for i, q in enumerate(Q[1:])]
    s.box((0, .56, .40), (.50, .74, .13), 'stone' if 'stone' in s.paints else 'iron', bevel=.05, bone='Hips') if False else None; c = b.at('Chest') + [0, .18, -.30]; b.shed('souls', 'Chest', c, 'arrive show idle attack strike leave', r=.35, k=.9, rate=9); b.shed('mist', 'Tail', b.at('Hips') + [0, -.6, 0], 'arrive show idle attack strike leave', r=.5, k=1.4, rate=16, colour=((.35, .75, .65), (.75, 1, .92))); b.shed('ghosts', 'Chest', c, 'show', (.54, .82), r=.6, k=1.2, rate=22); b.shed('souls', 'Bob', (0, .1, 0), 'attack', (.5, 1), r=.5, k=1.3, rate=60); b.shed('ghosts', 'Bob', (0, .4, -.4), 'strike', (0, .4), r=.7, k=1.5, rate=60); b.shed('dust', 'Bob', (0, .08, 0), 'attack', (.40, .62), r=.4, k=1.2, rate=60, colour=((.30, .30, .34), (.5, .5, .52))); return b


@moves(149)
def _(m):
    H = m.high; a = m.arrive; a.k('Bob', y=[(0, -H * 1.15), (.22, -H * .95), (.40, -H * .66), (.50, -H * .70), (.78, .22), (1, .12)]); a.both('Arm*', rx=[(0, -176), (.50, -166), (.62, -120), (.82, -40), (1, -20)], rz=[(0, 14), (.50, 26), (.8, 30), (1, 10)]); a.k('Head', rx=[(0, 30), (.55, 24), (.80, -12), (1, 0)])
    s = m.show; s.w('Bob', y=(.07, 3, 0, .12)); s.k('Head', rz=[(0, 0), (.08, 24), (.14, 24), (.17, -26), (.30, -26), (.36, 0)], ry=[(.36, 0), (.42, 20), (.46, 0)]); s.k('ArmR', rx=[(0, -20), (.16, -86), (.36, -90), (.46, -20)], ry=[(.1, 0), (.18, 26), (.36, -30), (.46, 0)]); s.k('HandR', rx=[(.16, 0), (.20, 34), (.24, -10), (.28, 34), (.32, -10), (.38, 0)]); s.both('Arm*', rx=[(.44, 0), (.52, 20), (.60, -120), (.86, -110), (1, -20)], rz=[(.44, 0), (.52, -10), (.60, 62), (.86, 56), (1, 10)]); s.k('Chest', rx=[(.44, 0), (.52, 26), (.60, -16), (.86, -12), (.97, 0)]); s.k('Bob', y=[(.44, 0), (.52, -.35), (.61, .5), (.86, .42), (.98, 0)], s=[(.52, 1), (.61, 1.14), (.86, 1.10), (.97, 1)]); roar(s, .70, .24, up=10, jaw=0, chest=0)
    i = m.idle; i.w('Bob', y=(.09, 1, 0, .12)); breathe(i, 1, 1.4); i.both('Arm*', rx=[(0, -20), (.5, -34), (1, -20)], rz=10); i.both('Hand*', rx=[(0, 0), (.5, 24), (1, 0)]); i.w('Tail', rx=(9, 1), rz=(8, 1, .25))
    t = m.attack; t.k('Bob', y=[(0, .12), (.20, .4), (.46, -H * .70), (.82, -H * .66), (.94, .30), (1, .20)]); t.both('Arm*', rx=[(0, -20), (.18, -150), (.46, -170), (.86, -176), (1, -96)], rz=[(0, 10), (.2, 30), (.9, 30), (1, 4)]); t.k('Chest', rx=[(0, 0), (.18, -16), (.40, 20), (.86, -10), (1, 26)]); t.k('Head', rx=[(.1, 0), (.4, 24), (.86, 10), (1, -16)])
    k = m.strike; k.k('Bob', y=[(0, .20), (.5, .35), (1, .12)]); k.both('Arm*', rx=[(0, -96), (.10, -30), (.20, -120), (.32, -30), (.44, -120), (.56, -30), (1, -20)], rz=[(0, 4), (.5, -8), (1, 10)]); k.k('Chest', rx=[(0, 26), (.6, 14), (1, 0)], ry=[(0, 0), (.1, 20), (.32, -20), (.56, 20), (.8, 0)])
    l = m.leave; l.k('ArmR', rx=[(0, -20), (.12, -92), (.30, -92), (.44, -30)]); l.k('HandR', rx=[(.10, 0), (.15, 40), (.20, -14), (.25, 40), (.30, 0)]); l.k('Bob', y=[(0, .12), (.40, .3), (1, -H * 1.15)], ry=[(.4, 0), (1, 360)]); l.both('Arm*', rx=[(.44, 0), (.66, -150), (1, -150)])


# ------------------------------------------------------------------ 152: Soul Swarm
@hold('Crook', long_=True)
def _(self, H, x):
    s = self.s; grave(s); t = self.pole(H, .10, 2.12, .030, knots=True); s.ringtube((t[0], t[1] + .02, t[2] - .17), .17, .026, 'bone', n=12, k=5, rot=(0, 90, 0), arc=250); q = np.array([t[0], t[1] - .16, t[2] - .34]); s.tube([q + [0, .16, .0], q + [0, .06, 0]], .008, 'iron', n=4); s.loft([(q + [0, .08, 0], .02, .02), (q + [0, .05, 0], .085, .085), (q + [0, .02, 0], .070, .070)], 'iron', n=6); s.blob(q + [0, -.06, 0], (.060, .085, .060), 'soul', n=8, k=5); s.loft([(q + [0, -.13, 0], .070, .070), (q + [0, -.17, 0], .055, .055)], 'iron', n=6); [s.tube([q + [.066 * math.sin(a), .02, .066 * math.cos(a)], q + [.066 * math.sin(a), -.14, .066 * math.cos(a)]], .008, 'iron', n=4) for a in (0, 1.57, 3.14, 4.71)]


@star(152, 'Soul Swarm', tall=2.8, does='stay', voice='Spirit', pitch=.95, see=1)
def shepherd(b):
    b = figure('Spell_152', species='Owl', build='Tall', skin=[.46, .42, .54], belly=[.86, .82, .84], mark=[.26, .22, .34], hair=[.6, .56, .7], outfit='Robe', main=[.16, .24, .30], second=[.34, .44, .46], trim=[.62, .86, .74], cape=True, extra=[.12, .16, .22], highCollar=True, hat='Hood', hatColor=[.14, .20, .26], right='Crook', left='None', gem=[.4, 1, .7], eyes=[.55, 1, .75], glowEyes=True, brows=12)
    s = b.s; grave(s); c = b.at('Chest') + [0, .20, 0]
    for i in range(8):                  # its flock
        n = 'Soul%d' % i; b.j(n, 'Hips', c); s.blob(c, (.085, .095, .085), 'soul', n=8, k=5, bone=n); s.spike(c + [0, .03, .04], c + [0, .08, .34], .075, 'soul', n=6, steps=2, curl=(0, .05, 0), bone=n); [s.blob(c + [q * .032, .01, -.076], (.014, .022, .010), 'dark', n=5, k=3, bone=n) for q in (-1, 1)]; b.shed('souls', n, c, 'arrive show idle attack strike leave', r=.02, k=.45, rate=8)
    q = b.held('R', 'tip'); b.shed('glow', 'HandR', q, 'arrive show idle attack strike leave', r=.02, k=.5, rate=9, colour=((.4, 1, .7), (.7, 1, .9))); b.shed('souls', 'HandR', q, 'show attack', (.44, .9), r=.1, k=1., rate=34); b.shed('mist', 'Hips', b.at('Hips') + [0, -.8, 0], 'arrive show idle attack strike leave', r=.6, k=1.3, rate=12, colour=((.35, .7, .62), (.72, 1, .9))); return b


@shot(152)
def _(s):
    grave(s); s.blob((0, 0, -.05), (.19, .20, .20), 'soul', n=10, k=6); [s.spike((x * .07, .03 * abs(x), .06), (x * .12, .06, .78 - .12 * abs(x)), .12, 'soul', n=6, steps=3, curl=(x * .05, .06, 0)) for x in (-1, 0, 1)]; [s.blob((q * .07, .03, -.225), (.032, .052, .022), 'dark', n=6, k=3) for q in (-1, 1)]; s.blob((0, -.07, -.215), (.040, .055, .022), 'dark', n=7, k=3)


@moves(152)
def _(m):
    def flock(c, turns, r=.95, env=None, y=0.0):
        for i in range(8):
            q = .82 if i % 2 else 1.0; d = 1 if i % 2 else -1; c.w('Soul%d' % i, env, x=(r * q, turns, i / 8 * d), z=(r * q, turns, i / 8 * d + .25 * d), y=(.20, turns * 2, i / 4, y + (.24 if i % 2 else -.16))); c.k('Soul%d' % i, ry=[(0, 0 if d > 0 else 180), (1, (0 if d > 0 else 180) + 360 * max(1, round(turns)) * 1)] if False else [(0, 0), (1, 360 * max(1, round(turns)))])
    a = enter(m, 'rise'); flock(a, 2, .95, [(0, .1), (.6, .1), (1, 1)]); a.k('Head', ry=[(.70, 0), (.80, 60), (.88, -60), (1, 0)])
    s = m.show; flock(s, 5, .95, [(0, 1), (.42, 1), (.54, .30), (.62, 1.6), (.84, 1.5), (1, 1)]); s.k('Head', ry=[(0, 0), (.06, 90), (.14, 90), (.20, -90), (.28, -90), (.34, 0)]); s.k('ArmR', rx=[(0, 0), (.36, 0), (.44, -30), (.52, 0), (.62, -88), (.84, -84), (.96, 0)], rz=[(.5, 0), (.62, 24), (.84, 24), (.96, 0)]); s.grip('R', on=None, rx=[(0, 0), (.36, 0), (.45, -10), (.52, 0), (1, 0)]); s.k('HandR', rx=0); s.k('Hips', y=[(.40, 0), (.45, .04), (.52, -.06), (.60, 0)]); s.k('ArmL', rx=[(0, 0), (.14, -60), (.34, -70), (.46, 0), (.56, 0), (.64, -120), (.84, -116), (.96, 0)], rz=[(.12, 0), (.18, 30), (.26, -16), (.34, 20), (.46, 0), (.64, 40), (.84, 40), (.96, 0)]); roar(s, .70, .20, up=16, jaw=22, chest=8)
    i = m.idle; flock(i, 1); breathe(i, 2, 1.2); i.k('Head', ry=[(0, 0), (.14, 40), (.40, 40), (.50, -40), (.80, -40), (.92, 0), (1, 0)])
    t = m.attack; flock(t, 3, .95, [(0, 1), (.36, .45), (.46, .30), (.54, .1), (.80, .3), (1, 1)]); t.k('ArmR', rx=[(0, 0), (.36, -110), (.46, -116), (.53, -70), (.8, -64), (1, 0)]); t.grip('R', on=None, rx=[(0, 0), (.36, -24), (.46, -28), (.54, 52), (.80, 44), (1, 0)]); t.k('ArmL', rx=[(0, 0), (.40, -40), (.53, -92), (.8, -88), (1, 0)]); t.k('Chest', rx=[(.1, 0), (.44, -12), (.54, 14), (.8, 10), (1, 0)]); t.k('Jaw', rx=[(.46, 0), (.54, 24), (.76, 0)])
    k = m.strike; flock(k, 1, .95, [(0, .3), (.6, 1), (1, 1)]); k.k('ArmL', rx=[(0, 0), (.3, -90), (.7, -90), (1, 0)], ry=[(.2, 0), (.35, 20), (.55, -20), (.8, 0)]); k.k('Head', rx=[(.1, 0), (.3, 12), (.7, 12), (1, 0)])
    l = m.leave; flock(l, 3, .95, [(0, 1), (.4, 1), (.8, .05), (1, .05)]); l.k('Head', rx=[(.02, 0), (.14, 24), (.28, 24), (.40, 0)]); l.k('ArmL', rx=[(.02, 0), (.14, -60), (.28, -60), (.40, 0)], ry=[(.02, 0), (.14, -50), (.28, -50), (.40, 0)]); away(m, 'sink', .44)


# ------------------------------------------------------------------ 154: Night Leech
@star(154, 'Night Leech', tall=2.6, does='dive', voice='Deep', pitch=1.25, see=1)
def leech(b):
    b.coat('Otter', skin=[.34, .16, .34], belly=[.82, .42, .54], mark=[.20, .08, .22], eyes=[.6, 1, .6], brows=0); grave(b); s = b.s; s.flies = True; s.paints['skin'] = dict(kind='skin', color=np.array([.38, .17, .38])); s.paints['belly'] = dict(kind='skin', color=np.array([.86, .44, .56])); b.paint('web', 'leather', C(.58, .24, .40)); b.paint('gum', 'skin', C(.90, .30, .38))
    b.j('Hips', 'Bob', (0, 1.0, .30)); b.j('Chest', 'Hips', (0, 1.20, .02)); w = b.neck([(0, 1.20, .10), (0, 1.56, -.10), (0, 1.86, -.30), (0, 1.96, -.62)], [.27, .27, .25, .26], 'skin', names=('Neck', 'Neck2'), steps=9, n=12); b.j('Lip', 'Head', (0, 1.98, -.74))
    s.loft([((0, 1.965, -.58), .27, .27, dict(tilt=(-84, 0, 0))), ((0, 1.98, -.72), .33, .33, dict(tilt=(-84, 0, 0))), ((0, 1.99, -.80), .35, .35, dict(tilt=(-84, 0, 0))), ((0, 1.99, -.82), .29, .29, dict(tilt=(-84, 0, 0)))], 'skin', n=14, bone='Lip', cap1=False); s.loft([((0, 1.99, -.82), .29, .29, dict(tilt=(-84, 0, 0))), ((0, 1.98, -.74), .23, .23, dict(tilt=(-84, 0, 0))), ((0, 1.97, -.64), .14, .14, dict(tilt=(-84, 0, 0)))], 'gum', n=14, bone='Lip', cap0=False)
    for ring_, (r, z, L, n) in enumerate(((.265, -.80, .14, 12), (.19, -.73, .10, 9))):      # two rounds of teeth
        for i in range(n):
            a = (i + .5 * ring_) * math.tau / n; p = np.array([math.sin(a) * r, 1.985 + math.cos(a) * r, z]); s.spike(p, p + [-math.sin(a) * L * .7, -math.cos(a) * L * .7, -L * .6], .024, 'bone', n=4, steps=1, bone='Lip')
    P = b.tail([(0, 1.18, .12), (0, .92, .42), (0, .62, .52), (0, .40, .36), (0, .30, .06), (0, .38, -.20)], [.27, .25, .21, .16, .10, .015], 'skin', joints=4, n=11, steps=12, loose=(.10, .2, .001)); s.tube(bend([(0, 1.02, -.02), (0, 1.40, -.30), (0, 1.66, -.48)], 6), [.10, .17, .19, .19, .17, .15, .08], 'belly', n=8, flat=(1.1, .5), bone=chain([(0, 1.2, -.1), (0, 1.5, -.3), (0, 1.7, -.45)], ['Chest', 'Neck', 'Neck2']))
    for i in range(7):                  # rings down its body, with a light in every other one
        q = curve([(j / 5, np.array(p, float)) for j, p in enumerate([(0, 1.86, -.24), (0, 1.56, -.02), (0, 1.22, .18), (0, .92, .46), (0, .62, .55), (0, .42, .40)])], i / 6); jn = ('Neck2', 'Neck', 'Chest', 'Hips', 'Tail', 'Tail2', 'Tail3')[i]; [s.blob(q + [x * (.20 - .014 * i), .06, .10 - .02 * i], (.030, .045, .045), 'soul', n=6, k=3, bone=jn) for x in (-1, 1)]
    for side, x in SIDES:
        b.skinned(side, (.20, 1.52, .02), 1.10, .62, ('skin', 'web'), rise=.42, back=.20, fingers=4, r=.032, ragged=.08, parent='Neck'); [s.blob((x * (.16 + .05 * i), 2.18 - .06 * i, -.52 + .07 * i), .045 - .008 * i, 'soul', n=6, k=4, bone='Head') for i in range(3)]; b.tail([(x * .10, 2.20, -.50), (x * .22, 2.42, -.56), (x * .36, 2.52, -.74)], [.022, .016, .006], 'skin', joints=2, n=5, steps=5, root='Head', name='Feeler' + side, loose=(.09, .18, .001)); s.blob((x * .36, 2.52, -.74), .034, 'soul', n=6, k=4, bone='Feeler%s2' % side)
    b.mark('eye', 'Head', (0, 2.06, -.6)); b.mark('mouth', 'Lip', (0, 1.98, -.9)); m = (0, 1.98, -.85); b.shed('smoke', 'Hips', (0, .9, .2), 'arrive show idle attack strike leave', r=.5, k=1.2, rate=10, colour=((.22, .10, .24), (.44, .20, .42))); b.shed('drips', 'Lip', m, 'show idle', r=.15, k=.9, rate=9, colour=((.4, 1, .6), (.7, 1, .8))); b.shed('souls', 'Lip', m, 'show', (.54, .8), way=(0, 0, -1), cone=26, r=.12, k=1.1, rate=36, speed=(1., 3.)); b.shed('souls', 'Lip', m, 'strike', (0, .8), r=.25, k=1.3, rate=60); b.shed('swirls', 'Chest', (0, 1.3, 0), 'attack', (.5, 1), r=.3, k=1.2, rate=30, colour=((.5, 1, .7), (.8, .4, .7))); return b


@moves(154)
def _(m):
    wrig = lambda c, n, amp=1.0, env=None: ([c.w(j, env, ry=(11 * amp, n, -.10 * i), rx=(6 * amp, n, .2 - .10 * i)) for i, j in enumerate(('Tail', 'Tail2', 'Tail3', 'Tail4'))], [c.w(j, env, ry=(7 * amp, n, .12 * (i + 1))) for i, j in enumerate(('Neck', 'Neck2'))]); gape = lambda c, ks: c.k('Lip', sx=[(t, 1 + .34 * v) for t, v in ks], sy=[(t, 1 + .34 * v) for t, v in ks], sz=[(t, 1 + .10 * v) for t, v in ks])
    a = m.arrive; a.k('Bob', y=[(0, -2.6), (.34, 1.0), (.62, .05), (.8, .25), (1, .14)], ry=[(0, -540), (.60, 0), (1, 0)]); wrig(a, 3, 1.5); flap(a, 7, amp=40, mid=12, bob=0); gape(a, [(0, 0), (.44, 0), (.62, 1), (.82, 0), (1, 0)])
    s = m.show; s.k('Bob', y=.14); wrig(s, 5, 1.1); flap(s, 13, amp=30, mid=10, bob=.05); s.k('Neck2', ry=[(0, 0), (.08, 30), (.18, -30), (.28, 0)], rx=[(.28, 0), (.42, 30), (.52, 34), (.58, -34), (.82, -28), (.94, 0)]); s.k('Neck', rx=[(.28, 0), (.42, 26), (.52, 28), (.58, -18), (.82, -14), (.94, 0)]); s.k('Bob', x=[(.06, 0), (.12, .5), (.20, -.5), (.28, 0)], ry=[(.06, 0), (.28, 360), (1, 360)], y=[(.40, 0), (.52, -.2), (.60, .4), (.84, .34), (.96, 0)]); gape(s, [(0, 0), (.30, .1), (.36, .5), (.42, 0), (.52, 0), (.58, 1.2), (.64, .9), (.70, 1.2), (.76, .9), (.82, 1.1), (.92, 0), (1, 0)]); m.cries.append(.60)
    i = m.idle; i.k('Bob', y=.14); wrig(i, 1); flap(i, 6, amp=30, mid=10, bob=.05); gape(i, [(0, 0), (.3, .35), (.6, 0), (.8, .3), (1, 0)])
    t = m.attack; t.k('Bob', y=[(0, .14), (.36, 1.7), (.50, 1.8), (.92, .4), (1, .3)], rx=[(0, 0), (.30, -24), (.52, 14), (.90, 20), (1, 6)], rz=[(.5, 0), (.92, 720), (1, 720)]); wrig(t, 4, 1.4); flap(t.during(0, .5), 6, amp=44, mid=10, bob=0); t.both('Wing*', ry=[(.48, 0), (.60, 50), (.92, 50), (1, 0)]); t.k('Neck', rx=[(.40, 0), (.56, 30), (1, 20)]); gape(t, [(0, 0), (.40, 0), (.52, .4), (.92, 1.3), (1, .4)])
    k = m.strike; k.k('Bob', y=.3); wrig(k, 4, 1.6); flap(k, 6, amp=40, mid=16, bob=0); gape(k, [(0, .4), (.12, 0), (.24, .5), (.36, 0), (.48, .5), (.60, 0), (1, 0)]); k.k('Hips', s=[(0, 1), (.2, 1.06), (.6, 1.18), (1, 1.10)])
    l = m.leave; wrig(l, 3, 1.4); flap(l, 8, amp=42, mid=10, bob=0); gape(l, [(0, 0), (.10, 0), (.18, .9), (.28, .9), (.36, 0), (1, 0)]); l.k('Neck2', rx=[(.06, 0), (.18, -26), (.28, -26), (.38, 0)]); l.k('Bob', y=[(0, .3), (.36, .2), (1, 7)], ry=[(.36, 0), (1, 900)]); shrink(l, .72, 1)


# ------------------------------------------------------------------ 157: Dark Tithe
@hold('TollScales')
def _(self, H, x):
    s = self.s; grave(s); s.tube([H + [0, .10, 0], H + [0, -.02, -.02]], .016, 'gold', n=5); a = H + [0, -.04, -.04]; s.tube([a + [-.24, 0, 0], a, a + [.24, 0, 0]], [.012, .022, .012], 'gold', n=5)
    for q in (-1, 1):
        for k in (-1, 0, 1):
            s.tube([a + [q * .24, 0, 0], a + [q * .24 + k * .075, -.24, .05 * (1 if k else -1)]], .005, 'gold', n=3)
        s.loft([(a + [q * .24, -.29, 0], .035, .035), (a + [q * .24, -.27, 0], .085, .085), (a + [q * .24, -.24, 0], .105, .105), (a + [q * .24, -.255, 0], .080, .080)], 'gold', n=9)
    s.blob(a + [-.24, -.225, 0], .052, 'soul', n=7, k=4); [s.loft([(a + [.24 + .03 * math.sin(k * 2), -.245 + .018 * k, .03 * math.cos(k * 2)], .036, .036), (a + [.24 + .03 * math.sin(k * 2), -.230 + .018 * k, .03 * math.cos(k * 2)], .036, .036)], 'gold', n=7) for k in range(3)]


@star(157, 'Dark Tithe', tall=2.6, does='stay', voice='Biped', pitch=.8, see=.98)
def toll(b):
    b = figure('Spell_157', species='Vulture', build='Elder', skin=[.86, .56, .54], belly=[.92, .66, .62], mark=[.24, .20, .26], hair=[.92, .90, .86], outfit='Robe', main=[.20, .16, .24], second=[.72, .66, .56], trim=[.90, .72, .30], cape=True, extra=[.14, .11, .17], highCollar=True, hat='Tophat', hatColor=[.12, .10, .15], right='TollScales', left='Ledger', gem=[.4, 1, .7], eyes=[1, .84, .3], brows=12)
    s = b.s; grave(s); c = b.at('Hips') + [0, -.72, -.62]; s.box(c + [0, -.02, 0], (.62, .34, .42), 'shroud', bevel=.03, bone='Bob'); s.box(c + [0, -.02, 0], (.65, .06, .45), 'gold', bevel=.01, bone='Bob'); b.j('Lid', 'Bob', c + [0, .16, .21]); s.loft([(c + [0, .15, 0], .32, .22), (c + [0, .24, .0], .30, .19), (c + [0, .29, 0], .20, .11)], 'shroud', n=10, power=4, bone='Lid'); s.gem(c + [0, .12, -.24], .05, .12, 'soul', n=6, bone='Lid'); s.blob(c + [0, .13, 0], (.27, .06, .17), 'gold', n=10, k=3, bone='Bob')
    for i in range(7):                  # coins that come when they're called
        n = 'Coin%d' % i; b.j(n, 'Bob', c + [0, .15, 0]); p = c + [0, .15, 0]; s.loft([(p + [0, 0, -.014], .070, .070, dict(tilt=(90, 0, 0))), (p + [0, 0, .014], .070, .070, dict(tilt=(90, 0, 0)))], 'gold', n=10, bone=n); [s.blob(p + [0, 0, q * .016], (.036, .036, .006), 'soul', n=6, k=2, bone=n) for q in (-1, 1)]; b.shed('sparkle', n, p, 'show attack', r=.02, k=.6, rate=5, colour=((1, .85, .4), (.5, 1, .7)))
    b.shed('coins', 'Bob', c + [0, .2, 0], 'show', (.52, .74), way=(0, 1, 0), cone=22, r=.12, k=.9, rate=70, speed=(2.2, 4.)); b.shed('souls', 'Bob', c + [0, .2, 0], 'show attack', (.50, .9), way=(0, 1, 0), cone=18, r=.14, k=1.1, rate=34, speed=(1., 2.4)); b.shed('glow', 'HandR', b.held('R', 'foot'), 'show attack', (.4, .9), r=.05, k=.8, rate=9, colour=((.4, 1, .7), (.8, 1, .9))); b.shed('mist', 'Bob', (0, .2, 0), 'arrive show idle attack strike leave', r=.7, k=1.2, rate=9, colour=((.34, .28, .42), (.62, .55, .72))); b.mark('mouth', 'HandR', b.held('R', 'foot') + [0, 0, -.1]); return b


@moves(157)
def _(m):
    def coins(c, ks, turns=2, r=.55, up=.95):       # 0: in the chest; 1: ringed in the air over it
        t = c._t(); v = pf.keys(ks, t)
        for i in range(7):
            a = 2 * math.pi * (t * turns + i / 7); c._put('Coin%d' % i, 'x', v * r * np.sin(a)); c._put('Coin%d' % i, 'z', v * r * .55 * np.cos(a)); c._put('Coin%d' % i, 'y', v * (up + .12 * np.sin(a * 2 + i))); c._put('Coin%d' % i, 'ry', 360. * 3 * t)
    lid = lambda c, ks: c.k('Lid', rx=[(t, -82 * v) for t, v in ks])
    a = enter(m, 'rise'); coins(a, [(0, 0), (1, 0)]); a.k('Head', rx=[(0, 20), (.8, -6), (1, 0)]); a.k('ArmR', rx=[(0, -60), (1, -60)])
    s = m.show; s.k('ArmR', rx=[(0, -60), (.34, -60), (.44, -30), (.54, -128), (.84, -124), (1, -60)]); s.k('ArmL', rx=[(0, 0), (.08, -26), (.30, -26), (.40, 0)]); s.k('Head', rx=[(0, 0), (.08, 26), (.30, 24), (.38, 0), (.54, -14), (.84, -10), (.96, 0)], ry=[(0, 0), (.08, -24), (.28, -24), (.38, 0)]); s.w('HandR', env=[(0, 1), (.34, 1), (.5, 0)], rz=(9, 3)); lid(s, [(0, 0), (.40, 0), (.50, 1.15), (.56, 1), (.88, 1), (.96, 0)]); coins(s, [(0, 0), (.48, 0), (.58, 1.1), (.86, 1), (.95, 0)], 3); s.k('Lid', y=[(.40, 0), (.44, .03), (.47, 0)]); roar(s, .66, .20, up=10, jaw=26, chest=8)
    i = m.idle; breathe(i, 2, 1.2); coins(i, [(0, 0), (1, 0)]); i.k('ArmR', rx=-60); i.w('HandR', rz=(8, 1)); i.k('Head', rx=[(0, 0), (.2, 16), (.6, 16), (.8, 0)], ry=[(0, 0), (.2, -20), (.6, -20), (.8, 0)])
    t = m.attack; t.k('ArmR', rx=[(0, -60), (.40, -150), (.52, -92), (.90, -92), (1, -60)]); lid(t, [(0, 0), (.36, 0), (.46, 1.15), (.92, 1), (1, 0)]); coins(t, [(0, 0), (.44, 0), (.56, 1), (.90, 1), (.98, 0)], 3); t.k('Chest', rx=[(.1, 0), (.42, -10), (.53, 14), (.9, 12), (1, 0)]); t.k('Head', rx=[(.1, 0), (.42, -10), (.53, -6), (1, 0)]); t.during(.5, .92).w('HandR', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], rz=(6, 5)); t.k('Jaw', rx=[(.48, 0), (.56, 22), (.88, 20), (.96, 0)])
    k = m.strike; k.k('ArmR', rx=-60); coins(k, [(0, 0), (.2, .8), (.5, 0), (1, 0)], 1); lid(k, [(0, 0), (.1, 1), (.5, 1), (.62, 0), (1, 0)]); k.k('ArmL', rx=[(0, 0), (.6, -26), (1, 0)]); k.k('Head', rx=[(.5, 0), (.7, 20), (1, 0)])
    l = m.leave; coins(l, [(0, 0), (1, 0)]); l.k('ArmR', rx=[(0, -60), (.40, -60), (.5, -20)]); l.k('Chest', rx=[(.06, 0), (.20, 28), (.30, 28), (.42, 0)]); l.k('ArmL', rx=[(.06, 0), (.2, -50), (.3, -50), (.42, 0)]); away(m, 'sink', .44)


# ------------------------------------------------------------------ 158: Bone Dragon
@star(158, 'Bone Dragon', tall=3.8, does='passing', voice='Beast', pitch=.55, see=.92)
def bonedragon(b):
    b.coat('Draconian', skin=[.90, .87, .76], belly=[.96, .94, .86], mark=[.60, .55, .46], horn=[.80, .74, .60], eyes=[.45, 1, .72], brows=20); grave(b); s = b.s; s.paints['skin'] = dict(kind='plain', color=np.array([.90, .87, .76]), brush=.14, edge=.6); s.paints['face'] = dict(kind='plain', color=np.array([.92, .89, .79]), brush=.14, edge=.6); b.paint('web', 'leather', C(.30, .26, .34)); s.flies = False
    b.j('Hips', 'Bob', (0, 1.52, .42)); b.j('Chest', 'Hips', (0, 1.70, -.10)); sp = [(0, 1.50, .70), (0, 1.58, .40), (0, 1.70, .10), (0, 1.80, -.20), (0, 1.86, -.46)]
    b.neck([(0, 1.86, -.40), (0, 2.16, -.70), (0, 2.52, -.76), (0, 2.68, -1.0)], [.085, .070, .060, .062], 'skin', names=('Neck', 'Neck2'), steps=8); b.put = b.head((0, 2.72, -.98), (8, 0, 0), 1.40); n1 = [np.array(p) for p in bend([(0, 1.86, -.40), (0, 2.16, -.70), (0, 2.52, -.76), (0, 2.68, -1.0)], 7)]
    for i, p in enumerate(n1):          # vertebrae up its neck, and all along its back
        jn = 'Neck' if i < 4 else 'Neck2'; s.blob(p, (.115 - .004 * i, .10, .10), 'bone', n=7, k=4, bone=jn); s.spike(p + [0, .06, .05], p + [0, .24 - .01 * i, .16], .045, 'bone', n=4, steps=1, bone=jn, flat=(.5, 1))
    B = [np.array(p) for p in bend(sp, 7)]; s.tube(B, [.07] * 8, 'bone', n=6, bone=across([('Chest', -9), ('Hips', .18)], 2, .2))
    for i, p in enumerate(B):
        jn = 'Hips' if p[2] > .18 else 'Chest'; s.blob(p, (.13, .11, .10), 'bone', n=7, k=4, bone=jn); s.spike(p + [0, .08, 0], p + [0, .36, .10], .055, 'bone', n=4, steps=1, bone=jn, flat=(.5, 1))
        if 1 < i < 7:                   # ribs, and what's left alight behind them
            k = 1 - .10 * abs(i - 4.5); [s.tube(bend([p + [x * .06, .0, 0], p + [x * .42 * k, -.10, -.02], p + [x * .46 * k, -.46 * k, -.06], p + [x * .14, -.76 * k, -.10]], 5), [.036, .042, .038, .032, .026, .012], 'bone', n=5, bone=jn) for x in (-1, 1)]
    s.blob((0, 1.40, -.22), (.20, .24, .26), 'soul', n=9, k=5, bone='Chest'); s.loft([((0, 1.42, .42), .26, .14), ((0, 1.54, .46), .30, .20), ((0, 1.62, .48), .16, .12)], 'bone', n=8, bone='Hips')
    for side, x in SIDES:
        b.skinned(side, (.20, 1.90, -.22), 2.15, 1.10, ('bone', 'web'), rise=.60, back=.60, fingers=4, r=.052, ragged=.30, lift=.05)
        for nm, H_, z, z2, jn in (('F', .0, -.36, -.40, 'Chest'), ('B', 0, .46, .44, 'Hips')):
            P = [(.26, 1.46, z), (.36, .92, z + (.10 if nm == 'F' else -.16)), (.32, .34, z + (-.02 if nm == 'F' else .14)), (.32, .16, z2)]; b.leg(nm, side, P, [.060, .056, .044, .044], 'bone', foot='talon', r=.080, pad='bone', parent=jn); [s.blob(np.array([P[k][0] * x, P[k][1], P[k][2]]), .085, 'bone', n=7, k=4, bone=('Leg' if k == 0 else 'Shin' if k == 1 else 'Foot') + nm + side) for k in (0, 1, 2)]
        b.shed('souls', 'Wing3' + side, (x * 1.9, 2.1, 0), 'arrive show idle attack strike leave', r=.3, k=1., rate=8)
    T = [(0, 1.50, .66), (0, 1.36, 1.10), (0, 1.16, 1.58), (0, 1.14, 2.08), (0, 1.34, 2.46)]; P = b.tail(T, [.055, .048, .040, .030, .012], 'bone', joints=4, n=5, steps=12, loose=(.09, .2, .0015)); [s.blob(p, .10 - .006 * i, 'bone', n=6, k=3, bone='Tail' + ('' if i < 3 else str(min(4, 1 + i // 3)))) for i, p in enumerate(P[1:-1])]; [s.spike(P[-2], P[-1] + [q * .22, .05, .02], .05, 'bone', n=4, steps=1, bone='Tail4') for q in (-1, 0, 1)]
    n = b.put((0, .16, -.42)); b.shed('souls', 'Chest', (0, 1.45, -.2), 'arrive show idle attack strike leave', r=.25, k=1.1, rate=12); b.shed('souls', 'Head', n, 'show', (.54, .80), way=(0, .1, -1), cone=16, r=.08, k=1.6, rate=80, speed=(3., 6.)); b.shed('flames', 'Head', n, 'show', (.54, .80), way=(0, .1, -1), cone=14, r=.08, k=1.4, rate=90, speed=(3., 6.), colour=((.10, .85, .45), (.45, 1, .65))); b.shed('flames', 'Head', n, 'attack', (.5, 1), way=(0, -.7, -1), cone=14, r=.10, k=1.8, rate=130, speed=(4., 7.), colour=((.10, .85, .45), (.45, 1, .65))); b.shed('dust', 'Bob', (0, .08, 0), 'arrive', (.60, .76), r=.9, k=1.7, rate=120, colour=((.42, .40, .46), (.62, .60, .66))); return b


@moves(158)
def _(m):
    fold = lambda c, ks: (c.both('Wing*', ry=[(t, 56 * v) for t, v in ks], rz=[(t, 14 * v) for t, v in ks]), c.both('Wing2*', ry=[(t, 34 * v) for t, v in ks]))
    a = m.arrive                         # a heap of bones that climbs together
    a.k('Hips', y=[(0, -1.30), (.34, -1.24), (.62, .10), (.74, -.05), (.86, 0)], rx=[(0, 18), (.34, 14), (.62, -10), (.82, 0)], s=[(0, .4), (.30, .85), (.62, 1.03), (.8, 1)]); a.k('Neck', rx=[(0, 86), (.38, 80), (.68, -20), (.88, 4), (1, 0)]); a.k('Neck2', rx=[(0, 40), (.42, 40), (.72, -14), (1, 0)]); a.both('Leg*', rx=0) if False else None; fold(a, [(0, 1.2), (.44, 1.2), (.66, -.3), (.86, .1), (1, 1)]); a.w('Hips', env=[(0, 1), (.5, .8), (.6, 0)], x=(.03, 17), rz=(2, 13)); a.air([(0, 1), (.36, .9), (.60, 0)])
    s = m.show; fold(s, [(0, 1), (.10, 1), (.20, -.15), (.90, -.1), (1, 1)]); s.both('Wing*', rz=[(.10, 0), (.22, 28), (.36, 4), (.50, 0), (.58, 40), (.82, 34), (.92, 0)]); shakeoff(s, .02, .14, 16, 4); stomp(s, 'FL', .28, .42, (0, 0, .08)); stomp(s, 'FR', .38, .42, (0, 0, .08)); s.k('Neck', ry=[(.20, 0), (.28, 26), (.38, -26), (.46, 0)], rx=[(.44, 0), (.52, 26), (.58, -8), (.82, -4), (.93, 0)]); roar(s, .67, .26, up=20, jaw=34, chest=6); s.w('Head', env=[(.20, 0), (.24, 1), (.44, 1), (.48, 0)], rz=(5, 8)); rear(s, .54, .88, 20, -.06)
    i = m.idle; fold(i, [(0, 1), (.5, .92), (1, 1)]); breathe(i, 2, 1.4); i.w('Neck', ry=(12, 1)); i.w('Jaw', rx=(7, 6, 0, 7)); i.w('Tail', ry=(18, 1))
    t = m.attack; fold(t, [(0, 1), (.10, -.1), (.52, 0), (.62, .4), (.92, .3), (1, 0)]); t.both('Wing*', rz=[(0, 0), (.12, 46), (.17, 46), (.20, 0)]); flap(t.during(.14, .56), 3, amp=50, mid=8, bob=0); t.k('Bob', y=[(0, 0), (.10, -.14), (.42, 2.4), (.52, 2.4), (.86, .9), (1, .9)], rx=[(0, 0), (.10, 6), (.28, -32), (.54, 16), (.86, 14), (1, 4)], rz=[(.55, 0), (.72, 26), (.92, -16), (1, 0)]); t.air([(.10, 0), (.16, 1)]); [t.k(j, rx=[(.12, 0), (.32, 44), (1, 44)]) for j in ('LegBL', 'LegBR')]; [t.k(j, rx=[(.12, 0), (.32, 30), (1, 20)]) for j in ('LegFL', 'LegFR')]; t.k('Neck', rx=[(.44, 0), (.58, 34), (1, 26)]); t.k('Jaw', rx=[(.47, 0), (.54, 34), (1, 32)])
    k = m.strike; k.k('Bob', y=[(0, .9), (.5, 1.8), (1, .8)], rx=[(0, 4), (.4, -18), (1, 0)]); flap(k, 3, amp=48, mid=12, bob=0); k.air(1); [k.k(j, rx=44) for j in ('LegBL', 'LegBR')]; k.k('Neck', rx=[(0, 26), (.6, 0)])
    l = m.leave; l.air([(0, 1), (.10, 1), (.18, 0), (.5, 0), (.62, 1)]); l.k('Bob', y=[(0, .8), (.18, 0)]); fold(l, [(0, 0), (.12, -.2), (.30, .8), (.5, 1), (1, 1.2)]); roar(l, .30, .16, up=18, jaw=32); l.k('Hips', y=[(.50, 0), (.76, -1.28), (1, -1.42)], rx=[(.50, 0), (.76, 16), (1, 20)], s=[(.6, 1), (.86, .7), (1, .03)]); l.k('Neck', rx=[(.48, 0), (.76, 84), (1, 88)]); l.w('Hips', env=[(.50, 0), (.60, 1), (1, 1)], x=(.03, 13), rz=(2, 11))


# ------------------------------------------------------------------ 159: Requiem of Ash
@star(159, 'Requiem of Ash', tall=3.3, does='stay', voice='Spirit', pitch=.7, see=.86)
def maestro(b):
    b = figure('Spell_159', species='Raven', build='Tall', skin=[.15, .14, .20], belly=[.28, .26, .36], mark=[.08, .08, .12], hair=[.30, .28, .40], outfit='Coat', main=[.13, .11, .16], second=[.90, .88, .86], trim=[.78, .62, .28], coatLength=1.45, highCollar=True, scarf=True, extra=[.56, .12, .18], hat='None', right='Wand', left='None', gem=[.4, 1, .7], eyes=[1, .40, .24], brows=16)
    s = b.s; grave(s); s.paint('pipe', 'metal', C(.62, .58, .52)); s.paint('wood', 'wood', C(.24, .15, .13)); s.paint('ash', 'glow', C(1, .36, .16), hot=C(1, .85, .5), cool=C(.60, .10, .08)); b.j('Organ', 'Bob', (0, 0, .82)); s.box((0, .52, .86), (1.84, 1.04, .40), 'wood', bevel=.04, bone='Organ'); s.box((0, 1.06, .86), (1.98, .08, .50), 'gold', bevel=.02, bone='Organ'); s.box((0, .10, .86), (1.98, .16, .50), 'wood', bevel=.03, bone='Organ')
    for i in range(3):                  # keys, three rows of them
        s.box((0, .70 + .10 * i, .60 + .06 * i), (1.30, .035, .14), 'bone', bone='Organ'); [s.box((-.58 + .098 * q, .725 + .10 * i, .60 + .06 * i), (.022, .025, .09), 'dark', bone='Organ') for q in range(13) if q % 7 not in (2, 6)]
    for i in range(11):                 # its pipes, each of which jumps when it sounds
        f = (i - 5) / 5; h = 1.10 + 1.15 * (1 - abs(f) ** 1.3) + .10 * (i % 2); x = f * .86; n = b.j('Pipe' + 'ABCDEFGHIJK'[i], 'Organ', (x, 1.06, .86)); s.loft([((x, 1.04, .86), .040, .040), ((x, 1.16, .86), .074, .074), ((x, 1.06 + h, .86), .074, .074), ((x, 1.09 + h, .86), .088, .088), ((x, 1.05 + h, .86), .058, .058)], 'pipe', n=9, bone=n); s.box((x, 1.26, .782), (.070, .055, .02), 'dark', bone=n); s.blob((x, 1.05 + h, .86), (.056, .014, .056), 'ash', n=8, k=2, bone=n); b.shed('smoke', n, (x, 1.12 + h, .86), 'show attack', way=(0, 1, 0), cone=8, r=.03, k=.8, rate=5, speed=(1., 2.), colour=((.26, .22, .24), (.44, .38, .40)))
        if i % 2:
            b.shed('embers', n, (x, 1.12 + h, .86), 'show attack', (.44, .95), way=(0, 1, 0), cone=14, r=.04, k=1.2, rate=36, speed=(2., 4.)); b.shed('notes', n, (x, 1.12 + h, .86), 'show attack', way=(0, 1, 0), cone=24, r=.05, k=1., rate=5, colour=((1, .4, .25), (1, .8, .5)))
    [s.spike((x, 1.08, .74), (x * 1.12, 1.52, .66), .05, 'bone', n=5, steps=2, bone='Organ') for x in (-.98, .98)]; [s.blob((x * 1.02, .60, .64), (.085, .10, .07), 'bone', n=8, k=5, bone='Organ') for x in (-.94, .94)]; t = b.held('R', 'tip'); b.shed('sparkle', 'HandR', t, 'show idle attack strike', r=.03, k=.8, rate=14, colour=((1, .4, .2), (1, .85, .5))); b.shed('feathers', 'Hips', b.at('Hips'), 'arrive leave', r=.6, k=.9, rate=22, colour=((.14, .12, .18), (.30, .27, .38))); return b


@shot(159)
def _(s):
    grave(s); s.paint('ash', 'glow', C(1, .36, .16), hot=C(1, .85, .5), cool=C(.60, .10, .08)); s.blob((-.10, -.02, -.12), (.17, .13, .13), 'ash', n=9, k=5, rot=(0, 0, 24)); s.tube([(.05, .02, -.12), (.06, .42, -.10), (.06, .66, -.08)], [.026, .024, .022], 'dark', n=5); s.tube([(.06, .66, -.08), (.20, .54, -.04), (.24, .36, .04)], [.045, .050, .008], 'dark', n=5); [s.spike((-.10 + .08 * math.sin(a), -.02 + .07 * math.cos(a), -.04), (-.10 + .10 * math.sin(a), -.02 + .09 * math.cos(a), .62 + .12 * (i % 2)), .075, 'ash', n=5, steps=2) for i, a in enumerate((0, 1.26, 2.5, 3.77, 5.0))]


@moves(159)
def _(m):
    P = ['Pipe' + q for q in 'ABCDEFGHIJK']

    def play(c, a, z, n, k=1.0):        # the pipes jump by turns
        w = c.during(a, z)
        for i, j in enumerate(P):
            w.w(j, env=[(0, 0), (.08, 1), (.92, 1), (1, 0)], sy=(.05 * k, n, (i * .37) % 1), y=(.03 * k, n, (i * .37) % 1))
    def lead(c, a, z, n, amp=1.0):      # beating time
        w = c.during(a, z); e = [(0, 0), (.1, 1), (.9, 1), (1, 0)]; w.w('ArmR', e, rx=(24 * amp, n, 0, -84), rz=(20 * amp, n * .5, .1, 6)); w.w('ForeR', e, rx=(16 * amp, n, -.12, -26)); w.w('ArmL', e, rx=(20 * amp, n * .5, .3, -66), rz=(-16 * amp, n * .5, .1, -14))
    a = enter(m, 'whirl'); a.k('Organ', y=[(0, -3.6), (.34, -3.4), (.72, .10), (.82, -.03), (.9, 0)]); a.both('Arm*', rx=[(.60, 0), (.80, -120), (1, 0)])
    s = m.show; s.k('Chest', rx=[(0, 0), (.05, 30), (.10, 28), (.16, 0)]); s.k('ArmR', rx=[(.14, 0), (.19, -130), (.22, -60), (.24, 0)]); lead(s, .22, .52, 5); play(s, .22, .52, 6, .8); lead(s, .56, .88, 6, 1.5); play(s, .56, .90, 9, 1.7); s.k('Hips', ry=[(.24, 0), (.32, 20), (.42, -20), (.50, 0)]); s.both('Arm*', rx=[(.50, 0), (.545, -176), (.57, -176), (.60, 0)]); roar(s, .70, .20, up=22, jaw=22, chest=10); s.k('Chest', ry=[(.56, 0), (.64, 14), (.72, -14), (.80, 14), (.88, 0)])
    i = m.idle; breathe(i, 2, 1.); lead(i, 0, 1, 2, .5) if False else (i.w('ArmR', rx=(14, 2, 0, -56), rz=(8, 1, .1)), i.w('ForeR', rx=(10, 2, -.1, -30))); [i.w(j, sy=(.02, 2, (q * .37) % 1), y=(.012, 2, (q * .37) % 1)) for q, j in enumerate(P)]
    t = m.attack; t.both('Arm*', rx=[(0, 0), (.36, -176), (.46, -186), (.52, -62), (.62, -70), (.90, -40), (1, 0)], rz=[(0, 0), (.36, 26), (.52, 0), (1, 0)]); t.k('Chest', rx=[(0, 0), (.42, -16), (.53, 26), (.70, 14), (1, 0)]); play(t, .48, 1, 9, 2.2); [t.k(j, sy=[(0, 1), (.42, .88), (.52, 1.16), (.60, 1), (1, 1)]) for j in P]; t.during(.60, .94).w('ArmR', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], rx=(22, 5)); t.k('Jaw', rx=[(.46, 0), (.53, 22), (.7, 0)])
    k = m.strike; k.k('ArmR', rx=[(0, 0), (.3, -120), (.5, -120), (.6, -60), (1, 0)]); k.k('ArmL', rx=[(0, 0), (.3, -120), (.5, -120), (.6, -60), (1, 0)]); play(k, 0, .6, 4, 1.6)
    l = m.leave; l.k('Hips', ry=[(0, 0), (.10, 0), (.12, 0)]); l.k('Chest', rx=[(.04, 0), (.18, 44), (.32, 42), (.44, 0)]); l.k('ArmL', rx=[(.04, 0), (.18, -30), (.32, -30), (.44, 0)], ry=[(.04, 0), (.18, 40), (.32, 40), (.44, 0)]); l.k('ArmR', rx=[(.04, 0), (.18, 40), (.32, 40), (.44, 0)]); l.k('Organ', y=[(.40, 0), (.48, .06), (1, -3.6)]); away(m, 'whirl', .50)


# ------------------------------------------------------------------ 234: Eclipse Wraith
@hold('Scythe', long_=True)
def _(self, H, x):
    s = self.s; grave(s); t = self.pole(H, .02, 2.05, .028, knots=False); s.ringtube((t[0], t[1] - .04, t[2]), .05, .024, 'gold', n=8, k=4, rot=(90, 0, 0)); P = bend([np.array([t[0], t[1] - .02, t[2] + .06]), np.array([t[0], t[1] + .16, t[2] - .30]), np.array([t[0], t[1] + .10, t[2] - .72]), np.array([t[0], t[1] - .18, t[2] - 1.02])], 8); s.tube(P, [.05, .085, .10, .10, .092, .078, .058, .034, .003], 'glim', n=4, flat=(.18, 1))


@star(234, 'Eclipse Wraith', tall=3.7, does='charge', voice='Spirit', pitch=.6, see=.82)
def eclipse(b):
    b = figure('Spell_234', species='Hollow', build='Tall', skin=[.06, .05, .10], belly=[.08, .06, .12], main=[.12, .09, .18], second=[.20, .14, .30], trim=[1, .72, .34], outfit='Robe', hat='Hood', hatColor=[.10, .07, .15], ghost=True, ghostly=[.52, .34, .80], cape=True, extra=[.08, .06, .12], highCollar=True, right='Scythe', left='None', eyes=[1, .78, .35], glowEyes=True, gem=[1, .7, .3])
    s = b.s; grave(s); s.paint('corona', 'glow', C(1, .66, .26), hot=C(1, 1, .86), cool=C(.86, .28, .14)); c = b.at('Head') + [0, .22, .42]; b.j('Sun', 'Chest', c); s.blob(c, (.54, .54, .05), 'dark', n=20, k=4, bone='Sun'); s.ringtube(c, .56, .034, 'corona', n=24, k=5, bone='Sun')
    for i in range(16):                 # its rays
        a = i * math.tau / 16; L = .34 if i % 2 == 0 else .20; s.spike(c + [math.sin(a) * .58, math.cos(a) * .58, 0], c + [math.sin(a + .10) * (.58 + L), math.cos(a + .10) * (.58 + L), 0], .050, 'corona', n=4, steps=2, flat=(1, .4), bone='Sun')
    for i in range(3):                  # little moons going round it
        n = 'Moon%d' % i; b.j(n, 'Sun', c); p = c + [0, 0, 0]; s.blob(p, .070 - .012 * i, 'bone', n=8, k=5, bone=n)
    b.shed('glow', 'Sun', c + [0, 0, .06], 'arrive show idle attack strike leave', r=.02, k=1.7, rate=8, colour=((1, .55, .2), (1, .8, .4))); b.shed('embers', 'Sun', c, 'show attack', r=.6, k=1.1, rate=26, colour=((1, .5, .2), (1, .9, .5))); b.shed('smoke', 'Tail', b.at('Hips') + [0, -.6, 0], 'arrive show idle attack strike leave', r=.5, k=1.6, rate=16, colour=((.12, .08, .18), (.30, .18, .44))); q = b.held('R', 'tip'); b.shed('souls', 'HandR', q, 'show attack', r=.08, k=.9, rate=20, colour=((.7, .35, 1), (1, .75, .4))); b.shed('smoke', 'Bob', (0, 1.2, 0), 'attack', (.42, .60), r=.6, k=2.0, rate=120, colour=((.10, .06, .16), (.28, .16, .42))); b.shed('sparks', 'HandR', q, 'strike', (0, .3), r=.1, k=2., rate=260, colour=((.8, .4, 1), (1, .85, .5))); b.shed('embers', 'Bob', (0, 1., -.6), 'strike', (0, .4), r=.7, k=1.6, rate=160, speed=(2., 5.), colour=((1, .5, .2), (.8, .4, 1))); return b


@moves(234)
def _(m):
    def moons(c, n):
        for i in range(3):
            c.w('Moon%d' % i, x=(.76 + .12 * i, n + i % 2, i / 3), y=(.76 + .12 * i, n + i % 2, i / 3 + .25), z=(.16, n + i % 2, i / 3 + .1))
        c.k('Sun', rz=[(0, 0), (1, 360 if c.loops else 200)]) if not c.loops else c.k('Sun', rz=[(0, 0), (1, 45)])
    a = m.arrive; grow(a, .30, .74); moons(a, 2); a.k('Sun', s=[(0, .02), (.10, .1), (.36, 2.2), (.62, 1.5), (.86, 1)] if False else [(0, 1), (1, 1)]); a.k('Bob', y=[(0, 1.6), (.34, 1.4), (.70, .0), (.86, .24), (1, .16)]); a.k('ArmL', rx=[(.4, -150), (.7, -90), (1, 0)], rz=[(.4, -40), (1, 0)])
    s = m.show; moons(s, 4); s.w('Bob', y=(.07, 3, 0, .16)); s.k('Sun', s=[(0, 1), (.44, 1), (.52, .72), (.60, 1.5), (.84, 1.42), (.96, 1)], y=[(.50, 0), (.60, .16), (.84, .14), (.96, 0)]); s.k('ArmL', rx=[(0, 0), (.10, -90), (.22, -94), (.32, 0), (.50, 0), (.60, -150), (.84, -146), (.96, 0)], rz=[(.08, 0), (.14, -20), (.22, 20), (.32, 0), (.60, -30), (.84, -30), (.96, 0)]); s.k('ArmR', rx=[(0, 0), (.26, 0), (.32, -96), (.46, -96), (.54, 0), (.60, -40), (.84, -40), (.96, 0)], rz=[(.52, 0), (.60, 58), (.84, 54), (.96, 0)]); s.grip('R', on=None, ry=[(.28, 0), (.48, 720), (1, 720)], rz=[(0, 0), (.30, 0), (.34, -70), (.46, -70), (.54, 0), (1, 0)]); s.k('Head', rx=[(.44, 0), (.52, 24), (.60, -12), (.84, -8), (.95, 0)]); s.k('Bob', y=[(.46, 0), (.52, -.16), (.60, .45), (.84, .4), (.97, 0)]); m.cries.append(.62)
    i = m.idle; moons(i, 1); i.w('Bob', y=(.08, 1, 0, .16)); breathe(i, 1, 1.3); i.k('ArmL', rx=[(0, 0), (.5, -18), (1, 0)]); i.w('Tail', rx=(9, 1), rz=(8, 1, .25))
    t = m.attack; moons(t, 3); t.k('Bob', y=[(0, .16), (.30, .5), (.46, .3), (1, .20)], s=[(.38, 1), (.50, .04), (.84, .04), (.92, 1.08), (1, 1)], ry=[(.36, 0), (.50, 540), (.84, 540), (.94, 720), (1, 720)]); t.k('Sun', s=[(0, 1), (.30, 1.3), (.42, 1.3), (.52, 1), (1, 1.2)]); t.k('ArmR', rx=[(0, 0), (.30, -120), (.84, -196), (.94, -200), (1, -90)], rz=[(0, 0), (.30, 40), (.9, 30), (1, -6)]); t.grip('R', on='Chest', rx=[(0, 0), (.30, -30), (.92, -96), (1, 30)]); t.k('Chest', rx=[(.8, 0), (.92, -20), (1, 24)], ry=[(.8, 0), (.92, -36), (1, 26)]); t.k('ArmL', rx=[(.1, 0), (.3, -80), (.9, -40), (1, 30)])
    k = m.strike; moons(k, 1); k.k('Bob', y=[(0, .20), (1, .16)]); k.k('ArmR', rx=[(0, -90), (.14, -24), (.5, -20), (1, 0)], rz=[(0, -6), (.14, -40), (.5, -36), (1, 0)]); k.grip('R', on='Chest', rx=[(0, 30), (.14, 96), (.5, 90), (1, 0)]); k.k('Chest', rx=[(0, 24), (.14, 34), (.5, 28), (1, 0)], ry=[(0, 26), (.14, 44), (.5, 38), (1, 0)]); k.k('ArmL', rx=[(0, 30), (.5, 30), (1, 0)])
    l = m.leave; moons(l, 2); l.k('ArmL', rx=[(.02, 0), (.12, -96), (.26, -96), (.40, 0)], rz=[(.10, 0), (.16, 26), (.24, -26), (.34, 0)]); l.k('Head', rx=[(.04, 0), (.16, 16), (.30, 16), (.42, 0)]); l.k('Bob', y=[(0, .16), (.40, .3), (1, 1.4)]); shrink(l, .50, .96); l.k('Sun', s=[(.44, 1), (.70, 1.7), (.96, .05)])
