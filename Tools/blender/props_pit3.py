"""Copperbottom Mine, its three big pieces (family Pit): the mole over the mouth, the headframe on the mountain, the salamander at the end. See props_pit.py."""
import math

import numpy as np

from props import prop
from props_bigdig import lining
from props_pit import F, TAU, crystals, ladder, lantern, log, mats, wedge
from props_town import beam, quad
from psxkit.sculpt import bend, lerp, vec


@prop(F, 64, ground=None)
def Portal(s):
    """The mouth, 24 m across (three cells; stretched if it isn't) and 17 high, seen from +z: the great mole the first miners swore they'd followed in, carved out of the mountain over a timber frame. His paws are the two sides of the door, his eyes are lamps, and his nose hangs out over the rails.
    Its name board hangs under the beam, 7.3 up, 11 by 1.6, facing +z at z 1.5. @Rock, Deep; Glow."""
    mats(s); s.paint('fur', 'stone', __import__('psxkit.paint', fromlist=['C']).C(.46, .33, .27), crack=2.0)
    for q in (-1, 1):                           # the sides: rock, and a paw on it, claws in the ground
        s.rings([[(q * (11.9 + a * w), y, b * d + .1) for a, b in ((-1, -1), (-.2, -1.1), (1, -1), (1, 1), (.1, 1.15), (-1, .9))][::q] for y, w, d in ((0, 2.4, 2.3), (3.0, 1.9, 1.9), (6.4, 1.6, 1.7), (9.0, 2.0, 2.1), (12.0, 2.7, 2.4))], 'trock', cap0=False, cap1=False, crease=14)
        s.rings([[(q * x + w * math.cos(a), y, z + w * 1.15 * math.sin(a)) for a in np.arange(9) * TAU / 9] for x, y, z, w in ((11.2, 11.4, .6, 1.9), (11.0, 8.4, 1.4, 1.75), (10.9, 5.2, 1.9, 1.45), (10.8, 2.9, 2.3, 1.25), (10.8, 1.5, 2.5, 1.5), (10.8, .7, 2.6, 1.35))], 'fur', crease=30)
        for k in range(4):                      # claws
            x = q * (9.85 + .66 * k); s.tube([(x, 1.35, 3.6), (x - q * .05, 1.15, 4.4), (x - q * .10, .55, 5.0), (x - q * .12, -.1, 5.15)], [.30, .28, .20, .05], 'pale', n=6)
        log(s, (q * 9.0, 0, .9), (q * 8.7, 8.3, .9), .52, n=8); s.belt((q * 8.95, 2.0, .9), .54, .54, .26, .06, 'iron', n=8); log(s, (q * 8.7, 5.6, .9), (q * 5.9, 8.4, .9), .30, n=6); s.box((q * 9.0, .15, .9), (1.8, .34, 1.7), 'old')
    log(s, (-10.3, 8.75, .9), (.3, 8.8, .9), .50, n=8); log(s, (-.3, 8.78, 1.0), (10.3, 8.74, 1.0), .50, n=8); [s.box((x, 8.78, .95), (.22, 1.16, 1.2), 'iron') for x in (-.4, .4)]; [s.box((-8.4 + 1.2 * k, 9.35, .5), (1.05, .14, 1.9), 'plank' if k % 3 else 'old', rot=(0, 2 * math.sin(k * 3), 0)) for k in range(15)]
    #  the head: cheeks and brow, then the long nose
    s.rings([[(w * math.cos(a), y + h * math.sin(a), z) for a in np.arange(14) * TAU / 14] for z, y, w, h in ((-1.8, 13.4, 9.4, 4.4), (.4, 13.3, 8.8, 4.2), (1.9, 13.1, 6.6, 3.5), (3.1, 12.8, 4.0, 2.5), (4.4, 12.4, 2.5, 1.65), (5.5, 12.15, 1.7, 1.15), (6.0, 12.1, 1.25, .85))], 'fur', cap0=False, crease=28)
    for k in range(8):                          # the star of his nose, the way star-nosed moles have it
        a = TAU * k / 8 + .2; d = vec(math.cos(a), math.sin(a), 0); s.tube([vec(0, 12.1, 6.0) + d * .55, vec(0, 12.1, 6.45) + d * 1.0, vec(0, 12.1, 6.65) + d * 1.5], [.30, .24, .10], 'red', n=5)
    s.blob((0, 12.1, 6.15), (.62, .56, .40), 'red', n=8, k=4); [s.blob((q * .24, 12.05, 6.52), (.12, .16, .06), 'void', n=6, k=3) for q in (-1, 1)]
    for q in (-1, 1):
        s.rings([[(q * 3.6 + w * math.cos(a), 14.2 + w * math.sin(a), z) for a in np.arange(9) * TAU / 9] for w, z in ((1.05, 2.0), (1.05, 2.75), (.86, 2.9))], 'iron', cap1='glow', crease=30); s.tube([(q * 2.4, 15.2, 2.6), (q * 3.7, 15.8, 2.6), (q * 4.9, 15.1, 2.2)], [.20, .34, .20], 'fur', n=5); [s.tube([(q * 3.6 - .8 * d, 14.2 - .7 * e, 3.0), (q * 3.6 + .8 * d, 14.2 + .7 * e, 3.0)], .05, 'iron', n=3) for d, e in ((1, 1), (1, -1))]
        s.tube(bend([(q * 5.6, 16.4, -.3), (q * 7.0, 17.9, -.6), (q * 8.2, 17.4, -.9)], 3), [.95, .85, .62, .18], 'fur', n=6)
        [s.tube([(q * 1.7, 12.0 + .3 * k, 4.8), (q * 3.6, 12.1 + .75 * k, 5.6), (q * 5.2, 11.6 + 1.0 * k, 5.6)], [.05, .04, .02], 'rope', n=3) for k in (-1, 0, 1)]; s.tube([(q * .42, 11.4, 5.0), (q * .46, 10.55, 5.35)], [.34, .20], 'pale', n=4, cap1='pale')
    s.rings([[(w * math.cos(a), y + h * math.sin(a), z) for a in np.arange(11) * TAU / 11] for z, y, w, h in ((.2, 10.7, 6.2, 1.5), (2.2, 10.7, 4.2, 1.1), (3.6, 10.8, 2.2, .75), (4.3, 10.9, 1.2, .45))], 'tdeep', cap0=False, crease=28)
    #  the miners' helmet they put on him, with its lamp
    s.rings([[(w * math.cos(a), y, w * .85 * math.sin(a) - .3) for a in np.arange(12) * TAU / 12] for w, y in ((4.6, 16.3), (4.9, 16.5), (3.9, 16.8), (3.5, 18.0), (2.2, 19.0), (.4, 19.4))], 'brass', crease=30); s.rings([[(.95 * w * math.cos(a), 17.5 + .95 * w * math.sin(a), z) for a in np.arange(9) * TAU / 9] for w, z in ((.8, 2.2), (1.0, 3.3), (.86, 3.4))], 'iron', cap1='glow', crease=30)
    s.box((0, 7.3, 1.35), (11.4, 1.7, .22), 'plank'); [s.box((0, 7.3 + y, 1.40), (11.7, .18, .28), 'beam') for y in (-.85, .85)]; [s.tube([(q * 4.6, 8.2, 1.35), (q * 4.6, 8.9, 1.3)], .07, 'iron', n=4) for q in (-1, 1)]
    for q in (-1, 1):
        s.tube([(q * 7.0, 8.35, 1.0), (q * 7.0, 7.9, 1.3)], .04, 'iron', n=3); lantern(s, (q * 7.0, 7.0, 1.3), .36)


@prop(F, 64, ground=None)
def Headframe(s):
    """What lets the cage down, 22 m, to stand on the mountain over the mouth: four raked legs crossed with braces, a wheelhouse with a tin roof, two great wheels, a lamp the whole camp steers by; and beside it the winding house, smoking. Its front is +z. Glow."""
    mats(s); H = 15.0; P = lambda a, b, t: vec(a * lerp(4.4, 1.9, t), H * t, b * lerp(4.0, 1.7, t)); C4 = ((-1, -1), (1, -1), (1, 1), (-1, 1)); T = (0, .3, .58, .82, 1)
    for a, b in C4:
        log(s, P(a, b, -.05), P(a, b, 1), .48, n=7)
    for i in range(4):
        (a, b), (c, d) = C4[i], C4[(i + 1) % 4]
        for k in range(4):
            log(s, P(a, b, T[k + 1]), P(c, d, T[k + 1]), .24, n=5, cap=False); s.tube([P(a, b, T[k]), P(c, d, T[k + 1])], .17, 'old', n=5); s.tube([P(c, d, T[k]), P(a, b, T[k + 1])], .17, 'old', n=5)
    for q in (-1, 1):
        log(s, (q * 1.7, H, -1.5), (q * 3.0, -.3, -12.5), .40, n=6)          # backstays
    s.tube([(-2.4, 8.4, -7.0), (2.4, 8.4, -7.0)], .18, 'old', n=5); s.box((0, H + .15, 0), (5.6, .34, 5.0), 'plank'); [s.tube([(a * 2.6, H + .3, b * 2.3), (a * 2.6, H + 1.4, b * 2.3)], .07, 'wood', n=4) for a in (-1, 0, 1) for b in (-1, 1)]; [s.tube([(-2.6, H + 1.35, b * 2.3), (2.6, H + 1.35, b * 2.3)], .05, 'wood', n=4) for b in (-1, 1)]; ladder(s, (-3.2, 0, 4.3), (-1.7, H + .3, 2.1), .7)
    for x in (-1.0, 1.0):                       # the wheels
        with s.at((x, H + 3.0, 0), (0, 90, 0)):
            s.ringtube((0, 0, 0), 2.25, .20, 'rust', n=16, k=5); [s.tube([(.2 * math.cos(a), .2 * math.sin(a), 0), (2.2 * math.cos(a), 2.2 * math.sin(a), 0)], .07, 'iron', n=4) for a in np.arange(8) * TAU / 8 + x]; s.rings([[(.34 * math.cos(a), .34 * math.sin(a), z) for a in np.arange(8) * TAU / 8] for z in (-.25, .25)], 'iron', crease=30)
    s.tube([(-1.9, H + 3.0, 0), (1.9, H + 3.0, 0)], .16, 'iron', n=6); [[log(s, (x, H + .3, b * 1.3), (x, H + 3.2, 0), .20, n=5) for b in (-1, 1)] for x in (-1.9, 0, 1.9)]
    [s.tube([(x, H + 5.2, .35), (x, .2, .35)], .05, 'rope', n=3) for x in (-1.0, 1.0)]; [s.tube([(x, H + 4.9, -1.2), (x + 6.2, 3.1, -9.8)], .045, 'rope', n=3) for x in (-1.0, 1.0)]
    for a in (-1, 1):                           # a tin roof over them, one sheet gone
        for b in (-1, 1):
            log(s, (a * 2.6, H + .3, b * 2.7), (a * 2.6, H + 6.0, b * 2.4), .15, n=5)
        for k in range(5):
            if a > 0 and k == 1:
                continue
            z0, z1 = -3.3 + 1.32 * k, -3.3 + 1.32 * (k + 1) + .08; Q = [(a * .02, H + 7.9, z0), (a * 3.5, H + 5.8 - .05 * k, z0), (a * 3.5, H + 5.8 - .05 * k, z1), (a * .02, H + 7.9, z1)]; quad(s, *(Q if a < 0 else Q[::-1]), 'rust' if (k + a) % 3 else 'patina'); Q = [(x, y - .07, z) for x, y, z in Q]; quad(s, *(Q[::-1] if a < 0 else Q), 'old')
    log(s, (0, H + 7.8, -3.4), (0, H + 7.8, 3.6), .13, n=5); s.tube([(0, H + 7.8, 3.4), (0, H + 7.3, 3.6)], .05, 'iron', n=4); lantern(s, (0, H + 5.9, 3.6), .62); s.box((0, H + 4.9, 3.0), (3.0, 1.5, .14), 'plank', rot=(0, 0, -2)); [s.box((x, H + 4.9, 3.09), (.9, .14, .03), 'brass', rot=(0, 0, a)) for x, a in ((-.2, 45), (-.2, -45), (.6, 0))]
    s.box((6.2, 1.9, -10.5), (6.4, 3.8, 5.0), 'plank'); [s.box((6.2 + a * 3.2, 1.9, -10.5 + b * 2.5), (.34, 4.0, .34), 'beam') for a in (-1, 1) for b in (-1, 1)]      # the winding house
    for b in (-1, 1):
        s.rings([[(x, y, -10.5 + b * z) for y, z in ((5.9, 0), (3.6, 3.2), (3.45, 3.2), (5.7, 0))][::b] for x in (2.6, 9.8)], 'rust', crease=20)
    [s.mesh(np.array([(x, 3.8, -13.0), (x, 3.8, -8.0), (x, 5.75, -10.5)]), [(0, 1, 2) if x > 6 else (0, 2, 1)], 'plank', orient=False) for x in (3.0, 9.4)]; s.box((6.9, 2.1, -7.96), (1.5, 1.2, .10), 'beam'); s.box((6.9, 2.1, -7.92), (1.2, .9, .06), 'glow'); s.box((4.4, 1.3, -7.96), (1.4, 2.6, .12), 'old'); s.tube([(8.6, 3.0, -11.6), (8.6, 8.2, -11.6)], .34, 'iron', n=8, cap1='void'); s.belt((8.6, 7.9, -11.6), .34, .34, .3, .09, 'rust', n=8)


@prop(F, 64, ground=None)
def Smelter(s):
    """The end of the mine: a cell 8 square dug out of the rock (its front at z 4, 13 high), and in it the Corps' furnace, cast as a salamander: fire in its jaws and behind its eyes, its horns the flues, its tongue the pour. The trough it fills lies along the wall's foot out to z 5.7. @Rock, Deep; Ore, Glow."""
    mats(s); W, H = 4.0, 13.0
    A = [(-3.4, 0), (-3.5, 4.0), (-3.0, 7.0), (-1.7, 8.9), (0, 9.6), (1.7, 8.9), (3.0, 7.0), (3.5, 4.0), (3.4, 0)]          # the opening in the front
    for (x0, y0), (x1, y1) in zip(A[:-1], A[1:]):
        O = lambda x, y: (-W if x < -1e-6 and y < H * .72 else W if x > 1e-6 and y < H * .72 else x * W / 1.7 if y > 8 else x, y if y < 8 else H, 4.35)
        a, b = O(x0, y0), O(x1, y1); s.mesh(np.array([(x0, y0, 4.35 + .25 * math.sin(y0)), a, b, (x1, y1, 4.35 + .25 * math.sin(y1))]), [(0, 1, 2, 3)[::-1]], 'trock', orient=False)
    [s.mesh(np.array([(q * W, y0, 4.35), (q * W, y0, 3.9), (q * W, y1, 3.9), (q * W, y1, 4.35)]), [(0, 1, 2, 3) if q > 0 else (3, 2, 1, 0)], 'trock', orient=False) for q in (-1, 1) for y0, y1 in ((0, 6), (6, H))]
    lining(s, [[(x, y, 4.35 + .25 * math.sin(y)) for x, y in A], [(x * 1.06, y * 1.02, 1.5) for x, y in A], [(x * 1.0, y * .98, -2.6) for x, y in A]], 'tdeep', lambda p: (0, 4, p[2]), crease=14); s.mesh(np.array([(x, y * .98, -2.6) for x, y in A]), [tuple(range(9))[::-1]], 'tdeep', orient=False); quad(s, (-3.4, .02, 4.4), (3.4, .02, 4.4), (3.4, .02, -2.6), (-3.4, .02, -2.6), 'tdeep')
    #  the salamander: a boiler of a body, a wide flat head
    s.rings([[(w * math.cos(a), y + h * math.sin(a), z) for a in np.arange(12) * TAU / 12] for z, y, w, h in ((-2.5, 2.9, 2.0, 2.3), (-1.2, 3.1, 2.5, 2.7), (.2, 3.3, 2.7, 2.7), (.9, 3.4, 2.9, 2.5))], 'iron', cap0=False, cap1=False, crease=28); [s.rings([[((w + .10) * math.cos(a), 3.2 + (h + .10) * math.sin(a), z + e) for a in np.arange(12) * TAU / 12] for e in (-.12, .12)], 'rust', cap0=False, cap1=False, crease=28) for z, w, h in ((-1.2, 2.5, 2.7), (.2, 2.7, 2.7))]
    up = [(-3.0, 3.5), (-2.7, 4.7), (-1.6, 5.5), (0, 5.75), (1.6, 5.5), (2.7, 4.7), (3.0, 3.5)]; lo = [(-3.0, 1.6), (-2.6, .7), (0, .45), (2.6, .7), (3.0, 1.6)]
    s.rings([[(x, y, .7) for x, y in up] + [(2.7, 3.3, .7), (-2.7, 3.3, .7)][::1], [(x * .98, y, 2.0) for x, y in up] + [(2.65, 3.3, 2.0), (-2.65, 3.3, 2.0)], [(x * .86, 3.3 + (y - 3.3) * .72, 3.2) for x, y in up] + [(2.3, 3.2, 3.2), (-2.3, 3.2, 3.2)], [(x * .62, 3.2 + (y - 3.3) * .40, 3.9) for x, y in up] + [(1.6, 3.15, 3.9), (-1.6, 3.15, 3.9)]], 'iron', cap0=False, crease=28)          # upper jaw
    s.rings([[(x * f, y * g + e, z) for x, y in [(-2.8, 1.75)] + lo[1:4] + [(2.8, 1.75)]] for f, g, e, z in ((1, 1, 0, .7), (.98, 1, 0, 2.0), (.86, 1, .02, 3.2), (.62, .9, .22, 3.85))][::-1], 'iron', cap0=False, crease=28)      # lower jaw
    lining(s, [[(x * f, y, z) for x, y in ((-2.6, 1.7), (-2.6, 3.3), (2.6, 3.3), (2.6, 1.7))] for f, z in ((.84, 3.1), (.95, 1.4), (.8, .4))], 'glow', lambda p: (0, 2.5, p[2] + 1.5), closed=True); quad(s, (-2.1, 1.7, .4), (2.1, 1.7, .4), (2.1, 3.3, .4), (-2.1, 3.3, .4), 'glow')
    for k in range(7):                          # teeth
        x = -1.95 + .65 * k; z = 3.72 - .32 * abs(x) ** 1.2 * .6; s.spike((x, 3.24, z), (x * .98, 2.62, z + .04), .16, 'brass', n=4, steps=2); k in (0, 1, 5, 6) and s.spike((x, 1.70, z - .05), (x, 2.22, z), .15, 'brass', n=4, steps=2)
    for q in (-1, 1):
        s.rings([[(q * 1.95 + w * math.cos(a), 5.05 + w * math.sin(a), z) for a in np.arange(9) * TAU / 9] for w, z in ((.70, 1.6), (.66, 2.55), (.48, 2.7))], 'rust', cap1='glow', crease=30); s.box((q * 1.95, 5.05, 2.74), (.10, .82, .05), 'iron'); s.tube([(q * 1.1, 5.75, 2.3), (q * 2.0, 6.0, 2.5), (q * 2.9, 5.5, 2.0)], [.14, .24, .12], 'iron', n=5); s.blob((q * .42, 4.05, 3.72), (.14, .10, .08), 'glow', n=6, k=3)
        s.tube(bend([(q * 1.5, 5.3, .4), (q * 2.3, 7.0, .1), (q * 1.4, 8.8, -.6), (q * 1.5, 13.2, -.9)], 6), [.62, .56, .50, .46, .44, .44, .44], 'cu', n=8); [s.belt((x, y, z), .56, .56, .20, .07, 'iron', n=8) for x, y, z in ((q * 2.18, 6.9, .1), (q * 1.5, 9.6, -.7))]
        s.tube([(q * 2.7, 2.2, .3), (q * 3.25, 2.6, 1.2), (q * 3.2, 1.2, 2.6), (q * 2.9, .35, 3.4)], [.55, .50, .40, .34], 'iron', n=6); [s.tube([(q * (2.9 + d), .34, 3.4), (q * (2.9 + d * 1.7), .12, 4.05)], [.13, .04], 'brass', n=4) for d in (-.35, 0, .35)]
        with s.at((q * 3.15, 4.4, 2.8), (0, 0, q * -12)):       # bellows
            s.rings([[(a * w, y, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((-.7, .12, .16), (-.5, .24, .52), (.1, .20, .66), (.7, .30, .60), (.78, .30, .60))], 'sack', crease=20)
    T = [(0, 1.72, 2.6), (0, 1.66, 3.9), (0, 1.35, 4.6), (0, .75, 4.95), (0, .5, 5.0)]; s.rings([[(x * w, y + e, z) for x, e in ((-1, 0), (-.5, .07), (.5, .07), (1, 0), (0, -.08))] for (_, y, z), w in zip(T, (.80, .72, .62, .55, .60))], 'glow', crease=40)        # its tongue
    s.rings([[(a * w, y, 5.0 + b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((0, 3.5, .66), (.62, 3.6, .74), (.62, 3.4, .56), (.34, 3.35, .52))], 'iron', cap0=False, cap1='glow', crease=20); [s.box((x, .32, 5.0), (.16, .72, 1.6), 'rust') for x in (-2.6, -.95, .95, 2.6)]
    s.box((0, 8.3, 2.6), (6.4, .5, .5), 'beam'); s.tube([(-1.0, 8.1, 2.6), (-1.0, 7.5, 2.6)], .05, 'iron', n=4)
    with s.at((-1.1, 6.6, 2.9), (24, 0, 10)):    # the crucible, on its chain
        s.rings([s.ring((0, y, 0), w, w, 9) for w, y in ((.30, -.62), (.52, -.35), (.58, .45), (.66, .55), (.52, .55), (.46, .30))], 'rust', cap1='glow', crease=30); s.tube([(-.62, .3, 0), (-.5, .95, 0), (.5, .95, 0), (.62, .3, 0)], .05, 'iron', n=4)
    crystals(s, [((q * 3.7, y, 4.35), (q * -.2, .3, 1), L, .15) for q, y, L in ((-1, 6.8, .7), (-1, 7.2, .5), (1, 9.4, .6), (1, 3.0, .5), (1, 2.7, .7))], 'ore')
