"""World 2's hub, Archrock (family Archrock): a town in a dry river's canyon. The canyon itself, its arch and its falls; the stranded steamer is
props_archrock2.py, the buildings props_archrock3.py, what's in them props_archrock4.py. Where each piece stands is lay_archrock.py's business; the
canyon, the arch and the falls are modelled where they stand. x east, z north; you arrive at the south end, looking north up the river.

Heights: the river's bed 0, the banks 5 (Main Street on the west), the ledge 12.5 (the way you come in, the high street), the roost 20, the
desert 34, the crown of the arch 55. Each storey's rooms have the next one's street for a roof."""
import math

import numpy as np

from floors import sector
from land import Land, fine, noise, panel, rough
from people import dk, lt
from props import prop
from props_green import card, clump, flower, greens
from props_rooms import candle, kit
from props_street import cog, wheel
from props_town import beam, quad
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec

F = 'Archrock'
TAU = math.tau
BED, BANK, LEDGE, ROOST, RIM, CROWN = 0.0, 5.0, 12.5, 20.0, 34.0, 55.0
TILES = ('Rock', 'Rock2', 'Rock3', 'Sand', 'Bed', 'Dirt', 'Pave', 'Wall', 'Wall2', 'Trim', 'Roof', 'Stone', 'Adobe', 'Hull', 'Deck', 'Floor', 'Floor2', 'Step', 'Side', 'Paper', 'Paper2', 'Back', 'Ceil', 'Wood', 'Cloth', 'Leaf', 'Metal', 'Copper', 'Water', 'Grass', 'Tile', 'Bark')


def mats(s, step=5.0):
    kit(s); greens(s)
    for n in TILES:
        s.paint('t' + n.lower(), 'tile', C(1, 1, 1), slot='@' + n)
    s.paint('dark', 'wood', C(.33, .20, .13), grain='x'); s.paint('night', 'plain', C(.10, .07, .10)); s.paint('lampg', 'glow', C(1, .80, .42), hot=C(1, .96, .76)); s.paint('rope', 'rope', C(.80, .64, .40)); s.paint('plank', 'wood', C(.66, .46, .30), grain='x', planks=3)
    s.paint('pole', 'wood', C(.52, .36, .24), grain='y'); s.paint('blossom', 'plain', C(1, 1, 1), slot='Petal', brush=.3); s.paint('cloth', 'cloth', C(.95, .95, .95), folds=2, slot='Fabric'); s.paint('rustm', 'metal', C(.60, .34, .22)); s.paint('tin', 'metal', C(.62, .64, .68)); s.paint('brassy', 'metal', C(.92, .68, .28))
    s.paint('clay', 'plain', C(.82, .48, .32)); s.paint('hide', 'leather', C(.56, .34, .20)); s.paint('bone', 'plain', C(.94, .88, .74), brush=.15); s.paint('sandy', 'plain', C(.92, .74, .50)); s.paint('hay', 'straw', C(.96, .76, .34)); s.paint('skyb', 'plain', C(.42, .66, .92), brush=.12); s.paint('seab', 'plain', C(.14, .42, .66), brush=.2); s.paint('duskb', 'plain', C(.20, .16, .40), brush=.12); s.paint('leafy', 'plain', C(.36, .62, .30), brush=.3); s.paint('spirit', 'glow', C(1, 1, 1), slot='Glow', hot=C(1, 1, 1)); s.step = step


# ------------------------------------------------------------------ the plan
def flip(line):
    return [(-x, z) for x, z in line]


def back(line):
    return list(line)[::-1]


RIVER_W = [(-15.5, -82.5), (-18.0, -74), (-18.8, -64), (-17.8, -53), (-16.4, -42), (-16.6, -30), (-17.0, -16), (-16.7, -2), (-17.1, 12), (-17.6, 24), (-19.2, 36), (-20.2, 47), (-19.2, 57), (-16.8, 65)]          # the banks' edges
RIVER_E = [(15.5, -82.5), (18.2, -73), (18.6, -63), (17.4, -52), (16.6, -41), (17.0, -29), (16.7, -15), (17.0, -1), (16.7, 13), (17.8, 25), (19.6, 37), (20.0, 48), (18.8, 58), (16.8, 65)]
OUTLINE = [(66 * math.copysign(abs(math.cos(a)) ** .5, math.cos(a)), 4 + 128 * math.copysign(abs(math.sin(a)) ** .5, math.sin(a))) for a in np.linspace(0, TAU, 73)[:-1]]
RIM_W = [(-5, -104), (-22, -104), (-26, -104), (-27.5, -96), (-37, -88), (-46, -80), (-46, -62), (-46, 44), (-46, 68)]
RIM_E = flip(RIM_W)
SLOT = 5.6                                      # a stairwell between two houses
FRONT = {1: 27.0, 2: 36.0, 3: 45.0}             # how far from the river's middle each storey's fronts stand
DEEP = {1: 14.0, 2: 14.0, 3: 11.5}
FLOOR = {1: BANK, 2: LEDGE, 3: ROOST}
# Every room: (side -1 west / 1 east, storey, from z, to z, how deep it goes)
ROOMS = dict(
    Barber=(-1, 1, -62, -46, 14), Store=(-1, 1, -46, -29, 14), Saddler=(-1, 1, -23.4, -8.4, 14), Wand=(-1, 1, -8.4, 5.6, 14), Assay=(-1, 1, 5.6, 19.6, 14), Marshal=(-1, 1, 25.2, 44.2, 14),
    Kitchen=(-1, 2, -62, -44, 14), Press=(-1, 2, -44, -28, 14), Lodge=(-1, 2, -22.4, -8, 20), Music=(-1, 2, 20, 38, 16),
    Barn=(1, 1, -62, -36, 14), Games=(1, 1, -30.4, -8.4, 14), Fossil=(1, 1, -8.4, 19.6, 14), Wardrobe=(1, 1, 25.2, 44.2, 14),
    Bath=(1, 2, -62, -36, 20), Depot=(1, 2, -30.4, -8, 14), Garden=(1, 2, 20, 38, 14))
# Two rooms let into the south cliff, either side of where you arrive: (from x, to x, how deep), their fronts at z -104, looking north
SOUTH = dict(Welcome=(-22, -5, 12), Glass=(5, 22, 12)); SOUTH_Z = -104.0
WELLS = [(-1, 1, -29), (-1, 1, 19.6), (-1, 2, -28), (-1, 2, 38), (1, 1, -36), (1, 1, 19.6), (1, 2, -36), (1, 2, 38)]          # stairs up to the next storey: side, storey, from z
OPEN = (19.6, 38)                               # ... and the ones a rope bridge leaves from
CELL = 12.0
CLIFF = [(q, z) for q in (-1, 1) for z in (-62, -50, -38, -26, 21, 33)] + [(-1, 45)]          # the cliff rooms on the roost, from z to z + CELL


# The tunnels' mouths: (street, place, the way in: a bearing). Each runs 15.6 m in and turns to its own right, 12.8 m that way and 2.8 the other, 5 high.
GATES = [('TumbleweedRow', (-27, BANK, -76.5), 270), ('CoyoteGulch', (-27, BANK, 50), 270), ('CopperbottomMine', (-36, LEDGE, 48.5), 270), ('IronLineRailyard', (30.2, LEDGE, 44), 0), ('ThunderMesa', (46, ROOST, 58), 90), ('LonesomeBend', (27, BANK, -66), 90)]
NOON, RING = -63.0, 45.0                        # the middles of the noon circle and of the practice ring, down in the bed
RAIL_X = 30.2                                   # the railway on the east ledge: it goes into the rock by the way to the railyard, and so do you


def beds():
    return [(-1, .3, 'trock3'), (.9, .5, 'trock3'), (1.2, .15, 'trock'), (2.7, .25, 'trock'), (3.0, .7, 'trock2'), (4.2, .6, 'trock2'), (5, 0, 'trock'), (6.2, .4, 'trock'), (6.5, .9, 'trock3'), (8.0, .8, 'trock3'), (8.4, .3, 'trock'), (9.95, .4, 'trock'), (10.6, .95, 'trock2'),
            (11.8, .7, 'trock2'), (12.5, 0, 'trock'), (14, .5, 'trock'), (14.4, 1.0, 'trock3'), (16.2, .8, 'trock3'), (16.6, .35, 'trock2'), (17.45, .6, 'trock2'), (18.6, .9, 'trock2'), (20, 0, 'trock'), (21.8, .5, 'trock'), (22.3, 1.1, 'trock2'), (24.2, .9, 'trock2'), (24.95, .4, 'trock3'),
            (27.2, .6, 'trock3'), (27.8, 1.2, 'trock'), (30, 1.0, 'trock'), (30.6, .5, 'trock2'), (32.6, .9, 'trock2'), (33.2, .3, 'trock'), (34, 0, 'trock')]


# the falls: an alcove like half a bowl, its mouth in the north wall
FALLS_Z, FALLS_R, FALLS_N, SCREEN_Z = 68.0, (35.0, 25.0, 44.0), 2.6, 105.0
ROWS = [(14 + 2.9 * k, .55 * k) for k in range(10)]          # (from this far from the screen, this high)
AISLES = (-42, -16, 16, 42)                     # bearings of the ways down between the seats, from the middle one
IN_Z, IN_Z1, IN_Y, STEPS_IN = 61.0, SCREEN_Z - 37.2, 3.45, 15          # the way in: its foot, its head (the eighth row), how far it climbs


def mouth(n=26, grow=1.0):
    """The falls' mouth in its own plane: (x, y)."""
    p = 2 / FALLS_N; return [(grow * FALLS_R[0] * math.copysign(abs(math.cos(a)) ** p, math.cos(a)), BANK + grow * FALLS_R[1] * abs(math.sin(a)) ** p) for a in np.linspace(0, math.pi, n + 1)]


_land = None


def land():
    global _land
    if _land is not None:
        return _land
    L = Land(OUTLINE, RIM, 'tsand', 'trock', beds())
    L.shelf = {'tsand': lambda x, z: 1.5 * (noise(x * .09, z * .09, 0, 2) - .5) + .5 * (noise(x * .31, z * .31, 0, 9) - .5), 'tbed': lambda x, z: .55 * (noise(x * .22, z * .22, 0, 4) - .5) * min(1, max(0, min(math.hypot(x, z - NOON) - 11.5, math.hypot(x, z - RING) - 10.5) / 3))}          # (level where people fight: the noon circle and the practice ring)
    rw, re = (lambda q: rough(q, .9, 3.2, 11))(RIM_W[2:6]) + RIM_W[6:], (lambda q: rough(q, .9, 3.2, 12))(RIM_E[2:6]) + RIM_E[6:]; rw, re = RIM_W[:2] + rw, RIM_E[:2] + re
    L.area(LEDGE, rw + back(re), 'tpave')
    # rock the storeys stand between: the south end's shoulders, and the north end's over the tunnels
    sw = lambda k: [(-26.5, -104), (-46, -104), (-46, -62), (-36, -62)] + rough([(-36, -62), (-36.5, -74), (-34, -84), (-26.5, -93), (-25.5, -104)], .8, 3, k)[1:-1]
    L.area(ROOST, sw(21), 'tsand'); L.area(ROOST, back(flip(sw(23))), 'tsand')
    L.area(ROOST, [(-46, 43.6), (-46, 68), (-36, 68), (-36, 60), (-36, 51.3), (-36, 45.7), (-36, 43.6)], 'tpave')
    L.area(ROOST, [(46, 68), (46, 60.8), (46, 55.2), (46, 43.6), (36, 44), (32.95, 44), (27.45, 44), (27, 44.2), (27, 56), (27.6, 68)], 'tpave')
    # the banks
    nw, ne = rough([(-27, 52.8), (-27.8, 60), (-28, 68)], .5, 3, 31)[1:], rough([(28, 68), (27.4, 58), (27, 44.2)], .5, 3, 32)[:-1]
    se, s2 = [(27, -62), (27, -63.2), (27, -68.8)] + rough([(27, -68.8), (27.3, -76), (26.5, -82.5)], .6, 3, 33)[1:], [(-26.5, -82.5), (-27, -79.3), (-27, -73.7)] + rough([(-27, -73.7), (-27.4, -68), (-27, -62)], .6, 3, 34)[1:]
    L.area(BANK, [(-41.5, -62), (-41.5, 44.2), (-27, 44.2), (-27, 47.2), (-27, 52.8)] + nw + [(-20, 68), (20, 68)] + ne + [(27, 44.2), (41.5, 44.2), (41.5, -62)] + se + s2, 'tdirt')
    L.area(BANK, [(-34.6, 67), (-34.6, 68)] + [(1.03 * x, FALLS_Z + 1.03 * (y - BANK) * FALLS_R[2] / FALLS_R[1]) for x, y in back(mouth(20))][1:-1] + [(34.6, 68), (34.6, 67)], 'tdirt')
    L.area(BED, RIVER_W + back(RIVER_E), 'tbed')
    for _, (x, y, z), b in GATES:               # the tunnels' mouths are cut through the face
        dx, dz = math.sin(math.radians(b)), math.cos(math.radians(b)); hx, hz = 2.75 * abs(dz) + 1.2 * abs(dx), 2.75 * abs(dx) + 1.2 * abs(dz); L.skip(x - hx, x + hx, y - .1, y + 4.95, z - hz, z + hz); L.calm.append((x, z, 3.4))
    # the picture house's rows, down to the pool the falls once had
    r1 = ROWS[-1][0] + 3.4; L.area(BANK, sector(0, SCREEN_Z, 10, r1, 128, 232, 16), 'tpave', 'tstone')
    for r, y in ROWS[::-1]:
        L.area(y - .4, sector(0, SCREEN_Z, 6, r + 2.9, 128, 232, 16), 'tstep', 'tstone')
    for r, y in ROWS[1:]:                       # half steps, where the aisles go down
        [L.area(y - .4 - .275, sector(0, SCREEN_Z, r - .5, r + .02, 180 + b - 58 / r, 180 + b + 58 / r, 2), 'tpave', 'tstone') for b in AISLES]
    for k in range(STEPS_IN):                   # and the way in from the river bed, up through the back rows
        L.area(IN_Y * k / STEPS_IN, [(-2.1, IN_Z + (IN_Z1 - IN_Z) * k / STEPS_IN), (2.1, IN_Z + (IN_Z1 - IN_Z) * k / STEPS_IN), (2.1, IN_Z1 + .02), (-2.1, IN_Z1 + .02)], 'tpave', 'tstone')
    L.area(-.4, sector(0, SCREEN_Z, -4, 14, 128, 232, 16)[:17] + [(-9, SCREEN_Z + 1), (9, SCREEN_Z + 1)], 'tpave', 'tstone')
    # nothing to see where there's a house against it
    for n, (q, st, z0, z1, d) in ROOMS.items():
        L.skip(q * (FRONT[st] - .2), q * (FRONT[st] + d + 4), FLOOR[st] - .1, FLOOR[st] + 7.5, z0 - 1.2, z1 + 1.2)
    for q, z in CLIFF:
        L.skip(q * 44, q * 58, ROOST - .1, ROOST + 7.3, z, z + CELL)
    for x0, x1, d in SOUTH.values():
        L.skip(x0, x1, LEDGE - .1, LEDGE + 7.5, SOUTH_Z - 1.5, SOUTH_Z + 1.5)
    for q, st, z in WELLS:
        L.skip(q * (FRONT[st] - .2), q * (FRONT[st] + 16), FLOOR[st] - .1, FLOOR[st] + 7.5, z - 1.2, z + SLOT + 1.2)
    L.skip(-70, -40, LEDGE, RIM, -8, 20); L.skip(40, 70, LEDGE, RIM, -8, 20)          # the arch stands here
    L.skip(-47, 47, BANK, RIM, FALLS_Z - .1, FALLS_Z + .1, RIM); L.skip(-60, 60, BANK, RIM, FALLS_Z + .3, 130, RIM)          # the falls' own wall, and its bowl
    L.bare(-45.9, -27.2, -61.9, 44); L.bare(27.2, 45.9, -61.9, 44)
    for k in range(-5, 5):                      # the hollow in the arch comes up through the desert here (its rim's rock covers the edge)
        n = min(abs(k), abs(k + 1)) * .95; w = math.sqrt(4.75 ** 2 - n * n); L.bare(SHAFT[0] - w, SHAFT[0] + w, SHAFT[1] + k * .95, SHAFT[1] + (k + 1) * .95)
    _land = L; return L


PARTS = [(x0, x1, z0, z1) for z0, z1 in ((-200, -80), (-80, -46), (-46, -12), (-12, 22), (22, 56), (56, 200)) for x0, x1 in ((-200, -23), (-23, 23), (23, 200))]


@prop(F, 64, n=len(PARTS), ground=None)
def Canyon(s, i):
    mats(s); land().build(s, *PARTS[i])


# ------------------------------------------------------------------ the desert round it
def dune(x, z, d):
    u = min(1, d / 60); return RIM + (1 - u) * (1.5 * (noise(x * .09, z * .09, 0, 2) - .5) + .5 * (noise(x * .31, z * .31, 0, 9) - .5)) + u * (9 * (noise(x * .018, z * .018, 0, 6) - .45) + 2.5 * (noise(x * .05, z * .05, 0, 8) - .5)) - d * .012


@prop(F, 32, n=8, ground=None)
def Desert(s, i):
    mats(s, 60); O = np.array(fine(OUTLINE, 9.0)); n = len(O); k0, k1 = n * i // 8, n * (i + 1) // 8; D = [0, 7, 18, 34, 58, 95, 150, 235, 360]; V = []
    for k in range(k0, k1 + 1):
        p = O[k % n]; w = p - [0, 4]; w = w / np.linalg.norm(w)
        for d in D:
            q = p + w * d; V.append((q[0], dune(q[0], q[1], d) if d else land().lift(q[0], q[1], RIM, 'tsand'), q[1]))
    m = len(D); f = [t for a in range(k1 - k0) for b in range(m - 1) for t in ((a * m + b, a * m + m + b, a * m + b + 1), (a * m + b + 1, a * m + m + b, a * m + m + b + 1))]
    s.mesh(np.array(V), f, 'tsand', orient=False); s.f[-len(f):] = [q[::-1] if np.cross(np.array(V[q[1]]) - V[q[0]], np.array(V[q[2]]) - V[q[0]])[1] < 0 else q for q in s.f[-len(f):]]


@prop(F, 32, ground=None)
def FallsTop(s):
    """The desert over the picture house's roof: without it you'd look down into it from the lookout and the balloon. @Sand."""
    mats(s, 60); p = 2 / FALLS_N; B = [(1.10 * FALLS_R[0] * math.copysign(abs(math.cos(a)) ** p, math.cos(a)), 67.0 + 1.08 * FALLS_R[2] * abs(math.sin(a)) ** p) for a in np.linspace(0, math.pi, 25)]; B += [(x, 67.0) for x in np.linspace(-36, 36, 13)[1:-1]]; c = np.array([0, 84.0]); n = len(B); K = (0, .25, .5, .75, .93, 1.0); V = []
    for k in K:
        for b in B:
            q = c + (np.array(b) - c) * k; V.append((q[0], land().lift(q[0], q[1], RIM, 'tsand') + (.05 if k < .95 else -.16 if q[1] > 67.1 else .02) + (.5 * (noise(q[0] * .12, q[1] * .12, 0, 5) - .5) if k < .9 else 0), q[1]))
    f = [t for j in range(len(K) - 1) for i in range(n) for t in ((j * n + i, j * n + (i + 1) % n, (j + 1) * n + i), (j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))]
    s.mesh(np.array(V), f, 'tsand', orient=False); s.f[-len(f):] = [q[::-1] if np.cross(np.array(V[q[1]]) - V[q[0]], np.array(V[q[2]]) - V[q[0]])[1] < 0 else q for q in s.f[-len(f):]] if s.f[-1][0] < len(V) else s.f[-len(f):]


# ------------------------------------------------------------------ the arch
ARCH_Z, ARCH_IN, ARCH_OUT = 6.0, (36.0, 31.5), (66.0, 42.0)          # its middle; half its width and its height, inside and outside, from the ledge up
SHAFT = -54.0, ARCH_Z                          # the middle of the hollow in its west leg (props_archrock5.py: a stair winds up inside it)


def arch_x(y, r):
    a = ARCH_IN if r == 0 else ARCH_OUT; return a[0] * math.sqrt(max(0, 1 - ((y - LEDGE) / a[1]) ** 2))


def arch_top(x):
    """How high its back is, x from the middle."""
    return LEDGE + ARCH_OUT[1] * math.sqrt(max(0, 1 - (x / ARCH_OUT[0]) ** 2))


def arch_wide(y):
    """Half how wide it is (north to south) at height y."""
    u = min(1, max(0, (y - LEDGE) / 40)); return 14 - 6 * u ** .8


@prop(F, 64, n=4, ground=None)
def Arch(s, i):
    """A quarter of it each: west leg, west half of the span, east half, east leg."""
    mats(s); q = -1 if i < 2 else 1; leg = i in (0, 3)
    # heights up the inside, and as far round the outside at the same turn
    Y = [12.4, 14.4, 16.2, 18.2, 20, 21.8, 23.7, 26, 28.5, 31] if leg else [31, 33.5, 36, 38.2, 40, 41.5, 42.7, 43.5, 44]
    rows = []
    for y in Y:
        sn = min(1, (y - LEDGE) / ARCH_IN[1]); cs = math.sqrt(max(0, 1 - sn * sn)); xi, xo, yo = ARCH_IN[0] * cs, ARCH_OUT[0] * cs, LEDGE + ARCH_OUT[1] * sn; w = arch_wide(yo * .5 + y * .5) if y > 12.5 else 14
        ring = []
        for u, z in ((0, -w * .86), (0, -w * .5), (0, -1.7), (0, 1.7), (0, w * .5), (0, w * .86), (.14, w), (.4, w * 1.0), (.68, w * .98), (.9, w * .9), (1, w * .66), (1, w * .22), (1, -w * .22), (1, -w * .66), (.9, -w * .9), (.68, -w * .98), (.4, -w), (.14, -w)):
            x, h = lerp(xi, xo, u), lerp(y, yo, u); k = 0 if u == 0 and abs(z) < 2 else 1 if u < 1 else .35; g = k * (1.7 * (noise(x * .16, h * .3, z * .16, 41 + i) - .45) + (.5 if 1 < int(h * .55) % 5 < 4 else 0)); d = np.array([math.copysign(1, z) * (1 if 0 < u < 1 else 0), 0]); nx = (-cs if u == 0 else cs if u == 1 else 0) * g; ny = (-sn if u == 0 else sn if u == 1 else 0) * g
            if y in (12.4,) or u == 0 and y < 25:
                nx *= .25; ny *= 0
            ring.append((q * (x + nx), h + ny, ARCH_Z + z + d[0] * g * .7))
        rows.append(ring)
    if not leg:                                 # the two halves meet in the middle
        rows[-1] = [(0.0, LEDGE + ARCH_IN[1] if u == 0 else LEDGE + ARCH_OUT[1] if u == 1 else lerp(44, 54.5, u), ARCH_Z + z) for u, z in ((0, -6.9), (0, -4), (0, -1.7), (0, 1.7), (0, 4), (0, 6.9), (.14, 8), (.4, 8), (.68, 7.8), (.9, 7.2), (1, 5.3), (1, 1.8), (1, -1.8), (1, -5.3), (.9, -7.2), (.68, -7.8), (.4, -8), (.14, -8))]
    n = len(rows[0]); V = np.array(rows).reshape(-1, 3); by = {}
    for a in range(len(rows) - 1):
        for b in range(n):
            c = (b + 1) % n; f = (a * n + b, (a + 1) * n + b, (a + 1) * n + c, a * n + c); m = V[list(f)].mean(0)
            if i == 0 and b == 2 and (12.4 <= Y[a] < 16.2 or 20 <= Y[a] < 23.7) and not (Y[a] == 12.4 and False):          # the ways into the chimney
                continue
            if i < 2 and 10 <= b <= 12 and -60 < m[0] < -49:          # ... and out at the top of it: what's left of these round its mouth
                g = 10; U = np.linspace(0, 1, g + 1); W = np.array([[(V[f[0]] * (1 - u) + V[f[1]] * u) * (1 - v) + (V[f[3]] * (1 - u) + V[f[2]] * u) * v for v in U] for u in U]).reshape(-1, 3); fs = [(r * (g + 1) + c, (r + 1) * (g + 1) + c, (r + 1) * (g + 1) + c + 1, r * (g + 1) + c + 1) for r in range(g) for c in range(g)]
                s.mesh(W, [h for h in fs if math.hypot(W[list(h)][:, 0].mean() - SHAFT[0], W[list(h)][:, 2].mean() - SHAFT[1]) > 5.45], 'trock', orient=False); continue
            f = f if q < 0 else f[::-1]; by.setdefault('trock3' if b < 5 else 'trock', []).append(f)
    for m, fs in by.items():
        s.mesh(V, fs, m, orient=False)


def _band(y):
    return ('trock', 'trock3', 'trock2', 'trock', 'trock2', 'trock3', 'trock')[int((y + .8 * math.sin(y * 3)) / 3.1) % 7]


# ------------------------------------------------------------------ the falls
@prop(F, 64, n=3, ground=None)
def Falls(s, i):
    """0: the wall round its mouth; 1, 2: the two halves of its bowl."""
    mats(s); a_, b_, c_ = FALLS_R; p = 2 / FALLS_N
    if i == 0:
        M = mouth(26)
        def to(x, y):
            e = (abs(x / a_) ** FALLS_N + (max(0, y - BANK) / b_) ** FALLS_N) ** (1 / FALLS_N) - 1; k = min(1, max(0, e * 3)) * min(1, max(0, (RIM - y) / 2.5)) * min(1, max(0, (46 - abs(x)) / 3)); return (x, y if y < RIM - .01 else land().lift(x, FALLS_Z, RIM, 'tsand'), FALLS_Z - k * (land().out(x, y, FALLS_Z) * 1.4 + .2))
        T = {}
        hole_ = back(M)[:]; hole_ = [(x, max(y, BANK)) for x, y in hole_]
        from land import cdt
        for t in cdt([[(-46.2, BANK - .6), (46.2, BANK - .6), (46.2, RIM), (-46.2, RIM)]], [[(M[0][0], BANK - .7)] + M + [(M[-1][0], BANK - .7)]], (3.4, 3.0)):
            T.setdefault(_band(sum(q[1] for q in t) / 3), []).append(t)
        for m, ts in T.items():
            V, fs = [], []
            for t in ts:
                k = len(V); V += [to(*q) for q in t]; fs.append((k + 2, k + 1, k))
            s.mesh(np.array(V), fs, m, orient=False)
        return
    A = np.linspace(0, math.pi / 2, 12) if i == 2 else np.linspace(math.pi / 2, math.pi, 12); S = [0, .06, .14, .24, .36, .5, .64, .78, .9, 1]; rows = []
    for t in S:
        z = math.sin(t * math.pi / 2) ** p if t else 0; r = (max(0, 1 - z ** FALLS_N)) ** (1 / FALLS_N); row = []
        for a in A:
            x, y = a_ * r * math.copysign(abs(math.cos(a)) ** p, math.cos(a)), BANK + b_ * r * abs(math.sin(a)) ** p; w = np.array([x, y, FALLS_Z + c_ * z]); k = min(1, t * 6) * min(1, (y - BANK) / 3) * (0 if t == 1 else 1); g = k * (2.2 * noise(x * .12, y * .28, w[2] * .12, 51) + (.9 if int(y * .5) % 3 == 1 else 0) - .4); c = np.array([0, BANK + 6, FALLS_Z + 12]); d = c - w; d /= np.linalg.norm(d); row.append(w + d * g)
        rows.append(row)
    n = len(A); V = np.array(rows).reshape(-1, 3); by = {}
    for a in range(len(S) - 1):
        for b in range(n - 1):
            f = (a * n + b, a * n + b + 1, (a + 1) * n + b + 1, (a + 1) * n + b); m = V[list(f)].mean(0); k = np.cross(V[f[1]] - V[f[0]], V[f[2]] - V[f[0]]) + np.cross(V[f[2]] - V[f[0]], V[f[3]] - V[f[0]])
            if k @ (np.array([0, BANK + 4, FALLS_Z + 14]) - m) < 0:
                f = f[::-1]
            by.setdefault(_band(m[1]), []).append(f)
    for m, fs in by.items():
        s.mesh(V, fs, m, orient=False)
