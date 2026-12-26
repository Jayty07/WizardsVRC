"""Aurora Glacier. The floor goes, and there's sea there, with ice on it, and three penguins, who have come for the show. What's under them is a whale with a
glacier on its back and the northern lights in the pleats of its throat. It goes over everyone's heads. The penguins give it marks."""
from psxkit.shop import *

NAME = 'AuroraGlacier'


def whale():
    s = Sculpt('Whale'); s.about = True; s.crease = 58; rng = np.random.RandomState(12)
    s.paint('back', 'skin', C(.13, .25, .47)); s.paint('belly', 'skin', C(.82, .92, 1)); s.paint('fin', 'skin', C(.18, .33, .58)); s.paint('pale', 'skin', C(.70, .84, .97)); s.paint('la', 'glow', C(.24, .96, .66), hot=C(.88, 1, .90), cool=C(.06, .48, .60)); s.paint('lb', 'glow', C(.32, .76, 1), hot=C(.92, 1, 1), cool=C(.14, .28, .88)); s.paint('lc', 'glow', C(.76, .46, 1), hot=C(1, .88, 1), cool=C(.34, .12, .78)); s.paint('ice', 'gem', C(.62, .90, 1)); s.paint('iceB', 'gem', C(.34, .68, 1)); s.paint('green', 'gem', C(.48, .98, .80)); s.paint('snow', 'plain', C(.95, .98, 1), brush=.1); s.paint('mouth', 'plain', C(.30, .16, .34)); s.paint('baleen', 'hair', C(.88, .86, .74), long=.10); s.paint('hide', 'skin', C(.16, .30, .54)); s.paint('barn', 'stone', C(.78, .80, .76))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Chest', 'Bob', (0, .9, -.30)), ('Head', 'Chest', (0, .95, -.95)), ('Jaw', 'Head', (0, .72, -1.02)), ('Hips', 'Chest', (0, .92, .55)), ('TailA', 'Hips', (0, .95, 1.25)), ('TailB', 'TailA', (0, .98, 1.85)), ('Fluke', 'TailB', (0, 1.0, 2.35)), ('Blow', 'Head', (0, 1.52, -1.10)), ('Berg', 'Chest', (0, 1.55, .0)), ('Mouth', 'Head', (0, .85, -2.3))):
        s.bone(n, at, up)
    W = chain([(0, .9, -1.0), (0, .9, -.30), (0, .92, .55), (0, .95, 1.25), (0, .98, 1.85), (0, 1.0, 2.35)], ['Head', 'Chest', 'Hips', 'TailA', 'TailB', 'Fluke'], soft=.45)
    along(s, [(2.45, 1.0, .09, .10, .10), (2.10, .99, .13, .19, .19), (1.70, .97, .22, .27, .27), (1.20, .95, .38, .38, .38), (.60, .92, .60, .53, .52), (.0, .90, .78, .64, .62), (-.55, .90, .85, .66, .56), (-1.05, .92, .83, .60, .30), (-1.45, .93, .74, .47, .20), (-1.80, .90, .58, .32, .16), (-2.10, .85, .36, .19, .11), (-2.30, .81, .14, .08, .06)], 'back', n=18, bone=W, power=2.1)
    along(s, [(-.70, .76, .74, .10, .42), (-1.05, .74, .78, .08, .42), (-1.45, .74, .70, .07, .36), (-1.80, .745, .55, .05, .26), (-2.08, .755, .34, .035, .16), (-2.25, .765, .13, .02, .07)], 'belly', n=16, bone='Jaw'); s.blob((0, .79, -1.45), (.60, .05, .72), 'mouth', n=13, k=3, bone='Head')

    def under(T, names):                # white below, with a ragged edge to it, going to a point along the tail
        x, y, z = T.P[:, 0], T.P[:, 1], T.P[:, 2]; edge = .80 + .045 * np.sin(z * 11) + .03 * np.sin(z * 23 + 1) + .10 * np.clip(z - .5, 0, 2); m = (T.mat == names.index('back')) & (z < 1.75) & (np.abs(x) < .90 - .42 * np.clip(z - .2, 0, 2) + .2 * (z < .2)) & (y < edge); T.rgb[m] = np.array([.80, .90, .99]) * (.72 + .28 * np.clip(T.rgb[m].mean(1, keepdims=True) / .30, 0, 1.2))
    s.decal(under)
    for q in range(-4, 5):              # the pleats of its throat, with the lights in them
        x = q * .15; m = ('la', 'lb', 'lc', 'lb')[(q + 4) % 4]; y = lambda z, x=x: curve([(-2.1, .62), (-1.8, .49), (-1.45, .38), (-1.05, .325), (-.70, .33), (-.2, .285), (.35, .36), (.8, .50)], z) + .52 * (abs(x) / .8) ** 2.2; k = 1 - abs(q) * .07
        s.tube([(x * curve([(-2.05, .45), (-1.5, .95), (-.9, 1.), (.7, .8)], z), y(z) - .012, z) for z in np.linspace(-1.92 * k, -.98, 7)], [.006, .020, .026, .028, .028, .026, .022], m, n=5, bone='Jaw'); s.tube([(x * curve([(-2.05, .45), (-1.5, .95), (-.9, 1.), (.7, .8)], z), y(z) - .012, z) for z in np.linspace(-.98, .62 * k, 7)], [.022, .028, .028, .026, .022, .016, .005], m, n=5, bone=W)
    [s.spike((x * curve([(0, .72), (1, .22)], u), .80, lerp(-1.15, -2.08, u)), (x * curve([(0, .68), (1, .19)], u), .655, lerp(-1.15, -2.06, u)), .040, 'baleen', n=4, steps=1, bone='Head') for x in (-1, 1) for u in np.linspace(0, 1, 9)]
    [s.blob((x * (.12 + .10 * (k % 2)), curve([(-2.1, 1.02), (-1.8, 1.20), (-1.45, 1.38)], -2.08 + .13 * k), -2.08 + .13 * k), (.035, .026, .035), 'hide', n=6, k=3, bone='Head') for x in (-1, 1) for k in range(5)]
    eyes(s, (.745, .90, -1.36), .062, (.50, 1, .88), lid=.62, bone='Head', out=1.45); s.blob((0, 1.50, -1.10), (.13, .045, .15), 'hide', n=9, k=4, bone='Head'); [s.blob((x * .045, 1.535, -1.10), (.022, .014, .07), 'mouth', n=6, k=3, bone='Head') for x in (-1, 1)]
    for side, x in SIDES:
        A, B, D = vec(x * .74, .66, -.62), vec(x * 1.38, .46, -.28), vec(x * 1.98, .36, .22); n0, n1 = 'Fin' + side, 'Fin2' + side; s.bone(n0, A, 'Chest'); s.bone(n1, B, n0); s.sheet(lambda u, v, A=A, B=B, D=D: curve([(0, A), (.5, B), (1, D)], v) + vec(0, 0, (u - .30) * curve([(0, .44), (.45, .50), (.8, .34), (1, .06)], v) + .035 * math.sin(v * 21) * (u < .2)), 5, 9, .085, 'fin', bone=chain([A, B, D], [n0, n1, n1], soft=.35, root='Chest')); s.sheet(lambda u, v, A=A, B=B, D=D: curve([(0, A), (.5, B), (1, D)], v) + vec(0, -.052, (u - .30) * curve([(0, .36), (.45, .42), (.8, .28), (1, .04)], v) + .02), 4, 8, .02, 'pale', bone=chain([A, B, D], [n0, n1, n1], soft=.35, root='Chest')); [s.blob(curve([(0, A), (.5, B), (1, D)], q) + vec(0, .0, -.13), (.05, .05, .04), 'barn', n=6, k=3, bone=n0 if q < .5 else n1) for q in (.22, .48, .74)]
        s.sheet(lambda u, v, x=x: vec(x * (.02 + 1.02 * v), 1.0 + .10 * v * v, 2.28 + .16 * v + (u - .2) * curve([(0, .46), (.4, .44), (.8, .26), (1, .05)], v) + .30 * v * v), 5, 7, .075, 'fin', bone='Fluke'); s.tube([(x * .08, 1.045, 2.36), (x * .45, 1.07, 2.48), (x * .82, 1.13, 2.70)], [.012, .022, .006], 'lb' if x > 0 else 'la', n=4, bone='Fluke')
    s.slab([(-.05, -.02), (.34, -.02), (.40, .22), (.28, .16)], .07, 'fin', c=(0, 1.36, 1.02), rot=(0, -90, 0), bone='Hips'); [s.blob((x, y, z), (.05, .035, .05), 'barn', n=6, k=3, bone='Head') for x, y, z in ((.30, 1.30, -1.62), (.36, 1.28, -1.52), (-.42, 1.32, -1.40), (.02, 1.18, -1.90))]
    # and what it carries: peaks, and the snow between them
    s.blob((0, 1.50, .02), (.50, .13, .72), 'snow', n=13, k=5, bone='Berg')
    for i, (x, z, r, h, lx, lz) in enumerate(((0, .05, .26, 1.05, .02, .06), (.24, -.25, .19, .72, .16, -.10), (-.25, -.18, .20, .80, -.16, -.06), (.22, .36, .17, .60, .14, .14), (-.20, .42, .18, .66, -.10, .18), (0, -.52, .15, .44, .02, -.14), (.03, .68, .14, .40, .0, .18), (.38, .06, .13, .36, .22, .0), (-.39, .12, .13, .40, -.22, .0))):
        s.spike((x, 1.42, z), (x + lx, 1.50 + h, z + lz), r, ('ice', 'iceB', 'green')[i % 3], n=6, steps=2, bone='Berg')
    return s


def swimming(s):
    r = Reel(s, dict(Blow=1.6, Breach=2.2, Sing=1.9, Wait=3.0, Leap=1.6, Wave=2.2), loops=('Wait',), flies=True, root='Chest')
    beat = lambda c, n, amp=1., e=None: (c.w('Chest', e, rx=(3 * amp, n, .0)), c.w('Hips', e, rx=(6 * amp, n, -.10)), c.w('TailA', e, rx=(11 * amp, n, -.20)), c.w('TailB', e, rx=(14 * amp, n, -.30)), c.w('Fluke', e, rx=(20 * amp, n, -.42)), c.wboth('Fin', e, rz=(10 * amp, n, .1)), c.wboth('Fin2', e, rz=(12 * amp, n, -.05)))
    # its back comes up out of it, the whole range; it breathes out (.30); and it goes under again with its tail in the air
    b = r['Blow']; b.k('Bob', y=[(0, -2.3), (.26, -.70), (.46, -.66), (.70, -1.0), (1, -3.4)], rx=[(0, -16), (.26, -4), (.46, 4), (.70, 26), (1, 48)], z=[(0, -1.4), (.46, 0), (1, .9)]); beat(b, 1, .6); b.k('Hips', rx=[(.4, 0), (.7, 14), (1, 6)]); b.k('TailA', rx=[(.4, 0), (.7, 20), (.86, -20), (1, -26)]); b.k('Fluke', rx=[(.5, 0), (.74, 26), (.9, -30), (1, -20)])
    # straight up out of the sea, over on to its back, and down on the whole of its side (.80)
    a = r['Breach']; a.k('Bob', y=[(0, -4.6), (.14, -3.2), (.42, 1.9), (.52, 2.15), (.62, 1.75), (.80, -.95), (.90, -1.5), (1, -2.4)], rx=[(0, -84), (.30, -78), (.52, -44), (.68, -8), (.80, 2), (1, 0)], rz=[(.20, 0), (.44, 50), (.66, 128), (.82, 158), (1, 172)], z=[(0, .9), (.42, .5), (.80, -.5)]); a.k('Hips', rx=[(.1, 0), (.24, 10), (.44, -16), (.70, -10), (.84, 8), (1, 0)]); a.k('TailA', rx=[(.1, 0), (.24, 20), (.46, -24), (.72, -14), (.84, 12), (1, 0)]); a.k('TailB', rx=[(.1, 0), (.26, 22), (.48, -22), (.8, 0)]); a.k('Fluke', rx=[(.1, 0), (.26, 30), (.50, -30), (.8, 0)]); a.both('Fin', rz=[(0, -30), (.24, -30), (.44, 56), (.66, 44), (.80, 10), (1, 0)], ry=[(.2, 0), (.44, -14), (.8, 0)]); a.both('Fin2', rz=[(.2, 0), (.46, 26), (.66, 14), (.8, 0)]); a.k('Jaw', rx=[(.24, 0), (.44, 16), (.66, 8), (.78, 0)])
    # stands up in the water to have a look, and sings
    q = r['Sing']; q.k('Bob', y=[(0, -3.4), (.30, -.62), (.70, -.55), (1, -.72)], rx=[(0, -50), (.30, -44), (.72, -40), (1, -20)], z=[(0, -.7), (.3, -.35), (1, -.2)]); beat(q, 2, .5); q.k('Jaw', rx=[(.30, 0), (.40, 30), (.78, 26), (.92, 0)]); q.during(.40, .80).w('Jaw', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], rx=(5, 6)); q.both('Fin', rz=[(.2, 0), (.40, 46), (.8, 40), (1, 0)]); q.w('Bob', env=[(.4, 0), (.5, 1), (.8, 1), (.9, 0)], rz=(5, 2))
    w = r['Wait']; w.k('Bob', y=[(0, -.72), (.5, -.60), (1, -.72)], rx=[(0, -20), (.5, -17), (1, -20)], z=-.2); beat(w, 2, .5); w.w('Head', ry=(5, 1))
    # under; and then the whole way over
    l = r['Leap']; l.k('Bob', rx=[(0, -60), (.16, -56), (.50, 0), (.84, 52), (1, 40)], rz=[(.2, 0), (.5, 22), (.9, 6), (1, 0)]); beat(l, 1.5, .8); l.k('Hips', rx=[(0, 0), (.3, -10), (.7, 8), (1, 14)]); l.k('TailA', rx=[(0, 10), (.3, -16), (.7, 10), (1, 22)]); l.both('Fin', rz=[(0, -20), (.24, 50), (.74, 40), (1, 60)]); l.k('Jaw', rx=[(.28, 0), (.5, 24), (.9, 28), (1, 10)])
    # head down in the water, tail up out of it; over, and back, and over; and under
    v = r['Wave']; v.k('Bob', rx=[(0, 70), (.2, 78), (1, 84)], y=[(0, -4.4), (.22, -.80), (.72, -.70), (1, -4.6)], z=-1.7); v.k('TailA', rz=[(.14, 0), (.28, 26), (.42, -26), (.56, 26), (.70, 0)], rx=[(0, -8), (1, -4)]); v.k('TailB', rz=[(.16, 0), (.30, 28), (.44, -28), (.58, 28), (.72, 0)]); v.k('Fluke', rz=[(.18, 0), (.33, 34), (.47, -34), (.61, 34), (.74, 0)], rx=[(0, -18), (.7, -14), (.84, 40), (1, 40)])
    return r.into('Sing', 'Wait').after('Leap', 'Wait', .12)


def sea():
    """x right, z ahead: water in facets, each riding up and down by itself; five floes; nobody on them yet."""
    s = Sculpt('Sea'); s.crease = 24; rng = np.random.RandomState(9)
    s.paint('deep', 'marble', C(.05, .19, .42), color2=C(.34, .78, .88)); s.paint('deepB', 'marble', C(.07, .25, .50), color2=C(.42, .90, .84)); s.paint('deepC', 'marble', C(.09, .20, .48), color2=C(.62, .54, .96)); s.paint('foam', 'plain', C(.90, .98, 1), brush=.1); s.paint('ice', 'marble', C(.62, .85, .97), color2=C(.96, 1, 1)); s.paint('iceB', 'gem', C(.40, .74, 1)); s.paint('snow', 'plain', C(.95, .98, 1), brush=.1, edge=.3); s.paint('oak', 'wood', C(.48, .32, .22)); s.paint('flag', 'cloth', C(.90, .28, .24)); s.paint('box', 'wood', C(.60, .42, .26))
    P = [vec(0, 0, 0)] + [vec(math.sin(TAU * i / 7) * 1.42, 0, math.cos(TAU * i / 7) * 1.42) for i in range(7)] + [vec(math.sin(TAU * (i + .5) / 13) * 2.75, 0, math.cos(TAU * (i + .5) / 13) * 2.75) for i in range(13)]
    for i, c in enumerate(P):           # (cells round their middles: each reaches a little under its neighbours, so no gap shows as they ride)
        n_ = 'Swell%d' % i; s.bone(n_, c + [0, .06, 0]); r = .92 if i == 0 else .98 if i < 8 else .92; h = .16; k = 9; o = lambda j, f, y: c + [math.sin(TAU * j / k + i) * r * f * (1 + .06 * math.sin(j * 2.1 + i)), y, math.cos(TAU * j / k + i) * r * f * (1 + .06 * math.sin(j * 2.1 + i))]
        s.rings([[o(j, 1.0, -.20) for j in range(k)], [o(j, .96, .02) for j in range(k)], [o(j, .55, .10) for j in range(k)], [o(j, .02, .20) for j in range(k)]], ('deep', 'deepB', 'deepC')[(i * 2) % 3], cap0=False, bone=n_); s.tube([o(j, .62, .098) for j in np.linspace(i, i + 3.5, 6)], [.004, .018, .024, .022, .014, .003], 'foam', n=4, flat=(1, .4), bone=n_)
    for i, (x, z, R, h) in enumerate(((-2.45, 1.05, .62, .20), (2.35, 1.55, .80, .22), (2.55, -1.10, .60, .24), (-2.35, -1.25, .72, .20), (-.95, 2.65, .42, .16))):          # floes; the second's the best seat
        c = vec(x, .10, z); n_ = 'Floe%d' % i; s.bone(n_, c); k = 8; q = [(math.sin(TAU * j / k) * R * (1 + .14 * math.sin(j * 2.6 + i)), math.cos(TAU * j / k) * R * (1 + .14 * math.sin(j * 2.6 + i))) for j in range(k)]; s.rings([[c + [a * .72, -h * 1.3, b * .72] for a, b in q], [c + [a, -.02, b] for a, b in q], [c + [a * .97, h * .55, b * .97] for a, b in q], [c + [a * .30, h * .72, b * .30] for a, b in q]], 'ice', cap0=False, bone=n_); s.blob(c + [R * .1, h * .55, 0], (R * .72, .07, R * .66), 'snow', n=9, k=4, bone=n_)
        if i != 1:
            [s.spike(c + [math.sin(a) * R * .5, h * .4, math.cos(a) * R * .5], c + [math.sin(a) * R * .7, h + .22 + .30 * rng.rand(), math.cos(a) * R * .7], .13, 'iceB', n=5, steps=1, bone=n_) for a in rng.uniform(0, TAU, 3)]
        else:                           # a plank on two boxes to sit at, and a flag, so that people know
            [s.box(c + [e, h * .55 + .12, .12], (.13, .20, .16), 'box', bevel=.01, rot=(0, -34, 0), bone=n_) for e in (-.34, .34)]; s.box(c + [0, h * .55 + .235, .12], (1.02, .035, .22), 'oak', bevel=.008, rot=(0, 0, 0), bone=n_); s.tube([c + [.58, h * .4, -.20], c + [.58, h + .82, -.20]], [.018, .014], 'oak', n=5, bone=n_); s.bone('Pennant', c + [.58, h + .76, -.20], n_); s.slab([(0, .06), (.36, -.03), (0, -.13)], .010, 'flag', c=c + [.59, h + .76, -.20], bone='Pennant')
    return s


def penguin():
    """One of three. It has a card with it, and all three numbers; the film decides which it shows."""
    s = Sculpt('Penguin'); s.about = True; s.crease = 55; s.paint('coat', 'fur', C(.10, .13, .24), len=.02); s.paint('front', 'fur', C(.97, .98, 1), len=.02); s.paint('hide', 'fur', C(.12, .15, .28)); s.paint('gold', 'plain', C(1, .76, .22)); s.paint('orange', 'plain', C(1, .56, .16)); s.paint('card', 'paper', C(1, .98, .92)); s.paint('ink', 'plain', C(.10, .10, .16), edge=0.); s.paint('oak', 'wood', C(.62, .44, .28)); s.paint('bow', 'cloth', C(.86, .20, .26))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, .13, 0)), ('Chest', 'Hips', (0, .26, 0)), ('Head', 'Chest', (0, .40, -.005)), ('Jaw', 'Head', (0, .445, -.07))):
        s.bone(n, at, up)
    w = across([('Hips', -9), ('Chest', .24), ('Head', .40)], 1, .06); s.loft([((0, .03, .01), .07, .07), ((0, .07, .0), .120, .110), ((0, .18, .0), .135, .122), ((0, .29, .0), .115, .102), ((0, .38, .0), .082, .078), ((0, .42, -.005), .090, .088), ((0, .48, -.005), .092, .090), ((0, .54, .0), .060, .060), ((0, .565, .0), .01, .01)], 'coat', n=14, bone=w)
    s.sheet(lambda u, v: (lambda a, r: vec(math.sin(a) * r, .055 + .30 * v, -math.cos(a) * r * .93 - .003))(math.radians(lerp(-62, 62, u)) * (1 - .25 * v), curve([(0, .108), (.15, .124), (.45, .141), (.75, .124), (1, .092)], v)), 7, 7, .010, 'front', bone=w)
    for x in (-1, 1):
        s.blob((x * .042, .475, -.066), (.030, .036, .024), 'front', n=8, k=5, bone='Head'); s.blob((x * .070, .425, -.050), (.026, .040, .030), 'gold', n=7, k=4, bone='Head'); n = 'Wing' + 'LR'[x < 0]; s.bone(n, (x * .118, .335, .0), 'Chest'); s.sheet(lambda u, v, x=x: vec(x * (.118 + .034 * math.sin(v * 2.4)), .345 - .20 * v, (u - .5) * .085 * (1 - .55 * v * v) + .012), 4, 5, .020, 'coat', bone=n); s.slab([(-.045, -.06), (.045, -.06), (.055, .03), (0, .045), (-.055, .03)], .022, 'orange', c=(x * .055, .012, -.055), rot=(90, 0, 0), bone='Bob'); s.slab([(0, 0), (.052, .028), (.052, -.028)] if x > 0 else [(0, 0), (-.052, -.028), (-.052, .028)], .018, 'bow', c=(0, .372, -.090), bone='Chest')
    eyes(s, (.040, .482, -.078), .0165, (.30, .62, .95), lid=.80, bone='Head', out=.34); s.tube([(0, .452, -.082), (0, .448, -.125), (0, .438, -.155)], [.022, .014, .003], 'orange', n=6, flat=(1.1, .7), bone='Head'); s.tube([(0, .438, -.082), (0, .436, -.115), (0, .434, -.138)], [.016, .010, .003], 'orange', n=5, flat=(1.1, .5), bone='Jaw'); s.blob((0, .372, -.092), (.012, .012, .010), 'bow', n=6, k=3, bone='Chest'); s.spike((0, .05, .085), (0, .035, .150), .035, 'coat', n=5, steps=1, bone='Hips', flat=(1.3, .6))
    # (the card's on a stick, held up in front of it when it's held up at all)
    s.bone('Card', (0, .30, -.17), 'Bob'); s.tube([(0, .16, -.17), (0, .50, -.17)], .010, 'oak', n=5, bone='Card'); s.box((0, .60, -.17), (.30, .24, .016), 'card', bevel=.004, bone='Card')
    seg = lambda x, y, h, bone: s.box((x, y, -.182), h, 'ink', bevel=0, bone=bone); z = 0
    for k, digits in enumerate(('10', '10', '9')):
        n = 'Num%d' % k; s.bone(n, (0, .60, -.18 - (.4 if k == 2 else 0)), 'Card')                                               # (the nine's kept out in front while it's painted, or each has the other's shadow on it)
    s.box((-.062, .60, -.182), (.026, .15, .010), 'ink', bevel=0, bone='Num0')                                                    # (from in front, +x is on our right)
    [s.box((x, .60, -.182), (.024, .15, .010), 'ink', bevel=0, bone='Num0') for x in (-.012, .066)]; [s.box((.027, y, -.182), (.102, .024, .010), 'ink', bevel=0, bone='Num0') for y in (.663, .537)]
    s.box((.040, .60, -.582), (.026, .15, .010), 'ink', bevel=0, bone='Num2'); [s.box((0, y, -.582), (.106, .024, .010), 'ink', bevel=0, bone='Num2') for y in (.663, .600, .537)]; s.box((-.040, .632, -.582), (.026, .062, .010), 'ink', bevel=0, bone='Num2'); return s


def judging(s):
    r = Reel(s, dict(Hop=.7, Look=2.4, Score=2.0), loops=('Look',), flies=True)
    h = r['Hop']; h.k('Bob', y=[(0, -.5), (.30, .42), (.45, .46), (.72, 0), (.78, 0), (1, 0)], rx=[(0, -50), (.35, 10), (.7, 0)]); h.both('Wing', rz=[(0, 0), (.25, 96), (.6, 80), (.8, 10), (1, 0)]); h.k('Hips', sy=[(.68, 1), (.76, .74), (.88, 1.08), (1, 1)]); h.k('Head', rz=[(.78, 0), (.84, 22), (.90, -22), (.96, 10), (1, 0)])
    w = r['Look']; w.k('Head', ry=[(0, 0), (.10, 46), (.30, 46), (.38, -46), (.60, -46), (.68, 0), (1, 0)], rx=[(.68, 0), (.76, 30), (.90, 30), (1, 0)]); w.w('Hips', rz=(4, 2)); w.k('Bob', y=[(0, 0), (.33, 0), (.36, .03), (.39, 0), (1, 0)]); w.both('Wing', rz=[(0, 4), (.34, 20), (.40, 4), (1, 4)])
    h.k('Card', s=.01); w.k('Card', s=.01)         # (put away till it's wanted)
    c = r['Score']; c.k('Card', s=[(0, .01), (.10, .01), (.18, 1.15), (.24, 1), (.9, 1), (1, 1)], y=[(0, -.2), (.10, -.2), (.20, .05), (.26, 0)]); c.both('Wing', rx=[(.06, 0), (.16, -78), (1, -78)], rz=[(.06, 0), (.16, -18), (1, -18)]); c.k('Bob', y=[(.30, 0), (.36, .06), (.42, 0), (.48, .06), (.54, 0)]); c.k('Head', rx=[(.2, 0), (.3, -8), (1, -8)]); c.k('Jaw', rx=[(.30, 0), (.34, 24), (.40, 0), (.46, 24), (.52, 0)])
    return r


def shade():
    s = Sculpt('Shade'); s.paint('dark', 'plain', C(.02, .06, .17), brush=0., edge=0.); out = [(0, 1.0), (.10, .93), (.20, .62), (.24, .30), (.44, .10), (.40, .02), (.22, .12), (.18, -.25), (.07, -.62), (.26, -.86), (.24, -.94), (0, -.84)]; P = out + [(-x, y) for x, y in out[-2:0:-1]]; s.slab([(x, y) for x, y in P], .012, 'dark', rot=(90, 0, 0)); return s


def crest():
    """The wave it makes, as it stops: over their heads, and frozen there, with the lights in it. It comes from -z. Its back's all ribs and runs of foam,
    and its lip has come apart into claws."""
    s = Sculpt('Crest'); s.crease = 34; rng = np.random.RandomState(6); s.paint('ice', 'glaze', C(.22, .58, .92), color2=C(.62, .94, 1)); s.paint('gem', 'gem', C(.60, .92, 1)); s.paint('green', 'gem', C(.44, .98, .78)); s.paint('foam', 'plain', C(.95, 1, 1), brush=.1); s.paint('la', 'glow', C(.24, .96, .66), hot=C(.88, 1, .90), cool=C(.06, .48, .60)); s.paint('lc', 'glow', C(.76, .46, 1), hot=C(1, .88, 1), cool=C(.34, .12, .78))
    prof = [(-1.05, -.05), (-1.00, .55), (-.86, 1.20), (-.56, 1.82), (-.10, 2.22), (.36, 2.30), (.72, 2.06), (.84, 1.74)]; back = [(-1.75, -.05), (-1.52, .75), (-1.25, 1.50), (-.82, 2.14), (-.22, 2.52), (.42, 2.52), (.80, 2.18), (.86, 1.76)]
    f = lambda x: 1 - .30 * abs(x / 1.7) ** 2.2 + .045 * math.sin(4.1 * x + .6) + .03 * math.sin(9.3 * x); rib = lambda x, v: .075 * abs(math.sin(4.6 * x + .5 * math.sin(3 * v))) * math.sin(math.pi * min(1, v * 1.1)); at = lambda a, x, v, off=0.: (lambda q, r: vec(x, q[1] * f(x) + r * (q[1] / 2.5), q[0] * f(x) - .22 * (x / 1.7) ** 2 + r * (q[0] / 1.6)))(curve([(k / 7, vec(*p)) for k, p in enumerate(a)], v), off)
    s.sheet(lambda u, v: at(prof, lerp(-1.75, 1.75, u), v), 14, 11, .06, 'ice'); s.sheet(lambda u, v: at(back, lerp(-1.75, 1.75, u), v, rib(lerp(-1.75, 1.75, u), v)), 26, 12, .06, 'ice')
    for sd in (-1.75, 1.75):
        s.sheet(lambda u, v, sd=sd: lerp(at(prof, sd, u), at(back, sd, u), v), 10, 2, .05, 'ice')
    for i in range(11):                 # what's running back down it, and going grey as it goes
        x = -1.6 + .32 * i + rng.uniform(-.05, .05); a, b = rng.uniform(.06, .34), rng.uniform(.80, .97); V_ = np.linspace(a, b, 9); s.tube([at(back, x + .05 * math.sin(v * 9 + i), v, rib(x, v) + .055) for v in V_], [.006 + .055 * k ** 1.4 for k in np.linspace(0, 1, 9)], ('foam', 'foam', 'la', 'foam', 'lc')[i % 5], n=5, flat=(1, .5))
    for i in range(15):                 # claws of it, off the lip: big ones, with little ones on them
        x = lerp(-1.62, 1.62, i / 14); p = at(prof, x, .985); L = (.62 if i % 3 == 1 else .36) + .22 * rng.rand(); w = 1.25 if i % 3 == 1 else .9; m = ('gem', 'foam', 'green')[i % 3]
        s.tube([p + [0, .14, -.12], p + [0, .06, .10], p + [.03, -.10, .24 * w], p + [.02, -L * .7, .22 * w], p + [0, -L, .06]], [.12 * w, .11 * w, .085 * w, .045, .004], m, n=6); q = p + [.03, -.06, .22 * w]; s.tube([q, q + [.05, .04, .12], q + [.07, -.05, .20], q + [.06, -.16, .19]], [.05, .04, .026, .003], 'foam', n=5); s.blob(p + [0, .17, .02], (.15, .11, .15), 'foam', n=8, k=4)
    for i in range(6):                  # and the lights, going up through it
        x = -1.35 + .54 * i; s.tube([at(prof, x + .06 * math.sin(v * 7 + i), v) + [0, 0, .045] for v in np.linspace(.03, .74, 8)], [.010, .030, .040, .040, .036, .030, .020, .005], 'la' if i % 2 else 'lc', n=4)
    [s.spike((x, -.05, -1.35 - .1 * math.sin(i)), (x * 1.2, .55 + .4 * rng.rand(), -1.75 - .2 * rng.rand()), .19, 'gem' if i % 2 else 'green', n=5, steps=1) for i, x in enumerate(np.linspace(-1.6, 1.6, 8))]; [s.blob((x, .0, -1.0 + .25 * math.sin(i * 2)), (.34, .14, .30), 'foam', n=8, k=4) for i, x in enumerate(np.linspace(-1.7, 1.7, 7))]; return s


def make(shelf):
    shelf.put(whale(), tall=2.6, texels=512, reel=swimming, ground=None); shelf.put(sea(), texels=384, ground=None); shelf.put(penguin(), texels=160, reel=judging, free=('Num0', 'Num1', 'Num2')); shelf.put(shade(), texels=32, ground=None); shelf.put(crest(), texels=256, ground=None)


def sounds(desk):
    desk.put('Sea', moving(3.2, [(0, 200), (.3, 700), (.6, 260), (1, 420)], [(0, 1600), (.3, 5200), (.6, 1900), (1, 3000)]) * env(3.2, (0, 0), (.4, 1), (1.0, .8), (1.8, .4), (2.4, .9), (3.2, 0)), .11); plip = lambda f: tone(.12, (0, f), (1, f * 2.2)) * env(.12, (0, 0), (.015, 1), (.12, 0)); desk.put('Plip', lay((0, plip(420), 1), (.02, hiss(.14, 1200, 7000) * fall(.14, .03), .5)), .10)
    desk.put('Honk', lay((0, throat(.16, [(0, 340), (.4, 430), (1, 300)], 'eh', breath=.3, size=.5) * env(.16, (0, 0), (.02, 1), (.16, 0)), 1), (.20, throat(.22, [(0, 380), (.4, 470), (1, 310)], 'eh', breath=.3, size=.5) * env(.22, (0, 0), (.02, 1), (.22, 0)), 1)), .10)
    desk.put('Spout', lay((0, moving(1.3, [(0, 500), (.2, 1400), (1, 500)], [(0, 4000), (.2, 10000), (1, 3000)]) * env(1.3, (0, 0), (.06, 1), (.5, .5), (1.3, 0)), 1), (0, tone(.5, (0, 90), (1, 62), shake=.05) * env(.5, (0, 0), (.05, .6), (.5, 0)), .8)), .16)
    desk.put('Deep', room(sum(tone(1.8, (0, f), (.5, f * 1.12), (1, f * .8), shake=.02) for f in (52, 78)) * env(1.8, (0, 0), (.6, 1), (1.8, 0)), 1.6, .5), .16)
    desk.put('Breach', room(lay((0, moving(1.2, [(0, 200), (.2, 700), (1, 300)], [(0, 2000), (.2, 8000), (1, 2600)]) * env(1.2, (0, 0), (.10, 1), (.5, .5), (1.2, 0)), 1), (0, thump(.8, 50, .16, 3), 1)), 1.2, .35), .19); desk.put('Splash', room(lay((0, thump(1.4, 36, .30, 3.2), 1.5), (0, hiss(.4, 200, 9000) * fall(.4, .10), 1.2), (.06, moving(2.2, [(0, 300), (1, 700)], [(0, 9000), (1, 2200)]) * fall(2.2, .55), 1)), 1.4, .35), .25)
    v = lambda d, *hz: lay((0, tone(d, *hz, shake=.012) * env(d, (0, 0), (.12, 1), (d * .8, .8), (d, 0)), 1), (0, tone(d, *[(a, b * 2.005) for a, b in hz], shake=.012) * env(d, (0, 0), (.2, .45), (d, 0)), 1), (0, tone(d, *[(a, b * 3.01) for a, b in hz], shake=.02) * env(d, (0, 0), (.3, .2), (d, 0)), 1)); desk.put('Song', room(lay((0, v(.9, (0, 185), (.4, 330), (1, 247)), 1), (.75, v(1.1, (0, 247), (.5, 494), (.8, 440), (1, 392)), .9)), 2.4, .6), .17)
    desk.put('Rush', moving(1.4, [(0, 120), (.7, 600), (1, 300)], [(0, 900), (.7, 5000), (1, 2600)]) * env(1.4, (0, 0), (1.0, 1), (1.4, 0)), .16); desk.put('Wall', room(lay((0, thump(1.8, 32, .38, 3.4), 1.6), (0, moving(1.6, [(0, 200), (1, 400)], [(0, 9000), (1, 2500)]) * fall(1.6, .40), 1.2), (.42, lay(*[(.045 * i, lay((0, bell(760 + 170 * i, .8, (1, 1.61, 2.7), half=.13), .6), (0, hiss(.10, 900, 9000) * fall(.10, .022), .8)), .55) for i in range(10)]), 1)), 1.7, .4), .25)
    desk.put('Marks', lay((0, bell(784, .7, (1, 2.01, 3.02), half=.16), 1), (.16, bell(988, .7, (1, 2.01, 3.02), half=.16), 1), (.44, tone(.30, (0, 196), (1, 165), shake=.03) * env(.30, (0, 0), (.02, .8), (.30, 0)), 1)), .12)
