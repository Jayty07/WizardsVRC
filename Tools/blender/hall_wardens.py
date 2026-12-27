"""Who stands beside the doors of Starfall Castle's ring, one a room, and two things for its lawns and its paving (family Hall): lay_starfall_props.py, KEEPERS and ISLES, says where."""
import math

import numpy as np

from fine import *
from hall_books import READ
from hall_elements import FORGE, FROST, GALE
from hall_garden import petal
from hall_grotto import SEA
from hall_inn import INN
from hall_isles import lantern_, sitter
from hall_kit import *
from hall_life import GROW
from hall_market import FAIR
from hall_ones4 import dome
from hall_rows import FERN, MYTH
from hall_spirits import EVEN, TOMB
from hall_stars import SKY
from hall_theatre import PLAY
from hall_tree import TREE
from hall_upper import CATS, DOZE
from props import prop

WHO = (('bear', INN, '#a86a3c', '#f4dcb8', 'round'), ('owl', SKY, '#8a7ab8', '#f4ecff', 'tuft'), ('hare', FAIR, '#d8b898', '#fff4e8', 'long'), ('badger', FORGE, '#6a6470', '#f8f4f4', 'round'),
       ('fox', PLAY, '#e8823c', '#fff4e4', 'point'), ('tortoise', EVEN, '#8aa458', '#dce0a0', 'none'), ('ram', FROST, '#f4f0ec', '#d8c8c0', 'flop'), ('cat', TOMB, '#4a4458', '#c8b8d8', 'point'),
       ('frog', GROW, '#6ab850', '#e8f4b8', 'none'), ('mouse', CATS, '#b8a8b0', '#ffe8e4', 'round'), ('heron', SEA, '#8aa8c8', '#ffffff', 'none'), ('mole', FERN, '#4a4050', '#ffb8b0', 'none'))


@prop('Hall', n=12, solid=.8, dens=36)
def DoorKeeper(s, i):
    """Somebody carved and painted, 2.1 m on their block, who's stood by that door since it was hung (they face +z): a bear with the keys, an owl with a lantern, a hare with a horn, a badger with a halberd, a fox with the
    guest list, a tortoise with the time, a ram with a bell, a cat with a looking-glass, a frog in a ruff with a sceptre, a mouse who's borrowed a sword, a heron with a fish, a mole with a map. Their heads turn when you go by."""
    who, W, c, b_, ears = WHO[i]; W.on(s); fur(s, 'coat', c); s.paint('muz', 'velvet', C(b_)); s.paint('beak', 'glaze', C('#f0a840')); s.paint('blk', 'stone', dk(W.stone, .92), crack=4.); s.paint('blk2', 'marble', C(W.stone)); r = np.random.default_rng(i)
    with fully(s):
        turned(s, [(.50, 0), (.52, .05), (.46, .10), (.42, .13), (.42, .28), (.48, .32), (.48, .38), (0, .38)], 'blk' if i % 2 else 'blk2', n=(4, 8, 6, 8)[i % 4], crease=18, cap0=False, rot=(0, (45, 22.5, 30, 22.5)[i % 4], 0))
    layers(s, sized(star(1, .5, (4, 5, 6, 8)[i % 4]), .085), [(0, -.03), (.006, .012)], 'gold', (0, .205, (.42 * .71 if i % 4 == 0 else .42 * (.924 if i % 2 else .866)) + .002))
    k = 5 + i % 3; fold = lambda a, y: 1 + (.085 if y < .8 else .035 if y < 1.1 else 0) * math.cos(a * k + i); body = s.joint('Body', (0, .38, 0)); breathe(s, body, 4.2 + .2 * i, .012); wide = {'bear': 1.16, 'badger': 1.10, 'tortoise': 1.12, 'frog': 1.10, 'heron': .84, 'fox': .90, 'mouse': .88, 'cat': .88}.get(who, 1.0); h = {'heron': 1.12, 'mouse': .84, 'mole': .86, 'frog': .90, 'tortoise': .92, 'bear': 1.06}.get(who, 1.0); Y = lambda y: .38 + y * h
    s.rings([[(math.cos(a) * q * wide * fold(a, y), Y(y), math.sin(a) * q * .86 * wide * fold(a, y)) for a in np.linspace(0, TAU, 17)[:-1]] for y, q in ((0, .345), (.06, .35), (.30, .30), (.62, .235), (.84, .235), (1.00, .175), (1.06, .10))], ['trim', 'cloth', 'cloth', 'cloth', 'cloth', 'cloth'], cap0=False, crease=70, bone=body)
    s.rings([[(math.cos(a) * q * wide, Y(y), math.sin(a) * q * .86 * wide) for a in np.linspace(0, TAU, 15)[:-1]] for y, q in ((.60, .250), (.665, .247))], 'gold', cap0=False, cap1=False, crease=30, bone=body); layers(s, sized(oval(1, 1, 8), .050), [(0, -.02), (.008, .020)], 'gem', (0, Y(.632), .212 * wide), bone=body)
    if i % 3 == 0:                                       # a cape, a sash or a waistcoat's worth of buttons
        s.rings([[(math.cos(a) * q * wide, Y(y) - .02 * math.cos(a * 9) * (y < .75), math.sin(a) * q * .90 * wide) for a in np.linspace(math.radians(152), math.radians(388), 15)] for y, q in ((1.02, .185), (.86, .272), (.56, .315), (.30, .36))], ['accent', 'accent', 'accent'], closed=False, cap0=False, cap1=False, crease=60, bone=body); s.rings([[(math.cos(a) * q * wide * .97, Y(y) - .02 * math.cos(a * 9) * (y < .75), math.sin(a) * q * .90 * wide * .97) for a in np.linspace(math.radians(152), math.radians(388), 15)] for y, q in ((.30, .36), (.56, .315), (.86, .272), (1.02, .185))], ['lining'] * 3, closed=False, cap0=False, cap1=False, crease=60, bone=body)
    elif i % 3 == 1:
        s.tube([(-.155 * wide, Y(.98), .085), (-.02, Y(.80), .205 * wide), (.16 * wide, Y(.62), .165 * wide)], .052, 'accent', n=6, flat=(1, .35), bone=body); layers(s, sized(star(1, .5), .055), [(0, 0), (.004, .014)], 'gold', (-.02, Y(.80), .222 * wide), bone=body)
    else:
        [ball(s, (0, Y(y), z * wide), .019, 'gold', n=6, k=4, bone=body) for y, z in ((.94, .164), (.85, .188), (.76, .190))]; [s.tube([(q * .10, Y(1.0), .13 * wide), (q * .13, Y(.80), .168 * wide), (q * .06, Y(.66), .214 * wide)], .022, 'trim', n=5, flat=(1, .5), bone=body) for q in (-1, 1)]
    if who == 'frog':                                    # a ruff
        s.rings([[(math.cos(a) * q, Y(1.02) + .022 * math.cos(a * 9) + d, math.sin(a) * q * .95) for a in np.linspace(0, TAU, 28)[:-1]] for q, d in ((.10, .03), (.27, .03), (.27, .0), (.10, .0))], 'white', cap0=False, cap1=False, crease=30, bone=body)
    else:
        s.ringtube((0, Y(1.03), .0), .125 * wide, .042, 'trim', n=13, k=5, rot=(90, 0, 0), bone=body)
    n = np.array([0, Y(1.02), .015])                     # whose head it is
    if who in ('bear', 'hare', 'badger', 'fox', 'cat', 'mouse', 'ram', 'mole', 'tortoise', 'frog'):
        q = {'mouse': .185, 'hare': .185, 'mole': .19, 'tortoise': .18, 'frog': .205}.get(who, .20); hd = head(s, n, q, 'coat', muzzle='muz', ears=ears, iris={'cat': '#a8e060', 'fox': '#e8a030', 'frog': '#e8b830', 'ram': '#e8a030'}.get(who, '#5a3a20'), parent='Body', ear={'mouse': 1.45, 'cat': .92, 'mole': .6}.get(who, 1.0), snout_={'fox': 1.22, 'mole': 1.45, 'frog': .55, 'cat': .82, 'ram': 1.12}.get(who, 1.0), wide={'frog': 1.26, 'tortoise': 1.0}.get(who, 1.10), turn=(62, 18), reach=5.5, brow='white' if who in ('tortoise', 'ram') else None); e = n + [0, q * .72, q * .10]
        with s.at((0, 0, 0), bone=hd):
            if who == 'badger':
                [s.tube([e + [d * q * .34, q * .86, -q * .10], e + [d * q * .50, q * .40, q * .72], e + [d * q * .34, -q * .10, q * .86]], [q * .10, q * .15, q * .07], 'ink', n=5, flat=(1, .35), crease=80) for d in (-1, 1)]
            if who == 'ram':
                [curl(s, tuple(e + [d * q * 1.02, q * .20, -q * .02]), q * .46, q * .20, 'woodt', turns=1.25, rot=(0, 90 * d, 0)) for d in (-1, 1)]; [ball(s, tuple(e + [x * q, y * q, -q * .10]), q * .34, 'coat', n=8, k=5) for x, y in ((0, .92), (-.40, .80), (.40, .80))]
            if who == 'bear':
                turned(s, [(.115, .0), (.125, .02), (.12, .10), (.135, .115), (0, .115)], 'accent', e + [0, q * .82, -.01], n=11, cap0=True); s.ringtube(tuple(e + [0, q * .82 + .02, -.01]), .125, .014, 'gold', n=11, k=4, rot=(90, 0, 0))
            if who == 'mole':
                [s.ringtube(tuple(e + [d * q * .40, q * .14, q * .90]), q * .24, q * .045, 'gold', n=10, k=4) for d in (-1, 1)]; s.tube([e + [-q * .17, q * .16, q * .92], e + [q * .17, q * .16, q * .92]], q * .035, 'gold', n=4)
            if who == 'mouse':
                hat(s, tuple(e + [0, q * .70, -.01]), .125, .20, 'cloth2', bend_=.35, brim=1.1)
            if who == 'tortoise':
                turned(s, [(.13, 0), (.10, .05), (.05, .10), (.03, .20), (0, .22)], 'cloth2', e + [0, q * .78, -.01], n=10, cap0=True); ball(s, tuple(e + [0, q * .78 + .225, -.01]), .026, 'white', n=6, k=4)
            if who == 'frog':
                [ball(s, tuple(e + [d * q * .52, q * .72, q * .22]), q * .30, 'coat', n=9, k=5) for d in (-1, 1)]; turned(s, [(.085, 0), (.10, .055), (.095, .06), (.07, .02)], 'gold', e + [0, q * .86, -.02], n=8, crease=20, cap0=True); [ball(s, tuple(e + [math.cos(a) * .10, q * .86 + .062, -.02 + math.sin(a) * .10]), .014, 'gold', n=5, k=3) for a in np.linspace(0, TAU, 6)[:-1]]
    elif who == 'owl':
        q = .205; hd = s.joint('Head', n, 'Body'); s.look(hd, 5.5, 78, 14); s.move(hd, 6.0, None, rz=[0, 7, 0, -7]); e = n + [0, q * .74, 0]; ball(s, tuple(e), (q * 1.12, q, q * .98), 'coat', n=13, k=8, bone=hd); [(ball(s, tuple(e + [d * q * .42, q * .06, q * .66]), (q * .44, q * .46, q * .26), 'muz', n=11, k=6, bone=hd), blade(s, e + [d * q * .52, q * .62, q * .30], e + [d * q * 1.10, q * 1.42, q * .14], q * .42, 'coat', .1, hd, 3)) for d in (-1, 1)]; s.tube([e + [0, -q * .02, q * .90], e + [0, -q * .16, q * 1.08], e + [0, -q * .40, q * 1.04]], [(0, q * .14), (.5, q * .12), (1, q * .02)], 'beak', n=6, bone=hd)
        with s.at((0, 0, 0), bone=hd):
            eyes(s, tuple(e + [0, q * .08, q * .90]), q * .84, q * .20, '#f0b030', 'coat', parent='Head', every=5.2)
    else:                                                # a heron: all neck
        hd = s.joint('Head', n, 'Body'); s.look(hd, 5.5, 60, 14); s.move(hd, 7.0, None, rx=[0, 6, 0, -3]); P = bend([n + [0, -.06, 0], n + [0, .14, -.07], n + [0, .32, .04], n + [0, .46, .02]], 7); s.tube(P, [(0, .10), (.5, .062), (1, .060)], 'coat', n=8, crease=80, bone=hd); e = np.array(P[-1]) + [0, .02, .03]; ball(s, tuple(e), (.080, .076, .100), 'coat', n=10, k=6, bone=hd); s.tube([e + [0, -.005, .07], e + [0, -.035, .40]], [(0, .038), (1, .004)], 'beak', n=6, bone=hd); [ball(s, tuple(e + [d * .062, .018, .040]), .018, 'ink', n=6, k=4, bone=hd) for d in (-1, 1)]; [s.tube([e + [0, .05, -.04], e + [d, .07, -.18], e + [d * 1.6, .02, -.32]], [(0, .020), (1, .004)], 'ink', n=4, bone=hd) for d in (-.02, .02)]
    sh = lambda q: np.array([q * .165 * wide, Y(.94), .02]); arm = lambda q, el, ha, j=body: (s.tube(bend([sh(q) * [.80, 1, 1], el, ha], 6), [(0, .080), (.6, .072), (1, .095)], 'cloth', n=8, crease=80, bone=j), s.ringtube(ha, .088, .018, 'trim', n=9, k=4, rot=tuple(_face(np.array(ha) - el)), bone=j), ball(s, tuple(np.array(ha) + (np.array(ha) - el) * .16), (.056, .060, .056), 'coat', n=8, k=5, bone=j))
    R, L = np.array([.33 * wide, Y(.72), .16]), np.array([-.33 * wide, Y(.72), .16]); rh, lh = np.array([.27 * wide, Y(.70), .32]), np.array([-.27 * wide, Y(.70), .32])          # what they've got hold of
    if who in ('badger', 'cat', 'frog', 'owl'):          # a staff, down to the block
        x = lh * [1.10, 1, 1.10]; arm(-1, L + [-.02, .02, -.02], x - [-.02, 0, .06]); top = {'badger': 2.42, 'cat': 2.24, 'frog': 1.72, 'owl': 2.20}[who]; s.tube([(x[0], .37, x[2]), (x[0], top, x[2])], .022, 'woody' if who != 'frog' else 'gold', n=6); t = np.array([x[0], top, x[2]])
        if who == 'badger':
            layers(s, [(-.02, -.20), (.02, -.20), (.03, -.02), (.17, .02), (.22, -.10), (.24, .10), (.10, .10), (.03, .12), (0, .34), (-.03, .12), (-.10, .10), (-.13, .02), (-.03, -.02)], [(.012, -.012), (0, 0), (.012, .012)], 'steel', t); s.tube([t - [0, .22, 0], t - [0, .16, 0]], .034, 'gold', n=7); [s.tube([t - [0, .20, 0], t + [.05 * d, -.42, .04]], [(0, .02), (1, .035)], 'cloth2' if d > 0 else 'accent', n=4, flat=(1, .3)) for d in (-1, 1)]
        elif who == 'cat':
            m = s.joint('Moon', t); s.move(m, 5.0, None, rz=[0, 7, 0, -7]); layers(s, [(x_ * .15, y_ * .15) for x_, y_ in _moon()], [(0, -.018), (0, .018)], 'glow', t + [0, .15, 0], (0, 0, -20), bone=m); s.tube([t - [0, .02, 0], t + [0, .03, 0]], .030, 'gold', n=7, bone=m); s.fx('halo', tuple(t + [0, .15, 0]), 'Moon', size=1.0, alpha=.45)
        elif who == 'owl':
            s.tube(bend([t - [0, .04, 0], t + [0, .12, .02], t + [.02, .16, .14], t + [.02, .06, .20]], 6), .018, 'gold', n=5); j = s.joint('Lamp', t + [.02, .06, .20]); s.move(j, 3.2, None, rz=[0, 9, 0, -9], rx=[5, 0, -5, 0]); s.tube([t + [.02, .07, .20], t + [.02, -.02, .20]], .006, 'gold', n=3, bone=j); lantern_(s, tuple(t + [.02, -.30, .20]), .080, j, 'KLamp')
        else:
            ball(s, tuple(t + [0, .06, 0]), .062, 'gem', n=8, k=5); [s.tube(bend([t - [0, .02, 0], t + [math.cos(a) * .085, .05, math.sin(a) * .085], t + [math.cos(a) * .03, .14, math.sin(a) * .03]], 4), .010, 'gold', n=4) for a in (0, 2.09, 4.19)]
    if who == 'bear':                                    # the keys of the place
        arm(-1, L, lh); arm(1, R, rh); j = s.joint('Keys', tuple(rh + [.0, -.05, .05])); s.move(j, 3.4, .9, rz=[0, 12, -10, 7, -3, 0]); s.ringtube(tuple(rh + [0, -.10, .06]), .085, .012, 'iron', n=12, k=4, bone=j)
        for a, L_ in ((-24, .26), (4, .32), (30, .24)):
            with s.at(tuple(rh + [.0, -.18, .06]), (0, 0, a), bone=j):
                s.tube([(0, .02, 0), (0, -L_, 0)], .012, 'gold', n=5); s.ringtube((0, .015, 0), .026, .009, 'gold', n=8, k=3); [block(s, (.030, -L_ + .02 + .05 * m, 0), (.05, .022, .014), 'gold', .002) for m in range(2)]
        s.tube([lh + [0, .02, .05], lh + [.02, .10, .07]], .030, 'page', n=6); block(s, tuple(lh + [.04, .10, .08]), (.24, .32, .020), 'woodx', .004, (-18, 14, 6)); block(s, tuple(lh + [.043, .102, .094]), (.20, .27, .006), 'page', 0, (-18, 14, 6))
    elif who == 'owl':
        arm(1, R, rh); tome(s, tuple(rh + [.02, .03, .06]), (.22, .07, .28), 1, (-8, -24, 0))
    elif who == 'hare':                                  # a horn as long as they are
        a = s.joint('Blow', tuple(sh(1)), 'Body'); s.move(a, 9.0, 3.0, rx=[0, -16, -18, -14, -18, 0]); p, q_ = np.array([.05, Y(1.10), .30]), np.array([.30, Y(.62), .92]); arm(1, R, np.array([.17, Y(.94), .44]), a); arm(-1, L + [.04, .02, .04], np.array([-.02, Y(.96), .36]), a); s.tube([p, (p + q_) / 2 + [0, .03, 0], q_], [(0, .016), (.7, .030), (1, .115)], 'gold', n=11, bone=a); layers(s, [(0, 0), (.16, -.02), (.15, -.30), (.08, -.24), (.01, -.30)], [(0, -.005), (0, .005)], 'cloth2', (p + q_) / 2 + [-.02, .0, -.02], (0, -64, 0), bone=a); s.fx('notes', tuple(q_ + [.03, 0, .06]), 'Blow', n=2, size=.12, rise=.4)
    elif who == 'badger':
        arm(1, R + [.02, .04, -.06], np.array([.21 * wide, Y(.66), .22]))
    elif who == 'fox':                                   # the list, and a quill for crossing people off it
        arm(-1, L, lh + [.08, .06, .02]); a = s.joint('Write', tuple(sh(1)), 'Body'); s.move(a, 2.6, 1.4, rz=[0, 5, -3, 6, 0], rx=[0, 4, -3, 0]); arm(1, R, rh + [-.10, .08, .0], a); c_ = lh + [.12, .14, .055]; s.sheet(lambda u, v: c_ + [(u - .5) * .26, .16 - .78 * v, .03 * math.sin(v * 5) + .05 * v], 3, 9, .006, 'page', crease=60, bone=body); [s.tube([c_ + [-.15, y, z], c_ + [.15, y, z]], .020, 'woodt', n=6, bone=body) for y, z in ((.165, 0), (-.625, .025))]; w_ = rh + [-.10, .09, .07]; s.tube([w_, w_ + [-.10, -.02, .03]], .006, 'white', n=3, bone=a); petal(s, w_ + [0, 0, 0], w_ + [.13, .24, .0], .07, 'white', bone=a, up=(0, 0, 1))
    elif who == 'tortoise':
        arm(-1, L, lh + [.165, .02, .05]); arm(1, R, rh + [-.165, .02, .05]); g = np.array([0, Y(.72), .42]); [turned(s, [(.11, y), (.12, y + .012), (.11, y + .026)], 'gold', g, n=11, cap0=True) for y in (-.16, .15)]; [s.tube([g + [math.cos(a) * .095, -.14, math.sin(a) * .095], g + [math.cos(a) * .095, .16, math.sin(a) * .095]], .009, 'gold', n=4) for a in (.5, 2.6, 4.7)]; turned(s, [(.075, -.135), (.078, -.09), (.012, 0), (.078, .09), (.075, .15)], 'glass', g, n=10, cap0=True); turned(s, [(.072, -.135), (.05, -.08), (0, -.045)], 'glow', g, n=9, cap0=True); s.fx('dust', tuple(g + [0, .06, 0]), n=2, spread=.01, rise=-.1, colour='#ffe0a0'); ball(s, (0, Y(.62), -.13), (.335, .42 * h, .20), 'cloth2', n=13, k=8, bone=body); s.rings([[(math.cos(a) * q * .345, Y(.62) + math.sin(a) * q * .43 * h, -.13 + z) for a in np.linspace(0, TAU, 15)[:-1]] for q, z in ((.98, -.05), (1.04, .0), (.98, .05))], 'trim', cap0=False, cap1=False, crease=60, bone=body); [layers(s, sized(oval(1, 1, 6), .085), [(0, -.02), (.016, .014)], 'accent', (x, Y(y), -.13 - .20 * math.sqrt(max(.02, 1 - (x / .335) ** 2 - ((y - .62) / .42) ** 2)) + .004), (-34 * (y - .62) / .3 * -1, 180 + 34 * x / .2, 0), bone=body) for x, y in ((0, .62), (-.16, .74), (.16, .74), (-.16, .50), (.16, .50), (0, .86), (0, .38))]
    elif who == 'ram':
        arm(-1, L, lh); a = s.joint('Ring', tuple(sh(1)), 'Body'); s.move(a, 7.0, 1.6, rz=[0, 7, -7, 7, -6, 3, 0]); arm(1, R + [.02, .06, .0], np.array([.34 * wide, Y(.88), .34]), a); g = np.array([.38 * wide, Y(.86), .44]); s.tube([g + [0, .06, 0], g + [0, .20, 0]], .022, 'woodt', n=6, bone=a); turned(s, [(.13, -.17), (.115, -.13), (.085, -.02), (.05, .06), (0, .075)], 'gold', g, n=12, bone=a, cap0=True); ball(s, tuple(g + [0, -.18, 0]), .028, 'iron', n=6, k=4, bone=a); s.fx('ring', tuple(g + [0, -.05, 0]), 'Ring', n=2, size=.5, life=1.6, alpha=.3)
    elif who == 'cat':
        arm(1, R + [0, .06, 0], np.array([.20 * wide, Y(.86), .33])); g = np.array([.18, Y(.98), .43]); s.tube([g - [0, .22, .03], g - [0, .10, .0]], .016, 'gold', n=5); s.ringtube(tuple(g), .115, .018, 'gold', n=14, k=4, rot=(-8, -28, 0)); layers(s, sized(oval(1, 1, 14), .108), [(0, -.008), (0, .008)], 'pane', tuple(g), (-8, -28, 0)); s.fx('glints', tuple(g), n=1, spread=.05, rise=.1)
    elif who == 'frog':
        arm(1, R + [.02, .02, 0], np.array([.18, Y(.66), .33]))
    elif who == 'mouse':                                 # both hands, point down on the block
        arm(-1, L + [.05, 0, 0], np.array([-.06, Y(.70), .34])); arm(1, R + [-.05, 0, 0], np.array([.06, Y(.72), .34])); x = np.array([0, 0, .41]); layers(s, [(-.045, 0), (0, -.06), (.045, 0), (.05, .74), (-.05, .74)], [(.018, -.014), (0, 0), (.018, .014)], 'steel', x + [0, .43, 0]); block(s, tuple(x + [0, 1.18, 0]), (.30, .04, .05), 'gold', .008); s.tube([x + [0, 1.18, 0], x + [0, 1.36, 0]], .022, 'cloth', n=6); ball(s, tuple(x + [0, 1.38, 0]), .038, 'gold', n=7, k=5)
    elif who == 'heron':
        arm(-1, L + [.04, 0, 0], np.array([-.05, Y(.74), .32])); arm(1, R + [-.04, 0, 0], np.array([.07, Y(.72), .32])); f = s.joint('Fish', (0, Y(.74), .40), 'Body'); s.move(f, 5.0, 1.0, rz=[0, 9, -11, 8, 0], ry=[0, 8, -8, 0]); fish_(s, (0, Y(.74), .41), .44, 'cloth2', fin='accent', bone=f, yaw=90); s.fx('drips', (.05, Y(.66), .41), n=1, spread=.12, rise=.5)
    elif who == 'mole':
        arm(-1, L + [.02, 0, 0], np.array([-.24, Y(.74), .34])); arm(1, R + [-.02, 0, 0], np.array([.24, Y(.74), .34])); s.sheet(lambda u, v: np.array([(u - .5) * .56, Y(.92) - .36 * v, .40 + .03 * math.cos((u - .5) * 9) - .05 * v]), 6, 3, .008, 'page', crease=60, bone=body); [s.stamp(w_, (x, Y(y), .43), .11, c_, normal=(0, .1, 1), only='page') for w_, x, y, c_ in (('what', -.16, .82, '#c83a3a'), ('star', .02, .72, '#3a6ab8'), ('leaf', .17, .84, '#4a8a4a'))]
    s.fx('sparkle', (0, Y(.7), .3), n=2, spread=.35, rise=.5, size=.08, near=4.0)


def _face(d):
    """The turn that lays a ring across a direction."""
    d = np.array(d, float); d /= np.linalg.norm(d); return math.degrees(-math.asin(np.clip(d[1], -1, 1))), math.degrees(math.atan2(d[0], d[2])), 0


def _moon(n=10):
    a = np.linspace(-2.0, 2.0, n); return [(-math.cos(t), math.sin(t)) for t in a] + [(-math.cos(t) * .78 + .42, math.sin(t) * .92) for t in a[::-1]][1:-1]


# ------------------------------------------------------------------ out of doors
@prop('Hall', n=2, solid=.5, dens=30)
def LeafPile(s, i):
    """Somebody raked these up, 2.2 m across, and now look: 0 a fox in it up to the ears, 1 a hedgehog on top with a rake that isn't theirs."""
    FERN.on(s); P = ('#d8702c', '#e8a83a', '#b8402e', '#c8883a', '#8a9a3a'); [s.paint('lf%d' % k, 'leaf', C(c), color2=lt(c, .35), veins=False) for k, c in enumerate(P)]; s.paint('heapm', 'leaves', C('#c8743a'), color2=C('#e8b04a'), size=.16, wide=.8, stray=6.0); r = np.random.default_rng(i + 4); f = lambda x, z: .62 * max(0, 1 - (x * x + z * z) / 1.10) ** .8 * (1 + .10 * math.sin(x * 5 + i) * math.cos(z * 4)); Q = (1.05, .86, .62, .34, .02)
    with fully(s):
        s.rings([[(math.cos(a) * q, f(math.cos(a) * q, math.sin(a) * q), math.sin(a) * q) for a in np.linspace(0, TAU, 17)[:-1]] for q in Q], 'heapm', cap0=False, cap1=False, crease=60)
    g = lambda a, q: float(np.interp(q, Q[::-1], [f(math.cos(a) * w, math.sin(a) * w) for w in Q[::-1]])) if q < 1.05 else 0.0          # (how high it is, as it's cut)
    for k in range(64):
        a, q = k * 2.4, 1.16 * math.sqrt((k + .5) / 64); x, z = math.cos(a) * q, math.sin(a) * q; y = g(a, q); d = np.array([math.cos(a * 3.1), .55 * r.uniform(.1, 1), math.sin(a * 3.1)]) * r.uniform(.16, .24); d = d * [-1, 1, -1] if d[0] * x + d[2] * z < 0 else d; petal(s, np.array([x * .985, y - .035 if q < 1.03 else .003, z * .985]), np.array([x, y + .04, z]) + d, .15, 'lf%d' % (k % 5), up=(0, 1, 0), dip=-.02)
    if i == 0:
        fur(s, 'fox', '#e8823c'); s.paint('muz', 'velvet', C('#fff4e4')); j = s.joint('Up', (.10, .30, .20)); s.move(j, 8.0, 3.0, y=[0, .10, .12, .10, .12, 0]); ball(s, (.10, .52, .20), (.17, .20, .16), 'fox', n=10, k=6, bone=j); head(s, (.10, .60, .22), .185, 'fox', muzzle='muz', ears='point', iris='#e8a030', parent='Up', snout_=1.2, turn=(60, 18)); t = s.joint('Tail', (-.42, .38, -.30)); s.move(t, 1.6, None, rz=[0, 16, 0, -16]); s.tube(bend([(-.38, .34, -.26), (-.52, .66, -.36), (-.42, .96, -.40)], 5), [(0, .06), (.6, .12), (1, .02)], 'fox', n=8, bone=t, crease=80); s.tube([(-.455, .86, -.385), (-.41, 1.02, -.405)], [(0, .085), (1, .012)], 'muz', n=7, bone=t); petal(s, np.array([.07, .76, .22]), np.array([.24, .90, .32]), .14, 'lf1', bone='Head'); s.fx('leaves', (.1, .9, .2), n=4, spread=.5, rise=.6, near=3.0)
    else:
        s.paint('hog', 'velvet', C('#8a5a3a')); s.paint('muz', 'velvet', C('#ffe0b8')); c = np.array([0, .55, 0]); b, h = sitter(s, c, .15, 'hog', ears='round', name='Hog', face=18, arms=False, ear=.6)
        for m in range(26):
            u, v = m * 2.4, .10 + .85 * (m / 26); n_ = np.array([math.sin(u) * math.sqrt(1 - v * v), v * .9 - .1, -abs(math.cos(u)) * math.sqrt(1 - v * v)]); o = c + np.array([0, .165, -.02]) + n_ * [.105, .125, .100]; s.tube([o, o + n_ / np.linalg.norm(n_) * .125], [(0, .034), (1, .002)], 'hog', n=3, bone=b)
        s.tube([c + [.36, -.32, .16], c + [.10, .62, .12]], .016, 'woody', n=5); [s.tube([c + [.355 + d * .3, -.30, .16 + abs(d) * .02], c + [.38 + d * 1.5, -.46, .20]], .006, 'iron', n=3) for d in (-.10, -.05, 0, .05, .10)]; s.tube([c + [.315, -.30, .165], c + [.395, -.30, .165]], .014, 'iron', n=4); [s.tube([c + [q * .10, .24, .02], c + [.12 + q * .05, .30 + .06 * (q < 0), .115]], [.044, .030], 'hog', n=6, bone=b) for q in (-1, 1)]
    s.fx('leaves', (0, 1.0, 0), n=3, spread=1.0, rise=1.0)


@prop('Hall', solid=None, dens=32)
def PuddleParade(s):
    """A puddle, 2.4 m, that never dries up, and four ducklings crossing it after a frog in a hat. There's always one who stops."""
    SEA.on(s); s.paint('pud', 'glaze', C('#7ab0e0')); s.paint('mudr', 'plain', C('#8a7a88'), brush=.2); s.paint('duck', 'velvet', C('#ffe07a')); s.paint('beak', 'glaze', C('#ff9a3a')); s.paint('frog', 'glaze', C('#7ac850')); s.paint('boot', 'glaze', C('#e84a5a')); f = lambda a: 1 + .12 * math.sin(a * 3 + .5) + .06 * math.sin(a * 5 + 1); s.rings([[(math.cos(a) * w * f(a), y, math.sin(a) * w * .74 * f(a)) for a in np.linspace(0, TAU, 21)[:-1]] for w, y in ((1.20, 0), (1.12, .018), (1.02, .012), (.02, .012))], ['mudr', 'mudr', 'pud'], cap0=False, cap1=False, crease=60); s.fx('ring', (.5, .02, .1), n=2, size=.9, life=2.6, alpha=.5); s.fx('ring', (-.4, .02, -.15), n=2, size=.7, life=3.1, alpha=.5)
    for k, (x, z, yaw) in enumerate(((.10, .10, 76), (-.24, .04, 82), (-.56, -.04, 70), (-.98, -.02, 40))):
        n = 'Duck%d' % k; p = np.array([x, .016, z])
        with s.at(p, (0, yaw, 0)):
            j = s.joint(n, (0, 0, 0)); s.move(j, .9 + .05 * k, None, k * .3, rz=[0, 9, 0, -9], y=[0, .010, 0, .010]) if k < 3 else s.look(j, 5, 70, 0); ball(s, (0, .080, 0), (.066, .062, .088), 'duck', n=9, k=6, bone=j); ball(s, (0, .172, .058), (.050, .049, .050), 'duck', n=9, k=6, bone=j); s.tube([(0, .168, .098), (0, .160, .142)], [.020, .014], 'beak', n=6, flat=(1.3, .5), bone=j); [ball(s, (q * .030, .186, .090), .0085, 'ink', n=5, k=3, bone=j) for q in (-1, 1)]; [s.tube([(q * .024, .075, 0), (q * .028, .002, .004)], .010, 'beak', n=4) for q in (-1, 1)]; [ball(s, (q * .064, .088, -.008), (.014, .032, .048), 'duck', n=6, k=4, bone=j) for q in (-1, 1)]; s.tube([(0, .095, -.075), (0, .135, -.115)], [(0, .030), (1, .005)], 'duck', n=5, bone=j)
    p = np.array([.58, .014, .16])
    with s.at(p, (0, 78, 0)):
        j = s.joint('Frog', (0, .10, 0)); s.move(j, .9, None, rz=[0, 7, 0, -7], tall=[1, 1.05, 1, 1.05]); [s.tube([(q * .055, 0, .0), (q * .055, .10, 0)], [.036, .032], 'boot', n=7) for q in (-1, 1)]; [ball(s, (q * .055, .020, .030), (.036, .020, .052), 'boot', n=7, k=4) for q in (-1, 1)]; ball(s, (0, .185, 0), (.095, .115, .085), 'frog', n=10, k=6, bone=j); ball(s, (0, .335, .015), (.110, .080, .095), 'frog', n=11, k=6, bone=j); [(ball(s, (q * .058, .400, .035), .036, 'frog', n=7, k=5, bone=j), ball(s, (q * .060, .406, .062), .021, 'ink', n=6, k=4, bone=j)) for q in (-1, 1)]; s.tube([(-.06, .318, .098), (0, .306, .110), (.06, .318, .098)], .007, 'ink', n=3, bone=j); s.tube([(-.085, .23, .0), (-.15, .16, .04), (-.12, .10, .06)], [.030, .024, .022], 'frog', n=6, bone=j); s.tube([(.08, .23, .0), (.14, .27, .07), (.13, .34, .10)], [.030, .024, .022], 'frog', n=6, bone=j); s.tube([(.13, .26, .10), (.13, .66, .09)], .008, 'woodt', n=4, bone=j); turned(s, [(.24, .60), (.20, .67), (.10, .72), (0, .735)], 'cloth2', (.13, 0, .09), n=9, bone=j, cap0=True, crease=24); hat(s, (0, .405, .0), .070, .085, 'cloth', bend_=.2, bone=j)
    s.fx('drips', (.6, 1.1, .2), n=4, spread=.7, rise=.9)
