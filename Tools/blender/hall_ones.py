"""The great pieces of Starfall Castle's halls, one of each and each with somebody in it (family Hall): the music room's, the sky bar's, the observatory's, the theatre's, the games room's, and the turtle in the welcome hall."""
import math

import numpy as np

from fine import *
from hall_books import READ
from hall_elements import GALE
from hall_grotto import SEA
from hall_kit import *
from hall_market import FAIR
from hall_rows import FERN, MYTH
from hall_spirits import EVEN, SAGA
from hall_stars import SKY
from hall_tree import TREE
from hall_upper import CATS, DOZE
from props import prop


# ------------------------------------------------------------------ music
@prop('Hall', solid=.6)
def SwanHarp(s):
    """A swan whose neck and wing are a harp, 2.2 m high, and who plays herself: a string at a time, from the long ones up."""
    SKY.on(s); fur(s, 'swan', '#fbf4ff', freq=8.); s.paint('quillw', 'velvet', C('#e8dcf8')); s.paint('str', 'glow', C('#ffe890'), hot=C('#ffffff')); s.paint('beak', 'glaze', C('#f08a3a')); s.paint('ripple', 'glaze', C('#6ab8d8'))
    turned(s, [(.62, 0), (.66, .03), (.64, .09), (.56, .13), (.40, .14), (0, .14)], 'ripple', n=18, crease=30); s.ringtube((0, .125, 0), .52, .018, 'white', n=18, k=4, rot=(90, 0, 0))
    ball(s, (-.06, .36, 0), (.50, .28, .27), 'swan', n=14, k=7); [blade(s, (-.46, .42, z * .4), (-.86, .66 + .04 * k, z), .20, 'quillw', .12, None, 3) for k, z in enumerate((-.10, 0, .10))]
    N = bend([(.30, .46, 0), (.52, .82, 0), (.50, 1.36, 0), (.34, 1.84, 0), (.06, 2.12, 0), (-.18, 2.08, 0)], 13); s.tube(N, [(0, .150), (.3, .092), (.8, .066), (1, .070)], 'swan', n=9, crease=80)
    W = bend([(-.34, .52, 0), (-.62, 1.02, 0), (-.68, 1.52, 0), (-.50, 1.92, 0), (-.18, 2.06, 0)], 10); s.tube(W, [(0, .115), (.5, .070), (1, .050)], 'quillw', n=8, flat=(1.0, 1.35), crease=80)
    for k in range(6):                                   # the pinions along the outside of the wing
        p = np.array(W[1 + k * 3 // 2]); [blade(s, p, p + np.array([-.30 + .03 * k, .16 + .05 * k, q * .05]), .13, 'swan', .18, None, 3) for q in (-1, 1)]
    lo, hi = np.array(bend([(-.30, .60, 0), (.06, .56, 0), (.36, .62, 0)], 9)), np.array([(-.30, 2.02, 0), (.30, 1.86, 0)])
    for k in range(9):
        u = k / 8; a = np.array([-.36 + .68 * u, .585 + .02 * math.sin(u * 3), 0]); top = np.array([-.42 + .80 * u, 0, 0]); y = np.interp(top[0], [p[0] for p in W[5:]][::1], [p[1] for p in W[5:]]) if top[0] < -.18 else np.interp(-top[0], [-p[0] for p in N[6:]], [p[1] for p in N[6:]]); b = np.array([top[0], y, 0]); j = s.joint('Str%d' % k, (a + b) / 2); s.move(j, 5.4, .55, .5 * k, z=[0, .020, -.016, .011, -.006, 0]); s.tube([a, (a + b) / 2, b], .0085, 'str', n=3, bone=j)
        [ball(s, p, .018, 'gold', n=6, k=4) for p in (a, b)]
    h = s.joint('Head', N[-1]); s.look(h, 5, 40, 24); s.move(h, 6.2, None, rz=[0, 5, 0, -5]); ball(s, (-.28, 2.10, 0), (.165, .125, .120), 'swan', n=12, k=7, bone=h); s.tube([(-.40, 2.08, 0), (-.56, 2.02, 0), (-.66, 1.985, 0)], [.066, .046, .012], 'beak', n=7, bone=h); ball(s, (-.405, 2.125, 0), (.036, .034, .050), 'ink', n=7, k=4, bone=h); [ball(s, (-.32, 2.145, q * .100), (.030, .034, .024), 'ink', n=7, k=4, bone=h) for q in (-1, 1)]; layers(s, sized(CROWN, .105), [(.004, -.014), (0, 0), (.004, .014)], 'gold', (-.22, 2.265, 0), (0, 90, 8), bone=h)
    s.fx('notes', (0, 1.5, .06), n=4, spread=.4, rise=.7); s.fx('halo', (0, 1.3, 0), size=1.8, alpha=.18, colour='#ffe8a0')


@prop('Hall', solid=.8)
def CrabKit(s):
    """The band's drummer, a hermit crab who's moved into the bass drum: 2.6 m across with everything he hits."""
    SEA.on(s); s.paint('crab', 'glaze', C('#ff7a4a')); s.paint('crabd', 'glaze', C('#d84a3a')); s.paint('tub', 'glaze', C('#5a3ac0')); s.paint('skin', 'paper', C('#fff6e4')); s.paint('cym', 'gilt', C('#ffd860')); s.paint('stick', 'plain', C('#f0dcb0'))
    s.rings([[(math.cos(a) * r, .60 + math.sin(a) * r, z) for a in np.linspace(0, TAU, 21)[:-1]] for z, r in ((-.10, .30), (-.02, .50), (.12, .56), (.42, .56), (.46, .53))], 'tub', cap1='skin', crease=30); [s.ringtube((0, .60, z), .565, .028, 'gold', n=20, k=4) for z in (.12, .43)]; [s.tube([(math.cos(a) * .585, .60 + math.sin(a) * .585, .12), (math.cos(a) * .585, .60 + math.sin(a) * .585, .43)], .012, 'gold', n=4) for a in np.linspace(.26, TAU + .26, 9)[:-1]]; [s.tube([(q * .40, .22, .30), (q * .58, .012, .40)], .018, 'gold', n=5) for q in (-1, 1)]
    k_ = s.joint('Thump', (0, .60, .46)); s.move(k_, 1.6, .30, big=[1, 1.10, .96, 1]); layers(s, sized(SHELL, .30), [(.006, 0), (0, .008), (.012, .020)], 'crab', (0, .58, .458), bone=k_); s.fx('ring', (0, .60, .50), n=1, size=.8, life=1.6, alpha=.6, colour='#ffd890')
    b = s.joint('Crab', (0, .95, -.30)); s.move(b, 1.6, None, y=[0, .05, 0, .03, 0], rz=[0, 3, 0, -3]); ball(s, (0, 1.04, -.32), (.50, .27, .34), 'crab', n=14, k=7, bone=b); ball(s, (0, .93, -.26), (.42, .20, .32), 'crabd', n=12, k=6, bone=b); s.tube([(-.12, 1.02, .02), (0, .985, .045), (.12, 1.02, .02)], .012, 'ink', n=4, bone=b)
    for q in (-1, 1):                                    # eyes on stalks
        e = s.joint('Stalk%d' % (q > 0), (q * .13, 1.24, -.18), 'Crab'); s.look(e, 6, 30, 18); s.move(e, 3.2, None, .2 * q, rz=[0, 7, 0, -7]); s.tube([(q * .13, 1.22, -.18), (q * .16, 1.44, -.15)], [.034, .026], 'crab', n=6, bone=e); ball(s, (q * .165, 1.50, -.14), .072, 'eyew', n=9, k=6, bone=e); ball(s, (q * .165, 1.505, -.085), (.040, .046, .030), 'ink', n=8, k=5, bone=e)
        for m in range(3):                               # and what he stands on
            a = math.radians(38 + 34 * m); f = np.array([q * (.62 + .10 * m), .02, -.16 - .30 * m]); s.tube([(q * .36, .95, -.26 - .06 * m), (q * (.66 + .08 * m), .96 - .06 * m, -.24 - .20 * m), f], [.050, .044, .016], 'crab' if m % 2 == 0 else 'crabd', n=6)
        c = np.array([q * .80, 0, .22]); turned(s, [(.20, .46), (.225, .48), (.225, .74), (.21, .755), (0, .755)], 'tub', c, n=14, cap0=False); turned(s, [(.198, .757), (0, .765)], 'skin', c, n=14); [s.ringtube(c + [0, y, 0], .228, .014, 'gold', n=14, k=4, rot=(90, 0, 0)) for y in (.49, .74)]; [s.tube([c + [math.cos(a) * .20, .50, math.sin(a) * .20], c + [math.cos(a) * .24, .01, math.sin(a) * .24]], .014, 'gold', n=4) for a in (.5, 2.6, 4.7)]
        y = 1.52 if q < 0 else 1.40; d = np.array([q * 1.06, 0, -.30]); s.tube([d + [0, .22, 0], d + [0, y, 0]], .013, 'steel', n=5); [s.tube([d + [0, .30, 0], d + [math.cos(a) * .20, .01, math.sin(a) * .20]], .012, 'steel', n=4) for a in (.4, 2.5, 4.6)]; w = s.joint('Cymbal%d' % (q > 0), d + [0, y, 0]); s.move(w, 3.2, 1.4, .3 * q, rz=[0, 9, -8, 5, -3, 0], rx=[0, -6, 6, -3, 0]); turned(s, [(.012, .030), (.05, .036), (.07, .014), (.30, -.022), (.30, -.028), (.07, .004), (.012, .006)][::-1], 'cym', d + [0, y, 0], n=16, bone=w, crease=30)
        A = s.joint('Arm%d' % (q > 0), (q * .44, 1.08, -.16), 'Crab'); s.move(A, 1.6, None, .5 * (q > 0), rx=[0, -26, 8, 0]); s.tube([(q * .42, 1.06, -.18), (q * .74, 1.22, -.14), (q * .80, 1.24, .02)], [.070, .062, .070], 'crab', n=7, bone=A); ball(s, (q * .80, 1.25, .10), (.115, .095, .15), 'crab', n=10, k=6, bone=A); [s.tube([(q * .80 + g * .050, 1.27, .20), (q * .80 + g * .085, 1.27, .29), (q * .80 + g * .012, 1.26, .36)], [.052, .042, .008], 'crabd', n=6, bone=A) for g in (-1, 1)]; s.tube([(q * .80, 1.33, .02), (q * .80, 1.17, .30), (q * .80, .90, .62)], [.018, .016, .012], 'stick', n=5, bone=A); ball(s, (q * .80, .895, .626), .024, 'stick', n=6, k=4, bone=A)
    s.fx('notes', (0, 1.6, 0), n=3, spread=.7, rise=.6)


@prop('Hall', solid=.8)
def SnailHorn(s):
    """A snail who carries the gramophone: the record goes round on her back, and the horn's a morning glory that has grown out of it. 1.2 m wide, 2 m high."""
    TREE.on(s); s.paint('snail', 'velvet', C('#e8b878')); s.paint('snails', 'velvet', C('#c88a58')); s.paint('vinyl', 'glaze', C('#26203a')); s.paint('glory', 'glaze', C('#6a5ae0')); s.paint('gloryi', 'glaze', C('#e8d8ff'))
    b = s.joint('Snail', (0, .10, 0)); s.move(b, 4.0, None, tall=[1, 1.05, 1, .97]); s.tube(bend([(-.62, .03, 0), (-.30, .10, 0), (.20, .13, 0), (.50, .20, 0), (.60, .42, 0)], 9), [(0, .012), (.25, .12), (.7, .15), (.9, .11), (1, .13)], 'snail', n=9, flat=(1.35, .8), crease=80); s.tube([(-.60, .012, 0), (0, .018, 0), (.46, .018, 0)], [.06, .20, .14], 'snails', n=8, flat=(1, .10))
    h = s.joint('Head', (.58, .40, 0)); s.look(h, 5, 34, 16); s.move(h, 4.0, None, rz=[0, 4, 0, -3]); ball(s, (.62, .50, 0), (.145, .125, .130), 'snail', n=11, k=6, bone=h); s.tube([(.735, .455, -.05), (.755, .435, 0), (.735, .455, .05)], .010, 'ink', n=4, bone=h)
    for q in (-1, 1):
        t = s.joint('Horn%d' % (q > 0), (.62, .59, q * .06), 'Head'); s.move(t, 2.7, None, .3 * q, rz=[0, 9, 0, -9], rx=[4, 0, -4, 0]); s.tube([(.62, .58, q * .06), (.67, .76, q * .10)], [.022, .015], 'snail', n=5, bone=t); ball(s, (.675, .785, q * .102), .036, 'eyew', n=8, k=5, bone=t); ball(s, (.700, .788, q * .106), .021, 'ink', n=7, k=4, bone=t)
    # her house: a cabinet, turned like a shell, with the plate on top
    turned(s, [(.20, .16), (.40, .22), (.46, .40), (.42, .58), (.40, .62), (.43, .66), (.43, .70), (0, .70)], 'woodt', (-.10, 0, 0), n=18, crease=40); [s.ringtube((-.10, y, 0), r, .016, 'gold', n=18, k=4, rot=(90, 0, 0)) for y, r in ((.24, .415), (.60, .415))]; curl(s, (-.10, .42, .455), .13, .030, 'gold', turns=1.6, rot=(0, 0, 0))
    r = s.joint('Record', (-.10, .72, 0)); spin(s, r, 3.2); turned(s, [(.36, .705), (.37, .715), (.36, .725), (.13, .728)], 'vinyl', (-.10, 0, 0), n=18, bone=r, crease=20); turned(s, [(.13, .729), (0, .732)], 'accent', (-.10, 0, 0), n=12, bone=r); ball(s, (-.02, .735, 0), .013, 'gold', n=5, k=3, bone=r); ball(s, (-.10, .74, 0), .016, 'gold', n=6, k=4, bone=r)
    V = bend([(-.46, .64, 0), (-.60, .92, -.02), (-.44, 1.24, 0), (-.18, 1.38, 0), (.04, 1.46, .04)], 9); s.tube(V, [(0, .036), (1, .046)], 'stem', n=7, crease=80); [blade(s, V[k], np.array(V[k]) + d, .15, 'leaf', .2, None, 3) for k, d in ((2, (-.24, .10, .06)), (4, (-.10, .24, -.10)), (5, (.02, .06, .24)))]; s.tube([(-.44, .72, 0), (-.40, .80, .16), (-.22, .76, .20), (-.20, .735, .16)], .014, 'gold', n=5)
    g = s.joint('Bell', V[-1]); s.move(g, 2.4, None, big=[1, 1.06, .98, 1.04]); f = np.array([.78, .34, .52]); f /= np.linalg.norm(f); u = np.cross(f, [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(u, f); n = 15; P = [(0, .05), (.16, .09), (.30, .17), (.40, .31), (.44, .44)]; R = [[np.array(V[-1]) + f * d + (u * math.cos(a) + v * math.sin(a)) * q * (1 + (.10 * math.cos(5 * a) if m > 2 else 0)) for a in np.linspace(0, TAU, n + 1)[:-1]] for m, (d, q) in enumerate(P)]; I = [[np.array(V[-1]) + f * (d + .030) + (u * math.cos(a) + v * math.sin(a)) * max(.02, q - .022) * (1 + (.10 * math.cos(5 * a) if m > 2 else 0)) for a in np.linspace(0, TAU, n + 1)[:-1]] for m, (d, q) in enumerate(P)]; 
    with fully(s):
        s.rings(R + I[::-1], ['glory'] * 5 + ['gloryi'] * 3 + ['gold'], cap0='glory', cap1='gold', crease=70, bone=g)
    s.fx('notes', tuple(np.array(V[-1]) + f * .5), n=4, spread=.12, rise=.8, size=.15)


@prop('Hall', solid=.9)
def BatDecks(s):
    """The sky bar's decks, 2.6 m wide: a bat with a record under each wing, whose ears are the speakers."""
    EVEN.on(s); fur(s, 'bat', '#5a4a8a', freq=9.); s.paint('batl', 'velvet', C('#ff8ac0')); s.paint('wingm', 'velvet', C('#3a2a6a'), motif='star', motif_size=.16, motif_color='#ffe08a'); s.paint('vinyl', 'glaze', C('#1c1830')); s.paint('lab0', 'glaze', C('#ff8ac0')); s.paint('lab1', 'glaze', C('#7ae0ff')); s.paint('cone', 'velvet', C('#2a2440')); s.paint('led', 'glow', C('#ff9ae0'), hot=C('#ffffff')); s.paint('led2', 'glow', C('#8fe8ff'), hot=C('#ffffff')); s.paint('muzzle', 'velvet', C('#b8a0e0'))
    block(s, (0, .46, -.06), (1.30, .86, .56), 'darkx', .03); block(s, (0, .925, -.02), (2.44, .075, .74), 'darkx', .025); s.tube([(-1.22, .925, .35), (1.22, .925, .35)], .022, 'gold', n=5); [s.tube([(q * 1.12, .90, z), (q * 1.12, 0, z)], [.030, .038], 'gold', n=6) for q in (-1, 1) for z in (-.30, .22)]
    for q in (-1, 1):                                    # the wings, folded round the front
        O = [(q * .16, .88), (q * 1.20, .88), (q * 1.22, .50), (q * 1.04, .30), (q * .90, .48), (q * .74, .18), (q * .58, .42), (q * .42, .10), (q * .28, .36), (q * .14, .20)]; layers(s, O if q < 0 else O[::-1], [(0, -.012), (0, .012)], 'wingm', (0, .01, .357), crease=30); [s.tube([(q * .20, .86, .374), (q * x, y, .374)], [.020, .008], 'bat', n=4) for x, y in ((1.21, .52), (.74, .22), (.42, .14))]
        t = s.joint('Deck%d' % (q > 0), (q * .80, .98, -.02)); spin(s, t, 2.4 if q < 0 else 3.4, way=q); turned(s, [(.30, .964), (.31, .975), (0, .975)], 'steel', (q * .80, 0, -.02), n=16); turned(s, [(.275, .976), (.28, .984), (.10, .986)], 'vinyl', (q * .80, 0, -.02), n=18, bone=t, crease=20); turned(s, [(.10, .987), (0, .989)], 'lab0' if q < 0 else 'lab1', (q * .80, 0, -.02), n=12, bone=t); layers(s, [(-.02, .02), (.02, .02), (.012, .09), (-.012, .09)], [(0, 0), (0, .004)], 'gold', (q * .80, .989, -.02), (-90, 0, 0), bone=t)
        A = s.joint('Needle%d' % (q > 0), (q * 1.14, 1.0, -.28)); s.move(A, 9.0, None, ry=[0, q * -5, q * -9, 0]); s.tube([(q * 1.14, .96, -.28), (q * 1.14, 1.025, -.28)], .022, 'gold', n=6); s.tube([(q * 1.14, 1.022, -.28), (q * 1.08, 1.022, -.06), (q * .98, .998, .06)], .009, 'gold', n=4, bone=A)
        e = s.joint('Ear%d' % (q > 0), (q * .20, 1.44, -.22)); s.move(e, 1.2, None, big=[1, 1.06, .98, 1], rz=[0, 3 * q, 0, -2 * q]); O = [(q * .02, 0), (q * .34, .04), (q * .52, .36), (q * .46, .78), (q * .18, .52), (q * -.02, .30)]; layers(s, O if q > 0 else O[::-1], [(.03, -.06), (0, -.03), (0, .03), (.03, .05)], 'bat', (0, 1.42, -.22), front='batl', bone=e); c = np.array([q * .27, 1.76, -.165]); [layers(s, sized(oval(1, 1, 14), r), L, m, c, bone=e) for r, L, m in ((.165, [(0, -.01), (.01, .020)], 'gold'), (.135, [(0, .018), (.03, .008)], 'cone'), (.050, [(0, .008), (.012, .036)], 'led' if q < 0 else 'led2'))]
        for m in range(5):                               # lights that go up and down
            v = s.joint('Bar%d%d' % (q > 0, m), (q * (.10 + .075 * m), .965, .20)); s.move(v, 1.1 + .17 * ((m * 3) % 5), None, m * .7, tall=[.4, 1.0, .5, .8, .3]); block(s, (q * (.10 + .075 * m), 1.01, .20), (.042, .10, .05), 'led' if (m + (q > 0)) % 2 else 'led2', .004, bone=v)
    h = s.joint('Head', (0, 1.05, -.20)); s.move(h, 1.2, None, y=[0, .035, 0, .02, 0], rx=[0, 6, 0, 3, 0]); ball(s, (0, 1.26, -.20), (.34, .28, .24), 'bat', n=14, k=8, bone=h); ball(s, (0, 1.17, -.02), (.17, .11, .11), 'muzzle', n=11, k=6, bone=h); s.tube([(-.05, 1.23, .075), (0, 1.255, .090), (.05, 1.23, .075)], [.026, .034, .026], 'batl', n=6, bone=h); [s.tube([(q * .06, 1.115, .055), (q * .06, 1.065, .066)], [(0, .018), (1, .002)], 'white', n=4, bone=h) for q in (-1, 1)]
    with s.at((0, 0, 0), bone=h):
        eyes(s, (0, 1.335, -.005), .25, .068, '#ff8ac0', 'bat', parent='Head', every=3.0, sleepy=.25)
    s.tube([(0, .96, -.24), (0, 1.12, -.22)], [.16, .12], 'bat', n=8); [ball(s, (q * .10, .99, .10), (.05, .035, .06), 'bat', n=7, k=4) for q in (-1, 1)]; s.fx('notes', (0, 1.9, 0), n=4, spread=.7, rise=.7, colour='#ff9ae0'); s.fx('halo', (0, 1.2, .1), size=2.6, alpha=.22, colour='#ff9ae0')


# ------------------------------------------------------------------ stars
@prop('Hall', solid=.4)
def MoleScope(s):
    """The great telescope: a brass tube 6.6 m long in a fork on a wheel of cogs, and a mole on the top step who has never seen as far as this before. It follows something across the sky."""
    SKY.on(s); fur(s, 'mole', '#4a4460', freq=10.); s.paint('muzzle', 'velvet', C('#ffb0b8')); s.paint('tubeb', 'velvet', C('#3a4a9a'), motif='star', motif_size=.30, motif_color='#ffe08a'); s.paint('lens', 'glow', C('#a8e8ff'), hot=C('#ffffff')); s.paint('cap', 'velvet', C('#8a5cf0'))
    turned(s, [(1.62, 0), (1.66, .05), (1.62, .13), (1.44, .16), (1.40, .30), (1.30, .34), (0, .34)], 'stone', n=24, crease=24); s.ringtube((0, .20, 0), 1.43, .034, 'gold', n=24, k=4, rot=(90, 0, 0))
    T = s.joint('Turn', (0, .34, 0)); s.move(T, 40.0, None, ry=[0, 16, 6, -14, 0]); n = 22; G = [(math.cos(TAU * (k + d) / n) * r, math.sin(TAU * (k + d) / n) * r) for k in range(n) for r, d in ((1.10, 0), (1.10, .30), (1.24, .42), (1.24, .72))]; layers(s, G, [(0, 0), (0, .10)], 'copper', (0, .345, 0), (-90, 0, 0), bone=T, crease=20); turned(s, [(.98, .44), (.98, .50), (.80, .54), (0, .54)], 'gold', n=20, bone=T)
    for k, (x, z, r, w) in enumerate(((1.46, .58, .26, 7), (-1.40, .72, .30, 9))):      # two little wheels that drive it
        w_ = s.joint('Cog%d' % k, (x, .42, z)); s.move(w_, 6.0 + 2 * k, None, ry=[0, 360] if k else [0, -360]); g = [(math.cos(TAU * (m + d) / w) * q, math.sin(TAU * (m + d) / w) * q) for m in range(w) for q, d in ((r * .76, 0), (r * .76, .34), (r, .42), (r, .74))]; layers(s, g, [(0, 0), (0, .07)], 'gold', (x, .345, z), (-90, 0, 0), bone=w_, crease=20); s.tube([(x, .10, z), (x, .48, z)], .05, 'iron', n=6)
    for q in (-1, 1):                                    # the fork
        s.tube(bend([(q * .30, .50, 0), (q * .78, .90, 0), (q * .84, 1.70, 0), (q * .66, 2.46, 0)], 8), [(0, .20), (.5, .14), (1, .16)], 'gold', n=8, bone=T, crease=80); layers(s, sized(oval(1, 1, 16), .26), [(.02, -.08), (0, -.05), (0, .05), (.02, .08)], 'copper', (q * .66, 2.50, 0), (0, 90, 0), bone=T); layers(s, sized(star(1, .5, 8), .17), [(0, 0), (.01, .030)], 'gold', (q * .74, 2.50, 0), (0, 90 * q, 0), bone=T)
    s.tube([(-.72, 2.50, 0), (.72, 2.50, 0)], .11, 'gold', n=9, bone=T); P = s.joint('Tube', (0, 2.50, 0), 'Turn'); s.move(P, 26.0, None, rx=[0, -7, -3, 6, 0])
    with s.at((0, 2.50, 0), (-38, 0, 0), bone=P):         # (it looks up along +z of its own)
        turned(s, [(.20, -2.55), (.24, -2.50), (.24, -2.16), (.30, -2.10), (.30, -1.30), (.40, -1.20), (.43, .10), (.52, .22), (.56, 2.90), (.66, 3.02), (.68, 3.42), (.62, 3.44), (.59, 3.20)], 'tubeb', rot=(90, 0, 0), n=16, crease=34, cap0=True, cap1=False); turned(s, [(.66, 3.15), (.30, 3.25), (0, 3.28)], 'lens', rot=(90, 0, 0), n=16); [turned(s, [(r - .05, z), (r + .035, z + .02), (r + .035, z + .09), (r - .05, z + .11)], 'gold', rot=(90, 0, 0), n=16, cap0=False, cap1=False) for r, z in ((.235, -2.48), (.295, -2.06), (.42, -.90), (.425, -.06), (.525, .50), (.545, 1.70), (.555, 2.74), (.655, 3.10))]
        turned(s, [(.10, -2.86), (.15, -2.84), (.15, -2.72), (.10, -2.66), (.12, -2.52)], 'gold', rot=(90, 0, 0), n=11); s.tube([(0, .62, -.6), (0, .62, 1.0)], .085, 'gold', n=8); [s.tube([(0, .40, z), (0, .62, z)], .035, 'gold', n=5) for z in (-.4, .8)]; s.fx('halo', (0, 0, 3.4), size=1.6, alpha=.5, colour='#a8e8ff'); s.fx('stars', (0, 0, 3.6), n=5, spread=.5, rise=.6)
    # the steps up to it, and who's on them
    c = np.array([0, 0, -2.02])
    for k, (w, h) in enumerate(((1.04, .24), (.84, .48), (.62, .70))):
        block(s, c + [0, h / 2 if k == 0 else h - .12, -.02 + .10 * k], (w, .24, .92 - .20 * k), 'woodx', .02)
    m = s.joint('Mole', c + [0, .82, .16]); s.move(m, 5.0, None, y=[0, .02, 0], rx=[4, -2, 4]); ball(s, c + [0, 1.02, .14], (.22, .25, .20), 'mole', n=12, k=7, bone=m); [ball(s, c + [q * .11, .845, .22], (.07, .045, .11), 'muzzle', n=8, k=4, bone=m) for q in (-1, 1)]; hd = s.joint('MHead', c + [0, 1.22, .18], 'Mole'); s.move(hd, 5.0, None, rx=[-6, 3, -6], rz=[0, 5, 0, -5, 0]); ball(s, c + [0, 1.32, .20], (.17, .155, .165), 'mole', n=11, k=7, bone=hd); s.tube([c + [0, 1.32, .33], c + [0, 1.335, .44]], [.060, .026], 'muzzle', n=7, bone=hd); ball(s, c + [0, 1.34, .455], .032, 'nose', n=7, k=4, bone=hd); hat(s, c + [0, 1.44, .16], .15, .30, 'cap', 'gold', bend_=.40, bone=hd, tilt=(-10, 0, 0))
    for q in (-1, 1):
        s.tube([c + [q * .17, 1.12, .20], c + [q * .24, 1.06, .36], c + [q * .13, 1.12, .50]], [.05, .042, .046], 'mole', n=6, bone=m); ball(s, c + [q * .12, 1.13, .53], (.062, .055, .045), 'muzzle', n=8, k=5, bone=m); s.ringtube(c + [q * .065, 1.375, .345], .050, .010, 'gold', n=10, k=4, bone=hd)
    s.fx('dust', (0, 1.6, .2), n=5, spread=1.4, rise=1.0)


@prop('Hall', solid=.8)
def ElseDoor(s):
    """A door on its own in the middle of the floor, 1.8 wide and 2.6 high, with somewhere else behind it: ajar, till somebody comes near enough to be asked in."""
    SKY.on(s); s.paint('else', 'velvet', C('#161a4a')); s.paint('pl', 'glow', C('#ff9a7a'), hot=C('#ffe0b0')); s.paint('pl2', 'glow', C('#8ae0d8'), hot=C('#e8ffff')); s.paint('st', 'glow', C('#fff4c0')); s.paint('door', 'velvet', C('#5a5ad8')); arch = lambda w, h, n=9: [(-w, 0), (w, 0)] + [(w * math.cos(a), h - w + w * math.sin(a)) for a in np.linspace(0, math.pi, n)]
    block(s, (0, .06, .04), (2.02, .12, 1.06), 'stone', .03); block(s, (0, .15, .02), (1.72, .07, .74), 'stone', .02); O, I = arch(.80, 2.48), arch(.62, 2.28)
    for z0, z1, m in ((-.13, .13, 'woodt'),):            # the frame: an arch with a hole in it
        R = lambda P, z: [(x, y + .17, z) for x, y in P[1:] + P[:1]]; s.rings([R(I, z0), R(O, z0), R(O, z1), R(I, z1), R(I, z0)], m, closed=False, cap0=False, cap1=False, crease=28)
    s.tube([(x, y + .17, .13) for x, y in (I[1:] + I[:1])], .020, 'gold', n=5); s.tube([(x, y + .17, -.13) for x, y in (I[1:] + I[:1])], .020, 'gold', n=5); layers(s, sized(MOON, .20), [(.02, -.05), (0, 0), (.02, .05)], 'glow', (.03, 2.86, 0), (0, 0, -20)); s.tube([(0, 2.62, 0), (0, 2.72, 0)], .05, 'gold', n=6)
    for g, z in ((1, .02), (-1, -.05)):                  # what's through it (from both sides, and not the same)
        P = [(x, y + .17, z) for x, y in I]; s.mesh(P, [tuple(range(len(P))) if g > 0 else tuple(range(len(P)))[::-1]], 'else', orient=False)
        with s.at((0, 0, z), (0, 0 if g > 0 else 180, 0)):
            a = s.joint('Far%d' % (g > 0), (.14, 1.70, 0)); s.move(a, 14.0, None, rz=[0, 360] if g > 0 else [0, -360]); layers(s, sized(oval(1, 1, 14), .17), [(0, .002), (.012, .016)], 'pl' if g > 0 else 'pl2', (.14, 1.70, 0), crown=.02, bone=a); s.ringtube((.14, 1.70, .022), .25, .012, 'gold', n=16, k=3, sy=.30, rot=(0, 0, 24), bone=a)
            r = np.random.default_rng(5 + g); [layers(s, sized(star(1, .38, 4), q), [(0, .002), (0, .010)], 'st', (x, y, 0), (0, 0, x * 90)) for x, y, q in ((-.36, 2.02, .050), (-.18, 1.36, .036), (.42, 1.30, .044), (-.44, .92, .040), (.10, .72, .052), (.40, 2.08, .030), (-.10, 2.20, .032), (-.28, .46, .034), (.38, .52, .030))]
    d = s.joint('Leaf', (-.60, 1.2, .14)); s.move(d, 7.0, None, ry=[-34, -40, -34, -30, -34]); s.move(d, 3.0, 2.6, near=2.6, ry=[0, -52, -62, -58, 0])
    with s.at((0, 0, 0), bone=d):
        D = [(x + .60 if False else x, y) for x, y in arch(.60, 2.24)]; layers(s, D, [(.02, .130), (0, .145), (0, .180), (.02, .195)], 'door', (0, .18, 0)); [board(s, o, .016, 'woodt', (0, .18, .200), bevel=.006) for o in ([(-.44, .20), (-.05, .20), (-.05, .98), (-.44, .98)], [(.05, .20), (.44, .20), (.44, .98), (.05, .98)])]; layers(s, sized(oval(1, 1, 14), .26), [(0, .190), (.03, .215)], 'pane', (0, 1.74, 0)); [s.tube([(0, 1.74, .216), (math.cos(a) * .25, 1.74 + math.sin(a) * .25, .204)], .012, 'gold', n=4) for a in np.linspace(.4, TAU + .4, 7)[:-1]]; s.ringtube((0, 1.74, .196), .27, .024, 'gold', n=16, k=4); ball(s, (.46, 1.30, .235), .042, 'gold', n=9, k=6); s.tube([(.46, 1.30, .18), (.46, 1.30, .235)], .016, 'gold', n=5); [block(s, (-.58, y, .185), (.12, .06, .035), 'gold', .008) for y in (.62, 1.90)]
    s.fx('stars', (.1, 1.1, .20), n=5, spread=.4, rise=.6, size=.08); s.fx('halo', (0, 1.4, .18), size=2.4, alpha=.30, colour='#9ab0ff')


# ------------------------------------------------------------------ the theatre
@prop('Hall', solid=.8)
def FrogLantern(s):
    """The projectionist, a brass frog on a tripod 1.7 m high: the picture comes out of his mouth, and the reels go round on his back."""
    EVEN.on(s); s.paint('frog', 'gilt', C('#b8c860'), deep=(.24, .34, .14)); s.paint('lamp_', 'glow', C('#fff4c0'), hot=C('#ffffff')); s.paint('film', 'glaze', C('#3a3048'))
    for k in range(3):
        a = TAU * k / 3 + .52; e = np.array([math.sin(a) * .62, .02, math.cos(a) * .62]); s.tube([(math.sin(a) * .10, 1.22, math.cos(a) * .10), e], [.045, .030], 'woodt', n=7); ball(s, e + [0, .012, 0], (.055, .035, .055), 'gold', n=8, k=4); s.tube([(0, .60, 0), e * [.62, 0, .62] + [0, .44, 0]], .014, 'gold', n=4)
    s.tube([(0, .56, 0), (0, 1.26, 0)], .035, 'gold', n=7); turned(s, [(.16, 1.18), (.24, 1.22), (.24, 1.28), (0, 1.30)], 'gold', n=14)
    b = s.joint('Frog', (0, 1.30, 0)); s.move(b, 4.0, None, ry=[0, 5, 0, -5], rx=[0, 2, 0, -2]); ball(s, (0, 1.56, -.10), (.36, .30, .42), 'frog', n=14, k=8, bone=b); th = s.joint('Throat', (0, 1.44, .20), 'Frog'); s.move(th, 2.0, None, big=[1, 1.16, 1]); ball(s, (0, 1.44, .14), (.24, .15, .20), 'copper', n=11, k=6, bone=th)
    turned(s, [(.17, .16), (.20, .22), (.21, .34), (.25, .38), (.25, .44), (.20, .44), (.16, .34)], 'gold', (0, 1.62, 0), (90, 0, 0), n=14, bone=b, cap0=True, cap1=False); turned(s, [(.17, .33), (.10, .38), (0, .39)], 'lamp_', (0, 1.62, 0), (90, 0, 0), n=14, bone=b)
    for q in (-1, 1):
        ball(s, (q * .19, 1.86, .06), .105, 'frog', n=10, k=6, bone=b); ball(s, (q * .20, 1.89, .12), (.066, .070, .060), 'glow', n=9, k=5, bone=b); ball(s, (q * .205, 1.89, .172), (.050, .016, .014), 'ink', n=7, k=4, bone=b); s.tube([(q * .30, 1.46, -.18), (q * .46, 1.62, -.06), (q * .42, 1.36, .10), (q * .30, 1.31, .20)], [.105, .080, .055, .040], 'frog', n=7, bone=b); [ball(s, (q * (.26 + .05 * t), 1.315, .22 + .02 * (t == 1)), (.028, .020, .042), 'frog', n=6, k=3, bone=b) for t in range(3)]
    for k, (y, z, r) in enumerate(((2.10, -.26, .30), (1.94, -.62, .24))):          # two reels
        s.tube([(0, 1.74 - .04 * k, z + .06), (0, y, z)], .032, 'gold', n=6, bone=b); w = s.joint('Reel%d' % k, (0, y, z), 'Frog'); s.move(w, 4.0 + 1.5 * k, None, rx=[0, 360]); turned(s, [(r * .50, -.036), (r * .78, -.036), (r * .78, .036), (r * .50, .036)], 'film', (0, y, z), (0, 0, 90), n=14, bone=w, cap0=False, cap1=False)
        for g in (-1, 1):
            s.ringtube((g * .046, y, z), r, .018, 'gold', n=16, k=4, rot=(0, 90, 0), bone=w); [s.tube([(g * .046, y, z), (g * .046, y + math.cos(a) * r, z + math.sin(a) * r)], .014, 'gold', n=4, bone=w) for a in np.linspace(0, TAU, 6)[:-1]]
        s.tube([(-.07, y, z), (.07, y, z)], .036, 'gold', n=7, bone=w)
    s.tube([(0, 1.88, -.02), (0, 1.80, .06), (0, 1.74, .18)], .010, 'film', n=3, bone=b, flat=(3, 1)); s.fx('ray', (0, 1.62, .42), 'Frog', rot=(90, 0, 0), size=.8, rise=4.5, alpha=.34); s.fx('halo', (0, 1.62, .46), 'Frog', size=1.1, alpha=.5, colour='#fff4c0'); s.fx('dust', (0, 1.62, 1.2), n=6, spread=.5, rise=.4)


@prop('Hall', n=4, fix='wall', ground=None)
def PlayBill(s, i):
    """What's on: a frame of bulbs 1.8 by 2.5, its middle at the origin, its back at z 0, and the picture won't keep still. 0 The Moon's Umbrella 1 A Whale in the Orchestra 2 The Toad Who Would Be King 3 Goodnight, Dragon."""
    (SKY, SEA, FERN, MYTH)[i].on(s); s.paint('bulb', 'glow', C('#ffe890'), hot=C('#ffffff')); W, H = .72, 1.06; s.paint('bg', 'velvet', C(('#2a2a6a', '#3a8ab0', '#5a2a5a', '#e8a04a')[i])); s.paint('bg2', 'velvet', C(('#4a3a8a', '#1a4a7a', '#8a3a5a', '#6a3a7a')[i])); s.paint('frm', 'gilt', C(('#ffc850', '#c8dcff', '#e8c860', '#ff9a5a')[i]))
    layers(s, oval(W + .15, H + .15, 24, power=9), [(0, 0), (0, .05), (.03, .08)], 'darkx'); [s.tube([(x0 * (W + .06), y0 * (H + .06), .085), (x1 * (W + .06), y1 * (H + .06), .085)], .034, 'frm', n=5) for (x0, y0), (x1, y1) in zip(((-1, -1), (1, -1), (1, 1), (-1, 1)), ((1, -1), (1, 1), (-1, 1), (-1, -1)))]
    s.mesh([(-W, -H, .0815), (W, -H, .0815), (W, H * .1, .0815), (-W, H * .1, .0815)], [(0, 1, 2, 3)], 'bg2', orient=False); s.mesh([(-W, H * .1, .0815), (W, H * .1, .0815), (W, H, .0815), (-W, H, .0815)], [(0, 1, 2, 3)], 'bg', orient=False); r = np.random.default_rng(i)
    for k in range(7):                                   # bulbs all round, in three turns
        for q in (-1, 1):
            [ball(s, p, .034, 'bulb', n=6, k=4) for p in ((q * (W + .115), (k - 3) * .345, .085),)]
    [ball(s, ((k - 2) * .33, q * (H + .115), .085), .034, 'bulb', n=6, k=4) for k in range(5) for q in (-1, 1)]; s.fx('sparkle', (0, 0, .14), n=6, spread=.85, rise=1.1, size=.13, life=1.1)
    layers(s, sized(oval(1, 1, 14, power=5), .56, .115), [(0, 0), (.012, .022)], 'frm', (0, -H + .19, .082)); [s.tube([(-.38, y, .112), (.38 - .12 * m, y, .112)], .012, 'ink', n=3) for m, y in enumerate((-H + .215, -H + .165))]
    if i == 0:
        a = s.joint('Moon', (0, .34, .10)); s.move(a, 5.0, None, rz=[0, 5, 0, -5], y=[0, .03, 0]); layers(s, sized(oval(1, 1, 18), .36), [(0, .082), (.02, .115)], 'glow', (.02, .28, 0), crown=.03, bone=a); [ball(s, (q * .12 + .02, .33, .150), (.026, .036, .012), 'ink', n=6, k=4, bone=a) for q in (-1, 1)]; s.tube([(-.08, .18, .145), (.02, .145, .150), (.12, .18, .145)], .011, 'ink', n=4, bone=a); s.tube([(.38, .10, .14), (.34, .78, .14)], .013, 'gold', n=4, bone=a); U = [(math.cos(t) * .50, math.sin(t) * .24) for t in np.linspace(0, math.pi, 9)] + [(x, .06 * (m % 2)) for m, x in enumerate(np.linspace(-.40, .40, 9))]; layers(s, U, [(0, .082), (.0, .120), (.03, .15)], 'accent', (.20, .72, 0), (0, 0, 6), bone=a)
        for k in range(9):
            j = s.joint('Drop%d' % k, (-.6 + .15 * k, .6, .1)); s.move(j, 1.8, None, .23 * k, y=[0, -1.0]); s.tube([(-.60 + .15 * k, .58 - .1 * (k % 3), .086), (-.62 + .15 * k, .46 - .1 * (k % 3), .086)], [.006, .015], 'glass', n=4, bone=j)
    elif i == 1:
        a = s.joint('Whale', (0, -.05, .1)); s.move(a, 4.4, None, y=[0, .06, 0, -.04], rz=[0, 5, 0, -5]); O = loop([(-.52, .02), (-.30, -.22), (.20, -.24), (.50, -.04), (.46, .18), (.10, .26), (-.28, .14), (-.46, .34), (-.62, .36), (-.58, .22)], 2); layers(s, O, [(0, .082), (.02, .125)], 'cloth', (.02, .02, 0), crown=.03, bone=a); ball(s, (.36, .08, .145), (.028, .034, .014), 'ink', n=6, k=4, bone=a); s.tube([(.20, -.10, .140), (.36, -.12, .142), (.48, -.04, .138)], .009, 'white', n=3, bone=a)
        s.tube(bend([(.10, .26, .12), (.10, .46, .13), (-.06, .58, .13), (-.14, .46, .13)], 6), [(0, .022), (1, .034)], 'gold', n=6, bone=a); s.fx('notes', (.0, .5, .16), n=3, spread=.3, rise=.5, size=.12)
        for k in range(3):
            w = s.joint('Wave%d' % k, (0, -.40 - .16 * k, .1)); s.move(w, 3.6 - .4 * k, None, .5 * k, x=[0, .07, 0, -.07]); O = [(-.70, -.30), (.70, -.30)] + [(.70 - 1.40 * t / 14, .055 * (1 if t % 2 else -.4)) for t in range(15)]; layers(s, O, [(0, .082), (0, .100 + .020 * k)], ('cloth2', 'accent', 'cloth')[k], (0, -.34 - .15 * k, 0), bone=w)
    elif i == 2:
        s.paint('td', 'velvet', C('#7ab04a')); s.paint('tb', 'velvet', C('#e8e0a0')); a = s.joint('Toad', (0, -.50, .1)); s.move(a, 3.6, None, tall=[1, 1.05, 1, .97]); layers(s, loop([(-.44, -.30), (.44, -.30), (.52, -.02), (.34, .22), (0, .28), (-.34, .22), (-.52, -.02)], 2), [(0, .082), (.03, .15)], 'td', (0, -.42, 0), crown=.05, bone=a); layers(s, sized(oval(1, 1, 14), .28, .20), [(0, .150), (.02, .172)], 'tb', (0, -.52, .02), crown=.02, bone=a)
        for q in (-1, 1):
            ball(s, (q * .22, -.16, .17), .105, 'td', n=9, k=5, bone=a); ball(s, (q * .22, -.15, .235), (.066, .066, .040), 'glow', n=8, k=5, bone=a); ball(s, (q * .22, -.15, .272), (.050, .014, .012), 'ink', n=6, k=4, bone=a)
        s.tube([(-.24, -.36, .19), (0, -.40, .205), (.24, -.36, .19)], .012, 'ink', n=4, bone=a); c = s.joint('Crown', (0, .22, .15)); s.move(c, 3.6, None, y=[0, .10, .16, .04, 0], rz=[0, 7, -5, 3, 0]); layers(s, sized(CROWN, .28, .20), [(.01, .11), (0, .13), (.01, .16)], 'gold', (0, .24, 0), bone=c); [ball(s, (x, .40 if x == 0 else .345, .15), .030, 'gem', n=6, k=4, bone=c) for x in (-.27, 0, .27)]; s.fx('glints', (0, .3, .2), n=4, spread=.3, rise=.4); [layers(s, sized(star(1, .4, 8), .10), [(0, .082), (.004, .098)], 'gold', (x, y, 0)) for x, y in ((-.50, .84), (.50, .84), (-.54, .50), (.54, .50), (0, .90))]
    else:
        s.paint('dr', 'scales', C('#4a9a7a'), color2=C('#b8e890')); a = s.joint('Dragon', (0, -.4, .1)); breathe(s, a, 4.6, .05); s.tube(bend([(-.54, -.56, .12), (0, -.66, .14), (.44, -.46, .14), (.36, -.12, .14), (-.06, -.08, .14), (-.34, -.24, .15)], 9), [(0, .02), (.3, .10), (.7, .13), (.92, .085), (1, .09)], 'dr', n=8, bone=a, crease=80, flat=(1, .6)); ball(s, (-.42, -.27, .17), (.135, .09, .07), 'dr', n=10, k=6, bone=a); s.tube([(-.46, -.25, .235), (-.42, -.265, .240), (-.38, -.25, .235)], .008, 'ink', n=3, bone=a); [s.tube([(-.36 + .06 * q, -.20, .17), (-.29 + .07 * q, -.08, .17)], [(0, .024), (1, .002)], 'gold', n=4, bone=a) for q in (0, 1)]; layers(s, sized(MOON, .22), [(.01, .082), (0, .10), (.02, .12)], 'glow', (.30, .62, 0), (0, 0, -18)); [layers(s, sized(star(1, .4), q), [(0, .082), (.004, .098)], 'gold', (x, y, 0)) for x, y, q in ((-.46, .82, .06), (-.16, .56, .045), (-.52, .38, .04), (.02, .90, .04), (.56, .28, .045))]; s.fx('zzz', (-.40, -.10, .2), n=3, size=.14, rise=.6)


# ------------------------------------------------------------------ games
@prop('Hall', n=2, solid=.9)
def WishSlot(s, i):
    """Pull the lever and wish: 1.3 m wide, 2.3 high. 0 a frog with three reels for a belly, 1 a genie's jar with three reels in its glass."""
    (FERN, SAGA)[i].on(s); s.paint('reel', 'paper', C('#fff8e4')); s.paint('body', 'glaze', C(('#5ab84a', '#8a4ad0')[i])); s.paint('body2', 'glaze', C(('#e8f0a0', '#ffc850')[i])); s.paint('r0', 'glaze', C('#e8404a')); s.paint('r1', 'glaze', C('#3a7ad8')); s.paint('r2', 'glaze', C('#ffb830')); s.paint('hole', 'plain', C('#1a1420')); s.paint('bulb', 'glow', C('#ffe890'), hot=C('#ffffff')); y = 1.12
    if i == 0:
        turned(s, [(.50, 0), (.54, .04), (.52, .12), (.44, .16), (0, .16)], 'gold', n=18); ball(s, (0, .86, -.04), (.60, .74, .44), 'body', n=16, k=9); ball(s, (0, .84, .10), (.47, .58, .33), 'body2', n=14, k=8); b = s.joint('Head', (0, 1.52, 0)); s.move(b, 3.8, None, tall=[1, 1.04, 1, .98], rz=[0, 2, 0, -2]); ball(s, (0, 1.66, 0), (.52, .28, .40), 'body', n=15, k=8, bone=b); s.tube(bend([(-.40, 1.62, .27), (0, 1.55, .41), (.40, 1.62, .27)], 6), .016, 'ink', n=4, bone=b)
        for q in (-1, 1):
            ball(s, (q * .27, 1.90, .06), .155, 'body', n=11, k=6, bone=b); s.tube([(q * .46, .56, .0), (q * .72, .34, .16), (q * .56, .075, .30)], [.20, .13, .08], 'body', n=8); [ball(s, (q * (.44 + .10 * t), .034, .40 + .05 * (t == 1)), (.048, .035, .085), 'body', n=7, k=4) for t in range(3)]
        with s.at((0, 0, 0), bone=b):
            eyes(s, (0, 1.93, .15), .54, .098, '#e8b030', 'body', parent='Head', every=3.4)
        layers(s, sized(CROWN, .20, .14), [(.01, -.03), (0, 0), (.01, .03)], 'gold', (0, 2.02, .02), bone=b)
    else:
        turned(s, [(.34, 0), (.40, .04), (.38, .12), (.26, .20), (.30, .28), (.56, .56), (.64, .92), (.60, 1.26), (.40, 1.50), (.27, 1.58), (.27, 1.66), (.34, 1.70), (.32, 1.76), (.20, 1.76)], 'body', n=18, crease=50); [s.ringtube((0, h, 0), r, .026, 'body2', n=18, k=4, rot=(90, 0, 0)) for h, r in ((.20, .275), (.60, .575), (1.50, .41), (1.70, .33))]; g = s.joint('Genie', (0, 1.72, 0)); s.move(g, 4.0, None, y=[0, .07, 0, -.03], rz=[0, 5, 0, -5]); s.paint('gen', 'velvet', C('#7ad0ff')); s.tube(bend([(0, 1.60, 0), (.06, 1.86, 0), (-.04, 2.06, 0), (0, 2.22, 0)], 6), [(0, .07), (.5, .13), (1, .15)], 'gen', n=9, bone=g, crease=80); ball(s, (0, 2.33, .01), (.145, .150, .135), 'gen', n=11, k=7, bone=g); s.tube([(0, 2.50, 0), (.02, 2.62, -.03), (-.03, 2.74, -.06)], [.035, .045, .008], 'ink', n=6, bone=g); [ball(s, (q * .05, 2.41, .125), .020, 'ink', n=6, k=4, bone=g) for q in (-1, 1)]; s.tube([(-.05, 2.335, .128), (0, 2.315, .138), (.05, 2.335, .128)], .009, 'ink', n=4, bone=g); [s.tube([(q * .12, 2.18, 0), (q * .27, 2.06, .08), (q * .08, 2.08, .17)], [.048, .040, .036], 'gen', n=6, bone=g) for q in (-1, 1)]; [s.ringtube((q * .20, 2.075, .125), .044, .014, 'gold', n=9, k=4, rot=(0, 60 * q, 0), bone=g) for q in (-1, 1)]
    zf = .42 if i == 0 else .64                          # the window, and the reels in it
    layers(s, oval(.40, .20, 16, power=8), [(0, -.12), (0, -.01), (.03, .02)], 'gold', (0, y, zf)); layers(s, oval(.35, .155, 16, power=8), [(0, .018), (.004, .024)], 'hole', (0, y, zf))
    for k in range(3):
        x = (k - 1) * .225; w = s.joint('Reel%d' % k, (x, y, zf - .06)); s.move(w, 6.0, 2.6 + .7 * k, rx=[0, 720 + 360 * k]); turned(s, [(.112, -.095), (.118, -.088), (.118, .088), (.112, .095)], 'reel', (x, y, zf - .06), (0, 0, 90), n=10, bone=w)
        for m in range(5):
            a = TAU * m / 5
            with s.at((x, y, zf - .06), (math.degrees(a), 0, 0), bone=w):
                layers(s, sized((HEART, star(1, .45), DIAMOND, MOON, CLUB)[(m + k * 2) % 5], .058), [(0, -.034), (.004, .008)], 'r%d' % ((m + k) % 3), (0, 0, .116))
    [ball(s, (x, y + .245, zf + .0), .026, 'bulb', n=6, k=4) for x in np.linspace(-.34, .34, 6)] if i == 0 else [ball(s, (x, y + .235, zf - .02), .026, 'bulb', n=6, k=4) for x in np.linspace(-.30, .30, 5)]; [s.tube([(x, y + .19, zf - .03), (x, y + .240, zf - .005)], .012, 'gold', n=4) for x in (np.linspace(-.34, .34, 6) if i == 0 else np.linspace(-.30, .30, 5))]
    layers(s, oval(.26, .10, 14, power=4), [(0, -.12), (0, .0), (.02, .03)], 'gold', (0, y - .44, zf - (.0 if i == 0 else .04))); layers(s, oval(.20, .060, 12, power=4), [(0, .028), (.002, .034)], 'hole', (0, y - .44, zf - (.0 if i == 0 else .04))); s.sheet(lambda u, v: np.array([(u - .5) * .44, y - .52 - .02 * math.sin(v * 3), zf - (.0 if i == 0 else .04) + .02 + .13 * v]), 4, 3, .02, 'gold', crease=60)
    L = s.joint('Lever', (.62, y - .02, .0)); s.move(L, 6.0, 1.3, rx=[0, 58, 62, 10, -4, 0]); s.tube([(.46, y - .02, 0), (.68, y - .02, 0)], .050, 'gold', n=7); s.tube([(.66, y - .02, 0), (.70, y + .46, -.02)], [.024, .018], 'steel', n=6, bone=L); ball(s, (.70, y + .50, -.02), .062, 'r0', n=9, k=6, bone=L)
    s.fx('coins', (0, y - .46, zf + .14), n=4, spread=.2, rise=.4); s.fx('sparkle', (0, y + .24, zf + .05), n=5, spread=.42, rise=.1, size=.12)


@prop('Hall', solid=.6)
def TortoiseTable(s):
    """A card table that deals: the green baize is laid on the back of a tortoise, 2.6 across, and he looks at everybody's hand."""
    INK = FERN; INK.on(s); s.paint('tort', 'scales', C('#a8a05a'), color2=C('#e0d890')); s.paint('shell', 'glaze', C('#8a5a30')); s.paint('shell2', 'glaze', C('#c88a48')); s.paint('baize', 'velvet', C('#2f8a50')); s.paint('card', 'paper', C('#fff8ea')); s.paint('cb', 'velvet', C('#c83a4a')); [s.paint('ch%d' % k, 'glaze', C(c)) for k, c in enumerate(('#e8404a', '#3a7ad8', '#ffc040', '#f4f0e8'))]
    n = 20; E = lambda r, y, k=1.0: [(math.cos(a) * r, y, math.sin(a) * r * k) for a in np.linspace(0, TAU, n + 1)[:-1]]; s.rings([E(.70, .30), E(1.06, .40), E(1.20, .56), E(1.16, .70)], ['shell2', 'shell', 'shell'], cap0=True, cap1=False, crease=30); s.rings([E(1.16, .70), E(1.26, .715), E(1.28, .765), E(1.22, .80), E(1.12, .795), E(1.115, .765)], 'woodt', cap0=False, cap1=False, crease=40); s.rings([E(1.13, .775), E(1.13, .778)], 'baize', cap0=False, cap1='baize')
    [s.tube([(math.cos(a) * 1.06, .41, math.sin(a) * 1.06), (math.cos(a) * 1.215, .56, math.sin(a) * 1.215), (math.cos(a) * 1.17, .69, math.sin(a) * 1.17)], .022, 'shell2', n=4) for a in np.linspace(.2, TAU + .2, 11)[:-1]]
    for q in (-1, 1):
        for g in (-1, 1):
            p = np.array([q * .72, 0, g * .62]); s.tube([p * [.72, 0, .72] + [0, .40, 0], p + [0, .30, 0], p * [1.10, 0, 1.10] + [0, .13, 0], p * [1.14, 0, 1.14]], [.24, .21, .17, .20], 'tort', n=9, crease=80); [ball(s, p * [1.14, 0, 1.14] + [q * .16 * math.cos(t), .035, g * .16 * math.sin(t)], (.042, .036, .042), 'woodt', n=6, k=4) for t in (.3, .8, 1.3)]
    t = s.joint('Tail', (0, .38, -1.02)); s.move(t, 2.4, None, ry=[0, 16, 0, -16]); s.tube([(0, .40, -.92), (0, .36, -1.18), (0, .28, -1.34)], [(0, .10), (1, .008)], 'tort', n=7, bone=t)
    h = s.joint('Neck', (0, .46, 1.02)); s.move(h, 7.0, None, ry=[0, 26, 26, -4, -28, -28, 0], y=[0, .05, .05, 0, .06, .06, 0]); s.tube(bend([(0, .44, .88), (0, .50, 1.18), (0, .74, 1.38), (0, .96, 1.44)], 6), [(0, .17), (.6, .115), (1, .12)], 'tort', n=9, bone=h, crease=80); ball(s, (0, 1.06, 1.49), (.165, .140, .195), 'tort', n=12, k=7, bone=h); s.tube([(-.10, 1.01, 1.63), (0, .990, 1.685), (.10, 1.01, 1.63)], .010, 'ink', n=4, bone=h); [s.ringtube((q * .082, 1.115, 1.625), .066, .010, 'gold', n=12, k=4, rot=(0, q * 14, 0), bone=h) for q in (-1, 1)]; s.tube([(-.020, 1.12, 1.645), (.020, 1.12, 1.645)], .008, 'gold', n=3, bone=h)
    with s.at((0, 0, 0), bone=h):
        eyes(s, (0, 1.115, 1.595), .164, .044, '#5a8a3a', 'tort', parent='Neck', every=5.0, sleepy=.35, tilt=10)
    s.paint('visor', 'glaze', C('#3ac080')); turned(s, [(.150, 1.165), (.165, 1.175), (.150, 1.205)], 'visor', (0, 0, 1.46), n=12, bone=h); layers(s, [(-.15, 0), (.15, 0), (.13, .12), (.06, .18), (-.06, .18), (-.13, .12)], [(0, 0), (0, .010)], 'visor', (0, 1.180, 1.555), (78, 0, 0), bone=h)
    for k, a in enumerate((.35, 1.5, 2.75, 3.9, 5.1)):   # five hands, and what's been bet
        c = np.array([math.cos(a) * .82, .7785, math.sin(a) * .82]); [layers(s, sized(oval(1, 1, 8, power=9), .050, .072), [(0, 0), (0, .003 + .001 * m)], 'card' if (m + k) % 3 else 'cb', c + [math.cos(a + 1.57) * (m - 1) * .062, .0035 * m, math.sin(a + 1.57) * (m - 1) * .062], (-90, math.degrees(-a) - 90 + 12 * (1 - m), 0)) for m in range(3)]; d = np.array([math.cos(a + .30) * .60, .778, math.sin(a + .30) * .60]); [turned(s, [(.034, .013 * m), (.036, .013 * m + .002), (.036, .013 * m + .011), (0, .013 * m + .013)], 'ch%d' % ((k + m) % 4), d, n=9) for m in range(2 + k % 3)]
    p = s.joint('Pack', (0, .80, 0)); s.move(p, 5.0, 2.2, ry=[0, 0, 180, 360, 540, 720, 720]); block(s, (0, .808, 0), (.115, .055, .165), 'cb', .006, bone=p); layers(s, sized(star(1, .5, 8), .036), [(0, 0), (.002, .003)], 'gold', (0, .8362, 0), (-90, 0, 0), bone=p); s.fx('hearts', (0, 1.0, 0), n=2, spread=.3, size=.09); s.fx('sparkle', (0, .95, 0), n=4, spread=.5, rise=.2)


@prop('Hall', fix='wall', ground=None)
def DartOwl(s):
    """The dart board, 1 m across, its middle at the origin and its back at z 0: it's an owl's stomach. She keeps the scores on the inside of her wings, and shuts her eyes when it's close."""
    READ.on(s); fur(s, 'owl', '#8a5a3a', freq=7.); s.paint('owl2', 'velvet', C('#c89058'), motif='feather', motif_size=.12, motif_color='#8a5a3a'); s.paint('slate', 'plain', C('#2c3a40'), brush=.2); s.paint('chalk', 'plain', C('#f4f0e4')); s.paint('beak', 'glaze', C('#f0a030')); s.paint('dr', 'velvet', C('#c83a3a')); s.paint('dc', 'velvet', C('#f4e8cc')); s.paint('dg', 'velvet', C('#2f7a50'))
    body = loop([(-.62, -.52), (0, -.74), (.62, -.52), (.72, 0), (.64, .52), (.50, 1.02), (.60, 1.34), (.26, 1.16), (0, 1.12), (-.26, 1.16), (-.60, 1.34), (-.50, 1.02), (-.64, .52), (-.72, 0)], 2); layers(s, body, [(0, 0), (0, .05), (.03, .08)], 'owl')
    with fully(s):
        s.rings([[(q * math.cos(a), q * math.sin(a), z) for a in np.linspace(0, TAU, 21)[:-1]] for z, q in ((.05, .60), (.09, .60), (.10, .52))], 'woodt', cap0=False, cap1='dc', crease=20)
        for q, m in ((.50, 'dr'), (.40, 'dc'), (.30, 'dg'), (.20, 'dc'), (.11, 'dr'), (.045, 'gold')):
            s.rings([[(q * math.cos(a), q * math.sin(a), z) for a in np.linspace(0, TAU, 21)[:-1]] for z in (.09, .11 + (.5 - q) * .03)], m, cap0=False, crease=20)
    [s.tube([(.11 * math.cos(a), .11 * math.sin(a), .125), (.5 * math.cos(a), .5 * math.sin(a), .115)], .006, 'gold', n=3) for a in np.linspace(0, TAU, 11)[:-1]]
    for q in (-1, 1):                                    # her face, over it
        layers(s, sized(oval(1, 1, 14), .235), [(0, .07), (.03, .115)], 'owl2', (q * .215, .86, 0)); w = s.joint('Wing%d' % (q > 0), (q * .66, .3, .05)); s.move(w, 5.0, None, .2 * q, ry=[0, 5 * q, 0, -3 * q]); O = [(q * .66, .66), (q * 1.30, .56), (q * 1.36, .10), (q * 1.26, -.34), (q * 1.10, -.60), (q * .98, -.40), (q * .84, -.62), (q * .70, -.44)]; layers(s, O if q < 0 else O[::-1], [(0, .015), (0, .045), (.02, .065)], 'owl2', bone=w); board(s, [(q * .76, -.20), (q * 1.24, -.16), (q * 1.24, .48), (q * .76, .50)][::q], .012, 'slate', (0, 0, .068), bone=w); [s.tube([(q * (.82 + .055 * m), y, .078), (q * (.82 + .055 * m) + .012, y + .11, .078)], .008, 'chalk', n=3, bone=w) for y in (.30, .12, -.08) for m in range(4 if y != .12 else 3)]; s.tube([(q * .80, .33, .080), (q * 1.02, .39, .080)], .008, 'chalk', n=3, bone=w)
    eyes(s, (0, .87, .125), .43, .125, '#ffb830', 'owl', every=3.6); s.tube([(0, .82, .10), (0, .74, .17), (0, .64, .13)], [.060, .050, .006], 'beak', n=6); [blade(s, (q * .30, 1.10, .06), (q * .56, 1.40, .10), .14, 'owl2', .1, None, 3) for q in (-1, 1)]
    for q in (-1, 1):                                    # her feet hold the darts
        s.tube([(q * .20, -.62, .06), (q * .20, -.74, .12)], .030, 'beak', n=5); [s.tube([(q * .20, -.74, .12), (q * .20 + t * .07, -.79, .19)], [.024, .010], 'beak', n=5) for t in (-1, 0, 1)]; [s.tube([(q * .20 + t * .05, -.60 - .02 * (t == 0), .165), (q * .20 + t * .05, -.90, .165)], [.012, .004], ('gold', 'steel')[q > 0], n=4) for t in (-.5, .5)]
    s.fx('feathers', (0, .9, .2), n=2, spread=.5, rise=1.0); s.fx('halo', (0, 0, .2), size=1.5, alpha=.16, colour='#ffe0a0')


# ------------------------------------------------------------------ the middle of the welcome hall
@prop('Hall', solid=.8)
def TurtleCastle(s):
    """The oldest story there is about Starfall: that it's on somebody's back. A sea turtle in stone and bronze, 4 m long, with all of the castle on her shell, lamps lit. She's swimming."""
    SEA.on(s); s.paint('tur', 'gilt', C('#6ac0a8'), deep=(.12, .36, .36)); s.paint('shl', 'glaze', C('#3a7a8a')); s.paint('shl2', 'glaze', C('#e8c070')); s.paint('wall', 'plain', C('#f0dcd8'), brush=.2); s.paint('roof', 'glaze', C('#7a4ad8')); s.paint('roof2', 'glaze', C('#d8508a')); s.paint('win', 'glow', C('#ffe08a'), hot=C('#ffffff')); s.paint('bloss', 'leaves', C('#ff9ac8'), color2=C('#ffd8ea'), size=.14, wide=.85); s.paint('wave', 'glaze', C('#5ab0d8'))
    turned(s, [(1.50, 0), (1.56, .05), (1.50, .14), (1.10, .20), (.70, .44), (.60, .62), (.78, .74), (0, .78)], 'stone', n=22, crease=30); [s.tube(bend([(math.cos(a) * 1.30, .15, math.sin(a) * 1.30), (math.cos(a + .25) * 1.02, .42, math.sin(a + .25) * 1.02), (math.cos(a + .55) * .90, .78, math.sin(a + .55) * .90), (math.cos(a + .75) * 1.02, .92, math.sin(a + .75) * 1.02), (math.cos(a + .84) * .94, .84, math.sin(a + .84) * .94)], 6), [(0, .09), (.6, .075), (1, .02)], 'wave', n=6) for a in np.linspace(0, TAU, 8)[:-1]]
    T = s.joint('Turtle', (0, .95, 0)); s.move(T, 7.0, None, y=[0, .06, 0, -.04, 0], rx=[0, 2.5, 0, -2.5, 0], rz=[1.5, 0, -1.5, 0, 1.5]); n = 18; E = lambda r, y, k=1.18: [(math.sin(a) * r, y, math.cos(a) * r * k) for a in np.linspace(0, TAU, n + 1)[:-1]]
    s.rings([E(.40, .74), E(1.00, .90), E(1.18, 1.02), E(1.10, 1.16), E(.86, 1.34), E(.62, 1.42)], ['shl2', 'shl2', 'shl', 'shl', 'shl'], cap0=True, cap1=True, bone=T, crease=34); s.tube(E(1.19, 1.04) + E(1.19, 1.04)[:2], .045, 'shl2', n=5, bone=T, cap0=False, cap1=False); [s.tube([(math.sin(a) * 1.15, 1.10, math.cos(a) * 1.15 * 1.18), (math.sin(a) * .88, 1.345, math.cos(a) * .88 * 1.18), (math.sin(a) * .62, 1.43, math.cos(a) * .62 * 1.18)], .026, 'shl2', n=4, bone=T) for a in np.linspace(.35, TAU + .35, 10)[:-1]]
    for q in (-1, 1):
        f = s.joint('Flip%d' % (q > 0), (q * .86, .98, .78), 'Turtle'); s.move(f, 7.0, None, rz=[0, 14 * q, 4 * q, -16 * q, 0], ry=[0, -8 * q, 0, 8 * q, 0]); s.tube(bend([(q * .74, .98, .72), (q * 1.34, 1.06, .96), (q * 1.86, .94, .70), (q * 2.10, .78, .22)], 7), [(0, .17), (.3, .25), (.7, .20), (1, .03)], 'tur', n=8, flat=(1, .26), bone=f, crease=70); g = s.joint('Paddle%d' % (q > 0), (q * .70, .96, -.98), 'Turtle'); s.move(g, 7.0, None, .8, rz=[0, -9 * q, 0, 9 * q, 0]); s.tube([(q * .62, .96, -.94), (q * 1.04, .94, -1.30), (q * 1.20, .86, -1.66)], [.13, .20, .04], 'tur', n=7, flat=(1, .28), bone=g, crease=70)
    s.tube([(0, .96, -1.30), (0, .94, -1.62)], [(0, .10), (1, .01)], 'tur', n=6, bone=T); h = s.joint('Head', (0, 1.04, 1.28), 'Turtle'); s.look(h, 7, 36, 18); s.move(h, 7.0, None, rx=[0, -5, 0, 5, 0], ry=[0, 7, 0, -7, 0]); s.tube(bend([(0, 1.02, 1.16), (0, 1.08, 1.50), (0, 1.26, 1.74)], 5), [(0, .22), (1, .17)], 'tur', n=9, bone=h, crease=80); ball(s, (0, 1.36, 1.92), (.225, .195, .285), 'tur', n=13, k=8, bone=h); s.tube([(-.13, 1.29, 2.12), (0, 1.265, 2.20), (.13, 1.29, 2.12)], .013, 'ink', n=4, bone=h)
    with s.at((0, 0, 0), bone=h):
        eyes(s, (0, 1.43, 2.07), .27, .058, '#e8b030', 'tur', parent='Head', every=5.5, sleepy=.2, tilt=14)
    # the castle: a ring of roofs, eight towers, the keep, and the tree in the middle of it
    with s.at((0, 1.42, 0), scale=(1, 1, 1.10), bone=T):
        turned(s, [(.74, -.06), (.74, .10), (.70, .13), (0, .13)], 'wall', n=16, crease=20); m = 16; w0, w1 = .70, .50
        for k in range(m):
            a = TAU * (k + .5) / m; c, d = math.cos(a), math.sin(a); H_ = .30 + .06 * (k % 3 == 0)
            with s.at((c * .60, .12, d * .60), (0, -math.degrees(a) + 90, 0)):
                block(s, (0, H_ / 2, 0), (.245, H_, .19), 'wall', 0); s.mesh([(-.135, H_, -.115), (.135, H_, -.115), (.135, H_, .115), (-.135, H_, .115), (-.135, H_ + .13, 0), (.135, H_ + .13, 0)], [(3, 2, 5, 4), (1, 0, 4, 5), (0, 3, 4), (2, 1, 5)], 'roof' if k % 2 else 'roof2', crease=20); [block(s, (x, H_ * y, .097), (.045, .062, .010), 'win', 0) for x in (-.065, .065) for y in (.34, .72)]
            if k % 2 == 0:
                p = np.array([math.cos(a + TAU / m / 2) * .70, 0, math.sin(a + TAU / m / 2) * .70]); hh = .62 + .16 * (k % 4 == 0); turned(s, [(.075, .06), (.068, hh), (.092, hh + .02), (.092, hh + .05)], 'wall', p, n=8, crease=30); turned(s, [(.112, hh + .04), (.06, hh + .17), (0, hh + .34)], 'roof' if k % 4 else 'roof2', p, n=8, crease=30, cap0=True); [ball(s, p * [1.10, 1, 1.10] + [0, hh - .10, 0], .020, 'win', n=5, k=3)]
        turned(s, [(.40, .125), (.39, .15), (0, .16)], 'leafy', n=14); s.tube(bend([(0, .14, 0), (.03, .40, .01), (-.02, .66, 0)], 5), [(0, .10), (.4, .055), (1, .06)], 'woody', n=7); r = np.random.default_rng(3); [ball(s, (math.cos(a) * q, y, math.sin(a) * q), (R_, R_ * .62, R_), 'bloss', n=9, k=5) for a, q, y, R_ in ((0, 0, .98, .26), (.4, .24, .78, .22), (1.7, .25, .82, .21), (3.0, .24, .76, .22), (4.3, .26, .80, .20), (5.4, .22, .74, .19))]
        k_ = np.array([0, 0, -.60]); turned(s, [(.13, .10), (.12, .92), (.155, .95), (.155, 1.02)], 'wall', k_, n=10, crease=30); turned(s, [(.18, 1.00), (.10, 1.22), (0, 1.52)], 'roof', k_, n=10, crease=30, cap0=True); [ball(s, k_ + [math.sin(t) * .118, y, math.cos(t) * .118], .022, 'win', n=5, k=3) for y in (.62, .80) for t in (.5, 2.0, 3.6, 5.1)]; fl = s.joint('Flag', k_ + [0, 1.62, 0], 'Turtle'); s.move(fl, 1.8, None, ry=[0, 22, 0, -22]); s.tube([k_ + [0, 1.46, 0], k_ + [0, 1.74, 0]], .008, 'gold', n=4); s.mesh([k_ + [0, 1.72, 0], k_ + [.17, 1.665, .02], k_ + [0, 1.61, 0]], [(0, 1, 2), (2, 1, 0)], 'accent', orient=False, bone=fl)
    s.fx('petals', (0, 2.6, 0), n=5, spread=.7, rise=1.0, size=.05); s.fx('bubbles', (0, 1.0, 1.9), n=4, spread=.5, rise=.9); s.fx('halo', (0, 2.0, 0), size=3.2, alpha=.20, colour='#ffd0a0'); s.fx('birds', (0, 3.1, 0), n=3, spread=.9, rise=.2, size=.10)
