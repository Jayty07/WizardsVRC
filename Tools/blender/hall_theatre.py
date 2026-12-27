"""The Theatre: red velvet, gilt masks and things that would like to be on (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop

PLAY = Wear(wood='#7a3a2a', dark='#3a1a24', cloth='#b0243a', cloth2='#f0b040', trim='#ffd878', metal='#f8c04a', glow='#ffd890', accent='#4a3a9a', leaf='#5a9a5a', stone='#d8c8c0', paint='#f8f0e0')
MASK = mirror([(0, -.98), (.34, -.86), (.66, -.46), (.82, .06), (.84, .62), (.50, .86), (0, .80)])


def mask(s, c, r, mat, glad=True, rot=(0, 0, 0), bone=None, dark='night'):
    """A player's mask, laughing or weeping, that you could look through."""
    with s.at(c, rot, bone=bone):
        layers(s, sized(MASK, r), [(r * .10, -r * .10), (0, -r * .02), (r * .05, r * .10)], mat, crown=r * .22, crease=60); w = 1 if glad else -1
        for q in (-1, 1):
            e = bend([(q * r * .16, r * (.22 if glad else .30), r * .29), (q * r * .36, r * (.38 if glad else .22), r * .26), (q * r * .58, r * (.24 if glad else .10), r * .17)], 5); s.tube(e, [r * .03, r * .10, r * .11, r * .10, r * .07, r * .03][:len(e)], dark, n=6, crease=80); s.tube(bend([(q * r * .12, r * .52, r * .26), (q * r * .36, r * (.66 if glad else .48), r * .22), (q * r * .64, r * (.50 if glad else .36), r * .13)], 4), r * .045, 'gold', n=5, crease=80)
        s.tube([(0, r * .30, r * .30), (0, -r * .02, r * .42), (0, -r * .10, r * .34)], [r * .05, r * .10, r * .06], mat, n=7, crease=70); m = bend([(-r * .42, -r * .46 + w * r * .12, r * .20), (0, -r * .46 - w * r * .14, r * .28), (r * .42, -r * .46 + w * r * .12, r * .20)], 6); s.tube(m, [(0, r * .03), (.5, r * .13), (1, r * .03)], dark, n=6, crease=80)


@prop('Hall', n=3, sit=[(0, .02, 0, .47)], solid=.85)
def StageSeat(s, i):
    """A theatre's tip-up seat: it folds itself away, and lies down for you as you come along the row."""
    PLAY.on(s); c = ('#b0243a', '#7a2a6a', '#1f6a78')[i]; s.paint('seatc', 'velvet', C(c), motif=('diamonds', 'star', 'scallops')[i], motif_size=.13, motif_color=lt(c, .22)); s.paint('backc', 'velvet', C(c), tufts=[(x, y, -.10, .07) for x, y in ((-.13, .74), (.13, .74), (0, .88), (0, .62))])
    for q in (-1, 1):
        x = q * .29; board(s, [(-.24, .0), (.24, 0), (.20, .05), (.09, .10), (.10, .40), (.22, .55), (.24, .61), (-.24, .61), (-.22, .50), (-.10, .36), (-.09, .10), (-.20, .05)], .040, 'woody', (x, 0, -.02), (0, -90, 0), .010); block(s, (x, .630, .0), (.075, .045, .50), 'darkz', .014); curl(s, (x, .30, .20), .06, .014, 'gold', 1.2, (0, 90, 0), steps=9); s.tube([(x, .30, .08), (x, .25, .20)], .012, 'gold', n=5)
    O = (sized(loop([(-1, -.9), (1, -.9), (1.02, .4), (.72, .96), (.30, .86), (0, 1.12), (-.30, .86), (-.72, .96), (-1.02, .4)], 2), .27, .32), sized(HEART[:0] or loop([(-1, -.9), (1, -.9), (1.05, .5), (0, 1.15), (-1.05, .5)], 4), .27, .32), sized(SHELL, .30, .34))[i]; pad(s, O, .10, 'backc', (0, .76, -.20), (-10, 0, 0), .035, back='woody'); e = [(x, y, .0) for x, y in inset(np.array(O), .004)]
    with s.at((0, .76, -.20), (-10, 0, 0)):
        s.tube(e + e[:1], .016, 'gold', n=5, crease=80); mask(s, (0, .34 * 1.0, .02), .085, 'gold', i != 1); s.tube([(0, .24, 0), (0, .36, 0)], .02, 'gold', n=6)
    [s.tube([(q * .28, .55, -.16), (q * .20, .62, -.18)], .018, 'gold', n=6) for q in (-1, 1)]; s.tube([(-.29, .40, -.16), (.29, .40, -.16)], .020, 'gold', n=8); j = s.joint('Tip', (0, .40, -.16)); s.move(j, 5.1 + i, 1.0, rx=[-64, -60, -65, -62, -64]); s.move(j, 5.0, None, near=1.5, rx=[0, 0, 0])
    with s.at((0, 0, 0), bone=j):
        pillow(s, (0, .43, .06), (.52, .12, .46), 'seatc', power=4.0, pipe='pipe', n=18, back='darkx'); block(s, (0, .385, .02), (.46, .035, .38), 'darkx', .008)
    s.fx('sparkle', (0, 1.1, -.18), n=1, spread=.15, rise=.08, size=.07)


@prop('Hall', solid=.8)
def PopcornTub(s):
    """The popcorn, which has got up to see. It jigs from foot to foot and can't keep its lid on."""
    PLAY.on(s); s.paint('tub', 'plain', C('#fff4e4'), motif='stripes', motif_size=.125, motif_color='#d8304a', motif_w=.5, around=9); s.paint('corn', 'plain', C('#fff0b8')); s.paint('corn2', 'plain', C('#ffd45a')); j = s.joint('Body', (0, .11, 0)); s.move(j, 2.2, None, tall=[1, 1.05, .97, 1.05], rz=[0, 3, 0, -3]); s.move(j, 1.1, None, near=2.6, tall=[1, 1.10, .93, 1.10], rz=[0, 6, 0, -6])
    for k, q in enumerate((-1, 1)):
        s.tube([(q * .12, .14, 0), (q * .13, .07, .02)], .036, 'ink', n=7); ball(s, (q * .135, .045, .05), (.066, .045, .11), 'red', n=11, k=6)
    with s.at((0, 0, 0), bone=j):
        n = 18; s.rings([[(math.sin(TAU * k / n) * r, y + dy * (k % 2), math.cos(TAU * k / n) * r) for k in range(n)] for y, r, dy in ((.11, .20, 0), (.13, .215, 0), (.62, .30, .035))], 'tub', cap1=False, crease=80); s.rings([[(math.sin(TAU * k / n) * r, y + dy * (k % 2), math.cos(TAU * k / n) * r) for k in range(n)] for y, r, dy in ((.62, .292, .035), (.50, .27, 0))], 'tub', cap0=False, orient=False, crease=80); r_ = np.random.default_rng(3); ball(s, (0, .60, 0), (.292, .12, .292), 'corn', n=18, k=7)
        for k in range(26):
            a = k * 2.4; q = .25 * math.sqrt((k + .5) / 26); y = .60 + .115 * math.sqrt(max(0, 1 - (q / .27) ** 2)); ball(s, (math.sin(a) * q, y + .01, math.cos(a) * q), r_.uniform(.036, .054), ('corn', 'corn2', 'corn')[k % 3], n=7, k=5)
        eyes(s, (0, .41, .262), .13, .038, '#5a3a9a', 'red', look='Eye', parent='Body', every=3.4); s.tube(bend([(-.055, .325, .254), (0, .290, .254), (.055, .325, .254)], 4), .010, 'ink', n=5)
        for q in (-1, 1):
            a = s.joint('Arm%d' % (q > 0), (q * .25, .36, .02), 'Body'); s.move(a, 2.2, None, rz=[0, q * 14, 0, q * -8]); s.tube(bend([(q * .24, .37, .02), (q * .36, .33, .06), (q * .38, .45, .10)], 4), .020, 'ink', n=6, bone=a); ball(s, (q * .38, .48, .10), .044, 'white', n=9, k=6, bone=a)
    s.fx('pops', (0, .82, 0), n=3, spread=.22, rise=.10); s.fx('crumbs', (0, .74, 0), n=7, spread=.30, rise=.42, size=.06, colour='#fff0b0')


@prop('Hall', solid=.8)
def LionRope(s):
    """Two gilt posts with a lion's head on each and a velvet rope between: they growl at queue-jumpers."""
    PLAY.on(s); s.paint('mane', 'fur', C('#c87a2a'), freq=16.); w = .78
    for k, q in enumerate((-1, 1)):
        with s.at((q * w, 0, 0)):
            turned(s, [(.20, 0), (.205, .025), (.15, .05), (.07, .08), (.045, .13), (.038, .60), (.055, .64), (.038, .68), (.042, .84), (.07, .88), (.05, .91)], 'gold', n=16); h = s.joint('Lion%d' % k, (0, .93, 0)); s.look(h, 3.6, 46, 14); s.move(h, 5.6 + k, None, ry=[0, 14, 4, -12], rx=[0, 4, -2, 3])
            with s.at((0, .99, 0), bone=h):
                ball(s, (0, 0, -.01), (.10, .10, .085), 'mane', n=13, k=7); [s.tube([(math.sin(a) * .07, math.cos(a) * .07, -.005), (math.sin(a) * .125, math.cos(a) * .125, -.03)], [.034, .010], 'mane', n=5, crease=70) for a in np.linspace(0, TAU, 12)[:-1]]; ball(s, (0, .0, .045), (.074, .072, .056), 'gold', n=12, k=7); ball(s, (0, -.022, .092), (.040, .030, .030), 'palex', n=9, k=6); ball(s, (0, -.006, .118), (.015, .011, .010), 'nose', n=7, k=4); [ball(s, (x * .030, .018, .090), .011, 'glow', n=6, k=4) for x in (-1, 1)]; [ball(s, (x * .062, .066, .02), .024, 'gold', n=8, k=5) for x in (-1, 1)]; s.ringtube((0, -.070, .088), .034, .007, 'gold', n=12, k=4, crease=80)
    j = s.joint('Rope', (0, .87, .07)); s.move(j, 3.6, None, rx=[0, 5, 0, -5]); P = [(-w + .02, .885, .085), (-w * .55, .60, .085), (0, .50, .085), (w * .55, .60, .085), (w - .02, .885, .085)]; s.tube(bend(P, 12), .034, 'cloth', n=8, bone=j, crease=80); s.fx('sparkle', (0, .55, .1), 'Rope', n=2, spread=.5, rise=.1, size=.07)


@prop('Hall', solid=.5)
def MaskLamp(s):
    """A lamp with a face for every mood: the laughing one and the weeping one take turns to look at you."""
    PLAY.on(s); s.paint('glad', 'glaze', C('#ffe9c0')); s.paint('sad', 'glaze', C('#b8c8f0')); turned(s, [(.21, 0), (.215, .022), (.15, .05), (.06, .08), (.035, .14)], 'gold', n=18); cane(s, [(0, .12, 0), (.03, .6, 0), (-.03, 1.05, 0), (0, 1.40, 0)], .020, 'darky', 8, 7); s.belt((0, .75, 0), .034, .034, .05, .012, 'gold', n=9); [tassel(s, (q * .10, 1.30, 0), .13, 'cloth2', 'Tas%d' % (q > 0)) for q in (-1, 1)]; s.tube([(-.10, 1.30, 0), (.10, 1.30, 0)], .010, 'gold', n=5); j = s.joint('Turn', (0, 1.36, 0)); s.move(j, 9.0, None, ry=[0, 6, -4, 90, 180, 186, 176, 270, 360]); ball(s, (0, 1.40, 0), .034, 'gold', n=9, k=6, bone=j); s.tube([(0, 1.40, 0), (0, 1.86, 0)], .014, 'gold', n=6, bone=j)
    mask(s, (0, 1.64, .075), .24, 'glad', True, bone=j); mask(s, (0, 1.64, -.075), .24, 'sad', False, (0, 180, 0), bone=j); shade(s, .19, .10, .16, 'cloth', 1.86, 'trim', .01, 16, 'Turn'); [s.tube([(0, 1.86, 0), (math.sin(a) * .15, 1.93, math.cos(a) * .15)], .006, 'gold', n=4, bone=j) for a in np.linspace(0, TAU, 4)[:-1]]; lit(s, (0, 1.88, 0), 1.5, alpha=.40); s.fx('drips', (0, 1.55, -.14), 'Turn', n=1, spread=.08, rise=.35); s.fx('notes', (0, 1.9, 0), n=2, near=2.6)


@prop('Hall', solid=.9)
def CostumeTrunk(s):
    """A trunk that won't stay shut: a boa, a crown, and something in a hat that peeps over the edge."""
    PLAY.on(s); s.paint('boa', 'fur', C('#ff6aa8'), freq=12.); w, h, d = .96, .46, .56; [block(s, p, z, 'plank', .010) for p, z in (((0, .03, 0), (w, .06, d)), ((0, h / 2, d / 2 - .02), (w, h, .04)), ((0, h / 2, -d / 2 + .02), (w, h, .04)), ((-w / 2 + .02, h / 2, 0), (.04, h, d)), ((w / 2 - .02, h / 2, 0), (.04, h, d)))]; [s.box((x, h * .5, d / 2 + .004), (.06, h, .014), 'gold') for x in (-.32, .32)]; [ball(s, (x * w / 2, y, z * d / 2), .038, 'gold', n=8, k=5) for x in (-1, 1) for y in (.03, h - .02) for z in (-1, 1)]; ball(s, (0, .28, 0), (w * .44, .16, d * .40), 'cloth2', n=14, k=7)
    L = s.joint('Lid', (0, h, -d / 2 + .02)); s.move(L, 6.4, 2.2, rx=[-34, -62, -58, -66, -60, -34]); s.move(L, 3.0, None, near=2.6, rx=[-70, -76, -70, -73])
    with s.at((0, h, -d / 2 + .02), bone=L):
        s.rings([[(x, math.sin(a) * .17, d / 2 - .02 - math.cos(a) * d / 2 * 1.0) for a in np.linspace(0, math.pi, 9)] for x in (-w / 2, w / 2)], 'plank', closed=False, crease=60); s.rings([[(x, math.sin(a) * .13 - .0, d / 2 - .02 - math.cos(a) * d / 2 * .93) for a in np.linspace(0, math.pi, 9)] for x in (-w / 2 + .03, w / 2 - .03)], 'cloth', closed=False, orient=False, crease=60); s.mesh([(-w / 2, 0, -.02), (w / 2, 0, -.02), (w / 2, 0, d - .02), (-w / 2, 0, d - .02)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'cloth', orient=False); [s.rings([[(x + q, math.sin(a) * .178, d / 2 - .02 - math.cos(a) * d / 2 * 1.02) for a in np.linspace(0, math.pi, 9)] for q in (-.03, .03)], 'gold', closed=False, crease=60) for x in (-.32, .32)]
    p = s.joint('Peep', (.16, .28, .02)); s.move(p, 6.4, 2.2, .35, y=[-.10, .0, -.01, .01, 0, -.10]); s.move(p, 3.0, None, near=2.6, y=[.02, .05, .02, .04], ry=[0, 20, 0, -20])
    with s.at((.16, 0, .02), bone=p):
        s.tube([(0, .20, 0), (0, .46, 0)], [.075, .070], 'accent', n=9); ball(s, (0, .50, 0), (.085, .08, .08), 'white', n=12, k=7); [ball(s, (q * .030, .515, .070), .016, 'ink', n=7, k=5) for q in (-1, 1)]; ball(s, (0, .488, .082), .015, 'red', n=7, k=5); hat(s, (0, .555, 0), .13, .24, 'accent', 'gold')
    b = s.joint('Boa', (-.24, .47, .22)); s.move(b, 2.8, None, rz=[0, 5, 0, -5]); s.tube(bend([(-.24, .34, .10), (-.22, .50, .24), (-.26, .40, .36), (-.20, .16, .37), (-.10, .04, .42), (.10, .045, .46)], 14), [(0, .05), (.5, .058), (1, .030)], 'boa', n=9, crease=80, bone=b); s.fx('feathers', (0, .6, 0), n=3, spread=.4, colour='#ff8ac0'); s.fx('sparkle', (0, .5, 0), n=3, spread=.4, rise=.15)


@prop('Hall', solid=.9)
def PuppetBooth(s):
    """A puppet theatre no higher than a child: the dragon chases the knight, the knight comes back with a bigger stick."""
    PLAY.on(s); s.paint('booth', 'velvet', C('#c02a44'), motif='stripes', motif_size=.20, motif_color='#f8e8d0', motif_w=.5); s.paint('sky', 'plain', C('#5a8ad8')); w, d = .98, .52; [block(s, (0, .46, z), (w, .92, .035), 'booth', .006) for z in (d / 2 - .017, -d / 2 + .017)]; [block(s, (q * (w / 2 - .017), .82, 0), (.035, 1.64, d), 'booth', .006) for q in (-1, 1)]; block(s, (0, .94, .03), (w + .06, .05, d + .10), 'gold', .012); block(s, (0, 1.28, -d / 2 + .02), (w - .06, .72, .025), 'sky', .003); block(s, (0, 1.60, d / 2 - .02), (w, .10, .05), 'gold', .012); layers(s, sized(mirror([(0, 0), (1, 0), (.98, .20), (.60, .34), (.34, .70), (0, .84)]), w * .54, .40), [(.012, -.035), (0, -.02), (0, .02), (.012, .035)], 'booth', (0, 1.62, d / 2 - .03)); mask(s, (-.10, 1.76, d / 2 + .010), .075, 'gold', True, (0, 0, 14)); mask(s, (.10, 1.76, d / 2 + .010), .075, 'silver', False, (0, 0, -14)); block(s, (0, 1.64, 0), (w, .03, d), 'darkx', .005)
    for k, q in enumerate((-1, 1)):
        c = s.joint('Cur%d' % k, (q * (w / 2 - .06), 1.56, d / 2 - .05)); s.move(c, 3.2, None, k, rz=[0, q * 2.5, 0, q * -1.5]); s.rings([[(q * (w / 2 - .04) - q * u * f, y, d / 2 - .05 + .018 * math.sin(u * 40)) for u in np.linspace(0, .25, 9)] for y, f in ((1.57, 1.0), (1.30, .80), (1.10, .42), (.965, .62))], 'cloth2', closed=False, cap0=False, cap1=False, orient=False, crease=80, bone=c); s.rings([[(q * (w / 2 - .04) - q * u * f, y, d / 2 - .05 + .018 * math.sin(u * 40)) for u in np.linspace(0, .25, 9)][::-1] for y, f in ((1.57, 1.0), (1.30, .80), (1.10, .42), (.965, .62))], 'cloth2', closed=False, cap0=False, cap1=False, orient=False, crease=80, bone=c)
    a = s.joint('Dragon', (-.17, .60, 0)); s.move(a, 6.0, None, x=[0, .10, .16, .04, -.03, 0], rz=[0, -9, 5, 8, -6, 0]); b = s.joint('Knight', (.20, .60, 0)); s.move(b, 6.0, None, x=[0, .04, .06, -.08, -.14, -.02], rz=[0, -12, -8, 14, 9, 0]); s.paint('drake', 'scales', C('#4aa858'))
    with s.at((-.17, 0, .0), bone=a):
        s.tube([(0, .62, 0), (0, .95, 0), (0, 1.12, .01)], [.060, .060, .052], 'drake', n=9); ball(s, (.0, 1.17, .02), (.062, .058, .062), 'drake', n=11, k=7); ball(s, (.062, 1.155, .04), (.062, .034, .044), 'drake', n=9, k=6); [ball(s, (.022, 1.21, .02 + z), .020, 'eyew', n=7, k=5) for z in (-.032, .032)]; [ball(s, (.037, 1.213, .02 + z), .010, 'ink', n=6, k=4) for z in (-.034, .034)]; [s.tube([(-.03, 1.20 - .05 * k, .02), (-.075, 1.215 - .05 * k, .02)], [.018, .003], 'cloth2', n=4) for k in range(3)]
    with s.at((.20, 0, .0), bone=b):
        s.tube([(0, .62, 0), (0, .95, 0), (0, 1.10, 0)], [.065, .062, .045], 'silver', n=9); ball(s, (0, 1.16, 0), (.060, .066, .060), 'silver', n=11, k=7); s.box((-.034, 1.165, .0), (.06, .014, .085), 'ink'); blade(s, (0, 1.21, 0), (.09, 1.29, -.02), .06, 'red', .3); s.tube([(-.05, 1.0, .03), (-.12, 1.02, .05), (-.15, 1.24, .05)], [.014, .012, .010], 'woodx', n=5); ball(s, (-.05, 1.0, .03), .024, 'silver', n=7, k=5)
    s.fx('confetti', (0, 1.55, .1), n=6, near=2.8, spread=.35, rise=.8); s.fx('halo', (0, 1.2, .2), size=1.0, alpha=.26, colour='Glow'); s.fx('bang', (0, 1.40, .1), size=.10, near=3.)


@prop('Hall', solid=0)
def ShellFootlight(s):
    """A footlight in a gilded shell."""
    PLAY.on(s); block(s, (0, .02, 0), (.34, .04, .20), 'gold', .008); scallop(s, .26, 'gold', 7, 150, .16, .05, .02, .10, rot=(-12, 0, 0), at=(0, .005, -.05)); turned(s, [(.030, .03), (.034, .055), (.026, .07)], 'brass', (0, 0, .045), n=9); ball(s, (0, .115, .045), (.034, .050, .034), 'glow', n=9, k=6); s.fx('halo', (0, .14, .08), size=.8, alpha=.42, colour='Glow'); s.fx('ray', (0, .12, .05), rot=(-160, 0, 0), size=.5, rise=1.6, alpha=.12)
