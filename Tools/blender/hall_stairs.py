"""What lives on Starfall Castle's winding stairs (family Hall): somebody on each stair tower's roof, somebody very small in the lift up the middle of it
and somebody at home under the first flight, its lamps, its boards; and what shows the way up the great tree. The stairs themselves are props_stairs.py,
where all this goes lay_starfall.py. The four towers in order: the owl's, the bee's, the snail's, the bell's."""
import math

import numpy as np

from fine import *
from hall_isles import sitter
from hall_kit import *
from props import prop

OWL = Wear(wood='#4e4c80', dark='#2a2a52', cloth='#3a46a8', cloth2='#ffe08a', trim='#e8ecff', metal='#f4d070', glow='#cfe0ff', leaf='#6a9ac0', accent='#8a7ae8', paint='#3a46a8')
BEE = Wear(wood='#8a5a2a', dark='#4a2c16', cloth='#f0a828', cloth2='#ffd84a', trim='#fff2c8', metal='#ffc840', glow='#ffd070', leaf='#6cb040', accent='#e86a2a', paint='#e89a20')
SNAIL = Wear(wood='#7a5a4a', dark='#4a3030', cloth='#e0608e', cloth2='#8fe0c8', trim='#ffe4d0', metal='#f0c060', glow='#ffc8d8', leaf='#7ac060', accent='#3ea8a0', paint='#d8547e')
BELL = Wear(wood='#5a4262', dark='#32243c', cloth='#6a4aa0', cloth2='#d8a0e8', trim='#f0e0f8', metal='#e8a850', glow='#e0a0ff', leaf='#5a8a70', accent='#3ea8a0', paint='#6a4aa0')
BOUGH = Wear(wood='#8a5c3c', dark='#4e3024', cloth='#ff9ac8', cloth2='#ffd070', trim='#ffe8d0', metal='#f0c060', glow='#ffd890', leaf='#6cc04a', accent='#c9a0ff', paint='#7a4a30')
TOWERS = OWL, BEE, SNAIL, BELL
GUESTS = (('#b8a2b0', '#ffe8e4', 'round'), ('#c88a4a', '#fff0d0', 'round'), ('#6ab850', '#e8f4b8', 'none'), ('#4a4058', '#d8c8e8', 'point'))          # who rides in each lift, and lives under each stair: a mouse, a hamster, a frog, a kitten


# ------------------------------------------------------------------ on the roofs
@prop('Hall', n=4, ground=None, dens=22)
def RoofFriend(s, i):
    """Somebody on top of each stair tower, big enough to be seen from the grass: 0 an owl on a gold perch (2 m, for the bend in a wizard's hat), 1 a bee on her sunflower, 2 the front end of a snail (his neck's at the origin; he looks along +z), 3 a bell on its beam and the bat that lives over it."""
    W = TOWERS[i]; W.on(s)
    if i == 0:
        fur(s, 'coat', '#8a7ac8', freq=9.); fur(s, 'muz', '#f4ecff', freq=9.); s.paint('beak', 'glaze', C('#f0a840')); s.paint('quill', 'leaf', C('#5a4aa0'), color2=C('#a898e8'), veins=False)
        s.tube([(0, -1.6, 0), (0, -.10, 0)], [.12, .08], 'gold', n=8); s.tube([(-.72, -.07, 0), (.72, -.07, 0)], .075, 'gold', n=8); [ball(s, (q * .74, -.07, 0), .13, 'gold', n=10, k=6) for q in (-1, 1)]
        b = bird(s, (0, 0, 0), .46, 'coat', belly='muz', beak='beak', quill='quill', name='Owl', iris='#ffc030', hooked=True); H = b + 'Head'; y = .46 * 2.02; z = .46 * .16
        for q in (-1, 1):                       # tufts
            s.tube([(q * .13, y + .12, z), (q * .24, y + .34, z - .02), (q * .34, y + .60, z - .10)], [.12, .09, .015], 'quill', n=5, bone=H)
        s.ringtube((0, .46 * 1.72, .05), .27, .075, 'cloth', n=14, k=6, rot=(90, 0, 0), bone=b); s.tube([(.14, .78, .28), (.20, .52, .42), (.17, .30, .44)], [.07, .09, .07], 'cloth', n=6, flat=(1, .4), bone=b); s.fx('stars', (0, 1.4, 0), n=3, size=.26, spread=.7, rise=.9)
    elif i == 1:
        fur(s, 'coat', '#ffc428', freq=8.); fur(s, 'band', '#4a2c1a', freq=8.); s.paint('wingc', 'glass', C('#e8f8ff'), glow=.25); b = s.joint('Bee', (0, 0, 0)); s.move(b, 3.4, None, rz=[0, 3, 0, -3], rx=[0, -3, 1, -2], tall=[1, 1.03, 1, .98]); L = [(-1.02, .60, .06), (-.90, .60, .22), (-.66, .62, .40), (-.40, .64, .47), (-.12, .66, .42), (.06, .67, .30)]
        with s.at((0, 0, 0), bone=b):
            s.rings([[(math.cos(a) * r, y + math.sin(a) * r * .94, z) for a in np.linspace(0, TAU, 14)[:-1]] for z, y, r in L], ['band', 'coat', 'band', 'coat', 'band'], crease=70); s.spike((0, .60, -1.0), (0, .56, -1.28), .06, 'ink', n=6, steps=1); ball(s, (0, .72, .30), (.38, .37, .36), 'coat', n=14, k=8)
            for q in (-1, 1):
                for k, z in enumerate((.02, .30, .50)):
                    s.tube([(q * .22, .56, z), (q * .52, .46, z + .02), (q * .56, .14, z - .05 + .10 * k), (q * .62, -.02, z + .10 * k)], [.05, .045, .04, .035], 'band', n=6)
        h = s.joint('Face', (0, .74, .58), b); s.look(h, 9, 30, 14); s.move(h, 5.2, None, rz=[0, 7, 0, -7])
        with s.at((0, 0, 0), bone=h):
            ball(s, (0, .78, .78), (.29, .28, .26), 'band', n=13, k=8); eyes(s, (0, .82, .96), .30, .105, '#3a2a1a', 'coat', name='BeeLid', parent=h, every=3.8); s.tube(bend([(-.10, .64, .985), (0, .60, 1.01), (.10, .64, .985)], 5), .014, 'trim', n=5, crease=80); [ball(s, (q * .20, .68, .93), (.06, .04, .04), 'accent', n=8, k=5) for q in (-1, 1)]
            for q in (-1, 1):
                a = s.joint('Feel%d' % (q > 0), (q * .11, 1.0, .82), h); s.move(a, 2.3 + .4 * q, None, rx=[0, 12, 0, -8], rz=[0, q * 8, 0, -q * 6]); s.tube([(q * .11, 1.0, .82), (q * .19, 1.24, .92), (q * .26, 1.32, 1.10)], [.026, .020, .018], 'band', n=5, bone=a); ball(s, (q * .26, 1.33, 1.12), .055, 'coat', n=8, k=5, bone=a)
        for q in (-1, 1):
            for k, (l, w, z, y) in enumerate(((1.15, .50, .30, 24), (.80, .38, .08, 8))):
                g = s.joint('Wing%d%d' % (k, q > 0), (q * .14, 1.02, z), b); s.move(g, 5.0 + k, 1.7, .1 * k, rz=[0] + [q * v for v in (26, -20, 26, -20, 26, -20, 24, -14)] + [0]); blade(s, (q * .10, 1.0, z), (q * (.10 + l * math.cos(math.radians(y))), 1.0 + l * math.sin(math.radians(y)) + .20, z - .35 - .3 * k), w, 'wingc', .08, g, n=4)
        s.fx('bees', (0, 1.0, 0), n=3, size=.30, spread=2.2, rise=.7)
    elif i == 2:
        s.paint('skin', 'plain', C('#ffd2ac'), brush=.18); s.paint('belly', 'plain', C('#fff0dc'), brush=.12); s.paint('blush', 'plain', C('#ff9a8a')); n = s.joint('Neck', (0, 0, -.4)); s.move(n, 9.0, None, rx=[0, 4, 0, -3], ry=[0, 10, 0, -10], rz=[0, 3, 0, -3])
        with s.at((0, 0, 0), bone=n):
            s.tube(bend([(0, -.25, -.65), (0, .10, -.05), (0, .62, .22), (0, 1.02, .42)], 6), [(0, .56), (.4, .55), (.8, .52), (1, .50)], 'skin', n=12, crease=70); ball(s, (0, 1.12, .62), (.62, .50, .66), 'skin', n=16, k=9); ball(s, (0, .96, .82), (.46, .30, .46), 'belly', n=14, k=7); s.tube(bend([(-.30, .96, 1.20), (0, .84, 1.29), (.30, .96, 1.20)], 7), .030, 'dark' if False else 'nose', n=6, crease=80); [ball(s, (q * .42, 1.02, 1.06), (.11, .08, .07), 'blush', n=9, k=5) for q in (-1, 1)]
            s.rings([[(math.cos(a) * r, y + .10 * math.sin(a) * -1 * .6, .10 + z + math.sin(a) * r * .95) for a in np.linspace(0, TAU, 17)[:-1]] for y, z, r in ((.40, .04, .60), (.52, .10, .66), (.66, .16, .60))], 'cloth', cap0=False, cap1=False, crease=70); s.tube([(.30, .50, .70), (.44, .16, .86), (.40, -.16, .84)], [.13, .16, .13], 'cloth', n=7, flat=(1, .4)); [s.tube([(q * .20, .92, 1.14), (q * .27, .78, 1.32)], [.055, .045], 'skin', n=7) for q in (-1, 1)]
        for q in (-1, 1):
            j = s.joint('Stalk%d' % (q > 0), (q * .28, 1.46, .74), n); s.move(j, 6.2 + q, None, rx=[0, 12, -6, 4], rz=[0, -q * 10, q * 4, 0]); s.tube(bend([(q * .27, 1.40, .72), (q * .36, 1.86, .84), (q * .44, 2.30, .92)], 5), [(0, .13), (1, .085)], 'skin', n=9, bone=j)
            with s.at((q * .45, 2.42, .95), bone=j):
                ball(s, (0, 0, 0), .235, 'skin', n=13, k=8); ball(s, (0, .02, .10), .205, 'eyew', n=12, k=7); ball(s, (0, .02, .235), (.10, .115, .08), 'accent', n=9, k=5); ball(s, (0, .02, .285), (.055, .070, .04), 'ink', n=8, k=4); ball(s, (.035, .06, .315), .022, 'white', n=5, k=3)
            l = s.joint('Blink%d' % (q > 0), (q * .45, 2.42, .95), j); s.move(l, 5.4, .6, .15 * (q > 0), rx=[0, 78, 78, 0]); s.rings([[(q * .45 + math.sin(b) * math.cos(a) * .250, 2.42 + math.sin(a) * .250, .95 + math.cos(b) * math.cos(a) * .250) for b in np.linspace(-1.9, 1.9, 11)] for a in (.55, .9, 1.25, 1.5)], 'skin', cap0=False, cap1=False, closed=False, orient=False, crease=80, bone=l)
    else:
        s.box((0, 2.86, 0), (3.5, .26, .30), 'woodx', bevel=.03); [s.box((q * 1.58, 2.86, 0), (.34, .38, .42), 'iron', bevel=.03) for q in (-1, 1)]; b = s.joint('Bell', (0, 2.80, 0)); s.move(b, 18.0, 8.0, rz=[0, 20, -24, 24, -22, 18, -14, 10, -6, 3, 0])
        with s.at((0, 0, 0), bone=b):
            s.box((0, 2.66, 0), (1.10, .24, .36), 'darkx', bevel=.04); [s.tube([(q * .34, 2.60, 0), (q * .16, 2.40, 0)], .06, 'iron', n=6) for q in (-1, 1)]; s.rings([s.ring((0, y, 0), r, r, 18) for y, r in ((2.46, .20), (2.40, .44), (2.22, .52), (1.86, .56), (1.52, .66), (1.30, .84), (1.18, .98), (1.10, .98), (1.14, .88), (1.36, .74), (1.60, .56))], 'gold', crease=50, cap1='darkx')
            [s.belt((0, y, 0), r, r, .07, .03, 'copper', n=18) for y, r in ((2.12, .54), (1.40, .75))]; [layers(s, sized(star(1, .5, 5), .13), [(0, -.02), (.012, .03)], 'copper', (.61 * math.sin(a), 1.72, .61 * math.cos(a)), (0, math.degrees(a), 0)) for a in np.linspace(0, TAU, 7)[:-1]]
        c = s.joint('Tongue', (0, 1.90, 0), b); s.move(c, 18.0, 8.4, rz=[0, -16, 24, -26, 24, -20, 16, -12, 8, -4, 0]); s.tube([(0, 1.95, 0), (0, 1.12, 0)], .05, 'iron', n=6, bone=c); ball(s, (0, 1.04, 0), (.15, .17, .15), 'iron', n=10, k=6, bone=c)
        fur(s, 'bat', '#5a4468', freq=9.); fur(s, 'bib', '#e8d0f0', freq=9.); j = s.joint('Bat', (1.02, 2.74, 0)); s.move(j, 6.4, None, rz=[0, 4, 0, -4], tall=[1, 1.03, 1, .98])
        with s.at((1.02, 2.74, 0), bone=j):        # hung by its toes, its wings round it
            [s.tube([(q * .07, .02, 0), (q * .07, -.12, 0)], .022, 'nose', n=5) for q in (-1, 1)]; ball(s, (0, -.34, 0), (.19, .27, .17), 'bat', n=12, k=8); [s.rings([[(q * (.05 + .20 * math.sin(a) * w), -.12 - .52 * t, .02 + .21 * math.cos(a) * w) for a in np.linspace(-.3, 2.6, 7)] for t, w in ((0, .75), (.35, 1.08), (.75, .90), (1.0, .25))], 'quilt' if False else 'cloth', closed=False, cap0=False, cap1=False, orient=False, crease=70) for q in (-1, 1)]; [s.rings([[(q * (.05 + .195 * math.sin(a) * w), -.12 - .52 * t, .02 + .205 * math.cos(a) * w) for a in np.linspace(2.6, -.3, 7)] for t, w in ((0, .75), (.35, 1.08), (.75, .90), (1.0, .25))], 'lining', closed=False, cap0=False, cap1=False, orient=False, crease=70) for q in (-1, 1)]
            ball(s, (0, -.68, .03), (.15, .14, .14), 'bat', n=12, k=7); [s.tube([(q * .08, -.78, .02), (q * .14, -.98, .0)], [.075, .008], 'bat', n=6, flat=(1, .5)) for q in (-1, 1)]; ball(s, (0, -.66, .155), (.035, .03, .02), 'nose', n=7, k=4); [ball(s, (q * .06, -.70, .150), (.028, .008, .012), 'ink', n=7, k=3) for q in (-1, 1)]
        s.fx('ring', (0, 1.5, 0), n=1, size=2.2, life=4., alpha=.35)


@prop('Hall', ground=None, dens=26)
def BatVane(s):
    """A gold bat for the wind, on the point of the bell tower's spire."""
    BELL.on(s); v = s.joint('Vane', (0, .4, 0)); s.move(v, 17.0, None, ry=[0, 35, 20, 70, 25, -30, -10, 10]); s.tube([(0, -.5, 0), (0, 1.3, 0)], [.09, .05], 'gold', n=5); ball(s, (0, .1, 0), .20, 'gold', n=8, k=5)
    w = [(.10, -.05), (.45, .30), (.80, .34), (1.18, .12), (.86, -.16), (.70, -.06), (.50, -.26), (.34, -.12), (.18, -.30)]; O = [(0, -.42)] + [(x, y) for x, y in w[::-1]] + [(.10, .16), (.15, .46), (.03, .26), (-.03, .26), (-.15, .46), (-.10, .16)] + [(-x, y) for x, y in w]; board(s, O, .09, 'gold', (0, .95, 0), bevel=0, bone=v)


# ------------------------------------------------------------------ up the middle
def _ride(u):
    """Where the lift is, u of the way through its round: a stop at every floor, up and down again."""
    K = ((0, 0), (.06, 0), (.25, 7.5), (.32, 7.5), (.51, 15), (.58, 15), (.76, 7.5), (.82, 7.5), (1, 0))
    for (a, x), (b, y) in zip(K, K[1:]):
        if u <= b:
            t = (u - a) / max(1e-9, b - a); return x + (y - x) * t * t * (3 - 2 * t)
    return 0.0


@prop('Hall', n=4, ground=None, dens=60)
def TinyLift(s, i):
    """The lift in the post of a stair tower, for people a hand high: a cage on a rope, its lamp lit, somebody in it going up to the gallery, on to the roofs and down again while you take the stairs. It stands at the tower's own foot; the rope runs from its floor to its ceiling at 18.6."""
    W = TOWERS[i]; W.on(s); c, b_, ears = GUESTS[i]; fur(s, 'coat', c); s.paint('muz', 'velvet', C(b_)); s.tube([(0, .02, 0), (0, 9.0, 0), (0, 18.62, 0)], .013, 'rope', n=5); s.ringtube((.0, 18.46, 0), .10, .03, 'gold', n=12, k=5, rot=(0, 90, 0)); s.tube([(-.10, 18.46, 0), (.10, 18.46, 0)], .025, 'iron', n=6)
    L = s.joint('Lift', (0, .60, 0)); s.move(L, 66.0, None, i * 13.0, y=_ride)
    with s.at((0, .60, 0), bone=L):
        turned(s, [(.02, -.10), (.16, -.07), (.31, -.03), (.335, 0), (.335, .03), (.31, .045), (0, .045)], 'woodx', n=12, cap0=False); s.ringtube((0, .02, 0), .335, .018, 'gold', n=14, k=5, rot=(90, 0, 0)); n = (5, 6, 6, 8)[i]
        for k in range(n):
            a = TAU * (k + .5) / n; s.tube([(.31 * math.cos(a), .03, .31 * math.sin(a)), (.32 * math.cos(a), .36, .32 * math.sin(a)), (.27 * math.cos(a), .66, .27 * math.sin(a))], .013, 'gold', n=5)
        s.ringtube((0, .30, 0), .322, .012, 'gold', n=14, k=4, rot=(90, 0, 0))
        if i == 0:
            s.rings([s.ring((x, y, 0), r, r, 13) for y, r, x in ((.64, .40), (.67, .38), (.70, .27), (.86, .17), (1.0, .09), (1.10, .02)) for x in (0,)] if False else [s.ring((0, y, 0), r, r, 13) for y, r in ((.64, .40), (.67, .38), (.70, .27), (.86, .17), (1.0, .09), (1.10, .02))], 'cloth', crease=60); s.belt((0, .725, 0), .262, .262, .05, .012, 'gold', n=13)
        elif i == 1:
            [blade(s, (.05 * math.cos(a), .76, .05 * math.sin(a)), (.44 * math.cos(a), .62, .44 * math.sin(a)), .19, 'cloth2', .16, n=4) for a in np.linspace(0, TAU, 12)[:-1]]; ball(s, (0, .74, 0), (.16, .09, .16), 'darkx', n=13, k=6); s.ringtube((0, .66, 0), .27, .014, 'gold', n=13, k=4, rot=(90, 0, 0))
        elif i == 2:
            T = np.linspace(0, 2.6 * TAU, 34); s.tube([(.20 * math.exp(-.12 * t) * math.cos(t), .74 + .30 * (1 - math.exp(-.12 * t)), .20 * math.exp(-.12 * t) * math.sin(t)) for t in T], [.165 * math.exp(-.12 * t) for t in T], 'cloth', n=9, crease=70); s.ringtube((0, .655, 0), .29, .022, 'gold', n=14, k=5, rot=(90, 0, 0))
        else:
            s.rings([s.ring((0, y, 0), r, r, 16) for y, r in ((.60, .42), (.62, .43), (.68, .34), (.82, .27), (.95, .22), (1.02, .06))], 'gold', crease=55); ball(s, (0, 1.03, 0), .05, 'gold', n=9, k=5)
        s.tube([(0, .60, 0), (0, 1.16, 0)], .022, 'iron', n=6); s.tube([(.10, .66, .06), (.10, .56, .06)], .006, 'iron', n=4); turned(s, [(.018, .57), (.035, .55), (.040, .50), (.028, .46)], 'glow', at=(.10, 0, .06), n=8); lit(s, (.10, .52, .06), 1.1, L, .55)
    b, h = sitter(s, (0, .645, .02), .115, 'coat', 'muz', ears, 'Guest%d' % i, face=(0, 40, -30, 20)[i], parent=L)
    s.fx('glints', (0, .6, 0), bone=L, n=2, size=.07, spread=.2, rise=.4)


@prop('Hall', n=4, ground='foot', dens=48)
def SmallDoor(s, i):
    """The door under the first flight, a metre high: somebody's at home. It opens when you come near and they look out. Against a wall at z 0, facing +z."""
    W = TOWERS[i]; W.on(s); c, b_, ears = GUESTS[i]; fur(s, 'coat', c); s.paint('muz', 'velvet', C(b_)); s.paint('door', 'oak', C(W.paint), grain='y', planks=4); arch_ = lambda w, h, n=6: [(-w, 0), (w, 0)] + [(w * math.cos(a), h - w + w * math.sin(a)) for a in np.linspace(0, math.pi, n)]
    board(s, arch_(.34, .88), .03, 'night', (0, .03, .015), bevel=0); s.tube([(-.37, 0, .05), (-.37, .56, .05)] + [(.37 * math.cos(a), .56 + .37 * math.sin(a), .05) for a in np.linspace(math.pi, 0, 6)[1:-1]] + [(.37, .56, .05), (.37, 0, .05)], .095, 'stone', n=4, phase=.5, crease=30); s.box((0, .03, .14), (.98, .06, .28), 'stone')
    d = s.joint('Door', (-.27, .06, .05)); s.move(d, 6.0, 4.6, near=3.2, ry=[0, 46, 58, 54, 56, 50, 0]); board(s, arch_(.27, .78), .05, 'door', (0, .06, .06), bevel=0, bone=d); [s.box((0, y, .087), (.44, .06, .02), 'iron', bone=d) for y in (.22, .54)]; ball(s, (.17, .38, .10), .035, 'gold', n=6, k=4, bone=d)
    h = s.joint('Peek', (.02, .05, -.10)); s.move(h, 6.0, 4.6, near=3.2, z=[0, .10, .20, .20, .20, .10, 0]); ball(s, (.06, .14, -.10), (.12, .14, .13), 'coat', n=8, k=5, bone=h); head(s, (.06, .22, -.10), .115, 'coat', muzzle='muz', ears=ears, parent=h, name='Peep', turn=(30, 14), reach=5.0, snout_=.6)
    s.tube([(.40, .74, .08), (.56, .90, .12), (.60, .84, .14)], .022, 'iron', n=4); s.gem((.60, .74, .14), .07, .20, 'glow', n=5); lit(s, (.60, .74, .14), 1.0); s.box((0, .012, .46), (.62, .030, .32), 'cloth')
    turned(s, [(.06, 0), (.10, .10), (.085, .16)], 'pot', (-.62, 0, .16), n=6, cap0=True, cap1='soil'); s.tube([(-.62, .12, .16), (-.62, .30, .16)], .014, 'stem', n=4); flower(s, (-.62, .31, .16), .10, 5, 'petal')


# ------------------------------------------------------------------ lamps and boards
@prop('Hall', n=4, ground=None, dens=44)
def TowerLamp(s, i):
    """A lamp on an arm for a stair tower's piers: 0 a moon with a star in it, 1 a bees' skep, 2 a snail's shell, 3 a bellflower. The arm's foot is at the origin, against a wall at z 0; the lamp swings .62 out."""
    W = TOWERS[i]; W.on(s); layers(s, sized(oval(1, 1, 12), .10, .17), [(0, 0), (.012, .04)], 'iron'); A = bend([(0, -.10, .02), (0, .10, .28), (0, .20, .52), (0, .16, .64)], 7); s.tube(A, [(0, .034), (1, .020)], 'iron', n=7); curl(s, (0, -.02, .30), .13, .024, 'iron', 1.3, (0, 90, 0)); e = np.array([0, .16, .64]); L = s.joint('Lamp', e); s.move(L, 4.4 + .3 * i, None, rx=[0, 6, 0, -6], rz=[0, 4, 0, -4])
    with s.at(e, bone=L):
        ball(s, (0, 0, 0), .030, 'gold', n=9, k=5); chain(s, (0, 0, 0), (0, -.16, 0), 'iron', .008, .05)
        if i == 0:
            from hall_signs import crescent_
            board(s, crescent_(.27), .13, 'glow', (.02, -.40, 0), (0, 0, 0), .03); s.tube([(0, -.14, 0), (0, -.20, 0)], .02, 'gold', n=6); s.tube([(.10, -.18, 0), (.10, -.33, 0)], .006, 'gold', n=4); layers(s, sized(star(1, .48), .10), [(0, -.03), (.02, .03)], 'gold', (.10, -.40, 0)); s.tube([(-.02, -.18, 0), (.12, -.18, 0)], .012, 'gold', n=5)
        elif i == 1:
            s.paint('skep', 'straw', C('#f0c460'), glow=.0); turned(s, [(.05, -.15), (.13, -.19), (.19, -.27), (.225, -.38), (.235, -.50), (.21, -.58)][::-1], 'skep', n=16); [s.ringtube((0, y, 0), r, .022, 'skep', n=16, k=5, rot=(90, 0, 0)) for y, r in ((-.24, .165), (-.33, .212), (-.42, .235), (-.51, .236))]; [ball(s, (.215 * math.sin(a), -.44, .215 * math.cos(a)), (.055, .065, .035) if False else .055, 'glow', n=9, k=5) for a in np.linspace(0, TAU, 5)[:-1]]; s.box((0, -.60, 0), (.44, .03, .44), 'woodx', bevel=.008); s.fx('bees', (0, -.4, 0), bone=L, n=2, size=.09, spread=.42)
        elif i == 2:
            T = np.linspace(0, 2.7 * TAU, 36); q = lambda t: .20 * math.exp(-.125 * t); s.rings([[(q(t) * math.cos(t - 1.4) * (1 + .56 * math.cos(u)), -.42 + q(t) * math.sin(t - 1.4) * (1 + .56 * math.cos(u)), .82 * q(t) * math.sin(u)) for u in np.linspace(0, TAU, 10)[:-1]] for t in T], 'glow', crease=70); [s.tube([(q(t) * .64 * math.cos(t - 1.4), -.42 + q(t) * .64 * math.sin(t - 1.4), g * .70 * q(t)) for t in T[1:]], [(0, .016), (1, .006)], 'gold', n=5) for g in (-1, 1)]; s.tube([(0, -.14, 0), (0, -.24, 0)], .022, 'gold', n=6)
        else:
            s.paint('bellp', 'leaf', C('#a878e8'), color2=C('#f0d0ff'), veins=False, glow=.35); s.rings([[(math.cos(a) * r * (1 + .10 * k * math.cos(6 * a)), y + .035 * k * math.cos(6 * a), math.sin(a) * r * (1 + .10 * k * math.cos(6 * a))) for a in np.linspace(0, TAU, 25)[:-1]] for y, r, k in ((-.17, .05, 0), (-.21, .13, 0), (-.32, .17, 0), (-.44, .18, .3), (-.56, .25, 1), (-.545, .235, 1), (-.44, .165, .3), (-.30, .14, 0))], 'bellp', crease=60, cap1='glow'); [blade(s, (0, -.165, 0), (.17 * math.cos(a), -.27, .17 * math.sin(a)), .10, 'leaf', .2) for a in np.linspace(.3, TAU + .3, 6)[:-1]]; s.tube([(0, -.30, 0), (0, -.55, 0)], .012, 'gold', n=5); ball(s, (0, -.57, 0), .045, 'glow', n=9, k=6)
        lit(s, (0, -.42, 0), 1.5, L, .45)


@prop('Hall', n=4, ground=None, dens=48)
def TowerBoard(s, i):
    """A stair tower's board, 1.76 wide, read from both sides (its faces at z +-.045), hung by two cords 1.15 long, whoever's stair it is on top of it. The middle of the board's the origin."""
    W = TOWERS[i]; W.on(s); s.paint('panel', 'glaze', C(W.paint)); w = .88; h = .23
    H = [[(0, -h), (w - .16, -h), (w - .02, -h * .55), (w, 0), (w - .02, h * .55), (w - .16, h), (0, h)], [(0, -h), (w - .10, -h), (w, -h * .4), (w - .06, 0), (w, h * .4), (w - .10, h), (0, h)], [(0, -h), (w - .2, -h), (w - .06, -h * .8), (w, -h * .2), (w - .05, h * .3), (w - .14, h * .4), (w - .16, h), (0, h)], [(0, -h), (w - .08, -h), (w - .08, -h * .4), (w, 0), (w - .08, h * .4), (w - .08, h), (0, h)]][i]; O = mirror(H)
    board(s, O, .070, 'woodx', bevel=.014); I = inset(np.array(O, float), .040); [board(s, I, .012, 'panel', (0, 0, z), bevel=.002) for z in (-.040, .040)]; [s.tube([(x, y, z) for x, y in list(inset(np.array(O, float), .036)) + [inset(np.array(O, float), .036)[0]]], .011, 'gold', n=5, crease=80) for z in (-.043, .043)]
    for q in (-1, 1):
        s.tube([(q * .62, h - .03, 0), (q * .62, 1.15, 0)], .024, 'rope', n=4)
    if i == 0:
        fur(s, 'coat', '#8a7ac8'); s.paint('muz', 'velvet', C('#f4ecff')); s.paint('beak', 'glaze', C('#f0a840')); bird(s, (0, h - .002, 0), .105, 'coat', belly='muz', beak='beak', name='Owl', iris='#ffc030', hooked=True)
    elif i == 1:
        s.paint('wingc', 'glass', C('#e8f8ff'), glow=.2); b = s.joint('Bee', (0, h, 0)); s.move(b, 2.9, None, rz=[0, 6, 0, -6]); ball(s, (0, h + .085, 0), (.13, .10, .095), 'cloth2', n=13, k=8, bone=b); [s.belt((x, h + .085, 0), .095 - abs(x) * .25, .095 - abs(x) * .25, .030, .008, 'ink', n=12, tilt=(0, 0, 90), bone=b) for x in (-.055, .015)]; ball(s, (.125, h + .10, 0), .062, 'ink', n=10, k=6, bone=b); [ball(s, (.165, h + .115, q * .028), .018, 'white', n=6, k=4, bone=b) for q in (-1, 1)]
        for q in (-1, 1):
            g = s.joint('Wing%d' % (q > 0), (0, h + .16, q * .03), b); s.move(g, 3.6, 1.2, rx=[0] + [q * v for v in (24, -18, 24, -18, 24)] + [0]); blade(s, (0, h + .15, q * .03), (-.06, h + .33, q * .16), .13, 'wingc', .1, g, n=3)
        ball(s, (0, h - .005, 0), (.10, .03, .07), 'leafy', n=10, k=4)
    elif i == 2:
        s.paint('skin', 'plain', C('#ffd2ac')); b = s.joint('Slow', (0, h, 0)); s.move(b, 7.0, None, rz=[0, 3, 0, -3]); s.tube([(-.20, h + .008, 0), (0, h + .030, 0), (.15, h + .035, 0), (.21, h + .13, 0)], [.012, .045, .045, .038], 'skin', n=8, bone=b); T = np.linspace(0, 2.6 * TAU, 26); q = lambda t: .085 * math.exp(-.125 * t); s.rings([[(-.01 + q(t) * math.cos(t - .9) * (1 + .56 * math.cos(u)), h + .15 + q(t) * math.sin(t - .9) * (1 + .56 * math.cos(u)), .75 * q(t) * math.sin(u)) for u in np.linspace(0, TAU, 8)[:-1]] for t in T], 'cloth', crease=70, bone=b); [s.tube([(.215, h + .15, z * .015), (.235, h + .24, z * .035)], [.009, .007], 'skin', n=5, bone=b) for z in (-1, 1)]; [ball(s, (.236, h + .245, z * .036), .016, 'ink', n=7, k=4, bone=b) for z in (-1, 1)]
    else:
        b = s.joint('Ding', (0, h + .30, 0)); s.move(b, 5.0, 2.2, rz=[0, 22, -20, 16, -10, 5, 0]); [s.tube([(q * .15, h - .01, 0), (q * .15, h + .24, 0), (0, h + .33, 0)], .014, 'iron', n=6) for q in (-1, 1)]; s.lathe([(.020, h + .30), (.055, h + .27), (.065, h + .19), (.085, h + .11), (.105, h + .08), (.09, h + .085), (.05, h + .16)], 'gold', n=16, bone=b); s.tube([(0, h + .24, 0), (0, h + .075, 0)], .008, 'iron', n=5, bone=b); ball(s, (0, h + .068, 0), .022, 'iron', n=8, k=5, bone=b)


# ------------------------------------------------------------------ up the tree
@prop('Hall', ground='foot', dens=28)
def TreeGate(s):
    """What stands over the first step up into the great tree: two saplings that have grown into each other, in leaf and blossom, 4.8 apart and 4.3 high, with a board hung between them (2.5 wide, its middle 3.05 up, its faces at z +-.06), acorn lamps and a dove. Their feet are at (+-2.4, 0, 0)."""
    BOUGH.on(s); s.paint('bark', 'oak', C('#8a5c3c'), grain='y'); s.paint('panel', 'glaze', C('#4a7a3a')); s.paint('leafb', 'foliage', C('#ff9ac8'), color2=C('#ffd8ea'))
    for q in (-1, 1):
        A = bend([(q * 2.40, -.10, 0), (q * 2.52, 1.2, .05), (q * 2.30, 2.5, -.04), (q * 1.55, 3.55, .03), (q * .35, 4.05, 0), (-q * .75, 4.12, .05)], 9); s.tube(A, [(0, .26), (.3, .19), (.7, .14), (1, .06)], 'bark', n=5, crease=70); [s.tube([(q * 2.40, .30, 0), (q * 2.40 + .62 * math.cos(a), -.05, .62 * math.sin(a))], [.17, .05], 'bark', n=4) for a in (.4, 1.9, 3.3, 4.7)]
        for k, (u, r) in enumerate(((3, .42), (5, .62), (7, .70), (9, .52))):        # lumps of leaf that stir, and a flower on each
            p = np.array(A[u]); j = s.joint('Leaf%d%d' % (k, q > 0), p); s.move(j, 4.2 + .5 * k, None, k * .8 + q, rx=[0, 5, 0, -4], rz=[0, 4, 0, -5]); ball(s, tuple(p + [q * .10, .14, .06 * (-1) ** k]), (r, r * .62, r * .80), 'leafy' if k % 2 else 'leafb', n=7, k=4, bone=j)
            for z in (-1, 1):
                e = p + [q * .10 + .08 * r * (-1) ** k, .16, .06 * (-1) ** k + z * r * .68]; board(s, sized(star(1, .52, 5), .20), .06, 'cloth2' if k % 2 == 0 else 'cloth', tuple(e), bevel=0, bone=j); s.gem(tuple(e + [0, 0, z * .03]), .07, .10, 'gold', n=4, rot=(90, 0, 0), bone=j)
        L = s.joint('Acorn%d' % (q > 0), (q * 1.62, 3.46, 0)); s.move(L, 3.8 + .4 * q, None, rz=[0, 7, 0, -7], rx=[0, 4, 0, -4]); s.tube([(q * 1.62, 3.52, 0), (q * 1.62, 2.98, 0)], .022, 'rope', n=4, bone=L); turned(s, [(.03, 3.04), (.19, 2.92), (.17, 2.86)][::-1], 'darkx', at=(q * 1.62, 0, 0), n=7, bone=L); turned(s, [(.15, 2.87), (.15, 2.70), (.02, 2.50)][::-1], 'glow', at=(q * 1.62, 0, 0), n=7, bone=L); lit(s, (q * 1.62, 2.74, 0), 1.6, L, .45)
        s.tube([(q * .95, 3.26, 0), (q * .95, 3.88, 0)], .028, 'rope', n=4)
    O = [(x, y - 3.05) for x, y in mirror([(0, 2.76), (1.10, 2.76), (1.26, 3.05), (1.10, 3.34), (0, 3.34)])]; board(s, O, .11, 'woodx', (0, 3.05, 0), bevel=0); I = inset(np.array(O, float), .055); [board(s, I, .02, 'panel', (0, 3.05, z), bevel=0) for z in (-.055, .055)]
    s.paint('dove', 'fur', C('#ffffff')); bird(s, (-.30, 4.17, .02), .15, 'dove', belly='white', beak='nose', quill='trim', name='Dove', face=20); s.fx('petals', (0, 4.0, 0), n=6, size=.12, spread=1.9, rise=3.6)


@prop('Hall', n=2, ground='foot', dens=44, solid=.35)
def TreeSign(s, i):
    """A board on a post for the tree's decks, pointing (0: to +x, 1: to -x) from the post outwards, 1.5 long, its middle 1.62 up and .70 along, its faces at z +-.045 (read from both sides): 0 with the crow whose nest it is, 1 with a squirrel on her way down."""
    BOUGH.on(s); s.paint('panel', 'glaze', C(('#3a3a6a', '#7a4a30')[i])); s.tube([(0, -.02, 0), (.02, 1.0, .01), (.02, 2.02, 0)], [.11, .085, .060], 'woody', n=5, crease=70); [s.tube([(0, .10, 0), (.30 * math.cos(a), .0, .30 * math.sin(a))], [.06, .02], 'woody', n=6) for a in (.5, 2.0, 3.5, 5.0)]; [s.tube([(0, 1.2 + .1 * k, 0), (q * .20, 1.36 + .1 * k, 0)], [.03, .012], 'woody', n=5) for k, q in enumerate((-1, 1))]
    H = [(-.02, -.17), (1.30, -.17), (1.52, 0), (1.30, .17), (-.02, .17)]; O = H if i == 0 else [(-x, y) for x, y in H][::-1]; board(s, O, .070, 'woodx', (0, 1.62, 0), (0, 0, (2, -2)[i] * 0), bevel=.012); I = inset(np.array(O, float), .034); [board(s, I, .012, 'panel', (0, 1.62, z), bevel=.002) for z in (-.040, .040)]; [s.tube([(x, y + 1.62, z) for x, y in list(I) + [I[0]]], .010, 'gold', n=5, crease=80) for z in (-.043, .043)]
    if i == 0:
        s.paint('crow', 'fur', C('#2a2840')); s.paint('sheen', 'leaf', C('#2a2840'), color2=C('#6a5ac8'), veins=False); bird(s, (.02, 2.015, 0), .125, 'crow', belly='crow', beak='nose', quill='sheen', name='Crow', iris='#ffd040')
    else:
        fur(s, 'coat', '#d8743a'); s.paint('muz', 'velvet', C('#fff0dc')); b, h = sitter(s, (.02, 2.00, 0), .105, 'coat', 'muz', 'tuft', 'Nut', parent=None); t = s.joint('Brush', (.02, 2.08, -.10), b); s.move(t, 3.0, None, rx=[0, 8, 0, -8], rz=[0, 6, 0, -6]); s.tube(bend([(.02, 2.06, -.09), (.02, 2.12, -.26), (.02, 2.36, -.30), (.02, 2.50, -.18)], 6), [(0, .05), (.5, .11), (1, .05)], 'coat', n=9, crease=70, bone=t); ball(s, (.02, 2.12, .13), (.035, .045, .035), 'darkx', n=8, k=5, bone=b)
    tuft(s, (.06, .02, .04), 7, .26, .07, 'leaf', .9, joint='Grass')
