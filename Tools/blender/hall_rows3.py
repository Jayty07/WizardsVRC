"""The last of what stood in rows of the same: library ladders, skulls, shelves of pots, draughts, heaps of mattresses, fire irons, velvet ropes, owls on perches, what glows in casks, nets, stumps, driftwood, pianos, frames of chimes (family Hall)."""
import math

import numpy as np

from fine import *
from hall_books import READ
from hall_elements import FORGE
from hall_games import PLAYS
from hall_grotto import SEA
from hall_inn import INN
from hall_kit import *
from hall_market import BREW, FAIR
from hall_mirrors import SWAN
from hall_rows import FERN, FROST, notes, round_
from hall_rows2 import SKYB, crescent, hoop
from hall_spirits import EVEN, TOMB
from hall_theatre import PLAY
from hall_tree import TREE
from hall_upper import ARTS, CATS, DOZE
from props import prop


# ------------------------------------------------------------------ indoors
@prop('Hall', n=4, solid=.6)
def RollLadder(s, i):
    """A library ladder, 5 m, leaning towards -z: 0 on brass wheels, an owl asleep on its ninth rung, 1 a giraffe, who doesn't mind, 2 a vine that's grown to the right width, and the snail who's been climbing it since spring, 3 with a bookworm wound all the way up."""
    (READ, TREE, FERN, READ)[i].on(s); s.paint('beak', 'glaze', C('#f0a030')); H = 5.0; T = lambda x, y, z=0: (x, y, z)
    with s.at((0, 0, 0), (-10.5, 0, 0)):
        if i == 1:
            fur(s, 'gir', '#f2c878', freq=12.); s.paint('spot', 'velvet', C('#b06a30')); s.paint('muzzle', 'velvet', C('#fff0d8')); [cane(s, [T(q * .36, .03), T(q * .33, 1.6), T(q * .31, 3.2), T(q * .20, 4.15)], [(0, .062), (.5, .055), (1, .060)], 'gir', 14, 9) for q in (-1, 1)]; [ball(s, T(q * .36, .035), (.095, .06, .12), 'darkx', n=10, k=5) for q in (-1, 1)]; r = np.random.default_rng(4)
            for k in range(24):
                q = (-1) ** k; y = .25 + 3.7 * k / 24; a = r.uniform(-.7, .7); x = q * float(np.interp(y, (0, 1.6, 3.2, 4.15), (.36, .33, .31, .20))); ball(s, T(x + math.sin(a) * .045, y, math.cos(a) * .048), (.034, .055, .020), 'spot', n=6, k=4)
            [s.tube([T(-.33 + .02 * y / 4, y), T(.33 - .02 * y / 4, y)], .030, 'woodx', n=7) for y in np.arange(.35, 3.7, .33)]; cane(s, [T(0, 3.95), T(0, 4.25, .02), T(0, 4.52, .06)], [(0, .17), (1, .13)], 'gir', 6, 11); s.tube([T(-.22, 4.02), T(.22, 4.02)], .085, 'gir', n=9); head(s, T(0, 4.48, .06), .22, 'gir', ears='long', iris='#5a3a1a', turn=(46, 26), snout_=1.25, ear=.55, face=0); [s.tube([T(q * .07, 4.80, .05), T(q * .09, 4.99, .03)], [.024, .020], 'gir', n=6, bone='Head') for q in (-1, 1)]; [ball(s, T(q * .09, 5.00, .03), .036, 'spot', n=8, k=5, bone='Head') for q in (-1, 1)]
            [tassel(s, T(q * .20, 3.99, .070), .10, 'cloth') for q in (-1, 1)]; hoop(s, T(0, 4.30, .03), .165, .165, .06, .02, 'cloth', 16)
        elif i == 2:
            for q in (-1, 1):
                P = [T(q * (.34 + .03 * math.sin(k * 1.4)), .0 + H * k / 11, .03 * math.cos(k * 1.7)) for k in range(12)]; cane(s, P, [(0, .070), (.6, .050), (1, .026)], 'woody', 26, 7); P2 = [T(q * (.34 + .075 * math.sin(k * 1.1 + 1)), H * k / 14, .075 * math.cos(k * 1.1 + 1)) for k in range(15)]; cane(s, P2, [(0, .026), (1, .012)], 'stem', 34, 5)
            rail = lambda q, y, out=0.0, f=0.0: T(q * (.34 + .03 * math.sin(y * 11 / H * 1.4) + out * float(np.interp(y / H, (0, .6, 1), (.070, .050, .026)))), y, .03 * math.cos(y * 11 / H * 1.7) + f * float(np.interp(y / H, (0, .6, 1), (.070, .050, .026))))
            for k, y in enumerate(np.arange(.36, 4.8, .37)):
                s.tube(bend([T(-.36, y + .03), T(0, y - .02 + .03 * (k % 2)), T(.36, y - .01)], 4), .026, 'woodx', n=6); q = (-1) ** k; [blade(s, rail(q, y + .05 * m, .6), T(q * .56, y + .10 + .06 * m, .10 * (-1) ** m), .12, 'leaf', .05, n=3) for m in range(2)]; k % 3 == 1 and flower(s, rail(-q, y + .02, .3, .75), .075, 6, ('petal', 'accent', 'trim')[k // 3 % 3], face=(-q * .4, .2, 1), cup=.25)
            j = s.joint('Snail', T(.34, 3.42, .06)); s.move(j, 60.0, None, y=[0, .16, 0], rz=[0, 2, 0, -2]); c = np.array(T(.34, 3.42, .075))
            with s.at((0, 0, 0), bone=j):
                s.tube([c + [0, -.12, -.01], c + [0, .0, .0], c + [0, .12, .0], c + [0, .17, .04]], [.012, .045, .042, .046], 'trim', n=8); curl(s, c + [0, -.01, .085], .095, .045, 'accent', turns=1.5, rot=(0, 90, 90)); [(s.tube([c + [q * .02, .14, .025], c + [q * .035, .24, .09]], .009, 'trim', n=5), ball(s, c + [q * .035, .245, .092], .017, 'ink', n=6, k=4)) for q in (-1, 1)]
            s.fx('leaves', T(0, 4.6, .1), n=2, spread=.3, rise=1.2)
        else:
            [s.tube([T(q * .36, .10), T(q * .32, 2.5), T(q * .26, H)], [.040, .036, .030], 'darky', n=8) for q in (-1, 1)]; [turned(s, [(.020, -.36), (.026, -.34), (.026, .34), (.020, .36)], 'woodx', at=T(0, y), rot=(0, 0, 90), n=8) for y in np.arange(.42, 4.8, .32)]; [ball(s, T(q * .26, H + .03), .050, 'gold', n=10, k=6) for q in (-1, 1)]
            for q in (-1, 1):
                w = s.joint('Wheel%d' % (q > 0), T(q * .37, .085)); s.move(w, 14.0, None, rx=[0, 40, -30, 0]); s.ringtube(T(q * .37, .085), .066, .020, 'gold', n=16, k=6, rot=(0, 90, 0), bone=w); [s.tube([T(q * .37, .085), T(q * .37, .085 + math.sin(a) * .06, math.cos(a) * .06)], .009, 'gold', n=4, bone=w) for a in np.linspace(0, TAU, 6)[:-1]]; s.tube([T(q * .33, .085), T(q * .41, .085)], .018, 'gold', n=7); cane(s, [T(q * .26, H - .04), T(q * .26, H + .02, -.10), T(q * .26, H - .08, -.16)], .020, 'gold', 6, 6)
            if i == 0:
                bird(s, T(.02, 3.012, 0), .13, 'woodx', belly='trim', quill='darkx', name='Hoot', iris='#ffd040', tail=.45); s.fx('zzz', T(.10, 3.50, .06), n=2); l = s.joint('Lamp', T(-.40, 2.0)); s.move(l, 4.2, None, rz=[0, 7, 0, -7]); s.tube([T(-.33, 2.0), T(-.42, 2.0)], .014, 'gold', n=6); s.ringtube(T(-.40, 1.965), .030, .007, 'gold', n=10, k=4, bone=l); ball(s, T(-.40, 1.80), (.075, .10, .075), 'pane', n=10, k=6, bone=l); turned(s, [(.02, .07), (.075, .05), (.08, .03), (.03, .02)][::-1], 'gold', at=T(-.40, 1.87), n=10, bone=l); turned(s, [(.03, -.02), (.06, 0), (.07, .02)], 'gold', at=T(-.40, 1.70), n=10, bone=l); lit(s, T(-.40, 1.80, .06), .9, l, .4)
            else:
                s.paint('worm', 'velvet', C('#8ac84a')); s.paint('wormb', 'velvet', C('#e8f0a0')); P = [T(math.cos(a) * .34, .30 + 4.05 * k / 30, math.sin(a) * .115) for k, a in enumerate(np.linspace(0, 7 * math.pi, 31))]; b = s.joint('Worm', T(0, 4.35)); s.move(b, 5.0, None, ry=[0, 10, 0, -10], rz=[0, 4, 0, -4]); s.tube(P[:-1], .062, 'worm', n=8); [ball(s, np.array(P[k]) * [1.02, 1, 1.2], (.066, .036, .066), 'wormb', n=8, k=4) for k in range(2, 29, 3)]
                e = np.array(P[-2]); f = e + [.10, .20, .16]; cane(s, [np.array(P[-3]), e, (e + f) / 2 + [.05, -.02, .04], f], [(0, .060), (1, .070)], 'worm', 8, 9, bone=b); ball(s, f + [0, .05, .02], (.115, .105, .105), 'worm', n=13, k=8, bone=b)
                with s.at((0, 0, 0), bone=b):
                    eyes(s, f + [0, .08, .105], .085, .024, '#3a2a10', 'worm', parent='Worm', name='WLid'); [s.ringtube(f + [q * .045, .08, .128], .036, .006, 'gold', n=14, k=4) for q in (-1, 1)]; s.tube([f + [-.010, .08, .130], f + [.010, .08, .130]], .005, 'gold', n=4); [s.tube([f + [q * .078, .08, .126], f + [q * .110, .07, .03]], .005, 'gold', n=4) for q in (-1, 1)]; s.tube(bend([f + [-.03, .015, .108], f + [0, .003, .114], f + [.03, .015, .108]], 4), .006, 'ink', n=5, crease=80)
                s.fx('letters', f + [0, .10, .12], n=3)
            s.fx('dust', T(0, 3.0, .3), n=4, spread=.6)


@prop('Hall', n=6, solid=.6)
def BeastHead(s, i):
    """Whose it was, nobody likes to say; there's a light on in each of them. 0 a cat's, on the books it was reading, 1 a dragon's, 2 a ram's, 3 a hare's, somebody's made it a crown of flowers, 4 a raven's, in its hat, 5 three mice's, one on another. Some .7 high."""
    TOMB.on(s); s.paint('bone', 'glaze', C('#f2ead8')); s.paint('boned', 'glaze', C('#d8c8b0')); s.paint('dk', 'plain', C('#2a2038'), brush=.1); s.paint('ember', 'glow', C(('#8affc0', '#ffb040', '#c090ff', '#ffb0d8', '#80d0ff', '#e8ff80')[i]), hot=C('#ffffff'))
    def socket(c, x, y, z, r, q=1.0):
        for e in (-1, 1):
            ball(s, np.array(c) + [e * x, y, z], (r, r * 1.05 * q, r * .55), 'dk', n=10, k=6); ball(s, np.array(c) + [e * x, y, z + r * .34], (r * .42, r * .46, r * .34), 'ember', n=8, k=5)
    if i == 0:
        h = books(s, (0, 0, 0), 3, seed=8, w=.44, d=.36); c = np.array([0, h + .165, 0]); ball(s, c, (.20, .185, .20), 'bone', n=15, k=9); ball(s, c + [0, -.095, .13], (.115, .085, .115), 'bone', n=12, k=7); socket(c, .080, .005, .155, .060); s.slab([(-.024, .014), (.024, .014), (0, -.022)], .03, 'dk', c=c + [0, -.066, .238]); [s.spike(c + [q * .13, .12, -.01], c + [q * .175, .31, -.02], .070, 'bone', n=6, steps=1) for q in (-1, 1)]; [s.spike(c + [q * .05, -.145, .205], c + [q * .05, -.195, .205], .018, 'white', n=5, steps=1) for q in (-1, 1)]; [s.tube([c + [q * .05, -.085, .215], c + [q * .20, -.07 + .03 * m, .25]], .004, 'boned', n=4) for q in (-1, 1) for m in (-1, 1)]; candle(s, (.02, h + .325, -.02), .12, .032)
    elif i == 1:
        c = np.array([0, .24, -.06]); ball(s, c, (.23, .20, .24), 'bone', n=15, k=9); s.tube([c + [0, -.03, .10], c + [0, -.05, .32], c + [0, -.07, .50]], [.165, .135, .095], 'bone', n=11, flat=(1, .72)); s.tube([c + [0, -.155, .02], c + [0, -.19, .28], c + [0, -.175, .44]], [.12, .10, .065], 'boned', n=10, flat=(1, .40)); socket(c, .115, .045, .165, .062); [ball(s, c + [q * .042, -.045, .500], (.018, .016, .020), 'dk', n=6, k=4) for q in (-1, 1)]; [cane(s, [c + [q * .12, .13, -.10], c + [q * .20, .27, -.24], c + [q * .18, .40, -.40]], [(0, .060), (1, .008)], 'boned', 7, 8) for q in (-1, 1)]
        [s.spike(c + [q * (.105 - .012 * k), -.115, .22 + .07 * k], c + [q * (.105 - .012 * k), -.185, .225 + .07 * k], .024, 'white', n=5, steps=1) for q in (-1, 1) for k in range(4)]; [s.spike(c + [0, y, z], c + [0, y + .11, z - .05], .045, 'boned', n=5, steps=1) for y, z in ((.165, -.04), (.135, -.13), (.070, -.20))]; s.fx('smoke', c + [0, .02, .58], n=2, size=.09, rise=.45); s.fx('sparks', c + [0, -.12, .50], n=3, rise=.4); ball(s, c + [0, -.20, -.10], (.15, .06, .14), 'boned', n=9, k=5)
    elif i == 2:
        c = np.array([0, .30, 0]); boulder(s, (0, .06, 0), (.26, .10, .24), 'rock', 5, 11, 6); ball(s, c, (.165, .185, .165), 'bone', n=14, k=9); s.tube([c + [0, -.02, .08], c + [0, -.10, .22], c + [0, -.17, .32]], [.125, .092, .058], 'bone', n=10); socket(c, .095, .01, .115, .050); [ball(s, c + [q * .025, -.162, .322], (.013, .020, .014), 'dk', n=6, k=4) for q in (-1, 1)]
        for q in (-1, 1):
            P = [c + [q * (.07 + .22 * math.sin(a * .55) + .02 * a), .015 + .165 * math.cos(a) - .012 * a, -.04 - .15 * math.sin(a) + .02 * a] for a in np.linspace(0, 5.4, 18)]; s.tube(P, [(0, .075), (.6, .050), (1, .010)], 'boned', n=8)
        candle(s, tuple(c + [0, .165, -.02]), .14, .030); [ball(s, c + [x, .175, z], (.045, .016, .040), 'wax', n=8, k=4) for x, z in ((.02, .0), (-.03, -.03))]
    elif i == 3:
        c = np.array([0, .22, 0]); ball(s, (0, .045, 0), (.24, .06, .24), 'leafy', n=12, k=5); ball(s, c, (.150, .150, .165), 'bone', n=14, k=9); ball(s, c + [0, -.065, .12], (.085, .070, .095), 'bone', n=11, k=7); socket(c, .080, .010, .105, .044); s.slab([(-.016, .010), (.016, .010), (0, -.016)], .02, 'dk', c=c + [0, -.045, .212]); [s.tube([c + [q * .016, -.115, .185], c + [q * .016, -.165, .190]], .015, 'white', n=5) for q in (-1, 1)]; [ball(s, c + [0, -.09, .02], (.10, .11, .11), 'bone', n=10, k=6)]; [cane(s, [c + [q * .06, .12, -.03], c + [q * .10, .30, -.06], c + [q * (.13 if q < 0 else .21), .48 - .12 * (q > 0), -.09]], [(0, .035), (.5, .044), (1, .012)], 'bone', 7, 8) for q in (-1, 1)]
        for k in range(9):
            a = TAU * k / 9; p = c + [math.cos(a) * .103, .092, math.sin(a) * .112]; [blade(s, p, p + [math.cos(a + g) * .09, .03, math.sin(a + g) * .09], .05, 'leaf', .05, n=3) for g in (-.7, .7)]; flower(s, p + [math.cos(a) * .006, .006, math.sin(a) * .006], .050, 6, ('petal', 'cloth', 'trim')[k % 3], face=(math.cos(a), .7, math.sin(a)), cup=.2)
        s.fx('petals', c + [0, .35, 0], n=3, spread=.25, rise=.5)
    elif i == 4:
        c = np.array([0, .24, 0]); turned(s, [(.20, 0), (.21, .02), (.12, .05), (.07, .10), (.09, .13)], 'stone', n=16); ball(s, c, (.130, .130, .150), 'bone', n=14, k=9); s.tube(bend([c + [0, -.015, .10], c + [0, -.02, .24], c + [0, -.075, .40]], 5), [(0, .078), (.4, .052), (1, .008)], 'boned', n=9); s.tube(bend([c + [0, -.065, .08], c + [0, -.075, .20], c + [0, -.115, .33]], 4), [(0, .055), (1, .008)], 'boned', n=8, flat=(1, .5)); socket(c, .080, .020, .075, .044); H = s.joint('Hat', c + [.02, .115, -.02]); s.move(H, 5.0, .7, rz=[0, -7, 3, 0], y=[0, .010, 0, 0, 0])
        with s.at(c + [.015, .088, -.015], (-8, 0, -9), bone=H):
            turned(s, [(.165, 0), (.170, .010), (.110, .018), (.105, .20), (.118, .215), (.02, .22)], 'dk', n=18); turned(s, [(.112, .022), (.114, .03), (.113, .065), (.108, .07)], 'cloth', n=18, cap0=False, cap1=False); blade(s, (.10, .05, .02), (.20, .24, .0), .06, 'accent', .05, n=4)
        s.fx('feathers', c + [0, .2, 0], n=2, spread=.2, rise=.5)
    else:
        for k, (x, y, z, q, a) in enumerate(((0, .115, 0, .135, 0), (.018, .325, -.01, .105, 24), (-.012, .485, .0, .078, -20))):
            with s.at((x, y, z), (0, a, 0)):
                ball(s, (0, 0, 0), (q, q * .92, q), 'bone', n=13, k=8); s.tube([(0, -q * .2, q * .6), (0, -q * .34, q * 1.30)], [q * .56, q * .16], 'bone', n=9); ball(s, (0, -q * .33, q * 1.34), q * .10, 'dk', n=7, k=4); [ball(s, (e * q * .74, q * .72, -q * .10), (q * .46, q * .46, q * .15), 'bone', n=11, k=6) for e in (-1, 1)]; [ball(s, (e * q * .74, q * .72, -q * .01), (q * .28, q * .28, q * .13), 'boned', n=9, k=5) for e in (-1, 1)]; socket((0, 0, 0), q * .46, q * .10, q * .70, q * .29)
        turned(s, [(.20, 0), (.22, .012), (.20, .02)], 'stone', n=16); candle(s, (0, .555, -.01), .09, .022); block(s, (.15, .045, .13), (.10, .06, .07), 'cloth2', .006, (0, 30, 0))
    s.fx('wisps', (0, .45, 0), n=2, spread=.15, colour='Glow'); lit(s, (0, .30, .20), .7, None, .30)


@prop('Hall', n=3, ground=None, fix='wall')
def PotShelf(s, i):
    """1.54 m of shelf, its top at y 0, its back at z 0, with what the pottery class made: 0 cats, 1 whatever happened when he let go, 2 teapots, one of them in love."""
    ARTS.on(s); cs = [s.paint('pt%d' % k, 'glaze', C(c)) or 'pt%d' % k for k, c in enumerate(('#e8584a', '#4ab0d8', '#f0b03a', '#7ac86a', '#b07ae0', '#f8f0e0'))]; block(s, (0, -.03, .21), (1.54, .06, .42), 'woodx', .012); [cane(s, [(q * .56, -.40, .015), (q * .56, -.30, .10), (q * .56, -.16, .30), (q * .56, -.055, .36)], .020, 'iron', 7, 6) for q in (-1, 1)]; [curl(s, (q * .56, -.20, .11), .075, .016, 'iron', rot=(0, 90, 0)) for q in (-1, 1)]; [s.tube([(q * .56, -.40, .012), (q * .56, -.05, .012)], .014, 'iron', n=5) for q in (-1, 1)]
    if i == 0:
        for k, (x, q, m, a) in enumerate(((-.56, 1.0, 'pt0', 14), (-.19, .82, 'pt5', -10), (.18, 1.12, 'pt1', 6), (.57, .9, 'pt2', -18))):
            with s.at((x, 0, .20), (0, a, 0), ):
                turned(s, [(.075 * q, 0), (.125 * q, .05 * q), (.135 * q, .15 * q), (.10 * q, .24 * q), (.085 * q, .27 * q)], m, n=14); j = s.joint('Lid%d' % k, (x, .27 * q, .20)); s.move(j, 5.0 + .4 * k, .9, k, y=[0, .008, 0, .005, 0], rz=[0, 3, -2, 0]); ball(s, (0, .315 * q, 0), (.105 * q, .085 * q, .095 * q), m, n=13, k=8, bone=j); [s.spike((e * .06 * q, .37 * q, 0), (e * .085 * q, .455 * q, 0), .042 * q, m, n=6, steps=1, bone=j) for e in (-1, 1)]; [ball(s, (e * .038 * q, .325 * q, .081 * q), (.012, .016, .010), 'ink', n=7, k=5, bone=j) for e in (-1, 1)]; ball(s, (0, .302 * q, .095 * q), (.010, .007, .007), 'red', n=6, k=4, bone=j); [s.tube([(e * .02 * q, .298 * q, .080 * q), (e * .085 * q, .303 * q + .012 * d, .080 * q)], .003, 'white', n=3, bone=j) for e in (-1, 1) for d in (-1, 1)]; cane(s, [(.11 * q, .06 * q, -.03), (.20 * q, .10 * q, -.02), (.19 * q, .21 * q, 0)], [(0, .022), (1, .014)], m, 7, 6)
        s.fx('paws', (0, .02, .36), n=2, spread=.6)
    elif i == 1:
        for k, (x, m, w) in enumerate(((-.58, 'pt3', .05), (-.24, 'pt4', -.07), (.12, 'pt1', .09), (.50, 'pt0', -.05))):
            H = (.34, .46, .30, .42)[k]; q = (.095, .080, .115, .085)[k]; s.rings([s.ring((x + w * math.sin(u * 3.4), H * u, .20 + w * .5 * math.sin(u * 5)), q * p, q * p, 13) for u, p in ((0, .72), (.08, 1.0), (.30, 1.18), (.55, .86), (.78, .58), (.90, .74), (1.0, .92))], m, cap1=False, crease=70); x1, z1 = x + w * math.sin(3.4), .20 + w * .5 * math.sin(5); s.ringtube((x1, H, z1), q * .92, .010, 'pt5', n=16, k=5, rot=(90, 0, 0)); turned(s, [(.002, H * .93), (q * .84, H * .92)][::-1], 'ink', at=(x1, 0, z1), n=12, cap0=False)
            if k in (1, 3):
                j = s.joint('Sprig%d' % k, (x1, H * .9, z1)); s.move(j, 4.4, None, k, rz=[0, 5, 0, -5]); [(s.tube([(x1, H * .90, z1), (x1 + .07 * d, H + .18, z1 + .02)], .006, 'stem', n=4, bone=j), flower(s, (x1 + .07 * d, H + .18, z1 + .02), .05, 6, ('petal', 'trim', 'cloth')[d + 1], face=(d * .5, .6, .8), bone=j)) for d in (-1, 0, 1)]
        s.fx('what', (.12, .40, .22), n=1)
    else:
        for k, (x, m, q, a) in enumerate(((-.52, 'pt1', 1.05, 0), (.0, 'pt5', .85, 180), (.50, 'pt0', 1.0, 180))):
            j = s.joint('Pot%d' % k, (x, 0, .20)); s.move(j, 3.6 + .3 * k, .8, k, rz=[0, 3, -3, 2, 0])
            with s.at((x, 0, .20), (0, a, 0), bone=j):
                turned(s, [(.07 * q, 0), (.13 * q, .05 * q), (.145 * q, .13 * q), (.10 * q, .21 * q), (.075 * q, .225 * q)], m, n=15); turned(s, [(.082 * q, .222 * q), (.05 * q, .25 * q), (.018 * q, .262 * q), (.026 * q, .285 * q), (.006, .30 * q)], 'gold', n=12); cane(s, [(.12 * q, .09 * q, 0), (.20 * q, .12 * q, 0), (.235 * q, .22 * q, 0)], [(0, .030 * q), (1, .015 * q)], m, 7, 7); cane(s, [(-.11 * q, .18 * q, 0), (-.21 * q, .20 * q, 0), (-.215 * q, .10 * q, 0), (-.12 * q, .07 * q, 0)], .013 * q, 'gold', 9, 6); s.stamp(('star', 'heart', 'heart')[k], (0, .13 * q, .146 * q * (1 if a == 0 else 1)), .10, '#fff4e0', (0, 0, 1), (0, 1, 0)) if a == 0 else None
            tip = np.array([x + (.235 if a == 0 else -.235) * q, .22 * q, .20]); s.fx('steam', tip + [0, .03, 0], n=2, size=.07, rise=.28, bone=j)
        s.fx('hearts', (.24, .34, .20), n=2)


@prop('Hall', n=3, solid=.8)
def DraughtTable(s, i):
    """A table with draughts on it, a game half played: 0 the inn's, on a barrel, 1 mice against frogs, 2 laid out on a tree's round. 1.6 across, 1.05 high; a piece moves when nobody's looking."""
    (INN, PLAYS, TREE)[i].on(s); s.paint('sqa', 'plain', C(('#b8342e', '#2f6a4a', '#7a4a2c')[i]), brush=.2); s.paint('sqb', 'plain', C('#f0e4c8'), brush=.2); s.paint('pa', 'glaze', C(('#2a2430', '#8ad05a', '#5a3420')[i])); s.paint('pb', 'glaze', C(('#f4ead8', '#c0b0b8', '#f0c878')[i])); top = 1.0
    if i == 0:
        turned(s, [(.36, 0), (.42, .22), (.45, .45), (.42, .68), (.37, .945)], 'planky', n=20); [hoop(s, (0, y, 0), q, q, .06, .014, 'iron', 24) for y, q in ((.12, .398), (.45, .455), (.78, .405))]; O = oval(.82, .82, 28, power=5.0)
    elif i == 1:
        [cane(s, [(q * .30, .94, z * .30), (q * .50, .55, z * .50), (q * .40, .20, z * .40), (q * .56, .03, z * .56)], [(0, .055), (1, .038)], 'darkt', 9, 8) for q in (-1, 1) for z in (-1, 1)]; [ball(s, (q * .57, .035, z * .57), .05, 'gold', n=8, k=5) for q in (-1, 1) for z in (-1, 1)]; [s.tube([(q * .42, .24, -.42 * q), (-q * .42, .24, .42 * q)], .024, 'woodx', n=6) for q in (-1, 1)]; block(s, (0, .93, 0), (1.16, .10, 1.16), 'dplank', .02); O = oval(.82, .82, 28, power=7.0)
    else:
        s.paint('bark', 'oak', C('#6a4428'), grain='y'); s.paint('rings', 'oak', C('#d8a868'), grain='x'); turned(s, [(.50, 0), (.42, .06), (.36, .22), (.34, .60), (.40, .86), (.52, .94)], 'bark', n=18); [cane(s, [round_(.34, a, .22), round_(.56, a + 6, .10), round_(.78, a - 4, .02)], [(0, .11), (1, .02)], 'bark', 6, 7) for a in (20, 95, 170, 240, 310)]; r = np.random.default_rng(3); O = [(math.cos(TAU * k / 26) * (.84 + .05 * r.uniform(-1, 1)), math.sin(TAU * k / 26) * (.84 + .05 * r.uniform(-1, 1))) for k in range(26)]
    layers(s, O, [(.03, 0), (0, .02), (0, .07), (.02, .09)], 'woodx' if i < 2 else 'rings', (0, .93, 0), (-90, 0, 0)); y = .93 + .09
    S = .15; block(s, (0, y + .006, 0), (8 * S + .08, .024, 8 * S + .08), 'darkx', .006); y += .018
    for a in range(8):
        for b in range(8):
            x, z = (a - 3.5) * S, (b - 3.5) * S; s.mesh([(x - S / 2, y + .002, z - S / 2), (x + S / 2, y + .002, z - S / 2), (x + S / 2, y + .002, z + S / 2), (x - S / 2, y + .002, z + S / 2)], [(0, 3, 2, 1)], 'sqa' if (a + b) % 2 else 'sqb', orient=False)
    G = ((1, 0, 'a'), (3, 0, 'a'), (5, 0, 'a'), (0, 1, 'a'), (4, 1, 'a'), (3, 2, 'a'), (6, 3, 'a'), (2, 5, 'b'), (4, 5, 'b'), (1, 6, 'b'), (5, 6, 'b'), (0, 7, 'b'), (6, 7, 'b'), (4, 7, 'b'))
    for k, (a, b, w) in enumerate(G):
        p = np.array([(a - 3.5) * S, y + .001, (b - 3.5) * S]); m = 'p' + w; j = None
        if k in (5, 7):
            j = s.joint('Piece%d' % k, p); q = 1 if k == 5 else -1; s.move(j, 16.0, 2.0, k, x=[0, S, S], z=[0, q * S, q * S])
        if i == 1:
            with s.at(p, (0, 0 if w == 'a' else 180, 0), bone=j):
                turned(s, [(.050, 0), (.052, .008), (.046, .014)], 'gold' if w == 'a' else 'silver', n=12); ball(s, (0, .042, 0), (.038, .034, .040), m, n=10, k=6)
                if w == 'a':
                    [ball(s, (e * .018, .076, .012), .014, m, n=7, k=4) for e in (-1, 1)]; [ball(s, (e * .018, .078, .023), .006, 'ink', n=5, k=3) for e in (-1, 1)]
                else:
                    [ball(s, (e * .024, .076, -.004), (.017, .017, .008), m, n=8, k=4) for e in (-1, 1)]; ball(s, (0, .044, .042), .007, 'red', n=5, k=3); cane(s, [(0, .02, -.036), (.03, .016, -.055), (.045, .022, -.045)], .004, m, 5, 4)
        else:
            turned(s, [(.052, 0), (.056, .006), (.056, .022), (.050, .028), (.040, .024)], m, at=p, n=14, bone=j); k in (0, 13) and turned(s, [(.052, .028), (.056, .034), (.056, .048), (.050, .054), (.040, .050)], m, at=p, n=14, bone=j)
    if i == 0:
        c = np.array([.66, 1.018, .62]); turned(s, [(.05, 0), (.055, .01), (.052, .12), (.044, .12), (.042, .02)], 'copper', at=c, n=12); s.ringtube(c + [.062, .065, 0], .030, .008, 'copper', n=10, k=4); ball(s, c + [0, .122, 0], (.048, .020, .048), 'white', n=10, k=5)
    elif i == 2:
        c = np.array([-.70, 1.018, .42]); s.paint('sq', 'velvet', C('#c8703a')); s.paint('muzzle', 'velvet', C('#ffe8cc')); b = s.joint('Squirrel', c); s.move(b, 3.4, .9, tall=[1, 1.08, .96, 1])
        with s.at(c, (0, 120, 0), bone=b):
            ball(s, (0, .085, 0), (.070, .092, .075), 'sq', n=11, k=7); ball(s, (0, .078, .036), (.050, .070, .050), 'muzzle', n=9, k=6); cane(s, [(0, .03, -.06), (0, .09, -.16), (0, .23, -.14), (0, .29, -.06)], [(0, .03), (.6, .060), (1, .022)], 'sq', 8, 8)
        head(s, c + [math.sin(math.radians(120)) * .02, .155, math.cos(math.radians(120)) * .02], .070, 'sq', ears='tuft', iris='#2a1a10', name='SqHead', parent='Squirrel', face=120, turn=(46, 20))
    s.fx('bang' if i == 1 else 'sparkle', (0, 1.22, 0), n=1 if i == 1 else 3)


@prop('Hall', n=4, solid=.8)
def MatPile(s, i):
    """Mattresses to fall into: 0 a tower of nine, a pea under the lot, a ladder, and a crown left on the pillow, 1 a heap of clouds, 2 the cats' heap, one of them in it, 3 a giant's sandwich. 2.2 across; 1 to 3 are .6 high to sit on."""
    (SWAN, DOZE, CATS, INN)[i].on(s); cs = [s.paint('m%d' % k, 'velvet', C(c)) or 'm%d' % k for k, c in enumerate(('#ff9ab8', '#8ac8f0', '#ffd070', '#9ae0b0', '#c8a0f0', '#fff0dc', '#ff8a6a'))]; r = np.random.default_rng(i + 2)
    def mat(y, h, m, w=2.1, d=1.5, yaw=0, tilt=0, x=0, z=0, bone=None, n=3):
        with s.at((x, y + h / 2, z), (0, yaw, tilt), bone=bone):
            O = oval(w / 2, d / 2, 28, power=8.0); layers(s, O, [(.055, -h / 2), (0, -h / 2 + .05), (0, h / 2 - .05), (.055, h / 2)], m, rot=(-90, 0, 0), crease=70); [s.tube([(x, y_, -z) for x, z in O] + [(O[0][0], y_, -O[0][1])], .014, 'pipe', n=5) for y_ in (h / 2 - .045, .045 - h / 2)]; [ball(s, (w * (a - (n - 1) / 2) / n, h * .5, d * b), (.035, .014, .035), 'gold', n=7, k=4) for a in range(n) for b in (-.22, .22)]
    if i == 0:
        ball(s, (.1, .035, .1), .035, 'leaf', n=8, k=5); [mat(.02 + .225 * k, .235, cs[k % 7], 2.10 - .03 * k, 1.5 - .02 * k, r.uniform(-5, 5), 0, .05 * math.sin(k * 2.2), .04 * math.cos(k * 1.7), None if k < 7 else s.joint('Top%d' % k, (0, .02 + .225 * k, 0))) for k in range(9)]; [s.press('Top%d' % k, 1.2, .10) for k in (7, 8)]; y = .02 + .225 * 9 + .010; c = np.array([-.60, y + .125, .05])
        with s.at((0, 0, 0), bone='Top8'):
            pillow(s, (-.62, y + .055, 0), (.60, .17, .95), 'white', pipe='pipe'); turned(s, [(.105, 0), (.112, .012), (.110, .05), (.100, .05), (.100, .004)], 'gold', at=c, n=18); [(s.spike(c + [math.cos(a) * .105, .04, math.sin(a) * .105], c + [math.cos(a) * .118, .125, math.sin(a) * .118], .030, 'gold', n=4, steps=1), ball(s, c + [math.cos(a) * .119, .13, math.sin(a) * .119], .014, 'gem', n=6, k=4)) for a in np.linspace(0, TAU, 8)[:-1]]
        s.fx('sparkle', c + [0, .15, 0], n=4, spread=.2)
        [s.tube([(.72 + q * .20, 0, 1.12), (.72 + q * .18, 1.30, .92), (.72 + q * .17, 2.30, .78)], [.032, .028, .024], 'woody', n=7) for q in (-1, 1)]; [s.tube([(.52, y_, 1.12 - .148 * y_), (.92, y_, 1.12 - .148 * y_)], .020, 'woodx', n=6) for y_ in np.arange(.25, 2.2, .28)]; [ball(s, (.72 + q * .17, 2.32, .777), .036, 'gold', n=8, k=5) for q in (-1, 1)]
    elif i == 1:
        s.paint('cl', 'velvet', C('#f4f6ff')); j = s.joint('Heap', (0, 0, 0)); s.press(j, 1.5, .14)
        with s.at((0, 0, 0), bone=j):
            for x, z, q, m in ((-.70, -.30, .52, 'cl'), (.66, -.34, .55, 'cl'), (0, -.52, .55, 'm1'), (-.72, .40, .46, 'm0'), (.72, .38, .48, 'cl'), (0, .56, .50, 'cl'), (0, 0, .62, 'cl'), (-1.0, .04, .34, 'cl'), (1.02, .02, .34, 'm4')):
                ball(s, (x, .24, z), (q, .245 + .08 * (q > .6), q * .90), m, n=16, k=8)
            [pillow(s, (x, .53, z), (.46, .15, .34), m, (6, a, 0), pipe='pipe') for x, z, m, a in ((-.34, -.30, 'cloth', 24), (.40, -.22, 'cloth2', -30))]
        s.fx('zzz', (.2, .85, 0), n=2); s.fx('stars', (0, .7, 0), n=3, spread=.7)
    elif i == 2:
        for k, (y, h, m, w, d, a, t, x, z) in enumerate(((.0, .24, 'cloth', 2.1, 1.5, 0, 0, 0, 0), (.21, .23, 'm2', 1.95, 1.4, 34, 0, .08, .05), (.42, .22, 'm6', 1.7, 1.3, -22, 0, -.06, -.02))):
            mat(y, h, m, w, d, a, t, x, z)
        fur(s, 'cat', '#e89a50', freq=10.); s.paint('muzzle', 'velvet', C('#fff0e0')); c = np.array([-.42, .635, -.12]); b = s.joint('Cat', c); breathe(s, b, 4.6, .06)
        with s.at((0, 0, 0), bone=b):
            ball(s, c + [0, .10, 0], (.27, .13, .22), 'cat', n=15, k=8); cane(s, [c + [.22, .06, -.08], c + [.32, .04, .10], c + [.16, .04, .24], c + [-.06, .05, .23]], [(0, .045), (1, .028)], 'cat', 9, 7)
        head(s, c + [-.20, .08, .10], .115, 'cat', ears='point', name='CHead', parent='Cat', face=30, sleepy=.75, turn=(20, 8)); s.fx('zzz', c + [-.2, .36, .12], n=2); s.fx('hearts', c + [0, .3, 0], n=1); ball(s, (.62, .665, .34), .085, 'accent', n=11, k=7); cane(s, [(.62, .60, .42), (.80, .62, .56), (.94, .40, .70), (.98, .10, .84), (1.10, .012, .96)], .008, 'accent', 10, 4)
    else:
        s.paint('bread', 'velvet', C('#e8b878')); s.paint('crumbc', 'velvet', C('#fff0cc')); s.paint('ham', 'velvet', C('#ff9a9a')); s.paint('chs', 'velvet', C('#ffd040')); s.paint('let', 'velvet', C('#8ad05a')); O = loop([(-.95, -.70), (.95, -.70), (1.0, .30), (1.08, .62), (.62, .84), (0, .78), (-.62, .84), (-1.08, .62), (-1.0, .30)], 2)
        def slab(y, h, m, k=1.0, a=0, bone=None):
            with s.at((0, y, 0), (-90, 0, 0), bone=bone), s.at((0, 0, 0), (0, 0, a)):
                layers(s, sized(O, k), [(.05, 0), (0, .03), (0, h - .03), (.05, h)], m)
        slab(0, .16, 'bread'); slab(.150, .035, 'crumbc', .95); s.rings([[(math.cos(a) * (1.05 + .07 * math.sin(a * 9)) * q, .205 + .03 * math.sin(a * 13) * (q > .5) + e, math.sin(a) * (.80 + .06 * math.cos(a * 11)) * q) for a in np.linspace(0, TAU, 41)[:-1]] for q, e in ((.4, -.02), (1.0, -.012), (1.0, .012), (.4, .02))], 'let', crease=70); slab(.215, .07, 'ham', .98, 3); s.mesh([(-1.02, .312, -.74), (1.02, .312, -.74), (1.05, .30, .80), (.30, .312, .80), (.10, .19, 1.02), (-.20, .312, .80), (-1.05, .30, .78)], [(0, 6, 5, 4, 3, 2, 1), (0, 1, 2, 3, 4, 5, 6)], 'chs', orient=False); block(s, (0, .300, 0), (1.90, .030, 1.36), 'chs', .008); j = s.joint('Lid', (0, .31, 0)); s.press(j, 1.4, .30); slab(.310, .24, 'bread', 1.0, -2, j); slab(.548, .020, 'crumbc', .90, -2, j)
        c = np.array([.10, .56, -.30]); s.tube([c, c + [0, .62, 0]], .014, 'woodx', n=6, bone=j); ball(s, c + [0, .24, 0], .085, 'leaf', n=11, k=7, bone=j); ball(s, c + [0, .24, .075], .026, 'red', n=7, k=5, bone=j); f = s.joint('Flag', c + [0, .56, 0], 'Lid'); s.move(f, 2.6, None, ry=[0, 14, 0, -14]); s.mesh([c + [0, .60, 0], c + [.22, .58, .02], c + [.22, .42, .02], c + [0, .40, 0]], [(0, 1, 2, 3), (3, 2, 1, 0)], 'red', orient=False, bone=f); s.fx('crumbs', (0, .6, .5), n=3, spread=.5)


@prop('Hall', n=5)
def FireTools(s, i):
    """Poker, tongs, brush and shovel, about 1.05 high: 0 held by a stork, 1 in a dragon's tail, 2 in a boot, 3 round a lantern, 4 a hedgehog, who has the brush built in."""
    FORGE.on(s); s.paint('beak', 'glaze', C('#f0902a'))
    def tool(p, q, what, bone=None):
        p, q = np.array(p, float), np.array(q, float); d = (q - p) / np.linalg.norm(q - p); s.tube([p, q], .013, 'iron', n=6, bone=bone); ball(s, p - d * .015, .030, 'gold', n=9, k=6, bone=bone); s.tube([p + d * .03, p + d * .16], .018, 'gold', n=7, bone=bone)
        if what == 'shovel':
            s.mesh([q + [-.06, 0, .005], q + [.06, 0, .005], q + d * .15 + [.05, 0, .02], q + d * .17 + [0, 0, .022], q + d * .15 + [-.05, 0, .02], q + [-.06, 0, .005] - d * .0], [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], 'copper', orient=False, bone=bone)
        elif what == 'brush':
            ball(s, q, (.040, .025, .040), 'woodx', n=9, k=5, bone=bone); [s.tube([q + [math.cos(a) * .022, 0, math.sin(a) * .022], q + d * .13 + [math.cos(a) * .040, 0, math.sin(a) * .040]], [.012, .016], 'rope', n=5, bone=bone) for a in np.linspace(0, TAU, 8)[:-1]]
        elif what == 'tongs':
            [cane(s, [q, q + d * .07 + [e * .045, 0, 0], q + d * .15 + [e * .010, 0, 0]], .010, 'iron', 5, 5, bone=bone) for e in (-1, 1)]
        else:
            cane(s, [q, q + d * .07, q + d * .08 + [.045, .012, 0]], [(0, .013), (1, .004)], 'iron', 5, 5, bone=bone)
    W = ('poker', 'tongs', 'brush', 'shovel')
    if i == 0:
        turned(s, [(.20, 0), (.21, .025), (.12, .05), (.04, .06)], 'stone', n=18); s.paint('stk', 'velvet', C('#fff6ee')); s.tube([(0, .05, 0), (0, .40, 0)], .016, 'beak', n=6); cane(s, [(0, .30, .0), (0, .24, .10), (0, .34, .04), (0, .44, .02)], .014, 'beak', 6, 5); j = s.joint('Stork', (0, .42, 0)); s.move(j, 4.8, None, rz=[0, 2.5, 0, -2.5])
        with s.at((0, 0, 0), bone=j):
            ball(s, (0, .50, -.02), (.115, .115, .165), 'stk', n=14, k=9); [blade(s, (e * .09, .54, .04), (e * .06, .42, -.30), .12, 'ink', .03, n=4) for e in (-1, 1)]; cane(s, [(0, .55, .08), (0, .72, .17), (0, .88, .10), (0, .98, .13)], [(0, .055), (1, .038)], 'stk', 9, 8); ball(s, (0, 1.00, .14), (.055, .050, .062), 'stk', n=11, k=7); s.tube([(0, .995, .18), (0, .955, .36)], [.022, .004], 'beak', n=6); eyes(s, (0, 1.012, .172), .060, .011, '#3a2a1a', 'stk', parent='Stork', name='SLid')
        [tool((math.sin(a) * .155, .78 - .05 * k, math.cos(a) * .155 - .02), (math.sin(a) * .160, .22, math.cos(a) * .160 - .02), W[k]) for k, a in enumerate((1.3, 2.4, 3.9, 5.0))]; s.ringtube((0, .56, -.02), .150, .010, 'gold', n=24, k=5, rot=(90, 0, 0))
    elif i == 1:
        s.paint('dr', 'glaze', C('#d8482a')); j = s.joint('Drake', (0, 0, 0)); breathe(s, j, 5.0, .03); ball(s, (0, .13, 0), (.19, .13, .17), 'dr', n=14, k=8); [ball(s, (q * .13, .045, .12), (.06, .045, .08), 'dr', n=9, k=5) for q in (-1, 1)]; cane(s, [(0, .20, .08), (0, .34, .17), (0, .44, .12)], [(0, .09), (1, .065)], 'dr', 7, 9); ball(s, (0, .47, .15), (.080, .068, .095), 'dr', n=12, k=8); ball(s, (0, .445, .235), (.050, .038, .055), 'dr', n=10, k=6); eyes(s, (0, .49, .215), .080, .018, '#ffd040', 'dr', name='DLid'); [s.spike((q * .04, .500, .11), (q * .07, .62, .03), .028, 'gold', n=6, steps=1) for q in (-1, 1)]; [blade(s, (q * .12, .22, -.02), (q * .36, .42, -.12), .20, 'cloth2', .08, (w := s.joint('Wing%d' % (q > 0), (q * .12, .22, -.02))), 4) or s.move(w, 4.6, .8, q, rz=[0, q * 16, 0, q * 9, 0]) for q in (-1, 1)]; P = [(math.sin(a) * (.17 - .012 * a), .16 + .125 * a, -.10 - math.cos(a) * (.06 + .01 * a)) for a in np.linspace(0, 6.6, 26)]; s.tube(P, [(0, .060), (.7, .034), (1, .012)], 'dr', n=8); board(s, [(-.05, .0), (0, -.03), (.05, 0), (0, .10)], .022, 'gold', np.array(P[-1]) + [0, .02, 0], bevel=.005)
        [tool((x, .95 - .03 * k, z), (x * 1.05, .24, z - .02), W[k]) for k, (x, z) in enumerate(((-.115, -.20), (-.035, -.27), (.050, -.27), (.125, -.20)))]; s.fx('smoke', (0, .46, .30), n=2, size=.05, rise=.25); s.tube([(-.15, .62, -.18), (-.04, .62, -.262), (.06, .62, -.262), (.16, .62, -.18)], .010, 'gold', n=5); cane(s, [(-.15, .62, -.18), (-.12, .625, -.08), (-.067, .62, -.030), (.03, .625, -.07), (.16, .62, -.18)], .010, 'gold', 11, 5)
    elif i == 2:
        s.paint('hide', 'velvet', C('#8a4a2a')); s.tube([(0, .09, .10), (0, .10, .0), (0, .13, -.05)], [.085, .10, .11], 'hide', n=12); ball(s, (0, .085, .17), (.10, .085, .11), 'hide', n=13, k=7); s.rings([s.ring((0, y, z), q, q * 1.12, 14) for y, z, q in ((.10, -.05, .105), (.26, -.06, .100), (.44, -.06, .125), (.47, -.06, .135), (.47, -.06, .120), (.30, -.06, .085))], 'hide', crease=60, cap1='ink'); block(s, (0, .022, .06), (.19, .044, .40), 'darkx', .012); block(s, (0, .045, -.10), (.18, .05, .13), 'darkx', .010); [s.tube([(-.05, .17 + .06 * k, .085 - .035 * k), (.05, .17 + .06 * k, .085 - .035 * k)], .008, 'trim', n=4) for k in range(4)]; hoop(s, (0, .455, -.06), .136, .152, .04, .010, 'gold', 18); [tool((x * 1.5, 1.02 - .04 * k, z * 1.3 - .06), (x, .34, z - .06), W[k]) for k, (x, z) in enumerate(((-.06, .03), (.05, .05), (.055, -.05), (-.045, -.055)))]; s.fx('sparkle', (0, .6, 0), n=2)
    elif i == 3:
        turned(s, [(.21, 0), (.22, .03), (.13, .05), (.05, .08), (.03, .14)], 'iron', n=18); s.tube([(0, .10, 0), (0, .96, 0)], .018, 'iron', n=7); turned(s, [(.05, .50), (.09, .53), (.095, .56), (.03, .58)], 'gold', n=14); ball(s, (0, .68, 0), (.085, .115, .085), 'pane', n=12, k=7); turned(s, [(.10, .78), (.09, .80), (.03, .86)], 'gold', n=14); s.ringtube((0, 1.00, 0), .045, .010, 'gold', n=14, k=5); lit(s, (0, .68, .05), 1.0, None, .42); s.fx('moths', (0, .8, 0), n=2, spread=.25); s.ringtube((0, .87, 0), .155, .010, 'gold', n=24, k=5, rot=(90, 0, 0)); [s.tube([(0, .865, 0), (math.sin(a) * .155, .87, math.cos(a) * .155)], .008, 'gold', n=4) for a in np.linspace(0, TAU, 5)[:-1]]
        for k, a in enumerate(np.linspace(0, TAU, 5)[:-1]):
            j = s.joint('Tool%d' % k, (math.sin(a) * .155, .87, math.cos(a) * .155)); s.move(j, 3.2 + .3 * k, None, k, rz=[0, 3, 0, -3]); tool((math.sin(a) * .170, .90, math.cos(a) * .170), (math.sin(a) * .175, .30, math.cos(a) * .175), W[k], j)
    else:
        fur(s, 'hog', '#7a4a30', freq=16.); s.paint('muzzle', 'velvet', C('#ffe0c0')); j = s.joint('Hog', (0, 0, 0)); breathe(s, j, 4.4, .03)
        with s.at((0, 0, 0), bone=j):
            ball(s, (0, .19, -.03), (.19, .19, .20), 'hog', n=16, k=9); r = np.random.default_rng(2); [s.spike((math.cos(a) * math.cos(b) * .17, .19 + math.sin(b) * .17, -.03 - abs(math.sin(a)) * math.cos(b) * .18), (math.cos(a) * math.cos(b) * .27, .19 + math.sin(b) * .27, -.03 - abs(math.sin(a)) * math.cos(b) * .28), .022, 'darkx', n=4, steps=1) for a in np.linspace(.1, math.pi - .1, 8) for b in (.1, .55, 1.0, 1.4)]
        head(s, (0, .14, .10), .105, 'muzzle', ears='round', iris='#2a1a10', turn=(34, 14), ear=.8); [ball(s, (q * .10, .03, .13), (.045, .030, .060), 'muzzle', n=8, k=5) for q in (-1, 1)]; [tool((x * 1.7, .98 - .05 * k, z * 1.3 - .06), (x, .33, z - .04), W[k], j) for k, (x, z) in enumerate(((-.10, .02), (-.035, -.06), (.04, -.06), (.10, .02)))]; s.fx('sparkle', (0, .7, 0), n=2)


@prop('Hall', n=4, solid=.5)
def RopeLine(s, i):
    """Two posts 1.7 apart along x and a velvet rope between them, for people to wait behind: 0 masks', 1 two flamingos who don't see why they should, 2 quills', in their inkpots, 3 a pair of seals."""
    PLAY.on(s); s.paint('beak', 'glaze', C('#2a2030')); sag = (.16, .20, .14, .22)[i]; top = (.80, .74, .78, .62)[i]
    for k, q in enumerate((-1, 1)):
        x = q * .85
        if i == 0:
            turned(s, [(.20, 0), (.21, .03), (.10, .06), (.045, .12), (.035, .40), (.05, .46), (.035, .52), (.035, .80), (.06, .84), (.05, .88)], 'gold', at=(x, 0, 0), n=16); j = s.joint('Mask%d' % k, (x, .90, 0)); s.move(j, 6.0, None, k, ry=[0, 26, 0, -26]); O = loop([(-.12, .14), (0, .17), (.12, .14), (.125, .02), (.08, -.09), (0, -.14), (-.08, -.09), (-.125, .02)], 2); layers(s, O, [(.03, -.015), (0, 0), (0, .02), (.03, .035)], 'china', (x, 1.02, 0), crown=.03, bone=j); [ball(s, (x + e * .045, 1.05, .052), (.022, .016, .010), 'ink', n=7, k=4, bone=j) for e in (-1, 1)]; s.tube(bend([(x - .05, .965 + (0 if k == 0 else -.025), .050), (x, .965 + (-.03 if k == 0 else .012), .058), (x + .05, .965 + (0 if k == 0 else -.025), .050)], 5), .009, 'red', n=5, bone=j, crease=80); [blade(s, (x + e * .09, 1.14, 0), (x + e * .20, 1.30, -.02), .07, ('accent', 'cloth2')[k], .06, j, 4) for e in (-1, 1)]
        elif i == 1:
            s.paint('fl', 'velvet', C('#ff7aa0')); turned(s, [(.17, 0), (.18, .02), (.06, .04), (.02, .05)], 'gold', at=(x, 0, 0), n=16); s.tube([(x, .04, 0), (x, .56, 0)], .016, 'fl', n=6); cane(s, [(x, .50, .0), (x + .02, .34, .13), (x, .46, .03), (x, .56, .02)], .013, 'fl', 7, 5); j = s.joint('Bird%d' % k, (x, .56, 0)); s.move(j, 4.6, None, k * 1.3, rz=[0, 3, 0, -3]); ball(s, (x, .66, -.02), (.10, .10, .15), 'fl', n=13, k=8, bone=j); [blade(s, (x + e * .07, .70, .02), (x + e * .05, .62, -.26), .11, 'petal', .04, j, 4) for e in (-1, 1)]; cane(s, [(x, .72, .08), (x, .92, .18), (x, 1.04, .06), (x, 1.16, .10), (x, 1.17, .16)], [(0, .045), (1, .034)], 'fl', 11, 8, bone=j); ball(s, (x, 1.17, .17), (.046, .042, .055), 'fl', n=10, k=6, bone=j); s.tube(bend([(x, 1.165, .21), (x, 1.15, .27), (x, 1.09, .285)], 4), [(0, .020), (1, .005)], 'beak', n=6, bone=j); [ball(s, (x + e * .038, 1.185, .185), .010, 'ink', n=6, k=4, bone=j) for e in (-1, 1)]
        elif i == 2:
            turned(s, [(.18, 0), (.20, .04), (.19, .14), (.09, .19), (.075, .23), (.10, .25), (.08, .25)], ('accent', 'cloth')[k], at=(x, 0, 0), n=16); turned(s, [(.082, .235), (.004, .24)], 'ink', at=(x, 0, 0), n=14, cap0=False); j = s.joint('Quill%d' % k, (x, .20, 0)); s.move(j, 4.8, None, k, rz=[0, 2, 0, -2]); s.tube([(x, .18, 0), (x, .70, 0), (x + q * .03, 1.18, 0)], [.014, .012, .005], 'gold', n=6, bone=j); [blade(s, (x + q * .002, .52, 0), (x + q * .05, 1.24, .02 * e), .17, ('trim', 'cloth2')[k], .05 * e, j, 6) for e in (-1, 1)]; ball(s, (x, .78, 0), .030, 'gold', n=9, k=5, bone=j)
        else:
            s.paint('seal', 'velvet', C('#5a6a9a')); s.paint('muzzle', 'velvet', C('#d8e0f8')); turned(s, [(.22, 0), (.23, .03), (.20, .16), (.23, .19), (.21, .20)], ('cloth', 'accent')[k], at=(x, 0, 0), n=18); hoop(s, (x, .10, 0), .212, .212, .05, .012, 'gold', 20); j = s.joint('Seal%d' % k, (x, .20, 0)); s.move(j, 3.6, None, k, rz=[0, 5, 0, -5]); cane(s, [(x, .24, -.10), (x, .38, .0), (x, .60, .02), (x, .74, .06)], [(0, .11), (.3, .13), (1, .075)], 'seal', 9, 11, bone=j); ball(s, (x, .78, .09), (.080, .072, .095), 'seal', n=12, k=7, bone=j); ball(s, (x, .765, .165), (.045, .034, .035), 'muzzle', n=9, k=5, bone=j); ball(s, (x, .785, .195), .014, 'ink', n=6, k=4, bone=j); [ball(s, (x + e * .042, .81, .150), .013, 'ink', n=6, k=4, bone=j) for e in (-1, 1)]; [blade(s, (x + e * .10, .40, .04), (x + e * .24, .26, .10), .11, 'seal', .04, j, 4) for e in (-1, 1)]; [blade(s, (x, .25, -.09), (x + e * .12, .23, -.34), .11, 'seal', .03, j, 4) for e in (-1, 1)]; b = s.joint('Ball%d' % k, (x, .873, .205), 'Seal%d' % k); s.move(b, 3.6, None, k, rx=[0, 360]); ball(s, (x, .873, .205), .085, ('cloth2', 'cloth')[k], n=13, k=8, bone=b); [ball(s, (x + math.cos(a) * .055, .873 + math.sin(a) * .055, .251), (.020, .020, .016), 'trim', n=6, k=4, bone=b) for a in np.linspace(0, TAU, 6)[:-1]]
        ball(s, (x - q * (.05 if i != 1 else .02), top, 0), .036, 'gold', n=9, k=6)
    P = [(-.80 + 1.60 * u, top - sag * math.sin(math.pi * u) ** .8, 0) for u in np.linspace(0, 1, 13)]; s.tube(P, .032, 'cloth', n=9); [turned(s, [(.036, -.03), (.042, 0), (.036, .03)], 'gold', at=P[k], rot=(0, 0, 90 - 20 * g), n=10) for k, g in ((1, 1), (-2, -1))]; tassel(s, P[6], .14, 'trim', 'Tass'); s.fx('sparkle', (0, top, 0), n=2, spread=.7)


@prop('Hall', n=3, solid=.4)
def OwlPost(s, i):
    """An owl at home, 1.6 up, a cup of nuts by her: 0 a tawny one, on a turned post, 1 a snowy one, on a hoop, 2 two little ones, sharing, on a branch in a pot."""
    (READ, SWAN, TREE)[i].on(s); s.paint('beak', 'glaze', C('#f0a030')); s.paint('pl0', 'velvet', C('#9a6a40')); s.paint('pl1', 'velvet', C('#f8f6ff')); s.paint('pl2', 'velvet', C('#b88a5a')); s.paint('pale0', 'velvet', C('#f0dcb8'))
    if i == 0:
        turned(s, [(.27, 0), (.28, .03), (.16, .07), (.06, .12), (.045, .50), (.075, .58), (.045, .66), (.036, 1.50), (.055, 1.56)], 'darky', n=16); cane(s, [(-.38, 1.64, 0), (-.18, 1.585, 0), (.18, 1.585, 0), (.38, 1.64, 0)], .026, 'gold', 9, 8); [ball(s, (q * .39, 1.65, 0), .040, 'gold', n=9, k=6) for q in (-1, 1)]; bird(s, (-.06, 1.608, 0), .165, 'pl0', belly='pale0', quill='darkx', name='Owl', iris='#ffb020', tail=.55); c = np.array([.17, 1.30, .02])
    elif i == 1:
        turned(s, [(.26, 0), (.27, .03), (.10, .06), (.05, .12), (.035, .30), (.035, 1.02)], 'silver', n=16); s.ringtube((0, 1.42, 0), .42, .026, 'silver', n=34, k=8); s.tube([(-.32, 1.150, 0), (.32, 1.150, 0)], .026, 'woodx', n=8); bird(s, (.0, 1.174, 0), .160, 'pl1', belly='white', quill='pl1', name='Owl', iris='#ffd040', tail=.5); board(s, crescent(.10), .025, 'gold', (0, 1.90, 0), bevel=.006); s.tube([(-.05, 1.84, 0), (-.05, 1.86, 0)], .02, 'gold', n=5); [(s.tube([(q * .30, 1.12, 0), (q * .30, 1.02 - .04 * g, 0)], .005, 'silver', n=4), board(s, star(.035, .015), .010, 'glow', (q * .30, .99 - .04 * g, 0), bevel=.002)) for g, q in enumerate((-1, 1))]; c = np.array([.19, .92, .02]); s.fx('feathers', (0, 1.4, 0), n=2, spread=.2, rise=.7)
    else:
        pot(s, 'belly', .24, .34, 'pot', handles='gold'); cane(s, [(0, .28, 0), (.05, .70, .02), (-.04, 1.10, 0), (.02, 1.46, 0)], [(0, .06), (1, .036)], 'woody', 10, 8); cane(s, [(-.44, 1.58, .02), (-.20, 1.47, 0), (.14, 1.46, 0), (.46, 1.54, .02)], [(0, .020), (.5, .034), (1, .016)], 'woody', 9, 8); [blade(s, (x, y, 0), (x + d * .10, y + .13, .04), .08, 'leaf', .05, n=4) for x, y, d in ((.44, 1.54, 1), (-.42, 1.575, -1), (.38, 1.525, -1), (.0, .92, 1), (.02, .72, -1))]; [bird(s, (x, 1.486, 0), .115 + .012 * k, 'pl2', belly='pale0', quill='woodx', name='Owl%d' % k, face=f, iris='#ffc030', tail=.5) for k, (x, f) in enumerate(((-.13, 16), (.13, -16)))]; c = np.array([.17, 1.20, .02]); s.fx('hearts', (0, 1.86, 0), n=1)
    turned(s, [(.02, 0), (.065, .025), (.078, .075), (.070, .078), (.055, .035)], 'copper', at=c, n=14); turned(s, [(.004, .054), (.068, .050)][::-1], 'soil', at=c, n=12, cap0=False); [ball(s, c + [math.cos(a) * .028, .062, math.sin(a) * .028], .022, 'woodx', n=6, k=4) for a in (0, 2.1, 4.2)]; s.tube([c + [-.02, .02, 0], (0 if i != 2 else -.01, c[1] + .02, 0)], .010, 'gold', n=5); s.fx('crumbs', c + [0, .08, 0], n=3)


@prop('Hall', n=3, solid=.9)
def UprightPiano(s, i):
    """A piano that needs nobody, 2 m wide, 1.5 deep over its stool side (+z), its keys going down by themselves: 0 for the commons' stage, white, a peacock's tail to it, 1 the inn's, with a bear's paws marks on the lid and a mug, 2 the music room's, all strings, open at the front."""
    (SWAN, INN, PLAY)[i].on(s); b = ('china', 'planky', 'dplanky')[i]; t = ('gold', 'woodx', 'woodx')[i]; w = .98; s.paint('ivory', 'plain', C('#fffaf0'), brush=.03); H = (1.36, 1.42, 1.62)[i]
    [block(s, (q * w, H / 2, -.08), (.09, H, .62), b if i else 'china', .02) for q in (-1, 1)]; block(s, (0, H + .03, -.06), (2.16, .07, .70), t if i else 'china', .02); block(s, (0, .06, -.08), (2.0, .12, .60), 'darkx', .015); block(s, (0, .46, -.02 if i != 2 else -.28), (1.90, .70, .08), b, .015); block(s, (0, .80, .20), (2.04, .09, .56), t if i else 'china', .02); block(s, (0, (H + .98) / 2, -.12), (1.90, H - .98, .06), b, .012) if i != 2 else None; block(s, (0, H / 2, -.36), (1.90, H - .1, .05), 'darkx', .008)
    [turned(s, [(.06, 0), (.065, .03), (.035, .07), (.030, .40), (.055, .60), (.060, .76)], 'gold' if i != 1 else 'darkt', at=(q * .90, 0, .40), n=12) for q in (-1, 1)]; [block(s, (q * .965, .915, .24), (.11, .14, .42), b if i else 'china', .02) for q in (-1, 1)]
    n = 22
    for k in range(n):
        x = -.88 + 1.76 * (k + .5) / n; j = None
        if k % 3 == 1:
            j = s.joint('Key%d' % k, (x, .87, .06)); s.move(j, 2.0 + .5 * (k % 4), .30, (k * 7 % n) * .17, rx=[0, 5, 0])
        block(s, (x, .866, .26), (1.76 / n - .005, .035, .34), 'ivory', .003, bone=j)
        if k % 7 not in (2, 6) and k < n - 1:
            block(s, (x + .88 / n, .892, .20), (.040, .040, .22), 'ink', .004)
    block(s, (0, .875, .075), (1.80, .06, .05), 'red' if i else 'cloth', .008); hc = H * .80 if i != 2 else 1.24; [(cane(s, [(q * .55, hc, -.10), (q * .55, hc + .02, .06), (q * .62, hc + .03, .13)] if i != 2 else [(q * .55, 1.05, .06), (q * .55, 1.18, .12), (q * .62, hc + .03, .13)], .014, 'gold', 6, 6), candle(s, (q * .62, hc + .035, .13), .11, .020)) for q in (-1, 1)]
    ym = 1.10 if i != 2 else 1.084; block(s, (0, ym, -.045), (.80, .035, .12), 'gold' if i != 1 else 'woodx', .008); block(s, (0, ym + .15, -.045), (.62, .30, .012), 'page', 0, (-10, 0, 0)); [block(s, (-.12 + .12 * k, .127, .06), (.055, .02, .20), 'gold', .006) for k in range(3)]
    if i == 0:
        c = np.array([0, H + .06, -.10]); [blade(s, c + [0, 0, -.01 * (k % 2)], c + [math.cos(a) * .95, math.sin(a) * .62, -.03 - .02 * (k % 2)], .17, 'accent' if k % 2 else 'cloth2', .02, n=5) for k, a in enumerate(np.linspace(.12, math.pi - .12, 13))]; [ball(s, c + [math.cos(a) * .80, math.sin(a) * .53, -.012], (.045, .050, .014), 'gold', n=8, k=5) for a in np.linspace(.12, math.pi - .12, 13)]; [curl(s, (q * .70, .46, .035), .15, .022, 'gold', way=q) for q in (-1, 1)]; s.fx('notes', c + [0, .4, .1], n=4, spread=.6); s.fx('sparkle', c + [0, .3, .05], n=4, spread=.7)
    elif i == 1:
        [s.stamp('paw', (x, H + .066, z), .15, '#4a2a14', (0, 1, 0), (0, 0, 1)) for x, z in ((-.50, -.02), (-.22, .10), (.10, -.06))]; c = np.array([.62, H + .065, .02]); turned(s, [(.055, 0), (.062, .02), (.060, .14), (.050, .14), (.048, .03)], 'copper', at=c, n=12); s.ringtube(c + [.070, .075, 0], .036, .009, 'copper', n=12, k=4); ball(s, c + [0, .14, 0], (.055, .024, .055), 'white', n=10, k=5); books(s, (-.74, H + .065, -.02), 3, seed=4); [(ball(s, (x, .50, .025), (.035, .035, .012), 'gold', n=8, k=4)) for x in (-.6, 0, .6)]; s.fx('notes', (0, H + .1, .1), n=4, spread=.6); s.fx('steam', c + [0, .17, 0], n=2, size=.07, rise=.25)
    else:
        block(s, (0, 1.02, -.10), (1.90, .10, .40), 'woodx', .015); [s.tube([(-.86 + 1.72 * k / 26, .20, -.30), (-.86 + 1.72 * (k / 26) ** .92, H - .05, -.30)], .004 + .003 * (1 - k / 26), 'gold' if k > 9 else 'copper', n=4) for k in range(27)]; cane(s, [(-.88, H - .06, -.27), (-.30, H - .12, -.25), (.30, 1.22, -.25), (.88, 1.12, -.27)], .035, 'gold', 14, 7)
        for k in range(13):
            x = -.80 + 1.60 * k / 12; j = s.joint('Hammer%d' % k, (x, 1.08, -.12)); s.move(j, 2.0 + .5 * (k % 4), .3, (k * 5 % 13) * .27, rx=[0, -20, 0]); s.tube([(x, 1.06, -.12), (x, 1.20, -.16)], .008, 'woodx', n=5, bone=j); ball(s, (x, 1.21, -.175), (.020, .022, .034), 'white', n=7, k=5, bone=j)
        board(s, mirror([(0, 0), (1.05, 0), (.95, .09), (.50, .12), (.34, .30), (0, .34)]), .08, 'woodx', (0, H + .06, -.10), bevel=.014); board(s, star(.09, .04), .03, 'gold', (0, H + .22, -.045), bevel=.006); s.fx('notes', (0, H + .3, .0), n=5, spread=.7)


@prop('Hall', n=3, solid=.6)
def ChimeFrame(s, i):
    """What eight star chimes hang from (the bars are the game's: x -.98 to .98, y 1.0; +z the front): 0 a stag's antlers, 1 a harp's neck and a swan, 2 a bough, with the birds who're waiting for you to stop. 2.6 wide, the beam at 1.72."""
    (EVEN, SWAN, TREE)[i].on(s); s.paint('beak', 'glaze', C('#f0a030')); beam = [(-1.10, 1.70, 0), (-.40, 1.80, 0), (.40, 1.80, 0), (1.10, 1.70, 0)]; ys = lambda x: float(np.interp(x, [p[0] for p in beam], [p[1] for p in beam]))
    [s.tube([(x, 1.28, 0), (x, ys(x) - .01, 0)], .005, 'gold', n=4) for x in np.linspace(-.98, .98, 8)]
    if i == 0:
        s.paint('stag', 'velvet', C('#a86a3a')); s.paint('ant', 'glaze', C('#f0dcb0')); s.paint('muzzle', 'velvet', C('#fff0d8'))
        for q in (-1, 1):
            cane(s, [(q * 1.34, 0, .16), (q * 1.30, .8, .04), (q * 1.22, 1.45, 0), (q * 1.08, 1.72, 0)], [(0, .065), (1, .048)], 'darky', 11, 9); cane(s, [(q * 1.32, 0, -.32), (q * 1.30, .5, -.10), (q * 1.28, .85, .02)], [(0, .05), (1, .035)], 'darky', 8, 8); [ball(s, (q * 1.34, .03, z), (.07, .035, .08), 'gold', n=9, k=5) for z in (.16, -.32)]
        cane(s, beam, .045, 'woodx', 16, 9); c = np.array([0, 1.84, .03]); head(s, c, .15, 'stag', ears='long', iris='#4a2a10', turn=(30, 14), snout_=1.15, ear=.45)
        for q in (-1, 1):
            cane(s, [c + [q * .06, .20, .0], c + [q * .24, .34, -.03], c + [q * .46, .40, -.02], c + [q * .60, .58, .0]], [(0, .030), (1, .010)], 'ant', 11, 7, bone='Head'); [cane(s, [c + np.array([q * x, y, -.02]), c + np.array([q * (x + .04), y + .13, .01]), c + np.array([q * (x + .02), y + .23, .03])], [(0, .020), (1, .005)], 'ant', 5, 6, bone='Head') for x, y in ((.20, .31), (.36, .38), (.48, .43))]; k = s.joint('Bell%d' % (q > 0), c + [q * .50, .455, 0], 'Head'); s.move(k, 2.6, None, q, rz=[0, 12, 0, -12]); turned(s, [(.028, -.075), (.024, -.05), (.014, -.03), (.006, -.012)], 'gold', at=c + [q * .505, .47, 0], n=9, bone=k)
        s.fx('stars', c + [0, .5, 0], n=3, spread=.4)
    elif i == 1:
        for q in (-1, 1):
            turned(s, [(.13, 0), (.14, .03), (.07, .07), (.045, .14), (.04, 1.50), (.06, 1.56), (.05, 1.64)], 'gold', at=(q * 1.22, 0, 0), n=14); s.tube([(q * 1.22, .04, -.30), (q * 1.22, .04, .30)], .035, 'gold', n=8); [curl(s, (q * 1.22, .16, z * .16), .10, .022, 'gold', rot=(0, 90, 0), way=z) for z in (-1, 1)]
        cane(s, [(-1.22, 1.62, 0)] + beam + [(1.22, 1.62, 0)], .042, 'gold', 18, 9); s.paint('sw', 'velvet', C('#fdfaff')); c = np.array([.0, 1.815, 0]); j = s.joint('Swan', c); s.move(j, 5.4, None, rz=[0, 2, 0, -2])
        with s.at((0, 0, 0), bone=j):
            ball(s, c + [0, .12, 0], (.27, .14, .16), 'sw', n=15, k=9); [blade(s, c + [.02, .18, z * .10], c + [.40 - .05 * m, .30 + .07 * m, z * (.16 + .02 * m)], .15, 'white', .05, n=5) for z in (-1, 1) for m in range(3)]; cane(s, [c + [-.20, .14, 0], c + [-.36, .30, 0], c + [-.22, .50, 0], c + [-.34, .64, 0], c + [-.44, .58, 0]], [(0, .070), (.4, .044), (1, .040)], 'sw', 11, 9); ball(s, c + [-.45, .58, 0], (.062, .050, .046), 'sw', n=11, k=7); s.tube([c + [-.49, .565, 0], c + [-.56, .53, 0]], [.022, .008], 'beak', n=6); [ball(s, c + [-.475, .598, z], .009, 'ink', n=6, k=4) for z in (-.038, .038)]; turned(s, [(.045, 0), (.050, .01), (.045, .035)], 'gold', at=c + [-.44, .622, 0], n=10)
        s.fx('sparkle', (0, 1.9, .1), n=5, spread=.8); s.fx('feathers', (0, 2.0, 0), n=2)
    else:
        for q in (-1, 1):
            cane(s, [(q * 1.30, 0, .10), (q * 1.20, .6, -.02), (q * 1.32, 1.2, .02), (q * 1.12, 1.70, 0)], [(0, .095), (1, .055)], 'woody', 12, 9); [cane(s, [(q * 1.30, .22, .06), (q * (1.36 + .06 * k), .10, .10 - .30 * k), (q * (1.42 + .10 * k), .015, .20 - .55 * k)], [(0, .055), (1, .012)], 'woody', 6, 7) for k in range(2)]; [blade(s, (q * 1.25, y, 0), (q * (1.25 + .14 * d), y + .12, .06 * d), .09, 'leaf', .05, n=4) for y, d in ((.9, 1), (1.3, -1), (1.55, 1))]
        cane(s, [(-1.28, 1.60, 0)] + beam + [(1.36, 1.84, 0)], [(0, .045), (.6, .052), (1, .018)], 'woodx', 18, 9)
        for k, (x, m) in enumerate(((-.62, 'b1'), (-.28, 'b3'), (.10, 'b0'), (.52, 'b2'))):
            bird(s, (x, ys(x) + .046, 0), .070 + .008 * (k % 2), m, belly='trim', name='Tit%d' % k, face=(12, -8, 160, 6)[k], quill=('b2', 'b0', 'b4', 'b1')[k], crest='accent' if k == 2 else None)
        [blade(s, (x, ys(x) + .03, 0), (x + d * .10, ys(x) + .16, .05 * d), .08, 'leaf', .05, n=4) for x, d in ((-.95, -1), (-.85, 1), (.80, 1), (.95, -1), (1.05, 1))]; s.fx('leaves', (0, 1.8, 0), n=2, spread=.8, rise=1.3); s.fx('notes', (.1, 2.1, 0), n=1)


# ------------------------------------------------------------------ outside the gates
@prop('Hall', n=6, solid=.8)
def GlowCask(s, i):
    """A cask that something's got into, 1.1 high: 0 stars, going out by the lid, 1 a plant that likes it, 2 a pair of eyes, 3 fizz, 4 honey, and who's after it, 5 a lamp that was put in there to be safe."""
    EVEN.on(s); s.paint('stave', 'oak', C(('#b0703c', '#8a5a3a', '#7a4a4a', '#a8683a', '#c08040', '#6a4a3a')[i]), grain='y', planks=5); g = s.paint('goo', 'glow', C(('#ffe070', '#a0ff90', '#ffb0f0', '#8fe8ff', '#ffc040', '#ffd890')[i]), hot=C('#ffffff')); r = .42; lean = i == 5
    with s.at((0, .40 if lean else 0, 0), (0, 0, 84) if lean else (0, 0, 0)), s.at((0, -.52 if lean else 0, 0)):
        turned(s, [(.33, 0), (.39, .22), (r, .50), (.39, .78), (.335, 1.0), (.30, 1.0), (.33, .86)], 'stave', n=18, cap1=False); [hoop(s, (0, y, 0), q, q, .065, .014, 'iron', 22) for y, q in ((.12, .366), (.36, .412), (.66, .410), (.90, .366))]; turned(s, [(.004, .905), (.335, .90)][::-1], 'goo', n=16, cap0=False)
        if i != 5:
            [s.tube([(math.sin(a) * .28, .92, math.cos(a) * .28), (math.sin(a) * .335, 1.012, math.cos(a) * .335), (math.sin(a) * .375, 1.0 - l * .3, math.cos(a) * .375), (math.sin(a) * (.405 if l < .4 else .425), 1.0 - l, math.cos(a) * (.405 if l < .4 else .425))], [.045, .060, .046, .055], 'goo', n=7) for a, l in ((.4 + i, .34), (1.7 + i, .20), (3.3 + i, .42), (4.6 + i, .26))]
    if i == 0:
        with s.at((.10, 1.03, -.02), (0, 0, -14)):
            turned(s, [(.36, 0), (.37, .02), (.36, .05), (.02, .055)], 'stave', n=18); [block(s, (0, .06, z), (.60, .03, .07), 'darkx', .006) for z in (-.14, .14)]
        [(board(s, star(q, q * .44), .03, 'goo', (x, y, z), (0, a, 10 * a % 40), .006)) for x, y, z, q, a in ((-.30, 1.03, .16, .075, 20), (-.22, .98, -.24, .06, 80), (.0, 1.0, .33, .055, 0))]; s.fx('stars', (-.2, 1.1, .05), n=5, spread=.25, rise=.8)
    elif i == 1:
        for k in range(7):
            a = TAU * k / 7; j = s.joint('Frond%d' % k, (0, .9, 0)); s.move(j, 3.6 + .3 * (k % 3), None, k * .5, rz=[0, 4, 0, -4]); d = np.array([math.cos(a), 0, math.sin(a)]); cane(s, [d * .08 + [0, .88, 0], d * .30 + [0, 1.40, 0], d * .62 + [0, 1.36 - .10 * (k % 2), 0]], [(0, .026), (1, .010)], 'stem', 8, 6, bone=j); blade(s, d * .28 + [0, 1.36, 0], d * .74 + [0, 1.18 - .10 * (k % 2), 0], .22, 'leaf', .10, j, 5)
        f = s.joint('Bloom', (0, .9, 0)); s.move(f, 5.0, None, rz=[0, 3, 0, -3], big=[1, 1.05, 1]); s.tube([(0, .88, 0), (0, 1.52, 0)], .028, 'stem', n=7, bone=f); flower(s, (0, 1.54, 0), .26, 9, 'petal', 'goo', face=(0, 1, .5), bone=f, cup=.45, layers_=2); s.fx('bees', (0, 1.6, .1), n=2, spread=.4); lit(s, (0, 1.6, .1), .8, None, .3)
    elif i == 2:
        s.paint('blob', 'velvet', C('#8a5ac8')); j = s.joint('Thing', (0, .88, 0)); s.move(j, 7.0, None, y=[0, .05, .05, -.10, -.10, 0], rz=[0, 3, -3, 0]); ball(s, (0, .98, 0), (.27, .19, .26), 'blob', n=16, k=9, bone=j)
        with s.at((0, 0, 0), bone=j):
            eyes(s, (0, 1.06, .20), .22, .062, '#ffe040', 'blob', parent='Thing', name='TLid', look='TLook', every=3.2)
        [cane(s, [(q * .20, .94, .14), (q * .30, 1.06, .22), (q * .335, 1.03, .28), (q * .35, .92, .29)], [(0, .04), (1, .030)], 'blob', 7, 7) for q in (-1, 1)]; [s.tube([(q * .35 + d * .03, .94, .29), (q * .36 + d * .045, .85, .31)], [.018, .012], 'blob', n=5) for q in (-1, 1) for d in (-1, 0, 1)]; s.fx('what', (0, 1.45, .1), n=1)
    elif i == 3:
        s.paint('foam', 'plain', C('#fffdf4'), brush=.05); r_ = np.random.default_rng(3); [ball(s, (math.cos(a) * q, 1.0 + .05 * (q < .15), math.sin(a) * q), (.13, .10, .13), 'foam', n=9, k=6) for a, q in [(TAU * k / 8, .25) for k in range(8)] + [(0, .0), (2, .10), (4, .11)]]; [s.tube([(math.sin(a) * .33, 1.02, math.cos(a) * .33), (math.sin(a) * .395, .93, math.cos(a) * .395), (math.sin(a) * .425, .60, math.cos(a) * .425)], [.07, .06, .04], 'foam', n=7) for a in (.9, 4.0)]; c = np.array([.0, .30, .415]); s.tube([c - [0, 0, .04], c + [0, 0, .16], c + [0, -.05, .175]], [.026, .026, .022], 'gold', n=8); t = s.joint('Tap', c + [0, 0, .09]); s.move(t, 4.0, .7, ry=[0, 40, 0]); s.tube([c + [0, .01, .09], c + [0, .08, .09]], .014, 'gold', n=6, bone=t); s.tube([c + [-.05, .085, .09], c + [.05, .085, .09]], .016, 'red', n=6, bone=t); s.fx('drips', c + [0, -.07, .175], n=2, rise=.2, size=.035); s.fx('bubbles', (0, 1.12, 0), n=6, spread=.25, rise=.7)
    elif i == 4:
        s.paint('muzzle', 'velvet', C('#ffe8c8')); fur(s, 'cub', '#8a5230', freq=12.); [ball(s, (q * .13, 1.0, .33), (.075, .055, .07), 'cub', n=10, k=6) for q in (-1, 1)]; [s.tube([(q * .13, .99, .34), (q * .15, .80, .435), (q * .10, .62, .46)], [.055, .070, .085], 'cub', n=8) for q in (-1, 1)]; j = s.joint('Cub', (0, .1, .5)); s.move(j, 2.6, None, rz=[0, 2, 0, -2]); ball(s, (0, .52, .52), (.17, .21, .15), 'cub', n=14, k=9, bone=j); [ball(s, (q * .11, .30, .52), (.075, .13, .085), 'cub', n=10, k=7, bone=j) for q in (-1, 1)]; [ball(s, (q * .12, .045, .55), (.075, .045, .10), 'cub', n=10, k=5) for q in (-1, 1)]; [s.tube([(q * .11, .26, .53), (q * .12, .06, .54)], .055, 'cub', n=8) for q in (-1, 1)]; ball(s, (0, .47, .675), .045, 'muzzle', n=8, k=5, bone=j); block(s, (0, .0125, .55), (.40, .025, .30), 'woodx', .005); head(s, (0, .74, .50), .16, 'cub', ears='round', iris='#3a2212', name='CHead', parent='Cub', face=180 - 40, turn=(50, 24)); s.fx('bees', (0, 1.2, .2), n=4, spread=.5)
    else:
        c = np.array([-.60, .40, 0]); s.fx('fireflies', c + [-.1, .05, 0], n=6, spread=.4); lit(s, c + [-.05, .02, .02], 1.6, None, .45); [block(s, (.02 + d * .30, .06, 0), (.12, .12, .62), 'woodx', .015) for d in (-1, 1)]; pot(s, 'belly', .12, .17, 'pot', (-.62, 0, .36), 12); [blade(s, (-.62, .135, .36), (-.62 + math.cos(a) * .12, .30, .36 + math.sin(a) * .12), .07, 'leaf', .06, n=4) for a in np.linspace(0, TAU, 7)[:-1]]


@prop('Hall', n=6, ground=None, fix='wall')
def NetLine(s, i):
    """A net swagged between two pegs 2.2 m apart (at y 0, its wall at z 0), and what it's caught: 0 floats, 1 fish, who're waiting to be asked, 2 lamps, 3 shells and a boot, 4 an octopus, resting, 5 starfish and a bell."""
    SEA.on(s); s.paint('net', 'rope', C(('#d8c090', '#8ac0b8', '#e0d0a0', '#c0a878', '#a8b8d8', '#d8b890')[i])); P = lambda u, v: np.array([(u - .5) * 2.2, -.50 * math.sin(u * math.pi) - v * (.50 + .28 * math.sin(u * math.pi)), .05 + .07 * math.sin(v * 3)]); j = s.joint('Net', (0, 0, .03)); s.move(j, 6.0, None, i, rx=[0, 1.2, 0, 0])
    [(turned(s, [(.05, 0), (.055, .02), (.03, .03), (.028, .12), (.045, .13), (.045, .15)], 'gold', at=(q * 1.1, 0, 0), rot=(90, 0, 0), n=12)) for q in (-1, 1)]
    for v in (0, .34, .67, 1):
        s.tube([P(u, v) for u in np.linspace(0, 1, 11)], .017 if v in (0, 1) else .008, 'net', n=5 if v in (0, 1) else 4)
    for d in (-1, 1):
        [s.tube([P(np.clip(u0 + d * .10 * k, 0, 1), k / 3) for k in range(4)], .008, 'net', n=4) for u0 in np.linspace(0 if d > 0 else .10, .90 if d > 0 else 1, 10)]
    if i == 0:
        [(ball(s, P(u, 0) + [0, -.075, .02], .085, ('accent', 'cloth2', 'cloth', 'trim')[k % 4], n=12, k=8), hoop(s, P(u, 0) + [0, -.075, .02], .087, .087, .022, .004, 'gold', 14)) for k, u in enumerate(np.linspace(.12, .88, 7))]
    elif i == 1:
        [(fish_(s, P(u, v) + [0, 0, L * .13], L, m, 'trim', (b := s.joint('Fish%d' % k, P(u, v))), 90 * a), s.move(b, 2.4 + .3 * k, None, k, rz=[0, 8, 0, -8])) for k, (u, v, L, m, a) in enumerate(((.24, .45, .30, 'cloth2', 1), (.50, .62, .38, 'accent', -1), (.74, .40, .28, 'cloth', 1)))]; s.fx('drips', P(.5, 1), n=2, rise=.4)
    elif i == 2:
        for k, u in enumerate((.18, .40, .62, .84)):
            p = P(u, 1); l = s.joint('Lamp%d' % k, p); s.move(l, 3.6 + .3 * k, None, k, rz=[0, 7, 0, -7]); s.tube([p, p - [0, .07, 0]], .006, 'gold', n=4, bone=l); turned(s, [(.02, -.06), (.055, -.08), (.05, -.095)], 'gold', at=p, n=10, bone=l); ball(s, p - [0, .145, 0], (.060, .070, .060), 'pane', n=10, k=6, bone=l); lit(s, p - [0, .145, -.05], .55, l, .4)
    elif i == 3:
        [scallop(s, .15, ('cloth2', 'trim', 'accent')[k % 3], 6, 140, .25, .05, .02, rot=(10, 0, 30 * (k - 1)), at=tuple(P(u, v) + [0, -.05, .012])) for k, (u, v) in enumerate(((.26, .5), (.50, .3), (.80, .55)))]; p = P(.62, .8) + [0, .0, .07]; s.paint('hide', 'velvet', C('#5a4a3a')); s.tube([p + [-.01, .14, 0], p + [0, .0, 0], p + [.02, -.06, 0]], [.075, .062, .066], 'hide', n=10); ball(s, p + [.085, -.085, 0], (.11, .055, .060), 'hide', n=11, k=6); block(s, p + [.055, -.142, 0], (.26, .024, .11), 'darkx', .008); s.fx('what', p + [0, .28, .02], n=1)
    elif i == 4:
        s.paint('oc', 'velvet', C('#ff8a6a')); p = P(.5, .35) + [0, 0, .10]; b = s.joint('Octo', p); breathe(s, b, 4.2, .06); ball(s, p + [0, .10, 0], (.16, .17, .13), 'oc', n=14, k=9, bone=b); [cane(s, [p + [math.sin(a) * .08, 0, 0], p + [math.sin(a) * .24, -.12 + .05 * math.cos(a * 3), .04], p + [math.sin(a) * .40, -.10 - .16 * math.cos(a), -.03], p + [math.sin(a) * .50, -.24 - .10 * math.cos(a * 2), .0]], [(0, .052), (1, .014)], 'oc', 9, 7) for a in np.linspace(-1.5, 1.5, 7)]
        with s.at((0, 0, 0), bone=b):
            eyes(s, p + [0, .09, .115], .13, .034, '#ffe060', 'oc', parent='Octo', name='OLid', sleepy=.5)
        s.fx('zzz', p + [.14, .30, .05], n=2)
    else:
        [layers(s, star(.12, .055, 5, 90 + 20 * k), [(.02, 0), (0, .012), (.012, .035)], m, tuple(P(u, v) + [0, -.02, .002]), crown=.02) for k, (u, v, m) in enumerate(((.20, .45, 'cloth2'), (.40, .75, 'accent'), (.66, .35, 'trim'), (.84, .6, 'cloth2')))]; p = P(.5, 1); b = s.joint('Bell', p); s.move(b, 2.8, None, rz=[0, 11, 0, -11]); s.tube([p, p - [0, .05, 0]], .010, 'gold', n=5, bone=b); turned(s, [(.115, -.24), (.110, -.22), (.075, -.17), (.060, -.10), (.02, -.05)], 'gold', at=p, n=14, bone=b); ball(s, p - [0, .245, 0], .026, 'iron', n=8, k=5, bone=b); s.tube([p - [0, .06, 0], p - [0, .24, 0]], .006, 'iron', n=4, bone=b); s.fx('notes', p - [0, .15, -.05], n=1)


@prop('Hall', n=6, solid=.8)
def OldStump(s, i):
    """What's left of a big tree, and who has it now, about 1.8 across: 0 a badger, his lamp lit behind a round door, 1 toadstools, 2 an axe that's given up, 3 a table laid for tea, 4 a spring, 5 a face, that watches."""
    FERN.on(s); s.paint('bark', 'oak', C('#6a4830'), grain='y'); s.paint('rings', 'oak', C('#e0b078'), grain='x'); s.paint('moss', 'velvet', C('#7ab84a')); s.paint('hol', 'plain', C('#2a1c18'), brush=.1); r = np.random.default_rng(i + 3); n = 16; w = 1 + r.uniform(-.08, .08, n); H = (.95, .60, .55, .62, .70, 1.05)[i]; ring = lambda q, y, jag=0: [(math.cos(TAU * k / n) * q * w[k], y + jag * (.5 + .5 * math.sin(k * 2.4 + i)), math.sin(TAU * k / n) * q * w[k]) for k in range(n)]; jag = (.34, 0, 0, 0, 0, .40)[i]
    s.rings([ring(.74, 0), ring(.60, .12), ring(.52, .34), ring(.50, H, jag)] + ([ring(.40, H - .04, jag), ring(.36, H - .30)] if i in (0, 4, 5) else []), 'bark', cap1='hol' if i in (0, 5) else 'rings' if i != 4 else 'hol', crease=38)
    [cane(s, [round_(.46, a, .30), round_(.72, a + 5, .15), round_(.98 + .12 * (k % 2), a - 4, .015)], [(0, .15), (1, .025)], 'bark', 6, 7) for k, a in enumerate(np.linspace(10, 370, 7)[:-1])]; [ball(s, round_(.56, a, y), (.13, .07, .13), 'moss', n=9, k=5) for a, y in ((100, .30), (220, .18), (300, .36))]
    if i == 0:
        c = np.array([0, .36, .515]); board(s, oval(.24, .27, 20), .05, 'woody', c, bevel=.012); s.ringtube(c + [0, 0, .01], .255, .035, 'woodx', n=22, k=6); board(s, oval(.085, .085, 14), .02, 'pane', c + [0, .08, .03], bevel=0); s.ringtube(c + [0, .08, .035], .088, .014, 'gold', n=16, k=5); ball(s, c + [.14, -.04, .036], .024, 'gold', n=8, k=5); lit(s, c + [0, .08, .10], .8, None, .4); block(s, (0, .03, .78), (.50, .06, .26), 'stone', .015); s.tube([(-.20, H - .34, -.10), (-.22, H + .10, -.12), (-.24, H + .42, -.14)], .06, 'iron', n=9); turned(s, [(.10, 0), (.04, .07)], 'iron', at=(-.24, H + .44, -.14), n=10); [s.tube([(-.24 + d * .05, H + .40, -.14), (-.24 + d * .05, H + .46, -.14)], .008, 'iron', n=4) for d in (-1, 1)]; s.fx('smoke', (-.24, H + .54, -.14), n=3, size=.10, rise=.5)
        s.paint('muzzle', 'velvet', C('#ffffff')); fur(s, 'bad', '#4a4650', freq=12.); head(s, (.02, H - .02, .06), .20, 'bad', ears='round', iris='#2a1a10', turn=(46, 18), snout_=1.2, ear=.7); [s.tube([(.02 + q * .07, H + .30, .16), (.02 + q * .06, H + .21, .245)], [.03, .036], 'muzzle', n=6, bone='Head') for q in (-1, 1)]; ball(s, (.02, H - .10, .02), (.26, .20, .24), 'bad', n=13, k=7)
    elif i == 1:
        s.paint('cap', 'velvet', C('#e8483a')); s.paint('capb', 'velvet', C('#ffb04a'))
        for k, (x, z, h, q, m) in enumerate(((0, 0, .62, .30, 'cap'), (-.26, .16, .34, .18, 'capb'), (.28, .12, .42, .20, 'cap'), (.12, -.26, .30, .16, 'capb'), (-.16, -.24, .46, .19, 'cap'))):
            j = s.joint('Cap%d' % k, (x, H, z)); s.move(j, 4.2 + .3 * k, None, k, rz=[0, 2.5, 0, -2.5]); cane(s, [(x, H - .02, z), (x + .02, H + h * .5, z), (x, H + h, z)], [(0, q * .34), (1, q * .24)], 'trim', 6, 9, bone=j); s.rings([s.ring((x, H + h + v * q, z), u * q, u * q, 16) for u, v in ((.20, -.10), (.98, -.10), (1.0, .02), (.80, .34), (.42, .56), (.04, .64))], m, crease=60, bone=j); [ball(s, (x + math.cos(a) * u * q, H + h + v * q, z + math.sin(a) * u * q), (q * .13, q * .06, q * .13), 'white', n=7, k=4, bone=j) for a, u, v in ((.4, .82, .32), (1.8, .60, .47), (3.2, .84, .30), (4.6, .58, .48), (5.6, .86, .28))]
        s.fx('sparkle', (0, H + .6, 0), n=4, spread=.4); s.fx('fireflies', (0, H + .5, 0), n=4, spread=.5)
    elif i == 2:
        c = np.array([.06, H, .02])
        with s.at(c, (0, 24, 24)):
            s.tube([(0, .14, 0), (.02, .52, 0), (-.02, .92, 0)], [.030, .026, .032], 'woody', n=8); s.slab([(-.07, -.02), (.05, -.05), (.06, .24), (-.05, .22), (-.24, .30), (-.27, .12), (-.22, -.08)], .055, 'steel', c=(0, .05, 0), bulge=.01); [ball(s, (.02 + q * .0, .10, .030), .010, 'gold', n=6, k=4) for q in (1,)]
        s.paint('sawn', 'oak', C('#f0c890'), grain='x')
        for k, (x, z, a) in enumerate(((.86, .30, 20), (.90, .02, -14), (.80, -.26, 50))):
            with s.at((x, .11, z), (0, a, 90)):
                s.tube([(0, -.24, 0), (0, .24, 0)], .105, 'bark', n=9); [s.tube([(0, y, 0), (0, y + .012 * np.sign(y), 0)], .094, 'sawn', n=9) for y in (-.24, .24)]
        blade(s, tuple(c + [-.10, .10, .22]), tuple(c + [-.22, .42, .28]), .09, 'leaf', .05, n=4); [blade(s, (.20 * math.cos(a), H - .01, .20 * math.sin(a) + .1), (.32 * math.cos(a), H + .18, .32 * math.sin(a) + .1), .08, 'leaf', .05, n=4) for a in (2.0, 2.7, 3.4)]; s.fx('leaves', c + [0, .6, 0], n=2, spread=.4, rise=.7); s.tube([tuple(c + [-.10, -.01, .22]), tuple(c + [-.10, .11, .22])], .010, 'stem', n=4)
    elif i == 3:
        turned(s, [(.40, H), (.42, H + .008), (.36, H + .012)], 'white', n=24); j = s.joint('Pot', (0, H + .01, -.06)); s.move(j, 5.0, 1.1, rz=[0, 0, -12, -12, 0])
        with s.at((0, H + .010, -.06), bone=j):
            turned(s, [(.08, 0), (.145, .05), (.155, .13), (.11, .20), (.085, .215)], 'cloth2', n=16); turned(s, [(.090, .212), (.05, .24), (.018, .25), (.028, .275), (.006, .29)], 'gold', n=12); cane(s, [(.13, .09, 0), (.21, .12, 0), (.25, .21, 0)], [(0, .032), (1, .015)], 'cloth2', 7, 7); cane(s, [(-.12, .17, 0), (-.23, .19, 0), (-.23, .09, 0), (-.13, .06, 0)], .013, 'gold', 9, 6)
        [(turned(s, [(.065, 0), (.080, .010), (.070, .014)], 'white', at=(x, H + .010, z), n=14), turned(s, [(.028, .012), (.050, .03), (.056, .075), (.048, .075), (.040, .03)], ('cloth', 'accent', 'trim')[k], at=(x, H + .010, z), n=12), s.fx('steam', (x, H + .11, z), n=2, size=.05, rise=.2)) for k, (x, z) in enumerate(((.26, .14), (-.24, .18), (.04, .30)))]; turned(s, [(.09, 0), (.095, .008), (.03, .012)], 'gold', at=(-.27, H + .010, -.12), n=14); ball(s, (-.27, H + .055, -.12), (.070, .048, .070), 'clay', n=10, k=6); ball(s, (-.27, H + .095, -.12), (.058, .022, .058), 'cloth2', n=10, k=5); ball(s, (-.27, H + .122, -.12), .016, 'red', n=6, k=4)
        s.paint('mouse', 'velvet', C('#b0a0a8')); s.paint('muzzle', 'velvet', C('#ffe0e0')); p = np.array([-.10, H + .010, .36]); m = s.joint('Mouse', p); s.move(m, 3.2, .9, tall=[1, 1.08, .96, 1]); ball(s, p + [0, .065, 0], (.055, .070, .058), 'mouse', n=10, k=7, bone=m); cane(s, [p + [.02, .035, .02], p + [.10, .010, .09], p + [.17, .006, .04]], [(0, .010), (1, .004)], 'muzzle', 5, 5); head(s, p + [0, .110, .0], .055, 'mouse', ears='round', iris='#2a1a1a', name='MHead', parent='Mouse', ear=1.5, face=-150, turn=(46, 18))
    elif i == 4:
        s.paint('wtr', 'gem', C('#5ad0f0'), glow=.6); turned(s, [(.004, H - .07), (.405, H - .08)][::-1], 'wtr', n=18, cap0=False); s.fx('ring', (0, H - .06, 0), n=2, size=.55); s.fx('bubbles', (0, H - .05, 0), n=4, spread=.2, rise=.5); a = 1.35; d = np.array([math.cos(a), 0, math.sin(a)]); cane(s, [d * .34 + [0, H - .09, 0], d * .52 + [0, H + .005, 0], d * .62 + [0, H - .16, 0], d * .72 + [0, .14, 0], d * .90 + [0, .03, 0]], [(0, .07), (.5, .060), (1, .09)], 'wtr', 12, 8); s.ringtube(tuple(d * .98 + [0, .012, 0]), .20, .035, 'wtr', n=18, k=5, rot=(90, 0, 0)); turned(s, [(.004, .018), (.20, .014)][::-1], 'wtr', at=tuple(d * .98), n=16, cap0=False); s.fx('splash', d * .92 + [0, .10, 0], size=.22); s.paint('frog', 'velvet', C('#7ad04a')); s.paint('muzzle', 'velvet', C('#e0f0a0')); p = np.array([-.455, H - .014, -.11]); f = s.joint('Frog', p); hop(s, f, 7.0, .08)
        with s.at(p, (0, 60, 0), bone=f):
            ball(s, (0, .055, 0), (.075, .055, .085), 'frog', n=11, k=7); [ball(s, (q * .036, .105, .040), .026, 'frog', n=8, k=5) for q in (-1, 1)]; [ball(s, (q * .036, .110, .058), .014, 'eyew', n=6, k=4) for q in (-1, 1)]; [ball(s, (q * .037, .110, .069), .007, 'ink', n=5, k=3) for q in (-1, 1)]; [ball(s, (q * .070, .025, -.02), (.028, .025, .050), 'frog', n=8, k=5) for q in (-1, 1)]; [s.tube([(q * .045, .05, .06), (q * .06, .008, .09)], [.018, .014], 'frog', n=5) for q in (-1, 1)]
    else:
        f = np.array([0, .52, .46]); [ball(s, f + [q * .17, .14, .0], (.11, .10, .07), 'bark', n=11, k=6) for q in (-1, 1)]; s.paint('lidb', 'oak', C('#7a5638'), grain='x'); eyes(s, f + [0, .13, .055], .34, .070, '#8ad040', 'lidb', name='TLid', look='TLook', every=6.0, sleepy=.25); cane(s, [f + [0, .10, .02], f + [.01, -.02, .12], f + [-.02, -.12, .06]], [(0, .05), (.6, .075), (1, .05)], 'bark', 7, 8); s.tube(bend([f + [-.20, -.22, .02], f + [0, -.27, .075], f + [.20, -.22, .02]], 7), .024, 'hol', n=6, crease=80); [cane(s, [f + [q * .08, .28, .02], f + [q * .18, .315, .045], f + [q * .28, .27, .0]], .030, 'moss', 6, 6) for q in (-1, 1)]; [blade(s, (math.cos(a) * .26, H - .31, math.sin(a) * .26), (math.cos(a) * .46, H + .50, math.sin(a) * .46), .18, 'leaf', .06, (l := s.joint('Hair%d' % k, (math.cos(a) * .26, H - .31, math.sin(a) * .26))), 5) or s.move(l, 4.0 + .2 * k, None, k, rz=[0, 3, 0, -3]) for k, a in enumerate(np.linspace(.4, .4 + TAU, 9)[:-1])]; s.fx('leaves', (0, H + .5, 0), n=3, spread=.4, rise=.9)


@prop('Hall', n=4)
def DriftLog(s, i):
    """Driftwood, 2 m: 0 with a crab on it, 1 a bottle, and what's in it, 2 a heron, on one leg, 3 grown into a seat by barnacles."""
    SEA.on(s); s.paint('grey', 'oak', C(('#b8a890', '#c8b8a0', '#a8a098', '#b0a4a0')[i]), grain='x'); s.paint('beak', 'glaze', C('#f0a030')); P = [(-.98, .075, .02), (-.45, .125, .10), (.05, .135, .02), (.50, .150, -.08), (1.0, .29, .02)]; cane(s, P, [(0, .070), (.3, .150), (.6, .140), (1, .035)], 'grey', 14, 10); cane(s, [(.30, .20, -.02), (.42, .44, .08), (.66, .62, .10)], [(0, .075), (1, .012)], 'grey', 8, 7); cane(s, [(-.55, .20, .08), (-.72, .38, -.05), (-.98, .44, -.10)], [(0, .055), (1, .010)], 'grey', 7, 7); cane(s, [(.66, .20, -.06), (.80, .10, -.24), (.92, .02, -.38)], [(0, .05), (1, .015)], 'grey', 6, 7); [ball(s, (x, .02, z), (q, .035, q), 'stone', n=8, k=4) for x, z, q in ((-.3, .32, .09), (.18, .30, .07), (-.72, -.22, .08))]
    if i == 0:
        s.paint('crab', 'velvet', C('#ff6a4a')); c = np.array([-.10, .285, .05]); j = s.joint('Crab', c); s.move(j, 3.0, .8, x=[0, .06, .06, -.04, 0]); ball(s, c + [0, .045, 0], (.105, .055, .080), 'crab', n=12, k=7, bone=j); [s.tube([c + [q * .04, .08, .05], c + [q * .05, .15, .06]], .010, 'crab', n=5, bone=j) for q in (-1, 1)]; [ball(s, c + [q * .05, .158, .062], .017, 'ink', n=7, k=4, bone=j) for q in (-1, 1)]; [cane(s, [c + [q * .08, .045, z], c + [q * .15, .070, z * 1.3], c + [q * .19, -.012, z * 1.6]], .010, 'crab', 6, 5, bone=j) for q in (-1, 1) for z in (-.045, 0, .04)]
        for q in (-1, 1):
            k = s.joint('Claw%d' % (q > 0), c + [q * .10, .05, .06], 'Crab'); s.move(k, 1.6, .5, q, rx=[0, -22, 0]); cane(s, [c + [q * .08, .05, .05], c + [q * .16, .07, .12], c + [q * .14, .13, .16]], .016, 'crab', 6, 6, bone=k); [s.tube([c + [q * .14, .13, .16], c + [q * (.14 + .04 * e), .20, .18]], [.034, .006], 'crab', n=6, bone=k) for e in (-1, 1)]
        s.fx('bubbles', c + [0, .12, .08], n=3, spread=.04, size=.035, rise=.3)
    elif i == 1:
        c = np.array([-.12, .315, .08]); j = s.joint('Bottle', c); s.move(j, 4.4, None, rz=[0, 5, 0, -5])
        with s.at(c, (0, 24, 78), bone=j):
            turned(s, [(.075, -.18), (.082, -.16), (.082, .06), (.040, .13), (.030, .20), (.036, .21), (.036, .23)], 'glass', n=14); turned(s, [(.028, .21), (.032, .27), (.022, .275)], 'clay', n=9)
        s.tube([c + [-.12, .0, .02], c + [.08, .02, -.03]], .034, 'blank', n=9, bone=j); hoop(s, tuple(c + [-.02, .01, 0]), .036, .036, .02, .006, 'cloth2', 10, (0, 0, 80), j); s.fx('letters', c + [.1, .10, 0], n=3); [layers(s, star(.075, .034, 5, 70), [(.012, 0), (0, .008), (.008, .022)], 'cloth2', (.42, .245, .06), (-70, 0, 0), crown=.012)]; lit(s, c + [0, .05, .05], .5, j, .3)
    elif i == 2:
        s.paint('her', 'velvet', C('#8aa0c8')); s.paint('herw', 'velvet', C('#f4f6ff')); c = np.array([.02, .262, .03]); s.tube([c, c + [0, .52, 0]], .012, 'beak', n=6); cane(s, [c + [0, .50, 0], c + [.02, .38, .11], c + [0, .47, .04]], .010, 'beak', 6, 5); [s.tube([c + [0, .008, 0], c + [math.sin(a) * .08, -.012, math.cos(a) * .08]], [.012, .006], 'beak', n=5) for a in (-.6, 0, .6)]; j = s.joint('Heron', c + [0, .52, 0]); s.move(j, 6.0, None, rz=[0, 2.5, 0, -2.5]); ball(s, c + [0, .60, -.03], (.095, .10, .16), 'her', n=13, k=8, bone=j); [blade(s, c + [q * .07, .63, .03], c + [q * .05, .52, -.28], .11, 'her', .03, j, 4) for q in (-1, 1)]; h = s.joint('HHead', c + [0, .70, .08], 'Heron'); s.look(h, 5.0, 40, 14); cane(s, [c + [0, .62, .08], c + [0, .78, .17], c + [0, .92, .07], c + [0, 1.05, .12]], [(0, .045), (1, .028)], 'herw', 9, 8, bone=h); ball(s, c + [0, 1.07, .13], (.036, .034, .050), 'herw', n=10, k=6, bone=h); s.tube([c + [0, 1.065, .17], c + [0, 1.04, .34]], [.015, .003], 'beak', n=6, bone=h); [ball(s, c + [q * .031, 1.08, .150], .008, 'ink', n=6, k=4, bone=h) for q in (-1, 1)]; [blade(s, c + [0, 1.09, .09], c + [q * .02, 1.05, -.09], .025, 'ink', .02, h, 3) for q in (-1, 1)]
        s.fx('feathers', c + [0, .8, 0], n=1, spread=.2, rise=.8)
    else:
        [turned(s, [(q, -.02), (q * .72, q * .8), (q * .45, q * .9), (q * .38, q * .55)], 'white', at=(x, y, z), rot=(a, 0, b), n=8) for x, y, z, q, a, b in ((-.42, .260, .13, .045, 10, 0), (-.30, .235, .17, .035, 40, 0), (-.36, .262, .07, .030, 0, 10), (.22, .260, .05, .042, 20, 0), (.12, .220, .11, .034, 50, 0), (-.62, .185, .14, .036, 50, 10))]; j = s.joint('Cushion', (-.08, .28, .02)); s.press(j, .7, .22)
        with s.at((0, 0, 0), bone=j):
            pillow(s, (-.06, .312, .02), (.62, .11, .36), 'cloth', pipe='pipe', button='gold')
        [blade(s, (.70, .21, -.04), (.78 + .08 * k, .52 + .05 * (k % 2), .02 * k), .05, 'leaf', .05, n=4) for k in range(4)]; s.fx('shells', (-.06, .45, 0), n=2, spread=.5)
