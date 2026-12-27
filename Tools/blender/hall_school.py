"""The seven classrooms' own desks, their professors' desks and their blackboards, seats for the two markets, and the great things that hang in the ballroom and the observatory (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from hall_elements import BOLT, FORGE, FROST, GALE
from hall_life import GROW
from hall_market import BREW, FAIR
from hall_mirrors import SWAN
from hall_spirits import EVEN, SAGA, TOMB
from hall_stars import SKY
from props import prop

SCHOOL = (FORGE, FROST, GALE, GROW, TOMB, SAGA, EVEN)


def skull(s, at, r, mat='bonec', bone=None, jaw=None, glow='glow'):
    """A small friendly skull; its jaw is a joint of its own if it's given one."""
    x, y, z = at; ball(s, (x, y + r * .25, z), (r, r * .92, r * .98), mat, n=11, k=7, bone=bone); s.tube([(x, y - r * .1, z + r * .30), (x, y - r * .72, z + r * .52)], [r * .62, r * .46], mat, n=8, flat=(1.1, .8), bone=bone); [ball(s, (x + q * r * .40, y + r * .18, z + r * .82), (r * .25, r * .28, r * .16), 'night', n=7, k=4, bone=bone) for q in (-1, 1)]; [ball(s, (x + q * r * .40, y + r * .16, z + r * .95), r * .10, glow, n=5, k=3, bone=bone) for q in (-1, 1)]
    s.tube([(x - r * .42, y - r * .78, z + r * .62), (x, y - r * .94, z + r * .84), (x + r * .42, y - r * .78, z + r * .62)], r * .17, mat, n=5, bone=jaw or bone); s.tube([(x, y - r * .70, z + r * .40), (x, y - r * .90, z + r * .70)], r * .15, mat, n=5, bone=jaw or bone)


def quill(s, at, h=.26, mat='white', yaw=0, name='Quill', well='ink', every=4.6):
    """An inkwell with a quill that taps itself off."""
    x, y, z = at; turned(s, [(.040, 0), (.046, .012), (.038, .050), (.024, .056), (.026, .064)], 'glass', at, n=10); ball(s, (x, y + .058, z), (.022, .006, .022), well, n=8, k=3); j = s.joint(name, (x, y + .055, z)); rattle(s, j, every, .8, 7, .0); a = math.radians(yaw); d = np.array([math.sin(a), 0, math.cos(a)]); s.tube([(x, y + .03, z), np.array([x, y + h * .6, z]) + d * h * .16, np.array([x, y + h, z]) + d * h * .42], [.004, .006, .003], 'trim', n=4, bone=j); blade(s, np.array([x, y + h * .42, z]) + d * h * .10, np.array([x, y + h * 1.08, z]) + d * h * .48, .060, mat, .12, j, n=4)


# ------------------------------------------------------------------ the desks: 0 fire 1 ice 2 storm 3 life 4 death 5 myth 6 balance (a bench for three behind each; they face +z)
@prop('Hall', n=7, solid=.95, sit=[(-1.0, -.46, 0, .52), (0, -.46, 0, .52), (1.0, -.46, 0, .52)])
def ClassDesk(s, i):
    """A desk for three with its bench, as each school would have made it."""
    W = SCHOOL[i]; W.on(s); L, h, zt, zb = 3.0, .80, .20, -.46
    if i == 0:
        s.paint('emb', 'glow', C('#ff7a20'), hot=C('#ffe070'), cool=C('#a82a10')); block(s, (0, h - .035, zt), (L, .07, .56), 'darkx', .010); [block(s, (0, h - .03, zt + q * .27), (L + .04, .075, .035), 'iron', .006) for q in (-1, 1)]; [ball(s, (x, h + .002, zt + q * .27), .016, 'gold', n=7, k=4) for x in (-1.4, -.7, 0, .7, 1.4) for q in (-1, 1)]
        for q in (-1, 1):
            [leg(s, (q * 1.30, h - .06, zt + r * .18), (q * 1.36, 0, zt + r * .26), .030, style='scroll', mat='iron', foot_mat='gold') for r in (-1, 1)]; [leg(s, (q * 1.20, .45, zb + r * .08), (q * 1.26, 0, zb + r * .16), .026, style='claw', mat='iron', foot_mat='gold') for r in (-1, 1)]; s.tube([(q * 1.28, .30, zt - .05), (q * 1.22, .30, zb + .05)], .020, 'iron', n=6)
        block(s, (0, .455, zb), (2.80, .05, .32), 'darkx', .012); [pillow(s, (x, .50, zb), (.74, .09, .34), 'cloth', power=4.0, pipe='pipe') for x in (-1.0, 0, 1.0)]; s.tube([(-1.30, .16, zt), (1.30, .16, zt)], .022, 'iron', n=6); [s.tube([(q * 1.31, .16, zt - .28), (q * 1.31, .16, zt + .28)], .018, 'iron', n=5) for q in (-1, 1)]
        for k, x in enumerate((-.62, .62)):                                  # two little burners let into the top, their lids jumping
            turned(s, [(.10, -.01), (.105, .012), (.085, .018)], 'gold', (x, h, zt + .10), n=16); ball(s, (x, h + .010, zt + .10), (.078, .022, .078), 'emb', n=12, k=4); s.fx('flame', (x, h + .035, zt + .10), size=.16, life=.62 + .1 * k); s.fx('halo', (x, h + .12, zt + .10), size=.9, alpha=.36)
        turned(s, [(.030, 0), (.036, .006), (.034, .05), (.026, .054)], 'copper', (1.25, h, zt + .10), n=10); j = s.joint('Tongs', (1.25, h + .02, zt + .10)); rattle(s, j, 3.4, .9, 9, 0); [s.tube([(1.25, h + .01, zt + .10), (1.25 + q * .03, h + .16, zt + .06), (1.25 + q * .012, h + .27, zt + .04)], .006, 'iron', n=4, bone=j) for q in (-1, 1)]; s.fx('sparks', (0, h + .05, zt + .1), n=4, spread=.7, rise=.5)
    elif i == 1:
        s.paint('icet', 'glass', C('#a8dcff'), glow=.18); s.paint('furs', 'velvet', C('#f4f8ff')); board(s, loop([(-1.5, -.28), (-.7, -.31), (.1, -.27), (.8, -.31), (1.5, -.27), (1.52, .24), (.8, .30), (-.2, .26), (-1.0, .31), (-1.5, .25)], 1), .085, 'icet', (0, h - .043, zt), (90, 0, 0), .020)
        for q in (-1, 1):                                                    # sled runners under both, curling up in front
            s.tube(bend([(q * 1.28, .035, zb - .26), (q * 1.28, .030, 0), (q * 1.28, .035, .42), (q * 1.28, .14, .60), (q * 1.28, .24, .56), (q * 1.28, .22, .48)], 12), .026, 'gold', n=6); [s.tube([(q * 1.28, .04, z), (q * 1.24, y, z2)], [.030, .024], 'woody', n=7) for z, z2, y in ((zt - .16, zt - .12, h - .06), (zt + .18, zt + .14, h - .06), (zb - .10, zb - .06, .44), (zb + .12, zb + .08, .44))]
        block(s, (0, .445, zb), (2.80, .06, .32), 'palex', .014); pillow(s, (0, .50, zb), (2.70, .12, .38), 'furs', power=6.0, n=26); [s.tube([(x, .47, zb + .17), (x, .47 - .10 - .05 * (k % 2), zb + .18)], [.030, .004], 'furs', n=5) for k, x in enumerate(np.linspace(-1.2, 1.2, 9))]
        for k, x in enumerate(np.linspace(-1.34, 1.34, 11)):
            s.tube([(x, h - .07, zt + .24), (x, h - .13 - .10 * ((k * .618) % 1), zt + .25)], [.024, .003], 'icet', n=5, crease=30)
        for k, x in enumerate((-1.0, .9)):
            ball(s, (x, h + .035, zt + .08), (.050, .045, .050), 'icet', n=8, k=5); s.tube([(x, h + .06, zt + .08), (x + .05, h + .30, zt + .02)], [.004, .003], 'trim', n=4); blade(s, (x + .02, h + .16, zt + .06), (x + .06, h + .36, zt), .06, 'cloth', .1, n=4)
        s.paint('snowm', 'velvet', C('#ffffff')); j = s.joint('Snowling', (0, h, zt + .10)); s.move(j, 4.0, 1.4, ry=[0, 30, -30, 0], tall=[1, 1.06, .94, 1]); ball(s, (0, h + .055, zt + .10), .062, 'snowm', n=10, k=7, bone=j); ball(s, (0, h + .145, zt + .10), .045, 'snowm', n=9, k=6, bone=j); s.tube([(0, h + .145, zt + .14), (0, h + .140, zt + .19)], [.011, .002], 'copper', n=5, bone=j); [ball(s, (q * .017, h + .158, zt + .135), .008, 'ink', n=6, k=4, bone=j) for q in (-1, 1)]; s.ringtube((0, h + .108, zt + .10), .036, .012, 'red', n=10, k=4, rot=(90, 0, 0), crease=80, bone=j); s.fx('snow', (0, h + .5, zt), n=5, spread=1.2, rise=.5); s.fx('sparkle', (0, h, zt + .1), n=3, spread=1.2, rise=.03)
    elif i == 2:
        block(s, (0, h - .035, zt), (L, .07, .54), 'woodx', .012); [block(s, (0, h - .035, zt + q * .275), (L + .03, .05, .022), 'copper', .005) for q in (-1, 1)]; block(s, (0, .46, zb), (2.80, .055, .32), 'darkx', .012); [pillow(s, (x, .50, zb), (.76, .09, .34), 'cloth', power=4.0, pipe='pipe') for x in (-1.0, 0, 1.0)]
        for q in (-1, 1):
            for x, z, y, r in ((1.28, zt, h - .06, .085), (1.20, zb, .44, .070)):
                n = 7; s.tube([(q * x + math.sin(TAU * t * n) * r, .05 + (y - .05) * t, z + math.cos(TAU * t * n) * r) for t in np.linspace(0, 1, n * 8 + 1)], .012, 'copper', n=4, crease=80); s.tube([(q * x, 0, z), (q * x, y, z)], .022, 'darkt', n=6); turned(s, [(.13, 0), (.13, .03), (.09, .055)], 'darkt', (q * x, 0, z), n=14)
            s.tube([(q * 1.40, h - .02, zt + .16), (q * 1.40, h + .30, zt + .16)], [.012, .007], 'copper', n=6); ball(s, (q * 1.40, h + .32, zt + .16), .034, 'gold', n=9, k=6)
        s.fx('bolts', (0, h + .32, zt + .16), n=2, spread=1.2, rise=.02, size=.40); s.fx('halo', (-1.40, h + .32, zt + .16), size=.7, alpha=.40, colour='#d8c8ff'); s.fx('halo', (1.40, h + .32, zt + .16), size=.7, alpha=.40, colour='#d8c8ff')
        j = s.joint('Cups', (.60, h + .20, zt + .12)); spin(s, j, 2.6); s.tube([(.60, h, zt + .12), (.60, h + .20, zt + .12)], [.012, .007], 'gold', n=6); turned(s, [(.05, 0), (.05, .012)], 'gold', (.60, h, zt + .12), n=12); ball(s, (.60, h + .20, zt + .12), .014, 'gold', n=7, k=5, bone=j); [(s.tube([(.60, h + .20, zt + .12), (.60 + math.sin(a) * .11, h + .20, zt + .12 + math.cos(a) * .11)], .005, 'gold', n=4, bone=j), ball(s, (.60 + math.sin(a) * .125, h + .20, zt + .12 + math.cos(a) * .125), .030, ('cloth2', 'accent', 'cloth')[k], n=8, k=5, bone=j)) for k, a in enumerate((0, TAU / 3, 2 * TAU / 3))]; quill(s, (-.55, h, zt + .10), .27, 'cloth2', 60)
    elif i == 3:
        s.paint('barky', 'bark', C('#7a5a3a')); O = lambda w, d: loop([(-w, -d), (-w * .5, -d * 1.12), (0, -d * .94), (w * .5, -d * 1.08), (w, -d * .96), (w * 1.02, d * .9), (w * .45, d * 1.1), (-.1 * w, d * .92), (-w * .6, d * 1.08), (-w * 1.01, d * .92)], 2)
        layers(s, O(1.50, .29), [(.0, -.05), (-.012, 0), (0, .035)], 'woodt', (0, h - .035, zt), (-90, 0, 0), front='woodx', back='woodx'); layers(s, O(1.42, .17), [(.0, -.045), (-.010, 0), (0, .030)], 'woodt', (0, .485, zb), (-90, 0, 0), front='woodx', back='woodx'); s.paint('moss', 'velvet', C('#6ab04a')); [ball(s, (x, .505, zb), (.36, .035, .15), 'moss', n=14, k=5) for x in (-1.0, 0, 1.0)]
        for q in (-1, 1):
            for x, z, y, r in ((1.12, zt, h - .07, .17), (1.05, zb, .45, .12)):
                s.rings([[(q * x + math.sin(a) * r * k * (1 + .10 * math.sin(5 * a)), yy, z + math.cos(a) * r * k * (1 + .10 * math.sin(5 * a))) for a in np.linspace(0, TAU, 15)[:-1]] for yy, k in ((0, 1.35), (.06, 1.08), (y * .6, .96), (y, 1.02))], 'woodt', crease=60)
            [(s.tube([(q * (1.10 + .16 + .03 * k), .0, zt + .06 + .06 * k), (q * (1.14 + .16 + .03 * k), .10 + .05 * k, zt + .11 + .10 * k)], [.016, .012], 'white', n=6), s.rings([s.ring((q * (1.14 + .16 + .03 * k), .09 + .05 * k + yy, zt + .11 + .10 * k), rr, rr, 10) for yy, rr in ((0, .055), (.015, .058), (.045, .035), (.055, .008))], ('red', 'accent')[k % 2], crease=60)) for k in range(2)]
        for k, x in enumerate((-.9, .15, 1.05)):
            y = pot(s, ('cup', 'bowl', 'tall')[k], .055, .085, ('pot', 'cloth', 'accent')[k], (x, h, zt + .13), n=11) - h; j = s.joint('Sprout%d' % k, (x, h + y, zt + .13)); s.move(j, 3.0 + .5 * k, None, k, rz=[0, 9, 0, -9], tall=[1, 1.06, 1, .97]); s.tube(bend([(x, h + y - .01, zt + .13), (x + .015, h + y + .10, zt + .13), (x, h + y + .17, zt + .13)], 4), .008, 'stem', n=5, bone=j); [blade(s, (x, h + y + .08 + .04 * abs(q), zt + .13), (x + q * .10, h + y + .15, zt + .14), .055, 'leaf', .15, j, n=3) for q in (-1, 1)]; k and flower(s, (x, h + y + .18, zt + .13), .06, 6, ('petal', 'cloth2', 'cloth')[k], 'gold', (.2, .5, 1), j, .3)
        s.fx('bees', (0, h + .3, zt), n=2, spread=1.0); s.fx('dust', (0, h + .2, zt), n=5, spread=1.1, colour='#e8ff90')
    elif i == 4:
        s.paint('slab', 'stone', C('#8e86a4')); s.paint('bonec', 'velvet', C('#efe6d0')); layers(s, mirror([(0, -.29), (1.50, -.29), (1.52, .24), (1.44, .29), (0, .29)]), [(0, -.045), (-.014, -.02), (-.014, .025), (0, .040)], 'slab', (0, h - .040, zt), (-90, 0, 0)); layers(s, mirror([(0, -.16), (1.05, -.17), (1.42, -.10), (1.42, .10), (1.05, .17), (0, .16)]), [(0, -.035), (-.010, 0), (0, .025)], 'darkx', (0, .480, zb), (-90, 0, 0)); [pillow(s, (x, .505, zb), (.76, .055, .28), 'cloth', power=4.0, pipe='pipe') for x in (-1.0, 0, 1.0)]
        for q in (-1, 1):
            for x, z, y, r in ((1.22, zt - .13, h - .08, .036), (1.22, zt + .15, h - .08, .036), (1.10, zb, .45, .036)):       # great leg bones, knuckles to the floor
                s.tube([(q * x, .06, z), (q * x, y - .05, z)], [r * 1.15, r * .8, r * 1.15], 'bonec', n=8); [ball(s, (q * x + e * r * .9, yy, z), (r * 1.15, r * 1.25, r * 1.2), 'bonec', n=8, k=6) for e in (-1, 1) for yy in (.045, y - .035)]
        j = s.joint('Jaw', (-.62, h + .075, zt + .10)); s.move(j, 3.2, .9, rx=[0, 16, 2, 18, 0, 12, 0]); skull(s, (-.62, h + .098, zt + .10), .095, 'bonec', None, j); candle(s, (-.62, h + .205, zt + .09), .07, .020, None, halo=.8); s.fx('wisps', (-.62, h + .30, zt + .1), n=1, spread=.02, rise=.4, size=.10); quill(s, (.55, h, zt + .10), .27, 'cloth', -50); block(s, (1.05, h + .004, zt + .04), (.24, .008, .30), 'page', 0, (0, -14, 0)); s.stamp('ghost', (1.05, h + .009, zt + .04), .15, '#5a4a78', (0, 1, 0), (0, 0, -1), deep=.01, relief=0); [s.stamp('web', (q * 1.34, h + .001, zt - .12), .22, '#c8c0dc', (0, 1, 0), (0, 0, -1), relief=0, deep=.01) for q in (-1, 1)]; s.fx('moths', (0, h + .3, zt), n=2, spread=1.0, colour='#a0ffd0')
    elif i == 5:
        s.paint('marb', 'marble', C('#f4ead8')); block(s, (0, h - .030, zt), (L, .06, .58), 'marb', .014); block(s, (0, h - .080, zt), (L - .10, .045, .50), 'gold', .008); block(s, (0, .470, zb), (2.80, .055, .34), 'marb', .012); [pillow(s, (x, .505, zb), (.78, .075, .34), 'cloth', power=4.0, pipe='pipe') for x in (-1.0, 0, 1.0)]
        for q in (-1, 1):
            for x, z, y, r in ((1.26, zt, h - .10, .085), (1.12, zb, .445, .070)):
                turned(s, [(r * 1.5, 0), (r * 1.5, .035), (r * 1.15, .055), (r * 1.0, .075), (r * .88, y - .09), (r * 1.05, y - .07), (r * 1.4, y - .045), (r * 1.4, y)], 'marb', (q * x, 0, z), n=16); [s.tube([(q * x + math.sin(a) * r * .97, .08, z + math.cos(a) * r * .97), (q * x + math.sin(a) * r * .87, y - .09, z + math.cos(a) * r * .87)], .008, 'gold', n=4) for a in np.linspace(0, TAU, 7)[:-1]]; [curl(s, (q * x + e * r * 1.15, y - .055, z + r * 1.05), .035, .035, 'gold', 1.2, way=e) for e in (-1, 1)]
        s.paint('gryph', 'velvet', C('#d8a040')); b = s.joint('Gryph', (0, h, zt + .14)); s.move(b, 5.0, 1.6, y=[0, .0, 0]); breathe(s, b, 3.8, .05); s.loft([((0, h - .010, zt + .12), .055, .065), ((0, h + .06, zt + .13), .050, .055), ((0, h + .115, zt + .15), .034, .036)], 'gryph', n=9, crease=80, bone=b); hd = s.joint('Beak', (0, h + .13, zt + .15), 'Gryph'); s.look(hd, 4.0, 60, 20); ball(s, (0, h + .150, zt + .155), .044, 'white', n=9, k=6, bone=hd); s.tube([(0, h + .150, zt + .19), (0, h + .140, zt + .222), (0, h + .120, zt + .225)], [.018, .012, .003], 'gold', n=5, bone=hd); [ball(s, (q * .022, h + .164, zt + .190), .008, 'ink', n=5, k=3, bone=hd) for q in (-1, 1)]; [s.tube([(q * .02, h + .185, zt + .15), (q * .034, h + .225, zt + .14)], [.012, .003], 'gryph', n=4, bone=hd) for q in (-1, 1)]
        for k, q in enumerate((-1, 1)):
            w = s.joint('W%d' % k, (q * .035, h + .09, zt + .12), 'Gryph'); s.move(w, 5.0, 1.6, rz=[0, q * -30, q * 10, q * -30, 0]); [blade(s, (q * .03, h + .085, zt + .12), (q * (.13 + .02 * m), h + .16 - .045 * m, zt + .06), .050, 'gryph' if m else 'cloth2', .1, w, n=3) for m in range(3)]
        s.tube([(.55, h + .028, zt - .02), (1.05, h + .028, zt + .06)], .026, 'page', n=9); [ball(s, (x, h + .028, z), (.018, .034, .034), 'gold', n=8, k=5) for x, z in ((.54, zt - .021), (1.06, zt + .061))]; quill(s, (-.60, h, zt + .10), .27, 'cloth2', 40); s.fx('sparkle', (0, h + .15, zt + .1), n=4, spread=1.1, rise=.15, colour='#ffe090')
    else:
        s.paint('sand', 'stone', C('#dcc490')); block(s, (0, h - .035, zt), (L, .07, .56), 'sand', .016); [block(s, (0, h - .035, zt + q * .282), (L - .2, .030, .010), 'gold', .002) for q in (-1, 1)]; turned(s, [(.30, 0), (.30, .05), (.20, .09), (.11, .20), (.10, .44), (.16, .60), (.24, h - .06)], 'sand', (0, 0, zt), n=18); s.belt((0, .32, zt), .105, .105, .05, .012, 'gold', n=16); block(s, (0, .465, zb), (2.80, .06, .32), 'sand', .014); [turned(s, [(.14, 0), (.13, .04), (.08, .10), (.08, .34), (.13, .44)], 'sand', (x, 0, zb), n=14) for x in (-.95, .95)]
        [s.tube([(q * 1.30, .0, zt), (q * 1.30, h - .06, zt)], [.055, .040], 'gold' if q < 0 else 'silver', n=10) for q in (-1, 1)]; [turned(s, [(.10, 0), (.10, .025), (.06, .04)], 'gold' if q < 0 else 'silver', (q * 1.30, 0, zt), n=12) for q in (-1, 1)]; [pillow(s, (x, .505, zb), (.76, .075, .34), m, power=2.4, pipe='pipe') for x, m in ((-1.0, 'cloth'), (0, 'paint'), (1.0, 'cloth2'))]
        s.tube([(0, h, zt + .12), (0, h + .30, zt + .12)], [.018, .010], 'gold', n=7); turned(s, [(.07, 0), (.06, .020), (.02, .03)], 'gold', (0, h, zt + .12), n=12); b = s.joint('Beam', (0, h + .30, zt + .12)); s.move(b, 5.0, None, rz=[0, 9, 0, -9]); s.tube([(-.20, h + .30, zt + .12), (0, h + .315, zt + .12), (.20, h + .30, zt + .12)], .008, 'gold', n=5, bone=b); ball(s, (0, h + .315, zt + .12), .020, 'gold', n=8, k=5, bone=b)
        for k, q in enumerate((-1, 1)):
            p = s.joint('Pan%d' % k, (q * .20, h + .30, zt + .12), 'Beam'); s.move(p, 5.0, None, rz=[0, -9, 0, 9]); [s.tube([(q * .20, h + .30, zt + .12), (q * .20 + math.sin(a) * .058, h + .15, zt + .12 + math.cos(a) * .058)], .003, 'gold', n=3, bone=p) for a in (0, 2.1, 4.2)]; turned(s, [(.02, .130), (.055, .140), (.066, .155), (.055, .150), (0, .140)], 'gold', (q * .20, h, zt + .12), n=12, bone=p); ball(s, (q * .20, h + .165, zt + .12), (.030, .024, .030), 'glow' if q < 0 else 'accent', n=9, k=5, bone=p)
        quill(s, (-.95, h, zt + .10), .27, 'cloth', 40); quill(s, (.95, h, zt + .10), .27, 'cloth2', -40, 'Quill2'); s.fx('sparkle', (0, h + .3, zt + .1), n=4, spread=.8, rise=.2)


# ------------------------------------------------------------------ and the professors' own
@prop('Hall', n=7, solid=.95)
def MasterDesk(s, i):
    """A professor's desk (they stand behind it, at -z), with something of theirs on it that's never quite still."""
    W = SCHOOL[i]; W.on(s); w, h, d = 1.70, .92, .78; top = ('darkx', 'palex', 'woodx', 'woodx', 'darkx', 'woodx', 'palex')[i]; m = ('iron', 'silver', 'copper', 'leaf', 'silver', 'gold', 'gold')[i]
    block(s, (0, h - .03, 0), (w, .06, d), top, .014); block(s, (0, h - .085, 0), (w - .08, .05, d - .08), m, .008)
    for q in (-1, 1):                               # two chests of drawers under it, and a panel with the school's sign
        block(s, (q * .60, .45, 0), (.42, .74, d - .16), 'woody' if i != 4 else 'darky', .014); block(s, (q * .60, .045, 0), (.48, .09, d - .10), 'darkx', .014); [(block(s, (q * .60, y, -d / 2 + .072), (.36, .19, .02), 'darkx', .008), ball(s, (q * .60, y, -d / 2 + .055), .020, m if m != 'leaf' else 'gold', n=8, k=5)) for y in (.22, .45, .68)]
    block(s, (0, .55, d / 2 - .12), (.80, .56, .035), 'darky', .006); s.stamp(('flame', 'snow', 'bolt', 'leaf', 'ghost', 'eye', 'sun')[i], (0, .55, d / 2 - .10), .36, ('#ff9a40', '#bfe6ff', '#ffe060', '#8fd05a', '#a0f0c8', '#ffd070', '#ffd870')[i], relief=.5); [s.tube([(q * .82, .10, d / 2 - .07), (q * .82, h - .10, d / 2 - .07)], [.030, .024, .030], m if m != 'leaf' else 'woody', n=8) for q in (-1, 1)]
    block(s, (-.18, h + .004, -.10), (.30, .008, .40), 'page', 0, (0, 8, 0)); block(s, (-.12, h + .010, -.08), (.28, .006, .38), 'blank', 0, (0, -6, 0)); quill(s, (.20, h, -.06), .28, ('cloth2', 'cloth', 'cloth2', 'leaf', 'cloth', 'cloth2', 'cloth')[i], 50)
    if i == 0:                                      # a small dragon's-egg brazier
        s.paint('emb', 'glow', C('#ff7a20'), hot=C('#ffe070'), cool=C('#a82a10')); [leg(s, (.60 + math.sin(a) * .06, h + .12, .10 + math.cos(a) * .06), (.60 + math.sin(a) * .13, h, .10 + math.cos(a) * .13), .012, style='claw', mat='iron', foot_mat='gold') for a in np.linspace(0, TAU, 4)[:-1]]; turned(s, [(.04, .09), (.12, .13), (.15, .19), (.13, .185), (0, .16)], 'iron', (.60, h, .10), n=16); ball(s, (.60, h + .17, .10), (.115, .035, .115), 'emb', n=12, k=4); j = s.joint('Egg', (.60, h + .18, .10)); rattle(s, j, 3.0, 1.0, 10, 0); s.paint('eggs', 'scales', C('#d8483a')); s.rings([s.ring((.60, h + y, .10), r, r, 12) for y, r in ((.17, .03), (.20, .062), (.26, .072), (.32, .050), (.355, .012))], 'eggs', crease=80, bone=j); s.fx('flame', (.60, h + .22, .02), size=.18); s.fx('flame', (.67, h + .21, .14), size=.14, life=.6); s.fx('halo', (.60, h + .25, .10), size=1.4, alpha=.44); s.fx('sparks', (.60, h + .25, .10), n=4, rise=.5, spread=.08)
        books(s, (-.62, h, .08), 3, 1, .22, .30)
    elif i == 1:                                    # a globe with a storm of snow in it
        s.paint('glb', 'glass', C('#bfe6ff'), glow=.2); s.paint('snw', 'velvet', C('#ffffff')); turned(s, [(.13, 0), (.14, .03), (.10, .07), (.11, .09)], 'cloth', (.58, h, .10), n=16); j = s.joint('Globe', (.58, h + .08, .10)); s.move(j, 5.0, 1.0, rz=[0, 7, -7, 4, 0]); ball(s, (.58, h + .20, .10), .135, 'glb', n=14, k=9, bone=j); s.stamp('snow', (.58, h + .21, .235), .15, '#ffffff', relief=0, deep=.03); s.fx('snow', (.58, h + .32, .10), n=5, spread=.10, rise=.18, size=.03); s.fx('halo', (.58, h + .2, .10), size=1.1, alpha=.34, colour='#c8f0ff'); books(s, (-.62, h, .08), 2, 2, .22, .30); [s.tube([(x, h - .10, d / 2 - .03), (x, h - .18 - .06 * (k % 3), d / 2 - .03)], [.018, .002], 'glb', n=5) for k, x in enumerate(np.linspace(-.76, .76, 9))]
    elif i == 2:                                    # a bottled storm between two poles
        s.paint('jarg', 'glass', C('#b8b0ff'), glow=.3); turned(s, [(.12, 0), (.13, .04), (.11, .055)], 'copper', (.58, h, .10), n=16); turned(s, [(.10, .05), (.105, .10), (.105, .26), (.07, .31)], 'jarg', (.58, h, .10), n=16); turned(s, [(.075, .30), (.075, .33), (.02, .35), (.012, .42)], 'copper', (.58, h, .10), n=12); ball(s, (.58, h + .44, .10), .030, 'gold', n=9, k=6); s.stamp('bolt', (.58, h + .18, .205), .17, '#ffe060', relief=0, deep=.02); s.fx('bolts', (.58, h + .18, .21), n=2, size=.22, spread=.04, rise=.06); s.fx('halo', (.58, h + .25, .10), size=1.3, alpha=.42, colour='#d8c8ff'); j = s.joint('Pend', (-.60, h + .34, .10)); s.move(j, 1.5, None, rz=[0, 22, 0, -22]); [s.tube([(-.60 + q * .10, h, .10), (-.60, h + .34, .10)], .009, 'copper', n=5) for q in (-1, 1)]; s.tube([(-.60, h + .34, .10), (-.60, h + .10, .10)], .005, 'gold', n=4, bone=j); ball(s, (-.60, h + .09, .10), .032, 'gold', n=9, k=6, bone=j)
    elif i == 3:                                    # a tiny tree in a bowl, and a snail going round the edge of a book
        y = pot(s, 'bowl', .14, .10, 'pot', (.56, h, .10), n=14) - h; j = s.joint('Bonsai', (.56, h + y, .10)); s.move(j, 4.6, None, rz=[0, 3, 0, -3]); s.tube(bend([(.56, h + y - .02, .10), (.62, h + y + .10, .10), (.52, h + y + .19, .12), (.58, h + y + .28, .10)], 7), [(0, .024), (1, .012)], 'woody', n=6, crease=80, bone=j); s.paint('fol', 'leaves', C('#4a9a3a'), color2=C('#9ad85a'), size=.18); [ball(s, (.56 + x, h + y + yy, .10 + z), (r, r * .62, r), 'fol', n=10, k=6, bone=j) for x, yy, z, r in ((.02, .31, 0, .11), (.09, .23, .02, .082), (-.08, .245, .03, .086))]; s.fx('petals', (.56, h + .42, .10), n=2, spread=.12, rise=.35); books(s, (-.62, h, .08), 2, 3, .22, .30); s.paint('shl', 'glaze', C('#e8a04a')); k = s.joint('Snail', (-.62, h + .09, .08)); s.move(k, 14., None, ry=[0, 90, 180, 270, 360]); s.tube([(-.70, h + .092, .16), (-.60, h + .092, .17), (-.55, h + .13, .17)], [.012, .018, .012], 'palex', n=6, bone=k); ball(s, (-.635, h + .125, .165), (.040, .040, .026), 'shl', n=10, k=6, bone=k); s.tube([(-.62, h + .07, .08), (-.63, h + .09, .15)], .004, 'palex', n=3, bone=k); s.fx('bees', (.56, h + .4, .10), n=1, spread=.25)
    elif i == 4:                                    # a skull that has opinions
        s.paint('bonec', 'velvet', C('#efe6d0')); [block(s, (.56, h + .03 + .056 * k, .10), (.27 - .02 * k, .058, .33 - .02 * k), ('b3', 'b5')[k], .006, (0, (9, -7)[k], 0)) for k in (0, 1)]; y = h + .112; j = s.joint('Jaw', (.56, y + .075, .10)); s.move(j, 2.6, 1.4, rx=[0, 20, 4, 24, 0, 14, 0]); skull(s, (.56, y + .108, .10), .125, 'bonec', None, j); candle(s, (-.62, h, .10), .20, .028, 'silver', halo=1.0); candle(s, (-.50, h, .18), .12, .024, 'silver', halo=.6); s.fx('wisps', (.56, y + .30, .10), n=2, spread=.05, rise=.5, size=.12); hop(s, s.joint('Rat', (-.30, h, .24)), 6.0, .04, 5); s.paint('rat', 'velvet', C('#8a8098')); ball(s, (-.30, h + .035, .24), (.035, .034, .055), 'rat', n=9, k=6, bone='Rat'); ball(s, (-.30, h + .045, .295), (.022, .022, .028), 'rat', n=8, k=5, bone='Rat'); [ball(s, (-.30 + q * .018, h + .070, .285), (.014, .016, .005), 'cloth', n=6, k=4, bone='Rat') for q in (-1, 1)]; s.tube(bend([(-.30, h + .02, .19), (-.34, h + .012, .13), (-.28, h + .012, .08)], 5), [(0, .008), (1, .002)], 'nose', n=4, bone='Rat')
    elif i == 5:                                    # a book of beasts that snaps
        s.paint('bk', 'leather', C('#a83a4a')); block(s, (.58, h + .025, .10), (.34, .052, .40), 'b2', .006, (0, 7, 0)); y = h + .048; block(s, (.58, y + .012, .10), (.30, .024, .38), 'bk', .006); block(s, (.58, y + .045, .10), (.27, .045, .35), 'page', .002); s.tube([(.432, y + .045, -.09), (.432, y + .045, .29)], .046, 'bk', n=8, flat=(.35, 1)); j = s.joint('Cover', (.43, y + .078, .10)); s.move(j, 3.6, 1.3, rz=[0, 26, 4, 30, 0]); block(s, (.575, y + .078, .10), (.31, .024, .38), 'bk', .006, bone=j); [s.tube([(.73, y + .080, .10 + z), (.73, y + .045, .10 + z)], [.013, .002], 'white', n=5, bone=j) for z in (-.14, -.07, 0, .07, .14)]; 
        with s.at((0, 0, 0), bone=j):
            eyes(s, (.64, y + .104, .10), .12, .030, '#ffcf40', 'bk', parent='Cover', every=3.0, name='BookLid')
        s.fx('letters', (.62, y + .15, .10), n=3, spread=.1, rise=.4); s.tube([(-.62, h, .10), (-.62, h + .20, .10)], [.030, .018], 'gold', n=8); turned(s, [(.08, 0), (.07, .02), (.02, .03)], 'gold', (-.62, h, .10), n=12); mask_ = s.joint('Orb', (-.62, h + .28, .10)); spin(s, mask_, 9.0); s.paint('orb', 'gem', C('#c84a72')); ball(s, (-.62, h + .28, .10), .085, 'orb', n=11, k=7, bone=mask_); s.fx('sparkle', (-.62, h + .28, .10), n=3, spread=.10, rise=.10)
    else:                                           # an hourglass that turns itself over, and a stone stood on two more
        s.paint('gls', 'glass', C('#d8ecff'), glow=.15); s.paint('sd', 'glow', C('#ffd870'), hot=C('#fff4c0')); y = h + .20; [s.tube([(.56 + q * .13, h, .10), (.56 + q * .13, y, .10)], [.020, .014], 'gold', n=7) for q in (-1, 1)]; block(s, (.56, h + .012, .10), (.36, .024, .16), 'gold', .006); j = s.joint('Glass', (.56, y, .10)); s.move(j, 9.0, None, rz=[0, 0, 0, 180, 180, 180, 180, 360]); s.tube([(.43, y, .10), (.69, y, .10)], .010, 'gold', n=6, bone=j); turned(s, [(.075, -.155), (.075, -.135), (.070, -.125), (.062, -.06), (.016, 0), (.062, .06), (.070, .125), (.075, .135), (.075, .155)], 'gls', (.56, y, .10), n=14, bone=j); [turned(s, [(.085, q * .15 - .012), (.085, q * .15 + .012)], 'gold', (.56, y, .10), n=14, bone=j) for q in (-1, 1)]; s.fx('sparkle', (.56, y, .10), n=3, spread=.08, rise=.12); [ball(s, (-.62, h + yy, .10), (r, r * .62, r * .9), mm, n=11, k=7) for yy, r, mm in ((.060, .105, 'stone'), (.165, .075, 'cloth2'), (.245, .050, 'cloth'))]; s.fx('halo', (-.62, h + .2, .12), size=.8, alpha=.3)


# ------------------------------------------------------------------ and the boards: what's chalked on them moves by itself a little
@prop('Hall', n=7, solid=.6, dens=36)
def ClassBoard(s, i):
    """A blackboard on legs of its own, the lesson half rubbed out, a duster going to and fro along its ledge."""
    W = SCHOOL[i]; W.on(s); s.paint('slate', 'velvet', C(('#33282c', '#24405a', '#2a2850', '#24443a', '#2a2438', '#3a2636', '#3a3a34')[i])); w, y0, y1 = 3.60, 1.05, 2.95; m = ('iron', 'palex', 'copper', 'woody', 'silver', 'gold', 'gold')[i]; mt = ('iron', 'palet', 'copper', 'woodt', 'silver', 'gold', 'gold')[i]; yc = (y0 + y1) / 2
    block(s, (0, yc, 0), (w, y1 - y0, .05), 'slate', .004); [block(s, (0, y, 0), (w + .20, .11, .10), 'woodx' if i not in (3, 4) else 'darkx', .016) for y in (y0, y1)]; [block(s, (q * w / 2, yc, 0), (.11, y1 - y0 + .10, .10), 'woody' if i not in (3, 4) else 'darky', .016) for q in (-1, 1)]; block(s, (0, y0 + .015, .10), (w - .10, .035, .14), 'woodx', .008); [ball(s, (q * w / 2, y, .055), .032, m if m != 'palex' and m != 'woody' else 'gold', n=9, k=5) for q in (-1, 1) for y in (y0, y1)]
    for q in (-1, 1):
        x = q * (w / 2 - .02)
        if i in (0, 5, 6):
            leg(s, (x, y0 + .02, 0), (x + q * .06, 0, .42), .040, style='scroll', mat='woodt', foot_mat='gold'); leg(s, (x, y0 + .02, 0), (x + q * .06, 0, -.36), .040, style='scroll', mat='woodt', foot_mat='gold')
        elif i == 1:
            s.tube([(x, y0, 0), (x, .0, 0)], .040, 'palet', n=8); s.tube(bend([(x, .040, -.44), (x, .022, 0), (x, .040, .40), (x, .15, .58), (x, .24, .50)], 9), .026, 'gold', n=6)
        elif i == 2:
            s.tube([(x, y0, 0), (x, .10, 0)], .030, 'darkt', n=8); s.tube([(x + math.sin(TAU * t * 7) * .080, .10 + (y0 - .14) * t, math.cos(TAU * t * 7) * .080) for t in np.linspace(0, 1, 57)], .013, 'copper', n=4, crease=80); s.tube([(x, .05, -.42), (x, .10, 0), (x, .05, .42)], .040, 'darkt', n=8); [ball(s, (x, .045, z), (.05, .045, .05), 'gold', n=8, k=5) for z in (-.42, .42)]
        elif i == 3:
            [s.tube(bend([(x, y0 + .05, 0), (x + q * .05, .60, z * .45), (x - q * .02, .25, z * .7), (x + q * .06, .0, z)], 7), [(0, .055), (1, .075)], 'woody', n=8, crease=80) for z in (-.36, .38)]; [blade(s, (x, y1, .02), (x + q * .22 * e, y1 + .16 + .05 * k, .06 * e), .12, 'leaf', .2, n=3) for k, e in enumerate((-1, .2, 1))]
        else:
            s.paint('bonec', 'velvet', C('#efe6d0')); [(s.tube([(x, y0, z * .25), (x, .08, z)], [.050, .034, .048], 'bonec', n=8), [ball(s, (x + e * .030, .045, z), .046, 'bonec', n=8, k=5) for e in (-1, 1)]) for z in (-.30, .32)]
    sg = ('flame', 'snow', 'bolt', 'leaf', 'ghost', 'moth', 'suit')[i]; c = ('#ffb070', '#c8ecff', '#ffe880', '#b0f090', '#a0f0d0', '#ffb0d0', '#fff0b0')[i]; W_ = '#f4f0e8'; z = .026
    s.stamp(sg if i != 6 else 'sun', (-1.05, yc + .10, z), .92, c, relief=0, deep=.02); [s.stamp(p, (x, yc + y, z), q, cc, relief=0, deep=.02, turn=t) for p, x, y, q, cc, t in ((('ember', 'drop', 'swirl', 'drop', 'moon', 'eye', 'moon')[i], .20, .42, .42, W_, 0), (('rune', 'snow', 'rune', 'petal', 'rune', 'crown', 'rune')[i], .20, -.30, .36, W_, 8), (('star', 'star', 'halo', 'sun', 'star', 'star', 'star')[i], 1.15, .50, .36, c, -10), ('rune', 1.42, -.05, .26, W_, 0), ('what', 1.0, -.38, .34, W_, 12))]
    s.decal(lambda T, names: chalk(T, i, yc))
    j = s.joint('Duster', (0, y0 + .06, .11)); s.move(j, 7.0, None, x=[-1.1, -.2, -.5, .9, 1.2, .3, -1.1], rz=[0, 2, -2, 2, 0]); block(s, (0, y0 + .062, .11), (.20, .07, .08), 'cloth', .010, bone=j); block(s, (0, y0 + .104, .11), (.18, .03, .06), 'woodx', .008, bone=j); [s.tube([(x, y0 + .043, .10 + .02 * (k % 2)), (x + .10, y0 + .043, .11)], .011, ('white', 'cloth2', 'red')[k % 3], n=6) for k, x in enumerate((-1.45, 1.38, 1.55))]; s.fx('dust', (0, y0 + .2, .14), n=4, spread=1.2, rise=.5, colour='#ffffff'); s.fx('letters', (.3, yc, .10), n=3, spread=.9, rise=.5, near=3.0, colour=c)
    if i in (0, 4):
        [candle(s, (q * w / 2, y1 + .055, 0), .16, .030, 'gold' if i == 0 else 'silver', halo=1.0) for q in (-1, 1)]
    elif i == 5:
        [(s.tube(bend([(q * w / 2, y1 + .04, 0), (q * (w / 2 + .16), y1 + .26, 0), (q * (w / 2 - .08), y1 + .34, 0)], 6), [(0, .035), (1, .010)], 'gold', n=7), ball(s, (q * w / 2, y1 + .07, 0), .055, 'gold', n=9, k=6)) for q in (-1, 1)]
    elif i == 6:
        s.paint('sund', 'glow', C('#ffd050'), hot=C('#fff8d0')); k = s.joint('Sun', (0, y1 + .20, 0)); s.move(k, 6.0, None, rz=[0, 8, 0, -8]); ball(s, (0, y1 + .20, 0), (.15, .15, .05), 'sund', n=14, k=7, bone=k); [s.tube([(math.sin(a) * .13, y1 + .20 + math.cos(a) * .13, 0), (math.sin(a) * .25, y1 + .20 + math.cos(a) * .25, 0)], [.030, .004], 'gold', n=5, bone=k) for a in np.linspace(0, TAU, 13)[:-1]]
    elif i == 1:
        s.paint('snw', 'velvet', C('#ffffff')); [ball(s, (x, y1 + .05, 0), (.26, r, .085), 'snw', n=12, k=6) for x, r in ((-1.5, .07), (-1.0, .10), (-.45, .07), (.1, .09), (.6, .06), (1.1, .10), (1.55, .07))]
    elif i == 2:
        [(s.tube([(q * w / 2, y1 + .04, 0), (q * w / 2, y1 + .34, 0)], [.020, .010], 'copper', n=6), ball(s, (q * w / 2, y1 + .37, 0), .050, 'gold', n=9, k=6)) for q in (-1, 1)]; s.fx('bolts', (0, y1 + .36, .02), n=2, size=.34, spread=1.6, rise=.02)


def chalk(T, i, yc):
    """Lines of handwriting and a diagram's arrows, on the slate only."""
    x, y, z = T.P[:, 0], T.P[:, 1] - yc, T.P[:, 2]; on = (z > .015) & (np.abs(x) < 1.72) & (np.abs(y) < .86); hand = np.zeros(len(x), bool)
    for k, (x0, x1, y0) in enumerate(((.50, 1.0, .72), (.50, .95, .60), (-.20, .80, -.62), (-.20, .62, -.74), (1.05, 1.62, .16), (-1.60, -.55, -.62), (-1.55, -.70, -.74))):
        hand |= (x > x0) & (x < x1) & (np.abs(y - y0 - .018 * np.sin(x * 95 + k)) < .012) & (np.sin(x * 31 + k * 2) > -.72)
    hand |= (np.abs(np.hypot(x + 1.05, y - .10) - .56) < .010) & (np.sin(np.arctan2(y, x + 1.05) * 14) > -.2); hand |= (np.abs(y - (.10 + .22 * (x + .40))) < .010) & (x > -.42) & (x < .0)
    rub = P_.noise(T.P * [1, 1, 0], 2.2, 7); T.rgb[on] = T.rgb[on] * (1 + .22 * (rub[on] - .4))[:, None]; h = hand & on; T.rgb[h] = T.rgb[h] * .25 + C('#f2eee4') * .75


# ------------------------------------------------------------------ for the markets
@prop('Hall', n=2, solid=.8, sit=[(0, .04, 0, .48)])
def HatChair(s, i):
    """An armchair that's a wizard's hat somebody very large left behind: the brim to sit on, the crown to lean against."""
    BREW.on(s); c, b = (('#5a3a9a', '#ffd070'), ('#2f7a6a', '#ffb04a'))[i]; s.paint('felt', 'cloth', C(c), motif='star', motif_size=.17, motif_color=b, folds=0); s.paint('feltd', 'cloth', dk(c, .7)); s.paint('patch', 'cloth', C(('#c84a72', '#e8c04a')[i]), motif='tartan', motif_size=.06, motif_color='#2a2040', motif2='#fff0c0'); n = 26
    brim = lambda k, y, up=.05: [(math.sin(a) * .60 * k * (1 + .05 * math.sin(3 * a + 1)), y + up * k * math.sin(2 * a + .6) + .035 * math.sin(5 * a), .04 + math.cos(a) * .56 * k * (1 + .05 * math.sin(3 * a + 1))) for a in np.linspace(0, TAU, n + 1)[:-1]]
    turned(s, [(.40, 0), (.43, .05), (.44, .22), (.42, .36)], 'feltd', (0, 0, .02), n=20); s.rings([brim(.60, .33, 0), brim(1.0, .36), brim(1.06, .385), brim(1.0, .41), brim(.62, .44, .01)], 'felt', cap0=False, crease=70); cushion(s, (0, .455, .06), (.80, .10, .68), 'cloth2', power=2.2, pipe='pipe')
    P = [(0, .40, -.20), (0, .62, -.30), (.02, .86, -.36), (.07, 1.08, -.36), (.18, 1.26, -.30), (.32, 1.34, -.20), (.42, 1.28, -.12)]; R_ = [.42, .36, .27, .19, .13, .075, .018]; j = s.joint('Crown', (0, .62, -.30)); t = s.joint('Tip', (.07, 1.08, -.36), 'Crown'); breathe(s, j, 4.6, .025); s.move(t, 4.0, None, rz=[0, -9, 0, 7], rx=[0, 6, 0, -4]); s.tube(bend(P, 14), [(0, R_[0]), (.18, R_[1]), (.36, R_[2]), (.52, R_[3]), (.68, R_[4]), (.85, R_[5]), (1, R_[6])], 'felt', n=16, crease=80, flat=(1, .80), bone=lambda p: [('Crown', max(0, min(1, (1.16 - p[1]) / .20))), ('Tip', max(0, min(1, (p[1] - .96) / .20)))])
    s.belt((0, .585, -.275), .385, .305, .10, .012, 'gold', n=22, bone='Crown'); layers(s, sized(star(1, .5), .085), [(.006, -.010), (0, 0), (.006, .010)], 'glow', (.42, 1.20, -.10), bone=t); s.tube([(.42, 1.29, -.12), (.42, 1.24, -.11)], .008, 'gold', n=4, bone=t); s.stamp('star', (-.20, .80, -.10), .20, C(('#ff9ac8', '#ffe08a')[i]), (-.45, .15, 1), relief=.2, deep=.16); s.fx('stars', (.30, 1.35, -.2), n=2, spread=.2, rise=.3); s.fx('sparkle', (0, .9, -.1), n=3, spread=.4, rise=.3)


@prop('Hall', n=2, solid=.8, sit=[(0, .06, 0, .46)])
def PawChair(s, i):
    """An armchair like the paw of something enormous and friendly: four toes to lean on, that squeeze one after another."""
    FAIR.on(s); c, p = (('#e8904c', '#ffd0c8'), ('#5a6a9a', '#ffb0d0'))[i]; fur(s, 'coat', c, freq=16.); s.paint('padp', 'velvet', C(p)); s.paint('clawm', 'glaze', C('#fff4dc'))
    s.rings([s.ring((0, y, z), a, b, 22, power=2.8) for y, z, a, b in ((0, .02, .44, .38), (.05, .02, .50, .44), (.24, .02, .52, .46), (.38, .01, .49, .43), (.44, 0, .40, .34))], 'coat', crease=80); cushion(s, (0, .43, .08), (.78, .11, .62), 'padp', power=2.4); s.rings([s.ring((0, y, z), a, b, 20, power=2.4) for y, z, a, b in ((.36, -.26, .46, .17), (.62, -.32, .47, .16), (.82, -.36, .40, .13), (.90, -.37, .24, .07))], 'coat', crease=80)
    for k, (x, y, r) in enumerate(((-.42, .80, .165), (-.16, .98, .185), (.16, .98, .185), (.42, .80, .165))):
        j = s.joint('Toe%d' % k, (x * .9, y - .14, -.34)); s.move(j, 3.6, .9, k * .24, rz=[0, x * -10, 0], tall=[1, .92, 1.05, 1]); ball(s, (x, y, -.34), (r * .92, r * 1.12, r * .80), 'coat', n=13, k=9, bone=j); ball(s, (x, y - .005, -.34 + r * .56), (r * .60, r * .76, r * .36), 'padp', n=11, k=6, bone=j); s.tube([(x, y + r * .98, -.36), (x * 1.04, y + r * 1.32, -.32)], [.030, .005], 'clawm', n=6, bone=j)
    [ball(s, (q * .47, .40, .02), (.10, .10, .30), 'coat', n=11, k=7) for q in (-1, 1)]; s.fx('hearts', (0, 1.1, -.2), n=1, near=2.0, spread=.2); s.fx('sparkle', (0, .8, 0), n=2, spread=.4, rise=.3)


# ------------------------------------------------------------------ great things hung in the high rooms
@prop('Hall', ground=None, fix='ceiling')
def MirrorBall(s):
    """The ballroom's star: a great many-cornered mirror on a chain, turning, throwing its light about."""
    SWAN.on(s); s.paint('mirr', 'gem', C('#c8d4ff'), glow=.35); s.paint('mirp', 'gem', C('#ff9ad8'), glow=.35); j = hung(s, -.95, 0., 'gold', .09, .013, by=1.5, every=6.0); t = s.joint('Ball', (0, -.95, 0), j); spin(s, t, 14.); turned(s, [(.03, -.93), (.05, -.98), (.12, -1.01), (.15, -1.07)], 'gold', n=14, bone=t); ball(s, (0, -1.52, 0), .52, 'mirr', n=14, k=9, bone=t, crease=5)
    P = [np.array(p, float) for p in ((0, 1, 0), (0, -1, 0))] + [np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)]) for b, n, o in ((.52, 5, 0), (-.52, 5, .628)) for a in np.linspace(0, TAU, n + 1)[:-1] + o]
    [s.tube([np.array([0, -1.52, 0]) + p * .46, np.array([0, -1.52, 0]) + p * (.86 if k > 1 else .78)], [.15, .004], 'mirp' if k % 2 else 'mirr', n=5, crease=5, bone=t) for k, p in enumerate(P) if k != 0]; s.fx('halo', (0, -1.52, 0), size=4.2, alpha=.36, colour='#f0d0ff'); s.fx('sparkle', (0, -1.52, 0), n=9, spread=.9, rise=.8, colour='#ffffff'); s.fx('sparkle', (0, -3.4, 0), n=9, spread=3.0, rise=1.2, colour='#ffc8f0')


@prop('Hall', ground=None, fix='ceiling')
def GreatOrrery(s):
    """The observatory's heavens: a brass sun on a rod from the dome with its planets carried round it on arms, each at its own pace."""
    SKY.on(s); s.paint('sunb', 'glow', C('#ffc840'), hot=C('#fff6c8')); L = 2.2; turned(s, [(.30, 0), (.28, -.05), (.10, -.10), (.05, -.16)], 'gold', n=20); s.tube([(0, -.05, 0), (0, -L, 0)], .035, 'gold', n=8); ball(s, (0, -L * .5, 0), .075, 'gold', n=10, k=6); y = -L - .42; ball(s, (0, y, 0), .44, 'sunb', n=18, k=11); [s.tube([(math.sin(a) * .40, y + math.cos(a) * .40, 0), (math.sin(a) * (.66 + .10 * (k % 2)), y + math.cos(a) * (.66 + .10 * (k % 2)), 0)], [.075, .005], 'gold', n=5) for k, a in enumerate(np.linspace(0, TAU, 13)[:-1])]; s.fx('halo', (0, y, 0), size=4.4, alpha=.42, colour='#ffd880')
    kinds = ((.95, '#e8704a', .11, 9., 0), (1.45, '#5ab0e8', .17, 14., 1), (2.05, '#d8a86a', .24, 21., 2), (2.70, '#8a6ae0', .19, 30., 3), (3.30, '#6ad0a8', .15, 42., 4))
    for k, (R_, c, r, T, q) in enumerate(kinds):
        s.paint('pl%d' % k, 'glaze', C(c), motif='bands' if k == 2 else 'waves', motif_size=.10, motif_color=lt(c, .5)); yk = -.72 - .26 * k; a0 = k * 2.1; d = np.array([math.sin(a0), 0, math.cos(a0)]); j = s.joint('Arm%d' % k, (0, yk, 0)); spin(s, j, T); s.ringtube((0, yk, 0), .050, .022, 'gold', n=12, k=5, rot=(90, 0, 0), crease=80, bone=j); e = d * R_; s.tube(bend([d * .04 + [0, yk, 0], d * R_ * .6 + [0, yk - .04, 0], e + [0, yk - .16, 0], e + [0, y + r + .02, 0]], 9), [(0, .020), (1, .012)], 'gold', n=6, crease=80, bone=j); b = s.joint('Orb%d' % k, e + [0, y, 0], j); spin(s, b, 7. + k); ball(s, e + [0, y, 0], r, 'pl%d' % k, n=14, k=9, bone=b); s.tube([e + [0, y + r + .03, 0], e + [0, y + r - .02, 0]], .020, 'gold', n=6, bone=j)
        if k == 2:
            s.rings([s.ring(e + [0, y + yy, 0], q_, q_, 24) for yy, q_ in ((-.008, r * .86), (-.008, r * 1.75), (.008, r * 1.75), (.008, r * .86))], 'cloth2', cap0=False, cap1=False, crease=30, bone=b)
        elif k in (1, 3):
            [(s.tube([e + [0, y, 0], e + np.array([math.sin(m) * r * 1.9, y + .03, math.cos(m) * r * 1.9]) * [1, 1, 1]], .006, 'gold', n=4, bone=b), ball(s, e + np.array([math.sin(m) * r * 1.9, y + .03, math.cos(m) * r * 1.9]), r * .26, 'white', n=8, k=5, bone=b)) for m in ((.4,) if k == 1 else (.4, 2.6))]
        s.fx('sparkle', e + [0, y, 0], 'Arm%d' % k, n=2, spread=r * 1.4, rise=r)
    s.fx('stars', (0, y, 0), n=6, spread=3.0, rise=.6)
