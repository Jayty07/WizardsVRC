"""The great tree and the nest in its crown: twigs, eggs, down, and whoever laid them (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop

TREE = Wear(wood='#8a5a34', dark='#4a3020', cloth='#2f8a8a', cloth2='#f2b04a', trim='#f8e8b8', metal='#e8b84a', motif='feather', motif_size=.17, motif_color='#8fe0d0', motif_turn=1, glow='#ffd880', leaf='#7ab84a', accent='#4a7ad0')
COATS = ('#3f9ad0', '#e8684a', '#f0b83a', '#7a5ac8', '#5aa85a')


def birds_(s):
    s.paint('beak', 'glaze', C('#ffae3a')); [(s.paint('coat%d' % k, 'fur', C(c), freq=20.), s.paint('quill%d' % k, 'leaf', dk(c, .78), color2=lt(c, .25), veins=False)) for k, c in enumerate(COATS)]


def twigs(s, P, n, seed=0, bone=None):
    """A nest's weave: sticks wound round a bowl (P: its profile, radius and height), none of them level."""
    r = np.random.default_rng(seed); ys = [p[1] for p in P]; rs = [p[0] for p in P]
    for k in range(n):
        y = ys[0] + (ys[-1] - ys[0]) * (k + .5) / n; R = float(np.interp(y, ys, rs)); s.ringtube((0, y, 0), R + .004, r.uniform(.016, .026), ('woodx', 'darkx', 'palex')[k % 3], n=20, k=4, rot=(90 + r.uniform(-5, 5), 0, r.uniform(-5, 5)), crease=70, bone=bone)
    for k in range(n * 2):
        a = r.uniform(0, TAU); y = r.uniform(ys[0] + .04, ys[-1]); R = float(np.interp(y, ys, rs)); d = np.array([math.sin(a), 0, math.cos(a)]); t = np.array([math.cos(a), 0, -math.sin(a)]) * r.choice((-1, 1)); s.tube([d * (R - .01) + [0, y, 0], d * (R + .05) + t * .15 + [0, y + r.uniform(-.02, .07), 0], d * (R + .09) + t * .27 + [0, y + r.uniform(-.02, .13), 0]], [.013, .010, .004], ('woodx', 'darkx')[k % 2], n=4, bone=bone)


@prop('Hall', n=2, sit=[(0, .06, 0, .46)], solid=.95)
def NestChair(s, i):
    """A nest as big as you are, with the eggs still in it, and their mother on the rim, who'd like a word."""
    TREE.on(s); birds_(s); s.paint('egg', 'glaze', C(('#a8dcd8', '#ffd8bc')[i]), motif='dots', motif_size=.05, motif_color=('#5a8a9a', '#c87a5a')[i], motif_w=.3); P = [(.34, .0), (.50, .06), (.62, .22), (.67, .40), (.66, .54)]; s.lathe(P + [(.60, .60), (.53, .55), (.48, .42), (.30, .32), (.0, .30)], 'wicker', n=24, crease=60); twigs(s, P, 9, i); cushion(s, (0, .40, .02), (.92, .17, .92), 'cloth', power=2.0, pipe='pipe', button='gold')
    for k, (x, z) in enumerate(((-.17, -.32), (.05, -.37), (.23, -.28))):
        e = s.joint('Egg%d' % k, (x, .40, z)); s.move(e, 5.5 + 1.3 * k, .8, rz=[0, 9, -8, 6, -4, 0]); ball(s, (x, .53, z), (.095, .13, .095), 'egg', n=13, k=8, bone=e)
    c = 1 - i; bird(s, (.56, .585, -.24), .135, 'coat%d' % c, quill='quill%d' % c, crest='quill%d' % c, face=-14); [blade(s, (math.sin(a) * .58, .56, math.cos(a) * .58), (math.sin(a + .3) * .74, .66, math.cos(a + .3) * .74), .10, 'leaf', .2) for a in (2.4, 2.6, 4.2, 5.5)]; s.fx('feathers', (0, .75, -.2), n=2, spread=.45, colour=COATS[c]); s.fx('notes', (.56, .95, -.2), n=2, near=3.0)


@prop('Hall', n=3, sit=[(0, 0, 0, .47)], solid=.85)
def EggStool(s, i):
    """An egg in an egg cup on a bird's feet. Somebody inside is trying to see out."""
    TREE.on(s); birds_(s); s.paint('shell', 'glaze', C(('#bfe6e0', '#ffe2c4', '#d8c8f4')[i]), motif=('dots', 'dots', 'stripes')[i], motif_size=(.06, .045, .11)[i], motif_color=('#5a9aa0', '#d08050', '#8a6ad0')[i], motif_w=(.32, .26, .42)[i]); turned(s, [(.045, .085), (.050, .12), (.035, .15), (.10, .18), (.18, .24), (.205, .30), (.195, .30), (.17, .25), (0, .21)], 'gold', n=18)
    for k in range(3):
        a = TAU * k / 3 + .5; d = np.array([math.sin(a), 0, math.cos(a)]); s.tube([(0, .105, 0), d * .10 + [0, .075, 0], d * .17 + [0, .018, 0]], [.030, .022, .016], 'beak', n=7); [s.tube([d * .16 + [0, .018, 0], d * .16 + np.array([math.sin(a + g), 0, math.cos(a + g)]) * .10 + [0, .010, 0]], [.016, .009], 'beak', n=5) for g in (-.55, 0, .55)]
    j = s.joint('Rock', (0, .23, 0)); s.move(j, 6.3 + i, 1.0, rz=[0, 5, -5, 4, -2, 0], rx=[0, -2, 3, -2, 0, 0]); n = 22; top = [(math.sin(TAU * k / n) * .182, .405 + (.028 if k % 2 else -.012), math.cos(TAU * k / n) * .182) for k in range(n)]
    with s.at((0, 0, 0), bone=j):
        s.rings([s.ring((0, y, 0), q, q, n) for y, q in ((.225, .06), (.245, .115), (.28, .165), (.33, .192), (.375, .192))] + [top], 'shell', cap1=False, crease=80); pillow(s, (0, .435, 0), (.36, .10, .36), 'cloth2', power=2.0, pipe='pipe', button='gold', n=18); s.paint('hole', 'plain', C('#2a1c20')); ball(s, (0, .33, .180), (.070, .036, .020), 'hole', n=10, k=5); eyes(s, (0, .332, .190), .062, .021, '#e8a030', 'coat2', every=3.8)
    s.fx('what', (0, .46, .24), near=2.2, size=.10)


@prop('Hall', solid=.5)
def BirdhouseLamp(s):
    """A post of birdhouses with their lights on; the cuckoo of the house comes out to see who's there."""
    TREE.on(s); birds_(s); cane(s, [(.02, 0, 0), (-.02, .6, .02), (.03, 1.2, -.01), (0, 1.80, 0)], [(0, .062), (.5, .046), (1, .040)], 'woody', 10, 9); [leg(s, (0, .16, 0), (math.sin(a) * .24, 0, math.cos(a) * .24), .032, style='root', mat='woodt') for a in (.4, 1.9, 3.3, 4.8)]
    for k, (h, a, w, c) in enumerate(((1.62, 0, .125, '#e8684a'), (1.18, 2.3, .105, '#3f9ad0'), (.86, -1.9, .095, '#f0b83a'))):
        d = (math.sin(a) * .13 * (k > 0), h, math.cos(a) * .13 * (k > 0)); s.paint('roof%d' % k, 'oak', C(c), grain='x', planks=4)
        with s.at(d, (0, math.degrees(a), 0)):
            board(s, [(-w, 0), (w, 0), (w, w * 1.6), (0, w * 2.5), (-w, w * 1.6)], w * 1.9, 'planky', (0, 0, 0), bevel=.008); [block(s, (q * w * .62, w * 2.12, 0), (w * 1.62, .022, w * 2.4), 'roof%d' % k, .005, (0, 0, -q * 42)) for q in (-1, 1)]; layers(s, oval(w * .46, w * .46, 14), [(0, 0), (0, .006)], 'glow', (0, w * 1.25, w * .95)); s.tube([(0, w * .55, w * .9), (0, w * .55, w * 1.7)], .008, 'gold', n=6); s.fx('halo', (0, w * 1.25, w * 1.3), size=.62, alpha=.36, colour='Glow')
            if k == 0:
                j = s.joint('Out', (0, w * .55, w * .6)); s.move(j, 7.0, 2.2, z=[0, .055, .05, .06, .052, 0]); s.move(j, 2.4, None, near=2.6, z=[.05, .062, .05, .058]); s.tube([(0, w * 1.0, .0), (0, w * 1.0, w * 1.05)], .013, 'gold', n=6, bone=j); bird(s, (0, w * 1.02, w * .98), .036, 'coat2', quill='quill2', parent='Out', crest='quill1')
    s.tube([(.02, 1.80, 0), (.16, 1.92, .06), (.30, 1.90, .04)], [.034, .020, .008], 'woodt', n=6); [blade(s, p, q, .12, 'leaf', .2) for p, q in (((.16, 1.92, .06), (.24, 2.08, .16)), ((.29, 1.90, .04), (.46, 1.94, .0)), ((.24, 1.91, .05), (.34, 1.80, .20)), ((0, 1.80, 0), (-.14, 1.98, .06)))]; s.fx('moths', (0, 1.75, 0), n=2, spread=.45); s.fx('notes', (0, 1.85, .2), n=2, near=2.6)


@prop('Hall', solid=.7)
def WoodpeckerPost(s):
    """A dead branch nobody's cleared away, because of who's working on it."""
    TREE.on(s); birds_(s); cane(s, [(0, 0, 0), (.03, .7, 0), (-.02, 1.35, .01), (.02, 1.92, 0)], [(0, .16), (.3, .125), (.8, .105), (1, .09)], 'woody', 9, 12); [leg(s, (math.sin(a) * .06, .24, math.cos(a) * .06), (math.sin(a) * .38, 0, math.cos(a) * .38), .055, style='root', mat='woodt') for a in (.2, 1.5, 2.9, 4.2, 5.3)]; s.paint('hole', 'plain', C('#241612')); [ball(s, p, (r, r, .018), 'hole', n=10, k=5) for p, r in (((.01, 1.50, .100), .030), ((-.05, 1.36, .100), .024), ((.04, .98, .108), .026), ((-.03, .80, .116), .034))]; cane(s, [(.02, 1.10, -.02), (.26, 1.30, .02), (.42, 1.34, .04)], [(0, .046), (1, .016)], 'woodt', 6, 7); [blade(s, p, q, .11, 'leaf', .2) for p, q in (((.40, 1.34, .04), (.60, 1.42, .08)), ((.30, 1.31, .02), (.42, 1.48, .10)), ((.41, 1.34, .04), (.56, 1.24, -.06)))]
    j = s.joint('Peck', (0, 1.02, .16)); s.move(j, 4.2, 1.7, rx=[0, -16, 7, -14, 7, -14, 7, -14, 7, -10, 0])
    with s.at((0, 1.02, .16), bone=j):
        ball(s, (0, .12, .02), (.085, .155, .085), 'ink', n=13, k=8); ball(s, (0, .11, .055), (.062, .125, .065), 'white', n=11, k=7); [blade(s, (x, .02, .0), (x * 1.5, -.16, -.045), .055, 'ink', .05, n=3) for x in (-.025, 0, .025)]; [ball(s, (q * .070, .12, .0), (.028, .10, .066), 'ink', n=9, k=6) for q in (-1, 1)]; [s.tube([(q * .03, .02, .0), (q * .035, .0, -.060)], .012, 'beak', n=5) for q in (-1, 1)]
        ball(s, (0, .30, .005), (.066, .066, .070), 'red', n=13, k=8); s.tube([(0, .30, -.045), (0, .293, -.125)], [.020, .005], 'beak', n=6); [ball(s, (q * .052, .312, -.030), .017, 'eyew', n=7, k=5) for q in (-1, 1)]; [ball(s, (q * .062, .313, -.037), .009, 'ink', n=6, k=4) for q in (-1, 1)]; [blade(s, (0, .345, .01), (0, .43 - .02 * m, .05 + .04 * m), .05, 'red', .05, n=3) for m in range(3)]
    s.fx('crumbs', (0, 1.32, .10), n=6, spread=.22, rise=.12, size=.04, colour='#c88a50')


@prop('Hall', n=3, sit=[(0, 0, 0, .22)])
def FeatherCushion(s, i):
    """A cushion so full of down that it's coming out at the seams; it sighs."""
    TREE.on(s); birds_(s); c = ('#2f8a8a', '#e8684a', '#f2b84a')[i]; s.paint('fc', 'velvet', C(c), motif='feather', motif_size=.19, motif_color=lt(c, .55), motif_turn=1); b = s.joint('Puff'); breathe(s, b, 4.4 + .4 * i, .09); s.press(b, .7, .38)
    with s.at((0, 0, 0), bone=b):
        pillow(s, (0, .10, 0), (.68, .20, .68), 'fc', power=(2.0, 3.4, 2.6)[i], pipe='pipe', button='gold'); n = 16
        for k in range(n):
            a = TAU * k / n; d = np.array([math.sin(a), 0, math.cos(a)]); blade(s, d * .30 + [0, .085, 0], d * (.46 + .04 * (k % 2)) + [0, .05 + .05 * (k % 3), 0], .10, ('quill%d' % ((i + k % 2) % 3)), .12, n=3)
    s.fx('feathers', (0, .5, 0), n=2, near=1.6, spread=.35, rise=.5, colour=c)


@prop('Hall', solid=.8)
def BirdBath(s):
    """A bath on a stone stalk, with two in it who won't share."""
    TREE.on(s); birds_(s); s.paint('water', 'glass', C('#8fe0f0'), glow=.25); turned(s, [(.26, 0), (.27, .04), (.17, .09), (.10, .16), (.085, .40), (.13, .52), (.115, .58), (.30, .66), (.46, .76), (.49, .82), (.44, .83), (.40, .78), (0, .74)], 'stone', n=22); s.lathe([(.425, .80), (.0, .802)], 'water', n=20, cap0=False); cane(s, [(.24, .02, .10), (.10, .28, .09), (-.10, .46, .06), (.05, .60, -.13)], .014, 'stem', 10, 5); [blade(s, p, (p[0] * 1.9, p[1] + .06, p[2] * 1.9), .09, 'leaf', .2) for p in ((.24, .03, .10), (.10, .28, .09), (-.10, .46, .06), (.05, .60, -.13))]
    bird(s, (.44, .825, .10), .085, 'coat0', quill='quill0', name='Wet', face=-110); bird(s, (-.20, .79, -.05), .080, 'coat2', quill='quill2', name='Dry', face=70); s.fx('splash', (-.10, .81, .02), size=.26); s.fx('drips', (-.1, 1.15, .05), n=4, spread=.18, rise=.30); s.fx('ring', (0, .815, 0), size=.6, n=2, alpha=.6)


@prop('Hall', ground=None, fix='ceiling')
def HangingNest(s):
    """A nest on a bough hung from the ceiling, with three open beaks in it."""
    TREE.on(s); birds_(s); j = hung(s, -.62, 0., 'rope', .06, .009, by=3)
    with s.at((0, 0, 0), bone=j):
        [s.tube([(0, -.60, 0), (q * .30, -.98, 0)], .012, 'rope', n=5) for q in (-1, 1)]; cane(s, [(-.62, -1.0, .02), (-.2, -1.04, 0), (.25, -1.0, .0), (.66, -.92, -.03)], [(0, .020), (.4, .040), (1, .014)], 'woodx', 9, 8); [blade(s, p, q, .12, 'leaf', .2) for p, q in (((-.60, -1.0, .02), (-.80, -.94, .10)), ((-.5, -1.01, .01), (-.62, -1.14, -.08)), ((.62, -.93, -.02), (.84, -.90, .04)), ((.5, -.95, 0), (.62, -.80, .10)))]
        with s.at((0, -1.02, 0)):
            P = [(.12, -.02), (.22, .03), (.28, .12), (.285, .20)]; s.lathe(P + [(.25, .23), (.21, .19), (.16, .10), (0, .07)], 'wicker', n=18, crease=60); twigs(s, P, 5, 4, j)
            for k, (x, z) in enumerate(((-.10, .03), (.10, .05), (.0, -.09))):
                q = s.joint('Chick%d' % k, (x, .08, z), j); s.move(q, 3.1 + .7 * k, 1.0, tall=[1, 1.22, .94, 1.18, 1]); s.move(q, 1.1 + .1 * k, None, .2 * k, near=3.0, tall=[1.15, 1.35, 1.12, 1.30], rz=[0, 6, 0, -6]); ball(s, (x, .20, z), (.066, .12, .066), 'coat%d' % (2 + k % 2), n=11, k=7, bone=q); [s.tube([(x, .285, z + .02), (x, .345 + .012 * g, z + .075 - .030 * g)], [.030, .008], 'beak', n=6, bone=q, flat=(1, .5)) for g in (0, 1.2)]; [ball(s, (x + g * .034, .26, z + .036), .013, 'ink', n=6, k=4, bone=q) for g in (-1, 1)]
    s.fx('notes', (0, -.55, 0), j, n=2, near=3.2)
