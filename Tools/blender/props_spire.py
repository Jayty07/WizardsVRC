"""The bosses' towers (family Spire), part 1: the round room at the top, one for each world, and the roof over it.

Room0-2   Starfall's vaulted stone, Dustwind's mud brick and logs, Bigdig's riveted drum: floor, wall, window bays and roof in one, in the room's own frame.
Roof0-2   what you come out on when you've won: floor, parapet, what's kept up there, and the top of the tower's outside under it.
The room is 16.5 m from the middle to the wall and 13.6 high; the duel ring takes the inner 9.3 and monsters walk to 12.4. Bearings are clockwise from +z: the boss has its back to 0, you come in at 180, piers stand at 22.5 + 45 k and the bays between them face the middle.
Part 2 (props_spire2.py) has what each boss has made of its room. Metres, y up. Slots: @Wall, @Floor; Glow (lamps, fire), Night (what's outside the windows), Charm (what's magic)."""
import math

import numpy as np

from props import prop
from props_quest import barrel, book, chain, chest, crate, flat, gear, mats as questmats, ring, turned, wheel
from psxkit.paint import C
from psxkit.sculpt import bend, lerp

F = 'Spire'
TAU = math.tau
R, H, PIERS, BAYS = 16.5, 13.6, [22.5 + 45 * k for k in range(8)], [45 * k for k in range(8)]


def mats(s):
    questmats(s); s.paint('twall', 'tile', C(1, 1, 1), slot='@Wall'); s.paint('tfloor', 'tile', C(1, 1, 1), slot='@Floor')
    s.paint('rib', 'stone', C(.60, .55, .62), crack=3); s.paint('adobe', 'stone', C(.80, .56, .40), crack=6); s.paint('mud', 'stone', C(.66, .42, .30), crack=5); s.paint('plate', 'metal', (.36, .35, .40)); s.paint('girder', 'metal', (.50, .32, .24)); s.paint('teal', 'plain', C(.20, .56, .54), brush=.3); s.paint('bone', 'plain', C(.88, .82, .68), brush=.4); s.paint('coal', 'stone', C(.16, .15, .19), crack=5); s.paint('slate', 'stone', C(.33, .35, .50), crack=3)
    s.paint('night', 'glow', C(1, 1, 1), slot='Night', cool=C(.66, .66, .78)); s.paint('void', 'plain', C(.025, .022, .04), brush=.04); s.paint('charm', 'glow', C(1, 1, 1), slot='Charm', cool=C(.60, .72, .86)); s.step = 1.6


def polar(r, b, y=0.0): a = math.radians(b); return (r * math.sin(a), y, r * math.cos(a))


def bay(s, b, r=R):
    """Stands you at the wall (or r metres out) at bearing b, facing the middle: x to your left as you look in, z towards the middle."""
    return s.at(polar(r, b), (0, b + 180, 0))


def fixed(s, V, faces, m, **k):
    """Faces that already look the right way (counter-clockwise as seen)."""
    i = len(s.f); s.mesh(np.array(V, float), faces, m, orient=False, **k); s.floose[i:] = [False] * (len(s.f) - i)


def skin(s, rows, m, inside=True, shut=True):
    """A skin over rows of points (each going round clockwise from the north, rows from low to high), seen from inside."""
    n = len(rows[0]); V = [p for r in rows for p in r]; N = n if shut else n - 1
    fixed(s, V, [((a := j * n + k), (b := (j + 1) * n + k), (c := (j + 1) * n + (k + 1) % n), (d := j * n + (k + 1) % n)) if inside else (j * n + k, j * n + (k + 1) % n, (j + 1) * n + (k + 1) % n, (j + 1) * n + k) for j in range(len(rows) - 1) for k in range(N)], m)


def floor(s, bands, n=32, a0=0.0):
    """The floor in rings: (inner radius, outer radius, paint)."""
    for q0, q1, m in bands:
        A = [a0 + 360 * k / n for k in range(n)]
        if q0 <= 0:
            fixed(s, [(0, 0, 0)] + [polar(q1, a) for a in A], [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)], m)
        else:
            fixed(s, [polar(q0, a) for a in A] + [polar(q1, a) for a in A], [(k, n + k, n + (k + 1) % n, (k + 1) % n) for k in range(n)], m)


def trim(s, top=9.0, eyes=(.4, 1.7, 3.2)):
    """Leaves out every face nobody in the room can be in front of: undersides, backs against the wall."""
    E = np.array([(0, y, 0) for y in eyes] + [polar(r, a, y) for r in (6, 12.2) for a in range(0, 360, 30) for y in eyes] + [polar(14.6, a, y) for a in range(0, 360, 15) for y in eyes[1:]]); v = np.array(s.v); keep = []
    for i, q in enumerate(s.f):
        p = v[list(q)]; n = np.zeros(3); c = p.mean(0)
        for k in range(1, len(p) - 1):
            n += np.cross(p[k] - p[0], p[k + 1] - p[0])
        l = np.linalg.norm(n)
        if l > 1e-10 and (((E - c) @ (n / l)) > .02).any():
            keep.append(i)
    for k in ('f', 'fst', 'fmat', 'fdetail', 'fpart', 'fcrease', 'floose'):
        a = getattr(s, k); setattr(s, k, [a[i] for i in keep])


def star(q, w, n=8, a0=0.0): return [((q if k % 2 == 0 else w) * math.sin(math.pi * k / n + a0), (q if k % 2 == 0 else w) * math.cos(math.pi * k / n + a0)) for k in range(2 * n)]


def candle(s, x, y, z, h=.22, w=.05, m='cream', lit=True): s.rings([ring(q, yy, 6, x, z) for q, yy in ((w, y), (w * .86, y + h))], m, crease=40); lit and s.blob((x, y + h + .07, z), (.032, .075, .032), 'glow', n=5, k=3)


def torch(s, y=3.3, z=.0):
    """A torch in an iron basket on a wall, burning."""
    s.box((0, y - .2, z + .06), (.26, .7, .12), 'iron'); s.tube(bend([(0, y - .4, z + .1), (0, y - .35, z + .5), (0, y + .05, z + .62)], 4), .05, 'iron', n=5); s.rings([[(x, yy, z + .62 + zz) for x, yy, zz in ring(q, y + h, 6)] for q, h in ((.10, .0), (.24, .22), (.26, .42))], 'iron', cap1=False, crease=30); flat(s, [(x, z + .62 + zz) for x, _, zz in ring(.23, 0, 6)], y + .40, 'coal')
    [s.spike((x, y + .36, z + .62 + zz), (x * 1.6 + .04 * k, y + .36 + h, z + .62 + zz * 1.5), w, 'glow', n=5) for k, (x, zz, h, w) in enumerate(((0, 0, .72, .15), (.11, .06, .46, .10), (-.10, .05, .40, .10), (.02, -.11, .44, .09)))]


def disc(s, q, y, m, n=20, x=0., z=0.): flat(s, [(x + q * math.cos(TAU * k / n), z + q * math.sin(TAU * k / n)) for k in range(n)], y, m)


def wedge(s, q0, q1, b, w, y, m): flat(s, [polar(q0, b - w)[::2], polar(q1, b)[::2], polar(q0, b + w)[::2]], y, m)


def starfloor(s):
    """Let into the flags inside the ring: the star the castle was laid out by, eight long points over eight short."""
    flat(s, star(8.9, 4.7, 8, TAU / 16), .010, 'rib'); flat(s, star(8.7, 3.7, 8), .020, 'slate'); flat(s, star(5.0, 2.3, 8, TAU / 16), .030, 'rib'); flat(s, star(4.4, 1.7, 8), .040, 'blue'); disc(s, 1.55, .050, 'rib'); disc(s, 1.35, .058, 'slate'); flat(s, star(1.25, .52, 8), .068, 'gold'); disc(s, .32, .078, 'cream', 10)
    for k in range(8): wedge(s, 5.9, 8.1, 45 * k, 1.1, .030, 'brass'); disc(s, .30, .022, 'brass', 8, *polar(6.6, 22.5 + 45 * k)[::2])


def sunfloor(s):
    """A sun with a face, sixteen rays, and mountains all round the edge."""
    for k in range(32): wedge(s, 8.25, 9.05, 11.25 * k, 5.4, .012, ('ink', 'bone')[k % 2])
    for k in range(8): wedge(s, 3.0, 7.7, 45 * k, 8.5, .014, 'mud'); wedge(s, 3.0, 7.2, 45 * k, 6.0, .024, 'red'); wedge(s, 3.0, 6.2, 22.5 + 45 * k, 7.0, .014, 'teal'); wedge(s, 3.0, 4.6, 22.5 + 45 * k, 4.0, .024, 'bone')
    disc(s, 3.1, .032, 'mud', 24); disc(s, 2.8, .042, 'orange', 24)
    for q in (-1, 1): flat(s, [(q * 1.0 + .42 * math.cos(a), .75 + .26 * math.sin(a) * (1 if math.sin(a) > 0 else .3)) for a in np.arange(10) * TAU / 10], .052, 'ink'); disc(s, .42, .052, 'red', 8, q * 1.75, -.35); flat(s, [(q * .45, 1.55), (q * 1.55, 1.45), (q * 1.6, 1.25), (q * .5, 1.35)], .052, 'mud')
    flat(s, [(-.20, .3), (.20, .3), (.34, -.45), (-.34, -.45)], .052, 'mud'); flat(s, [(1.35 * math.cos(a), -.75 - .85 * math.sin(a)) for a in np.linspace(0, math.pi, 9)] + [(1.1 * math.cos(a), -.75 - .42 * math.sin(a)) for a in np.linspace(math.pi, 0, 9)], .052, 'ink')


def gearfloor(s):
    """A great wheel riveted down flat, spokes, a little wheel for a hub, and yellow-and-black where you had better not stand."""
    gear(s, (0, .012, 0), 7.7, 28, .03, 'brass', rot=(90, 0, 0), hole=.70); [s.box(polar(3.55, b, .012), (.42, .03, 3.9), 'girder', rot=(0, b, 0)) for b in PIERS]; gear(s, (0, .02, 0), 2.1, 14, .04, 'cu', rot=(90, 0, 0), hole=.34); disc(s, .55, .05, 'steel', 10); s.ringtube((0, .0, 0), 5.36, .05, 'steel', n=28, k=4, rot=(90, 0, 0))
    for k in range(36): b = 10 * k; flat(s, [polar(8.5, b)[::2], polar(9.2, b + 3.4)[::2], polar(9.2, b + 8.0)[::2], polar(8.5, b + 4.6)[::2]], .012, 'orange' if k % 2 else 'ink')
    [s.blob(polar(5.7, b, .02), (.13, .05, .13), 'steel', n=6, k=3) for b in np.arange(28) * 360 / 28]


# ------------------------------------------------------------------ Starfall: vaulted stone
@prop(F, 256, ground=None, colours=72)
def Room0(s):
    """Eight clustered piers whose ribs run up to a ring of stone in the middle, vaults like the inside of an umbrella between them, and in every bay a tall window on the night; an iron wheel of candles hangs over the duel ring, a stair goes on up behind the boss, and the way you came is a door as thick as a wall."""
    mats(s); n = 64; A = [360 * k / n for k in range(n)]; t = lambda b: abs(((b + 22.5) % 45) - 22.5) / 22.5
    def top(b): return 8.3 + 2.7 * (1 - t(b) ** 1.7)
    def vault(q, b): x = q / R; return 12.9 - 4.6 * x ** 2.3 + 2.7 * (1 - t(b) ** 1.7) * x ** 3.4
    floor(s, ((0, 9.7, 'tfloor'), (9.7, 10.5, 'rib'), (10.5, R, 'tfloor'))); starfloor(s); [flat(s, [polar(9.78, b - 4)[::2], polar(10.42, b)[::2], polar(9.78, b + 4)[::2]], .012, 'brass' if k % 2 == 0 else 'iron') for k, b in enumerate(np.arange(16) * 22.5)]
    skin(s, [[polar(q, a, y) for a in A] for q, y in ((R - .34, 0), (R - .34, .95), (R - .20, 1.12), (R, 1.12))], 'rib'); skin(s, [[polar(R, a, 1.12 + (top(a) - 1.12) * f) for a in A] for f in (0, .30, .62, 1)], 'twall')
    Q = (R, 14.2, 11.4, 8.4, 5.2, 1.7); skin(s, [[polar(q, a, vault(q, a)) for a in A] for q in Q], 'twall'); skin(s, [[polar(1.7, a, 12.86) for a in A], [polar(1.5, a, 12.5) for a in A], [polar(.9, a, 12.9) for a in A], [polar(.01, a, 13.1) for a in A]], 'rib')
    for k, b in enumerate(PIERS):
        with bay(s, b, 15.75):
            for x, z, w in ((0, .18, .46), (-.48, -.22, .30), (.48, -.22, .30)):
                turned(s, ((w * 1.45, 0), (w * 1.45, .55), (w * 1.05, .75), (w, 1.0), (w * .96, 6.9), (w * 1.1, 7.05), (w * 1.6, 7.75), (w * 1.6, 8.05)), 'rib', x, z, n=7, cap0=False)
            s.rings([[(q * x, y, z) for x, z in ((-1, -.5), (-1, .3), (-.5, .75), (.5, .75), (1, .3), (1, -.5))] for q, y in ((1.05, 8.05), (1.16, 8.2), (1.16, 8.5))], 'rib', cap0=False, crease=20)
        s.tube([polar(q, b, vault(q, b) - (.10 if q < 15 else -.1)) for q in (15.6, 14.2, 11.4, 8.4, 5.2, 1.6)], [.40, .36, .33, .30, .28, .28], 'rib', n=6, up=polar(-1, b))
        with bay(s, b, 14.92):
            torch(s, 3.3)
    for k, b in enumerate(BAYS):
        with bay(s, b):
            def lancet(x, y0, y1, w, tip): return [(x - w, y0), (x + w, y0), (x + w, y1)] + [(x + w * math.cos(a), y1 + tip * math.sin(a) ** .9) for a in (.5, 1.0)] + [(x, y1 + tip)] + [(x - w * math.cos(a), y1 + tip * math.sin(a) ** .9) for a in (1.0, .5)] + [(x - w, y1)]
            lo = 5.6 if b in (0, 180) else 3.0
            for x in (-.78, .78):
                P = lancet(x, lo, 7.0, .62, .95); s.rings([[(px, py, .05 + z) for px, py in P] for z in (0, .02)], 'night', cap0=False, crease=20); s.box((x, (lo + 7.6) / 2, .12), (.06, 7.6 - lo, .07), 'iron'); [s.box((x, y, .12), (1.24, .05, .06), 'iron') for y in np.arange(lo + .7, 7.1, .95)]; [s.tube([(px, py, .12) for px, py in P + P[:1]][i:i + 2], .10, 'rib', n=4) for i in range(len(P))]
            s.rings([[(q * math.cos(TAU * i / 12), 8.75 + q * math.sin(TAU * i / 12), .05 + z) for i in range(12)] for q, z in ((.62, 0), (.62, .02))], 'night', cap0=False); s.ringtube((0, 8.75, .12), .66, .10, 'rib', n=12, k=4); [s.box((0, 8.75, .13), (1.3, .06, .06), 'iron', rot=(0, 0, 60 * i)) for i in range(3)]; s.box((0, lo - .12, .22), (3.0, .22, .46), 'rib')
            if b == 180:                    # the door you came in by
                P = [(-1.5, 0), (-1.5, 2.7)] + [(-1.5 * math.cos(a), 2.7 + 1.5 * math.sin(a)) for a in np.linspace(0, math.pi, 9)[1:-1]] + [(1.5, 2.7), (1.5, 0)]
                s.rings([[(x, y, z) for x, y in P] for z in (.48, .60)], 'wood', cap0=False, crease=20); [s.box((0, y, .64), (2.7 if y < 3 else 2.2, .26, .07), 'iron') for y in (.6, 1.9, 3.3)]; [s.box((x, 1.95, .625), (.04, 3.8 - abs(x), .03), 'dark') for x in (-1.05, -.55, 0, .55, 1.05)]; s.ringtube((.7, 1.5, .70), .17, .035, 'brass', n=8, k=4); [s.tube([(x * 1.17, y * 1.04, .50) for x, y in P][i:i + 2], .24, 'rib', n=5) for i in range(len(P) - 1)]
            if b == 0:                    # the stair that goes on up to the roof, in the dark behind the boss
                P = [(-1.7, 0), (-1.7, 2.6), (-1.2, 3.7), (0, 4.4), (1.2, 3.7), (1.7, 2.6), (1.7, 0)]; fixed(s, [(x, y, .50) for x, y in P], [tuple(range(7))[::-1]], 'void'); [s.box((0, .13 + .26 * i, .86 - .11 * i), (3.3 - .1 * i, .26, .40), 'stone') for i in range(4)]; [s.tube([(x * 1.12, y * 1.04, .54) for x, y in P][i:i + 2], .28, 'rib', n=5) for i in range(6)]; s.rings([[(q * x, 4.75 + q * y, z) for x, y in star(1, .42, 5)] for q, z in ((.42, .5), (.42, .72), (.2, .84))], 'brass', crease=20)
    for q, y, m in ((2.35, 8.3, 'iron'), (1.25, 9.0, 'iron')):                    # the wheel of candles
        s.ringtube((0, y, 0), q, .10, m, n=16, k=5, rot=(90, 0, 0)); [s.tube([(0, y + 1.5, 0), polar(q, a, y)], .035, 'iron', n=4) for a in range(0, 360, 90)]; [(s.rings([ring(w, y + h, 6, *polar(q, a)[::2]) for w, h in ((.06, .08), (.15, .16), (.15, .20))], 'brass', crease=30), candle(s, polar(q, a)[0], y + .2, polar(q, a)[2], .24, .055)) for a in np.arange(12 if q > 2 else 6) * (30 if q > 2 else 60)]
    s.tube([(0, 12.6, 0), (0, 9.4, 0)], .06, 'iron', n=5); s.blob((0, 9.5, 0), .26, 'brass', n=8, k=5); s.spike((0, 8.6, 0), (0, 7.7, 0), .16, 'brass', n=6); s.tube([(0, 9.5, 0), (0, 8.5, 0)], .09, 'brass', n=6); trim(s)


# ------------------------------------------------------------------ Dustwind: mud brick and logs
@prop(F, 256, ground=None, colours=72)
def Room1(s):
    """A round room of mud brick, smoothed by hand and never quite straight: eight fat buttresses, logs laid each on the shoulder of the last until they leave a hole in the middle for the sky, a ladder up through the thatch, deep little windows, niches with jars in them, chillies and gourds hung to dry."""
    mats(s); n = 56; A = [360 * k / n for k in range(n)]; g = np.random.default_rng(11); W = lambda a, y: R + .16 * math.sin(math.radians(a) * 5 + y) + .10 * math.sin(math.radians(a) * 11 - y * 1.3) - .055 * y
    floor(s, ((0, 9.7, 'tfloor'), (9.7, 10.6, 'mud'), (10.6, R + .4, 'tfloor'))); sunfloor(s)
    for k in range(24): b = 15 * k; flat(s, [polar(9.8, b - 5.5)[::2], polar(10.5, b)[::2], polar(9.8, b + 5.5)[::2]], .012, ('bone', 'teal', 'ink')[k % 3])
    skin(s, [[polar(W(a, y) - q, a, y) for a in A] for y, q in ((0, .42), (.9, .40), (1.05, .02))], 'adobe'); skin(s, [[polar(W(a, y), a, y) for a in A] for y in (1.05, 3.0, 5.2, 7.4, 9.7)], 'twall')
    for k, b in enumerate(PIERS):                    # buttresses, worn round, and the bracket each holds out
        with bay(s, b, 16.3):
            e = .12 * math.sin(k * 2.4); s.rings([[(x * w + e * y * .12, y, z * d) for x, z in ((-1, -.2), (-.92, .55), (-.5, .95), (.5, .95), (.92, .55), (1, -.2))] for y, w, d in ((0, 1.35, 1.5), (1.4, 1.22, 1.28), (4.5, 1.02, 1.0), (7.3, .86, .85), (8.6, .80, .9))], 'adobe', cap0=False, crease=60); s.box((e, 8.85, .55), (.62, .5, 2.6), 'wood', taper=(1, 1.1)); s.box((e, 9.2, .8), (.5, .3, 3.4), 'wood')
    ends = []
    for k in range(16):                    # the roof: each log rests on the one before it
        b = 22.5 * k + 11.25; a0, a1 = polar(16.2, b, 9.55), polar(3.5, b + 62, 12.1); s.tube([a0, np.array(a0) * .5 + np.array(a1) * .5 + np.array((0, .12, 0)), a1], [.30, .27, .24], 'wood', n=7); ends.append(a1)
    q = [(R + .1, 9.6), (13.0, 10.6), (9.4, 11.5), (6.2, 12.35), (3.4, 12.75)]; skin(s, [[polar(r, a, y + .10 * math.sin(k * 2.1)) for k, a in enumerate(A)] for r, y in q], 'plank'); skin(s, [[polar(3.4, a, 12.75) for a in A], [polar(3.3, a, 13.5) for a in A]], 'mud'); fixed(s, [polar(3.4, a, 13.45) for a in A[::4]], [tuple(range(14))[::-1]], 'night'); s.ringtube((0, 12.7, 0), 3.45, .16, 'wood', n=18, k=5, rot=(90, 0, 0))
    for k, b in enumerate(BAYS):
        with bay(s, b, 16.05):
            if b not in (0, 180):                    # deep little windows with a bar across, one over two
                for x, y, w, h in ((0, 6.4, .52, .66), (-1.9, 4.6, .34, .44), (1.9, 4.6, .34, .44)):
                    s.rings([[(x + q * w * cx, y + q * h * cy, z) for cx, cy in ((-1, -1), (1, -1), (1.02, .8), (0, 1.1), (-1.02, .8))] for q, z in ((1.0, .10), (1.0, .12))], 'night', cap0=False); s.box((x, y, .16), (.07, h * 2, .07), 'wood'); s.box((x, y + h + .16, .20), (w * 2 + .7, .22, .42), 'wood'); s.box((x, y - h - .12, .22), (w * 2 + .4, .16, .46), 'adobe'); [s.box((x + q * (w + .12), y, .16), (.24, h * 2.1, .32), 'adobe') for q in (-1, 1)]
                for j, x in enumerate((-2.9, 2.9)):                    # niches, a jar in each
                    s.rings([[(x + .52 * cx, 2.2 + .55 * cy, z) for cx, cy in ((-1, -1), (1, -1), (1, .4), (.55, 1), (-.55, 1), (-1, .4))] for z in (.12, .14)], 'dark', cap0=False); s.box((x, 1.56, .26), (1.3, .14, .5), 'wood'); m = ('mud', 'teal', 'cream', 'red')[(k + j) % 4]; turned(s, ((.10, 1.63), (.24, 1.80), (.28, 2.0), (.13, 2.24), (.17, 2.34)), m, x, .28, n=8)
            if k % 2 == 1:                    # what's hung up to dry
                for j, x in enumerate((-1.3, 1.25)):
                    s.tube([(x, 3.9, .28), (x, 1.9, .34)], .02, 'sack', n=3); [s.spike((x + .10 * math.sin(i * 2.4), 3.7 - .15 * i, .34 + .07 * math.cos(i * 2.4)), (x + .26 * math.sin(i * 2.4), 3.46 - .15 * i, .40 + .13 * math.cos(i * 2.4)), .055, 'red' if j == 0 else 'orange', n=4, steps=1) for i in range(12)]
            if b == 180:                    # the way in: a doorway like a keyhole, a blanket drawn back
                P = [(-1.1, 0), (-1.1, 1.8), (-1.7, 1.8), (-1.7, 3.9), (1.7, 3.9), (1.7, 1.8), (1.1, 1.8), (1.1, 0)]; fixed(s, [(x, y, .34) for x, y in P], [(7, 6, 1, 0)[::1], (6, 5, 2, 1), (5, 4, 3, 2)], 'void'); s.box((0, 4.1, .5), (4.4, .4, .8), 'wood'); [s.box((q * 1.85, 2.85, .42), (.3, 2.1, .5), 'adobe') for q in (-1, 1)]; [s.box((q * 1.36, .9, .42), (.5, 1.8, .5), 'adobe') for q in (-1, 1)]; s.rings([[(x, y, z) for x, z in ((-1.5, .5), (-1.5 + w, .62), (-1.5 + w, .74), (-1.5, .66))] for y, w in ((3.85, 1.7), (2.6, .75), (1.9, .5), (.5, .8))], 'red', crease=50); s.box((-1.12, 1.95, .7), (.85, .1, .2), 'cream')
            if b == 0:
                P = [(-1.2, 0), (-1.2, 3.4), (1.2, 3.4), (1.2, 0)]; fixed(s, [(x, y, .44) for x, y in P], [(3, 2, 1, 0)], 'void'); s.box((0, 3.6, .6), (3.4, .4, .7), 'wood'); [s.box((q * 1.4, 1.7, .52), (.4, 3.4, .6), 'adobe') for q in (-1, 1)]
    a, b = np.array(polar(15.2, 337.5 - 12, .0)), np.array(polar(8.6, 337.5 - 34, 12.4)); d = np.cross(b - a, (0, 1, 0)); d = d / np.linalg.norm(d) * .36                    # the ladder to the roof
    [s.tube([a + q * d, b + q * d * .8], .085, 'wood', n=5) for q in (-1, 1)]; [s.tube([a + (b - a) * f - d * 1.12, a + (b - a) * f + d * 1.12], .05, 'plank', n=5) for f in np.arange(.04, .97, .062)]
    for k, b in enumerate(PIERS):                    # a clay lamp on every buttress
        with bay(s, b, 14.86):
            s.tube(bend([(0, 3.1, .0), (0, 3.0, .34), (0, 3.3, .46)], 3), .05, 'wood', n=5); s.rings([[(x, y, .46 + z) for x, _, z in ring(q, 0, 8)] for q, y in ((.10, 3.28), (.30, 3.42), (.34, 3.62), (.26, 3.66))], 'mud', crease=30); [s.spike((x, 3.6, .46 + z), (x * 1.4, 3.6 + h, .46 + z * 1.4), .10, 'glow', n=5) for x, z, h in ((0, 0, .5), (.12, .04, .3), (-.1, .06, .28))]
    for k in range(3):                    # gourd lanterns, on ropes from the edge of the hole
        p = np.array(polar(4.4, 60 + 120 * k, 9.2 - .5 * k)); s.tube([p + (0, 3.4 + .5 * k, 0), p], .02, 'sack', n=3); s.blob(p - (0, .3, 0), (.34, .42, .34), 'orange', n=8, k=5); [s.blob(p + (.30 * math.sin(a), -.32, .30 * math.cos(a)), (.10, .12, .10), 'glow', n=5, k=3) for a in np.arange(5) * TAU / 5]
    trim(s)


# ------------------------------------------------------------------ Bigdig: a riveted drum
@prop(F, 256, ground=None, colours=72)
def Room2(s):
    """The inside of a boiler somebody moved into: lapped plates and rivets, eight girders bent over to meet under a great gearwheel, portholes, pipes round the wall at two heights, a crane rail with its hook, a glowing trench under a grating round the ring, the lift you came up in."""
    mats(s); n = 48; A = [360 * k / n for k in range(n)]; dome = lambda q: 8.6 + 4.4 * math.sqrt(max(0, 1 - (q / R) ** 2))
    floor(s, ((0, 9.7, 'tfloor'), (9.7, 10.5, 'charm'), (10.5, R, 'tfloor'))); gearfloor(s); [s.box(polar(10.1, b, .02), (.09, .05, .92), 'steel', rot=(0, b, 0)) for b in np.arange(96) * 3.75]; [skin(s, [[polar(q, a, y) for a in A] for q, y in ((r0, .0), (r0, .05), (r1, .05), (r1, 0))][:: 1 if r1 < r0 else -1], 'girder', inside=False) for r0, r1 in ((9.72, 9.56), (10.64, 10.48))]
    skin(s, [[polar(R, a, y) for a in A] for y in (0, 2.9, 5.8, 8.6)], 'twall'); Q = (R, 15.2, 12.6, 9.2, 5.4, 1.4, .01); skin(s, [[polar(q, a, dome(q)) for a in A] for q in Q], 'twall')
    for y in (.12, 2.9, 5.8, 8.6):
        skin(s, [[polar(R - q, a, y + h) for a in A] for q, h in ((0, -.16), (.13, -.13), (.13, .13), (0, .16))], 'girder')
    for k, b in enumerate(PIERS):                    # girders: a flange, a web, rivets, a lamp in a cage
        P = [polar(16.1, b, 0), polar(16.1, b, 4.0), polar(16.0, b, 8.0), polar(14.9, b, 9.9), polar(12.4, b, 11.2), polar(9.0, b, 12.1), polar(5.4, b, 12.5), polar(2.6, b, 12.7)]; s.tube(P, .30, 'girder', n=4, up=np.cross((0, 1, 0), polar(1, b)), power=1.0, phase=math.pi / 4, flat=(1.2, 1.0)); s.box(polar(15.7, b, .5), (1.3, 1.0, 1.0), 'girder', rot=(0, b, 0), taper=(.8, .8))
        with bay(s, b, 15.82):
            [s.blob((q * .20, y, .06), .055, 'steel', n=5, k=3) for y in np.arange(1.5, 7.6, .8) for q in (-1, 1)]; s.box((0, 3.6, .14), (.42, .62, .16), 'plate'); s.tube([(0, 3.62, .2), (0, 3.62, .42)], .07, 'plate', n=6); s.blob((0, 3.55, .56), (.17, .24, .17), 'glow', n=8, k=5); [s.tube(bend([(0, 3.88, .56), (.24 * math.sin(a), 3.6, .56 + .24 * math.cos(a)), (0, 3.24, .56)], 4), .018, 'iron', n=3) for a in np.arange(4) * TAU / 4]
    with s.at((0, 12.0, 0)):                    # the wheel under the roof, and the little one that drives it
        gear(s, (0, 0, 0), 3.3, 18, .5, 'brass', rot=(90, 0, 0), hole=.62); [s.box((1.5 * math.sin(a), 0, 1.5 * math.cos(a)), (.3, .34, 2.4), 'cu', rot=(0, math.degrees(a), 0)) for a in np.arange(5) * TAU / 5]; turned(s, ((.55, -.6), (.7, -.4), (.7, .5)), 'girder', n=10); gear(s, (4.1, .1, 1.7), 1.25, 9, .4, 'cu', rot=(90, 20, 0), hole=.3); s.tube([(4.1, .8, 1.7), (4.1, -.9, 1.7)], .16, 'steel', n=6)
    for k, b in enumerate(BAYS):
        with bay(s, b):
            if b == 180:                    # the lift
                s.box((0, 2.2, .30), (3.8, 4.4, .5), 'plate'); fixed(s, [(-1.4, .1, .57), (1.4, .1, .57), (1.4, 3.6, .57), (-1.4, 3.6, .57)], [(0, 1, 2, 3)], 'void'); [s.tube([(x + .35, .1, .64), (x - .35, 3.6, .64)], .035, 'brass', n=4) for x in np.arange(-1.05, 1.1, .35)]; [s.tube([(x - .35, .1, .64), (x + .35, 3.6, .64)], .035, 'brass', n=4) for x in np.arange(-1.05, 1.1, .35)]; [s.box((q * 1.6, 1.9, .66), (.34, 3.9, .3), 'girder') for q in (-1, 1)]; s.box((0, 3.95, .68), (3.9, .5, .34), 'girder'); s.rings([[(.62 * math.cos(a) * q, 4.3 + .62 * math.sin(a) * q, z) for a in np.linspace(0, math.pi, 8)] for q, z in ((1, .6), (1, .8))], 'cream', cap0=False, crease=20); s.box((.12, 4.52, .83), (.07, .5, .03), 'red', rot=(0, 0, -28)); [s.box((q * 1.6, 1.5, .84), (.12, .2, .05), 'glow') for q in (1,)]
            elif b == 0:                    # a round hatch, ajar, on the ladderway to the roof
                s.rings([[(1.75 * math.cos(TAU * i / 14), 2.0 + 1.75 * math.sin(TAU * i / 14), z) for i in range(14)] for z in (.24, .27)], 'void', cap0=False); s.ringtube((0, 2.0, .3), 1.9, .24, 'girder', n=16, k=5); [s.box((0, .5 + .5 * i, .36), (1.3, .08, .08), 'steel') for i in range(7)]
                with s.at((1.95, 2.0, .44), (0, -68, 0)): s.rings([[(-1.8 + 1.7 * math.cos(TAU * i / 14), 1.7 * math.sin(TAU * i / 14), z) for i in range(14)] for z in (0, .22)], 'plate', crease=24); s.ringtube((-1.8, 0, .34), .62, .07, 'red', n=12, k=4); [s.box((-1.8, 0, .32), (1.2, .08, .08), 'red', rot=(0, 0, 60 * i)) for i in range(3)]
    for b in BAYS:
        for d, y, q in () if b in (0, 180) else ((0, 7.15, .82), (-9, 6.95, .46), (9, 6.95, .46)):
            with bay(s, b + d):
                s.rings([[(q * math.cos(TAU * i / 10), y + q * math.sin(TAU * i / 10), z) for i in range(10)] for z in (.10, .12)], 'night', cap0=False); s.ringtube((0, y, .14), q * 1.08, .12, 'brass', n=12, k=4); [s.blob((q * 1.08 * math.cos(a), y + q * 1.08 * math.sin(a), .26), .05, 'steel', n=4, k=3) for a in np.arange(6) * TAU / 6]; [s.box((0, y, .16), (q * 2, .07, .07), 'iron', rot=(0, 0, r)) for r in (0, 90)]
    for q, y, w, m in ((16.18, 4.55, .20, 'cu'), (16.24, 5.05, .13, 'verd'), (16.15, 1.35, .24, 'rust')):                    # pipes round the wall, open at the lift and the hatch
        for a0, a1 in ((13, 167), (193, 347)):
            s.tube([polar(q, a, y) for a in np.linspace(a0, a1, 15)], w, m, n=6); [s.tube([polar(q, a - .5, y), polar(q, a + .5, y)], w * 1.35, 'steel', n=6) for a in np.linspace(a0 + 12, a1 - 12, 5)]
    s.tube([polar(13.9, a, 8.2) for a in np.linspace(196, 524, 30)], .15, 'steel', n=4, power=1.0); [s.box(polar(14.6, b, 8.35), (.16, .3, 1.6), 'girder', rot=(0, b, 0)) for b in PIERS]                    # the crane rail, its trolley and hook
    with bay(s, 62, 13.9): s.box((0, 8.05, 0), (1.0, .4, .7), 'orange'); chain(s, [(0, 7.9, 0), (0, 5.9, 0)], .06, 'iron'); s.tube(bend([(0, 5.8, 0), (.02, 5.4, 0), (.28, 5.15, 0), (.0, 4.95, 0), (-.24, 5.15, 0)], 5), [.10, .10, .10, .10, .09, .05], 'steel', n=6)
    trim(s)


# ================================================================== the roofs
def battered(s, prof, m, n=32, a0=0.0): skin(s, [[polar(q, a0 + 360 * k / n, y) for k in range(n)] for q, y in prof], m, inside=False)


def roofed(s, m='rib', body='twall', r=17.3):
    """The floor you stand on, and the tower's outside from its edge down."""
    floor(s, ((0, 3.0, 'tfloor'), (3.0, 7.0, 'tfloor'), (7.0, 12.0, 'tfloor'), (12.0, r - 1.2, 'tfloor')))


def lens(s, a, b, r0, r1, m='brass', cap='void'): a, b = np.array(a, float), np.array(b, float); s.tube([a, a * .55 + b * .45, a * .54 + b * .46, b], [r0, r0 * 1.02, r1, r1 * 1.06], m, n=9); [s.tube([a + (b - a) * f, a + (b - a) * (f + .025)], r0 * 1.18 if f < .45 else r1 * 1.18, 'gold', n=9) for f in (0, .43, .96)]


@prop(F, 256, ground=None, colours=72)
def Roof0(s):
    """On top of a wizards' tower: battlements with a stone seat along the foot of them, eight pinnacles with a crystal burning on each, a star laid in the floor; whoever keeps watch up here has left a telescope, an armillary sphere, a rug and cushions, tea, and flowers in tubs. A stair turret with a hat for a roof is where you came up."""
    mats(s); roofed(s); n = 48
    flat(s, [(x, z) for x, z in star(2.7, 1.1, 8)], .014, 'blue'); flat(s, [(x, z) for x, z in star(1.7, .7, 8, TAU / 16)], .024, 'gold'); flat(s, [(x, z) for x, z in ((.5 * math.cos(a), .5 * math.sin(a)) for a in np.arange(10) * TAU / 10)], .034, 'cream')
    battered(s, [(17.4, .95), (17.4, .1), (17.9, -.2), (17.9, -.7), (17.3, -1.1), (17.0, -1.2)][::-1], 'rib', n); battered(s, [(17.0, -1.2), (17.0, -14)][::-1], 'twall', n); skin(s, [[polar(q, 360 * k / n, y) for k in range(n)] for q, y in ((16.0, 0), (16.0, .5), (16.55, .5), (16.55, .95), (17.4, .95))], 'rib')
    for k in range(24):                    # merlons, every other one with a hole to shoot through; corbels below them
        with bay(s, 15 * k, 16.98):
            s.box((0, 1.62, 0), (2.35, 1.36, .84), 'twall'); s.box((0, 2.38, 0), (2.55, .20, 1.04), 'rib', taper=(.9, .7)); k % 2 == 0 and (s.box((0, 1.62, .43), (.16, .8, .03), 'void'), s.box((0, 1.62, .43), (.5, .16, .03), 'void')); s.box((0, -1.15, -.62), (.6, .9, .7), 'rib', taper=(1, 1.6))
    for k, b in enumerate(PIERS):
        with bay(s, b, 17.0):
            turned(s, ((.62, .9), (.62, 2.5), (.80, 2.62), (.80, 2.86), (.50, 3.0), (.44, 3.7)), 'rib', n=8); s.rings([ring(q, y, 6) for q, y in ((.18, 3.7), (.34, 4.15), (.02, 4.85))], 'charm', crease=10); [s.spike((.30 * math.cos(a), 3.66, .30 * math.sin(a)), (.46 * math.cos(a), 4.3, .46 * math.sin(a)), .07, 'brass', n=4) for a in np.arange(4) * TAU / 4]
    with bay(s, 180, 15.2):                    # the stair turret
        turned(s, ((1.65, 0), (1.65, .4), (1.5, .5), (1.5, 3.3), (1.75, 3.45), (1.75, 3.7)), 'twall', n=10); turned(s, ((2.05, 3.6), (1.5, 4.3), (.85, 5.4), (.38, 6.6), (.05, 7.9)), 'blue', n=10); s.ringtube((0, 3.72, 0), 1.92, .10, 'gold', n=10, k=4, rot=(90, 0, 0)); s.rings([[(q * x, 8.15 + q * y, z) for x, y in star(.42, .17, 5)] for q, z in ((.8, -.08), (1, 0), (.8, .08))], 'gold', crease=20); P = [(-.62, 0), (-.62, 1.7), (-.35, 2.15), (.35, 2.15), (.62, 1.7), (.62, 0)]
        s.rings([[(x, y, z) for x, y in P] for z in (1.4, 1.60)], 'wood', cap0=False, crease=20); [s.tube([(x * 1.15, y * 1.05, 1.52) for x, y in P][i:i + 2], .12, 'rib', n=5) for i in range(5)]; s.blob((.4, 1.05, 1.64), .06, 'brass', n=6, k=4); [s.blob((q * 1.1, 2.5, 1.32), (.14, .19, .14), 'glow', n=6, k=4) for q in (-1, 1)]; [s.box((q * 1.1, 2.76, 1.28), (.2, .06, .3), 'iron') for q in (-1, 1)]
    with s.at(polar(12.6, 52), (0, 52, 0)):                    # the telescope, on a turntable of its own
        turned(s, ((1.5, 0), (1.5, .16), (1.25, .24)), 'rib', n=12); turned(s, ((.5, .24), (.34, .6), (.26, 1.4), (.34, 1.7)), 'brass', n=8); [s.tube(bend([(0, .4, 0), (.7 * math.sin(a), .5, .7 * math.cos(a)), (1.05 * math.sin(a), .24, 1.05 * math.cos(a))], 3), .09, 'brass', n=5) for a in np.arange(3) * TAU / 3]; lens(s, (0, 1.55, -1.3), (0, 3.1, 1.7), .27, .40); s.tube([(0, 1.36, -1.66), (0, 1.55, -1.3)], .14, 'dark', n=7); s.ringtube((.46, 1.9, -.1), .30, .035, 'gold', n=9, k=4, rot=(0, 90, 0)); gear(s, (-.40, 1.95, 0), .34, 10, .08, 'gold', rot=(0, 90, 0))
    with s.at(polar(12.4, 312), (0, 312, 0)):                    # an armillary sphere, turning-rings round a little sun
        turned(s, ((.95, 0), (.95, .2), (.6, .32), (.24, .7), (.20, 1.2), (.34, 1.4)), 'rib', n=8); [s.ringtube((0, 2.5, 0), 1.08 - .07 * i, .05, ('brass', 'gold', 'cu', 'brass')[i], n=16, k=4, rot=r) for i, r in enumerate(((90, 0, 0), (0, 0, 0), (24, 40, 0), (66, 110, 0)))]; s.blob((0, 2.5, 0), .26, 'glow', n=8, k=5); [s.blob((.62 * math.cos(a), 2.5 + .2 * math.sin(3 * a), .62 * math.sin(a)), .07 + .02 * i, ('blue', 'red', 'teal')[i], n=6, k=4) for i, a in enumerate((.3, 2.5, 4.4))]; s.tube([(0, 1.35, 0), (0, 3.65, 0)], .03, 'brass', n=5)
    with s.at(polar(11.6, 118), (0, 118 + 90, 0)):                    # a rug, cushions, tea and a book
        flat(s, [(-1.7, -1.05), (1.7, -1.05), (1.7, 1.05), (-1.7, 1.05)], .014, 'plum'); flat(s, [(-1.5, -.85), (1.5, -.85), (1.5, .85), (-1.5, .85)], .026, 'red'); flat(s, [(0, -.7), (1.1, 0), (0, .7), (-1.1, 0)], .038, 'cream')
        for x, z, a, m in ((-1.0, .55, 20, 'blue'), (1.05, .42, -30, 'green'), (.2, -.72, 80, 'cream')): s.box((x, .16, z), (.62, .24, .62), m, rot=(0, a, 0), bevel=.10)
        turned(s, ((.34, .04), (.38, .10), (.40, .10)), 'brass', .15, .1, n=10); turned(s, ((.10, .12), (.17, .20), (.15, .34), (.05, .40)), 'cream', .08, .12, n=8); s.tube(bend([(.22, .22, .12), (.34, .26, .12), (.36, .36, .12)], 3), .025, 'cream', n=4); [turned(s, ((.04, .12), (.07, .20)), 'cream', x, z, n=6) for x, z in ((.32, -.04), (-.10, -.05))]; book(s, (-.55, .10, -.2), .34, .46, .08, 'blue', rot=(90, 25, 0))
    for k, b in enumerate((22.5, 157.5, 202.5, 337.5, 90, 270)):                    # tubs of flowers under the pinnacles, and ivy over the edge
        with bay(s, b, 15.3):
            turned(s, ((.46, 0), (.54, .5), (.58, .56), (.50, .52)), 'wood', n=8); s.ringtube((0, .34, 0), .53, .03, 'iron', n=8, k=3, rot=(90, 0, 0)); flat(s, [(.46 * math.cos(a), .46 * math.sin(a)) for a in np.arange(8) * TAU / 8], .53, 'dirt'); g = np.random.default_rng(k)
            for i in range(9): a, q, h = g.uniform(0, TAU), g.uniform(.05, .42), g.uniform(.22, .5); x, z = q * math.cos(a), q * math.sin(a); s.tube([(x, .5, z), (x * 1.3, .54 + h, z * 1.3)], .018, 'leaf', n=3); s.blob((x * 1.3, .58 + h, z * 1.3), (.09, .07, .09), ('red', 'orange', 'white', 'plum')[(i + k) % 4], n=5, k=3)
    v = np.random.default_rng(5)
    for b in (70, 78, 250, 262, 268, 345):
        for i in range(7): y = 1.0 - i * .55; s.mesh(np.array([polar(17.95 if y < .1 else 17.44, b + v.uniform(-1.6, 1.6) + dx, y + dy) for dx, dy in ((0, .2), (.6, 0), (0, -.24), (-.6, 0))]), [(0, 1, 2, 3)], 'leaf', orient=False)
    None


@prop(F, 256, ground=None, colours=72)
def Roof1(s):
    """On top of a mud-brick tower: a parapet with stepped corners, log ends sticking out below it, the ladder up through its hatch, a striped awning with a hammock slung under it, jars, a rack of chillies, a bell in a little arch, a signal fire ready laid, and a longhorn's skull looking out over the canyon."""
    mats(s); roofed(s); n = 40; g = np.random.default_rng(3); w = lambda k, y: 17.3 + .10 * math.sin(k * .9) - .03 * y
    battered(s, [(16.6, -14), (17.0, -8), (17.3, -1.5), (17.35, 1.0)], 'twall', n); skin(s, [[polar(q, 360 * k / n, y + .05 * math.sin(k * 1.9)) for k in range(n)] for q, y in ((16.0, -.3), (16.05, .1), (16.2, .9), (16.45, 1.12), (17.0, 1.14), (17.35, 1.0))], 'adobe')
    for k, b in enumerate(PIERS):
        with bay(s, b, 16.8):
            s.box((0, 1.4, 0), (3.6, .9, .95), 'adobe', bevel=.14); s.box((0, 2.1, 0), (2.3, .8, .9), 'adobe', bevel=.14); s.box((0, 2.75, 0), (1.0, .7, .85), 'adobe', bevel=.16); turned(s, ((.14, 3.05), (.30, 3.2), (.34, 3.42), (.28, 3.46)), 'mud', n=8); [s.spike((x, 3.4, z), (x * 1.3, 3.4 + h, z), .09, 'glow', n=5) for x, z, h in ((0, 0, .46), (.10, .04, .28), (-.10, -.04, .30))]
    for k in range(32): s.tube([polar(16.9, 11.25 * k + 5, -1.0), polar(18.3, 11.25 * k + 5, -1.08)], .17, 'wood', n=6)
    for k in range(16): b = 22.5 * k; flat(s, [polar(3.2, b - 8)[::2], polar(4.3, b)[::2], polar(3.2, b + 8)[::2]], .014, ('teal', 'red', 'cream', 'ink')[k % 4])
    s.ringtube((0, .01, 0), 2.9, .05, 'mud', n=20, k=3, rot=(90, 0, 0))
    with bay(s, 180, 14.6):                    # the hatch and the ladder
        s.box((0, .16, 0), (2.4, .32, 2.2), 'wood'); flat(s, [(-1.0, -.9), (1.0, -.9), (1.0, .9), (-1.0, .9)], .335, 'void'); [s.tube([(q * .36, .1, .35), (q * .30, 2.7, -.55)], .07, 'wood', n=5) for q in (-1, 1)]; [s.tube([(-.42, .1 + .42 * i, .35 - .145 * i), (.42, .1 + .42 * i, .35 - .145 * i)], .045, 'plank', n=5) for i in range(1, 7)]; s.box((-1.75, .12, 0), (1.9, .1, 2.0), 'plank', rot=(0, 0, 6))
    with s.at(polar(11.8, 60), (0, 60, 0)):                    # the awning and its hammock
        for x, z, h in ((-2.4, -1.5, 2.5), (2.4, -1.5, 2.6), (-2.4, 1.6, 3.1), (2.4, 1.6, 3.0)): s.tube([(x, 0, z), (x + .05, h, z)], .09, 'wood', n=6)
        for i in range(8): x0, x1 = -2.7 + .675 * i, -2.7 + .675 * (i + 1); s.sheet(lambda u, v, x0=x0, x1=x1: (x0 + (x1 - x0) * u, 2.55 + .55 * v - .32 * math.sin(math.pi * v) + .04 * math.sin(i * 2), -1.75 + 3.6 * v), 1, 5, .03, ('red', 'cream')[i % 2])
        s.sheet(lambda u, v: (-2.0 + 4.0 * u, 1.35 - 1.0 * math.sin(math.pi * u) ** .8 + .16 * abs(2 * v - 1), .1 + (.5 if .1 < u < .9 else .1) * (2 * v - 1)), 10, 3, .03, 'teal'); [s.tube([(q * 2.0, 1.35, .1), (q * 2.38, 1.75, 1.55)], .03, 'sack', n=4) for q in (-1, 1)]; s.box((.9, .75, .1), (.5, .2, .42), 'cream', rot=(0, 0, 22), bevel=.08)
    with s.at(polar(12.8, 118), (0, 118, 0)):                    # jars and a drinking gourd
        for x, z, q, m in ((0, 0, 1.0, 'mud'), (-1.0, .35, .72, 'teal'), (.9, .5, .60, 'cream'), (.2, 1.0, .45, 'red')): turned(s, tuple((a * q, y * q) for a, y in ((.26, 0), (.52, .36), (.56, .72), (.30, 1.10), (.24, 1.22), (.34, 1.34), (.26, 1.32))), m, x, z, n=9); s.ringtube((x, .72 * q, z), .57 * q, .03, 'ink', n=9, k=3, rot=(90, 0, 0))
    with s.at(polar(12.6, 300), (0, 300, 0)):                    # the bell
        [s.box((q * .95, 1.25, 0), (.55, 2.5, .7), 'adobe', bevel=.08) for q in (-1, 1)]; s.box((0, 2.75, 0), (2.7, .55, .8), 'adobe', bevel=.10); s.box((0, 3.25, 0), (1.3, .5, .72), 'adobe', bevel=.12); s.tube([(-.7, 2.3, 0), (.7, 2.3, 0)], .07, 'wood', n=5); turned(s, ((.06, 2.2), (.22, 2.1), (.28, 1.75), (.40, 1.48), (.42, 1.40), (.30, 1.44)), 'brass', n=10); s.tube([(0, 1.7, 0), (0, 1.3, 0)], .05, 'iron', n=5); s.tube([(0, 1.3, 0), (.1, .5, .1)], .02, 'sack', n=3)
    with s.at(polar(12.2, 248), (0, 0, 0)):                    # the signal fire, laid
        [s.blob((1.15 * math.cos(a), .16, 1.15 * math.sin(a)), (.30, .22, .26), 'red rock', n=6, k=4) for a in np.arange(9) * TAU / 9]; [s.tube([(.75 * math.cos(a), .1, .75 * math.sin(a)), (.08 * math.cos(a), 1.35, .08 * math.sin(a))], .11, 'wood', n=5) for a in np.arange(7) * TAU / 7]; [s.spike((.2 * math.cos(a), .4, .2 * math.sin(a)), (.12 * math.cos(a), 1.1 + .3 * math.sin(a * 3), .12 * math.sin(a)), .16, 'glow', n=5) for a in np.arange(4) * TAU / 4]
    with bay(s, 90, 16.3):                    # chillies along the parapet
        [s.tube([(x, 0, .3), (x, 2.3, .3)], .06, 'wood', n=5) for x in (-2.2, 0, 2.2)]; s.tube([(-2.4, 2.2, .3), (2.4, 2.2, .3)], .05, 'wood', n=5); [[s.spike((x + .05 * math.sin(i * 2.4), 2.1 - .16 * i, .32), (x + .18 * math.sin(i * 2.4), 1.88 - .16 * i, .34 + .10 * math.cos(i * 2.4)), .05, 'red', n=4, steps=1) for i in range(8)] for x in (-1.6, -.9, .7, 1.5)]
    with bay(s, 270, 16.4): s.blob((0, 1.75, .3), (.30, .42, .22), 'bone', n=8, k=5); s.spike((0, 1.5, .4), (0, 1.0, .55), .2, 'bone', n=6); [s.tube(bend([(q * .22, 1.95, .25), (q * .9, 2.0, .25), (q * 1.5, 2.6, .3)], 5), [.11, .10, .08, .06, .04, .015], 'bone', n=5) for q in (-1, 1)]; [s.blob((q * .15, 1.8, .47), .075, 'void', n=5, k=3) for q in (-1, 1)]


@prop(F, 256, ground=None, colours=72)
def Roof2(s):
    """On top of an iron tower: deck plates, a railing of pipe with a wheel here and there, two smokestacks and a water tank on legs, a radio mast hung with lamps, somebody's pigeon loft (they are bats), a deckchair, washing on a line between the chimneys."""
    mats(s); roofed(s); n = 40
    battered(s, [(16.9, -14), (16.9, -6.2), (17.15, -6.0), (17.15, -5.6), (16.9, -5.4), (16.9, -1.4), (17.4, -.9), (17.4, .1), (17.1, .14)], 'twall', n); skin(s, [[polar(q, 360 * k / n, y) for k in range(n)] for q, y in ((16.1, 0), (16.1, .30), (17.1, .30), (17.1, .14))], 'girder')
    for y, w in ((1.25, .09), (.80, .055)):
        s.ringtube((0, y, 0), 16.6, w, 'cu' if y > 1 else 'steel', n=40, k=5, rot=(90, 0, 0))
    for k in range(40): s.tube([polar(16.6, 9 * k, .28), polar(16.6, 9 * k, 1.25)], .07 if k % 5 else .12, 'girder', n=5)
    for k in range(20): s.box(polar(17.45, 18 * k, -.4), (.5, .7, .24), 'girder', rot=(0, 18 * k, 0)); s.blob(polar(17.6, 18 * k, -.4), .09, 'steel', n=5, k=3)
    [s.box(polar(8.2, b, .012), (.16, .03, 15.6), 'girder', rot=(0, b, 0)) for b in PIERS]; s.ringtube((0, .0, 0), 3.0, .10, 'girder', n=20, k=4, rot=(90, 0, 0)); gear(s, (0, .02, 0), 2.2, 14, .05, 'brass', rot=(90, 0, 0), hole=.5)
    for k, b in enumerate(PIERS):                    # a lamp in a cage on every eighth post
        with bay(s, b, 16.6): s.tube([(0, 1.2, 0), (0, 2.6, 0)], .07, 'girder', n=5); s.blob((0, 2.8, 0), (.20, .26, .20), 'glow', n=8, k=5); [s.tube(bend([(0, 3.14, 0), (.27 * math.sin(a), 2.85, .27 * math.cos(a)), (0, 2.5, 0)], 4), .02, 'iron', n=3) for a in np.arange(4) * TAU / 4]; turned(s, ((.30, 3.08), (.06, 3.26)), 'plate', n=8)
    for b, q, h, m in ((38, .95, 6.2, 'rust'), (56, .70, 4.8, 'plate')):                    # the stacks
        x, _, z = polar(13.6, b); turned(s, ((q * 1.35, 0), (q * 1.35, .5), (q, .7), (q * .92, h), (q * 1.18, h + .1), (q * 1.18, h + .5), (q * .95, h + .5)), m, x, z, n=10); flat(s, [(x + q * .95 * math.cos(a), z + q * .95 * math.sin(a)) for a in np.arange(10) * TAU / 10], h + .44, 'void'); [s.ringtube((x, y, z), q * 1.01, .05, 'steel', n=10, k=3, rot=(90, 0, 0)) for y in (1.8, 3.2, h - .6)]
    a, b = np.array(polar(13.6, 38, 3.6)), np.array(polar(13.6, 56, 3.4)); P = [a + (b - a) * f - (0, .35 * math.sin(math.pi * f), 0) for f in np.linspace(.18, .86, 9)]; s.tube(P, .02, 'sack', n=3)                    # washing
    for i, (m, h, w) in enumerate((('red', .8, .5), ('cream', .5, .6), ('blue', 1.0, .55), ('green', .45, .4))): p = P[1 + 2 * i]; d = (b - a) / np.linalg.norm(b - a); s.sheet(lambda u, v: tuple(p + d * (u - .5) * w * (1 - .15 * v) - np.array((0, h * v, 0)) + np.cross(d, (0, 1, 0)) * .08 * math.sin(3 * v + u * 2)), 2, 3, .02, m)
    with s.at(polar(12.9, 132), (0, 132, 0)):                    # the water tank
        [s.tube([(x, 0, z), (x * .86, 2.4, z * .86)], .11, 'girder', n=5) for x in (-1.2, 1.2) for z in (-1.2, 1.2)]; [s.tube([(-1.15, .3, z), (1.1, 2.2, z * .9)], .05, 'steel', n=4) for z in (-1.2, 1.2)]; turned(s, ((1.62, 2.35), (1.70, 2.5), (1.62, 4.4), (1.78, 4.5), (.9, 5.2), (.12, 5.5)), 'verd', n=12); [s.ringtube((0, y, 0), 1.69, .05, 'girder', n=12, k=3, rot=(90, 0, 0)) for y in (2.9, 3.9)]; s.tube([(0, 2.4, 0), (0, 0, 0)], .14, 'cu', n=6); wheel(s, (0, 1.2, .3), .3, 'red')
    with s.at(polar(12.6, 312), (0, 312, 0)):                    # the mast
        [s.tube([(x * .8, 0, z * .8), (x * .10, 8.6, z * .10)], .07, 'girder', n=5) for x, z in ((-1, -.6), (1, -.6), (0, 1))]
        for i in range(7): f0, f1 = i / 7, (i + 1) / 7; Q = [[np.array((x * (.8 - .7 * f), 8.6 * f, z * (.8 - .7 * f))) for x, z in ((-1, -.6), (1, -.6), (0, 1))] for f in (f0, f1)]; [s.tube([Q[0][j], Q[1][(j + 1) % 3]], .035, 'steel', n=4) for j in range(3)]
        [s.tube([(-w, y, 0), (w, y, 0)], .04, 'brass', n=4) for y, w in ((7.6, 1.1), (8.2, .7))]; s.blob((0, 8.9, 0), (.22, .30, .22), 'charm', n=8, k=5); [s.ringtube((0, 8.9, 0), q, .025, 'charm', n=12, k=3) for q in (.55, .85)]
    with s.at(polar(12.7, 252), (0, 252 + 180, 0)):                    # the bat loft
        [s.box((x, .7, z), (.14, 1.4, .14), 'wood') for x in (-.9, .9) for z in (-.5, .5)]; s.box((0, 2.0, 0), (2.3, 1.3, 1.4), 'plank'); s.rings([[(x * 1.4, y, z) for y, z in ((2.6, -.95), (3.4, 0), (2.6, .95))] for x in (-1, 1)], 'rust', crease=20)
        for i in range(6): x, y = -.75 + .75 * (i % 3), 1.75 + .55 * (i // 3); s.rings([[(x + .2 * cx, y + .2 * cy, z) for cx, cy in ((-1, -1), (1, -1), (1, .3), (0, 1), (-1, .3))] for z in (.70, .72)], 'void', cap0=False); i in (1, 3, 5) and (s.blob((x, y - .02, .74), (.10, .13, .07), 'plum', n=6, k=4), [s.spike((x + q * .06, y + .09, .74), (x + q * .10, y + .24, .74), .04, 'plum', n=4, steps=1) for q in (-1, 1)], [s.blob((x + q * .04, y + .02, .81), .02, 'glow', n=4, k=3) for q in (-1, 1)])
    with s.at(polar(11.6, 82), (0, 82 + 160, 0)):                    # a deckchair, a crate for a table, something fizzy
        [s.tube([(q * .4, .05, -.6), (q * .4, 1.15, .55)], .04, 'wood', n=4) for q in (-1, 1)]; [s.tube([(q * .36, .05, .6), (q * .36, .75, -.35)], .04, 'wood', n=4) for q in (-1, 1)]; [s.sheet(lambda u, v, x0=x0: (x0 + .15 * u, .52 + .6 * v ** 1.6 - .22 * math.sin(math.pi * v), -.42 + .95 * v), 1, 5, .02, ('orange', 'cream')[i % 2]) for i, x0 in enumerate(np.arange(-.375, .37, .15))]; crate(s, .6, .5, .5, at=(1.0, 0, 0), a=12); turned(s, ((.07, .56), (.09, .8), (.03, .94), (.03, 1.04)), 'charm', 1.0, .0, n=7)
    with bay(s, 180, 14.9):                    # the lift's little house
        s.box((0, 1.5, -.5), (3.4, 3.0, 2.0), 'plate'); s.box((0, 3.12, -.5), (3.8, .26, 2.4), 'girder'); fixed(s, [(-1.1, .1, .52), (1.1, .1, .52), (1.1, 2.4, .52), (-1.1, 2.4, .52)], [(0, 1, 2, 3)], 'void'); [s.tube([(x + d, .1, .56), (x - d, 2.4, .56)], .03, 'brass', n=4) for x in np.arange(-.8, .9, .32) for d in (-.22, .22)]; [s.box((q * 1.25, 1.3, .56), (.24, 2.6, .2), 'girder') for q in (-1, 1)]; s.box((0, 2.6, .58), (2.8, .3, .24), 'girder'); [gear(s, (q * .9, 3.75, -.5), .62, 10, .2, 'brass', hole=.3) for q in (-1, 1)]; s.tube([(-.9, 4.36, -.5), (.9, 4.36, -.5)], .04, 'iron', n=4); s.blob((1.5, 2.2, .6), (.12, .16, .12), 'glow', n=6, k=4)


# ------------------------------------------------------------------ out in the street, and under everything
@prop(F, 192, ground=None, colours=72)
def IronTower(s):
    """Bigdig's bosses don't live in castles: four boilers stood one on another, 40 m of them and 5 m round, with a stair wound about the outside, portholes lit, a gearwheel for a collar, a gauge for a face, smokestacks for a crown, and a vault door to the street (+z). Slot Paint: the boss's own colour."""
    mats(s); s.paint('flag', 'cloth', C(1, 1, 1), slot='Paint', folds=2); n = 16
    prof = [(5.3, 0), (5.3, 1.2), (4.9, 1.6), (4.8, 9.6), (4.4, 10.4), (4.35, 18.6), (4.0, 19.4), (3.95, 26.6), (4.5, 27.6), (4.5, 32.0), (4.0, 33.0), (2.6, 34.4), (1.2, 35.1)]
    s.rings([ring(q, y, n) for q, y in prof], 'twall', cap0=False, crease=20); [s.ringtube((0, y, 0), q, w, m, n=n, k=5, rot=(90, 0, 0)) for y, q, w, m in ((1.4, 5.1, .26, 'girder'), (5.6, 4.86, .16, 'steel'), (10.0, 4.65, .30, 'girder'), (14.4, 4.4, .16, 'steel'), (19.0, 4.2, .30, 'girder'), (23.0, 4.0, .16, 'steel'), (27.6, 4.55, .28, 'brass'), (32.0, 4.55, .28, 'brass'))]
    [s.blob((q * math.cos(a), y, q * math.sin(a)), .13, 'steel', n=5, k=3) for q, y in ((4.95, 2.2), (4.9, 9.0), (4.48, 11.0), (4.45, 18.0), (4.08, 20.0), (4.03, 26.0)) for a in np.arange(16) * TAU / 16 + .2]
    P = [((5.7 - .022 * y) * math.sin(a), y, (5.7 - .022 * y) * math.cos(a)) for a, y in zip(np.linspace(.75, .75 + TAU * 2.35, 58), np.linspace(.4, 26.6, 58))]; s.tube([(x * .97, y - .16, z * .97) for x, y, z in P], .11, 'girder', n=4)                    # the stair
    for i in range(0, 57): x, y, z = P[i]; a = math.degrees(math.atan2(x, z)); s.box((x, y, z), (1.15, .07, .46), 'plate', rot=(0, a, 0)); i % 3 == 0 and s.tube([(x * 1.08, y, z * 1.08), (x * 1.08, y + 1.0, z * 1.08)], .035, 'brass', n=4)
    s.tube([(x * 1.08, y + 1.0, z * 1.08) for x, y, z in P[::2]], .045, 'brass', n=4)
    for y, q, r_, k in ((7.6, 4.84, .70, 3), (16.4, 4.38, .62, 4), (24.6, 3.98, .56, 5)):                    # portholes
        for i in range(k):
            a = TAU * i / k + y; c, z = math.sin(a), math.cos(a)
            with s.at((q * c, y, q * z), (0, math.degrees(a), 0)): s.rings([[(r_ * math.cos(t), r_ * math.sin(t), zz) for t in np.arange(10) * TAU / 10] for zz in (.02, .06)], 'glow', cap0=False); s.ringtube((0, 0, .08), r_ * 1.1, .11, 'brass', n=10, k=4); s.box((0, 0, .09), (r_ * 2, .09, .07), 'iron'); s.box((0, 0, .09), (.09, r_ * 2, .07), 'iron')
    gear(s, (0, 29.8, 0), 5.9, 22, 1.1, 'brass', rot=(90, 0, 0), hole=.70); gear(s, (4.9, 29.8, 4.4), 1.7, 10, 1.0, 'cu', rot=(90, 0, 0), hole=.3)                    # the collar
    with s.at((0, 22.6, 4.02)):                    # its face: a gauge, needle well over
        s.rings([[(1.9 * math.cos(t), 1.9 * math.sin(t), zz) for t in np.arange(18) * TAU / 18] for zz in (0, .24)], 'brass', cap0=False, crease=20); s.rings([[(1.62 * math.cos(t), 1.62 * math.sin(t), zz) for t in np.arange(18) * TAU / 18] for zz in (.24, .27)], 'cream', cap0=False); [s.box((1.38 * math.cos(t), 1.38 * math.sin(t), .29), (.30, .07, .02), 'ink' if i < 7 else 'red', rot=(0, 0, math.degrees(t))) for i, t in enumerate(np.linspace(math.radians(215), math.radians(-35), 10))]; s.box((.45, .28, .31), (1.35, .12, .03), 'red', rot=(0, 0, 32)); s.blob((0, 0, .33), .17, 'brass', n=8, k=4)
    for x, z, q, h in ((-1.3, .5, .72, 5.2), (.7, -1.0, .60, 4.2), (1.3, 1.1, .46, 3.2)): turned(s, ((q, 33.4), (q * .92, 34.6 + h * .8), (q * 1.25, 34.6 + h * .85), (q * 1.25, 34.6 + h), (q * .9, 34.6 + h)), 'rust', x, z, n=9); flat(s, [(x + q * .9 * math.cos(a), z + q * .9 * math.sin(a)) for a in np.arange(9) * TAU / 9], 34.6 + h - .04, 'void'); s.ringtube((x, 34.6 + h * .45, z), q, .07, 'steel', n=9, k=3, rot=(90, 0, 0))
    s.tube([(-2.6, 33, -1.6), (-2.6, 39.6, -1.6)], .10, 'girder', n=5); s.blob((-2.6, 39.9, -1.6), (.34, .44, .34), 'charm', n=8, k=5); [s.tube([(-2.6 - w, y, -1.6), (-2.6 + w, y, -1.6)], .05, 'brass', n=4) for y, w in ((37.4, 1.0), (38.4, .7))]
    for q in (-1, 1): s.tube(bend([(q * 2.6, 0, 4.6), (q * 3.1, 4.5, 4.35), (q * 3.0, 9.0, 4.2), (q * 1.6, 11.2, 4.7), (q * 1.5, 17.5, 4.5)], 10), .28, 'cu', n=7); [s.ringtube((q * 3.08, y, 4.38), .33, .09, 'steel', n=8, k=3, rot=(90, 0, 0)) for y in (3.2, 7.4)]
    s.sheet(lambda u, v: (1.1 * (2 * u - 1), 18.4 - 6.6 * v * (1 - .12 * (1 - abs(2 * u - 1)) * (v > .9)), 4.72 + .10 * math.sin(6 * u) + .12 * math.sin(3 * v)), 4, 6, .04, 'flag'); s.tube([(-1.35, 18.5, 4.75), (1.35, 18.5, 4.75)], .09, 'brass', n=6)
    s.box((0, 2.5, 5.0), (4.4, 5.0, 1.3), 'plate', bevel=.10); s.rings([[(1.75 * math.cos(t), 2.35 + 1.75 * math.sin(t), zz) for t in np.arange(16) * TAU / 16] for zz in (5.6, 5.95)], 'girder', cap0=False, crease=20); gear(s, (0, 2.35, 5.98), 1.55, 14, .14, 'brass', hole=.62); s.rings([[(.92 * math.cos(t), 2.35 + .92 * math.sin(t), zz) for t in np.arange(12) * TAU / 12] for zz in (5.95, 6.08)], 'plate', cap0=False, crease=20); wheel(s, (0, 2.35, 6.2), .62, 'red', spokes=5, hub='brass', t=.10); [s.tube([(1.5 * math.cos(t), 2.35 + 1.5 * math.sin(t), 6.05), (2.0 * math.cos(t), 2.35 + 2.0 * math.sin(t), 6.0)], .14, 'steel', n=6) for t in np.arange(6) * TAU / 6 + .5]
    s.box((0, .16, 6.0), (4.8, .32, 1.4), 'girder'); [s.blob((q * 1.9, 4.5, 5.78), (.20, .27, .18), 'glow', n=7, k=4) for q in (-1, 1)]; [s.box((q * 1.9, 4.86, 5.74), (.34, .09, .30), 'iron') for q in (-1, 1)]


@prop(F, 64, ground=None)
def Clouds(s):
    """The cloud a tower stands up out of, seen from its roof: heaps of it from 24 m out to 240, thicker toward the edge, its tops about y 0. Slot Cloud."""
    s.paint('cloud', 'glow', C(1, 1, 1), slot='Cloud', cool=C(.70, .70, .84)); g = np.random.default_rng(41); s.step = 60
    floor(s, ((0, 60, 'cloud'), (60, 140, 'cloud'), (140, 260, 'cloud')), 20)
    for i in range(78):
        q = 26 + 214 * math.sqrt((i + .5) / 78); a = i * 2.39996; k = (5 + 17 * q / 240) * g.uniform(.75, 1.25); x, z = q * math.cos(a), q * math.sin(a); n = 8
        s.rings([[(x + k * w * (1 + .16 * math.sin(3 * TAU * j / n + i)) * math.cos(TAU * j / n), -1 + k * h, z + k * w * (1 + .16 * math.sin(3 * TAU * j / n + i)) * math.sin(TAU * j / n)) for j in range(n)] for w, h in ((1.25, 0), (1.2, .20), (.92, .46), (.48, .64), (.10, .68))], 'cloud', cap0=False, crease=70)
