"""What the castle's rooms had a row of, and all of them alike: the theatre's stalls, the library's walls of books, the lanterns in the great tree (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from hall_garden import petal
from hall_books import READ
from hall_stars import SKY
from hall_theatre import PLAY
from props import prop


# ------------------------------------------------------------------ the stalls: 0 a star 1 a moon 2 plum, a mask 3 plum, somebody's brought their mouse
@prop('Hall', n=4, solid=.92, sit=[(-.44, .06, 0, .58), (.44, .06, 0, .58)])
def Stalls(s, i):
    """A seat for two at the Lantern Theatre (2.1 x 1.5 m): buttoned velvet, a gilt shell of a back, a cup in its arm."""
    PLAY.on(s); c = ('#b42040', '#a81c48', '#7a2a86', '#6a2a8a')[i]; tufts = [(x + e * .47, y, .30 - .02, .11) for e in (-1, 1) for x, y in ((-.26, .86), (0, .86), (.26, .86), (-.13, 1.08), (.13, 1.08))]; s.paint('vel', 'velvet', C(c)); s.paint('veb', 'velvet', C(c), tufts=[(x, y, -.21, .12) for x, y, *_ in tufts]); s.paint('vel2', 'velvet', C(c) * .70); s.paint('car', 'oak', C('#5a2a1c'), grain='x')
    B = mirror([(0, .50), (.96, .50), (.98, 1.00), (.88, 1.20), (.70, 1.28), (.55, 1.38), (.34, 1.40), (.18, 1.30), (0, 1.33)]); layers(s, B, [(.02, -.44), (0, -.42), (0, -.34), (.05, -.24), (.09, -.21)], 'veb', crown=.03, back='vel2', crease=50); s.tube([(x, y, -.30) for x, y in B[1:-1]], .034, 'gold', n=7, crease=80); block(s, (0, .27, -.02), (1.92, .34, .80), 'car', .020); block(s, (0, .06, -.02), (1.98, .12, .84), 'darkx', .016); s.tube([(-.95, .43, .385), (.95, .43, .385)], .020, 'gold', n=6)
    for k, q in enumerate((-1, 1)):
        j = s.joint('Seat%d' % k, (q * .44, .44, .02)); s.press(j, .8, .30)
        with s.at(bone=j):
            pillow(s, (q * .44, .515, .03), (.87, .18, .76), 'vel', power=5.0, pipe='trim')
        s.tube([(q * .96, .56, -.36), (q * .97, .70, -.10), (q * .97, .72, .22), (q * .97, .62, .38)], [.10, .105, .11, .085], 'vel', n=10, crease=80); block(s, (q * .97, .34, .02), (.16, .60, .76), 'vel2', .03); ball(s, (q * .97, .625, .405), (.088, .088, .030), 'gold', n=13, k=5); [ball(s, (q * .90 + e * 0, .03, z), (.05, .035, .05), 'gold', n=9, k=5) for e in (0,) for z in (-.34, .32)]
    s.tube([(0, .60, -.24), (0, .66, .10), (0, .62, .30)], [.055, .06, .045], 'vel', n=9, crease=80); block(s, (0, .53, .02), (.09, .16, .62), 'vel2', .02); turned(s, [(.046, .66), (.052, .665), (.052, .69), (.040, .69)], 'gold', (0, 0, .16), n=12); f = s.joint('Crest', (0, 1.36, -.28)); s.move(f, 5.0 + i, None, i, rz=[0, 6, 0, -6]); layers(s, *((sized(star(1, .46), .17, .17), [(.015, -.03), (0, 0), (.02, .035)], 'gold') if i == 0 else (sized(MOON, .15, .15), [(.012, -.03), (0, 0), (.016, .035)], 'gold') if i == 1 else (sized(HEART, .14, .14), [(.015, -.03), (0, 0), (.02, .035)], 'gold')), (0, 1.40, -.27), crown=.02, bone=f)
    if i in (0, 2):                                                     # popcorn, still at it
        s.paint('tub', 'velvet', C('#fff4e4'), motif='stripes', motif_size=.05, motif_color='#e0304a'); s.paint('pop', 'plain', C('#fff0c0'), brush=.3); x = (.44, 0, -.44)[i]; o_ = 'Seat%d' % (x > 0); turned(s, [(.065, .595), (.095, .775), (.100, .775), (.090, .76)], 'tub', (x, 0, -.02), n=13, bone=o_); [ball(s, (x + math.sin(k * 2.4) * .055 * (k > 0), .775 + .02 * (k % 2), -.02 + math.cos(k * 2.4) * .055 * (k > 0)), .032, 'pop', n=6, k=4, bone=o_) for k in range(8)]; s.fx('crumbs', (x, .80, -.02), o_, n=4, spread=.10, rise=.24, size=.05, colour='#fff0c0')
    elif i == 1:                                                        # a pair of opera glasses, forgotten
        [s.tube([(-.44 + q * .035, .618, .06), (-.44 + q * .035, .624, .15)], [.022, .032], 'gold', n=9, bone='Seat0') for q in (-1, 1)]; s.tube([(-.475, .620, .09), (-.405, .620, .09)], .010, 'gold', n=5, bone='Seat0'); s.fx('glints', (-.44, .66, .19), n=2, spread=.04, rise=.12)
    else:
        fur(s, 'mou', '#d8c8d0'); s.paint('ear', 'velvet', C('#ffc0c8')); m = s.joint('Mouse', (.44, .59, -.10), 'Seat1'); breathe(s, m, 3.2, .04); turned(s, [(.075, .585), (.098, .625), (.090, .71), (.055, .775)], 'mou', (.44, 0, -.10), n=11, crease=80, bone=m); head(s, (.44, .755, -.085), .078, 'mou', 'ear', 'round', parent='Mouse', ear=1.5); turned(s, [(.02, .70), (.034, .705), (.042, .755), (.036, .755)], 'gold', (.44, 0, .025), n=8, bone=m); [s.tube([(.44 + q * .075, .70, -.08), (.44 + q * .070, .695, -.02), (.44 + q * .03, .72, .015)], .015, 'mou', n=5, bone=m) for q in (-1, 1)]; s.fx('hearts', (.44, .98, -.05), 'Mouse', n=1, near=2.5)


# ------------------------------------------------------------------ in the great tree
@prop('Hall', fix='ceiling', shade=False)
def LanternCord(s):
    """A metre of cord (drawn out to whatever length it has to be)."""
    SKY.on(s); s.tube([(0, .01, 0), (0, -.5, 0), (0, -1.01, 0)], .012, 'rope', n=5); ball(s, (0, 0, 0), (.035, .008, .035), 'gold', n=9, k=4)


@prop('Hall', n=4, fix='ceiling', shade=False)
def TreeLantern(s, i):
    """A lantern in the great tree, swinging from its ring (at y 0): 0 paper 1 a star 2 a glass bell of moths 3 a birdcage nobody's shut."""
    SKY.on(s); c = ('#ffc860', '#ff9ac8', '#9ad8ff', '#ffe8a0')[i]; s.paint('lit', 'glow', C(c), hot=C('#fffdf0'), glow=.6); s.paint('lit2', 'glow', C(c) * .82, hot=C('#fff4d8'), glow=.5); s.ringtube((0, -.035, 0), .040, .010, 'gold', n=11, k=5); j = s.joint('Swing', (0, -.05, 0)); s.move(j, 3.6 + .4 * i, None, i, rx=[0, 6, 0, -6], rz=[4, 0, -4, 0]); s.tube([(0, -.065, 0), (0, -.16, 0)], .010, 'gold', n=5, bone=j)
    if i == 0:
        P = [(.05, -.14), (.13, -.17)]
        for k in range(6):
            r = (.20, .28, .31, .31, .28, .20)[k]; P += [(r * .92, -.18 - .085 * k), (r, -.222 - .085 * k)]
        turned(s, [(q, y) for q, y in P + [(.13, -.70), (.05, -.73)]][::-1], 'lit', n=15, bone=j, crease=40); [turned(s, [(.14, y), (.15, y + .02), (.09, y + .045), (0, y + .05)], 'cloth', n=13, bone=j) for y in (-.18,)]; turned(s, [(0, -.77), (.08, -.76), (.14, -.72), (.13, -.695)], 'cloth', n=13, bone=j); t = s.joint('Tail', (0, -.76, 0), j); s.move(t, 2.1, None, rz=[0, 14, 0, -14])
        with s.at(bone=t):
            turned(s, [(.004, -.75), (.022, -.79), (.028, -.83), (.016, -.865), (.036, -.95), (.045, -1.12), (0, -1.10)][::-1], 'cloth', n=9)
    elif i == 1:
        layers(s, sized(star(1, .52), .38, .38), [(.10, -.13), (.02, -.07), (0, 0), (.02, .07), (.10, .13)], 'lit', (0, -.50, 0), crown=.05, sink=-.05, bone=j); O = sized(star(1, .52), .40, .40, (0, -.50)); s.tube([(x, y, 0) for x, y in O + O[:1]], .012, 'gold', n=5, bone=j); [ball(s, (x, y, 0), .026, 'gold', n=7, k=5, bone=j) for x, y in O[::2]]; t = s.joint('Tail', (0, -.72, 0), j); s.move(t, 2.1, None, rx=[0, 12, 0, -12])
        [s.tube([(x, -.68 - .02 * (x != 0), 0), (x * 1.4, -1.08 + abs(x) * .6, .02)], [.012, .003], 'trim', n=4, bone=t) for x in (-.07, 0, .07)]
    elif i == 2:
        turned(s, [(.24, -.62), (.27, -.60), (.24, -.45), (.21, -.30), (.13, -.21), (.05, -.18), (.03, -.13), (0, -.12)], 'lit', n=16, bone=j, cap0=False); turned(s, [(0, -.66), (.14, -.655), (.27, -.625), (.285, -.60), (.265, -.585)], 'gold', n=16, bone=j); [s.tube([(math.sin(a) * r, y, math.cos(a) * r) for r, y in ((.275, -.60), (.245, -.45), (.215, -.30), (.135, -.20), (.04, -.15))], .009, 'gold', n=4, bone=j) for a in np.linspace(0, TAU, 7)[:-1]]; ball(s, (0, -.69, 0), .040, 'gold', n=9, k=6, bone=j); s.fx('moths', (0, -.45, 0), 'Swing', n=4, spread=.45, rise=.22, size=.12, colour='#c8e8ff')
    else:
        [s.tube([(math.sin(a) * r, y, math.cos(a) * r) for r, y in ((.24, -.66), (.26, -.48), (.24, -.32), (.14, -.20), (.006, -.14))], .010, 'gold', n=5, bone=j) for a in np.linspace(0, TAU, 11)[:-1]]; [s.ringtube((0, y, 0), r, .012, 'gold', n=20, k=5, rot=(90, 0, 0), bone=j) for y, r in ((-.66, .24), (-.48, .262), (-.32, .24))]; turned(s, [(0, -.71), (.18, -.70), (.26, -.67), (.24, -.655), (0, -.65)], 'gold', n=17, bone=j); d = s.joint('Door', (-.06, -.55, .245), j); s.move(d, 3.0, None, ry=[-70, -86, -72, -60]); s.ringtube((0, -.55, .250), .085, .009, 'gold', n=14, k=5, bone=d); s.tube([(0, -.64, .25), (0, -.46, .25)], .006, 'gold', n=4, bone=d); f = s.joint('Wisp', (0, -.46, 0), j); s.move(f, 1.6, None, tall=[1, 1.12, 1, .92], x=[0, .008, 0, -.008]); s.tube([(0, -.65, 0), (0, -.55, 0)], [.05, .02], 'gold', n=8, bone=j); turned(s, [(.02, -.57), (.075, -.52), (.085, -.45), (.05, -.38), (.015, -.31), (0, -.29)], 'lit', n=10, bone=f)
    s.fx('halo', (0, -.46, 0), 'Swing', size=3.0, alpha=.42, colour=c)


# ------------------------------------------------------------------ walls of books: 0 a ladder, and the mouse who does the shelving 1 the owl's 2 a cat has the third shelf 3 curiosities
@prop('Hall', n=4, solid=.95, dens=27)
def GreatCase(s, i):
    """Five metres of books and nearly seven high, in three bays under one cornice, its back at z 0. Books come out for a look round, and go back."""
    READ.on(s); s.paint('cs', 'oak', C('#7a4a2a'), grain='y'); s.paint('csx', 'oak', C('#7a4a2a'), grain='x'); s.paint('csd', 'oak', C('#4a2a1c'), grain='x'); s.paint('bck', 'oak', C('#3a2018'), planks=3, grain='y'); W, H, D = 5.10, 6.44, .64; bay = W / 3; ys = [.40] + [.42 + .84 * k for k in range(1, 7)]; q = np.random.default_rng(i * 7 + 1)
    s.mesh([(-W / 2, 0, .03), (W / 2, 0, .03), (W / 2, H, .03), (-W / 2, H, .03)], [(0, 1, 2, 3)], 'bck', orient=False); block(s, (0, .20, D / 2 + .02), (W + .10, .40, D + .06), 'csd', .02); [block(s, (x, .41 + (H - .41) / 2, D / 2), (.10, H - .41, D), 'cs', .010) for x in np.linspace(-W / 2 + .05, W / 2 - .05, 4)]
    for y in ys[1:]:
        [block(s, ((k - 1) * (bay - .016), y - .022, D / 2), (bay - .08, .044, D - .03), 'csx', .006) for k in range(3)]
    block(s, (0, H + .03, D / 2 + .02), (W + .14, .12, D + .10), 'csd', .02); block(s, (0, H + .13, D / 2 + .05), (W + .24, .09, D + .18), 'csx', .025); board(s, mirror([(0, 0), (1.05, 0), (.98, .10), (.55, .14), (.30, .30), (0, .34)]), .09, 'csx', (0, H + .16, D * .72), bevel=.02); layers(s, sized(star(1, .46), .12, .12), [(.01, 0), (0, .02), (.015, .045)], 'gold', (0, H + .29, D * .72 + .034), crown=.015)
    for x in np.linspace(-W / 2 + .05, W / 2 - .05, 4):                 # pilasters, fluted, with gilt feet and heads
        s.tube([(x, .46, D + .012), (x, H - .10, D + .012)], .038, 'cs', n=7); [block(s, (x, y, D + .015), (.14, .07, .07), 'gold', .012) for y in (.46, H - .08)]
    G = {0: ((0, 2),), 1: ((1, 3),), 2: ((2, 2),), 3: ((1, 2), (1, 3))}[i]; n = 0        # (what's kept free for somebody)
    for b in range(3):
        x0, x1 = (b - 1) * (bay - .016) - bay / 2 + .06, (b - 1) * (bay - .016) + bay / 2 - .06
        for r, y in enumerate(ys):
            if (b, r) in G and (i != 0):
                continue
            h, x, sd = .76, x0, int(q.integers(1e6)); rr = np.random.default_rng(sd); end = x1 - (.0 if rr.random() < .55 else rr.uniform(.15, .45))
            while x < end - .05:
                w = min(rr.uniform(.055, .125), end - x); t = h * rr.uniform(.55, .90); m = 'b%d' % rr.integers(8); a = rr.uniform(5, 11) if rr.random() < .06 and x + w + .10 < end else 0; w2 = w + (.05 if a else 0); spine(s, (x + w2 / 2, y + t / 2 - .002, D - .09 - rr.uniform(.0, .05)), (w - .006, t, .30), m, (0, 0, a)); x += w2
            if end < x1 - .1:                                           # something else at the end of the row
                kind = int(rr.integers(4)); c = (end + x1) / 2 + .02
                if kind == 0 or x1 - end < .22:
                    [block(s, (c, y + .023 + .051 * k, D - .22), (min(.30, x1 - end - .02), .052, .22), 'b%d' % rr.integers(8), .004, (0, rr.uniform(-6, 6), 0)) for k in range(int(rr.integers(2, 5)))]
                elif kind == 1:
                    turned(s, [(.05, -.004), (.07, .02), (.055, .06), (.10, .16), (.085, .26), (.04, .30), (.05, .34)], ('pot', 'copper', 'accent')[n % 3], (c, y, D - .20), n=11)
                elif kind == 2:
                    turned(s, [(.075, -.004), (.08, .02), (.02, .04), (.02, .08)], 'gold', (c, y, D - .20), n=10); ball(s, (c, y + .18, D - .20), .10, ('accent', 'cloth')[n % 2], n=11, k=7)
                else:
                    turned(s, [(.05, -.004), (.05, .015), (.018, .025), (.018, .05), (.035, .055)], 'gold', (c, y, D - .16), n=9); turned(s, [(.022, .05), (.022, .19), (0, .195)], 'wax', (c, y, D - .16), n=8); s.fx('flame', (c, y + .215, D - .16), size=.10); s.fx('halo', (c, y + .23, D - .10), size=1.0, alpha=.35)
                n += 1
    for k, (b, r) in enumerate(((2, 1), (0, 4), (1, 5), (2, 4))[i % 2::2] + ((0, 1),) * (i != 0)):          # books that come out by themselves
        x = (b - 1) * (bay - .016) + (-.35, .28, .1)[k]; j = s.joint('Out%d' % k, (x, ys[r] + .02, D - .10)); s.move(j, 9.0 + 2 * k, 3.6, 2.7 * k, z=[0, .16, .20, .20, .19, 0], rx=[0, 0, 9, -4, 6, 0], ry=[0, 0, 12, -10, 4, 0]); block(s, (x, ys[r] + .30, D - .205), (.105, .62, .30), ('b1', 'b3', 'b5')[k], .004, bone=j); [block(s, (x, ys[r] + y, D - .058), (.107, .022, .012), 'gold', .002, bone=j) for y in (.10, .50)]; s.fx('letters', (x, ys[r] + .6, D + .05), 'Out%d' % k, n=2, spread=.06, rise=.3)
    for x in (-bay / 2 + .008, bay / 2 - .008):                         # lamps on arms
        s.tube(bend([(x, 3.10, D + .03), (x, 3.22, D + .20), (x, 3.12, D + .30)], 7), .014, 'gold', n=6); l = s.joint('Lamp%d' % (x > 0), (x, 3.12, D + .30)); s.move(l, 4.0, None, x, rz=[0, 5, 0, -5]); turned(s, [(.075, -.13), (.10, -.12), (.055, -.03), (.02, 0), (0, .01)], 'cloth2', (x, 3.12, D + .30), n=11, bone=l); ball(s, (x, 2.995, D + .30), .042, 'glow', n=8, k=5, bone=l); s.fx('halo', (x, 2.98, D + .34), 'Lamp%d' % (x > 0), size=2.0, alpha=.40)
    if i == 0:                                                          # up and down all day
        s.tube([(-W / 2 + .1, 4.72, D + .10), (W / 2 - .1, 4.72, D + .10)], .022, 'gold', n=7); [s.tube([(x, 4.72, D), (x, 4.72, D + .10)], .018, 'gold', n=5) for x in np.linspace(-W / 2 + .05, W / 2 - .05, 4)]; j = s.joint('Ladder', (-.9, 0, D + .45)); s.move(j, 40.0, None, x=[0, .5, 1.0, 1.5, 1.0, .5]); [s.tube([(-.9 + q_ * .24, 0, D + .72), (-.9 + q_ * .22, 4.76, D + .125)], .034, 'woodt', n=7, bone=j) for q_ in (-1, 1)]; [s.tube([(-1.135, .34 + .36 * k, D + .678 - .045 * k), (-.665, .34 + .36 * k, D + .678 - .045 * k)], .022, 'palex', n=6, bone=j) for k in range(12)]; [ball(s, (-.9 + q_ * .24, .035, D + .72), (.022, .042, .042), 'iron', n=9, k=5, bone=j) for q_ in (-1, 1)]
        fur(s, 'mou', '#b8a090'); s.paint('ear', 'velvet', C('#ffc0c8')); m = s.joint('Mouse', (-.9, 2.52, D + .43), 'Ladder'); s.move(m, 20.0, None, y=[0, .72, 1.08, .72, 0, -.72, -1.08, -.72], z=[0, -.09, -.135, -.09, 0, .09, .135, .09], rz=[0, 6, -6, 6, 0, -6, 6, -6])
        with s.at((-.9, 2.505, D + .42), (0, 180, 0), bone=m):
            turned(s, [(.085, 0), (.115, .05), (.105, .16), (.070, .25), (.04, .28)], 'mou', n=12, crease=80); turned(s, [(.118, .06), (.120, .08), (.095, .19), (.075, .22)], 'accent', n=12); head(s, (0, .255, .01), .095, 'mou', 'ear', 'round', parent='Mouse', ear=1.5); [s.tube([(q_ * .09, .18, .02), (q_ * .15, .20, .06), (q_ * .19, .30, .06)], .019, 'mou', n=5) for q_ in (-1, 1)]; [s.tube([(q_ * .05, .04, .03), (q_ * .07, -.005, .06)], .024, 'mou', n=5) for q_ in (-1, 1)]; block(s, (0, .10, -.135), (.17, .22, .06), 'b0', .008)
    elif i == 1:                                                        # he'd rather you whispered
        y = ys[3]; fur(s, 'owl', '#a87a4a'); fur(s, 'owp', '#f4e4c8'); s.paint('beak', 'glaze', C('#ffb040')); o = s.joint('Owl', (0, y, D - .26)); breathe(s, o, 4.6, .03); ball(s, (0, y + .27, D - .26), (.20, .28, .18), 'owl', n=14, k=9, bone=o); ball(s, (0, y + .23, D - .15), (.14, .20, .10), 'owp', n=12, k=7, bone=o); [petal(s, (q_ * .17, y + .40, D - .24), (q_ * .24, y + .08, D - .30), .17, 'owl', o, up=(q_, 0, .3)) for q_ in (-1, 1)]; h = s.joint('Head', (0, y + .48, D - .24), o); s.look(h, 7.0, 80, 14); s.move(h, 9.0, None, rz=[0, 12, 0, -8]); ball(s, (0, y + .56, D - .24), (.175, .15, .16), 'owl', n=14, k=8, bone=h); [petal(s, (q_ * .09, y + .66, D - .22), (q_ * .19, y + .80, D - .24), .10, 'owl', h, up=(0, 0, 1)) for q_ in (-1, 1)]; [ball(s, (q_ * .072, y + .57, D - .125), (.072, .072, .030), 'owp', n=11, k=5, bone=h) for q_ in (-1, 1)]
        with s.at(bone=h):
            eyes(s, (0, y + .57, D - .098), .144, .042, '#ffb020', 'owl', parent='Head', name='OLid'); s.tube([(0, y + .55, D - .10), (0, y + .505, D - .07)], [.024, .004], 'beak', n=5)
        [ball(s, (q_ * .075, y + .015, D - .15), (.045, .022, .055), 'beak', n=8, k=4) for q_ in (-1, 1)]; [block(s, (x, y + .023 + .051 * k, D - .24), (.30, .052, .24), 'b%d' % ((k * 3 + (x > 0)) % 8), .004, (0, 8 * k - 6, 0)) for x in (-.55, .55) for k in range(4 + (x > 0))]; s.fx('letters', (0, y + .9, D), n=3, near=4.0, spread=.2)
    elif i == 2:                                                        # it's a good shelf: warm, and everybody has to reach round her
        y = ys[2]; x = bay - .1; fur(s, 'kit', '#5a5468'); fur(s, 'kitw', '#f4ecf4'); c = s.joint('Cat', (x, y, D - .28)); breathe(s, c, 3.8, .035); s.tube(bend([(x - .42, y + .15, D - .30), (x - .15, y + .19, D - .34), (x + .18, y + .18, D - .30), (x + .34, y + .16, D - .18)], 11), [(0, .11), (.35, .175), (.7, .165), (1, .11)], 'kit', n=13, crease=80, bone=c); [s.tube([(x + .20 + .14 * k, y + .07, D - .22), (x + .22 + .14 * k, y + .035, D - .02), (x + .23 + .14 * k, y - .10, D + .035)], [.055, .045, .040], 'kit', n=8, crease=80, bone=c) for k in (0, 1)]
        with s.at((x + .40, y + .16, D - .14), (0, 18, 0)):
            head(s, (0, 0, 0), .135, 'kit', 'kitw', 'point', parent='Cat', sleepy=1.0)
        t = s.joint('Tail', (x - .44, y + .10, D - .22), 'Cat'); s.move(t, 4.4, None, rz=[0, 16, 0, -10]); s.tube(bend([(x - .42, y + .12, D - .26), (x - .55, y + .06, D - .02), (x - .54, y - .20, D + .06), (x - .46, y - .42, D + .06)], 10), [(0, .058), (.7, .052), (1, .030)], 'kit', n=8, crease=80, bone=t); s.fx('zzz', (x + .45, y + .42, D), 'Cat', size=.18)
    else:                                                               # one bay for what isn't books
        for k, (x, y, c) in enumerate(((-.50, ys[2], '#8affc0'), (0, ys[2], '#ff9ad8'), (.50, ys[2], '#8ad8ff'))):
            nm = 'jr%d' % k; s.paint(nm, 'glow', C(c), hot=C('#ffffff'), glow=.55); turned(s, [(.12, -.004), (.15, .03), (.15, .34), (.10, .42), (.10, .45)], nm, (x, y, D - .24), n=14); turned(s, [(.115, .44), (.12, .47), (.05, .50), (.03, .54), (0, .55)], 'gold', (x, y, D - .24), n=12); s.fx('halo', (x, y + .22, D - .05), size=1.2, alpha=.42, colour=c); s.fx('fireflies', (x, y + .22, D - .24), n=3, spread=.10, rise=.12, colour=c)
        y = ys[3]; g = s.joint('Globe', (-.42, y + .34, D - .26), rot=(0, 0, 18)); spin(s, g, 9.0); s.paint('glb', 'velvet', C('#3a7ab8'), motif='dots', motif_size=.22, motif_color='#8ac86a', motif_w=.36); ball(s, (-.42, y + .34, D - .26), .19, 'glb', n=15, k=9, bone=g); s.tube([(-.42 - .066, y + .34 + .204, D - .26), (-.42 + .066, y + .34 - .204, D - .26)], .010, 'gold', n=5, bone=g); s.ringtube((-.42, y + .34, D - .26), .215, .014, 'gold', n=20, k=5, arc=200, rot=(0, 0, -82)); turned(s, [(.11, -.004), (.12, .02), (.03, .05), (.03, .13)], 'gold', (-.42, y, D - .26), n=11); s.tube([(-.42 + .06, y + .15, D - .26), (-.42, y + .10, D - .26)], .014, 'gold', n=5)
        k_ = s.joint('Skull', (.32, y + .02, D - .24)); s.paint('bon', 'plain', C('#f4ecd8'), brush=.14); s.move(k_, 7.0, 2.0, ry=[0, 24, -20, 10, 0]); ball(s, (.32, y + .20, D - .24), (.145, .15, .165), 'bon', n=13, k=8, bone=k_); block(s, (.32, y + .06, D - .15), (.14, .12, .13), 'bon', .03, bone=k_); [ball(s, (.32 + q_ * .055, y + .19, D - .095), (.038, .044, .028), 'night', n=8, k=5, bone=k_) for q_ in (-1, 1)]; [block(s, (.32 + q_ * .030, y + .040, D - .083), (.020, .04, .01), 'night', .002, bone=k_) for q_ in (-1.5, -.5, .5, 1.5)]; turned(s, [(.05, .33), (.055, .34), (.03, .36), (.03, .50), (0, .505)], 'wax', (.32, y, D - .24), n=9, bone=k_); s.fx('flame', (.32, y + .53, D - .24), 'Skull', size=.12); s.fx('halo', (.32, y + .54, D - .10), 'Skull', size=1.1, alpha=.4)
