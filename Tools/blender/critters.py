"""The monsters on four legs (or eight), the ones that hover, and the walking weeds. Modelled facing -Z, turned about when finished."""
import math

import numpy as np

from people import dk, lt, rich
from psxkit.paint import C
from psxkit.sculpt import Sculpt, bend, curve, euler, lerp, vec


def start(name, *joints):
    """A sculpt with a monster's joints under Bob: ('Head', 'Hips', (x, y, z)), ..."""
    s = Sculpt(name)
    s.bone('Bob', (0, 0, 0))
    for j, parent, at in joints:
        s.bone(j, at, parent)
    s.about = True
    return s


def four(name, y, z, head, tail, fl, bl, *more):
    """The joints of something on four legs. fl, bl: a front and a back leg's (x, y, z)."""
    j = [('Hips', 'Bob', (0, y, z)), ('Head', 'Hips', head)] + ([('Tail', 'Hips', tail)] if tail else [])
    for f, p in (('F', fl), ('B', bl)):
        j += [('Leg' + f + 'L', 'Bob', p), ('Leg' + f + 'R', 'Bob', (-p[0], p[1], p[2]))]
    return start(name, *j, *more)


SIDES = (('L', 1), ('R', -1))


def eyes(s, c, r, iris, slit=False, lid=None, bone='Head', glow=0.0, out=.42, tilt=12):
    """A pair of painted eyeballs at (+-x, y, z), under heavy lids in the paint called hide."""
    iris = C(iris)
    s.paint('eyeball', 'plain', C(.98, .96, .90), brush=0, edge=0)
    cs = [(vec(x * c[0], c[1], c[2]), x) for x in (-1, 1)]
    for p, x in cs:
        s.blob(p, r, 'eyeball', n=8, k=5, bone=bone, detail=2.4)
        if lid:
            s.blob(p + [0, r * lid * .55, .004], (r * 1.13, r * 1.02, r * 1.10), 'hide', n=8, k=4, rot=(0, 0, tilt * x), shape=lambda q: np.array([q[0], max(q[1], r * (.42 - lid)), q[2]]), bone=bone)

    def f(t, names):
        m = t.mat == names.index('eyeball')
        for p, x in cs:
            d = t.P - p; n = d / (np.linalg.norm(d, axis=1)[:, None] + 1e-9)
            me = m & (np.linalg.norm(d, axis=1) < r * 1.2)
            fw = vec(x * out, 0, -1); fw /= np.linalg.norm(fw)
            sd = np.cross([0, 1, 0], fw); sd /= np.linalg.norm(sd); up = np.cross(fw, sd)
            u, v, w = n @ sd, n @ up, n @ fw
            a = np.hypot(u, v); fr = me & (w > 0)
            t.rgb[fr & (a < .84)] = dk(iris, .5); t.rgb[fr & (a < .74)] = iris; t.rgb[fr & (a < .74) & (v < -.15)] = lt(iris, .45)
            pup = (np.abs(u) * 2.6 + np.abs(v) * .9 < .55) if slit else a < .42
            t.rgb[fr & pup] = C(.04, .02, .05); t.rgb[fr & (np.hypot(u * x + .3, v - .33) < .2)] = C(1, 1, 1)
            if glow:
                t.glow[me & ~pup] = glow
    s.decal(f)


def along(s, secs, mat, n=10, bone=None, power=2.3):
    """A body along Z: (z, middle height, half width, up, down[, power])."""
    rs = []
    for q in secs:
        z, y, hx, up, dn = q[:5]; P = q[5] if len(q) > 5 else power
        r = []
        for j in range(n):
            a = j / n * math.tau; x, h = math.sin(a), math.cos(a)
            k = (abs(x) ** P + abs(h) ** P) ** (-1 / P)
            r.append((x * k * hx, y + h * k * (up if h > 0 else dn), z))
        rs.append(r)
    s.rings(rs, mat, bone=bone)


def mouth(s, mat, y, w, z, up=.1, th=.010):
    def f(t, names):
        m = (t.mat == names.index(mat)) & (t.P[:, 2] < z)
        t.rgb[m & (np.abs(t.P[:, 1] - y - up * (t.P[:, 0] / w) ** 2 * .1) < th) & (np.abs(t.P[:, 0]) < w)] = C(.26, .08, .12)
    s.decal(f)


def paw(s, c, r, bone, mat='hide', claw='claw', n=3):
    c = np.array(c, float)
    s.blob(c + [0, 0, -.02], (r, r * .62, r * 1.3), mat, n=7, k=3, bone=bone, shape=lambda p: np.array([p[0], max(p[1], -r * .5), p[2]]))
    for i in range(n):
        x = (i - (n - 1) / 2) * r * .62
        s.spike(c + [x, -r * .1, -r * 1.1], c + [x * 1.15, -r * .45, -r * 1.75], r * .24, claw, n=4, steps=1, bone=bone)


# ------------------------------------------------------------------ on four legs
def rat(name, spec, scrap=False):
    col = rich(spec['color'])
    s = four(name, .55, 0, (0, .72, -.52), (0, .55, .60), (.24, .50, -.38), (.28, .55, .38))
    s.paint('hide', 'fur', col, belly=lt(col, .45), freq=30.0); s.paint('pink', 'skin', C(.90, .56, .54)); s.paint('claw', 'plain', C(.95, .9, .8)); s.paint('nose', 'plain', C(.85, .4, .42)); s.paint('tooth', 'plain', C(.98, .92, .7))
    along(s, [(.70, .56, .10, .10, .10), (.58, .60, .30, .26, .24), (.30, .66, .40, .36, .34), (0, .66, .36, .33, .32), (-.28, .68, .29, .28, .28), (-.50, .72, .20, .20, .20), (-.60, .72, .10, .10, .10)], 'hide', bone='Hips')
    for i in range(6):             # a ragged ridge of fur down its back
        z = -.42 + .18 * i
        s.spike((0, .92 + .08 * math.sin(i * .9), z), (0, 1.06 + .10 * math.sin(i * .9), z + .16), .085, 'hide', n=4, steps=1, bone='Hips')
    along(s, [(-.42, .74, .17, .17, .16), (-.58, .77, .225, .21, .19), (-.74, .74, .19, .165, .15), (-.92, .68, .11, .095, .085), (-1.08, .64, .055, .05, .045), (-1.13, .64, .02, .02, .02)], 'hide', bone='Head')
    s.blob((0, .665, -1.12), (.050, .040, .040), 'nose', n=6, k=3, bone='Head')
    for side, x in SIDES:
        with s.at((x * .19, .93, -.52), euler(-8, x * 20, 0) @ euler(0, 0, -x * 34)):
            s.slab([(.165 * math.sin(a), .175 * math.cos(a) + .06) for a in np.linspace(0, math.tau, 10)[:-1]], .040, 'pink', edge='hide', back='hide', bulge=.014, inset=.24, bone='Head')
        for j in (-1, 1):
            s.spike((x * .06, .655 + .02 * j, -1.02), (x * .30, .68 + .05 * j, -.98), .008, 'claw', n=3, steps=1, bone='Head')
        s.box((x * .022, .575, -1.06), (.038, .095, .02), 'tooth', bevel=.006, bone='Head')
        s.tube([(x * .24, .60, -.36), (x * .29, .36, -.33), (x * .27, .17, -.40), (x * .27, .07, -.40)], [.11, .085, .055, .05], 'hide', n=6, bone='LegF' + side)
        paw(s, (x * .27, .055, -.44), .075, 'LegF' + side, 'pink')
        s.blob((x * .30, .52, .36), (.15, .25, .23), 'hide', n=8, k=4, bone='LegB' + side)
        s.tube([(x * .33, .36, .34), (x * .33, .20, .50), (x * .33, .07, .36)], [.09, .055, .05], 'hide', n=6, bone='LegB' + side)
        paw(s, (x * .33, .055, .28), .085, 'LegB' + side, 'pink')
    eyes(s, (.135, .83, -.75), .060, C(.95, .25, .16) if not scrap else C(.4, .85, 1), lid=.36, out=.5)
    mouth(s, 'hide', .615, .10, -.80)
    s.tube(bend([(0, .58, .62), (.05, .40, .92), (.16, .34, 1.22), (.10, .56, 1.50), (-.06, .74, 1.62)], 8), [(0, .070), (1, .012)], 'pink', n=6, bone='Tail')
    if scrap:                      # wearing half a boiler
        s.paint('iron', 'metal', C(.50, .46, .44), rust=C(.56, .28, .14), rust_at=.5); s.paint('bolt', 'glow', C(.5, .85, 1), hot=C(1, 1, 1))
        s.belt((0, .66, .12), .435, .415, .40, .012, 'iron', n=12, tilt=(90, 0, 0), bone='Hips')
        for i in range(5):
            a = math.radians(-60 + 30 * i)
            s.gem((math.sin(a) * .42, .66 + math.cos(a) * .40, .12), .055, .12, 'iron', n=6, rot=(0, 0, -math.degrees(a)), bone='Hips')
        s.tube([(.10, 1.04, .22), (.12, 1.32, .26)], [.05, .035], 'iron', n=6, bone='Hips'); s.gem((.12, 1.40, .26), .07, .18, 'bolt', n=5, bone='Hips')
        s.box((0, .93, -.62), (.32, .06, .22), 'iron', rot=(10, 0, 0), bevel=.02, bone='Head')
    return s


def newt(name, spec, sludge=False):
    col = rich(spec['color'], 1.2)
    s = four(name, .42, 0, (0, .52, -.48), (0, .42, .50), (.24, .40, -.32), (.24, .40, .34))
    s.paint('hide', 'skin', col, belly=C(.98, .72, .36) if not sludge else C(.72, .74, .34), spots=dk(col, .45), spotfreq=11.0)
    s.paint('gill', 'leaf', C(.98, .45, .50) if not sludge else C(.62, .86, .30), color2=C(1, .75, .7) if not sludge else C(.85, 1, .5), veins=False)
    along(s, [(.62, .42, .12, .11, .11), (.42, .44, .25, .20, .20), (.10, .46, .34, .25, .24), (-.22, .48, .30, .24, .22), (-.42, .50, .23, .20, .18)], 'hide', bone='Hips')
    along(s, [(-.34, .52, .22, .18, .17), (-.52, .55, .33, .23, .21), (-.74, .53, .37, .22, .20), (-.92, .49, .28, .15, .14), (-1.0, .47, .12, .06, .06)], 'hide', n=12, bone='Head')
    eyes(s, (.26, .74, -.62), .100, C(.95, .75, .2) if not sludge else C(.9, 1, .3), lid=.14, out=.35)
    mouth(s, 'hide', .455, .34, -.55, up=.6, th=.012)
    for side, x in SIDES:
        for i, (e, ln) in enumerate(((52, .30), (18, .34), (-12, .28))):      # feathery gills
            d = vec(x * math.cos(math.radians(e)) * .85, math.sin(math.radians(e)), .45)
            with s.at((x * .29, .62 - .06 * i, -.44)):
                s.tube([np.zeros(3), d * ln * .55 + [0, .03, 0], d * ln], [.040, .034, .006], 'gill', n=5, bone='Head')
                for k in (.4, .7):
                    q = d * ln * k
                    s.spike(q, q + vec(x * .03, .11, .02), .022, 'gill', n=4, steps=1, bone='Head'); s.spike(q, q + vec(x * .03, -.09, .02), .020, 'gill', n=4, steps=1, bone='Head')
        for f, z in (('F', -.32), ('B', .34)):
            s.tube([(x * .22, .42, z), (x * .42, .34, z - .02), (x * .46, .10, z - .06)], [.085, .068, .050], 'hide', n=6, bone='Leg' + f + side)
            for k in (-1, 0, 1):
                s.tube([(x * .46, .06, z - .06), (x * .46 + k * .07, .035, z - .20)], [.040, .030], 'hide', n=5, bone='Leg' + f + side)
    P = bend([(0, .42, .56), (.04, .34, .88), (.10, .30, 1.20), (.02, .36, 1.55)], 7)
    s.tube(P, [(0, .125), (.5, .075), (1, .010)], 'hide', n=7, flat=(.7, 1.1), bone='Tail')
    s.sheet(lambda u, v: curve([(i / 7, P[i]) for i in range(8)], u) + vec(0, .06 + (.17 * math.sin(min(1, u * 1.25) * math.pi) + .02) * v, 0), 7, 1, .018, 'gill', bone='Tail')
    s.sheet(lambda u, v: vec(0, lerp(.66, .60, u) + .13 * math.sin(u * math.pi) * v, lerp(-.30, .52, u)), 5, 1, .018, 'gill', bone='Hips')
    if sludge:
        s.paint('slime', 'glow', C(.55, .85, .25), glow=.5)
        for i in range(7):
            a = i * 2.1
            s.blob((math.sin(a) * .24, .60 + .03 * math.cos(a), -.25 + .12 * i), (.085, .06, .085), 'slime', n=6, k=3, bone='Hips')
            s.spike((math.sin(a) * .27, .40, -.25 + .12 * i), (math.sin(a) * .29, .20, -.25 + .12 * i), .032, 'slime', n=5, steps=1, bone='Hips')
    return s


def crab(name, spec):
    col = rich(C(.80, .34, .22))
    s = four(name, .44, 0, (0, .58, -.42), None, (.45, .42, -.22), (.45, .42, .26), ('ClawL', 'Hips', (.42, .48, -.42)), ('ClawR', 'Hips', (-.42, .48, -.42)))
    s.paint('shell', 'shell', col, freq=5.0); s.paint('hide', 'skin', col, belly=C(.98, .86, .66)); s.paint('claw', 'plain', C(.98, .88, .72)); s.paint('barn', 'stone', C(.80, .78, .74)); s.paint('dark', 'plain', C(.16, .08, .1)); s.paint('weed', 'leaf', C(.24, .52, .26))
    s.blob((0, .52, .04), (.62, .30, .50), 'shell', n=12, k=6, bone='Hips', shape=lambda p: np.array([p[0] * (1 + .18 * (p[2] < 0)), max(p[1], -.16), p[2]]))
    s.blob((0, .40, .02), (.54, .16, .44), 'hide', n=10, k=4, bone='Hips')
    for i in range(7):             # a jagged front edge
        x = -.48 + .16 * i; z = -.40 + .05 * abs(i - 3) ** 1.3
        s.spike((x, .47, z), (x * 1.05, .46, z - .15), .060, 'hide', n=4, steps=1, bone='Hips')
    for x in (-1, 1):
        s.tube([(x * .15, .62, -.38), (x * .18, .82, -.48)], [.040, .034], 'hide', n=6, bone='Head')
    eyes(s, (.18, .90, -.50), .085, C(.2, .5, .75), lid=.40, out=.15)
    s.box((0, .40, -.45), (.22, .09, .04), 'dark', bevel=.02, bone='Head')
    for k in (-1, 0, 1):
        s.spike((k * .06, .43, -.47), (k * .05, .33, -.50), .024, 'claw', n=4, steps=1, bone='Head')
    for (side, x), big in zip(SIDES, (1.35, 1.0)):
        b = 'Claw' + side
        s.tube([(x * .44, .46, -.34), (x * .72, .46, -.44), (x * .70, .50, -.70)], [.085, .080, .070], 'hide', n=6, bone=b)
        c = vec(x * .66, .52, -.86)
        s.blob(c, (.155 * big, .17 * big, .19 * big), 'shell', n=8, k=5, bone=b)
        s.tube(bend([c + [x * .06, .05, -.10 * big], c + [x * .05, .12 * big, -.32 * big], c + [-x * .06, .02, -.52 * big]], 4), [.11 * big, .10 * big, .075 * big, .04 * big, .002], 'hide', n=6, bone=b)
        s.tube(bend([c + [-x * .02, -.09, -.08 * big], c + [-x * .02, -.15 * big, -.28 * big], c + [-x * .08, -.03, -.47 * big]], 4), [.08 * big, .072 * big, .055 * big, .03 * big, .002], 'claw', n=6, bone=b)
        for f, z, sp in (('F', -.20, -.12), ('F', .02, .0), ('B', .24, .12), ('B', .40, .26)):
            s.tube([(x * .48, .42, z), (x * .86, .60, z + sp * .7), (x * 1.06, .28, z + sp * 1.3), (x * 1.10, .0, z + sp * 1.6)], [.070, .062, .046, .004], 'hide', n=5, bone='Leg' + f + side)
    for p, r in (((.22, .76, .12), .08), ((-.05, .80, .20), .055), ((-.28, .72, .02), .065), ((.05, .78, -.08), .045)):
        s.tube([p, np.array(p) + [0, r * 1.2, 0]], [r * 1.2, r * .7], 'barn', n=7, bone='Hips', cap1='dark')
    s.tube(bend([(-.36, .70, .18), (-.52, .76, .30), (-.64, .56, .44), (-.62, .30, .52)], 5), [.05, .05, .045, .035, .02, .002], 'weed', n=4, flat=(1, .3), bone='Hips')
    return s


def boar(name, spec):
    col = rich(spec['color'])
    s = four(name, .72, 0, (0, .82, -.62), (0, .78, .78), (.24, .62, -.42), (.22, .62, .48))
    s.paint('hide', 'fur', col, belly=dk(col, .15), freq=26.0); s.paint('snout', 'skin', C(.80, .52, .44)); s.paint('tusk', 'plain', C(.97, .92, .78)); s.paint('hoof', 'plain', C(.20, .15, .15)); s.paint('dark', 'plain', C(.14, .08, .1))
    s.paint('thorn', 'wood', C(.42, .50, .22), grain='t', band=[(.6, 1, C(.82, .74, .42))]); s.paint('briar', 'foliage', C(.30, .46, .18), color2=C(.86, .30, .40), c2_at=.78)
    along(s, [(.86, .80, .12, .12, .14), (.70, .80, .32, .30, .30), (.36, .82, .38, .36, .38), (0, .90, .43, .44, .44), (-.36, .96, .46, .50, .46), (-.62, .92, .34, .36, .36), (-.72, .88, .2, .2, .2)], 'hide', n=11, bone='Hips')
    along(s, [(-.52, .90, .28, .28, .28), (-.74, .88, .30, .27, .28), (-.96, .78, .225, .19, .20), (-1.16, .68, .155, .125, .135), (-1.30, .63, .125, .105, .11)], 'hide', n=11, bone='Head')
    with s.at((0, .63, -1.315), (96, 0, 0)):
        s.lathe([(0, .03), (.125, .02), (.135, -.025), (.12, -.05)], 'snout', n=10, sz=.85, bone='Head')
    for side, x in SIDES:
        s.blob((x * .046, .64, -1.355), (.025, .032, .014), 'dark', n=6, k=2, bone='Head')
        s.tube(bend([(x * .12, .58, -1.12), (x * .24, .56, -1.20), (x * .28, .76, -1.24), (x * .24, .92, -1.14)], 5), [.052, .050, .044, .034, .020, .002], 'tusk', n=6, bone='Head')
        with s.at((x * .20, 1.10, -.66), euler(-20, x * 30, 0) @ euler(0, 0, -x * 38)):
            s.slab([(-.075, 0), (.075, 0), (.05, .15), (0, .24), (-.05, .12)], .045, 'snout', edge='hide', back='hide', bulge=.012, inset=.25, bone='Head')
        for f, z, w in (('F', -.42, .15), ('B', .48, .145)):
            b = 'Leg' + f + side
            s.tube([(x * .25, .74, z), (x * .27, .44, z + (.02 if f == 'F' else .07)), (x * .26, .22, z), (x * .26, .10, z - .01)], [w * 1.25, w * .8, w * .52, w * .55], 'hide', n=7, bone=b)
            for k in (-1, 1):
                s.blob((x * .26 + k * .040, .055, z - .03), (.045, .055, .075), 'hoof', n=6, k=3, bone=b, shape=lambda p: np.array([p[0], max(p[1], -.052), p[2]]))
    eyes(s, (.185, .985, -.90), .048, C(.95, .55, .12), lid=.46, out=.55, tilt=24)
    mouth(s, 'hide', .555, .14, -.98)
    for i in range(8):             # its thorned back
        z = -.72 + .20 * i
        for j in (-1, 0, 1):
            y = curve([(-.72, 1.18), (-.36, 1.45), (0, 1.33), (.36, 1.17), (.72, 1.08)], z) - .07 * abs(j)
            p = vec(j * .13, y - .04, z + .05 * abs(j))
            s.spike(p, p + vec(j * .12, .24 - .03 * abs(j), .14), .046, 'thorn', n=5, bone='Hips' if z > -.55 else 'Head')
    for x, z in ((.18, -.30), (-.2, .0), (.15, .35)):
        s.blob((x, 1.30 - .15 * z, z), (.15, .09, .17), 'briar', n=7, k=3, bone='Hips')
    s.tube(bend([(0, .84, .84), (.02, .82, .98), (.10, .92, 1.03), (.04, .98, .96), (.0, .88, .98), (.06, .80, 1.12)], 8), [(0, .035), (1, .014)], 'hide', n=5, bone='Tail')
    return s


def coyote(name, spec):
    col = rich(spec['color'])
    s = four(name, .80, 0, (0, 1.02, -.62), (0, .86, .66), (.17, .76, -.42), (.18, .78, .46))
    cream = C(.95, .88, .74)
    s.paint('hide', 'fur', col, belly=cream, freq=30.0); s.paint('dark', 'fur', dk(col, .55), freq=30.0); s.paint('cream', 'fur', cream, freq=36.0); s.paint('nose', 'plain', C(.14, .1, .12)); s.paint('claw', 'plain', C(.3, .24, .22)); s.paint('tooth', 'plain', C(.98, .95, .84))
    s.paint('ban', 'cloth', C(.78, .16, .13), motif='dots', motif_at=(.2, .9), motif_n=16, motif_color=C(.98, .9, .75)); s.paint('hat', 'cloth', C(.36, .23, .15)); s.paint('band', 'leather', C(.80, .60, .25)); s.paint('inner', 'plain', C(.92, .6, .52)); s.paint('sack', 'cloth', C(.66, .54, .34), folds=4)
    along(s, [(.74, .86, .10, .10, .12), (.58, .86, .21, .19, .22), (.28, .84, .20, .20, .20), (-.05, .86, .22, .23, .27), (-.36, .90, .25, .26, .32), (-.56, .96, .19, .20, .24), (-.68, 1.0, .10, .1, .12)], 'hide', bone='Hips')
    s.tube([(0, .92, -.50), (0, 1.10, -.66), (0, 1.22, -.74)], [.20, .165, .15], 'hide', n=9, bone='Head')
    along(s, [(-.56, 1.24, .10, .10, .10), (-.64, 1.27, .175, .15, .15), (-.78, 1.27, .19, .16, .155), (-.90, 1.23, .15, .12, .12), (-1.05, 1.17, .085, .070, .070), (-1.24, 1.13, .055, .048, .050), (-1.27, 1.13, .02, .02, .02)], 'hide', bone='Head')
    s.blob((0, 1.165, -1.265), (.044, .034, .034), 'nose', n=6, k=3, bone='Head')
    along(s, [(-.86, 1.11, .11, .04, .05), (-1.05, 1.085, .065, .03, .035), (-1.20, 1.085, .035, .015, .02)], 'cream', n=8, bone='Head')
    for side, x in SIDES:
        for z in (-1.20, -1.12, -1.04):
            s.spike((x * .045, 1.105, z), (x * .047, 1.06, z), .013, 'tooth', n=4, steps=1, bone='Head')
        with s.at((x * .125, 1.36, -.70), euler(-6, x * 14, 0) @ euler(0, 0, -x * 16)):
            s.slab([(-.068, 0), (.068, 0), (.055, .13), (0, .33), (-.05, .15)], .036, 'inner', edge='dark', back='dark', bulge=.010, inset=.26, bone='Head')
        for a, ln in ((-15, .15), (-45, .16)):
            d = vec(x * math.cos(math.radians(a)), math.sin(math.radians(a)), .35)
            s.spike(vec(x * .15, 1.22, -.72), vec(x * .15, 1.22, -.72) + d * ln, .065, 'cream', n=4, steps=1, bone='Head')
        for f, z in (('F', -.42), ('B', .46)):
            b = 'Leg' + f + side
            pts = [(x * .18, .86, z), (x * .19, .52, z + .02), (x * .185, .26, z - .01), (x * .185, .08, z - .02)] if f == 'F' else [(x * .19, .84, z), (x * .20, .56, z - .04), (x * .19, .34, z + .15), (x * .19, .08, z + .05)]
            s.tube(pts, [.115 if f == 'F' else .15, .072, .044, .042], ['hide', 'hide', 'dark'], n=7, bone=b)
            paw(s, (x * .187, .05, (z - .05 if f == 'F' else z + .01)), .058, b, 'dark')
    eyes(s, (.105, 1.31, -.895), .046, C(1, .78, .2), lid=.40, tilt=18)
    s.belt((0, 1.02, -.62), .205, .20, .13, .014, 'ban', n=11, tilt=(-28, 0, 0), bone='Head')
    s.slab([(-.17, .05), (.17, .05), (0, -.22)], .025, 'ban', c=(0, .97, -.84), rot=(-16, 0, 0), bulge=.01, bone='Head')
    with s.at((0, 1.405, -.735), (-8, 0, 12), bone='Head'):
        s.lathe([(.145, -.005), (.28, -.018), (.30, .010), (.145, .012), (.135, .10), (.10, .16), (.03, .13)], 'hat', n=11, cap0=False)
        s.belt((0, .035, 0), .143, .143, .035, .006, 'band', n=11)
    s.tube(bend([(0, .90, .70), (.02, .84, .96), (.08, .60, 1.20), (.12, .50, 1.50)], 6), [.07, .11, .14, .145, .11, .06, .004], ['hide'] * 4 + ['dark'] * 2, n=8, bone='Tail')
    s.tube(bend([(-.16, 1.02, .10), (-.30, .92, .12), (-.33, .70, .14), (-.30, .52, .14)], 4), [.05, .11, .165, .15, .05], 'sack', n=8, bone='Hips')
    s.belt((0, .87, .10), .225, .245, .06, .012, 'band', n=11, tilt=(90, 0, 0), bone='Hips')
    return s


def scorpion(name, spec):
    col = rich(spec['color'])
    s = four(name, .38, 0, (0, .44, -.50), (0, .44, .55), (.32, .36, -.22), (.32, .36, .24), ('ClawL', 'Hips', (.30, .40, -.50)), ('ClawR', 'Hips', (-.30, .40, -.50)))
    s.paint('shell', 'shell', col, freq=5.5); s.paint('hide', 'skin', dk(col, .15), belly=lt(col, .35)); s.paint('claw', 'plain', lt(col, .35)); s.paint('sting', 'glow', C(.62, .95, .35), glow=.7); s.paint('tip', 'plain', C(.16, .1, .12))
    for i, (z, r) in enumerate(((-.42, .30), (-.20, .37), (.04, .40), (.28, .36), (.48, .27))):   # plates overlapping down its back
        s.blob((0, .42, z), (r, .20 - .012 * abs(i - 2), .19), 'shell', n=10, k=5, bone='Hips', shape=lambda p: np.array([p[0], max(p[1], -.10), p[2]]))
    s.blob((0, .43, -.60), (.27, .17, .22), 'shell', n=10, k=5, bone='Head')
    eyes(s, (.10, .56, -.70), .060, C(.95, .35, .15), lid=.4, tilt=22)
    for side, x in SIDES:
        s.spike((x * .07, .38, -.78), (x * .03, .30, -.92), .040, 'claw', n=5, curl=(x * .05, 0, 0), bone='Head')
        b = 'Claw' + side
        s.tube([(x * .28, .40, -.46), (x * .58, .46, -.54), (x * .62, .46, -.84)], [.080, .072, .066], 'hide', n=6, bone=b)
        c = vec(x * .56, .47, -1.02)
        s.blob(c, (.15, .13, .20), 'shell', n=8, k=5, bone=b)
        s.tube(bend([c + [x * .07, .02, -.12], c + [x * .10, .03, -.34], c + [-x * .02, .0, -.52]], 4), [.085, .08, .06, .035, .002], 'hide', n=6, bone=b)
        s.tube(bend([c + [-x * .06, .0, -.12], c + [-x * .10, .0, -.30], c + [-x * .04, .0, -.46]], 4), [.065, .06, .045, .026, .002], 'claw', n=6, bone=b)
        for f, z, sp in (('F', -.26, -.22), ('F', -.06, -.06), ('B', .14, .08), ('B', .34, .24)):
            s.tube([(x * .30, .38, z), (x * .62, .60, z + sp * .6), (x * .84, .24, z + sp), (x * .90, 0, z + sp * 1.25)], [.062, .054, .040, .003], 'hide', n=5, bone='Leg' + f + side)
    P = bend([(0, .44, .56), (0, .60, .90), (0, 1.02, 1.08), (0, 1.42, .84), (0, 1.46, .44)], 6)
    for i, p in enumerate(P[:-1]):
        s.blob(p, .165 - .014 * i, 'shell', n=8, k=5, bone='Tail')
    s.blob(P[-1], (.115, .125, .135), 'sting', n=8, k=5, bone='Tail')
    s.tube(bend([P[-1] + [0, .02, -.10], P[-1] + [0, .02, -.26], P[-1] + [0, -.18, -.34]], 3), [.060, .048, .028, .001], 'tip', n=6, bone='Tail')
    return s


def crawler(name, spec):
    col = rich(spec['color'])
    s = four(name, .45, 0, (0, .62, -.68), (0, .40, .62), (.24, .40, -.35), (.24, .38, .35), ('ClawL', 'Hips', (.18, .56, -.85)), ('ClawR', 'Hips', (-.18, .56, -.85)))
    s.paint('shell', 'shell', col, freq=4.5); s.paint('hide', 'skin', C(.74, .60, .48), belly=C(.88, .76, .60)); s.paint('leg', 'plain', C(.60, .40, .26)); s.paint('maw', 'glow', C(1, .62, .18), glow=.8); s.paint('tooth', 'plain', C(.98, .93, .78)); s.paint('ore', 'gem', C(1, .78, .26), glow=.45)
    pts = bend([(0, .92, -.86), (0, .74, -.62), (0, .46, -.28), (0, .44, .16), (0, .40, .60), (0, .30, 1.0), (0, .22, 1.3)], 10)
    for i, p in enumerate(pts):    # a many-ringed body, rearing at the front
        r = curve([(0, .20), (.18, .25), (.5, .27), (.8, .20), (1, .08)], i / 10)
        b = 'Head' if i < 2 else ('Tail' if i > 6 else 'Hips')
        s.blob(p, (r, r * .82, r * .78), 'shell', n=9, k=5, bone=b)
        s.blob(p + [0, -.05, 0], (r * .84, r * .72, r * .72), 'hide', n=8, k=4, bone=b)
        if 1 < i < 10:
            for side, x in SIDES:
                s.tube([p + [x * r * .8, -.06, 0], p + [x * (r + .24), .04, .03 * (i - 5)], vec(x * (r + .36), .0, p[2] + .05 * (i - 5))], [.042, .036, .003], 'leg', n=5, bone=('LegF' if i < 5 else 'LegB') + side)
        if i in (2, 4, 6, 7):
            s.gem(p + [(.09 if i % 4 else -.09), r * .78, 0], .05, .16, 'ore', n=5, rot=(0, 30 * i, 14 if i % 4 else -14), bone=b)
    c = pts[0]                     # no eyes: a round lit maw of teeth, feelers tasting the air
    with s.at(c + [0, -.01, -.13], (78, 0, 0)):
        s.lathe([(.0, -.06), (.12, -.05), (.155, .02), (.17, .05)], 'maw', n=11, cap0=False, cap1=False, bone='Head'); s.lathe([(.17, .05), (.20, -.02), (.19, -.10)], 'hide', n=11, cap0=False, cap1=False, bone='Head')
    for i in range(11):
        a = i * math.tau / 11
        o = euler(-12, 0, 0) @ vec(math.sin(a), math.cos(a), 0)
        s.spike(c + [0, -.01, -.17] + o * .155, c + [0, -.03, -.21] + o * .05, .030, 'tooth', n=4, steps=1, bone='Head')
    for side, x in SIDES:
        s.tube(bend([c + [x * .14, -.08, -.12], c + [x * .30, -.14, -.30], c + [x * .14, -.20, -.50]], 4), [.062, .056, .044, .026, .002], 'leg', n=6, bone='Claw' + side)
        s.tube(bend([c + [x * .10, .14, -.06], c + [x * .26, .40, -.24], c + [x * .48, .42, -.60]], 5), [.026, .022, .018, .014, .009, .002], 'leg', n=4, bone='Head')
    return s


def gator(name, spec):
    col = rich(spec['color'])
    s = four(name, .46, 0, (0, .52, -.70), (0, .46, .70), (.34, .42, -.44), (.34, .42, .48))
    pale = C(.86, .82, .54)
    s.paint('hide', 'scales', col, belly=pale, freq=11.0); s.paint('scute', 'wood', dk(col, .25), grain='t'); s.paint('jaw', 'scales', pale, freq=16.0); s.paint('tooth', 'plain', C(.98, .95, .84)); s.paint('mouth', 'skin', C(.82, .34, .36)); s.paint('claw', 'plain', C(.92, .86, .7)); s.paint('dark', 'plain', C(.1, .08, .08)); s.paint('iron', 'metal', C(.46, .44, .46), rust=C(.5, .28, .16))
    along(s, [(.80, .46, .20, .17, .16), (.50, .48, .36, .26, .24), (.10, .50, .44, .30, .28), (-.35, .52, .40, .28, .26), (-.66, .54, .28, .22, .20), (-.78, .54, .16, .14, .12)], 'hide', n=11, bone='Hips')
    along(s, [(-.62, .56, .24, .19, .15), (-.84, .60, .29, .19, .10), (-1.02, .58, .24, .13, .06), (-1.30, .55, .17, .08, .04, 3.0), (-1.62, .55, .15, .08, .04, 3.0), (-1.74, .56, .10, .05, .03)], 'hide', bone='Head')
    along(s, [(-.66, .42, .20, .05, .10), (-.90, .36, .22, .05, .09), (-1.28, .36, .145, .04, .06, 3.0), (-1.60, .38, .11, .03, .045), (-1.68, .39, .05, .02, .02)], 'jaw', n=9, bone='Head')
    s.box((0, .455, -1.18), (.24, .02, .86), 'mouth', bone='Head')
    for side, x in SIDES:
        for i in range(7):
            z = -1.68 + .13 * i; w = .125 + .010 * i
            s.spike((x * w, .515, z), (x * w, .435, z), .022, 'tooth', n=4, steps=1, bone='Head')
            if i % 2:
                s.spike((x * (w - .015), .40, z + .06), (x * (w - .01), .485, z + .06), .020, 'tooth', n=4, steps=1, bone='Head')
        s.blob((x * .055, .625, -1.68), (.035, .03, .04), 'dark', n=6, k=2, bone='Head')
        s.blob((x * .165, .755, -.86), (.105, .09, .115), 'hide', n=8, k=4, bone='Head')
        for f, z in (('F', -.44), ('B', .48)):
            b = 'Leg' + f + side
            s.tube([(x * .30, .48, z), (x * .56, .40, z + .03), (x * .60, .10, z - .04)], [.135, .115, .085], 'hide', n=7, bone=b)
            paw(s, (x * .60, .07, z - .09), .105, b, 'hide', n=4)
        for i in range(9):
            z = -.55 + .16 * i; y = curve([(-.55, .76), (.1, .80), (.75, .64)], z)
            s.spike((x * .12, y - .03, z), (x * .13, y + .10, z + .05), .062, 'scute', n=4, steps=1, bone='Hips')
    eyes(s, (.175, .80, -.915), .070, C(.98, .82, .2), slit=True, lid=.42, out=.5, tilt=16)
    P = bend([(0, .46, .74), (.08, .38, 1.15), (.30, .30, 1.55), (.62, .30, 1.85)], 7)
    s.tube(P, [(0, .20), (.5, .12), (1, .012)], 'hide', n=8, bone='Tail')
    for i in range(1, 7):
        s.spike(P[i] + [0, .20 * (1 - i / 7), 0], P[i] + [0, .20 * (1 - i / 7) + .13, .05], .055, 'scute', n=4, steps=1, bone='Tail')
    s.belt((0, .50, .14), .455, .315, .10, .012, 'iron', n=12, tilt=(90, 0, 0), bone='Hips')
    return s


# ------------------------------------------------------------------ hovering
def floater(name, y=1.15, wings=(.22, 0), tail=True, head=(.15, -.3)):
    j = [('Hips', 'Bob', (0, y, 0)), ('Head', 'Hips', (0, y + head[0], head[1]))]
    if wings:
        j += [('WingL', 'Hips', (wings[0], y + wings[1], 0)), ('WingR', 'Hips', (-wings[0], y + wings[1], 0))]
    return start(name, *j, *([('Tail', 'Hips', (0, y - .25, .05))] if tail else []))


def marsh_sprite(name, spec):
    col = rich(spec['color'], 1.2)
    s = floater(name, 1.1, (.16, .22), True, (.30, 0))
    s.paint('skin', 'skin', col, belly=lt(col, .5)); s.paint('hide', 'skin', dk(col, .1)); s.paint('leaf', 'leaf', C(.30, .62, .26), color2=C(.72, .88, .36)); s.paint('petal', 'leaf', C(.98, .62, .80), color2=C(1, .92, .85), veins=False); s.paint('wing', 'leaf', C(.70, .95, .92), color2=C(.95, 1, .9), tip=.2); s.paint('bud', 'glow', C(1, .92, .45))
    s.blob((0, 1.04, 0), (.15, .20, .14), 'leaf', n=9, k=5, bone='Hips')
    s.blob((0, 1.46, -.01), (.255, .245, .235), 'skin', n=11, k=7, bone='Head')
    eyes(s, (.098, 1.47, -.185), .078, C(.20, .52, .30), lid=.10, out=.25, tilt=4)
    mouth(s, 'skin', 1.335, .07, -.1, up=.35)
    for i in range(7):             # a waterlily for a hat
        with s.at((0, 1.645, .02), euler(0, i * 360 / 7, 0) @ euler(52 if i % 2 else 66, 0, 0)):
            s.slab([(-.05, 0), (.05, 0), (.10, .16), (0, .32), (-.10, .16)], .018, 'petal', bulge=.014, bone='Head')
    s.tube(bend([(0, 1.66, .02), (.03, 1.84, .0), (.10, 1.94, -.06)], 3), .012, 'leaf', n=4, bone='Head'); s.blob((.11, 1.96, -.07), .045, 'bud', n=6, k=4, bone='Head')
    for side, x in SIDES:
        s.spike((x * .22, 1.50, .02), (x * .44, 1.62, .10), .055, 'skin', n=5, flat=(1, .5), bone='Head')
        s.tube(bend([(x * .11, 1.14, -.02), (x * .27, 1.02, -.07), (x * .30, .86, -.15)], 3), [.038, .034, .03, .042], 'skin', n=5, bone='Hips')
        for deg, ln, w in ((56, .74, .15), (108, .52, .12)):
            with s.at((x * .10, 1.22, .10), euler(0, -x * 18, 0) @ euler(0, 0, -x * deg)):
                s.slab([(-w * .25, 0), (w * .25, 0), (w * 1.05, ln * .55), (w * .5, ln * .93), (0, ln), (-w * .7, ln * .8), (-w * .8, ln * .4)], .012, 'wing', bulge=.006, bone='Wing' + side)
        s.tube(bend([(x * .06, .92, 0), (x * .09, .76, .04), (x * .06, .60, .08)], 3), [.05, .038, .03, .035], 'skin', n=5, bone='Tail')
    for i in range(9):
        with s.at((0, .98, 0), euler(0, i * 40, 0) @ euler(150, 0, 0)):
            s.slab([(-.04, 0), (.04, 0), (.075, .13), (0, .30), (-.075, .13)], .014, 'leaf', bulge=.008, bone='Tail' if i % 2 else 'Hips')
    return s


def wisp(name, spec, neon=False):
    s = floater(name, 1.15, None, True, (0, -.28))
    a, b, hot = (C(.42, .55, 1.0), C(.30, .28, .72), C(.92, .97, 1)) if not neon else (C(1, .28, .82), C(.30, .95, .95), C(1, .92, 1))
    s.paint('flame', 'glow', a, cool=b, hot=hot, glow=.85); s.paint('edge', 'glow', b, cool=dk(b, .3), glow=.6); s.paint('core', 'glow', hot, glow=1); s.paint('dark', 'plain', C(.07, .05, .14)); s.paint('spark', 'gem', a, glow=1)
    s.tube(bend([(0, .74, .0), (0, .98, 0), (0, 1.22, .0), (.02, 1.52, .05), (.10, 1.82, .13), (.02, 2.05, .16)], 9), [(0, .10), (.22, .34), (.42, .36), (.62, .26), (.82, .11), (1, .002)], 'flame', n=10, bone='Hips')
    for i in range(7):             # tongues of flame licking up round it
        an = i * math.tau / 7 + .45
        d = vec(math.sin(an), 0, -math.cos(an))
        if d[2] < -.75:
            continue
        s.tube(bend([d * .20 + [0, .90, 0], d * .40 + [0, 1.08, 0], d * .43 + [0, 1.34, .03], d * .30 + [.03, 1.62 + .10 * (i % 3), .08]], 4), [.07, .115, .10, .055, .001], 'edge', n=5, bone='Hips')
    s.tube(bend([(0, .92, .02), (.03, .66, .08), (-.03, .42, .18), (.05, .20, .34)], 6), [(0, .20), (.5, .12), (1, .001)], 'edge', n=7, bone='Tail')
    for x in (-1, 1):              # a face burnt into the light
        s.blob((x * .125, 1.24, -.315), (.075, .105, .035), 'dark', n=8, k=4, rot=(0, -x * 20, -x * 14), bone='Head')
        s.blob((x * .125, 1.23, -.345), (.030, .038, .020), 'core', n=6, k=3, bone='Head')
    s.slab([(-.11, .025), (-.06, -.015), (0, .015), (.06, -.015), (.11, .025), (.07, -.065), (0, -.085), (-.07, -.065)], .03, 'dark', c=(0, 1.055, -.335), bone='Head')
    for i in range(5):
        an = i * 1.257
        s.gem((math.sin(an) * .56, 1.05 + .16 * math.cos(an * 2), math.cos(an) * .56), .042, .12, 'spark', n=4, bone='Hips')
    return s


def moth(name, spec):
    col = rich(spec['color'], 1.25)
    s = floater(name, 1.2, (.13, .08), False, (.18, -.12))
    s.paint('fluff', 'fur', C(.95, .90, .98), freq=26.0); s.paint('body', 'fur', C(.62, .44, .78), belly=C(.92, .84, .96), freq=26.0); s.paint('hide', 'fur', C(.62, .44, .78), freq=30.0); s.paint('wing', 'leaf', col, color2=C(.52, .28, .72), c0=.5, c1=1.0, tip=.2); s.paint('dark', 'plain', C(.24, .13, .30))
    s.blob((0, 1.18, .02), (.19, .19, .21), 'fluff', n=9, k=5, bone='Hips')
    s.tube([(0, 1.12, .14), (0, 1.0, .34), (0, .86, .52), (0, .80, .62)], [.15, .17, .12, .01], 'body', n=8, bone='Hips')
    s.blob((0, 1.40, -.17), (.185, .175, .17), 'body', n=10, k=6, bone='Head')
    eyes(s, (.115, 1.43, -.27), .098, C(.86, .30, .52), lid=.10, out=.5)
    mouth(s, 'body', 1.31, .05, -.2)
    for i in range(9):
        a = i * math.tau / 9
        s.spike((math.sin(a) * .12, 1.27, -.05 - math.cos(a) * .10), (math.sin(a) * .28, 1.20 + .03 * (i % 2), -.05 - math.cos(a) * .24), .075, 'fluff', n=5, steps=1, bone='Hips')
    for side, x in SIDES:
        P = bend([(x * .06, 1.55, -.20), (x * .18, 1.78, -.24), (x * .34, 1.86, -.34)], 5)
        s.tube(P, [.014, .013, .012, .010, .008, .003], 'dark', n=4, bone='Head')
        for p in P[1:]:
            s.spike(p, p + [x * .02, .09, .0], .018, 'fluff', n=3, steps=1, bone='Head'); s.spike(p, p + [x * .05, -.07, .0], .018, 'fluff', n=3, steps=1, bone='Head')
        root = vec(x * .13, 1.26, .04)
        for out in ([(0, 0), (.10, .22), (.45, .56), (.86, .66), (.98, .48), (.86, .12), (.52, -.04), (.12, -.05)], [(0, -.02), (.42, -.06), (.66, -.22), (.62, -.46), (.42, -.62), (.32, -.50), (.14, -.32)]):
            with s.at(root, euler(0, -x * 12, 0), (x, 1, 1)):
                s.slab(out, .020, 'wing', bulge=.012, bone='Wing' + side)
        for ex, ey, r in ((.66, .36, .12), (.44, -.34, .085)):   # eyespots
            def spot(t, names, c=root + euler(0, -x * 12, 0) @ vec(x * ex, ey, 0), r=r):
                m = t.mat == names.index('wing'); d = np.linalg.norm(t.P - c, axis=1)
                t.rgb[m & (d < r)] = C(.24, .12, .34); t.rgb[m & (d < r * .72)] = C(1, .82, .36); t.rgb[m & (d < r * .40)] = C(.10, .05, .16)
            s.decal(spot)
        for i in range(3):
            s.tube([(x * .08, 1.08, -.06 + .09 * i), (x * .20, .98, -.10 + .09 * i), (x * .16, .84, -.12 + .10 * i)], [.022, .018, .010], 'dark', n=4, bone='Hips')
    return s


def stormhawk(name, spec):
    col = rich(spec['color'])
    s = floater(name, 1.15, (.20, .10), False, (.22, -.42))
    s.paint('plume', 'fur', col, belly=C(.90, .92, .96), freq=22.0); s.paint('dark', 'fur', dk(col, .45), freq=22.0); s.paint('feather', 'leaf', dk(col, .2), color2=C(.97, .90, .45), c0=.72, c1=.86, tip=.3); s.paint('hide', 'fur', dk(col, .3), freq=30); s.paint('beak', 'plain', C(.98, .76, .22)); s.paint('claw', 'plain', C(.2, .17, .22)); s.paint('bolt', 'glow', C(.62, .85, 1), hot=C(1, 1, 1))
    s.tube(bend([(0, 1.34, -.46), (0, 1.22, -.22), (0, 1.10, .10), (0, 1.06, .42)], 6), [.17, .225, .27, .27, .21, .13, .05], 'plume', n=9, bone='Hips')
    along(s, [(-.30, 1.36, .13, .13, .14), (-.44, 1.42, .185, .17, .17), (-.60, 1.42, .165, .15, .15), (-.70, 1.40, .10, .09, .09)], 'plume', n=9, bone='Head')
    s.tube(bend([(0, 1.42, -.66), (0, 1.43, -.80), (0, 1.33, -.88), (0, 1.24, -.85)], 4), [.075, .070, .050, .024, .001], 'beak', n=6, bone='Head'); s.tube([(0, 1.35, -.68), (0, 1.335, -.80)], [.05, .015], 'beak', n=5, bone='Head')
    eyes(s, (.115, 1.47, -.60), .056, C(1, .85, .25), lid=.42, out=.6, tilt=26)
    for i in range(4):
        s.spike((0, 1.56 - .02 * i, -.50 + .07 * i), (0, 1.68 - .05 * i, -.32 + .10 * i), .055, 'dark', n=4, steps=1, bone='Head')
    for side, x in SIDES:
        b = 'Wing' + side
        J = [vec(x * .20, 1.24, -.06), vec(x * .58, 1.46, -.10), vec(x * 1.02, 1.38, -.02), vec(x * 1.30, 1.28, .10)]
        s.tube(J, [.11, .095, .07, .035], 'plume', n=6, flat=(1, .7), bone=b)
        for i in range(9):         # long pinions, a flash of lightning at their tips
            u = i / 8
            p = curve([(k / 3, q) for k, q in enumerate(J)], .10 + .90 * u)
            ang = math.radians(lerp(6, 78, u ** 1.3)); ln = lerp(.44, .62, math.sin(u * 2.4))
            d = vec(x * math.sin(ang), -.05, math.cos(ang)); sd = np.cross(d, [0, 1, 0]); sd /= np.linalg.norm(sd)
            pts = np.array([p - sd * .036, p + sd * .036, p + d * ln * .7 + sd * .072, p + d * ln, p + d * ln * .7 - sd * .072])
            f = [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5)] + [(k, k + 5, (k + 1) % 5 + 5, (k + 1) % 5) for k in range(5)]
            st = [[(.3, 0), (.7, 0), (1, .7), (.5, 1), (0, .7)], [(0, .7), (.5, 1), (1, .7), (.7, 0), (.3, 0)]] + [[(.5, .5)] * 4] * 5
            s.mesh(np.concatenate([pts + [0, .01, 0], pts - [0, .01, 0]]), f, 'feather', st=st, bone=b)
        s.tube([(x * .11, .92, .14), (x * .12, .76, .06)], [.05, .032], 'beak', n=5, bone='Hips')
        for k in (-1, 0, 1):
            s.spike((x * .12 + k * .03, .76, .05), (x * .12 + k * .06, .66, -.06), .024, 'claw', n=4, bone='Hips')
    for i in range(5):
        with s.at((0, 1.05, .46), euler(104, (i - 2) * 13, 0)):
            s.slab([(-.04, 0), (.04, 0), (.06, .30), (0, .42), (-.06, .30)], .016, 'feather', bulge=.005, bone='Hips')
    for i in range(3):             # a crackle round it
        a = i * 2.1 + .5
        s.tube([vec(math.sin(a) * .5, .95 + .1 * i, math.cos(a) * .4) + vec(.09 * (-1) ** k, .11 * k, .03 * k) for k in range(4)], [.004, .024, .020, .002], 'bolt', n=3, bone='Hips')
    return s


def hail_devil(name, spec):
    s = floater(name, 1.15, None, True, (.62, -.10))
    s.paint('wind', 'cloth', C(.66, .80, .97), stripes=C(.90, .96, 1), stripe_way='along', stripe_n=5, brush=.25); s.paint('ice', 'gem', C(.62, .86, 1), glow=.35); s.paint('snow', 'stone', C(.92, .95, 1), crack=8); s.paint('dark', 'plain', C(.12, .16, .34)); s.paint('eye', 'glow', C(.6, .95, 1), hot=C(1, 1, 1))
    wide = lambda y: .08 + .52 * ((y - .05) / 1.75) ** 1.25
    P = [vec(.10 * math.sin(i * 1.05), .05 + 1.75 * i / 9, .10 * math.cos(i * 1.05)) for i in range(10)]
    s.tube(P, [wide(p[1]) * (1 + .12 * (i % 2)) + .001 for i, p in enumerate(P)], 'wind', n=11, bone=lambda p: 'Tail' if p[1] < .85 else 'Hips', twist=90)
    for k in range(3):             # ribbons of wind wound round the funnel
        q = [vec(math.sin(k * 2.1 + i * .62) * (wide(.35 + .13 * i) + .09), .35 + .13 * i, math.cos(k * 2.1 + i * .62) * (wide(.35 + .13 * i) + .09)) for i in range(9)]
        s.tube(q, [.002, .035, .05, .055, .06, .055, .05, .035, .002], 'snow', n=4, flat=(.45, 1.2), bone='Hips')
    s.blob((0, 1.98, -.10), (.36, .30, .34), 'snow', n=9, k=5, bone='Head', crease=25, shape=lambda p: p * (1 + .10 * math.sin(p[0] * 23) * math.cos(p[1] * 19)))
    for x in (-1, 1):
        s.box((x * .145, 2.02, -.40), (.15, .075, .05), 'dark', rot=(0, -x * 20, x * 20), bone='Head'); s.blob((x * .145, 2.015, -.425), (.045, .030, .02), 'eye', n=6, k=3, bone='Head')
        s.gem((x * .26, 2.26, -.02), .085, .42, 'ice', n=5, rot=(6, 0, -x * 28), bone='Head')
    s.slab([(-.16, .04), (-.09, -.02), (-.03, .03), (.03, -.02), (.09, .03), (.16, .04), (.10, -.09), (-.10, -.09)], .04, 'dark', c=(0, 1.835, -.405), bone='Head')
    s.gem((0, 2.36, .0), .080, .40, 'ice', n=5, bone='Head')
    for i in range(10):
        a = i * 2.4; y = .35 + .15 * i
        s.gem((math.sin(a) * (wide(y) + .22), y, math.cos(a) * (wide(y) + .22)), .060 + .02 * (i % 3), .17 + .05 * (i % 2), 'ice', n=5, rot=(i * 40, i * 25, 0), bone='Hips' if y > .8 else 'Tail')
    return s


# ------------------------------------------------------------------ walking weeds
def weed_joints(name, hips, head, arm, leg):
    return start(name, ('Hips', 'Bob', (0, hips, 0)), ('Head', 'Hips', head), ('ArmL', 'Hips', arm), ('ArmR', 'Hips', (-arm[0], *arm[1:])), ('LegL', 'Bob', leg), ('LegR', 'Bob', (-leg[0], *leg[1:])))


def sprout(name, spec):
    col = rich(spec['color'], 1.15)
    s = weed_joints(name, .30, (0, .95, 0), (.20, .66, 0), (.13, .28, 0))
    s.paint('stalk', 'plain', dk(col, .1), brush=.3); s.paint('bulb', 'foliage', col, color2=lt(col, .3), freq=9.0); s.paint('hide', 'plain', col); s.paint('leaf', 'leaf', col, color2=lt(col, .35)); s.paint('fluff', 'leaf', C(.80, .36, .78), color2=C(1, .72, .92), tip=.7, veins=False); s.paint('thorn', 'plain', C(.96, .90, .62)); s.paint('root', 'wood', C(.46, .32, .18), grain='t')
    s.tube(bend([(0, .22, 0), (0, .46, 0), (.02, .70, 0), (0, .92, 0)], 5), [.17, .185, .15, .11, .10, .12], 'stalk', n=8, bone='Hips')
    s.blob((0, 1.16, 0), (.38, .34, .36), 'bulb', n=11, k=7, bone='Head')
    eyes(s, (.145, 1.17, -.295), .100, C(.42, .24, .10), lid=.14, out=.3)
    mouth(s, 'bulb', .985, .13, -.1, up=.5, th=.013)
    for i in range(14):            # a thistle's purple shock
        a = i * 2.4; r = .05 + .16 * (i / 14) ** .6
        b = vec(math.sin(a) * r, 1.45, math.cos(a) * r)
        s.spike(b, b + vec(math.sin(a) * (.10 + r * .9), .42 - r * .7, math.cos(a) * (.10 + r * .9)), .055, 'fluff', n=4, steps=1, flat=(1, .5), bone='Head')
    for i in range(16):
        a = i * 2.4; e = math.radians(-52 + 6 * i)
        d = vec(math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e))
        if d[2] > -.45:
            p = vec(0, 1.16, 0) + d * [.37, .33, .35]
            s.spike(p, p + d * .11, .026, 'thorn', n=4, steps=1, bone='Head')
    for side, x in SIDES:
        with s.at((x * .13, .66, -.01), euler(0, x * 14, 0) @ euler(0, 0, -x * 62)):
            s.slab([(-.04, 0), (.04, 0), (.13, .16), (.08, .22), (.15, .34), (.07, .40), (.05, .52), (0, .62), (-.05, .52), (-.07, .40), (-.15, .34), (-.08, .22), (-.13, .16)], .024, 'leaf', bulge=.02, bone='Arm' + side)
        s.tube([(x * .10, .30, 0), (x * .19, .17, -.02), (x * .21, .04, -.09)], [.085, .066, .052], 'root', n=6, bone='Leg' + side)
        for k in (-1, 0, 1):
            s.spike((x * .21, .04, -.07), (x * .21 + k * .12, .012, -.24), .036, 'root', n=4, bone='Leg' + side)
    return s


def briarwick(name, spec):
    col = rich(spec['color'])
    s = weed_joints(name, .45, (0, 1.35, -.10), (.42, 1.20, 0), (.24, .50, 0))
    s.paint('bark', 'wood', C(.44, .32, .20), grain='y', ga=22.0, moss=col); s.paint('hide', 'wood', C(.36, .26, .16), grain='x'); s.paint('briar', 'wood', C(.34, .42, .18), grain='t'); s.paint('thorn', 'plain', C(.95, .86, .60)); s.paint('leafm', 'foliage', col, color2=lt(col, .35), blooms=C(.92, .20, .34), bloom_at=.72, bloomfreq=11.0); s.paint('dark', 'plain', C(.12, .07, .07))
    s.paint('rose', 'leaf', C(.90, .16, .30), color2=C(1, .5, .5), veins=False); s.paint('eye', 'glow', C(1, .75, .2))
    rip = lambda k: (lambda a, p: p * (1 + .13 * math.sin(a * 5 + k)))
    s.loft([((0, .42, .02), .36, .32, dict(shape=rip(0))), ((0, .72, .04), .44, .38, dict(shape=rip(.5))), ((0, 1.05, .03), .48, .42, dict(shape=rip(1.1))), ((0, 1.30, -.02), .42, .38, dict(shape=rip(1.8))), ((0, 1.50, -.08), .26, .25)], 'bark', n=13, bone='Hips')
    s.blob((0, 1.52, -.20), (.34, .32, .30), 'bark', n=10, k=6, bone='Head', shape=lambda p: p * (1 + .08 * math.sin(p[0] * 21 + p[1] * 14)))
    for x in (-1, 1):
        s.blob((x * .135, 1.57, -.44), (.080, .065, .05), 'dark', n=8, k=3, rot=(0, 0, x * 16), bone='Head'); s.blob((x * .135, 1.565, -.475), (.034, .030, .02), 'eye', n=6, k=3, bone='Head')
        s.tube([(x * .02, 1.61, -.48), (x * .14, 1.68, -.48), (x * .27, 1.70, -.38)], [.03, .055, .02], 'hide', n=5, bone='Head')
        s.tube(bend([(x * .14, 1.78, -.18), (x * .34, 2.05, -.12), (x * .26, 2.32, .0), (x * .44, 2.50, .04)], 5), [.075, .065, .052, .038, .022, .002], 'briar', n=5, bone='Head')
        s.spike((x * .32, 2.08, -.10), (x * .58, 2.16, -.18), .038, 'briar', n=5, bone='Head')
    s.spike((0, 1.50, -.46), (0, 1.40, -.68), .062, 'hide', n=6, curl=(0, .03, 0), bone='Head')
    s.slab([(-.17, .04), (-.10, .0), (-.04, .035), (.03, .0), (.10, .035), (.17, .04), (.11, -.075), (-.02, -.05), (-.12, -.08)], .05, 'dark', c=(0, 1.345, -.45), bone='Head')
    for i in range(6):             # a beard of thorny vines
        x = -.18 + .072 * i
        P = bend([(x, 1.30, -.40), (x * 1.3, 1.08, -.50), (x * 1.1, .86, -.50), (x * 1.5, .66 + .05 * (i % 2), -.44)], 4)
        s.tube(P, [.034, .032, .026, .018, .002], 'briar', n=4, bone='Head')
        for p in P[1:4]:
            s.spike(p, p + [.05 * (-1) ** i, .02, -.06], .013, 'thorn', n=3, steps=1, bone='Head')
    for c, r in (((.30, 1.42, .16), .28), ((-.32, 1.40, .14), .27), ((0, 1.62, .22), .32), ((.16, 1.86, .08), .20), ((-.18, 1.84, .10), .20)):
        s.blob(c, r, 'leafm', n=8, k=5, bone='Head' if c[1] > 1.6 else 'Hips', shape=lambda p: p * (1 + .12 * math.sin(p[0] * 30) * math.cos(p[2] * 27)))
    for side, x in SIDES:
        b, l = 'Arm' + side, 'Leg' + side
        P = bend([(x * .36, 1.26, .0), (x * .66, 1.10, -.04), (x * .80, .78, -.12), (x * .84, .52, -.26)], 6)
        s.tube(P, [.135, .125, .11, .10, .095, .09, .08], 'bark', n=7, bone=b)
        s.tube([p + vec(math.sin(i * 1.7) * .11, 0, math.cos(i * 1.7) * .11) for i, p in enumerate(bend(P, 12))], .028, 'briar', n=4, bone=b)
        for i in range(1, 6):
            s.spike(P[i] + [x * .08, .02, 0], P[i] + [x * .22, .08, -.02], .030, 'thorn', n=4, steps=1, bone=b)
        for k in range(4):
            a = -.6 + .4 * k
            s.spike(P[-1], P[-1] + vec(a * .18, -.30 + .04 * abs(k - 1.5), -.10), .038, 'briar', n=5, curl=(a * .06, 0, -.03), bone=b)
        s.tube([(x * .20, .55, .02), (x * .32, .30, -.02), (x * .34, .08, -.06)], [.20, .16, .15], 'bark', n=8, bone=l)
        for k in range(4):
            a = math.radians(-70 + 46 * k)
            s.tube([(x * .34, .09, -.06), (x * .34 + math.sin(a) * .22, .05, -.06 - math.cos(a) * .22), (x * .34 + math.sin(a) * .40, .012, -.06 - math.cos(a) * .40)], [.085, .052, .004], 'bark', n=5, bone=l)
    for p in ((.30, 1.10, -.36), (-.36, .92, -.32), (.10, 2.02, -.02)):
        for i in range(6):
            with s.at(p, euler(-60, 0, 0) @ euler(0, i * 60, 0) @ euler(48, 0, 0)):
                s.slab([(-.03, 0), (.03, 0), (.06, .08), (0, .13), (-.06, .08)], .012, 'rose', bulge=.012, bone='Hips' if p[1] < 1.5 else 'Head')
    return s


TABLE = {4: rat, 8: newt, 13: crab, 19: boar, 31: coyote, 33: scorpion, 60: lambda n, s: rat(n, s, True), 69: lambda n, s: newt(n, s, True), 72: gator, 78: crawler,
         3: marsh_sprite, 5: wisp, 10: moth, 44: stormhawk, 46: hail_devil, 74: lambda n, s: wisp(n, s, True), 9: sprout, 11: briarwick}
