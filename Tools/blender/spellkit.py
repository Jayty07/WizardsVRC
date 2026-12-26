"""The workshop for the creatures the spells call up (stars_*.py): bodies on limbs that bend, heads whose mouths open, wings in three joints, tails and
necks that curl, and figures in costume. Everything here is modelled facing -Z and turned about when it's finished, as the monsters are.

    @star(106, 'Pyre Hawk', tall=2.6, does='dive', voice='Beast')
    def hawk(b):                     # b: a Beast, empty
        b.coat('Falcon', skin=..., belly=...)
        ...
        return b

    @moves(106)
    def _(m):                        # its performance: performance.py
        ...

Joints everybody has: Bob (the whole of it) > Hips > Chest > Neck > Head > Jaw. Then, as they're wanted: ArmL > ForeL > HandL, LegL > ShinL > FootL (two
legs) or LegFL.. LegBR (four), WingL > Wing2L > Wing3L, Tail > Tail2 > Tail3..."""
import math

import numpy as np

import beasts
import fighters
import performance as pf
from critters import SIDES, along, eyes, paw
from fighters import folk
from people import FRONT, LONG, dk, lt, rich
from psxkit.paint import C, mix, noise, ss
from psxkit.sculpt import Sculpt, bend, curve, euler, lerp, vec

STARS, SHOTS, SETS = {}, {}, {}


class Star:
    def __init__(self, id_, name, **about):
        self.id, self.name, self.about, self.build, self.play = id_, name, about, None, None


def star(id_, name, **about):
    """about: tall (metres, on the stage), does (how it strikes: see SpellCinematic), voice, pitch, and what stars.py writes out."""
    def keep(fn):
        s = STARS.setdefault(id_, Star(id_, name)); s.name, s.about, s.build = name, about, fn; return fn
    return keep


def moves(id_):
    def keep(fn):
        STARS.setdefault(id_, Star(id_, '?')).play = fn; return fn
    return keep


def shot(id_):
    """What a spell's creature throws: a model a metre or so long, its point to -Z."""
    def keep(fn):
        SHOTS[id_] = fn; return fn
    return keep


# ------------------------------------------------------------------ which joint moves what
def chain(pts, names, soft=.32, root=None, tip=None):
    """The joints of something long: names[i] from pts[i] on. soft: how much of a length its bend is spread over. root: what it grows out of."""
    P = np.array(pts, float); names = list(names)
    if root:
        P = np.concatenate([[P[0] - (P[1] - P[0]) * .5], P]); names = [root] + names
    if len(P) == len(names):
        P = np.concatenate([P, [P[-1] + (P[-1] - P[-2])]])
    D = P[1:] - P[:-1]; L = np.linalg.norm(D, axis=1) + 1e-9

    def w(p):
        u = np.clip(((p - P[:-1]) * D).sum(1) / L ** 2, 0, 1); d = np.linalg.norm(P[:-1] + D * u[:, None] - p, axis=1); i = int(d.argmin()); f = u[i]
        if f < soft and i > 0:
            k = .5 + .5 * f / soft; return [(names[i], k), (names[i - 1], 1 - k)]
        if f > 1 - soft and i + 1 < len(names):
            k = .5 + .5 * (1 - f) / soft; return [(names[i], k), (names[i + 1], 1 - k)]
        return [(names[i], 1.0)]
    return w


def across(cuts, axis=2, soft=.10):
    """Joints taking over from each other along an axis: cuts [(name, from here on), ...], the first from anywhere."""
    def w(p):
        x = p[axis]; out = {cuts[0][0]: 1.0}
        for n, at in cuts[1:]:
            k = float(np.clip((x - at) / soft * .5 + .5, 0, 1)); k = k * k * (3 - 2 * k); out = {a: q * (1 - k) for a, q in out.items()}; out[n] = k
        return [(a, q) for a, q in out.items() if q > 1e-3]
    return w


def sideways(side, cuts, soft=.12):
    """The same out along a wing: cuts [(name, metres from the middle), ...]."""
    f = across(cuts, 0, soft); return lambda p: f(np.array([abs(p[0]), p[1], p[2]]))


def even(r):
    """Radii given one a control point, as a tube of any number of steps wants them."""
    return r if np.ndim(r) == 0 or np.ndim(r[0]) else [(i / (len(r) - 1), x) for i, x in enumerate(r)]


class Seen:
    """A picture's texels as a head sees them, wherever it has been put."""
    def __init__(self, T, inv, R):
        object.__setattr__(self, 'T', T); object.__setattr__(self, 'P', T.P @ inv[:3, :3].T + inv[:3, 3]); object.__setattr__(self, 'N', T.N @ R)

    def __getattr__(self, k):
        return getattr(self.T, k)

    def __setattr__(self, k, v):
        setattr(self.T, k, v)


# ------------------------------------------------------------------ what comes off them
# sprite (psxkit/sprites.py), how its frames go (0 through them once, 1 any one, 2 round and round), size, how big it ends, seconds, how fast it leaves,
# how fast it rises (falls), gravity, waver, spin (degrees a second), how many a second, stretched along its way, how much it covers, how strong, colours
MOTES = dict(
    flames=dict(sprite='flame', go=2, size=(.30, .62), grow=.35, life=(.40, .75), speed=(.1, .5), up=1.5, waver=.25, spin=0, rate=26, solid=.70, alpha=1., colour=((1, .30, .04), (1, .56, .10))),
    embers=dict(sprite='ember', go=1, size=(.06, .15), grow=.3, life=(.7, 1.5), speed=(.3, 1.2), up=1.1, waver=.7, rate=22, solid=.45, alpha=1., colour=((1, .50, .12), (1, .86, .35))),
    smoke=dict(sprite='smoke', go=1, size=(.40, .80), grow=2.0, life=(.9, 1.7), speed=(.1, .5), up=.8, waver=.25, spin=40, rate=10, solid=.85, alpha=.50, colour=((.32, .28, .32), (.52, .47, .52))),
    sparks=dict(sprite='dot', go=1, size=(.05, .10), grow=.4, life=(.25, .60), speed=(2.5, 6.), gravity=1.1, rate=30, stretch=3.0, solid=.35, alpha=1., colour=((1, .80, .35), (1, 1, .8))),
    sparkle=dict(sprite='spark', go=0, size=(.14, .34), grow=1., life=(.35, .8), speed=(.05, .35), up=.1, rate=14, solid=.35, alpha=1., colour=((1, .9, .55), (1, 1, 1))),
    glow=dict(sprite='halo', go=1, size=(1.3, 1.7), grow=1.15, life=(.35, .5), speed=(0, 0), rate=9, solid=0, alpha=.40, local=1, colour=((1, .8, .4), (1, .9, .6))),
    snow=dict(sprite='snow', go=1, size=(.08, .19), grow=.8, life=(1.1, 2.2), speed=(.2, .9), up=-.5, waver=.7, spin=90, rate=22, solid=.4, alpha=1., colour=((.80, .94, 1), (1, 1, 1))),
    mist=dict(sprite='steam', go=1, size=(.45, .95), grow=1.8, life=(.9, 1.7), speed=(.1, .5), up=.12, waver=.3, spin=20, rate=12, solid=.25, alpha=.55, colour=((.75, .92, 1), (1, 1, 1))),
    ice=dict(sprite='crumb', go=1, size=(.06, .15), grow=.6, life=(.5, 1.0), speed=(1.2, 3.2), gravity=1.0, spin=300, rate=18, solid=.5, alpha=1., colour=((.60, .85, 1), (.95, 1, 1))),
    bolts=dict(sprite='bolt', go=1, size=(.45, 1.05), grow=1., life=(.07, .18), speed=(0, .1), spin=0, turned=1, rate=16, solid=.35, alpha=1., colour=((.70, .55, 1), (1, .95, .6))),
    drips=dict(sprite='drop', go=1, size=(.07, .14), grow=.8, life=(.5, .9), speed=(.2, 1.2), gravity=1.0, rate=16, solid=.7, alpha=1., colour=((.45, .80, 1), (.8, .95, 1))),
    bubbles=dict(sprite='bubble', go=1, size=(.09, .24), grow=1.15, life=(.9, 1.8), speed=(.1, .5), up=.7, waver=.5, rate=14, solid=.12, alpha=.95, colour=((.6, .95, 1), (.9, 1, .95))),
    leaves=dict(sprite='leaf', go=2, size=(.12, .24), grow=.9, life=(1.1, 2.2), speed=(.3, 1.2), up=-.25, waver=.9, spin=120, rate=14, solid=1, alpha=1., colour=((.36, .72, .22), (.72, .92, .34))),
    petals=dict(sprite='petal', go=2, size=(.10, .20), grow=.9, life=(1.1, 2.3), speed=(.3, 1.1), up=-.22, waver=.9, spin=120, rate=16, solid=1, alpha=1., colour=((1, .55, .75), (1, .88, .94))),
    feathers=dict(sprite='feather', go=2, size=(.16, .32), grow=1., life=(1.2, 2.4), speed=(.3, 1.2), up=-.3, waver=.8, spin=60, rate=9, solid=1, alpha=1., colour=((.9, .9, .95), (1, 1, 1))),
    hearts=dict(sprite='heart', go=1, size=(.14, .28), grow=.8, life=(.8, 1.5), speed=(.1, .5), up=.9, waver=.5, rate=9, solid=.8, alpha=1., colour=((1, .40, .60), (1, .70, .82))),
    notes=dict(sprite='note', go=1, size=(.20, .38), grow=1., life=(.9, 1.7), speed=(.3, 1.2), up=.7, waver=.8, rate=9, solid=.7, alpha=1., colour=((1, .86, .40), (.75, .65, 1))),
    stars=dict(sprite='star', go=1, size=(.10, .26), grow=.5, life=(.7, 1.5), speed=(.3, 1.4), up=.3, waver=.4, spin=160, rate=16, solid=.4, alpha=1., colour=((1, .86, .35), (1, 1, .8))),
    moons=dict(sprite='moon', go=1, size=(.14, .28), grow=.8, life=(.9, 1.6), speed=(.2, .8), up=.3, waver=.4, spin=40, rate=8, solid=.5, alpha=1., colour=((.92, .88, 1), (1, 1, .85))),
    runes=dict(sprite='rune', go=1, size=(.16, .32), grow=1., life=(.8, 1.6), speed=(.1, .6), up=.6, waver=.3, rate=10, solid=.55, alpha=1., colour=((1, .82, .35), (1, .95, .7))),
    souls=dict(sprite='wisp', go=2, size=(.28, .58), grow=.6, life=(.8, 1.6), speed=(.2, .8), up=.8, waver=.9, rate=9, solid=.45, alpha=.95, colour=((.45, 1, .75), (.75, 1, .95))),
    ghosts=dict(sprite='ghost', go=2, size=(.30, .60), grow=1.2, life=(.9, 1.7), speed=(.2, .8), up=.8, waver=.8, rate=6, solid=.25, alpha=.85, colour=((.75, 1, .92), (1, 1, 1))),
    coins=dict(sprite='coin', go=2, size=(.12, .22), grow=1., life=(.7, 1.3), speed=(1.6, 3.6), gravity=1.0, rate=12, solid=1, alpha=1., colour=((1, .78, .22), (1, .92, .5))),
    suits=dict(sprite='suit', go=1, size=(.14, .28), grow=.9, life=(.8, 1.5), speed=(.4, 1.5), up=.4, waver=.6, spin=120, rate=10, solid=1, alpha=1., colour=((.95, .25, .30), (.30, .24, .42))),
    pages=dict(sprite='page', go=2, size=(.22, .42), grow=1., life=(1.0, 2.0), speed=(.4, 1.5), up=.4, waver=1.0, spin=80, rate=8, solid=1, alpha=1., colour=((.98, .93, .78), (1, 1, .95))),
    gears=dict(sprite='gear', go=1, size=(.12, .26), grow=1., life=(.6, 1.2), speed=(1.0, 2.8), gravity=.9, spin=240, rate=8, solid=1, alpha=1., colour=((.80, .62, .32), (.62, .66, .74))),
    sand=dict(sprite='dot', go=1, size=(.06, .16), grow=.8, life=(.6, 1.3), speed=(.4, 1.6), up=.25, waver=1.2, rate=60, solid=.75, alpha=.8, colour=((.86, .68, .40), (1, .88, .60))),
    dust=dict(sprite='smoke', go=1, size=(.35, .80), grow=1.9, life=(.5, 1.0), speed=(.6, 1.8), up=.3, waver=.2, spin=60, rate=16, solid=.8, alpha=.42, colour=((.62, .55, .50), (.82, .76, .70))),
    pops=dict(sprite='pop', go=0, size=(.25, .55), grow=1.2, life=(.22, .40), speed=(0, .2), rate=8, solid=.2, alpha=1., colour=((1, .9, .6), (1, 1, 1))),
    bees=dict(sprite='bee', go=2, size=(.12, .20), grow=1., life=(1.0, 2.0), speed=(.4, 1.4), waver=2.0, rate=8, solid=1, alpha=1., colour=((1, .78, .20), (1, .86, .35))),
    moths=dict(sprite='moth', go=2, size=(.18, .32), grow=1., life=(1.1, 2.1), speed=(.3, 1.2), up=.4, waver=1.6, rate=8, solid=1, alpha=1., colour=((.80, .74, 1), (1, .92, .8))),
    birds=dict(sprite='bird', go=2, size=(.24, .42), grow=1., life=(1.1, 2.1), speed=(1.0, 2.4), up=.6, waver=1.0, rate=5, solid=1, alpha=1., colour=((.92, .95, 1), (1, 1, 1))),
    minnows=dict(sprite='fish', go=2, size=(.18, .32), grow=1., life=(.8, 1.5), speed=(.8, 2.0), waver=1.4, rate=7, solid=1, alpha=1., colour=((.5, .8, 1), (1, .75, .4))),
    eyes=dict(sprite='eye', go=2, size=(.22, .42), grow=1., life=(.9, 1.6), speed=(.1, .4), up=.2, waver=.5, rate=5, solid=1, alpha=1., colour=((1, .82, .3), (1, .95, .7))),
    confetti=dict(sprite='confetti', go=2, size=(.09, .18), grow=1., life=(1.0, 1.9), speed=(1.4, 3.2), gravity=.45, waver=.8, spin=300, rate=26, solid=1, alpha=1., colour=((1, .45, .60), (.45, .85, 1))),
    splash=dict(sprite='splash', go=0, size=(.30, .65), grow=1.2, life=(.30, .55), speed=(0, .3), rate=10, solid=.4, alpha=.95, colour=((.65, .90, 1), (1, 1, 1))),
    swirls=dict(sprite='swirl', go=2, size=(.40, .85), grow=1.4, life=(.5, 1.0), speed=(.1, .6), up=.2, spin=280, rate=8, solid=.4, alpha=.85, colour=((.70, .85, 1), (1, 1, 1))),
)
BEATS = dict(arrive=1, show=2, idle=4, attack=8, strike=16, leave=32)


def mote(sheds, kind, joint, at, when='show idle attack strike', during=(0, 1), way=None, cone=None, r=.10, k=1.0, **over):
    """Something that comes off a creature: a kind (MOTES), from a joint at a place, all round or (way: a direction, cone: degrees) one way; k: how much bigger."""
    d = dict(up=0., gravity=0., waver=0., spin=0., stretch=0., local=0, turned=0, most=90); d.update(MOTES[kind]); d.update(over)
    for q in ('size', 'speed'):
        d[q] = tuple(x * k for x in d[q])
    d['up'] *= k ** .5; d.update(kind=kind, joint=joint, at=np.array(at, float), when=sum(BEATS[w] for w in when.split()) if when != 'all' else 63, during=during, way=None if way is None else np.array(way, float), cone=25. if cone is None and way is not None else -1. if cone is None else float(cone), r=r * k); sheds.append(d)


# ------------------------------------------------------------------ figures and heads
class Actor(fighters.Fighter):
    """One of the monsters' people (people.py, fighters.py), with a mouth that opens, and elbows, wrists and knees."""
    jaw, teeth_ = None, True

    def __init__(self, name, look):
        self.held, self.low = {}, []; super().__init__(name, look, 'Biped')

    # -- a mouth
    def muzzle(self, secs, mat, n=10, **kw):
        if not self.jaw:
            return super().muzzle(secs, mat, n, **kw)
        if self.sp in ('Kobold', 'Draconian') or self.sp == 'Lizard' and self.L['reptile'] == 4:      # (their lower jaws are apart already)
            here = len(self.s.v); super().muzzle(secs, mat, n, **kw); self.low += range(here, len(self.s.v)) if mat == 'snout' else []; return
        if mat == 'face' and self.sp in ('Lizard', 'Toad'):         # (all of a piece: the front of it is parted)
            c = next(i for i, q in enumerate(secs) if q[0] <= (-.02 if self.sp == 'Toad' else -.11)); super().muzzle(secs[:c + 1], mat, n, **kw); secs = secs[c:]
        elif mat != 'snout':
            return super().muzzle(secs, mat, n, **kw)
        s, k = self.s, beasts.BEASTS.get(self.sp) or {}; low = .40; q = [list(x[:5]) for x in secs[:-1]] + [list(secs[-1][:5])]; top, bot = [], []
        for z, y, hx, up, dn in q:
            m = y - dn * low; a = [math.radians(x) for x in (-104, -72, -38, 0, 38, 72, 104)]; f = lambda x, h, P=2.4: (abs(x) ** P + abs(h) ** P) ** (-1 / P)
            top.append([(math.sin(t) * f(math.sin(t), math.cos(t)) * hx, max(m, y + math.cos(t) * f(math.sin(t), math.cos(t)) * (up if math.cos(t) > 0 else dn)), z) for t in a])
            w = hx * .96; g = (y - dn) - m; bot.append([(w * x, m + g * h, z + .010) for x, h in ((1, 0), (.86, .56), (.46, .96), (0, 1.06), (-.46, .96), (-.86, .56), (-1, 0))])
        for R, joint in ((top, self.jaw[1]), (bot, self.jaw[0])):
            v = np.array(R, float); r, c = v.shape[:2]; F, M = [], []; here = len(s.v)
            for i in range(r - 1):
                for j in range(c - 1):
                    F.append((i * c + j, i * c + j + 1, (i + 1) * c + j + 1, (i + 1) * c + j)); M.append(mat)
                F.append((i * c + c - 1, i * c, (i + 1) * c, (i + 1) * c + c - 1)); M.append('mouth')
            F.append(tuple(range((r - 1) * c, r * c))); M.append(mat); F.append(tuple(range(c))[::-1]); M.append('mouth'); a = len(s.f); s.mesh(v.reshape(-1, 3), F, mat, bone=joint, **kw)
            for i, m in enumerate(M):
                s.fmat[a + i] = m
            if R is bot:
                self.low += range(here, len(s.v))
        z0, y0, h0 = q[0][0], q[0][1] - q[0][4] * low, q[0][2]; s.blob((0, y0 - .004, z0 + .02), (h0 * .80, .050, .07), 'mouth', n=8, k=3, bone=self.jaw[1])
        zt, yt, ht, _, dt = q[-2]; yt -= dt * low; here = len(s.v); s.blob((0, lerp(y0, yt, .55) - .006, lerp(z0, zt, .55)), (h0 * .46, .018, abs(zt - z0) * .42), 'tongue', n=8, k=3, bone=self.jaw[0]); self.low += range(here, len(s.v))
        if self.teeth_:
            for x in (-1, 1):
                for i, u in enumerate((.98, .74, .50)):
                    zz, yy, hh = lerp(z0, zt, u), lerp(y0, yt, u), lerp(h0, ht, u) * .80; big = .034 if i == 0 else .020; s.spike((x * hh, yy + .008, zz), (x * hh, yy - big, zz - .004), .011 if i == 0 else .008, 'teeth', n=4, steps=1, bone=self.jaw[1]); here = len(s.v); s.spike((x * hh * .92, yy - .008, zz + .012), (x * hh * .92, yy + big * .62, zz + .008), .008, 'teeth', n=4, steps=1, bone=self.jaw[0]); self.low += range(here, len(s.v))

    # -- hands that hold
    def do_arm(self, side, x, item):
        s, L = self.s, self.L; long_ = item in LONG; front = item in FRONT; sh = self.sh
        E, W = (vec(x * (sh + .115), 1.30, .03), vec(x * (sh + .165), 1.15, -.27)) if long_ else (vec(x * (sh + .10), 1.31, 0), vec(x * (sh - .02), 1.27, -.33)) if front else (vec(x * (sh + .115), 1.30, .035), vec(x * (sh + .15), 1.02, -.05))
        s.bone('Arm_E' + side, E, None); s.bone('Arm_W' + side, W, None)
        if item != 'None':
            base = getattr(self, 'item_' + item)

            def made(H, x_):
                a = len(s.v); base(H, x_); self.held[side] = (a, len(s.v))
            self.__dict__['item_' + item] = made
        super().do_arm(side, x, item); self.__dict__.pop('item_' + item, None)

    def limber(self):
        """Its joints, as performance.py wants them."""
        s, old = self.s, dict(self.s.bones); leg_y = .92 * beasts.frame(self.sp, self.L['build'])[0]; ghost = bool(self.L['ghost']); hx = self.hip * .55; robe = self.skirted or ghost; kneel = leg_y * .54; ankle = .10 * leg_y / .92; f = max(.125, self.hip * .62)
        waist = leg_y + .16; new = {'Bob': (None, vec(0, 0, 0)), 'Hips': ('Bob', vec(0, leg_y, 0)), 'Chest': ('Hips', vec(0, waist, 0)), 'Head': ('Chest', old['Head'][1])}
        for k in 'LR':
            new['Arm' + k] = ('Chest', old['Arm' + k][1]); new['Fore' + k] = ('Arm' + k, old['Arm_E' + k][1]); new['Hand' + k] = ('Fore' + k, old['Arm_W' + k][1])
        for k, x in (('L', 1), ('R', -1)):
            if not ghost:
                new['Leg' + k] = ('Hips', vec(x * hx, leg_y, 0)); new['Shin' + k] = ('Leg' + k, vec(x * (hx + f) * .5, kneel, -.035)); new['Foot' + k] = ('Shin' + k, vec(x * f, ankle, .01))
        extra = [b for b in old if b in ('Tail', 'J0', 'J1', 'J2', 'Bend') or b.startswith('Wing')]
        for b in extra:
            p = old[b][0]; new[b] = ('Hips' if b == 'Tail' else 'Chest' if b.startswith('Wing') else p, old[b][1])
        for b, (p, at) in old.items():
            if b.startswith('+'):
                new[b[1:]] = (p, at)
        if self.jaw:
            new['Jaw'] = ('Head', self.hinge)
        inside = {i: 'Jaw' for i in self.low} if self.jaw else {}
        for k, (a, b) in self.held.items():
            for i in range(a, b):
                inside[i] = 'Hand' + k
        for i, ws in enumerate(s.w):
            p, out = np.array(s.v[i]), {}
            if i in inside:
                s.w[i] = [(inside[i], 1.0)]; continue
            for b, w in ws:
                if b in new and not b.startswith('Arm') and b not in ('Hips',):
                    t = {b: 1.0}
                elif b.startswith('Arm'):
                    k = b[-1]; S, E, W = (new[q + k][1] for q in ('Arm', 'Fore', 'Hand')); t = dict(chain([S, E, W], ['Arm' + k, 'Fore' + k, 'Hand' + k], soft=.22)(p))
                elif b == 'Hips':
                    if p[1] >= leg_y or ghost:
                        t = {'Hips': 1.0}
                        if ghost and p[1] < leg_y - .1:
                            q = float(np.clip((leg_y - .1 - p[1]) / .4, 0, 1)); t = {'Tail': q, 'Hips': 1 - q}
                    else:
                        k = float(np.clip((leg_y - p[1]) / (leg_y * .20), 0, 1)); r = float(np.clip(.5 + p[0] / .14, 0, 1)); k *= .5 if self.skirted else 1; t = {'Hips': 1 - k}
                        for q, sd in ((r, 'L'), (1 - r, 'R')):
                            for n, z in across([('Leg' + sd, 9), ('Shin' + sd, -kneel), ('Foot' + sd, -ankle * 1.15)], 0, .07)(np.array([-p[1], 0, 0])) if not self.skirted else [('Leg' + sd, 1.0)]:
                                t[n] = t.get(n, 0) + k * q * z
                elif b == 'Spine':
                    t = {'Chest': 1.0}
                elif b in ('Neck', 'ShoulderL', 'ShoulderR'):
                    t = {'Chest': 1.0}
                else:
                    t = {b[1:] if b.startswith('+') else 'Chest': 1.0}
                for a, q in t.items():
                    out[a] = out.get(a, 0) + q * w
            top_ = sorted(out.items(), key=lambda e: -e[1])[:3]; n = sum(e[1] for e in top_); s.w[i] = [(a, q / n) for a, q in top_ if q > 1e-3]
        if ghost:
            new['Tail'] = ('Hips', vec(0, leg_y - .1, .02))
        s.bones = new; s.about = True; s.size = .88 * {'Tall': 1.08, 'Small': 1.02, 'Elder': .96, 'Hulking': 1.04}.get(self.L['build'], 1.0)
        s.legs = {} if robe else {k: ('Leg' + k, 'Shin' + k, 'Foot' + k) for k in 'LR'}; s.arms = {k: ('Arm' + k, 'Fore' + k, 'Hand' + k) for k in 'LR'}; s.flies = ghost
        s.springs = [([b for b in ('Tail', 'J0', 'J1', 'J2', 'Bend') if b in new], (.10, .22, .002))] if 'Bend' in new else []; return s


def hold(name, front=False, long_=False):
    """A new thing to hold: @hold('Whip') def _(self, H, x)."""
    def keep(fn):
        setattr(Actor, 'item_' + name, fn); [q.append(name) for q, yes in ((FRONT, front), (LONG, long_)) if yes and name not in q]; return fn
    return keep


def mouth_paints(s):
    s.paint('mouth', 'plain', C(.44, .10, .14), brush=.06, edge=0); s.paint('tongue', 'skin', C(.92, .40, .42)); s.paint('teeth', 'plain', C(.98, .95, .84), brush=.06, edge=.2)


def lower_beak(s, since, below):
    """A bird's lower beak goes with its jaw: the points of the parts painted beak that lie under a height of its head."""
    by = {}
    for q, m, p in zip(s.f[since:], s.fmat[since:], s.fpart[since:]):
        if m == 'beak':
            by.setdefault(p, set()).update(q)
    return [i for vs in by.values() if below(np.mean([s.v[i] for i in vs], axis=0)) for i in vs]


# ------------------------------------------------------------------ beasts
class Beast:
    """A creature being made: its sculpt (s), its joints, and what's needed to move them."""

    def __init__(self, name, size=1.0):
        self.s = s = Sculpt(name); s.about = True; s.size = size; s.legs, s.arms, s.springs, s.tips, s.flies = {}, {}, [], {}, False; s.crease = 50; self.a = None; self.marks = {}; self.sheds = []; s.bone('Bob', (0, 0, 0)); mouth_paints(s)

    def __getattr__(self, k):            # (paint, tube, blob... are the sculpt's own)
        return getattr(self.__dict__['s'], k)

    def j(self, name, parent, at):
        self.s.bone(name, at, parent); return name

    def mark(self, name, joint, at):
        """A place the game asks for: 'mouth' (what it breathes or throws comes from there), 'eye' (the middle of its face)."""
        self.marks[name] = (joint, np.array(at, float))

    def shed(self, kind, joint, at, *a, **k):
        """Something that comes off it: see mote()."""
        mote(self.sheds, kind, joint, at, *a, **k); return self

    def at(self, joint):
        """Where a joint is."""
        return np.array(self.s.bones[joint][1], float)

    def held(self, side='R', end='top'):
        """The end of what a figure holds: its highest point (top), its lowest (foot), its foremost (tip), or the middle of it."""
        a, z = self.a.held[side]; V = np.array(self.s.v[a:z], float); k = {'top': V[:, 1].argmax(), 'foot': V[:, 1].argmin(), 'tip': V[:, 2].argmin()}.get(end); return V.mean(0) if k is None else V[k]

    def coat(self, sp, **look):
        """The hide, feathers or scales of an animal, and its head to come: skin, belly, mark, hair, horn, eyes, brows."""
        self.a = Actor(self.s.name + '_', folk(species=sp, hat='None', **look)); self.s.paints.update({k: v for k, v in self.a.s.paints.items() if k not in ('mouth', 'teeth')}); self.a.s = self.s
        for q, c in (('hoof', C(.20, .16, .18)), ('claw', C(.92, .88, .78)), ('dark', C(.10, .08, .10))):
            if q not in self.s.paints:
                self.s.paint(q, 'plain', c, edge=.4)
        if 'belly' in look:                  # (its belly's own paint, as its hide is)
            self.s.paints['belly'] = {**self.s.paints['skin'], 'color': np.array(look['belly'][:3], float)}; [self.s.paints['belly'].pop(k, None) for k in ('color2', 'belly', 'under')]
        return self.a

    def head(self, at, rot=(0, 0, 0), k=1.0, joint='Head', jaw='Jaw', teeth=True, hinge=(0, .16, -.05), eye=True):
        """The coat's own head at a place (the top of its neck), k times a person's (about 50 cm high at 1)."""
        a, s = self.a, self.s; at = np.array(at, float); R = rot if isinstance(rot, np.ndarray) else euler(*rot); k = k / a.hs; M = np.eye(4); M[:3, :3] = R * k; M[:3, 3] = at - R @ a.skull * k + R @ np.array([0, -.12 * k * a.hs, 0]); n0, since = len(s.decals), len(s.f); put = lambda p: M[:3, :3] @ (np.array(p) * a.hs + a.skull) + M[:3, 3]
        bird = a.sp in beasts.BIRDS
        if jaw:
            self.j(jaw, joint, put(hinge if not bird else (0, .215, -.10))); a.jaw = (jaw, joint); a.teeth_ = teeth
        first = len(s.v); a.low = []
        with s.at(M[:3, 3], R, k, bone=joint):
            a.head()
        for i in range(first, len(s.v)):
            s.w[i] = [(joint if b == 'Head' else b, x) for b, x in s.w[i]]
        inv = np.linalg.inv(M); own = s.decals[n0:]; s.decals[n0:] = [(lambda T, names, fn=fn: fn(Seen(T, inv, R), names)) for fn in own]
        if jaw and bird:
            a.low = lower_beak(s, since, lambda c: (inv @ np.append(c, 1))[1] < a.skull[1] + .212 * a.hs)
        if jaw:
            for i in a.low:
                s.w[i] = [(jaw, 1.0)]
        a.jaw = None; e = np.array(a.eye_at)
        if eye:
            self.mark('eye', joint, put((0, e[1] * .8, e[2] * .5))); self.mark('mouth', joint, put((0, .17, -.17 - (beasts.BEASTS.get(a.sp) or dict(len=.2)).get('len', .2))))
        return put

    # -- trunk and neck
    def trunk(self, secs, mat, hips, chest, n=12, power=2.3, soft=.30, extra=()):
        """A body along Z, tail end first: (z, height of its middle, half width, up, down). hips, chest: where those joints are."""
        self.j('Hips', 'Bob', hips); self.j('Chest', 'Hips', chest); mid = (hips[2] + chest[2]) / 2; w = across([('Chest', -9), ('Hips', mid)], 2, soft); along(self.s, secs, mat, n=n, bone=w, power=power); return w

    def neck(self, pts, radii, mat, n=9, flat=(1, 1), head='Head', root='Chest', steps=6, names=('Neck',)):
        """From the chest to the head: pts, the first where it leaves the body, the last where the head sits."""
        P = [np.array(p, float) for p in pts]; k = len(names); at = [curve([(i / (len(P) - 1), p) for i, p in enumerate(P)], .12 + .88 * i / k) for i in range(k)]; up = root
        for q, a in zip(names, at):
            self.j(q, up, a); up = q
        self.j(head, up, P[-1]); w = chain(at + [P[-1]], list(names) + [head], soft=.40, root=root); self.s.tube(bend(P, steps), even(radii), mat, n=n, flat=flat, bone=w); return w

    def tail(self, pts, radii, mat, joints=4, n=7, steps=9, flat=(1, 1), root='Hips', name='Tail', loose=(.10, .20, .003), **kw):
        """A tail that trails after it."""
        P = bend([np.array(p, float) for p in pts], steps); at = [curve([(i / (len(pts) - 1), p) for i, p in enumerate(pts)], i / joints) for i in range(joints)]; names = [name + ('' if i == 0 else str(i + 1)) for i in range(joints)]; up = root
        for q, a in zip(names, at):
            self.j(q, up, a); up = q
        self.s.tube(P, even(radii), mat, n=n, flat=flat, bone=chain(at + [P[-1]], names, soft=.45, root=root), **kw); self.s.tips[names[-1]] = np.array(P[-1]) - at[-1]
        if loose:
            self.s.springs.append((names, loose))
        return P

    def other(self, sp, at, rot, k, joint, jaw, tag='2', **look):
        """Another animal's head on the same body, in colours of its own (its paints get a tag, so that they don't change the first one's)."""
        s = self.s; keep, a = dict(s.paints), self.a; f0, d0 = len(s.f), len(s.decals); self.coat(sp, **look); put = self.head(at, rot, k, joint=joint, jaw=jaw, eye=False); mine = {m for m in s.fmat[f0:]}; T = lambda n: n + '~' + tag
        for i in range(f0, len(s.f)):
            s.fmat[i] = T(s.fmat[i])
        s.paints = {**keep, **{T(n): s.paints[n] for n in mine}}; own = s.decals[d0:]; s.decals[d0:] = [(lambda t, names, fn=fn: fn(t, [n[:-len(tag) - 1] if n.endswith('~' + tag) else '-' + n for n in names] + sorted(set(('eyeball', 'skin', 'face', 'snout', 'mark', 'nose', 'beak', 'hair', 'earin', 'mouth')) - {n[:-len(tag) - 1] for n in names if n.endswith('~' + tag)}))) for fn in own]; self.a = a; return put

    # -- a head made by hand
    def gaze(self, joint, at, r, iris, lid=.75, hide='skin', slit=False, glow=0.0, out=.42, tilt=12):
        """A pair of eyes (at: the left one) under lids of a paint, and the middle of its face marked."""
        self.s.paints['hide'] = self.s.paints[hide]; eyes(self.s, at, r, iris, slit=slit, lid=lid, bone=joint, glow=glow, out=out, tilt=tilt); self.mark('eye', joint, (0, at[1], at[2])); return self

    # -- a whole four-legged one
    def quad(self, H=1.2, L=1.5, G=.34, mat='skin', neck=(.42, .46), nr=(1.0, .80, .66), k=1.0, legs=(.115, .085, .055, .050), foot='paw', r=None, hump=0.0, tuck=.80, tilt=(4, 0, 0), stance=1.0, haunch=True, back=None, head=True, n=12, pad=None, necks=1, digi=1.0, shape=None):
        """Trunk, neck, the coat's own head and four legs. H: how high its back's middle line is; L: how long its trunk; G: half its girth; neck: how far up and out its head is from its
        chest; nr: the neck's thickness at its root, middle and top (of the girth); k: its head (of a person's); legs: how thick, from the top; hump: its shoulders' height over its rump; tuck: how deep its belly."""
        P = [(.60, .02, .28, .30, .30), (.52, .02, .62, .62, .60), (.34, .03, .90, .88, .86), (.10, .0, .92, .86, .92), (-.14, .02, .98, .92, 1.0), (-.36, .05, 1.0, 1.0, 1.02), (-.52, .06, .78, .82, .80), (-.62, .07, .40, .46, .42)] if shape is None else shape
        secs = [(z * L, H + dy * G * 2 + hump * min(1, max(0, .55 - z)), w * G, u * G * 1.02, d * G * (tuck if -.2 < z < .3 else 1)) for z, dy, w, u, d in P]; zf, zb = -.37 * L, .36 * L; self.trunk(secs, mat, (0, H, zb * .8), (0, H + hump * .8, zf * .7), n=n)
        root = np.array([0, H + hump + G * .35, -.50 * L]); top = root + [0, neck[0], -neck[1]]
        if head:
            self.neck([root + [0, -.05, .12], lerp(root, top, .5) + [0, .03, .02], top], [nr[0] * G, nr[1] * G, nr[2] * G], mat, names=('Neck',) if necks == 1 else tuple('Neck' + ('' if i == 0 else str(i + 1)) for i in range(necks))); self.put = self.head(tuple(top + [0, .02, -.02]), tilt, k)
        x = G * .60 * stance; h2 = H + hump * .7; f = [(x, h2 - G * .25, zf), (x * 1.10, H * .50, zf + .05 * H * digi), (x * 1.12, H * .15, zf - .01), (x * 1.12, H * .06, zf - .03)]; q = [(x, H - G * .15, zb), (x * 1.16, H * .56, zb - .12 * H * digi), (x * 1.14, H * .27, zb + .14 * H * digi), (x * 1.14, H * .06, zb + .05 * H)]
        o = back or legs; kw = dict(haunch=((x * 1.02, H - G * .38, zb - .03), (legs[0] * 1.25, G * .80, legs[0] * 1.9))) if haunch else {}
        for side, _ in SIDES:
            self.leg('F', side, f, legs, mat, foot=foot, r=r, pad=pad); self.leg('B', side, q, [o[0] * 1.15, o[1] * 1.05, o[2], o[3]], mat, foot=foot, r=r, pad=pad, **kw)
        self.L, self.H, self.G = L, H, G; return self

    def upright(self, H=1.0, T=.75, G=.34, mat='skin', belly=None, legs=(.13, .10, .06, .055), foot='paw', arms=None, r=None, neck=.12, k=1.0, lean=0.0, hand='paw', stance=1.0, shape=None, armat=None, reach=.62):
        """One that stands on two legs: a barrel of a body H up with legs under it and arms at its sides. T: how tall the barrel; arms: how thick, from the shoulder."""
        self.j('Hips', 'Bob', (0, H, 0)); self.j('Chest', 'Hips', (0, H + T * .35, lean * .3)); P = shape or [(-.18, .55, .52), (-.05, .92, .88), (.18, 1.04, 1.0), (.45, 1.0, .94), (.72, .84, .78), (.92, .56, .52), (1.02, .30, .30)]; w = lambda p, f=across([('Hips', -9), ('Chest', H + T * .34)], 1, T * .4): f(p)
        self.s.loft([((0, H + T * y, lean * max(0, y)), rx * G, rz * G) for y, rx, rz in P], mat, n=12, bone=w); top = np.array([0, H + T * (P[-1][0]), lean * P[-1][0]]); self.neck([top - [0, .10, 0], top + [0, neck * .5, 0], top + [0, neck, -.02]], [P[-2][1] * G, P[-1][1] * G * 1.1, P[-1][1] * G], mat); self.put = self.head(tuple(top + [0, neck, -.02]), (0, 0, 0), k)
        x = G * .55 * stance
        for side, sx in SIDES:
            self.leg('', side, [(x, H - .02, 0), (x * 1.15, H * .55, -.07), (x * 1.18, H * .14, .02), (x * 1.18, H * .06, .0)], legs, mat, foot=foot, r=r, parent='Hips')
            if arms:
                S = np.array([sx * G * .86, H + T * .80, lean * .8]); E = S + [sx * reach * .30, -reach * .42, .03]; W = E + [sx * reach * .06, -reach * .42, -.12]; self.arm(side, S, E, W, arms, armat or mat, hand)
        self.H, self.T, self.G = H, T, G; return self

    def arm(self, side, S, E, W, r, mat, hand='paw', n=8, claw='claw'):
        """An arm of three joints with a fist, a paw or nothing at its end."""
        s, x = self.s, 1 if side == 'L' else -1; a, b, c = 'Arm' + side, 'Fore' + side, 'Hand' + side; self.j(a, 'Chest', S); self.j(b, a, E); self.j(c, b, W); s.arms[side] = (a, b, c); S, E, W = (np.array(q, float) for q in (S, E, W)); d = (W - E) / np.linalg.norm(W - E); tip = W + d * r[-1] * 1.4; w = chain([S, E, W], [a, b, c], soft=.28); s.blob(S, r[0] * 1.12, mat, n=8, k=4, bone=a); s.tube(bend([S, E, W, tip], 7), even(list(r)), mat, n=n, bone=w)
        if hand == 'fist':
            s.blob(tip + d * r[-1] * .6, (r[-1] * 1.55, r[-1] * 1.45, r[-1] * 1.55), mat, n=8, k=4, bone=c); s.blob(tip + [-x * r[-1] * 1.1, 0, -r[-1] * .8], r[-1] * .62, mat, n=6, k=3, bone=c)
        elif hand == 'paw':
            s.blob(tip + d * r[-1] * .5, (r[-1] * 1.45, r[-1] * 1.25, r[-1] * 1.45), mat, n=8, k=4, bone=c)
            for i in (-1, 0, 1):
                q = tip + d * r[-1] * 1.5 + np.array([i * r[-1] * .75, 0, -r[-1] * .35]); s.spike(q, q + d * r[-1] * 1.1 + [0, 0, -r[-1] * .5], r[-1] * .34, claw, n=4, steps=1, bone=c)
        return tip

    # -- limbs
    def leg(self, name, side, pts, radii, mat, foot='paw', r=None, parent=None, n=8, steps=7, toes=3, claw='claw', haunch=None, pad=None, flat=(1, 1)):
        """A leg of three joints. name: F, B (front and back of four) or '' (of two). pts: hip or shoulder, knee, ankle, sole (x given for the left)."""
        s, x = self.s, 1 if side == 'L' else -1; P = [np.array((p[0] * x, p[1], p[2]), float) for p in pts]; g = name + side; a, b, c = 'Leg' + g, 'Shin' + g, 'Foot' + g; self.j(a, parent or ('Chest' if name == 'F' else 'Hips'), P[0]); self.j(b, a, P[1]); self.j(c, b, P[2]); s.legs[g] = (a, b, c); w = chain(P[:3] + [P[3]], [a, b, c], soft=.30)
        s.tube(bend(P, steps), even(radii), mat, n=n, bone=w, flat=flat); r = r or (radii[-1] if np.ndim(radii[-1]) == 0 else radii[-1][1]) * 1.25; e = P[3]
        if haunch:
            (hx, hy, hz), (rx, ry, rz) = haunch[0], haunch[1]; s.blob((hx * x, hy, hz), (rx, ry, rz), mat, n=9, k=5, bone=chain(P[:3], [a, b], soft=.3), rot=haunch[2] if len(haunch) > 2 else (0, 0, 0))
        if foot == 'paw':
            paw(s, (e[0], r * .52, e[2] - r * .45), r, c, pad or mat, claw=claw, n=toes)
        elif foot == 'hoof':
            s.loft([((e[0], 0, e[2] - r * .22), r * 1.12, r * 1.25), ((e[0], r * .5, e[2] - r * .08), r * 1.0, r * 1.08), ((e[0], r * 1.15, e[2]), r * .82, r * .86)], pad or 'hoof', n=8, bone=c); s.box((e[0], r * .34, e[2] - r * 1.32), (r * .14, r * .72, r * .30), 'dark' if 'dark' in s.paints else pad or 'hoof', bone=c)
        elif foot == 'talon':
            for q in range(4):
                t = math.radians((-34, 0, 34, 180)[q]); d = vec(math.sin(t), 0, -math.cos(t)); L = r * (3.0 if q < 3 else 2.0); s.tube([e + [0, r * .5, 0], e + d * L * .55 + [0, r * .72, 0], e + d * L + [0, r * .20, 0]], [r * .55, r * .48, r * .30], pad or mat, n=5, bone=c); s.spike(e + d * L * .96 + [0, r * .25, 0], e + d * L * 1.38 + [0, r * .02, 0], r * .28, claw, n=4, steps=1, bone=c, curl=(0, r * .16, 0))
        elif foot == 'pad':
            s.blob((e[0], r * .55, e[2] - r * .35), (r * 1.1, r * .62, r * 1.5), pad or mat, n=9, k=4, bone=c, shape=lambda p: np.array([p[0], max(p[1], -r * .52), p[2]]))
        return P

    def four(self, front, back, fr, br, mat, **kw):
        """All four legs, from the left ones."""
        both = {k: v for k, v in kw.items() if k not in ('front', 'back')}
        for side, _ in SIDES:
            self.leg('F', side, front, fr, mat, **{**both, **kw.get('front', {})}); self.leg('B', side, back, br, mat, **{**both, **kw.get('back', {})})

    # -- wings
    def bones_of_wing(self, side, pts, parent='Chest', name='Wing'):
        x = 1 if side == 'L' else -1; up = parent; out = []
        for i, p in enumerate(pts):
            out.append(self.j(name + ('' if i == 0 else str(i + 1)) + side, up, (p[0] * x, p[1], p[2]))); up = out[-1]
        return out

    def feathered(self, side, root, span, chord, mats, rows=(9, 8), rise=.10, sweep=.12, arm=.05, parent='Chest', name='Wing', tips=None, tilt=8, thick=.016, first=1.0):
        """A bird's wing, spread flat: three joints out along it, long feathers behind and at the end, shorter ones over their roots. mats: (arm, long, short)."""
        s, x = self.s, 1 if side == 'L' else -1; root = np.array(root, float); J = [root, root + [span * .30, rise * span * .9, -sweep * span * .25], root + [span * .62, rise * span, sweep * span * .1]]; J = [np.array(p) for p in J]; end = root + [span * .80, rise * span * .7, sweep * span * .5]; names = self.bones_of_wing(side, J, parent, name); X = lambda p: np.array([p[0] * x, p[1], p[2]])
        w = chain([X(p) for p in J] + [X(end)], names, soft=.35, root=parent); s.tube([X(p) for p in bend(J + [end], 6)], [arm * 1.3, arm * 1.25, arm * 1.05, arm * .9, arm * .75, arm * .6, arm * .35], mats[0], n=7, bone=w); path = lambda u: curve([(0, J[0]), (.36, J[1]), (.76, J[2]), (1, end)], u)
        for row, (cnt, mat, k, lift) in enumerate(((rows[0], mats[1], 1.0, 0.0), (rows[1], mats[2], .50, arm * .55))):
            for i in range(cnt):
                u = (i + .4) / cnt; p = path(u) + [0, lift, 0]; fan = math.radians(lerp(4, 78, max(0, (u - .45) / .55) ** 1.25) * (1 if row == 0 else .82)); L = chord * k * (lerp(.86, 1.0, u) if u < .6 else lerp(1.0, 1.34 * first, (u - .6) / .4)); wd = chord * (.155 if row == 0 else .165) * (span * 1.05 / cnt / .1) ** .35; d = vec(math.sin(fan), -.05 - .05 * u, math.cos(fan)); d /= np.linalg.norm(d); q = vec(math.cos(fan), 0, -math.sin(fan)); up = np.cross(d, q) * -1; up = up if up[1] > 0 else -up; Rm = np.stack([X(q), X(d), X(up)], 1)
                if np.linalg.det(Rm) < 0:
                    Rm[:, 0] *= -1
                j = names[0] if u < .30 else names[1] if u < .68 else names[2]; s.slab([(-wd * .55, -.02), (wd * .55, -.02), (wd * .72, L * .55), (wd * .42, L * .90), (0, L), (-wd * .52, L * .84), (-wd * .70, L * .5)], thick, mat if not isinstance(mat, (list, tuple)) else mat[i % len(mat)], c=X(p) - Rm[:, 1] * .02, rot=Rm, bulge=thick * .3, bone=j)
        return names

    def skinned(self, side, root, span, drop, mats, rise=.30, back=.25, fingers=4, r=.05, parent='Chest', name='Wing', ragged=0.0, claw='claw', lift=.0):
        """A bat's or a dragon's wing: arm, wrist with its claw, fingers fanned out behind it, skin hung between them. mats: (bone, skin)."""
        s, x = self.s, 1 if side == 'L' else -1; root = np.array(root, float); el, wr = root + [span * .24, rise * .55, back * .25], root + [span * .46, rise, -.02 * span]; tips = [root + np.array([span * lerp(1.0, .40, (i / (fingers - 1)) ** .9), lerp(rise * .62 + lift, -drop, (i / (fingers - 1)) ** 1.25), lerp(.02, back, i / (fingers - 1))]) for i in range(fingers)]; end = root + [span * .73, rise * .8, 0]
        names = self.bones_of_wing(side, [root, wr, end], parent, name); X = lambda p: np.array([p[0] * x, p[1], p[2]]); w = sideways(side, [(names[0], 0), (names[1], root[0] + span * .46), (names[2], root[0] + span * .73)], span * .16)
        s.tube([X(p) for p in bend([root, el, wr], 4)], [r * 1.5, r * 1.2, r * 1.0, r * .95, r * .85], mats[0], n=7, bone=w); s.spike(X(wr), X(wr + [.03 * span, .17 * span ** .5, -.05]), r * .62, claw, n=5, bone=w, curl=(0, 0, .02))
        for t in tips:
            s.tube([X(p) for p in bend([wr, (wr + t) / 2 + [span * .03, span * .05, 0], t], 4)], [r * .75, r * .58, r * .46, r * .32, .004], mats[0], n=5, bone=w)
        ends = tips + [root + [.02, -drop * .55, back * .9]]
        for i, (a, b) in enumerate(zip(ends[:-1], ends[1:])):
            nu, nv = 4, 3; V, last = [], i == fingers - 1
            for iu in range(nu + 1):
                u = iu / nu; hub = wr if i < fingers - 1 else lerp(wr, root, u * .96); rim = lerp(a, b, u); rim = lerp(rim, wr if i < fingers - 1 else root, (.17 + ragged * (iu % 2)) * math.sin(u * math.pi))
                for iv in range(nv + 1):
                    v = iv / nv; ma = (wr + a) / 2 + [span * .03, span * .05, 0]; mb = (wr + b) / 2 + [span * .03, span * .05, 0] if i < fingers - 1 else (root + b) / 2; bow = lerp(ma - (wr + a) / 2, mb - ((wr if i < fingers - 1 else root) + b) / 2, u) * 4 * v * (1 - v); V.append(X(lerp(hub, rim, v) + bow + np.array([0, 0, .03 * span * math.sin(u * math.pi) * v])))
            V = np.array(V); m = nv + 1; F, st = [], []
            for iu in range(nu):
                for iv in range(nv):
                    q = [iu * m + iv, iu * m + iv + 1, (iu + 1) * m + iv + 1, (iu + 1) * m + iv]; F.append(tuple(q)); st.append([(iu / nu, iv / nv), (iu / nu, (iv + 1) / nv), ((iu + 1) / nu, (iv + 1) / nv), ((iu + 1) / nu, iv / nv)])
            c = np.cross(V[m] - V[0], V[nv] - V[0]); c = c / (np.linalg.norm(c) + 1e-9) * .006; k = len(V); both = np.concatenate([V + c, V - c]); F2 = [tuple(j + k for j in f[::-1]) for f in F]; rimE = [(iu * m + nv, (iu + 1) * m + nv, (iu + 1) * m + nv + k, iu * m + nv + k) for iu in range(nu)]; s.mesh(both, F + F2 + rimE, mats[1], st=st + [q[::-1] for q in st] + [[(.5, 1)] * 4] * nu, bone=w)
        return names

    def spikes(self, pts, h, r, mat, bone, n=4, lean=.6, flat=(.45, 1), every=1):
        """A crest along a line of points."""
        P = [np.array(p, float) for p in pts]
        for i in range(0, len(P) - 1, every):
            d = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; d = d / (np.linalg.norm(d) + 1e-9); up = np.array([0, 1, 0]) - d * d[1]; up = up / (np.linalg.norm(up) + 1e-9); hh = h(i / (len(P) - 1)) if callable(h) else h; self.s.spike(P[i] - up * hh * .12, P[i] + up * hh + d * hh * lean, r * (hh / (h(.5) if callable(h) else h)) ** .5, mat, n=n, steps=1, flat=flat, bone=bone if not callable(bone) else bone(P[i]))


# ------------------------------------------------------------------ figures
def figure(name, size=1.0, jaw=True, teeth=True, more=None, **look):
    """One of the world's people in costume, ready to act. more(actor): anything added before its joints are named (joints called '+Name' are kept)."""
    a = Actor(name, folk(**look)); mouth_paints(a.s); bird = a.sp in beasts.BIRDS
    if jaw:
        a.jaw, a.teeth_ = ('Head', 'Head'), teeth        # (named apart once the figure has its build)

    def head():
        first = len(a.s.f); type(a).head(a)
        if a.jaw and bird:
            a.low = lower_beak(a.s, first, lambda c: c[1] < a.skull[1] + .212 * a.hs)
    a.head = head; build = beasts.refigure

    def then(person):
        if more:
            more(person)
        return build(person)
    beasts.refigure = then
    try:
        a.build()
    finally:
        beasts.refigure = build
    if not a.low:
        a.jaw = None
    a.hinge = a.skull + vec(0, .215 if bird else .16, -.10 if bird else -.05) * a.hs
    eye = a.skull + np.array([0, .30, -.10]) * a.hs; mouth = a.skull + np.array([0, .17, -.17 - (beasts.BEASTS.get(a.sp) or dict(len=.2)).get('len', .2)]) * a.hs; s = a.limber(); s.size *= size; b = Beast.__new__(Beast); b.__dict__.update(s=s, a=a, marks={}, sheds=[]); s.tips = getattr(s, 'tips', {}); b.mark('eye', 'Head', eye); b.mark('mouth', 'Head', mouth); return b


def snug(s, free=(), reach=.17, sink=.010, most=.50, say=None):
    """Nothing a creature or a stage is made of hangs off it by a hair's breadth: whatever small thing came out a little way off the rest is moved up
    against it (a button, a horn, a spot on its side). free: joints (by the start of their names) whose things are meant to be apart: what it juggles,
    what circles it. Returns what's still apart: (what, where, how far, whether it's inside something)."""
    from scipy.spatial import cKDTree
    from psxkit import rig
    V = np.array(s.v, float); T, piece, F = rig.pieces_of(s); n = int(piece.max()) + 1; rng = np.random.default_rng(3); mine, S, own = [], [], []

    def samples(P, step=.012):
        A, e, g = P[:, 0], P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; k = np.clip((np.linalg.norm(np.cross(e, g), axis=1) / 2 / step ** 2).astype(int) + 3, 3, 3000); i = np.repeat(np.arange(len(P)), k); u = rng.random((len(i), 2)); over = u.sum(1) > 1; u[over] = 1 - u[over]; return np.concatenate([A[i] + e[i] * u[:, :1] + g[i] * u[:, 1:], P.reshape(-1, 3)])

    def inside(q, P):                   # (how much of the sky round q the faces P shut out)
        a, b, c = P[:, 0] - q, P[:, 1] - q, P[:, 2] - q; la, lb, lc = (np.linalg.norm(x, axis=1) for x in (a, b, c)); return abs(np.sum(2 * np.arctan2(np.einsum('ij,ij->i', a, np.cross(b, c)), la * lb * lc + (a * b).sum(1) * lc + (b * c).sum(1) * la + (c * a).sum(1) * lb))) / (4 * math.pi) > .5
    for k in range(n):
        fs = np.unique(F[piece == k]); vs = np.unique(np.concatenate([np.array(s.f[f], int) for f in fs])); mine.append(vs); S.append(samples(V[T[piece == k]])); bs = {b for v in vs[:40] for b, w in s.w[v] if w > .3}; own.append((bs, sorted({s.fmat[f] for f in fs})))
    root = list(range(n))

    def top(a):
        while root[a] != a:
            a = root[a]
        return a
    lo = [x.min(0) for x in S]; hi = [x.max(0) for x in S]; trees = [cKDTree(x) for x in S]
    for a in range(n):
        for c in range(a + 1, n):
            if top(a) != top(c) and not (np.any(lo[a] > hi[c] + .01) or np.any(lo[c] > hi[a] + .01)):
                q, t = (a, c) if len(S[a]) < len(S[c]) else (c, a)
                if trees[t].query(S[q])[0].min() < .0085:
                    root[top(a)] = top(c)
    done, left = set(), []
    while True:
        R = np.array([top(k) for k in range(n)]); groups = sorted(set(R), key=lambda r: -sum(len(S[k]) for k in range(n) if R[k] == r)); apart = [r for r in groups[1:] if r not in done]
        if not apart:
            break
        r = apart[-1]; ks = [k for k in range(n) if R[k] == r]; rest = [k for k in range(n) if R[k] != r]; P = np.concatenate([S[k] for k in ks]); Q = np.concatenate([S[k] for k in rest]); d, i = cKDTree(Q).query(P); j = int(d.argmin()); far = float(d[j]); done.add(r); what = '/'.join(sorted({m for k in ks for m in own[k][1]}))[:44]; big = float(np.ptp(P, axis=0).max())
        if any(b.startswith(f) for k in ks for b in own[k][0] for f in free) or P[:, 1].min() < .035:
            continue
        within = inside(P.mean(0), V[T[np.isin(piece, rest)]])
        if within or far > reach or big > most:
            left.append((what, np.round(P.mean(0), 2).tolist(), round(far * 100, 1), round(big * 100), within)); continue
        step = (Q[i[j]] - P[j]); step = step * (1 + sink / max(far, 1e-6)); vs = np.unique(np.concatenate([mine[k] for k in ks])); V[vs] += step
        for v in vs:
            s.v[v] = type(s.v[v])(V[v]) if not isinstance(s.v[v], np.ndarray) else V[v].copy()
        for k in ks:
            S[k] = S[k] + step; trees[k] = cKDTree(S[k])
        near = int(np.searchsorted(np.cumsum([len(S[k]) for k in rest]), i[j], side='right')); root[top(r)] = top(rest[near]); done.discard(top(rest[near]))
        if say:
            say('%s at %s: %.1f cm in' % (what, np.round(P.mean(0), 2).tolist(), far * 100))
    return left


def finished(b):
    """The joints of a finished creature in the game's own space, and its performer."""
    s = b.s; f = np.array([-1., 1., -1.]) * s.size; bones = {j: (p, np.array(q) * f) for j, (p, q) in s.bones.items()}; m = pf.Moves(bones, legs=s.legs, arms=s.arms, springs=s.springs, flies=s.flies, tips={k: np.array(v) * f for k, v in s.tips.items()}, root='Hips' if 'Hips' in bones else 'Bob'); m.size = s.size; m.marks = {k: (j, np.array(p) * f) for k, (j, p) in b.marks.items()}; m.sheds = [{**d, 'at': d['at'] * f, 'way': None if d['way'] is None else d['way'] * np.sign(f)} for d in b.sheds]; return m
