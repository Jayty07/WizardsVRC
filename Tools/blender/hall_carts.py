"""Six carts that come round with something nice, and no two of them alike: popcorn for the theatre, lemonade for the garden, snow cones, candyfloss, tea and cocoa (family Hall). All 1.5 wide or so, facing +z."""
import math

import numpy as np

from fine import *
from hall_kit import *
from hall_theatre import PLAY, mask
from hall_elements import FROST
from hall_market import FAIR
from hall_upper import CATS, DOZE
from props import prop

LEMON = Wear(wood='#b08a4a', dark='#6a4a2a', cloth='#f8d838', cloth2='#fff4a8', trim='#fffbe0', metal='#f0b840', glow='#fff0a0', leaf='#6cc04a', accent='#58b8d8', paint='#fffbe8')


def wheel(s, c, r, rim='woodx', tyre='iron', hub='gold', n=10, bone=None, spokes=None, dish=0.0):
    """A spoked wheel, its axle along x. It stands on the floor when its middle is r + .008 up."""
    with s.at(c, (0, 90, 0), bone=bone):
        s.ringtube((0, 0, 0), r - .034, .030, rim, n=20, k=5, crease=70); s.ringtube((0, 0, 0), r - .008, .016, tyre, n=20, k=4, crease=80)
        for k in range(n):
            a = TAU * k / n; s.tube([(0, 0, dish), (math.cos(a) * (r - .034), math.sin(a) * (r - .034), 0)], [.018, .014], spokes or rim, n=4, crease=70, cap0=False, cap1=False)
        turned(s, [(.020, -.055), (.052, -.040), (.056, .0), (.052, .040), (.020, .055)], hub, rot=(90, 0, 0), n=9)


def awning(s, P, w, mats, n=8, thick=.012, drop=.055, bone=None):
    """A striped awning: its shape seen from the side, P [(z, y), ...], from its front hem over to its back one, w wide; scallops at both hems."""
    P = np.array(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); L /= L[-1]; vs = sorted(set([0., 1.] + [float(x) for x in L])); m = len(vs)
    for k in range(n):
        def at(u, v, k=k):
            q = vs[int(round(v * (m - 1)))]; z, y = np.interp(q, L, P[:, 0]), np.interp(q, L, P[:, 1]); return np.array([(-.5 + (k + u) / n) * w, y - (drop * math.sin(math.pi * u) if q in (0., 1.) else 0), z])
        s.sheet(at, 4, m, thick, mats[k % len(mats)], crease=60, bone=bone)


def slice_(s, c, r, rot=(0, 0, 0), n=8, thick=.05, bone=None, rind='rind', pith='pith', pulp='pulp'):
    """A slice of lemon, facing +z both sides."""
    with s.at(c, rot, bone=bone):
        turned(s, [(r * .88, -thick / 2), (r, -thick * .3), (r, thick * .3), (r * .88, thick / 2)], rind, rot=(90, 0, 0), n=28)
        for q in (-1, 1):
            turned(s, [(r * .90, 0), (r * .89, .006)] if q > 0 else [(r * .89, -.006), (r * .90, 0)], pith, at=(0, 0, q * thick / 2), rot=(90, 0, 0), n=28)
            for k in range(n):
                a = TAU * k / n; g = [(.12 * r, 0), (.78 * r, -.27 * r), (.82 * r, 0), (.78 * r, .27 * r)] if n == 8 else [(.12 * r, 0), (.78 * r, -.36 * r), (.82 * r, 0), (.78 * r, .36 * r)]
                board(s, [(x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)) for x, y in g], .016, pulp, (0, 0, q * (thick / 2 + .006)), bevel=.004)


@prop('Hall', solid=.9)
def PopcornCart(s):
    """The theatre's popcorn cart: a kettle that swings and tips under a striped awning, a hill of it in lamplight, and a laughing mask on the front that's had some."""
    PLAY.on(s); s.paint('lacq', 'glaze', C('#b8242e')); s.paint('stripe', 'velvet', C('#c8283a')); s.paint('stripe2', 'velvet', C('#fff2dc')); s.paint('corn', 'plain', C('#fff3c4')); s.paint('corn2', 'plain', C('#ffd860')); q_ = np.random.default_rng(4)
    [wheel(s, (q * .70, .388, -.04), .38, 'gold', 'iron', 'gold', 12) for q in (-1, 1)]; s.tube([(-.70, .388, -.04), (.70, .388, -.04)], .020, 'iron', n=7); [block(s, (q * .46, .43, -.04), (.07, .14, .12), 'iron', .012) for q in (-1, 1)]
    block(s, (0, .74, 0), (1.18, .52, .72), 'lacq', .035); block(s, (0, .485, 0), (1.26, .05, .80), 'gold', .014); block(s, (0, 1.015, 0), (1.34, .055, .88), 'woodx', .018)
    for q in (-1, 1):                          # carved corners, a panel each side of the mask, a leg to stand on
        cane(s, [(q * .57, .50, .345), (q * .60, .74, .375), (q * .57, .99, .345)], .026, 'gold', 8, 7); board(s, inset(sized(loop([(-1, -1), (1, -1), (.82, 0), (1, 1), (-1, 1), (-.82, 0)], 3), .15, .19), .004), .018, 'gold', (q * .39, .74, .366)); board(s, sized(loop([(-1, -1), (1, -1), (.82, 0), (1, 1), (-1, 1), (-.82, 0)], 3), .115, .15), .014, 'lacq', (q * .39, .74, .378)); ball(s, (q * .39, .74, .388), .030, 'gold', n=9, k=5)
        cane(s, [(q * .48, .47, .28), (q * .50, .24, .32), (q * .48, .02, .34)], [(0, .032), (.6, .022), (1, .034)], 'gold', 8, 7); ball(s, (q * .48, .018, .34), (.045, .018, .045), 'gold', n=9, k=4)
        for g in (-1, 1):
            cane(s, [(q * .52, 1.03, g * .30), (q * .54, 1.52, g * .33), (q * .56, 2.10, g * .36)], .020, 'gold', 8, 7); ball(s, (q * .53, 1.33, g * .315), .034, 'gold', n=9, k=5)
    mask(s, (0, .73, .372), .165, 'gold')
    s.rings([s.ring((0, y, 0), a, b, 24, 8) for y, a, b in ((1.04, .47, .27), (1.06, .50, .30), (1.28, .53, .33), (1.30, .52, .32), (1.30, .50, .30), (1.20, .49, .29))], 'pane', crease=50); s.tube([(x, 1.30, z) for x, z in [(math.copysign(abs(math.cos(a)) ** .25, math.cos(a)) * .53, math.copysign(abs(math.sin(a)) ** .25, math.sin(a)) * .33) for a in np.linspace(0, TAU, 29)]], .014, 'gold', n=5, crease=80)
    H = lambda x, z: 1.24 + .23 * max(0., 1 - (x / .50) ** 2 - (z / .30) ** 2) ** .6; s.rings([[(x * f, 1.192 if f > .98 else H(x * f, z * f), z * f) for x, z in [(math.cos(a) * .49, math.sin(a) * .29) for a in np.linspace(0, TAU, 21)[:-1]]] for f in (1., .85, .6, .3, .06)], 'corn', cap0=False, crease=40)
    for k in range(20):                        # the top of the hill, and one or two that got out
        a, f = q_.uniform(0, TAU), q_.uniform(.05, .92) ** .6; x, z = math.cos(a) * .47 * f, math.sin(a) * .27 * f; s.blob((x, H(x, z) + .008, z), (q_.uniform(.026, .044), q_.uniform(.022, .036), q_.uniform(.026, .044)), ('corn', 'corn2', 'corn')[k % 3], n=6, k=4, rot=(0, k * 40, 0), crease=40)
    [s.blob((x, 1.055, z), (.030, .022, .028), 'corn', n=6, k=4) for x, z in ((-.60, .36), (.61, .20), (.58, .38))]
    awning(s, [(.56, 1.86), (.55, 1.95), (.34, 2.13), (0, 2.20), (-.34, 2.13), (-.55, 1.95), (-.56, 1.86)], 1.52, ('stripe', 'stripe2'), 9); [s.tube([(q * .56, 2.10, -.36), (q * .56, 2.158, -.18), (q * .56, 2.192, 0), (q * .56, 2.158, .18), (q * .56, 2.10, .36)], .014, 'gold', n=5) for q in (-1, 1)]
    s.tube([(-.56, 2.188, 0), (.56, 2.188, 0)], .016, 'gold', n=6); j = s.joint('Pot', (0, 2.188, 0)); s.move(j, 5.2, 2.4, rz=[0, 7, -6, 5, -3, 0]); s.move(j, 1.8, None, near=2.6, rz=[0, 5, 0, -5]); [s.tube([(q * .10, 2.186, 0), (q * .143, 1.79, 0)], .008, 'iron', n=5, bone=j) for q in (-1, 1)]
    turned(s, [(.05, 1.62), (.13, 1.66), (.155, 1.74), (.15, 1.80), (.165, 1.81), (.15, 1.82), (.135, 1.76), (.04, 1.72)], 'copper', n=16, bone=j); ball(s, (0, 1.80, 0), (.152, .060, .152), 'corn', n=16, k=5, bone=j); [s.blob((x, 1.85, z), .032, 'corn2' if k % 2 else 'corn', n=6, k=4, bone=j) for k, (x, z) in enumerate(((-.06, .03), (.05, -.04), (.02, .06), (-.03, -.06)))]
    c = s.joint('Crank', (.60, .74, .12)); s.move(c, 3.0, None, rx=[0, -360]); s.tube([(.56, .74, .12), (.68, .74, .12)], .020, 'gold', n=7, bone=c); s.ringtube((.655, .74, .12), .11, .013, 'gold', n=18, k=5, rot=(0, 90, 0), crease=80, bone=c); [s.tube([(.655, .74, .12), (.655, .74 + math.cos(a) * .11, .12 + math.sin(a) * .11)], .009, 'gold', n=5, bone=c) for a in (.4, .4 + TAU / 3, .4 + TAU * 2 / 3)]; s.tube([(.655, .84, .16), (.735, .84, .16)], .016, 'darkx', n=6, bone=c)
    s.tube([(-.50, .98, -.35), (-.48, 1.00, -.62), (.48, 1.00, -.62), (.50, .98, -.35)], .022, 'gold', n=7); s.tube([(-.30, 1.00, -.62), (.30, 1.00, -.62)], .032, 'cloth', n=8)
    s.blob((0, 2.29, 0), (.085, .075, .085), 'corn', n=8, k=5); [s.blob((math.cos(a) * .065, 2.30 + .02 * (k % 2), math.sin(a) * .065), .05, 'corn2' if k == 1 else 'corn', n=7, k=4) for k, a in enumerate((.4, 1.7, 3.0, 4.2, 5.4))]; s.tube([(0, 2.19, 0), (0, 2.27, 0)], .020, 'gold', n=6)
    lit(s, (0, 1.32, 0), 1.0); s.fx('crumbs', (0, 1.86, 0), bone=j, n=7, size=.055, rise=.34, a=.5, colour='#fff0b8'); s.fx('steam', (0, 1.86, 0), n=2, size=.16, rise=.3)


@prop('Hall', solid=.85)
def LemonCart(s):
    """Half a lemon on wheels made of the other half, under a parasol of peel: lemonade by the jar, and bees who have opinions about it."""
    LEMON.on(s); s.paint('rind', 'glaze', C('#f8cc28')); s.paint('pith', 'plain', C('#fffbe4'), brush=.06); s.paint('pulp', 'glaze', C('#ffe45a')); s.paint('drink', 'glass', C('#ffe88a'), glow=.55); s.paint('ice', 'glass', C('#e8fbff'), glow=.35); n = 28; sup = lambda a, p=2.0: (math.copysign(abs(math.cos(a)) ** (2 / p), math.cos(a)), math.copysign(abs(math.sin(a)) ** (2 / p), math.sin(a)))
    R = lambda y, a, b, nub: [(math.cos(t) * a * (1 + nub * max(0, abs(math.cos(t)) - .93) / .07), y, math.sin(t) * b) for t in np.linspace(0, TAU, n + 1)[:-1]]
    s.rings([R(y, a, b, k) for y, a, b, k in ((.30, .18, .12, 0), (.32, .36, .24, 0), (.42, .56, .36, .02), (.58, .67, .43, .06), (.74, .71, .45, .10), (.775, .70, .445, .10))], 'rind', cap1=False, crease=60); s.rings([R(y, a, b, k) for y, a, b, k in ((.775, .70, .445, .10), (.785, .66, .415, .04), (.770, .62, .385, 0))], 'pith', cap0=False, cap1=False, crease=40); s.rings([R(.770, .62, .385, 0), R(.772, .30, .19, 0), R(.774, .02, .013, 0)], 'pith', cap0=False, crease=40)
    for k in range(10):
        a = TAU * (k + .5) / 10; e = [(.10, 0), (.86, -.24), (.93, 0), (.86, .24)]; board(s, [((x * math.cos(a) - y * math.sin(a)) * .60, -(x * math.sin(a) + y * math.cos(a)) * .365) for x, y in e][::-1], .018, 'pulp', (0, .775, 0), (-90, 0, 0), .004)
    [slice_(s, (q * .60, .318, -.10), .31, (0, 90, 0)) for q in (-1, 1)]; s.tube([(-.66, .318, -.10), (.66, .318, -.10)], .024, 'woodx', n=7); [ball(s, (q * .665, .318, -.10), .040, 'gold', n=10, k=6) for q in (-1, 1)]; [s.tube([(q * .30, .318, -.10), (q * .28, .40, -.08)], .030, 'woodx', n=6) for q in (-1, 1)]
    cane(s, [(0, .34, .20), (.0, .20, .34), (0, .02, .36)], [(0, .040), (.7, .026), (1, .040)], 'woody', 9, 7); ball(s, (0, .020, .36), (.055, .020, .055), 'woodx', n=9, k=4)
    for q in (-1, 1):                          # its shafts, bound with a leaf
        cane(s, [(q * .34, .52, -.32), (q * .36, .66, -.56), (q * .33, .72, -.78)], [(0, .030), (1, .022)], 'woodz', 9, 7); ball(s, (q * .33, .722, -.785), .028, 'gold', n=8, k=5); blade(s, (q * .36, .65, -.54), (q * .52, .76, -.60), .07, 'leaf')
    turned(s, [(.13, .78), (.165, .79), (.17, .90), (.17, 1.10), (.15, 1.16), (.14, 1.165)], 'drink', at=(.20, 0, -.02), n=20); [s.blob((.20 + x, 1.150, -.02 + z), (.036, .020, .032), 'ice', n=6, k=4, rot=(0, k * 33, 0), crease=30) for k, (x, z) in enumerate(((-.05, .04), (.05, .03), (0, -.06)))]
    j = s.joint('Lid', (.20, 1.165, -.02)); s.move(j, 4.6, 1.0, tall=[1, 1.10, 1, 1.05, 1], rz=[0, 5, -4, 2, 0]); turned(s, [(.165, 1.155), (.172, 1.175), (.12, 1.215), (.03, 1.225)], 'gold', at=(.20, 0, -.02), n=20, bone=j); ball(s, (.20, 1.275, -.02), (.075, .055, .055), 'rind', n=12, k=7, bone=j); ball(s, (.275, 1.275, -.02), (.020, .016, .016), 'rind', n=7, k=4, bone=j)
    s.tube([(.20, .83, .13), (.20, .83, .22), (.20, .80, .245)], .018, 'gold', n=7); s.tube([(.20, .83, .20), (.20, .88, .20)], .010, 'gold', n=5); s.tube([(.165, .885, .20), (.235, .885, .20)], .012, 'gold', n=5); s.fx('drips', (.20, .79, .245), n=2, size=.045, colour='#ffe45a')
    for k, (x, z, a) in enumerate(((-.16, .22, 20), (.02, .26, 100), (-.02, .10, 200))):      # cups, with a slice on the rim of one
        turned(s, [(.032, .782), (.036, .784), (.048, .90), (.050, .905), (.046, .90), (.036, .86)], ('china', 'pot', 'china')[k], at=(x, 0, z), n=12); turned(s, [(.044, .885), (.004, .886)], 'drink', at=(x, 0, z), n=12); s.tube([(x + .02, .84, z), (x + .055, 1.0, z - .01), (x + .085, 1.02, z)], .006, 'red', n=5)
    slice_(s, (-.115, .925, .235), .050, (0, 40, 0), 6, .014); [ball(s, p, r, 'rind', n=12, k=7) for p, r in (((-.34, .825, .04), (.070, .052, .052)), ((-.40, .822, -.10), (.066, .050, .050)), ((-.27, .822, -.09), (.066, .050, .050)), ((-.335, .895, -.05), (.066, .050, .050)))]; blade(s, (-.335, .94, -.05), (-.25, 1.00, -.08), .05, 'leaf')
    p = s.joint('Shade', (-.44, .78, -.18)); s.move(p, 6.0, None, rz=[0, 2.5, 0, -2.5], rx=[0, 1.5, 0]); P = [(-.44, .74, -.18), (-.40, 1.30, -.16), (-.26, 1.96, -.08)]; cane(s, P, [(0, .024), (1, .016)], 'woody', 12, 8, bone=p); m = 10
    with s.at((-.24, 2.04, -.07), (-7, 0, -13), bone=p):
        for k in range(m):
            f = lambda u, v, k=k: np.array([math.sin(TAU * (k + u) / m) * (.02 + .84 * v), -.36 * v ** 1.8 - (.05 * math.sin(math.pi * u) if v > .99 else 0), math.cos(TAU * (k + u) / m) * (.02 + .84 * v)]); s.sheet(f, 4, 6, .012, ('rind', 'pith')[k % 2], crease=60)
        ball(s, (0, .035, 0), (.05, .06, .05), 'rind', n=10, k=6); blade(s, (0, .07, 0), (.16, .14, .02), .08, 'leaf'); blade(s, (0, .07, 0), (-.12, .15, .06), .07, 'leaf'); [s.tube([(0, -.30, 0), (math.sin(a) * .56, -.20, math.cos(a) * .56)], .007, 'gold', n=4) for a in np.linspace(0, TAU, 6)[:-1]]; s.tube([(0, -.33, 0), (0, .01, 0)], .018, 'woody', n=7)
    s.fx('bees', (.1, 1.25, .1), n=3, spread=.45, rise=.25); s.fx('sparkle', (.2, 1.0, .1), n=1, spread=.2, size=.07)


@prop('Hall', solid=.85)
def SnowconeSled(s):
    """Snow cones off a sled: a block of the class's own ice under a hand-cranked blade, three syrups, and a snowman who's giving them away to feel better about it."""
    FROST.on(s); s.paint('snowy', 'plain', C('#f4faff'), brush=.12); s.paint('icy', 'glass', C('#a8e4ff'), glow=.45); s.paint('coal', 'plain', C(.10, .09, .15)); s.paint('carrot', 'plain', C('#ff8a2a')); s.paint('waff', 'velvet', C('#d8984a'), motif='checks', motif_size=.05, motif_color='#f0c078'); syr = ('#ff4a6a', '#4aa0ff', '#8ae04a'); [s.paint('syr%d' % k, 'glass', C(c), glow=.5) for k, c in enumerate(syr)]
    for q in (-1, 1):                          # runners that curl over
        cane(s, [(q * .44, .03, -.46), (q * .44, .024, .0), (q * .44, .03, .42), (q * .44, .16, .62), (q * .44, .36, .60), (q * .44, .38, .46), (q * .44, .29, .44)], [(0, .028), (.8, .028), (1, .016)], 'gold', 22, 7); [cane(s, [(q * .44, .03, z), (q * .42, .17, z), (q * .40, .31, z)], .022, 'woody', 6, 6) for z in (-.30, .02, .30)]; s.tube([(q * .41, .31, -.44), (q * .41, .31, .44)], .026, 'woodz', n=7)
    [block(s, (0, .345, -.36 + .18 * k), (1.10, .040, .16), 'woodx', .012) for k in range(5)]
    block(s, (-.18, .50, -.14), (.62, .27, .48), 'snowy', .06); block(s, (-.18, .74, -.14), (.44, .26, .32), 'icy', .035); [s.gem((x, y, z), .030, .09, 'icy', n=5, rot=(0, k * 40, q)) for k, (x, y, z, q) in enumerate(((-.42, .64, .02, 24), (.06, .64, .0, -24), (-.38, .64, -.32, 20)))]
    for q in (-1, 1):                          # the shaver: an arch, a screw, a wheel to turn
        cane(s, [(-.18 + q * .30, .60, -.14), (-.18 + q * .30, .98, -.14), (-.18 + q * .12, 1.16, -.14), (-.18, 1.18, -.14)], .028, 'silver', 12, 8)
    turned(s, [(.05, .87), (.20, .875), (.20, .905), (.06, .93), (.05, 1.12)], 'steel', at=(-.18, 0, -.14), n=18); j = s.joint('Wheel', (-.18, 1.0, -.14)); s.move(j, 2.6, None, ry=[0, 360]); s.tube([(-.18, .92, -.14), (-.18, 1.34, -.14)], .020, 'silver', n=8, bone=j); s.ringtube((-.18, 1.32, -.14), .17, .016, 'gold', n=20, k=5, rot=(90, 0, 0), crease=80, bone=j); [s.tube([(-.18, 1.32, -.14), (-.18 + math.sin(a) * .17, 1.32, -.14 + math.cos(a) * .17)], .010, 'gold', n=5, bone=j) for a in (0, TAU / 3, TAU * 2 / 3)]; s.tube([(-.18, 1.32, .03), (-.18, 1.42, .03)], .018, 'red', n=7, bone=j); s.fx('snow', (-.18, .90, .02), n=8, spread=.16, rise=.24, size=.05)
    for k in range(3):                         # syrups along the front, each with a long spout
        x = -.42 + .24 * k; turned(s, [(.050, .365), (.062, .375), (.064, .52), (.050, .56), (.022, .585), (.022, .60)], 'syr%d' % k, at=(x, 0, .30), n=12); turned(s, [(.030, .598), (.030, .620), (.010, .635)], 'gold', at=(x, 0, .30), n=10); s.tube([(x, .63, .30), (x + .01, .67, .30), (x + .05, .69, .33)], [.010, .008, .006], 'gold', n=5)
    for k in range(3):                         # cones standing in a rack
        x = .22 + .13 * k; turned(s, [(.006, .42), (.050, .575), (.052, .585)], 'waff', at=(x, 0, .32), n=12); ball(s, (x, .605, .32), (.056, .052, .056), 'snowy', n=12, k=6); ball(s, (x, .628, .32), (.052, .044, .052), 'syr%d' % k, n=12, k=6)
    s.tube([(.14, .50, .32), (.56, .50, .32)], .012, 'silver', n=6); [s.tube([(x, .36, .32), (x, .50, .32)], .010, 'silver', n=5) for x in (.155, .285, .415, .545)]; [s.ringtube((.22 + .13 * k, .50, .32), .034, .007, 'silver', n=12, k=4, rot=(90, 0, 0)) for k in range(3)]
    b = s.joint('Man', (.36, .36, -.12)); s.move(b, 4.4, None, rz=[0, 3, 0, -3], tall=[1, 1.02, 1, .99]); s.move(b, 1.5, None, near=2.4, tall=[1, 1.06, .95, 1.03], rz=[0, 5, 0, -5]); s.rings([s.ring((.36, y, -.12), a, a, 18) for y, a in ((.355, .16), (.39, .225), (.52, .25), (.64, .22), (.70, .17))], 'snowy', crease=50, bone=b); h = s.joint('Head', (.36, .70, -.12), b); s.look(h, 5.0, 45, 12); s.move(h, 6.5, 1.4, rz=[0, 8, -6, 0])
    with s.at((.36, .70, -.12), bone=h):
        ball(s, (0, .14, 0), (.175, .165, .170), 'snowy', n=16, k=9); [ball(s, (q * .062, .18, .150), (.020, .026, .014), 'coal', n=8, k=5) for q in (-1, 1)]; s.tube([(0, .135, .150), (0, .130, .22), (.006, .120, .30)], [.026, .018, .004], 'carrot', n=7); [ball(s, (x, y, z), .013, 'coal', n=6, k=4) for x, y, z in ((-.075, .092, .137), (-.040, .070, .145), (0, .062, .149), (.040, .070, .145), (.075, .092, .137))]
        s.ringtube((0, .0, 0), .165, .042, 'cloth', n=20, k=7, rot=(90, 0, 0), crease=70); hat(s, (.02, .275, -.01), .13, .20, 'cloth2', 'gold', .3, h, (6, 0, -10))
    e = s.joint('Scarf', (.46, .68, .06), b); s.move(e, 2.6, None, rx=[0, 9, 0, -4]); s.sheet(lambda u, v: np.array([.44 + .085 * u, .69 - .26 * v, .085 + .05 * v + .012 * math.sin(v * 7)]), 3, 7, .018, 'cloth', bone=e, crease=60); [ball(s, (.36, y, .118 + d), .020, 'coal', n=8, k=5, bone=b) for y, d in ((.46, .0), (.55, .008), (.63, -.012))]
    a = s.joint('Arm', (.56, .60, -.06), b); s.move(a, 3.2, 1.6, rz=[0, 16, 4, 16, 0]); s.tube([(.54, .59, -.08), (.70, .66, .02), (.80, .80, .08)], [.018, .014, .012], 'darkt', n=6, bone=a); [s.tube([(.79, .78, .075), (.79 + x, .84 + y, .08 + z)], [.010, .005], 'darkt', n=5, bone=a) for x, y, z in ((.05, .02, .02), (-.04, .03, .03))]; turned(s, [(.006, .74), (.046, .90), (.048, .91)], 'waff', at=(.81, 0, .09), n=12, bone=a); ball(s, (.81, .935, .09), (.056, .056, .056), 'syr1', n=12, k=6, bone=a); s.tube([(.18, .59, -.10), (.06, .64, .04), (.0, .56, .08)], [.018, .014, .010], 'darkt', n=6, bone=b)
    s.fx('sparkle', (-.18, .8, 0), n=2, spread=.3, rise=.2, size=.08, colour='#c8f4ff')


@prop('Hall', solid=.85)
def FlossSnail(s):
    """Candyfloss, brought round by a snail: her shell's the machine, and it never stops turning. She doesn't mind being followed; she's used to it."""
    FAIR.on(s); s.paint('flossa', 'fur', C('#ff9ad0')); s.paint('flossb', 'fur', C('#a8c8ff')); s.paint('flossc', 'fur', C('#d8b0ff')); s.paint('skin', 'velvet', C('#ffd8a8')); s.paint('belly', 'plain', C('#fff0d8'))
    [wheel(s, (x, .148, z), .14, 'accent', 'gold', 'gold', 6) for x in (-.40, .40) for z in (-.40, .40)]; [s.tube([(-.42, .148, z), (.42, .148, z)], .014, 'gold', n=6) for z in (-.40, .40)]; [block(s, (q * .20, .205, z), (.05, .10, .08), 'gold', .010) for q in (-1, 1) for z in (-.40, .40)]; board(s, sized(loop([(-1, -1), (1, -1), (1.05, 0), (1, 1), (0, 1.12), (-1, 1), (-1.05, 0)], 3), .40, .62), .05, 'cloth2', (0, .27, 0), (-90, 0, 0), .014); board(s, sized(loop([(-1, -1), (1, -1), (1.05, 0), (1, 1), (0, 1.12), (-1, 1), (-1.05, 0)], 3), .43, .65), .022, 'gold', (0, .24, 0), (-90, 0, 0), .008)
    j = s.joint('Body', (0, .29, -.3)); s.move(j, 3.4, None, tall=[1, 1.03, 1, .98]); s.rings([[(math.cos(t) * a, max(.292, .37 + y + math.sin(t) * b), z) for t in np.linspace(0, TAU, 15)[:-1]] for z, y, a, b in ((-.68, -.06, .03, .02), (-.60, -.04, .10, .05), (-.40, .0, .19, .11), (0, .02, .24, .15), (.36, .02, .22, .14), (.52, .05, .18, .16), (.60, .10, .15, .17))], 'skin', crease=50, bone=j)
    n_ = s.joint('Neck', (0, .42, .52), j); s.move(n_, 5.0, None, rx=[0, 4, 0, -5], ry=[0, 0, 7, 0, -7]); s.look(n_, 5.0, 35, 8); cane(s, [(0, .40, .50), (0, .56, .68), (0, .80, .72)], [(0, .17), (.55, .145), (1, .15)], 'skin', 12, 14, bone=n_); ball(s, (0, .84, .74), (.175, .160, .165), 'skin', n=18, k=10, bone=n_)
    for k, q in enumerate((-1, 1)):            # eyes on stalks, that lean to whoever's hungry
        e = s.joint('Eye%d' % k, (q * .07, .94, .74), n_); s.lean(e, 3.2, 16); s.move(e, 3.6 + k * .7, 1.1, k * .8, rz=[0, q * 8, -q * 4, 0], rx=[0, 6, 0]); s.tube([(q * .07, .93, .74), (q * .10, 1.06, .76), (q * .115, 1.17, .78)], [.034, .024, .026], 'skin', n=9, bone=e); ball(s, (q * .118, 1.215, .785), .056, 'eyew', n=12, k=7, bone=e); ball(s, (q * .118, 1.217, .828), (.027, .032, .016), 'nose', n=9, k=5, bone=e); ball(s, (q * .108, 1.232, .842), (.009, .010, .005), 'white', n=6, k=4, bone=e); ball(s, (q * .118, 1.240, .782), (.059, .036, .058), 'cloth', n=12, k=6, bone=e)
        ball(s, (q * .115, .80, .865), (.034, .020, .018), 'cloth', n=9, k=5, bone=n_)
    s.tube(bend([(-.070, .800, .876), (0, .768, .888), (.070, .800, .876)], 5), .010, 'nose', n=5, bone=n_, crease=80); s.sheet(lambda u, v: np.array([(u - .5) * (.30 - .10 * v), .70 - .24 * v - .02 * (2 * u - 1) ** 2, .845 + .02 * math.sin(v * 3) - .055 * (2 * u - 1) ** 2]), 7, 5, .014, 'trim', bone=n_, crease=60); s.ringtube((0, .69, .715), .135, .018, 'trim', n=16, k=5, rot=(78, 0, 0), bone=n_)
    turned(s, [(.20, .47), (.30, .49), (.355, .56), (.36, .66), (.385, .68), (.36, .70), (.32, .66), (.05, .64)], 'copper', at=(0, 0, -.10), n=26, crease=60); [ball(s, (math.sin(a) * .355, .61, -.10 + math.cos(a) * .355), .026, 'gold', n=8, k=5) for a in np.linspace(0, TAU, 13)[:-1]]; t = s.joint('Swirl', (0, .66, -.10)); s.move(t, 5.0, None, ry=[0, 360])
    m = 60; P = []; Q = []                     # the shell: floss wound up into a point
    for k in range(m + 1):
        u = k / m; a = u * TAU * 3.4; r = .235 * (1 - u) ** .85 + .012; P.append((math.sin(a) * r, .745 + .56 * u ** .92, -.10 + math.cos(a) * r)); Q.append(.118 * (1 - u) ** .6 + .020)
    for g, mat in enumerate(('flossa', 'flossb', 'flossc')):
        s.tube(P[g * 20:g * 20 + 21], Q[g * 20:g * 20 + 21], mat, n=9, bone=t, crease=60)
    s.rings([s.ring((0, y, -.10), r, r, 18) for y, r in ((.655, .20), (.67, .30), (.74, .22), (.95, .12), (1.10, .05))], 'flossa', bone=t, crease=50); s.gem((0, 1.345, -.10), .05, .10, 'glow', n=5, bone=t); s.fx('sparkle', (0, 1.05, -.10), bone=t, n=3, spread=.32, rise=.3, size=.08, colour='#ffd0f0')
    for k, (x, z, y, c) in enumerate(((-.33, -.44, .95, 'flossb'), (.33, -.44, 1.03, 'flossc'), (-.36, .30, .86, 'flossa'), (.36, .30, .92, 'flossb'))):      # and some to take away
        f = s.joint('Floss%d' % k, (x, .30, z)); s.move(f, 3.0 + .4 * k, None, k * .7, rz=[0, 5, 0, -5], rx=[0, 3, 0, -2]); s.tube([(x, .285, z), (x, y - .10, z)], .010, 'white', n=6, bone=f); [s.blob((x + dx, y + dy, z + dz), r, c, n=10, k=6, bone=f, crease=60) for dx, dy, dz, r in ((0, 0, 0, .125), (.05, .07, .02, .095), (-.055, .06, -.02, .090), (0, .13, 0, .075), (.03, -.05, .05, .08))]; turned(s, [(.030, .285), (.034, .30), (.022, .36)], 'gold', at=(x, 0, z), n=9)
    cane(s, [(-.30, .28, -.60), (-.30, .70, -.86), (.30, .70, -.86), (.30, .28, -.60)], .018, 'gold', 16, 7); s.tube([(-.20, .70, -.862), (.20, .70, -.862)], .030, 'cloth', n=8); s.fx('hearts', (0, 1.25, .8), n=1, rise=.3, near=2.6)


@prop('Hall', solid=.85)
def CatTrolley(s):
    """The Kettle's trolley: a teapot that's a cat asleep (mind the tail, it's the handle), cups, a stand of tarts, and lace on both its shelves."""
    CATS.on(s); s.paint('lace', 'plain', C('#fff8ee'), brush=.08); s.paint('catc', 'glaze', C('#f0a050'), motif='stripes', motif_size=.10, motif_color='#d87a30', motif_w=.35, around=9); s.paint('jam', 'gem', C('#e8304a'), glow=.3); s.paint('jam2', 'gem', C('#ffb030'), glow=.3); s.paint('crust', 'plain', C('#dca050')); O = oval(.70, .40, 32, power=2.6)
    for q in (-1, 1):
        for g in (-1, 1):
            x, z = q * .50, g * .27; turned(s, [(.020, .15), (.032, .19), (.018, .24), (.022, .34), (.030, .38)], 'gold', at=(x, 0, z), n=10); turned(s, [(.024, .43), (.034, .47), (.019, .56), (.019, .70), (.034, .78), (.024, .82)], 'gold', at=(x, 0, z), n=10); w = s.joint('Castor%d%d' % (q > 0, g > 0), (x, .10, z)); s.move(w, 7.0 + q + g * .5, 1.2, ry=[0, 40, -30, 0]); s.tube([(x, .16, z), (x + .015, .115, z - .02), (x + .015, .062, z - .02)], [.020, .016, .014], 'gold', n=6, bone=w); s.ringtube((x + .015, .060, z - .02), .046, .014, 'iron', n=14, k=5, rot=(0, 90, 0), bone=w); ball(s, (x + .015, .060, z - .02), (.018, .044, .044), 'gold', n=10, k=5, bone=w)
    for y in (.38, .82):                       # two shelves, a cloth on each with its hem hanging
        board(s, O, .036, 'woodx', (0, y + .02, 0), (-90, 0, 0), .010); layers(s, inset(O, -.012), [(0, 0), (0, .010)], 'lace', (0, y + .040, 0), (-90, 0, 0)); e = np.array(inset(O, -.018)); m = len(e); K = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([e, e[:1]]), axis=0), axis=1))]); K /= K[-1]
        def hem(u, v, e=e, K=K, y=y):
            c = np.vstack([e, e[:1]]); x, z = np.interp(u, K, c[:, 0]), np.interp(u, K, c[:, 1]); f = 1 + .02 * v; return np.array([x * f, y + .048 - v * (.075 + .030 * abs(math.sin(u * math.pi * 20))), -z * f])
        s.sheet(hem, 61, 3, .008, 'lace', crease=70); s.tube([(x * 1.012, y + .012, -z * 1.018) for x, z in list(e) + [e[0]]], .010, 'gold', n=5, crease=80)
    B = s.joint('Cat', (-.20, .87, 0)); s.move(B, 4.2, None, tall=[1, 1.035, 1, .99])
    with s.at((-.20, .868, 0), bone=B):        # the pot: a cat curled up
        s.rings([s.ring((0, y, 0), a, b, 22) for y, a, b in ((0, .13, .12), (.02, .185, .17), (.10, .225, .205), (.19, .205, .19), (.26, .14, .13), (.275, .115, .105))], 'catc', crease=50); s.ringtube((0, .275, 0), .115, .012, 'gold', n=20, k=5, rot=(90, 0, 0), sy=.92)
        cane(s, [(.19, .10, .02), (.29, .13, .04), (.33, .23, .05), (.37, .29, .05)], [(0, .060), (.6, .036), (1, .026)], 'catc', 12, 10); s.tube([(.355, .272, .05), (.385, .303, .05)], [.031, .030], 'trim', n=10)        # one paw out: that's the spout
        t = s.joint('Tail', (-.19, .06, 0), B); s.move(t, 3.0, 1.4, rz=[0, -7, 3, 0]); cane(s, [(-.19, .05, 0), (-.34, .06, 0), (-.40, .18, 0), (-.33, .28, 0), (-.20, .25, 0)], [(0, .034), (.5, .030), (1, .022)], 'catc', 18, 9, bone=B)
        h = s.joint('Face', (.05, .20, .13), B); s.move(h, 5.4, 1.6, rz=[0, 6, -3, 0]); s.look(h, 3.4, 20, 8)
        with s.at((.05, .20, .15), (6, 14, 0), bone=h):
            ball(s, (0, .02, .02), (.120, .100, .095), 'catc', n=16, k=9); [s.spike((q * .070, .085, .02), (q * .098, .185, .01), .044, 'catc', n=5) for q in (-1, 1)]; [ball(s, (q * .030, -.012, .105), (.036, .028, .026), 'trim', n=10, k=6) for q in (-1, 1)]; ball(s, (0, .006, .120), (.015, .011, .012), 'nose', n=8, k=5); [s.tube(bend([(q * .078, .040, .092), (q * .054, .026, .112), (q * .030, .040, .110)], 4), .0065, 'nose', n=5, crease=80) for q in (-1, 1)]; [s.tube([(q * .050, -.008 + d, .115), (q * .155, -.004 + 2 * d, .10)], [.003, .0015], 'white', n=4) for q in (-1, 1) for d in (-.010, .012)]
    L_ = s.joint('Lid', (-.20, 1.145, 0), B); s.move(L_, 3.8, .9, tall=[1, 1.25, 1, 1.12, 1], rz=[0, 7, -5, 3, 0]); turned(s, [(.112, 1.142), (.115, 1.155), (.07, 1.185), (.02, 1.195)], 'catc', at=(-.20, 0, 0), n=18, bone=L_); fish_(s, (-.20, 1.225, 0), .13, 'silver', 'accent', L_, 25); s.fx('steam', (.19, 1.19, .05), n=4, size=.12, rise=.35, spread=.03)
    for k, (x, z, c) in enumerate(((.16, .24, 'pot'), (.34, .17, 'cloth'), (.02, .30, 'china'), (-.42, .22, 'pot'))):
        C_ = s.joint('Cup%d' % k, (x, .87, z)); s.move(C_, 6.0 + k, .8, k * .5, rz=[0, 4, -4, 2, 0]); turned(s, [(.05, .868), (.078, .880), (.080, .884), (.045, .876)], 'china', at=(x, 0, z), n=10, bone=C_); turned(s, [(.024, .878), (.030, .884), (.046, .915), (.048, .938), (.044, .936), (.030, .895)], c, at=(x, 0, z), n=10, bone=C_); turned(s, [(.042, .925), (.004, .926)], 'soil', at=(x, 0, z), n=9, bone=C_); s.ringtube((x + .056, .910, z), .017, .005, c, n=10, k=4, bone=C_)
    turned(s, [(.05, .868), (.055, .875), (.014, .89), (.012, 1.20), (.02, 1.22), (.006, 1.25)], 'gold', at=(.42, 0, -.12), n=12)       # tarts on a stand
    for f, (y, r, m) in enumerate(((.95, .155, 7), (1.10, .105, 4))):
        turned(s, [(.012, y - .006), (r, y), (r + .006, y + .012), (r, y + .008), (.012, y + .006)], 'china', at=(.42, 0, -.12), n=22)
        for k in range(m):
            a = TAU * k / m + f; X = np.array([.42 + math.sin(a) * r * .70, y + .006, -.12 + math.cos(a) * r * .70]); turned(s, [(.022, 0), (.036, .022), (.032, .024)], 'crust', at=X, n=7); ball(s, X + [0, .022, 0], (.027, .012, .027), ('jam', 'jam2')[k % 2], n=7, k=3)
    turned(s, [(.05, .424), (.09, .45), (.10, .52), (.09, .58), (.095, .585), (.08, .575)], 'cloth', at=(-.32, 0, .05), n=16); [ball(s, (-.32 + dx, .60, .05 + dz), .038, 'white', n=6, k=4) for dx, dz in ((-.03, .02), (.03, .02), (0, -.03))]; [bottle(s, (x, .424, z), 'round' if k % 2 else 'tall', .045, .16, ('jam', 'jam2', 'pot')[k % 3]) for k, (x, z) in enumerate(((.02, .12), (.16, -.02), (.05, -.12)))]; block(s, (.38, .466, .02), (.26, .085, .22), 'plank', .014); [ball(s, (.38 + dx, .53, .02 + dz), (.055, .036, .045), 'crust', n=10, k=6) for dx, dz in ((-.06, .05), (.06, .04), (0, -.05))]
    cane(s, [(-.50, .84, -.27), (-.72, .98, -.27), (-.72, .98, .27), (-.50, .84, .27)], .018, 'gold', 16, 7); s.tube([(-.704, .975, -.16), (-.704, .975, .16)], .028, 'cloth', n=8); s.fx('zzz', (-.10, 1.18, .2), n=1, size=.10, rise=.3)


@prop('Hall', solid=.85)
def CocoaWagon(s):
    """Cocoa for the sleepover, in a red wagon, in the one mug that's big enough: three marshmallows have got in to keep warm, and won't be coming out."""
    DOZE.on(s); s.paint('wagon', 'glaze', C('#d8404a')); s.paint('mug', 'glaze', C('#8ab0f0'), motif='star', motif_size=.16, motif_color='#fff4d0', around=9); s.paint('choc', 'glaze', C('#7a4428')); s.paint('mallow', 'velvet', C('#fffaf4')); s.paint('mallow2', 'velvet', C('#ffd0e0')); s.paint('cream', 'plain', C('#fffaf0'), brush=.08)
    for x in (-.52, .52):
        for z in (-.40, .40):
            w = s.joint('Wheel%d%d' % (x > 0, z > 0), (x, .168, z)); s.move(w, 9.0, 1.6, rx=[0, 8, -6, 0]); wheel(s, (x, .168, z), .16, 'white', 'iron', 'wagon', 7, bone=w)
    [s.tube([(-.52, .168, z), (.52, .168, z)], .016, 'iron', n=6) for z in (-.40, .40)]; [block(s, (q * .30, .225, z), (.06, .10, .10), 'iron', .010) for q in (-1, 1) for z in (-.40, .40)]
    b = lambda y, a, c: s.ring((0, y, 0), a, c, 32, 7); s.rings([b(.255, .42, .60), b(.27, .45, .63), b(.44, .48, .66), b(.46, .495, .675), b(.475, .49, .67), b(.46, .465, .645), b(.31, .43, .61)], 'wagon', crease=50); [s.stamp('star', (q * .478, .36, z), .11, '#fff4d0', (q, .15, 0), (0, 1, 0)) for q in (-1, 1) for z in (-.3, .3)]
    M = s.joint('Mug', (0, .30, .06)); s.move(M, 8.0, 1.4, rz=[0, 1.5, -1.5, 0]); n = 28; turned(s, [(.27, .30), (.31, .32), (.325, .40), (.325, .86), (.345, .895), (.33, .915), (.30, .89), (.295, .80)], 'mug', at=(0, 0, .06), n=n, crease=60, bone=M); turned(s, [(.300, .835), (.16, .838), (.01, .84)], 'choc', at=(0, 0, .06), n=n, bone=M); cane(s, [(.31, .76, .06), (.47, .78, .06), (.50, .60, .06), (.44, .46, .06), (.31, .46, .06)], [(0, .040), (.5, .034), (1, .040)], 'mug', 16, 10, bone=M)
    for k, (x, z, a, r, c) in enumerate(((-.13, .15, -20, .092, 'mallow'), (.10, .16, 24, .086, 'mallow2'), (-.01, -.06, 4, .100, 'mallow'))):         # asleep, up to their chins
        f = s.joint('Mallow%d' % k, (x, .84, z), M); s.move(f, 3.4 + .5 * k, None, k * .9, rz=[0, 5, 0, -5], rx=[0, 3, 0, -3])
        with s.at((x, .80, z), (0, a, 0), bone=f):
            turned(s, [(r * .80, 0), (r * .98, .015), (r, .07), (r * .98, .135), (r * .80, .155), (r * .2, .160)], c, n=16, crease=50); [s.tube(bend([(q * r * .62, .108, r * .80), (q * r * .42, .096, r * .94), (q * r * .22, .108, r * 1.0)], 4), .0055, 'nose', n=5, crease=80) for q in (-1, 1)]; ball(s, (0, .082, r * 1.0), (.012, .008, .006), 'red', n=7, k=4); [ball(s, (q * r * .66, .080, r * .76), (.016, .010, .010), 'cloth2', n=8, k=4) for q in (-1, 1)]
    s.fx('steam', (0, .95, .02), n=5, size=.24, rise=.55, spread=.16); s.fx('zzz', (-.13, 1.0, .15), n=1, size=.10, rise=.3)
    for q, z, c in ((-1, -.44, 'accent'), (1, -.46, 'cloth2'), (0, -.50, 'pot')):      # mugs for everyone else
        turned(s, [(.055, .312), (.062, .32), (.066, .43), (.070, .44), (.060, .435), (.056, .36)], c, at=(q * .22, 0, z), n=14); turned(s, [(.058, .415), (.004, .417)], 'choc', at=(q * .22, 0, z), n=12); s.ringtube((q * .22 + .078, .385, z), .026, .007, c, n=10, k=4); ball(s, (q * .22, .425, z), (.030, .018, .030), 'mallow', n=8, k=5)
    s.sheet(lambda u, v: np.array([-.40 - .115 * min(1, v * 3.2) + (.0 if v < .32 else -.008 * math.sin(u * 9)), .478 + .02 * math.sin(min(1, v * 3.2) * math.pi) - max(0, v - .30) * .34, (u - .5) * .46 + .22]), 8, 9, .022, 'cloth', crease=60); [s.tube([(-.525, .250, z), (-.530, .215, z)], [.010, .014], 'trim', n=5) for z in np.linspace(.02, .42, 9)]
    H = s.joint('Shaft', (0, .30, .62)); s.move(H, 7.0, 2.2, rx=[0, -3, 2, 0]); s.tube([(0, .30, .62), (0, .36, .80), (0, .86, 1.02)], .020, 'iron', n=7, bone=H); s.tube([(-.12, .86, 1.02), (.12, .86, 1.02)], .026, 'woodx', n=8, bone=H); block(s, (0, .30, .66), (.10, .06, .08), 'iron', .010); [layers(s, sized(loop([(0, 0), (1, .55), (1, -.55)], 2), .10, .10), [(0, 0), (.004, .02)], 'cloth', (0, .62, .93), (0, 0 if q > 0 else 180, 0), bone=H) for q in (-1, 1)]; ball(s, (0, .62, .935), .026, 'cloth2', n=8, k=5, bone=H)
    P = s.joint('Pole', (0, .30, -.60)); s.move(P, 5.0, None, rz=[0, 1.5, 0, -1.5]); cane(s, [(0, .29, -.60), (0, 1.10, -.66), (0, 1.52, -.52), (0, 1.56, -.34), (0, 1.50, -.28)], [(0, .022), (1, .012)], 'woody', 18, 7, bone=P); m = s.joint('Moon', (0, 1.50, -.28), P); s.move(m, 3.4, None, rz=[0, 9, 0, -9], rx=[0, 5, 0]); s.tube([(0, 1.505, -.28), (0, 1.38, -.28)], .006, 'gold', n=4, bone=m)
    with s.at((0, 1.24, -.28), (0, 0, -20), bone=m):
        board(s, [(math.cos(a) * .15, math.sin(a) * .15) for a in np.linspace(math.radians(70), math.radians(290), 14)] + [(math.cos(a) * .125 + .055, math.sin(a) * .125) for a in np.linspace(math.radians(282), math.radians(78), 12)], .07, 'glow', bevel=.018)
    lit(s, (0, 1.24, -.28), .9, m); s.fx('stars', (0, 1.24, -.28), bone=m, n=2, size=.06, spread=.16, rise=.1)
