"""The mountains the streets' tunnels run under (family Crag), and the rock they, the castle's headlands and anything else craggy are carved with.

Each is modelled in its tunnel's own frame: the mouth at the origin, looking out along -z; the tunnel goes 9 m in, 10 m to the right (+x) and on, so nothing here
reaches into x -2.7 to 12.8, z 0 to 15.6 below y 5. Its foot is at y -12 (there the island's own rock takes over). Metres, y up.

Mount0-1 stand over Starfall's streets (grey rock under snow), Butte0-1 over Dustwind's (red rock, sand on its ledges), Iron0-1 over Bigdig's (smaller, bound in iron, on a Root
that the game stretches down to the chasm's floor). Slots: @Rock, @Top (what lies on the ledges), Glow, Charm (what's magic there)."""
import math

import numpy as np

from props import prop
from psxkit.paint import C
from psxkit.sculpt import bend, lerp, vec

F = 'Crag'
TAU = math.tau
FOOT = -12.0


def mats(s, step=14.0):
    s.paint('trock', 'tile', C(1, 1, 1), slot='@Rock'); s.paint('ttop', 'tile', C(1, 1, 1), slot='@Top')
    [s.paint(n, k, C(*c)) for n, k, c in (('wood', 'wood', (.44, .30, .19)), ('plank', 'wood', (.60, .45, .29)), ('dark', 'wood', (.27, .19, .15)), ('iron', 'metal', (.27, .26, .31)), ('steel', 'metal', (.50, .52, .58)), ('brass', 'metal', (.86, .64, .30)),
                                       ('gold', 'metal', (.96, .76, .34)), ('rust', 'metal', (.58, .33, .21)), ('cu', 'metal', (.72, .42, .28)), ('roof', 'wood', (.36, .22, .50)), ('red', 'cloth', (.74, .18, .16)))]
    s.paint('wall', 'stone', C(.72, .66, .70), crack=3); s.paint('clay', 'stone', C(.80, .52, .36), crack=2); s.paint('hide', 'stone', C(.60, .54, .55), crack=4); s.paint('hide2', 'stone', C(.45, .40, .44), crack=3)
    [s.paint(n, 'plain', C(*c), brush=.5) for n, c in (('pine', (.16, .36, .27)), ('pine2', (.24, .48, .33)), ('frost', (.82, .90, .98)), ('cactus', (.30, .52, .30)), ('ink', (.08, .07, .11)), ('ice', (.60, .82, .96)), ('hazard', (.92, .72, .16)))]
    s.paint('glow', 'glow', C(1, 1, 1), slot='Glow', cool=C(.86, .72, .52)); s.paint('charm', 'glow', C(1, 1, 1), slot='Charm', cool=C(.56, .74, .80)); s.step = step


# ------------------------------------------------------------------ rock
def frame(up):
    up = up / np.linalg.norm(up); a = np.cross(up, (0, 0, 1.0)); a = a / np.linalg.norm(a) if np.linalg.norm(a) > 1e-6 else vec(1, 0, 0); return a, np.cross(a, up)


def horn(s, path, R, seed, n=10, led=7, rock='trock', soil=None, cap=None, at=.70, flat=(1.0, 1.0), step=.13, lean=.55, thick=.45, crease=14, drip=.05, jag=.17, cut=None):
    """A crag that stands up and leans: its middle runs along 'path' (bent smooth), as wide as R, (t, metres) keys. It goes up in 'led' beds of rock, each hollowed under its
    brow and set back from the one below. soil: what lies on the ledges. cap: what covers it from 'at' up, thick, with a ragged hem. cut(p): moves a point out of where rock mustn't be."""
    from psxkit.sculpt import curve
    g = np.random.default_rng(seed); ang = (np.arange(n) + g.uniform(-.30, .30, n)) * TAU / n; jit = 1 + g.uniform(-jag, jag, n); M = 60; A = np.array(bend(path, M)); T = np.gradient(A, axis=0)
    def pt(t, k, q, dy=0.0, more=0.0):
        t = min(max(t, 0), 1); u = t * M; i = min(int(u), M - 1); c = lerp(A[i], A[i + 1], u - i); d = lerp(T[i], T[i + 1], u - i); d = d / np.linalg.norm(d); up = lerp(vec(0, 1, 0), d, lean); a, b = frame(up); r = curve(R, t) * jit[k] * q + more
        p = c + (a * math.cos(ang[k]) * flat[0] + b * math.sin(ang[k]) * flat[1]) * r + vec(0, dy, 0); return cut(p) if cut else p
    L = np.linalg.norm(np.diff(A, axis=0), axis=1).sum(); ts = np.linspace(0, 1, led + 1); ts[1:-1] += g.uniform(-.22, .22, led - 1) / led; rows, mats_ = [], []
    for i in range(led):
        t0, t1 = ts[i], ts[i + 1]; w = 1 + g.uniform(-.06, .06, n); w2 = 1 + g.uniform(-.05, .05, n); up = g.uniform(-.16, .16, n) * (t1 - t0) * L * .5; end = i == led - 1
        rows += [[pt(t0, k, (1 - step * .55 if i else 1.06) * w2[k], 0 if i == 0 else rows[-1][k][1] - pt(t0, k, 1)[1] + .10) for k in range(n)], [pt(lerp(t0, t1, .52), k, (1 - step * .30) * w[k]) for k in range(n)], [pt(t1, k, (1 + step * (.70 if not end else 0)) * w[k], up[k] - (.10 if not end else 0)) for k in range(n)]]; mats_ += [rock, rock, soil or rock]
    s.rings(rows, mats_[:-1], cap0=False, cap1=rock, crease=crease)
    if cap:
        w = 1 + g.uniform(-.03, .03, n); hem = [at - drip * (1.0 if k % 2 else .1) - drip * g.uniform(0, .8) for k in range(n)]; q = 1 + step * .75
        s.rings([[pt(hem[k], k, .96, 0) for k in range(n)], [pt(hem[k] + .004, k, q * w[k], 0, thick) for k in range(n)]] + [[pt(max(lerp(at, 1, u), hem[k] + .02), k, lerp(q, 1.05, u) * w[k], 0, thick * lerp(1, .5, u)) for k in range(n)] for u in (.12, .36, .62, .84)] + [[pt(1, k, 1.05, 0, thick * .5) for k in range(n)], [pt(1, k, .35, thick) for k in range(n)]], cap, cap0=False, crease=24)
    return pt


def leaf(s, G, d, m, **kw):
    """A thin sheet, G[row][column] of points, with its back 'd' away and a rim: seen from both sides."""
    G = np.array(G, float); a, b = G.shape[:2]; V = np.concatenate([G.reshape(-1, 3), (G + np.asarray(d, float)).reshape(-1, 3)]); o = a * b; q = lambda i, j: i * b + j; f = []
    for i in range(a - 1):
        for j in range(b - 1): f += [(q(i, j), q(i, j + 1), q(i + 1, j + 1), q(i + 1, j)), (o + q(i + 1, j), o + q(i + 1, j + 1), o + q(i, j + 1), o + q(i, j))]
    edge = [q(0, j) for j in range(b)] + [q(i, b - 1) for i in range(1, a)] + [q(a - 1, j) for j in range(b - 2, -1, -1)] + [q(i, 0) for i in range(a - 2, 0, -1)]
    f += [(edge[(k + 1) % len(edge)], edge[k], o + edge[k], o + edge[(k + 1) % len(edge)]) for k in range(len(edge))]; s.mesh(V, f, m, **kw)


def drift(s, pt, t0, t1, k0, k1, m='ttop', thick=.5, rows=6, ragged=.03):
    """What has settled on the back of a horn() (pt: what it returned), between t0 and t1 along it and the corners k0 to k1 round it: thickest in the middle, ragged at the hem."""
    g = np.random.default_rng(int(t0 * 1000) + k0); K = range(k0, k1 + 1); n = len(K); P = []
    for i in range(rows + 1):
        u = i / rows; row = []
        for a, k in enumerate(K): edge = min(i, rows - i, a, n - 1 - a); row.append(pt(lerp(t0, t1, u) + (g.uniform(-ragged, ragged) if a in (0, n - 1) or i in (0, rows) else 0), k, 1.06 if edge else 1.0, 0, thick if edge else -.05))
        P.append(row)
    P = np.array(P); f, j = [], len(s.f)
    for i in range(rows):
        for a in range(n - 1):
            q = [P[i, a], P[i, a + 1], P[i + 1, a + 1], P[i + 1, a]]; o = sum(q) / 4 - pt(lerp(t0, t1, (i + .5) / rows), K[a], 0); t = (i * n + a, i * n + a + 1, (i + 1) * n + a + 1, (i + 1) * n + a); f.append(t if np.dot(np.cross(q[1] - q[0], q[2] - q[0]) + np.cross(q[2] - q[0], q[3] - q[0]), o) > 0 else t[::-1])
    s.mesh(P.reshape(-1, 3), f, m, orient=False, crease=30); s.floose[j:] = [False] * (len(s.f) - j)


def wing(s, q, shoulder, wrist, ends, seed, bone='hide', web='trock', soil='ttop', r=1.0, sag=1.9):
    """A wing half raised, as rock: the arm goes up from the shoulder to the wrist (a claw on it), long fingers fan from there out to 'ends', web sunk between them and scalloped at its hem. q: which side it's on."""
    g = np.random.default_rng(seed); W = vec(*wrist); S = vec(*shoulder); E = [vec(*e) for e in ends]; nrm = np.cross(E[0] - W, E[-1] - W); nrm /= np.linalg.norm(nrm); nrm = nrm if nrm[2] > 0 else -nrm
    def finger(k, t):
        e = E[k]; up = vec(q * .25, 1, 0); return lerp(W, e, t) + up * (3.6 - 1.0 * k) * math.sin(math.pi * t) * (1 if k < 3 else .3) - nrm * .9 * math.sin(math.pi * t)
    for k, e in enumerate(E):
        s.tube([finger(k, t) for t in np.linspace(0, 1, 8)], [.85 * r, .78 * r, .72 * r, .74 * r, .62 * r, .52 * r, .36 * r, .10], bone, n=5, crease=12)
    s.tube(bend([S, lerp(S, W, .35) + vec(q * 2.4, 0, -1.2), lerp(S, W, .75) + vec(q * 1.0, 0, -.8), W], 7), [1.9 * r, 1.7 * r, 1.4 * r, 1.3 * r, 1.35 * r, 1.2 * r, 1.05 * r, 1.0 * r], bone, n=7, crease=12)
    for k in range(len(E) - 1):
        cut = lambda u: 1 - .22 * math.sin(math.pi * u); G = lambda u, v: lerp(finger(k, v * cut(u)), finger(k + 1, v * cut(u)), u) + nrm * sag * math.sin(math.pi * u) * v ** .7; nu, nv = 4, 6
        leaf(s, [[G(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)], nrm * .35, web, crease=30)
        if k < 2: h = .42 + .1 * g.random(); s.mesh(np.array([G(u, v) - nrm * .25 for u, v in ((.04, .16), (.04, .5), (.04, .82), (.30, .12), (h, .46), (.30, .80))]), [(0, 1, 4, 3), (1, 2, 5, 4)], soil, orient=False, crease=30)          # snow, on the top of the web where it lies flattest
    s.tube(bend([W - vec(0, .8, 0), W + vec(-q * .2, 1.5, -.2), W + vec(-q * 1.4, 3.8, -.9), W + vec(-q * 3.4, 4.8, -2.0)], 6), [1.05 * r, 1.0 * r, .84 * r, .66 * r, .46 * r, .26 * r, .05], bone, n=6, crease=12)


def cake(s, c, R, tiers, seed, n=13, rock='trock', top='ttop', crease=14, lip=.35, hang=.9, jag=.17, cut=None, phase=0.0, bed=2.9, ground=-.6):
    """Rock in ledges, one on another: tiers of (its foot, its brow, how wide, (x, z) how far it has slid). Each is an angular wall in beds about 'bed' deep, every bed hollowed under its own brow, with soil (or snow) on top that hangs over the edge in rags.
    What's under 'ground' is one plain piece."""
    g = np.random.default_rng(seed); ang = phase + (np.arange(n) + g.uniform(-.30, .30, n)) * TAU / n; jit = 1 + g.uniform(-jag, jag, n); R = np.broadcast_to(np.array(R, float), 2)
    for y0, y1, w, (dx, dz) in tiers:
        j = jit * (1 + g.uniform(-.05, .05, n))
        def P(k, q, y, out=0.0, w=w, dx=dx, dz=dz, j=j):
            p = vec(c[0] + dx + (R[0] * w * j[k] * q + out) * math.cos(ang[k]), y, c[1] + dz + (R[1] * w * j[k] * q + out) * math.sin(ang[k])); return cut(p) if cut else p
        lo = max(y0, min(ground, y1 - 1)); m = max(1, round((y1 - lo) / bed)); ys = np.linspace(lo, y1, m + 1); ys[1:-1] += g.uniform(-.2, .2, m - 1) * bed; rows = [[P(k, 1.06, y0) for k in range(n)]] if y0 < lo - .5 else []; v = np.zeros(n); q = 1.02
        for b in range(m):
            h = ys[b + 1] - ys[b]; a = 1 + g.uniform(-.045, .045, n); e = 1 + g.uniform(-.045, .045, n); u = v; v = g.uniform(-.16, .16, n) * h if b < m - 1 else g.uniform(-.06, .06, n) * min(h, 6); q2 = q - (.035 if b < m - 1 else .0)
            rows += [[P(k, q * a[k] - (.05 if b else 0), ys[b] + u[k] + (.05 if b else 0)) for k in range(n)], [P(k, (q - .075) * e[k], ys[b] + .55 * h + v[k] * .5) for k in range(n)], [P(k, (q2 + .035) * a[k], ys[b + 1] - .24 * h + v[k]) for k in range(n)], [P(k, q2 if b == m - 1 else q2 + .02, ys[b + 1] + v[k]) for k in range(n)]]; q = q2
        s.rings(rows, rock, cap0=False, cap1=rock if not top else False, crease=crease)
        if top:
            f = [hang * (1.0 if k % 2 else .25) * g.uniform(.6, 1.1) for k in range(n)]
            s.rings([[P(k, q, y1 + v[k] - f[k], .05) for k in range(n)], [P(k, q, y1 + v[k] - f[k] * .55, lip) for k in range(n)], [P(k, q, y1 + v[k] + lip * .5, lip * .8) for k in range(n)], [P(k, q - .10, y1 + v[k] * .6 + lip * 1.1) for k in range(n)], [P(k, .42, y1 + lip * 1.5) for k in range(n)]], top, cap0=False, cap1=top, crease=30)


def front(z0=1.0, x0=None, x1=None, low=5.2):
    """For cake(cut=): leans the rock against the mountain's front (nothing much past z0), and keeps what's under 'low' to one side of the tunnel."""
    def f(p):
        x, y, z = p; w = z0 + .35 * math.sin(x * 1.1 + y * .8) + .2 * math.sin(x * 2.7 - y * 1.3); z = z if z > w else w - (w - z) * .16
        if y < low: x = min(x, x1) if x1 is not None else x; x = max(x, x0) if x0 is not None else x
        return vec(x, y, max(z, .06 if y > -1 else -2.5))
    return f


def icicles(s, a, b, n, h, seed=0, m='ice'):
    """Icicles along an edge from a to b."""
    g = np.random.default_rng(seed); a, b = vec(*a), vec(*b)
    for i in range(n): p = lerp(a, b, (i + g.uniform(.1, .9)) / n); q = h * g.uniform(.4, 1.1); s.spike(p + (0, .1, 0), p - (0, q, 0), q * .13, m, n=4, steps=1)


def icefall(s, p, w, h, seed=0):
    """Water that stopped on its way down: ribs of ice, fused at the top, their ends let go at different heights."""
    g = np.random.default_rng(seed); k = max(4, round(w / .55))
    for i in range(k):
        x = p[0] + w * ((i + .5) / k - .5); q = h * (1 - .38 * abs((i + .5) / k * 2 - 1) ** 1.5) * g.uniform(.72, 1.0); r = w / k * g.uniform(.62, .85); d = g.uniform(0, .25)
        s.tube([(x, p[1] + .35, p[2] + .9), (x, p[1] + .2, p[2] - d), (x + g.uniform(-.1, .1), p[1] - q * .45, p[2] - d - .12), (x + g.uniform(-.15, .15), p[1] - q, p[2] - d + .1)], [r, r * 1.05, r * .75, .02], ('ice', 'frost')[i % 3 == 1], n=5, cap0=False)


def boulder(s, p, r, seed, m='trock', n=7, sink=.25):
    g = np.random.default_rng(seed); r = np.broadcast_to(np.array(r, float), 3); q = g.uniform(.78, 1.16, (7, 16))
    rows = [[(p[0] + r[0] * w * q[i][k] * math.cos(k * TAU / n + i * .3), p[1] + r[1] * (y - sink), p[2] + r[2] * w * q[i][k] * math.sin(k * TAU / n + i * .3)) for k in range(n)] for i, (y, w) in enumerate(((-.3, .7), (.25, 1.0), (.75, .92), (1.0, .52)))]
    s.rings(rows, m, cap0=False, crease=12)


def pine(s, p, h, seed=0, m='pine', frost=None, tiers=4):
    """A pine that has seen some weather: skirts of ragged boughs, each slid a little off the last."""
    g = np.random.default_rng(seed); w = h * g.uniform(.20, .26); lx, lz = g.uniform(-.05, .05, 2) * h; s.tube([p, p + vec(lx * .3, h * .3, lz * .3)], [h * .035, h * .03], 'dark', n=4, cap0=False)
    for i in range(tiers):
        u = i / tiers; y0 = h * (.16 + .80 * u); y1 = min(h, y0 + h * (.40 - .12 * u)); r = w * (1 - u * .78); n = 7; a0 = g.uniform(0, 6); cx, cz = lx * (.2 + .8 * u), lz * (.2 + .8 * u)
        hem = [(p[0] + cx + r * (1.12 if k % 2 else .74) * math.cos(a0 + k * TAU / (2 * n)), p[1] + y0 - (.10 * h * (1 - u * .5) if k % 2 else 0), p[2] + cz + r * (1.12 if k % 2 else .74) * math.sin(a0 + k * TAU / (2 * n))) for k in range(2 * n)]
        tip = p + vec(lx * (.3 + .8 * u), y1, lz * (.3 + .8 * u)); s.mesh(np.array(hem + [tip, p + vec(cx, y0 + .06 * h, cz)]), [(k, (k + 1) % (2 * n), 2 * n) for k in range(2 * n)] + [((k + 1) % (2 * n), k, 2 * n + 1) for k in range(2 * n)], (frost if frost and i == tiers - 1 else m), crease=40)


def shard(s, p, h, r, m='charm', tilt=(0, 0, 0), n=5):
    with s.at(p, tilt):
        s.rings([s.ring((0, -.3 * h, 0), r * .7, r * .7, n), s.ring((0, h * .62, 0), r, r, n), [(0, h, 0)] * n], m, cap0=False, cap1=False, crease=10)


def hang(a, b, sag, k=8):
    a, b = vec(*a), vec(*b); return [lerp(a, b, t) - vec(0, sag * 4 * t * (1 - t), 0) for t in np.linspace(0, 1, k + 1)]


def bridge(s, a, b, sag=1.6, w=.8, k=12):
    """A rope bridge from one ledge to another."""
    a, b = vec(*a), vec(*b); side = np.cross(b - a, (0, 1, 0)); side /= np.linalg.norm(side); P = hang(a, b, sag, k)
    for i in range(k):
        m = (P[i] + P[i + 1]) / 2; d = P[i + 1] - P[i]; q = d * .40; s.mesh(np.array([m - q - side * w, m + q - side * w, m + q + side * w, m - q + side * w, m - q - side * w - (0, .12, 0), m + q - side * w - (0, .12, 0), m + q + side * w - (0, .12, 0), m - q + side * w - (0, .12, 0)]), [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (2, 6, 7, 3)], 'plank')
    for q in (-1, 1): s.tube([x + side * q * w + (0, 1.3 if 0 < i < k else 1.7, 0) for i, x in enumerate(P)], .07, 'wood', n=4); [s.tube([P[i] + side * q * w, P[i] + side * q * w + (0, 1.3, 0)], .04, 'wood', n=3) for i in range(1, k, 2)]; [s.tube([e + side * q * w - (0, .8, 0), e + side * q * w + (0, 1.9, 0)], .14, 'dark', n=5) for e in (a, b)]


def perch(s, p, yaw, w=3.0, h=3.4, storeys=1, wall='wall', roof='roof', legs=4.0, seed=0):
    """Somebody's house on a ledge: crooked, its roof too tall, props under the side that has nothing under it, lamplight in the windows."""
    g = np.random.default_rng(seed); H = h * storeys; k = g.uniform(-.06, .06)
    with s.at(p, (0, yaw, 0)):
        s.rings([[(x * w / 2 * q + k * y, y, z * w * .42 * q) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, q in ((-.3, 1.0), (H * .55, .96), (H, 1.10))], wall, cap0=False, crease=20); o = w * .5 * 1.10
        s.rings([[(x * o * q + k * y, y, z * o * .95 * q) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, q in ((H - .25, 1.32), (H + .12, 1.28), (H + h * .55, .66), (H + h * 1.25, .06))], roof, crease=20); s.tube([(o * .5, H + h * .2, .2), (o * .55, H + h * .95, .2)], w * .09, 'dark', n=5)
        for j in range(storeys):
            for x in (-.24, .24): s.box((x * w + k * (j + .55) * h, (j + .55) * h, -w * .42 * (.97 if j < storeys - 1 or storeys == 1 else 1.02) - .02), (w * .20, h * .32, .16), 'glow'); s.box((x * w + k * (j + .55) * h, (j + .36) * h, -w * .44 - .05), (w * .28, h * .05, .22), 'wood')
        if legs: [s.tube([(q * w * .42, -.1, -w * .40), (q * w * .36, -legs, w * .15)], .13, 'dark', n=4) for q in (-1, 1)]; s.box((0, -.18, 0), (w * 1.12, .24, w * .96), 'plank')


def apron(s, half, m='ttop', seed=0):
    """The strip of ground between the street's edge and the rock, just under the street's own level: where there's no house to hide it there'd be a ditch."""
    g = np.random.default_rng(seed); X = np.linspace(-half, half, 15); X = X[(X < -3.4) | (X > 3.4)]
    for q in (-1, 1):
        x = [v for v in X if v * q > 0]; x = sorted(x + [q * 3.4]); s.rings([[(v, y + (g.uniform(-.03, .03) if y > -1 and z > 0 else 0), z) for v in x] for z, y in ((-.4, -3.0), (-.4, -.05), (2.2, -.05), (6.0, .06))], m, closed=False, cap0=False, cap1=False, crease=40)


# ------------------------------------------------------------------ Starfall's streets
@prop(F, 128, ground=None, reach=16)
def Mount0(s):
    """Two horns of rock that lean together over the pass, and between them, on chains nobody forged, a star that never came down: it lights the snow. Pines on the ledges, a bridge from ledge to ledge, a watch-house halfway up."""
    mats(s); snow = 'ttop'; apron(s, 37)
    # the front: a broken wall of ledges either side of the mouth, and a shelf over it
    cake(s, (-8.4, 6.0), (5.8, 5.4), [(FOOT, 4.4, 1.0, (0, 0)), (4.0, 8.4, .76, (-.7, 1.2))], 11, 11, cut=front(1.7, x1=-3.05))
    cake(s, (-19.0, 10.4), (7.2, 7.4), [(FOOT, 6.6, 1.0, (0, 0)), (6.2, 11.6, .74, (.8, 1.0))], 12, 12, cut=front(3.4))
    cake(s, (-30.5, 9.4), (8.0, 9.0), [(FOOT, 3.8, 1.0, (0, 0)), (3.4, 7.8, .66, (1.0, 1.0))], 13, 11, cut=front(1.9))
    cake(s, (4.4, 9.6), (10.2, 9.2), [(5.25, 9.2, 1.0, (0, 0)), (8.8, 12.6, .60, (2.4, 2.2))], 14, 14, cut=front(.9), ground=5)
    r = np.random.default_rng(5); X = [(2.95, .9), (4.6, .25), (6.6, .9), (8.4, .3), (10.6, 1.1), (12.9, .5), (13.4, 5.6), (3.05, 6.2)]
    s.rings([[(x + (r.uniform(-.2, .2) if 0 < k < 6 else 0), y, z + o + r.uniform(-.15, .2)) for k, (x, z) in enumerate(X)] for y, o in ((FOOT, 0), (-.6, 0), (1.0, .35), (2.1, -.05), (2.25, .22), (3.7, .45), (4.9, 0), (5.7, .1))], 'trock', cap0=False, crease=14)
    cake(s, (19.6, 7.6), (6.6, 6.8), [(FOOT, 5.6, 1.0, (0, 0)), (5.2, 9.6, .74, (.6, 1.2))], 15, 12, cut=front(1.7, x0=13.0))
    cake(s, (31.2, 11.6), (7.8, 8.0), [(FOOT, 7.6, 1.0, (0, 0)), (7.2, 11.2, .60, (-1.2, 1.0))], 16, 12, cut=front(3.8))
    for (x, z, h, r_, dx), sd in zip(((-13.9, 3.7, 10.4, 1.9, -.9), (-24.6, 4.0, 7.6, 1.8, 1.3), (14.2, 3.2, 8.2, 1.5, .7), (25.0, 4.0, 13.2, 2.2, 1.6), (37.6, 7.0, 8.0, 2.2, -.8)), range(40, 45)):
        horn(s, [(x, FOOT, z + .6), (x, 0, z + .4), (x + dx * .3, h * .55, z + .2), (x + dx * 1.7, h, z - .3)], [(0, r_ * 1.3), (.55, r_ * 1.05), (.80, r_ * .74), (.93, r_ * .40), (1, .12)], sd, 8, 7, soil=snow, cap=snow, at=.90, lean=.45, thick=.12, step=.2, cut=front(1.6))
    # the horns
    horn(s, [(-23, FOOT, 23), (-25.5, 6, 24), (-24, 20, 25), (-17, 33, 25), (-7.5, 41, 23.5)], [(0, 13.5), (.22, 10.8), (.5, 7.8), (.75, 4.6), (.92, 2.0), (1, .5)], 21, 12, 11, soil=snow, cap=snow, at=.74, flat=(1, 1.05), lean=.6, step=.18)
    horn(s, [(25, FOOT, 27), (28, 6, 28), (26.5, 18, 28.5), (20, 29, 28), (11, 35, 26)], [(0, 12.5), (.22, 10.2), (.5, 7.2), (.75, 4.2), (.92, 1.8), (1, .45)], 22, 12, 10, soil=snow, cap=snow, at=.72, flat=(1, 1.05), lean=.6, step=.18)
    horn(s, [(1.5, FOOT, 36), (1.0, 6, 36), (0, 16, 37), (-2, 24, 38)], [(0, 17), (.3, 12.5), (.6, 8.0), (.85, 3.6), (1, .8)], 23, 11, 8, soil=snow, cap=snow, at=.66, lean=.3, step=.18)
    # the star
    c = vec(2.2, 26.5, 23.5)
    for a, b, l, w in ((vec(0, 1, 0), vec(1, 0, 0), 4.3, 1.7), (vec(1, 0, 0), vec(0, 1, 0), 3.2, 1.25), (vec(0, 0, 1), vec(0, 1, 0), 2.6, 1.1)):
        d = np.cross(a, b); s.rings([[c - a * l] * 8, [c + (b * math.cos(k * TAU / 8) + d * math.sin(k * TAU / 8)) * w * (1.0 if k % 2 else .5) for k in range(8)], [c + a * l] * 8], 'charm', cap0=False, cap1=False, crease=8)
    for e, q in (((-9.6, 38.8, 23.6), (-.9, 1.8, 0)), ((12.6, 33.4, 26.0), (.9, 1.6, .3))):
        P = hang(e, c + vec(*q), 1.3, 9); [s.tube([P[i] + (vec(0, .10, 0) if i % 2 else vec(.10, 0, .10)), P[i + 1] - (vec(0, .10, 0) if i % 2 else vec(.10, 0, .10))], .17, 'gold', n=4) for i in range(9)]
    [shard(s, c + vec(3.6 * math.cos(a), -1.6 + 1.9 * math.sin(a * 2.3), 3.0 * math.sin(a)), .9, .22, 'charm', (20 * math.sin(a * 3), a * 50, 25)) for a in np.arange(7) * TAU / 7 + .4]
    # who lives there, and what grows there
    perch(s, (-17.4, 12.1, 7.4), 14, 3.6, 3.2, 2, legs=5.0, seed=2); bridge(s, (-13.2, 12.3, 10.4), (2.8, 13.4, 10.6), 1.8, .8, 14); perch(s, (21.6, 10.1, 6.4), -16, 3.2, 3.0, 1, legs=4.2, seed=3)
    for i, (x, y, z, h) in enumerate(((-6.6, 8.9, 5.4, 5.0), (-10.2, 8.8, 7.6, 6.4), (-22.8, 12.0, 11.0, 6.8), (-20.0, 12.0, 13.4, 5.4), (-30, 8.2, 9.4, 7.2), (-34.6, 4.2, 6.4, 4.8), (-27.4, 4.2, 5.6, 4.0), (8.6, 13.0, 12.6, 6.6), (5.4, 13.0, 14.0, 5.0), (12.2, 9.6, 6.8, 4.6), (18.2, 10.0, 10.4, 6.0), (29.4, 11.6, 11.4, 7.4), (32.8, 11.6, 13.0, 5.2), (27.6, 8.0, 6.0, 4.4), (35.4, 8.0, 9.8, 5.6))): pine(s, vec(x, y, z), h, i, ('pine', 'pine2')[i % 3 == 0], 'frost')
    icefall(s, (8.0, 9.2, .9), 3.4, 6.8, 3); icefall(s, (-20.0, 6.4, 3.4), 2.8, 4.8, 4); icicles(s, (-2.6, 9.0, 1.0), (4.6, 9.0, .9), 9, 1.4, 5); icicles(s, (16.4, 5.4, 2.0), (23.0, 5.4, 2.1), 8, 1.1, 6)
    [shard(s, vec(*p), h, r, 'charm', t) for p, h, r, t in (((-3.6, 9.4, 2.6), 1.7, .34, (-14, 0, 12)), ((-4.3, 9.4, 3.0), 1.1, .24, (10, 0, 30)), ((15.6, 5.9, 3.0), 1.6, .32, (-10, 0, -18)), ((-12.4, 4.6, 3.2), 1.4, .30, (-12, 0, 16)), ((28.6, 8.0, 5.2), 1.8, .36, (-14, 0, -10)))]
    [boulder(s, vec(x, 0, z), (r, r * .9, r), k) for k, (x, z, r) in enumerate(((-11.0, 2.3, 1.1), (-18.4, 3.1, 1.6), (-28.0, 2.6, 1.3), (16.8, 2.4, 1.2), (29.0, 3.2, 1.5), (33.6, 3.2, 1.1)))]


@prop(F, 128, ground=None, reach=16)
def Mount1(s):
    """A dragon that lay down over the pass so long ago that it's a mountain now: its chin on the ledge above the gate, a paw either side, its wings folded into two peaks, snow on its brow and its back. It still breathes; there's a village that sleeps better for it."""
    mats(s); snow = 'ttop'; r = np.random.default_rng(8); apron(s, 37)
    # what it lies on
    cake(s, (-9.4, 6.4), (6.6, 5.8), [(FOOT, 5.0, 1.0, (0, 0))], 51, 12, cut=front(1.8, x1=-3.05)); cake(s, (-21.5, 9.4), (8.0, 7.6), [(FOOT, 4.4, 1.0, (0, 0)), (4.0, 7.4, .78, (-.8, 1.0))], 52, 12, cut=front(1.8)); cake(s, (-32.6, 11.2), (6.6, 8.2), [(FOOT, 7.6, 1.0, (0, 0)), (7.2, 10.6, .60, (.8, .8))], 53, 11, cut=front(3.0))
    cake(s, (4.2, 9.8), (10.4, 9.0), [(5.25, 7.6, 1.0, (0, 0))], 54, 14, cut=front(.9), ground=5)
    X = [(2.95, .9), (4.6, .3), (6.6, .9), (8.4, .3), (10.6, 1.1), (12.9, .5), (13.4, 5.6), (3.05, 6.2)]
    s.rings([[(x + (r.uniform(-.2, .2) if 0 < k < 6 else 0), y, z + o + r.uniform(-.15, .2)) for k, (x, z) in enumerate(X)] for y, o in ((FOOT, 0), (-.6, 0), (1.0, .35), (2.1, -.05), (2.25, .22), (3.7, .45), (4.9, 0), (5.7, .1))], 'trock', cap0=False, crease=14)
    cake(s, (20.0, 9.0), (7.4, 7.4), [(FOOT, 6.8, 1.0, (0, 0))], 55, 12, cut=front(2.0, x0=13.0)); cake(s, (32.0, 9.6), (7.4, 8.6), [(FOOT, 4.8, 1.0, (0, 0)), (4.4, 8.6, .66, (-1.0, 1.2))], 56, 12, cut=front(1.8))
    # the body: haunches at the back and to the left, the back an arch of ridges, the neck coming round to the front
    body = horn(s, [(-20, FOOT, 26), (-19, 3, 27), (-14, 13, 29), (-3, 18.5, 31), (9, 17.5, 30), (18, 12.5, 26), (17, 11.0, 17), (9, 11.4, 9.6), (3.4, 11.6, 6.4)], [(0, 13), (.16, 12), (.36, 11.2), (.55, 9.4), (.70, 6.8), (.84, 4.6), (1, 3.1)], 57, 12, 13, soil=None, step=.07, lean=1.0, flat=(1, 1), jag=.09)
    drift(s, body, .34, .62, 5, 8, thick=.7, rows=8); drift(s, body, .66, .90, 5, 7, thick=.4, rows=6)
    spine = bend([(-19, 14.5, 27.5), (-14, 23.8, 29), (-3, 28.0, 31), (9, 26.0, 30), (19.6, 18.6, 26.4), (20.0, 14.8, 17), (11.4, 14.8, 9.4), (5.2, 15.2, 7.0)], 15)
    for i, p in enumerate(spine):
        d = np.gradient(np.array(spine), axis=0)[i]; d /= np.linalg.norm(d); h = 5.4 * math.sin(math.pi * (i + 1.5) / 18) + .8; side = np.cross(d, (0, 1, 0)); side /= np.linalg.norm(side); b = p - vec(0, 1.4, 0)
        s.mesh(np.array([b - d * h * .62, b + side * h * .24, b + d * h * .66, b - side * h * .24, p + vec(0, h, 0) - d * h * .55]), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)], 'hide', crease=10)
    # wings half raised, a peak of the mountain behind each
    for q, c, h, w, sd in ((-1, (-27, 30), 33.0, 1.0, 61), (1, (27.5, 31), 27.5, .92, 62)):
        horn(s, [(c[0], FOOT, c[1]), (c[0] + q * 1.0, 8, c[1]), (c[0] - q * .5, h * .62, c[1] + .5), (c[0] - q * 2.2, h, c[1] - 1.0)], [(0, 12.5 * w), (.30, 10.4 * w), (.62, 7.0 * w), (.86, 3.6 * w), (1, .8)], sd, 11, 9, soil=snow, cap=snow, at=.66, flat=(1.0, .85), lean=.35, step=.18)
        k = h / 33; wing(s, q, (q * 12.5, 15.5, 22.5), (q * 19.5, 39.0 * k, 20.0), [(q * 40.0, 31.5 * k, 25.0), (q * 41.5, 19.5 * k, 22.5), (q * 36.0, 10.5, 18.8), (q * 26.0, 10.0, 16.8), (q * 15.5, 12.5, 18.4)], sd)
    # the head, its chin on the ledge, asleep
    with s.at((0, 9.7, 4.0), (-13, 0, 0), 1.25):
        R = lambda z, y, w, h, p=2.6: [(w * math.copysign(abs(math.cos(a)) ** (2 / p), math.cos(a)), y + h * math.copysign(abs(math.sin(a)) ** (2 / p), math.sin(a)), z) for a in np.arange(10) * TAU / 10 + .314]
        s.rings([R(4.4, 1.6, 2.9, 2.6), R(2.4, 1.9, 3.1, 2.6), R(.6, 1.7, 2.95, 2.35), R(-1.0, 1.0, 2.15, 1.65), R(-2.6, .60, 1.75, 1.20), R(-3.6, .62, 1.85, 1.10), R(-4.3, .45, 1.25, .75)], 'hide', crease=14)
        for q in (-1, 1):
            s.mesh(np.array([(q * .75, 2.75, -1.5), (q * 2.75, 2.65, -.55), (q * 3.25, 3.75, 1.0), (q * 1.0, 3.95, .2), (q * .95, 2.35, -1.25), (q * 2.65, 2.2, -.35), (q * 2.9, 2.6, 1.0), (q * 1.0, 3.0, .2)]), [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3), (7, 6, 5, 4)], 'hide2', crease=12)          # the brow
            s.blob((q * 1.62, 1.98, -1.18), (.86, .66, .62), 'hide', n=8, k=4, crease=20, rot=(0, q * -22, 0)); s.tube([(q * .82, 1.78, -1.70), (q * 1.25, 1.52, -1.86), (q * 1.80, 1.50, -1.76), (q * 2.30, 1.66, -1.36), (q * 2.52, 1.92, -1.0)], [.05, .11, .12, .10, .04], 'ink', n=4); [s.spike((q * x, y, z), (q * (x + .14), y - .40, z - .22), .07, 'ink', n=3, steps=1) for x, y, z in ((1.15, 1.54, -1.86), (1.55, 1.47, -1.84), (1.95, 1.52, -1.68), (2.30, 1.66, -1.38))]          # a shut eye, its lashes
            s.tube(bend([(q * 1.8, 3.7, 1.8), (q * 3.1, 5.2, 3.4), (q * 4.4, 5.4, 5.2), (q * 5.0, 7.8, 6.2)], 7), [1.0, .95, .85, .7, .55, .40, .24, .06], 'hide2', n=6, crease=12); s.tube(bend([(q * 2.8, 1.8, 2.4), (q * 4.6, 2.2, 3.0), (q * 5.8, 3.6, 4.0)], 4), [.7, .55, .36, .20, .04], 'hide2', n=5, crease=12)
            s.blob((q * .92, 1.72, -3.7), (.52, .40, .52), 'hide2', n=6, k=3, crease=12); s.blob((q * 1.0, 1.70, -4.13), (.22, .17, .12), 'ink', n=6, k=3)
            [s.spike((q * (1.72 - .06 * k), .24, -1.4 - .78 * k), (q * (1.86 - .06 * k), -.72, -1.5 - .78 * k), .21, 'frost', n=4, steps=1) for k in range(4)]; [s.spike((q * (2.8 - .3 * k), .7 - .1 * k, 1.4 - k), (q * (3.8 - .3 * k), .0, 2.1 - k), .36, 'hide2', n=4, steps=1) for k in range(3)]
        s.tube([(q * w, .02, z) for q, w, z in ((-1, 1.95, 1.0), (-1, 2.15, -.9), (-1, 1.85, -2.6), (-1, 1.5, -3.9), (0, 0, -4.42), (1, 1.5, -3.9), (1, 1.85, -2.6), (1, 2.15, -.9), (1, 1.95, 1.0))], .10, 'ink', n=4)
        s.mesh(np.array([(x, 3.9 + .55 * math.cos(x * .6) - .10 * abs(z - 1), z) for z in (-.1, .8, 2.2, 4.6) for x in np.linspace(-2.1, 2.1, 7)]), [(j * 7 + i, j * 7 + i + 1, j * 7 + i + 8, j * 7 + i + 7) for j in range(3) for i in range(6)], snow, orient=False, crease=30); s.mesh(np.array([(x, 1.92 + .20 * math.cos(x * 1.4) - .10 * (z + 2.6), z) for z in (-3.6, -2.5, -1.5) for x in (-1.0, -.35, .35, 1.0)]), [(j * 4 + i, j * 4 + i + 1, j * 4 + i + 5, j * 4 + i + 4) for j in range(2) for i in range(3)], snow, orient=False, crease=30)
    # its paws, over the ledge either side of the way in
    for q, x, y, back in ((-1, -8.8, 5.75, 1.9), (1, 10.2, 8.0, 0)):
      with s.at((0, 0, back)):
        s.tube(bend([(x + q * 5.5, y + 2.4, 15), (x + q * 3.0, y + 2.0, 8.5), (x, y + 1.1, 2.6)], 5), [3.2, 3.0, 2.6, 2.3, 2.1, 1.9], 'hide', n=8, crease=14)
        for k in range(4): d = (k - 1.5) * 1.12; s.tube(bend([(x + d * .8, y + 1.3, 3.1), (x + d * 1.15, y + 1.6, .7), (x + d * 1.2, y - .4, -.10)], 3), [.72, .80, .72, .46], 'hide', n=6, crease=14); s.spike((x + d * 1.2, y - .1, -.02), (x + d * 1.25, y - 2.3, -.16), .38, 'frost', n=4, steps=2, curl=(0, 0, -.18))
        s.mesh(np.array([(x + d + q * z * .22, y + 3.15 - .24 * d * d + .02 * z, z) for z in (2.6, 5.0, 8.0) for d in (-1.3, 0, 1.3)]), [(j * 3 + i, j * 3 + i + 1, j * 3 + i + 4, j * 3 + i + 3) for j in range(2) for i in range(2)], snow, orient=False, crease=30)
    # the tail, round the left and down
    s.tube(bend([(-22, 4.5, 34), (-34, 6.0, 30), (-37.5, 6.4, 19), (-34, 10.8, 10.5), (-27.5, 9.2, 6.4), (-23.4, 9.0, 5.2)], 13), [(0, 5.2), (.3, 3.6), (.6, 2.3), (.85, 1.2), (1, .5)], 'hide', n=8, crease=14)
    s.slab([(0, -1.6), (.9, -.3), (1.0, 1.0), (2.3, 3.0), (0, 1.9), (-2.3, 3.0), (-1.0, 1.0), (-.9, -.3)], .7, 'hide2', c=(-22.0, 9.6, 4.6), rot=(-70, -76, 0), bulge=.3, crease=10)
    # the village in the crook of its tail, the pines, what it breathes out
    for k, (x, y, z, w, yaw, n) in enumerate(((-29.0, 11.0, 11.6, 3.0, 24, 2), (-32.8, 11.0, 13.8, 2.6, 6, 1), (-20.4, 7.9, 10.6, 2.8, -10, 1), (30.4, 9.1, 9.4, 3.2, -14, 2))): perch(s, (x, y, z), yaw, w, 2.9, n, legs=0, seed=k)
    for i, (x, y, z, h) in enumerate(((-15.6, 5.4, 6.4, 5.4), (-17.6, 4.8, 4.2, 4.4), (-25.6, 4.8, 4.8, 5.2), (-24.6, 7.8, 12.4, 6.2), (-35.4, 8.0, 8.0, 5.6), (17.0, 7.2, 6.4, 5.4), (20.6, 7.2, 8.4, 7.0), (24.4, 7.2, 7.8, 5.4), (27.6, 5.2, 5.0, 4.6), (34.6, 9.0, 10.8, 6.4), (36.6, 5.2, 7.2, 5.4), (14.8, 7.2, 10.6, 4.8))): pine(s, vec(x, y, z), h, i + 20, ('pine', 'pine2')[i % 3 == 0], 'frost')
    icefall(s, (-13.4, 5.0, 2.0), 2.6, 4.0, 13); icicles(s, (13.6, 6.6, 2.2), (25.0, 6.6, 2.4), 10, 1.3, 14); icicles(s, (-28, 4.2, 2.0), (-16.6, 4.2, 2.0), 9, 1.2, 15); [boulder(s, vec(x, 0, z), (q, q * .9, q), k + 9) for k, (x, z, q) in enumerate(((-14.6, 2.8, 1.4), (-27.0, 2.6, 1.2), (15.6, 2.8, 1.3), (26.4, 2.8, 1.5)))]


# ------------------------------------------------------------------ Dustwind's streets
def cactus(s, p, h, seed=0):
    g = np.random.default_rng(seed); r = h * .10; p = vec(*p); s.tube([p, p + vec(0, h * .5, 0), p + vec(0, h * .93, 0), p + vec(0, h, 0)], [r * .9, r, r * .9, r * .3], 'cactus', n=6, cap0=False)
    for q, y in ((1, .38), (-1, .52)): a = g.uniform(-.5, .5); d = vec(q * math.cos(a), 0, math.sin(a)); s.tube([p + vec(0, h * y, 0), p + d * h * .20 + vec(0, h * (y + .02), 0), p + d * h * .24 + vec(0, h * (y + .12), 0), p + d * h * .23 + vec(0, h * (y + .30), 0)], [r * .7, r * .75, r * .7, r * .3], 'cactus', n=5)


def hoodoo(s, x, z, y, h, r, seed, cap=1.55):
    """A pillar the wind has carved, a slab of harder stone left on its head."""
    horn(s, [(x, y, z), (x + .15 * r, y + h * .5, z), (x - .1 * r, y + h, z + .1 * r)], [(0, r * 1.35), (.35, r * .95), (.62, r * .62), (.80, r * .74), (1, r * .52)], seed, 8, 5, step=.24, lean=.1, jag=.12)
    g = np.random.default_rng(seed); q = g.uniform(.82, 1.14, (5, 8)); s.rings([[(x + r * cap * w * q[i][k] * math.cos(k * TAU / 8), y + h + r * u + .10 * r * math.sin(k * 1.9), z + r * cap * w * q[i][k] * math.sin(k * TAU / 8)) for k in range(8)] for i, (u, w) in enumerate(((-.16, .55), (.10, .98), (.55, 1.0), (.95, .74), (1.12, .36)))], 'trock', cap0=False, crease=12)


def adobe(s, p, yaw, rooms, seed=0):
    """Clay rooms stacked on a ledge, a ladder up to each, poles through the walls, a light left on. rooms: (x, floor, z, w, h, d)."""
    with s.at(p, (0, yaw, 0)):
        for k, (x, y, z, w, h, d) in enumerate(rooms):
            s.rings([[(x + a * w / 2 * q, yy, z + b * d / 2 * q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for yy, q in ((y - .3, 1.06), (y + h * .9, .97), (y + h * 1.08, .99), (y + h * 1.08, .84), (y + h * .96, .82))], 'clay', cap0=False, crease=20)
            s.box((x + w * .18, y + h * .52, z - d * .5 - .02), (w * .22, h * .30, .22), 'glow'); s.box((x + w * .18, y + h * .72, z - d * .5 - .10), (w * .34, h * .08, .30), 'dark'); s.box((x - w * .22, y + h * .33, z - d * .5 - .01), (w * .24, h * .66, .20), 'ink')
            [s.tube([(x + w * u, y + h * .84, z - d * .5 - .55), (x + w * u, y + h * .84, z - d * .4)], .11, 'wood', n=4) for u in (-.36, -.12, .12, .36)]
            if y > .5: q = x - w * .40; [s.tube([(q + e, y - h * .95, z - d * .5 - 1.5), (q + e, y + .8, z - d * .5 - .25)], .07, 'wood', n=4) for e in (-.32, .32)]; [s.tube([(q - .32, y - h * .95 + t * (h * .95 + .8), z - d * .5 - 1.5 + 1.25 * t), (q + .32, y - h * .95 + t * (h * .95 + .8), z - d * .5 - 1.5 + 1.25 * t)], .05, 'wood', n=3) for t in np.linspace(.1, .85, 6)]


def sill(s, seed):
    """The rock to the right of the mouth, thin enough to stand before the tunnel's bend."""
    r = np.random.default_rng(seed); X = [(2.95, .9), (4.6, .25), (6.6, .9), (8.4, .3), (10.6, 1.1), (12.9, .5), (13.4, 5.6), (3.05, 6.2)]
    s.rings([[(x + (r.uniform(-.2, .2) if 0 < k < 6 else 0), y, z + o + r.uniform(-.15, .2)) for k, (x, z) in enumerate(X)] for y, o in ((FOOT, 0), (-.6, 0), (1.0, .35), (2.1, -.05), (2.25, .22), (3.7, .45), (4.9, 0), (5.7, .1))], 'trock', cap0=False, crease=14)


@prop(F, 128, ground=None, reach=16)
def Butte0(s):
    """The Howler: a butte the wind has made into a coyote with its nose to the sky, a lit window where its eye is. Strung between its nose and a hoodoo hangs the moon somebody made it, so that it would stop."""
    mats(s); sand = 'ttop'; apron(s, 37)
    cake(s, (-8.8, 6.0), (6.0, 5.6), [(FOOT, 4.0, 1.0, (0, 0)), (3.8, 7.6, .74, (-.8, 1.2))], 71, 11, cut=front(1.8, x1=-3.05), hang=.5, jag=.12); cake(s, (-20.5, 11.6), (9.4, 8.0), [(FOOT, 6.4, 1.0, (0, 0)), (6.0, 9.4, .82, (0, 1.2))], 72, 13, cut=front(3.6), hang=.5, jag=.12); cake(s, (-32.4, 10.4), (6.8, 8.4), [(FOOT, 4.8, 1.0, (0, 0)), (4.4, 7.0, .62, (.8, 1.0))], 73, 11, cut=front(1.9), hang=.5, jag=.12)
    cake(s, (4.4, 9.6), (10.2, 9.2), [(5.25, 8.4, 1.0, (0, 0)), (8.0, 10.8, .58, (2.6, 2.4))], 74, 14, cut=front(.9), ground=5, hang=.5, jag=.12); sill(s, 7)
    cake(s, (20.2, 7.8), (7.0, 6.8), [(FOOT, 6.2, 1.0, (0, 0)), (5.8, 9.0, .72, (.8, 1.2))], 75, 12, cut=front(1.8, x0=13.0), hang=.5, jag=.12); cake(s, (32.0, 12.0), (7.6, 8.4), [(FOOT, 9.0, 1.0, (0, 0)), (8.6, 13.4, .62, (-.8, 1.0))], 76, 12, cut=front(3.4), hang=.5, jag=.12)
    # behind: long mesas, each lower than the last
    cake(s, (22, 30), (15.5, 10.5), [(FOOT, 15.0, 1.0, (0, 0)), (14.6, 19.6, .74, (2.0, 0))], 77, 14, hang=.6, bed=4.2); cake(s, (2, 36), (15, 9), [(FOOT, 11.4, 1.0, (0, 0)), (11.0, 14.0, .70, (-2, 0))], 78, 13, hang=.6, bed=4.2)
    # the coyote: it sits with its back to the left, chest out, nose up
    cake(s, (-23.5, 27), (14.0, 12.5), [(FOOT, 9.4, 1.0, (0, 0)), (9.0, 14.4, .84, (-.6, .4))], 79, 14, hang=.6, bed=3.6)
    body = horn(s, [(-26.0, 10, 28), (-24.5, 17, 27.0), (-20.5, 25, 25.6), (-15.5, 31.5, 24.6), (-10.6, 36.8, 23.8), (-6.4, 42.2, 23.0)], [(0, 11.6), (.20, 9.4), (.42, 6.4), (.58, 5.7), (.70, 4.7), (.80, 3.1), (.93, 2.0), (1, 1.25)], 80, 11, 13, soil=None, step=.14, lean=.75, flat=(1, .92), jag=.10)
    s.blob((-6.0, 42.6, 22.6), (1.5, 1.2, 1.3), 'ink', n=7, k=4, crease=20)
    horn(s, [(-15.6, 28.8, 24.0), (-10.0, 31.2, 23.4), (-5.6, 34.0, 23.0), (-2.6, 37.0, 22.8)], [(0, 3.4), (.4, 2.3), (.75, 1.5), (1, .5)], 81, 8, 5, step=.12, lean=.9, flat=(.8, .9)); s.tube(bend([(-13.6, 31.8, 23.6), (-9.6, 33.4, 23.2), (-6.0, 36.0, 22.9)], 4), [1.5, 1.1, .8, .5, .1], 'red', n=5)
    for (x, y, z), t, r_ in (((-19.6, 32.4, 23.0), (-28.6, 40.4, 22.4), 2.5), ((-20.6, 31.6, 28.0), (-29.8, 37.6, 30.0), 2.4)): s.tube(bend([(x, y, z), lerp(vec(x, y, z), vec(*t), .5) + vec(.6, 1.2, 0), t], 5), [r_, r_ * 1.08, r_ * .9, r_ * .62, r_ * .32, .06], 'trock', n=6, flat=(1.0, .62), crease=12)
    for k, (x, y, z, l) in enumerate(((-15.6, 27.6, 20.8, 5.0), (-13.6, 26.8, 22.6, 4.4), (-17.6, 24.0, 19.0, 5.6), (-14.4, 22.6, 20.6, 5.2), (-17.0, 19.4, 17.8, 5.4), (-20.4, 20.6, 16.8, 5.0), (-13.0, 23.0, 24.0, 4.6))): s.spike((x, y + 1.6, z + 1.0), (x + 1.4, y - l * .8, z - .9), 1.35, 'trock', n=5, steps=2, curl=(.5, 0, -.5))          # the ruff
    with s.at((-15.4, 33.5, 20.0), (-10, 12, 34)): s.box((0, 0, .3), (2.0, 1.5, .9), 'ink'); s.box((0, 0, -.12), (1.5, 1.05, .22), 'glow'); s.box((0, 0, -.26), (.14, 1.1, .1), 'dark'); s.box((0, -.72, -.3), (2.2, .2, .7), 'wood'); s.box((0, .86, -.2), (2.4, .30, .9), 'trock', rot=(14, 0, 0))          # who lives in its eye
    # the moon it was given
    hoodoo(s, 24.4, 24.0, 19.0, 13.5, 2.1, 82); c = vec(9.6, 31.0, 22.6); n = 13; out = [(3.6 * math.cos(a), 3.6 * math.sin(a)) for a in np.linspace(math.radians(52), math.radians(308), n)]; inn = [(1.25 + 2.95 * math.cos(a), 2.95 * math.sin(a)) for a in np.linspace(math.radians(288), math.radians(72), n)]
    with s.at(c, (0, 0, -14)): s.slab(out + inn, 1.1, 'charm', bulge=.5, inset=.24, crease=20); [s.box((x, y, -.0), (.12, .12, 1.6), 'wood', rot=(0, 0, 45)) for x, y in ((-2.4, 2.2), (-3.2, 0), (-2.4, -2.2))]
    s.tube(hang((-6.4, 42.0, 23.0), c + vec(-1.4, 3.7, 0), 1.2, 7), .12, 'wood', n=3); s.tube(hang(c + vec(1.2, 3.4, 0), (24.0, 34.2, 24.0), 1.6, 7), .12, 'wood', n=3)
    # the rest of the neighbourhood
    hoodoo(s, -14.4, 4.0, 3.0, 9.4, 1.35, 83); hoodoo(s, 26.4, 4.4, 3.0, 12.4, 1.7, 84); hoodoo(s, 37.4, 8.6, 6.0, 8.4, 1.5, 85); hoodoo(s, 12.6, 5.2, 7.6, 4.6, .9, 86)
    adobe(s, (20.4, 9.5, 8.8), -12, ((0, 0, 0, 5.2, 2.7, 3.6), (.8, 2.9, .7, 3.4, 2.4, 2.6), (-3.6, 0, 1.0, 2.6, 2.2, 2.6)), 1); adobe(s, (-21.0, 9.9, 9.4), 12, ((0, 0, 0, 4.4, 2.6, 3.2), (3.4, 0, .6, 2.8, 2.1, 2.6)), 2); adobe(s, (31.4, 13.9, 12.6), -14, ((0, 0, 0, 4.2, 2.6, 3.2),), 3)
    for i, (x, y, z, h) in enumerate(((-6.6, 8.0, 5.4, 2.8), (-10.0, 8.0, 7.2, 3.8), (-26.0, 6.8, 5.6, 3.2), (-33.0, 7.4, 9.0, 4.4), (-30.0, 5.2, 4.2, 2.8), (3.0, 8.8, 3.6, 2.6), (8.6, 11.2, 9.8, 3.8), (15.6, 6.6, 3.6, 2.8), (29.6, 9.4, 6.6, 3.4), (35.4, 9.4, 9.4, 4.0))): cactus(s, (x, y - .1, z), h, i)
    [boulder(s, vec(x, 0, z), (q, q * .8, q), k + 30) for k, (x, z, q) in enumerate(((-11.6, 2.6, 1.2), (-17.8, 3.4, 1.8), (-28.4, 2.9, 1.4), (16.6, 2.7, 1.3), (29.6, 3.4, 1.7), (34.4, 3.2, 1.2)))]


@prop(F, 128, ground=None, reach=16)
def Butte1(s):
    """The Long Arch: what's left of a mesa once the wind has been through it, one span of red stone over the whole pass. In its middle hang the Chimes, seven copper pipes and a star; clay houses in its shade, a rock balanced on its shoulder that nobody will sleep under."""
    mats(s); sand = 'ttop'; apron(s, 37)
    cake(s, (-9.0, 6.2), (6.2, 5.6), [(FOOT, 5.4, 1.0, (0, 0))], 91, 11, cut=front(1.8, x1=-3.05), hang=.5, jag=.12); cake(s, (-20.4, 9.4), (8.0, 8.0), [(FOOT, 3.6, 1.0, (0, 0)), (3.2, 7.4, .80, (.4, 1.4))], 92, 12, cut=front(1.8), hang=.5, jag=.12); cake(s, (-32.4, 12.0), (7.0, 8.4), [(FOOT, 7.4, 1.0, (0, 0)), (7.0, 12.0, .66, (0, 1.0))], 93, 12, cut=front(3.6), hang=.5, jag=.12)
    cake(s, (4.6, 10.6), (11.4, 10.0), [(5.25, 7.8, 1.0, (0, 0))], 94, 15, cut=front(.9), ground=5, hang=.5, jag=.12); sill(s, 17)
    cake(s, (20.6, 10.6), (7.8, 7.4), [(FOOT, 4.6, 1.0, (0, 0)), (4.2, 8.6, .80, (.2, 1.0))], 95, 12, cut=front(2.8, x0=13.0), hang=.5, jag=.12); cake(s, (32.4, 10.0), (7.2, 8.8), [(FOOT, 6.8, 1.0, (0, 0)), (6.4, 10.0, .62, (0, 1.4))], 96, 12, cut=front(1.8), hang=.5, jag=.12)
    cake(s, (0, 36), (20, 9), [(FOOT, 9.0, 1.0, (0, 0)), (8.6, 12.6, .70, (4, 0))], 97, 14, hang=.6, bed=4.2)
    # its feet, and the span
    cake(s, (-27.5, 25), (11.0, 11.0), [(FOOT, 12.0, 1.0, (0, 0)), (11.6, 17.6, .80, (.8, 0))], 98, 13, hang=.6, bed=3.6); cake(s, (28.5, 26), (10.6, 11.0), [(FOOT, 10.0, 1.0, (0, 0)), (9.6, 14.2, .80, (-.6, 0))], 99, 13, hang=.6, bed=3.6)
    arch = horn(s, [(-27.6, 12, 25), (-26.8, 22, 25), (-20.4, 32.4, 24.4), (-8.0, 38.4, 24), (5.0, 38.0, 24), (17.2, 32.0, 24.6), (25.4, 21.4, 25.4), (28.0, 9, 26)], [(0, 9.6), (.16, 7.2), (.32, 5.0), (.48, 3.7), (.60, 3.6), (.74, 4.8), (.88, 7.0), (1, 9.0)], 100, 10, 17, soil=None, step=.15, lean=1.0, flat=(1, 1.15), jag=.10)
    drift(s, arch, .30, .66, 4, 6, thick=.35, rows=10, ragged=.01)
    # the rock on its shoulder
    g = np.random.default_rng(3); q = g.uniform(.86, 1.12, (6, 9)); s.rings([[(-17.0 + 4.6 * w * q[i][k] * math.cos(k * TAU / 9), 38.0 + y + .4 * math.sin(k * 1.7), 24.4 + 3.8 * w * q[i][k] * math.sin(k * TAU / 9)) for k in range(9)] for i, (y, w) in enumerate(((0, .16), (1.3, .72), (2.9, 1.0), (4.6, .96), (5.8, .66), (6.3, .3)))], 'trock', crease=12); hoodoo(s, 17.6, 23.6, 34.0, 4.2, 1.0, 101)
    # the Chimes
    s.tube([(-3.2, 34.8, 23.8), (-2.4, 33.0, 23.8)], .10, 'iron', n=3); s.tube([(3.0, 34.6, 23.8), (2.2, 33.0, 23.8)], .10, 'iron', n=3); s.rings([s.ring((0, y, 23.8), r, r * .8, 10) for y, r in ((32.3, 3.6), (32.6, 3.9), (33.1, 3.7), (33.3, 2.8))], 'wood', crease=20)
    for k in range(7): a = k * TAU / 7 + .2; x, z = 3.1 * math.cos(a), 23.8 + 2.4 * math.sin(a); l = 6.2 + 1.5 * math.sin(k * 2.2); s.tube([(x, 32.4, z), (x, 31.4, z)], .05, 'iron', n=3); s.tube([(x, 31.5, z), (x + .1, 31.5 - l, z)], .36, ('cu', 'brass')[k % 2], n=6); s.rings([s.ring((x, y, z), r, r, 6) for y, r in ((31.5, .44), (31.1, .44))], 'dark')
    s.tube([(0, 32.4, 23.8), (0, 23.4, 23.8)], .07, 'iron', n=3); s.blob((0, 27.6, 23.8), (.9, .5, .9), 'wood', n=8, k=4); s.slab([(2.0 * (1 if k % 2 == 0 else .42) * math.sin(k * TAU / 10), 2.0 * (1 if k % 2 == 0 else .42) * math.cos(k * TAU / 10)) for k in range(10)], .5, 'charm', c=(0, 21.6, 23.8), bulge=.4, crease=10)
    # houses in its shade
    adobe(s, (-4.6, 8.2, 14.0), 8, ((0, 0, 0, 5.4, 2.8, 3.8), (-.6, 3.0, .8, 3.6, 2.5, 2.8), (4.4, 0, .9, 3.0, 2.3, 2.8)), 4); adobe(s, (7.0, 8.2, 13.0), -10, ((0, 0, 0, 4.6, 2.7, 3.6), (3.6, 0, 1.0, 2.8, 2.2, 2.6), (.6, 2.9, .8, 3.0, 2.3, 2.6)), 5); adobe(s, (20.6, 9.1, 11.0), -12, ((0, 0, 0, 4.4, 2.6, 3.4),), 6); adobe(s, (-20.2, 7.9, 10.4), 12, ((0, 0, 0, 4.6, 2.7, 3.4), (.5, 2.9, .7, 3.0, 2.3, 2.6)), 7); adobe(s, (-28.4, 18.2, 21.0), 6, ((0, 0, 0, 3.8, 2.4, 3.0),), 8)
    hoodoo(s, -14.8, 4.4, 2.0, 11.4, 1.6, 102); hoodoo(s, -26.0, 4.2, 2.0, 9.0, 1.4, 103); hoodoo(s, 14.8, 3.8, 5.2, 6.4, 1.1, 104); hoodoo(s, 27.0, 4.6, 2.0, 13.6, 1.8, 105); hoodoo(s, 37.6, 9, 4.0, 9.0, 1.4, 106)
    for i, (x, y, z, h) in enumerate(((-7.0, 5.9, 4.6, 3.0), (-11.0, 5.9, 6.4, 4.0), (-17.4, 7.8, 6.4, 3.0), (-32.6, 12.4, 11.6, 4.4), (-24.4, 4.0, 3.6, 2.6), (3.2, 8.2, 4.2, 2.6), (11.0, 8.2, 6.4, 3.8), (23.6, 9.0, 8.4, 3.0), (31.6, 10.4, 9.8, 4.4), (34.6, 7.2, 5.4, 3.0), (18.0, 5.0, 4.6, 2.6))): cactus(s, (x, y - .1, z), h, i + 20)
    [boulder(s, vec(x, 0, z), (q, q * .8, q), k + 50) for k, (x, z, q) in enumerate(((-12.6, 2.7, 1.3), (-22.6, 2.9, 1.5), (-30.0, 3.4, 1.8), (17.4, 3.0, 1.6), (30.4, 2.8, 1.3), (35.6, 2.8, 1.1)))]


# ------------------------------------------------------------------ Bigdig's boroughs: a head of rock, half the size, on a root that goes down to the chasm's floor
def rivets(s, P, r=.12, m='steel'):
    for p in P: s.blob(p, r, m, n=5, k=2, crease=20)


def hoop(s, c, r0, r1, y, h, m='iron', n=14, rot=(0, 0, 0), bolts=8):
    """An iron band round something, bolted through."""
    with s.at(c, rot):
        s.rings([s.ring((0, y + a, 0), r0 + b, r1 + b, n) for a, b in ((-h / 2, 0), (-h / 2, .32), (h / 2, .32), (h / 2, 0))], m, cap0=False, cap1=False, crease=20); rivets(s, [((r0 + .36) * math.cos(a), y, (r1 + .36) * math.sin(a)) for a in np.arange(bolts) * TAU / bolts + .2], .17)


def head(s, seed, tall=(9.4, 8.2)):
    """The rock itself: broken ledges either side of the mouth, a shelf over it, a wall behind."""
    f = lambda z0, x0=None, x1=None: front(z0, x0, x1); apron(s, 19, 'trock')
    cake(s, (-8.4, 6.2), (5.6, 5.4), [(-4, 5.0, 1.0, (0, 0)), (4.6, tall[0], .78, (-.6, 1.4))], seed, 11, cut=f(1.7, x1=-3.05), hang=.3, lip=.2, bed=2.4); cake(s, (-15.6, 11.0), (5.4, 8.4), [(-4, 7.2, 1.0, (0, 0)), (6.8, 10.8, .70, (.8, 1.0))], seed + 1, 11, cut=f(2.6), hang=.3, lip=.2, bed=2.4)
    cake(s, (4.6, 9.4), (10.0, 8.8), [(5.25, 7.4, 1.0, (0, 0))], seed + 2, 14, cut=f(.8), ground=5, hang=.3, lip=.2); r = np.random.default_rng(seed); X = [(2.95, .9), (4.6, .25), (6.6, .9), (8.4, .3), (10.6, 1.1), (12.9, .5), (13.4, 5.6), (3.05, 6.2)]
    s.rings([[(x + (r.uniform(-.2, .2) if 0 < k < 6 else 0), y, z + o + r.uniform(-.15, .2)) for k, (x, z) in enumerate(X)] for y, o in ((-4, 0), (-.6, 0), (1.0, .35), (2.1, -.05), (2.25, .22), (3.7, .45), (4.9, 0), (5.7, .1))], 'trock', cap0=False, crease=14)
    cake(s, (17.4, 9.6), (4.7, 8.4), [(-4, 6.2, 1.0, (0, 0)), (5.8, tall[1], .72, (-.4, 1.2))], seed + 3, 11, cut=f(1.9, x0=12.95), hang=.3, lip=.2, bed=2.4)


def stack(s, p, h, r, m='rust', lean=(0, 0), seed=0):
    """A chimney with a dented hat."""
    p = vec(*p); t = p + vec(lean[0], h, lean[1]); s.tube([p, lerp(p, t, .5) + vec(lean[0] * .1, 0, 0), t], [r, r * .94, r * .90], m, n=8, crease=30); [s.belt(lerp(p, t, u), r * .97, r * .97, r * .5, r * .16, 'iron', n=8) for u in (.18, .62)]; s.rings([s.ring(t + vec(0, y, 0), r * w, r * w, 8) for y, w in ((-.1, 1.0), (0, 1.22), (.35, 1.22), (.35, .9), (.0, .85))], 'iron', cap1='ink', crease=20)


@prop(F, 128, ground=None, reach=12)
def Iron0(s):
    """The Old Mole: the star-nosed digging engine that bored this tunnel and never got its last claw out. It looks over the gate with both lamps lit, one great hand hooked on the rock either side; somebody keeps it oiled."""
    mats(s, 10.0); head(s, 121)
    cake(s, (2, 20), (17.5, 6.6), [(-4, 9.0, 1.0, (0, 0)), (8.6, 13.0, .78, (-2, 0))], 126, 13, hang=.3, lip=.2, bed=3.0); horn(s, [(-12, 6, 21), (-12.4, 14, 21), (-10.6, 21.5, 20.4)], [(0, 6.4), (.5, 4.0), (.85, 1.8), (1, .4)], 127, 9, 6, step=.18); horn(s, [(13.6, 6, 20), (14.4, 12, 20), (13.8, 18.0, 19.6)], [(0, 6.0), (.5, 3.8), (.85, 1.6), (1, .4)], 128, 9, 5, step=.18)
    # the barrel of it, coming out of the rock
    with s.at((.2, 12.6, 7.4), (-4, 0, 0)):
        R = lambda z, r, n=14, y=0: [(r * math.cos(a), y + r * math.sin(a), z) for a in np.arange(n) * TAU / n]
        s.rings([R(z, r) for z, r in ((13, 4.4), (8, 4.6), (4.2, 4.5), (4.0, 4.25), (-.6, 4.05), (-.8, 3.8), (-2.6, 3.3), (-3.9, 2.5), (-4.5, 1.9))], ['rust', 'rust', 'iron', 'cu', 'iron', 'cu', 'cu', 'iron'], cap0=False, cap1='ink', crease=24)
        for z, r in ((8, 4.66), (3.2, 4.4), (-.6, 4.1)): s.rings([R(z + a, r + b) for a, b in ((.34, 0), (.34, .22), (-.34, .22), (-.34, 0))], 'iron', cap0=False, cap1=False, crease=20); rivets(s, [((r + .26) * math.cos(a), (r + .26) * math.sin(a), z) for a in np.linspace(.1, math.pi - .1, 11)], .15)
        [s.box((math.cos(a) * 4.52, math.sin(a) * 4.52, 5.7), (.9, .12, 3.0), 'hazard' if k % 2 else 'ink', rot=(0, 0, math.degrees(a) - 90)) for k, a in enumerate(np.linspace(.62, math.pi - .62, 7))]
        # the star it smells with: a drill in the middle, fingers of drill round it
        def bit(a, b, r, m='steel', turns=2.2):
            a, b = vec(*a), vec(*b); s.spike(a, b, r, m, n=7, steps=3); d = b - a; d /= np.linalg.norm(d); u = np.cross(d, (0, 1, .1)); u /= np.linalg.norm(u); w = np.cross(d, u); s.tube([lerp(a, b, t) + (u * math.cos(t * TAU * turns) + w * math.sin(t * TAU * turns)) * r * 1.12 * (1 - t) ** .8 for t in np.linspace(.02, .92, 15)], [r * .22 * (1 - .8 * t) for t in np.linspace(0, 1, 15)], 'brass', n=4)
        with s.at((0, -.5, -1.0), (0, 0, 0), .80):
            s.rings([R(z, r, 12) for z, r in ((-4.0, 2.0), (-4.9, 2.15), (-5.2, 1.7))], 'brass', cap0=False, cap1='iron', crease=20); bit((0, 0, -5.0), (0, .3, -9.0), 1.35)
            for k in range(11): a = math.pi / 2 + k * TAU / 11; q = 1.0 + .16 * (k % 2); e = vec(math.cos(a), math.sin(a), 0); s.tube(bend([e * 1.5 + (0, 0, -4.7), e * 2.6 + (0, 0, -5.6), e * 3.5 * q + (0, 0, -5.9)], 4), [.42, .46, .44, .40, .34], ('cu', 'rust')[k % 2], n=6); bit(e * 3.3 * q + (0, 0, -5.9), e * 4.9 * q + (0, 0, -6.6), .40, 'steel', 1.6)
        # lamps for eyes, lids of sheet iron, a cab with nobody in it
        for q in (-1, 1):
            with s.at((q * 3.0, 3.7, -1.5), (-14, q * 16, 0), 1.18):
                s.rings([R(z, r, 10) for z, r in ((1.6, 1.0), (.2, 1.22), (-.5, 1.34), (-.7, 1.30), (-.62, 1.06))], ['iron', 'brass', 'brass', 'brass'], cap0=False, cap1='glow', crease=24); s.rings([[(1.46 * math.cos(a), 1.46 * math.sin(a), z) for a in np.linspace(.18, math.pi - .18, 8)] for z in (.6, -1.05)] + [[(1.2 * math.cos(a), .42 + 1.1 * math.sin(a), -.95) for a in np.linspace(.18, math.pi - .18, 8)]], 'rust', cap0=False, cap1=False, closed=False, crease=30); s.tube([(-.9, -.1, -.9), (0, .28, -1.12), (.9, -.1, -.9)], .07, 'ink', n=3)
            [s.tube(bend([(q * (1.7 + .2 * k), -.6 - .5 * k, -3.9), (q * (3.6 + .3 * k), -.4 - .6 * k, -4.6), (q * (6.0 + .5 * k), .5 - .9 * k, -4.4)], 5), [.07, .07, .06, .05, .04, .02], 'steel', n=3) for k in range(3)]          # whiskers
        s.box((0, 5.0, 2.0), (3.0, 1.9, 2.8), 'rust', taper=(.82, .86), bevel=.2); s.box((0, 5.1, .62), (2.1, 1.0, .12), 'glow'); s.box((0, 5.1, .52), (.14, 1.05, .1), 'iron'); s.box((0, 6.1, 1.9), (3.4, .26, 3.4), 'iron'); [stack(s, (x, 3.9, z), h, .55, 'cu', (q * .3, .5), 1) for x, z, h, q in ((-2.2, 5.6, 4.6, -1), (-.8, 6.6, 5.6, 0), (1.6, 5.8, 4.0, 1))]
    # its hands
    for q, x, y, z in ((-1, -8.4, 9.0, 4.0), (1, 9.6, 7.4, 1.3)):
        s.tube(bend([(q * 3.6, 11.4, 9.8), (q * 6.8, 14.0, 6.4), (x, y + 1.8, z + 1.0)], 6), [1.35, 1.3, 1.45, 1.25, 1.2, 1.25, 1.3], ('rust'), n=8, crease=24); s.blob((q * 6.8, 13.5, 6.6), (1.7, 1.7, 1.7), 'iron', n=8, k=4, crease=24); s.blob((q * 6.8, 13.5, 4.9), (.6, .6, .3), 'brass', n=8, k=3); s.tube([(q * 4.4, 13.4, 8.4), (x + q * .4, y + 3.0, z + 1.9)], .28, 'steel', n=6)
        s.blob((x, y + .9, z + .2), (2.5, 1.0, 1.7), 'iron', n=9, k=4, crease=24)
        for k in range(5): d = (k - 2) * 1.02; h = -.34 * abs(k - 2) ** 1.5; s.tube(bend([(x + d * .9, y + 1.0 + h * .4, z - .6), (x + d * 1.12, y + 1.1 + h, z - 1.7), (x + d * 1.18, y + .3 + h, z - 2.2)], 3), [.50, .55, .48, .42], 'rust', n=6, crease=24); s.spike((x + d * 1.18, y + .5 + h, z - 2.15), (x + d * 1.24, y - 2.3 + h, z - 1.9), .42, 'steel', n=5, steps=2, curl=(0, 0, -.45))
    # what it broke, and who came after
    [boulder(s, vec(*p), (q, q * .8, q), k + 70) for k, (p, q) in enumerate((((-4.8, 7.4, 2.0), 1.0), ((5.4, 7.6, 1.8), 1.2), ((-12.6, 7.4, 4.0), 1.4), ((13.8, 6.6, 2.4), 1.1), ((-11.4, 0, 2.6), 1.2), ((14.8, 0, 2.8), 1.3)))]
    perch(s, (-15.2, 11.2, 9.8), 18, 2.8, 2.8, 2, wall='rust', roof='iron', legs=0, seed=4); perch(s, (16.8, 8.6, 9.4), -20, 2.8, 2.8, 2, wall='rust', roof='iron', legs=0, seed=5); hoop(s, (-15.4, 0, 11.2), 5.3, 8.2, 5.4, .7); hoop(s, (17.2, 0, 9.8), 4.7, 8.2, 3.6, .7)
    [shard(s, vec(*p), h, r_, 'charm', t) for p, h, r_, t in (((-10.6, 9.2, 5.2), 1.6, .34, (-14, 0, 14)), ((-11.4, 9.2, 5.8), 1.1, .26, (8, 0, 32)), ((13.2, 7.4, 4.6), 1.5, .32, (-12, 0, -18)))]


@prop(F, 128, ground=None, reach=12)
def Iron1(s):
    """The rock they put in irons after it was seen to move: hoops round it, chains across it, one very large padlock over the gate with a light behind its keyhole. The pipes and the gauge are to tell how it feels about that."""
    mats(s, 10.0); head(s, 131, (8.0, 9.2))
    P = [(1.0, 5, 17.0), (1.8, 12, 17.4), (.4, 18.6, 16.4), (-3.6, 23.6, 14.6), (-8.2, 25.4, 12.6)]; top = horn(s, P, [(0, 15.0), (.24, 11.4), (.50, 7.2), (.72, 4.6), (.88, 2.4), (1, .5)], 136, 12, 10, step=.16, lean=.7, flat=(1, .80)); horn(s, [(13.4, 4, 20), (15.2, 11, 20), (14.0, 17.2, 19)], [(0, 6.4), (.5, 4.2), (.85, 1.9), (1, .4)], 137, 9, 6, step=.18)
    # hoops round the peak, tighter as it goes up
    for t, m in ((.34, 'iron'), (.54, 'rust'), (.73, 'iron')):
        A = [top(t, k, 1.17, 0, .1) for k in range(12)]; B = [top(t + .045, k, 1.17, 0, .1) for k in range(12)]; c = sum(A) / 12; o = lambda p, d: p + (p - c) / np.linalg.norm(p - c) * d
        s.rings([A, [o(p, .42) for p in A], [o(p, .42) for p in B], B], m, cap0=False, cap1=False, crease=16); rivets(s, [o((A[k] + B[k]) / 2, .5) for k in range(12)], .24)
    hoop(s, (-8.6, 0, 6.4), 5.7, 5.5, 3.1, .8, 'rust'); hoop(s, (-15.4, 0, 11.2), 5.4, 8.3, 5.6, .8); hoop(s, (17.2, 0, 9.8), 4.8, 8.3, 4.4, .8)
    # chains, crossing under the lock, and the pins they go to
    def chain(a, b, sag, k, r=.22):
        Q = hang(a, b, sag, k)
        for i in range(k):
            m = (Q[i] + Q[i + 1]) / 2; d = Q[i + 1] - Q[i]; l = np.linalg.norm(d); d /= l; u = np.cross(d, (0, 0, 1.0)); u /= np.linalg.norm(u); w = np.cross(d, u); v = u if i % 2 else w; s.tube([m + d * l * .68 * math.cos(a_) + v * l * .30 * math.sin(a_) for a_ in np.linspace(0, TAU, 9)], r, 'steel', n=4)
    lock = vec(.4, 11.7, 2.2)
    for e in ((-13.4, 13.4, 3.6), (13.6, 12.6, 3.4), (-12.6, 6.6, 2.4), (13.8, 8.3, 2.0)):
        chain(lock + vec(math.copysign(1.9, e[0]), 1.2 if e[1] > 8 else -1.2, .4), e, .7, 9); s.rings([[(e[0] + 1.0 * w * math.cos(a), e[1] + 1.0 * w * math.sin(a), e[2] + z) for a in np.arange(6) * TAU / 6] for z, w in ((1.6, 1.3), (.3, 1.3), (.0, 1.0))], 'rust', cap0=False, crease=16); s.tube([(e[0] + .62 * math.cos(a), e[1] + .62 * math.sin(a), e[2] - .25) for a in np.linspace(0, TAU, 9)], .2, 'iron', n=4)
    with s.at(lock, (-4, 0, 6)):
        out = [(-2.5, -2.3), (-1.9, -2.9), (1.9, -2.9), (2.5, -2.3), (2.7, .9), (2.0, 1.7), (-2.0, 1.7), (-2.7, .9)]; s.slab(out, 1.7, 'brass', inset=.16, bulge=.34, crease=18); s.tube(bend([(-1.55, 1.4, 0), (-1.6, 3.2, 0), (0, 4.7, 0), (1.6, 3.2, 0), (1.55, 1.4, 0)], 9), .46, 'steel', n=7); s.slab([(2.0 * math.cos(a), 1.65 * math.sin(a)) for a in np.arange(10) * TAU / 10], .4, 'iron', c=(0, -.55, -1.15), crease=20)
        s.slab([(.52 * math.cos(a), .5 + .52 * math.sin(a)) for a in np.linspace(-.9, math.pi + .9, 9)] + [(-.62, -1.05), (.62, -1.05)], .3, 'charm', c=(0, -.62, -1.32), crease=20); rivets(s, [(x, y, -1.05) for x in (-2.0, 2.0) for y in (-2.2, .9)], .26)
        for q in (-1, 1): s.tube([(q * .5, .72, -1.36), (q * 1.2, .98, -1.36), (q * 1.7, .62, -1.30)], .12, 'dark', n=4)          # (it looks cross about it)
    # pipes and the gauge, chimneys, a crane's jib
    s.tube(bend([(9.4, 7.4, 1.2), (9.4, 11.0, 2.0), (12.4, 12.4, 3.4), (12.2, 17.0, 5.0), (8.0, 19.4, 9.0), (3.0, 18.0, 14.0)], 13), .52, 'cu', n=7, crease=30); s.tube(bend([(-7.4, 8.4, 1.8), (-7.6, 13.0, 3.0), (-9.4, 16.0, 5.6), (-8.0, 19.6, 8.4), (-3.0, 19.4, 14.0)], 11), .42, 'rust', n=7, crease=30); [s.belt(p, .56, .56, .5, .14, 'iron', n=7) for p in ((9.4, 9.0, 1.35),)]
    with s.at((9.4, 11.6, 1.5), (-10, -8, 0)):
        s.rings([[(r * math.cos(a), r * math.sin(a), z) for a in np.arange(12) * TAU / 12] for z, r in ((.6, 1.5), (.0, 1.75), (-.3, 1.75), (-.35, 1.45), (-.2, 1.4))], ['iron', 'brass', 'brass', 'brass'], cap0=False, cap1='glow', crease=20); [s.box((1.12 * math.cos(a), 1.12 * math.sin(a), -.26), (.34, .10, .06), 'ink', rot=(0, 0, math.degrees(a))) for a in np.linspace(-.5, math.pi + .5, 8)]; s.box((.30, .36, -.32), (1.2, .16, .08), 'red', rot=(0, 0, 50)); s.blob((0, 0, -.3), (.2, .2, .12), 'ink', n=6, k=3)
    stack(s, (-14.6, 10.6, 10.4), 7.2, .8, 'rust', (-.4, 0)); stack(s, (-12.4, 9.6, 12.2), 9.0, .95, 'cu', (.3, 0)); stack(s, (16.8, 9.4, 9.2), 6.4, .75, 'rust', (.5, 0))
    perch(s, (-16.8, 11.2, 7.4), 16, 2.6, 2.6, 2, wall='rust', roof='iron', legs=0, seed=6); perch(s, (18.0, 9.6, 6.6), -16, 2.6, 2.6, 1, wall='rust', roof='iron', legs=3.0, seed=7); perch(s, (4.4, 7.8, 5.6), -4, 2.6, 2.6, 1, wall='rust', roof='iron', legs=0, seed=8)
    s.tube([(15.6, 12.4, 14.0), (15.6, 17.4, 13.6)], .34, 'iron', n=5); s.tube([(15.6, 16.6, 13.6), (22.0, 20.4, 8.0)], .30, 'hazard', n=4); s.tube([(15.6, 17.4, 13.6), (22.0, 20.4, 8.0)], .08, 'steel', n=3); s.tube([(22.0, 20.4, 8.0), (22.0, 13.0, 8.0)], .07, 'steel', n=3); s.box((22.0, 12.2, 8.0), (1.9, 1.5, 1.9), 'plank'); [s.box((22.0 + q * .8, 12.2, 8.0), (.2, 1.6, 2.0), 'dark') for q in (-1, 1)]
    [boulder(s, vec(*p), (q, q * .8, q), k + 90) for k, (p, q) in enumerate((((-11.6, 0, 2.6), 1.2), ((14.8, 0, 2.8), 1.3), ((-4.4, 8.2, 3.6), .9)))]


@prop(F, 64, ground=None, reach=1)
def Root(s):
    """What Iron0 and Iron1 stand on, y 0 down to -1 (the game stretches it to the chasm's floor): it narrows under the head, hooped where it cracked, and spreads where it stands."""
    mats(s, 99); g = np.random.default_rng(140); n = 16; J = g.uniform(.90, 1.10, n); rows = []
    for y, w in ((0, 1.02), (-.04, 1.05), (-.10, .95), (-.13, 1.0), (-.21, .86), (-.24, .92), (-.34, .78), (-.37, .84), (-.48, .74), (-.51, .82), (-.62, .76), (-.65, .86), (-.78, .84), (-.81, .95), (-.93, 1.02), (-1, 1.16)):
        j = J * g.uniform(.96, 1.04, n); rows.append([(.8 + 19.6 * w * j[k] * math.cos(k * TAU / n), y, 13.0 + 12.6 * w * j[k] * math.sin(k * TAU / n)) for k in range(n)])
    s.rings(rows, 'trock', cap0='trock', cap1=False, crease=14)
    for y, w in ((-.225, .93), (-.495, .85), (-.80, .97)): s.rings([[(.8 + (19.6 * w * 1.09 + b) * math.cos(k * TAU / n), y + a, 13.0 + (12.6 * w * 1.09 + b) * math.sin(k * TAU / n)) for k in range(n)] for a, b in ((-.010, -1.6), (-.010, .5), (.010, .5), (.010, -1.6))], 'iron', cap0=False, cap1=False, crease=20)
    for a in (-2.2, -1.1, .3):          # girders down it (level all the way: anything that leans is drawn out with the height)
        x, z = .8 + 19.4 * math.cos(a), 13 + 12.4 * math.sin(a); s.rings([s.ring((.8 + (x - .8) * w, y, 13 + (z - 13) * w), 1.0, 1.0, 6) for y, w in ((-.002, 1.06), (-.3, .95), (-.62, .90), (-1, 1.16))], 'rust', cap0=False, crease=20)


@prop(F, 64, n=3, ground=None, reach=7)
def Scarp(s, i):
    """A stretch of cliff for the edge of a borough, 24 m along and 24 deep (y 0 to -24), standing out up to 3 m towards -z from a line it always comes back to at its ends, its top and its foot:
    0 beds of rock and a cleft, 1 with an iron buttress and a girder, 2 with a pipe down it and a hole where somebody has moved in. @Rock."""
    mats(s, 6.0); g = np.random.default_rng(150 + i); X = np.linspace(-12, 12, 11); X[1:-1] += g.uniform(-.7, .7, 9); Y = [0, -.9, -3.4, -4.2, -7.0, -8.0, -11.2, -12.0, -15.0, -16.2, -19.4, -20.2, -23.0, -24]; col = g.uniform(.7, 3.0, 11); col[g.integers(3, 8)] = .1
    def z(a, b):
        if a in (0, 10): return .5 if 0 < b < 13 else 0.0
        return -(col[a] * (.72 if b % 2 else 1.12) + g.uniform(-.25, .35)) if 0 < b < 13 else 0.0
    V = np.array([[(X[a] + (g.uniform(-.4, .4) if 0 < a < 10 else 0), Y[b] + (g.uniform(-.35, .35) if 0 < b < 13 and 0 < a < 10 else 0), z(a, b)) for a in range(11)] for b in range(14)])
    j = len(s.f); s.mesh(V.reshape(-1, 3), [(b * 11 + a, b * 11 + a + 1, (b + 1) * 11 + a + 1, (b + 1) * 11 + a) for b in range(13) for a in range(10)], 'trock', orient=False, crease=14); s.floose[j:] = [False] * (len(s.f) - j)          # (it only has the one side)
    if i == 1:
        for x in (-6.0, 5.4): s.box((x, -12, -2.9), (1.5, 24, 1.5), 'rust'); [s.box((x, y, -3.1), (2.1, .7, 2.0), 'iron') for y in (-2, -9, -16, -22.6)]; rivets(s, [(x + q * .5, y, -3.75) for y in (-5, -7, -11.5, -14, -18.5, -20.5) for q in (-1, 1)], .16)
        s.tube([(-6.0, -4.2, -3.2), (5.4, -14.0, -3.2)], .34, 'iron', n=4); s.tube([(-6.0, -14.0, -3.0), (5.4, -4.2, -3.0)], .34, 'iron', n=4); s.blob((-.3, -9.1, -3.4), (.9, .9, .4), 'brass', n=8, k=3)
    if i == 2:
        s.tube(bend([(-7.4, 0, -2.6), (-7.2, -6, -3.4), (-8.4, -13, -3.2), (-6.8, -19, -3.4), (-7.2, -24, -2.6)], 11), .62, 'cu', n=7, crease=30); [s.belt((x, y, z_), .70, .70, .6, .16, 'iron', n=7) for x, y, z_ in ((-7.3, -3.6, -3.1), (-7.9, -10.2, -3.35), (-7.5, -16.6, -3.35))]
        s.rings([[(4.2 + 2.6 * w * math.cos(a), -9.4 + 2.3 * w * math.sin(a), z_) for a in np.arange(9) * TAU / 9] for z_, w in ((-1.0, 1.3), (-3.4, 1.22), (-3.5, 1.0), (-2.2, .86))], ['trock', 'trock', 'ink'], cap0=False, cap1='ink', crease=14); s.box((4.0, -10.2, -2.6), (1.4, 1.7, .5), 'glow'); s.box((4.0, -10.2, -2.9), (.12, 1.7, .1), 'dark'); s.box((4.2, -11.7, -4.1), (5.6, .26, 2.0), 'plank'); [s.tube([(4.2 + q * 2.4, -11.8, -4.9), (4.2 + q * 2.2, -14.4, -2.4)], .14, 'dark', n=4) for q in (-1, 1)]; [s.tube([(4.2 + q, -11.7, -4.95), (4.2 + q, -10.7, -4.95)], .07, 'dark', n=3) for q in (-2.6, -.9, .9, 2.6)]; s.tube([(1.6, -10.7, -4.95), (6.8, -10.7, -4.95)], .08, 'wood', n=3)
        [s.tube([(7.6 + q, -11.6, -3.4), (7.4 + q, -23.6, -3.2)], .07, 'wood', n=3) for q in (-.35, .35)]; [s.tube([(7.2, y, -3.35), (7.95, y, -3.35)], .05, 'wood', n=3) for y in np.arange(-23, -12, 1.1)]


@prop(F, 64, n=3, ground=None, reach=7)
def Ridge(s, i):
    """The back of the rock that joins a borough to the town (the tunnel runs inside it): 24 m of it along z, 22 across, its shoulders at y 0 where the cliffs either side come up to: 0 blades of stone leaning with the draught,
    1 an iron hoop over it, a shack bolted on and its chimney, 2 a great cog somebody left up there and the pipe that went with it. @Rock, @Top; Glow."""
    mats(s, 7.0); g = np.random.default_rng(170 + i); X = (-11, -10.2, -8.0, -6.4, -3.2, 0, 3.4, 6.2, 8.2, 10.4, 11); H = (0, 1.7, 2.4, 5.0, 6.2, 7.4, 6.4, 4.4, 2.6, 1.5, 0); Z = np.linspace(-12, 12, 8); n, m = len(X), len(Z)
    V = np.array([[(X[b] + (g.uniform(-.7, .7) if 0 < b < n - 1 and 0 < a < m - 1 else 0), H[b] + (g.uniform(-1.3, 1.5) * (.4 + H[b] / 8) if 0 < b < n - 1 and 0 < a < m - 1 else 0), Z[a] + (g.uniform(-.9, .9) if 0 < a < m - 1 and 0 < b < n - 1 else 0)) for b in range(n)] for a in range(m)])
    j = len(s.f); s.mesh(V.reshape(-1, 3), [(a * n + b, (a + 1) * n + b, (a + 1) * n + b + 1, a * n + b + 1) for a in range(m - 1) for b in range(n - 1)], 'trock', orient=False, crease=14); s.floose[j:] = [False] * (len(s.f) - j)
    B = lambda x, z, h, r, lx, sd: horn(s, [(x, np.interp(x, X, H) - 2.0, z), (x + lx * .2, np.interp(x, X, H) + h * .4, z + .2), (x + lx * .55, np.interp(x, X, H) + h * .75, z), (x + lx, np.interp(x, X, H) + h, z - .3)], [(0, r * 1.3), (.35, r), (.7, r * .6), (1, .1)], sd, 8, 6, step=.18, lean=.6)
    if i == 0:
        for q in ((-2.0, -6.0, 9.0, 2.6, 2.6, 171), (2.4, 0.5, 11.5, 3.0, 3.2, 172), (-4.6, 5.8, 7.0, 2.2, 1.8, 173), (6.4, 7.4, 5.0, 1.7, 1.6, 174), (-7.6, -1.0, 4.4, 1.5, 1.0, 175)): B(*q)
        [boulder(s, vec(x, y, z), (r, r * .8, r), k + 176) for k, (x, y, z, r) in enumerate(((7.6, 2.6, -5.0, 1.7), (-8.4, 2.0, 8.0, 1.5)))]
    elif i == 1:
        for z in (-5.2, 6.4): P = [(x * 1.03, np.interp(x, X, H) + .9 + .5 * math.cos(x * .14), z) for x in np.linspace(-11, 11, 13)]; s.rings([[p + vec(0, y, w) for p in (vec(*q) for q in P)] for y, w in ((-1.6, -.7), (.25, -.7), (.25, .7), (-1.6, .7))], 'iron', closed=False, cap0=False, cap1=False, crease=20); rivets(s, [vec(*q) + (0, .3, 0) for q in P[1:-1:2]], .22)
        perch(s, (3.6, 6.0, .6), 90, 3.6, 3.0, 1, wall='rust', roof='iron', legs=0, seed=9); perch(s, (-5.8, 4.4, 1.2), -90, 3.0, 2.8, 2, wall='rust', roof='iron', legs=0, seed=10); stack(s, (.2, 6.4, 2.6), 7.0, .7, 'rust', (.4, .2)); B(-2.0, -9.0, 6.0, 1.9, 1.4, 178); B(6.0, 9.6, 5.0, 1.6, -1.2, 179)
    else:
        with s.at((-1.0, 9.4, -1.0), (0, 26, 9)):
            n2 = 12; O = [(r * math.sin(a), r * math.cos(a)) for k in range(n2) for a, r in ((TAU * (k - .20) / n2, 4.6), (TAU * (k - .13) / n2, 5.5), (TAU * (k + .13) / n2, 5.5), (TAU * (k + .20) / n2, 4.6))]; I = [(3.7 * math.sin(a), 3.7 * math.cos(a)) for a in np.linspace(0, TAU, len(O) + 1)[:-1]]; c = len(O); W = [(x, y, z) for z in (-.5, .5) for R_ in (O, I) for x, y in R_]
            s.mesh(np.array(W), [f for k in range(c) for q in ((k + 1) % c,) for f in ((k, k + c, q + c, q), (2 * c + k, 2 * c + q, 3 * c + q, 3 * c + k), (k, q, 2 * c + q, 2 * c + k), (c + k, 3 * c + k, 3 * c + q, c + q))], 'rust', crease=24); [s.box((0, 0, 0), (7.6, .8, .6), 'rust', rot=(0, 0, 60 * k)) for k in range(3)]; s.tube([(0, 0, -1.0), (0, 0, 1.0)], .95, 'iron', n=8)
        s.tube(bend([(5.0, 4.0, -12.5), (5.6, 6.2, -7.0), (6.4, 5.2, -1.0), (5.2, 6.6, 5.0), (5.0, 4.0, 12.5)], 11), .7, 'cu', n=7, crease=30); [s.belt((x, y, z), .8, .8, .5, .18, 'iron', n=7, tilt=(90, 0, 0)) for x, y, z in ((5.6, 6.0, -6.6), (6.1, 5.4, .6), (5.3, 6.4, 5.6))]; B(-6.4, 7.0, 6.0, 1.9, 1.6, 180); B(3.0, 8.4, 6.4, 1.8, -1.4, 181)
