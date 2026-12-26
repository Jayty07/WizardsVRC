"""Frost Shard. An ermine who throws ice for a living, on skates, off the back of a painted wagon. He does his act on a snowman first, strapped to a wheel;
then he does it on whoever the spell's for, who ends up on a wheel of their own. The ice he works on isn't as thick as he thinks."""
from psxkit.shop import *

NAME = 'FrostShard'
BOARD = vec(-2.15, 1.20, .62)
FACES = vec(2.15, 0, -.62) / np.linalg.norm([2.15, 0, .62])         # (the way the wheel faces: at him)


def shard(s, c, d, L, r, mat, bone=None, flat_=.55):
    """A blade of ice: d is where it points."""
    d = vec(*d) / np.linalg.norm(d); c = vec(*c); s.tube([c - d * L * .42, c - d * L * .20, c + d * L * .10, c + d * L * .58], [r * .35, r * .95, r, r * .02], mat, n=5, flat=(1, flat_), bone=bone)


def bowler(s, c, R, bone=None):
    ring = lambda r, y, n=16: [c + R @ vec(math.sin(TAU * i / n) * r, y, math.cos(TAU * i / n) * r * 1.06) for i in range(n)]; s.rings([ring(.118, .000), ring(.172, .002), ring(.182, .020), ring(.170, .014), ring(.112, .012), ring(.112, .060), ring(.100, .105), ring(.060, .135), ring(.01, .143)], 'felt', bone=bone); s.rings([ring(.1135, .010), ring(.1165, .012), ring(.1165, .042), ring(.1125, .044)], 'lining', cap0=False, cap1=False, bone=bone); s.slab([(-.02, -.01), (.02, -.01), (.03, .10), (0, .14), (-.03, .10)], .008, 'iceB', c=c + R @ vec(.118, .03, 0), rot=(0, 90, -14), bone=bone)


def hat():
    s = Sculpt('Bowler'); s.paint('felt', 'cloth', C(.12, .16, .34)); s.paint('lining', 'cloth', C(.86, .18, .24)); s.paint('iceB', 'gem', C(.36, .70, 1)); bowler(s, vec(0, 0, 0), euler(0, 0, 0)); return s


def thrower():
    s = Sculpt('Thrower'); s.about = True; s.crease = 48
    s.paint('fur', 'fur', C(.97, .97, 1), len=.04); s.paint('hide', 'fur', C(.80, .82, .92)); s.paint('tip', 'fur', C(.10, .10, .16)); s.paint('suit', 'knit', C(.95, .96, 1)); s.paint('coat', 'velvet', C(.15, .24, .58)); s.paint('lining', 'cloth', C(.86, .18, .24)); s.paint('silver', 'metal', C(.86, .92, 1)); s.paint('boot', 'leather', C(.72, .14, .20), stitch=1); s.paint('blade', 'metal', C(.80, .88, .98)); s.paint('felt', 'cloth', C(.12, .16, .34)); s.paint('glove', 'cloth', C(1, 1, 1)); s.paint('ice', 'gem', C(.60, .88, 1)); s.paint('iceB', 'gem', C(.36, .70, 1)); s.paint('nose', 'plain', C(.90, .52, .58)); s.paint('mouth', 'plain', C(.62, .18, .26)); s.paint('tooth', 'plain', C(1, 1, 1)); s.paint('belt', 'leather', C(.34, .20, .16)); s.paint('pink', 'plain', C(.96, .74, .80))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, .80, .0)), ('Belly', 'Hips', (0, .96, .0)), ('Chest', 'Belly', (0, 1.14, .01)), ('Neck', 'Chest', (0, 1.36, .0)), ('Head', 'Neck', (0, 1.52, -.03)), ('Jaw', 'Head', (0, 1.555, -.10)), ('Hat', 'Head', (0, 1.735, .0)), ('Eye', 'Head', (0, 1.63, -.16))):
        s.bone(n, at, up)
    trunk = chain([(0, .80, 0), (0, .96, 0), (0, 1.14, .01), (0, 1.36, 0), (0, 1.52, -.03)], ['Hips', 'Belly', 'Chest', 'Neck', 'Head'], soft=.35)
    s.loft([((0, .70, .0), .10, .10), ((0, .78, .0), .158, .150), ((0, .92, -.005), .138, .125), ((0, 1.02, -.005), .134, .120), ((0, 1.18, -.010), .165, .138), ((0, 1.29, -.005), .150, .120), ((0, 1.36, .0), .098, .092)], 'suit', n=14, bone=trunk); s.tube([(0, 1.33, .0), (0, 1.42, -.005), (0, 1.55, -.02)], [.092, .080, .088], 'fur', n=10, bone=trunk)

    def stripes(T, names):              # his suit goes round in blue and white; so do his stockings
        k = T.mat == names.index('suit'); y, x = T.P[:, 1], np.abs(T.P[:, 0]); u = np.where((x > .19) & (y > .85), x * 1.0 + (1.3 - y) * .55, y); T.rgb[k & ((u / .058).astype(int) % 2 == 0)] = np.array([.13, .22, .56])
    s.decal(stripes)
    # his tail-coat: a collar that stands up, a front cut away to nothing, two long tails
    front = lambda a, y, k: vec(math.sin(a) * (curve([(.92, .150), (1.02, .150), (1.18, .180), (1.29, .164), (1.37, .118)], y) + k), y, -math.cos(a) * (curve([(.92, .136), (1.02, .136), (1.18, .152), (1.29, .134), (1.37, .108)], y) + k))
    s.sheet(lambda u, v: front(math.radians(lerp(lerp(74, 34, v), 360 - lerp(74, 34, v), u)), lerp(.90, 1.36, v), .006), 18, 6, .018, 'coat', edge='silver', bone=trunk)
    s.sheet(lambda u, v: front(math.radians(lerp(52, 308, u)), 1.335 + .085 * v, .004 + .040 * v), 12, 2, .016, 'coat', edge='silver', bone='Chest')
    for x in (-1, 1):
        n = 'Skirt' + 'LR'[x < 0]; s.bone(n, (x * .075, .93, .135), 'Hips'); s.bone(n + 'b', (x * .085, .66, .20), n); s.sheet(lambda u, v, x=x: vec(x * lerp(.002, .150 - .055 * v, u), lerp(.955, .36 + .10 * u, v), lerp(.136, .118, u) + .115 * v + .012 * math.sin(u * 7)), 5, 7, .016, 'coat', edge='silver', bone=chain([(x * .075, .93, .135), (x * .085, .66, .20), (x * .06, .36, .25)], [n, n + 'b'], soft=.4)); s.blob((x * .062, .955, .150), (.018, .018, .010), 'silver', n=7, k=3, bone='Hips')
        for k in range(3):              # buttons down either side of the front of it
            a = math.radians(lerp(66, 42, k / 2)) * x; p = front(a, .98 + .13 * k, .022); s.blob(p, (.016, .016, .010), 'silver', n=7, k=3, rot=(0, math.degrees(-a), 0), bone='Chest' if k else 'Belly')
    s.belt((0, .925, -.002), .150, .137, .050, .014, 'lining', n=14, bone='Belly')
    # his stock in trade, across his chest
    P = [front(math.radians(a), y, .024) for a, y in ((-62, 1.31), (-34, 1.25), (-6, 1.17), (22, 1.08), (46, 1.00))]; s.tube(P, .024, 'belt', n=5, flat=(1.4, .5), bone='Chest')
    for i in range(5):
        p = lerp(P[0], P[4], .10 + .20 * i); p = front(math.atan2(p[0], -p[2]), p[1], .046); shard(s, p, (.35, .94, 0), .17, .020, 'ice' if i % 2 else 'iceB', 'Chest')
    for i, (y, z) in enumerate(((.86, .14), (.72, .36), (.66, .60), (.74, .82))):          # a long tail, dipped in ink
        s.bone('Tail%d' % i, (0, y, z), 'Hips' if i == 0 else 'Tail%d' % (i - 1))
    T_ = [(0, .86, .10), (0, .72, .36), (0, .66, .60), (0, .74, .82), (0, .90, 1.00)]; s.tube(bend(T_, 12), even([.050, .062, .066, .060, .030]), 'fur', n=8, bone=chain(T_, ['Tail0', 'Tail1', 'Tail2', 'Tail3'], soft=.4)); s.spike((0, .83, .925), (0, 1.02, 1.08), .062, 'tip', n=8, steps=3, bone='Tail3')
    for side, x in SIDES:
        H, K, F = (x * .088, .78, .0), (x * .100, .46, -.035), (x * .100, .15, .015); leg = chain([H, K, F], ['Leg' + side, 'Shin' + side, 'Foot' + side], soft=.25); s.bone('Leg' + side, H, 'Hips'); s.bone('Shin' + side, K, 'Leg' + side); s.bone('Foot' + side, F, 'Shin' + side); s.tube(bend([H, K, F], 6), even([.090, .066, .054, .046]), 'suit', n=8, bone=leg)
        s.loft([((x * .10, .055, -.045), .052, .120), ((x * .10, .085, -.045), .056, .125), ((x * .10, .125, -.010), .052, .085), ((x * .10, .20, .015), .058, .060), ((x * .10, .26, .010), .066, .066), ((x * .10, .262, .010), .050, .050)], 'boot', n=10, bone='Foot' + side); [s.tube([(x * .10 - .030, .125 + .035 * k, -.075 + .030 * k), (x * .10 + .030, .135 + .035 * k, -.075 + .030 * k)], .007, 'glove', n=4, bone='Foot' + side) for k in range(3)]
        s.slab([(-.170, .014), (-.150, .0), (.120, .0), (.135, .012), (.120, .030), (-.130, .030), (-.160, .062), (-.185, .058)], .012, 'blade', c=(x * .10, .0, .0), rot=(0, 90, 0), bone='Foot' + side); [s.tube([(x * .10, .026, z), (x * .10, .062, z)], .011, 'blade', n=5, bone='Foot' + side) for z in (-.105, .075)]      # skates, curled at the toe
        S, E, W = (x * .165, 1.27, .0), (x * .30, 1.05, .035), (x * .32, .83, -.03); arm = chain([S, E, W], ['Arm' + side, 'Fore' + side, 'Hand' + side], soft=.25); s.bone('Arm' + side, S, 'Chest'); s.bone('Fore' + side, E, 'Arm' + side); s.bone('Hand' + side, W, 'Fore' + side)
        s.blob(S, (.074, .070, .070), 'coat', n=9, k=5, bone='Arm' + side); s.tube(bend([S, E, W], 6), even([.058, .050, .044, .036]), 'coat', n=8, bone=arm); e = vec(*E); w = vec(*W); d = (w - e) / np.linalg.norm(w - e); s.tube([w - d * .10, w - d * .015], [.056, .062], 'coat', n=9, bone='Fore' + side); s.belt(w - d * .025, .060, .060, .018, .006, 'silver', n=9, bone='Fore' + side); s.blob(w - d * .02, .040, 'glove', n=8, k=4, bone='Hand' + side)
        h = w + d * .055; s.blob(h, (.040, .050, .048), 'glove', n=9, k=5, bone='Hand' + side)
        for i in range(3):              # fingers half shut, to hold a blade between
            p = h + [x * .012 * (i - 1), -.030, -.028 + .026 * i]; s.tube([p, p + d * .045 + [-x * .012, 0, -.004], p + d * .072 + [-x * .034, 0, -.004]], [.017, .016, .011], 'glove', n=5, bone='Hand' + side)
        s.tube([h + [-x * .02, 0, -.038], h + d * .035 + [-x * .040, 0, -.050], h + d * .062 + [-x * .044, 0, -.038]], [.017, .016, .011], 'glove', n=5, bone='Hand' + side); s.bone('Palm' + side, h + d * .06 + [-x * .03, 0, 0], 'Hand' + side)
        for i in range(3):              # three to a hand, spread like cards (the film puts them there and takes them away)
            q = 'Ice%s%d' % (side, i); c = h + d * .06 + vec(-x * .030, 0, 0); s.bone(q, c, 'Hand' + side); a = math.radians(26 * (i - 1)); g = d * math.cos(a) + vec(0, 0, -1) * math.sin(a); shard(s, c + g * .12, g, .28, .026, 'ice' if i != 1 else 'iceB', q)
    # a flat narrow head, round ears, a moustache he waxes, and a bowler he can catch on it
    along(s, [(.115, 1.625, .045, .045, .045), (.085, 1.630, .100, .090, .080), (.0, 1.638, .122, .102, .088), (-.075, 1.628, .114, .086, .072), (-.135, 1.606, .080, .058, .044), (-.185, 1.592, .050, .038, .026), (-.215, 1.588, .024, .020, .014)], 'fur', n=13, bone='Head', power=2.1); along(s, [(.0, 1.566, .080, .014, .030), (-.09, 1.560, .066, .013, .026), (-.150, 1.566, .042, .011, .018), (-.185, 1.572, .016, .007, .009)], 'fur', n=9, bone='Jaw'); s.blob((0, 1.570, -.095), (.050, .012, .080), 'mouth', n=8, k=3, bone='Head'); s.blob((0, 1.600, -.222), (.018, .014, .013), 'nose', n=7, k=4, bone='Head')
    eyes(s, (.062, 1.648, -.118), .027, (.30, .66, 1), lid=.62, bone='Head', out=.36)
    for x in (-1, 1):
        s.blob((x * .100, 1.722, .030), (.040, .040, .016), 'fur', n=8, k=4, rot=(0, 0, -x * 34), bone='Head'); s.blob((x * .102, 1.722, .021), (.024, .025, .012), 'pink', n=7, k=3, rot=(0, 0, -x * 34), bone='Head'); s.tube([(x * .006, 1.582, -.212), (x * .045, 1.572, -.200), (x * .090, 1.580, -.185), (x * .120, 1.606, -.172), (x * .110, 1.628, -.165), (x * .095, 1.618, -.168)], [.012, .012, .010, .007, .005, .003], 'tip', n=5, bone='Head'); s.spike((x * .018, 1.576, -.186), (x * .020, 1.548, -.186), .008, 'tooth', n=4, steps=1, bone='Head'); s.tube([(x * .030, 1.690, -.142), (x * .062, 1.704, -.128), (x * .096, 1.692, -.100)], [.007, .010, .004], 'tip', n=4, bone='Head')
    bowler(s, vec(.012, 1.735, .0), euler(-4, 0, -9), 'Hat'); return s


def act(s):
    r = Reel(s, dict(Glide=1.2, Spin=1.1, Show=5.0, Wait=2.4, Throw=2.4, Fall=2.4), loops=('Wait',), legs=dict(L=('LegL', 'ShinL', 'FootL'), R=('LegR', 'ShinR', 'FootR')), springs=[(['Tail0', 'Tail1', 'Tail2', 'Tail3'], (.10, .18, .0022)), (['SkirtL', 'SkirtLb'], (.14, .22, .003)), (['SkirtR', 'SkirtRb'], (.14, .22, .003))])
    # off the step in one bound; then on one blade and the other, low, his arms out like a crow's
    a = r['Glide']; a.k('Hips', y=[(0, 0), (.08, -.16), (.18, .30), (.32, -.16), (.6, -.12), (.86, -.14), (1, -.04)], rx=[(0, 0), (.16, 12), (.34, 34), (.8, 32), (1, 8)], rz=[(.3, 0), (.44, -12), (.62, 10), (.84, -8), (1, 0)]); a.k('Neck', rx=[(.1, 0), (.34, -26), (.8, -26), (1, -6)]); a.both('Arm', rz=[(0, 0), (.16, 96), (.34, 74), (.8, 78), (1, 50)], ry=[(.2, 0), (.4, 14), (.8, 14), (1, 0)]); a.both('Fore', rx=[(0, 0), (.2, -20), (1, -10)])
    a.foot('R', [(0, (0, 0, 0)), (.10, (0, 0, 0)), (.20, (0, .36, -.18)), (.32, (0, .10, -.20)), (.46, (.16, .22, -.52)), (.58, (0, 0, .10)), (.72, (0, 0, .05)), (.84, (.14, .20, -.46)), (1, (0, 0, 0))], [(.16, 0), (.30, 30), (.46, 60), (.58, 0), (.72, 0), (.84, 50), (1, 0)]); a.foot('L', [(0, (0, 0, 0)), (.10, (0, 0, 0)), (.20, (0, .30, .26)), (.32, (0, 0, .16)), (.46, (0, 0, .10)), (.60, (-.16, .22, -.52)), (.72, (-.12, .20, -.46)), (.86, (0, 0, .10)), (1, (0, 0, 0))], [(.46, 0), (.60, 60), (.72, 50), (.86, 0)])
    # round, and round tighter; and stops dead with a hand up
    q = r['Spin']; q.k('Bob', ry=[(0, 0), (.18, 260), (.40, 1180), (.60, 2000), (.72, 2160)]); q.both('Arm', rz=[(0, 50), (.14, 86), (.30, -2), (.58, -2), (.70, 112), (1, 104)], rx=[(.14, 0), (.30, -46), (.58, -46), (.70, 0)]); q.both('Fore', rx=[(.14, 0), (.30, -96), (.58, -96), (.70, 0), (1, -8)]); q.k('ArmR', rz=[(.70, 0), (.80, 46), (1, 42)]); q.k('Hips', y=[(0, -.04), (.16, -.14), (.32, .02), (.60, .03), (.70, -.13), (.84, -.03), (1, -.04)]); q.foot('R', [(0, (0, 0, 0)), (.14, (.20, .20, .10)), (.30, (-.08, .30, .10)), (.58, (-.08, .30, .10)), (.70, (.10, 0, .30)), (1, (.08, 0, .26))], [(.14, 0), (.3, 26), (.58, 26), (.70, -14), (1, -10)]); q.k('Head', rx=[(.60, 0), (.72, -16), (1, -10)], rz=[(.7, 0), (.84, 8), (1, 6)]); q.k('Chest', rx=[(.6, 0), (.72, -14), (1, -10)]); q.k('Jaw', rx=[(.68, 0), (.76, 22), (1, 8)])
    # ---- the snowman's on his left: two flicked off, one after a turn, and the last with his back to it
    b = r['Show']; b.both('Arm', rz=[(0, 104), (.06, 20), (1, 14)]); b.k('ArmR', rz=[(0, 42), (.06, 0)]); b.k('Bob', ry=[(0, 0), (.05, 0), (.10, -74), (.31, -74), (.355, -434), (.42, -434), (.50, -614), (.70, -614), (.78, -720)]); b.k('Hips', y=[(0, -.04), (.08, -.05), (.30, -.05), (.33, -.13), (.36, -.02), (.40, -.08), (.70, -.02), (.90, -.02), (1, -.05)])
    for i, (at_, side) in enumerate(((.180, 'R'), (.265, 'L'), (.365, 'R'))):          # back past his ear; over; and through
        b.k('Arm' + side, rx=[(at_ - .09, 0), (at_ - .045, -168), (at_ - .025, -186), (at_, -62), (at_ + .03, -34), (at_ + .09, 0)]); b.k('Fore' + side, rx=[(at_ - .09, 0), (at_ - .035, -84), (at_, -4), (at_ + .09, 0)]); b.k('Chest', ry=[(at_ - .08, 0), (at_ - .03, 26 if side == 'R' else -26), (at_ + .01, -26 if side == 'R' else 26), (at_ + .07, 0)], rx=[(at_ - .06, 0), (at_ - .03, -8), (at_ + .01, 14), (at_ + .07, 0)]); b.k('Head', ry=[(at_ - .08, 0), (at_ - .03, -22 if side == 'R' else 22), (at_ + .01, 18 if side == 'R' else -18), (at_ + .07, 0)])
    b.foot('L', [(.10, (0, 0, 0)), (.14, (0, .16, .14)), (.18, (0, 0, .24)), (.225, (0, 0, .2)), (.25, (0, 0, 0)), (.33, (0, 0, 0)), (.345, (0, .22, .0)), (.365, (0, 0, .24)), (.41, (0, 0, 0))]); b.foot('R', [(.21, (0, 0, 0)), (.235, (0, .14, .12)), (.265, (0, 0, .22)), (.30, (0, 0, 0)), (.33, (0, 0, 0)), (.355, (0, .16, 0)), (.38, (0, 0, 0))])
    b.k('ArmL', rx=[(.44, 0), (.50, -70), (.60, -70), (.66, 0)], rz=[(.44, 0), (.50, -14), (.60, -14), (.66, 0)]); b.k('ForeL', rx=[(.44, 0), (.50, -112), (.60, -112), (.66, 0)]); b.k('Head', rx=[(.44, 0), (.50, 14), (.555, 10), (.60, -12), (.66, 0)], ry=[(.44, 0), (.50, 14), (.56, 14), (.62, 0)])        # (he looks at his nails)
    b.k('ArmR', rx=[(.48, 0), (.535, -70), (.555, -60), (.575, 58), (.62, 40), (.68, 0)], rz=[(.5, 0), (.56, 16), (.60, 10), (.68, 0)]); b.k('ForeR', rx=[(.48, 0), (.54, -110), (.575, -14), (.68, 0)]); b.k('Hips', ry=[(.52, 0), (.555, -12), (.58, 14), (.66, 0)])
    b.k('Hips', rx=[(.76, 0), (.83, 52), (.90, 52), (.96, 0)]); b.k('Neck', rx=[(.76, 0), (.83, 14), (.90, 14), (.96, 0)]); b.k('ArmR', rx=[(.76, 0), (.80, -150), (.83, -140), (.90, -140), (.96, 0)], rz=[(.76, 0), (.83, 50), (.90, 50), (.96, 0)]); b.k('ForeR', rx=[(.76, 0), (.80, -60), (.83, 0), (.90, 0), (.96, 0)]); b.k('ArmL', rx=[(.76, 0), (.83, 46), (.90, 46), (.96, 0)], rz=[(.76, 0), (.83, 26), (.90, 26), (.96, 0)]); b.k('Hat', x=[(.79, 0), (.835, .30), (.895, .30), (.94, 0)], y=[(.79, 0), (.835, .30), (.895, .30), (.94, 0)], z=[(.79, 0), (.835, .10), (.895, .10), (.94, 0)], rz=[(.79, 0), (.835, 40), (.895, 40), (.94, 0)]); b.foot('R', [(.76, (0, 0, 0)), (.83, (.06, 0, -.24)), (.90, (.06, 0, -.24)), (.96, (0, 0, 0))])
    b.k('Jaw', rx=[(.60, 0), (.64, 18), (.72, 6), (.96, 0)])
    # one flipped up and caught by the point, over and over
    w = r['Wait']; w.k('ArmR', rx=[(0, -44), (.20, -62), (.30, -46), (.5, -44), (.70, -62), (.80, -46), (1, -44)], rz=14); w.k('ForeR', rx=[(0, -64), (.20, -84), (.30, -60), (.5, -64), (.70, -84), (.80, -60), (1, -64)]); w.k('ArmL', rz=30, rx=12); w.k('ForeL', rx=-70, rz=20); w.w('Hips', y=(.012, 2, 0, -.03), rz=(2, 1)); w.k('Head', rx=[(0, 4), (.22, -10), (.36, 2), (.5, 4), (.72, -10), (.86, 2), (1, 4)], ry=-6); w.foot('L', [(0, (0, 0, 0))])
    # ---- the act: one (.26), two (.46), and the third (.66) with the whole of him behind it
    t = r['Throw']; t.both('Arm', rz=[(0, 14), (.8, 12), (1, 14)]); t.k('ArmR', rx=[(0, -44), (.05, -40)]); t.k('ArmR', rx=[(.05, 0), (.12, 40), (.5, 40), (1, 0)]); t.k('ForeR', rx=[(0, -64), (.1, 0)])
    for i, (at_, side) in enumerate(((.26, 'R'), (.46, 'L'), (.66, 'R'))):
        z = 1 + .12 * i; g = 1 if side == 'R' else -1; t.k('Arm' + side, rx=[(at_ - .16, 0), (at_ - .07, -170 * z), (at_ - .04, -178 * z), (at_, -70), (at_ + .05, -20), (at_ + .13, 0)]); t.k('Fore' + side, rx=[(at_ - .16, 0), (at_ - .06, -92), (at_, -2), (at_ + .12, 0)]); t.k('Chest', ry=[(at_ - .14, 0), (at_ - .05, 34 * g * z), (at_ + .015, -34 * g * z), (at_ + .12, 0)], rx=[(at_ - .12, 0), (at_ - .05, -12 * z), (at_ + .02, 18 * z), (at_ + .12, 0)]); t.k('Hips', ry=[(at_ - .12, 0), (at_ - .04, 16 * g), (at_ + .02, -18 * g), (at_ + .11, 0)], y=[(at_ - .12, 0), (at_ - .05, -.05), (at_ + .02, -.10 * z), (at_ + .12, -.02)]); t.k('Neck', ry=[(at_ - .14, 0), (at_ - .05, -34 * g), (at_ + .015, 30 * g), (at_ + .12, 0)])
        f = 'L' if side == 'R' else 'R'; t.foot(f, [(at_ - .13, (0, 0, 0)), (at_ - .07, (0, .18 * z, .12)), (at_ - .005, (0, 0, .30 * z)), (at_ + .06, (0, 0, .26)), (at_ + .13, (0, 0, 0))], [(at_ - .13, 0), (at_ - .07, -20), (at_, 0)])
    t.foot('R', [(.64, (0, 0, 0)), (.72, (.10, .40, -.50)), (.90, (.06, .30, -.46)), (1, (0, 0, 0))], [(.64, 0), (.72, 70), (.9, 60), (1, 0)]); t.k('Hips', rx=[(.62, 0), (.72, 34), (.88, 30), (1, 0)]); t.k('Neck', rx=[(.62, 0), (.72, -28), (.88, -26), (1, 0)]); t.both('Arm', rz=[(.68, 0), (.76, 60), (.90, 56), (1, 0)])
    # ---- takes his bow; hears something; looks at his feet, at us, and he's gone (.52). Then his hand comes up for the hat
    e = r['Fall']; e.k('Hips', rx=[(0, 0), (.10, 48), (.18, 48), (.27, 0)], y=[(0, 0), (.30, -.02), (.34, -.09), (.46, -.09), (.52, 0)]); e.both('Arm', rz=[(0, 14), (.10, 84), (.18, 84), (.27, 40), (.33, 34), (.42, 44), (.50, 60), (.55, 168), (1, 168)]); e.both('Fore', rx=[(.27, 0), (.33, -30), (.48, -40), (.55, 0)]); e.k('Neck', rx=[(.24, 0), (.30, 34), (.37, 34), (.41, -8), (.50, -6), (.56, 0)]); e.k('Head', rx=[(.24, 0), (.30, 24), (.37, 24), (.41, 0)], rz=[(.40, 0), (.43, 10), (.50, 10), (.54, 0)]); e.k('Jaw', rx=[(.38, 0), (.42, 10), (.50, 8), (.53, 34), (.6, 30)])
    e.foot('L', [(.30, (0, 0, 0)), (.33, (.05, .10, 0)), (.36, (.05, 0, 0)), (1, (0, 0, 0))]); e.air([(.50, 0), (.53, 1), (1, 1)]); e.k('Hat', s=[(.505, 1), (.52, .01), (1, .01)]); e.k('ArmL', rz=[(.60, 0), (.74, 150), (1, 150)]); e.k('ArmR', rx=[(.6, 0), (.8, 0), (.86, -14), (.92, 10), (1, 0)])
    return r.after('Spin', 'Glide').after('Show', 'Spin').into('Show', 'Wait').like('Throw', 'Wait').after('Fall', 'Throw')


def pond():
    """x to his right, z ahead of him: he does it all on 0, 0, 0."""
    s = Sculpt('Pond'); s.crease = 44; rng = np.random.RandomState(12)
    s.paint('ice', 'marble', C(.60, .84, .97), color2=C(.95, 1, 1)); s.paint('floe', 'marble', C(.68, .89, 1), color2=C(1, 1, 1)); s.paint('deep', 'plain', C(.05, .12, .30), brush=.2); s.paint('snow', 'plain', C(.95, .98, 1), brush=.10, edge=.3); s.paint('reed', 'plain', C(.62, .52, .30)); s.paint('mace', 'velvet', C(.36, .20, .12)); s.paint('red', 'wood', C(.80, .15, .17), edge=.6); s.paint('blue', 'wood', C(.15, .32, .66), edge=.6); s.paint('cream', 'wood', C(.96, .90, .76), edge=.5); s.paint('oak', 'wood', C(.46, .30, .20)); s.paint('gold', 'gilt', C(1, .80, .34)); s.paint('iron', 'metal', C(.40, .44, .54)); s.paint('lamp', 'glow', C(1, .74, .32), hot=C(1, .98, .76), cool=C(1, .46, .16)); s.paint('coal', 'stone', C(.12, .11, .15)); s.paint('carrot', 'plain', C(1, .52, .12)); s.paint('felt', 'cloth', C(.12, .12, .17)); s.paint('strap', 'leather', C(.70, .15, .14)); s.paint('rope', 'rope', C(.80, .70, .52)); s.paint('sock', 'knit', C(.86, .22, .26), color2=C(1, 1, 1)) if False else None
    n = 34; o = [1 + .06 * math.sin(3 * a) + .045 * math.sin(7 * a + 1) for a in np.linspace(0, TAU, n + 1)[:-1]]; ring = lambda R, y: [(math.sin(a) * R * k, y, math.cos(a) * R * k) for a, k in zip(np.linspace(0, TAU, n + 1)[:-1], o)]
    s.bone('Ice', (0, 0, 0)); s.rings([ring(2.55, -.01), ring(2.48, .040), ring(.60, .046), ring(.58, .0)], 'ice', cap0=False, cap1=False, bone='Ice'); s.rings([ring(.60, .010), ring(.02, .010)], 'deep', cap0=False, bone='Ice')
    for i in range(9):                  # cuts his blades have left, let into it
        a = rng.uniform(0, TAU); R = rng.uniform(1.0, 2.1); s.tube([(math.sin(a + .16 * k) * R, .047, math.cos(a + .16 * k) * R) for k in range(6)], [.002, .012, .015, .015, .010, .002], 'snow', n=4, flat=(1, .35), bone='Ice')
    c0 = vec(.03, 0, .02)
    for i in range(7):                  # what he stands on: seven pieces that only look like one
        a0, a1 = TAU * (i + .04) / 7, TAU * (i + .96) / 7; rim = [(math.sin(a) * .588 * (1 + .06 * math.sin(3 * a) + .045 * math.sin(7 * a + 1)), math.cos(a) * .588 * (1 + .06 * math.sin(3 * a) + .045 * math.sin(7 * a + 1))) for a in np.linspace(a0, a1, 5)]; q = [(c0[0] + .025 * math.sin((a0 + a1) / 2), c0[2] + .025 * math.cos((a0 + a1) / 2))] + rim; m = np.mean(q, 0); n_ = 'Floe%d' % i; s.bone(n_, (m[0], .022, m[1])); s.slab([(x - m[0], z - m[1]) for x, z in q], .046, 'floe', c=(m[0], .022, m[1]), rot=np.array([[1., 0, 0], [0, 0, 1], [0, 1, 0]]).T @ np.diag([1, 1, -1]), bone=n_)
    s.bone('Bank', (0, 0, 0))
    for i in range(24):                 # snow, banked up behind and to the sides
        a = math.radians(70 + 220 * i / 23); R = 2.62 + .20 * rng.rand(); s.blob((math.sin(a) * R, .03, math.cos(a) * R), (.42 + .16 * rng.rand(), .15 + .13 * rng.rand(), .34 + .12 * rng.rand()), 'snow', n=9, k=5, rot=(0, math.degrees(a), 0), bone='Bank')
    for a, m in ((78, 6), (283, 7), (112, 5)):
        c = vec(math.sin(math.radians(a)) * 2.52, .05, math.cos(math.radians(a)) * 2.52)
        for k in range(m):
            q = c + [rng.uniform(-.16, .16), 0, rng.uniform(-.14, .14)]; h = rng.uniform(.65, 1.15); t_ = q + [rng.uniform(-.14, .14), h, rng.uniform(-.10, .10)]; s.tube([q, lerp(q, t_, .5) + [.02, 0, 0], t_], [.013, .011, .007], 'reed', n=4, bone='Bank'); s.tube([t_ - (t_ - q) * .16, t_ + (t_ - q) * .02], [.030, .030], 'mace', n=7, bone='Bank') if k % 2 == 0 else s.slab([(-.016, 0), (.016, 0), (.020, h * .45), (0, h * .8), (-.018, h * .45)], .006, 'reed', c=q, rot=(rng.uniform(-16, 16), rng.uniform(0, 180), rng.uniform(-16, 16)), bone='Bank')
    # ---- the wagon, side on behind him: red and cream, a roof like a loaf with snow on it, a door in the middle of the side
    g = vec(0, 0, -2.95); s.bone('Wagon', g); L, W = 1.36, .56
    s.box(g + [0, .60, 0], (2 * L, .12, 2 * W), 'oak', bevel=.02, bone='Wagon'); s.box(g + [0, 1.17, 0], (2 * L - .12, 1.06, 2 * W - .10), 'red', bevel=.02, bone='Wagon')
    roof = [(-1.20, 0), (-1.20, .06), (-1.02, .24), (-.60, .42), (0, .50), (.60, .42), (1.02, .24), (1.20, .06), (1.20, 0)]; s.slab([(x * W * 1.04, y) for x, y in roof], 2 * L + .22, 'blue', c=g + [0, 1.70, 0], rot=(0, 90, 0), bone='Wagon'); s.slab([(x * W * .98, y + .035) for x, y in roof[2:-2]] + [(roof[-3][0] * W * .98, .16), (roof[2][0] * W * .98, .16)], 2 * L + .06, 'snow', c=g + [0, 1.70, 0], rot=(0, 90, 0), bone='Wagon')
    for i in range(9):                  # scallops hung along the eaves; panels; and posts turned like barley sugar
        x = -L + .07 + i * (2 * L - .14) / 8; s.slab([(-.15, .05), (.15, .05), (.15, -.04), (.08, -.13), (0, -.16), (-.08, -.13), (-.15, -.04)], .022, 'cream' if i % 2 else 'gold', c=g + [x, 1.70, W + .075], bone='Wagon')
    for x in (-1.24, -.40, .40, 1.24):
        s.box(g + [x, 1.17, W - .02], (.085, 1.04, .075), 'cream', bevel=.015, bone='Wagon')
    for x in (-.82, .82):
        s.box(g + [x, 1.24, W - .035], (.50, .52, .03), 'blue', bone='Wagon'); s.ringtube(g + [x, 1.24, W - .01], .185, .020, 'gold', n=18, k=5, bone='Wagon'); [s.tube([g + [x, 1.24, W - .008], g + [x + math.sin(q) * .15, 1.24 + math.cos(q) * .15, W - .008]], [.016, .012], 'cream', n=4, bone='Wagon') for q in np.linspace(0, TAU, 7)[:-1]]; [s.tube([g + [x + math.sin(q) * .085, 1.24 + math.cos(q) * .085, W - .006], g + [x + math.sin(q + w_) * .135, 1.24 + math.cos(q + w_) * .135, W - .006]], .008, 'cream', n=4, bone='Wagon') for q in np.linspace(0, TAU, 7)[:-1] for w_ in (-.32, .32)]
    s.box(g + [0, 1.12, W - .06], (.68, .94, .05), 'felt', bone='Wagon'); d = g + vec(-.34, 1.12, W - .015); s.bone('Door', d, 'Wagon'); s.box(d + [.34, 0, 0], (.66, .92, .045), 'cream', bevel=.012, bone='Door'); s.box(d + [.34, -.20, .020], (.46, .34, .02), 'red', bone='Door'); s.box(d + [.34, .22, .020], (.40, .30, .02), 'lamp', bone='Door'); [s.box(d + [.34, .22, .034], z, 'gold', bone='Door') for z in ((.42, .022, .014), (.022, .32, .014))]; s.blob(d + [.60, -.02, .035], .022, 'gold', n=7, k=4, bone='Door')
    for k in range(3):
        s.box(g + [0, .50 - .18 * k, W + .12 + .17 * k], (.64 - .02 * k, .045, .19), 'oak', bevel=.01, bone='Wagon')
    [s.box(g + [x, .29, W + .30], (.045, .62, .60), 'oak', bone='Wagon', taper=(1, .35)) for x in (-.33, .33)]
    for i, (x, z) in enumerate(((-.90, W + .06), (.90, W + .06), (-.90, -W - .06), (.90, -W - .06))):     # wheels
        c = g + vec(x, .42, z); m = 'Wheel%d' % i; s.bone(m, c, 'Wagon'); s.ringtube(c, .375, .045, 'cream', n=22, k=5, bone=m); s.ringtube(c, .405, .018, 'iron', n=22, k=4, bone=m); s.blob(c, (.085, .085, .075), 'gold', n=9, k=4, bone=m); [s.tube([c, c + [math.sin(q) * .37, math.cos(q) * .37, 0]], [.026, .022], 'red', n=5, bone=m) for q in np.linspace(0, TAU, 9)[:-1]]
    [s.tube([g + [x, .42, -W - .06], g + [x, .42, W + .06]], .034, 'iron', n=6, bone='Wagon') for x in (-.90, .90)]; s.tube([g + [.86, 2.05, -.14], g + [.86, 2.46, -.14]], .055, 'iron', n=8, bone='Wagon'); s.loft([(g + [.86, 2.44, -.14], .10, .10), (g + [.86, 2.50, -.14], .02, .02)], 'iron', n=8, bone='Wagon'); [s.box(g + [x, .52, 0], (.10, .14, 1.0), 'oak', bone='Wagon') for x in (-.90, .90)]
    # ---- a string of lamps from pole to pole, over his head
    s.bone('Poles', (0, 0, 0)); P = [vec(-2.55, 0, -1.15), vec(2.55, 0, -1.15)]
    for x, p in zip((-1, 1), P):
        s.tube([p, p + [0, 2.75, 0]], [.055, .038], 'cream', n=7, bone='Poles'); [s.belt(p + [0, .25 + .5 * k, 0], .056 - .003 * k, .056 - .003 * k, .13, .006, 'red', n=8, tilt=(0, 0, 18), bone='Poles') for k in range(5)]; s.blob(p + [0, 2.80, 0], .075, 'gold', n=9, k=5, bone='Poles'); s.blob(p + [0, .03, 0], (.24, .11, .22), 'snow', n=9, k=4, bone='Poles')
    sag = lambda u: lerp(P[0], P[1], u) + [0, 2.72 - .62 * 4 * u * (1 - u), 0]; s.tube([sag(u) for u in np.linspace(0, 1, 15)], .012, 'rope', n=4, bone='Poles')
    for i in range(6):
        u = (i + .5) / 6; p = sag(u); m = 'Lamp%d' % i; s.bone(m, p, 'Poles'); s.tube([p + [0, .012, 0], p - [0, .07, 0]], .008, 'rope', n=4, bone=m); s.loft([(p - [0, .06, 0], .03, .03), (p - [0, .09, 0], .078, .078), (p - [0, .16, 0], .105, .105), (p - [0, .23, 0], .078, .078), (p - [0, .26, 0], .03, .03)], 'lamp', n=9, bone=m); [s.belt(p - [0, y, 0], .036, .036, .022, .006, 'red' if i % 2 else 'blue', n=8, bone=m) for y in (.062, .258)]
    # ---- and the wheel, with a snowman on it
    b, f = BOARD, FACES; up = vec(0, 1., 0); side = np.cross(up, f); R = np.stack([side, up, f], 1); q_ = lambda x, y, z=0.: b + side * x + up * y + f * z; s.bone('Stand', (b[0], 0, b[2]))
    for x in (-1, 1):
        s.tube([q_(x * .62, -1.17, -.50), q_(x * .10, .02, -.20)], [.050, .040], 'oak', n=6, bone='Stand'); s.tube([q_(x * .62, -1.17, .18), q_(x * .10, .02, -.18)], [.050, .040], 'oak', n=6, bone='Stand'); s.tube([q_(x * .47, -.84, -.42), q_(x * .47, -.84, .07)], .028, 'oak', n=5, bone='Stand')
    s.tube([q_(-.47, -.84, -.18), q_(.47, -.84, -.18)], .030, 'oak', n=5, bone='Stand'); s.tube([q_(0, 0, -.30), q_(0, 0, .02)], .055, 'iron', n=8, bone='Stand')
    s.bone('Board', b, 'Stand'); face = lambda r, z, n=28: [q_(math.sin(TAU * i / n) * r, math.cos(TAU * i / n) * r, z) for i in range(n)]; cw = lambda r: r[::-1]
    for r0, r1, m in ((.0, .30, 'red'), (.30, .56, 'cream'), (.56, .80, 'blue'), (.80, .92, 'cream')):
        s.rings([face(max(r0, .01), -.03), face(r1, -.03), face(r1, .030 if m != 'cream' else .026), face(max(r0, .01), .030 if m != 'cream' else .026)], m, cap0=r0 == 0, cap1=r0 == 0, bone='Board')
    s.tube([q_(math.sin(a) * .945, math.cos(a) * .945, 0) for a in np.linspace(0, TAU, 33)], .040, 'gold', n=6, bone='Board'); [s.blob(q_(math.sin(a) * .945, math.cos(a) * .945, .045), .024, 'lamp', n=6, k=3, bone='Board') for a in np.linspace(0, TAU, 13)[:-1]]
    for y, r in ((-.32, .255), (.055, .205), (.375, .155)):
        s.blob(q_(0, y, .10), (r, r, r * .85), 'snow', n=12, k=7, rot=R, bone='Board')
    for x in (-1, 1):
        s.tube([q_(x * .16, .10, .12), q_(x * .40, .20, .12), q_(x * .60, .34, .08)], [.018, .015, .008], 'oak', n=5, bone='Board'); s.tube([q_(x * .46, .235, .11), q_(x * .56, .20, .10)], [.010, .004], 'oak', n=4, bone='Board'); s.blob(q_(x * .055, .415, .222), (.021, .023, .014), 'coal', n=7, k=4, rot=R, bone='Board'); s.tube([q_(x * .40, .16, .03), q_(x * .42, .21, .16), q_(x * .40, .26, .03)], .018, 'strap', n=4, bone='Board')
    s.spike(q_(0, .375, .215), q_(.015, .365, .40), .030, 'carrot', n=6, steps=2, bone='Board'); s.ringtube(q_(0, .305, .205), .025, .011, 'coal', n=9, k=4, rot=R, bone='Board'); [s.blob(q_(0, y, z), .019, 'coal', n=6, k=3, bone='Board') for y, z in ((.13, .262), (.03, .270), (-.20, .300), (-.32, .312))]
    for y, r, z in ((.055, .215, .10), (-.32, .265, .10)):
        s.tube([q_(-r - .03, y - .02, .02), q_(-r * .72, y, z + r * .62), q_(0, y, z + r * .87), q_(r * .72, y, z + r * .62), q_(r + .03, y - .02, .02)], .024, 'strap', n=5, flat=(1, 1.5), bone='Board')
    s.bone('SnowHat', q_(0, .52, .10), 'Board'); hat = lambda r, y, n=13: [q_(math.sin(TAU * i / n) * r, .52 + y, .10 + math.cos(TAU * i / n) * r) for i in range(n)]; s.rings([hat(.02, -.012), hat(.19, -.012), hat(.19, .012), hat(.115, .012), hat(.125, .22), hat(.02, .225)], 'felt', bone='SnowHat'); s.rings([hat(.1165, .020), hat(.121, .022), hat(.123, .070), hat(.1185, .072)], 'strap', cap0=False, cap1=False, bone='SnowHat')
    return s


def blade():
    s = Sculpt('Shard'); s.crease = 30; s.paint('ice', 'gem', C(.60, .88, 1)); s.paint('iceB', 'gem', C(.34, .68, 1)); shard(s, (0, 0, 0), (0, 0, 1), .46, .042, 'ice'); shard(s, (.018, .004, -.07), (.05, 0, 1), .22, .026, 'iceB'); shard(s, (-.016, -.004, -.10), (-.06, 0, 1), .18, .022, 'iceB'); return s


def flake():
    """What whoever he does it to ends up on: a wheel of frost standing on its rim, blades all round where they aren't."""
    s = Sculpt('Flake'); s.crease = 36; s.paint('ice', 'gem', C(.66, .91, 1)); s.paint('iceB', 'gem', C(.38, .72, 1)); s.paint('rime', 'plain', C(.96, .99, 1), brush=.08); c = vec(0, 1.12, 0); s.bone('Star', c); p = lambda a, r, z=0.: c + [math.sin(a) * r, math.cos(a) * r, z]
    for i in range(6):
        a = TAU * i / 6; s.tube([p(a, .04), p(a, .60), p(a, 1.20)], [.075, .055, .030], 'ice', n=5, bone='Star'); s.gem(p(a, 1.20), .075, .26, 'iceB', n=5, rot=(0, 0, -math.degrees(a)), bone='Star')
        for r, L in ((.42, .30), (.68, .34), (.92, .20)):
            for x in (-1, 1):
                q = a + x * math.radians(60); e = p(a, r) + [math.sin(q) * L, math.cos(q) * L, 0]; s.tube([p(a, r), e], [.040, .016], 'ice' if r != .68 else 'rime', n=5, bone='Star')
    s.tube([p(a, .62) for a in np.linspace(0, TAU, 7)], .036, 'rime', n=5, bone='Star'); s.tube([p(a, .30) for a in np.linspace(0, TAU, 7)], .034, 'iceB', n=5, bone='Star')
    for i in range(10):                 # the blades: all in the air just off the edge of them
        a = TAU * (i + .5) / 10; r = .86 + .10 * (i % 2); n = 'Pin%d' % i; s.bone(n, p(a, r), 'Star'); shard(s, p(a, r, .16), (0, 0, -1), .44, .040, 'iceB' if i % 2 else 'ice', n)
    for i in range(9):                  # a foot of ice for it to stand in
        a = TAU * i / 9; h = .20 + .16 * ((i * 4) % 3); q = vec(math.sin(a) * .34, 0, math.cos(a) * .16); s.gem(q + [0, h * .32, 0], .080, h * 1.2, 'ice' if i % 2 else 'iceB', n=5, rot=(12 * math.cos(a), 0, -16 * math.sin(a)))
    return s


def make(shelf):
    shelf.put(thrower(), tall=1.88, texels=512, reel=act, free=tuple('Ice%s%d' % (x, i) for x in 'LR' for i in range(3))); shelf.put(pond(), texels=384); shelf.put(blade(), texels=96, ground=None); shelf.put(hat(), texels=96, ground=None); shelf.put(flake(), texels=192)


def sounds(desk):
    def pipe(f, d):                     # a steam organ, out of tune the way they are
        return (tone(d, f * 1.004) + .5 * tone(d, f * 2) + .34 * tone(d, f * 3) + .10 * hiss(d, 2000, 7000)) * env(d, (0, 0), (.02, 1), (d - .05, .8), (d, 0))

    def tune(bars):
        out, at = [], 0
        for f, b in bars:
            if f:
                out.append((at, pipe(f, b * .19), 1))
            at += b * .19
        return lay(*out)
    lead = [(740, 1), (784, 1), (740, 1), (587, 2), (440, 1), (494, 1), (587, 1), (740, 1), (659, 3)]; um = [(147, 1), (370, .8), (0, .2), (370, .8), (0, .2)] * 2 + [(165, 1), (392, .8), (0, .2), (392, .8), (0, .2)] * 2; desk.put('Organ', room(lay((0, tune(lead), 1), (0, tune(um), .5)), .8, .25), .12)
    desk.put('Glide', moving(1.0, [(0, 2200), (.5, 3400), (1, 2600)], [(0, 5000), (.5, 9500), (1, 7000)]) * env(1.0, (0, 0), (.06, 1), (.42, .3), (.5, 1), (.9, .3), (1.0, 0)), .09); desk.put('Spray', hiss(.55, 2500, 10000) * fall(.55, .13), .14); desk.put('Rumble', lay((0, hiss(1.0, 60, 420) * env(1.0, (0, 0), (.1, 1), (.8, .8), (1.0, 0)), 1), (.75, thump(.3, 90, .05, 2), 1), (.86, thump(.25, 140, .04, 2), .7)), .14)
    desk.put('Whip', moving(.24, [(0, 900), (.5, 3000), (1, 900)], [(0, 3000), (.5, 10000), (1, 3000)]) * env(.24, (0, 0), (.09, 1), (.24, 0)), .13); desk.put('Stick', lay((0, thump(.18, 190, .03, 1.5), 1), (0, bell(1900, .5, (1, 1.52, 2.3, 3.1), half=.07), .7), (0, hiss(.06, 2000, 9000) * fall(.06, .015), .7)), .15)
    roll = lay(*[(i * .034 + .004 * (i % 3), hiss(.05, 300, 5200) * fall(.05, .018), .35 + .65 * i / 34) for i in range(34)]); desk.put('Roll', roll, .10); desk.put('Cymbal', lay((0, hiss(1.5, 3500, 11000) * fall(1.5, .34), 1), (0, bell(420, 1.4, (1, 1.34, 1.87, 2.41, 3.3), half=.35), .5), (0, thump(.2, 80, .05, 2), .8)), .16)
    desk.put('Freeze', room(lay(*[(i * .03, bell(1200 + 260 * ((i * 5) % 7), .5, (1, 1.61, 2.7), half=.08), .5) for i in range(12)], (0, moving(.7, [(0, 1200), (1, 4000)], [(0, 6000), (1, 11000)]) * env(.7, (0, 0), (.1, 1), (.7, 0)), .7), (0, thump(.4, 110, .07, 2), .9)), 1.0, .3), .20)
    desk.put('Creak', lay((0, moving(.5, [(0, 300), (1, 700)], [(0, 900), (1, 1600)]) * env(.5, (0, 0), (.2, 1), (.5, 0)), 1), (.30, hiss(.12, 700, 6000) * fall(.12, .03), 1), (.44, hiss(.10, 900, 7000) * fall(.10, .02), .8)), .11); desk.put('Splash', lay((0, hiss(.12, 500, 7000) * fall(.12, .04), 1.1), (.04, moving(1.0, [(0, 300), (1, 900)], [(0, 7000), (1, 2200)]) * fall(1.0, .25), .9), (.02, thump(.4, 75, .09, 2), 1.0)), .19); desk.put('Bloop', lay(*[(t_, tone(.13, (0, f), (1, f * 2.1)) * env(.13, (0, 0), (.02, 1), (.13, 0)), v) for t_, f, v in ((0, 210, 1), (.14, 320, .7), (.24, 260, .8), (.40, 410, .5))]), .12)
