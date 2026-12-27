"""Folding screens for Starfall Castle, to stand in the middle of a room and be looked at from both sides (family Hall): one for each kind of room, thirteen altogether, and something's going on in every one of them."""
import math

import numpy as np

from fine import *
from hall_books import READ
from hall_elements import FORGE, GALE
from hall_inn import INN
from hall_kit import *
from hall_market import FAIR
from hall_rows import FERN, FROST, MYTH
from hall_spirits import EVEN, TOMB
from hall_stars import SKY
from hall_upper import CATS, DOZE
from props import prop


def fold(s, n, w, make, a=24, every=7.0, by=3.0):
    """n leaves w wide, hinged one to the next and standing in a zigzag: make(k, width, bone) draws each in its own frame (x across, y up from the floor, z out of its face). The whole of it opens and shuts a little, one leaf after another."""
    A = [a * (1 if k % 2 else -1) for k in range(n)]; P = [np.zeros(3)]
    for k in range(n):
        P.append(P[-1] + np.array([math.cos(math.radians(A[k])) * w, 0, -math.sin(math.radians(A[k])) * w]))
    P = np.array(P) - np.mean(P, 0) * [1, 0, 1]; up = None
    for k in range(n):
        j = s.joint('Fold%d' % k, P[k], up) if k else None; up = j or up
        if k:
            s.move(j, every, None, .2 * k, ry=[0, by * (-1) ** k, 0, -by * (-1) ** k])
        with s.at((P[k] + P[k + 1]) / 2, (0, A[k], 0), bone=j) if j else s.at((P[k] + P[k + 1]) / 2, (0, A[k], 0)):
            make(k, w, j)


def leaf_(s, w, h, wood='woodx', wood2='woody', r=.030, foot=.10, rails=(.10, 1.0), top=None):
    """One leaf's frame: two stiles down to the floor and the rails between them (rails: how high, as shares of h)."""
    [s.tube([(q * (w / 2 - r * .8), 0, 0), (q * (w / 2 - r * .8), h, 0)], r, wood2, n=6) for q in (-1, 1)]; [block(s, (0, h * y, 0), (w - r * 1.4, .055, .040), wood, .010) for y in rails]


def pane(s, w, h, y0, mat, back=None, thick=.018, r=.030):
    """What fills a leaf between its stiles, from y0 up to h."""
    a = w / 2 - r * 1.1; s.mesh([(-a, y0, thick), (a, y0, thick), (a, h, thick), (-a, h, thick)], [(0, 1, 2, 3)], mat, st=[[(0, 0), (1, 0), (1, 1), (0, 1)]], orient=False); s.mesh([(-a, y0, -thick), (a, y0, -thick), (a, h, -thick), (-a, h, -thick)], [(3, 2, 1, 0)], back or mat, st=[[(0, 1), (1, 1), (1, 0), (0, 0)]], orient=False)


def both(z=.020):
    """The two faces of a leaf: (which way it looks, how far out)."""
    return ((0, z), (180, z))


@prop('Hall', n=13, solid=.8, dens=36)
def FoldScreen(s, i):
    """0 the night sky, a moon going across it 1 a rose trellis with a nest in it 2 a dressing screen, somebody's gown thrown over it 3 a cook's, hung with pans 4 storm wire, crackling 5 frosted panes, a chick looking over 6 bones and a web, its owner at home 7 a rug airing, a cat along the top 8 four big cards 9 a serpent in and out of the panels 10 day and night with scales over them 11 a fire screen, a salamander warming both sides 12 travellers' coats and hats."""
    (SKY, FERN, EVEN, INN, GALE, FROST, TOMB, CATS, FAIR, MYTH, EVEN, FORGE, READ)[i].on(s)
    if i == 0:
        s.paint('sk', 'velvet', C('#26306e')); s.paint('sk2', 'velvet', C('#3a2a6a')); s.paint('st', 'glow', C('#fff0b0')); H = 2.05; r = np.random.default_rng(4)

        def make(k, w, b):
            leaf_(s, w, H, 'gold', 'gold', .022, rails=(.08, .55, 1.0)); pane(s, w, H, .16, 'sk' if k % 2 else 'sk2'); [ball(s, (q * w * .47, H + .04, 0), .035, 'gold', n=8, k=5) for q in (-1, 1)]
            for yaw, z in both():
                with s.at((0, 0, 0), (0, yaw, 0)):
                    P = [np.array([r.uniform(-.20, .20) * w / .6, y + r.uniform(-.06, .06), z]) for y in np.linspace(.34, 1.02, 3)] + [np.array([r.uniform(-.20, .20) * w / .6, y, z]) for y in np.linspace(1.26, 1.86, 4)]
                    for m, p in enumerate(P):
                        layers(s, sized(star(1, .36, 4 + m % 2), *([.052 if m % 3 == 0 else .034] * 2)), [(0, -.004), (0, .010)], 'st', p, (0, 0, 20 * m), crown=.010)
                    for g in (P[:3], P[3:]):
                        [s.tube([p, q], .0055, 'gold', n=3) for p, q in zip(g, g[1:])]
            if k == 1:
                j = s.joint('Moon', (0, H, 0), b); s.move(j, 9.0, None, rz=[0, 9, 0, -9]); s.tube([(0, H, 0), (0, H + .16, 0)], .010, 'gold', n=4, bone=j); layers(s, sized(MOON, .13), [(.012, -.018), (0, 0), (.012, .018)], 'glow', (.02, H + .28, 0), (0, 0, -20), bone=j); s.fx('halo', (.02, H + .28, 0), 'Moon', size=.9, alpha=.35, colour='#ffe8a0')
        fold(s, 4, .60, make); s.fx('stars', (.1, 1.5, .1), n=4, spread=.8, rise=.5, size=.07)
    elif i == 1:
        s.paint('rose', 'velvet', C('#e8507a')); s.paint('rose2', 'velvet', C('#ffc0d0')); s.paint('beak', 'glaze', C('#f0a030')); H = 2.0

        def make(k, w, b):
            leaf_(s, w, H, 'woodx', 'woody', .026, rails=(.10, 1.0)); a = w / 2 - .03
            for g in (-1, 1):                    # the lattice
                for m in range(-1, 5):
                    y0, y1 = .20 + .44 * m, .20 + .44 * m + 2 * a * 1.55; lo, hi = max(0, (.20 - y0) / (y1 - y0)), min(1, (H - .02 - y0) / (y1 - y0))
                    if hi - lo > .1:
                        s.tube([(g * (-a + 2 * a * t), y0 + (y1 - y0) * t, .010 * g) for t in (lo, hi)], .011, 'woodx', n=4)
            P = [(math.sin(t * 2.1 + k * 1.7) * a * .8, .02 + H * 1.02 * t / 6, .030 * math.cos(t * 2.1 + k)) for t in np.linspace(0, 6, 15)]; s.tube(P, [(0, .018), (1, .006)], 'stem', n=5)
            for m, t in enumerate(range(2, 15, 2)):
                p = np.array(P[t]); z = 1 if m % 2 else -1; [blade(s, p, p + np.array([math.cos(q) * .11, math.sin(q) * .11, z * .035]), .075, 'leaf', .15, n=2) for q in (.5 + m, 2.6 + m)]; m % 2 == k % 2 and (s.tube([p, p + [0, .02, z * .052]], [.007, .016], 'stem', n=4), flower(s, p + [0, .02, z * .045], .068, 6, 'rose' if (m + k) % 3 else 'rose2', 'rose2' if (m + k) % 3 else 'gold', (0, .2, z), cup=.45, layers_=1))
            if k == 2:
                with s.at((0, H + .02, 0)):
                    s.lathe([(.06, -.01), (.13, .03), (.155, .09), (.13, .095), (.09, .05), (0, .04)], 'straw', n=9, crease=40); bird(s, (0, .040, 0), .065, 'cloth2', name='Wren', tail=.8)
        fold(s, 4, .60, make); s.fx('petals', (0, 1.8, .1), n=4, spread=.9, rise=1.4, colour='#ff9ab8')
    elif i == 2:
        s.paint('gown', 'velvet', C('#5a4ad0'), motif='star', motif_size=.14, motif_color='#ffe8a0'); s.paint('boa', 'velvet', C('#ff7ab0'), freq=9.); H = 1.95; top = lambda w: loop([(-w / 2 + .03, -.02), (w / 2 - .03, -.02), (w / 2 - .03, .10), (w * .28, .15), (0, .30), (-w * .28, .15), (-w / 2 + .03, .10)], 2)

        def make(k, w, b):
            leaf_(s, w, H, 'gold', 'gold', .022, rails=(.09, 1.0)); layers(s, sized(oval(1, 1, 12, power=6), w / 2 - .035, (H - .24) / 2, (0, (H + .16) / 2)), [(.03, -.030), (0, -.012), (0, .012), (.03, .030)], 'cloth2' if k % 2 else 'cloth', crown=.012, sink=.012); layers(s, top(w), [(.012, -.018), (0, -.006), (0, .006), (.012, .018)], 'gold', (0, H + .02, 0))
            for yaw, z in both(.034):
                with s.at((0, 0, 0), (0, yaw, 0)):
                    [layers(s, sized(oval(1, 1, 10), .030), [(0, -.012), (.006, .008)], 'gold', (x, y, z + .004)) for x, y in ((0, .50), (-.12, .86), (.12, .86), (0, 1.22), (-.12, 1.58), (.12, 1.58))]
            if k == 0:                           # a gown over the top, its sleeves hanging free
                [s.sheet(lambda u, v, g=g: np.array([(u - .5) * (.40 + .10 * v), H + .055 - 1.02 * v * (1 - .04 * math.cos(u * 9)), g * (.045 + .035 * math.sin(u * 14) * v + .02 * v)]), 6, 4, .012, 'gown', crease=70) for g in (-1, 1)]; s.sheet(lambda u, v: np.array([(u - .5) * .40, H + .050 + .035 * math.sin(v * math.pi), (v - .5) * .11]), 4, 3, .012, 'gown', crease=70)
                for q in (-1, 1):
                    j = s.joint('Sleeve%d' % (q > 0), (q * .15, H + .04, .05), b); s.move(j, 3.4 + .4 * q, None, rz=[0, 5 * q, 0, -4 * q], rx=[2, 0, -2, 0]); s.tube([(q * .15, H + .03, .055), (q * .23, H - .22, .085), (q * .25, H - .52, .095)], [.045, .060, .085], 'gown', n=6, bone=j, crease=60)
            elif k == 2:
                c = [(-.24 + .06 * m, H + .06 + .02 * (m % 2) - (.02 * m) ** 2, .04 * math.sin(m)) for m in range(8)] + [(.21, H - .14 - .13 * m, .06 + .02 * (m % 2)) for m in range(6)]; [ball(s, p, .055 + .008 * (m % 2), 'boa', n=6, k=4) for m, p in enumerate(c)]
            elif k == 1:
                hat(s, (0, H + .27, 0), .15, .30, 'accent', 'gold', bend_=.45)
        fold(s, 3, .74, make, 26); s.fx('sparkle', (-.6, 1.5, .1), n=4, spread=.4, rise=.5)
    elif i == 3:
        s.paint('slate', 'plain', C('#2c3a40'), brush=.2); s.paint('chalk', 'plain', C('#f4f0e4')); s.paint('garlic', 'glaze', C('#f8efe0')); H = 1.95

        def make(k, w, b):
            leaf_(s, w, H, 'woodx', 'woody', .030, rails=(.09, .52, 1.0)); pane(s, w, .98, .18, 'planky', 'planky'); [block(s, (0, H * .985, z), (w - .05, .045, .030), 'woodx', .008) for z in (-.045, .045)]
            for yaw, z in both(.052):
                with s.at((0, 0, 0), (0, yaw, 0)):
                    if (k + (yaw > 0)) % 2 == 0:             # the day's dishes, in chalk
                        board(s, sized(oval(1, 1, 12, power=8), w * .40, .36), .030, 'woodt', (0, 1.44, -.020)); board(s, sized(oval(1, 1, 12, power=8), w * .355, .315), .012, 'slate', (0, 1.44, .000)); [s.stamp(('fish', 'steam', 'leaf', 'drop')[(k + yaw // 180) % 4], (0, 1.56, .008), .17, '#f4f0e4', only='slate'), [s.tube([(-w * .26, y, .009), (w * (.26 - .1 * (m % 2)), y + .006, .009)], .0055, 'chalk', n=3) for m, y in enumerate((1.36, 1.29, 1.22))]]; [s.tube([(q * .10, 1.92, -.006), (q * .10, 1.77, -.014)], .006, 'iron', n=3) for q in (-1, 1)]
                    else:                        # pans and ladles, that knock together
                        for m, x in enumerate((-.17, 0, .17)):
                            j = s.joint('Pan%d%d%d' % (k, yaw > 0, m), (x * w / .6, H * .985, z), b); s.move(j, 3.0 + .37 * m + .2 * k, None, m, rz=[0, 5, 0, -5]); s.move(j, 1.4, 1.0, .1 * m, near=1.8, rz=[0, 16, -12, 7, 0]); x = x * w / .6
                            if m == 1:
                                s.tube([(x, H * .985, z), (x, 1.56, z + .004)], .009, 'iron', n=4, bone=j); layers(s, sized(oval(1, 1, 12), .115), [(.012, -.010), (0, .012), (.008, .030)], 'copper', (x, 1.45, z), back='iron', sink=-.012, bone=j)
                            else:
                                s.tube([(x, H * .985, z), (x, 1.42, z)], .008, 'steel', n=4, bone=j); ball(s, (x, 1.38, z + .012), (.048, .040, .040), 'steel', n=8, k=4, bone=j)
            if k == 1:
                [ball(s, (.21 - .012 * (m % 2) * 2, 1.80 - .085 * m, .055 + .02 * ((m + 1) % 2)), .036, 'garlic', n=6, k=4) for m in range(6)]; s.tube([(.21, H * .985, .05), (.205, 1.36, .058)], .010, 'straw', n=4)
        fold(s, 3, .72, make, 26); s.fx('steam', (0, 1.98, 0), n=2, spread=.4, size=.10)
    elif i == 4:
        s.paint('spark', 'glow', C('#c8b0ff'), hot=C('#ffffff')); H = 2.0; r = np.random.default_rng(9)

        def make(k, w, b):
            leaf_(s, w, H, 'copper', 'copper', .024, rails=(.08, .5, 1.0)); a = w / 2 - .05
            for q in (-1, 1):                    # insulators up both stiles, a wire back and forth between them
                [turned(s, [(.030, 0), (.044, .012), (.044, .030), (.026, .040), (.026, .052)], 'china', (q * (w / 2 - .024), y, 0), n=8) for y in np.arange(.26 + .12 * (q > 0), H - .1, .24)]
            P = [((-1) ** m * a, .30 + .12 * m, 0) for m in range(14)]; s.tube(P, .0075, 'gold', n=3); turned(s, [(.016, 0), (.016, .10), (.040, .12), (.060, .155), (.040, .19), (0, .20)], 'copper', (0, H, 0), n=9)
            c = s.joint('Dial%d' % k, (0, H * .5 + .0, .0), b); s.move(c, 5.0 + k, None, rz=[0, 120, 80, 240, 200, 360]); layers(s, sized(oval(1, 1, 14), .105), [(.01, -.026), (0, -.014), (0, .014), (.01, .026)], 'gold', (0, H * .5, 0)); layers(s, sized(oval(1, 1, 14), .085), [(0, -.030), (0, .030)], 'white', (0, H * .5, 0)); [s.mesh([(-.008, H * .5, g * .034), (.008, H * .5, g * .034), (0, H * .5 + .075, g * .034)], [(0, 1, 2), (2, 1, 0)], 'red', orient=False, bone=c) for g in (-1, 1)]; ball(s, (0, H * .5, 0), (.014, .014, .038), 'ink', n=6, k=3, bone=c)
            s.fx('bolts', (0, H + .17, 0), n=2, size=.22, spread=.16, life=.5 + .1 * k)
        fold(s, 4, .58, make); s.fx('halo', (0, 1.2, 0), size=2.2, alpha=.16, colour='#a890ff')
    elif i == 5:
        s.paint('pane2', 'glass', C('#bfe8ff'), glow=.35); s.paint('chick', 'velvet', C('#8a94a8')); s.paint('fishy', 'glaze', C('#ff9a5a')); H = 1.95; r = np.random.default_rng(3)

        def make(k, w, b):
            leaf_(s, w, H, 'pale' + 'x', 'pale' + 'y', .030, rails=(.09, .54, 1.0)); a = w / 2 - .034
            for y0, y1 in ((.19, 1.03), (1.08, H - .02)):
                m = (y0 + y1) / 2; layers(s, [(-a, y0), (a, y0), (a, y1), (-a, y1)], [(.02, -.028), (0, -.010), (0, .010), (.02, .028)], 'pane2')
            for m, x in enumerate(np.linspace(-a, a, 7)):    # icicles off the rail, a drift along it
                l = r.uniform(.09, .24); s.tube([(x, H - .02, .028 * (-1) ** m), (x, H - .02 - l, .024 * (-1) ** m)], [(0, .020), (1, .001)], 'pane2', n=4)
            s.tube([(-w * .46, H + .030, 0), (-w * .1, H + .052, 0), (w * .2, H + .040, 0), (w * .46, H + .055, 0)], [.040, .058, .045, .052], 'white', n=6)
            if k != 1:
                f = s.joint('Fish%d' % k, (0, .62, .032), b); s.move(f, 4.0 + k, None, y=[0, .05, 0, -.03], rz=[0, 7, 0, -7]); [layers(s, sized([(-1.0, 0), (-1.5, .42), (-1.45, -.42)][::-1] + [(-.4, -.42), (.5, -.36), (1, 0), (.5, .36), (-.4, .42)], .10), [(.01, 0), (0, .006), (.012, .012)], 'fishy', (0, .62, .026 if g > 0 else -.026), (0, 0 if g > 0 else 180, 0), bone=f) for g in (1, -1)]
            else:                                # somebody's standing on something behind it
                j = s.joint('Chick', (0, H + .02, 0), b); s.move(j, 6.5, None, y=[0, 0, -.16, -.16, 0, 0], ry=[0, 20, 20, -20, -20, 0]); s.look(j, 6, 40, 10); ball(s, (0, H + .10, 0), (.115, .145, .105), 'chick', n=10, k=6, bone=j); ball(s, (0, H + .13, .055), (.088, .085, .065), 'white', n=9, k=5, bone=j); s.tube([(0, H + .115, .105), (0, H + .105, .165)], [(0, .026), (1, .003)], 'nose', n=5, bone=j)
                with s.at((0, 0, 0), bone=j):
                    eyes(s, (0, H + .155, .096), .085, .022, '#3a2a2a', 'white', parent='Chick', every=3.4)
        fold(s, 3, .72, make, 26); s.fx('snow', (0, 1.9, .1), n=7, spread=1.0, rise=1.6)
    elif i == 6:
        s.paint('bone', 'plain', C('#efe6d0')); s.paint('web', 'plain', C('#d8d4e8')); s.paint('spid', 'velvet', C('#3a2a5a')); H = 1.95; knob = lambda p, r: [ball(s, np.array(p) + [q * r * .55, 0, 0], r * .72, 'bone', n=7, k=4) for q in (-1, 1)]

        def make(k, w, b):
            a = w / 2 - .035
            for q in (-1, 1):
                for y0, y1 in ((.03, .98), (1.02, H)):
                    s.tube([(q * a, y0, 0), (q * a, (y0 + y1) / 2, 0), (q * a, y1, 0)], [.034, .022, .034], 'bone', n=6); knob((q * a, y0 + .01, 0), .040); knob((q * a, y1 - .01, 0), .040)
            for y in (.16, H - .05):
                s.tube([(-a, y, 0), (0, y, 0), (a, y, 0)], [.030, .020, .030], 'bone', n=6)
            c = np.array([.05 * (-1) ** k, 1.02 + .08 * k, 0]); R = [np.array([x, y, 0]) for x, y in ((-a, .20), (0, .17), (a, .20), (a, .95), (a, 1.85), (.05, H - .07), (-a, 1.85), (-a, 1.05))]; [s.tube([c, p], .0042, 'web', n=3) for p in R]
            for t in (.28, .52, .76):
                s.tube([c + (p - c) * t for p in R + R[:1]], .0036, 'web', n=3, cap0=False, cap1=False)
            if k == 1:
                j = s.joint('Spider', (0, H - .05, .03), b); s.move(j, 8.0, None, y=[0, -.10, -.55, -.62, -.60, -.12, 0], ry=[0, 0, 40, -30, 20, 0, 0]); s.tube([(0, H - .05, .04), (0, H - .42, .05)], .0036, 'web', n=3, bone=j); ball(s, (0, H - .50, .05), (.066, .080, .062), 'spid', n=9, k=6, bone=j); ball(s, (0, H - .595, .062), .044, 'spid', n=8, k=5, bone=j)
                [s.tube([(q * .03, H - .53 - .02 * m, .06), (q * (.13 + .02 * m), H - .43 - .05 * m, .07), (q * (.15 + .015 * m), H - .62 - .05 * m, .07)], .008, 'spid', n=3, bone=j) for q in (-1, 1) for m in range(4)]; [ball(s, (q * .017, H - .600, .102), .012, 'glow', n=5, k=3, bone=j) for q in (-1, 1)]
            else:                                # a skull that keeps watch each side
                j = s.joint('Skull%d' % k, (0, H - .03, 0), b); s.look(j, 6, 34, 14); ball(s, (0, H + .075, 0), (.085, .082, .095), 'bone', n=10, k=6, bone=j); block(s, (0, H + .005, .045), (.085, .050, .07), 'bone', .014, bone=j); [ball(s, (q * .036, H + .078, .078), (.024, .026, .020), 'ink', n=6, k=4, bone=j) for q in (-1, 1)]; [ball(s, (q * .036, H + .078, .092), .010, 'glow', n=5, k=3, bone=j) for q in (-1, 1)]
        fold(s, 3, .70, make, 26); s.fx('wisps', (0, 1.9, 0), n=3, spread=.7, rise=.5, size=.12)
    elif i == 7:
        H = 1.75; s.paint('q0', 'velvet', C('#e8707a')); s.paint('q1', 'velvet', C('#ffd880')); s.paint('q2', 'velvet', C('#7ab0d8')); s.paint('q3', 'velvet', C('#8ac078')); s.paint('q4', 'velvet', C('#c09ae0'))

        def make(k, w, b):
            leaf_(s, w, H, 'woodx', 'woody', .030, rails=(.12, 1.0))
            for g in (-1, 1):                    # the quilt over the rail, squares of whatever there was
                N, M = 3, 4; a = w / 2 - .02; f = lambda u, v, g=g: np.array([(u - .5) * 2 * a, H + .026 - (H - .42) * v, g * (.030 + .018 * math.sin(u * 11 + k) * v)])
                for x in range(N):
                    for y in range(M):
                        V = [f((x + p) / N, (y + q) / M) for p, q in ((0, 0), (1, 0), (1, 1), (0, 1))]; m = 'q%d' % ((x * 2 + y * 3 + k + (g > 0)) % 5); s.mesh(V, [(0, 3, 2, 1) if g > 0 else (0, 1, 2, 3), (1, 2, 3, 0) if g > 0 else (3, 2, 1, 0)], m, orient=False)
                [tassel(s, f(u, 1) + [0, .006, 0], .09, 'trim') for u in np.linspace(.03, .97, 5)]
            s.mesh([(-w / 2 + .02, H + .026, -.030), (w / 2 - .02, H + .026, -.030), (w / 2 - .02, H + .026, .030), (-w / 2 + .02, H + .026, .030)], [(3, 2, 1, 0)], 'q0', orient=False)
            if k == 1:
                fur(s, 'cat', '#e09a50', freq=10.); j = s.joint('Cat', (0, H + .04, 0), b); breathe(s, j, 3.8, .05); s.tube([(-.24, H + .095, 0), (-.10, H + .125, 0), (.08, H + .125, 0), (.20, H + .10, 0)], [.055, .085, .080, .050], 'cat', n=8, bone=j, crease=80); ball(s, (.27, H + .125, .01), (.075, .065, .068), 'cat', n=10, k=6, bone=j); [s.tube([(.255 + .02 * q, H + .175, .035 * q), (.262 + .02 * q, H + .225, .045 * q)], [(0, .024), (1, .002)], 'cat', n=4, bone=j) for q in (-1, 1)]; [s.tube([(x, H + .09, z), (x + .01, H - .06, z * 1.7), (x + .02, H - .13, z * 1.6)], [.030, .024, .026], 'cat', n=5, bone=j) for x, z in ((.14, .05), (-.14, -.05))]
                t = s.joint('Tail', (-.27, H + .08, 0), 'Cat'); s.move(t, 4.4, None, rx=[0, 16, 0, -16]); s.tube([(-.25, H + .09, 0), (-.32, H + .02, .03), (-.33, H - .16, .06), (-.28, H - .28, .07)], [.024, .023, .020, .014], 'cat', n=6, bone=t); s.fx('zzz', (.30, H + .22, .02), n=2)
        fold(s, 3, .74, make, 24)
    elif i == 8:
        s.paint('card', 'paper', C('#fff8e8')); s.paint('cback', 'velvet', C('#c83a4a'), motif='star', motif_size=.10, motif_color='#ffd870'); s.paint('suitr', 'glaze', C('#e0304a')); s.paint('suitk', 'glaze', C('#2a2436')); H = 1.86; S = (HEART, SPADE, DIAMOND, CLUB)

        def make(k, w, b):
            m = 'suitr' if k % 2 == 0 else 'suitk'; a = w / 2 - .012; O = oval(a, .84, 16, (0, 1.00), power=7); layers(s, O, [(.008, -.016), (0, -.008), (0, .008), (.008, .016)], 'gold', front='card', back='cback'); layers(s, sized(S[k], .150), [(.006, 0), (0, .006), (.010, .020)], m, (0, 1.02, .016), crown=.010); [layers(s, sized(S[k], .048), [(0, 0), (.004, .010)], m, (q * (a - .085), 1.00 + q * .66, .016), (0, 0, 0 if q < 0 else 180)) for q in (-1, 1)]
            layers(s, sized(star(1, .5, 8), .16), [(.006, 0), (0, .008), (.01, .018)], 'gold', (0, 1.00, -.016), (0, 180, 0))
            for q in (-1, 1):                    # shoes, and gloves on its hips
                ball(s, (q * .11, .055, .030), (.062, .050, .100), m, n=8, k=5); s.tube([(q * .11, .07, 0), (q * .11, .19, 0)], .020, 'ink', n=5)
                j = s.joint('Arm%d%d' % (k, q > 0), (q * (a - .01), 1.20, 0), b); s.move(j, 2.8 + .3 * k, None, .2 * (q > 0), rz=[0, 7 * q, 0, -5 * q])
                if k in (0, 3) and q == (-1 if k == 0 else 1):
                    s.tube([(q * (a - .01), 1.20, 0), (q * (a + .13), 1.13, .03), (q * (a + .06), .98, .05)], .017, 'ink', n=5, bone=j); ball(s, (q * (a + .04), .975, .05), (.042, .036, .036), 'white', n=7, k=4, bone=j)
            layers(s, sized(CROWN, .085), [(.004, -.022), (0, 0), (.004, .022)], 'gold', (0, H + .045, 0))
        fold(s, 4, .62, make, 22, 6.0, 4.0); s.fx('hearts', (-.9, 1.7, .1), n=2, spread=.2); s.fx('sparkle', (0, 1.0, 0), n=4, spread=.9, rise=.8)
    elif i == 9:
        s.paint('scale', 'scales', C('#3a9a6a'), color2=C('#b8e070')); s.paint('belly', 'velvet', C('#ffe8a0')); s.paint('pic', 'velvet', C('#c8603a')); s.paint('pic2', 'velvet', C('#6a3a8a')); H = 1.95; w_ = .70

        def make(k, w, b):
            leaf_(s, w, H, 'woodx', 'woody', .032, rails=(.09, 1.0)); pane(s, w, H, .18, 'pic' if k % 2 else 'pic2', 'pic2' if k % 2 else 'pic')
            for yaw, z in both():
                with s.at((0, 0, 0), (0, yaw, 0)):
                    n = (k + yaw // 180) % 3; O = (sized(oval(1, 1, 14), .11), sized(MOON, .12), sized(star(1, .55, 9), .13))[n]; layers(s, O, [(0, -.004), (.006, .012)], 'gold', (0, 1.66, z)); [s.tube([(-w * .36, y, z), (-w * .12, y + .05, z), (w * .12, y - .05, z), (w * .36, y, z)], .010, 'gold', n=3) for y in (.36, .46)]
            for y in (.80, 1.24):                # where it's gone through
                [layers(s, sized(star(1, .62, 7), .125), [(0, -.003), (.004, .008)], 'ink', (0, y, g * .019), (0, 0 if g > 0 else 180, 0)) for g in (-1, 1)]
            c = [(0, .80, -.30 if k % 2 else .30), (0, 1.24, 0)]
            P = bend([(0, .80, 0), (.0, .84, .16), (.0, 1.02, .24), (0, 1.20, .16), (0, 1.24, 0)], 7) if k % 2 == 0 else bend([(0, .80, 0), (0, .84, -.16), (0, 1.02, -.24), (0, 1.20, -.16), (0, 1.24, 0)], 7); s.tube(P, .078, 'scale', n=8, crease=80)
            if k == 2:                           # its head comes round the end
                j = s.joint('Head', (0, 1.24, 0), b); s.move(j, 6.0, None, ry=[0, 12, 0, -12], rx=[3, 0, -3, 0]); s.look(j, 5, 36, 16); e = [(0, 1.24, 0), (0, 1.30, .16), (0, 1.46, .26), (0, 1.56, .36)]; s.tube(bend(e, 6), [(0, .078), (.7, .070), (1, .066)], 'scale', n=8, bone=j, crease=80); ball(s, (0, 1.585, .43), (.092, .072, .135), 'scale', n=10, k=6, bone=j); ball(s, (0, 1.555, .46), (.076, .044, .118), 'belly', n=9, k=5, bone=j); [s.tube([(q * .045, 1.64, .36), (q * .075, 1.75, .30)], [(0, .018), (1, .002)], 'gold', n=5, bone=j) for q in (-1, 1)]
                with s.at((0, 0, 0), bone=j):
                    eyes(s, (0, 1.625, .485), .105, .028, '#e8b030', 'scale', parent='Head', every=4.0)
                    t = s.joint('Tongue', (0, 1.555, .55), 'Head'); s.move(t, 2.8, .5, z=[-.05, .03, .0, .03, -.05]); s.tube([(0, 1.556, .53), (0, 1.552, .64)], .006, 'red', n=3, bone=t); [s.tube([(0, 1.552, .635), (q * .02, 1.556, .675)], .005, 'red', n=3, bone=t) for q in (-1, 1)]
            elif k == 0:
                j = s.joint('TailEnd', (0, .80, 0), b); s.move(j, 3.4, None, rx=[0, 8, 0, -8]); s.tube(bend([(0, .80, .02), (.0, .74, -.18), (.0, .56, -.27), (0, .36, -.20)], 6), [(0, .076), (.6, .046), (1, .006)], 'scale', n=7, bone=j, crease=80)
        fold(s, 3, w_, make, 24, 8.0, 2.0); s.fx('letters', (.6, 1.9, 0), n=4, spread=.5, size=.07)
    elif i == 10:
        s.paint('day', 'velvet', C('#ffd880'), motif='sun', motif_size=.17, motif_color='#ff9a4a') if False else s.paint('day', 'velvet', C('#ffd078')); s.paint('nite', 'velvet', C('#3a3a86')); s.paint('beam', 'gilt', C('#ffc850')); H = 1.9

        def make(k, w, b):
            leaf_(s, w, H, 'gold', 'gold', .026, rails=(.09, 1.0)); pane(s, w, H, .18, 'day' if k == 0 else 'nite', 'nite' if k == 0 else 'day')
            for yaw, z in both():
                with s.at((0, 0, 0), (0, yaw, 0)):
                    if (k == 0) == (yaw == 0):
                        c = s.joint('Sun%d' % k, (0, 1.15, z), b); s.move(c, 20.0, None, rz=[0, 360]) if yaw == 0 else s.move(c, 20.0, None, rz=[0, -360]); layers(s, sized(star(1, .66, 12), .25), [(0, 0), (0, .010), (.012, .022)], 'gold', (0, 1.15, z - .004), bone=c); layers(s, sized(oval(1, 1, 14), .13), [(0, .010), (.012, .036)], 'glow', (0, 1.15, z), crown=.014); [ball(s, (q * .045, 1.17, z + .046), (.010, .018, .008), 'ink', n=5, k=3) for q in (-1, 1)]; s.tube([(-.05, 1.10, z + .044), (0, 1.080, z + .048), (.05, 1.10, z + .044)], .006, 'ink', n=3)
                    else:
                        layers(s, sized(MOON, .21), [(.006, 0), (0, .010), (.014, .030)], 'glow', (.02, 1.15, z), (0, 0, -20)); [layers(s, sized(star(1, .4), q), [(0, 0), (.003, .010)], 'gold', (x, y, z)) for x, y, q in ((-.16, 1.52, .040), (.18, 1.62, .030), (.16, .72, .038), (-.17, .60, .030))]
            if k == 0:                           # the scales, on the hinge between the two
                x = w / 2; s.tube([(x, H - .02, 0), (x, H + .40, 0)], [.024, .014], 'beam', n=6); ball(s, (x, H + .42, 0), .030, 'beam', n=8, k=5); j = s.joint('Beam', (x, H + .36, 0), b); s.move(j, 6.0, None, rz=[0, 8, 3, -8, -3]); s.tube([(x - .40, H + .34, 0), (x, H + .38, 0), (x + .40, H + .34, 0)], [.012, .018, .012], 'beam', n=5, bone=j)
                for q in (-1, 1):
                    p = s.joint('Dish%d' % (q > 0), (x + q * .39, H + .34, 0), 'Beam'); s.move(p, 6.0, None, rz=[0, -8, -3, 8, 3]); [s.tube([(x + q * .39, H + .34, 0), (x + q * .39 + dx, H + .14, dz)], .0045, 'gold', n=3, bone=p) for dx, dz in ((.085, 0), (-.045, .073), (-.045, -.073))]; turned(s, [(.02, .10), (.07, .115), (.095, .145), (.085, .145), (.04, .128), (0, .122)], 'gold', (x + q * .39, H, 0), n=11, bone=p); (ball(s, (x + q * .39, H + .160, 0), .042, 'glow', n=8, k=5, bone=p) if q < 0 else layers(s, sized(MOON, .055), [(0, -.010), (0, .010)], 'white', (x + q * .39, H + .172, 0), bone=p))
        fold(s, 2, .92, make, 24, 8.0, 3.0); s.fx('dust', (0, 1.5, 0), n=6, spread=.9, rise=.6)
    elif i == 11:
        s.paint('mesh_', 'metal', C('#4a3a40'), motif='check', motif_size=.05, motif_color='#2a2028'); s.paint('sal', 'velvet', C('#ff7a30')); s.paint('hot', 'glow', C('#ffa040'), hot=C('#fff0a0')); H = 1.35

        def make(k, w, b):
            h = H + (.22 if k == 1 else 0); O = [(-w / 2 + .03, .10), (w / 2 - .03, .10), (w / 2 - .03, h - .14), (w * .20, h), (-w * .20, h), (-w / 2 + .03, h - .14)]; layers(s, O, [(0, -.009), (0, .009)], 'mesh_'); P = [(x, y, 0) for x, y in O]; s.tube(P + P[:2], .024, 'copper', n=5, cap0=False, cap1=False); [s.tube([(q * (w / 2 - .06), .12, 0), (q * (w / 2 - .06), .03, .10 * g)], [.020, .026], 'copper', n=5) for q in (-1, 1) for g in (-1, 1)]; [ball(s, (q * (w / 2 - .06), .025, .10 * g), .030, 'gold', n=7, k=4) for q in (-1, 1) for g in (-1, 1)]
            for yaw, z in both(.010):
                with s.at((0, 0, 0), (0, yaw, 0)):
                    layers(s, sized(FLAMES, .16 if k != 1 else .22, .24 if k != 1 else .32), [(0, 0), (.004, .012)], 'copper', (0, .46 if k != 1 else .58, z)); layers(s, sized(FLAMES, .085, .14), [(0, .008), (.004, .022)], 'hot', (0, .40 if k != 1 else .48, z))
            if k == 1:                           # it's gone to lie along the top
                j = s.joint('Sal', (0, h + .02, 0), b); breathe(s, j, 3.2, .06); s.tube(bend([(-.30, h - .08, .05), (-.16, h + .045, .02), (.02, h + .065, 0), (.15, h + .085, .02)], 8), [(0, .006), (.35, .040), (.7, .056), (1, .044)], 'sal', n=7, bone=j, crease=80); c = s.joint('SHead', (.15, h + .085, .02), 'Sal'); s.look(c, 5, 50, 20); s.move(c, 5.4, None, ry=[0, 14, 0, -14]); ball(s, (.215, h + .105, .035), (.070, .046, .060), 'sal', n=9, k=5, bone=c); [ball(s, (.225, h + .145, .035 + q * .036), .018, 'glow', n=6, k=4, bone=c) for q in (-1, 1)]; [ball(s, (-.10 + .07 * m, h + .115, 0), .016, 'hot', n=5, k=3, bone=j) for m in range(4)]; [s.tube([(x, h + .05, .03 * g), (x + .03, h + .01, .075 * g), (x + .02, h - .05, .045 * g)], .014, 'sal', n=4, bone=j) for x in (-.08, .11) for g in (-1, 1)]
        fold(s, 3, .66, make, 26); s.fx('sparks', (0, .9, 0), n=6, spread=.6, rise=1.0); s.fx('halo', (0, .6, 0), size=1.8, alpha=.24, colour='#ff9a50')
    else:
        s.paint('coat', 'velvet', C('#3a6a9a')); s.paint('coat2', 'velvet', C('#a8503a')); s.paint('coat3', 'velvet', C('#5a8a4a')); s.paint('map', 'paper', C('#e8d4a8')); s.paint('sea', 'plain', C('#8ab8c8')); s.paint('route', 'plain', C('#c83a3a')); H = 2.0

        def make(k, w, b):
            leaf_(s, w, H, 'woodx', 'woody', .030, rails=(.09, .86, 1.0)); pane(s, w, H, .18, 'dplanky', 'dplanky'); [ball(s, (q * (w / 2 - .024), H + .04, 0), .040, 'brass', n=8, k=5) for q in (-1, 1)]
            for yaw, z in both(.022):
                with s.at((0, 0, 0), (0, yaw, 0)):
                    g = (k + yaw // 180) % 3
                    if g == 0:                   # where everyone's from
                        board(s, sized(oval(1, 1, 12, power=9), w * .40, .52), .014, 'map', (0, 1.10, z)); [layers(s, sized(oval(1, 1, 9), a_, b_), [(0, 0), (0, .006)], 'sea', (x, y, z + .006), (0, 0, t)) for x, y, a_, b_, t in ((-.12, 1.36, .10, .07, 20), (.10, 1.02, .13, .08, -30), (-.10, .78, .09, .06, 10))]; s.tube([(-.16, .88, z + .016), (.02, .92, z + .016), (.05, 1.20, z + .016), (-.05, 1.28, z + .016), (.14, 1.46, z + .016)], .006, 'route', n=3); [ball(s, (x, y, z + .018), .014, 'red' if m else 'gold', n=6, k=4) for m, (x, y) in enumerate(((.14, 1.46), (-.16, .88), (.05, 1.20)))]
                    else:                        # pegs, and what's on them
                        for m, x in enumerate((-.16, .16)):
                            p = np.array([x * w / .7, 1.72, z]); s.tube([p, p + [0, .02, .075]], .013, 'brass', n=5); ball(s, p + [0, .024, .082], .020, 'brass', n=7, k=4); j = s.joint('Coat%d%d%d' % (k, yaw > 0, m), p + [0, .01, .05], b); s.move(j, 4.6 + .5 * m + .3 * k, None, m, rz=[0, 3, 0, -3])
                            if (m + g) % 2:
                                c = ('coat', 'coat2', 'coat3')[(k + m + yaw // 180) % 3]; s.rings([[(p[0] + a_ * rx, y, z + .055 + b_ * rz) for a_, b_ in oval(1, 1, 8)] for y, rx, rz in ((1.735, .020, .016), (1.68, .080, .036), (1.45, .105, .045), (1.05, .150, .055), (.98, .148, .052))], c, bone=j, crease=60); [s.tube([(p[0] + q * .075, 1.665, z + .055), (p[0] + q * .135, 1.42, z + .07), (p[0] + q * .125, 1.20, z + .085)], [.032, .036, .040], c, n=5, bone=j) for q in (-1, 1)]; [ball(s, (p[0], y, z + .104), .011, 'gold', n=5, k=3, bone=j) for y in (1.52, 1.40, 1.28, 1.16)]
                            else:
                                s.tube([p + [0, .03, .055], p + [0, .035, .085], p + [0, -.04, .07], p + [0, -.30, .055], p + [0, -.74, .050]], [.010, .010, .014, .050, .006], 'accent', n=7, bone=j, crease=50); s.tube([p + [0, -.73, .050], p + [0, -.82, .050]], .006, 'brass', n=4, bone=j)
            if k == 1:
                hat(s, (.0, H + .025, 0), .16, .20, 'coat2', 'gold', bend_=.10, brim=1.1); m = s.joint('Mouse', (0, H + .19, 0), b); s.move(m, 7.0, None, y=[-.10, -.10, .02, .02, .02, -.10], ry=[0, 0, 30, -30, 0, 0])
        fold(s, 3, .74, make, 26); s.fx('letters', (0, 1.6, .1), n=3, spread=.7, size=.07)
