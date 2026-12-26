"""The creatures of the spells that belong to no school."""
from performance import *          # noqa: F401,F403  (the moves)
from spellkit import *             # noqa: F401,F403  (the workshop)


# ------------------------------------------------------------------ 201: Mend (it mends)
@star(201, 'Mend', tall=1.9, does='stay', voice='Spirit', pitch=1.7, see=.98)
def hummingbird(b):
    b.coat('Songbird', skin=[.30, .84, .62], belly=[1, .96, .88], mark=[.96, .34, .52], eyes=[.2, .14, .2], brows=0); s = b.s; s.flies = True; b.paint('quillA', 'leaf', C(.40, .92, .78), color2=C(.95, 1, .80), veins=False); b.paint('covert', 'leaf', C(.24, .70, .62), color2=C(.5, .94, .72), veins=False); b.paint('thread', 'glow', C(1, .86, .45), hot=C(1, 1, .9), cool=C(1, .55, .5)); b.paint('throat', 'gem', C(1, .32, .50)); b.paint('steel', 'metal', C(.86, .88, .96))
    b.trunk([(.40, 1.02, .04, .04, .04), (.26, 1.06, .10, .09, .10), (.06, 1.14, .17, .15, .17), (-.14, 1.26, .19, .17, .19), (-.28, 1.38, .14, .14, .14), (-.34, 1.46, .10, .10, .10)], 'skin', (0, 1.10, .14), (0, 1.22, -.10), n=12); b.j('Neck', 'Chest', (0, 1.42, -.28)); b.j('Head', 'Neck', (0, 1.50, -.32)); s.tube([(0, 1.38, -.26), (0, 1.52, -.33)], [.13, .11], 'skin', n=9, bone='Neck'); put = b.head((0, 1.52, -.33), (6, 0, 0), .84); s.blob((0, 1.37, -.38), (.10, .10, .06), 'throat', n=9, k=4, rot=(-30, 0, 0), bone='Neck')
    s.spike(put((0, .22, -.30)), put((0, .20, -1.20)), .034, 'steel', n=6, steps=2, bone='Head'); q = put((0, .20, -1.12)); s.ringtube(put((0, .215, -.52)), .034, .010, 'thread', n=7, k=3, bone='Head')        # its beak's a needle, and what trails from the eye of it is thread
    b.tail([put((0, .215, -.52)), put((.10, .10, -.40)), put((.30, .0, -.1)), put((.52, .10, .35)), put((.66, .34, .8))], [.012, .012, .011, .010, .004], 'thread', joints=4, n=4, steps=10, root='Head', name='Thread', loose=(.06, .12, .0008))
    for side, x in SIDES:
        b.feathered(side, (.13, 1.36, -.12), .92, .34, ('skin', ['quillA'], 'covert'), rows=(9, 7), arm=.036); [b.j('Leg' + side, 'Hips', (x * .07, 1.02, .06))]; s.tube([(x * .07, 1.04, .06), (x * .07, .92, .02)], [.022, .012], 'mark', n=5, bone='Leg' + side); s.blob((x * .07, .90, .0), (.022, .016, .034), 'mark', n=5, k=3, bone='Leg' + side)
    for i in range(5):
        a = (i - 2) / 2; s.slab([(-.03, 0), (.03, 0), (.05, .30), (0, .44 - .08 * abs(a)), (-.05, .30)], .010, 'quillA' if i % 2 else 'covert', c=(a * .03, 1.03, .36), rot=euler(108, 0, 0) @ euler(0, 0, -a * 22), bone='Hips')
    b.shed('sparkle', 'Head', q, 'arrive show idle attack strike leave', r=.03, k=.9, rate=18, colour=((1, .9, .5), (1, 1, 1))); b.shed('hearts', 'Chest', (0, 1.3, 0), 'show attack', (.46, .9), r=.6, rate=12); b.shed('sparkle', 'Chest', (0, 1.3, 0), 'show attack', (.44, .9), r=.8, k=1.1, rate=34, colour=((.5, 1, .8), (1, 1, .85))); b.shed('glow', 'Chest', (0, 1.3, 0), 'show attack', (.46, .9), r=.02, k=1.5, rate=9, colour=((.5, 1, .8), (1, 1, .8))); b.mark('mouth', 'Head', q); return b


@shot(201)
def _(s):
    s.paint('thread', 'glow', C(1, .86, .45), hot=C(1, 1, .9), cool=C(1, .55, .5)); s.paint('heart', 'glow', C(1, .40, .56), hot=C(1, .9, .9), cool=C(.8, .1, .3)); s.paint('steel', 'metal', C(.86, .88, .96)); s.spike((0, 0, .10), (0, 0, -.60), .035, 'steel', n=6, steps=1); s.ringtube((0, 0, .12), .045, .012, 'steel', n=8, k=3); s.tube([(math.sin(t * 9) * .10 * t, math.cos(t * 9) * .10 * t, .14 + .9 * t) for t in np.linspace(0, 1, 12)], .014, 'thread', n=4); [s.blob((x * .055, .13, -.05), (.075, .07, .05), 'heart', n=8, k=4) for x in (-1, 1)]; s.spike((0, .14, -.05), (0, -.03, -.05), .10, 'heart', n=6, steps=2, flat=(1, .5))


@moves(201)
def _(m):
    buzz = lambda c, n, amp=46, env=None: flap(c, n, amp=amp, mid=6, bob=0, fold=12, env=env)
    a = m.arrive; a.k('Bob', x=[(0, -2.4), (.22, 1.5), (.40, -.9), (.56, .4), (.70, 0)], y=[(0, 1.6), (.22, .2), (.40, .9), (.56, .1), (.70, .15), (1, .05)], z=[(0, -2.6), (.40, -.6), (.70, 0)], ry=[(0, 70), (.18, 70), (.28, -70), (.38, -70), (.46, 50), (.60, 0)], rz=[(0, 20), (.22, -20), (.40, 14), (.60, 0)]); buzz(a, 19)
    s = m.show; buzz(s, 47); s.w('Bob', y=(.04, 6, 0, .05)); s.k('Bob', x=[(.04, 0), (.10, .5), (.18, -.5), (.26, .5), (.34, -.5), (.40, 0)], y=[(.04, 0), (.10, .5), (.18, .1), (.26, -.2), (.34, .3), (.40, 0), (.56, 0), (.64, .4), (.84, .36), (.96, 0)], rz=[(.04, 0), (.10, -24), (.18, 24), (.26, -24), (.34, 24), (.40, 0)], ry=[(.42, 0), (.60, 720), (1, 720)]); s.k('Neck', rx=[(.56, 0), (.64, -18), (.84, -14), (.95, 0)]); s.k('Hips', rx=[(.56, 0), (.64, -22), (.84, -18), (.95, 0)]); m.cries.append(.64)
    i = m.idle; buzz(i, 23); i.w('Bob', y=(.05, 2, 0, .05), x=(.05, 1)); i.w('Neck', ry=(12, 1)); i.both('Leg*', rx=20)
    t = m.attack; buzz(t, 21); t.k('Bob', z=[(0, 0), (.40, -.7), (.52, .55), (.66, .30), (1, 0)], y=[(0, .05), (.40, .4), (.52, 0), (1, .05)], rx=[(0, 0), (.40, -26), (.52, 22), (.70, 0)]); t.k('Neck', rx=[(.1, 0), (.42, -16), (.52, 18), (.70, 0)])
    k = m.strike; buzz(k, 11); k.k('Bob', y=[(0, .05), (.3, .4), (.6, .05)], ry=[(.1, 0), (.7, 360), (1, 360)])
    l = m.leave; buzz(l, 15); l.k('Neck', rx=[(.02, 0), (.12, 26), (.24, 26), (.34, 0)]); l.k('Bob', x=[(.36, 0), (.52, .8), (.68, -.6), (1, 3.2)], y=[(0, .05), (.36, .05), (.52, .7), (.68, 1.2), (1, 5)], z=[(.4, 0), (1, 3.5)], ry=[(.36, 0), (.50, 60), (.62, -60), (.8, 50), (1, 60)]); shrink(l, .78, 1)


# ------------------------------------------------------------------ 204: Second Wind (it mends)
@star(204, 'Second Wind', tall=2.2, does='stay', voice='Spirit', pitch=1.55, see=1)
def zephyr(b):
    b.coat('Mouse', skin=[.84, .90, 1], belly=[1, 1, 1], mark=[.62, .74, .94], eyes=[.25, .45, .85], brows=6); s = b.s; s.flies = True; b.paint('cloudA', 'plain', C(.96, .98, 1), brush=.16, edge=.3); b.paint('cloudB', 'plain', C(.80, .88, 1), brush=.16, edge=.3); b.paint('gale', 'glow', C(.62, .88, 1), hot=C(1, 1, 1), cool=C(.36, .62, .98)); b.paint('blush', 'plain', C(1, .72, .80), brush=.1)
    b.j('Hips', 'Bob', (0, .74, .10)); b.j('Chest', 'Hips', (0, 1.00, 0)); b.j('Head', 'Chest', (0, 1.16, -.10))
    for i, (x, y, z, r) in enumerate(((0, .74, .10, .42), (-.42, .66, .16, .30), (.42, .66, .16, .30), (-.22, .60, -.20, .27), (.22, .60, -.20, .27), (0, .58, .44, .30), (-.66, .58, .22, .19), (.66, .58, .22, .19), (0, .98, .16, .33))):      # the cloud it rides (and mostly is)
        s.blob((x, y, z), (r, r * .82, r * .92), 'cloudA' if i % 2 == 0 else 'cloudB', n=10, k=5, bone='Hips' if i != 8 else 'Chest')
    put = b.head((0, 1.16, -.10), (0, 0, 0), 1.35)
    for side, x in SIDES:               # cheeks full of wind
        n = b.j('Cheek' + side, 'Head', put((x * .15, .15, -.13))); s.blob(put((x * .15, .15, -.13)), (.16, .15, .14), 'skin', n=10, k=5, bone=n); s.blob(put((x * .235, .14, -.17)), (.060, .055, .040), 'blush', n=7, k=3, bone=n)
        S = np.array([x * .295, 1.02, -.12]); b.arm(side, S, S + [x * .14, -.06, -.12], S + [x * .08, .02, -.30], (.085, .072, .060, .056), 'skin', 'none'); s.blob(S + [x * .08, .02, -.34], .078, 'skin', n=8, k=4, bone='Hand' + side)
    for i in range(3):                  # a forelock of wind, and a tail that curls away
        P = [put((.05 * (i - 1), .44, -.06)), put((.10 * (i - 1), .66, .02)), put((.20 * (i - 1) + .06, .74, .20)), put((.16 * (i - 1) + .16, .62, .34))]; b.tail(P, [.055, .060, .045, .008], 'gale', joints=2, n=5, steps=6, root='Head', name='Lock%s' % 'ABC'[i], loose=(.08, .16, .0005))
    b.tail([(0, .62, .62), (.20, .46, .98), (-.16, .40, 1.26), (.10, .56, 1.50)], [.16, .13, .09, .015], 'cloudB', joints=3, n=7, steps=9, loose=(.08, .18, .0005)); m = put((0, .14, -.36)); b.mark('mouth', 'Head', m)
    b.shed('mist', 'Hips', (0, .5, .2), 'arrive show idle attack strike leave', r=.5, k=1.1, rate=14); b.shed('swirls', 'Head', m, 'show', (.54, .82), way=(0, .1, -1), cone=14, r=.05, k=1.2, rate=30, speed=(3., 6.)); b.shed('mist', 'Head', m, 'show', (.54, .82), way=(0, .1, -1), cone=16, r=.05, k=1.2, rate=60, speed=(3., 6.)); b.shed('swirls', 'Head', m, 'attack', (.48, .90), way=(0, 0, -1), cone=12, r=.05, k=1.4, rate=36, speed=(4., 8.)); b.shed('hearts', 'Head', m, 'attack', (.48, .90), way=(0, .1, -1), cone=18, r=.06, k=1., rate=22, speed=(3., 6.)); b.shed('sparkle', 'Chest', (0, 1.1, 0), 'show attack', r=.8, k=1., rate=16, colour=((.6, .9, 1), (1, 1, 1))); return b


@shot(204)
def _(s):
    s.paint('gale', 'glow', C(.62, .88, 1), hot=C(1, 1, 1), cool=C(.36, .62, .98)); s.paint('heart', 'glow', C(1, .50, .64), hot=C(1, .9, .9), cool=C(.8, .2, .4))
    for k in range(3):
        s.tube([(math.sin(t * 6 + k * 2.09) * (.08 + .22 * t), math.cos(t * 6 + k * 2.09) * (.08 + .22 * t), -.25 + 1.0 * t) for t in np.linspace(0, 1, 9)], [.02, .05, .06, .06, .05, .04, .03, .02, .003], 'gale', n=5)
    [s.blob((x * .055, .05, -.12), (.075, .07, .05), 'heart', n=8, k=4) for x in (-1, 1)]; s.spike((0, .06, -.12), (0, -.11, -.12), .10, 'heart', n=6, steps=2, flat=(1, .5))


@moves(204)
def _(m):
    puff = lambda c, ks: (c.both('Cheek*', s=[(t, 1 + .75 * v) for t, v in ks]), c.k('Head', s=[(t, 1 + .10 * v) for t, v in ks]))
    a = m.arrive; a.k('Bob', x=[(0, 3.6), (.60, -.2), (.74, .05), (.84, 0)], z=[(0, -3), (.60, 0)], y=[(0, 1.4), (.30, .3), (.60, .5), (.80, .12), (1, .15)], rz=[(0, -20), (.56, 12), (.80, 0)], ry=[(0, -60), (.60, 0)]); a.k('Hips', sx=[(0, 1.3), (.56, 1.2), (.68, .86), (.80, 1.05), (.9, 1)]); puff(a, [(0, .6), (.60, .6), (.72, 0)])
    s = m.show; s.w('Bob', y=(.06, 3, 0, .15)); s.k('Head', rz=[(0, 0), (.07, 14), (.14, -14), (.20, 0)], rx=[(.20, 0), (.50, -16), (.57, 10), (.82, 8), (.93, 0)]); s.both('Arm*', rx=[(.02, 0), (.08, -70), (.16, -70), (.22, 0), (.30, -30), (.50, -56), (.57, -30), (.82, -30), (.94, 0)], rz=[(.02, 0), (.08, 20), (.12, -10), (.16, 20), (.22, 0)]); puff(s, [(0, 0), (.20, 0), (.28, .45), (.32, .35), (.40, .95), (.44, .85), (.52, 1.55), (.57, -.10), (.82, -.12), (.92, 0)]); s.k('Chest', s=[(.20, 1), (.52, 1.16), (.58, .94), (.82, .94), (.93, 1)]); s.k('Jaw', rx=[(.54, 0), (.58, 18), (.81, 16), (.88, 0)]); s.k('Bob', z=[(.50, 0), (.60, -.35), (.82, -.4), (.95, 0)], y=[(.40, 0), (.52, .3), (.60, 0)]); m.cries.append(.60)
    i = m.idle; i.w('Bob', y=(.08, 1, 0, .15), rz=(4, 1, .25)); breathe(i, 2, 1.4); puff(i, [(0, 0), (.3, .3), (.5, 0), (.8, .3), (1, 0)]); i.both('Arm*', rx=[(0, 0), (.5, -14), (1, 0)])
    t = m.attack; puff(t, [(0, 0), (.20, .5), (.26, .4), (.45, 1.6), (.52, -.10), (.88, -.12), (1, 0)]); spit(t, .5, .34, .38, jaw=20, back=16); t.k('Chest', s=[(0, 1), (.45, 1.18), (.53, .92), (.88, .94), (1, 1)]); t.k('Bob', y=.15, z=[(.1, 0), (.44, -.3), (.55, .10), (.90, -.25), (1, 0)]); t.both('Arm*', rx=[(.1, 0), (.42, -40), (.52, -76), (.88, -70), (1, 0)])
    k = m.strike; k.w('Bob', y=(.06, 2, 0, .15)); k.both('Arm*', rx=[(0, 0), (.15, -90), (.30, -60), (.45, -90), (.60, -60), (.75, -90), (1, 0)], ry=[(0, 0), (.15, -20), (.75, -20), (1, 0)]); k.k('Head', rz=[(0, 0), (.3, 12), (.6, -12), (1, 0)])
    l = m.leave; l.k('ArmR', rx=[(.02, 0), (.10, -130), (.32, -130), (.42, 0)], rz=[(.08, 0), (.14, 24), (.20, -14), (.26, 24), (.32, 0)]); puff(l, [(.36, 0), (.50, 1.5), (.56, 0), (1, 0)]); l.k('Bob', y=[(0, .15), (.50, .10), (1, 5)], z=[(.52, 0), (1, 5)], x=[(.52, 0), (.7, .8), (1, -1.5)], rz=[(.52, 0), (1, 360)]); l.k('Hips', sx=[(.50, 1), (.60, 1.3)]); shrink(l, .80, 1)
