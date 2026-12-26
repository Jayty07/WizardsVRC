"""Bigdig out of doors (lay_bigdig.py has the cogs and the buildings, lay_bigdig_rooms.py their insides): what stands on every cog and along the rim, who lives on
the shaft's walls, what goes round, goes up and down, falls, and drifts about in between.

Every cog is laid out in its own frame: its middle at the origin, x east, z north; by(model, b, r) puts a thing at a bearing from there."""
import math

import numpy as np

from floors import inside
from lay_bigdig import GOLD, HUB, LAMP, PAINTS, PINK, TEAL, WARM, cog, row
from lay_bigdig_rooms import CLOTH, GLOWCAP, PAINT, QUILTS, Spot, clutter, lamps
from props_bigdig import COGS, GATES, HOUSES, LAKE, LIFTS, NAMES, RG, RIM, SHORE, WALK, WAYS, YARDS, ZIP, busy, ground, off, pt, slope, wall_r, zip_at
from props_bigdig2 import nest_stair
from props_bigdig6 import STAYED
from rooms_bigdig import FLOORS, GALLERIES, POOLS, SHOPS, SILLS, STANDS, heads


def on(L, name, **wear):
    """A cog to furnish."""
    return Spot(L, 'Cog' + name, cog(name), FLOORS[name], COGS[name][3], COGS[name][3], **wear)


def clear(name, edge=1.0, pad=.9, inner=0.0):
    """Is there room on a cog there: on it, and off the footprints of what's built on it?"""
    R = COGS[name][3] - edge; H = FLOORS[name].holes; A = [(pad * math.cos(a), pad * math.sin(a)) for a in np.arange(8) * math.tau / 8]
    return lambda x, z: inner < math.hypot(x, z) < R and not any(inside(h, x + a, z + b) for h in H for a, b in A)


def c2(b, r):
    p = pt(b, r); return float(p[0]), float(p[2])


def cap(k):
    return dict(Cap=GLOWCAP[k % 5][0], Glow=GLOWCAP[k % 5][1])


def says(L, text, pos, yaw=0, size=.3, **k):
    """Words painted on something that's already there, read by somebody looking along yaw."""
    L.mark('sign', pos, yaw, text=text, size=size, bare=1, **k)


# ------------------------------------------------------------------ what holds it all up, and keeps you on it
def structure(L):
    for i, n in enumerate(NAMES):
        L.group = 'Cog' + n; x, z, y, *_ = COGS[n]; L.put('Bigdig/CogRail%d' % i, (x, y, z), solid=True)
    L.group = 'Stays'; [L.put('Bigdig/CogStay%d' % i) for i in range(len(STAYED))]; [L.put('Bigdig/Cables%d' % i) for i in range(2)]
    for i, n in enumerate(GALLERIES):
        L.group = 'Cog' + n; L.put('Bigdig/Gallery%d' % i, solid=True)
    G = {n: (b, y) for n, b, y in GATES}
    for n, g in SILLS.items():
        L.group = 'Cog' + n; b, y = G[g]; L.put('Bigdig/Sill', tuple(pt(b, 61.3, y + .02)), b, solid=True)
    for i, (n, b, y) in enumerate(GATES):       # the tunnels' mouths
        L.group = 'Mouth%d' % i; p = tuple(pt(b, RG, y)); c = ('#c84a3a', '#e0a030', '#8a5a3a', '#8a4a80', '#3f9a90', '#f0c050')[i]; L.put('Bigdig/TunnelRing%d' % (i % 2), p, b, Paint=c, Neon='#40f0e0*1')
        with L.at(p, b):
            [L.box((q * 3.25, 2.4, -.05), (1.0, 5.4, .9)) for q in (-1, 1)]; [L.lamp((q * 3.2, 3.0, -1.7), LAMP, 7, 1.2) for q in (-1, 1)]; L.lamp((0, 3.4, 2.6), ('#ffb050', '#ffd080', '#ff9050', '#ffc040', '#70e0c0', '#ffe090')[i], 8, 1.1)
    # the lifts: where they come in, and marks for the game to run them by (n 0 the foot, 1 the head; they face the way you step off)
    for name, l in LIFTS.items():
        for j, (b, r, y0, y1) in enumerate(l):
            nm = name + (str(j) if len(l) > 1 else ''); L.group = 'Lifts'; to = dict(Rim='the rim: private rooms', Quay='the quay', Crown='the crown')[name]
            if name == 'Rim':                   # stands on the arrival's own floor; steps off outwards at the top
                L.put('Bigdig/LiftGate0', tuple(pt(b, r, y0 + .02)), b, solid=True, Paint='#c84a3a'); L.put('Bigdig/LiftGate1', tuple(pt(b, r, y1 + .02)), b + 180, solid=True, Paint='#c84a3a'); L.mark('way', tuple(pt(b, r, y0 + .08)), b + 180, name=nm, n=0, seconds=26, to=to); L.mark('way', tuple(pt(b, r, y1 + .02)), b, name=nm, n=1, to='the way in'); says(L, 'To the rim', tuple(pt(b, r - 1.35, y0 + 2.80)), b, .22); says(L, 'Private rooms', tuple(pt(b, r + 1.36, y1 + 2.80)), b, .20)
            elif name == 'Quay':                # between two galleries, stepping off to the wall at either end
                [L.put('Bigdig/LiftGate1', tuple(pt(b, r, y + .02)), b + 180, solid=True, Paint='#3f9a90') for y in (y0, y1)]; [L.mark('way', tuple(pt(b, r, y + .02)), b, name=nm, n=n, seconds=14, to=t) for n, (y, t) in enumerate(((y0, 'the way in'), (y1, 'the quay')))]; says(L, 'Down to the quay', tuple(pt(b, r + 1.36, y1 + 2.80)), b, .17); says(L, 'Up to the trams', tuple(pt(b, r + 1.36, y0 + 2.80)), b, .17)
            else:                               # beside the drill
                L.put('Bigdig/Jetty', tuple(pt(b, 7.55, y0 + .02)), b, solid=True); [L.put('Bigdig/LiftGate1', tuple(pt(b, r, y + .02)), b + 180, solid=True, Paint='#e0a030') for y in (y0, y1)]; [L.mark('way', tuple(pt(b, r, y + .02)), b, name=nm, n=n, seconds=22, to=t) for n, (y, t) in enumerate(((y0, 'the square'), (y1, 'the crown')))]; says(L, 'Up the drill', tuple(pt(b, r + 1.36, y0 + 2.80)), b, .20); says(L, 'Down the drill', tuple(pt(b, r + 1.36, y1 + 2.80)), b, .20)
            [L.lamp(tuple(pt(b, r + (1.6 if name != 'Rim' or y > 20 else -1.6), y + 2.6)), LAMP, 6, 1.0) for y in (y0, y1)]
    L.group = 'Stays'                           # chains for the dock's sake, and the scaffold up to the nest
    x, z = c2(45, 12.2)
    with L.at((x, 44.0, z), 45):
        L.put('Bigdig/NestStair', solid=True, Paint='#c84a3a'); f = nest_stair(); [L.box(p, s, turn=t, name='StairWalk') for p, s, t in f.boxes()]; L.put('Bigdig/Jetty', (-2.5, 13.02, -1.28), 0, scale=(.62, 1, 1.82), solid=True)
    # the quick way down, and back up: where its chair goes (the game hangs it on)
    L.group = 'Zip'; L.put('Bigdig/ZipLine', solid=False, Paint='#c84a3a'); a, b, _ = ZIP; yaw = math.degrees(math.atan2(b[0] - a[0], b[2] - a[2])); d = np.array([b[0] - a[0], 0, b[2] - a[2]]); d /= np.linalg.norm(d)
    for k in range(9):
        L.mark('zip', zip_at(k / 8), yaw, n=k, seconds=17, name='The Quick Way Down')
    for p, q, t in ((np.array(a) - d * 1.7 + [0, 4.12, 0], -1, 'To the trams'), (np.array(b) + d * 1.5 + [0, 3.57, 0], 1, 'Up to the rim')):
        [L.mark('sign', tuple(p + d * (q * .12 + e * .07)), yaw + (180 if e > 0 else 0), text=t, size=.24, bare=1) for e in (-1, 1)]; [L.box(tuple(p * [1, 0, 1] + [0, (a if q < 0 else b)[1] + 1.4, 0] + np.array([d[2], 0, -d[0]]) * e * 1.25), (.3, 3.3, .3), yaw=yaw) for e in (-1, 1)]; L.lamp(tuple(p - [0, 1.2, 0]), LAMP, 8, 1.2)


# ------------------------------------------------------------------ where you arrive
def arrive(L):
    R = on(L, 'Arrive', Paint='#c84a3a', Fabric='#ffd070'); L.group = R.group
    R.mark('spawn', -5.6, 0, 90); R.mark('explore', -2.0, 0, key='BigdigArrival')
    # straight ahead: the way in under its board; to the left, before you've gone three steps, the machine with the keys
    R.put('PipeArch2', 10.2, .4, 90, scale=(1.32, 1.12, 1), solid=0, Paint='#c84a3a'); [L.box(R_(R, (10.2, 2.4, .4 + q * 3.45)), (.8, 4.8, .8)) for q in (-1, 1)]
    with R.here():
        says(L, 'BIGDIG', (10.02, 4.78, .4), 90, .56); says(L, 'Mind the trams', (10.38, 4.78, .4), 270, .40)
    a = 232.0; R.put('KeyEngine', 4.2, 7.5, a, solid=True, Paint='#c84a3a', Fabric='#e0a030'); q = math.radians(a); R.mark('desk', 4.2 + .05 * math.sin(q), 7.5 + .05 * math.cos(q), a, dy=1.98, name='Keys', atx=0, atz=0, across=172)
    with R.here():
        L.mark('sign', (4.2 + .1 * math.sin(q), 4.55, 7.5 + .1 * math.cos(q)), a + 180, text='A room of your own', size=.42)
    a = 300.0; R.put('SetEngine', 4.6, -7.0, a, Paint='#4a70b0'); q = math.radians(a); R.mark('settings', 4.6 + .18 * math.sin(q), -7.0 + .18 * math.cos(q), a, dy=1.62); R.mark('npc', -1.0, 8.7, 170, key='G'); R.put('Pew0', -2.9, 9.4, 170, Paint='#3f9a90')
    # which way's what: six boards, read from either side
    R.put('WayPole', 7.6, -3.9, 270, Paint='#c84a3a', Fabric='#e0a030')
    with R.here():
        with L.at((7.6, 0, -3.9), 270):         # (its +x arms point north, its -x ones south)
            for k, t in enumerate(('The Gilded Rivet', 'Start here', 'Hall of Mirrors', 'Lift to the quay', 'The Boiler', 'Practice yard')):
                x = 1.18 if k % 2 == 0 else -1.18; [L.mark('sign', (x, 4.5 - .5 * k, z), yaw, text=t, size=.165, bare=1) for z, yaw in ((-.075, 0), (.075, 180))]
    R.put('Stall0', 8.0, -7.0 + .4, 320, Fabric='#ffd070', Paint='#c84a3a'); R.put('Vendor2', -7.2, 7.4, 130, Paint='#3f9a90', Fabric='#ffd070'); R.put('Archrock/Luggage0', -8.4, 4.4, 30); R.put('Archrock/Luggage1', -3.8, -8.7, 200); R.put('Tinman2', 1.2, 5.6, 230, Paint='#e0a030'); R.put('PosterPost', 1.0, -10.2, 0, Paint='#3f9a90', Fabric='#ffd070'); R.put('PipePot0', -3.2, -10.2, 0, **cap(0)); R.put('Pew0', -1.4, -8.4, 10, Paint='#e0a030')
    [R.by('StreetLamp1', b, 11.0) for b in (44, 134, 172)]; R.by('StreetLamp0', 80, 10.6, 200, Paint='#c84a3a'); R.by('StreetLamp0', 104, 9.6, 200, Paint='#c84a3a')
    # along the wall behind you: the tram that brought you, the arch home, two dens and the lifts
    with L.at(tuple(pt(280, 60.7, 3.02)), 100):
        L.put('Bigdig/TramCar', (0, -.06, 0), 0, solid=True, Paint='#c84a3a', Fabric='#f0dcb0', Glass='#ffe0a0*0.9')
        for x, z, t, h in ((x + d, -.70, 0, .96) for x in (-2.5, 0, 2.5) for d in (-.5, .5)):
            L.mark('seat', (x, 0, z), t, h=h)
        [L.lamp((x, 2.5, .6), LAMP, 6, 1.0) for x in (-2, 2)]
    b = 257.6; p = tuple(pt(b, 61.7, 3.0)); L.put('Bigdig/HomeArch', p, b + 180, solid=None, Paint='#4a70b0', Fabric='#e0a030', Neon='#80c8ff*1', Neon2='#ffb050*1'); L.put('Bigdig/HomeVeil', p, b + 180, loose=True, name='Shimmer', Veil='Veil'); L.mark('home', p, b + 180); [L.lamp(tuple(pt(b, 59.6, y)), '#90c8ff', 8, 1.2) for y in (5.4,)]
    G = Spot(L, 'CogArrive', HUB, lambda x, z: 3.0, 60, 60)
    for k, (b, r, m, a, w) in enumerate(((246.8, 59.2, 'StreetLamp1', 0, {}), (268.0, 61.8, 'PipePot1', 0, cap(1)), (284.9 + .6, 61.8, 'StreetLamp1', 0, {}), (274.8, 62.0, 'Vendor0', 180, dict(Paint='#8a4a80')), (241.0, 60.8, 'PipePot0', 90, cap(2)), (298.6, 60.6, 'PipePot0', 90, cap(3)), (252.6, 62.2, 'Crate1', 30, dict(Paint='#3f9a90')), (292.0 + 4.6, 58.4, 'Perch2', 200, {}))):
        G.put(m, *c2(b, r), b + a, **w)
    n = 'dorms'; q = pt(266.3, 62.35, 3.0); G.put('Notice', q[0], q[2], 266.3 + 180, up=5.05, scale=.92, solid=.5, Paint='#5a9a4a'); L.mark('board', (q[0], 5.05, q[2]), 266.3 + 180, what=n); L.lamp(tuple(pt(266.3, 60.6, 7.0)), LAMP, 7, 1.2); L.lamp(tuple(pt(247, 59, 6.5)), WARM, 9, 1.0); L.lamp(tuple(pt(292, 59, 6.5)), '#ffb0e0', 9, 1.0); L.lamp(tuple(pt(270, 58, 7.0)), WARM, 9, 1.0)
    R.put('Bulbs2', 1.0, 6.4, 24, up=5.0, solid=0); R.put('Bulbs2', 1.6, -6.4, -20, up=5.0, solid=0)
    R.air('ToyBalloon0', 3.4, 3.4, -2.6, 30, 'Drift', Paint='#c84a3a'); R.air('ToyBalloon1', -1.6, 4.0, 4.6, 80, 'Drift', Paint='#3f9a90'); R.air('Tinman1', 5.2, 0, 2.7, 280, 'Sweep', Paint='#4a70b0'); R.air('AirBit2', 2.4, 1.7, -8.6, 20, 'Pour', Paint='#5a9a4a'); R.song(7, (-8, -9), (9, 9), (1.8, 6), 21); R.sparks(8, (-9, -9), (9, 9), (1.6, 5), seed=21)
    R.lamp(0, 4.6, 0, WARM, 12, 1.2); R.lamp(3.6, 3.4, 5.0, LAMP, 8, 1.1)
    R.fill(clutter('town', 1), (-11, -11), (11, 11), ok=lambda x, z: math.hypot(x, z) < 10.6 and not (x < -8.0 and -7 < z < 7), ways=(([(-11, 0), (12, .4)], 2.6), ([(-6.3, 9.7), (-6, 2)], 1.6), ([(4.4, -10.8), (2.6, -2)], 1.4), ([(-10, -4.9), (-6, -2)], 1.6), ([(-10.4, 3.4), (-6, 1)], 1.6), ([(8.7, 4.8), (11.5, 6.2)], 1.6), ([(8.7, 4.8), (5.5, 1)], 1.3)), gap=1.05, most=14, seed=21)


def R_(R, p):
    """A place in a spot's own frame, as the layout has it now."""
    with R.here():
        return tuple(R.L.world(p))


# ------------------------------------------------------------------ Lodestone Square
def square(L):
    R = on(L, 'Square', Paint='#c84a3a', Fabric='#ffd070')
    R.put('DeepBell', *c2(192, 19.6), 192 + 180, solid=None, Paint='#4a70b0', Glow='#ffc040*1')
    with R.here():
        with L.at((c2(192, 19.6)[0], 0, c2(192, 19.6)[1]), 12):
            [L.box((q * 2.4, 1.6, 0), (1.4, 3.2, 1.4)) for q in (-1, 1)]
    R.mark('point', *c2(192, 19.4), 12, key='DeepBell', own=1, label=7.1)
    # four hollows round the drill where you can hear it sing
    for k, b in enumerate((45, 135, 225, 315)):
        R.by('Settle0', b - 14, 10.35, Quilt=QUILTS[k], Paint=PAINT[k]); R.by('Settle0', b + 14, 10.35, Quilt=QUILTS[(k + 1) % 5], Paint=PAINT[(k + 2) % 6]); R.by('CogTable%d' % (0, 3, 0, 1)[k], b, 9.6, scale=.85); [R.by('Perch2', b + d, 9.0, Fabric=CLOTH[(k + j) % 6]) for j, d in enumerate((-25, 25))]
    [R.by('StreetLamp%d' % (k % 3), b, 12.6, 180, Paint=PAINT[k % 6], Neon=('#40f0e0*1', '#ff80c0*1')[k % 2]) for k, b in enumerate((8, 82, 98 + 8, 172 - 6, 188 + 6, 262 - 6, 278 + 6, 352))]
    # the market, between one shop and the next
    for b, m, f, p in ((252, 0, '#ffd070', '#c84a3a'), (287, 1, '#50b8a8', '#4a70b0'), (112, 2, '#e8604c', '#e0a030'), (78, 3, '#ff9ac8', '#5a9a4a'), (24, 1, '#7a8ae8', '#8a4a80'), (337, 2, '#ffd070', '#3f9a90')):
        R.by('Stall%d' % m, b, 21.4, Fabric=f, Paint=p, **(cap(b) if m == 3 else {}))
    [R.by('Vendor%d' % k, b, 20.6, Paint=p, Fabric=f) for k, b, p, f in ((1, 153, '#c84a3a', '#ffd070'), (0, 16, '#8a4a80', '#ffd070'), (1, 344, '#4a70b0', '#e8604c'))]; [R.by('PosterPost', b, 14.4, Paint=p, Fabric=f) for b, p, f in ((90 - 18, '#c84a3a', '#ffd070'), (184, '#3f9a90', '#f0dcb0'), (276, '#e0a030', '#c84a3a'))]
    R.by('Sight/GoldPile', 206, 13.6, scale=.9, solid=.6); R.by('Oracle', 160, 14.0, Paint='#8a4a80', Neon='#a0ffd0*1'); R.mark('fortune', *c2(160, 13.55), 340); R.by('Jukebox', 344, 13.6, Paint='#c84a3a')
    for i, (b, r) in enumerate(((166, 14.6), (20, 14.2), (290, 14.4))):
        R.mark('point', *c2(b, r), b + 180, key='SquareNeon')
    for b, r in ((96, 23.6), (207, 21.8), (301 - 8, 23.8), (57 - 34, 24.4)):
        R.mark('point', *c2(b, r), b, key='BigdigBarrels')
    R.mark('point', *c2(200, 12.8), 0, key='LodeSpout'); R.mark('npc', *c2(281, 14.0), 101, key='A'); R.mark('npc', *c2(102, 15.0), 282, key='E'); R.mark('npc', *c2(211, 14.2), 31, key='B')
    # over the ways in: pipes, and bunting with a cog at either end of it
    R.by('PipeArch1', 265.4, 23.8, 180, Paint='#c84a3a', Fabric='#ffd070', scale=(1.06, 1.05, 1)); R.by('PipeArch1', 98.5, 23.8, 180, Paint='#3f9a90', Fabric='#ffd070', scale=(1.06, 1.05, 1)); R.by('PipeArch0', 0, 23.6, 180, scale=(1.45, 1.25, 1)); R.by('PipeArch0', 167.7, 24.0, 180, scale=(1.0, 1.05, 1))
    [R.mark('sign', *c2(b, r), b, dy=y, text=t, size=.42) for b, r, y, t in ((0, 23.2, 6.25, 'The Boiler'), (98.5, 23.4, 5.6, 'Works'), (167.7, 23.6, 5.7, 'Brawl Pit'), (265.4, 23.4, 5.6, 'Trams'))]
    [R.put('Bulbs2', *c2(b, 17.4), b, up=6.0, solid=0) for b in (0, 60 + 8, 112, 158, 248, 292)]; [R.put('Bulbs2', *c2(b, 12.7), b, up=5.2, solid=0) for b in (22.5, 67.5, 157.5, 202.5, 247.5, 337.5)]
    for k, b in enumerate((60, 120, 210, 300)):                # out at the edge, behind the shops: benches with the best of the view
        R.by('Pew0', b, 25.0, 0, Paint=PAINT[k]); R.by('PipePot2', b + 4, 25.0, Paint=PAINT[(k + 1) % 6], **cap(k))
    [R.air('Clockwork%d' % (k % 2), 15 * math.cos(k * 1.05), 6.5 + .8 * (k % 4), 15 * math.sin(k * 1.05), 60 * k, ('Flock', 'Post')[k % 2], Paint=PAINT[k % 6], Fabric='#6a4a7a') for k in range(6)]; [R.air('ToyBalloon%d' % (k % 2), *(lambda q: (q[0], 5.0 + .6 * (k % 3), q[2]))(pt(70 * k + 10, 17)), 40 * k, 'Drift', Paint=PAINT[k % 6]) for k in range(5)]
    [R.air('Tinman%d' % (k % 3), *(lambda q: (q[0], 0, q[2]))(pt(b, r)), a, ('Dance', 'Sweep', 'Dance')[k % 3], Paint=PAINT[k]) for k, (b, r, a) in enumerate(((258, 17.2, 90), (92, 17.0, 200), (352, 17, 180), (176, 20, 20)))]; R.song(18, (-20, -20), (20, 20), (1.6, 8), 22); R.sparks(20, (-22, -22), (22, 22), (1.6, 7), seed=22)
    [R.lamp(*(lambda q: (q[0], y, q[2]))(pt(b, r)), c, w, s) for b, r, y, c, w, s in [(45 + 90 * k, 9.6, 2.4, GOLD, 8, 1.2) for k in range(4)] + [(90 * k + 6, 18, 5.4, WARM, 13, 1.2) for k in range(4)] + [(45 + 90 * k, 15.0, 2.6, LAMP, 7, 1.1) for k in range(4)]]
    ok = clear('Square', 1.1, 1.0, 12.0)
    R.fill(clutter('town', 2), (-25.6, -25.6), (25.6, 25.6), ok=ok, ways=[([c2(b, 26.2), c2(b, 8)], w) for b, w in ((265.4, 2.6), (0, 2.6), (98, 2.2), (167.7, 1.7))] + [([c2(b, 13.4) for b in range(0, 361, 12)], 1.0)] + [([c2(b, 15.2), c2(b, 12)], 1.5) for b in SHOPS.values()] + [([c2(192, 17), c2(192, 13)], 1.5)], gap=1.1, most=78, seed=22)


# ------------------------------------------------------------------ round the hotel, on the neon deck, round the shed
def hotel(L):
    R = on(L, 'Hotel', Paint='#a83a48', Fabric='#f0dcb0')
    for k, b in enumerate(range(0, 360, 15)):
        if all(abs(off(b, h)) > w for h, w in ((237, 9), (108, 9), (135, 12), (255, 9))):
            m = ('PipePot0', 'StreetLamp1', 'Pew0', 'PipePot1')[k % 4]; R.by(m, b, 20.3 if m != 'Pew0' else 19.2, 180 if m == 'Pew0' else 0, Paint=PAINT[k % 6], **(cap(k) if 'Pot' in m else {}))
    R.by('PipePot1', 125, 19.2, Paint='#a83a48', **cap(0)); R.by('PipePot1', 145, 19.2, Paint='#a83a48', **cap(0)); R.by('Tinman2', 141.5, 20.2, 0, Paint='#a83a48'); R.by('Archrock/Luggage0', 122, 20.4, 40)
    R.mark('sign', *c2(135, 21.38), 315, dy=5.3, text='The Gilded Rivet', size=.44); R.mark('sign', *c2(135, 15.5), 315, dy=11.6, text='VACANCIES', size=1.3) ; R.lamp(*(lambda q: (q[0], 4.4, q[2]))(pt(135, 20)), LAMP, 9, 1.4); R.lamp(*(lambda q: (q[0], 3.0, q[2]))(pt(255, 19.6)), LAMP, 7, 1.1); R.sparks(10, (-20, -20), (20, 20), (1.6, 12), seed=23)
    [R.lamp(*(lambda q: (q[0], y, q[2]))(pt(b, r)), WARM, 10, 1.0) for b in (0, 60, 120, 180, 240, 300) for r, y in ((16.4, 10.4), (12.6, 16.6))]


def neon(L):
    R = on(L, 'Neon', Paint='#8a4a80', Fabric='#ff9ac8', Neon='#40f0e0*1', Neon2='#ff50b0*1')
    R.put('NeonRibs', 0, 0, 0, solid=True, Paint='#4a3a70'); R.put('MirrorBall', 0, 0, 0, up=12.0, scale=1.7, loose=True, name='Spin', solid=0)
    # the stage
    R.put('Decks', 0, -14.6, 0, Paint='#c84a3a'); [R.put('Speaker0', x, -16.6, 0, Paint='#4a3a70') for x in (-6.3, 6.3)]; [R.by('Speaker1', b, 12.8, up=.72, Paint='#4a3a70') for b in (166, 194)]; R.by('Billboard3', 180, 17.7, 0, up=.70, solid=None, Paint='#4a3a70'); R.mark('video', 0, -17.7 + .17, 0, up=.70 + 4.1, name='Neon', w=6.0, h=3.375); a = math.radians(143 + 180); x, z = c2(143, 15.4); R.put('SetEngine', x, z, 143 + 180, scale=.9, Paint='#8a4a80'); R.mark('videopanel', x + .18 * math.sin(a), z + .18 * math.cos(a), 143 + 180, dy=1.46)
    R.by('PipeArch1', 262.6, 17.2, 180, Paint='#8a4a80', Fabric='#ff9ac8', scale=(.66, .95, 1), solid=0); R.mark('sign', *c2(262.6, 17.5), 262.6, dy=5.1, text='The Neon Deck', size=.40)
    # the bar
    [R.by('Bar%d' % (k % 2), b, 13.4, 180, Paint='#4a3a70', Fabric='#ff50b0') for k, b in enumerate((-21.5, -12.9, -4.3, 4.3, 12.9, 21.5))]; [R.by('Bar2', b, 13.2, 180, Paint='#4a3a70') for b in (-27, 27)]; [R.by('BackBar', b, 17.4, Paint='#8a4a80') for b in (-18, -9, 0, 9, 18)]; [R.by('Perch1', b, 12.2, 0, Paint=PAINT[k % 6]) for k, b in enumerate(np.linspace(-24, 24, 10))]; [R.mark('mug', *c2(b, 13.2), 0, dy=1.13) for b in (-22, -13, -3, 8, 18)]; R.mark('bell', *c2(14, 13.3), 194, dy=1.13)
    [R.by('NeonSign%d' % k, b, 18.4, up=3.4, solid=0, Neon=n, Neon2=m) for k, b, n, m in ((1, -14, '#ffd060*1', '#ff80c0*1'), (4, 14, '#40f0e0*1', '#ffd060*1'))]
    # somewhere to sink into, on the side with the view
    x, z = c2(236, 13.2)
    for k, a in enumerate((40, 130, 236, 318)):
        q = math.radians(a); R.put('Settle2' if k == 2 else 'Settle1', x + 2.9 * math.sin(q), z + 2.9 * math.cos(q), a + 180, Quilt=QUILTS[(k + 2) % 5], Paint=PAINT[k])
    R.put('CogTable0', x, z, 0); R.by('TableLamp1', 224, 16.8, scale=1.5); R.by('TableLamp1', 249, 16.8, scale=1.5)
    # things to lose your coppers on
    [R.by('Arcade%d' % k, b, 17.2, Paint=p, Fabric=f) for k, b, p, f in ((0, 76.5, '#c84a3a', '#ffd070'), (1, 80.5, '#4a70b0', '#ff9ac8'), (3, 103, '#e0a030', '#c84a3a'), (2, 107, '#3f9a90', '#ffd070'))]; R.by('BonkBox', 91.5, 15.2, Paint='#c84a3a', Fabric='#ffd070', solid=None); R.mark('bonk', *c2(91.5, 15.2), 271.5); R.lamp(*(lambda q: (q[0], 2.6, q[2]))(pt(91.5, 13.6)), LAMP, 6, 1.0)
    R.by('Settle0', 296, 16.8, Quilt='QuiltPlum', Paint='#e0a030'); R.by('Settle0', 312, 16.8, Quilt='QuiltTeal', Paint='#c84a3a'); [R.by('CogTable%d' % k, b, 14.6) for k, b in ((3, 297), (0, 312))]; [R.by('TubSeat', b, 12.4, 0, Paint=PAINT[j]) for j, b in enumerate((293, 303, 313))]; R.by('Vendor0', 286.5, 17.6, Paint='#c84a3a'); R.by('Jukebox', 323, 17.2, Paint='#4a70b0')
    [R.air('LampJelly%d' % (k % 2), 9 * math.cos(k * 1.3), 8.8 + .5 * (k % 3), 9 * math.sin(k * 1.3), 50 * k, 'Drift', Glow=('#a0f0ff*1', '#ffb0e0*1', '#ffe0a0*1')[k % 3]) for k in range(6)]; R.air('Tinman0', -4.6, 0, 6.4, 120, 'Dance', Paint='#8a4a80'); R.air('Tinman2', 3.4, .16, 1.6, 200, 'Dance', Paint='#c84a3a'); R.air('Tinman0', -2.4, .16, -2.6, 20, 'Dance', Paint='#4a70b0'); R.song(14, (-12, -11), (12, 13), (8.2, 11.6), 24, '#ff90d0*1'); R.sparks(18, (-13, -11), (13, 13), (8.0, 11.6), '#90f0ff*1', 24)          # (all of it over the picture's top)
    [R.lamp(*(lambda q: (q[0], y, q[2]))(pt(b, r)), c, w, s) for b, r, y, c, w, s in ((0, 0, 4, '#ff70d0', 12, 1.4), (180, 11, 4, TEAL, 12, 1.4), (0, 12, 4, '#ffb070', 11, 1.2), (90, 13, 4, PINK, 11, 1.1), (236, 12, 3, TEAL, 10, 1.1), (300, 14, 3.4, '#ffb070', 10, 1.1), (45, 16, 8, PINK, 13, 1.0), (135, 16, 8, TEAL, 13, 1.0), (225, 16, 8, PINK, 13, 1.0), (315, 16, 8, TEAL, 13, 1.0))]
    R.fill(clutter('cosy', 4), (-18, -18), (18, 18), ok=lambda x, z: 7.0 < math.hypot(x, z) < 17.6 and z > -10, ways=[([c2(262.6, 18.8), c2(262.6, 8), c2(262.6, 0)], 1.7), ([c2(123, 18.8), c2(123, 0)], 1.6), ([c2(61, 18.8), c2(61, 0)], 2.2)] + [([c2(b, 8.8) for b in range(0, 361, 15)], 1.0)], gap=1.1, most=24, seed=24)


def works(L):
    R = on(L, 'Works', Paint='#e0a030', Fabric='#3f9a90'); a0 = STANDS['Hangar'][2]
    [R.by(m, b, r, a, Paint=PAINT[k % 6]) for k, (m, b, r, a) in enumerate((('Engine1', a0 - 90 - 14, 14.4, 180), ('Engine0', a0 - 90 + 6, 14.6, 180), ('Engine2', a0 + 90 - 8, 14.4, 180), ('Scrap1', a0 + 90 + 14, 14.0, 90), ('MineCart0', a0 - 90 + 26, 14.4, 60), ('MineCart0', a0 + 90 + 32, 14.6, 120), ('Scrap0', a0 - 90 - 32, 14.6, 0), ('Smithing2', a0 + 90 - 28, 14.6, 40)))]
    [R.by('StreetLamp0', b, 15.6, 180, Paint='#e0a030') for b in (277 - 18, 277 + 18, a0 - 26 - 4, a0 + 26 + 4)]; R.by('PipePot0', 277 - 27, 15.2, 90, **cap(1)); R.by('PosterPost', 277 + 27, 14.8, Paint='#e0a030')
    R.lamp(*(lambda q: (q[0], 5, q[2]))(pt(277, 14)), WARM, 10, 1.2); R.lamp(*(lambda q: (q[0], 5, q[2]))(pt(a0, 14)), WARM, 10, 1.2); [R.lamp(*(lambda q: (q[0], 3, q[2]))(pt(b, 14)), LAMP, 8, 1.0) for b in (a0 - 90, a0 + 90)]
    [R.air('AirBit%d' % k, *(lambda q: (q[0], 2.2 + .4 * k, q[2]))(pt(277 + 9 * k - 9, 13.4)), 60 * k, 'Float', 1.3, Paint=PAINT[k], Neon='#60e0ff*1') for k in range(4)]; R.air('Tinman1', *(lambda q: (q[0], 0, q[2]))(pt(292, 13.6)), 100, 'Sweep', Paint='#e0a030')
    R.fill(clutter('works', 2), (-16, -16), (16, 16), ok=clear('Works', 1.1, .8), ways=[([c2(277, 16.8), c2(277, 11)], 3.0), ([c2(a0, 16.8), c2(a0, 11)], 3.0)] + [([c2(277 + d, 15.6) for d in range(-90, 91, 12)], .5)], gap=1.05, most=26, seed=25)


# ------------------------------------------------------------------ the glasshouse
def garden(L):
    R = on(L, 'Garden', Paint='#3f9a90', Fabric='#e8604c', Leaf='#48b098', Petal='#ff80c0')
    y = -.34; R.put('Pool0', -2.2, 2.0, 0, up=y, scale=(3.42, 1, 3.42), Bed='Spring', solid=0); [R.put('CogPad%d' % (k % 2), -2.2 + r * math.cos(a), 2.0 + r * math.sin(a), 50 * k, up=y + .01, scale=s, Glow='#fff0a0*1', solid=0) for k, (r, a, s) in enumerate(((1.4, .4, 1.0), (2.2, 1.6, 1.3), (1.0, 2.9, .9), (2.4, 3.8, 1.1), (1.7, 5.2, 1.2), (2.7, 5.9, .8)))]
    # the two caps you can climb to, and what stands on them
    for i, (x, z, h) in enumerate(((7.6, -6.6, 3.0), (1.0, -10.4, 5.4), (4.2, -10.2, 4.2))):
        R.put('CapStem%d' % i, x, z, 40 * i, up=h, solid=None, Cap=('#c84a80', '#7a4ab0', '#d08a30')[i], Glow=('#ffb0e0*1', '#c0a0ff*1', '#ffe080*1')[i]); L.box(R_(R, (x, h / 2 - .4, z)), (1.4, h - .8, 1.4), name='Trunk')
    R.put('Settle2', 8.4, -8.0, 330, up=3.0, Quilt='QuiltTeal', Paint='#e0a030'); R.put('CogTable0', 7.4, -6.6, 0, up=3.0, scale=.8); [R.put('Perch2', x, z, a, up=3.0, Fabric=CLOTH[k]) for k, (x, z, a) in enumerate(((5.2, -6.2, 80), (6.0, -4.6, 160)))]; [R.put('Perch2', 1.0 + 1.7 * math.sin(a), -10.4 + 1.7 * math.cos(a), math.degrees(a) + 180, up=5.4, Fabric=CLOTH[(k + 2) % 6], scale=1.2) for k, a in enumerate((2.4, 3.4, 4.4, 5.4))]; R.put('TableLamp1', 1.0, -10.4, 0, up=5.4, scale=1.6, Neon='#c0a0ff*1')
    [R.put(m, x, z, a, scale=s, solid=q, **cap(k)) for k, (m, x, z, a, s, q) in enumerate((('GiantCap0', -9.4, 7.2, 0, 1.15, .14), ('GiantCap1', -5.8, 10.6, 60, 1.1, .14), ('GiantCap0', 11.4, 6.0 + 1.6, 200, .82, .14), ('GiantCap2', 6.6, 9.8, 0, 1.0, .5), ('GiantCap3', -13.4, 1.0, 90, 1.2, .3), ('GiantCap1', -8.6, -7.6, 250, 1.25, .14), ('GiantCap2', -3.6, -8.2, 90, .8, .5), ('GiantCap3', 1.8, 13.4, 30, 1.2, .3), ('GiantCap3', 13.4, -4.4, 0, 1.0, .3)))]
    R.put('Settle0', -2.2, 7.0, 180, Quilt='QuiltMustard', Paint='#3f9a90'); R.put('Pew0', 2.6, 2.6, 270, Paint='#c84a3a'); R.put('Pew0', -7.0, 1.4, 90, Paint='#e0a030'); R.put('Hammock0', -11.6, -3.6, 70, Fabric='#7a8ae8'); R.put('Hammock1', 3.6, 6.6, 10, Paint='#c84a3a'); R.put('Tinman2', .6, -3.4, 300, Paint='#5a9a4a'); R.put('PipePot0', 9.2, 2.6, 80, **cap(2)); R.put('PipePot0', -6.4, -12.2, 160, **cap(4)); R.put('Vat2', -12.6, 6.0, 110, Glow='#a0ff90*1')
    r = np.random.default_rng(26); ok = lambda x, z: 1.0 < math.hypot(x, z) < 15.6 and math.hypot(x + 2.2, z - 2.0) > 3.9 and FLOORS['Garden'].patch(x, z)[2] == 'tgrass'
    n = 0
    while n < 70:                               # moss, fern, puffs, thick
        x, z = r.uniform(-16, 16, 2); w = [((16.0, 9.6), (10, 2)), ((10, 2), (2, -1)), ((2, -1), (-6, -4)), ((-6, -4), (-13.2, -13.4)), ((10.6, 1.6), (9.4, -3.7))]
        if ok(x, z) and min(_near(x, z, a, b) for a, b in w) > 1.3:
            m = ('Moss0', 'Moss1', 'Moss2', 'Moss3', 'Moss1')[n % 5]; R.put(m, x, z, r.uniform(0, 360), scale=r.uniform(.9, 1.7), solid=0, **cap(int(r.integers(5)))); n += 1
    R.fill(clutter('green', 2), (-16, -16), (16, 16), ok=ok, ways=[(list(q), 1.25) for q in w] + [([(-5.6, 5.0), (-2.2, 6.0), (1.6, 4.0)], .8)], gap=1.25, most=44, seed=26)
    [R.put('Dangle0', *(lambda q: (q[0], q[2]))(pt(b, 11.6)), b, up=9.6, solid=0, scale=1.3, Glow=GLOWCAP[k % 5][1]) for k, b in enumerate(range(10, 360, 40))]; [R.put('Pendant2', *c2(b, 7.0), up=11.4, loose=True, name='Sway', Glow='#c0ffe0*1', Neon='#80ffe0*1') for b in (30, 150, 270)]
    [R.air('LampJelly%d' % (k % 2), 8.5 * math.cos(k * .9), 4.4 + .9 * (k % 4), 8.5 * math.sin(k * .9), 50 * k, 'Drift', Glow=GLOWCAP[k % 5][1], Neon=('#80ffe0*1', '#ffa0e0*1')[k % 2], Neon2=('#ffe080*1', '#c0a0ff*1')[k % 2]) for k in range(9)]; [R.air('Clockwork3', 6 * math.cos(k * 1.7), 2.0 + .5 * k, 6 * math.sin(k * 1.7), 70 * k, 'Flutter', .8, Paint=PAINT[k % 6], Glass='#a0ffe0*0.9') for k in range(6)]; R.air('AirBit2', 6.2, 1.9, 7.6, 40, 'Pour', 1.3, Paint='#5a9a4a'); R.sparks(34, (-15, -15), (15, 15), (.8, 9), '#c0ffc0*1', 26); R.song(6, (-10, -10), (10, 10), (2, 7), 26, '#ffe0a0*1')
    [R.lamp(*(lambda q: (q[0], y, q[2]))(pt(b, r_)), c, w, s) for b, r_, y, c, w, s in ((0, 0, 5, '#a0ffe0', 13, 1.1), (300, 9, 3, '#80ffe0', 10, 1.1), (130, 9, 5, '#ffb0e0', 10, 1.1), (220, 9, 3, '#c0a0ff', 10, 1.0), (50, 11, 3, '#ffe0a0', 9, 1.0), (180, 11, 7.5, '#ffb0ff', 9, 1.0), (300, 2, .4, '#80ffff', 6, 1.0), (59, 16.6, 3.6, LAMP, 8, 1.1), (225, 16.6, 3.6, LAMP, 8, 1.1))]


def _near(x, z, a, b):
    a, b = np.array(a, float), np.array(b, float); d = b - a; t = np.clip(((x - a[0]) * d[0] + (z - a[1]) * d[1]) / (d @ d), 0, 1); return math.hypot(x - a[0] - d[0] * t, z - a[1] - d[1] * t)


# ------------------------------------------------------------------ the brawl pit, the practice yard, the forge
def pit(L):
    R = on(L, 'Pit', Paint='#c84a3a', Fabric='#ffd070', Neon='#40f0e0*1', Neon2='#ff50b0*1'); R.mark('duel', 0, 0); L.group = R.group
    [R.by('PitGear0', b, 11.0, Paint=p) for b, p in zip(range(0, 360, 45), PAINT * 2)]; R.by('PitGear2', 242.5, 15.2, scale=1.1); R.mark('sign', *c2(242.5, 15.1), 242.5, dy=3.75, text='The Brawl Pit', size=.5); R.by('PitGear1', 220, 13.4); R.by('PitGear1', 264, 13.4); R.mark('npc', *c2(256, 12.4), 76, key='D')
    for k, (h, r) in enumerate(((.45, 12.6), (.90, 14.3), (1.35, 15.9))):          # the stands: you sit on the steps themselves
        for b in np.arange(276 + 5 * k, 568, math.degrees(1.1 / r)):
            if all(abs(off(b, g)) > 7 for g in (304, 40, 128, 196)):
                R.mark('seat', *c2(b, r), b + 180, h=.02)
    [R.by('Perch2', b, (12.7, 14.4, 16.0)[k % 3], Fabric=CLOTH[k % 6]) for k, b in enumerate(range(286, 566, 23)) if all(abs(off(b, g)) > 9 for g in (304, 40, 128, 196))]; [R.by('StreetLamp0', b, 16.2, 180, Paint='#c84a3a') for b in (292, 338, 18, 62, 106, 152, 184)]; R.by('Vendor1', 230, 14.9, Fabric='#ffd070')
    [R.by('Tinman%d' % (k % 3), b, r, 180, Paint=PAINT[k % 6]) for k, (b, r) in enumerate(((286, 14.3), (322, 12.7), (350, 16.0), (12, 14.4), (28, 12.7), (74, 14.3), (90, 16.0), (112, 12.7), (142, 14.4), (164, 16.0), (180, 12.7)))]; [R.by(m, b, 15.9, 180, Paint=p, Fabric=f) for m, b, p, f in (('Speaker0', 316, '#4a3a70', '#ffd070'), ('Speaker0', 76, '#4a3a70', '#ffd070'), ('Stall0', 352, '#c84a3a', '#ffd070'), ('Vendor0', 134, '#3f9a90', '#ffd070'), ('Crate1', 168, '#4a70b0', '#ffd070'), ('Vendor0', 26, '#8a4a80', '#ffd070'))]; R.by('PosterPost', 278, 14.6, Paint='#c84a3a', Fabric='#ffd070')
    [R.put('Bulbs2', *c2(b, 7.6), b, up=6.6, solid=0) for b in (0, 60, 120, 180, 240, 300)]; [R.by('PipeArch1', b, 16.0, Paint='#c84a3a', Fabric='#ffd070', scale=(.62, .95, 1)) for b in (248.6,)]; R.sparks(14, (-12, -12), (12, 12), (2, 7), '#ff9060*1', 27)
    [R.lamp(*(lambda q: (q[0], y, q[2]))(pt(b, r)), c, 12, 1.2) for b, r, y, c in ((0, 0, 6, '#ffb080', ), (90, 12, 4, LAMP), (180, 12, 4, LAMP), (270, 12, 4, LAMP), (0, 12, 4, LAMP))]; L.mark('sparks', R_(R, (0, 1.5, 0)), 0, r=9, colour='#ffb070')


def yard(L):
    R = on(L, 'Yard', Paint='#3f9a90', Fabric='#ffd070'); R.mark('ring', 0, 0); h = heads('Yard')[0][0]; R.put('YardRing', 0, 0, h, solid=None, Paint='#3f9a90', Fabric='#ffd070', Glow='#90ffd0*1')
    [R.by('PitGear0', b, 10.5, Paint=PAINT[k % 6]) for k, b in enumerate(range(0, 360, 45)) if abs(off(b, h)) > 14]; [R.by(m, b, 10.3, Paint=p) for m, b, p in (('PitGear1', 68, '#c84a3a'), ('PitGear1', 158, '#e0a030'), ('Mannequin1', 112, '#4a70b0'), ('Mannequin0', 202, '#8a4a80'), ('Crate1', 248, '#c84a3a'), ('Pew1', 22, '#3f9a90'), ('Pew1', 292, '#3f9a90'))]
    R.fill(clutter('works', 5), (-12, -12), (12, 12), ok=lambda x, z: 9.3 < math.hypot(x, z) < 11.3 and abs(off(math.degrees(math.atan2(x, z)), h)) > 15, gap=.8, most=16, seed=44)
    R.by('PipeArch1', h, 11.0, Paint='#3f9a90', Fabric='#ffd070', scale=(.60, .95, 1)); R.mark('sign', *c2(h, 11.3), h, dy=5.2, text='Practice Yard', size=.40); [R.lamp(*(lambda q: (q[0], 3.4, q[2]))(pt(b, 9)), LAMP, 10, 1.1) for b in (45, 165, 285)]; R.sparks(8, (-9, -9), (9, 9), (1.6, 5), seed=28); L.mark('sparks', R_(R, (0, 1.5, 0)), 0, r=9, colour='#90ffd0')


def forge(L):
    R = on(L, 'Forge', Paint='#c84a3a', Fabric='#ffd070')
    R.put('BlastFurnace', 6.2, -11.6, 330, solid=None, Paint='#c84a3a', Brick='SootBrick', Glow='#ffb040*1'); a = math.radians(330)
    with R.here():
        with L.at((6.2, 0, -11.6), 330):
            L.box((0, 5, 0), (5.2, 10, 5.2)); L.box((0, 5, 0), (5.2, 10, 5.2), yaw=45); L.box((0, 1.4, 2.6), (2.7, 2.8, 1.2)); L.box((0, .3, 5.2), (1.6, .6, 3.6)); L.box((3.6, .7, 1.2), (1.6, 1.4, 2.0)); L.mark('fire', (0, .8, 3.0), 0, size=1.5); L.mark('steam', (0, 10.2, 0), 0, r=1.0)
    [R.put(m, x, z, q, Paint=p) for m, x, z, q, p in (('Smithing0', 7.4, -2.0, 250, '#c84a3a'), ('Smithing0', 9.6, .4, 230, '#c84a3a'), ('Smithing1', 11.6, -8.6, 300, '#e0a030'), ('Smithing2', 12.6, 3.0, 40, '#c84a3a'), ('Smithing2', 11.2, 5.4, 100, '#c84a3a'), ('Smithing3', 7.0, 5.0, 230, '#c84a3a'), ('Bench2', 6.0, 9.6, 200, '#4a70b0'), ('Engine0', 9.4, 9.4, 220, '#3f9a90'), ('MineCart0', 13.6, -1.4, 20, '#4a70b0'), ('Scrap1', -.4, -14.2, 10, '#c84a3a'), ('Scrap0', -4.8, -13.4, 0, '#c84a3a'), ('Engine2', -11.6, -9.2, 50, '#e0a030'))]
    R.lounge(-11.6, 3.6, 110, mat=3, sides=(1, 1), q=2); R.put('FireDrum', -8.8, 7.8, 0); R.mark('fire', -8.8, 7.8, 0, dy=.9, size=.8); [R.put('Perch0', -8.8 + 1.5 * math.sin(q), 7.8 + 1.5 * math.cos(q), 0, Paint=PAINT[k], Fabric=CLOTH[k]) for k, q in enumerate((.6, 2.0, 3.9, 5.2))]; R.put('Vendor0', -7.6, 12.4, 140, Paint='#c84a3a')
    b = heads('Forge')[1][0]; g = math.degrees(math.atan2(pt(203, 62.6)[0] + 15, pt(203, 62.6)[2] + 41.3)); [R.by('StreetLamp0', q, 15.4, 180, Paint='#c84a3a') for q in (95, 118, g + 16, g - 16, b + 12, b - 11, 20, 330 - 6)]; R.mark('sign', *c2(b, 16.4), b, dy=4.8, text='Down to the quay', size=.34); R.by('PipeArch0', b, 15.8, scale=(.78, .95, 1)); R.by('PipeArch0', 106, 15.8, scale=(.78, .95, 1))
    [R.air('AirBit1', x, y, z, q, 'Knit', 1.5) for x, y, z, q in ((7.3, 1.75, -2.0, 60), (9.5, 1.8, .4, 200))]; R.air('AirBit0', 6.2, 2.0, 8.8, 0, 'Paint', 1.3); R.air('Tinman2', 1.4, 0, -4.4, 160, 'Dance', Paint='#c84a3a'); R.sparks(18, (-2, -13), (13, 6), (1.4, 8), '#ff9040*1', 29); R.song(6, (-10, -10), (10, 4), (1.6, 6), 29); L.mark('sparks', R_(R, (3.0, 2.0, -6.0)), 0, r=5, colour='#ffa050')
    [R.lamp(*q) for q in ((-8, 3.4, 5, '#ffa060', 10, 1.2), (8, 3.4, 2, LAMP, 10, 1.2), (-8, 3.6, -8, WARM, 10, 1.0), (0, 4, -5, '#ffa050', 12, 1.3))]
    R.fill(clutter('works', 3), (-16, -16), (16, 16), ok=lambda x, z, f=clear('Forge', 1.1, .8): f(x, z) and math.hypot(x - 5, z + 10) > 5.4, ways=(([c2(106, 16.8), (4, -3.2), (-9, -4.4), c2(b, 16.8)], 1.9), ([(-6, -4.4), c2(g, 16.8)], 2.4), ([(-.7, -3.4), (-.7, 1.6)], 1.5), ([(-9, -4), (-9.4, 3)], 1.0)), gap=1.05, most=34, seed=29)


# ------------------------------------------------------------------ round the clock room; the quay; the springs
def library(L):
    R = on(L, 'Library', Paint='#4a70b0', Fabric='#e0a030')
    for i, (n, w) in enumerate((('Mill', 1), ('MillBack', 1))):
        x, z = 0, 11.85 * math.cos(math.pi / 16) + .62 + .08 * i; R.put('ClockHand%d' % i, x, z, 180, up=5.6, scale=1, loose=True, name=n, solid=0, Paint='#c84a3a')
    for k, b in enumerate(range(0, 360, 20)):
        if all(abs(off(b, h)) > 11 for h in (72, 288, 112.5, 292.5)):
            m = ('Pew0', 'PipePot0', 'StreetLamp1', 'PipePot2')[k % 4]; R.by(m, b, 13.0 if m == 'Pew0' else 13.9, 0 if m == 'Pew0' else 90, Paint=PAINT[k % 6], **(cap(k) if 'Pot' in m else {}))
    R.by('Periscope', 0, 13.6, 0, Paint='#c84a3a'); R.mark('sign', *c2(112.5, 12.15), 292.5, dy=4.5, text='The Clock Room', size=.36); R.mark('sign', *c2(292.5, 12.15), 112.5, dy=4.7, text='The Clock Room', size=.36); [R.lamp(*(lambda q: (q[0], 3.2, q[2]))(pt(b, 13.4)), LAMP, 7, 1.1) for b in (112, 292, 0, 200)]; R.lamp(0, 5.6, 14.6, WARM, 9, 1.4); R.sparks(8, (-13, -13), (13, 13), (2, 9), seed=30)


def quay(L):
    R = on(L, 'Quay', Paint='#3f9a90', Fabric='#e8604c'); w = -.42
    R.put('Pool1', 4.4, -.6, 0, up=w, Bed='Sludge', Glow='#60ffb0*1', solid=0); [R.put('CogPad%d' % (k % 2), 4.4 + r * math.cos(a), -.6 + r * math.sin(a), 40 * k, up=w + .01, scale=1.2, solid=0, Glow='#c0ffb0*1') for k, (r, a) in enumerate(((8.4, .5), (8.8, .9), (8.2, 3.6), (8.7, 4.0), (8.9, 5.3)))]
    R.put('GiantCap2', 4.4, -.6, 0, up=w - .2, scale=1.35, solid=.5, **cap(1)); R.put('GiantCap1', 5.3, .2, 40, up=w - .2, scale=.8, solid=.14, **cap(3)); [R.put('Moss%d' % (k % 4), 4.4 + 1.5 * math.cos(k), -.6 + 1.5 * math.sin(k), 60 * k, up=w - .05, scale=1.3, solid=0, Leaf='#48b098', Petal='#ffd080', **cap(k)) for k in range(6)]; R.put('Tinman1', 3.4, -1.8, 200, up=w + .02, Paint='#c84a3a')
    for k, a in enumerate((20, 140, 260)):      # tubs to paddle, each round its own loop
        q = pt(a, 5.0); L.group = R.group; L.mark('boat', R_(R, (4.4 + q[0], w + .03, -.6 + q[2])), a + 90, paint=PAINT[k], look=k % 2)
    # its edge: chains between bollards, floats, oars, a crane with a net of barrels
    for k in range(16):
        a = 360 * k / 16 + 8
        if math.hypot(4.4 + 10.3 * math.sin(math.radians(a)), -.6 + 10.3 * math.cos(math.radians(a))) < 17.2:
            R.put('Dockside0', 4.4 + 10.3 * math.sin(math.radians(a)), -.6 + 10.3 * math.cos(math.radians(a)), a + 90)
    with R.here():                              # (you step over the edge into a tub, not off it by accident)
        for k in range(20):
            a = math.radians(18 * k); p = (4.4 + 9.72 * math.sin(a), .28, -.6 + 9.72 * math.cos(a)); L.box(p, (3.1, .56, .22), yaw=18 * k, name='Rail') if k not in (12, 13, 14) else None
    R.put('QuayCrane', -7.4, 9.0, 330, solid=None, Paint='#e0a030'); L.box(R_(R, (-7.4, 1.4, 9.0)), (2.4, 2.8, 2.4), yaw=330); [R.put(m, x, z, a, Paint=p) for m, x, z, a, p in (('Dockside1', -9.4, -5.6, 90, '#c84a3a'), ('Dockside2', -11.0, 3.0, 90, '#c84a3a'), ('Dockside1', -3.4, 14.2, 160, '#4a70b0'), ('Crate1', -10.6, 7.0, 20, '#3f9a90'), ('Crate1', -11.8, -9.4, 60, '#c84a3a'), ('MineCart0', -13.4, 9.0, 10, '#e0a030'), ('Dockside2', 9.6, 13.0, 200, '#8a4a80'))]
    R.put('Stall3', -9.6, -1.6, 90, Paint='#3f9a90', Fabric='#50b8a8', **cap(1)); R.put('Stall0', -5.6, -14.0 + 1.0, 30, Paint='#c84a3a'); R.put('Settle0', -14.2, 4.4, 100, Quilt='QuiltTeal', Paint='#e0a030'); R.put('CogTable3', -12.6, 4.0, 0); R.put('Pew1', 4.0, 13.2, 180); R.put('Pew1', 12.4, 9.8, 230); R.put('Hammock1', .6, 12.6, 0, Paint='#4a70b0'); R.put('Tinman1', -6.8, 4.6, 80, Paint='#e0a030')
    h = heads('Quay')[0][0]; [R.by('StreetLamp%d' % (k % 2), b, 16.6, 180, Paint='#3f9a90') for k, b in enumerate((h - 12, h + 12, 255, 330, 0, 32, 300))]; R.by('PipeArch0', h, 16.6, scale=(.78, .95, 1)); R.mark('sign', *c2(h, 16.9), h, dy=4.85, text='The Springs', size=.36)
    G = Spot(L, 'CogQuay', HUB, lambda x, z: -20.0, 60, 60); [G.put(m, *c2(b, r), b + a, Paint=p, **k_) for m, b, r, a, p, k_ in (('StreetLamp1', 257.0, 62.0, 0, '#c84a3a', {}), ('Crate1', 254.0, 62.2, 30, '#3f9a90', {}), ('PipePot0', 283.0, 60.0, 90, '#c84a3a', cap(1)), ('Dockside1', 270.6, 62.0, 180, '#c84a3a', {}), ('Street/Barrel', 271.6, 62.2, 0, '#c84a3a', {}))]; L.lamp(tuple(pt(263.5, 60, -16.4)), '#70e0ff', 9, 1.1); L.lamp(tuple(pt(277, 60, -16.4)), LAMP, 9, 1.1)
    [R.air('Clockwork2', 4.4 + 7 * math.cos(k * 1.3), w - .35, -.6 + 7 * math.sin(k * 1.3), 80 * k, 'School', 1.0, Paint=PAINT[k % 6]) for k in range(7)]; [R.air('Clockwork0', 4.4 + 8 * math.cos(k * 1.9), 4.2 + .5 * k, -.6 + 8 * math.sin(k * 1.9), 60 * k, 'Post', Paint=PAINT[(k + 1) % 6]) for k in range(4)]; [R.air('LampJelly%d' % (k % 2), 4.4 + 5 * math.cos(k * 1.7), 3.4 + .6 * k, -.6 + 5 * math.sin(k * 1.7), 60 * k, 'Drift', Glow='#a0ffd0*1', Neon='#60ffb0*1', Neon2='#ffe080*1') for k in range(4)]; R.sparks(14, (-12, -12), (14, 14), (1.2, 6), '#90ffd0*1', 31); R.song(5, (-10, -10), (10, 10), (1.6, 6), 31)
    [R.lamp(*q) for q in ((4.4, 1.2, -.6, '#70ffb0', 13, 1.4), (-9, 3.4, 0, WARM, 10, 1.1), (-8, 3.4, 12, LAMP, 9, 1.0), (4, 3.4, 14, LAMP, 9, 1.0), (-6, 3.4, -13, LAMP, 9, 1.0))]
    R.fill(clutter('quay', 2), (-17, -17), (17, 17), ok=lambda x, z: math.hypot(x, z) < 16.9 and math.hypot(x - 4.4, z + .6) > 11.0, ways=(([c2(h, 17.8), (-8, -8), (-15, 0), (-9.5, 12)], 1.5), ([(-15, 0), (-17.6, 3)], 2.0), ([(-9.5, 12), (3, 16)], 1.0), ([(-6.6, 1), (-6.4, -5)], .9)), gap=1.05, most=36, seed=31); L.mark('mist', R_(R, (4.4, .1, -.6)), 0, r=8, colour='#a0ffd0')


def shore(L):
    y0 = SHORE; S = FLOORS['Shore']; R = Spot(L, 'Shore', ((0, y0 - 3.6, 0), 0), S, 60, 60, Paint='#3f9a90', Fabric='#ffd070', Leaf='#48b098', Petal='#ffd080')
    for k, (b, r, q) in enumerate(POOLS):
        x, z = c2(b, r); R.put('Pool0', x, z, 0, up=3.6 - .48, scale=(q * 1.0, 1, q * 1.0), solid=0, Bed='Spring'); L.group = 'Shore'; [L.mark('steam', (x + a, y0 - .3, z + c), 0, r=q * .5) for a, c in ((0, 0),)]; R.lamp(x, 3.6 + .6, z, '#80f0ff', q * 2.4, 1.2); [R.mark('seat', x + (q - .55) * math.sin(a), z + (q - .55) * math.cos(a), math.degrees(a) + 180, up=3.6 - .85, h=.42) for a in np.linspace(.3, math.tau + .3, int(q * 2.6) + 1)[:-1]]
        [R.air('CogPad%d' % (j % 2), x + q * .5 * math.cos(j * 2.1 + k), 3.6 - .47, z + q * .5 * math.sin(j * 2.1 + k), 60 * j, 'Drift', .8, Glow='#ffe090*1') for j in range(3)]
    [R.put(m, *c2(b, r), a, scale=s, **{**cap(k), **w}) for k, (m, b, r, a, s, w) in enumerate((('GiantCap1', 211, 60, 0, 1.3, {}), ('GiantCap3', 215, 56.4, 40, 1.4, {}), ('GiantCap2', 253, 59.4, 0, .9, {}), ('GiantCap3', 249, 58, 90, 1.2, {}), ('GiantCap0', 222.5, 61.6, 0, .9, {}), ('Moss1', 218, 58.6, 0, 1.6, {}), ('Moss0', 229, 52, 0, 1.6, {}), ('Moss3', 236, 50.5, 0, 1.6, {}), ('Moss2', 244, 58.4, 0, 1.7, {}), ('Moss1', 256, 56, 0, 1.5, {}), ('Moss0', 209, 52, 0, 1.5, {})))]
    [R.put('Vein0', *c2(b, r), a, up=3.6 + h, scale=s, solid=0, turn=(-90 + t, a, 0), Crystal='#ffcc50*0.8') for b, r, a, s, t, h in ((207, 57, 0, 1.4, 14, 0), (257, 50, 60, 1.2, -10, 0), (232, 44.6, 120, 1.1, 8, 0), (213.6, 47.0, 40, .9, 12, 0), (250.6, 48.6, 10, 1.0, -12, 0))]
    [R.put(m, *c2(b, r), a, Paint=p, Quilt=q) for m, b, r, a, p, q in (('Pew1', 239.4, 52.6, 60, '#3f9a90', 'QuiltTeal'), ('Hammock0', 238.4, 56.4, 150, '#c84a3a', 'QuiltTeal'), ('Hammock1', 212.6, 53.6, 120, '#4a70b0', 'QuiltTeal'), ('Pew0', 222.0, 45.2, 40, '#e0a030', 'QuiltTeal'), ('Pew0', 236.6, 44.8, 50, '#c84a3a', 'QuiltTeal'), ('Bar0', 225.6, 61.0, 226 + 180, '#3f9a90', 'QuiltTeal'), ('Vendor0', 223.2, 61.8, 224 + 180, '#c84a3a', 'QuiltTeal'), ('Tinman0', 223.0, 59.4, 100, '#3f9a90', 'QuiltTeal'), ('Rail0', 238.9, 60.8, 150, '#8a4a80', 'QuiltTeal'))]; R.put('Perch1', *c2(226.4, 59.3), 226, Paint='#c84a3a'); R.put('Perch1', *c2(224.8, 59.3), 225, Paint='#e0a030')
    P_ = [c2(b, r) for b, r, _ in POOLS]; R.fill(clutter('green', 3), (-58, -52), (-20, -10), ok=lambda x, z: S.y(x, z) is not None and all(math.hypot(x - a, z - c) > q + .5 for (a, c), (_, _, q) in zip(P_, POOLS)), ways=(([c2(232.7, 61.5), c2(232.7, 52)], 4.2), ([c2(244.5, 57.5), c2(232.7, 55.5), c2(232.7, 61.5)], 2.6), ([c2(232.7, 56), c2(222, 48.5), c2(212, 50)], 1.5), ([c2(238, 54), c2(243, 47.4)], 1.4), ([c2(232.7, 56), c2(218, 57)], 1.2)), gap=1.15, most=60, seed=32)
    [R.put('StreetLamp%d' % (k % 3), *c2(b, r), b, Paint='#3f9a90', Neon='#80f0ff*1') for k, (b, r) in enumerate(((245.5, 58.0), (236.6, 61.4), (228.8, 61.4), (240.6, 52.4), (221.6, 52.6), (216, 44.6), (252, 46.4)))]
    [R.air('LampJelly%d' % (k % 2), *(lambda q: (q[0], 3.6 + 3.4 + .7 * (k % 3), q[2]))(pt(212 + 9 * k, 50 + 3 * (k % 3))), 50 * k, 'Drift', Glow='#a0f0ff*1') for k in range(6)]; R.sparks(18, (-54, -50), (-24, -14), (4.6, 9), '#ffe0a0*1', 32); R.song(10, (-50, -46), (-22, -14), (4.4, 9), 32)
    [R.lamp(*(lambda q: (q[0], y, q[2]))(pt(b, r)), c, 11, 1.2) for b, r, y, c in ((232.7, 59, 7.2, LAMP), (213, 58, 6.8, '#a0ffe0'), (251, 56, 6.8, '#a0ffe0'), (222, 50, 6.4, WARM), (240, 48, 6.4, WARM))]; L.mark('mist', tuple(pt(228, 52, y0 + .2)), 0, r=12, colour='#c0f0ff')


# ------------------------------------------------------------------ the top of the town
def crown(L):
    R = on(L, 'Crown', Paint='#e0a030', Fabric='#e8604c')
    x, z = c2(100, 13.2); [R.by('Settle0', 100 + d, 14.2, Quilt=q, Paint=p) for d, q, p in ((-9.5, 'QuiltPlum', '#c84a3a'), (9.5, 'QuiltTeal', '#4a70b0'))]; R.by('CogTable3', 100, 12.7)
    x, z = c2(160, 13.2); R.put('FireDrum', x, z, 0); R.mark('fire', x, z, 0, dy=.9, size=1.0); [R.put('Pew1', x + 1.9 * math.sin(a), z + 1.9 * math.cos(a), math.degrees(a) + 180, scale=.9) for a in np.radians((70, 160, 250))]; R.mark('marsh', *c2(150.5, 11.9), 0)
    x, z = c2(290, 13.2); R.put('SteamTub', x, z, 290 + 180, solid=None, Paint='#3f9a90', Glow='#80e8ff*1'); L.group = R.group; L.mark('steam', R_(R, (x, .6, z)), 0, r=.8)
    [R.by('Settle1', 340 + d, 14.0, Quilt=QUILTS[k], Paint=PAINT[k]) for k, d in enumerate((-12, 12))]; R.by('CogTable2', 340, 13.0); R.by('Perch0', 340, 14.3, Paint='#c84a3a'); R.by('Perch0', 335, 11.9, 0, Paint='#4a70b0')
    [R.by('Periscope', b, 15.9, 0, Paint=p) for b, p in ((30, '#c84a3a'), (62, '#3f9a90'), (128, '#4a70b0'), (190, '#8a4a80'), (208, '#c84a3a'), (270, '#e0a030'), (316, '#5a9a4a'))]; [R.by('StreetLamp%d' % (k % 3), b, 10.4, 0, Paint=PAINT[k]) for k, b in enumerate((22, 68, 128, 188, 262, 316))]; [R.by('PipePot%d' % (k % 3), b, r, 90, Paint=PAINT[k % 6], **cap(k)) for k, (b, r) in enumerate(((20, 15.4), (67, 15.4), (131, 13.4), (188, 14.0), (212, 14.8), (243, 15.2), (268, 13.2), (314, 13.0), (358, 14.8)))]
    [R.mark('sign', *c2(b, r), b, dy=y, text=t, size=.34) for b, r, y, t in ((75, 16.5, 4.6, 'Private rooms'), (255, 16.5, 4.6, 'Private rooms'), (12, 16.5, 4.6, 'Airships'), (227, 16.5, 4.6, 'The Clock Room'))]; [R.by('PipeArch0', b, 16.2, scale=(.78, .95, 1)) for b in (75, 255, 12, 227)]; [R.put('Bulbs2', *c2(b, 9.2), b, up=5.6, solid=0) for b in range(0, 360, 60)]
    [R.air('Clockwork%d' % (k % 2), 13 * math.cos(k * 1.2), 6.0 + .6 * k, 13 * math.sin(k * 1.2), 60 * k, 'Flock', Paint=PAINT[k % 6], Fabric='#6a4a7a') for k in range(5)]; R.air('Tinman0', *(lambda q: (q[0], 0, q[2]))(pt(115, 9)), 200, 'Dance', Paint='#e0a030'); R.sparks(14, (-14, -14), (14, 14), (1.6, 7), seed=33); R.song(8, (-13, -13), (13, 13), (2, 8), 33)
    [R.lamp(*(lambda q: (q[0], y, q[2]))(pt(b, r)), c, 9, 1.1) for b, r, y, c in ((100, 13, 2.4, WARM), (160, 13, 1.6, '#ff9040'), (290, 13, 1.6, '#80e8ff'), (340, 13, 2.4, WARM), (45, 10.6, 3.4, LAMP), (225, 11, 3.6, WARM))]
    R.fill(clutter('town', 3), (-16, -16), (16, 16), ok=lambda x, z: 7.6 < math.hypot(x, z) < 15.6 and abs(FLOORS['Crown'].y(x, z)) < .01, ways=[([c2(b, 16.6), c2(b, 8)], 1.5) for b in (75, 255, 12, 227)] + [([c2(b, 8.6) for b in range(0, 361, 15)], .8), ([c2(34, 12), c2(34, 9)], 1.0), ([c2(90, 8), c2(90, 7)], 1.4)], gap=1.0, most=30, seed=33)


def dock(L):
    R = on(L, 'Dock', Paint='#e0a030', Fabric='#e8604c'); x, z, y, *_ = COGS['Dock']
    L.group = 'Airship'; L.put('Bigdig/Airship', (x - 13.1, y + .02, z + 2.6), 0, solid=True, Paint='#c84a3a', Fabric='#f0dcb0', Glass='#ffe0a0*0.9', Neon2='#ff50b0*1'); L.put('Bigdig/Jetty', (x - 9.35, y + .02, z + 1.2), 270, solid=True, scale=(1, 1, 1.35)); [L.mark('seat', (x - 13.1 + q * .9, y, z + 2.6 + d), -90 * q, h=.42) for q in (-1, 1) for d in (-2.6, -1.4, .4, 1.6)]; [L.lamp((x - 13.1, y + 2.2, z + d), LAMP, 7, 1.0) for d in (-1.2, 4)]
    R.mark('balloon', 9.4 + 1.55, -1.0, 270, dy=.05, name='The Second Opinion')          # (the little one, on the other side: the game flies it)
    R.put('Vendor2', -4.4, -4.4, 40, Paint='#c84a3a', Fabric='#ffd070'); R.put('Pew0', 5.2, 4.8, 220, Paint='#3f9a90'); R.put('Settle0', -3.4, 5.4, 150, Quilt='QuiltPlum', Paint='#4a70b0'); R.put('Archrock/Luggage0', 2.6, -6.2, 40); R.put('Archrock/Luggage1', 4.6, -4.8, 110); R.put('Crate1', -6.0, 2.8, 20, Paint='#3f9a90'); R.put('Periscope', 7.4, -4.4, 90, Paint='#c84a3a'); [R.by('StreetLamp1', b, 8.6) for b in (34, 60, 160, 226, 300, 340)]; R.put('PipePot0', -1.0, 7.6, 0, **cap(2)); R.put('PosterPost', 3.0, .6 + 3.2, 0, Paint='#c84a3a')
    h = heads('Dock')[1][0]; R.by('PipeArch0', h, 8.9, scale=(.78, .95, 1), solid=0); R.mark('sign', *c2(h, 8.6), h, dy=4.85, text='Highroller Heights', size=.32); R.lamp(0, 4.6, 0, WARM, 12, 1.2); R.sparks(5, (-7, -7), (7, 7), seed=34); R.air('Tinman2', .4, 0, -4.4, 200, 'Dance', Paint='#4a70b0')
    R.fill(clutter('town', 0), (-8.6, -8.6), (8.6, 8.6), ok=lambda x, z: math.hypot(x, z) < 8.3, ways=(([(-2, -9.2), (0, 0), (2, 9.2)], 1.5), ([(0, 0), (-9, 1.2)], 1.2), ([(0, 0), (9, -1)], 1.2)), gap=1.0, most=12, seed=34)


def stoop(L):
    R = on(L, 'Stoop', Paint='#e0a030', Fabric='#e8604c'); [R.by('StreetLamp0', b, 4.35, 180, Paint='#e0a030') for b in (99.5, 279.5)]; [R.by('PipePot2', b, 4.3, Paint=p, **cap(k)) for k, (b, p) in enumerate(((132, '#c84a3a'), (247, '#3f9a90')))]; R.lamp(0, 4.2, 0, '#c0a0ff', 9, 1.1); R.sparks(4, (-4, -4), (4, 4), (1.4, 4), '#d0a0ff*1', 36)          # (a dungeon's sigil lies in the middle: keep it clear)


def nest(L):
    R = on(L, 'Nest', Paint='#c84a3a', Fabric='#ffd070', Neon2='#ff5080*1'); R.put('NestTop', 0, 0, 15, solid=None, Paint='#4a70b0', Fabric='#c84a3a')
    [L.box(R_(R, (7.4 * math.sin(a), 1.8, 7.4 * math.cos(a))), (.3, 3.6, .3)) for a in np.arange(12) * math.tau / 12 + math.radians(15)]
    for k, b in enumerate((90, 135, 180, 225, 270, 315, 0)):
        R.by(('Settle1', 'Perch2', 'TubSeat')[k % 3], b, 6.6, Quilt=QUILTS[k % 5], Paint=PAINT[k % 6], Fabric=CLOTH[k % 6]); k % 2 == 0 and R.by('Periscope', b + 21, 7.3, 0, Paint=PAINT[(k + 2) % 6]); k % 3 == 1 and R.by('CogTable0', b, 5.6, scale=.7)
    [R.mat(*c2(b, 6.0), 1 if k % 2 else 3, 0, .9, Paint=CLOTH[k], Fabric=PAINT[k]) for k, b in enumerate((112, 202, 292))]; R.mark('fireworks', *c2(338, 6.2), 338); R.by('Engine0', 338, 6.4, scale=.42, Paint='#e0a030'); [R.lamp(*(lambda q: (q[0], 2.9, q[2]))(pt(b, 6.4)), LAMP, 8, 1.1) for b in (30, 120, 210, 300)]; R.sparks(8, (-7, -7), (7, 7), (1.4, 3), '#ffd0a0*1', 35)


# ------------------------------------------------------------------ the rim
ADVERTS = ('GEARWRIGHT’S\nif it’s loose, tighten it', 'FUSE & FIZZ\nnow with fewer explosions', 'THE GILDED RIVET\nthe lift is resting', 'SPARKWICK WANDS\npoint the other end')


def rimwalk(L):
    for n, k in enumerate(HOUSES):              # a doorstep each, and something to look at out of the window at the back
        b = 10 * k; L.group = 'House%02d' % n
        R = Spot(L, L.group, (tuple(pt(b, WALK[1] + .3, RIM)), b), None, 5.4, 9)
        R.put('Doorstep', 2.75, -.34, 0, solid=.8, Paint=PAINTS[(n * 3 + 1) % 7], **cap(n)); R.mark('seat', 2.15, -.72, 180, h=.50); m, w = (('PipePot2', cap(n + 1)), ('Perch3', dict(Fabric=CLOTH[n % 6])), ('Crate0', {}), ('Street/Jar0', dict(Pot='#b87840')), ('Tinman1', dict(Paint=PAINT[n % 6])), ('PipePot1', cap(n + 3)))[n % 6]; R.put(m, -5.0, -1.05, 30 * n, scale=.85, Paint=w.pop('Paint', PAINT[(n + 2) % 6]), **w)
        n % 2 == 0 and R.put('Bulbs1', -.4, -4.2, 90, up=4.3, scale=(.80, 1, 1), solid=0); n % 5 == 2 and R.put('Washing%d' % (n % 2), 5.6, -4.3, 90, up=4.0, scale=(.9, 1, 1), solid=0, Paint=PAINT[n % 6], Fabric=CLOTH[n % 6])
        r = np.random.default_rng(n)            # behind: the shelf the houses stand on, before it drops away
        [R.put(('Moss0', 'Moss1', 'Moss2', 'Moss3')[(n + j) % 4], x, z, 60 * j, solid=0, scale=1.3, up=-.12, Leaf='#48b098', Petal='#ff80c0', **cap(n + j)) for j, (x, z) in enumerate(((-3.6, 10.6), (3.4, 10.9), (.4, 11.6)))]; R.put('GiantCap3' if n % 3 else 'GiantCap1', (-1) ** n * 4.6, 11.4 if n % 3 else 13.0, 50 * n, up=-.15, solid=0, scale=.8, **cap(n)); n % 2 and R.put('Vein0', (-1) ** n * -2.2, 12.0, 0, up=-.1, solid=0, turn=(-80, 40 * n, 0), scale=.9, Crystal='#ffcc50*0.8'); L.group = R.group; R.lamp(0, 1.6, 11.0, ('#80ffe0', '#ffb0e0', '#ffe0a0', '#c0a0ff')[n % 4], 6, 1.2)
    W = Spot(L, 'WalkBits', HUB, lambda x, z: RIM, 70, 70)
    for k in range(36):                         # along the railing
        b = 10 * k + 5; g = 'Walk%02d' % (round((b - 5) / 30) % 12); W.group = g
        if any(abs(math.radians(off(b, q))) * 60 < w for q, w in ((75, 4.0), (255, 4.0), (262, 3.4), (270.5, 3.4), (45, 3.6))):
            continue
        x, z = c2(b, 61.35); m = ('PipePot0', 'Pew1', 'Periscope', 'PipePot0', 'Pew0', 'PosterPost')[k % 6]; W.put(m, x, z, b if m == 'PipePot0' else b + 180, Paint=PAINT[k % 6], Fabric=CLOTH[k % 6], **(cap(k) if 'Pot' in m else {}))
        if k % 9 == 4:                          # a stall every so often
            W.put('Stall%d' % (k // 9 % 4), *c2(b + 4.6, 61.9), b + 4.6, Paint=PAINT[(k + 1) % 6], Fabric=CLOTH[(k + 3) % 6], **(cap(k) if k // 9 % 4 == 3 else {}))
    for n in range(18):                         # and down the middle of it
        b = 20 * n + 10; W.group = 'Walk%02d' % (round(b / 30) % 12)
        if any(abs(math.radians(off(b, q))) * 63.6 < w for q, w in ((75, 5), (255, 5), (266, 7), (30, 6), (120, 6), (210, 6), (300, 6))):
            continue
        x, z = c2(b, 63.75); a = math.radians(b); i = n % 5; k_ = dict(Paint=PAINT[n % 6], Fabric=CLOTH[(n + 2) % 6]); along = lambda u, v=0: (x + u * math.cos(a) + v * math.sin(a), z - u * math.sin(a) + v * math.cos(a))
        if i == 0:                              # a cap in a pot, a bench either side of it
            W.put('PipePot1', x, z, b, scale=1.75, **k_, **cap(n)); [W.put('Pew0', *along(q * 1.9), b + 90 * q, **k_) for q in (-1, 1)]
        elif i == 1:                            # somewhere to eat
            W.diner(x, z, 3, 2 - n % 2, 30 * n, q=n); W.put('StreetLamp2', *along(1.9), b, Neon=('#40f0e0*1', '#ff80c0*1')[n % 2], Paint=PAINT[n % 6])
        elif i == 2:
            W.put('Stall%d' % (n % 4), x, z, b + (180 if n % 2 else 0), **k_, **(cap(n) if n % 4 == 3 else {})); W.put('Crate1', *along(2.1, .2), 30 * n, scale=.85, Paint=PAINT[(n + 1) % 6]); W.put('Street/Barrel', *along(-1.9, -.1), 0)
        elif i == 3:                            # something somebody's mending
            W.put(('Engine0', 'MineCart0', 'Engine2')[n % 3], x, z, b + 90, scale=.9, **k_); W.put('Smithing2', *along(1.8), b, scale=.9, **k_); W.put('Scrap2', *along(-1.7, .2), 40 * n)
        else:
            W.put('GiantCap3', x, z, 40 * n, scale=1.1, **cap(n)); W.put('PipePot2', *along(1.7), 0, **k_, **cap(n + 1)); W.put('Perch3', *along(-1.6, .3), 0, **k_); W.put('Perch3', *along(-1.3, -.8), 70, **k_)
    for j, k in enumerate(YARDS):               # the derrick's feet: what's leant against them, and a board behind to sell you something
        b = 10 * k; g = 'Yard%d' % j; L.group = g; Y = Spot(L, g, (tuple(pt(b, 68, RIM)), b), None, 7, 8, Paint=PAINT[j])
        Y.put('Billboard%d' % j, 0, 6.0, 0, solid=.98, Paint=('#c84a3a', '#5a9a4a', '#a83a48', '#4a70b0')[j]); [Y.put('RimGap%d' % ((j + i) % 4), q * 5.75, 5.6, 0, solid=.95, Roof=('Copper', 'Patch')[i]) for i, q in enumerate((-1, 1))]; [Y.put(m, x, z, a, Paint=PAINT[(j + i) % 6], **w) for i, (m, x, z, a, w) in enumerate((('Scrap1', -4.0, 4.6 - .4, 12, {}), ('Crate1', 5.6, 3.4, 30, {}), ('Engine%d' % (j % 3), -5.6, .8, 60, {}), ('Scrap0', 5.7, 0, 0, {}), ('StreetLamp1', -4.9, -3.0, 0, {}), ('StreetLamp1', 4.9, -3.0, 0, {})))]
        with Y.here():
            says(L, ADVERTS[j], (0, 4.1, 5.78), 0, .62); L.lamp((0, 4.6, 4.0), LAMP, 9, 1.4); L.box((0, 1.5, 6.3), (15.5, 7, .5), name='Edge'); [L.lamp((q * 4.9, 3.2, -3.0), LAMP, 8, 1.1) for q in (-1, 1)]
    for b in (75, 255):                         # where the bridges from the crown come in
        W.group = 'Walk%02d' % (round(b / 30) % 12); W.put('PipeArch2', *c2(b, 60.4), b, solid=0, Paint='#c84a3a', scale=(.86, .95, 1)); x, z = c2(b, 60.1); q, t = c2(b, 60.7); L.group = W.group; says(L, 'Private rooms', (x, RIM + 4.04, z), b, .34); says(L, 'The crown', (q, RIM + 4.04, t), b + 180, .34); L.lamp(tuple(pt(b, 61.6, RIM + 3.4)), LAMP, 8, 1.2)
    for k in range(12):                         # light along the street, and what flies about over it
        L.group = 'Walk%02d' % k; [L.lamp(tuple(pt(30 * k + d, 60.6, RIM + 2.7)), LAMP, 8, 1.0) for d in (-10, 0, 10)]
        W.group = 'Walk%02d' % k; x, z = c2(30 * k + 7, 63.6); W.air(('Clockwork0', 'ToyBalloon0', 'Clockwork1', 'LampJelly1')[k % 4], x, RIM + 5.4, z, 50 * k, ('Post', 'Drift', 'Flock', 'Drift')[k % 4], Paint=PAINT[k % 6], Fabric='#7a4a8a', Glow='#ffe0a0*1'); x, z = c2(30 * k - 8, 64.4); k % 3 == 0 and W.air('Tinman%d' % (k // 3 % 3), x, RIM, z, 30 * k + 90, 'Dance', Paint=PAINT[(k + 1) % 6]); [W.air('Starfall/Firefly', *(lambda q: (q[0], RIM + 2.0 + .7 * j, q[2]))(pt(30 * k + 5 * j - 9, 63 + 1.2 * (j % 3))), 70 * j, 'Flutter', .6, Glow='#ffd070*1') for j in range(4)]


# ------------------------------------------------------------------ the shaft's walls, and the air between
def _free(b, y, h, half, taken):
    """Can something 'half' metres to either side and h high stand on the wall there?"""
    if busy(b, y - 1, y + h, half) or (292 - 8 < b < 338 + 8 and y + h > 3 and y < 47) or y + h > 51 or any(abs(math.radians(off(b, q))) * 62 < half + w + .8 and y < y1 + .6 and y + h > y0 - .6 for q, w, y0, y1 in taken):
        return False
    for n, (x, z, cy, R, _) in COGS.items():    # clear of a cog's edge, what stands on it, and its stays
        d = min(math.hypot(q[0] - x, q[2] - z) for q in (pt(b, r) for r in (59, 61.5))) - R
        if d < 2.2 + half * .4 and y < cy + 9 and y + h > cy - 4.2:
            return False
        if n in STAYED and any(abs(math.radians(off(b, math.degrees(math.atan2(x, z)) + e))) * 62 < half + 2.2 and y < cy + 1 and y + h > cy - 13.5 for e in (-17, 17)):
            return False
    for n, (gy, poly) in GALLERIES.items():
        b0, b1 = dict(Arrive=(237, 302), Quay=(250, 286))[n]
        if b0 - 3 < b < b1 + 3 and y < gy + 6.5 and y + h > gy - 5.5:
            return False
    return not (198 < b < 264 and y < -21)


def walls(L):
    r = np.random.default_rng(44); taken = []

    def seat(n, h, half, lo, hi, put, tries=1400, gap=0):
        k = 0
        for _ in range(tries):
            if k >= n:
                break
            b, y = r.uniform(0, 360), r.uniform(lo, hi)
            if _free(b, y, h, half, taken):
                taken.append((b, half, y, y + h)); L.group = 'Walls%d' % (int(b // 60)); put(k, b, y); k += 1
        return k
    at = lambda b, y, o=.3: (tuple(pt(b, min(wall_r(b, y + d) for d in (0, 1.2, 2.4)) + o, y)), b + 180)

    def big(k, b, y):                           # wheels that turn, on their axles
        i = k % 2; p, a = at(b, y + (4.9, 3.2)[i], .15); L.put('Bigdig/WallAxle', p, a, Paint=PAINTS[k % 7]); L.put('Bigdig/WallCog%d' % i, p, a, loose=True, name=('Mill', 'MillBack')[k % 2], Paint=PAINTS[(k + 2) % 7])
        q, a = at(b + (5.6, 4.2)[i], y + (9.4, 6.2)[i], .15); L.put('Bigdig/WallCog1', q, a, loose=True, name=('MillBack', 'Mill')[k % 2], scale=.55, Paint=PAINTS[(k + 3) % 7])
    seat(6, 10.0, 6.0, -26, 40, big)

    def fan(k, b, y):
        p, a = at(b, y + 3.4, -.1); L.put('Bigdig/FanHouse', p, a, Paint=PAINTS[(k * 2 + 1) % 7]); L.put('Bigdig/FanBlades', p, a, loose=True, name='Wheel'); L.lamp(tuple(pt(b, 59.6, y + 3.4)), LAMP, 8, .9)
    seat(5, 6.8, 3.6, -20, 42, fan)

    def spout(k, b, y):                         # gold out of a pipe, all the way down
        p, a = at(b, y + 1.7, .2); L.put('Bigdig/Spout', p, a, Paint=PAINTS[(k * 3) % 7]); e = pt(b, math.hypot(p[0], p[2]) - 2.35, y + 1.0); n = max(1, math.ceil((e[1] - LAKE) / 9.8))
        for j in range(n):
            L.put('Bigdig/GoldFall', (e[0], e[1] - (e[1] - LAKE) * j / n, e[2]), a, scale=(1, (e[1] - LAKE) / n / 10 + .01, 1), Water='Lava')
        L.lamp((e[0], e[1] - 2, e[2]), GOLD, 11, 1.4); L.lamp((e[0], LAKE + 2, e[2]), GOLD, 11, 1.4); L.mark('sparks', (e[0], LAKE + 1.0, e[2]), 0, r=2.5, colour='#ffd060')
    k = 0
    for _ in range(900):                        # (they need the whole drop below them clear)
        b, y = r.uniform(0, 360), r.uniform(2, 42)
        if k < 4 and _free(b, y, 3.4, 1.8, taken) and all(_free(b, q, 3.4, 1.4, taken) for q in np.arange(LAKE + 2, y, 3.0)):
            taken.append((b, 2.0, LAKE, y + 3.4)); L.group = 'Walls%d' % int(b // 60); spout(k, b, y); k += 1

    def pipes(k, b, y):
        i = (0, 2, 1)[k % 3]; p, a = at(b, y + (0, 3.4, 2.4)[i], .2); L.put('Bigdig/WallPipes%d' % i, p, a, Paint=PAINTS[(k * 2) % 7], Fabric=PAINTS[(k * 2 + 3) % 7]); i == 2 and L.lamp(tuple(pt(b, 59, y + 5)), LAMP, 7, 1.0)
    seat(8, 12.2, 1.8, -26, 38, pipes); seat(9, 7.0, 4.8, -26, 42, lambda k, b, y: pipes(k * 3 + 1 + (k % 2), b, y))

    def home(k, b, y):                          # somebody's house, a lamp on in every one of them
        i = int(r.integers(6)); p, a = at(b, y + 3.2, .35); L.put('Bigdig/WallNest%d' % i, p, a, Wall=('EnamelTeal', 'RivetWarm', 'EnamelMustard', 'EnamelRed', 'EnamelCream', 'EnamelPlum', 'Patch', 'EnamelBlue')[int(r.integers(8))], Paper=('EnamelCream', 'EnamelPlum', 'SootBrick')[k % 3], Roof=('Copper', 'Patch', 'RivetCool')[int(r.integers(3))], Paint=PAINTS[int(r.integers(7))], Fabric=CLOTH[int(r.integers(6))], Deck='Boards')
        L.lamp(tuple(pt(b, 58.6, y + 5.0)), ('#ffc070', '#ffb050', '#ffd890')[k % 3], 8, 1.1)
    n = seat(58, 7.4, 2.4, -26, 43, home, 5000)
    seat(46, 2.4, 1.3, -27, 47, lambda k, b, y: L.put('Bigdig/Vein%d' % (0, 3, 2, 1)[k % 4], *at(b, y + 1.2, -.05), scale=r.uniform(1.0, 1.9), Crystal=('#ffcc50*0.8', '#ffb040*0.8', '#ffe090*0.8')[k % 3]), 3000)
    seat(26, 3.0, 1.7, -22, 49, lambda k, b, y: L.put('Bigdig/Dangle%d' % (k % 3), *at(b, y + 2.9, .1), scale=1.2, Leaf=('#48b098', '#6a9a50')[k % 2], Glow=GLOWCAP[k % 5][1]), 3000)
    # the bucket chain: gold up out of the lake to the works
    b = 90.0 - 6; L.group = 'Buckets'; c = pt(84.0, 57.4); q = 84.0 + 180; [L.put('Bigdig/ChainWheel', (c[0], y, c[2]), q) for y in (-30.2, -2.0)]; L.put('Bigdig/ChainRun', (c[0], -30.1, c[2]), q)
    [L.put('Bigdig/Bucket', (c[0], -30.0, c[2]), q, loose=True, name='Bucket', Paint=PAINTS[k % 7]) for k in range(9)]


def air(L):
    """What drifts about in the shaft itself: lamps that got away, notes the gold's singing, fish that jump out of it."""
    r = np.random.default_rng(45); n = 0

    def open_(x, y, z, m):
        d = math.hypot(x, z)
        if d < 7 or d > 55 or d > 52 and y > 44 or any(math.hypot(x - a, z - b) < R + m and -5 < y - h < dict(Hotel=31, Library=27, Garden=20).get(n, 16) for n, (a, b, h, R, _) in COGS.items()) or abs(d - 55) < 3 and 46 < y < 53 or abs(x) < 12 + m and z > 39 - m and -7 < y < 19:          # (nor in the picture house)
            return False
        for a, b, p, q, w in WAYS:              # (and off the bridges)
            p, q = np.array(p), np.array(q); t = np.clip(((np.array([x, y, z]) - p) @ (q - p)) / ((q - p) @ (q - p)), 0, 1); c = p + (q - p) * t
            if math.hypot(x - c[0], z - c[2]) < 3.4 and -3 < y - c[1] < 5:
                return False
        return all(math.hypot(x - pt(b, q)[0], z - pt(b, q)[2]) > 3.4 for l in LIFTS.values() for b, q, *_ in l)
    while n < 26:
        x, z = r.uniform(-54, 54, 2); y = r.uniform(-22, 52)
        if open_(x, y, z, 3.5):
            L.group = 'Air'; L.put('Bigdig/LampJelly0', (x, y, z), r.uniform(0, 360), r.uniform(1.0, 2.2), loose=True, name='Cloud', Glow=('#ffe0a0*1', '#a0f0ff*1', '#ffb0e0*1', '#c0ffb0*1')[n % 4], Neon=('#ffb050*1', '#60e0ff*1', '#ff70c0*1', '#80ff90*1')[n % 4], Neon2='#ffffff*0.8'); n += 1
    n = 0
    while n < 70:
        x, z = r.uniform(-54, 54, 2); y = LAKE + 2 + 60 * r.random() ** 1.7
        if open_(x, y, z, 1.5):
            L.group = 'Air'; L.put('Bigdig/SongNote%d' % (n % 3), (x, y, z), r.uniform(0, 360), r.uniform(1.6, 3.2), loose=True, name='Flutter', Glow=('#ffd060*1', '#ffb040*1', '#ffe8a0*1')[n % 3]); n += 1
    for k in range(9):
        b, q = r.uniform(0, 360), r.uniform(16, 52); p = pt(b, q, LAKE); L.group = 'Air'; L.put('Bigdig/Clockwork2', tuple(p), r.uniform(0, 360), 2.6, loose=True, name='Leap', Paint=PAINTS[k % 7])
    for k in range(5):
        p = pt(72 * k + 20, 30 + 5 * (k % 3), (-24, 12, 30, -16, 40)[k]); L.group = 'Air'; L.put('Bigdig/Clockwork1', tuple(p), 40 * k, 2.0, loose=True, name='Loop', Fabric='#7a4a8a')
    [L.mark('sparks', (x, y, z), 0, r=q, colour=c) for x, y, z, q, c in ((0, LAKE + 4, 0, 40, '#ffd060'), (0, 0, 0, 24, '#ffd890'), (0, 46, 0, 18, '#ffe0a0'))]; L.mark('steam', (0, LAKE + 1, 14), 0, r=6)


def orbs(L):
    for k, (n, b, r) in enumerate((('Arrive', 200, 7), ('Square', 58, 13), ('Square', 238, 13), ('Neon', 140, 9), ('Garden', 80, 8), ('Pit', 230, 12), ('Forge', 270, 9), ('Quay', 230, 14), ('Crown', 140, 9), ('Library', 200, 13.4), ('Works', 285, 13), ('Yard', 330, 10))):
        x, z, y, *_ = COGS[n]; q = pt(b, r); L.group = 'Orbs'; L.mark('orb', (x + q[0], y + .05, z + q[2]), 0, mana=k % 2)


HILLS = (dict(Wall='RivetWarm', Wall2='SootBrick', Roof='Copper', Copper='Patch', Glow='#ffd070*1', Neon='#40f0e0*1', Neon2='#ff50b0*1', Paint='#c84a3a'), dict(Wall='EnamelTeal', Wall2='SootBrick', Roof='RivetCool', Copper='Copper', Glow='#ffd070*1', Neon='#70ff70*1', Neon2='#ff9040*1', Paint='#e0a030'),
         dict(Wall='EnamelPlum', Wall2='RivetWarm', Roof='Copper', Copper='RivetCool', Glow='#ffd070*1', Neon='#40f0e0*1', Neon2='#ff9040*1', Paint='#3f9a90'), dict(Wall='EnamelMustard', Wall2='SootBrick', Roof='Patch', Copper='Copper', Glow='#ffd070*1', Neon='#70ff70*1', Neon2='#ff50b0*1', Paint='#4a70b0'))


def foothills(L):
    """The lower city climbing the mountain's outside, under the windows of the rooms on the rim: two rows of hills of shacks on its slopes, and more of them hanging on beneath the lip.
    (Out in the chasm the game carries on with them: WizardsVRCSceneBuilder.LowerCity.cs.)"""
    r = np.random.default_rng(88); n = 0; taken = []; free = lambda b, q, half: all(abs(math.radians(off(b, g))) * q > half + 13 for _, g, _ in GATES)
    wear = lambda k: dict(HILLS[k % 4], Rock='Rock3', Plate='Patch', Under='Patch', Plate2='RivetCool', Brick='SootBrick', Deck='Boards')
    for row, (q, m, s) in enumerate(((131, 18, .98), (107, 16, .78))):
        for j in range(m):
            b = 360 * (j + .5 * row) / m + r.uniform(-3, 3)
            if not free(b, q, 23 * s):
                continue
            foot = min(ground(b + e, q + 19 * s) for e in (-6, 0, 6)) - 1.5; tall = r.uniform(1.10, 1.34) if row == 0 else (ground(b, q) + r.uniform(5, 13) - foot) / 54; kind = (n * 5 + row) % 6; L.group = 'Far%d' % int(b % 360 // 60)
            L.put('Chasm/Heap%d' % kind, tuple(pt(b, q, foot)), b + (180 if n % 3 else 0) + r.uniform(-30, 30), scale=(s, tall, s), **{**wear(n), **(dict(Neon='#70ff70*1') if kind == 4 else {})})
            for e, h, c, w in ((-9, 26, LAMP, 1.2), (9, 41, WARM, 1.1), (0, 60, ('#ffb050', '#80ffa0', '#ff90c0')[n % 3], 1.3)):
                L.lamp(tuple(pt(b + e, q - (0 if h == 60 else 4), foot + h * tall)), c, 24, w)
            n += 1; taken.append((b, 21 * s, foot + 58 * tall))
    j = 0
    for y0, m in ((36, 26), (24, 24), (10, 22), (-5, 20)):          # what hangs on between them, up where it's too steep for anything else
        for a in range(m):
            b = 360 * (a + (y0 % 4) / 4) / m + r.uniform(-4, 4); y = y0 + r.uniform(-3, 3); P = slope(b); q = float(np.interp(-y, [-h for _, h in P], [a_ for a_, _ in P])); s = r.uniform(.70, .90); j += 1
            if any(abs(math.radians(off(b, g))) * q < 21 and top + 16 > y - 8 for _, g, top in GATES) or any(abs(math.radians(off(b, h))) * q < w + 8 * s and y - 8 < top for h, w, top in taken):
                continue
            L.group = 'Far%d' % int(b % 360 // 60); L.put('Chasm/Cling%d' % (j * 3 % 4), tuple(pt(b, q - .4, y)), b, s, **wear(j + 1)); L.lamp(tuple(pt(b, q + 7, y + 6)), LAMP, 12, 1.2)


def light(L):
    """The hour is whatever the gold says it is: it lights everything from below. A cool breath of the cavern comes down from above; nothing has a shadow to speak of but every lamp's lit."""
    L.say('sun', '0,-89'); L.say('peoplesun', '35,52'); L.say('sunlight', '#ffa840*0.95'); L.say('fill', '40,70'); L.say('filllight', '#8c86d0*0.40'); L.say('sky', '#8478a8'); L.say('horizon', '#9a7078'); L.say('ground', '#c07a40'); L.say('bounce', '#ff9a40*0.30'); L.say('warm', '1.05,0.98,0.90')


OUT = [arrive, square, hotel, neon, works, garden, pit, yard, forge, library, quay, shore, crown, dock, stoop, nest, rimwalk, walls, foothills, air, orbs]


def outdoors(L, only=None):
    light(L); structure(L)
    for f in OUT:
        if only is None or f.__name__ in only:
            f(L)
