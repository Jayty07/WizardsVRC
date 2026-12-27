"""The last of the castle's odds and ends: hourglasses, long clocks, market stalls, pinball, luggage, stone beds, chandeliers, forts of blankets, curtains, dummies, coils, busts, fire bowls, wands, paint, and the two great crystals (family Hall)."""
import math

import numpy as np

from fine import *
from hall_books import READ
from hall_carts import awning
from hall_elements import FORGE, GALE
from hall_games import PLAYS
from hall_grotto import SEA
from hall_inn import INN, bear
from hall_kit import *
from hall_market import BREW, FAIR
from hall_mirrors import SWAN
from hall_signs import crescent_
from hall_spirits import EVEN, TOMB
from hall_theatre import PLAY, mask
from hall_tree import TREE, birds_
from hall_upper import ARTS, CATS, DOZE, HAIL
from props import prop


# ------------------------------------------------------------------ time
@prop('Hall', n=4, solid=.85)
def SandGlass(s, i):
    """An hourglass taller than you are: 0 day's, gold, 1 night's, silver, 2 the sea's, with a fish who's got used to it, 3 one whose sand falls up. Each turns itself over when it's done."""
    EVEN.on(s); s.paint('gls', 'glass', C('#d8ecf8'), glow=.15); s.paint('snd', 'glow', C(('#ffd060', '#c0c8ff', '#60e0c8', '#ff90c0')[i]), hot=C('#fffbe8')); m = ('gold', 'silver', 'copper', 'woodt')[i]; J = s.joint('Glass', (0, 1.05, 0)); s.move(J, 24.0, 2.2, rz=[0, 20, 180, 340, 360]); n = (4, 3, 5, 4)[i]
    [turned(s, [(.40, y0), (.50, y0 + .02), (.50, y0 + .10), (.42, y0 + .13), (.34, y0 + .14)] if q < 0 else [(.34, y0 - .14), (.42, y0 - .13), (.50, y0 - .10), (.50, y0 - .02), (.40, y0)], m, n=24, crease=50, bone=J) for q, y0 in ((-1, .14), (1, 1.96))]; turned(s, [(.30, 0), (.42, .02), (.38, .08), (.10, .12)], 'stone', n=20)
    [s.tube([(q * .62, .0, 0), (q * .60, .60, 0), (q * .56, 1.05, 0)], [.060, .042, .050], m, n=9) for q in (-1, 1)]; [s.tube([(q * .62, .03, -.22), (q * .62, .03, .22)], .045, m, n=8) for q in (-1, 1)]; s.tube([(-.62, .05, 0), (.62, .05, 0)], .035, m, n=8); [(ball(s, (q * .57, 1.05, 0), .070, m, n=10, k=7), s.tube([(q * .57, 1.05, 0), (q * .44, 1.05, 0)], .030, m, n=8)) for q in (-1, 1)]
    turned(s, [(.33, .27), (.36, .42), (.33, .68), (.18, .92), (.055, 1.04), (.055, 1.06), (.18, 1.18), (.33, 1.42), (.36, 1.68), (.33, 1.83)], 'gls', n=24, bone=J); up = i == 3
    turned(s, [(.345, .275), (.375, .42), (.365, .54), (.02, .66)], 'snd', n=22, bone=J); turned(s, [(.02, 1.42), (.36, 1.40), (.20, 1.19), (.062, 1.065)][::-1], 'snd', n=22, bone=J)
    for k in range(n):
        a = TAU * (k + .5) / n; c, d = math.cos(a), math.sin(a)
        P = ([(c * .44, .24, d * .44), (c * .50, .62, d * .50), (c * .45, 1.05, d * .45), (c * .50, 1.48, d * .50), (c * .44, 1.86, d * .44)] if i != 2 else [(math.cos(a + u * 1.2) * .46, .24 + 1.62 * u, math.sin(a + u * 1.2) * .46) for u in np.linspace(0, 1, 6)]); cane(s, P, .030, m, 12, 8, bone=J); ball(s, (c * (.45 if i != 2 else 0) + (math.cos(a + .6) * .46 if i == 2 else 0), 1.05, d * (.45 if i != 2 else 0) + (math.sin(a + .6) * .46 if i == 2 else 0)), .055, 'gold' if i != 0 else 'gem', n=9, k=6, bone=J)
    s.belt((0, 1.05, 0), .075, .075, .05, .02, m, n=16, bone=J); s.ringtube((0, 1.05, 0), .44, .018, m, n=26, k=5, rot=(90, 0, 0), bone=J)
    for q, y0 in ((-1, .143), (1, 1.957)):
        if i == 0:
            layers(s, [(math.cos(a) * (.30 if k % 2 else .19), math.sin(a) * (.30 if k % 2 else .19)) for k, a in enumerate(np.linspace(0, TAU, 25)[:-1])], [(0, 0), (.01, .02)], 'gem', (0, y0, 0), (-90 * q, 0, 0), bone=J)
        elif i == 1:
            board(s, crescent_(.24), .04, 'glow', (.04, y0, 0), (90, 0, 0), .008, bone=J)
    if i == 2:
        f = s.joint('Fish', (0, 1.55, 0), J); s.move(f, 5.0, None, ry=[0, 360]); fish_(s, (.262, 1.58, 0), .20, 'cloth', 'cloth2', f, 90); s.fx('bubbles', (0, 1.50, 0), n=3, spread=.15, rise=.4, size=.05)
    s.fx('sparkle', (0, 1.05, 0), n=2, spread=.10, rise=.3, size=.06); lit(s, (0, .55, 0), .9, None, .25)


@prop('Hall', n=4, solid=.9)
def LongClock(s, i):
    """A long clock, its back at z 0: 0 a mouse's (it's hers, she'll have you know), 1 a bear's, asleep standing up, 2 an owl's, with the hours in Latin, 3 one that's all pendulum and no manners."""
    (FAIR, INN, READ, READ)[i].on(s); s.paint('dial', 'plain', C(('#fff6e0', '#ffe8b8', '#f4ecd8', '#e8dcff')[i]), brush=.05); w = (.40, .46, .42, .38)[i]; H = 3.0
    block(s, (0, .30, .30), (w * 2.05, .60, .56), 'woody', .03); block(s, (0, .06, .30), (w * 2.25, .12, .60), 'darkx', .02); [leg(s, (q * w * .8, .10, .52), (q * w * 1.0, 0, .58), .040, 'gold', 'gold', 'ball') for q in (-1, 1)]; [block(s, (q * w * .72, 1.28, .28), (w * .26, 1.40, .42), 'woody', .02) for q in (-1, 1)]; block(s, (0, 1.28, .10), (w * 1.5, 1.40, .14), 'dplanky', .008); block(s, (0, .64, .30), (w * 1.95, .08, .54), 'darkx', .016); block(s, (0, 1.96, .30), (w * 1.95, .08, .54), 'darkx', .016); [s.tube([(q * w * .62, .70, .492), (q * w * .62, 1.90, .492)], .014, 'gold', n=6) for q in (-1, 1)]
    P = s.joint('Pend', (0, 1.94, .30)); s.move(P, 2.0, None, rz=[0, 9, 0, -9]); s.tube([(0, 1.96, .30), (0, 1.12, .30)], .012, 'gold', n=6, bone=P)
    if i == 3:
        ball(s, (0, 1.06, .30), (.15, .15, .05), 'gold', n=16, k=7, bone=P); eyes(s, (0, 1.08, .326), .050, .030, '#5a3a8a', 'gold', name='PLid', parent=P); s.tube([(0, 1.02, .34), (0, .985, .39)], [.022, .026], 'red', n=7, bone=P); s.tube(bend([(-.06, 1.00, .345), (0, .985, .352), (.06, 1.005, .345)], 5), .008, 'ink', n=5, bone=P, crease=80)
    else:
        turned(s, [(.10, -.02), (.12, 0), (.10, .03), (.02, .04)], 'gold', at=(0, 1.06, .30), rot=(90, 0, 0), n=18, bone=P)
    [(s.tube([(x, 1.93, .22), (x, y, .22)], .006, 'gold', n=4), turned(s, [(.03, 0), (.038, .02), (.038, .14), (.02, .16)], 'gold', at=(x, y - .14, .22), n=10)) for x, y in ((-.10, 1.52), (.10, 1.36))]
    block(s, (0, 2.36, .30), (w * 2.0, .76, .56), 'woody', .03); c = np.array([0, 2.38, .585]); turned(s, [(.31, -.03), (.33, 0), (.30, .035), (.27, .035), (.27, .012)], 'gold', at=c, rot=(90, 0, 0), n=26); turned(s, [(.275, .008), (.004, .012)], 'dial', at=c, rot=(90, 0, 0), n=26)
    [s.tube([c + [math.sin(a) * .215, math.cos(a) * .215, .012], c + [math.sin(a) * (.250 if k % 3 else .262), math.cos(a) * (.250 if k % 3 else .262), .012]], .012 if k % 3 == 0 else .008, 'ink', n=4) for k, a in enumerate(np.linspace(0, TAU, 13)[:-1])]; h, m_ = s.joint('Hour', c), s.joint('Minute', c); s.move(h, 96.0, None, rz=[0, -360]); s.move(m_, 8.0, None, rz=[0, -360]); s.tube([c + [0, -.03, .022], c + [0, .14, .022]], [.016, .008], 'ink', n=5, bone=h); s.tube([c + [0, -.04, .030], c + [0, .21, .030]], [.012, .005], 'ink', n=5, bone=m_); ball(s, c + [0, 0, .030], (.022, .022, .014), 'gold', n=8, k=5)
    if i == 0:                                 # a cheese for a roof
        s.paint('chz', 'plain', C('#ffc83a')); s.paint('mou', 'fur', C('#c8b8c8')); board(s, [(-w - .10, 0), (w + .10, 0), (w + .10, .16), (-w - .10, .40)], .62, 'chz', (0, 2.72, .30), bevel=.02); [ball(s, (x, y, .612), (r, r, .012), 'cloth2', n=9, k=4) for x, y, r in ((-.24, 2.94, .05), (.02, 2.84, .035), (.26, 2.80, .045), (-.08, 2.99, .03))]; M = s.joint('Mouse', (.10, 2.98, .30)); s.move(M, 5.0, None, rz=[0, 5, 0, -5]); ball(s, (.10, 3.06, .30), (.10, .11, .11), 'mou', n=12, k=7, bone=M); ball(s, (.10, 3.18, .36), (.075, .070, .085), 'mou', n=11, k=7, bone=M); [ball(s, (.10 + q * .075, 3.25, .34), (.050, .050, .014), 'mou', n=10, k=5, bone=M) for q in (-1, 1)]; [ball(s, (.10 + q * .032, 3.20, .428), .012, 'ink', n=6, k=4, bone=M) for q in (-1, 1)]; ball(s, (.10, 3.17, .448), .013, 'cloth', n=6, k=4, bone=M); t = s.joint('Tail', (.10, 3.0, .20), M); s.move(t, 2.6, None, rx=[0, 8, 0, -8]); cane(s, [(.10, 3.00, .20), (.24, 2.98, .12), (.40, 3.06, .10), (.44, 3.20, .14)], [(0, .018), (1, .006)], 'cloth2', 12, 6, bone=t)
    elif i == 1:
        s.paint('bfur', 'fur', C('#8a5530')); s.paint('bmuz', 'fur', C('#d8b890')); B = s.joint('Bear', (0, 2.72, .30)); s.move(B, 4.4, None, tall=[1, 1.06, 1, .98]); ball(s, (0, 2.92, .30), (.36, .26, .26), 'bfur', n=18, k=10, bone=B); [(ball(s, (q * .27, 3.12, .28), (.10, .10, .05), 'bfur', n=11, k=6, bone=B), ball(s, (q * .27, 3.12, .315), (.060, .060, .030), 'bmuz', n=9, k=5, bone=B)) for q in (-1, 1)]; ball(s, (0, 2.86, .52), (.15, .10, .08), 'bmuz', n=12, k=7, bone=B); ball(s, (0, 2.91, .590), (.040, .028, .022), 'nose', n=9, k=5, bone=B); [s.tube(bend([(q * .20, 2.985, .505), (q * .15, 2.965, .530), (q * .10, 2.985, .535)], 4), .010, 'nose', n=5, bone=B, crease=80) for q in (-1, 1)]; [ball(s, (q * .40, 2.76, .50), (.10, .07, .11), 'bfur', n=11, k=6, bone=B) for q in (-1, 1)]; s.fx('zzz', (.2, 3.2, .4), n=1, size=.13, rise=.35)
    elif i == 2:
        s.paint('ow', 'fur', C('#8a6a4a')); cane(s, [(-w - .08, 2.74, .56), (-w * .5, 2.90, .58), (0, 2.80, .58), (w * .5, 2.90, .58), (w + .08, 2.74, .56)], .040, 'gold', 18, 7); block(s, (0, 2.765, .30), (w * 2.2, .11, .62), 'darkx', .02); tome(s, (0, 2.812, .32), (.50, .08, .34), 1, (0, 8, 0)); tome(s, (.02, 2.886, .32), (.42, .07, .30), 3, (0, -10, 0)); bird(s, (0, 2.950, .32), .150, 'ow', belly='trim', quill='darkx', beak='gold', name='Owl', iris='#f0a020')
    else:
        [s.tube(bend([(q * w, 2.72, .30), (q * w * 1.1, 3.02, .30), (q * w * .4, 3.10, .30), (0, 3.34, .30)], 8), [(0, .07), (1, .02)], 'woodt', n=8) for q in (-1, 1)]; block(s, (0, 2.77, .30), (w * 2.2, .08, .62), 'darkx', .02); g = s.joint('Bell', (0, 3.10, .30)); s.move(g, 2.0, None, rz=[0, 12, 0, -12]); s.tube([(0, 3.28, .30), (0, 3.06, .30)], .010, 'gold', n=5, bone=g); turned(s, [(.12, 2.86), (.135, 2.87), (.09, 2.94), (.07, 3.04), (.03, 3.08)], 'gold', at=(0, 0, .30), n=16, bone=g); ball(s, (0, 2.865, .30), .030, 'gold', n=8, k=5, bone=g)
    s.fx('gears', (0, 1.2, .5), n=1, size=.08, rise=.4, near=3.0)


# ------------------------------------------------------------------ the market
@prop('Hall', n=6, solid=.92)
def MarketStall(s, i):
    """A stall, 3.5 wide, facing +z: 0 fruit under a leaf, 1 pots under a pot, 2 lanterns and masks, 3 cheese, kept by a mouse, 4 hats, 5 flowers by the bucket."""
    (TREE, BREW, FAIR, INN, SWAN, FAIR)[i].on(s); q_ = np.random.default_rng(i); s.paint('awa', 'velvet', C(('#5aa84a', '#5a78c8', '#c83a5a', '#f0b83a', '#8a5ad0', '#f08ab0')[i])); s.paint('awb', 'velvet', C('#fff4e4')); [s.paint('g%d' % k, 'glaze', C(c)) for k, c in enumerate(('#e8483a', '#f0a830', '#6abf4a', '#8a4ac8', '#3a9ad0', '#f0e8d8', '#f07ab0'))]
    block(s, (0, .46, .10), (3.10, .80, .84), ('planky', 'dplanky', 'planky', 'planky', 'paley', 'planky')[i], .012); block(s, (0, .90, .14), (3.36, .06, 1.10), 'woodx', .016); block(s, (0, .06, .10), (3.20, .12, .92), 'darkx', .014); [s.tube([(-1.5 + .6 * k, .82, .530), (-1.5 + .6 * k, .14, .530)], .022, 'woody', n=6) for k in range(6)]
    for q in (-1, 1):
        s.tube([(q * 1.58, 0, -.86), (q * 1.58, 2.66, -.86)], .050, 'woody', n=8); s.tube([(q * 1.58, .90, .52), (q * 1.58, 2.36, .60)], .044, 'woody', n=8); s.tube([(q * 1.58, 2.60, -.86), (q * 1.58, 2.34, .60)], .038, 'woodz', n=7); s.tube([(q * 1.58, .90, -.86), (q * 1.58, .90, .50)], .036, 'woodz', n=7)
    s.tube([(-1.60, 2.62, -.86), (1.60, 2.62, -.86)], .040, 'woodx', n=7); s.tube([(-1.60, 2.35, .60), (1.60, 2.35, .60)], .036, 'woodx', n=7); F = s.joint('Awning', (0, 2.64, -.86)); s.move(F, 5.0, None, rx=[0, .5, 0, -.5]); mats = ('awa', 'awb') if i != 1 else ('awa', 'awb', 'awa'); prof = ([(1.12, 1.94), (1.10, 2.10), (.60, 2.375), (-.86, 2.65), (-1.0, 2.57)], [(1.02, 1.94), (1.00, 2.08), (.60, 2.375), (-.2, 2.78), (-.86, 2.65), (-1.0, 2.52)], [(1.16, 2.02), (1.14, 2.16), (.60, 2.375), (-.2, 2.40), (-.86, 2.65), (-1.0, 2.57)], [(1.10, 1.96), (1.08, 2.10), (.60, 2.375), (-.86, 2.65), (-1.0, 2.56)], [(1.10, 2.04), (1.06, 2.14), (.60, 2.375), (0, 2.62), (-.86, 2.65), (-1.0, 2.57)], [(1.14, 1.92), (1.12, 2.08), (.60, 2.375), (-.86, 2.65), (-1.0, 2.55)])[i]; awning(s, prof, 3.46, mats, (9, 7, 11, 9, 7, 13)[i], .014, .07, F)
    tray = lambda x, z, w, d, t=-16: (block(s, (x, 1.00, z), (w, .06, d), 'plank', .010, (t * -1, 0, 0)), [block(s, (x + q * w / 2, 1.04, z), (.04, .12, d), 'woodz', .010, (t * -1, 0, 0)) for q in (-1, 1)], block(s, (x, .985, z + d * .47), (w, .12, .04), 'woodx', .010), s.tube([(x, .92, z - d * .3), (x, 1.02, z - d * .3)], .05, 'woodx', n=5))
    if i == 0:
        for k, x in enumerate((-1.14, -.38, .38, 1.14)):
            tray(x, .22, .66, .66); m = ('g0', 'g1', 'g2', 'g3')[k]; [ball(s, (x + (u - 1.5) * .15 + .03 * (v % 2), 1.075 - (v - 1.5) * .042, .22 + (v - 1.5) * .15), (.075, .072, .075), m, n=9, k=6) for u in range(4) for v in range(4)]
        [s.tube([(x, 2.575, -.4), (x, 2.14, -.4)], .008, 'rope', n=4, bone=F) for x in (-.9, 0, .9)]; [ball(s, (x + dx, 2.06 + dy, -.4 + dz), .080, m, n=9, k=6, bone=F) for x, m in ((-.9, 'g1'), (0, 'g3'), (.9, 'g1')) for dx, dy, dz in ((-.06, 0, .03), (.06, 0, .03), (0, 0, -.06), (0, -.10, 0), (0, .06, 0))]
    elif i == 1:
        pr = ([(.08, 0), (.15, .02), (.19, .16), (.10, .30), (.13, .36)], [(.10, 0), (.13, .02), (.15, .28), (.09, .40), (.11, .44)], [(.06, 0), (.16, .04), (.20, .13), (.17, .18)], [(.09, 0), (.12, .02), (.09, .20), (.14, .34), (.12, .36)])
        [turned(s, pr[(k * 3) % 4], 'g%d' % (k % 5), at=(-1.32 + .33 * (k % 9), .928, .42 if k < 9 else -.02), n=14) for k in range(18)]; [(s.tube([(x, 2.785, -.2), (x, 2.24, -.2)], .008, 'rope', n=4, bone=F), turned(s, [(.03, 2.26), (.10, 2.22), (.12, 2.12), (.08, 2.04), (.02, 2.02)][::-1], m, at=(x, 0, -.2), n=12, bone=F)) for x, m in ((-1.0, 'g1'), (-.4, 'g4'), (.4, 'g0'), (1.0, 'g3'))]
    elif i == 2:
        for k in range(7):
            x = -1.32 + .44 * k; j = s.joint('Lamp%d' % k, (x, 2.38, .60)); s.move(j, 3.0 + .2 * (k % 4), None, k * .5, rz=[0, 8, 0, -8]); s.tube([(x, 2.38, .60), (x, 2.12 - .10 * (k % 2), .60)], .006, 'rope', n=4, bone=j); y = 1.98 - .10 * (k % 2); s.paint('lan%d' % (k % 3), 'glow', C(('#ff8a5a', '#ffd05a', '#8ad0ff')[k % 3]), hot=C('#fff8e8')); turned(s, [(.03, -.14), (.10, -.10), (.13, 0), (.10, .11), (.03, .14)], 'lan%d' % (k % 3), at=(x, y, .60), n=12, bone=j); s.tube([(x, y - .13, .60), (x, y - .26, .60)], [.012, .020], 'gold', n=6, bone=j)
        [mask(s, (x, 1.14 + .02 * (k % 2), .30), .17, m, k % 2 == 0, (-22, 0, 0)) for k, (x, m) in enumerate(((-1.2, 'gold'), (-.72, 'g4'), (-.24, 'g0'), (.24, 'silver'), (.72, 'g3'), (1.2, 'g1')))]; [s.tube([(x, .92, .20), (x, 1.17, .29)], .022, 'woodx', n=6) for x in (-1.2, -.72, -.24, .24, .72, 1.2)]; lit(s, (0, 2.0, .7), 1.6, None, .25, '#ffc070')
    elif i == 3:
        s.paint('chz', 'plain', C('#ffc83a')); s.paint('chz2', 'plain', C('#fff0c0')); s.paint('rind', 'glaze', C('#d84a3a')); s.paint('mou', 'fur', C('#b8a8b0'))
        for x, z, r, h, m in ((-1.18, .20, .30, .20, 'rind'), (-1.18, .20, .24, .36, 'chz2'), (-.44, .30, .28, .16, 'chz'), (.98, .22, .32, .18, 'chz')):
            turned(s, [(r - .02, .925), (r, .94), (r, .925 + h - .015), (r - .02, .925 + h)], m, at=(x, 0, z), n=20, crease=50)
        board(s, [(0, 0), (.52, .10), (.52, -.20)], .22, 'chz', (.10, 1.04, .34), (-90, 20, 0), .012); [ball(s, (.42 + a, 1.150, .34 + b), (.032, .010, .032), 'chz2', n=7, k=4) for a, b in ((0, 0), (-.05, -.09))]; j = s.joint('Mouse', (.56, .93, -.10)); s.move(j, 4.0, None, ry=[0, 14, 0, -14]); ball(s, (.56, 1.08, -.12), (.14, .17, .14), 'mou', n=13, k=8, bone=j); ball(s, (.56, 1.30, -.06), (.115, .105, .125), 'mou', n=13, k=8, bone=j); [ball(s, (.56 + q * .12, 1.42, -.09), (.080, .080, .020), 'mou', n=11, k=5, bone=j) for q in (-1, 1)]; [ball(s, (.56 + q * .048, 1.33, .045), .017, 'ink', n=7, k=5, bone=j) for q in (-1, 1)]; ball(s, (.56, 1.285, .070), .020, 'g6', n=7, k=5, bone=j); s.sheet(lambda u, v: np.array([.56 + (u - .5) * .22, 1.14 - .20 * v, .016 - .008 * v]), 4, 3, .014, 'white', bone=j); hat(s, (.56, 1.39, -.08), .10, .12, 'white', 'cloth', .1, j); [s.tube([(-1.0 + .5 * k, 2.555, -.3), (-1.0 + .5 * k, 2.24, -.3)], .007, 'rope', n=4, bone=F) for k in range(5)]; [ball(s, (-1.0 + .5 * k, 2.14, -.3), (.075, .11, .075), ('rind', 'chz2', 'chz')[k % 3], n=10, k=7, bone=F) for k in range(5)]
    elif i == 4:
        for k in range(6):
            x = -1.25 + .50 * k; z = .36 if k % 2 else .02; turned(s, [(.08, .925), (.10, .94), (.022, .96), (.020, 1.20 + .10 * (k % 2))], 'gold', at=(x, 0, z), n=12); hat(s, (x, 1.19 + .10 * (k % 2), z), .16, (.34, .20, .28)[k % 3], ('cloth', 'g0', 'cloth2', 'g4', 'g1', 'g2')[k], ('gold', 'silver')[k % 2], (.25, .0, -.2)[k % 3], None, (0, 0, (-8, 6, 0)[k % 3]), 1.0 + .2 * (k % 3))
        [(s.tube([(x, 2.64, -.3), (x, 2.19, -.3)], .006, 'rope', n=4, bone=F), s.ringtube((x, 2.12, -.3), .085, .022, m, n=16, k=5, rot=(0, 30, 0), bone=F)) for x, m in ((-1.0, 'g3'), (0, 'g1'), (1.0, 'g6'))]; s.fx('sparkle', (0, 1.4, .3), n=2, spread=1.2, rise=.4)
    else:
        for k in range(7):
            x = -1.32 + .44 * k; z = .40 if k % 2 else .10; turned(s, [(.10, .925), (.12, .93), (.15, 1.16), (.16, 1.18), (.145, 1.17)], ('steel', 'g4', 'steel')[k % 3], at=(x, 0, z), n=14); turned(s, [(.142, 1.14), (.01, 1.145)], 'leafy', at=(x, 0, z), n=12); j = s.joint('Bunch%d' % k, (x, 1.1, z)); s.move(j, 4.4 + .2 * k, None, k * .6, rz=[0, 2.5, 0, -2.5]); s.paint('pb%d' % (k % 5), 'leaf', C(('#ff6a8a', '#ffd04a', '#b88aff', '#ffffff', '#ff9a5a')[k % 5]), color2=C(('#ffd0d8', '#fff4b0', '#e8d8ff', '#ffe8f4', '#ffe0b0')[k % 5]), veins=False)
            for g in range(4):
                a = g * 2.4; r = .055 * math.sqrt(g) + .02; p = np.array([x + math.cos(a) * r * 1.7, 1.38 + .05 * (g % 3) - r * .4, z + math.sin(a) * r * 1.7]); s.tube([(x + math.cos(a) * r * .5, 1.10, z + math.sin(a) * r * .5), p], .007, 'stem', n=4, bone=j); flower(s, p, .085, 5, 'pb%d' % (k % 5), 'gold', (math.cos(a) * .5, 1, math.sin(a) * .5 + .3), j, .35, 1)
            [blade(s, (x + math.cos(a) * .06, 1.14, z + math.sin(a) * .06), (x + math.cos(a) * .20, 1.32, z + math.sin(a) * .20), .08, 'leaf', .2, j, n=3) for a in (.6, 2.7, 4.8)]
        s.fx('bees', (0, 1.6, .3), n=3, spread=1.0, rise=.2); s.fx('petals', (0, 1.6, .3), n=2, spread=1.2, rise=.6)


@prop('Hall', n=3, solid=.85)
def PinTable(s, i):
    """Pinball, .86 across, facing +z: 0 under the sea, 1 round the moon, 2 a haunted house. It keeps its own top score and it isn't yours."""
    PLAYS.on(s); c = (('#1f6a8a', '#5ae0d0', '#ff9a6a'), ('#2f2a78', '#ffe08a', '#a08aff'), ('#4a2a5a', '#a0f060', '#ff8a3a'))[i]; s.paint('cab', 'glaze', C(c[0])); s.paint('neon', 'glow', C(c[1]), hot=C('#ffffff')); s.paint('neon2', 'glow', C(c[2]), hot=C('#fff4e0')); s.paint('bed', 'plain', C(dk(c[0], .7)), motif=('fish', 'star', 'moon')[i], motif_size=.16, motif_color=c[1], motif_w=.4); T = (8, 0, 0)
    [leg(s, (q * .34, .66, z), (q * .37, 0, z * 1.05), .034, 'steel', 'iron', 'taper') for q in (-1, 1) for z in (-.52, .60)]
    with s.at((0, .78, .04), T):
        block(s, (0, 0, 0), (.82, .24, 1.40), 'cab', .02); block(s, (0, .115, 0), (.70, .03, 1.28), 'bed', .004); [s.tube([(q * .385, .135, -.68), (q * .385, .135, .68)], .028, 'gold', n=7) for q in (-1, 1)]; s.tube([(-.385, .135, .68), (.385, .135, .68)], .028, 'gold', n=7)
        for x, z, r, m in ((-.16, -.30, .075, 'neon'), (.14, -.36, .075, 'neon2'), (.0, -.12, .085, 'neon'), (-.22, .06, .045, 'neon2'), (.22, .02, .045, 'neon2')):
            turned(s, [(r, .128), (r * 1.1, .155), (r * .8, .18), (.01, .185)], m, at=(x, 0, z), n=14)
        for k, q in enumerate((-1, 1)):
            f = s.joint('Flip%d' % k, (q * .20, .15, .44)); s.move(f, 2.6, .35, k * 1.1, ry=[0, q * -44, 0]); s.tube([(q * .20, .150, .44), (q * .06, .150, .52)], [.026, .014], 'red', n=7, bone=f)
        b = s.joint('Ball', (0, .15, 0)); s.move(b, 5.2, None, x=[0, .16, -.12, .20, -.18, .04, 0], z=[.38, -.20, -.40, -.05, .15, -.30, .38]); ball(s, (0, .150, 0), .024, 'silver', n=9, k=6, bone=b); p = s.joint('Plunger', (.34, 0, .70)); s.move(p, 5.2, .8, z=[0, .09, .10, 0, 0]); s.tube([(.32, .02, .52), (.32, .02, .80)], .014, 'steel', n=6, bone=p); ball(s, (.32, .02, .81), .030, 'red', n=8, k=5, bone=p); [ball(s, (q * .42, .03, .52), (.016, .030, .030), 'red', n=8, k=5) for q in (-1, 1)]
    block(s, (0, 1.36, -.64), (.84, .72, .20), 'cab', .03); block(s, (0, 1.38, -.535), (.68, .52, .02), 'bed', .006); e = [(x, y, -.525) for x, y in ((-.36, 1.10), (.36, 1.10), (.36, 1.66), (-.36, 1.66), (-.36, 1.10))]; s.tube(e, .018, 'gold', n=6); [ball(s, (x, 1.075, -.525), .018, 'neon2', n=7, k=4) for x in np.linspace(-.30, .30, 7)]
    if i == 0:
        fish_(s, (0, 1.38, -.50), .40, 'neon2', 'neon', None, 90); [ball(s, (.18 + .04 * k, 1.46 + .06 * k, -.52), .018 - .004 * k, 'neon', n=7, k=4) for k in range(3)]; scallop(s, .30, 'neon', 7, 150, .12, .05, .03, .06, None, (0, 0, 0), (0, 1.70, -.64))
    elif i == 1:
        board(s, crescent_(.19), .05, 'neon', (-.06, 1.38, -.52), bevel=.01); layers(s, sized(star(1, .48, 5), .075), [(0, 0), (.006, .02)], 'neon2', (.20, 1.46, -.525)); s.rings([s.ring((0, y, -.64), r, r, 12) for y, r in ((1.70, .05), (1.74, .09), (1.94, .085), (2.08, .01))], 'steel', crease=40); [blade(s, (q * .06, 1.80, -.64), (q * .18, 1.70, -.64), .10, 'red', .1) for q in (-1, 1)]; ball(s, (0, 1.88, -.56), .034, 'neon', n=9, k=6)
    else:
        board(s, [(-.18, 0), (.18, 0), (.18, .22), (.24, .22), (0, .42), (-.24, .22), (-.18, .22)], .04, 'darkx', (0, 1.17, -.52), bevel=.006); [block(s, (x, y, -.495), (.06, .08, .012), 'neon2', .004) for x, y in ((-.09, 1.31), (.09, 1.31), (0, 1.43))]; block(s, (0, 1.22, -.495), (.07, .11, .012), 'neon', .004); g = s.joint('Ghost', (0, 1.70, -.64)); s.move(g, 5.0, None, y=[-.06, .04, .05, -.02, -.06], rz=[0, 7, 0, -7]); s.rings([s.ring((0, y, -.64), r, r * .8, 14) for y, r in ((1.60, .11), (1.76, .12), (1.90, .10), (1.97, .03))], 'neon', bone=g, crease=60); [ball(s, (q * .040, 1.86, -.565), (.014, .020, .010), 'ink', n=7, k=4, bone=g) for q in (-1, 1)]
    lit(s, (0, 1.38, -.44), 1.0, None, .25, c[1]); s.fx('pops', (0, 1.0, .0), n=2, spread=.25, rise=.1, size=.10)


# ------------------------------------------------------------------ what's been brought, and where it's kept
@prop('Hall', n=3, solid=.85)
def BagCart(s, i):
    """A porter's trolley, piled up: 0 with trunks and a birdcage, its tenant singing, 1 with hatboxes and a cello who's travelling alone, 2 with a rolled carpet, a globe and a cat who came in a basket."""
    (HAIL, SWAN, CATS)[i].on(s); q_ = np.random.default_rng(i); O = loop([(-.70, -.44), (.70, -.44), (.74, 0), (.70, .44), (-.70, .44), (-.74, 0)], 2); board(s, O, .06, 'cloth', (0, .20, 0), (-90, 0, 0), .012); e = [(x, .20, -z) for x, z in O]; s.tube(e + e[:1], .034, 'gold', n=7, crease=70)
    for x in (-.52, .52):
        for z in (-.32, .32):
            j = s.joint('Wheel%d%d' % (x > 0, z > 0), (x, .13, z)); s.move(j, 7.0, 1.2, x + z, ry=[0, 34, -20, 0]); s.tube([(x, .19, z), (x, .09, z)], .022, 'iron', n=6, bone=j); s.ringtube((x, .072, z), .052, .020, 'iron', n=14, k=5, rot=(0, 90, 0), bone=j); ball(s, (x, .072, z), (.022, .045, .045), 'gold', n=9, k=5, bone=j)
    cane(s, [(-.66, .20, 0), (-.68, 1.5, 0), (-.40, 2.14, 0), (0, 2.30, 0), (.40, 2.14, 0), (.68, 1.5, 0), (.66, .20, 0)], .030, 'gold', 30, 8); ball(s, (0, 2.34, 0), .055, 'gold', n=10, k=7)
    def trunk_(x, y, z, w, h, d, m, yaw=0, k=0):
        with s.at((x, y, z), (0, yaw, 0)):
            block(s, (0, h / 2, 0), (w, h, d), m, .022); [block(s, (q * w * .30, h / 2, 0), (.05, h + .012, d + .012), 'leather', .008) for q in (-1, 1)]; [ball(s, (a * w * .47, b * h * .90 + .05 * h, g * d * .47), .026, 'gold', n=7, k=4) for a in (-1, 1) for b in (0, 1) for g in (-1, 1)]; s.tube(bend([(-.08, h * .62, d / 2), (-.06, h * .62, d / 2 + .05), (.06, h * .62, d / 2 + .05), (.08, h * .62, d / 2)], 5), .012, 'gold', n=5); s.stamp(('star', 'moon', 'paw', 'fish', 'shell')[k % 5], (w * .16, h * .40, d / 2), .11, '#fff0c0', (0, 0, 1))
    if i == 0:
        s.paint('t1', 'leather', C('#a04a3a')); s.paint('t2', 'leather', C('#3a6a5a')); s.paint('t3', 'leather', C('#d8a040')); trunk_(-.02, .23, 0, 1.10, .40, .62, 't1', 0, 0); trunk_(.10, .63, .02, .80, .30, .50, 't2', 8, 1); trunk_(-.12, .93, .0, .50, .20, .36, 't3', -14, 2); b = s.joint('Cage', (.24, 2.26, 0)); s.move(b, 4.4, None, rz=[0, 6, 0, -6]); s.tube([(.24, 2.25, 0), (.24, 1.98, 0)], .008, 'gold', n=5, bone=b); m = 10; [s.tube(bend([(.24 + math.cos(a) * .13, 1.50, math.sin(a) * .13), (.24 + math.cos(a) * .15, 1.74, math.sin(a) * .15), (.24 + math.cos(a) * .10, 1.94, math.sin(a) * .10), (.24, 2.0, 0)], 6), .006, 'gold', n=4, bone=b) for a in np.linspace(0, TAU, m + 1)[:-1]]; turned(s, [(.13, 1.47), (.145, 1.485), (.14, 1.51)], 'gold', at=(.24, 0, 0), n=16, bone=b); birds_(s); bird(s, (.24, 1.505, 0), .058, 'coat1', belly='cloth2', quill='quill1', name='Tenant', parent=b); s.fx('notes', (.24, 1.9, .1), n=1, near=3.4)
    elif i == 1:
        for x, y, z, r, h, m in ((-.36, .23, .0, .27, .26, 'cloth2'), (-.36, .49, .0, .23, .22, 'accent'), (-.34, .71, .02, .18, .18, 'trim')):
            turned(s, [(r - .01, y), (r, y + .01), (r, y + h * .70), (r + .012, y + h * .70), (r + .012, y + h - .01), (r - .01, y + h)], m, at=(x, 0, z), n=20, crease=50); s.belt((x, y + h * .85, z), r + .013, r + .013, .03, .006, 'gold', n=20)
        [layers(s, sized(loop([(0, 0), (1, .62), (1, -.62)], 3), .12, .09), [(0, -.01), (.006, .024)], 'cloth', (-.34, .892, .02), (-90, 0, 0 if q > 0 else 180)) for q in (-1, 1)]; c = s.joint('Cello', (.26, .23, 0)); s.move(c, 5.0, None, rz=[0, 3, 0, -3]); s.paint('cas', 'leather', C('#3a2a5a')); O2 = mirror([(0, 0), (.20, .02), (.27, .20), (.22, .40), (.17, .50), (.21, .62), (.19, .80), (.09, .92), (.055, 1.02), (.055, 1.36), (.075, 1.46), (0, 1.50)]); layers(s, loop(O2, 2), [(0, -.10), (0, .06), (.03, .10)], 'cas', (.26, .235, .02), crease=60, bone=c); [ball(s, (.26 + x, .235 + y, .02), .024, 'gold', n=7, k=4, bone=c) for y, x in ((.20, .268), (.62, .208), (1.2, .055))]; eyes(s, (.26, 1.60, .115), .034, .020, '#4a2a7a', 'cas', name='CLid', parent=c); hat(s, (.26, 1.72, .0), .10, .14, 'cloth', 'gold', .2, c, (0, 0, -8))
    else:
        s.paint('t1', 'leather', C('#5a4a8a')); trunk_(.0, .23, -.06, 1.12, .34, .50, 't1', 0, 3); s.paint('car', 'velvet', C('#c84a5a'), motif='diamonds', motif_size=.14, motif_color='#ffd890'); s.tube([(-.62, .68, -.14), (.62, .68, -.14)], .115, 'car', n=14); [s.tube([(q * .621, .68, -.14), (q * .628, .68, -.14)], .085, 'cloth2', n=12) for q in (-1, 1)]; [s.ringtube((x, .68, -.14), .118, .014, 'leather', n=14, k=4, rot=(0, 90, 0)) for x in (-.3, .3)]; s.paint('globe', 'glaze', C('#3a80b8'), motif='leaf', motif_size=.14, motif_color='#7ac05a', around=6); g = s.joint('Globe', (-.36, 1.02, -.12)); s.move(g, 6.0, None, ry=[0, 360]); ball(s, (-.36, 1.02, -.12), .165, 'globe', n=18, k=11, bone=g); s.ringtube((-.36, 1.02, -.12), .19, .012, 'gold', n=20, k=5, rot=(0, 0, 0)); s.tube([(-.36, .78, -.12), (-.36, .86, -.12)], [.06, .02], 'gold', n=9); s.tube([(-.36, .85, -.12), (-.36, 1.02, -.12)], .010, 'gold', n=5)
        turned(s, [(.18, .565), (.22, .58), (.24, .72), (.23, .74), (.20, .68)], 'wicker', at=(.30, 0, .10), n=18); s.paint('cat_', 'fur', C('#f4e8d8')); c = s.joint('Cat', (.30, .62, .10)); s.move(c, 4.2, None, tall=[1, 1.06, 1, .98]); ball(s, (.30, .73, .10), (.19, .12, .18), 'cat_', n=14, k=8, bone=c); h = s.joint('Face', (.30, .84, .18), c); s.look(h, 4.0, 40, 12); ball(s, (.30, .90, .19), (.105, .092, .098), 'cat_', n=13, k=8, bone=h); [s.tube([(.30 + q * .055, .96, .18), (.30 + q * .078, 1.045, .17)], [.034, .004], 'cat_', n=5, bone=h) for q in (-1, 1)]; eyes(s, (.30, .915, .262), .038, .021, '#4a9ad0', 'cat_', name='KLid', parent=h); ball(s, (.30, .885, .290), .010, 'cloth', n=6, k=4, bone=h)


@prop('Hall', n=4, solid=.92)
def StoneBed(s, i):
    """A tomb with somebody asleep on it, in stone, 2.4 long along z: 0 a knight (his dog's still at his feet), 1 a cat, with everything she'll need, 2 one that's empty, the lid pushed over, 3 a queen, who turns over about every hundred years."""
    TOMB.on(s); s.paint('sto', 'marble', C(('#b0a8c0', '#c0b8a8', '#a0a8b8', '#c8b8d0')[i])); s.paint('sto2', 'marble', C(('#8a80a0', '#9a9080', '#788098', '#a090b0')[i])); block(s, (0, .10, 0), (1.16, .20, 2.44), 'sto2', .03); block(s, (0, .48, 0), (.94, .62, 2.20), 'sto', .03); L_ = s.joint('Lid', (.0, .84, 0))
    for q in (-1, 1):                          # arches down its sides, a candle in each
        for k in range(4):
            z = -.78 + .52 * k; P = [(.16, -.20), (.16, .06)] + [(math.cos(a) * .16, .06 + math.sin(a) * .14) for a in np.linspace(0, math.pi, 7)] + [(-.16, .06), (-.16, -.20)]; board(s, P, .03, 'night', (q * .462, .48, z), (0, 90, 0), .004); s.tube([(q * .482, .48 + y, z + x * -1) for x, y in P], .018, 'sto2', n=5); (k + (q > 0)) % 2 and candle(s, (q * .492, .285, z), .10, .018, None, halo=.30)
    if i == 2:
        s.move(L_, 9.0, 2.4, ry=[0, 4, 5, 3, 0], x=[0, .05, .05, .03, 0]); block(s, (0, .800, 0), (.74, .02, 2.0), 'night', .004)
        with s.at((.30, .86, .12), (0, 14, -5), bone=L_):
            block(s, (0, 0, 0), (1.04, .13, 2.34), 'sto', .03); s.stamp('moon', (0, .066, -.5), .4, '#4a4058', (0, 1, 0), (0, 0, -1)); [s.tube([(-.24, .068, -.05 + .14 * k), (.24, .068, -.05 + .14 * k)], .008, 'night', n=4) for k in range(3)]
        h = s.joint('Hand', (-.40, .80, .40)); s.move(h, 6.5, 2.2, rz=[0, 10, -4, 6, 0], tall=[1, 1.10, 1.08, 1.08, 1]); s.paint('bonec', 'plain', C('#f0e8d8')); [s.tube([(-.36 + q * .014, .70, .40), (-.40 + q * .013, .90, .40)], .013, 'bonec', n=6, bone=h) for q in (-1, 1)]; ball(s, (-.41, .905, .40), (.040, .026, .044), 'bonec', n=9, k=5, bone=h); [s.tube([(-.44, .93, .40 + (k - 1.5) * .024), (-.50, .925, .40 + (k - 1.5) * .028), (-.515, .86, .40 + (k - 1.5) * .030)], [.011, .010, .008], 'bonec', n=5, bone=h) for k in range(4)]; s.fx('wisps', (-.3, .95, -.2), n=3, spread=.5, rise=.7)
    else:
        block(s, (0, .845, 0), (1.08, .13, 2.36), 'sto2', .03); pillow(s, (0, .945, -.86), (.56, .12, .36), 'sto', power=3.6); b = s.joint('Sleeper', (0, .92, 0)); s.move(b, 5.5 + i, None, tall=[1, 1.05, 1, .98])
        if i == 1:
            s.rings([s.ring((0, y, .05), a, c, 20) for y, a, c in ((.91, .30, .62), (1.02, .32, .66), (1.16, .24, .54), (1.24, .08, .30))], 'sto', crease=50, bone=b); ball(s, (0, 1.10, -.76), (.20, .17, .19), 'sto', n=15, k=9, bone=b); [s.tube([(q * .10, 1.22, -.78), (q * .14, 1.38, -.80)], [.060, .006], 'sto', n=5, bone=b) for q in (-1, 1)]; [s.tube(bend([(q * .10, 1.13, -.600), (q * .07, 1.115, -.588), (q * .04, 1.13, -.580)], 4), .008, 'night', n=5, bone=b, crease=80) for q in (-1, 1)]; ball(s, (0, 1.085, -.565), .016, 'night', n=7, k=4, bone=b); cane(s, [(.10, .98, .62), (.36, .96, .50), (.36, .95, .05)], [(0, .055), (1, .032)], 'sto', 10, 7, bone=b); fish_(s, (-.36, .96, -.40), .26, 'sto2', 'sto', None, 0); ball(s, (-.36, .955, .10), .070, 'sto2', n=11, k=7); s.fx('zzz', (0, 1.35, -.7), n=1, size=.13, rise=.4)
        else:
            s.rings([[(math.cos(t) * a, max(.905, .96 + d * .4 + math.sin(t) * d), z) for t in np.linspace(0, TAU, 15)[:-1]] for z, a, d in ((-.70, .12, .10), (-.56, .30, .16), (-.20, .28, .17), (.20, .26, .15), (.70, .28, .16) if i == 3 else (.70, .20, .13), (.98, .30, .15) if i == 3 else (.94, .15, .11))], 'sto', crease=50, bone=b); ball(s, (0, 1.09, -.84), (.135, .150, .165), 'sto', n=15, k=9, bone=b); [s.tube([(q * .27, 1.06, -.46), (q * .24, 1.16, -.14), (q * .03, 1.22, -.20)], [.075, .060, .040], 'sto', n=8, bone=b) for q in (-1, 1)]; [ball(s, (q * .045, 1.224, -.885), (.020, .008, .010), 'sto2', n=7, k=4, bone=b) for q in (-1, 1)]
            if i == 0:
                s.rings([s.ring((0, y, -.84), a, a * 1.1, 14) for y, a in ((1.02, .155), (1.14, .165), (1.22, .12))], 'sto2', cap0=False, cap1=False, crease=50, bone=b); s.tube([(0, 1.225, -.30), (0, 1.145, .66)], [.030, .020], 'sto2', n=6, bone=b); s.tube([(-.13, 1.212, -.12), (.13, 1.212, -.12)], .022, 'sto2', n=6, bone=b); d = s.joint('Dog', (0, .91, 1.0)); s.move(d, 6.0, 1.4, ry=[0, 18, -10, 0]); ball(s, (0, 1.0, 1.02), (.19, .11, .12), 'sto2', n=13, k=8, bone=d); ball(s, (.16, 1.08, .98), (.085, .080, .080), 'sto2', n=11, k=7, bone=d); [ball(s, (.16 + e * .07, 1.07, .97), (.024, .060, .034), 'sto', n=8, k=5, bone=d) for e in (-1, 1)]
            else:
                n = 24; ys = [.05 + (.09 if k % 6 == 3 else 0) for k in range(n)]; s.rings([[(math.cos(TAU * k / n) * r, 1.10 + math.sin(TAU * k / n) * r, -.93 - (y if y is not None else ys[k])) for k in range(n)] for r, y in ((.150, -.03), (.158, 0), (.166, None), (.152, None), (.140, -.02))], 'gold', cap0=False, cap1=False, crease=30, bone=b); flower(s, (0, 1.25, -.18), .11, 6, 'cloth2', 'gold', (0, 1, .1), b, .4, 2); s.fx('zzz', (0, 1.35, -.8), n=1, size=.13, rise=.4)


# ------------------------------------------------------------------ overhead
@prop('Hall', n=3, fix='ceiling', shade=False)
def Chandelier(s, i):
    """A great light, its middle at the origin, hung by its chains from y .62: 0 a honeycomb, with bees going home to it, 1 an open book whose pages are alight at the edges, 2 a squid of brass that holds its own ink."""
    if i == 0:
        bear(s); [s.tube([(math.cos(a) * .52, .02, math.sin(a) * .52), (0, .60, 0)], .010, 'gold', n=5) for a in np.linspace(0, TAU, 7)[:-1]]; ball(s, (0, .60, 0), .05, 'gold', n=9, k=6); s.tube([(0, .60, 0), (0, -.20, 0)], .014, 'gold', n=6); s.ringtube((0, .02, 0), .54, .030, 'gold', n=24, k=6, rot=(90, 0, 0))
        for k, (x, z) in enumerate([(0, 0)] + [(math.cos(a) * .44, math.sin(a) * .44) for a in np.linspace(math.pi / 6, TAU + math.pi / 6, 7)[:-1]] + [(math.cos(a) * .76, math.sin(a) * .76) for a in np.linspace(0, TAU, 7)[:-1]]):
            y = -.10 - .16 * (k == 0) + .10 * (k > 6); O = [(math.cos(a), math.sin(a)) for a in np.linspace(0, TAU, 7)[:-1]]; s.rings([[(x + c * r, y + h, z + d * r) for c, d in O] for r, h in ((.215, .12), (.235, .10), (.235, -.10), (.205, -.12), (.18, -.115), (.17, -.04))], 'gold' if k % 2 else 'copper', cap0=True, crease=20); s.rings([[(x + c * r, y + h, z + d * r) for c, d in O] for r, h in ((.178, -.05), (.178, -.10), (.09, -.15), (.01, -.17))], 'honey', cap0=False, crease=30); k > 6 and s.tube([(x * .72, .01, z * .72), (x * .84, .0, z * .84)], .020, 'gold', n=5)
        d = s.joint('Drip', (0, -.42, 0)); s.move(d, 5.0, None, tall=[1, 1.5, 1.9, .9, 1]); s.tube([(0, -.40, 0), (0, -.48, 0), (0, -.54, 0)], [.050, .020, .028], 'honey', n=8, bone=d); s.fx('bees', (0, -.2, 0), n=5, spread=.9, rise=.2); lit(s, (0, -.30, 0), 2.6, None, .30, '#ffc050')
    elif i == 1:
        READ.on(s); s.paint('pg', 'paper', C('#fff4d8'), lines=9); s.paint('fl', 'glow', C('#ffb040'), hot=C('#fff8d0')); [s.tube([(q * .78, .10, z), (q * .34, .66, z * .4), (0, .98, 0)], .010, 'gold', n=5) for q in (-1, 1) for z in (-.5, .5)]; ball(s, (0, .98, 0), .05, 'gold', n=9, k=6); s.tube([(0, .02, -.66), (0, .02, .66)], .050, 'leather', n=8)
        for q in (-1, 1):
            j = s.joint('Cover%d' % (q > 0), (0, .02, 0)); s.move(j, 5.0, None, rz=[0, q * 3, 0, q * -3]); s.sheet(lambda u, v, q=q: np.array([q * (.02 + 1.0 * u), .02 + .16 * math.sin(u * 2.2) - .02, (v - .5) * 1.30]), 7, 3, .035, 'b0', crease=60, bone=j); [s.sheet(lambda u, v, q=q, k=k: np.array([q * (.02 + (.95 - .05 * k) * u), .05 + (.17 + .055 * k) * math.sin(u * 2.3) + .012 * k, (v - .5) * 1.20]), 7, 3, .014, 'pg', crease=60, bone=j) for k in range(4)]
            for k in range(6):
                z = -.55 + .22 * k; x = q * .99; candle(s, (x, .125, z), .10, .020, 'gold', halo=.6, bone=j)
        P = s.joint('Page', (0, .12, 0)); s.move(P, 4.0, 1.8, rz=[-70, -30, 40, 72, 72, -70]); s.sheet(lambda u, v: np.array([.03 * math.sin(u * 3), .08 + .70 * u, (v - .5) * 1.1]), 6, 3, .010, 'pg', crease=60, bone=P); s.fx('letters', (0, .3, 0), n=4, spread=.7, rise=.8, size=.10); s.tube([(0, .0, 0), (0, -.46, .02)], .018, 'red', n=5); layers(s, [(-.05, 0), (.05, 0), (.05, -.16), (0, -.10), (-.05, -.16)], [(0, -.006), (0, .006)], 'red', (0, -.44, .02)); lit(s, (0, .05, 0), 2.6, None, .28)
    else:
        SEA.on(s); s.paint('sq', 'gilt', C(.90, .55, .32), deep=(.40, .16, .14)); s.paint('inkg', 'glass', C('#5a4ac8'), glow=.6); s.tube([(0, .62, 0), (0, .30, 0)], .012, 'gold', n=5); ball(s, (0, .62, 0), .05, 'gold', n=9, k=6); B = s.joint('Squid', (0, .30, 0)); s.move(B, 5.0, None, tall=[1, 1.04, 1, .97]); s.rings([s.ring((0, y, 0), r, r, 20) for y, r in ((.56, .03), (.46, .17), (.28, .26), (.10, .27), (-.02, .22), (-.10, .24), (-.18, .14))], 'sq', crease=50, bone=B); [blade(s, (q * .12, .44, 0), (q * .44, .30, 0), .30, 'sq', .1, B, n=4) for q in (-1, 1)]; [(ball(s, (q * .20, -.04, .13), .075, 'eyew', n=11, k=7, bone=B), ball(s, (q * .235, -.04, .185), .036, 'ink', n=9, k=5, bone=B)) for q in (-1, 1)]
        for k in range(8):
            a = TAU * (k + .5) / 8; d = np.array([math.cos(a), 0, math.sin(a)]); j = s.joint('Arm%d' % k, d * .14 + [0, -.12, 0], B); s.move(j, 5.0, None, k * .6, rx=[0, 2.5, 0, -2.5], rz=[0, 2.5, 0, -2.5]); L = .82 + .16 * (k % 2); cane(s, [d * .12 + [0, -.12, 0], d * L * .55 + [0, -.38, 0], d * L + [0, -.24, 0], d * (L + .06) + [0, -.02, 0]], [(0, .052), (1, .022)], 'sq', 14, 8, bone=j); p = d * (L + .06); turned(s, [(.02, -.02), (.075, .0), (.08, .012), (.008, .008)], 'sq', at=p, n=12, bone=j); candle(s, p + [0, -.004, 0], .16, .024, None, halo=.7, bone=j)
        turned(s, [(.05, -.34), (.11, -.32), (.13, -.24), (.07, -.17), (.05, -.13)], 'inkg', n=14, bone=B); s.fx('drips', (0, -.35, 0), n=2, size=.05, colour='#6a5ae0'); lit(s, (0, .1, 0), 2.6, None, .26)


@prop('Hall', n=2, ground=None)
def SideCurtain(s, i):
    """A curtain drawn to one side and tied, hung from the origin, 3.6 long, 1.7 across at the top: 0 velvet with a fringe and a tasselled rope, 1 silver gauze with moons in it. It stirs."""
    (PLAY, SWAN)[i].on(s); s.paint('fold', 'velvet', C(('#a81f34', '#8a6ad8')[i]), **({} if i == 0 else dict(motif='moon', motif_size=.26, motif_color='#e0d8ff'))); j = s.joint('Hem', (.4, -2.3, 0)); s.move(j, 5.0, None, rz=[0, 2.2, 0, -2.2], rx=[0, 1.6, 0, -1.6])
    def at(u, v):
        y = -3.58 * v; t = v / .62; w = 1.70 * (1 - .74 * math.sin(min(1, t) * math.pi / 2) ** 1.6) if t <= 1 else 1.70 * (.26 + .20 * ((v - .62) / .38)); x0 = .0 + (0 if t <= 1 else 0); return np.array([x0 + u * w, y - (.16 * u * math.sin(min(1, t) * math.pi) if t < 1 else 0), .09 * math.sin(u * math.pi * 7) * (1 - .35 * math.exp(-((v - .62) / .06) ** 2))])
    s.sheet(at, 29, 12, .016, 'fold', crease=80); s.tube([(-.08, .02, 0), (1.76, .02, 0)], .034, 'gold', n=7); [ball(s, (x, .02, 0), .056, 'gold', n=9, k=6) for x in (-.08, 1.76)]; [s.ringtube((.06 + .235 * k, .0, 0), .052, .010, 'gold', n=11, k=4, rot=(0, 90, 0)) for k in range(8)]
    s.tube([(-.02, -2.20, .0), (.08, -2.26, .14), (.40, -2.26, .15), (.50, -2.20, 0), (.40, -2.18, -.14), (.08, -2.18, -.13), (-.02, -2.20, 0)], .034, 'gold', n=7); t = s.joint('Tassel', (.24, -2.26, .15)); s.move(t, 3.6, None, rz=[0, 9, 0, -9]); s.tube([(.24, -2.25, .15), (.24, -2.46, .17)], .014, 'gold', n=5, bone=t); turned(s, [(.03, -2.46), (.06, -2.50), (.075, -2.70), (.02, -2.71)], 'gold', at=(.24, 0, .17), n=11, bone=t); [s.tube([at(u, 1.0) + [0, .03, 0], at(u, 1.0) + [0, -.05, 0]], [.014, .020], 'gold', n=5) for u in np.linspace(.02, .98, 15)] if i == 0 else s.fx('sparkle', (.5, -1.4, .15), n=2, spread=.5, rise=1.2)


# ------------------------------------------------------------------ what's left
@prop('Hall', n=3, solid=True)
def PillowFort(s, i):
    """A fort: 0 of patchwork over a clothes-horse, with a flag, 1 of sofa cushions, with a moat (a blue scarf), 2 a striped tent with a lantern in it and somebody's feet sticking out."""
    DOZE.on(s); q_ = np.random.default_rng(i); s.paint('quil', 'velvet', C('#c85a6a'), motif='quilt', motif_size=.30, patches=('#e8607a', '#f0b84a', '#4aa0a8', '#6a6ac8', '#f0e4d0', '#8ac06a')); s.paint('strip', 'velvet', C('#fff4e4'), motif='stripes', motif_size=.42, motif_color=('#fff', '#fff', '#4a90c8')[i], motif_w=.5)
    if i in (0, 2):
        H, W, D = (1.86, 1.45, 1.20) if i == 0 else (2.05, 1.35, 1.25)
        for z in (-D + .08, D - .08):
            [s.tube([(q * (W - .10), 0, z), (q * .05, H + .06, z), (-q * .10, H + .24, z)], .034, 'woody', n=7) for q in (-1, 1)]
        s.tube([(0, H + .02, -D - .10), (0, H + .02, D + .10)], .034, 'woodz', n=8); F = s.joint('Cloth', (0, H, 0)); s.move(F, 5.4, None, rz=[0, .7, 0, -.7])
        for q in (-1, 1):
            s.sheet(lambda u, v, q=q: np.array([q * (.03 + (W + .02) * v ** 1.0) + q * .05 * math.sin(v * math.pi), H + .045 - (H - .02) * v - .07 * math.sin(v * math.pi) * (.4 + .6 * math.sin(u * math.pi * 3) ** 2), (u - .5) * 2 * D]), 13, 8, .030, 'quil' if i == 0 else 'strip', bone=F, crease=60)
        s.sheet(lambda u, v: np.array([(u - .5) * 2 * (.06 + (W - .10) * v), H - (H - .02) * v, -D + .04 + .04 * math.sin(u * 9)]), 9, 6, .024, 'cloth', crease=60)
        [pillow(s, (x, .110, z), (.62, .20, .50), m, (0, a, 0), pipe='pipe') for k, (x, z, a, m) in enumerate(((-.40, -.55, 14, 'cloth2'), (.42, -.50, -20, 'accent')))]; s.sheet(lambda u, v: np.array([(u - .5) * 1.9, .022 + .006 * math.sin(u * 11), (v - .5) * 2.1]), 7, 5, .024, 'trim', crease=60)
        if i == 0:
            s.tube([(0, H - .02, D + .02), (0, H + .74, D + .02)], .018, 'woody', n=6); f = s.joint('Flag', (0, H + .6, D + .02)); s.move(f, 2.2, None, ry=[0, 22, -8, 14]); s.sheet(lambda u, v: np.array([.42 * u, H + .72 - .26 * v * (1 - u) - .13 * u, D + .02 + .03 * math.sin(u * 6)]), 6, 3, .012, 'cloth2', bone=f, crease=60); tome(s, (.10, .026, .30), (.30, .05, .22), 2, (0, 20, 0))
        else:
            L = s.joint('Lamp', (0, H, .20)); s.move(L, 3.6, None, rz=[0, 6, 0, -6]); s.tube([(0, H, .20), (0, H - .42, .20)], .008, 'rope', n=5, bone=L); turned(s, [(.03, -.12), (.10, -.09), (.11, .06), (.05, .12), (.02, .14)], 'glow', at=(0, H - .52, .20), n=12, bone=L); lit(s, (0, H - .52, .20), 1.8, L)
            for k, q in enumerate((-1, 1)):    # feet
                j = s.joint('Foot%d' % k, (.20 + q * .13, .10, .95)); s.move(j, 3.0, .9, k * .5, rx=[0, -12, 6, 0], rz=[0, q * 6, 0]); s.tube([(.20 + q * .13, .095, .55), (.20 + q * .13, .115, 1.16)], .075, 'strip', n=9); s.tube([(.20 + q * .13, .12, 1.14), (.20 + q * .13, .24, 1.24), (.20 + q * .14, .36, 1.26)], [.080, .075, .055], ('cloth', 'accent')[k], n=9, bone=j); ball(s, (.20 + q * .13, .12, 1.18), .085, ('cloth', 'accent')[k], n=10, k=7, bone=j)
        s.fx('zzz' if i == 2 else 'stars', (0, 1.0, .4), n=1, size=.13, spread=.3)
    else:
        for x, z, w, d, h, m in ((-1.15, -.55, .34, 1.1, .78, 'cloth'), (1.15, -.55, .34, 1.1, .78, 'cloth2'), (-1.15, .62, .34, .9, .70, 'accent'), (1.15, .62, .34, .9, .74, 'cloth'), (0, -1.02, 2.0, .34, .84, 'accent')):
            pillow(s, (x, h * .28, z), (w, h * .56, d), m, power=5.0, n=16, puff=.4); pillow(s, (x, h * .60, z), (w * .94, h * .52, d * .92), ('cloth2', 'cloth', 'trim')[int(q_.integers(3))], power=5.0, n=16, puff=.4)
        R = s.joint('Roof', (0, 1.02, -.2)); s.move(R, 5.0, None, rz=[0, .8, 0, -.8]); s.sheet(lambda u, v: np.array([(u - .5) * 2.75, (.74 + .26 * v) + .16 * math.sin(u * math.pi) * (1 - .3 * v) + .02 * math.sin(v * 9) - .24 * max(0, abs(2 * u - 1) - .82) / .18, -1.18 + 2.06 * v]), 15, 8, .040, 'quil', crease=60, bone=R)
        for q in (-1, 1):
            [pillow(s, (q * (.98 + .02 * k), 1.090 + .115 * k, .92 - .02 * k), (.34 - .05 * k, .14, .34 - .05 * k), ('cloth2', 'trim', 'accent')[k], power=3.0, n=14, pipe='pipe') for k in range(3)]; block(s, (q * 1.00, .52, .92), (.30, 1.04, .30), 'cloth2', .05)
        s.paint('moat', 'velvet', C('#4a90e0')); P = [(math.cos(a) * 1.60, .030, .05 + math.sin(a) * 1.45) for a in np.linspace(-1.1, math.pi + 1.1, 26)]; s.tube(P, .11, 'moat', n=7, flat=(1.5, .28), crease=70); bt = s.joint('Boat', (.2, .05, 1.48)); s.move(bt, 3.0, None, rz=[0, 6, 0, -6]); s.paint('pap', 'paper', C('#fffaf0')); layers(s, [(-.16, 0), (.16, 0), (.24, .11), (-.24, .11)], [(0, -.05), (.0, .05)], 'pap', (.2, .055, 1.49), bone=bt); layers(s, [(-.09, 0), (.09, 0), (0, .20)], [(0, -.008), (0, .008)], 'pap', (.2, .13, 1.49), bone=bt); s.fx('crowns', (0, 1.4, .3), n=1, size=.14, near=3.0)


@prop('Hall', n=3, solid=.85)
def Dummy(s, i):
    """Somebody to practise on: 0 straw, with a bucket for a helmet, who takes it well, 1 a wooden bear on a spring, 2 a scarecrow in a cardboard dragon, who's having the time of his life."""
    TREE.on(s); s.paint('straw', 'rope', C('#e8c870'), turns=14); s.paint('sack', 'velvet', C('#d8b888')); j = s.joint('Body', (0, .12, 0)); s.move(j, 5.0, 1.4, rz=[0, 9, -7, 4, -2, 0]); s.move(j, 2.0, 1.2, near=2.2, rz=[0, 14, -11, 6, -3, 0]); turned(s, [(.40, 0), (.44, .03), (.30, .10), (.12, .16)], 'woodx', n=16, crease=40)
    if i == 1:
        s.paint('ber', 'oak', C('#b07a4a'), grain='y'); [s.ringtube((0, .20 + .07 * k, 0), .15, .022, 'steel', n=18, k=5, rot=(90 + 5 * (-1) ** k, 0, 0), bone=j) for k in range(5)]; s.tube([(0, .1, 0), (0, .60, 0)], .035, 'iron', n=7, bone=j); s.rings([s.ring((0, y, 0), a, c, 16) for y, a, c in ((.50, .20, .18), (.58, .30, .26), (.92, .32, .28), (1.22, .24, .21), (1.30, .14, .13))], 'ber', crease=40, bone=j); ball(s, (0, 1.52, 0), (.26, .24, .24), 'ber', n=14, k=9, bone=j); [ball(s, (q * .20, 1.72, 0), (.09, .09, .05), 'ber', n=10, k=6, bone=j) for q in (-1, 1)]; ball(s, (0, 1.46, .20), (.12, .09, .08), 'palex', n=11, k=7, bone=j); ball(s, (0, 1.50, .275), (.034, .024, .020), 'nose', n=8, k=5, bone=j); [ball(s, (q * .09, 1.58, .212), .024, 'nose', n=8, k=5, bone=j) for q in (-1, 1)]; [(s.tube([(q * .24, 1.10, 0), (q * .60, 1.24, .10)], [.080, .060], 'ber', n=9, bone=j), ball(s, (q * .62, 1.25, .11), .085, 'ber', n=10, k=7, bone=j)) for q in (-1, 1)]
        [turned(s, [(r, 0), (r, .012), (r - .05, .014)], m, at=(0, .94, .262 + .010 * k), rot=(78, 0, 0), n=18, bone=j) for k, (r, m) in enumerate(((.20, 'red'), (.135, 'white'), (.07, 'red')))]
    else:
        s.tube([(0, .05, 0), (0, 1.40, 0)], .050, 'woody', n=8, bone=j); s.rings([s.ring((0, y, 0), a, c, 16) for y, a, c in ((.62, .12, .11), (.72, .25, .21), (1.05, .29, .23), (1.32, .22, .18), (1.40, .10, .10))], 'sack', crease=50, bone=j); [s.belt((0, y, 0), r, r * .82, .045, .012, 'rope', n=16, bone=j) for y, r in ((.74, .252), (1.33, .215))]; s.tube([(-.72, 1.26, 0), (.72, 1.26, 0)], .040, 'woodx', n=8, bone=j)
        for q in (-1, 1):
            [s.tube([(q * .68, 1.26, 0), (q * (.86 + .04 * (k % 2)), 1.26 + (k - 2.5) * .050, .04 * math.sin(k * 2.1))], [.016, .004], 'straw', n=4, bone=j) for k in range(6)]; s.tube([(q * .22, 1.26, 0), (q * .64, 1.26, 0)], [.10, .085], 'sack' if i == 0 else 'cloth', n=10, bone=j)
        [s.tube([(math.cos(a) * .10, .66, math.sin(a) * .10), (math.cos(a) * .24, .42, math.sin(a) * .22)], [.018, .005], 'straw', n=4, bone=j) for a in np.linspace(0, TAU, 9)[:-1]]
        [turned(s, [(r, 0), (r, .012), (r - .04, .014)], m, at=(0, 1.02, .222 + .010 * k), rot=(90, 0, 0), n=18, bone=j) for k, (r, m) in enumerate(((.17, 'red'), (.115, 'white'), (.06, 'red')))]; ball(s, (0, 1.60, 0), (.20, .22, .19), 'sack', n=14, k=9, bone=j); [s.tube([(q * .075 + a * .030, 1.63 + b * .030, .178), (q * .075 - a * .030, 1.63 - b * .030, .178)], .008, 'ink', n=4, bone=j) for q in (-1, 1) for a, b in ((1, 1), (1, -1))]; s.tube(bend([(-.08, 1.535, .172), (0, 1.505, .182), (.08, 1.535, .172)], 6), .009, 'ink', n=5, bone=j, crease=80)
        if i == 0:
            s.rings([s.ring((0, y, -.02), r, r, 18) for y, r in ((1.69, .186), (1.71, .194), (1.97, .152), (1.98, .135))], 'steel', cap0=False, crease=40, bone=j); s.tube(bend([(-.183, 1.74, -.02), (-.18, 2.12, -.10), (.18, 2.12, -.10), (.183, 1.74, -.02)], 8), .010, 'iron', n=5, bone=j)
        else:
            s.paint('box', 'plain', C('#c89a5a')); s.paint('gre', 'glaze', C('#5aa84a')); s.rings([s.ring((0, y, -.02), a, c, 4, phase=math.pi / 4) for y, a, c in ((1.74, .32, .32), (2.02, .29, .29))], 'box', crease=20, bone=j); block(s, (0, 1.82, .30), (.34, .16, .30), 'box', .008, bone=j); [s.tube([(-.13 + .052 * k, 1.75, .445), (-.13 + .052 * k, 1.70, .45)], [.020, .002], 'white', n=4, bone=j) for k in range(6)]; [ball(s, (q * .13, 1.97, .20), .055, 'white', n=9, k=6, bone=j) for q in (-1, 1)]; [ball(s, (q * .13, 1.98, .245), .026, 'ink', n=7, k=5, bone=j) for q in (-1, 1)]; [layers(s, [(-.06, 0), (.06, 0), (0, .15)], [(0, -.012), (0, .012)], 'gre', (0, 2.0 - .10 * max(0, k - 1), -.10 - .10 * k), (0, 90, 0), bone=j) for k in range(2)]; [blade(s, (q * .22, 1.30, -.12), (q * .74, 1.66, -.28), .34, 'gre', .10, j) for q in (-1, 1)]
    s.fx('crumbs', (0, 1.0, .2), n=2, spread=.2, rise=.1, near=2.2, colour='#e8c870')


@prop('Hall', n=2, solid=.8)
def StormCoil(s, i):
    """A coil for catching what the storm drops, 3.3 high: 0 with a ball on top, 1 a small one, its hair on end."""
    GALE.on(s); s.paint('zap', 'glow', C('#a0a8ff'), hot=C('#ffffff')); H = (2.7, 2.2)[i]; turned(s, [(.40, 0), (.44, .03), (.42, .10), (.26, .16), (.18, .24)], 'darkx', n=20, crease=50); [turned(s, [(.13, 0), (.19, .03), (.19, .07), (.13, .10)], 'china', at=(0, .235 + .094 * k, 0), n=16) for k in range(3)]; s.tube([(0, .45, 0), (0, H, 0)], .085, 'darky', n=12); m = int(H * 11); s.tube([(math.cos(k * .62) * (.125 - .02 * k / (m * 10 / 6)), .62 + (H - .80) * k / (m * 1.65), math.sin(k * .62) * (.125 - .02 * k / (m * 10 / 6))) for k in range(int(m * 1.65))], .016, 'copper', n=5, crease=80)
    if i == 0:
        b = s.joint('Ball', (0, H + .20, 0)); s.move(b, 9.0, None, ry=[0, 360]); ball(s, (0, H + .20, 0), .27, 'silver', n=20, k=12, bone=b); s.ringtube((0, H + .20, 0), .275, .018, 'gold', n=26, k=5, rot=(90, 0, 0), bone=b); s.ringtube((0, H - .04, 0), .22, .050, 'copper', n=22, k=7, rot=(90, 0, 0)); [s.tube([(0, H - .04, 0), (math.cos(a) * .22, H - .04, math.sin(a) * .22)], .016, 'copper', n=5) for a in np.linspace(0, TAU, 5)[:-1]]
        for k in range(3):
            a = k * 2.1; z = s.joint('Arc%d' % k, (0, H + .20, 0)); s.move(z, .9 + .2 * k, None, k * .3, ry=[0, 120, 200, 360], tall=[1, .8, 1.15, 1]); q = np.random.default_rng(k); P = [np.array([math.cos(a) * d, H + .20 + d * .5 + q.uniform(-.05, .05), math.sin(a) * d]) for d in (.15, .32, .44, .55, .68)]; s.tube(P, [.016, .014, .012, .009, .003], 'zap', n=4, crease=20, bone=z)
    else:
        ball(s, (0, H + .10, 0), .17, 'copper', n=16, k=10); eyes(s, (0, H + .12, .150), .055, .032, '#3a3a9a', 'copper', name='CLid'); s.tube(bend([(-.035, H + .040, .155), (0, H + .030, .160), (.035, H + .045, .155)], 5), .008, 'ink', n=5, crease=80); h = s.joint('Hair', (0, H + .16, 0)); s.move(h, .8, None, tall=[1, 1.12, .94, 1.08]); [s.tube([(math.cos(a) * .10, H + .22, math.sin(a) * .10 - .02), (math.cos(a) * .22, H + .42 + .05 * (k % 3), math.sin(a) * .22 - .02), (math.cos(a) * .26, H + .60 + .07 * (k % 3), math.sin(a) * .26 - .02)], [.020, .014, .003], 'zap', n=4, bone=h) for k, a in enumerate(np.linspace(0, TAU, 10)[:-1])]
    s.fx('bolts', (0, H + .20, 0), n=3, size=.34, spread=.40, rise=.2); lit(s, (0, H + .2, 0), 1.3, None, .25, '#a0a8ff')


@prop('Hall', n=4, solid=.85)
def Bust(s, i):
    """A head of somebody the castle's proud of, on a column 1.9 high: 0 an owl in a scholar's cap, 1 a hare with a monocle, 2 a crocodile in a ruff, 3 a ram who wrote a great deal. They turn, when you've gone past."""
    HAIL.on(s); s.paint('mar', 'marble', C(('#ece4f0', '#f0e8dc', '#d8e8dc', '#e8dcd4')[i])); s.paint('col', 'marble', C(('#9a88b8', '#b8987a', '#7aa08a', '#a87a7a')[i])); turned(s, [(.32, 0), (.32, .06), (.25, .10), (.20, .16), (.185, .90), (.22, .98), (.29, 1.02), (.30, 1.10), (.28, 1.12)], 'col', n=16, crease=40); s.belt((0, .55, 0), .190, .190, .05, .010, 'gold', n=16); s.rings([s.ring((0, y, z), a, c, 18) for y, a, c, z in ((1.10, .15, .13, 0), (1.18, .17, .14, 0), (1.30, .24, .16, 0), (1.42, .20, .14, 0), (1.50, .10, .10, 0))], 'mar', crease=50); h = s.joint('Head', (0, 1.48, 0)); s.look(h, 7.0, 55, 8); s.tube([(0, 1.44, 0), (0, 1.60, .01)], [.10, .095], 'mar', n=12, bone=h)
    if i == 0:
        ball(s, (0, 1.70, .01), (.19, .18, .17), 'mar', n=16, k=10, bone=h); [(turned(s, [(.075, 0), (.085, .015), (.055, .022)], 'mar', at=(q * .075, 1.72, .155), rot=(90, 0, 0), n=16, bone=h), ball(s, (q * .075, 1.72, .165), (.034, .034, .014), 'gold', n=10, k=5, bone=h)) for q in (-1, 1)]; s.tube([(0, 1.69, .17), (0, 1.635, .225)], [.030, .004], 'col', n=6, bone=h); block(s, (0, 1.90, 0), (.40, .022, .40), 'col', .004, (0, 45, 0), bone=h); turned(s, [(.13, 1.82), (.14, 1.89), (.02, 1.90)], 'col', n=16, bone=h); t = s.joint('Tassel', (.16, 1.91, .10), h); s.move(t, 3.0, None, rz=[0, 9, 0, -9]); s.tube([(0, 1.915, 0), (.17, 1.915, .11)], .006, 'gold', n=4, bone=h); s.tube([(.17, 1.915, .11), (.18, 1.76, .12)], [.006, .018], 'gold', n=5, bone=t)
    elif i == 1:
        ball(s, (0, 1.70, .01), (.145, .155, .15), 'mar', n=15, k=9, bone=h); ball(s, (0, 1.65, .13), (.085, .065, .070), 'mar', n=12, k=7, bone=h); ball(s, (0, 1.675, .195), (.022, .015, .012), 'col', n=8, k=4, bone=h); [s.tube([(q * .06, 1.82, -.01), (q * .10, 2.04, -.05), (q * .13, 2.22, -.12)], [.045, .050, .008], 'mar', n=8, flat=(1, .5), bone=h) for q in (-1, 1)]; [ball(s, (q * .070, 1.735, .125), (.026, .030, .016), 'col', n=9, k=5, bone=h) for q in (-1, 1)]; s.ringtube((.070, 1.735, .146), .042, .007, 'gold', n=16, k=5, bone=h); s.tube([(.112, 1.735, .143), (.15, 1.60, .10), (.12, 1.42, .13)], .004, 'gold', n=4, bone=h)
    elif i == 2:
        ball(s, (0, 1.70, -.02), (.15, .12, .15), 'mar', n=14, k=8, bone=h); s.tube([(0, 1.71, .08), (0, 1.70, .26), (0, 1.69, .44)], [.10, .075, .060], 'mar', n=11, flat=(1.1, .55), bone=h); jw = s.joint('Jaw', (0, 1.66, .06), h); s.move(jw, 6.0, .8, rx=[0, 9, 0, 5, 0]); s.tube([(0, 1.655, .06), (0, 1.645, .26), (0, 1.640, .42)], [.085, .062, .048], 'mar', n=10, flat=(1.1, .45), bone=jw); [s.tube([(q * .058, 1.675, .16 + .06 * k), (q * .062, 1.645, .16 + .06 * k)], [.010, .002], 'white', n=4, bone=h) for q in (-1, 1) for k in range(5)]; [(ball(s, (q * .085, 1.80, .04), .045, 'mar', n=9, k=6, bone=h), ball(s, (q * .098, 1.81, .075), .018, 'gold', n=7, k=5, bone=h)) for q in (-1, 1)]; n = 40; s.rings([[(math.cos(TAU * k / n) * r, 1.50 + dy + .030 * math.sin(k * TAU / 5) * f, math.sin(TAU * k / n) * r) for k in range(n)] for r, dy, f in ((.10, .03, .2), (.25, .035, 1), (.26, .0, 1), (.10, -.03, .2))], 'white', crease=60)
    else:
        ball(s, (0, 1.70, 0), (.15, .165, .15), 'mar', n=15, k=9, bone=h); s.tube([(0, 1.69, .08), (0, 1.62, .20)], [.095, .068], 'mar', n=11, bone=h); ball(s, (0, 1.615, .225), (.050, .036, .030), 'col', n=9, k=5, bone=h)
        for q in (-1, 1):
            s.tube([(q * (.11 + .11 * math.sin(u * 5.2) * (1 - .5 * u) + .05 * u), 1.80 + .11 * math.cos(u * 5.2) * (1 - .45 * u) - .11 + .02 * u, -.03 + .10 * u) for u in np.linspace(0, 1, 13)], [(0, .055), (1, .010)], 'col', n=8, crease=60, bone=h); ball(s, (q * .078, 1.735, .115), (.022, .024, .014), 'gold', n=8, k=5, bone=h)
        [ball(s, (math.sin(a) * .085, 1.84 + .02 * math.cos(a * 2), math.cos(a) * .080 - .01), .058, 'mar', n=8, k=5, bone=h) for a in np.linspace(0, TAU, 8)[:-1]]; [s.tube([(x, 1.57, .16), (x * .6, 1.44 - .03 * (x == 0), .20)], [.030, .008], 'mar', n=6, bone=h) for x in (-.05, 0, .05)]


@prop('Hall', n=3, solid=.8)
def FireBowl(s, i):
    """Fire in a bowl, 1.5 high: 0 held up by three salamanders, 1 in an iron tulip, 2 a cauldron somebody's hung on a dragon's claw."""
    FORGE.on(s); s.paint('fl', 'glow', C('#ff8a2a'), hot=C('#fff0a0')); s.paint('fl2', 'glow', C('#ffd040'), hot=C('#ffffff')); s.paint('sala', 'velvet', C('#d8502a')); y = (.92, .98, .94)[i]
    if i == 0:
        turned(s, [(.34, 0), (.38, .02), (.30, .08), (.12, .12)], 'rock', n=18); turned(s, [(.12, .70), (.34, .80), (.44, .94), (.42, .96), (.30, .86), (.06, .82)], 'copper', n=22, crease=50); s.tube([(0, .08, 0), (0, .76, 0)], .055, 'copper', n=10)
        for k in range(3):
            a = TAU * k / 3 + .4; d = np.array([math.sin(a), 0, math.cos(a)]); e = np.array([math.cos(a), 0, -math.sin(a)]); j = s.joint('Sal%d' % k, d * .30 + [0, .1, 0]); s.move(j, 5.0 + k, 1.2, k * 1.1, rx=[0, 3, -2, 0]); s.tube([d * .12 + e * .20 + [0, .10, 0], d * .34 + [0, .10, 0], d * .28 + [0, .34, 0], d * .20 + [0, .58, 0], d * .37 + [0, .82, 0], d * .45 + [0, .89, 0]], [.018, .055, .075, .070, .052, .046], 'sala', n=10, bone=j); h = d * .47 + [0, .90, 0]; ball(s, h, (.075, .058, .085), 'sala', n=11, k=7, rot=(0, math.degrees(a), 0), bone=j); [ball(s, h + e * q * .045 + d * .035 + [0, .035, 0], .020, 'gold', n=7, k=5, bone=j) for q in (-1, 1)]; [s.tube([d * .26 + e * q * .05 + [0, .52, 0], d * .30 + e * q * .16 + [0, .62, 0], d * .34 + e * q * .13 + [0, .76, 0]], [.030, .022, .014], 'sala', n=6, bone=j) for q in (-1, 1)]
    elif i == 1:
        turned(s, [(.30, 0), (.33, .02), (.08, .08), (.045, .16)], 'iron', n=16); s.tube([(0, .1, 0), (0, .72, 0)], .038, 'iron', n=8); [blade(s, (0, .30, 0), (math.sin(a) * .42, .72, math.cos(a) * .42), .16, 'iron', .22) for a in (.4, 3.5)]; turned(s, [(.05, .70), (.24, .76), (.28, .90), (.20, .92), (.04, .84)], 'iron', n=16); [blade(s, (math.sin(a) * .14, .72, math.cos(a) * .14), (math.sin(a) * .44, 1.16, math.cos(a) * .44), .34, 'copper', -.26, n=5) for a in np.linspace(0, TAU, 7)[:-1]]
    else:
        s.paint('scal', 'glaze', C('#5a8a4a'), motif='scallops', motif_size=.10, motif_color='#3a5a34', around=8); turned(s, [(.36, 0), (.40, .02), (.28, .10), (.14, .14)], 'rock', n=16); s.tube([(0, .08, -.10), (0, .44, -.14), (0, .62, -.06)], [.14, .10, .13], 'scal', n=12)
        for a in (0, 2.09, 4.19):
            d = np.array([math.sin(a), 0, math.cos(a)]); s.tube([(0, .60, -.04), d * .30 + [0, .60, 0], d * .47 + [0, .80, 0], d * .40 + [0, 1.00, 0]], [.085, .070, .055, .030], 'scal', n=8); s.tube([d * .41 + [0, .99, 0], d * .30 + [0, 1.10, 0]], [.030, .003], 'gold', n=6)
        turned(s, [(.10, .62), (.30, .68), (.36, .84), (.30, .97), (.33, 1.00), (.30, 1.01), (.26, .95), (.05, .90)], 'iron', n=20, crease=50)
    f = s.joint('Fire', (0, y, 0)); s.move(f, 1.1, None, tall=[1, 1.14, .93, 1.08], rz=[0, 4, -4, 0])
    for k in range(5):
        a = k * 2.4; r = .13 * (k > 0); p = np.array([math.cos(a) * r, y - .06, math.sin(a) * r]); h_ = .56 if k == 0 else .34; s.tube([p, p + [.03 * math.sin(k), h_ * .35, .02], p + [-.03, h_ * .7, 0], p + [.02, h_, 0]], [.11 if k == 0 else .075, .10 if k == 0 else .065, .045, .002], ('fl2', 'fl')[k % 2] if k else 'fl', n=7, bone=f, crease=40)
    turned(s, [(.27, y - .06), (.10, y + .0), (.01, y + .01)], 'fl', n=16); lit(s, (0, y + .25, 0), 1.9, f, .34, '#ff9a40'); s.fx('sparks', (0, y + .3, 0), n=5, spread=.16, rise=.6, size=.04); s.fx('smoke', (0, y + .55, 0), n=1, size=.20, rise=.5)


@prop('Hall', n=2, ground=None)
def HeartCrystal(s, i):
    """The two great crystals, 3.4 high about the origin: 0 the Commons', in the hollow of the great tree, which has grown in to hold it (the boughs run out to 2.1, into the trunk), turning over in its sleep, 1 the Grotto's, grown up out of the sea bed with everybody it's ever sheltered still about it."""
    (TREE, SEA)[i].on(s); s.paint('cry', 'glass', C(('#ffd870', '#6ae8e0')[i]), glow=.75); s.paint('cry2', 'glass', C(('#ffb0d8', '#8ab0ff')[i]), glow=.75); s.paint('core', 'glow', C(('#fff0b0', '#c0fff4')[i]), hot=C('#ffffff')); q_ = np.random.default_rng(i)
    def shard(c, d, L, r, m, n=6, bone=None):
        c, d = np.array(c, float), np.array(d, float); d /= np.linalg.norm(d); u = np.cross(d, [0.1, .2, 1.]); u /= np.linalg.norm(u); w = np.cross(d, u); g = lambda t, k: [tuple(c + d * t + (u * math.cos(TAU * a / n) + w * math.sin(TAU * a / n)) * k) for a in range(n)]; s.rings([g(-L * .34, r * .30), g(-L * .18, r * .92), g(L * .18, r), g(L * .40, r * .62), g(L * .5, r * .03)], m, crease=15, bone=bone)
    if i == 0:
        j = s.joint('Heart', (0, 0, 0)); s.move(j, 22.0, None, ry=[0, 360]); shard((0, .10, 0), (0, 1, 0), 3.0, .62, 'cry', 7, j); [shard((math.cos(a) * .42, -.36 + .22 * (k % 2), math.sin(a) * .42), (math.cos(a) * .55, .75, math.sin(a) * .55), 1.35 - .2 * (k % 2), .26, ('cry2', 'cry')[k % 2], 6, j) for k, a in enumerate(np.linspace(0, TAU, 7)[:-1])]
        for k in range(5):                     # boughs, grown in from the inside of the trunk to hold it
            a = TAU * k / 5 + .3; at = lambda t, r, y: (math.cos(a + t) * r, y, math.sin(a + t) * r); P = bend([at(0, 2.15, .84), at(.15, 1.55, .42), at(.45, 1.12, -.25), at(.85, .72, -.86), at(1.2, .10, -1.14)], 16); s.tube(P, [(0, .15), (.5, .095), (1, .060)], 'woodt', n=9, crease=60); [blade(s, P[m], np.array(P[m]) + [.10 * math.sin(m * 2.1), .24, .10 * math.cos(m * 2.1)], .16, 'leaf', .2, n=3) for m in (3, 5, 7, 9, 11)]; Q = bend([P[7], at(.55, .82, .10), at(.75, .66, .50), at(.90, .74, .78)], 7); s.tube(Q, [(0, .055), (1, .010)], 'woodt', n=7, crease=60); [blade(s, Q[m], np.array(Q[m]) + [.08 * math.sin(m * 3.), .16, .08 * math.cos(m * 3.)], .11, 'leaf', .2, n=3) for m in (4, 6, 7)]
        s.rings([s.ring((0, y, 0), r, r, 14) for y, r in ((-1.42, .03), (-1.30, .14), (-1.12, .26), (-.94, .30), (-.80, .20), (-.78, .05))], 'woodt', crease=50); s.fx('sparkle', (0, .2, 0), n=6, spread=1.0, rise=1.2, size=.14); s.fx('leaves', (0, .8, 0), n=3, spread=1.0, rise=1.6); s.fx('runes', (0, -.3, 0), n=8, spread=1.3, size=.16)
    else:
        s.rings([[(math.cos(a) * r * (1 + .12 * math.sin(3 * a + r * 3)), y, math.sin(a) * r * (1 + .12 * math.sin(3 * a + r * 3))) for a in np.linspace(0, TAU, 19)[:-1]] for r, y in ((1.36, -1.70), (1.26, -1.48), (.92, -1.22), (.50, -1.06), (.04, -1.02))], 'rock', cap0=False, crease=40); shard((0, .10, 0), (.05, 1, .04), 3.0, .52, 'cry', 6); [shard((math.cos(a) * .50, -.72 + .12 * (k % 3), math.sin(a) * .50), (math.cos(a) * .62, .9, math.sin(a) * .62), 1.75 - .28 * (k % 3), .24, ('cry2', 'cry', 'cry2')[k % 3], 6) for k, a in enumerate(np.linspace(.3, TAU + .3, 8)[:-1])]
        for k, (a, m) in enumerate(((.9, 'cloth2'), (2.6, 'cloth'), (4.4, 'accent'))):
            st = s.joint('Star%d' % k, (math.cos(a) * 1.0, -1.18, math.sin(a) * 1.0)); s.move(st, 6.0 + k, 1.4, k * 1.1, ry=[0, 16, -10, 0]); layers(s, sized(loop(star(1.0, .46, 5), 2), .20), [(0, -.06), (.03, .03), (.07, .05)], m, (math.cos(a) * 1.0, -1.27, math.sin(a) * 1.0), (-62, 90 - math.degrees(a), 0), bone=st, crease=70)
        s.fx('minnows', (0, .2, 0), n=7, spread=1.2, rise=.5, size=.18); s.fx('bubbles', (0, -1.0, 0), n=7, spread=1.0, rise=2.4, size=.11); [s.tube([(math.cos(a) * 1.05, -1.40, math.sin(a) * 1.05), (math.cos(a) * 1.18 + .06, -.90, math.sin(a) * 1.18), (math.cos(a) * 1.10, -.30, math.sin(a) * 1.10)], [.030, .026, .006], 'leaf', n=5) for a in np.linspace(0, TAU, 10)[:-1]]
    lit(s, (0, .1, 0), 3.6, None, .30, ('#ffe0a0', '#90fff0')[i]); s.fx('ray', (0, .4, 0), n=1, size=1.4, rise=2.4)
