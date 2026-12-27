"""More of what stood in rows of the same: the sky bar's counter and the shelves behind it, stands of wands, walls of sweets, shelves of bread, four-in-a-rows, arches of roses, pen holders, swings' frames, wishing pools (family Hall)."""
import math

import numpy as np

from fine import *
from hall_books import READ
from hall_cafe import CAKE
from hall_games import PLAYS
from hall_inn import INN
from hall_kit import *
from hall_market import BREW, FAIR
from hall_rows import FERN, round_
from hall_tree import TREE
from hall_upper import ARTS, CATS
from props import prop

SKYB = Wear(wood='#6a58c0', dark='#2a2250', cloth='#d84a92', cloth2='#8fe0ff', trim='#ffe0f4', metal='#ffcf70', motif='star', motif_size=.15, motif_color='#ffb0dc', glow='#ffb8f0', accent='#8fd0ff', leaf='#6fc0a0', stone='#c0b8e8', paint='#f4ecff')


def hoop(s, c, rx, ry, w, t, mat, n=14, rot=(0, 0, 0), bone=None):
    """A band round something, whichever way that lies."""
    with s.at(c, rot, bone=bone):
        s.belt((0, 0, 0), rx, ry, w, t, mat, n=n)


def crescent(r, fat=.62, n=11):
    """A moon's outline, its horns to the right, about its own middle."""
    a = np.radians(np.linspace(52, 308, n)); b = np.radians(np.linspace(292, 68, n - 2)); return [(math.cos(t) * r, math.sin(t) * r) for t in a] + [(math.cos(t) * r * .80 + r * (1 - fat) * .92, math.sin(t) * r * .80) for t in b]


# ------------------------------------------------------------------ the sky bar
@prop('Hall', n=5, solid=True)
def BarRun(s, i):
    """2.2 m of the sky bar's counter from the drinkers' side (+z), made to stand end to end, its top at 1.225: 0 the moon in all her moods, 1 a comet, 2 a tank with no front to it, whose water has manners, 3 the heavens in a round window, 4 a cat made of stars, and the cat she was drawn from."""
    SKYB.on(s); block(s, (0, .07, -.02), (2.2, .14, .80), 'darkx', 0); tank = i == 2
    if tank:
        block(s, (0, .635, -.17), (2.2, .99, .46), 'dplanky', 0); block(s, (0, 1.06, .19), (2.2, .14, .26), 'woodx', 0); block(s, (0, .20, .19), (2.2, .12, .26), 'woodx', 0); [block(s, (q * 1.00, .625, .19), (.20, .73, .26), 'woody', 0) for q in (-1, 1)]
    else:
        block(s, (0, .635, -.04), (2.2, .99, .72), 'dplanky', 0); [block(s, (0, y, .335), (2.2, .07, .05), 'woodx', .010) for y in (.19, 1.07)]
    [(turned(s, [(.075, 0), (.08, .05), (.055, .09), (.05, .45), (.06, .80), (.085, .86), (.085, .95)], 'gold' if q > 0 else 'silver', at=(q * 1.03, .14, .36), n=12)) for q in (-1, 1)]
    block(s, (0, 1.175, .03), (2.2, .10, 1.16), 'stone', .018); s.tube([(-1.1, 1.13, .605), (1.1, 1.13, .605)], .026, 'gold', n=8); s.tube([(-1.1, .25, .60), (1.1, .25, .60)], .030, 'gold', n=9)
    [(cane(s, [(x, .25, .60), (x, .14, .53), (x, .10, .37)], .022, 'gold', 5, 6), ball(s, (x, .25, .60), .045, 'gold', n=9, k=6)) for x in (-.62, .62)]
    if i == 0:
        s.paint('moony', 'glow', C('#fff0b8'), hot=C('#ffffff')); block(s, (0, .63, .325), (1.84, .62, .02), 'night', 0); r = .165
        for k in range(5):
            c = np.array([-.74 + .37 * k, .64 + .05 * math.cos(math.pi * (k - 2) / 2.2), .345]); j = s.joint('Moon%d' % k, c); s.move(j, 5.0, None, k, big=[1, 1.07, 1]); O = oval(r, r, 20)
            board(s, O, .024, 'accent', c - [0, 0, .004], bevel=.004, bone=j)
            L = oval(r * .93, r * .93, 20) if k == 2 else ([(math.cos(a) * r * .93, math.sin(a) * r * .93) for a in np.linspace(-math.pi / 2, math.pi / 2, 11)] + [(math.cos(a) * r * (.50 if k in (0, 4) else -.40), math.sin(a) * r * .93) for a in np.linspace(math.pi / 2, -math.pi / 2, 11)[1:-1]])
            L = [(-x, y) for x, y in L[::-1]] if k > 2 else L; board(s, L, .016, 'moony', c + [0, 0, .014], bevel=.003, bone=j)
        eyes(s, (0, .72, .372), .115, .022, '#6a4ac0', 'moony', name='MLid', sleepy=.3); s.tube(bend([(-.05, .655, .370), (0, .635, .374), (.05, .655, .370)], 5), .008, 'ink', n=5, crease=80); s.fx('moons', (0, .64, .46), n=3, spread=.55); lit(s, (0, .69, .45), 1.1, None, .25, '#fff0b8')
    elif i == 1:
        block(s, (0, .63, .325), (1.84, .62, .02), 'night', 0); c = np.array([.48, .72, .37]); j = s.joint('Comet', c); s.move(j, 9.0, None, rz=[0, -72]); board(s, star(.25, .115), .06, 'glow', c, bevel=.016, bone=j); eyes(s, c + [0, .02, .034], .10, .024, '#c8407a', 'glow', name='CLid'); s.tube(bend([c + [-.045, -.045, .034], c + [0, -.07, .036], c + [.045, -.045, .034]], 5), .008, 'ink', n=5, crease=80)
        for k in range(5):
            y0 = .72 + .06 * (k - 2); y1 = .60 + .10 * (k - 2) - .05; x1 = -.86 + .07 * abs(k - 2); s.tube([(c[0] - .10, y0, .345), (.05, y0 + .01, .350), (-.40, (y0 + y1) / 2 + .02, .348), (x1, y1, .345)], [.030, .034, .024, .004], ('cloth', 'cloth2', 'gold', 'cloth2', 'cloth')[k], n=6)
        [board(s, star(q, q * .42), .02, 'gold', (x, y, .342), (0, 0, a), .004) for x, y, q, a in ((-.62, .86, .06, 10), (-.10, .92, .045, 30), (.84, .92, .05, 0), (.80, .42, .06, 20), (.10, .42, .05, 8), (-.80, .74, .035, 40))]; s.fx('stars', c + [-.3, 0, .1], n=3, spread=.3); s.fx('sparkle', (-.3, .64, .42), n=5, spread=.5)
    elif i == 2:
        s.paint('watr', 'gem', C('#2f8ad0'), glow=.45); s.paint('sandy', 'stone', C('#f0d8a8'), crack=8.); s.paint('weed', 'leaf', C('#5ad08a'), color2=C('#b8ffc0')); s.paint('fa', 'velvet', C('#ff8a4a')); s.paint('fb', 'velvet', C('#ffd84a')); s.paint('fc', 'velvet', C('#ff7ac0')); block(s, (0, .625, .068), (1.80, .74, .02), 'watr', 0); boulder(s, (-.55, .27, .19), (.16, .09, .08), 'rock', 2, 9, 6); block(s, (0, .270, .185), (1.80, .03, .22), 'sandy', 0)
        [s.tube([(-.92 + 1.84 * (k + .5) / 14 - .066, .985, .30), (-.92 + 1.84 * (k + .5) / 14 + .066, .985, .30)], .010, 'gold', n=4) for k in range(14)]; [s.tube([(x, .26, .315), (x, .99, .315)], .018, 'gold', n=6) for x in (-.905, .905)]; [s.tube([(-.905, y, .315), (.905, y, .315)], .018, 'gold', n=6) for y in (.262, .988)]
        for k, x in enumerate((-.78, -.70, .40, .72, .80)):
            j = s.joint('Weed%d' % k, (x, .28, .15)); s.move(j, 3.6 + .3 * k, None, rz=[0, 7, 0, -7]); L = (.34, .46, .30, .50, .36)[k]; [blade(s, (x + .02 * d, .275, .15 + .02 * d), (x + .05 * d + .03, .28 + L * (1 - .2 * abs(d)), .17), .05, 'weed', .06 * (d or 1), j, 5) for d in (-1, 0, 1)]
        for k, (x, y, m, L, a) in enumerate(((-.30, .72, 'fa', .24, 90), (.22, .54, 'fb', .19, -90), (.52, .80, 'fc', .17, 90))):
            j = s.joint('Fish%d' % k, (x, y, .19)); s.move(j, 6.0 + k, None, k, x=[0, .16, .02, -.16, 0], y=[0, .03, 0, -.03, 0], rz=[0, 6, 0, -6, 0]); fish_(s, (x, y, .19), L, m, 'trim', j, a); s.tube([(x, y - .02, .19), (x, y - .01, .072)], .006, 'watr', n=4, bone=j)
        c = np.array([.10, .285, .20]); [block(s, c + [x, h / 2, 0], (.07, h, .07), 'stone', .008) for x, h in ((-.08, .16), (.08, .13))]; block(s, c + [0, .06, 0], (.12, .12, .05), 'stone', .006); [s.spike(c + [x, h, 0], c + [x, h + .08, 0], .05, 'cloth', n=6, steps=1) for x, h in ((-.08, .155), (.08, .125))]; s.fx('bubbles', (-.55, .40, .24), n=4, spread=.05, rise=.5, size=.05); s.fx('bubbles', (.42, .32, .24), n=3, spread=.05, rise=.55, size=.04); lit(s, (0, .64, .36), 1.4, None, .22, '#80d0ff')
    elif i == 3:
        c = np.array([0, .63, .335]); turned(s, [(.40, -.02), (.42, 0), (.41, .03), (.36, .035), (.345, .012), (.004, .010)], 'gold', at=c, rot=(90, 0, 0), n=30); turned(s, [(.342, .013), (.004, .015)], 'night', at=c, rot=(90, 0, 0), n=30); e = c + [0, 0, .03]; ball(s, e, (.085, .085, .035), 'glow', n=14, k=7)
        for k, (r, q, m, t, d) in enumerate(((.15, .026, 'copper', 5.0, 1), (.225, .036, 'accent', 9.0, -1), (.300, .030, 'cloth', 14.0, 1))):
            s.ringtube(e - [0, 0, .008], r, .006, 'gold', n=30, k=4); j = s.joint('Planet%d' % k, e); s.move(j, t, None, k, rz=[0, 360 * d]); a = 1.1 + 2.2 * k; p = e + [math.cos(a) * r, math.sin(a) * r, 0]; ball(s, p, q, m, n=10, k=6, bone=j)
            if k == 1:
                s.ringtube(p, q * 1.55, .005, 'silver', n=16, k=4, rot=(64, 20, 0), bone=j); s.tube([p - [q * 1.55, 0, 0], p + [q * 1.55, 0, 0]], .004, 'silver', n=4, bone=j)
        for q in (-1, 1):
            g = np.array([q * .70, .63, .33]); layers(s, [(math.cos(a) * r, math.sin(a) * r) for a, r in ((TAU * k / 32, .185 if k % 4 in (0, 1) else .150) for k in range(32))], [(0, -.02), (0, .02), (.012, .032)], 'gold', g, bone=(w := s.joint('Cog%d' % (q > 0), g))); s.move(w, 6.0, None, rz=[0, 360 * q]); ball(s, g + [0, 0, .035], (.05, .05, .025), 'silver', n=10, k=5, bone=w); [s.tube([g + [math.cos(a) * .045, math.sin(a) * .045, .034], g + [math.cos(a) * .13, math.sin(a) * .13, .034]], .012, 'copper', n=5, bone=w) for a in np.linspace(0, TAU, 6)[:-1]]
        s.fx('sparkle', e + [0, 0, .06], n=3, spread=.3); lit(s, e + [0, 0, .06], .8, None, .3)
    else:
        block(s, (0, .63, .325), (1.84, .62, .02), 'night', 0); P = {k: np.array([x, y, .342]) for k, (x, y) in enumerate(((-.72, .46), (-.60, .74), (-.30, .82), (.06, .80), (.30, .86), (.36, .98), (.46, .88), (.58, .98), (.64, .82), (.56, .68), (.38, .66), (.34, .44), (.18, .42), (.10, .62), (-.34, .60), (-.40, .42), (-.54, .42), (-.86, .60), (-.90, .84)))}
        [s.tube([P[a], P[b]], .006, 'silver', n=4) for a, b in ((0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12), (12, 13), (13, 14), (14, 15), (15, 16), (16, 0), (1, 17), (17, 18))]
        for k, p in P.items():
            j = s.joint('Star%d' % (k % 4), P[k % 4]) if k < 4 else 'Star%d' % (k % 4); k < 4 and s.move(j, 2.6 + .4 * k, None, k, tall=[1, 1, 1]); q = .036 if k in (4, 8, 0, 18) else .024; board(s, star(q, q * .42), .018, 'glow', p + [0, 0, .004], bevel=.003)
        [board(s, star(.030, .013), .014, 'gold', (x, y, .340), bevel=.003) for x, y in ((.47, .80), (.55, .80))]; s.fx('sparkle', (-.1, .66, .42), n=7, spread=.7, life=2.2)
        s.paint('cat', 'velvet', C('#5a5078')); s.paint('wick', 'oak', C('#c89058'), grain='x'); c = np.array([.0, 0, .56]); turned(s, [(.24, .0), (.27, .04), (.28, .09), (.255, .10), (.24, .06), (.02, .05)], 'wick', at=c, n=20); j = s.joint('Cat', c + [0, .06, 0]); breathe(s, j, 4.6, .07)
        with s.at((0, 0, 0), bone=j):
            ball(s, c + [0, .125, 0], (.22, .10, .19), 'cat', n=15, k=8); ball(s, c + [.13, .155, .09], (.095, .080, .080), 'cat', n=12, k=7); [s.tube([c + [.10 + d, .21, .09], c + [.09 + d * 1.3, .275, .09]], [.035, .005], 'cat', n=5) for d in (0, .07)]; cane(s, [c + [-.18, .10, .08], c + [-.10, .09, .19], c + [.06, .10, .20], c + [.14, .11, .165]], [(0, .035), (1, .022)], 'cat', 8, 6)
        s.fx('zzz', c + [.16, .30, .12], n=2)


@prop('Hall', n=4, solid=.95)
def BarWall(s, i):
    """The shelves behind the sky bar, 2.95 wide, 2.75 high, their back at z 0: 0 a moon with a shelf in her, 1 barrels, and the mugs that go with them, 2 a honeycomb, a bottle to a cell, 3 a cabinet of small weathers in jars."""
    SKYB.on(s); W = 2.95; r = np.random.default_rng(i + 3); cs = [s.paint('q%d' % k, 'gem', C(c), glow=.5) or 'q%d' % k for k, c in enumerate(('#ff6aa8', '#6ad0ff', '#ffd050', '#8af0a0', '#b88aff', '#ff9a50'))]; ks = list(BOTTLES)
    block(s, (0, .07, .27), (W, .14, .54), 'darkx', .012); block(s, (0, .48, .26), (W - .06, .70, .48), 'dplanky', .010); block(s, (0, .86, .28), (W, .06, .56), 'stone', .015); block(s, (0, 1.76, .035), (W - .04, 1.80, .07), 'dplanky', .006)
    [(block(s, (-1.05 + .70 * k, .48, .505), (.62, .56, .03), 'woody', .010), ball(s, (-1.05 + .70 * k + (.22 if k % 2 == 0 else -.22), .50, .53), .026, 'gold', n=8, k=5)) for k in range(4)]
    put = lambda x, y, z=.22, q=1.0: bottle(s, (x, y, z), ks[r.integers(len(ks))], .058 * q * r.uniform(.9, 1.1), .30 * q * r.uniform(.85, 1.1), cs[r.integers(6)], n=9)
    if i == 0:
        c = np.array([0, 1.80, .10]); s.paint('moony', 'gilt', C('#ffe9a8')); board(s, crescent(.86, .60, 15), .10, 'moony', c, bevel=.02); ys = (1.42, 1.80, 2.18)
        for k, y in enumerate(ys):
            x0 = -.46 if k == 1 else -.36; x1 = 1.38; block(s, ((x0 + x1) / 2, y - .02, .20), (x1 - x0, .035, .26), 'woodx', .008); [cane(s, [(x, y - .035, .30), (x, y - .10, .20), (x, y - .20, .075)], .014, 'gold', 5, 5) for x in (.25, 1.15)]; [put(x0 + .12 + .19 * m, y - .005) for m in range(int((x1 - x0 - .1) / .19))]
        [put(-1.30 + .19 * m, .89, .30, 1.05) for m in range(14) if m not in (6, 7)]; eyes(s, c + [-.60, .10, .052], .16, .034, '#5a3ab0', 'moony', name='MLid', sleepy=.4); s.tube(bend([c + [-.68, -.14, .052], c + [-.60, -.18, .056], c + [-.52, -.14, .052]], 5), .012, 'darkx', n=5, crease=80); [(board(s, star(q, q * .42), .03, 'glow', (x, y, .085), (0, 0, a), .006)) for x, y, q, a in ((-1.20, 2.40, .12, 10), (-1.28, 1.30, .09, 30), (-.98, 2.52, .07, 0), (.10, 2.52, .10, 14), (1.0, 2.50, .12, -8))]
        turned(s, [(.10, 0), (.11, .02), (.03, .05), (.028, .16), (.13, .22), (.15, .30), (.14, .30), (.02, .21)], 'silver', at=(0, .89, .32), n=16); ball(s, (0, 1.17, .32), (.10, .035, .10), cs[1], n=10, k=5); s.fx('sparkle', (.4, 1.9, .4), n=6, spread=.8); s.fx('bubbles', (0, 1.22, .32), n=3, spread=.05, size=.04)
    elif i == 1:
        s.paint('stave', 'oak', C('#c07a48'), grain='x')
        for g, (x, y) in enumerate(((-.98, 1.30), (0, 1.30), (.98, 1.30), (-.49, 2.08), (.49, 2.08))):
            m = (.30, .34, .36, .34, .30); n = 14; s.rings([[(x + math.cos(TAU * k / n) * q, y + math.sin(TAU * k / n) * q, z) for k in range(n)] for q, z in zip(m, (.08, .17, .27, .37, .46))], 'stave', crease=40); [hoop(s, (x, y, z), q + .004, q + .004, .035, .010, 'iron', n=16, rot=(90, 0, 0)) for q, z in ((.325, .14), (.325, .40))]; turned(s, [(.27, 0), (.27, .010)], ('cloth', 'accent', 'cloth2', 'gold', 'leaf')[g], at=(x, y, .456), rot=(90, 0, 0), n=16)
            s.stamp(('star', 'moon', 'sun', 'swirl', 'heart')[g], (x, y + .05, .467), .22, '#fff4d8', (0, 0, 1), (0, 1, 0)) if hasattr(s, 'stamp') else None; s.tube([(x, y - .16, .45), (x, y - .16, .56), (x, y - .215, .565)], [.022, .022, .018], 'gold', n=7); t = s.joint('Tap%d' % g, (x, y - .16, .53)); s.move(t, 5.0 + .4 * g, .8, g, ry=[0, 28, 0]); s.tube([(x, y - .15, .53), (x, y - .08, .535)], .014, 'gold', n=5, bone=t); s.tube([(x - .045, y - .075, .535), (x + .045, y - .075, .535)], .016, 'red', n=6, bone=t); g % 2 == 0 and s.fx('drips', (x, y - .24, .565), n=1, rise=.22, size=.035)
        for y, xs in ((.955, (-.98, 0, .98)), (1.712, (-.49, .49))):
            [s.slab([(-.40, -.07), (.40, -.07), (.40, .08), (.30, .08), (.20, .044), (0, .022), (-.20, .044), (-.30, .08), (-.40, .08)], .34, 'woodx', c=(x, y, .25)) for x in xs]
        [block(s, (q * .98, 1.86, .25), (.10, .46, .30), 'woody', .010) for q in (-1, 1)]; block(s, (0, 2.68, .25), (W, .07, .50), 'woodx', .015); [block(s, (q * 1.42, 1.78, .25), (.08, 1.78, .40), 'woody', .010) for q in (-1, 1)]
        for k in range(8):
            x = -1.22 + .35 * k
            if abs(x) < .92 and k not in (3, 4):
                continue
            j = s.joint('Mug%d' % k, (x, 2.62, .36)); s.move(j, 3.2 + .2 * (k % 3), None, k, rz=[0, 6, 0, -6]); s.tube([(x + .01, 2.66, .36), (x + .01, 2.60, .36), (x + .022, 2.548, .36)], .008, 'gold', n=4); s.ringtube((x + .005, 2.535, .36), .042, .012, 'paint', n=12, k=5, bone=j); turned(s, [(.055, 0), (.062, .02), (.062, .13), (.052, .13), (.050, .02)], 'paint', at=(x - .045, 2.535, .36), rot=(0, 0, 90), n=11, bone=j)
        [put(x, .89, .36, .9) for x in (-.62, -.44, .40, .60)]
    elif i == 2:
        s.paint('comb', 'gilt', C('#ffc860')); R = .215; H = R * math.sqrt(3) / 2; cells = []
        for a in range(8):
            for b in range(4):
                x, y = -1.13 + a * 1.5 * R, 1.13 + (2 * b + a % 2) * H
                if y < 2.50:
                    cells.append((x, y))
        for g, (x, y) in enumerate(cells):
            hx = lambda q, z: [(x + math.cos(TAU * k / 6) * q, y + math.sin(TAU * k / 6) * q, z) for k in range(6)]; s.rings([hx(R * .985, .06), hx(R * .985, .40), hx(R * .84, .415), hx(R * .84, .09)], 'comb', cap0=False, cap1=False, crease=30); s.mesh(hx(R * .86, .095), [tuple(range(6))], ('cloth', 'accent', 'cloth2')[g % 3], orient=True)
            if g % 7 != 3:
                put(x, y - H * .84, .25, .80)
            else:
                q = s.joint('Bee%d' % g, (x, y, .30)); s.move(q, 3.0 + .3 * (g % 4), None, g, y=[0, .015, 0, -.010], rz=[0, 6, 0, -6]); s.paint('bee', 'velvet', C('#ffc83a')); ball(s, (x, y - .03, .30), (.075, .070, .095), 'bee', n=11, k=7, bone=q); [hoop(s, (x, y - .03, .30 + z), w, w * .94, .020, .006, 'ink', n=12, rot=(90, 0, 0), bone=q) for z, w in ((-.03, .070), (.02, .073))]; ball(s, (x, y - .015, .395), (.050, .048, .045), 'ink', n=9, k=6, bone=q); [ball(s, (x + e * .022, y - .005, .432), .015, 'eyew', n=6, k=4, bone=q) for e in (-1, 1)]; [blade(s, (x + e * .03, y + .03, .30), (x + e * .13, y + .11, .27), .07, 'trim', .04, q, 3) for e in (-1, 1)]; s.tube([(x, y - .05, .24), (x, y - .06, .095)], .008, 'gold', n=4)
        block(s, (0, 2.70, .24), (W, .07, .48), 'woodx', .015); [block(s, (q * 1.42, 1.78, .24), (.08, 1.80, .46), 'woody', .010) for q in (-1, 1)]; [put(-1.2 + .22 * k, .89, .46, .9) for k in (0, 1, 10, 11)]; turned(s, [(.10, 0), (.14, .05), (.155, .12), (.14, .19), (.10, .23), (.11, .25), (.09, .25)], 'comb', at=(0, .89, .47), n=14); s.tube([(.03, 1.13, .47), (.12, 1.32, .50)], .012, 'woodx', n=6); s.fx('bees', (0, 1.8, .55), n=3, spread=.8); s.fx('sparkle', (0, 1.8, .5), n=5, spread=.9)
    else:
        for y in (1.34, 1.94):
            block(s, (0, y - .02, .24), (W - .1, .04, .40), 'woodx', .010)
        [block(s, (x, 1.78, .24), (.07, 1.80, .42), 'woody', .010) for x in (-1.43, -.49, .49, 1.43)]; block(s, (0, 2.70, .25), (W, .07, .50), 'woodx', .015); board(s, mirror([(0, 0), (1.10, 0), (.95, .10), (.50, .12), (.30, .26), (0, .30)]), .08, 'woodx', (0, 2.73, .26), bevel=.012); board(s, star(.10, .045), .04, 'glow', (0, 2.88, .31), bevel=.008); s.paint('jarg', 'glass', C('#d8f0ff'), glow=.12); s.paint('cl', 'plain', C('#f4f6ff'), brush=.1); s.paint('cd', 'plain', C('#8a90c0'), brush=.15); s.paint('zig', 'glow', C('#ffe060'), hot=C('#fffbe0')); n = 0
        for y, xs in ((1.34, (-1.18, -.76, -.24, .24, .76, 1.18)), (1.94, (-1.18, -.76, -.24, .24, .76, 1.18)), (.89, (-1.15, -.70, .70, 1.15))):
            for x in xs:
                k = n % 7; n += 1; z = .25 if y > 1 else .30; c = np.array([x, y, z]); turned(s, [(.15, 0), (.17, .02), (.17, .035), (.13, .045)], 'gold', at=c, n=16); turned(s, [(.06, .34), (.085, .345), (.085, .385), (.03, .41), (.025, .44)], 'gold', at=c, n=14); [s.tube([c + [math.cos(a) * .148, .035, math.sin(a) * .148], c + [math.cos(a) * .165, .19, math.sin(a) * .165], c + [math.cos(a) * .07, .355, math.sin(a) * .07]], .006, 'gold', n=4) for a in (.8, 2.35, 3.95, 5.5)]; j = s.joint('Sky%d' % n, c + [0, .19, 0]); s.move(j, 4.0 + .5 * k, None, n, rz=[0, 4, 0, -4])
                if k in (0, 1, 2):            # a cloud: fair, raining, or cross
                    m = 'cl' if k == 0 else 'cd'; [ball(s, c + p, q, m, n=10, k=6, bone=j) for p, q in (((-.05, .20, 0), .055), ((.05, .20, 0), .058), ((0, .235, 0), .062), ((0, .195, .035), .050))]; s.tube([c + [0, .19, 0], c + [0, .04, 0]], .006, 'silver', n=4, bone=j); k == 1 and s.fx('drips', c + [0, .17, .02], n=2, rise=.12, size=.03, spread=.04); k == 2 and board(s, sized([(-.10, .44), (.16, .44), (.05, .14), (.20, .14), (-.12, -.44), (-.02, -.06), (-.18, -.06)], .16), .012, 'zig', c + [0, .125, .02], bevel=.003, bone=j)
                elif k == 3:                  # the sun
                    ball(s, c + [0, .19, 0], .065, 'glow', n=12, k=7, bone=j); [s.spike(c + [math.cos(a) * .06, .19 + math.sin(a) * .06, 0], c + [math.cos(a) * .12, .19 + math.sin(a) * .12, 0], .018, 'gold', n=4, steps=1, bone=j) for a in np.linspace(0, TAU, 9)[:-1]]; s.tube([c + [0, .14, 0], c + [0, .04, 0]], .006, 'silver', n=4, bone=j); lit(s, c + [0, .19, .1], .5, None, .3)
                elif k == 4:                  # a twister
                    w = s.joint('Twist%d' % n, c + [0, .19, 0]); s.move(w, 1.6, None, ry=[0, 360]); q_ = [(.004, .042)] + [p for q in range(8) for p in ((.030 + .011 * q, .060 + .034 * q), (.020 + .011 * q, .076 + .034 * q))] + [(.004, .335)]; s.rings([s.ring((c[0] + .010 * math.cos(m * 1.3), c[1] + y, c[2] + .010 * math.sin(m * 1.3)), v, v, 10) for m, (v, y) in enumerate(q_)], 'cl', crease=30, bone=w); [ball(s, c + [math.cos(a) * .07, .10 + .05 * a / 2, math.sin(a) * .07], .012, 'cd', n=5, k=4, bone=w) for a in ()]
                elif k == 5:                  # a rainbow
                    [s.tube([c + [math.cos(a) * q, .10 + math.sin(a) * q, 0] for a in np.linspace(0, math.pi, 9)], .010, m, n=5) for q, m in ((.115, 'cloth'), (.097, 'gold'), (.079, 'leaf'), (.061, 'accent'))]; [ball(s, c + [d * .088, .085, 0], (.045, .035, .035), 'cl', n=9, k=5) for d in (-1, 1)]; [s.tube([c + [d * .088, .07, 0], c + [d * .088, .04, 0]], .008, 'silver', n=4) for d in (-1, 1)]
                else:                         # snow
                    ball(s, c + [0, .055, 0], (.12, .035, .12), 'cl', n=12, k=5); s.tube([c + [0, .06, 0], c + [0, .14, 0]], .010, 'darkx', n=5); [s.spike(c + [0, .10 + .05 * q, 0], c + [0, .17 + .05 * q, 0], .05 - .012 * q, 'leaf', n=8, steps=1) for q in range(3)]; s.fx('snow', c + [0, .30, 0], n=4, spread=.07, rise=.20, size=.022)


# ------------------------------------------------------------------ wands
def wand(s, p, d, L, m, tip='glow', bone=None, bent=0.0):
    """A wand held at p, pointing along d."""
    p, d = np.array(p, float), np.array(d, float); d /= np.linalg.norm(d); q = np.cross(d, [0, 0, 1.0]); s.tube([p - d * L * .22, p - d * L * .02], [.021, .026], 'gold', n=7, bone=bone); ball(s, p - d * L * .23, .026, 'gold', n=7, k=5, bone=bone); s.tube([p - d * L * .03, p + d * L * .36 + q * bent, p + d * L * .76], [.020, .015, .008], m, n=6, bone=bone); ball(s, p + d * L * .78, .024, tip, n=8, k=5, bone=bone)


@prop('Hall', n=4, solid=.7)
def WandFan(s, i):
    """Wands for sale, standing as they please, 2 m wide, back to z 0: 0 a peacock with them for a tail, 1 a hedgehog with them for a back, 2 a little tree that grows them, 3 a set of pipes that they whistle in."""
    (BREW, CATS, TREE, FAIR)[i].on(s); s.paint('beak', 'glaze', C('#f0a030')); W = ('woodt', 'darkt', 'b1', 'pale' + 't', 'red', 'gold', 'b2', 'copper', 'b4', 'silver', 'b0'); s.paint('tip0', 'glow', C('#8fe0ff'), hot=C('#ffffff')); s.paint('tip1', 'glow', C('#ffe080'), hot=C('#ffffff')); s.paint('tip2', 'glow', C('#ff9ae0'), hot=C('#ffffff')); T = ('tip0', 'tip1', 'tip2')
    if i != 2:
        block(s, (0, .05, .30), (1.70, .10, .58), 'darkx', .02); block(s, (0, .14, .30), (1.56, .10, .48), 'woodx', .02); [ball(s, (q * .78, .03, z), .05, 'gold', n=8, k=5) for q in (-1, 1) for z in (.08, .52)]
    if i == 0:
        s.paint('pc', 'velvet', C('#2f7ad0')); s.paint('pg', 'leaf', C('#2fa88a'), color2=C('#a8f0b0')); c = np.array([0, .19, .34])
        for g, (n, R, z) in enumerate(((11, .94, .14), (8, .70, .22))):
            for k in range(n):
                a = math.radians(14 + 152 * (k + .5) / n); d = np.array([math.cos(a), math.sin(a), 0]); j = s.joint('Quill%d%d' % (g, k), (0, .40, z)); s.move(j, 5.2, None, k * .35, rz=[0, 1.6, 0, -1.6]); p = np.array([0, .40, z]) + d * .30; q = np.array([0, .40, z]) + d * R; blade(s, np.array([0, .40, z - .012]) + d * .10, q * [1, 1, 0] + [0, 0, z - .012] + d * .04, .20, 'pg', .01, j, 4); wand(s, p + d * .10, d, R - .34, W[(k * 3 + g) % len(W)], T[(k + g) % 3], j)
        ball(s, c + [0, .24, .02], (.17, .22, .20), 'pc', n=14, k=9); [(s.tube([c + [q * .07, .06, .04], c + [q * .07, -.0, .06]], .018, 'gold', n=6), [s.tube([c + [q * .07, .008, .06], c + [q * .07 + math.sin(a) * .07, .004, .06 + math.cos(a) * .08]], [.014, .007], 'gold', n=5) for a in (-.6, 0, .6)]) for q in (-1, 1)]; h = s.joint('PHead', c + [0, .40, .10]); s.look(h, 4.5, 50, 18); s.move(h, 4.2, None, ry=[0, 16, 14, -16, 0], rx=[0, 5, 0, 3]); cane(s, [c + [0, .34, .10], c + [0, .52, .16], c + [0, .70, .13]], [(0, .10), (.6, .06), (1, .065)], 'pc', 7, 10, bone=h)
        with s.at((0, 0, 0), bone=h):
            ball(s, c + [0, .74, .15], (.078, .075, .088), 'pc', n=12, k=7); s.tube([c + [0, .735, .22], c + [0, .72, .30]], [.026, .004], 'beak', n=6); eyes(s, c + [0, .755, .212], .075, .018, '#3a2a1a', 'pc', parent='PHead', name='PLid'); [(s.tube([c + [0, .80, .14], c + [.05 * d, .93 - .02 * abs(d), .10]], .006, 'gold', n=4), ball(s, c + [.05 * d, .935 - .02 * abs(d), .10], .017, T[d % 3], n=7, k=4)) for d in (-1, 0, 1)]
        s.fx('sparkle', (0, 1.0, .30), n=6, spread=.7); lit(s, (0, .9, .4), 1.6, None, .18)
    elif i == 1:
        fur(s, 'hogf', '#8a5a3a', freq=16.); s.paint('muzzle', 'velvet', C('#ffe4c4')); c = np.array([0, .19, .26]); j = s.joint('Hog', c); breathe(s, j, 4.6, .03)
        with s.at((0, 0, 0), bone=j):
            ball(s, c + [0, .28, -.02], (.50, .34, .24), 'hogf', n=18, k=10); r = np.random.default_rng(3)
            for k in range(19):
                a = math.radians(6 + 168 * (k % 10 + .5 * (k >= 10)) / 9.5); b = .30 if k < 10 else .62; d = np.array([math.cos(a) * math.cos(b), math.sin(a) * math.cos(b), math.sin(b)]); p = c + [0, .28, -.02] + d * [.44, .30, .20]; wand(s, p + d * .10, d + [0, .15, 0], .56 + .10 * (k % 3), W[k % len(W)], T[k % 3], j, .01 * (-1) ** k)
        with s.at(c + [0, .20, .20], bone=j):
            ball(s, (0, 0, .02), (.20, .17, .13), 'muzzle', n=14, k=8); s.tube([(0, -.01, .12), (0, .02, .235)], [.075, .032], 'muzzle', n=9); ball(s, (0, .025, .250), .034, 'ink', n=8, k=5); eyes(s, (0, .055, .125), .15, .026, '#3a2212', 'muzzle', name='HLid', parent='Hog'); [ball(s, (q * .17, .12, -.01), (.055, .060, .03), 'hogf', n=9, k=5) for q in (-1, 1)]
        [ball(s, (q * .26, .205, .46), (.075, .040, .085), 'muzzle', n=9, k=5) for q in (-1, 1)]; block(s, (.52, .30, .47), (.30, .16, .02), 'blank', .004, (-14, -8, 0)); s.tube([(.52, .18, .45), (.52, .26, .485)], .012, 'gold', n=5); s.fx('sparkle', (0, .95, .4), n=6, spread=.65); s.fx('what', c + [0, .86, .3], n=1)
    elif i == 2:
        turned(s, [(.40, 0), (.46, .05), (.50, .22), (.54, .26), (.50, .27), (.46, .22)], 'pot', at=(0, 0, .48), n=20, cap1=False); turned(s, [(.004, .238), (.470, .228)][::-1], 'soil', at=(0, 0, .48), n=20, cap0=False); b0 = np.array([0, .18, .48]); cane(s, [b0, b0 + [.04, .30, 0], b0 + [-.03, .56, 0], b0 + [0, .76, 0]], [(0, .13), (.4, .08), (1, .07)], 'woody', 9, 9); [cane(s, [b0 + [0, .03, 0], b0 + [math.cos(a) * .20, .06, math.sin(a) * .16], b0 + [math.cos(a) * .36, .02, math.sin(a) * .28]], [(0, .06), (1, .015)], 'woody', 5, 6) for a in (.4, 2.0, 3.6, 5.2)]
        for k in range(11):
            a = math.radians(4 + 172 * k / 10); d = np.array([math.cos(a), math.sin(a) * .95, .22 * math.sin(k * 2.4)]); p0 = b0 + [0, .48 + .24 * math.sin(a), 0]; p1 = p0 + d * .34 + [0, .03, 0]; j = s.joint('Bough%d' % k, p0); s.move(j, 4.6 + .2 * (k % 4), None, k * .4, rz=[0, 1.8, 0, -1.8]); cane(s, [p0, p0 + d * .18 + [0, -.01, 0], p1], [(0, .040), (1, .024)], 'woody', 5, 6, bone=j); wand(s, p1 + d * .10, d, .42 + .06 * (k % 3), W[(k * 4 + 1) % len(W)], T[k % 3], j); [blade(s, p0 + d * (.16 + .09 * m), p0 + d * (.20 + .09 * m) + np.array([-d[1], d[0], .3]) * .12 * (-1) ** m, .07, 'leaf', .05, j, 3) for m in range(2)]
        bird(s, (.418, .264, .785), .07, 'cloth', belly='trim', name='Wren', face=20, quill='accent', crest='cloth2'); s.fx('leaves', (0, 1.1, .5), n=3, spread=.5, rise=.8); s.fx('sparkle', (0, 1.0, .5), n=5, spread=.6)
    else:
        for k in range(11):
            x = -.70 + .14 * k; h = .46 + .34 * math.sin(math.pi * (k + 1) / 12) + .04 * (k % 2); s.rings([s.ring((x, y, .22), q, q, 10) for y, q in ((.18, .052), (.20, .056), (.19 + h, .056), (.20 + h, .064), (.215 + h, .064), (.215 + h, .048), (.12 + h, .046))], ('silver', 'gold')[k % 2], crease=50); block(s, (x, .32, .285), (.05, .035, .02), 'ink', 0); j = s.joint('Wand%d' % k, (x, .20 + h, .22)); s.move(j, 2.8 + .17 * k, None, k, y=[0, .022, 0, .012, 0], ry=[0, 90, 180, 270, 360]); wand(s, (x, .24 + h, .22), (.04 * (-1) ** k, 1, .02), .56 + .05 * (k % 3), W[k % len(W)], T[k % 3], j)
        s.tube([(-.80, .52, .29), (.80, .52, .29)], .024, 'cloth', n=7); [curl(s, (q * .88, .42, .26), .16, .045, 'gold', way=q) for q in (-1, 1)]; block(s, (0, .30, .40), (1.50, .22, .05), 'woodx', .012); [s.tube([(q * .80, .18, .28), (q * .80, .56, .28)], .030, 'darky', n=7) for q in (-1, 1)]; s.fx('notes', (-.4, 1.2, .3), n=2); s.fx('notes', (.4, 1.2, .3), n=2, life=3.0); s.fx('sparkle', (0, 1.1, .3), n=5, spread=.6)


# ------------------------------------------------------------------ sweets and bread
@prop('Hall', n=3, solid=.9)
def SweetShop(s, i):
    """A wall of sweets behind its counter, 3.1 wide, about 3 high, z -.31 to .46: 0 jars between two candy canes, 1 a tower of gumballs with a slide all round it, 2 a waterfall of chocolate."""
    (FAIR, CAKE, CAKE)[i].on(s); cs = [s.paint('s%d' % k, 'gem', C(c), glow=.45) or 's%d' % k for k, c in enumerate(('#ff5a7a', '#ffb83a', '#8ae05a', '#4ac0f0', '#b06af0', '#ff8ad0'))]; s.paint('cw', 'plain', C('#fffaf4'), brush=.05); s.paint('cr', 'plain', C('#e8344a'), brush=.05); s.paint('choc', 'glaze', C('#6a3420')); r = np.random.default_rng(i)
    block(s, (0, .06, .08), (3.0, .12, .68), 'darkx', .012); block(s, (0, .50, .08), (2.94, .80, .62), 'paint' if i else 'cloth', .02); block(s, (0, .93, .08), (3.1, .07, .76), 'stone', .02); [ball(s, (-1.35 + .30 * k, .885, .43), (.155, .075, .035), 'cw' if k % 2 else 'cr', n=10, k=5) for k in range(10)]
    [(pad(s, oval(.30, .24, 18, power=3.2), .03, 'cw', (x, .48, .385), plump=.02), s.stamp(('heart', 'star', 'heart')[k], (x, .48, .432), .22, ('#ff6a9a', '#ffb83a', '#6ac0f0')[k], (0, 0, 1), (0, 1, 0))) for k, x in enumerate((-.92, 0, .92))]
    def jar(x, y, z, q, h, m, bone=None):
        turned(s, [(q * .9, 0), (q, .02), (q, h * .80), (q * .72, h * .88)], m, at=(x, y, z), n=11, bone=bone); turned(s, [(q * .78, h * .86), (q * .80, h * .97), (q * .3, h * 1.02), (.018, h * 1.06), (.024, h * 1.12)], 'gold', at=(x, y, z), n=10, bone=bone)
    def lolly(x, y, z, L, m, a=0):
        j = s.joint('Lolly%d' % len(s.bones), (x, y, z)); s.move(j, 3.4 + .2 * (len(s.bones) % 4), None, len(s.bones) * .3, rz=[a, a + 5, a, a - 5]); s.tube([(x, y, z), (x, y + L, z)], .010, 'cw', n=5, bone=j); turned(s, [(.004, -.018), (.085, -.018), (.10, 0), (.085, .018), (.004, .018)], m, at=(x, y + L + .08, z), rot=(90, 0, 0), n=14, bone=j); s.stamp('swirl', (x, y + L + .08, z + .019), .16, '#ffffff', (0, 0, 1), (0, 1, 0))
    if i == 0:
        block(s, (0, 1.88, -.27), (2.96, 1.84, .07), 'planky', .008)
        for q in (-1, 1):
            P = [(q * 1.46, .96, -.08), (q * 1.46, 2.60, -.08)] + [(q * (1.46 - .26 + .26 * math.cos(a)), 2.60 + .26 * math.sin(a), -.08) for a in np.linspace(.35, math.pi, 7)] + [(q * .94, 2.44, -.08)]; D = [0]; [D.append(D[-1] + math.dist(a, b)) for a, b in zip(P, P[1:])]; n = 26
            at = lambda u: np.array([np.interp(u * D[-1], D, [p[m] for p in P]) for m in range(3)]); [s.tube([at(k / n), at((k + 1) / n)], .070, 'cr' if k % 2 else 'cw', n=9) for k in range(n)]; ball(s, P[-1], .070, 'cr', n=9, k=6)
        for j, y in enumerate((1.34, 1.82, 2.30)):
            block(s, (0, y, -.12), (2.80, .045, .28), 'woodx', .008); xs = np.linspace(-1.22, 1.22, 9) if j < 2 else np.linspace(-.92, .92, 7); [jar(x, y + .022, -.12, .095, .34, cs[(k * 2 + j) % 6]) for k, x in enumerate(xs)]
        block(s, (0, 2.74, -.24), (1.9, .10, .10), 'woodx', .01); [ball(s, (-.75 + .30 * k, 2.86, -.20), .115, ('cw', 's5', 's3')[k % 3], n=11, k=7) for k in range(6)]; [s.tube([(-.75 + .30 * k, 2.70, -.22), (-.75 + .30 * k, 2.80, -.20)], .02, 'cw', n=5) for k in range(6)]
        jar(-1.20, .965, .10, .16, .42, 's0'); jar(1.22, .965, .10, .16, .38, 's3'); turned(s, [(.12, 0), (.13, .02), (.11, .14), (.12, .15), (.10, .15)], 'gold', at=(-.72, .965, .16), n=12); [lolly(-.72 + .05 * d, 1.08, .16 + .02 * (d % 2), .20 + .05 * (d % 3), cs[(d + 3) % 6], d * -9) for d in (-1, 0, 1)]; turned(s, [(.14, 0), (.15, .02), (.05, .05), (.03, .18), (.02, .32)], 'gold', at=(.55, .965, .14), n=12); b = s.joint('Beam', (.55, 1.285, .14)); s.move(b, 5.0, None, rz=[0, 7, -5, 0]); s.tube([(.27, 1.285, .14), (.83, 1.285, .14)], .012, 'gold', n=6, bone=b); [(s.tube([(.55 + q * .28, 1.285, .14), (.55 + q * .28, 1.13, .14)], .005, 'gold', n=4, bone=b), turned(s, [(.02, 1.10), (.09, 1.125), (.10, 1.14), (.085, 1.135)], 'gold', at=(.55 + q * .28, 0, .14), n=12, bone=b), ball(s, (.55 + q * .28, 1.15, .14), (.05, .035, .05), cs[1 + q], n=8, k=5, bone=b)) for q in (-1, 1)]; s.fx('sparkle', (0, 1.9, .1), n=7, spread=1.1)
    elif i == 1:
        block(s, (0, 1.70, -.27), (2.96, 1.48, .07), 'planky', .008); c = np.array([0, .965, .06]); s.paint('globe', 'glass', C('#e8f6ff'), glow=.1); turned(s, [(.36, 0), (.38, .05), (.30, .12), (.20, .22), (.24, .32), (.34, .36), (.34, .40)], 'cr', at=c, n=22); r2 = np.random.default_rng(9)
        for k in range(64):
            u = (k + .5) / 64; y = 1 - 2 * u; a = k * 2.39996; q = math.sqrt(1 - y * y); ball(s, c + [math.cos(a) * q * .37, .78 + y * .37, math.sin(a) * q * .30], .066, cs[k % 6], n=7, k=5)
        ball(s, c + [0, .78, 0], (.36, .36, .29), 'cw', n=12, k=8); turned(s, [(.20, 1.10), (.24, 1.13), (.22, 1.18), (.10, 1.24), (.03, 1.27), (.045, 1.32), (.02, 1.36)], 'cr', at=c, n=18); P = [(math.cos(a) * (.50 + .006 * k), .98 - .032 * k, .02 + math.sin(a) * (.36)) for k, a in enumerate(np.linspace(0.3, 0.3 - 3.6 * math.pi, 26))]; P = [np.array(p) + c * [1, 0, 1] + [0, .965, 0] for p in P]; [s.tube([p + [0, d, 0] for p in P], .012, 'gold', n=4) for d in (0, .075)]; [s.tube([P[k], P[k] + [0, .075, 0]], .008, 'gold', n=4) for k in range(0, 26, 2)]
        [s.tube([p, c + [(p - c)[0] * .60, (p - c)[1], (p - c)[2] * .60]], .010, 'gold', n=4) for p in P[::4]]; g = s.joint('Gum', c + [0, .5, 0]); s.move(g, 4.0, None, ry=[0, 360], y=[.30, -.30]); ball(s, P[12] + [0, .03, 0], .045, 's0', n=8, k=5)
        for q in (-1, 1):
            [block(s, (q * 1.02, y, -.12), (.86, .045, .28), 'woodx', .008) for y in (1.32, 1.78, 2.24)]; [jar(q * (.72 + .30 * k), y + .022, -.12, .10, .32, cs[(k + int(y * 4) + (q > 0)) % 6]) for y in (1.32, 1.78) for k in range(3)]; [(ball(s, (q * (.70 + .22 * k), 2.33, -.12), (.10, .075, .10), ('s5', 'cw', 's2', 's1')[k], n=10, k=6), s.tube([(q * (.70 + .22 * k), 2.38, -.12), (q * (.70 + .22 * k), 2.44, -.12)], [.05, .008], ('s5', 'cw', 's2', 's1')[k], n=7)) for k in range(4)]; jar(q * 1.20, .965, .12, .15, .36, cs[3 + q]); turned(s, [(.10, 0), (.11, .02), (.10, .13), (.09, .13)], 'gold', at=(q * .78, .965, .16), n=12); [lolly(q * .78 + .045 * d, 1.07, .16, .18 + .05 * (d % 2), cs[(d + 2 + q) % 6], d * -10) for d in (-1, 1)]
        board(s, mirror([(0, 0), (1.46, 0), (1.40, .14), (.80, .20), (.40, .44), (0, .52)]), .09, 'cloth', (0, 2.42, -.24), bevel=.015); s.fx('pops', c + [0, .78, .38], n=3, spread=.3); s.fx('sparkle', c + [0, .9, .3], n=5, spread=.5)
    else:
        block(s, (0, 1.88, -.27), (2.96, 1.84, .07), 'planky', .008); [block(s, (q * 1.44, 1.88, -.14), (.09, 1.84, .32), 'woody', .010) for q in (-1, 1)]; c = np.array([0, .965, -.02]); s.paint('chl', 'glaze', C('#8a4a2c')); block(s, (0, 1.80, -.16), (1.02, 1.62, .18), 'stone', .03)
        steps = ((2.52, .34, .24), (2.08, .44, .32), (1.62, .54, .40))
        for k, (y, w, d) in enumerate(steps):
            block(s, (0, y, -.08 + d / 2 - .06), (w * 2, .10, d), 'stone', .03); ball(s, (0, y + .045, -.06 + d / 2 - .06), (w * .88, .035, d * .46), 'choc', n=16, k=5); j = s.joint('Fall%d' % k, (0, y, .0)); s.move(j, 1.1, None, k, tall=[1, 1.03, 1, .98, 1]); y2 = (steps[k + 1][0] + .06) if k < 2 else 1.02; z0 = -.08 + d - .06
            s.mesh([(x * w * .80, y + .055, z0 - .06) for x in np.linspace(-1, 1, 7)] + [(x * w * .84, y + .035, z0 + .03 + .015 * (m % 2)) for m, x in enumerate(np.linspace(-1, 1, 7))] + [(x * w * .84, (y + y2) / 2, z0 + .05 + .018 * (m % 2)) for m, x in enumerate(np.linspace(-1, 1, 7))] + [(x * w * .80, y2 - .02, z0 + .05 + .015 * (m % 2)) for m, x in enumerate(np.linspace(-1, 1, 7))], [(a + 7 * b, a + 1 + 7 * b, a + 8 + 7 * b, a + 7 + 7 * b) for b in range(3) for a in range(6)], 'chl', orient=False, bone=j, crease=60); [s.fx('splash', (x, y2 + .03, z0 + .07), size=.13, colour='#c08058') for x in (-w * .4, w * .4)]
        block(s, (0, 1.00, .17), (1.24, .09, .52), 'gold', .03); ball(s, (0, 1.035, .17), (.56, .035, .22), 'choc', n=18, k=5)
        for q in (-1, 1):
            [block(s, (q * .97, y, -.12), (.86, .045, .28), 'woodx', .008) for y in (1.36, 1.86, 2.36)]; [jar(q * (.70 + .27 * k), 1.382, -.12, .095, .34, cs[(k + (q > 0) * 3) % 6]) for k in range(3)]
            for k in range(3):                # strawberries that have been in, and some that haven't yet
                p = np.array([q * (.70 + .27 * k), 1.882, -.10]); turned(s, [(.08, 0), (.085, .012), (.02, .02)], 'cw', at=p, n=10); ball(s, p + [0, .085, 0], (.062, .078, .062), 's0', n=10, k=7); k % 2 == 0 and ball(s, p + [0, .065, 0], (.068, .058, .068), 'choc', n=10, k=6); [blade(s, p + [0, .155, 0], p + [math.cos(a) * .06, .170, math.sin(a) * .06], .035, 'leaf', .01, n=3) for a in np.linspace(0, TAU, 6)[:-1]]
            [block(s, (q * (.66 + .16 * k), 2.44, -.12), (.13, .13, .10), ('choc', 'cw', 'chl', 'cloth')[k], .015, (0, 12 * (-1) ** k, 0)) for k in range(4)]; jar(q * 1.22, .965, .10, .14, .36, cs[(4 if q > 0 else 1)]); turned(s, [(.10, 0), (.11, .02), (.10, .13), (.09, .13)], 'gold', at=(q * .86, .965, .22), n=12); [lolly(q * .86 + .045 * d, 1.07, .22, .16 + .05 * (d % 2), cs[(d + 3 + q) % 6], d * -10) for d in (-1, 1)]
        board(s, mirror([(0, 0), (1.46, 0), (1.36, .12), (.70, .16), (.44, .34), (0, .30)]), .09, 'cloth', (0, 2.78, -.24), bevel=.015); s.fx('steam', (0, 2.62, .05), n=3, size=.12, rise=.35); s.fx('hearts', (0, 1.5, .5), n=2)


def bakers_side(s, i):
    """The back of a baker's shelves, which is the front of the kitchen: a rail of what's needed, and today's orders on a slate."""
    s.paint('slate', 'plain', C('#2c3a40'), brush=.2); s.paint('chalk', 'plain', C('#f4f0e4')); s.paint('apr', 'velvet', C(('#e8e0d0', '#e8e0d0', '#ffd0dc')[i]), motif='stripes', motif_size=.07, motif_color=C(('#6a9ac8', '#c86a5a', '#e0607a')[i])); s.paint('mitt', 'velvet', C('#d8503a'))
    with s.at((0, 0, .006), (0, 180, 0)):
        block(s, (0, 2.02, .018), (2.24, .10, .040), 'woodx', .008); board(s, sized(oval(1, 1, 12, power=9), .56, .40), .030, 'woodx', (0, .92, .012)); board(s, sized(oval(1, 1, 12, power=9), .50, .345), .010, 'slate', (0, .92, .030)); s.stamp(('paw', 'paw', 'fish')[i], (-.30, 1.08, .037), .16, '#f4f0e4', only='slate'); [s.tube([(-.12, y, .037), (.36 - .10 * (k % 2), y + .006, .037)], .0065, 'chalk', n=3) for k, y in enumerate((1.12, 1.02, .86, .76))]; block(s, (0, .515, .055), (.86, .030, .07), 'woodx', .006); [s.tube([(x, .540, .06), (x + .07, .540, .068)], .010, 'chalk', n=4) for x in (-.24, .10)]
        for m, x in enumerate((-.92, -.52, -.10, .34, .82)):
            s.tube([(x, 2.02, .03), (x, 2.045, .105)], .013, 'gold', n=5); j = s.joint('Hung%d' % m, (x, 2.03, .08)); s.move(j, 3.4 + .33 * m, None, m, rz=[0, 4, 0, -4]); s.move(j, 1.6, 1.0, .1 * m, near=1.9, rz=[0, 12, -9, 5, 0]); k = (m + 2 * i) % 5
            if k in (0, 3):                      # an apron, by its loop
                s.sheet(lambda u, v, x=x: np.array([x + (u - .5) * (.20 + .26 * min(1, max(0, v - .22) * 4)), 1.985 - .86 * v, .060 + .022 * math.sin(u * 9 + 2) * v]), 6, 5, .010, 'apr', crease=70, bone=j); s.tube([(x - .09, 1.985, .060), (x, 2.050, .080), (x + .09, 1.985, .060)], .007, 'white', n=3, bone=j)
            elif k == 1:                         # a rolling pin
                s.tube([(x, 2.045, .085), (x, 1.95, .070)], .006, 'rope', n=3, bone=j); turned(s, [(.016, 0), (.020, .05), (.016, .085), (.046, .10), (.050, .30), (.046, .50), (.016, .515), (.020, .55), (.014, .60)], 'woodt', (x, 1.36, .070), n=9, bone=j)
            elif k == 2:                         # a pan, its bottom to you
                s.tube([(x, 2.045, .085), (x, 1.66, .055)], .012, 'iron', n=4, bone=j); layers(s, sized(oval(1, 1, 14), .175), [(.012, -.006), (0, .014), (.012, .050)], 'copper', (x, 1.50, .036), bone=j)
            else:                                # a whisk
                s.tube([(x, 2.045, .085), (x, 1.80, .070)], .014, 'woodt', n=5, bone=j); [s.tube([(x, 1.80, .070), (x + math.cos(a) * .070, 1.64, .070 + math.sin(a) * .045), (x, 1.50, .070), (x - math.cos(a) * .070, 1.64, .070 - math.sin(a) * .045), (x, 1.80, .070)], .005, 'steel', n=3, bone=j) for a in (0, 1.05, 2.1)]


@prop('Hall', n=3, solid=.9)
def BakeShelf(s, i):
    """Shelves of the day's baking, 2.7 wide, 2.75 high, back to z 0: 0 loaves, in baskets, and the mouse who's responsible, 1 a tree hung with pretzels, 2 pies, cooling, with their steam."""
    (INN, CAKE, CATS)[i].on(s); s.paint('crust', 'glaze', C('#b86a2c')); s.paint('bun', 'glaze', C('#e0a050')); s.paint('dough', 'plain', C('#f4d8a0'), brush=.15); s.paint('wick', 'oak', C('#c89058'), grain='x'); r = np.random.default_rng(i + 2)
    def loaf(p, L, q, m='crust', yaw=0, cuts=3):
        with s.at(p, (0, yaw, 0)):
            s.tube([(-L / 2, q * .62, 0), (-L * .36, q * .80, 0), (0, q * .88, 0), (L * .36, q * .80, 0), (L / 2, q * .62, 0)], [q * .35, q * .86, q, q * .86, q * .35], m, n=9, flat=(1, .85)); [s.tube([(-L * .28 + L * .56 * k / max(1, cuts - 1) - q * .25, q * 1.62, -q * .34), (-L * .28 + L * .56 * k / max(1, cuts - 1) + q * .25, q * 1.62, q * .34)], q * .16, 'dough', n=5) for k in range(cuts)]
    def bun(p, q, m='bun'):
        ball(s, np.array(p) + [0, q * .60, 0], (q, q * .72, q), m, n=11, k=6); [ball(s, np.array(p) + [math.cos(a) * q * .4, q * 1.20, math.sin(a) * q * .4], (.012, .008, .012), 'cw', n=5, k=3) for a in (.4, 2.4, 4.4)]
    def pretzel(p, q, bone=None, m='crust'):
        P = [(-.50, -.72), (-.10, -.20), (.42, .30), (.78, .50), (.98, .20), (.80, -.35), (.30, -.66), (0, -.70), (-.30, -.66), (-.80, -.35), (-.98, .20), (-.78, .50), (-.42, .30), (.10, -.20), (.50, -.72)]; cane(s, [np.array(p) + [x * q, y * q, .012 * math.sin(k * 1.6)] for k, (x, y) in enumerate(P)], [(0, q * .13), (.5, q * .20), (1, q * .13)], m, 26, 6, bone=bone); [ball(s, np.array(p) + [x * q, y * q, q * .13], (.011, .011, .012), 'cw', n=5, k=4, bone=bone) for x, y in ((.98, .20), (-.98, .20), (.30, -.66), (-.30, -.66), (.78, .50), (-.78, .50))]
    s.paint('cw', 'plain', C('#fffaf0'), brush=.05)
    if i != 1:
        [block(s, (q * 1.27, 1.34, .28), (.09, 2.68, .54), 'woody', .015) for q in (-1, 1)]; block(s, (0, 1.36, .035), (2.50, 2.64, .06), 'dplanky', .006); block(s, (0, .06, .28), (2.72, .12, .60), 'darkx', .015); block(s, (0, 2.71, .29), (2.74, .10, .64), 'woodx', .02); bakers_side(s, i)
    if i == 0:
        for j, y in enumerate((.36, .94, 1.52, 2.10)):
            block(s, (0, y, .29), (2.48, .05, .50), 'woodx', .010, (7, 0, 0)); [block(s, (0, y - .008 + d, .54), (2.48, .025, .025), 'wick', .004) for d in (.05, .10)]; [s.tube([(x, y - .04, .54), (x, y + .10, .54)], .014, 'wick', n=5) for x in (-1.2, -.6, 0, .6, 1.2)]
            for k in range((5, 6, 5, 7)[j]):
                n = (5, 6, 5, 7)[j]; x = -1.10 + 2.20 * (k + .5) / n
                if j == 0:
                    loaf((x, y + .02, .28), .34, .10, 'crust', 90 + r.uniform(-8, 8), 3)
                elif j == 1:
                    ball(s, (x, y + .13, .30), (.15, .115, .15), 'crust', n=13, k=8); [s.tube([(x - .09, y + .235 + d * .0, .30 + d * .07), (x + .09, y + .235, .30 + d * .07)], .014, 'dough', n=5) for d in (-1, 0, 1)]
                elif j == 2:
                    turned(s, [(.14, 0), (.17, .10), (.18, .11), (.16, .11)], 'wick', at=(x, y + .02, .28), n=14); [bun((x + math.cos(a) * .08, y + .085, .28 + math.sin(a) * .08), .062, 'bun') for a in (.5, 2.6, 4.7)]
                else:
                    [s.tube([(x + d * .06, y + .02, .22), (x + d * .10, y + .30, .20), (x + d * .13, y + .52 - .05 * abs(d), .16)], [.036, .042, .018], 'crust', n=8) for d in (-1, 0, 1)]; turned(s, [(.10, 0), (.12, .20), (.13, .21), (.11, .21)], 'wick', at=(x, y + .02, .23), n=12)
        s.paint('mouse', 'velvet', C('#b0a0a8')); s.paint('muzzle', 'velvet', C('#ffe0e0')); p = np.array([.86, 2.76, .34]); m = s.joint('Mouse', p); s.move(m, 3.6, 1.0, tall=[1, 1.08, .96, 1])
        with s.at((0, 0, 0), bone=m):
            ball(s, p + [0, .085, 0], (.075, .095, .080), 'mouse', n=11, k=7); cane(s, [p + [-.05, .03, -.05], p + [-.18, .012, -.02], p + [-.26, .02, .06]], [(0, .014), (1, .005)], 'muzzle', 6, 5); ball(s, p + [0, .075, .090], (.045, .040, .035), 'crust', n=8, k=5); [s.tube([p + [q * .06, .11, .03], p + [q * .035, .085, .085]], .016, 'mouse', n=5) for q in (-1, 1)]
        head(s, p + [0, .145, .01], .075, 'mouse', ears='round', iris='#2a1a1a', name='MHead', parent='Mouse', ear=1.5, turn=(50, 18)); s.fx('crumbs', p + [0, .08, .12], n=4); turned(s, [(.05, 0), (.055, .02), (.05, .16), (.03, .17)], 'cloth', at=(-.80, 2.76, .32), n=12); bun((-.52, 2.76, .32), .12); bun((-.28, 2.76, .36), .10, 'crust'); s.fx('steam', (0, 1.1, .5), n=3, size=.14, spread=.6, rise=.4)
    elif i == 1:
        block(s, (0, .05, .30), (2.6, .10, .60), 'darkx', .02); block(s, (0, .34, .29), (2.5, .48, .52), 'planky', .02); block(s, (0, .60, .30), (2.66, .06, .62), 'stone', .015); t = np.array([0, .62, .26]); cane(s, [t, t + [.05, .6, 0], t + [-.05, 1.2, 0], t + [0, 1.95, 0]], [(0, .12), (.3, .08), (1, .05)], 'woody', 12, 9); turned(s, [(.24, 0), (.28, .03), (.30, .15), (.33, .17), (.29, .18)], 'pot', at=t - [0, .005, 0], n=16); turned(s, [(.004, .165), (.29, .155)][::-1], 'soil', at=t, n=16, cap0=False)
        for k, (y, q, L) in enumerate(((.62, -1, 1.02), (.70, 1, 1.06), (1.14, -1, .92), (1.22, 1, .94), (1.62, -1, .66), (1.68, 1, .66))):
            a = t + [0, y, 0]; b = t + [q * L, y + .16, .02]; cane(s, [a, (a + b) / 2 + [0, .10, 0], b, b + [q * .06, .08, 0]], [(0, .055), (.8, .030), (1, .012)], 'woody', 8, 7); n = 3 if L > .8 else 2
            for m in range(n):
                u = (m + 1.0) / (n + .2); p = a + (b - a) * u + [0, .16 * u * (1 - u) * 1.6 + .0, 0]; j = s.joint('Pretzel%d%d' % (k, m), p); s.move(j, 3.6 + .2 * ((k + m) % 4), None, k + m * .5, rz=[0, 7, 0, -7]); [s.tube([p + [0, .015, 0], p + [g * .02, -.05, .030], p + [g * .0975, -.108, .02]], .007, 'cloth', n=4, bone=j) for g in (-1, 1)]; pretzel(p + [0, -.17, .02], .125, j, 'crust' if (k + m) % 3 else 'bun')
        [blade(s, t + [0, 1.93, 0], t + [math.cos(a) * .22, 2.0 + .06 * math.sin(a * 3), math.sin(a) * .16], .11, 'leaf', .06, n=4) for a in np.linspace(0, TAU, 9)[:-1]]
        for q in (-1, 1):
            turned(s, [(.22, 0), (.27, .12), (.29, .14), (.25, .14)], 'wick', at=(q * .86, .63, .30), n=16); [bun((q * .86 + math.cos(a) * .13, .73, .30 + math.sin(a) * .11), .085, ('bun', 'crust')[k % 2]) for k, a in enumerate(np.linspace(0, TAU, 6)[:-1])]; bun((q * .86, .80, .30), .09)
        s.fx('sparkle', t + [0, 1.2, .3], n=6, spread=.8); s.fx('leaves', t + [0, 2.0, .2], n=2, spread=.4, rise=1.2)
    else:
        for j, y in enumerate((.42, 1.02, 1.62, 2.18)):
            block(s, (0, y, .29), (2.48, .05, .52), 'woodx', .010)
            for k in range(4):
                x = -.93 + .62 * k; p = np.array([x, y + .025, .30]); g = (k + j) % 4
                if g == 0:                    # a pie with its lattice
                    turned(s, [(.18, 0), (.23, .09), (.25, .10), (.23, .10)], 'pot', at=p, n=18); ball(s, p + [0, .085, 0], (.225, .055, .225), 'cloth2', n=16, k=5); [s.tube([p + [d * .10, .115, -.18], p + [d * .10, .142, 0], p + [d * .10, .115, .18]], .016, 'bun', n=5) for d in (-1, 0, 1)]; [s.tube([p + [-.18, .120, d * .10], p + [0, .150, d * .10], p + [.18, .120, d * .10]], .016, 'crust', n=5) for d in (-1, 0, 1)]; s.ringtube(p + [0, .095, 0], .235, .026, 'bun', n=20, k=5, rot=(90, 0, 0)); s.fx('steam', p + [0, .20, 0], n=2, size=.08, rise=.24)
                elif g == 1:                  # a bundt, iced, a cherry on it
                    turned(s, [(.10, 0), (.12, .02), (.11, .03)], 'gold', at=p, n=14); s.ringtube(p + [0, .10, 0], .125, .085, 'crust', n=18, k=8, rot=(90, 0, 0)); s.ringtube(p + [0, .135, 0], .125, .070, 'cw', n=18, k=7, rot=(90, 0, 0)); [ball(s, p + [math.cos(a) * .125, .205, math.sin(a) * .125], .026, 'red', n=7, k=5) for a in np.linspace(0, TAU, 6)[:-1]]; s.tube([p + [0, .02, 0], p + [0, .10, 0]], .03, 'gold', n=6)
                elif g == 2:                  # a fish pie: the fish is looking out
                    turned(s, [(.18, 0), (.23, .09), (.25, .10), (.23, .10)], 'accent', at=p, n=18); ball(s, p + [0, .085, 0], (.23, .065, .23), 'bun', n=16, k=6); ball(s, p + [0, .165, .04], (.060, .075, .055), 'cloth', n=10, k=7); [(ball(s, p + [q * .045, .20, .075], .022, 'eyew', n=7, k=5), ball(s, p + [q * .048, .202, .093], .011, 'ink', n=6, k=4)) for q in (-1, 1)]; [ball(s, p + [math.cos(a) * .15, .125, math.sin(a) * .15], (.02, .012, .02), 'leaf', n=5, k=3) for a in (1, 2.4, 4, 5.4)]
                else:                         # a stack of buns under a cloth
                    turned(s, [(.20, 0), (.22, .02), (.20, .03)], 'pot', at=p, n=16); [bun(p + [math.cos(a) * .10, .022, math.sin(a) * .10], .092, ('crust', 'bun')[m % 2]) for m, a in enumerate(np.linspace(.3, .3 + TAU, 6)[:-1])]; bun(p + [0, .115, 0], .095, 'bun')
        s.paint('cat', 'velvet', C('#e8a058')); s.paint('muzzle', 'velvet', C('#fff0e0')); p = np.array([-.70, 2.76, .30]); m = s.joint('Cat', p); breathe(s, m, 4.4, .05)
        with s.at((0, 0, 0), bone=m):
            ball(s, p + [-.05, .10, 0], (.24, .115, .15), 'cat', n=14, k=8); [s.tube([p + [.10, .04, q * .06], p + [.24, .02, q * .06 + .06]], [.045, .035], 'cat', n=7) for q in (-1, 1)]
        cane(s, [p + [-.24, .08, .02], p + [-.40, .06, .16], p + [-.44, -.10, .30], p + [-.42, -.30, .31]], [(0, .040), (1, .022)], 'cat', 9, 7, bone=(tl := s.joint('Tail', p + [-.36, .08, .12], 'Cat'))); s.move(tl, 3.0, None, rz=[0, 8, 0, -8]); head(s, p + [.16, .13, .05], .115, 'cat', ears='point', iris='#4aa040', name='CHead', parent='Cat', face=20, turn=(50, 22)); s.fx('paws', (0, 2.78, .4), n=3, spread=.6)


# ------------------------------------------------------------------ four in a row
@prop('Hall', n=3, solid=.8)
def FourFrame(s, i):
    """The frame of a game of four in a row, on its table: seven columns .24 apart, six rows, the lowest at y 1.02, the middle one at x 0; a hole for every counter, both ways through. 0 two lions hold it, 1 a pair of snakes, 2 it's a castle's gate."""
    (HAIL_, BREW, PLAYS)[i].on(s); D = .24; s.paint('plate', 'glaze', C(('#3a58d0', '#3a9a5a', '#c8403a')[i])); r = .098; oct_ = [(math.cos(TAU * (k + .5) / 8) * r / math.cos(math.pi / 8) * .96, math.sin(TAU * (k + .5) / 8) * r / math.cos(math.pi / 8) * .96) for k in range(8)]; h = D / 2; t = math.tan(math.pi / 8) * h; sq = [(h, t), (t, h), (-t, h), (-h, t), (-h, -t), (-t, -h), (t, -h), (h, -t)]
    V, F = [], []
    for a in range(7):
        for b in range(6):
            x, y = (a - 3) * D, 1.02 + b * D; n = len(V)
            for z in (.055, -.055):
                V += [(x + p, y + q, z) for p, q in sq] + [(x + p, y + q, z) for p, q in oct_] + [(x + p * h, y + q * h, z) for p, q in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
            for k in range(8):
                k1 = (k + 1) % 8; F += [(n + 8 + k, n + 8 + k1, n + k1, n + k), (n + 28 + k1, n + 28 + k, n + 20 + k, n + 20 + k1), (n + 8 + k1, n + 8 + k, n + 28 + k, n + 28 + k1)]
            for k, c in ((0, 0), (2, 1), (4, 2), (6, 3)):
                F += [(n + k, n + k + 1, n + 16 + c), (n + 20 + k + 1, n + 20 + k, n + 36 + c)]
    s.mesh(V, [f[::-1] for f in F], 'plate', orient=False, crease=30); w, y0, y1 = 3.5 * D, .90, 2.34
    [block(s, (q * (w + .025), (y0 + y1) / 2, 0), (.05, y1 - y0 + .02, .13), 'gold', .008) for q in (-1, 1)]; block(s, (0, y0 - .02, 0), (2 * w + .12, .04, .13), 'gold', .008); [s.tube([(-w, y1 + .012, z), (w, y1 + .012, z)], .014, 'gold', n=6) for z in (-.055, .055)]; [s.tube([((k - 3.5) * D, y1 + .012, -.055), ((k - 3.5) * D, y1 + .012, .055)], .012, 'gold', n=5) for k in range(8)]
    O = oval(1.18, .52, 26, power=3.0); layers(s, O, [(.03, 0), (0, .02), (0, .055), (.02, .07)], 'woodx', (0, .80, 0), (-90, 0, 0))
    if i == 0:
        turned(s, [(.44, 0), (.46, .04), (.30, .10), (.12, .20), (.10, .50), (.16, .72), (.30, .80), (.34, .81)], 'darky', n=18); s.paint('lion', 'velvet', C('#f0b850')); s.paint('mane', 'velvet', C('#c8703a')); s.paint('muzzle', 'velvet', C('#fff0d0'))
        for q in (-1, 1):
            p = np.array([q * (w + .20), .868, 0]); j = s.joint('Lion%d' % (q > 0), p); breathe(s, j, 4.6 + .4 * q, .03)
            with s.at((0, 0, 0), bone=j):
                ball(s, p + [0, .26, 0], (.13, .24, .16), 'lion', n=12, k=8); [ball(s, p + [q * .02, .045, z], (.10, .055, .075), 'lion', n=9, k=5) for z in (-.10, .10)]; [s.tube([p + [-q * .02, .40, z * .7], p + [-q * .12, .56, z], p + [-q * .15, .74, z]], [.045, .040, .045], 'lion', n=7) for z in (-.09, .09)]; ball(s, p + [q * .01, .60, 0], (.18, .20, .20), 'mane', n=13, k=8)
            head(s, p + [q * .05, .52, 0], .125, 'lion', ears='round', iris='#5a3a1a', name='LHead%d' % (q > 0), parent='Lion%d' % (q > 0), face=q * 32, turn=(40, 16)); cane(s, [p + [q * .10, .06, -.08], p + [q * .20, .10, -.20], p + [q * .16, .30, -.26]], [(0, .022), (1, .014)], 'lion', 7, 6); ball(s, p + [q * .16, .33, -.26], (.04, .055, .04), 'mane', n=8, k=5)
        board(s, [(-.22, 0), (.22, 0), (.26, .18), (.13, .09), (0, .22), (-.13, .09), (-.26, .18)], .05, 'gold', (0, 2.36, 0), bevel=.010); [ball(s, (x, y, 0), .030, 'gem', n=8, k=5) for x, y in ((-.26, 2.55), (0, 2.59), (.26, 2.55))]; s.fx('crowns', (0, 2.66, 0), n=1)
    elif i == 1:
        [cane(s, [(math.cos(a) * .10, .82, math.sin(a) * .10), (math.cos(a + .8) * .09, .45, math.sin(a + .8) * .09), (math.cos(a + 1.6) * .34, .16, math.sin(a + 1.6) * .34), (math.cos(a + 1.9) * .46, .035, math.sin(a + 1.9) * .46)], [(0, .055), (1, .035)], 'darkx', 9, 7) for a in np.linspace(0, TAU, 6)[:-1]]; s.paint('sa', 'glaze', C('#8ad04a')); s.paint('sb', 'glaze', C('#e85aa0')); s.paint('sc', 'glaze', C('#fff0a0'))
        for q, m in ((-1, 'sa'), (1, 'sb')):
            x = q * (w + .055); P = [(x + math.cos(a) * .105, .90 + 1.42 * u, math.sin(a) * .125) for u, a in ((u, u * 5.2 * math.pi * q + (0 if q > 0 else math.pi)) for u in np.linspace(0, 1, 40))]; cane(s, [(q * (w + .30), .888, .30), (q * (w + .32), .888, .02), (q * (w + .22), .892, -.16), P[0]], [(0, .010), (1, .036)], m, 9, 7); s.tube(P, .038, m, n=7); j = s.joint('Snake%d' % (q > 0), P[-1]); s.move(j, 5.0, None, q, rz=[0, 6, 0, -6], ry=[0, 14, 0, -14]); e = np.array(P[-1]); f = np.array([x - q * .10, 2.52, .05]); cane(s, [e - [0, .02, 0], e + [q * .06, .10, .02], f], [(0, .038), (1, .042)], m, 7, 8, bone=j)
            with s.at(f, (0, -q * 30, 0), bone=j):
                ball(s, (0, .02, .04), (.070, .050, .090), m, n=12, k=7); eyes(s, (0, .050, .095), .075, .019, '#3a2a10', m, parent='Snake%d' % (q > 0), name='SLid%d' % (q > 0)); s.tube([(0, .005, .125), (0, .0, .185)], .006, 'red', n=4); [s.tube([(0, .0, .183), (d * .014, .004, .212)], [.005, .002], 'red', n=4) for d in (-1, 1)]
            [ball(s, np.array(P[k]) + (np.array(P[k]) - [x, P[k][1], 0]) * .30, .016, 'sc', n=6, k=4) for k in range(3, 38, 3)]
        s.fx('sparkle', (0, 1.6, .2), n=4, spread=.8)
    else:
        block(s, (0, .40, 0), (1.10, .80, .46), 'stone', .03); block(s, (0, .05, 0), (1.30, .10, .62), 'rock', .02); [board(s, [(math.cos(a) * .17, .38 + math.sin(a) * .17) for a in np.linspace(0, math.pi, 9)] + [(-.17, .10), (.17, .10)], .03, 'dplanky', (0, 0, z * .235), bevel=.004) for z in (-1, 1)]
        for q in (-1, 1):
            x = q * (w + .19); turned(s, [(.17, 0), (.18, .04), (.145, .10), (.140, 1.44), (.175, 1.52), (.175, 1.60)], 'stone', at=(x, .868, 0), n=16); [block(s, (x + math.cos(a) * .145, 2.51, math.sin(a) * .145), (.055, .09, .055), 'stone', .006, (0, -math.degrees(a), 0)) for a in np.linspace(0, TAU, 9)[:-1]]; [(block(s, (x + q * 0, y, z * .142), (.05, .11, .02), 'glow', .004)) for y in (1.35, 1.85) for z in (-1, 1)]; s.tube([(x, 2.44, 0), (x, 2.98, 0)], .012, 'gold', n=5); f = s.joint('Flag%d' % (q > 0), (x, 2.9, 0)); s.move(f, 2.2, None, q, ry=[0, 16, 0, -16]); m = ('cloth', 'cloth2')[q > 0]; s.mesh([(x, 2.96, 0), (x + .13, 2.94, .02), (x + .27, 2.87, -.01), (x + .13, 2.80, .02), (x, 2.76, 0)], [(0, 4, 3, 1), (1, 3, 2), (1, 3, 4, 0), (2, 3, 1)], m, orient=False, bone=f); ball(s, (x, 2.99, 0), .025, 'gold', n=7, k=5)
        s.fx('birds', (0, 2.9, 0), n=2, spread=.7, size=.09)


HAIL_ = Wear(wood='#8a5a3a', dark='#3a2a4a', cloth='#4a5ad0', cloth2='#f0c04a', trim='#fff0c0', metal='#ffcf5a', motif='crown', motif_size=.17, motif_color='#a8b8ff', glow='#ffe6a0', accent='#d8405a', leaf='#5aa85a', stone='#c8c4dc')


# ------------------------------------------------------------------ out of doors
def arch(w, h, n=17, k=1.0):
    """The middle line of an arch over a path, from its left foot to its right."""
    S = h - w / 2 * k; return [(-w / 2, 0), (-w / 2, S * .5)] + [(-math.cos(a) * w / 2, S + math.sin(a) * w / 2 * k) for a in np.linspace(0, math.pi, n)] + [(w / 2, S * .5), (w / 2, 0)]


def along(P, u):
    D = [0]; [D.append(D[-1] + math.dist(a, b)) for a, b in zip(P, P[1:])]; return np.array([np.interp(u * D[-1], D, [p[m] for p in P]) for m in range(len(P[0]))])


@prop('Hall', n=4, solid=True)
def RoseGate(s, i):
    """An arch over a garden path, 3.4 wide, about 3.8 high, clear in the middle: 0 roses, and two swans who meet over them, 1 wisteria, hanging, 2 sunflowers that lean in to see who it is, 3 a moon gate, for flowers that only open at night."""
    (ARTS, SKYB, FERN, SKYB)[i].on(s); s.paint('beak', 'glaze', C('#ff9a3a')); r = np.random.default_rng(i + 5); s.paint('wh', 'glaze', C('#fbf6f4')); s.paint('twig', 'oak', C('#7a5a3a'), grain='x')
    if i == 0:
        P = arch(3.1, 3.3); s.paint('ra', 'leaf', C('#ff6a92'), color2=C('#ffd0dc'), veins=False); s.paint('rb', 'leaf', C('#fff4ee'), color2=C('#ffffff'), veins=False); s.paint('rc', 'leaf', C('#ffb0c8'), color2=C('#fff0f4'), veins=False)
        [s.tube([(x, y, z) for x, y in P], .060, 'wh', n=7) for z in (-.42, .42)]; [s.tube([(*along(P, u), -.42), (*along(P, u), .42)], .028, 'wh', n=5) for u in np.linspace(.05, .95, 15)]; [turned(s, [(.13, 0), (.14, .05), (.08, .09), (.06, .16)], 'stone', at=(q * 1.55, 0, z), n=12) for q in (-1, 1) for z in (-.42, .42)]
        for k in range(26):
            u = (k + .5) / 26; x, y = along(P, u); c = np.array([x, y, .42 * (-1) ** k]); o = np.array([x, max(0, y - 1.7), 0]); o /= np.linalg.norm(o) + 1e-9; ball(s, c + o * .02, (.20, .16, .16), 'leafy', n=9, k=6)
            if k % 2 == 0 or k % 5 == 0:
                flower(s, c + o * .12 + [0, 0, .08 * np.sign(c[2])], .13, 7, ('ra', 'rb', 'rc')[k % 3], 'gold', face=(o[0], o[1] + .2, np.sign(c[2]) * .9), cup=.34, layers_=2)
        for q in (-1, 1):                  # the swans: their necks make a heart
            b = np.array([q * .66, 3.12, 0]); j = s.joint('Swan%d' % (q > 0), b); s.move(j, 6.0, None, rz=[0, q * 1.5, 0, -q * 1.0]); ball(s, b + [0, .10, 0], (.30, .17, .19), 'wh', n=14, k=8, bone=j); [blade(s, b + [q * .10, .16, z], b + [q * (.40 + .06 * m), .24 + .07 * m, z * 1.3], .16, 'rb', .05, j, 4) for z in (-.12, .12) for m in range(3)]
            cane(s, [b + [-q * .20, .14, 0], b + [-q * .30, .36, 0], b + [-q * .18, .62, 0], b + [-q * .40, .84, 0], b + [-q * .555, .72, 0]], [(0, .085), (.4, .055), (1, .050)], 'wh', 12, 9, bone=j); ball(s, b + [-q * .565, .70, 0], (.075, .062, .055), 'wh', n=11, k=7, bone=j); s.tube([b + [-q * .60, .68, 0], b + [-q * .652, .615, 0]], [.028, .010], 'beak', n=6, bone=j); [ball(s, b + [-q * .59, .715, z], .011, 'ink', n=6, k=4, bone=j) for z in (-.046, .046)]
        s.fx('petals', (0, 3.0, 0), n=6, spread=1.4, rise=2.4); s.fx('hearts', (0, 3.75, .1), n=2)
    elif i == 1:
        P = arch(3.0, 3.4); s.paint('wa', 'leaf', C('#a878f0'), color2=C('#e8d8ff'), veins=False); s.paint('wb', 'leaf', C('#7a5ae0'), color2=C('#c8b8ff'), veins=False)
        for q in (-1, 1):
            [cane(s, [(q * (1.55 + .05 * math.sin(k * 2)), .0, .34 * k), (q * (1.58 - .06 * k), .9, .24 * k), (q * (1.46 + .06 * k), 1.9, .30 * k), (q * 1.02, 2.90, .20 * k), (q * .20, 3.30, .16 * k), (-q * .35, 3.24, -.10 * k)], [(0, .13), (.4, .08), (1, .025)], 'twig', 16, 8) for k in (-1, 1)]; cane(s, [(q * 1.60, .0, 0), (q * 1.44, .6, .16), (q * 1.62, 1.3, -.10), (q * 1.36, 2.2, .12), (q * .70, 3.06, 0)], [(0, .10), (1, .03)], 'twig', 14, 7)
        for k in range(17):
            u = .12 + .76 * (k + .5) / 17; x, y = along(P, u); z = .26 * math.sin(k * 2.1); c = np.array([x * .98, y - .06, z]); ball(s, c + [0, .06, 0], (.24, .14, .24), 'leafy', n=9, k=5); L = .32 + .26 * abs(math.sin(k * 1.7)); L = min(L, y - 1.0) if abs(x) > 1.25 else L; j = s.joint('Bunch%d' % k, c); s.move(j, 3.4 + .3 * (k % 5), None, k * .4, rz=[0, 5, 0, -5], rx=[0, 3, 0, -3]); m = ('wa', 'wb')[k % 2]; s.tube([c, c - [0, L, 0]], [.012, .004], 'stem', n=4, bone=j); [ball(s, c - [0, .05 + (L - .02) * g / 5, 0], (.105 - .016 * g, .055, .105 - .016 * g), m, n=8, k=4, bone=j) for g in range(6)]
        s.fx('petals', (0, 2.9, 0), n=6, spread=1.3, rise=2.2, colour='#c8a8ff'); s.fx('bees', (0, 2.4, .3), n=2, spread=.8)
    elif i == 2:
        s.paint('sun1', 'leaf', C('#ffc02a'), color2=C('#fff08a'), veins=False); s.paint('face_', 'velvet', C('#8a5228')); P = arch(3.0, 3.2)
        [cane(s, [(q * 1.52, 0, z), (q * 1.56, 1.0, z * .9), (q * 1.44, 2.1, z * .8), (q * .82, 2.98, z * .6), (0, 3.20, z * .5)], [(0, .075), (1, .040)], 'woody', 12, 7) for q in (-1, 1) for z in (-.36, .36)]; [s.tube([(*along(P, u), -.34 + .12 * abs(u - .5)), (*along(P, u), .34 - .12 * abs(u - .5))], .024, 'woodx', n=5) for u in np.linspace(.08, .92, 13)]
        for k, (q, y, lean, R) in enumerate(((-1, 2.36, .24, .30), (1, 2.44, .24, .32), (-1, 1.52, .06, .25), (1, 1.60, .05, .24), (-1, 3.24, .72, .28), (1, 3.28, .74, .29), (0, 3.62, 0, .36))):
            x = q * (1.62 - lean); z = .30; c = np.array([x, y, z]); j = s.joint('Sun%d' % k, c - [0, .3, 0]); s.look(j, 6.0, 18, 10); s.move(j, 4.6 + .3 * k, None, k, rz=[0, 3, 0, -3]); b = np.array([q * 1.66, .0, .30]) if k < 4 else np.array([q * 1.0, 2.75, .20]) if q else np.array([0, 3.18, .16]); s.tube([b + (c - [0, .30, .02] - b) * u + np.array([q * .06, .15, .03]) * 4 * u * (1 - u) for u in np.linspace(0, 1, 9)], .030, 'stem', n=6); s.tube([c - [0, .32, .02], c - [0, .10, .03]], .028, 'stem', n=6, bone=j)
            with s.at(c, (0, -q * 16, 0), bone=j):
                [blade(s, (math.cos(a) * R * .50, math.sin(a) * R * .50, .0 - .012 * (m % 2)), (math.cos(a) * R, math.sin(a) * R, .03 - .02 * (m % 2)), R * .40, 'sun1', .04, n=3) for m, a in enumerate(np.linspace(0, TAU, 15)[:-1])]; ball(s, (0, 0, .02), (R * .58, R * .58, R * .22), 'face_', n=16, k=7); eyes(s, (0, R * .10, .02 + R * .205), R * .42, R * .085, '#2a1a10', 'face_', parent='Sun%d' % k, name='SL%d' % k); s.tube(bend([(-R * .20, -R * .14, .02 + R * .20), (0, -R * .24, .02 + R * .205), (R * .20, -R * .14, .02 + R * .20)], 5), R * .035, 'sun1', n=5, crease=80)
            [blade(s, (o := b + (c - [0, .30, .02] - b) * u + np.array([q * .06, .15, .03]) * 4 * u * (1 - u)), o + [q * .22 if q else .2 * (-1) ** m, .03, .12 * (-1) ** m], .14, 'leaf', .05, n=4) for m, u in enumerate((.30, .50, .70))]
        [tuft(s, (q * 1.60, 0, z), 7, .34, .06, 'leaf', seed=int(q + 3 * z + 9), joint='T%d%d' % (q > 0, z > 0)) for q in (-1, 1) for z in (-.40, .40)]; s.fx('bees', (0, 2.8, .5), n=3, spread=1.0); s.fx('sparkle', (0, 3.0, .4), n=4, spread=1.1)
    else:
        s.paint('mf', 'glow', C('#d8e8ff'), hot=C('#ffffff')); C0 = np.array([0, 1.92, 0]); R = 1.72; A = np.linspace(-1.02, math.pi + 1.02, 31)
        for k, (a, b) in enumerate(zip(A, A[1:])):
            m = (a + b) / 2; block(s, C0 + [math.cos(m) * (R + .16), math.sin(m) * (R + .16), 0], (.42, .40, .62), 'stone' if k % 3 else 'rock', .03, (0, 0, math.degrees(m)))
        [s.tube([C0 + [math.cos(a) * (R - .055), math.sin(a) * (R - .055), z] for a in A], .035, 'silver', n=6) for z in (-.27, .27)]; [block(s, (q * 1.36, .23, 0), (.78, .46, .80), 'rock', .05) for q in (-1, 1)]; board(s, crescent(.30, .60), .08, 'mf', C0 + [.06, R + .62, 0], (0, 0, 0), .014, bone=(mj := s.joint('Moon', C0 + [0, R + .36, 0]))); s.move(mj, 7.0, None, rz=[0, 6, 0, -6]); s.tube([C0 + [-.10, R + .30, 0], C0 + [-.10, R + .42, 0]], .035, 'silver', n=7); 
        with s.at((0, 0, 0), bone=mj):
            eyes(s, C0 + [-.19, R + .68, .042], .07, .020, '#5a3ab0', 'mf', name='MLid', parent='Moon', sleepy=.4)
        for q in (-1, 1):
            cane(s, [(q * 1.66, .10, .34), (q * 2.02, .9, .33), (q * 2.12, 1.9, .33), (q * 1.80, 2.9, .33), (q * 1.10, 3.66, .33), (q * .50, 3.86, .33)], [(0, .040), (1, .012)], 'stem', 16, 6)
            for k in range(9):
                a = 0.05 + q * 0 + (.10 + .13 * k); m = -.75 + 2.1 * k / 8; p = C0 + [q * math.cos(m) * (R + .22), math.sin(m) * (R + .22), .33]; [blade(s, p, p + [q * .15 * math.cos(g), .15 * math.sin(g), .05], .11, 'leaf', .04, n=3) for g in (.4 + k, 2.5 + k)]
                if k % 2 == 0:
                    j = s.joint('Night%d%d' % (q > 0, k), p); s.move(j, 5.0, None, k * .5, big=[.72, 1.05, 1.0, .74, .72]); flower(s, p + [0, 0, .02], .15, 6, 'mf', 'gold', face=(q * .3, .15, 1), bone=j, cup=.30); lit(s, p + [0, 0, .12], .45, None, .3, '#c8d8ff')
        s.fx('fireflies', (0, 2.0, 0), n=7, spread=1.4, rise=1.2, colour='#c8e0ff'); s.fx('moths', (0, 3.4, .5), n=3, colour='#e8e0ff')


# ------------------------------------------------------------------ pens
@prop('Hall', n=4, solid=.8)
def PenFriend(s, i):
    """Somebody who'll hold the pens: six cups in a ring of .28, their rims at .955. 0 a frog under a lily pad, 1 an octopus, an arm to each, 2 an owl with a tray on her head, 3 a hedge, clipped like a cat."""
    (FERN, ARTS, READ, FERN)[i].on(s); s.paint('beak', 'glaze', C('#f0a030')); s.paint('coatp', 'velvet', C(('#6ac84a', '#f07a5a', '#8a6a9a', '#5aa84a')[i])); s.paint('muzzle', 'velvet', C(('#d8f0a0', '#ffe0c8', '#f0e4d0', '#a8e080')[i])); C_ = [(math.cos(k * TAU / 6) * .28, math.sin(k * TAU / 6) * .28) for k in range(6)]; inks = [s.paint('k%d' % k, 'glaze', C(c)) or 'k%d' % k for k, c in enumerate(('#fff2d8', '#ff5a5a', '#ffcc40', '#66e080', '#60b0ff', '#c080ff'))]
    [turned(s, [(.036, .845), (.046, .855), (.050, .945), (.054, .955), (.040, .955), (.036, .865)], inks[k], at=(x, 0, z), n=10) for k, (x, z) in enumerate(C_)]
    if i in (0, 2):
        turned(s, [(.10, .800), (.36, .835), (.44, .860), (.46, .885), (.43, .875), (.35, .850), (.02, .835)], 'leaf' if i == 0 else 'gold', n=22); i == 0 and [s.tube([(math.cos(a) * .10, .845, math.sin(a) * .10), (math.cos(a) * .42, .885, math.sin(a) * .42)], [.012, .004], 'stem', n=4) for a in np.linspace(.26, .26 + TAU, 7)[:-1]]
    if i == 0:
        j = s.joint('Frog', (0, .02, 0)); breathe(s, j, 3.0, .035)
        with s.at((0, 0, 0), bone=j):
            ball(s, (0, .27, -.02), (.27, .25, .25), 'coatp', n=16, k=9); ball(s, (0, .25, .05), (.21, .21, .20), 'muzzle', n=13, k=8); ball(s, (0, .52, .05), (.23, .15, .20), 'coatp', n=15, k=8); [ball(s, (q * .12, .635, .10), (.075, .075, .075), 'coatp', n=10, k=6) for q in (-1, 1)]; s.tube(bend([(-.16, .50, .185), (0, .465, .252), (.16, .50, .185)], 7), .012, 'ink', n=5, crease=80); [s.tube([(q * .22, .40, .0), (q * .35, .60, .02), (q * .27, .84, .0)], [.055, .042, .040], 'coatp', n=7) for q in (-1, 1)]
            [(ball(s, (q * .24, .09, .06), (.11, .09, .17), 'coatp', n=11, k=6), [ball(s, (q * .24 + d * .06, .022, .24), (.032, .020, .045), 'muzzle', n=7, k=4) for d in (-1, 0, 1)], s.tube([(q * .24, .05, .12), (q * .24, .022, .24)], [.06, .03], 'coatp', n=7)) for q in (-1, 1)]; eyes(s, (0, .650, .165), .24, .045, '#ffc030', 'coatp', parent='Frog', name='FLid', every=3.8)
        s.fx('drips', (.40, .85, .10), n=1, rise=.7); flower(s, (.34, .868, -.22), .07, 7, 'petal', 'gold', face=(.2, 1, 0), cup=.4)
    elif i == 1:
        o = s.joint('Octo', (0, .3, 0)); breathe(s, o, 4.0, .04); [ball(s, c, q, 'coatp', n=15, k=9, bone=o) for c, q in (((0, .46, -.02), (.19, .22, .19)), ((0, .30, 0), (.17, .10, .17)))]
        for k, (x, z) in enumerate(C_):
            a = k * TAU / 6; d = np.array([math.cos(a), 0, math.sin(a)]); j = s.joint('Arm%d' % k, d * .12 + [0, .28, 0]); p = [d * .10 + [0, .28, 0], d * .30 + [0, .10, 0], d * .44 + [0, .26, 0], d * .36 + [0, .56, 0], d * .30 + [0, .76, 0], d * .28 + [0, .852, 0]]; cane(s, p, [(0, .075), (.35, .058), (1, .034)], 'coatp', 13, 8); [ball(s, np.array(p[m]) - d * .038, .020, 'muzzle', n=6, k=4) for m in (3, 4)]
            b = a + TAU / 12; e = np.array([math.cos(b), 0, math.sin(b)]); cane(s, [e * .10 + [0, .24, 0], e * .22 + [0, .06, 0], e * .38 + [0, .035, 0], e * .46 + [0, .07, 0]], [(0, .065), (1, .018)], 'coatp', 7, 7)
        with s.at((0, 0, 0), bone=o):
            eyes(s, (0, .44, .150), .15, .040, '#ffd060', 'coatp', parent='Octo', name='OLid'); s.tube(bend([(-.04, .355, .146), (0, .340, .156), (.04, .355, .146)], 5), .008, 'ink', n=5, crease=80); [ball(s, (x, y, z), q, 'muzzle', n=7, k=5) for x, y, z, q in ((-.09, .60, .115, .026), (.07, .63, .100, .022))]
        with s.at((.03, .665, -.02), (-4, 0, -8), bone=o):
            turned(s, [(.13, -.02), (.135, 0), (.14, .012), (.09, .035), (.02, .045)], 'cloth2', n=16); s.tube([(0, .04, 0), (.015, .075, 0)], .010, 'cloth2', n=5)
        s.fx('bubbles', (0, .75, .1), n=3, spread=.08, size=.05)
    elif i == 2:
        b = s.joint('Owl', (0, .05, 0)); s.move(b, 4.6, None, tall=[1, 1.02, 1])
        with s.at((0, 0, 0), bone=b):
            ball(s, (0, .30, 0), (.23, .29, .21), 'coatp', n=16, k=10); ball(s, (0, .27, .06), (.17, .22, .17), 'muzzle', n=13, k=8); ball(s, (0, .60, .01), (.24, .20, .20), 'coatp', n=16, k=9); [ball(s, (q * .095, .60, .135), (.105, .110, .075), 'muzzle', n=12, k=7) for q in (-1, 1)]; s.tube(bend([(0, .575, .195), (0, .555, .245), (0, .515, .245)], 4), [(0, .032), (1, .006)], 'beak', n=6); [s.tube([(q * .16, .72, .02), (q * .23, .84, .0)], [.055, .008], 'coatp', n=6) for q in (-1, 1)]; [s.tube([(q * .22, .46, .0), (q * .34, .62, .02), (q * .30, .835, .0)], [.060, .075, .035], 'coatp', n=7, flat=(.6, 1.2)) for q in (-1, 1)]; [ball(s, (q * x, y, -.002 + .06 + .17 * math.sqrt(1 - (x / .17) ** 2 - ((y - .27) / .22) ** 2)), (.030, .020, .012), 'coatp', n=7, k=4) for q in (-1, 1) for x, y in ((.05, .17), (.10, .23), (.05, .29))]; eyes(s, (0, .615, .200), .185, .044, '#ffb020', 'muzzle', parent='Owl', name='OLid', every=4.0); turned(s, [(.20, .775), (.10, .815)], 'coatp', n=12)
        turned(s, [(.26, 0), (.28, .02), (.24, .05), (.22, .055)], 'darkx', n=18); [[s.tube([(q * .10, .075, .10), (q * .10 + d * .05, .062, .19)], [.026, .014], 'beak', n=6) for d in (-1, 0, 1)] for q in (-1, 1)]; books(s, (-.42, 0, .10), 3, seed=2); s.fx('feathers', (0, .7, .1), n=2, spread=.3, rise=.6); s.fx('letters', (0, 1.0, 0), n=3)
    else:
        turned(s, [(.24, 0), (.30, .03), (.33, .20), (.36, .22), (.32, .23)], 'pot', n=20); turned(s, [(.004, .215), (.32, .205)][::-1], 'soil', n=18, cap0=False); s.tube([(0, .20, 0), (0, .36, 0)], .05, 'woody', n=8); j = s.joint('Hedge', (0, .3, 0)); s.move(j, 5.0, None, rz=[0, 1.2, 0, -1.2])
        ball(s, (0, .50, 0), (.27, .20, .22), 'leafy', n=16, k=9); ball(s, (0, .755, .0), (.36, .10, .36), 'leafy', n=18, k=6); ball(s, (0, .52, .19), (.15, .13, .13), 'leafy', n=13, k=8); [s.spike((q * .09, .60, .20), (q * .12, .735, .22), .060, 'leafy', n=7, steps=2) for q in (-1, 1)]; eyes(s, (0, .545, .305), .13, .028, '#ffd040', 'leafy', name='HLid', look=None); ball(s, (0, .505, .322), (.018, .013, .012), 'petal', n=7, k=5); [s.tube([(q * .04, .495, .300), (q * .16, .505 + .02 * m, .33)], .004, 'trim', n=4) for q in (-1, 1) for m in (-1, 0, 1)]; [ball(s, (q * .12, .36, .15), (.07, .09, .08), 'leafy', n=9, k=6) for q in (-1, 1)]; cane(s, [(0, .42, -.18), (.10, .46, -.36), (.26, .60, -.40), (.24, .74, -.34)], [(0, .06), (1, .04)], 'leafy', 8, 7); [ball(s, (x * .28, .842, z * .28), (.06, .03, .06), 'leafy', n=8, k=4) for x, z in ((math.cos(k * TAU / 6), math.sin(k * TAU / 6)) for k in range(6))]; [flower(s, (math.cos(a) * .318, .80, math.sin(a) * .318), .05, 6, ('petal', 'accent', 'trim')[k % 3], face=(math.cos(a), .5, math.sin(a))) for k, a in enumerate(np.linspace(.5, .5 + TAU, 7)[:-1])]; s.fx('leaves', (0, .8, 0), n=2, spread=.3, rise=.6); s.rest.pop('Hedge', None); s.bones.pop('Hedge', None); s.moves.pop('Hedge', None)


# ------------------------------------------------------------------ swings and wishes
@prop('Hall', n=3, solid=.6)
def SwingTree(s, i):
    """What a garden swing hangs from: a beam at 3.2 over x 0, its legs well out of the way of anybody's knees. 0 two willows in flower, tied, 1 a maypole's frame, ribbons and bells, 2 birch logs, with a bird box each end."""
    (ARTS, FAIR, INN)[i].on(s); s.paint('beak', 'glaze', C('#f0a030'))
    if i == 0:
        s.paint('wil', 'oak', C('#8a6a44'), grain='y'); s.paint('pa', 'leaf', C('#ff9ac8'), color2=C('#fff0f8'), veins=False)
        for q in (-1, 1):
            [cane(s, [(q * 1.78, 0, z * 1.0), (q * 1.62, 1.1, z * .74), (q * 1.52, 2.2, z * .42), (q * 1.46, 3.16, z * .06), (q * 1.0, 3.42, 0), (q * .3, 3.40, 0)], [(0, .11), (.6, .075), (1, .025)], 'wil', 15, 8) for z in (-1, 1)]; [cane(s, [(q * 1.72, .25, z), (q * 1.55, 1.2, -z * .35), (q * 1.50, 2.5, z * .5)], [(0, .05), (1, .03)], 'wil', 9, 6) for z in (-.8, .8)]; [hoop(s, (q * (1.34 + .05 * k), 3.20, 0), .118, .118, .035, .012, 'cloth', n=14, rot=(0, 0, 90)) for k in range(3)]
        s.tube([(-1.62, 3.2, 0), (0, 3.215, 0), (1.62, 3.2, 0)], [.105, .095, .105], 'wil', n=9); r = np.random.default_rng(3)
        for k in range(14):
            x = -1.5 + 3.0 * k / 13; y = 3.34 + .05 * math.sin(k * 2); ball(s, (x, y, .02 * (-1) ** k), (.20, .13, .22), 'leafy', n=9, k=5); [flower(s, (x + .06 * d, y + .055, .15 * d), .085, 6, ('pa', 'trim', 'petal')[(k + (d > 0)) % 3], face=(0, .6, d), cup=.2) for d in (-1, 1) if (k + d) % 2]
        for k, x in enumerate((-1.30, -1.12, 1.12, 1.30)):
            j = s.joint('Frond%d' % k, (x, 3.2, .10)); s.move(j, 4.0 + .3 * k, None, k, rx=[0, 4, 0, -4], rz=[0, 3, 0, -3]); L = .8 + .25 * (k % 2); z = .12 * (-1) ** k; s.tube([(x, 3.18, z * .5), (x, 3.18 - L * .5, z * 1.2), (x, 3.18 - L, z)], [.012, .010, .005], 'stem', n=4, bone=j); [blade(s, (x, 3.18 - L * u, (zz := z * (float(np.interp(u, (0, .5, 1), (.5, 1.2, 1)))))), (x + .11 * (-1) ** m, 3.10 - L * u, zz), .035, 'leaf', .02, j, 3) for m, u in enumerate((.14, .28, .42, .56, .70, .84))]
        s.fx('petals', (0, 3.2, 0), n=5, spread=1.3, rise=2.4)
    elif i == 1:
        s.paint('st0', 'plain', C('#fff4e8'), brush=.05)
        for q in (-1, 1):
            for z in (-1, 1):
                n = 14; a, b = np.array([q * 1.80, 0, z * 1.0]), np.array([q * 1.50, 3.20, 0]); [s.tube([a + (b - a) * k / n, a + (b - a) * (k + 1) / n], .070, ('cloth', 'st0')[k % 2], n=8) for k in range(n)]; turned(s, [(.13, 0), (.14, .03), (.09, .06)], 'gold', at=a, n=12)
            ball(s, (q * 1.50, 3.24, 0), .16, 'gold', n=13, k=8); ball(s, (q * 1.50, 3.46, 0), .07, 'gem', n=9, k=6); s.tube([(q * 1.50, 3.36, 0), (q * 1.50, 3.42, 0)], .03, 'gold', n=6); [s.tube([(q * 1.655, 1.55, -.52), (q * 1.655, 1.55, .52)], .035, 'gold', n=7)]
        s.tube([(-1.5, 3.2, 0), (1.5, 3.2, 0)], .085, 'accent', n=10); [hoop(s, (x, 3.2, 0), .092, .092, .07, .010, 'gold', n=14, rot=(0, 0, 90)) for x in np.linspace(-1.05, 1.05, 5)]
        for k in range(9):
            x = -1.2 + .30 * k; j = s.joint('Ribbon%d' % k, (x, 3.12, 0)); s.move(j, 2.8 + .2 * (k % 4), None, k, rx=[0, 9, 0, -9], rz=[0, 5, 0, -5]); m = ('cloth', 'cloth2', 'accent')[k % 3]
            if k in (3, 4, 5):
                continue
            s.mesh([(x - .035, 3.13, .0), (x + .035, 3.13, .0), (x + .045, 2.85, .03), (x - .025, 2.85, .03), (x + .02, 2.60, -.02), (x - .05, 2.60, -.02), (x - .01, 2.50, 0)], [(0, 3, 2, 1), (3, 5, 4, 2), (5, 6, 4), (1, 2, 3, 0), (2, 4, 5, 3), (4, 6, 5)], m, orient=False, bone=j); turned(s, [(.032, 0), (.028, .02), (.018, .04), (.008, .05)], 'gold', at=(x - .01, 2.46, 0), n=8, bone=j)
        [s.bones.pop('Ribbon%d' % k, None) or s.rest.pop('Ribbon%d' % k, None) or s.moves.pop('Ribbon%d' % k, None) for k in (3, 4, 5)]; s.fx('confetti', (0, 3.2, 0), n=6, spread=1.2, rise=2.2); s.fx('notes', (0, 3.5, 0), n=2, spread=.8)
    else:
        s.paint('birch', 'oak', C('#e8e0d0'), grain='y'); s.paint('scar', 'plain', C('#5a4a48'), brush=.2); s.paint('sawn', 'oak', C('#e8c890'), grain='x')
        def log(a, b, q, seed=0):
            a, b = np.array(a, float), np.array(b, float); s.tube([a, b], q, 'birch', n=10); d = (b - a) / np.linalg.norm(b - a); [s.tube([e, e + d * g * .014], q * .90, 'sawn', n=10) for e, g in ((a, -1), (b, 1))]; r = np.random.default_rng(seed); u = np.cross(d, [0, 0, 1.0] if abs(d[2]) < .9 else [0, 1.0, 0]); u /= np.linalg.norm(u); v = np.cross(d, u)
            for _ in range(5):
                t = r.uniform(.1, .9); g = r.uniform(0, TAU); c = a + (b - a) * t; s.tube([c + (u * math.cos(g + e) + v * math.sin(g + e)) * q * 1.0 for e in (-.4, 0, .4)], .014, 'scar', n=4)
        for q in (-1, 1):
            [log((q * 1.78, .0, z * 1.05), (q * 1.44, 3.50, -z * .12), .095, int(3 + q + 2 * z)) for z in (-1, 1)]; log((q * 1.62, 1.50, -.80), (q * 1.62, 1.50, .80), .055, int(9 + q)); [s.belt((q * 1.475, 3.16 + .05 * k, 0), .16, .20, .030, .014, 'rope', n=16) for k in range(3)]
        log((-1.95, 3.2, 0), (1.95, 3.2, 0), .105, 1)
        for q in (-1, 1):
            c = np.array([q * 1.10, 3.30, 0]); block(s, c + [0, .14, 0], (.26, .28, .24), 'planky', .010); s.slab([(-.13, .27), (.13, .27), (0, .385)], .22, 'planky', c=c); [block(s, c + [g * .082, .325, 0], (.23, .025, .32), 'cloth' if q < 0 else 'accent', .006, (0, 0, -g * 41)) for g in (-1, 1)]; turned(s, [(.045, 0), (.045, .012)], 'ink', at=c + [0, .16, .116], rot=(90, 0, 0), n=12); s.tube([c + [0, .07, .115], c + [0, .07, .19]], .010, 'gold', n=5); bird(s, c + [.0, .083, .175], .040, ('b1', 'b3')[q > 0], belly='trim', name='Tit%d' % (q > 0), face=q * -20)
        s.fx('birds', (0, 3.9, 0), n=2, spread=1.0, size=.10); s.fx('leaves', (0, 3.4, 0), n=3, spread=1.4, rise=2.2)


@prop('Hall', n=2, solid=.9)
def WishPool(s, i):
    """Somewhere to throw a coin, about 2 across, its rim at 1.1: 0 a turtle who carries it about, 1 a fish, balancing it."""
    Wear(wood='#8a7060', dark='#4a3a5a', cloth='#7a52d8' if i == 0 else '#ff7a6a', cloth2='#ffd070', trim='#fff0d8', metal='#ffc850', motif='shell', motif_size=.2, motif_color='#c0a8ff', glow='#8fe8ff', accent='#3ab0c0', leaf='#6fc070', stone='#dcd0e8').on(s); s.paint('wtr', 'gem', C('#4ac8f0'), glow=.6); s.paint('skin', 'velvet', C('#8ac88a' if i == 0 else '#ff8a6a')); s.paint('muzzle', 'velvet', C('#e8f0c0' if i == 0 else '#ffe0c0'))
    turned(s, [(.30, .72), (.62, .84), (.90, 1.00), (.98, 1.10), (.96, 1.14), (.90, 1.13), (.82, 1.03), (.50, .90), (.10, .86)], 'stone', n=26, cap1=False); s.ringtube((0, 1.13, 0), .945, .035, 'gold', n=32, k=6, rot=(90, 0, 0)); turned(s, [(.004, 1.045), (.835, 1.040)][::-1], 'wtr', n=26, cap0=False); r = np.random.default_rng(4); [turned(s, [(.045, 0), (.045, .012)], 'gold', at=(math.cos(a) * q, 1.040, math.sin(a) * q), rot=(r.uniform(-9, 9), 0, r.uniform(-9, 9)), n=9) for a, q in ((r.uniform(0, TAU), r.uniform(.1, .7)) for _ in range(16))]
    [scallop(s, .30, 'trim', 5, 120, .22, .04, .025, rot=(0, math.degrees(a), 0), at=(math.sin(a) * .74, .86, math.cos(a) * .74)) for a in np.linspace(0, TAU, 9)[:-1]]
    if i == 0:
        b = s.joint('Shell', (0, .1, 0)); ball(s, (0, .44, 0), (.90, .42, 1.02), 'cloth', n=22, k=11); [ball(s, (math.cos(a) * .62, .60, math.sin(a) * .72), (.20, .10, .20), 'cloth2', n=9, k=5) for a in np.linspace(.3, .3 + TAU, 9)[:-1]]; s.belt((0, .36, 0), .925, 1.045, .10, .03, 'gold', n=30); s.bones.pop('Shell', None); s.rest.pop('Shell', None)
        for k, (x, z) in enumerate(((-.74, .66), (.74, .66), (-.72, -.70), (.72, -.70))):
            s.tube([(x * .82, .30, z * .82), (x * 1.06, .16, z * 1.08), (x * 1.12, .10, z * 1.16)], [.17, .15, .13], 'skin', n=9); ball(s, (x * 1.13, .10, z * 1.20), (.17, .10, .20), 'skin', n=11, k=6); [ball(s, (x * 1.13 + d * .08, .045, z * 1.20 + np.sign(z) * .17), (.035, .035, .045), 'muzzle', n=6, k=4) for d in (-1, 0, 1)]
        h = s.joint('Head', (0, .46, .90)); s.look(h, 6.0, 34, 16); s.move(h, 6.0, None, rx=[0, 6, 0, -3], z=[0, .03, 0, -.02]); cane(s, [(0, .42, .80), (0, .50, 1.10), (0, .66, 1.32)], [(0, .19), (1, .15)], 'skin', 7, 10, bone=h)
        with s.at((0, 0, 0), bone=h):
            ball(s, (0, .74, 1.42), (.21, .19, .24), 'skin', n=15, k=9); ball(s, (0, .69, 1.54), (.165, .11, .16), 'muzzle', n=12, k=7); s.tube(bend([(-.10, .685, 1.675), (0, .665, 1.695), (.10, .685, 1.675)], 5), .010, 'ink', n=5, crease=80); eyes(s, (0, .81, 1.585), .20, .042, '#5a3a1a', 'skin', parent='Head', name='TLid', sleepy=.3)
        with s.at((.02, .915, 1.38), (-6, 0, 6), bone=h):
            turned(s, [(.20, 0), (.205, .012), (.12, .03), (.11, .12), (.02, .13)], 'trim', n=16); turned(s, [(.118, .032), (.124, .04), (.122, .065), (.112, .07)], 'cloth', n=16, cap0=False, cap1=False)
        t = s.joint('Tail', (0, .30, -.98)); s.move(t, 2.4, None, ry=[0, 16, 0, -16]); s.tube([(0, .30, -.95), (0, .26, -1.18), (0, .22, -1.30)], [.09, .05, .01], 'skin', n=8, bone=t)
    else:
        block(s, (0, .06, 0), (1.10, .12, 1.10), 'stone', .03); ball(s, (0, .16, 0), (.46, .10, .46), 'wtr', n=16, k=5); [s.tube([(math.cos(a) * .44, .14, math.sin(a) * .44), (math.cos(a + .3) * .52, .24, math.sin(a + .3) * .52), (math.cos(a + .6) * .46, .30, math.sin(a + .6) * .46)], [.05, .045, .015], 'wtr', n=6) for a in np.linspace(0, TAU, 9)[:-1]]
        cane(s, [(0, .74, .02), (0, .56, .10), (0, .40, .02), (0, .20, -.20)], [(0, .24), (.4, .25), (1, .12)], 'skin', 10, 13); ball(s, (0, .46, .18), (.22, .22, .20), 'muzzle', n=13, k=8); eyes(s, (0, .60, .300), .26, .055, '#3a5a9a', 'skin', name='FLid'); s.ringtube((0, .455, .372), .045, .020, 'cloth', n=12, k=6); [blade(s, (q * .22, .46, .06), (q * .50, .40, .14), .24, 'cloth2', .08, (fj := s.joint('Fin%d' % (q > 0), (q * .22, .46, .06))), 4) or s.move(fj, 1.8, None, q, rz=[0, q * 14, 0, -q * 10]) for q in (-1, 1)]; tl = s.joint('Tail', (0, .24, -.22)); s.move(tl, 2.6, None, ry=[0, 12, 0, -12]); [blade(s, (0, .22, -.18), (q * .30, .46 + .06 * (q == 0), -.52), .22, 'cloth2', .06, tl, 4) for q in (-1, 0, 1)]; [blade(s, (0, .70 - .06 * k, -.10), (0, .82 - .10 * k, -.36), .14, 'cloth2', .03, n=3) for k in range(3)]
    s.fx('sparkle', (0, 1.25, 0), n=6, spread=.6, colour='#a0f0ff'); s.fx('ring', (0, 1.055, 0), n=2, size=.9); s.fx('coins', (0, 1.15, 0), n=2, spread=.3); lit(s, (0, 1.15, 0), 1.8, None, .22, '#80e0ff')
