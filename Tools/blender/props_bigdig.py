"""World 3's hub, part 1 (family Bigdig): Bigdig, a town of great cogwheels hung one above another in the shaft its Big Drill dug, over a lake of singing gold.
This has the plan everything else goes by, the shaft's wall and the mountain it's in, the drill and its derrick, the cogs themselves and the ways between them.

x east, z north, y up; y 0 is Lodestone Square, the cog in the middle. You arrive on the west side, looking east. From there it goes both ways round: up by the hotel,
the neon deck, the glasshouse and the clock to the crown, under the derrick; down by the brawl pit, the forge and the quay to the hot springs on the lake's shore."""
import math

import numpy as np

from floors import Floor, disc as disc_, rect, sector
from land import hole, noise, panel, reveal
from people import dk, lt
from props import prop
from props_green import card, clump, flower, greens
from props_rooms import candle, kit
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec

F, TAU = 'Bigdig', math.tau
TILES = ('Rock', 'Rock2', 'Rock3', 'Plate', 'Plate2', 'Grate', 'Deck', 'Pave', 'Under', 'Brick', 'Wall', 'Wall2', 'Trim', 'Floor', 'Floor2', 'Step', 'Side', 'Paper', 'Paper2', 'Back', 'Ceil', 'Roof', 'Copper', 'Pipe', 'Cloth', 'Quilt', 'Metal', 'Water', 'Hazard', 'Neon',
         'Stone', 'Wood', 'Tile', 'Grass', 'Leaf', 'Bark', 'Veil', 'Bed', 'Dance')


def mats(s, step=5.0):
    kit(s); greens(s)
    for n in TILES:
        s.paint('t' + n.lower(), 'tile', C(1, 1, 1), slot='@' + n)
    s.paint('night', 'plain', C(.10, .07, .10)); s.paint('rope', 'rope', C(.80, .64, .40)); s.paint('plank', 'wood', C(.46, .29, .22), grain='x', planks=3); s.paint('walnut', 'wood', C(.38, .23, .18), grain='x'); s.paint('walnuty', 'wood', C(.38, .23, .18), grain='y')
    s.paint('brass', 'metal', C(.90, .66, .28)); s.paint('gold', 'metal', C(1.0, .78, .30)); s.paint('copper', 'metal', C(.84, .47, .30)); s.paint('verdi', 'metal', C(.36, .62, .54)); s.paint('iron', 'metal', C(.27, .26, .33)); s.paint('steel', 'metal', C(.62, .64, .72)); s.paint('rust', 'metal', C(.58, .32, .22)); s.paint('tin', 'metal', C(.74, .74, .78))
    s.paint('enam', 'metal', C(.97, .97, .97), slot='Paint'); s.paint('enam2', 'metal', C(.97, .97, .97), slot='Fabric'); s.paint('cream', 'plain', C(.96, .90, .76), brush=.15); s.paint('rubber', 'plain', C(.16, .14, .18), brush=.2); s.paint('cloth', 'cloth', C(.95, .95, .95), folds=2, slot='Fabric'); s.paint('fab', 'cloth', C(.96, .96, .96), slot='Fabric', brush=.3)
    s.paint('bulb', 'glow', C(1, 1, 1), slot='Glow', hot=C(1, 1, 1)); s.paint('spirit', 'glow', C(1, 1, 1), slot='Glow', hot=C(1, 1, 1)); s.paint('neon', 'glow', C(1, 1, 1), slot='Neon', hot=C(1, 1, 1)); s.paint('neon2', 'glow', C(1, 1, 1), slot='Neon2', hot=C(1, 1, 1)); s.paint('lampg', 'glow', C(1, .80, .42), hot=C(1, .96, .76)); s.paint('molten', 'glow', C(1, .66, .18), hot=C(1, .95, .6))
    s.paint('blossom', 'plain', C(1, 1, 1), slot='Petal', brush=.3); s.paint('hide', 'leather', C(.46, .24, .20)); s.paint('clay', 'plain', C(.76, .44, .34)); s.paint('skyb', 'plain', C(.36, .58, .84), brush=.12); s.paint('leafy', 'plain', C(.36, .62, .30), brush=.3); s.step = step


# ------------------------------------------------------------------ the plan
# the cogs: middle (x, z), how high, how big across half, and the hole the drill goes through
COGS = dict(Arrive=(-46.0, -3.0, 3.0, 12.0, 0), Square=(0.0, 0.0, 0.0, 26.5, 7.5), Hotel=(-32.5, 32.5, 9.0, 21.5, 0), Neon=(34.0, 27.0, 17.0, 19.0, 0), Works=(45.0, -6.0, 1.0, 17.0, 0), Garden=(40.6, -11.0, 26.0, 19.0, 0), Pit=(29.0, -34.5, -6.0, 17.0, 0),
            Forge=(-15.0, -41.3, -13.0, 17.0, 0), Library=(1.4, -40.0, 35.0, 15.0, 0), Quay=(-41.4, 7.3, -20.0, 18.0, 0), Crown=(0.0, 0.0, 44.0, 17.0, 6.0), Dock=(5.6, 37.0, 44.0, 9.5, 0), Nest=(0.0, 0.0, 57.0, 8.5, 4.4), Yard=(-35.0, -30.0, 0.5, 11.5, 0),
            Stoop=(9.47, 56.6, 44.0, 4.9, 0))         # (before the airships' tunnel: whoever's bound for Highroller Heights gathers there)
NAMES = list(COGS)
LAKE, SHORE, RIM, TOP = -31.0, -28.0, 53.0, 104.0          # the gold, the shore beside it, the shaft's lip, the derrick's crown
RW, RG = 63.5, 62.6                             # how far out the wall is, and the faces of what's let into it
# the tunnels' mouths: the way they run (a bearing) and how high they stand; the rooms let into the wall (their fronts 11 wide)
GATES = [('GlimmerMile', 54.5, 17.0), ('SprocketRow', 97.6, 1.0), ('Rustworks', 203.0, -13.0), ('DeepSeams', 232.7, -28.0), ('FusewickCanals', 277.0, -20.0), ('HighrollerHeights', 9.5, 44.0)]
DENS = dict(Welcome=(247.0, 3.0, 11.0, 12.0), Mirrors=(292.0, 3.0, 11.0, 12.0), Bilge=(263.5, -20.0, 11.0, 13.0))          # bearing, floor, width, depth
BOILER = (5.5, 10.8, 42.0, 82.0)                # the picture palace: a boiler lying in the north wall: its axis' height, its half width, from z to z
HOTEL = dict(R=18.3, base=9.0, hall=8.1, tiers=((18.3, 17.4), (14.6, 23.4), (10.8, 29.0)))          # the tower on the hotel's cog: its lobby's height, and how wide and how high its storeys are
WALK = (59.6, 68.0)                             # the walk round the shaft's lip: its railing, and the fronts of the private rooms that stand along it
SLOTS, YARDS = 36, (3, 12, 21, 30)              # a house every ten degrees, but for where the derrick's feet stand
HOUSES = [k for k in range(SLOTS) if k not in YARDS]
LIFTS = dict(Rim=((262.0, 57.3, 3.0, 53.0), (270.5, 57.3, 3.0, 53.0)), Quay=((255.0, 55.8, -20.0, 3.0),), Crown=((90.0, 4.85, 0.0, 44.0),))          # what goes up and down: bearing, how far out, from, to
RINGRAIL = (55.2, 50.3)                         # the tram that goes round under the rim: how far out its rail is, how high


def pt(b, r, y=0.0):
    a = math.radians(b); return vec(r * math.sin(a), y, r * math.cos(a))


ZIP = ((42.85, 53.25, 42.85), (-37.3, 3.25, 1.8), 1.2)          # the quick way down: from the rim to the trams; how much its cable sags


def zip_at(u):
    """Where the chair's footboard is, so far along."""
    a, b, s = ZIP; return tuple(p + (q - p) * u - (4 * s * u * (1 - u) if k == 1 else 0) for k, (p, q) in enumerate(zip(a, b)))


def off(a, b):
    """From one bearing to another, the short way."""
    return (a - b + 180) % 360 - 180


def smooth(t):
    t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)


FLATS = [(b, y - .6, y + 6.2, 4.4) for _, b, y in GATES] + [(b, y - .6, y + 7.6, w / 2 + .6) for b, y, w, _ in DENS.values()]


def wall_r(b, y):
    """How far out the shaft's wall is there: rough, flat where something's let into it, dug back behind the hotel."""
    r = RW + 2.6 * (noise(b * .11, y * .10, 0, 3) - .5) + 1.0 * (noise(b * .31, y * .27, 0, 8) - .5); d = math.radians(off(b, 315)); q = 22.4 ** 2 - (46 * math.sin(d)) ** 2
    if q > 0:
        k = smooth((y - 3.5) / 3) * smooth((45 - y) / 4); r = r + max(0, 46 * math.cos(d) + math.sqrt(q) + .5 - r) * k
    for b0, lo, hi, w in FLATS:
        k = smooth(1 - max(abs(math.radians(off(b, b0))) * RW - w, lo - y, y - hi, 0) / 3.2); r += (RG - r) * k
    return r


def on_wall(b, y, out=0.0):
    return pt(b, wall_r(b, y) - out, y)


def ring_pts(R, a0=0, a1=360, n=None):
    n = n or max(3, int(abs(a1 - a0) / 360 * max(16, R * 1.9))); return [(R * math.sin(math.radians(a)), R * math.cos(math.radians(a))) for a in np.linspace(a0, a1, n + 1)]


# ------------------------------------------------------------------ the shaft
@prop(F, 32, n=12, ground=None)
def Shaft(s, i):
    """A twelfth of the shaft's wall, 30 degrees of it round bearing 30 i, from under the gold to the lip. @Rock, Rock2 (low down, where the gold shows), Rock3 (up top)."""
    mats(s, 60); b0, b1 = 30 * i - 15, 30 * i + 15; U = lambda b: math.radians(b) * RW; H = []
    for _, b, y in GATES:
        if abs(off(b, 30 * i)) < 15:
            H.append((y, hole(U(30 * i + off(b, 30 * i)), y - .05, 5.5, 5.0)))
    for b, y, w, d in DENS.values():
        if abs(off(b, 30 * i)) < 15:
            H.append((y, hole(U(30 * i + off(b, 30 * i)), y - .05, w - .6, 6.6)))
    if i == 0:
        H.append((0, [(10.9 * math.cos(a), BOILER[0] + 10.9 * math.sin(a)) for a in np.linspace(0, TAU, 25)[:-1]]))
    for y0, y1, m in ((-35.2, -22.4, 'trock2'), (-22.4, 25.6, 'trock'), (25.6, RIM, 'trock3')):
        panel(s, [(U(b0), y0), (U(b1), y0), (U(b1), y1), (U(b0), y1)], [h for y, h in H if y0 <= y < y1], lambda u, v: tuple(on_wall(math.degrees(u / RW), v)), m, (3.2, 3.2), flip=True)


def busy(b, y0, y1, half=6.0):
    """Is anything let into the wall there?"""
    return any(abs(math.radians(off(b, q))) * RW < half + w and y0 < hi + 2.4 and y1 > lo for q, lo, hi, w in FLATS) or abs(math.radians(off(b, 0))) * RW < 12.5 and y0 < 18 and y1 > -7


@prop(F, 32, n=12, ground=None)
def Belts(s, i):
    """What holds a twelfth of it up: riveted hoops all the way round at five heights, and an upright girder at its left edge. @Plate, Plate2."""
    mats(s, 30); b0 = 30 * i - 15
    for y, h, d in ((-8.0, .9, .55), (13.0, .9, .6), (24.6, 1.1, .7), (39.0, .9, .6), (52.0, 1.8, 1.1)):
        n = 10; run = []
        for k in range(n + 1):
            b = b0 + 3.0 * k; free = y > 50 or not busy(b, y - h / 2, y + h / 2, .4); r = min(wall_r(b, y - h / 2), wall_r(b, y + h / 2)) - d
            if free:
                run.append((b, r))
            if (not free or k == n) and len(run) > 1:
                s.rings([[tuple(pt(q, R + d + 1.2, y - h / 2)), tuple(pt(q, R, y - h / 2)), tuple(pt(q, R, y + h / 2)), tuple(pt(q, R + d + 1.2, y + h / 2))] for q, R in run], 'tplate', crease=30, closed=False, cap0=True, cap1=True)
                [s.blob(pt(q, R - .02, y), (.16, .16, .16), 'brass', n=6, k=3) for q, R in run[::2]]
            if not free:
                run = []
    if i != 0 or True:                          # the upright, with a lamp or a gauge on it here and there
        Y = [y for y in np.arange(-34.0, 53.0, 3.2)]; run = []
        for y in Y + [None]:
            free = y is not None and not busy(b0, y - 1.6, y + 1.6, .3)
            if free:
                run.append(y)
            if (not free) and len(run) > 1:
                R = []
                for q in run:
                    c = on_wall(b0, q, .75); t = pt(b0 + 90, 1.0); o = pt(b0, 1.0); w = .62; R.append([tuple(c + o * 1.6 - t * w), tuple(c - t * w), tuple(c - t * w * .4 + o * .18), tuple(c + t * w * .4 + o * .18), tuple(c + t * w), tuple(c + o * 1.6 + t * w)])
                s.rings(R, 'tplate2', closed=False, cap0=True, cap1=True, crease=20)
                for q in run[1:-1:2]:
                    c = on_wall(b0, q, .80); s.box(tuple(c), (1.36, .5, .14), 'tplate', rot=(0, b0, 0)); s.blob(c - pt(b0, .10), (.12, .12, .12), 'brass', n=6, k=3)
            if not free:
                run = []


@prop(F, 32, ground=None)
def Lake(s):
    """The singing gold the shaft was dug for. @Water."""
    mats(s, 60); n, R = 48, (0, 9, 20, 32, 44, 56, 66.5); V = [(0, 0, 0)] + [tuple(pt(360 * k / n, r)) for r in R[1:] for k in range(n)]; f = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    f += [q for j in range(len(R) - 2) for k in range(n) for q in ((1 + j * n + k, 1 + (j + 1) * n + k, 1 + (j + 1) * n + (k + 1) % n), (1 + j * n + k, 1 + (j + 1) * n + (k + 1) % n, 1 + j * n + (k + 1) % n))]; V = np.array(V); f = [q if np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]])[1] > 0 else q[::-1] for q in f]
    s.mesh(V, f, 'twater', orient=False)


def slope(b):
    """The mountain's side along one bearing, from the shaft's lip to the chasm's floor: (how far out, how high), top first."""
    P = [(63.3, 52.8), (70, 52.8), (78, 52.8), (81.5, 52.4), (84.5, 45), (90, 33), (99, 20), (109, 4), (118, -14), (126, -36), (131, -62), (136, -96)]; c, q = math.sin(math.radians(b)), math.cos(math.radians(b)); out = []
    for k, (r, y) in enumerate(P):
        t = k / (len(P) - 1); sq = 1 / (abs(c) ** 2.8 + abs(q) ** 2.8) ** (1 / 2.8); r = r * (1 + (sq - 1) * t) * (1 - .10 * t * abs(q)); r += (0 if k < 3 else 1.6 * noise(c * 9, .4, q * 9, 6) if k == 3 else 7 * (noise(c * 3.1 + 5, y * .05, q * 3.1, 4) - .5) + 2.5 * (noise(c * 9, y * .16, q * 9, 6) - .5)); out.append((r, y + (0 if k < 3 else 3.0 * (noise(c * 6, k * .7, q * 6, 9) - .5))))
    return out


def ground(b, r):
    """How high the mountain's side is there."""
    P = slope(b); return float(np.interp(r, [a for a, _ in P], [y for _, y in P]))


@prop(F, 32, n=8, ground=None)
def Massif(s, i):
    """An eighth of the mountain the shaft is in, as the boroughs see it: from its lip down to the chasm's floor. @Rock3."""
    mats(s, 60); n = 12; V = []
    for j in range(n + 1):
        b = 45 * (i + j / n); c, q = math.sin(math.radians(b)), math.cos(math.radians(b)); V += [(r * c, y, r * q) for r, y in slope(b)]
    m = len(slope(0)); f = [q for a in range(n) for b in range(m - 1) for q in ((a * m + b, a * m + m + b, a * m + b + 1), (a * m + b + 1, a * m + m + b, a * m + m + b + 1))]; V = np.array(V)
    f = [q if np.dot(np.cross(V[q[1]] - V[q[0]], V[q[2]] - V[q[0]]), V[q[0]] * [1, 0, 1] + [0, 60, 0]) > 0 else q[::-1] for q in f]; s.mesh(V, f, 'trock3', orient=False)


# ------------------------------------------------------------------ the drill, and what it hangs from
def helix(s, r0, r1, y0, y1, turns, w, mat, n=40, up=True, a0=0.0):
    """A fin winding round an upright shaft."""
    R = []
    for k in range(n + 1):
        t = k / n; a = a0 + TAU * turns * t; y = y0 + (y1 - y0) * t; c, q = math.sin(a), math.cos(a); ra, rb = (r(t) if callable(r) else r for r in (r0, r1)); R.append([(ra * c, y - w / 2, ra * q), (rb * c, y - w * .12, rb * q), (rb * c, y + w * .12, rb * q), (ra * c, y + w / 2, ra * q)])
    s.rings(R, mat, closed=False, crease=25)


def gear(s, c, r, w, mat='brass', teeth=10, rot=(0, 0, 0), hub='iron', spokes=0, turn=0.0):
    """A cogwheel, its face to -z: a solid one with a boss, or (with spokes) a rim you can see through."""
    P = [(k + da + turn, q) for k in range(teeth) for da, q in ((-.30, .84), (-.17, 1.0), (.17, 1.0), (.30, .84))]; O = [(math.sin(a * TAU / teeth) * r * q, math.cos(a * TAU / teeth) * r * q) for a, q in P]
    with s.at(c, rot):
        if not spokes:
            s.slab(O, w, mat); s.tube([(0, 0, -w * .85), (0, 0, w * .85)], r * .26, hub, n=8); s.ringtube((0, 0, -w * .5), r * .58, r * .06, mat, n=10, k=3)
        else:
            q = .66; I = [(x * q * (1 if j % 4 in (1, 2) else 1 / .84), y * q * (1 if j % 4 in (1, 2) else 1 / .84)) for j, (x, y) in enumerate(O)]; h = w / 2
            s.rings([[(x, y, z) for x, y in L] for L, z in ((O, -h), (O, h), (I, h), (I, -h), (O, -h))], mat, cap0=False, cap1=False, crease=30)
            for k in range(spokes):
                a = TAU * k / spokes; s.box((math.sin(a) * r * .38, math.cos(a) * r * .38, 0), (r * .16, r * .62, w * .7), mat, rot=(0, 0, -math.degrees(a)))
            s.tube([(0, 0, -w * .9), (0, 0, w * .9)], r * .22, hub, n=8)


def horn(s, path, radii, mat='brass', n=9, dark='night'):
    """A tube that ends open: dark a little way down its throat."""
    s.tube(path, radii, mat, n=n, cap1=False); a, b = np.array(path[-2], float), np.array(path[-1], float); r = radii[-1] if np.ndim(radii[0]) == 0 else radii[-1][1]; q = radii[-2] if np.ndim(radii[0]) == 0 else radii[-2][1]; d = b - a
    s.tube([a + d * .60, a + d * .66], (q + (r - q) * .66) * .97, dark, n=n)


@prop(F, 64, ground=None)
def DrillRod(s):
    """16 m of the Big Drill's shaft, its foot at y 0: two fins winding up it, a coupling at the top. It turns (on y)."""
    mats(s, 99); s.tube([(0, 0, 0), (0, 16, 0)], 2.3, 'steel', n=14); [helix(s, 2.25, 3.5, 0, 16, 1.0, .9, m, 34, a0=a) for a, m in ((0, 'brass'), (math.pi, 'copper'))]
    for y in (.3, 15.6):
        s.lathe([(2.3, y - .8), (3.0, y - .6), (3.0, y + .2), (2.3, y + .4)], 'iron', n=14); [s.blob((3.0 * math.sin(a), y - .2, 3.0 * math.cos(a)), (.22, .22, .22), 'gold', n=6, k=3) for a in np.arange(8) * TAU / 8]


@prop(F, 64, ground=None)
def DrillBit(s):
    """Its business end, 19 m from the coupling down to the point (at y 0): three rows of teeth, sparks of gold still stuck in them."""
    mats(s, 99); P = [(.05, 0), (1.2, 1.6), (3.4, 4.4), (6.0, 8.4), (7.4, 11.6), (7.0, 13.6), (4.4, 15.2), (3.2, 16.4), (3.2, 19.0)]; s.lathe(P, 'steel', n=16); r = lambda t: np.interp(t, [0, .12, .33, .62, .86, 1.0], [.4, 1.2, 3.4, 6.0, 7.4, 7.0])
    for j in range(3):
        a0 = j * TAU / 3; helix(s, lambda t: r(t) * .92, lambda t: r(t) * 1.16 + .5, .6, 13.4, 1.25, 1.5, ('brass', 'copper', 'brass')[j], 40, a0=a0)
        for k in range(11):
            t = (k + .8) / 11.5; a = a0 + TAU * 1.25 * t; q = r(t) * 1.14 + .4; y = .6 + 12.8 * t; d = vec(math.sin(a), 0, math.cos(a)); s.spike(d * q + [0, y, 0], d * (q + 1.3) + vec(math.cos(a), 0, -math.sin(a)) * .7 + [0, y - .8, 0], .42, 'gold' if k % 3 == 1 else 'iron', n=4, steps=1)
    s.lathe([(3.2, 16.6), (4.3, 16.8), (4.3, 17.8), (3.2, 18.0)], 'iron', n=12)
    for k in range(9):
        a, y = k * 2.4, 2.2 + 1.2 * k; q = np.interp(y, [p[1] for p in P[:6]], [p[0] for p in P[:6]]); s.blob((q * math.sin(a), y, q * math.cos(a)), (.55, .40, .55), 'molten', n=6, k=4)


def lattice(s, a, b, w0, w1, bays, chord='iron', brace='rust', r=.22, rb=.11):
    """A girder of four chords and their bracing from a to b, w0 square at its foot, w1 at its head."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); x = np.cross([0, 1, 0], d) if abs(d[1]) < .95 else np.cross([1, 0, 0], d); x /= np.linalg.norm(x); z = np.cross(d, x); C_ = []
    for k in range(bays + 1):
        t = k / bays; c = a + (b - a) * t; w = (w0 + (w1 - w0) * t) / 2; C_.append([c + x * w * p + z * w * q for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for j in range(4):
        s.tube([C_[0][j], C_[bays // 2][j], C_[-1][j]], [r, r, r * .85], chord, n=4)
    for k in range(bays):
        for j in range(4):
            p, q = C_[k][j], C_[k + 1][(j + 1) % 4]
            if (k + j) % 2:
                p, q = C_[k][(j + 1) % 4], C_[k + 1][j]
            s.tube([p, q], rb, brace, n=3); s.tube([C_[k + 1][j], C_[k + 1][(j + 1) % 4]], rb, brace, n=3)


LEGS = (31.0, 121.0, 211.0, 301.0)              # the derrick's four feet, on the shaft's lip


@prop(F, 32, n=4, ground=None)
def DerrickLeg(s, i):
    """One of the derrick's legs, from the shaft's lip to the crown block 104 up, with its lamps. Glow."""
    mats(s, 99); b = LEGS[i]; a, h = pt(b, 66.5, 53.4), pt(b, 6.5, TOP - 3); lattice(s, a, h, 5.4, 2.4, 13, r=.34, rb=.16); s.box(tuple(pt(b, 67, 53.6)), (9, 2.4, 9), 'iron', rot=(0, b, 0), bevel=.4); [s.blob(pt(b + q * 2.6, 65.0 + p * 2.6, 54.9), (.4, .5, .4), 'brass', n=6, k=4) for q in (-1, 1) for p in (0, 1)]
    for t in (.18, .42, .66, .88):
        c = lerp(a, h, t) - pt(b, 2.2 - 1.2 * t); s.tube([c + [0, .9, 0], c], [.18, .75], 'iron', n=8); s.blob(c - [0, .12, 0], (.62, .30, .62), 'bulb', n=8, k=4)


@prop(F, 32, ground=None)
def DerrickTop(s):
    """The crown block, 104 up: the frame the legs meet in, its sheaves, the cable down to the drill, a beacon; and the two hoops that tie the legs together lower down. Glow."""
    mats(s, 99); y = TOP - 3
    for q in (-1, 1):
        s.box((0, y, q * 4.6), (13, 1.4, 1.3), 'iron', bevel=.1); s.box((q * 5.6, y + .1, 0), (1.3, 1.2, 10.4), 'iron', bevel=.1); s.tube([(q * 1.7, y + 2.2, -.4), (q * 1.7, y + 2.2, .4)], [2.2, 2.2], 'brass', n=16); s.ringtube((q * 1.7, y + 2.2, 0), 2.2, .24, 'copper', n=16, k=5); s.tube([(q * 1.7, y + 2.2, -1.2), (q * 1.7, y + 2.2, 1.2)], .3, 'iron', n=6); [s.box((q * 1.7, y + 1.3, p * 1.0), (.5, 2.4, .4), 'iron') for p in (-1, 1)]
    s.box((0, y - .5, 0), (10, .5, 8.4), 'rust'); s.tube([(0, y - .4, 0), (0, y - 9, 0)], [.5, .5], 'rope', n=6); s.lathe([(2.3, y - 14.6), (3.4, y - 13.4), (3.4, y - 11), (1.6, y - 9), (.5, y - 8.4)], 'enam', n=12); s.tube([(0, y + 4.2, 0), (0, y + 10.5, 0)], [.35, .10], 'iron', n=6); s.blob((0, y + 10.8, 0), (.8, .8, .8), 'bulb', n=9, k=6)
    for t, w in ((.30, .30), (.62, .24)):
        P = [lerp(pt(b, 66.5, 53.4), pt(b, 6.5, TOP - 3), t) for b in LEGS]
        for k in range(4):
            a, b = P[k], P[(k + 1) % 4]; s.tube([a, (a + b) / 2 - [0, .8, 0], b], w, 'iron', n=4)


def lining(s, R, mat, to, closed=False, crease=50):
    """A skin over rings of points that's seen from inside: every face of it looks towards to(its middle)."""
    R = np.array(R, float); k, n = R.shape[:2]; V = R.reshape(-1, 3); f = []
    for i in range(k - 1):
        for j in range(n if closed else n - 1):
            q = (i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j); c = V[list(q)].mean(0); f.append(q if np.dot(np.cross(V[q[2]] - V[q[0]], V[q[3]] - V[q[1]]), np.array(to(c), float) - c) > 0 else q[::-1])
    s.mesh(V, f, mat, orient=False, crease=crease)


def dish(s, prof, mat, n=10):
    """The inside of a lampshade: (how wide, how high) from its lip up, seen from below."""
    lining(s, [[(q * math.sin(TAU * k / n), y, q * math.cos(TAU * k / n)) for k in range(n)] for q, y in prof], mat, lambda c: (0, prof[0][1] - 1.0, 0), closed=True)


# ------------------------------------------------------------------ the cogs
TEETH = {n: int(round(c[3] * 1.25)) * 2 for n, c in COGS.items()}


def prof_under(R, well):
    """The line of a cog's underside, rim to hub."""
    h = max(well + 1.4, R * .24); return [(R, 0), (R, -.55), (R - .5, -.75), (R - .7, -2.0), (R - 1.9, -2.3), (R * .62 + h * .1, -2.7), (h + 1.2, -3.4 - R * .035), (h, -4.0 - R * .05)]


@prop(F, 32, n=len(NAMES), ground=None)
def CogBody(s, i):
    """What's under a cog's floor: its rim, its web with ribs and pipes on it, the hub, lamps looking down. Middle of its floor at the origin. @Plate, Under, Pipe; Glow."""
    mats(s, 30); x, z, y, R, well = COGS[NAMES[i]]; P = prof_under(R, well); n = 2 * int(max(16, R * .95)); small = R < 11; A = np.linspace(0, TAU, n + 1)[:-1]
    ring = lambda r, h: [(r * math.sin(a), h, r * math.cos(a)) for a in A]
    for j, m in enumerate(('tplate', 'tplate', 'tplate2', 'tunder', 'tunder', 'tunder', 'tplate')):
        s.rings([ring(*P[j]), ring(*P[j + 1])], m, cap0=False, cap1=False, crease=25)
    r, h = P[-1]
    if well:
        lining(s, [ring(r, h), ring(well, h)], 'tplate', lambda c: c - [0, 5, 0], closed=True); lining(s, [ring(well, h), ring(well, -2.0), ring(well, 0)], 'tunder', lambda c: (0, c[1], 0), closed=True, crease=60)          # (what you see down the hole the drill goes through)
    else:
        s.rings([ring(r, h), ring(r * .6, h - 1.2), ring(r * .55, h - 2.2)], 'tplate', cap0=False, cap1=True, crease=25); s.lathe([(r * .30, h - 2.1), (r * .42, h - 2.5), (r * .20, h - 3.1), (.05, h - 3.5)], 'bulb' if R > 14 else 'brass', n=10)
    k = 8 if small else 12 if R < 20 else 16
    for j in range(k):                          # ribs, each with a lamp by the rim
        a = 360 * (j + .5) / k; r0, r1 = P[-1][0] * .95, R - 1.1
        with s.at((0, 0, 0), (0, a, 0)):
            s.rings([[(-w, y0 + .1, q), (w, y0 + .1, q), (w, y1, q), (-w, y1, q)] for q, y0, y1, w in ((r0, P[-1][1] + .3, P[-1][1] - .4, .30), ((r0 + r1) / 2, -2.4, -3.6 - R * .015, .24), (r1, -1.9, -2.7, .20))], 'iron', crease=20)
            if j % 2 == 0:
                s.tube([(0, -2.5, r1 - .5), (0, -3.0, r1 - .5)], [.10, .34], 'iron', n=6); s.blob((0, -3.06, r1 - .5), (.28, .16, .28), 'bulb', n=7, k=4)
    if not small:                               # pipes wandering about under there
        rr = np.random.default_rng(i + 3)
        for j in range(5):
            a0 = rr.uniform(0, 360); q = rr.uniform(.45, .82) * R; h = -3.1 - .3 * (j % 3); L_ = [pt(a, q, h) for a in np.linspace(a0, a0 + rr.uniform(50, 130), 7)]; s.tube([L_[0] + [0, 1.4, 0]] + L_ + [L_[-1] + [0, 1.4, 0]], .20 + .08 * (j % 2), ('copper', 'brass', 'verdi')[j % 3], n=6)


@prop(F, 32, n=len(NAMES), ground=None)
def CogRim(s, i):
    """Its teeth: a toothed hoop that goes round the cog, under the lip of its floor. It turns (on y)."""
    mats(s, 99); x, z, y, R, well = COGS[NAMES[i]]; n = TEETH[NAMES[i]] // 2; m = 2 * n; r0, r1 = R + .12, R + .62; A = np.linspace(0, TAU, m + 1)[:-1]; ring = lambda r, h: [(r * math.sin(a), h, r * math.cos(a)) for a in A]
    s.rings([ring(r0, -.62), ring(r1, -.62), ring(r1, -1.95), ring(r0, -1.95), ring(r0, -.62)], 'brass' if i % 2 else 'copper', cap0=False, cap1=False, crease=30)
    for k in range(n):
        a = TAU * (k + .5) / n; w = math.pi * (R + 1) / n * .46; d, t = vec(math.sin(a), 0, math.cos(a)), vec(math.cos(a), 0, -math.sin(a)); s.rings([[tuple(d * r + t * q * u + [0, h, 0]) for q, h in ((-1, -.68), (1, -.68), (1, -1.88), (-1, -1.88))] for r, u in ((r1 - .05, w), (R + 1.75, w * .62))], ('brass' if i % 2 else 'copper') if k % 6 else 'gold', cap0=False, crease=25)


# ------------------------------------------------------------------ the ways between them: from, to (x, y, z), how wide
WAYS = [('Arrive', 'Square', (-34.7, 3.0, -2.6), (-26.1, 0.0, -1.6), 6.0), ('Arrive', 'Hotel', (-52.3, 3.0, 6.7), (-50.4, 9.0, 21.0), 3.2), ('Hotel', 'Neon', (-12.4, 9.0, 25.9), (15.6, 17.0, 24.6), 3.4), ('Neon', 'Garden', (50.0, 17.0, 16.6), (56.8, 26.0, -1.2), 2.8),
        ('Garden', 'Library', (27.4, 26.0, -24.4), (15.2, 35.0, -35.6), 2.8), ('Library', 'Crown', (-12.6, 35.0, -35.4), (-12.2, 44.0, -11.4), 2.8), ('Square', 'Boiler', (0.0, 0.0, 26.1), (0.0, 0.02, 42.3), 6.4), ('Square', 'Works', (26.0, 0.0, -3.6), (28.6, 1.0, -4.0), 5.0),
        ('Square', 'Pit', (5.6, 0.0, -25.6), (13.4, -6.0, -40.6), 3.4), ('Pit', 'Forge', (14.7, -6.0, -43.2), (1.3, -13.0, -46.0), 3.0), ('Quay', 'Shore', (-46.6, -20.0, -9.6), (-50.6, -28.0, -24.0), 3.0), ('Forge', 'QuayWalk', (-30.9, -13.0, -46.3), (-57.0, -20.0, -18.6), 3.0), ('Crown', 'Dock', (3.6, 44.0, 16.4), (4.9, 44.0, 27.9), 3.0),
        ('Dock', 'Stoop', (7.34, 44.0, 45.83), (8.62, 44.0, 52.28), 3.2), ('Arrive', 'Yard', (-41.6, 3.0, -13.8), (-39.2, 0.5, -19.6), 3.0), ('Crown', 'Rim', (16.2, 44.0, 4.35), (57.8, 53.0, 15.5), 3.2), ('Crown', 'Rim', (-16.2, 44.0, -4.35), (-57.8, 53.0, -15.5), 3.2)]


def pipe_rail(s, pts, y, h=1.02, gap=1.9, y1=None, mat='brass', post='iron'):
    """A railing of pipes along a line of (x, z): posts with a ball on, three rails, and now and then a little cog let into it."""
    P = [np.array(p, float) for p in pts]; seg = [float(np.linalg.norm(b - a)) for a, b in zip(P, P[1:])]; tot = sum(seg); y1 = y if y1 is None else y1; acc = 0; Q = []
    f = lambda d: (lambda i, r: vec(*(P[i] + (P[i + 1] - P[i]) * (r / max(seg[i], 1e-6))).tolist()[:1], y + (y1 - y) * d / tot, (P[i] + (P[i + 1] - P[i]) * (r / max(seg[i], 1e-6)))[1]))(*_seg(seg, d)); n = max(1, int(round(tot / gap)))
    for q, r in ((h, .055), (h * .55, .035), (.16, .035)):
        s.tube([f(d) + [0, q, 0] for d in sorted(set([0, tot] + list(np.cumsum(seg)[:-1])))], r, mat if q == h else post, n=5 if q == h else 4)
    for k in range(n + 1):
        p = f(tot * k / n); s.tube([p, p + [0, h + .06, 0]], .05, post, n=5); s.blob(p + [0, h + .12, 0], .085, mat, n=6, k=4)


def _seg(seg, d):
    i = 0
    while i < len(seg) - 1 and d > seg[i] + 1e-6:
        d -= seg[i]; i += 1
    return i, min(d, seg[i])


def way_floor(k):
    a, b, p, q, w = WAYS[k]; f = Floor(rect(-1, 1, -1, 1)); f.base = False
    if abs(p[1] - q[1]) < .3:
        d = np.array([q[0] - p[0], q[2] - p[2]]); l = np.linalg.norm(d); n = np.array([d[1], -d[0]]) / l * w / 2; A, B = np.array([p[0], p[2]]), np.array([q[0], q[2]]); f.deck((p[1] + q[1]) / 2, [tuple(A - n), tuple(B - n), tuple(B + n), tuple(A + n)], .34, 'tgrate', 'tunder', 'tplate')
        f.flat = (A, B, n)
    else:
        (p, q) = (p, q) if p[1] < q[1] else (q, p); f.flight((p[0], p[2]), (q[0], q[2]), w, p[1], q[1], 'tgrate', 'tplate', rail=(0, 0)); f.flat = None
    return f


@prop(F, 32, n=len(WAYS), ground=None)
def Way(s, i):
    """A bridge or a flight of stairs between two cogs, in the hub's own place: gratings on girders, pipe rails, chains to hold it. @Grate, Plate, Under; Glow."""
    mats(s, 12); a, b, p, q, w = WAYS[i]; f = way_floor(i); f.build(s); p, q = np.array(p), np.array(q); d = q - p; l = np.linalg.norm(d[[0, 2]]); n = vec(d[2], 0, -d[0]) / l
    for e in (-1, 1):
        o = n * e * (w / 2 - .08); pipe_rail(s, [(p + o)[[0, 2]], (q + o)[[0, 2]]], p[1] + (.06 if abs(d[1]) > .3 else 0), y1=q[1] + (.06 if abs(d[1]) > .3 else 0))
        if l > 10:                              # the girder under it
            m = max(3, int(l / 3.2)); T = [p + o + d * k / m - [0, .45, 0] for k in range(m + 1)]; B = [p + o + d * (k + .5) / m - [0, 1.5, 0] for k in range(m)]; s.tube(B, .10, 'iron', n=4) if len(B) > 1 else None; [s.tube([T[k], B[k], T[k + 1]], .07, 'rust', n=3) for k in range(m)]; s.tube([T[0], T[-1]], .10, 'iron', n=4)
    if l > 10:
        for k in range(1, int(l / 4.5)):
            c = p + d * k * 4.5 / l; [(s.tube([c + n * e * (w / 2 - .08) + [0, 1.05, 0], c + n * e * (w / 2 - .08) + [0, 1.75, 0]], .035, 'iron', n=4), s.blob(c + n * e * (w / 2 - .08) + [0, 1.86, 0], (.13, .15, .13), 'bulb', n=7, k=4)) for e in ((-1, 1) if k % 2 else (1,))]


@prop(F, 32, n=2, ground=None)
def Chain(s, i):
    """A chain to hang a town from, 10 m of it down from y 0, its links as long as you are. 0 heavy, 1 light."""
    mats(s, 99); r, m = ((.62, 'iron'), (.34, 'brass'))[i]; l = r * 1.75; n = int(10 / l)
    for k in range(n):
        y = -(k + .5) * 10 / n; s.ringtube((0, y, 0), r, r * .26, m, n=8, k=4, rot=(0, 90 * (k % 2), 0), sx=.62)
