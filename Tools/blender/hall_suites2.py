"""What each of the four suites has besides its bed: a hearth, a bath and somewhere to make breakfast, none of them like the next one's (family Hall).
Hearths: 3.6 wide, the opening 2 wide and .72 deep, their backs at z 0. Baths: 1.9 along x. Kitchens: 3.2 wide, .8 deep, 2.4 high, the wall behind them at z -.4."""
import math

import numpy as np

from fine import *
from hall_kit import *
from hall_cafe import CAKE
from hall_suites import NIGHT, ROSE, SEAG, STAR
from hall_tree import birds_, twigs
from hall_upper import CATS
from props import prop


# ------------------------------------------------------------------ what they're made with
HEART_ = loop([(0, -1), (.98, .12), (.80, .80), (.38, .86), (0, .48), (-.38, .86), (-.80, .80), (-.98, .12)], 3)


def firebox(s, w=1.0, h=1.75, d=.72, top=.45):
    """The hole the fire's in: sooty sides and back under an arch, logs on their dogs, embers. top: how much of its height the arch takes."""
    s.paint('soot', 'stone', C(.13, .10, .11), crack=7.); s.paint('ember', 'glow', C('#ff7a2a'), hot=C('#ffd070')); A = [(w * math.cos(a), h - top + top * math.sin(a)) for a in np.linspace(0, math.pi, 11)]; P = [(w, 0.)] + A + [(-w, 0.)]; m = len(P)
    s.sheet(lambda u, v: np.array([P[int(round(u * (m - 1)))][0], P[int(round(u * (m - 1)))][1], .03 + (d - .03) * v]), m, 2, .05, 'soot', crease=60); board(s, P[::-1] if P[0][0] < 0 else P, .04, 'soot', (0, 0, .035), bevel=.002)
    s.rings([[(math.cos(a) * x, y, d * .56 + math.sin(a) * z) for a in np.linspace(0, TAU, 15)[:-1]] for y, x, z in ((.0, .60, .24), (.10, .56, .22), (.17, .36, .13), (.19, .02, .02))], 'ember', crease=40)
    for x in (-.42, .42):
        s.tube([(x, .22, d * .24), (x, .22, d * .92), (x, .40, d * 1.0)], .022, 'iron', n=6); s.tube([(x, .22, d * .80), (x, .0, d * .86)], .020, 'iron', n=6); s.tube([(x, .22, d * .28), (x, .0, d * .26)], .020, 'iron', n=6); ball(s, (x, .43, d * 1.0), .040, 'gold', n=9, k=6)
    for k, (z, y, a, r) in enumerate(((d * .40, .30, 4, .078), (d * .68, .29, -5, .070), (d * .54, .41, -14, .062))):
        t = math.radians(a); c = np.array([math.cos(t), 0, math.sin(t)]) * .56; p = np.array([0, y, z]); s.tube([p - c, p + [0, .012, 0], p + c], [r, r * 1.08, r * .94], ('darkx', 'soot', 'darkx')[k], n=8, crease=60); [ball(s, p + q * c, (.012, r * .84, r * .84), 'palex', n=8, k=4) for q in (-1, 1)]


def arch_(w, h, top, n=11, a0=0.0):
    """An opening's outline, from the right foot over to the left one."""
    return [(w, 0.)] + [(w * math.cos(a), h - top + top * math.sin(a)) for a in np.linspace(a0, math.pi - a0, n)] + [(-w, 0.)]


def face_of(s, w, h, top, W, H, z, thick, mat, bone=None):
    """A wall with that opening in it, W across and H high, its front at z."""
    A = arch_(w, h, top); m = len(A)
    O = [None] * m; O[0] = (W / 2, 0.); O[-1] = (-W / 2, 0.); O[1] = (W / 2, h - top); O[-2] = (-W / 2, h - top)
    for k in range(2, m - 2):
        O[k] = (float(np.clip(A[k][0] * W / 2 / w, -W / 2, W / 2)), H)
    s.sheet(lambda u, v: np.array([*(np.array(A[int(round(u * (m - 1)))]) * (1 - v) + np.array(O[int(round(u * (m - 1)))]) * v), z]), m, 2, thick, mat, crease=30, bone=bone)


def chimney(s, W, H, mat, w=1.0, h=1.75, d=.64):
    """The brickwork round the hole: a pier each side of it, and what's over it."""
    [block(s, (q * (W / 2 + w) / 2, H / 2, d / 2), (W / 2 - w - .03, H, d), mat, .008) for q in (-1, 1)]; block(s, (0, (H + h) / 2 + .02, d / 2), (w * 2 + .10, H - h - .04, d - .01), mat, .008)


def mantel(s, w, d, y, mat, t=.085, edge='gold'):
    block(s, (0, y, d / 2), (w, t, d), mat, .020); block(s, (0, y - t * .85, d / 2 - .02), (w * .95, t * .7, d - .05), mat, .014); edge and s.tube([(-w / 2 + .02, y - .002, d + .002), (w / 2 - .02, y - .002, d + .002)], .012, edge, n=6)


def cupboards(s, x0, x1, n, h=.88, d=.70, body='dplanky', front='woody', top='stone', knob='gold', z=0.0, over=.04):
    """Cupboards under a worktop, n doors; each door's a panel in a frame."""
    w = (x1 - x0) / n; block(s, ((x0 + x1) / 2, h / 2 + .02, z - .02), (x1 - x0, h - .06, d - .06), body, .010); block(s, ((x0 + x1) / 2, .035, z - .03), (x1 - x0 - .06, .07, d - .12), 'darkx', .006); block(s, ((x0 + x1) / 2, h + .022, z), (x1 - x0 + over * 2, .050, d + over), top, .014)
    for k in range(n):
        x = x0 + w * (k + .5); block(s, (x, h / 2 + .03, z + d / 2 - .045), (w - .045, h - .16, .035), front, .010); block(s, (x, h / 2 + .03, z + d / 2 - .030), (w - .16, h - .30, .030), body, .010); ball(s, (x + (w * .36) * (1 if k % 2 == 0 else -1), h * .60, z + d / 2 - .012), .022, knob, n=8, k=5)


def pan(s, at, r, mat, yaw=0, what=None, bone=None, handle='darkx'):
    with s.at(at, (0, yaw, 0), bone=bone):
        turned(s, [(r * .85, 0), (r, .010), (r * 1.04, .055), (r * 1.0, .055), (r * .94, .014)], mat, n=16); what and turned(s, [(r * .95, .030), (.004, .034)], what, n=14); s.tube([(0, .045, r * .98), (0, .062, r * 1.5), (0, .066, r * 2.1)], [.014, .012, .016], handle, n=6)


def kettle(s, at, r, mat, yaw=0, name='Kettle', knob='gold'):
    """A kettle whose lid won't lie down."""
    j = s.joint(name, at); s.move(j, 5.0, 1.6, rz=[0, 3, -3, 2, 0]); q = s.joint(name + 'Lid', np.array(at, float) + [0, r * 1.35, 0], j); s.move(q, 2.8, .8, tall=[1, 1.35, 1, 1.2, 1], rz=[0, 8, -6, 3, 0])
    with s.at(at, (0, yaw, 0)):
        turned(s, [(r * .72, 0), (r * .98, .03 * r / .13), (r, r * .55), (r * .74, r * 1.18), (r * .42, r * 1.36)], mat, n=16, bone=j); turned(s, [(r * .44, r * 1.33), (r * .42, r * 1.42), (r * .10, r * 1.56)], mat, n=14, bone=q); ball(s, (0, r * 1.66, 0), r * .15, knob, n=8, k=5, bone=q); s.tube(bend([(r * .80, r * .50, 0), (r * 1.35, r * .78, 0), (r * 1.52, r * 1.30, 0)], 5), [(0, r * .24), (1, r * .11)], mat, n=8, bone=j)
        s.tube(bend([(-r * .60, r * 1.02, 0), (-r * .55, r * 2.0, 0), (r * .55, r * 2.0, 0), (r * .60, r * 1.02, 0)], 9), r * .085, knob, n=6, bone=j); s.fx('steam', (r * 1.56, r * 1.40, 0), n=3, size=.13, rise=.35, spread=.03)


def tap(s, at, h=.30, reach=.20, mat='gold', yaw=0, knobs=('red', 'pot')):
    with s.at(at, (0, yaw, 0)):
        turned(s, [(.035, 0), (.040, .02), (.020, .04)], mat, n=10); s.tube(bend([(0, .02, 0), (0, h, 0), (0, h * 1.22, reach * .55), (0, h * .92, reach), (0, h * .78, reach)], 9), .015, mat, n=7)
        for q, m in zip((-1, 1), knobs):
            s.tube([(q * .10, 0, .02), (q * .10, .06, .02)], .013, mat, n=6); s.tube([(q * .10 - .035, .062, .02), (q * .10 + .035, .062, .02)], .010, mat, n=5); ball(s, (q * .10, .070, .02), .014, m, n=7, k=4)
        s.fx('drips', (0, h * .76, reach), n=1, size=.04)


def bubbles_(s, spots, mats=('foam', 'foam2')):
    [ball(s, (x, y, z), r, mats[k % len(mats)], n=9, k=6) for k, (x, y, z, r) in enumerate(spots)]


def foam(s, a, b, y, n, seed=0, up=.10, r=(.07, .15)):
    """A heap of suds over an oval, a x b."""
    q = np.random.default_rng(seed); s.paint('foam', 'plain', C('#fbfdff'), brush=.10); s.paint('foam2', 'plain', C('#dcecff'), brush=.12); s.rings([[(math.cos(t) * a * f, y + h, math.sin(t) * b * f) for t in np.linspace(0, TAU, 19)[:-1]] for f, h in ((1.0, -.03), (.94, .02), (.6, .05), (.05, .06))], 'foam', cap0=False, crease=50)
    for k in range(n):
        t = q.uniform(0, TAU); f = q.uniform(.1, .92) ** .6; bubbles_(s, [(math.cos(t) * a * f, y + .03 + q.uniform(0, up) * (1 - f * .6), math.sin(t) * b * f, q.uniform(*r) * (1.1 - .4 * f))], ('foam', 'foam2') if k % 2 else ('foam2', 'foam'))


# ------------------------------------------------------------------ the hearths
@prop('Hall', solid=.95)
def MoonHearth(s):
    """Moonrise's hearth: two hares have held the mantel up since the moon was new, and the moon over it opens an eye now and then to see that they still are."""
    NIGHT.on(s); s.paint('nightw', 'plain', C('#232058'), motif='star', motif_size=.22, motif_color='#c8d0ff', motif_w=.6); s.paint('moonm', 'glow', C('#e8ecff'), hot=C('#ffffff')); s.paint('hare', 'fur', C('#c8ccec')); s.paint('hareb', 'fur', C('#f2f4ff')); s.paint('block', 'marble', C('#8a84c0')); firebox(s)
    face_of(s, 1.0, 1.75, .45, 2.56, 2.36, .70, .12, 'block'); chimney(s, 2.5, 2.33, 'block'); O = arch_(1.02, 1.77, .45, 15); s.tube([(x, y, .765) for x, y in O], .036, 'silver', n=7, crease=70)
    block(s, (0, .035, .72), (3.6, .07, 1.44), 'stone', .018)
    for k, q in enumerate((-1, 1)):            # the hares: sitting up on plinths, arms over their heads, under the mantel
        x = q * 1.50; block(s, (x, .22, .62), (.52, .32, .52), 'block', .03); block(s, (x, .39, .62), (.56, .05, .56), 'silver', .012); b = s.joint('Hare%d' % k, (x, .41, .62)); s.move(b, 4.6, None, k * 1.9, tall=[1, 1.012, 1, .994])
        with s.at((x, .41, .62), (0, -q * 14, 0), bone=b):
            s.rings([s.ring((0, y, z), a, c, 16) for y, a, c, z in ((0, .16, .17, .0), (.05, .22, .22, .0), (.24, .225, .22, -.01), (.50, .165, .16, -.02), (.74, .13, .12, -.02), (.84, .08, .08, -.02))], 'hare', crease=50); ball(s, (0, .38, .115), (.135, .26, .10), 'hareb', n=14, k=8); [ball(s, (e * .14, .055, .20), (.075, .055, .15), 'hare', n=11, k=6) for e in (-1, 1)]; ball(s, (0, .12, -.23), .075, 'hareb', n=9, k=6)
            [cane(s, [(e * .13, .70, -.01), (e * .27, .88, .04), (e * .20, 1.24, .02), (e * .17, 1.60, 0)], [(0, .065), (.6, .042), (1, .055)], 'hare', 12, 9) for e in (-1, 1)]; [ball(s, (e * .17, 1.62, 0), (.070, .045, .080), 'hareb', n=10, k=6) for e in (-1, 1)]
        h = s.joint('Head%d' % k, (x, 1.22, .62), b); s.look(h, 5.0, 40, 10); s.move(h, 6.0 + k, 1.4, k * 2.0, rz=[0, 7, -5, 0])
        with s.at((x, 1.36, .64), (0, -q * 14, 0), bone=h):
            ball(s, (0, 0, 0), (.155, .150, .155), 'hare', n=15, k=9); [ball(s, (e * .040, -.050, .130), (.055, .044, .045), 'hareb', n=10, k=6) for e in (-1, 1)]; ball(s, (0, -.016, .160), (.020, .014, .014), 'nose', n=8, k=5); s.tube([(0, -.10, -.02), (0, -.16, -.03)], [.10, .11], 'hare', n=10)
            for e in (-1, 1):                  # ears down their backs, for want of room
                blade(s, (e * .060, .110, -.04), (e * .125, .20, -.40), .105, 'hare', .16, n=5); blade(s, (e * .060, .125, -.05), (e * .122, .205, -.35), .060, 'cloth2', .16, n=5)
            eyes(s, (0, .035, .120), .062, .034, '#6a70d8', 'hare', name='Lid%d' % k, every=5.0, sleepy=.25)
        block(s, (x, 2.12, .62), (.46, .14, .44), 'silver', .03)
    mantel(s, 3.62, .98, 2.24, 'woodx', edge='silver')
    O = bend([(-1.45, 2.28), (-1.46, 3.04), (-.95, 3.38), (0, 3.52), (.95, 3.38), (1.46, 3.04), (1.45, 2.28)], 24); s.tube([(x, y, .17) for x, y in O], .040, 'silver', n=8, crease=80); board(s, [(x, y) for x, y in O][::-1], .16, 'nightw', (0, 0, .11), bevel=.004)
    m = s.joint('Moon', (0, 2.90, .24)); s.move(m, 9.0, None, rz=[0, 4, 0, -4])
    with s.at((0, 2.90, .20), bone=m):
        turned(s, [(.47, -.06), (.50, 0), (.45, .07), (.30, .11), (.02, .125)], 'moonm', rot=(90, 0, 0), n=28); s.tube([(.085, .10, .125), (.10, .0, .17), (.02, -.05, .165)], [.022, .040, .024], 'moonm', n=8); s.tube(bend([(-.16, -.17, .115), (0, -.225, .125), (.17, -.16, .115)], 7), .014, 'accent', n=6, crease=80); [ball(s, (x, y, float(np.interp(math.hypot(x, y), [.02, .30, .45], [.125, .11, .07]))), (r, r, .018), 'cloth2', n=10, k=4) for x, y, r in ((-.32, .10, .045), (.33, -.05, .05), (-.24, -.30, .035), (.22, .32, .04))]
        eyes(s, (0, .08, .118), .145, .050, '#5a60c8', 'cloth2', name='MoonLid', parent=m, every=7.0, sleepy=.6)
    for k, x in enumerate((-1.10, -.80, .80, 1.10)):
        f = (.9, .45, .45, .9)[k]; ball(s, (x, 2.72 + .26 * (k in (1, 2)), .19), (.085, .085, .035), 'accent', n=12, k=6); ball(s, (x + (-1 if k < 2 else 1) * .025 * f, 2.72 + .26 * (k in (1, 2)), .205), (.070, .078, .036), 'moonm', n=12, k=6)
    [candle(s, (x, 2.278, .66), h, .030, 'silver') for x, h in ((-1.45, .26), (-1.22, .16), (1.34, .22))]; books(s, (1.05, 2.285, .58), 2, 3); lit(s, (0, 2.90, .34), 1.7, m, .28); s.fx('stars', (0, 2.95, .4), n=3, spread=.9, rise=.3, size=.09, colour='#d8e0ff')


@prop('Hall', solid=.95)
def RoseHearth(s):
    """Rosewood's hearth: brick, with a copper hood beaten into an open rose, and a real one that's climbed both sides to have a look at it."""
    ROSE.on(s); s.paint('brick', 'stone', C('#c46a58'), crack=9.); s.paint('mortar', 'stone', C('#e8c8b8'), crack=6.); s.paint('beaten', 'gilt', C(.94, .55, .38), deep=(.50, .18, .16)); s.paint('cop', 'leaf', C(.93, .54, .36), color2=C(1., .80, .62), veins=False); s.paint('bloom', 'leaf', C('#e8506a'), color2=C('#ffb0b8'), veins=False); s.paint('bloom2', 'leaf', C('#ff98a0'), color2=C('#fff0e8'), veins=False); firebox(s); q_ = np.random.default_rng(6)
    face_of(s, 1.0, 1.75, .45, 2.9, 2.36, .68, .10, 'mortar'); chimney(s, 2.86, 2.33, 'mortar'); block(s, (0, .035, .72), (3.6, .07, 1.44), 'mortar', .016)
    for r in range(7):                         # bricks, laid by somebody with a good eye
        for q in (-1, 1):
            y = .23 + .31 * r; n = 1 if r % 2 else 2; W = .40
            for k in range(n):
                w = W / n - .02; x = q * (1.045 + W * (k + .5) / n + (.03 if y > 1.3 else 0)); block(s, (x, y, .735 + q_.uniform(-.008, .012)), (w, .270, .09), ('brick', 'clay', 'brick')[(r + k) % 3], .016)
    for k, a in enumerate(np.linspace(8, 172, 11)):       # an arch of them on end
        a = math.radians(a); x, y = 1.11 * math.cos(a), 1.30 + .56 * math.sin(a); t = math.degrees(math.atan2(math.cos(a) * .56, -math.sin(a) * 1.11)) ; block(s, (x, y, .745), (.235 if abs(math.cos(a)) < .8 else .19, .21, .11), ('clay', 'brick')[k % 2], .016, (0, 0, t))
    [block(s, (x, .115, 1.30), (.40, .09, .20), ('brick', 'clay')[k % 2], .016) for k, x in enumerate(np.linspace(-1.54, 1.54, 8))]
    mantel(s, 3.62, .96, 2.24, 'woodx'); [curl(s, (q * 1.44, 2.04, .80), .11, .05, 'woodx', 1.3, (0, 90, 0)) for q in (-1, 1)]; [block(s, (q * 1.44, 2.10, .70), (.10, .20, .24), 'woodz', .02) for q in (-1, 1)]
    turned(s, [(.52, 2.28), (.50, 2.42), (.34, 2.72), (.26, 3.10), (.25, 3.46)], 'beaten', at=(0, 0, .40), n=20, crease=60); [turned(s, [(r, y - .02), (r + .022, y), (r, y + .02)], 'gold', at=(0, 0, .40), n=20) for r, y in ((.505, 2.40), (.262, 3.08))]
    for l, (n, r, y, w, t) in enumerate(((9, .50, 2.42, .42, 40), (8, .40, 2.58, .38, 26), (7, .30, 2.74, .30, 14))):         # the hood's petals, folded out from the flue
        for k in range(n):
            a = TAU * (k + .5 * (l % 2)) / n; d = np.array([math.sin(a), 0, math.cos(a)])
            if d[2] < -.75:
                continue
            blade(s, d * r * .9 + [0, y - .10, .40], d * (r + .26 - .05 * l) + [0, y + .16, .40], w, 'cop', .16, n=3, fold=.10)
    j = [s.joint('Rose%d' % k, (q * 1.62, .10, .60)) for k, q in enumerate((-1, 1))]
    for k, q in enumerate((-1, 1)):            # the climber: out of a tub, up the side, along under the mantel
        turned(s, [(.13, .07), (.16, .09), (.19, .34), (.21, .36), (.19, .38), (.16, .34)], 'pot', at=(q * 1.62, 0, .92), n=16); turned(s, [(.175, .345), (.01, .355)], 'soil', at=(q * 1.62, 0, .92), n=12); s.move(j[k], 6.0, None, k * 2., rz=[0, .5, 0, -.5]); P = bend([(q * 1.62, .34, .92), (q * 1.55, .90, .90), (q * 1.66, 1.45, .84), (q * 1.50, 1.96, .90), (q * 1.05, 2.12, .92), (q * .62, 2.10, .90)], 17); s.tube(P, [(0, .024), (1, .008)], 'stem', n=6, bone=j[k], crease=70)
        for i in range(2, 17):
            p = np.array(P[i]); a = q_.uniform(0, TAU); d = np.array([math.cos(a) * .6 - q * .1, math.sin(a) * .5, abs(math.sin(a * 1.3)) * .5 + .35]); d /= np.linalg.norm(d); blade(s, p, p + d * .13, .085, 'leaf', .2, j[k], n=3)
            if i % 3 == 1:
                flower(s, p + d * .06, .092 if i % 2 else .075, 6, ('bloom', 'bloom2')[(i // 3) % 2], 'cloth2', d + [0, .2, .4], j[k], .45, 1)
    pot(s, 'belly', .11, .26, 'pot', (-1.30, 2.285, .50)); s.paint('blush', 'glaze', C('#fff0e8'), motif='petal', motif_size=.10, motif_color='#e87a90', around=7); turned(s, [(.06, 2.283), (.09, 2.30), (.095, 2.42), (.06, 2.50), (.075, 2.54), (.065, 2.53)], 'blush', at=(1.28, 0, .52), n=16); [candle(s, (x, 2.278, .62), h, .028, 'gold') for x, h in ((-.94, .20), (.96, .26))]; [ball(s, (1.28 + math.sin(a) * .045, 2.555, .52 + math.cos(a) * .045), .037, 'bloom2', n=8, k=5) for a in (0, 2.1, 4.2)]
    s.fx('petals', (0, 2.6, .8), n=5, spread=1.2, rise=2.2, size=.08, colour='#ff8a9a'); s.fx('glints', (0, 2.6, .8), n=2, spread=.5, rise=.4)


@prop('Hall', solid=.95)
def ReefHearth(s):
    """Seaglass's hearth: a scallop as big as a sail stands over it, coral holds up the driftwood, and the bottles along the top still have the sea in them."""
    SEAG.on(s); s.paint('sandy', 'stone', C('#e8dcc0'), crack=5.); s.paint('shelly', 'glaze', C('#f4c8b8')); s.paint('shelli', 'marble', C('#fff0ea')); s.paint('coral', 'velvet', C('#ff7a6a')); s.paint('coral2', 'velvet', C('#ffb070')); [s.paint('sea%d' % k, 'glass', C(c), glow=.55) for k, c in enumerate(('#5ae0c8', '#5ab0f0', '#a8f0a0', '#c0b0ff'))]; firebox(s); q_ = np.random.default_rng(9)
    face_of(s, 1.0, 1.75, .45, 2.7, 2.32, .69, .12, 'sandy'); chimney(s, 2.66, 2.30, 'sandy'); board(s, loop([(-1.8, 0), (1.8, 0), (1.78, .9), (1.40, 1.36), (.5, 1.46), (-.5, 1.42), (-1.45, 1.38), (-1.8, .85)], 3), .07, 'sandy', (0, .035, 0), (90, 0, 0), .014)
    for k, a in enumerate(np.linspace(4, 176, 17)):       # shells round the arch
        a = math.radians(a); p = np.array([1.08 * math.cos(a), 1.30 + .53 * math.sin(a), .74]); t = math.degrees(math.atan2(math.sin(a), math.cos(a)))
        if k % 2:
            scallop(s, .13, ('shelly', 'coral2', 'shelli')[k // 2 % 3], 5, 140, .14, .06, .02, .02, None, (0, 0, t - 90), p + [-.03 * math.cos(a), -.03 * math.sin(a), .03])
        else:
            ball(s, p, (.070, .062, .055), ('shelli', 'sea0', 'shelly', 'sea1')[k // 2 % 4], n=10, k=6)
    for k, q in enumerate((-1, 1)):            # coral, branching up under the mantel
        j = s.joint('Coral%d' % k, (q * 1.50, .05, .78)); s.move(j, 6.4, None, k * 2.2, rz=[0, .5, 0, -.5]); b = np.array([q * 1.50, .03, .80]); ball(s, b + [0, .04, 0], (.24, .12, .22), 'sandy', n=12, k=6)
        def grow(p, d, r, L, n, m, j=j):
            e = p + d * L; s.tube([p, p + d * L * .5 + [q_.uniform(-.02, .02), 0, .02], e], [r, r * .88, r * .74], m, n=8, bone=j, crease=60)
            if n == 0 or r < .018:
                ball(s, e, r * 1.0, m, n=8, k=5, bone=j); return
            for g in (-1, 1):
                v = d + np.array([g * q_.uniform(.35, .6), .30, q_.uniform(-.25, .30)]); v /= np.linalg.norm(v); grow(e, v, r * .70, L * q_.uniform(.62, .80), n - 1, m)
        grow(b, np.array([0, 1., 0]), .105, .62, 4, 'coral'); grow(b + [q * .06, 0, .10], np.array([q * .35, .9, .2]) / 1.0, .055, .30, 2, 'coral2'); s.tube([b, (q * 1.46, 1.2, .74), (q * 1.44, 2.12, .72)], [(0, .10), (.6, .075), (1, .10)], 'coral', n=10, crease=60)
    P = [(-1.82, 2.20, .46), (-.9, 2.26, .50), (0, 2.22, .52), (.95, 2.27, .50), (1.84, 2.21, .46)]; s.tube(bend(P, 14), [(0, .10), (.1, .15), (.5, .165), (.9, .15), (1, .09)], 'woodx', n=10, flat=(2.9, 1.0), crease=60); block(s, (0, 2.315, .50), (3.3, .05, .80), 'woodx', .018)
    scallop(s, 1.20, 'shelly', 11, 166, .13, .06, .05, .10, 'shelli', (-4, 0, 0), (0, 2.30, .30), None, 1.12); ball(s, (0, 2.40, .40), (.30, .15, .18), 'shelli', n=14, k=8); p = s.joint('Pearl', (0, 2.58, .46)); s.move(p, 5.5, None, ry=[0, 360]); ball(s, (0, 2.60, .46), .105, 'glow', n=14, k=9, bone=p); lit(s, (0, 2.62, .56), 1.2, None, .30)
    for k, (x, r, h, kind) in enumerate(((-1.52, .075, .30, 'tall'), (-1.33, .10, .22, 'round'), (-1.12, .06, .34, 'tall'), (1.18, .095, .26, 'round'), (1.38, .06, .36, 'tall'), (1.56, .08, .20, 'round'))):
        bottle(s, (x, 2.335, .52 + .05 * (k % 2)), kind, r, h, 'sea%d' % (k % 4))
    f = s.joint('Star', (.72, 1.98, .80)); s.move(f, 7.0, 1.6, rz=[0, 10, -8, 0]); layers(s, sized(loop(star(1.0, .46, 5), 3), .16), [(0, 0), (.02, .03), (.05, .045)], 'coral2', (.72, 1.98, .75), bone=f, crease=70); c = s.joint('Crab', (-.70, 2.36, .74)); s.move(c, 6.2, 1.8, rz=[0, 5, -5, 4, 0], ry=[0, 14, -14, 0])
    with s.at((-.70, 2.34, .74), bone=c):
        ball(s, (0, .06, 0), (.11, .06, .08), 'coral', n=12, k=7); [(s.tube([(e * .045, .10, .05), (e * .05, .15, .06)], .010, 'coral', n=5), ball(s, (e * .05, .16, .065), .020, 'ink', n=7, k=5)) for e in (-1, 1)]; [s.tube([(e * .08, .05, z), (e * .15, .075, z * 1.3), (e * .18, .0, z * 1.5)], [.013, .010, .006], 'coral', n=5) for e in (-1, 1) for z in (-.05, 0, .05)]; [(s.tube([(e * .09, .06, .05), (e * .15, .10, .10)], .014, 'coral', n=5), ball(s, (e * .165, .125, .115), (.040, .032, .026), 'coral', n=9, k=5)) for e in (-1, 1)]
    s.fx('bubbles', (0, 2.7, .6), n=5, spread=1.3, rise=.8, size=.10); s.fx('sparkle', (0, 3.0, .5), n=3, spread=.9, rise=.3, colour='#d0fff4')


@prop('Hall', solid=.95)
def NestHearth(s):
    """Starling's hearth: two trees grew through the wall and shook hands over the fire. A row of starlings keeps its feet warm on the mantel, and sings when there's company."""
    STAR.on(s); birds_(s); s.paint('coat7', 'fur', C('#2f3f58'), freq=20.); s.paint('quill7', 'leaf', C('#2a7a8a'), color2=C('#8a5ac8'), veins=False); s.paint('barky', 'oak', C('#7a5232'), grain='y'); s.paint('wattle', 'stone', C('#d8c0a0'), crack=5.); firebox(s); q_ = np.random.default_rng(12)
    face_of(s, 1.0, 1.75, .45, 2.8, 2.34, .68, .10, 'wattle'); chimney(s, 2.76, 2.32, 'wattle'); block(s, (0, .035, .70), (3.6, .07, 1.40), 'rock', .018)
    A = arch_(1.10, 1.86, .48, 15)
    for t in range(3):                         # an arch of withies, wound
        s.tube([(x * (1 + .035 * math.sin(i * 1.4 + t * 2.1)), y + .035 * math.cos(i * 1.4 + t * 2.1), .76 + .035 * math.sin(i * 1.4 + t * 2.1 + 1)) for i, (x, y) in enumerate(A)], .030, ('woodx', 'darkx', 'palex')[t], n=6, crease=70)
    H = []
    for k, q in enumerate((-1, 1)):            # the trees
        P = bend([(q * 1.52, .02, .74), (q * 1.46, .62, .80), (q * 1.56, 1.30, .72), (q * 1.42, 1.96, .70), (q * 1.16, 2.56, .54), (q * .62, 3.02, .42), (q * -.14, 3.16 + .10 * q, .40)], 18); s.tube(P, [(0, .24), (.12, .17), (.5, .14), (.8, .09), (1, .04)], 'barky', n=11, crease=60); H.append(P)
        for a in (0, 1.2, 2.5, 3.9, 5.2):
            d = np.array([math.cos(a), 0, math.sin(a)]); s.tube([np.array([q * 1.52, .20, .74]) + d * .10, np.array([q * 1.52, .06, .74]) + d * .24, np.array([q * 1.52, .04, .74]) + d * .36], [.09, .06, .02], 'barky', n=6)
        c = s.joint('Leaves%d' % k, (q * 1.2, 2.6, .5)); s.move(c, 5.4, None, k * 1.7, rz=[0, 1.6, 0, -1.6])
        for i in range(9, 19):
            p = np.array(P[i])
            for g in range(2):
                a = q_.uniform(0, TAU); d = np.array([math.cos(a) * .8, .45 + .4 * math.sin(a), .30 + .3 * math.sin(a * 2)]); d /= np.linalg.norm(d); blade(s, p, p + d * q_.uniform(.15, .23), .11, 'leaf', .2, c, n=3)
        s.tube([np.array(P[8]), np.array(P[8]) + [q * .22, .30, .05], np.array(P[8]) + [q * .30, .62, .02]], [.060, .040, .014], 'barky', n=7); [blade(s, np.array(P[8]) + [q * (.245 + .020 * m), .40 + .08 * m, .040 - .0075 * m], np.array(P[8]) + [q * (.25 + .16 * (-1) ** m), .54 + .08 * m, .11], .10, 'leaf', .2, n=3) for m in range(3)]
    s.tube(bend([(-1.86, 2.20, .56), (-.8, 2.27, .60), (.3, 2.22, .60), (1.88, 2.24, .56)], 13), [(0, .06), (.08, .12), (.5, .13), (.92, .12), (1, .06)], 'barky', n=10, flat=(3.0, 1.), crease=60); block(s, (0, 2.315, .56), (3.3, .045, .74), 'plank', .014)
    W = s.joint('Window', (0, 2.78, .26)); turned(s, [(.40, -.03), (.44, 0), (.40, .05), (.35, .05), (.35, .0)], 'gold', at=(0, 2.78, .25), rot=(90, 0, 0), n=26); turned(s, [(.36, .0), (.004, .012)], 'pane', at=(0, 2.78, .25), rot=(90, 0, 0), n=26); block(s, (0, 2.62, .115), (1.2, .70, .23), 'wattle', .02)
    for k in range(17):                        # a sunrise of feathers round it
        a = math.radians(-18 + 216 * k / 16); d = np.array([math.cos(a), math.sin(a), 0]); L = (.34, .25)[k % 2]; blade(s, np.array([0, 2.78, .23]) + d * .36, np.array([0, 2.78, .24]) + d * (.40 + L), .13, ('quill7', 'cloth2', 'accent', 'cloth2')[k % 4], .06, n=3, up=(0, 0, 1))
    layers(s, sized(star(1.0, .48, 5), .17), [(0, 0), (.02, .03), (.06, .05)], 'glow', (0, 2.78, .255), bone=W); s.move(W, 8.0, None, rz=[0, 7, 0, -7]); lit(s, (0, 2.78, .36), 1.2, None, .30)
    for k, x in enumerate((-1.34, -1.02, -.62, .66, 1.18)):
        bird(s, (x, 2.337, .62 + .06 * (k % 2)), .078 - .008 * (k == 2), 'coat7', belly=('coat7', 'cloth2')[k == 2], quill='quill7', name='Star%d' % k, face=(-1) ** k * 16 + (8 if x < 0 else -8), tail=.8)
    s.fx('notes', (0, 2.75, .7), n=3, spread=1.1, rise=.5, near=3.8, size=.13); s.fx('feathers', (0, 2.9, .8), n=2, spread=1.0, rise=1.8, colour='#5a7ab0'); s.fx('sparkle', (0, 2.8, .4), n=2, spread=.7, rise=.4, colour='#ffe08a')


# ------------------------------------------------------------------ the baths
def tub(s, P, mat, inside, n=26, wide=1.75, bone=None, power=2.0):
    """An oval bath: P its outside from the bottom up [(half width across z, y)], a rolled rim, its inside."""
    O = lambda r, y, k=1.0: s.ring((0, y, 0), r * wide * k, r, n, power); (r1, y1) = P[-1]; s.rings([O(r, y) for r, y in P] + [O(r1 + .030, y1 + .016, .995), O(r1 + .012, y1 + .040, .995), O(r1 - .030, y1 + .026, .995)], mat, cap1=False, crease=60, bone=bone); s.rings([O(r1 - .030, y1 + .026, .995), O(r1 - .050, y1 - .06, .99), O(r1 - .10, y1 - .30, .97), O(.12, y1 - .40, .97)], inside, cap0=False, crease=60, bone=bone)


@prop('Hall', solid=.92)
def MoonBath(s):
    """Moonrise's bath: a silver boat of a thing on crescent feet, full of cloud. The stars over it are on strings, and drip."""
    NIGHT.on(s); s.paint('encl', 'glaze', C('#4a50b8'), motif='star', motif_size=.15, motif_color='#dce2ff', around=12); s.paint('inn', 'glaze', C('#f4f6ff')); tub(s, [(.20, .17), (.34, .20), (.44, .36), (.48, .56), (.50, .70)], 'encl', 'inn', power=2.2); foam(s, .805, .458, .66, 24, 5, .14)
    for q in (-1, 1):
        for g in (-1, 1):
            with s.at((q * .50, .10, g * .22), (0, 0 if g > 0 else 180, 0), scale=1.0):
                board(s, [(math.cos(a) * .13, math.sin(a) * .13) for a in np.linspace(math.radians(200), math.radians(400), 11)] + [(math.cos(a) * .105, .035 + math.sin(a) * .105) for a in np.linspace(math.radians(388), math.radians(212), 9)], .05, 'silver', (0, .03, 0), bevel=.010); ball(s, (0, -.085, 0), (.05, .015, .04), 'silver', n=8, k=4)
        s.tube([(q * .50, .15, -.22), (q * .50, .15, .22)], .024, 'silver', n=7); [s.tube([(q * .50, .012, g * .22), (q * .50, .21, g * .20)], .026, 'silver', n=7) for g in (-1, 1)]
    j = s.joint('Arch', (-.93, .05, 0)); s.move(j, 6.6, None, rz=[0, .6, 0, -.6]); cane(s, [(-.96, .0, 0), (-.98, .9, 0), (-.86, 1.62, 0), (-.40, 1.90, 0), (.05, 1.84, 0), (.12, 1.70, 0)], [(0, .030), (.7, .022), (1, .014)], 'silver', 26, 8, bone=j); turned(s, [(.10, 0), (.11, .02), (.04, .05)], 'silver', at=(-.96, 0, 0), n=12); s.tube([(-.96, .55, 0), (-.80, .62, 0)], .018, 'silver', n=6); ball(s, (.12, 1.69, 0), .026, 'silver', n=8, k=5, bone=j)
    for k, (x, y, l) in enumerate(((-.62, 1.79, .34), (-.36, 1.905, .52), (-.12, 1.885, .30), (.12, 1.69, .24))):
        t = s.joint('Drop%d' % k, (x, y, 0), j); s.move(t, 3.2 + .5 * k, None, k * .6, rz=[0, 7, 0, -7], rx=[0, 4, 0, -4]); s.tube([(x, y + .01, 0), (x, y - l, 0)], .005, 'silver', n=4, bone=t); layers(s, sized(star(1.0, .48, 5), .065 + .012 * (k % 2)), [(0, -.018), (.004, 0), (0, .018)], 'glow', (x, y - l - .04, 0), (0, 20 * k, 0), bone=t)
    tap(s, (.885, .728, 0), .26, .22, 'silver', -90, ('cloth', 'accent')); m = s.joint('Boat', (.10, .72, .12)); s.move(m, 4.0, None, rz=[0, 9, 0, -9], ry=[0, 14, 0, -14]); board(s, [(math.cos(a) * .15, math.sin(a) * .15) for a in np.linspace(math.radians(190), math.radians(350), 11)] + [(math.cos(a) * .13, .06 + math.sin(a) * .13) for a in np.linspace(math.radians(338), math.radians(202), 9)], .085, 'glow', (.10, .845, .12), (0, 30, 0), .012, bone=m)
    s.sheet(lambda u, v: np.array([-.50 + .32 * u, .742 - .50 * max(0, v - .22) / .78 if v > .22 else .742, .44 + .10 * min(1, v / .22) + .012 * math.sin(u * 9)]), 6, 6, .018, 'cloth', crease=60); s.fx('steam', (0, .85, 0), n=4, spread=.6, rise=.6, size=.24, colour='#e4e8ff'); s.fx('stars', (-.2, 1.5, 0), n=2, spread=.5, rise=.3, size=.06)


@prop('Hall', solid=.92)
def RoseBath(s):
    """Rosewood's bath: beaten copper, high at one end to lean on, and so many petals on the water that you have to take it on trust that there's water."""
    ROSE.on(s); s.paint('beaten', 'gilt', C(.94, .56, .40), deep=(.52, .20, .18)); s.paint('tin', 'gilt', C(.96, .90, .86), deep=(.60, .46, .44)); s.paint('water', 'glass', C('#a8dce0'), glow=.35); s.paint('pet', 'leaf', C('#f0607a'), color2=C('#ffb8c0'), veins=False); s.paint('pet2', 'leaf', C('#ffd0d0'), color2=C('#fff4ee'), veins=False); n = 26; q_ = np.random.default_rng(3)
    lift = lambda x: .24 * max(0, -x / .95) ** 1.6 + .06 * max(0, x / .95) ** 2
    def R(w, y, l, k): return [(math.cos(a) * l, y + k * lift(math.cos(a) * l), math.sin(a) * w) for a in np.linspace(0, TAU, n + 1)[:-1]]
    s.rings([R(.30, .0, .66, 0), R(.33, .02, .70, 0), R(.335, .07, .70, 0), R(.32, .10, .68, 0), R(.40, .30, .80, .2), R(.46, .52, .88, .6), R(.50, .70, .94, 1), R(.525, .715, .965, 1), R(.51, .745, .95, 1), R(.475, .73, .915, 1)], 'beaten', cap1=False, crease=60); s.rings([R(.475, .73, .915, 1), R(.44, .55, .86, .6), R(.36, .32, .74, .1)], 'tin', cap0=False, crease=60); s.rings([R(.445, .60, .865, 0), R(.2, .604, .4, 0), R(.01, .606, .02, 0)], 'water', cap0=False, crease=50)
    for k in range(5):
        x = -.62 + .31 * k; z = .40 * math.sqrt(1 - (x / .80) ** 2); yaw = math.degrees(math.atan2(x / .64, z / .16)); [layers(s, sized(loop([(0, -1), (.8, -.1), (.55, .9), (0, .62), (-.55, .9), (-.8, -.1)], 3), .085, .105), [(0, -.02), (.006, .010), (.014, .018)], 'gold', (x, .30, g * z), (-g * 8, yaw if g > 0 else 180 - yaw, 0)) for g in (-1, 1)]
    for k in range(44):                        # petals, afloat and not
        a, f = q_.uniform(0, TAU), q_.uniform(0, 1) ** .55; x, z = math.cos(a) * .80 * f, math.sin(a) * .40 * f; t = q_.uniform(0, TAU); d = np.array([math.cos(t), 0, math.sin(t)]) * .055; blade(s, (x - d[0], .602, z - d[2]), (x + d[0], .618 + .012 * (k % 3), z + d[2]), .085, ('pet', 'pet2', 'pet')[k % 3], .10, n=2)
    [flower(s, (x, .612, z), .085, 6, m, 'cloth2', (0, 1, .1), None, .5, 2) for x, z, m in ((.30, .14, 'pet'), (-.12, -.20, 'pet2'), (.52, -.12, 'pet'))]
    tap(s, (.90, .782, 0), .24, .24, 'gold', -90, ('red', 'leaf')); r = s.joint('Spray', (.98, .02, -.12)); s.move(r, 5.6, None, rz=[0, 2, 0, -2]); turned(s, [(.10, 0), (.13, .02), (.15, .26), (.165, .28), (.15, .29), (.13, .25)], 'pot', at=(1.02, 0, -.34), n=14); turned(s, [(.14, .262), (.01, .270)], 'soil', at=(1.02, 0, -.34), n=10); P = bend([(1.02, .25, -.34), (1.06, .80, -.38), (.98, 1.30, -.30), (.72, 1.62, -.18), (.40, 1.66, -.10)], 14); s.tube(P, [(0, .020), (1, .008)], 'stem', n=6, bone=r)
    for i in range(3, 15):
        p = np.array(P[i]); a = q_.uniform(0, TAU); d = np.array([math.cos(a), .35, math.sin(a)]); d /= np.linalg.norm(d); blade(s, p, p + d * .13, .085, 'leaf', .2, r, n=3); i % 3 == 0 and flower(s, p + d * [.04, .02, .04], .085, 6, ('pet', 'pet2')[i // 3 % 2], 'cloth2', d + [-.3, -.2, .5], r, .5, 2)
    block(s, (0, .756, 0), (.24, .030, 1.14), 'woodz', .010); [bottle(s, (x, .769, z), k, .035, .13, m) for x, z, k, m in ((-.03, .22, 'round', 'gem'), (.05, .32, 'tall', 'cloth2'))]; candle(s, (0, .768, -.24), .14, .030, 'gold'); s.sheet(lambda u, v: np.array([-.96 + .02 * math.sin(v * 7) - .10 * min(1, v / .25) + .10 * (v < .01), .965 - .60 * max(0, v - .20), -.17 + .34 * u]), 5, 7, .018, 'cloth2', crease=60)
    s.fx('petals', (.3, 1.6, 0), n=4, spread=.8, rise=1.0, size=.07, colour='#ff8a9a'); s.fx('steam', (0, .8, 0), n=3, spread=.6, rise=.5, size=.22, colour='#fff0ee')


@prop('Hall', solid=.92)
def ClamBath(s):
    """Seaglass's bath: a giant clam, propped open. It was asked. There's a pearl for a lamp, and a crab to do your back."""
    SEAG.on(s); s.paint('shell', 'glaze', C('#a8e0dc')); s.paint('inner', 'marble', C('#f8f4ff')); s.paint('lip', 'velvet', C('#8a7ae0')); s.paint('coral', 'velvet', C('#ff7a6a')); s.paint('water', 'glass', C('#8ae8e0'), glow=.45); n = 36; w = lambda a, k: 1 + k * .06 * math.cos(a * 9)
    def R(y, l, b, k, up=0.0): return [(math.cos(a) * l * w(a, k), y + up * math.cos(a * 9) * max(0, .4 + .6 * math.sin(a)), math.sin(a) * b * w(a, k)) for a in np.linspace(0, TAU, n + 1)[:-1]]
    s.rings([R(.0, .34, .20, 0), R(.03, .52, .30, .3), R(.20, .76, .42, 1), R(.46, .92, .50, 1, .02), R(.66, .98, .545, 1, .07), R(.70, .96, .53, 1, .075)], 'shell', cap1=False, crease=50); s.rings([R(.70, .96, .53, 1, .075), R(.685, .90, .485, 1, .07), R(.665, .86, .455, .8, .05)], 'lip', cap0=False, cap1=False, crease=60); s.rings([R(.665, .86, .455, .8, .05), R(.45, .80, .42, .5), R(.24, .60, .30, .2)], 'inner', cap0=False, crease=60); s.rings([R(.565, .825, .432, .55), R(.57, .4, .2, 0), R(.572, .02, .01, 0)], 'water', cap0=False, crease=50)
    u = s.joint('Lid', (0, .60, -.46)); s.move(u, 7.0, None, rx=[0, -3, 0, 2]); s.move(u, 5.0, None, near=2.6, rx=[-6, -6, -6]); scallop(s, 1.02, 'inner', 9, 168, .16, .06, .05, .12, 'shell', (-16, 0, 0), (0, .56, -.46), u, 1.02); ball(s, (0, .60, -.46), (.30, .13, .12), 'shell', n=14, k=8); p = s.joint('Pearl', (0, 1.02, -.60), u); s.move(p, 6.0, None, ry=[0, 360]); ball(s, (0, 1.02, -.60), .125, 'glow', n=14, k=9, bone=p); lit(s, (0, 1.02, -.46), 1.1, None, .32)
    s.paint('foam', 'plain', C('#ffffff'), brush=.08); s.paint('foam2', 'plain', C('#d8f4f4'), brush=.10); [ball(s, (x, .575 + .03 * (k % 3), z), r, ('foam', 'foam2')[k % 2], n=9, k=6) for k, (x, z, r) in enumerate(((.46, .16, .10), (.58, .02, .12), (.52, -.14, .09), (.38, .24, .07), (.66, .14, .07), (-.50, -.18, .10), (-.62, -.02, .09), (-.44, -.28, .07), (.42, .02, .085)))]
    c = s.joint('Crab', (-.80, .70, .30)); s.move(c, 4.4, 1.8, ry=[0, 16, -16, 10, 0], rz=[0, 4, -4, 0])
    with s.at((-.80, .688, .30), (0, 60, 0), bone=c):
        ball(s, (0, .06, 0), (.12, .065, .09), 'coral', n=12, k=7); [(s.tube([(e * .05, .10, .05), (e * .055, .16, .065)], .010, 'coral', n=5), ball(s, (e * .055, .17, .07), .022, 'eyew', n=8, k=5), ball(s, (e * .055, .172, .087), .011, 'ink', n=6, k=4)) for e in (-1, 1)]; [s.tube([(e * .08, .05, z), (e * .16, .07, z * 1.3), (e * .19, -.03, z * 1.5)], [.013, .010, .006], 'coral', n=5) for e in (-1, 1) for z in (-.05, 0, .05)]; s.tube([(-.09, .06, .05), (-.16, .10, .10)], .014, 'coral', n=5); ball(s, (-.175, .12, .115), (.042, .034, .028), 'coral', n=9, k=5)
        a = s.joint('Claw', (.09, .06, .05), c); s.move(a, 1.6, None, rz=[0, 22, 0, -14]); s.tube([(.09, .06, .05), (.18, .14, .09)], .014, 'coral', n=5, bone=a); ball(s, (.195, .16, .095), (.042, .034, .028), 'coral', n=9, k=5, bone=a); s.tube([(.19, .15, .10), (.27, .30, .13)], .013, 'palex', n=6, bone=a); block(s, (.285, .33, .135), (.07, .12, .05), 'palex', .012, (0, 0, -28), bone=a); [s.tube([(.290 + .010 * k, .31 + .024 * k, .135), (.355 + .010 * k, .285 + .028 * k, .135)], .010, 'white', n=4, bone=a) for k in range(3)]
    d = s.joint('Dolphin', (.87, .62, -.22)); s.tube(bend([(.87, .60, -.24), (.96, .98, -.26), (.80, 1.20, -.20), (.56, 1.10, -.12)], 9), [(0, .075), (.45, .082), (.8, .062), (1, .034)], 'accent', n=11, bone=d, crease=60); blade(s, (.90, 1.12, -.24), (1.05, 1.26, -.30), .12, 'accent', .1, d); [ball(s, (.70, 1.17, -.16 + e * .058), .016, 'ink', n=7, k=4, bone=d) for e in (-1, 1)]; s.move(d, 6.0, 1.2, rz=[0, 1.5, -1, 0]); s.fx('drips', (.54, 1.06, -.11), n=5, size=.06, colour='#b0fff4'); s.fx('bubbles', (.2, .72, 0), n=4, spread=.6, rise=.7, size=.10); s.fx('steam', (-.1, .75, 0), n=2, spread=.5, rise=.5, size=.20, colour='#e0fffa')


@prop('Hall', solid=.92)
def SwanBath(s):
    """Starling's bath: a barrel, which turned out to be under a swan. She holds the water back until she's asked, and tucks the towel in after."""
    STAR.on(s); birds_(s); s.paint('swan', 'leaf', C('#fbf8ff'), color2=C('#ffffff'), veins=False); s.paint('plume', 'fur', C('#fdfbff'), freq=16.); s.paint('water', 'glass', C('#a8dcf0'), glow=.35); n = 24; O = lambda y, r: s.ring((0, y, 0), r * 1.62, r, n)
    s.rings([O(.0, .44), O(.02, .47), O(.35, .535), O(.70, .52), O(.72, .50), O(.72, .46), O(.40, .47)], 'planky', crease=40); [s.belt((0, y, 0), r * 1.62 + .012, r + .012, .055, .020, 'brass', n=n) for y, r in ((.14, .495), (.56, .528))]; s.rings([O(.58, .468), O(.584, .2), O(.586, .01)], 'water', cap0=False, crease=50)
    b = s.joint('Swan', (.62, .45, 0)); s.move(b, 5.0, None, tall=[1, 1.015, 1, .99])
    for k, g in enumerate((-1, 1)):            # wings down either side of the barrel
        w = s.joint('Wing%d' % k, (.70, .58, g * .40)); s.move(w, 6.2, 1.5, k * .4, rx=[0, g * -7, g * 2, 0])
        for L, lo, m, t in ((.40, .0, 6, .030), (.24, .022, 8, .026)):         # its long feathers, and the short ones over them
            s.sheet(lambda u, v: np.array([.80 - 1.30 * u - .05 * v, .735 - .075 * u - v * L * (1.12 - .80 * u ** 1.4) - (.075 * (1 - .5 * u) * abs(math.sin(u * math.pi * m)) if v > .99 else 0), g * (.445 + .125 * math.sin(math.pi * min(1, u * .9 + .22)) + lo + .05 * v)]), m * 4 + 1, 4, t, 'swan', crease=60, bone=w)
        s.tube(bend([(.84, .66, g * .32), (.55, .78, g * .52), (.0, .76, g * .585), (-.48, .66, g * .54)], 9), [(0, .10), (.3, .085), (1, .035)], 'plume', n=9, bone=w, crease=60)
    ball(s, (.86, .52, 0), (.24, .30, .34), 'plume', n=16, k=9, bone=b); h = s.joint('Neck', (.98, .74, 0), b); s.move(h, 6.6, 2.0, rz=[0, 5, -3, 0]); cane(s, [(.94, .56, 0), (1.10, .92, 0), (.98, 1.28, 0), (.78, 1.50, 0), (.58, 1.44, 0)], [(0, .12), (.4, .078), (1, .070)], 'plume', 18, 10, bone=h); ball(s, (.55, 1.43, 0), (.115, .085, .080), 'plume', n=13, k=8, bone=h); s.tube([(.46, 1.415, 0), (.36, 1.375, 0), (.31, 1.350, 0)], [.050, .036, .024], 'beak', n=8, bone=h); ball(s, (.455, 1.452, 0), (.030, .024, .034), 'ink', n=8, k=5, bone=h); [ball(s, (.525, 1.455, e * .070), (.017, .020, .012), 'ink', n=7, k=5, bone=h) for e in (-1, 1)]; layers(s, sized(star(1.0, .5, 5), .06), [(0, 0), (.004, .02)], 'gold', (.60, 1.55, 0), (0, -90, 0), bone=h); s.tube([(.60, 1.50, 0), (.60, 1.53, 0)], .012, 'gold', n=5, bone=h)
    s.fx('drips', (.31, 1.33, 0), n=6, size=.055, colour='#c8f0ff'); s.fx('splash', (.31, .60, 0), n=1, size=.20); [blade(s, (1.04, .50 + .05 * k, 0), (1.18 + .03 * k, .58 + .11 * k, .07 * (k - 1)), .16, 'swan', .1, b) for k in range(3)]
    [ball(s, (x, .60 + .02 * (k % 2), z), r, 'white', n=9, k=6) for k, (x, z, r) in enumerate(((-.42, .16, .09), (-.52, .0, .11), (-.44, -.16, .08), (-.30, .26, .06), (-.30, -.26, .07), (-.22, .10, .05)))]
    y = s.joint('Duckling', (-.02, .58, .18)); s.move(y, 3.4, None, rz=[0, 7, 0, -7], ry=[0, 20, 0, -20])
    with s.at((-.02, .59, .18), (0, 60, 0), bone=y):
        ball(s, (0, .045, 0), (.065, .055, .090), 'cloth2', n=11, k=7); ball(s, (0, .115, .055), .046, 'cloth2', n=10, k=6); s.tube([(0, .108, .095), (0, .102, .125)], [.018, .012], 'beak', n=6); [ball(s, (e * .020, .125, .092), .007, 'ink', n=5, k=3) for e in (-1, 1)]; blade(s, (0, .06, -.07), (0, .11, -.13), .05, 'cloth2')
    block(s, (-.98, .12, .0), (.34, .05, .52), 'plankz', .012); [s.tube([(-.98 + a * .13, .11, g * .20), (-.98 + a * .14, .0, g * .21)], .022, 'woody', n=6) for a in (-1, 1) for g in (-1, 1)]; s.sheet(lambda u, v: np.array([-.98 + (.5 - u) * .30, .150 + .025 * math.sin(v * 9) * (1 - abs(2 * u - 1)), -.20 + .30 * v]), 5, 7, .030, 'cloth', crease=60); ball(s, (-.98, .175, .19), (.05, .035, .035), 'accent', n=9, k=5)
    s.fx('feathers', (.4, 1.3, 0), n=2, spread=.6, rise=.9); s.fx('steam', (-.2, .75, 0), n=3, spread=.5, rise=.5, size=.20)


# ------------------------------------------------------------------ the kitchens
@prop('Hall', solid=.92)
def MoonKitchen(s):
    """Moonrise's kitchen: the oven's a full moon, the hood's a crescent, and the burners are stars, which is why everything takes so long."""
    NIGHT.on(s); s.paint('enam', 'glaze', C('#3a3f9a')); s.paint('ember', 'glow', C('#ffb060'), hot=C('#fff0a0')); s.paint('top', 'marble', C('#d0d4f0')); s.paint('starry', 'glass', C('#a8b8ff'), glow=.6)
    s.paint('nightw', 'plain', C('#2a2a6e'), motif='star', motif_size=.26, motif_color='#aab4f0', motif_w=.5); board(s, loop([(-1.60, .30), (1.64, .30), (1.64, 2.30), (1.0, 2.44), (0, 2.38), (-1.0, 2.46), (-1.60, 2.32)], 2), .03, 'nightw', (0, 0, -.385), bevel=.004)
    block(s, (-.98, .45, -.02), (1.16, .84, .70), 'enam', .05); block(s, (-.98, .885, 0), (1.24, .050, .76), 'silver', .016); block(s, (-.98, .035, -.04), (1.04, .07, .58), 'iron', .008); d = s.joint('Door', (-.98, .45, .34)); s.move(d, 7.5, 1.0, rx=[0, 3, 0, 2, 0]); turned(s, [(.33, 0), (.345, .02), (.31, .045), (.25, .045), (.25, .025)], 'silver', at=(-.98, .45, .325), rot=(90, 0, 0), n=26, bone=d); turned(s, [(.255, .028), (.004, .040)], 'ember', at=(-.98, .45, .325), rot=(90, 0, 0), n=22, bone=d); [s.tube([(-.98 + math.cos(a) * .25, .45 + math.sin(a) * .25, .362), (-.98 - math.cos(a) * .25, .45 - math.sin(a) * .25, .362)], .010, 'silver', n=5, bone=d) for a in (0, TAU / 6, TAU / 3)]; lit(s, (-.98, .45, .42), .8, None, .3, '#ffb060')
    for k, (x, z) in enumerate(((-1.26, .10), (-.70, .08), (-1.0, -.18))):
        layers(s, sized(star(1.0, .52, 5), .115), [(0, 0), (.006, .014)], 'ember', (x, .912, z), (-90, 0, 0)); s.ringtube((x, .917, z), .125, .010, 'iron', n=16, k=4, rot=(90, 0, 0)); s.fx('sparks', (x, .95, z), n=2, spread=.08, rise=.14, size=.03, colour='#ffd070')
    kettle(s, (-1.26, .922, .10), .125, 'pot', 200, knob='silver'); pan(s, (-.70, .922, .08), .125, 'silver', 24, 'cloth2')
    with s.at((-.98, 0, 0)):                   # the hood: a crescent on its back, a flue out of the middle of it
        board(s, [(math.cos(a) * .66, 1.98 + math.sin(a) * .42) for a in np.linspace(math.radians(180), math.radians(360), 17)] + [(math.cos(a) * .60, 2.06 + math.sin(a) * .26) for a in np.linspace(math.radians(350), math.radians(190), 13)], .46, 'silver', (0, 0, -.12), bevel=.02); s.tube([(0, 1.72, -.14), (0, 2.12, -.18), (0, 2.42, -.20)], [.16, .11, .11], 'enam', n=12, crease=60); s.tube([(0, 2.24, -.18), (0, 2.24, -.38)], .07, 'silver', n=9); [turned(s, [(.112, 0), (.128, .02), (.112, .04)], 'silver', at=(0, y, -.185), n=14) for y in (2.08, 2.34)]; [ball(s, (q * .63, 1.995, -.12), .045, 'glow', n=9, k=6) for q in (-1, 1)]
    cupboards(s, -.34, 1.60, 3, top='top', knob='silver', body='dplanky', front='woody')
    s.rings([s.ring((.62, y, .02), a, b, 18, 3) for y, a, b in ((.915, .34, .24), (.925, .33, .23), (.80, .29, .19), (.78, .02, .02))], 'silver', cap0=False, crease=60); tap(s, (.62, .912, -.26), .26, .22, 'silver', 0, ('cloth', 'accent')); [turned(s, [(.04, .90 - .05), (.075, .92), (.078, .925), (.03, .86)], 'china', at=(x, .03, z), n=12) for x, z in ((.50, .04), (.66, .08))]
    for l, (y, L) in enumerate(((1.42, 1.9), (1.92, 1.6))):       # shelves, hung from stars
        block(s, (.63, y, -.25), (L, .040, .26), 'woodx', .010); [layers(s, sized(star(1.0, .5, 5), .06), [(0, 0), (.004, .018)], 'silver', (.63 + q * L * .42, y + .20, -.385)) for q in (-1, 1)]; [s.tube([(.63 + q * L * .42, y + .19, -.375), (.63 + q * L * .42, y + .02, -.14)], .007, 'silver', n=4) for q in (-1, 1)]; [block(s, (.63 + q * L * .42, y - .05, -.33), (.04, .09, .14), 'silver', .008) for q in (-1, 1)]
        for k in range(6 - l):
            x = .63 - L * .36 + L * .72 * k / (5 - l)
            if (k + l) % 3 == 0:
                turned(s, [(.05, 0), (.066, .01), (.066, .15), (.05, .175), (.052, .19)], 'starry', at=(x, y + .020, -.25), n=12); turned(s, [(.054, .185), (.054, .215), (.012, .225)], 'silver', at=(x, y + .020, -.25), n=12)
            elif (k + l) % 3 == 1:
                turned(s, [(.032, 0), (.046, .01), (.058, .11), (.060, .115), (.050, .11)], ('pot', 'cloth')[l], at=(x, y + .020, -.24), n=12); s.ringtube((x + .064, y + .075, -.24), .024, .007, ('pot', 'cloth')[l], n=10, k=4)
            else:
                [turned(s, [(.05, m * .013 - .002), (.085, m * .013 + .008), (.088, m * .013 + .014), (.05, m * .013 + .012)], 'china' if m % 2 else 'cloth2', at=(x, y + .020, -.25), n=12) for m in range(4)]
    books(s, (1.36, .924, -.10), 2, 5); m = s.joint('Mobile', (.62, 1.90, -.12)); s.move(m, 5.0, None, ry=[0, 20, 0, -20]); s.tube([(.62, 1.905, -.13), (.62, 1.72, -.10)], .005, 'silver', n=4, bone=m); board(s, [(math.cos(a) * .075, math.sin(a) * .075) for a in np.linspace(math.radians(60), math.radians(300), 11)] + [(math.cos(a) * .062 + .028, math.sin(a) * .062) for a in np.linspace(math.radians(290), math.radians(70), 9)], .025, 'glow', (.62, 1.655, -.10), bevel=.006, bone=m); s.fx('stars', (-.98, 1.3, .1), n=2, spread=.4, rise=.4, size=.07)


@prop('Hall', solid=.92)
def RoseKitchen(s):
    """Rosewood's kitchen: a cook's stove with a rose on every knob, copper hung up where it can be admired, and a pie on the sill that keeps being admired too."""
    ROSE.on(s); s.paint('stove', 'glaze', C('#b04058')); s.paint('ember', 'glow', C('#ff8a40'), hot=C('#ffe080')); s.paint('tilew', 'glaze', C('#fff0e8'), motif='petal', motif_size=.20, motif_color='#e87a90'); s.paint('crust', 'plain', C('#d8984a')); s.paint('pet', 'leaf', C('#f0607a'), color2=C('#ffb8c0'), veins=False)
    block(s, (0, 1.49, -.375), (3.2, 1.16, .05), 'tilew', .008); block(s, (-1.02, .46, -.02), (1.10, .78, .68), 'stove', .05); block(s, (-1.02, .885, 0), (1.18, .050, .74), 'iron', .014); [leg(s, (-1.02 + q * .46, .16, g * .24), (-1.02 + q * .50, 0, g * .27), .032, 'gold', 'gold') for q in (-1, 1) for g in (-1, 1)]
    P = arch_(.30, .44, .20, 9); d = s.joint('Oven', (-1.02, .22, .33)); s.move(d, 8.0, 1.0, rx=[0, 4, 0, 2, 0]); board(s, [(x, y) for x, y in P], .035, 'ember', (-1.02, .22, .325), bevel=.004, bone=d); s.tube([(-1.02 + x, .22 + y, .350) for x, y in P + P[:1]], .024, 'gold', n=6, crease=70, bone=d); [s.tube([(-1.02 + x, .23, .352), (-1.02 + x, .60, .352)], .010, 'gold', n=5, bone=d) for x in (-.15, 0, .15)]; lit(s, (-1.02, .42, .42), .8, None, .3, '#ff9a50')
    for k in range(4):
        x = -1.41 + .26 * k; flower(s, (x, .765, .316), .055, 6, 'pet', 'gold', (0, .05, 1), None, .35, 1)
    [s.ringtube((-1.30 + .56 * k, .915, .06), .13, .014, 'iron', n=16, k=4, rot=(90, 0, 0)) for k in range(2)]; kettle(s, (-1.30, .908, .06), .130, 'copper', 170); turned(s, [(.12, .92), (.135, .93), (.14, 1.08), (.15, 1.09), (.135, 1.08)], 'copper', at=(-.74, 0, .06), n=18); turned(s, [(.13, 1.055), (.004, 1.062)], 'red', at=(-.74, 0, .06), n=14); s.fx('steam', (-.74, 1.10, .06), n=3, size=.16, rise=.4); L_ = s.joint('Ladle', (-.74, 1.06, .06)); s.move(L_, 2.8, None, ry=[0, 360]); s.tube([(-.70, 1.05, .08), (-.64, 1.32, .12)], .010, 'palex', n=5, bone=L_)
    s.tube([(-1.38, .90, -.22), (-1.38, 2.44, -.24)], .085, 'iron', n=10); [turned(s, [(.086, 0), (.102, .02), (.086, .04)], 'gold', at=(-1.38, y, -.235), n=12) for y in (1.10, 1.72, 2.30)]
    cupboards(s, -.40, 1.60, 3, top='woodx', body='woody', front='woody', knob='gold'); [flower(s, (-.40 + .667 * (k + .5), .50, .330), .06, 6, 'pet', 'gold', (0, .05, 1), None, .3, 1) for k in range(3)]
    s.tube([(-.35, 1.98, -.20), (1.50, 1.98, -.20)], .016, 'gold', n=6); [s.tube([(x, 1.98, -.20), (x, 2.02, -.37)], .014, 'gold', n=5) for x in (-.30, .55, 1.45)]
    for k, (x, r) in enumerate(((-.12, .10), (.16, .13), (.48, .085), (.78, .12), (1.10, .10), (1.36, .075))):          # the copper: it swings, and it rings
        j = s.joint('Pan%d' % k, (x, 1.98, -.20)); s.move(j, 4.0 + .6 * k, None, k * .7, rz=[0, 4, 0, -4]); s.tube([(x, 2.005, -.20), (x + .02, 2.0, -.185), (x, 1.96, -.19), (x, 1.70, -.19)], .009, 'iron', n=5, bone=j); turned(s, [(r * .92, -.025), (r, -.02), (r * 1.02, .035), (r * .97, .035), (r * .90, -.008)], 'copper', at=(x, 1.71 - r, -.19), rot=(90, 0, 0), n=18, bone=j)
    turned(s, [(.14, .923), (.19, .945), (.20, .955), (.13, .950)], 'china', at=(.06, 0, .04), n=20); turned(s, [(.15, .950), (.185, .985), (.17, 1.01), (.10, 1.035), (.01, 1.045)], 'crust', at=(.06, 0, .04), n=18); [blade(s, (.06, 1.045, .04), (.06 + math.sin(a) * .10, 1.030, .04 + math.cos(a) * .10), .05, 'crust', .05, n=2) for a in np.linspace(0, TAU, 6)[:-1]]; s.fx('steam', (.06, 1.06, .04), n=2, size=.12, rise=.3, colour='#ffe8d0')
    s.rings([s.ring((1.06, y, .02), a, b, 18, 3) for y, a, b in ((.938, .30, .23), (.950, .29, .22), (.82, .25, .18), (.80, .02, .02))], 'china', cap0=False, crease=60); tap(s, (1.06, .922, -.25), .25, .20, 'gold', 0, ('red', 'leaf')); block(s, (.55, .941, .10), (.34, .035, .24), 'palex', .012, (0, 12, 0)); [ball(s, (.50 + dx, .986, .10 + dz), (.040, .034, .040), 'red', n=9, k=6) for dx, dz in ((0, 0), (.08, .03), (.05, -.05))]
    v = s.joint('Vase', (1.46, .93, .06)); s.move(v, 5.2, None, rz=[0, 2, 0, -2]); turned(s, [(.05, .922), (.075, .95), (.08, 1.05), (.045, 1.13), (.06, 1.16), (.05, 1.15)], 'tilew', at=(1.46, 0, .06), n=14); [(stalk(s, [(1.46, 1.06, .06), (1.46 + x * .5, 1.24, .06 + z * .5), (1.46 + x, 1.34 + .04 * k, .06 + z)], .008, bone=v), flower(s, (1.46 + x, 1.338 + .04 * k, .06 + z), .070, 6, 'pet', 'cloth2', (x, .7, z + .15), v, .5, 2)) for k, (x, z) in enumerate(((-.08, .02), (.07, .05), (0, -.05), (.02, .10)))]
    s.fx('petals', (1.46, 1.4, .06), n=2, spread=.2, rise=.45, size=.05, colour='#ff8a9a')


@prop('Hall', solid=.92)
def ReefKitchen(s):
    """Seaglass's kitchen, which is run by an octopus: one arm for the kettle, one for each pan, one for the salt, and there's still one over to wave with."""
    SEAG.on(s); s.paint('sandy', 'stone', C('#e4d8bc'), crack=5.); s.paint('octo', 'velvet', C('#f07a8a')); s.paint('octo2', 'plain', C('#ffc8c0')); s.paint('blaze', 'glow', C('#5ae0ff'), hot=C('#e8ffff')); s.paint('inner', 'marble', C('#fff4f0')); s.paint('shelly', 'glaze', C('#f4b8a8')); s.paint('water', 'glass', C('#8ae8e0'), glow=.45); [s.paint('sea%d' % k, 'glass', C(c), glow=.5) for k, c in enumerate(('#5ae0c8', '#5ab0f0', '#a8f0a0', '#ffd890'))]; q_ = np.random.default_rng(2)
    s.rings([[(-1.0 + math.cos(a) * .58 * f, y, -.02 + math.sin(a) * .36 * f) for a in np.linspace(0, TAU, 19)[:-1]] for y, f in ((.0, 1.0), (.05, 1.05), (.42, .97), (.80, 1.04), (.87, 1.09), (.91, 1.05))], 'sandy', crease=40)
    board(s, loop([(-1.62, .2), (1.64, .2), (1.64, 2.22), (1.1, 2.46), (.45, 2.36), (-.25, 2.48), (-.95, 2.38), (-1.62, 2.46)], 2), .03, 'dplanky', (0, 0, -.385), bevel=.004)
    P = arch_(.24, .36, .18, 9); board(s, P, .10, 'blaze', (-1.0, .14, .315), bevel=.01); s.tube([(-1.0 + x, .14 + y, .375) for x, y in P + P[:1]], .034, 'shelly', n=7, crease=70); lit(s, (-1.0, .32, .42), .8, None, .3, '#80f0ff'); [ball(s, (-1.0 + math.cos(a) * .59, .62 + .05 * math.sin(a * 3), -.02 + math.sin(a) * .375), .042, ('shelly', 'inner', 'sea1')[k % 3], n=9, k=5) for k, a in enumerate(np.linspace(.25, math.pi - .25, 7))]
    [layers(s, sized(oval(1, 1, 16), .15), [(0, 0), (.01, .012)], 'blaze', (x, .905, z), (-90, 0, 0)) for x, z in ((-1.26, .06), (-.78, .10))]; s.fx('sparks', (-1.0, .95, .08), n=4, spread=.28, rise=.16, size=.035, colour='#a0f4ff')
    cupboards(s, -.36, 1.60, 3, top='plank', body='dplanky', front='planky', knob='inner'); [scallop(s, .11, ('shelly', 'inner', 'shelly')[k], 5, 140, .14, .05, .02, .02, None, (0, 0, 0), (-.36 + .653 * (k + .5), .42, .345)) for k in range(3)]
    n = 27; w = lambda a: 1 + .05 * math.cos(a * 9); R = lambda y, a, b: [(1.02 + math.cos(t) * a * w(t), y + .018 * math.cos(t * 9) * (y > .95), .03 + math.sin(t) * b * w(t)) for t in np.linspace(0, TAU, n + 1)[:-1]]; s.rings([R(.92, .24, .18), R(1.02, .40, .28), R(1.035, .385, .265), R(.95, .24, .16)], 'shelly', cap0=False, crease=50); s.rings([R(.985, .30, .21), R(.988, .01, .01)], 'water', cap0=False, crease=50); f = s.joint('Fish', (1.02, 1.0, -.26)); s.tube(bend([(1.02, .94, -.28), (1.02, 1.30, -.30), (1.02, 1.46, -.18), (1.02, 1.38, -.02)], 8), [(0, .055), (.5, .062), (.85, .050), (1, .034)], 'accent', n=10, bone=f, crease=60); [ball(s, (1.02 + e * .045, 1.44, -.08), .014, 'ink', n=6, k=4, bone=f) for e in (-1, 1)]; blade(s, (1.02, 1.42, -.26), (1.02, 1.60, -.32), .12, 'accent', .1, f); s.move(f, 6.0, 1.0, rx=[0, 3, -2, 0]); s.fx('drips', (1.02, 1.34, .0), n=3, size=.05, colour='#b0fff4')
    b = s.joint('Octo', (-1.0, 1.60, -.20)); s.move(b, 3.8, None, tall=[1, 1.05, 1, .97]); ball(s, (-1.0, 1.86, -.17), (.26, .29, .22), 'octo', n=18, k=11, bone=b); ball(s, (-1.0, 1.58, -.16), (.22, .15, .20), 'octo', n=16, k=9, bone=b); [ball(s, (-1.0 + x, y, .02 + z), (.030, .024, .012), 'octo2', n=8, k=4, bone=b) for x, y, z in ((-.10, 2.02, -.03), (.12, 1.98, -.03), (.02, 2.08, -.07))]; eyes(s, (-1.0, 1.70, .005), .10, .050, '#2a7a8a', 'octo', name='OLid', parent=b, every=4.4); s.tube(bend([(-1.05, 1.575, .030), (-1.0, 1.555, .042), (-.95, 1.575, .030)], 5), .009, 'ink', n=5, bone=b, crease=80); hat(s, (-1.0, 2.11, -.17), .15, .16, 'white', 'cloth', .10, b)
    s.tube([(-1.0, 1.50, -.25), (-1.0, 1.56, -.38)], .10, 'octo', n=10, bone=b)
    def arm(k, pts, r=.052, every=4.2, by=5, tip=None):
        j = s.joint('Arm%d' % k, pts[0], b); s.move(j, every, None, k * .6, rz=[0, by, 0, -by * .6], rx=[0, by * .4, 0, -by * .3]); cane(s, pts, [(0, r), (.6, r * .62), (1, r * .30)], 'octo', 16, 8, bone=j); return j
    j = arm(0, [(-1.12, 1.52, -.06), (-1.42, 1.44, .06), (-1.46, 1.28, .10), (-1.30, 1.20, .08)], by=2); arm(1, [(-.88, 1.52, -.06), (-.66, 1.40, .06), (-.56, 1.14, .16), (-.62, .99, .22)], by=2); c = arm(2, [(-.84, 1.56, -.10), (-.50, 1.66, .0), (-.24, 1.52, .06), (-.10, 1.66, .10)], by=6, every=2.4); turned(s, [(.030, 0), (.034, .01), (.034, .09), (.026, .11)], 'inner', at=(-.10, 1.655, .10), rot=(0, 0, 150), n=10, bone=c); s.fx('snow', (-.12, 1.56, .10), bone=c, n=3, spread=.03, rise=.4, size=.018)
    w_ = arm(3, [(-1.18, 1.56, -.12), (-1.46, 1.70, -.06), (-1.52, 1.96, .02), (-1.44, 2.14, .06)], by=11, every=1.9); arm(4, [(-1.14, 1.50, -.22), (-1.40, 1.24, -.26), (-1.50, 1.00, -.20), (-1.44, .92, -.10)], by=1); arm(5, [(-.86, 1.50, -.22), (-.62, 1.22, -.28), (-.50, .98, -.22), (-.58, .92, -.10)], by=1)
    kettle(s, (-1.28, .918, .06), .125, 'accent', 180, knob='gold'); pan(s, (-.76, .918, .10), .125, 'steel', 60, 'inner'); [ball(s, (-.76 + dx, .955, .10 + dz), (.040, .012, .024), 'octo2', n=8, k=4) for dx, dz in ((-.04, .02), (.04, -.02))]
    s.tube(bend([(-.30, 1.62, -.24), (.6, 1.66, -.22), (1.58, 1.61, -.24)], 10), [(0, .035), (.5, .05), (1, .03)], 'woodx', n=8, flat=(2.4, 1), crease=60); [cane(s, [(x, 1.62, -.24), (x, 1.52, -.30), (x, 1.40, -.38)], .022, 'woody', 6, 6) for x in (-.14, .66, 1.42)]
    for k, (x, r, h, kd) in enumerate(((-.18, .055, .22, 'tall'), (.02, .075, .17, 'round'), (.24, .05, .26, 'tall'), (.48, .08, .18, 'round'), (.72, .055, .23, 'tall'), (.94, .07, .16, 'round'), (1.18, .05, .25, 'tall'), (1.40, .07, .18, 'round'))):
        bottle(s, (x, 1.660 - .012 * abs(k - 3.5) / 3.5, -.22), kd, r, h, 'sea%d' % (k % 4))
    N = [np.array([.05 + 1.30 * u, 2.34 - .22 * math.sin(math.pi * u), -.34]) for u in np.linspace(0, 1, 9)]; s.tube(N, .014, 'rope', n=5); [s.tube([n_, n_ + [.05, -.17, .02], n_ + [.16, -.30, .02]], .007, 'rope', n=4) for n_ in N[:-1]]; [s.tube([n_, n_ + [-.05, -.17, .02], n_ + [-.16, -.30, .02]], .007, 'rope', n=4) for n_ in N[1:]]; [s.tube([N[k] + [0, 0, -.06], N[k] + [0, .01, .01]], .020, 'gold', n=6) for k in (0, 8)]; [ball(s, N[k] + [0, -.02, .02], .045, ('sea1', 'sea0', 'shelly')[k // 2 % 3], n=9, k=6) for k in (2, 4, 6)]
    s.fx('bubbles', (1.02, 1.05, .05), n=2, spread=.2, rise=.4, size=.07)


@prop('Hall', solid=.92)
def NestKitchen(s):
    """Starling's kitchen: the stove's a hen, and what's in her comes out done. Somebody has already been at the seeds."""
    STAR.on(s); birds_(s); s.paint('hen', 'glaze', C('#d8703a')); s.paint('hen2', 'glaze', C('#f0b040')); s.paint('comb', 'glaze', C('#d8303a')); s.paint('ember', 'glow', C('#ff9a40'), hot=C('#fff0a0')); s.paint('egg', 'glaze', C('#cdeaf0'), motif='dots', motif_size=.05, motif_color='#5a8aa8', motif_w=.3); s.paint('egg2', 'glaze', C('#ffe0c0')); s.paint('bread', 'plain', C('#d8a050')); s.paint('seed', 'plain', C('#e8c878')); q_ = np.random.default_rng(4)
    [leg(s, (-1.0 + q * .24, .24, z), (-1.0 + q * .34, 0, z * 1.25), .040, 'gold', 'gold') for q in (-1, 1) for z in (-.16, .18)]; b = s.joint('Hen', (-1.0, .30, 0)); s.move(b, 4.4, None, tall=[1, 1.012, 1, .992])
    with s.at((-1.0, 0, -.02)):                # the stove: she's cast iron, but you'd have to touch her to know
        s.rings([s.ring((0, y, z), a, c, 22) for y, a, c, z in ((.16, .22, .18, 0), (.20, .40, .29, 0), (.36, .53, .355, 0), (.58, .54, .36, 0), (.78, .47, .33, -.01), (.86, .44, .32, -.01))], 'hen', crease=50); block(s, (0, .885, -.01), (.98, .050, .66), 'iron', .020); P = arch_(.22, .34, .17, 9); d = s.joint('Door', (-.22, .30, .35)); s.move(d, 9.0, 1.2, ry=[0, -14, -10, 0]); board(s, P, .030, 'ember', (0, .30, .335), bevel=.004, bone=d); s.tube([(x, .30 + y, .358) for x, y in P + P[:1]], .026, 'gold', n=6, crease=70, bone=d); [s.tube([(x, .31, .360), (x, .58, .360)], .010, 'gold', n=5, bone=d) for x in (-.11, 0, .11)]
        for k, q in enumerate((-1, 1)):
            [blade(s, (q * .50, .72 - .07 * m, .16 - .10 * m), (q * (.60 + .02 * m), .44 - .05 * m, -.10 - .13 * m), .17, ('hen2', 'hen')[m % 2], .14, n=4) for m in range(4)]
        h = s.joint('Head', (-.40, .80, .10)); s.look(h, 4.6, 34, 10); s.move(h, 5.0, 1.2, rz=[0, 5, -5, 3, 0]); cane(s, [(-.42, .70, .06), (-.58, .96, .10), (-.56, 1.20, .12)], [(0, .15), (.6, .10), (1, .10)], 'hen', 12, 12, bone=h); ball(s, (-.56, 1.24, .13), (.125, .120, .125), 'hen', n=14, k=8, bone=h); s.tube([(-.56, 1.23, .24), (-.56, 1.215, .33)], [.045, .008], 'gold', n=6, bone=h); [ball(s, (-.56 + .0 * m, 1.36 + .018 * (m == 1), .20 - .075 * m), (.028, .050, .045), 'comb', n=9, k=6, bone=h) for m in range(3)]; ball(s, (-.56, 1.145, .245), (.024, .050, .026), 'comb', n=8, k=5, bone=h); [(ball(s, (-.56 + e * .080, 1.27, .205), .028, 'eyew', n=8, k=5, bone=h), ball(s, (-.56 + e * .088, 1.272, .228), .014, 'ink', n=7, k=4, bone=h)) for e in (-1, 1)]
        t = s.joint('Tail', (.42, .74, -.05)); s.move(t, 4.0, .8, rz=[0, -6, 3, 0]); [blade(s, (.36, .70, -.04), (.62 + .05 * m, 1.30 - .15 * m, -.10 + .02 * m), .20, ('comb', 'hen2', 'hen', 'accent')[m], .22, t, n=5) for m in range(4)]
        s.tube([(.20, .88, -.24), (.20, 1.8, -.26), (.20, 2.42, -.26)], .080, 'iron', n=10); [turned(s, [(.082, 0), (.098, .02), (.082, .04)], 'gold', at=(.20, y, -.255), n=12) for y in (1.05, 1.60, 2.28)]
        [s.ringtube((x, .915, .08), .115, .012, 'iron', n=16, k=4, rot=(90, 0, 0)) for x in (-.16, .20)]
    lit(s, (-1.0, .48, .42), .8, None, .3, '#ffa050'); kettle(s, (-.80, .910, .06), .150, 'accent', 10); pan(s, (-1.16, .910, .06), .135, 'iron', -14); ball(s, (-1.16, .930, .06), (.080, .012, .072), 'white', n=12, k=4); ball(s, (-1.15, .944, .065), (.028, .016, .028), 'hen2', n=9, k=5)
    cupboards(s, -.32, 1.60, 3, top='plank', body='dplanky', front='wicker', knob='gold')
    for q, x in ((-1, -.26), (1, 1.54)):       # branches up the ends, that the shelves lie across
        P = bend([(x, .90, -.26), (x + q * .05, 1.45, -.28), (x - q * .02, 2.0, -.26), (x + q * .06, 2.42, -.24)], 9); s.tube(P, [(0, .050), (1, .022)], 'woodt', n=8, crease=60); [blade(s, P[k], np.array(P[k]) + [q * .12, .10, .08 * (-1) ** k], .09, 'leaf', .2, n=3) for k in (4, 6, 8, 9)]; s.tube([P[7], np.array(P[7]) + [-q * .22, .12, .03], np.array(P[7]) + [-q * .36, .15, .05]], [.024, .014, .006], 'woodt', n=5)
    for l, y in enumerate((1.40, 1.86)):
        block(s, (.64, y, -.24), (1.90, .042, .26), 'plank', .012)
        for k in range(6):
            x = -.10 + .30 * k
            if (k + l) % 3 == 0:
                turned(s, [(.060, 0), (.074, .01), (.074, .15), (.058, .17), (.062, .185)], 'pane', at=(x, y + .020, -.24), n=12); turned(s, [(.064, .180), (.066, .20), (.01, .215)], ('cloth', 'accent')[l], at=(x, y + .020, -.24), n=12)
            elif (k + l) % 3 == 1:
                turned(s, [(.05, 0), (.085, .02), (.10, .065), (.096, .066), (.05, .03)], 'wicker', at=(x, y + .020, -.24), n=14); [ball(s, (x + dx, y + .095, -.24 + dz), (.034, .045, .034), ('egg', 'egg2')[m % 2], n=9, k=6) for m, (dx, dz) in enumerate(((-.035, .02), (.04, .01), (0, -.035)))]
            else:
                turned(s, [(.032, 0), (.046, .01), (.058, .11), (.060, .115), (.050, .11)], ('hen2', 'cloth', 'accent')[k % 3], at=(x, y + .020, -.22), n=12); s.ringtube((x + .064, y + .075, -.22), .024, .007, ('hen2', 'cloth', 'accent')[k % 3], n=10, k=4)
    s.rings([s.ring((1.10, y, .02), a, b, 18, 3) for y, a, b in ((.915, .30, .23), (.930, .29, .22), (.80, .25, .18), (.78, .02, .02))], 'copper', cap0=False, crease=60); tap(s, (1.10, .912, -.24), .25, .20, 'gold', 0, ('red', 'pot')); block(s, (.10, .930, .08), (.40, .035, .26), 'palex', .012, (0, -8, 0)); s.rings([s.ring((.10, y, .08), a, b, 14, 3) for y, a, b in ((.945, .13, .075), (.965, .145, .085), (1.03, .14, .08), (1.055, .10, .05))], 'bread', crease=50)
    turned(s, [(.09, .912), (.13, .925), (.15, .99), (.145, .995), (.10, .945)], 'pot', at=(.52, 0, .08), n=16); turned(s, [(.135, .972), (.01, .995)], 'seed', at=(.52, 0, .08), n=12); [ball(s, (.52 + math.cos(a) * r, .918, .08 + math.sin(a) * r * .8), (.016, .008, .011), 'seed', n=6, k=3) for a, r in ((.4, .19), (1.0, .23), (5.9, .21), (.7, .27))]; bird(s, (.72, .912, .12), .062, 'coat2', belly='cloth2', quill='quill2', name='Thief', face=-60); s.fx('crumbs', (.60, .97, .10), n=3, spread=.05, rise=.08, size=.02, colour='#e8c878'); s.fx('notes', (.72, 1.15, .12), n=1, near=3.0)


@prop('Hall', solid=.92)
def GingerOven(s):
    """The Golden Crumb's oven, built by a baker who got carried away: gingerbread, with icing on the eaves and gumdrops up the chimney. Things go in at the front door."""
    CAKE.on(s); s.paint('ginger', 'plain', C('#b8703a')); s.paint('ginger2', 'plain', C('#a05c2c')); s.paint('icing', 'glaze', C('#fffaf2')); s.paint('ember', 'glow', C('#ff9a40'), hot=C('#fff0a0')); s.paint('bun', 'plain', C('#dca050')); s.paint('hall', 'plain', C('#7a3a24')); gum = ('#e8505a', '#5ac06a', '#f0c040', '#6a9af0', '#e880c0'); [s.paint('gum%d' % k, 'glaze', C(c)) for k, c in enumerate(gum)]; q_ = np.random.default_rng(8)
    block(s, (-.10, .05, 0), (3.0, .10, .82), 'ginger2', .02); block(s, (-.60, .66, -.02), (1.90, 1.16, .70), 'ginger', .04); [s.tube([(-.60 + q * .95, .10, .325), (-.60 + q * .95, 1.24, .325)], .045, 'icing', n=8, crease=70) for q in (-1, 1)]
    for q in (-1, 1):                          # a biscuit roof, with the icing run off it
        s.sheet(lambda u, v, q=q: np.array([-1.66 + 2.12 * u, 1.86 - .66 * v - .03 * math.sin(u * math.pi * 7) * (v > .99), q * (.02 + .47 * v) - .02]), 29, 3, .07, 'ginger2', crease=50); s.sheet(lambda u, v, q=q: np.array([-1.68 + 2.16 * u, 1.905 - .66 * v - .045 * (.5 + .5 * math.sin(u * math.pi * 11)) * (v > .99), q * (.02 + .47 * v) - .02]), 45, 4, .030, 'icing', crease=60)
    for x in (-1.555, .355):                   # its gables
        board(s, [(-.36, 0), (.36, 0), (.36, .02), (0, .62), (-.36, .02)], .05, 'ginger', (x, 1.22, -.02), (0, 90, 0), .006)
    [ball(s, (-1.50 + .27 * k, 1.60, .235), (.050, .045, .050), 'gum%d' % (k % 5), n=9, k=6) for k in range(8)]; [ball(s, (-1.36 + .27 * k, 1.36, .405), (.050, .045, .050), 'gum%d' % ((k + 2) % 5), n=9, k=6) for k in range(7)]
    P = arch_(.36, .62, .30, 11); board(s, P, .05, 'hall', (-.62, .30, .315), bevel=.004); board(s, [(x * .84, y * .90 + .02) for x, y in P], .05, 'ember', (-.62, .30, .325), bevel=.004); s.tube([(-.62 + x, .30 + y, .345) for x, y in P + P[:1]], .042, 'icing', n=8, crease=70); lit(s, (-.62, .60, .44), 1.1, None, .32, '#ffb050'); [ball(s, (-.62 + math.cos(a) * .44, .62 + math.sin(a) * .38, .335), .038, 'gum%d' % (k % 5), n=8, k=5) for k, a in enumerate(np.linspace(-.2, math.pi + .2, 8))]
    b = s.joint('Buns', (-.62, .42, .34)); s.move(b, 4.0, None, tall=[1, 1.12, 1, 1.05]); block(s, (-.62, .40, .37), (.52, .022, .14), 'iron', .006); [ball(s, (-.62 + .15 * k, .445, .375), (.075, .052, .060), 'bun', n=11, k=7, bone=b) for k in (-1, 0, 1)]
    for q, x in ((-1, -1.28), (1, .06)):       # sugar windows
        board(s, sized(HEART_ if q > 0 else oval(1, 1, 16), .15), .03, 'pane', (x, .80, .325), bevel=.005); e = [(x + a * 1.08, .80 + c * 1.08, .338) for a, c in sized(HEART_ if q > 0 else oval(1, 1, 16), .15)]; s.tube(e + e[:1], .022, 'icing', n=6, crease=70); s.tube([(x, .66, .345), (x, .94, .345)], .011, 'icing', n=5); s.tube([(x - .14, .80, .345), (x + .14, .80, .345)], .011, 'icing', n=5)
    block(s, (-1.18, 1.98, -.16), (.36, .90, .32), 'ginger', .02); block(s, (-1.18, 2.42, -.16), (.44, .08, .40), 'icing', .03); [ball(s, (-1.18 + x, 1.78 + .20 * k, .005), .045, 'gum%d' % ((k + 1) % 5), n=8, k=5) for k in range(3) for x in (-.09, .09)]; s.fx('smoke', (-1.18, 2.50, -.16), n=4, size=.22, rise=.7, colour='#ffe8e0'); s.fx('hearts', (-1.18, 2.5, -.16), n=1, rise=.7, near=3.0)
    cupboards(s, .42, 1.60, 2, h=.88, d=.70, top='stone', body='planky', front='paley', knob='gold'); turned(s, [(.10, .922), (.16, .935), (.22, 1.06), (.225, 1.07), (.19, 1.05)], 'pot', at=(.72, 0, .02), n=18); ball(s, (.72, 1.055, .02), (.185, .085, .185), 'icing', n=14, k=7); w = s.joint('Whisk', (.72, 1.06, .02)); s.move(w, 1.6, None, ry=[0, 360]); s.tube([(.74, 1.08, .04), (.82, 1.42, .08)], .014, 'palex', n=6, bone=w); [s.tube(bend([(.755, 1.16, .045), (.70 + .05 * k, 1.09, .04 + .05 * (k - 1)), (.725, 1.05, .02)], 4), .005, 'steel', n=4, bone=w) for k in range(3)]; s.fx('crumbs', (.72, 1.12, .02), n=3, spread=.12, rise=.14, size=.03, colour='#fffaf0')
    p = s.joint('Pin', (1.24, .975, .16)); s.move(p, 3.4, 2.0, z=[0, .10, -.06, .05, 0], rx=[0, 200, 60, 160, 0]); s.tube([(1.02, .975, .16), (1.46, .975, .16)], .045, 'palex', n=10, bone=p); [s.tube([(1.24 + q * .21, .975, .16), (1.24 + q * .32, .975, .16)], .018, 'red', n=7, bone=p) for q in (-1, 1)]; board(s, sized(loop([(-1, -.8), (.9, -1), (1.05, .7), (-.8, .95)], 4), .22, .14), .016, 'bun', (1.24, .930, .10), (-90, 0, 0), .004); block(s, (1.03, 1.52, -.31), (1.10, .035, .24), 'woodx', .010); [block(s, (1.03 + q * .42, 1.45, -.36), (.04, .12, .12), 'gold', .008) for q in (-1, 1)]
    block(s, (.72, 1.50, -.385), (1.80, 1.20, .03), 'plank', .006); [(turned(s, [(.075, 1.535), (.09, 1.545), (.09, 1.70), (.07, 1.725), (.075, 1.74)], ('pane', 'cloth2', 'china')[k % 3], at=(.62 + .27 * k, 0, -.30), n=14), turned(s, [(.078, 1.732), (.080, 1.755), (.012, 1.77)], ('red', 'gold', 'pot')[k % 3], at=(.62 + .27 * k, 0, -.30), n=14)) for k in range(4)]; tap(s, (1.42, .922, -.24), .22, .18, 'gold', 0, ('red', 'pot'))


@prop('Hall', solid=.92)
def CatRange(s):
    """The Kettle's stove. It's tiled, it's black-leaded every morning, and there's been a cat asleep on the warm end since before anyone bought it."""
    CATS.on(s); s.paint('tiley', 'glaze', C('#f4f0e4'), motif='paw', motif_size=.17, motif_color='#3f9a9a'); s.paint('lead', 'metal', C(.20, .20, .27)); s.paint('ember', 'glow', C('#ff8a30'), hot=C('#ffe080')); s.paint('catb', 'fur', C('#3a3444')); s.paint('catw', 'fur', C('#fff4e8')); [s.paint('k%d' % k, 'glaze', C(c)) for k, c in enumerate(('#e8604a', '#3f9a9a', '#f2b04a', '#6a5ac0'))]
    block(s, (0, 1.62, -.375), (3.2, 1.48, .05), 'tiley', .008); block(s, (0, 2.38, -.30), (3.24, .07, .22), 'woodx', .014); block(s, (-.75, .47, -.02), (1.70, .80, .70), 'lead', .04); block(s, (-.75, .895, 0), (1.76, .055, .76), 'iron', .014); block(s, (-.75, .04, -.04), (1.56, .08, .58), 'darkx', .008); s.tube([(-1.58, .82, .385), (.08, .82, .385)], .018, 'gold', n=7); [s.tube([(x, .82, .385), (x, .82, .32)], .014, 'gold', n=6) for x in (-1.52, -.75, .02)]
    for k, (x, hot) in enumerate(((-1.18, True), (-.34, False))):          # two doors with ears
        P = [(-.26, 0), (.26, 0), (.28, .36), (.25, .52), (.10, .42), (-.10, .42), (-.25, .52), (-.28, .36)]; d = s.joint('Door%d' % k, (x - .26, .20, .33)); s.move(d, 8.0 + k, 1.2, k * 2.5, ry=[0, -5, 0, -3, 0]); board(s, P, .035, 'lead', (x, .20, .335), bevel=.008, bone=d); s.tube([(x + a, .20 + b, .352) for a, b in P + P[:1]], .016, 'gold', n=6, crease=70, bone=d); [ball(s, (x + q * .11, .42, .350), (.050, .062, .016), 'ember' if hot else 'k2', n=11, k=5, bone=d) for q in (-1, 1)]; [ball(s, (x + q * .11, .42, .362), (.011, .046, .010), 'ink', n=7, k=4, bone=d) for q in (-1, 1)]; ball(s, (x, .335, .355), (.026, .018, .014), 'k0', n=8, k=4, bone=d); [s.tube([(x + q * .05, .31 + e, .355), (x + q * .21, .315 + 2.2 * e, .356)], .004, 'gold', n=4, bone=d) for q in (-1, 1) for e in (-.015, .012)]
    lit(s, (-1.18, .42, .44), .8, None, .3, '#ff9040'); [s.ringtube((x, .925, .06), .13, .013, 'iron', n=16, k=4, rot=(90, 0, 0)) for x in (-1.34, -.92, -.50)]
    for k, (x, m, a) in enumerate(((-1.34, 'k0', 190), (-.92, 'k2', 200), (-.50, 'k1', 165))):      # it wouldn't be the Kettle without
        kettle(s, (x, .918, .06), (.140, .150, .140)[k], m, a, 'Kettle%d' % k)
    c = s.joint('Cat', (-.10, .92, .02)); s.move(c, 4.4, None, tall=[1, 1.06, 1, .98])
    with s.at((-.12, .92, .02), (0, 20, 0), bone=c):
        ball(s, (0, .095, 0), (.21, .12, .17), 'catb', n=16, k=9); ball(s, (.15, .075, .08), (.105, .085, .09), 'catb', n=13, k=8); [s.spike((.15 + q * .055, .135, .08), (.15 + q * .075, .205, .07), .034, 'catb', n=5) for q in (-1, 1)]; ball(s, (.155, .055, .155), (.045, .030, .030), 'catw', n=9, k=5); [s.tube(bend([(.15 + q * .060, .090, .150), (.15 + q * .040, .080, .163), (.15 + q * .020, .090, .164)], 4), .005, 'ink', n=5, crease=80) for q in (-1, 1)]; ball(s, (.155, .066, .186), .009, 'k0', n=6, k=4)
        t = s.joint('Tail', (-.17, .05, .04), c); s.move(t, 5.0, 1.6, ry=[0, -14, 8, 0]); cane(s, [(-.15, .05, -.02), (-.24, .035, .10), (-.12, .030, .20), (.06, .030, .20)], [(0, .040), (1, .026)], 'catb', 14, 8, bone=t); ball(s, (.07, .030, .20), .028, 'catw', n=8, k=5, bone=t)
    s.fx('zzz', (.06, 1.10, .12), n=1, size=.10, rise=.3); s.tube([(.02, .90, -.26), (.02, 1.70, -.27), (-.12, 2.0, -.28), (-.12, 2.36, -.28)], .075, 'iron', n=10, crease=60)
    cupboards(s, .20, 1.60, 2, top='plank', body='planky', front='woody', knob='gold'); s.rings([s.ring((.66, y, .02), a, b, 18, 3) for y, a, b in ((.922, .28, .22), (.938, .27, .21), (.82, .23, .17), (.80, .02, .02))], 'china', cap0=False, crease=60); tap(s, (.66, .922, -.24), .24, .19, 'gold', 0, ('red', 'pot'))
    s.tube([(.30, 1.86, -.24), (1.54, 1.86, -.24)], .013, 'gold', n=6); [s.tube([(x, 1.86, -.24), (x, 1.90, -.36)], .012, 'gold', n=5) for x in (.36, .92, 1.48)]; block(s, (.92, 1.40, -.25), (1.36, .035, .24), 'woodx', .010); [block(s, (.92 + q * .52, 1.33, -.33), (.04, .12, .14), 'gold', .008) for q in (-1, 1)]
    for k in range(6):                         # cups on hooks, that chatter when the kettles do
        x = .40 + .21 * k; j = s.joint('Cup%d' % k, (x, 1.86, -.24)); s.move(j, 2.8, .8, k * .06, rz=[0, 9, -7, 4, 0]); s.ringtube((x, 1.828, -.24), .028, .007, 'k%d' % (k % 4), n=10, k=4, bone=j); turned(s, [(.030, 0), (.044, .012), (.052, .075), (.050, .078), (.038, .014)], 'k%d' % (k % 4), at=(x, 1.800, -.24), rot=(0, 0, 180), n=12, bone=j)
    [turned(s, [(.05, 1.415), (.066, 1.425), (.066, 1.55), (.05, 1.575), (.055, 1.59)], 'k%d' % ((k + 1) % 4), at=(.42 + .20 * k, 0, -.26), n=12) for k in range(6)]; [turned(s, [(.057, 1.583), (.058, 1.605), (.010, 1.62)], 'palex', at=(.42 + .20 * k, 0, -.26), n=12) for k in range(6)]; turned(s, [(.10, .922), (.14, .935), (.16, 1.0), (.155, 1.005), (.11, .955)], 'china', at=(1.26, 0, .06), n=16); [fish_(s, (1.26 + .035 * k, 1.0 + .02 * abs(k), .06 + .02 * k), .20, 'silver', 'accent', None, 40 + 40 * k) for k in (-1, 0, 1)]
