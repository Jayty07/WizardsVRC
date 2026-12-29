"""What people have left out of doors: picnics, washing, hives, barrows, beds of cabbages; and the castle's banners, doors, curtains and window seats (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from hall_garden import fan, petal
from hall_grounds import clump, sway
from hall_grotto import SEA
from hall_life import GROW
from hall_market import FAIR
from hall_school import SCHOOL
from hall_stars import SKY
from hall_theatre import PLAY
from hall_tree import TREE
from hall_upper import CATS, DOZE, FOX
from props import prop


def spread_(s, w, d, a, b, kind='check', edge='#fff4e4', size=.17, name='rugc'):
    """A cloth on the grass, not quite flat: check, stars or stripes."""
    s.paint(name, 'velvet', C('#ffffff')); q = np.random.default_rng(int(w * 100)); W = q.uniform(-1, 1, 4) * 2.2
    s.sheet(lambda u, v: ((u - .5) * w * (1 + .012 * math.sin(v * 9)), .022 + .010 * math.sin(u * 5 + W[0]) * math.sin(v * 4 + W[1]), (.5 - v) * d * (1 + .012 * math.sin(u * 7))), 8, 7, .016, name)

    def fn(x, z, T):
        k, m = np.floor(x / size) % 2 == 0, np.floor(z / size) % 2 == 0
        c = np.where((k & m)[:, None], C(a), np.where((k | m)[:, None], mixc(a, b, .5), C(b))) if kind == 'check' else np.where(k[:, None], C(a), C(b)) if kind == 'stripes' else np.tile(C(a), (len(x), 1)); d_ = np.minimum(w / 2 - np.abs(x), d / 2 - np.abs(z)); return np.where((d_ < .07)[:, None], C(edge), c), wool(x, z)
    painted(s, name, fn)


def basket(s, at, yaw=0, r=.26, bone=None):
    """A picnic hamper with its lid up."""
    s.paint('wick', 'wicker', C('#c08a4a'), size=.05)
    with s.at(at, (0, yaw, 0), bone=bone):
        s.rings([s.ring((0, y, 0), a, b, 16, power=3.4) for y, a, b in ((0, r * .86, r * .62), (.02, r * .92, r * .66), (.24, r, r * .72), (.27, r * 1.06, r * .77), (.27, r * .95, r * .67), (.10, r * .88, r * .60))], 'wick', cap1=True, crease=50); s.tube(bend([(-r, .22, 0), (-r * .8, .46, 0), (0, .56, 0), (r * .8, .46, 0), (r, .22, 0)], 9), .018, 'wick', n=6)
        s.paint('nap', 'velvet', C('#e84a5a'), motif='dots', motif_size=.05, motif_color='#ffffff', motif_w=.3); s.mesh([(-r * .5, .15, -r * .5), (r * .45, .16, -r * .45), (r * .9, .285, r * .5), (0, .275, r * .60), (r * .55, .10, r * 1.02)], [(0, 1, 2, 3), (3, 2, 1, 0), (3, 2, 4), (4, 2, 3)], 'nap', orient=False)


# ------------------------------------------------------------------ picnics: 0 cake, and ants 1 a parasol and a ukulele 2 on the roof with the stars 3 mice
@prop('Hall', n=4, shade=True, dens=52)
def Picnic(s, i):
    """A picnic, and who else has come to it (2.7 x 2.3 m)."""
    (FAIR, SEA, SKY, FOX)[i].on(s)
    if i == 0:
        spread_(s, 2.6, 2.2, '#e84a5a', '#ffffff', size=.20); basket(s, (-.80, .025, -.55), 24); turned(s, [(.13, .02), (.15, .03), (.03, .05), (.03, .15), (.24, .17), (.25, .19), (0, .185)], 'china', (.30, 0, -.35), n=16); s.paint('cake', 'velvet', C('#8a5230')); s.paint('ice', 'glaze', C('#ffb0d0')); s.rings([[(.30 + x * r, y, -.35 + z * r) for x, z in [(0, 0)] + [(math.sin(a), math.cos(a)) for a in np.linspace(.62, TAU, 17)]] for y, r in ((.186, .19), (.27, .195), (.275, .20), (.32, .195))], ['cake', 'ice', 'ice'], cap1='ice', crease=30); [ball(s, (.30 + math.sin(a) * .15, .335, -.35 + math.cos(a) * .15), .024, 'red', n=7, k=5) for a in np.linspace(.9, 5.9, 7)]
        turned(s, [(.05, .025), (.12, .04), (.14, .12), (.11, .20), (.05, .23)], 'accent', (-.15, 0, .28), n=14); ball(s, (-.15, .245, .28), .024, 'gold', n=7, k=5); s.tube([(-.03, .10, .28), (.07, .15, .28), (.10, .22, .28)], [.026, .018, .014], 'accent', n=7); s.ringtube((-.285, .13, .28), .055, .012, 'accent', n=11, k=5, arc=230, rot=(0, 0, 65)); s.fx('steam', (.11, .24, .28), n=3, size=.12, rise=.35)
        for x, z in ((.42, .42), (-.62, .55)):
            turned(s, [(.075, .025), (.085, .032), (.03, .04), (.03, .045), (.045, .075), (.05, .10), (.04, .10)], 'china', (x, 0, z), n=11)
        a_ = s.joint('Ants', (.55, .03, -.10)); s.move(a_, 9.0, None, x=[0, .14, .30, .46, .58, .46, .30, .14], z=[0, .10, .16, .26, .34, .26, .16, .10], y=[0, .002, 0, .002, 0, .002, 0, .002]); s.paint('sli', 'velvet', C('#8a5230'))
        with s.at((.55, .018, -.10), (0, 60, 0), bone=a_):
            s.mesh([(-.055, .035, -.09), (.055, .035, -.09), (0, .035, .10), (-.055, .13, -.09), (.055, .13, -.09), (0, .13, .10)], [(0, 1, 2), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], 'sli'); s.mesh([(-.056, .13, -.091), (.056, .13, -.091), (0, .13, .101), (-.056, .145, -.091), (.056, .145, -.091), (0, .145, .101)], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], 'ice'); [(ball(s, (x, .022, z), (.012, .014, .012), 'ink', n=6, k=4), ball(s, (x, .024, z + .017), .011, 'ink', n=6, k=4), ball(s, (x, .022, z - .020), (.013, .012, .016), 'ink', n=6, k=4), [s.tube([(x, .022, z), (x + q * .022, .001, z + e)], .003, 'ink', n=3) for q in (-1, 1) for e in (-.014, .012)]) for x, z in ((-.04, -.07), (.04, -.07), (0, .06), (0, -.02))]
    elif i == 1:
        spread_(s, 2.6, 2.2, '#ffd86a', '#fff6e0', 'stripes', '#2a8a98', .22); s.tube([(-.55, 0, -.55), (-.40, 2.42, -.45)], .032, 'palet', n=8); p = s.joint('Shade', (-.40, 2.35, -.45)); spin(s, p, 26.0); m = ('sh0', 'sh1'); s.paint('sh0', 'velvet', C('#2a9aa8')); s.paint('sh1', 'velvet', C('#fff2dc'))
        with s.at((-.40, 2.30, -.45), bone=p):
            for k in range(10):
                a0, a1 = TAU * k / 10, TAU * (k + 1) / 10; P = [(math.sin(a) * r, y, math.cos(a) * r) for r, y in ((.03, .30), (.62, .16), (1.18, -.16), (1.20, -.30)) for a in (a0, (a0 + a1) / 2, a1)]; P[10] = tuple(np.array(P[10]) + [0, -.05, 0]); s.mesh(P, [(3 * r + c, 3 * r + c + 1, 3 * r + c + 4, 3 * r + c + 3) for r in range(3) for c in (0, 1)] + [(3 * r + c + 3, 3 * r + c + 4, 3 * r + c + 1, 3 * r + c) for r in range(3) for c in (0, 1)], m[k % 2], orient=False); s.tube([(0, .22, 0), (math.sin(a0) * 1.16, -.17, math.cos(a0) * 1.16)], .010, 'gold', n=4)
            s.tube([(0, .05, 0), (0, .38, 0)], .030, 'palet', n=7); ball(s, (0, .42, 0), .055, 'gold', n=10, k=6)
        with s.at((.55, .075, -.20), (90, 30, 0)):                      # a ukulele, playing something it knows
            u = s.joint('Uke', (0, 0, 0)); s.move(u, .9, None, rz=[0, 1.6, 0, -1.6]); s.paint('uk', 'oak', C('#c87a3a'), grain='y')
            with s.at((0, 0, 0), bone=u):
                layers(s, loop([(0, -.30), (.17, -.22), (.12, -.04), (.13, .09), (0, .15), (-.13, .09), (-.12, -.04), (-.17, -.22)], 2), [(.01, -.05), (0, -.04), (0, .04), (.01, .05)], 'uk'); s.blob((0, .0, -.051), (.045, .045, .006), 'night', n=11, k=3); block(s, (0, .30, -.045), (.045, .34, .025), 'darky', .006); block(s, (0, .50, -.040), (.075, .10, .022), 'uk', .008); [s.tube([(x, -.17, -.062), (x, .50, -.062)], .0025, 'white', n=3) for x in (-.013, -.004, .005, .014)]; block(s, (0, -.17, -.056), (.09, .016, .014), 'darkx', .003); [ball(s, (q * .045, y, -.04), .011, 'gold', n=5, k=4) for q in (-1, 1) for y in (.475, .52)]
        s.fx('notes', (.55, .20, -.20), n=3, spread=.2); s.paint('lem', 'glass', C('#ffe070')); turned(s, [(.075, .008), (.09, .05), (.085, .25), (.07, .29)], 'lem', (.10, 0, .45), n=13); s.ringtube((.10, .16, .555), .055, .011, 'lem', n=10, k=5, rot=(0, 90, 0)); [turned(s, [(.034, .008), (.042, .13)], 'lem', (x, 0, z), n=9) for x, z in ((.38, .40), (.36, .62))]; s.paint('mel', 'glaze', C('#3a9a3a'), motif='stripes', motif_size=.10, motif_color='#1f6a2a'); s.paint('melr', 'velvet', C('#ff4a5a'), motif='dots', motif_size=.05, motif_color='#2a1a1a', motif_w=.16)
        with s.at((-.30, .012, .55), (0, 25, 0)):
            n = 11; R = [[(math.cos(a) * r, math.sin(a) * r * .95 + .005, z) for a in np.linspace(math.pi, 0, n)] for r, z in ((.25, -.085), (.25, .085))]; V = R[0] + R[1] + [(0, .0, -.085), (0, .0, .085)]; s.mesh(V, [(k + 1, k, k + n, k + n + 1) for k in range(n - 1)] + [(0, n - 1, 2 * n - 1, n)], 'mel', orient=False); s.mesh(V, [(2 * n, k, k + 1) for k in range(n - 1)] + [(2 * n + 1, k + n + 1, k + n) for k in range(n - 1)], 'melr', orient=False)
        basket(s, (.95, .025, .60), -20, .24)
    elif i == 2:
        spread_(s, 2.6, 2.2, '#2a3478', '#2a3478', 'plain', '#ffd870'); [s.stamp('star', (x, .03, z), r, '#ffe8a0', (0, 1, 0), (0, 0, 1), deep=.05, relief=.1, turn=t) for x, z, r, t in ((-.8, .6, .22, 10), (.2, .75, .16, 30), (.9, -.2, .24, 0), (-.2, -.7, .18, 50), (.6, .4, .13, 20), (-.95, -.3, .15, 5))]; s.stamp('moon', (-.15, .03, .12), .62, '#ffe8a0', (0, 1, 0), (0, 0, 1), deep=.05, relief=.1)
        [pillow(s, (x, .10, z), (.62, .20, .52), m, rot=(0, a, 0), pipe='trim', button='gold') for x, z, a, m in ((-.72, -.62, 18, 'accent'), (.50, -.70, -12, 'cloth2'))]; t = s.joint('Tube', (.72, .78, .30)); s.move(t, 11.0, None, ry=[0, 24, 10, -20], rx=[0, 8, -6, 4]); [s.tube([(.72, .74, .30), (.72 + math.sin(a) * .34, .02, .30 + math.cos(a) * .34)], [.022, .016], 'woodt', n=6) for a in (0, TAU / 3, 2 * TAU / 3)]; ball(s, (.72, .76, .30), .050, 'gold', n=9, k=6)
        with s.at((.72, .80, .30), (-38, 210, 0), bone=t):
            s.tube([(0, 0, -.30), (0, 0, .10)], .055, 'accent', n=12); s.tube([(0, 0, .08), (0, 0, .42)], .072, 'cloth', n=13); [s.belt((0, 0, z), r, r, .030, .010, 'gold', n=13, tilt=(90, 0, 0)) for z, r in ((-.28, .055), (.09, .072), (.40, .073))]; s.tube([(0, 0, -.29), (0, 0, -.36)], [.030, .040], 'gold', n=10); s.blob((0, 0, .418), (.066, .066, .012), 'glass', n=12, k=3)
        s.fx('stars', (.50, 1.15, .02), 'Tube', n=2, spread=.05, rise=.3); turned(s, [(.09, .02), (.11, .05), (.11, .24), (.09, .30), (.06, .32), (.07, .36), (.05, .40), (0, .405)], 'copper', (-.45, 0, .78), n=13); s.ringtube((-.33, .19, .78), .07, .012, 'darkt', n=11, k=5, arc=200, rot=(0, 0, -100)); [(turned(s, [(.045, .025), (.052, .04), (.050, .11), (.045, .11)], m, (x, 0, z), n=11), s.ringtube((x + .058, .068, z), .025, .008, m, n=9, k=4), s.fx('steam', (x, .14, z), n=2, size=.09, rise=.3)) for x, z, m in ((-.15, .80, 'cloth2'), (-.75, .35, 'accent'))]; block(s, (-.15, .045, -.28), (.34, .035, .26), 'page', .008, (0, 24, 0)); block(s, (.02, .062, -.24), (.012, .012, .20), 'gold', .003, (0, 60, 0)); candle(s, (.18, .014, .62), .14, .022, 'gold')
    else:                                                               # it's their cheese, and they'd like you to know it
        spread_(s, 1.7, 1.5, '#5a9ad8', '#ffffff', size=.12); s.paint('chz', 'velvet', C('#ffc83a')); s.paint('hol', 'plain', C('#c88a1a')); O = [(0, .42), (-.30, -.26), (.30, -.26)]
        with s.at((0, .022, -.10), (0, 18, 0)):
            layers(s, O, [(.015, 0), (0, .02), (0, .30), (.015, .32)], 'chz', rot=(-90, 0, 0), crease=30); [s.blob(p, r, 'hol', n=9, k=4) for p, r in (((-.13, .20, .270), (.045, .04, .010)), ((.10, .10, .270), (.035, .03, .010)), ((.02, .24, .268), (.028, .025, .010)), ((-.10, .322, .05), (.05, .008, .045)), ((.08, .322, .14), (.04, .008, .035)))]
        fur(s, 'mou', '#b8a8b8'); fur(s, 'mou2', '#d8b890'); s.paint('ear', 'velvet', C('#ffc0c8')); s.paint('ber', 'glaze', C('#e8283a'), motif='dots', motif_size=.03, motif_color='#ffe8a0', motif_w=.2)
        for k, (x, z, a, m, c) in enumerate(((-.55, .15, 60, 'mou', 'cloth'), (.54, .25, -55, 'mou2', 'accent'), (.10, .55, 170, 'mou', 'cloth2'))):
            j = s.joint('Mouse%d' % k, (x, .02, z)); s.move(j, 3.1 + .6 * k, None, k, rx=[0, 4, 0, -3], tall=[1, 1.02, 1, .985])
            with s.at((x, .018, z), (0, a, 0), bone=j):
                turned(s, [(.075, 0), (.095, .04), (.090, .12), (.060, .19), (.035, .215)], m, n=11, crease=80); turned(s, [(.098, .06), (.099, .08), (.078, .165), (.060, .185)], c, n=11); [ball(s, (q * .050, .012, .085), (.028, .018, .045), m, n=8, k=4) for q in (-1, 1)]; [s.tube([(q * .070, .135, .02), (q * .085, .10, .075), (q * .030, .115, .115)], .015, m, n=5) for q in (-1, 1)]; turned(s, [(.018, .095), (.026, .10), (.028, .14)], 'china', (0, 0, .118), n=8); head(s, (0, .195, .005), .075, m, 'ear', 'round', parent=j, name='H%d' % k, ear=1.4)
            t = s.joint('Tail%d' % k, (x, .04, z), j); s.move(t, 2.2, None, k, ry=[0, 16, 0, -16]); d = np.array([-math.sin(math.radians(a)), 0, -math.cos(math.radians(a))]); s.tube(bend([np.array([x, .04, z]) + d * .07, np.array([x, .02, z]) + d * .20 + [d[2] * .06, 0, -d[0] * .06], np.array([x, .03, z]) + d * .30], 7), [(0, .010), (1, .004)], 'ear', n=5, bone=t)
        [(turned(s, [(0, .02), (.028, .045), (.040, .085), (.030, .11), (0, .118)], 'ber', (x, 0, z), n=9), [petal(s, (x, .112, z), (x + math.sin(b) * .045, .122, z + math.cos(b) * .045), .022, 'leaf') for b in np.linspace(0, TAU, 6)[:-1]]) for x, z in ((.32, -.42), (.42, -.34), (-.38, -.36))]; s.fx('crumbs', (.10, .22, .30), n=4)


# ------------------------------------------------------------------ washing day: 0 the wizards' 1 the ghosts' (or sheets) 2 a bear's and a mouse's
@prop('Hall', n=3, solid=None, dens=46)
def WashLine(s, i):
    """A line of washing between two posts, four and a half metres of it, blowing about."""
    (SKY, DOZE, FOX)[i].on(s); w = 2.15; H = 2.25; Y = lambda x: H - .16 * (1 - (x / w) ** 2)
    for q in (-1, 1):
        s.tube([(q * w, 0, 0), (q * (w + .03), H + .10, 0)], [.060, .045], 'woodt', n=8); s.tube([(q * w, H - .04, -.30), (q * w, H - .04, .30)], .030, 'woodz', n=6); s.tube([(q * w, H - .45, 0), (q * w, H - .06, .24)], .020, 'woodt', n=5); s.tube([(q * w, H - .45, 0), (q * w, H - .06, -.24)], .020, 'woodt', n=5); ball(s, (q * (w + .03), H + .13, 0), .055, 'gold', n=9, k=6); boulder(s, (q * w + .07, .06, .08), (.14, .10, .12), 'stone', q + 4, 8, 5)
    s.tube([(x, Y(x), 0) for x in np.linspace(-w, w, 11)], .010, 'rope', n=4)

    def pegged(x, x2, name, k):
        """A joint for something pegged up between two places on the line, and its pegs."""
        j = s.joint(name, ((x + x2) / 2, Y((x + x2) / 2), 0)); s.move(j, 2.1 + .13 * k, None, k * .4, rx=[4, 17, 8, -5], ry=[0, 3, 0, -3]); [block(s, (p, Y(p) + .005, 0), (.022, .085, .030), 'palex', .005) for p in (x, x2)]; return j

    def cloth_(x, x2, drop, mat, name, k, shape=lambda u, v: 1.0, wave=.05):
        j = pegged(x + .04, x2 - .04, name, k); e = s.joint(name + 'E', ((x + x2) / 2, H - drop * .55, 0), j); s.move(e, 2.1 + .13 * k, None, k * .4 + .35, rx=[0, 12, 4, -10]); m = (x + x2) / 2; top = lambda u: Y(x + (x2 - x) * u) - .004; s.sheet(lambda u, v: (m + (u - .5) * (x2 - x) * shape(u, v), top(u) - drop * v, wave * math.sin(u * 9 + k) * v), 6, 6, .016, mat, bone=lambda p: [(j, 1 - t), (e, t)] if 0 < (t := min(1, max(0, (H - drop * .35 - p[1]) / (drop * .4)))) < 1 else (e if p[1] < H - drop * .5 else j)); return j, e

    def sock(x, mat, k, l=.34):
        j = pegged(x, x, 'Sock%d' % k, k + 5); s.tube([(x, Y(x) + .01, 0), (x, Y(x) - l * .72, 0), (x + .02, Y(x) - l, .02), (x + .03, Y(x) - l * 1.02, .12)], [.045, .042, .048, .036], mat, n=8, flat=(1, .55), crease=80, bone=j); s.belt((x, Y(x) - .035, 0), .049, .030, .05, .006, 'white', n=9, bone=j)
    if i == 0:
        s.paint('rob1', 'velvet', C('#3a4ac0'), motif='star', motif_size=.20, motif_color='#ffe070'); s.paint('rob2', 'velvet', C('#8a3ac0'), motif='dots', motif_size=.16, motif_color='#ffd0f0'); s.paint('hatw', 'velvet', C('#3a4ac0'), motif='star', motif_size=.12, motif_color='#ffe070')
        for x, m, k in ((-1.45, 'rob1', 0), (.55, 'rob2', 2)):
            j, e = cloth_(x - .32, x + .32, 1.35, m, 'Robe%d' % k, k, lambda u, v: .62 + .62 * v); [s.sheet(lambda u, v, q=q: (x + q * (.18 + .42 * u), Y(x) - .02 - .46 * u - .26 * v, .012 + .02 * math.sin(v * 6)), 4, 3, .014, m, bone=j) for q in (-1, 1)]; s.belt((x, Y(x) - .015, .0), .11, .03, .05, .010, 'gold', n=10, bone=j)
        x = -.42; j = pegged(x, x, 'Hat', 1); turned(s, [(.02, 0), (.10, -.34), (.12, -.40), (.25, -.42), (.24, -.435), (.11, -.42)], 'hatw', (x, Y(x), 0), n=13, bone=j); s.belt((x, Y(x) - .375, 0), .118, .118, .035, .006, 'gold', n=13, bone=j); [sock(x, m, k) for k, (x, m) in enumerate(((1.20, 'cloth'), (1.40, 'cloth2'), (1.60, 'cloth'), (1.80, 'accent')))]; s.fx('stars', (0, 1.2, 0), n=3, spread=1.4, rise=.5)
    elif i == 1:                                                        # one of these isn't a sheet
        s.paint('she', 'velvet', C('#f4f0ff')); s.paint('she2', 'velvet', C('#ffd0e0'), motif='stripes', motif_size=.16, motif_color='#ffffff'); cloth_(-1.95, -.75, 1.35, 'she2', 'Sheet0', 0, wave=.08); cloth_(.95, 1.95, 1.25, 'she', 'Sheet1', 2, wave=.08); x = .10; j = pegged(x - .14, x + .14, 'Boo', 1); e = s.joint('BooE', (x, 1.45, 0), j); s.move(e, 2.4, None, .3, rx=[0, 9, 0, -9], rz=[0, 6, 0, -6]); s.paint('boo', 'velvet', C('#e8fbff'))
        s.rings([[(x + math.sin(a) * r, y + (.05 * math.sin(a * 5) if y < 1.2 else 0), math.cos(a) * r * .62) for a in np.linspace(0, TAU, 21)[:-1]] for y, r in ((2.13, .05), (2.10, .17), (1.98, .27), (1.78, .32), (1.50, .33), (1.25, .38), (1.02, .45))], 'boo', cap1=False, orient=True, crease=80, bone=lambda p: e if p[1] < 1.5 else j); s.rings([[(x + math.sin(a) * r, y + (.05 * math.sin(a * 5) if y < 1.2 else 0), math.cos(a) * r * .62) for a in np.linspace(0, TAU, 21)[:-1]] for y, r in ((1.50, .32), (1.25, .37), (1.02, .45))][::-1], 'boo', cap0=False, cap1=False, orient=False, crease=80, bone=lambda p: e if p[1] < 1.5 else j)
        with s.at(bone=j):
            [ball(s, (x + q * .10, 1.83, .185), (.042, .062, .020), 'ink', n=9, k=6) for q in (-1, 1)]; ball(s, (x, 1.70, .203), (.035, .045, .014), 'ink', n=8, k=5); [ball(s, (x + q * .19, 1.74, .165), (.035, .020, .010), 'she2', n=7, k=4) for q in (-1, 1)]
        [s.tube([(x + q * .29, 1.62, .06), (x + q * .46, 1.50 + .06 * q, .14), (x + q * .50, 1.38, .16)], [.075, .055, .03], 'boo', n=7, crease=80, bone=j) for q in (-1, 1)]; s.fx('what', (x, 2.35, .1), near=3.0); s.fx('ghosts', (x, 1.6, 0), n=1, near=2.4)
    else:
        s.paint('jum', 'knit', C('#d8583a')); s.paint('jum2', 'knit', C('#fff0dc')); x = -1.05; j, e = cloth_(x - .58, x + .58, 1.15, 'jum', 'Jumper', 0, lambda u, v: .84 + .10 * v); [s.tube([(x + q * .46, Y(x) - .10, 0), (x + q * .74, Y(x) - .52, .02), (x + q * .70, Y(x) - .92, .03)], [.17, .145, .125], 'jum', n=10, flat=(1, .35), crease=80, bone=j) for q in (-1, 1)]; s.stamp('paw', (x, 1.60, .02), .40, '#fff0dc', (0, 0, 1), deep=.10, relief=.2); s.tube([(x - .46, Y(x) - 1.10, .02), (x + .46, Y(x) - 1.10, .02)], .055, 'jum2', n=7, flat=(1, .5), bone=e)
        [sock(x, 'jum2' if k % 2 else 'jum', k, .52) for k, x in enumerate((.02, .30))]
        for k in range(6):                                              # hers, a size or two down
            x = .72 + .21 * k; j = pegged(x - .045, x + .045, 'Wee%d' % k, k + 3); m = ('cloth', 'accent', 'cloth2')[k % 3]; s.sheet(lambda u, v: (x + (u - .5) * (.13 + .05 * v), Y(x) - .002 - .19 * v, .010 * math.sin(u * 6 + k)), 3, 3, .010, m, bone=j); [s.tube([(x + q * .06, Y(x) - .02, 0), (x + q * .115, Y(x) - .085, 0)], .022, m, n=6, flat=(1, .5), bone=j) for q in (-1, 1)]
        s.fx('bubbles', (0, .2, .2), n=6, spread=1.2, rise=1.2); s.paint('wick', 'wicker', C('#c08a4a'), size=.05); turned(s, [(.20, 0), (.27, .05), (.30, .24), (.32, .26), (.29, .26), (.26, .12)], 'wick', (.35, 0, .55), n=15); ball(s, (.35, .17, .55), (.285, .11, .285), 'cloth', n=12, k=5); [ball(s, (.35 + x, .24, .55 + z), (.13, .09, .12), m, n=9, k=5) for x, z, m in ((-.08, .02, 'cloth'), (.09, -.05, 'cloth2'), (.04, .09, 'accent'))]


# ------------------------------------------------------------------ hedges: 0 roses, and a rabbit 1 clipped in steps, a ball at each end
@prop('Hall', n=2, solid=.95, dens=36)
def HedgeWall(s, i):
    """Four metres of hedge."""
    (FAIR, TREE)[i].on(s); c0, c1 = (('#3f8a3a', '#8ac85a'), ('#4a9a3a', '#a8d85a'))[i]; s.paint('lf', 'leaves', C(c0), color2=C(c1), size=.27, c2_at=.70); s.paint('tp', 'leaf', mixc(c0, c1, .35), color2=C(c1), veins=False); q = np.random.default_rng(i); n = 13; Z = lambda t, u: .46 * (1 + .05 * math.sin(t * 13 + u * 5) + .04 * math.sin(t * 29 + 2 * u))
    prof = lambda t, k: [(p[0], p[1] * (1 + (.06 * math.sin(t * 9 + 1) if p[1] > 1 else 0))) for p in ((.42, 0), (.50, .10), (.50, .70), (.48, 1.25), (.36, 1.50), (0, 1.56), (-.36, 1.50), (-.48, 1.25), (-.50, .70), (-.50, .10), (-.42, 0))]; R = [[(x, y, z * (1 + .06 * math.sin(t * 17 + y * 4))) for z, y in prof(t, k)] for k, (t, x) in enumerate((k / n, -1.97 + 3.94 * k / n) for k in range(n + 1))]
    R = [[(x * .985, y * .94, z * .84) for x, y, z in R[0]]] + R[1:-1] + [[(x * .985, y * .94, z * .84) for x, y, z in R[-1]]]; s.rings(R, 'lf', crease=60)
    for k in range(34):
        x = q.uniform(-1.9, 1.9); e = (-1, 1)[k % 2]; y = q.uniform(.25, 1.45); z = .47 if y < 1.2 else .38; petal(s, (x, y, e * (z - .02)), (x + q.uniform(-.10, .10), y - q.uniform(.16, .24), e * (z + .10)), .18, 'tp', up=(0, .3, e))
    [petal(s, (x, 1.44, z), (x + q.uniform(-.1, .1), 1.70, z + q.uniform(-.1, .1)), .18, 'tp', up=(0, 0, 1)) for x, z in [(q.uniform(-1.8, 1.8), q.uniform(-.25, .25)) for _ in range(12)]]
    if i == 0:
        s.paint('ros', 'velvet', C('#ff6a8a')); s.paint('ros2', 'velvet', C('#fff0f4'))
        for k in range(16):
            x = -1.75 + 3.5 * ((k * .618) % 1); e = (-1, 1)[k % 2]; y = .35 + 1.0 * ((k * .381) % 1); p = np.array([x, y, e * .50]); m = 'ros' if k % 3 else 'ros2'; ball(s, p, .060, m, n=9, k=6); fan(s, p + [0, 0, e * .02], .090, 5, m, None, (0, .2, e), cup=.5, core=0)
        fur(s, 'rab', '#d8c0a8'); s.paint('ear', 'velvet', C('#ffc0c8')); h = s.joint('Rab', (.62, 1.46, .02)); s.move(h, 6.0, None, y=[0, 0, -.10, -.12, -.03]); head(s, (.62, 1.44, .02), .115, 'rab', 'rab', 'long', parent=h, inner='ear', name='RH'); s.fx('petals', (0, .4, .6), n=4, spread=1.4, rise=.9)
    else:
        for k, e in enumerate((-1, 1)):
            j = sway(s, 'Ball%d' % k, (e * 1.62, 1.45, 0), k, 1.4); s.tube([(e * 1.62, 1.40, 0), (e * 1.62, 1.75, 0)], .05, 'woodt', n=7, bone=j); clump(s, (e * 1.62, 1.98, 0), .36, 'lf', j, k + 3, 9, 'tp', 1.0, 1.22, .40)
        fur(s, 'sp', '#8a6a4a'); s.paint('beak', 'glaze', C('#ffb040'))
        for k, x in enumerate((-.32, .10, .30)):
            t_ = 1.56 * (1 + .06 * math.sin((x + 1.97) / 3.94 * 9 + 1)) - .012; b = s.joint('Sp%d' % k, (x, t_, 0)); hop(s, b, 4.0 + 1.3 * k, .05, 8)
            with s.at((0, t_ - 1.53, 0)):
                ball(s, (x, 1.59, 0), (.050, .054, .066), 'sp', n=10, k=6, bone=b); ball(s, (x, 1.655, .03), .040, 'sp', n=9, k=6, bone=b); s.tube([(x, 1.652, .064), (x, 1.647, .096)], [.010, .002], 'beak', n=4, bone=b); [ball(s, (x + e * .026, 1.665, .055), .0065, 'ink', n=5, k=4, bone=b) for e in (-1, 1)]; petal(s, (x, 1.60, -.04), (x, 1.625, -.15), .045, 'sp', b)
        s.fx('notes', (0, 1.85, 0), n=2, near=5.0, spread=.3)


# ------------------------------------------------------------------ knee high, along the walks: 0 box, with a ladybird 1 lavender
@prop('Hall', n=2, solid=.9, dens=44)
def HedgeLow(s, i):
    """Four metres of border, knee high."""
    (GROW, SKY)[i].on(s); q = np.random.default_rng(i + 3)
    if i == 0:
        s.paint('lf', 'leaves', C('#4a9a3a'), color2=C('#a8d85a'), size=.20, c2_at=.70); s.paint('tp', 'leaf', C('#6ab04a'), color2=C('#b8e06a'), veins=False); n = 13; prof = ((.24, 0), (.32, .06), (.33, .44), (.27, .62), (0, .67), (-.27, .62), (-.33, .44), (-.32, .06), (-.24, 0)); R = [[(x, y * (1 + .05 * math.sin(k * 1.9)), z * (1 + .07 * math.sin(k * 1.3 + y * 4))) for z, y in prof] for k, x in enumerate(np.linspace(-1.98, 1.98, n + 1))]; R[0] = [(x + .03, y * .9, z * .8) for x, y, z in R[0]]; R[-1] = [(x - .03, y * .9, z * .8) for x, y, z in R[-1]]; s.rings(R, 'lf', crease=60)
        for k in range(22):
            x = q.uniform(-1.85, 1.85); e = (-1, 1)[k % 2]; y = q.uniform(.12, .56); petal(s, (x, y + .05, e * .235), (x + q.uniform(-.07, .07), y - q.uniform(.08, .13), e * .385), .12, 'tp', up=(0, .3, e))
        skin = lambda x, y, e: np.interp((x + 1.98) / 3.96 * n, range(n + 1), [np.interp(y, [p[1] * (1 + .05 * math.sin(k * 1.9)) for p in prof[:4]], [p[0] * (1 + .07 * math.sin(k * 1.3 + p[1] * 4)) for p in (prof[:4] if e > 0 else [prof[8 - m] for m in range(4)])]) for k in range(n + 1)])
        for k, x in enumerate(np.linspace(-1.55, 1.55, 14)):
            y, e = .26 + .20 * ((k * .618) % 1), (-1, 1)[k % 2]; fan(s, (x, y, skin(x, y, e) - e * .006), .055, 5, 'china', 'gold', (0, .3, e))
        b = s.joint('Lady', (0, .66, 0)); s.move(b, 14.0, None, x=[-.22, -.1, .1, .22, .1, -.1, -.22], ry=[0, 0, 0, 90, 180, 180, 180]); s.paint('lad', 'glaze', C('#e83028'), motif='dots', motif_size=.035, motif_color='#2a1a1a', motif_w=.35)
        with s.at((0, .664, 0), (0, 90, 0), bone=b):
            ball(s, (0, .008, 0), (.042, .036, .050), 'lad', n=11, k=6); ball(s, (0, .010, .046), .020, 'ink', n=7, k=5)
    else:
        s.paint('lav', 'foliage', C('#8a6ae0'), color2=C('#d0b8ff'), freq=30.); s.paint('lvl', 'plain', C('#4a7a52')); s.paint('blade', 'leaf', C('#6a9a6a'), color2=C('#a8d0a0'), veins=False)
        for k in range(7):
            x = -1.72 + .575 * k; j = s.joint('Tuft%d' % k, (x, 0, 0)); s.move(j, 3.6, None, k * .45, rz=[0, 4, 0, -4], rx=[2, 0, -2, 0]); ball(s, (x, .02, 0), (.19, .10, .17), 'lvl', n=8, k=4, bone=j); [petal(s, (x + math.sin(q_) * .04, .11, math.cos(q_) * .04), (x + math.sin(q_) * (.30, .20)[v % 2], (.04, .24)[v % 2], math.cos(q_) * (.27, .18)[v % 2]), (.115, .080)[v % 2], 'blade', j, up=(0, 1, 0), dip=-.03) for v, q_ in enumerate(np.linspace(0, TAU, 15)[:-1] + k)]
            for m in range(13):
                a = m * 2.4 + k; r = .05 + .19 * ((m * .618) % 1); b = np.array([x + math.sin(a) * r * .55, .05, math.cos(a) * r * .55]); t = np.array([x + math.sin(a) * r * 2.0, .50 + .16 * (1 - r * 3) + q.uniform(-.03, .05), math.cos(a) * r * 2.0]); m2 = b + (t - b) * .62; s.tube([b, m2], .007, 'lvl', n=3, bone=j); s.tube([m2, m2 + (t - m2) * .5, t], [.012, .026, .008], 'lav', n=5, bone=j)
        s.fx('bees', (0, .75, 0), n=5, spread=1.3, rise=.2)


# ------------------------------------------------------------------ rings: 0 the lights dance 1 the band
@prop('Hall', n=2, dens=50)
def FairyRing(s, i):
    """A ring of little toadstools, two metres over; come at the right time and there's dancing."""
    (FAIR, SKY)[i].on(s); s.paint('stk', 'plain', C('#fff4e0'), brush=.2); s.paint('cp', 'mushroom', C(('#e84a3a', '#5a6ae0')[i]), dots=13., dot=C(('#fff8ec', '#a8f0ff')[i])); q = np.random.default_rng(i); n = 13
    for k in range(n):
        a = TAU * k / n + q.uniform(-.08, .08); r = .92 + q.uniform(-.05, .05); h = q.uniform(.16, .34); x, z = math.sin(a) * r, math.cos(a) * r; j = s.joint('Cap%d' % k, (x, 0, z)); s.move(j, 1.8, None, k * 1.8 / n, tall=[1, 1.10, 1, .93], rx=[0, 5 * math.cos(a), 0, -5 * math.cos(a)], rz=[0, -5 * math.sin(a), 0, 5 * math.sin(a)]); s.tube([(x, 0, z), (x, h, z)], [.036, .024], 'stk', n=7, bone=j); s.rings([s.ring((x, h + y, z), w, w, 12) for w, y in ((.02, -.01), (.10, -.03), (.115, 0), (.095, .05), (.05, .085), (.006, .095))], 'cp', cap0=False, crease=70, bone=j); k % 3 or tuft(s, (x * 1.10, 0, z * 1.10), 5, .20, .035, 'leaf', .7, seed=k)
    s.fx('fireflies', (0, .5, 0), n=8, spread=.7, rise=.35); s.fx('circle', (0, .02, 0), size=1.7, alpha=.55, colour=('#ffe890', '#8ad8ff')[i])
    if i == 1:                                                          # a snail on the drum and a beetle on the bass
        turned(s, [(.10, 0), (.115, .02), (.115, .13), (.10, .15), (0, .15)], 'cloth', (-.28, 0, 0), n=13); turned(s, [(.118, .125), (.118, .145)], 'gold', (-.28, 0, 0), n=13); s.paint('sna', 'velvet', C('#e0c090')); s.paint('snh', 'glaze', C('#ff8a5a'), trims=((.3, .36, C('#ffe8b0')), (.6, .66, C('#ffe8b0')))); b = s.joint('Drummer', (-.28, .15, 0)); s.move(b, .9, None, y=[0, .02, 0, .012], rx=[0, 6, 0, -3])
        with s.at((-.28, .148, 0), (0, 40, 0), bone=b):
            s.tube([(0, .012, -.11), (0, .022, 0), (0, .035, .07), (0, .10, .11)], [.01, .030, .030, .026], 'sna', n=7, crease=80); s.tube([(0, .085 + math.sin(t) * (.070 - .009 * t), -.025 + math.cos(t) * (.070 - .009 * t)) for t in np.linspace(-1.6, 5.4, 16)], [(0, .040), (1, .016)], 'snh', n=7, crease=80); [(s.tube([(q_ * .012, .095, .098), (q_ * .024, .165, .13)], .005, 'sna', n=4), ball(s, (q_ * .024, .167, .131), .009, 'ink', n=5, k=4)) for q_ in (-1, 1)]
        s.paint('fid', 'oak', C('#b8622a'), grain='y'); f = s.joint('Bass', (.28, 0, .05)); s.move(f, 1.8, None, rz=[0, 6, 0, -6])
        with s.at((.28, 0, .05), (-6, -20, 0), bone=f):
            layers(s, loop([(0, .01), (.10, .05), (.065, .15), (.085, .23), (0, .27), (-.085, .23), (-.065, .15), (-.10, .05)], 2), [(.008, -.035), (0, -.025), (0, .025), (.008, .035)], 'fid', crease=40); block(s, (0, .36, .022), (.022, .24, .016), 'darky', .004); ball(s, (0, .49, .022), .020, 'gold', n=7, k=5); [s.tube([(x, .06, .040), (x, .47, .034)], .0026, 'white', n=3) for x in (-.006, .006)]
        s.paint('btl', 'glaze', C('#2a8a5a')); ball(s, (.37, .13, -.07), (.055, .09, .045), 'btl', n=10, k=6); ball(s, (.36, .235, -.055), .036, 'ink', n=8, k=5); [ball(s, (.36 + q_ * .016, .245, -.024), .008, 'eyew', n=5, k=4) for q_ in (-1, 1)]; [s.tube([(.37 + q_ * .02, .06, -.07), (.37 + q_ * .035, 0, -.05)], .008, 'ink', n=4) for q_ in (-1, 1)]; s.tube([(.345, .16, -.04), (.29, .20, .06)], .007, 'ink', n=4); s.fx('notes', (0, .4, 0), n=4, spread=.4)


# ------------------------------------------------------------------ for bees: 0 three painted storeys 1 straw, and somebody's been at it
@prop('Hall', n=2, solid=.8)
def BeeHouse(s, i):
    """Where the bees live."""
    (GROW, FOX)[i].on(s)
    if i == 0:
        [s.tube([(x * .26, 0, z * .22), (x * .24, .24, z * .20)], [.030, .036], 'woodt', n=7) for x in (-1, 1) for z in (-1, 1)]; cs = ('#ffd050', '#8ad0e8', '#ff9ab8')
        for k in range(3):
            s.paint('box%d' % k, 'oak', C(cs[k]), planks=9, grain='x'); j = s.joint('Box%d' % k, (0, .22 + .27 * k, 0)) if k else None; k and s.move(j, 5.0, .7, k * .8, rz=[0, .8, -.7, .4, 0]); block(s, (0, .355 + .27 * k, 0), (.62 - .02 * k, .290, .54 - .02 * k), 'box%d' % k, .012, bone=j); [block(s, (q * (.315 - .01 * k), .39 + .27 * k, 0), (.03, .05, .16), 'white', .008, bone=j) for q in (-1, 1)]
        block(s, (0, .245, .34), (.50, .03, .18), 'palex', .006); block(s, (0, .285, .272), (.26, .05, .012), 'night', .003); s.paint('rf', 'glaze', C('#c8503a'), motif=None); s.mesh([(-.40, 1.03, -.36), (.40, 1.03, -.36), (.40, 1.03, .36), (-.40, 1.03, .36), (-.36, 1.30, 0), (.36, 1.30, 0), (-.40, .995, -.36), (.40, .995, -.36), (.40, .995, .36), (-.40, .995, .36)], [(3, 2, 5, 4), (1, 0, 4, 5), (0, 3, 4), (2, 1, 5), (9, 8, 2, 3), (7, 6, 0, 1), (6, 9, 3, 0), (8, 7, 1, 2), (6, 7, 8, 9)], 'rf'); ball(s, (0, 1.33, 0), .045, 'gold', n=9, k=6); s.fx('bees', (0, .7, .5), n=8, spread=.7, rise=.4, size=.11); tuft(s, (.36, 0, .25), 7, .28, .04, 'leaf', .7, joint='G', seed=2); [fan(s, (.40 + .07 * k, .26 + .04 * k, .30 - .1 * k), .05, 6, 'petal', 'gold', (0, 1, .4)) for k in ()]
    else:
        s.paint('str', 'rope', C('#f0c050'), turns=20); [s.tube([(math.sin(a) * .20, .36, math.cos(a) * .20), (math.sin(a) * .32, 0, math.cos(a) * .32)], [.034, .028], 'woodt', n=7) for a in np.linspace(0, TAU, 4)[:-1] + .4]; turned(s, [(.36, .34), (.38, .36), (.38, .40), (.36, .42), (0, .42)], 'woodx', n=17); h = s.joint('Hive', (0, .42, 0)); s.move(h, 2.0, None, tall=[1, 1.014, 1, .99], rz=[0, .8, 0, -.8]); P = []; y = .41
        for k in range(8):
            r = (.31, .325, .325, .31, .285, .25, .195, .12)[k]; P += [(r * .93, y), (r, y + .035), (r * .93, y + .072)]; y += .072
        turned(s, P + [(.02, y + .02), (.02, y + .07)], 'str', n=17, bone=h); s.blob((0, .52, .315), (.062, .060, .020), 'night', n=11, k=4, bone=h); s.paint('hon', 'glaze', C('#ffae20')); s.tube(bend([(.18, .80, .17), (.215, .68, .215), (.20, .56, .245), (.21, .47, .25), (.23, .425, .30)], 9), [(0, .012), (.5, .032), (1, .045)], 'hon', n=7, crease=80); ball(s, (.24, .422, .31), (.09, .014, .06), 'hon', n=11, k=4); fur(s, 'bea', '#8a5a34')
        s.stamp('paw', (-.22, .425, .24), .13, '#ffae20', (0, 1, 0), (0, 0, 1), deep=.03, relief=.1); s.fx('bees', (0, .85, .1), n=9, spread=.6, rise=.4, size=.11); s.fx('drips', (.27, .40, .36), n=1, rise=.38, colour='#ffb830')


# ------------------------------------------------------------------ barrows: 0 flowers, going to be sold 1 pumpkins, one of them looking at you
@prop('Hall', n=2, solid=.8, dens=50)
def FlowerCart(s, i):
    """A handcart under an awning (2.3 m, its handles to -x)."""
    (FAIR, FOX)[i].on(s); s.paint('cart', 'oak', C(('#3a8a8a', '#c8642a')[i]), planks=7, grain='x'); s.paint('aw0', 'velvet', C(('#ff8ab0', '#ffb84a')[i])); s.paint('aw1', 'velvet', C('#fff4e4'))
    for q in (-1, 1):
        s.ringtube((.10, .40, q * .52), .36, .032, 'darkx', n=24, k=6); turned(s, [(.075, -.05), (.085, 0), (.075, .05)], 'gold', (.10, .40, q * .52), (90, 0, 0), n=11); [s.tube([(.10, .40, q * .52), (.10 + math.cos(a) * .35, .40 + math.sin(a) * .35, q * .52)], .018, 'woodt', n=5) for a in np.linspace(0, TAU, 9)[:-1]]; s.tube([(.55, .66, q * .33), (-.78, .66, q * .33), (-1.22, .74, q * .33)], .028, 'woodt', n=7); s.tube([(-1.12, .72, q * .33), (-1.30, .755, q * .33)], .034, 'cloth', n=8); s.tube([(-.72, .66, q * .33), (-.80, 0, q * .33)], .026, 'woodt', n=6); s.tube([(.74, .62, q * .40), (.74, 1.98, q * .40)], .024, 'gold', n=7); s.tube([(-.66, .62, q * .40), (-.66, 1.98, q * .40)], .024, 'gold', n=7)
    s.tube([(.10, .40, -.52), (.10, .40, .52)], .026, 'iron', n=7); [s.tube([(.10 + e * .22, .69, q * .34), (.10, .40, q * .34)], .024, 'woodt', n=6) for q in (-1, 1) for e in (-1, 1)]; block(s, (.05, .70, 0), (1.52, .06, .90), 'cart', .010); [block(s, (.05, .80, q * .44), (1.52, .16, .035), 'cart', .008) for q in (-1, 1)]; [block(s, (.05 + q * .75, .80, 0), (.035, .16, .90), 'cart', .008) for q in (-1, 1)]; j = s.joint('Awning', (.04, 2.10, 0)); s.move(j, 3.6, None, rx=[0, 1.2, 0, -1.2]); n = 8
    for k in range(n):
        x0, x1 = -.84 + 1.76 * k / n, -.84 + 1.76 * (k + 1) / n; [s.mesh([(x0, 2.16, 0), (x1, 2.16, 0), (x1, 1.94, q * .58), (x0, 1.94, q * .58), ((x0 + x1) / 2, 1.76, q * .60), (x0, 1.84, q * .59), (x1, 1.84, q * .59)], [(0, 1, 2, 3), (3, 2, 1, 0), (3, 2, 6, 4, 5), (5, 4, 6, 2, 3)], 'aw%d' % (k % 2), orient=False, bone=j) for q in (-1, 1)]
    s.tube([(-.84, 2.155, 0), (.92, 2.155, 0)], .022, 'gold', n=6); [s.tube([(x, 1.96, q * .40), (x, 2.15, 0)], .016, 'gold', n=5) for x in (-.66, .74) for q in (-1, 1)]; [ball(s, (x, 2.16, 0), .040, 'gold', n=9, k=6) for x in (-.85, .93)]; l = s.joint('Lamp', (.04, 2.13, 0)); s.move(l, 2.7, None, rz=[0, 8, 0, -8]); s.tube([(.04, 2.15, 0), (.04, 1.90, 0)], .007, 'gold', n=4, bone=l); turned(s, [(.03, 1.62), (.075, 1.66), (.085, 1.76), (.05, 1.87), (.02, 1.91)], 'glow', (.04, 0, 0), n=10, bone=l); s.fx('halo', (.04, 1.76, 0), 'Lamp', size=1.7, alpha=.45)
    if i == 0:
        cs = ('#ff5a7a', '#ffd04a', '#8ab8ff', '#ffffff', '#c890ff', '#ff9a5a'); [s.paint('f%d' % k, 'leaf', C(c), color2=lt(c, .45), veins=False) for k, c in enumerate(cs)]; q = np.random.default_rng(3)
        for k in range(8):
            x, z = -.52 + .38 * (k % 4), -.21 + .42 * (k // 4); m = ('clay', 'copper', 'pot', 'china')[k % 4]; turned(s, [(.085, .73), (.115, .92), (.125, .92), (.120, .95), (.10, .95)], m, (x, 0, z), n=12); ball(s, (x, .945, z), (.10, .02, .10), 'soil', n=10, k=4); jj = sway(s, 'B%d' % k, (x, .94, z), k, 4.0, 3.4)
            for f in range(4):
                a = f * 1.57 + k; r = .05 + .10 * ((f * .618) % 1); h = .20 + .16 * (1 - r * 5) + q.uniform(0, .05); e = np.array([x + math.sin(a) * r, .95 + h, z + math.cos(a) * r]); s.tube([(x + math.sin(a) * .03, .93, z + math.cos(a) * .03), e], .014, 'stem', n=4, crease=80, bone=jj); fan(s, e, .105, 6 if k % 2 else 5, 'f%d' % ((k + (f % 3 == 0)) % 6), 'gold', (math.sin(a) * .6, 1, math.cos(a) * .6), jj)
            [petal(s, (x, .93, z), (x + math.sin(b) * .17, 1.07, z + math.cos(b) * .17), .09, 'leaf', jj, dip=.03) for b in (k, k + 2.1, k + 4.2)]
        s.fx('petals', (0, .9, .5), n=4, spread=.7, rise=.5)
    else:
        s.paint('pum', 'glaze', C('#ff8a1a')); s.paint('pum2', 'glaze', C('#ffc84a'))
        for k, (x, z, r, m) in enumerate(((-.42, -.12, .25, 'pum'), (.10, .10, .28, 'pum'), (.55, -.16, .22, 'pum2'), (.50, .24, .17, 'pum'), (-.40, .27, .16, 'pum2'), (.08, -.28, .15, 'pum2'))):
            j = s.joint('P%d' % k, (x, .73, z)); s.move(j, 5.0 + k, .8, k * .9, rz=[0, 5, -4, 2, 0]); y = .73 + r * .74; s.rings([[(x + math.sin(a) * q_ * r * (1 + .055 * math.cos(a * 8)), .728 + h * r * 1.50, z + math.cos(a) * q_ * r * (1 + .055 * math.cos(a * 8))) for a in np.linspace(0, TAU, 25)[:-1]] for h, q_ in ((0, .45), (.10, .80), (.35, 1.0), (.65, .97), (.90, .66), (.98, .30), (.94, .05))], m, crease=70, bone=j); s.tube([(x, .728 + r * 1.36, z), (x + .03, .728 + r * 1.72, z + .01)], [.030, .020], 'stem', n=6, bone=j)
        with s.at((.10, 0, .10), bone='P1'):                            # the big one's awake
            s.paint('lit', 'glow', C('#ffd040'), hot=C('#fff6c0')); [board(s, [(-.055, -.03), (.055, -.03), (0, .055)], .02, 'lit', (q * .095, .985, .236), (-6, q * 20, 0), bevel=.003) for q in (-1, 1)]; board(s, [(-.13, .03), (-.07, .0), (-.03, .022), (.03, .022), (.07, .0), (.13, .03), (.07, -.055), (.02, -.035), (-.02, -.035), (-.07, -.055)], .02, 'lit', (0, .875, .280), bevel=.002)
        s.fx('halo', (.10, .93, .45), 'P1', size=1.0, alpha=.35, colour='#ffb030'); s.fx('leaves', (0, .8, .5), n=3, spread=.8, rise=.5, colour='#ff9a3a')


# ------------------------------------------------------------------ vegetables: 0 carrots, and what comes up after them 1 tomatoes 2 cabbages (and a caterpillar)
@prop('Hall', n=3, solid=.92, dens=50)
def VegBed(s, i):
    """A bed of vegetables, 2.4 x 1 m."""
    (GROW, FOX, TREE)[i].on(s); [block(s, (0, .15, q * .48), (2.40, .30, .055), 'plank', .010) for q in (-1, 1)]; [block(s, (q * 1.18, .15, 0), (.055, .30, .92), 'plankz', .010) for q in (-1, 1)]; [turned(s, [(.045, 0), (.045, .33), (.06, .35), (0, .39)], 'woody', (x, 0, z), n=8) for x in (-1.18, 1.18) for z in (-.48, .48)]; block(s, (0, .13, 0), (2.32, .24, .92), 'soil', .015)
    if i == 0:
        s.paint('car', 'glaze', C('#ff8a2a')); q = np.random.default_rng(1)
        for k in range(16):
            x, z = -1.0 + .275 * (k % 8), -.24 + .48 * (k // 8)
            if k in (3, 12):
                continue
            j = sway(s, 'C%d' % (k % 4), (0, .24, 0), k % 4, 1.2, 3.0) if k < 4 else 'C%d' % (k % 4); turned(s, [(.05, .20), (.055, .25), (.035, .285), (0, .29)], 'car', (x, 0, z), n=9); [petal(s, (x, .27, z), (x + math.sin(a) * .11, .27 + q.uniform(.24, .34), z + math.cos(a) * .11), .055, 'leaf', j, up=(math.cos(a), 0, -math.sin(a))) for a in np.linspace(0, TAU, 6)[:-1] + k]
        fur(s, 'rab', '#c8b0a0'); s.paint('ear', 'velvet', C('#ffc0c8')); ball(s, (-.18, .25, -.24), (.17, .035, .15), 'soil', n=12, k=5); r = s.joint('Rab', (-.18, .24, -.24)); s.move(r, 8.0, None, y=[0, .02, 0, -.20, -.34, -.30, -.05]); s.tube([(-.18, .10, -.24), (-.18, .38, -.24)], [.10, .085], 'rab', n=11, bone=r, crease=80); head(s, (-.18, .36, -.24), .10, 'rab', 'rab', 'long', parent=r, inner='ear', name='RH'); block(s, (1.0, .42, .36), (.24, .15, .016), 'page', .004, (-10, 0, 0)); s.tube([(1.0, .20, .37), (1.0, .42, .365)], .010, 'palet', n=4); s.stamp('what', (1.0, .42, .375), .11, '#ff8a2a', (0, 0, 1), deep=.03); s.fx('crumbs', (-.18, .30, -.16), n=4, spread=.12)
    elif i == 1:
        s.paint('tom', 'glaze', C('#e8342a')); s.paint('tom2', 'glaze', C('#ff9a3a'))
        for k in range(5):
            x = -.96 + .48 * k; j = sway(s, 'T%d' % k, (x, .24, 0), k, 1.6, 4.0); s.tube([(x, .15, 0), (x, 1.36, 0)], .015, 'palet', n=5); s.tube(bend([(x + .02, .2, .02), (x - .02, .6, .02), (x + .02, .95, -.01), (x, 1.25, .015)], 7), .014, 'stem', n=5, bone=j)
            for m in range(9):
                a = m * 2.4 + k; y = .42 + .095 * m; petal(s, (x - math.sin(a) * .03, y, -math.cos(a) * .03), (x + math.sin(a) * .23, y - .02, math.cos(a) * .19), .15, 'leaf', j, dip=.04)
                if m % 2:
                    b = a + 1.1; p = np.array([x + math.sin(b) * .085, y - .02, math.cos(b) * .085]); s.tube([(x, y + .05, 0), p + [0, .04, 0]], .006, 'stem', n=3, bone=j); ball(s, p, .052, 'tom' if m % 4 == 1 else 'tom2', n=9, k=6, bone=j)
        s.tube([(-1.0, 1.30, 0), (1.0, 1.30, 0)], .010, 'rope', n=4); s.fx('bees', (0, 1.0, .3), n=2, spread=.8, rise=.3)
    else:
        for k, (x, z) in enumerate(((-.90, .02), (-.42, -.18), (.02, .16), (.44, -.14), (.90, .06))):
            j = s.joint('K%d' % k, (x, .24, z)); s.move(j, 4.6 + .3 * k, None, k, tall=[1, 1.03, 1, .98]); m = ('leafy', 'kale')[k % 2]; s.paint('kale', 'foliage', C('#8a5ab0'), color2=C('#d0a0e0')); s.paint('kal', 'leaf', C('#7a4aa0'), color2=C('#c890d8')); ball(s, (x, .38, z), (.155, .145, .155), m, n=12, k=7, bone=j); [petal(s, (x + math.sin(a) * .06, .26, z + math.cos(a) * .06), (x + math.sin(a) * .28, .40 + .05 * (n % 2), z + math.cos(a) * .28), .24, 'leaf' if k % 2 == 0 else 'kal', j, dip=-.05) for n, a in enumerate(np.linspace(0, TAU, 8)[:-1] + k)]
        g = s.joint('Grub', (.02, .53, .16)); s.move(g, 6.0, None, tall=[1, 1.0, 1, 1.0]); s.paint('gr', 'velvet', C('#ffe04a'))
        for m in range(5):
            jj = s.joint('G%d' % m, (-.10 + .055 * m, .53, .16), g); s.move(jj, 1.6, None, m * .2, y=[0, .018, 0, 0]); ball(s, (-.10 + .055 * m, .535 - .010 * abs(m - 2), .16), (.036, .034, .036), 'gr' if m % 2 else 'accent', n=9, k=5, bone=jj)
        [(ball(s, (.128, .540, .16 + q * .020), .008, 'ink', n=5, k=4, bone='G4'), s.tube([(.125, .545, .16 + q * .012), (.140, .592, .16 + q * .030)], .004, 'ink', n=3, bone='G4')) for q in (-1, 1)]; s.fx('crumbs', (.14, .55, .16), n=3, spread=.06, rise=.1, colour='#9ad85a')


# ------------------------------------------------------------------ potting benches: 0 tools 1 things under glass
@prop('Hall', n=2, solid=.92, dens=52)
def PotBench(s, i):
    """A potting bench, its back to a wall if it can get one (2 m)."""
    (GROW, SKY)[i].on(s); w, d = 1.96, .66; [s.tube([(x * (w / 2 - .06), 0, z * (d / 2 - .06)), (x * (w / 2 - .06), .84, z * (d / 2 - .06))], .036, 'woodt', n=8) for x in (-1, 1) for z in (-1, 1)]; block(s, (0, .86, 0), (w, .055, d), 'plank', .012); block(s, (0, .26, 0), (w - .10, .035, d - .10), 'plank', .008); block(s, (0, 1.40, -d / 2 + .03), (w, 1.02, .045), 'dplanky', .010); block(s, (0, 1.90, -d / 2 + .10), (w + .06, .04, .24), 'plank', .010); [board(s, [(0, 0), (.16, 0), (0, -.20)], .03, 'woodx', (q * (w / 2 - .12), 1.88, -d / 2 + .06), (0, -90, 0), bevel=.005) for q in (-1, 1)]
    q = np.random.default_rng(i)
    for k in range(6):                                                  # on the shelf
        x = -.80 + .32 * k; y = 1.92; m = ('clay', 'accent', 'copper')[k % 3]; turned(s, [(.050, 0), (.072, .11), (.080, .11), (.078, .135), (.060, .135)], m, (x, y, -d / 2 + .11), n=11); tuft(s, (x, y + .11, -d / 2 + .11), 7, .16 + .05 * (k % 3), .05, 'leaf', .9, seed=k, joint='Pot%d_' % k if k % 2 == 0 else None)
    if i == 0:
        for k, (x, kind) in enumerate(((-.66, 'trowel'), (-.36, 'fork'), (-.04, 'shears'), (.30, 'trowel'), (.62, 'sieve'))):
            j = s.joint('Tool%d' % k, (x, 1.62, -d / 2 + .075)); s.move(j, 5.0 + .7 * k, 1.6, k * .8, rz=[0, 11, -8, 5, -2, 0]); s.tube([(x, 1.62, -d / 2 + .04), (x, 1.62, -d / 2 + .10)], .010, 'iron', n=5)
            with s.at((x, 1.62, -d / 2 + .075), bone=j):
                if kind == 'sieve':
                    s.ringtube((0, -.15, 0), .14, .022, 'palex', n=18, k=5); [s.tube([(-.14 * math.sin(math.acos(t)), -.15 + .14 * t, 0), (.14 * math.sin(math.acos(t)), -.15 + .14 * t, 0)], .003, 'iron', n=3) for t in (-.6, -.2, .2, .6)]; [s.tube([(.14 * t, -.15 - .14 * math.sin(math.acos(t)), .002), (.14 * t, -.15 + .14 * math.sin(math.acos(t)), .002)], .003, 'iron', n=3) for t in (-.6, -.2, .2, .6)]
                else:
                    s.tube([(0, .02, 0), (0, -.13, 0)], [.013, .017], 'cloth' if k % 2 else 'woodt', n=7); s.tube([(0, -.12, 0), (0, -.20, 0)], .007, 'steel', n=5); layers(s, [(-.036, -.19), (.036, -.19), (.034, -.29), (0, -.34), (-.034, -.29)], [(0, -.004), (.004, .006)], 'steel') if kind == 'trowel' else [s.tube([(0, -.20, 0), (x_, -.225, 0), (x_, -.33, 0)], .006, 'steel', n=4) for x_ in (-.030, 0, .030)] if kind == 'fork' else [s.tube([(0, -.16, 0), (q_ * .018, -.33, 0)], [.012, .003], 'steel', n=4, flat=(1, .4)) for q_ in (-1, 1)]
        ball(s, (-.52, .90, .02), (.30, .075, .20), 'soil', n=13, k=6); [turned(s, [(.060, y), (.085, y + .13), (.095, y + .13), (.093, y + .16), (.07, y + .16)], 'clay', (.62, 0, .02), n=12) for y in (.888, .945, 1.002)]; turned(s, [(.10, .272), (.13, .29), (.13, .50), (.115, .52)], 'steel', (-.62, 0, 0), n=13); s.tube([(-.52, .34, 0), (-.36, .48, 0), (-.30, .56, 0)], [.022, .016, .016], 'steel', n=7); s.ringtube((-.62, .50, 0), .118, .012, 'steel', n=13, k=5, arc=180); [turned(s, [(.09, .28), (.13, .46), (.14, .46), (.14, .49), (.11, .49)], 'clay', (x, 0, 0), n=12) for x in (.05, .36, .67)]
        r = s.joint('Robin', (.12, .89, .12)); hop(s, r, 3.6, .05, 8); fur(s, 'rob', '#8a6a4a'); s.paint('robr', 'velvet', C('#e8602a')); s.paint('beak', 'glaze', C('#ffb040')); ball(s, (.12, .941, .12), (.052, .056, .068), 'rob', n=11, k=7, bone=r); ball(s, (.12, .936, .150), (.042, .046, .046), 'robr', n=10, k=6, bone=r); ball(s, (.12, 1.008, .145), .041, 'rob', n=10, k=6, bone=r); s.tube([(.12, 1.006, .180), (.12, 1.000, .212)], [.010, .002], 'beak', n=4, bone=r); [ball(s, (.12 + q_ * .026, 1.018, .174), .007, 'ink', n=5, k=4, bone=r) for q_ in (-1, 1)]; petal(s, (.12, .941, .07), (.12, .961, -.02), .042, 'rob', r); s.fx('crumbs', (-.30, .97, .12), n=3)
    else:                                                               # what comes up at night
        for k, (x, c) in enumerate(((-.66, '#8ae0ff'), (-.22, '#ff9ad8'), (.22, '#b0ff8a'), (.66, '#ffe070'))):
            nm = 'gw%d' % k; s.paint(nm, 'glow', C(c), hot=C('#ffffff'), glow=.7); turned(s, [(.17, .888), (.18, .90), (.18, .92), (0, .92)], 'woodx', (x, 0, .02), n=15); ball(s, (x, .93, .02), (.12, .035, .12), 'soil', n=11, k=4); j = s.joint('Sprout%d' % k, (x, .95, .02)); s.move(j, 3.2 + .3 * k, None, k, rz=[0, 7, 0, -7], tall=[1, 1.05, 1, .96]); s.tube(bend([(x, .94, .02), (x + .03, 1.04, .02), (x, 1.13, .03)], 5), .010, 'stem', n=5, bone=j); fan(s, (x, 1.126, .03), .075, 6, nm, 'gold', (0, 1, .5), j, cup=.4); [petal(s, (x, .96, .02), (x + e * .09, 1.03, .03), .05, 'leaf', j) for e in (-1, 1)]; s.fx('halo', (x, 1.13, .05), 'Sprout%d' % k, size=.8, alpha=.45, colour=c)
            [s.tube([(x + math.sin(a) * r, y, .02 + math.cos(a) * r) for y, r in ((.92, .155), (1.10, .155), (1.23, .12), (1.305, .006))], .005, 'gold', n=4) for a in np.linspace(0, TAU, 7)[:-1]]; ball(s, (x, 1.315, .02), .018, 'gold', n=7, k=5); s.ringtube((x, 1.10, .02), .155, .005, 'gold', n=18, k=4, rot=(90, 0, 0))
        s.paint('jar', 'glass', C('#a8e8ff'), glow=.3); [(turned(s, [(.070, .28), (.085, .30), (.085, .44), (.055, .48), (.055, .50)], 'jar', (x, 0, 0), n=12), turned(s, [(.060, .495), (.060, .525), (0, .53)], 'gold', (x, 0, 0), n=11)) for x in (-.70, -.44, .10, .46, .72)]; s.fx('moths', (0, 1.4, .2), n=3, spread=.7, rise=.2, colour='#c8f0ff'); block(s, (0, 1.42, -d / 2 + .055), (.50, .36, .012), 'page', .004); s.stamp('leaf', (0, 1.42, -d / 2 + .062), .26, '#5aa85a', (0, 0, 1), deep=.03)


# ------------------------------------------------------------------ a school's colours: 0 fire 1 ice 2 storm 3 life 4 death 5 myth 6 balance
SNOW = [q for k in range(6) for q in [(math.sin(TAU * k / 6 + a) * r, math.cos(TAU * k / 6 + a) * r) for a, r in ((-.42, .34), (-.10, .40), (-.09, .62), (-.30, .74), (-.24, .84), (-.07, .76), (0, 1.0), (.07, .76), (.24, .84), (.30, .74), (.09, .62), (.10, .40))]]
BOLT = [(-.10, 1.0), (.55, 1.0), (.18, .25), (.62, .25), (-.30, -1.0), (.00, -.10), (-.45, -.10)]
SCALE = [(-.95, .30), (-.80, .62), (-.08, .72), (-.08, .92), (.08, .92), (.08, .72), (.80, .62), (.95, .30), (.98, .10), (.60, .10), (.62, .30), (.72, .48), (.10, .54), (.10, -.62), (.45, -.74), (.45, -.90), (-.45, -.90), (-.45, -.74), (-.10, -.62), (-.10, .54), (-.72, .48), (-.62, .30), (-.60, .10), (-.98, .10)]


@prop('Hall', n=7, fix='wall', dens=46)
def SchoolBanner(s, i):
    """A school's banner, hung from a gilt pole (1.6 x 2.4 m; the pole at y 0), stirring; its sign's sewn on, padded, and does something."""
    W = SCHOOL[i]; W.on(s); w, h = .72, 2.30; cs = (('#a8202a', '#ff8a2a'), ('#2a6ab8', '#c8f0ff'), ('#4a3ab0', '#ffe04a'), ('#2a7a3a', '#c8f070'), ('#3a2a4a', '#a8ffd0'), ('#8a2a6a', '#ffd04a'), ('#b8903a', '#fff4d8'))[i]; s.paint('bn', 'velvet', C(cs[0])); s.paint('bn2', 'velvet', C(cs[0]) * .72); s.paint('sg', 'velvet', C(cs[1])); s.paint('gd', 'velvet', C('#ffcf5a'))
    s.tube([(-w - .16, 0, .09), (w + .16, 0, .09)], .030, 'gold', n=9); [ball(s, (q * (w + .19), 0, .09), .058, 'gold', n=10, k=6) for q in (-1, 1)]; [s.tube([(q * (w - .05), .0, .0), (q * (w - .05), .0, .09)], .020, 'gold', n=6) for q in (-1, 1)]; [turned(s, [(.06, 0), (.055, .02), (.03, .03)], 'gold', (q * (w - .05), 0, 0), (90, 0, 0), n=10) for q in (-1, 1)]
    a = s.joint('Upper', (0, 0, .09)); s.move(a, 5.6, None, rx=[0, 1.6, 0, -1.2]); b = s.joint('Lower', (0, -1.1, .09), a); s.move(b, 5.6, None, .7, rx=[0, 3.2, 0, -2.4]); hang = lambda p: [(a, 1 - t), (b, t)] if 0 < (t := min(1, max(0, (-p[1] - .75) / .8))) < 1 else (b if p[1] < -1.2 else a); foot = lambda x: -h - .26 * (1 - abs(x) / w); W_ = lambda x, y: .10 + .014 * math.sin(x * 7 + 1) * min(1, -y)
    s.sheet(lambda u, v: ((u - .5) * 2 * w, .02 + (foot((u - .5) * 2 * w) - .02) * v, W_((u - .5) * 2 * w, .02 + (foot((u - .5) * 2 * w) - .02) * v)), 8, 10, .018, 'bn', bone=hang)

    def trim(T, names):
        m = T.mat == names.index('bn') if 'bn' in names else np.zeros(len(T.mat), bool); x, y = np.abs(T.P[:, 0]), T.P[:, 1]; d = np.minimum(w - x, y + h + .26 * (1 - x / w)); on = m & (d > .045) & (d < .085); T.rgb[on] = C('#ffcf5a') * .95; on = m & (d >= .085) & (d < .115); T.rgb[on] = T.rgb[on] * .7; on = m & (d > .20) & ((np.floor((T.P[:, 0] + y) / .16) + np.floor((T.P[:, 0] - y) / .16)) % 2 == 0); T.rgb[on] = T.rgb[on] * .90
    s.decal(trim); s.tube([(x, foot(x), W_(x, foot(x))) for x in np.linspace(-w, w, 9)], .018, 'gd', n=5, bone=b); [tassel(s, (x, foot(x) - .005, W_(x, foot(x))), .17 if x else .24, 'gd', 'Tas%d' % k, 'Lower') for k, x in enumerate((-w + .02, -.36, 0, .36, w - .02))]
    O = (FLAMES, SNOW, BOLT, LEAFO, [(y, -x) for x, y in MOON], CROWN, SCALE)[i]; k = (.46, .44, .46, .46, .42, .42, .46)[i]; j = s.joint('Sign', (0, -.98, .115), a); s.move(j, *((1.3, None) if i == 0 else (6.0, None) if i in (1, 4) else (3.4, .5) if i == 2 else (4.2, None)), **(dict(tall=[1, 1.07, 1, .95]) if i == 0 else dict(rz=[0, 8, 0, -8]) if i in (1, 3, 4, 6) else dict(big=[1, 1.12, 1, 1.09, 1]) if i == 2 else dict(big=[1, 1.04, 1, .98])))
    layers(s, sized(O, k * .98, k), [(0, -.022), (0, .012), (.014 if i != 1 else .006, .032)], 'sg', (0, -.98, .118), crown=.012 if i not in (1, 6) else 0, bone=j); i == 3 and [s.tube([(0, -.98 - k * .95, .150), (0, -.98 + k * .6, .152)], .010, 'gd', n=4, bone=j)]; i == 5 and [ball(s, (x * k, -.98 + y * k, .145), .035, 'gem', n=9, k=5, bone=j) for x, y in ((-.95, .45), (0, .85), (.95, .45))]
    if i == 4:
        s.paint('gho', 'velvet', C('#ffffff')); layers(s, mirror([(0, -.20), (.06, -.27), (.13, -.21), (.20, -.27), (.21, .02), (.17, .20), (.09, .30), (0, .32)]), [(0, -.02), (0, .012), (.02, .036)], 'gho', (0, -.90, .150), crown=.012, bone=j); [ball(s, (q * .070, -.80, .200), (.028, .044, .010), 'ink', n=8, k=5, bone=j) for q in (-1, 1)]; s.tube(bend([(-.05, -.90, .200), (0, -.925, .204), (.05, -.90, .200)], 5), .010, 'ink', n=4, bone=j)          # (a ghost, sat in the moon)
    s.fx(('sparks', 'snow', 'bolts', 'leaves', 'wisps', 'glints', 'glints')[i], (0, -1.0, .22), n=(4, 4, 2, 2, 2, 4, 3)[i], **(dict(size=.34) if i == 2 else dict(spread=.34)))


# ------------------------------------------------------------------ doors that are kept shut: 0 plum 1 sea 2 rose 3 honey
@prop('Hall', n=4, solid=1, dens=44)
def OakDoor(s, i):
    """A pair of tall doors in a pointed arch (2.2 x 3.7 m, facing +z): a knocker that knocks by itself, a cat flap, and light under it."""
    (SAGA_(), SEA, FAIR, FOX)[i].on(s); c = ('#6a4ab0', '#2a7a80', '#b83a5a', '#c8802a')[i]; s.paint('dr', 'oak', C(c), planks=8, grain='y'); s.paint('drd', 'oak', C(c) * .66, grain='y'); s.paint('drx', 'oak', C(c) * .66, grain='x'); H = lambda x: 2.62 + 1.00 * math.sqrt(max(0, 1 - (abs(x) / 1.10) ** 1.7))
    for q in (-1, 1):
        O = [(q * .008, 0), (q * 1.08, 0)] + [(q * x, H(x)) for x in np.linspace(1.08, .008, 9)]; layers(s, O, [(0, .16), (0, .24), (.012, .252)], 'dr', crease=30); X = lambda x, y: (q * x, y, .262)
        [block(s, X(.545, y), (.98, .13, .05), 'drx', .010) for y in (.10, 1.18, 2.36)]; [block(s, X(x, 1.22), (.12, 2.42, .05), 'drd', .010) for x in (.075, 1.005)]; s.tube([(q * x, H(x) - .06, .262) for x in np.linspace(1.02, .04, 10)], .055, 'drd', n=6, flat=(1, .5))
        for y in (.62, 1.94):                                           # hinges like leaves
            s.tube([(q * 1.08, y, .285), (q * .72, y + .02, .290), (q * .42, y, .285)], [.040, .030, .008], 'iron', n=6); [s.tube(bend([(q * .80, y, .287), (q * .66, y + e * .13, .287), (q * .54, y + e * .12, .287)], 6), [(0, .020), (1, .006)], 'iron', n=5) for e in (-1, 1)]; [ball(s, (q * x, y + .01, .30), .024, 'iron', n=7, k=5) for x in (1.0, .74)]
        s.ringtube((q * .16, 1.42, .315), .085, .016, 'gold', n=16, k=6); ball(s, (q * .16, 1.51, .305), .034, 'gold', n=9, k=6); turned(s, [(.075, 0), (.070, .02), (0, .024)], 'gold', (q * .16, 1.46, .262), (90, 0, 0), n=12)
        with s.at((q * .545, 2.78, .255)):                              # a round light over each
            s.ringtube((0, 0, .008), .15, .030, 'drx', n=16, k=6); s.blob((0, 0, .004), (.145, .145, .012), 'pane', n=14, k=3); block(s, (0, 0, .016), (.018, .29, .016), 'drd', .003); block(s, (0, 0, .016), (.29, .018, .016), 'drx', .003)
    s.fx('halo', (0, 2.78, .5), size=2.2, alpha=.30); s.paint('lit', 'glow', C('#ffd070')); block(s, (0, .008, .20), (2.10, .014, .06), 'lit', .002); s.fx('dust', (0, .1, .5), n=4, spread=.8, rise=.15)
    k = s.joint('Knock', (-.16, 1.50, .30)); s.move(k, 13.0, 1.6, 2.0 * i, rx=[0, -34, 0, -30, 0, -26, 0, 0]); s.ringtube((-.16, 1.40, .325), .105, .018, 'gold', n=16, k=6, bone=k); ball(s, (-.16, 1.295, .325), .032, 'gold', n=8, k=5, bone=k)
    f = s.joint('Flap', (.545, .46, .275)); s.move(f, 17.0, 5.0, 4.0 + 3 * i, rx=[0, -26, -28, -20, -26, 0]); block(s, (.545, .31, .268), (.38, .40, .03), 'drx', .010); s.blob((.545, .30, .277), (.145, .155, .010), 'night', n=13, k=3); s.paint('fl', 'velvet', C(c) * 1.15); board(s, mirror([(0, -.30), (.12, -.30), (.13, -.10), (.09, -.02), (0, 0)]), .018, 'fl', (.545, .46, .290), bevel=.004, bone=f); s.stamp('paw', (.545, .32, .30), .13, '#fff0dc', (0, 0, 1), deep=.03, relief=.2)


def SAGA_():
    from hall_spirits import SAGA
    return SAGA


# ------------------------------------------------------------------ curtains, two storeys high: 0 violet 1 night 2 gold 3 rose 4 wine 5 sea
@prop('Hall', n=6, fix='wall', dens=26)
def Drape(s, i):
    """A pair of curtains tied back, under a pelmet with a star on it (3.9 x 5.6 m; the floor's at y 0): they breathe."""
    PLAY.on(s); c = ('#7a4ac8', '#3a4ab8', '#d8a030', '#c83a6a', '#7a1c44', '#2a7a80')[i]; s.paint('dr', 'velvet', C(c)); s.paint('drl', 'velvet', C(c) * .60); w, h = 1.72, 5.18
    for q in (-1, 1):
        j = s.joint('Top%d' % (q > 0), (q * .9, h, .16)); s.move(j, 6.4, None, q * .8, rx=[0, .7, 0, -.5], rz=[0, q * .5, 0, -q * .3]); e = s.joint('Foot%d' % (q > 0), (q * 1.52, 2.05, .17), j); s.move(e, 5.2, None, q * .6 + .4, rx=[0, 2.4, 0, -1.8], rz=[0, q * 1.8, 0, -q * 1.2]); gather = lambda v: 1.0 if v < 0 else (1 - .64 * math.sin(min(1, v / .60) * math.pi / 2) ** 2.2) if v < .60 else .36 + .30 * ((v - .60) / .40) ** 1.2
        s.sheet(lambda u, v: (q * (w - (w - .03) * gather(v) * (1 - u) * 1.0), h - (h - .04) * v, .15 + .062 * math.sin(u * 27) * (1 - .5 * math.sin(min(1, v / .6) * math.pi / 2) * (v < .9)) + .02 * math.sin(v * 5 + u * 3)), 15, 13, .026, 'dr', back='drl', bone=lambda p: e if p[1] < 1.95 else j)
        s.tube(bend([(q * 1.78, 2.13, .10), (q * 1.45, 2.06, .28), (q * 1.12, 2.13, .20)], 7), .048, 'gold', n=7); tassel(s, (q * 1.40, 2.06, .30), .42, 'gold', 'Tas%d' % (q > 0)); turned(s, [(.07, 0), (.06, .03), (.025, .05), (.025, .10), (.045, .12), (0, .13)], 'gold', (q * 1.80, 2.13, 0), (90, 0, 0), n=11)
    p = s.joint('Pelmet', (0, 5.28, .24)); s.move(p, 6.4, None, .4, rx=[0, 1.4, 0, -1.0]); n = 9
    for k in range(n):
        x0, x1 = -1.88 + 3.76 * k / n, -1.88 + 3.76 * (k + 1) / n; s.sheet(lambda u, v: (x0 + (x1 - x0) * u, 5.32 - v * (.36 + .17 * math.sin(u * math.pi)), .27 + .03 * math.sin(u * math.pi) * v), 5, 2, .024, 'dr' if k % 2 == 0 else 'drl', bone=p)
    s.tube([(-1.95, 5.36, .24), (1.95, 5.36, .24)], .055, 'gold', n=10); [ball(s, (q * 1.98, 5.36, .24), .085, 'gold', n=11, k=7) for q in (-1, 1)]; [s.tube([(q * 1.5, 5.36, 0), (q * 1.5, 5.36, .24)], .030, 'gold', n=6) for q in (-1, 1)]; [turned(s, [(.09, 0), (.08, .025), (.03, .04)], 'gold', (q * 1.5, 5.36, 0), (90, 0, 0), n=11) for q in (-1, 1)]; layers(s, sized(star(1, .46), .25, .25), [(.03, -.03), (0, 0), (.03, .04)], 'gold', (0, 5.46, .28), crown=.03); s.fx('sparkle', (0, 5.46, .36), n=3, spread=.25, rise=.2)


# ------------------------------------------------------------------ window seats: 0 burrow 1 moon 2 rose 3 sea 4 songbirds 5 inn
@prop('Hall', n=6, solid=True, dens=38, sit=[(-.55, .62, 0, .56), (.55, .62, 0, .56)])
def Nook(s, i):
    """Somewhere to read, built into a wall (3.1 x 2.9 m, 1.2 deep, facing +z): a mattress, cushions, a shelf, a lamp, and somebody asleep at one end."""
    (FOX, SKY, FAIR, SEA, GROW, TREE)[i].on(s); w, h, d = 3.06, 2.86, 1.18; s.paint('back', 'velvet', C(('#2f5a44', '#232a60', '#b85a7a', '#1f5a68', '#5a8a4a', '#7a3040')[i]), motif=('dots', 'star', 'dots', 'dots', 'dots', 'star')[i], motif_size=.24, motif_color=('#5a8a6a', '#ffe080', '#ffc0d4', '#4a9aa8', '#a8d880', '#ffd070')[i], motif_w=.16); s.paint('mat', 'velvet', C(('#3a7a58', '#3a4ab0', '#ff9ab8', '#3aa0a8', '#ffd86a', '#a83a4a')[i]))
    block(s, (0, h / 2, .03), (w - .10, h - .10, .05), 'back', .004); [block(s, (q * (w / 2 - .06), h / 2, d / 2), (.12, h, d), 'planky', .014) for q in (-1, 1)]; block(s, (0, h - .07, d / 2), (w, .14, d), 'plank', .014); block(s, (0, .22, d / 2), (w - .20, .44, d - .02), 'dplank', .010); O = [(-w / 2 + .11, h - .12), (-w / 2 + .11, h - .52)] + [(math.cos(a) * (w / 2 - .11), h - .52 + math.sin(a) * .30) for a in np.linspace(math.pi, 0, 13)[1:-1]] + [(w / 2 - .11, h - .52), (w / 2 - .11, h - .12)]; layers(s, O, [(0, -.03), (0, .03)], 'woodx', (0, 0, d - .04), crease=30)
    for q in (-1, 1):                                                   # two drawers, one that won't stay in
        x = q * .68; j = s.joint('Drawer%d' % (q > 0), (x, .24, d)); q > 0 and s.move(j, 8.0, 3.0, z=[0, .10, .07, .11, 0]); block(s, (x, .23, d - .16), (1.16, .27, .34), 'plank', .010, bone=j); [ball(s, (x + e * .30, .23, d + .03), .030, 'gold', n=9, k=6, bone=j) for e in (-1, 1)]
    pillow(s, (0, .50, d / 2 + .02), (w - .28, .16, d - .10), 'mat', power=6.0, pipe='trim'); [pillow(s, (x, y, z), (sx, sy, sz), m, rot=(rx, 0, rz), pipe='trim') for x, y, z, sx, sy, sz, m, rx, rz in ((-1.08, .80, .26, .56, .16, .48, 'accent', 72, 8), (-.62, .76, .24, .48, .15, .42, 'cloth2', 68, -6), (1.10, .755, .215, .52, .16, .46, 'cloth', 70, -8))]; block(s, (0, 1.86, .17), (w - .26, .045, .25), 'plank', .008); [board(s, [(0, 0), (.18, 0), (0, -.20)], .03, 'woodx', (x, 1.84, .055), (0, -90, 0), bevel=.005) for x in (-.9, .9)]; books(s, (-.80, 1.885, .17), 7, i, turn=5); books(s, (.95, 1.885, .17), 4, i + 9, turn=5)
    k = s.joint('Lamp', (.12, h - .15, .62)); s.move(k, 3.6, None, rx=[0, 5, 0, -5], rz=[3, 0, -3, 0]); s.tube([(.12, h - .13, .62), (.12, h - .46, .62)], .008, 'gold', n=4, bone=k); turned(s, [(.03, -.30), (.10, -.25), (.13, -.15), (.09, -.04), (.02, 0)], 'glow', (.12, h - .44, .62), n=11, bone=k); turned(s, [(.035, -.33), (.04, -.30), (.02, -.29)], 'gold', (.12, h - .44, .62), n=9, bone=k); s.fx('halo', (.12, h - .60, .62), 'Lamp', size=2.0, alpha=.45)
    for q in (-1, 1):                                                   # its own curtains
        j = s.joint('Cur%d' % (q > 0), (q * 1.22, h - .30, d - .12)); s.move(j, 5.0, None, q, rx=[0, 1.6, 0, -1.2], rz=[0, q * 1.4, 0, -q]); g = lambda v: 1 - .55 * math.sin(min(1, v / .62) * math.pi / 2) ** 2 if v < .62 else .45 + .25 * (v - .62) / .38; s.sheet(lambda u, v: (q * (w / 2 - .14 - .62 * g(v) * (1 - u)), h - .16 - (h - .80) * v, d - .13 + .032 * math.sin(u * 17)), 8, 8, .018, 'cloth', back='lining', bone=j); s.tube(bend([(q * (w / 2 - .13), 1.42, d - .16), (q * (w / 2 - .30), 1.38, d - .06), (q * (w / 2 - .46), 1.42, d - .14)], 6), .024, 'trim', n=6)
    s.paint('bk', 'velvet', C('#a83248')); [block(s, (-.12, .596 + .038 * m, .78), (.28 - .02 * m, .04, .20), 'b%d' % ((m + i) % 6), .006, (0, 12 * m + 20, 0)) for m in range(2)]
    co = ('#d86a2a', '#8a92b0', '#ffffff', '#5a5a6a', '#e8b07a', '#8a5a34')[i]; fur(s, 'slp', co); fur(s, 'slw', lt(co, .6)); z = s.joint('Sleeper', (.72, .57, .66)); breathe(s, z, 4.2, .035)
    with s.at((.72, .565, .66), (0, -24, 0)):                           # whoever it is, they're no trouble
        s.tube(bend([(-.24, .10, -.10), (-.04, .13, -.16), (.18, .12, -.08), (.22, .11, .10), (.08, .10, .18)], 13), [(0, .09), (.3, .145), (.7, .135), (1, .09)], 'slp', n=12, crease=80, bone=z); head(s, (.03, .085, .155), .105, 'slp', 'slw', ('point', 'point', 'long', 'round', 'round', 'round')[i], parent='Sleeper', sleepy=1.0, face=-18); t = s.joint('Tail', (-.24, .09, -.10), 'Sleeper'); s.move(t, 4.8, None, ry=[0, 12, 0, -6]); s.tube(bend([(-.23, .09, -.10), (-.33, .07, .04), (-.22, .06, .20)], 8), [(0, .05), (.6, .06 if i in (0,) else .04), (1, .02)], 'slp', n=8, crease=80, bone=t)
    s.fx('zzz', (.70, .98, .80), size=.13)


# ------------------------------------------------------------------ fish at home: 0 a globe with a castle in it 1 a tall one, and a jellyfish
@prop('Hall', n=2, solid=.7)
def FishGlobe(s, i):
    """Fish, going round (1.6 m high)."""
    (SEA, SKY)[i].on(s); s.paint('wtr', 'glass', C(('#8ad8ff', '#a0b0ff')[i]), glow=.35); s.paint('snd', 'plain', C('#f0d8a0'), brush=.3); s.paint('fsh', 'glaze', C('#ff8a3a')); s.paint('fsh2', 'glaze', C('#ffe04a')); s.paint('fsh3', 'glaze', C('#ff6ab0')); s.paint('cas', 'glaze', C('#ff9ac8')); s.paint('roof', 'glaze', C('#7a4ac8')); s.paint('wed', 'leaf', C('#3ab07a'), color2=C('#a0f0b0'))
    turned(s, [(.34, 0), (.36, .04), (.24, .09), (.08, .16), (.065, .52), (.10, .60), (.26, .68), (.30, .74)], 'gold' if i == 0 else 'silver', n=17); r, y0 = .44, 1.13; ribs = 6
    [s.tube([(math.sin(a) * math.cos(u) * r, y0 + math.sin(u) * r, math.cos(a) * math.cos(u) * r) for u in np.linspace(-1.02, 1.12, 11)], .012, 'gold' if i == 0 else 'silver', n=5) for a in np.linspace(0, TAU, ribs + 1)[:-1]]; s.ringtube((0, y0 + r * .90, 0), .195, .022, 'gold' if i == 0 else 'silver', n=17, k=6, rot=(90, 0, 0)); s.ringtube((0, y0, 0), r + .003, .010, 'gold' if i == 0 else 'silver', n=26, k=5, rot=(90, 0, 0)); turned(s, [(.27, .730), (.36, .82), (.365, .84), (.20, .87), (0, .88)], 'snd', n=17); turned(s, [(.345, 1.40), (.342, 1.405), (0, 1.405)], 'wtr', n=20); s.fx('halo', (0, y0, 0), size=1.7, alpha=.30, colour=('#8ad8ff', '#b0a8ff')[i]); s.fx('bubbles', (.12, .92, .05), n=5, spread=.05, rise=.42)
    if i == 0:
        [turned(s, [(q, .86), (q, y), (q * 1.25, y + .01), (q * 1.25, y + .04)], 'cas', (x, 0, z), n=9) for x, z, q, y in ((0, -.05, .075, 1.06), (-.12, .02, .045, .97), (.12, .0, .045, 1.00))]; [turned(s, [(q * 1.3, y + .035), (q * .5, y + .10), (0, y + .15)], 'roof', (x, 0, z), n=9) for x, z, q, y in ((0, -.05, .075, 1.06), (-.12, .02, .045, .97), (.12, .0, .045, 1.00))]; ball(s, (0, .92, .022), (.026, .045, .010), 'night', n=8, k=5)
    else:
        j = s.joint('Jelly', (0, 1.16, 0)); s.move(j, 3.4, None, y=[0, .09, .02, -.06], tall=[1, .84, 1.08, 1]); s.paint('jel', 'glow', C('#ff9ae8'), hot=C('#ffffff'), glow=.6); s.rings([s.ring((0, y, 0), q, q, 14) for q, y in ((.10, 1.155), (.125, 1.165), (.12, 1.21), (.075, 1.265), (.01, 1.28))], 'jel', crease=80, bone=j); [s.tube(bend([(math.sin(a) * .075, 1.17, math.cos(a) * .075), (math.sin(a) * .10, 1.06, math.cos(a) * .10), (math.sin(a) * .06, .95, math.cos(a) * .06)], 6), [(0, .010), (1, .003)], 'jel', n=4, bone=j) for a in np.linspace(0, TAU, 8)[:-1]]; s.tube([(0, 1.17, 0), (0, .87, 0)], .004, 'jel', n=3)
    for k in range(5 if i == 0 else 4):
        a = TAU * k / (5 if i == 0 else 4); rr = .235; y = 1.0 + .062 * k; o = s.joint('Orbit%d' % k, (0, y, 0)); spin(s, o, 9.0 + 1.5 * k, way=1 if k % 2 else -1); e = 1 if k % 2 else -1; m = ('fsh', 'fsh2', 'fsh3')[k % 3]; s.tube([(0, y, 0), (math.sin(a) * rr, y, math.cos(a) * rr)], .003, 'wtr', n=3, bone=o); s.belt((0, y, 0), .008, .008, .012, .004, 'gold', n=6)
        with s.at((math.sin(a) * rr, y, math.cos(a) * rr), (0, math.degrees(a) + 90 * e, 0), bone=o):
            s.tube([(0, 0, -.055), (0, 0, 0), (0, 0, .045)], [.008, .028, .010], m, n=8, flat=(.6, 1.2), crease=80); [petal(s, (0, 0, -.05), (0, q * .035, -.095), .030, m, up=(1, 0, 0)) for q in (-1, 1)]; petal(s, (0, .025, .005), (0, .055, -.020), .025, m, up=(1, 0, 0)); [ball(s, (q * .012, .006, .030), .005, 'ink', n=5, k=3) for q in (-1, 1)]
    s.tube([(0, .86, 0), (0, 1.405, 0)], .003, 'wtr', n=3)
    for k, (x, z) in enumerate(((-.20, -.12), (.22, -.10), (.15, .18), (-.16, .20))):
        w = s.joint('Weed%d' % k, (x, .86, z)); s.move(w, 3.0 + .3 * k, None, k, rz=[0, 12, 0, -12]); [blade(s, (x, .85, z), (x + .03 * q, .85 + .20 + .05 * (k % 2), z + .02 * q), .05, 'wed', .2, bone=w, n=3) for q in (-1, 1)]


# ------------------------------------------------------------------ crystals: 0 blue 1 rose 2 gold, with a candle's worth of light in each
@prop('Hall', n=3, solid=.7, dens=40)
def StarCrystals(s, i):
    """A cluster of crystals, a metre and a half high, that hums when it's quiet."""
    SKY.on(s); c = ('#6ac8ff', '#ff8ad0', '#ffd050')[i]; s.paint('cry', 'gem', C(c), glow=.55); s.paint('cry2', 'gem', lt(c, .45), glow=.75); s.paint('rk', 'stone', C(('#5a5a8a', '#7a5a80', '#7a6a5a')[i]), crack=3.); q = np.random.default_rng(i + 2)
    for k, (x, z, r, h, a, t) in enumerate(((0, 0, .21, 1.55, 0, 0), (.27, .06, .14, 1.00, 70, 17), (-.26, .08, .15, 1.10, -72, 15), (.08, .28, .12, .78, 15, 20), (-.10, -.27, .13, .92, 200, 17), (.36, -.20, .09, .58, 120, 28), (-.40, -.14, .085, .52, 250, 30))):
        j = s.joint('Cry%d' % k, (x, .1, z)); s.move(j, 4.0, None, k * .55, big=[1, 1.018, 1, .985])
        with s.at((x, .02, z), (0, a, 0), bone=j), s.at((0, 0, 0), (t, 0, 0)):
            n = 6; s.rings([[(math.sin(TAU * m / n + .3) * r * g, y * h, math.cos(TAU * m / n + .3) * r * g) for m in range(n)] for y, g in ((0, .80), (.16, 1.0), (.74, .94), (.88, .55), (1.0, .02))], 'cry2' if k in (1, 3) else 'cry', crease=6)
    [boulder(s, (x, y, z), r, 'rk', k + 3 * i, 9, 6) for k, (x, y, z, r) in enumerate(((.34, .09, .30, (.20, .14, .17)), (-.38, .10, .26, (.22, .16, .18)), (.05, .08, -.42, (.24, .13, .18)), (0, .07, .10, (.34, .13, .32)), (.42, .07, -.10, (.17, .11, .19))))]; s.fx('halo', (0, .8, 0), size=2.6, alpha=.38, colour=c); s.fx('glints', (0, .5, 0), n=6, spread=.45, rise=1.1, colour=c); s.fx('sparkle', (0, .9, 0), n=4, spread=.35, rise=.6)


# ------------------------------------------------------------------ stones in balance: 0 five, that never have fallen 1 a lantern
@prop('Hall', n=2, solid=.8, dens=44)
def Cairn(s, i):
    """Stones, one upon another (1.6 m)."""
    (TREE, SKY)[i].on(s); s.paint('st0', 'stone', C('#b0a8b8'), crack=3., moss='#7aa84a'); s.paint('st1', 'stone', C('#c8bcb0'), crack=3.); s.paint('st2', 'stone', C('#9aa0b8'), crack=3.); up = None; y = 0
    if i == 0:
        for k, (r, h, x) in enumerate(((.38, .30, 0), (.28, .24, .05), (.31, .19, -.04), (.19, .22, .03), (.13, .17, 0), (.075, .11, .01))):
            j = s.joint('St%d' % k, (x, y, 0), up); k and s.move(j, 5.4, None, .35 * k, rz=[0, 1.5 + .5 * k, 0, -1.5 - .5 * k], rx=[1.2, 0, -1.2, 0]); q = np.random.default_rng(k + 4); a = q.uniform(0, 3); s.rings([[(x + math.sin(b) * r * g * (1 + .08 * math.sin(b * 3 + a)), y - .012 * (k > 0) + v * (h + .012), math.cos(b) * r * g * .86 * (1 + .08 * math.sin(b * 2 + a))) for b in np.linspace(0, TAU, 14)[:-1]] for v, g in ((0, .66), (.14, .90), (.45, 1.0), (.78, .92), (1.0, .60))], 'st%d' % (k % 3), crease=36, bone=j); up = j; y += h
        tuft(s, (.34, 0, .16), 7, .26, .04, 'leaf', .7, joint='G', seed=1); s.fx('sparkle', (0, 1.3, 0), n=2, spread=.2, rise=.2); s.fx('moths', (0, 1.3, 0), n=1, spread=.45, rise=.2)
    else:
        O = lambda r, yy, n=6: [(math.sin(TAU * k / n) * r, yy, math.cos(TAU * k / n) * r) for k in range(n)]; s.rings([O(.40, 0), O(.40, .10), O(.32, .17), O(.17, .20)], 'st1', crease=12); s.rings([O(.13, .17, 10), O(.12, .60, 10), O(.17, .66, 10)], 'st0', crease=40); s.rings([O(.20, .64), O(.36, .74), O(.36, .80), O(.24, .83)], 'st1', crease=12); [s.tube([(math.sin(a) * .22, .81, math.cos(a) * .22), (math.sin(a) * .22, 1.14, math.cos(a) * .22)], .035, 'st0', n=6) for a in np.linspace(0, TAU, 7)[:-1]]; s.rings([O(.26, 1.10), O(.46, 1.15), O(.50, 1.23), O(.28, 1.34), O(.10, 1.42)], 'st1', crease=12); turned(s, [(.09, 1.41), (.11, 1.46), (.05, 1.52), (.075, 1.57), (.05, 1.63), (0, 1.67)], 'st1', n=10); ball(s, (.30, 1.27, .12), (.18, .05, .12), 'leafy', n=10, k=5)
        s.paint('fl', 'glow', C('#8fb8ff'), hot=C('#ffffff')); f = s.joint('Light', (0, .84, 0)); s.move(f, 1.7, None, tall=[1, 1.12, 1, .92]); turned(s, [(.05, .825), (.085, .90), (.07, .98), (.025, 1.05), (0, 1.09)], 'fl', n=9, bone=f); s.fx('halo', (0, .96, 0), size=2.2, alpha=.50, colour='#8fb8ff'); s.fx('moths', (0, 1.0, 0), n=2, spread=.5, rise=.2, colour='#c8d8ff'); tuft(s, (-.36, 0, .22), 7, .24, .04, 'leaf', .7, joint='G', seed=2)
