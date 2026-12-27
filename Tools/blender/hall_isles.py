"""What stands out in the middle of Starfall Castle's floors, a room's own and nobody else's, two or three metres across (family Hall): lay_starfall_props.py, ISLES, says where."""
import math

import numpy as np

from fine import *
from hall_books import READ
from hall_elements import FORGE
from hall_games import PLAYS
from hall_garden3 import along
from hall_inn import INN
from hall_kit import *
from hall_life import GROW
from hall_market import FAIR
from hall_music import fiddle
from hall_ones4 import dome
from hall_rows import FERN
from hall_spirits import EVEN, TOMB
from hall_tree import TREE, twigs
from hall_upper import ARTS, CATS, DOZE
from hall_yard import spread_
from props import prop


def sitter(s, at, r, coat, belly='muz', ears='round', name='A', face=0, parent=None, sleepy=0.0, iris='#6a3a1a', arms=True, legs_=True, bone=None, **kw):
    """Somebody sitting down, at = the floor under them, r = half as wide as they are: their belly, their feet out in front of them, and a head that looks round at you."""
    with s.at(at, (0, face, 0), bone=bone):
        b = s.joint(name, (0, 0, 0), parent); breathe(s, b, 3.6 + .13 * len(name), .035); ball(s, (0, r * 1.02, -r * .08), (r * .98, r * 1.06, r * .92), coat, n=12, k=7, bone=b); ball(s, (0, r * .92, r * .26), (r * .70, r * .80, r * .66), belly, n=10, k=6, bone=b)
        for q in (-1, 1):
            if legs_:
                ball(s, (q * r * .70, r * .30, r * .70), (r * .34, r * .30, r * .62), coat, n=9, k=5, bone=b); ball(s, (q * r * .72, r * .34, r * 1.26), (r * .24, r * .26, r * .10), belly, n=8, k=4, bone=b)
            if arms:
                s.tube(bend([(q * r * .70, r * 1.60, 0), (q * r * 1.08, r * 1.15, r * .42), (q * r * .60, r * .94, r * .90)], 5), [(0, r * .30), (1, r * .22)], coat, n=7, crease=80, bone=b)
        h = head(s, (0, r * 1.80, r * .02), r * .80, coat, muzzle=belly, ears=ears, iris=iris, parent=name, name=name + 'Head', sleepy=sleepy, **kw)
    return b, h


def lantern_(s, at, r=.10, bone=None, name='Lant'):
    """A lantern standing on something."""
    p = np.array(at, float); turned(s, [(r * 1.25, 0), (r * 1.3, r * .2), (r * .9, r * .3)], 'gold', p, n=9, bone=bone, cap0=True); ball(s, p + [0, r * 1.25, 0], (r * .80, r * 1.05, r * .80), 'glow', n=9, k=5, bone=bone); [s.tube([p + [math.cos(a) * r, r * .2, math.sin(a) * r], p + [math.cos(a) * r, r * 2.4, math.sin(a) * r]], r * .09, 'gold', n=4, bone=bone) for a in (.4, 1.97, 3.54, 5.11)]; turned(s, [(r * 1.2, r * 2.35), (r * .5, r * 2.95), (r * .14, r * 3.2)], 'gold', p, n=9, bone=bone, cap0=True); s.ringtube(p + [0, r * 3.45, 0], r * .34, r * .08, 'gold', n=9, k=4, bone=bone); lit(s, tuple(p + [0, r * 1.3, 0]), r * 13, bone, .42)


# ------------------------------------------------------------------ the sleepover
@prop('Hall', solid=.6, dens=36)
def MidnightFeast(s):
    """A midnight feast, 2.7 m across: three bears in nightcaps round a cake, as quiet as they can manage."""
    DOZE.on(s); C3 = ('#c08a5a', '#8a9ac8', '#e8b0b8'); [fur(s, 'fur%d' % k, c) for k, c in enumerate(C3)]; s.paint('muz', 'velvet', C('#fff0dc')); s.paint('cake', 'plain', C('#f8d8b0'), brush=.1); s.paint('ice', 'glaze', C('#ff9ac0')); s.paint('pop', 'plain', C('#fff4d0'), brush=.2); s.paint('capx', 'velvet', C('#5a6ad0'), motif='stripes', motif_size=.10, motif_color='#ffffff'); s.paint('bowl', 'glaze', C('#6ab8e0'))
    spread_(s, 2.5, 2.3, '#7a8ae0', '#c8d2ff', 'stars', name='rugm')
    for k, a in enumerate((205, 330, 85)):
        t = math.radians(a); d = np.array([math.sin(t), 0, math.cos(t)]); n = 'Bear%d' % k; b, h = sitter(s, d * .96, (.27, .24, .25)[k], 'fur%d' % k, ears='round', name=n, face=a + 180, sleepy=(.1, 0, .5)[k]); r = (.27, .24, .25)[k]
        with s.at(d * .96, (0, a + 180, 0), bone=h):          # a nightcap, its end over one ear
            s.tube([(0, r * 2.98, -r * .02), (r * .10, r * 3.34, -r * .10), (r * .55, r * 3.62, -r * .10), (r * 1.02, r * 3.40, 0), (r * 1.12, r * 3.02, r * .06)], [(0, r * .74), (.3, r * .52), (.6, r * .30), (1, r * .10)], 'capx', n=9, crease=80); s.ringtube((0, r * 2.98, -r * .02), r * .74, r * .13, 'white', n=12, k=5, rot=(90, 0, 0)); ball(s, (r * 1.13, r * 2.96, r * .06), r * .17, 'white', n=7, k=5)
    c = np.array([-.10, .012, -.02]); turned(s, [(.30, 0), (.32, .02), (.28, .03)], 'white', c, n=16, cap0=True); turned(s, [(.245, .025), (.245, .17), (0, .17)], 'cake', c, n=16, cap0=True); turned(s, [(.252, .10), (.258, .175), (.20, .195), (0, .20)], 'ice', c, n=16, cap0=True); turned(s, [(.15, .19), (.15, .29), (.14, .31), (0, .315)], 'cake', c, n=13, cap0=True); turned(s, [(.157, .25), (.16, .305), (.10, .328), (0, .33)], 'ice', c, n=13, cap0=True); [candle(s, c + [math.cos(a) * .08, .322, math.sin(a) * .08], .09, .010, halo=.45) for a in (.4, 2.5, 4.6)]; [ball(s, c + [math.cos(a) * .20, .205, math.sin(a) * .20], .026, 'red', n=6, k=4) for a in np.linspace(0, TAU, 9)[:-1]]
    b = np.array([.42, .012, .34]); turned(s, [(.10, 0), (.17, .12), (.185, .135), (.16, .13), (.10, .03), (0, .03)], 'bowl', b, n=13, cap0=True); r = np.random.default_rng(4); [ball(s, b + [r.uniform(-.10, .10), .12 + .05 * r.random(), r.uniform(-.10, .10)], .036, 'pop', n=5, k=3) for _ in range(15)]; ball(s, b + [0, .10, 0], (.14, .05, .14), 'pop', n=9, k=4)
    for x, z, m in ((-.52, .38, 'cloth'), (.44, -.40, 'accent'), (.02, .62, 'cloth2')):          # cocoa
        p = np.array([x, .012, z]); turned(s, [(.052, 0), (.060, .10), (.052, .10), (.048, .085), (0, .085)], m, p, n=9, cap0=True); s.ringtube(p + [.068, .055, 0], .030, .009, m, n=8, k=4); s.fx('steam', tuple(p + [0, .12, 0]), n=2, size=.08, rise=.2)
    lantern_(s, (.62, .012, -.08), .085); s.fx('halo', (0, .5, 0), size=2.8, alpha=.34, colour='#ffd8a0'); s.fx('zzz', tuple(np.array([math.sin(math.radians(85)) * .96, .95, math.cos(math.radians(85)) * .96])), 'Bear2Head', n=2, size=.10); s.fx('crumbs', (-.1, .4, 0), n=3, spread=.2, rise=.12)


@prop('Hall', solid=.7, dens=32)
def MoonCradle(s):
    """A moon to sleep in, 3 m from horn to horn, that rocks on its back with a star for a sail. The bear in it hasn't heard a word anybody's said."""
    DOZE.on(s); fur(s, 'fur0', '#b8845a'); s.paint('muz', 'velvet', C('#ffe8cc')); s.paint('moonm', 'velvet', C('#ffe49a')); s.paint('sailm', 'velvet', C('#fff8e8')); s.paint('starm', 'velvet', C('#ffd060')); s.paint('sheetm', 'velvet', C('#ffffff')); R = 1.62
    m = s.joint('Moon', (0, R, 0)); s.move(m, 5.4, None, rz=[0, 4.5, 0, -4.5]); a = np.radians(np.linspace(199, 341, 15)); O = [(math.cos(t) * R, R + math.sin(t) * R) for t in a]; e = O[-1]; cy = 2.42; R2 = math.hypot(e[0], cy - e[1]); a2 = math.degrees(math.atan2(e[1] - cy, e[0])); I = [(math.cos(t) * R2, cy + math.sin(t) * R2) for t in np.radians(np.linspace(a2, -180 - a2, 15))][1:-1]
    layers(s, O + I, [(.05, -.52), (.0, -.46), (0, .46), (.05, .52)], 'moonm', bone=m, crease=50)
    with s.at((0, 0, 0), bone=m):
        [s.stamp('star', (x, y, .52), .22, '#e8b84a', only='moonm', turn=x * 40) for x, y in ((-1.12, .52), (-.62, .22), (.0, .17), (.62, .22), (1.10, .50))]
    yb = cy - R2
    with s.at((0, 0, 0), bone=m):
        pillow(s, (-.72, yb + .24, 0), (.52, .20, .78), 'cloth2', (0, 0, -24), pipe='trim')
    b = s.joint('Sleeper', (.0, yb + .10, 0), 'Moon'); breathe(s, b, 4.4, .07); ball(s, (.06, yb + .24, 0), (.52, .25, .36), 'cloth', n=14, k=7, bone=b); s.sheet(lambda u, v: np.array([-.32 + 1.24 * u, yb + .10 + .40 * math.sin(math.pi * min(1, .20 + .62 * u)) * (1 - (2 * v - 1) ** 2 * .72) + .22 * max(0, u - .55), (v - .5) * 1.16]), 9, 8, .035, 'cloth', edge='trim', bone=b, crease=80)
    h = head(s, (-.50, yb + .34, .04), .245, 'fur0', muzzle='muz', ears='round', parent='Sleeper', name='Head', sleepy=.95, face=74); [s.tube(bend([(-.30, yb + .40, q * .26), (-.10, yb + .52, q * .24), (.02, yb + .48, q * .12)], 4), [(0, .09), (1, .075)], 'fur0', n=7, crease=80, bone=b) for q in (-1, 1)]; [(s.tube([(.60, yb + .30, q * .15), (.98, yb + .43, q * .17)], .085, 'fur0', n=7, bone=m), ball(s, (.98, yb + .50, q * .17), (.075, .13, .095), 'fur0', n=9, k=5, bone=m)) for q in (-1, 1)]; [ball(s, (1.045, yb + .49, q * .17), (.02, .07, .055), 'muz', n=7, k=4, bone=m) for q in (-1, 1)]
    s.tube([(.30, yb + .02, -.40), (.30, 2.62, -.40)], [.045, .030], 'woody', n=7, bone=m); s.tube([(-.42, 2.36, -.40), (1.02, 2.36, -.40)], .026, 'woodx', n=6, bone=m); layers(s, [(.30 + x, 1.62 + y) for x, y in sized(star(1, .52), .72)], [(.03, -.345), (0, -.33), (0, -.30), (.03, -.285)], 'sailm', bone=m, crown=.09, sink=-.09); [s.tube([(x, 2.36, -.40), (x2, y2, -.33)], .010, 'rope', n=3, bone=m) for x, x2, y2 in ((-.36, -.32, 1.86), (.96, .92, 1.86), (.30, .30, 2.30))]; ball(s, (.30, 2.66, -.40), .07, 'gold', n=8, k=5, bone=m)
    e = np.array([-O[-1][0], O[-1][1]]); l = s.joint('Lamp', (e[0] + .06, e[1], 0), 'Moon'); s.move(l, 2.7, None, rz=[0, 10, 0, -10]); s.tube([(e[0] + .06, e[1] + .03, 0), (e[0] - .02, e[1] - .20, 0)], .010, 'gold', n=4, bone=l); ball(s, (e[0] - .02, e[1] - .28, 0), (.075, .095, .075), 'glow', n=9, k=5, bone=l); lit(s, (e[0] - .02, e[1] - .28, 0), 1.3, l, .42); s.fx('zzz', (-.55, yb + .95, .1), 'Head', n=3, size=.14, rise=.8); s.fx('stars', (.3, 1.8, -.3), n=4, spread=.7, rise=.6)


@prop('Hall', solid=True, dens=30)
def StoryTent(s):
    """A tent to tell stories in, 2.7 m across and 2.5 high, its way in at +z: striped, lit up from the inside, and full of cushions."""
    DOZE.on(s); s.paint('ta', 'velvet', C('#6a7ae0')); s.paint('tb', 'velvet', C('#fff4dc')); s.paint('inn', 'velvet', C('#ffe0b0')); N = 12; A = lambda k: TAU * (k - .5) / N + math.pi / 2; prof = ((1.30, 0), (1.26, .92), (.62, 1.72), (.06, 2.32)); b = s.joint('Cloth', (0, 1.2, 0)); s.move(b, 4.6, None, big=[1, 1.010, 1, .994])
    for k in range(N):
        a0, a1 = A(k), A(k + 1); m = 'ta' if k % 2 else 'tb'
        for j, ((r0, y0), (r1, y1)) in enumerate(zip(prof, prof[1:])):
            if k == 0 and j == 0:
                continue
            sag = .05 if j == 1 else 0; P = [(math.cos(a0) * r0, y0, math.sin(a0) * r0), (math.cos(a1) * r0, y0, math.sin(a1) * r0), (math.cos(a1) * r1, y1, math.sin(a1) * r1), (math.cos(a0) * r1, y1, math.sin(a0) * r1)]; f = [(0, 1, 2, 3)]; s.mesh(P, [q[::-1] for q in f], m, orient=False, crease=30, bone=b); s.mesh([np.array(p) * [.985, 1, .985] - [0, .012, 0] for p in P], f, 'inn', orient=False, crease=30, bone=b)
        s.tube([(math.cos(a0) * r, y, math.sin(a0) * r) for r, y in prof], .020, 'trim', n=4, bone=b); layers(s, [(-.30, 0), (.30, 0), (.20, -.13), (.0, -.20), (-.20, -.13)], [(0, -.006), (0, .010)], 'cloth2' if k % 2 else 'accent', (math.cos((a0 + a1) / 2) * 1.235, .945, math.sin((a0 + a1) / 2) * 1.235), (-6, 90 - math.degrees((a0 + a1) / 2), 0), bone=b)
    for q in (-1, 1):                                    # the flaps, tied back
        s.tube([(q * .33, .92, 1.24), (q * .40, .50, 1.27), (q * .46, .02, 1.30)], [(0, .055), (.5, .10), (1, .13)], 'tb', n=7, flat=(1, .5), crease=80, bone=b); s.ringtube((q * .40, .50, 1.27), .098, .022, 'gold', n=9, k=4, rot=(90, 0, 0), bone=b); s.tube([(math.cos(A(3 if q < 0 else 10)) * 1.26, .90, math.sin(A(3 if q < 0 else 10)) * 1.26), (math.copysign(1.62, math.cos(A(3 if q < 0 else 10))), .03, math.sin(A(3 if q < 0 else 10)) * 1.3)], .010, 'rope', n=3)
    ball(s, (0, 2.36, 0), .085, 'gold', n=8, k=5, bone=b); s.tube([(0, 2.36, 0), (0, 2.68, 0)], .014, 'gold', n=4, bone=b); layers(s, sized(crescent_o(), .16), [(0, -.012), (0, .012)], 'glow', (0, 2.78, 0), (0, 0, -20), bone=b); s.rings([[(math.cos(a) * r, .014, math.sin(a) * r) for a in np.linspace(0, TAU, 17)[:-1]] for r in (1.22, .02)], 'cloth', cap0=False, cap1=False); [pillow(s, (x, .10, z), (.58, .20, .54), m, (0, y, 0), pipe='trim') for x, z, y, m in ((-.58, -.42, 30, 'cloth2'), (.52, -.50, -24, 'accent'), (-.62, .30, 80, 'cloth'), (.66, .22, -70, 'cloth2'), (0, -.86, 4, 'cloth'))]
    s.tube([(0, .01, 0), (0, 2.34, 0)], .030, 'woody', n=6); l = s.joint('Lamp', (0, 2.0, .10)); s.move(l, 4.0, None, rz=[0, 5, 0, -5]); s.tube([(0, 2.02, .0), (0, 2.0, .10)], .010, 'gold', n=4); s.tube([(0, 2.0, .10), (0, 1.76, .10)], .008, 'gold', n=3, bone=l); ball(s, (0, 1.64, .10), (.11, .135, .11), 'glow', n=10, k=6, bone=l); turned(s, [(.12, 1.72), (.05, 1.80), (.012, 1.82)], 'gold', (0, 0, .10), n=9, bone=l, cap0=True); lit(s, (0, 1.64, .10), 2.4, l, .5); s.fx('halo', (0, 1.1, .2), size=2.6, alpha=.42, colour='#ffd8a0'); s.fx('moths', (0, 1.7, .1), n=2, spread=.4, rise=.2)


def crescent_o(n=10):
    a = np.linspace(-2.0, 2.0, n); return [(-math.cos(t), math.sin(t)) for t in a] + [(-math.cos(t) * .78 + .42, math.sin(t) * .92) for t in a[::-1]][1:-1]


# ------------------------------------------------------------------ the market
@prop('Hall', solid=.8, dens=36)
def KittenTower(s):
    """Cushions in three tiers, 2.2 across and 2.3 high, and kittens. None of them's for sale; they've been told so, and so have you."""
    CATS.on(s); K = ('#f0a04a', '#8a8aa0', '#fff0dc', '#5a4a5a', '#d8b088'); [fur(s, 'k%d' % k, c) for k, c in enumerate(K)]; s.paint('muz', 'velvet', C('#fff4e4'))
    for r, y, h, m, m2 in ((1.05, .06, .34, 'cloth', 'trim'), (.72, .74, .28, 'cloth2', 'trim'), (.40, 1.36, .24, 'accent', 'trim')):
        turned(s, [(r * .92, y), (r, y + h * .30), (r, y + h * .66), (r * .90, y + h), (0, y + h * 1.12)], m, n=20, cap0=True, crease=70); s.ringtube((0, y + h * .5, 0), r * 1.005, .026, m2, n=20, k=4, rot=(90, 0, 0)); [tassel(s, (math.cos(a) * r * 1.01, y + h * .46, math.sin(a) * r * 1.01), .13, 'trim') for a in np.linspace(0, TAU, 9)[:-1] + .2]
    turned(s, [(.98, 0), (1.0, .03), (.92, .08)], 'woodt', n=18, cap0=True); [turned(s, [(.13, y0), (.10, (y0 + y1) / 2), (.15, y1)], 'woodt', n=9) for y0, y1 in ((.40, .76), (1.02, 1.38))]
    def asleep(p, yaw, r, coat, name):                   # curled up, nose under tail
        with s.at(p, (0, yaw, 0)):
            j = s.joint(name, (0, 0, 0)); breathe(s, j, 3.0 + .2 * r * 10, .07); P = [(math.cos(a) * r * .72, r * .52, math.sin(a) * r * .60) for a in np.linspace(-.4, 4.2, 8)]; s.tube(P, [(0, r * .30), (.4, r * .54), (1, r * .46)], coat, n=8, bone=j, crease=80); h = P[-1]; ball(s, (h[0] - r * .02, r * .62, h[2] - r * .40), (r * .42, r * .36, r * .38), coat, n=10, k=6, bone=j); [s.tube([(h[0] + q * r * .20, r * .84, h[2] - r * .40), (h[0] + q * r * .28, r * 1.18, h[2] - r * .42)], [(0, r * .16), (1, r * .02)], coat, n=5, bone=j) for q in (-1, 1)]; s.tube([P[0], (P[0][0] + r * .1, r * .34, -r * .95), (-r * .25, r * .28, -r * 1.02), (h[0], r * .30, h[2] - r * .72)], [(0, r * .16), (1, r * .10)], coat, n=6, bone=j, crease=80); s.fx('zzz', (0, r * 1.5, 0), n=1, size=.09)
    asleep((.68, .42, .52), 30, .25, 'k0', 'Doze0'); asleep((-.80, .42, .20), 160, .23, 'k1', 'Doze1'); asleep((.10, .42, -.84), 250, .24, 'k4', 'Doze2'); sitter(s, (-.42, 1.03, .34), .125, 'k2', ears='point', name='Kit', face=-30, iris='#5ab0d8'); sitter(s, (0, 1.62, .02), .135, 'k3', ears='point', name='Top', face=12, iris='#8ad860')
    s.tube([(.55, .92, -.36), (.60, 1.56, -.38), (.52, 1.98, -.10), (.50, 2.02, .26)], [(0, .024), (1, .010)], 'gold', n=5); b = s.joint('Ball', (.50, 2.02, .26)); s.move(b, 1.9, None, rx=[0, 22, 0, -22], rz=[14, 0, -14, 0]); s.tube([(.50, 2.02, .26), (.50, 1.52, .26)], .006, 'rope', n=3, bone=b); ball(s, (.50, 1.46, .26), .075, 'accent', n=8, k=5, bone=b); [blade(s, (.50, 1.40, .26), (.50 + d, 1.24, .26 + e), .06, 'cloth2', .1, b, 3) for d, e in ((-.06, 0), (.05, .04), (.02, -.06))]; k = s.joint('Reach', (.40, 1.03, .22)); s.move(k, 1.9, None, rz=[0, -8, 0, 6]); ball(s, (.40, 1.12, .24), (.095, .13, .10), 'k0', n=9, k=5, bone=k); s.tube([(.43, 1.18, .25), (.475, 1.36, .26)], [.036, .028], 'k0', n=6, bone=k); ball(s, (.38, 1.29, .25), (.085, .078, .08), 'k0', n=9, k=5, bone=k); [s.tube([(.38 + q * .045, 1.34, .24), (.38 + q * .06, 1.43, .235)], [(0, .032), (1, .004)], 'k0', n=4, bone=k) for q in (-1, 1)]; [ball(s, (.38 + q * .032, 1.30, .322), .012, 'ink', n=5, k=3, bone=k) for q in (-1, 1)]; ball(s, (.36, 1.07, .10), (.03, .03, .08), 'k0', n=6, k=4, bone=k); s.fx('hearts', (0, 2.2, 0), n=1, near=2.4)


@prop('Hall', solid=.7, dens=34)
def CardCastle(s):
    """A castle of cards as big as doors, 2.6 m to the top, where a mouse up a ladder has one left to go. Don't sneeze."""
    PLAYS.on(s); s.paint('cf', 'paper', C('#fff6e4')); s.paint('cb', 'velvet', C('#c83a4a'), motif='diamonds', motif_size=.10, motif_color='#ffb0a0'); s.paint('cb2', 'velvet', C('#3a5ac0'), motif='diamonds', motif_size=.10, motif_color='#a0c0ff'); fur(s, 'mou', '#b8a8b8'); s.paint('muz', 'velvet', C('#ffe8e0')); W, H, T = .46, .60, .016; turned(s, [(1.30, 0), (1.30, .03), (1.24, .05)], 'cloth', n=20, cap0=True); lean_ = 15; n = 4; y = .05; k = 0; R_ = random_ = np.random.default_rng(6)

    def card(c, rot, bone=None, suit=None):
        with s.at(c, rot, bone=bone):
            O = [(x * W / 2, z * H / 2) for x, z in ((-.86, -1), (.86, -1), (1, -.90), (1, .90), (.86, 1), (-.86, 1), (-1, .90), (-1, -.90))]; layers(s, O, [(0, -T / 2), (0, 0)], 'cb' if suit % 2 else 'cb2', crease=20); layers(s, O, [(0, 0), (0, T / 2)], 'cf', crease=20); s.stamp('suit', (0, 0, T / 2), .20, '#d8384a' if suit % 4 in (0, 2) else '#3a3040', frame=suit % 4, only='cf'); [s.stamp('suit', (q * W * .36, q * -H * .38, T / 2), .075, '#d8384a' if suit % 4 in (0, 2) else '#3a3040', frame=suit % 4, only='cf') for q in (-1, 1)]
    a = math.radians(lean_); dx = H / 2 * math.sin(a); h = H * math.cos(a)
    for row in range(n):
        m = n - row; w = 4 * dx + .03
        for j in range(m):
            x = (j - (m - 1) / 2) * w
            for q in (-1, 1):                            # two that lean on one another
                with s.at((x + q * dx, y + h / 2, 0), (0, 0, q * lean_)):
                    card((0, 0, 0), (0, 90 * q, 0), None, k)
                k += 1
        if row < n - 1:
            for j in range(m - 1):                       # and one laid across the two tops
                x = (j - (m - 2) / 2) * w
                with s.at((x, y + h + T * .6, 0), (0, 90, 0)):
                    card((0, 0, 0), (-90, 0, 0), None, k)
                k += 1
        y += h + T * 1.2
    top = y - T * 1.2; j = s.joint('Last', (.02, top, 0)); s.move(j, 2.4, None, rz=[0, 3, -2, 4, 0, -3], ry=[0, 6, 0, -6])
    with s.at((.02, top + H * .47, 0), (0, 24, 4), bone=j):
        card((0, 0, 0), (0, 0, 0), None, 1)
    L = ((.98, .05, .34), (.36, 2.20, .16)); L2 = ((1.10, .05, -.02), (.46, 2.20, -.10)); [s.tube(list(map(np.array, q)), .026, 'woody', n=6) for q in (L, L2)]; [s.tube([np.array(L[0]) + (np.array(L[1]) - L[0]) * u, np.array(L2[0]) + (np.array(L2[1]) - L2[0]) * u], .018, 'woodx', n=5) for u in np.linspace(.08, .94, 9)]; p = np.array([.46, 2.10, .03]); b, hd = sitter(s, p, .115, 'mou', ears='round', name='Mouse', face=-84, arms=False, ear=1.35); [s.tube([p + [-.05, .17, q * .07], p + [-.22, .26, q * .05], (.10, top + .20, q * .03)], [.030, .024, .020], 'mou', n=6, bone=b) for q in (-1, 1)]; s.tube(bend([p + [.10, .06, 0], p + [.26, -.02, .06], p + [.30, -.22, .02], p + [.40, -.34, .06]], 7), [(0, .020), (1, .006)], 'muz', n=5, bone=b); s.fx('what', tuple(p + [0, .5, 0]), n=1, near=2.6); s.fx('glints', (0, 1.4, 0), n=4, spread=.8, rise=.8)


# ------------------------------------------------------------------ the den
@prop('Hall', solid=.8, dens=28)
def StumpHouse(s):
    """A stump with somebody in it, 2.8 m across its roots and 2.6 high: a door that opens at +z, three windows, steps up the outside to a table on the top, and a fox who wants to know who's asking."""
    FERN.on(s); s.paint('bk', 'oak', C('#8a6244'), grain='y'); s.paint('cut', 'plain', C('#e8c490'), brush=.12); s.paint('ringc', 'plain', C('#c89a64'), brush=.1); fur(s, 'fox', '#e8783a'); s.paint('muz', 'velvet', C('#fff4e4')); s.paint('capr', 'glaze', C('#e8504a')); f = lambda a, r, y: r * (1 + .06 * math.cos(a * 7 + y) + .035 * math.sin(a * 11 + 2 * y))
    s.rings([[(math.cos(a) * f(a, r, y), y + (.07 * math.sin(a * 5) if y > 1.7 else 0), math.sin(a) * f(a, r, y)) for a in np.linspace(0, TAU, 23)[:-1]] for y, r in ((0, 1.24), (.28, 1.06), (.9, .94), (1.5, .95), (1.86, 1.02))], 'bk', cap0=False, cap1=False, crease=50); s.rings([[(math.cos(a) * f(a, r, 1.86) * k, 1.86 + (.07 * math.sin(a * 5)) * k, math.sin(a) * f(a, r, 1.86) * k) for a in np.linspace(0, TAU, 23)[:-1]] for r, k in ((1.02, 1), (1.02, .90), (1.0, .02))], ['bk', 'cut'], cap0=False, cap1=False, crease=30); [s.ringtube((.03, 1.872, .02), r, .010, 'ringc', n=16, k=3, rot=(90, 0, 0)) for r in (.24, .44, .62)]
    for k, a in enumerate((.2, 1.05, 2.3, 3.1, 3.9, 4.7, 5.5)):          # roots
        d, e = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)]); s.tube(bend([d * .80 + [0, .50, 0], d * 1.14 + [0, .20, 0], d * 1.40 + e * .12 * (-1) ** k + [0, .05, 0], d * 1.62 + e * .22 * (-1) ** k + [0, -.02, 0]], 6), [(0, .24), (.5, .14), (1, .03)], 'bk', n=8, crease=80)
    O = [(-.25, 0), (.25, 0)] + [(math.cos(a) * .25, .60 + math.sin(a) * .25) for a in np.linspace(0, math.pi, 8)]
    with s.at((0, .02, 1.10), (-9, 0, 0)):
        layers(s, [(x * 1.28, y * 1.10) for x, y in O], [(0, -.32), (0, .05), (.03, .08)], 'woodx'); layers(s, O, [(0, .06), (0, .075)], 'glow'); d = s.joint('Door', (-.24, .4, .08)); s.move(d, 9.0, 3.0, ry=[0, -66, -70, -62, 0]); layers(s, O, [(0, .078), (0, .105), (.02, .118)], 'accent', bone=d); ball(s, (.17, .40, .13), .024, 'gold', n=6, k=4, bone=d); [s.tube([(-.22, y, .122), (.06, y, .122)], .012, 'iron', n=4, bone=d) for y in (.18, .62)]; lantern_(s, (.40, .52, .02), .05)
        s.tube([(.40, .50, -.12), (.40, .52, .02)], .022, 'woody', n=5)
    for k, (a, y) in enumerate(((.45, 1.10), (2.55, 1.18), (4.6, 1.0))):          # windows
        r = .95 * (1 + .06 * math.cos(a * 7 + y))
        with s.at((math.cos(a) * r * .97, y, math.sin(a) * r * .97), (0, 90 - math.degrees(a), 0)):
            layers(s, sized(oval(1, 1, 12), .25), [(0, -.16), (0, .055), (.02, .08)], 'woodx'); layers(s, sized(oval(1, 1, 12), .19), [(0, .05), (0, .072)], 'glow'); [s.tube([p, q], .012, 'woody', n=4) for p, q in (((-.19, 0, .078), (.19, 0, .078)), ((0, -.19, .078), (0, .19, .078)))] if k else None; block(s, (0, -.27, .10), (.46, .04, .13), 'woody', .008); [flower(s, (x, -.17, .11), .045, 5, 'cloth2' if x else 'accent') for x in (-.14, 0, .14)]; [s.tube([(x, -.26, .11), (x, -.17, .11)], .008, 'stem', n=3) for x in (-.14, 0, .14)]
            if k == 0:
                h = head(s, (0, -.15, .06), .125, 'fox', muzzle='muz', ears='point', iris='#e8a030', name='Fox', snout_=1.15, turn=(44, 18))
    for k in range(9):                                   # up the outside
        a = 2.95 + k * .30; y = .14 + .20 * k; r = 1.12 - .02 * k; cap_ = np.array([math.cos(a) * (r + .10), y, math.sin(a) * (r + .10)]); turned(s, [(.05, -.14), (.24, -.02), (.26, .02), (.20, .055), (0, .07)], 'capr' if k % 3 == 0 else 'woodx', cap_, n=9); s.tube([cap_ + [0, -.10, 0], cap_ * [.80, 1, .80] + [0, -.16, 0]], [.05, .08], 'bk', n=5)
    c = np.array([.10, 1.88, -.04]); turned(s, [(.17, 0), (.13, .06), (.11, .24), (.36, .28), (.37, .31), (0, .315)], 'woodt', c, n=13, cap0=True); turned(s, [(.075, .315), (.095, .39), (.085, .43), (.03, .45), (0, .455)], 'accent', c + [-.06, 0, 0], n=9, cap0=True); s.tube([c + [.03, .37, 0], c + [.10, .42, 0]], [.018, .012], 'accent', n=5); turned(s, [(.03, .315), (.04, .37), (.034, .37), (.03, .33), (0, .33)], 'white', c + [.17, 0, .12], n=8, cap0=True); s.fx('steam', tuple(c + [.10, .46, 0]), n=2, size=.09, rise=.3); [ball(s, c + [math.cos(a) * .52, .07, math.sin(a) * .52], (.14, .075, .14), ('capr', 'cloth2', 'cloth')[k], n=10, k=5) for k, a in enumerate((.6, 2.7, 4.6))]
    s.fx('fireflies', (0, 1.4, .6), n=5, spread=1.2, rise=.8); s.fx('halo', (0, .5, 1.3), size=1.8, alpha=.36, colour='#ffd890'); [turned(s, [(.03, 0), (.028, .10), (.10, .09), (.075, .15), (0, .18)], 'capr', (math.cos(a) * 1.36, 0, math.sin(a) * 1.36), n=8, cap0=True) for a in (.75, 1.95, 2.0, 5.1)]


@prop('Hall', solid=.7, dens=32)
def MoleMounds(s):
    """Three holes, 2.4 m across all told, and one mole, who's never where you're looking."""
    FERN.on(s); fur(s, 'mole', '#4a4058'); s.paint('muz', 'velvet', C('#ffb8b0')); s.paint('helm', 'glaze', C('#ffc83a')); s.paint('hole', 'plain', C('#1c1418')); T = 9.0
    for k, (x, z, r) in enumerate(((-.62, .22, .62), (.58, .42, .54), (.12, -.66, .58))):
        c = np.array([x, 0, z]); f = lambda a, w: w * (1 + .06 * math.sin(a * 5 + k) + .04 * math.cos(a * 9)); s.rings([[(x + math.cos(a) * f(a, w), y, z + math.sin(a) * f(a, w)) for a in np.linspace(0, TAU, 17)[:-1]] for w, y in ((r, 0), (r * .86, .13), (r * .62, .27), (r * .46, .30), (r * .38, .24), (r * .36, .02))], ['soil', 'soil', 'soil', 'soil', 'hole'], cap0=False, cap1=False, crease=60); s.rings([s.ring((x, .06, z), r * .37, r * .37, 12), s.ring((x, .06, z), .01, .01, 12)], 'hole', cap0=False, cap1=False); q_ = np.random.default_rng(k); [boulder(s, (x + math.cos(a) * r * w, .05 + .10 * (1 - w), z + math.sin(a) * r * w), .06, 'rock', seed=k * 10 + j, n=6, k=4) for j, (a, w) in enumerate((q_.uniform(0, 6.3), q_.uniform(.75, 1.0)) for _ in range(5))]; [blade(s, c + [math.cos(a) * r * .92, .03, math.sin(a) * r * .92], c + [math.cos(a) * r * 1.05, .24, math.sin(a) * r * 1.05], .05, 'leaf', .2, None, 3) for a in q_.uniform(0, 6.3, 6)]
        on = k / 3; up = lambda t, k=k: (lambda u: -.46 * (1 - max(0, min(1, u / .10)) * (1 if u < .20 else max(0, min(1, (.30 - u) / .08)))))((t - k / 3) % 1); n = 'Mole%d' % k; j = s.joint(n, tuple(c)); s.move(j, T, None, y=up)
        with s.at(c, (0, math.degrees(math.atan2(-x, 1.4 - z)) * .3, 0), bone=j):
            ball(s, (0, .28, 0), (.150, .24, .140), 'mole', n=11, k=7); h = s.joint(n + 'H', (0, .44, 0), n); s.look(h, 5, 60, 20); ball(s, (0, .50, .01), (.140, .125, .130), 'mole', n=11, k=7, bone=h); s.tube([(0, .49, .10), (0, .475, .20)], [(0, .060), (1, .028)], 'muz', n=7, bone=h); ball(s, (0, .478, .212), .026, 'nose', n=6, k=4, bone=h); [ball(s, (q * .055, .54, .115), .013, 'ink', n=5, k=3, bone=h) for q in (-1, 1)]; [s.tube([(q * .03, .465, .19), (q * .12, .47 + .01 * m, .20)], .004, 'white', n=3, bone=h) for q in (-1, 1) for m in (-1, 1)]
            turned(s, [(.170, .545), (.150, .56), (.135, .62), (.07, .67), (0, .68)], 'helm', n=12, bone=h, cap0=True); s.tube([(0, .60, .12), (0, .605, .165)], [.040, .050], 'iron', n=8, bone=h); ball(s, (0, .605, .165), (.042, .042, .016), 'glow', n=8, k=4, bone=h); [ball(s, (q * .13, .33, .13), (.05, .045, .07), 'muz', n=8, k=5) for q in (-1, 1)]; s.fx('halo', (0, .605, .22), n + 'H', size=.8, alpha=.45)
    p = np.array([1.02, 0, -.32]); s.tube([p + [0, .015, 0], p + [-.06, .62, -.02]], .018, 'woody', n=5); layers(s, [(-.10, 0), (.10, 0), (.115, -.15), (0, -.24), (-.115, -.15)], [(0, -.010), (0, .010)], 'steel', p + [0, .245, 0], (0, 0, 5)) ; s.tube([p + [-.13, .62, -.02], p + [.01, .62, -.02]], .018, 'woodx', n=5); s.fx('dust', (0, .3, 0), n=4, spread=.8, rise=.3, colour='#a88868')


# ------------------------------------------------------------------ the class under the hill
@prop('Hall', solid=.7, dens=34)
def BoneHound(s):
    """A very good dog, 2.5 m of him, lying down (he faces +z). There's nothing to him but bones, and he's got one of his own."""
    TOMB.on(s); s.paint('bone', 'plain', C('#f0e8d4'), brush=.12); s.paint('bone2', 'plain', C('#d8ccb8'), brush=.15); s.paint('eyeg', 'glow', C('#8fffc0'), hot=C('#ffffff')); spread_(s, 2.0, 2.2, '#4a3468', '#7a5aa8', 'stripes', name='rugd'); P = bend([(.10, .36, -.86), (.16, .58, -.52), (.06, .66, -.10), (0, .62, .30), (0, .74, .56)], 12); [ball(s, p, (.085 - .02 * (k % 2), .075, .055), 'bone', n=8, k=5) for k, p in enumerate(P)]; s.tube(P, .040, 'bone2', n=6)
    for k in range(3, 9):                                # ribs, down to his blanket
        p = np.array(P[k]); w = .30 - .018 * abs(k - 6); [s.tube(bend([p, p + [q * w * .8, .02, .02], p + [q * w, -.22, .05], p + [q * w * .55, -.46 - (p[1] - .62) * .5, .08]], 6), [(0, .034), (.6, .030), (1, .020)], 'bone', n=6, crease=80) for q in (-1, 1)]
    for q in (-1, 1):
        s.tube(bend([(q * .12, .50, -.70), (q * .46, .42, -.62), (q * .44, .12, -.20)], 5), [(0, .075), (.5, .050), (1, .070)], 'bone', n=7, crease=80); s.tube([(q * .44, .10, -.20), (q * .50, .06, .16)], [.055, .06], 'bone', n=6); [ball(s, (q * .50 + d, .045, .22), (.030, .035, .06), 'bone2', n=6, k=4) for d in (-.055, 0, .055)]; s.tube(bend([(q * .15, .60, .40), (q * .30, .32, .34), (q * .27, .09, .60)], 5), [(0, .070), (.5, .045), (1, .060)], 'bone', n=7, crease=80); s.tube([(q * .27, .08, .60), (q * .25, .065, .98)], [.055, .055], 'bone', n=6); [ball(s, (q * .25 + d, .050, 1.05), (.030, .038, .065), 'bone2', n=6, k=4) for d in (-.055, 0, .055)]; ball(s, (q * .12, .50, -.70), .10, 'bone', n=8, k=5)
    h = s.joint('Head', P[-1]); s.look(h, 6, 44, 16); s.move(h, 6.2, None, rx=[0, 5, 0, -4], rz=[0, 7, 0, -7]); c = np.array(P[-1]); ball(s, c + [0, .16, .10], (.22, .20, .23), 'bone', n=13, k=8, bone=h); s.tube([c + [0, .13, .22], c + [0, .08, .56]], [(0, .150), (1, .105)], 'bone', n=9, flat=(1, .72), bone=h); ball(s, c + [0, .125, .595], (.050, .038, .035), 'night', n=7, k=4, bone=h); [(ball(s, c + [q * .105, .20, .265], (.062, .070, .045), 'night', n=9, k=5, bone=h), ball(s, c + [q * .105, .20, .300], .028, 'eyeg', n=7, k=4, bone=h), s.tube([c + [q * .15, .30, .04], c + [q * .30, .36, .0], c + [q * .36, .18, .04]], [(0, .065), (.5, .075), (1, .025)], 'bone2', n=6, flat=(1, .4), crease=70, bone=h)) for q in (-1, 1)]
    j = s.joint('Jaw', c + [0, .04, .16], 'Head'); s.move(j, 2.6, None, rx=[0, 13, 2, 12]); s.tube([c + [0, .03, .14], c + [0, -.035, .50]], [(0, .105), (1, .080)], 'bone2', n=8, flat=(1, .45), bone=j); [s.tube([c + [q * .06, .045, z], c + [q * .06, -.01, z]], [(0, .014), (1, .004)], 'white', n=4, bone=h) for q in (-1, 1) for z in (.36, .46)]; s.tube([c + [0, -.01, .30], c + [.04, -.04, .56], c + [.06, -.13, .62]], [(0, .035), (1, .045)], 'cloth2', n=6, flat=(1, .4), bone=j)
    t = s.joint('Tail', P[0]); s.move(t, .9, None, rz=[0, 24, 0, -24], ry=[0, 20, 0, -20]); Q = bend([P[0], (.12, .52, -1.04), (.10, .82, -1.14), (.04, 1.06, -1.04)], 7); [ball(s, p, .046 - .004 * k, 'bone', n=6, k=4, bone=t) for k, p in enumerate(Q)]; s.tube(Q, .022, 'bone2', n=5, bone=t); s.ringtube(c + [0, -.02, -.01], .135, .034, 'accent', n=12, k=5, rot=(66, 0, 0)); s.tube([c + [0, -.04, .02], c + [0, -.13, .085]], .012, 'gold', n=4); ball(s, c + [0, -.17, .09], (.055, .06, .02), 'gold', n=8, k=4); b = np.array([.0, .075, 1.02]); s.tube([b - [.22, 0, 0], b + [.22, 0, 0]], .042, 'white', n=7); [ball(s, b + [q * .25, .0, z], .060, 'white', n=7, k=4) for q in (-1, 1) for z in (-.045, .045)]; s.fx('hearts', tuple(c + [0, .5, .2]), 'Head', n=2, near=2.6); s.fx('wisps', (0, .5, 0), n=2, spread=.7, rise=.5, colour='#a0ffd0')


@prop('Hall', solid=.7, dens=32)
def GhostChoir(s):
    """A cracked plinth, 2.1 across, and three ghosts in it up to the waist, singing. They only know the one."""
    TOMB.on(s); s.paint('gh', 'velvet', C('#d8fff0')); s.paint('gh2', 'velvet', C('#c8e0ff')); s.paint('gh3', 'velvet', C('#f0d8ff')); s.paint('st', 'stone', C('#8e86a4'), crack=3.); s.paint('hole', 'plain', C('#120c1c')); turned(s, [(1.05, 0), (1.08, .06), (.98, .14), (.94, .34), (1.02, .40), (1.02, .46), (0, .46)], 'st', n=10, crease=20, rot=(0, 18, 0)); [ball(s, (math.cos(a) * 1.0, .10, math.sin(a) * 1.0), (.20, .08, .15), 'leafy', n=7, k=4) for a in (.4, 2.2, 3.4, 5.4)]
    for k, (x, z, h, m, n, yaw) in enumerate(((-.42, .16, .92, 'gh', 'Low', -14), (.44, .12, .78, 'gh2', 'High', 16), (.02, -.40, 1.18, 'gh3', 'Mid', 0))):
        s.rings([s.ring((x, .468, z), .30, .26, 13), s.ring((x, .470, z), .02, .02, 13)], 'hole', cap0=False, cap1=False); s.ringtube((x, .468, z), .30, .030, 'st', n=13, k=4, rot=(90, 0, 0)); j = s.joint(n, (x, .46, z)); s.move(j, 4.2, None, k * 1.1, tall=[1, 1.10, 1.02, .94], rz=[0, 5, 0, -5]); s.look(j, 6, 26, 0); f = lambda a, r, y: r * (1 + (.12 if y < .3 else .03) * math.cos(a * 6 + k))
        with s.at((x, .46, z), (0, yaw, 0), bone=j):
            s.rings([[(math.cos(a) * f(a, r, y), y * h, math.sin(a) * f(a, r, y) * .86) for a in np.linspace(0, TAU, 14)[:-1]] for y, r in ((0, .28), (.22, .23), (.52, .20), (.74, .215), (.90, .16), (1.0, .03))], m, cap0=False, crease=70); [ball(s, (q * .078, .80 * h, .170), (.030, .044, .024), 'ink', n=7, k=5) for q in (-1, 1)]; o = s.joint(n + 'Mouth', (0, .69 * h, .185), n); s.move(o, 2.1, None, k * .7, big=[1, 1.5, .6, 1.4, .8]); ball(s, (0, .69 * h, .185), (.040, .052, .022), 'ink', n=8, k=5, bone=o); [ball(s, (q * .125, .735 * h, .150), (.028, .018, .012), 'accent', n=6, k=3) for q in (-1, 1)]
            for q in (-1, 1):
                a = s.joint(n + 'Arm%d' % (q > 0), (q * .17, .60 * h, .04), n); s.move(a, 4.2, None, k * 1.1 + .4 * (q > 0), rz=[0, 16 * q, 0, -8 * q]); s.tube([(q * .15, .60 * h, .04), (q * .27, .60 * h, .16), (q * .23, .52 * h, .28)], [(0, .062), (.6, .050), (1, .036)], m, n=7, crease=80, bone=a)
            if k == 0:
                layers(s, [(-.13, 0), (.13, 0), (.13, .17), (-.13, .17)], [(0, 0), (0, .010)], 'blank', (0, .46 * h, .27), (-34, 0, 0)); s.stamp('note', (0, .46 * h + .07, .24), .10, '#4a3a5a', normal=(0, .5, .8), only='blank')
        s.fx('notes', (x, .46 + h, z + .15), n, n=1, size=.13, rise=.5, colour=('#a8ffd8', '#b8d8ff', '#e8c0ff')[k])
    s.fx('halo', (0, .9, 0), size=2.6, alpha=.34, colour='#a0ffd8'); [candle(s, (math.cos(a) * .82, .46, math.sin(a) * .82), .13 + .04 * (k % 2), .030, halo=.6) for k, a in enumerate((1.57, 2.9, 4.0, 5.3, .25))]


# ------------------------------------------------------------------ fire's
@prop('Hall', solid=.8, dens=34)
def EmberNest(s):
    """A nest 1.9 m across, built of charred sticks over a bed of coals, with three chicks in it and one still thinking about it."""
    FORGE.on(s); s.paint('beak', 'glaze', C('#ffcf5a')); s.paint('em', 'glow', C('#ff8a30'), hot=C('#fff0a0')); s.paint('chick', 'velvet', C('#ff7a3a')); s.paint('chick2', 'velvet', C('#ffc04a')); s.paint('egg', 'glaze', C('#ffd8a0')); s.paint('char', 'oak', C('#4a3032')); [boulder(s, (math.cos(a) * .82, .10, math.sin(a) * .82), (.19, .15, .16), 'stone', seed=k, n=8, k=5) for k, a in enumerate(np.linspace(0, TAU, 12)[:-1])]; dome(s, (0, 0, 0), (.80, .30, .80), 'char', 14, 3); P = [(.70, .22), (.86, .40), (.92, .60), (.80, .66), (.60, .46)]; turned(s, [(.68, .16), (.84, .36), (.90, .58), (.78, .62), (.58, .42), (0, .36)], 'char', n=18, cap0=True, crease=40); twigs(s, P, 34, 3); r = np.random.default_rng(2); [ball(s, (r.uniform(-.45, .45), .385, r.uniform(-.45, .45)), (.085, .06, .085), 'em', n=6, k=4) for _ in range(16)]
    for k, (x, z, q, c) in enumerate(((-.28, .16, .235, 'chick'), (.26, .20, .21, 'chick2'), (.12, -.26, .25, 'chick'))):
        n = 'Chick%d' % k; b = s.joint(n, (x, .40, z)); s.look(b, 5, 60, 10); s.move(b, 1.7 + .3 * k, None, k * .5, tall=[1, 1.08, 1, .95]); ball(s, (x, .40 + q * .85, z), (q * .92, q * .95, q * .92), c, n=11, k=7, bone=b); ball(s, (x, .40 + q * 2.15, z + q * .12), (q * .66, q * .64, q * .64), c, n=11, k=7, bone=b); [ball(s, (x + d * q * .30, .40 + q * 2.24, z + q * .68), q * .11, 'ink', n=6, k=4, bone=b) for d in (-1, 1)]
        for up, a_ in ((1, 0), (-1, 1)):                 # a beak that opens
            j = s.joint(n + 'Beak%d' % a_, (x, .40 + q * 2.08, z + q * .62), n); s.move(j, 1.7 + .3 * k, .9, k * .5, rx=[0, -26 * up, 4 * up, -28 * up, 0]); s.tube([(x, .40 + q * (2.08 + .05 * up), z + q * .58), (x, .40 + q * (2.08 + .02 * up), z + q * 1.12)], [(0, q * .17), (1, q * .02)], 'beak', n=6, flat=(1, .55), bone=j)
        [s.tube([(x + d * q * .16, .40 + q * 2.68, z + q * .05), (x + d * q * .42, .40 + q * 3.15, z - q * .10)], [(0, q * .10), (1, q * .01)], 'em', n=4, bone=b) for d in (-1, 0, 1)]; [ball(s, (x + d * q * .84, .40 + q * .95, z), (q * .18, q * .44, q * .50), 'chick2' if c == 'chick' else 'chick', n=8, k=5, bone=b) for d in (-1, 1)]
    e = s.joint('Egg', (-.34, .40, -.28)); s.move(e, 5.0, 1.0, rz=[0, 9, -8, 6, -4, 0]); ball(s, (-.34, .57, -.28), (.15, .19, .15), 'egg', n=12, k=8, bone=e); s.tube([(-.45, .61, -.18), (-.40, .55, -.14), (-.35, .63, -.135), (-.29, .56, -.14), (-.24, .61, -.175)], .010, 'char', n=3, bone=e); s.fx('sparks', (0, .5, 0), n=7, spread=.5, rise=1.0); s.fx('halo', (0, .6, 0), size=2.5, alpha=.44, colour='#ff9a40'); s.fx('flame', (.42, .46, -.34), n=1, size=.26); s.fx('flame', (-.48, .46, -.10), n=1, size=.22); s.fx('smoke', (0, .9, 0), n=2, size=.16, rise=.8, alpha=.28)


# ------------------------------------------------------------------ the libraries
@prop('Hall', solid=.7, dens=32)
def IndexTree(s):
    """The catalogue, 2.6 across and 3.3 high: it was a tree, and it's kept growing; its leaves are cards, its bark's all drawers, and a drawer opens now and then because it's thought of something."""
    READ.on(s); s.paint('bk', 'oak', C('#8a5c3a'), grain='y'); s.paint('beak', 'glaze', C('#f0b040')); r = np.random.default_rng(8); turned(s, [(.66, 0), (.60, .10), (.58, .20)], 'bk', n=8, crease=20, cap0=True, rot=(0, 22.5, 0)); s.rings([[(math.cos(a) * w, y, math.sin(a) * w) for a in np.linspace(0, TAU, 9)[:-1] + TAU / 16] for y, w in ((.18, .60), (1.86, .52), (2.02, .56), (2.10, .44))], 'woodt', cap0=False, crease=20); k = 0
    for a in (.0, 1.3, 2.4, 3.6, 4.7, 5.5):
        d, e = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)]); s.tube(bend([d * .46 + [0, .26, 0], d * .72 + [0, .10, 0], d * 1.0 + e * .10 + [0, -.02, 0]], 5), [(0, .13), (1, .03)], 'bk', n=7, crease=80)
    for f in range(8):
        a = TAU * f / 8 + TAU / 8; d = np.array([math.cos(a), 0, math.sin(a)])
        for row in range(6):
            y = .36 + .265 * row; w = float(np.interp(y, (.18, 1.86), (.60, .52))) * math.cos(TAU / 16); k += 1; out = (f * 5 + row * 3) % 9 == 0; j = None
            if out:
                j = s.joint('Dr%d' % k, tuple(d * w + [0, y, 0])); s.move(j, 7.0 + (k % 5), 2.2, k * .9, x=[0, d[0] * .22, d[0] * .24, d[0] * .22, 0], z=[0, d[2] * .22, d[2] * .24, d[2] * .22, 0])
            with s.at(d * w + [0, y, 0], (0, 90 - math.degrees(a), 0), bone=j):
                block(s, (0, 0, .012), (.34, .215, .034), 'woodx' if (f + row) % 2 else 'woody', .008); block(s, (0, .035, .034), (.15, .055, .012), 'blank', .003); s.ringtube((0, -.045, .036), .024, .007, 'gold', n=8, k=3, arc=360)
                if out:
                    block(s, (0, -.01, -.13), (.28, .15, .27), 'darkz', .004); [block(s, (0, .055, -.04 - .045 * m), (.24, .11, .008), 'blank', .002, (-8, 0, 0)) for m in range(5)]
    for b in range(7):                                   # its boughs, and what grows on them
        a = b * 2.4 + .3; L = .62 + .28 * (b % 3) / 2; up = .55 + .55 * ((b * 5) % 7) / 7; P = bend([(0, 1.96, 0), (math.cos(a) * L * .35, 2.24, math.sin(a) * L * .35), (math.cos(a) * L * .85, 2.12 + up * .62, math.sin(a) * L * .85), (math.cos(a) * L * 1.25, 2.12 + up, math.sin(a) * L * 1.25)], 7); j = s.joint('Bough%d' % b, (0, 1.98, 0)); s.move(j, 5.2, None, b * .7, rz=[0, 1.6, 0, -1.6], rx=[1.2, 0, -1.2, 0]); s.tube(P, [(0, .10), (.5, .055), (1, .016)], 'bk', n=6, bone=j, crease=80)
        for m in range(9):
            t = .38 + .62 * m / 8; q = np.array(P[min(len(P) - 1, int(t * (len(P) - 1) + .5))]); v = m * 2.4; w = np.array([math.cos(v), .35 * math.sin(v * 1.7), math.sin(v)]); u = np.array([math.cos(v), 0, math.sin(v)]); s.mesh([q - u * .085 + [0, .01, 0], q + u * .085 + [0, .01, 0], q + u * .085 + [0, -.23, .03], q - u * .085 + [0, -.23, .03]], [(0, 1, 2, 3), (3, 2, 1, 0)], ('blank', 'cloth2', 'blank', 'leaf', 'accent')[(b + m) % 5], orient=False, bone=j)
    bird(s, (.30, 2.10, .26), .125, 'cloth', name='Owl', face=30, crest=None, iris='#ffb030'); s.fx('pages', (0, 2.6, 0), n=3, spread=1.0, rise=.6); s.fx('glints', (0, 2.4, 0), n=4, spread=.9, rise=.6)


@prop('Hall', solid=True, dens=30)
def ReadingBoat(s):
    """A rowing boat, 3.3 m, that came in by the window during some chapter or other: cushions in the bottom of it, a page for a sail, a cat at the tiller."""
    READ.on(s); s.paint('hull', 'oak', C('#3f8a86'), grain='z', planks=5); s.paint('hullin', 'oak', C('#c89a64'), grain='z', planks=5); s.paint('page', 'paper', C('#fff4dc')); fur(s, 'cat', '#e8a04a'); s.paint('muz', 'velvet', C('#fff4e4')); Z = np.linspace(-1.62, 1.62, 11); w = lambda z: .66 * max(.04, 1 - abs(z / 1.70) ** 2.6) ** .7; y0 = lambda z: .16 + .30 * (abs(z) / 1.62) ** 3; y1 = lambda z: .66 + .30 * (abs(z) / 1.62) ** 2.4
    def sec(z, g=0.0):
        a, b0, b1 = max(.012, w(z) - g), y0(z) + g, y1(z); return [(-a, b1, z), (-a * .92, b0 + (b1 - b0) * .45, z), (-a * .55, b0 + .04, z), (0, b0, z), (a * .55, b0 + .04, z), (a * .92, b0 + (b1 - b0) * .45, z), (a, b1, z)]
    A, B = [sec(z) for z in Z], [sec(z * .972, .045) for z in Z]
    for R_, m, flip in ((A, 'hull', False), (B, 'hullin', True)):
        V = [p for r in R_ for p in r]; F = [(k * 7 + i, k * 7 + i + 1, k * 7 + i + 8, k * 7 + i + 7) for k in range(10) for i in range(6)]; s.mesh(V, F if not flip else [f[::-1] for f in F], m, orient=False, crease=60)
    [s.tube([np.array(r[i]) * [1, 1, 1] + [0, .008, 0] for r in A], .045, 'woodx', n=6) for i in (0, 6)]; [s.tube([(0, y0(z) - .02, z) for z in Z], .045, 'woody', n=6)]; [s.tube([(0, y0(q * 1.62) - .02, q * 1.62), (0, y1(q * 1.62) + .10, q * 1.68)], .050, 'woody', n=6) for q in (-1, 1)]
    for z in (-.86, .80):                                # what it stands on
        s.tube(bend([(-.62, .02, z), (-.44, .20, z), (0, .145, z), (.44, .20, z), (.62, .02, z)], 7), .055, 'darkz', n=6); [ball(s, (q * .62, .035, z), (.085, .035, .075), 'darkz', n=7, k=4) for q in (-1, 1)]
    [block(s, (0, .52, z), (1.16 if abs(z) < .8 else .94, .045, .22), 'woodx', .01) for z in (-1.05, 1.02)]; [pillow(s, (x, .34, z), (.60, .20, .56), m, (0, a, 0), pipe='trim') for x, z, a, m in ((-.10, -.52, 6, 'cloth'), (.10, .02, -8, 'cloth2'), (-.06, .54, 12, 'accent'))]; books(s, (.34, .245, .34), 4, 5)
    m = s.joint('Mast', (0, .4, -.80)); s.move(m, 6.0, None, rz=[0, 1.5, 0, -1.5]); s.tube([(0, .20, -.80), (0, 2.75, -.80)], [.045, .028], 'woody', n=7, bone=m); s.tube([(-.78, 2.50, -.77), (.78, 2.50, -.77)], .026, 'woodx', n=6, bone=m); s.tube([(-.74, 1.02, -.70), (.74, 1.02, -.70)], .026, 'woodx', n=6, bone=m); a = s.joint('Sail', (0, 2.50, -.77), 'Mast'); s.move(a, 4.0, None, rx=[0, -2.5, 0, 2]); s.sheet(lambda u, v: np.array([(u - .5) * 1.44, 2.50 - 1.48 * v, -.77 + .07 * v + .20 * math.sin(math.pi * v) * math.sin(math.pi * u)]), 8, 8, .012, 'page', bone=m, crease=80)
    def ink(T, names):
        on = T.mat == names.index('page'); x, y = T.P[:, 0], T.P[:, 1]; ln = on & (np.abs(x) < .56) & (((y - 1.10) % .105) < .030) & (y > 1.16) & (y < 2.18) & (np.sin(x * 23 + np.floor((y - 1.10) / .105) * 7) > -.82) & ~((y < 1.32) & (x > .1)); T.rgb[ln] = C('#6a5a64'); big = on & (np.hypot((x + .44) / .11, (y - 2.28) / .12) < 1); T.rgb[big] = C('#c84a4a')
    s.decal(ink); s.tube([(0, 2.74, -.80), (0, y1(1.62) + .06, 1.64)], .008, 'rope', n=3); l = s.joint('Lamp', (0, 1.42, 1.02)) ; s.move(l, 3.4, None, rx=[0, 6, 0, -6]); s.tube([(0, .60, 1.58), (0, 1.36, 1.52), (0, 1.48, 1.20), (0, 1.42, 1.02)], [.030, .026, .020, .016], 'gold', n=5); s.tube([(0, 1.42, 1.02), (0, 1.28, 1.02)], .008, 'gold', n=3, bone=l); ball(s, (0, 1.17, 1.02), (.085, .11, .085), 'glow', n=9, k=5, bone=l); turned(s, [(.095, 1.24), (.04, 1.31), (.01, 1.33)], 'gold', (0, 0, 1.02), n=8, bone=l, cap0=True); lit(s, (0, 1.17, 1.02), 1.9, l, .46)
    c = np.array([.06, .545, -1.06]); sitter(s, c, .155, 'cat', ears='point', name='Cat', face=0, iris='#7ad060'); s.tube(bend([(.16, .60, -1.26), (.30, .66, -1.40), (.12, .74, -1.56), (0, .80, -1.72)], 6), [(0, .026), (1, .020)], 'woodx', n=5); s.tube([(0, .86, -1.70), (0, .12, -1.76)], .030, 'woody', n=6); s.fx('pages', (0, 1.8, -.4), n=2, spread=.6, rise=.5); s.fx('glints', (0, 1.3, .6), n=4, spread=.6, rise=.5)


# ------------------------------------------------------------------ the covered market
@prop('Hall', solid=.7, dens=30)
def SnailWagon(s):
    """The slow post, 3.2 m long (it faces +z): a snail with a shop for a shell, its shutters open, everything it sells hung round the outside."""
    FAIR.on(s); s.paint('sn', 'velvet', C('#e8c898')); s.paint('sn2', 'velvet', C('#c89a70')); s.paint('sh', 'glaze', C('#d8607a')); s.paint('sh2', 'glaze', C('#f8d0a8')); b = s.joint('Snail', (0, 0, 0)); s.move(b, 5.0, None, tall=[1, 1.02, 1, .99]); P = bend([(0, .08, -1.55), (0, .14, -.90), (0, .22, 0), (0, .24, .80), (0, .46, 1.20), (0, .92, 1.36)], 12); s.tube(P, [(0, .05), (.2, .24), (.55, .34), (.8, .28), (1, .21)], 'sn', n=11, crease=80, bone=b); s.tube([(0, .045, -1.62), (0, .05, -.4), (0, .05, .8), (0, .05, 1.14)], [(0, .06), (.3, .40), (.8, .38), (1, .16)], 'sn2', n=9, flat=(1, .12), bone=b, crease=60)
    h = s.joint('Head', P[-1], 'Snail'); s.look(h, 7, 30, 14); s.move(h, 5.0, None, rz=[0, 4, 0, -4]); c = np.array(P[-1]); ball(s, c + [0, .10, .06], (.25, .24, .26), 'sn', n=13, k=8, bone=h); s.tube([c + [-.09, .02, .284], c + [0, -.015, .298], c + [.09, .02, .284]], .013, 'ink', n=4, bone=h); [ball(s, c + [q * .16, .05, .245], (.05, .032, .02), 'cloth', n=7, k=4, bone=h) for q in (-1, 1)]
    for q in (-1, 1):
        e = s.joint('Stalk%d' % (q > 0), c + [q * .10, .28, .08], 'Head'); s.move(e, 3.1, None, .5 * (q > 0), rz=[0, 9 * q, 0, -5 * q]); t = c + [q * .20, .66, .16]; s.tube([c + [q * .09, .26, .08], c + [q * .16, .48, .12], t], [.050, .040, .036], 'sn', n=6, bone=e); ball(s, t + [0, .06, 0], .095, 'eyew', n=10, k=6, bone=e); ball(s, t + [0, .065, .062], (.052, .056, .045), 'accent', n=8, k=5, bone=e); ball(s, t + [0, .065, .090], (.028, .034, .025), 'ink', n=7, k=4, bone=e); s.tube([c + [q * .10, .0, .26], c + [q * .17, -.05, .36]], [.030, .018], 'sn', n=5, bone=h)
    m = np.array([0, 1.18, -.28]); n = 17; r_ = lambda a: .90 * (1 - a / TAU * .30)          # its shell: a coil, seen from the side, thick across
    for q in (-1, 1):
        s.tube([m + [q * (.20 + .24 * (1 - t) ** .5 * (t < 1)), math.sin(a) * R_, math.cos(a) * R_] for t, a, R_ in ((k / 26, -1.9 + 2 * TAU * k / 26, .86 * (1 - k / 26) ** .85) for k in range(27))], [(0, .20), (.3, .24), (.7, .16), (1, .09)], 'sh', n=8, crease=80, bone=b)
    s.rings([[tuple(m + [x, math.sin(a) * r, math.cos(a) * r]) for a in np.linspace(0, TAU, 19)[:-1]] for x, r in ((-.36, .70), (-.24, .93), (0, .99), (.24, .93), (.36, .70))], 'sh2', crease=60, bone=b)
    for q in (-1, 1):                                    # a window each side, somebody's lamp on, a counter let down
        with s.at(m + [q * .60, .04, .06], (0, 90 * q, 0), bone=b):
            O = [(-.29, -.20), (.29, -.20), (.29, .16)] + [(math.cos(a) * .29, .16 + math.sin(a) * .18) for a in np.linspace(0, math.pi, 7)[1:-1]] + [(-.29, .16)]; layers(s, [(x * 1.20, y * 1.20) for x, y in O], [(0, -.40), (0, .03), (.02, .06)], 'woodx'); layers(s, O, [(0, .03), (0, .062)], 'glow'); [s.tube([(x, -.20, .066), (x, .28, .066)], .012, 'woody', n=4) for x in (0,)]; block(s, (0, -.25, .17), (.74, .04, .34), 'woody', .01); [s.tube([(x, -.44, -.16), (x, -.25, .28)], .016, 'gold', n=4) for x in (-.30, .30)]
            for k, x in enumerate((-.25, -.08, .09, .26)):
                turned(s, [(.045, 0), (.06, .06), (.05, .13), (.03, .14), (0, .145)], ('cloth', 'accent', 'cloth2', 'pot')[k], (x, -.235, .22), n=8, cap0=True)
            awn = [(-.42, .52, .05), (.42, .52, .05), (.46, .34, .44), (-.46, .34, .44)]; [s.mesh([np.array(awn[0]) + (np.array(awn[1]) - awn[0]) * u0, np.array(awn[0]) + (np.array(awn[1]) - awn[0]) * u1, np.array(awn[3]) + (np.array(awn[2]) - awn[3]) * u1, np.array(awn[3]) + (np.array(awn[2]) - awn[3]) * u0], [(0, 1, 2, 3), (3, 2, 1, 0)], 'cloth' if k % 2 else 'trim', orient=False) for k, (u0, u1) in enumerate(zip(np.linspace(0, 1, 7), np.linspace(0, 1, 7)[1:]))]; [s.tube([(x, .10, .05), (x * 1.06, .35, .43)], .012, 'gold', n=4) for x in (-.42, .42)]
    s.tube([m + [0, .92, -.10], m + [0, 1.26, -.14]], [.085, .075], 'rock', n=7, bone=b); s.ringtube(m + [0, 1.26, -.14], .075, .022, 'rock', n=8, k=4, rot=(90, 0, 0), bone=b); s.fx('smoke', tuple(m + [0, 1.34, -.14]), 'Snail', n=3, size=.15, rise=.8, alpha=.4)
    for k, (z, y, w_) in enumerate(((-.92, .52, 'pot'), (-1.04, .82, 'cloth'), (.40, .40, 'accent'))):          # hung about it
        for q in (-1, 1):
            a_ = m + [q * .28, math.sqrt(max(.02, .93 ** 2 - z * z)) * (1 if y > .6 or z > 0 else -1) * .96, z] if abs(z) < .90 else m + [q * .24, -.16, z * .94]; pan_ = s.joint('Hung%d%d' % (k, q > 0), a_, 'Snail'); s.move(pan_, 2.6 + .3 * k, None, k, rx=[0, 7, 0, -7]); s.tube([a_, a_ + [q * .10, -.16, 0]], .007, 'rope', n=3, bone=pan_); turned(s, [(.02, 0), (.10, -.05), (.115, -.14), (.07, -.19), (0, -.20)][::-1], w_, a_ + [q * .10, -.15, 0], n=9, bone=pan_)
    s.fx('sparkle', tuple(m + [0, .4, 0]), n=4, spread=1.0, rise=.5); s.fx('glints', (0, .1, -1.6), n=4, spread=.3, rise=.1)


# ------------------------------------------------------------------ life's
@prop('Hall', solid=.8, dens=28)
def PumpkinCottage(s):
    """First prize, any year you like: a pumpkin 2.5 across, with a door in it at +z, smoke coming out of its stalk, and a rabbit who only meant to look at it."""
    GROW.on(s); s.paint('pum', 'glaze', C('#f0903a')); s.paint('pum2', 'glaze', C('#d8742a')); s.paint('stk', 'plain', C('#7a8a4a'), brush=.2); fur(s, 'rab', '#d8c0a8'); s.paint('muz', 'velvet', C('#fff8f0')); n = 10; f = lambda a: 1 - .13 * abs(math.cos(a * n / 2)) ** 6; s.rings([[(math.cos(a) * r * f(a), y, math.sin(a) * r * f(a)) for a in np.linspace(0, TAU, 41)[:-1]] for y, r in ((0, .62), (.16, 1.0), (.55, 1.22), (1.0, 1.20), (1.38, .94), (1.56, .56), (1.50, .20))], 'pum', cap0=False, crease=70)
    s.tube(bend([(0, 1.46, 0), (.03, 1.76, .02), (.18, 2.02, .06), (.36, 2.06, .10)], 6), [(0, .22), (.4, .11), (1, .10)], 'stk', n=7, crease=40); s.ringtube((.37, 2.06, .10), .095, .025, 'stk', n=8, k=4, rot=(0, 90, 16)); s.fx('smoke', (.44, 2.10, .11), n=3, size=.17, rise=.9, alpha=.42); O = [(-.24, 0), (.24, 0)] + [(math.cos(a) * .24, .52 + math.sin(a) * .24) for a in np.linspace(0, math.pi, 8)]
    with s.at((0, .03, 1.06), (6, 0, 0)):
        layers(s, [(x * 1.28, y * 1.10) for x, y in O], [(0, -.34), (0, .10), (.03, .13)], 'woodx'); layers(s, O, [(0, .10), (0, .125)], 'glow'); d = s.joint('Door', (-.23, .36, .13)); s.move(d, 8.0, 2.8, ry=[0, -62, -68, -60, 0]); layers(s, O, [(0, .128), (0, .155), (.02, .168)], 'accent', bone=d); ball(s, (.16, .36, .18), .024, 'gold', n=6, k=4, bone=d); s.stamp('leaf', (0, .56, .168), .16, '#fff0a0', only='accent')
    turned(s, [(.36, 0), (.34, .035), (0, .04)], 'stone', (0, 0, 1.42), n=11, cap0=True); turned(s, [(.30, 0), (.28, .03), (0, .035)], 'stone', (.14, 0, 1.86), n=10, cap0=True)
    for k, a in enumerate((.42, 2.72)):
        r = 1.18 * f(a); y = .92
        with s.at((math.cos(a) * r * .97, y, math.sin(a) * r * .97), (4, 90 - math.degrees(a), 0)):
            layers(s, sized(oval(1, 1, 12), .25), [(0, -.20), (0, .06), (.02, .085)], 'woodx'); layers(s, sized(oval(1, 1, 12), .19), [(0, .05), (0, .078)], 'glow')
            if k == 0:
                head(s, (0, -.14, .08), .115, 'rab', muzzle='muz', ears='long', iris='#6a4a2a', name='Rab', snout_=.9, turn=(44, 18))
            else:
                [s.tube([p, q], .012, 'woody', n=4) for p, q in (((-.19, 0, .084), (.19, 0, .084)), ((0, -.19, .084), (0, .19, .084)))]
    for k, (a, L) in enumerate(((1.95, 1.5), (3.5, 1.35), (4.6, 1.5), (5.75, 1.3))):          # vines, and what's on them
        d, e = np.array([math.cos(a), 0, math.sin(a)]), np.array([-math.sin(a), 0, math.cos(a)]); P = bend([(0, 1.60, 0), d * .60 * f(a) + [0, 1.60, 0], d * 1.20 + [0, 1.02, 0], d * 1.24 + [0, .48, 0], d * 1.12 + e * .16 + [0, .06, 0], d * L + e * .34 + [0, .03, 0]], 12); s.tube(P, [(0, .04), (1, .014)], 'stem', n=5, crease=80); [blade(s, np.array(P[i]), np.array(P[i]) + d * .20 + e * .24 * (-1) ** i + [0, .05, 0], .28, 'leaf', .2, None, 3) for i in range(3, 12, 2)]; k % 2 == 0 and turned(s, [(.05, 0), (.14, .05), (.15, .12), (.08, .19), (0, .18)], 'pum2', np.array(P[-1]) * [1, 0, 1], n=9, cap0=True)
    s.fx('fireflies', (0, 1.2, .8), n=4, spread=1.3, rise=.7); s.fx('halo', (0, .5, 1.4), size=1.7, alpha=.36, colour='#ffd890'); s.fx('leaves', (0, 2.0, 0), n=2, spread=.9, rise=1.6)


# ------------------------------------------------------------------ the class where everything's weighed
@prop('Hall', solid=.6, dens=30)
def EvenPlank(s):
    """A plank over a stone, 3.4 m, a tortoise at one end of it and a feather at the other. It's as near level as makes no difference, which is the lesson."""
    EVEN.on(s); s.paint('st', 'stone', C('#d8c8a8'), crack=4.); s.paint('tor', 'glaze', C('#8aa850')); s.paint('sh', 'glaze', C('#9a6a3a')); s.paint('sh2', 'glaze', C('#d8a850')); s.paint('fea', 'velvet', C('#fff8ec')); s.paint('muz', 'velvet', C('#c8d890')); s.rings([[(math.cos(a) * r * 1.25, y, math.sin(a) * r) for a in np.linspace(0, TAU, 9)[:-1] + .3] for y, r in ((0, .62), (.16, .56), (.46, .34), (.66, .16), (.70, .05))], 'st', cap0=False, crease=28); [ball(s, (x, .05, z), (.18, .06, .14), 'leafy', n=7, k=4) for x, z in ((-.6, .3), (.5, -.42), (.62, .22))]
    b = s.joint('Plank', (0, .70, 0)); s.move(b, 7.0, None, rz=[0, 3.2, 0, -3.2]); s.tube([(0, .70, -.36), (0, .70, .36)], .060, 'gold', n=8); block(s, (0, .775, 0), (3.5, .07, .60), 'woodx', .02, bone=b); [block(s, (x, .815, 0), (.05, .014, .62), 'gold', .003, bone=b) for x in (-1.66, -.62, 0, .62, 1.66)]; [s.stamp(w, (x, .812, 0), .34, c, normal=(0, 1, 0), up=(0, 0, 1), only='woodx') for w, x, c in (('sun', -.98 + .66, '#d8703a'), ('moon', .98 - .66, '#5a5a9a'))]
    c = np.array([-1.18, .81, 0]); t = s.joint('Tort', c, 'Plank'); breathe(s, t, 5.0, .03); f = lambda a: 1 + .03 * math.cos(a * 6); s.rings([[tuple(c + [math.cos(a) * r * 1.06 * f(a), y, math.sin(a) * r * .86 * f(a)]) for a in np.linspace(0, TAU, 19)[:-1]] for y, r in ((.13, .40), (.17, .47), (.30, .42), (.45, .28), (.54, .10), (.555, .01))], ['sh2', 'sh', 'sh', 'sh', 'sh'], cap0=True, crease=60, bone=t); [layers(s, sized(oval(1, 1, 6), .12), [(0, -.02), (.02, .016)], 'sh2', c + [math.cos(a) * .27, .44, math.sin(a) * .22], (-90 + 32 * math.sin(a), 0, -32 * math.cos(a)), bone=t) for a in np.linspace(0, TAU, 7)[:-1]]; layers(s, sized(oval(1, 1, 6), .12), [(0, -.02), (.02, .012)], 'sh2', c + [0, .552, 0], (-90, 0, 0), bone=t); [s.tube([c + [x * .30, .15, z * .24], c + [x * .37, .0, z * .30]], [.085, .080], 'tor', n=7, bone=t) for x in (-1, 1) for z in (-1, 1)]
    h = s.joint('Head', c + [.34, .20, 0], 'Tort'); s.look(h, 5, 40, 14); s.move(h, 6.0, None, x=[0, .04, .05, .0], rz=[0, 5, 0, -5]); s.tube(bend([c + [.28, .18, 0], c + [.50, .22, 0], c + [.60, .36, 0]], 5), [(0, .090), (1, .075)], 'tor', n=8, crease=80, bone=h); ball(s, c + [.64, .42, 0], (.125, .105, .11), 'tor', n=11, k=7, bone=h); [ball(s, c + [.70, .46, q * .070], .028, 'eyew', n=7, k=4, bone=h) for q in (-1, 1)]; [ball(s, c + [.715, .462, q * .083], .015, 'ink', n=5, k=3, bone=h) for q in (-1, 1)]; s.tube([c + [.745, .375, -.05], c + [.768, .365, 0], c + [.745, .375, .05]], .007, 'ink', n=3, bone=h)
    p = np.array([1.24, .81, 0]); turned(s, [(.10, 0), (.20, .03), (.27, .10), (.25, .10), (.12, .045), (0, .045)], 'gold', p, n=15, cap0=True, bone=b); g = s.joint('Feather', p + [0, .06, 0], 'Plank'); s.move(g, 4.0, None, rz=[0, 6, 0, -6]); Q = bend([p + [-.20, .055, 0], p + [-.02, .16, .02], p + [.16, .42, .02], p + [.20, .74, -.02]], 8); s.tube(Q, [(0, .012), (1, .004)], 'gold', n=4, bone=g); [s.mesh([np.array(Q[1]) + [0, 0, 0], np.array(Q[3]) + [q * .10, -.02, q * .02], np.array(Q[5]) + [q * .11, .02, q * .02], np.array(Q[-1]) + [0, .06, 0], np.array(Q[5]), np.array(Q[3])], [(0, 1, 5), (1, 2, 4, 5), (2, 3, 4), (5, 1, 0), (5, 4, 2, 1), (4, 3, 2)], 'fea', orient=False, bone=g) for q in (-1, 1)]; s.fx('feathers', tuple(p + [0, .5, 0]), n=1, spread=.2, rise=.7); s.fx('sparkle', (0, .95, 0), n=4, spread=1.4, rise=.3); s.fx('glints', (0, .8, 0), n=3, spread=.3, rise=.4)


# ------------------------------------------------------------------ the music room
@prop('Hall', solid=.8, dens=34)
def MouseBand(s):
    """A bandstand on wheels, 2.6 x 1.6 (it plays to +z): four mice, a double bass bigger than two of them, and a set list they haven't agreed on."""
    PLAYS.on(s); [fur(s, 'm%d' % k, c) for k, c in enumerate(('#b8a8b8', '#a87a5a', '#e8d8c8', '#6a6478'))]; s.paint('muz', 'velvet', C('#ffe8e0')); s.paint('drum', 'glaze', C('#d83a4a')); s.paint('bass', 'glaze', C('#b0622e')); W, D = 2.5, 1.45
    block(s, (0, .36, 0), (W, .09, D), 'planky', .015); block(s, (0, .27, D / 2 - .04), (W - .10, .20, .05), 'cloth', .01); block(s, (0, .27, -D / 2 + .04), (W - .10, .20, .05), 'cloth', .01); [block(s, (q * (W / 2 - .07), .27, 0), (.05, .20, D - .12), 'cloth', .01) for q in (-1, 1)]; [ball(s, (x, .28, D / 2 + .0), .036, 'glow', n=7, k=4) for x in np.linspace(-1.08, 1.08, 9)]
    for x in (-.86, .86):
        for z in (-1, 1):
            with s.at((x, .19, z * (D / 2 + .035)), (0, 90, 0)):
                s.ringtube((0, 0, 0), .165, .028, 'gold', n=13, k=5, rot=(0, 90, 0)); [s.tube([(0, -math.sin(a) * .16, -math.cos(a) * .16), (0, math.sin(a) * .16, math.cos(a) * .16)], .012, 'woodx', n=4) for a in (0, .785, 1.57, 2.36)]; s.tube([(-.05, 0, 0), (.05, 0, 0)], .035, 'gold', n=7)
    [s.tube([(q * (W / 2 - .10), .40, -D / 2 + .10), (q * (W / 2 - .10), 2.02, -D / 2 + .10)], .030, 'gold', n=6) for q in (-1, 1)]; P = bend([(-W / 2 + .10, 2.0, -D / 2 + .10), (-.6, 1.86, -D / 2 + .14), (0, 2.02, -D / 2 + .10), (.6, 1.86, -D / 2 + .14), (W / 2 - .10, 2.0, -D / 2 + .10)], 13); s.tube(P, .012, 'rope', n=4); [layers(s, [(-.09, .01), (.09, .01), (0, -.19)], [(0, -.004), (0, .004)], ('cloth2', 'accent', 'cloth')[k % 3], np.array(P[k])) for k in range(1, len(P) - 1)]
    # the bass, and who's got their arms round it
    c = np.array([-.86, .405, .10]); g = s.joint('Bass', c); s.move(g, 2.4, None, rz=[4, 8, 4, 0]); O = loop([(0, -.02), (.20, .02), (.25, .18), (.15, .34), (.20, .50), (.10, .60), (0, .61), (-.10, .60), (-.20, .50), (-.15, .34), (-.25, .18), (-.20, .02)], 2)
    with s.at(c + [0, .10, 0], (-7, 0, 0), bone=g):
        layers(s, O, [(.01, -.075), (0, -.06), (0, .06), (.01, .075)], 'bass'); s.tube([(0, .56, .05), (0, 1.22, .03)], .032, 'darkz', n=6); curl(s, (0, 1.27, .02), .055, .035, 'bass', turns=1.2, rot=(0, 90, 0)); [s.tube([(x, .16, .085), (x, .50, .092), (x * .8, 1.20, .068)], .0035, 'steel', n=3) for x in (-.024, 0, .024)]; block(s, (0, .22, .082), (.12, .035, .02), 'woodt', .003); s.tube([(0, -.02, 0), (0, -.105, .012)], .014, 'iron', n=4)
    b, h = sitter(s, (-.90, .405, -.24), .17, 'm1', ears='round', name='MBass', face=8, arms=False, ear=1.3); q = s.joint('Pluck', (-.76, .72, -.16), 'MBass'); s.move(q, 1.2, None, rx=[0, 14, 0, 14, -6]); s.tube([(-.77, .70, -.18), (-.68, .68, .06), (-.80, .74, .19)], [.050, .036, .030], 'm1', n=6, bone=q, crease=80); s.tube([(-1.03, .70, -.18), (-1.06, .96, .0), (-.91, 1.12, .10)], [.050, .036, .030], 'm1', n=6, bone=b, crease=80)
    # drums
    d = np.array([.20, .405, -.24]); turned(s, [(.27, -.13), (.28, -.10), (.28, .10), (.27, .13)], 'drum', d + [0, .285, .12], rot=(90, 0, 0), n=16, cap0=True); layers(s, sized(oval(1, 1, 16), .255), [(0, 0), (0, .012)], 'blank', d + [0, .285, .245]); s.ringtube(d + [0, .285, .25], .268, .018, 'gold', n=16, k=4); s.stamp('star', tuple(d + [0, .285, .257]), .26, '#d83a4a', only='blank'); [s.tube([d + [q * .16, .06, .12], d + [q * .24, .0, .14]], .018, 'gold', n=4) for q in (-1, 1)]; [(turned(s, [(.115, 0), (.12, .02), (.12, .12), (.115, .14), (0, .14)], 'drum', d + [q * .34, .30, .06], n=12, cap0=True), s.tube([d + [q * .34, 0, .06], d + [q * .34, .31, .06]], .014, 'gold', n=4)) for q in (-1, 1)]; y = s.joint('Hat', d + [.52, .62, -.10]); s.move(y, .8, .4, rx=[0, 14, -10, 6, 0]); s.tube([d + [.52, 0, -.10], d + [.52, .64, -.10]], .010, 'gold', n=4); turned(s, [(.155, .60), (.03, .632), (0, .634)], 'gold', d + [.52, 0, -.10], n=13, bone=y)
    b, h = sitter(s, d + [0, .20, -.26], .16, 'm3', ears='round', name='MDrum', face=0, arms=False, ear=1.3); block(s, d + [0, .10, -.26], (.24, .20, .22), 'woodx', .01)
    for q in (-1, 1):
        j = s.joint('Stick%d' % (q > 0), d + [q * .13, .46, -.22], 'MDrum'); s.move(j, .8, None, .4 * (q > 0), rx=[0, 34, 4, 0]); s.tube([d + [q * .11, .47, -.24], d + [q * .25, .46, -.10]], [.044, .030], 'm3', n=6, bone=j); s.tube([d + [q * .25, .46, -.10], d + [q * .32, .54, .10]], .010, 'woodt', n=4, bone=j)
    # horn, and the one with the stick
    b, h = sitter(s, (.98, .405, -.10), .165, 'm0', ears='round', name='MHorn', face=-10, arms=False, ear=1.3); j = s.joint('Horn', (.98, .84, .06), 'MHorn'); s.move(j, 2.4, None, rx=[0, -12, -4, -14, 0]); s.tube([(.965, .825, .10), (.94, .84, .40), (.935, .85, .52)], [(0, .012), (.8, .020), (1, .075)], 'gold', n=9, bone=j); s.ringtube((.95, .79, .28), .05, .011, 'gold', n=9, k=4, rot=(0, 86, 0), bone=j); [s.tube([(.98 + q * .06, .68, -.08), (.98 + q * .12, .72, .10), (.955, .815, .27)], [.055, .040, .030], 'm0', n=6, bone=j, crease=80) for q in (-1, 1)]; s.fx('notes', (.93, .88, .56), 'Horn', n=2, size=.14, rise=.6)
    b, h = sitter(s, (.52, .405, .42), .15, 'm2', ears='round', name='MLead', face=205, arms=False, ear=1.3); j = s.joint('Baton', (.42, .67, .38), 'MLead'); s.move(j, 1.2, None, rz=[0, 26, 0, -20], rx=[0, -12, 0, 12]); s.tube([(.47, .64, .40), (.39, .68, .36), (.30, .74, .30)], [.050, .044, .030], 'm2', n=6, bone=j); s.tube([(.30, .74, .30), (.20, .94, .20)], .006, 'white', n=3, bone=j); s.tube([(.63, .665, .46), (.70, .62, .36)], [.042, .030], 'm2', n=6, bone=b)
    s.fx('notes', (0, 1.5, 0), n=3, spread=1.0, rise=.7); s.fx('halo', (0, .9, .6), size=2.8, alpha=.30, colour='#ffe0a0')


# ------------------------------------------------------------------ the studio
@prop('Hall', solid=.7, dens=66)
def GreatCanvas(s):
    """The big one, 3.1 across and 3 high (you see it from +z): it's going to be the castle, once the mouse on the plank gets to the other side of it."""
    ARTS.on(s); s.paint('cv', 'paper', C('#fffaf0')); fur(s, 'mou', '#c8b0a0'); s.paint('muz', 'velvet', C('#ffe8e0')); W, H, y0 = 3.0, 2.05, .62; [s.tube([(x, .03, z1), (x * .62, 2.98, z0)], .050, 'woody', n=6) for x, z0, z1 in ((-1.22, -.04, .22), (1.22, -.04, .22))]; s.tube([(0, .03, -.95), (0, 2.72, -.10)], .050, 'woody', n=6); s.tube([(-1.30, .50, .20), (1.30, .50, .20)], .045, 'woodx', n=6); block(s, (0, .575, .24), (2.9, .05, .18), 'woodx', .012); s.tube([(-.80, 2.86, -.03), (.80, 2.86, -.03)], .040, 'woodx', n=6)
    with s.at((0, y0, .19), (-5.4, 0, 0)):
        layers(s, [(-W / 2, 0), (W / 2, 0), (W / 2, H), (-W / 2, H)], [(0, -.03), (0, .025)], 'cv'); [s.tube([(q * W / 2, 0, -.005), (q * W / 2, H, -.005)], .022, 'woodt', n=4) for q in (-1, 1)]; [s.tube([(-W / 2, y, -.005), (W / 2, y, -.005)], .022, 'woodt', n=4) for y in (0, H)]
    def pic(T, names):                                   # how far it's got
        on = T.mat == names.index('cv'); x, y = T.P[:, 0], (T.P[:, 1] - y0); done = x < .50 + .16 * np.sin(y * 7) + .06 * np.sin(y * 31); a = np.clip(y / H, 0, 1)[:, None]; m = C('#ff9a7a') * (1 - a) + C('#4a4ab0') * a; m = np.where(((np.sin(x * 5 + y * 9) + np.sin(x * 11 - y * 5)) > 1.25)[:, None] & (a > .45), C('#ffc8b0'), m); m = np.where((np.hypot(x + .92, y - 1.52) < .22)[:, None], C('#fff0b0'), m); hill = y < .52 + .13 * np.sin(x * 2.2 + .6); m = np.where(hill[:, None], C('#4a7a5a'), m); m = np.where((y < .30 + .09 * np.sin(x * 3.1 + 2))[:, None], C('#6aa858'), m); sky = ~hill
        for cx, w, h, roof in ((-.62, .15, 1.02, '#c8506a'), (-.30, .20, 1.34, '#5a5ad0'), (.02, .14, 1.10, '#c8506a'), (.26, .22, .84, '#5a5ad0')):
            m = np.where(((np.abs(x - cx) < w / 2) & (y < h) & sky)[:, None], C('#f0d8d8') * (.92 + .08 * (x > cx))[:, None], m); m = np.where(((np.abs(x - cx) < w * .72 * (1 - (y - h) / .30)) & (y >= h) & (y < h + .30))[:, None], C(roof), m); m = np.where(((np.abs(x - cx) < .028) & (np.abs(y - h * .84) < .05) & sky)[:, None], C('#ffd860'), m)
        sk = ~done & ((np.abs(y - .62 - .10 * np.sin(x * 2.2 + .6)) < .012) | (np.abs(np.abs(x - .86) - .11) < .010) & (y > .60) & (y < 1.12) | (np.abs(np.abs(x - .86) - .16 * (1 - (y - 1.12) / .30)) < .012) & (y > 1.12) & (y < 1.42)); T.rgb[on] = np.where(done[:, None], m, np.where(sk[:, None], C('#8a8a9a'), C('#fffaf0')))[on]
    s.decal(pic); k = s.joint('Plank', (.62, 2.92, .30)); s.move(k, 14.0, None, x=[0, -.10, .06, 0], y=[0, -.10, -.34, -.12]); z = .42
    b0 = np.array([.52, 1.62, z]); [s.tube([(.52 + q * .34, 2.86, -.01), (.52 + q * .34, 2.90, z)], .020, 'gold', n=5) for q in (-1, 1)]; [s.tube([(.52 + q * .34, 2.89, z), b0 + [q * .34, .0, 0]], .009, 'rope', n=3) for q in (-1, 1)]; s.tube([(.80 - 0, 2.86, -.03), (.92, 2.86, -.03)], .040, 'woodx', n=6); block(s, b0, (.86, .035, .24), 'woodt', .006); b, h = sitter(s, b0 + [.10, .017, .02], .13, 'mou', ears='round', name='Mouse', face=198, arms=False, ear=1.35, legs_=False); j = s.joint('Arm', b0 + [.0, .24, -.02], 'Mouse'); s.move(j, 2.2, None, rz=[0, 22, -6, 18, 0], rx=[0, 6, 0, -6]); s.tube([b0 + [.01, .24, .0], b0 + [-.10, .28, -.06]], [.034, .026], 'mou', n=6, bone=j); s.tube([b0 + [-.04, .24, -.03], b0 + [-.22, .37, -.15]], .010, 'woody', n=4, bone=j); s.tube([b0 + [-.22, .37, -.15], b0 + [-.27, .405, -.185]], [(0, .020), (1, .006)], 'cloth', n=6, bone=j); turned(s, [(.05, 0), (.055, .09), (.045, .09), (.04, .02), (0, .02)], 'cloth2', b0 + [-.24, .017, .02], n=8, cap0=True)
    for k_, (x, zz, m) in enumerate(((-.95, .52, 'cloth'), (-.68, .60, 'cloth2'), (-.40, .50, 'accent'), (.95, .58, 'leaf'), (.70, .50, 'white'))):          # pots at its foot
        p = np.array([x, 0, zz]); turned(s, [(.10, 0), (.115, .17), (.12, .18), (.10, .18), (.095, .145), (0, .145)], 'iron', p, n=11, cap0=True); turned(s, [(.098, .146), (0, .150)], m, p, n=11); s.tube([p + [.02, .14, 0], p + [.12, .36, .03]], .010, 'woody', n=4); s.tube([p + [.12, .36, .03], p + [.145, .42, .04]], [.018, .006], m, n=5); ball(s, p + [.17, .008, .09], (.09, .010, .06), m, n=8, k=3)
    s.fx('sparkle', (.2, 1.9, .4), n=4, spread=.3, rise=.3, colour='#ffb0d0'); s.fx('drips', tuple(b0 + [-.24, .0, .1]), n=1, spread=.02, rise=1.4, colour='#4ab0d8')


@prop('Hall', solid=.8, dens=32)
def HalfDragon(s):
    """A dragon, 2.4 m high, or half of one: the back of it's still a block of marble. The badger says he isn't carving it, he's letting it out."""
    ARTS.on(s); s.paint('mb', 'marble', C('#f0e8f0')); s.paint('rough', 'stone', C('#d0c4d4'), crack=2.5); fur(s, 'bad', '#8a8494'); s.paint('muz', 'velvet', C('#ffffff')); s.paint('apron', 'leather', C('#b0744a')); turned(s, [(1.0, 0), (1.0, .10), (.94, .13), (0, .13)], 'woodx', n=8, crease=20, rot=(0, 22.5, 0)); r = np.random.default_rng(5); s.rings([[(x * (1 + .05 * math.sin(k * 3 + i)), y, -.22 + z * (1 + .05 * math.cos(k * 2 + i * 1.7))) for i, (x, z) in enumerate(((-.62, -.40), (-.10, -.46), (.60, -.38), (.66, .10), (.52, .40), (0, .44), (-.56, .36), (-.68, .0)))] for k, y in enumerate((.12, .52, .96, 1.36, 1.52))], 'rough', crease=20)
    b = s.joint('Dragon', (0, 1.0, 0)); breathe(s, b, 6.0, .012); P = bend([(0, .30, .10), (.02, .74, .36), (0, 1.30, .30), (-.04, 1.76, .30), (.0, 2.02, .56)], 11); s.tube(P, [(0, .42), (.3, .40), (.6, .24), (1, .15)], 'mb', n=11, crease=80, bone=b); g = lambda k: float(np.interp(k / 10, (0, .3, .6, 1), (.42, .40, .24, .15))); [ball(s, np.array(P[k]) + [0, 0, g(k) * .80], (.20 - .012 * k, .080, .13), 'mb', n=9, k=5, bone=b) for k in range(1, 8)]; [s.tube([np.array(P[k]) + [0, 0, -g(k) * .62], np.array(P[k]) + [0, .13, -g(k) - .16]], [(0, .08), (1, .008)], 'mb', n=5, bone=b) for k in range(6, 11)]
    h = s.joint('Head', P[-1], 'Dragon'); s.look(h, 5, 14, 6); c = np.array(P[-1]); ball(s, c + [0, .06, .06], (.21, .185, .24), 'mb', n=13, k=8, bone=h); s.tube([c + [0, .03, .20], c + [0, -.02, .52]], [(0, .155), (1, .105)], 'mb', n=9, flat=(1, .72), bone=h); [ball(s, c + [q * .05, .045, .545], .026, 'mb', n=6, k=4, bone=h) for q in (-1, 1)]; [(s.tube(bend([c + [q * .10, .20, -.02], c + [q * .24, .38, -.16], c + [q * .22, .56, -.34]], 5), [(0, .055), (1, .010)], 'mb', n=6, bone=h, crease=80), ball(s, c + [q * .125, .125, .215], (.040, .034, .036), 'mb', n=7, k=5, bone=h), s.tube([c + [q * .08, .19, .24], c + [q * .19, .185, .16]], .024, 'mb', n=5, bone=h)) for q in (-1, 1)]; s.tube([c + [q * .10, -.055, .50] for q in (-1, 0, 1)], .010, 'rough', n=4, bone=h)
    [s.tube(bend([(q * .30, .90, .40), (q * .52, .66, .62), (q * .40, .22, .74)], 5), [(0, .17), (.5, .13), (1, .11)], 'mb', n=8, crease=80, bone=b) for q in (-1, 1)]; [[ball(s, (q * .40 + d * .07, .18, .88), (.045, .055, .10), 'mb', n=7, k=4) for d in (-1, 0, 1)] for q in (-1, 1)]; W_ = [(.30, 1.20, -.02), (.92, 1.98, -.20), (1.36, 1.86, -.34), (1.10, 1.52, -.26), (1.16, 1.16, -.24), (.80, 1.12, -.12), (.58, .86, -.02)]; s.mesh([np.array(p) + [0, 0, z] for z in (.035, -.035) for p in W_], [(0, 6, 5, 4, 3, 2, 1), (7, 8, 9, 10, 11, 12, 13)] + [(i, (i + 1) % 7, (i + 1) % 7 + 7, i + 7) for i in range(7)], 'mb', orient=False, crease=30, bone=b); [s.tube([W_[0], np.array(W_[1]) * .5 + np.array(W_[0]) * .5 + [0, .05, 0], W_[1], W_[i]], [.07, .06, .045, .018], 'mb', n=5, bone=b) for i in (2, 4, 6)]
    e = np.array([-1.02, .0, .52]); block(s, e + [0, .30, 0], (.44, .60, .40), 'planky', .012); [block(s, e + [0, y, .205], (.46, .05, .02), 'woodx', .004) for y in (.10, .50)]; k, hd = sitter(s, e + [0, .60, 0], .175, 'bad', ears='round', name='Badger', face=62, arms=False)
    with s.at(e + [0, .60, 0], (0, 62, 0), bone=k):      # stripes, an apron, a mallet and a chisel
        layers(s, [(-.11, -.13), (.11, -.13), (.10, .11), (-.10, .11)], [(0, 0), (0, .014)], 'apron', (0, .17, .178), (-10, 0, 0)); s.tube([(-.13, .27, .05), (-.24, .30, .22), (-.18, .40, .40)], [.048, .038, .034], 'bad', n=6, crease=80); s.tube([(-.20, .35, .38), (-.10, .46, .56)], [.016, .010], 'steel', n=5); m = s.joint('Mallet', (.14, .28, .05), 'Badger'); s.move(m, 1.5, None, rx=[0, -46, -50, 14, 0]); s.tube([(.06, .25, .03), (.24, .36, .14), (.17, .54, .22)], [.060, .042, .036], 'bad', n=6, crease=80, bone=m); s.tube([(.17, .50, .20), (.14, .68, .27)], .014, 'woody', n=4, bone=m); s.tube([(.13, .70, .17), (.13, .70, .38)], .055, 'woodx', n=8, bone=m)
    for k_ in range(15):                                 # what wasn't dragon
        a, q = r.uniform(0, 6.3), r.uniform(.72, 1.35); w = r.uniform(.035, .085); boulder(s, (math.cos(a) * q, (.13 if q < .92 else 0) + w * .4, math.sin(a) * q), (w, w * .7, w), 'rough', seed=k_, n=6, k=4, rough=.3)
    s.fx('dust', (0, 1.2, .6), n=5, spread=.6, rise=.5, colour='#f0e8f0'); s.fx('crumbs', (-.6, 1.0, .6), n=5, spread=.12, rise=.2, colour='#f0e8f0'); s.fx('sparkle', tuple(c + [0, .1, .3]), 'Head', n=3, spread=.2, rise=.2)


# ------------------------------------------------------------------ under the great tree
@prop('Hall', solid=True, dens=30)
def CommonsFount(s):
    """The fountain under the Starfall Crystal, 8.8 m across and 3 high: four of the old staff in marble, each still pouring out a jug, and over their heads a bowl that fills up with whatever the crystal lets fall."""
    from hall_stars import SKY
    from hall_wardens import _moon
    SKY.on(s); s.paint('mb', 'plain', C('#f0e6ee'), brush=.14); s.paint('mb2', 'plain', C('#d0c2dc'), brush=.18); s.paint('band', 'glaze', C('#3a5ab0')); s.paint('wat', 'glaze', C('#5ab8e8')); s.paint('fall', 'glass', C('#c8f0ff'), glow=.55); s.paint('milk', 'glow', C('#a8c8ff'), hot=C('#ffffff')); N = 24
    with fully(s):
        s.rings([s.ring((0, y, 0), q, q, N) for q, y in ((4.40, 0), (4.40, .10), (4.24, .16), (4.20, .52), (4.36, .60), (4.36, .72), (3.80, .72), (3.80, .60), (3.88, .30))], ['mb2', 'mb2', 'band', 'mb', 'mb', 'mb', 'mb2', 'mb2'], cap0=False, cap1=False, crease=24)
        w = s.joint('Water', (0, .52, 0)); s.move(w, 5.0, None, y=[0, .015, 0, -.012]); A = [TAU * k / N for k in range(N)]; s.mesh([(math.cos(a) * q, .52, math.sin(a) * q) for q in (3.90, 2.7, 1.5) for a in A], [(j * N + (k + 1) % N, j * N + k, (j + 1) * N + k, (j + 1) * N + (k + 1) % N) for j in range(2) for k in range(N)], 'wat', orient=False, bone=w, crease=80)
        s.rings([s.ring((0, y, 0), q, q, 16) for q, y in ((1.66, .40), (1.62, .86), (1.72, .92), (1.72, 1.02), (.70, 1.04))], ['mb2', 'mb', 'mb', 'mb2'], cap0=False, cap1=False, crease=24)
    for k in range(12):                                  # round the outside: a moon, a star
        a = TAU * k / 12 + TAU / 24; layers(s, sized(star(1, .48) if k % 2 else [(x, y) for x, y in _moon()], .135), [(0, -.03), (.008, .022)], 'gold', (math.cos(a) * 4.205, .34, math.sin(a) * 4.205), (0, 90 - math.degrees(a), 0))
    turned(s, [(.46, 1.0), (.34, 1.20), (.26, 1.60), (.30, 1.96), (.52, 2.10), (1.10, 2.34), (1.38, 2.62), (1.42, 2.72), (1.32, 2.72), (1.00, 2.48), (0, 2.40)], 'mb', n=18, crease=50); s.mesh([(math.cos(TAU * k / 16) * 1.16, 2.60, math.sin(TAU * k / 16) * 1.16) for k in range(16)] + [(0, 2.61, 0)], [((k + 1) % 16, k, 16) for k in range(16)], 'milk', orient=False); [layers(s, sized(star(1, .5), .10), [(0, -.03), (.006, .016)], 'gold', (math.cos(a) * 1.415, 2.64, math.sin(a) * 1.415), (-20, 90 - math.degrees(a), 0)) for a in np.linspace(0, TAU, 9)[:-1]]
    for k, (who, ears, face) in enumerate((('Bear', 'round', 45), ('Hare', 'long', 135), ('Fox', 'point', 225), ('Mouse', 'round', 315))):
        d = np.array([math.sin(math.radians(face)), 0, math.cos(math.radians(face))]); p = d * 1.16 + [0, 1.02, 0]; r = (.27, .24, .25, .23)[k]; b, h = sitter(s, tuple(p), r, 'mb', belly='mb2', ears=ears, name=who, face=face, arms=False, iris='#5a7ad0', ear=1.35 if who == 'Mouse' else 1.0, nose='mb2')
        with s.at(tuple(p), (0, face, 0), bone=b):       # a jug, tipped
            [s.tube([(q * r * .55, r * 1.50, 0), (q * r * 1.05, r * 1.18, r * .55), (q * r * .52, r * 1.25, r * 1.10)], [r * .30, r * .25, r * .21], 'mb', n=7, crease=80) for q in (-1, 1)]
            with s.at((0, r * 1.22, r * 1.18), (64, 0, 0)):
                turned(s, [(r * .22, -r * .62), (r * .46, -r * .34), (r * .50, 0), (r * .30, r * .40), (r * .26, r * .56), (r * .36, r * .70), (r * .26, r * .66), (0, r * .52)], 'gold', n=11, cap0=True)
        q = p + d * (r * 1.76) + [0, r * 1.42, 0]; e = p + d * (r * 1.76 + .62) + [0, -.50, 0]; m = (q + e) / 2 + d * .10 + [0, .20, 0]; s.tube(bend([q - d * .05, m, e], 6), [(0, .050), (.5, .062), (1, .085)], 'fall', n=6, crease=80); s.fx('splash', tuple(e + [0, .06, 0]), n=1, size=.55); s.fx('ring', tuple(e + [0, .045, 0]), n=2, size=1.5, life=2.2, alpha=.5); s.fx('drips', tuple(m), n=3, spread=.12, rise=.7)
    for k in range(4):                                   # and what runs over the bowl
        a = math.radians(90 * k); d = np.array([math.sin(a), 0, math.cos(a)]); s.tube(bend([d * 1.30 + [0, 2.74, 0], d * 1.50 + [0, 2.60, 0], d * 1.66 + [0, 1.70, 0], d * 1.80 + [0, .50, 0]], 7), [(0, .06), (.3, .055), (1, .09)], 'milk', n=5, crease=80); s.fx('splash', tuple(d * 1.80 + [0, .58, 0]), n=1, size=.5, colour='#c8dcff')
    s.fx('halo', (0, 2.9, 0), size=4.2, alpha=.42, colour='#a8c8ff'); s.fx('glints', (0, 3.0, 0), n=8, spread=1.0, rise=1.6, colour='#dfeaff'); s.fx('stars', (0, 2.8, 0), n=4, spread=.9, rise=1.0); r_ = np.random.default_rng(3)
    for k in range(9):                                   # wishes, at the bottom of it (or as near as anybody can see)
        a, q = r_.uniform(0, TAU), r_.uniform(2.4, 3.6); ball(s, (math.cos(a) * q, .532, math.sin(a) * q), (.075, .010, .075), 'gold', n=7, k=3, bone=w)
    for k, (a, q) in enumerate(((.6, 2.9), (2.3, 3.2), (3.9, 2.8), (5.3, 3.1))):          # lilies, and a duck who comes with the place
        c = np.array([math.cos(a) * q, .519, math.sin(a) * q]); b = s.joint('Lily%d' % k, tuple(c), 'Water'); s.move(b, 5.0, None, .6 * k, ry=[0, 8, 0, -8]); T = np.linspace(a + .3, a + TAU - .3, 11); V = [c + [math.cos(t) * .30, .010, math.sin(t) * .30] for t in T] + [c]; s.mesh(V, [(j + 1, j, 11) for j in range(10)], 'leaf', orient=False, bone=b)
        [blade(s, c + [math.cos(t) * .02, -.002, math.sin(t) * .02], c + [math.cos(t) * .13, .09, math.sin(t) * .13], .085, 'accent' if k % 2 else 'cloth2', .25, b, 3) for t in np.linspace(0, TAU, 7)[:-1]]
    s.paint('duck', 'velvet', C('#ffe07a')); s.paint('beak', 'glaze', C('#ff9a3a')); j = s.joint('Duck', (0, .53, 0)); s.move(j, 46.0, None, ry=[0, -360]); p = np.array([2.35, .50, 0]); ball(s, tuple(p + [0, .09, 0]), (.13, .10, .19), 'duck', n=10, k=6, bone=j); ball(s, tuple(p + [0, .245, .13]), (.092, .088, .092), 'duck', n=9, k=6, bone=j); s.tube([p + [0, .24, .20], p + [0, .228, .285]], [.036, .024], 'beak', n=6, flat=(1.3, .5), bone=j); [ball(s, tuple(p + [q * .055, .27, .185]), .014, 'ink', n=5, k=3, bone=j) for q in (-1, 1)]; s.tube([p + [0, .12, -.15], p + [0, .21, -.24]], [(0, .065), (1, .01)], 'duck', n=5, bone=j)


@prop('Hall', n=2)
def StallBook(s, i):
    """A book on a counter, not for sale: 0 open, and it's turning its own pages, 1 shut, and it would rather stay so."""
    READ.on(s)
    if i == 0:
        block(s, (0, .012, 0), (.52, .024, .36), 'accent', .004)
        for q in (-1, 1):
            s.sheet(lambda u, v, q=q: np.array([q * (.004 + .238 * u), .026 + .038 * math.sin(min(1, u * 1.6) * math.pi * .5) * (1 - u * .55), (v - .5) * .33]), 5, 2, .016, 'page', crease=60)
        j = s.joint('Leaf', (0, .036, 0)); s.move(j, 6.0, 1.6, rz=[0, 60, 120, 172, 176]); s.sheet(lambda u, v: np.array([.232 * u - .004, .036 + .042 * math.sin(min(1, u * 1.6) * math.pi * .5) * (1 - u * .55), (v - .5) * .32]), 5, 2, .004, 'page', crease=60, bone=j); s.fx('glints', (0, .10, 0), n=3, spread=.16, rise=.3, near=2.4)
    else:
        block(s, (0, .008, 0), (.34, .016, .26), 'cloth', .004); block(s, (.006, .047, 0), (.316, .066, .236), 'page', .004); j = s.joint('Lid', (-.168, .082, 0)); s.move(j, 5.0, .7, rz=[0, 7, 1, 9, 0]); block(s, (0, .088, 0), (.34, .016, .26), 'cloth', .004, bone=j); s.tube([(-.168, .012, -.128), (-.168, .012, .128)], .008, 'cloth', n=4); s.tube([(-.170, .048, -.126), (-.170, .048, .126)], .040, 'cloth', n=7, flat=(.35, 1)); [ball(s, (x, .098, z), (.022, .006, .022), 'gold', n=5, k=3, bone=j) for x in (-.14, .14) for z in (-.10, .10)]; layers(s, sized(oval(1, 1, 10), .058, .040), [(0, 0), (.004, .012)], 'eyew', (0, .097, 0), (-90, 0, 0), bone=j); ball(s, (0, .110, 0), (.020, .006, .024), 'accent', n=7, k=3, bone=j); ball(s, (0, .114, 0), (.008, .004, .018), 'ink', n=5, k=3, bone=j); s.tube([(.166, .02, 0), (.182, .055, 0), (.166, .092, 0)], .010, 'gold', n=4)
