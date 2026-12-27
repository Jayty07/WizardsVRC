"""The Commons, under the great tree: root and acorn, toadstool and leaf, and a squirrel on every other table (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop

ROOT = Wear(wood='#7a4c30', dark='#4a2d22', cloth='#4f8a45', cloth2='#e8a23c', trim='#f2dc9a', metal='#f0b848', motif='leaf', motif_size=.15, motif_color='#8fc05a', motif_turn=1, glow='#d8ff90', accent='#c8503c', leaf='#6ab04a', stone='#b8a8b8')


CAP = ((0, 1.0), (.38, .92), (.70, .68), (.92, .34), (1.0, .06))


def _cap_at(t):
    return float(np.interp(t, [a for a, _ in CAP], [b for _, b in CAP]))


def cap(s, r, h, mat='cap', y=0.0, at=(0, 0, 0), dots=True, bone=None, tilt=(0, 0, 0)):
    """A toadstool's cap."""
    with s.at(at, tilt, bone=bone):
        turned(s, [(.10 * r, y - h * .02), (.62 * r, y + h * .03), (.94 * r, y - h * .06), (1.0 * r, y + h * .06), (.92 * r, y + h * .34), (.70 * r, y + h * .68), (.38 * r, y + h * .92), (0, y + h)], mat, n=18, crease=70)
        if dots:
            for k in range(8):
                a = k * 2.39996; t = .26 + .60 * ((k * .618 + .2) % 1); q = r * t; yy = y + h * _cap_at(t) - .004; d = np.array([math.cos(a) * q, 0, math.sin(a) * q]); n_ = np.array([d[0] * h / r, .7 * r, d[2] * h / r]); ball(s, (d[0], yy, d[2]), (r * .11, r * .045, r * .11), 'white', n=8, k=4, rot=(math.degrees(math.atan2(n_[2], n_[1])), 0, -math.degrees(math.atan2(n_[0], n_[1]))))


@prop('Hall', n=3, sit=[(0, 0, 0, .47)], solid=.8)
def ToadStool(s, i):
    """A toadstool to sit on, with a face half under its cap. It hops now and then; it looks round when you're near."""
    ROOT.on(s); s.paint('cap', 'glaze', C(('#d8452e', '#e8983a', '#8a5ac0')[i])); s.paint('gill', 'cloth', C('#f0d8b0'), stripes=C('#c89a70'), stripe_n=26); fur(s, 'flesh', '#f2e2c6'); j = s.joint('Hop'); hop(s, j, 8 + i, .045, 4); r = .235
    with s.at((0, 0, 0), bone=j):
        turned(s, [(.12, 0), (.165, .02), (.172, .10), (.150, .24), (.135, .34), (.150, .37)], 'flesh', n=16, crease=80); turned(s, [(.13, .335), (r * .80, .330), (r * .97, .345)], 'gill', n=18, cap0=False, cap1=False)
        c = s.joint('Cap', (0, .34, 0), 'Hop'); s.press(c, .55, .22)
        cap(s, r * 1.10, .155, 'cap', .335, bone=c); eyes(s, (0, .215, .145), .115, .026, '#4a3020', 'flesh', look='Eye', parent='Hop', every=4 + i, name='Lid'); s.tube([(-.030, .148, .152), (0, .137, .158), (.030, .148, .152)], .006, 'nose', n=4)
        for q in (-1, 1):
            ball(s, (q * .085, .022, .115), (.050, .028, .068), 'flesh', n=10, k=5)
    s.fx('dust', (0, .46, 0), 'Hop', colour='#ffe8a0', spread=.24, rise=.12, n=4, size=.03)


@prop('Hall', n=2, solid=.8)
def StumpTable(s, i):
    """A low table that's still a tree stump: moss on one side, mushrooms on the other, a candle grown into it."""
    ROOT.on(s); r = (.50, .62)[i]; h = .42; n = 22; w = [1 + .06 * math.sin(3 * TAU * k / n + i) + .04 * math.sin(5 * TAU * k / n + 2) for k in range(n)]; O = lambda q, y: [(math.cos(TAU * k / n) * r * q * w[k], y, math.sin(TAU * k / n) * r * q * w[k]) for k in range(n)]; s.paint('face', 'oak', C('#d0a068')); s.rings([O(.96, 0), O(.84, .10), O(.80, .24), O(.90, .37), O(.93, h - .015), O(.88, h)], ['darkt'] * 4 + ['palet'], cap0=False, cap1='face', crease=60)

    def fn(x, z, T):
        q = np.hypot(x - .04, z + .05) + .02 * P_.noise(T.P, 4., 2); k = np.abs((q * 24) % 1 - .5); a = np.arctan2(z, x); return np.tile(C('#d0a068'), (len(x), 1)), np.where(k < .13, -.32, .04) - np.where((np.abs(a - 1.9) < .010 / np.maximum(q, .04)) & (q > .12), .5, 0) + np.where(q > r * .74, -.12, 0)
    painted(s, 'face', fn)
    for k in range(6):
        a = k * TAU / 6 + .3 * (k % 2) + i; d = np.array([math.sin(a), 0, math.cos(a)]); s.tube(bend([d * r * .70 + [0, .15, 0], d * r * 1.02 + [0, .055, 0], d * r * (1.30 + .16 * (k % 3)) + [0, .006, 0]], 5), [(0, .075), (.55, .045), (1, .008)], 'darkt', n=7, crease=80)
    s.paint('moss', 'foliage', C('#7aa84a'), color2=C('#a8cc68'), freq=18.); ball(s, (-r * .62, .36, r * .52), (.17, .065, .13), 'moss', n=12, k=5); ball(s, (-r * .74, .16, r * .50), (.13, .12, .10), 'moss', n=10, k=5); s.paint('cap', 'glaze', C('#e07a3a')); j = s.joint('Shrooms', (r * .80, .12, .1)); s.move(j, 3.6, None, rz=[0, 5, 0, -5], tall=[1, 1.04, 1, .97])
    for x, y, z, q in ((r * .86, .13, .10, .062), (r * .90, .07, .22, .045), (r * .84, .08, -.02, .036)):
        s.tube([(x - .06, y - .055, z), (x - .01, y - .045, z), (x + .02, y + .02, z)], [q * .26, q * .30, q * .24], 'white', n=7, bone=j); cap(s, q, q * .72, 'cap', 0, (x + .02, y + .01, z), False, j)
    candle(s, (r * .18, h, -r * .30), .13, .022, 'copper', halo=.7); s.fx('fireflies', (0, .55, 0), spread=.55, rise=.28, n=4)


@prop('Hall', n=3, sit=[(0, 0, 0, .20)])
def LeafCushion(s, i):
    """A cushion that's a great fallen leaf, its edge curling and uncurling as it breathes."""
    ROOT.on(s); c = ('#d8742e', '#8ab83e', '#c83e48')[i]; s.paint('blad', 'leaf', C(c), color2=lt(c, .25), tip=.25, vein=-.32); O = (sized(loop([(0, -1), (.40, -.62), (.62, -.05), (.42, .55), (0, 1.05), (-.42, .55), (-.62, -.05), (-.40, -.62)], 3), .42, .40), sized(loop([(0, -1), (.30, -.80), (.72, -.74), (.62, -.30), (1.0, .02), (.55, .22), (.52, .66), (.20, .58), (0, 1.0), (-.20, .58), (-.52, .66), (-.55, .22), (-1.0, .02), (-.62, -.30), (-.72, -.74), (-.30, -.80)], 2), .40), sized(loop([(0, -1.05), (.34, -.55), (.95, -.70), (.66, -.10), (.98, .32), (.42, .30), (.24, .70), (0, 1.0), (-.24, .70), (-.42, .30), (-.98, .32), (-.66, -.10), (-.95, -.70), (-.34, -.55)], 2), .40))[i]; j = s.joint('Puff'); breathe(s, j, 4.6 + i * .5, .12); s.press(j, .75, .40)
    with s.at((0, .062, 0), (-90, 0, 0), bone=j):
        layers(s, O, [(.045, -.058), (.010, -.030), (0, 0), (.018, .036), (.055, .062)], 'blad', crown=.050, sink=0, crease=85); s.tube(bend([(0, -.40, .02), (0, -.10, .104), (0, .24, .085), (0, .38, .03)], 6), [(0, .013), (1, .005)], 'pipe', n=5, crease=80); s.tube(bend([(0, -.39, .0), (.03, -.52, .02), (.10, -.60, .05)], 4), [.014, .011, .010, .008, .008], 'stem', n=6)
    s.fx('leaves', (0, .1, 0), colour=c, n=2, spread=.42, rise=.9, size=.08)


@prop('Hall', solid=.6)
def AcornLamp(s):
    """A lamp post that's grown: an acorn as big as a pumpkin nods at its tip, lit from inside, and leans to whoever walks by."""
    ROOT.on(s); [s.tube(bend([(0, .20, 0), (math.sin(a) * .17, .08, math.cos(a) * .17), (math.sin(a) * .34, .010, math.cos(a) * .34)], 5), [(0, .055), (.6, .034), (1, .008)], 'darkt', n=7, crease=80) for a in (.2, 1.5, 2.8, 4.1, 5.3)]; cane(s, [(0, .05, 0), (.06, .60, 0), (-.05, 1.20, .02), (.02, 1.80, 0)], [(0, .062), (1, .036)], 'darkt', 12, 9); j = s.joint('Neck', (.02, 1.80, 0)); s.move(j, 5.4, None, rz=[0, 3, 0, -3], rx=[2, 0, -2, 0]); s.lean(j, 5.0, 13)
    with s.at((0, 0, 0), bone=j):
        cane(s, [(.02, 1.78, 0), (.06, 2.14, 0), (.22, 2.42, 0), (.44, 2.40, 0), (.50, 2.24, 0)], [(0, .036), (.6, .024), (1, .018)], 'darkt', 12, 8); [blade(s, a, b, .16, 'leaf', .3) for a, b in (((.06, 2.12, 0), (-.18, 2.26, .10)), ((.16, 2.36, 0), (.10, 2.62, -.12)), ((.32, 2.44, 0), (.46, 2.66, .12)))]
        with s.at((.50, 2.24, 0), (0, 0, 6)):
            s.paint('cup', 'shell', C('#8a5a34'), freq=26.); turned(s, [(.02, .03), (.11, .010), (.165, -.055), (.172, -.10), (.15, -.115)][::-1], 'cup', n=16); turned(s, [(.018, -.39), (.05, -.365), (.115, -.29), (.145, -.20), (.140, -.10)], 'pane', n=16, crease=80); ball(s, (0, -.405, 0), .018, 'gold', n=7, k=4); [s.tube([(math.sin(a) * .146, -.10, math.cos(a) * .146), (math.sin(a) * .150, -.20, math.cos(a) * .150), (math.sin(a) * .118, -.295, math.cos(a) * .118), (0, -.395, 0)], .0075, 'gold', n=4) for a in np.linspace(0, TAU, 7)[:-1]]; lit(s, (0, -.24, 0), 1.9, alpha=.42)
    s.fx('fireflies', (.5, 2.0, 0), 'Neck', spread=.45, rise=.35, n=4)


@prop('Hall', n=2)
def Squirrel(s, i):
    """A squirrel on somebody's table, at an acorn. Its tail flicks; it stops and stares when you come up."""
    ROOT.on(s); fur(s, 'red', ('#b8562a', '#8a7a78')[i], freq=60.); fur(s, 'belly', '#f0dcc0', freq=60.); b = s.joint('Body', (0, .0, 0)); breathe(s, b, 1.6, .035); T = s.joint('Tail', (0, .035, -.055), 'Body'); s.move(T, 3.2, .9, rx=[0, -22, 10, -14, 0]); H = s.joint('Head', (0, .155, .020), 'Body'); s.look(H, 3.0, 60, 25); s.move(H, .55, None, rx=[0, 5, 0, 3])
    with s.at((0, 0, 0), bone=b):
        s.loft([((0, .0, -.005), .060, .066), ((0, .05, 0), .066, .066), ((0, .11, .012), .050, .050), ((0, .155, .020), .036, .036)], 'red', n=12, crease=80); ball(s, (0, .075, .036), (.040, .056, .032), 'belly', n=10, k=6); [ball(s, (q * .042, .014, .050), (.020, .014, .040), 'red', n=8, k=4) for q in (-1, 1)]; [s.tube([(q * .044, .118, .022), (q * .050, .092, .058), (q * .014, .098, .080)], [.015, .012, .010], 'red', n=6, crease=80) for q in (-1, 1)]; s.paint('cup', 'shell', C('#7a4e2c'), freq=60.); ball(s, (0, .100, .092), (.018, .020, .018), 'cloth2', n=8, k=5); ball(s, (0, .112, .092), (.021, .012, .021), 'cup', n=8, k=4)
    with s.at((0, 0, 0), bone=T):
        s.tube(bend([(0, .025, -.055), (0, .085, -.130), (0, .200, -.125), (0, .275, -.070), (0, .262, -.020)], 9), [(0, .016), (.25, .042), (.6, .052), (.9, .036), (1, .012)], 'red', n=10, crease=80)
    with s.at((0, .180, .036), bone=H):
        ball(s, (0, 0, 0), (.046, .042, .050), 'red', n=12, k=7); ball(s, (0, -.012, .036), (.024, .019, .024), 'belly', n=8, k=5); ball(s, (0, -.002, .060), .008, 'nose', n=6, k=4); [ball(s, (q * .032, .012, .026), .011, 'ink', n=7, k=5) for q in (-1, 1)]; [ball(s, (q * .035, .015, .034), .0035, 'white', n=5, k=3) for q in (-1, 1)]; [s.tube([(q * .024, .032, -.006), (q * .034, .062, -.012), (q * .036, .078, -.014)], [.014, .010, .002], 'red', n=5, crease=80) for q in (-1, 1)]
    s.fx('crumbs', (0, .10, .09), n=4, spread=.10, rise=.06); s.fx('bang', (0, .27, .03), near=1.8, size=.09)


@prop('Hall', sit=[(-.55, .02, 0, .52), (.55, .02, 0, .52)], solid=.95)
def HollowLog(s):
    """A seat in a hollow log: moss for a cushion, ferns at one end, and eyes that look out of the other."""
    ROOT.on(s); n = 14; L = 1.05; s.paint('barkx', 'oak', C('#5e3c2a'), grain='x', fine=30.); R = lambda x, q, w=1.0: [(x, .30 + math.sin(TAU * k / n) * q * (1 + .06 * math.sin(3 * TAU * k / n + x)), math.cos(TAU * k / n) * q * w * (1 + .05 * math.sin(2 * TAU * k / n + 2 * x))) for k in range(n)]; s.rings([R(-L, .22), R(-L, .285), R(-L * .5, .30), R(0, .29), R(L * .5, .305), R(L, .295), R(L, .225)], ['palet', 'barkx', 'barkx', 'barkx', 'barkx', 'palet'], cap0=False, cap1=False, crease=60); s.rings([R(L, .225), R(L * .72, .20)], 'darkt', cap0=False, cap1='night', orient=False, crease=60); s.rings([R(-L * .72, .20), R(-L, .22)], 'darkt', cap0='night', cap1=False, orient=False, crease=60)
    s.paint('moss', 'foliage', C('#7ab04a'), color2=C('#b0d470'), freq=16.); j = s.joint('Moss', (0, .52, 0)); s.press(j, .9, .30); breathe(s, j, 6., .05)
    with s.at((0, 0, 0), bone=j):
        [ball(s, (x, .565, .0), (.40, .065, .25), 'moss', n=16, k=6) for x in (-.42, .42)]
    for x, z in ((-.62, .20), (.66, -.20), (-.60, -.20), (.60, .22)):
        s.tube([(x, .20, z * .75), (x * 1.04, .10, z * 1.1), (x * 1.06, .0, z * 1.35)], [.075, .062, .048], 'darkt', n=8, crease=80)
    tuft(s, (-L + .08, .54, -.10), 11, .46, .12, 'leaf', 1.0, .34, 3, 'Fern'); s.paint('cap', 'glaze', C('#d8452e')); cap(s, .075, .055, 'cap', 0, (.80, .62, -.06)); s.tube([(.80, .54, -.06), (.80, .62, -.06)], .022, 'white', n=7)
    fur(s, 'dusk', '#5a4a5c'); h = s.joint('Mouse', (L * .80, .10, 0)); breathe(s, h, 2.4, .04)
    with s.at((L * .80, .10, 0), (0, 90, 0), bone=h):
        ball(s, (0, .085, 0), (.125, .115, .11), 'dusk', n=14, k=8); [ball(s, (q * .095, .205, -.02), (.052, .058, .018), 'dusk', n=10, k=5, rot=(0, 0, -q * 24)) for q in (-1, 1)]; [ball(s, (q * .095, .203, -.006), (.034, .038, .012), 'eyew', n=8, k=4, rot=(0, 0, -q * 24)) for q in (-1, 1)]; ball(s, (0, .060, .100), (.030, .024, .034), 'dusk', n=8, k=5); ball(s, (0, .066, .130), .010, 'accent', n=6, k=4); eyes(s, (0, .105, .088), .105, .026, '#ffc040', 'dusk', look='Peep', parent='Mouse', every=3.1, name='Wink')


@prop('Hall')
def FernPlanter(s):
    """Roots gripping a boulder, and a fern that shies away from you."""
    ROOT.on(s); s.paint('moss', 'foliage', C('#7ab04a'), color2=C('#b0d470'), freq=16.); boulder(s, (0, .17, 0), (.36, .27, .32), 'rock', 3); [s.tube(bend([(math.sin(a) * .10, .46, math.cos(a) * .10), (math.sin(a) * .38, .30, math.cos(a) * .34), (math.sin(a) * .42, .10, math.cos(a) * .38), (math.sin(a) * .56, .008, math.cos(a) * .52)], 7), [(0, .050), (.5, .040), (1, .010)], 'darkt', n=7, crease=80) for a in (.4, 1.7, 2.9, 4.2, 5.4)]; ball(s, (0, .44, 0), (.19, .07, .18), 'moss', n=12, k=5); j = s.joint('All', (0, .46, 0)); s.lean(j, 2.4, -22); fronds(s, (0, .46, 0), 15, .80, .17, 'leaf', 'Frond', 'All', .60, 5); s.fx('dust', (0, .8, 0), colour='#d8ff90', spread=.5, rise=.3, n=4)


@prop('Hall', solid=.85)
def BoltedKeg(s):
    """A keg on a cradle of roots; its tap drips, its bung pops, a mug waits under it."""
    ROOT.on(s); s.paint('stave', 'oak', C('#9a6236'), grain='z', planks=9); n = 16; R = lambda z, q: [(math.cos(TAU * k / n) * q, .52 + math.sin(TAU * k / n) * q, z) for k in range(n)]; s.rings([R(-.34, .24), R(-.34, .27), R(-.17, .315), R(0, .33), R(.17, .315), R(.34, .27), R(.34, .24), R(.30, .24)], ['stave'] * 7, cap0='plank', cap1='plank', crease=50)
    for z, q in ((-.27, .292), (-.11, .325), (.11, .325), (.27, .292)):
        s.rings([R(z - .020, q - .012), R(z - .018, q + .011), R(z + .018, q + .011), R(z + .020, q - .012)], 'iron', cap0=False, cap1=False, crease=40)
    [s.tube(bend([(q * .17, .30, z), (q * .27, .17, z), (q * .36, .0, z * 1.1)], 5), [.058, .054, .048, .042, .036, .034], 'darkt', n=7, crease=80) for q in (-1, 1) for z in (-.20, .20)]; [s.tube([(-.27, .17, z), (0, .155, z), (.27, .17, z)], .036, 'darkt', n=7, crease=80) for z in (-.20, .20)]; s.tube([(0, .36, .28), (0, .36, .44)], .022, 'brass', n=8); s.tube([(0, .36, .41), (0, .30, .43)], [.020, .015], 'brass', n=8); j = s.joint('Tap', (0, .39, .40)); s.move(j, 6., 1., ry=[0, 50, 40, 0]); s.tube([(-.055, .415, .40), (.055, .415, .40)], .010, 'brass', n=6, bone=j); s.tube([(0, .36, .40), (0, .415, .40)], .009, 'brass', n=6, bone=j); b = s.joint('Bung', (0, .84, 0)); s.move(b, 6., .9, rz=[0, 14, -12, 9, 0], y=[0, .012, .004, .010, 0]); turned(s, [(.026, .800), (.030, .835), (.040, .872), (.030, .885)], 'palet', n=9, bone=b); s.fx('drips', (0, .29, .435), colour='#ffc860', n=1, size=.035, rise=.20, life=1.6, spread=.0); s.fx('bubbles', (0, .86, 0), n=3, size=.05, spread=.03, rise=.35, colour='#ffe8a0'); turned(s, [(.050, 0), (.055, .01), (.052, .10), (.046, .10), (.044, .03), (0, .03)], 'copper', (0, 0, .43), n=10); s.stamp('leaf', (0, .56, .35), .24, '#5a3420', deep=.06, relief=.4)
