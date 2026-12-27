"""World 3's hub, part 6 (family Bigdig): what grows down there, who else lives on the shaft's walls, what's sold off a barrow, and what the gold's singing has woken up.
Things face +z; what's on a wall has its back at z 0; what floats has its middle at the origin."""
import math

import numpy as np

from land import noise
from people import dk, lt
from props import prop
from props_bigdig import COGS, F, NAMES, TAU, gear, horn, lattice, mats, pt, ring_pts, wall_r
from props_bigdig2 import gauge, lampy, lit, port, stack, wheel
from props_bigdig4 import BACK, _at, bolts, bottle, mug, tin
from props_green import card, clump
from psxkit.paint import C
from psxkit.sculpt import bend, curve, lerp, vec


# ------------------------------------------------------------------ what grows
def capped(s, c, r, h, stem, lean=0.0, spots=6, mat='cap', under='stalk', flat=.55, seed=0):
    """A toadstool: its foot at c, its cap r across half and h up."""
    x, y, z = c; t = (x + lean, y + h, z + lean * .4)
    if r < .3:                                  # (a little one: a stalk, a cap, one spot)
        s.tube([(x, y - .03, z), t], [stem * 1.3, stem], under, n=4); _at(s, t, lambda: (s.lathe([(r, -r * .10), (r * .80, r * .36), (.01, r * .62)], mat, n=8, cap0='spirit'), spots and s.blob((r * .35, r * .42, r * .30), (r * .16, r * .07, r * .16), 'spirit', n=4, k=3))); return
    s.tube(bend([(x, y - .05, z), (x + lean * .2, y + h * .45, z), t], 4), [stem * 1.35, stem * 1.05, stem * .9, stem * .85, stem], under, n=8); rr = np.random.default_rng(seed)
    with s.at(t, (0, 0, -lean / max(h, .1) * 30)):
        s.lathe([(stem * .9, -r * .10), (r * .92, -r * .16), (r, -r * .04)], 'stalk', n=14, cap0=False, cap1=False); s.lathe([(r, -r * .04), (r * .93, r * flat * .42), (r * .66, r * flat * .82), (r * .30, r * flat), (.01, r * flat * 1.04)], mat, n=14, cap0=False); s.ringtube((0, -r * .06, 0), r * .985, r * .030, 'spirit', n=16, k=3, rot=(90, 0, 0))
        for k in range(spots):
            a, q = rr.uniform(0, TAU), rr.uniform(.25, .82); yy = r * flat * math.sqrt(max(0, 1 - q * q)) * .98 + r * .01; s.blob((r * q * math.cos(a), yy, r * q * math.sin(a)), (r * .10, r * .045, r * .10), 'spirit', n=6, k=3)


@prop(F, 64, n=4)
def GiantCap(s, i):
    """Toadstools you could keep a horse under: 0 eight metres of it, its cap six across, 1 five and a half, leaning, 2 a squat one with little ones round its feet, 3 three on one root. Cap, Glow, Leaf."""
    mats(s, 6)
    if i == 0:
        capped(s, (0, 0, 0), 3.1, 6.6, .62, .5, 11, seed=1); s.ringtube((.22, 4.4, .05), .72, .14, 'stalk', n=12, k=4, rot=(84, 0, 0)); capped(s, (1.1, 0, .5), .55, 1.2, .14, .2, 4, seed=2); capped(s, (-.9, 0, .8), .42, .8, .12, -.1, 3, seed=3)
    elif i == 1:
        capped(s, (0, 0, 0), 2.1, 4.6, .42, 1.1, 8, seed=4); capped(s, (-.7, 0, .4), .70, 1.7, .16, -.4, 5, seed=5)
    elif i == 2:
        capped(s, (0, 0, 0), 1.9, 2.3, .80, 0, 9, flat=.75, seed=6); [capped(s, (1.6 * math.cos(a), 0, 1.6 * math.sin(a)), .34 + .1 * (k % 2), .5 + .25 * (k % 3), .10, .06, 3, seed=7 + k) for k, a in enumerate((.3, 1.4, 2.7, 4.4, 5.4))]
    else:
        capped(s, (0, 0, 0), 1.25, 3.3, .28, .5, 6, seed=12); capped(s, (-.4, 0, .3), .95, 2.2, .22, -.7, 5, seed=13); capped(s, (.3, 0, .5), .70, 1.3, .18, .5, 4, seed=14)


@prop(F, 64, n=3, ground=None)
def CapStem(s, i):
    """What holds up a cap that's a floor (rooms_bigdig.py's glasshouse): its stalk, its gills and the bulge of its rim, under a deck whose top is at y 0: 0 3.5 across half and 2.9 up, 1 2.9 and 5.3, 2 1.35 and 4.1. Cap, Glow."""
    mats(s, 8); r, h = ((3.5, 2.9), (2.9, 5.3), (1.35, 4.1))[i]; w = r * .24; s.tube(bend([(.2, -h - .05, .1), (-.1, -h * .5, 0), (0, -.5, 0)], 4), [w * 1.4, w * 1.05, w * .95, w, w * 1.3], 'stalk', n=10); s.lathe([(w * 1.2, -.75), (r * .70, -.62), (r * .99, -.34)], 'stalk', n=20, cap0=False, cap1=False); s.rings([s.ring((0, y, 0), q, q, 22) for q, y in ((r * .98, -.36), (r * 1.06, -.22), (r * 1.05, -.03), (r * .99, .05), (r * .93, .04))], 'cap', cap0=False, cap1=False, crease=60); s.ringtube((0, -.36, 0), r * 1.0, .05, 'spirit', n=22, k=3, rot=(90, 0, 0)); [s.tube([(w * 1.25 * math.cos(a), -.74, w * 1.25 * math.sin(a)), (r * .95 * math.cos(a), -.42, r * .95 * math.sin(a))], .025, 'spirit', n=3) for a in np.arange(14) * TAU / 14]


@prop(F, 64, n=4)
def Moss(s, i):
    """Low things that glow: 0 a mat of little caps, 1 a fern of light, 2 a clump of tubes that open and shut (they don't), 3 puffballs. Cap, Glow, Leaf, Petal."""
    mats(s, 99); r = np.random.default_rng(30 + i)
    if i == 0:
        [capped(s, (r.uniform(-.5, .5), 0, r.uniform(-.4, .4)), r.uniform(.10, .22), r.uniform(.14, .50), .035, r.uniform(-.06, .06), 2, seed=k) for k in range(9)]
    elif i == 1:
        for k in range(8):
            a = TAU * k / 8 + r.uniform(-.2, .2); l, h = r.uniform(.6, .9), r.uniform(.5, .9); P = bend([(0, 0, 0), (math.cos(a) * l * .4, h, math.sin(a) * l * .4), (math.cos(a) * l, h * .7, math.sin(a) * l)], 5); o = vec(-math.sin(a), 0, math.cos(a)); s.tube(P[::2] + [P[-1]], [.02, .015, .010, .004], 'leafy', n=3); s.blob(P[-1], (.05, .04, .05), 'spirit', n=5, k=3)
            for j in range(1, 5):               # leaflets, both faces
                q = .19 * (1 - j * .13); c = P[j]; V = np.array([c - o * .02, c + o * q + [0, .05, 0], c + (P[j + 1] - c) * .8 + o * .02, c - o * q + [0, .05, 0], c + (P[j + 1] - c) * .8 - o * .02]); s.mesh(V, [(0, 1, 2), (2, 1, 0), (0, 4, 3), (3, 4, 0)], 'leaf', orient=False)
    elif i == 2:
        for k in range(8):
            a, q, h = r.uniform(0, TAU), r.uniform(0, .32), r.uniform(.35, .85); x, z = q * math.cos(a), q * math.sin(a); s.tube([(x, 0, z), (x * 1.2, h, z * 1.2)], [.06, .085], 'verdi', n=7); s.tube([(x * 1.2, h - .01, z * 1.2), (x * 1.2, h + .015, z * 1.2)], .07, 'spirit', n=7); [s.spike((x * 1.2 + .08 * math.cos(b), h, z * 1.2 + .08 * math.sin(b)), (x * 1.2 + .17 * math.cos(b), h + .13, z * 1.2 + .17 * math.sin(b)), .02, 'blossom', n=3, steps=1) for b in np.arange(5) * TAU / 5]
    else:
        for k in range(6):
            a, q = k * 2.4, .10 * k ** .7; R_ = r.uniform(.12, .26); s.blob((q * 1.8 * math.cos(a), R_ * .85, q * 1.8 * math.sin(a)), (R_, R_ * .92, R_), 'cream', n=9, k=6); s.tube([(q * 1.8 * math.cos(a), R_ * 1.72, q * 1.8 * math.sin(a)), (q * 1.8 * math.cos(a), R_ * 1.80, q * 1.8 * math.sin(a))], [R_ * .3, R_ * .18], 'spirit', n=6)


@prop(F, 64, n=3)
def PipePot(s, i):
    """A planter: 0 a length of pipe cut open along the top, 2 long, full of caps and fern; 1 a boiler's end with a small toadstool in it, 1.7 high; 2 a drum of puffs and tubes. Paint, Cap, Glow, Leaf, Petal."""
    mats(s, 99); r = np.random.default_rng(50 + i)
    if i == 0:
        A = np.linspace(math.pi * 1.08, TAU - math.pi * .08, 8); s.rings([[(x, .42 + .36 * math.sin(a), .40 * math.cos(a)) for a in A] + [(x, .42 + .30 * math.sin(a), .33 * math.cos(a)) for a in A[::-1]] for x in (-1.0, 1.0)], 'copper', crease=40); [s.rings([[(x + e, .42 + .40 * math.sin(a), .44 * math.cos(a)) for a in A] + [(x + e, .42 + .30 * math.sin(a), .33 * math.cos(a)) for a in A[::-1]] for e in (-.05, .05)], 'brass', crease=30) for x in (-.92, 0, .92)]; s.box((0, .30, 0), (1.9, .06, .60), 'clay'); [gear(s, (x, .14, 0), .15, .5, 'iron', 8) for x in (-.7, .7)]
        [capped(s, (-.75 + .25 * k, .33, r.uniform(-.14, .14)), r.uniform(.10, .19), r.uniform(.16, .5), .035, r.uniform(-.05, .05), 2, seed=k) for k in range(7)]; [s.tube(bend([(x, .33, .1), (x + .1, .62, .22), (x + .18, .48, .42)], 4), [.03, .03, .025, .018, .004], 'leaf', n=3, flat=(1.4, .4)) for x in (-.9, -.5, -.1, .3, .7)]
    elif i == 1:
        s.lathe([(.20, 0), (.34, .06), (.48, .30), (.50, .52), (.54, .54), (.54, .62), (.44, .62), (.44, .50)], ['iron', 'enam', 'enam', 'brass', 'brass', 'brass', 'clay'], n=13); capped(s, (0, .50, 0), .62, .95, .13, .12, 6, seed=3); [capped(s, (.26 * math.cos(a), .50, .26 * math.sin(a)), .12, .22, .035, .03, 2, seed=8) for a in (.4, 2.2, 4.0)]; [s.blob((.50 * math.cos(a), .40, .50 * math.sin(a)), .03, 'gold', n=4, k=3) for a in np.arange(8) * TAU / 8]
    else:
        s.lathe([(.30, 0), (.32, .03), (.30, .06), (.30, .30), (.32, .33), (.30, .36), (.30, .58), (.33, .60)], 'enam2', n=12, cap1='clay')
        for k in range(6):
            a, q, h = r.uniform(0, TAU), r.uniform(0, .17), r.uniform(.25, .55); x, z = q * math.cos(a), q * math.sin(a); s.tube([(x, .58, z), (x * 1.5, .58 + h, z * 1.5)], [.03, .045], 'verdi', n=6); s.blob((x * 1.5, .60 + h, z * 1.5), .065, 'spirit', n=6, k=4)
        [s.tube(bend([(.24 * math.cos(a), .6, .24 * math.sin(a)), (.42 * math.cos(a), .72, .42 * math.sin(a)), (.52 * math.cos(a), .42, .52 * math.sin(a))], 4), [.03, .03, .025, .018, .004], 'leaf', n=3, flat=(1.4, .4)) for a in np.arange(7) * TAU / 7]


@prop(F, 64, n=3, ground=None)
def Dangle(s, i):
    """What hangs down from an edge at y 0, against it (back at z 0): 0 moss with drops of light on, 3 across, 1 vines round a bit of pipe, 2 icicles of gold. Leaf, Glow, Cap."""
    mats(s, 99); r = np.random.default_rng(60 + i)
    if i == 0:
        for k in range(13):
            x = -1.5 + .25 * k; l = r.uniform(.5, 2.2); s.tube([(x, .05, .06), (x + r.uniform(-.05, .05), -l * .5, .10 + r.uniform(0, .06)), (x + r.uniform(-.08, .08), -l, .07)], [.05, .04, .015], 'leaf', n=3, flat=(1.8, .5)); s.blob((x, -l - .05, .08), (.05, .07, .05), 'spirit', n=5, k=3)
    elif i == 1:
        s.tube([(-1.2, -.1, .12), (1.2, -.1, .12)], .08, 'copper', n=6)
        for k in range(7):
            x = -1.05 + .35 * k; l = r.uniform(.8, 2.8); P = bend([(x, 0, .20), (x + .08, -l * .5, .22), (x - .06, -l, .14)], 5); s.tube(P, .018, 'leafy', n=3); [card(s, [(-.09, 0), (0, -.13), (.09, 0), (0, .11)], 'leaf', tuple(p + [.05 * (-1) ** j, 0, .03]), (0, 180 + 30 * (-1) ** j, 40 * (-1) ** j)) for j, p in enumerate(P[1:])]; k % 2 and s.blob(P[-1], (.06, .08, .06), 'spirit', n=5, k=3)
    else:
        [s.tube([(x, .05, .10), (x, -.3 * l, .12), (x, -l, .10)], [.11, .07, .004], 'molten', n=5) for x, l in ((-.7, .9), (-.35, 1.7), (0, 1.1), (.30, 2.2), (.66, .7))]


@prop(F, 64, n=4, ground=None)
def Vein(s, i):
    """Singing gold where it shows in rock: a burst of it on a wall (back at z 0) or (0 and 1 lie down as well, their feet at y 0 when turned): 0 two metres across, 1 one, 2 a seam three long, 3 a boss with drops running down. Crystal, Glow."""
    mats(s, 99); r = np.random.default_rng(70 + i)
    if i < 2:
        n, R = ((13, 1.0), (7, .5))[i]
        for k in range(n):
            a, q = k * 2.4, R * math.sqrt(k / n) * .75; d = vec(math.cos(a) * q, math.sin(a) * q, R * (1.15 - q / R * .7)); d /= np.linalg.norm(d); l = R * r.uniform(.5, 1.0); b = vec(q * math.cos(a), q * math.sin(a), -.05); s.tube([b, b + d * l * .72, b + d * l], [R * .12, R * .11, .004], ('crystal', 'crystal', 'gold')[k % 3], n=5, crease=10)
        s.blob((0, 0, -.02), (R * .9, R * .8, R * .22), 'rock', n=9, k=4)
    elif i == 2:
        P = bend([(-1.5, -.3, .05), (-.7, .25, .12), (.2, -.10, .12), (1.5, .35, .05)], 9); s.tube(P, [.04, .10, .16, .12, .17, .14, .18, .12, .08, .02], 'molten', n=5, flat=(1, .5)); [s.tube([P[k], P[k] + vec(r.uniform(-.2, .2), r.uniform(-.3, .3), .35)], [.09, .004], 'crystal', n=5, crease=10) for k in range(1, 9)]
    else:
        s.blob((0, 0, 0), (.8, .7, .35), 'gold', n=9, k=5, shape=lambda p: p * (1 + .12 * math.sin(p[0] * 9) * math.cos(p[1] * 8))); [s.tube([(x, -.45, .22), (x + .05, -l, .15)], [.10, .02], 'molten', n=5) for x, l in ((-.4, 1.5), (0, 2.3), (.35, 1.2))]; [s.blob((x, -l - .08, .15), .06, 'molten', n=5, k=4) for x, l in ((-.35, 1.5), (.05, 2.3), (.40, 1.2))]


# ------------------------------------------------------------------ who lives on the walls
@prop(F, 64, n=6, ground=None)
def WallNest(s, i):
    """Somebody's house stuck on the shaft's wall, its floor's middle at the origin, its back at z 0, standing out to z 2 or 3; nobody can get there but whoever lives there. 0 a tin hut on brackets, 1 a boiler end with portholes, 2 half a hull, 3 two storeys and a balcony, 4 a barrel with a chimney, 5 a tank with a door in it and washing out. @Roof, Wall, Trim, Deck; Paint, Fabric, Glow, Glass, Neon."""
    mats(s, 8); f = lambda z: s.at((0, 0, z), BACK)
    [s.tube([(q * 1.2, -.15, 1.9), (q * 1.2, -2.1, -.2)], .10, 'iron', n=4) for q in (-1, 1)]; s.box((0, -.08, 1.3), (3.6, .16, 2.6), 'tdeck')
    if i == 0:
        s.box((0, 1.25, .95), (2.8, 2.5, 1.9), 'twall'); s.box((0, 2.66, 1.05), (3.3, .12, 2.5), 'troof', rot=(8, 0, 3)); s.tube([(-.9, 2.6, .8), (-.9, 3.7, .8)], .13, 'rust', n=6); s.rings([s.ring((-.9, 3.7 + h, .8), q, q, 6) for q, h in ((.26, .05), (.03, .26))], 'iron', crease=20)
        with f(1.9):
            lit(s, -.6, .9, .95, .9, 0, nx=2, ny=2); s.box((.75, .95, -.05), (.8, 1.9, .10), 'enam')
    elif i == 1:
        s.rings([[(1.45 * math.cos(a), 1.45 + 1.45 * math.sin(a), z) for a in np.arange(14) * TAU / 14] for z in (-.1, 1.7)], 'twall', crease=30); s.ringtube((0, 1.45, 1.7), 1.45, .12, 'brass', n=16, k=4)
        with f(1.7):
            port(s, -.62, 1.9, .40, 0); port(s, .62, 1.9, .40, 0); s.box((0, .72, -.05), (.78, 1.4, .10), 'enam')
        s.tube([(.9, 2.5, .9), (.9, 3.5, .9)], .14, 'copper', n=6)
    elif i == 2:
        s.rings([[(x * k, y, z) for x, y in ((-1.0, 0), (-1.5, .6), (-1.7, 1.7), (1.7, 1.7), (1.5, .6), (1.0, 0))] for z, k in ((-.1, 1), (1.4, .96), (2.5, .30))], 'plank', crease=30); s.box((0, 1.78, 1.0), (3.6, .12, 2.4), 'tdeck'); [s.tube([(q * 1.75, 1.8, .1), (q * 1.70, 2.5, .1)], .04, 'brass', n=4) for q in (-1, 1)]; s.tube([(-1.72, 2.5, .1), (-1.4, 2.5, 1.7), (0, 2.5, 2.3), (1.4, 2.5, 1.7), (1.72, 2.5, .1)], .05, 'brass', n=5); [s.blob((q * 1.0, .95, 1.72), (.22, .22, .10), 'glass', n=9, k=4) for q in (-1, 1)]; s.tube([(0, 1.8, .8), (0, 3.6, .8)], .06, 'plank', n=5); s.sheet(lambda u, v: vec(.05 + 1.1 * u, 3.5 - 1.2 * v * (1 - u * .8), .8 + .08 * math.sin(u * 5)), 3, 3, .02, 'cloth'); s.blob((0, 3.7, .8), .12, 'bulb', n=6, k=4)
    elif i == 3:
        s.box((0, 1.15, .85), (3.0, 2.3, 1.7), 'twall'); s.box((.2, 3.35, .75), (2.5, 2.0, 1.5), 'tpaper'); s.box((0, 2.36, 1.35), (3.5, .12, 2.7), 'tdeck'); s.box((.2, 4.42, .85), (3.0, .12, 2.0), 'troof', rot=(6, 0, -4)); [s.tube([(x, 2.4, 2.6), (x, 3.2, 2.6)], .03, 'brass', n=4) for x in np.linspace(-1.7, 1.7, 8)]; s.tube([(-1.7, 3.2, 2.6), (1.7, 3.2, 2.6)], .045, 'brass', n=4); [s.tube([(q * 1.7, 3.2, 2.6), (q * 1.7, 3.2, 1.2)], .04, 'brass', n=4) for q in (-1, 1)]
        with f(1.7):
            [lit(s, x, .8, .8, 1.0, 0, nx=2, ny=2) for x in (-.9, .9)]; s.box((0, .9, -.05), (.7, 1.8, .10), 'enam')
        with f(1.5):
            lit(s, -.7, 2.9, .9, 1.0, 0, nx=2, ny=2); s.box((.45, 3.25, -.05), (.65, 1.7, .10), 'enam2')
    elif i == 4:
        _at(s, (0, 0, 1.05), lambda: (s.lathe([(1.0, 0), (1.32, .9), (1.32, 1.8), (1.05, 2.6)], 'plank', n=13), [s.belt((0, y, 0), r, r, .14, .04, 'iron', n=13) for y, r in ((.4, 1.18), (2.2, 1.21))], s.lathe([(1.15, 2.6), (.2, 3.3), (.18, 4.0)], 'tcopper', n=13), s.rings([s.ring((0, 4.0 + h, 0), q, q, 7) for q, h in ((.32, 0), (.03, .25))], 'iron', crease=20), s.box((0, .85, 1.28), (.72, 1.6, .10), 'enam'), [s.blob((q * .82, 1.5, 1.02), (.20, .24, .12), 'glass', n=8, k=4) for q in (-1, 1)]))
    else:
        _at(s, (0, 0, .95), lambda: (s.lathe([(1.35, 0), (1.35, 2.7), (1.1, 3.1), (.2, 3.4)], 'enam2', n=13), [s.belt((0, y, 0), 1.36, 1.36, .12, .04, 'brass', n=13) for y in (.2, 1.5, 2.65)], s.box((-.1, .85, 1.33), (.76, 1.7, .10), 'enam')))
        with f(2.18):
            lit(s, .55, 1.6, .55, .7, 0, nx=1, ny=1)
        s.tube([(-1.5, 2.3, 1.2), (-3.4, 2.5, .6)], .02, 'rope', n=3); s.box((-3.4, 2.2, .3), (.08, .7, .6), 'iron'); [s.sheet(lambda u, v, k=k: vec(-1.7 - .55 * k - .42 * u, 2.32 + .03 * k - (.7 + .1 * (k % 2)) * v, 1.13 - .17 * k - .13 * u + .04 * math.sin(v * 4)), 2, 3, .02, ('cloth', 'cream', 'enam')[k]) for k in range(3)]
    [s.tube([(1.55, y, 2.45), (1.75, y, 2.45)], .022, 'steel', n=3) for y in np.arange(-3.2, 0, .32)]; [s.tube([(x, 0, 2.45), (x, -3.3, 2.45)], .028, 'iron', n=3) for x in (1.55, 1.75)]


@prop(F, 64, n=3, ground=None)
def WallPipes(s, i):
    """Plumbing for the shaft's wall, its back at z 0: 0 three pipes going up 12 m with a tank let into them, 1 a bend and a valve house, 9 across, 2 a gauge as big as a door with its own lamp and a catwalk. Paint, Glow."""
    mats(s, 99)
    if i == 0:
        for x, r, m in ((-.9, .34, 'copper'), (0, .24, 'verdi'), (.7, .30, 'brass')):
            s.tube([(x, 0, .55), (x, 12, .55)], r, m, n=8); [s.belt((x, y, .55), r + .05, r + .05, .24, .07, 'iron', n=8) for y in (.6, 6.0 + x, 11.4)]
        with s.at((-.1, 6.4, .9)):
            s.lathe([(.4, -1.7), (1.05, -1.3), (1.1, 1.1), (.4, 1.6)], 'enam', n=12); [s.belt((0, y, 0), 1.1, 1.1, .12, .05, 'brass', n=12) for y in (-.9, .8)]
        with s.at((-.1, 6.5, 2.0), BACK):
            gauge(s, 0, 0, .42, 0, 40)
        [s.box((0, y, .30), (2.8, .18, .5), 'iron') for y in (2.4, 9.6)]
    elif i == 1:
        s.tube(bend([(-4.4, -1.6, .6), (-3.0, -1.6, .6), (-1.6, -1.2, .6), (-1.0, 0, .6), (-1.0, 1.4, .6)], 10), .42, 'copper', n=9); s.tube(bend([(1.0, 1.4, .6), (1.0, 0, .6), (1.7, -1.2, .6), (3.0, -1.6, .6), (4.4, -1.6, .6)], 10), .42, 'copper', n=9); s.box((0, 2.3, .8), (3.2, 2.0, 1.5), 'enam', bevel=.12); wheel(s, (0, 2.3, 1.55), .62, 'enam2', BACK); [s.blob((q * 1.2, 2.9, 1.58), (.16, .16, .08), ('bulb', 'neon2')[q > 0], n=8, k=3) for q in (-1, 1)]; [s.belt((q * 1.0, .9, .6), .48, .48, .3, .08, 'iron', n=9) for q in (-1, 1)]; [s.belt((q * 3.6, -1.6, .6), .48, .48, .3, .08, 'iron', n=9, tilt=(0, 0, 90)) for q in (-1, 1)]
    else:
        with s.at((0, 1.9, .5), BACK):
            gauge(s, 0, 0, 1.5, 0, -50)
        s.box((0, 1.9, .24), (2.2, 2.2, .5), 'iron'); s.box((0, -.1, .8), (4.6, .12, 1.5), 'tgrate'); [s.tube([(x, 0, 1.5), (x, .95, 1.5)], .03, 'brass', n=4) for x in np.linspace(-2.2, 2.2, 7)]; s.tube([(-2.2, .95, 1.5), (2.2, .95, 1.5)], .045, 'brass', n=4); [s.tube([(q * 1.8, -.15, 1.4), (q * 1.8, -1.3, 0)], .07, 'iron', n=4) for q in (-1, 1)]; s.tube([(1.9, 0, .5), (1.9, 2.4, .5), (1.9, 2.7, 1.0)], .05, 'iron', n=4); s.tube([(1.9, 2.72, 1.0), (1.9, 2.5, 1.05)], [.08, .32], 'enam', n=8); s.blob((1.9, 2.47, 1.05), (.2, .12, .2), 'bulb', n=7, k=3)


# ------------------------------------------------------------------ ways in and out
@prop(F, 64, n=2, ground=None)
def TunnelRing(s, i):
    """Round a tunnel's mouth in the shaft's wall (5.5 wide, 5 high, its sill at y 0, the wall at z 0, out to -z): 0 a cogwheel sunk to its axle, 1 the end of a pipe; lamps, and arms for the board that says where it goes. Paint, Glow, Neon."""
    mats(s, 99)
    if i == 0:
        n = 15; r0, r1 = 3.72, 4.5; c = 1.9; A = lambda q: math.radians(-116 + 232 * q); O = []
        for k in range(n):
            for d, r in ((-.32, r1), (-.20, r1 + .55), (.20, r1 + .55), (.32, r1)):
                O.append((A((k + .5 + d) / n), r))
        s.rings([[(r * math.sin(a), c + r * math.cos(a), z) for a, r in O] + [(r0 * math.sin(a), c + r0 * math.cos(a), z) for a, r in O[::-1]] for z in (-.55, .3)], 'brass', crease=25); [s.blob((4.1 * math.sin(a), c + 4.1 * math.cos(a), -.58), .16, 'gold', n=5, k=3) for a in np.linspace(math.radians(-104), math.radians(104), 13)]
    else:
        A = np.linspace(math.radians(-128), math.radians(128), 19); c = 2.0; s.rings([[(r * math.sin(a), c + r * math.cos(a), z) for r, z in ((3.75, .3), (3.75, -1.0), (4.0, -1.15), (4.35, -1.0), (4.35, .3))] for a in A], 'copper', closed=False, crease=30, cap0=False, cap1=False); [s.blob((4.18 * math.sin(a), c + 4.18 * math.cos(a), -1.08), .13, 'brass', n=5, k=3) for a in A[1:-1:2]]
    for q in (-1, 1):
        s.box((q * 3.25, 1.3, -.05), (.5, 3.4, .6), 'enam', bevel=.04); s.tube([(q * 3.3, 3.0, -.4), (q * 3.3, 3.2, -.95)], .05, 'iron', n=4); s.blob((q * 3.3, 3.0, -1.0), (.20, .26, .20), 'bulb', n=8, k=5); s.tube([(q * 3.3, 3.22, -1.0), (q * 3.3, 3.32, -1.0)], [.24, .08], 'iron', n=8)
    for q in (-1, 1):                           # arms to hold up the board that says where it goes (that's the game's: 8 up, 1.2 out)
        s.tube(bend([(q * 2.4, 5.2, -.3), (q * 2.9, 6.6, -.7), (q * 2.9, 7.6, -1.05)], 4), .11, 'copper', n=6); s.blob((q * 2.9, 7.65, -1.05), .20, 'brass', n=7, k=4)
    s.tube([(-2.9, 7.2, -1.0), (2.9, 7.2, -1.0)], .08, 'copper', n=5)


@prop(F, 64, n=3)
def PipeArch(s, i):
    """Something to walk under: 0 three pipes over a way 5 wide and 4.4 high, lamps on it; 1 two cogs on posts with bunting between, 6 wide; 2 a gantry with a board to write on, 5 wide (its middle 4.3 up, z +-.15). Paint, Fabric, Glow, Neon."""
    mats(s, 99)
    if i == 0:
        for k, (r, m, w, h) in enumerate(((.17, 'copper', 2.5, 4.4), (.12, 'verdi', 2.15, 4.0), (.10, 'brass', 2.85, 4.75))):
            z = -.25 + .25 * k; s.tube(bend([(-w, 0, z), (-w, h - .9, z), (-w + .5, h, z), (0, h + .1, z), (w - .5, h, z), (w, h - .9, z), (w, 0, z)], 14), r, m, n=7); [s.belt((q * w, y, z), r + .03, r + .03, .16, .05, 'iron', n=7) for q in (-1, 1) for y in (.4, 2.0)]
        [(s.tube([(x, 4.0, 0), (x, 3.7, 0)], .02, 'iron', n=3), s.blob((x, 3.54, 0), (.15, .19, .15), 'bulb', n=7, k=5)) for x in (-1.2, 0, 1.2)]
    elif i == 1:
        for q in (-1, 1):
            _at(s, (q * 3.0, 0, 0), lambda: s.lathe([(.34, 0), (.36, .10), (.16, .22)], 'iron', n=9)); s.tube([(q * 3.0, .1, 0), (q * 3.0, 3.7, 0)], .11, 'enam', n=6); gear(s, (q * 3.0, 4.1, 0), .60, .16, 'brass', 11, BACK, spokes=5); s.blob((q * 3.0, 4.95, 0), (.15, .19, .15), 'bulb', n=7, k=4)
        for z, sag in ((.06, 1.0), (-.06, .55)):
            P = lambda t: (-3.0 + 6.0 * t, 4.0 - sag * 4 * t * (1 - t), z); s.tube([P(t) for t in np.linspace(0, 1, 11)], .014, 'rope', n=3)
            for k in range(15):
                x, y, _ = P((k + .5) / 15); s.mesh(np.array([(x - .15, y, z), (x + .15, y, z), (x, y - .34, z)]), [(0, 2, 1)], ('enam', 'cloth', 'cream', 'neon')[k % 4], orient=False); s.mesh(np.array([(x - .15, y, z - .004), (x + .15, y, z - .004), (x, y - .34, z - .004)]), [(0, 1, 2)], ('enam', 'cloth', 'cream', 'neon')[k % 4], orient=False)
    else:
        [lattice(s, (q * 2.6, 0, 0), (q * 2.6, 4.6, 0), .5, .4, 6, r=.05, rb=.025) for q in (-1, 1)]; lattice(s, (-2.8, 4.85, 0), (2.8, 4.85, 0), .5, .5, 8, r=.05, rb=.025); s.box((0, 4.25, 0), (4.4, .80, .22), 'enam', bevel=.03); s.box((0, 4.25, 0), (4.2, .62, .26), 'night'); [s.blob((x, 4.72, z), .06, 'bulb', n=5, k=3) for x in np.linspace(-2, 2, 9) for z in (-.14, .14)]


# ------------------------------------------------------------------ trade off a barrow
@prop(F, 64, n=4)
def Stall(s, i):
    """A stall under a patched awning, 2.6 across, 1.5 deep, 2.9 high (you buy from +z): 0 skewers and buns, 1 lamps, 2 toys that walk off, 3 mushrooms by weight. Paint, Fabric, Glow, Cap, Neon, Neon2."""
    mats(s, 99); s.box((0, .46, 0), (2.4, .86, 1.0), 'plank'); s.box((0, .92, .04), (2.6, .08, 1.2), 'walnut'); s.box((0, .50, .53), (2.2, .62, .04), 'enam'); [gear(s, (q * 1.32, .42, .0), .42, .09, 'brass', 12, (0, 90, 0), spokes=5) for q in (-1, 1)]; [s.tube([(q * 1.2, .9, p), (q * 1.2, 2.5 + .3 * (p < 0), p)], .04, 'copper', n=5) for q in (-1, 1) for p in (-.55, .62)]; r = np.random.default_rng(i)
    for k in range(6):                          # the awning, strip by strip
        a, b = -1.42 + 2.84 * k / 6, -1.42 + 2.84 * (k + 1) / 6; m = ('enam2', 'cream')[k % 2]; P = [(2.84, -.75), (2.72, 0), (2.44, .80), (2.20, .86)]; s.rings([[(x, y, z) for y, z in P] + [(x, y - .03, z - .01) for y, z in P[::-1]] for x in (a, b)], m, crease=20)
    [s.blob((x, 2.12, .84), .05, 'bulb', n=5, k=3) for x in np.linspace(-1.2, 1.2, 7)]; y = .96
    if i == 0:
        s.box((-.55, y + .12, 0), (1.1, .24, .5), 'iron'); s.box((-.55, y + .245, 0), (1.0, .02, .4), 'molten'); [(s.tube([(-1.0 + .15 * k, y + .30, -.34), (-1.0 + .15 * k, y + .30, .36)], .010, 'plank', n=3), [s.blob((-1.0 + .15 * k, y + .30, z), (.05, .045, .06), ('clay', 'verdi', 'gold')[(k + j) % 3], n=5, k=3) for j, z in enumerate((-.18, -.04, .10))]) for k in range(6)]; [s.blob((.30 + .20 * (k % 4), y + .08 + .11 * (k // 4), -.1 + .22 * ((k // 2) % 2)), (.11, .08, .11), 'clay', n=7, k=4) for k in range(8)]; s.tube([(.95, y, .3), (.95, y + .2, .3)], .08, 'enam', n=8)
    elif i == 1:
        [_at(s, (-1.0 + .28 * (k % 8), y, -.22 + .34 * (k // 8)), lambda: (s.lathe([(.06, 0), (.07, .08)], 'brass', n=6), s.lathe([(.06, .08), (.10, .20), (.05, .34 + .06 * (k % 3))], ('bulb', 'neon', 'neon2', 'bulb')[k % 4], n=7))) for k in range(16)]; [(s.tube([(x, 2.6, .1), (x, 2.2 - .1 * (k % 2), .1)], .01, 'iron', n=3), s.blob((x, 2.08 - .1 * (k % 2), .1), (.12, .15, .12), ('neon2', 'bulb', 'neon')[k], n=7, k=4)) for k, x in enumerate((-.7, 0, .7))]
    elif i == 2:
        for k in range(6):
            x, z = -.95 + .38 * k, -.15 + .3 * (k % 2); m = ('enam', 'verdi', 'enam2')[k % 3]
            with s.at((x, y, z), (0, 20 * (-1) ** k, 0)):
                s.box((0, .19, 0), (.15, .16, .11), m, bevel=.01); s.box((0, .33, 0), (.12, .11, .10), 'brass', bevel=.01); [s.tube([(q * .04, 0, 0), (q * .04, .11, 0)], .022, 'steel', n=5) for q in (-1, 1)]; [s.blob((q * .03, .345, .055), .016, 'bulb', n=4, k=3) for q in (-1, 1)]; s.tube([(.09, .2, -.02), (.15, .2, -.02)], .012, 'gold', n=4); s.tube([(0, .385, 0), (0, .43, 0)], .010, 'steel', n=3)
        s.box((.9, y + .08, .25), (.35, .16, .3), 'plank'); [gear(s, (.82 + .08 * k, y + .2, .25), .07, .02, ('gold', 'copper')[k % 2], 7, (60, 30 * k, 0)) for k in range(3)]
    else:
        [s.box((-.8 + .8 * k, y + .08, .05), (.70, .16, .70), 'plank') for k in range(3)]; [capped(s, (-1.05 + .8 * (k // 5) + .16 * (k % 3), y + .12, -.14 + .18 * (k % 5 // 2)), .10 + .02 * (k % 2), .13, .03, 0, 2, seed=k) for k in range(15)]; _at(s, (1.0, y, .32), lambda: (s.lathe([(.12, 0), (.13, .03), (.03, .06), (.02, .36)], 'brass', n=8), s.tube([(-.2, .36, 0), (.2, .36, 0)], .012, 'brass', n=4), [s.tube([(q * .2, .14, 0), (q * .2, .16, 0)], [.05, .09], 'gold', n=8) for q in (-1, 1)], [s.tube([(q * .2, .36, 0), (q * .2, .16, 0)], .006, 'gold', n=3) for q in (-1, 1)]))


@prop(F, 64)
def PosterPost(s):
    """A pillar for pasting things on, 3.6 high, a dome and a lamp on it. Paint, Fabric, Glow."""
    mats(s, 99); s.lathe([(.62, 0), (.64, .20), (.54, .26), (.54, 2.7), (.66, 2.76), (.70, 2.90), (.58, 3.0), (.30, 3.34), (.06, 3.42)], ['iron', 'iron', 'enam', 'brass', 'brass', 'enam', 'enam', 'enam'], n=14); s.blob((0, 3.56, 0), (.15, .19, .15), 'bulb', n=8, k=5); r = np.random.default_rng(9)
    for k in range(9):
        a = TAU * k / 9 + r.uniform(-.1, .1); y = (.95, 1.75, 2.25)[k % 3] + r.uniform(-.1, .1); w, h = r.uniform(.30, .42), r.uniform(.45, .62); B = np.linspace(-w, w, 4); s.mesh(np.array([((.55 + .008 * (k % 3)) * math.sin(a + b), yy, (.55 + .008 * (k % 3)) * math.cos(a + b)) for yy in (y - h / 2, y + h / 2) for b in B]), [(j, j + 1, j + 5, j + 4) for j in range(3)], ('cream', 'enam2', 'skyb', 'cream', 'clay')[k % 5], orient=False)
        s.box((.565 * math.sin(a), y + h * .22, .565 * math.cos(a)), (w * .85, .07, .02), 'night', rot=(0, math.degrees(a), 0)); gear(s, (.57 * math.sin(a), y - .06, .57 * math.cos(a)), .10, .015, ('enam', 'gold')[k % 2], 7, (0, math.degrees(a) + 180, 0))


@prop(F, 64, n=2, ground=None)
def Washing(s, i):
    """A line of washing between (-3, 0, 0) and (3, 0, 0): 0 shirts and a very long sock, 1 sheets and aprons. Paint, Fabric."""
    mats(s, 99); P = lambda t: vec(-3 + 6 * t, -.55 * 4 * t * (1 - t), 0); s.tube([P(t) for t in np.linspace(0, 1, 10)], .015, 'rope', n=3)
    for k in range((6, 4)[i]):
        t = (k + .7) / (6.4, 4.4)[i]; p = P(t); m = ('enam', 'cream', 'cloth', 'skyb', 'verdi', 'clay')[(k + i * 2) % 6]
        if i == 0 and k == 2:
            s.tube(bend([p, p + [0, -.8, .02], p + [.05, -1.7, 0], p + [.25, -1.8, .05]], 6), [.06, .07, .07, .07, .08, .08, .05], m, n=5)
        elif i == 0:
            s.sheet(lambda u, v: p + vec((u - .5) * (.8 if v < .3 else .5), -.75 * v, .04 * math.sin(u * 6 + v * 3 + k)), 4, 5, .03, m)
        else:
            s.sheet(lambda u, v: P(t + (u - .5) * .17) + vec(0, -1.15 * v, .09 * math.sin(v * 4 + u * 3 + k)), 4, 4, .02, m)
        [s.box(tuple(p + [q * .2, 0, 0]), (.03, .10, .04), 'plank') for q in (-1, 1)]


# ------------------------------------------------------------------ what the singing's woken up
@prop(F, 64, n=8, ground=None)
def AirBit(s, i):
    """Tools that get on with it by themselves: 0 a spanner, 1 a hammer, 2 an oil can (pours), 3 a paintbrush with paint on, 4 a cog, 5 a valve still lit, 6 a mug, 7 a teapot (pours). Glow, Paint, Neon."""
    mats(s, 99)
    if i == 0:
        s.box((0, 0, 0), (.07, .55, .035), 'steel'); s.ringtube((0, .34, 0), .10, .035, 'steel', n=9, k=4, arc=290, rot=(0, 0, 125)); s.ringtube((0, -.32, 0), .08, .03, 'steel', n=9, k=4)
    elif i == 1:
        s.tube([(0, -.35, 0), (0, .25, 0)], .03, 'plank', n=5); s.box((0, .30, 0), (.14, .14, .34), 'iron', bevel=.02); s.box((0, .30, .19), (.17, .17, .05), 'steel')
    elif i == 2:
        s.lathe([(.16, -.18), (.17, -.10), (.13, .04), (.05, .12)], 'copper', n=10); s.tube(bend([(.05, .02, 0), (.24, .10, 0), (.40, .22, 0)], 4), [.04, .03, .02, .014, .01], 'copper', n=5); s.ringtube((-.16, .02, 0), .10, .02, 'brass', n=8, k=3)
    elif i == 3:
        s.tube([(0, -.02, 0), (0, .50, 0)], [.02, .03], 'enam', n=5); s.box((0, -.08, 0), (.16, .12, .05), 'brass'); s.box((0, -.22, 0), (.15, .20, .05), 'cream', taper=(1, 1)); s.box((0, -.30, 0), (.155, .07, .06), 'neon')
    elif i == 4:
        gear(s, (0, 0, 0), .30, .08, 'gold', 11, spokes=5)
    elif i == 5:
        s.lathe([(.07, -.20), (.08, -.08), (.05, -.06)], 'brass', n=8); s.lathe([(.06, -.08), (.13, .06), (.10, .22), (.02, .28)], 'spirit', n=9); [s.tube([(q * .03, -.24, 0), (q * .03, -.18, 0)], .012, 'steel', n=3) for q in (-1, 1)]
    elif i == 6:
        mug(s, (0, -.12, 0), .10, 'copper')
    else:
        s.blob((0, 0, 0), (.20, .17, .20), 'enam', n=10, k=6); s.blob((0, .18, 0), .035, 'brass', n=5, k=3); s.tube(bend([(.16, -.02, 0), (.30, .04, 0), (.36, .16, 0)], 4), [.05, .04, .03, .026, .03], 'enam', n=6); s.ringtube((-.22, .01, 0), .11, .022, 'enam', n=9, k=3)


@prop(F, 64, n=4, ground=None)
def Clockwork(s, i):
    """Things with keys in their backs that somebody forgot to stop: 0 a bird, 1 a bat with a lamp in its feet, 2 a fish with cogs for scales, 3 a beetle. They face +z; their wings are out along x. Paint, Fabric, Glow, Neon."""
    mats(s, 99); key = lambda c: (s.tube([c, (c[0], c[1] + .12, c[2])], .014, 'steel', n=4), [s.ringtube((c[0] + q * .05, c[1] + .15, c[2]), .045, .014, 'gold', n=7, k=3) for q in (-1, 1)])
    if i == 0:
        s.blob((0, 0, 0), (.13, .13, .24), 'enam', n=9, k=6); s.blob((0, .12, .20), (.10, .10, .11), 'brass', n=8, k=5); s.spike((0, .11, .29), (0, .08, .46), .035, 'gold', n=5, steps=1); [s.blob((q * .07, .15, .25), .025, 'bulb', n=5, k=3) for q in (-1, 1)]; [s.sheet(lambda u, v: vec(q * (.10 + .62 * u), .05 + .10 * u, .16 - .34 * v * (1 - .55 * u) - .12 * u), 4, 3, .015, ('brass', 'copper')[0]) for q in (-1, 1)]; s.sheet(lambda u, v: vec((u - .5) * (.14 + .26 * v), .02, -.20 - .30 * v), 3, 2, .015, 'copper'); key((0, .12, -.05))
    elif i == 1:
        s.blob((0, 0, 0), (.13, .16, .13), 'iron', n=8, k=5); s.blob((0, .18, .04), (.10, .09, .09), 'iron', n=8, k=5); [s.spike((q * .05, .24, .03), (q * .10, .40, .02), .04, 'copper', n=4, steps=1) for q in (-1, 1)]; [s.blob((q * .04, .19, .125), .022, 'neon2', n=5, k=3) for q in (-1, 1)]; [s.sheet(lambda u, v: vec(q * (.08 + .85 * u), .10 + .12 * math.sin(math.pi * u) - (.34 * v * (1 - u) + .10 * v * abs(math.sin(u * 9.4))), 0), 6, 3, .012, 'cloth') for q in (-1, 1)]; [s.tube([(q * .08, .12, .01), (q * .50, .26, .01), (q * .93, .12, .01)], .014, 'brass', n=4) for q in (-1, 1)]; s.tube([(0, -.14, 0), (0, -.34, 0)], .012, 'steel', n=3); s.blob((0, -.44, 0), (.09, .12, .09), 'bulb', n=7, k=5); s.belt((0, -.34, 0), .06, .06, .04, .015, 'brass', n=7)
    elif i == 2:
        s.tube([(0, 0, -.38), (0, .02, -.20), (0, .03, .10), (0, .02, .34), (0, 0, .46)], [.03, .12, .19, .14, .03], 'copper', n=9, flat=(.55, 1.0), up=(1, 0, 0)); s.mesh(np.array([(0, 0, -.34), (0, .22, -.60), (0, 0, -.52), (0, -.22, -.60), (.02, 0, -.34)]), [(0, 1, 2), (0, 2, 3), (2, 1, 4), (3, 2, 4)], 'brass'); [gear(s, (q * .105, .03, .02), .08, .02, 'gold', 7, (0, 90, 0)) for q in (-1, 1)]; [gear(s, (q * .09, .02, -.14), .06, .02, 'steel', 7, (0, 90, 0)) for q in (-1, 1)]; [s.blob((q * .075, .06, .30), .03, 'bulb', n=6, k=4) for q in (-1, 1)]; [s.sheet(lambda u, v: vec(q * (.08 + .22 * u), -.02 - .08 * u, .14 - .16 * v - .08 * u), 2, 2, .012, 'brass') for q in (-1, 1)]; s.box((0, .20, 0), (.015, .10, .22), 'brass')
    else:
        s.blob((0, 0, -.06), (.20, .13, .24), 'enam', n=10, k=5); s.box((0, .10, -.08), (.014, .06, .40), 'brass'); s.blob((0, -.01, .20), (.11, .09, .10), 'iron', n=8, k=4); [s.blob((q * .06, .03, .28), .028, 'neon', n=5, k=3) for q in (-1, 1)]; [s.tube(bend([(q * .05, .03, .27), (q * .10, .14, .36), (q * .16, .12, .46)], 3), .010, 'steel', n=3) for q in (-1, 1)]; [s.tube([(q * .16, -.04, z), (q * .32, .02, z * 1.2), (q * .36, -.14, z * 1.3)], .014, 'steel', n=3) for q in (-1, 1) for z in (-.18, 0, .14)]; [s.sheet(lambda u, v: vec(q * (.12 + .46 * u), .12 + .10 * u, .06 - .22 * v - .10 * u), 3, 2, .010, 'glass') for q in (-1, 1)]; key((0, .12, -.12))


@prop(F, 64, n=2, ground=None)
def LampJelly(s, i):
    """A lamp that got away and grew: a bell of glass in a brass hoop, tentacles of neon under it: 0 1.1 across and 2.4 long, 1 .5 and 1.1. Glow, Neon, Neon2, Glass."""
    mats(s, 99); k = (1.0, .46)[i]
    with s.at((0, 0, 0), (0, 0, 0), k):
        s.lathe([(.55, 0), (.56, .14), (.48, .38), (.28, .56), (.06, .64)], 'spirit', n=13, cap0=False); s.lathe([(.05, .50), (.26, .44), (.42, .28), (.50, .04)], 'glass', n=13, cap0=False, cap1=False); s.ringtube((0, .0, 0), .55, .035, 'brass', n=16, k=4, rot=(90, 0, 0)); s.lathe([(.12, .60), (.15, .68), (.06, .80)], 'brass', n=8); s.blob((0, .22, 0), (.17, .20, .17), 'bulb', n=8, k=5)
        for a in np.arange(9) * TAU / 9:
            r = .46 if int(a * 9 / TAU) % 2 else .28; l = 1.5 if r > .4 else 1.9; s.tube([(r * math.cos(a) * (1 - .3 * t) + .10 * math.sin(t * 7 + a), -l * t, r * math.sin(a) * (1 - .3 * t) + .10 * math.cos(t * 6 + a)) for t in np.linspace(0, 1, 7)], [.030, .028, .024, .020, .016, .012, .004], ('neon', 'neon2')[int(a * 9 / TAU) % 2], n=4)
        for a in np.arange(12) * TAU / 12:
            s.blob((.56 * math.cos(a), .02, .56 * math.sin(a)), .040, 'gold', n=4, k=3)


@prop(F, 64, n=3, ground=None)
def SongNote(s, i):
    """A note the gold's just sung, still warm: 0 one with a tail, 1 a pair, 2 a clef that's lost its stave. About .5 high. Glow."""
    mats(s, 99)
    if i == 0:
        s.blob((-.06, -.18, 0), (.11, .085, .05), 'spirit', n=8, k=4, rot=(0, 0, 20)); s.box((.035, .05, 0), (.03, .46, .03), 'spirit'); s.tube(bend([(.04, .27, 0), (.16, .16, 0), (.14, .0, 0)], 4), [.04, .035, .025, .015, .004], 'spirit', n=4)
    elif i == 1:
        [s.blob((x, y, 0), (.10, .08, .05), 'spirit', n=8, k=4, rot=(0, 0, 20)) for x, y in ((-.20, -.20), (.12, -.14))]; s.box((-.115, .03, 0), (.03, .46, .03), 'spirit'); s.box((.205, .08, 0), (.03, .44, .03), 'spirit'); s.box((.045, .28, 0), (.36, .075, .03), 'spirit', rot=(0, 0, 9))
    else:
        s.tube([(.09 * math.sin(t) * (1 + t * .12) - .02, -.10 + .062 * t - .02 * math.cos(t), 0) for t in np.linspace(0, 6.6, 15)], .028, 'spirit', n=4); s.tube([(.02, .34, 0), (.0, -.30, 0)], .022, 'spirit', n=4); s.blob((-.04, -.31, 0), .045, 'spirit', n=6, k=4)


@prop(F, 64, n=3)
def Tinman(s, i):
    """A clockwork hand about the place, 1.2 high: 0 with a tray of mugs, 1 with a broom, 2 with a bucket and a smile. Faces +z. Paint, Fabric, Glow."""
    mats(s, 99); s.lathe([(.12, .22), (.24, .30), (.27, .52), (.22, .74), (.09, .80)], 'enam', n=11); s.belt((0, .50, 0), .27, .27, .05, .014, 'brass', n=11); gear(s, (0, .60, .235), .06, .02, 'gold', 7, BACK); s.tube([(0, .78, 0), (0, .86, 0)], .045, 'steel', n=6); s.box((0, .99, 0), (.30, .26, .26), 'brass', bevel=.04); [s.tube([(q * .07, 1.01, .12), (q * .07, 1.01, .15)], .045, 'iron', n=8) for q in (-1, 1)]; [s.blob((q * .07, 1.01, .15), (.032, .032, .012), 'bulb', n=7, k=3) for q in (-1, 1)]; s.tube(bend([(-.06, .91, .135), (0, .885, .14), (.06, .91, .135)], 3), .010, 'night', n=3); s.tube([(0, 1.12, 0), (.03, 1.24, 0)], .010, 'steel', n=3); s.blob((.03, 1.26, 0), .028, 'spirit', n=5, k=3)
    [s.tube([(q * .10, .26, 0), (q * .11, .06, .01)], .035, 'steel', n=5) for q in (-1, 1)]; [s.blob((q * .11, .05, .05), (.07, .05, .12), 'iron', n=7, k=3) for q in (-1, 1)]; arm = lambda P: (s.tube(bend(P, 4), .030, 'steel', n=5), s.blob(P[-1], .05, 'brass', n=6, k=4))
    if i == 0:
        [arm([(q * .23, .68, 0), (q * .34, .58, .16), (q * .20, .64, .36)]) for q in (-1, 1)]; s.box((0, .68, .42), (.56, .025, .34), 'tin'); [mug(s, (x, .69, z), .045, 'copper') for x, z in ((-.17, .36), (.02, .48), (.18, .37))]; bottle(s, (-.03, .69, .34), .24, .04)
    elif i == 1:
        arm([(.23, .68, 0), (.34, .60, .14), (.18, .62, .28)]); arm([(-.23, .68, 0), (-.20, .48, .20), (.10, .44, .26)]); s.tube([(.24, .92, .24), (.02, .16, .34)], .022, 'plank', n=5); s.box((.0, .08, .35), (.30, .18, .10), 'rope', rot=(0, 0, 12), taper=(.6, .8))
    else:
        arm([(.23, .68, 0), (.36, .52, .04), (.36, .36, .08)]); arm([(-.23, .68, 0), (-.40, .80, .06), (-.36, 1.02, .10)]); _at(s, (.36, .06, .08), lambda: (s.lathe([(.09, 0), (.13, .22)], 'enam2', n=9, cap1=False), s.tube([(0, .17, 0), (0, .18, 0)], .115, 'spirit', n=9), s.ringtube((0, .22, 0), .12, .010, 'steel', n=9, k=3, arc=180)))


@prop(F, 64, n=2, ground=None)
def ToyBalloon(s, i):
    """A balloon that's off by itself with something tied to it: 0 a tin duck, 1 a letter. Paint, Fabric."""
    mats(s, 99); s.blob((0, .5, 0), (.24, .30, .24), 'enam', n=10, k=7); s.spike((0, .20, 0), (0, .27, 0), .05, 'enam', n=5, steps=1); s.tube(bend([(0, .20, 0), (.05, -.15, .02), (0, -.5, 0)], 4), .008, 'rope', n=3)
    if i == 0:
        s.blob((0, -.62, 0), (.12, .10, .17), 'gold', n=8, k=5); s.blob((0, -.48, .12), (.07, .07, .08), 'gold', n=7, k=5); s.box((0, -.49, .22), (.07, .025, .08), 'clay'); [s.blob((q * .04, -.46, .17), .014, 'night', n=4, k=3) for q in (-1, 1)]
    else:
        s.box((0, -.60, 0), (.30, .20, .015), 'cream'); s.slab([(-.15, .10), (.15, .10), (0, -.02)], .012, 'cream', c=(0, -.60, .010)); s.blob((0, -.60, .02), .028, 'enam2', n=6, k=3)


# ------------------------------------------------------------------ what holds the cogs up
STAYED = [n for n, (x, z, y, R, well) in COGS.items() if not well and math.hypot(x, z) + R > 50]          # (near enough to the wall to stand on it)


@prop(F, 32, n=len(STAYED), ground=None)
def CogStay(s, i):
    """The girders under a cog, from its hub out to the shaft's wall (in the hub's own place)."""
    mats(s, 99); x, z, y, R, well = COGS[STAYED[i]]; c, b = math.hypot(x, z), math.degrees(math.atan2(x, z)) % 360
    for d in (-17, 17):
        q = b + d; w = wall_r(q, y - 10); a = vec(x, y - 3.0, z) + (pt(q, w) * [1, 0, 1] - vec(x, 0, z)) * .30; e = pt(q, w + .4, y - 10.5); lattice(s, a, e, 1.1, .9, max(3, int(np.linalg.norm(e - a) / 2.2)), r=.13, rb=.06); f = pt(q, wall_r(q, y - 1.6) + .4, y - 1.8); s.tube([vec(x, y - 1.8, z) + (f * [1, 0, 1] - vec(x, 0, z)) * .55, f], .22, 'iron', n=5); s.box(tuple(e), (2.4, 2.6, .8), 'iron', rot=(0, q, 0))


@prop(F, 32, n=2, ground=None)
def Cables(s, i):
    """The cables the middle of the town hangs by, a bulb every few metres of them (in the hub's own place): 0 from the square's rim up to the crown's, 1 from the crown's to the top of the derrick, with stays to the nest and the dock. Glow."""
    mats(s, 99); L = []
    if i == 0:
        L = [(pt(b, 25.6, .2), pt(b, 16.5, 41.0), .11) for b in np.arange(8) * 45 + 22.5]
    else:
        L = [(pt(b, 16.4, 44.2), pt(b, 4.6, 100.0), .10) for b in np.arange(6) * 60 + 45 if abs(off_(b, 45)) > 20] + [(pt(b, 8.3, 57.2), pt(b, 4.0, 98.0), .07) for b in (0, 90, 180, 270)] + [((5.6 + q * 8.6, 44.2, 37.0), (5.6 + q * 2.4, 66.6, 36.7 - q * .6), .10) for q in (-1, 1)]
    for a, b, r in L:
        a, b = np.array(a, float), np.array(b, float); l = np.linalg.norm(b - a); s.tube([a, b], r, 'iron', n=4); s.blob(a, r * 3, 'brass', n=6, k=4); s.blob(b, r * 3, 'brass', n=6, k=4)
        for k in range(1, int(l / 4.5)):
            p = a + (b - a) * k * 4.5 / l; s.tube([p, p - [0, .25, 0]], .03, 'iron', n=3); s.blob(p - [0, .42, 0], (.15, .20, .15), 'bulb', n=6, k=4)


def off_(a, b):
    return (a - b + 180) % 360 - 180


# ------------------------------------------------------------------ what wires and lamps are tied up with (lay_hang.py)
@prop(F, 16, n=2, ground=None)
def Tie(s, i):
    """0 a metre of wire along z, from 0: two strands, twisted; 1 what it's bolted to at the far end: a cup and a wing nut, its back at z 0."""
    mats(s, 99)
    if i == 0:
        [s.tube([(q * .008, 0, 0), (0, q * .008, .25), (-q * .008, 0, .5), (0, -q * .008, .75), (q * .008, 0, 1)], .007, 'iron', n=3, cap0=False, cap1=False) for q in (-1, 1)]
    else:
        with s.at((0, 0, 0), (-90, 0, 0)):
            s.lathe([(.050, -.02), (.050, .006), (.034, .016), (.018, .020), (.016, .050), (.001, .052)], 'brass', n=8)
        [s.blob((q * .030, 0, -.040), (.024, .015, .006), 'copper', n=6, k=4) for q in (-1, 1)]
