"""The castle's grounds: its trees, the toadstools people live in, flower beds, bushes and stones (family Hall). Out of doors, but nobody's told them to keep still."""
import math

import numpy as np

from fine import *
from hall_kit import *
from hall_garden import fan, petal
from hall_life import GROW
from hall_market import FAIR
from hall_stars import SKY
from hall_tree import TREE
from hall_upper import DOZE, FOX
from props import prop


def bark(s, colour='#7a5236'):
    s.paint('bark', 'oak', C(colour), grain='y', fine=22.); s.paint('barkx', 'oak', C(colour), grain='t', fine=22.)


def trunk(s, P, R, roots=5, reach=.85, seed=0, bone=None):
    """A trunk and the roots it stands on."""
    s.tube(bend(P, 8), [(k / (len(R) - 1), r) for k, r in enumerate(R)], 'bark', n=11, crease=70, bone=bone); q = np.random.default_rng(seed)
    for k in range(roots):
        a = TAU * k / roots + q.uniform(-.25, .25); d = np.array([math.sin(a), 0, math.cos(a)]); l = reach * q.uniform(.8, 1.15); s.tube([d * R[0] * .45 + [0, R[0] * .95, 0], d * R[0] * 1.05 + [0, R[0] * .42, 0], d * l + [0, .05, 0], d * (l + .22) + [0, -.05, 0]], [R[0] * .42, R[0] * .36, R[0] * .20, .02], 'barkx', n=7, crease=70, bone=bone)


def clump(s, c, r, mat, bone=None, seed=0, n=13, tips=None, flat=.86, tip=1.30, wide=.62):
    """A head of leaves: a lump, no two alike, and the leaves that stick out round its rim. Returns where its skin is: (bearing, height, both in radians) -> a point."""
    q = np.random.default_rng(seed + 5); c = np.array(c, float); f = _lumpy(r, flat, seed); on = lambda a, u: np.array(f(np.array([math.sin(a) * math.cos(u) * r * 1.04, math.sin(u) * r * flat, math.cos(a) * math.cos(u) * r * 1.04])))
    with s.at(c, bone=bone):
        s.blob((0, 0, 0), (r * 1.04, r * flat, r * 1.04), mat, n=9, k=5, shape=f, crease=60); n = max(4, n // 2)         # (big flat facets and a few fat leaves)
        for k in range(n):
            a = k * 2.39996 + q.uniform(-.2, .2); u = math.asin(-.34 + 1.16 * ((k * .618) % 1)); p = on(a, u); d = p / np.linalg.norm(p); petal(s, p * .74, on(a + q.uniform(-.18, .18), u - .50) * (tip - .08) * q.uniform(.96, 1.06), r * wide, tips or mat, up=d, dip=-r * .06)
    return lambda a, u, k=.97: c + on(a, u) * k


def _lumpy(r, flat, seed):
    q = np.random.default_rng(seed); w = q.uniform(-1, 1, (4, 3)) * 3.0; ph = q.uniform(0, 6.3, 4); R = np.array([r * 1.04, r * flat, r * 1.04])
    return lambda p: np.array(p) * (1 + .15 * sum(math.sin(w[i] @ (np.array(p) / R) + ph[i]) for i in range(4)) * .5)


def sway(s, name, at, k, by=2.2, every=5.2, parent=None):
    j = s.joint(name, at, parent); s.move(j, every * (1 + .11 * (k % 3)), None, k * 1.3, rx=[0, by * math.cos(k * 1.9), 0, -by * .8 * math.cos(k * 1.9)], rz=[by * .3, by * math.sin(k * 1.9), -by * .3, -by * .8 * math.sin(k * 1.9)]); return j


# ------------------------------------------------------------------ trees: 0 apple 1 cherry in blossom 2 maple, turning 3 willow 4 fir 5 the one lanterns grow on 6 orange, with bees 7 somebody's house
@prop('Hall', n=8, solid=None, dens=25, thrift=.45)
def CastleTree(s, i):
    """A tree of the castle's own, five to seven metres high; its boughs sway, each in its own time, and something lives in it."""
    (GROW, FAIR, FOX, GROW, DOZE, SKY, FAIR, TREE)[i].on(s); bark(s, ('#7a5236', '#6a4a4a', '#8a5a34', '#7a6a42', '#6a4632', '#5a4a72', '#8a6a42', '#8a5c3a')[i]); c0, c1 = (('#4f9a3a', '#9ad85a'), ('#ff9ac0', '#ffd8e8'), ('#e8862a', '#ffc84a'), ('#7ab04a', '#c4e07a'), ('#2f7a4a', '#6ab86a'), ('#5a6ad8', '#a08af0'), ('#3f8a3a', '#8ad05a'), ('#5aa03a', '#b0dc5a'))[i]
    s.paint('lf', 'leaves', C(c0), color2=C(c1), size=(.36, .26, .36, .36, .30, .36, .32, .36)[i], wide=(.62, .8, .8, .4, .3, .62, .62, .62)[i], gap=(.52, .56, .56, .40, .42, .52, .52, .52)[i], clump=1.2); s.paint('tp', 'leaf', mixc(c0, c1, .35), color2=C(c1), veins=False)
    if i in (0, 1, 2, 5, 6):
        P, R, B = {0: ([(0, 0, 0), (.14, .9, 0), (-.06, 1.9, .06), (.04, 2.8, 0)], (.46, .27, .23, .19), ((0, 4.35, 0, 1.30), (1.25, 3.45, .35, .98), (-1.20, 3.60, -.20, 1.02), (.15, 3.30, 1.25, .92), (-.15, 3.45, -1.25, .95))),
                   1: ([(0, 0, 0), (-.18, .8, .05), (.12, 1.7, 0), (.40, 2.5, -.05)], (.40, .25, .20, .16), ((.55, 4.15, 0, 1.15), (1.65, 3.45, .30, .90), (-.75, 3.65, .20, 1.05), (.55, 3.25, 1.20, .85), (.35, 3.45, -1.25, .92))),
                   2: ([(0, 0, 0), (.05, 1.1, 0), (0, 2.2, .04), (0, 3.2, 0)], (.52, .34, .27, .20), ((0, 5.05, 0, 1.20), (1.15, 4.05, .25, 1.0), (-1.10, 4.20, .10, 1.05), (.10, 3.95, 1.15, .95), (-.05, 4.10, -1.15, .98))),
                   5: ([(0, 0, 0), (.30, .8, .10), (-.22, 1.8, -.06), (.10, 2.9, 0)], (.44, .27, .22, .17), ((.05, 4.45, 0, 1.15), (1.35, 3.75, .10, .85), (-1.30, 3.85, .15, .92), (.10, 3.60, 1.30, .80), (.05, 3.70, -1.30, .85))),
                   6: ([(0, 0, 0), (-.06, .8, 0), (.05, 1.6, 0), (0, 2.3, 0)], (.36, .24, .20, .17), ((0, 3.75, 0, 1.25), (.95, 3.15, .55, .80), (-.95, 3.20, -.35, .85), (-.35, 3.05, .95, .78), (.45, 3.15, -.95, .80)))}[i]
        trunk(s, P, R, 5 + i % 2, .85, i); top = np.array(P[-1]); J = []; SK = []
        for k, (x, y, z, r) in enumerate(B):
            j = sway(s, 'Bough%d' % k, top - [0, .35, 0], k, 1.6 if k == 0 else 2.6); c = np.array([x, y, z]); J.append(j); m = (top + c) / 2 + [0, -.18, 0]; s.tube([top - [0, .30, 0], m, c - [0, r * .35, 0]], [R[-1] * .85, R[-1] * .55, R[-1] * .3], 'barkx', n=7, crease=70, bone=j); SK.append(clump(s, c, r, 'lf', j, i * 10 + k, 14, 'tp'))
        at = lambda k, a, u: SK[k](a, u, .89)                           # (in among the leaves: the lump is cut flat, and lies in from its own roundness)
        if i in (0, 6):                                                 # fruit
            s.paint('fru', 'glaze', C('#e0302a' if i == 0 else '#ff9a1a')); [ball(s, at(k, a, u), (.125, .12, .125), 'fru', n=8, k=5, bone=J[k]) for k in range(5) for a, u in ((k * 1.3 + .4, -.35), (k * 1.3 + 2.5, -.10), (k * 1.3 + 4.4, -.30))]
        if i == 0:                                                      # a ladder left against it, a basket, and somebody who's had one already
            for q in (-1, 1):
                s.tube([(q * .24, 0, 1.15), (q * .17, 2.55, .22)], [.040, .032], 'woodt', n=7)
            [s.tube([(-.235 + .009 * m, .28 + .36 * m, 1.05 - .131 * m), (.235 - .009 * m, .28 + .36 * m, 1.05 - .131 * m)], .026, 'palex', n=6) for m in range(6)]; turned(s, [(.20, 0), (.27, .04), (.31, .26), (.33, .28), (.29, .28), (.27, .20)], 'rope', (.85, 0, .75), n=14); [ball(s, (.85 + math.sin(a) * .13 * (q > 0), .24 + .05 * (q == 0), .75 + math.cos(a) * .13 * (q > 0)), .085, 'fru', n=8, k=5) for q, a in ((0, 0), (1, 0), (1, 1.4), (1, 2.8), (1, 4.2), (1, 5.4))]
            b = s.joint('Tit', (.85, .32, .75)); hop(s, b, 5.0, .06, 6); fur(s, 'tit', '#4a90d8'); fur(s, 'titb', '#ffe070'); s.paint('beak', 'glaze', C('#3a3a4a')); s.fx('leaves', (0, .6, 0), n=5, spread=1.7, rise=2.6, colour='#9ad85a'); s.fx('birds', (0, 5.6, 0), n=2, spread=1.8, rise=.4)
        elif i == 1:                                                    # a swing, and petals all over it
            w = s.joint('Swing', (1.05, 2.95, .20)); s.move(w, 3.4, None, rx=[0, 13, 0, -13]); s.tube([(.42, 2.42, 0), (1.0, 3.0, .22), (1.75, 3.15, .30)], [.13, .10, .07], 'barkx', n=7, crease=70); [s.tube([(1.05 + q * .30, 2.98 + .03 * q, .20 + .02 * q), (1.05 + q * .30, .58, .20)], .016, 'rope', n=5, bone=w) for q in (-1, 1)]; block(s, (1.05, .56, .20), (.82, .05, .30), 'plank', .014, bone=w); [ball(s, (1.05 + q * .30, .53, .20), .030, 'gold', n=6, k=4, bone=w) for q in (-1, 1)]
            s.fx('petals', (.4, .3, 0), n=12, spread=2.2, rise=3.2, size=.10, colour='#ffb8d4')
        elif i == 2:                                                    # an owl's front door
            s.paint('dusk', 'plain', C('#1c1420')); s.ringtube((0, 1.72, .285), .17, .045, 'barkx', n=14, k=6, sy=1.15); s.blob((0, 1.72, .245), (.15, .175, .05), 'dusk', n=12, k=5); o = s.joint('Owl', (0, 1.60, .24)); s.move(o, 6.5, None, y=[0, .015, 0, -.03, -.05, -.02]); fur(s, 'owl', '#a87a4a'); ball(s, (0, 1.70, .255), (.115, .13, .055), 'owl', n=11, k=7, bone=o)
            with s.at(bone=o):
                eyes(s, (0, 1.735, .305), .085, .034, '#ffc030', 'owl', parent='Owl', name='OLid'); s.tube([(0, 1.70, .315), (0, 1.665, .325)], [.018, .004], 'gold', n=5)
            s.fx('leaves', (0, .5, 0), n=9, spread=2.0, rise=3.4, size=.13, colour='#ff9a3a')
        elif i == 5:                                                    # lanterns, ripe
            for k, (b, a, l, col) in enumerate(((1, .6, .62, '#ffd070'), (1, 2.6, .90, '#ff8ab0'), (2, 5.0, .70, '#8ad8ff'), (2, 3.6, 1.0, '#ffd070'), (3, .3, .80, '#c8a0ff'), (3, 5.6, .55, '#ffb060'), (4, 3.0, .75, '#8affc0'))):
                p = at(b, a, -.45); j = s.joint('Lan%d' % k, p, J[b]); s.move(j, 2.6 + .2 * k, None, k, rx=[0, 7, 0, -7], rz=[5, 0, -5, 0]); m = 'ln%d' % k; s.paint(m, 'glow', C(col), hot=C('#fffce8'), glow=.65); s.tube([SK[b](a, -.30, .80), p, p - [0, l, 0]], .010, 'gold', n=4, bone=j)
                with s.at(p - [0, l, 0], bone=j):
                    turned(s, [(.05, -.30), (.13, -.25), (.165, -.14), (.13, -.03), (.05, .02), (.02, .05)], m, n=9); turned(s, [(.055, -.335), (.06, -.30), (.03, -.295)], 'gold', n=9)
                k % 2 or s.fx('halo', p - [0, l + .14, 0], 'Lan%d' % k, size=1.9, alpha=.42, colour=col)
            s.fx('moths', (0, 2.6, 0), n=4, spread=1.6, rise=.6)
        else:                                                           # and bees
            p = np.array((-.95, 2.55, .10)); h = s.joint('Skep', p + [0, .30, 0], J[2]); s.move(h, 2.9, None, rz=[0, 5, 0, -5]); s.paint('str', 'rope', C('#f0c050'), turns=20)
            with s.at(p, bone=h):
                turned(s, [(.10, -.36), (.19, -.30), (.17, -.25), (.24, -.19), (.21, -.13), (.24, -.07), (.20, -.01), (.20, .05), (.13, .12), (.10, .18), (.03, .24), (.02, .42)], 'str', n=13); ball(s, (0, -.17, .215), (.05, .05, .03), 'night', n=8, k=4)
            s.fx('bees', p + [0, -.1, .3], 'Skep', n=6, spread=.8, rise=.45, size=.11)
    elif i == 3:                                                        # a willow, all hair
        trunk(s, [(0, 0, 0), (-.30, 1.0, 0), (-.10, 2.1, .05), (.25, 3.0, 0)], (.55, .36, .29, .22), 6, 1.0, 3); s.paint('hr', 'foliage', C(c0), color2=C(c1), freq=9.0); top = np.array([.25, 2.8, 0]); q = np.random.default_rng(4)
        for k, (x, y, z, r) in enumerate(((.2, 4.1, 0, 1.2), (1.25, 3.7, .5, .85), (-1.05, 3.75, .55, .90), (-.35, 3.6, -1.15, .85), (.95, 3.65, -.95, .80), (.05, 3.6, 1.3, .80))):
            j = sway(s, 'Bough%d' % k, top - [0, .3, 0], k, 1.4); c = np.array([x, y, z]); s.tube([top - [0, .25, 0], (top + c) / 2, c - [0, r * .3, 0]], [.19, .13, .07], 'barkx', n=7, crease=70, bone=j); sk = clump(s, c, r, 'lf', j, 40 + k, 6, 'tp', flat=.72)
            h = s.joint('Hair%d' % k, c - [0, .2, 0], j); s.move(h, 4.4 + .3 * k, None, k * .9, rx=[0, 4, 0, -4], rz=[3, 0, -3, 0]); e = s.joint('Ends%d' % k, c - [0, 1.4, 0], h); s.move(e, 4.4 + .3 * k, None, k * .9 + .7, rx=[0, 7, 0, -7], rz=[5, 0, -5, 0])
            for m in range(9 if k else 7):
                a = TAU * m / (9 if k else 7) + k; d = np.array([math.sin(a), 0, math.cos(a)]); p = sk(a, -.15, .86); l = q.uniform(1.9, 2.75) if k else 1.3; u = np.array([d[2], 0, -d[0]]); w = .15; V = [p + d * .30 * min(1, t * 2.2) - [0, l * t, 0] + u * v * w * (1 - .75 * t ** 3) for t in (0, .25, .5, .75, 1) for v in (-.5, .5)]; F = [(2 * t, 2 * t + 1, 2 * t + 3, 2 * t + 2) for t in range(4)]; s.mesh(V, F + [f[::-1] for f in F], 'hr', orient=False, bone=lambda v, c=c, h=h, e=e: [(h, 1 - (z_ := min(1, max(0, (c[1] - .9 - v[1]) / .9)))), (e, z_)] if 0 < min(1, max(0, (c[1] - .9 - v[1]) / .9)) < 1 else e if v[1] < c[1] - 1.8 else h)
        s.fx('fireflies', (0, 1.4, 0), n=9, spread=2.0, rise=1.0); s.fx('leaves', (0, .4, 0), n=3, spread=1.9, rise=2.2, colour='#c4e07a')
    elif i == 4:                                                        # a fir, dressed up; nobody's got round to undressing it
        trunk(s, [(0, 0, 0), (0, 1.2, 0), (0, 3.0, 0), (0, 5.8, 0)], (.38, .26, .19, .05), 5, .7, 6); up = None
        for k, (y, r, h) in enumerate(((.95, 1.75, 1.75), (2.05, 1.45, 1.55), (3.10, 1.15, 1.40), (4.10, .82, 1.25), (4.95, .50, 1.05))):
            j = s.joint('Tier%d' % k, (0, y, 0), up); s.move(j, 5.0, None, .3 * k, rz=[0, 1.1, 0, -1.1], rx=[.7, 0, -.7, 0]); up = j; n = 14; ring = lambda f, yy, z_: [(math.sin(TAU * m / n) * r * f * (1 if m % 2 else z_), yy, math.cos(TAU * m / n) * r * f * (1 if m % 2 else z_)) for m in range(n)]
            s.rings([ring(.18, y + .06, 1), ring(.80, y - .14, .84), ring(1.0, y - .26, .80), ring(.84, y + .02, .86), ring(.46, y + h * .45, .95), ring(.10, y + h, 1)], 'lf', cap0=False, cap1=True, orient=False, crease=50, bone=j)
            for m in range(1, n, 4 if k % 2 else 3):
                a = TAU * (m if m % 2 else m + 1) / n; p = np.array([math.sin(a) * r * .97, y - .29, math.cos(a) * r * .97]); col = ('#ffd070', '#ff7a6a', '#8ad8ff', '#a8ff9a')[(k + m) % 4]; nm = 'fl%d' % ((k + m) % 4); s.paint(nm, 'glow', C(col), hot=C('#fffce8'), glow=.7); ball(s, p, (.075, .095, .075), nm, n=8, k=5, bone=j); turned(s, [(.035, .07), (.030, .12), (.0, .13)], 'gold', p, n=7, bone=j)
            k % 2 or s.fx('halo', (0, y, r * .9), 'Tier%d' % k, size=2.4, alpha=.30)
        layers(s, sized(star(1, .45), .34, .34), [(.05, -.06), (0, 0), (.05, .06)], 'glow', (0, 6.18, 0), bone=up); s.fx('halo', (0, 6.15, 0), up, size=2.4, alpha=.5); s.fx('sparkle', (0, 3, 0), n=7, spread=1.5, rise=2.4)
    else:                                                               # a door, a bell, a chimney: somebody lives here
        s.tube(bend([(0, 0, 0), (0, .5, 0), (.05, 1.6, 0), (.12, 2.7, 0), (.05, 3.6, 0)], 9), [(0, 1.05), (.12, .88), (.4, .72), (.75, .52), (1, .34)], 'bark', n=15, crease=70); q = np.random.default_rng(2)
        for k in range(7):
            a = TAU * k / 7 + .22; d = np.array([math.sin(a), 0, math.cos(a)]); s.tube([d * .55 + [0, .75, 0], d * .98 + [0, .34, 0], d * 1.38 + [0, .06, 0], d * 1.62 + [0, -.05, 0]], [.30, .24, .13, .02], 'barkx', n=7, crease=70)
        D = mirror([(0, 0), (.33, 0), (.33, .85), (.27, 1.08), (.14, 1.22), (0, 1.26)]); s.paint('dor', 'oak', C('#c8503a'), grain='y', planks=7); layers(s, sized(D, 1.20, 1.09), [(0, -.12), (0, .03), (.03, .06)], 'stone', (0, .02, .92), (-4, 0, 0)); o = s.joint('Door', (-.31, .05, .985)); s.move(o, 9.0, 3.4, ry=[0, -14, -3, -10, 0]); layers(s, D, [(0, -.03), (0, .02), (.012, .035)], 'dor', (0, .03, .985), (-4, 0, 0), bone=o); ball(s, (.21, .62, .995), .032, 'gold', n=8, k=5, bone=o); s.ringtube((0, .90, .985), .10, .018, 'gold', n=14, k=5, bone=o); s.blob((0, .90, .98), (.10, .10, .015), 'pane', n=12, k=3, bone=o); [s.tube([(-.29, y, 1.03 - y * .07), (.04, y, 1.03 - y * .07)], .016, 'iron', n=4, bone=o) for y in (.30, 1.10)]
        for x, y, z, a, r in ((.355, 1.75, .485, 34, .17), (-.33, 2.25, .37, -40, .15), (.61, 1.25, -.10, 98, .16)):
            with s.at((x, y, z), (0, a, 0)):
                s.ringtube((0, 0, .05), r, .045, 'woodt', n=14, k=6); s.blob((0, 0, .03), (r * .96, r * .96, .035), 'pane', n=14, k=3); block(s, (0, 0, .068), (.022, r * 1.9, .02), 'woody', .004); block(s, (0, 0, .068), (r * 1.9, .022, .02), 'woodx', .004); block(s, (0, -r - .05, .08), (r * 2.3, .045, .12), 'woodx', .010); s.fx('halo', (0, 0, .10), size=1.1, alpha=.38)
        s.tube([(-.55, 2.55, -.10), (-.92, 2.70, -.15), (-1.02, 3.05, -.15), (-1.02, 3.45, -.15)], [.13, .12, .12, .13], 'copper', n=9, crease=60); turned(s, [(.19, 3.42), (.21, 3.47), (.14, 3.52), (.14, 3.60), (.24, 3.62), (0, 3.78)], 'copper', (-1.02, 0, -.15), n=11); s.fx('smoke', (-1.02, 3.66, -.15), n=5, size=.34, rise=1.6, spread=.06, colour='#e8e4f0')
        for k, (x, y, z, r) in enumerate(((.05, 5.05, 0, 1.45), (1.40, 4.15, .35, 1.05), (-1.30, 4.60, .30, 1.05), (.10, 4.05, 1.30, .95), (.05, 4.20, -1.40, 1.10))):
            j = sway(s, 'Bough%d' % k, (.05, 3.3, 0), k, 1.6); c = np.array([x, y, z]); s.tube([(.05, 3.2, 0), (c + [.05, 3.5, 0]) / 2 - [0, .1, 0], c - [0, r * .35, 0]], [.28, .18, .10], 'barkx', n=7, crease=70, bone=j); clump(s, c, r, 'lf', j, 70 + k, 14, 'tp')
        s.tube([(.62, 0, 1.42), (.62, .78, 1.42)], .035, 'woodt', n=7); b = s.joint('Post', (.62, .78, 1.42)); rattle(s, b, 7.0, .8, 6, .01); block(s, (.62, .88, 1.42), (.22, .20, .32), 'accent', .03, bone=b); f = s.joint('Flag', (.735, .90, 1.36), 'Post'); s.move(f, 7.0, 3.0, .4, rx=[0, -80, -86, -80, 0]); block(s, (.733, .90, 1.44), (.014, .035, .16), 'red', .004, bone=f); block(s, (.62, .90, 1.585), (.15, .02, .012), 'night', .002, bone=b)
        s.fx('leaves', (0, .4, 0), n=3, spread=2.0, rise=3.2, colour='#b0dc5a')


# ------------------------------------------------------------------ toadstools you could shelter under: 0 a mouse's house 1 a tall blue one that rains light 2 a broad one with a snail on it 3 three together, and a frog
@prop('Hall', n=4, solid=None, dens=34)
def BigCap(s, i):
    """A toadstool two metres and more high; its cap nods, and lets its spores go."""
    (FAIR, SKY, FOX, GROW)[i].on(s); s.paint('stk', 'plain', C(('#fff4e0', '#d8e4ff', '#ffecd0', '#fff0f4')[i]), brush=.24); cap = (('#e0342a', '#fff8ec'), ('#4a5ae0', '#a8f0ff'), ('#e8883a', '#ffe8c0'), ('#e86aa8', '#ffe8f4'))[i]; s.paint('cap', 'mushroom', C(cap[0]), dots=2.4, dot=C(cap[1]), gills=mixc(cap[1], cap[0], .25)); s.paint('gil', 'glow', C('#8ae8ff'), hot=C('#ffffff'), glow=.45)

    def one(x, z, h, r, dome, name, stem=.20, lean=0., k=0, under='cap'):
        j = s.joint(name, (x + lean, h * .96, z)); s.move(j, 5.2 + k, None, k, rx=[0, 2.0, 0, -2.0], rz=[1.6, 0, -1.6, 0], tall=[1, 1.02, 1, .985]); s.tube(bend([(x, 0, z), (x + lean * .3, h * .45, z), (x + lean, h * 1.02, z)], 6), [(0, stem * 1.45), (.25, stem * 1.05), (.75, stem * .85), (1, stem * 1.0)], 'stk', n=13, crease=70); s.belt((x + lean * .85, h * .80, z), stem * 1.05, stem * 1.05, .10, .045, 'stk', n=13)
        with s.at((x + lean, h, z), bone=j):
            s.rings([s.ring((0, y * dome, 0), q * r, q * r, 20) for q, y in ((.10, -.02), (.55, .02), (.93, -.10), (1.0, -.06), (.97, .10), (.84, .42), (.60, .72), (.30, .93), (.06, 1.0))], ['gil' if under == 'gil' else 'cap'] * 2 + ['cap'] * 6, cap0=False, crease=60)
        return j
    if i == 0:
        j = one(0, 0, 1.55, 1.15, .72, 'Cap', .44); s.paint('dor', 'oak', C('#3a8a8a'), grain='y', planks=8); D = mirror([(0, 0), (.20, 0), (.20, .48), (.15, .64), (0, .72)]); layers(s, sized(D, 1.25, 1.12), [(0, -.12), (0, .03), (.02, .05)], 'stone', (0, .02, .50), (-9, 0, 0)); o = s.joint('Door', (-.19, .04, .55)); s.move(o, 8.0, 3.0, ry=[0, -26, -8, -22, 0]); layers(s, D, [(0, -.03), (0, .015), (.010, .028)], 'dor', (0, .03, .545), (-9, 0, 0), bone=o); ball(s, (.12, .33, .54), .022, 'gold', n=7, k=4, bone=o)
        for x, y, z, a in ((.30, 1.02, .24, 48), (-.31, 1.10, .20, -54)):
            with s.at((x, y, z), (0, a, 0)):
                s.ringtube((0, 0, .03), .11, .030, 'woodt', n=13, k=6); s.blob((0, 0, .02), (.108, .108, .025), 'pane', n=13, k=3); block(s, (0, 0, .045), (.014, .21, .014), 'woody', .003); block(s, (0, 0, .045), (.21, .014, .014), 'woodx', .003); s.fx('halo', (0, 0, .08), size=.9, alpha=.4)
        for k in range(4):
            a = -.95 - .55 * k; ball(s, (math.sin(a) * .52, .22 + .24 * k, math.cos(a) * .52), (.20, .045, .20), 'cap', n=11, k=5)
        with s.at((0, 1.55, 0), bone=j):
            s.tube([(.52, .40, -.30), (.52, .92, -.30)], .085, 'stone', n=9, crease=40); turned(s, [(.11, .88), (.13, .92), (.13, 1.0), (.09, 1.0)], 'stone', (.52, 0, -.30), n=9); s.fx('smoke', (.52, 1.02, -.30), n=5, size=.20, rise=1.0, spread=.03, colour='#e8e4f0')
        s.paint('soilp', 'stone', C('#c8b090'), crack=6.); [ball(s, (.10 * math.sin(k * 2.2), .0, .78 + .27 * k), (.15, .022, .11), 'stone', n=9, k=4) for k in range(3)]
    elif i == 1:
        j = one(0, 0, 2.55, .95, 1.25, 'Cap', .26, .12, 0, 'gil')
        for k in range(9):
            a = TAU * k / 9; r = .52 + .22 * (k % 2); p = np.array([.12 + math.sin(a) * r, 2.52, math.cos(a) * r]); l = (.42, .70, .55)[k % 3]; d = s.joint('Drip%d' % k, p, j); s.move(d, 3.1 + .2 * (k % 4), None, k * .7, rx=[0, 7, 0, -7], rz=[5, 0, -5, 0]); s.tube([p + [0, .06, 0], p - [0, l, 0]], .009, 'gil', n=4, bone=d); ball(s, p - [0, l + .04, 0], (.045, .065, .045), 'gil', n=8, k=5, bone=d)
        s.fx('halo', (.12, 2.2, 0), 'Cap', size=3.0, alpha=.35, colour='#8ae8ff'); s.fx('glints', (.12, 2.2, 0), 'Cap', n=8, spread=.8, rise=-1.4, colour='#a8f0ff'); one(.62, .30, .75, .30, .42, 'Kid', .09, .05, 1, 'gil')
    elif i == 2:
        j = one(0, 0, 1.75, 1.35, .55, 'Cap', .36, -.08); sn = s.joint('Snail', (.35, 2.20, .30), j); s.move(sn, 11.0, None, x=[0, .10, .22, .10], z=[0, .06, 0, -.04]); s.paint('sna', 'velvet', C('#c8a878')); s.paint('snh', 'glaze', C('#c85a8a'), trims=((.3, .36, C('#ffd070')), (.6, .66, C('#ffd070'))))
        with s.at((.40, 2.215, .28), (0, 60, -10), bone=sn):
            s.tube([(0, .02, -.26), (0, .035, 0), (0, .05, .18), (0, .16, .27)], [.02, .062, .062, .055], 'sna', n=8, crease=80); s.tube([(0, .16 + math.sin(t) * (.155 - .020 * t), -.05 + math.cos(t) * (.155 - .020 * t)) for t in np.linspace(-1.6, 5.4, 20)], [(0, .085), (1, .035)], 'snh', n=8, crease=80); h = s.joint('Horns', (0, .15, .255), 'Snail'); s.move(h, 3.0, None, rx=[0, 12, 0, -6]); [(s.tube([(q * .022, .15, .255), (q * .050, .30, .32)], .009, 'sna', n=4, bone=h), ball(s, (q * .050, .305, .322), .016, 'ink', n=6, k=4, bone=h)) for q in (-1, 1)]
        s.fx('dust', (0, 1.5, 0), 'Cap', n=8, spread=1.1, rise=.4, size=.04, colour='#ffd8a0'); one(-.85, .35, .62, .34, .24, 'Kid', .10, .03, 1); one(.72, -.45, .42, .26, .20, 'Kid2', .08, -.02, 2)
    else:
        one(0, -.15, 1.75, .80, .66, 'Cap', .24, .10); one(.70, .35, 1.05, .58, .46, 'Cap1', .17, .06, 1); j = one(-.62, .40, .66, .52, .34, 'Cap2', .15, -.05, 2); f = s.joint('Frog', (-.67, .985, .42), j); s.move(f, 4.0, .9, tall=[1, .86, 1.12, .95, 1]); s.paint('fro', 'glaze', C('#6ac83a')); s.paint('frb', 'glaze', C('#f0ffb8'))
        with s.at((-.67, .985, .42), (0, -18, 0), bone=f):
            ball(s, (0, .09, 0), (.115, .10, .12), 'fro', n=12, k=7); ball(s, (0, .072, .045), (.095, .075, .085), 'frb', n=10, k=6); [(ball(s, (q * .062, .185, .045), .040, 'fro', n=9, k=5), ball(s, (q * .066, .190, .072), (.026, .028, .016), 'eyew', n=8, k=4), ball(s, (q * .067, .190, .086), (.012, .018, .006), 'ink', n=6, k=4), ball(s, (q * .125, .045, -.03), (.055, .050, .085), 'fro', n=8, k=5), s.tube([(q * .075, .07, .07), (q * .10, .005, .12)], [.026, .022], 'fro', n=6)) for q in (-1, 1)]; s.tube(bend([(-.06, .115, .098), (0, .100, .122), (.06, .115, .098)], 5), .006, 'ink', n=4)
        s.fx('notes', (-.67, 1.25, .5), 'Frog', n=2, near=4.0); s.fx('dust', (0, 1.4, 0), 'Cap', n=6, spread=.9, rise=.4, size=.04, colour='#ffd0e8')


# ------------------------------------------------------------------ flower beds, some of them really beds: 0 tulips and a windmill 1 a boat 2 a bedstead 3 sunflowers that like the look of you 4 herbs in a wheel 5 the gardener's own
@prop('Hall', n=6, solid=None, dens=46)
def FlowerBed(s, i):
    """Two metres of flowers, in whatever was to hand."""
    (FAIR, TREE, DOZE, GROW, FOX, GROW)[i].on(s); q = np.random.default_rng(i); cs = (('#ff5a6a', '#ffd04a', '#ff9ac8'), ('#ffffff', '#8ab8ff', '#ffb0d8'), ('#c8a0ff', '#ffffff', '#ff9ac8'), ('#ffc820', '#ffc820', '#ffe070'), ('#b08af0', '#ffffff', '#ffe070'), ('#ff8a5a', '#ffd04a', '#ff6a9a'))[i]; [s.paint('p%d' % k, 'leaf', C(c), color2=lt(c, .45), veins=False) for k, c in enumerate(cs)]; bx = {0: 0, 1: 0}
    G = []

    def grove(places, y0, hi=(.35, .55), r=.10, tulip=False, name='Row', by=2.0):
        """Flowers, in three lots that wave one after the other, and the leaves they come up through."""
        J = [sway(s, name + str(k), (0, y0, 0), k, by, 3.4) for k in range(3)]; places = list(places); places = places[::2] if len(places) > 8 else places; r *= 1.55; F = 1.6            # (few and fat, as in every patch)
        for k, (x, z) in enumerate(places):
            j = J[k % 3]; h = q.uniform(*hi); a = q.uniform(0, 6.3); e = np.array([x + math.sin(a) * .06, y0 + h, z + math.cos(a) * .06]); s.tube([(x, y0 - .10, z), (x + math.sin(a) * .02, y0 + h * .5, z + math.cos(a) * .02), e], .019, 'stem', n=4, crease=80, bone=j)
            if tulip:
                turned(s, [(.0, -.01), (.035 * F, .005 * F), (.052 * F, .05 * F), (.044 * F, .10 * F)], 'p%d' % (k % 3), e, n=6, bone=j, cap1=False); [petal(s, e + np.array([math.sin(b) * .036, .04, math.cos(b) * .036]) * F, e + np.array([math.sin(b) * .055, .155, math.cos(b) * .055]) * F, .07 * F, 'p%d' % (k % 3), j, up=(math.sin(b), 0, math.cos(b))) for b in np.linspace(0, TAU, 5)[:-1]]
            else:
                fan(s, e, r, 6, 'p%d' % (k % 3), 'gold', (math.sin(a) * .5, 1, math.cos(a) * .5 + .3), j)
            [petal(s, (x, y0 - .07, z), (x + math.sin(a + d) * .15, y0 + h * .55, z + math.cos(a + d) * .15), .12, 'leaf', j, dip=.05) for d in (1.2, 3.6)]
        return J
    if i == 0:
        for k in range(15):
            a = TAU * k / 15; boulder(s, (math.sin(a) * 1.02, .10, math.cos(a) * 1.02), (.23, .15 + .03 * (k % 3), .17), 'stone', k, 9, 6)
        turned(s, [(.98, 0), (1.0, .12), (.70, .21), (.35, .25), (0, .26)], 'soil', n=20, crease=70); grove([(math.sin(a) * r, math.cos(a) * r) for r, n in ((.36, 6), (.62, 9), (.84, 12)) for a in np.linspace(0, TAU, n + 1)[:-1] + r], .20, (.30, .48), tulip=True)
        block(s, (0, .52, 0), (.26, .60, .26), 'planky', .02); s.rings([s.ring((0, y, 0), a, a, 4, power=2, phase=math.pi / 4) for y, a in ((.80, .245), (.84, .245), (1.08, .02))], 'red', crease=20); w = s.joint('Sails', (0, .82, .16)); spin(s, w, 5.0, 'rz'); s.tube([(0, .82, .10), (0, .82, .21)], .020, 'gold', n=6, bone=w)
        for k in range(4):
            with s.at((0, .82, .185), (0, 0, 90 * k), bone=w):
                s.tube([(0, 0, 0), (0, .42, 0)], .012, 'woodt', n=4); board(s, [(.0, .10), (.10, .10), (.11, .42), (0, .42)], .010, ('p0', 'white', 'p1', 'white')[k], (0, 0, .004), bevel=.003)
        block(s, (0, .40, .135), (.10, .20, .012), 'accent', .004); s.fx('petals', (0, .9, 0), n=3, spread=.8, rise=.6)
    elif i == 1:
        s.paint('hul', 'oak', C('#3a8a9a'), planks=9, grain='z'); H = lambda k, y: [(x * k, y, z * (k * .5 + .5)) for x, z in loop([(0, 1.22), (.34, .72), (.46, .1), (.42, -.6), (.30, -1.02), (-.30, -1.02), (-.42, -.6), (-.46, .1), (-.34, .72)], 2)]
        s.rings([H(.50, 0), H(.80, .16), H(.97, .34), H(1.03, .46)], 'hul', cap1=False, crease=60); s.rings([H(1.05, .45), H(1.05, .50), H(.94, .50), H(.90, .38)], 'palez', cap0=False, cap1=False, orient=False, crease=30); s.rings([H(1.05, .45), H(1.01, .45)][::-1], 'palez', cap0=False, cap1=False, orient=False); s.rings([H(.93, .38), H(.70, .43), H(.30, .46)], 'soil', cap0=False, orient=False, crease=70); block(s, (0, .47, -.55), (.86, .045, .22), 'palex', .010)
        grove([(x, z) for x, z in ((0, .95), (-.12, .72), (.14, .70), (-.24, .45), (.05, .48), (.26, .42), (-.28, .15), (0, .20), (.28, .12), (-.27, -.15), (.02, -.10), (.27, -.18), (-.16, -.32), (.14, -.34), (-.18, -.80), (.02, -.84), (.18, -.78))], .43, (.25, .48), .105)
        for e in (-1, 1):
            s.tube([(e * .48, .52, .15), (e * .95, .06, .55)], .022, 'palet', n=6); s.tube([(e * .92, .08, .52), (e * 1.02, .03, .61), (e * 1.16, .015, .73)], [.022, .075, .02], 'palet', n=6, flat=(1, .3))
        d = s.joint('Duck', (0, .49, -.55)); s.move(d, 4.0, None, rz=[0, 5, 0, -5]); s.paint('dck', 'glaze', C('#ffd030')); ball(s, (0, .56, -.55), (.075, .07, .10), 'dck', n=11, k=6, bone=d); ball(s, (0, .66, -.50), .052, 'dck', n=10, k=6, bone=d); ball(s, (0, .65, -.443), (.026, .010, .024), 'copper', n=7, k=4, bone=d); [ball(s, (q_ * .026, .672, -.462), .008, 'ink', n=5, k=4, bone=d) for q_ in (-1, 1)]; s.fx('moths', (0, 1.0, .2), n=3, spread=.7, rise=.25, colour='#a8d8ff')
    elif i == 2:
        w, l = 1.35, 2.05
        for z, h in ((-l / 2, 1.10), (l / 2, .72)):
            [(s.tube([(q_ * w / 2, 0, z), (q_ * w / 2, h, z)], .035, 'iron', n=9), ball(s, (q_ * w / 2, h + .045, z), .062, 'gold', n=10, k=6)) for q_ in (-1, 1)]; s.tube(bend([(-w / 2, h * .86, z), (-w / 4, h * 1.10, z), (0, h * 1.16, z), (w / 4, h * 1.10, z), (w / 2, h * .86, z)], 11), .024, 'iron', n=7); s.tube([(-w / 2, .38, z), (w / 2, .38, z)], .024, 'iron', n=7); [s.tube([(x, .38, z), (x, h * (1.14 - .9 * (x / w) ** 2) * .985, z)], .015, 'iron', n=5) for x in np.linspace(-w / 2, w / 2, 7)[1:-1]]
        [s.tube([(q_ * w / 2, .30, -l / 2), (q_ * w / 2, .30, l / 2)], .030, 'iron', n=7) for q_ in (-1, 1)]; block(s, (0, .37, 0), (w - .02, .20, l - .06), 'soil', .06); block(s, (0, .30, 0), (w + .02, .09, l - .04), 'plank', .015)
        for k in range(9):                                              # a quilt of daisies, in squares
            x, z = (k % 3 - 1) * .40, -.12 + (k // 3) * .40; pillow(s, (x, .47, z), (.40, .10, .40), 'leafy', soft=.8)
        J = grove([(x, z) for z in np.arange(-.25, .95, .19) for x in (-.52, -.31, -.10, .11, .32, .53)], .47, (.10, .17), .085, by=1.5); [pillow(s, (q_ * .32, .56, -.78), (.58, .17, .36), 'white', rot=(-22, q_ * 5, 0), pipe='trim') for q_ in (-1, 1)]; s.fx('zzz', (-.32, .8, -.7), size=.14); s.fx('petals', (0, .75, .3), n=3, spread=.7, rise=.5)
    elif i == 3:
        for k in range(13):
            a = math.radians(-78 + 13 * k); boulder(s, (math.sin(a) * 1.18, .09, math.cos(a) * 1.0 - .30), (.17, .13, .14), 'stone', k + 20, 9, 6)
        [boulder(s, (x, .09, -.17 + .05 * (k % 2)), (.17, .13, .13), 'stone', k + 40, 9, 6) for k, x in enumerate(np.linspace(-1.0, 1.0, 7))]; layers(s, [(math.sin(a) * 1.10, -(math.cos(a) * .94 - .30)) for a in np.radians(np.linspace(-84, 84, 17))] + [(1.0, .17), (-1.0, .17)], [(0, 0), (0, .10), (.10, .18)], 'soil', rot=(-90, 0, 0), crease=70)
        for k, (x, z, h) in enumerate(((-.72, .10, 1.25), (-.30, .38, 1.05), (.10, .12, 1.55), (.48, .36, 1.15), (.80, .06, 1.35), (-.32, .02, 1.45))):
            j = sway(s, 'Sun%d' % k, (x, .15, z), k, 2.2, 4.6); s.tube(bend([(x, .10, z), (x + .03, .15 + h * .5, z - .02), (x, .12 + h, z + .02)], 5), .024, 'stem', n=6, bone=j); f = s.joint('Face%d' % k, (x, .12 + h, z + .02), j); s.look(f, 7.0, 60, 14); s.move(f, 6.0, None, k, rz=[0, 5, 0, -5]); e = np.array([x, .12 + h, z + .06])
            [petal(s, e + [math.sin(a) * .09, math.cos(a) * .09, 0], e + [math.sin(a) * .25, math.cos(a) * .25, .02 + .02 * (m % 2)], .105, 'p%d' % (m % 2 * 2), f, up=(0, 0, 1)) for m, a in enumerate(np.linspace(0, TAU, 15)[:-1])]; s.paint('dsc', 'knit', C('#7a4a22')); ball(s, e, (.125, .125, .045), 'dsc', n=13, k=6, bone=f); [ball(s, e + [q_ * .042, .025, .040], (.014, .019, .008), 'ink', n=6, k=4, bone=f) for q_ in (-1, 1)]; s.tube(bend([tuple(e + [-.040, -.030, .040]), tuple(e + [0, -.050, .044]), tuple(e + [.040, -.030, .040])], 5), .006, 'ink', n=4, bone=f); [petal(s, (x - d * .05, .15 + h * t, z - .01), (x + d * .32, .13 + h * t, z + .10), .19, 'leaf', j, dip=.05) for t, d in ((.35, 1), (.52, -1), (.68, 1))]
        s.fx('bees', (0, 1.2, .4), n=3, spread=.8, rise=.3)
    elif i == 4:
        s.belt((0, .16, 0), 1.02, 1.02, .30, .05, 'darkx', n=26); turned(s, [(.98, 0), (.99, .22), (.50, .25), (0, .26)], 'soil', n=24, crease=70); [block(s, (math.sin(a) * .52, .27, math.cos(a) * .52), (.085, .085, .96), 'woodz', .014, (0, math.degrees(a), 0)) for a in np.linspace(0, TAU, 9)[:-1]]; turned(s, [(.20, .22), (.21, .34), (.14, .38), (.13, .46), (0, .48)], 'woodx', n=13); s.belt((0, .36, 0), .175, .175, .03, .012, 'iron', n=13)
        for k in range(8):
            a = TAU * (k + .5) / 8; c = np.array([math.sin(a) * .66, .24, math.cos(a) * .66])
            if k % 2:
                grove([(c[0] + math.sin(b) * .13, c[2] + math.cos(b) * .13) for b in np.linspace(0, TAU, 6)[:-1]], .24, (.18, .32), .065, name='R%d_' % k)
            else:
                tuft(s, c - [0, .03, 0], 11, .30, .085, 'leaf', .75, seed=k, joint='T%d_' % k, by=6)
            b = c * [1.38, 0, 1.38] + [0, .20, 0]; s.tube([b, b + [0, .16, 0]], .008, 'palet', n=4) if k % 2 == 0 else None; k % 2 or block(s, b + [0, .19, 0], (.14, .085, .012), 'page', .003, (-14, math.degrees(a), 0))
        s.fx('moths', (0, .9, 0), n=3, spread=.7, rise=.25, colour='#d0b0ff')
    else:                                                               # a hedgehog with a watering can, and everything he's grown
        for z, l, a in ((.62, 2.2, 0), (-.62, 2.2, 0), (0, 1.24, 90), (0, 1.24, 90)):
            pass
        [block(s, (0, .16, q_ * .62), (2.24, .30, .07), 'plank', .012) for q_ in (-1, 1)]; [block(s, (q_ * 1.08, .16, 0), (.07, .30, 1.20), 'plankz', .012) for q_ in (-1, 1)]; [turned(s, [(.055, 0), (.055, .36), (.075, .38), (.05, .43), (0, .45)], 'woody', (x, 0, z), n=9) for x in (-1.09, 1.09) for z in (-.62, .62)]; block(s, (0, .14, 0), (2.12, .26, 1.18), 'soil', .02); grove([(x, z) for x in np.linspace(-.92, .15, 6) for z in (-.42, -.14, .14, .42)], .26, (.22, .42), .095)
        fur(s, 'hog', '#c89a6a'); s.paint('spk', 'straw', C('#7a5236')); h = s.joint('Hog', (.62, .27, .05)); s.move(h, 3.2, None, rx=[0, 6, 6, 0]); turned(s, [(.13, .27), (.20, .32), (.21, .46), (.16, .60), (.08, .66)], 'hog', (.62, 0, .05), n=12, crease=80, bone=h); ball(s, (.62, .48, -.02), (.225, .235, .19), 'spk', n=12, k=8, bone=h); [petal(s, (.62 + math.sin(a) * .19 * math.cos(u), .48 + math.sin(u) * .20, -.04 - abs(math.cos(a)) * .16 * math.cos(u)), (.62 + math.sin(a) * .30 * math.cos(u), .50 + math.sin(u) * .32, -.08 - abs(math.cos(a)) * .28 * math.cos(u)), .06, 'spk', h) for a in np.linspace(-1.5, 1.5, 8) for u in (-.3, .25, .8)]
        hd = s.joint('Head', (.62, .62, .08), 'Hog'); s.look(hd, 5.0, 40, 12); ball(s, (.62, .68, .10), (.115, .105, .11), 'hog', n=12, k=7, bone=hd); s.tube([(.62, .66, .18), (.62, .65, .28)], [.055, .018], 'hog', n=8, bone=hd); ball(s, (.62, .652, .29), .019, 'nose', n=7, k=5, bone=hd); [ball(s, (.62 + q_ * .045, .705, .185), .014, 'ink', n=6, k=4, bone=hd) for q_ in (-1, 1)]; turned(s, [(.20, .755), (.205, .765), (.11, .775), (.095, .85), (0, .865)], 'straw' if 'straw' in s.paints else 'rope', (.62, 0, .07), n=13, bone=hd); s.belt((.62, .785, .07), .108, .108, .025, .005, 'red', n=13, bone=hd)
        c = s.joint('Can', (.62, .46, .30), 'Hog'); s.move(c, 3.2, None, rx=[-4, 16, 16, -4]); turned(s, [(.075, .38), (.085, .39), (.085, .52), (.07, .53)], 'steel', (.62, 0, .32), n=11, bone=c); s.tube([(.62, .42, .39), (.62, .50, .52), (.62, .56, .60)], [.018, .014, .014], 'steel', n=6, bone=c); turned(s, [(.012, 0), (.036, .03), (.034, .036), (0, .036)], 'steel', (.62, .555, .59), (52, 0, 0), n=9, bone=c); s.ringtube((.62, .53, .32), .065, .010, 'steel', n=10, k=5, arc=180, bone=c); [s.tube([(.62 + q_ * .13, .56, .14), (.62 + q_ * .12, .47, .24), (.62 + q_ * .075, .46, .32)], [.035, .030, .028], 'hog', n=6, bone=h) for q_ in (-1, 1)]; s.fx('drips', (.62, .28, .68), n=5, spread=.05, rise=.30, near=0)


# ------------------------------------------------------------------ bushes: 0 roses 1 berries, and a nest 2 hydrangeas 3 there's something in this one 4 clipped, with a bow
@prop('Hall', n=5, solid=.75, dens=40)
def Bush(s, i):
    """A bush, a metre and more across: it rustles."""
    (FAIR, GROW, SKY, DOZE, TREE)[i].on(s); c0, c1 = (('#3f8a3a', '#8ac85a'), ('#4a8a34', '#a0cc4a'), ('#3a8a5a', '#90d8a0'), ('#2f6a3a', '#6aa84a'), ('#56a03a', '#b8e06a'))[i]; s.paint('lf', 'leaves', C(c0), color2=C(c1), size=(.27, .24, .32, .28, .22)[i], wide=(.62, .55, .8, .5, .62)[i], c2_at=.70); s.paint('tp', 'leaf', mixc(c0, c1, .35), color2=C(c1), veins=False); s.crease = 60
    B = {0: ((0, .48, 0, .56), (.48, .36, .16, .42), (-.44, .38, .18, .44), (.05, .34, -.42, .42)), 1: ((0, .55, 0, .60), (.50, .36, -.10, .42), (-.46, .34, .16, .40), (.10, .30, .44, .36)), 2: ((0, .46, 0, .55), (.46, .36, .20, .44), (-.46, .36, .06, .44), (.02, .34, .46, .40)), 3: ((0, .56, -.05, .66), (.55, .38, 0, .44), (-.54, .40, .05, .46), (0, .32, .38, .40)), 4: ((0, .60, 0, .62),)}[i]; J = []; SK = []
    for k, (x, y, z, r) in enumerate(B):
        j = s.joint('Lump%d' % k, (x * .4, 0, z * .4)); J.append(j); s.move(j, 4.2 + .4 * k, None, k * 1.1, rx=[0, 1.6, 0, -1.6], rz=[1.4, 0, -1.4, 0], tall=[1, 1.012, 1, .99]); s.move(j, .5, None, near=2.0, rz=[0, 2.6, 0, -2.6], rx=[1.6, 0, -1.6, 0]); SK.append(clump(s, (x, y, z), r, 'lf', j, i * 9 + k, 0 if i == 4 else 12, 'tp', .90 if i != 4 else 1.0, 1.20, .36))
    [s.tube([(x * .25, 0, z * .25), (x * .7, y * .8, z * .7)], [.05, .03], 'woodt', n=6) for x, y, z, r in B]; on = lambda k, a, u: SK[k](a, u)
    if i == 0:
        s.paint('ros', 'velvet', C('#e83a5a')); s.paint('ros2', 'velvet', C('#ffb0c8'))
        for m in range(17):
            k = m % 4; a = m * 2.4; u = .05 + .85 * ((m * .618) % 1) if k == 0 else -.05 + .75 * ((m * .618) % 1); p = on(k, a, u); d = p - np.array(B[k][:3]); d /= np.linalg.norm(d); mt = 'ros' if m % 3 else 'ros2'; ball(s, p + d * .015, .062, mt, n=9, k=6, bone=J[k]); fan(s, p + d * .035, .088, 5, mt, None, d, J[k], cup=.5, core=0, back=True)
        s.fx('bees', (0, 1.1, 0), n=3, spread=.7, rise=.25)
    elif i == 1:
        s.paint('ber', 'glaze', C('#d8283a')); [[ball(s, on(m % 4, m * 2.4, .1 + .6 * ((m * .618) % 1)) + np.array(o), .036, 'ber', n=7, k=5, bone=J[m % 4]) for o in ((0, 0, 0), (.045, -.03, .01), (-.02, -.045, .03))] for m in range(14)]; s.paint('nst', 'straw', C('#b88a4a')); p = np.array([0, 1.02, .05]); turned(s, [(.05, 0), (.17, .03), (.20, .10), (.17, .13), (.12, .07), (0, .05)], 'nst', p, n=13, bone=J[0]); s.paint('egg', 'glaze', C('#9ae0e8')); fur(s, 'rob', '#8a6a4a'); s.paint('robr', 'velvet', C('#e8602a')); s.paint('beak', 'glaze', C('#ffb040'))
        [ball(s, p + [x, .10, z], (.040, .052, .040), 'egg', n=8, k=6, bone=J[0]) for x, z in ((.05, .03), (-.045, .045))]; b = s.joint('Robin', p + [0, .08, -.05], J[0]); hop(s, b, 4.2, .05, 8); ball(s, p + [0, .16, -.05], (.062, .066, .080), 'rob', n=11, k=7, bone=b); ball(s, p + [0, .155, -.015], (.050, .054, .055), 'robr', n=10, k=6, bone=b); ball(s, p + [0, .235, -.02], .048, 'rob', n=10, k=6, bone=b); s.tube([p + [0, .232, .022], p + [0, .226, .058]], [.012, .002], 'beak', n=4, bone=b); [ball(s, p + [q_ * .030, .245, .014], .008, 'ink', n=5, k=4, bone=b) for q_ in (-1, 1)]; petal(s, p + [0, .16, -.11], p + [0, .19, -.22], .05, 'rob', b); s.fx('notes', p + [0, .36, 0], 'Robin', n=1, near=5.0)
    elif i == 2:
        for m in range(13):
            k = m % 4; p = on(k, m * 2.4, .10 + .75 * ((m * .618) % 1)); c = ('#6a9af0', '#a08af0', '#8ad0f8')[m % 3]; nm = 'hy%d' % (m % 3); s.paint(nm, 'foliage', C(c), color2=lt(c, .55), freq=26.); ball(s, p, (.155, .135, .155), nm, n=11, k=7, bone=J[k])
        s.fx('moths', (0, 1.0, 0), n=3, spread=.7, rise=.25, colour='#c8e0ff')
    elif i == 3:                                                        # two eyes, and when you come up close they go
        s.paint('hole', 'plain', C('#0c1810')); s.paint('ey', 'glow', C('#ffd840'), glow=.85); p = SK[3](0, .42); ball(s, p, (.23, .12, .06), 'hole', n=13, k=6, bone=J[3])
        with s.at(bone=J[3]):
            eyes(s, p + [0, .01, .03], .19, .060, '#ffc820', 'hole', parent=J[3], every=3.7, name='Eye')
        s.fx('what', (0, 1.25, .1), near=2.6); s.fx('leaves', (0, .8, 0), n=4, spread=.6, rise=.6, near=2.2)
    else:
        turned(s, [(.36, 0), (.40, .05), (.32, .12), (.26, .14)], 'stone', n=15); s.belt((0, .60, 0), .625, .625, .10, .014, 'cloth', n=22, bone=J[0]); [layers(s, sized(loop([(0, 0), (.55, .40), (1.0, .32), (.98, -.30), (.5, -.34)], 2), q_ * .27, .27), [(.01, -.02), (0, 0), (.01, .02)], 'cloth', (0, .60, .655), (0, q_ * -12, 0), bone=J[0]) for q_ in (-1, 1)]; ball(s, (0, .60, .665), (.055, .060, .045), 'cloth', n=9, k=6, bone=J[0]); b = s.joint('Ends', (0, .57, .66), J[0]); s.move(b, 2.4, None, rx=[0, 8, 0, -4]); [board(s, [(-.045, 0), (.045, 0), (.06, -.30), (0, -.25), (-.06, -.30)], .012, 'cloth', (q_ * .055, .585, .665), (6, 0, q_ * 12), bevel=.003, bone=b) for q_ in (-1, 1)]; s.fx('sparkle', (0, .7, 0), n=3, spread=.6, rise=.5)


# ------------------------------------------------------------------ stones: 0 ferns and a snail 1 one that's asleep 2 a lizard's 3 carved, a long time ago
@prop('Hall', n=4, solid=.8, dens=42)
def Rock(s, i):
    """A stone with some moss on it, and whoever has the use of it."""
    (GROW, DOZE, FOX, SKY)[i].on(s); s.paint('stn', 'stone', C(('#a8a4b8', '#b0a8b0', '#c0a890', '#9a9ab8')[i]), crack=2.4, moss=('#6a9a3a', '#7aa84a', '#a0a04a', '#5a9a7a')[i])
    if i == 0:
        boulder(s, (0, .34, 0), (.56, .46, .46), 'stn', 3, 13, 8); boulder(s, (.52, .16, .24), (.26, .22, .24), 'stn', 8, 10, 6); boulder(s, (-.44, .12, .30), (.20, .17, .18), 'stn', 11, 10, 6); fronds(s, (-.40, .10, .10), 7, .52, .11, 'leaf', 'Fern', seed=2); fronds(s, (.30, .06, .40), 6, .40, .09, 'leaf', 'FernB', seed=5); sn = s.joint('Snail', (.05, .78, .10)); s.move(sn, 12.0, None, x=[0, .05, .10, .05]); s.paint('sna', 'velvet', C('#e0c090')); s.paint('snh', 'glaze', C('#5ab0c8'), trims=((.3, .36, C('#ffe8b0')), (.6, .66, C('#ffe8b0'))))
        with s.at((.02, .765, .08), (0, 80, 0), bone=sn):
            s.tube([(0, .01, -.13), (0, .02, 0), (0, .03, .09), (0, .085, .135)], [.01, .032, .032, .028], 'sna', n=7, crease=80); s.tube([(0, .085 + math.sin(t) * (.078 - .010 * t), -.025 + math.cos(t) * (.078 - .010 * t)) for t in np.linspace(-1.6, 5.4, 16)], [(0, .043), (1, .018)], 'snh', n=7, crease=80); [(s.tube([(q_ * .012, .078, .122), (q_ * .026, .155, .16)], .005, 'sna', n=4), ball(s, (q_ * .026, .157, .161), .009, 'ink', n=5, k=4)) for q_ in (-1, 1)]
    elif i == 1:                                                        # it's been here so long that it's dropped off
        b = s.joint('Rock', (0, 0, 0)); s.move(b, 5.0, None, tall=[1, 1.025, 1, .985])
        with s.at(bone=b):
            boulder(s, (0, .42, 0), (.62, .52, .50), 'stn', 21, 14, 9); [ball(s, (q_ * .20, .56, .425), (.115, .060, .060), 'stn', n=10, k=5) for q_ in (-1, 1)]; ball(s, (0, .44, .49), (.085, .10, .085), 'stn', n=10, k=6); s.tube(bend([(-.18, .285, .455), (0, .262, .505), (.18, .285, .455)], 7), .016, 'night', n=5); [s.tube(bend([(q_ * .20 - .10, .545, .478), (q_ * .20, .520, .492), (q_ * .20 + .10, .545, .478)], 6), .010, 'night', n=4) for q_ in (-1, 1)]
        with s.at(bone=b):
            eyes(s, (0, .535, .468), .40, .066, '#4a7ad0', 'stn', parent=b, sleepy=1.0, name='Eye')
        s.paint('mos', 'foliage', C('#6a9a3a'), color2=C('#a0c85a'), freq=16.); [ball(s, (x, y, z), (r, r * .45, r), 'mos', n=10, k=5, bone=b) for x, y, z, r in ((0, .90, -.02, .30), (.26, .83, .08, .16), (-.24, .85, -.10, .17))]; flower(s, (.06, 1.10, 0), .07, 6, 'petal', bone=b); s.tube([(.06, .96, 0), (.06, 1.10, 0)], .008, 'stem', n=4, bone=b); s.fx('zzz', (.30, .9, .3), 'Rock', size=.14, near=-2.6)
    elif i == 2:
        boulder(s, (0, .22, 0), (.62, .27, .50), 'stn', 31, 13, 7); boulder(s, (-.06, .52, -.04), (.44, .20, .38), 'stn', 34, 12, 7); boulder(s, (.04, .755, .0), (.30, .13, .26), 'stn', 39, 11, 6); s.paint('liz', 'glaze', C('#3ab87a'), motif='dots', motif_size=.06, motif_color='#ffe070', motif_w=.26); l = s.joint('Liz', (.02, .88, 0)); breathe(s, l, 2.0, .03)
        with s.at((.02, .90, .02), (0, 35, 0), bone=l):
            s.tube(bend([(-.05, .0, -.12), (.0, .015, 0), (.015, .02, .10)], 6), [(0, .024), (.5, .044), (1, .034)], 'liz', n=9, flat=(1.15, .85), crease=80); [s.tube([(q_ * .03, .01, z), (q_ * .085, .02, z + .025), (q_ * .105, -.025, z + .045)], [.015, .013, .012], 'liz', n=5) for q_ in (-1, 1) for z in (-.07, .06)]; h = s.joint('Head', (.018, .03, .10), 'Liz'); s.look(h, 4.0, 46, 20); ball(s, (.018, .036, .148), (.040, .032, .060), 'liz', n=10, k=6, bone=h); [ball(s, (.018 + q_ * .030, .056, .165), .012, 'ink', n=6, k=4, bone=h) for q_ in (-1, 1)]
            t = s.joint('Tail', (-.05, 0, -.11), 'Liz'); s.move(t, 3.4, None, ry=[0, 12, 0, -14]); s.tube(bend([(-.05, 0, -.11), (-.09, -.01, -.22), (-.03, -.045, -.31), (.06, -.085, -.33)], 9), [(0, .026), (1, .005)], 'liz', n=6, crease=80, bone=t); g = s.joint('Tongue', (.018, .030, .195), 'Head'); s.move(g, 3.0, .5, big=[.05, 1, .05, 1, .05]); s.tube([(.018, .030, .185), (.018, .026, .285)], [.006, .003], 'red', n=4, bone=g)
        tuft(s, (.50, .0, .32), 8, .30, .05, 'leaf', .7, joint='Grass', seed=3)
    else:
        layers(s, loop([(-.34, 0), (.36, 0), (.40, .60), (.30, 1.25), (.04, 1.48), (-.28, 1.30), (-.40, .55)], 2), [(.06, -.17), (0, -.10), (0, .10), (.06, .17)], 'stn', crown=.02, crease=38); boulder(s, (.42, .10, .10), (.22, .15, .20), 'stn', 44, 10, 6); boulder(s, (-.40, .12, -.04), (.24, .17, .22), 'stn', 47, 10, 6); s.paint('run', 'glow', C('#8ae0ff'), hot=C('#ffffff'), glow=.8); r = s.joint('Rune', (0, .80, .17)); s.move(r, 4.0, None, big=[1, 1.04, 1, .97]); s.ringtube((0, .82, .172), .225, .018, 'run', n=22, k=5, bone=r); [s.tube([(x0, y0, .175), (x1, y1, .175)], .015, 'run', n=4, bone=r) for x0, y0, x1, y1 in ((0, .62, 0, 1.02), (0, .92, .13, .80), (0, .92, -.13, .80), (-.10, .68, .10, .68))]; [s.tube([(x, .30 + .03 * k, .172), (x + .05, .40 + .02 * k, .172)], .012, 'run', n=4, bone=r) for k, x in enumerate((-.20, -.09, .03, .14))]; s.fx('halo', (0, .82, .3), 'Rune', size=1.5, alpha=.35, colour='#8ae0ff'); s.fx('runes', (0, .9, 0), n=5, spread=.62, rise=.10); fronds(s, (.30, .04, .28), 6, .36, .09, 'leaf', 'Fern', seed=7)
