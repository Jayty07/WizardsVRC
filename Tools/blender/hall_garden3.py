"""What goes about by itself round the castle: carpets on their rounds, small craft on the canal and the fish under them (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from hall_garden import petal
from hall_grotto import SEA
from hall_life import GROW
from hall_market import FAIR
from hall_stars import SKY
from hall_upper import CATS, FOX
from props import prop


def along(names, marks, axis=2):
    """Weights for a thing that bends along its length: marks[i] is where joint names[i] has it all; between two of them it's shared."""
    def w(p):
        t = float(p[axis]); i = 0
        while i < len(marks) - 2 and t > marks[i + 1]:
            i += 1
        u = min(1.0, max(0.0, (t - marks[i]) / (marks[i + 1] - marks[i]))); return [(names[i], 1 - u), (names[i + 1], u)] if 0 < u < 1 and names[i] != names[i + 1] else [(names[i + (u >= 1)], 1.0)]
    return w


# ------------------------------------------------------------------ over the roofs: 0 a cat asleep on hers 1 the parcel post 2 a tortoise who has somewhere to be
@prop('Hall', n=3, ground=None, shade=False, loose=True)
def FlyingCarpet(s, i):
    """A carpet on its rounds, rippling as it goes (2 x 3 m; it faces +z), and whoever's riding on it."""
    (CATS, FAIR, GROW)[i].on(s); w, l = .98, 1.48; C0 = (('#5a2a8a', '#8a4ac0', '#ffd070', '#ff9ac8'), ('#b0283a', '#d8503a', '#ffd070', '#4ac0b8'), ('#1f5a5a', '#2f8a7a', '#ffd070', '#ff9a5a'))[i]
    b = s.joint('Carpet', (0, 0, 0)); s.move(b, 3.0, None, y=[0, .035, 0, -.035], rz=[0, 2.5, 0, -2.5]); names = ['B2', 'B1', 'Carpet', 'Carpet', 'F1', 'F2']; marks = (-1.42, -1.10, -.80, .72, 1.06, 1.42)          # (it's held flat where somebody's sitting)
    for n, z, up, k, by in (('F1', .74, 'Carpet', 0, 12), ('F2', 1.14, 'F1', .35, 20), ('B1', -.82, 'Carpet', .75, 12), ('B2', -1.16, 'B1', 1.1, 22)):
        j = s.joint(n, (0, 0, z), up); s.move(j, 1.5, None, k, rx=[0, by, 0, -by])
    s.paint('pile', 'velvet', C('#ffffff')); s.sheet(lambda u, v: ((u - .5) * 2 * w, 0, (.5 - v) * 2 * l), 6, 16, .030, 'pile', edge='trim', bone=along(names, marks))

    def fn(x, z, T):
        d = np.minimum(w - np.abs(x), l - np.abs(z)); r = np.hypot(x, z * .8); a = np.arctan2(z * .8, x); m = np.where((np.sin(a * 8 + 3 * r) > .15)[:, None], C(C0[1]), C(C0[0])); m = np.where((np.abs(r - .62) < .05)[:, None], C(C0[2]), m); m = np.where((r < .30 + .06 * np.cos(a * 8))[:, None], C(C0[3]), m); m = np.where((r < .13)[:, None], C(C0[2]), m); k = (np.floor((x + z) / .105) % 2 == 0)
        m = np.where((d < .24)[:, None], np.where(k[:, None], C(C0[0]), C(C0[3])), m); m = np.where((d < .055)[:, None] | (np.abs(d - .24) < .022)[:, None], C(C0[2]), m); return m, wool(x, z)
    painted(s, 'pile', fn)
    for q in (-1, 1):
        for n, z in (('F2', l), ('B2', -l)):
            tassel(s, (q * (w - .03), 0, z * .985), .20, 'trim', 'Tas%d%s' % (q > 0, n), n)
    for n, z in (('F2', 1), ('B2', -1)):
        [s.tube([(x, 0, z * (l - .01)), (x + .01, -.03, z * (l + .10))], [.016, .009], 'trim', n=4, bone=n) for x in np.linspace(-w + .14, w - .14, 13)]
    s.fx('glints', (0, -.05, -1.3), 'B2', n=5, spread=.8, rise=-.4, colour=C0[2])
    if i == 0:                                                          # asleep in the sun on a cushion of her own
        fur(s, 'kit', '#f0a04a'); fur(s, 'kitw', '#fff4e4')
        with s.at((0, .015, -.05), bone='Carpet'):
            pillow(s, (0, .075, 0), (.86, .17, .72), 'accent', pipe='trim')
        c = s.joint('Cat', (0, .16, -.05), 'Carpet'); breathe(s, c, 3.6, .04); s.tube(bend([(-.22, .20, -.12), (-.02, .24, -.20), (.20, .23, -.12), (.26, .22, .06), (.12, .21, .16)], 14), [(0, .10), (.3, .155), (.7, .145), (1, .10)], 'kit', n=12, crease=80, bone=c); h = head(s, (.02, .22, .13), .125, 'kit', 'kitw', 'point', parent='Cat', sleepy=1.0, face=-24)
        t = s.joint('Tail', (-.24, .18, -.10), 'Cat'); s.move(t, 5.2, None, ry=[0, 14, 0, -6]); s.tube(bend([(-.22, .19, -.12), (-.34, .17, .04), (-.22, .165, .22), (-.02, .165, .27)], 10), [(0, .055), (.8, .05), (1, .028)], 'kit', n=8, crease=80, bone=t); s.fx('zzz', (.08, .46, .16), 'Cat', size=.16)
        s.tube([(-.62, .01, .60), (-.62, .34, .60)], [.045, .02], 'gold', n=8, bone='Carpet'); turned(s, [(.05, .34), (.085, .37), (.10, .46), (.075, .55), (.03, .60), (0, .63)], 'glow', (-.62, 0, .60), n=10, bone='Carpet'); turned(s, [(.09, .36), (.075, .335), (.03, .33)], 'gold', (-.62, 0, .60), n=10, bone='Carpet'); s.fx('halo', (-.62, .47, .60), 'Carpet', size=1.6, alpha=.45)
    elif i == 1:                                                        # post for the whole of the east wing, and the mouse who's late with it
        fur(s, 'mou', '#b8a8b8'); s.paint('ear', 'velvet', C('#ffc0c8'))
        for k, (x, y, z, a, sx, sy, sz, m) in enumerate(((-.30, .015, -.50, 8, .62, .38, .50, 'clothA'), (.38, .015, -.42, -12, .50, .30, .56, 'clothB'), (-.22, .395, -.50, -14, .46, .26, .38, 'clothC'), (.36, .315, -.40, 16, .34, .22, .36, 'clothD'), (-.20, .655, -.50, 24, .26, .18, .24, 'clothB'))):
            s.paint(m, 'velvet', C({'clothA': '#d8a86a', 'clothB': '#6ab0d8', 'clothC': '#f0d090', 'clothD': '#e88aa0'}[m]))
            with s.at((x, y, z), (0, a, 0), bone='Carpet'):
                block(s, (0, sy / 2, 0), (sx, sy, sz), m, .018); block(s, (0, sy / 2, 0), (.045, sy + .008, sz + .008), 'red', .004); block(s, (0, sy / 2, 0), (sx + .008, sy + .008, .045), 'red', .004); [ball(s, (q * .06, sy + .022, 0), (.06, .03, .035), 'red', n=8, k=5) for q in (-1, 1)]
        m = s.joint('Mouse', (0, .02, .62), 'Carpet'); s.move(m, 1.5, None, .2, rx=[2, 5, 2, 0]); turned(s, [(.10, .015), (.15, .06), (.15, .16), (.10, .28), (.05, .33)], 'mou', (0, 0, .62), n=12, bone=m, crease=80); turned(s, [(.152, .10), (.158, .13), (.135, .22), (.12, .24)], 'accent', (0, 0, .62), n=12, bone=m); h = head(s, (0, .31, .64), .105, 'mou', 'ear', 'round', parent='Mouse', ear=1.5); s.belt((0, .425, .645), .118, .112, .030, .008, 'darkx', n=12, bone=h); [(turned(s, [(.034, 0), (.036, .018), (.028, .024)], 'gold', (q * .042, .428, .735), (78, 0, 0), n=9, bone=h), ball(s, (q * .042, .430, .755), (.026, .026, .008), 'pane', n=8, k=4, bone=h)) for q in (-1, 1)]
        f = s.joint('Scarf', (0, .30, .55), 'Mouse'); s.move(f, .7, None, rx=[0, 16, 0, -12], ry=[8, 0, -8, 0]); s.belt((0, .305, .63), .085, .085, .05, .012, 'red', n=10, bone=m); s.sheet(lambda u, v: ((u - .5) * .09, .305 + .04 * math.sin(v * 5), .56 - .42 * v), 2, 6, .012, 'red', bone=f); [s.tube([(q * .11, .22, .64), (q * .19, .17, .76), (q * .17, .07, .90)], [.026, .024, .022], 'mou', n=6, bone='Mouse') for q in (-1, 1)]; [s.tube(bend([(q * .17, .07, .90), (q * .24, .05, 1.0), (q * .42, .005, 1.12)], 6), .010, 'rope', n=4, bone=along(names, marks)) for q in (-1, 1)]; s.fx('pages', (0, .8, -1.2), 'Carpet', n=3, spread=.5, rise=.2)
    else:                                                               # a tortoise in goggles, with tea
        s.paint('tor', 'velvet', C('#8ab84a')); s.paint('shel', 'glaze', C('#7a4a2a'), motif='dots', motif_size=.16, motif_color='#c8904a', motif_w=.30); t = s.joint('Tort', (0, .02, -.12), 'Carpet'); breathe(s, t, 5.0, .02); turned(s, [(.36, .10), (.40, .15), (.37, .26), (.27, .38), (.13, .455), (0, .475)], 'shel', (0, 0, -.12), n=16, bone=t, crease=60); s.belt((0, .135, -.12), .405, .405, .07, .02, 'gold', n=18, bone=t); [ball(s, (q * .30, .09, -.12 + e * .26), (.10, .085, .13), 'tor', n=9, k=6, bone='Carpet') for q in (-1, 1) for e in (-1, 1)]
        h = s.joint('Head', (0, .20, .24), 'Tort'); s.look(h, 9.0, 40, 16); s.move(h, 5.0, None, rx=[0, -5, 0, 4]); s.tube([(0, .16, .20), (0, .26, .40), (0, .36, .50)], [.09, .075, .085], 'tor', n=9, crease=80, bone=h); ball(s, (0, .41, .54), (.12, .105, .13), 'tor', n=12, k=7, bone=h); s.tube(bend([(-.05, .375, .645), (0, .355, .668), (.05, .375, .645)], 5), .006, 'ink', n=4, bone=h)
        turned(s, [(.128, .455), (.132, .47), (.12, .53), (.06, .575), (0, .58)], 'darkx', (0, 0, .53), n=12, bone=h); [ball(s, (q * .055, .505, .635), (.036, .036, .020), 'pane', n=9, k=5, bone=h) for q in (-1, 1)]; s.belt((0, .50, .53), .130, .128, .022, .006, 'gold', n=12, bone=h)
        with s.at(bone=h):
            eyes(s, (0, .43, .645), .11, .030, '#3a2a1a', 'tor', parent='Head', name='TLid')
        with s.at((.58, .010, .30), (0, -30, 0), bone='Carpet'):
            turned(s, [(.20, 0), (.21, .02), (.05, .04), (.045, .13), (.21, .15), (.215, .17), (0, .172)], 'woodx', n=14); turned(s, [(.05, .172), (.085, .19), (.095, .24), (.07, .29), (.03, .30)], 'accent', (-.06, 0, 0), n=12); ball(s, (-.06, .315, 0), .018, 'gold', n=6, k=4); s.tube([(.02, .22, 0), (.075, .245, 0), (.085, .285, 0)], [.018, .013, .011], 'accent', n=6); s.ringtube((-.152, .24, 0), .038, .009, 'accent', n=9, k=5, arc=200, rot=(0, 0, 80)); turned(s, [(.022, .172), (.042, .20), (.046, .225)], 'china', (.10, 0, .08), n=9); s.fx('steam', (.09, .30, 0), n=3, size=.10, rise=.3)
        for q in (-1, 1):
            s.tube([(q * .66, .005, .66), (q * .66, .50, .66)], [.020, .014], 'gold', n=6, bone='Carpet'); f = s.joint('Pen%d' % (q > 0), (q * .66, .48, .66), 'Carpet'); s.move(f, 1.1, None, .2 * q, ry=[q * 4, 14, -q * 4, -14]); s.mesh([(q * .66, .49, .66), (q * .66, .31, .66), (q * .66, .40, .31)], [(0, 1, 2), (2, 1, 0)], 'red' if q > 0 else 'accent', orient=False, bone=f)


# ------------------------------------------------------------------ on the canal: 0 folded from the Gazette 1 a walnut and its captain 2 a tin tug 3 a swan 4 a duck that's wound up
@prop('Hall', n=5, ground=None, shade=False, loose=True)
def CanalBoat(s, i):
    """Something small that somebody's set going on the canal (60 cm to a metre long; the water's at y 0; it faces +z)."""
    (FAIR, GROW, SEA, SKY, FAIR)[i].on(s); b = s.joint('Hull', (0, 0, 0)); s.move(b, 2.6, None, rz=[0, 5, 0, -5], rx=[0, 0, 3, 0, -3]); s.fx('ring', (0, .012, 0), n=2, size=1.3, life=3.0, alpha=.5)
    if i == 0:
        s.paint('news', 'paper', C('#f4ecd8'), lines=14); P = lambda x, y, z: (x, y, z); H = .20; [s.mesh([P(q * .15, -.05, -.10), P(q * .15, -.05, .10), P(q * .21, H, .20), P(q * .02, H + .10, .46), P(0, -.05, .26), P(q * .21, H, -.20), P(q * .02, H + .10, -.46), P(0, -.05, -.26)], [(1, 4, 3, 2), (0, 1, 2, 5), (7, 0, 5, 6)], 'news', orient=False, bone=b) for q in (-1, 1)]; [s.mesh([P(q * .145, -.045, -.10), P(q * .145, -.045, .10), P(q * .200, H, .20), P(q * .015, H + .095, .45), P(0, -.045, .25), P(q * .200, H, -.20), P(q * .015, H + .095, -.45), P(0, -.045, -.25)], [(2, 3, 4, 1), (5, 2, 1, 0), (6, 5, 0, 7)], 'news', orient=False, bone=b) for q in (-1, 1)]
        s.mesh([P(-.15, -.05, -.10), P(.15, -.05, -.10), P(.15, -.05, .10), P(-.15, -.05, .10), P(0, -.05, .26), P(0, -.05, -.26)], [(0, 1, 2, 4, 3), (0, 5, 1), (3, 4, 2, 1, 0), (1, 5, 0)], 'news', orient=False, bone=b); [s.mesh([P(q * .012, -.05, -.17), P(q * .012, -.05, .17), P(q * .002, .40, 0)], [(0, 1, 2), (2, 1, 0)], 'news', orient=False, bone=b) for q in (-1, 1)]
        with s.at((0, -.05, .15), bone=b):
            candle(s, (.075, 0, -.02), .17, .026, dish='gold', bone=b)
    elif i == 1:
        s.paint('nut', 'oak', C('#a8703a'), grain='z'); fur(s, 'mou', '#c8b09a'); s.paint('ear', 'velvet', C('#ffc0c8')); R = lambda y, k: [(math.sin(a) * .26 * k, y, math.cos(a) * .36 * k * (1.10 if abs(math.sin(a)) < .3 else 1)) for a in np.linspace(0, TAU, 19)[:-1]]
        s.rings([R(-.12, .30), R(-.10, .62), R(-.03, .88), R(.06, 1.0), R(.12, 1.02)], 'nut', cap1=False, crease=70, bone=b); s.rings([R(.12, 1.02), R(.12, .90), R(.04, .84), R(-.02, .62)][::1], 'palez', cap0=False, orient=False, crease=60, bone=b); s.tube([(0, -.02, .02), (0, .74, .02)], [.018, .010], 'woodt', n=6, bone=b); v = s.joint('Sail', (0, .30, .02), b); s.move(v, 2.6, None, ry=[0, 14, 0, -10]); layers(s, sized(loop([(0, -1), (.60, -.45), (.72, .15), (.40, .70), (0, 1.05), (-.40, .70), (-.72, .15), (-.60, -.45)], 2), .27, .27), [(.01, -.008), (0, 0), (.01, .008)], 'leaf', (0, .44, .03), crown=.05, bone=v); s.tube([(0, .20, .045), (0, .70, .045)], [.010, .004], 'stem', n=4, bone=v)
        m = s.joint('Capt', (0, .05, -.17), b); s.move(m, 3.1, None, rx=[0, 5, 0, -4]); turned(s, [(.055, .0), (.085, .04), (.080, .12), (.045, .19)], 'mou', (0, 0, -.17), n=11, bone=m, crease=80); turned(s, [(.088, .07), (.090, .09), (.072, .15), (.060, .165)], 'accent', (0, 0, -.17), n=11, bone=m); h = head(s, (0, .175, -.165), .068, 'mou', 'ear', 'round', parent='Capt', ear=1.45); turned(s, [(.075, .285), (.078, .292), (.050, .298), (.050, .325), (0, .333)], 'night', (0, 0, -.165), n=11, bone=h); s.belt((0, .302, -.165), .052, .052, .012, .003, 'gold', n=11, bone=h)
        s.tube([(.055, .15, -.13), (.085, .17, -.06), (.060, .215, -.02)], .014, 'mou', n=5, bone=m); s.tube([(.062, .205, -.05), (.060, .235, .10)], [.012, .021], 'gold', n=8, bone=m); s.fx('glints', (.060, .24, .11), 'Capt', n=2, spread=.02, rise=.10, size=.10)
    elif i == 2:
        s.paint('tin', 'glaze', C('#d8303a')); s.paint('tinw', 'glaze', C('#fff4e0')); s.paint('tinb', 'glaze', C('#2a4a8a')); H_ = lambda k, y: [(x * k, y, z * k) for x, z in loop([(0, .50), (.17, .30), (.21, 0), (.20, -.30), (.13, -.42), (-.13, -.42), (-.20, -.30), (-.21, 0), (-.17, .30)], 2)]
        s.rings([H_(.70, -.11), H_(.92, -.05), H_(1.0, .10)], 'tin', cap1=False, crease=60, bone=b); s.rings([H_(1.03, .10), H_(1.03, .14), H_(.94, .14), H_(.94, .11)], 'tinw', cap0=False, cap1=True, orient=False, crease=30, bone=b); s.rings([H_(1.03, .10), H_(1.0, .10)][::-1], 'tinw', cap0=False, cap1=False, orient=False, bone=b); block(s, (0, .205, .06), (.24, .20, .24), 'tinw', .020, bone=b); block(s, (0, .315, .06), (.30, .03, .30), 'tinb', .012, bone=b); [block(s, (0, .235, .06 + q * .121), (.15, .07, .006), 'pane', .002, bone=b) for q in (-1, 1)]; [block(s, (q * .121, .235, .06), (.006, .07, .14), 'pane', .002, bone=b) for q in (-1, 1)]
        turned(s, [(.060, .11), (.060, .36), (.068, .36), (.068, .39), (.045, .39), (.045, .34)], 'tin', (0, 0, -.19), n=12, bone=b); s.belt((0, .29, -.19), .062, .062, .05, .003, 'tinb', n=12, bone=b); s.fx('smoke', (0, .40, -.19), 'Hull', n=5, size=.17, rise=.8, spread=.03, colour='#e8e4f0'); turned(s, [(.028, .33), (.034, .345), (.032, .385), (.012, .40), (0, .405)], 'glow', (0, 0, .13), n=8, bone=b); s.fx('halo', (0, .37, .13), 'Hull', size=.9, alpha=.45); [s.ringtube((q * .222, .095, z), .050, .018, 'night', n=11, k=5, rot=(0, 90, 0), bone=b) for q in (-1, 1) for z in (-.16, .12)]; p = s.joint('Prop', (0, -.03, -.42), b); spin(s, p, .8, 'rz'); s.tube([(0, -.03, -.36), (0, -.03, -.46)], .012, 'gold', n=5, bone=b); [board(s, [(-.014, 0), (.014, 0), (.030, .075), (-.030, .075)], .006, 'gold', (0, -.03, -.45), (0, 24, a), bone=p) for a in (0, 120, 240)]
        f = s.joint('Flag', (0, .14, -.38), b); s.move(f, .9, None, ry=[0, 16, 0, -16]); s.tube([(0, .09, -.35), (0, .36, -.41)], .007, 'gold', n=4, bone=b); s.mesh([(0, .355, -.41), (0, .245, -.385), (0, .29, -.56)], [(0, 1, 2), (2, 1, 0)], 'tinb', orient=False, bone=f)
    elif i == 3:
        s.paint('swan', 'glaze', C('#fbf8ff')); s.paint('fea', 'velvet', C('#f0ecff')); s.tube([(0, .06, -.40), (0, .06, -.20), (0, .05, .06), (0, .08, .26), (0, .12, .34)], [(0, .03), (.25, .17), (.55, .20), (.85, .13), (1, .07)], 'swan', n=14, crease=80, flat=(1.1, .85), bone=b); n = s.joint('Neck', (0, .12, .28), b); s.move(n, 4.6, None, rx=[0, 4, 0, -3], ry=[0, 7, 0, -7]); s.tube(bend([(0, .08, .28), (0, .24, .40), (0, .42, .36), (0, .54, .26), (0, .60, .30), (0, .57, .40)], 14), [(0, .075), (.3, .052), (.8, .042), (1, .046)], 'swan', n=10, crease=80, bone=n); ball(s, (0, .57, .41), (.052, .050, .066), 'swan', n=10, k=6, bone=n); s.tube([(0, .562, .455), (0, .545, .53)], [.026, .010], 'red', n=6, bone=n); [ball(s, (q * .043, .585, .43), .011, 'ink', n=6, k=4, bone=n) for q in (-1, 1)]; turned(s, [(.032, .605), (.036, .61), (.040, .645)], 'gold', (0, 0, .39), n=9, bone=n); [ball(s, (math.sin(a) * .038, .652, .39 + math.cos(a) * .038), .009, 'gold', n=5, k=4, bone=n) for a in np.linspace(0, TAU, 6)[:-1]]
        for k, q in enumerate((-1, 1)):
            w = s.joint('Wing%d' % k, (q * .15, .10, .10), b); s.move(w, 3.8, None, k * .1, rz=[0, q * -10, 0, q * 5]); [petal(s, (q * (.095 + .015 * m), .09 + .02 * m, .12 - .04 * m), (q * (.20 + .03 * m), .23 + .065 * m, -.30 - .05 * m), .10, 'fea', w, up=(q, .3, 0)) for m in range(4)]
        petal(s, (0, .10, -.30), (0, .24, -.52), .09, 'fea', b); turned(s, [(.05, .20), (.07, .22), (.03, .23), (.03, .25), (.065, .27), (.075, .34), (.05, .41), (.015, .44), (0, .46)], 'glow', (0, 0, -.04), n=10, bone=b); turned(s, [(.072, .20), (.075, .215), (.03, .225)], 'gold', (0, 0, -.04), n=10, bone=b); s.fx('halo', (0, .33, -.04), 'Hull', size=1.3, alpha=.45); s.fx('sparkle', (0, .3, 0), 'Hull', n=3, spread=.3, rise=.2)
    else:
        s.paint('duck', 'glaze', C('#ffd030')); s.paint('bill', 'glaze', C('#ff8a2a')); s.tube([(0, .20, -.40), (0, .10, -.24), (0, .08, 0), (0, .09, .18), (0, .12, .27)], [(0, .015), (.25, .15), (.6, .205), (.85, .16), (1, .06)], 'duck', n=14, crease=80, bone=b); h = s.joint('Head', (0, .22, .14), b); s.move(h, 1.3, None, rx=[0, 7, 0, -4], ry=[6, 0, -6, 0]); ball(s, (0, .36, .16), (.150, .145, .150), 'duck', n=14, k=8, bone=h); ball(s, (0, .335, .32), (.070, .026, .075), 'bill', n=10, k=5, bone=h); [(ball(s, (q * .062, .395, .283), (.030, .036, .018), 'eyew', n=8, k=5, bone=h), ball(s, (q * .060, .393, .300), (.016, .020, .008), 'ink', n=7, k=4, bone=h)) for q in (-1, 1)]
        turned(s, [(.10, .475), (.118, .485), (.118, .515), (.100, .515), (.128, .545), (.10, .565), (0, .57)], 'white', (0, 0, .145), n=13, bone=h); s.belt((0, .50, .145), .1185, .1185, .020, .002, 'accent', n=13, bone=h); [petal(s, (q * .135, .12, .08), (q * .215, .20, -.24), .10, 'duck', b, up=(q, .2, 0)) for q in (-1, 1)]; k = s.joint('Key', (0, .24, -.12), b); spin(s, k, 1.6, 'ry'); s.tube([(0, .20, -.12), (0, .395, -.12)], .011, 'gold', n=6, bone=k); [s.ringtube((q * .045, .385, -.12), .032, .011, 'gold', n=10, k=5, bone=k) for q in (-1, 1)]; s.fx('splash', (0, .03, .30), 'Hull', size=.26)


# ------------------------------------------------------------------ and under them
@prop('Hall', n=3, ground=None, shade=False, loose=True)
def Koi(s, i):
    """A carp as long as your arm, taking its time (it faces +z): 0 white and orange 1 gold 2 midnight."""
    SEA.on(s); cs = (('#fff6ec', '#ff6a2a'), ('#ffc040', '#ff9a20'), ('#2a3a7a', '#e8f0ff'))[i]; s.paint('sk', 'velvet', C(cs[0])); s.paint('fi', 'velvet', mixc(cs[0], cs[1], .55)); names = ['T2', 'T1', 'Body', 'Nose']; marks = (-.34, -.14, .06, .30); b = s.joint('Body', (0, 0, .06))
    for n, z, up, k, by in (('T1', -.06, 'Body', 0, 13), ('T2', -.24, 'T1', .28, 24), ('Nose', .16, 'Body', .55, -7)):
        j = s.joint(n, (0, 0, z), up); s.move(j, 1.5, None, k, ry=[0, by, 0, -by])
    O = along(names, marks); Z = np.linspace(-.40, .37, 13); wide = np.interp(Z, (-.40, -.22, 0, .18, .32, .37), (.020, .050, .080, .076, .046, .016)); mid = np.interp(Z, (-.40, 0, .18, .37), (0, .012, .010, -.006))
    s.rings([[(math.cos(a) * w * .86, y + math.sin(a) * w * 1.14, z) for a in np.linspace(0, TAU, 11)[:-1]] for z, w, y in zip(Z, wide, mid)], 'sk', crease=80, bone=O)          # (a ring every six centimetres, or it couldn't bend)
    fin = lambda P, bone: s.mesh(P, [tuple(range(len(P))), tuple(range(len(P)))[::-1]], 'fi', orient=False, bone=bone); fin([(0, .085, .10), (0, .16, .02), (0, .15, -.12), (0, .070, -.18)], O); [fin([(0, 0, -.37), (0, q * .15, -.60), (0, q * .05, -.55)], 'T2') for q in (-1, 1)]
    for k, q in enumerate((-1, 1)):
        f = s.joint('Fin%d' % k, (q * .060, -.030, .17), 'Body'); s.move(f, 1.9, None, k * .3, rz=[0, q * 24, 0, q * -16]); fin([(q * .055, -.030, .20), (q * .20, -.055, .12), (q * .17, -.050, .03), (q * .060, -.035, .12)], f); fin([(q * .012, -.020, -.09), (q * .09, -.10, -.17), (q * .012, -.010, -.13)], O); s.tube([(q * .018, -.018, .355), (q * .040, -.045, .385)], [.005, .002], 'fi', n=4, bone='Nose'); ball(s, (q * .041, .020, .300), .013, 'ink', n=7, k=5, bone='Nose')
    if i != 1:
        [s.stamp('dot', (x, .10, z), r, cs[1], (0, 1, 0), (0, 0, 1), deep=.12, relief=.1) for x, z, r in ((.0, .20, .13), (.02, -.03, .15), (-.02, -.24, .10))]
    s.fx('bubbles', (0, .03, .38), 'Nose', n=2, spread=.02, rise=.22, size=.045)
