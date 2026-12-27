"""The Grotto, under the Commons: a warm sea-cave where the furniture is mostly shellfish (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop

SEA = Wear(wood='#8a7c86', dark='#51465a', cloth='#2c8a94', cloth2='#ff9a82', trim='#ffe6c8', metal='#ffd27a', motif='shell', motif_size=.17, motif_color='#7fd8d0', glow='#86f4e6', accent='#ff6f61', leaf='#3fa88a', stone='#a89cc4')


@prop('Hall', n=2, sit=[(0, .06, 0, .46)], solid=.85)
def ClamSeat(s, i):
    """A giant clam with a cushion for a tongue: its lid breathes, and there's a pearl alight in the hinge."""
    SEA.on(s); s.paint('nacre', 'glaze', C(('#f4d6e4', '#cfe6f2')[i]), trims=((.86, .95, C(('#e09ab8', '#8ab8dc')[i])),)); s.paint('shell', 'shell', C(('#c8788a', '#6a8ac0')[i]), freq=8.)
    with s.at((0, .05, -.38), (72, 0, 0)):
        scallop(s, .92, 'nacre', 9, 168, .20, back='shell', thick=.05, root=.12)
    s.rings([s.ring((0, y, .04), q, q * .92, 14) for y, q in ((0, .30), (.04, .36), (.12, .40))], 'rock', crease=50); s.tube([(-.26, .17, -.40), (0, .20, -.45), (.26, .17, -.40)], [.075, .105, .075], 'shell', n=10, crease=80); l = s.joint('Lid', (0, .20, -.38)); s.move(l, 5.2 + i, None, rx=[-3, 5, -2, 4]); s.move(l, 4.4, None, near=2.6, rx=[-12, -9, -13, -10])
    with s.at((0, .20, -.38), (-14, 0, 0), bone=l):
        scallop(s, 1.02, 'nacre', 9, 160, .20, back='shell', thick=.05, root=.10)
    cushion(s, (0, .37, .06), (.78, .20, .70), 'cloth2', power=2.3, pipe='pipe'); ball(s, (0, .30, -.30), .095, 'glow', n=12, k=8); lit(s, (0, .30, -.22), .9); s.fx('bubbles', (.1, .5, -.1), n=4)


@prop('Hall', solid=.9)
def CrabTable(s):
    """A slab of slate on a crab's back. It drums its feet, it snaps at nothing, and its eyes follow you round."""
    SEA.on(s); s.paint('crab', 'shell', C('#e8553f'), freq=9.); s.paint('crabl', 'glaze', C('#f0a088')); O = [(.62 * math.cos(a) * (1 + .06 * math.sin(3 * a)), .50 * math.sin(a) * (1 + .05 * math.cos(4 * a))) for a in np.linspace(0, TAU, 21)[:-1]]; board(s, O, .055, 'rock', (0, .545, 0), (90, 0, 0), .014); ball(s, (0, .39, .02), (.40, .165, .32), 'crab', n=18, k=8); ball(s, (0, .32, .04), (.35, .10, .27), 'crabl', n=16, k=6)
    for k in range(6):
        q = -1 if k < 3 else 1; z = (-.17, .01, .18)[k % 3]; j = s.joint('Leg%d' % k, (q * .33, .34, z)); s.move(j, 3.8, .7, k * .13, rz=[0, q * 9, 0, q * 7, 0])
        s.tube(bend([(q * .28, .34, z), (q * .52, .42, z * 1.5), (q * .66, .20, z * 1.9), (q * .72, .0, z * 2.1)], 7), [(0, .048), (.4, .040), (.7, .030), (1, .010)], 'crab', n=7, crease=70, bone=None if k % 3 == 1 else j)
    for q in (-1, 1):
        a = s.joint('Arm%d' % (q > 0), (q * .28, .36, .24)); s.move(a, 6.3 + q, 1.6, ry=[0, q * 16, q * -6, q * 10, 0]); s.tube(bend([(q * .24, .36, .22), (q * .46, .32, .40), (q * .34, .30, .56)], 5), [(0, .050), (1, .046)], 'crab', n=8, crease=80, bone=a)
        with s.at((q * .32, .30, .60), (0, -q * 24, 0), bone=a):
            ball(s, (0, 0, .02), (.095, .078, .115), 'crab', n=12, k=7); s.tube(bend([(-.040, .02, .09), (-.065, .03, .18), (-.012, .03, .25)], 4), [(0, .040), (1, .006)], 'crabl', n=6, crease=70)
        c = s.joint('Claw%d' % (q > 0), (q * .34, .29, .70), 'Arm%d' % (q > 0)); s.move(c, 4.1, .55, .4 * q, ry=[0, q * 26, 0, q * 22, 0])
        with s.at((q * .32, .30, .60), (0, -q * 24, 0), bone=c):
            s.tube(bend([(.045, -.01, .08), (.075, -.01, .16), (.030, -.0, .23)], 4), [(0, .032), (1, .005)], 'crabl', n=6, crease=70)
        s.tube([(q * .10, .42, .27), (q * .115, .475, .365), (q * .12, .50, .44)], [.022, .017, .016], 'crab', n=6, crease=80)
    eyes(s, (0, .515, .455), .24, .042, '#ffd24a', 'crab', look='Stare', every=5.1); s.fx('bubbles', (0, .33, .34), spread=.10, n=3, size=.05)


@prop('Hall', solid=.5)
def CoralLamp(s):
    """A lamp of branching coral, alight at every tip, with a shoal of minnows that lives in it."""
    SEA.on(s); s.paint('coral', 'stone', C('#ff7a6a'), crack=8.); s.paint('tip', 'glow', C('#ffb08a'), hot=C('#fff2d0'), glow=.9); boulder(s, (0, .10, 0), (.30, .15, .27), 'rock', 4); r = np.random.default_rng(9); j = [s.joint('Branch%d' % k, (0, .16, 0)) for k in range(3)]; [s.move(q, 6 + k, None, k * 2., rz=[0, 2.5, 0, -2.5], rx=[2, 0, -2, 0]) for k, q in enumerate(j)]
    for k in range(7):
        a = k * TAU / 7 + .3; d = np.array([math.sin(a), 0, math.cos(a)]); b = d * .07 + [0, .14, 0]; h = 1.00 + .42 * ((k * .618) % 1); top = d * (.20 + .12 * (k % 3)) + [0, h, 0]; m = d * .10 + [0, h * .5, 0]; s.tube(bend([b, m, top], 5), [(0, .046), (.6, .032), (1, .024)], 'coral', n=7, crease=70, bone=j[k % 3]); ball(s, top, .040, 'tip', n=8, k=6, bone=j[k % 3])
        for u, q in ((.46, 1), (.72, -1)):
            p = np.array(bend([b, m, top], 20)[int(u * 20)]); e = np.cross(d, [0, 1, 0]) * q; t = p + e * (.17 + .05 * (k % 2)) + d * .05 + [0, .19, 0]; s.tube(bend([p, p + e * .13 + [0, .05, 0], t], 4), [(0, .028), (1, .018)], 'coral', n=6, crease=70, bone=j[k % 3]); ball(s, t, .031, 'tip', n=8, k=5, bone=j[k % 3])
    lit(s, (0, 1.0, 0), 1.9, alpha=.34, colour='#ffb898'); s.fx('minnows', (0, 1.05, 0), spread=.42, rise=.25)


@prop('Hall', ground=None, fix='ceiling')
def JellyLamp(s):
    """A lantern that's a jellyfish, on a chain from the roof of the cave: its bell pulses, its arms trail after it."""
    SEA.on(s); s.paint('bell', 'glow', C('#7ad8f0'), hot=C('#e8fbff'), glow=.75); s.paint('arm', 'glow', C('#e08ae0'), hot=C('#ffd8f8'), glow=.6); j = hung(s, -.95, 0.0, 'silver', .075, .010, by=5, every=6.0); b = s.joint('Bell', (0, -.98, 0), j); s.move(b, 2.6, None, tall=[1, 1.10, .95, .98], big=[0 + 1, .96, 1.05, 1.02])
    with s.at((0, -1.28, 0), bone=b):
        turned(s, [(.20, -.02), (.28, .0), (.30, .06), (.27, .16), (.18, .26), (.07, .315), (.02, .33)], 'bell', n=18, crease=80, cap0=False); ball(s, (0, .03, 0), (.292, .06, .292), 'arm', n=16, k=5)
        for k in range(9):
            a = TAU * k / 9; ball(s, (math.sin(a) * .285, .0, math.cos(a) * .285), (.036, .026, .036), 'gold', n=7, k=4)
    for k in range(6):
        a = TAU * k / 6; p = np.array([math.sin(a) * .13, -1.27, math.cos(a) * .13]); t = s.joint('Arm%d' % k, p, 'Bell'); s.move(t, 3.6, None, k * .55, rx=[9 * math.cos(a), 0, -7, 0], rz=[0, 9 * math.sin(a) + 5, 0, -7]); L = .55 + .22 * (k % 2); s.tube([p + [math.sin(a + y * 7) * .035, -y * L, math.cos(a + y * 7) * .035] for y in np.linspace(-.08, 1, 8)], [(0, .026), (1, .005)], 'arm', n=5, crease=80, bone=t)
    lit(s, (0, -1.2, 0), 2.0, 'Bell', .42, '#8fe0ff'); s.fx('bubbles', (0, -1.05, 0), 'Bell', n=4, spread=.2)


@prop('Hall', n=3, sit=[(0, 0, 0, .22)])
def StarfishCushion(s, i):
    """A starfish the size of a cushion. Its arms lift, one after another."""
    SEA.on(s); c = ('#ff8a5a', '#c86ad0', '#ffc84a')[i]; s.paint('fish', 'velvet', C(c), motif='dots', motif_size=.075, motif_color=lt(c, .5), motif_when=1); b = s.joint('Puff'); breathe(s, b, 5, .08); s.press(b, .7, .35); O = [(math.sin(a) * r, math.cos(a) * r) for a, r in ((TAU * k / 30, (.45, .40, .26, .215, .26, .40)[k % 6]) for k in range(30))]
    with s.at((0, .062, 0), (-90, 0, 0), bone=b):
        layers(s, O, [(.03, -.060), (0, -.030), (0, .010), (.030, .052), (.07, .070)], 'fish', crown=.05, crease=80); [ball(s, (math.sin(TAU * k / 5) * .27, math.cos(TAU * k / 5) * .27, .078), (.024, .024, .014), 'white', n=7, k=4) for k in range(5)]
    s.fx('sparkle', (0, .2, 0), n=3, spread=.35, rise=.05, size=.08)


@prop('Hall', sit=[(0, 0, 0, .45)], solid=.8)
def AnemonePouf(s):
    """A pouf that's an anemone: a ring of soft arms round the seat, which close when you sit."""
    SEA.on(s); s.paint('body', 'velvet', C('#8a3a7a'), motif='stripes', motif_size=.10, motif_color='#b05a9a'); s.paint('fing', 'velvet', C('#ff9ac0'), fade=C('#ffe08a'), fade0=.4); turned(s, [(.30, 0), (.33, .03), (.29, .16), (.30, .30), (.27, .36)], 'body', n=20, crease=70); cushion(s, (0, .40, 0), (.50, .13, .50), 'cloth', power=2.0, pipe='pipe')
    for k in range(20):
        a = TAU * k / 20; d = np.array([math.sin(a), 0, math.cos(a)]); n = k % 4; j = 'Ring%d' % n
        if k < 4:
            s.joint(j, (0, .34, 0)); s.move(j, 3.4, None, n * .85, tall=[1, 1.10, 1, .93], ry=[0, 5, 0, -5])
        s.tube(bend([d * .285 + [0, .31, 0], d * .37 + [0, .39, 0], d * .375 + [0, .50, 0], d * .34 + [0, .575, 0]], 4), [(0, .030), (.7, .024), (1, .018)], 'fing', n=6, crease=80, bone=j)
    s.fx('minnows', (0, .7, 0), n=2, spread=.4, size=.10)


@prop('Hall', solid=.9)
def SunkenChest(s):
    """A sea-chest that's still got its gold, and whoever's guarding it: the lid lifts as you come up, and two eyes look out."""
    SEA.on(s); s.paint('wreck', 'oak', C('#6a5262'), grain='x', planks=7); w, h, d = .92, .40, .56; block(s, (0, h / 2, 0), (w, h, d), 'wreck', .02); [block(s, (x, h / 2, 0), (.07, h + .012, d + .02), 'copper', .008) for x in (-.34, .34)]; ball(s, (0, h, .02), (w * .43, .10, d * .40), 'gold', n=18, k=7); [turned(s, [(.045, 0), (.048, .006), (.045, .012)], 'gold', (x, y, z), (t, 0, 20), n=9) for x, y, z, t in ((.24, .455, .15, 40), (-.22, .46, .12, 25), (.05, .49, .14, 60), (-.31, .43, -.02, 15))]; fur(s, 'octo', '#8a4ac0', freq=4.); ball(s, (-.05, .44, -.02), (.17, .16, .15), 'octo', n=14, k=8); eyes(s, (-.05, .50, .10), .15, .040, '#ffd84a', 'octo', look='Peek', every=3.7)
    l = s.joint('Lid', (0, h, -d / 2)); s.move(l, 7., 1.5, rx=[0, -7, -3, -8, 0]); s.move(l, 5., None, near=3.0, rx=[-34, -40, -35, -42])
    with s.at((0, h, -d / 2), (-24, 0, 0), bone=l):
        n = 9; R = lambda x, q: [(x, math.sin(a) * (.26 + q), d / 2 - math.cos(a) * (d / 2 + q)) for a in np.linspace(0, math.pi, n)]; s.rings([R(-w / 2, 0), R(w / 2, 0)], 'wreck', closed=True, crease=50); [s.rings([R(x - .036, 0), R(x - .036, .012), R(x + .036, .012), R(x + .036, 0)], 'copper', cap0=False, cap1=False, closed=False, crease=40, orient=True) for x in (-.34, .34)]; block(s, (0, .01, d + .012), (.12, .14, .03), 'copper', .008); s.stamp('key', (0, .0, d + .03), .10, '#3a2030', deep=.03, relief=.2)
    for k, (x, z, y) in enumerate(((.30, .30, .02), (-.44, .16, .0))):
        t = s.joint('Arm%d' % k, (x * .8, .42, z * .7)); s.move(t, 4.4, None, k * 2, rz=[0, 7, 0, -5], rx=[4, 0, -4, 0]); s.tube(bend([(x * .55, .43, z * .5), (x * 1.05, .52, z * .95), (x * 1.18, .36, z * 1.18), (x * 1.32, .24, z * 1.16), (x * 1.24, .19, z * 1.02)], 9), [(0, .046), (.6, .030), (1, .010)], 'octo', n=7, crease=80, bone=t)
    s.fx('glints', (.1, .52, .1), spread=.30, rise=.35, near=3.4); s.fx('bubbles', (-.05, .62, 0), n=2)


@prop('Hall', n=2)
def Geode(s, i):
    """A boulder split open on its crystals, which brighten and fade like breathing."""
    SEA.on(s); c = ('#8a7aff', '#ff8ad0')[i]; s.paint('gemx', 'gem', C(c), glow=.75); s.paint('crust', 'stone', C('#6a5c80'), crack=6.); boulder(s, (0, .20, -.08), (.46, .34, .34), 'crust', 6 + i, 13, 8, .22); r = np.random.default_rng(3 + i); j = s.joint('Heart', (0, .16, .05)); s.move(j, 4.5, None, big=[1, 1.05, 1.0, .97])
    for k in range(13):
        a = k * 2.4; q = .25 * math.sqrt((k + .4) / 13); b = np.array([math.cos(a) * q * 1.25, .24 + math.sin(a) * q * .85, .10]); d = np.array([math.cos(a) * q * 1.3, .30 + math.sin(a) * q * 1.2, .72]); d /= np.linalg.norm(d); L = r.uniform(.20, .42) * (1.15 - q * 1.6); w = r.uniform(.032, .055); s.tube([b - d * .10, b + d * L * .72, b + d * L], [w, w * .92, .001], 'gemx', n=6, crease=20, bone=j)
    s.fx('halo', (0, .32, .35), size=1.6, alpha=.30, life=4.5, b=.12, colour=c); s.fx('sparkle', (0, .34, .34), n=5, spread=.28, rise=.20, colour='#ffffff')


@prop('Hall', n=4)
def Glowcaps(s, i):
    """Toadstools that make their own light. They bob; the smallest is always last."""
    SEA.on(s); s.paint('cap', 'glow', C('#ffffff'), slot='Glow', hot=C(1, 1, 1), cool=C(.62, .60, .78), glow=.8); s.paint('stalk', 'cloth', C('#e8e0f0'), folds=3); L = (((0, 0, .34, .15), (.17, .09, .22, .10), (-.15, .07, .17, .085), (.04, -.16, .13, .065)), ((0, 0, .52, .13), (.13, -.06, .36, .095), (-.12, .05, .25, .08)), ((0, 0, .20, .20), (.24, .06, .13, .11), (-.20, .12, .10, .09), (.07, .22, .08, .06), (-.09, -.18, .11, .08)), ((0, 0, .44, .10), (.10, .10, .32, .08), (-.11, .06, .28, .075), (-.02, -.13, .20, .06), (.17, -.05, .15, .05)))[i]
    for k, (x, z, h, r) in enumerate(L):
        j = s.joint('Cap%d' % k, (x, 0, z)); s.move(j, 3.4 + .4 * k, None, k * .7, rz=[0, 5, 0, -5], rx=[4, 0, -4, 0], tall=[1, 1.03, 1, .98]); s.lean(j, 1.8, -14)
        with s.at((x, 0, z), bone=j):
            s.tube(bend([(0, 0, 0), (.02 * (k % 2 * 2 - 1), h * .5, .01), (0, h, 0)], 4), [(0, r * .30), (.5, r * .19), (1, r * .22)], 'stalk', n=7, crease=80); turned(s, [(r * .16, h - r * .02), (r * .86, h - r * .14), (r, h - r * .04), (r * .93, h + r * .20), (r * .66, h + r * .48), (r * .30, h + r * .64), (0, h + r * .68)], 'cap', n=13, crease=75)
    s.fx('fireflies', (0, L[0][2], 0), n=3, spread=.3, rise=.18, size=.05, colour='Glow')


@prop('Hall', n=2)
def TideUrn(s, i):
    """A jar off a wreck, barnacles and all. Somebody has moved in."""
    SEA.on(s); s.paint('pot', 'glaze', C(('#c8744a', '#3a7a8a')[i]), motif='waves', motif_size=.13, around=7, motif_color=('#f0b088', '#8ad0d0')[i]); r, h = (.24, .20)[i], (.66, .50)[i]; pot(s, 'urn', r, h, 'pot', soil=False, handles='pot'); s.lathe([(r * .60, h * .88), (0, h * .88)], 'night', n=14); r_ = np.random.default_rng(i); [ball(s, (math.sin(a) * r * .93, y, math.cos(a) * r * .93), q, 'trim', n=6, k=4) for a, y, q in ((r_.uniform(0, 6), h * r_.uniform(.5, .72), r_.uniform(.012, .022)) for _ in range(9))]; b = s.joint('Hermit', (0, h * .80, 0)); s.move(b, 6., None, y=[-.03, .015, .0, -.02], ry=[0, 14, -10, 6]); s.paint('crab', 'glaze', C('#f07a50'))
    with s.at((0, h * .86, 0), bone=b):
        ball(s, (0, .02, 0), (r * .46, .10, r * .44), 'crab', n=12, k=7); [s.tube([(q * r * .22, .08, r * .26), (q * r * .26, .15, r * .34)], .014, 'crab', n=5) for q in (-1, 1)]; eyes(s, (0, .165, r * .34), r * .52, .028, '#3a2a20', 'crab', look='Eye', parent='Hermit', every=3.3)
        for q in (-1, 1):
            c = s.joint('Pinch%d' % (q > 0), (q * r * .4, .03, r * .3), 'Hermit'); s.move(c, 4 + q, .8, rx=[0, -22, 0, -16, 0]); s.tube(bend([(q * r * .34, .02, r * .22), (q * r * .78, .06, r * .52), (q * r * .66, .10, r * .84)], 4), [.020, .018, .016, .016, .015], 'crab', n=6, bone=c); ball(s, (q * r * .64, .115, r * .90), (.036, .030, .044), 'crab', n=8, k=5, bone=c)
    s.fx('bubbles', (0, h * 1.1, 0), n=2, size=.045)
