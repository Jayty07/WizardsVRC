"""The creatures spells call up, sculpted from specs/summons.json: one a spell, in its school's colours and lit from inside. They have
the same joints as monsters (monsters.py), so the same clips move them; modelled facing -Z and turned about when finished.
"""
import math

import numpy as np

import critters
import fighters
from critters import SIDES, along, eyes, floater, four, paw
from fighters import folk
from monsters import golem_joints
from people import dk, lt
from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec


def bat_wing(s, side, x, root, span, rise, skin, bone, joint, fingers=4, drop=.75, back=.30, ragged=0.0):
    """A wing of skin stretched on fingers, from a shoulder out to a wrist and a claw."""
    root = np.array(root, float)
    wrist = root + vec(x * span * .46, rise, -.04)
    tips = [root + vec(x * span * lerp(1.0, .34, i / (fingers - 1)), lerp(rise * .55, -drop, (i / (fingers - 1)) ** 1.2), lerp(.10, back, i / (fingers - 1))) for i in range(fingers)]
    s.tube(bend([root, (root + wrist) / 2 + [0, .06, .03], wrist], 3), [.070, .055, .046, .040], bone, n=6, bone=joint)
    s.spike(wrist, wrist + vec(x * .02, .16, -.07), .030, bone, n=5, bone=joint)
    for t in tips:
        s.tube(bend([wrist, (wrist + t) / 2 + [x * .05, .07, 0], t], 3), [.034, .026, .018, .003], bone, n=5, bone=joint)
    edges = tips + [root + vec(x * .02, -drop * .45, back * .6)]
    for a, b in zip(edges[:-1], edges[1:]):         # skin between the fingers, scalloped at the edge
        n = 3
        pts = [wrist]
        for k in range(n + 1):
            u = k / n
            p = lerp(a, b, u)
            pts.append(lerp(p, wrist, .20 * math.sin(u * math.pi) + ragged * (k % 2)))
        v = np.array(pts); m = len(v)
        nor = np.cross(v[1] - v[0], v[-1] - v[0]); nor /= np.linalg.norm(nor) + 1e-9
        vv = np.concatenate([v + nor * .006, v - nor * .006])
        f, st = [], []
        for k in range(1, m - 1):
            f += [(0, k, k + 1), (m, m + k + 1, m + k)]
            st += [[(.5, 0), ((k - 1) / n, 1), (k / n, 1)], [(.5, 0), (k / n, 1), ((k - 1) / n, 1)]]
        for k in range(m):
            f.append((k, k + m, (k + 1) % m + m, (k + 1) % m)); st.append([(.5, 1)] * 4)
        s.mesh(v=vv, f=f, mat=skin, st=st, bone=joint)


def drake_head(s, at, k, pitch, joint, iris, horns=2, frill=0, beard=False, yaw=0.0, glow=.6):
    """A dragon's head at a point, k times about 40 cm long, looking down its nose by pitch."""
    with s.at(at, euler(pitch, yaw, 0), k, bone=joint):
        rs = [(.16, .02, .10, .10, .10), (.05, .04, .17, .15, .13), (-.08, .04, .165, .15, .10), (-.20, .00, .105, .10, .075), (-.36, -.02, .080, .075, .055, 2.8), (-.44, -.02, .055, .045, .035)]
        along(s, rs, 'hide', n=9)
        along(s, [(.02, -.09, .115, .035, .05), (-.12, -.115, .095, .03, .045), (-.30, -.110, .062, .02, .03), (-.40, -.10, .035, .012, .02)], 'belly', n=8)
        for x in (-1, 1):
            for z in (-.40, -.33, -.26, -.19):
                s.spike((x * (.050 - .10 * (z + .19) * -.3), -.055, z), (x * .055, -.115, z), .016, 'tooth', n=4, steps=1)
            s.blob((x * .036, .035, -.42), (.018, .014, .016), 'dark', n=5, k=2)
            s.tube([(x * .05, .165, -.02), (x * .13, .155, -.12), (x * .10, .10, -.22)], [.02, .032, .01], 'hide', n=5)     # brow
            s.blob((x * .120, .085, -.115), (.034, .030, .040), 'eye', n=7, k=4, rot=(0, 0, x * 20))
            s.blob((x * .138, .085, -.135), (.010, .026, .018), 'dark', n=5, k=3)
            for j in range(horns):
                b = vec(x * (.075 + .055 * j), .13 - .05 * j, .08)
                s.tube(bend([b, b + [x * .06, .10 - .05 * j, .16], b + [x * (.10 + .04 * j), .13 - .10 * j, .34]], 3), [.042, .034, .020, .002], 'horn', n=5)
            for j in range(frill):
                a = math.radians(70 - 42 * j)
                s.spike((x * .13, .04, .06), (x * (.13 + .24 * math.cos(a)), .04 + .24 * math.sin(a), .18), .050, 'fin', n=4, steps=1, flat=(1, .4))
        if beard:
            for q in (-.03, .03):
                s.spike((q, -.15, -.24), (q * 1.5, -.33, -.16), .030, 'fin', n=4)


def dragon_paints(s, hide, belly, horn, eye, fin, skin, glow=0.0):
    s.paint('hide', 'scales', hide, belly=belly, freq=12.0, glow=glow); s.paint('belly', 'scales', belly, freq=9.0); s.paint('horn', 'plain', horn, brush=.3); s.paint('tooth', 'plain', C(.98, .95, .86)); s.paint('dark', 'plain', C(.06, .05, .10))
    s.paint('eye', 'glow', eye, hot=C(1, 1, 1)); s.paint('fin', 'leaf', fin, color2=lt(fin, .4), veins=False, tip=.3); s.paint('skin', 'leaf', skin, color2=lt(skin, .35), veins=False, tip=.2); s.paint('claw', 'plain', lt(horn, .3))


# ------------------------------------------------------------------ fire
def pyre_hawk(name, spec):
    s = critters.stormhawk(name, dict(color=[.92, .34, .10]))
    s.paint('plume', 'fur', C(.92, .32, .08), belly=C(1, .78, .24), freq=22.0, glow=.35); s.paint('dark', 'glow', C(1, .62, .12), cool=C(.9, .2, .05)); s.paint('feather', 'leaf', C(.80, .16, .06), color2=C(1, .84, .25), c0=.35, c1=.8, tip=.3, veins=False, glow=.45); s.paint('beak', 'plain', C(.24, .12, .12)); s.paint('bolt', 'glow', C(1, .6, .12), hot=C(1, .95, .6))
    for i in range(5):             # flames for a crest and a train
        a = (i - 2) * 14
        s.tube(bend([(0, 1.06, .50), (math.sin(math.radians(a)) * .5, .96, .98), (math.sin(math.radians(a)) * .75, 1.10, 1.50 + .10 * (i % 2))], 4), [.06, .085, .07, .035, .002], 'bolt', n=5, flat=(1, .45), bone='Hips')
    return s


def behemoth(name, spec):
    """A horned, hunched beast of cooling rock, its cracks and its back alight."""
    s = golem_joints(name, .72, (0, 1.32, -.42), (.62, 1.34, -.05), (.30, .70, .05))
    s.paint('rock', 'stone', C(.24, .17, .18), veins=C(1, .46, .06), crack=5.5); s.paint('hide', 'stone', C(.30, .20, .19), veins=C(1, .5, .08), crack=8); s.paint('lava', 'glow', C(1, .42, .05), hot=C(1, .92, .5)); s.paint('horn', 'plain', C(.14, .10, .12), edge=.8); s.paint('dark', 'plain', C(.08, .05, .06))
    s.loft([((0, .70, .06), .34, .30), ((0, .98, .02), .52, .46), ((0, 1.30, -.04), .70, .58), ((0, 1.56, .02), .58, .50), ((0, 1.70, .06), .26, .26)], 'rock', n=10, power=2.6, bone='Hips', crease=30)
    with s.at((0, 1.30, -.58), (12, 0, 0), bone='Head'):
        along(s, [(.16, .02, .22, .20, .20), (-.02, .05, .27, .22, .22), (-.20, -.02, .23, .16, .20), (-.38, -.08, .17, .10, .13), (-.44, -.09, .08, .05, .06)], 'hide', n=8, power=3.0)
        s.slab([(-.15, .02), (.15, .02), (.11, -.07), (-.11, -.07)], .06, 'lava', c=(0, -.12, -.40))
        for x in (-1, 1):
            s.tube(bend([(x * .20, .12, .02), (x * .48, .18, .02), (x * .60, .42, -.16), (x * .50, .60, -.38)], 5), [.105, .10, .085, .062, .036, .002], 'horn', n=7)
            s.box((x * .12, .085, -.27), (.11, .05, .05), 'lava', rot=(0, -x * 20, x * 24)); s.box((x * .12, .145, -.25), (.18, .06, .12), 'rock', rot=(0, -x * 14, x * 22), bevel=.015)
            for i in range(2):
                s.spike((x * (.05 + .07 * i), -.17, -.40), (x * (.05 + .07 * i), -.06, -.43), .028, 'horn', n=4, steps=1)
    for i in range(6):
        z = -.18 + .11 * i; y = 1.70 - .05 * i
        s.spike((0, y - .12, z), (0, y + .26 - .03 * abs(i - 2), z + .14), .11, 'horn' if i % 2 else 'lava', n=5, steps=1, bone='Hips')
    for side, x in SIDES:
        b, l = 'Arm' + side, 'Leg' + side
        s.tube(bend([(x * .58, 1.42, -.04), (x * .86, 1.18, -.08), (x * .86, .78, -.26), (x * .80, .42, -.38)], 5), [.22, .24, .19, .18, .22, .20], 'rock', n=8, power=2.6, bone=b, crease=30)
        for k in (-1, 0, 1):
            s.spike((x * .80 + k * .12, .40, -.46), (x * .80 + k * .15, .16, -.60), .065, 'horn', n=5, steps=1, bone=b)
        s.gem((x * .74, 1.52, -.02), .12, .40, 'lava', n=5, rot=(0, 0, -x * 30), bone=b)
        s.tube([(x * .28, .80, .06), (x * .36, .46, -.06), (x * .36, .14, .02)], [.22, .19, .19], 'rock', n=8, power=2.6, bone=l, crease=30); s.blob((x * .36, .09, -.06), (.22, .10, .28), 'hide', n=8, k=3, power=2.8, bone=l)
    return s


# ------------------------------------------------------------------ ice
def wyvern(name, spec):
    s = floater(name, 1.2, (.20, .16), True, (.42, -.62))
    dragon_paints(s, C(.44, .70, .92), C(.92, .97, 1), C(.90, .97, 1), C(.4, .95, 1), C(.74, .93, 1), C(.62, .84, .98), glow=.12)
    s.paint('ice', 'gem', C(.70, .92, 1), glow=.4)
    s.tube(bend([(0, 1.52, -.56), (0, 1.40, -.34), (0, 1.20, -.06), (0, 1.08, .26), (0, .98, .50)], 7), [.11, .13, .18, .24, .25, .20, .14, .09], 'hide', n=9, bone=lambda p: 'Head' if p[2] < -.36 else 'Hips')
    drake_head(s, (0, 1.62, -.70), 1.0, 14, 'Head', None, horns=2, frill=2)
    s.tube(bend([(0, .98, .46), (.03, .82, .80), (-.05, .62, 1.10), (.05, .70, 1.50)], 7), [(0, .10), (.6, .055), (1, .006)], 'hide', n=7, bone='Tail')
    s.gem((.05, .71, 1.58), .10, .36, 'ice', n=4, rot=(80, 0, 0), bone='Tail')
    for i in range(7):
        p = curve([(0, (0, 1.62, -.44)), (.35, (0, 1.40, -.02)), (.7, (0, 1.28, .26)), (1, (0, 1.06, .56))], i / 6)
        s.gem(p, .045, .22 + .05 * math.sin(i), 'ice', n=4, rot=(28, 0, 0), bone='Hips' if i else 'Head')
    for side, x in SIDES:
        bat_wing(s, side, x, (x * .16, 1.32, -.02), 1.45, .52, 'skin', 'hide', 'Wing' + side)
        s.tube([(x * .13, 1.02, .22), (x * .20, .80, .12), (x * .17, .62, .26)], [.10, .06, .04], 'hide', n=6, bone='Hips')
        for k in (-1, 0, 1):
            s.spike((x * .17, .62, .26), (x * .17 + k * .06, .52, .14), .024, 'claw', n=4, bone='Hips')
    return s


def ice_colossus(name, spec):
    s = golem_joints(name, .74, (0, 1.62, -.10), (.56, 1.48, 0), (.24, .72, 0))
    s.paint('ice', 'gem', C(.52, .80, 1), glow=.28); s.paint('snow', 'stone', C(.93, .96, 1), crack=7); s.paint('deep', 'gem', C(.24, .48, .90), glow=.2); s.paint('eye', 'glow', C(.7, 1, 1)); s.paint('dark', 'plain', C(.10, .20, .42))
    rng = np.random.default_rng(12)

    def shard(c, r, h, mat, bone, rot=(0, 0, 0)):
        s.gem(c, r, h, mat, n=6, rot=rot, bone=bone)
    shard((0, 1.22, 0), .46, 1.05, 'ice', 'Hips'); shard((.26, 1.32, .02), .30, .85, 'deep', 'Hips', (0, 0, -22)); shard((-.26, 1.32, .02), .30, .85, 'deep', 'Hips', (0, 0, 22)); s.blob((0, .84, 0), (.34, .20, .27), 'snow', n=8, k=4, power=2.8, bone='Hips')
    for i in range(7):             # a rampart of icicles over its shoulders
        a = (i - 3) / 3
        shard((a * .58, 1.70 + .12 * (1 - a * a), .12), .085, .62 - .22 * abs(a), 'ice', 'Hips', (14, 0, -a * 40))
    shard((0, 1.80, -.14), .19, .52, 'ice', 'Head'); s.blob((0, 1.90, -.10), (.19, .10, .19), 'snow', n=8, k=3, bone='Head')
    for side, x in SIDES:
        b, l = 'Arm' + side, 'Leg' + side
        s.box((x * .075, 1.80, -.305), (.09, .035, .04), 'eye', rot=(0, -x * 25, x * 18), bone='Head')
        s.blob((x * .68, 1.50, 0), (.24, .22, .24), 'snow', n=8, k=4, power=2.8, bone=b); shard((x * .80, 1.12, -.02), .17, .60, 'ice', b, (0, 0, x * 8)); shard((x * .88, .66, -.10), .24, .70, 'deep', b, (0, 0, x * 5))
        for k in (-1, 0, 1):
            s.spike((x * .88 + k * .10, .48, -.20), (x * .88 + k * .12, .20, -.30), .055, 'ice', n=4, steps=1, bone=b)
        shard((x * .27, .50, 0), .18, .60, 'ice', l); s.blob((x * .28, .13, -.05), (.24, .15, .30), 'snow', n=8, k=4, power=2.8, bone=l)
    return s


# ------------------------------------------------------------------ storm
def hare(name, spec):
    s = four(name, .58, 0, (0, .86, -.40), (0, .66, .48), (.15, .52, -.30), (.24, .55, .28))
    s.paint('hide', 'fur', C(.48, .36, .86), belly=C(.90, .88, 1), freq=26.0); s.paint('bolt', 'glow', C(1, .92, .35), hot=C(1, 1, .9)); s.paint('inner', 'glow', C(.72, .62, 1), glow=.6); s.paint('claw', 'plain', C(.95, .92, 1)); s.paint('nose', 'plain', C(.98, .6, .8)); s.paint('cream', 'fur', C(.92, .90, 1), freq=30.0)
    along(s, [(.54, .66, .12, .12, .12), (.38, .68, .28, .28, .26), (.10, .70, .28, .28, .25), (-.18, .70, .20, .21, .21), (-.36, .76, .13, .14, .14)], 'hide', bone='Hips')
    along(s, [(-.30, .90, .12, .12, .12), (-.44, .95, .185, .18, .17), (-.60, .92, .155, .13, .13), (-.72, .88, .07, .06, .06)], 'hide', bone='Head')
    s.blob((0, .89, -.735), (.035, .028, .028), 'nose', n=6, k=3, bone='Head')
    for side, x in SIDES:          # ears like lightning
        pts = [(x * .07, 1.08, -.40), (x * .12, 1.34, -.28), (x * .20, 1.30, -.24), (x * .24, 1.62, -.10), (x * .31, 1.58, -.06), (x * .33, 1.86, .06)]
        s.tube(pts, [.045, .075, .070, .062, .045, .002], 'hide', n=5, flat=(1, .45), bone='Head'); s.tube([np.array(p) + [0, .0, -.035] for p in pts], [.012, .035, .030, .028, .020, .001], 'bolt', n=4, flat=(1, .5), bone='Head')
        s.spike((x * .10, .90, -.62), (x * .32, .96, -.60), .010, 'claw', n=3, steps=1, bone='Head')
        s.tube([(x * .14, .62, -.28), (x * .15, .34, -.34), (x * .15, .08, -.36)], [.085, .055, .045], 'hide', n=6, bone='LegF' + side); paw(s, (x * .15, .05, -.40), .058, 'LegF' + side, 'cream')
        s.blob((x * .26, .56, .26), (.13, .26, .26), 'hide', n=8, k=5, bone='LegB' + side); s.tube([(x * .28, .36, .36), (x * .28, .10, .42), (x * .28, .06, .06)], [.085, .06, .062], 'hide', n=6, bone='LegB' + side)
        s.tube([(x * .30, .72, .30), (x * .335, .60, .18), (x * .35, .66, .10), (x * .34, .46, -.02)], [.002, .024, .020, .002], 'bolt', n=3, bone='LegB' + side)
    eyes(s, (.125, .99, -.555), .062, C(1, .85, .3), lid=.22, out=.6, tilt=20)
    s.blob((0, .74, .60), .125, 'cream', n=7, k=4, bone='Tail')
    for i in range(5):
        s.spike((0, .78, .62), (.16 * math.sin(i * 1.3), .92 + .07 * (i % 2), .78 + .05 * i), .035, 'bolt', n=4, steps=1, bone='Tail')
    return s


def serpent(name, spec):
    """A storm serpent hanging in the air in an S, finned like a banner."""
    s = floater(name, 1.2, (.14, .20), True, (.52, -.52))
    dragon_paints(s, C(.42, .32, .84), C(.90, .86, 1), C(1, .90, .45), C(1, .95, .4), C(.98, .82, .36), C(.72, .60, 1), glow=.12)
    s.paint('bolt', 'glow', C(1, .92, .35), hot=C(1, 1, .9))
    P = bend([(0, 1.74, -.54), (0, 1.58, -.22), (0, 1.22, -.04), (.12, .92, .20), (-.16, .74, .58), (.16, .62, .98), (-.10, .74, 1.38), (.02, 1.06, 1.66)], 18)
    s.tube(P, [(0, .11), (.15, .15), (.35, .20), (.6, .16), (1, .012)], 'hide', n=9, bone=lambda p: 'Head' if p[2] < -.34 else ('Tail' if p[2] > .32 else 'Hips'))
    drake_head(s, (0, 1.80, -.68), 1.05, 10, 'Head', None, horns=2, frill=3, beard=True)
    for i in range(1, 17):         # a sail down its back
        a, u = P[i], i / 17
        h = .10 + .22 * math.sin(min(1, u * 1.15) * math.pi)
        up = np.cross(P[min(18, i + 1)] - P[i - 1], [1, 0, 0]); up /= np.linalg.norm(up) + 1e-9
        up = up if up[1] > -.2 else -up
        s.spike(a + up * .08, a + up * (.10 + h) + [0, 0, .08], .085, 'fin', n=4, steps=1, flat=(.35, 1), bone='Head' if a[2] < -.34 else ('Tail' if a[2] > .32 else 'Hips'))
    for side, x in SIDES:
        with s.at((x * .15, 1.34, -.06), euler(0, x * 24, 0) @ euler(0, 0, -x * 74)):
            s.slab([(-.05, 0), (.05, 0), (.22, .34), (.10, .40), (.16, .62), (.02, .56), (0, .80), (-.08, .52), (-.18, .54), (-.12, .30)], .018, 'fin', bulge=.010, bone='Wing' + side)
        s.tube(bend([(x * .07, 1.74, -1.0), (x * .30, 1.70, -1.10), (x * .52, 1.88, -.94)], 4), [.018, .016, .012, .007, .002], 'bolt', n=4, bone='Head')
    s.tube([(.02, 1.06, 1.66), (.14, 1.22, 1.70), (.04, 1.30, 1.78), (.16, 1.52, 1.86)], [.012, .034, .028, .002], 'bolt', n=3, bone='Tail')
    return s


def leviathan(name, spec):
    """A whale of the storm: a cloud on its back, lightning in its throat."""
    s = floater(name, 1.2, (.42, -.06), True, (.06, -.55))
    s.paint('hide', 'skin', C(.34, .30, .70), belly=C(.86, .84, 1), spots=C(.58, .50, .94), spotfreq=7.0); s.paint('fin', 'skin', C(.28, .24, .60), belly=C(.62, .56, .92)); s.paint('cloud', 'stone', C(.86, .84, .98), crack=3); s.paint('bolt', 'glow', C(1, .92, .35), hot=C(1, 1, .9)); s.paint('groove', 'cloth', C(.88, .86, 1), stripes=C(.62, .56, .92), stripe_n=9); s.paint('barn', 'gem', C(1, .9, .5), glow=.5)
    along(s, [(1.30, 1.18, .10, .09, .09), (.96, 1.16, .22, .20, .20), (.50, 1.16, .42, .38, .40), (.0, 1.18, .52, .44, .50), (-.50, 1.18, .50, .38, .44), (-.90, 1.16, .40, .27, .30), (-1.10, 1.14, .24, .15, .16), (-1.16, 1.14, .08, .05, .05)], 'hide', n=12, bone=lambda p: 'Tail' if p[2] > .62 else 'Hips')
    along(s, [(.10, .90, .30, .10, .26), (-.42, .88, .42, .12, .24), (-.86, .92, .36, .10, .18), (-1.10, 1.0, .20, .06, .09)], 'groove', n=10, bone='Head')
    eyes(s, (.42, 1.14, -.72), .062, C(1, .9, .35), lid=.34, out=1.2, tilt=10)
    for i in range(9):             # weather gathered on its back
        a = i * 2.4
        s.blob((math.sin(a) * .26, 1.60 + .06 * math.cos(a * 1.7), .20 - .32 * math.cos(a)), .20 + .05 * (i % 3), 'cloud', n=7, k=4, bone='Hips')
    for side, x in SIDES:
        s.tube(bend([(x * .42, 1.04, -.16), (x * .86, .84, .06), (x * 1.26, .92, .40)], 5), [.17, .19, .17, .13, .08, .01], 'fin', n=7, flat=(1.5, .35), up=(0, 1, 0), bone='Wing' + side)
        s.tube(bend([(x * .04, 1.18, 1.24), (x * .34, 1.26, 1.44), (x * .62, 1.18, 1.76)], 4), [.07, .15, .14, .08, .005], 'fin', n=6, flat=(1.4, .35), bone='Tail')
        s.tube([(x * .20, 1.42, -.10), (x * .46, 1.10, -.02), (x * .40, 1.02, .06), (x * .62, .60, .10)], [.003, .032, .026, .002], 'bolt', n=3, bone='Hips')
        for k in range(3):
            s.gem((x * (.40 - .04 * k), 1.36 - .02 * k, -.50 - .14 * k), .035, .08, 'barn', n=5, bone='Hips')
    return s


def maelstrom_eye(name, spec):
    s = floater(name, 1.3, None, True, (0, -.45))
    s.paint('white', 'plain', C(.96, .94, 1), brush=.2, edge=0); s.paint('cloud', 'cloth', C(.46, .38, .82), stripes=C(.74, .66, 1), stripe_way='along', stripe_n=6); s.paint('dark', 'plain', C(.22, .16, .46)); s.paint('bolt', 'glow', C(1, .92, .35), hot=C(1, 1, .9)); s.paint('hide', 'skin', C(.36, .28, .68))
    s.blob((0, 1.30, 0), .50, 'white', n=14, k=9, bone='Hips', detail=1.8)

    def iris(t, names):
        m = (t.mat == names.index('white')) & (t.P[:, 2] < 0)
        r = np.hypot(t.P[:, 0], t.P[:, 1] - 1.30); a = np.arctan2(t.P[:, 1] - 1.30, t.P[:, 0])
        swirl = np.sin(a * 5 + r * 34)
        for lim, c in ((.36, C(.20, .12, .42)), (.335, C(.62, .34, 1))):
            t.rgb[m & (r < lim)] = c
        t.rgb[m & (r < .335) & (swirl > .3)] = C(1, .88, .36); t.glow[m & (r < .335)] = .7
        t.rgb[m & (np.abs(t.P[:, 0]) * 2.6 + np.abs(t.P[:, 1] - 1.30) < .24)] = C(.04, .02, .08); t.glow[m & (np.abs(t.P[:, 0]) * 2.6 + np.abs(t.P[:, 1] - 1.30) < .24)] = 0
        t.rgb[m & (np.hypot(t.P[:, 0] + .13, t.P[:, 1] - 1.43) < .055)] = C(1, 1, 1)
    s.decal(iris)
    s.blob((0, 1.36, .015), (.555, .54, .545), 'hide', n=13, k=8, bone='Hips', shape=lambda p: np.array([p[0], p[1] if p[2] > -.1 else max(p[1], .20 + .30 * abs(p[0])), p[2]]) if p[2] < .1 else p)
    for k in range(3):             # storm bands winding round it
        P = [vec(math.sin(k * 2.09 + i * .52) * (.70 + .10 * i / 9), 1.30 + .34 * math.sin(k * 2.09 + i * .52 + .8) * (1 - .2 * k), math.cos(k * 2.09 + i * .52) * (.70 + .10 * i / 9)) for i in range(10)]
        s.tube(P, [.003, .06, .10, .13, .14, .14, .12, .09, .05, .003], 'cloud', n=6, bone='Hips')
    for i in range(6):             # and trailing below, and forks of lightning
        a = i * math.tau / 6
        s.tube(bend([(math.sin(a) * .30, .92, math.cos(a) * .30), (math.sin(a + .5) * .42, .62, math.cos(a + .5) * .42), (math.sin(a + 1.1) * .22, .28 + .06 * (i % 2), math.cos(a + 1.1) * .22)], 5), [.09, .10, .08, .06, .035, .002], 'cloud' if i % 2 else 'hide', n=5, bone='Tail')
        s.tube([vec(math.sin(a + .3) * .56, 1.62, math.cos(a + .3) * .56) + vec(math.sin(a) * .13 * j, .13 * j, math.cos(a) * .13 * j) + vec(.07 * (-1) ** j, 0, 0) for j in range(4)], [.004, .030, .024, .002], 'bolt', n=3, bone='Hips')
    return s


# ------------------------------------------------------------------ life
def grove_stag(name, spec):
    s = four(name, .98, 0, (0, 1.34, -.56), (0, 1.08, .56), (.15, .92, -.36), (.16, .94, .42))
    s.paint('hide', 'fur', C(.56, .38, .20), belly=C(.92, .84, .62), spots=C(.94, .88, .62), spotfreq=9.0, freq=26.0); s.paint('wood', 'wood', C(.48, .34, .20), grain='t'); s.paint('leaf', 'foliage', C(.32, .74, .30), color2=C(.72, .95, .42), blooms=C(1, .78, .86), bloom_at=.78); s.paint('nose', 'plain', C(.16, .11, .12)); s.paint('hoof', 'plain', C(.26, .18, .14)); s.paint('inner', 'plain', C(.92, .66, .56)); s.paint('vine', 'leaf', C(.30, .70, .28), color2=C(.8, 1, .5), glow=.4)
    along(s, [(.62, 1.04, .10, .11, .11), (.46, 1.04, .22, .20, .20), (.10, 1.02, .23, .20, .22), (-.24, 1.06, .24, .23, .27), (-.48, 1.12, .16, .17, .19), (-.56, 1.16, .08, .09, .09)], 'hide', bone='Hips')
    s.tube(bend([(0, 1.12, -.42), (0, 1.36, -.58), (0, 1.62, -.70)], 3), [.18, .145, .115, .10], 'hide', n=8, bone='Head')
    along(s, [(-.58, 1.66, .08, .08, .08), (-.70, 1.70, .125, .12, .11), (-.86, 1.66, .10, .085, .085), (-1.04, 1.58, .062, .052, .055), (-1.12, 1.56, .03, .03, .03)], 'hide', n=9, bone='Head'); s.blob((0, 1.575, -1.12), (.045, .036, .03), 'nose', n=6, k=3, bone='Head')
    s.blob((0, 1.28, -.60), (.21, .19, .14), 'leaf', n=8, k=4, bone='Head')
    for side, x in SIDES:
        with s.at((x * .11, 1.76, -.62), euler(0, x * 20, -x * 66)):
            s.slab([(-.05, 0), (.05, 0), (.045, .13), (0, .22), (-.045, .13)], .03, 'inner', edge='hide', back='hide', bulge=.01, inset=.25, bone='Head')
        main = bend([(x * .06, 1.80, -.64), (x * .22, 2.02, -.48), (x * .46, 2.26, -.50), (x * .42, 2.56, -.66)], 6)
        s.tube(main, [.040, .038, .034, .030, .024, .016, .002], 'wood', n=5, bone='Head')
        for j, d in enumerate(((.02, .5, -.9), (.6, .7, -.2), (.85, .4, .1), (-.4, .9, .1))):
            p = np.array(main[1 + j]); d = vec(x * d[0], d[1], d[2]); d /= np.linalg.norm(d)
            s.spike(p, p + d * .22, .024, 'wood', n=4, bone='Head'); s.blob(p + d * .22, .085 - .008 * j, 'leaf', n=6, k=3, bone='Head')
        for f, z in (('F', -.34), ('B', .42)):
            b = 'Leg' + f + side
            s.tube([(x * .16, 1.02, z), (x * .17, .62, z + (.02 if f == 'F' else -.06)), (x * .165, .34, z + (.0 if f == 'F' else .10)), (x * .165, .10, z)], [.105 if f == 'F' else .14, .062, .036, .036], 'hide', n=6, bone=b); s.tube([(x * .165, .11, z), (x * .165, .0, z - .03)], [.045, .058], 'hoof', n=6, bone=b)
            s.tube([(x * .165 + math.sin(i * 1.5) * .055, .16 + .09 * i, z + math.cos(i * 1.5) * .055) for i in range(6)], .014, 'vine', n=3, bone=b)
    eyes(s, (.090, 1.72, -.80), .044, C(.4, .85, .35), lid=.30, out=.8)
    s.blob((0, 1.10, .68), (.07, .11, .09), 'leaf', n=6, k=4, bone='Tail')
    for i in range(6):
        s.blob((.10 * (-1) ** i, 1.24 + .02 * math.sin(i), -.30 + .14 * i), (.11, .07, .11), 'leaf', n=6, k=3, bone='Hips')
    return s


def stampede(name, spec):
    """The herd as one: a great shaggy bison of bark and moss, two more heads shouldering up beside it."""
    s = four(name, .90, 0, (0, 1.02, -.70), (0, .92, .82), (.34, .74, -.42), (.30, .74, .52))
    s.paint('hide', 'wood', C(.44, .30, .18), grain='y', moss=C(.36, .70, .26)); s.paint('mane', 'foliage', C(.26, .56, .22), color2=C(.62, .86, .34)); s.paint('horn', 'wood', C(.86, .78, .56), grain='t'); s.paint('snout', 'plain', C(.24, .17, .13)); s.paint('eye', 'glow', C(.62, 1, .35), hot=C(1, 1, .8)); s.paint('hoof', 'stone', C(.38, .34, .28)); s.paint('dark', 'plain', C(.1, .07, .06))
    along(s, [(.92, .92, .12, .13, .13), (.74, .92, .32, .32, .32), (.36, .94, .40, .38, .40), (-.06, 1.04, .48, .52, .48), (-.40, 1.06, .50, .56, .48), (-.66, 1.00, .34, .36, .36)], 'hide', n=11, bone='Hips')
    for i in range(9):
        a = i * 2.4
        s.blob((math.sin(a) * .30, 1.46 + .08 * math.cos(a), -.30 + .06 * i), (.22, .16, .22), 'mane', n=7, k=3, bone='Hips')
    for dx, dy, dz, k in ((0, 0, 0, 1.0), (.58, .06, .30, .74), (-.60, .02, .26, .78)):
        with s.at((dx, 1.02 + dy, -.74 + dz), euler(10, -dx * 26, 0), k, bone='Head'):
            along(s, [(.10, .0, .26, .28, .26), (-.10, -.02, .30, .27, .26), (-.32, -.14, .22, .17, .20), (-.48, -.24, .155, .11, .13), (-.54, -.26, .06, .05, .05)], 'hide', n=9, power=2.6); along(s, [(-.46, -.25, .162, .115, .135), (-.55, -.26, .145, .09, .11), (-.57, -.26, .06, .04, .04)], 'snout', n=8)
            s.blob((0, .20, -.06), (.26, .14, .24), 'mane', n=7, k=3); s.spike((0, -.30, -.24), (0, -.66, -.16), .15, 'mane', n=6)
            for x in (-1, 1):
                s.tube(bend([(x * .24, .12, -.04), (x * .50, .10, -.10), (x * .56, .34, -.22)], 4), [.085, .080, .066, .040, .002], 'horn', n=6); s.blob((x * .235, .0, -.27), (.032, .036, .045), 'eye', n=6, k=3)
                s.blob((x * .07, -.24, -.565), (.030, .024, .018), 'dark', n=5, k=2)
    for side, x in SIDES:
        for f, z in (('F', -.40), ('B', .54)):
            b = 'Leg' + f + side
            s.tube([(x * .32, .86, z), (x * .34, .50, z - .02), (x * .33, .24, z + (.0 if f == 'F' else .06)), (x * .33, .12, z)], [.20, .13, .085, .09], 'hide', n=7, bone=b); s.tube([(x * .33, .15, z), (x * .33, .0, z - .02)], [.095, .125], 'hoof', n=7, bone=b); s.blob((x * .34, .62, z), (.16, .13, .15), 'mane', n=6, k=3, bone=b)
    s.tube(bend([(0, 1.04, .88), (.04, .84, 1.06), (.10, .56, 1.08)], 4), [.05, .035, .03, .06, .01], 'hide', n=5, bone='Tail'); s.blob((.10, .52, 1.08), (.07, .13, .07), 'mane', n=6, k=3, bone='Tail')
    return s


def verdant_titan(name, spec):
    s = golem_joints(name, .74, (0, 1.70, -.14), (.52, 1.52, 0), (.22, .72, 0))
    s.paint('bark', 'wood', C(.46, .32, .20), grain='y', ga=18.0, moss=C(.36, .74, .28)); s.paint('leaf', 'foliage', C(.30, .72, .28), color2=C(.70, .95, .38), blooms=C(1, .86, .5), bloom_at=.80); s.paint('dark', 'plain', C(.12, .08, .06)); s.paint('heart', 'glow', C(.55, 1, .45), hot=C(1, 1, .8)); s.paint('root', 'wood', C(.52, .38, .24), grain='t'); s.paint('beard', 'leaf', C(.46, .72, .30), color2=C(.8, .95, .5), veins=False)
    s.loft([((0, .68, 0), .26, .24), ((0, .92, 0), .32, .28), ((0, 1.22, 0), .42, .34, dict(shape=lambda a, p: p * (1 + .09 * math.sin(a * 5)))), ((0, 1.50, 0), .52, .38, dict(shape=lambda a, p: p * (1 + .09 * math.sin(a * 5 + 1)))), ((0, 1.70, .02), .28, .26)], 'bark', n=12, bone='Hips')
    s.blob((0, 1.32, -.33), (.12, .17, .08), 'dark', n=8, k=3, bone='Hips'); s.gem((0, 1.32, -.38), .075, .22, 'heart', n=6, bone='Hips')
    s.blob((0, 1.86, -.16), (.22, .27, .22), 'bark', n=9, k=6, bone='Head')
    for x in (-1, 1):
        s.box((x * .095, 1.90, -.36), (.11, .045, .05), 'dark', rot=(0, -x * 16, x * 12), bone='Head'); s.blob((x * .095, 1.90, -.385), (.035, .022, .02), 'heart', n=6, k=3, bone='Head'); s.tube([(x * .02, 1.95, -.37), (x * .12, 1.99, -.36), (x * .22, 1.97, -.26)], [.02, .042, .012], 'beard', n=5, bone='Head')
    s.spike((0, 1.88, -.36), (0, 1.80, -.50), .05, 'bark', n=5, bone='Head')
    for i in range(7):
        q = (i - 3) / 3
        s.tube(bend([(q * .17, 1.74, -.33), (q * .26, 1.50, -.42), (q * .20, 1.20 + .12 * abs(q), -.44)], 3), [.045, .060, .045, .003], 'beard', n=5, bone='Head')
    for i in range(12):            # a crown that is a whole tree
        a = i * 2.4; r = .12 + .42 * (i / 12) ** .7
        s.blob((math.sin(a) * r, 2.32 - .30 * (r / .5) ** 2 + .06 * (i % 2), .04 + math.cos(a) * r), .25 - .02 * (i % 3), 'leaf', n=7, k=4, bone='Head')
    for side, x in SIDES:
        b, l = 'Arm' + side, 'Leg' + side
        s.blob((x * .60, 1.60, .02), (.25, .20, .25), 'leaf', n=8, k=4, bone=b)
        P = bend([(x * .50, 1.52, 0), (x * .82, 1.28, -.02), (x * .86, .84, -.10), (x * .86, .50, -.22)], 5)
        s.tube(P, [.16, .15, .13, .15, .17, .13], 'bark', n=8, bone=b)
        for k in range(4):
            q = (k - 1.5) / 1.5
            s.spike(P[-1] + [q * .10, 0, 0], P[-1] + [q * .20, -.28 + .06 * abs(q), -.12], .055, 'root', n=5, curl=(0, 0, -.04), bone=b)
        s.tube([(x * .20, .80, 0), (x * .28, .42, -.02), (x * .28, .12, -.02)], [.18, .15, .17], 'bark', n=8, bone=l)
        for k in range(4):
            a = math.radians(-66 + 44 * k)
            s.tube([(x * .28, .12, -.02), (x * .28 + math.sin(a) * .22, .06, -.02 - math.cos(a) * .22), (x * .28 + math.sin(a) * .38, .01, -.02 - math.cos(a) * .38)], [.10, .058, .004], 'root', n=5, bone=l)
    return s


# ------------------------------------------------------------------ death
def ghast(name, spec):
    """A torn shroud with a jackal's skull in it, all reach and no feet."""
    s = golem_joints(name, .80, (0, 1.62, -.16), (.30, 1.46, -.02), (.10, .74, 0))
    s.paint('shroud', 'cloth', C(.26, .22, .36), folds=8, fold=.6, brush=.3); s.paint('hide', 'plain', C(.86, .84, .76), brush=.35); s.paint('soul', 'glow', C(.50, 1, .72), hot=C(1, 1, 1)); s.paint('dark', 'plain', C(.06, .05, .10)); s.paint('chain', 'metal', C(.48, .46, .52), rust=C(.4, .28, .3))
    s.tube(bend([(0, 1.72, .06), (0, 1.46, .02), (.02, 1.06, .02), (-.03, .70, .06), (.04, .30, .20)], 8), [.13, .25, .28, .25, .24, .24, .20, .12, .004], 'shroud', n=10, bone='Hips')
    for i in range(9):
        a = i * math.tau / 9
        s.tube(bend([(math.sin(a) * .22, .80, math.cos(a) * .20), (math.sin(a) * .32, .50, math.cos(a) * .30 + .04), (math.sin(a) * .26, .16 + .10 * (i % 3), math.cos(a) * .24 + .12)], 3), [.085, .08, .05, .002], 'shroud', n=4, flat=(1, .4), bone='LegL' if math.sin(a) > 0 else 'LegR')
    s.loft([((0, 1.52, .04), .25, .22), ((0, 1.72, .04), .27, .25), ((0, 1.92, .06), .22, .24), ((0, 2.06, .12), .10, .13), ((0, 2.10, .22), 0, 0)], 'shroud', n=10, bone='Head'); s.blob((0, 1.74, -.13), (.19, .21, .10), 'dark', n=9, k=4, bone='Head')
    along(s, [(-.08, 1.80, .13, .11, .10), (-.18, 1.78, .125, .095, .09), (-.30, 1.72, .075, .055, .05), (-.44, 1.69, .045, .035, .03), (-.47, 1.69, .02, .02, .02)], 'hide', n=8, bone='Head'); along(s, [(-.14, 1.64, .085, .025, .03), (-.38, 1.60, .040, .014, .02), (-.42, 1.61, .015, .01, .01)], 'hide', n=7, bone='Head')
    for side, x in SIDES:
        b = 'Arm' + side
        s.blob((x * .080, 1.81, -.245), (.036, .036, .03), 'soul', n=6, k=3, bone='Head')
        s.tube(bend([(x * .24, 1.52, .02), (x * .46, 1.30, -.06), (x * .54, 1.02, -.24)], 4), [.12, .13, .14, .15, .17], 'shroud', n=7, bone=b)
        for k in range(4):
            q = (k - 1.5) * .06
            s.tube([(x * .54 + q, 1.02, -.28), (x * .56 + q * 1.8, .86, -.38), (x * .56 + q * 2.2, .72, -.48)], [.024, .018, .003], 'hide', n=4, bone=b)
        s.ringtube((x * .54, 1.04, -.23), .11, .018, 'chain', n=9, k=4, rot=(60, 0, 0), bone=b)
        for k in range(3):
            s.ringtube((x * .60, .90 - .09 * k, -.16), .035, .012, 'chain', n=6, k=3, rot=(0, 90 * (k % 2), 0), sy=1.4, bone=b)
    s.gem((0, 1.36, -.24), .06, .16, 'soul', n=6, bone='Hips')
    return s


def soul_swarm(name, spec):
    s = floater(name, 1.2, None, True, (.1, -.3))
    s.paint('soul', 'glow', C(.46, .92, .72), cool=C(.30, .30, .62), hot=C(1, 1, 1), glow=.85); s.paint('dusk', 'glow', C(.52, .40, .82), cool=C(.24, .18, .42), hot=C(.9, .85, 1), glow=.7); s.paint('dark', 'plain', C(.05, .04, .10))
    for i, (x, y, z, r) in enumerate(((0, 1.36, -.42, .25), (.52, 1.70, -.10, .20), (-.56, 1.58, -.16, .21), (.46, .98, -.28, .17), (-.44, .94, -.24, .18), (.10, 1.98, .20, .16), (-.14, .72, .10, .15), (.72, 1.30, .28, .15), (-.74, 1.20, .30, .15))):
        b = 'Head' if i == 0 else ('Tail' if i in (6, 7, 8) else 'Hips'); m = 'soul' if i % 2 == 0 else 'dusk'
        s.tube(bend([(x, y - r * .2, z - r * .5), (x, y + r * .1, z), (x + .04, y + r * .3, z + r * 1.2), (x - .06, y + r * 1.0, z + r * 2.4), (x + .05, y + r * 1.2, z + r * 3.6)], 7), [(0, r * .75), (.22, r), (.5, r * .62), (1, .002)], m, n=8, bone=b)
        for q in (-1, 1):          # little howling faces
            s.blob((x + q * r * .36, y + r * .16, z - r * .88), (r * .20, r * .27, r * .12), 'dark', n=6, k=3, rot=(0, 0, -q * 16), bone=b); s.spike((x + q * r * .55, y + r * .6, z - r * .1), (x + q * r * .95, y + r * 1.5, z + r * .3), r * .28, m, n=4, steps=1, bone=b)
        s.blob((x, y - r * .38, z - r * .86), (r * .20, r * .26, r * .12), 'dark', n=6, k=3, bone=b)
    return s


def leech(name, spec):
    s = floater(name, 1.2, (.18, .04), True, (.05, -.6))
    s.paint('hide', 'skin', C(.34, .20, .40), belly=C(.74, .42, .58), spots=C(.20, .11, .26), spotfreq=8.0); s.paint('ring', 'skin', C(.24, .13, .30)); s.paint('maw', 'glow', C(.95, .22, .38), glow=.7); s.paint('tooth', 'plain', C(.98, .94, .82)); s.paint('skin', 'leaf', C(.42, .22, .50), color2=C(.80, .40, .66), veins=True); s.paint('dark', 'plain', C(.06, .03, .08)); s.paint('eye', 'glow', C(1, .85, .3))
    P = bend([(0, 1.26, -.74), (0, 1.22, -.40), (0, 1.30, .0), (.05, 1.20, .44), (-.06, .98, .84), (.04, .92, 1.24)], 10)
    for i, p in enumerate(P):
        r = curve([(0, .27), (.2, .30), (.5, .27), (1, .06)], i / 10)
        s.blob(p, (r, r * .92, r * .62), 'hide' if i % 2 == 0 else 'ring', n=10, k=5, bone='Head' if i < 2 else ('Tail' if i > 6 else 'Hips'))
    s.tube(P, [curve([(0, .24), (.2, .27), (.5, .24), (1, .04)], i / 10) for i in range(11)], 'hide', n=9, bone='Hips')
    with s.at((0, 1.27, -.86), (90, 0, 0), bone='Head'):
        s.lathe([(0, -.10), (.15, -.08), (.20, .02), (.21, .06)], 'maw', n=12, cap0=False, cap1=False); s.lathe([(.21, .06), (.29, .0), (.27, -.12)], 'ring', n=12, cap0=False, cap1=False)
    for ring, (r, n) in enumerate(((.20, 12), (.13, 8))):
        for i in range(n):
            a = (i + .5 * ring) * math.tau / n; o = vec(math.sin(a), math.cos(a), 0)
            s.spike(vec(0, 1.27, -.92 + .06 * ring) + o * r, vec(0, 1.27, -.96 + .06 * ring) + o * r * .45, .028, 'tooth', n=4, steps=1, bone='Head')
    for side, x in SIDES:
        bat_wing(s, side, x, (x * .20, 1.34, .02), .95, .34, 'skin', 'ring', 'Wing' + side, fingers=3, drop=.42, back=.34)
        for k in range(3):
            s.blob((x * (.17 + .04 * k), 1.45 - .05 * k, -.62 + .11 * k), .034, 'eye', n=6, k=3, bone='Head')
        s.tube(bend([(x * .20, 1.12, -.80), (x * .32, .92, -.98), (x * .22, .72, -1.02)], 4), [.034, .030, .024, .014, .002], 'ring', n=5, bone='Head')
    return s


def bone_dragon(name, spec):
    s = floater(name, 1.2, (.20, .16), True, (.44, -.66))
    dragon_paints(s, C(.88, .84, .72), C(.80, .74, .62), C(.62, .54, .46), C(.62, .4, 1), C(.36, .30, .46), C(.30, .24, .40))
    s.paint('hide', 'plain', C(.90, .86, .74), brush=.35); s.paint('belly', 'plain', C(.82, .77, .64), brush=.35); s.paint('soul', 'glow', C(.60, .42, 1), hot=C(1, .9, 1)); s.paint('skin', 'cloth', C(.30, .24, .42), folds=5, patches=True)
    P = bend([(0, 1.62, -.58), (0, 1.46, -.36), (0, 1.26, -.10), (0, 1.16, .22), (0, 1.06, .52), (.05, .86, .86), (-.05, .72, 1.20), (.05, .84, 1.60)], 20)
    for i, p in enumerate(P):      # vertebrae, each with its spine
        r = curve([(0, .060), (.3, .080), (.55, .075), (1, .018)], i / 20)
        b = 'Head' if p[2] < -.38 else ('Tail' if p[2] > .55 else 'Hips')
        s.blob(p, (r, r * .9, r * .62), 'hide', n=6, k=3, bone=b); s.spike(p + [0, r * .4, 0], p + [0, r * 2.6, r * 1.1], r * .5, 'horn', n=4, steps=1, bone=b)
    for i in range(6):             # a cage of ribs with something in it
        z = -.10 + .115 * i; y = curve([(-.10, 1.27), (.2, 1.17), (.52, 1.07)], z); w = .24 * math.sin(math.radians(60 + 20 * i)) + .02
        for x in (-1, 1):
            s.tube(bend([(x * .02, y, z), (x * w, y - .06, z), (x * w * .95, y - .30, z - .03), (x * .05, y - .42, z - .06)], 5), [.030, .030, .028, .024, .018, .004], 'hide', n=4, bone='Hips')
    s.gem((0, .98, .14), .13, .34, 'soul', n=6, bone='Hips')
    drake_head(s, (0, 1.70, -.74), 1.12, 12, 'Head', None, horns=2)
    for side, x in SIDES:
        bat_wing(s, side, x, (x * .12, 1.32, .0), 1.50, .54, 'skin', 'hide', 'Wing' + side, ragged=.16)
        s.tube([(x * .10, 1.02, .44), (x * .24, .78, .30), (x * .18, .56, .46)], [.045, .030, .034], 'hide', n=5, bone='Hips')
        for k in (-1, 0, 1):
            s.spike((x * .18, .56, .46), (x * .18 + k * .07, .46, .30), .024, 'horn', n=4, bone='Hips')
    return s


# ------------------------------------------------------------------ myth
LANCER = folk(species='Hollow', build='Tall', main=[.86, .68, .32], trim=[1, .93, .66], second=[.94, .84, .56], right='LightSpear', left='Shield', cape=True, extra=[.60, .26, .50], gem=[1, .95, .6], eyes=[1, .95, .6], hat='None')
TITAN = folk(species='Stag', build='Hulking', skin=[.93, .74, .32], belly=[1, .90, .58], mark=[.8, .56, .2], horn=[1, .92, .6], outfit='Armor', main=[.80, .58, .22], second=[.95, .80, .44], trim=[.99, .95, .74], right='Sledge', left='TowerShield', cape=True, extra=[.52, .20, .46], hat='Circlet', hatColor=[1, .95, .7], eyes=[1, 1, .7], glowEyes=True, brows=12,
             gem=[1, .9, .5])
DJINN = folk(species='Caracal', build='Hulking', skin=[.80, .56, .34], belly=[.98, .86, .62], mark=[.42, .26, .2], outfit='Vest', main=[.52, .20, .34], second=[.80, .56, .34], trim=[.98, .80, .34], hat='Turban', hatColor=[.96, .90, .74], sash=True, extra=[.98, .74, .30], ghost=True, ghostly=[1, .82, .46], right='Ember', left='None', brows=9, eyes=[.4, 1, .9], glowEyes=True, gem=[1, .8, .4])


def person(look, size=1.0):
    def make(name, spec):
        f = fighters.Fighter(name, look, 'Biped')
        f.build()
        s = f.rejoint()
        s.size *= size
        return s
    return make


def big_cat(s, col, cream, y=.86, wide=.24):
    """A lion's body on four legs (the head is up to you)."""
    s.paint('hide', 'fur', col, belly=cream, freq=28.0); s.paint('claw', 'plain', C(.98, .94, .84)); s.paint('cream', 'fur', cream, freq=30.0)
    along(s, [(.70, y, .10, .11, .12), (.54, y, wide * .95, .22, .24), (.16, y - .02, wide * .88, .20, .22), (-.24, y + .02, wide * 1.12, .26, .30), (-.50, y + .06, wide * .85, .22, .24), (-.62, y + .10, .10, .12, .12)], 'hide', bone='Hips')
    for side, x in SIDES:
        for f, z in (('F', -.40), ('B', .46)):
            b = 'Leg' + f + side
            pts = [(x * .19, y + .04, z), (x * .205, y * .56, z + .03), (x * .20, .22, z - .02), (x * .20, .09, z - .02)] if f == 'F' else [(x * .19, y, z), (x * .23, y * .62, z - .08), (x * .20, .32, z + .14), (x * .20, .09, z + .04)]
            s.tube(pts, [.135 if f == 'F' else .165, .10, .070, .068], 'hide', n=7, bone=b); paw(s, (x * .20, .06, z - .06), .088, b, 'hide')


def cat_head(s, c, k, iris, joint='Head', mane=None, pitch=0):
    c = np.array(c, float)
    with s.at(c, (pitch, 0, 0), k, bone=joint):
        along(s, [(.14, .0, .12, .13, .12), (.02, .02, .20, .20, .18), (-.12, .01, .18, .17, .16), (-.18, .0, .10, .10, .10)], 'hide', n=10); along(s, [(-.10, -.05, .11, .07, .08), (-.24, -.06, .095, .055, .065), (-.30, -.06, .05, .03, .04)], 'cream', n=8)
        s.paint('nose', 'plain', C(.36, .18, .18)); s.blob((0, -.015, -.29), (.042, .028, .022), 'nose', n=6, k=2)
        for x in (-1, 1):
            s.slab([(.075 * math.sin(a), .080 * math.cos(a) + .03) for a in np.linspace(0, math.tau, 8)[:-1]], .036, 'cream', edge='hide', back='hide', c=(x * .155, .185, .02), rot=euler(0, x * 16, -x * 26), bulge=.01, inset=.26)
            s.spike((x * .05, -.10, -.27), (x * .05, -.17, -.28), .016, 'claw', n=4, steps=1)
        if mane:
            for i in range(16):
                a = i * math.tau / 16
                o = vec(math.sin(a), math.cos(a), 0)
                s.spike(o * .17 + [0, 0, .02], o * (.36 + .05 * (i % 2)) + [0, -.02, .10], .080, mane, n=5, steps=1); s.spike(o * .14 + [0, 0, .12], o * .32 + [0, -.02, .26], .085, mane, n=5, steps=1)
    eyes(s, (.092 * k, c[1] + .055 * k, c[2] - .135 * k), .045 * k, iris, lid=.34, out=.35, bone=joint, tilt=20)


def chimera(name, spec):
    s = four(name, .84, 0, (0, 1.12, -.62), (0, .92, .66), (.20, .78, -.40), (.20, .78, .46))
    big_cat(s, C(.86, .60, .24), C(1, .90, .62))
    s.paint('mane', 'fur', C(.70, .26, .14), freq=18.0); s.paint('goat', 'fur', C(.92, .88, .78), freq=26.0); s.paint('horn', 'wood', C(.50, .42, .38), grain='x'); s.paint('scale', 'scales', C(.40, .62, .30), belly=C(.92, .90, .55), freq=14.0); s.paint('eye', 'glow', C(1, .85, .3)); s.paint('dark', 'plain', C(.08, .06, .06)); s.paint('fire', 'glow', C(1, .55, .12), hot=C(1, .95, .6))
    s.tube([(0, .92, -.44), (0, 1.10, -.62)], [.21, .19], 'hide', n=8, bone='Head'); cat_head(s, (0, 1.20, -.76), 1.15, C(1, .75, .2), mane='mane', pitch=4)
    s.tube(bend([(.02, 1.02, .02), (.06, 1.36, .0), (.04, 1.60, -.12)], 3), [.13, .105, .09, .085], 'goat', n=7, bone='Hips')     # the goat out of its back
    with s.at((.04, 1.66, -.18), (14, 0, 0), bone='Hips'):
        along(s, [(.08, .0, .08, .08, .08), (-.04, .01, .105, .10, .10), (-.18, -.03, .07, .06, .065), (-.30, -.05, .045, .04, .04), (-.33, -.05, .02, .02, .02)], 'goat', n=8); s.spike((0, -.09, -.26), (0, -.28, -.20), .04, 'goat', n=5)
        for x in (-1, 1):
            s.tube(bend([(x * .05, .09, .02), (x * .12, .26, .14), (x * .22, .22, .32)], 4), [.038, .034, .028, .018, .002], 'horn', n=5); s.blob((x * .088, .03, -.09), (.018, .022, .026), 'eye', n=6, k=3); s.spike((x * .09, .04, .02), (x * .24, .02, .06), .032, 'goat', n=4, steps=1)
    P = bend([(0, .92, .66), (.06, .86, .98), (-.04, 1.12, 1.26), (.04, 1.44, 1.12), (0, 1.50, .88)], 9)                    # and the snake for a tail
    s.tube(P, [.085, .085, .082, .078, .072, .066, .060, .056, .055, .06], 'scale', n=7, bone='Tail')
    with s.at(P[-1], (12, 0, 0), bone='Tail'):
        along(s, [(.06, .0, .055, .05, .045), (-.04, .01, .095, .055, .05), (-.16, .0, .06, .035, .035), (-.20, .0, .02, .015, .015)], 'scale', n=8)
        for x in (-1, 1):
            s.blob((x * .062, .035, -.07), .018, 'eye', n=6, k=3); s.spike((x * .02, -.02, -.17), (x * .02, -.075, -.18), .009, 'claw', n=3, steps=1)
    s.tube([(0, 1.12, -1.10), (.02, 1.10, -1.30), (-.02, 1.12, -1.56)], [.03, .09, .002], 'fire', n=6, bone='Head')
    return s


def basilisk(name, spec):
    s = four(name, .56, 0, (0, .88, -.70), (0, .56, .66), (.30, .50, -.40), (.32, .50, .42))
    dragon_paints(s, C(.60, .54, .42), C(.90, .82, .56), C(.44, .38, .32), C(1, .85, .2), C(.95, .70, .24), C(.95, .70, .24))
    s.paint('hide', 'stone', C(.60, .54, .42), crack=9); s.paint('gold', 'gem', C(1, .80, .28), glow=.4)
    along(s, [(.72, .56, .16, .15, .14), (.44, .58, .36, .28, .26), (.04, .60, .42, .32, .30), (-.36, .64, .34, .28, .26), (-.58, .72, .20, .19, .18)], 'hide', n=10, bone='Hips')
    s.tube(bend([(0, .70, -.50), (0, .90, -.70), (0, 1.10, -.80)], 3), [.20, .17, .15, .14], 'hide', n=8, bone='Head'); drake_head(s, (0, 1.16, -.92), 1.15, 10, 'Head', None, horns=0)
    for i in range(7):             # a crest like a crown, and a sail behind it
        a = math.radians(-66 + 22 * i)
        s.slab([(-.045, 0), (.045, 0), (.03, .22), (0, .36 - .05 * abs(i - 3)), (-.03, .22)], .026, 'fin', c=(math.sin(a) * .10, 1.26 + .06 * math.cos(a), -.78), rot=euler(0, 0, -math.degrees(a)) @ euler(16, 0, 0), bone='Head')
    P = bend([(0, .58, .66), (.12, .44, 1.00), (.36, .30, 1.32), (.30, .20, 1.70)], 7)
    s.tube(P, [(0, .17), (.5, .10), (1, .01)], 'hide', n=8, bone='Tail')
    for i in range(8):
        z = -.44 + .15 * i
        s.gem((0, curve([(-.44, .90), (0, .93), (.62, .72)], z) + .04, z), .060, .24 - .02 * abs(i - 3), 'gold', n=4, rot=(22, 0, 0), bone='Hips')
    for side, x in SIDES:
        for f, z in (('F', -.38), ('M', .04), ('B', .44)):
            b = 'Leg' + ('F' if f == 'F' else 'B') + side
            s.tube([(x * .30, .58, z), (x * .58, .60, z + .04), (x * .66, .28, z - .02), (x * .66, .08, z - .04)], [.14, .115, .075, .070], 'hide', n=7, bone=b); paw(s, (x * .66, .05, z - .09), .088, b, 'hide', n=4)
    return s


def hydra(name, spec):
    s = four(name, .66, .1, (0, 1.10, -.50), (0, .66, .80), (.34, .56, -.30), (.36, .56, .50))
    dragon_paints(s, C(.70, .52, .20), C(1, .90, .60), C(.98, .94, .74), C(.5, 1, .8), C(.86, .30, .30), C(.86, .30, .30))
    along(s, [(.86, .62, .18, .18, .16), (.60, .64, .38, .30, .28), (.16, .66, .48, .36, .34), (-.24, .70, .44, .36, .32), (-.46, .74, .28, .26, .24)], 'hide', n=11, bone='Hips')
    for i, (x, y, z, k, yaw) in enumerate(((0, 1.62, -.72, 1.0, 0), (.52, 1.34, -.70, .82, -22), (-.52, 1.38, -.68, .82, 22), (.30, 1.98, -.40, .76, -12), (-.32, 1.94, -.42, .78, 12))):
        s.tube(bend([(x * .42, .78, -.26), (x * 1.05, .98 + .1 * (i > 2), -.36), (x * 1.12, y - .22, z + .30), (x, y - .02, z + .10)], 6), [.17, .145, .125, .11, .10, .092, .09], 'hide', n=8, bone='Head'); drake_head(s, (x, y, z), k, 12, 'Head', None, horns=1, frill=2, yaw=yaw)
    P = bend([(0, .64, .84), (.10, .46, 1.18), (.40, .32, 1.48), (.36, .40, 1.84)], 7)
    s.tube(P, [(0, .19), (.5, .11), (1, .01)], 'hide', n=8, bone='Tail')
    for i in range(6):
        z = -.12 + .17 * i
        s.spike((0, 1.02 - .05 * i, z), (0, 1.22 - .05 * i, z + .14), .085, 'fin', n=4, steps=1, flat=(.4, 1), bone='Hips')
    for side, x in SIDES:
        for f, z in (('F', -.26), ('B', .52)):
            b = 'Leg' + f + side
            s.tube([(x * .34, .68, z), (x * .50, .42, z - .02), (x * .48, .10, z - .02)], [.18, .13, .11], 'hide', n=8, bone=b); paw(s, (x * .48, .07, z - .08), .12, b, 'hide', n=4)
    return s


def sphinx(name, spec, storm=False):
    s = four(name, .84, 0, (0, 1.16, -.52), (0, .92, .66), (.20, .78, -.40), (.20, .78, .46), ('ClawL', 'Hips', (.20, 1.02, -.1)), ('ClawR', 'Hips', (-.20, 1.02, -.1)))
    col = C(.82, .62, .38) if not storm else C(.92, .78, .54)
    big_cat(s, col, C(1, .92, .72), wide=.23)
    s.paint('nemes', 'cloth', C(.20, .36, .62) if not storm else C(.62, .24, .22), stripes=C(.98, .80, .34), stripe_way='along', stripe_n=9); s.paint('gold', 'metal', C(.99, .80, .32)); s.paint('gem', 'gem', C(.35, .95, .85), glow=.6); s.paint('wing', 'leaf', C(.26, .46, .70) if not storm else C(.88, .64, .36), color2=C(.98, .82, .40), c0=.55, c1=.9, tip=.3, veins=False); s.paint('sand', 'cloth', C(.94, .80, .54), stripes=C(1, .92, .72), stripe_way='along', stripe_n=5); s.paint('dark', 'plain', C(.1, .07, .08))
    s.tube([(0, .94, -.42), (0, 1.16, -.54), (0, 1.30, -.60)], [.19, .15, .13], 'hide', n=8, bone='Head'); cat_head(s, (0, 1.42, -.68), 1.0, C(.3, .9, .85))
    with s.at((0, 1.42, -.66), bone='Head'):               # the headdress
        s.loft([((0, .10, .0), .215, .20), ((0, .22, .02), .20, .20), ((0, .30, .04), .11, .12), ((0, .32, .04), 0, 0)], 'nemes', n=10, cap0=False); s.belt((0, .11, .0), .212, .205, .045, .010, 'gold', n=11)
        s.gem((0, .15, -.215), .034, .09, 'gem', n=5)
        for x in (-1, 1):
            s.slab([(-.02, .12), (.10, .10), (.17, -.16), (.13, -.36), (-.01, -.34)], .06, 'nemes', c=(x * .15, .0, .03), rot=euler(0, 0 if x > 0 else 180, 0), bulge=.012)
        s.tube([(0, -.13, -.20), (0, -.30, -.23)], [.030, .042], 'gold', n=6)
    s.belt((0, 1.02, -.48), .215, .23, .11, .018, 'gold', n=12, tilt=(-32, 0, 0), bone='Head')
    for side, x in SIDES:
        b = 'Claw' + side
        for r, (n, ln) in enumerate(((6, .78), (5, .50))):
            for i in range(n):
                a = math.radians(lerp(18, 112, i / (n - 1)))
                with s.at((x * (.17 + .02 * r), 1.02 + .02 * r, -.10 + .05 * i), euler(0, -x * (90 - 14), 0) @ euler(0, 0, 0)):
                    d = [(-.05, 0), (.05, 0), (.085, ln * .7), (0, ln * (1 - .06 * i)), (-.085, ln * .7)]
                    s.slab(d, .022, 'wing', rot=euler(0, 0, -x * math.degrees(a) * .8), bulge=.008, bone=b)
        if not storm:              # a pan of the scales hung from each wing
            s.tube([(x * .30, 1.62, .18), (x * .62, 1.66, .12)], .020, 'gold', n=5, bone=b)
            for q in (-1, 0, 1):
                s.tube([(x * .62, 1.66, .12), (x * .62 + q * .10, 1.36, .12 + (.08 if q == 0 else -.04))], .007, 'gold', n=3, bone=b)
            with s.at((x * .62, 1.33, .12)):
                s.lathe([(.0, -.04), (.09, -.02), (.135, .03), (.12, .035)], 'gold', n=10, bone=b); s.gem((0, .06, 0), .05, .11, 'gem', n=5, bone=b)
    s.tube(bend([(0, .94, .68), (.08, .80, .96), (.16, .98, 1.22), (.06, 1.22, 1.24)], 6), [.05, .042, .036, .032, .030, .06, .004], 'hide', n=6, bone='Tail'); s.gem((.06, 1.28, 1.24), .06, .18, 'gem', n=5, bone='Tail')
    if storm:                      # sand spinning up round its legs
        for k in range(4):
            P = [vec(math.sin(k * 1.57 + i * .50) * (.78 + .03 * i), .10 + .10 * i + .06 * k, math.cos(k * 1.57 + i * .50) * (.86 + .03 * i)) for i in range(9)]
            s.tube(P, [.002, .05, .08, .095, .10, .09, .07, .04, .002], 'sand', n=5, flat=(.5, 1.2), bone='Hips')
    return s


TABLE = {106: pyre_hawk, 110: behemoth, 118: wyvern, 122: ice_colossus, 125: hare, 130: serpent, 134: leviathan, 135: maelstrom_eye, 142: grove_stag, 146: stampede, 147: verdant_titan, 149: ghast, 152: soul_swarm, 154: leech, 158: bone_dragon,
         161: person(LANCER), 165: chimera, 166: basilisk, 170: hydra, 171: person(TITAN, 1.05), 173: person(DJINN), 178: sphinx, 182: lambda n, s: sphinx(n, s, True)}


def sculpt(name, spec):
    if spec['id'] not in TABLE:
        raise KeyError('no design for spell %d (%s): add one to summons.py' % (spec['id'], spec['name']))
    return TABLE[spec['id']](name, spec)
