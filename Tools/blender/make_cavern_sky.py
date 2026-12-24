"""World 3's sky: there is none. A cavern a mile across, held up by riveted iron and busy with goblin machines, from the chasm to the crown.

    python3 make_cavern_sky.py [--look out.jpg]
      -> Assets/WizardsVRC/Textures/Sky/CavernDome.png   the whole dome, 2048 x 1024 (u = bearing from north, v = height; alpha = lamps that flicker)
      -> Assets/WizardsVRC/Textures/Sky/CavernGears.png  four gears, 256 each, that the shader turns (Shaders/PSXSkyline.shader, PSX_DOME)
      -> Assets/WizardsVRC/Textures/Sky/CavernMarks.png  the casino on its hill and the six boroughs' landmarks, 4 x 2 cells of 256, which the game
                                                         stands where each really lies (WizardsVRCSceneBuilder.CaveSky.cs)

Everything is modelled (the same kit as the world's models), lit by its own lamps and furnaces and by the city's glow from below, seen from the
middle and wrapped round. Places: bearing in degrees (0 = north, clockwise), height above the horizon in degrees, r = metres away.
"""
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psxkit import native  # noqa: E402
from psxkit.sculpt import Sculpt, bend, euler, lerp, vec  # noqa: E402
from psxkit.view import Canvas, lin, srgb  # noqa: E402

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Assets', 'WizardsVRC', 'Textures')
TAU = math.tau
# paint: tile picture, colour, metres a tile, glow (0 = lit; more = shines by itself), flicker
LOOK = dict(
    rock=('Terrain/MineRock.png', (.78, .60, .55), 30, 0, 0), dark=('Terrain/MineRock.png', (.60, .47, .48), 24, 0, 0), seam=(None, (1, .66, .22), 1, 1.1, 0),
    iron=('Street/Metal.png', (.62, .58, .66), 7, 0, 0), rib=('Street/Metal.png', (.86, .68, .56), 9, 0, 0), rust=('Street/Metal.png', (.72, .40, .24), 7, 0, 0), brass=('Street/Metal.png', (1.0, .72, .32), 6, 0, 0), deck=('Terrain/DeckPlate.png', (.52, .46, .46), 6, 0, 0),
    tin=('Street/Corrugated.png', (.66, .58, .52), 6, 0, 0), copper=('Street/Metal.png', (.86, .46, .30), 6, 0, 0), green=('Street/Metal.png', (.34, .56, .46), 6, 0, 0), wood=('Terrain/WoodPlanks.png', (.62, .42, .28), 6, 0, 0), red=(None, (.72, .16, .12), 1, 0, 0), hazard=(None, (.96, .70, .12), 1, 0, 0), black=(None, (.05, .045, .055), 1, 0, 0), rope=(None, (.20, .17, .16), 1, 0, 0),
    lamp=(None, (1, .80, .44), 1, 1.5, 1), fire=(None, (1, .46, .12), 1, 1.5, 1), hot=(None, (1, .84, .42), 1, 1.8, 1), goo=(None, (.42, 1, .38), 1, 1.2, 0), sludge=(None, (.20, .66, .26), 1, .9, 0), eye=(None, (1, .92, .50), 1, 1.8, 0), beacon=(None, (1, .20, .14), 1, 1.6, 1), neon=(None, (1, .32, .78), 1, 1.4, 0), aqua=(None, (.30, .95, 1), 1, 1.4, 0))
LAMPS = []          # (place, colour, reach)


def P(b, e, r):
    b, e = math.radians(b), math.radians(e); return np.array([math.sin(b) * math.cos(e), math.sin(e), math.cos(b) * math.cos(e)]) * r


def frame(b, e):
    """x to the right as you look at it, y up the wall, z towards you."""
    z = -P(b, e, 1); x = np.cross(z, [0, 1, 0]) * -1; x = np.cross([0, 1, 0], z); x /= np.linalg.norm(x); y = np.cross(z, x); return np.stack([x, y, z], 1)


def lamp(p, c, reach):
    LAMPS.append((np.array(p, float), np.array(c, float), reach))


class Scene(Sculpt):
    def on(self, b, e, r, scale=1.0, roll=0):
        return self.at(P(b, e, r), frame(b, e) @ euler(0, 0, roll), scale)

    def world(self, p):
        return self._m[-1][:3, :3] @ np.array(p, float) + self._m[-1][:3, 3]


def noise(p, seed=0):
    """A few folds of smooth lumps."""
    p = np.asarray(p, float); r = np.random.default_rng(seed); o = 0
    for k in range(7):
        f = r.normal(size=3) * (1.6 + k * .9); o = o + math.sin(p @ f + r.uniform(0, 6)) / (1.4 + k * .5)
    return o


def bulb(s, p, r=.9, mat='lamp', reach=16, c=(1, .72, .38)):
    s.blob(p, (r, r * 1.2, r), mat, n=6, k=4); lamp(s.world(p), np.array(c) * 1.0, reach)


def truss(s, a, b, w, up, mat='iron', bays=6, t=.55):
    """A lattice girder between a and b: two chords w apart along 'up', zigzag between."""
    a, b, u = np.array(a, float), np.array(b, float), np.array(up, float); u = u / np.linalg.norm(u) * w / 2
    for q in (-1, 1):
        s.tube([a + u * q, b + u * q], t, mat, n=4)
    for k in range(bays):
        p, r = a + (b - a) * k / bays, a + (b - a) * (k + 1) / bays; s.tube([p + u * (1 if k % 2 else -1), r + u * (-1 if k % 2 else 1)], t * .6, mat, n=4)


def gear(s, r, w, teeth, mat, spokes=5, hub='iron'):
    pts = []
    for k in range(teeth):
        for d, q in ((-.30, .86), (-.20, 1.0), (.20, 1.0), (.30, .86)):
            a = (k + d) * TAU / teeth; pts.append((math.sin(a) * r * q, math.cos(a) * r * q))
    n = len(pts); inner = [(math.sin(i * TAU / n - .3 * TAU / teeth) * r * .66, math.cos(i * TAU / n - .3 * TAU / teeth) * r * .66) for i in range(n)]
    for z0, flip in ((w / 2, 1), (-w / 2, -1)):
        v = np.array([(x, y, z0) for x, y in pts + inner]); s.mesh(v, [(i, (i + 1) % n, n + (i + 1) % n, n + i)[::-flip or 1] for i in range(n)], mat, orient=False)
    for ring, sg in ((pts, 1), (inner, -1)):
        v = np.array([(x, y, z) for z in (-w / 2, w / 2) for x, y in ring]); s.mesh(v, [((i, (i + 1) % n, n + (i + 1) % n, n + i))[::sg] for i in range(n)], mat, orient=False)
    for k in range(spokes):
        a = k * TAU / spokes; s.tube([(0, 0, 0), (math.sin(a) * r * .70, math.cos(a) * r * .70, 0)], [r * .10, r * .075], mat, n=4)
    s.rings([s.ring((0, 0, z), q, q, 9) @ euler(90, 0, 0).T if False else np.array([(q * math.cos(a), q * math.sin(a), z) for a in np.linspace(0, TAU, 10)[:-1]]) for z, q in ((-w * .8, r * .22), (w * .8, r * .22), (w * 1.0, r * .12))], hub, crease=20)
    for k in range(6):
        a = k * TAU / 6; s.blob((math.sin(a) * r * .17, math.cos(a) * r * .17, w * .85), r * .028, 'brass', n=5, k=3)


# ------------------------------------------------------------------ the cavern
def shell(s):
    """Rock on every side, lumpy, ledged like something dug: down into the chasm and up over your head."""
    B, E = 96, 40; es = np.concatenate([np.linspace(-62, -4, 10), np.linspace(0, 88, E - 10)]); V = []
    for e in es:
        for i in range(B):
            b = i * 360 / B; d = P(b, e, 1); ledge = .035 * math.sin(e * .42 + 1.5 * noise(d * .8, 3)); V.append(P(b, e, 110 * (1 + .055 * noise(d * 1.5, 1) + .03 * noise(d * 4, 2) + ledge)))
    V.append(P(0, 90, 110)); n = len(es); V.append(P(0, -90, 70))
    f = [(j * B + i, j * B + (i + 1) % B, (j + 1) * B + (i + 1) % B, (j + 1) * B + i) for j in range(n - 1) for i in range(B)] + [((n - 1) * B + i, (n - 1) * B + (i + 1) % B, len(V) - 2) for i in range(B)] + [((i + 1) % B, i, len(V) - 1) for i in range(B)]
    r = np.random.default_rng(5); mats = ['rock' if r.random() < .72 else 'dark' for _ in f]
    for m in ('rock', 'dark'):
        s.mesh(np.array(V), [q[::-1] for q, k in zip(f, mats) if k == m], m, orient=False)
    for k in range(60):         # hanging rock between the ribs, some of it banded with iron so it won't drop
        b, e = r.uniform(0, 360), r.uniform(26, 74); L = r.uniform(5, 17); w = L * r.uniform(.16, .28); p = P(b, e, 101); s.spike(p, p + [r.uniform(-1, 1), -L, r.uniform(-1, 1)], w, 'dark' if k % 3 else 'rock', n=6, steps=3)
        if k % 4 == 0:
            s.belt(p + [0, -L * .30, 0], w * .84, w * .84, 1.2, .35, 'rust', n=7)
    for k in range(26):         # veins of the singing gold
        b, e = r.uniform(0, 360), r.uniform(6, 66); q = [P(b + t * r.uniform(2, 5), e + t * r.uniform(-2, 5) + r.uniform(-1, 1), 98.5 - abs(t) * .4) for t in (-1, -.5, 0, .5, 1)]; s.tube(q, [.02, .42, .55, .36, .02], 'seam', n=4)
        if k % 2 == 0:
            lamp(P(b, e, 92), (1, .60, .22), 13)


def ribs(s, n=10):
    """The ribs: box girders of patched plate a street wide, from the chasm to the crown, on feet like hydraulic jacks."""
    for k in range(n):
        b = k * 360 / n + 8; es = np.linspace(-34, 77, 24)
        for w, r, m, t in ((3.0, 93.5, 'rib', 1.0), (4.4, 91.4, 'iron', .55), (4.4, 95.8, 'iron', .55)):
            ring = []
            for e in es:
                F = frame(b, e); c = P(b, e, r); ww = w * (1 - .35 * max(0, e) / 77); ring.append([c + F[:, 0] * x * ww + F[:, 2] * z * t for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            s.rings(ring, m, crease=20)
        for j, e in enumerate(np.linspace(-26, 74, 27)):        # rivets in pairs, and cover plates over the joints
            for q in (-1, 1):
                with s.on(b, e, 90.6):
                    s.blob((q * 3.4 * (1 - .35 * max(0, e) / 77), 0, 0), .62, 'brass', n=5, k=3)
            if j % 4 == 1:
                with s.on(b, e, 90.6, roll=(j * 7 + k * 5) % 9 - 4):
                    s.box((0, 0, .1), (10.4 * (1 - .3 * max(0, e) / 77), 4.6, 1.2), ('rust', 'tin', 'copper')[(j + k) % 3], bevel=.3)
        with s.on(b, 4, 90):                 # a lamp gallery round its waist
            s.box((0, 0, 1.5), (15, .8, 5), 'deck', bevel=.1); [s.tube([(x, 0, 3.6), (x, 3, 3.6)], .22, 'iron', n=4) for x in (-7, -3.5, 0, 3.5, 7)]; s.tube([(-7, 3, 3.6), (7, 3, 3.6)], .22, 'iron', n=4); [bulb(s, (x, 4.4, 3.4), .75, reach=15) for x in (-6.5, 6.5)]
    for e, w in ((21, 4.2), (40, 3.6), (58, 3.0)):          # rings of lattice tying rib to rib
        for k in range(n):
            a, b = P(k * 360 / n + 8, e, 92.5), P((k + 1) * 360 / n + 8, e, 92.5); m = (a + b) / 2; m = m / np.linalg.norm(m) * 93.0; m[1] += 1.2; F = frame((k + .5) * 360 / n + 8, e)
            for p, q in ((a, m), (m, b)):
                truss(s, p, q, w, F[:, 1], 'iron' if (k + int(e)) % 3 else 'rust', bays=4, t=.62)
            with s.at(m, F):
                s.box((0, 0, 0), (3.4, w * 1.7, 1.6), 'copper', bevel=.3); [s.blob((x, y, .9), .4, 'brass', n=5, k=3) for x in (-1.1, 1.1) for y in (-w * .55, w * .55)]
            if (k + int(e)) % 2 == 0:       # a lamp hung from the middle of each on its chain
                s.tube([m, m + [0, -5 - k % 3 * 2, 0]], .16, 'rope', n=4); p = m + [0, -6.4 - k % 3 * 2, 0]; s.spike(p + [0, 1.6, 0], p + [0, 2.6, 0], 1.5, 'iron', n=6, steps=1); s.blob(p, (1.0, 1.3, 1.0), 'lamp', n=6, k=4); lamp(p, (1, .74, .40), 20)


def crown(s):
    """Overhead: the great boss every rib leans on, a turning wheel set in it (the shader's), bolts like barrels and chains hanging out of the dark."""
    for r0, y0, r1, y1, m in ((24, 88, 19, 85.5, 'rib'), (19, 85.5, 19, 90, 'iron'), (31, 86, 24, 88, 'rust')):
        A = np.linspace(0, TAU, 31)[:-1]; s.rings([[(r0 * math.sin(a), y0, r0 * math.cos(a)) for a in A], [(r1 * math.sin(a), y1, r1 * math.cos(a)) for a in A]], m, cap0=False, cap1=False, crease=30)
        A = A[::-1]; s.rings([[(r0 * math.sin(a), y0, r0 * math.cos(a)) for a in A], [(r1 * math.sin(a), y1, r1 * math.cos(a)) for a in A]], m, cap0=False, cap1=False, crease=30)
    for k in range(20):
        a = k * TAU / 20; s.blob((21.6 * math.sin(a), 86.2, 21.6 * math.cos(a)), (1.2, 1.1, 1.2), 'brass', n=6, k=4)
    A = np.linspace(0, TAU, 25)[:-1]; s.mesh(np.array([(19 * math.sin(a), 90, 19 * math.cos(a)) for a in A]), [tuple(range(24))[::-1]], 'black', orient=False); s.mesh(np.array([(19 * math.sin(a), 90, 19 * math.cos(a)) for a in A]), [tuple(range(24))], 'black', orient=False)
    for k in range(5):
        a = k * TAU / 5 + .2; p = np.array([27 * math.sin(a), 85, 27 * math.cos(a)]); s.blob(p + [0, -2.2, 0], (1.6, 2.0, 1.6), 'lamp', n=7, k=4); s.spike(p, p + [0, 1.6, 0], 2.2, 'iron', n=6, steps=1); lamp(p + [0, -5, 0], (1, .74, .4), 26)


def patches(s, n=54):
    """Plates bolted over the cracks, never straight, a timber wedged behind one now and then."""
    r = np.random.default_rng(11)
    for k in range(n):
        b, e = r.uniform(0, 360), r.uniform(9, 70); near = (b - 8) % 36
        if near < 5 or near > 31:
            continue
        with s.on(b, e, 95.5, roll=r.uniform(-16, 16)):
            w, h = r.uniform(5, 11), r.uniform(4, 9); m = ('rust', 'tin', 'copper', 'iron', 'green')[k % 5]; s.slab([(-w / 2, -h / 2), (w / 2, -h / 2 + r.uniform(0, 1)), (w / 2 - r.uniform(0, 1.2), h / 2), (-w / 2 + r.uniform(0, 1), h / 2 - r.uniform(0, 1))], .9, m)
            [s.blob((x * (w / 2 - .8), y * (h / 2 - .8), .6), .42, 'brass', n=5, k=3) for x in (-1, 1) for y in (-1, 1)]
            if k % 3 == 0:
                s.tube([(-w * .7, -h * .7, .9), (w * .7, h * .6, .9)], .55, 'wood', n=4)


def pipes(s):
    """Pipe, miles of it: in runs that climb from rib to rib, elbows, valves, and a leak or two that glows."""
    r = np.random.default_rng(8)
    for k in range(17):
        b, e = r.uniform(0, 360), r.uniform(5, 30); path = [P(b, e - 18, 96), P(b, e, 95)]; w = r.uniform(.7, 1.5); m = ('copper', 'brass', 'iron', 'green', 'rust')[k % 5]
        for _ in range(4):
            if r.random() < .5:
                b += r.uniform(6, 17) * (1 if k % 2 else -1)
            else:
                e += r.uniform(5, 14)
            path.append(P(b, min(e, 74), 95))
        for p, q in zip(path, path[1:]):
            s.tube([p, q], w, m, n=6); s.blob(q, w * 1.35, m, n=6, k=4)
            if np.linalg.norm(q - p) > 9:
                c, d = (p + q) / 2, (q - p) / np.linalg.norm(q - p); s.tube([c - d * .5, c + d * .5], w * 1.4, 'iron', n=7)
        if k % 5 == 0:
            q = path[-2]; s.spike(q, q + [0, -9, 0], .8, 'goo', n=4, steps=2); lamp(q + [0, -3, 0], (.35, 1, .32), 15)


# ------------------------------------------------------------------ the goblins' machines
def goblin_face(s, w, eye='eye', mat='rust', teeth=5, y=0.0, z=0.0):
    """What every goblin machine has: two lamps that don't match, a grate with teeth, ears of sheet tin."""
    s.blob((-w * .30, y + w * .22, z), w * .17, 'iron', n=8, k=4); s.blob((-w * .30, y + w * .22, z + w * .09), w * .12, eye, n=8, k=4); s.blob((w * .27, y + w * .18, z), w * .12, 'iron', n=8, k=4); s.blob((w * .27, y + w * .18, z + w * .06), w * .08, eye, n=8, k=4)
    s.slab([(-w * .40, -w * .06), (w * .40, -w * .02), (w * .32, -w * .30), (-w * .30, -w * .34)], w * .10, 'black', c=(0, y, z)); s.slab([(-w * .33, -w * .09), (w * .33, -w * .06), (w * .26, -w * .26), (-w * .24, -w * .29)], w * .06, 'fire', c=(0, y, z + w * .04))
    for k in range(teeth):
        x = -w * .30 + w * .60 * k / (teeth - 1); s.spike((x, y - w * .05, z + w * .09), (x + w * .02, y - w * (.17 + .04 * (k % 2)), z + w * .10), w * .055, 'tin', n=4, steps=1); s.spike((x + w * .05, y - w * .30, z + w * .09), (x + w * .05, y - w * .20, z + w * .10), w * .045, 'tin', n=4, steps=1)
    for q in (-1, 1):
        s.slab([(0, 0), (q * w * .42, w * .16), (q * w * .16, -w * .14)], w * .05, mat, c=(q * w * .46, y + w * .10, z - w * .04))
    lamp(s.world((0, y - w * .1, z + w * .6)), (1, .50, .16), w * 1.9); lamp(s.world((0, y + w * .2, z + w * .6)), (1, .86, .46), w * 1.4)


def furnace(s, b, e, k=1.0):
    """A pot-bellied furnace grinning over the city, three crooked chimneys up into the roof, a conveyor feeding it."""
    with s.on(b, e, 86, k):
        s.lathe([(6.5, -9), (9.2, -5), (9.6, 0), (7.6, 5), (4.6, 7.6), (0, 8.4)], 'rust', n=12); [s.belt((0, y, 0), q, q, 1.0, .4, 'iron', n=12) for y, q in ((-5, 9.3), (4.4, 8.2))]
        with s.at((0, .6, 9.2)):
            goblin_face(s, 11)
        for x, h, l in ((-5, 21, -4), (0, 27, 1.5), (5, 18, 5)):
            P_ = bend([(x * .6, 5.5, 0), (x, 11, 0), (x + l * .6, h * .7, -2), (x + l, h, -4)], 5); s.tube(P_, [1.7, 1.5, 1.35, 1.3, 1.3, 1.7], 'iron', n=7); s.blob(np.array(P_[-1]) + [0, .5, 0], (1.4, .9, 1.4), 'fire', n=6, k=4)
            for t in (2, 4):
                s.blob(P_[t], 1.9, 'copper', n=7, k=3)
        for q in (-1, 1):
            s.tube(bend([(q * 6, -7, 3), (q * 10, -10, 4), (q * 9, -17, 3)], 4), [1.5, 1.3, 1.1, 1.0, 1.6], 'iron', n=6)
        truss(s, (9, 2, 3), (26, -8, 5), 2.4, (0, 1, 0), 'iron', 5, .4); [s.box((9 + 3.4 * j, 3.6 - 2 * j, 3 + .4 * j), (2, 1.8, 2), ('dark', 'seam')[j % 2], rot=(0, 20 * j, -30), bevel=.3) for j in range(5)]; lamp(s.world((14, 4, 9)), (1, .7, .3), 12)


def drill(s, b, e, k=1.0):
    """A drill as long as a street, chewing up into the roof, its cab a goblin's head, legs braced off the wall."""
    with s.on(b, e, 84, k):
        L = 24; [s.ringtube((0, 8 + L * t, 0), 5.4 * (1 - t) + .6, .9, 'iron', n=12, k=4, rot=(78, 0, 0)) for t in np.linspace(0, .92, 8)]; s.spike((0, 6, 0), (0, 6 + L * 1.12, 0), 4.4, 'tin', n=8, steps=4)
        s.lathe([(6.2, 0), (7.0, 1.5), (7.0, 5), (5.4, 7)], 'rust', n=10); s.box((0, -5.5, 0), (13, 11, 10), 'green', bevel=1.2, taper=(.86, .86))
        with s.at((0, -4.6, 5.6)):
            goblin_face(s, 11, 'eye', 'copper', 6)
        for q in (-1, 1):
            for y in (-8, 2):
                s.tube([(q * 6, y, 0), (q * 14, y + 5, -3), (q * 20, y - 1, -9)], [1.4, 1.0, 1.0], 'iron', n=6); s.blob((q * 14, y + 5, -3), 1.7, 'brass', n=7, k=4); s.lathe([(2.6, 0), (2.0, 1.2)], 'iron', n=7) if False else s.blob((q * 20, y - 1, -9), (2.4, 2.4, 1.4), 'rust', n=7, k=4)
        [s.spike((x, 31 + abs(x) * -.4, 0), (x * 1.9, 24 - abs(x), 3), .5, 'hot', n=4, steps=1) for x in (-5, -2.5, 2.5, 5)]; lamp(s.world((0, 30, 5)), (1, .75, .35), 20)


def wheel_digger(s, b, e, k=1.0):
    """The bucket wheel: a boom off the wall, its wheel turned by the shader, a belt of ore running home, a hut with a lit window."""
    with s.on(b, e, 86, k):
        truss(s, (-24, -6, -6), (0, 4, 3), 5, (0, 1, 0), 'hazard', 6, .7); truss(s, (-24, 6, -8), (0, 5, 3), 3, (0, 1, 0), 'iron', 6, .5); s.tube([(-14, 16, -6), (0, 5, 3)], .3, 'rope', n=4); s.tube([(-14, 16, -6), (-24, -4, -8)], .3, 'rope', n=4); s.tube([(-14, -2, -4), (-14, 16, -6)], .8, 'iron', n=5)
        s.box((-19, 3, -1), (9, 8, 7), 'tin', bevel=.5); s.slab([(-6, 0), (6, 0), (0, 4)], 9, 'red', c=(-19, 7, -1)); s.box((-19, 3, 2.7), (3.4, 3, .3), 'lamp'); lamp(s.world((-19, 3, 9)), (1, .76, .42), 15)
        [s.box((-22 + 4.2 * j, -4.6 + 1.7 * j, 3), (1.8, 1.8, 1.8), 'seam' if j % 2 else 'rock', rot=(20 * j, 30, 0), bevel=.3) for j in range(5)]


def crane(s, b, e, k=1.0, turn=1):
    """A crane bolted to a rib, a crate as big as a house on its hook, its driver's cab lit."""
    with s.on(b, e, 86, k):
        with s.at(scale=(turn, 1, 1)) if turn < 0 else s.at():
            truss(s, (0, -12, 0), (0, 14, 0), 3.4, (1, 0, 0), 'hazard', 7, .5); truss(s, (-10, 14, 0), (28, 17, 6), 3, (0, 1, 0), 'hazard', 9, .45); s.tube([(0, 22, 0), (28, 18, 6)], .3, 'rope', n=4); s.tube([(0, 22, 0), (-10, 14, 0)], .3, 'rope', n=4); s.tube([(0, 14, 0), (0, 22, 0)], .7, 'hazard', n=4)
            s.box((-9, 11.5, 0), (5, 5, 4), 'iron', bevel=.4); s.box((3, 10.4, 2.4), (5, 5, 4), 'rust', bevel=.5); s.box((3, 10.8, 4.6), (3.6, 2.6, .3), 'lamp'); lamp(s.world((3, 10, 10)), (1, .78, .42), 13)
            s.tube([(23, 16, 5), (23, 2, 5)], .28, 'rope', n=4); s.box((23, -2, 5), (8, 7, 6), 'wood', rot=(0, 14, 5), bevel=.4); [s.box((23, y, 5), (8.4, .9, 6.4), 'iron', rot=(0, 14, 5)) for y in (-4, 0)]; s.blob((28.5, 19, 6), .9, 'beacon', n=6, k=4); lamp(s.world((28, 19, 9)), (1, .22, .14), 10)


def pumps(s, b, e, k=1.0):
    """Goo pumps: vats with windows, pistons out of step, a gauge as big as a clock."""
    with s.on(b, e, 87, k):
        for j, x in enumerate((-15, -5, 5)):
            h = (15, 19, 13)[j]; s.lathe([(4.2, -8), (4.6, -6), (4.6, h - 12), (3.4, h - 9.5), (1.2, h - 8.6)], ('copper', 'green', 'rust')[j], n=10) if False else None
            with s.at((x, 0, 0)):
                s.lathe([(4.2, -8), (4.6, -6), (4.6, h - 12), (3.4, h - 9.5), (1.2, h - 8.6)], ('copper', 'green', 'rust')[j], n=10); [s.belt((0, y, 0), 4.7, 4.7, .8, .3, 'iron', n=10) for y in (-6, h - 12.4)]; s.slab([(-1.3, -5), (1.3, -5), (1.3, h - 14.5), (-1.3, h - 14.5)], .8, 'goo', c=(0, 0, 4.4)); lamp(s.world((0, 0, 10)), (.36, 1, .34), 15)
                s.tube([(0, h - 9, 0), (0, h - 1 + j * 2, 0)], 1.0, 'tin', n=6); s.box((0, h + j * 2, 0), (4, 1.6, 3), 'iron', bevel=.3)
        s.tube([(-19, 9, 0), (12, 16, 0)], .9, 'iron', n=5); s.tube(bend([(9, -4, 0), (16, -4, 1), (17, 6, 0), (17, 24, -4)], 6), 1.5, 'copper', n=7)
        c = (16, -1, 6); s.rings([[(c[0] + q * math.cos(a), c[1] + q * math.sin(a), z) for a in np.linspace(0, TAU, 15)[:-1]] for z, q in ((3, 5.2), (6, 5.4), (6.4, 4.6))], 'brass', cap1='eye', crease=20); s.tube([(16, -1, 6.8), (19, 1.6, 6.8)], [.6, .1], 'red', n=4); lamp(s.world((16, -1, 12)), (1, .86, .5), 14)


def lift(s, b, e0=-10, e1=66):
    """A lift shaft up the wall: rails, a stair of lamps, two cages passing."""
    es = np.linspace(e0, e1, 13)
    for q in (-1.6, 1.6):
        s.tube([P(b + q / max(.3, math.cos(math.radians(e))), e, 94) for e in es], .55, 'iron', n=4)
    for j, e in enumerate(np.linspace(e0, e1, 26)):
        w = 1.6 / max(.3, math.cos(math.radians(e))); s.tube([P(b - w, e, 94), P(b + w, e, 94)], .3, 'iron', n=4)
        if j % 3 == 0:
            p = P(b + w * 1.5, e, 92.5); s.blob(p, .7, 'lamp', n=5, k=3); lamp(p, (1, .74, .40), 11)
    for e, m in ((18, 'red'), (47, 'green')):
        with s.on(b, e, 91.5):
            s.box((0, 0, 0), (5.4, 7, 4), m, bevel=.5); s.box((0, .4, 2.1), (3.6, 4, .3), 'lamp'); s.tube([(0, 3.5, 0), (0, 12, -1)], .25, 'rope', n=4); lamp(s.world((0, 0, 8)), (1, .78, .44), 13)


def hammer(s, b, e, k=1.0):
    """A stamping hammer: a fist on a beam over an anvil, sparks where it has just come down."""
    with s.on(b, e, 86, k):
        [s.tube([(q * 8, -12, 0), (q * 5, 14, 0)], [1.5, 1.1], 'iron', n=5) for q in (-1, 1)]; s.box((0, 14, 0), (15, 3.4, 5), 'rust', bevel=.5); s.tube([(0, 13, 0), (0, 0, 0)], 1.6, 'tin', n=7); s.box((0, -3, 0), (9, 6.5, 6.5), 'copper', bevel=1.0)
        with s.at((0, -2.4, 3.6)):
            goblin_face(s, 7.5, 'eye', 'rust', 4)
        s.box((0, -11, 0), (13, 4, 8), 'iron', bevel=.6); [s.spike((x * .4, -7.6, 3), (x * 1.6, -5 + abs(x) * -.2, 5), .45, 'hot', n=4, steps=1) for x in (-6, -3.4, 3.4, 6)]; lamp(s.world((0, -7, 9)), (1, .72, .30), 18)


def horns(s, b, e, k=1.0):
    """Shift horns: brass trumpets on a post, for shouting at the whole city at once, and a sign that says whose shift it is."""
    with s.on(b, e, 88, k):
        s.tube([(0, -14, 0), (0, 8, 0)], 1.0, 'iron', n=6)
        for q, y, r in ((-1, 6, 5), (1, 3, 4), (1, 9, 3.2)):
            s.rings([[(q * (1 + d), y + w * math.cos(a), 2 + d * .4 + w * math.sin(a)) for a in np.linspace(0, TAU, 11)[:-1]] for d, w in ((0, .5), (4, .9), (8, r * .6), (10, r))], 'brass', cap1='black', crease=40)
        s.box((0, -6, 1.6), (15, 5, 1), 'black', bevel=.2); s.tube([(-7.6, -8.6, 2.2), (7.6, -8.6, 2.2), (7.6, -3.4, 2.2), (-7.6, -3.4, 2.2), (-7.6, -8.6, 2.2)], .3, 'neon', n=4); [s.box((x, -6, 2.3), (1.3, 2.8 - (j % 2), .3), 'aqua') for j, x in enumerate((-5, -3, -1, 1.4, 3.4, 5.2))]; lamp(s.world((0, -6, 9)), (.9, .5, 1), 16)


def scaffold(s):
    """Decks and ladders strung all round the wall just over the city, sheds on them with their lamps lit."""
    r = np.random.default_rng(21)
    for e, step in ((13, 9), (30, 12)):
        b = 0
        while b < 360:
            w = r.uniform(5, step)
            if r.random() < .72:
                a, c = P(b, e + r.uniform(-1.5, 1.5), 92), P(b + w, e + r.uniform(-1.5, 1.5), 92); F = frame(b + w / 2, e); m = (a + c) / 2
                with s.at(m, F):
                    L = np.linalg.norm(c - a); s.box((0, 0, 0), (L, .7, 5), 'wood', rot=(0, 0, r.uniform(-3, 3)), bevel=.1); [s.tube([(x, 0, 2.2), (x * .96, -7, -3)], .35, 'iron', n=4) for x in (-L * .42, L * .42)]; s.tube([(-L / 2, 2.4, 2.2), (L / 2, 2.4, 2.2)], .16, 'rope', n=4)
                    if r.random() < .55:
                        h = r.uniform(3.4, 5.4); x = r.uniform(-L * .2, L * .2); s.box((x, h / 2, -.5), (L * .4, h, 3.4), ('tin', 'rust', 'green')[r.integers(3)], bevel=.2, taper=(.9, 1)); s.slab([(-L * .26, 0), (L * .26, .6), (L * .2, 1.4), (-L * .2, 1.2)], 4.4, 'rust', c=(x, h, -.5)); s.box((x, h * .5, 1.3), (1.5, 1.6, .2), 'lamp'); lamp(s.world((x, h * .5, 6)), (1, .74, .4), 11)
                    else:
                        bulb(s, (r.uniform(-L * .4, L * .4), 3.4, 2.0), .6, reach=11)
                if r.random() < .4:
                    q = P(b + w * .5, e, 92.5); s.tube([q, q + [0, -13, 0]], .22, 'iron', n=4); s.tube([q + F[:, 0] * 1.2, q + F[:, 0] * 1.2 + [0, -13, 0]], .22, 'iron', n=4); [s.tube([q + [0, -y, 0], q + F[:, 0] * 1.2 + [0, -y, 0]], .16, 'iron', n=4) for y in range(1, 13, 2)]
            b += w + r.uniform(.5, 5)


# ------------------------------------------------------------------ the city on its floor and up its walls
def shack(s, r, w, h, d, lit=.5, tall=False):
    """A goblin's idea of a house: a crooked box on the last one's roof, tin on top, a lamp in the window and usually a chimney."""
    m = ('tin', 'rust', 'wood', 'copper', 'green', 'iron')[r.integers(6)]; lean = r.uniform(-.05, .05); s.box((0, h / 2, 0), (w, h, d), m, rot=(0, 0, math.degrees(lean)), taper=(r.uniform(.82, 1.06), 1), bevel=.05); k = r.integers(4)
    if k == 0:
        s.slab([(-w * .60, 0), (w * .60, r.uniform(0, h * .2)), (r.uniform(-w * .3, w * .3), h * r.uniform(.4, .8))], d * 1.1, 'rust', c=(0, h, 0))
    elif k == 1:
        s.slab([(-w * .62, 0), (w * .62, h * .25), (w * .62, h * .33), (-w * .62, h * .08)], d * 1.2, 'tin', c=(0, h, 0))
    elif k == 2:
        s.rings([[(w * .54 * math.cos(a), h + w * .40 * math.sin(a), z) for a in np.linspace(0, math.pi, 6)] for z in (-d * .55, d * .55)], 'copper', crease=30)
    else:
        s.spike((0, h, 0), (r.uniform(-w * .2, w * .2), h + w * r.uniform(.8, 1.5), 0), w * .66, 'rust', n=6, steps=2)
    for j in range(max(1, int(h / 2.4))):
        for x in (-w * .24, w * .24):
            if r.random() < lit:
                s.box((x, h * (j + .55) / max(1, int(h / 2.4)), d / 2 + .06), (w * .20, min(1.3, h * .22), .12), ('lamp', 'lamp', 'hot', 'lamp', 'fire', 'aqua')[r.integers(6)])
    if r.random() < .38:
        x = r.uniform(-w * .35, w * .35); s.tube(bend([(x, h * .8, 0), (x, h + 1.6, 0), (x + r.uniform(-1, 1), h + r.uniform(2.4, 5), 0)], 3), w * .08, 'iron', n=5)
    if r.random() < .13:
        x = w * .5 * r.choice([-1, 1]); hh = h * r.uniform(.5, .9); s.box((x, h * .55, d / 2 + .3), (.7, hh, .3), ('neon', 'aqua', 'goo', 'beacon')[r.integers(4)])


def city(s):
    r = np.random.default_rng(33); tiers = [(-34, 58), (-27, 62), (-21, 66), (-15.5, 70), (-11, 74), (-7, 78), (-3.5, 81), (-.5, 84), (2.5, 87)]
    for t, (e, d) in enumerate(tiers):
        b = r.uniform(0, 4)
        while b < 360:
            w = r.uniform(3.2, 7.5); deg = math.degrees(w / (d * math.cos(math.radians(e)))); swell = .5 + .5 * math.sin(math.radians(b * 3 + 40)) * math.sin(math.radians(b * 5)); h = r.uniform(3.6, 8.2) * (1 + .5 * swell)
            if r.random() < .93:
                with s.at(P(b + deg / 2, e, d), frame(b + deg / 2, 0) @ euler(0, r.uniform(-14, 14), 0)):
                    shack(s, r, w, h, 5, .62)
                    if r.random() < .22:
                        with s.at((r.uniform(-1, 1), h, 0)):
                            shack(s, r, w * .7, h * .7, 4, .6)
                    if r.random() < .30:
                        lamp(s.world((0, h * .5, 7)), ((1, .66, .32), (1, .66, .32), (1, .4, .8), (.4, .9, 1))[r.integers(4)], 13)
            if r.random() < .10:                # a smokestack, its mouth alight
                q = P(b, e, d - 1); H = r.uniform(10, 19); s.tube([q, q + [0, H * .5, 0], q + [r.uniform(-1, 1), H, 0]], [1.3, .9, 1.1], 'rust', n=6); s.blob(q + [0, H + .3, 0], (.9, .6, .9), 'fire', n=5, k=3); lamp(q + [0, H, 0], (1, .46, .16), 11)
            b += deg * r.uniform(.86, 1.12)
        A = np.linspace(0, TAU, 73); y, q = math.sin(math.radians(e)) * d, math.cos(math.radians(e)) * d       # the street in front of the row, its lamps
        s.rings([[((q - g) * math.sin(a), y - .2 - (g > 0) * .4, (q - g) * math.cos(a)) for a in A] for g in (5, 0)], 'deck', closed=False, cap0=False, cap1=False); s.rings([[((q - g) * math.sin(a), y - .2 - (g > 0) * .4, (q - g) * math.cos(a)) for a in A] for g in (0, 5)], 'deck', closed=False, cap0=False, cap1=False)
        for a in np.arange(0, 360, 7) + t * 3:
            c = P(a, e, d); c = c * [(q - 4.6) / q, 1, (q - 4.6) / q]; s.tube([c, c + [0, 2.6, 0]], .16, 'iron', n=4); s.blob(c + [0, 3.0, 0], .42, 'lamp', n=5, k=3)
    A = np.linspace(0, TAU, 25)[:-1]; s.mesh(np.array([((25 + 3 * math.sin(3 * a)) * math.sin(a), -47, (25 + 3 * math.sin(3 * a)) * math.cos(a)) for a in A]), [tuple(range(24))[::-1]], 'sludge', orient=False); s.mesh(np.array([((25 + 3 * math.sin(3 * a)) * math.sin(a), -47, (25 + 3 * math.sin(3 * a)) * math.cos(a)) for a in A]), [tuple(range(24))], 'sludge', orient=False)
    for k in range(12):         # all of it stands round a lake of goo, and leaks into it
        a = k * 30 + r.uniform(-9, 9); q = P(a, -35, 57); s.tube(bend([q, q * [.9, 1, .9] + [0, -4, 0], np.array([26 * math.sin(math.radians(a)), -47, 26 * math.cos(math.radians(a))])], 4), [.8, 1.0, 1.1, 1.3, 1.9], 'sludge', n=5); lamp(np.array([24 * math.sin(math.radians(a)), -42, 24 * math.cos(math.radians(a))]), (.3, 1, .34), 17)
    for k in range(22):         # rope bridges between the near roofs and the far
        a = r.uniform(0, 360); e = r.uniform(-16, 0); p, q = P(a, e, 72), P(a + r.uniform(9, 17), e + r.uniform(-1, 4), 74); L = bend([p, (p + q) / 2 - [0, 2.6, 0], q], 5); s.tube(L, .5, 'wood', n=4, flat=(2.2, .4)); s.tube([np.array(x) + [0, 1.4, 0] for x in L], .12, 'rope', n=4); [s.blob(np.array(x) + [0, 1.7, 0], .36, 'lamp', n=5, k=3) for x in L[1:-1]]


# ------------------------------------------------------------------ what stands on the skyline (each round (0, 0, 0), feet on y 0, 40 m or so)
def m_casino(s):
    """The Golden Seam on its hill of rooftops: crimson tiers edged in gold, a tower with a grin."""
    r = np.random.default_rng(4)
    for t in range(6):
        R = 24 - 3.6 * t
        for k in range(int(R * 1.7)):
            a = k * TAU / int(R * 1.7) + t * .3
            if math.cos(a) > -.35:
                with s.at((R * math.sin(a), t * 2.9, R * math.cos(a) * .6), (0, math.degrees(a) * .7, 0)):
                    shack(s, r, r.uniform(2, 3.4), r.uniform(2.6, 5), 2.6, .8)
    for k, (R, y) in enumerate(((11.5, 17), (8.6, 20.4), (6.2, 23.6))):
        s.lathe([(R, y), (R, y + 2.8), (R + .7, y + 3.0), (R + .7, y + 3.4), (R - .4, y + 3.5)], ['red', 'red', 'brass', 'brass'][0], n=12); s.ringtube((0, y + 3.2, 0), R + .5, .42, 'brass', n=16, k=4, rot=(90, 0, 0)); [s.box((R * 1.0 * math.sin(a), y + 1.4, R * 1.0 * math.cos(a)), (.8, 1.2, .8), 'lamp' if k != 1 else 'neon', rot=(0, math.degrees(a), 0)) for a in np.linspace(-1.5, 1.5, 11)]
    s.rings([[(w * a, y, w * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((26, 3.4), (40, 2.9))], 'red', crease=20); [s.tube([(3.4 * a, 26, 3.4 * b), (2.9 * a, 40, 2.9 * b)], .42, 'brass', n=4) for a in (-1, 1) for b in (-1, 1)]; [s.box((0, y, 3.3 - (y - 27) * .036), (5.8, .45, .3), 'neon' if j % 2 else 'aqua') for j, y in enumerate(np.arange(28, 40, 2))]; [s.box((x, y + 1, 3.2 - (y - 27) * .036), (1.0, .9, .3), 'lamp') for y in np.arange(28, 39, 2) for x in (-1.5, 0, 1.5)]
    s.blob((0, 43, 0), (5.2, 4.4, 4.6), 'brass', n=12, k=6)
    with s.at((0, 43, 4.2)):
        goblin_face(s, 7.4, 'eye', 'brass', 6)
    s.lathe([(4.4, 46.2), (4.8, 47.2), (3.8, 47.4)], 'brass', n=10); [s.spike((3.9 * math.sin(a), 47, 3.9 * math.cos(a)), (4.6 * math.sin(a), 50.4, 4.6 * math.cos(a)), .8, 'brass', n=4, steps=1) for a in np.linspace(0, TAU, 8)[:-1]]; s.gem((0, 52, 0), 1.7, 4.4, 'neon', n=6); lamp((0, 34, 14), (1, .66, .36), 34); lamp((0, 46, 16), (1, .80, .44), 24); lamp((-14, 14, 22), (1, .6, .3), 26); lamp((14, 14, 22), (1, .6, .3), 26)


def base(s, n=9, seed=1, w=17):
    r = np.random.default_rng(seed)
    for k in range(n):
        with s.at((-w + 2 * w * (k + .5) / n, 0, r.uniform(-3, 4)), (0, r.uniform(-15, 15), 0)):
            shack(s, r, r.uniform(3.4, 5), r.uniform(3, 6.5), 4, .75)


def m_town(s):
    """Bigdig: the Deep Bell in its tower of scaffolding."""
    base(s, 9, 1); [s.tube([(q * 6, 0, z * 4), (q * 3.6, 24, z * 3)], [.9, .7], 'iron', n=5) for q in (-1, 1) for z in (-1, 1)]; [truss(s, (-5.6 + y * .08, y, 3.6), (5.6 - y * .08, y, 3.6), 1.6, (0, 1, 0), 'rust', 4, .3) for y in (7, 14, 21)]; s.lathe([(5.4, 23.4), (4.6, 25), (3.7, 28), (3.2, 31), (2.0, 33), (.8, 33.6)], 'brass', n=12); s.ringtube((0, 23.6, 0), 5.4, .6, 'brass', n=14, k=4, rot=(90, 0, 0)); s.blob((0, 22.6, 0), 1.5, 'hot', n=7, k=4); s.slab([(-7.5, 0), (7.5, 0), (0, 5)], 8, 'copper', c=(0, 35, 0)); [s.tube([(q * 3.6, 24, 3), (q * 5.4, 35.4, 3)], .6, 'iron', n=5) for q in (-1, 1)]; s.gem((0, 41.6, 0), 1.0, 3, 'lamp', n=6); lamp((0, 27, 12), (1, .80, .42), 26); lamp((0, 8, 14), (1, .66, .34), 22)


def m_rust(s):
    """The Rustworks: three stacks leaning on each other, a furnace mouth, slag."""
    base(s, 8, 2)
    for x, h, w in ((-8, 30, 2.6), (0, 38, 3.0), (8.5, 27, 2.4)):
        s.tube(bend([(x, 0, 0), (x * .96, h * .5, 0), (x * 1.06 + 1, h, 0)], 4), [w * 1.3, w, w * .9, w * .86, w * 1.15], 'rust', n=8); s.blob((x * 1.06 + 1, h + .6, 0), (w, w * .8, w), 'fire', n=7, k=4); s.belt((x, h * .4, 0), w * 1.04, w * 1.04, 1.1, .3, 'iron', n=8); lamp((x, h, 6), (1, .5, .18), 15)
    with s.at((0, 8, 4)):
        goblin_face(s, 9, 'eye', 'rust', 5)


def m_glimmer(s):
    """The Glimmer Mile: towers of nothing but signs."""
    base(s, 9, 3); cs = ('neon', 'aqua', 'goo', 'beacon', 'neon', 'aqua', 'lamp')
    for k, (x, h) in enumerate(((-12, 20), (-7.4, 28), (-2.4, 36), (3, 31), (7.6, 24), (12, 18))):
        s.box((x, h / 2, 0), (3.6, h, 3.4), 'black', bevel=.3); [s.box((x + q * 1.9, h / 2, 1.6), (.4, h * .96, .5), cs[k % 7]) for q in (-1, 1)]; [s.box((x, y, 1.8), (2.4, 1.1, .3), cs[(k + j) % 7]) for j, y in enumerate(np.arange(4, h - 1, 3.2))]; s.spike((x, h, 0), (x, h + 5, 0), 1.2, cs[(k + 2) % 7], n=4, steps=1)
    lamp((0, 14, 10), (.8, .6, 1), 24)


def m_fuse(s):
    """The Fusewick Canals: cranes over glowing locks."""
    base(s, 7, 4)
    for q, h in ((-1, 26), (1, 32)):
        truss(s, (q * 8, 0, 0), (q * 8, h, 0), 2.6, (1, 0, 0), 'hazard', 7, .5); truss(s, (q * 14, h, 0), (q * -7, h + 3, 0), 2.2, (0, 1, 0), 'hazard', 7, .42); s.tube([(q * -4, h + 1, 0), (q * -4, h - 12, 0)], .3, 'rope', n=4); s.box((q * -4, h - 14, 0), (5, 4, 4), 'wood', rot=(0, 12, 6), bevel=.3); s.blob((q * -7, h + 5, 0), .9, 'beacon', n=6, k=3); s.box((q * 6, h - 3.4, 2), (3.4, 3.6, 3), 'rust', bevel=.4); s.box((q * 6, h - 3, 3.6), (2.4, 1.8, .2), 'lamp')
    s.box((0, 1.2, 6), (34, 2, 3), 'goo'); lamp((0, 5, 10), (.36, 1, .34), 26)


def m_sprocket(s):
    """Sprocket Row: a market under a great cog, its spokes hung with bulbs."""
    base(s, 11, 5, 19)
    with s.at((0, 20, 0)):
        gear(s, 14, 2, 14, 'copper', 6, 'brass'); [s.blob((13.4 * math.sin(a), 13.4 * math.cos(a), 1.5), .8, ('lamp', 'neon', 'aqua')[k % 3], n=6, k=4) for k, a in enumerate(np.linspace(0, TAU, 19)[:-1])]
    [s.tube([(q * 9, 0, 0), (q * 1, 20, -2)], [1.2, .8], 'iron', n=5) for q in (-1, 1)]; lamp((0, 20, 14), (1, .6, .5), 28); lamp((0, 6, 12), (1, .66, .34), 20)


def m_seams(s):
    """The Deep Seams: a derrick over the pit, seams of gold in the rock at its foot."""
    r = np.random.default_rng(6); [s.blob((x, 2, r.uniform(-3, 2)), (5, r.uniform(3, 6), 4), 'dark', n=7, k=4, power=2.5, crease=25) for x in (-13, -7, 0, 7, 13)]; [s.tube(bend([(x, 1, 4.6), (x + 2, 4, 4.4), (x + 1, 7, 3)], 4), .45, 'seam', n=4) for x in (-13, -5, 4, 11)]
    [s.tube([(q * 9, 3, z * 4), (q * 1.4, 36, z * 1)], .7, 'iron', n=4) for q in (-1, 1) for z in (-1, 1)]; [truss(s, (-9 + y * .22, y, 3), (9 - y * .22, y, 3), 1.6, (0, 1, 0), 'rust', 4, .3) for y in (10, 18, 26)]; s.tube([(0, 36, 0), (0, 2, 0)], 1.0, 'tin', n=6); s.box((0, 37, 0), (5, 2, 5), 'rust', bevel=.4); s.blob((0, 40, 0), 1.4, 'beacon', n=6, k=4); lamp((0, 38, 8), (1, .24, .16), 16); lamp((0, 6, 12), (1, .66, .26), 22)


MARKS = (m_casino, m_town, m_rust, m_glimmer, m_fuse, m_sprocket, m_seams)


def marks():
    """Each in its cell, 60 m to 256 pixels, its foot on the cell's bottom edge."""
    page = np.zeros((512, 1024, 4), np.uint8)
    for i, m in enumerate(MARKS):
        LAMPS.clear(); s = Scene(m.__name__); m(s); T, n, uv, tex, tint, L, fl = gather(s, 5); cv = Canvas(256, 256, (0, 0, 0)); cv.R = np.stack([[-1.0, 0, 0], [0, 1, 0], [0, 0, -1]]); cv.eye = np.array([0, 29.0, 600.0]); cv.k = 256 / 60 * 600
        cv.tris(T, n, uv, tex, SHEETS, tint=tint, light=L, twosided=True, glow=False); im = reduce(srgb(np.clip(cv.rgb, 0, 1))); y, x = i // 4 * 256, i % 4 * 256; page[y:y + 256, x:x + 256, :3] = im * 255 + .5; page[y:y + 256, x:x + 256, 3] = (cv.z < 1e8) * 255
    return page


GEARS = [  # bearing, height, radius (degrees), which picture, turn (teeth a second at half speed; - = the other way): kept in step with WizardsVRCSceneBuilder.CaveSky.cs
    (0, 90, 11.5, 0, 1), (56, 34, 8.5, 1, 1), (67.5, 27.5, 5.0, 2, -1), (131, 47, 7.5, 0, -1), (176, 31, 9.5, 3, 1), (205, 52, 6.0, 2, 1), (252, 36, 8.0, 1, -1), (263.5, 43.5, 5.2, 2, 1), (318, 50, 7.0, 0, 1), (337, 29, 5.5, 2, -1)]


def build():
    s = Scene('CavernSky'); s.hewn = .0
    shell(s); ribs(s); crown(s); patches(s); pipes(s); scaffold(s); city(s)
    furnace(s, 26, 24, .95); drill(s, 98, 38, .95); pumps(s, 152, 24, .9); wheel_digger(s, 183, 31, 1.0); crane(s, 226, 33, .95); furnace(s, 280, 27, .85); hammer(s, 300, 47, .8); drill(s, 351, 45, .8); crane(s, 118, 22, .8, -1); horns(s, 242, 16, .9); horns(s, 78, 20, .75); pumps(s, 324, 21, .85); hammer(s, 44, 50, .75)
    for b in (15, 141, 214, 292):
        lift(s, b)
    for b, e, r, pic, d in GEARS[1:]:                   # the frames the turning gears sit in: a dark well, a bearing arm across it
        with s.on(b, e, 90):
            q = 90 * math.tan(math.radians(r)); A = np.linspace(0, TAU, 25)[:-1]; s.rings([[(q * 1.10 * math.cos(a), q * 1.10 * math.sin(a), -2) for a in A], [(q * 1.10 * math.cos(a), q * 1.10 * math.sin(a), 1.4) for a in A], [(q * 1.02 * math.cos(a), q * 1.02 * math.sin(a), 1.4) for a in A], [(q * 1.02 * math.cos(a), q * 1.02 * math.sin(a), -1) for a in A]], 'iron', cap0=False, cap1='black', crease=30)
            [s.blob((q * 1.06 * math.cos(a), q * 1.06 * math.sin(a), 1.6), .6, 'brass', n=5, k=3) for a in A[::2]]
    return s


# ------------------------------------------------------------------ seeing it
SHEETS, SHEET_OF = [], {}


def sheet_of(path):
    if path not in SHEET_OF:
        im = np.asarray(Image.open(os.path.join(ROOT, path)).convert('RGBA')).astype(float); im[..., :3] = lin(im[..., :3] / 255) * 255; im[..., 3] = 255; SHEET_OF[path] = len(SHEETS); SHEETS.append(np.clip(im + .5, 0, 255).astype(np.uint8))
    return SHEET_OF[path]


def gather(s, step=9.0, ambient=True):
    """Everything as triangles with their light: lamps near them, the city's glow from under, the crown's gloom from over."""
    v = np.array(s.v); out = []
    tri, mat = [], []
    for f, m in zip(s.f, s.fmat):
        for k in range(1, len(f) - 1):
            tri.append((f[0], f[k], f[k + 1])); mat.append(m)
    T = v[np.array(tri)]; mat = np.array(mat)
    for _ in range(3):          # cut what's big, so the light can fall across it
        e = np.linalg.norm(T[:, [1, 2, 0]] - T, axis=2); big = e.max(1) > step
        if not big.any():
            break
        a = e[big].argmax(1); B = T[big]; i = np.arange(len(B)); p, q, r = B[i, a], B[i, (a + 1) % 3], B[i, (a + 2) % 3]; m = (p + q) / 2; T = np.concatenate([T[~big], np.stack([p, m, r], 1), np.stack([m, q, r], 1)]); mat = np.concatenate([mat[~big], mat[big], mat[big]])
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; n = np.repeat(n[:, None], 3, 1)
    P_ = T.reshape(-1, 3); N = n.reshape(-1, 3); h = np.clip(P_[:, 1:2] / 90, -.6, 1)
    L = lin([.62, .52, .66]) * (.62 + .38 * N[:, 1:2]) * (1 - .30 * h) + lin([1, .58, .34]) * .62 * np.clip(.35 - N[:, 1:2], 0, 1.3) * np.clip(1.05 - h, 0, 1.2) if ambient else np.full((len(P_), 3), .55) + .4 * np.clip(N @ np.array([-.4, .7, .6]), 0, 1)[:, None]
    for p, c, r in (LAMPS if ambient else []):
        d = p - P_; q = np.linalg.norm(d, axis=1, keepdims=True); L = L + lin(c) * np.clip(1 - q / r, 0, 1) ** 2 * (.35 + .65 * np.clip((N * d).sum(1, keepdims=True) / (q + 1e-9), 0, 1)) * 3.6
    look = [LOOK[m] for m in mat]; tint = lin(np.array([x[1] for x in look])); glow = np.array([x[3] for x in look]); L = L.reshape(-1, 3, 3); L = np.where((glow > 0)[:, None, None], glow[:, None, None], L)
    an = np.abs(n); uv = np.where((an[..., 1] > .6)[..., None], T[..., [0, 2]], np.where((an[..., 0] > an[..., 2])[..., None], T[..., [2, 1]], T[..., [0, 1]])) / np.array([x[2] for x in look])[:, None, None]
    tex = np.array([sheet_of(x[0]) if x[0] else -1 for x in look]); fl = np.array([x[4] for x in look])
    return T, n, uv, tex, tint, np.clip(L, 0, 3), fl


def dome(s, W=2048, H=1024, face=1100):
    T, n, uv, tex, tint, L, fl = gather(s); col = np.zeros((H, W, 3), np.float32); dep = np.zeros((H, W), np.float32); flick = np.zeros((H, W), bool)
    b = (np.arange(W) + .5) / W * TAU; e = ((np.arange(H) + .5) / H - .5) * math.pi; D = np.stack([np.sin(b)[None] * np.cos(e)[:, None], np.repeat(np.sin(e)[:, None], W, 1), np.cos(b)[None] * np.cos(e)[:, None]], -1)
    big = np.abs(D).argmax(-1); sg = np.sign(np.take_along_axis(D, big[..., None], -1))[..., 0]
    for ax in range(3):
        for q in (-1, 1):
            f = np.zeros(3); f[ax] = q; up = (0, 1, 0) if ax != 1 else (0, 0, -q); cv = Canvas(face, face, (0, 0, 0)); cv.R = None
            r = np.cross(up, f); r = r / np.linalg.norm(r); cv.R = np.stack([r, np.cross(f, r), f]); cv.eye = np.zeros(3); cv.k = face / 2
            c = T @ cv.R.T; lo = c[..., 2]
            keep, P2, N2, uv2, tx2, t2, L2, f2 = clip(c, T, n, uv, tex, tint, L, fl)
            cv.tris(P2, N2, uv2, tx2, SHEETS, tint=t2, light=L2, twosided=False, glow=False); fz = Canvas(face, face, (0, 0, 0)); fz.R, fz.eye, fz.k = cv.R, cv.eye, cv.k; fz.tris(P2, N2, uv2, np.full(len(P2), -1), SHEETS, tint=np.repeat(f2[:, None], 3, 1).astype(float), light=np.ones((len(P2), 3, 3)), twosided=False, glow=False)
            on = (big == ax) & (sg == q); d = D[on] @ cv.R.T; x = np.clip((face / 2 + d[:, 0] / d[:, 2] * face / 2).astype(int), 0, face - 1); y = np.clip((face / 2 - d[:, 1] / d[:, 2] * face / 2).astype(int), 0, face - 1); col[on] = cv.rgb[y, x]; dep[on] = cv.z[y, x] / np.maximum(d[:, 2] / np.linalg.norm(d, axis=1), .3); flick[on] = fz.rgb[y, x, 0] > .5
    haze = 1 - np.exp(-np.clip(dep - 40, 0, 200) / 210)[..., None]; ee = (np.arange(H) + .5) / H * 180 - 90; warm = np.where(ee[:, None] > 0, 1, 1) * lin([.42, .26, .22]) * np.clip(1.15 - np.abs(ee) / 70, .22, 1)[:, None]; bright = col.max(-1, keepdims=True); col = col * (1 - haze * np.clip(1.2 - bright, .15, 1)) + warm[:, None, :] * haze * np.clip(1.2 - bright, 0, 1)
    down = np.clip((-ee - 14) / 42, 0, 1)[:, None, None]; col = col * (1 - down * .86) + lin([.05, .035, .045]) * down        # the chasm drinks the light
    return srgb(np.clip(col, 0, 1)), flick


def clip(c, T, n, uv, tex, tint, L, fl, near=.6):
    """Cuts the triangles that cross the camera's plane (they're everywhere round it)."""
    z = c[..., 2]; keep = (z > near).all(1); cross = (z > near).any(1) & ~keep; P2, N2, u2, x2, t2, l2, f2 = [], [], [], [], [], [], []
    for i in np.nonzero(cross)[0]:
        poly = [(T[i, j], n[i, j], uv[i, j], L[i, j], z[i, j]) for j in range(3)]; out = []
        for j in range(3):
            a, b = poly[j], poly[(j + 1) % 3]
            if a[4] >= near: out.append(a)
            if (a[4] >= near) != (b[4] >= near):
                t = (near - a[4]) / (b[4] - a[4]); out.append(tuple(a[k] + (b[k] - a[k]) * t for k in range(5)))
        for j in range(1, len(out) - 1):
            q = (out[0], out[j], out[j + 1]); P2.append([x[0] for x in q]); N2.append([x[1] for x in q]); u2.append([x[2] for x in q]); l2.append([x[3] for x in q]); x2.append(tex[i]); t2.append(tint[i]); f2.append(fl[i])
    j = lambda a, b: np.concatenate([a[keep], np.array(b)]) if len(b) else a[keep]
    return keep, j(T, P2), j(n, N2), j(uv, u2), j(tex, x2), j(tint, t2), j(L, l2), j(fl, f2)


def reduce(rgb, levels=30):
    """15-bit colour with a 4 x 4 dither, as the console would have it."""
    B = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16 - .47; h, w = rgb.shape[:2]; d = np.tile(B, (h // 4 + 1, w // 4 + 1))[:h, :w, None]; return np.clip(np.floor(rgb * levels + .5 + d * .7) / levels, 0, 1)


def gears():
    """The four gears the shader turns: seen square on, 256 to a side, in a 2 x 2 page."""
    page = np.zeros((512, 512, 4), np.uint8)
    for i, (m, teeth, sp, hub) in enumerate((('rib', 16, 6, 'rust'), ('copper', 14, 5, 'iron'), ('brass', 10, 4, 'iron'), ('rust', 18, 8, 'brass'))):
        s = Scene('Gear%d' % i); gear(s, 10, 2.2, teeth, m, sp, hub); s.ringtube((0, 0, .9), 6.9, .35, 'brass' if m != 'brass' else 'iron', n=24, k=4); T, n, uv, tex, tint, L, fl = gather(s, 4, False); L = L * np.array([1, .80, .66]) * .62
        cv = Canvas(256, 256, (0, 0, 0)); cv.R = np.stack([[-1.0, 0, 0], [0, 1, 0], [0, 0, -1]]); cv.eye = np.array([0, 0, 100.0]); cv.k = 256 / 2 / (10.3 / 100); cv.tris(T, n, uv, tex, SHEETS, tint=tint, light=L, twosided=True, glow=False)
        im = reduce(srgb(np.clip(cv.rgb, 0, 1))); y, x = i // 2 * 256, i % 2 * 256; page[y:y + 256, x:x + 256, :3] = im * 255 + .5; page[y:y + 256, x:x + 256, 3] = (cv.z < 1e8) * 255
    return page


if __name__ == '__main__':
    out = os.path.join(ROOT, 'Sky'); os.makedirs(out, exist_ok=True); s = build(); print(len(s.f), 'faces,', len(LAMPS), 'lamps')
    rgb, fl = dome(s); im = np.concatenate([reduce(rgb), np.where(fl, .5, 1.0)[..., None]], -1); im = (im[::-1] * 255 + .5).astype(np.uint8)
    Image.fromarray(im).save(os.path.join(out, 'CavernDome.png')); Image.fromarray(gears()).save(os.path.join(out, 'CavernGears.png'))
    Image.fromarray(marks()).save(os.path.join(out, 'CavernMarks.png'))
    if '--look' in sys.argv:
        Image.fromarray(im[..., :3]).save(sys.argv[sys.argv.index('--look') + 1], quality=90)
