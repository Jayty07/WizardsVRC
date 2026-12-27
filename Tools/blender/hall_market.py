"""The two markets: the potion maker's, and the sweets, toys and small creatures over the way (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop

BREW = Wear(wood='#6f4a3a', dark='#33262e', cloth='#5a3a8a', cloth2='#8ad04a', trim='#d8f0a0', metal='#d8a84a', motif='moth', motif_size=.17, motif_color='#b090f0', glow='#b0ff70', accent='#3a9a8a', leaf='#5a9a3a', paint='#e8e0c8', stone='#a8a0b0')
FAIR = Wear(wood='#c07a4a', dark='#6a3a4a', cloth='#e84a7a', cloth2='#ffd04a', trim='#fff4e0', metal='#ffcf5a', motif='star', motif_size=.15, motif_color='#ffc8dc', glow='#ffd8b0', accent='#4ab0e8', leaf='#6fc04a', paint='#fff4e8')


@prop('Hall', n=3, solid=.85)
def GrinCauldron(s, i):
    """A cauldron with a face, who's tasted it already. The spoon does the stirring."""
    BREW.on(s); c = ('#8aff5a', '#ff7ab8', '#6ad0ff')[i]; s.paint('brew', 'glow', C(c), hot=lt(c, .6), cool=dk(c, .6), glow=.7); k = (1.0, .82, 1.12)[i]
    with s.at((0, 0, 0), scale=k):
        [leg(s, (math.sin(a) * .22, .20, math.cos(a) * .22), (math.sin(a) * .30, 0, math.cos(a) * .30), .040, style='ball', mat='iron', foot_mat='iron') for a in np.linspace(0, TAU, 4)[:-1] + .5]; j = s.joint('Pot', (0, .12, 0)); s.move(j, 2.8, None, tall=[1, 1.03, 1, .975], rz=[0, 1.5, 0, -1.5]); turned(s, [(.10, .10), (.28, .15), (.40, .30), (.41, .44), (.35, .58), (.33, .62), (.40, .67), (.41, .70), (.36, .70), (.31, .62), (.30, .60)], 'iron', n=22, cap1=False, bone=j); s.lathe([(.325, .625), (0, .64)], 'brew', n=20, cap0=False, bone=j); [s.ringtube((q * .40, .50, 0), .065, .014, 'gold', n=12, k=5, rot=(0, 0, 0), crease=80, bone=j) for q in (-1, 1)]
        with s.at((0, .40, 0), bone=j):
            eyes(s, (0, .07, .385), .24, .058, ('#58c030', '#e04a90', '#3a90e0')[i], 'iron', parent='Pot', every=3.7 + .5 * i); [s.tube([(q * .06, .150, .362), (q * .13, .175, .340), (q * .20, .145, .306)], [.016, .020, .014], 'iron', n=5) for q in (-1, 1)]; s.tube(bend([(-.17, -.03, .368), (-.09, -.10, .390), (0, -.12, .398), (.09, -.10, .390), (.17, -.03, .368)], 8), [(0, .012), (.5, .020), (1, .012)], 'ink', n=6, crease=80); [s.box((x, -.088 - .02 * (x == .05), .408), (.032, .030, .010), 'wax') for x in (-.05, .05)]
        p = s.joint('Spoon', (0, .60, 0), 'Pot', (0, 0, 0)); spin(s, p, 4.2, 'ry', -1); s.tube([(.02, .56, 0), (.13, .72, .0), (.27, 1.02, .0)], [.022, .016, .020], 'woodt', n=7, bone=p); ball(s, (.28, 1.032, 0), .034, 'woodt', n=8, k=6, bone=p)
    s.fx('bubbles', (0, .66 * k, 0), n=6, spread=.24, rise=.5, size=.10, colour=c); s.fx('steam', (0, .7 * k, 0), n=4, spread=.20, rise=.8, size=.28, colour=lt(c, .3)); s.fx('halo', (0, .75 * k, 0), size=1.4, alpha=.36, colour=c); s.fx('sparks', (0, .05, 0), n=4, spread=.2, rise=.2, colour=c)


@prop('Hall', solid=.9)
def PotionCase(s):
    """Shelves of potions, every one of them up to something."""
    BREW.on(s); w, h, d = 1.40, 2.05, .40; Y = carcass(s, w, h, d, 5, 'wood', 'dark', top=None); r = np.random.default_rng(12); cs = ('#ff5a7a', '#5ad0ff', '#8aff5a', '#ffc83a', '#b07aff', '#ff8a3a'); [s.paint('p%d' % k, 'glow', C(c), hot=lt(c, .6), cool=dk(c, .7), glow=.5) for k, c in enumerate(cs)]
    for k, (y, g) in enumerate(Y):
        x = -w * .43; n = 0
        while x < w * .42:
            kind = ('round', 'cone', 'tall', 'jar', 'drop')[int(r.integers(5))]; q = r.uniform(.045, .080); q = min(q, (w * .46 - x) / 2)
            if q < .035:
                break
            b = min(g * .74, q * r.uniform(2.6, 4.0)); m = 'p%d' % int(r.integers(6)); z = r.uniform(-.03, .05); j = None
            if (k * 5 + n) % 4 == 0:
                j = s.joint('B%d_%d' % (k, n), (x + q, y, z)); rattle(s, j, r.uniform(3, 6.5), .8, 5, 0)
            bottle(s, (x + q, y, z), kind, q, b, m, bone=j); (k * 3 + n) % 5 == 1 and s.fx('bubbles', (x + q, y + b, z + .02), n=2, spread=.02, rise=.14, size=.035, colour=cs[int(m[1])]); x += q * 2 + r.uniform(.02, .05); n += 1
    layers(s, mirror([(0, 0), (.62, 0), (.60, .14), (.34, .17), (.20, .36), (.08, .40), (0, .34)]), [(.012, -.03), (0, -.016), (0, .016), (.012, .03)], 'woodx', (0, h + .04, .08)); s.stamp('moon', (0, h + .18, .112), .20, '#d8f0a0', relief=.5); s.fx('halo', (0, 1.1, .2), size=1.9, alpha=.20, colour='#c0ff90'); s.fx('sparkle', (0, 1.1, .22), n=5, spread=.6, rise=.8, colour='#e0ffb0')


@prop('Hall', solid=.6)
def BroomRack(s):
    """A rack of brooms, pawing the ground."""
    BREW.on(s); w = 1.15; [block(s, (q * w / 2, .52, 0), (.07, 1.04, .09), 'darky', .014) for q in (-1, 1)]; [block(s, (q * w / 2, .03, 0), (.10, .06, .46), 'darkz', .014) for q in (-1, 1)]; block(s, (0, .16, 0), (w, .05, .12), 'woodx', .010); [block(s, (0, 1.0, z), (w, .06, .035), 'woodx', .010) for z in (-.055, .055)]; [ball(s, (q * w / 2, 1.07, 0), .045, 'gold', n=9, k=6) for q in (-1, 1)]
    for k in range(4):
        x = (k - 1.5) * .26; s.tube([(x, 1.0, -.06), (x, 1.0, .078)], .010, 'gold', n=6); ball(s, (x, 1.0, .080), .016, 'gold', n=7, k=5); j = s.joint('Broom%d' % k, (x, 1.0, 0)); s.move(j, 3.6 + .6 * k, 1.1, k, rx=[0, 5, -4, 5, -2, 0], rz=[0, 2, -2, 0, 0, 0]); c = ('cloth2', 'accent', 'red', 'gold')[k]; cane(s, [(x, .56, 0), (x + .010 * (-1) ** k, 1.0, 0), (x - .012, 1.62 + .06 * (k % 2), .02)], [(0, .020), (1, .015)], ('woody', 'palex', 'darky', 'woody')[k], 6, 7, bone=j); s.tube([(x, .62, 0), (x, .52, 0), (x, .34, 0), (x + .01, .20, .01)], [.030, .062, .086, .070], 'straw', n=10, crease=70, bone=j); [s.belt((x, y, 0), q, q, .022, .006, c, n=10, bone=j) for y, q in ((.585, .042), (.545, .055))]; [s.tube([(x + math.sin(a) * .05, .25, math.cos(a) * .05), (x + math.sin(a) * .10, .196, math.cos(a) * .10)], [.014, .003], 'straw', n=4, bone=j) for a in np.linspace(0, TAU, 6)[:-1]]
    s.fx('dust', (0, .25, .05), n=6, spread=.5, rise=.10); s.fx('sparkle', (0, 1.3, .05), n=2, spread=.45, rise=.3)


@prop('Hall', solid=.7)
def HerbRail(s):
    """Herbs hung up to dry, and one that hasn't finished talking."""
    BREW.on(s); w = 1.30; [cane(s, [(q * w / 2, 0, .16), (q * w / 2, .9, .03), (q * w / 2, 1.66, 0)], .026, 'woody', 5, 7) for q in (-1, 1)]; [cane(s, [(q * w / 2, 0, -.16), (q * w / 2, .9, -.03), (q * w / 2, 1.62, 0)], .024, 'woody', 5, 7) for q in (-1, 1)]; s.tube([(-w / 2 - .08, 1.64, 0), (w / 2 + .08, 1.64, 0)], .024, 'palex', n=8); s.tube([(-w / 2, .30, 0), (w / 2, .30, 0)], .016, 'palex', n=6); [s.tube([(q * w / 2, .30, -.12), (q * w / 2, .30, .12)], .014, 'palex', n=5) for q in (-1, 1)]; block(s, (0, .33, 0), (w - .04, .025, .24), 'plank', .005)
    for k in range(6):
        x = (k - 2.5) * .205; j = s.joint('Bunch%d' % k, (x, 1.64, 0)); s.move(j, 3.4 + .33 * k, None, k * .8, rz=[0, 6, 0, -6], rx=[4, 0, -4, 0]); s.ringtube((x, 1.62, 0), .030, .006, 'rope', n=10, k=4, rot=(0, 90, 0), bone=j); L = (.44, .36, .50, .40, .46, .36)[k]; s.tube([(x, 1.60, 0), (x, 1.52, 0)], [.012, .026], 'stem', n=7, bone=j); s.belt((x, 1.545, 0), .024, .024, .025, .006, 'red', n=8, bone=j); m = ('leaf', 'cloth', 'leafy', 'petal', 'leaf', 'cloth2')[k]
        for a in range(6):
            q = a * TAU / 6 + k; e = np.array([x + math.sin(q) * L * .30, 1.53 - L, math.cos(q) * L * .26]); blade(s, (x + math.sin(q) * .012, 1.54, math.cos(q) * .012), e, .13, m, -.10, j, n=3); k in (1, 3, 5) and ball(s, e + np.array([0, .02, 0]), .028, ('accent', 'gold', 'cloth')[k // 2], n=7, k=5, bone=j)
    pot(s, 'belly', .10, .15, 'clay', (-.40, .34, 0), 12); tuft(s, (-.40, .47, 0), 6, .16, .06, 'leaf', .7, .2, 3); bottle(s, (.10, .34, .02), 'jar', .07, .17, 'glass'); ball(s, (.10, .40, .02), (.074, .055, .074), 'leaf', n=11, k=5); books(s, (.42, .34, 0), 2, 5, .16, .20); s.fx('leaves', (0, 1.2, .05), n=4, spread=.55, rise=.8); s.fx('dust', (0, 1.2, .1), n=4, colour='#d8ffb0')


@prop('Hall', solid=.88)
def SeerTable(s):
    """A crystal ball on a fringed cloth. It's cloudy; it always is; now and then there's an eye in it."""
    BREW.on(s); s.paint('orb', 'glass', C('#b8a0ff'), glow=.55); n = 24; R = lambda y, r, f=0: [(math.sin(TAU * k / n) * (r + f * math.cos(TAU * k / n * 6)), y, math.cos(TAU * k / n) * (r + f * math.cos(TAU * k / n * 6))) for k in range(n)]; s.rings([R(.02, .52, .06), R(.35, .47, .045), R(.66, .50, .015), R(.74, .52), R(.76, .50)], 'cloth', crease=80); [s.tube([(math.sin(TAU * k / 24) * (.512 + .05 * math.cos(TAU * k / 24 * 6)), .06, math.cos(TAU * k / 24) * (.512 + .05 * math.cos(TAU * k / 24 * 6))), (math.sin(TAU * k / 24) * (.55 + .05 * math.cos(TAU * k / 24 * 6)), .005, math.cos(TAU * k / 24) * (.55 + .05 * math.cos(TAU * k / 24 * 6)))], [.010, .016], 'trim', n=4) for k in range(24)]; turned(s, [(.17, .755), (.18, .775), (.12, .80), (.10, .84), (.135, .87)], 'gold', n=16); [leg(s, (math.sin(a) * .10, .84, math.cos(a) * .10), (math.sin(a) * .19, .76, math.cos(a) * .19), .018, style='claw', mat='gold', foot_mat='gold') for a in np.linspace(0, TAU, 4)[:-1]]; j = s.joint('Orb', (0, .88, 0)); breathe(s, j, 5.0, .02); ball(s, (0, 1.03, 0), .185, 'orb', n=18, k=11, bone=j); s.fx('swirl', (0, 1.03, .10), 'Orb', size=.30, colour='#c8a8ff', alpha=.9); s.fx('eyes', (0, 1.03, .16), 'Orb', size=.13, life=6.5, near=2.4); s.fx('halo', (0, 1.03, 0), size=1.5, alpha=.40, colour='#a888ff'); s.fx('runes', (0, 1.06, 0), n=6, spread=.36, colour='#c8b0ff')
    [board(s, [(-.05, -.08), (.05, -.08), (.05, .08), (-.05, .08)], .006, m, (x, .764, z), (90, 0, a), .001) for x, z, a, m in ((-.30, .22, 20, 'accent'), (-.18, .33, -8, 'blank'), (.26, .28, -30, 'red'))]; candle(s, (.34, .76, -.12), .16, .020, 'gold'); candle(s, (-.36, .76, -.10), .10, .022, 'gold', halo=0); s.fx('moths', (0, 1.4, 0), n=2, spread=.4)


@prop('Hall', solid=.88)
def GiantMortar(s):
    """A pestle and mortar as high as your waist, still at it."""
    BREW.on(s); turned(s, [(.24, 0), (.26, .04), (.18, .09), (.15, .14), (.26, .22), (.38, .40), (.42, .58), (.44, .66), (.43, .69), (.37, .68), (.34, .56), (.20, .42), (0, .40)], 'stone', n=24); s.lathe([(.33, .55), (0, .585)], 'cloth2', n=18, cap0=False); [s.stamp('leaf', (math.sin(a) * .40, .50, math.cos(a) * .40), .16, '#7a9a5a', (math.sin(a), -.2, math.cos(a)), relief=.4) for a in np.linspace(0, TAU, 7)[:-1]]; j = s.joint('Pestle', (0, .50, 0)); s.move(j, 2.4, None, rx=[13, 0, -13, 0], rz=[0, 13, 0, -13]); s.tube([(0, .50, 0), (0, .62, 0), (0, .95, 0), (0, 1.16, 0), (0, 1.22, 0)], [.075, .060, .042, .056, .030], 'paint', n=11, crease=70, bone=j); s.fx('dust', (0, .70, 0), n=6, spread=.3, rise=.2, colour='#b0ff80', size=.035); s.fx('sparkle', (0, .72, 0), n=4, spread=.26, rise=.12, colour='#d0ff90')


@prop('Hall', solid=.88)
def SweetRack(s):
    """Penny sweets in jars, tilted to tempt you. The lids go up by themselves when you're near."""
    FAIR.on(s); w = 1.30; cs = ('#ff5a7a', '#ffd04a', '#5ad0a0', '#6ab0ff', '#c88aff', '#ff9a4a'); [s.paint('sw%d' % k, 'glaze', C(c)) for k, c in enumerate(cs)]; [board(s, [(-.32, 0), (.30, 0), (.30, .34), (.10, .34), (.10, .72), (-.12, .72), (-.12, 1.10), (-.32, 1.10)], .045, 'woody', (q * w / 2, 0, 0), (0, -90, 0), .010) for q in (-1, 1)]; [block(s, (0, y, z), (w, .035, .24), 'woodx', .008) for y, z in ((.32, .19), (.70, -.02), (1.08, -.21))]; [block(s, (0, y, z), (w, .05, .02), 'accent', .005) for y, z in ((.35, .305), (.73, .095), (1.11, -.095))]; block(s, (0, .55, -.30), (w - .04, 1.06, .02), 'planky', .003)
    n = 0
    for y, z in ((.337, .18), (.717, -.03), (1.097, -.21)):
        for k in range(4):
            x = (k - 1.5) * .30; s.paint('jar%d' % n, 'glaze', C('#ffffff')); sweets(s, 'jar%d' % n, (cs[n * 5 % 6], lt(cs[n * 5 % 6], .45), '#fff6ec'), .046, seed=n); turned(s, [(.09, 0), (.105, .02), (.11, .14)], 'jar%d' % n, (x, y, z), n=14); turned(s, [(.108, .135), (.08, .18), (.082, .20)], 'glass', (x, y, z), n=14); j = s.joint('Lid%d' % n, (x - .08, y + .20, z)); s.move(j, 5 + .3 * n, .7, n, rz=[0, 9, 3, 7, 0]); s.move(j, 3., None, n * .2, near=1.8, rz=[26, 32, 27, 31]); turned(s, [(.088, .19), (.095, .20), (.092, .222), (.03, .235), (.026, .25), (.034, .265), (.012, .28)], 'gold', (x, y, z), n=14, bone=j); n += 1
    s.fx('sparkle', (0, .8, .2), n=5, spread=.55, rise=.4); s.fx('stars', (0, 1.3, 0), n=2, near=2.2, spread=.5)


@prop('Hall', solid=.5)
def LollyLamp(s):
    """A lollipop with a light in it, going round and round."""
    FAIR.on(s); s.paint('lolly', 'glow', C('#ff7aa8'), hot=C('#fff0f4'), cool=C('#e83a7a'), glow=.5); s.paint('lollyw', 'glow', C('#fff0e0'), hot=C('#ffffff'), glow=.55); turned(s, [(.19, 0), (.20, .03), (.17, .07), (.05, .09)], 'cloth', n=18); [ball(s, (math.sin(a) * .15, .075, math.cos(a) * .15), .024, ('gold', 'accent', 'trim')[k % 3], n=7, k=5) for k, a in enumerate(np.linspace(0, TAU, 10)[:-1])]; s.tube([(0, .05, 0), (0, 1.52, 0)], .024, 'white', n=9); j = s.joint('Turn', (0, 1.66, 0)); s.move(j, 7.0, None, rz=lambda u: -360 * u)
    with s.at((0, 1.66, 0), bone=j):
        layers(s, oval(.27, .27, 26), [(.05, -.055), (.012, -.035), (0, 0), (.012, .035), (.05, .055)], 'lolly', crease=80, crown=.012, sink=-.012)
        for q in (-1, 1):
            for m in range(5):
                a = [TAU * m / 5 + t * 2.4 for t in np.linspace(0, 1, 9)]; s.tube([(math.cos(b) * .245 * t * 1.0, math.sin(b) * .245 * t, q * (.066 - .018 * t ** 3)) for b, t in zip(a, np.linspace(.04, 1, 9))], [(0, .006), (.6, .020), (1, .016)], 'lollyw', n=5, crease=80, flat=(1, .8))
    with s.at((0, 1.38, .03)):
        [layers(s, sized(loop([(0, 0), (.6, .55), (1, .5), (1, -.5), (.6, -.55)], 2), q * .15, .085), [(.006, -.015), (0, 0), (.006, .015)], 'cloth2', crown=.012, crease=70) for q in (-1, 1)]; ball(s, (0, 0, 0), .028, 'cloth2', n=8, k=5)
    lit(s, (0, 1.66, 0), 2.0, alpha=.40, colour='#ffb0cc'); s.fx('glints', (0, 1.66, 0), n=5, spread=.25, rise=.4, colour='#ffd0e0')


@prop('Hall', n=2, solid=.88)
def PetCrate(s, i):
    """A crate with airholes, and somebody making use of them."""
    FAIR.on(s); w, h, d = (.72, .58, .56) if i == 0 else (.56, .74, .54); c = ('#8ad07a', '#c89ae8')[i]; fur(s, 'beast', c, freq=16.); s.paint('dim', 'plain', C('#1c1420')); [block(s, (x * (w / 2 - .02), h / 2, z * (d / 2 - .02)), (.055, h, .055), 'darky', .008) for x in (-1, 1) for z in (-1, 1)]; block(s, (0, .03, 0), (w - .02, .06, d - .02), 'plank', .004); [block(s, (0, y, z * (d / 2 - .012)), (w - .02, .055, .022), 'woodx', .006) for y in ((.10, .28, .50) if i == 0 else (.10, .30, .48, .66)) for z in (-1, 1)]; [block(s, (x * (w / 2 - .012), y, 0), (.022, .055, d - .02), 'woodz', .006) for y in ((.10, .28, .50) if i == 0 else (.10, .30, .48, .66)) for x in (-1, 1)]; block(s, (0, h / 2, 0), (w - .10, h - .10, d - .12), 'dim', .02); L = s.joint('Lid', (0, h, -d / 2)); s.move(L, 4.6 + i, 1.2, rx=[0, -13, -5, -15, -2, 0]); block(s, (0, h + .018, 0), (w + .03, .04, d + .03), 'plank', .008, bone=L); s.stamp('paw', (0, h + .04, 0), .22, '#fff0d8', (0, 1, 0), (0, 0, -1), deep=.03, relief=.2)
    e = s.joint('Beast', (0, h * .3, 0)); s.move(e, 5.2, 1.6, x=[0, .05, -.04, .03, 0], ry=[0, 0, 0, 0]); y = (.19, .39)[i]
    with s.at((0, y, d / 2 - .075), bone=e):
        ball(s, (0, 0, 0), (.115, .070, .055), 'beast', n=12, k=7); eyes(s, (0, .010, .040), .10, .034, ('#e8a030', '#50c0a0')[i], 'beast', parent='Beast', every=3.1 + i)
    for k, q in enumerate((-1, 1)):
        p = s.joint('Paw%d' % k, (q * w * .28, (.31, .51)[i], d / 2)); s.move(p, 5.2, 1.6, k * .5, rx=[0, 14, 0, 10, 0]); ball(s, (q * w * .28, (.32, .52)[i], d / 2 + .012), (.040, .030, .034), 'beast', n=9, k=5, bone=p); [s.tube([(q * w * .28 + t, (.318, .518)[i], d / 2 + .036), (q * w * .28 + t, (.296, .496)[i], d / 2 + .046)], [.010, .003], 'wax', n=4, bone=p) for t in (-.020, 0, .020)]
    t = s.joint('Tail', (w * .30, (.40, .58)[i], -d / 2 + .02)); wag(s, t, 'rz', 20, .9); s.tube(bend([(w * .30, (.40, .58)[i], -d / 2 + .08), (w * .34, (.46, .64)[i], -d / 2 - .10), (w * .46, (.62, .80)[i], -d / 2 - .13)], 5), [(0, .034), (.7, .030), (1, .008)], 'beast', n=7, bone=t); s.fx('what' if i else 'bang', (0, h + .1, .1), size=.13); s.fx('hearts', (0, h * .6, d / 2), n=2, near=1.8, size=.08)


@prop('Hall', solid=.7)
def ParrotCage(s):
    """A cage with its door open. The parrot stays for the conversation."""
    FAIR.on(s); s.paint('beak', 'glaze', C('#3a3040')); s.paint('coat0', 'fur', C('#e8463a'), freq=20.); s.paint('quillp', 'leaf', C('#2f7ad8'), color2=C('#ffd04a'), veins=False); [leg(s, (0, .30, 0), (math.sin(a) * .30, 0, math.cos(a) * .30), .024, style='scroll', mat='gold', foot_mat='gold') for a in np.linspace(0, TAU, 4)[:-1] + .3]; s.tube([(0, .24, 0), (0, .86, 0)], .022, 'gold', n=8); turned(s, [(.05, .82), (.12, .86), (.30, .88), (.315, .90), (.315, .94), (.29, .95)], 'gold', n=22); n = 14
    for k in range(n):
        a = TAU * k / n
        if k in (1,):
            continue
        s.tube(bend([(math.sin(a) * .30, .93, math.cos(a) * .30), (math.sin(a) * .315, 1.25, math.cos(a) * .315), (math.sin(a) * .25, 1.55, math.cos(a) * .25), (math.sin(a) * .08, 1.70, math.cos(a) * .08), (0, 1.72, 0)], 8), .007, 'gold', n=4, crease=80)
    [s.ringtube((0, y, 0), q, .009, 'gold', n=22, k=4, rot=(90, 0, 0), crease=80) for y, q in ((1.25, .315), (1.52, .262))]; turned(s, [(.05, 1.70), (.06, 1.73), (.02, 1.76), (.018, 1.79)], 'gold', n=10); s.ringtube((0, 1.83, 0), .040, .009, 'gold', n=12, k=4, crease=80); j = s.joint('Swing', (0, 1.71, 0)); s.move(j, 2.6, None, rx=[0, 11, 0, -11]); [s.tube([(q * .10, 1.68, 0), (q * .10, 1.16, 0)], .004, 'gold', n=4, bone=j) for q in (-1, 1)]; s.tube([(-.10, 1.68, 0), (.10, 1.68, 0)], .006, 'gold', n=4, bone=j); s.tube([(0, 1.67, 0), (0, 1.73, 0)], .010, 'gold', n=5, bone=j); s.tube([(-.125, 1.16, 0), (.125, 1.16, 0)], .012, 'palex', n=6, bone=j); bird(s, (0, 1.170, 0), .092, 'coat0', belly='cloth2', quill='quillp', name='Polly', parent='Swing', crest='quillp', hooked=True, tail=1.7); s.fx('feathers', (0, 1.2, 0), n=2, spread=.3, rise=.5, colour='#ff6a5a'); s.fx('notes', (0, 1.75, .1), n=2, near=2.6); turned(s, [(.03, .945), (.05, .95), (.055, .99), (.045, .99)], 'accent', (.18, 0, .10), n=10)


@prop('Hall', solid=.7)
def GumMachine(s):
    """A gumball machine: the balls go round, and one drops when you walk by."""
    FAIR.on(s); cs = ('#ff4a6a', '#ffd04a', '#4ac07a', '#4aa0ff', '#c87aff', '#ffffff'); [s.paint('g%d' % k, 'glaze', C(c)) for k, c in enumerate(cs)]; s.paint('machine', 'glaze', C('#e8304a')); turned(s, [(.22, 0), (.23, .03), (.12, .08), (.07, .14), (.06, .50), (.10, .56), (.20, .60), (.24, .64), (.235, .86), (.21, .90), (.19, .92)], 'machine', n=20); [s.belt((0, y, 0), q, q, .024, .010, 'gold', n=20) for y, q in ((.655, .238), (.87, .232))]; j = s.joint('Turn', (0, 1.1, 0)); spin(s, j, 18.); s.paint('gums', 'glaze', C('#dceefa')); sweets(s, 'gums', cs, .085, 1.24); ball(s, (0, 1.13, 0), .265, 'gums', n=22, k=13, bone=j)
    turned(s, [(.16, 1.36), (.17, 1.38), (.13, 1.42), (.04, 1.45), (.045, 1.48), (.02, 1.50)], 'machine', n=16); k = s.joint('Knob', (0, .78, .24)); s.move(k, 5.0, 1.0, rz=[0, 90, 180]); block(s, (0, .78, .245), (.11, .028, .020), 'gold', .005, bone=k); ball(s, (0, .78, .238), .034, 'gold', n=9, k=5); block(s, (0, .68, .245), (.12, .055, .07), 'gold', .008); s.fx('sparkle', (0, 1.2, .2), n=4, spread=.22, rise=.22); s.fx('pops', (0, .70, .31), n=1, near=1.8, size=.12); s.fx('halo', (0, 1.13, 0), size=1.1, alpha=.22, colour='Glow')


@prop('Hall', solid=.7)
def NutSoldier(s):
    """A nutcracker of the guard, a head taller than he need be. He salutes everybody, to be on the safe side."""
    FAIR.on(s); s.paint('tunic', 'glaze', C('#d8304a')); s.paint('face', 'glaze', C('#ffe0c0')); s.paint('beardw', 'fur', C('#fffaf0'), freq=18.); block(s, (0, .05, 0), (.52, .10, .40), 'accent', .014); [s.tube([(q * .085, .10, 0), (q * .085, .55, 0)], [.070, .066], 'white', n=10) for q in (-1, 1)]; [s.tube([(q * .085, .10, .015), (q * .085, .32, 0)], [.078, .074], 'ink', n=10) for q in (-1, 1)]; [ball(s, (q * .085, .125, .06), (.070, .035, .10), 'ink', n=9, k=5) for q in (-1, 1)]; j = s.joint('Body', (0, .52, 0)); s.move(j, 6.4, 1.6, rx=[0, -2, 3, 0, 0], ry=[0, 4, -4, 0, 0])
    with s.at((0, 0, 0), bone=j):
        s.rings([s.ring((0, y, 0), a, b, 16, power=2.6) for y, a, b in ((.52, .17, .13), (.60, .185, .14), (.90, .215, .15), (.98, .20, .13), (1.02, .10, .09))], 'tunic', crease=60); s.belt((0, .62, 0), .190, .146, .045, .012, 'white', n=16, power=2.6); block(s, (0, .62, .160), (.06, .05, .014), 'gold', .004); [ball(s, (q * .06, y, .146), .015, 'gold', n=7, k=4) for q in (-1, 1) for y in (.72, .80, .88)]; [s.box((0, y, .148), (.12, .012, .008), 'gold') for y in (.72, .80, .88)]; [(ball(s, (q * .22, .97, 0), (.072, .030, .072), 'gold', n=10, k=5), [s.tube([(q * .22 + math.sin(a) * .066, .965, math.cos(a) * .066), (q * .22 + math.sin(a) * .070, .915, math.cos(a) * .070)], [.008, .011], 'gold', n=4) for a in np.linspace(0, TAU, 9)[:-1]]) for q in (-1, 1)]
        s.tube([(-.225, .95, 0), (-.27, .78, .02), (-.24, .60, .06)], [.050, .046, .038], 'tunic', n=9); ball(s, (-.235, .57, .07), .040, 'white', n=9, k=6)
    a = s.joint('Arm', (.22, .95, 0), 'Body'); s.move(a, 6.4, 1.9, .2, rx=[0, -84, -128, -124, -126, -60, 0], rz=[0, 6, 26, 24, 25, 8, 0]); s.move(a, 2.2, 1.6, near=2.8, rx=[0, -120, -126, -124, -126, 0], rz=[0, 22, 26, 24, 25, 0]); s.tube([(.225, .95, 0), (.27, .78, .02), (.25, .62, .05)], [.050, .046, .038], 'tunic', n=9, bone=a); ball(s, (.248, .585, .06), .040, 'white', n=9, k=6, bone=a); h = s.joint('Head', (0, 1.03, 0), 'Body'); s.look(h, 4.0, 40, 6); s.move(h, 6.4, 1.6, rx=[0, -4, 5, 0, 0])
    with s.at((0, 0, 0), bone=h):
        s.tube([(0, 1.0, 0), (0, 1.08, 0)], .07, 'face', n=9); s.rings([s.ring((0, y, 0), a_, b_, 14, power=2.8) for y, a_, b_ in ((1.06, .105, .10), (1.10, .125, .115), (1.28, .125, .115), (1.32, .11, .10))], 'face', crease=60); eyes(s, (0, 1.235, .100), .11, .027, '#3a80d0', 'face', parent='Head', every=4.2); [s.tube([(q * .03, 1.285, .118), (q * .085, 1.29, .105)], .010, 'beardw', n=5) for q in (-1, 1)]; ball(s, (0, 1.205, .125), (.022, .026, .022), 'cloth', n=8, k=5); [ball(s, (q * .080, 1.185, .100), .022, 'cloth', n=7, k=5) for q in (-1, 1)]; [s.tube(bend([(0, 1.172, .125), (q * .06, 1.162, .128), (q * .115, 1.195, .105)], 4), [(0, .016), (1, .006)], 'beardw', n=6, crease=80) for q in (-1, 1)]; [s.box((x, 1.150, .118), (.018, .024, .010), 'white') for x in (-.030, -.010, .010, .030)]; s.rings([s.ring((0, y, 0), q, q, 16) for y, q in ((1.31, .128), (1.33, .135), (1.52, .145), (1.545, .13))], 'accent', crease=50); s.belt((0, 1.335, 0), .136, .136, .028, .010, 'gold', n=16); s.belt((0, 1.505, 0), .145, .145, .025, .008, 'gold', n=16); board(s, sized(star(1, .46), .046), .016, 'gold', (0, 1.43, .142), bevel=.004); s.tube([(0, 1.50, .13), (0, 1.66, .11), (.01, 1.74, .08)], [.018, .036, .010], 'tunic', n=7)
    J = s.joint('Jaw', (0, 1.14, .03), 'Head'); s.move(J, 2.4, .9, y=[0, -.030, 0, -.026, 0]); s.rings([s.ring((0, y, .058), a_, b_, 10, power=3.0) for y, a_, b_ in ((1.075, .040, .050), (1.09, .050, .062), (1.132, .050, .064))], 'face', crease=60, bone=J); s.tube([(0, 1.10, .110), (0, 1.02, .118), (0, .94, .135)], [.050, .046, .006], 'beardw', n=8, flat=(1, .5), bone=J); s.fx('crumbs', (0, 1.12, .16), 'Head', n=3, spread=.05, rise=.05, size=.03, colour='#c88a4a'); s.fx('stars', (.1, 1.6, .1), n=2, near=2.6)
