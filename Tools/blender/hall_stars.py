"""The Observatory: midnight blue and brass, comets and clockwork (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop

SKY = Wear(wood='#6a4a3a', dark='#2f2a44', cloth='#2f3f9a', cloth2='#f0b84a', trim='#ffd98a', metal='#f2b440', motif='star', motif_size=.15, motif_color='#ffe08a', glow='#a8d8ff', accent='#5ab0e8', leaf='#5a9a7a', stone='#b8b4d0')


@prop('Hall', n=2, sit=[(0, .06, 0, .52)], solid=.85)
def OrreryChair(s, i):
    """An armchair with a small solar system for a back: the rings turn, the planets keep their distance."""
    SKY.on(s); s.paint('night2', 'velvet', C(('#2f3f9a', '#6a3a8a')[i]), motif='star', motif_size=.12, motif_color='#ffe8b0', motif_w=.4); couch(s, .96, .84, .48, 1.02, sized(oval(.40, .40, 24), 1, c=(0, .74)), 1, 'scroll', 'night2', 'cloth2', 'darkt', 'gold', 'ball', -9, None, 'gold', .70, .15, plump=.07)
    with s.at((0, .80, -.46), (-9, 0, 0)):
        s.tube([(0, -.42, .02), (0, .0, -.02)], .022, 'gold', n=7)
        for k, (r, t, sp) in enumerate(((.50, 72, 9.), (.60, 100, 14.))):
            j = s.joint('Ring%d' % k, (0, 0, 0), None, (t - 90, 0, 0)); spin(s, j, sp, 'ry', 1 if k else -1); s.ringtube((0, 0, 0), r, .011, 'gold', n=28, k=4, rot=(t, 0, 0), crease=80, bone=j)
            for a, q, m in (((.6, .055, 'pot'), (3.6, .038, 'gem')) if k == 0 else ((1.9, .072, 'cloth2'), (4.4, .045, 'silver'))):
                with s.at((0, 0, 0), (t - 90, 0, 0)):
                    ball(s, (math.sin(a) * r, 0, math.cos(a) * r), q, m, n=11, k=7, bone=j)
        ball(s, (0, 0, -.02), .045, 'gold', n=10, k=6); [s.tube([(0, 0, -.02), (math.cos(b) * .60, math.sin(b) * .06, math.sin(b) * .60 * 0 - .02)], .007, 'gold', n=4) for b in (0, math.pi)]
    s.fx('sparkle', (0, 1.0, -.4), n=4, spread=.5, rise=.4)


@prop('Hall', n=2, sit=[(0, 0, 0, .50)], solid=.8)
def StarStool(s, i):
    """A stool with a five-pointed cushion on a comet's tail."""
    SKY.on(s); s.paint('starc', 'velvet', C(('#f2b840', '#5a8ae0')[i]), motif='dots', motif_size=.07, motif_color=('#ffe8a8', '#a8c8ff')[i]); turned(s, [(.19, 0), (.20, .018), (.15, .04), (.05, .06), (.03, .10)], 'gold', n=18); [cane(s, [(math.sin(a) * .02, .08, math.cos(a) * .02), (math.sin(a + 1.2) * .10, .20, math.cos(a + 1.2) * .10), (math.sin(a + 2.4) * .05, .32, math.cos(a + 2.4) * .05), (math.sin(a + 3.2) * .10, .40, math.cos(a + 3.2) * .10)], .015, 'gold', 9, 6) for a in np.linspace(0, TAU, 4)[:-1]]; j = s.joint('Spin', (0, .40, 0)); s.move(j, 6.5, 2.4, ry=[0, 80, 66, 72, 72]); s.rings([s.ring((0, y, 0), q, q, 16) for y, q in ((.385, .12), (.40, .15), (.415, .15))], 'gold', bone=j)
    with s.at((0, .455, 0), (-90, 0, 0), bone=j):
        layers(s, loop(star(.27, .175, 5), 2), [(.03, -.045), (0, -.02), (0, .015), (.03, .045), (.06, .055)], 'starc', crown=.03, crease=80); e = [(x, y, 0) for x, y in loop(star(.27, .175, 5), 2)]; s.tube(e + e[:2], .010, 'pipe', n=4, cap0=False, cap1=False)
    s.fx('stars', (0, .5, 0), n=2, near=2.0, size=.06)


@prop('Hall', solid=.5)
def PlanetLamp(s):
    """A lamp that's a ringed planet with two moons going round it."""
    SKY.on(s); s.paint('world', 'glow', C('#ffb870'), hot=C('#ffe8b8'), cool=C('#ff7a5a'), glow=.8); turned(s, [(.20, 0), (.21, .02), (.17, .045), (.07, .07), (.05, .13), (.075, .17), (.04, .21), (.022, .30)], 'gold', n=18); s.tube([(0, .25, 0), (0, 1.36, 0)], .017, 'gold', n=8); ball(s, (0, .72, 0), .036, 'gold', n=9, k=6); ball(s, (0, 1.56, 0), .205, 'world', n=18, k=10); s.stamp('swirl', (.09, 1.60, .19), .13, '#e8743a', (.4, .1, .9), relief=.1); ball(s, (0, 1.36, 0), (.05, .03, .05), 'gold', n=9, k=5); r = s.joint('Ring', (0, 1.56, 0), None, (18, 0, 12)); spin(s, r, 16.)
    with s.at((0, 1.56, 0), (18, 0, 12), bone=r):
        s.rings([s.ring((0, y, 0), q, q, 28) for y, q in ((-.006, .196), (.006, .196), (.008, .38), (-.008, .38), (-.006, .196))], 'gold', cap0=False, cap1=False, crease=30)
    for k, (d, h, q, e) in enumerate(((.46, .10, .044, 7.), (.52, -.14, .030, 11.))):
        m = s.joint('Moon%d' % k, (0, 1.36, 0)); spin(s, m, e, 'ry', 1 - 2 * k); s.tube(bend([(0, 1.36, 0), (d * .6, 1.34 + h * .2, 0), (d, 1.50 + h, 0)], 6), .007, 'gold', n=4, bone=m); ball(s, (d, 1.52 + h, 0), q, ('silver', 'gem')[k], n=10, k=6, bone=m)
    lit(s, (0, 1.56, 0), 1.9, alpha=.42, colour='#ffc890'); s.fx('sparkle', (0, 1.56, 0), n=4, spread=.45, rise=.3)


@prop('Hall', solid=.85)
def ChartTable(s):
    """A chart table: a great map with its edges curling, a compass whose needle can't settle, dividers that walk."""
    SKY.on(s); s.paint('chart', 'paper', C('#ecdcb0')); w, d = 1.5, .95; block(s, (0, .765, 0), (w, .05, d), 'plank', .014); legs(s, w * .86, d * .80, .74, .034, style='turned', mat='darkt', foot_mat='gold'); block(s, (0, .69, 0), (w * .88, .09, d * .82), 'darkx', .01)

    def fn(x, z, T):
        c = np.tile(C('#ecdcb0'), (len(x), 1)); q = P_.noise(T.P, 3.2, 5); land = q > .54; c = np.where(land[:, None], C('#c8b47a'), c); edge = np.abs(q - .54) < .018; g = (np.abs((x * 6) % 1 - .5) < .035) | (np.abs((z * 6) % 1 - .5) < .035); r = (np.abs((x + z * .7) * 3 % 1 - .5) < .02) & ~land; return np.where(edge[:, None], C('#7a5a3a'), np.where((g | r)[:, None], c * .82, c)), np.where(q > .62, -.10, .02)
    s.mesh([(x, .792 + (.012 if abs(x) > .5 else 0), z) for x in (-.56, -.5, .5, .56) for z in (-.33, .33)], [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(3)], 'chart', orient=False); painted(s, 'chart', fn)
    for q in (-1, 1):
        e = s.joint('Curl%d' % (q > 0), (q * .54, .80, 0)); s.move(e, 4.7, None, q, rz=[0, q * 10, 0, q * 5]); s.tube([(q * .555, .815, -.335), (q * .555, .815, .335)], .022, 'blank', n=9, bone=e, crease=80)
    turned(s, [(.085, 0), (.09, .012), (.088, .035), (.074, .035), (.072, .022), (0, .022)], 'gold', (.30, .790, .12), n=18); n = s.joint('Needle', (.30, .825, .12)); s.move(n, 5.5, None, ry=[0, 70, 30, 200, 160, 330, 300, 360]); s.mesh([(.30, .826, .185), (.310, .826, .12), (.30, .826, .055), (.290, .826, .12)], [(0, 1, 2, 3)], 'red', orient=False, bone=n); ball(s, (.30, .820, .12), .010, 'gold', n=6, k=4, bone=n)
    p = s.joint('Dividers', (-.20, .80, .05)); s.move(p, 6., 2.6, ry=[0, 60, 60, 120, 120, 40, 0]); [s.tube([(-.20 + x, .790, .05), (-.20, .985, .05)], [.004, .009], 'gold', n=5, bone=p) for x in (-.055, .055)]; ball(s, (-.20, .99, .05), .016, 'gold', n=7, k=5, bone=p)
    candle(s, (-.56, .79, -.36), .14, .02, 'gold'); books(s, (.60, .79, -.30), 3, 5); s.fx('runes', (.30, .86, .12), n=5, spread=.16, size=.06)


@prop('Hall', solid=.8)
def SpinningGlobe(s):
    """A globe as high as your chest. It spins faster the nearer you get, and there's weather on it."""
    SKY.on(s); s.paint('sea', 'glaze', C('#2f7ac0')); r = .40; c = np.array([0, .86, 0]); turned(s, [(.09, .30), (.05, .34), (.035, .42), (.06, .47)], 'gold', n=10); [leg(s, (math.sin(a) * .05, .36, math.cos(a) * .05), (math.sin(a) * .36, 0, math.cos(a) * .36), .034, style='claw', mat='darkt', foot_mat='gold') for a in np.linspace(0, TAU, 4)[:-1] + .3]; j = s.joint('Spin', c, None, (0, 0, -20)); spin(s, j, 14.); s.move(j, 3.2, None, near=3.0, ry=lambda u: 360 * u); ball(s, c, r, 'sea', n=24, k=14, bone=j)

    def land(T, names):
        m = T.mat == names.index('sea'); q = P_.noise(T.P[m], 4.2, 8) * .7 + P_.noise(T.P[m], 10., 3) * .3; y = np.abs(T.P[m, 1] - c[1]) / r; col = np.where((q > .53)[:, None], np.where((q > .62)[:, None], C('#c8b060'), C('#5aa04a')), np.tile(C('#2f7ac0'), (m.sum(), 1))); col = np.where((y > .86)[:, None], C('#f0f6ff'), col); T.rgb[m] = P_.ramp(col, np.where(np.abs(q - .53) < .016, -.35, 0) + P_.light(T.take(m), .1, 6., .2, .25))
    s.decal(land); s.ringtube(c, r + .055, .016, 'gold', n=28, k=5, rot=(0, 0, -20), crease=80); s.tube([c + [math.sin(.35) * -.0, -r - .06, 0], (0, .44, 0)], .024, 'gold', n=8); a = math.radians(20); [s.tube([c + np.array([q * math.sin(a), q * math.cos(a), 0]) * (r - .02), c + np.array([q * math.sin(a), q * math.cos(a), 0]) * (r + .075)], .014, 'gold', n=6) for q in (-1, 1)]; ball(s, c + np.array([math.sin(a), math.cos(a), 0]) * (r + .08), .026, 'gold', n=8, k=6)
    for k, (la, lo) in enumerate(((.5, .4), (-.3, 2.6), (.2, 4.4))):
        d = np.array([math.cos(la) * math.sin(lo), math.sin(la), math.cos(la) * math.cos(lo)]); [ball(s, c + (d + np.array(o)) / np.linalg.norm(d + np.array(o)) * (r + .012), .052, 'white', n=8, k=5, bone=j) for o in ((0, 0, 0), (.12, .02, .06), (-.10, .03, -.08))]
    s.fx('bolts', c + [.2, .25, .35], n=1, size=.10, life=1.7); s.fx('sparkle', c, n=3, spread=.5, rise=.4)


@prop('Hall', n=3, sit=[(0, 0, 0, .24)])
def CometCushion(s, i):
    """A round cushion with a comet's tail of silk, that flicks."""
    SKY.on(s); c = ('#5a7ae8', '#e87a4a', '#8a5ad0')[i]; s.paint('cc', 'velvet', C(c), motif='spark', motif_size=.15, motif_color='#fff0c0', motif_when=1); b = s.joint('Puff'); breathe(s, b, 4.7, .08); s.press(b, .7, .36)
    with s.at((0, 0, 0), bone=b):
        pillow(s, (0, .095, 0), (.62, .20, .62), 'cc', power=2.0, pipe='pipe', button='gold')
    t = s.joint('Tail', (0, .06, -.28), 'Puff'); s.move(t, 2.4, None, ry=[0, 14, 0, -14]); s.paint('silkt', 'leaf', C(c), color2=C('#ffe8b0'), veins=False); [blade(s, (x * .5, .05, -.26), (x * 2.2, .035, -.62 - .10 * (x == 0)), .13, 'silkt', .10, t, n=4) for x in (-.09, 0, .09)]; s.fx('glints', (0, .08, -.5), 'Tail', n=3, spread=.15, rise=.2)


@prop('Hall')
def ZodiacRug(s):
    """A round rug of the turning sky: twelve signs round a sun."""
    SKY.on(s); O = oval(1.75, 1.75, 40); sg = ('moon', 'fish', 'suit', 'crown', 'star', 'shell', 'paw', 'key', 'leaf', 'bird', 'heart', 'gear'); m = [(sg[k], math.sin(TAU * k / 12) * 1.18, math.cos(TAU * k / 12) * 1.18, .30, '#ffe08a', 180 + math.degrees(-TAU * k / 12)) for k in range(12)] + [('sun', 0, 0, .95, '#ffcf5a')]

    def field(x, z):
        r = np.hypot(x, z); a = np.arctan2(x, z); k = np.floor(a / TAU * 12 + .5); return np.where((r < .62)[:, None], pick(('#c8503a', '#e07a3a'), np.floor(a / TAU * 24 + 24)), np.where((r < .70)[:, None], C('#ffe0a0'), np.where(((r < .98) | (r > 1.40))[:, None], C('#3a2f7a'), pick(('#2a3a80', '#34469a'), k))))
    rug(s, O, [(.05, '#ffe0a0'), (.07, '#8a3a5a')], field, marks=m); s.fx('circle', (0, .05, 0), sprite='Osun', size=1.3, a=.12, alpha=.5, colour='#ffd070')


@prop('Hall', n=2, solid=.5)
def LittleScope(s, i):
    """A telescope on three legs that goes on looking by itself, up, along, and stops when it's found something."""
    SKY.on(s); s.paint('tubex', 'glaze', C(('#c86a3a', '#3a5ab0')[i]), trims=((.02, .10, C('#f2c050')), (.60, .66, C('#f2c050')), (.90, .99, C('#f2c050')))); [s.tube([(math.sin(a) * .05, 1.02, math.cos(a) * .05), (math.sin(a) * .20, .52, math.cos(a) * .20), (math.sin(a) * .36, 0, math.cos(a) * .36)], [.018, .020, .014], 'woodt', n=6) for a in np.linspace(0, TAU, 4)[:-1] + .5]; s.ringtube((0, .50, 0), .195, .008, 'gold', n=16, k=4, rot=(90, 0, 0)); turned(s, [(.05, .98), (.06, 1.02), (.04, 1.07), (.022, 1.12)], 'gold', n=10); j = s.joint('Pan', (0, 1.08, 0)); s.move(j, 11., 7., ry=[0, 38, 40, -20, -24, 10, 0]); t = s.joint('Tip', (0, 1.17, 0), 'Pan', (0, 0, 0)); s.move(t, 11., 7., rx=[0, -8, -8, 10, 9, -4, 0])
    with s.at((0, 1.17, 0), (-34, 0, 0), bone=t):
        s.tube([(0, 0, -.40), (0, 0, -.36), (0, 0, .10), (0, 0, .11), (0, 0, .52), (0, 0, .54), (0, 0, .60)], [.030, .036, .042, .055, .062, .075, .075], 'tubex', n=14, crease=40); ball(s, (0, 0, .60), (.066, .066, .018), 'pane', n=12, k=4); s.tube([(0, .0, -.42), (0, 0, -.39)], .038, 'gold', n=10); ball(s, (0, -.055, .02), .034, 'gold', n=8, k=5)
    s.fx('sparkle', (0, 1.55, .5), n=3, spread=.12, rise=.12, bone='Tip')


@prop('Hall', ground=None, fix='wall', n=2)
def StarMap(s, i):
    """A map of the sky on a wall; its stars come out one by one."""
    SKY.on(s); w, h = (1.5, 1.05)[i], (1.0, 1.35)[i]; s.paint('sky', 'velvet', C('#1c2458')); board(s, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], .03, 'sky', (0, 0, .025), bevel=.004); [s.tube([(a[0] * w / 2, a[1] * h / 2, .045), (b[0] * w / 2, b[1] * h / 2, .045)], .026, 'gold', n=6, crease=50) for a, b in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)))]; [ball(s, (x * w / 2, y * h / 2, .045), .042, 'gold', n=9, k=6) for x in (-1, 1) for y in (-1, 1)]; r = np.random.default_rng(i + 2); P = [(r.uniform(-.42, .42) * w, r.uniform(-.40, .40) * h) for _ in range(9)]; P = sorted(P); [s.tube([(a[0], a[1], .043), (b[0], b[1], .043)], .004, 'silver', n=4) for a, b in zip(P, P[1:])]; [ball(s, (x, y, .044), .016 + .008 * (k % 3), 'glow', n=6, k=4) for k, (x, y) in enumerate(P)]; s.fx('sparkle', (0, 0, .06), n=7, spread=w * .42, rise=h * .40, size=.12, colour='#fff4c8', rot=(0, 0, 0)); s.stamp('moon', (w * .30, h * .26, .04), .22, '#ffe08a', relief=.2)


@prop('Hall', solid=.9)
def AlmanacCase(s):
    """A case of almanacs with a moon-clock in its crest: the moon goes round; now and then a book shoves itself out."""
    SKY.on(s); w, h, d = 1.35, 2.05, .40; Y = carcass(s, w, h, d, 5, 'wood', 'dark', top=None); s.paint('dial', 'glaze', C('#22306a'))
    for k, (y, g) in enumerate(Y):
        if k == 2:
            bookrow(s, -w * .44, -.05, y, .14, .25, g, 11); ball(s, (.18, y + .11, .0), .10, 'pot', n=12, k=8); turned(s, [(.05, 0), (.03, .015), (.02, .03)], 'gold', (.18, y, 0), n=9); bottle(s, (.42, y, .02), 'cone', .06, .20, 'glow'); s.fx('bubbles', (.42, y + .2, .02), n=2, size=.035, rise=.15)
        else:
            bookrow(s, -w * .44, w * .44, y, .14, .25, g, 20 + k)
    j = s.joint('Shove', (.30, Y[3][0], 0)); s.move(j, 7., 1.6, z=[0, .10, .09, .10, 0, 0]); block(s, (.30, Y[3][0] + .13, .02), (.055, .25, .24), 'b1', .004, bone=j); layers(s, mirror([(0, 0), (.40, 0), (.38, .14), (.26, .40), (0, .50)]), [(.014, -.04), (0, -.026), (0, .026), (.014, .04)], 'woodx', (0, h + .04, .06), crease=40); layers(s, oval(.165, .165, 22), [(-.014, 0), (-.018, .010), (.0, .016)], 'gold', (0, h + .27, .098), front='dial'); m = s.joint('Moon', (0, h + .27, .11)); s.move(m, 24., None, rz=lambda u: -360 * u); layers(s, sized(MOON, .052), [(0, 0), (.004, .012)], 'glow', (0, h + .27 + .095, .112), bone=m); s.tube([(0, h + .27, .115), (0, h + .27 + .06, .115)], .005, 'gold', n=4, bone=m); ball(s, (0, h + .27, .116), .013, 'gold', n=7, k=4); s.fx('sparkle', (0, h + .27, .14), n=2, spread=.12, rise=.12)


@prop('Hall', ground=None, fix='ceiling')
def StarMobile(s):
    """A mobile of stars and a sleepy moon, on threads."""
    SKY.on(s); s.paint('starg', 'glow', C('#ffd860'), hot=C('#fff4c0'), glow=.7); j = hung(s, -.50, 0., 'gold', .05, .007, by=2); r = s.joint('Turn', (0, -.52, 0), j); spin(s, r, 30.); s.ringtube((0, -.52, 0), .52, .012, 'gold', n=24, k=4, rot=(90, 0, 0), crease=80, bone=r); [s.tube([(math.sin(a) * .52, -.52, math.cos(a) * .52), (0, -.44, 0)], .005, 'gold', n=4, bone=r) for a in np.linspace(0, TAU, 5)[:-1]]
    for k in range(7):
        a = TAU * k / 7; L = .26 + .34 * ((k * .618) % 1); p = np.array([math.sin(a) * .52, -.52, math.cos(a) * .52]); q = s.joint('Star%d' % k, p, 'Turn'); s.move(q, 4 + .5 * k, None, k, rz=[0, 6, 0, -6], ry=[0, 40, 0, -40]); s.tube([p, p - [0, L, 0]], .003, 'silver', n=3, bone=q); layers(s, sized(star(1, .46), .085 + .02 * (k % 2)), [(.006, -.014), (0, 0), (.006, .014)], 'starg', p - [0, L + .07, 0], crown=.012, sink=-.012, crease=30, bone=q)
    q = s.joint('Moon', (0, -.52, 0), 'Turn'); s.move(q, 6., None, rz=[0, 4, 0, -4]); s.tube([(0, -.46, 0), (0, -.78, 0)], .004, 'silver', n=3, bone=q); layers(s, sized(MOON, .17), [(.01, -.03), (0, 0), (.01, .03)], 'glow', (0, -.93, 0), crown=.016, sink=-.016, crease=40, bone=q); s.fx('halo', (0, -.92, 0), 'Moon', size=1.1, alpha=.34, colour='#ffe8b0'); s.fx('sparkle', (0, -.8, 0), 'Turn', n=5, spread=.5, rise=.25)
