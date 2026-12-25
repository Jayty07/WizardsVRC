"""What quests are about (family Quest): every object a quest step points at, named by its key in the world's data. Up to three parts each, all in one frame, front to +z, standing on y 0:
    Quest/<Key>        what's there until it's been dealt with (picked up, opened, thrown: the game hides it then, if there's a Used part or it's a thing you take)
    Quest/<Key>Base    what stays there whatever happens
    Quest/<Key>Used    what's there afterwards
WizardsVRCSceneBuilder.Zones.cs (BuildPoints) puts them together. Metres, y up. Slot Glow: whatever shines in it."""
import math

import numpy as np

from props import REGISTRY
from props_town import quad
from psxkit.paint import C
from psxkit.sculpt import bend, lerp, vec

F = 'Quest'
TAU = math.tau


def thing(*parts, res=48):
    def reg(fn):
        for p in parts:
            REGISTRY.setdefault(F, []).append((fn.__name__ + p, (lambda s, p=p: (mats(s), fn(s, p))), res, dict(ground=None)))
        return fn
    return reg


def mats(s):
    [s.paint(n, k, C(*c)) for n, k, c in (('wood', 'wood', (.46, .31, .20)), ('plank', 'wood', (.60, .45, .30)), ('dark', 'wood', (.28, .19, .15)), ('iron', 'metal', (.26, .26, .32)), ('steel', 'metal', (.58, .60, .66)), ('brass', 'metal', (.88, .66, .30)), ('gold', 'metal', (1, .80, .34)), ('cu', 'metal', (.78, .45, .30)), ('silver', 'metal', (.80, .82, .88)), ('lead', 'metal', (.42, .43, .48)), ('rust', 'metal', (.56, .32, .22)), ('verd', 'metal', (.30, .56, .50)))]
    s.paint('stone', 'stone', C(.56, .52, .56), crack=3); s.paint('pale', 'stone', C(.80, .76, .68), crack=3); s.paint('red rock', 'stone', C(.66, .38, .26), crack=3); s.paint('slag', 'stone', C(.27, .23, .26), crack=4); s.paint('dirt', 'plain', C(.42, .30, .22), brush=.6)
    [s.paint(n, 'cloth', C(*c), folds=f) for n, c, f in (('sack', (.72, .60, .42), 2), ('red', (.70, .14, .14), 1), ('blue', (.20, .32, .58), 1), ('green', (.24, .46, .30), 1), ('plum', (.40, .20, .48), 1), ('cream', (.88, .82, .68), 1), ('hide', (.48, .32, .22), 1), ('grey', (.46, .46, .54), 1), ('fur', (.62, .60, .66), 0), ('tar', (.24, .28, .26), 3))]
    [s.paint(n, 'plain', C(*c), brush=.3) for n, c in (('page', (.93, .89, .76)), ('ink', (.12, .10, .15)), ('void', (.05, .04, .07)), ('leaf', (.30, .52, .26)), ('fish', (.52, .66, .74)), ('orange', (.94, .52, .16)), ('scrip', (.52, .72, .50)), ('wax', (.72, .12, .12)), ('white', (.94, .94, .96)))]; s.paint('glow', 'glow', C(1, 1, 1), slot='Glow', cool=C(.80, .72, .58))


# ------------------------------------------------------------------ bits they share
def ring(q, y, n=9, x=0., z=0., a0=0.): return [(x + q * math.cos(TAU * k / n + a0), y, z + q * math.sin(TAU * k / n + a0)) for k in range(n)]


def turned(s, prof, m, x=0., z=0., n=9, **k): s.rings([ring(q, y, n, x, z) for q, y in prof], m, **{**dict(crease=32), **k})


def flat(s, P, y, m):
    """A flat shape lying down, a finger thick, facing up: its outline as (x, z)."""
    s.rings([[(x, yy, z) for x, z in P] for yy in (y - .012, y)], m, cap0=False, crease=20)


def face(s, P, z, m):
    """A flat shape facing +z: its outline as (x, y)."""
    n = len(P); a = sum(P[k][0] * P[(k + 1) % n][1] - P[(k + 1) % n][0] * P[k][1] for k in range(n)); f = tuple(range(n)); s.mesh(np.array([(x, y, z) for x, y in P]), [f if a > 0 else f[::-1]], m, orient=False)


def rock(s, c, r, m='stone', seed=0, n=8, h=1.0):
    g = np.random.default_rng(seed); s.rings([[(c[0] + r * q * g.uniform(.82, 1.14) * math.cos(TAU * k / n), c[1] + r * h * y * g.uniform(.94, 1.06), c[2] + r * q * g.uniform(.82, 1.14) * math.sin(TAU * k / n)) for k in range(n)] for q, y in ((.92, 0), (1.05, .30), (.88, .72), (.42, .98))], m, crease=18)


def crate(s, w=1.0, h=.8, d=.8, m='plank', lid=True, trim='wood', at=(0, 0, 0), a=0, inside='void', full=.55):
    with s.at(at, (0, a, 0)):
        t = .05; [s.box((0, h / 2, q * (d / 2 - t / 2)), (w, h, t), m) for q in (-1, 1)]; [s.box((q * (w / 2 - t / 2), h / 2, 0), (t, h, d - 2 * t), m) for q in (-1, 1)]; [s.box((q * (w / 2 - .02), h / 2, e * (d / 2 - .02)), (.10, h + .03, .10), trim) for q in (-1, 1) for e in (-1, 1)]; [s.box((0, y, q * (d / 2 + .012)), (w - .1, .08, .03), trim) for y in (h * .18, h * .82) for q in (-1, 1)]
        if lid:
            s.box((0, h + .03, 0), (w + .08, .07, d + .08), m); [s.box((q * w * .3, h + .08, 0), (.09, .04, d + .04), trim) for q in (-1, 1)]
        else:
            flat(s, [(-w / 2 + t, -d / 2 + t), (w / 2 - t, -d / 2 + t), (w / 2 - t, d / 2 - t), (-w / 2 + t, d / 2 - t)], h * full, inside)


def lidoff(s, w, d, m='plank', trim='wood', at=(0, 0, 0), rot=(0, 0, 0)):
    with s.at(at, rot):
        s.box((0, 0, 0), (w, .07, d), m); [s.box((q * w * .3, .05, 0), (.09, .04, d - .04), trim) for q in (-1, 1)]


def chest(s, open_=False, m='wood', trim='iron', w=1.2, h=.55, d=.75):
    s.box((0, h / 2 + .04, 0), (w, h, d), m, taper=(1.05, 1.05)); [s.box((x, h / 2 + .04, 0), (.12, h + .05, d + .07), trim, taper=(1.05, 1.05)) for x in (-w * .42, 0, w * .42)]; s.box((0, h * .16, 0), (w + .06, .10, d + .06), trim); A = np.linspace(0, math.pi, 7)
    with s.at((0, h + .06, -d * .53), (-68 if open_ else 0, 0, 0)):
        P = lambda q: [(d * .53 + q * d * .53 * -math.cos(a), q * d * .40 * math.sin(a)) for a in A]; s.rings([[(x, y, z) for z, y in P(1)] for x in (-w * .53, w * .53)], m, crease=24); [s.rings([[(x + e, y, z) for z, y in P(1.06)] for e in (-.07, .07)], trim, crease=24) for x in (-w * .42, 0, w * .42)]
        open_ and s.mesh(np.array([(-w * .50, -.005, .04), (w * .50, -.005, .04), (w * .50, -.005, d), (-w * .50, -.005, d)]), [(0, 1, 2, 3)], 'void', orient=False)
        s.box((0, .0, d * 1.09), (.20, .24, .05), 'brass'); s.box((0, -.02, d * 1.09 + .03), (.05, .09, .02), 'void')


def barrel(s, x=0., z=0., r=.42, h=1.05, lid=True, m='wood', hoop='iron'):
    turned(s, ((r * .82, 0), (r, h * .35), (r, h * .65), (r * .82, h), (r * .76, h), (r * .74, h * .93)), m, x, z, 10, cap1=m if lid else False); [turned(s, ((r * q + .02, y * h), (r * q + .02, y * h + .08)), hoop, x, z, 10, cap0=False, cap1=False) for q, y in ((.93, .14), (.93, .78))]


def wheel(s, c, r, m='red', rot=(0, 0, 0), spokes=5, hub='brass', t=.13):
    with s.at(c, rot):
        s.ringtube((0, 0, 0), r, r * t, m, n=12, k=5); [s.tube([(0, 0, 0), (r * math.cos(a), r * math.sin(a), 0)], r * .09, m, n=4) for a in np.arange(spokes) * TAU / spokes + .3]; s.rings([[(q * r * math.cos(TAU * k / 7), q * r * math.sin(TAU * k / 7), z) for k in range(7)] for q, z in ((.22, -.10), (.22, .06), (.12, .12))], hub, crease=30)


def gear(s, c, R, n=10, d=.14, m='brass', rot=(0, 0, 0), hole=.28):
    O = []
    for k in range(n):
        a = TAU * k / n; w = TAU / n
        O += [(R * .80, a - .30 * w), (R, a - .16 * w), (R, a + .16 * w), (R * .80, a + .30 * w)]
    with s.at(c, rot):
        N = len(O); V = [(q * math.cos(a), q * math.sin(a), z) for z in (-d / 2, d / 2) for q, a in O]; I = [(hole * R * math.cos(a), hole * R * math.sin(a), z) for z in (-d / 2, d / 2) for _, a in O]; f = []
        for k in range(N):
            j = (k + 1) % N; f += [(k, j, N + j, N + k), (N + k, N + j, 3 * N + j, 3 * N + k), (j, k, 2 * N + k, 2 * N + j), (2 * N + j, 2 * N + k, 3 * N + k, 3 * N + j)]
        s.mesh(np.array(V + I), f, m, orient=False, crease=30); [s.rings([[(q * R * math.cos(TAU * k / 12), q * R * math.sin(TAU * k / 12), z) for k in range(12)] for z in (d / 2, d / 2 + .02)], m, cap0=False, cap1=False) for q in (.5,)]


def book(s, c, w=.5, h=.66, t=.13, m='plum', rot=(0, 0, 0), open_=False, glow=False):
    """A book lying down, its head to -z; open: leaves fanned up either side."""
    with s.at(c, rot):
        if not open_:
            s.box((0, t / 2, 0), (w * .94, t * .72, h * .94), 'page'); [s.box((0, y, 0), (w, t * .14, h), m) for y in (t * .07, t * .93)]; s.box((-w * .49, t / 2, 0), (.03, t, h), m); [s.box((a * w * .42, t + .005, b * h * .42), (.09, .02, .09), 'brass') for a in (-1, 1) for b in (-1, 1)]; s.box((w * .5, t / 2, 0), (.03, t * 1.1, .10), 'brass'); s.rings([[(q * .13 * math.cos(a), t + y, q * .13 * math.sin(a)) for a in np.arange(8) * TAU / 8] for q, y in ((1, .0), (.8, .03))], 'glow' if glow else 'brass', cap0=False, crease=30)
        else:
            for q in (-1, 1):
                s.box((q * w * .52, .02, 0), (w * 1.02, .035, h), m); X = np.linspace(0, 1, 5); V = [(q * w * x, .05 + .13 * math.sin(math.pi * min(1, x * 1.15 + .05)) * (1 - .45 * x), z) for x in X for z in (h * .46, -h * .46)]; s.mesh(np.array(V), [(2 * k, 2 * k + 2, 2 * k + 3, 2 * k + 1) if q > 0 else (2 * k + 1, 2 * k + 3, 2 * k + 2, 2 * k) for k in range(4)], 'page', orient=False, crease=60); [s.mesh(np.array([(q * w * a, .05 + .13 * math.sin(math.pi * min(1, a * 1.15 + .05)) * (1 - .45 * a) + .008, z) for a, z in ((.2, zz + .012), (.84, zz + .012), (.84, zz - .012), (.2, zz - .012))]), [(0, 1, 2, 3) if q > 0 else (3, 2, 1, 0)], 'ink', orient=False) for zz in np.linspace(-.34, .34, 5) * h]
            glow and s.blob((w * .5, .24, 0), (.10, .10, .10), 'glow', n=7, k=4)


def lectern(s, h=1.05):
    s.rings([ring(q, y, 8) for q, y in ((.36, 0), (.36, .08), (.14, .20), (.10, .45), (.13, h * .7), (.10, h - .1))], 'wood', crease=30)
    with s.at((0, h, .0), (24, 0, 0)):
        s.box((0, 0, 0), (.98, .06, .72), 'wood'); s.box((0, .05, .36), (.98, .12, .05), 'dark')


def valvepost(s, m='brass', h=1.25):
    turned(s, ((.42, 0), (.42, .10), (.24, .16), (.20, .30), (.20, h * .7), (.27, h * .74), (.27, h * .86), (.18, h * .92)), m, n=10); [s.tube([(q * .1, .42, 0), (q * .62, .42, 0), (q * .74, .30, 0), (q * .74, -.02, 0)], .15, m, n=7) for q in (-1, 1)]; [s.rings([[(q * .42 + e, .42 + .21 * math.cos(a), .21 * math.sin(a)) for a in np.arange(8) * TAU / 8] for e in (-.04, .04)], 'iron', crease=30) for q in (-1, 1)]; s.tube([(0, h * .82, .1), (0, h * .82, .42)], .07, 'steel', n=6)


def gauge(s, c, r, a, m='brass'):
    x, y, z = c; s.rings([[(x + q * r * math.cos(TAU * k / 10), y + q * r * math.sin(TAU * k / 10), zz) for k in range(10)] for q, zz in ((1, z), (1, z + .07), (.86, z + .09))], m, cap0=False, cap1='page', crease=30); s.box((x + r * .3 * math.sin(math.radians(a)), y + r * .3 * math.cos(math.radians(a)), z + .10), (.025, r * .8, .02), 'red', rot=(0, 0, -a))


def chain(s, P, r=.055, m='iron'):
    P = [np.array(p, float) for p in P]; L = [np.linalg.norm(b - a) for a, b in zip(P[:-1], P[1:])]; n = max(2, int(sum(L) / (r * 3.1))); T = np.linspace(0, sum(L), n)
    for j, t in enumerate(T):
        k = 0
        while k < len(L) - 1 and t > L[k]: t -= L[k]; k += 1
        d = (P[k + 1] - P[k]) / L[k]; p = P[k] + d * t; yaw = math.degrees(math.atan2(d[0], d[2])); pit = -math.degrees(math.asin(np.clip(d[1], -1, 1)))
        with s.at(tuple(p), (pit, yaw, 0)):
            with s.at((0, 0, 0), (90, 0, 0)):
                s.ringtube((0, 0, 0), r, r * .30, m, n=6, k=3, rot=(0, 90 * (j % 2), 0), sy=1.5)


# ================================================================== Starfall Isle
@thing('')
def Whiskers(s, p):
    """The cat: a grey tabby sat on a step with its tail round its feet, looking put upon."""
    s.box((0, .10, -.02), (.95, .20, .72), 'stone', bevel=.03); y = .20; s.rings([s.ring((0, y + h, z), rx, rz, 9) for h, rx, rz, z in ((.0, .23, .27, -.04), (.12, .25, .28, -.05), (.30, .20, .21, -.01), (.46, .14, .14, .05))], 'fur', cap1=False, crease=50); s.blob((0, y + .60, .10), (.17, .15, .15), 'fur', n=9, k=6); s.blob((0, y + .55, .22), (.075, .055, .06), 'white', n=6, k=4); s.blob((0, y + .575, .27), (.025, .018, .018), 'wax', n=5, k=3)
    for q in (-1, 1):
        s.rings([[(q * (.09 + a * .055), y + .70, .07 + b * .03) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))][::q], [(q * (.115 + a * .004), y + .86, .06 + b * .004) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))][::q]], 'fur', crease=20); s.blob((q * .075, y + .625, .225), (.032, .040, .02), 'glow', n=6, k=4); s.blob((q * .075, y + .625, .243), (.010, .030, .01), 'ink', n=5, k=3); s.blob((q * .10, y + .05, .20), (.06, .05, .09), 'white', n=6, k=4); s.tube([(q * .09, y + .30, .12), (q * .10, y + .08, .19)], [.075, .055], 'fur', n=6); [s.tube([(q * .06, y + .555, .25), (q * .26, y + .55 + .03 * e, .22)], .004, 'white', n=3) for e in (-1, 1)]
    s.tube(bend([(-.10, y + .06, -.28), (-.36, y + .06, -.16), (-.38, y + .06, .14), (-.10, y + .06, .32)], 6), [.055, .055, .05, .05, .045, .04, .02], 'fur', n=6); [s.tube([(-.20 + .02 * k, y + .14 + .10 * k, -.17 + .05 * k), (0, y + .20 + .11 * k, -.27 + .06 * k), (.20 - .02 * k, y + .14 + .10 * k, -.17 + .05 * k)], .018, 'grey', n=3) for k in range(3)]; s.belt((0, y + .47, .06), .14, .13, .05, .02, 'blue', n=8); s.blob((0, y + .43, .20), .035, 'gold', n=6, k=4)


@thing('', 'Base')
def Cog(s, p):
    """One of Pip's cogs, brass and as big as a cartwheel, leant on an oily toolbox."""
    if p:
        s.box((.05, .20, -.22), (1.0, .40, .46), 'verd', bevel=.03); s.box((.05, .43, -.22), (1.04, .08, .50), 'iron'); s.tube([(-.25, .46, -.22), (-.25, .60, -.22), (.35, .60, -.22), (.35, .46, -.22)], .03, 'iron', n=5); s.tube([(.62, .03, .25), (.2, .05, .42)], .035, 'steel', n=5); s.ringtube((.68, .04, .22), .07, .025, 'steel', n=6, k=3, rot=(90, 0, 0), arc=280); flat(s, [(-.7, .2), (-.35, .5), (-.55, .62), (-.95, .42)], .01, 'ink')
    else:
        gear(s, (-.02, .56, .10), .56, 11, .13, 'brass', (-16, 0, 6)); s.blob((-.02, .56, .10), .03, 'glow', n=5, k=3)


@thing('', 'Base', 'Used')
def SpellTome(s, p):
    """A tome chained to a lectern in the library court: shut, with a jewel in its cover; and open, a light standing over the page."""
    if p == 'Base':
        lectern(s); [book(s, (-.55 + .03 * k, .13 * k, .30), .46, .60, .12, ('blue', 'red', 'green')[k], (0, 12 + 14 * k, 0)) for k in range(3)]; turned(s, ((.10, 0), (.12, .02), (.05, .07), (.05, .30)), 'cream', .55, .30, 7); s.blob((.55, .36, .30), (.03, .07, .03), 'glow', n=5, k=4); chain(s, [(.40, 1.05, .10), (.46, .70, .16), (.30, .45, .10)], .035)
    else:
        with s.at((0, 1.09, .0), (24, 0, 0)):
            book(s, (0, 0, 0), .62 if not p else .50, .60, .16, 'plum', (0, 0, 0), bool(p), True)


@thing('', 'Base', 'Used')
def CipherWheel(s, p):
    """The Observatory's cipher wheel: a brass dial of signs on a tripod, a second dial to turn inside it. Used, it stands lined up and lit."""
    if p == 'Base':
        [s.tube([(0, 1.0, 0), (.55 * math.sin(a), 0, .55 * math.cos(a))], [.05, .035], 'wood', n=5) for a in np.arange(3) * TAU / 3 + .5]; turned(s, ((.14, .92), (.14, 1.05), (.07, 1.12)), 'brass'); s.ringtube((0, .40, 0), .30, .02, 'brass', n=9, k=3, rot=(90, 0, 0)); s.tube([(0, 1.08, 0), (0, 1.40, -.06)], .05, 'brass', n=6)
    else:
        with s.at((0, 1.42, .02), (-14, 0, 0)):
            d = lambda r0, r1, z, m, n=16: s.rings([[(q * math.cos(TAU * k / n), q * math.sin(TAU * k / n), zz) for k in range(n)] for q, zz in ((r1, z), (r1, z + .06), (r0, z + .06), (r0, z))], m, cap0=False, cap1=False, crease=30); d(.40, .62, 0, 'brass'); d(.05, .39, .02, 'cu'); face(s, [(.62 * math.cos(a), -.02 + .62 * math.sin(a)) for a in np.arange(16) * TAU / 16], -.0, 'iron'); lit = bool(p)
            for k in range(8):
                a = TAU * k / 8; b = a if lit else a + .32; [s.box((q * math.sin(t), q * math.cos(t), .085), (.03, .10, .02), 'glow' if lit else 'ink', rot=(0, 0, -math.degrees(t) + (45 if k % 3 == 1 else 0))) for q, t in ((.51, a), (.29, b))]; k % 2 and s.blob((.51 * math.sin(a + .39), .51 * math.cos(a + .39), .07), .025, 'iron', n=5, k=3)
            s.box((0, .18, .10), (.05, .36, .03), 'gold', rot=(0, 0, 0 if lit else 24)); s.blob((0, 0, .10), .07, 'glow' if lit else 'gold', n=8, k=4)


@thing('', 'Base', 'Used')
def OldRoster(s, p):
    """An old school desk, its lid up, ink dried in the well; on it a roster in a ribbon, and read: unrolled, a line of names, one of them scratched out."""
    if p == 'Base':
        [s.box((q * .48, .36, .0), (.08, .72, .56), 'dark') for q in (-1, 1)]; s.box((0, .74, .0), (1.10, .06, .70), 'plank', rot=(6, 0, 0)); s.box((0, .60, -.08), (.94, .18, .50), 'wood'); turned(s, ((.06, .78), (.07, .86), (.04, .90)), 'ink', .42, -.22, 7); s.tube([(.42, .88, -.22), (.50, 1.14, -.30)], [.012, .035], 'white', n=4); s.box((0, .42, .78), (.80, .07, .30), 'plank'); [s.box((q * .33, .20, .78), (.07, .40, .24), 'dark') for q in (-1, 1)]; [s.box((-.42 + .02 * k, .82 + .06 * k, -.18), (.26, .055, .34), ('red', 'green')[k], rot=(6, 10 * k, 0)) for k in range(2)]
    elif not p:
        s.rings([[(x, .87 + .075 * math.cos(a), .10 + .075 * math.sin(a)) for a in np.arange(8) * TAU / 8] for x in (-.30, .30)], 'page', crease=40); s.rings([[(x, .87 + .085 * math.cos(a), .10 + .085 * math.sin(a)) for a in np.arange(8) * TAU / 8] for x in (-.04, .04)], 'red', cap0=False, cap1=False, crease=40); s.blob((0, .955, .12), .04, 'wax', n=6, k=3); s.blob((0, 1.06, .1), .045, 'glow', n=6, k=4)
    else:
        with s.at((0, .795, .06), (6, 0, 0)):
            s.box((0, 0, 0), (.62, .012, .50), 'page'); [s.rings([[(x, .03 + .035 * math.cos(a), z + .035 * math.sin(a)) for a in np.arange(6) * TAU / 6] for x in (-.33, .33)], 'page', crease=40) for z in (-.26, .26)]; [s.box((-.02 + .03 * (k % 2), .010, -.17 + .068 * k), (.42 - .06 * (k % 3), .006, .016), 'ink') for k in range(6)]; s.box((0, .014, .034), (.50, .006, .012), 'wax', rot=(0, 6, 0))


@thing('', 'Used')
def BazaarStall(s, p):
    """A stallholder's crate: roped shut with a striped cloth over it; and gone through, the cloth thrown back, melons and pots all over the ground."""
    if not p:
        crate(s, 1.15, .82, .85); s.rings([[(x, y + .03, z) for x, z in ((-.70, -.50), (.70, -.50), (.70, .52), (-.70, .52))] for y in (.88, .90)], 'red', crease=20); [s.mesh(np.array([(-.70 + .2 * k, .91, .52), (-.50 + .2 * k, .91, .52), (-.50 + .2 * k, .66, .54), (-.60 + .2 * k, .58, .55), (-.70 + .2 * k, .66, .54)]), [(4, 3, 2, 1, 0)], ('red', 'cream')[k % 2], orient=False) for k in range(7)]; s.belt((0, .45, 0), .61, .46, .05, .02, 'sack', n=4, power=8)
    else:
        crate(s, 1.15, .82, .85, lid=False, inside='sack', full=.62); g = np.random.default_rng(3); [s.blob((x, .60, z), .16, m, n=8, k=5) for x, z, m in ((-.3, .1, 'orange'), (.05, -.15, 'orange'), (.32, .12, 'leaf'))]; lidoff(s, 1.2, .9, at=(.95, .36, -.1), rot=(0, 0, 64)); [s.blob((x, r, z), r, m, n=8, k=5) for x, z, r, m in ((-.85, .55, .17, 'orange'), (-.55, .85, .15, 'leaf'), (.25, .75, .17, 'orange'))]; turned(s, ((.10, 0), (.17, .12), (.10, .26), (.13, .30)), 'cu', -.95, -.1, 8); s.mesh(np.array([(-.6, .84, .30), (-.1, .90, .45), (-.2, .30, .62), (-.8, .20, .66), (-1.1, .02, .30)]), [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], 'red', orient=False)


@thing('', 'Used')
def SupplyCrate(s, p):
    """The guard's supplies beside Pell's stall: nailed shut with a star on it; and open, full of bread, bandages and bottles."""
    crate(s, 1.2, .85, .85, lid=not p, inside='sack', full=.55); star = lambda c, r, z, m: face(s, [(c[0] + (r if k % 2 == 0 else r * .45) * math.sin(TAU * k / 10), c[1] + (r if k % 2 == 0 else r * .45) * math.cos(TAU * k / 10)) for k in range(10)], z, m); star((0, .43), .24, .445, 'blue')
    if p:
        [s.blob((x, .58, z), (.20, .10, .11), 'plank', n=7, k=4, rot=(0, a, 0)) for x, z, a in ((-.32, .12, 20), (-.22, -.18, -30))]; [turned(s, ((.075, .48), (.075, .78), (.03, .88), (.03, .98)), m, x, z, 7) for x, z, m in ((.18, .15, 'verd'), (.36, .10, 'red'), (.28, -.15, 'verd'))]; [turned(s, ((.09, .50), (.09, .66)), 'white', x, z, 8) for x, z in ((.02, -.22), (.05, .22))]; lidoff(s, 1.28, .93, at=(-.88, .44, 0), rot=(0, 0, -70)); s.tube([(.75, .03, .5), (1.0, .55, .1)], .03, 'iron', n=5)


@thing('', 'Base', 'Used')
def Lens(s, p):
    """One of the Observatory's lenses: a great glass in a brass ring on a fork, a crescent for a foot; askew, and then lined up with the light in it."""
    if p == 'Base':
        turned(s, ((.50, 0), (.50, .10), (.22, .22), (.12, .5), (.16, .9), (.10, 1.05)), 'brass', n=10); s.ringtube((0, 1.75, 0), .72, .055, 'brass', n=14, k=5, rot=(0, 0, 180), arc=180); [s.blob((q * .72, 1.75, 0), .09, 'gold', n=7, k=4) for q in (-1, 1)]; gear(s, (.20, .75, .0), .16, 8, .05, 'cu', (0, 90, 0))
    else:
        with s.at((0, 1.75, 0), (6, 0, 0) if p else (34, 12, 0)):
            s.ringtube((0, 0, 0), .60, .06, 'gold', n=16, k=5); s.rings([[(q * math.cos(TAU * k / 14), q * math.sin(TAU * k / 14), z) for k in range(14)] for q, z in ((.2, -.10), (.58, 0), (.2, .10))], 'glow' if p else 'steel', crease=12); [s.box((.60 * math.cos(a), .60 * math.sin(a), 0), (.10, .10, .16), 'brass', rot=(0, 0, math.degrees(a))) for a in np.arange(4) * TAU / 4 + TAU / 8]


@thing('', 'Used')
def FishBarrel(s, p):
    """A barrel of fish on the quay: full, tails up; and gone through, the lid off and the catch on the stones."""
    def fish(c, k, rot, m='fish'):
        with s.at(c, rot, k):
            s.rings([[(w * math.cos(a), y + .0, w * .45 * math.sin(a)) for a in np.arange(7) * TAU / 7] for y, w in ((-.42, .02), (-.28, .12), (0, .17), (.24, .09), (.34, .04))], m, crease=30); s.mesh(np.array([(-.02, .32, 0), (.02, .32, 0), (.17, .56, 0), (0, .47, 0), (-.17, .56, 0)]), [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], m, orient=False); [s.blob((.0 + .0, -.30, q * .045), .022, 'ink', n=5, k=3) for q in (-1, 1)]
    barrel(s, 0, 0, .50, 1.15, lid=False); flat(s, ring2(.38, 10), 1.0, 'fish')
    if not p:
        [fish((x, 1.10, z), .9, (a, b, c)) for x, z, a, b, c in ((-.15, .05, 10, 20, 8), (.14, .12, -14, 80, -10), (.02, -.17, 16, 140, 12), (.20, -.08, 6, 200, -20))]; s.tube([(-.42, 1.1, .2), (-.1, 1.24, .34), (.36, 1.12, .26)], .025, 'sack', n=4)
    else:
        fish((.10, 1.08, 0), .8, (10, 60, 20)); [fish((x, .08, z), .85, (90, b, 0)) for x, z, b in ((.72, .42, 30), (-.66, .52, -50), (.10, .88, 100))]; s.rings([[(-.85 + .40 * math.cos(a), .20 + .34 * math.sin(a) + e * .3, -.2 + .28 * math.sin(a) * .2 + e) for a in np.arange(10) * TAU / 10] for e in (0, .06)], 'wood', crease=30)


def ring2(q, n): return [(q * math.cos(TAU * k / n), q * math.sin(TAU * k / n)) for k in range(n)]


@thing('', 'Base')
def LostNet(s, p):
    """One of Fenwick's nets, thrown over a bollard, corks and all."""
    if p:
        turned(s, ((.34, 0), (.34, .08), (.24, .14), (.22, .70), (.34, .80), (.34, .96), (.22, 1.04)), 'iron', n=10); s.tube(bend([(.3, .06, .3), (.9, .04, .5), (1.0, .04, 0), (.6, .04, -.3)], 6), .045, 'sack', n=5)
    else:
        n = 10; R = [[((q + .06 * math.sin(k * 2.6 + j)) * math.cos(TAU * k / n), y + .05 * math.sin(k * 1.7 + j * 2), (q + .06 * math.sin(k * 2.6 + j)) * math.sin(TAU * k / n)) for k in range(n)] for j, (q, y) in enumerate(((.10, 1.12), (.42, 1.04), (.50, .72), (.62, .38), (.92, .06)))]
        for j in range(len(R)):
            j and s.tube(R[j] + [R[j][0]], .016, 'plank', n=3)
            if j + 1 < len(R):
                [(s.tube([R[j][k], R[j + 1][(k + 1) % n]], .013, 'plank', n=3), s.tube([R[j][k], R[j + 1][(k - 1) % n]], .013, 'plank', n=3)) for k in range(n)]
        [s.blob(tuple(R[-1][k]), (.09, .06, .09), 'orange', n=6, k=4) for k in range(0, n, 2)]; s.blob((.05, 1.30, .1), .05, 'glow', n=6, k=4)


@thing('', 'Used')
def StrangeFrame(s, p):
    """What the Dominion's been building in Cole's yard: a gibbet of black iron for a lantern to hang in, a lens at its throat, a pipe running down into a jar where the light goes."""
    [s.tube([(q * .62, 0, -.1), (q * .55, 1.3, -.05), (q * .18, 2.05, 0)], .06, 'iron', n=5) for q in (-1, 1)]; s.tube([(0, 0, -.75), (0, 1.9, -.05)], .05, 'iron', n=5); [s.box((0, y, -.05), (w, .07, .07), 'iron') for y, w in ((.40, 1.18), (1.30, 1.12))]; s.ringtube((0, 1.72, .02), .34, .05, 'rust', n=8, k=4); [s.spike((.34 * math.cos(a), 1.72 + .34 * math.sin(a), .02), (.13 * math.cos(a), 1.72 + .13 * math.sin(a), .10), .04, 'iron', n=4) for a in np.arange(6) * TAU / 6]; s.blob((0, 1.72, .04), (.10, .12, .10), 'steel' if p else 'glow', n=7, k=5)
    s.tube(bend([(0, 1.45, .05), (.05, 1.15, .22), (-.05, .9, .20), (0, .72, .15)], 5), .045, 'cu', n=6); turned(s, ((.24, .0), (.26, .06), (.26, .55), (.14, .68), (.14, .76)), 'verd', 0, .15, 9); face(s, [(.19 * math.cos(a), .30 + .16 * math.sin(a)) for a in np.arange(9) * TAU / 9], .415, 'glow'); [s.belt((0, y, .15), .27, .27, .05, .02, 'iron', n=9) for y in (.10, .50)]; gauge(s, (.32, 1.30, 0), .13, 110, 'rust'); s.box((-.36, 1.02, -.02), (.34, .44, .03), 'page', rot=(0, 0, 5)); [s.box((-.36, 1.12 - .09 * k, .0), (.24 - .05 * (k % 2), .025, .02), 'ink', rot=(0, 0, 5)) for k in range(3)]


@thing('', 'Base')
def TamsHammer(s, p):
    """Tam's hammer, sunk head up in a heap of slag."""
    if p:
        rock(s, (0, -.05, 0), .85, 'slag', 4, 10, .62); rock(s, (.75, -.05, .30), .36, 'slag', 5, 7, .8); rock(s, (-.66, -.05, .42), .30, 'slag', 6, 7, .8); [s.blob((x, y, z), .06, 'glow', n=5, k=3) for x, y, z in ((.40, .34, .52), (-.35, .30, .60), (.1, .16, .82))]
    else:
        with s.at((0, .42, .05), (12, 0, 16)):
            s.tube([(0, 0, 0), (0, .95, 0)], .045, 'plank', n=6); s.belt((0, .30, 0), .055, .055, .26, .012, 'hide', n=6); s.box((0, 1.02, 0), (.52, .26, .26), 'steel', bevel=.03); [s.box((q * .30, 1.02, 0), (.10, .30, .30), 'iron', bevel=.02) for q in (-1, 1)]; s.box((0, 1.02, .135), (.16, .12, .02), 'glow')


@thing('', 'Base')
def SurveyStake(s, p):
    """A survey stake with a red rag and a number, in ground that wasn't asked."""
    if p:
        turned(s, ((.42, 0), (.30, .08), (.12, .13), (.09, .06)), 'dirt', n=9); [rock(s, (x, 0, z), .09, 'stone', k, 6, .8) for k, (x, z) in enumerate(((.38, .2), (-.3, .34), (-.42, -.1)))]
    else:
        with s.at((0, 0, 0), (4, 0, -7)):
            s.rings([[(a * w, y, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((.02, .05), (1.45, .06), (1.52, .02))], 'plank', crease=20); s.mesh(np.array([(.05, 1.38, 0), (.62, 1.30, .06), (.44, 1.16, .03), (.64, 1.00, .07), (.05, 1.06, 0)]), [(0, 1, 2, 3, 4), (4, 3, 2, 1, 0)], 'red', orient=False); s.box((0, .80, .075), (.30, .24, .03), 'white'); [s.box((x, .80, .10), (.035, .13, .02), 'ink') for x in (-.07, .0, .07)]; s.tube([(0, .8, .05), (.35, .3, .5)], .008, 'cream', n=3); s.box((0, 1.44, .07), (.05, .05, .02), 'glow')


@thing('', 'Used')
def HollowLantern(s, p):
    """A lantern that drinks light instead of giving it: a black cage on a bent spike, a dark flame with a pale edge; and shattered, its cage burst and the light going home."""
    s.tube(bend([(0, 0, -.1), (.02, .7, -.12), (-.05, 1.3, -.06), (.0, 1.62, .12), (.0, 1.55, .26)], 7), [.07, .06, .055, .05, .045, .04, .035, .03], 'iron', n=6); rock(s, (0, -.06, -.1), .42, 'stone', 7, 8, .55)
    if not p:
        with s.at((0, .80, .28)):
            turned(s, ((.20, 0), (.24, .06), (.20, .10)), 'iron', n=6); [s.tube([(.20 * math.cos(a), .08, .20 * math.sin(a)), (.27 * math.cos(a), .32, .27 * math.sin(a)), (.14 * math.cos(a), .56, .14 * math.sin(a))], .022, 'iron', n=4) for a in np.arange(6) * TAU / 6]; turned(s, ((.22, .54), (.10, .66), (.03, .74)), 'iron', n=6); s.blob((0, .30, 0), (.13, .20, .13), 'glow', n=7, k=5); s.blob((0, .30, .06), (.09, .14, .10), 'void', n=7, k=5); s.blob((0, .30, -.06), (.09, .14, .10), 'void', n=7, k=5)
    else:
        [s.tube([(.0 + .16 * math.cos(a), 1.0, .28 + .16 * math.sin(a)), (.36 * math.cos(a), 1.12 + .1 * math.sin(3 * a), .28 + .36 * math.sin(a))], .022, 'iron', n=4) for a in np.arange(5) * TAU / 5]; turned(s, ((.22, 1.34), (.10, 1.46), (.03, 1.54)), 'iron', 0, .28, 6); g = np.random.default_rng(5); [s.mesh(np.array([(x, .015, z), (x + .14, .015, z + .05), (x + .04, .05, z + .13)]), [(0, 2, 1)], 'steel', orient=False) for x, z in g.uniform(-.55, .55, (7, 2)) + np.array([0, .45])]; s.rings([[(.24 * math.cos(a) + .3, .10 + .20 * abs(math.cos(a * .5)), .75 + .2 * math.sin(a)) for a in np.arange(6) * TAU / 6], [(.20 * math.cos(a) + .3, .02, .75 + .2 * math.sin(a)) for a in np.arange(6) * TAU / 6]], 'iron', cap0=False, crease=20); s.blob((0, 1.75, .28), .07, 'glow', n=7, k=5)


# ================================================================== Dustwind
@thing('', 'Base')
def MailSack(s, p):
    """A mail sack fallen off the stage, burst at the neck; the letters that blew out of it."""
    if p:
        g = np.random.default_rng(6); [s.box((x, .015 + .01 * k, z), (.30, .012, .20), ('page', 'cream')[k % 2], rot=(0, a, 0)) for k, (x, z, a) in enumerate(((.75, .35, 20), (.95, -.05, 70), (.55, .75, -30), (-.75, .55, 40), (1.15, .45, 10)))]; [s.blob((x, .035 + .01 * k, z), (.03, .012, .03), 'wax', n=6, k=3) for k, (x, z) in enumerate(((.75, .35), (.95, -.05), (.55, .75)))]
    else:
        with s.at((-.1, .34, 0), (0, 12, -72)):
            s.rings([[(w * (1 + .07 * math.sin(3 * a + y * 5)) * math.cos(a), y, w * (1 + .07 * math.sin(3 * a + y * 5)) * math.sin(a)) for a in np.arange(9) * TAU / 9] for y, w in ((-.62, .22), (-.5, .36), (-.1, .42), (.3, .33), (.48, .16), (.60, .20))], 'sack', cap1='void', crease=40); s.ringtube((0, .47, 0), .17, .03, 'hide', n=9, k=4, rot=(90, 0, 0))
        [s.box((.62 + .10 * k, .36 - .06 * k, .06 * k), (.26, .02, .18), 'page', rot=(0, 20 * k, -34 - 10 * k)) for k in range(3)]; face(s, [(-.18 + .17 * math.cos(a), .36 + .14 * math.sin(a)) for a in np.arange(10) * TAU / 10], .43, 'blue'); s.tube([(-.28, .36, .44), (-.18, .42, .445), (-.08, .36, .44)], .016, 'page', n=3); s.blob((.72, .60, .08), .045, 'glow', n=6, k=4)


@thing('', 'Used')
def WagonTracks(s, p):
    """Ruts as deep as a hand where something heavy went by, hoof prints between them, and a spoke it lost."""
    for x in (-.72, .72):
        P = [(x + .05 * math.sin(z * 2.1 + x), z) for z in np.linspace(-1.9, 1.9, 9)]; [flat(s, [(a[0] - .15, a[1]), (a[0] + .15, a[1]), (b[0] + .15, b[1]), (b[0] - .15, b[1])], .012, 'dirt') for a, b in zip(P[:-1], P[1:])]; [flat(s, [(a[0] - .08, a[1]), (a[0] + .08, a[1]), (b[0] + .08, b[1]), (b[0] - .08, b[1])], .017, 'ink') for a, b in zip(P[:-1], P[1:])]; [s.box((x + .19 * q, .02, z), (.07, .05, .34), 'dirt', rot=(0, 6 * q, 14 * q)) for q in (-1, 1) for z in np.linspace(-1.6, 1.6, 5)]
    for k, z in enumerate(np.linspace(-1.5, 1.5, 5)):
        x = .16 * (1 if k % 2 else -1); s.tube([(x + .09 * math.cos(a), .012, z + .10 * math.sin(a)) for a in np.linspace(-.7, math.pi + .7, 7)], .022, 'ink', n=3)
    with s.at((.15, .06, .25), (0, 38, 0)):
        s.tube([(-.42, 0, 0), (.1, .03, 0), (.44, .10, 0)], [.045, .055, .035], 'wood', n=5); s.box((-.46, .02, 0), (.14, .10, .34), 'rust', rot=(0, 0, 8))
    p or s.blob((.12, .30, .22), .05, 'glow', n=6, k=4)


@thing('', 'Used')
def SilverChest(s, p):
    """Bad Penny's strongbox: iron-bound, a skull for a lock; and open, silver to the brim."""
    s.box((0, .04, 0), (1.5, .08, 1.0), 'dark'); chest(s, bool(p), 'hide', 'iron', 1.3, .60, .80)
    if not p:
        s.blob((0, .64, .47), (.12, .13, .07), 'page', n=8, k=5); [s.blob((q * .045, .66, .53), .028, 'void', n=5, k=3) for q in (-1, 1)]; s.box((0, .56, .52), (.09, .05, .03), 'page'); chain(s, [(-.70, .55, .2), (-.25, .42, .46), (.25, .42, .46), (.70, .55, .2)], .045)
    else:
        s.rings([[(q * .56 * math.cos(a), y, .02 + q * .32 * math.sin(a)) for a in np.arange(10) * TAU / 10] for q, y in ((1, .60), (.7, .74), (.3, .84))], 'silver', cap0=False, crease=14); [s.box((x, y, z), (.30, .09, .13), 'silver', rot=(0, a, 0)) for x, y, z, a in ((-.25, .78, .1, 15), (.15, .82, -.02, -30), (.30, .74, .18, 40))]; [turned(s, ((.08, 0), (.08, .025)), 'silver', x, z, 7) for x, z in ((.5, .72), (-.3, .8), (.1, .95))]; s.blob((0, 1.0, .05), .06, 'glow', n=7, k=4)


@thing('', 'Used')
def CreekStone(s, p):
    """A boulder in the dry creek, split from top to bottom, and something shining far down in the split; looked at, it goes out."""
    m = 'gold' if p else 'glow'
    for q in (-1, 1):
        with s.at((q * .36, 0, 0), (0, 0, q * -9)):
            rock(s, (0, -.05, 0), .56, 'red rock', 11 + q, 8, 1.35)
    s.box((0, .36, .02), (.20, .72, .62), m, taper=(1.6, 1.0)); [rock(s, (x, -.02, z), r, 'pale', k, 6, .7) for k, (x, z, r) in enumerate(((.75, .55, .16), (-.7, .6, .13), (.2, .82, .11), (-.95, -.1, .15)))]; s.tube([(.40, .60, .52), (.52, .36, .62), (.46, .12, .64)], .025, m, n=4); s.tube([(-.42, .74, .48), (-.36, .50, .60), (-.52, .28, .62)], .022, m, n=4)


@thing('', 'Base', 'Used')
def SluiceGate(s, p):
    """One of the dam's sluices: two posts, a beam, a screw with a wheel on it, a gate of planks down in its slot; and up, water coming under."""
    if p == 'Base':
        [s.box((q * .95, 1.05, 0), (.26, 2.1, .34), 'wood') for q in (-1, 1)]; s.box((0, 2.14, 0), (2.4, .24, .40), 'wood'); s.box((0, .06, 0), (2.2, .16, .60), 'stone'); [s.box((q * .80, 1.05, 0), (.08, 2.0, .14), 'iron') for q in (-1, 1)]; turned(s, ((.16, 2.24), (.16, 2.40), (.08, 2.46)), 'iron'); [s.box((q * .95, .5, .20), (.34, .14, .06), 'iron') for q in (-1, 1)]; [rock(s, (q * 1.25, -.05, .25), .36, 'red rock', 20 + q, 7, .8) for q in (-1, 1)]
    else:
        y = .86 if p else 0; [s.box((0, .28 + .30 * k + y, 0), (1.5, .27, .10), 'plank') for k in range(4)]; [s.box((q * .5, .72 + y, .07), (.10, 1.16, .05), 'iron') for q in (-1, 1)]; s.tube([(0, 1.25 + y, 0), (0, 2.75 + y * .45, 0)], .05, 'steel', n=6); wheel(s, (0, 2.55, 0), .40, 'verd', (90, 0, 30 if p else 0), 4)
        if p:
            s.rings([[(q * w, y, z) for q, y, z in ((-1, h, d), (1, h, d), (1, h - .04, d), (-1, h - .04, d))] for w, h, d in ((.74, .72, .0), (.76, .52, .35), (.80, .16, .70), (.95, .05, 1.2))], 'fish', cap0=False, crease=30); [s.blob((x, .10, z), (r, r * .5, r), 'white', n=7, k=3) for x, z, r in ((-.5, .95, .22), (.1, 1.05, .26), (.6, .9, .2))]


@thing('', 'Base', 'Used', res=64)
def TrappedMiner(s, p):
    """A mole of a miner under a roof fall: hard hat, lamp and paws are all there is of him to see; helped out, only his hat's left on the timbers."""
    if p == 'Base':
        [rock(s, (x, -.05, z), r, 'slag', k, 8, .85) for k, (x, z, r) in enumerate(((-.75, -.35, .55), (.75, -.30, .60), (0, -.62, .66), (-1.0, .30, .30), (1.05, .35, .32)))]; s.tube([(-1.25, .35, .10), (1.15, .85, -.10)], .13, 'wood', n=6); s.tube([(1.20, .30, .28), (-.95, 1.05, -.40)], .12, 'dark', n=6); s.box((.2, .62, -.05), (1.3, .10, .30), 'plank', rot=(0, 14, -10))
    elif not p:
        s.rings([s.ring((0, y, z), rx, rz, 9) for y, rx, rz, z in ((0, .34, .28, .30), (.22, .32, .27, .32), (.40, .20, .18, .36))], 'blue', crease=40); s.blob((0, .56, .46), (.20, .19, .20), 'hide', n=9, k=6); s.rings([[(w * math.cos(a), .50 + .7 * w * math.sin(a), z) for a in np.arange(7) * TAU / 7] for z, w in ((.60, .11), (.74, .06), (.80, .035))], 'hide', crease=40); s.blob((0, .505, .82), .045, 'wax', n=6, k=4); [s.blob((q * .085, .58, .63), .022, 'ink', n=5, k=3) for q in (-1, 1)]; [s.tube([(q * .035, .455, .72), (q * .22, .45, .68)], .005, 'ink', n=3) for q in (-1, 1)]
        for q in (-1, 1):
            s.tube(bend([(q * .28, .34, .34), (q * .46, .46, .52), (q * .40, .66, .66)], 3), [.09, .08, .07, .06], 'blue', n=6); s.blob((q * .40, .72, .68), (.10, .09, .05), 'cream', n=7, k=4); [s.spike((q * .40 + a * .06, .78, .69), (q * .40 + a * .09, .90, .71), .022, 'white', n=4) for a in (-1, 0, 1)]
        turned(s, ((.27, .66), (.26, .69), (.20, .72), (.18, .82), (.06, .87)), 'orange', 0, .44, 9); s.blob((0, .78, .64), (.06, .06, .05), 'glow', n=7, k=4)
    else:
        turned(s, ((.27, .0), (.26, .03), (.20, .06), (.18, .16), (.06, .21)), 'orange', .25, .85, 9); s.blob((.25, .12, 1.04), (.05, .05, .04), 'glow', n=7, k=4)


@thing('', 'Used', res=64)
def ArmorRack(s, p):
    """The Dominion's empty armour, two suits on a rack, a light where the eyes would be; and smashed, a heap of plate that isn't looking at anybody."""
    def suit(c, rot, eyes=True):
        with s.at(c, rot):
            s.rings([s.ring((0, y, 0), rx, rz, 9) for y, rx, rz in ((0, .22, .15), (.20, .26, .18), (.46, .34, .22), (.60, .20, .14))], 'steel', cap0='void', cap1=False, crease=30); s.box((0, .34, .20), (.10, .34, .06), 'red'); [s.blob((q * .38, .52, 0), (.17, .13, .17), 'iron', n=8, k=4) for q in (-1, 1)]; s.rings([s.ring((0, y, .01), rx, rz, 8) for y, rx, rz in ((.62, .15, .16), (.78, .17, .18), (.94, .13, .14), (1.0, .04, .04))], 'steel', crease=30); s.box((0, .80, .18), (.24, .05, .04), 'void'); eyes and s.box((0, .80, .195), (.17, .022, .03), 'glow'); s.rings([[(x, y, z) for y, z in ((.98, -.12), (1.16, -.10), (1.14, .06), (1.0, .10))] for x in (-.02, .02)], 'red', crease=20)
    if not p:
        s.box((0, .06, 0), (2.0, .12, .60), 'dark'); [s.tube([(q * .85, .1, -.1), (q * .85, 1.85, -.1)], .055, 'wood', n=6) for q in (-1, 1)]; s.box((0, 1.80, -.1), (1.95, .12, .14), 'wood'); s.box((0, .85, -.1), (1.8, .08, .10), 'wood'); [suit((q * .45, .82, .02), (0, -8 * q, 0)) for q in (-1, 1)]; [s.tube([(x, .12, .22), (x + .05, 1.75, -.02)], .025, 'plank', n=5) for x in (-.05, .05)]; [s.spike((x + .05, 1.74, -.02), (x + .06, 2.02, -.04), .05, 'steel', n=4) for x in (-.05, .05)]; [s.rings([[(q * .92 + e, .62 + .32 * math.sin(a), .10 + .22 * math.cos(a)) for a in np.arange(8) * TAU / 8][::int(q)] for e in (0, .05 * q)], 'red', crease=24) for q in (-1., 1.)]
    else:
        s.box((0, .05, 0), (2.0, .10, .60), 'dark', rot=(0, 8, 0)); s.tube([(-.95, .10, .3), (.7, .32, -.2)], .055, 'wood', n=6); s.tube([(.9, .06, .5), (.1, .5, -.1)], .055, 'wood', n=6); suit((-.45, .22, .10), (78, 40, 0), False); suit((.42, .20, .25), (-80, -30, 30), False); s.rings([[(.95 + .30 * math.cos(a), .04 + e, .70 + .26 * math.sin(a)) for a in np.arange(8) * TAU / 8] for e in (0, .05)], 'red', crease=24); [s.box((x, .06, z), (.2, .08, .14), 'steel', rot=(10, a, 14)) for x, z, a in ((-.9, .75, 30), (.1, .85, 70), (-.1, -.45, 10))]


@thing('', 'Base', 'Used')
def SignalLever(s, p):
    """A signal lever in its frame by the track, a quadrant of brass, a lamp on a post beside it; up, and thrown."""
    if p == 'Base':
        s.box((0, .12, 0), (.95, .24, .80), 'iron'); s.rings([[(x, .22 + .52 * math.sin(a), .52 * math.cos(a)) for a in np.linspace(0, math.pi, 9)] + [(x, .22 + .40 * math.sin(a), .40 * math.cos(a)) for a in np.linspace(math.pi, 0, 9)] for x in (-.12, -.06)], 'brass', crease=30); s.tube([(.62, 0, -.2), (.62, 2.0, -.2)], .05, 'iron', n=6); turned(s, ((.14, 2.0), (.16, 2.05), (.16, 2.38), (.10, 2.46), (.03, 2.58)), 'iron', .62, -.2, 8); [s.box((q * .75, .06, 0), (.26, .12, 1.3), 'wood') for q in (-1, 1)]; s.tube([(0, .16, -.4), (0, .10, -1.1)], .03, 'steel', n=5)
    else:
        a = 36 if p else -30
        with s.at((.02, .22, 0), (a, 0, 0)):
            s.box((0, .55, 0), (.08, 1.1, .11), 'steel'); s.tube([(0, 1.05, 0), (0, 1.50, 0)], .045, 'red', n=6); s.blob((0, 1.54, 0), .07, 'brass', n=7, k=4); s.tube([(0, 1.42, .07), (0, 1.05, .14), (0, .60, .10)], .018, 'steel', n=4)
        s.blob((.62, 2.22, -.03), (.10, .12, .06), 'glow' if p else 'wax', n=8, k=5); s.rings([[(.62 + q * (.12 + .7 * u), 2.75 + w * (.12 - .02 * u) + (.0 if p else -.35 * u), -.2 + e) for u, w in ((0, -1), (1, -1), (1, 1), (0, 1))] for q in (1,) for e in (-.02, .02)], 'red', crease=20); s.tube([(.62, 2.5, -.2), (.62, 2.9, -.2)], .035, 'iron', n=5)


@thing('', 'Used')
def DominionOrders(s, p):
    """Orders nailed up on a post with a dagger, seal and ribbon and all; older ones under them, somebody's face on one."""
    [s.tube([(q * .62, 0, 0), (q * .60, 2.0, 0)], .06, 'wood', n=6) for q in (-1, 1)]; [s.box((0, .85 + .27 * k, .05), (1.45, .25, .05), 'plank', rot=(0, 0, (-1.5, 1, 0, 2)[k])) for k in range(4)]; s.rings([[(q * .85, y, z) for y, z in ((2.02, -.22), (2.20, .02), (2.02, .26), (1.96, .26), (2.12, .02), (1.96, -.22))] for q in (-1, 1)], 'dark', crease=20)
    s.box((-.36, 1.30, .09), (.44, .58, .015), 'cream', rot=(0, 0, 5)); s.blob((-.36, 1.38, .10), (.10, .12, .012), 'hide', n=8, k=4); [s.box((-.36, 1.12 - .06 * k, .102), (.28, .02, .01), 'ink', rot=(0, 0, 5)) for k in range(2)]; s.box((.24, 1.30, .10), (.66, .80, .018), 'page', rot=(0, 0, -3)); [s.box((.24 + .02 * (k % 2), 1.54 - .085 * k, .113), (.48 - .10 * (k % 3), .028, .01), 'ink', rot=(0, 0, -3)) for k in range(6)]; s.blob((.40, 1.00, .12), (.075, .075, .02), 'wax', n=8, k=3); [s.box((.40 + q * .05, .86, .115), (.05, .22, .01), 'red', rot=(0, 0, 10 * q)) for q in (-1, 1)]
    s.rings([[(.24 + a * w, 1.66 + b * w * .35, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z, w in ((.10, .02), (.32, .04))], 'steel', crease=20); s.box((.24, 1.66, .34), (.22, .05, .04), 'brass'); s.tube([(.24, 1.66, .34), (.24, 1.66, .52)], .03, 'red', n=6); s.blob((.24, 1.66, .55), .045, 'red' if p else 'glow', n=6, k=4)


@thing('', 'Base')
def Keepsake(s, p):
    """Something of Widow Mae's: a locket, open, two little portraits in it, laid on a folded shawl on a stone."""
    if p:
        rock(s, (0, -.05, 0), .55, 'pale', 15, 9, .85); s.rings([[(q * .34 * math.cos(a), y, q * .28 * math.sin(a)) for a in np.arange(10) * TAU / 10] for q, y in ((1.05, .40), (1.1, .46), (.8, .52), (.3, .53))], 'plum', cap0=False, crease=30); [s.tube([(x, .43, .30 + .02 * (k % 2)), (x, .30, .36)], .012, 'cream', n=3) for k, x in enumerate(np.linspace(-.22, .22, 7))]; turned(s, ((.05, 0), (.06, .10), (.02, .12), (.02, .3)), 'green', .55, .4, 6); [s.blob((.55 + .05 * math.cos(a), .32, .4 + .05 * math.sin(a)), .035, 'white', n=5, k=3) for a in np.arange(5) * TAU / 5]
    else:
        with s.at((0, .60, .04), (-52, 0, 0)):
            for q in (-1, 1):
                with s.at((q * .135, 0, 0), (0, -16 * q, 0)):
                    s.rings([[(w * .125 * math.cos(a), w * .16 * math.sin(a), z) for a in np.arange(12) * TAU / 12] for w, z in ((.9, -.02), (1.08, 0), (1.08, .035), (.86, .045))], 'gold', crease=30); face(s, [(.10 * math.cos(a), .13 * math.sin(a)) for a in np.arange(10) * TAU / 10], .047, 'cream'); s.blob((0, .02, .05), (.04, .05, .01), 'hide', n=7, k=3); s.blob((0, .065, .05), (.05, .03, .012), ('ink', 'white')[q > 0], n=7, k=3)
            s.ringtube((0, .20, 0), .04, .012, 'gold', n=8, k=3); chain(s, [(0, .24, 0), (.2, .20, -.05), (.34, .02, -.06), (.28, -.16, -.03)], .022, 'gold')
        s.blob((0, .86, .05), .04, 'glow', n=6, k=4)


@thing('', 'Base', 'Used')
def VesperChains(s, p):
    """Where Captain Vesper's held: an iron post by the drill, a yoke across it, chains run hot; and struck off, lying round its foot, the yoke hanging open."""
    if p == 'Base':
        s.rings([[(a * w, y, b * w) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((0, .55), (.18, .50), (.24, .22), (2.35, .16), (2.45, .22), (2.55, .22))], 'iron', crease=20); [s.box((0, y, .19), (.30, .10, .06), 'rust') for y in (.7, 1.2)]; [s.ringtube((q * .20, 2.05, 0), .10, .03, 'rust', n=7, k=3, rot=(0, 90, 0)) for q in (-1, 1)]; [s.box((a * .42, .22, b * .42), (.10, .12, .10), 'rust') for a in (-1, 1) for b in (-1, 1)]
    elif not p:
        s.box((0, 1.62, .24), (1.30, .16, .14), 'rust'); [s.ringtube((q * .52, 1.62, .32), .13, .035, 'iron', n=9, k=4) for q in (-1, 1)]; [chain(s, [(q * .22, 2.02, .02), (q * .55, 1.72, .30)], .05) for q in (-1, 1)]; [chain(s, [(q * .52, 1.48, .34), (q * .60, .8, .45), (q * .46, .26, .46)], .05) for q in (-1, 1)]; chain(s, [(-.48, .95, .40), (0, .84, .52), (.48, .95, .40)], .05); s.box((0, .86, .58), (.24, .28, .12), 'brass'); s.box((0, .86, .65), (.06, .12, .02), 'glow'); [s.blob((q * .52, 1.62, .32), (.07, .07, .04), 'glow', n=6, k=4) for q in (-1, 1)]
    else:
        with s.at((-.15, 1.50, .26), (0, 0, 38)):
            s.box((0, 0, 0), (1.30, .16, .14), 'rust')
        [s.ringtube((x, .06, z), .13, .035, 'iron', n=9, k=4, rot=(80, a, 0), arc=290) for x, z, a in ((.55, .85, 20), (-.62, .75, 100))]; chain(s, [(.5, .08, .8), (.1, .06, 1.0), (-.3, .06, .8), (-.6, .06, 1.0)], .05); chain(s, [(.7, .06, .4), (.95, .06, .7), (.8, .06, 1.1)], .05); s.box((.05, .08, .72), (.24, .14, .28), 'brass', rot=(0, 30, 0)); s.ringtube((.12, .08, .52), .09, .025, 'steel', n=8, k=3, rot=(90, 0, 30), arc=220)


@thing('', 'Base', 'Used', res=64)
def Heartstone(s, p):
    """The Heartstone of the mesa: a great heart of crystal with cracks running white through it, held in four claws of rock; and sealed, whole and quiet, bound round with gold."""
    if p == 'Base':
        turned(s, ((1.05, 0), (1.0, .16), (.80, .24), (.74, .40)), 'red rock', n=10); [s.tube([(.80 * math.cos(a), .10, .80 * math.sin(a)), (1.02 * math.cos(a), .80, 1.02 * math.sin(a)), (.80 * math.cos(a), 1.45, .80 * math.sin(a)), (.56 * math.cos(a), 1.72, .56 * math.sin(a))], [.22, .18, .12, .03], 'red rock', n=6) for a in np.arange(4) * TAU / 4 + TAU / 8]; [s.box((.90 * math.cos(a), .20, .90 * math.sin(a)), (.05, .16, .26), 'gold', rot=(0, -math.degrees(a), 0)) for a in np.arange(8) * TAU / 8]
    else:
        k = 1.0 if p else 1.06; H = [(x * k, y) for x, y in ((0, .48), (.34, .74), (.58, 1.08), (.62, 1.42), (.46, 1.66), (.22, 1.70), (0, 1.50), (-.22, 1.70), (-.46, 1.66), (-.62, 1.42), (-.58, 1.08), (-.34, .74))]; n = len(H); c = (0, 1.16); R = lambda q, z: [(c[0] + (x - c[0]) * q, c[1] + (y - c[1]) * q, z) for x, y in H]; s.rings([R(.55, -.36), R(.90, -.20), R(1, 0), R(.90, .20), R(.55, .36)], 'glow', crease=8); s.mesh(np.array(R(.55, .36) + [(0, 1.20, .44)]), [(j, (j + 1) % n, n) for j in range(n)], 'glow', orient=False)
        if p:
            [s.tube([(x * .94, y, z) for x, y, z in P], .045, 'gold', n=5) for P in ([(-.62, 1.30, 0), (-.40, 1.26, .30), (0, 1.22, .46), (.40, 1.26, .30), (.64, 1.30, 0), (.40, 1.26, -.30), (0, 1.22, -.42), (-.40, 1.26, -.30), (-.62, 1.30, 0)],)]; s.box((0, 1.22, .48), (.22, .22, .06), 'gold', rot=(0, 0, 45))
        else:
            [s.tube(P, [.03, .045, .035, .01], 'void', n=4) for P in ([(-.10, 1.60, .22), (.06, 1.34, .46), (-.08, 1.02, .42), (.04, .72, .25)], [(.06, 1.34, .46), (.26, 1.30, .38), (.42, 1.40, .26), (.52, 1.36, .14)], [(-.08, 1.02, .43), (-.24, 1.02, .38), (-.36, .92, .24), (-.44, .94, .1)])]; g = np.random.default_rng(4); [s.gem((x, y, z), .06, .20, 'glow', n=5) for x, y, z in ((.85, 1.95, .1), (-.75, 2.05, .2), (.2, 2.15, -.1), (-.3, 1.95, .5))]


# ================================================================== Bigdig
@thing('', 'Used')
def ScripStash(s, p):
    """Copperjaw's strongbox: a pair of iron jaws with copper teeth, eyes that follow you; and open, crammed with scrip."""
    s.box((0, .30, 0), (1.35, .60, .90), 'iron', bevel=.05); [s.box((q * .60, .30, 0), (.10, .64, .94), 'rust') for q in (-1, 1)]; [s.spike((x, .58, .42), (x, .82, .44), .075, 'cu', n=4, steps=2) for x in np.linspace(-.48, .48, 6)]
    with s.at((0, .62, -.42), (-62 if p else 0, 0, 0)):
        A = np.linspace(0, math.pi, 7); s.rings([[(x, .03 + .46 * math.sin(a), .42 - .46 * math.cos(a)) for a in A] for x in (-.68, .68)], 'iron', crease=24); [s.spike((x, .04, .86), (x, -.20, .87), .075, 'cu', n=4, steps=2) for x in np.linspace(-.40, .40, 5)]; [(s.blob((q * .32, .42, .66), (.14, .15, .13), 'brass', n=9, k=5), s.blob((q * .32, .44, .76), (.075, .085, .05), 'glow', n=7, k=4), s.blob((q * .32, .44, .81), .026, 'ink', n=5, k=3)) for q in (-1, 1)]; p and s.mesh(np.array([(-.62, .02, .04), (.62, .02, .04), (.62, .02, .82), (-.62, .02, .82)]), [(0, 1, 2, 3)], 'wax', orient=False)
    if p:
        g = np.random.default_rng(9); [s.box((x, .62 + .07 * (k % 3), z), (.34, .08, .18), 'scrip', rot=(0, a, 0)) for k, (x, z, a) in enumerate(((-.42, .1, 10), (-.05, .15, -20), (.36, .05, 24), (-.25, -.12, 60), (.16, -.12, -8), (.05, .02, 40)))]; [s.box((x, .02, z), (.26, .01, .13), 'scrip', rot=(0, a, 0)) for x, z, a in ((.5, .8, 20), (-.3, .95, 70), (.1, .75, -15))]


@thing('', 'Used')
def ScripTrail(s, p):
    """Somebody ran, and it fell out of the bag as they went: notes in a gust, a purse with a hole in it."""
    [s.box((x, y, z), (.30, .012, .15), 'scrip', rot=(b, a, c)) for x, y, z, a, b, c in ((-.7, .015, -.4, 20, 0, 0), (-.35, .02, .1, 70, 0, 4), (.05, .02, -.15, -30, 0, 0), (.45, .015, .3, 12, 0, 0), (.8, .02, -.1, 50, 0, 3), (.2, .02, .6, 95, 0, 0), (-.1, .34, .25, 40, 30, 20), (.42, .52, -.05, -20, -24, 30), (-.45, .24, -.2, 10, 20, -30))]; [s.blob((x, .03, z), (.045, .01, .045), 'ink', n=6, k=3) for x, z in ((-.7, -.4), (.05, -.15), (.45, .3))]
    with s.at((-.55, .17, .45), (0, 30, 74)):
        s.rings([[(w * math.cos(a), y, w * .8 * math.sin(a)) for a in np.arange(8) * TAU / 8] for y, w in ((-.22, .12), (-.12, .20), (.06, .19), (.18, .08), (.25, .12))], 'plum', cap1='void', crease=40); s.ringtube((0, .18, 0), .09, .018, 'gold', n=8, k=3, rot=(90, 0, 0))
    [turned(s, ((.05, 0), (.05, .018)), 'cu', x, z, 7) for x, z in ((-.3, .5), (-.2, .35), (-.38, .7))]; p or s.blob((-.05, .50, .24), .045, 'glow', n=6, k=4)


@thing('', 'Used')
def CounterfeitCrate(s, p):
    """A crate stamped GOLD by somebody who couldn't draw a crown; and open, bars of lead, the paint coming off in curls."""
    crate(s, 1.2, .78, .85, 'plank', not p, 'iron', inside='sack', full=.45); face(s, [(-.20, .30), (.20, .30), (.24, .56), (.10, .44), (0, .60), (-.10, .44), (-.24, .56)], .445, 'orange')
    if p:
        for k in range(6):
            x, z, y = -.32 + .32 * (k % 3), (.14, -.16)[k // 3], .36 + .13 * (k % 2); s.rings([[(x + a * w, yy, z + b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for yy, w, d in ((y, .15, .12), (y + .14, .12, .09))], ('gold', 'lead')[k in (1, 3)], cap0=False, crease=20); k in (0, 4) and s.box((x + .04, y + .145, z), (.10, .012, .12), 'lead', rot=(0, 24, 0))
        with s.at((.55, .0, .75), (0, 30, 0)):
            s.rings([[(a * w, y, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((0, .20, .11), (.15, .16, .08))], 'lead', crease=20); s.box((-.08, .16, .02), (.12, .015, .10), 'gold', rot=(0, 20, 14))
        lidoff(s, 1.28, .93, 'plank', 'iron', at=(-.90, .42, -.05), rot=(0, 0, -68))


@thing('', 'Base', 'Used')
def FurnaceValve(s, p):
    """A valve on the furnace's main: three pipes into one, a grille with the fire behind it, the wheel; open and roaring, and shut."""
    if p == 'Base':
        s.box((0, .75, -.25), (1.3, 1.5, .55), 'rust', bevel=.04); [s.tube([(x, 1.4, -.25), (x, 2.3, -.25)], .15, m, n=8) for x, m in ((-.38, 'iron'), (0, 'cu'), (.38, 'iron'))]; [s.rings([[(x + .19 * math.cos(a), y, -.25 + .19 * math.sin(a)) for a in np.arange(8) * TAU / 8] for y in (1.55, 1.65)], 'brass', crease=30) for x in (-.38, 0, .38)]; [s.box((-.36 + .12 * k, .42, .05), (.05, .46, .06), 'iron') for k in range(7)]; s.box((0, .42, .02), (.86, .56, .04), 'void'); s.tube([(0, 1.12, 0), (0, 1.12, .28)], .07, 'steel', n=6); [s.blob((a * .56, y, .05), .04, 'iron', n=5, k=3) for a in (-1, 1) for y in (.15, .7, 1.3)]; s.box((0, .04, .1), (1.5, .08, 1.0), 'iron')
    else:
        gauge(s, (-.42, 1.20, .03), .16, -70 if p else 100); wheel(s, (0, 1.12, .32), .34, 'red' if not p else 'verd', (0, 0, 36 if p else 0), 5); s.box((0, .42, .045), (.80, .50, .02), 'glow' if not p else 'ink'); s.blob((.42, 1.24, .06), .08, 'glow' if not p else 'verd', n=7, k=4)
        if not p:
            [s.spike((x, .2, .10), (x + .05, .62 + .1 * math.sin(x * 9), .12), .07, 'glow', n=4) for x in (-.24, 0, .22)]


@thing('')
def UnionLedger(s, p):
    """The Union's ledger: a book the size of a door on a lectern made of rail, a lamp clamped to it, a spanner to keep the place."""
    [s.tube([(q * .42, 0, .2), (q * .30, 1.0, 0)], .06, 'rust', n=5) for q in (-1, 1)]; s.tube([(0, 0, -.45), (0, 1.05, -.05)], .06, 'rust', n=5); s.box((0, .45, .08), (.66, .07, .07), 'iron')
    with s.at((0, 1.06, .02), (26, 0, 0)):
        s.box((0, 0, 0), (1.35, .06, .82), 'iron'); s.box((0, .05, .40), (1.35, .12, .05), 'iron'); book(s, (0, .03, 0), .60, .72, .16, 'red', (0, 0, 0), True); s.tube([(.10, .20, .24), (.46, .22, -.02)], .03, 'steel', n=5); s.ringtube((.52, .22, -.06), .06, .022, 'steel', n=7, k=3, rot=(90, 0, 0), arc=280); gear(s, (-.58, .03, -.34), .11, 8, .06, 'brass', (90, 0, 0))
    s.tube(bend([(.62, 1.15, -.28), (.72, 1.60, -.30), (.52, 1.86, -.12), (.34, 1.76, .02)], 5), .028, 'brass', n=5); turned(s, ((.20, 1.60), (.10, 1.74), (.05, 1.80)), 'green', .32, .03, 8, cap0=False); s.blob((.32, 1.62, .03), .075, 'glow', n=7, k=4); turned(s, ((.05, 1.42), (.06, 1.52), (.03, 1.55)), 'ink', -.55, -.25, 6)


@thing('', 'Base', 'Used')
def LockGate(s, p):
    """What opens the canal's lock: a capstan on its own gears, a rack going down into the water, a brass pointer; and turned."""
    if p == 'Base':
        turned(s, ((.72, 0), (.72, .14), (.60, .20)), 'stone', n=10); turned(s, ((.30, .20), (.26, .60), (.30, .72), (.18, .80)), 'verd', n=9); s.box((.68, .85, -.1), (.12, 1.7, .22), 'iron'); [s.box((.60, .20 + .16 * k, -.1), (.08, .08, .20), 'steel') for k in range(9)]; s.box((-.55, .55, -.2), (.14, 1.1, .14), 'wood'); s.box((-.55, 1.12, -.2), (.34, .26, .06), 'page'); [s.box((-.55, 1.12, -.165), (w, .03, .01), 'ink', rot=(0, 0, a)) for w, a in ((.24, 0), (.24, 90))]
    else:
        a = 30 if p else 0; gear(s, (0, .52, 0), .46, 14, .12, 'rust', (90, 0, a * .5)); wheel(s, (0, 1.02, 0), .62, 'brass', (90, 0, a), 6, t=.09); [s.tube([(.62 * math.cos(b), 1.02, .62 * math.sin(b)), (.62 * math.cos(b), 1.26, .62 * math.sin(b))], .045, 'wood', n=5) for b in np.arange(3) * TAU / 3 + math.radians(a)]; s.tube([(0, .78, 0), (0, 1.1, 0)], .07, 'steel', n=6); s.blob((-.55, 1.32, -.2), .08, 'glow' if p else 'wax', n=7, k=4)


@thing('', 'Used')
def SmuggledCrate(s, p):
    """A crate under a tarpaulin, roped, with no mark on it at all, which is how you know; and open, straw and stolen light in bottles."""
    if not p:
        crate(s, 1.2, .85, .9, 'dark'); n = 14; R = lambda q, y, w: [((abs(math.cos(a)) ** .45) * np.sign(math.cos(a)) * q * .70 + w * .05 * math.sin(5 * a), y + w * .04 * math.sin(3 * a + 1), (abs(math.sin(a)) ** .45) * np.sign(math.sin(a)) * q * .54 + w * .05 * math.cos(4 * a)) for a in np.arange(n) * TAU / n]; s.rings([R(1.12, .30, 1.4), R(1.03, .62, .8), R(1.0, .96, .2), R(.5, 1.0, .1)], 'tar', cap0=False, crease=40); [s.tube([(x, .30, -.62), (x, 1.0, -.52), (x, 1.02, .52), (x, .30, .62)], .028, 'sack', n=4) for x in (-.3, .3)]; s.tube([(-.80, .55, 0), (-.68, 1.0, 0), (.68, 1.0, 0), (.80, .55, 0)], .028, 'sack', n=4); s.blob((0, 1.04, 0), (.08, .05, .08), 'sack', n=6, k=3)
    else:
        crate(s, 1.2, .85, .9, 'dark', False, inside='sack', full=.62); [(turned(s, ((.10, .50), (.11, .76), (.045, .90), (.045, .98)), 'glow', x, z, 7), turned(s, ((.05, .97), (.05, 1.04)), 'dark', x, z, 6)) for x, z in ((-.36, .16), (-.1, -.05), (.18, .18), (.36, -.14), (-.34, -.2))]; [s.spike((x, .52, z), (x * 1.3, .80, z * 1.3), .02, 'sack', n=3) for x, z in ((-.5, .3), (.5, .3), (0, .36), (.5, -.3), (.05, -.36), (-.5, -.05))]; lidoff(s, 1.28, .98, 'dark', at=(.92, .42, 0), rot=(0, 0, 68)); s.rings([[(-.55 + .55 * math.cos(a) * (1 + .15 * math.sin(3 * a)), y, .85 + .30 * math.sin(a)) for a in np.arange(11) * TAU / 11] for y in (0, .10)], 'tar', crease=40)


@thing('', 'Used')
def WardRune(s, p):
    """A ward stone older than the city, its rune asleep; and awake, burning, pebbles lifted off the ground round it."""
    s.rings([[(a * w + sk, y, b * d) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d, sk in ((-.05, .52, .30, 0), (.4, .50, .28, .02), (1.25, .42, .22, -.02), (1.62, .28, .18, .03), (1.75, .10, .10, .05))], 'slag', crease=16); rock(s, (.62, -.05, .2), .24, 'slag', 31, 7, .8); rock(s, (-.6, -.05, .28), .20, 'slag', 32, 7, .8); m = 'glow' if p else 'verd'; z = lambda y: .28 - .05 * y
    [s.tube([(x, y, z(y) + .04) for x, y in P], .035 if p else .025, m, n=4) for P in ([(0, .42), (0, 1.36)], [(-.24, 1.12), (0, .88), (.24, 1.12)], [(-.18, .56), (0, .70), (.18, .56)])]; s.tube([(.15 * math.cos(a), 1.22 + .15 * math.sin(a), z(1.2) + .04) for a in np.arange(9) * TAU / 8], .03 if p else .02, m, n=4)
    if p:
        [rock(s, (1.0 * math.cos(a), .5 + .4 * math.sin(a * 2.3), .2 + .8 * math.sin(a)), .10, 'slag', 40 + k, 6, 1.0) for k, a in enumerate(np.arange(5) * TAU / 5 + .3)]; s.blob((0, 2.05, 0), .08, 'glow', n=7, k=5)
    else:
        s.blob((0, .88, z(.9) + .07), .04, 'glow', n=6, k=4)


@thing('', 'Base', 'Used')
def SiphonValve(s, p):
    """One of the works' valves on its standpipe; and broken, the wheel bent double, gold spurting out of the neck."""
    if p == 'Base':
        valvepost(s); gauge(s, (0, .55, .20), .15, 60); s.box((0, .04, 0), (1.7, .08, .9), 'iron')
    elif not p:
        wheel(s, (0, 1.03, .46), .46, 'red', (0, 0, 0), 5); s.blob((0, 1.38, 0), (.13, .16, .13), 'glow', n=8, k=5); turned(s, ((.16, 1.18), (.18, 1.24)), 'brass', n=8)
    else:
        with s.at((.35, .28, .62), (64, 20, 0)):
            s.ringtube((0, 0, 0), .46, .06, 'red', n=10, k=5, arc=250); [s.tube([(0, 0, 0), (.44 * math.cos(a), .44 * math.sin(a), 0)], .04, 'red', n=4) for a in (.4, 1.6, 2.7)]
        [s.tube(bend([(0, 1.12, 0), (.18 * math.cos(a), 1.62, .18 * math.sin(a)), (.62 * math.cos(a), 1.30, .62 * math.sin(a)), (.80 * math.cos(a), .12, .80 * math.sin(a))], 5), [.09, .08, .07, .06, .05, .04], 'glow', n=5) for a in (.5, 2.4, 4.2)]; flat(s, [((.95 + .12 * math.sin(5 * a)) * math.cos(a), (.85 + .12 * math.sin(4 * a)) * math.sin(a)) for a in np.arange(13) * TAU / 13], .085, 'glow')


@thing('', 'Base')
def LuckyChip(s, p):
    """The Assayer's lucky chip, big as a plate, a four-leaved clover on it, on a velvet cushion on a gilt stand."""
    if p:
        turned(s, ((.34, 0), (.30, .06), (.09, .16), (.07, .60), (.14, .74), (.34, .84), (.36, .90)), 'gold', n=10); s.rings([[(q * (abs(math.cos(a)) ** .6) * np.sign(math.cos(a)), y, q * (abs(math.sin(a)) ** .6) * np.sign(math.sin(a))) for a in np.arange(12) * TAU / 12] for q, y in ((.26, .90), (.36, .97), (.33, 1.05), (.18, 1.04))], 'red', crease=40); [s.blob((a * .33, .97, b * .33), .045, 'gold', n=6, k=4) for a in (-1, 1) for b in (-1, 1)]
    else:
        with s.at((0, 1.30, .02), (-14, 0, 0)):
            D = lambda q, z: [(q * math.cos(TAU * k / 16), q * math.sin(TAU * k / 16), z) for k in range(16)]; s.rings([D(.27, -.05), D(.30, -.03), D(.30, .03), D(.27, .05)], 'plum', crease=30); [s.box((.285 * math.cos(a), .285 * math.sin(a), 0), (.05, .11, .08), 'white', rot=(0, 0, math.degrees(a))) for a in np.arange(8) * TAU / 8]
            for zz, q in ((.056, 1), (-.056, -1)):
                [s.blob((.075 * math.cos(a), .075 * math.sin(a), zz), (.055, .055, .012), 'glow', n=7, k=3) for a in np.arange(4) * TAU / 4 + TAU / 8]


@thing('', 'Base', 'Used')
def VaultLever(s, p):
    """The lever that shuts the main siphon line: as tall as you are, a skull of a knob on it, two lamps, a slot of brass teeth; up, and thrown."""
    if p == 'Base':
        s.box((0, .30, 0), (1.2, .60, 1.1), 'iron', bevel=.05); s.rings([[(x, .58 + .60 * math.sin(a), .60 * math.cos(a)) for a in np.linspace(.1, math.pi - .1, 9)] + [(x, .58 + .46 * math.sin(a), .46 * math.cos(a)) for a in np.linspace(math.pi - .1, .1, 9)] for x in (-.20, -.12)], 'brass', crease=30); s.rings([[(x, .58 + .60 * math.sin(a), .60 * math.cos(a)) for a in np.linspace(.1, math.pi - .1, 9)] + [(x, .58 + .46 * math.sin(a), .46 * math.cos(a)) for a in np.linspace(math.pi - .1, .1, 9)] for x in (.12, .20)], 'brass', crease=30); [s.box((q * .46, .30, .56), (.16, .30, .06), 'brass') for q in (-1, 1)]; s.box((0, .30, .56), (.46, .22, .04), 'gold'); [s.tube([(q * .5, .1, -.5), (q * .5, .1, -1.1)], .10, 'cu', n=7) for q in (-1, 1)]
    else:
        with s.at((0, .58, 0), (42 if p else -38, 0, 0)):
            s.box((0, .70, 0), (.13, 1.4, .13), 'steel', taper=(.7, .7)); s.tube([(0, 1.3, 0), (0, 1.55, 0)], .05, 'brass', n=6); s.blob((0, 1.68, .02), (.14, .15, .14), 'red', n=9, k=6); [s.blob((q * .05, 1.71, .14), .032, 'void', n=5, k=3) for q in (-1, 1)]; [s.box((-.045 + .045 * k, 1.60, .145), (.025, .06, .03), 'page') for k in range(3)]
        [s.blob((q * .46, .66, .40), (.09, .10, .09), m, n=8, k=5) for q, m in ((-1, 'wax' if p else 'glow'), (1, 'glow' if p else 'wax'))]


@thing('', 'Used', res=64)
def MotherLode(s, p):
    """The Mother Lode itself, where it comes up through the casino's floor: a crag of dark rock split open on gold, seams of it like a sleeping face; and touched, awake, its eyes open, light standing up out of it."""
    rock(s, (0, -.1, -.55), 1.12, 'slag', 51, 11, 1.75); rock(s, (-1.0, -.1, .05), .55, 'slag', 52, 8, 1.1); rock(s, (1.05, -.1, .0), .60, 'slag', 53, 8, 1.2); g = 'glow'; Z = .74
    s.blob((0, .95, .28), (.76, .80, .55), 'gold', n=12, k=8); [s.gem((x, y, z), r, h, g, n=6, rot=(a, 0, b)) for x, y, z, r, h, a, b in ((-.80, 1.05, .30, .16, .62, 10, 34), (.82, 1.15, .28, .17, .70, 10, -30), (-.35, 1.78, .05, .15, .62, -6, 14), (.32, 1.86, .02, .18, .80, -6, -10), (-1.05, .55, .45, .11, .42, 24, 40), (1.10, .55, .45, .12, .44, 24, -40), (0, 2.02, -.2, .14, .60, -14, 0))]
    for q in (-1, 1):
        if p:
            s.blob((q * .26, 1.10, .76), (.13, .15, .07), g, n=9, k=5); s.blob((q * .26, 1.09, .82), (.045, .06, .03), 'ink', n=6, k=3)
        else:
            s.tube([(q * .14, 1.10, .80), (q * .26, 1.05, .81), (q * .38, 1.10, .77)], .028, 'ink', n=4)
        s.tube([(q * .12, 1.36, .70), (q * .28, 1.42, .68), (q * .44, 1.34, .62)], [.03, .045, .02], 'gold', n=5)
    s.blob((0, .92, .84), (.10, .13, .08), 'gold', n=8, k=5); s.tube([(-.20, .68, .74), (0, .60 if p else .64, .80), (.20, .68, .74)], [.02, .035, .02], g if p else 'ink', n=5); [s.tube(P, .035, g, n=4) for P in ([(-.72, .30, .62), (-.95, .16, .72), (-1.15, .03, .95)], [(.70, .30, .62), (.98, .18, .70), (1.10, .03, 1.0)], [(.1, .2, .84), (.05, .04, 1.1)])]; [rock(s, (x, -.03, z), r, 'gold', 60 + k, 6, .8) for k, (x, z, r) in enumerate(((-.45, 1.05, .14), (.5, 1.10, .17), (.95, .85, .10), (-.9, .9, .11)))]
    if p:
        [s.spike((x, 2.0, z), (x * 1.6, 3.2 + .3 * math.sin(x * 7), z * 1.3), .10, g, n=4) for x, z in ((-.4, .1), (.1, -.15), (.45, .05))]


@thing('Base', '', 'Used')
def DarkNeon(s, p):
    """A lamp on the Glimmer Mile: a dragonfly of glass tube on a bent pipe, dead and grey; and lit."""
    if p == 'Base':
        turned(s, ((.30, 0), (.30, .12), (.12, .20), (.08, .4)), 'iron', n=9); s.tube(bend([(0, .3, 0), (0, 2.2, 0), (0, 3.2, .1), (0, 3.45, .6)], 7), .07, 'iron', n=6); s.box((0, .9, .08), (.26, .36, .12), 'rust'); s.box((0, .95, .15), (.10, .10, .03), 'brass'); s.tube([(.12, 1.1, .05), (.16, 2.2, .02), (.06, 3.0, .08)], .018, 'ink', n=3); s.box((0, 3.35, .72), (.12, .10, .3), 'iron')
    else:
        m = 'glow' if p else 'grey'
        with s.at((0, 2.95, .74)):
            s.tube([(0, .26, 0), (0, -.62, 0)], [.06, .03], m, n=6); s.blob((0, .32, 0), .09, m, n=7, k=5)
            for q in (-1, 1):
                for a, L in ((14, .72), (-16, .62)):
                    c, e = math.cos(math.radians(a)), math.sin(math.radians(a)); s.tube([(q * (.05 + u * L * c - v * .11 * e), .12 + u * L * e + v * .11 * c, 0) for u, v in ((0, 0), (.4, 1), (.85, .9), (1, 0), (.85, -.9), (.4, -1), (0, 0))], .026, m, n=4)
                s.tube([(q * .03, .40, 0), (q * .14, .56, .04)], .014, m, n=3)
