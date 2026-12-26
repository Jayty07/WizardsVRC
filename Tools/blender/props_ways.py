"""What the streets have of their own (family Ways): the seal let into each one's paving wherever a duel may form, and the great things you steer by, one or two a street (way_*.py puts them where they stand)."""
import math

import numpy as np
from shapely import contains_xy
from shapely.geometry import LineString, Polygon

from props import prop
from land import hole, panel
from psxkit.paint import C
from psxkit.sculpt import bend, curve, lerp, vec

F = 'Ways'
TAU = math.tau
SEALS = ('LanternRow', 'SunpetalGardens', 'TidewatchDocks', 'KilnStreet', 'ThornhollowGrove', 'HollowKeep', 'TumbleweedRow', 'CoyoteGulch', 'CopperbottomMine', 'IronLineRailyard', 'ThunderMesa', 'LonesomeBend', 'SprocketRow', 'Rustworks', 'FusewickCanals', 'GlimmerMile', 'DeepSeams', 'HighrollerHeights')
SEAL_R, SEAL_N = 2.3, 24


# ------------------------------------------------------------------ the seals: pictures in small stones, 4.6 m across, flush with the road
def star(n, a, b, turn=0.0, x=0, y=0):
    return Polygon([(x + (a if k % 2 == 0 else b) * math.sin(turn + k * math.pi / n), y + (a if k % 2 == 0 else b) * math.cos(turn + k * math.pi / n)) for k in range(2 * n)])


def disc(x, y, r):
    return LineString([(x, y), (x + 1e-4, y)]).buffer(r)


def line(pts, w):
    return LineString(pts).buffer(w / 2)


def turned(p, a):
    from shapely.affinity import rotate
    return rotate(p, a, origin=(0, 0))


def gear(n, r, x=0, y=0, t=0.0, tooth=.2):
    return Polygon([(x + q * math.sin(t + (k + d) * TAU / n), y + q * math.cos(t + (k + d) * TAU / n)) for k in range(n) for d, q in ((-.30, r), (-.20, r + tooth), (.20, r + tooth), (.30, r))]).difference(disc(x, y, r * .42))


def seal_art(i):
    """(field, [(shape, colour)...]) for each street, in the circle of radius 1.45 at its heart. y up the picture."""
    GOLD, PALE, INK, RED, BLUE, GREEN, TEAL = (.98, .78, .34), (.96, .92, .82), (.16, .13, .20), (.80, .28, .22), (.26, .40, .70), (.40, .62, .34), (.26, .58, .60); L = lambda *p: line(p, .16)
    flame = Polygon([(0, 1.25), (.30, .72), (.52, .22), (.46, -.22), (.20, -.52), (-.20, -.52), (-.48, -.20), (-.44, .20), (-.16, .42), (-.12, .86)]); drop = Polygon([(0, .95), (.34, .32), (.46, -.08), (.34, -.42), (0, -.58), (-.34, -.42), (-.46, -.08), (-.34, .32)])
    A = [
        ((.36, .24, .46), [(Polygon([(-.62, -.62), (.62, -.62), (.74, .62), (-.74, .62)]), INK), (Polygon([(-.92, .60), (.92, .60), (0, 1.32)]), GOLD), (Polygon([(-.80, -.86), (.80, -.86), (.66, -.60), (-.66, -.60)]), GOLD), (flame.buffer(-.02), (1, .62, .24)), (disc(0, -.18, .26), PALE), (L((-.62, -.62), (-.74, .62)), GOLD), (L((.62, -.62), (.74, .62)), GOLD)]),          # a lantern
        ((.34, .56, .32), [(star(12, 1.32, .72), GOLD), (disc(0, 0, .60), (.52, .32, .18)), (star(8, .40, .22), (.98, .62, .30))]),          # a sunflower
        ((.20, .40, .58), [(L((0, 1.0), (0, -1.05)), PALE), (disc(0, 1.05, .26).difference(disc(0, 1.05, .12)), GOLD), (L((-.46, .62), (.46, .62)), GOLD), (Polygon([(1.10 * math.cos(a), -.05 + 1.10 * math.sin(a)) for a in np.linspace(-.35, -2.79, 12)] + [(.86 * math.cos(a), -.05 + .86 * math.sin(a)) for a in np.linspace(-2.79, -.35, 12)]), PALE), (star(3, .30, .15, 1.0, 1.0, -.38), PALE), (star(3, .30, .15, -1.0, -1.0, -.38), PALE)]),          # an anchor
        ((.34, .22, .22), [(flame.buffer(.12), RED), (flame.buffer(-.10), (1, .62, .22)), (Polygon([(-.80, -.62), (.80, -.62), (.56, -.86), (.30, -.92), (.42, -1.22), (-.42, -1.22), (-.30, -.92), (-.56, -.86)]), PALE)]),          # a fire on an anvil
        ((.22, .38, .28), [(turned(Polygon([(0, 1.25), (.22, .86), (.52, .86), (.42, .48), (.74, .34), (.46, .02), (.70, -.24), (.32, -.34), (.10, -.86), (-.10, -.86), (-.32, -.34), (-.70, -.24), (-.46, .02), (-.74, .34), (-.42, .48), (-.52, .86), (-.22, .86)]), 0), (.62, .76, .36)), (L((0, 1.0), (0, -1.25)), (.44, .30, .18)), (disc(.62, -.92, .26), GOLD), (disc(-.62, -.92, .26), GOLD)]),          # an oak leaf and two acorns
        ((.28, .20, .40), [(Polygon([(-1.05, -.55), (1.05, -.55), (1.22, .72), (.62, .20), (.34, 1.02), (0, .30), (-.34, 1.02), (-.62, .20), (-1.22, .72)]), GOLD), (L((-1.02, -.78), (1.02, -.78)), GOLD), (disc(0, -.18, .17), RED), (disc(-.62, -.18, .13), TEAL), (disc(.62, -.18, .13), TEAL)]),          # a hollow crown
        ((.76, .58, .38), [(disc(0, 0, 1.22).difference(disc(0, 0, .98)), (.48, .28, .18))] + [(turned(L((0, -1.1), (0, 1.1)), k * 30), (.48, .28, .18)) for k in range(6)] + [(disc(0, 0, .30), GOLD), (disc(0, 0, .12), INK)]),          # a wagon wheel
        ((.36, .30, .50), [(disc(.42, .52, .62).difference(disc(.70, .70, .54)), PALE), (Polygon([(-1.10, -1.0), (-.70, -.30), (-.52, .30), (-.62, .74), (-.36, .56), (-.18, 1.05), (.02, .52), (.34, .74), (.30, .52), (.10, .10), (.34, -.40), (.62, -1.0)]), (.80, .52, .32)), (disc(-.10, .52, .06), INK)]),          # a coyote and the moon
        ((.34, .28, .30), [(turned(L((0, -1.2), (0, .9)), q), (.58, .38, .22)) for q in (38, -38)] + [(turned(Polygon([(-.92, .62), (0, 1.12), (.92, .62), (0, .84)]), q), (.90, .56, .36)) for q in (38, -38)] + [(disc(0, -.92, .20), GOLD)]),          # crossed picks
        ((.40, .30, .30), [(disc(0, 0, 1.20).difference(disc(0, 0, .96)), PALE)] + [(turned(L((0, 0), (0, 1.0)), 45 * k), PALE) for k in range(8)] + [(disc(0, 0, .28), RED), (line([(-1.25, -.42), (0, -.42), (1.25, .20)], .20), GOLD)]),          # a driving wheel and its rod
        ((.30, .30, .52), [(star(16, 1.34, 1.02), (.84, .56, .34)), (disc(0, 0, .92), (.30, .30, .52)), (Polygon([(.26, 1.0), (-.52, .02), (-.06, .02), (-.30, -1.0), (.54, .22), (.08, .22)]), (1, .90, .44))]),          # a bolt in the sun
        ((.24, .30, .38), [(Polygon([(1.02 * math.sin(a), .12 + 1.08 * math.cos(a)) for a in np.linspace(-2.7, 2.7, 22)] + [(.62 * math.sin(a), .12 + .70 * math.cos(a)) for a in np.linspace(2.7, -2.7, 22)]), (.66, .74, .82)), (star(5, .40, .17), (.56, .92, .84))] + [(disc(.82 * math.sin(a), .12 + .90 * math.cos(a), .07), INK) for a in (-2.2, -1.5, -.8, .8, 1.5, 2.2)]),          # a horseshoe and a ghost light
        ((.30, .24, .34), [(gear(10, 1.06), (.86, .60, .28)), (disc(0, 0, .52), GOLD), (star(4, .34, .14), (.56, .34, .16))]),          # a coin in a cog
        ((.32, .22, .20), [(gear(12, 1.10), (.66, .40, .28)), (turned(L((0, -1.0), (0, .7)), 40), (.80, .66, .46)), (turned(Polygon([(-.46, .50), (.46, .50), (.46, .96), (-.46, .96)]), 40), PALE), (turned(L((0, -1.0), (0, 1.0)), -40), (.96, .52, .22))]),          # a hammer and a hot bar over a cog
        ((.20, .32, .34), [(disc(-.14, -.20, .74), INK), (disc(-.38, .06, .16), PALE), (line([(.34, .36), (.62, .74), (.42, 1.02), (.84, 1.16)], .15), (.80, .62, .40)), (star(6, .34, .13, 0, .90, 1.12), (1, .72, .28)), (line([(-1.35, -1.0), (-.9, -.82), (-.45, -1.0), (0, -.82), (.45, -1.0), (.9, -.82), (1.35, -1.0)], .14), TEAL)]),          # a bomb afloat, its fuse lit
        ((.20, .12, .32), [(star(4, 1.34, .44), (.96, .36, .72)), (star(4, .98, .30, math.pi / 4), (.34, .86, .92)), (disc(0, 0, .26), (1, .94, .70))]),          # a neon star
        ((.22, .20, .26), [(Polygon([(0, -1.30), (.86, .30), (.86, .80), (-.86, .80), (-.86, .30)]), (.70, .54, .36))] + [(line([(-.80 + .22 * k, .62 - .44 * k), (.84 - .20 * k, .42 - .44 * k)], .13), INK) for k in range(4)] + [(L((-1.05, .92), (1.05, .92)), PALE), (disc(0, -1.02, .16), (.62, .44, .92))]),          # a drill's point
        ((.44, .12, .18), [(Polygon([(0, 1.28), (.78, .32), (.92, -.08), (.72, -.44), (.34, -.44), (.16, -.30), (.34, -.98), (-.34, -.98), (-.16, -.30), (-.34, -.44), (-.72, -.44), (-.92, -.08), (-.78, .32)]), INK), (star(5, .30, .13, 0, 0, .18), GOLD)]),          # the ace of spades
    ]
    return A[i]


@prop(F, 128, n=18, ground=None, colours=48)
def Seal(s, i):
    """One street's seal: its sign in a round of dark stone, a wreath of two colours, a ring of pale. It lies in a hole cut for it, level with the road."""
    s.paint('top', 'plain', C(.5, .5, .5), brush=.0); s.step = 99; P = [(SEAL_R * math.sin(k * TAU / SEAL_N), 0, SEAL_R * math.cos(k * TAU / SEAL_N)) for k in range(SEAL_N)]; s.mesh(np.array(P), [tuple(range(SEAL_N))], 'top', orient=False)
    field, art = seal_art(i); g = np.random.default_rng(300 + i); tone = g.random(4096)

    def lay(t, names):
        x, z = t.P[:, 0], t.P[:, 2]; r = np.hypot(x, z); a = (np.arctan2(x, z) / TAU) % 1; col = np.zeros((len(x), 3)); base = np.array(field); dark, pale = base * .42 + .05, base * .30 + np.array([.62, .56, .48])
        ring = lambda n, q: np.floor(a * n + q).astype(int); w1, w2 = ring(24, 0), ring(16, .5)
        col[:] = base; on = r > 1.55; col[on] = dark; on = (r > 1.62) & (r < 1.98); col[on] = np.where((w1[on] % 2 == 0)[:, None], pale * .92, np.array(art[0][1]) * .62 + base * .30); on = r >= 2.04; col[on] = pale; id_ = np.where(r >= 2.04, w2 + 50, np.where(r > 1.6, w1 + 100, (np.floor(x / .23) * 31 + np.floor(z / .23) * 17).astype(int)))
        for shape, c in art:
            q = contains_xy(shape, x, z) & (r < 1.55); col[q] = c
        col *= (.88 + .24 * tone[np.abs(id_) % 4096])[:, None]; f = (np.abs(x / .23 - np.round(x / .23)) < .06) | (np.abs(z / .23 - np.round(z / .23)) < .06); col[f & (r < 1.55)] *= .84
        e = a * 16 + .5; col[(np.abs(e - np.round(e)) < .02) & (r >= 2.04)] *= .6; e = a * 24; col[(np.abs(e - np.round(e)) < .03) & (r > 1.62) & (r < 1.98)] *= .6; col[np.abs(r - SEAL_R) < .05] *= .55; t.rgb[:] = np.clip(col, 0, 1); t.glow[:] = 0
    s.decal(lay)


# ------------------------------------------------------------------ small things there are hundreds of
@prop(F, 32, n=2, ground=None)
def SillBox(s, i):
    """Flowers on a sill, back on z 0, 1.2 wide: Green/WindowBox for where there's one under every window. 0 upright, 1 trailing. Petal, Leaf."""
    s.paint('wood', 'wood', C(.56, .37, .22), grain='x'); s.paint('leaf', 'plain', C(1, 1, 1), slot='Leaf', brush=.5); s.paint('petal', 'plain', C(1, 1, 1), slot='Petal', brush=.3); s.step = 99; g = np.random.default_rng(i + 4)
    s.box((0, 0, .15), (1.2, .22, .26), 'wood', taper=(1.05, 1.1))
    for k in range(4):
        x = -.44 + .29 * k; s.gem((x, .16, .17), .15 + .02 * (k % 2), .22, 'leaf', n=5, low=.4); s.gem((x + g.uniform(-.05, .05), .32 + .05 * (k % 2), .19), .095, .13, 'petal', n=5, low=.5)
        if i and k % 2 == 0:
            s.spike((x, .12, .26), (x + .06, -.34, .33), .07, 'leaf', n=4)


# ------------------------------------------------------------------ Lantern Row
@prop(F, 128)
def GreatCandle(s):
    """The Wick, that Lantern Row was built round: a candle as tall as a house on a three-tiered stand, a year's wax down its side, smaller ones lit from it all round. 12 m. Flame."""
    s.paint('wax', 'plain', C(.96, .88, .72), brush=.7); s.paint('wax2', 'plain', C(1, .95, .84), brush=.5); s.paint('stone', 'stone', C(.62, .54, .62), crack=3); s.paint('gold', 'metal', C(.94, .74, .34)); s.paint('dark', 'plain', C(.16, .12, .14)); s.paint('flame', 'glow', C(1, .74, .30), slot='Flame', cool=C(.80, .40, .18)); s.paint('core', 'glow', C(1, .96, .74)); s.step = 1.2; g = np.random.default_rng(5)
    for r0, r1, y0, y1 in ((2.25, 2.10, -.1, .42), (1.72, 1.60, .42, .92), (1.34, 1.24, .92, 1.45)):
        s.rings([[(r * math.sin(TAU * k / 12), y, r * math.cos(TAU * k / 12)) for k in range(12)] for r, y in ((r0, y0), (r0, y1 - .14), (r1 + .10, y1 - .05), (r1 + .10, y1))], 'stone', cap0=False, crease=25)
    s.belt((0, 1.52, 0), 1.18, 1.18, .24, .10, 'gold', n=12)
    s.lathe([(1.02, 1.45), (1.05, 2.6), (.98, 5.2), (1.0, 7.8), (1.06, 8.5), (.96, 8.78), (.62, 8.62), (.0, 8.40)], 'wax', n=12, cap0=False)
    for k in range(11):         # what's run down it
        a = TAU * k / 11 + g.uniform(-.15, .15); n = g.uniform(1.6, 5.6); r = lambda y: 1.03 + .03 * math.sin(y); w = g.uniform(.13, .24); y0 = 8.66
        s.tube([(r(y0) * .97 * math.sin(a), y0, r(y0) * .97 * math.cos(a))] + [((r(y) + .05) * math.sin(a + .05 * math.sin(y * 2)), y, (r(y) + .05) * math.cos(a + .05 * math.sin(y * 2))) for y in np.linspace(y0 - .3, y0 - n, 4)], [w * .7, w, w * .8, w * .85, w * 1.35], 'wax2', n=5)
    s.lathe([(1.30, 1.44), (1.16, 1.75), (1.05, 2.1)], 'wax2', n=12, cap0=False, cap1=False); s.tube([(0, 8.4, 0), (.06, 9.1, .02), (.16, 9.4, .04)], [.10, .09, .06], 'dark', n=5)
    s.lathe([(.05, 8.95), (.46, 9.35), (.60, 9.85), (.44, 10.7), (.20, 11.5), (.02, 12.2)], 'flame', n=8); s.lathe([(.03, 9.05), (.24, 9.35), (.30, 9.7), (.12, 10.3), (.01, 10.6)], 'core', n=6)
    for k in range(14):         # and the ones lit from it
        a = TAU * k / 14 + g.uniform(-.1, .1); q = (1.90, 1.46)[k % 2]; y = (.42, .92)[k % 2]; h = g.uniform(.35, .95); x, z = q * math.sin(a), q * math.cos(a); w = g.uniform(.09, .15); s.lathe([(w * 1.7, y - .02), (w * 1.2, y + .08), (w, y + .14), (w, y + h), (w * .6, y + h - .02)], 'wax2', n=6, cap0=False, x=0) if False else s.tube([(x, y - .03, z), (x, y + .1, z), (x, y + h, z)], [w * 1.6, w * 1.1, w], 'wax2', n=6)
        s.gem((x, y + h + .22, z), .075, .34, 'flame', n=5, low=.3)


# ------------------------------------------------------------------ Sunpetal Gardens
def _leaf(s, P, w, mat, thick=.10, cup=.18, n=6, up=(0, 1, 0)):
    """A great leaf (or petal) along the line P: widest at a third, its rim higher than its rib. Seen from both sides."""
    P = [np.array(p, float) for p in P]; m = len(P); up = np.array(up, float); rows = []
    for i, p in enumerate(P):
        d = P[min(m - 1, i + 1)] - P[max(0, i - 1)]; d /= np.linalg.norm(d) + 1e-9; r = np.cross(up, d); r /= np.linalg.norm(r) + 1e-9; q = np.cross(d, r); t = i / (m - 1); k = w * (math.sin(math.pi * min(1, t * .92 + .10)) ** .72) if i < m - 1 else w * .06; rows.append([p + r * k * e + q * cup * k * e * e for e in (-1, -.5, 0, .5, 1)])
    top = [[tuple(v) for v in r] for r in rows]; low = []
    for i, r in enumerate(rows):
        d = P[min(m - 1, i + 1)] - P[max(0, i - 1)]; d /= np.linalg.norm(d) + 1e-9; x = np.cross(up, d); x /= np.linalg.norm(x) + 1e-9; q = np.cross(d, x); low.append([tuple(v - q * thick * (1 - .8 * abs(e))) for v, e in zip(r, (-1, -.5, 0, .5, 1))])
    V = [v for r in top for v in r] + [v for r in low for v in r]; o = m * 5; F_ = []
    for i in range(m - 1):
        for j in range(4):
            a, b, c, e = i * 5 + j, i * 5 + j + 1, (i + 1) * 5 + j + 1, (i + 1) * 5 + j; F_ += [(a, e, c, b), (o + a, o + b, o + c, o + e)]
        for a, e in ((i * 5, (i + 1) * 5), ((i + 1) * 5 + 4, i * 5 + 4)):
            F_.append((a, o + a, o + e, e))
    s.mesh(np.array(V), F_, mat, crease=50)


@prop(F, 128)
def GreatSunpetal(s):
    """The flower the gardens were planted for: a stem as thick as an oak out of the pond, leaves a house could stand on, and a sun of a bloom 17 m up, leaning to the light (+z). Petal, Glow."""
    s.paint('stem', 'plain', C(.44, .64, .28), brush=.8); s.paint('leaf', 'plain', C(.40, .68, .30), brush=.7); s.paint('petal', 'plain', C(1, 1, 1), slot='Petal', brush=.6); s.paint('petal2', 'plain', C(.98, .62, .24), brush=.6); s.paint('heart', 'plain', C(.50, .28, .16), brush=.7); s.paint('seed', 'glow', C(1, .86, .46), slot='Glow'); s.paint('root', 'plain', C(.50, .52, .30), brush=.6); s.step = 1.3; g = np.random.default_rng(7)
    S = [(0, -.6, 0), (.5, 2.2, .3), (-.35, 5.4, -.45), (.45, 8.6, -.2), (.1, 11.6, .5), (0, 14.2, 1.3), (0, 15.6, 2.4)]; s.tube(S, [1.55, 1.05, .86, .78, .70, .66, .60], 'stem', n=9)
    s.tube([(x + .95 * math.cos(y * 1.05), y, z + .95 * math.sin(y * 1.05)) for x, y, z in [(np.interp(y, [p[1] for p in S], [p[0] for p in S]), y, np.interp(y, [p[1] for p in S], [p[2] for p in S])) for y in np.linspace(.2, 13.4, 19)]], [.24] * 4 + [.18] * 8 + [.10] * 7, 'root', n=5)
    for k in range(7):                                      # its roots, gripping the bed
        a = TAU * k / 7 + g.uniform(-.2, .2); l = g.uniform(3.0, 4.6); s.tube([(.7 * math.sin(a), 1.5, .7 * math.cos(a)), (1.9 * math.sin(a), .9, 1.9 * math.cos(a)), (l * .8 * math.sin(a + .2), .5, l * .8 * math.cos(a + .2)), (l * math.sin(a + .3), -.7, l * math.cos(a + .3))], [.55, .46, .34, .16], 'root', n=6)
    for a, y, l, w in ((80, 4.6, 6.8, 2.1), (215, 6.4, 6.4, 1.9), (330, 8.4, 5.4, 1.6), (150, 10.2, 4.4, 1.3)):
        a = math.radians(a); d = np.array([math.sin(a), 0, math.cos(a)]); b = np.array([0, y, 0]) + d * .5; _leaf(s, [b, b + d * l * .3 + (0, 1.1, 0), b + d * l * .62 + (0, 1.3, 0), b + d * l * .86 + (0, .5, 0), b + d * l + (0, -.8, 0)], w, 'leaf', .14, .22)
        q = b + d * l * .97 + np.array([0, -.9, 0]); s.tube([tuple(q + (0, .3, 0)), tuple(q - (0, .5, 0))], .05, 'stem', n=4); s.gem(tuple(q - (0, 1.0, 0)), .30, .85, 'seed', n=6, low=.5)
    f = np.array([0, -.30, .954]); f /= np.linalg.norm(f); c = np.array([0, 15.7, 3.0]); u = np.array([0, f[2], -f[1]]); r = np.array([1, 0, 0])          # the bloom looks a little down, to the light
    for ring, (n, R, w, mat, tilt) in enumerate(((13, 5.2, 1.02, 'petal', .10), (13, 4.1, .86, 'petal2', .42))):
        for k in range(n):
            a = TAU * (k + ring * .5) / n; d = r * math.sin(a) + u * math.cos(a); l = R * g.uniform(.92, 1.08); p0 = c + d * 1.55 + f * (.10 + .10 * ring); _leaf(s, [p0, p0 + d * l * .26 + f * tilt * l * .26, p0 + d * l * .5 + f * tilt * l * .40, p0 + d * l * .74 + f * (tilt * .40 - .05) * l], w, mat, .10, .16, up=tuple(f))
    n = 14; rim = lambda q, h: [tuple(c + (r * math.sin(TAU * k / n) + u * math.cos(TAU * k / n)) * q + f * h) for k in range(n)]
    s.rings([rim(1.2, -.55), rim(2.0, -.15), rim(2.05, .25), rim(1.7, .55), rim(.8, .74)], 'heart', cap0=True, cap1=True, crease=60)
    for q, m in ((1.55, 15), (1.05, 10), (.5, 5)):
        for k in range(m):
            a = TAU * k / m + q; p = c + (r * math.sin(a) + u * math.cos(a)) * q + f * (.60 + .10 * (1.6 - q)); s.gem(tuple(p), .15, .26, 'seed', n=4, low=.5)


# ------------------------------------------------------------------ Tidewatch Docks
def brig_deck(l=17.0, w=4.7, n=30):
    """The outline of the brig's deck, bow to +x: [(x, z)]. (The street's own floor there is cut to it.)"""
    out = []
    for k in range(n):
        a = TAU * k / n; u, v = math.cos(a), math.sin(a); x = l * u; half = w * (1 - max(0, u) ** 2.4) ** .8 if u > 0 else w * (1 - .34 * abs(u) ** 2.2); z = half * (1 if v > 0 else -1) * min(1, abs(v) * 2.4 if u < 0 else abs(v) ** .35); out.append((x, z))
    return out


@prop(F, 128)
def Brig(s):
    """The Marrow, moored where she can be watched: a fat two-masted brig, her deck at y 0 left clear to walk on, sails furled, lamps lit, a gilded eel for a figurehead. Bow to +x, 34 m; she draws 5. Paint, Glow."""
    s.paint('hull', 'wood', C(.36, .25, .21), grain='x', plank=.42); s.paint('band', 'plain', C(1, 1, 1), slot='Paint', brush=.7); s.paint('low', 'wood', C(.24, .30, .28), grain='x', plank=.5); s.paint('wood', 'wood', C(.56, .40, .28), grain='y'); s.paint('sail', 'plain', C(.90, .84, .70), brush=.9); s.paint('rope', 'plain', C(.48, .38, .26), brush=.3); s.paint('gold', 'metal', C(.92, .70, .30)); s.paint('glow', 'glow', C(1, .82, .46), slot='Glow'); s.paint('pane', 'glow', C(1, .78, .42), slot='Glow'); s.step = 1.6
    D = brig_deck(); ring = lambda y, kw, kl, dx=0: [(x * kl + dx, y, z * kw) for x, z in D]
    s.rings([ring(-6.0, .10, .80, -.6), ring(-4.8, .52, .88, -.4), ring(-3.2, .90, .95, -.1)], 'low', cap0=True, cap1=False, crease=30); s.rings([ring(-3.2, .90, .95, -.1), ring(-1.7, 1.04, .985, .1), ring(-1.1, 1.06, 1.0, .1)], 'hull', cap0=False, cap1=False, crease=30); s.rings([ring(-1.1, 1.06, 1.0, .1), ring(-.45, 1.055, 1.01, .15)], 'band', cap0=False, cap1=False, crease=30); s.rings([ring(-.45, 1.055, 1.01, .15), ring(.32, 1.05, 1.02, .2), ring(.34, .985, .985, .1), ring(-.02, .985, .985, .1)], 'hull', cap0=False, cap1=False, crease=30)
    # ---- masts, yards with the sails tied up, a crow's nest
    for x, h, yards in ((5.0, 17.5, ((7.0, 5.0), (12.2, 3.7))), (-5.6, 14.8, ((6.2, 4.4), (10.6, 3.2)))):
        s.tube([(x, -.4, 0), (x - .15, h * .5, 0), (x - .5, h, 0)], [.42, .32, .14], 'wood', n=7); s.belt((x, .5, 0), .42, .42, .5, .08, 'gold', n=7)
        for y, r in yards:
            xx = x - .5 * y / h; s.tube([(xx + .4, y, -r), (xx + .4, y + .22, 0), (xx + .4, y, r)], [.09, .17, .09], 'wood', n=5); s.tube([(xx + .55, y - .22, -r * .92), (xx + .62, y - .42, -r * .45), (xx + .62, y - .34, 0), (xx + .62, y - .42, r * .45), (xx + .55, y - .22, r * .92)], [.14, .34, .28, .34, .14], 'sail', n=6)
            [s.belt((xx + .6, y - .2, q * r), .34, .34, .10, .04, 'rope', n=6, tilt=(90, 0, 0)) for q in (-.68, -.24, .24, .68)]
        s.lathe([(.30, h * .82), (.95, h * .85), (1.05, h * .90), (.98, h * .90), (.86, h * .86), (.25, h * .85)], 'wood', n=8, cap0=False, cap1=False, x=0) if False else s.rings([[(x - .45 + r * math.sin(TAU * k / 8), y, r * math.cos(TAU * k / 8)) for k in range(8)] for r, y in ((.35, h * .80), (.92, h * .835), (1.02, h * .895), (.92, h * .895), (.80, h * .845))], 'wood', cap0=False, cap1=True)
        for q in (-1, 1):
            for dx in (-1.7, 0, 1.7):
                s.tube([(x + dx, .3, q * 4.7), (x - .4, h * .80, q * .3)], .035, 'rope', n=3)
        s.sheet(lambda u, v, x=x, h=h: (x - .5 - 1.9 * u, h - .15 - .9 * v * (1 - .3 * u) - .25 * u + .10 * math.sin(u * 7), .18 * math.sin(u * 6)), 4, 2, .03, 'band')
    s.tube([(16.0, .2, 0), (19.0, 1.2, 0), (21.8, 2.5, 0)], [.34, .24, .10], 'wood', n=6); s.tube([(21.6, 2.4, 0), (4.7, 14.4, 0)], .035, 'rope', n=3); s.tube([(4.5, 17.2, 0), (-6.1, 14.6, 0)], .03, 'rope', n=3); s.tube([(-6.1, 14.6, 0), (-16.8, 2.4, 0)], .035, 'rope', n=3)
    s.tube([(16.4, -1.0, 0), (17.7, -.5, 0), (18.3, .4, 0), (17.9, 1.2, 0), (18.4, 1.9, 0), (19.2, 1.9, 0)], [.12, .30, .32, .26, .24, .07], 'gold', n=6)          # the eel
    # ---- the cabin in the stern, its windows lit, and the wheel
    s.box((-13.6, 1.15, 0), (4.6, 2.3, 5.6), 'hull', taper=(.94, .96)); s.box((-13.6, 2.42, 0), (5.1, .22, 6.1), 'wood'); s.box((-11.24, 1.0, 0), (.12, 1.9, 1.0), 'wood')
    for z in (-1.9, 1.9):
        s.box((-11.26, 1.3, z), (.08, .8, 1.0), 'pane'); s.box((-15.93, 1.3, z * .8), (.08, .8, 1.1), 'pane')
    s.ringtube((-10.2, 1.35, 0), .62, .06, 'wood', n=10, k=4, rot=(0, 90, 0)); [s.tube([(-10.2, 1.35, 0), (-10.2, 1.35 + .82 * math.cos(k * TAU / 6), .82 * math.sin(k * TAU / 6))], .035, 'gold', n=3) for k in range(6)]; s.tube([(-10.35, 0, 0), (-10.35, 1.35, 0)], [.16, .12], 'wood', n=6)
    for x, y, z in ((-16.2, 3.1, 0), (16.6, 1.6, 1.0), (-11.6, 3.0, 2.6), (-11.6, 3.0, -2.6)):
        s.tube([(x, y - .75, z), (x, y - .1, z)], .05, 'gold', n=4); s.gem((x, y + .18, z), .22, .5, 'glow', n=6, low=.5)
    for x, z in ((0, 0),):
        s.box((x, .22, z), (2.6, .44, 2.6), 'wood', bevel=.08); s.box((x, .46, z), (2.2, .06, 2.2), 'hull')          # the hatch


@prop(F, 128)
def Lighthouse(s):
    """Tidewatch's light: a leaning white tower banded in one bright colour, its gallery and glass at the top, 27 m. Door to +z. Paint, Glow."""
    s.paint('wall', 'stone', C(.92, .88, .80), crack=3); s.paint('band', 'plain', C(1, 1, 1), slot='Paint', brush=.8); s.paint('stone', 'stone', C(.50, .48, .50), crack=4); s.paint('iron', 'metal', C(.28, .28, .34)); s.paint('pane', 'glow', C(1, .82, .48), slot='Glow'); s.paint('light', 'glow', C(1, .96, .74), slot='Glow'); s.paint('wood', 'wood', C(.44, .30, .22), grain='y'); s.paint('roof', 'plain', C(1, 1, 1), slot='Paint', brush=.5); s.step = 1.5
    lean = lambda y: (.45 * math.sin(y * .10), .25 * math.sin(y * .13 + 1) - .2); R = lambda y: 3.2 - 1.35 * (y / 19.5) ** .8; rng = lambda y, r: [(lean(y)[0] + r * math.sin(TAU * k / 12), y, lean(y)[1] + r * math.cos(TAU * k / 12)) for k in range(12)]
    s.rings([rng(-2.5, 4.3), rng(.0, 4.0), rng(.9, 3.7), rng(1.0, 3.3)], 'stone', cap0=False, crease=25)
    for k, (a, b) in enumerate(((.9, 5.0), (5.0, 9.0), (9.0, 13.0), (13.0, 16.6), (16.6, 19.5))):
        s.rings([rng(y, R(y) + (.05 if k % 2 else 0)) for y in np.linspace(a, b, 3)], 'band' if k % 2 else 'wall', cap0=False, cap1=False, crease=40)
    s.rings([rng(18.9, 1.95), rng(19.6, 2.8), rng(19.9, 2.85), rng(19.95, 1.4)], 'stone', cap0=False, crease=25)
    x, z = lean(20)
    for k in range(12):
        a = TAU * k / 12; p = (x + 2.65 * math.sin(a), z + 2.65 * math.cos(a)); s.tube([(p[0], 19.9, p[1]), (p[0], 20.9, p[1])], .05, 'iron', n=4)
    s.ringtube((x, 20.9, z), 2.65, .06, 'iron', n=12, k=4, rot=(90, 0, 0)); s.ringtube((x, 20.4, z), 2.65, .04, 'iron', n=12, k=4, rot=(90, 0, 0))
    s.rings([[(x + r * math.sin(TAU * k / 8), y, z + r * math.cos(TAU * k / 8)) for k in range(8)] for r, y in ((1.45, 19.9), (1.45, 20.5))], 'stone', cap0=False, cap1=False); s.rings([[(x + 1.36 * math.sin(TAU * k / 8), y, z + 1.36 * math.cos(TAU * k / 8)) for k in range(8)] for y in (20.5, 23.2)], 'pane', cap0=False, cap1=False)
    [s.tube([(x + 1.45 * math.sin(TAU * k / 8), 20.4, z + 1.45 * math.cos(TAU * k / 8)), (x + 1.45 * math.sin(TAU * k / 8), 23.3, z + 1.45 * math.cos(TAU * k / 8))], .07, 'iron', n=4) for k in range(8)]
    s.rings([[(x + r * math.sin(TAU * k / 8 + .39), y, z + r * math.cos(TAU * k / 8 + .39)) for k in range(8)] for r, y in ((2.0, 23.1), (1.9, 23.4), (1.1, 24.8), (.34, 26.0), (.16, 26.5))], 'roof', crease=40); s.gem((x, 27.1, z), .30, .9, 'light', n=6)
    for y, a in ((6.2, 25), (10.6, 70), (14.6, 10), (4.2, 200), (11.8, 230)):
        q = math.radians(a); r = R(y) + .02; c = (lean(y)[0] + r * math.sin(q), y, lean(y)[1] + r * math.cos(q)); s.box(c, (.95, 1.5, .24), 'stone', rot=(0, a, 0)); s.box((c[0] + .10 * math.sin(q), y, c[2] + .10 * math.cos(q)), (.60, 1.1, .16), 'pane', rot=(0, a, 0))
    s.box((0, 1.5, 3.25), (2.3, 3.2, .7), 'stone', taper=(.85, .9)); s.box((0, 1.25, 3.62), (1.4, 2.4, .14), 'wood', taper=(.9, 1)); s.gem((0, 3.4, 3.75), .20, .45, 'light', n=6)


@prop(F, 64)
def JibCrane(s):
    """A quayside crane of ship's timber: a stubby mast on a cartwheel, a long crooked jib, its load swinging. The jib reaches out to +z, 10 m tall. Glow."""
    s.paint('wood', 'wood', C(.50, .36, .26), grain='y'); s.paint('dark', 'wood', C(.32, .23, .19), grain='y'); s.paint('iron', 'metal', C(.34, .34, .40)); s.paint('rope', 'plain', C(.56, .46, .32), brush=.3); s.paint('sack', 'plain', C(.74, .62, .44), brush=.7); s.paint('glow', 'glow', C(1, .82, .46), slot='Glow'); s.step = 1.4
    s.lathe([(1.7, -.1), (1.7, .35), (1.3, .5), (.6, .55)], 'dark', n=10, cap0=False); s.tube([(0, .3, 0), (.1, 3.4, 0), (0, 6.6, .2)], [.46, .38, .30], 'wood', n=7); s.tube([(0, 2.4, .2), (.05, 5.4, 2.6), (0, 8.4, 5.2), (0, 9.9, 7.0)], [.30, .27, .22, .15], 'wood', n=6); s.tube([(0, 6.4, .2), (0, 8.3, 5.1)], .05, 'rope', n=4)
    s.tube([(0, 2.2, -.2), (0, 3.4, -2.0)], [.22, .18], 'wood', n=5); s.box((0, 3.3, -2.3), (1.4, 1.3, 1.1), 'dark', bevel=.08); s.ringtube((.62, 2.0, 0), .95, .09, 'wood', n=10, k=4, rot=(0, 90, 0)); [s.tube([(.62, 2.0, 0), (.62, 2.0 + .95 * math.cos(k * TAU / 6), .95 * math.sin(k * TAU / 6))], .05, 'iron', n=3) for k in range(6)]
    s.tube([(0, 9.8, 6.95), (0, 5.0, 6.95)], .045, 'rope', n=4); s.gem((0, 4.9, 6.95), .18, .4, 'iron', n=5); s.tube([(-.6, 3.7, 6.5), (0, 4.8, 6.95), (.6, 3.7, 7.4)], .04, 'rope', n=3); s.tube([(.6, 3.7, 6.5), (0, 4.8, 6.95), (-.6, 3.7, 7.4)], .04, 'rope', n=3); s.box((0, 3.1, 6.95), (1.3, 1.2, 1.1), 'dark', bevel=.06); s.blob((0, 3.9, 6.95), (.6, .4, .5), 'sack', n=7, k=4)
    s.tube([(.12, 6.2, .25), (.7, 6.3, .3), (.75, 5.9, .3)], .04, 'iron', n=4); s.gem((.75, 5.6, .3), .20, .46, 'glow', n=6, low=.5)


# ------------------------------------------------------------------ Kiln Street
@prop(F, 128, n=2)
def BottleKiln(s, i):
    """A potter's kiln the shape of a bottle, as big as a church, leaning a little, iron hoops round its belly and fire in its mouths. Its big mouth to +z. 0 fat (17 m), 1 tall (21 m). Glow."""
    s.paint('brick', 'masonry', C(.56, .33, .27) if i == 0 else C(.50, .36, .32)); s.paint('soot', 'masonry', C(.27, .20, .20)); s.paint('iron', 'metal', C(.30, .29, .33)); s.paint('stone', 'stone', C(.46, .42, .42), crack=3); s.paint('fire', 'glow', C(1, .62, .22), slot='Glow', cool=C(.72, .20, .10)); s.paint('core', 'glow', C(1, .90, .52)); s.paint('wood', 'wood', C(.38, .27, .20), grain='y'); s.step = 1.5; n = 16
    prof = [(5.6, -.3), (5.7, 1.0), (5.5, 3.6), (4.9, 6.4), (3.7, 9.2), (2.5, 11.6), (1.9, 13.8), (1.75, 15.6), (2.05, 16.4), (2.0, 17.0)] if i == 0 else [(4.5, -.3), (4.6, 1.0), (4.5, 5.0), (4.0, 8.6), (3.0, 11.8), (2.0, 14.6), (1.5, 17.6), (1.4, 19.8), (1.7, 20.5), (1.65, 21.0)]; H = prof[-1][1]
    off = lambda y: (.55 * (y / H) ** 2 * (1 if i else -1), .35 * math.sin(y * .25)); ring = lambda r, y: [(off(y)[0] + r * math.sin(TAU * k / n), y, off(y)[1] + r * math.cos(TAU * k / n)) for k in range(n)]
    cut = next(k for k, (r, y) in enumerate(prof) if y > H * .62); s.rings([ring(*q) for q in prof[:cut + 1]], 'brick', cap0=False, cap1=False, crease=40); s.rings([ring(*q) for q in prof[cut:]] + [ring(prof[-1][0] * .72, H), ring(prof[-1][0] * .66, H - 1.0)], 'soot', cap0=False, cap1=False, crease=40); s.rings([ring(prof[-1][0] * .66, H - .9), ring(.05, H - .85)], 'fire', cap0=False, cap1=False)
    for y in (1.9, 4.7, 7.6, H * .72):
        r = float(np.interp(y, [q[1] for q in prof], [q[0] for q in prof])); s.belt((off(y)[0], y, off(y)[1]), r + .02, r + .02, .34, .10, 'iron', n=n)
    s.rings([[(r * math.sin(TAU * k / n), y, r * math.cos(TAU * k / n)) for k in range(n)] for r, y in ((prof[0][0] + .75, -.3), (prof[0][0] + .7, .35), (prof[0][0] + .1, .45))], 'stone', cap0=False, cap1=False, crease=25)
    for k in range(6):                                      # its mouths: the big one, and five you stoke
        a = TAU * k / 6; big = k == 0; r = prof[1][0]; w, h = (1.25, 2.9) if big else (.62, 1.1); R = (math.cos(a), 0, -math.sin(a)); O = (math.sin(a), 0, math.cos(a)); c = np.array([O[0] * (r + .05), 0, O[2] * (r + .05)]); arch = [(-w, 0), (-w, h * .62)] + [(-w * math.cos(q), h * .62 + h * .38 * math.sin(q)) for q in np.linspace(.35, math.pi - .35, 5)] + [(w, h * .62), (w, 0)]; P = lambda u, v, d: tuple(c + np.array(R) * u + np.array(O) * d + (0, v + .3, 0)); m = len(arch)
        s.mesh(np.array([P(u, v, .16) for u, v in arch]), [tuple(range(m))], 'fire', orient=False) if False else s.mesh(np.array([P(0, h * .35, .10)] + [P(u, v, .22) for u, v in arch]), [(0, q + 1, q + 2) for q in range(m - 1)] + [(0, m, 1)], 'fire', crease=1); s.gem(P(0, h * .3, .30), w * .42, h * .55, 'core', n=6, low=.4); s.tube([P(u * 1.14, v * 1.06, .30) for u, v in arch], [.24 if big else .16] * m, 'stone', n=5)
        if big:
            s.box(P(-1.9, 1.35, .75), (.16, 2.8, 1.6), 'iron', rot=(0, -24, 0))
    for k, y in enumerate((5.6, 9.4) if i == 0 else (6.4, 11.0)):          # peepholes that glow, a ladder up to a plank walk
        for q in range(4):
            a = TAU * (q + .5 * k) / 4 + .4; r = float(np.interp(y, [v[1] for v in prof], [v[0] for v in prof])); s.gem((off(y)[0] + r * math.sin(a), y, off(y)[1] + r * math.cos(a)), .30, .55, 'fire', n=5)
    y = 6.0; r = float(np.interp(y, [v[1] for v in prof], [v[0] for v in prof]))
    for k in range(9):
        a = TAU * (k / 16) + 1.2; b = a + TAU / 16; s.box((off(y)[0] + (r + .55) * math.sin((a + b) / 2), y, off(y)[1] + (r + .55) * math.cos((a + b) / 2)), ((r + .55) * TAU / 16 * 1.05, .14, 1.1), 'wood', rot=(0, math.degrees((a + b) / 2), 0)); s.tube([((r + .1) * math.sin(a) + off(y)[0], y - 1.0, (r + .1) * math.cos(a) + off(y)[1]), ((r + 1.0) * math.sin(a) + off(y)[0], y, (r + 1.0) * math.cos(a) + off(y)[1]), ((r + 1.0) * math.sin(a) + off(y)[0], y + 1.0, (r + 1.0) * math.cos(a) + off(y)[1])], .07, 'wood', n=4)


@prop(F, 128)
def GreatFurnace(s):
    """The sealed furnace: a thing of riveted iron the size of a hall, three crooked stacks, its door shut with bars and light in every seam of it. Faces +z, 15 m wide, 17 tall. Glow."""
    s.paint('iron', 'metal', C(.30, .28, .32), rust=C(.46, .26, .16)); s.paint('iron2', 'metal', C(.44, .38, .38), rust=C(.50, .28, .16)); s.paint('brass', 'metal', C(.80, .58, .28)); s.paint('fire', 'glow', C(1, .56, .18), slot='Glow', cool=C(.66, .16, .08)); s.paint('core', 'glow', C(1, .88, .50)); s.paint('brick', 'masonry', C(.34, .23, .22)); s.step = 1.7
    s.box((0, 1.1, 0), (15.2, 2.6, 8.4), 'brick', taper=(.97, .95)); prof = lambda x: [(x, 2.3, -3.6), (x, 6.0, -3.9), (x, 8.8, -2.9), (x, 10.0, -.6), (x, 9.6, 1.9), (x, 8.0, 3.5), (x, 5.2, 4.0), (x, 2.3, 3.7)]
    s.rings([prof(x)[:: 1] for x in (-6.6, -3.2, 0, 3.2, 6.6)], 'iron', crease=30)
    for x in (-6.7, -2.9, 2.9, 6.7):                        # its ribs, riveted
        s.tube([(px, py + .05, pz + .05) for px, py, pz in prof(x)], [.36] * 8, 'iron2', n=5, up=(1, 0, 0)); [s.gem((x, py + .1, pz + .34), .13, .2, 'brass', n=5) for px, py, pz in prof(x)[4:]]
    s.rings([[(r * math.sin(TAU * k / 14), 5.2 + r * math.cos(TAU * k / 14), z) for k in range(14)] for r, z in ((2.75, 3.6), (2.75, 4.45), (2.30, 4.5))], 'iron2', cap0=False, cap1=False, crease=25); s.rings([[(r * math.sin(TAU * k / 14), 5.2 + r * math.cos(TAU * k / 14), z) for k in range(14)] for r, z in ((2.32, 4.36), (.05, 4.40))], 'fire', cap0=False, cap1=False)
    s.rings([[(r * math.sin(TAU * k / 14), 5.2 + r * math.cos(TAU * k / 14), z) for k in range(14)] for r, z in ((2.02, 4.42), (2.0, 4.78), (1.5, 4.95))], 'iron', cap0=False, cap1=True, crease=25)
    for a in (28, -28, 90):                                 # the bars over the door
        a = math.radians(a); d = np.array([math.sin(a), math.cos(a), 0]); s.tube([tuple(np.array([0, 5.2, 5.12]) - d * 3.1), tuple(np.array([0, 5.2, 5.2]) + d * 3.1)], .24, 'brass', n=5)
    s.gem((0, 5.2, 5.35), .55, .7, 'core', n=6, rot=(90, 0, 0))
    for x, w in ((-4.75, 1.0), (4.75, 1.0)):                # grates like eyes, half shut
        s.box((x, 6.3, 3.86), (2.3, 1.1, .5), 'iron2', rot=(0, 0, 9 if x < 0 else -9)); [s.box((x + q * .42, 6.2, 4.12), (.22, .74, .12), 'fire', rot=(0, 0, 9 if x < 0 else -9)) for q in (-2, -1, 0, 1, 2)]
    for x, h, r, l in ((-4.4, 7.4, .95, -.9), (.2, 8.6, 1.15, .5), (4.6, 6.2, .85, 1.0)):
        s.lathe([(r, 0)], 'iron', n=3) if False else s.rings([[(x + l * (y / h) ** 2 + q * math.sin(TAU * k / 9), 9.0 + y, -1.2 + q * math.cos(TAU * k / 9)) for k in range(9)] for q, y in ((r * 1.25, -.6), (r, .5), (r * .94, h * .5), (r * .9, h * .86), (r * 1.3, h * .92), (r * 1.25, h), (r * .8, h))], 'iron2', cap0=False, cap1=False, crease=30); s.gem((x + l, 9.0 + h, -1.2), r * .8, 1.3, 'fire', n=6, low=.3); s.belt((x + l * .25, 9.0 + h * .5, -1.2), r, r, .3, .1, 'brass', n=9)
    for q in (-1, 1):                                       # pipes down its flanks
        s.tube([(q * 6.4, 8.2, 0), (q * 8.4, 8.6, .4), (q * 8.9, 6.4, 1.2), (q * 8.6, 2.6, 2.2), (q * 8.7, -.2, 2.4)], [.42, .46, .44, .42, .5], 'brass', n=7); s.belt((q * 8.7, 4.4, 1.7), .44, .44, .3, .1, 'iron2', n=7); s.tube([(q * 7.0, 3.4, 3.0), (q * 7.9, 3.6, 4.2), (q * 7.4, .4, 5.0)], [.26, .28, .3], 'iron2', n=6)


@prop(F, 64, n=2)
def SlagHeap(s, i):
    """What the furnaces leave: a heap of clinker as tall as a house, still red in its cracks. 0 6 m high, 1 long and low. Glow."""
    s.paint('slag', 'stone', C(.23, .20, .22), crack=2); s.paint('ash', 'stone', C(.36, .32, .32), crack=2); s.paint('fire', 'glow', C(1, .48, .16), slot='Glow', cool=C(.5, .12, .08)); s.step = 1.6; g = np.random.default_rng(20 + i); W, D, H = ((5.2, 4.6, 6.0), (6.4, 3.0, 3.0))[i]; n = 11
    def ring(t):
        r = (1 - t) ** .82; return [((W * r * (1 + g.uniform(-.16, .16))) * math.sin(TAU * k / n) + .7 * t, -.2 + (H + .2) * t + g.uniform(-.2, .2) * (0 < t < 1), (D * r * (1 + g.uniform(-.16, .16))) * math.cos(TAU * k / n)) for k in range(n)]
    s.rings([ring(t) for t in (0, .22, .45, .68, .86)] + [[(.7, H, 0)] * 1] if False else [ring(t) for t in (0, .22, .45, .68, .88, .97)], 'slag', cap0=False, crease=18)
    for k in range(9):
        a = g.uniform(0, TAU); t = g.uniform(.08, .7); r = (1 - t) ** .82 * .98; s.gem((W * r * math.sin(a) + .7 * t, H * t, D * r * math.cos(a)), g.uniform(.4, .9), g.uniform(.6, 1.2), 'ash' if k % 2 else 'slag', n=5, rot=(g.uniform(-40, 40), 0, g.uniform(-40, 40)))
    for k in range(6):
        a = TAU * k / 6 + g.uniform(-.3, .3); P = []
        for t in np.linspace(.03, g.uniform(.4, .8), 5):
            a += g.uniform(-.16, .16); r = (1 - t) ** .82 * 1.02; P.append((W * r * math.sin(a) + .7 * t, H * t, D * r * math.cos(a)))
        s.tube(P, [.05, .20, .16, .18, .04], 'fire', n=4)


# ------------------------------------------------------------------ Thornhollow Grove
def _crown(s, c, R, g, mat, n=9, flat=.62):
    """A great tree's leaves: lumps piled in a dome round c, R across."""
    for k in range(n):
        a = TAU * k / max(1, n - 2) + g.uniform(-.2, .2); q = R * (.62 if k < n - 2 else .12); r = R * g.uniform(.40, .52) if k < n - 2 else R * .56; s.blob((c[0] + q * math.sin(a), c[1] + (g.uniform(-.10, .14) if k < n - 2 else .30) * R, c[2] + q * math.cos(a)), (r, r * flat, r), mat[k % len(mat)], n=8, k=5)


@prop(F, 128, n=3)
def GiantTree(s, i):
    """One of the old ones: a trunk three wizards couldn't circle, roots like walls, its crown 20 m up and over. 0 straight, 1 twisted, 2 hollow, with a lamp in it. Leaf, Glow."""
    s.paint('bark', 'wood', C(.36, .27, .22), grain='y', plank=.9); s.paint('bark2', 'wood', C(.44, .34, .26), grain='y', plank=.7); s.paint('moss', 'plain', C(.36, .52, .28), brush=.9); s.paint('leaf', 'foliage', C(1, 1, 1), slot='Leaf'); s.paint('leaf2', 'foliage', C(.82, .86, .70), slot='Leaf'); s.paint('glow', 'glow', C(1, .86, .50), slot='Glow'); s.paint('dark', 'plain', C(.12, .09, .08)); s.paint('cap', 'plain', C(.80, .40, .30), brush=.5); s.step = 1.7; g = np.random.default_rng(40 + i); H = (19.0, 17.0, 18.0)[i]
    P = [(0, -.8, 0), (.1, 2.5, 0), ((.0, .9, -.3)[i], 7, (.0, .5, .3)[i]), ((.3, -.7, .2)[i], 12.5, (-.3, -.6, .1)[i]), ((.2, .5, .0)[i], H, (.1, .4, -.2)[i])]; R = [3.1, 2.15, 1.75, 1.45, 1.10]; s.tube(P, R, 'bark', n=11, power=2.3)
    for k in range(8):                                      # roots, up the trunk like buttresses
        a = TAU * k / 8 + g.uniform(-.2, .2); l = g.uniform(4.2, 6.4); h = g.uniform(3.0, 5.4); d = np.array([math.sin(a), math.cos(a)]); e = np.array([math.sin(a + g.uniform(-.35, .35)), math.cos(a + .1)]); s.tube([(1.5 * d[0], h, 1.5 * d[1]), (2.2 * d[0], h * .42, 2.2 * d[1]), (3.5 * d[0], .75, 3.5 * d[1]), (l * e[0], .15, l * e[1]), (l * 1.2 * e[0], -.6, l * 1.2 * e[1])], [.35, .62, .58, .36, .12], 'bark2', n=6)
        if k % 2:
            s.blob((2.9 * d[0], 1.35, 2.9 * d[1]), (.9, .30, .9), 'moss', n=7, k=3)
    for k, (y, l) in enumerate(((H * .62, 6.2), (H * .72, 7.0), (H * .82, 6.4), (H * .92, 5.6), (H * .97, 5.0))):          # boughs, each with its own cloud of leaves
        a = TAU * (k * .38 + .07 * i); q = np.array([math.sin(a), math.cos(a)]); b = [np.interp(y, [p[1] for p in P], [p[j] for p in P]) for j in (0, 2)]; tip = (b[0] + l * q[0], y + 3.0, b[1] + l * q[1]); s.tube([(b[0], y, b[1]), (b[0] + l * .5 * q[0], y + 1.0, b[1] + l * .5 * q[1]), tip], [.85, .55, .25], 'bark', n=6); _crown(s, (tip[0], tip[1] + .9, tip[2]), 4.2, g, ('leaf', 'leaf2'), 5)
    _crown(s, (P[-1][0], H + 2.2, P[-1][2]), 6.4, g, ('leaf2', 'leaf'), 8)
    for k in range(7):                                      # shelves of toadstool, a lamp somebody hung
        a = g.uniform(0, TAU); y = g.uniform(2.6, 9); r = float(np.interp(y, [2.5, 12.5], [2.15, 1.45])); s.blob((r * 1.02 * math.sin(a), y, r * 1.02 * math.cos(a)), (.62, .13, .62), 'cap', n=7, k=3)
    a = .4; s.tube([(1.7 * math.sin(a), 6.4, 1.7 * math.cos(a)), (3.6 * math.sin(a), 6.9, 3.6 * math.cos(a)), (3.7 * math.sin(a), 6.3, 3.7 * math.cos(a))], [.14, .10, .05], 'bark2', n=5); s.gem((3.7 * math.sin(a), 5.8, 3.7 * math.cos(a)), .30, .75, 'glow', n=6, low=.5)
    if i == 2:
        s.rings([[(1.05 * math.cos(q) * w, 1.75 + 1.75 * math.sin(q) * w, z) for q in np.linspace(0, TAU, 12, endpoint=False)] for w, z in ((1.0, 2.62), (.86, 2.70), (.80, 2.30))], 'bark2', cap0=False, cap1=False, crease=50); s.rings([[(.84 * math.cos(q) * w, 1.75 + 1.45 * math.sin(q) * w, 2.36) for q in np.linspace(0, TAU, 12, endpoint=False)] for w in (1.0, .02)], 'dark', cap0=False, cap1=False); s.gem((0, 1.7, 2.6), .28, .7, 'glow', n=6)


@prop(F, 128)
def GreatOak(s):
    """The oldest thing in the grove, 27 m high and as wide: a face in its bark, asleep, moss for a beard; lamps in its arms. Looks along +z. Leaf, Glow."""
    s.paint('bark', 'wood', C(.42, .31, .24), grain='y', plank=1.1); s.paint('bark2', 'wood', C(.52, .39, .29), grain='y', plank=.8); s.paint('moss', 'plain', C(.44, .62, .32), brush=.9); s.paint('leaf', 'foliage', C(1, 1, 1), slot='Leaf'); s.paint('leaf2', 'foliage', C(.86, .82, .60), slot='Leaf'); s.paint('glow', 'glow', C(1, .86, .50), slot='Glow'); s.paint('dark', 'plain', C(.14, .10, .09)); s.step = 1.9; g = np.random.default_rng(77)
    s.tube([(0, -.8, 0), (0, 3.0, 0), (.3, 7.5, -.2), (.1, 12.0, -.3), (0, 15.5, 0)], [5.0, 3.7, 3.2, 3.0, 2.2], 'bark', n=14, power=2.3)
    for k in range(10):
        a = TAU * k / 10 + .3; l = g.uniform(6.5, 9.5); h = g.uniform(3.5, 6.0); d = np.array([math.sin(a), math.cos(a)]); e = np.array([math.sin(a + g.uniform(-.3, .3)), math.cos(a + .1)]); s.tube([(2.6 * d[0], h, 2.6 * d[1]), (3.9 * d[0], h * .4, 3.9 * d[1]), (5.6 * d[0], .9, 5.6 * d[1]), (l * e[0], .2, l * e[1]), (l * 1.18 * e[0], -.6, l * 1.18 * e[1])], [.5, .95, .85, .5, .15], 'bark2', n=7)
    for q in (-1, 1):                                       # brows, eyes shut, cheeks
        s.tube([(q * .35, 8.9, 3.05), (q * 1.15, 9.35, 2.95), (q * 2.05, 8.8, 2.35)], [.30, .48, .22], 'bark2', n=6); s.blob((q * 1.12, 8.35, 2.72), (.72, .40, .40), 'bark', n=8, k=4); s.tube([(q * .50, 8.22, 3.06), (q * 1.12, 8.02, 3.14), (q * 1.74, 8.24, 2.78)], [.05, .09, .05], 'dark', n=4); s.blob((q * 1.75, 7.1, 2.45), (.62, .50, .5), 'bark2', n=7, k=4)
    s.tube([(0, 8.6, 3.0), (.05, 7.5, 3.75), (0, 6.7, 3.55)], [.34, .62, .40], 'bark2', n=7); s.tube([(-1.2, 6.05, 2.95), (-.4, 5.75, 3.30), (.4, 5.75, 3.30), (1.2, 6.05, 2.95)], [.06, .16, .16, .06], 'dark', n=5)
    for k in range(9):                                      # the moss of his beard and brows
        x = -1.9 + .48 * k; s.spike((x, 5.7 - .10 * abs(k - 4), 3.15 - .12 * abs(k - 4)), (x * .8, 2.6 + .32 * abs(k - 4), 3.6 - .1 * abs(k - 4)), .42, 'moss', n=5)
    for q in (-1, 1):
        s.blob((q * 1.3, 9.75, 2.75), (.95, .26, .5), 'moss', n=7, k=3)
    for k, (a, y, l) in enumerate(((60, 11.5, 10.5), (118, 13.0, 9.5), (180, 12.5, 10), (242, 13.0, 9.5), (300, 11.5, 10.5), (0, 14.8, 7.5), (90, 15, 6), (270, 15, 6))):
        a = math.radians(a + g.uniform(-8, 8)); d = np.array([math.sin(a), math.cos(a)]); tip = (l * d[0], y + 5.0, l * d[1]); s.tube([(1.2 * d[0], y - 1, 1.2 * d[1]), (l * .5 * d[0], y + 1.6, l * .5 * d[1]), (l * .8 * d[0], y + 2.4, l * .8 * d[1]), tip], [1.6, 1.05, .70, .28], 'bark', n=7); _crown(s, (tip[0], tip[1] + 1.2, tip[2]), 5.2, g, ('leaf', 'leaf2', 'leaf'), 6)
        q = (l * .72 * d[0], y + 1.9, l * .72 * d[1]); s.tube([q, (q[0], q[1] - 2.2, q[2])], .05, 'dark', n=4); s.gem((q[0], q[1] - 2.8, q[2]), .36, .95, 'glow', n=6, low=.5)
    _crown(s, (0, 21.5, 0), 8.5, g, ('leaf2', 'leaf', 'leaf'), 9)


# ------------------------------------------------------------------ Tumbleweed Row
@prop(F, 128)
def HornGate(s):
    """The way into the Penny Gang's canyon: the skull of something that was too big for this country, wired together, its horns meeting over the road, lanterns hung off them. 24 m across, 15 high, clear 7 m under the brow. Seen from +z. Glow."""
    s.paint('bone', 'plain', C(.92, .84, .68), brush=.9); s.paint('bone2', 'plain', C(.80, .68, .50), brush=.8); s.paint('dark', 'plain', C(.16, .10, .10)); s.paint('horn', 'plain', C(.46, .34, .28), brush=.8); s.paint('tip', 'plain', C(.22, .16, .16), brush=.4); s.paint('wire', 'metal', C(.36, .30, .30)); s.paint('glow', 'glow', C(1, .78, .36), slot='Glow'); s.paint('board', 'wood', C(.58, .40, .26), grain='x', plank=.4); s.step = 1.6
    s.loft([((0, 7.4, .9), 1.5, 1.2), ((0, 8.8, .7), 2.3, 1.7), ((0, 10.6, .3), 3.4, 2.3), ((0, 12.4, -.1), 3.7, 2.3), ((0, 13.8, -.5), 2.6, 1.6)], 'bone', n=10, power=2.4) if False else [s.blob(c, r, 'bone', n=10, k=6) for c, r in (((0, 12.2, -.2), (3.7, 2.2, 2.2)), ((0, 10.4, .4), (2.9, 2.0, 2.0)), ((0, 8.8, 1.0), (2.0, 1.7, 1.7)))]
    s.blob((0, 7.6, 1.5), (1.75, .75, 1.35), 'bone2', n=9, k=4)
    for q in (-1, 1):
        s.blob((q * 1.85, 11.2, 1.65), (.95, .85, .55), 'dark', n=8, k=4); s.gem((q * 1.85, 11.1, 2.1), .26, .62, 'glow', n=6, low=.5); s.tube([(q * .9, 12.3, 1.9), (q * 1.9, 12.45, 2.0), (q * 2.95, 11.8, 1.5)], [.30, .42, .22], 'bone2', n=6); s.blob((q * .62, 8.2, 2.45), (.30, .48, .26), 'dark', n=6, k=4)
        [s.box((q * (.25 + .42 * k), 6.95, 2.35 - .22 * k), (.34, .62, .30), 'bone', taper=(.8, .8)) for k in range(3)]
        H = [(q * 3.1, 12.6, -.2), (q * 5.6, 13.6, -.4), (q * 8.4, 13.3, -.3), (q * 10.7, 11.2, 0), (q * 11.9, 7.8, .2), (q * 12.0, 4.2, .2), (q * 11.4, 1.0, .1), (q * 11.0, -.8, 0)]; s.tube(H[:5], [1.05, 1.0, .95, .92, .90], 'horn', n=8); s.tube(H[4:], [.90, .92, 1.0, 1.15], 'horn', n=8)
        [s.belt((q * x, y, z), r, r, .26, .10, 'tip', n=8, tilt=(0, 0, a)) for x, y, z, r, a in ((4.3, 13.1, -.3, 1.0, 68 * q), (7.0, 13.6, -.35, .97, 95 * q), (9.7, 12.3, -.15, .94, 135 * q), (11.5, 9.3, .1, .9, 165 * q))]
        s.lathe([(1.9, -.4), (1.8, .5), (1.4, .8)], 'bone2', n=9, cap0=False) if False else s.rings([[(q * 11.0 + r * math.sin(TAU * k / 9), y, r * math.cos(TAU * k / 9)) for k in range(9)] for r, y in ((2.1, -.4), (2.0, .4), (1.4, .75))], 'bone2', cap0=False, crease=25)
        for x, y, l in ((5.4, 12.7, 2.2), (8.6, 12.4, 3.0), (11.2, 8.0, 1.6)):
            s.tube([(q * x, y, 0), (q * x, y - l, .1)], .04, 'wire', n=3); s.gem((q * x, y - l - .45, .1), .30, .80, 'glow', n=6, low=.5)
        s.tube([(q * 2.2, 13.8, -.4), (q * 1.4, 12.2, 1.95), (q * .2, 10.0, 2.45)], .05, 'wire', n=3)
    s.box((0, 6.2, 1.9), (5.6, 1.2, .22), 'board', rot=(0, 0, -3)); [s.tube([(q * 2.4, 6.7, 1.9), (q * 1.4, 7.5, 1.8)], .04, 'wire', n=3) for q in (-1, 1)]; s.gem((0, 6.2, 2.1), .30, .5, 'glow', n=5, rot=(90, 0, 0))
    for k in range(9):                                      # what's left of its back, going into the rock behind
        z = -2.4 - 1.5 * k; w = 3.4 - .12 * k; y = 12.6 - .05 * k * k; s.blob((0, y, z), (.75, .75, .62), 'bone2', n=7, k=4); [s.tube([(0, y, z), (q * w * .8, y + .3, z), (q * w * 1.5, y - 1.5, z), (q * w * 1.6, y - 3.6, z + .3)], [.30, .28, .22, .08], 'bone', n=5) for q in (-1, 1)] if k % 2 == 0 else None


# ------------------------------------------------------------------ Coyote Gulch
@prop(F, 128)
def CoyoteRock(s):
    """The butte the gulch is named for: the wind has cut a coyote out of it, sat on its haunches, nose up, howling. 30 m, looks to +z. Glow (the hollow in its throat, where somebody keeps a fire)."""
    s.paint('a', 'stone', C(.80, .47, .31), crack=2); s.paint('b', 'stone', C(.90, .62, .42), crack=2); s.paint('c', 'stone', C(.62, .33, .26), crack=2); s.paint('glow', 'glow', C(1, .66, .28), slot='Glow'); s.step = 2.2; g = np.random.default_rng(12); n = 12
    def slabs(P, col):
        """A stack of worn slabs along a line of (x, y, z, rx, rz), each one's edge standing out or drawn in."""
        rings = []; k = 0
        for (x, y, z, a, b), (x1, y1, z1, a1, b1) in zip(P, P[1:]):
            m = max(1, round((y1 - y) / 1.5))
            for i in range(m):
                t = i / m; o = 1 + (.09 if k % 2 else -.05) + g.uniform(-.03, .03); k += 1
                for e in (0, .82):
                    q = t + e / m; rx, rz = (a + (a1 - a) * q) * o, (b + (b1 - b) * q) * o; rings.append([(x + (x1 - x) * q + rx * math.sin(TAU * j / n) * (1 + .06 * math.sin(3 * j + k)), y + (y1 - y) * q, z + (z1 - z) * q + rz * math.cos(TAU * j / n) * (1 + .06 * math.cos(2 * j + k))) for j in range(n)])
        for i in range(0, len(rings) - 1):
            s.rings([rings[i], rings[i + 1]], col[(i // 2) % len(col)], cap0=i == 0, cap1=i == len(rings) - 2, crease=20)
    slabs([(0, -1, -3.5, 9.5, 8.5), (0, 4, -3.5, 8.6, 7.6), (0, 9, -2.6, 7.0, 6.2), (0, 14, -.8, 5.2, 4.8), (0, 18.5, 1.2, 4.0, 3.8), (0, 21.5, 2.6, 3.5, 3.4)], ('a', 'b', 'a', 'c'))          # haunches, back, neck
    for q in (-1, 1):                                       # the forelegs and the thighs
        slabs([(q * 3.0, -1, 7.2, 2.3, 2.8), (q * 2.9, 3, 6.6, 1.9, 2.0), (q * 2.5, 9, 5.0, 1.9, 1.9), (q * 2.2, 13.5, 3.2, 2.2, 2.2)], ('b', 'a')); slabs([(q * 7.6, -1, .6, 3.4, 5.6), (q * 7.4, 3.5, -.6, 3.2, 4.8), (q * 6.0, 8, -2.6, 2.6, 3.2)], ('a', 'c', 'b'))
    s.tube([(0, 21.0, 2.4), (0, 23.6, 3.4), (0, 26.4, 5.4), (0, 28.9, 7.6), (0, 30.2, 8.8)], [3.5, 3.3, 2.2, 1.35, .8], 'b', n=9, power=2.4); s.tube([(0, 22.4, 5.2), (0, 24.3, 6.9), (0, 26.0, 8.6), (0, 26.9, 9.8)], [1.6, 1.25, .95, .5], 'a', n=8, power=2.4); s.gem((0, 25.6, 6.4), 1.0, 2.0, 'glow', n=6, rot=(40, 0, 0))
    for q in (-1, 1):
        s.spike((q * 1.9, 24.2, 2.2), (q * 3.0, 28.4, -.6), 1.35, 'c', n=5, curl=(0, -.4, -.6)); s.gem((q * 2.15, 26.2, 5.0), .42, .8, 'glow', n=5, rot=(0, 0, 30 * q))
    s.tube([(4, 1.2, -11.5), (9, 1.0, -9), (11.5, 1.4, -3), (10.8, 2.0, 2.5), (9.2, 2.6, 5.5)], [2.0, 2.2, 1.9, 1.4, .5], 'c', n=8, power=2.6)          # the tail, round its feet


@prop(F, 128)
def DamWorks(s):
    """One of the three sluices in the Dominion's dam: an iron gate in a frame of girders, a wheel over it, water spitting round its edges. 9 m wide, 22 high (its foot in the creek, its top at y 22), standing on the dam's face, which is at z 0. Glow."""
    s.paint('iron', 'metal', C(.34, .33, .38), rust=C(.50, .29, .18)); s.paint('plate', 'metal', C(.46, .42, .42), rust=C(.52, .30, .18)); s.paint('brass', 'metal', C(.80, .58, .28)); s.paint('red', 'plain', C(.72, .20, .18), brush=.5); s.paint('wood', 'wood', C(.42, .30, .22), grain='y'); s.paint('glow', 'glow', C(1, .40, .22), slot='Glow'); s.step = 2.2
    for q in (-1, 1):
        s.box((q * 3.9, 11, 1.1), (1.0, 24, 2.2), 'iron', taper=(.8, .7)); [s.box((q * 3.9, y, 2.1), (1.25, .5, .5), 'brass') for y in (2, 7, 12, 17)]; s.tube([(q * 3.9, -1, 6.2), (q * 3.9, 8.5, 1.6)], .42, 'wood', n=6); s.tube([(q * 3.9, -1, 9.0), (q * 3.9, 15.5, 1.6)], .46, 'wood', n=6)
    for y in (4.2, 9.4, 14.6, 19.8):
        s.box((0, y, 1.0), (8.2, .8, 1.3), 'iron'); [s.gem((x, y, 1.72), .14, .2, 'brass', n=5) for x in (-3, -1.5, 0, 1.5, 3)]
    s.box((0, 6.8, .55), (6.8, 4.4, .5), 'plate'); s.box((0, 12.0, .55), (6.8, 4.4, .5), 'plate'); s.box((0, 17.2, .55), (6.8, 4.4, .5), 'plate'); s.box((0, 2.0, .5), (6.8, 3.6, .4), 'plate')
    P = [(1.25 * math.sin(TAU * k / 10), 12.0 + 1.25 * math.cos(TAU * k / 10), .92) for k in range(10)]; s.ringtube((0, 12.0, .95), 1.4, .16, 'brass', n=12, k=5); [s.tube([(0, 12.0, .95), p], .07, 'brass', n=4) for p in P[::2]]; s.gem((0, 12.0, 1.1), .34, .5, 'glow', n=6, rot=(90, 0, 0))
    s.tube([(0, 12.0, 1.0), (0, 21.6, 1.2)], .16, 'brass', n=6); s.box((0, 22.4, .9), (3.0, 1.4, 1.6), 'iron', bevel=.1); s.ringtube((0, 22.6, 1.9), .95, .12, 'red', n=12, k=5); [s.tube([(0, 22.6, 1.85), (.95 * math.sin(k * TAU / 5), 22.6 + .95 * math.cos(k * TAU / 5), 1.9)], .06, 'red', n=4) for k in range(5)]
    for q in (-1, 1):
        s.tube([(q * 1.3, 22.9, .9), (q * 1.3, 24.2, .9)], .08, 'iron', n=5); s.gem((q * 1.3, 24.5, .9), .26, .6, 'glow', n=6, low=.5)


# ------------------------------------------------------------------ the Iron Line Railyard
def _iron(s, glow=C(1, .74, .34)):
    s.paint('iron', 'metal', C(.30, .29, .34), rust=C(.50, .28, .17)); s.paint('plate', 'metal', C(.44, .40, .40), rust=C(.52, .30, .18)); s.paint('brass', 'metal', C(.80, .58, .28)); s.paint('wood', 'wood', C(.46, .33, .24), grain='y', plank=.5); s.paint('board', 'wood', C(.56, .40, .28), grain='x', plank=.32); s.paint('dark', 'plain', C(.12, .10, .12)); s.paint('paint', 'plain', C(.96, .96, .96), slot='Paint', brush=.4); s.paint('roof', 'metal', C(.36, .33, .38), rust=C(.46, .27, .18)); s.paint('glow', 'glow', glow, slot='Glow'); s.paint('red', 'plain', C(.78, .22, .18), brush=.4); s.paint('pale', 'plain', C(.92, .86, .72), brush=.4); s.paint('brick', 'masonry', C(.50, .32, .27)); s.paint('coal', 'stone', C(.16, .15, .19), crack=8)


def _semaphore(s, x, y, z, turn, up, h=4.2):
    """A signal arm on its mast, its lamp behind it. up: how far it's raised (degrees)."""
    with s.at((x, y, z), (0, turn, 0)):
        s.tube([(0, 0, 0), (0, h, 0)], [.13, .10], 'wood', n=6); s.gem((0, h + .28, 0), .16, .5, 'brass', n=6)
        with s.at((0, h - .55, .16), (0, 0, up)):
            s.box((1.05, 0, 0), (1.9, .46, .08), 'red', bevel=.02); s.box((1.62, 0, .05), (.22, .47, .05), 'pale'); s.box((-.35, 0, 0), (.60, .56, .10), 'iron', bevel=.03); s.gem((-.42, 0, .09), .15, .22, 'glow', n=6, rot=(90, 0, 0))


@prop(F, 128)
def SignalTower(s):
    """The yard's signal tower: a cabin of boards and glass on four iron legs, 25 m to its lamp, four arms telling the trains whether they may go. The levers that work it stand round its foot. Looks to +z. Paint (its boards and roof edges), Glow."""
    _iron(s); s.step = 1.6
    L = lambda y: 4.1 - 1.5 * y / 13                         # how far out its legs are
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        s.tube([(a * (L(0) + .3), -.6, b * (L(0) + .3)), (a * L(6.5), 6.5, b * L(6.5)), (a * L(13), 13.2, b * L(13))], [.44, .36, .30], 'iron', n=6); s.box((a * (L(0) + .2), .25, b * (L(0) + .2)), (1.5, 1.0, 1.5), 'brick', taper=(.86, .86))
    for y0, y1 in ((1.0, 5.0), (5.0, 9.2), (9.2, 13.0)):
        for k in range(4):
            c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; p, q = c[k], c[(k + 1) % 4]; s.tube([(p[0] * L(y1), y1, p[1] * L(y1)), (q[0] * L(y1), y1, q[1] * L(y1))], .16, 'iron', n=4, phase=.5)
            for e in ((p, q), (q, p)):
                s.tube([(e[0][0] * L(y0), y0, e[0][1] * L(y0)), (e[1][0] * L(y1), y1, e[1][1] * L(y1))], .075, 'plate', n=4)
    s.lathe([(1.0, -.2), (.95, 3.0), (.70, 3.2), (.68, 13.0)], 'plate', n=10, cap0=False, cap1=False); [s.belt((0, y, 0), .70, .70, .30, .07, 'brass', n=10) for y in (4.8, 8.2, 11.6)]          # the rods and wires go up inside this
    s.box((0, 13.35, 0), (9.6, .34, 9.6), 'board'); s.box((0, 13.05, 0), (9.0, .36, 9.0), 'iron')
    for q in (-1, 1):                                       # its balcony's rail
        for y in (14.1, 14.65):
            s.box((q * 4.7, y, 0), (.10, .10, 9.5), 'iron'); s.box((0, y, q * 4.7), (9.5, .10, .10), 'iron')
        for k in range(7):
            u = -4.65 + 1.55 * k; s.box((q * 4.7, 14.05, u), (.09, 1.25, .09), 'iron'); s.box((u, 14.05, q * 4.7), (.09, 1.25, .09), 'iron')
    w = 3.1                                                  # the cabin
    for k in range(4):
        with s.at((0, 13.5, 0), (0, 90 * k, 0)):
            s.box((0, .65, w), (2 * w + .1, 1.3, .22), 'paint'); s.box((0, 1.38, w + .06), (2 * w + .4, .16, .36), 'wood'); s.box((0, 4.15, w), (2 * w + .1, .7, .24), 'paint'); s.box((w, 2.3, w), (.34, 4.6, .34), 'wood')
            for i in range(5):
                x = -2.48 + 1.24 * i; s.box((x, 2.6, w - .02), (1.10, 2.3, .05), 'glow'); s.box((x + .62, 2.6, w + .05), (.13, 2.5, .14), 'wood') if i < 4 else None; s.box((x, 2.75, w + .035), (1.12, .08, .06), 'wood')
            s.box((0, .66, w + .13), (3.4, .62, .06), 'pale') if k == 0 else None
    for y, h, a, b in ((18.1, 1.7, 4.3, 1.5), (19.75, 1.0, 1.7, .5)):          # a roof with a kick in it, a lantern on that
        s.rings([[(e * r, yy, f * r) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for yy, r in ((y - .22, a * .98), (y, a), (y + h * .38, a * .58 + b * .30), (y + h, b))], 'roof', crease=20); [s.box((q * a * (e == 0), y - .08, q * a * (e == 1)), (.16 if e == 0 else 2 * a + .2, .30, .16 if e == 1 else 2 * a + .2), 'paint') for q in (-1, 1) for e in (0, 1)]
    s.lathe([(.62, 20.7), (.62, 21.0), (.52, 21.05), (.52, 22.3), (.70, 22.35), (.10, 23.4), (.05, 24.6)], 'brass', n=8); s.lathe([(.56, 21.1), (.56, 22.25)], 'glow', n=8, cap0=False, cap1=False); [s.tube([(.60 * math.sin(k * TAU / 4), 21.0, .60 * math.cos(k * TAU / 4)), (.60 * math.sin(k * TAU / 4), 22.35, .60 * math.cos(k * TAU / 4))], .045, 'brass', n=4) for k in range(4)]
    for a, b, t, up in ((1, 1, 20, 0), (-1, 1, -25, 42), (1, -1, 150, 42), (-1, -1, 205, 0)):
        _semaphore(s, a * 4.55, 13.5, b * 4.55, t, up, 5.4)
    with s.at((0, 0, -3.2), (0, 0, 0)):                     # a ladder up its back, in hoops
        for q in (-1, 1):
            s.tube([(q * .34, 0, -1.3), (q * .34, 14.2, .2)], .05, 'iron', n=4)
        for k in range(24):
            y = .5 + .57 * k; s.tube([(-.34, y, -1.3 + 1.5 * y / 14.2), (.34, y, -1.3 + 1.5 * y / 14.2)], .035, 'iron', n=3)
        for k in range(5):
            y = 3.4 + 2.2 * k; s.tube([(.40 * math.cos(a) * (1.1 if abs(math.cos(a)) > .5 else 1), y, -1.3 + 1.5 * y / 14.2 - .85 * math.sin(a)) for a in np.linspace(0, math.pi, 6)], .035, 'plate', n=3)


BAYS, BAY = 2, 30.0          # the roundhouse's sheds, and how many degrees each takes
TABLE_R, TABLE_N = 8.6, 36


@prop(F, 128)
def Roundhouse(s):
    """A wing of the roundhouse: two engine sheds side by side on the curve of the turntable (its middle is this model's own, the first shed begins straight ahead, the second ends 60 degrees to the right). Doors as high as an engine, folded back; smoke hoods along the roof; a dark inside with a lamp in it. Paint (its doors), Glow, tiles Brick, Roof."""
    _iron(s, C(1, .66, .30)); s.paint('brick', 'tile', (1, 1, 1), slot='@Brick'); s.paint('roof', 'tile', (1, 1, 1), slot='@Roof'); s.step = 3.2; A, B, H = 24.0, 38.5, 10.2; D = lambda r, a, y=0.0: (r * math.sin(math.radians(a)), y, r * math.cos(math.radians(a)))
    for k in range(BAYS):
        a0, a1 = k * BAY, (k + 1) * BAY; m = (a0 + a1) / 2; f = A * math.cos(math.radians(BAY / 2)); b = B * math.cos(math.radians(BAY / 2)); w, v = A * math.sin(math.radians(BAY / 2)), B * math.sin(math.radians(BAY / 2))
        with s.at((0, 0, 0), (0, m, 0)):
            arch = hole(0, -.02, 7.4, 8.2, 1.6); face = [(-w, 0), (w, 0), (w, H), (w * .62, H + 1.5), (-w * .62, H + 1.5), (-w, H)]
            panel(s, face, [arch], lambda x, y: (x, y, f), 'brick', (4, 4), flip=True); panel(s, face, [arch], lambda x, y: (x, y, f + .8), 'dark', (6, 6))
            for (x0, y0), (x1, y1) in zip(arch[1:], arch[2:]):  # how thick the wall is, and a round of dressed stone
                s.mesh(np.array([(x0, y0, f - .10), (x0, y0, f + .8), (x1, y1, f + .8), (x1, y1, f - .10)]), [(0, 1, 2, 3)], 'pale', orient=False); u = np.array([x1 - x0, y1 - y0]); n = np.array([-u[1], u[0]]) / (np.linalg.norm(u) + 1e-9); c = np.array([(x0 + x1) / 2, (y0 + y1) / 2]); o = n if n @ (c - np.array([0, 4.0])) > 0 else -n; s.box((*(c + o * .28), f - .06), (.62, float(np.linalg.norm(u)) * 1.02, .26), 'pale', rot=(0, 0, math.degrees(math.atan2(u[1], u[0])) - 90))
            for q in (-1, 1):                               # doors, folded back
                with s.at((q * 3.75, 0, f - .2), (0, q * 62, 0)):
                    s.box((q * 1.75, 3.35, 0), (3.5, 6.5, .22), 'paint'); [s.box((q * 1.75, y, -.14), (3.4, .30, .10), 'iron') for y in (.9, 3.4, 5.9)]; s.box((q * 1.75, 3.4, -.15), (3.9, .22, .08), 'iron', rot=(0, 0, q * 52)); s.box((q * 1.75, 5.0, .13), (1.1, 1.1, .04), 'glow')
            s.box((0, 10.1, f - .16), (6.2, 1.1, .20), 'board'); s.gem((0, 10.1, f - .34), .30, .4, 'glow', n=6, rot=(90, 0, 0))
            for q in (-1, 1):
                s.gem((q * 4.9, 6.9, f - .5), .26, .62, 'glow', n=6, low=.5); s.tube([(q * 4.9, 7.9, f - .05), (q * 4.9, 7.8, f - .5), (q * 4.9, 7.3, f - .5)], .05, 'brass', n=4)
            panel(s, [(-v, 0), (v, 0), (v, 9.0), (-v, 9.0)], [], lambda x, y: (x, y, b), 'brick', (5, 5)); panel(s, [(-v, 0), (v, 0), (v, 9.0), (-v, 9.0)], [], lambda x, y: (x, y, b - .5), 'dark', (6, 6), flip=True)
            for q in (-1, 0, 1):                            # its back windows, lit
                s.box((q * 5.0, 5.2, b - .56), (2.4, 3.2, .12), 'glow'); [s.box((q * 5.0 + e * .8, 5.2, b - .66), (.12, 3.3, .10), 'iron') for e in (-1.5, -.5, .5, 1.5)]; [s.box((q * 5.0, y, b - .66), (2.6, .12, .10), 'iron') for y in (3.6, 4.7, 5.8, 6.8)]
            g = (f + b) / 2; hood = [(-1, f - 1.0, H + 1.55, w * .62 + .4, w + .7), (0, g, 13.6, 4.9, 7.2), (1, b + .9, 9.3, 7.0, v + .5)]
            for (e, z0, y0, i0, o0), (_, z1, y1, i1, o1) in zip(hood, hood[1:]):          # the roof: a flat middle, its sides falling to the gutters between the sheds
                y0d, y1d = (y0 - 1.5, y1 - 1.9) if e < 0 else (y0 - 1.9, y1 - .6)
                for up, mat in ((.28, 'roof'), (0, 'dark')):
                    P = np.array([(-i0, y0 + up, z0), (i0, y0 + up, z0), (i1, y1 + up, z1), (-i1, y1 + up, z1), (-o0, y0d + up, z0), (o0, y0d + up, z0), (o1, y1d + up, z1), (-o1, y1d + up, z1)]); F_ = [(3, 2, 1, 0), (7, 3, 0, 4), (2, 6, 5, 1)]; s.mesh(P, F_ if up else [q[::-1] for q in F_], mat, orient=False)
            for z, y in ((f - 1.0, H + 1.55), (b + .9, 9.3)):
                i, o, dn = (w * .62 + .4, w + .7, 1.5) if z < g else (7.0, v + .5, .6); s.tube([(-o, y - dn + .14, z), (-i, y + .14, z), (i, y + .14, z), (o, y - dn + .14, z)], .20, 'iron', n=4, phase=.5)
            for z in (f + 4.2, b - 3.2):                    # a smoke hood over where each engine's stack stands
                y = float(np.interp(z, [f - 1, g, b + .9], [H + 1.55, 13.6, 9.3])); s.rings([[(e * r, y + h, z + d * r) for e, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h, r in ((-.5, 1.25), (1.0, .95), (1.05, 1.15), (1.6, 1.1))], 'plate', cap0=False, cap1=False, crease=20); s.rings([[(e * r, y + h, z + d * r) for e, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for h, r in ((2.0, 1.5), (2.7, .2))], 'roof', crease=20); [s.box((e * .95, y + 1.8, z + d * .95), (.12, .7, .12), 'iron') for e in (-1, 1) for d in (-1, 1)]
            s.tube([(0, 12.6, g), (0, 9.4, g)], .05, 'iron', n=3); s.gem((0, 8.9, g), .36, .9, 'glow', n=6, low=.5); [s.box((q * .75, .05, (f + b) / 2 - .8), (.14, .16, b - f - 3), 'iron') for q in (-1, 1)]
            s.box((0, 0, 0), (.01, .01, .01), 'dark') if False else None
    for k in range(BAYS + 1):                               # the piers between, buttressed, a pipe down each; the outer walls
        a = k * BAY; s.box(D(A - .15, a, 5.2), (1.5, 10.8, 1.7), 'brick', rot=(0, a, 0), taper=(.86, .86)); s.box(D(A - .15, a, 10.8), (1.9, .5, 2.1), 'pale', rot=(0, a, 0)); s.gem(D(A - .15, a, 11.5), .34, .9, 'brass', n=6); s.tube([D(A - 1.2, a, .0), D(A - 1.2, a, 8.6), D(A - .7, a, 9.6)], .16, 'plate', n=5)
        if k in (0, BAYS):
            e = -1 if k == 0 else 1
            with s.at((0, 0, 0), (0, a, 0)):
                panel(s, [(A - 1.6, 0), (B - 1.2, 0), (B - 1.2, 9.0), ((A + B) / 2, 11.6), (A - 1.6, H)], [], lambda z, y: (e * .10, y, z), 'brick', (5, 5), flip=e < 0); panel(s, [(A, 0), (B - 1.2, 0), (B - 1.2, 9.0), ((A + B) / 2, 11.6), (A, H)], [], lambda z, y: (-e * .30, y, z), 'dark', (6, 6), flip=e > 0); [s.box((e * .4, 4.6, z), (1.0, 9.2, 1.2), 'brick', taper=(.5, .8)) for z in (A + 5, B - 4)]


@prop(F, 128, ground=None, colours=48)
def Turntable(s):
    """The turntable, let into the yard dead level: a round of iron plates, two rails across it. 17 m over all. Lies in a hole cut for it."""
    s.paint('top', 'plain', C(.5, .5, .5), brush=.0); s.step = 99; r = TABLE_R; P = [(r * math.sin(k * TAU / TABLE_N), 0, r * math.cos(k * TAU / TABLE_N)) for k in range(TABLE_N)]; s.mesh(np.array(P), [tuple(range(TABLE_N))], 'top', orient=False); g = np.random.default_rng(9); tone = g.random((64, 64))

    def lay(t, names):
        x, z = t.P[:, 0], t.P[:, 2]; q = np.hypot(x, z); a = (np.arctan2(x, z) / TAU) % 1; col = np.zeros((len(x), 3)); col[:] = (.36, .33, .36); i, j = np.floor(x / 1.4 + 32).astype(int) % 64, np.floor(z / 1.4 + 32).astype(int) % 64; col *= (.82 + .36 * tone[i, j])[:, None]; seam = (np.abs(x / 1.4 % 1 - .5) > .455) | (np.abs(z / 1.4 % 1 - .5) > .455); col[seam] *= .55
        bed = np.abs(x) < 1.75; k = np.floor(z / .62).astype(int); col[bed] = np.array([.40, .29, .21]) * (.78 + .4 * tone[k[bed] % 64, 3])[:, None]; col[bed & (np.abs(z / .62 % 1 - .5) > .40)] = (.16, .12, .11)
        for e in (-1, 1):
            d = np.abs(x - e * .95); col[d < .16] = (.20, .19, .23); col[d < .085] = (.74, .70, .70)
        rim = q > r - .95; col[rim] = (.24, .23, .27); teeth = rim & (q > r - .55) & (np.abs(a * 96 % 1 - .5) < .26); col[teeth] = (.60, .56, .56); col[(np.abs(q - (r - .95)) < .07)] = (.84, .62, .30); hub = q < .52; col[hub] = (.84, .62, .30); col[q < .26] = (.22, .20, .24)
        t.rgb[:] = col
    s.decal(lay)


@prop(F, 128)
def CoalStage(s):
    """Where the engines are coaled: a timber bunker on trestles, 17 m high, chutes over the track it stands across, a hoist at its back and a lamp on its gable. The track goes through it along z, clear 5.4 m wide and 6.4 high. Paint, Glow."""
    _iron(s); s.step = 1.9; g = np.random.default_rng(21)
    for x in (-4.4, 4.4):
        for z in (-3.6, 0, 3.6):
            s.box((x, 3.6, z), (.62, 7.6, .62), 'wood'); s.box((x, .1, z), (1.2, .7, 1.2), 'brick', taper=(.86, .86))
        for z0, z1 in ((-3.6, 0), (0, 3.6)):
            [s.tube([(x, a, z0), (x, b, z1)], .13, 'wood', n=4) for a, b in ((.9, 6.9), (6.9, .9))]
        s.box((x, 7.2, 0), (.7, .6, 9.0), 'wood')
    for z in (-3.6, 0, 3.6):
        s.box((0, 7.3, z), (10.4, .62, .62), 'wood'); [s.tube([(q * 4.3, 4.9, z), (q * 2.4, 7.0, z)], .15, 'wood', n=4) for q in (-1, 1)]
    s.rings([[(e * a, y, f * b) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, a, b in ((7.6, 3.4, 3.2), (9.4, 5.0, 4.4), (13.4, 5.0, 4.4))], 'board', cap0=True, cap1=False, crease=20); [s.box((q * 5.05, y, 0), (.22, .34, 9.0), 'iron') for q in (-1, 1) for y in (9.5, 11.4, 13.2)]; [s.box((0, y, q * 4.45), (10.2, .34, .22), 'iron') for q in (-1, 1) for y in (9.5, 11.4, 13.2)]
    s.blob((0, 13.0, 0), (4.6, 1.1, 4.0), 'coal', n=10, k=4)
    for x in (-4.8, 4.8):
        [s.box((x, 14.5, z), (.34, 2.4, .34), 'wood') for z in (-4.1, 0, 4.1)]
    s.rings([[(-5.9, 15.4, z), (0, 18.2, z), (5.9, 15.4, z), (5.9, 15.1, z), (0, 17.8, z), (-5.9, 15.1, z)] for z in (-5.0, 5.0)], 'roof', crease=20)
    for z in (-4.55, 4.55):
        s.mesh(np.array([(-5.0, 15.5, z), (5.0, 15.5, z), (0, 17.8, z)]), [(0, 1, 2)], 'paint', orient=False); s.mesh(np.array([(-5.0, 15.5, z), (5.0, 15.5, z), (0, 17.8, z)]) + [0, 0, .02 if z < 0 else -.02], [(2, 1, 0)], 'paint', orient=False); s.gem((0, 16.4, z * 1.06), .34, .6, 'glow', n=6)
    for q in (-1, 1):                                       # the chutes, one down, one drawn up, and their chains
        t = 32 if q > 0 else -8; e = (math.cos(math.radians(t)), math.sin(math.radians(t))); a = (q * 1.2, 8.0, q * 1.6); b = (a[0], a[1] - 3.4 * e[1] if t > 0 else a[1] + .2, a[2] + q * 2.8 * e[0]); s.rings([[(p[0] + x * w, p[1] + y * w, p[2]) for x, y in ((-.75, 0), (-.75, .7), (-.62, .7), (-.62, .12), (.62, .12), (.62, .7), (.75, .7), (.75, 0))] for p, w in ((a, 1.1), (b, .85))], 'plate', crease=20); [s.tube([(b[0] + x * .6, b[1] + .6, b[2]), (b[0] + x * .6, 9.6, q * 4.5)], .035, 'iron', n=3) for x in (-1, 1)]
    with s.at((0, 0, -4.9)):                                # the hoist: a mast, a bucket on its way up
        [s.box((q * 1.1, 8.4, 0), (.24, 17.4, .24), 'iron') for q in (-1, 1)]; [s.box((0, 1.6 + 2.5 * k, 0), (2.3, .16, .16), 'iron') for k in range(7)]; s.rings([[(e * a, y, f * b - .55) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, a, b in ((5.6, .62, .45), (6.9, .9, .6))], 'plate', cap1='coal', crease=20); s.tube([(0, 6.9, -.55), (0, 17.0, -.2)], .04, 'iron', n=3); s.ringtube((0, 17.3, 0), .6, .10, 'brass', n=10, k=4)
    for k in range(7):                                      # what's missed the tender
        a = g.uniform(0, TAU); s.blob((3.2 * math.sin(a) + (6.2 if k % 2 else -6.2), .16, 3.0 * math.cos(a)), (g.uniform(.4, .8), g.uniform(.3, .5), g.uniform(.4, .8)), 'coal', n=6, k=3)


@prop(F, 128, n=2)
def Coach(s, i):
    """Rolling stock, 12 m long, along z, on the same track as the engines: 0 a coach with lit windows and a step at either end, 1 a mail van with its door open and sacks in it. Paint, Glow."""
    _iron(s); s.paint('cream', 'plain', C(.90, .82, .64), brush=.4); s.paint('sack', 'plain', C(.80, .66, .46), brush=.8); s.step = 2.0; L = 5.6; W = 1.42
    s.box((0, .92, 0), (2.5, .30, 11.9), 'iron'); [s.tube([(q * 1.0, .72, -4.6), (0, .42, 0), (q * 1.0, .72, 4.6)], .05, 'plate', n=4) for q in (-1, 1)]
    for z in (-4.1, 4.1):                                   # bogies
        s.box((0, .62, z), (1.9, .30, 2.5), 'iron', bevel=.04)
        for e in (-.80, .80):
            for q in (-1, 1):
                s.tube([(q * .82, .46, z + e), (q * .98, .46, z + e)], .46, 'plate', n=10); s.tube([(q * .97, .46, z + e), (q * 1.05, .46, z + e)], .13, 'brass', n=6)
    s.box((0, 1.62, 0), (2 * W, 1.16, 2 * L), 'paint'); s.box((0, 1.10, 0), (2 * W + .10, .14, 2 * L + .06), 'brass'); s.box((0, 2.22, 0), (2 * W + .10, .10, 2 * L + .06), 'brass'); s.box((0, 3.36, 0), (2 * W, .34, 2 * L), 'cream')
    if i == 0:
        for q in (-1, 1):
            s.box((q * (W - .06), 2.72, 0), (.06, .96, 2 * L - .2), 'glow')
            for k in range(10):
                z = -L + .30 + (2 * L - .6) * k / 9; s.box((q * (W - .01), 2.72, z), (.12, 1.0, .30), 'cream')
            s.box((q * (W + .02), 3.02, 0), (.05, .07, 2 * L - .3), 'wood'); s.box((q * (W + .02), 1.62, 0), (.05, .30, 5.2), 'cream'); s.box((q * (W + .05), 1.62, 0), (.04, .16, 4.6), 'brass')
    else:
        for q in (-1, 1):
            for z0, z1 in ((-L, -1.2), (1.2, L)):
                s.box((q * (W - .03), 2.72, (z0 + z1) / 2), (.14, .98, z1 - z0), 'paint'); [s.box((q * (W + .05), 2.2, z), (.08, 2.1, .14), 'wood') for z in np.linspace(z0 + .1, z1 - .1, 4)]
            s.box((q * (W + .12), 2.14, 2.5 * q), (.10, 2.3, 2.3), 'wood'); s.box((q * (W + .19), 2.14, 2.5 * q), (.05, .22, 2.7), 'iron', rot=(40, 0, 0)); s.box((q * (W + .08), 3.36, .8 * q), (.10, .12, 6.4), 'iron'); s.box((q * (W + .02), 1.66, 0), (.04, 1.0, 2.3), 'dark')
        s.box((0, 2.72, 0), (1.9, .96, 2 * L - .2), 'dark'); g = np.random.default_rng(4)
        for q in (-1, 1):
            [s.blob((q * (.98 + .10 * (k % 2)), 2.42 + .30 * (k // 4), -.85 + .55 * (k % 4) + .1 * (k // 4)), (.32, .24, .32), 'sack', n=7, k=4) for k in range(7)]; s.gem((q * 1.2, 3.22, 1.0), .13, .30, 'glow', n=6, low=.5)
    s.rings([[((W + .16) * x, 3.52 + .52 * (1 - abs(x) ** 2.2), z) for x in (-1, -.8, -.5, 0, .5, .8, 1)] + [((W + .16) * x, 3.42, z) for x in (1, -1)] for z in (-L - .55, L + .55)], 'roof', crease=25)
    s.rings([[(.42 * a, y, z) for a, y in ((-1, 3.9), (-1, 4.28), (-1.25, 4.32), (0, 4.46), (1.25, 4.32), (1, 4.28), (1, 3.9))] for z in (-L + .8, L - .8)], 'roof', crease=25); [s.box((q * .43, 4.12, z), (.04, .22, .9), 'glow') for q in (-1, 1) for z in np.linspace(-L + 1.6, L - 1.6, 6)]
    for e in (-1, 1):                                       # the ends: a door, a rail round the step, a lamp, a coupling
        z = e * L; s.box((0, 2.72, z), (2 * W, 1.0, .10), 'cream'); s.box((0, 2.3, z + e * .06), (.86, 2.1, .08), 'wood'); s.box((0, 2.9, z + e * .11), (.52, .60, .04), 'glow'); s.box((0, 1.02, z + e * .48), (2.5, .12, .96), 'wood')
        for q in (-1, 1):
            s.tube([(q * 1.18, 1.05, z + e * .90), (q * 1.18, 3.5, z + e * .50)], .045, 'iron', n=4); s.tube([(q * 1.18, 1.95, z + e * .88), (q * .45, 1.95, z + e * .88)], .04, 'brass', n=4); s.tube([(q * .45, 1.05, z + e * .88), (q * .45, 1.95, z + e * .88)], .04, 'iron', n=4); [s.box((q * 1.18, .74 - .28 * k, z + e * .56), (.42, .06, .62), 'iron') for k in range(2)]
        s.gem((.92, 3.18, z + e * .16), .12, .26, 'glow', n=6, low=.5); s.tube([(0, .88, z + e * .6), (0, .88, z + e * 1.02)], .10, 'iron', n=5); s.blob((0, .88, z + e * 1.06), (.17, .17, .09), 'plate', n=6, k=4)


# ------------------------------------------------------------------ Thunder Mesa
def _slab(s, P, mats_, n=9, seed=1, step=1.5, wob=.06):
    """A body of worn stone: rings along (x, y, z, rx, rz), every course standing out or drawn in a little."""
    g = np.random.default_rng(seed); rings, k = [], 0
    for (x, y, z, a, b), (x1, y1, z1, a1, b1) in zip(P, P[1:]):
        m = max(1, round(math.dist((x, y, z), (x1, y1, z1)) / step))
        for i in range(m):
            o = 1 + (.07 if k % 2 else -.05) + g.uniform(-.025, .025); k += 1
            for e in (0, .84):
                q = (i + e) / m; rx, rz = (a + (a1 - a) * q) * o, (b + (b1 - b) * q) * o; rings.append([(x + (x1 - x) * q + rx * math.sin(TAU * j / n) * (1 + wob * math.sin(3 * j + k)), y + (y1 - y) * q, z + (z1 - z) * q + rz * math.cos(TAU * j / n) * (1 + wob * math.cos(2 * j + k))) for j in range(n)])
    for i in range(len(rings) - 1):
        s.rings([rings[i], rings[i + 1]], mats_[(i // 2) % len(mats_)], cap0=i == 0, cap1=i == len(rings) - 2, crease=20)


def _limb(s, p, q, r0, r1, mats_, n=7):
    """A limb of the same stone lying any way round: three blocks end to end."""
    p, q = np.array(p, float), np.array(q, float); u = (q - p) / np.linalg.norm(q - p); m = max(2, round(np.linalg.norm(q - p) / 1.5))
    for k in range(m):
        a, b = p + (q - p) * (k - .04) / m, p + (q - p) * (k + 1.0) / m; ra, rb = r0 + (r1 - r0) * k / m, r0 + (r1 - r0) * (k + 1) / m; s.tube([a, a + u * .14, b - u * .14, b], [ra * .86, ra * 1.04, rb * 1.0, rb * .84], mats_[k % len(mats_)], n=n, phase=.5)


def _stone(s, glow=C(.62, .86, 1)):
    s.paint('a', 'stone', C(.66, .50, .42), crack=3); s.paint('b', 'stone', C(.76, .60, .48), crack=3); s.paint('c', 'stone', C(.50, .38, .36), crack=3); s.paint('moss', 'plain', C(.52, .60, .42), brush=.9); s.paint('bronze', 'metal', C(.62, .48, .32), rust=C(.36, .52, .46)); s.paint('dark', 'plain', C(.16, .13, .16)); s.paint('glow', 'glow', glow, slot='Glow'); s.paint('gold', 'metal', C(.90, .70, .34)); s.paint('heart', 'glow', C(1, .74, .30), slot='Heart'); s.paint('rope', 'wood', C(.66, .52, .36))


@prop(F, 128, n=2)
def StoneWarden(s, i):
    """One of the Wardens who doesn't walk any more, 15 m: a giant of stacked stone with a tortoise's patient face. 0 stands with both hands on a stave; 1 kneels, one hand out flat as if for something to land on it. Looks along +z. Glow (its eyes, the runes on its chest)."""
    _stone(s); s.step = 1.8; K = ('a', 'b', 'a', 'c'); y0 = 0 if i == 0 else -3.4
    if i == 0:
        [_slab(s, [(q * 2.0, -.5, .1, 1.5, 1.7), (q * 1.9, 2.4, 0, 1.25, 1.35), (q * 1.5, 5.2, 0, 1.35, 1.45)], K, 8, 3 + q) for q in (-1, 1)]; [s.box((q * 2.0, .3, .9), (2.6, 1.1, 3.0), 'c', bevel=.2) for q in (-1, 1)]
    else:
        _slab(s, [(-2.0, -.5, 1.6, 1.6, 1.7), (-2.0, 2.6, 1.8, 1.5, 1.5)], K, 8, 3); _limb(s, (-2.0, 2.9, 2.4), (-1.4, 2.7, -1.2), 1.55, 1.75, K, 8); s.box((-2.0, .3, 2.6), (2.6, 1.1, 3.0), 'c', bevel=.2); _limb(s, (2.1, 1.0, 1.8), (1.7, 1.2, -2.6), 1.55, 1.25, K, 8); _limb(s, (1.7, 2.6, -.4), (2.1, 1.1, 1.6), 1.6, 1.5, K, 8); s.box((2.0, .4, -2.8), (2.4, 1.2, 2.6), 'c', bevel=.2)
    _slab(s, [(0, 4.6 + y0, 0, 2.7, 2.1), (0, 7.0 + y0, .1, 3.3, 2.5), (0, 9.4 + y0, .1, 3.9, 2.7), (0, 10.6 + y0, 0, 2.6, 2.1)], K, 10, 6)          # trunk and shoulders
    s.lathe([(2.9, 0), (3.2, .6), (3.0, 1.2)], 'c', n=10) if False else None
    s.rings([[(3.9 * w * math.sin(TAU * k / 8 + .39), 8.1 + y0 + 3.4 * w * math.cos(TAU * k / 8 + .39), -2.0 - d) for k in range(8)] for w, d in ((1.0, 0), (1.04, .7), (.74, 1.7), (.30, 2.3))], 'c', cap0=False, crease=20); [s.rings([[(cx + r * math.sin(TAU * k / 6), cy + y0 + r * math.cos(TAU * k / 6), z) for k in range(6)] for r, z in ((1.05, -3.2), (.95, -4.1))], 'b', cap0=False, crease=20) for cx, cy in ((0, 8.2), (-1.75, 9.6), (1.75, 9.6), (-1.75, 6.9), (1.75, 6.9))]          # the shell on its back
    h = 12.4 + y0; _slab(s, [(0, 10.4 + y0, .4, 1.3, 1.3), (0, 11.4 + y0, 1.0, 1.35, 1.4)], K, 8, 7); s.blob((0, h, 1.6), (1.75, 1.45, 2.0), 'b', n=10, k=6); s.blob((0, h - .45, 3.2), (1.15, .80, .95), 'a', n=8, k=5); s.spike((0, h - .1, 3.9), (0, h - .85, 4.45), .42, 'c', n=5)
    for q in (-1, 1):
        s.blob((q * 1.12, h + .42, 2.75), (.62, .42, .50), 'c', n=7, k=4); s.gem((q * 1.16, h + .22, 3.12), .24, .50, 'glow', n=6, rot=(90, 0, 0)); s.tube([(q * .55, h - .72, 4.0), (q * 1.05, h - .62, 3.4), (q * 1.5, h - .5, 2.5)], [.06, .08, .05], 'dark', n=4); s.box((q * .8, h + 1.35, 1.2), (.8, .5, 1.6), 'c', rot=(0, 0, q * -14), bevel=.1)
    s.slab([(1.1 * math.sin(TAU * k / 10), 1.1 * math.cos(TAU * k / 10)) for k in range(10)], .22, 'glow', c=(0, 8.7 + y0, 2.72)); s.slab([(.78 * math.sin(TAU * k / 10), .78 * math.cos(TAU * k / 10)) for k in range(10)], .30, 'c', c=(0, 8.7 + y0, 2.74)); s.slab([(0, .55), (.16, .1), (.5, 0), (.16, -.1), (0, -.55), (-.16, -.1), (-.5, 0), (-.16, .1)], .36, 'glow', c=(0, 8.7 + y0, 2.76))
    if i == 0:
        for q in (-1, 1):
            _slab(s, [(q * 4.2, 9.6, 0, 1.25, 1.3), (q * 4.5, 7.2, 1.0, 1.0, 1.05)], K, 7, 8 + q); _limb(s, (q * 4.6, 7.2, .8), (q * 1.1, 7.0, 4.3), 1.10, .85, K)
        s.tube([(0, -.4, 4.7), (.1, 5, 4.65), (0, 10.6, 4.7)], [.52, .42, .46], 'bronze', n=7); s.blob((0, 7.0, 4.6), (1.5, .85, 1.0), 'b', n=8, k=5); s.gem((0, 11.7, 4.7), .72, 2.0, 'glow', n=6, low=.4); [s.belt((0, y, 4.68), .5, .5, .34, .12, 'gold', n=7) for y in (1.4, 4.2, 10.4)]
    else:
        _slab(s, [(-4.2, 9.6 + y0, 0, 1.25, 1.3), (-4.4, 7.0 + y0, 1.2, 1.0, 1.05)], K, 7, 8); _limb(s, (-4.5, 7.0 + y0, 1.0), (-2.3, 6.4 + y0, 3.5), 1.08, .90, K); s.blob((-2.1, 6.3 + y0, 3.7), (1.1, .7, .9), 'b', n=7, k=4); _slab(s, [(4.2, 9.6 + y0, 0, 1.25, 1.3), (4.6, 7.4 + y0, 1.8, 1.0, 1.05)], K, 7, 11); _limb(s, (4.7, 7.4 + y0, 1.4), (4.2, 7.7 + y0, 5.6), 1.08, .85, K); s.box((4.2, 7.9 + y0, 6.4), (2.8, .7, 2.4), 'b', bevel=.18); [s.box((4.2 + .8 * f, 7.9 + y0, 8.0), (.62, .55, 1.3), 'a', rot=(-10, 0, 0), bevel=.12) for f in (-1.3, -.4, .5, 1.4)]
    for k in range(7):
        a = 1.1 * k; s.blob((3.2 * math.sin(a), 10.3 + y0 + .2 * math.cos(3 * a), 1.9 * math.cos(a) - .4), (.95, .28, .8), 'moss', n=6, k=3)


@prop(F, 128)
def StormSpire(s):
    """What the mesa was named for: a spire of stone the lightning has struck so often that it's glass at the tip, 24 m, the Wardens' bronze rings hung round it to sing when it does. Glow."""
    _stone(s); s.step = 1.8; _slab(s, [(0, -.6, 0, 4.4, 4.2), (.3, 3, .1, 3.4, 3.2), (.1, 8, -.2, 2.5, 2.4), (-.5, 13, .2, 1.8, 1.7), (-.2, 17, .5, 1.15, 1.1), (.2, 19.5, .3, .8, .75)], ('a', 'c', 'b', 'a'), 9, 5, 1.6); g = np.random.default_rng(8)
    s.gem((.25, 21.6, .3), 1.05, 4.6, 'glow', n=6, low=.35)
    for k in range(5):
        a = TAU * k / 5 + .4; s.gem((.25 + 1.0 * math.sin(a), 19.6 + .3 * (k % 2), .3 + 1.0 * math.cos(a)), .34, 1.9, 'glow', n=5, rot=(26 * math.cos(a), 0, -26 * math.sin(a)), low=.3)
    P = [(2.62 * (1 - y / 26) * 1.32 * math.sin(y * 1.1), y, 2.6 * (1 - y / 26) * 1.32 * math.cos(y * 1.1)) for y in np.linspace(.4, 18.6, 22)]; s.tube(P, [.16] * 22, 'glow', n=4)          # the vein the lightning leaves
    for y, r, t in ((6.2, 4.1, 7), (10.6, 3.3, -9), (14.6, 2.6, 8)):
        with s.at((0, y, 0), (t, 0, t * .6)):
            s.ringtube((0, 0, 0), r, .20, 'bronze', n=16, k=5, rot=(90, 0, 0)); [s.tube([(r * math.sin(a), 0, r * math.cos(a)), (r * 1.0 * math.sin(a), -1.5, r * math.cos(a))], .05, 'rope', n=3) for a in np.linspace(0, TAU, 9)[:-1]]; [s.lathe([(.05, 0), (.16, -.14), (.24, -.62), (.32, -.82)], 'gold', n=6, cap1=False) if False else s.box((r * math.sin(a), -1.9, r * math.cos(a)), (.34, .85, .10), 'gold', rot=(0, math.degrees(a), 0), taper=(.5, 1)) for a in np.linspace(0, TAU, 9)[:-1]]
            [s.tube([(r * math.sin(a), 0, r * math.cos(a)), (.8 * math.sin(a), 1.9, .8 * math.cos(a))], .07, 'rope', n=3) for a in np.linspace(.3, TAU + .3, 5)[:-1]]
    for k in range(6):                                      # smaller stones round it, some split
        a = TAU * k / 6 + .3; r = 4.9 + .4 * (k % 2); h = g.uniform(1.6, 3.4); _slab(s, [(r * math.sin(a), -.4, r * math.cos(a), .95, .85), (r * 1.03 * math.sin(a), h, r * 1.03 * math.cos(a), .62, .55)], ('c', 'a'), 7, 20 + k, 1.1); k % 2 or s.gem((r * 1.03 * math.sin(a), h + .3, r * 1.03 * math.cos(a)), .30, .9, 'glow', n=5, low=.4)


@prop(F, 128)
def HeartstoneGate(s):
    """The way down to the Heartstone, sealed: a round door of stone 11 m across in a frame of the living rock, three rings of runes that turn, a light in the crack that never goes out, and a Warden's face on either side. Looks along +z, its foot at 0, 17 m high. Glow (runes), Heart."""
    _stone(s); s.step = 1.9; g = np.random.default_rng(31); c = 6.4
    _slab(s, [(-9.2, -.6, -1.2, 3.4, 3.6), (-8.6, 6, -1.2, 2.9, 3.1), (-7.6, 11.5, -1.2, 2.7, 2.9)], ('a', 'b', 'c'), 8, 2, 1.7); _slab(s, [(9.2, -.6, -1.2, 3.4, 3.6), (8.6, 6, -1.2, 2.9, 3.1), (7.6, 11.5, -1.2, 2.7, 2.9)], ('a', 'b', 'c'), 8, 3, 1.7)
    for k in range(9):                                      # the arch: great stones, a key
        a = math.radians(-76 + 19 * k); s.box((7.4 * math.sin(a), c + 7.4 * math.cos(a), -.9), (2.9 if k != 4 else 3.4, 2.6 if k != 4 else 3.6, 3.6 if k != 4 else 4.4), ('a', 'b')[k % 2] if k != 4 else 'c', rot=(0, 0, -math.degrees(a)), taper=(1.0, .96), bevel=.16)
    s.gem((0, c + 8.2, 1.5), .6, 1.4, 'heart', n=6, low=.5)
    ring = lambda r0, r1, z, mat, n=24, lip=.35: s.rings([[(r * math.sin(TAU * k / n), c + r * math.cos(TAU * k / n), zz) for k in range(n)] for r, zz in ((r1, z - 1.0), (r1, z), (r0, z), (r0, z - lip))], mat, cap0=False, cap1=False, crease=20)
    ring(4.5, 5.9, .30, 'b'); ring(2.9, 4.4, .02, 'a'); ring(1.5, 2.8, .30, 'c'); s.rings([[(r * math.sin(TAU * k / 16), c + r * math.cos(TAU * k / 16), z) for k in range(16)] for r, z in ((1.5, -.1), (.02, -.05))], 'heart', cap0=False, cap1=False); s.slab([(0, 1.35), (.34, .34), (1.35, 0), (.34, -.34), (0, -1.35), (-.34, -.34), (-1.35, 0), (-.34, .34)], .50, 'gold', c=(0, c, .08)); s.gem((0, c, .50), .46, .9, 'heart', n=8, rot=(90, 0, 0))
    for r, m, z in ((5.2, 14, .32), (3.65, 10, .04), (2.15, 6, .32)):
        for k in range(m):
            a = TAU * (k + .5 * (m == 10)) / m; t = -math.degrees(a); w = .42 if m > 6 else .34
            with s.at((r * math.sin(a), c + r * math.cos(a), z), (0, 0, t)):
                j = (k * 5 + m) % 4; [s.box(p, q, 'glow') for p, q in (((0, 0, .03), (.13, 2 * w, .10)),) + ((((.20, w * .5, .03), (.34, .12, .10)),) if j % 2 else (((-.18, -w * .4, .03), (.32, .12, .10)),)) + ((((0, -w, .03), (.52, .12, .10)),) if j > 1 else (((.17, 0, .03), (.12, .5, .10)),))]
    for q in (-1, 1):                                       # the seams of light where it would part
        s.box((q * .03 - .03, c, .33), (.10, 2 * 5.85, .05), 'heart') if q > 0 else None
        h = 8.4; s.blob((q * 8.7, h, 1.7), (1.5, 1.7, 1.3), 'b', n=9, k=6); s.blob((q * 8.7, h - .7, 2.9), (.95, .70, .75), 'a', n=7, k=4); s.spike((q * 8.7, h - .4, 3.4), (q * 8.7, h - 1.1, 3.9), .34, 'c', n=5)
        for e in (-1, 1):
            s.gem((q * 8.7 + e * .72, h + .30, 2.78), .20, .42, 'glow', n=6, rot=(90, 0, 0)); s.box((q * 8.7 + e * .75, h + .80, 2.55), (.9, .34, .9), 'c', rot=(0, 0, -14 * e), bevel=.08)
        s.lathe([(1.15, 0), (1.0, .4), (.45, .7), (.40, 1.5), (.95, 2.0), (1.1, 2.5)], 'bronze', n=9) if False else None
        with s.at((q * 6.6, 0, 2.6)):                       # a bowl of light before each
            s.lathe([(.95, 0), (.80, .35), (.34, .60), (.30, 1.35), (.85, 1.80), (1.0, 2.15), (.84, 2.15)], 'bronze', n=9); s.gem((0, 2.3, 0), .62, 1.3, 'heart', n=6, low=.35)
    for k in range(4):                                      # steps, worn hollow
        s.box((0, .16 + .30 * (3 - k) - .3, 1.2 + .8 * k), (11.6 - .2 * k, .32, 1.1), ('b', 'a')[k % 2], bevel=.06)
    s.mesh(np.array([(6.2 * math.sin(TAU * k / 20), c + 6.2 * math.cos(TAU * k / 20), -.75) for k in range(20)]), [tuple(range(20))], 'dark', orient=False)
    for k in range(10):
        a = g.uniform(-1.3, 1.3); s.blob((8.9 * math.sin(a), c + 8.7 * math.cos(a), g.uniform(-1.6, .6)), (g.uniform(.7, 1.3), .30, g.uniform(.6, 1.1)), 'moss', n=6, k=3)


# ------------------------------------------------------------------ Lonesome Bend
@prop(F, 128)
def GhostChapel(s):
    """The chapel at Lonesome Bend: boards gone grey, its steeple leaning, its bell still ringing the hours for nobody; a light in the windows that isn't a lamp. 10 m wide, 25 high, its door along +z, on steps. Glow (that light), Paint."""
    s.paint('board', 'wood', C(.62, .60, .60), grain='x', plank=.34); s.paint('dark', 'wood', C(.30, .27, .31), grain='y', plank=.5); s.paint('trim', 'wood', C(.78, .75, .72), grain='y', plank=.4); s.paint('roof', 'shingle', C(.30, .28, .36)) if False else s.paint('roof', 'wood', C(.30, .28, .37), grain='x', plank=.42); s.paint('ink', 'plain', C(.08, .08, .11)); s.paint('glow', 'glow', C(.50, 1, .86), slot='Glow'); s.paint('brass', 'metal', C(.56, .60, .46), rust=C(.30, .48, .42)); s.paint('stone', 'stone', C(.46, .44, .48), crack=5); s.step = 1.7; g = np.random.default_rng(66); w, h, z0, z1 = 4.6, 6.4, -14.0, 0.0
    s.box((0, .35, -7), (9.8, 1.5, 14.6), 'stone', taper=(.98, .99))
    for q in (-1, 1):                                       # the nave's sides, three windows in each
        with s.at((q * w, 1.0, 0), (0, 90 * q, 0)):
            W = [hole(-q * z, 1.5, 1.5, 3.3, .75) for z in (-11.2, -7.2, -3.2)]; panel(s, [(-14, 0), (0, 0), (0, h), (-14, h)] if q < 0 else [(0, 0), (14, 0), (14, h), (0, h)], W, lambda u, v: (u, v, 0), 'board', (4, 4))
            for z in (-11.2, -7.2, -3.2):
                u = -q * z; s.mesh(np.array([(x, y, -.10) for x, y in hole(u, 1.5, 1.5, 3.3, .75)]), [tuple(range(9))], 'glow', orient=False); [s.box((u + e * .84, 3.0, .05), (.20, 3.2, .16), 'trim') for e in (-1, 1)]; s.box((u, 1.42, .10), (2.1, .20, .34), 'trim'); s.box((u, 3.1, -.02), (.10, 3.2, .08), 'dark'); s.box((u, 2.9, -.02), (1.5, .10, .08), 'dark'); s.box((u + .3, 3.4, .10), (1.9, .30, .07), 'dark', rot=(0, 0, g.uniform(-28, 28))) if z != -7.2 else None
            [s.box((x, h / 2, .06), (.26, h, .16), 'trim') for x in ((-13.9, -.1) if q < 0 else (.1, 13.9))]
    front = [(-w, 0), (w, 0), (w, h), (0, h + 4.4), (-w, h)]; D = hole(0, 0, 2.3, 3.9, 1.15)
    with s.at((0, 1.0, 0)):
        panel(s, front, [D], lambda u, v: (u, v, 0), 'board', (4, 4)); panel(s, front, [], lambda u, v: (u, v, z0), 'board', (4, 4), flip=True); s.mesh(np.array([(x, y, -.5) for x, y in D]), [tuple(range(len(D)))], 'ink', orient=False)
        for q in (-1, 1):                                   # doors, one off its hinge
            s.box((q * (1.45 if q > 0 else 1.75), 1.9, .5 if q > 0 else .34), (1.15, 3.6, .12), 'dark', rot=(0, q * 62, 0 if q > 0 else 9)); s.box((q * 1.30, 2.0, .06), (.26, 4.0, .18), 'trim')
        s.box((0, 4.2, .06), (3.2, .30, .22), 'trim', rot=(0, 0, 3)); s.slab([(.72 * math.sin(TAU * k / 12), .72 * math.cos(TAU * k / 12)) for k in range(12)], .10, 'glow', c=(0, 6.6, .02)); s.ringtube((0, 6.6, .06), .80, .10, 'trim', n=12, k=4); [s.box((0, 6.6, .10), (.09, 1.5, .06), 'dark', rot=(0, 0, 45 * k)) for k in range(4)]
    for q in (-1, 1):                                       # the roof, a hole in it
        P = [(q * (w + .7), 1.0 + h - .62, .7), (q * (w + .7), 1.0 + h - .62, z0 - .7), (0, 1.0 + h + 4.5, z0 - .7), (0, 1.0 + h + 4.5, .7)]; u = lambda a, b: tuple(np.array(P[0]) * (1 - a) * (1 - b) + np.array(P[1]) * a * (1 - b) + np.array(P[2]) * a * b + np.array(P[3]) * (1 - a) * b); H = [[(.44, .30), (.70, .26), (.74, .66), (.50, .74)]] if q > 0 else []
        for dy, flip in ((.16, q < 0), (0, q > 0)):
            panel(s, [(0, 0), (1, 0), (1, 1), (0, 1)], H, lambda a, b: tuple(np.array(u(a, b)) + [0, dy, 0]), 'roof' if dy else 'dark', (.25, .5), flip=not flip)
        if q > 0:
            [s.box(tuple(np.array(u(.47 + .09 * k, .48)) + [0, -.05, 0]), (.14, .14, 3.4), 'dark', rot=(0, 90, 0) if False else (0, 90, 43.7)) for k in range(4)]
    s.box((0, 1.0 + h + 4.62, -6.65), (.34, .26, 14.9), 'trim')
    with s.at((0, 0, -2.2), (0, 0, 4.5)):                   # the steeple, not as straight as it was
        s.box((0, 12.0, 0), (3.6, 5.0, 3.6), 'board'); [s.box((a * 1.78, 12.0, b * 1.78), (.30, 5.2, .30), 'trim') for a in (-1, 1) for b in (-1, 1)]; s.box((0, 14.6, 0), (4.3, .34, 4.3), 'trim')
        for a in (-1, 1):
            for b in (-1, 1):
                s.box((a * 1.6, 16.2, b * 1.6), (.36, 3.0, .36), 'trim')
        for k in range(4):
            with s.at((0, 0, 0), (0, 90 * k, 0)):
                s.tube([(1.5 * math.cos(a), 16.5 + 1.1 * math.sin(a), 1.62) for a in np.linspace(0, math.pi, 7)], .15, 'trim', n=4); s.box((0, 15.1, 1.62), (3.0, .12, .12), 'trim')
        s.box((0, 17.8, 0), (4.4, .32, 4.4), 'trim'); s.rings([[(e * r, y, f * r) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, r in ((17.85, 2.35), (18.5, 1.85), (24.0, .10))], 'roof', crease=20); s.tube([(0, 23.6, 0), (0, 25.6, 0)], .07, 'brass', n=5); s.slab([(-.75, -.06), (.55, -.06), (.55, -.20), (.92, 0), (.55, .20), (.55, .06), (-.75, .06)], .07, 'brass', c=(0, 24.9, 0), rot=(0, 24, 0)); s.blob((-.05, 25.75, 0), (.34, .24, .16), 'dark', n=7, k=4); s.blob((.26, 25.98, .12), (.15, .14, .13), 'dark', n=6, k=4); s.spike((.36, 25.96, .16), (.62, 25.90, .27), .05, 'brass', n=4); s.spike((-.28, 25.72, -.1), (-.74, 25.60, -.3), .12, 'dark', n=4)          # a crow for a weathercock
        with s.at((0, 17.2, 0), (0, 0, -13)):               # the bell, on its way over
            s.lathe([(.16, 0), (.42, -.18), (.52, -.62), (.66, -1.20), (.96, -1.60), (.90, -1.66), (.60, -1.24)], 'brass', n=11); s.tube([(0, -.6, 0), (.10, -1.85, 0)], [.05, .06], 'dark', n=5); s.blob((.11, -1.92, 0), .17, 'dark', n=6, k=4); s.box((0, .10, 0), (2.6, .24, .24), 'dark')
        s.gem((0, 15.4, 0), .26, .9, 'glow', n=6, low=.5)
    for k in range(4):
        s.box((0, .84 - .26 * k, .55 + .46 * k), (3.8 + .3 * k, .28, .54), 'stone')
    for q in (-1, 1):
        s.box((q * 3.4, .72, .9), (.5, .30, .5), 'stone'); s.gem((q * 3.4, 1.25, .9), .15, .52, 'glow', n=6, low=.4)
    for k, (x, y, z, t) in enumerate(((-3.8, .55, 1.6, 20), (4.4, .52, 2.2, -36), (5.7, .50, -5.5, 80), (-5.9, .5, -9.0, 100))):
        s.box((x, y - .4, z), (2.4, .10, .34), 'dark', rot=(0, t, 6 * (k % 2)))


# ------------------------------------------------------------------ the boroughs of Bigdig
def _gob(s, glow=C(1, .80, .42)):
    """What goblins build with: whatever was lying about, bolted."""
    s.paint('tin', 'metal', C(.44, .42, .46), rust=C(.56, .32, .18)); s.paint('iron', 'metal', C(.27, .26, .31), rust=C(.44, .26, .17)); s.paint('brass', 'metal', C(.86, .64, .28)); s.paint('copper', 'metal', C(.76, .44, .28), rust=C(.32, .56, .48)); s.paint('paint', 'plain', C(.96, .96, .96), slot='Paint', brush=.5); s.paint('cream', 'plain', C(.94, .88, .72), brush=.4); s.paint('ink', 'plain', C(.10, .09, .13)); s.paint('wood', 'wood', C(.44, .32, .26), grain='x', plank=.4); s.paint('glow', 'glow', glow, slot='Glow'); s.paint('neon', 'glow', C(1, 1, 1), slot='Neon'); s.paint('brick', 'masonry', C(.44, .30, .30)); s.paint('red', 'plain', C(.80, .24, .20), brush=.4); s.paint('coin', 'metal', C(1, .80, .34)); s.paint('hazard', 'plain', C(.96, .72, .16), brush=.4); s.paint('coal', 'stone', C(.17, .15, .19), crack=8)


def _cog(s, c, r, teeth, w, mat, rot=(0, 0, 0), hole_=.42, tooth=.14, n=0):
    """A toothed wheel standing in the plane z = 0 at c."""
    with s.at(c, rot):
        P = [(r * q * math.sin((k + d) * TAU / teeth), r * q * math.cos((k + d) * TAU / teeth)) for k in range(teeth) for d, q in ((-.32, 1), (-.20, 1 + tooth), (.20, 1 + tooth), (.32, 1))]; m = len(P); inn = [(r * hole_ * math.sin((k + .5 - .5) * TAU / m), r * hole_ * math.cos((k + .5 - .5) * TAU / m)) for k in range(m)]
        s.rings([[(x, y, z) for x, y in q] for q, z in ((inn, -w / 2), (P, -w / 2), (P, w / 2), (inn, w / 2), (inn, -w / 2))], mat, cap0=False, cap1=False, crease=25)
        for k in range(5):
            a = TAU * k / 5; s.tube([(r * hole_ * 1.02 * math.sin(a), r * hole_ * 1.02 * math.cos(a), 0), (.10 * r * math.sin(a), .10 * r * math.cos(a), 0)], w * .34, mat, n=4, phase=.5)
        s.tube([(0, 0, -w * .8), (0, 0, w * .8)], r * .15, 'brass', n=8)


@prop(F, 128)
def GrandTill(s):
    """The Company's counting house on Sprocket Row: somebody built it to look like a till and then somebody else built it bigger. 13 m wide, 17 high; the drawer's the porch, the keys are its windows, the crank turns if you know who to ask. Looks to +z. Paint, Glow, Neon."""
    _gob(s); s.step = 1.6; w = 5.6
    side = [(-5.2, 0), (4.6, 0), (4.6, 3.6), (3.3, 5.0), (1.4, 9.4), (.4, 10.2), (.4, 13.4), (-.4, 14.6), (-2.6, 15.0), (-4.6, 14.0), (-5.2, 12.4)]          # (z, y)
    s.rings([[(x, y, z) for z, y in side] for x in (-w, w)], 'paint', crease=30)
    for q in (-1, 1):
        s.tube([(q * (w + .06), y, z) for z, y in side], .22, 'brass', n=5); s.tube([(q * w * .985, y + .1, z) for z, y in side[3:5]], .16, 'brass', n=4)
    for r in range(4):                                      # the keys: rows of round windows, stepping up the slope
        t = (r + .5) / 4; y, z = 5.0 + 4.4 * t, 3.3 - 1.9 * t
        s.box((0, y - .30, z + .34), (10.4, .26, .9), 'tin')
        for k in range(7):
            x = -4.35 + 1.45 * k; s.tube([(x, y - .1, z + .1), (x, y + .30, z + .62)], [.54, .50], 'cream', n=9); s.tube([(x, y + .29, z + .60), (x, y + .34, z + .66)], [.42, .40], 'glow' if (k * 3 + r) % 4 else 'ink', n=9)
    s.box((0, 11.9, .62), (9.6, 2.7, .5), 'brass'); s.box((0, 11.9, .90), (8.7, 2.1, .12), 'ink')          # what's owed
    for k in range(5):
        x = -3.4 + 1.7 * k; s.box((x, 11.9, .98), (1.35, 1.75, .08), 'cream'); s.slab([(-.36, .58), (.36, .58), (.36, .36), (.10, .36), (.10, -.36), (.36, -.36), (.36, -.58), (-.36, -.58), (-.36, -.36), (-.10, -.36), (-.10, .36), (-.36, .36)], .06, 'neon', c=(x, 11.9, 1.04)) if k % 2 else s.ringtube((x, 11.9, 1.04), .44, .09, 'neon', n=10, k=4)
    s.box((0, 15.3, -2.0), (4.6, .9, 2.6), 'brass', bevel=.2); s.gem((0, 16.6, -2.0), .9, 1.8, 'neon', n=8, low=.4)
    s.box((0, 1.5, 6.4), (10.4, 2.0, 3.6), 'wood'); s.box((0, 2.56, 6.4), (10.0, .16, 3.4), 'tin'); s.box((0, 1.5, 8.26), (11.0, 2.4, .34), 'paint'); s.ringtube((0, 1.5, 8.6), .62, .14, 'brass', n=12, k=5)          # the drawer, and what's in it
    g = np.random.default_rng(7)
    for k in range(34):
        x, z = g.uniform(-4.5, 4.5), g.uniform(5.0, 7.8); s.tube([(x, 2.62 + .16 * (k % 3), z), (x + g.uniform(-.05, .05), 2.76 + .16 * (k % 3), z)], .46, 'coin', n=8)
    for q in (-1, 1):                                       # doors either side of it, under lamps
        s.box((q * 4.1, 1.5, 4.66), (1.5, 2.9, .16), 'ink') if False else None; s.gem((q * 5.0, 4.4, 5.0), .24, .62, 'glow', n=6, low=.5); s.tube([(q * 5.0, 5.2, 4.2), (q * 5.0, 5.2, 5.0), (q * 5.0, 4.8, 5.0)], .05, 'iron', n=4)
    with s.at((w + .5, 8.4, -1.8)):                         # the crank
        s.tube([(-.6, 0, 0), (.9, 0, 0)], .52, 'brass', n=9); s.tube([(.7, 0, 0), (.9, 3.4, 1.6)], [.30, .24], 'iron', n=6); s.blob((1.2, 3.7, 1.75), (.66, .66, .66), 'red', n=8, k=5)
    for q, h in ((-3.6, 3.0), (-2.4, 2.2)):
        s.tube([(q, 14.2, -3.8), (q, 15.2 + h, -3.8)], .36, 'copper', n=7); s.lathe([(.36, 0), (.58, .10), (.58, .40), (.30, .40)], 'copper', n=7) if False else s.belt((q, 15.2 + h, -3.8), .36, .36, .40, .16, 'copper', n=7)
    for x in (-w, w):
        s.box((x, .3, -.3), (.9, .8, 10.4), 'iron')


@prop(F, 128)
def CogGate(s):
    """The arch over a street in Bigdig: half a pit-winder's cog on two girders, bulbs in every tooth, a sign hung in its hub. 23 m across, 17 high, clear 8.4 m over the road. Looks along z. Paint, Glow, Neon."""
    _gob(s); s.step = 1.6; R, y0 = 8.4, 8.6
    for q in (-1, 1):
        for z in (-.8, .8):
            s.box((q * 10.4, 4.6, z), (.5, 9.6, .5), 'iron'); [s.tube([(q * 10.4, y, -.8), (q * 10.4, y + 1.7, .8)] if k % 2 else [(q * 10.4, y, .8), (q * 10.4, y + 1.7, -.8)], .09, 'tin', n=4) for k, y in enumerate((.8, 2.5, 4.2, 5.9, 7.2))] if z > 0 else None
        s.box((q * 10.4, .3, 0), (2.4, 1.2, 3.2), 'brick', taper=(.86, .86)); s.box((q * 10.4, 9.4, 0), (2.0, .7, 2.4), 'brass'); s.gem((q * 10.4, 10.3, 0), .42, 1.1, 'glow', n=6, low=.4); s.tube([(q * 10.4, 6.4, 0), (q * 8.6, 8.4, 0)], .22, 'iron', n=5)
    s.box((0, 8.9, 0), (20.6, .9, 1.7), 'iron'); s.box((0, 8.9, 0), (20.8, .24, 1.9), 'brass')
    n = 11; arc_ = lambda r, k: (r * math.cos(math.pi * k / n), y0 + .6 + r * math.sin(math.pi * k / n)); P = []
    for k in range(n):
        for d, q in ((.12, R), (.24, R + 1.3), (.76, R + 1.3), (.88, R)):
            P.append(arc_(q, k + d))
    outer, inner = [(R, y0 + .6)] + P + [(-R, y0 + .6)], [(R * .72 * math.cos(math.pi * i / (len(P) + 1)), y0 + .6 + R * .72 * math.sin(math.pi * i / (len(P) + 1))) for i in range(len(P) + 2)]
    s.rings([[(x, y, z) for x, y in q] for q, z in ((inner, -.45), (outer, -.45), (outer, .45), (inner, .45), (inner, -.45))], 'copper', closed=False, cap0=False, cap1=False, crease=25)
    for k in range(5):
        a = math.pi * (k + .5) / 5; s.tube([(R * .74 * math.cos(a), y0 + .6 + R * .74 * math.sin(a), 0), (2.0 * math.cos(a), y0 + .6 + 2.0 * math.sin(a), 0)], .28, 'copper', n=5)
    s.rings([[(r * math.cos(math.pi * k / 10), y0 + .6 + r * math.sin(math.pi * k / 10), z) for k in range(11)] for r, z in ((.01, -.7), (2.1, -.7), (2.1, .7), (.01, .7))], 'brass', closed=False, cap0=False, cap1=False, crease=25)
    for k in range(n):
        x, y = arc_(R + .55, k + .5); [s.gem((x, y, e * .52), .26, .5, 'neon' if k % 2 else 'glow', n=6, rot=(90, 0, 0)) for e in (-1, 1)]
    s.box((0, 7.4, 0), (9.0, 1.9, .34), 'paint'); [s.box((0, 7.4, e * .20), (8.3, 1.3, .06), 'ink') for e in (-1, 1)]; [s.box((-3.2 + 1.6 * k, 7.4 + .12 * (k % 2), e * .26), (1.0, .72 - .2 * (k % 2), .06), 'neon') for k in range(5) for e in (-1, 1)]; [s.tube([(q * 3.9, 8.3, 0), (q * 3.9, 8.6, 0)], .06, 'iron', n=4) for q in (-1, 1)]


@prop(F, 128)
def UnionStack(s):
    """The Union Smokestack: 44 m of soot brick with a furnace mouth on each of three sides, the valves that feed them round its foot, a catwalk, and near the top a fist the size of a house with a spanner in it, so that the Company can see it from its office. Glow (the fires), Paint, Neon."""
    _gob(s, C(1, .62, .26)); s.step = 1.9
    s.rings([[(r * math.sin(TAU * k / 12), y, r * math.cos(TAU * k / 12)) for k in range(12)] for r, y in ((5.6, -.6), (5.4, 1.0), (5.0, 1.2), (4.8, 7.4), (5.1, 7.6), (5.1, 8.4), (3.9, 8.8), (3.1, 24), (2.7, 36), (3.3, 36.6), (3.4, 38.6), (2.9, 39.0), (2.8, 40.4), (3.2, 40.6), (3.2, 41.4), (2.3, 41.4), (2.2, 38.0))], 'brick', cap0=False, cap1=False, crease=20)
    s.rings([[(r * math.sin(TAU * k / 12), y, r * math.cos(TAU * k / 12)) for k in range(12)] for r, y in ((2.25, 40.2), (.02, 40.6))], 'glow', cap0=False, cap1=False)
    for y, r in ((12, 3.72), (17, 3.48), (22, 3.22), (27, 3.02), (32, 2.86)):
        s.belt((0, y, 0), r, r, .5, .12, 'iron', n=12)
    for k in range(3):                                      # the furnace mouths
        with s.at((0, 0, 0), (0, 120 * k, 0)):
            s.rings([[(1.9 * m * math.cos(a), 2.6 + 2.1 * m * math.sin(a) * (1 if math.sin(a) > 0 else .9), z) for a in np.linspace(0, TAU, 14, endpoint=False)] for m, z in ((1.25, 4.6), (1.25, 5.7), (1.0, 5.9), (.94, 5.0))], 'iron', cap0=False, cap1=False, crease=25); s.rings([[(1.9 * m * math.cos(a), 2.6 + 2.1 * m * math.sin(a) * (1 if math.sin(a) > 0 else .9), z) for a in np.linspace(0, TAU, 14, endpoint=False)] for m, z in ((.96, 5.2), (.02, 5.0))], 'glow', cap0=False, cap1=False); [s.box((x, 2.4, 5.5), (.16, 3.4, .16), 'iron') for x in (-1.1, -.4, .4, 1.1)]; s.box((0, .45, 6.4), (4.4, .5, 1.6), 'tin')
            s.tube([(3.3, .2, 5.9), (3.3, 4.4, 5.6), (2.7, 7.6, 4.9), (2.2, 10.2, 3.6)], .34, 'copper', n=7); s.belt((3.3, 2.4, 5.76), .34, .34, .4, .12, 'brass', n=7)
    s.rings([[(r * math.sin(TAU * k / 16), y, r * math.cos(TAU * k / 16)) for k in range(16)] for r, y in ((3.4, 14.2), (5.4, 14.2), (5.4, 14.5), (3.4, 14.5))], 'tin', cap0=False, cap1=False, crease=20)          # the catwalk
    for k in range(16):
        a = TAU * k / 16; b = TAU * (k + 1) / 16; s.tube([(5.25 * math.sin(a), 14.5, 5.25 * math.cos(a)), (5.25 * math.sin(a), 15.7, 5.25 * math.cos(a))], .05, 'iron', n=3); [s.tube([(5.25 * math.sin(a), y, 5.25 * math.cos(a)), (5.25 * math.sin(b), y, 5.25 * math.cos(b))], .04, 'iron', n=3) for y in (15.1, 15.65)]; k % 4 == 0 and s.tube([(3.5 * math.sin(a), 11.8, 3.5 * math.cos(a)), (5.0 * math.sin(a), 14.2, 5.0 * math.cos(a))], .12, 'iron', n=4)
        k % 4 == 2 and s.gem((5.25 * math.sin(a), 16.1, 5.25 * math.cos(a)), .24, .6, 'glow', n=6, low=.4)
    with s.at((0, 29.0, 3.3)):                              # the fist
        s.box((0, 0, .6), (7.4, 8.6, .8), 'paint', bevel=.3); s.box((0, 0, 1.02), (6.5, 7.7, .12), 'ink'); _cog(s, (0, 0, 1.14), 2.9, 12, .22, 'brass', hole_=.80)
        s.box((0, -1.9, 1.7), (1.9, 2.4, 1.2), 'copper', bevel=.25); s.box((0, .1, 1.8), (3.0, 2.3, 1.6), 'copper', bevel=.35); [s.box((-1.05 + .70 * k, .55, 2.65), (.62, 1.5, .7), 'copper', bevel=.2) for k in range(4)]; s.box((1.2, -.45, 2.75), (1.7, .66, .62), 'copper', rot=(0, 0, 18), bevel=.2)
        s.tube([(-3.4, 2.5, 2.05), (3.3, -.7, 2.05)], .30, 'tin', n=6); s.slab([(-.9, .5), (-.3, 1.1), (.3, 1.1), (.24, .45), (-.24, .45), (.0, .1)], .4, 'tin', c=(-3.9, 2.8, 2.05), rot=(0, 0, 64)) if False else [s.box((-3.9 + .1 * e, 2.75 + .62 * e, 2.05), (1.35, .40, .5), 'tin', rot=(0, 0, -26)) for e in (-1, 1)]
        for q in (-1, 1):
            [s.tube([(q * 3.45, y0_, 1.05), (q * 3.45, y0_ + 1.5, 1.05)], .10, 'neon', n=4) for y0_ in (-3.4, -1.2, 1.0)]
    for z in (-3.0,):                                       # a ladder all the way up its back
        [s.tube([(q * .36, .4, -5.5), (q * .36, 8.6, -5.4), (q * .36, 9.4, -4.2), (q * .36, 36.4, -2.9)], .05, 'iron', n=3) for q in (-1, 1)]; [s.tube([(-.36, y, -np.interp(y, [9.4, 36.4], [4.2, 2.9])), (.36, y, -np.interp(y, [9.4, 36.4], [4.2, 2.9]))], .035, 'iron', n=3) for y in np.arange(10, 36, 1.1)]


@prop(F, 128)
def SlagLadle(s):
    """A gantry with a ladle under it big enough to boil a tram in, tipped, and what's in it on its way down. 15 m wide, 17 high, its legs either side of a channel that runs along z; the spill comes down at (0, 0, 2.6). Glow, Paint."""
    _gob(s, C(1, .58, .20)); s.paint('hot', 'glow', C(1, .84, .44)); s.step = 1.7
    for q in (-1, 1):
        for z in (-2.6, 2.6):
            s.tube([(q * 7.0, -.4, z * 1.25), (q * 6.2, 13.2, z)], [.46, .36], 'iron', n=6); s.box((q * 7.0, .2, z * 1.25), (1.6, 1.0, 1.6), 'brick', taper=(.86, .86))
        [s.tube([(q * (7.0 - .8 * y0 / 13.2), y0, -2.6 * a), (q * (7.0 - .8 * y1 / 13.2), y1, 2.6 * a)], .14, 'tin', n=4) for y0, y1 in ((.8, 5.2), (5.2, 9.4), (9.4, 12.8)) for a in (-1.08, 1.08)]; s.box((q * 6.2, 13.5, 0), (.9, .8, 7.0), 'iron')
    for z in (-2.2, 2.2):
        s.box((0, 14.3, z), (15.4, .9, .5), 'paint'); [s.box((-6.6 + 1.2 * k, 14.3, z * 1.13), (.5, .92, .05), 'hazard' if k % 2 else 'ink', rot=(0, 0, 24)) for k in range(12)]
    s.box((0, 15.3, 0), (3.6, 1.1, 5.2), 'tin', bevel=.1); s.box((0, 16.3, -.6), (2.0, 1.4, 2.2), 'paint', bevel=.1); s.box((0, 16.4, .55), (1.4, .7, .06), 'glow'); [s.tube([(q * 1.3, 14.8, z), (q * 1.3, 15.2, z)], .5, 'iron', n=8) for q in (-1, 1) for z in (-2.2, 2.2)]
    for q in (-1, 1):
        s.tube([(q * 2.7, 14.6, 0), (q * 2.7, 9.6, 0)], .12, 'iron', n=5); s.ringtube((q * 2.7, 9.2, 0), .42, .13, 'iron', n=8, k=4, rot=(0, 90, 0))
    with s.at((0, 8.9, 0), (38, 0, 0)):                     # the ladle, on its trunnions
        s.lathe([(1.5, -3.0), (2.0, -2.8), (2.35, -.2), (2.6, 1.6), (2.85, 1.7), (2.85, 2.1), (2.3, 2.1), (2.2, 1.3)], 'iron', n=12, cap1=False); s.rings([[(r * math.sin(TAU * k / 12), y, r * math.cos(TAU * k / 12)) for k in range(12)] for r, y in ((2.24, 1.6), (.02, 1.7))], 'hot', cap0=False, cap1=False); [s.belt((0, y, 0), r, r, .4, .14, 'tin', n=12) for y, r in ((-1.8, 2.12), (.2, 2.40))]; s.box((0, 1.9, 2.75), (1.5, .5, 1.1), 'iron', taper=(.8, 1))
        [s.tube([(q * 2.3, .3, 0), (q * 3.0, .3, 0)], .36, 'brass', n=8) for q in (-1, 1)]
    P = [(0, 8.6, 3.9), (0, 7.4, 4.35), (0, 5.0, 4.3), (0, 2.2, 3.6), (0, .1, 3.0)]; s.tube(P, [.50, .40, .36, .42, .62], 'glow', n=7); s.tube([(p[0], p[1], p[2] + .16) for p in P], [.26, .20, .18, .22, .34], 'hot', n=6)
    for k in range(6):
        a = TAU * k / 6; s.blob((1.1 * math.sin(a), .10, 2.9 + 1.0 * math.cos(a)), (.5, .16, .5), 'hot' if k % 2 else 'glow', n=6, k=3)


@prop(F, 128)
def SorrelBarge(s):
    """The Threadfleet's barge, stuck in the locks: 27 m of black iron plate, a wheelhouse, a gun under canvas, what it's smuggling stacked on deck. Its keel 1.4 m under y 0 (where the water is), its bow along +z, its deck at 1.5. Paint, Glow, Cloth."""
    _gob(s); s.paint('cloth', 'cloth', C(.95, .95, .95), folds=3, slot='Cloth'); s.step = 1.8; H = [(-13.0, 2.6), (-12.4, 3.7), (-6, 4.1), (3, 4.1), (8.5, 3.5), (11.8, 1.9), (13.6, .15)]
    hull = lambda y, k: [(x * k, y, z + (0 if z < 9 else .25 * (y + 1.4) * (z - 8.5) / 5)) for z, x in H] + [(-x * k, y, z + (0 if z < 9 else .25 * (y + 1.4) * (z - 8.5) / 5)) for z, x in H[::-1]]
    s.rings([hull(-1.4, .72), hull(-.6, .94), hull(.7, 1.0), hull(1.5, 1.03)], 'iron', cap1=False, crease=25); s.rings([hull(.62, 1.02), hull(1.02, 1.04)], 'paint', cap0=False, cap1=False, crease=25); top = hull(1.5, 1.03); s.mesh(np.array(top), [tuple(range(len(top)))], 'tin', orient=False); s.mesh(np.array(top) - [0, .02, 0], [tuple(range(len(top)))[::-1]], 'tin', orient=False)
    s.tube([(x, 1.95, z) for x, y, z in top[: len(H)]], .07, 'iron', n=4); s.tube([(x, 1.95, z) for x, y, z in top[len(H):]], .07, 'iron', n=4); [s.tube([(x, 1.5, z), (x, 1.98, z)], .05, 'iron', n=3) for x, y, z in top[1:-1]]
    s.box((0, 3.2, -8.6), (5.0, 3.4, 5.2), 'paint', bevel=.08); s.box((0, 5.05, -8.6), (5.7, .28, 6.0), 'iron'); s.box((0, 6.0, -9.2), (3.4, 1.7, 3.2), 'iron', bevel=.08); s.box((0, 6.98, -9.2), (4.0, .22, 3.9), 'tin')
    for q in (-1, 1):
        [s.tube([(q * 2.44, 3.4, z), (q * 2.60, 3.4, z)], .46, 'brass', n=9) for z in (-10.0, -8.6, -7.2)]; [s.tube([(q * 2.56, 3.4, z), (q * 2.63, 3.4, z)], .34, 'glow', n=9) for z in (-10.0, -8.6, -7.2)]; s.box((q * 1.74, 6.15, -9.2), (.06, .9, 2.4), 'glow')
    s.box((0, 6.15, -7.57), (2.6, .9, .06), 'glow'); s.box((0, 2.9, -5.96), (1.2, 2.6, .08), 'ink'); s.tube([(-1.5, 5.1, -10.6), (-1.5, 9.4, -10.8)], .52, 'red', n=9); s.belt((-1.5, 8.7, -10.77), .52, .52, .5, .08, 'iron', n=9); s.tube([(1.3, 6.9, -10.2), (1.3, 11.6, -10.2)], .08, 'iron', n=4); s.slab([(0, 0), (2.4, .1), (1.9, -.5), (2.4, -1.1), (0, -1.2)], .05, 'cloth', c=(1.3, 11.4, -10.2), rot=(0, 90, 0)); s.gem((1.3, 11.8, -10.2), .16, .4, 'glow', n=5)
    with s.at((0, 1.5, 7.0)):                               # the gun, half under its canvas
        s.lathe([(1.7, 0), (1.6, .5), (1.2, .7), (1.1, 1.2)], 'iron', n=10); s.tube([(0, 1.5, -.6), (0, 2.1, 3.6)], [.44, .30], 'tin', n=8); s.belt((0, 1.98, 2.9), .33, .33, .4, .10, 'brass', n=8, tilt=(82, 0, 0)); s.rings([[(1.5 * w * math.sin(a), y, -.6 + 1.7 * w * math.cos(a)) for a in np.linspace(0, TAU, 10, endpoint=False)] for w, y in ((1.05, .9), (.96, 1.8), (.55, 2.4), (.05, 2.5))], 'cloth', cap0=False, cap1=False, crease=40)
    g = np.random.default_rng(3)
    for k, (x, y, z) in enumerate(((-2.2, 0, -2.6), (-.7, 0, -2.9), (.9, 0, -2.5), (2.4, 0, -2.8), (-1.6, 1.3, -2.7), (.1, 1.3, -2.6), (-2.3, 0, -.6), (2.2, 0, -.4), (1.0, 0, .9), (-1.0, 0, 2.6))):
        s.box((x, 2.14 + y, z), (1.35, 1.25, 1.35), 'wood', rot=(0, g.uniform(-12, 12), 0), bevel=.03); s.box((x, 2.14 + y, z), (1.42, .18, 1.42), 'iron', rot=(0, g.uniform(-3, 3), 0)) if k % 2 == 0 else None
    for k in range(9):
        s.tube([(1.0 + g.uniform(-.8, .8), 2.80 + .04 * k, .9 + g.uniform(-.6, .6)), (1.0 + g.uniform(-.8, .8), 2.92 + .04 * k, .9 + g.uniform(-.6, .6))], .20, 'coin', n=6)
    s.tube([(0, 1.5, 11.6), (0, 2.8, 11.8)], .12, 'iron', n=5); s.gem((0, 3.3, 11.8), .42, .9, 'glow', n=7, low=.5)


@prop(F, 128)
def LockHead(s):
    """One of Fusewick's lock gates: two leaves of plank and iron meeting in the middle, a walk over the top with a winding wheel on it, water coming through every crack. 17 m from wall to wall, standing across a canal that runs along z; the high side is at -z. Its foot 5 m under y 0, its walk at 1.2. Glow, Paint."""
    _gob(s); s.paint('ooze', 'glow', C(.56, .96, .40), slot='Ooze', cool=C(.22, .48, .22)); s.step = 1.7
    for q in (-1, 1):
        a = q * 14; c = (q * 4.1, -2.1, -.95)
        with s.at(c, (0, a, 0)):
            s.box((0, 0, 0), (8.6, 6.0, .55), 'wood'); [s.box((0, y, .34), (8.8, .42, .22), 'iron') for y in (-2.5, -1.0, .6, 2.3)]; [s.box((x, 0, .36), (.34, 6.1, .24), 'iron') for x in (-4.1, -1.4, 1.4, 4.1)]; s.box((0, 0, .42), (8.4, .30, .10), 'paint', rot=(0, 0, 33 * q)); s.box((0, 3.18, 0), (8.8, .3, 1.7), 'tin')
            [s.box((x, -1.9 + .7 * (k % 2), .36), (.10, 1.8, .30), 'ooze') for k, x in enumerate((-2.9, -.5, 2.2))]
        s.box((q * 9.0, -1.6, 0), (1.6, 7.4, 3.2), 'brick'); s.box((q * 9.0, 2.3, 0), (2.0, .5, 3.6), 'iron'); s.gem((q * 9.0, 3.3, 0), .36, 1.0, 'glow', n=6, low=.4); s.tube([(q * 9.0, 2.5, 0), (q * 9.0, 3.0, 0)], .12, 'iron', n=5)
        s.box((q * 6.6, 1.72, -1.6), (7.0, .42, .42), 'wood', rot=(0, q * -14 + (0 if q > 0 else 0), 0)) if False else None
        with s.at((q * 5.6, 1.1, -.2)):                     # the wheel that winds its paddles
            s.box((0, .55, 0), (.5, 1.1, .5), 'iron'); s.ringtube((0, 1.5, 0), .82, .09, 'red', n=12, k=4); [s.tube([(0, 1.5, 0), (.82 * math.sin(k * TAU / 6), 1.5 + .82 * math.cos(k * TAU / 6), 0)], .05, 'red', n=4) for k in range(6)]; s.tube([(0, 1.5, -.2), (0, 1.5, .24)], .16, 'brass', n=6)
        [s.tube([(q * (.5 + 1.9 * k), 1.2, -.72 + .24 * k), (q * (.5 + 1.9 * k), 2.3, -.72 + .24 * k)], .05, 'iron', n=3) for k in range(5)]; s.tube([(q * .5, 2.28, -.72), (q * 8.1, 2.28, .24)], .05, 'iron', n=3)
    s.box((0, -.4, .05), (.6, 9.4, .5), 'iron') if False else s.box((0, -2.1, -.02), (.56, 6.2, .5), 'iron')


@prop(F, 128)
def PumpWheel(s):
    """The canal's pumping wheel, 17 m across: buckets all round it, a shed at its hub with the engine in it, running whether anybody wants it to or not. The wheel stands in the plane x = 0 (it turns along z), its lowest bucket 2 m under y 0. Paint, Glow, Ooze."""
    _gob(s); s.paint('ooze', 'glow', C(.56, .96, .40), slot='Ooze', cool=C(.22, .48, .22)); s.step = 1.7; c, R = 6.6, 8.4
    for x in (-1.1, 1.1):
        s.ringtube((x, c, 0), R, .30, 'iron', n=26, k=4, rot=(0, 90, 0)); s.ringtube((x, c, 0), R * .62, .20, 'iron', n=20, k=4, rot=(0, 90, 0))
        for k in range(12):
            a = TAU * k / 12; s.tube([(x, c + .8 * math.cos(a), .8 * math.sin(a)), (x, c + R * math.cos(a), R * math.sin(a))], .15, 'tin' if k % 2 else 'copper', n=4)
    for k in range(18):
        a = TAU * k / 18; y, z = c + (R + .1) * math.cos(a), (R + .1) * math.sin(a); s.rings([[(e * 1.35 * w, y + f * .62 * w + dy, z + d) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for w, d, dy in ((1.0, -.6, 0), (.92, .5, 0), (.80, .5, 0), (.80, -.3, 0))], 'copper', cap0=True, cap1=True, crease=20); math.sin(a) > -.15 and s.box((0, y + .1, z + .30), (2.0, .7, .3), 'ooze')
    s.tube([(-3.4, c, 0), (3.4, c, 0)], .62, 'brass', n=10); s.tube([(-1.7, c, 0), (1.7, c, 0)], 1.25, 'iron', n=12)
    for q in (-1, 1):
        for z in (-3.4, 3.4):
            s.tube([(q * 2.9, -1.4, z), (q * 2.7, c, z * .10)], [.46, .36], 'iron', n=6); s.box((q * 2.9, -.3, z), (1.6, 1.6, 1.6), 'brick')
        s.tube([(q * 2.85, 1.6, -2.7), (q * 2.85, 1.6, 2.7)], .16, 'tin', n=4)
    with s.at((5.4, 0, 0)):                                 # the engine's shed
        s.box((0, 3.0, 0), (3.6, 7.2, 5.4), 'paint', bevel=.06); s.rings([[(e * 2.2, y, f * w) for e, f in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w in ((6.6, 3.1), (8.0, .25))], 'tin', crease=20); s.box((1.82, 2.2, 0), (.08, 3.0, 1.6), 'ink'); [s.box((1.84, 4.9, z), (.06, 1.2, 1.0), 'glow') for z in (-1.7, 1.7)]; s.tube([(-.8, 7.0, -1.4), (-.8, 11.2, -1.4)], .40, 'copper', n=7); s.belt((-.8, 11.0, -1.4), .40, .40, .4, .16, 'copper', n=7); _cog(s, (-2.1, c, 0), 1.7, 12, .5, 'brass', rot=(0, 90, 0))


@prop(F, 128)
def ClawKing(s):
    """The arcade's own landmark on the Glimmer Mile: a claw machine four floors high. In the glass, prizes as big as people; over them the claw, which has not caught anything since it was built. 12 m square, 24 high, its slot along +z. Paint, Glow, Neon, Glass."""
    _gob(s, C(1, .86, .56)); s.paint('glass', 'glow', C(.55, .80, 1), slot='Glass', cool=C(.30, .40, .70)); s.paint('pink', 'plain', C(1, .56, .76), brush=.4); s.paint('blue', 'plain', C(.44, .66, 1), brush=.4); s.paint('green', 'plain', C(.56, .90, .52), brush=.4); s.paint('gold', 'plain', C(1, .84, .42), brush=.4); s.step = 1.9; w = 5.6; g = np.random.default_rng(17)
    s.box((0, 2.6, 0), (2 * w + .5, 5.6, 2 * w + .5), 'paint', bevel=.15); s.box((0, 5.5, 0), (2 * w + .9, .4, 2 * w + .9), 'brass')
    s.box((0, 2.0, w + .30), (4.6, 2.8, .2), 'ink'); s.box((0, 3.6, w + .55), (5.4, .4, .7), 'brass'); s.box((3.9, 4.3, w + .9), (2.6, .3, 1.5), 'tin', rot=(14, 0, 0)); s.tube([(3.5, 4.4, w + .9), (3.4, 5.5, w + 1.0)], .12, 'iron', n=5); s.blob((3.4, 5.7, w + 1.0), .34, 'red', n=8, k=5); s.tube([(4.5, 4.45, w + .95), (4.5, 4.62, w + .98)], .30, 'neon', n=8)
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        s.box((a * w, 11.4, b * w), (.55, 11.6, .55), 'brass'); s.tube([(a * (w + .34), 5.8, b * (w + .34)), (a * (w + .34), 17.0, b * (w + .34))], .10, 'neon', n=4)
    for k in range(4):                                      # the glass: only its edges and a shine, so that you see in
        with s.at((0, 0, 0), (0, 90 * k, 0)):
            [s.box((x, 11.4, w), (.10, 11.4, .08), 'glass') for x in (-w + .4, w - .4)]; s.box((0, 16.9, w), (2 * w, .16, .08), 'glass'); s.box((-2.2, 12.6, w + .02), (.5, 7.0, .03), 'glass', rot=(0, 0, -24)); s.box((-1.1, 12.4, w + .02), (.18, 6.4, .03), 'glass', rot=(0, 0, -24))
    s.box((0, 5.74, 0), (2 * w, .1, 2 * w), 'gold')
    for k in range(26):                                     # the prizes
        r = g.uniform(0, 4.3); a = g.uniform(0, TAU); x, z = r * math.sin(a), r * math.cos(a); y = 5.8 + (0 if r > 2.8 else 1.3 if r > 1.4 else 2.3) + g.uniform(0, .3); m = ('pink', 'blue', 'green', 'gold', 'red', 'cream')[k % 6]; q = g.uniform(.75, 1.15)
        s.blob((x, y + .9 * q, z), (.85 * q, .95 * q, .8 * q), m, n=8, k=5); t = g.uniform(0, 360)
        with s.at((x, y + 2.1 * q, z), (g.uniform(-14, 14), t, g.uniform(-14, 14)), q):
            s.blob((0, 0, 0), (.72, .64, .66), m, n=8, k=5); [s.blob((e * .30, .12, .60), (.13, .17, .08), 'ink', n=5, k=3) for e in (-1, 1)]; [s.spike((e * .45, .42, 0), (e * .72, 1.15, 0), .26, m, n=5) for e in (-1, 1)] if k % 3 else s.blob((0, .62, 0), (.26, .34, .26), 'cream', n=6, k=3); s.blob((0, -.14, .62), (.24, .16, .16), 'cream', n=6, k=3)
    s.box((0, 17.0, 0), (.5, .4, 2 * w), 'iron'); s.box((.6, 17.0, .8), (1.7, .7, 1.3), 'tin', bevel=.08); s.tube([(.6, 16.8, .8), (.6, 13.4, .8)], .11, 'iron', n=5); s.blob((.6, 13.2, .8), (.7, .5, .7), 'brass', n=9, k=5)
    for k in range(3):
        a = TAU * k / 3 + .5; d = np.array([math.sin(a), 0, math.cos(a)]); p = np.array([.6, 13.0, .8]); s.tube([tuple(p + d * .4), tuple(p + d * 1.7 + [0, -.7, 0]), tuple(p + d * 1.6 + [0, -2.1, 0]), tuple(p + d * .8 + [0, -2.8, 0])], [.20, .18, .15, .05], 'tin', n=5)
    s.box((0, 18.0, 0), (2 * w + .9, 1.6, 2 * w + .9), 'paint', bevel=.12); s.box((0, 20.4, w - .4), (10.4, 3.6, .7), 'paint', bevel=.2); s.box((0, 20.4, w - .02), (9.6, 2.9, .1), 'ink')          # its name in lights
    for k in range(6):
        x = -3.9 + 1.56 * k; [s.box((x + a, 20.4 + b, w + .08), z_, 'neon') for a, b, z_ in ((((-.42, 0, (.16, 1.7, .10)), (.42, 0, (.16, 1.7, .10)), (0, .78, (.9, .16, .10))) if k % 3 == 0 else ((-.42, 0, (.16, 1.7, .10)), (0, -.78, (.9, .16, .10)), (0, 0, (.7, .16, .10))) if k % 3 == 1 else ((0, 0, (.16, 1.7, .10)), (0, .78, (.9, .16, .10)), (0, -.78, (.9, .16, .10)))))]
    for k in range(13):
        x = -5.0 + 10 * k / 12; [s.gem((x, y, w + .06), .16, .3, 'glow', n=5, rot=(90, 0, 0)) for y in (18.75, 22.05)]
    for k in range(5):                                      # a crown
        x = -4 + 2 * k; s.spike((x, 22.2, w - .4), (x, 24.4 if k % 2 == 0 else 23.4, w - .4), .8, 'gold', n=4); s.gem((x, 24.7 if k % 2 == 0 else 23.7, w - .4), .28, .6, 'neon', n=6)


@prop(F, 128)
def NeonArch(s):
    """The way onto the Glimmer Mile: two towers of tubes and bulbs, a marquee between them and a star over it that somebody keeps fixing. 25 m across, 20 high, clear 8 m over the road. Looks along z. Paint, Glow, Neon, Neon2."""
    _gob(s, C(1, .86, .56)); s.paint('neon2', 'glow', C(1, 1, 1), slot='Neon2'); s.step = 1.7
    for q in (-1, 1):
        s.box((q * 11.0, .5, 0), (3.0, 1.4, 3.0), 'iron', taper=(.9, .9)); s.box((q * 11.0, 6.4, 0), (2.0, 11.0, 2.0), 'paint', bevel=.12); s.box((q * 11.0, 12.2, 0), (2.6, .6, 2.6), 'brass')
        for k in range(7):
            y = 1.8 + 1.45 * k; s.ringtube((q * 11.0, y, 0), 1.52, .10, 'neon' if k % 2 else 'neon2', n=8, k=4, rot=(90, 0, 0))
        for k, (h, r) in enumerate(((15.6, .22), (17.2, .26), (15.6, .22))):
            s.tube([(q * 11.0 + (k - 1) * .75, 12.4, 0), (q * 11.0 + (k - 1) * .75, h, 0)], r, 'neon' if k == 1 else 'neon2', n=6); s.gem((q * 11.0 + (k - 1) * .75, h + .3, 0), .28, .7, 'glow', n=6)
    s.box((0, 10.2, 0), (20.4, 3.6, 1.5), 'paint', bevel=.15); s.box((0, 8.3, 0), (20.4, .3, 2.0), 'brass'); s.box((0, 12.1, 0), (20.4, .3, 2.0), 'brass')
    for e in (-1, 1):
        s.box((0, 10.2, e * .78), (18.6, 2.7, .08), 'ink')
        for k in range(9):                                  # letters nobody can read but everybody knows
            x = e * (-8 + 2 * k); m = 'neon' if k % 2 else 'neon2'; j = (k * 5) % 4; [s.box((x + a * e, 10.2 + b, e * .88), z_, m) for a, b, z_ in ((((-.5, 0, (.18, 1.8, .10)), (.5, 0, (.18, 1.8, .10)), (0, 0, (.9, .18, .10))), ((-.5, 0, (.18, 1.8, .10)), (0, .82, (1.0, .18, .10)), (0, -.82, (1.0, .18, .10))), ((0, 0, (.18, 1.8, .10)), (0, .82, (1.1, .18, .10))), ((-.5, 0, (.18, 1.8, .10)), (.1, .82, (.9, .18, .10)), (.1, 0, (.8, .18, .10)), (.5, .4, (.18, .8, .10))))[j])]
        for k in range(21):
            [s.gem((-9.6 + .96 * k, y, e * .84), .13, .26, 'glow', n=5, rot=(90, 0, 0)) for y in (8.75, 11.65)]
    with s.at((0, 15.6, 0)):                                # the star
        P = [(( 3.4 if k % 2 == 0 else 1.5) * math.sin(math.pi * k / 5), (3.4 if k % 2 == 0 else 1.5) * math.cos(math.pi * k / 5)) for k in range(10)]; s.slab(P, .7, 'paint'); s.slab([(x * .66, y * .66) for x, y in P], .84, 'glow')
        for (x0, y0), (x1, y1) in zip(P, P[1:] + P[:1]):
            [s.tube([(x0 * .95, y0 * .95, e * .42), (x1 * .95, y1 * .95, e * .42)], .10, 'neon', n=4) for e in (-1, 1)]
    [s.tube([(q * 1.3, 12.2, 0), (q * 1.3, 13.8, 0)], .14, 'iron', n=5) for q in (-1, 1)]; [s.tube([(q * 10.0, 12.4, 0), (q * 2.6, 16.0, 0)], .06, 'iron', n=3) for q in (-1, 1)]


@prop(F, 128)
def SeamMouth(s):
    """The way down into the Deep Seams: the cutting head of the machine that dug them, parked in the hole it made with its middle taken out to walk through. 26 m across, the hole 14 wide and 11 high, its face along +z; its skirt goes 7 m back into the rock. Paint, Glow, Neon."""
    _gob(s, C(1, .80, .42)); s.step = 1.8; c, R0, R1 = 4.4, 7.0, 12.0; g = np.random.default_rng(5); N = 22
    ring = lambda r, z, y=c: [(r * math.sin(TAU * k / N), y + r * math.cos(TAU * k / N), z) for k in range(N)]
    s.rings([ring(R0, -7.0), ring(R0, 2.0), ring(R0 + .5, 2.5), ring(R1 - .7, 2.1), ring(R1, 1.4), ring(R1, -.8), ring(R1 - 1.4, -7.0)][::-1], 'iron', cap0=False, cap1=False, crease=25)
    s.rings([ring(R0 - .02, 1.9), ring(R0 - .28, 2.95), ring(R0 + .55, 3.05), ring(R0 + .95, 2.4)][::-1], 'brass', cap0=False, cap1=False, crease=30)
    for k in range(9):                                      # arms, each with its row of cutters
        a = TAU * (k + .5) / 9
        with s.at((0, c, 0), (0, 0, -math.degrees(a))):
            s.box((0, (R0 + R1) / 2 + .2, 2.7), (1.5, R1 - R0 - .4, 1.2), 'paint', bevel=.12); [s.box((0, R0 + .9 + 1.15 * j, 3.33), (1.52, .42, .05), 'hazard' if j % 2 else 'ink') for j in range(4)]
            for j, r in enumerate((R0 + .8, R0 + 2.2, R0 + 3.7)):
                x = 1.25 if (j + k) % 2 else -1.25; s.tube([(x - .30, r, 3.2), (x + .30, r, 3.2)], .82, 'tin', n=10); s.tube([(x - .38, r, 3.2), (x + .38, r, 3.2)], .30, 'copper', n=7); s.box((x, r, 2.6), (.9, .7, .9), 'iron')
    for k in range(26):                                     # teeth round the rim
        a = TAU * k / 26; u = np.array([math.sin(a), math.cos(a), 0]); p = np.array([0, c, 0]) + u * (R1 - .3) + [0, 0, 1.3]; g.random() < .10 or s.spike(tuple(p), tuple(p + u * 1.7 + [0, 0, 1.3]), .62, 'tin' if k % 3 else 'copper', n=4)
    for q in (-1, 1):                                       # what holds it: brick shoulders, props, pipes that still run
        s.box((q * (R0 + 2.7), .7, .6), (6.0, 2.8, 6.2), 'brick', taper=(.92, .92)); s.box((q * (R0 + 2.7), 2.25, .6), (6.2, .35, 6.4), 'tin'); s.tube([(q * 12.9, -.2, 4.6), (q * 11.0, 6.4, 3.0), (q * 8.8, 12.2, 2.6)], [.42, .30, .30], 'iron', n=6); s.box((q * 12.9, .3, 4.6), (1.6, 1.0, 1.6), 'brick')
        s.tube([(q * 9.4, 2.4, 3.6), (q * 9.4, 4.0, 3.9), (q * 11.6, 6.0, 3.4), (q * 12.6, 9.0, 1.4), (q * 11.8, 12.6, -1.0)], .34, 'copper', n=7); s.belt((q * 9.4, 3.2, 3.75), .34, .34, .4, .14, 'brass', n=7); s.ringtube((q * 9.4, 3.9, 4.55), .62, .09, 'red', n=10, k=4); s.gem((q * 7.4, 6.2, 3.7), .34, .9, 'glow', n=6, low=.5); s.box((q * 7.4, 6.9, 3.5), (.7, .2, .7), 'iron')
    for x in (-3.6, -1.2, 1.2, 3.6):
        y = c + math.sqrt(R0 * R0 - x * x) - .15; s.tube([(x, y + .3, 2.4), (x, y - .5, 2.8)], .06, 'iron', n=4); s.gem((x, y - .85, 2.8), .26, .7, 'glow', n=6, low=.45)
    s.box((0, c + R1 + 1.0, 2.0), (10.4, 2.9, .6), 'paint', bevel=.12); s.box((0, c + R1 + 1.0, 2.33), (9.6, 2.2, .08), 'ink'); [s.tube([(q * 4.0, c + R1 - .8, 1.6), (q * 4.0, c + R1 + 1.0, 1.8)], .2, 'iron', n=5) for q in (-1, 1)]          # which way is down
    for k in range(5):
        x = -3.4 + 1.7 * k; s.tube([(x - .55, c + R1 + 1.6, 2.44), (x, c + R1 + .55, 2.44), (x + .55, c + R1 + 1.6, 2.44)], .10, 'neon', n=4)


@prop(F, 128)
def ChipGate(s):
    """The way up to Highroller Heights: two stacks of chips as high as houses, a die the size of a cottage on each, and a hand of cards fanned over the road between them. 30 m across, the way through 16 wide and 9 high. Looks along +z. Paint, Glow, Neon."""
    _gob(s, C(1, .86, .56)); s.paint('gold', 'plain', C(1, .82, .36), brush=.4); s.paint('blue', 'plain', C(.24, .30, .62), brush=.4); s.paint('green', 'plain', C(.26, .56, .40), brush=.4); s.step = 1.8; g = np.random.default_rng(23); M = 16
    ring = lambda x, z, r, y, t: [(x + r * math.sin(TAU * k / M + t), y, z + r * math.cos(TAU * k / M + t)) for k in range(M)]
    for q in (-1, 1):
        s.rings([ring(q * 11.4, 0, r, y, 0) for r, y in ((3.9, -.4), (3.9, .7), (3.5, 1.0))], 'iron', cap0=False)
        for k in range(10):
            y = 1.0 + 1.02 * k; x, z = q * 11.4 + g.uniform(-.28, .28), g.uniform(-.28, .28); t = g.uniform(0, TAU); m = ('paint', 'cream', 'blue', 'green', 'gold')[(k + (q > 0) * 2) % 5]; s.rings([ring(x, z, r, y + h, t) for r, h in ((3.0, 0), (3.2, .10), (3.2, .88), (3.0, .98))], m, crease=30)
            for j in range(6):
                a = t + TAU * (j + .5) / 6; s.box((x + 3.19 * math.sin(a), y + .49, z + 3.19 * math.cos(a)), (1.0, .62, .10), 'cream' if m != 'cream' else 'red', rot=(0, math.degrees(a), 0))
        s.rings([ring(q * 11.4, 0, r, y, 0) for r, y in ((3.3, 11.1), (3.6, 11.3), (3.6, 11.6), (2.9, 11.8))], 'brass', cap0=False)
        with s.at((q * 11.4, 14.4, 0), (10 * q, 24 * q, 40)):  # the die, stood on its corner as if it had just landed
            s.box((0, 0, 0), (3.9, 3.9, 3.9), 'cream', bevel=.42); P = {1: ((0, 0),), 2: ((-1, -1), (1, 1)), 3: ((-1, -1), (0, 0), (1, 1)), 4: ((-1, -1), (1, -1), (-1, 1), (1, 1)), 5: ((-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)), 6: ((-1, -1), (-1, 0), (-1, 1), (1, -1), (1, 0), (1, 1))}
            for n, ax, e in ((1, 1, 1), (6, 1, -1), (2, 0, 1), (5, 0, -1), (3, 2, 1), (4, 2, -1)):
                for u, v in P[n]:
                    c = [0, 0, 0]; c[ax] = 1.95 * e; c[(ax + 1) % 3] = 1.02 * u; c[(ax + 2) % 3] = 1.02 * v; r = [.36, .36, .36]; r[ax] = .10; s.blob(tuple(c), tuple(r), 'red' if n == 1 else 'ink', n=8, k=4)
        s.tube([(q * 8.0, .2, 3.4), (q * 8.0, 4.2, 3.4)], .14, 'brass', n=6); s.gem((q * 8.0, 4.8, 3.4), .42, 1.1, 'glow', n=7, low=.45)
        [s.ringtube((q * 11.4, y, 0), 3.52, .10, 'neon', n=16, k=4, rot=(90, 0, 0)) for y in (1.25, 11.0)]
    arc = [(11.4 * math.sin(a), 9.8 + 5.6 * math.cos(a), 0) for a in np.linspace(-1.45, 1.45, 15)]
    for z in (-.55, .55):
        s.tube([(x, y, z) for x, y, _ in arc], .20, 'brass', n=5); [s.gem((x, y + .34, z), .17, .34, 'glow', n=5) for x, y, _ in arc[1:-1]]
    pips = dict(cog=None, gem=[(0, .62), (.42, 0), (0, -.62), (-.42, 0)], coin=[(.5 * math.sin(TAU * k / 10), .5 * math.cos(TAU * k / 10)) for k in range(10)], flame=[(0, .68), (.24, .20), (.42, -.18), (.22, -.55), (-.22, -.55), (-.42, -.18), (-.20, .10)], star=[((.60 if k % 2 == 0 else .26) * math.sin(math.pi * k / 5), (.60 if k % 2 == 0 else .26) * math.cos(math.pi * k / 5)) for k in range(10)])
    for k, name in enumerate(('gem', 'flame', 'cog', 'star', 'coin')):          # the hand
        with s.at((0, 8.4, 0), (0, 0, 44 - 22 * k)):
            z = -.44 + .22 * k; card = [(-1.75, -2.5), (1.75, -2.5), (1.95, -2.3), (1.95, 2.3), (1.75, 2.5), (-1.75, 2.5), (-1.95, 2.3), (-1.95, -2.3)]; s.slab(card, .12, 'cream', c=(0, 5.0, z)); m = 'red' if k % 2 == 0 else 'blue'
            for e in (-1, 1):
                s.slab([(x * .90, y * .92) for x, y in card], .03, 'paint' if e < 0 else 'cream', c=(0, 5.0, z + e * .075))
                [s.box((x, 5.0 + y, z + e * .095), b, m) for x, y, b in ((-1.6, 0, (.07, 4.3, .02)), (1.6, 0, (.07, 4.3, .02)), (0, 2.12, (3.2, .07, .02)), (0, -2.12, (3.2, .07, .02)))]
                for x, y, w in ((0, 0, 1.7), (-1.2, 1.65, .52), (1.2, -1.65, .52)):
                    _cog(s, (x, 5.0 + y, z + e * .10), .56 * w, 9, .05, m, hole_=.35) if name == 'cog' else s.slab([(a * w, b * w) for a, b in pips[name]], .05, m, c=(x, 5.0 + y, z + e * .10))
