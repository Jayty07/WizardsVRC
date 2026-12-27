"""The Golden Crumb: china, icing and steam (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop

CAKE = Wear(wood='#b07a4a', dark='#6a3f2c', cloth='#e87a6a', cloth2='#8fd8c0', trim='#fff4e0', metal='#f0b85a', glow='#ffe0a8', accent='#5aa8e0', leaf='#6fc04a', paint='#fff4e4')


def icing(s, r, y, mat, n=20, drop=.06, seed=0, bone=None, thick=.02):
    """Icing on a round cake: a smooth top that has run down its sides."""
    q = np.random.default_rng(seed); d = [drop * (.35 + .65 * abs(math.sin(k * 1.9 + seed))) * q.uniform(.7, 1.2) for k in range(n)]; R = lambda f, dy: [(math.sin(TAU * k / n) * r * f, y - (d[k] if dy == 'low' else dy), math.cos(TAU * k / n) * r * f) for k in range(n)]; s.rings([R(.985, 'low'), R(1.055, .012), R(1.0, -thick * .6), R(.6, -thick)], mat, cap0=False, crease=80, bone=bone)


@prop('Hall', n=2, sit=[(0, .02, 0, .47)], solid=.92)
def TeacupSeat(s, i):
    """A teacup you can curl up in, saucer, spoon and all; it steams."""
    CAKE.on(s); c = ('#e8607a', '#4a90d8')[i]; s.paint('cup', 'glaze', C('#fff8f0'), motif=('heart', 'petal')[i], motif_size=.17, motif_color=c, around=9); s.paint('cupin', 'glaze', C(lt(c, .5))); s.paint('tea', 'velvet', C(('#c8803a', '#8a5a3a')[i])); turned(s, [(.30, 0), (.32, .02), (.58, .055), (.66, .085), (.645, .095), (.56, .070), (.26, .045)], 'cup', n=26); n = 24
    s.rings([[(math.sin(TAU * k / n) * r, y + b * (.5 - .5 * math.cos(TAU * k / n)), math.cos(TAU * k / n) * r) for k in range(n)] for r, y, b in ((.24, .045, 0), (.27, .075, 0), (.42, .20, 0), (.49, .40, .10), (.51, .52, .30), (.485, .525, .30), (.46, .42, .10), (.40, .37, 0))], 'cup', crease=80); s.tube([(math.sin(TAU * k / n) * .498, .520 + .30 * (.5 - .5 * math.cos(TAU * k / n)), math.cos(TAU * k / n) * .498) for k in range(n + 1)], .018, 'gold', n=5, cap0=False, cap1=False, crease=80); cushion(s, (0, .40, .0), (.86, .15, .86), 'tea', power=2.0, n=20); pillow(s, (0, .60, -.30), (.42, .14, .36), 'cloth' if i == 0 else 'accent', (66, 0, 0), pipe='pipe', button='gold')
    cane(s, [(.47, .60, -.10), (.72, .62, -.12), (.74, .38, -.10), (.45, .28, -.08)], [(0, .040), (.5, .032), (1, .036)], 'cup', 12, 8); j = s.joint('Spoon', (-.40, .09, .40)); s.move(j, 5.0, .9, rz=[0, 3, -2, 2, 0]); s.tube([(-.55, .088, .10), (-.42, .080, .38), (-.30, .080, .50)], [.016, .012, .014], 'silver', n=6, bone=j); ball(s, (-.24, .080, .54), (.060, .014, .045), 'silver', n=10, k=5, bone=j); s.fx('steam', (0, .62, 0), n=4, spread=.26, rise=.5, size=.18); s.fx('hearts' if i == 0 else 'petals', (0, .9, 0), n=2, near=2.0)


@prop('Hall', n=4, sit=[(0, 0, 0, .47)], solid=.85)
def MacaronStool(s, i):
    """A macaron, stool size: the filling squashes out when you sit."""
    CAKE.on(s); c = ('#f08ab0', '#8fd8a0', '#c8a0f0', '#f0c868')[i]; s.paint('shell', 'velvet', C(c)); s.paint('cream', 'plain', C(('#fff0e0', '#8a5a3a', '#fff0a8', '#e8607a')[i])); j = s.joint('Top', (0, .17, 0)); s.press(j, .55, .16); s.move(j, 4.8 + .4 * i, 1.1, tall=[1, .95, 1.04, .98, 1], ry=[0, 0, 6, -4, 0]); r_ = np.random.default_rng(i); n = 26; fr = lambda y, r: [(math.sin(TAU * k / n) * (r + .012 * (k % 2)), y, math.cos(TAU * k / n) * (r + .012 * (k % 2))) for k in range(n)]
    s.rings([s.ring((0, y, 0), q, q, n) for y, q in ((0, .20), (.02, .235), (.09, .250), (.14, .245))] + [fr(.155, .250), fr(.185, .246)], 'shell', crease=70); s.rings([s.ring((0, y, 0), q, q, n) for y, q in ((.165, .22), (.19, .252), (.23, .258), (.27, .252), (.29, .22))], 'cream', crease=80, bone=j)
    with s.at((0, 0, 0), bone=j):
        s.rings([fr(.268, .246), fr(.298, .250)] + [s.ring((0, y, 0), q, q, n) for y, q in ((.31, .245), (.37, .252), (.43, .225), (.462, .15), (.470, .06))], 'shell', crease=70)
        for k in range(3):
            a = k * 2.1 + i; ball(s, (math.sin(a) * .10, .466, math.cos(a) * .10), (.026, .012, .018), ('gold', 'cream', 'gold')[k], n=7, k=4)
    s.fx('crumbs', (0, .30, 0), n=4, spread=.32, rise=.10, near=1.6, colour=c); s.fx('sparkle', (0, .5, 0), n=1, spread=.2, rise=.05, size=.06)


@prop('Hall', n=2, sit=[(0, .01, 0, .48)], solid=.85)
def SpoonChair(s, i):
    """A café chair with a waffle for a seat, its back a fork and spoon that would rather be dancing."""
    CAKE.on(s); s.paint('waffle', 'velvet', C(('#d8984a', '#c8683a')[i]), motif='checks', motif_size=.07, motif_color=('#f0c078', '#e89a68')[i]); m = ('silver', 'gold')[i]
    for k in range(4):
        a = TAU * (k + .5) / 4; d = np.array([math.sin(a), 0, math.cos(a)]); cane(s, [d * .17 + [0, .44, 0], d * .25 + [0, .22, 0], d * .29 + [0, .012, 0]], .017, m, 7, 7); ball(s, d * .29 + [0, .014, 0], (.030, .014, .030), m, n=8, k=4)
    s.ringtube((0, .20, 0), .245, .010, m, n=18, k=4, rot=(90, 0, 0), crease=80); s.rings([s.ring((0, y, 0), q, q, 20) for y, q in ((.425, .20), (.435, .225), (.455, .225))], 'woodx', crease=50); cushion(s, (0, .475, 0), (.46, .075, .46), 'waffle', power=2.6, pipe='pipe'); ball(s, (.06, .512, .02), (.050, .018, .046), 'trim', n=8, k=4, bone='Seat')
    for k, q in enumerate((-1, 1)):
        j = s.joint('Cutlery%d' % k, (q * .11, .44, -.20)); s.move(j, 3.4, None, k * 1.7, rz=[0, 5, 0, -5]); s.move(j, 1.4, None, k * .7, near=2.0, rz=[0, 9, 0, -9]); s.tube([(q * .11, .43, -.19), (q * .12, .66, -.225), (q * .115, .92, -.255)], [.017, .013, .016], m, n=7, bone=j)
        with s.at((q * .115, 1.0, -.262), (-6, 0, 0), bone=j):
            if (k + i) % 2:
                layers(s, oval(.074, .108, 18), [(.012, -.018), (0, 0), (.006, .012), (.020, .004)], m, crown=-.012, crease=60)
            else:
                board(s, mirror([(0, -.09), (.030, -.085), (.066, -.02), (.066, .0), (0, .0)]), .022, m, bevel=.006); [s.tube([(x, -.005, 0), (x, .115, .010)], [.013, .006], m, n=5) for x in (-.053, -.018, .018, .053)]
    s.tube([(-.20, .74, -.235), (.20, .74, -.235)], .012, m, n=6); [ball(s, (q * .20, .74, -.235), .020, m, n=8, k=5) for q in (-1, 1)]; s.fx('sparkle', (0, 1.08, -.25), n=2, spread=.14, rise=.06, size=.07)


@prop('Hall', solid=.88)
def CakeTable(s):
    """A cake with a tablecloth of icing: candles round the edge, and a slice that keeps edging out."""
    CAKE.on(s); s.paint('sponge', 'velvet', C('#e8b070'), motif='bands', motif_size=.16, motif_color='#f8e0b0', motif_w=.5); s.paint('ice', 'velvet', C('#ffd8e4')); turned(s, [(.36, 0), (.38, .025), (.20, .06), (.08, .10), (.06, .30), (.10, .36), (.30, .42), (.68, .46), (.70, .48)], 'china', n=24); s.rings([s.ring((0, y, 0), q, q, 26) for y, q in ((.475, .52), (.50, .545), (.70, .545))], 'sponge', crease=60); icing(s, .545, .725, 'ice', 26, .13, 1); s.lathe([(.56, .738), (0, .742)], 'ice', n=26, cap0=False)
    for k in range(8):
        a = TAU * k / 8 + .2; p = (math.sin(a) * .50, .735, math.cos(a) * .50)
        (candle(s, p, .085, .013, halo=0) if k % 2 == 0 else (ball(s, (p[0], .755, p[2]), .034, 'red', n=9, k=6), s.tube([(p[0], .78, p[2]), (p[0] + .012, .82, p[2])], .004, 'stem', n=4)))
    s.fx('halo', (0, .9, 0), size=1.6, alpha=.24, colour='Glow'); turned(s, [(.10, .740), (.105, .752), (.02, .76), (.02, .80), (.075, .82), (.08, .83), (.0, .826)], 'china', n=16); j = s.joint('Bun', (0, .826, 0)); s.move(j, 3.8, .9, tall=[1, .90, 1.1, .97, 1], rz=[0, 0, 6, -4, 0]); ball(s, (0, .850, 0), (.056, .040, .056), 'cloth', n=11, k=6, bone=j); ball(s, (0, .886, 0), .014, 'red', n=7, k=5, bone=j)
    b = s.joint('Mouse', (.40, .475, .30)); s.move(b, 6., 2.4, z=[0, .0, .03, .03, 0, 0], ry=[0, 0, 30, -30, 0, 0]); fur(s, 'mouse', '#b8a8b8', freq=26.); ball(s, (.42, .515, .44), (.042, .042, .058), 'mouse', n=10, k=6, bone=b); ball(s, (.445, .535, .495), .034, 'mouse', n=9, k=6, bone=b); [ball(s, (.445 + q * .028, .568, .488), (.020, .022, .010), 'cloth', n=8, k=4, bone=b) for q in (-1, 1)]; [ball(s, (.445 + q * .013, .545, .524), .006, 'ink', n=5, k=3, bone=b) for q in (-1, 1)]; s.fx('crumbs', (.44, .56, .54), 'Mouse', n=3, spread=.05, rise=.03, size=.02)


@prop('Hall', solid=.5)
def CupcakeLamp(s):
    """A standing lamp with a cupcake for a shade and a cherry for a switch."""
    CAKE.on(s); s.paint('case', 'plain', C('#8fd8c0'), motif='stripes', motif_size=.05, motif_color='#fff8ec', around=20); s.paint('swirl_', 'glow', C('#ffb8cc'), hot=C('#fff0e8'), cool=C('#f07aa0'), glow=.55); turned(s, [(.20, 0), (.205, .02), (.13, .05), (.05, .075), (.03, .12)], 'gold', n=18); s.tube([(.024 * math.cos(a), .10 + 1.18 * t, .024 * math.sin(a)) for t, a in zip(np.linspace(0, 1, 33), np.linspace(0, TAU * 5, 33))], .022, 'trim', n=6, crease=80); s.tube([(.024 * math.cos(a + 3.1), .10 + 1.18 * t, .024 * math.sin(a + 3.1)) for t, a in zip(np.linspace(0, 1, 33), np.linspace(0, TAU * 5, 33))], .022, 'cloth', n=6, crease=80); j = s.joint('Top', (0, 1.28, 0)); s.move(j, 4.6, None, rz=[0, 2, 0, -2], tall=[1, 1.02, 1, .98]); n = 24
    s.rings([[(math.sin(TAU * k / n) * (r + (.012 if k % 2 else 0)), y, math.cos(TAU * k / n) * (r + (.012 if k % 2 else 0))) for k in range(n)] for y, r in ((1.27, .02), (1.275, .15), (1.44, .215))], 'case', cap1=False, crease=30, bone=j)
    for k, (y, r, t) in enumerate(((1.455, .165, .062), (1.53, .125, .056), (1.595, .082, .048), (1.65, .040, .040))):
        s.ringtube((0, y, 0), r, t, 'swirl_', n=18, k=7, rot=(90, 0, 0), crease=80, bone=j)
    ball(s, (0, 1.55, 0), (.13, .12, .13), 'swirl_', n=12, k=7, bone=j); c = s.joint('Cherry', (0, 1.69, 0), 'Top'); s.move(c, 3.1, .7, rz=[0, 14, -12, 8, 0]); ball(s, (0, 1.703, 0), .044, 'red', n=11, k=7, bone=c); cane(s, [(0, 1.735, 0), (.02, 1.82, .01), (.06, 1.87, .01)], .006, 'stem', 5, 5, bone=c); [s.tube([(math.sin(a) * (r - .012), y - .022, math.cos(a) * (r - .012)), (math.sin(a) * (r + .010), y + .020, math.cos(a) * (r + .010))], .007, m, n=4, bone=j) for a, r, y, m in ((.4, .205, 1.485, 'gold'), (1.7, .20, 1.50, 'accent'), (2.9, .21, 1.48, 'cloth2'), (4.0, .20, 1.50, 'gold'), (5.2, .205, 1.49, 'accent'), (1.0, .165, 1.565, 'cloth2'), (3.4, .16, 1.57, 'gold'), (5.6, .165, 1.565, 'red'))]; lit(s, (0, 1.52, 0), 1.9, alpha=.42, colour='#ffc8c0'); s.fx('sparkle', (0, 1.55, 0), n=3, spread=.28, rise=.2, colour='#fff0c0')


@prop('Hall', solid=.88)
def TeapotStove(s):
    """A stove that's a teapot: a fire in its belly, its lid chattering, singing through its spout."""
    CAKE.on(s); s.paint('pot_', 'glaze', C('#3a8a8a'), trims=((.52, .58, C('#f0b85a')),)); s.paint('fireg', 'glow', C('#ff8a30'), hot=C('#fff0a0'), cool=C('#d83a1a')); [leg(s, (math.sin(a) * .28, .20, math.cos(a) * .28), (math.sin(a) * .40, 0, math.cos(a) * .40), .036, style='claw', mat='iron', foot_mat='gold') for a in np.linspace(0, TAU, 5)[:-1] + .78]; turned(s, [(.26, .14), (.40, .20), (.52, .38), (.55, .56), (.48, .76), (.32, .90), (.27, .93), (.27, .955)], 'pot_', n=24); L = s.joint('Lid', (0, .95, 0)); rattle(s, L, 2.6, 1.2, 7, .02); turned(s, [(.285, .93), (.30, .955), (.24, 1.01), (.12, 1.05), (.05, 1.06), (.04, 1.08), (.065, 1.11), (.05, 1.15), (0, 1.16)], 'pot_', n=20, bone=L); s.belt((0, .957, 0), .292, .292, .024, .010, 'gold', n=20, bone=L)
    layers(s, loop([(-.16, -.14), (.16, -.14), (.17, .06), (0, .17), (-.17, .06)], 3), [(-.024, -.05), (-.024, .020), (.0, .034)], 'gold', (0, .47, .515), (-6, 0, 0), crease=50); layers(s, loop([(-.13, -.11), (.13, -.11), (.135, .05), (0, .135), (-.135, .05)], 3), [(0, 0), (.01, .012)], 'fireg', (0, .47, .545), (-6, 0, 0)); [s.tube([(x, .36, .568), (x, .57, .546)], .009, 'iron', n=5) for x in (-.075, 0, .075)]; cane(s, [(.40, .42, .0), (.66, .52, .0), (.74, .78, 0), (.90, .92, 0)], [(0, .125), (.4, .075), (1, .046)], 'pot_', 10, 10); s.ringtube((.895, .915, 0), .046, .012, 'gold', n=12, k=5, rot=(90, 0, 48), crease=80); cane(s, [(-.42, .76, 0), (-.76, .80, 0), (-.80, .44, 0), (-.48, .34, 0)], [(0, .040), (.5, .034), (1, .038)], 'pot_', 12, 8)
    s.fx('steam', (.93, .95, 0), n=6, spread=.03, rise=.7, size=.20); s.fx('steam', (0, 1.0, .2), n=2, spread=.20, rise=.3); s.fx('sparks', (0, .5, .6), n=4, spread=.10, rise=.4); s.fx('halo', (0, .5, .62), size=1.5, alpha=.40, colour='#ff9a40'); s.fx('notes', (.95, 1.1, 0), n=2, near=3.0)


@prop('Hall', solid=.88)
def CoffeeMachine(s):
    """A brass coffee engine with an eagle on top. Every dial says something different."""
    CAKE.on(s); w = .80; block(s, (0, .04, 0), (w + .10, .08, .56), 'darkx', .014); block(s, (0, .38, -.04), (w, .60, .44), 'copper', .035); block(s, (0, .095, .20), (w - .04, .03, .18), 'iron', .006); [s.tube([(x, .112, .13), (x, .112, .28)], .005, 'silver', n=4) for x in np.linspace(-.34, .34, 13)]; [block(s, (0, y, .185), (w + .01, .028, .02), 'gold', .006) for y in (.14, .56, .66)]; turned(s, [(.20, .68), (.24, .70), (.24, .74), (.225, .78), (.225, 1.02), (.24, 1.05), (.18, 1.14), (.08, 1.19), (.05, 1.22)], 'copper', n=22); [s.belt((0, y, 0), .228, .228, .028, .010, 'gold', n=20) for y in (.82, .99)]
    for k, x in enumerate((-.24, 0, .24)):
        layers(s, oval(.062, .062, 16), [(-.008, -.01), (-.010, .006), (.004, .014)], 'gold', (x, .485, .182), front='china'); j = s.joint('Dial%d' % k, (x, .485, .20)); s.move(j, 2.6 + k * 1.1, None, rz=[-60, 40, -20, 70, 10, -80]); s.tube([(x, .485, .200), (x, .525, .200)], [.006, .002], 'red', n=4, bone=j); ball(s, (x, .485, .200), .009, 'gold', n=6, k=4, bone=j)
    for k, x in enumerate((-.20, .20)):
        s.tube([(x, .33, .17), (x, .33, .25), (x, .26, .255)], [.030, .030, .020], 'gold', n=9); h = s.joint('Lever%d' % k, (x, .34, .235)); s.move(h, 5.0, 1.8, k * 2.4, rx=[0, 32, 34, 30, 0]); s.tube([(x, .34, .235), (x, .40, .40)], [.012, .010], 'silver', n=6, bone=h); ball(s, (x, .405, .415), .024, 'darkx', n=8, k=6, bone=h); turned(s, [(.030, .110), (.034, .116), (.050, .165), (.052, .172), (.045, .172)], ('china', 'pot')[k], (x, 0, .235), n=12); ball(s, (x, .172, .235), (.043, .006, .043), 'darkx', n=10, k=3); s.fx('drips', (x, .255, .255), n=2, spread=.004, rise=.08, size=.022, colour='#6a3a1a'); s.fx('steam', (x, .19, .235), n=2, rise=.22, size=.09)
    [cane(s, [(q * .40, .50, .0), (q * .50, .52, .06), (q * .51, .34, .10), (q * .49, .22, .12)], .012, 'silver', 8, 6) for q in (-1, 1)]; e = s.joint('Eagle', (0, 1.21, 0)); s.move(e, 5.6, None, ry=[0, 18, 0, -18]); s.paint('beak', 'gilt', C('#fff0b0')); ball(s, (0, 1.27, 0), (.055, .075, .060), 'gold', n=11, k=7, bone=e); ball(s, (0, 1.355, .02), .042, 'gold', n=10, k=6, bone=e); s.tube([(0, 1.36, .05), (0, 1.35, .085), (0, 1.33, .088)], [.016, .010, .003], 'beak', n=5, bone=e)
    for k, q in enumerate((-1, 1)):
        g = s.joint('Wing%d' % k, (q * .04, 1.30, -.01), 'Eagle'); s.move(g, 5.6, 1.2, rz=[0, q * 14, q * -4, q * 12, 0]); [blade(s, (q * .035, 1.31 - .012 * m, -.01), (q * (.24 - .03 * m), 1.44 - .07 * m, -.05), .075, 'gold', .12, g, n=3) for m in range(4)]
    s.fx('steam', (0, 1.16, .1), n=4, spread=.12, rise=.6, size=.2); s.fx('sparkle', (0, .8, .22), n=3, spread=.3, rise=.3)


@prop('Hall', solid=.9)
def CakeCabinet(s):
    """A cabinet of cakes going slowly round behind glass; the top one blows itself a kiss of sugar."""
    CAKE.on(s); w, h, d = 1.10, 1.85, .62; s.paint('cabc', 'glaze', C('#e87a6a')); block(s, (0, .18, 0), (w, .36, d), 'cabc', .02); block(s, (0, .37, 0), (w + .06, .04, d + .06), 'gold', .010); [s.tube([(x * (w / 2 - .03), .38, z * (d / 2 - .03)), (x * (w / 2 - .03), h - .20, z * (d / 2 - .03))], .018, 'gold', n=6) for x in (-1, 1) for z in (-1, 1)]; block(s, (0, h - .18, 0), (w + .06, .05, d + .06), 'gold', .010); layers(s, mirror([(0, 0), (.52, 0), (.50, .07), (.24, .12), (.12, .23), (0, .26)]), [(.012, -.03), (0, -.018), (0, .018), (.012, .03)], 'cabc', (0, h - .16, .20)); s.stamp('heart', (0, h - .05, .232), .11, '#fff4e0', relief=.3); [block(s, (0, y, 0), (w - .06, .016, d - .06), 'glass', .003) for y in (.80, 1.22)]; block(s, (0, 1.02, -d / 2 + .03), (w - .06, 1.28, .012), 'silver', .002)
    for k, (y, r, c, ic) in enumerate(((.39, .20, '#8a5230', '#fff0e0'), (.808, .17, '#f0d8a0', '#e8607a'), (1.228, .14, '#e8b070', '#8fd8c0'))):
        s.paint('cb%d' % k, 'velvet', C(c)); s.paint('ci%d' % k, 'velvet', C(ic)); j = s.joint('Turn%d' % k, (0, y, .02)); spin(s, j, 12. + 3 * k, 'ry', (-1) ** k)
        with s.at((0, y, .02), bone=j):
            turned(s, [(r * .5, 0), (r * .5, .02), (r * .16, .035), (r * .16, .05), (r * 1.2, .065), (r * 1.22, .075)], 'china', n=18); s.rings([s.ring((0, q, 0), r, r, 18) for q in (.072, .175)], 'cb%d' % k, crease=50); icing(s, r, .185, 'ci%d' % k, 18, .05, k, thick=.015); [ball(s, (math.sin(a) * r * .74, .202, math.cos(a) * r * .74), .018, ('red', 'gold', 'accent')[k], n=7, k=5) for a in np.linspace(0, TAU, 8)[:-1]]
    [ball(s, (q * .36, .41, .12), (.060, .038, .060), m, n=9, k=5) for q, m in ((-1, 'cloth2'), (1, 'cloth'))]; [turned(s, [(.020, 0), (.022, .008), (.034, .040), (.030, .045)], 'cabc', (q * .38, .806, .1), n=9) for q in (-1, 1)]; [ball(s, (q * .38, .860, .1), (.036, .030, .036), 'trim', n=9, k=5) for q in (-1, 1)]; s.fx('sparkle', (0, 1.1, .33), n=4, spread=.45, rise=.55); s.fx('halo', (0, 1.1, .3), size=1.4, alpha=.24, colour='Glow')


@prop('Hall', solid=.6)
def SpecialsBoard(s):
    """Today's specials, on a board with feet; a mouse underneath rubs them out and thinks again."""
    CAKE.on(s); s.paint('slate', 'plain', C('#2f3a44')); fur(s, 'mouse', '#c8a888', freq=26.)
    for q in (-1, 1):
        with s.at((0, 0, q * .19), (-q * 13, 0, 0)):
            block(s, (0, .52, 0), (.62, .92, .02), 'slate', .004); [block(s, (x * .32, .50, 0), (.045, 1.02, .04), 'woody', .008) for x in (-1, 1)]; [block(s, (0, y, 0), (.62, .05, .036), 'woodx', .008) for y in (.08, .98)]
    with s.at((0, 0, .19), (-13, 0, 0)):
        s.stamp('heart', (-.16, .84, .012), .13, '#ff9ab0', deep=.03, relief=0); s.stamp('star', (.17, .84, .012), .11, '#ffe08a', deep=.03, relief=0); [s.tube([(-.22, y, .014), (-.22 + L, y + .004 * (-1) ** k, .014)], .008, m, n=4) for k, (y, L, m) in enumerate(((.68, .30, 'white'), (.58, .38, 'cloth2'), (.48, .26, 'white'), (.38, .34, 'trim')))]; [ball(s, (.21, y, .014), (.020, .014, .006), 'cloth', n=7, k=4) for y in (.68, .58, .48, .38)]
    block(s, (0, 1.05, 0), (.68, .13, .10), 'woodx', .016); j = s.joint('Mouse', (.12, 1.10, 0)); s.move(j, 5.2, 1.4, tall=[1, 1.12, .92, 1.08, 1], ry=[0, 25, -20, 10, 0]); s.look(j, 3.0, 40, 8); ball(s, (.12, 1.16, 0), (.045, .056, .048), 'mouse', n=10, k=6, bone=j); ball(s, (.12, 1.23, .018), .040, 'mouse', n=10, k=6, bone=j); [ball(s, (.12 + q * .036, 1.268, .008), (.026, .028, .012), 'cloth', n=8, k=4, bone=j) for q in (-1, 1)]; [ball(s, (.12 + q * .015, 1.24, .052), .007, 'ink', n=5, k=3, bone=j) for q in (-1, 1)]; ball(s, (.12, 1.225, .060), .008, 'nose', n=5, k=3, bone=j); s.tube([(.140, 1.16, .022), (.19, 1.2, .07)], [.012, .009], 'mouse', n=5, bone=j); s.tube([(.175, 1.18, .068), (.215, 1.23, .075)], .010, 'white', n=5, bone=j); s.fx('dust', (.2, 1.18, .08), 'Mouse', n=3, spread=.05, rise=.05, size=.02, colour='#ffffff')
