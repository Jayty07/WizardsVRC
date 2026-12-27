"""The castle's own workshop: upholstery, turned and carved wood, pots, candles, faces and paws, for props that are seen from close to, and the
rigs and effects that go with them. Everything faces +z and stands on y 0. Used by hall_*.py (family Hall); built rounder and painted finer
than the rest (build.py: FINE).

A Wear is what one room's things are made of: its woods, cloths, metal, and what's woven into them."""
import contextlib
import math

import numpy as np

from psxkit.paint import C
from psxkit.sculpt import bend, curve, euler, lerp, vec

TAU = math.tau


def dk(c, k=.7):
    return C(c) * k


def lt(c, k=.35):
    c = C(c); return c + (1 - c) * k


def mixc(a, b, k=.5):
    return C(a) * (1 - k) + C(b) * k


class Wear:
    def __init__(self, wood='#8a5230', dark='#4a2a1c', cloth='#b8405a', cloth2='#e8b04a', trim='#f0c860', metal='#ffc850', motif=None, stone='#c8bcc8', glow='#ffcf70', leaf='#5fae48', accent='#5a6ad0', paint='#e8e0d0', **motifs):
        self.__dict__.update(wood=wood, dark=dark, cloth=cloth, cloth2=cloth2, trim=trim, metal=metal, motif=motif, stone=stone, glow=glow, leaf=leaf, accent=accent, paint=paint, motifs=motifs)

    def on(self, s):
        """Lays these paints out on a sculpt."""
        w, d, g = C(self.wood), C(self.dark), dict(motif=self.motif, **self.motifs) if self.motif else {}
        for n, c in (('wood', w), ('dark', d), ('pale', lt(w, .35))):
            for a in 'xyzt':
                s.paint(n + a, 'oak', c, grain=a)
        s.paint('plank', 'oak', w, grain='x', planks=6); s.paint('plankz', 'oak', w, grain='z', planks=6); s.paint('planky', 'oak', w, grain='y', planks=6); s.paint('dplank', 'oak', d, grain='x', planks=6); s.paint('dplanky', 'oak', d, grain='y', planks=6)
        s.paint('cloth', 'velvet', C(self.cloth), **g); s.paint('plush', 'velvet', C(self.cloth)); s.paint('cloth2', 'velvet', C(self.cloth2)); s.paint('trim', 'velvet', C(self.trim)); s.paint('pipe', 'rope', C(self.trim), turns=30); s.paint('accent', 'velvet', C(self.accent)); s.paint('lining', 'velvet', dk(self.cloth, .55))
        s.paint('gold', 'gilt', C(self.metal)); s.paint('brass', 'gilt', C(.86, .62, .28), deep=(.45, .24, .10)); s.paint('iron', 'metal', C(.27, .26, .33)); s.paint('steel', 'metal', C(.68, .70, .78)); s.paint('copper', 'gilt', C(.90, .50, .30), deep=(.42, .16, .14)); s.paint('silver', 'gilt', C(.82, .85, .95), deep=(.38, .36, .56))
        s.paint('stone', 'marble', C(self.stone)); s.paint('rock', 'stone', dk(self.stone, .82), crack=5.); s.paint('pot', 'glaze', C(self.accent)); s.paint('china', 'glaze', C(.96, .94, .92), motif=None); s.paint('paint', 'glaze', C(self.paint)); s.paint('clay', 'plain', C(.80, .45, .30)); s.paint('soil', 'stone', C(.24, .15, .12), crack=9)
        s.paint('leaf', 'leaf', C(self.leaf), color2=lt(self.leaf, .4)); s.paint('leafy', 'foliage', C(self.leaf), color2=lt(self.leaf, .35)); s.paint('stem', 'plain', dk(self.leaf, .75)); s.paint('petal', 'leaf', C(self.cloth2), color2=lt(self.cloth2, .5), veins=False)
        s.paint('wax', 'plain', C(.97, .93, .82), brush=.12); s.paint('page', 'paper', C(.97, .92, .80), lines=9); s.paint('blank', 'paper', C(.97, .92, .80)); s.paint('ink', 'plain', C(.09, .07, .11)); s.paint('white', 'plain', C(.97, .96, .98), brush=.1); s.paint('red', 'plain', C(.82, .16, .18)); s.paint('rope', 'rope', C(.80, .64, .42)); s.paint('leather', 'leather', C(.50, .24, .15)); s.paint('straw', 'straw', C(.88, .72, .38)); s.paint('wicker', 'wicker', C(.78, .54, .30))
        s.paint('glow', 'glow', C(self.glow), hot=lt(self.glow, .7)); s.paint('pane', 'glass', C(self.glow), glow=.75); s.paint('glass', 'glass', C(.72, .88, .96)); s.paint('gem', 'gem', C(self.accent), glow=.55); s.paint('night', 'plain', C(.10, .08, .18)); s.paint('eyew', 'plain', C(.98, .97, .94), brush=.05); s.paint('nose', 'glaze', C(.16, .10, .14))
        for i, c in enumerate(BOOKS):
            s.paint('b%d' % i, 'velvet', C(c), trims=((.10, .16, C(.95, .78, .36)), (.82, .88, C(.95, .78, .36))))
        s.crease = 50; s._crease = 48.0
        return s


BOOKS = ('#a83248', '#2f5a9a', '#2f7a5a', '#c88a2a', '#6a3a8a', '#d86a4a', '#3a8a92', '#5a3a2a')


# ------------------------------------------------------------------ outlines
def loop(pts, k=3):
    """A smooth closed outline through a few points, k steps from each to the next."""
    P = np.array(pts, float); n = len(P); out = []
    for i in range(n):
        a, b, c, d = P[i - 1], P[i], P[(i + 1) % n], P[(i + 2) % n]
        for j in range(k):
            u = j / k; out.append(.5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return out


def mirror(half):
    """An outline from its right half (bottom middle up to top middle, x not under 0)."""
    h = [tuple(p) for p in half]; return h + [(-x, y) for x, y in h[::-1] if x > 1e-6]


def oval(rx, ry, n=16, c=(0, 0), power=2.0):
    out = []
    for k in range(n):
        a = TAU * k / n; x, y = math.cos(a), math.sin(a); q = (abs(x) ** power + abs(y) ** power) ** (-1 / power) if power != 2 else 1; out.append((c[0] + x * q * rx, c[1] + y * q * ry))
    return out


def star(r0, r1, n=5, a0=90):
    return [((r0 if k % 2 == 0 else r1) * math.cos(math.radians(a0 + 180 * k / n)), (r0 if k % 2 == 0 else r1) * math.sin(math.radians(a0 + 180 * k / n))) for k in range(2 * n)]


HEART = loop([(0, -.95), (.62, -.34), (.98, .28), (.62, .80), (.18, .66), (0, .36), (-.18, .66), (-.62, .80), (-.98, .28), (-.62, -.34)], 2)
MOON = [(math.cos(a), math.sin(a)) for a in np.linspace(math.radians(52), math.radians(308), 14)] + [(.42 + .74 * math.cos(a), .74 * math.sin(a)) for a in np.linspace(math.radians(282), math.radians(78), 11)]
SHELL = mirror([(0, -.9), (.30, -.86), (.34, -.62), (.80, -.10), (.98, .30), (.84, .52), (.72, .44), (.62, .78), (.44, .72), (.30, .96), (.14, .86), (0, 1.0)])
CROWN = [(-.8, -.6), (.8, -.6), (1.0, .45), (.48, .02), (0, .85), (-.48, .02), (-1.0, .45)]
FLAMES = mirror([(0, -.9), (.46, -.74), (.72, -.28), (.66, .14), (.88, .52), (.44, .30), (.34, .62), (.12, .42), (0, 1.05)])
LEAFO = mirror([(0, -1), (.34, -.62), (.56, -.10), (.40, .45), (0, 1)])
SPADE = mirror([(0, -.86), (.30, -.86), (.12, -.44), (.50, -.52), (.84, -.22), (.72, .22), (0, .98)])
CLUB = loop([(0, .95), (.40, .70), (.34, .24), (.76, .28), (.92, -.12), (.66, -.46), (.22, -.34), (.10, -.42), (.26, -.90), (-.26, -.90), (-.10, -.42), (-.22, -.34), (-.66, -.46), (-.92, -.12), (-.76, .28), (-.34, .24), (-.40, .70)], 1)
DIAMOND = [(0, -1), (.70, 0), (0, 1), (-.70, 0)]


def sized(o, sx, sy=None, c=(0, 0)):
    sy = sx if sy is None else sy; return [(x * sx + c[0], y * sy + c[1]) for x, y in o]


def inset(O, d):
    """An outline drawn in by d all round (its corners kept from crossing)."""
    O = np.array(O, float); n = len(O); area = sum(O[i - 1][0] * O[i][1] - O[i][0] * O[i - 1][1] for i in range(n)); w = 1 if area > 0 else -1; out = []
    for i in range(n):
        a, b = O[i] - O[i - 1], O[(i + 1) % n] - O[i]; a, b = a / (np.linalg.norm(a) + 1e-12), b / (np.linalg.norm(b) + 1e-12); na, nb = np.array([-a[1], a[0]]) * w, np.array([-b[1], b[0]]) * w; m = na + nb; l = m @ m; out.append(O[i] + (m * 2 / l * d * (1 if l > 1.2 else l / 1.2) if l > .05 else na * d))
    return np.array(out)


def spare(O, tol):
    """An outline without the points that hardly bend it."""
    O = np.array(O, float); n = len(O)
    if n < 6:
        return O
    a = int(np.linalg.norm(O - O.mean(0), axis=1).argmax()); b = int(np.linalg.norm(O - O[a], axis=1).argmax()); a, b = sorted((a, b)); keep = {a, b}; todo = [(a, b), (b, a + n)]
    while todo:
        i, j = todo.pop()
        if j - i < 2:
            continue
        P = O[[k % n for k in range(i, j + 1)]]; d = P[-1] - P[0]; l = d @ d; u = np.clip((P[1:-1] - P[0]) @ d / l, 0, 1) if l > 1e-12 else np.zeros(j - i - 1); e = np.linalg.norm(P[1:-1] - P[0] - u[:, None] * d, axis=1); k = int(e.argmax())
        if e[k] > tol:
            keep.add((i + 1 + k) % n); todo += [(i, i + 1 + k), (i + 1 + k, j)]
    return O[sorted(keep)] if len(keep) > 2 else O


def lean(s):
    """Whether it's one of the hundreds that have to go easy on their triangles."""
    return s.sparing


@contextlib.contextmanager
def fully(s):
    """For the while, no sparing of sides: something that has to be round."""
    was = s.sparing, s.thrift; s.sparing, s.thrift = False, min(s.thrift, .30)
    try:
        yield
    finally:
        s.sparing, s.thrift = was


# ------------------------------------------------------------------ solids
def layers(s, O, levels, mat, c=(0, 0, 0), rot=(0, 0, 0), front=None, back=None, crown=0.0, sink=0.0, **kw):
    """An outline (x, y) carried through depth: levels [(drawn in by, z), ...] from back to front. crown: how far the middle of the front swells out; sink: of the back."""
    if lean(s):
        z = float(np.ptp(np.array(O, float), axis=0).max()) * s._big(1) * s.thrift; O = spare(O, min(.020, .004 + .012 * z) / max(1e-6, s._big(1) * s.thrift))
        if z < .34 and len(levels) > 2 and not crown:            # (nobody'll miss a rubbed edge on something that small)
            i = min(range(len(levels)), key=lambda k: levels[k][0]); levels = [(levels[i][0], levels[0][1]), (levels[i][0], levels[-1][1])]
    O = np.array(O, float); n = len(O); area = sum(O[i - 1][0] * O[i][1] - O[i][0] * O[i - 1][1] for i in range(n)); O = O if area > 0 else O[::-1]; lo, sp = O.min(0), np.maximum(np.ptp(O, axis=0), 1e-6); V, F, S, Mt = [], [], [], []
    st = lambda p: tuple((np.array(p[:2]) - lo) / sp)
    for d, z in levels:
        V += [(x, y, z) for x, y in (inset(O, d) if d else O)]
    for k in range(len(levels) - 1):
        for i in range(n):
            j = (i + 1) % n; F.append((k * n + i, k * n + j, (k + 1) * n + j, (k + 1) * n + i)); Mt.append(mat)
    for end, swell, m in ((len(levels) - 1, crown, front or mat), (0, -sink, back or mat)):
        z = levels[end][1]; I = np.array(V[end * n:(end + 1) * n]); mid = I[:, :2].mean(0)
        if swell:
            b = len(V); q = mid + (I[:, :2] - mid) * .55; V += [(x, y, z + swell * .74) for x, y in q]; V.append((mid[0], mid[1], z + swell))
            for i in range(n):
                j = (i + 1) % n; a = [(end * n + i, end * n + j, b + j, b + i), (b + i, b + j, b + n)]; F += a if end else [t[::-1] for t in a]; Mt += [m, m]
        else:
            f = tuple(end * n + i for i in range(n)); F.append(f if end else f[::-1]); Mt.append(m)
    start = len(s.f); kw.setdefault('orient', True)
    with s.at(c, rot):
        s.mesh(np.array(V), F, mat, st=[[st(V[i]) for i in f] for f in F], **kw)
    for a, m in enumerate(Mt):
        s.fmat[start + a] = m


def board(s, O, thick, mat, c=(0, 0, 0), rot=(0, 0, 0), bevel=.010, **kw):
    """A board cut to an outline, its edges taken off."""
    t, b = thick / 2, min(bevel, thick * .45); layers(s, O, [(b, -t), (0, -t + b), (0, t - b), (b, t)], mat, c, rot, **{**dict(crease=40), **kw})


def pad(s, O, depth, mat, c=(0, 0, 0), rot=(0, 0, 0), plump=.05, back=None, r=None, rim=None, **kw):
    """Upholstery on an outline: a rolled edge, a full middle, a flat back. depth: how thick at the rim."""
    r = min(depth * .9, .09) if r is None else r; q = [(r * (1 - math.cos(a)), r * math.sin(a)) for a in (.5, 1.05, math.pi / 2)]; layers(s, O, [(.006, -depth / 2), (0, -depth / 2 + .01), (0, depth / 2 - r)] + [(d, depth / 2 - r + z) for d, z in q], mat, c, rot, crown=plump, back=back, **{**dict(crease=70), **kw})


def pillow(s, c, size, mat, rot=(0, 0, 0), n=20, power=3.4, pipe=None, button=None, back=None, soft=1.0, puff=1.0):
    """A cushion lying flat: (wide, thick, deep), pulled out thin at its corners. power 2: a round one."""
    w, h, d = size; prof = [(1.0, 0.0), (.965, .30), (.86, .60), (.64, .86), (.34, .98), (0, 1.0)]; low = prof[1:]
    if lean(s):
        z = max(w, d) * s._big(1) * s.thrift; n = min(n, 8 if z < .26 else 12 if z < .8 else 14); prof = [(1.0, 0.0), (.90, .54), (.56, .90), (0, 1.0)] if z >= .26 else [(1.0, 0.0), (.80, .70), (0, 1.0)]; low = [(.84, .62), (0, 1.0)]

    def ring(r, y):
        out = []
        for j in range(n):
            a = TAU * j / n; x, z = math.sin(a), -math.cos(a); k = (abs(x) ** power + abs(z) ** power) ** (-1 / power); x, z = x * k, z * k; q = min(abs(x), abs(z)) if power > 2.5 else 0; o = 1 + .05 * q ** 3 * soft; dip = 1 - .07 * soft * (1 - q) * (math.cos(4 * a) < .2) if power > 2.5 else 1; out.append((x * w / 2 * r * (o if r > .8 else 1) * dip, y * (1 - .42 * q ** 3 * r * soft), z * d / 2 * r * (o if r > .8 else 1) * dip))
        return out
    top = [ring(r, t * h / 2 * puff - (.10 * h * (r < .2) if button else 0)) for r, t in prof]; bot = [ring(r, -t * h / 2) for r, t in low][::-1]; R = bot + top; k = len(bot)
    with s.at(c, rot):
        s.rings(R, [back or mat] * k + [mat] * (len(R) - 1 - k), cap0=False, cap1=False, crease=80)
        if pipe:
            e = ring(1.0, 0); s.tube(e + e[:2], .011 + .012 * min(w, d) * .5, pipe, n=3 if lean(s) else 4, cap0=False, cap1=False, crease=80)
        if button:
            s.blob((0, h / 2 * puff - .105 * h, 0), (.020, .008, .020), mat if button == 'gold' else button, n=8, k=3)           # (cloth, down in its dimple: never a stud)


def block(s, c, size, mat, r=.012, rot=(0, 0, 0), **kw):
    s.box(c, size, mat, rot=rot, bevel=r, **{**dict(crease=48), **kw})


def spine(s, c, size, mat, rot=(0, 0, 0), **kw):
    """A book in a row, its spine to +z: nobody'll see its underside, nor its fore edge against the back of the case."""
    if not lean(s):
        return block(s, c, size, mat, 0, rot, **kw)
    x, y, z = np.array(size, float) / 2; V = [(-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z), (-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z)]
    with s.at(c, rot):
        s.mesh(V, [(0, 1, 2, 3), (3, 2, 6, 7), (1, 5, 6, 2), (4, 0, 3, 7)], mat, orient=False, **{**dict(crease=48), **kw})


def turned(s, prof, mat, at=(0, 0, 0), rot=(0, 0, 0), n=12, **kw):
    if lean(s) and len(prof) > 3:
        z = s._big(1) * s.thrift; R = max(r for r, _ in prof); P = np.array(prof, float); keep = {0, len(P) - 1}; todo = [(0, len(P) - 1)]; tol = .0025 / max(z, 1e-6) + .035 * R
        while todo:
            i, j = todo.pop()
            if j - i < 2:
                continue
            d = P[j] - P[i]; l = d @ d; u = np.clip((P[i + 1:j] - P[i]) @ d / l, 0, 1) if l > 1e-12 else np.zeros(j - i - 1); e = np.linalg.norm(P[i + 1:j] - P[i] - u[:, None] * d, axis=1); k = int(e.argmax())
            if e[k] > tol:
                keep.add(i + 1 + k); todo += [(i, i + 1 + k), (i + 1 + k, j)]
        prof = [prof[k] for k in sorted(keep)]
    with s.at(at, rot):
        s.lathe(prof, mat, n=n, **{**dict(crease=42), **kw})


def ball(s, c, r, mat, n=12, k=7, **kw):
    s.blob(c, r, mat, n=n, k=k, **{**dict(crease=80), **kw})


def cane(s, pts, r, mat, steps=10, n=8, **kw):
    """A bent stick: a smooth path through a few points; r a number or (t, r) keys."""
    s.tube(bend([np.array(p, float) for p in pts], steps), r, mat, n=n, **{**dict(crease=70), **kw})


def curl(s, c, r, w, mat, turns=1.35, rot=(0, 0, 0), thin=.45, way=1, steps=16):
    """A scroll, standing in the xy plane, its tail coming in from below."""
    P = []
    for k in range(steps + 1):
        t = k / steps; a = -math.pi / 2 + way * TAU * turns * t; q = r * (1 - .80 * t); P.append((math.cos(a) * q, math.sin(a) * q, 0))
    with s.at(c, rot):
        s.tube(P, [(0, w), (.6, w * .8), (1, w * thin)], mat, n=6, crease=70); s.blob(P[-1], w * 1.25, mat, n=8, k=4)


# ------------------------------------------------------------------ furniture's parts
def leg(s, top, foot, r=.034, mat='darkt', foot_mat='brass', style='claw'):
    """A leg from under a seat to the floor. style: claw, hoof, ball, scroll (all bowed), turned, taper, peg, twist, root."""
    a, b = np.array(top, float), np.array(foot, float); o = b - a; o[1] = 0; L = np.linalg.norm(o); d = o / L if L > 1e-6 else np.array([0, 0, 1.]); h = a[1] - b[1]
    if style in ('claw', 'hoof', 'ball', 'scroll', 'root'):
        k = .30 * h * (.7 if style == 'root' else .55); path = bend([a, a + d * k * .85 + [0, -h * .20, 0], a + o * .55 + d * k * .20 + [0, -h * .58, 0], b - d * r * .3 + [0, h * .10, 0], b + d * r * .4 + [0, r * .5, 0]], 9); s.tube(path, [(0, r * 1.5), (.18, r * 1.65), (.5, r * 1.0), (.82, r * .72), (1, r * .9)], mat, n=8, crease=70); yaw = math.degrees(math.atan2(d[0], d[2]))
        with s.at(b, (0, yaw, 0)):
            if style == 'claw':
                ball(s, (0, r * .75, r * .5), r * .95, foot_mat, n=8, k=5)
                for q in (-1, 0, 1):
                    s.tube([(q * r * .8, r * 1.9, r * .0), (q * r * 1.15, r * 1.6, r * 1.15), (q * r * .85, r * .35, r * 1.75)], [r * .5, r * .42, r * .16], mat, n=5, crease=70)
            elif style == 'hoof':
                turned(s, [(r * 1.5, 0), (r * 1.35, r * 1.1), (r * .85, r * 1.9)], foot_mat, (0, 0, r * .4), n=9)
            elif style == 'ball':
                ball(s, (0, r * 1.0, r * .5), r * 1.25, foot_mat, n=9, k=6)
            elif style == 'scroll':
                with s.at((0, r * 1.5, r * .7), (0, 90, 0)):
                    curl(s, (0, 0, 0), r * 1.5, r * .62, mat, 1.1, steps=10)
            else:
                for q in (-34, 22):
                    s.tube([(0, r * 1.0, 0), (math.sin(math.radians(q)) * r * 2.4, r * .5, math.cos(math.radians(q)) * r * 2.4), (math.sin(math.radians(q)) * r * 4, .002, math.cos(math.radians(q)) * r * 4)], [r * .8, r * .55, r * .12], mat, n=5, crease=70)
        return
    x = np.cross([0, 1, 0], d); lean = math.degrees(math.atan2(L, h)); yaw = math.degrees(math.atan2(d[0], d[2]))
    with s.at(b, (0, yaw, 0)), s.at((0, 0, 0), (-lean, 0, 0)):
        H = h / math.cos(math.radians(lean)); P = dict(turned=[(.7, 0), (1.1, .03), (1.2, .08), (.62, .14), (.8, .20), (1.25, .42), (.95, .60), (.60, .66), (1.05, .70), (1.05, .74), (.70, .78), (1.2, .86), (1.2, 1)], taper=[(.62, 0), (.72, .05), (1.0, .5), (1.35, 1)], peg=[(.95, 0), (1.05, .04), (1.05, 1)], twist=[(.9, 0), (1.15, .05), (.8, .12), (1.0, .2), (1.0, .8), (.8, .88), (1.2, 1)])[style]
        s.lathe([(r * q, H * t) for q, t in P], mat, n=8 if style != 'taper' else 6, crease=42)
        if style in ('turned', 'taper') and foot_mat:
            ball(s, (0, r * .5, 0), (r * 1.0, r * .62, r * 1.0), foot_mat, n=8, k=4)


def legs(s, w, d, h, r=.034, out=.03, **kw):
    """Four of them, under a seat w x d."""
    for x in (-1, 1):
        for z in (-1, 1):
            leg(s, (x * w / 2, h, z * d / 2), (x * (w / 2 + out), 0, z * (d / 2 + out)), r, **kw)


def eyes(s, at, gap, r, iris='#e8a030', lid='plush', look=None, parent=None, every=4.6, sleepy=0.0, name='Lid', tilt=0):
    """A pair of eyes that blink: at = between them. look: a joint's name to make, that turns them to whoever's near."""
    c = np.array(at, float); s.paint('iris' + iris[1:], 'glaze', C(iris)); names = []
    for k, q in enumerate((-1, 1)):
        p = c + [q * gap / 2, 0, 0]
        with s.at(p, (0, q * tilt, 0)):
            ball(s, (0, 0, 0), r, 'eyew', n=10, k=6); j = None
            if look:
                j = s.joint(look + str(k), (0, 0, 0), parent); s.look(j, 6, 26, 16)
            with s.at((0, 0, 0), bone=j) if j else s.at((0, 0, 0)):
                ball(s, (0, 0, r * .62), (r * .60, r * .64, r * .50), 'iris' + iris[1:], n=9, k=5); ball(s, (0, 0, r * .86), (r * .30, r * .40, r * .30), 'ink', n=8, k=4); ball(s, (r * .20, r * .24, r * 1.06), r * .13, 'white', n=5, k=3)
            l = s.joint(name + str(k), (0, 0, 0), parent); names.append(l); open_ = 62 - 50 * sleepy; s.move(l, every, .34, .1 * k, rx=[0, open_ + 14, 0])
            if sleepy > .2:                             # (wide awake once there's company)
                s.move(l, 3.7, .36, near=3.4, rx=[-46 * sleepy, 60 - 50 * sleepy, -46 * sleepy])
            with s.at((0, 0, 0), bone=l), s.at((0, 0, 0), (-open_, 0, 0)):
                n = 6 if lean(s) else 10; R = [[(math.sin(b) * math.cos(a) * r * g, math.sin(a) * r * g, math.cos(b) * math.cos(a) * r * g) for b in np.linspace(-1.75, 1.75, n)] for a, g in (((0.0, .97), (0.0, 1.16), (.75, 1.16), (1.45, 1.16)) if lean(s) else ((0.0, .97), (0.0, 1.13), (.5, 1.13), (1.0, 1.13), (1.45, 1.13)))]; s.rings(R, lid, cap0=False, cap1=False, closed=False, orient=False, crease=80)
    return names


def snout(s, at, r, mat='pale', nose='nose'):
    ball(s, at, (r, r * .72, r * .80), mat, n=12, k=7); ball(s, np.array(at) + [0, r * .34, r * .66], (r * .34, r * .24, r * .24), nose, n=8, k=5)


def candle(s, p, h=.16, r=.022, dish=None, colour=None, halo=.55, bone=None):
    """A candle, burning (its flame is an effect: it flickers and glows)."""
    p = np.array(p, float)
    if dish:
        turned(s, [(r * 1.2, 0), (r * 2.8, r * .3), (r * 3.2, r * 1.0), (r * 2.9, r * .9), (r * 1.4, r * .6), (r * 1.4, r * 1.7), (r * 1.0, r * 1.7)], dish, p, n=10, bone=bone); p = p + [0, r * 1.0, 0]
    turned(s, [(r * 1.18, 0), (r * 1.0, h * .3), (r * .92, h * .94), (r * .70, h), (r * .4, h * .97)], 'wax', p, n=8, bone=bone); s.tube([p + [r * .95, h * .98, 0], p + [r * 1.22, h * .72, 0], p + [r * 1.15, h * .52, 0]], [r * .22, r * .34, r * .20], 'wax', n=5, crease=80, bone=bone); s.tube([p + [0, h * .96, 0], p + [r * .1, h + r * .7 + .004, 0]], max(r * .12, .0028), 'ink', n=4, bone=bone)
    s.fx('flame', p + [0, h + r * .35, 0], bone=bone, size=r * 5.2, **({} if colour is None else dict(colour=colour))); halo and s.fx('halo', p + [0, h + r * 2.2, 0], bone=bone, size=halo, **({} if colour is None else dict(colour=colour)))


def tome(s, c, size, k, rot=(0, 0, 0), open_=False, bone=None):
    """A book lying flat: (wide, thick, deep), its spine to -x."""
    w, h, d = size; m = 'b%d' % (k % 8)
    with s.at(c, rot, bone=bone):
        t = min(.012, h * .2); block(s, (0, t / 2, 0), (w, t, d), m, .003); block(s, (0, h - t / 2, 0), (w, t, d), m, .003); block(s, (w * .02, h / 2, 0), (w * .90, h - 2 * t, d * .92), 'blank', 0); s.rings([[(-w / 2 + .004 - .018 * math.sin(a), h / 2 - h / 2 * math.cos(a), z) for a in np.linspace(0, math.pi, 5)] for z in (-d / 2, d / 2)], m, closed=False, cap0=False, cap1=False, orient=False, crease=80)


def books(s, c, n, seed=0, w=.20, d=.28, turn=26, bone=None):
    """A pile of books, none square on the one under it; returns how high it got."""
    r = np.random.default_rng(seed); y = 0.0; c = np.array(c, float)
    for k in range(n):
        h = r.uniform(.028, .062); tome(s, c + [r.uniform(-.02, .02), y, r.uniform(-.02, .02)], (w * r.uniform(.85, 1.1), h, d * r.uniform(.85, 1.08)), int(r.integers(8)), (0, r.uniform(-turn, turn), 0), bone=bone); y += h
    return y


def blade(s, base, tip, w, mat='leaf', bow=.25, bone=None, n=4, up=(0, 1, 0), fold=.25):
    """A leaf, seen from both sides: from its stalk to its tip, bowed over, folded a little along its rib."""
    a, b = np.array(base, float), np.array(tip, float); L = np.linalg.norm(b - a); x = np.cross(b - a, up); x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-6 else np.array([1., 0, 0]); u = np.cross(x, (b - a) / L); V, F, S = [], [], []
    if lean(s):
        z = L * s._big(1) * s.thrift; n = min(n, 2 if z < .34 else 3 if z < .9 else 4)
        if z < .15:                      # (a petal, a leaf no longer than a finger: two sides of one bent lozenge)
            m = a + (b - a) * .55 + u * bow * L; q = w * .46; s.mesh(np.array([a, m - x * q, b, m + x * q]), [(0, 1, 2, 3), (3, 2, 1, 0)], mat, st=[[(.5, 0), (0, .55), (.5, 1), (1, .55)], [(1, .55), (.5, 1), (0, .55), (.5, 0)]], bone=bone, orient=False, crease=60); return
    for k in range(n + 1):
        t = k / n; m = a + (b - a) * t + u * (4 * t * (1 - t)) * bow * L; q = w * math.sin(math.pi * min(1, .10 + .90 * t) ** .72) * .5 if 0 < k < n else (w * .10 if k == 0 else 0); V += [m - x * q + u * q * fold, m, m + x * q + u * q * fold]
    for k in range(n):
        i = k * 3
        for j in (0, 1):
            f = (i + j, i + j + 1, i + j + 4, i + j + 3); g = [((j) / 2, k / n), ((j + 1) / 2, k / n), ((j + 1) / 2, (k + 1) / n), (j / 2, (k + 1) / n)]; F += [f, f[::-1]]; S += [g, g[::-1]]
    F, S = zip(*[(tuple(dict.fromkeys(f)), g) for f, g in zip(F, S)]); s.mesh(np.array(V), list(F), mat, st=[g[:len(f)] for f, g in zip(F, S)], bone=bone, orient=False, crease=60)


def tuft(s, at, n, L, w, mat='leaf', spread=.8, bow=.30, seed=0, joint=None, parent=None, every=5.0, by=5):
    """Leaves springing from one place; with a joint's name, each third of them sways with a joint of its own."""
    r = np.random.default_rng(seed); at = np.array(at, float); js = []
    if joint:
        for k in range(3):
            j = s.joint(joint + str(k), at, parent); a = k * TAU / 3; s.move(j, every * (1 + .13 * k), None, k * 1.7, rx=[0, by * math.cos(a), 0, -by * .7], rz=[by * .4, 0, -by * math.sin(a), 0]); js.append(j)
    for k in range(n):
        a = k * 2.39996 + r.uniform(-.2, .2); q = spread * (.45 + .55 * ((k * .618) % 1)); l = L * r.uniform(.8, 1.12); d = np.array([math.sin(a) * math.sin(q), math.cos(q), math.cos(a) * math.sin(q)]); blade(s, at, at + d * l, w * r.uniform(.85, 1.15), mat, bow, js[k % 3] if js else None)


def tassel(s, p, l=.10, mat='trim', joint=None, parent=None):
    p = np.array(p, float)
    if joint:
        s.joint(joint, p, parent); s.move(joint, 2.6, None, rz=[0, 10, 0, -10], rx=[5, 0, -5, 0])
    with s.at(p, bone=joint):
        turned(s, [(.004, -l * .02), (.012, -l * .10), (.017, -l * .22), (.010, -l * .32), (.022, -l * .55), (.027, -l), (.001, -l * .94)][::-1], mat, n=7)


def chain(s, a, b, mat='brass', r=.007, link=.045):
    """A chain between two places (what a hanging thing hangs by)."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(1, int(L / link)); d = (b - a) / L; yaw = math.degrees(math.atan2(d[0], d[2])); pitch = math.degrees(math.acos(max(-1, min(1, d[1]))))
    for k in range(n):
        with s.at(a + (b - a) * (k + .5) / n, (0, yaw, 0)), s.at((0, 0, 0), (pitch, 0, 0)), s.at((0, 0, 0), (0, 90 * (k % 2), 0)):
            s.ringtube((0, 0, 0), link * .42, r, mat, n=6, k=3, sy=1.45, crease=80)


def cord(s, a, b, r=.008, mat='rope'):
    s.tube([a, b], r, mat, n=5)


def fur(s, name, colour, **kw):
    s.paint(name, 'fur', C(colour), **{**dict(freq=26.), **kw}); return name


def breathe(s, j, every=4.2, by=.05, **kw):
    """It breathes."""
    s.move(j, every, None, tall=[1, 1 + by, 1 + by * .7, 1 - by * .25], **kw)


def hop(s, j, every=9.0, high=.05, lean=5):
    """It gathers itself and stretches as if to jump, now and then, and thinks better of it (its feet never leave the floor). high: how far it stretches, of itself."""
    s.move(j, every, 1.3, tall=[1, .88, 1 + high * 1.6, .96, 1 + high * .8, .98, 1], ry=[0, 0, lean, -lean, lean * .6, 0, 0])


def wag(s, j, axis='rz', by=8, every=3.0, bias=0.0):
    s.move(j, every, None, **{axis: [bias, bias + by, bias, bias - by]})


def rattle(s, j, every=5.0, lasts=.9, by=9, high=.012):
    """A lid that chatters on its pot (it's sunk in deeper than it ever lifts)."""
    s.move(j, every, lasts, rz=[0, by, -by * .8, by * .6, -by * .4, 0], rx=[0, -by * .5, by * .6, -by * .3, 0], y=[0, high * .5, 0, high * .4, 0, 0])


def spin(s, j, every=6.0, axis='ry', way=1):
    s.move(j, every, None, **{axis: lambda u: way * 360 * u})
