"""What the streets have of their own (family Ways): the seal let into each one's paving wherever a duel may form, and the great things you steer by, one or two a street (way_*.py puts them where they stand)."""
import math

import numpy as np
from shapely import contains_xy
from shapely.geometry import LineString, Polygon

from props import prop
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
