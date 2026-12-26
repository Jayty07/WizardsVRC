"""Smoldering Brand. A badger smith and the smithy he works in. He draws a brand out of the forge, beats it white-hot with three blows, tosses it up and
bats it across the ring with his hammer; what it leaves on whoever it hits is his mark, still burning."""
from psxkit.shop import *

NAME = 'SmolderingBrand'


def smith():
    """Modelled facing -Z. The hammer's in his right hand (-x), the iron in his left."""
    s = Sculpt('Smith'); s.about = True; s.crease = 50
    s.paint('fur', 'fur', C(.42, .38, .42)); s.paint('chest', 'fur', C(.88, .82, .74)); s.paint('face', 'fur', C(.95, .91, .85)); s.paint('hide', 'fur', C(.14, .12, .16)); s.paint('black', 'fur', C(.15, .13, .17))
    s.paint('apron', 'leather', C(.45, .25, .14), stitch=1); s.paint('glove', 'leather', C(.30, .18, .13)); s.paint('boot', 'leather', C(.22, .14, .11)); s.paint('slacks', 'cloth', C(.30, .28, .38)); s.paint('scarf', 'cloth', C(.84, .18, .10)); s.paint('spots', 'plain', C(1, .92, .78))
    s.paint('iron', 'metal', C(.44, .44, .50)); s.paint('brass', 'metal', C(.95, .70, .28)); s.paint('haft', 'wood', C(.60, .38, .20)); s.paint('glass', 'glass', C(.30, .62, .66)); s.paint('nose', 'plain', C(.08, .06, .08)); s.paint('mouth', 'plain', C(.42, .10, .14)); s.paint('tooth', 'plain', C(.98, .95, .84)); s.paint('hot', 'glow', C(1, .50, .12), hot=C(1, .95, .6), cool=C(.92, .16, .04))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, .60, 0)), ('Belly', 'Hips', (0, .80, 0)), ('Chest', 'Belly', (0, 1.10, .02)), ('Head', 'Chest', (0, 1.44, -.02)), ('Jaw', 'Head', (0, 1.50, -.10)), ('Beard', 'Jaw', (0, 1.43, -.30)), ('Beard2', 'Beard', (0, 1.27, -.36)), ('Knot', 'Head', (0, 1.74, .26)), ('Eye', 'Head', (0, 1.66, -.24))):
        s.bone(n, at, up)
    girth = [(.40, .28), (.52, .39), (.66, .455), (.84, .475), (1.04, .435), (1.24, .375), (1.38, .25), (1.46, .16)]; R = lambda y: curve(girth, y); trunk = across([('Hips', -9), ('Belly', .74), ('Chest', 1.10)], 1, .24)
    s.loft([((0, y, -.05 * math.sin((y - .4) * 3)), r, r * (.98 if y < 1 else .90)) for y, r in girth], 'fur', n=14, bone=trunk)
    s.blob((0, .98, -.20), (.33, .36, .27), 'chest', n=10, k=6, bone=trunk)
    front = lambda a, y, k: vec(math.sin(a) * (R(y) + k), y, -math.cos(a) * (R(y) * .97 + k) - .05 * math.sin((y - .4) * 3) - .02)                  # his apron, split below the belt, with a pocket for his nails
    s.sheet(lambda u, v: front(math.radians(lerp(-62, 62, u) * (.62 if v > .82 else 1)), lerp(.30, 1.30, v), .035 + .05 * max(0, .25 - v)), 9, 7, .022, 'apron', edge='brass', bone=trunk)
    s.belt((0, .70, -.045), .487, .478, .085, .022, 'glove', n=14, bone='Hips'); s.box((0, .70, -.535), (.15, .13, .035), 'brass', bevel=.02, bone='Hips'); s.box((.20, .55, -.455), (.17, .14, .05), 'glove', rot=(0, -24, 0), bevel=.015, bone='Hips')
    for i in range(4):
        s.spike((.145 + .035 * i, .60, -.475 + .02 * i), (.14 + .036 * i, .70, -.49 + .02 * i), .010, 'iron', n=4, steps=1, bone='Hips')
    for side, x in SIDES:
        s.tube([front(math.radians(38 * x), 1.29, .035), (x * .27, 1.42, -.10), (x * .20, 1.44, .12), (x * .10, 1.20, .33)], .022, 'apron', n=4, flat=(1.6, .6), bone='Chest')
        # short thick legs in slacks, boots with iron toes
        T, K, A = (x * .20, .58, .0), (x * .235, .36, -.05), (x * .235, .15, .01); leg = chain([T, K, A], ['Thigh' + side, 'Shin' + side, 'Boot' + side], soft=.3); s.bone('Thigh' + side, T, 'Hips'); s.bone('Shin' + side, K, 'Thigh' + side); s.bone('Boot' + side, A, 'Shin' + side)
        s.tube([T, K, A], [.185, .155, .125], 'slacks', n=9, bone=leg); s.loft([((x * .235, 0, -.05), .135, .19), ((x * .235, .08, -.05), .135, .19), ((x * .235, .15, .0), .125, .135), ((x * .235, .24, .01), .145, .15), ((x * .235, .26, .01), .12, .12)], 'boot', n=9, bone='Boot' + side); s.blob((x * .235, .055, -.18), (.115, .062, .085), 'iron', n=8, k=4, bone='Boot' + side)
        # arms like barrels, thickest below the elbow; long gloves
        S, E, W = (x * .40, 1.25, .01), (x * .60, 1.00, .06), (x * .58, .80, -.16); arm = chain([S, E, W], ['Arm' + side, 'Fore' + side, 'Hand' + side], soft=.28); s.bone('Arm' + side, S, 'Chest'); s.bone('Fore' + side, E, 'Arm' + side); s.bone('Hand' + side, W, 'Fore' + side)
        s.blob(S, (.165, .17, .165), 'fur', n=9, k=5, bone='Arm' + side); s.tube(bend([S, E, W], 5), even([.140, .118, .110]), 'fur', n=9, bone=arm); d = (vec(*W) - vec(*E)); d /= np.linalg.norm(d); w = vec(*W)
        s.tube([lerp(vec(*E), w, .22), lerp(vec(*E), w, .55), w + d * .03], [.158, .150, .112], 'glove', n=10, bone=arm); s.tube([lerp(vec(*E), w, .16), lerp(vec(*E), w, .24)], [.175, .172], 'apron', n=10, bone='Fore' + side); h = w + d * .11
        s.blob(h, (.112, .105, .118), 'glove', n=9, k=5, bone='Hand' + side); s.tube([h + [-x * .085, .02, .02], h + [-x * .09, .035, -.07], h + [-x * .02, .055, -.125]], [.044, .042, .034], 'glove', n=6, bone='Hand' + side); H = h
        if side == 'R':                 # the hammer: a head as big as his own fist
            s.tube([H + [0, -.20, 0], H + [0, .66, 0]], [.027, .032], 'haft', n=7, bone='HandR'); top = H + vec(0, .70, 0); s.box(top, (.17, .19, .40), 'iron', bevel=.035, bone='HandR'); s.box(top + [0, 0, -.21], (.20, .22, .055), 'iron', bevel=.02, bone='HandR'); s.box(top + [0, 0, .21], (.20, .22, .055), 'iron', bevel=.02, bone='HandR'); s.belt(top, .09, .09, .05, .02, 'brass', n=4, bone='HandR'); s.bone('Face', top + [0, 0, -.24], 'HandR'); s.blob(H + [0, -.215, 0], .036, 'brass', n=7, k=4, bone='HandR')
        else:                           # the iron, straight out before him; its end is what's hot
            s.bone('Iron', H, 'HandL'); s.tube([H + [0, 0, .26], H + [0, 0, -.62]], .020, 'iron', n=6, bone='Iron'); s.tube([H + [0, 0, .10], H + [0, 0, .28]], .034, 'haft', n=7, bone='Iron'); e = H + vec(0, 0, -.74); s.ringtube(e, .125, .028, 'hot', n=12, k=5, rot=(90, 0, 0), bone='Iron'); s.tube([e + [0, 0, .115], e + [-.03, 0, .02], e + [.035, 0, -.03], e + [0, 0, -.115]], [.012, .030, .024, .012], 'hot', n=5, bone='Iron'); s.bone('Tip', e, 'Iron')
    # his head: a long white wedge with two black bars through the eyes
    along(s, [(.25, 1.63, .10, .10, .10), (.17, 1.645, .235, .205, .20), (.03, 1.65, .285, .235, .225), (-.12, 1.625, .262, .20, .19), (-.24, 1.58, .190, .135, .115), (-.36, 1.555, .125, .088, .062), (-.455, 1.55, .075, .055, .040)], 'face', n=14, bone='Head', power=2.2)
    along(s, [(.02, 1.485, .165, .03, .055), (-.12, 1.478, .170, .03, .055), (-.26, 1.482, .118, .026, .045), (-.37, 1.492, .078, .020, .032), (-.41, 1.497, .030, .012, .016)], 'chest', n=10, bone='Jaw'); s.blob((0, 1.505, -.17), (.125, .028, .19), 'mouth', n=9, k=3, bone='Head'); s.blob((0, 1.555, -.47), (.046, .038, .032), 'nose', n=8, k=4, bone='Head')
    [s.spike((x * .062, 1.485, -.355), (x * .066, 1.548, -.372), .015, 'tooth', n=4, steps=1, bone='Jaw') for x in (-1, 1)]

    def bars(T, names):
        x, y, z = np.abs(T.P[:, 0]), T.P[:, 1], T.P[:, 2]; w = .045 + .13 * np.clip((z + .30) / .50, 0, 1); f = (T.mat == names.index('face')) & (y > 1.50); b = f & (x > w) & (x < w + .055 + .07 * np.clip((z + .42) / .35, 0, 1)) & (z < .17) & (z > -.41); T.rgb[b] = T.rgb[b] * [.17, .15, .19]; T.rgb[(T.mat == names.index('face')) & (z > .17)] *= [.50, .46, .52]
    s.decal(bars); eyes(s, (.135, 1.665, -.215), .056, (1, .72, .22), lid=.72, bone='Head', out=.30)
    for x in (-1, 1):
        s.blob((x * .235, 1.81, .08), (.075, .085, .040), 'black', n=8, k=5, bone='Head', rot=(0, 0, -x * 24)); s.blob((x * .240, 1.812, .058), (.046, .056, .030), 'chest', n=7, k=4, bone='Head', rot=(0, 0, -x * 24)); s.tube([(x * .045, 1.735, -.225), (x * .13, 1.775, -.205), (x * .215, 1.735, -.14)], [.020, .034, .014], 'black', n=5, bone='Head')
        s.spike((x * .20, 1.60, -.12), (x * .37, 1.50, .02), .075, 'face', n=5, steps=2, bone='Head', curl=(0, -.03, .02)); s.tube([(x * .06, 1.535, -.42), (x * .15, 1.51, -.41), (x * .22, 1.545, -.35)], [.026, .024, .004], 'chest', n=5, bone='Head')
    # a beard in one braid, ringed with brass; a red kerchief knotted behind; goggles pushed up on it
    s.spike((0, 1.50, -.30), (0, 1.10, -.44), .125, 'chest', n=8, steps=4, flat=(1.25, .8), bone=chain([(0, 1.43, -.30), (0, 1.27, -.36)], ['Beard', 'Beard2'], soft=.4)); s.belt((0, 1.215, -.40), .068, .054, .045, .014, 'brass', n=9, bone='Beard2')
    s.blob((0, 1.665, .035), (.305, .265, .262), 'scarf', n=14, k=8, bone='Head', shape=lambda q: np.array([q[0], max(q[1], .105 + .10 * q[2] / .26 * -1 if q[2] < 0 else .105 - .16 * q[2] / .26), q[2]])); s.blob((0, 1.75, .275), .052, 'scarf', n=7, k=4, bone='Knot')
    [s.slab([(-.045, 0), (.045, 0), (.085, -.24), (0, -.20), (-.07, -.27)], .014, 'scarf', c=(x * .05, 1.745, .285), rot=(-24, 0, x * 30), bone='Knot') for x in (-1, 1)]
    s.belt((0, 1.79, .02), .262, .246, .045, .012, 'glove', n=14, tilt=(-14, 0, 0), bone='Head')
    for x in (-1, 1):
        s.ringtube((x * .088, 1.842, -.205), .066, .022, 'brass', n=11, k=5, rot=(-22, 0, 0), bone='Head'); s.blob((x * .088, 1.842, -.205), (.060, .060, .022), 'glass', n=9, k=4, rot=(-22, 0, 0), bone='Head')
    return s


def hammering(s):
    r = Reel(s, dict(Stoke=2.0, Beat=5.0, Wait=2.4, Bat=2.1, Quench=1.5), loops=('Wait',), legs=dict(L=('ThighL', 'ShinL', 'BootL'), R=('ThighR', 'ShinR', 'BootR')), arms=dict(L=('ArmL', 'ForeL', 'HandL'), R=('ArmR', 'ForeR', 'HandR')), springs=[(['Beard', 'Beard2'], (.16, .20, .004)), (['Knot'], (.14, .18, .003))])
    # bent into the forge's mouth, feeling about for it; he hauls the iron out, and swings about with it held up before his face
    a = r['Stoke']; a.k('Chest', rx=[(0, 34), (.30, 38), (.40, 40), (.56, -12), (.74, 4), (1, 0)], ry=[(0, 0), (.12, 7), (.24, -7), (.36, 0)]); a.k('Head', rx=[(0, -16), (.38, -18), (.56, 10), (.78, 14), (1, 0)]); a.k('Hips', y=[(0, -.05), (.4, -.07), (.58, .02), (1, 0)])
    a.k('ArmL', rx=[(0, -86), (.36, -92), (.54, -64), (.74, -78), (1, -34)], rz=[(0, 0), (.6, -14), (1, 0)]); a.k('ForeL', rx=[(0, -6), (.38, 0), (.58, -58), (.8, -60), (1, -30)]); a.grip('L', on=None, rx=[(0, 8), (.38, 14), (.58, -58), (.80, -52), (1, -8)], rz=[(.5, 0), (.62, 0)]); a.k('ArmR', rx=[(0, 12), (.4, 16), (.62, -30), (.8, -10), (1, -10)], rz=[(0, 14), (.6, 10), (1, 4)]); a.grip('R', on=None, rx=[(0, 96), (.5, 96), (.8, 34), (1, 18)])
    a.foot('R', [(.44, (0, 0, 0)), (.52, (0, .16, 0)), (.60, (0, 0, 0))]); a.foot('L', [(.56, (0, 0, 0)), (.64, (0, .16, 0)), (.72, (0, 0, 0))])
    # three blows on it, each heavier than the last; he holds it up to look along it, and whirls it alight round his head
    b = r['Beat']; hits = (.16, .29, .42)
    b.k('ArmL', rx=[(0, -34), (.07, -40), (.47, -40), (.56, -150), (.88, -158), (1, -30)], rz=[(0, 0), (.07, 16), (.47, 16), (.56, -8), (1, 0)]); b.k('ForeL', rx=[(0, -30), (.07, -44), (.47, -44), (.56, -8), (.88, -8), (1, -30)]); b.grip('L', on=None, rx=[(0, -8), (.07, 12), (.47, 12), (.55, -84), (.90, -84), (1, -8)], ry=[(.07, 16), (.47, 16), (.56, 0), (.62, 0), (.88, 1080), (1, 1080)])
    v = [(0, -10)]; f = [(0, -20)]; g = [(0, 18)]; c = [(0, 0)]; h = [(0, 0)]; y = [(0, 0)]
    for i, k in enumerate(hits):
        up = 1 + .10 * i; v += [(k - .055, -168 * up), (k - .022, -176 * up), (k, -58), (k + .022, -64)]; f += [(k - .05, -60), (k, -10), (k + .03, -26)]; g += [(k - .05, -56), (k - .02, -60), (k, 86), (k + .03, 74)]; c += [(k - .045, -9 * up), (k, 17 * up), (k + .04, 9)]; h += [(k - .04, -6), (k + .004, 14), (k + .05, 6)]; y += [(k - .03, .05), (k + .006, -.055 * up), (k + .05, -.01)]
    b.k('ArmR', rx=v + [(.52, -30), (.62, -12), (1, -10)], ry=[(.06, 0), (.10, -22), (.45, -22), (.52, 0)]); b.k('ForeR', rx=f + [(.54, -70), (.9, -70), (1, -20)]); b.grip('R', on=None, rx=g + [(.52, 10), (1, 18)]); b.k('Chest', rx=c + [(.50, 0), (.58, -10), (.88, -10), (1, 0)]); b.k('Head', rx=h + [(.50, 0), (.58, -20), (.88, -22), (1, 0)]); b.k('Hips', y=y + [(.54, -.02), (.60, -.06), (.88, -.06), (1, 0)])
    b.k('Jaw', rx=[(.60, 0), (.64, 30), (.70, 14), (.74, 30), (.80, 14), (.84, 30), (.90, 0)]); b.k('Chest', y=[(.62, 0), (.66, .02), (.70, 0), (.74, .02), (.80, 0), (.84, .02), (.90, 0)]); b.foot('L', [(.50, (0, 0, 0)), (.55, (0, .15, .1)), (.60, (0, 0, .20)), (.90, (0, 0, .20)), (.95, (0, .08, .1)), (1, (0, 0, 0))])
    # the hammer dandled on his shoulder, the iron turned over and over
    w = r['Wait']; w.w('Belly', rx=(1.6, 2)); w.w('Head', rx=(3, 2, .3), ry=(7, 1)); w.k('ArmR', rx=[(0, -10), (.25, -20), (.5, -10), (.75, -20), (1, -10)]); w.k('ForeR', rx=[(0, -20), (.25, -34), (.5, -20), (.75, -34), (1, -20)]); w.k('ArmL', rx=-34); w.k('ForeL', rx=-30); w.grip('L', on=None, rx=-8, rz=[(0, 0), (.5, 180), (1, 360)]); w.grip('R', on=None, rx=[(0, 18), (.25, 8), (.5, 18), (.75, 8), (1, 18)])
    # up it goes; he squares to it like a batsman, and hits it on the way down (.5)
    t = r['Bat']; t.k('ArmL', rx=[(0, -34), (.10, -14), (.19, -150), (.26, -160), (.38, -100), (.50, -70), (.66, 30), (1, 0)], rz=[(.3, 0), (.42, -26), (.52, -30), (.8, 0)]); t.k('ForeL', rx=[(0, -30), (.12, -50), (.19, -6), (.36, -60), (.5, -40), (.7, -20), (1, -10)]); t.grip('L', on=None, rx=[(0, -8), (.10, 14), (.19, -70), (.3, 0), (1, 0)])
    t.k('ArmR', rx=[(0, -10), (.16, -20), (.36, -80), (.45, -78), (.50, -88), (.60, -92), (.80, -40), (1, -6)], ry=[(.14, 0), (.36, 82), (.45, 90), (.50, -6), (.58, -96), (.80, -30), (1, 0)]); t.k('ForeR', rx=[(0, -20), (.36, -70), (.46, -60), (.50, -4), (.62, -40), (1, -20)]); t.grip('R', on='Chest', rx=[(0, 18), (.30, 20), (.44, 30), (.50, 88), (.62, 84), (1, 18)], ry=[(.14, 0), (.36, 96), (.45, 110), (.50, 0), (.60, -108), (.85, -20), (1, 0)])
    t.k('Chest', ry=[(.10, 0), (.36, 46), (.45, 52), (.50, -8), (.60, -54), (.86, -10), (1, 0)], rx=[(.1, 0), (.2, -12), (.44, 4), (.6, 8), (1, 0)]); t.k('Hips', ry=[(.1, 0), (.36, 18), (.45, 20), (.56, -24), (.86, -6), (1, 0)], y=[(.1, 0), (.40, -.08), (.5, -.04), (1, 0)]); t.k('Head', rx=[(.1, 0), (.24, -34), (.42, -6), (.55, -4), (1, 0)], ry=[(.2, 0), (.40, -52), (.5, 0), (.6, 40), (.9, 0)]); t.foot('L', [(.24, (0, 0, 0)), (.32, (0, .22, .05)), (.42, (0, .20, .20)), (.49, (0, 0, .34)), (.80, (0, 0, .34)), (.92, (0, 0, 0))])
    # a hand up to shade his eyes; he laughs; and into the barrel with the hammer
    q = r['Quench']; q.k('ArmL', rx=[(0, 0), (.10, -128), (.30, -128), (.44, 0)], rz=[(.04, 0), (.10, -20), (.30, -20), (.4, 0)]); q.k('ForeL', rx=[(0, -10), (.10, -86), (.30, -86), (.44, -10)]); q.k('Jaw', rx=[(.10, 0), (.16, 26), (.20, 8), (.25, 26), (.30, 8), (.36, 0)]); q.k('Bob', ry=[(.34, 0), (.52, 64), (1, 64)]); q.foot('R', [(.36, (0, 0, 0)), (.42, (0, .14, 0)), (.48, (0, 0, 0))]); q.foot('L', [(.44, (0, 0, 0)), (.50, (0, .12, 0)), (.55, (0, 0, 0))])
    q.k('ArmR', rx=[(0, -6), (.36, -20), (.50, -172), (.60, -60), (1, -56)]); q.k('ForeR', rx=[(0, -20), (.5, -30), (.60, -6), (1, -6)]); q.grip('R', on=None, rx=[(0, 18), (.36, 20), (.50, -30), (.60, 172), (1, 172)]); q.k('Chest', rx=[(.36, 0), (.50, -14), (.60, 30), (1, 26)]); q.k('Head', rx=[(.08, 0), (.16, -12), (.34, -4), (.60, 0), (1, 6)])
    return r.after('Beat', 'Stoke').into('Beat', 'Wait').like('Bat', 'Wait').after('Quench', 'Bat')


def smithy():
    """The place, in the game's own measure: he stands on 0, 0, 0 with his face to +Z; +X is his right. Each piece has a joint to come up by."""
    s = Sculpt('Smithy'); s.crease = 46
    s.paint('flag', 'stone', C(.40, .37, .42), crack=5.); s.paint('flagB', 'stone', C(.33, .30, .36), crack=5.); s.paint('brick', 'masonry', C(.56, .27, .20), size=(.26, .11)); s.paint('cap', 'stone', C(.50, .45, .46)); s.paint('soot', 'plain', C(.13, .10, .11), brush=.2); s.paint('coal', 'stone', C(.16, .13, .15)); s.paint('ember', 'glow', C(1, .36, .06), hot=C(1, .86, .36), cool=C(.72, .08, .02)); s.paint('flame', 'glow', C(1, .56, .12), hot=C(1, .96, .62), cool=C(.95, .20, .04))
    s.paint('iron', 'metal', C(.34, .34, .41)); s.paint('steel', 'metal', C(.62, .63, .70)); s.paint('oak', 'wood', C(.46, .29, .17)); s.paint('oakB', 'wood', C(.36, .22, .13)); s.paint('hide', 'leather', C(.48, .28, .17)); s.paint('water', 'gem', C(.22, .48, .60)); s.paint('lamp', 'glow', C(1, .72, .30), hot=C(1, .96, .7)); s.paint('rope', 'rope', C(.70, .56, .36))
    rng = np.random.RandomState(5)      # flags of all sizes, laid like a fan round the anvil
    for i in range(15):
        a = i * 2.4; r = 2.25 * math.sqrt((i + .35) / 15); c = vec(math.sin(a) * r, 0, .10 + math.cos(a) * r); k = .50 + .16 * rng.rand(); s.bone('Flag%d' % i, c); P = [(math.cos(q) * k * (.82 + .3 * rng.rand()), math.sin(q) * k * (.82 + .3 * rng.rand())) for q in np.linspace(0, TAU, 8)[:-1]]
        s.slab(P, .13, 'flag' if i % 3 else 'flagB', c=c + [0, -.02 + .02 * rng.rand(), 0], rot=(90, 0, 0), bulge=.02, bone='Flag%d' % i)
    f = vec(-1.72, 0, .15); s.bone('Forge', f)          # the forge: a brick hearth open to the smith, a hood drawn up into its chimney
    s.box(f + [0, .36, 0], (1.05, .72, 1.36), 'brick', bevel=.03, bone='Forge'); s.box(f + [.03, .755, 0], (1.16, .09, 1.48), 'cap', bevel=.02, bone='Forge'); s.box(f + [-.43, 1.16, 0], (.20, .74, 1.30), 'brick', bone='Forge'); [s.box(f + [-.06, 1.16, z], (.72, .74, .18), 'brick', bone='Forge') for z in (-.56, .56)]; s.box(f + [-.32, 1.10, 0], (.03, .58, .94), 'soot', bone='Forge')
    s.box(f + [.0, 1.57, 0], (1.14, .13, 1.44), 'cap', bevel=.03, bone='Forge'); s.loft([(f + [-.02, 1.62, 0], .54, .70), (f + [-.10, 1.98, 0], .38, .46), (f + [-.16, 2.30, 0], .27, .30), (f + [-.16, 2.86, 0], .25, .28)], 'brick', n=8, power=5, bone='Forge'); s.loft([(f + [-.16, 2.86, 0], .32, .35), (f + [-.16, 2.98, 0], .32, .35), (f + [-.16, 2.95, 0], .20, .22)], 'cap', n=8, power=5, bone='Forge'); s.box(f + [.565, .40, 0], (.02, .34, .50), 'soot', bevel=.0, bone='Forge'); s.tube([f + [.59, .62, -.62], f + [.59, .62, .62]], .022, 'steel', n=6, bone='Forge')
    [s.tube([f + [.52, .62, z], f + [.60, .62, z]], .018, 'steel', n=5, bone='Forge') for z in (-.5, .5)]
    for i in range(16):
        a = i * 2.4; r = .34 * math.sqrt(i / 16); s.blob(f + [.06 + math.sin(a) * r, .82 + .07 * (1 - i / 16) + .015 * (i % 2), math.cos(a) * r * 1.2], .085 + .02 * (i % 3), 'coal' if i % 3 == 0 else 'ember', n=6, k=4, bone='Forge')
    s.bone('Fire', f + [.04, .84, 0], 'Forge')
    for i in range(9):
        a = i * TAU / 9 + .3; r = .20 if i % 3 else .05; s.spike(f + [.04 + math.sin(a) * r, .82, math.cos(a) * r * 1.25], f + [.04 + math.sin(a) * r * .5, 1.20 + .12 * ((i * 7) % 4), math.cos(a) * r * .8], .105, 'flame', n=5, steps=2, bone='Fire', curl=(.02, 0, .03 * (-1) ** i))
    b = vec(-1.80, 0, -1.32); s.bone('Stand', b); s.bone('Bellows', b + [0, .74, -.42], 'Stand')         # its bellows: a pear of two boards and a pleated bag, on trestles, the snout in the bricks
    pear = [(0, .62), (.09, .56), (.13, .30), (.30, .0), (.33, -.24), (.22, -.44), (0, -.50), (-.22, -.44), (-.33, -.24), (-.30, .0), (-.13, .30), (-.09, .56)]
    s.slab([(x, z) for x, z in pear], .05, 'oak', c=b + [0, .56, 0], rot=(90, 0, 0), bone='Stand'); s.slab([(x * 1.0, z) for x, z in pear], .05, 'oakB', c=b + [0, .93, -.02], rot=(80, 0, 0), bone='Bellows'); s.loft([(b + [0, .58, -.14], .27, .32), (b + [0, .66, -.14], .22, .27), (b + [0, .74, -.15], .28, .33), (b + [0, .82, -.15], .22, .27), (b + [0, .92, -.16], .27, .32)], 'hide', n=11, bone=across([('Stand', -9), ('Bellows', .74)], 1, .3))
    s.tube([b + [0, .60, .44], b + [.02, .64, .90]], [.075, .050], 'iron', n=7, bone='Stand'); [s.tube([b + [x, .54, z], b + [x * 1.25, 0, z * 1.15]], .036, 'oakB', n=5, bone='Stand') for x in (-.22, .22) for z in (-.30, .24)]; s.tube([b + [0, 1.0, -.50], b + [0, 1.03, -.80]], .026, 'oak', n=6, bone='Bellows')
    a = vec(.02, 0, .92); s.bone('Anvil', a)            # the anvil on its stump, horn to his right
    s.loft([(a, .36, .34), (a + [0, .06, 0], .33, .31), (a + [0, .47, 0], .30, .285), (a + [0, .50, 0], .27, .26)], 'oak', n=11, bone='Anvil'); s.belt(a + [0, .36, 0], .315, .298, .05, .015, 'iron', n=11, bone='Anvil'); s.box(a + [0, .55, 0], (.42, .10, .30), 'iron', bevel=.025, bone='Anvil', taper=(.74, .74)); s.box(a + [0, .64, 0], (.26, .12, .17), 'iron', bone='Anvil'); s.box(a + [-.02, .75, 0], (.62, .13, .23), 'iron', bevel=.02, bone='Anvil'); s.box(a + [-.02, .822, 0], (.60, .02, .21), 'steel', bone='Anvil'); s.spike(a + [.27, .755, 0], a + [.62, .79, 0], .085, 'steel', n=8, steps=2, bone='Anvil')
    [s.spike(a + [.20 * math.sin(q), .50, .20 * math.cos(q)], a + [.20 * math.sin(q), .535, .20 * math.cos(q)], .02, 'steel', n=5, steps=1, bone='Anvil') for q in (.6, 2.2, 3.8, 5.4)]
    q = vec(1.42, 0, .42); s.bone('Barrel', q)          # the barrel he quenches in
    s.loft([(q, .27, .27), (q + [0, .30, 0], .335, .335), (q + [0, .66, 0], .285, .285), (q + [0, .655, 0], .25, .25), (q + [0, .56, 0], .255, .255)], 'oak', n=13, cap1=False, bone='Barrel'); s.blob(q + [0, .565, 0], (.262, .012, .262), 'water', n=12, k=3, bone='Barrel'); [s.belt(q + [0, y, 0], r, r, .045, .012, 'iron', n=13, bone='Barrel') for y, r in ((.09, .30), (.52, .314))]
    k = vec(0, 0, -1.62); s.bone('Rack', k)             # behind him, what he hangs his tools on
    for x in (-1.05, 1.05):
        s.box(k + [x, 1.08, 0], (.13, 2.16, .13), 'oakB', bevel=.015, bone='Rack'); s.box(k + [x, .06, 0], (.34, .12, .34), 'cap', bevel=.03, bone='Rack'); s.tube([k + [x, 1.70, 0], k + [x * .66, 2.05, 0]], .036, 'oakB', n=5, bone='Rack')
    s.box(k + [0, 2.10, 0], (2.56, .13, .15), 'oak', bevel=.015, bone='Rack'); s.box(k + [0, 1.20, .02], (2.0, .07, .10), 'oak', bone='Rack')
    for i, x in enumerate((-.74, -.36, .02, .40, .76)):
        n = 'Hang%d' % i; h = k + vec(x, 2.03, .10); s.bone(n, h, 'Rack'); s.tube([h + [0, .10, -.06], h + [0, .05, .01], h + [0, -.02, .0]], .012, 'iron', n=4, bone=n)
        if i == 0:                      # tongs
            [s.tube([h + [.0, -.02, 0], h + [g * .075, -.36, 0], h + [-g * .02, -.50, 0], h + [-g * .075, -.60, 0], h + [-g * .015, -.72, 0]], .017, 'steel', n=5, bone=n) for g in (-1, 1)]; s.blob(h + [0, -.475, 0], .034, 'iron', n=6, k=3, bone=n)
        elif i == 1:                    # shoes for a horse, three on a string
            s.tube([h, h + [0, -.62, 0]], .010, 'rope', n=4, bone=n); [s.ringtube(h + [0, -.14 - .22 * j, .0], .085, .022, 'steel' if j % 2 else 'iron', n=10, k=5, arc=280, rot=(0, 0, 220), bone=n) for j in range(3)]
        elif i == 2:                    # a lantern
            s.tube([h, h + [0, -.16, 0]], .010, 'iron', n=4, bone=n); s.loft([(h + [0, -.15, 0], .02, .02), (h + [0, -.22, 0], .12, .12), (h + [0, -.24, 0], .11, .11)], 'iron', n=6, bone=n); s.loft([(h + [0, -.24, 0], .082, .082), (h + [0, -.46, 0], .092, .092)], 'lamp', n=6, bone=n); s.loft([(h + [0, -.45, 0], .115, .115), (h + [0, -.51, 0], .115, .115)], 'iron', n=6, bone=n); [s.tube([h + [.10 * math.sin(e), -.23, .10 * math.cos(e)], h + [.105 * math.sin(e), -.46, .105 * math.cos(e)]], .010, 'iron', n=4, bone=n) for e in np.linspace(0, TAU, 7)[:-1]]
        elif i == 3:                    # a mallet
            s.tube([h, h + [0, -.56, 0]], .020, 'oak', n=6, bone=n); s.box(h + [0, -.60, 0], (.26, .15, .15), 'steel', bevel=.02, bone=n)
        else:                           # a sword he hasn't finished
            s.slab([(-.035, 0), (.035, 0), (.045, -.64), (0, -.80), (-.045, -.64)], .018, 'steel', c=h + [0, -.03, 0], bone=n); s.box(h + [0, -.05, 0], (.20, .035, .04), 'iron', bone=n)
    c = vec(1.36, 0, -.74); s.bone('Block', c); s.box(c + [0, .26, 0], (.78, .52, .52), 'oakB', bevel=.03, bone='Block', rot=(0, 24, 0)); [s.box(c + euler(0, 24, 0) @ vec(-.20 + .20 * i, .555 + .02 * (i % 2), .02 * i), (.13, .07 + .04 * (i % 2), .36), 'steel' if i % 2 else 'iron', rot=(0, 24 + 8 * i, 0), bevel=.012, bone='Block') for i in range(3)]
    return s


def brand():
    """What's thrown: the iron by itself, its glowing end to +Z."""
    s = Sculpt('Brand'); s.paint('iron', 'metal', C(.44, .44, .50)); s.paint('haft', 'wood', C(.60, .38, .20)); s.paint('hot', 'glow', C(1, .62, .18), hot=C(1, 1, .8), cool=C(1, .30, .06))
    s.tube([(0, 0, -.60), (0, 0, .30)], .024, 'iron', n=6); s.tube([(0, 0, -.62), (0, 0, -.40)], .038, 'haft', n=7); s.ringtube((0, 0, .44), .15, .034, 'hot', n=12, k=5, rot=(90, 0, 0)); s.tube([(0, 0, .30), (-.036, 0, .42), (.042, 0, .48), (0, 0, .58)], [.014, .036, .030, .014], 'hot', n=5); return s


def scar():
    """His mark, burnt into the floor: a ring of fire with a flame in it, on black."""
    s = Sculpt('Scar'); s.paint('char', 'plain', C(.10, .07, .08), brush=.3); s.paint('hot', 'glow', C(1, .50, .12), hot=C(1, .95, .6), cool=C(.95, .16, .03)); rng = np.random.RandomState(2)
    s.slab([(math.cos(a) * 1.0 * (.86 + .22 * rng.rand()), math.sin(a) * 1.0 * (.86 + .22 * rng.rand())) for a in np.linspace(0, TAU, 23)[:-1]], .012, 'char', c=(0, .006, 0), rot=(90, 0, 0)); s.ringtube((0, .016, 0), .74, .050, 'hot', n=26, k=4, rot=(90, 0, 0)); F = lambda P, r: s.tube([(x, .018, z) for x, z in P], r, 'hot', n=4, flat=(1, .45))
    F([(-.02, -.50), (-.30, -.22), (-.26, .06), (-.10, .22), (-.06, .52)], [.03, .07, .075, .06, .01]); F([(.02, -.50), (.32, -.20), (.30, .10), (.14, .30)], [.03, .07, .06, .01]); F([(0, -.44), (.10, -.18), (0, .10)], [.05, .06, .01]); return s


def make(shelf):
    shelf.put(smith(), tall=2.15, reel=hammering); shelf.put(smithy(), texels=384); shelf.put(brand(), texels=128, ground=None); shelf.put(scar(), texels=128)


def sounds(desk):
    clang = lambda f: lay((0, bell(f, 1.5, (1, 1.51, 2.37, 3.9, 5.2, 7.7), half=.22), 1), (0, thump(.3, 95), .9), (0, hiss(.12, 2500, 10000) * fall(.12, .015), .8))
    desk.put('Clang', room(clang(690), .7, .2), .20); desk.put('Ting', room(lay((0, bell(1180, 1.4, (1, 1.51, 2.37, 3.9, 5.2), half=.30), 1), (0, thump(.3, 120), 1), (.02, moving(.7, [(0, 900), (1, 300)], [(0, 6000), (1, 1200)]) * env(.7, (0, .2), (.08, 1), (.7, 0)), .5)), .8, .25), .20)
    desk.put('Huff', moving(1.1, [(0, 120), (.35, 240), (1, 90)], [(0, 700), (.35, 2600), (1, 500)]) * env(1.1, (0, 0), (.3, 1), (.55, .7), (1.1, 0)) + tone(1.1, (0, 60), (1, 42)) * env(1.1, (0, 0), (.3, .5), (1.1, 0)))
    desk.put('Stuck', room(lay((0, thump(.5, 70, .12), 1.2), (0, clang(520), .35), (.03, hiss(1.4, 3000, 9500) * env(1.4, (0, 0), (.05, 1), (.4, .45), (1.4, 0)), .5)), .6, .2), .20)
    desk.put('Hiss', lay((0, moving(1.9, [(0, 900), (.2, 2200), (1, 3200)], [(0, 7000), (1, 10000)]) * env(1.9, (0, 0), (.04, 1), (.5, .6), (1.9, 0)), 1), (0, band(noise(1.6), 60, 420) * env(1.6, (0, 0), (.05, 1), (1.6, 0)) * (1 + .8 * np.sin(span(1.6) * 95)), .12)))
