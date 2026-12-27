"""Everything you fight, sculpted from specs/monsters.json (written by the game's builder).

A monster's joints are the ones its kind's clips turn (WizardsVRCSceneBuilder.Rigs.cs), all under Bob:
  Biped     LegL, LegR, Hips/Head, Hips/ArmL, Hips/ArmR          Quadruped  LegFL .. LegBR, Hips/Head, Hips/Tail, Hips/ClawL, ClawR
  Floater   Hips/Head, Hips/WingL, WingR, Hips/Tail               Plant      LegL, LegR, Hips/Head, Hips/ArmL, ArmR       Simple  (Bob alone)
fighters.py has the ones on two legs who are people in their own gear; critters.py the beasts, spirits and weeds; the constructs
and the ones that move as a whole are here. Modelled facing -Z and turned about as they're finished (monsters face +Z), feet at the
origin, about 2 m tall at size 1.
"""
import math

import numpy as np

import critters
import fighters
from critters import SIDES, eyes, start
from people import BRASS, IRON, dk, lt, rich
from psxkit.paint import C, cell
from psxkit.sculpt import bend, curve, euler, hash_name, lerp, vec


def golem_joints(name, hips=.72, head=(0, 1.52, -.12), arm=(.58, 1.42, 0), leg=(.24, .70, 0)):
    return start(name, ('Hips', 'Bob', (0, hips, 0)), ('Head', 'Hips', head), ('ArmL', 'Hips', arm), ('ArmR', 'Hips', (-arm[0], *arm[1:])), ('LegL', 'Bob', leg), ('LegR', 'Bob', (-leg[0], *leg[1:])))


# ------------------------------------------------------------------ constructs
def stony(name, spec, style):
    """Golems: slabs of rock (or slag) hung round a light."""
    stone, core = {'ore': (C(.48, .40, .36), C(1, .70, .22)), 'mesa': (C(.74, .46, .30), C(.35, .85, .80)), 'prime': (C(.62, .42, .32), C(.45, .95, .9)), 'slag': (C(.26, .20, .22), C(1, .42, .08))}[style]
    big = style == 'prime'
    s = golem_joints(name)
    if style in ('mesa', 'prime'):
        s.paint('rock', 'masonry', stone, size=(9, .16), color2=lt(stone, .25), gap=.010)            # banded sandstone
        s.paint('cap', 'stone', lt(stone, .15), moss=C(.44, .54, .26))
    elif style == 'slag':
        s.paint('rock', 'stone', stone, veins=C(1, .50, .10), crack=5); s.paint('cap', 'stone', dk(stone, .2), veins=C(1, .62, .15))
    else:
        s.paint('rock', 'stone', stone, crack=5.5); s.paint('cap', 'stone', lt(stone, .12))
    s.paint('core', 'gem' if style != 'slag' else 'glow', core, glow=.9); s.paint('dark', 'plain', dk(stone, .75))
    rng = np.random.default_rng(hash_name(name) % 9999)

    def lump(c, r, mat='rock', bone='Hips', k=.16):
        ph = rng.uniform(0, 6, 3)
        s.blob(c, r, mat, n=8, k=5, power=3.2, bone=bone, crease=28, shape=lambda p: p * (1 + k * math.sin(p[0] / r[0] * 2.1 + ph[0]) * math.cos(p[1] / r[1] * 2.7 + ph[1])))
    lump((0, .84, .02), (.34, .20, .27)); lump((0, 1.26, .02), (.60, .36, .40), k=.14); lump((.34, 1.52, .06), (.30, .22, .30), 'cap'); lump((-.34, 1.54, .06), (.30, .23, .30), 'cap')
    s.blob((0, 1.20, -.37), (.17, .19, .10), 'dark', n=8, k=3, bone='Hips'); s.gem((0, 1.20, -.44), .115, .30, 'core', n=6, bone='Hips')
    lump((0, 1.70, -.16), (.25, .22, .24), 'cap', 'Head', .10); lump((0, 1.55, -.22), (.22, .09, .20), 'rock', 'Head', .08)
    for side, x in SIDES:
        s.box((x * .105, 1.71, -.385), (.12, .045, .05), 'dark', rot=(0, -x * 12, x * 12), bone='Head'); s.box((x * .105, 1.71, -.408), (.075, .026, .03), 'core', rot=(0, -x * 12, x * 12), bone='Head')
        s.box((x * .11, 1.785, -.36), (.18, .06, .12), 'cap', rot=(0, 0, x * 16), bevel=.015, bone='Head')
        b, l = 'Arm' + side, 'Leg' + side
        lump((x * .74, 1.40, 0), (.23, .25, .24), 'cap', b); lump((x * .84, 1.08, -.03), (.155, .20, .165), 'rock', b); lump((x * .88, .70, -.10), (.24, .28, .25), 'rock', b, .14)
        for k in (-1, 0, 1):
            s.box((x * .88 + k * .13, .47, -.22), (.12, .19, .15), 'cap', rot=(-18, 0, 0), bevel=.03, bone=b)
        lump((x * .26, .52, 0), (.19, .20, .20), 'rock', l); lump((x * .28, .15, -.05), (.25, .16, .31), 'cap', l)
        s.gem((x * .79, 1.23, -.12), .05, .12, 'core', n=5, bone=b)
        if big:
            for k in range(3):
                s.gem((x * (.62 + .10 * k), 1.72 + .10 * (1 - k), .06), .075, .46 - .08 * k, 'core', n=5, rot=(0, 0, -x * (10 + 18 * k)), bone=b)
        if style == 'slag':
            for k in range(3):
                s.spike((x * (.80 + .07 * k), .52, -.18 + .12 * k), (x * (.80 + .07 * k), .24, -.18 + .12 * k), .040, 'core', n=5, steps=1, bone=b)
    if style == 'ore':
        s.paint('gold', 'metal', C(.98, .76, .28)); s.paint('iron', 'metal', IRON, rust=C(.5, .28, .14)); s.paint('wood', 'wood', C(.5, .33, .2), grain='t')
        for i in range(9):
            a = i * 2.4
            s.gem((math.sin(a) * .42, 1.60 + .12 * math.cos(a * 1.3), .10 + .22 * math.cos(a)), .065 + .02 * (i % 3), .26 + .10 * (i % 2), 'gold', n=5, rot=(20 * math.cos(a), 0, -30 * math.sin(a)), bone='Hips')
        s.tube([(-.52, 1.02, .22), (.52, 1.08, .22)], .045, 'wood', n=6, bone='Hips'); s.belt((0, .98, .02), .46, .36, .07, .015, 'iron', n=11, bone='Hips')
    if style in ('mesa', 'prime'):
        def runes(t, names):
            m = np.isin(t.mat, [names.index('rock'), names.index('cap')])
            q = np.stack([t.P[:, 0] + t.P[:, 2] * .8, t.P[:, 1]], 1) / .17
            g = np.floor(q); f = q - g - .5
            on = m & (cell(g[:, 0], g[:, 1], 5) > .80) & (((np.abs(f[:, 0]) < .08) & (np.abs(f[:, 1]) < .32)) | ((np.abs(f[:, 1] - .16) < .08) & (np.abs(f[:, 0]) < .26)))
            t.rgb[on] = core; t.glow[on] = .9
        s.decal(runes)
        n = 7 if big else 3
        for i in range(n):         # a crest of standing stones
            a = (i - (n - 1) / 2) * 22
            with s.at((0, 1.86, -.04), euler(0, 0, -a) @ euler(12, 0, 0)):
                s.slab([(-.04, 0), (.04, 0), (.075, .20), (0, .40 + .12 * big), (-.075, .20)], .05, 'cap' if not big else 'core', bulge=.012, bone='Head')
    if style == 'slag':
        for i in range(9):
            a = i * 2.4
            p = vec(math.sin(a) * .36, 1.66 + .05 * (i % 2), .12 + .20 * math.cos(a))
            s.tube(bend([p, p + [0, .13, 0], p + [.05 * math.sin(a), .28 + .08 * (i % 3), 0]], 3), [.07, .075, .04, .001], 'core', n=5, bone='Hips')
    return s


def jackpot(name, spec):
    s = golem_joints(name, head=(0, 1.62, 0), arm=(.52, 1.42, 0), leg=(.22, .68, 0))
    gilt = C(.98, .76, .28)
    s.paint('gold', 'metal', gilt); s.paint('coin', 'metal', C(.95, .68, .20)); s.paint('red', 'metal', C(.76, .12, .16), trims=[(0, .08, gilt), (.92, 1, gilt)]); s.paint('reel', 'paper', C(.97, .94, .86)); s.paint('bulb', 'glow', C(1, .85, .4)); s.paint('dark', 'plain', C(.14, .08, .12)); s.paint('chip', 'cloth', C(.80, .14, .20), stripes=C(.96, .94, .9), stripe_n=12); s.paint('gem', 'gem', C(1, .3, .45), glow=.7)
    s.box((0, 1.20, 0), (.92, .84, .56), 'red', bevel=.07, taper=(.92, .92), bone='Hips'); s.box((0, 1.30, -.275), (.74, .36, .05), 'gold', bevel=.02, bone='Hips')
    for i in (-1, 0, 1):
        s.tube([(i * .22 - .09, 1.30, -.24), (i * .22 + .09, 1.30, -.24)], .115, 'reel', n=10, bone='Hips')

    def faces(t, names):           # a cherry between two sevens
        m = (t.mat == names.index('reel')) & (t.P[:, 2] < -.30)
        for i in (-1, 0, 1):
            u, v = (t.P[:, 0] - i * .22) / .07, (t.P[:, 1] - 1.30) / .07
            if i == 0:
                t.rgb[m & (np.hypot(np.abs(u) - .35, v + .3) < .42)] = C(.85, .1, .15); t.rgb[m & (np.abs(u - .3 * v) < .1) & (v > 0) & (v < .8)] = C(.2, .5, .2)
            else:
                t.rgb[m & (((np.abs(v - .6) < .18) & (np.abs(u) < .6)) | ((np.abs(u - .25 * v - .15) < .2) & (v < .6) & (v > -.85)))] = C(.85, .1, .15)
    s.decal(faces)
    s.box((0, .90, -.29), (.60, .16, .10), 'gold', bevel=.03, bone='Hips'); s.box((0, .925, -.325), (.48, .07, .06), 'dark', bone='Hips')
    for i in range(7):
        s.blob((-.20 + .068 * i, .865 + .015 * (i % 2), -.36), (.042, .014, .042), 'coin', n=8, k=2, rot=(20 * (i % 2), 0, 12), bone='Hips')
    for i in range(12):
        a = i * math.tau / 12
        s.blob((math.sin(a) * .40, 1.30 + math.cos(a) * .215, -.31), .026, 'bulb', n=6, k=3, bone='Hips')
    s.tube([(.46, 1.22, -.02), (.62, 1.26, -.02), (.66, 1.62, -.06)], .026, 'gold', n=6, bone='Hips'); s.blob((.66, 1.68, -.065), .075, 'gem', n=8, k=5, bone='Hips')
    with s.at((0, 1.62, 0), bone='Head'):                  # a head like a stack of coins, crowned
        s.lathe([(.20, 0), (.27, .03), (.27, .10), (.24, .12), (.28, .15), (.28, .23), (.25, .25), (.28, .28), (.27, .36), (.16, .40)], 'gold', n=12)
        for x in (-1, 1):
            s.box((x * .11, .20, -.265), (.12, .075, .05), 'dark', rot=(0, -x * 16, x * 14)); s.blob((x * .11, .198, -.29), (.034, .026, .02), 'bulb', n=6, k=3)
        s.slab([(-.13, .02), (-.05, -.01), (.05, -.01), (.13, .02), (.08, -.05), (-.08, -.05)], .04, 'dark', c=(0, .085, -.27))
        for i in range(6):
            a = i * math.tau / 6 + .5
            s.spike((math.sin(a) * .15, .38, -math.cos(a) * .15), (math.sin(a) * .21, .58, -math.cos(a) * .21), .05, 'gold', n=4, steps=1)
        s.gem((0, .47, 0), .07, .2, 'gem', n=6)
    for side, x in SIDES:
        b, l = 'Arm' + side, 'Leg' + side
        s.blob((x * .58, 1.44, 0), .19, 'red', n=9, k=5, bone=b)
        for i in range(5):                                 # arms and legs of stacked coins and chips
            c = vec(x * (.66 + .035 * i), 1.24 - .105 * i, -.02 * i)
            s.tube([c + [0, .045, 0], c - [0, .045, 0]], .115 + .012 * (i % 2), 'coin' if i % 2 else 'chip', n=10, bone=b)
        s.blob((x * .82, .64, -.11), (.20, .19, .19), 'gold', n=8, k=5, power=3, bone=b)
        for k in (-1, 0, 1):
            s.box((x * .82 + k * .105, .52, -.24), (.09, .15, .11), 'gold', bevel=.025, bone=b)
        for i in range(4):
            y = .60 - .115 * i
            s.tube([(x * .24, y + .05, 0), (x * .24, y - .05, 0)], .145 + .012 * (i % 2), 'chip' if i % 2 else 'coin', n=10, bone=l)
        s.box((x * .25, .09, -.06), (.34, .18, .46), 'red', bevel=.05, bone=l)
    return s


def machine(name, spec, style):
    s = golem_joints(name, .80, (0, 1.42, -.10), (.46, 1.24, 0), (.26, .78, 0))
    body = {'bot': C(.80, .56, .20), 'drill': C(.36, .36, .44), 'colossus': C(.34, .34, .42)}[style]
    glow = {'bot': C(.4, .9, 1), 'drill': C(1, .45, .15), 'colossus': C(1, .75, .25)}[style]
    s.paint('hull', 'metal', body, rust=C(.50, .28, .16), rust_at=.62, rivets=(12, [.1, .9])); s.paint('steel', 'metal', C(.58, .60, .66)); s.paint('iron', 'metal', C(.28, .28, .33)); s.paint('brass', 'metal', BRASS); s.paint('lamp', 'glow', glow, hot=lt(glow, .7)); s.paint('dark', 'plain', C(.10, .09, .12)); s.paint('red', 'metal', C(.62, .12, .13)); s.paint('tank', 'glass', glow, glow=.75)

    def drill(c, d, r, long, bone):
        d = np.array(d, float) / np.linalg.norm(d); c = np.array(c, float); n = 8
        s.tube([c - d * .06, c + d * .02], r * 1.12, 'iron', n=10, bone=bone)
        s.tube([c + d * long * i / n for i in range(n + 1)], [(r * (1 - i / n) ** .85 + (r * .16 if i % 2 else 0) * (1 - i / n)) + .001 for i in range(n + 1)], 'steel', n=6, twist=280, bone=bone)
    if style == 'bot':                                     # a stubby digging drone on two legs
        s.lathe([(.0, .78), (.30, .82), (.44, .96), (.46, 1.18), (.40, 1.36), (.22, 1.46), (0, 1.48)], 'hull', n=12, bone='Hips')
        s.belt((0, 1.08, 0), .465, .465, .09, .014, 'red', n=12, bone='Hips')
        s.lathe([(.16, 1.42), (.25, 1.48), (.27, 1.62), (.18, 1.74), (0, 1.78)], 'steel', n=10, bone='Head')
        s.blob((0, 1.60, -.225), (.135, .115, .07), 'iron', n=10, k=3, bone='Head'); s.blob((0, 1.60, -.262), (.095, .080, .05), 'lamp', n=9, k=4, bone='Head')
        s.tube([(.14, 1.70, .02), (.20, 1.94, .05)], [.018, .010], 'iron', n=4, bone='Head'); s.blob((.205, 1.97, .055), .035, 'lamp', n=6, k=3, bone='Head')
        drill((0, 1.02, -.42), (0, -.12, -1), .17, .52, 'Hips')
        for side, x in SIDES:
            b, l = 'Arm' + side, 'Leg' + side
            s.blob((x * .50, 1.24, 0), .115, 'iron', n=8, k=4, bone=b); s.tube([(x * .52, 1.24, 0), (x * .74, 1.08, -.06), (x * .74, .92, -.30)], [.055, .055, .065], 'brass', n=6, bone=b)
            drill((x * .74, .90, -.34), (0, -.25, -1), .105, .36, b)
            s.tube([(x * .24, .86, 0), (x * .38, .60, -.12), (x * .30, .34, .10), (x * .30, .10, .0)], [.085, .070, .060, .060], 'iron', n=6, bone=l); s.blob((x * .38, .60, -.12), .085, 'brass', n=7, k=4, bone=l)
            s.box((x * .30, .06, -.06), (.24, .12, .40), 'hull', bevel=.035, bone=l)
    elif style == 'drill':                                 # Vane's walking drill
        s.box((0, 1.10, .10), (.92, .62, .84), 'hull', bevel=.10, taper=(.86, .82), bone='Hips'); s.box((0, 1.46, .16), (.62, .18, .56), 'red', bevel=.05, bone='Hips')
        drill((0, 1.12, -.44), (0, -.05, -1), .38, 1.05, 'Head')
        for side, x in SIDES:
            s.tube(bend([(x * .24, 1.50, .34), (x * .24, 1.86, .36), (x * .28, 2.02, .42)], 3), [.075, .075, .085, .10], 'iron', n=8, bone='Hips', cap1='dark')
            s.blob((x * .30, 1.40, -.34), (.085, .085, .06), 'lamp', n=8, k=3, bone='Head'); s.ringtube((x * .30, 1.40, -.35), .095, .020, 'brass', n=10, k=4, bone='Head')
            b, l = 'Arm' + side, 'Leg' + side
            s.tube([(x * .46, 1.20, -.05), (x * .78, 1.16, -.22), (x * .74, .90, -.62)], [.095, .085, .075], 'iron', n=7, bone=b); drill((x * .74, .88, -.66), (0, -.3, -1), .13, .46, b); s.blob((x * .78, 1.16, -.22), .115, 'brass', n=8, k=4, bone=b)
            for z, sp in ((-.10, -.30), (.42, .30)):
                s.tube([(x * .40, .92, z), (x * .74, .94, z + sp * .6), (x * .80, .40, z + sp), (x * .80, .10, z + sp * 1.05)], [.10, .085, .070, .085], 'iron', n=7, bone=l); s.blob((x * .74, .94, z + sp * .6), .115, 'brass', n=8, k=4, bone=l); s.box((x * .80, .06, z + sp * 1.05 - .04), (.28, .12, .34), 'hull', bevel=.03, bone=l)
    else:                                                  # the siphon colossus: a walking engine round a jar of light
        s.box((0, .92, .02), (.66, .30, .50), 'iron', bevel=.07, bone='Hips')
        s.lathe([(.32, 1.02), (.38, 1.08), (.39, 1.44), (.33, 1.52)], 'tank', n=12, bone='Hips')
        for y in (1.05, 1.27, 1.50):
            s.belt((0, y, 0), .39, .39, .075, .022, 'brass', n=12, bone='Hips')
        for k in range(6):
            a = k * math.tau / 6 + .5
            s.tube([(math.sin(a) * .405, 1.05, -math.cos(a) * .405), (math.sin(a) * .405, 1.50, -math.cos(a) * .405)], .026, 'iron', n=5, bone='Hips')
        s.box((0, 1.64, .06), (1.10, .24, .60), 'hull', bevel=.08, bone='Hips')
        s.box((0, 1.86, -.16), (.38, .30, .36), 'hull', bevel=.06, taper=(.8, .8), bone='Head'); s.box((0, 1.87, -.335), (.28, .085, .03), 'dark', bone='Head')
        for side, x in SIDES:
            s.blob((x * .07, 1.87, -.350), (.040, .030, .02), 'lamp', n=6, k=3, bone='Head')
            s.tube(bend([(x * .34, 1.70, .26), (x * .36, 2.10, .30), (x * .42, 2.28, .30)], 3), [.075, .075, .08, .105], 'iron', n=8, bone='Hips', cap1='dark')
            s.tube(bend([(x * .20, 1.02, .34), (x * .42, .96, .46), (x * .56, 1.30, .42), (x * .46, 1.62, .28)], 6), .042, 'brass', n=6, bone='Hips')
            b, l = 'Arm' + side, 'Leg' + side
            s.blob((x * .66, 1.60, .02), (.22, .24, .24), 'hull', n=9, k=5, bone=b); s.tube([(x * .72, 1.48, 0), (x * .82, 1.06, -.04)], [.11, .10], 'iron', n=8, bone=b)
            s.tube([(x * .82, 1.10, -.04), (x * .86, .72, -.14)], [.16, .21], 'hull', n=9, bone=b); s.belt((x * .855, .80, -.12), .20, .20, .06, .014, 'brass', n=9, bone=b)
            for k in range(3):
                a = math.radians(120 * k + 90)
                p = vec(x * .86 + math.sin(a) * .12, .70, -.15 + math.cos(a) * .12)
                s.tube([p, p + [math.sin(a) * .08, -.18, math.cos(a) * .08 - .02], p + [-math.sin(a) * .02, -.34, -math.cos(a) * .02 - .03]], [.055, .050, .008], 'steel', n=5, bone=b)
            s.tube([(x * .22, .86, 0), (x * .30, .54, -.05), (x * .30, .20, .02)], [.13, .12, .13], 'iron', n=8, bone=l); s.box((x * .30, .46, -.10), (.24, .28, .16), 'hull', bevel=.04, bone=l); s.box((x * .31, .10, -.06), (.36, .20, .54), 'hull', bevel=.05, bone=l)
    return s


def dummy(name, spec):
    s = golem_joints(name, .80, (0, 1.56, 0), (.26, 1.42, 0), (.1, .7, 0))
    s.paint('sack', 'cloth', C(.78, .62, .38), patches=True, folds=3, fold=.3, brush=.3); s.paint('straw', 'straw', C(.92, .76, .36)); s.paint('wood', 'wood', C(.50, .33, .19), grain='t'); s.paint('rope', 'rope', C(.62, .46, .26)); s.paint('iron', 'metal', C(.52, .54, .60), rust=C(.5, .3, .18)); s.paint('dark', 'plain', C(.2, .13, .1)); s.paint('red', 'cloth', C(.80, .16, .14)); s.paint('white', 'cloth', C(.96, .92, .82))
    s.tube([(0, .02, 0), (0, 1.60, 0)], [.075, .060], 'wood', n=7, bone='Hips')
    for a in (0, 90):
        s.box((0, .06, 0), (.92, .11, .13), 'wood', rot=(0, a + 20, 0), bevel=.02, bone='Bob')
    s.tube([(-.72, 1.40, 0), (.72, 1.44, 0)], .048, 'wood', n=6, bone='Hips')
    s.loft([((0, .74, 0), .16, .14), ((0, .88, 0), .27, .23), ((0, 1.12, 0), .30, .25), ((0, 1.36, 0), .34, .25), ((0, 1.52, 0), .20, .17), ((0, 1.57, 0), .10, .10)], 'sack', n=11, bone='Hips')
    for i in range(12):
        a = i * math.tau / 12
        s.spike((math.sin(a) * .17, .80, math.cos(a) * .15), (math.sin(a) * .26, .60 - .04 * (i % 3), math.cos(a) * .24), .05, 'straw', n=4, steps=1, bone='Hips')
    s.ringtube((0, .90, 0), .27, .022, 'rope', n=12, k=4, rot=(90, 0, 0), sy=.86, bone='Hips'); s.ringtube((0, 1.57, 0), .115, .022, 'rope', n=10, k=4, rot=(90, 0, 0), bone='Hips')
    for r, m in ((.17, 'red'), (.115, 'white'), (.06, 'red')):   # a target pinned to its chest
        with s.at((0, 1.17, -.262 - (.17 - r) * .10), (90, 0, 0)):
            s.lathe([(r, .0), (r, -.018), (0, -.022)], m, n=12, bone='Hips')
    s.blob((0, 1.78, -.01), (.23, .23, .22), 'sack', n=10, k=6, bone='Head')
    for x in (-1, 1):
        s.slab([(-.07, 0), (.07, 0), (.02, .20)], .05, 'sack', c=(x * .14, 1.93, .02), rot=(0, 0, -x * 18), bulge=.02, bone='Head')    # sewn-on ears
        for q in (45, -45):
            s.box((x * .085, 1.81, -.222), (.085, .020, .016), 'dark', rot=(0, 0, q), bone='Head')
    for i in range(6):
        s.box((-.09 + .036 * i, 1.685 + .010 * abs(i - 2.5), -.212), (.010, .045, .014), 'dark', bone='Head')
    s.box((0, 1.695, -.214), (.21, .010, .012), 'dark', bone='Head')
    s.lathe([(.25, 1.86), (.27, 1.885), (.235, 1.90), (.20, 2.01), (.08, 2.08), (0, 2.09)], 'iron', n=11, bone='Head', cap0='dark')
    for side, x in SIDES:
        b = 'Arm' + side
        s.tube([(x * .24, 1.42, 0), (x * .46, 1.43, 0), (x * .66, 1.42, 0)], [.13, .115, .105], 'sack', n=8, bone=b); s.ringtube((x * .655, 1.42, 0), .105, .020, 'rope', n=8, k=4, rot=(0, 90, 0), bone=b)
        for i in range(8):
            a = i * math.tau / 8
            s.spike((x * .64, 1.42 + math.cos(a) * .06, math.sin(a) * .06), (x * .86, 1.42 + math.cos(a) * .13, math.sin(a) * .13), .034, 'straw', n=4, steps=1, bone=b)
    return s


# ------------------------------------------------------------------ the ones that move as a whole
def cactus(name, spec, old=False):
    col = rich(spec['color'])
    s = start(name)
    s.paint('hide', 'cloth', col, stripes=lt(col, .25), stripe_n=14, brush=.2); s.paint('spine', 'plain', C(.97, .92, .70)); s.paint('bloom', 'leaf', C(.98, .36, .52), color2=C(1, .82, .4), veins=False); s.paint('dark', 'plain', C(.12, .10, .08)); s.paint('hat', 'cloth', C(.44, .28, .17)); s.paint('band', 'leather', C(.75, .2, .15)); s.paint('root', 'wood', C(.5, .36, .22), grain='t'); s.paint('moust', 'straw', C(.88, .82, .66), grain='x')
    rib = dict(shape=lambda a, p: p * (1 + .075 * math.cos(a * 9)))
    H = 1.9 if not old else 2.0
    s.loft([((0, .16, 0), .30, .28), ((0, .40, 0), .42, .38, rib), ((0, .90, 0), .46, .42, rib), ((0, 1.38, 0), .42, .38, rib), ((0, H - .18, 0), .30, .28, rib), ((0, H, 0), .10, .10)], 'hide', n=18, bone='Bob')
    arms = [((1, .84), (1.45, .95), (1.55, 1.42)), ((-1, 1.05), (-1.4, 1.10), (-1.5, 1.66))] + ([((1, 1.36), (1.32, 1.46), (1.36, 1.92)), ((-1, .62), (-1.42, .60), (-1.52, .94))] if old else [])
    for a, b, c in arms:
        P = bend([(a[0] * .36, a[1], 0), (b[0] * .52, b[1], -.02), (c[0] * .54, c[1], -.04)], 5)
        s.tube(P, [.17, .175, .17, .165, .15, .06], 'hide', n=10, bone='Bob')
        for i in range(8):
            p = P[1 + i % 4]; q = vec(math.sin(i * 2.4), .2, math.cos(i * 2.4))
            s.spike(p + q * .15, p + q * .25, .016, 'spine', n=3, steps=1, bone='Bob')
        for i in range(5):
            with s.at(P[-1], euler(0, i * 72, 0) @ euler(50, 0, 0)):
                s.slab([(-.03, 0), (.03, 0), (.055, .08), (0, .15), (-.055, .08)], .014, 'bloom', bulge=.01, bone='Bob')
    for i in range(34):
        a = i * 2.4; y = .30 + (H - .5) * (i / 34)
        r = curve([(0, .36), (.3, .46), (.6, .43), (1, .28)], i / 34)
        d = vec(math.sin(a), 0, -math.cos(a))
        if not (d[2] < -.72 and 1.0 < y < 1.65):
            s.spike(d * r + [0, y, 0], d * (r + .12) + [0, y + .03, 0], .016, 'spine', n=3, steps=1, bone='Bob')
    eyes(s, (.150, 1.42, -.345), .088, C(.75, .45, .15), lid=.44, out=.2, bone='Bob', tilt=22)
    s.blob((0, 1.285, -.44), (.085, .075, .08), 'hide', n=8, k=4, bone='Bob')
    s.slab([(-.19, .04), (-.09, -.005), (.09, -.005), (.19, .04), (.13, -.07), (-.13, -.07)], .05, 'dark', c=(0, 1.10, -.425), bone='Bob')
    if old:
        for x in (-1, 1):
            s.tube([(0, 1.19, -.47), (x * .15, 1.17, -.49), (x * .33, 1.02, -.42)], [.03, .075, .005], 'moust', n=5, bone='Bob'); s.tube([(x * .06, 1.55, -.42), (x * .16, 1.59, -.42), (x * .27, 1.55, -.34)], [.02, .045, .01], 'moust', n=5, bone='Bob')
        for i in range(5):
            s.tube([(-.16 + .08 * i, 1.00, -.44), (-.18 + .09 * i, .72, -.52), (-.14 + .07 * i, .48 + .04 * (i % 2), -.48)], [.05, .06, .004], 'moust', n=5, bone='Bob')
    k = 1.0 if not old else 1.15
    with s.at((0, H - .07, 0), (-6, 0, 8 if not old else -5)):
        s.lathe([(.24 * k, .0), (.56 * k, -.03), (.60 * k, .03), (.27 * k, .035), (.25 * k, .22), (.18 * k, .31), (.05, .26)], 'hat', n=13, cap0=False, bone='Bob'); s.belt((0, .075, 0), .268 * k, .268 * k, .055, .008, 'band', n=13, bone='Bob')
    for x, z in ((.24, -.12), (-.24, -.12), (0, .24)):
        s.tube([(x * .6, .22, z * .6), (x * 1.2, .14, z * 1.4), (x * 1.8, .02, z * 2.2)], [.15, .11, .02], 'root', n=6, bone='Bob')
    s.size = 1.3
    return s


def tumbleweed(name, spec):
    s = start(name)
    s.paint('twig', 'wood', C(.76, .58, .32), grain='t'); s.paint('twig2', 'wood', C(.56, .40, .22), grain='t'); s.paint('hide', 'straw', C(.70, .54, .30), grain='x'); s.paint('dark', 'plain', C(.16, .10, .07)); s.paint('leaf', 'leaf', C(.62, .66, .30), color2=C(.86, .80, .44))
    c = vec(0, .78, 0)
    s.blob(c, .50, 'dark', n=9, k=6, bone='Bob')
    rng = np.random.default_rng(4)
    for i in range(20):            # hoops of bramble wound every way
        r = euler(*rng.uniform(0, 360, 3)); R = rng.uniform(.52, .74); a0 = rng.uniform(0, 6)
        P = [c + r @ vec(math.cos(a0 + k * .62) * R * (1 + .06 * (-1) ** k), math.sin(a0 + k * .62) * R, .05 * math.sin(k * 2)) for k in range(8)]
        s.tube(P, [.008, .030, .036, .034, .036, .034, .028, .004], 'twig' if i % 3 else 'twig2', n=4, bone='Bob')
        d = (P[4] - c) / np.linalg.norm(P[4] - c)
        s.spike(P[4], P[4] + d * .18 + [.05, .04, 0], .022, 'twig', n=3, steps=1, bone='Bob')
    for i in range(9):
        a = i * 2.4; e = -.6 + .15 * i
        with s.at(c + vec(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)) * .66, euler(0, math.degrees(a), 0) @ euler(50, 0, 0)):
            s.slab([(0, 0), (.035, .06), (0, .16), (-.035, .06)], .012, 'leaf', bulge=.006, bone='Bob')
    eyes(s, (.185, .90, -.545), .125, C(.35, .55, .25), lid=.36, out=.2, bone='Bob', tilt=20)
    s.slab([(-.22, .07), (-.13, .0), (-.05, .04), (.04, -.01), (.13, .03), (.22, .07), (.15, -.09), (0, -.05), (-.14, -.10)], .06, 'dark', c=(0, .60, -.585), bone='Bob')
    return s


def arm_of_suckers(s, pts, r0, r1, arm=0, joints=6, n=9, steps=12, inward=(0, 0, -1)):
    """A tentacle along a path, on a chain of joints of its own (A0J0 > A0J1 > ...) that the game sways."""
    P = bend(pts, steps)
    R = [(0, r0), (.5, lerp(r0, r1, .55)), (1, .01)]
    at = np.array(P)
    for j in range(joints):
        s.bone('A%dJ%d' % (arm, j), curve([(i / steps, p) for i, p in enumerate(P)], j / joints), 'A%dJ%d' % (arm, j - 1) if j else 'Bob')

    def held(p):
        d = np.linalg.norm(at - p, axis=1); i = int(d.argmin())
        i = min(max(i, 1), steps - 1); t = at[i + 1] - at[i - 1]
        u = (i + float(np.dot(p - at[i], t) / np.dot(t, t)) * 2) / steps * joints - .5        # half way along a length it is all that joint's
        a = int(np.clip(math.floor(u), 0, joints - 1)); b = min(a + 1, joints - 1); k = float(np.clip(u - a, 0, 1))
        return [('A%dJ%d' % (arm, a), 1 - k), ('A%dJ%d' % (arm, b), k)] if a != b and k > .01 else [('A%dJ%d' % (arm, a), 1.0)]
    s.tube(P, R, 'hide', n=n, bone=held)
    for i in range(1, steps):
        t = P[i + 1] - P[i - 1]; t /= np.linalg.norm(t)
        d = np.array(inward, float); d -= t * np.dot(d, t); d /= np.linalg.norm(d) + 1e-9
        r = curve(R, i / steps); sd = np.cross(t, d)
        for q in (-1, 1):
            p = P[i] + d * r * .86 + sd * q * r * .42
            s.tube([p, p + d * r * .20], [r * .30, r * .22], 'suck', n=7, bone=held(P[i])[0][0], cap1='cup')
    return P


def kraken(name, spec):
    s = start(name)
    belly = C(.92, .62, .66)
    s.paint('hide', 'skin', C(.42, .22, .50), spots=C(.64, .36, .68), spotfreq=6.0, belly=C(.58, .32, .58)); s.paint('suck', 'skin', belly); s.paint('cup', 'plain', dk(belly, .35)); s.paint('dark', 'plain', C(.12, .06, .12)); s.paint('beak', 'plain', C(.24, .17, .16), edge=.8); s.paint('glowspot', 'glow', C(.35, 1, .85)); s.paint('barn', 'stone', C(.78, .76, .72)); s.paint('gold', 'metal', C(.95, .74, .28)); s.paint('chain', 'metal', C(.44, .42, .44), rust=C(.5, .3, .18))
    s.loft([((0, .40, 0), .62, .56), ((0, .70, -.02), .66, .60), ((0, 1.02, -.02), .56, .52), ((0, 1.36, .06), .62, .60), ((0, 1.80, .20), .66, .68), ((0, 2.24, .42), .52, .56), ((0, 2.56, .68), .28, .30), ((0, 2.70, .86), .06, .06)], 'hide', n=13, bone='Bob')
    eyes(s, (.36, 1.02, -.42), .185, C(1, .78, .16), slit=True, lid=.36, out=.25, bone='Bob', glow=.35, tilt=18)
    s.tube(bend([(0, .84, -.56), (0, .82, -.76), (0, .66, -.80)], 3), [.13, .115, .065, .002], 'beak', n=7, bone='Bob'); s.tube([(0, .68, -.54), (0, .62, -.68)], [.10, .02], 'beak', n=6, bone='Bob')
    for x in (-1, 1):              # great fins on the mantle
        s.sheet(lambda u, v, x=x: vec(x * (.52 + .55 * u * math.sin(v * math.pi)), lerp(1.55, 2.45, v) + .12 * u, lerp(.20, .62, v) + .16 * u), 4, 6, .05, 'hide', bone='Bob')
    for i in range(12):
        a = i * 2.4
        s.blob((math.sin(a) * .60, 1.45 + .08 * i, .16 + .05 * i - math.cos(a) * .52), .040, 'glowspot', n=6, k=3, bone='Bob')
    for i in range(8):             # eight arms, curling
        a = math.radians(22.5 + 45 * i); d = vec(math.sin(a), 0, -math.cos(a)); up = .75 + .35 * (i % 2)
        arm_of_suckers(s, [d * .40 + [0, .46, 0], d * .95 + [0, .22, 0], d * 1.45 + [0, .30, 0], d * 1.68 + [0, up, 0], d * 1.40 + [0, up + .32, 0], d * 1.22 + [0, up + .10, 0]], .20, .10, i, inward=(0, 1, 0), steps=11, n=8)
    for x, y, z in ((.40, 2.0, -.20), (-.52, 1.75, -.12), (.1, 2.35, .0)):
        s.tube([(x, y, z), (x * 1.08, y + .06, z - .08)], [.09, .055], 'barn', n=7, bone='Bob', cap1='dark')
    s.size = 1.25
    s.ringtube((0, 1.18, 0), .60, .040, 'chain', n=14, k=5, rot=(84, 0, 0), bone='Bob'); s.blob((.42, 1.10, -.46), (.09, .09, .02), 'gold', n=9, k=2, rot=(0, -40, 0), bone='Bob')
    return s


def tentacle(name, spec):
    s = start(name)
    s.paint('hide', 'skin', C(.46, .26, .52), spots=C(.66, .40, .70), spotfreq=8.0); s.paint('suck', 'skin', C(.94, .66, .68)); s.paint('cup', 'plain', C(.55, .28, .36)); s.paint('foam', 'plain', C(.86, .95, .98)); s.paint('glowspot', 'glow', C(.35, 1, .85))
    P = arm_of_suckers(s, [(0, 0, .06), (.04, .55, .14), (0, 1.15, .10), (-.05, 1.70, -.14), (0, 2.10, -.52), (.05, 2.02, -.92), (0, 1.72, -.96), (0, 1.66, -.76)], .30, .16, 0, 8, steps=15, n=10)
    s.size = 1.45
    for i in range(1, 11, 2):
        s.blob(P[i] + [.0, .02, curve([(0, .30), (.6, .2), (1, .05)], i / 15) * .92], .035, 'glowspot', n=6, k=3, bone='A0J%d' % min(7, i * 8 // 15))
    for i in range(10):
        a = i * math.tau / 10
        s.blob((math.sin(a) * .38, .03, math.cos(a) * .38), (.13, .07 + .03 * (i % 2), .12), 'foam', n=6, k=3, bone='Bob')
    return s


def locomotive(name, spec, ghost=False):
    """An armoured engine with a face (or its ghost), nose on to you, wheels on the ground."""
    s = start(name)
    body, trim, light = (C(.26, .26, .33), C(.66, .12, .13), C(1, .62, .2)) if not ghost else (C(.24, .50, .48), C(.52, .78, .68), C(.55, 1, .85))
    s.paint('hull', 'metal', body, rust=C(.45, .27, .18) if not ghost else dk(body, .35), rust_at=.64); s.paint('band', 'metal', trim, rivets=(16, [.5])); s.paint('iron', 'metal', C(.20, .20, .25) if not ghost else dk(body, .4)); s.paint('brass', 'metal', BRASS if not ghost else lt(body, .4)); s.paint('lamp', 'glow', light, hot=lt(light, .75)); s.paint('dark', 'plain', C(.08, .07, .1)); s.paint('fire', 'glow', C(1, .38, .08) if not ghost else light)
    s.paint('tooth', 'metal', C(.74, .75, .80) if not ghost else lt(body, .6)); s.paint('smoke', 'glow', C(.6, 1, .9), glow=.5)
    with s.at((0, 1.22, 0), (90, 0, 0)):                   # the boiler, lying along Z
        s.lathe([(.0, -1.52), (.50, -1.50), (.60, -1.42), (.62, -1.0), (.62, .60)], 'hull', n=14, bone='Bob')
        for z in (-1.30, -.70, -.10, .48):
            s.belt((0, z, 0), .625, .625, .10, .020, 'band', n=14, bone='Bob')
    for x in (-1, 1):                                      # headlamp eyes under iron brows
        s.tube([(x * .25, 1.44, -1.44), (x * .25, 1.44, -1.62)], [.17, .185], 'brass', n=11, bone='Bob', cap1='lamp')
        s.box((x * .25, 1.62, -1.60), (.42, .09, .22), 'iron', rot=(8, 0, x * 20), bevel=.02, bone='Bob')
        s.box((x * .66, .86, -.20), (.12, .30, 2.2), 'hull', bevel=.03, bone='Bob')
        for z in (-.95, -.25, .45):                        # wheels and the rod between them
            with s.at((x * .60, .42, z), (0, 0, 90)):
                s.lathe([(.12, .10), (.36, .08), (.42, .05), (.42, -.05), (.34, -.07), (.12, -.09)], 'iron', n=12, bone='Bob'); s.lathe([(.0, -x * .13), (.10, -x * .10)], 'brass', n=8, bone='Bob')
        s.box((x * .74, .42, -.25), (.05, .09, 1.6), 'brass', bevel=.01, bone='Bob')
        s.tube([(x * .74, .60, -1.25), (x * .74, .60, -.80)], .13, 'hull', n=9, bone='Bob')
        s.box((x * .63, 1.75, 1.05), (.03, .42, .44), 'fire', bone='Bob'); s.box((x * .36, 1.86, .58), (.30, .28, .03), 'fire', bone='Bob')
        for i in range(4):
            s.spike((x * .62, 1.55, -1.2 + .5 * i), (x * .84, 1.68, -1.15 + .5 * i), .06, 'tooth', n=4, steps=1, bone='Bob')
    s.slab([(-.36, .10), (-.20, .16), (.20, .16), (.36, .10), (.30, -.10), (0, -.16), (-.30, -.10)], .10, 'dark', c=(0, 1.04, -1.48), bone='Bob'); s.slab([(-.28, .06), (.28, .06), (.22, -.06), (0, -.10), (-.22, -.06)], .06, 'fire', c=(0, 1.04, -1.51), bone='Bob')
    for i in range(7):
        q = -.27 + .09 * i
        s.spike((q, 1.17 - .03 * (q / .3) ** 2, -1.55), (q, 1.05, -1.57), .038, 'tooth', n=4, steps=1, bone='Bob'); s.spike((q + .03, .90, -1.55), (q + .03, 1.01, -1.57), .034, 'tooth', n=4, steps=1, bone='Bob')
    for i in range(9):                                     # the cowcatcher, jutting like a jaw
        q = -1 + .25 * i
        s.tube([(q * .52, .74, -1.40), (q * .62, .10, -2.02 + .42 * abs(q))], [.050, .040], 'tooth', n=4, bone='Bob')
    s.tube([(-.64, .10, -1.60), (0, .10, -2.02), (.64, .10, -1.60)], .055, 'iron', n=5, bone='Bob')
    with s.at((0, 1.80, -1.05)):
        s.lathe([(.14, 0), (.15, .25), (.20, .42), (.30, .58), (.31, .66), (.20, .64)], 'iron', n=11, bone='Bob', cap1='fire'); s.belt((0, .56, 0), .30, .30, .06, .014, 'band', n=11, bone='Bob')
    with s.at((0, 1.80, -.35)):
        s.lathe([(.22, 0), (.23, .16), (.14, .28), (0, .32)], 'brass', n=10, bone='Bob')
    s.box((0, 1.50, 1.05), (1.24, 1.30, .92), 'hull', bevel=.06, bone='Bob'); s.box((0, 2.22, 1.05), (1.44, .14, 1.16), 'band', bevel=.05, bone='Bob')
    if ghost:
        for i in range(8):
            a = i * 2.4
            s.tube(bend([(math.sin(a) * .5, .5 + .1 * (i % 3), 1.35), (math.sin(a) * .7, .7 + .2 * (i % 3), 1.9), (math.sin(a) * .5, 1.0 + .2 * (i % 4), 2.5)], 4), [.16, .19, .14, .08, .002], 'smoke', n=6, bone='Bob')
    s.size = 1.3
    return s


TABLE = {12: dummy, 37: lambda n, s: stony(n, s, 'ore'), 45: lambda n, s: stony(n, s, 'mesa'), 47: lambda n, s: stony(n, s, 'prime'), 64: lambda n, s: stony(n, s, 'slag'),
         65: lambda n, s: machine(n, s, 'bot'), 68: lambda n, s: machine(n, s, 'drill'), 81: lambda n, s: machine(n, s, 'colossus'), 84: jackpot,
         26: kraken, 27: tentacle, 28: tumbleweed, 32: cactus, 34: lambda n, s: cactus(n, s, True), 43: locomotive, 52: lambda n, s: locomotive(n, s, True)}


def palms(s):
    """Where a construct holds things: the far end of each of its arms, whatever that is (PalmL, PalmR; see Fighter.grips)."""
    V = np.array(s.v, float)
    for q, _ in SIDES:
        b = 'Arm' + q
        if b in s.bones and 'Palm' + q not in s.bones:
            P = V[[i for i, w in enumerate(s.w) if any(n == b and k > .5 for n, k in w)]]; far = np.linalg.norm(P - s.bones[b][1], axis=1); s.bones['Palm' + q] = (b, P[far > .84 * far.max()].mean(0))
    return s


def sculpt(name, spec):
    i = spec['id']
    for table in (TABLE, critters.TABLE):
        if i in table:
            return palms(table[i](name, spec)) if spec['school'] == 'Tech' else table[i](name, spec)
    if i in fighters.LOOKS:
        return fighters.sculpt(name, spec)
    raise KeyError('no design for monster %d (%s): add one to monsters.py, critters.py or fighters.py' % (i, spec['name']))
