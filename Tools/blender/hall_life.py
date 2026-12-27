"""The Life room: a greenhouse that got ideas (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop

GROW = Wear(wood='#9a6a3a', dark='#5a4028', cloth='#e86a9a', cloth2='#ffd45a', trim='#fff0c0', metal='#e8b84a', glow='#fff0a0', leaf='#5ab83a', accent='#3a9ad0', paint='#f4ecd8', stone='#d0c8b0')


@prop('Hall', n=2, sit=[(0, .10, 0, .46)], solid=.9)
def PetalChair(s, i):
    """A flower to sit in: it opens a little when you come, and closes round you."""
    GROW.on(s); c = ('#ff7ab0', '#8a7af0')[i]; s.paint('bl', 'leaf', C(c), color2=lt(c, .55), veins=False); s.paint('heartc', 'velvet', C('#ffcf4a'), motif='dots', motif_size=.05, motif_color='#e89a2a'); s.lathe([(.12, 0), (.16, .04), (.12, .12), (.20, .22), (.34, .30), (.40, .34), (.30, .36), (0, .34)], 'stem', n=18, crease=70); [blade(s, (math.sin(a) * .10, .05, math.cos(a) * .10), (math.sin(a) * .62, .06 + .05 * (k % 2), math.cos(a) * .62), .30, 'leaf', .16, n=4) for k, a in enumerate(np.linspace(0, TAU, 6)[:-1] + .4)]; cushion(s, (0, .41, .06), (.60, .16, .60), 'heartc', power=2.0, n=18)
    for k, (a, L, w, up) in enumerate(((180, .92, .62, 62), (128, .74, .56, 48), (232, .74, .56, 48), (78, .60, .50, 34), (282, .60, .50, 34), (30, .42, .44, 2), (330, .42, .44, 2))):
        r = math.radians(a); d = np.array([math.sin(r), 0, math.cos(r)]); b = d * .26 + [0, .33, 0]; u = math.radians(up); j = s.joint('Petal%d' % k, b, None, (0, a, 0)); s.move(j, 5.4, None, k * .3, rx=[0, 1.6, 0, -1.4]); s.move(j, 4.0, None, near=1.9, rx=[7, 8, 7, 8]); tip = b + d * L * math.cos(u) + [0, L * math.sin(u), 0]; blade(s, b - d * .03, tip, w, 'bl', -.10, j, n=6, fold=.45)
    s.fx('petals', (0, 1.2, -.1), n=4, spread=.5, colour=c); s.fx('bees', (0, 1.0, .1), n=2, spread=.5)


@prop('Hall', sit=[(-.52, .02, 0, .47), (0, .02, 0, .47), (.52, .02, 0, .47)], solid=.9)
def PeaBench(s):
    """A pea pod with room for three."""
    GROW.on(s); s.paint('pea', 'velvet', C('#8ade4a')); s.paint('pod', 'leaf', C('#4aa83a'), color2=C('#7ad05a'), veins=False); L = 1.02
    A = np.linspace(0, math.pi, 9); U = np.linspace(-1, 1, 13); g = lambda u: max(.03, (1 - abs(u) ** 2.6)); R = [[(u * L, .12 + .20 * abs(u) ** 2.2 + .30 * (1 - math.sin(a)) * g(u), -math.cos(a) * .34 * g(u)) for a in A] for u in U]; s.rings(R, 'pod', closed=False, cap0=False, cap1=False, orient=False, crease=80); s.rings([[(x, y + .014, z * .95) for x, y, z in r][::-1] for r in R], 'pod', closed=False, cap0=False, cap1=False, orient=False, crease=80); [s.tube([r[k] for r in R], .024, 'stem', n=5, crease=80) for k in (0, 8)]
    for q in (-1, 1):
        t = s.joint('Curl%d' % (q > 0), (q * L, .33, 0)); s.move(t, 4.2, None, q, rz=[0, 8, 0, -6]); s.tube(bend([(q * L * .97, .32, 0), (q * (L + .16), .40, 0), (q * (L + .22), .56, .02), (q * (L + .10), .62, .02), (q * (L + .07), .54, .02)], 10), [(0, .034), (1, .008)], 'stem', n=6, bone=t); [s.tube([(q * .42, .13, z * .10), (q * .50, .08, z * .22), (q * .56, 0, z * .30)], [.036, .030, .024], 'stem', n=6) for z in (-1, 1)]
    for k, x in enumerate((-.52, 0, .52)):
        j = s.joint('Pea%d' % k, (x, .18, 0)); s.move(j, 5.2, 1.0, k * .35, tall=[1, .94, 1.06, .98, 1]); s.press(j, .55, .22); ball(s, (x, .30, 0), (.235, .175, .225), 'pea', n=16, k=9, bone=j)
    [ball(s, (q * .80, .32, 0), (.105, .09, .10), 'pea', n=11, k=7) for q in (-1, 1)]; [blade(s, (q * .96, .33, .0), (q * 1.10, .42, .20 * z), .13, 'leaf', .2) for q in (-1, 1) for z in (-1, 1)]; s.fx('glints', (0, .5, 0), n=3, spread=.7, rise=.3, colour='#c8ff90')


@prop('Hall', sit=[(0, -.02, 0, .27)])
def LadybirdCushion(s):
    """A ladybird the size of a cushion, that is a cushion; its wing-cases lift when it's pleased."""
    GROW.on(s); s.paint('back0', 'velvet', C('#e02a3a'), motif='dots', motif_size=.19, motif_color='#2a1a2a', motif_w=.30); s.paint('blk', 'velvet', C('#2a1a2a')); b = s.joint('Puff', (0, 0, 0)); breathe(s, b, 4.6, .05); s.press(b, .7, .34)
    with s.at((0, 0, 0), bone=b):
        s.rings([s.ring((0, y, 0), .33 * q, .35 * q, 20) for y, q in ((.0, .82), (.05, 1.0), (.10, .98), (.13, .90))], 'blk', crease=80)
        for q in (-1, 1):
            w = s.joint('Case%d' % (q > 0), (q * .02, .20, .22), 'Puff'); s.move(w, 5.6, 1.1, ry=[0, q * -10, q * -3, q * -9, 0], rz=[0, q * 8, q * 2, q * 7, 0]); A = np.linspace(0, math.pi, 9); s.rings([[(q * math.sin(a) * .335 * math.cos(e), .10 + .145 * math.sin(e), -.02 + math.cos(a) * .355 * math.cos(e)) for a in A] for e in np.linspace(0, math.pi / 2, 6)], 'back0', closed=False, cap0=False, cap1=False, orient=False, crease=80, bone=w); s.rings([[(q * math.sin(a) * .325 * math.cos(e), .095 + .135 * math.sin(e), -.02 + math.cos(a) * .345 * math.cos(e)) for a in A] for e in np.linspace(0, math.pi / 2, 6)], 'blk', closed=False, cap0=False, cap1=False, orient=False, crease=80, bone=w)
    for q in (-1, 1):
        [s.tube([(q * .24, .05, z), (q * .36, .07, z * 1.25), (q * .41, .008, z * 1.4)], [.026, .018, .012], 'blk', n=5) for z in (-.18, 0, .17)]
    h = s.joint('Head', (0, .09, .32)); s.look(h, 3.5, 34, 12); s.move(h, 5.0, None, rz=[0, 5, 0, -5]); ball(s, (0, .10, .37), (.13, .10, .11), 'blk', n=13, k=8, bone=h); eyes(s, (0, .13, .455), .11, .036, '#3a9a5a', 'blk', parent='Head', every=3.9); [(s.tube(bend([(q * .05, .17, .39), (q * .08, .27, .43), (q * .14, .30, .48)], 4), .009, 'blk', n=5, bone=h), ball(s, (q * .145, .305, .485), .020, 'cloth2', n=7, k=5, bone=h)) for q in (-1, 1)]; s.fx('hearts', (0, .30, .35), 'Head', n=2, near=1.7, size=.07)


@prop('Hall', n=2, sit=[(0, 0, 0, .45)], solid=.85)
def PumpkinStool(s, i):
    """A pumpkin with a cushion for a lid; its tendrils feel about for something to hold."""
    GROW.on(s); c = ('#f08a2a', '#e8e0c8')[i]; s.paint('pk', 'velvet', C(c)); n = 24; s.rings([[(math.sin(TAU * k / n) * q * (.92 + .08 * abs(math.cos(TAU * k / n * 4))), y, math.cos(TAU * k / n) * q * (.92 + .08 * abs(math.cos(TAU * k / n * 4)))) for k in range(n)] for y, q in ((0, .16), (.03, .25), (.12, .32), (.22, .335), (.31, .30), (.37, .22), (.385, .14))], 'pk', crease=60); cushion(s, (0, .415, 0), (.44, .11, .44), 'cloth2', power=2.0, pipe='pipe', button='gold')
    for k, a in enumerate((.6, 2.5, 4.4)):
        d = np.array([math.sin(a), 0, math.cos(a)]); j = s.joint('Vine%d' % k, d * .28 + [0, .30, 0]); s.move(j, 4.4 + .5 * k, None, k, rz=[0, 7, 0, -7], rx=[4, 0, -4, 0]); s.tube(bend([d * .24 + [0, .33, 0], d * .40 + [0, .36, 0], d * .47 + [0, .24, 0], d * .40 + [0, .17, 0], d * .37 + [0, .23, 0]], 9), [(0, .017), (1, .006)], 'stem', n=5, bone=j); blade(s, d * .40 + [0, .355, 0], d * .58 + [0, .44, 0], .19, 'leaf', .25, j)
    s.fx('fireflies', (0, .5, 0), n=3, spread=.4, rise=.2)


@prop('Hall', solid=.7)
def SnailLamp(s):
    """A snail who is getting on with it: his shell is the light, and his eyes come round to you."""
    GROW.on(s); fur(s, 'slug', '#c8d080', freq=9.); s.paint('shellg', 'glow', C('#ffb050'), hot=C('#ffe8a8'), cool=C('#e8603a'), glow=.72); b = s.joint('Body', (0, 0, 0)); s.move(b, 3.6, None, z=[0, .035, .05, .02]); s.tube([(0, .030, -.48), (0, .055, -.32), (0, .070, -.05), (0, .075, .20), (0, .13, .36), (0, .26, .42), (0, .34, .43)], [.016, .060, .078, .078, .078, .064, .050], 'slug', n=12, flat=(1.0, 1.0), crease=80, bone=b); [ball(s, (0, .040, z), (w, .042, .12), 'slug', n=12, k=6, bone=b) for z, w in ((-.24, .12), (-.05, .155), (.14, .145), (.28, .11))]
    with s.at((0, .42, -.08), (0, 90, 0), bone=b):
        for k in range(26):
            t = k / 25; a = TAU * 2.1 * t - 1.0; q = .25 * (1 - t) ** .85; r = .150 * (1 - t) ** .75 + .028; ball(s, (math.cos(a) * q, math.sin(a) * q + .0, .0), (r * .92, r, r * 1.05), 'shellg', n=10, k=6)
        ball(s, (0, -.20, 0), (.20, .16, .13), 'shellg', n=11, k=7)
    h = s.joint('Head', (0, .30, .42), 'Body'); s.look(h, 5.0, 45, 10); s.move(h, 5.2, None, rx=[0, 6, 0, -4]); ball(s, (0, .37, .44), (.072, .070, .078), 'slug', n=12, k=7, bone=h); s.tube(bend([(-.030, .345, .508), (0, .330, .516), (.030, .345, .508)], 3), .007, 'nose', n=5, bone=h)
    for k, q in enumerate((-1, 1)):
        e = s.joint('Stalk%d' % k, (q * .03, .42, .45), 'Head'); s.move(e, 3.7 + k * .9, None, k, rz=[0, q * -9, q * 6, q * -4], rx=[0, 7, 0, -6]); s.tube([(q * .03, .41, .45), (q * .055, .52, .47), (q * .075, .60, .49)], [.017, .012, .012], 'slug', n=6, bone=e); ball(s, (q * .078, .625, .495), .032, 'eyew', n=9, k=6, bone=e); ball(s, (q * .080, .628, .520), .016, 'ink', n=7, k=5, bone=e)
    s.fx('halo', (0, .46, -.08), 'Body', size=1.9, alpha=.44, colour='#ffb868'); s.fx('sparkle', (0, .02, -.45), n=4, spread=.10, rise=.02, size=.06, colour='#d8f0ff')


@prop('Hall', solid=.85)
def SproutShelf(s):
    """Three shelves held up by a beanstalk, and the seedlings on them, dancing."""
    GROW.on(s); w = 1.02
    for q in (-1, 1):
        s.tube([(q * w * .44 + .05 * math.sin(t * 9 + q), t * 1.72, .05 * math.cos(t * 9 + q)) for t in np.linspace(0, 1, 19)], [(0, .050), (.6, .036), (1, .012)], 'stem', n=8, crease=80); [blade(s, (q * w * .44 + .05 * math.sin(t * 9 + q), t * 1.72, .05 * math.cos(t * 9 + q)), (q * (w * .44 + .20), t * 1.72 + .10, .12 * (-1) ** k), .15, 'leaf', .22) for k, t in enumerate((.20, .42, .66, .86))]; [s.tube([(q * w * .44, .06, 0), (q * w * .44 + x, .02, z), (q * w * .44 + x * 1.7, 0, z * 1.7)], [.030, .020, .006], 'stem', n=5) for x, z in ((.10, .10), (-.12, .05), (.02, -.14))]
    n = 0
    for k, y in enumerate((.42, .88, 1.34)):
        block(s, (0, y, 0), (w + .06 - .02 * k, .035, .30), 'woodx', .010)
        for m in range(3):
            x = (m - 1) * .29; kd = ('belly', 'cup', 'tub')[(k + m) % 3]; c = ('clay', 'pot', 'paint')[(k * 2 + m) % 3]; top = pot(s, kd, .078, .11, c, (x, y + .010, .0), 12); j = s.joint('Sprout%d' % n, (x, top, 0)); s.move(j, 2.6, None, n * .4, rz=[0, 11, 0, -11], tall=[1, .93, 1, .95]); s.lean(j, 2.4, 14)
            with s.at((x, top - .008, 0), bone=j):
                s.tube([(0, 0, 0), (0, .10, 0), (0, .145, 0)], [.010, .008, .008], 'stem', n=5)
                if n % 3 == 0:
                    [blade(s, (0, .14, 0), (q * .12, .20, 0), .09, 'leaf', .25) for q in (-1, 1)]; ball(s, (0, .150, 0), .017, 'stem', n=6, k=4)
                elif n % 3 == 1:
                    flower(s, (0, .145, 0), .085, 6, 'petal', 'glow', (0, .6, 1))
                else:
                    ball(s, (0, .165, 0), (.045, .050, .045), 'cloth', n=10, k=6); [blade(s, (0, .19, 0), (math.sin(a) * .05, .245, math.cos(a) * .05), .035, 'leaf', .1, n=2) for a in (0, 2.1, 4.2)]; [ball(s, (q * .017, .168, .040), .008, 'ink', n=5, k=4) for q in (-1, 1)]
            n += 1
    s.fx('notes', (0, 1.6, 0), n=2, near=3.0, colour='#b8ff80'); s.fx('sparkle', (0, 1.0, .1), n=3, spread=.45, rise=.5, colour='#e0ffb0')


@prop('Hall', solid=.8)
def Flytrap(s):
    """A flytrap with three heads, one of which has noticed you."""
    GROW.on(s); s.paint('trap', 'leaf', C('#4aa84a'), color2=C('#8ad05a'), veins=False); s.paint('gum', 'velvet', C('#e0405a')); y = pot(s, 'urn', .24, .42, 'pot', handles='gold'); tuft(s, (0, y - .01, 0), 7, .34, .14, 'leaf', 1.2, .25, 2, 'Low')
    for k, (a, h, r, q) in enumerate(((.3, 1.20, .16, .17), (2.4, .92, .30, .13), (4.3, .78, .30, .12))):
        d = np.array([math.sin(a), 0, math.cos(a)]); o = np.array([0, y - .01, 0]) + d * .03; n1 = s.joint('Neck%d' % k, o); s.move(n1, 4.4 + k * .8, None, k, rx=[0, 6, 0, -5], rz=[4, 0, -4, 0]); s.lean(n1, 3.0, 9); top = d * r + [0, h, 0]; s.tube(bend([o, d * r * .9 + [0, y + (h - y) * .4, 0], d * r * .3 + [0, y + (h - y) * .8, 0], top], 8), [(0, .028), (1, .018)], 'stem', n=7, crease=80, bone=n1)
        with s.at(top, (0, math.degrees(a), 0)):
            for u, sg in enumerate((1, -1)):
                m = s.joint('Jaw%d_%d' % (k, u), (0, 0, 0), 'Neck%d' % k); s.move(m, 5.0 + k, .7, k, rx=[-20 * sg, -34 * sg, 2 * sg, 0, -20 * sg]); s.move(m, 1.3 + .2 * k, .5, k * .3, near=2.6, rx=[-32 * sg, -40 * sg, 0, -32 * sg])
                with s.at((0, 0, 0), bone=m):
                    s.rings([[(math.sin(b) * q * 1.02 * math.cos(e), sg * (q * .52 * math.sin(e) + .002), q * .92 + math.cos(b) * q * 1.05 * math.cos(e) - q * .10) for b in np.linspace(0, TAU, 15)[:-1]] for e in np.linspace(0, math.pi / 2, 5)], 'trap', cap0=False, cap1=False, orient=False, crease=80); s.rings([[(math.sin(b) * q * .97 * math.cos(e), sg * (q * .34 * math.sin(e) + .004), q * .92 + math.cos(b) * q * 1.0 * math.cos(e) - q * .10) for b in np.linspace(0, TAU, 15)[:-1]][::-1] for e in np.linspace(0, math.pi / 2, 4)], 'gum', cap0=False, cap1=False, orient=False, crease=80); [s.tube([(math.sin(b) * q * .99, sg * .004, q * .82 + math.cos(b) * q * 1.02), (math.sin(b) * q * 1.12, -sg * q * .26, q * .82 + math.cos(b) * q * 1.17)], [q * .065, q * .012], 'wax', n=4) for b in np.linspace(-1.5, 1.5, 7) + (.12 if u else -.12)]; ball(s, (0, sg * q * .02, 0), q * .22, 'stem', n=8, k=5)
    s.fx('drips', (.05, 1.15, .32), n=1, spread=.03, rise=.5, colour='#c8ff90'); s.fx('bees', (0, 1.25, .1), n=1, spread=.5)


@prop('Hall', solid=.85)
def LilyTable(s):
    """A lily pad for a table, on its own stalks, with a frog under it who thinks it's his."""
    GROW.on(s); s.paint('pad', 'leaf', C('#4aa84a'), color2=C('#9ae06a')); fur(s, 'frog', '#6ac83a', freq=8.); n = 26; O = [(math.sin(a) * .62, math.cos(a) * .62) for a in np.linspace(.16, TAU - .16, n)] + [(0, .12)]; A = [(x, z) for x, z in O]; m = len(A)
    s.rings([[(x * q, y, z * q) for x, z in A] for y, q in ((.665, .90), (.69, 1.0), (.715, 1.03), (.725, 1.0), (.705, .93))], 'pad', crease=60); [cane(s, [(0, .02, 0), (math.sin(a) * .06, .30, math.cos(a) * .06), (math.sin(a) * .24, .67, math.cos(a) * .24)], [(0, .040), (1, .024)], 'stem', 7, 7) for a in np.linspace(0, TAU, 4)[:-1] + .4]; s.lathe([(.30, 0), (.28, .025), (.12, .05), (0, .055)], 'soil', n=16); tuft(s, (.16, .02, -.10), 6, .26, .07, 'leaf', .7, .2, 5, 'Reed'); flower(s, (-.22, .716, -.20), .17, 8, 'petal', 'glow', (0, 1, .1), cup=.55, layers_=2)
    f = s.joint('Frog', (.17, .02, .17)); breathe(s, f, 2.4, .08); s.move(f, 6., 1.1, ry=[0, 24, -20, 8, 0], tall=[1, 1, 1.1, .94, 1])
    with s.at((.17, .02, .17), (0, 40, 0), bone=f):
        ball(s, (0, .075, 0), (.10, .078, .115), 'frog', n=13, k=8); ball(s, (0, .125, .065), (.082, .052, .070), 'frog', n=12, k=7); [ball(s, (q * .046, .172, .070), .030, 'frog', n=9, k=6) for q in (-1, 1)]; [ball(s, (q * .050, .180, .090), .020, 'cloth2', n=8, k=5) for q in (-1, 1)]; [ball(s, (q * .052, .181, .107), .010, 'ink', n=6, k=4) for q in (-1, 1)]; s.tube(bend([(-.060, .118, .110), (0, .100, .135), (.060, .118, .110)], 5), .006, 'nose', n=4); [(ball(s, (q * .095, .045, -.03), (.046, .046, .075), 'frog', n=9, k=6), ball(s, (q * .080, .014, .092), (.040, .016, .046), 'frog', n=8, k=4), s.tube([(q * .055, .10, .055), (q * .090, .060, .085), (q * .082, .016, .088)], [.026, .020, .016], 'frog', n=6)) for q in (-1, 1)]
    s.fx('ring', (.17, .03, .17), n=1, size=.7, alpha=.4); s.fx('notes', (.2, .3, .3), n=1, near=2.6, colour='#a0ff70')


@prop('Hall', sit=[(-.58, 0, 0, .46), (0, .0, 0, .46), (.58, 0, 0, .46)], solid=.9)
def CaterpillarSofa(s):
    """A caterpillar for a sofa. It would like you to know that it will be a very big butterfly."""
    GROW.on(s); [s.paint('seg%d' % k, 'velvet', C(c), motif='dots', motif_size=.14, motif_color=lt(c, .5), motif_w=.24) for k, c in enumerate(('#7ac83a', '#ffcf4a', '#5ac0a0'))]; s.paint('boot', 'glaze', C('#e8584a')); X = (-.87, -.52, -.16, .20, .56)
    for k, x in enumerate(X):
        j = s.joint('Seg%d' % k, (x, .06, 0)); s.move(j, 3.2, None, -k * .4, tall=[1, 1.045, 1, .965]); s.press(j, .5, .18); ball(s, (x, .265, 0), (.245, .205, .29), 'seg%d' % (k % 3), n=16, k=9, bone=j)
        for q in (-1, 1):
            f = s.joint('Foot%d_%d' % (k, q > 0), (x, .10, q * .20)); s.move(f, 3.2, None, -k * .4 + (q > 0) * 1.6, rz=[0, 9, 0, -9]); s.tube([(x, .14, q * .19), (x, .05, q * .26)], [.042, .034], 'ink', n=7, bone=f); ball(s, (x + .02, .034, q * .275), (.066, .034, .046), 'boot', n=9, k=5, bone=f)
    fur(s, 'face', '#ffe0a0', freq=14.); h = s.joint('Head', (.80, .34, 0)); s.look(h, 4.5, 30, 12); s.move(h, 4.6, None, rz=[0, 5, 0, -5], ry=[0, 8, 0, -8])
    with s.at((.86, .47, .04), (0, 35, 0), bone=h):
        ball(s, (0, 0, 0), (.205, .20, .195), 'face', n=16, k=10); eyes(s, (0, .045, .165), .15, .044, '#3a8ad0', 'face', parent='Head', every=4.1); s.tube(bend([(-.07, -.055, .175), (0, -.090, .185), (.07, -.055, .175)], 5), .010, 'nose', n=5); [ball(s, (q * .115, -.03, .150), (.036, .024, .018), 'cloth', n=8, k=5) for q in (-1, 1)]; [(s.tube(bend([(q * .06, .17, 0), (q * .10, .33, .0), (q * .20, .38, .02)], 5), .012, 'ink', n=5), ball(s, (q * .215, .385, .02), .034, 'boot', n=9, k=6)) for q in (-1, 1)]
    s.fx('hearts', (.9, .8, .1), n=2, near=2.0); s.fx('leaves', (0, 1.0, 0), n=2, spread=.8, rise=.9)
