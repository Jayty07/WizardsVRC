"""Calloway's Drill Fortress, what stands about in it (family Fort): stores along the walls, light masts, machines and tents out in the yard, what's laid in its floor, and the stone in its sigil. See props_fort.py."""
import math

import numpy as np

from props import prop
from props_bigdig import lining
from props_fort import F, TAU, bulkhead, cog, crate, drum, flood, gauge, horn, mats, stud, wheelv
from props_fort2 import tyre
from props_town import quad
from psxkit.sculpt import bend, lerp, vec


@prop(F, 48, n=6)
def Stores(s, i):
    """Against a wall, up to 3.6 across and 1.9 deep: 0 crates, a lantern on them; 1 a sandbag nest and its crank gun; 2 fuel drums and a pump; 3 shells in a rack; 4 lockers, a greatcoat, boots, a mess tin; 5 a bench with a vice, and a lamp over it. Glow, Cloth."""
    mats(s); r = np.random.default_rng(90 + i)
    if i == 0:
        crate(s, (-.8, 0, 0), 1.35, a=6); crate(s, (.75, 0, .1), 1.2, a=-9); crate(s, (-.35, 1.15, .02), 1.0, a=20); crate(s, (1.75, 0, .35), .75, a=30); s.box((.75, 1.09, .1), (.7, .10, .5), 'cloth', rot=(0, 14, 0)); s.rings([s.ring((.8, y, .15), w, w, 7) for w, y in ((.16, 1.14), (.16, 1.18))], 'dark', crease=30); s.rings([s.ring((.8, y, .15), w, w, 7) for w, y in ((.13, 1.18), (.15, 1.34), (.12, 1.48))], 'glow', cap0=False, crease=50); s.rings([s.ring((.8, y, .15), w, w, 7) for w, y in ((.18, 1.48), (.06, 1.6))], 'dark', crease=30); [s.box((-.35 + .3 * k, 2.02, .1), (.22, .08, .5), 'brass') for k in range(3)]
    elif i == 1:
        for j in range(4):
            for k in range(8 - j):
                a = math.pi * (.06 + .88 * (k + .5 * (j % 2)) / (7.4)); s.blob((1.55 * math.cos(a), .19 + .34 * j, -.35 + 1.35 * math.sin(a)), (.42, .21, .26), 'sack', n=6, k=4) if j < 3 else (s.blob((1.55 * math.cos(a), .19 + .34 * j, -.35 + 1.35 * math.sin(a)), (.42, .21, .26), 'sack', n=6, k=4) if k in (0, 1, 5) else None)
        s.tube([(0, 0, .1), (0, 1.35, .2)], .09, 'dark', n=5); [s.tube([(0, .9, .2), (dx, 0, dz)], .05, 'dark', n=4) for dx, dz in ((-.6, -.3), (.6, -.3), (0, .7))]
        with s.at((0, 1.55, .25), (-6, 8, 0)):
            s.rings([[(q * math.cos(a), q * math.sin(a), z) for a in np.arange(8) * TAU / 8] for q, z in ((.20, -.4), (.24, .3), (.24, .5))], 'brass', crease=30); [s.tube([(.13 * math.cos(a), .13 * math.sin(a), .4), (.13 * math.cos(a), .13 * math.sin(a), 1.7)], .045, 'gun', n=5) for a in np.arange(6) * TAU / 6]; [s.rings([[(.21 * math.cos(a), .21 * math.sin(a), z + e) for a in np.arange(8) * TAU / 8] for e in (-.04, .04)], 'dark', crease=30) for z in (.95, 1.65)]; s.tube([(.24, 0, -.2), (.42, 0, -.2), (.42, .18, -.2), (.52, .18, -.2)], .03, 'dark', n=4); s.box((0, .42, .1), (.16, .5, .3), 'dark')
        crate(s, (-.95, 0, -.45), .7, a=10)
    elif i == 2:
        [drum(s, p, .40, 1.15, m, rot) for p, m, rot in (((-1.3, 0, -.1), 'red', (0, 0, 0)), ((-.45, 0, .15), 'gun', (0, 0, 0)), ((-.95, 0, .75), 'red', (0, 0, 0)), ((-.9, 1.16, .1), 'red', (0, 0, 0)))]; drum(s, (1.6, .40, -.35), .40, 1.15, 'gun', (90, 25, 0)); s.box((.65, .75, 0), (.6, 1.5, .5), 'red'); s.box((.65, 1.62, 0), (.75, .24, .62), 'dark'); gauge(s, (.65, 1.15, .22), .18); s.rings([[(.65 + .24 * math.cos(a), 1.95 + .24 * math.sin(a), z) for a in np.arange(9) * TAU / 9] for z in (-.12, .12)], 'glow', crease=30); s.tube(bend([(.35, 1.3, .1), (.1, .9, .5), (.35, .25, .7), (.95, .30, .6), (1.0, .9, .25)], 6), .05, 'void', n=5)
    elif i == 3:
        [s.box((q * 1.6, 1.0, 0), (.14, 2.0, 1.0), 'dark') for q in (-1, 1)]; [s.box((0, y, 0), (3.2, .10, 1.0), 'steel') for y in (.25, 1.25)]
        for y in (.30, 1.30):
            for k in range(6):
                x = -1.3 + .52 * k; (k == 3 and y > 1) or s.rings([s.ring((x, y + h, .05), w, w, 7) for w, h in ((.19, 0), (.19, .55), (.15, .70), (.02, 1.0 if y < 1 else 1.15))], 'brass' if (k + int(y)) % 3 else 'red', crease=40)
        s.box((0, 2.15, .30), (2.4, .34, .06), 'hazard'); [s.box((-.8 + .4 * k, 2.15, .34), (.22, .10, .02), 'void', rot=(0, 0, 45)) for k in range(5)]
        with s.at((1.0, .20, .95), (0, 20, 90)):
            s.rings([s.ring((0, h, 0), w, w, 7) for w, h in ((.19, -.6), (.19, 0), (.15, .15), (.02, .5))], 'brass', crease=40)
    elif i == 4:
        for k in range(4):
            x = -1.35 + .74 * k; s.box((x, 1.1, -.15), (.70, 2.2, .62), ('gun', 'dark')[k % 2]); [s.box((x, 1.8 + .1 * j, .17), (.36, .04, .03), 'void') for j in range(3)]; s.box((x + .24, 1.1, .18), (.06, .16, .05), 'brass')
        s.mesh(np.array([(1.35, 2.0, .05), (1.95, 2.0, .05), (2.05, .75, .18), (1.65, .65, .26), (1.25, .75, .18)]), [(0, 4, 3, 2, 1)], 'cloth', orient=False); s.box((1.65, 2.05, 0), (.8, .08, .10), 'dark'); s.tube([(1.3, 1.95, .1), (1.15, 1.2, .2)], .10, 'cloth', n=5); s.tube([(2.0, 1.95, .1), (2.12, 1.2, .2)], .10, 'cloth', n=5); [s.box((1.45 + .3 * k, .18, .5), (.18, .34, .34), 'void') for k in range(2)]; s.blob((-.6, 2.33, 0), (.28, .20, .30), 'gun', n=8, k=4); s.spike((-.6, 2.45, 0), (-.6, 2.85, 0), .05, 'brass', n=5, steps=2); s.box((.2, .22, .75), (1.5, .10, .42), 'plank'); [s.box((.2 + q * .6, .10, .75), (.10, .2, .38), 'dark') for q in (-1, 1)]; s.rings([s.ring((.1, y, .75), w, w, 8) for w, y in ((.13, .28), (.15, .40))], 'steel', cap1='grit', crease=30)
    else:
        s.box((0, .92, 0), (3.0, .14, .95), 'plank'); [s.box((q * 1.3, .43, z), (.16, .86, .16), 'dark') for q in (-1, 1) for z in (-.35, .35)]; s.box((0, .30, 0), (2.6, .08, .8), 'wood'); s.box((-1.0, 1.12, .22), (.34, .28, .5), 'gun'); s.box((-1.0, 1.32, .38), (.42, .20, .14), 'steel'); s.tube([(-1.22, 1.12, .52), (-.78, 1.12, .52)], .03, 'brass', n=4); s.box((0, 1.95, -.42), (2.9, 1.3, .08), 'dark'); [s.box((-1.1 + .36 * k, 1.95 + .1 * math.sin(k * 3), -.35), (.09, .7 - .1 * (k % 3), .05), ('steel', 'brass', 'red')[k % 3], rot=(0, 0, 4 * math.sin(k * 5))) for k in range(5)]; cog(s, (.95, 2.0, -.38), .34, .08, 9); cog(s, (1.2, 1.02, .1), .22, .10, 8, 'steel', rot=(-90, 0, 0)); s.tube([(.3, 2.9, -.4), (.3, 2.9, .2)], .04, 'dark', n=4); s.rings([s.ring((.3, y, .2), w, w, 8) for w, y in ((.10, 2.9), (.34, 2.62))], 'red', cap0=False, cap1=False, crease=30); s.blob((.3, 2.62, .2), (.14, .12, .14), 'glow', n=7, k=4); [crate(s, (.8, .34, 0), .5)]


@prop(F, 48)
def Mast(s):
    """A light for the yard, 11.6 m: a lattice on a concrete foot, a crow's nest, four floodlights looking every way and a red lamp on top. 1.9 across at the foot. Flood, Lamp."""
    mats(s); s.rings([[(a * w, y, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, .95), (.5, .95), (.62, .80))], 'grit', cap0=False, crease=20); s.rings([[(a * w, y, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.12, .965), (.34, .965))], 'hazard', cap0=False, cap1=False, crease=20); W = lambda y: lerp(.62, .26, y / 10)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        s.tube([(a * W(0), .5, b * W(0)), (a * W(10), 10.2, b * W(10))], .075, 'steel', n=4); c, d = -b, a
        [s.tube([(a * W(y), y, b * W(y)), (c * W(y + 1.55), y + 1.55, d * W(y + 1.55))], .035, 'dark', n=3) for y in np.arange(.7, 9.4, 1.6)]
    s.rings([s.ring((0, y, 0), w, w, 8) for w, y in ((.5, 9.9), (1.0, 10.1), (1.0, 10.22))], 'dark', crease=20)
    for k in range(4):
        flood(s, (1.0 * math.sin(TAU * k / 4), 10.75, 1.0 * math.cos(TAU * k / 4)), (30, 90 * k, 0), .40)
    s.tube([(0, 10.2, 0), (0, 11.6, 0)], .06, 'dark', n=4); s.blob((0, 11.7, 0), .20, 'lamp', n=7, k=4); [s.box((0, .9 + .45 * k, W(k * .45) + .04), (.42, .05, .05), 'brass') for k in range(19)]


@prop(F, 64)
def Beetle(s):
    """A beetle: what the Dominion sends in when talking has failed. 6.4 long, 4.6 wide, 4 high; six legs, a shell of plate over a boiler, a horn that's a gun. Facing +z. @Plate; Glow, Lamp."""
    mats(s); S = lambda f, z0: [(f * 1.95 * math.cos(a), 1.35 + f * 2.1 * math.sin(a), z0) for a in np.linspace(0, math.pi, 9)]
    for q in (-1, 1):                           # the shell, in two halves, a little open
        s.rings([[(q * (.10 + f * 2.0 * math.sin(a)), 1.45 + f * 1.95 * math.cos(a), z) for a in np.linspace(0, math.pi * .56, 6)] + [(q * .10, 1.45 + f * .2, z)] for f, z in ((.45, -2.9), (.85, -2.2), (1.0, -.8), (1.0, .5), (.84, 1.3))][::q], 'tplate', crease=28); s.rings([[(q * (.10 + 2.06 * math.sin(a)), 1.45 + 2.01 * math.cos(a), z) for a in np.linspace(0, math.pi * .56, 6)] + [(q * .10, 1.45, z)] for z in (-.35, .0)][::q], 'red', crease=28)
        for k, z in enumerate((-1.7, -.2, 1.2)):  # legs
            s.tube([(q * 1.5, 1.35, z), (q * 2.5, 2.15, z + .3 * (k - 1)), (q * 2.95, 1.0, z + .7 * (k - 1)), (q * 3.05, .10, z + .9 * (k - 1))], [.24, .22, .17, .13], 'steel', n=6); s.blob((q * 2.5, 2.15, z + .3 * (k - 1)), .28, 'brass', n=7, k=4); s.rings([s.ring((q * 3.05, y, z + .9 * (k - 1)), w, w, 7) for w, y in ((.36, 0), (.36, .12), (.18, .22))], 'dark', crease=30)
        s.rings([[(q * .72 + w * math.cos(a), 2.2 + w * math.sin(a), z) for a in np.arange(8) * TAU / 8] for w, z in ((.30, 2.3), (.30, 2.62), (.20, 2.68))], 'dark', cap0=False, cap1='lamp', crease=30); s.tube(bend([(q * .55, 1.2, 2.6), (q * 1.05, 1.0, 3.3), (q * .75, .95, 3.9)], 3), [.20, .17, .12, .02], 'brass', n=5); s.tube([(q * .55, 2.6, -2.3), (q * .62, 3.5, -2.8)], [.20, .24], 'cu', n=7, cap1='void')
    s.rings([[(1.55 * w * math.cos(a), 1.35 + .75 * w * math.sin(a), z) for a in np.arange(10) * TAU / 10] for w, z in ((.7, -2.7), (1, -1.6), (1, 1.0), (.8, 1.6))], 'dark', crease=28); s.rings([[(w * math.cos(a), 1.75 + h * math.sin(a), z) for a in np.arange(10) * TAU / 10] for z, w, h in ((1.0, 1.30, 1.10), (2.0, 1.25, .95), (2.7, .85, .65), (2.95, .5, .4))], 'steel', cap0=False, crease=28); [s.box((0, 1.35 + .16 * k, 2.98 - .02 * k), (.7, .06, .06), 'glow') for k in range(3)]
    s.tube([(0, 2.5, 1.7), (0, 3.2, 2.9), (0, 4.1, 3.9)], [.42, .32, .24], 'gun', n=8, cap1='void'); s.rings([[tuple(vec(0, 4.1, 3.9) + vec(0, .67, .74) * d + vec(w * math.cos(a), -w * .74 * math.sin(a), w * .67 * math.sin(a))) for a in np.arange(8) * TAU / 8] for d, w in ((-.4, .32), (.15, .32), (.15, .22))], 'brass', cap1='void', crease=30); cog(s, (0, 3.35, .55), .5, .1, 9, rot=(-90, 0, 0)); s.box((0, 3.44, -.9), (.9, .16, .9), 'dark'); wheelv(s, (0, 3.56, -.9), .28, 'red', (-90, 0, 0))


@prop(F, 64)
def Crane(s):
    """The yard's crane, 10.6 high on a foot 4.4 across: a turning cabin, a jib out 5 m to +z, a crate in its sling that nobody's put down (its foot 4.4 up). Glow, Lamp."""
    mats(s); s.rings([s.ring((0, y, 0), w, w, 12) for w, y in ((2.2, 0), (2.2, .35), (1.9, .45), (1.5, .5), (1.5, 1.0))], 'dark', cap0=False, crease=20); s.rings([s.ring((0, y, 0), w, w, 12) for w, y in ((2.215, .08), (2.215, .28))], 'hazard', cap0=False, cap1=False, crease=30); s.rings([s.ring((0, y, 0), w, w, 9) for w, y in ((.9, 1.0), (.7, 1.3), (.7, 2.4))], 'steel', cap0=False, crease=30)
    s.box((0, 2.55, -.3), (2.6, .30, 3.6), 'dark'); s.rings([[(x, y, z) for x, y in ((-1.1, 2.7), (1.1, 2.7), (1.1, 4.5), (.8, 4.9), (-.8, 4.9), (-1.1, 4.5))] for z in (-1.2, .9)], 'red', crease=20); [s.box((q * 1.11, 3.9, 0), (.05, .8, 1.2), 'glow') for q in (-1, 1)]; s.box((0, 3.95, .92), (1.5, .8, .05), 'glow'); s.box((0, 3.3, -1.8), (2.0, 1.3, .9), 'grit'); s.tube([(.7, 4.8, -.8), (.7, 6.0, -.8)], .16, 'dark', n=7, cap1='void')
    T = vec(0, 10.0, 5.2); [s.tube([(q * .8, 2.9, .9), T + vec(q * .15, 0, 0)], .12, 'steel', n=4) for q in (-1, 1)]; [s.tube([lerp(vec(-.8, 2.9, .9), T, t), lerp(vec(.8, 2.9, .9), T, t + .11)], .05, 'dark', n=3) for t in np.arange(0, .9, .22)]; [s.tube([lerp(vec(.8, 2.9, .9), T, t + .11), lerp(vec(-.8, 2.9, .9), T, t + .22)], .05, 'dark', n=3) for t in np.arange(0, .8, .22)]; [s.tube([T, (q * .6, 6.6, -1.2), (q * .6, 4.6, -1.9)], .04, 'rail', n=3) for q in (-1, 1)]; [s.tube([(q * .8, 4.9, -.9), (q * .6, 6.6, -1.2)], .09, 'steel', n=4) for q in (-1, 1)]
    s.ringtube(tuple(T + vec(0, .1, .1)), .42, .10, 'brass', n=10, k=4, rot=(0, 90, 0)); s.blob(tuple(T + vec(0, .65, 0)), .16, 'lamp', n=6, k=4); s.tube([T + vec(0, 0, .5), (0, 7.2, 5.7)], .035, 'dark', n=3); s.box((0, 7.0, 5.7), (.3, .5, .2), 'red'); s.tube(bend([(0, 6.75, 5.7), (0, 6.4, 5.7), (.2, 6.3, 5.7), (.24, 6.5, 5.7)], 3), .05, 'brass', n=4); [s.tube([(0, 6.45, 5.7), (a * .7, 5.6, 5.7 + b * .7)], .03, 'sack', n=3) for a in (-1, 1) for b in (-1, 1)]; crate(s, (0, 4.4, 5.7), 1.4, 1.2, 1.4, 12)


@prop(F, 64)
def Kettle(s):
    """The boiler that feeds the wall guns: a brass-bound pot 7 high on legs, a ladder, a gallery, safety valves, pipes that go into the ground. 4.6 across. @Plate; Glow, Lamp."""
    mats(s); [s.tube([(1.7 * math.cos(a), 0, 1.7 * math.sin(a)), (1.3 * math.cos(a), 1.7, 1.3 * math.sin(a))], .20, 'dark', n=6) for a in np.arange(5) * TAU / 5 + .3]; s.rings([s.ring((0, y, 0), w, w, 12) for w, y in ((.5, .9), (1.4, 1.3), (1.75, 2.0), (1.80, 4.6), (1.55, 5.5), (.95, 6.1), (.35, 6.3))], 'tplate', crease=30); [s.rings([s.ring((0, y + e, 0), 1.86, 1.86, 12) for e in (-.13, .13)], 'brass', cap0=False, cap1=False, crease=30) for y in (2.2, 3.3, 4.5)]
    s.rings([[(w * math.cos(a), 1.95 + w * math.sin(a), z) for a in np.arange(9) * TAU / 9] for w, z in ((.62, 1.6), (.62, 2.05), (.50, 2.1))], 'dark', cap0=False, cap1='glow', crease=30); [s.box((x, 1.95, 2.12), (.07, 1.0, .05), 'dark') for x in (-.25, 0, .25)]; gauge(s, (0, 3.6, 1.84), .40, 150); [gauge(s, (q * .75, 3.3, 1.66), .22, 40) for q in (-1, 1)]
    s.rings([s.ring((0, y, 0), w, w, 12) for w, y in ((1.8, 4.95), (2.3, 5.0), (2.3, 5.1), (1.7, 5.1))], 'dark', cap0=False, cap1=False, crease=20); [s.tube([(2.25 * math.cos(a), 5.1, 2.25 * math.sin(a)), (2.25 * math.cos(a), 6.0, 2.25 * math.sin(a))], .04, 'steel', n=3) for a in np.arange(12) * TAU / 12]; s.ringtube((0, 6.0, 0), 2.25, .04, 'steel', n=12, k=3, rot=(90, 0, 0)); [s.rings([s.ring((q * .5, y, 0), w, w, 7) for w, y in ((.16, 6.0), (.16, 6.7), (.30, 6.8), (.30, 6.95), (.1, 7.1))], 'brass', crease=30) for q in (-1, 1)]
    for a in (.9, 2.6, 4.2):
        c, q = math.cos(a), math.sin(a); s.tube(bend([(1.7 * c, 3.8, 1.7 * q), (2.35 * c, 3.8, 2.35 * q), (2.45 * c, 3.2, 2.45 * q), (2.45 * c, -.05, 2.45 * q)], 5), .22, 'cu', n=7); s.rings([s.ring((2.45 * c, y, 2.45 * q), w, w, 8) for w, y in ((.42, 0), (.42, .12))], 'dark', crease=30)
        with s.at((2.45 * c, 2.2, 2.45 * q), (0, 90 - math.degrees(a), 0)):
            wheelv(s, (0, 0, .45), .30)
    [s.tube([(q * .25 - 1.3, 0, 2.3), (q * .25 - 1.0, 5.1, 2.05)], .045, 'steel', n=3) for q in (-1, 1)]; [s.box((-1.3 + .06 * k, .4 + .5 * k, 2.29 - .025 * k), (.5, .05, .05), 'steel') for k in range(10)]; s.blob((0, 6.45, 0), .20, 'lamp', n=7, k=4)


@prop(F, 64)
def Lastspike(s):
    """The last spike of the Iron Line, gold, as long as a wagon, waiting on its cradle under a hammer that swings from an A of beams. 6 across, 6.4 high. Glow, Cloth."""
    mats(s); s.paint('gold', 'metal', __import__('psxkit.paint', fromlist=['C']).C(1.0, .78, .30)); [s.box((x, .35, 0), (.5, .7, 1.7), 'wood') for x in (-1.6, 1.4)]; [s.box((x, .80, q * .62), (.5, .5, .34), 'wood', rot=(q * 20, 0, 0)) for x in (-1.6, 1.4) for q in (-1, 1)]; s.box((-.1, .10, 0), (4.6, .2, 2.2), 'plank')
    s.rings([[(x, 1.15 + a * h, b * w) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for x, h, w in ((-2.9, .03, .03), (-2.2, .30, .30), (1.7, .36, .36), (1.75, .62, .62), (2.1, .66, .62), (2.35, .50, .46))], 'gold', crease=20); [s.belt((x, 1.15, 0), .01, .01, .1, .01, 'dark', n=4) for x in ()]; [s.box((x, 1.15, 0), (.12, .80, .80), 'cloth') for x in (-1.0, .6)]
    [s.tube([(q * 0 + 3.4, 0, q * 1.9), (3.4, 6.0, 0)], .20, 'steel', n=6) for q in (-1, 1)]; [s.tube([(-.6, 0, q * 1.9), (-.6, 6.0, 0)], .16, 'steel', n=6) for q in (-1, 1)]; s.tube([(-.9, 6.0, 0), (3.8, 6.0, 0)], .20, 'dark', n=7); s.tube([(3.4, 5.9, 0), (4.1, 3.1, 0)], .10, 'wood', n=5); s.rings([[(4.1 + x, 2.75 + .55 * math.sin(a), .55 * math.cos(a)) for a in np.arange(9) * TAU / 9] for x in (-.55, -.45, .5, .62)], 'gun', crease=30); s.tube([(3.4, 5.5, 0), (3.4, 6.3, 0)], .3, 'brass', n=7); cog(s, (1.4, 6.0, .2), .5, .1, 9)
    for q in (-1, 1):
        s.tube([(-2.6, 0, q * 1.5), (-2.6, 1.5, q * 1.5)], .06, 'dark', n=5); s.rings([s.ring((-2.6, y, q * 1.5), w, w, 7) for w, y in ((.18, 1.5), (.20, 1.72), (.10, 1.9))], 'glow', cap0='dark', crease=40)


@prop(F, 48)
def Belltent(s):
    """Where the garrison sleeps: a round tent, 4.8 across, 3.8 high, its flap tied back on a stove's light, rifles leaning in a stack, a pennant. Facing +z. Cloth, Glow."""
    mats(s); n = 12; P = lambda k, w, y: (w * math.sin(TAU * k / n), y, w * math.cos(TAU * k / n))
    for k in range(n):
        if k in (0, 11):
            continue
        sag = .10 if k % 2 else 0; quad(s, P(k, 2.3, 0), P(k + 1, 2.3, 0), P(k + 1, 2.2, .85), P(k, 2.2, .85), 'cloth'); quad(s, P(k, 2.32, .8), P(k + 1, 2.32, .8), P(k + 1, 1.1, 2.05 - (.10 if (k + 1) % 2 else 0)), P(k, 1.1, 2.05 - sag), 'cloth'); s.mesh(np.array([P(k, 1.1, 2.05 - sag), P(k + 1, 1.1, 2.05 - (.10 if (k + 1) % 2 else 0)), (0, 3.5, 0)]), [(0, 1, 2)], 'cloth', orient=False)
    [s.mesh(np.array([P(k, 2.32, .8) if k else P(0, 2.32, 1.3), P(k + 1, 2.32, .8) if k else P(1, 2.32, .8), (0, 3.5, 0)]), [(0, 1, 2)], 'cloth', orient=False) for k in (0,)]; s.mesh(np.array([P(11, 2.32, .8), P(12, 2.32, 1.3), (0, 3.5, 0)]), [(0, 1, 2)], 'cloth', orient=False)
    lining(s, [[P(k + 1, w, y) for k in range(11)] for w, y in ((2.2, 0), (2.05, .82), (.92, 2.0), (.05, 3.3))], 'sack', lambda c: (0, .8, 0)); quad(s, (-2.0, .02, 2.0), (2.0, .02, 2.0), (2.0, .02, -2.0), (-2.0, .02, -2.0), 'sack'); s.tube([(0, 0, 0), (0, 4.3, 0)], .07, 'wood', n=5); s.rings([s.ring((-.7, y, -.5), w, w, 8) for w, y in ((.34, 0), (.42, .5), (.30, .8))], 'dark', crease=30); s.box((-.62, .42, -.12), (.32, .26, .08), 'glow'); s.box((.9, .2, -.4), (.8, .34, 1.7), 'plank'); s.box((.9, .42, -.4), (.75, .14, 1.6), 'sack')
    for e, o in ((0, 1), (-.02, -1)):
        s.mesh(np.array([(0, 4.3, e), (1.0, 4.05, .1 + e), (0, 3.8, e)]), [(0, 2, 1) if o > 0 else (0, 1, 2)], 'cloth', orient=False)
    [s.tube([P(k, 1.9, 1.35), P(k, 3.0, 0)], .025, 'sack', n=3) for k in range(1, n, 2)]; [s.tube([(-1.5 + .28 * math.cos(a), 0, 2.4 + .28 * math.sin(a)), (-1.5 - .05 * math.cos(a), 1.5, 2.4 - .05 * math.sin(a))], [.05, .03], 'wood', n=4) for a in np.arange(4) * TAU / 4]


# ------------------------------------------------------------------ let into the floor: nothing over 7 cm
@prop(F, 48, n=3, ground=None)
def Strip(s, i):
    """The road through the yard, 8 m of it along z, 3.4 wide: tread plate with yellow edges and an arrow pointing the way (+z); 1 with a grating down its middle and fire under that; 2 its end. Glow."""
    mats(s); y = .022; flat = lambda P, m, h=y: s.mesh(np.array([(x, h, z) for x, z in P]), [tuple(range(len(P)))[::-1] if sum(P[k][0] * P[(k + 1) % len(P)][1] - P[(k + 1) % len(P)][0] * P[k][1] for k in range(len(P))) > 0 else tuple(range(len(P)))], m, orient=False); z1 = 4.0 if i < 2 else 1.2
    for k in range(4):
        a, b = -4 + 2 * k + .03, min(z1, -2 + 2 * k - .03); b > a and flat([(-1.5, a), (1.5, a), (1.5, b), (-1.5, b)], ('gun', 'dark')[k % 2])
    for q in (-1, 1):
        flat([(q * 1.52, -4), (q * 1.72, -4), (q * 1.72, z1), (q * 1.52, z1)], 'hazard'); [stud(s, (q * 1.36, y, -3.7 + 1.0 * k), .06, 'brass', (0, 1, 0)) for k in range(8) if -3.7 + k < z1]
    if i == 0:
        (flat([(0, 1.6), (-1.0, .4), (1.0, .4)], 'hazard', y + .008), flat([(-.42, .4), (-.42, -1.6), (.42, -1.6), (.42, .4)], 'hazard', y + .008))
    elif i == 1:
        flat([(-.5, -3.2), (.5, -3.2), (.5, 3.2), (-.5, 3.2)], 'glow', y + .006); [flat([(-.5, z), (.5, z), (.5, z + .12), (-.5, z + .12)], 'void', y + .014) for z in np.arange(-3.1, 3.1, .36)]; [flat([(q * .5 - .07, -3.3), (q * .5 + .07, -3.3), (q * .5 + .07, 3.3), (q * .5 - .07, 3.3)], 'steel', y + .016) for q in (-1, 1)]


@prop(F, 64, ground=None)
def Table(s):
    """A turntable, let into the yard so flat a cart rolls over it: 13 m across, a ring of tread plate in yellow and black, rails across it, a cog in its middle that glows between the teeth. Glow."""
    mats(s); y = .020; n = 28; P = lambda q, k: (q * math.sin(TAU * k / n), q * math.cos(TAU * k / n)); up = lambda L, m, h: s.mesh(np.array([(x, h, z) for x, z in L]), [tuple(range(len(L)))], m, orient=False)
    for k in range(n):
        up([P(6.1, k), P(6.5, k), P(6.5, k + 1), P(6.1, k + 1)], 'hazard' if k % 2 else 'void', y); up([P(3.0, k), P(6.1, k), P(6.1, k + 1), P(3.0, k + 1)], 'dark' if (k // 2) % 2 else 'gun', y)
    up([P(3.0, k) for k in range(n)], 'glow', y); m = 12
    for k in range(m):
        a0 = TAU * k / m; tooth = [(2.0 * math.sin(a0 - .20), 2.0 * math.cos(a0 - .20)), (2.85 * math.sin(a0 - .13), 2.85 * math.cos(a0 - .13)), (2.85 * math.sin(a0 + .13), 2.85 * math.cos(a0 + .13)), (2.0 * math.sin(a0 + .20), 2.0 * math.cos(a0 + .20))]; up(tooth, 'brass', y + .010)
    up([(2.15 * math.sin(a), 2.15 * math.cos(a)) for a in np.arange(20) * TAU / 20], 'brass', y + .010); up([(.9 * math.sin(a), .9 * math.cos(a)) for a in np.arange(12) * TAU / 12], 'red', y + .018); up([(-.3, -.3), (-.3, .3), (.3, .3), (.3, -.3)], 'cream', y + .026)
    for q in (-1, 1):
        for a, b in ((-6.05, -3.0), (3.0, 6.05)):
            up([(q * .75 - .09, a), (q * .75 - .09, b), (q * .75 + .09, b), (q * .75 + .09, a)], 'rail', y + .030)


@prop(F, 64)
def Waystone(s):
    """The stone in the middle of the fortress's sigil, 1.6 high: an iron bollard with a collar of rail spikes, a wheel on its side and a gauge that reads nothing good. The gem over it is the game's. @Plate; Glow."""
    mats(s); s.rings([s.ring((0, y, 0), w, w, 10) for w, y in ((.66, 0), (.66, .14), (.48, .22), (.42, .9), (.42, 1.12), (.56, 1.2), (.56, 1.34), (.40, 1.42))], 'tplate', cap1='dark', crease=30); s.rings([s.ring((0, y, 0), w, w, 10) for w, y in ((.672, .02), (.672, .12))], 'hazard', cap0=False, cap1=False, crease=30); [s.belt((0, y, 0), .43, .43, .09, .04, 'brass', n=10) for y in (.42, .98)]
    for k in range(6):
        a = TAU * k / 6 + .3; c, q = math.cos(a), math.sin(a); s.tube([(.50 * c, 1.30, .50 * q), (.62 * c, 1.62, .62 * q), (.40 * c, 1.98, .40 * q)], [.08, .07, .01], 'steel', n=4)
    gauge(s, (0, .72, .40), .20, 130); wheelv(s, (-.52, .70, 0), .24, 'red', (0, -90, 0)); s.box((0, .34, .46), (.22, .12, .06), 'glow')
