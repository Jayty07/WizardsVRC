"""Frozen Colossus. Somebody's been digging in the ice, and has found a bear in it, twelve feet tall and very old. They've put lamps round it. It isn't dead.
It goes up; its shadow comes down on whoever it's for; the rest of it follows. It doesn't stay to see what happens, and it doesn't look round."""
from psxkit.shop import *

NAME = 'FrozenColossus'


def bear():
    s = Sculpt('Bear'); s.about = True; s.crease = 50; rng = np.random.RandomState(8)
    s.paint('fur', 'fur', C(.90, .94, 1), len=.09); s.paint('hide', 'fur', C(.70, .78, .90)); s.paint('shag', 'hair', C(.97, .98, 1), long=.16); s.paint('skin', 'skin', C(.26, .30, .42)); s.paint('ice', 'gem', C(.58, .87, 1)); s.paint('iceB', 'gem', C(.32, .66, .98)); s.paint('leather', 'leather', C(.38, .24, .18), stitch=1); s.paint('pelt', 'fur', C(.40, .30, .28)); s.paint('iron', 'metal', C(.44, .48, .58)); s.paint('nose', 'plain', C(.08, .09, .14)); s.paint('mouth', 'plain', C(.48, .14, .22)); s.paint('tooth', 'plain', C(1, .98, .90)); s.paint('claw', 'plain', C(.12, .14, .22)); s.paint('rune', 'glow', C(.45, .88, 1), hot=C(1, 1, 1), cool=C(.18, .50, 1)); s.paint('scar', 'skin', C(.84, .60, .66)); s.paint('fish', 'scales', C(.52, .66, .80), size=.035); s.paint('oak', 'wood', C(.50, .34, .22)); s.paint('rope', 'rope', C(.72, .60, .42))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, 1.12, .05)), ('Belly', 'Hips', (0, 1.42, .04)), ('Chest', 'Belly', (0, 1.86, .0)), ('Neck', 'Chest', (0, 2.36, -.14)), ('Head', 'Neck', (0, 2.56, -.26)), ('Jaw', 'Head', (0, 2.55, -.42)), ('Brow', 'Head', (0, 2.72, -.62)), ('Fish', 'Hips', (.40, 1.12, -.30))):
        s.bone(n, at, up)
    W = chain([(0, 1.12, .05), (0, 1.42, .04), (0, 1.86, .0), (0, 2.36, -.14)], ['Hips', 'Belly', 'Chest', 'Neck'], soft=.4)
    s.loft([((0, .90, .06), .36, .34), ((0, 1.06, .06), .47, .43), ((0, 1.30, .03), .53, .48), ((0, 1.56, .0), .57, .47), ((0, 1.86, .0), .72, .50), ((0, 2.10, .02), .74, .48), ((0, 2.28, .02), .56, .40), ((0, 2.40, -.04), .34, .30)], 'fur', n=16, bone=W); s.tube([(0, 2.16, .02), (0, 2.38, -.14), (0, 2.56, -.28)], [.42, .35, .28], 'fur', n=12, bone=chain([(0, 1.9, 0), (0, 2.36, -.14), (0, 2.56, -.26)], ['Chest', 'Neck', 'Head'], soft=.4))
    for x in (-1, 1):                   # chest and shoulders
        s.blob((x * .30, 1.96, -.34), (.31, .24, .19), 'fur', n=12, k=6, rot=(0, -x * 16, x * 8), bone='Chest'); s.blob((x * .22, 1.46, -.38), (.20, .11, .10), 'fur', n=9, k=4, bone='Belly')
    # what the glacier's left on it: a breastplate cracked down the middle, shoulders like crags, and a light behind it all
    for x in (-1, 1):
        s.slab([(.02, -.24), (.30, -.18), (.42, .06), (.36, .24), (.10, .28), (.02, .10)] if x > 0 else [(-.02, -.24), (-.02, .10), (-.10, .28), (-.36, .24), (-.42, .06), (-.30, -.18)], .12, 'ice' if x > 0 else 'iceB', c=(x * .02, 1.98, -.49), rot=(-6, -x * 15, 0), bulge=.03, bone='Chest')
    s.tube([(.01, 1.74, -.545), (-.02, 1.90, -.585), (.02, 2.04, -.580), (-.01, 2.24, -.520)], [.014, .030, .026, .010], 'rune', n=5, bone='Chest')
    for i in range(12):                 # a mane of shag round the neck, and more down its back
        a = TAU * i / 12; o = vec(math.sin(a), 0, -math.cos(a)); p = vec(0, 2.34, -.08) + o * [.36, 0, .33]; s.spike(p, p + o * .20 + [0, -.30, 0], .115, 'shag', n=6, steps=2, curl=tuple(-o * .04), bone='Neck' if i % 2 else 'Chest')
    for y, z, w in ((2.02, .46, .30), (1.74, .47, .26), (1.46, .47, .20)):
        [s.spike((x, y, z), (x * 1.15, y - .30, z + .10), .105, 'shag', n=5, steps=2, curl=(0, 0, .04), bone=W) for x in np.linspace(-w, w, 4)]
    [s.gem((x, 2.16 + .12 * (abs(x) < .1), .40), .10, h, 'ice' if i % 2 else 'iceB', n=5, rot=(24, 0, -x * 34), bone='Chest') for i, (x, h) in enumerate(((-.34, .62), (-.12, .92), (.13, .78), (.36, .54)))]
    s.tube([(-.30, 1.78, .44), (-.36, 2.02, .60), (-.46, 2.42, .84)], [.020, .020, .020], 'oak', n=6, bone='Chest'); s.belt((-.40, 2.20, .705), .026, .026, .07, .008, 'rope', n=7, tilt=(-28, 0, 8), bone='Chest'); s.sheet(lambda u, v: vec(-.41 - .30 * u, 2.22 - .10 * v - .14 * u * v, .72 + .05 * math.sin(u * 5)), 5, 2, .010, 'scar', bone='Chest') if False else None          # a harpoon it's had in it for a while
    # belt, a kilt of somebody's pelt, a fish for later
    s.belt((0, 1.14, .055), .475, .435, .11, .03, 'leather', n=16, bone='Hips'); s.box((0, 1.14, -.40), (.24, .20, .06), 'iron', bevel=.03, bone='Hips'); s.gem((0, 1.14, -.44), .055, .13, 'ice', n=6, bone='Hips')
    for i, a in enumerate((0, 52, 104, 180, 256, 308)):
        n = 'Flap%d' % i; r_ = math.radians(a); o, g = vec(math.sin(r_), 0, -math.cos(r_)), vec(math.cos(r_), 0, math.sin(r_)); c = vec(0, 1.10, .055) + o * [.47, 0, .43]; s.bone(n, c, 'Hips'); s.sheet(lambda u, v, o=o, g=g, c=c, a=a: c + g * ((u - .5) * (.40 + .08 * v)) + o * (.02 + .10 * v) + vec(0, -v * (.42 if a else .52) - .05 * v * abs(math.sin(u * 9)), 0), 6, 4, .035, 'pelt', bone=n)
    f = vec(.40, 1.12, -.30); s.tube([f + [0, .02, 0], f + [.02, -.10, -.03]], .012, 'rope', n=4, bone='Fish'); s.loft([(f + [.02, -.10, -.03], .02, .02), (f + [.02, -.15, -.03], .045, .030), (f + [.025, -.27, -.035], .072, .038), (f + [.03, -.40, -.04], .040, .024), (f + [.03, -.46, -.04], .012, .012)], 'fish', n=9, bone='Fish'); s.slab([(0, 0), (.07, -.09), (0, -.06), (-.07, -.09)], .012, 'fish', c=f + [.03, -.45, -.04], bone='Fish'); s.blob(f + [.02, -.165, -.062], .012, 'nose', n=5, k=3, bone='Fish')
    for side, x in SIDES:
        S, E, H = (x * .72, 2.08, .02), (x * 1.04, 1.52, .10), (x * 1.02, 1.00, -.12); A = ['Arm' + side, 'Fore' + side, 'Hand' + side]; s.bone(A[0], S, 'Chest'); s.bone(A[1], E, A[0]); s.bone(A[2], H, A[1]); aw = chain([S, E, H], A, soft=.25); s.blob(S, (.29, .28, .29), 'fur', n=12, k=7, bone=A[0]); s.tube(bend([S, E, H], 8), even([.27, .245, .205, .215, .19]), 'fur', n=11, bone=aw)
        for i in range(5):              # crags on the shoulder
            a = math.radians(-70 + 35 * i); p = vec(*S) + [x * .10 * math.cos(a), .16, .22 * math.sin(a)]; s.gem(p + [x * .06, .10, 0], .105, .50 + .30 * math.cos(a), 'ice' if i % 2 else 'iceB', n=5, rot=(math.degrees(a) * .35, 0, -x * (26 + 16 * math.cos(a))), bone=A[0])
        e, h = vec(*E), vec(*H); d = (h - e) / np.linalg.norm(h - e); m = lerp(e, h, .66); s.tube([lerp(e, h, .22), lerp(e, h, .34), lerp(e, h, .78), h + d * .02], [.20, .275, .285, .215], 'iceB', n=7, bone=A[1]); s.belt(lerp(e, h, .56), .285, .285, .05, .015, 'iron', n=7, bone=A[1]); [s.spike(m + [x * .20 * math.cos(q), .02, .24 * math.sin(q)], m + [x * .46 * math.cos(q), .24, .44 * math.sin(q)], .072, 'ice', n=5, steps=1, bone=A[1]) for q in (-.9, 0, .9)]; s.tube([m + [x * .255, .10, -.05], m + [x * .262, 0, -.08], m + [x * .258, -.10, -.04]], [.010, .020, .008], 'rune', n=4, bone=A[1])
        c = h + d * .17; s.blob(c, (.185, .20, .20), 'fur', n=11, k=6, bone=A[2])
        for q in range(4):              # knuckles under ice, claws under those
            p = c + vec(-x * .02, -.10, -.145 + .095 * q); s.tube([p + [x * .05, .09, 0], p + [x * .03, -.06, 0], p + [-x * .08, -.12, 0]], [.062, .066, .050], 'fur', n=7, bone=A[2]); s.gem(p + [x * .09, -.02, 0], .054, .16, 'ice', n=5, rot=(0, 0, -x * 70), bone=A[2]); s.spike(p + [-x * .08, -.12, 0], p + [-x * .16, -.08, 0], .026, 'claw', n=5, steps=1, bone=A[2])
        s.tube([c + [-x * .06, .06, -.18], c + [-x * .16, -.02, -.17], c + [-x * .15, -.11, -.10]], [.055, .058, .040], 'fur', n=7, bone=A[2]); s.bone('Fist' + side, c + [0, -.18, 0], A[2])
        [s.spike(lerp(vec(*S), e, .75) + [x * .10 * math.cos(q), 0, .20 * math.sin(q)], lerp(vec(*S), e, .75) + [x * (.14 + .14 * math.cos(q)), -.26, .30 * math.sin(q)], .085, 'shag', n=5, steps=2, bone=A[0]) for q in (-1.5, -.7, .1, .9, 1.7)]
        L, K, F = (x * .27, 1.06, .04), (x * .35, .60, -.05), (x * .35, .17, .02); G = ['Leg' + side, 'Shin' + side, 'Foot' + side]; s.bone(G[0], L, 'Hips'); s.bone(G[1], K, G[0]); s.bone(G[2], F, G[1]); s.tube(bend([L, K, F], 6), even([.29, .255, .205, .185]), 'fur', n=11, bone=chain([L, K, F], G, soft=.25)); s.loft([((x * .35, 0, -.09), .215, .30), ((x * .35, .10, -.09), .21, .29), ((x * .35, .20, -.02), .17, .20)], 'fur', n=12, bone=G[2]); [s.spike((x * .35 - .12 + .08 * q, .06, -.36), (x * .35 - .13 + .085 * q, .015, -.46), .030, 'claw', n=5, steps=1, bone=G[2]) for q in range(4)]
        g = vec(x * .355, .46, -.17); s.slab([(-.15, -.20), (.15, -.20), (.18, .08), (0, .24), (-.18, .08)], .11, 'ice', c=g, rot=(8, 0, 0), bulge=.03, bone=G[1]); s.spike(g + [0, .16, -.02], g + [0, .34, -.16], .06, 'iceB', n=5, steps=1, bone=G[1])
    # its head: broad, flat, one ear with a piece out of it, a scar down over one eye
    along(s, [(-.02, 2.60, .20, .20, .20), (-.14, 2.64, .30, .235, .22), (-.32, 2.65, .315, .225, .20), (-.46, 2.625, .275, .185, .15), (-.60, 2.585, .185, .125, .095), (-.74, 2.565, .150, .100, .070), (-.83, 2.560, .100, .070, .045)], 'fur', n=15, bone='Head', power=2.2); along(s, [(-.30, 2.440, .200, .035, .07), (-.50, 2.435, .165, .035, .065), (-.66, 2.445, .125, .030, .055), (-.78, 2.460, .070, .020, .035)], 'fur', n=10, bone='Jaw'); s.blob((0, 2.478, -.56), (.120, .030, .19), 'mouth', n=9, k=3, bone='Head'); s.blob((0, 2.615, -.835), (.068, .048, .040), 'nose', n=9, k=4, bone='Head')
    eyes(s, (.130, 2.700, -.555), .040, (.44, .90, 1), lid=.60, bone='Head', out=.24, tilt=14)
    for x in (-1, 1):
        s.spike((x * .075, 2.485, -.73), (x * .082, 2.375, -.745), .024, 'tooth', n=5, steps=2, bone='Head'); s.spike((x * .095, 2.455, -.68), (x * .100, 2.575, -.69), .026, 'tooth', n=5, steps=2, bone='Jaw'); n = 'Ear' + 'LR'[x < 0]; s.bone(n, (x * .245, 2.82, -.20), 'Head'); s.blob((x * .255, 2.865, -.20), (.095, .100, .050), 'fur', n=10, k=5, rot=(0, 0, -x * 26), bone=n); s.blob((x * .258, 2.866, -.232), (.058, .062, .024), 'skin', n=8, k=4, rot=(0, 0, -x * 26), bone=n); s.tube([(x * .04, 2.775, -.575), (x * .13, 2.785, -.565), (x * .225, 2.735, -.50)], [.026, .040, .014], 'hide', n=6, bone='Head')
        [s.spike((x * (.24 + .02 * k), 2.60 - .07 * k, -.34 + .10 * k), (x * (.40 + .02 * k), 2.44 - .10 * k, -.24 + .12 * k), .085, 'shag', n=5, steps=2, bone='Head') for k in range(3)]
    s.tube([(.085, 2.83, -.50), (.125, 2.74, -.590), (.150, 2.63, -.560), (.165, 2.57, -.51)], [.006, .014, .014, .005], 'scar', n=4, bone='Head'); [s.spike((x, 2.42, -.66 + .06 * abs(x) * 6), (x * 1.1, 2.24 - .05 * (i % 2), -.68 + .06 * abs(x) * 6), .024, 'ice', n=5, steps=1, bone='Jaw') for i, x in enumerate((-.10, -.035, .035, .10))]; return s


def heavy(s):
    r = Reel(s, dict(Break=1.1, Limber=5.0, Wait=2.8, Jump=.85, Land=1.5, Walk=3.4), loops=('Wait',), legs=dict(L=('LegL', 'ShinL', 'FootL'), R=('LegR', 'ShinR', 'FootR')), arms=dict(L=('ArmL', 'ForeL', 'HandL'), R=('ArmR', 'ForeR', 'HandR')), springs=[(['Fish'], (.09, .16, .004))] + [(['Flap%d' % i], (.10, .20, .003)) for i in range(6)])
    # as it stood when the ice shut on it, arms over its face; and out of that
    a = r['Break']; a.both('Arm', rx=[(0, -96), (.10, -104), (.24, -150), (.44, -40), (1, 8)], rz=[(0, -14), (.12, -20), (.26, 78), (.46, 64), (1, 14)]); a.both('Fore', rx=[(0, -84), (.12, -96), (.26, -20), (.5, -46), (1, -30)]); a.k('Chest', rx=[(0, 18), (.12, 24), (.26, -18), (.5, 14), (.75, 8), (1, 2)]); a.k('Neck', rx=[(0, 26), (.12, 34), (.26, -30), (.5, 0), (1, 0)]); a.k('Hips', y=[(0, -.10), (.12, -.18), (.26, .06), (.46, -.22), (.8, -.06), (1, -.04)]); a.k('Jaw', rx=[(.12, 0), (.26, 40), (.42, 34), (.6, 0)]); a.foot('L', [(.12, (0, 0, 0)), (.24, (.10, .20, .06)), (.36, (.14, 0, .08)), (1, (.14, 0, .08))]); a.foot('R', [(.12, (0, 0, 0)), (.24, (-.10, .20, .06)), (.36, (-.14, 0, .08)), (1, (-.14, 0, .08))]); a.both('Ear', rz=[(.1, 0), (.26, -20), (.5, 12), (.7, 0)])
    # ---- its neck, one way (.07) and the other (.15); picks up what's left of its bed (.24), looks at it, and puts its head through it (.41); beats its fists together, and they come away bigger (.60, .68); and folds its arms
    b = r['Limber']; b.foot('L', [(0, (.14, 0, .08)), (1, (.14, 0, .08))]); b.foot('R', [(0, (-.14, 0, .08)), (1, (-.14, 0, .08))]); b.k('Hips', y=[(0, -.04), (.18, -.04), (.225, -.34), (.25, -.34), (.31, -.04), (.40, -.04), (.415, -.12), (.46, -.04), (1, -.05)], rx=[(.18, 0), (.225, 28), (.25, 28), (.31, 0)])
    b.k('Neck', rz=[(0, 0), (.055, 0), (.07, 27), (.095, 24), (.135, 0), (.15, -28), (.175, -24), (.20, 0)]); b.k('Head', rz=[(.055, 0), (.07, 16), (.095, 14), (.14, 0), (.15, -16), (.175, -14), (.20, 0)]); b.k('Neck', rx=[(.19, 0), (.225, 24), (.27, 14), (.31, -8), (.375, -34), (.392, -36), (.41, 40), (.43, 30), (.49, 0), (.88, 0), (.94, -10), (1, 0)]); b.k('Chest', rx=[(0, 2), (.19, 2), (.225, 26), (.25, 26), (.31, -4), (.375, -12), (.392, -14), (.41, 20), (.45, 8), (.5, 0), (1, 0)])
    b.both('Arm', rx=[(0, 8), (.18, 8), (.225, -46), (.25, -46), (.31, -92), (.40, -96), (.425, -70), (.50, 0), (1, 0)], rz=[(0, 14), (.18, 14), (.225, -8), (.31, -16), (.40, -18), (.425, 30), (.50, 14)]); b.both('Fore', rx=[(0, -30), (.18, -30), (.225, -24), (.25, -24), (.31, -64), (.40, -60), (.43, -40), (.50, -30)])
    for t_ in (.60, .68):               # (fists: out, and in)
        b.both('Arm', rz=[(t_ - .07, 0), (t_ - .025, 54), (t_, -22), (t_ + .03, -8), (t_ + .055, 0)], rx=[(t_ - .07, 0), (t_ - .03, -58), (t_, -72), (t_ + .03, -66), (t_ + .055, -40 if t_ < .65 else 0)] + ([(t_ + .08, 0)] if t_ < .65 else [])); b.both('Fore', rx=[(t_ - .07, 0), (t_ - .03, -44), (t_, -56), (t_ + .055, 0)], rz=[(t_ - .04, 0), (t_, -20), (t_ + .04, 0)]); b.k('Chest', rx=[(t_ - .06, 0), (t_ - .02, -8), (t_ + .004, 10), (t_ + .05, 0)]); b.k('Hips', y=[(t_ - .02, 0), (t_ + .006, -.06), (t_ + .05, 0)])
    b.both('Arm', rx=[(.76, 0), (.84, -58), (1, -58)], rz=[(.50, 14), (.76, 14), (.84, -20), (1, -20)]); b.both('Fore', rx=[(.50, -30), (.76, -30), (.84, -64), (1, -64)], rz=[(.76, 0), (.84, -58), (1, -58)]); b.k('ForeR', rx=[(.76, 0), (.84, -12), (1, -12)]); b.k('Head', rx=[(.80, 0), (.88, -10), (1, -6)], ry=[(.86, 0), (.92, 0), (1, 0)]); b.k('Jaw', rx=[(.39, 0), (.41, 14), (.44, 0), (.90, 0), (.93, 12), (.98, 0)]); b.both('Ear', rz=[(.92, 0), (.94, 24), (.96, 0)])
    w = r['Wait']; w.both('Arm', rx=-58, rz=-20); w.both('Fore', rx=-64, rz=-58); w.k('ForeR', rx=-12); w.k('Head', rx=-6); w.foot('L', [(0, (.14, 0, .08)), (1, (.14, 0, .08))]); w.foot('R', [(0, (-.14, 0, .08)), (.60, (-.14, 0, .08)), (1, (-.14, 0, .08))], [(.0, 0), (.10, -18), (.18, 0), (.28, -18), (.36, 0), (1, 0)]); w.k('Chest', s=[(0, 1), (.5, 1.03), (1, 1)]); w.k('Hips', y=[(0, -.05), (.5, -.03), (1, -.05)]); w.k('Neck', ry=[(0, 0), (.5, 0), (.6, 10), (.8, 10), (.9, 0)])
    # down (.45), and gone
    j = r['Jump']; j.k('Hips', y=[(0, -.05), (.40, -.50), (.50, -.54), (.62, .12), (1, .05)], rx=[(0, 0), (.45, 24), (.62, -8), (1, -12)]); j.both('Arm', rx=[(0, -58), (.42, 62), (.50, 66), (.66, -172), (1, -180)], rz=[(0, -20), (.3, 16), (1, 14)]); j.both('Fore', rx=[(0, -64), (.3, -20), (1, -10)], rz=[(0, -58), (.2, 0)]); j.k('Neck', rx=[(.1, 0), (.45, -20), (.7, -30), (1, -20)]); j.air([(.56, 0), (.62, 1), (1, 1)]); j.both('Leg', rx=[(.60, 0), (1, 10)]); j.both('Shin', rx=[(.60, 0), (1, 14)]); j.k('Chest', rx=[(0, 0), (.45, 16), (.66, -14), (1, -10)]); j.foot('L', [(0, (.14, 0, .08)), (.56, (.14, 0, .08)), (.7, (0, 0, 0))]); j.foot('R', [(0, (-.14, 0, .08)), (.56, (-.14, 0, .08)), (.7, (0, 0, 0))])
    # coming down with both fists over its head; through the ground with them (.40); stays there; gets up, and turns its back on it
    l = r['Land']; l.both('Arm', rx=[(0, -190), (.28, -196), (.40, -46), (.70, -46), (.88, 0), (1, 6)], rz=[(0, 14), (.3, 12), (.40, -6), (.70, -6), (1, 12)]); l.both('Fore', rx=[(0, -30), (.3, -40), (.40, -4), (.70, -4), (1, -26)]); l.k('Hips', y=[(0, .05), (.36, .0), (.42, -.52), (.70, -.48), (.90, -.02), (1, -.04)], rx=[(0, -10), (.30, -14), (.40, 40), (.70, 36), (.90, 0)]); l.k('Chest', rx=[(0, -14), (.3, -20), (.41, 34), (.70, 30), (.90, 0)]); l.k('Neck', rx=[(0, 20), (.38, 0), (.46, -30), (.70, -34), (.90, 0)]); l.k('Jaw', rx=[(0, 34), (.38, 40), (.50, 0)]); l.air([(0, 1), (.36, 1), (.40, 0)]); l.both('Leg', rx=[(0, -34), (.36, -16), (.41, 0)]); l.both('Shin', rx=[(0, 50), (.36, 20), (.41, 0)]); l.foot('L', [(0, (0, 0, 0)), (.40, (.16, 0, .16)), (1, (.16, 0, .16))]); l.foot('R', [(0, (0, 0, 0)), (.40, (-.16, 0, -.10)), (1, (-.16, 0, -.10))])
    # ---- four steps, in no hurry. (its feet go back under it as it comes on: a step is .72 m)
    k = r['Walk']; step = .72; L_, R_ = [], []; P_, Q_ = [], []
    for i in range(4):
        t0 = .02 + .175 * i; swing, stance = (L_, R_) if i % 2 == 0 else (R_, L_); f = .5 if i == 0 else 1.
        swing += [(t0, (0, 0, -step * .5 * (i > 0))), (t0 + .075, (0, .20, .02)), (t0 + .150, (0, 0, step * .5))]; stance += [(t0, (0, 0, step * .5 * (i > 0))), (t0 + .165, (0, 0, -step * .5))]; (P_ if i % 2 == 0 else Q_).extend([(t0, 0), (t0 + .04, 30), (t0 + .10, -16), (t0 + .150, 0)])
    k.foot('L', L_ + [(.80, (0, 0, 0))] if False else L_, P_); k.foot('R', R_, Q_); k.w('Hips', y=(.05, 4 / .70 * .70, 0, -.07)) if False else k.k('Hips', y=[(.02 + .175 * (i / 2), -.10 if i % 2 == 0 else -.03) for i in range(9)], rz=[(.02 + .175 * i, 4 * (-1) ** i) for i in range(5)] + [(.80, 0)], ry=[(.10 + .175 * i, 9 * (-1) ** i) for i in range(4)] + [(.80, 0)])
    k.both('Arm', rz=[(0, 14), (.72, 16), (.86, 14)]); k.k('ArmR', rx=[(.10 + .175 * i, -26 * (-1) ** i) for i in range(4)] + [(.80, 0)]); k.k('ArmL', rx=[(.10 + .175 * i, 26 * (-1) ** i) for i in range(4)] + [(.80, 0)]); k.both('Fore', rx=-34); k.k('Chest', ry=[(.10 + .175 * i, -10 * (-1) ** i) for i in range(4)] + [(.80, 0)], rx=4); k.k('Neck', rx=[(0, 6), (.70, 4), (.80, -8), (1, -10)]); k.k('Head', rx=[(.72, 0), (.79, 5), (.83, -8), (1, -10)]); k.k('ArmR', rx=[(.80, 0), (.90, -64), (1, -64)], rz=[(.80, 0), (.90, -34), (1, -34)]); k.k('ArmL', rx=[(.80, 0), (.90, -64), (1, -64)], rz=[(.80, 0), (.90, 34), (1, 34)]); k.both('Fore', rx=[(.80, 0), (.90, -30), (1, -30)], rz=[(.80, 0), (.90, -58), (1, -58)])
    return r.after('Limber', 'Break').into('Limber', 'Wait').after('Jump', 'Wait', .1).after('Walk', 'Land')


def dig():
    """x right, z ahead: the block's at the middle, the lamps and the ladder to the front of it, the face of the glacier behind."""
    s = Sculpt('Dig'); s.crease = 36; rng = np.random.RandomState(14)
    s.paint('ice', 'gem', C(.56, .84, 1)); s.paint('iceB', 'gem', C(.32, .62, .96)); s.paint('face', 'marble', C(.40, .64, .90), color2=C(.80, .94, 1)); s.paint('block', 'marble', C(.60, .84, .98), color2=C(.92, .99, 1)); s.paint('inner', 'marble', C(.44, .70, .92), color2=C(.80, .95, 1)); s.paint('snow', 'plain', C(.95, .98, 1), brush=.1, edge=.3); s.paint('oak', 'wood', C(.54, .37, .24)); s.paint('oakB', 'wood', C(.42, .28, .20)); s.paint('iron', 'metal', C(.40, .44, .52)); s.paint('rope', 'rope', C(.76, .64, .44)); s.paint('lamp', 'glow', C(1, .74, .32), hot=C(1, .98, .76), cool=C(1, .44, .14)); s.paint('tarp', 'cloth', C(.70, .28, .20)); s.paint('gold', 'metal', C(.95, .74, .32))
    n = 30; o = [1 + .06 * math.sin(4 * a + 2) + .05 * math.sin(7 * a) for a in np.linspace(0, TAU, n + 1)[:-1]]; ring = lambda k, y: [(math.sin(a) * 2.9 * k * q, y, -.2 + math.cos(a) * 2.7 * k * q) for a, q in zip(np.linspace(0, TAU, n + 1)[:-1], o)]; s.bone('Floor', (0, 0, 0)); s.rings([ring(1, -.01), ring(.97, .045), ring(.02, .055)], 'face', cap0=False, bone='Floor')
    for i in range(7):                  # duckboards up to it
        s.box((.05 + .03 * math.sin(i * 2.3), .075, 1.28 + .19 * i), (.86, .035, .155), 'oak' if i % 2 else 'oakB', rot=(0, 3 * math.sin(i * 1.7), 0), bevel=.01, bone='Floor')
    [s.box((x, .055, 1.86), (.07, .03, 1.35), 'oakB', bone='Floor') for x in (-.28, .36)]
    for i in range(9):                  # the face of the ice, in great blades, with an overhang
        a = math.radians(104 + 152 * i / 8); R = 2.95; c = vec(math.sin(a) * R, -.1, -.2 + math.cos(a) * R * .95); h = (3.0 + .9 * math.sin(math.pi * i / 8)) * (.88 + .24 * rng.rand()); inw = vec(-math.sin(a), 0, -math.cos(a)); n_ = 'Face%d' % i; s.bone(n_, c); s.tube([c, c + [0, h * .40, 0] - inw * .12, c + [0, h * .78, 0] + inw * .10, c + [0, h, 0] + inw * .62], [.66, .60, .46, .16], 'face' if i % 3 else 'iceB', n=6, bone=n_); [s.spike(c + inw * .42 + [0, h * q, 0], c + inw * (.80 + .3 * q) + [0, h * q + .50, 0], .19, 'ice', n=5, steps=1, bone=n_) for q in (.05, .34)]; [s.spike(c + [0, h * .93, 0] + inw * (.30 + .14 * k), c + [0, h * .93 - .35 - .3 * rng.rand(), 0] + inw * (.30 + .14 * k), .055, 'ice', n=5, steps=1, bone=n_) for k in range(3)]; s.blob(c + [0, .10, 0] + inw * .5, (.60, .22, .40), 'snow', n=9, k=4, rot=(0, math.degrees(a), 0), bone=n_)
    # the block it's in: three courses of four, and on the front of them the shape of what's inside
    X, Y, Z = 1.16, 3.30, .96; j = 0
    for iy in range(3):
        for ix in (-1, 1):
            for iz in (-1, 1):
                c = vec(ix * X * .5, Y * (iy + .5) / 3 + .04, iz * Z * .5); n_ = 'Chunk%d' % j; s.bone(n_, c); s.box(c, (X * .998, Y / 3 * .998, Z * .998), 'block', bone=n_); j += 1
    # (the chunks' own corners, knocked off here and there, and snow on the top)
    [s.gem((sx * X * 1.0, y, sz * Z * 1.0), .17, .44, 'ice', n=5, rot=(20 * sz, 0, -24 * sx), bone='Chunk%d' % (int(min(2, y // 1.12)) * 4 + (2 if sx > 0 else 0) + (1 if sz > 0 else 0))) for sx, sz, y in ((-1, 1, .32), (1, 1, 2.7), (1, -1, .8), (-1, -1, 2.2))]; [s.blob((ix * .52, Y + .05, iz * .45), (.56, .11, .46), 'snow', n=9, k=4, bone='Chunk%d' % (8 + (2 if ix > 0 else 0) + (1 if iz > 0 else 0))) for ix in (-1, 1) for iz in (-1, 1)]

    def inside(T, names):
        x, y, z = T.P[:, 0], T.P[:, 1], T.P[:, 2]; f = (T.mat == names.index('block')) & (z > Z * .985); e = lambda cx, cy, rx, ry: ((np.abs(x) - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 < 1; b = e(0, 2.62, .30, .30) | e(.25, 2.88, .09, .10) | e(0, 1.75, .68, .72) | e(.70, 2.02, .30, .36) | e(.62, 2.42, .22, .42) | e(0, 1.15, .50, .30) | e(.33, .62, .24, .58); m = f & b; T.rgb[m] = T.rgb[m] * [.30, .42, .58] + np.array([.02, .05, .11])
    s.decal(inside); s.bone('Eyes', (0, 2.68, Z + .02), None); [s.slab([(-.075, .0), (-.02, .030), (.060, .034), (.075, .005), (.02, -.026)] if x > 0 else [(.075, .0), (-.02 + .0, -.026) if False else (.02, .030), (-.060, .034), (-.075, .005), (-.02, -.026)][::1], .02, 'lamp', c=(x * .13, 2.68, Z + .012), rot=(0, 0, x * 8), bone='Eyes') for x in (-1, 1)]
    for i, P in enumerate((((-.1, 3.3), (.05, 2.95), (-.12, 2.62), (.10, 2.30), (.02, 1.95)), ((.10, 2.30), (.42, 2.10), (.60, 1.72), (.95, 1.55), (1.16, 1.20)), ((.02, 1.95), (-.30, 1.70), (-.42, 1.32), (-.80, 1.08), (-1.16, .92)), ((.02, 1.95), (.14, 1.45), (-.06, 1.0), (.10, .5), (0, .05)))):          # cracks, one after the other
        n_ = 'Crack%d' % i; s.bone(n_, (P[0][0], P[0][1], Z + .01)); s.tube([(x, y, Z + .008) for x, y in P], [.008, .030, .026, .020, .006], 'snow', n=4, flat=(1, .4), bone=n_)
    # what the diggers have about: a ladder against it, a scaffold up one side, crates under a cloth, picks; two lamps on poles
    s.bone('Ladder', (-.62, .06, 1.62)); L0, L1 = vec(-.62, .06, 1.62), vec(-.62, 2.55, 1.04); [s.tube([L0 + [x, 0, 0], L1 + [x, 0, 0]], .030, 'oak', n=6, bone='Ladder') for x in (-.20, .20)]; [s.tube([lerp(L0, L1, .08 + .105 * k) + [-.20, 0, 0], lerp(L0, L1, .08 + .105 * k) + [.20, 0, 0]], .021, 'oakB', n=5, bone='Ladder') for k in range(9)]
    s.bone('Scaffold', (1.86, 0, .30)); [s.tube([(x, 0, z), (x, 2.30, z)], .040, 'oakB', n=6, bone='Scaffold') for x in (1.50, 2.22) for z in (-.55, 1.05)]; [s.box((1.86, y, .02 + .215 * k), (.92, .035, .20), 'oak' if k % 2 else 'oakB', bone='Scaffold') for y in (1.62,) for k in range(-2, 5)]; [s.tube([(x, 1.58, -.62), (x, 1.58, 1.12)], .030, 'oakB', n=5, bone='Scaffold') for x in (1.50, 2.22)]; [s.tube([(x, .15, -.55), (x, 1.50, 1.05)], .024, 'oakB', n=5, bone='Scaffold') for x in (1.50, 2.22)]; [s.tube([(2.22, y, -.55), (2.22, y, 1.05)], .024, 'oak', n=5, bone='Scaffold') for y in (2.05,)]; [s.belt((x, 1.58, z), .055, .055, .10, .012, 'rope', n=7, bone='Scaffold') for x in (1.50, 2.22) for z in (-.55, 1.05)]
    s.box((1.98, 1.78, -.18), (.34, .28, .30), 'oakB', bevel=.015, bone='Scaffold'); s.blob((1.98, 1.935, -.18), (.17, .06, .15), 'snow', n=8, k=3, bone='Scaffold')
    s.bone('Crates', (-1.95, 0, .85)); s.box((-1.95, .27, .80), (.62, .48, .52), 'oak', bevel=.02, rot=(0, 14, 0), bone='Crates'); s.box((-2.18, .24, 1.36), (.46, .42, .44), 'oakB', bevel=.02, rot=(0, -20, 0), bone='Crates'); s.sheet(lambda u, v: vec(-1.95 + (u - .5) * .84, .545 - .28 * max(0, abs(u - .5) * 2 - .74) / .26 - .26 * max(0, abs(v - .5) * 2 - .72) / .28 + .012 * math.sin(u * 17 + v * 11), .80 + (v - .5) * .74), 9, 8, .014, 'tarp', bone='Crates'); [s.tube([(-1.62 + .14 * k, .05, 1.30), (-1.72 + .10 * k, .62, 1.02)], .020, 'oak', n=5, bone='Crates') for k in range(2)]
    [(s.tube([(-1.72 + .10 * k - .20, .56, 1.02), (-1.72 + .10 * k, .66, 1.02), (-1.72 + .10 * k + .20, .56, 1.02)], [.004, .032, .004], 'iron', n=5, bone='Crates')) for k in range(2)]
    for i, (x, z) in enumerate(((-1.42, 1.98), (1.36, 2.02))):
        c = vec(x, .04, z); m = 'Lamp%d' % i; s.bone(m, c); s.tube([c, c + [0, 1.62, 0], c + [-.20 * np.sign(x), 1.78, .02], c + [-.34 * np.sign(x), 1.72, .03]], [.040, .030, .024, .016], 'oakB', n=6, bone=m); [s.tube([c + [math.sin(q) * .30, 0, math.cos(q) * .30], c + [0, .42, 0]], .022, 'oakB', n=5, bone=m) for q in (.4, 2.5, 4.6)]; g = c + vec(-.34 * np.sign(x), 1.50, .03); s.tube([g + [0, .24, 0], g + [0, .13, 0]], .009, 'iron', n=4, bone=m); s.loft([(g + [0, .15, 0], .02, .02), (g + [0, .09, 0], .105, .105), (g + [0, .075, 0], .105, .105)], 'gold', n=9, bone=m); s.loft([(g + [0, .075, 0], .078, .078), (g + [0, -.03, 0], .090, .090), (g + [0, -.12, 0], .078, .078)], 'lamp', n=9, bone=m); s.loft([(g + [0, -.12, 0], .098, .098), (g + [0, -.15, 0], .098, .098)], 'gold', n=9, bone=m)
    return s


def boulder():
    s = Sculpt('Boulder'); s.crease = 34; s.paint('ice', 'marble', C(.60, .84, .98), color2=C(.94, 1, 1)); s.paint('iceB', 'gem', C(.40, .72, 1)); rng = np.random.RandomState(5); s.blob((0, 0, 0), (.44, .36, .38), 'ice', n=8, k=5, shape=lambda p: p * (1 + .12 * math.sin(p[0] * 9 + p[1] * 7))); [s.gem(vec(math.sin(a) * .34, .06 * math.cos(3 * a), math.cos(a) * .30), .12, .34, 'iceB', n=5, rot=(80 * math.cos(a), 0, -80 * math.sin(a))) for a in np.linspace(0, TAU, 6)[:-1]]; return s


def shade():
    """Its shadow, on the ground, a metre across."""
    s = Sculpt('Shade'); s.paint('dark', 'plain', C(.03, .05, .13), brush=.0, edge=0.); n = 26; s.rings([[(math.sin(a) * (1 + .05 * math.sin(5 * a)), .0, math.cos(a) * (1 + .05 * math.sin(5 * a))) for a in np.linspace(0, TAU, n + 1)[:-1]], [(math.sin(a) * .97 * (1 + .05 * math.sin(5 * a)), .010, math.cos(a) * .97 * (1 + .05 * math.sin(5 * a))) for a in np.linspace(0, TAU, n + 1)[:-1]], [(math.sin(a) * .02, .012, math.cos(a) * .02) for a in np.linspace(0, TAU, n + 1)[:-1]]], 'dark', cap0=False); return s


def crater():
    """Where its fists went in: the floor tipped up in slabs all round them, and the cold that came up between."""
    s = Sculpt('Crater'); s.crease = 34; rng = np.random.RandomState(23); s.paint('slab', 'marble', C(.42, .62, .86), color2=C(.86, .96, 1)); s.paint('ice', 'gem', C(.64, .90, 1)); s.paint('iceB', 'gem', C(.34, .68, 1)); s.paint('snow', 'plain', C(.95, .98, 1), brush=.1); s.paint('cold', 'glow', C(.45, .86, 1), hot=C(1, 1, 1), cool=C(.16, .46, 1))
    for i in range(11):
        a = TAU * i / 11 + rng.uniform(-.1, .1); R = 1.08 + .16 * (i % 2); c = vec(math.sin(a) * R, .10, math.cos(a) * R); w, l = rng.uniform(.26, .36), rng.uniform(.30, .44); s.slab([(-w, -l), (w * .8, -l * .9), (w, l * .5), (.05, l), (-w * .9, l * .6)], .13, 'slab', c=c, rot=euler(0, math.degrees(a), 0) @ euler(90 - rng.uniform(20, 38), 0, rng.uniform(-10, 10)))
    for i in range(9):                  # cracks, going out from it
        a = TAU * i / 9 + .2; P = [vec(math.sin(a) * .5, .012, math.cos(a) * .5)]
        for k in range(4):
            a += rng.uniform(-.22, .22); P.append(vec(math.sin(a) * (.95 + .48 * k), .012, math.cos(a) * (.95 + .48 * k)))
        s.tube(P, [.030, .055, .040, .024, .004], 'cold', n=4, flat=(1, .35))
    [s.spike((math.sin(a) * .74, .0, math.cos(a) * .74), (math.sin(a) * 1.02, .62 + .30 * (k % 2), math.cos(a) * 1.02), .13, 'ice' if k % 2 else 'iceB', n=5, steps=1) for k, a in enumerate(np.linspace(.3, TAU + .3, 10)[:-1])]; [s.blob((math.sin(a) * 1.30, .02, math.cos(a) * 1.30), (.24, .08, .20), 'snow', n=7, k=3) for a in np.linspace(0, TAU, 8)[:-1]]; return s


def cask():
    """The ice that takes hold of whoever's in it; it goes off like a bomb by and by."""
    s = Sculpt('Cask'); s.crease = 34; rng = np.random.RandomState(2); s.paint('ice', 'gem', C(.70, .94, 1)); s.paint('iceB', 'gem', C(.38, .72, 1))
    for i in range(16):
        a = TAU * i / 8 + (i // 8) * .4; R = .60 - .14 * (i // 8); h = (.85 + .35 * rng.rand()) * (1 if i < 8 else 1.55); s.spike((math.sin(a) * R, -.04, math.cos(a) * R), (math.sin(a) * (R - .10), h, math.cos(a) * (R - .10)), .23, 'ice' if i % 2 else 'iceB', n=5, steps=2)
    return s


def shades():
    """A pair of glasses, eight pixels to the inch."""
    s = Sculpt('Shades'); s.paint('ink', 'plain', C(.02, .02, .04), brush=0., edge=0.); s.paint('shine', 'plain', C(1, 1, 1), brush=0., edge=0.); u = .052
    rows = ['################', '.#######.######.', '.##oo###.##oo##.', '..####o...###o..', '...###.....##...']
    for r_, row in enumerate(rows):
        c0 = None
        for i, ch in enumerate(row + '.'):
            if ch != '.' and c0 is None:
                c0 = i
            if c0 is not None and ch == '.':
                s.box(((c0 + i - 1) / 2 * u - 7.5 * u, -r_ * u, 0), ((i - c0) * u, u * 1.001, .05), 'ink', bevel=0); c0 = None
        [s.box((i * u - 7.5 * u, -r_ * u, .028), (u, u, .012), 'shine', bevel=0) for i, ch in enumerate(row) if ch == 'o']
    [s.box((x * 7.9 * u, 0, -.20), (u * .8, u, .40), 'ink', bevel=0) for x in (-1, 1)]; return s


def make(shelf):
    shelf.put(bear(), tall=3.35, texels=512, reel=heavy); shelf.put(dig(), texels=512); shelf.put(boulder(), texels=96, ground=None); shelf.put(shade(), texels=32, ground=None); shelf.put(crater(), texels=128, ground=None); shelf.put(cask(), texels=96); shelf.put(shades(), texels=48, ground=None)


def sounds(desk):
    crack = lambda f, b=9000: lay((0, hiss(.10, 700, b) * fall(.10, .022), 1), (.004, thump(.3, f, .05, 2), .9), (.02, bell(1250, .4, (1, 1.61, 2.7), half=.05), .35))
    desk.put('Creak', lay((0, crack(120), 1), (.22, crack(95), .8), (.30, hiss(.5, 1500, 7000) * fall(.5, .12), .3)), .15); desk.put('Thud', lay((0, thump(.6, 46, .13, 3), 1.3), (0, hiss(.2, 100, 1500) * fall(.2, .05), .8), (.03, crack(80), .5)), .20)
    desk.put('Burst', room(lay((0, crack(48, 11000), 1.4), (.03, crack(66), 1), (.08, crack(90), .8), (0, thump(1.0, 40, .20, 3), 1.2), *[(.10 + .055 * i, crack(120 + 20 * (i % 4)), .4) for i in range(9)]), 1.3, .35), .24)
    desk.put('Roar', room(lay((0, throat(1.3, [(0, 78), (.15, 128), (.7, 108), (1, 62)], 'oh', to='ah', breath=.45, size=2.2) * env(1.3, (0, 0), (.08, 1), (1.0, .85), (1.3, 0)), 1.2), (0, moving(1.3, [(0, 120), (.3, 420), (1, 160)], [(0, 900), (.3, 3200), (1, 1100)]) * env(1.3, (0, 0), (.1, .7), (1.3, 0)), .8)), 1.6, .4), .24)
    desk.put('Neck', lay(*[(.018 * i, lay((0, hiss(.03, 900, 6000) * fall(.03, .006), 1), (0, thump(.06, 260 + 40 * (i % 3), .012, 1.5), .8)), .5 + .1 * (i % 3)) for i in range(7)]), .16); desk.put('Smash', room(lay((0, crack(70, 11000), 1.2), (.02, thump(.5, 60, .10, 2.4), 1), *[(.05 + .04 * i, bell(1300 + 280 * ((i * 3) % 5), .3, (1, 1.61, 2.7), half=.05), .35) for i in range(8)]), .8, .25), .21)
    desk.put('Fists', room(lay((0, thump(.7, 64, .13, 3), 1.3), (0, bell(330, .9, (1, 1.52, 2.3, 3.1), half=.18), .5), (.01, crack(110), .8)), .9, .3), .20); desk.put('Spring', lay((0, thump(.5, 55, .10, 3), 1.2), (.02, moving(.8, [(0, 200), (1, 900)], [(0, 1400), (1, 6000)]) * env(.8, (0, 0), (.08, 1), (.8, 0)), .9)), .17)
    desk.put('Falling', (tone(1.35, (0, 1500), (1, 330)) + .4 * tone(1.35, (0, 3000), (1, 660))) * env(1.35, (0, 0), (.15, .5), (1.2, 1), (1.35, 0)), .08); desk.put('Slam', room(lay((0, thump(1.6, 34, .34, 3.4), 1.6), (0, hiss(1.3, 60, 5000) * fall(1.3, .22), 1.1), (.02, crack(50, 11000), 1.2), (.09, crack(72), .8), (.17, crack(90), .6), (.25, hiss(1.2, 1500, 8000) * fall(1.2, .3), .5)), 1.7, .4), .27)
    desk.put('Boom', room(lay((0, thump(1.4, 40, .28, 3.2), 1.5), (0, moving(1.6, [(0, 120), (1, 60)], [(0, 9000), (.3, 2600), (1, 500)]) * fall(1.6, .32), 1.2), (.03, crack(60, 11000), 1), *[(.2 + .07 * i, bell(1100 + 330 * ((i * 3) % 5), .4, (1, 1.61, 2.7), half=.06), .22) for i in range(10)]), 1.8, .4), .26); desk.put('Step', lay((0, thump(.4, 62, .08, 2.6), 1.2), (.01, hiss(.16, 1400, 6500) * fall(.16, .04), .7)), .14)
    blip = lambda f, d: np.sign(np.sin(span(d) * f * TAU)) * env(d, (0, .5), (d * .8, .4), (d, 0)); desk.put('Cool', lay((0, blip(196, .11), 1), (.14, blip(233, .11), 1), (.28, blip(196, .11), 1), (.42, blip(294, .34), 1), (.42, blip(147, .34), .8), (.42, thump(.3, 73, .08, 2), 1)), .09); desk.put('Freeze', room(lay(*[(.05 * i, crack(130 - 8 * i), .5) for i in range(9)], (0, moving(.8, [(0, 900), (1, 3000)], [(0, 4000), (1, 10000)]) * env(.8, (0, 0), (.5, .7), (.8, 0)), .8), (.48, thump(.5, 62, .10, 2.5), 1)), 1.0, .3), .19)
