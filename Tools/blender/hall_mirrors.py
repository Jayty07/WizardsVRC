"""The Hall of Mirrors: silver, moonlight and swans; everything here is getting ready for a ball (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop

SWAN = Wear(wood='#dcc6ea', dark='#4e3c86', cloth='#5c38c0', cloth2='#f2b8d8', trim='#f8f0ff', metal='#ffe0a0', motif='moon', motif_size=.16, motif_color='#c9b8ff', glow='#ffe6f4', accent='#8ac8f0', leaf='#7ac0a0', stone='#e8e0f2')


@prop('Hall', n=2, sit=[(0, .06, 0, .50)], solid=.85)
def SwanChair(s, i):
    """A swan to sit on: wings for arms, a neck that curves up beside you and turns to see who it is."""
    SWAN.on(s); c = ('#fbf8ff', '#4a3a5c')[i]; s.paint('down', 'fur', C(c), freq=14.); s.paint('quill', 'leaf', C(c), color2=lt(c, .3), veins=False); s.paint('beak', 'glaze', C(('#ff9a3a', '#e8463a')[i])); s.rings([s.ring((0, y, .0), .44 * q, .46 * q, 20) for y, q in ((0, .62), (.06, .84), (.18, 1.0), (.32, 1.0), (.40, .90))], 'down', crease=80); cushion(s, (0, .455, .06), (.62, .15, .62), 'cloth', power=2.6, pipe='pipe', button='gold')
    b = s.joint('Tail', (0, .38, -.34)); s.move(b, 4.2, .8, rz=[0, 7, -7, 5, 0])
    for k in range(7):
        a = math.radians(-54 + 18 * k); blade(s, (math.sin(a) * .06, .36, -.33), (math.sin(a) * .46, .40 + math.cos(a) * .62, -.50), .20, 'quill', .10, b, n=4)
    for q in (-1, 1):
        w = s.joint('Wing%d' % (q > 0), (q * .40, .56, -.24)); s.move(w, 6.5 + q * .4, 1.3, rz=[0, q * -9, q * 3, q * -6, 0]); s.tube(bend([(q * .36, .42, -.30), (q * .46, .60, -.10), (q * .47, .62, .16), (q * .42, .50, .36)], 7), [(0, .10), (.5, .085), (1, .040)], 'down', n=10, crease=80, bone=w)
        for k in range(5):
            z = .30 - .14 * k; blade(s, (q * .46, .60 - .012 * k, z * .8), (q * .50, .30 - .015 * k, z - .16), .17, 'quill', -.10, w, n=3)
    n1 = s.joint('Neck', (.33, .36, .32)); s.move(n1, 5.6, None, rx=[0, 4, 0, -4], rz=[2, 0, -3, 0]); P = [(.30, .34, .30), (.38, .56, .52), (.35, .92, .46), (.33, 1.16, .30)]; s.tube(bend(P, 10), [(0, .105), (.35, .066), (.8, .044), (1, .046)], 'down', n=10, crease=80, bone=n1); h = s.joint('Head', (.33, 1.17, .30), 'Neck'); s.look(h, 5.0, 60, 20); s.move(h, 6.2, None, ry=[0, 14, 0, -10], rx=[4, 0, 6, 0])
    with s.at((.33, 1.20, .33), bone=h):
        ball(s, (0, 0, 0), (.066, .062, .085), 'down', n=12, k=7); s.tube([(0, -.005, .06), (0, -.022, .13), (0, -.030, .185)], [.034, .026, .010], 'beak', n=8, crease=70, flat=(1, .6)); ball(s, (0, .012, .080), (.020, .020, .020), 'ink', n=7, k=5); [ball(s, (q * .054, .016, .034), .011, 'ink', n=7, k=5) for q in (-1, 1)]; board(s, sized(CROWN, .045, .034), .012, 'gold', (0, .072, -.01), bevel=.003); ball(s, (0, .055, -.01), (.030, .014, .018), 'gold', n=8, k=4)
    s.fx('feathers', (0, .5, 0), n=2, spread=.5, colour=c); s.fx('sparkle', (.33, 1.28, .32), 'Head', n=2, spread=.06, rise=.04, size=.07)


@prop('Hall', sit=[(0, 0, 0, .50)], solid=.8)
def MoonStool(s):
    """A dressing stool on two crescent moons that rock."""
    SWAN.on(s); j = s.joint('Rock', (0, .0, 0)); s.move(j, 4.4, None, rx=[0, 1.6, 0, -1.6])
    with s.at((0, 0, 0), bone=j):
        for q in (-1, 1):
            board(s, [(math.sin(a) * .27, .285 - math.cos(a) * .285) for a in np.linspace(-1.75, 1.75, 16)] + [(math.sin(a) * .20, .345 - math.cos(a) * .225) for a in np.linspace(1.55, -1.55, 12)], .035, 'gold', (q * .17, 0, 0), (0, 90, 0), .010)
        s.tube([(-.17, .16, 0), (.17, .16, 0)], .014, 'silver', n=7); s.rings([s.ring((0, y, 0), .235 * q, .235 * q, 18) for y, q in ((.355, .80), (.375, 1.0), (.41, 1.0), (.425, .94))], 'woodt', crease=50); [s.tube([(q * .17, .30, z), (q * .17, .37, z * .8)], .016, 'gold', n=6) for q in (-1, 1) for z in (-.24, .24)]; pillow(s, (0, .465, 0), (.44, .10, .44), 'cloth2', power=2.0, pipe='pipe', button='gold', n=18)
        [tassel(s, (math.sin(a) * .23, .372, math.cos(a) * .23), .07) for a in np.linspace(0, TAU, 9)[:-1]]
    s.fx('moons', (0, .52, 0), n=2, spread=.30, size=.06, near=2.2)


@prop('Hall', solid=.5)
def LilyLamp(s):
    """A lamp that's three lilies on one stem: closed and dim till you come, then they open and lean over you."""
    SWAN.on(s); s.paint('bloomx', 'leaf', C('#ffe0f0'), color2=C('#ff9ac8'), tip=.2, veins=False); turned(s, [(.21, 0), (.215, .02), (.16, .05), (.06, .08), (.035, .14)], 'gold', n=18); cane(s, [(0, .10, 0), (.05, .60, 0), (-.04, 1.10, .02), (0, 1.40, 0)], [(0, .026), (1, .018)], 'stem', 9, 8)
    for k, (a, h, r) in enumerate(((.4, 1.86, .30), (2.6, 1.68, .34), (4.6, 1.50, .30))):
        d = np.array([math.sin(a), 0, math.cos(a)]); o = np.array(((-.008, 1.34, .010), (-.028, 1.20, .016), (-.038, 1.05, .018))[k]); j = s.joint('Stem%d' % k, o); s.move(j, 5 + k * .7, None, k, rx=[0, 3, 0, -3], rz=[3, 0, -3, 0]); s.lean(j, 3.0, 9); top = d * r + [0, h, 0]; s.tube(bend([o, d * r * .3 + [0, h - .08, 0], d * r * .8 + [0, h + .06, 0], top], 7), [(0, .017), (1, .012)], 'stem', n=6, crease=80, bone=j); f = d * .5 + [0, -1, 0]; f /= np.linalg.norm(f)
        yaw = math.degrees(math.atan2(f[0], f[2])); pit = math.degrees(math.acos(f[1])); ball(s, top, .026, 'stem', n=8, k=5, bone=j)
        with s.at(top, (0, yaw, 0)), s.at((0, 0, 0), (pit, 0, 0)):
            for m in range(6):
                b = TAU * m / 6; e = s.joint('Petal%d_%d' % (k, m), (math.sin(b) * .018, .01, math.cos(b) * .018), 'Stem%d' % k, (0, math.degrees(b), 0)); s.move(e, 6., None, m * .1, rx=[0, 3, 0, 2]); s.move(e, 5., None, near=3.2, rx=[26, 31, 27, 30])
                with s.at((0, 0, 0), (0, math.degrees(b), 0)):
                    blade(s, (0, .0, .014), (0, .27, .10), .12, 'bloomx', -.12, e, n=4)
            ball(s, (0, .068, 0), (.026, .060, .026), 'glow', n=8, k=6, bone=j)
        s.fx('halo', top + f * .12, 'Stem%d' % k, size=.8, alpha=.34, colour='Glow')
    [blade(s, ((.024, .046, .044)[k], .30 + .2 * k, 0), (q * .26, .62 + .22 * k, .10), .12, 'leaf', .25) for k, q in enumerate((1, -1, 1))]; s.fx('dust', (0, 1.6, 0), n=5, colour='#ffd8f0', spread=.4)


@prop('Hall', solid=.85)
def SwanVanity(s):
    """A dressing table under an oval glass; its powder puff dabs, its drawer won't stay shut, its candles are always lit."""
    SWAN.on(s); s.paint('mirror', 'glaze', C('#cfe2f8')); w = 1.15; board(s, loop([(-w * .52, -.24), (0, -.26), (w * .52, -.24), (w * .50, .10), (w * .22, .26), (0, .22), (-w * .22, .26), (-w * .50, .10)], 3), .045, 'woodx', (0, .74, 0), (90, 0, 0), .012); legs(s, w * .82, .34, .72, .028, style='scroll', mat='woodt', foot_mat='gold'); block(s, (0, .655, .02), (w * .82, .13, .36), 'woodx', .012); d = s.joint('Drawer', (0, .655, .20)); s.move(d, 6.2, 1.4, z=[0, .07, .05, .08, 0, 0]); s.move(d, 5., None, near=2.4, z=[.10, .13, .10, .12]); block(s, (0, .655, .09), (.46, .105, .24), 'cloth2', .008, bone=d); ball(s, (0, .655, .225), .020, 'gold', n=8, k=5, bone=d); s.stamp('moon', (0, .74 + .023, .08), .12, '#b8a8e0', (0, 1, 0), (0, 0, -1), relief=.2)
    O = oval(.31, .41, 26); layers(s, O, [(.0, -.022), (-.03, -.012), (-.035, .012), (-.012, .026), (.008, .012)], 'gold', (0, 1.26, -.16), (-6, 0, 0), front='mirror', crease=55); [cane(s, [(q * .22, .76, -.16), (q * .34, .92, -.16), (q * .27, 1.05, -.165)], .014, 'gold', 6, 6) for q in (-1, 1)]; ball(s, (0, 1.70, -.205), (.05, .05, .03), 'gem', n=8, k=5); [curl(s, (q * .10, 1.69, -.205), .055, .014, 'gold', 1.1, way=q, steps=10) for q in (-1, 1)]
    [candle(s, (q * .44, .762, -.10), .15, .018, 'gold', halo=.5) for q in (-1, 1)]; p = s.joint('Puff', (.24, .80, .10)); s.move(p, 5.0, 1.1, rz=[0, 16, -4, 14, 0]); turned(s, [(.052, 0), (.056, .012), (.054, .04), (.03, .045)], 'china', (.24, .762, .10), n=12); ball(s, (.24, .825, .10), (.050, .034, .050), 'cloth2', n=10, k=6, bone=p); ball(s, (.24, .862, .10), .012, 'gold', n=6, k=4, bone=p); bottle(s, (-.26, .762, .08), 'drop', .034, .12, 'gem'); bottle(s, (-.17, .762, .14), 'cone', .026, .085, 'pot'); s.fx('dust', (.24, .86, .10), n=5, spread=.08, rise=.08, colour='#ffd8ec', alpha=1., size=.03); s.fx('sparkle', (0, 1.26, -.08), n=4, spread=.26, rise=.34)


@prop('Hall', n=2, solid=.7)
def HatTree(s, i):
    """A tree that grows hats. Now and then one of them tips itself to you."""
    SWAN.on(s); [s.tube(bend([(0, .16, 0), (math.sin(a) * .16, .06, math.cos(a) * .16), (math.sin(a) * .27, .008, math.cos(a) * .27)], 4), [(0, .034), (1, .012)], 'woodt', n=6, crease=80) for a in np.linspace(0, TAU, 5)[:-1] + .3]; cane(s, [(0, .05, 0), (.02, .8, 0), (-.01, 1.62, 0)], [(0, .036), (1, .022)], 'woodt', 8, 8); cols = (('#7a5ad0', '#e05a8a', '#3a9ac0', '#e8b84a'), ('#d84a5a', '#4a6ad8', '#4aa86a', '#8a4ab8'))[i]; ball(s, (-.01, 1.64, 0), .030, 'gold', n=9, k=6)
    for k, (a, y, r) in enumerate(((.5, 1.46, .27), (2.7, 1.30, .30), (4.5, 1.12, .29), (.0, 1.62, .0))):
        s.paint('hat%d' % k, 'velvet', C(cols[k]), motif=('star', 'moon', 'spark', 'sun')[k], motif_size=.10, motif_color='#ffe8a0'); d = np.array([math.sin(a), 0, math.cos(a)]); p = d * r + [0, y + (.06 if r else .02), 0]
        if r:
            cane(s, [(0, y - .14, 0), d * r * .6 + [0, y - .10, 0], d * r + [0, y + .05, 0]], [(0, .017), (1, .012)], 'woodt', 5, 6); ball(s, p, .028, 'gold', n=8, k=5)
        j = s.joint('Hat%d' % k, p); s.move(j, 6.5 + k * 1.3, 1.2, rx=[0, 14 * d[2] + 5, -4, 9 * d[2], 0], rz=[0, -14 * d[0], 4, -9 * d[0], 0]); hat(s, p + [0, -.02, 0], .15, .30, 'hat%d' % k, 'gold', (.25, -.3, .3, .2)[k], j, (d[2] * 8, 0, -d[0] * 8))
    s.fx('stars', (0, 1.75, 0), n=3, spread=.30, rise=.35, size=.06)


@prop('Hall', solid=.6)
def BallGown(s):
    """A gown with nobody in it, trying its own steps: it turns, its ribbons fly out, it curtsies."""
    SWAN.on(s); s.paint('silk', 'cloth', C('#6a8af0'), folds=11, fold=.42, trims=((.0, .05, C('#f8f0ff')), (.88, .93, C('#ffe08a')))); s.paint('over', 'cloth', C('#c8a8ff'), folds=8, fold=.4, trims=((.0, .06, C('#ffe08a')),)); turned(s, [(.17, 0), (.175, .02), (.05, .045), (.02, .08)], 'gold', n=16); s.tube([(0, .06, 0), (0, .92, 0)], .014, 'gold', n=7); j = s.joint('Turn', (0, .10, 0)); s.move(j, 9., 5.2, ry=[0, 70, 200, 330, 360], tall=[1, 1, .97, 1.01, 1], rz=[0, 2, -2, 1, 0])
    n = 22; R = lambda y, r, w: [(math.sin(TAU * k / n) * r * (1 + w * math.cos(TAU * k * 5.5 / n) * (1 if k % 2 else -1) * 0 + w * (.5 if k % 2 else -.5)), y, math.cos(TAU * k / n) * r * (1 + w * (.5 if k % 2 else -.5))) for k in range(n)]
    with s.at((0, 0, 0), bone=j):
        s.rings([R(.045, .46, .14), R(.30, .37, .13), R(.60, .25, .10), R(.86, .135, .04), R(.92, .115, 0)], 'silk', cap0='lining', cap1=False, crease=60); s.rings([R(.44, .345, .12), R(.66, .25, .11), R(.88, .138, .05)], 'over', cap0=False, cap1=False, orient=False, crease=60); s.rings([s.ring((0, y, 0), rx, rz, 16) for y, rx, rz in ((.90, .112, .095), (1.0, .125, .10), (1.12, .155, .115), (1.22, .16, .10), (1.27, .12, .075))], 'silk', crease=80, cap0=False); s.belt((0, .905, 0), .118, .100, .05, .010, 'trim', n=16); [ball(s, (q * .175, 1.20, 0), (.065, .058, .060), 'over', n=10, k=6) for q in (-1, 1)]; ball(s, (0, 1.29, 0), (.045, .035, .045), 'woodt', n=9, k=5); ball(s, (0, 1.12, .112), .018, 'gem', n=7, k=5)
        for q in (-1, 1):
            r = s.joint('Ribbon%d' % (q > 0), (q * .05, .90, -.10), 'Turn'); s.move(r, 3.1, None, q, rx=[0, -16, -4, -22], rz=[0, q * 8, 0, q * 4]); s.tube(bend([(q * .03, .91, -.095), (q * .10, .74, -.26), (q * .13, .46, -.42), (q * .20, .20, -.52)], 6), [(0, .026), (1, .036)], 'trim', n=4, flat=(1, .16), crease=80, bone=r)
        [ball(s, (q * .045, .91, -.115), (.050, .034, .022), 'trim', n=8, k=5) for q in (-1, 1)]
    s.fx('stars', (0, .3, 0), n=5, spread=.45, rise=.9, size=.07); s.fx('glints', (0, 1.0, 0), n=3)


@prop('Hall', solid=.9)
def MoonScreen(s):
    """A screen of three leaves with the moon waxing across them. It folds and unfolds a little, as if somebody's behind it."""
    SWAN.on(s); s.paint('silkx', 'velvet', C('#3a3a7a'), motif='star', motif_size=.17, motif_color='#ffe8a0', motif_w=.34); s.paint('moonx', 'glow', C('#fff4d0'), hot=C('#ffffff'), glow=.6); w, h = .62, 1.85; hs = [0, 0, 0]
    a = s.joint('Left', (-w / 2, 0, 0)); s.move(a, 7., None, ry=[0, 5, 0, -3]); b = s.joint('Right', (w / 2, 0, 0)); s.move(b, 7., None, 2., ry=[0, -5, 0, 3])
    for k, (x, yaw, j) in enumerate(((-w / 2, -28, a), (0, 0, None), (w / 2, 28, b))):
        with s.at((x, 0, 0), (0, yaw if k != 1 else 0, 0), bone=j), s.at(((-w / 2, 0, w / 2)[k] - (.0 if k == 1 else 0), 0, 0)):
            O = mirror([(0, .10), (w * .47, .10), (w * .47, h - .22), (w * .30, h - .06), (0, h)]); board(s, O, .022, 'silkx', bevel=.004); e = [(x_, y_, 0) for x_, y_ in O]; s.tube(e + e[:2], .020, 'gold', n=6, cap0=False, cap1=False, crease=50); [s.tube([(q * w * .44, .0, 0), (q * w * .44, .12, 0)], .020, 'gold', n=6) for q in (-1, 1)]; ball(s, (0, h + .03, 0), .030, 'gold', n=8, k=6)
            if k == 1:
                layers(s, oval(.17, .17, 20), [(0, 0), (.01, .022)], 'moonx', (0, 1.24, .008), crown=.01)
            else:
                layers(s, sized(MOON, .17 * (1 if k == 0 else -1), .17), [(0, 0), (.006, .022)], 'moonx', (0, 1.24, .008))
    s.fx('halo', (0, 1.24, .10), size=.9, alpha=.30, colour='#fff0c0'); s.fx('sparkle', (0, 1.1, .06), n=5, spread=.55, rise=.6)


@prop('Hall', ground=None, fix='ceiling')
def CrystalChandelier(s):
    """Two hoops of candles and forty crystals on a chain; it sways, and throws its light about."""
    SWAN.on(s); s.paint('drop', 'gem', C('#dff0ff'), glow=.45); j = hung(s, -1.15, 0., 'gold', .08, .012, by=2.5, every=7.)
    with s.at((0, 0, 0), bone=j):
        turned(s, [(.02, -2.02), (.055, -1.96), (.03, -1.90), (.07, -1.78), (.10, -1.66), (.05, -1.54), (.035, -1.40), (.06, -1.28), (.05, -1.16), (.0, -1.14)], 'gold', n=12)
        for r, y, n in ((.78, -1.62, 10), (.46, -1.30, 6)):
            s.ringtube((0, y, 0), r, .018, 'gold', n=26, k=5, rot=(90, 0, 0), crease=80)
            for k in range(n):
                a = TAU * k / n; d = np.array([math.sin(a), 0, math.cos(a)]); cane(s, [d * .05 + [0, y - .10, 0], d * r * .5 + [0, y - .16, 0], d * r + [0, y, 0]], [(0, .014), (1, .011)], 'gold', 5, 5); turned(s, [(.018, 0), (.042, .02), (.046, .035), (.02, .03)], 'gold', d * r + [0, y, 0], n=8); s.tube([d * r + [0, y + .02, 0], d * r + [0, y + .13, 0]], .013, 'wax', n=6); s.fx('flame', d * r + [0, y + .135, 0], j, size=.10)
                e = d * r + [0, y + .008, 0]; [s.tube([e - [0, .02 + .052 * m, 0], e - [0, .045 + .055 * m, 0], e - [0, .078 + .055 * m, 0]], [.004, .014 - .002 * m, .002], 'drop', n=4, crease=20) for m in range(2)]
        for k in range(14):
            a = TAU * k / 14; p0, p1 = np.array([math.sin(a) * .46, -1.31, math.cos(a) * .46]), np.array([math.sin(a) * .78, -1.61, math.cos(a) * .78]); s.tube([p0, (p0 + p1) / 2 - [0, .05, 0], p1], .005, 'drop', n=4); [ball(s, p0 + (p1 - p0) * t - [0, .20 * t * (1 - t), 0], .013, 'drop', n=5, k=3) for t in (.25, .5, .75)]
        s.fx('halo', (0, -1.5, 0), j, size=3.2, alpha=.34, colour='#ffe8c8'); s.fx('sparkle', (0, -1.6, 0), j, n=8, spread=.7, rise=.35, colour='#ffffff')


@prop('Hall', solid=.85)
def GownWardrobe(s):
    """A wardrobe that can't keep its clothes in: the doors creak open and a sleeve waves."""
    SWAN.on(s); s.paint('sleeve', 'cloth', C('#e05a8a'), folds=4, trims=((.86, .96, C('#ffe08a')),)); w, h, d = 1.30, 2.10, .62; block(s, (0, .08, 0), (w + .06, .16, d + .04), 'dark' + 'x', .02); block(s, (0, h + .03, 0), (w + .10, .07, d + .08), 'woodx', .02); board(s, mirror([(0, 0), (w * .44, 0), (w * .40, .10), (w * .22, .13), (w * .12, .26), (0, .30)]), .06, 'woodx', (0, h + .06, d * .32), bevel=.014); s.stamp('swirl', (0, h + .18, d * .36), .16, '#8a7aa8', relief=.3); [block(s, (q * (w / 2 - .03), h / 2 + .08, 0), (.06, h - .14, d), 'woody', .014) for q in (-1, 1)]; s.mesh([(-w / 2 + .05, .16, -d / 2 + .03), (w / 2 - .05, .16, -d / 2 + .03), (w / 2 - .05, h, -d / 2 + .03), (-w / 2 + .05, h, -d / 2 + .03)], [(0, 1, 2, 3)], 'night', orient=False); s.mesh([(-w / 2, .0, -d / 2 + .002), (w / 2, .0, -d / 2 + .002), (w / 2, h, -d / 2 + .002), (-w / 2, h, -d / 2 + .002)], [(3, 2, 1, 0)], 'dplanky', orient=False); s.tube([(-w / 2 + .05, h - .22, 0), (w / 2 - .05, h - .22, 0)], .014, 'gold', n=6)
    for k, (x, c) in enumerate(((-.42, '#7a5ad0'), (-.22, '#3a9ac0'), (.0, '#f2d8a0'), (.22, '#e05a8a'), (.42, '#4aa87a'))):
        s.paint('g%d' % k, 'cloth', C(c), folds=3, fold=.4); s.loft([((x, .40, 0), .085, .19), ((x, .9, 0), .075, .17), ((x, 1.45, 0), .055, .15), ((x, 1.70, 0), .04, .16), ((x, h - .222, 0), .012, .05)], 'g%d' % k, n=8, crease=80)
    for q in (-1, 1):
        j = s.joint('Door%d' % (q > 0), (q * (w / 2 - .02), 0, d / 2)); s.move(j, 7.5, 2.4, .3 * q, ry=[0, q * -14, q * -9, q * -16, 0]); s.move(j, 6., None, near=2.8, ry=[q * -52, q * -60, q * -50, q * -58])
        with s.at((q * (w / 2 - .02), 0, d / 2), (0, -q * 6, 0), bone=j):
            block(s, (-q * w * .245, h / 2 + .09, .015), (w * .485, h - .20, .045), 'woody', .012); [layers(s, sized(oval(.20, .33, 18, power=2.6), 1, c=(-q * w * .245, y)), [(0, 0), (.012, .016)], 'cloth', (0, 0, .034)) for y in (.62, 1.48)]; ball(s, (-q * w * .455, 1.05, .055), .022, 'gold', n=8, k=5); [s.tube([(0, y - .05, 0), (0, y + .05, 0)], .016, 'gold', n=6) for y in (.4, 1.8)]
    a = s.joint('Sleeve', (.22, 1.52, .10)); s.move(a, 3.4, None, near=2.8, rz=[0, 22, -8, 26], rx=[-44, -36, -52, -40]); s.tube(bend([(.22, 1.52, .04), (.20, 1.36, .11), (.13, 1.20, .15), (.11, 1.08, .13)], 6), [(0, .06), (1, .075)], 'sleeve', n=9, crease=80, bone=a); s.fx('stars', (0, 1.2, .3), n=4, near=2.8, spread=.35, rise=.6)


@prop('Hall')
def MoonRug(s):
    """A long rug with the moon going through its phases."""
    SWAN.on(s); O = oval(2.1, .95, 34, power=3.2); rug(s, O, [(.05, '#f8f0ff'), (.06, '#7a5ad0'), (.03, '#ffe08a')], lambda x, z: np.where(((np.floor(x * 5) + np.floor(z * 5)) % 2 == 0)[:, None], C('#3a3a78'), C('#40407f')), marks=[('halo', 0, 0, .01, '#fff')][:0] + [('moon', -1.05, 0, .46, '#ffe9b0'), ('moon', 1.05, 0, .46, '#ffe9b0', 180), ('dot', 0, 0, .74, '#fff2cc')] + [('spark', x, z, .16, '#c8d8ff') for x, z in ((-.52, .42), (.55, -.44), (-.60, -.38), (.5, .40), (-1.6, .34), (1.6, -.3), (0, .62), (0, -.62))], fringe=None, dens=48); s.fx('sparkle', (0, .06, 0), n=6, spread=1.4, rise=.03, size=.08)


@prop('Hall', sit=[(0, 0, 0, .46)], solid=.85)
def TasselPouf(s):
    """A great round pouf, buttoned and tasselled, that puffs itself up."""
    SWAN.on(s); j = s.joint('Puff'); breathe(s, j, 4.8, .06); s.press(j, 1.0, .20); s.paint('petalx', 'velvet', C('#e58ac0'), motif='stripes', motif_size=.16, around=16, motif_color='#f8c8e4', tufts=[(0, .46, 0, .16)])
    with s.at((0, 0, 0), bone=j):
        turned(s, [(.40, 0), (.46, .03), (.50, .14), (.49, .27), (.43, .38), (.30, .44), (.12, .455), (.0, .44)], 'petalx', n=24, crease=80); s.ringtube((0, .375, 0), .435, .018, 'trim', n=24, k=5, rot=(90, 0, 0), crease=80); ball(s, (0, .455, 0), (.05, .024, .05), 'gold', n=10, k=5)
        for k in range(8):
            a = TAU * k / 8; tassel(s, (math.sin(a) * .452, .365, math.cos(a) * .452), .13)
    s.fx('hearts', (0, .5, 0), n=2, near=1.8, size=.07)


@prop('Hall', ground=None, fix='wall')
def ShardMirror(s):
    """A looking-glass that broke and was hung up anyway: every piece on its own silver wire, turning."""
    SWAN.on(s); s.paint('mirror', 'glaze', C('#d8e6ff')); r = np.random.default_rng(4); cane(s, [(-.72, 1.02, .05), (0, 1.16, .07), (.72, 1.02, .05)], .022, 'gold', 8, 7); [turned(s, [(.05, 0), (.055, .012), (.03, .03), (.018, .06)], 'gold', (x, y, 0), (90, 0, 0), n=10) for x, y in ((-.5, 1.075), (.5, 1.075))]
    for k in range(9):
        x = -.64 + .16 * k; top = 1.02 + .14 * (1 - (x / .72) ** 2); L = r.uniform(.12, .55); j = s.joint('Shard%d' % k, (x, top, .06)); s.move(j, 5 + r.uniform(0, 3), None, k, ry=[0, 34, 0, -30], rz=[2, 0, -2, 0]); s.tube([(x, top, .06), (x, top - L, .06)], .004, 'silver', n=4, bone=j); n = 5 + k % 2; O = [(math.cos(TAU * m / n + k) * r.uniform(.06, .12), math.sin(TAU * m / n + k) * r.uniform(.09, .17)) for m in range(n)]; y = top - L - max(q[1] for q in O) + .012; board(s, O, .014, 'mirror', (x, y, .06), bevel=.004, bone=j); ball(s, (x, top - L, .06), .012, 'silver', n=6, k=4, bone=j)
    s.fx('sparkle', (0, .6, .1), n=6, spread=.7, rise=.4, colour='#ffffff')
