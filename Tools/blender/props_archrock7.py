"""World 2's hub, part 7 (family Archrock): the ways out of town. Six mouths for the tunnels to its streets, each saying where it goes before you've read the
board, and the arch home.

A mouth is seen from -z and its tunnel runs to +z: a hole 4.4 wide and 4.4 high standing on y 0. The rock's own hole round it is 5.5 by 4.95, so each has blocks
behind it to close that. The game hangs a board in front of it, 6.7 to 8.1 up and 1.2 out, 6.6 wide: whatever stands there stands behind or beside that."""
import math

import numpy as np

from land import noise
from people import dk, lt
from props import prop
from props_archrock import F, TAU, mats
from props_archrock2 import star
from props_archrock3 import glyphs
from props_archrock4 import disc, lantern, two
from props_starfall2 import crescent
from props_street import cog, wheel
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec


def blocks(s, mat='trock3', out=3.75, top=5.85, z=.10, deep=.62):
    """What fills the rock's hole behind a mouth's front: rough stones, up the sides and over the top."""
    r = np.random.default_rng(int(out * 100 + top * 10))
    for q in (-1, 1):
        y = -.35
        while y < top - .1:
            h = min(r.uniform(.75, 1.15), top - y); w = out - 2.24; s.box((q * (2.24 + w / 2 + r.uniform(0, .05)), y + h / 2, z + r.uniform(-.06, .06)), (w, h - .03, deep), mat, bevel=.06); y += h
    x = -2.5
    while x < 2.45:
        w = min(r.uniform(.9, 1.3), 2.5 - x); s.box((x + w / 2, (4.42 + top) / 2 + r.uniform(0, .04), z + r.uniform(-.06, .06)), (w - .03, top - 4.42, deep), mat, bevel=.06); x += w


def tangle(s, c, k=1.0, seed=0, n=10):
    """A tumbleweed, caught."""
    r = np.random.default_rng(seed); c = np.array(c, float)
    for j in range(n):
        a = r.normal(size=3); a /= np.linalg.norm(a); b = np.cross(a, r.normal(size=3)); b /= np.linalg.norm(b); d = np.cross(a, b); q = k * (.30 + .15 * r.random()); s.tube([c + a * k * .10 * math.sin(3 * t) + (b * math.cos(t) + d * math.sin(t)) * q for t in np.linspace(0, TAU * .86, 8)], .020 * k ** .5, 'bark' if j % 3 else 'hay', n=3)


def rivets(s, P, r=.05, mat='brassy'):
    [s.blob(p, (r, r, r * .7), mat, n=5, k=3) for p in P]


# ------------------------------------------------------------------ the six
def tumbleweed(s):
    """A covered wagon with no floor to it: hoops, torn canvas, a wheel either side, and the weeds that got this far."""
    blocks(s, 'trock3')
    hoop = lambda z, k=1.0, n=13: [vec(2.95 * k * math.copysign(abs(math.cos(a)) ** .62, math.cos(a)), 5.75 * k ** .5 * math.sin(a) ** .72 if a > 0 else 0, z) for a in np.linspace(0, math.pi, n)]
    Z = (-.18, -1.05, -1.95); K = (1.0, 1.02, 1.05)
    for z, k in zip(Z, K):
        s.tube(hoop(z, k), .085, 'pole', n=5)
    r = np.random.default_rng(3)
    for j, (z0, z1, k0, k1) in enumerate(zip(Z, Z[1:], K, K[1:])):          # canvas between the hoops, sagging, torn at the front
        A, B = hoop(z0, k0, 17), hoop(z1, k1, 17); M = [(a + b) / 2 - vec(a[0], 0, 0) * .035 - vec(0, .13, 0) * (a[1] > 1) for a, b in zip(A, B)]
        for i in range(2 if j else 1, 15 if j else 16):
            up = 1.02; f = lambda p: p * vec(up, 1.012, 1); a0, a1, m0, m1, b0, b1 = (f(p) for p in (A[i], A[i + 1] if i + 1 < 17 else A[i], M[i], M[min(16, i + 1)], B[i], B[min(16, i + 1)]))
            if j and i in (5, 11):
                b0 = lerp(b0, m0, .8); b1 = lerp(b1, m1, .55)          # a tear
            two(s, [a0, a1, m1, m0, b0, b1], [(0, 1, 2, 3), (3, 2, 5, 4)], 'cloth', .02)
    F0 = [p * vec(1.03, 1.02, 1) - [0, 0, .10] for p in hoop(Z[2], K[2], 25)]          # its front, gathered in and hanging in tatters
    for i in range(24):
        a, b = F0[i], F0[i + 1]; o = lambda p, k: p + (vec(0, 2.9, p[2]) - p) * vec(1, 1, 0) * k; k0 = .17 + .05 * math.sin(i * 2.1) if a[1] > 4 else .10 + .04 * math.sin(i * 1.7); two(s, [a, b, o(b, k0 * .8), o((a + b) / 2, k0 * 1.45), o(a, k0 * .8)], [(0, 1, 2, 3, 4)], 'cloth', .02)
    for q in (-1, 1):
        with s.at((q * 3.55, 1.02, -1.25), (q * 5, 90 + q * 14, 4)):
            wheel(s, (0, 0, 0), 1.28)
        s.box((q * 3.1, 1.5, -1.05), (.16, 1.1, 1.95), 'plank', rot=(0, 0, q * -4)); s.box((q * 3.16, 2.1, -1.05), (.10, .14, 2.1), 'rustm', rot=(0, 0, q * -4)); s.box((q * 3.14, .92, -1.05), (.10, .12, 2.1), 'rustm', rot=(0, 0, q * -4)); lantern(s, (q * 2.55, 3.35, -2.12), .46)
        s.tube([(q * 2.75, 4.3, -2.0), (q * 2.55, 4.05, -2.14), (q * 2.55, 3.80, -2.12)], .02, 'iron', n=3)
    tangle(s, (3.35, .52, -2.35), 1.25, 1, 13); tangle(s, (-3.6, 2.45, -1.55), .8, 2); tangle(s, (-3.9, .36, -2.1), .85, 3); tangle(s, (2.4, 5.55, -1.2), .75, 4)


def coyote(s):
    """Two coyotes cut from the rock, howling at the moon the way in goes through."""
    blocks(s, 'trock3')
    c0, r0, c1, r1 = vec(0, 2.35, 0), 3.05, vec(-.42, 2.75, 0), 4.15; n = 22; A = np.linspace(math.radians(-28), math.radians(208), n)          # the moon: thick over the top left, thin at its horns
    ring = []
    for a in A:
        i, o = c0 + vec(math.cos(a), math.sin(a), 0) * r0, c1 + vec(math.cos(a), math.sin(a), 0) * r1; i[0] = math.copysign(max(abs(i[0]), 2.24), i[0]) if i[1] < 4.42 else i[0]; o = i + (o - i) * max(.12, math.sin((a - A[0]) / (A[-1] - A[0]) * math.pi) ** .5); ring.append([i + [0, 0, .1], i + [0, 0, -.78], o + [0, 0, -.62], o + [0, 0, .1]])
    s.rings(ring, 'trock2', crease=20)
    for k, (a, q, r) in enumerate(((60, .5, .20), (95, .42, .28), (118, .62, .15), (140, .45, .22), (165, .5, .16), (30, .5, .13))):          # its craters
        t = math.radians(a); i, o = c0 + vec(math.cos(t), math.sin(t), 0) * r0, c1 + vec(math.cos(t), math.sin(t), 0) * r1; p = lerp(i, o, q); s.ringtube((p[0], p[1], -.72), r, .045, 'trock2', n=9, k=4); s.blob((p[0], p[1], -.67), (r * .8, r * .8, .04), 'spirit', n=8, k=3)
    for q in (-1, 1):
        with s.at((q * 3.55, 0, -1.25), (0, q * 24, 0), 1.0):
            m = 'trock'; f = q          # (it looks up and in; its tail's on the outside)
            s.box((0, .16, .05), (1.75, .44, 2.05), 'trock3', bevel=.10)
            s.loft([((0, .38, .55), .62, .62), ((0, .95, .52), .70, .66), ((0, 1.75, .28), .58, .52), ((0, 2.45, .02), .50, .46), ((0, 3.05, -.10), .36, .36), ((0, 3.45, -.16), .33, .32)], m, n=9)          # haunches, back, neck
            for g in (-1, 1):
                s.tube([(g * .30, 2.15, -.22), (g * .30, 1.2, -.50), (g * .30, .42, -.52)], [.19, .15, .14], m, n=6); s.blob((g * .30, .44, -.66), (.17, .11, .25), 'trock3', n=6, k=4); s.blob((g * .52, .82, .42), (.30, .50, .58), m, n=7, k=5); s.blob((g * .56, .44, -.02), (.18, .12, .34), 'trock3', n=6, k=4)
            s.blob((0, 3.62, -.20), (.38, .36, .40), m, n=8, k=5); s.tube([(0, 3.70, -.38), (0, 4.10, -.78), (0, 4.42, -1.04)], [.25, .18, .12], m, n=6, flat=(1, .8)); s.tube([(0, 3.52, -.46), (0, 3.80, -.86), (0, 4.0, -1.04)], [.16, .11, .06], 'trock3', n=5, flat=(1, .7)); s.blob((0, 4.46, -1.08), (.10, .09, .09), 'night', n=5, k=3)          # its muzzle up, its jaw open
            [s.spike((g * .22, 3.80, -.02), (g * .34, 4.10, .52), .15, 'trock3', n=4, steps=2, flat=(1, .55)) for g in (-1, 1)]; [s.blob((g * .24, 3.86, -.40), (.07, .05, .05), 'spirit', n=6, k=3) for g in (-1, 1)]
            s.tube([(0, .55, 1.0), (f * .55, .50, 1.35), (f * 1.05, .62, 1.05), (f * 1.2, .98, .72)], [.18, .24, .22, .06], 'trock2', n=6)
            [s.tube([(-.12 * k, 2.55 - .32 * k, -.42 - .05 * k), (0, 2.38 - .32 * k, -.50 - .04 * k), (.12 * k, 2.55 - .32 * k, -.42 - .05 * k)], .05, 'trock2', n=4) for k in (1, 2, 3)]
    glyphs(s, [(-3.05, 5.35, 1), (3.0, 5.15, 4)], -.30, .52)


def copper(s):
    """The mine's own way in: timbers as thick as you are, copper plates bolted over the joints, a gear that used to turn something."""
    blocks(s, 'trock3', 3.6, 5.6)
    for z, w in ((-.42, .56), (-1.55, .60)):
        [s.box((q * (2.58 + (.06 if z < -1 else 0)), 2.28, z), (w, 4.8, w), 'pole', rot=(0, 0, q * 1.6), bevel=.05) for q in (-1, 1)]; s.box((0, 4.86, z), (6.7, .62, w + .04), 'pole', bevel=.05)
        [s.tube([(q * 2.55, 3.35, z), (q * 1.55, 4.60, z)], .15, 'pole', n=4) for q in (-1, 1)]
    [s.box((q * 2.75, 5.22, -.98), (.42, .22, 1.7), 'wood', rot=(0, 0, 0)) for q in (-1, 0, 1)]
    for q in (-1, 1):
        s.box((q * 2.64, 4.78, -1.90), (1.05, .95, .08), 'tcopper', bevel=.03); rivets(s, [(q * 2.64 + a * .42, 4.78 + b * .36, -1.95) for a in (-1, 1) for b in (-1, 1)], .06); s.box((q * 2.66, .32, -1.58), (.74, .70, .74), 'tcopper', bevel=.04); rivets(s, [(q * 2.66 + a * .28, .5, -1.97) for a in (-1, 1)], .05)
        s.tube([(q * 2.66, 3.95, -1.86), (q * 2.66, 4.0, -2.22)], .035, 'iron', n=4); lantern(s, (q * 2.66, 3.42, -2.22), .52)
        for k, (x, z, h, r) in enumerate(((3.5, -1.0, .95, .20), (3.85, -.55, 1.5, .24), (3.3, -1.75, .6, .15), (4.15, -1.0, .75, .18), (3.7, -1.45, 1.1, .17))):          # what they were digging for
            s.gem((q * x, h * .42, z), r, h, 'crystal' if k % 2 else 'spirit', n=6, rot=(8 * (k - 2), 0, -q * (6 + 7 * k)))
        s.blob((q * 3.65, .12, -1.0), (.85, .30, .75), 'trock3', n=8, k=4)
    with s.at((0, 5.55, -1.72)):
        cog(s, (0, 0, 0), 1.02, .20, (0, 0, 0), 'tcopper', 12); s.ringtube((0, 0, -.12), .62, .05, 'brassy', n=16, k=4); s.blob((0, 0, -.14), (.24, .24, .16), 'brassy', n=8, k=4)
        for q in (-1, 1):          # crossed picks
            with s.at((0, 0, -.24 - .05 * q), (0, 0, q * 52)):
                s.tube([(0, -1.25, 0), (0, 1.05, 0)], .055, 'wood', n=5); s.tube(bend([(-.62, .82, 0), (0, 1.08, 0), (.62, .82, 0)], 6), [.02, .06, .085, .09, .085, .06, .02], 'iron', n=4)
    for q in (-1, 1):          # rails, going in
        s.box((q * .62, .10, -1.9), (.09, .12, 4.6), 'iron'); s.box((q * .62, .17, -1.9), (.14, .04, 4.6), 'tin')
    [s.box((0, .04, z), (1.75, .09, .24), 'wood', rot=(0, (-1) ** k * 2, 0)) for k, z in enumerate(np.arange(-4.0, .4, .72))]


def ironline(s):
    """The railway's: brick piers with signals on them, a riveted iron arch, and the front of an engine that never came out."""
    blocks(s, 'tstone', 3.7, 5.7)
    for q in (-1, 1):
        s.box((q * 3.05, .30, -.55), (1.62, .80, 1.35), 'tstone', bevel=.05); s.box((q * 3.05, 3.05, -.52), (1.30, 5.0, 1.10), 'tbrick' if 'tbrick' in s.paints else 'tstone', bevel=.02); s.box((q * 3.05, 5.66, -.52), (1.62, .26, 1.42), 'tstone', bevel=.04); s.box((q * 3.05, 5.92, -.52), (1.30, .28, 1.10), 'iron', bevel=.05)
        for y in (1.35, 3.05, 4.75):
            s.box((q * 3.05, y, -.54), (1.40, .16, 1.20), 'iron'); rivets(s, [(q * 3.05 + a * .5, y, -1.16) for a in (-1, 0, 1)], .055)
        s.tube([(q * 3.75, 5.9, -.52), (q * 3.78, 9.4, -.52)], [.12, .08], 'iron', n=6); s.blob((q * 3.78, 9.5, -.52), (.13, .18, .13), 'brassy', n=6, k=4)          # a signal
        with s.at((q * 3.78, 8.75, -.60), (0, 0, q * (-24 if q > 0 else 8))):
            s.box((q * .95, 0, 0), (1.7, .30, .05), 'red' if q > 0 else 'white', bevel=.02); s.box((q * 1.45, 0, -.01), (.14, .31, .06), 'white' if q > 0 else 'red')
        s.box((q * 3.78, 8.75, -.70), (.34, .62, .10), 'night', bevel=.02); s.blob((q * 3.78, 8.92, -.76), (.12, .12, .07), 'redglow' if q > 0 else 'iron', n=8, k=4); s.blob((q * 3.78, 8.60, -.76), (.12, .12, .07), 'spirit' if q < 0 else 'iron', n=8, k=4)
        s.box((q * 3.05, 3.9, -1.30), (.42, .42, .30), 'iron', bevel=.03); s.blob((q * 3.05, 3.9, -1.48), (.15, .15, .09), 'glow', n=8, k=4); [s.box((q * 3.05, 3.9 - .30 * k, -1.36), (.5 - .1 * k, .05, .3), 'iron') for k in (0,)]
    # the arch: a band of iron over a ring of stones
    c, R, half = vec(0, 1.12, 0), 3.34, math.radians(41)
    for k in range(9):
        a0, a1 = -half + (k + .03) * 2 * half / 9, -half + (k + .97) * 2 * half / 9; P = lambda a, r, z: c + vec(r * math.sin(a), r * math.cos(a), z); s.rings([[P(a0, R, z), P(a1, R, z), P(a1, R + (1.0 if k == 4 else .82), z), P(a0, R + (1.0 if k == 4 else .82), z)] for z in (.1, -.62 if k != 4 else -.75)], 'tstone', crease=10)
    arc = lambda r, z, n=13, h=half: [c + vec(r * math.sin(a), r * math.cos(a), z) for a in np.linspace(-h, h, n)]
    s.rings([[p + [0, .10, 0], p + [0, .10, -.16], p + [0, -.06, -.16], p + [0, -.06, 0]] for p in arc(R + .86, -.60)], 'iron', crease=15); rivets(s, [p + [0, 0, -.18] for p in arc(R + .88, -.60, 17)], .05)
    with s.at((0, 5.42, -.55)):          # the engine's face
        s.tube([(0, 0, .3), (0, 0, -.62)], [1.06, 1.06], 'iron', n=16); s.ringtube((0, 0, -.62), 1.03, .075, 'brassy', n=18, k=5); s.tube([(0, 0, -.62), (0, 0, -.72)], [.92, .86], 'dkiron' if 'dkiron' in s.paints else 'night', n=16); rivets(s, [(.90 * math.cos(a), .90 * math.sin(a), -.70) for a in np.arange(12) * TAU / 12], .045)
        s.tube([(0, .10, -.70), (0, .10, -1.10)], [.40, .46], 'brassy', n=12); s.blob((0, .10, -1.08), (.39, .39, .13), 'glow', n=12, k=4); s.slab(star(.17), .04, 'red', c=(0, -.62, -.76)); [s.tube([(q * .62, -.45, -.70), (q * .62, .45, -.70)], .035, 'brassy', n=4) for q in (-1, 1)]


def thunder(s):
    """The mesa's: two leaning stones with copper round their heads, a stone cloud between them, and what jumps across."""
    blocks(s, 'trock3', 3.9, 5.5)
    bolt = [(-2.95, 8.55, -.95), (-2.2, 8.95, -1.0), (-1.55, 8.40, -.9), (-.75, 9.05, -1.05), (0, 8.55, -.95), (.7, 9.15, -1.0), (1.45, 8.50, -.9), (2.15, 8.90, -1.0), (2.95, 8.55, -.95)]
    s.tube([vec(*p) for p in bolt], [.05, .075, .06, .085, .06, .085, .06, .075, .05], 'spirit', n=4); s.tube([vec(*p) for p in ((-.75, 9.05, -1.05), (-.35, 9.55, -1.0), (-.1, 9.45, -1.0), (.2, 9.95, -.95))], [.05, .045, .035, .01], 'spirit', n=3)
    for q in (-1, 1):
        w = lambda y: 1.0 - .055 * y; X = lambda y: q * (3.42 - .062 * y); R = []
        for k, y in enumerate((-.4, .9, 2.4, 3.9, 5.4, 6.7, 7.5)):
            a = w(y) * (.98 + .10 * ((k * 7 + (q > 0)) % 3 - 1) * .8); d = .74 * (1 - .035 * y); R.append([(X(y) + a * dx, y, -.72 + d * dz) for dx, dz in ((-.8, -1), (.55, -1), (.92, -.35), (.88, .7), (-.5, .95), (-.95, .25))])
        for i, m in enumerate(('trock3', 'trock', 'trock', 'trock2', 'trock', 'trock3')):
            s.rings(R[i:i + 2], m, crease=14, cap0=False, cap1=i == 5)
        crack = [(X(.9) - q * .1, .9), (X(1.7) + q * .22, 1.7), (X(2.2) - q * .18, 2.2), (X(3.3) + q * .15, 3.3), (X(3.8) - q * .20, 3.8), (X(5.2) + q * .06, 5.2)]; s.tube([(x, y, -.72 - .76 * (1 - .035 * y)) for x, y in crack], [.03, .08, .06, .09, .06, .02], 'spirit', n=4, flat=(1, .5))
        for k in range(5):          # copper round its head
            y = 6.35 + .24 * k; s.ringtube((X(y), y, -.72), .86 - .025 * k, .085, 'tcopper', n=12, k=5, rot=(90, 0, 0), sy=.86)
        s.tube([(X(7.4), 7.4, -.72), (X(7.4), 8.25, -.86)], [.16, .08], 'brassy', n=6); s.blob((X(7.4) - q * .02, 8.5, -.90), (.30, .30, .30), 'tcopper', n=10, k=6); s.ringtube((X(7.4), 8.1, -.86), .24, .04, 'brassy', n=10, k=4, rot=(90, 0, 0))
    for x, y, z, a in ((-1.95, 5.15, -.50, .62), (-1.15, 5.55, -.62, .74), (-.25, 5.72, -.72, .82), (.75, 5.62, -.66, .78), (1.65, 5.25, -.54, .66), (-.75, 5.02, -.78, .58), (.35, 5.0, -.82, .62), (1.2, 4.98, -.72, .52), (-1.6, 4.92, -.66, .48)):          # the cloud
        s.blob((x, y, z), (a, a * .72, a * .72), 'trock2', n=9, k=5)
    [s.tube([(x0 + .06 * a * math.cos(a) * f, y0 + .06 * a * math.sin(a), z0) for a in np.linspace(.5, 3.2 * math.pi, 16)], .05, 'trock3', n=4) for x0, y0, z0, f in ((-1.1, 5.4, -1.34, 1), (.75, 5.45, -1.42, -1))]
    [s.spike((x, 4.62, -.95), (x + .10, 4.62 - h, -.95), .07, 'crystal', n=4, steps=1) for x, h in ((-1.4, .22), (-.6, .3), (.1, .2), (.9, .3), (1.5, .2))]


def lonesome(s):
    """The bend's: the ribs of a boat that went round it once too often, her bell still hanging, her net full of what lights the water."""
    blocks(s, 'trock3')
    rib = lambda z, k=1.0: bend([vec(q_ * k, y, z) for q_, y in ((2.62, -.2), (3.35, 1.5), (3.30, 3.2), (2.35, 5.0), (.18, 6.35))], 9)
    for j, z in enumerate((-.30, -1.05, -1.80, -2.55)):
        k = 1.0 - .02 * j; cut = (10, 10, 9, 8)[j]
        for q in (-1, 1):
            P = [p * vec(q, 1, 1) for p in rib(z, k)][:cut if q > 0 else 10]; n = len(P); s.tube(P, [.21 - .010 * i for i in range(n)], 'pole', n=5, flat=(1, 1.25))
    s.tube([(0, 6.28, .2), (0, 6.38, -1.2), (0, 6.22, -2.6), (0, 6.62, -3.15), (0, 7.15, -3.30)], [.22, .24, .22, .19, .12], 'pole', n=6)          # her keel, and the stem
    r = np.random.default_rng(5)
    for q in (-1, 1):          # what's left of her planks
        for i, (a, z0, z1) in enumerate(((1, .1, -2.3), (2, .1, -2.7), (3, .1, -1.4), (5, .1, -2.0), (6, .1, -2.7), (7, .1, -1.2))):
            if (i + (q > 0)) % 5 == 4:
                continue
            A, B = rib(z0)[a] * vec(q, 1, 1), rib(z1)[a] * vec(q, 1, 1); t = rib(0)[a + 1] - rib(0)[a - 1]; t = t / np.linalg.norm(t) * vec(q, 1, 1); o = vec(t[1], -t[0], 0) * q * .20; h = t * .27
            s.rings([[p + o - h, p + o + h, p + o * 1.35 + h, p + o * 1.35 - h] for p in (A, lerp(A, B, .5) + o * .1, B)], 'thull', crease=15)
    s.tube([(0, 6.1, -2.35), (0, 5.72, -2.35)], .03, 'iron', n=4)
    with s.at((0, 5.12, -2.35)):
        s.lathe([(.05, .60), (.17, .54), (.23, .32), (.31, .08), (.36, 0), (.30, -.01), (.10, .30)], 'brassy', n=12); s.tube([(0, .28, 0), (.05, -.08, 0)], .03, 'iron', n=4); s.blob((.05, -.12, 0), .06, 'iron', n=6, k=4)
    for q in (-1, 1):
        s.tube([(q * 2.45, 4.55, -2.2), (q * 2.35, 4.2, -2.75), (q * 2.35, 3.86, -2.75)], .022, 'iron', n=3); lantern(s, (q * 2.35, 3.40, -2.75), .48, 'spirit')
    # her net, over the left side, with floats in it; her anchor on the right
    N = lambda u, v: vec(-3.62 - .22 * math.sin(u * math.pi) - .30 * v, 4.1 - 3.6 * v + .25 * math.sin(u * 6), -.4 - 2.2 * u)
    for u in np.linspace(0, 1, 6):
        s.tube([N(min(1, max(0, u + .1 * math.sin(v * 9))), v) for v in np.linspace(0, 1, 7)], .016, 'rope', n=3)
    for v in np.linspace(.05, 1, 6):
        s.tube([N(u, v) for u in np.linspace(0, 1, 6)], .016, 'rope', n=3)
    for u, v in ((.2, .35), (.65, .55), (.4, .85), (.85, .25), (.9, .9)):
        s.blob(N(u, v) + [-.10, 0, 0], .15, 'spirit' if v > .5 else 'glass', n=8, k=5)
    with s.at((3.95, 1.35, -1.5), (-8, 30, -16)):
        s.tube([(0, -1.2, 0), (0, 1.1, 0)], .085, 'iron', n=6); s.ringtube((0, 1.28, 0), .19, .045, 'iron', n=10, k=4); s.box((0, .85, 0), (1.05, .12, .12), 'wood'); s.tube(bend([(-.78, -.50, 0), (-.45, -1.05, 0), (0, -1.22, 0), (.45, -1.05, 0), (.78, -.50, 0)], 8), .075, 'iron', n=5); [s.spike((q * .74, -.60, 0), (q * .92, -.18, 0), .15, 'iron', n=4, steps=1, flat=(1, .5)) for q in (-1, 1)]
    s.tube(bend([(3.9, 2.6, -1.6), (3.5, 3.4, -1.9), (2.9, 4.3, -2.1), (1.2, 5.8, -2.3)], 8), .05, 'rope', n=4)


MOUTHS = [tumbleweed, coyote, copper, ironline, thunder, lonesome]


@prop(F, 64, n=6, ground=None)
def Mouth(s, i):
    """A tunnel's mouth: 0 Tumbleweed Row's, 1 Coyote Gulch's, 2 Copperbottom Mine's, 3 the Iron Line Railyard's, 4 Thunder Mesa's, 5 Lonesome Bend's. Seen from -z. Rock's three, Stone, Brick, Copper, Hull; Fabric, Glow, Crystal."""
    mats(s, 5); s.paint('tbrick', 'tile', C(1, 1, 1), slot='@Brick'); s.paint('redglow', 'glow', C(1, .28, .16), hot=C(1, .7, .5)); s.paint('dkiron', 'metal', C(.20, .21, .26)); MOUTHS[i](s)


# ------------------------------------------------------------------ home
@prop(F, 64, ground=None)
def HomeArch(s):
    """The arch home: a ring of cut stones on two leaning pillars, inside a ranch gate twice as high with the sun coming up over it. Its hole is 4.2 by 5.7; you come
    out of it towards +z, and the board goes under its beam, 7.5 to 8.5 up. Slots: Rock's three, Pave, Copper, Glow, Spirit (the pictures), Paint."""
    mats(s, 5)
    s.rings([[(r * math.cos(a), y, r * .62 * math.sin(a)) for a in np.linspace(0, TAU, 19)[:-1]] for r, y in ((4.55, -.05), (4.45, .16))], 'tpave', cap0=False); s.rings([[(r * math.cos(a), y, r * .60 * math.sin(a)) for a in np.linspace(0, TAU, 19)[:-1]] for r, y in ((3.75, .16), (3.65, .30))], 'tpave', cap0=False)
    for q in (-1, 1):
        y, r = .2, np.random.default_rng(8 + q)
        for k, (h, w, m) in enumerate(((.85, 1.75, 'trock3'), (.70, 1.45, 'trock'), (.95, 1.55, 'trock'), (.55, 1.30, 'trock2'), (.80, 1.42, 'trock'))):          # stones, one on another
            x = q * (2.14 + w / 2 + .03 * k); s.box((x, y + h / 2, r.uniform(-.05, .05)), (w, h + .02, 1.55 - .07 * k), m, rot=(0, r.uniform(-5, 5), 0), bevel=.10); y += h
        s.tube([(q * 2.95 + .62 * math.cos(a), 2.95 + .035 * a, .72 * math.sin(a)) for a in np.linspace(0, TAU * 3, 26)], .055, 'rope', n=4)
    n = 9; c = vec(0, 3.42, 0)          # the ring over the top
    for k in range(n):
        a0, a1 = math.pi * (k + .03) / n, math.pi * (k + .97) / n; key = k == n // 2; ro = 3.42 if key else 3.12; P = lambda a, r, z: c + vec(r * math.cos(a) * .99, r * math.sin(a) * 1.02, z); d = .92 if key else .74
        s.rings([[P(a0, 2.16, z), P(a0, ro, z), P(a1, ro, z), P(a1, 2.16, z)] for z in (-d, d)], ('trock2', 'trock', 'trock3', 'trock')[k % 4] if not key else 'tcopper', crease=12)
    for f in (-1, 1):
        s.slab(star(.36, 8, .55), .08, 'spirit', c=(0, 6.18, f * .96))
        with s.at((0, 0, f * .80), (0, 0 if f > 0 else 180, 0)):
            glyphs(s, [(-2.95, 1.45, 4), (2.95, 1.45, 1), (-2.92, 3.55, 3), (2.92, 3.55, 2)], 0, .62); glyphs(s, [(2.66 * math.cos(a), 3.42 + 2.7 * math.sin(a), g) for a, g in ((2.55, 0), (1.05, 5), (2.1, 1), (.60, 4))], -.06, .46)
    for k in range(15):          # lamps all round the hole
        a = math.pi * k / 14; s.blob((2.10 * math.cos(a), 3.42 + 2.13 * math.sin(a), .80), .085, 'glow', n=6, k=4); s.blob((2.10 * math.cos(a), 3.42 + 2.13 * math.sin(a), -.80), .085, 'glow', n=6, k=4)
    [s.blob((q * 2.10, y, f * .80), .085, 'glow', n=6, k=4) for q in (-1, 1) for y in (.9, 1.7, 2.5) for f in (-1, 1)]
    # the ranch gate it stands in
    for q in (-1, 1):
        s.tube([(q * 4.42, -.3, 0), (q * 4.34, 4.6, 0), (q * 4.22, 9.45, 0)], [.36, .30, .26], 'pole', n=7); s.blob((q * 4.42, .10, 0), (.68, .36, .62), 'trock3', n=8, k=4); [s.ringtube((q * 4.30, y, 0), .33, .05, 'iron', n=10, k=4, rot=(90, 0, 0)) for y in (2.0, 6.4)]
        s.tube([(q * 4.3, 7.1, 0), (q * 3.2, 8.75, 0)], .13, 'pole', n=5); s.tube([(q * 4.3, 6.3, 0), (q * 4.85, 6.55, .1), (q * 5.1, 6.35, .1)], .04, 'iron', n=4); lantern(s, (q * 5.1, 5.72, .1), .60); s.slab([(a * .36, b * .36) for a, b in ((-.8, 1), (-1, .2), (-.75, -.7), (0, -1.05), (.75, -.7), (1, .2), (.8, 1), (.5, .95), (.62, .2), (.45, -.45), (0, -.65), (-.45, -.45), (-.62, .2), (-.5, .95))], .07, 'iron', c=(q * 4.28, 5.25, .34))
    s.tube([(-5.35, 8.88, 0), (0, 9.02, 0), (5.35, 8.88, 0)], [.25, .31, .25], 'pole', n=7); [s.tube([(q * x, 8.8, .12), (q * x, 8.42, .14)], .03, 'iron', n=4) for q in (-1, 1) for x in (.9, 2.6)]
    for f in (1, -1):          # the sun coming up over its beam
        with s.at((0, 9.1, 0), (0, 0 if f > 0 else 180, 0)):
            s.rings([[(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, math.pi, 13)] for r, z in ((1.30, .02), (1.26, .22), (.95, .34), (.02, .40))], 'gold', closed=False, cap0=False, cap1=False); [s.tube(bend([(q * .62, .52, .40), (q * .42, .62, .45), (q * .22, .52, .45)], 4), .045, 'rustm', n=4) for q in (-1, 1)]; s.blob((0, .38, .42), (.10, .14, .10), 'gold', n=6, k=4)
    for k in range(11):
        a = math.pi * (k + .5) / 11; d = vec(math.cos(a), math.sin(a), 0); s.spike(vec(0, 9.1, 0) + d * 1.36, vec(0, 9.1, 0) + d * (2.55 if k % 2 else 2.05), .24, 'tcopper' if k % 2 else 'gold', n=4, steps=2, flat=(1, .5))


@prop(F, 64, ground=None)
def ArchVeil(s):
    """What's in the arch: all there is of the way through, seen from both sides. @Veil."""
    mats(s, 99); s.paint('tveil', 'tile', C(1, 1, 1), slot='@Veil'); P = [(-2.2, .15), (2.2, .15), (2.2, 3.42)] + [(2.2 * math.cos(a), 3.42 + 2.2 * math.sin(a)) for a in np.linspace(0, math.pi, 13)[1:-1]] + [(-2.2, 3.42)]; c = (0, 2.9, 0); V = [c] + [(x, y, 0) for x, y in P]; n = len(P)
    two(s, V, [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], 'tveil', .10)


@prop(F, 64, n=2, ground=None)
def Whirl(s, i):
    """The light in the arch, going round: five arms that thin to nothing, 2.7 m from its middle to their ends. It lies across x (turn it 90 degrees and it faces you). 0 the slow one, 1 sparks. Glow."""
    mats(s, 99)
    if i == 0:
        for k in range(5):
            A = np.linspace(.15, 3.5, 15); P = [vec(0, (.10 + .74 * a) * math.sin(a + k * TAU / 5), (.10 + .74 * a) * math.cos(a + k * TAU / 5)) for a in A]; W = [.03 + .20 * math.sin(math.pi * min(1, t * 1.05)) ** .8 for t in np.linspace(0, 1, 15)]; L_, R_ = [], []
            for j, p in enumerate(P):
                t = P[min(14, j + 1)] - P[max(0, j - 1)]; t /= np.linalg.norm(t); o = np.cross(t, [1, 0, 0]) * W[j]; L_.append(p + o); R_.append(p - o)
            two(s, L_ + R_, [(j, j + 1, 16 + j, 15 + j) for j in range(14)], 'spirit', .02)
        s.blob((0, 0, 0), (.05, .22, .22), 'spirit', n=10, k=4)
    else:
        r = np.random.default_rng(12)                       # (sparks strung on five threads of it, that come out of one knot)
        for k in range(5):
            A = np.linspace(.0, 3.1, 13); P = [vec(.05 * math.sin(3 * a + k), (.06 + .80 * a) * math.sin(a + k * TAU / 5 + .5), (.06 + .80 * a) * math.cos(a + k * TAU / 5 + .5)) for a in A]; s.tube(P, [.012 - .008 * t for t in np.linspace(0, 1, 13)], 'spirit', n=4)
            for j in range(2, 13):
                if r.random() < .72:
                    y, z = P[j][1], P[j][2]; s.gem(P[j], .030 + .03 * r.random(), .14 + .12 * r.random(), 'spirit', n=4, rot=(-math.degrees(math.atan2(y, z)), 0, 0))
        s.blob((0, 0, 0), (.04, .10, .10), 'spirit', n=8, k=4)


# ------------------------------------------------------------------ for the picture house, and the oldest thing in the river
@prop(F, 64, ground=None)
def Proscenium(s):
    """What stands round the picture house's screen (its middle's foot at the origin, the screen's own middle 6.1 up; it faces -z): two pillars the falls left, a bowl of
    cold fire on each, curtains drawn right back, and the sun going down behind it all. Nothing within 8.8 of the middle below 11.6. Rock's three, Cloth, Copper, Glow, Fabric, Paint."""
    mats(s, 5); s.paint('tveil', 'tile', C(1, 1, 1), slot='@Cloth')
    for q in (-1, 1):
        n = 11; R = []
        for j, y in enumerate((-.3, .8, 2.0, 3.4, 4.6, 6.0, 7.2, 8.6, 9.8, 11.0, 12.0)):
            r = (2.15, 1.75, 1.45, 1.62, 1.22, 1.38, 1.05, 1.20, .92, 1.15, 1.55)[j]; R.append([(q * 12.1 + r * (1 + .10 * math.sin(a * 3 + j)) * math.cos(a), y, 1.0 + r * (1 + .10 * math.cos(a * 2 + j)) * math.sin(a)) for a in np.linspace(0, TAU, n + 1)[:-1]])
        for j in range(10):
            s.rings(R[j:j + 2], ('trock3', 'trock', 'trock2', 'trock', 'trock3', 'trock', 'trock2', 'trock', 'trock', 'trock3')[j], cap0=False, cap1=j == 9)
        with s.at((q * 12.1, 12.0, 1.0)):
            s.lathe([(.35, 0), (1.05, .28), (1.55, .80), (1.45, .84), (.95, .42), (.10, .30)], 'tcopper', n=12); [s.spike((.7 * math.cos(a), .5, .7 * math.sin(a)), (.42 * math.cos(a + .4), 1.9 + .7 * (k % 3), .42 * math.sin(a + .4)), .34, 'spirit', n=5, steps=3, curl=(.22 * math.cos(a * 3), 0, .22 * math.sin(a * 3))) for k, a in enumerate(np.arange(7) * TAU / 7)]; s.spike((0, .5, 0), (.1, 3.2, 0), .5, 'spirit', n=6, steps=3, curl=(.25, 0, .1))
        for k in range(3):          # lanterns down its front
            s.tube([(q * 12.1 - q * .5, 9.9 - 2.8 * k, -.1), (q * 12.1 - q * .7, 10.0 - 2.8 * k, -.75)], .05, 'iron', n=4); lantern(s, (q * 12.1 - q * .7, 9.05 - 2.8 * k, -.75), .85)
        # a curtain, gathered at the middle
        def cur(u, v, q=q):
            y = 11.4 - 11.2 * v; g = 1 - .52 * math.exp(-((v - .62) / .16) ** 2); x0 = 9.0 + .55 * (1 - g); w = 2.0 * g; return vec(q * (x0 + w * u), y, .55 + .17 * math.sin(u * TAU * 3.0) * g - .35 * math.exp(-((v - .62) / .16) ** 2))
        V = [cur(i / 12, j / 9) for j in range(10) for i in range(13)]; two(s, V, [(j * 13 + i, j * 13 + i + 1, (j + 1) * 13 + i + 1, (j + 1) * 13 + i) if q > 0 else (j * 13 + i + 1, j * 13 + i, (j + 1) * 13 + i, (j + 1) * 13 + i + 1) for j in range(9) for i in range(12)], 'tveil', .05)
        s.tube(bend([(q * 9.3, 4.6, .2), (q * 10.0, 4.3, -.15), (q * 10.9, 4.7, .3)], 6), .09, 'rope', n=5); [s.blob((q * 10.0, 4.0 - .2 * k, -.15), (.13 - .03 * k, .16, .13 - .03 * k), 'gold', n=6, k=4) for k in range(3)]
    s.tube([(-13.2, 11.75, .8), (-5, 12.05, .75), (5, 12.05, .75), (13.2, 11.75, .8)], [.26, .34, .34, .26], 'pole', n=7)
    # the sun behind it
    s.rings([[(r * math.cos(a), 12.0 + r * math.sin(a), z) for a in np.linspace(0, math.pi, 17)] for r, z in ((2.9, .9), (2.8, .55), (2.2, .35), (.02, .25))], 'gold', closed=False, cap0=False, cap1=False)
    for k in range(15):
        a = math.pi * (k + .5) / 15; d = vec(math.cos(a), math.sin(a), 0); long = (6.6, 5.0, 5.8)[k % 3]; p0, p1 = vec(0, 12.0, .85) + d * 3.0, vec(0, 12.0, .85) + d * long; o = vec(-d[1], d[0], 0); s.rings([[p0 - o * .30 + [0, 0, .12], p0 + o * .30 + [0, 0, .12], p0 + o * .30 - [0, 0, .12], p0 - o * .30 - [0, 0, .12]], [p1 - o * .10 + [0, 0, .05], p1 + o * .10 + [0, 0, .05], p1 + o * .10 - [0, 0, .05], p1 - o * .10 - [0, 0, .05]]], 'tcopper' if k % 2 else 'gold', crease=10); s.blob(p1 + d * .15, .20, 'glow', n=7, k=4)
    s.slab(crescent(1.15, .40, 13), .16, 'spirit', c=(-.35, 13.1, .28), rot=(0, 0, 20)); [s.slab(star(r), .10, 'spirit', c=(x, y, .30)) for x, y, r in ((1.05, 13.5, .34), (.62, 12.7, .20), (1.55, 12.6, .16))]
    for k in range(25):          # bulbs along the beam
        x = -12.0 + k; s.blob((x, 11.62 - .012 * abs(x) ** 1.2, .42), .11, 'glow', n=6, k=4)


@prop(F, 64)
def RowStep(s):
    """Two wooden steps, .45 up and 1.5 wide, against whatever's behind them (+z)."""
    mats(s, 99); [s.box((0, .11 + .22 * k, -.62 + .42 * k), (1.5, .06, .46), 'plank', bevel=.015) for k in (0, 1)]; [s.box((q * .66, .10 + .12 * k, -.60 + .42 * k), (.08, .20 + .22 * k, .40), 'wood') for q in (-1, 1) for k in (0, 1)]; [lantern(s, (.60, .36, -.30), .30)]


@prop(F, 64, ground=None)
def OldCatfish(s):
    """The oldest thing in the river, which has never let the river's going stop it: 9 m of it, whiskers, a lantern or two it's picked up. It swims to +z. Glow, Fabric (its fins), Crystal (its freckles)."""
    mats(s, 99); s.paint('fin', 'plain', C(1, 1, 1), slot='Fabric', brush=.2); s.paint('body', 'plain', C(1, 1, 1), slot='Paint', brush=.25)
    P = [((0, .05, 4.4), .55, .22), ((0, .10, 4.0), 1.25, .55), ((0, .12, 3.2), 1.55, .85), ((0, .15, 2.0), 1.45, 1.05), ((0, .15, .6), 1.15, 1.10), ((0, .12, -1.0), .82, .90), ((0, .10, -2.4), .52, .66), ((0, .12, -3.5), .28, .46), ((0, .14, -4.1), .14, .40)]
    rs = [[(p[0] + rx * math.cos(a), p[1] + (ry if math.sin(a) > 0 else ry * .78) * math.sin(a), p[2]) for a in np.linspace(0, TAU, 13)[:-1]] for p, rx, ry in P]; s.rings(rs, 'body')
    s.tube(bend([(-1.18, -.12, 4.12), (0, -.05, 4.62), (1.18, -.12, 4.12)], 8), .10, 'fin', n=5); s.tube(bend([(-1.05, -.34, 4.0), (0, -.32, 4.45), (1.05, -.34, 4.0)], 8), .09, 'fin', n=5)
    for q in (-1, 1):
        s.blob((q * 1.02, .62, 3.55), (.20, .18, .22), 'spirit', n=8, k=5); s.blob((q * 1.12, .64, 3.62), (.10, .10, .11), 'night', n=6, k=4)
        for a, b, c in (((q * 1.15, .18, 4.1), (q * 2.3, .9, 4.6), (q * 3.4, .1, 3.2)), ((q * .55, -.38, 4.25), (q * .9, -1.3, 4.4), (q * 1.3, -1.9, 3.5)), ((q * .95, -.30, 4.0), (q * 1.6, -1.0, 4.2), (q * 2.3, -1.5, 3.1))):          # whiskers
            s.tube(bend([a, b, c], 7), [.09, .08, .065, .05, .04, .03, .02, .008], 'fin', n=4)
        two(s, [(q * 1.2, -.25, 2.5), (q * 1.25, -.30, 1.4), (q * 2.6, -.75, .3), (q * 3.1, -.70, .9), (q * 2.4, -.45, 2.0)], [(0, 1, 2, 3, 4) if q > 0 else (4, 3, 2, 1, 0)], 'fin', .05); two(s, [(q * .8, -.45, -.4), (q * .72, -.45, -1.2), (q * 1.5, -.9, -1.9), (q * 1.7, -.85, -1.3)], [(0, 1, 2, 3) if q > 0 else (3, 2, 1, 0)], 'fin', .05)
        [s.blob((q * (1.32 - .12 * k) * math.cos(.5 + .2 * (k % 2)), .15 + (1.0 - .06 * k) * math.sin(.5 + .2 * (k % 2)), 2.6 - .72 * k), (.11, .11, .11), 'crystal', n=6, k=3) for k in range(6)]
    two(s, [(0, 1.15, 1.6), (0, 2.3, .8), (0, 2.5, .2), (0, 1.75, .1), (0, 1.12, .2)], [(0, 1, 2, 3, 4)], 'fin', .05); two(s, [(0, .75, -1.9), (0, 1.15, -2.7), (0, .95, -3.2), (0, .55, -3.2)], [(0, 1, 2, 3)], 'fin', .05)
    two(s, [(0, .5, -4.0), (0, 1.75, -5.2), (0, 1.5, -5.6), (0, .45, -4.9), (0, -.15, -4.85), (0, -.95, -5.5), (0, -1.25, -5.1), (0, -.22, -4.0)], [(0, 1, 2, 3), (0, 3, 4, 7), (7, 4, 5, 6)], 'fin', .06)
    s.tube(bend([(.2, 1.2, .9), (.9, 1.6, .5), (1.5, .6, .2)], 5), .03, 'rope', n=3); lantern(s, (1.5, -.05, .2), .62); s.tube([(0, -.72, 2.2), (.05, -1.35, 2.1)], .03, 'rope', n=3); lantern(s, (.05, -1.95, 2.1), .55)


@prop(F, 64, n=2, ground=None)
def Buttress(s, i):
    """Rock left standing where a row of houses stops and the cliff takes over: 2.6 along the front (x), 3.2 deep (z in from 0.6 before the fronts), 7.4 high. 0 for the two lower storeys, 1 the cliff rooms' (7.9 high). Rock's three."""
    mats(s, 5); r = np.random.default_rng(3 + i); H = 7.42 if i == 0 else 7.95; Y = [-.35, .25, 1.1, 1.5, 2.9, 3.4, 4.6, 5.0, 6.2, H]; n = 12; R = []
    for j, y in enumerate(Y):
        k = (1.10, 1.04, .94, 1.04, .92, 1.05, .95, 1.02, .93, 1.06)[j]; R.append([(1.32 * k * math.copysign(abs(math.cos(a)) ** .55, math.cos(a)) * (1 + .07 * r.uniform(-1, 1)), y + (.10 * r.uniform(-1, 1) if 0 < j < len(Y) - 1 else 0), 1.0 + 1.62 * k * math.copysign(abs(math.sin(a)) ** .55, math.sin(a)) * (1 + .05 * r.uniform(-1, 1))) for a in np.linspace(0, TAU, n + 1)[:-1]])
    for j, m in enumerate(('trock3', 'trock3', 'trock2', 'trock', 'trock', 'trock2', 'trock3', 'trock', 'trock2')):
        s.rings(R[j:j + 2], m, crease=18, cap0=False, cap1=j == len(Y) - 2)


@prop(F, 128)
def KeyPost(s):
    """Where you're given a room in the cliffs: a plank counter on two barrels with a blanket thrown over it, behind it a slate to press (2.36 x 1.74, its middle 1.98 up, at z .02) in a frame of lashed poles, keys on nails either side with leather fobs, a false front like the town's on top with a moon on it and a pair of horns, storm lanterns, a cactus in a boot, a bell, a book to sign, a lizard asleep on the crosspiece. 3.7 wide, 4.0 high, .9 deep, facing +z. Fabric (the blanket), Paint (the false front), Glow, Leaf."""
    mats(s, 99); s.paint('ink2', 'plain', C(.09, .07, .11)); s.paint('fob', 'leather', C(.70, .42, .24)); s.paint('fob2', 'leather', C(.42, .24, .16)); s.paint('pag', 'plain', C(.95, .90, .76)); s.paint('fronted', 'wood', C(1, 1, 1), grain='x', planks=4, slot='Paint')
    for q in (-1, 1):
        with s.at((q * 1.30, 0, .12)):
            s.lathe([(.30, 0), (.38, .24), (.40, .43), (.37, .64), (.30, .84)], 'plank', n=11, cap1='dark'); [s.belt((0, y, 0), r, r, .06, .015, 'iron', n=11) for y, r in ((.14, .355), (.43, .405), (.70, .355))]
    s.box((0, .88, .12), (3.54, .07, .74), 'plank', bevel=.02); s.box((0, .95, .10), (1.72, .03, .80), 'cloth', bevel=.01); s.sheet(lambda u, v: vec(-.86 + 1.72 * u, .95 - .56 * v, .50 + .03 * math.sin(u * 15) * v), 9, 3, .02, 'cloth'); [s.tube([(-.80 + .20 * k, .40, .50), (-.80 + .20 * k, .30, .51)], .016, 'rope', n=3) for k in range(9)]
    s.box((0, 1.98, -.13), (2.50, 1.90, .10), 'dark'); s.box((0, 1.98, -.055), (2.44, 1.82, .08), 'ink2')
    for q in (-1, 1):
        s.tube([(q * 1.29, .85, -.05), (q * 1.31, 2.0, -.03), (q * 1.28, 3.12, -.05)], .075, 'pole', n=7); s.tube([(q * 1.80, .0, -.10), (q * 1.82, 1.6, -.08), (q * 1.78, 3.22, -.10)], .085, 'pole', n=7); s.box((q * 1.55, 1.98, -.12), (.46, 1.94, .06), 'plank')
        for y in (1.02, 2.95):
            [s.ringtube((q * 1.30, y, -.04), .098, .022, 'rope', n=8, k=3, rot=(90, 0, d)) for d in (-24, 24)]
        for j in range(6):                     # keys on their nails
            for i in range(2):
                x, y = q * (1.45 + .20 * i), 2.80 - .315 * j; s.tube([(x, y, -.10), (x, y + .01, -.03)], .010, 'iron', n=4)
                with s.at((x, y - .050, -.055), (0, 0, (j * 41 + i * 57) % 19 - 9)):
                    s.ringtube((0, 0, 0), .040, .011, 'brassy', n=8, k=3); s.tube([(0, -.04, 0), (0, -.18, 0)], .011, 'brassy', n=4); s.box((.022, -.16, 0), (.045, .040, .012), 'brassy'); s.slab([(.034 * math.cos(a) - .045, -.075 + .052 * math.sin(a)) for a in np.linspace(0, TAU, 9)[:-1]], .012, ('fob', 'fob2')[(i + j) % 2], c=(0, 0, .014))
        lantern(s, (q * 1.98, 2.36, .16), .44); s.tube(bend([(q * 1.80, 3.02, -.08), (q * 2.02, 3.04, .04), (q * 1.98, 2.82, .16)], 4), .018, 'iron', n=4)
    s.tube([(-1.98, 3.08, -.06), (0, 3.05, -.03), (1.98, 3.10, -.06)], .085, 'pole', n=7); s.tube([(-1.36, 1.02, -.02), (1.36, 1.00, -.02)], .060, 'pole', n=6)
    s.slab([(-1.50, 0), (1.50, 0), (1.50, .28), (1.10, .34), (.92, .62), (.40, .70), (-.40, .70), (-.92, .62), (-1.10, .34), (-1.50, .28)], .09, 'fronted', c=(0, 3.12, -.12)); s.tube([(x, 3.12 + y, -.12) for x, y in ((-1.54, .28), (-1.13, .36), (-.94, .64), (-.40, .74), (.40, .74), (.94, .64), (1.13, .36), (1.54, .28))], .045, 'pole', n=5)
    s.slab(crescent(.20), .06, 'brassy', c=(-.02, 3.46, -.04), rot=(0, 0, 24)); [s.slab(star(r), .05, 'brassy', c=(x, y, -.05)) for x, y, r in ((.62, 3.42, .13), (-.64, 3.40, .10), (.26, 3.62, .06), (1.12, 3.26, .08), (-1.12, 3.27, .08))]
    for q in (-1, 1):
        s.tube(bend([(q * .12, 3.88, -.10), (q * .55, 3.96, -.08), (q * .92, 4.10, .0), (q * 1.02, 4.38, .04)], 7), [(0, .075), (.4, .062), (.75, .036), (1, .008)], 'bone', n=6)
    s.blob((0, 3.88, -.09), (.17, .10, .12), 'hide', n=8, k=5)
    # on the counter
    with s.at((-1.30, .915, .22), (0, 20, 0)):          # a boot with a cactus in it
        s.box((0, .035, .05), (.14, .07, .34), 'hide', bevel=.02); s.lathe([(.075, .05), (.080, .18), (.095, .33), (.085, .335)], 'hide', n=8, cap1='dark'); s.blob((0, .43, 0), (.085, .14, .085), 'leafy', n=8, k=5); s.blob((.10, .47, 0), (.04, .07, .04), 'leafy', n=6, k=4); s.blob((0, .575, 0), (.035, .03, .035), 'blossom', n=6, k=3)
    with s.at((.42, .967, .26), (0, -8, 0)):
        s.box((0, .018, 0), (.62, .035, .42), 'hide', bevel=.01); [s.slab([(q * .01, -.19), (q * .28, -.19), (q * .28, .19), (q * .01, .19)], .035, 'pag', c=(0, .055, 0), rot=(-90, 0, 0)) for q in (-1, 1)]; [s.box((q * .15, .075, -.12 + .06 * k), (.20, .004, .012), 'ink2') for q in (-1, 1) for k in range(5)]
    with s.at((1.28, .915, .28)):
        s.lathe([(.11, 0), (.11, .02), (.095, .03)], 'dark', n=10, cap1='dark'); s.lathe([(.095, .035), (.085, .085), (.045, .115), (.012, .12)], 'brassy', n=10); s.blob((0, .135, 0), .018, 'brassy', n=6, k=4)
    with s.at((.92, 3.18, .02), (0, 78, 0)):            # the night porter
        s.blob((0, .035, 0), (.055, .045, .16), 'clay', n=8, k=5); s.blob((0, .05, .19), (.050, .038, .070), 'clay', n=8, k=4); s.tube(bend([(0, .03, -.14), (.05, .02, -.30), (.16, .02, -.38)], 5), [(0, .035), (1, .006)], 'clay', n=5); [s.tube([(q * .045, .03, z), (q * .11, .0, z + .03)], .014, 'clay', n=4) for q in (-1, 1) for z in (-.08, .09)]; [s.blob((q * .035, .075, .21), .012, 'night', n=5, k=3) for q in (-1, 1)]
