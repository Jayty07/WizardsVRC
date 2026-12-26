"""Ice's creatures."""
from performance import *          # noqa: F401,F403  (the moves)
from spellkit import *             # noqa: F401,F403  (the workshop)

WHITE, PALE, BLUE, DEEP = C(.96, .98, 1), C(.74, .90, 1), C(.36, .66, .96), C(.12, .24, .52)


def frost(b):
    b.paint('ice', 'gem', C(.62, .88, 1)); b.paint('iceB', 'gem', C(.34, .66, .98)); b.paint('snow', 'plain', C(.97, .99, 1), brush=.10, edge=.3); b.paint('chill', 'glow', C(.55, .90, 1), hot=C(1, 1, 1), cool=C(.22, .52, .95)); b.paint('steel', 'metal', C(.72, .80, .90)); b.paint('dark', 'plain', C(.10, .14, .26))


def crystals(s, at, n, r, h, bone, seed=0, mat=('ice', 'iceB'), lean=.6):
    """A cluster of ice grown out of something."""
    for i in range(n):
        a = i * 2.4 + seed; q = r * math.sqrt(i / max(1, n)); k = h * (1 - .55 * i / n); p = np.array(at) + [math.sin(a) * q, 0, math.cos(a) * q]; s.gem(p + [0, k * .30, 0], k * .20, k, mat[i % len(mat)], n=6, rot=(math.degrees(math.cos(a) * q / max(r, .01) * lean), 0, -math.degrees(math.sin(a) * q / max(r, .01) * lean)), bone=bone)


# ------------------------------------------------------------------ 112: Frost Shard
@star(112, 'Frost Shard', tall=1.9, free=('Ice',), does='stay', voice='Biped', pitch=1.45, see=1)
def juggler(b):
    b = figure('Spell_112', species='Weasel', build='Slim', skin=[.94, .95, 1], belly=[1, 1, 1], mark=[.58, .66, .82], hair=[1, 1, 1], outfit='Vest', main=[.16, .30, .58], second=[.92, .95, 1], trim=[.96, .80, .36], hat='Bowler', hatColor=[.14, .24, .48], scarf=True, extra=[.40, .80, 1], right='None', left='None', gem=[.5, .9, 1], eyes=[.35, .75, 1], brows=6)
    frost(b.s); mid = np.array([0, 1.72, -.44])
    for i in range(5):                  # five shards going round before it: it keeps them up
        n = 'Ice%d' % i; b.j(n, 'Chest', mid); b.s.gem(mid, .060, .30, 'ice' if i % 2 else 'iceB', n=6, rot=(10 * i, 0, 14 * i), low=.5, bone=n); b.shed('sparkle', n, mid, 'show idle', r=.04, k=.7, rate=5, colour=((.6, .9, 1), (1, 1, 1)))
    b.shed('snow', 'Hips', (0, .9, 0), 'arrive show leave', r=.6, k=.8, rate=16); b.shed('ice', 'Chest', mid, 'attack', (.46, .62), way=(0, .1, -1), cone=20, r=.25, k=1.2, rate=160, speed=(3., 6.)); b.shed('mist', 'Chest', mid, 'show', (.62, .84), r=.2, k=.8, rate=22); return b


@shot(112)
def _(s):
    frost(s); s.gem((0, 0, 0), .10, .74, 'ice', n=6, rot=(-90, 0, 0), low=.35); s.gem((.09, .02, .10), .05, .34, 'iceB', n=5, rot=(-84, 0, 0)); s.gem((-.08, -.04, .14), .045, .30, 'iceB', n=5, rot=(-98, 0, 0))


@moves(112)
def _(m):
    a = enter(m, 'whirl'); a.both('Arm*', rz=[(0, 80), (.6, 80), (.8, 0)])

    def round_(c, turns, r=(.34, .42), env=None, out=0):
        for i in range(5):
            c.w('Ice%d' % i, env, x=(r[0], turns, i / 5), y=(r[1], turns, i / 5 + .25, .16)); c.k('Ice%d' % i, rx=[(0, 0), (1, 360 * max(1, round(turns)))])
    round_(m.arrive, 2, env=[(0, 0), (.6, .1), (.9, 1), (1, 1)]); s = m.show                      # it juggles, faster, on one foot, spins under them and catches them all in a fan
    round_(s, 8, env=[(0, 1), (.62, 1), (.70, 0), (.90, 0), (1, 1)]); s.wboth('Arm*', env=[(0, 1), (.62, 1), (.68, 0)], odd=True, rx=(16, 8, 0, -62), rz=(8, 8, .2, 6)); s.both('Fore*', rx=[(0, -34), (.62, -34), (.70, 0), (.92, 0), (1, -34)]); s.foot('R', [(.14, (0, 0, 0)), (.20, (0, .30, .16)), (.40, (0, .34, .20)), (.46, (0, 0, 0))]); s.k('Head', rx=[(0, -10), (.60, -14), (.70, 6), (1, -10)])
    twirl(s, .47, .60, 1, .30); s.air([(.47, 0), (.50, 1), (.57, 1), (.60, 0)])
    for i in range(5):                  # (the fan)
        f = (i - 2) / 2; s.k('Ice%d' % i, x=[(.62, 0), (.72, .62 * f), (.90, .62 * f), (1, 0)], y=[(.62, 0), (.72, .52 - .22 * abs(f)), (.90, .52 - .22 * abs(f)), (1, 0)], rz=[(.62, 0), (.72, -44 * f), (.90, -44 * f), (1, 0)])
    s.both('Arm*', rx=[(.66, 0), (.72, -120), (.90, -120), (1, 0)], rz=[(.66, 0), (.72, 40), (.90, 40), (1, 0)]); s.during(.7, .92).w('Head', env=[(0, 0), (.2, 1), (.8, 1), (1, 0)], rz=(5, 2)); m.cries.append(.74)
    i = m.idle; round_(i, 2); i.wboth('Arm*', odd=True, rx=(16, 2, 0, -62), rz=(8, 2, .2, 6)); i.both('Fore*', rx=-34); i.k('Head', rx=-10); i.w('Hips', rz=(2, 2))
    t = m.attack; round_(t, 2, env=[(0, 1), (.26, 1), (.40, .2), (.50, 0), (1, 0)])
    for q in range(5):
        t.k('Ice%d' % q, z=[(.38, 0), (.46, .30), (.52, -.0), (.56, .4)], s=[(.50, 1), (.53, .02), (.78, .02), (.96, 1)])
    hurl(t, 'R', .5, .30, 40); hurl(t, 'L', .62, .22, 0) if False else None; t.k('Hips', ry=[(.2, 0), (.42, 20), (.54, -20), (.9, 0)]); hop(t, .40, .54, .18, .08)
    k = m.strike; round_(k, 1, env=[(0, 0), (.5, 1), (1, 1)]); k.both('Arm*', rx=[(0, 0), (.4, -62), (1, -62)]); hop(k, .10, .34, .26)
    l = away(m, 'whirl', .56); round_(m.leave, 2, env=[(0, 1), (.4, .3), (.6, 0), (1, 0)]); l = m.leave; l.k('Chest', rx=[(.16, 0), (.30, 44), (.42, 40), (.54, 0)]); l.k('ArmR', rx=[(.10, 0), (.22, -150), (.30, -50), (.44, -40), (.54, 0)], rz=[(.2, 0), (.3, -50), (.44, -50), (.54, 0)]); l.k('ArmL', rx=[(.16, 0), (.3, 40), (.44, 40), (.54, 0)])


# ------------------------------------------------------------------ 116: Hoarfrost Gale
@star(116, 'Hoarfrost Gale', tall=2.9, does='stay', voice='Deep', pitch=.9, see=1)
def norther(b):
    b = figure('Spell_116', species='Walrus', build='Hulking', skin=[.62, .78, .92], belly=[.92, .97, 1], mark=[.34, .52, .76], hair=[.97, .99, 1], outfit='Vest', main=[.20, .34, .62], second=[.62, .78, .92], trim=[.92, .97, 1], hat='FurCap', hatColor=[.94, .97, 1], sash=True, extra=[.40, .80, 1], ghost=True, ghostly=[.72, .92, 1], beard='Long', right='None', left='None', gem=[.5, .9, 1], eyes=[.4, .9, 1], glowEyes=True, brows=14)
    frost(b.s); e = b.at('Jaw') + [0, .02, -.34]
    for side, x in SIDES:               # tusks of ice
        p = b.at('Head') + [x * .085, .13, -.40]; b.s.tube([p, p + [x * .03, -.16, -.06], p + [x * .035, -.34, -.03], p + [x * .01, -.48, .03]], [.040, .036, .026, .005], 'ice', n=6, bone='Head')
    for i in range(6):                  # icicles in its moustache
        x = (i - 2.5) * .055; p = b.at('Head') + [x, .06 - .02 * abs(i - 2.5), -.42]; b.s.spike(p, p + [x * .2, -.20 - .05 * (i % 2), 0], .022, 'ice', n=5, bone='Head')
    b.shed('mist', 'Tail', b.at('Hips') + [0, -.45, 0], 'arrive show idle attack strike leave', r=.35, k=1.1, rate=16); b.shed('swirls', 'Tail', b.at('Hips') + [0, -.35, 0], 'show idle attack strike', r=.40, rate=5); b.shed('snow', 'Chest', b.at('Chest') + [0, .3, 0], 'arrive show idle attack strike leave', r=1.0, k=1.0, rate=22)
    b.shed('mist', 'Head', e, 'show', (.56, .80), way=(0, .1, -1), cone=14, r=.06, k=1.4, rate=70, speed=(4., 7.)); b.shed('snow', 'Head', e, 'show', (.56, .80), way=(0, .1, -1), cone=18, r=.06, k=1.3, rate=90, speed=(4., 8.)); b.shed('mist', 'Head', e, 'attack', (.48, .88), way=(0, 0, -1), cone=16, r=.08, k=1.8, rate=100, speed=(5., 9.)); b.shed('ice', 'Head', e, 'attack', (.48, .88), way=(0, 0, -1), cone=18, r=.10, k=1.2, rate=80, speed=(5., 10.)); return b


@shot(116)
def _(s):
    frost(s)
    for k in range(3):                  # a curl of driven snow
        P = [(math.sin(t * 5 + k * 2.09) * (.10 + .34 * t), math.cos(t * 5 + k * 2.09) * (.10 + .30 * t), -.25 + 1.0 * t) for t in np.linspace(0, 1, 9)]; s.tube(P, [.04, .10, .14, .16, .15, .12, .09, .05, .01], 'snow' if k else 'ice', n=6, flat=(1, .6))
    s.gem((0, 0, -.18), .10, .44, 'ice', n=6, rot=(-90, 0, 0))


@moves(116)
def _(m):
    a = m.arrive; grow(a, 0, .55); a.k('Bob', ry=[(0, -1080), (.62, 0), (1, 0)], y=[(0, 0), (.4, .5), (.7, .12), (1, .15)]); a.both('Arm*', rx=[(.5, 0), (.70, -60), (1, 0)], rz=[(.4, 0), (.70, 70), (1, 10)])
    s = m.show; s.w('Bob', y=(.06, 3, 0, .16)); s.k('Chest', s=[(0, 1), (.14, 1.05), (.22, 1.03), (.30, 1.12), (.38, 1.09), (.50, 1.26), (.56, .98), (.80, .94), (.9, 1)], rx=[(0, 0), (.50, -16), (.58, 16), (.80, 14), (.92, 0)]); s.k('Head', rx=[(0, 0), (.50, -12), (.58, -8), (.80, -8), (.92, 0)]); s.both('Arm*', rz=[(0, 10), (.2, 44), (.50, 82), (.57, 20), (.80, 14), (1, 10)], rx=[(0, 0), (.50, -20), (.57, -96), (.80, -90), (1, 0)]); roar(s, .68, .24, up=0, jaw=28, chest=0); s.k('Hips', ry=[(.58, -16), (.80, 16), (.92, 0), (1, 0)] if False else [(.54, 0), (.60, -16), (.80, 16), (.92, 0)])
    i = m.idle; i.w('Bob', y=(.07, 1, 0, .16)); breathe(i, 2, 1.5); i.both('Arm*', rz=[(0, 10), (.5, 22), (1, 10)]); i.w('Tail', rx=(8, 1), rz=(9, 1, .25))
    t = m.attack; t.k('Bob', y=.16); spit(t, .5, .34, .38, jaw=30, back=20); t.k('Chest', s=[(0, 1), (.42, 1.30), (.54, .96), (.88, .92), (1, 1)]); t.both('Arm*', rz=[(0, 10), (.40, 86), (.52, 18), (.88, 14), (1, 10)], rx=[(0, 0), (.40, 10), (.52, -98), (.88, -92), (1, 0)]); t.k('Hips', ry=[(.46, 0), (.54, -12), (.86, 14), (1, 0)], z=[(.1, 0), (.44, -.24), (.56, .16), (1, 0)])
    k = m.strike; k.k('Bob', y=.16); k.k('Chest', rx=[(0, 0), (.2, -8), (.5, 6), (1, 0)]); k.both('Arm*', rz=[(0, 10), (.3, 40), (1, 10)]); k.during(.1, .8).w('Chest', env=[(0, 0), (.2, 1), (.8, 1), (1, 0)], y=(.03, 5)); k.k('Jaw', rx=[(.1, 0), (.2, 22), (.7, 20), (.9, 0)])
    l = m.leave; l.k('Bob', y=[(0, .16), (.4, .2), (1, 2.4)], ry=[(.35, 0), (1, 1440)]); shrink(l, .45, 1); l.k('ArmR', rx=[(0, 0), (.12, -160), (.34, -160), (.48, 0)], rz=[(.12, 0), (.18, 22), (.24, -16), (.30, 22), (.36, 0)])


# ------------------------------------------------------------------ 118: Frost Wyvern
@star(118, 'Frost Wyvern', tall=3.4, does='passing', voice='Beast', pitch=.8, see=.95)
def wyvern(b):
    b.coat('Draconian', skin=[.42, .70, .94], belly=[.92, .97, 1], mark=[.18, .36, .70], horn=[.90, .97, 1], eyes=[.6, 1, 1], brows=18); frost(b); b.paint('web', 'leather', C(.60, .82, 1)); b.paint('bone', 'skin', C(.30, .54, .84))
    b.trunk([(.72, 1.30, .11, .11, .11), (.52, 1.32, .24, .22, .24), (.22, 1.38, .33, .28, .32), (-.10, 1.48, .37, .32, .37), (-.38, 1.60, .29, .28, .30), (-.52, 1.68, .18, .18, .18)], 'skin', (0, 1.36, .34), (0, 1.48, -.14), n=13)
    b.neck([(0, 1.62, -.34), (0, 1.92, -.62), (0, 2.18, -.66), (0, 2.30, -.84)], [.26, .19, .155, .15], 'skin', names=('Neck', 'Neck2'), steps=9); put = b.head((0, 2.32, -.84), (8, 0, 0), 1.12)
    for side, x in SIDES:
        b.skinned(side, (.22, 1.70, -.20), 1.95, .95, ('bone', 'web'), rise=.52, back=.62, fingers=4, r=.062, ragged=.05); b.leg('', side, [(.20, 1.28, .26), (.28, .92, .02), (.26, .46, .26), (.26, .24, .18)], [.18, .14, .075, .070], 'skin', foot='talon', r=.085, parent='Hips', haunch=((.21, 1.16, .20), (.17, .30, .22)))
        b.shed('mist', 'Wing3' + side, (x * 1.8, 1.95, -.1), 'arrive show idle attack strike leave', r=.2, k=.8, rate=9); b.shed('snow', 'Wing2' + side, (x * 1.2, 1.7, .1), 'arrive show idle attack strike leave', r=.6, rate=12)
    P = b.tail([(0, 1.30, .70), (0, 1.12, 1.16), (0, .98, 1.62), (0, 1.10, 2.08)], [.13, .095, .060, .030], 'skin', joints=4, n=8, steps=11, loose=(.09, .20, .002)); crystals(b.s, (0, 1.12, 2.06), 5, .10, .34, 'Tail4', lean=1.4)
    b.spikes([(0, 2.10, -.56), (0, 1.90, -.44), (0, 1.86, -.20), (0, 1.80, .06), (0, 1.66, .34), (0, 1.44, .70), (0, 1.22, 1.10), (0, 1.06, 1.50)], .26, .060, 'ice', bone=chain([(0, 2.0, -.6), (0, 1.9, -.45), (0, 1.8, 0), (0, 1.5, .5), (0, 1.25, .95), (0, 1.0, 1.4)], ['Neck2', 'Neck', 'Chest', 'Hips', 'Tail2', 'Tail3']))
    n = put((0, .16, -.42)); b.shed('mist', 'Head', n, 'show', (.54, .78), way=(0, .15, -1), cone=14, r=.06, k=1.3, rate=70, speed=(3.5, 6.)); b.shed('ice', 'Head', n, 'show attack', (.52, .80), way=(0, 0, -1), cone=18, r=.06, k=1.2, rate=80, speed=(4., 7.)); b.shed('mist', 'Head', n, 'attack', (.5, 1), way=(0, -.5, -1), cone=16, r=.08, k=1.5, rate=90, speed=(4., 7.)); return b


@moves(118)
def _(m):
    a = m.arrive; a.k('Bob', y=[(0, 6.0), (.40, 2.4), (.62, .2), (.72, -.05), (.84, .05), (1, 0)], z=[(0, -5), (.40, -2.6), (.64, 0)], rx=[(0, 24), (.40, 16), (.56, -28), (.72, 4), (.86, 0)], ry=[(0, -70), (.5, -10), (.64, 0)]); flap(a.during(0, .72), 3, amp=46, mid=14, bob=0); a.both('Wing*', rz=[(.62, 0), (.78, 34), (1, 24)], ry=[(.62, 0), (.78, 30), (1, 46)]); a.both('Leg*', rx=[(0, 50), (.44, 50), (.60, -24), (.70, 0)]); a.k('Hips', sy=[(.64, 1), (.72, .88), (.82, 1.03), (.9, 1)])
    s = m.show; s.both('Wing*', rz=[(0, 24), (.10, 30), (.20, 52), (.42, 46), (.52, 20), (.58, 50), (.80, 44), (.94, 24), (1, 24)], ry=[(0, 46), (.10, 46), (.20, -6), (.42, -4), (.52, 40), (.58, -10), (.80, -8), (.94, 46), (1, 46)]); s.both('Wing2*', rz=[(0, 0), (.20, 14), (.42, 10), (.52, 0), (.58, 18), (.80, 14), (.94, 0)]); s.k('Bob', y=[(.42, 0), (.48, -.10), (.56, .55), (.80, .50), (.90, -.06), (.96, 0)]); flap(s.during(.52, .88), 4, amp=26, mid=0, env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], bob=.05)
    s.k('Neck', ry=[(0, 0), (.16, 40), (.26, -40), (.36, 0)], rx=[(0, 0), (.16, 14), (.26, 14), (.36, 0)]); s.k('Head', ry=[(0, 0), (.16, 20), (.26, -20), (.36, 0)]); roar(s, .66, .24, up=22, jaw=30); s.both('Leg*', rx=[(.46, 0), (.56, 34), (.80, 30), (.90, 0)]); s.w('Tail', ry=(16, 2))
    i = m.idle; i.k('Bob', y=0); breathe(i, 2, 1.5); i.both('Wing*', rz=[(0, 24), (.5, 28), (1, 24)], ry=46); i.w('Neck', ry=(10, 1)); i.w('Tail', ry=(18, 1))
    t = m.attack; t.k('Bob', y=[(0, 0), (.12, -.16), (.30, 1.6), (.48, 2.4), (.80, 1.0), (1, 1.0)], rx=[(0, 0), (.12, 8), (.26, -34), (.50, 14), (.80, 20), (1, 6)], rz=[(.52, 0), (.70, -30), (.90, 20), (1, 0)]); t.both('Wing*', rz=[(0, 24), (.12, 56), (.16, 56)], ry=[(0, 46), (.12, 0)]); flap(t.during(.14, .56), 4, amp=48, mid=8, bob=0); t.both('Wing*', ry=[(.52, 0), (.62, 26), (.92, 20), (1, 0)]); t.both('Leg*', rx=[(.14, 0), (.30, 64), (1, 64)]); t.k('Neck', rx=[(.42, 0), (.56, 34), (1, 30)]); t.k('Jaw', rx=[(.46, 0), (.54, 30), (1, 28)])
    k = m.strike; k.k('Bob', y=[(0, 1.0), (.5, 1.9), (1, 1.4)], rx=[(0, 6), (.4, -18), (1, 0)], rz=[(0, 0), (.4, 24), (1, 0)]); flap(k, 3, amp=46, mid=12, bob=0); k.both('Leg*', rx=64)
    l = m.leave; l.k('Bob', y=[(0, 1.4), (.28, 1.0), (1, 8.5)], z=[(.3, 0), (1, 7)], rx=[(0, 0), (.3, 6), (.46, -30), (1, -50)]); flap(l, 5, amp=48, mid=12, bob=0); roar(l, .22, .15, up=18, jaw=30); l.both('Leg*', rx=64)


# ------------------------------------------------------------------ 121: Winter's Bastion
@star(121, "Winter's Bastion", tall=3.2, does='stay', voice='Beast', pitch=.75, see=1)
def bastion(b):
    b.coat('Ram', skin=[.93, .95, 1], belly=[1, 1, 1], mark=[.60, .68, .82], horn=[.56, .84, 1], eyes=[.5, .85, 1], brows=16); frost(b); b.paint('wall', 'masonry', C(.70, .80, .94)); b.paint('roof', 'tiles', C(.24, .42, .74)); b.paint('cloth', 'cloth', C(.18, .34, .66)); b.paint('gold', 'metal', C(.98, .82, .40)); b.paint('lit', 'glow', C(1, .82, .44), hot=C(1, 1, .8))
    b.quad(H=1.10, L=1.40, G=.38, neck=(.34, .36), nr=(.96, .80, .62), k=1.35, legs=(.15, .115, .080, .078), foot='hoof', r=.10, hump=.08, tuck=1.0)
    for side, x in SIDES:               # great horns of ice, right round
        P = [b.put((x * (.10 + .20 * math.sin(t * .9)), .40 + .16 * math.cos(t) , .02 + .22 * math.sin(t))) for t in np.linspace(0, 5.0, 9)]; b.s.tube(P, [.085, .082, .076, .068, .058, .048, .036, .024, .006], 'ice', n=6, bone='Head')
    b.s.sheet(lambda u, v: (lerp(-.44, .44, u) * (1 + .10 * math.sin(v * 3.1)), 1.52 - .55 * (2 * u - 1) ** 2 * 1.0 - .02, lerp(-.42, .52, v)), 8, 5, .02, 'cloth', bone=across([('Chest', -9), ('Hips', .1)], 2, .2)); keep = lambda p: [('Chest', 1.0)]
    b.s.loft([((0, 1.42, .02), .40, .48), ((0, 1.56, .02), .42, .50), ((0, 2.02, .02), .38, .46), ((0, 2.10, .02), .43, .51), ((0, 2.18, .02), .43, .51), ((0, 2.14, .02), .34, .42)], 'wall', n=8, power=5, bone=keep)
    for x in (-.36, .36):
        for z in (-.40, .44):           # four towers with pointed roofs, their windows lit
            b.s.loft([((x, 1.50, z), .13, .13), ((x, 2.30, z), .115, .115), ((x, 2.36, z), .155, .155), ((x, 2.46, z), .155, .155)], 'wall', n=8, bone=keep); b.s.lathe([(.18, 0), (.10, .20), (0, .46)], 'roof', n=8, bone=keep) if False else b.s.loft([((x, 2.44, z), .19, .19), ((x, 2.62, z), .11, .11), ((x, 2.92, z), .004, .004)], 'roof', n=8, bone=keep); b.s.box((x, 2.14, z - .115), (.05, .13, .03), 'lit', bone=keep)
    b.s.box((0, 1.76, -.47), (.24, .34, .05), 'dark', bone=keep); b.s.loft([((0, 2.10, .02), .17, .17), ((0, 2.18, .02), .13, .13), ((0, 2.24, .02), .10, .10)], 'gold', n=8, bone=keep); b.j('Gem', 'Chest', (0, 2.42, .02)); b.s.gem((0, 2.42, .02), .16, .56, 'chill', n=6, bone='Gem')
    for i in range(6):
        a = i * math.tau / 6; b.s.box((math.sin(a) * .36, 2.24, .02 + math.cos(a) * .44), (.12, .12, .10), 'wall', rot=(0, math.degrees(a), 0), bone=keep)
    b.tail([(0, 1.24, .86), (0, 1.10, 1.02), (0, .92, 1.06)], [.09, .10, .03], 'skin', joints=2); b.mark('mouth', 'Gem', (0, 2.42, -.2)); b.shed('snow', 'Chest', (0, 2.6, 0), 'arrive show idle attack strike leave', r=.9, k=1., rate=20); b.shed('sparkle', 'Gem', (0, 2.42, .02), 'show idle attack', r=.24, k=1.2, rate=16, colour=((.5, .9, 1), (1, 1, 1))); b.shed('glow', 'Gem', (0, 2.42, .02), 'show', (.50, .82), r=.02, k=1.4, rate=12, colour=((.4, .85, 1), (.8, 1, 1))); b.shed('glow', 'Gem', (0, 2.42, .02), 'attack', (.12, .9), r=.02, k=1.7, rate=14, colour=((.4, .85, 1), (.8, 1, 1)))
    b.shed('dust', 'Hips', (0, .06, -.5), 'show', (.26, .40), r=.6, k=1.3, rate=80, colour=((.85, .92, 1), (1, 1, 1))); return b


@moves(121)
def _(m):
    a = enter(m, 'rise'); a.k('Gem', y=[(0, -.6), (.70, -.6), (.92, .10), (1, 0)], s=[(0, .1), (.70, .1), (.94, 1.1), (1, 1)]); shakeoff(a, .74, 1, 10, 3)
    s = m.show; s.k('Head', rx=[(0, 0), (.08, 26), (.18, 26), (.24, 0)]); stomp(s, 'FL', .29, .5, (0, 0, .1)); stomp(s, 'FR', .37, .5, (0, 0, .1)); s.k('Gem', y=[(0, 0), (.44, 0), (.56, .50), (.84, .46), (1, 0)], ry=[(0, 0), (.44, 120), (.90, 1080), (1, 1080)], s=[(.44, 1), (.56, 1.5), (.62, 1.35), (.70, 1.55), (.78, 1.4), (.84, 1.5), (1, 1)]); roar(s, .60, .20, up=28, jaw=26); rear(s, .74, .94, 24, -.08)
    i = m.idle; breathe(i, 2, 1.4); i.k('Gem', ry=[(0, 0), (1, 360)]); i.w('Gem', y=(.03, 2)); i.foot('FR', [(0, (0, 0, 0)), (.15, (0, .16, .12)), (.28, (0, .02, .08)), (.44, (0, 0, -.12)), (.56, (0, 0, 0)), (1, (0, 0, 0))])
    t = m.attack; t.k('Gem', y=[(0, 0), (.36, .55), (.90, .50), (1, 0)], ry=[(0, 0), (1, 1440)], s=[(0, 1), (.30, 1.5), (.44, 2.1), (.52, 1.5), (.9, 1.5), (1, 1)]); t.k('Hips', rx=[(.05, 0), (.40, -7), (.52, 5), (.88, 4), (1, 0)], y=[(.05, 0), (.44, -.10), (.52, -.06), (1, 0)]); t.k('Head', rx=[(.05, 0), (.40, -16), (.52, 24), (.88, 20), (1, 0)]); t.k('Jaw', rx=[(.46, 0), (.54, 20), (.86, 18), (.96, 0)]); t.during(.5, .9).w('Hips', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], z=(.014, 9))
    k = m.strike; k.k('Gem', ry=[(0, 0), (1, 360)]); stomp(k, 'FL', .40, .36, (0, 0, .06)); k.k('Head', rx=[(.3, 0), (.44, 16), (.7, -10), (1, 0)])
    l = away(m, 'sink', .42); l = m.leave; roar(l, .20, .15, up=20, jaw=24); l.k('Gem', s=[(.3, 1), (.5, .1), (1, .1)])


# ------------------------------------------------------------------ 122: Frozen Colossus
@star(122, 'Frozen Colossus', tall=3.7, does='leap', voice='Construct', pitch=.65, see=.95)
def colossus(b):
    b.coat('Bear', skin=[.82, .92, 1], belly=[.97, .99, 1], mark=[.46, .62, .84], eyes=[.4, .95, 1], brows=20); frost(b); b.paint('floe', 'stone', C(.58, .78, .96), crack=5.)
    b.upright(H=1.02, T=1.05, G=.60, arms=(.25, .22, .20, .20), hand='fist', legs=(.26, .24, .19, .185), foot='pad', r=.20, neck=.02, k=1.35, lean=-.10, reach=.98, stance=1.15, shape=[(-.18, .50, .50), (-.05, .80, .80), (.18, .92, .86), (.45, 1.06, .96), (.72, 1.18, 1.0), (.90, .86, .76), (1.0, .42, .44)])
    b.s.loft([((0, 1.30, -.06), .60, .56), ((0, 1.62, -.08), .70, .62), ((0, 1.86, -.08), .72, .62), ((0, 1.98, -.06), .56, .48)], 'floe', n=8, power=3, bone='Chest'); b.s.gem((0, 1.66, -.66), .16, .40, 'chill', n=6, bone='Chest')
    for side, x in SIDES:
        S, E, W = b.at('Arm' + side), b.at('Fore' + side), b.at('Hand' + side); crystals(b.s, S + [x * .04, .10, 0], 6, .24, .80, 'Arm' + side, seed=x, lean=.9); b.s.box(W + [x * .02, -.20, -.10], (.44, .46, .44), 'ice', rot=(8, x * 14, x * 6), bevel=.10, bone='Hand' + side); [b.s.gem(W + [x * .02 + q * .14, -.42, -.18], .06, .24, 'iceB', n=5, rot=(180, 0, 0), bone='Hand' + side) for q in (-1, 0, 1)]
        b.s.box(b.at('Shin' + side) + [0, -.05, -.04], (.40, .34, .40), 'floe', rot=(0, x * 10, 0), bevel=.10, bone='Shin' + side); b.shed('mist', 'Hand' + side, W + [0, -.3, 0], 'arrive show idle attack strike leave', r=.2, k=.8, rate=9)
    crystals(b.s, (0, 1.96, .22), 7, .34, .92, 'Chest', seed=.4, lean=.8); b.shed('snow', 'Chest', (0, 2.2, 0), 'arrive show idle attack strike leave', r=1.0, k=1.1, rate=20); b.shed('mist', 'Head', b.put((0, .16, -.36)), 'show', (.52, .74), way=(0, .1, -1), cone=18, r=.1, k=1.4, rate=60, speed=(3., 5.))
    b.shed('ice', 'Hips', (0, .1, -.6), 'show', (.27, .33), r=.5, k=1.5, rate=500); b.shed('dust', 'Hips', (0, .1, -.5), 'arrive', (.55, .68), r=.7, k=1.7, rate=150, colour=((.8, .9, 1), (1, 1, 1))); b.shed('ice', 'Hips', (0, .15, -.8), 'strike', (0, .14), r=.6, k=2.2, rate=900, speed=(2., 6.)); b.shed('dust', 'Hips', (0, .1, -.7), 'strike', (0, .3), r=.7, k=2.0, rate=160, colour=((.8, .9, 1), (1, 1, 1))); return b


@moves(122)
def _(m):
    a = enter(m, 'drop'); a.both('Arm*', rx=[(0, -170), (.5, -150), (.62, -30), (1, 0)], rz=[(0, 24), (.6, 10), (1, 0)]); a.k('Head', rx=[(0, 10), (.60, 24), (.80, -6), (1, 0)]); a.k('Chest', rx=[(.5, 0), (.62, 30), (.86, 0)])
    s = m.show; slam(s, .27, .24, .22); s.both('Arm*', rx=[(.42, 0), (.50, -34), (.78, -30), (.86, 0)], rz=[(.42, 0), (.52, 78), (.57, 68), (.62, 80), (.67, 68), (.72, 80), (.78, 70), (.86, 0)]); s.both('Fore*', rx=[(.42, 0), (.52, -52), (.78, -44), (.86, 0)]); roar(s, .60, .24, up=26, jaw=30); stomp(s, 'L', .92, .34, (0, 0, .1))
    i = m.idle; breathe(i, 2, 1.8); i.both('Arm*', rx=[(0, -8), (.5, 4), (1, -8)], rz=8); i.both('Fore*', rx=-16)
    t = m.attack; t.k('Hips', y=[(0, 0), (.30, -.30), (.44, -.34), (.52, .04), (.62, 0)], rx=[(0, 0), (.40, 16), (.52, -10), (.80, -14), (1, 24)]); t.both('Arm*', rx=[(0, 0), (.40, 50), (.56, -176), (.90, -186), (1, -58)], rz=[(0, 0), (.6, 12), (1, -4)]); t.air([(.48, 0), (.54, 1), (1, 1)]); t.both('Leg*', rx=[(.5, 0), (.70, -48), (.92, -30), (1, 0)]); t.both('Shin*', rx=[(.5, 0), (.70, 70), (.94, 30), (1, 0)]); t.k('Jaw', rx=[(.5, 0), (.6, 28), (1, 26)]); t.k('Head', rx=[(.4, 0), (.56, -20), (.9, -24), (1, -20)])
    k = m.strike; k.both('Arm*', rx=[(0, -58), (.12, -38), (.5, -40), (.9, 0)]); k.k('Hips', y=[(0, 0), (.10, -.26), (.5, -.20), (.9, 0)], rx=[(0, 24), (.12, 34), (.5, 28), (.9, 0)]); k.k('Head', rx=[(0, -20), (.5, -24), (.9, 0)]); k.k('Jaw', rx=[(0, 26), (.2, 0)])
    l = m.leave; roar(l, .22, .18, up=22, jaw=28); l.both('Arm*', rx=[(0, 0), (.16, -40), (.34, -40), (.5, 0)], rz=[(0, 0), (.16, 56), (.34, 56), (.5, 0)]); away(m, 'sink', .46)


# ------------------------------------------------------------------ 123: Winter's Wrath
@star(123, "Winter's Wrath", tall=3.6, does='stay', voice='Beast', pitch=.5, see=1)
def mammoth(b):
    b.coat('Bear', skin=[.50, .60, .78], belly=[.80, .88, 1], mark=[.30, .38, .56], eyes=[.6, 1, 1], brows=14); frost(b); b.paint('wool', 'hair', C(.42, .52, .72)); b.paint('ivory', 'plain', C(.98, .97, .90), edge=.3)
    for i, c in enumerate((C(.35, 1, .72), C(.45, .75, 1), C(.80, .50, 1))):
        b.paint('aurora%d' % i, 'glow', c, hot=lt(c, .5), cool=dk(c, .5))
    b.quad(H=1.42, L=1.55, G=.52, legs=(.24, .22, .185, .18), foot='pad', r=.19, hump=.30, tuck=1.05, digi=.45, head=False, stance=1.05); b.j('Neck', 'Chest', (0, 1.86, -.72)); b.j('Head', 'Neck', (0, 1.98, -.92))
    b.s.tube(bend([(0, 1.72, -.50), (0, 1.90, -.78), (0, 2.02, -.98)], 4), even([.46, .40, .34]), 'skin', n=10, bone=chain([(0, 1.86, -.72), (0, 1.98, -.92)], ['Neck', 'Head'], root='Chest', soft=.4))
    b.s.blob((0, 2.20, -1.08), (.36, .44, .36), 'skin', n=12, k=6, bone='Head'); b.s.blob((0, 2.56, -1.02), (.25, .22, .25), 'wool', n=9, k=4, bone='Head'); b.gaze('Head', (.235, 2.20, -1.32), .075, (.6, 1, 1), lid=.8)
    b.j('Jaw', 'Head', (0, 1.94, -1.08)); b.s.blob((0, 1.86, -1.20), (.17, .09, .20), 'belly', n=9, k=4, bone='Jaw'); b.s.blob((0, 1.95, -1.20), (.14, .06, .16), 'mouth', n=8, k=3, bone='Head')
    b.tail([(0, 2.06, -1.38), (0, 1.76, -1.64), (0, 1.34, -1.70), (0, .98, -1.66), (0, .72, -1.78)], [.19, .155, .125, .095, .075], 'skin', joints=4, n=8, steps=10, root='Head', name='Trunk', loose=None)
    for side, x in SIDES:
        P = [(x * .22, 1.98, -1.30), (x * .40, 1.62, -1.62), (x * .52, 1.36, -2.02), (x * .40, 1.40, -2.38), (x * .20, 1.62, -2.54)]; b.s.tube(bend([np.array(p) for p in P], 9), [.085, .082, .078, .072, .066, .058, .048, .036, .022, .004], 'ivory', n=7, bone='Head'); b.s.belt(np.array(P[1]) * .5 + np.array(P[0]) * .5, .098, .098, .06, .02, 'steel', n=8, bone='Head', tilt=None)
        b.j('Ear' + side, 'Head', (x * .32, 2.30, -.98)); b.s.slab([(0, .16), (.16, .20), (.30, .06), (.28, -.18), (.12, -.30), (0, -.16)] if x > 0 else [(0, .16), (0, -.16), (-.12, -.30), (-.28, -.18), (-.30, .06), (-.16, .20)], .05, 'skin', c=(x * .32, 2.28, -.96), rot=(0, x * 34, 0), bulge=.02, bone='Ear' + side)
    for i in range(9):                  # shaggy skirts of wool along its sides
        z = -.62 + .16 * i; bn = 'Chest' if i < 5 else 'Hips'
        for x in (-1, 1):
            b.s.spike((x * .44, 1.30 + .10 * (i < 5), z), (x * .50, .78 + .06 * (i % 2), z + .03), .15, 'wool', n=5, steps=2, bone=bn, flat=(.6, 1), curl=(x * .05, 0, 0))
    for i in range(3):                  # an aurora for a mane, streaming off its back
        n = 'Aurora%s' % 'ABC'[i]; f = i - 1; P = [(f * .13, 2.16, -.62), (f * .34, 2.62, -.10), (f * .52, 2.78, .52), (f * .66, 2.66, 1.16)]; b.tail(P, [.03, .19, .22, .02], 'aurora%d' % i, joints=3, n=6, steps=8, flat=(.16, 1), root='Chest', name=n, loose=(.05, .14, .0002)); b.shed('sparkle', n + '2', P[2], 'arrive show idle attack strike leave', r=.35, k=1.1, rate=9, colour=((.4, 1, .8), (.8, .7, 1)))
    b.tail([(0, 1.52, .92), (0, 1.26, 1.10), (0, .98, 1.12)], [.06, .05, .07], 'skin', joints=2); b.mark('mouth', 'Trunk4', (0, .72, -1.78)); b.shed('snow', 'Chest', (0, 2.6, 0), 'arrive show idle attack strike leave', r=1.3, k=1.2, rate=26); b.shed('mist', 'Trunk4', (0, .74, -1.80), 'show', (.56, .80), way=(0, -1, -.4), cone=14, r=.05, k=1.1, rate=60, speed=(3., 5.))
    b.shed('dust', 'Hips', (0, .08, -.5), 'show', (.24, .40), r=.8, k=1.7, rate=100, colour=((.8, .9, 1), (1, 1, 1))); b.shed('dust', 'Hips', (0, .08, -.6), 'attack', (.49, .62), r=.9, k=2.1, rate=170, colour=((.8, .9, 1), (1, 1, 1))); b.shed('ice', 'Hips', (0, .1, -.7), 'attack', (.49, .56), r=.7, k=2., rate=600, speed=(2., 6.)); return b


@shot(123)
def _(s):
    frost(s); s.gem((0, 0, 0), .15, 1.10, 'ice', n=6, rot=(-90, 0, 0), low=.30); [s.gem((math.sin(a) * .13, math.cos(a) * .13, .20), .06, .46, 'iceB', n=5, rot=(-90 + 14 * math.cos(a), 0, 14 * math.sin(a)), low=.3) for a in (0, 2.1, 4.2)]


@moves(123)
def _(m):
    T = ['Trunk', 'Trunk2', 'Trunk3', 'Trunk4']; lift = lambda c, ks: [c.k(j, rx=[(t, v * f) for t, v in ks]) for j, f in zip(T, (.50, .62, .80, .90))]
    a = enter(m, 'rise'); lift(a, [(0, 0), (.5, 0), (.80, -40), (1, 0)]); shakeoff(a, .72, .98, 9, 3); a.both('Ear*', ry=[(.6, 0), (.8, -40), (1, 0)])
    s = m.show; stomp(s, 'FL', .27, .5, (0, 0, .1)); stomp(s, 'FR', .37, .5, (0, 0, .1)); [s.w(j, env=[(0, 1), (.42, 1), (.50, 0), (.9, 0), (1, 1)], ry=(12, 2, .1 * i), rx=(7, 2, .3 + .1 * i)) for i, j in enumerate(T)]; lift(s, [(.46, 0), (.52, 16), (.60, -80), (.80, -74), (.92, 0)]); roar(s, .66, .24, up=20, jaw=26, chest=5); s.both('Ear*', ry=[(.50, 0), (.60, -52), (.80, -46), (.92, 0)]); rear(s, .56, .90, 20, -.08)
    i = m.idle; breathe(i, 2, 1.4); [i.w(j, ry=(11, 1, .08 * q), rx=(6, 1, .3 + .08 * q)) for q, j in enumerate(T)]; i.wboth('Ear*', ry=(14, 2)); i.w('Tail', ry=(18, 2))
    t = m.attack; rear(t, .04, .50, 36, -.14); lift(t, [(.05, 0), (.22, -78), (.42, -70), (.52, 30), (.70, 20), (.9, 0)]); t.k('Hips', y=[(.46, 0), (.515, -.18), (.68, -.13), (.86, 0)], rx=[(.46, 0), (.52, 7), (.70, 5), (.86, 0)]); t.k('Jaw', rx=[(.10, 0), (.24, 24), (.44, 22), (.52, 0)]); t.k('Head', rx=[(.05, 0), (.24, -22), (.44, -12), (.52, 24), (.70, 18), (.88, 0)]); t.both('Ear*', ry=[(.05, 0), (.24, -50), (.46, -30), (.54, 20), (.8, 0)])
    k = m.strike; lift(k, [(0, 0), (.3, -60), (.6, -54), (.9, 0)]); roar(k, .42, .3, up=14, jaw=24)
    l = away(m, 'sink', .46); l = m.leave; lift(l, [(0, 0), (.14, -78), (.34, -74), (.48, 0)]); roar(l, .22, .16, up=16, jaw=24)


# ------------------------------------------------------------------ 231: Aurora Glacier
@star(231, 'Aurora Glacier', tall=3.0, does='leap', voice='Deep', pitch=.7, see=1)
def whale(b):
    b.coat('Otter', skin=[.20, .38, .66], belly=[.86, .95, 1], mark=[.12, .24, .48], eyes=[.6, 1, 1], brows=5); frost(b); b.s.paints['skin'] = dict(kind='skin', color=np.array([.20, .40, .70])); b.s.paints['belly'] = dict(kind='skin', color=np.array([.86, .95, 1.]))
    for i, c in enumerate((C(.35, 1, .72), C(.45, .75, 1), C(.80, .50, 1))):
        b.paint('aurora%d' % i, 'glow', c, hot=lt(c, .5), cool=dk(c, .5))
    b.s.flies = True; b.trunk([(1.10, 1.34, .16, .17, .17), (.80, 1.30, .32, .32, .32), (.40, 1.26, .56, .50, .50), (-.04, 1.26, .72, .60, .60), (-.44, 1.28, .74, .60, .56), (-.70, 1.32, .68, .54, .44)], 'skin', (0, 1.28, .45), (0, 1.28, -.30), n=14); b.j('Head', 'Chest', (0, 1.30, -.66)); b.j('Jaw', 'Head', (0, 1.16, -.62))
    along(b.s, [(-.60, 1.40, .70, .46, .20), (-1.00, 1.42, .64, .38, .18), (-1.38, 1.38, .48, .26, .14), (-1.62, 1.33, .26, .14, .08)], 'skin', n=14, bone='Head'); along(b.s, [(-.56, 1.12, .70, .14, .34), (-1.00, 1.12, .64, .12, .32), (-1.38, 1.14, .47, .10, .22), (-1.60, 1.18, .24, .06, .10)], 'belly', n=14, bone='Jaw'); along(b.s, [(-.62, 1.24, .60, .06, .06), (-1.10, 1.25, .54, .05, .05), (-1.46, 1.25, .34, .04, .04)], 'mouth', n=10, bone='Head')
    b.s.tube([(0, 1.06, .30), (0, .76, -.05), (0, .74, -.50), (0, .84, -.62)], [.30, .44, .50, .46], 'belly', n=10, bone=across([('Chest', -9), ('Hips', .1)], 2, .3), flat=(1.15, .5)); b.gaze('Head', (.66, 1.34, -.92), .075, (.6, 1, 1), lid=.8, out=1.2)
    for q in range(5):                  # grooves down its throat
        x = (q - 2) * .19; b.s.tube([(x, .82 + .02 * abs(q - 2), -.58), (x * .95, .815 + .03 * abs(q - 2), -1.0), (x * .72, .94 + .03 * abs(q - 2), -1.40)], [.016, .020, .010], 'mark', n=4, bone='Jaw')
    for side, x in SIDES:
        n = b.bones_of_wing(side, [(.62, 1.08, -.34), (1.08, .98, -.16)], 'Chest', 'Wing'); b.s.tube(bend([np.array(p) for p in ((x * .58, 1.08, -.36), (x * 1.06, .98, -.18), (x * 1.56, .92, .14))], 6), [.20, .22, .20, .17, .12, .07, .01], 'skin', n=8, bone=sideways(side, [(n[0], 0), (n[1], 1.08)], .2), flat=(1, .30), up=(0, 1, .01)); b.shed('mist', n[1], (x * 1.4, .94, .1), 'arrive show idle attack strike leave', r=.2, k=.8, rate=8)
    P = b.tail([(0, 1.34, 1.02), (0, 1.36, 1.46), (0, 1.42, 1.90)], [.17, .12, .08], 'skin', joints=2, n=8, steps=6, loose=None)
    for x in (-1, 1):
        b.s.tube(bend([np.array(p) for p in ((0, 1.42, 1.80), (x * .34, 1.46, 1.92), (x * .70, 1.44, 2.20))], 4), [.13, .17, .14, .08, .01], 'skin', n=7, bone='Tail2', flat=(1, .30))
    crystals(b.s, (0, 1.72, -.10), 9, .46, .95, 'Chest', seed=.3, lean=.8); crystals(b.s, (0, 1.62, .46), 5, .26, .56, 'Hips', seed=1.2, lean=.8); b.s.blob((0, 1.80, -.10), (.52, .12, .56), 'snow', n=10, k=3, bone='Chest')
    for i in range(3):
        n = 'Aurora%s' % 'ABC'[i]; f = i - 1; P = [(f * .26, 1.92, .0), (f * .44, 2.34, .50), (f * .58, 2.46, 1.10), (f * .70, 2.28, 1.72)]; b.tail(P, [.03, .20, .22, .02], 'aurora%d' % i, joints=3, n=6, steps=8, flat=(.16, 1), root='Chest', name=n, loose=(.05, .14, .0002)); b.shed('sparkle', n + '2', P[2], 'arrive show idle attack strike leave', r=.35, k=1.1, rate=9, colour=((.4, 1, .8), (.8, .7, 1)))
    b.mark('mouth', 'Jaw', (0, 1.2, -1.5)); h = (0, 1.84, -.80); b.shed('mist', 'Head', h, 'show', (.24, .36), way=(0, 1, 0), cone=10, r=.05, k=1.4, rate=130, speed=(4., 7.)); b.shed('drips', 'Head', h, 'show', (.24, .36), way=(0, 1, 0), cone=16, r=.05, k=1.5, rate=200, speed=(4., 7.)); b.shed('snow', 'Chest', (0, 2., 0), 'arrive show idle attack strike leave', r=1.2, k=1.1, rate=22); b.shed('splash', 'Hips', (0, .3, -.4), 'strike', (0, .3), r=1.2, k=2.4, rate=60); b.shed('ice', 'Hips', (0, .4, -.6), 'strike', (0, .16), r=.9, k=2.4, rate=900, speed=(3., 7.)); b.shed('splash', 'Hips', (0, .4, 0), 'arrive', (.05, .4), r=1.1, k=2., rate=50); return b


@moves(231)
def _(m):
    swim = lambda c, n, amp=1.0, env=None: (c.w('Hips', env, rx=(5 * amp, n, 0)), c.w('Tail', env, rx=(13 * amp, n, -.15)), c.w('Tail2', env, rx=(20 * amp, n, -.30)), c.wboth('Wing*', env, rz=(13 * amp, n, .1)), c.wboth('Wing2*', env, rz=(12 * amp, n, -.05)))
    a = m.arrive; a.k('Bob', y=[(0, -3.6), (.10, -3.2), (.44, 2.4), (.66, .9), (.80, .05), (1, .25)], z=[(0, -2.6), (.44, -.6), (.74, 0)], rx=[(0, -64), (.24, -52), (.46, 6), (.64, 26), (.84, -4), (1, 0)]); swim(a, 3, 1.4); a.both('Wing*', rz=[(.2, 0), (.42, 40), (.7, -10), (1, 0)])
    s = m.show; s.w('Bob', y=(.08, 3, 0, .25)); swim(s, 4); s.k('Bob', ry=[(0, 0), (.30, 0), (.52, 360), (1, 360)], rz=[(.28, 0), (.42, -26), (.54, 0)], rx=[(.54, 0), (.62, -26), (.84, -22), (.95, 0)], y=[(.54, 0), (.64, .30), (.84, .26), (.96, 0)]); s.k('Jaw', rx=[(.0, 0), (.10, 12), (.18, 0)]); roar(s, .70, .24, up=10, jaw=30, chest=4)
    i = m.idle; i.w('Bob', y=(.09, 1, 0, .25), rz=(3, 1, .2)); swim(i, 1)
    t = m.attack; t.k('Bob', y=[(0, .25), (.26, -.35), (.46, -.50), (.60, .3), (.9, .3), (1, -.15)], rx=[(0, 0), (.28, 14), (.46, 20), (.56, -44), (.74, -6), (.92, 42), (1, 22)], z=[(.1, 0), (.46, -.6), (.60, 0)]); swim(t, 3, 1.5); t.both('Wing*', rz=[(.40, 0), (.56, 46), (.90, 30), (1, -16)]); t.k('Jaw', rx=[(.46, 0), (.6, 28), (.92, 30), (1, 4)])
    k = m.strike; k.k('Bob', y=[(0, -.15), (.14, -.42), (.6, .1), (1, .25)], rx=[(0, 22), (.18, 8), (.6, 0)]); swim(k, 2, 1.2); k.both('Wing*', rz=[(0, -16), (.18, 30), (1, 0)])
    l = m.leave; l.k('Bob', y=[(0, .25), (.20, .1), (.52, 2.4), (.74, .4), (1, -4.2)], z=[(.2, 0), (.52, 1.4), (1, 3.2)], rx=[(0, 0), (.16, 10), (.34, -48), (.54, 6), (.76, 58), (1, 66)]); swim(l, 2, 1.5); l.k('Jaw', rx=[(.04, 0), (.12, 24), (.24, 22), (.32, 0)]); l.k('ry' if False else 'Head', rz=[(.0, 0), (.1, 10), (.2, -10), (.3, 0)])
