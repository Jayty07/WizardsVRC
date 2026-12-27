"""The castle's odds and ends, where one thing had been made to do for everywhere: the great mirrors' frames, plants that can't keep still, potters' wheels and kilns, booths, statues, graves, ice and
drifts of snow, eggs that hold the night (family Hall)."""
import math

import numpy as np

from fine import *
from hall_cafe import CAKE
from hall_elements import FORGE, FROST
from hall_kit import *
from hall_signs import crescent_
from hall_spirits import SAGA, TOMB
from hall_suites import NIGHT, ROSE, SEAG, STAR
from hall_suites2 import HEART_
from hall_theatre import PLAY, mask
from hall_tree import TREE, birds_, twigs
from hall_upper import ARTS, HAIL, SKYB
from hall_mirrors import SWAN
from props import prop


# ------------------------------------------------------------------ the great mirrors
def frame_(s, w, h, r, mat, lip='gold', corner=.22, n=5):
    """A moulding round a glass 2w x 2h whose middle's at the origin; what's behind the glass. Returns the path of its middle."""
    a, b = w + r * .72, h + r * .72; P = [(a, 0.)]
    for q, g, t in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        P += [(q * (a - corner) + corner * math.cos(math.radians(t + u)), g * (b - corner) + corner * math.sin(math.radians(t + u))) for u in np.linspace(0, 90, n)]
    P.append(P[0]); s.tube([(x, y, .02) for x, y in P], r, mat, n=8, crease=60, flat=(1, .72)); e = [(q * w, g * h) for q, g in ((1, 1), (-1, 1), (-1, -1), (1, -1), (1, 1))]
    [s.tube([(*p, .035), (*q, .035)], .030, lip, n=6) for p, q in zip(e, e[1:])]; [ball(s, (*p, .035), .036, lip, n=7, k=5) for p in e[:4]]; block(s, (0, 0, -.088), (2 * w + r, 2 * h + r, .11), 'darkx', .010); return P


def along(P, n, t0=0.0):
    """n places evenly round a closed path, and which way is out of it."""
    P = np.array(P, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); out = []
    for k in range(n):
        u = ((k + t0) / n % 1) * L[-1]; p = np.array([np.interp(u, L, P[:, 0]), np.interp(u, L, P[:, 1])]); q = np.array([np.interp((u + .02) % L[-1], L, P[:, 0]), np.interp((u + .02) % L[-1], L, P[:, 1])]) - p; q /= np.linalg.norm(q) + 1e-9; out.append((p, np.array([q[1], -q[0]])))
    return out


@prop('Hall', n=10, ground=None)
def GreatFrame(s, i):
    """A great tall mirror's frame, its glass 2.4 x 3.4: 0 to 3 for the Hall of Mirrors (swans, the moon's month, butterflies on ribbon, frost), 4 the castle's arms, 5 the great tree's, 6 to 9 one for each suite."""
    W = (SWAN, SWAN, SWAN, SWAN, HAIL, TREE, NIGHT, ROSE, SEAG, STAR)[i]; W.on(s); w, h = 1.2, 1.7; q_ = np.random.default_rng(i)
    if i == 0:                                 # two swans, whose necks make the top of it
        s.paint('swan', 'plain', C('#fbf8ff'), brush=.08); s.paint('swanl', 'leaf', C('#f4f0ff'), color2=C('#ffffff'), veins=False); frame_(s, w, h, .13, 'silver')
        for k, q in enumerate((-1, 1)):
            j = s.joint('Swan%d' % k, (q * .95, 1.86, .06)); s.move(j, 5.4, None, k * 2.7, rz=[0, q * 1.6, 0, q * -1.6]); ball(s, (q * .98, 1.94, .08), (.36, .19, .15), 'swan', n=15, k=9, bone=j); cane(s, [(q * .72, 1.96, .10), (q * .50, 2.16, .12), (q * .54, 2.46, .12), (q * .28, 2.56, .12), (q * .13, 2.42, .12)], [(0, .11), (.5, .060), (1, .052)], 'swan', 18, 9, bone=j); ball(s, (q * .125, 2.40, .12), (.070, .062, .058), 'swan', n=10, k=7, bone=j); s.tube([(q * .085, 2.375, .13), (q * .035, 2.30, .14)], [.030, .010], 'gold', n=6, bone=j); ball(s, (q * .115, 2.415, .172), .013, 'ink', n=6, k=4, bone=j); [blade(s, (q * (.86 + .06 * m), 1.98 + .03 * m, .18), (q * (1.30 + .06 * m), 2.10 + .12 * m, .10), .20, 'swanl', .12, j, n=4) for m in range(3)]
            [layers(s, sized(loop([(0, -1), (.5, 0), (0, 1), (-.5, 0)], 2), .10, .20), [(0, 0), (.01, .03), (.03, .04)], 'gold', (q * 1.294, y, .100), crease=70) for y in (-1.1, 0, 1.1)]
        layers(s, sized(HEART_, .11), [(0, -.02), (.01, .02), (.03, .04)], 'gem', (0, 2.10, .06)); s.tube([(0, 1.86, .04), (0, 2.06, .06)], .024, 'gold', n=6); s.fx('feathers', (0, 2.3, .2), n=2, spread=.8, rise=1.6)
    elif i == 1:                               # the moon, all the way round and back again
        s.paint('lune', 'glow', C('#dfe4ff'), hot=C('#ffffff')); P = frame_(s, w, h, .12, 'darkx', 'silver', .5)
        for k, (p, o) in enumerate(along(P, 16, .5)):
            f = k / 16; ball(s, (*p, .115), (.115, .115, .030), 'accent', n=14, k=5); x = 1 - abs(2 * f - 1); d = (-1 if f < .5 else 1)
            if x > .08:
                ball(s, (p[0] + d * .100 * (1 - x) * .9, p[1], .135), (max(.02, .100 * x), .098, .026), 'lune', n=12, k=5)
        m = s.joint('Moon', (0, 1.96, .06)); s.move(m, 6.0, None, rz=[0, 5, 0, -5]); board(s, crescent_(.30), .12, 'lune', (.02, 2.12, .06), (0, 0, 62), .03, bone=m); s.tube([(.03, 1.86, .06), (.03, 2.14, .06)], .012, 'gold', n=5, bone=m); layers(s, sized(star(1, .5, 5), .12), [(0, -.02), (.01, .03)], 'gold', (.03, 2.20, .06), bone=m); s.tube([(0, 1.80, .04), (0, 1.90, .06)], .05, 'silver', n=8); s.fx('stars', (0, 1.9, .2), n=3, spread=1.2, rise=.5, size=.08)
    elif i == 2:                               # ribbon wound round it, and butterflies who think it's flowers
        P = frame_(s, w, h, .11, 'gold', 'silver', .34); cs = ('cloth', 'cloth2', 'accent'); L = along(P, 60); s.tube([(*(p + o * .10 * math.sin(k * 1.05)), .05 + .11 * math.cos(k * 1.05)) for k, (p, o) in enumerate(L + L[:1])], .040, 'cloth2', n=6, flat=(1.6, .5), crease=80)
        for k, (p, o) in enumerate(along(P, 9, .3)):
            t = math.degrees(math.atan2(-o[0], o[1])); j = s.joint('Fly%d' % k, (*(p + o * .05), .14)); s.tube([(*p, .06), (*(p + o * .05), .15)], .008, 'gold', n=4)
            for q in (-1, 1):
                g = s.joint('Wing%d%d' % (k, q > 0), (*(p + o * .05), .15), j); s.move(g, 1.8 + .2 * (k % 4), .9, k * .41, ry=[0, q * -48, 0, q * -40, 0])
                with s.at((*(p + o * .05), .15), (0, 0, t + 12 * (-1) ** k), bone=g):
                    board(s, [(q * x, y) for x, y in loop([(.0, .01), (.10, .13), (.17, .10), (.13, .02), (.12, -.07), (.05, -.10)], 2)][::q], .010, cs[k % 3], bevel=.002); ball(s, (q * .10, .06, .006), (.022, .026, .006), 'trim', n=7, k=3)
            with s.at((*(p + o * .05), .15), (0, 0, t + 12 * (-1) ** k), bone=j):
                s.tube([(0, -.08, .004), (0, .07, .006)], [.006, .013], 'ink', n=5)
        [layers(s, loop([(0, 0), (q * .34, .20), (q * .42, .02), (q * .30, -.10)], 4)[::q], [(0, -.02), (.02, .03)], 'cloth2', (0, 1.88, .10), crease=70) for q in (-1, 1)]; ball(s, (0, 1.88, .12), (.09, .08, .06), 'cloth2', n=11, k=7); [s.sheet(lambda u, v, q=q: np.array([q * (.05 + .30 * v) + (u - .5) * .10, 1.86 - .42 * v + .03 * math.sin(v * 7), .10 + .03 * math.sin(v * 5)]), 3, 6, .016, 'cloth2', crease=60) for q in (-1, 1)]; s.fx('sparkle', (0, 1.6, .2), n=3, spread=1.2, rise=.5)
    elif i == 3:                               # frost, that grew in from the corners
        s.paint('icy', 'glass', C('#c0ecff'), glow=.5); s.paint('rime', 'plain', C('#f0faff'), brush=.12); P = frame_(s, w, h, .11, 'silver', 'icy', .12)
        for k, (p, o) in enumerate(along(P, 44, .2)):
            d = o + np.array([o[1], -o[0]]) * q_.uniform(-.7, .7); L = q_.uniform(.10, .26) * (1.7 if min(abs(abs(p[0]) - 1.28), .3) + min(abs(abs(p[1]) - 1.78), .3) < .25 else 1); z = q_.uniform(.04, .13); s.tube([(*(p - d * .05), .03), (*(p + d * L), z + .04)], [q_.uniform(.028, .050), .004], ('icy', 'rime', 'icy')[k % 3], n=5, crease=30)
        for q, y in ((-1, 1.42), (1, -1.42), (1, 1.42), (-1, -1.42)):
            c = np.array([q * 1.30, y, .14])
            for a in range(6):
                d = np.array([math.cos(a * TAU / 6 + .3), math.sin(a * TAU / 6 + .3), 0]); p = np.array([-d[1], d[0], 0]); s.tube([c, c + d * .20], [.015, .008], 'rime', n=5); [s.tube([c + d * .11, c + d * .16 + p * g * .055], [.010, .005], 'rime', n=4) for g in (-1, 1)]
            s.tube([(q * 1.29, y, .04), c + [0, 0, .01]], .020, 'silver', n=6)
        s.fx('snow', (0, 2.0, .2), n=7, spread=1.2, rise=3.2, size=.05); s.fx('glints', (0, .5, .15), n=3, spread=1.2, rise=1.2)
    elif i == 4:                               # the castle's: a tower either side, a star over the gate
        frame_(s, w, h, .13, 'woodt', 'gold', .10)
        for q in (-1, 1):
            turned(s, [(.13, -1.98), (.16, -1.94), (.14, -1.86), (.115, -1.78), (.115, 1.70), (.16, 1.80), (.17, 1.98), (.13, 1.99)], 'stone', at=(q * 1.42, 0, .02), n=12, crease=40); [block(s, (q * 1.42 + math.sin(a) * .14, 2.02, .02 + math.cos(a) * .14), (.07, .10, .07), 'stone', .010, (0, math.degrees(a), 0)) for a in np.linspace(0, TAU, 7)[:-1]]; turned(s, [(.15, 1.99), (.16, 2.02), (.06, 2.34), (.01, 2.52)], 'cloth', at=(q * 1.42, 0, .02), n=12); s.tube([(q * 1.42, 2.48, .02), (q * 1.42, 2.72, .02)], .010, 'gold', n=5); f = s.joint('Flag%d' % (q > 0), (q * 1.42, 2.66, .02)); s.move(f, 2.2, None, .5 * (q > 0), ry=[0, 22, -6, 14]); s.sheet(lambda u, v, q=q: np.array([q * 1.42 - q * .30 * u, 2.70 - .15 * v * (1 - .6 * u) - .05 * u, .02 + .03 * math.sin(u * 6)]), 6, 3, .012, 'cloth2', bone=f, crease=60)
            [block(s, (q * 1.42, y, .125), (.07, .16, .03), 'pane', .008) for y in (-1.2, -.3, .6, 1.4)]; [s.ringtube((q * 1.42, y, .02), .125, .016, 'gold', n=14, k=5, rot=(90, 0, 0)) for y in (-.8, .15, 1.05)]
        P = bend([(-1.30, 1.84, .06), (-.55, 1.98, .08), (0, 2.30, .08), (.55, 1.98, .08), (1.30, 1.84, .06)], 14); s.tube(P, .065, 'gold', n=8, crease=70); board(s, [(x, y) for x, y, z in P][::-1] + [(-1.28, 1.76), (1.28, 1.76)], .05, 'cloth', (0, 0, .03), bevel=.006); t = s.joint('Star', (0, 2.02, .10)); s.move(t, 7.0, None, rz=[0, 8, 0, -8]); layers(s, sized(star(1, .48, 7), .19), [(0, -.03), (.01, .03), (.05, .055)], 'glow', (0, 2.02, .09), bone=t); s.fx('sparkle', (0, 2.05, .2), n=2, spread=.3)
    elif i == 5:                               # two boughs that met
        s.paint('acorn', 'glaze', C('#c8843a')); frame_(s, w, h, .08, 'darkx', 'gold', .16)
        for k, q in enumerate((-1, 1)):
            for m in range(2):
                P = [(q * (1.30 + .07 * math.sin(u * 9 + m * 3.1)) * (1 if u < .80 else 1 - .92 * ((u - .80) / .20) ** 1.2), -2.02 + 3.95 * min(1, u / .84) + (.0 if u < .84 else .22 * math.sin((u - .84) / .16 * 1.6)), .06 + .06 * math.cos(u * 9 + m * 3.1)) for u in np.linspace(0, 1, 22)]; s.tube(P, [(0, .085), (.8, .055), (1, .022)], ('woodt', 'darkt')[m], n=8, crease=60)
                if m == 0:
                    j = s.joint('Leaves%d' % k, (q * 1.3, 0, .1)); s.move(j, 5.0, None, k * 2.2, rz=[0, .8, 0, -.8])
                    for u in range(2, 22):
                        p = np.array(P[u]); a = q_.uniform(-1.2, 1.2); d = np.array([q * math.cos(a), math.sin(a) + .3, .45]); d /= np.linalg.norm(d); blade(s, p, p + d * q_.uniform(.16, .24), .12, 'leaf', .2, j, n=3); u % 6 == 3 and (ball(s, p + d * .08 + [0, -.06, .05], (.040, .052, .040), 'acorn', n=9, k=6, bone=j), ball(s, p + d * .08 + [0, -.02, .05], (.046, .026, .046), 'darkx', n=9, k=5, bone=j), s.tube([p, p + d * .08 + [0, .0, .05]], .010, 'darkx', n=4, bone=j))
            [s.tube([(q * 1.30, -1.98, .06), (q * (1.30 + dx), -2.10, z), (q * (1.30 + dx * 2), -2.13, z * 1.3)], [.06, .04, .015], 'darkt', n=6) for dx, z in ((-.18, .10), (.12, .12), (-.05, .20))]
        birds_(s); bird(s, (.10, 2.07, .10), .085, 'coat3', belly='cloth2', quill='quill3', name='Robin', face=-10); s.fx('leaves', (0, 2.1, .2), n=3, spread=1.1, rise=2.8)
    elif i == 6:                               # Moonrise's
        s.paint('nightf', 'plain', C('#2c2c78'), motif='star', motif_size=.20, motif_color='#dce2ff', motif_w=.6); P = frame_(s, w, h, .15, 'nightf', 'silver', .55); e = along(P, 46); s.tube([(*(p + o * .13), .03) for p, o in e + e[:1]], .026, 'silver', n=6, crease=80)
        for k, (p, o) in enumerate(along(P, 11, .25)):
            j = s.joint('Star%d' % k, (*(p + o * .13), .06)); s.move(j, 3.0 + .3 * (k % 5), None, k * .5, rz=[0, 14, 0, -14]); layers(s, sized(star(1, .46, 5), (.13, .085)[k % 2]), [(0, -.02), (.008, .02), (.03, .035)], ('silver', 'glow')[k % 2], (*(p + o * .13), .06), bone=j)
        with s.at((0, 1.98, .08)):
            board(s, crescent_(.34), .10, 'glow', (0, .12, 0), (0, 0, 90), .025); s.tube([(0, -.24, -.03), (0, -.16, 0)], .06, 'silver', n=8)
        s.fx('stars', (0, 1.0, .2), n=3, spread=1.3, rise=1.4, size=.07)
    elif i == 7:                               # Rosewood's
        s.paint('pet', 'leaf', C('#e8506a'), color2=C('#ffb0b8'), veins=False); s.paint('pet2', 'leaf', C('#ffb8b8'), color2=C('#fff4ee'), veins=False); P = frame_(s, w, h, .12, 'woodt', 'gold', .30); e = along(P, 44); s.tube([(*(p + o * (.06 + .08 * math.sin(k * .9))), .10 + .04 * math.cos(k * .9)) for k, (p, o) in enumerate(e + e[:1])], .022, 'stem', n=5, crease=80); j = s.joint('Roses', (0, 0, .1)); s.move(j, 6.0, None, rz=[0, .4, 0, -.4])
        for k, (p, o) in enumerate(e):
            c = np.array([*(p + o * (.06 + .08 * math.sin(k * .9))), .10 + .04 * math.cos(k * .9)]); a = q_.uniform(0, TAU); d = np.array([math.cos(a), math.sin(a), .55]); d /= np.linalg.norm(d); blade(s, c - d * .01, c + d * .13, .085, 'leaf', .2, j, n=3); k % 5 == 2 and flower(s, c + [0, 0, .012], (.125, .09)[k % 2], 6, ('pet', 'pet2')[k // 5 % 2], 'cloth2', (d[0] * .4, d[1] * .4, 1), j, .5, 2)
        [ball(s, (x, 1.95 + y * .5, .07), (r * 1.0, r * .8, .085), 'leafy', n=13, k=7, bone=j) for x, y, r in ((0, .06, .24), (-.34, -.02, .17), (.34, -.02, .17))]; [flower(s, (x, 1.95 + y, .14), r, 7, m, 'cloth2', (x, .3, 1), j, .5, 2) for x, y, r, m in ((0, .10, .24, 'pet'), (-.34, -.02, .17, 'pet2'), (.34, -.02, .17, 'pet2'))]; [blade(s, (q * .3, 1.93, .10), (q * .66, 2.10, .06), .16, 'leaf', .2, j) for q in (-1, 1)]; s.fx('petals', (0, 2.0, .2), n=4, spread=1.2, rise=3.2, colour='#ff8a9a')
    elif i == 8:                               # Seaglass's
        s.paint('coral', 'velvet', C('#ff7a6a')); s.paint('shelly', 'glaze', C('#ffd0c0')); s.paint('shelli', 'marble', C('#fff4f0')); [s.paint('sea%d' % k, 'glass', C(c), glow=.5) for k, c in enumerate(('#5ae0c8', '#5ab0f0', '#a8f0a0'))]; P = frame_(s, w, h, .13, 'woodt', 'gold', .16); e = along(P, 52); s.tube([(*(p + o * .02), .10 + .010 * (k % 2)) for k, (p, o) in enumerate(e + e[:1])], .030, 'rope', n=6, crease=80)
        for k, (p, o) in enumerate(along(P, 26, .4)):
            t = math.degrees(math.atan2(-o[0], o[1])); c = p + o * .06
            if k % 4 == 0:
                scallop(s, .19, 'shelly', 7, 150, .14, .05, .025, .02, 'shelli', (0, 0, t), (*(p - o * .03), .13))
            elif k % 4 == 2:
                layers(s, sized(loop(star(1.0, .46, 5), 2), .13), [(0, -.03), (.02, .02), (.05, .035)], 'coral', (*c, .10), (0, 0, k * 17), crease=70)
            else:
                ball(s, (*c, .11), (.062, .050, .040), 'sea%d' % (k // 2 % 3), n=9, k=6, rot=(0, 0, k * 31))
        scallop(s, .46, 'shelly', 9, 160, .14, .05, .04, .05, 'shelli', (-6, 0, 0), (0, 1.80, .10)); j = s.joint('Pearl', (0, 1.90, .13)); s.move(j, 5.0, None, ry=[0, 360]); ball(s, (0, 1.90, .13), .095, 'glow', n=12, k=8, bone=j); s.fx('bubbles', (0, 1.5, .2), n=4, spread=1.2, rise=.8, size=.08)
    else:                                      # Starling's
        birds_(s); s.paint('coat7', 'fur', C('#2f3f58'), freq=20.); s.paint('quill7', 'leaf', C('#2a7a8a'), color2=C('#8a5ac8'), veins=False); P = frame_(s, w, h, .08, 'darkt', 'gold', .40); e = along(P, 40)
        for m in range(4):
            s.tube([(*(p + o * (.05 + .06 * math.sin(k * (.8 + .1 * m) + m * 1.7))), .06 + .06 * math.cos(k * (.8 + .1 * m) + m * 1.7)) for k, (p, o) in enumerate(e)] + [(*(e[0][0] + e[0][1] * .05), .06)], .026 - .003 * m, ('woodx', 'darkx', 'palex', 'woodt')[m], n=5, crease=70)
        for k in range(26):
            p, o = e[int(q_.integers(40))]; d = o + np.array([o[1], -o[0]]) * q_.uniform(-1, 1); s.tube([(*p, .06), (*(p + d * .16), .12), (*(p + d * .28), .10)], [.014, .010, .004], ('woodx', 'darkx')[k % 2], n=4)
        [blade(s, (q * .10 * m, 1.84, .10), (q * (.12 + .20 * m), 2.34 - .10 * m, .06), .17, ('quill7', 'cloth2', 'accent')[m % 3], .1, n=4, up=(0, 0, 1)) for m in range(4) for q in (-1, 1) if m or q > 0]; layers(s, sized(star(1, .48, 5), .13), [(0, -.02), (.01, .04)], 'glow', (0, 1.90, .14)); [bird(s, (x, y, .10), .080, 'coat7', belly='coat7', quill='quill7', name='Star%d' % k, face=f, tail=.7) for k, (x, y, f) in enumerate(((-.80, 1.838, 20), (.70, 1.838, -24), (.98, 1.816, -10)))]; s.fx('feathers', (0, 2.0, .2), n=2, spread=1.1, rise=2.8, colour='#5a7ab0'); s.fx('notes', (.8, 2.2, .2), n=1, near=3.0)


@prop('Hall', n=3, ground=None)
def WideFrame(s, i):
    """A great wide mirror's frame, its glass 6 x 3.2: 0 doves with a garland, 1 a line of dancers in neon, 2 a pair of seahorses in the kelp."""
    (SWAN, SKYB, SEAG)[i].on(s); w, h = 3.0, 1.6; q_ = np.random.default_rng(20 + i); P = frame_(s, w, h, .14, ('silver', 'darkx', 'woodt')[i], 'gold', .30)
    if i == 0:
        s.paint('dove', 'plain', C('#fdfbff'), brush=.08); s.paint('pet', 'leaf', C('#f0a0d0'), color2=C('#fff0f8'), veins=False); G = [(x, 1.80 + .16 * math.cos(x * 2.3) - .10, .14) for x in np.linspace(-2.7, 2.7, 24)]; s.tube(G, .026, 'stem', n=5, crease=70); j = s.joint('Garland', (0, 1.8, .1)); s.move(j, 6.0, None, rz=[0, .3, 0, -.3])
        for k, p in enumerate(G):
            p = np.array(p); [blade(s, p, p + [q_.uniform(-.10, .10), q * .13, .05], .08, 'leaf', .2, j, n=2) for q in (-1, 1)]; k % 3 == 1 and flower(s, p + [0, 0, .02], .10, 6, 'pet', 'gold', (0, .2, 1), j, .4, 1)
        for k, q in enumerate((-1, 1)):
            d = s.joint('Dove%d' % k, (q * .52, 1.92, .12)); s.move(d, 4.0, None, k * 1.4, rz=[0, q * 3, 0, q * -3]); ball(s, (q * .50, 2.02, .12), (.26, .14, .13), 'dove', n=14, k=8, bone=d); ball(s, (q * .22, 2.16, .12), (.095, .085, .080), 'dove', n=11, k=7, bone=d); s.tube([(q * .30, 2.06, .12), (q * .24, 2.14, .12)], [.10, .07], 'dove', n=9, bone=d); s.tube([(q * .14, 2.15, .12), (q * .055, 2.12, .13)], [.026, .008], 'gold', n=6, bone=d); ball(s, (q * .20, 2.18, .19), .014, 'ink', n=6, k=4, bone=d); [blade(s, (q * .74, 2.02, .12), (q * (1.06 + .03 * m), 2.02 + .10 * (m - 1), .10), .14, 'dove', .05, d, n=3) for m in range(3)]
            g = s.joint('DWing%d' % k, (q * .48, 2.10, .14), d); s.move(g, 5.2, .9, k * .6, rz=[0, q * -22, 0, q * -16, 0]); [blade(s, (q * .46, 2.08, .16), (q * (.72 + .10 * m), 2.52 - .11 * m, .10), .18, 'dove', .1, g, n=4) for m in range(4)]
        layers(s, sized(HEART_, .13), [(0, -.02), (.01, .02), (.04, .045)], 'gem', (0, 2.08, .14)); s.tube([(0, 1.72, .06), (0, 2.0, .13)], .022, 'gold', n=6); s.fx('petals', (0, 1.9, .2), n=5, spread=2.6, rise=3.0)
    elif i == 1:                               # tubes of light, bent into people having a better time than you
        s.paint('neon', 'glow', C('#ff6ac8'), hot=C('#fff0fa')); s.paint('neon2', 'glow', C('#5ae0ff'), hot=C('#f0ffff')); e = along(P, 60); s.tube([(*(p + o * .10), .10) for p, o in e + e[:1]], .024, 'neon2', n=6, crease=80)
        for k in range(7):
            x = -2.52 + .84 * k; m = ('neon', 'neon2')[k % 2]; j = s.joint('Dancer%d' % k, (x, 1.86, .12)); s.move(j, 1.8, None, k * .26, rz=[0, 9, 0, -9]); a = (1, -1)[k % 2]
            [s.tube(bend(p, 6), .020, m, n=6, bone=j) for p in ([(x, 2.30, .13), (x + .03 * a, 2.16, .13), (x, 2.02, .13)], [(x, 2.02, .13), (x - .12, 1.93, .13), (x - .10, 1.76, .10)], [(x, 2.02, .13), (x + .13 * a, 1.96, .13), (x + .20 * a, 1.80, .10)], [(x, 2.26, .13), (x - .13, 2.34 * 1.0, .13), (x - .17, 2.48, .13)], [(x, 2.26, .13), (x + .14, 2.20, .13), (x + .16, 2.36 - .16 * (k % 3 == 0), .13)])]; ball(s, (x, 2.39, .13), .060, m, n=11, k=7, bone=j); s.tube([(x, 2.29, .13), (x, 2.35, .13)], .016, m, n=5, bone=j)
        s.fx('notes', (0, 2.2, .2), n=3, spread=2.4, rise=.4)
    else:
        s.paint('kelp', 'leaf', C('#3a9a6a'), color2=C('#a0e08a'), veins=False); s.paint('horse', 'velvet', C('#ff9a6a')); s.paint('horse2', 'plain', C('#ffd8a8')); s.paint('shelly', 'glaze', C('#ffd0c0')); s.paint('shelli', 'marble', C('#fff4f0')); [s.paint('sea%d' % k, 'glass', C(c), glow=.5) for k, c in enumerate(('#5ae0c8', '#5ab0f0', '#a8f0a0'))]
        for k in range(9):                     # shells and bottle glass along the top and the bottom
            x = -2.4 + .6 * k; [scallop(s, .22 if q > 0 else .16, 'shelly', 7, 150, .14, .05, .025, .03, 'shelli', (0, 0, 0 if q > 0 else 180), (x, q * 1.70, .10)) if (k + (q > 0)) % 2 else ball(s, (x, q * 1.72, .13), (.075, .060, .050), 'sea%d' % (k % 3), n=9, k=6) for q in (-1, 1)]
        for k, q in enumerate((-1, 1)):        # kelp up the ends, and who lives in it
            for m in range(5):
                x = q * (2.92 + .13 * m); j = s.joint('Kelp%d%d' % (k, m), (x, -1.70, .10)); s.move(j, 5.0 + .4 * m, None, k * 1.3 + m * .5, rz=[0, 1.6, 0, -1.6]); P = [(x + .07 * math.sin(u * 7 + m), -1.72 + (2.4 + .35 * (m % 3)) * u, .13 + .05 * (m % 2)) for u in np.linspace(0, 1, 9)]; s.tube(P, [(0, .022), (1, .010)], 'kelp', n=5, bone=j); [blade(s, P[u], np.array(P[u]) + [.17 * (-1) ** u, .15, .05], .075, 'kelp', .2, j, n=3) for u in range(1, 9)]
            h = s.joint('Horse%d' % k, (q * 3.10, .72, .22)); s.move(h, 4.4, None, k * 2.0, y=[0, .05, 0, -.05], rz=[0, q * 4, 0, q * -4]); Q = [(q * 3.10, 1.16, .24), (q * 3.22, .98, .24), (q * 3.20, .70, .24), (q * 3.06, .48, .24), (q * 3.06, .28, .24), (q * 3.18, .20, .24), (q * 3.24, .30, .24), (q * 3.17, .35, .24)]; cane(s, Q, [(0, .080), (.32, .125), (.55, .075), (1, .020)], 'horse', 24, 10, bone=h); ball(s, (q * 3.07, 1.22, .24), (.105, .095, .085), 'horse', n=12, k=7, bone=h); s.tube([(q * 3.00, 1.20, .24), (q * 2.84, 1.15, .24)], [.044, .034], 'horse', n=8, bone=h); ball(s, (q * 3.05, 1.255, .315), (.026, .026, .016), 'eyew', n=8, k=5, bone=h); ball(s, (q * 3.045, 1.255, .328), (.013, .013, .010), 'ink', n=6, k=4, bone=h); [s.tube([(q * (3.05 + .045 * m), 1.27 - .02 * m, .24), (q * (3.06 + .085 * m), 1.42 - .05 * m, .24)], [.026, .003], 'horse2', n=5, bone=h) for m in range(3)]; ball(s, (q * 3.11, .74, .27), (.070, .20, .095), 'horse2', n=11, k=7, bone=h); [blade(s, (q * 3.27, .82, .24), (q * 3.46, .92 - .10 * m, .24), .12, 'horse2', .1, h, n=2, up=(0, 0, 1)) for m in range(2)]; s.tube([(q * 3.12, .70, .02), (q * 3.12, .70, .24)], .030, 'gold', n=6)
        s.fx('bubbles', (0, .2, .25), n=8, spread=2.8, rise=2.2, size=.10)


# ------------------------------------------------------------------ plants that can't keep still
@prop('Hall', n=6, solid=.7)
def Dancer(s, i):
    """A plant that's heard there's music: 0 a sunflower in dark glasses, 1 three bellflowers who only know the one song, 2 a flytrap with maracas, 3 a round cactus in a bow tie, 4 tulips in a chorus line, 5 a toadstool with a tambourine."""
    TREE.on(s); q_ = np.random.default_rng(i); s.paint('potc', 'glaze', C(('#d8604a', '#5a7ae0', '#e0a030', '#8a5ac8', '#3aa08a', '#c8486a')[i]), motif=('dots', 'moon', 'checks', 'star', 'petal', 'scallops')[i], motif_size=.09, motif_color='#fff0d0', around=8); s.paint('pet', 'leaf', C(('#ffc02a', '#7a6af0', '#ff6a8a', '#ff7ac0', '#ff5a6a', '#ffffff')[i]), color2=C(('#ffe880', '#c8c0ff', '#ffc0d0', '#ffd0f0', '#ffc05a', '#ffffff')[i]), veins=False); s.paint('green', 'leaf', C('#5fae48'), color2=C('#a0dc70'), veins=False)
    P_ = s.joint('Pot', (0, 0, 0)); s.move(P_, 2.4, .8, rz=[0, 3, -3, 2, 0]); s.move(P_, .8, None, near=2.8, rz=[0, 4, 0, -4]); turned(s, [(.17, 0), (.20, .02), (.25, .30), (.29, .32), (.295, .38), (.25, .385), (.24, .33)], 'potc', n=20, bone=P_); turned(s, [(.242, .335), (.01, .355)], 'soil', n=16, bone=P_); sway_ = lambda n, at, every, sh, by, parent=P_: (s.joint(n, at, parent), s.move(n, every, None, sh, rz=[0, by, 0, -by], tall=[1, .97, 1.02, .97]), s.move(n, .8, None, near=2.8, rz=[0, by * 1.6, 0, -by * 1.6], tall=[1, .93, 1.04, .93]))
    if i == 0:
        sway_('Stem', (0, .34, 0), 1.6, 0, 7); s.tube(bend([(0, .33, 0), (.05, .70, .02), (-.02, 1.02, 0), (.0, 1.24, .02)], 8), [(0, .036), (1, .026)], 'stem', n=8, bone='Stem'); [blade(s, (.03, .62 + .1 * k, 0), (q * .36, .74 + .10 * k, .10), .18, 'green', .3, 'Stem') for k, q in enumerate((-1, 1))]; s.joint('Face', (0, 1.24, .03), 'Stem'); s.look('Face', 5.0, 40, 12); s.move('Face', 1.6, None, .4, rz=[0, 9, 0, -9])
        for l in range(2):
            for k in range(14):
                a = TAU * (k + .5 * l) / 14; d = np.array([math.cos(a), math.sin(a), 0]); blade(s, np.array([0, 1.30, .04 - .012 * l]) + d * .13, np.array([0, 1.30, .09 - .05 * l]) + d * (.31 + .02 * l), .105, 'pet', .08, 'Face', n=2, up=(0, 0, 1))
        ball(s, (0, 1.30, .05), (.165, .165, .060), 'darkx', n=18, k=8, bone='Face'); [layers(s, sized(loop([(-1, .6), (1, .6), (.9, -.5), (0, -.8), (-.9, -.5)], 2), .058, .044), [(0, 0), (.004, .014)], 'ink', (q * .066, 1.325, .105), bone='Face') for q in (-1, 1)]; s.tube([(-.13, 1.35, .10), (.13, 1.35, .10)], .010, 'ink', n=5, bone='Face'); s.tube(bend([(-.07, 1.24, .105), (0, 1.205, .11), (.07, 1.24, .105)], 6), .011, 'white', n=5, bone='Face', crease=80)
    elif i == 1:
        for k, (x, z, h_, a) in enumerate(((0, -.04, 1.34, 0), (-.10, .06, 1.02, -.34), (.10, .07, 1.12, .36))):
            n = 'Bell%d' % k; sway_(n, (x * .6, .34, z), 2.0, k * .22, 8); top = np.array([x + a, .34 + (h_ - .34) * .98, z + .10]); s.tube(bend([(x * .6, .33, z), (x + a * .2, .34 + (h_ - .34) * .7, z), (x + a * .6, h_, z + .04), top], 8), [(0, .026), (1, .014)], 'stem', n=7, bone=n); h = s.joint('Cup%d' % k, top, n); s.move(h, 2.0, None, k * .22, rz=[0, 14, 0, -14], tall=[1, 1.12, .94, 1.08])
            with s.at(top, (18, a * 60, 0), bone=h):
                m = 20; s.rings([[(math.sin(TAU * u / m) * r * (1 + (.16 * math.cos(TAU * u / m * 5) if f else 0)), y - (.03 * math.cos(TAU * u / m * 5) if f else 0), math.cos(TAU * u / m) * r * (1 + (.16 * math.cos(TAU * u / m * 5) if f else 0))) for u in range(m)] for r, y, f in ((.02, .01, 0), (.075, -.02, 0), (.105, -.11, 0), (.12, -.17, 0), (.165, -.215, 1), (.150, -.210, 1), (.085, -.13, 0))], 'pet', crease=60); s.tube([(0, -.08, 0), (0, -.20, .01)], .010, 'gold', n=5); ball(s, (0, -.215, .012), .026, 'gold', n=8, k=5); [ball(s, (q * .045, -.09, .098), (.014, .020, .008), 'ink', n=7, k=4) for q in (-1, 1)]; ball(s, (0, -.140, .118), (.018, .014, .008), 'red', n=8, k=4)
        [blade(s, (0, .35, 0), (math.sin(a) * .40, .62 + .06 * (k % 2), math.cos(a) * .34), .12, 'green', .35, P_) for k, a in enumerate(np.linspace(.3, TAU, 7)[:-1])]; s.fx('notes', (0, 1.4, .1), n=2, spread=.4, near=3.4)
    elif i == 2:
        sway_('Stem', (0, .34, 0), 1.6, 0, 6); s.tube(bend([(0, .33, -.02), (-.08, .62, -.06), (.03, .90, -.02), (0, 1.06, .02)], 8), [(0, .048), (1, .036)], 'stem', n=9, bone='Stem'); s.paint('mouth', 'velvet', C('#ff5a7a')); u = s.joint('Upper', (0, 1.08, -.04), 'Stem'); s.move(u, 1.6, None, rx=[0, -22, 0, -12]); l = s.joint('Lower', (0, 1.08, -.04), 'Stem'); s.move(l, 1.6, None, rx=[0, 12, 0, 6])
        for j, g, r0 in ((u, 1, -24), (l, -1, 14)):
            with s.at((0, 1.08, -.04), (r0, 0, 0), bone=j):
                m = 18; O = lambda f, y: [(math.cos(TAU * k / m) * .22 * f, g * y, .17 + math.sin(TAU * k / m) * .23 * f) for k in range(m)]; s.rings([O(1.0, .012), O(1.03, .035), O(.86, .12), O(.45, .17), O(.05, .18)], 'green', cap0=False, crease=60); s.rings([O(.04, .022), O(.80, .018), O(.985, .008), O(.97, .030), O(.80, .046), O(.04, .050)], 'mouth', crease=60); [s.tube([(math.cos(a) * .215, g * .02, .17 + math.sin(a) * .225), (math.cos(a) * .235, -g * .075, .17 + math.sin(a) * .25)], [.018, .003], 'white', n=5) for a in np.linspace(-.3, math.pi + .3, 9)]
                g > 0 and [ball(s, (q * .10, .165, .13), .046, 'eyew', n=9, k=6) for q in (-1, 1)] and [ball(s, (q * .102, .185, .168), .022, 'ink', n=7, k=5) for q in (-1, 1)]
        for k, q in enumerate((-1, 1)):
            j = s.joint('Shake%d' % k, (q * .03, .66, -.03), 'Stem'); s.move(j, .8, None, k * .4, rz=[0, q * 14, 0, q * -8]); s.move(j, .4, None, k * .2, near=2.8, rz=[0, q * 20, 0, q * -12]); s.tube(bend([(q * .0, .64, -.05), (q * .24, .70, .02), (q * .34, .86, .08)], 6), [(0, .024), (1, .018)], 'stem', n=7, bone=j); s.tube([(q * .33, .84, .08), (q * .395, 1.02, .112)], .014, 'palex', n=6, bone=j); ball(s, (q * .40, 1.04, .115), (.068, .088, .068), ('cloth2', 'cloth')[k], n=12, k=8, bone=j); s.belt((q * .40, 1.04, .115), .070, .070, .022, .006, 'gold', n=12, bone=j)
    elif i == 3:
        s.paint('cact', 'velvet', C('#5aa858'), motif='stripes', motif_size=.09, motif_color='#8ad078', motif_w=.35, around=9); sway_('Body', (0, .34, 0), 1.6, 0, 5); m = 26; s.rings([[(math.cos(TAU * k / m) * r * (1 + .05 * (k % 2)), y, math.sin(TAU * k / m) * r * (1 + .05 * (k % 2))) for k in range(m)] for r, y in ((.13, .34), (.23, .42), (.275, .60), (.265, .80), (.20, .97), (.08, 1.05), (.01, 1.06))], 'cact', crease=50, bone='Body')
        for k, q in enumerate((-1, 1)):
            j = s.joint('Arm%d' % k, (q * .24, .66, 0), 'Body'); s.move(j, 1.6, None, k * .8, rz=[0, q * 14, 0, q * -10]); s.tube(bend([(q * .20, .64, 0), (q * .38, .66, .0), (q * .42, .86 + .06 * k, .0)], 6), [(0, .062), (1, .052)], 'cact', n=9, bone=j); ball(s, (q * .42, .87 + .06 * k, 0), .054, 'cact', n=9, k=6, bone=j); flower(s, (q * .42, .915 + .06 * k, 0), .055, 6, 'pet', 'gold', (0, 1, .1), j, .5, 1)
        [s.tube([(math.sin(a) * r * .97, y, math.cos(a) * r * .97), (math.sin(a) * (r + .05), y + .012, math.cos(a) * (r + .05))], [.006, .001], 'white', n=4, bone='Body') for y, r in ((.50, .262), (.70, .280), (.88, .24)) for a in np.linspace(.35, TAU + .35, 9)[:-1]]; flower(s, (0, 1.06, 0), .13, 8, 'pet', 'gold', (0, 1, .15), 'Body', .6, 2); eyes(s, (0, .78, .262), .085, .034, '#5a3a2a', 'cact', name='Lid', parent='Body'); s.tube(bend([(-.05, .690, .286), (0, .668, .292), (.05, .690, .286)], 5), .009, 'ink', n=5, bone='Body', crease=80); [layers(s, sized(loop([(0, 0), (1, .62), (1, -.62)], 3), .115, .085), [(0, -.01), (.006, .024)], 'cloth', (0, .56, .285), (0, 0 if q > 0 else 180, 0), bone='Body', crease=70) for q in (-1, 1)]; ball(s, (0, .56, .300), .026, 'gold', n=8, k=5, bone='Body')
    elif i == 4:
        for k in range(5):
            x = (k - 2) * .095; h_ = (.92, 1.04, 1.12, 1.04, .92)[k]; n = 'Tulip%d' % k; sway_(n, (x, .34, 0), 1.2, k * .24, 9); s.tube(bend([(x, .33, .0), (x * 1.25, .62, .01), (x * 1.7, h_, .02)], 6), [(0, .018), (1, .015)], 'stem', n=6, bone=n); c = np.array([x * 1.7, h_, .02]); [blade(s, c, c + [math.sin(a) * .075, .20, math.cos(a) * .075], .125, 'pet', -.24, n, n=3) for a in np.linspace(0, TAU, 7)[:-1]]; ball(s, c + [0, .045, 0], (.055, .055, .055), 'pet', n=10, k=6, bone=n); [ball(s, c + [q * .022, .075, .064], (.009, .013, .007), 'ink', n=6, k=4, bone=n) for q in (-1, 1)]; ball(s, c + [0, .045, .068], (.012, .010, .006), 'white', n=7, k=4, bone=n); blade(s, (x, .35, .02), (x * 2.4 + .06 * (-1) ** k, .70, .09), .085, 'green', .16, n)
        s.fx('notes', (0, 1.35, .05), n=2, spread=.35, near=3.4)
    else:
        s.paint('cap', 'glaze', C('#e8604a'), motif='dots', motif_size=.10, motif_color='#fff4e0', motif_w=.42); sway_('Body', (0, .34, 0), 1.6, 0, 6); turned(s, [(.13, .33), (.11, .50), (.095, .80), (.12, .92)], 'trim', n=16, bone='Body'); c = s.joint('Cap', (0, .88, 0), 'Body'); s.move(c, 1.6, None, .2, rz=[0, -8, 0, 8], tall=[1, 1.06, .97, 1.03]); s.rings([s.ring((0, y, 0), r, r, 24) for y, r in ((.90, .10), (.885, .30), (.905, .335), (1.02, .30), (1.13, .19), (1.18, .06), (1.185, .01))], 'cap', bone=c, crease=60); eyes(s, (0, .74, .088), .045, .026, '#6a4a2a', 'trim', name='Lid', parent='Body'); s.tube(bend([(-.030, .665, .108), (0, .650, .112), (.030, .665, .108)], 5), .008, 'ink', n=5, bone='Body', crease=80)
        for k, q in enumerate((-1, 1)):
            j = s.joint('Hand%d' % k, (q * .09, .62, .02), 'Body'); s.move(j, .8, None, k * .1, rz=[0, q * 10, 0, q * -12]); s.tube(bend([(q * .08, .62, .03), (q * .22, .64, .12), (q * .27, .78, .18)], 6), [(0, .026), (1, .022)], 'trim', n=7, bone=j); ball(s, (q * .275, .80, .185), .034, 'trim', n=9, k=6, bone=j)
        j = 'Hand1'; s.ringtube((.32, .90, .19), .115, .018, 'cloth2', n=18, k=6, bone=j, rot=(0, 24, 0)); [turned(s, [(.028, -.006), (.030, 0), (.028, .006)], 'gold', at=(.32 + math.cos(a) * .110 * math.cos(math.radians(24)), .90 + math.sin(a) * .115, .19 - math.cos(a) * .110 * math.sin(math.radians(24))), rot=(90, 24, 0), n=9, bone=j) for a in np.linspace(0, TAU, 7)[:-1]]; [blade(s, (0, .35, 0), (math.sin(a) * .34, .50, math.cos(a) * .32), .11, 'green', .3, P_) for a in np.linspace(.5, TAU + .5, 6)[:-1]]


# ------------------------------------------------------------------ the potters'
@prop('Hall', n=4, solid=.75)
def PotWheel(s, i):
    """A potter's wheel with nobody at it, and something coming up regardless: 0 a tall jug, 1 a teapot that hasn't decided on a lid, 2 a jar with a face, 3 a bowl that keeps getting wider."""
    ARTS.on(s); q_ = np.random.default_rng(i); s.paint('wet', 'glaze', C(('#c87850', '#b89a80', '#a8685a', '#d8a878')[i])); s.paint('slip', 'glaze', C('#e8d4c0')); a0 = (.5, 1.1, 0, .8)[i]
    for a in np.linspace(a0, TAU + a0, (4, 5, 4, 5)[i])[:-1]:
        s.tube([(math.cos(a) * .46, .0, math.sin(a) * .46), (math.cos(a) * .36, .62, math.sin(a) * .36)], [.042, .034], ('woodt', 'darkt', 'palet', 'woodt')[i], n=7, crease=50); s.tube([(math.cos(a) * .43, .20, math.sin(a) * .43), (0, .20, 0)], .022, ('woodx', 'darkx', 'palex', 'woodx')[i], n=6)
    turned(s, [(.44, .58), (.47, .60), (.47, .66), (.43, .68)], ('woodx', 'darkx', 'palex', 'woodx')[i], n=22, crease=50); f = s.joint('Fly', (0, .1, 0)); s.move(f, 1.3 + .2 * i, None, ry=[0, 360]); turned(s, [(.04, .06), (.36, .07), (.38, .09), (.36, .13), (.04, .14)], ('darkx', 'stone', 'woodx', 'stone')[i], n=20, crease=40, bone=f); s.tube([(0, .02, 0), (0, .74, 0)], .030, 'iron', n=8, bone=f); [ball(s, (math.cos(a) * .29, .135, math.sin(a) * .29), .030, ('red', 'pot', 'gold')[k], n=7, k=4, bone=f) for k, a in enumerate((0, 2.1, 4.2))]; turned(s, [(.05, .72), (.26, .725), (.27, .74), (.26, .755), (.02, .756)], 'steel', n=22, bone=f)
    p = s.joint('Pot', (0, .75, 0), f); s.move(p, 6.0, None, tall=[.80, 1.0, 1.12, 1.06, .92] if i != 3 else [1.1, .92, .84, .95, 1.05])
    if i == 0:
        turned(s, [(.09, .752), (.12, .765), (.135, .88), (.10, 1.02), (.062, 1.14), (.072, 1.22), (.095, 1.25), (.080, 1.245), (.050, 1.13)], 'wet', n=20, bone=p); s.tube(bend([(.066, 1.17, 0), (.19, 1.16, 0), (.18, .98, 0), (.115, .93, 0)], 7), .016, 'wet', n=7, bone=p)
    elif i == 1:
        turned(s, [(.08, .752), (.13, .77), (.165, .86), (.14, .96), (.085, 1.01), (.075, 1.005), (.10, .95)], 'wet', n=20, bone=p); s.tube(bend([(.14, .83, 0), (.24, .87, 0), (.28, .99, 0)], 6), [(0, .036), (1, .016)], 'wet', n=8, bone=p); s.tube(bend([(-.12, .95, 0), (-.25, .96, 0), (-.24, .82, 0), (-.15, .81, 0)], 7), .015, 'wet', n=7, bone=p); l = s.joint('Lid', (0, 1.0, 0), p); s.move(l, 2.6, 1.6, rz=[0, 16, -14, 10, 0]); turned(s, [(.082, 1.002), (.06, 1.04), (.01, 1.05)], 'wet', n=16, bone=l); ball(s, (0, 1.07, 0), .024, 'wet', n=8, k=5, bone=l)
    elif i == 2:
        turned(s, [(.09, .752), (.14, .77), (.165, .90), (.15, 1.04), (.10, 1.10), (.115, 1.13), (.10, 1.125), (.08, 1.08)], 'wet', n=20, bone=p); [ball(s, (q * .055, .98, .145), .034, 'eyew', n=9, k=6, bone=p) for q in (-1, 1)]; [ball(s, (q * .055, .98, .172), .016, 'ink', n=7, k=5, bone=p) for q in (-1, 1)]; ball(s, (0, .93, .165), (.026, .032, .032), 'wet', n=9, k=6, bone=p); s.tube(bend([(-.055, .87, .152), (0, .845, .162), (.055, .87, .152)], 6), .012, 'ink', n=5, bone=p, crease=80); [ball(s, (q * .165, .93, 0), (.022, .045, .034), 'wet', n=8, k=5, bone=p) for q in (-1, 1)]
    else:
        m = 22; s.rings([[(math.cos(TAU * k / m) * r, y + .010 * math.sin(k * 1.7) * (y > .85), math.sin(TAU * k / m) * r) for k in range(m)] for r, y in ((.06, .752), (.08, .775), (.17, .84), (.245, .93), (.235, .935), (.15, .855), (.05, .80))], 'wet', cap1=True, crease=60, bone=p)
    s.fx('drips', (.24, .74, 0), n=2, size=.03, colour='#d8b090')
    with s.at((((.74, 0, .16), (.72, 0, -.10), (-.74, 0, .12), (.70, 0, .24))[i])):          # somewhere to sit, that suits whoever isn't sitting there
        if i % 2 == 0:
            turned(s, [(.05, .42), (.17, .43), (.18, .455), (.16, .48), (.02, .485)], 'woodx', n=18, crease=50); [s.tube([(math.cos(a) * .10, .43, math.sin(a) * .10), (math.cos(a) * .18, 0, math.sin(a) * .18)], .022, 'woodt', n=6) for a in (.4, 2.5, 4.6)]
        else:
            turned(s, [(.13, 0), (.15, .02), (.17, .20), (.16, .38), (.14, .40)], 'planky', n=14, crease=40); [s.belt((0, y, 0), r, r, .030, .008, 'brass', n=14) for y, r in ((.08, .160), (.32, .167))]; cushion(s, (0, .42, 0), (.32, .09, .32), 'cloth', power=2.0, name='Cush')
    with s.at((((-.62, 0, .34), (-.60, 0, .30), (.62, 0, .34), (-.60, 0, -.26))[i])):         # slip, and the ones that didn't work out
        turned(s, [(.10, 0), (.12, .01), (.14, .22), (.15, .23), (.135, .225)], 'planky', n=14, crease=40); turned(s, [(.141, .19), (.01, .195)], 'slip', n=14); s.belt((0, .15, 0), .137, .137, .024, .008, 'iron', n=14); s.tube(bend([(-.135, .20, 0), (-.10, .34, 0), (.10, .34, 0), (.135, .20, 0)], 7), .008, 'iron', n=5)
    [ball(s, (x, r * .72, z), (r, r * .75, r * .9), 'wet', n=9, k=6) for x, z, r in ((-.36, -.52, .07), (-.24, -.58, .05), (.28, -.56, .06))]


@prop('Hall', n=4, solid=.85)
def Kiln(s, i):
    """A kiln that got its shape from whoever built it: 0 a toad with its mouth full of fire, 1 a dragon asleep on what it's hoarding, 2 a bottle oven in a brick waistcoat, 3 an owl, who stays up all night with it."""
    FORGE.on(s); s.paint('hide', 'stone', C(('#7a9a6a', '#b8583a', '#b86a50', '#8a6a5a')[i]), crack=6.); s.paint('hide2', 'plain', C(('#c8d8a0', '#f0b070', '#e0c0a8', '#e8d0b0')[i])); s.paint('ember', 'glow', C('#ff8a2a'), hot=C('#fff0a0')); b = s.joint('Body', (0, 0, 0)); s.move(b, 4.0 + .4 * i, None, tall=[1, 1.02, 1, .99])
    mouth = lambda x, y, w_, h_, z: (layers(s, sized(oval(1, 1, 18, power=2.4), w_, h_), [(0, -.18), (0, .012)], 'ember', (x, y, z), bone=b), [s.tube([(x + a * 1.06, y + c * 1.08, z + .02) for a, c in sized(oval(1, 1, 18, power=2.4), w_, h_)] + [(x + w_ * 1.06, y, z + .02)], .042, 'hide2', n=7, crease=70, bone=b)], lit(s, (x, y, z + .10), 1.0, b, .34, '#ffa040'), s.fx('sparks', (x, y + h_ * .4, z + .08), n=4, spread=w_ * .7, rise=.35, size=.035))
    if i == 0:
        s.rings([s.ring((0, y, z), a, c, 22) for y, a, c, z in ((0, .74, .62, 0), (.06, .80, .68, 0), (.40, .82, .70, -.02), (.80, .70, .60, -.05), (1.10, .48, .42, -.08), (1.26, .26, .24, -.10))], 'hide', crease=50, bone=b); mouth(0, .56, .46, .27, .655)
        for q in (-1, 1):
            e = s.joint('Eye%d' % (q > 0), (q * .38, 1.12, .20), b); s.move(e, 5.0, .5, .3 * (q > 0), tall=[1, .55, 1]); ball(s, (q * .38, 1.16, .20), (.19, .19, .18), 'hide', n=14, k=9, bone=e); ball(s, (q * .40, 1.20, .30), (.125, .125, .10), 'gold', n=12, k=8, bone=e); ball(s, (q * .41, 1.20, .388), (.065, .030, .020), 'ink', n=9, k=5, bone=e)
            ball(s, (q * .74, .10, .42), (.20, .10, .26), 'hide', n=12, k=7, bone=b); [ball(s, (q * .74 + (g - 1) * .10, .045, .68), (.052, .045, .060), 'hide2', n=8, k=5, bone=b) for g in range(3)]; ball(s, (q * .82, .30, .0), (.20, .30, .30), 'hide', n=12, k=8, bone=b)
        turned(s, [(.20, 1.20), (.17, 1.38), (.16, 1.62), (.215, 1.70), (.20, 1.74), (.14, 1.72)], 'clay', at=(0, 0, -.12), n=16, bone=b); [ball(s, (x, y, z), r, 'hide2', n=8, k=5, bone=b) for x, y, z, r in ((-.52, .92, .30, .06), (.58, .86, .24, .05), (-.70, .62, .22, .06), (.30, 1.10, -.38, .06))]; s.fx('smoke', (0, 1.76, -.12), n=4, size=.24, rise=.7)
    elif i == 1:
        s.rings([s.ring((0, y, 0), a, c, 22) for y, a, c in ((0, .72, .64), (.05, .78, .70), (.35, .74, .66), (.72, .56, .50), (.95, .32, .30), (1.02, .20, .18))], 'hide2', crease=50, bone=b); mouth(0, .40, .30, .25, .665); P = [(math.sin(a) * (.86 - .040 * k), .15 + .066 * k, math.cos(a) * (.78 - .040 * k)) for k, a in enumerate(np.linspace(.55, .55 + TAU * 1.55, 26))][::-1]
        s.tube(P[4:], [(0, .15), (.25, .17), (.7, .13), (1, .04)], 'hide', n=11, crease=60, bone=b); [s.tube([np.array(P[k]) + [0, .10, 0], np.array(P[k]) * [1.03, 1, 1.03] + [0, .26, 0]], [.055, .004], 'gold', n=5, bone=b) for k in range(6, 24, 2)]; p = np.array(P[4]); h = s.joint('Head', p, b); s.move(h, 6.0, 2.0, rx=[0, 6, -3, 0], ry=[0, 8, -6, 0]); f = math.degrees(math.atan2(P[4][0] - P[5][0], P[4][2] - P[5][2]))
        with s.at(p + [0, .06, 0], (0, f, 0), bone=h):
            ball(s, (0, .05, .06), (.18, .16, .22), 'hide', n=14, k=9); ball(s, (0, .00, .27), (.13, .10, .16), 'hide', n=13, k=8); [ball(s, (q * .055, .070, .39), .026, 'hide2', n=7, k=5) for q in (-1, 1)]; [s.tube([(q * .10, .16, -.04), (q * .16, .30, -.18), (q * .15, .36, -.30)], [.042, .030, .006], 'gold', n=6) for q in (-1, 1)]; [s.tube(bend([(q * .146, .095, .165), (q * .127, .078, .214), (q * .090, .090, .248)], 4), .012, 'ink', n=5, crease=80) for q in (-1, 1)]; s.fx('smoke', (0, .09, .44), n=2, size=.12, rise=.35, spread=.05)
        turned(s, [(.17, .98), (.15, 1.16), (.16, 1.44), (.21, 1.50), (.19, 1.53), (.13, 1.51)], 'clay', n=16, bone=b); s.fx('smoke', (0, 1.55, 0), n=3, size=.22, rise=.6); [turned(s, [(.05, 0), (.07, .01), (.08, .10), (.05, .15), (.06, .17)], ('pot', 'gold', 'cloth')[k], at=(x, 0, z), n=12) for k, (x, z) in enumerate(((.62, .74), (.80, .56), (-.70, .72)))]
    elif i == 2:
        n = 24; prof = ((0, .76), (.10, .80), (.60, .78), (1.0, .62), (1.36, .36), (1.66, .25), (1.90, .23), (1.95, .28), (2.02, .28), (2.03, .20)); s.rings([s.ring((0, y, 0), r, r, n) for y, r in prof], 'hide', crease=40, bone=b); r_ = np.random.default_rng(5); R = lambda y: float(np.interp(y, [p[0] for p in prof], [p[1] for p in prof])); mouth(0, .44, .30, .30, .80)
        for row in range(8):
            y = .14 + .13 * row; m = int(R(y) * 22)
            for k in range(m):
                a = TAU * (k + .5 * (row % 2)) / m
                if (abs(((a + math.pi) % TAU) - math.pi) * R(y) < .40 and y < .84) or r_.random() < .55:
                    continue
                block(s, (math.sin(a) * R(y), y, math.cos(a) * R(y)), (.21, .10, .05), ('clay', 'hide2', 'hide')[int(r_.integers(3))], .014, (0, math.degrees(a), 0), bone=b)
        [s.belt((0, y, 0), R(y) + .012, R(y) + .012, .055, .016, 'iron', n=n, bone=b) for y in (1.14, 1.60)]; [ball(s, (math.sin(a) * (R(1.14) + .02), 1.14, math.cos(a) * (R(1.14) + .02)), .026, 'gold', n=7, k=4, bone=b) for a in np.linspace(0, TAU, 11)[:-1]]; [(turned(s, [(.05, 0), (.075, .012), (.09, .10), (.06, .17), (.07, .19)], ('pot', 'cloth2')[k], at=(q * .92, 0, .26), n=13)) for k, q in enumerate((-1, 1))]; s.fx('smoke', (0, 2.06, 0), n=4, size=.26, rise=.8); s.tube([(.60, .0, .74), (.50, .62, .66)], .018, 'iron', n=6); ball(s, (.50, .63, .66), .034, 'gold', n=8, k=5)
    else:
        s.rings([s.ring((0, y, z), a, c, 22) for y, a, c, z in ((0, .56, .52, 0), (.06, .66, .60, 0), (.50, .72, .64, 0), (.95, .60, .55, 0), (1.16, .56, .52, .01), (1.42, .58, .52, .02), (1.62, .44, .40, .02), (1.70, .20, .20, .0))], 'hide', crease=50, bone=b); mouth(0, .46, .30, .24, .655)
        for q in (-1, 1):
            [s.tube([(q * .34, 1.58, .0), (q * .46, 1.92, -.04)], [.13, .008], 'hide', n=6, bone=b)]; turned(s, [(.20, -.02), (.225, .02), (.18, .06), (.15, .05)], 'hide2', at=(q * .215, 1.36, .50), rot=(90, 0, 0), n=18, bone=b); ball(s, (q * .215, 1.36, .535), (.135, .135, .050), 'gold', n=14, k=7, bone=b); p = s.joint('Pupil%d' % (q > 0), (q * .215, 1.36, .57), b); s.move(p, 5.0, 1.6, ry=[0, 12, -12, 0]); ball(s, (q * .215, 1.36, .575), (.062, .070, .024), 'ink', n=10, k=5, bone=p); g = s.joint('Flap%d' % (q > 0), (q * .62, .98, 0), b); s.move(g, 6.0, .8, .3 * (q > 0), rz=[0, q * 9, 0, q * 6, 0]); [blade(s, (q * .60, 1.02 - .10 * m, .10 - .12 * m), (q * (.80 - .02 * m), .42 + .02 * m, .06 - .16 * m), .26, ('hide2', 'hide')[m % 2], .10, g, n=4) for m in range(4)]; [s.tube([(q * .26 + (k - 1) * .085, .06, .50), (q * .26 + (k - 1) * .10, .02, .68)], [.045, .020], 'gold', n=6, bone=b) for k in range(3)]
        s.tube([(0, 1.29, .54), (0, 1.22, .64), (0, 1.12, .62)], [.055, .040, .006], 'gold', n=6, bone=b); [layers(s, sized(loop([(-1, .5), (1, .5), (0, -1)], 2), .055, .06), [(0, -.03), (.004, .016)], 'hide2', (x, y, (.545 if y > .9 else .572) * math.sqrt(1 - (x / (.595 if y > .9 else .620)) ** 2)), (0, math.degrees(math.atan2(x, .52)), 0), bone=b) for y, xs in ((.98, (-.24, -.08, .08, .24)), (.86, (-.32, .32, -.16, .16, 0))) for x in xs]; turned(s, [(.17, 1.64), (.15, 1.80), (.20, 1.88), (.18, 1.91), (.12, 1.89)], 'clay', at=(0, 0, -.06), n=16, bone=b); s.fx('smoke', (0, 1.93, -.06), n=4, size=.22, rise=.7)


# ------------------------------------------------------------------ booths, statues, and the rest
@prop('Hall', solid=True)
def CakeBooth(s):
    """A booth cut out of a layer cake, jam and cream and all: you sit in the slice that's been taken. There's a cherry on it for the light."""
    CAKE.on(s); s.paint('spge', 'velvet', C('#f0c078')); s.paint('spge2', 'velvet', C('#8a4e34')); s.paint('jamm', 'glaze', C('#e83a56')); s.paint('crm', 'velvet', C('#fff6ea')); s.paint('pinki', 'glaze', C('#f8a0b8')); 
    def layer(P, m):
        s.rings([[(math.cos(a) * 1.02 * q, y, -.40 - math.sin(a) * .70 * q) for q, y in P] for a in np.radians(np.linspace(-32, 212, 21))], m, crease=40)
    layer([(1.42, 0), (1.42, .98), (1.66, .98), (1.66, 0)], 'spge'); layer([(1.385, .96), (1.385, 1.05), (1.42, 1.09), (1.67, 1.09), (1.705, 1.05), (1.705, .96)], 'pinki'); layer([(1.405, .66), (1.405, .72), (1.675, .72), (1.675, .66)], 'jamm'); layer([(1.405, .37), (1.405, .42), (1.675, .42), (1.675, .37)], 'crm'); layer([(1.08, 0), (1.08, .385), (1.44, .385), (1.44, 0)], 'spge2'); layer([(1.065, .18), (1.065, .24), (1.45, .24), (1.45, .18)], 'crm')
    for k in range(5):                         # what you sit on, and lean on
        a = math.radians(-14 + 208 * k / 4); d = np.array([math.cos(a) * 1.02, 0, -math.sin(a) * .70]); yaw = math.degrees(math.atan2(-d[0], -d[2])); cushion(s, d * 1.26 + [0, .43, -.40], (.70, .11, .44), ('cloth', 'cloth2')[k % 2], power=3.6, name='Seat%d' % k, pipe='pipe')
        [ball(s, np.array([math.cos(b) * 1.02 * 1.54, 1.10, -.40 - math.sin(b) * .70 * 1.54]), (.085, .060, .085), 'crm', n=8, k=4) for b in np.linspace(a - .35, a + .35, 4)[:-1]]
    [turned(s, [(.05, 0), (.075, .02), (.05, .09), (.01, .14)], 'crm', at=(math.cos(a) * 1.02 * 1.54, 1.12, -.40 - math.sin(a) * .70 * 1.54), n=9) for a in np.radians((-10, 90, 190))]
    table(s, .50, .74, top='palex', rim='pinki', base='pedestal', wood='palet'); turned(s, [(.18, .736), (.21, .762), (.215, .778), (.18, .774)], 'china', n=20); turned(s, [(.10, .775), (.105, .85), (.09, .87), (.02, .875)], 'spge2', n=16); [ball(s, (math.cos(a) * .065, .885, math.sin(a) * .065), .022, 'crm', n=7, k=4) for a in np.linspace(0, TAU, 7)[:-1]]; j = s.joint('Cherry', (0, .88, 0)); s.move(j, 3.6, .9, rz=[0, 9, -7, 4, 0]); ball(s, (0, .905, 0), .040, 'jamm', n=11, k=7, bone=j); s.tube([(0, .935, 0), (.02, 1.0, 0), (.06, 1.05, 0)], .005, 'stem', n=4, bone=j)
    cane(s, [(0, 1.0, -1.42), (0, 1.75, -1.44), (0, 2.12, -1.05), (0, 2.10, -.52)], [(0, .040), (1, .022)], 'gold', 20, 8); ball(s, (0, 2.10, -.52), .034, 'gold', n=8, k=5); L = s.joint('Light', (0, 2.10, -.50)); s.move(L, 5.0, None, rz=[0, 4, 0, -4], rx=[0, 2, 0]); s.tube([(0, 2.11, -.50), (0, 1.94, -.50)], .008, 'stem', n=5, bone=L); ball(s, (0, 1.86, -.50), (.15, .145, .15), 'jamm', n=16, k=10, bone=L); blade(s, (0, 2.0, -.50), (.18, 2.04, -.44), .12, 'leaf', .2, L); turned(s, [(.11, 1.78), (.06, 1.735), (.01, 1.725)], 'glow', at=(0, 0, -.50), n=14, bone=L); lit(s, (0, 1.76, -.50), 1.1, L, .3); s.fx('crumbs', (0, .9, 0), n=3, spread=.3, rise=.10, near=2.2, colour='#f0c078')


@prop('Hall', solid=True)
def SkyBooth(s):
    """A booth on a cloud, with the evening round the back of it: the sun goes down behind you all night and never quite gets there."""
    SKYB.on(s); s.paint('clo', 'velvet', C('#e8e0ff')); s.paint('clo2', 'velvet', C('#c8b8ff')); s.paint('sunn', 'glow', C('#ff9a5a'), hot=C('#fff0b0')); s.paint('neon', 'glow', C('#ff6ac8'), hot=C('#fff0fa')); s.paint('dusk', 'glaze', C('#4a3ab0'), motif='star', motif_size=.22, motif_color='#ffd8f0')
    s.sheet(lambda u, v: (lambda a: np.array([math.cos(a) * 1.62, v * (.92 + .46 * math.sin(max(0, a)) if 0 <= a <= math.pi else .92), -.36 - math.sin(a) * 1.12]))(math.radians(-14 + 208 * u)), 23, 4, .10, 'dusk', crease=60)
    s.tube([(math.cos(a) * 1.62, .92 + .46 * math.sin(max(0, a)) if 0 <= a <= math.pi else .92, -.36 - math.sin(a) * 1.12) for a in np.radians(np.linspace(-14, 194, 25))], .040, 'neon', n=7, crease=80)
    for k in range(9):                         # the cloud
        a = math.radians(-8 + 196 * k / 8); d = np.array([math.cos(a) * 1.24, 0, -math.sin(a) * .82]); ball(s, d + [0, .17, -.36], (.36, .20, .32), ('clo2', 'clo')[k % 2], n=12, k=7)
        if k % 2 == 0:
            cushion(s, d * .98 + [0, .42, -.36], (.62, .15, .54), 'clo', power=2.2, name='Seat%d' % k)
        ball(s, d * 1.18 + [0, .72 + .06 * (k % 3), -.36], (.30, .22, .20), ('clo', 'clo2')[k % 2], n=12, k=7)
    j = s.joint('Sun', (0, 1.42, -1.44)); s.move(j, 11.0, None, y=[0, .05, 0, -.05], rz=[0, 6, 0, -6]); layers(s, [(math.cos(a) * .46, math.sin(a) * .46) for a in np.linspace(-.35, math.pi + .35, 19)], [(0, -.03), (.02, .03)], 'sunn', (0, 1.30, -1.47), bone=j); [s.tube([(math.cos(a) * .50, 1.30 + math.sin(a) * .50, -1.46), (math.cos(a) * (.68 + .06 * (k % 2)), 1.30 + math.sin(a) * (.68 + .06 * (k % 2)), -1.46)], [.030, .010], 'gold', n=5, bone=j) for k, a in enumerate(np.linspace(.15, math.pi - .15, 9))]; [s.tube([(math.cos(a) * .44, 1.30 + math.sin(a) * .44, -1.46), (math.cos(a) * .52, 1.30 + math.sin(a) * .52, -1.46)], .030, 'gold', n=5, bone=j) for a in np.linspace(.15, math.pi - .15, 9)]
    turned(s, [(.26, 0), (.30, .02), (.10, .08), (.055, .30), (.06, .62), (.20, .70)], 'clo2', n=18); turned(s, [(.46, .70), (.50, .715), (.50, .745), (.46, .76)], 'glass', n=26); s.ringtube((0, .73, 0), .50, .020, 'neon', n=26, k=6, rot=(90, 0, 0), crease=80); c = s.joint('Drink', (.12, .76, .08)); s.move(c, 4.4, .9, rz=[0, 6, -4, 2, 0]); turned(s, [(.045, .757), (.048, .765), (.012, .775), (.010, .85), (.055, .93), (.058, .96), (.050, .93)], 'glass', at=(.12, 0, .08), n=14, bone=c); turned(s, [(.053, .935), (.005, .937)], 'sunn', at=(.12, 0, .08), n=12, bone=c); candle(s, (-.12, .758, -.02), .10, .030, 'silver'); lit(s, (0, 1.4, -1.36), 1.6, None, .26, '#ffb080'); s.fx('stars', (0, 1.5, -1.2), n=3, spread=1.2, rise=.5, size=.07); s.fx('sparkle', (.12, .98, .08), n=1, size=.07, spread=.04)


@prop('Hall', n=4, solid=.9)
def MythStatue(s, i):
    """Somebody out of a story, in marble, on a plinth: 0 a gryphon with its wings half up, 1 a unicorn rearing, 2 a sea serpent coming round again, 3 a sphinx who's still waiting for an answer. Their eyes are open. They do follow you."""
    SAGA.on(s); s.paint('mar', 'marble', C(('#e8dcd0', '#f0ecf8', '#b8d8d0', '#e8d0a8')[i])); s.paint('mar2', 'marble', C(('#c8b8a8', '#d0c8e0', '#8ab8b0', '#c8a878')[i])); s.paint('eyeg', 'glow', C(('#ffb040', '#a080ff', '#40e0c0', '#ff7050')[i]), hot=C('#ffffff')); s.rings([s.ring((0, y, 0), r, r, 8, phase=.3927) for y, r in ((0, .66), (.10, .66), (.14, .58), (.62, .55), (.66, .64), (.76, .64))], 'mar2', crease=30); [s.stamp(('eye', 'star', 'moon', 'eye')[i], (math.sin(a) * .52, .40, math.cos(a) * .52), .26, '#8a4a5a', (math.sin(a), 0, math.cos(a))) for a in (0, math.pi / 2, -math.pi / 2)]; B = s.joint('Beast', (0, .76, 0)); s.move(B, 6.0, None, tall=[1, 1.008, 1, .994])
    if i in (0, 3):                            # sitting up
        ball(s, (0, 1.00, -.16), (.30, .27, .34), 'mar', n=16, k=9, bone=B); s.rings([s.ring((0, y, z), a, c, 18) for y, a, c, z in ((.84, .22, .22, .06), (1.10, .25, .24, .10), (1.38, .21, .20, .14), (1.56, .14, .14, .16), (1.62, .12, .12, .17))], 'mar', bone=B, crease=50); [s.tube([(q * .14, 1.24, .22), (q * .16, .98, .32), (q * .16, .80, .34)], [.085, .065, .062], 'mar', n=9, bone=B) for q in (-1, 1)]; [ball(s, (q * .16, .795, .40), (.085, .048, .12), 'mar', n=11, k=6, bone=B) for q in (-1, 1)]; [ball(s, (q * .25, .86, -.02), (.13, .11, .24), 'mar', n=12, k=7, bone=B) for q in (-1, 1)]; [ball(s, (q * .27, .795, .20), (.080, .045, .11), 'mar', n=10, k=6, bone=B) for q in (-1, 1)]; cane(s, [(0, .90, -.44), (.26, .82, -.50), (.44, .82, -.26), (.50, .86, .04)], [(0, .055), (1, .035)], 'mar', 14, 8, bone=B); ball(s, (.50, .88, .10), (.065, .065, .11), 'mar2', n=10, k=6, bone=B)
    if i == 0:
        h = s.joint('Head', (0, 1.58, .16), B); s.look(h, 7.0, 45, 10); ball(s, (0, 1.72, .20), (.165, .165, .185), 'mar', n=15, k=9, bone=h); s.tube(bend([(0, 1.71, .34), (0, 1.70, .46), (0, 1.60, .50)], 5), [(0, .085), (.6, .055), (1, .008)], 'mar2', n=8, bone=h); [s.tube([(q * .09, 1.83, .14), (q * .13, 2.02, .06)], [.050, .005], 'mar', n=5, bone=h) for q in (-1, 1)]; [ball(s, (q * .10, 1.76, .31), (.030, .030, .024), 'eyeg', n=8, k=5, bone=h) for q in (-1, 1)]
        for k, q in enumerate((-1, 1)):
            w = s.joint('Wing%d' % k, (q * .16, 1.34, -.06), B); s.move(w, 7.0, 1.2, k * .3, rz=[0, q * -9, 0, q * -6, 0]); s.tube(bend([(q * .14, 1.30, -.02), (q * .34, 1.66, -.12), (q * .40, 2.04, -.16)], 6), [(0, .085), (1, .030)], 'mar', n=8, bone=w); [blade(s, (q * (.20 + .030 * m), 1.36 + .085 * m, -.06 - .012 * m), (q * (.60 + .045 * m), 1.16 + .16 * m, -.34 + .01 * m), .17, ('mar', 'mar2')[m % 2], .12, w, n=4) for m in range(8)]
    elif i == 3:
        h = s.joint('Head', (0, 1.58, .16), B); s.look(h, 7.0, 40, 8); ball(s, (0, 1.74, .18), (.150, .175, .160), 'mar', n=15, k=9, bone=h); s.rings([[(math.sin(a) * r * (1.0 if abs(a) > .9 else .92), y, .15 + math.cos(a) * r * .86 * (1 if abs(a) > 1.0 else .55)) for a in np.linspace(-math.pi, math.pi, 21)[:-1]] for y, r in ((1.42, .27), (1.60, .255), (1.80, .20), (1.92, .13), (1.95, .02))], 'mar2', cap0=False, crease=50, bone=h); [ball(s, (q * .058, 1.775, .315), (.026, .017, .018), 'eyeg', n=8, k=5, bone=h) for q in (-1, 1)]; s.tube([(0, 1.79, .325), (0, 1.725, .360)], [.016, .026], 'mar', n=7, bone=h); s.tube(bend([(-.045, 1.670, .315), (0, 1.660, .330), (.045, 1.675, .315)], 5), .010, 'mar2', n=5, bone=h, crease=80); s.tube([(0, 1.61, .28), (0, 1.48, .30)], [.026, .032], 'gold', n=8, bone=h); layers(s, sized(oval(1, 1, 14), .05), [(0, -.01), (.01, .03)], 'gem', (0, 1.90, .235), (-14, 0, 0), bone=h)
        for k, q in enumerate((-1, 1)):
            [blade(s, (q * .15, 1.22 - .04 * m, .02 - .03 * m), (q * (.42 - .02 * m), 1.44 - .13 * m, -.50 + .02 * m), .17, ('mar2', 'mar')[m % 2], .12, B, n=4) for m in range(5)]
    elif i == 1:
        s.rings([[(math.cos(t) * r, y + math.sin(t) * r * .80, z - math.sin(t) * r * .55) for t in np.linspace(0, TAU, 17)[:-1]] for y, z, r in ((1.06, -.30, .16), (1.14, -.20, .24), (1.36, -.02, .25), (1.58, .12, .22), (1.72, .20, .14))], 'mar', crease=50, bone=B); [s.tube(bend([(q * .13, 1.10, -.24), (q * .20, .98, -.10), (q * .17, .86, -.34), (q * .17, .77, -.28)], 7), [(0, .115), (.5, .060), (1, .050)], 'mar', n=9, bone=B) for q in (-1, 1)]; [ball(s, (q * .17, .785, -.26), (.055, .035, .070), 'mar2', n=9, k=5, bone=B) for q in (-1, 1)]
        for k, q in enumerate((-1, 1)):
            f = s.joint('Fore%d' % k, (q * .12, 1.60, .20), B); s.move(f, 4.0, .9, k * .7, rx=[0, -10, 4, 0]); s.tube(bend([(q * .12, 1.60, .18), (q * .14, 1.66, .46), (q * .13, 1.42 + .10 * k, .56)], 6), [(0, .075), (1, .038)], 'mar', n=8, bone=f); ball(s, (q * .13, 1.40 + .10 * k, .565), (.042, .036, .050), 'mar2', n=8, k=5, bone=f)
        h = s.joint('Head', (0, 1.76, .20), B); s.look(h, 7.0, 30, 8); s.tube(bend([(0, 1.62, .14), (0, 1.90, .22), (0, 2.10, .28)], 6), [(0, .15), (1, .095)], 'mar', n=11, bone=h); ball(s, (0, 2.12, .34), (.095, .095, .13), 'mar', n=13, k=8, bone=h); ball(s, (0, 2.05, .46), (.062, .062, .085), 'mar', n=11, k=7, bone=h); s.tube([(0, 2.20, .38), (0, 2.52, .50)], [.030, .003], 'gold', n=7, bone=h); [s.tube([(q * .050, 2.16, .30), (q * .085, 2.33, .27)], [.034, .004], 'mar', n=5, bone=h) for q in (-1, 1)]; [ball(s, (q * .078, 2.14, .40), (.018, .020, .016), 'eyeg', n=8, k=5, bone=h) for q in (-1, 1)]; [blade(s, (0, 2.19 - .085 * m, .27 - .022 * m), (.05 * (-1) ** m, 2.14 - .095 * m, .0 - .02 * m), .13, 'mar2', .15, h, n=3) for m in range(7)]; cane(s, [(0, 1.14, -.38), (0, 1.16, -.58), (.05, .94, -.66), (.03, .80, -.58)], [(0, .05), (.5, .085), (1, .02)], 'mar2', 12, 8, bone=B)
    else:
        P = [(math.sin(a) * (.40 - .010 * k), (.80 if k else .775) + .062 * k + .05 * math.sin(a * 2) * (k > 0), math.cos(a) * (.40 - .010 * k)) for k, a in enumerate(np.linspace(3.6, 3.6 + TAU * 1.60, 24))] + [(.14, 2.34, .20), (.02, 2.42, .32)]; s.tube(P, [(0, .05), (.2, .13), (.75, .115), (1, .085)], 'mar', n=11, crease=60, bone=B); [blade(s, np.array(P[k]) + [0, .06, 0], np.array(P[k]) * [1.05, 1, 1.05] + [0, .28, 0], .16, 'mar2', .05, B, n=3) for k in range(3, 25, 2)]; h = s.joint('Head', P[-1], B); s.look(h, 7.0, 40, 10); ball(s, (0, 2.44, .38), (.13, .115, .165), 'mar', n=14, k=8, bone=h); ball(s, (0, 2.40, .52), (.095, .070, .110), 'mar', n=12, k=7, bone=h); [ball(s, (q * .085, 2.50, .46), (.026, .026, .022), 'eyeg', n=8, k=5, bone=h) for q in (-1, 1)]; [blade(s, (q * .08, 2.46, .30), (q * .32, 2.60 - .10 * m, .16), .16, 'mar2', .1, h) for q in (-1, 1) for m in range(2)]; s.fx('bubbles', (0, 2.42, .62), bone=h, n=2, size=.06, rise=.4, spread=.03)
    s.fx('sparkle', (0, 1.7, .3), n=1, size=.09, spread=.4)


@prop('Hall', fix='wall')
def MaskSconce(s):
    """A lamp on the theatre's wall: a mask with a candle either side, that laughs when the light catches it."""
    PLAY.on(s); layers(s, sized(loop([(0, -1), (.7, -.4), (.8, .5), (0, 1), (-.8, .5), (-.7, -.4)], 3), .17, .24), [(0, 0), (.012, .03), (.03, .045)], 'woodx', (0, 0, 0)); mask(s, (0, .03, .06), .135, 'gold'); s.tube([(0, .03, .02), (0, .03, .07)], .03, 'gold', n=7)
    for k, q in enumerate((-1, 1)):
        cane(s, [(0, -.12, .03), (q * .10, -.20, .14), (q * .22, -.16, .20), (q * .23, -.05, .20)], .014, 'gold', 12, 7); turned(s, [(.020, -.055), (.055, -.045), (.058, -.030), (.02, -.035)], 'gold', at=(q * .23, 0, .20), n=12); candle(s, (q * .23, -.045, .20), .15, .024, None, halo=.8)
    s.fx('glints', (0, .05, .2), n=1, spread=.12)


@prop('Hall', n=5, solid=.75)
def NightEgg(s, i):
    """An egg with the night in it, that it lets out over the ceiling: 0 the moon's, 1 a rose's, 2 the sea's, 3 a starling's, 4 a sheep's (nobody's asked)."""
    (NIGHT, ROSE, SEAG, STAR, NIGHT)[i].on(s); cs = (('#3a3f9a', '#dce2ff', 'moon'), ('#c84a68', '#ffd8d8', 'petal'), ('#2f8a98', '#c8fff4', 'shell'), ('#2f7a92', '#ffe08a', 'star'), ('#f4ecf8', '#a8a0e8', 'dots'))[i]; s.paint('shl', 'glaze', C(cs[0]), motif=cs[2], motif_size=.13, motif_color=cs[1], around=10); [leg(s, (math.sin(a) * .13, .22, math.cos(a) * .13), (math.sin(a) * .28, 0, math.cos(a) * .28), .030, ('silver', 'gold', 'gold', 'darkt', 'silver')[i], ('silver', 'gold', 'gold', 'darkx', 'silver')[i], ('claw', 'scroll', 'ball', 'root', 'hoof')[i]) for a in np.linspace(.5, TAU + .5, 4)[:-1]]
    E = s.joint('Egg', (0, .22, 0)); s.move(E, 12.0, None, ry=[0, 360]); prof = [(.04, .20), (.17, .24), (.25, .36), (.265, .48), (.23, .62), (.155, .74)]; turned(s, prof, 'shl', n=22, bone=E); s.rings([s.ring((0, y, 0), r, r, 22) for y, r in ((.44, .272), (.46, .282), (.50, .280), (.52, .270))], ('silver', 'gold', 'gold', 'gold', 'silver')[i], crease=50, bone=E)
    [layers(s, sized(star(1, .5, 5), .035), [(0, -.02), (.003, .012)], 'glow', (math.sin(a) * .245, .33, math.cos(a) * .245), (18, math.degrees(a), 0), bone=E) for a in np.linspace(0, TAU, 8)[:-1]]
    T = s.joint('Top', (0, .74, 0), E); s.move(T, 6.0, None, tall=[1, 1.10, 1, 1.06]); turned(s, [(.158, .735), (.14, .77), (.06, .79), (.01, .795)], 'glow', n=20, bone=T); m = 9                # its top's off, and something's looking out
    [s.tube([(math.cos(TAU * k / m) * .150, .73, math.sin(TAU * k / m) * .150), (math.cos(TAU * (k + .5) / m) * .158, .785, math.sin(TAU * (k + .5) / m) * .158), (math.cos(TAU * (k + 1) / m) * .150, .73, math.sin(TAU * (k + 1) / m) * .150)], .012, 'shl', n=4, bone=E) for k in range(m)]
    with s.at((0, .79, 0), bone=T):
        if i == 0:
            s.tube([(0, -.03, 0), (0, .06, 0)], .012, 'silver', n=5); board(s, crescent_(.11), .045, 'glow', (.01, .13, 0), (0, 0, 20), .010)
        elif i == 1:
            s.paint('pet', 'leaf', C('#e8506a'), color2=C('#ffb0b8'), veins=False); s.tube([(0, -.03, 0), (0, .08, 0)], .012, 'stem', n=5); flower(s, (0, .085, 0), .12, 7, 'pet', 'glow', (0, 1, .25), None, .6, 2)
        elif i == 2:
            s.tube([(0, -.03, 0), (0, .03, 0)], .020, 'gold', n=6); scallop(s, .16, 'cloth2', 7, 150, .14, .05, .02, .03, 'cloth', (-10, 0, 0), (0, -.010, -.005)); ball(s, (0, .06, .015), .040, 'glow', n=10, k=6)
        elif i == 3:
            birds_(s); s.paint('coat7', 'fur', C('#2f3f58'), freq=20.); s.paint('quill7', 'leaf', C('#2a7a8a'), color2=C('#8a5ac8'), veins=False); bird(s, (0, -.012, 0), .060, 'coat7', belly='coat7', quill='quill7', name='Star', parent=T, tail=.7)
        else:
            s.paint('wool_', 'plain', C('#fffaf2'), brush=.12); s.paint('face', 'plain', C('#4a3a48')); [ball(s, (x, y, z), r, 'wool_', n=9, k=6) for x, y, z, r in ((0, .03, -.02, .065), (-.045, .035, 0, .048), (.045, .035, 0, .048), (0, .085, -.015, .045))]; ball(s, (0, .055, .050), (.036, .042, .034), 'face', n=10, k=6); [ball(s, (q * .017, .068, .078), .008, 'white', n=6, k=4) for q in (-1, 1)]
    lit(s, (0, .80, 0), 1.3, None, .34); s.fx('stars', (0, .95, 0), n=6, spread=.8, rise=1.0, size=.07); s.fx('ray', (0, .82, 0), n=1, size=.7)


@prop('Hall', n=4, solid=.8)
def Grave(s, i):
    """A headstone from the castle's own yard, that's sunk to one side to get comfortable: 0 a cat's, 1 a ghost's who keeps putting its head round it, 2 a pumpkin's, 3 one that says it only wanted a rest."""
    TOMB.on(s); s.paint('sto', 'stone', C(('#a89cb4', '#9aa0b4', '#b0a090', '#a8a0a8')[i]), crack=6.); s.paint('moss', 'foliage', C('#5a8a5a'), color2=lt('#5a8a5a', .3)); O = (loop([(-.34, 0), (.34, 0), (.35, .60), (.36, .98), (.22, .80), (0, .78), (-.22, .80), (-.36, .98), (-.35, .60)], 2), [(-.33, 0), (.33, 0)] + [(math.cos(a) * .33, .62 + math.sin(a) * .36) for a in np.linspace(0, math.pi, 11)], loop([(-.36, 0), (.36, 0), (.42, .34), (.30, .72), (0, .80), (-.30, .72), (-.42, .34)], 3), loop([(-.38, 0), (.38, 0), (.38, .80), (.33, .90), (.27, .80), (.22, .68), (0, .80), (-.22, .68), (-.27, .80), (-.33, .90), (-.38, .80)], 3))[i]
    block(s, (0, .06, .02), (.98, .14, .44), 'sto', .03); t = (6, -7, 4, -10)[i]
    with s.at((0, .08, 0), (-4, 0, t)):
        board(s, O, .16, 'sto', bevel=.03); s.stamp(('paw', 'moon', 'star', 'eye')[i], (0, .52, .080), .24, '#4a4058', (0, 0, 1)); [s.tube([(-.18 + .02 * k, .30 - .07 * k, .082), (.18 - .03 * k, .30 - .07 * k, .082)], .008, 'ink', n=4) for k in range(2)]
    [ball(s, (x, y, z), (r, r * .6, r * .8), 'moss', n=9, k=5) for x, y, z, r in ((-.40, .12, .16, .10), (.36, .12, .18, .08), (.10, .13, .20, .07), (-.10, .10, -.18, .09))]
    if i == 0:
        c = s.joint('Cat', (.30, .13, .16)); s.move(c, 4.0, None, tall=[1, 1.05, 1, .98]); s.paint('catb', 'fur', C('#4a4458')); ball(s, (.30, .20, .16), (.11, .10, .10), 'catb', n=12, k=7, bone=c); h = s.joint('Face', (.30, .28, .20), c); s.look(h, 5.0, 60, 15); ball(s, (.30, .345, .20), (.080, .070, .072), 'catb', n=12, k=7, bone=h); [s.tube([(.30 + q * .045, .39, .19), (.30 + q * .062, .455, .185)], [.028, .003], 'catb', n=5, bone=h) for q in (-1, 1)]; [ball(s, (.30 + q * .030, .355, .262), (.013, .016, .008), 'glow', n=7, k=4, bone=h) for q in (-1, 1)]; k = s.joint('Tail', (.38, .15, .08), c); s.move(k, 3.0, None, ry=[0, 16, 0, -16]); cane(s, [(.37, .16, .08), (.50, .15, .02), (.54, .24, .0)], [(0, .026), (1, .016)], 'catb', 9, 7, bone=k)
    elif i == 1:
        g = s.joint('Ghost', (-.36, .30, -.16)); s.move(g, 6.0, 3.0, x=[0, -.16, -.17, -.14, 0], rz=[0, 12, 10, 12, 0]); s.paint('boo', 'plain', C('#e0fff0'), brush=.06); s.rings([s.ring((-.24, y, -.18), r, r * .8, 16) for y, r in ((.10, .15), (.30, .155), (.52, .15), (.66, .11), (.72, .04))], 'boo', crease=60, bone=g); [ball(s, (-.24 - .035 + .075 * q - .03, .54, -.066), (.020, .030, .010), 'ink', n=8, k=5, bone=g) for q in (0, 1)]; ball(s, (-.262, .455, -.062), (.018, .022, .010), 'ink', n=8, k=5, bone=g); s.fx('wisps', (-.34, .5, -.16), n=2, size=.12, rise=.5, spread=.1)
    elif i == 2:
        s.paint('pump', 'glaze', C('#f08a2a')); p = s.joint('Pumpkin', (-.32, .12, .20)); s.move(p, 5.0, 1.0, rz=[0, 6, -5, 0]); m = 24; s.rings([[(-.32 + math.cos(TAU * k / m) * r * (1 + .07 * math.cos(TAU * k / m * 8)), y, .22 + math.sin(TAU * k / m) * r * (1 + .07 * math.cos(TAU * k / m * 8))) for k in range(m)] for r, y in ((.07, .12), (.15, .16), (.175, .24), (.14, .32), (.05, .345))], 'pump', crease=60, bone=p); s.tube([(-.32, .335, .22), (-.31, .39, .22), (-.28, .41, .22)], [.022, .016, .012], 'stem', n=6, bone=p); [layers(s, sized([(-1, -.6), (1, -.6), (0, 1)], .034), [(0, -.02), (.002, .010)], 'glow', (-.32 + q * .065, .265, .384), bone=p) for q in (-1, 1)]; layers(s, sized(loop([(-1, .5), (-.5, -.3), (.5, -.3), (1, .5), (0, .1)], 3), .085, .034), [(0, -.03), (.002, .010)], 'glow', (-.32, .195, .388), bone=p); lit(s, (-.32, .24, .46), .6, None, .3, '#ffa040')
    else:
        h = s.joint('Hand', (.02, .12, .26)); s.move(h, 7.0, 2.4, ry=[0, 24, -20, 22, 0], tall=[1, 1.06, 1.06, 1.06, 1]); s.paint('bonec', 'plain', C('#f0e8d8')); ball(s, (.02, .10, .26), (.13, .05, .11), 'soil', n=12, k=5); [s.tube([(.02 + q * .014, .10, .26), (.02 + q * .012, .26, .26)], .012, 'bonec', n=6, bone=h) for q in (-1, 1)]; ball(s, (.02, .28, .26), (.038, .036, .022), 'bonec', n=9, k=5, bone=h); [s.tube([(.02 + (k - 2) * .016, .30, .26), (.02 + (k - 2) * .024, .36 - .008 * abs(k - 2), .265), (.02 + (k - 2) * .028, .40 - .014 * abs(k - 2), .262)], [.010, .009, .007], 'bonec', n=5, bone=h) for k in range(5)]
    s.fx('fireflies', (0, .6, .1), n=2, spread=.6, rise=.5, colour='#a0ffd0')
