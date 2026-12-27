"""Upstairs: the hall of welcome, the Kettle, the Den, the Sleepover, the Studio and the Sky Bar (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop

HAIL = Wear(wood='#8a5a3a', dark='#3a2a4a', cloth='#4a5ad0', cloth2='#f0c04a', trim='#fff0c0', metal='#ffcf5a', motif='crown', motif_size=.17, motif_color='#a8b8ff', glow='#ffe6a0', accent='#d8405a', leaf='#5aa85a', stone='#c8c4dc')
CATS = Wear(wood='#a86a42', dark='#5a3630', cloth='#3f9a9a', cloth2='#f2a04a', trim='#fff0dc', metal='#f0b850', motif='paw', motif_size=.15, motif_color='#9ae0d8', motif_turn=1, glow='#ffdca0', accent='#e8607a', leaf='#6fae58')
FOX = Wear(wood='#8a5a34', dark='#4a3024', cloth='#c8602a', cloth2='#8aa84a', trim='#ffe8c0', metal='#d8a24a', motif='leaf', motif_size=.16, motif_color='#ffb070', motif_turn=1, glow='#ffc880', accent='#5a8a5a', leaf='#7aa83a')
DOZE = Wear(wood='#b08a6a', dark='#5a4a7a', cloth='#8a9ae8', cloth2='#ffd8e8', trim='#ffffff', metal='#f0d890', motif='moon', motif_size=.16, motif_color='#dce4ff', glow='#ffe8c0', accent='#ff9ac0', leaf='#8ac8a0', paint='#fff8f0')
ARTS = Wear(wood='#b88a5a', dark='#5a4438', cloth='#e8584a', cloth2='#4ab0d8', trim='#fff8e8', metal='#e8c070', glow='#fff0d0', accent='#f0b03a', leaf='#6fc04a', paint='#fffaf0')
SKYB = Wear(wood='#6a5a9a', dark='#2a2450', cloth='#5a4ad0', cloth2='#ff8ac8', trim='#d8f0ff', metal='#c8d8ff', motif='star', motif_size=.15, motif_color='#b8c8ff', glow='#a8e0ff', accent='#40d0d0', leaf='#5ab8a0', stone='#c0c8f0')


@prop('Hall', n=2, solid=.7)
def TinKnight(s, i):
    """A suit of armour that salutes, and rattles when it thinks nobody's looking."""
    HAIL.on(s); s.paint('plume', 'leaf', C(('#d8405a', '#4a7ae0')[i]), veins=False); s.paint('blk', 'plain', C('#14101c')); block(s, (0, .05, 0), (.60, .10, .52), 'stone', .02); j = s.joint('Body', (0, .10, 0)); s.move(j, 6.6 + i, 1.0, rz=[0, 1.5, -1.5, 1, 0])
    with s.at((0, .10, 0), bone=j):
        for q in (-1, 1):
            s.tube([(q * .10, .04, .0), (q * .105, .42, .0), (q * .10, .78, 0)], [.062, .058, .080], 'steel', n=10, crease=60); ball(s, (q * .105, .42, .02), (.070, .062, .070), 'silver', n=10, k=6); ball(s, (q * .105, .035, .06), (.066, .038, .125), 'steel', n=10, k=5)
        s.rings([s.ring((0, y, 0), a, b, 16, power=2.4) for y, a, b in ((.74, .19, .15), (.82, .175, .135), (.92, .155, .12), (1.12, .215, .16), (1.24, .20, .14), (1.30, .10, .09))], 'steel', crease=50); [s.belt((0, y, 0), a, b, .035, .012, 'gold', n=16, power=2.4) for y, a, b in ((.90, .158, .123), (1.24, .20, .14))]; [s.tube([(q * .10, .90, .10), (q * .16, .72, .15)], [.085, .10], 'steel', n=8, flat=(1, .3)) for q in (-1, 1)]; s.stamp('crown', (0, 1.10, .16), .15, '#ffd45a', relief=.5); [ball(s, (q * .255, 1.22, 0), (.095, .085, .095), 'silver', n=11, k=6) for q in (-1, 1)]
        s.tube([(-.265, 1.20, 0), (-.30, .98, .03), (-.27, .80, .10)], [.060, .056, .050], 'steel', n=9, crease=60); ball(s, (-.265, .775, .115), .058, 'silver', n=9, k=6); s.tube([(-.265, -.0, .13), (-.265, 1.72, .10)], .017, 'woody', n=7); layers(s, loop([(0, .30), (.05, .10), (.17, .16), (.19, -.06), (.05, -.04), (0, -.10), (-.05, -.04), (-.04, .10)], 2), [(.010, -.012), (0, 0), (.010, .012)], 'silver', (-.265, 1.68, .10), crease=30)
        a = s.joint('Arm', (.265, 1.20, 0), 'Body'); s.move(a, 6.6 + i, 1.9, .3, rx=[0, -70, -128, -126, -128, -60, 0], rz=[0, 5, 22, 20, 22, 6, 0]); s.move(a, 3.0, 2.0, near=3.0, rx=[0, -124, -128, -126, -128, 0], rz=[0, 20, 22, 20, 22, 0]); s.tube([(.265, 1.20, 0), (.30, .98, .03), (.28, .78, .06)], [.060, .056, .050], 'steel', n=9, crease=60, bone=a); ball(s, (.278, .755, .065), .058, 'silver', n=9, k=6, bone=a)
        h = s.joint('Head', (0, 1.30, 0), 'Body'); s.look(h, 4.5, 55, 6); s.move(h, 5.4, None, ry=[0, 10, 0, -10]); s.tube([(0, 1.27, 0), (0, 1.36, 0)], .075, 'steel', n=10, bone=h); ball(s, (0, 1.46, 0), (.118, .140, .128), 'steel', n=15, k=9, bone=h); block(s, (0, 1.485, .108), (.17, .030, .05), 'blk', .006, bone=h); [ball(s, (q * .040, 1.486, .132), .011, 'glow', n=6, k=4, bone=h) for q in (-1, 1)]; v = s.joint('Visor', (0, 1.50, 0), 'Head'); s.move(v, 6.6 + i, 1.4, rx=[0, 6, -4, 5, 0]); s.rings([[(math.sin(b) * .126, y, math.cos(b) * (.134 + z)) for b in np.linspace(-1.25, 1.25, 9)] for y, z in ((1.36, .0), (1.41, .040), (1.460, .006))], 'silver', closed=False, cap0=False, cap1=False, orient=False, crease=40, bone=v); [ball(s, (q * .116, 1.455, .036), .030, 'gold', n=9, k=5, bone=v) for q in (-1, 1)]; [s.box((t, 1.408, .172 - abs(t) * .35), (.008, .040, .012), 'blk', bone=v) for t in (-.045, -.015, .015, .045)]; s.tube([(0, 1.58, .06), (0, 1.62, 0), (0, 1.52, -.12)], .014, 'gold', n=6, bone=h); [blade(s, (0, 1.605, .01), (x * .05, 1.80 - .03 * abs(x), -.12 - .04 * k), .09, 'plume', .35, h, n=4) for k in range(2) for x in (-1, 0, 1)]
    s.fx('sparkle', (.1, 1.4, .18), n=2, spread=.2, rise=.3); s.fx('dust', (0, .6, .1), n=3)


@prop('Hall', n=2, sit=[(0, .04, 0, .50)], solid=.9)
def CrestThrone(s, i):
    """A high-backed chair for whoever's just arrived, which stands up straighter when they do."""
    HAIL.on(s); c = ('#4a5ad0', '#c83a5a')[i]; s.paint('thr', 'velvet', C(c), motif='crown', motif_size=.17, motif_color=lt(c, .45)); couch(s, 1.0, .86, .50, 1.72, loop([(-.42, .30), (0, .28), (.42, .30), (.44, .90), (.40, 1.36), (.20, 1.58), (0, 1.74), (-.20, 1.58), (-.40, 1.36), (-.44, .90)], 2), 1, 'roll', 'thr', 'cloth2', 'darkt', 'gold', 'claw', -4, None, 'gold', .72, .15); j = s.joint('Crest', (0, 1.60, -.38)); s.move(j, 5.4, 1.2, tall=[1, 1.06, .98, 1.02, 1]); layers(s, sized(CROWN, .15, .12), [(.010, -.028), (0, 0), (.010, .028)], 'gold', (0, 1.80, -.40), crease=40, bone=j); [ball(s, (x * .15, 1.80 + y * .12, -.40), .026, ('accent', 'cloth2', 'accent')[k], n=8, k=6, bone=j) for k, (x, y) in enumerate(((-1.0, .52), (0, .95), (1.0, .52)))]; s.tube([(0, 1.62, -.385), (0, 1.76, -.40)], .03, 'gold', n=8, bone=j); [tassel(s, (q * .41, 1.36, -.345), .16, 'cloth2', 'Tas%d' % (q > 0), 'Back') for q in (-1, 1)]; s.fx('sparkle', (0, 1.9, -.36), n=3, spread=.14, rise=.10); s.fx('crowns', (0, 1.95, -.3), near=2.0, size=.12)


@prop('Hall', ground=None, fix='ceiling', n=2)
def StarLantern(s, i):
    """A lantern folded out of brass and glass into a star, turning on its chain."""
    HAIL.on(s); s.paint('sg', 'glow', C(('#ffd870', '#90c8ff')[i]), hot=C('#ffffff'), cool=C(('#f09a3a', '#4a7ae0')[i]), glow=.7); j = hung(s, -.62, 0., 'gold', .06, .008, by=3); t = s.joint('Turn', (0, -.60, 0), j); spin(s, t, 24., 'ry', 1 - 2 * i); c = np.array([0, -.98, 0]); g = (1 + 5 ** .5) / 2; D = [np.array(v, float) / math.hypot(1, g) for a in (-1, 1) for b in (-g, g) for v in ((0, a, b), (a, b, 0), (b, 0, a))]; ball(s, c, .17, 'sg', n=12, k=8, bone=t); s.tube([(0, -.60, 0), (0, -.82, 0)], .012, 'gold', n=6, bone=t); s.ringtube((0, -.625, 0), .026, .007, 'gold', n=10, k=4, bone=t, crease=80)
    for k, d in enumerate(D):
        L = .40 if k % 2 else .33; u = np.cross(d, [0, 1, 0] if abs(d[1]) < .9 else [1, 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u); B = [c + d * .13 + (u * math.cos(a) + w * math.sin(a)) * .085 for a in np.linspace(0, TAU, 6)[:-1]]; T = c + d * L; V = np.array(B + [T]); s.mesh(V, [(m, (m + 1) % 5, 5) for m in range(5)] + [(4, 3, 2, 1, 0)], 'sg', bone=t, crease=20); [s.tube([B[m], T], [.008, .004], 'gold', n=3, bone=t) for m in (0, 2, 3)]; ball(s, T, .016, 'gold', n=6, k=4, bone=t)
    s.fx('halo', c, size=2.6, alpha=.42, colour=('#ffd890', '#a8d0ff')[i]); s.fx('sparkle', c, n=5, spread=.42, rise=.42)


# ------------------------------------------------------------------ the Kettle: cats
@prop('Hall', n=2, sit=[(0, .06, 0, .50)], solid=.88)
def CatChair(s, i):
    """An armchair that's a cat, or possibly a cat that's an armchair. It purrs, and its tail goes round you."""
    CATS.on(s); c, m = (('#f0a050', '#c8702a'), ('#8a92a8', '#5a6078'))[i]; s.paint('catc', 'fur', C(c), freq=12., motif='stripes', motif_size=.17, motif_color=m, motif_w=.30); s.paint('muzzle', 'fur', C('#fff4e6')); s.rings([s.ring((0, y, 0), .50 * q, .44 * q, 22, power=3.6) for y, q in ((0, .86), (.05, 1.0), (.30, 1.0), (.37, .94))], 'catc', crease=70); cushion(s, (0, .44, .06), (.70, .17, .70), 'cloth2' if i else 'cloth', power=3.6, pipe='pipe'); b = s.joint('Back', (0, .34, -.30)); breathe(s, b, 3.4, .022); pad(s, loop([(-.44, 0), (0, -.04), (.44, 0), (.48, .34), (.34, .66), (0, .72), (-.34, .66), (-.48, .34)], 3), .20, 'catc', (0, .34, -.32), (-8, 0, 0), .08, bone=b)
    for q in (-1, 1):
        s.tube([(q * .47, .50, -.30), (q * .49, .56, .02), (q * .47, .50, .36), (q * .46, .36, .47)], [.11, .125, .115, .10], 'catc', n=12, crease=80); ball(s, (q * .46, .34, .49), (.105, .085, .095), 'muzzle', n=11, k=6); [ball(s, (q * .46 + t, .325, .566 + .010 * (t == 0)), (.022, .024, .018), 'accent', n=6, k=4) for t in (-.05, 0, .05)]; ball(s, (q * .30, .035, .42), (.13, .040, .15), 'catc', n=10, k=5)
    h = head(s, (0, .98, -.40), .235, 'catc', 'muzzle', 'point', ('#58b060', '#f0c040')[i], parent='Back', sleepy=.35, snout_=.80, turn=(46, 16), ear=.95)
    with s.at((0, .98, -.40), bone=h):
        [s.tube([(q * .09, .10, .20), (q * .26, .10 + .035 * m - .03, .20)], [.004, .002], 'white', n=3) for q in (-1, 1) for m in range(3)]
    t = s.joint('Tail', (.40, .16, -.36)); s.move(t, 3.0, None, ry=[0, 12, 0, -10], rz=[0, -6, 0, 6]); s.tube(bend([(.36, .16, -.34), (.66, .12, -.30), (.74, .10, .10), (.62, .13, .44), (.44, .22, .56)], 12), [(0, .085), (.7, .066), (1, .030)], 'catc', n=10, crease=80, bone=t); s.fx('hearts', (0, 1.4, -.3), n=2, near=2.0); s.fx('zzz', (.15, 1.35, -.3), n=2, near=-2.4)


@prop('Hall', n=3, sit=[(0, 0, 0, .40)], solid=.8)
def YarnPouf(s, i):
    """A ball of wool as big as a footstool, that's never been let alone."""
    CATS.on(s); c = ('#e8607a', '#4aa0d0', '#f0b03a')[i]; s.paint('yarn', 'velvet', C(c)); s.paint('yarn2', 'velvet', lt(c, .25)); j = s.joint('Ball', (0, 0, 0)); s.press(j, .6, .24); s.move(j, 6.0 + i, 1.4, rz=[0, 4, -4, 2, 0]); ball(s, (0, .205, 0), (.29, .205, .29), 'yarn', n=20, k=11, bone=j); r = np.random.default_rng(i)
    for k in range(9):
        a, b = r.uniform(0, 180), r.uniform(-70, 70); s.ringtube((0, .207, 0), .285, .017, ('yarn2', 'yarn')[k % 2], n=22, k=4, rot=(b, a, 0), sy=.73 if abs(b) < 45 else .9, crease=80, bone=j) if abs(b) < 40 else s.rings([s.ring((0, .207 + .19 * math.sin(e), 0), .297 * math.cos(e) + o, .297 * math.cos(e) + o, 22) for e, o in ((k * .12 - .55, 0), (k * .12 - .50, .012), (k * .12 - .45, 0))], 'yarn2', cap0=False, cap1=False, crease=80, bone=j)
    t = s.joint('End', (.24, .06, .14)); s.move(t, 2.6, None, ry=[0, 9, 0, -9]); s.tube(bend([(.15, .08, .10), (.34, .018, .19), (.44, .014, .06), (.56, .014, .14), (.60, .014, .02)], 14), .014, 'yarn2', n=5, bone=t); [s.tube([p, q], .010, 'palex', n=6, bone=j) for p, q in (((-.10, .28, .0), (.06, .52, .10)), ((.10, .28, -.02), (-.08, .50, .12)))] if i == 0 else None; i == 0 and [ball(s, p, .018, 'gold', n=7, k=5, bone=j) for p in ((.062, .525, .102), (-.083, .505, .122))]; s.fx('dust', (0, .4, 0), n=3, colour=c)


@prop('Hall', solid=.5)
def KettleLamp(s):
    """A lamp stacked out of teapots, each with something to say about the one below."""
    CATS.on(s); cs = ('#3f9a9a', '#e8607a', '#f2a04a'); [s.paint('tp%d' % k, 'glaze', C(c), trims=((.44, .52, C('#fff0dc')),)) for k, c in enumerate(cs)]; turned(s, [(.21, 0), (.22, .025), (.14, .05), (.12, .07)], 'woodt', n=16); y = .06; P = None
    for k, r in enumerate((.205, .175, .145)):
        j = s.joint('Pot%d' % k, (0, y, 0), P); s.move(j, 4.0 + .7 * k, None, k, rz=[0, 1.6, 0, -1.6], ry=[0, 7, 0, -7]); P = 'Pot%d' % k; a = (20, 160, -60)[k]
        with s.at((0, y, 0), (0, a, 0), bone=j):
            turned(s, [(r * .60, 0), (r * .98, r * .35), (r * 1.08, r * .82), (r * .85, r * 1.35), (r * .55, r * 1.62), (r * .58, r * 1.72)], 'tp%d' % k, n=18); cane(s, [(r * .9, r * .6, 0), (r * 1.5, r * .8, 0), (r * 1.62, r * 1.5, 0), (r * 1.95, r * 1.75, 0)], [(0, r * .24), (1, r * .10)], 'tp%d' % k, 7, 8); cane(s, [(-r * .85, r * 1.3, 0), (-r * 1.6, r * 1.4, 0), (-r * 1.62, r * .6, 0), (-r * 1.0, r * .45, 0)], r * .10, 'tp%d' % k, 9, 7); eyes(s, (0, r * 1.0, r * .98), r * .62, r * .14, '#5a3a2a', 'tp%d' % k, parent=P, every=3.4 + k, name='Lid%d_' % k); s.tube(bend([(-r * .22, r * .60, r * 1.03), (0, r * .50, r * 1.06), (r * .22, r * .60, r * 1.03)], 4), r * .045, 'nose', n=5)
        s.fx('steam', (r * 1.95 * math.cos(math.radians(a)), y + r * 1.9, -r * 1.95 * math.sin(math.radians(a))), P, n=2, rise=.3, size=.10); y += r * 1.66
    s.tube([(0, y - .02, 0), (0, y + .20, 0)], .014, 'gold', n=7, bone='Pot2'); shade(s, .26, .13, .24, 'cloth2', y + .12, 'trim', .015, 18, 'Pot2'); [s.tube([(0, y + .19, 0), (math.sin(a) * .212, y + .24, math.cos(a) * .212)], .006, 'gold', n=4, bone='Pot2') for a in np.linspace(0, TAU, 4)[:-1]]; lit(s, (0, y + .22, 0), 1.8, alpha=.44)


@prop('Hall', solid=.8)
def CatTree(s):
    """A tree for climbing, with a kitten in the box, a kitten on the top and a mouse on a string."""
    CATS.on(s); fur(s, 'kitA', '#3a3440', freq=20.); fur(s, 'kitB', '#f4ece0', freq=20.); s.paint('muzzle', 'fur', C('#fff4e6')); s.paint('carpet', 'velvet', C('#3f9a9a'), motif='paw', motif_size=.15, motif_color='#9ae0d8'); [s.rings([s.ring((x, y + q, z), r * f, r * f, 18, power=3) for q, f in ((0, .96), (.02, 1.0), (.05, 1.0), (.06, .96))], 'carpet', crease=50) for x, y, z, r in ((0, 0, 0, .40), (.10, .92, 0, .26), (-.14, 1.36, 0, .22), (.12, 1.72, -.02, .20))]; [s.tube([(x, y0, z), (x, y1, z)], .050, 'rope', n=10) for x, y0, y1, z in ((.12, .05, 1.74, -.10), (-.20, .05, 1.38, -.06), (.16, .05, .94, .12))]; block(s, (-.12, .30, .10), (.42, .46, .38), 'carpet', .03); s.paint('dim', 'plain', C('#1c1420')); layers(s, oval(.125, .125, 16), [(0, 0), (.0, .006)], 'dim', (-.12, .32, .291)); s.ringtube((-.12, .32, .294), .128, .016, 'trim', n=18, k=5, crease=80)
    for n, (p, c, sl) in enumerate((((-.12, .22, .22), 'kitA', 0), ((.12, 1.775, -.02), 'kitB', .5))):
        if n:
            b = s.joint('Loaf', p); breathe(s, b, 3.6, .05); ball(s, (p[0], p[1] + .070, p[2] - .03), (.12, .075, .15), c, n=13, k=7, bone=b); t = s.joint('Tail', (p[0] + .10, p[1] + .05, p[2] - .10), 'Loaf'); s.move(t, 2.6, None, rx=[0, 16, 0, -10]); s.tube(bend([(p[0] + .08, p[1] + .06, p[2] - .10), (p[0] + .20, p[1] + .02, p[2] - .02), (p[0] + .22, p[1] - .14, p[2] + .02), (p[0] + .19, p[1] - .24, p[2] + .05)], 6), [(0, .026), (1, .012)], c, n=7, bone=t)
        head(s, (p[0], p[1] + (.045 if n else 0), p[2] + .07), .085, c, 'muzzle', 'point', '#f0c040' if n == 0 else '#58a0e0', parent='Loaf' if n else None, name='Kit%d' % n, sleepy=sl, snout_=.8, turn=(50, 20))
    m = s.joint('Toy', (-.30, 1.37, .10)); s.move(m, 1.9, None, rx=[0, 14, 0, -14], rz=[9, 0, -9, 0]); s.tube([(-.30, 1.38, .10), (-.30, 1.02, .10)], .004, 'rope', n=3, bone=m); ball(s, (-.30, .985, .10), (.028, .034, .040), 'accent', n=8, k=5, bone=m); [ball(s, (-.30 + q * .018, 1.010, .115), .012, 'trim', n=6, k=4, bone=m) for q in (-1, 1)]; s.tube([(-.30, .965, .07), (-.29, .93, .05), (-.31, .90, .06)], .004, 'accent', n=3, bone=m); s.fx('hearts', (.12, 2.0, 0), n=1, near=2.0)


# ------------------------------------------------------------------ the Den: foxes
@prop('Hall', n=2, sit=[(0, .05, 0, .48)], solid=.88)
def FoxChair(s, i):
    """A fox curled round to make a chair, with one ear up."""
    FOX.on(s); c = ('#e0702a', '#b8b4c4')[i]; s.paint('foxc', 'fur', C(c), freq=11.); s.paint('muzzle', 'fur', C('#fff6ea')); s.paint('sock', 'fur', C('#3a2a28')); s.rings([s.ring((0, y, 0), .52 * q, .50 * q, 22) for y, q in ((0, .84), (.06, 1.0), (.26, 1.02), (.36, .92))], 'foxc', crease=80); cushion(s, (0, .425, .04), (.74, .17, .72), 'cloth2', power=2.4, pipe='pipe', button='gold'); b = s.joint('Back', (0, .30, -.30)); breathe(s, b, 4.4, .025); s.tube(bend([(-.52, .46, .18), (-.56, .58, -.14), (-.30, .74, -.44), (.10, .80, -.50), (.44, .70, -.36), (.56, .54, .0)], 14), [(0, .10), (.3, .165), (.6, .19), (1, .135)], 'foxc', n=13, crease=80, bone=b)
    t = s.joint('Tail', (.50, .42, .0)); s.move(t, 3.8, None, ry=[0, 9, 0, -9], rz=[0, 3, 0, -3]); P = bend([(.52, .48, -.06), (.64, .30, .20), (.52, .20, .48), (.24, .16, .60), (-.02, .15, .58)], 12); s.tube(P[:10], [(0, .10), (.6, .165), (1, .13)], 'foxc', n=12, crease=80, bone=t); s.tube(P[8:], [(0, .142), (.6, .10), (1, .015)], 'muzzle', n=11, crease=80, bone=t); h = head(s, (-.42, .50, .24), .21, 'foxc', 'muzzle', 'point', '#e0a030', sleepy=.40, face=20, snout_=1.25, turn=(44, 14), ear=1.15); [ball(s, (x, .10, z), (.085, .075, .13), 'sock', n=9, k=5) for x, z in ((-.30, .47), (-.14, .53))]; s.fx('leaves', (0, 1.2, -.2), n=3, spread=.5, colour='#f0a040'); s.fx('zzz', (-.4, 1.0, .3), n=2, near=-2.2)


@prop('Hall', solid=.85)
def BurrowTable(s):
    """A table grown over a burrow. Somebody's in; the lamp's lit; there are two pairs of eyes."""
    FOX.on(s); s.paint('dim', 'plain', C('#2a1a14')); s.paint('moss', 'foliage', C('#7aa83a'), color2=C('#b8d86a')); boulder(s, (0, .22, 0), (.50, .34, .46), 'moss', 3, 18, 9, .10); table(s, .60, .72, base=None, top='woodx', rim='darkt'); [cane(s, [(math.sin(a) * .20, .69, math.cos(a) * .20), (math.sin(a + .3) * .36, .50, math.cos(a + .3) * .36), (math.sin(a) * .47, .22, math.cos(a) * .47), (math.sin(a - .1) * .60, .0, math.cos(a - .1) * .60)], [(0, .06), (.6, .042), (1, .020)], 'darky', 8, 7) for a in (.9, 2.2, 3.4, 4.6, 5.6)]
    with s.at((0, .24, .40), (-8, 0, 0)):
        layers(s, oval(.17, .18, 18), [(0, -.06), (0, .050)], 'dim', crease=40); s.ringtube((0, 0, .046), .180, .030, 'darkx', n=20, k=6, crease=80); j = s.joint('In', (0, -.10, .0)); s.move(j, 5.0, 1.6, y=[-.03, .02, .01, .02, -.03])
        fur(s, 'kitf', '#e0702a', freq=20.); s.paint('muzzle', 'fur', C('#fff6ea'))
        for q, sc, y in ((-1, 1., -.06), (1, .8, -.08)):
            with s.at((q * .070, y, .045), scale=sc, bone=j):
                ball(s, (0, 0, 0), (.070, .066, .040), 'kitf', n=11, k=6); [s.tube([(e * .036, .04, 0), (e * .050, .10, -.005)], [.026, .003], 'kitf', n=5, flat=(1, .5)) for e in (-1, 1)]; [ball(s, (e * .026, .010, .034), .013, 'eyew', n=7, k=4) for e in (-1, 1)]; [ball(s, (e * .026, .010, .044), .007, 'ink', n=5, k=3) for e in (-1, 1)]; ball(s, (0, -.018, .040), (.022, .016, .018), 'muzzle', n=7, k=4); ball(s, (0, -.010, .056), .007, 'nose', n=5, k=3)
    turned(s, [(.012, 0), (.04, .01), (.045, .09), (.012, .10)], 'glow', (.27, .30, .40), n=9); s.tube([(.17, .42, .28), (.25, .46, .36), (.27, .44, .40), (.27, .39, .40)], .007, 'iron', n=4); s.fx('halo', (.27, .35, .43), size=.8, alpha=.42, colour='Glow'); s.fx('fireflies', (0, .6, .3), n=4, spread=.55, rise=.2); candle(s, (-.22, .72, .10), .12, .022, 'brass'); [ball(s, (.18 + .06 * k, .745, -.10 - .05 * (k % 2)), .030, ('red', 'cloth2')[k % 2], n=7, k=5) for k in range(4)]


@prop('Hall', solid=.5)
def RootLantern(s):
    """A lantern on a crook of root, that leans down to see where you're putting your feet."""
    FOX.on(s); j = s.joint('Crook', (0, .20, 0)); s.move(j, 5.4, None, rz=[0, 2, 0, -2]); s.lean(j, 3.0, 7); [leg(s, (0, .22, 0), (math.sin(a) * .28, 0, math.cos(a) * .28), .036, style='root', mat='darkt') for a in (.3, 1.6, 2.9, 4.1, 5.3)]; P = bend([(0, .12, 0), (-.08, .60, .02), (.06, 1.10, 0), (-.02, 1.60, -.02), (.18, 1.86, 0), (.40, 1.78, .02), (.42, 1.60, .02)], 16); s.tube(P, [(0, .062), (.6, .036), (1, .012)], 'darky', n=8, crease=70, bone=j); [blade(s, P[k], np.array(P[k]) + np.array(d) * .17, .10, 'leaf', .2, j) for k, d in ((5, (1, .5, .2)), (7, (-1, .5, -.2)), (10, (-.8, .7, .3)), (12, (.2, 1, .3)))]; t = s.joint('Lamp', (.42, 1.60, .02), 'Crook'); s.move(t, 2.8, None, rz=[0, 9, 0, -9], rx=[5, 0, -5, 0]); s.ringtube((.42, 1.575, .02), .028, .007, 'brass', n=10, k=4, bone=t, crease=80)
    with s.at((.42, 1.20, .02), bone=t):
        turned(s, [(.06, 0), (.10, .015), (.10, .04)], 'brass', n=8); s.rings([s.ring((0, y, 0), q, q, 8) for y, q in ((.035, .090), (.14, .105), (.25, .080))], 'pane', crease=30); turned(s, [(.11, .245), (.105, .265), (.04, .33), (.018, .35), (.012, .375)], 'brass', n=8); [s.tube([(math.sin(a) * .094, .035, math.cos(a) * .094), (math.sin(a) * .110, .14, math.cos(a) * .110), (math.sin(a) * .085, .25, math.cos(a) * .085)], .008, 'brass', n=4) for a in np.linspace(0, TAU, 5)[:-1] + .39]
    s.fx('halo', (.42, 1.34, .02), 'Lamp', size=1.7, alpha=.44, colour='Glow'); s.fx('moths', (.42, 1.4, .02), n=3, spread=.35); s.fx('leaves', (0, 1.8, 0), n=2, spread=.3, rise=1.4, colour='#f0a040')


# ------------------------------------------------------------------ the Sleepover
@prop('Hall', n=2, sit=[(0, 0, 0, .40)], solid=.8)
def SheepPouf(s, i):
    """A sheep to count, or to put your feet up on."""
    DOZE.on(s); fur(s, 'wool', ('#fff8f0', '#4a4458')[i], freq=7.); fur(s, 'facew', ('#4a4458', '#fff0e4')[i], freq=16.); s.paint('muzzle', 'fur', C(('#5a5468', '#ffe4d4')[i])); [s.tube([(x, .16, z), (x, .02, z)], [.045, .036], 'facew', n=8) for x in (-.13, .13) for z in (-.16, .14)]; [ball(s, (x, .022, z + .01), (.042, .024, .050), 'nose', n=8, k=4) for x in (-.13, .13) for z in (-.16, .14)]; b = s.joint('Wool', (0, .10, 0)); breathe(s, b, 4.0, .04); s.press(b, .6, .20); r = np.random.default_rng(i)
    with s.at((0, 0, 0), bone=b):
        ball(s, (0, .27, -.01), (.27, .15, .32), 'wool', n=16, k=8)
        for k in range(16):
            a = k * 2.4; q = math.sqrt((k + .5) / 16); ball(s, (math.sin(a) * .24 * q, .30 + .085 * math.sqrt(max(0, 1 - q * q)), -.01 + math.cos(a) * .29 * q), r.uniform(.075, .10), 'wool', n=8, k=6)
    head(s, (0, .30, .30), .115, 'facew', 'muzzle', 'flop', '#f0c040', parent='Wool', sleepy=.45, snout_=.95, turn=(50, 16), ear=.8); ball(s, (0, .43, .30), (.075, .05, .065), 'wool', n=9, k=6, bone='Head'); t = s.joint('Tail', (0, .28, -.32), 'Wool'); wag(s, t, 'ry', 22, .8); ball(s, (0, .27, -.35), .050, 'wool', n=8, k=6, bone=t); s.fx('zzz', (.1, .55, .35), n=2, near=-2.0); s.fx('hearts', (0, .6, .3), n=1, near=1.8)


@prop('Hall', sit=[(-.45, .10, 90, .55), (.45, .10, -90, .55)], solid=.9)
def MoonBed(s):
    """A bed in the lap of a crescent moon; the blanket goes up and down, though there's nobody in it."""
    DOZE.on(s); s.paint('moonw', 'glaze', C('#fff0c0')); s.paint('quiltm', 'velvet', C('#8a9ae8'), motif='quilt', motif_size=.26, motif_color='#ffffff', patches=('#8a9ae8', '#ffd8e8', '#a8e0d0', '#ffe8b0', '#c8b0f0')); w, L = 1.30, 1.9
    for z in (-1, 1):
        O = [(math.sin(a) * 1.12, .98 - math.cos(a) * .98) for a in np.linspace(-1.55, 1.75, 22)] + [(math.sin(a) * .92 + .04, 1.10 - math.cos(a) * .86) for a in np.linspace(1.62, -1.40, 20)]; layers(s, O, [(.02, -.045), (0, -.02), (0, .02), (.02, .045)], 'moonw', (0, 0, z * (w / 2 + .02)), crease=50)
    block(s, (0, .30, 0), (1.62, .10, w), 'woodx', .016); block(s, (0, .43, 0), (1.72, .20, w - .06), 'trim', .06, crease=80); pillow(s, (-.62, .60, 0), (.48, .17, .98), 'cloth2', (0, 0, 16), power=4.0, pipe='pipe'); pillow(s, (-.50, .68, .20), (.36, .14, .40), 'accent', (0, 14, 26), power=3.0, pipe='pipe'); j = s.joint('Quilt', (.22, .50, 0)); s.move(j, 4.6, None, tall=[1, 1.10, 1.04, .97]); V = [[(x, .535 + h * (1 - abs(v) ** 2.6), v * (w / 2 - .015)) for v in np.linspace(-1, 1, 11)] for x, h in ((-.30, .075), (-.10, .14), (.22, .17), (.52, .13), (.84, .06))]; s.rings(V, 'quiltm', closed=False, cap0=False, cap1=False, orient=False, crease=80, bone=j); s.tube([V[0][k] for k in range(11)], .030, 'trim', n=6, bone=j, crease=80); [s.tube([(-.30 + .285 * k, .54, z * (w / 2 - .02)) for k in range(5)], .022, 'quiltm', n=5, bone=j) for z in (-1, 1)]
    st = s.joint('Star', (1.10, 1.02, w / 2 + .02)); s.move(st, 3.0, None, rz=[0, 13, 0, -13]); s.tube([(1.09, 1.10, w / 2 + .02), (1.12, .86, w / 2 + .02)], .005, 'gold', n=4, bone=st); layers(s, sized(star(1, .48), .10), [(.01, -.02), (0, 0), (.01, .02)], 'glow', (1.12, .78, w / 2 + .02), crown=.014, sink=-.014, crease=40, bone=st); s.fx('halo', (1.12, .78, w / 2 + .02), 'Star', size=.9, alpha=.42, colour='Glow'); s.fx('zzz', (-.5, .9, 0), n=2, size=.10); s.fx('stars', (.2, .8, 0), n=3, spread=.6, near=2.4)


@prop('Hall', solid=.6)
def DreamJar(s):
    """A jar of somebody's dreams on a stand; you can very nearly see what they're about."""
    DOZE.on(s); s.paint('dream', 'glow', C('#c8a8ff'), hot=C('#fff0ff'), cool=C('#7a9aff'), glow=.6); [leg(s, (math.sin(a) * .10, .50, math.cos(a) * .10), (math.sin(a) * .22, 0, math.cos(a) * .22), .024, style='turned', mat='woodt', foot_mat='gold') for a in np.linspace(0, TAU, 4)[:-1]]; s.rings([s.ring((0, y, 0), q, q, 18) for y, q in ((.49, .20), (.505, .22), (.53, .22), (.54, .20))], 'woodx', crease=50); j = s.joint('Jar', (0, .53, 0)); s.move(j, 5.0, 1.2, rz=[0, 2, -2, 1, 0]); turned(s, [(.14, .53), (.185, .55), (.205, .62)], 'glass', n=18, bone=j); turned(s, [(.203, .61), (.215, .74), (.200, .90), (.15, .98)], 'dream', n=18, bone=j); turned(s, [(.152, .975), (.125, 1.02), (.125, 1.06), (.145, 1.07), (.14, 1.09)], 'glass', n=18, bone=j); turned(s, [(.115, 1.08), (.13, 1.09), (.125, 1.17), (.10, 1.19)], 'palet', n=14, bone=j); s.belt((0, 1.03, 0), .130, .130, .03, .010, 'accent', n=16, bone=j); [s.tube([(.02, 1.03, .135), (.02 + q * .09, 1.05 + .02 * q, .19), (.02 + q * .05, 1.02, .155)], .009, 'accent', n=5, bone=j) for q in (-1, 1)]; s.stamp('moon', (0, .78, .212), .15, '#ffffff', relief=.1); s.fx('swirl', (0, .78, .20), 'Jar', size=.24, colour='#ffffff', alpha=.7); s.fx('halo', (0, .80, 0), size=1.5, alpha=.44, colour='#c8b0ff'); s.fx('ghosts', (0, 1.2, 0), n=2, size=.12, colour='#ffe0ff', rise=.6); s.fx('sparkle', (0, .8, 0), n=4, spread=.25, rise=.2, colour='#ffe8ff')


# ------------------------------------------------------------------ the Studio
@prop('Hall', n=3, sit=[(0, 0, 0, .48)], solid=.85)
def TubeStool(s, i):
    """A paint tube, squeezed, with a cushion the colour of what's in it. It lets out a little more when you sit."""
    ARTS.on(s); c = ('#e8483a', '#3a8ae0', '#f0b82a')[i]; s.paint('pt', 'velvet', C(c)); s.paint('ptw', 'glaze', C(c)); s.paint('label', 'plain', C('#fff8e8')); turned(s, [(.13, 0), (.14, .015), (.14, .075), (.10, .09)], 'white', n=14); s.rings([s.ring((0, y, 0), a, b, 18) for y, a, b in ((.085, .09, .09), (.12, .19, .19), (.30, .205, .17), (.42, .22, .12))], 'silver', crease=60); s.rings([s.ring((0, y, 0), a, b, 18) for y, a, b in ((.17, .200, .186), (.18, .204, .188), (.34, .214, .162), (.35, .212, .158))], 'label', cap0=False, cap1=False, crease=60); s.stamp('drop', (0, .265, .182), .13, c, relief=.1); s.rings([s.ring((0, y, 0), a, b, 18) for y, a, b in ((.40, .19, .15), (.425, .21, .19), (.43, .20, .19))], 'darkx', crease=50); cushion(s, (0, .455, 0), (.44, .09, .42), 'pt', power=2.6, pipe='pipe'); j = s.joint('Blob', (.10, .01, .12)); s.move(j, 4.0 + i, 1.4, big=[1, 1.10, 1.06, 1.03, 1]); s.press(j, .9, -.3); s.tube(bend([(.06, .045, .10), (.16, .040, .16), (.24, .032, .10), (.28, .028, .20)], 8), [(0, .040), (.7, .036), (1, .012)], 'ptw', n=8, crease=80, bone=j); ball(s, (.27, .018, .20), (.06, .018, .05), 'ptw', n=9, k=4, bone=j); s.fx('drips', (.27, .06, .2), n=1, rise=.04, size=.04, colour=c); s.fx('pops', (0, .5, 0), n=2, near=1.4, colour=c)


@prop('Hall', solid=.88)
def PaletteTable(s):
    """A palette for a table top; the colours creep about and mix when nobody's painting."""
    ARTS.on(s); cs = ('#e8483a', '#f0b82a', '#4ab05a', '#3a8ae0', '#9a5ad0', '#ff8ac0', '#ffffff'); [s.paint('q%d' % k, 'glaze', C(c)) for k, c in enumerate(cs)]; O = loop([(-.62, -.10), (-.46, -.44), (0, -.52), (.46, -.42), (.68, -.02), (.52, .38), (.10, .46), (-.04, .26), (-.30, .30), (-.56, .24)], 3); board(s, O, .045, 'palex', (0, .72, 0), (90, 0, 0), .014); [leg(s, (x, .70, z), (x * 1.18, 0, z * 1.18), .030, style='taper', mat='woodt', foot_mat='gold') for x, z in ((-.40, .26), (.40, .30), (.40, -.24), (-.36, -.20))]
    for k in range(7):
        a = -.5 + k * .62; p = (math.cos(a) * .46 + .02, .742, -math.sin(a) * .33 - .02); j = s.joint('Dab%d' % k, p); s.move(j, 4.0 + .5 * k, None, k, big=[1, 1.16, 1, .92], ry=[0, 40, 90, 40]); r = np.random.default_rng(k); s.rings([[(p[0] + math.cos(b) * q * (1 + .18 * math.sin(3 * b + k)), y, p[2] + math.sin(b) * q * (1 + .18 * math.sin(3 * b + k))) for b in np.linspace(0, TAU, 13)[:-1]] for y, q in ((.738, .078), (.750, .074), (.764, .046), (.772, .012))], 'q%d' % k, crease=80, bone=j)
    pot(s, 'cup', .075, .13, 'pot', (.02, .742, .02), 12, soil=False); None
    s.rings([s.ring((.02, y, .02), q, q, 12) for y, q in ((.838, .066), (.846, .072))], 'q3', crease=40); b = s.joint('Brushes', (.02, .76, .02)); s.move(b, 5.0, 1.6, ry=[0, 60, 120, 60, 0]); [(s.tube([(.02, .75, .02), (.02 + math.sin(a) * .075, 1.02 + .03 * m, .02 + math.cos(a) * .075)], .007, ('palex', 'red', 'accent', 'woodx')[m], n=5, bone=b), s.tube([(.02 + math.sin(a) * .070, 1.00 + .03 * m, .02 + math.cos(a) * .070), (.02 + math.sin(a) * .080, 1.05 + .03 * m, .02 + math.cos(a) * .080), (.02 + math.sin(a) * .092, 1.10 + .03 * m, .02 + math.cos(a) * .092)], [.009, .015, .002], 'q%d' % m, n=6, bone=b)) for m, a in enumerate((.3, 1.9, 3.4, 5.0))]; w = s.joint('Paintbrush', (-.24, .765, .05)); s.move(w, 6.0, None, x=[0, .10, .04, -.08], z=[0, .04, -.06, -.02], ry=[0, 60, 10, -40]); s.tube([(-.30, .752, .02), (-.10, .752, .14)], .010, 'woodx', n=6, bone=w); s.tube([(-.30, .752, .02), (-.355, .754, -.013)], [.016, .003], 'q4', n=6, bone=w); s.fx('pops', (.2, .8, -.1), n=2, spread=.3, colour='#ffd8a0'); s.fx('sparkle', (0, .82, 0), n=3, spread=.45, rise=.05)


@prop('Hall', solid=.5)
def PencilLamp(s):
    """Three pencils leaning on each other, holding up a light; now and then the red one draws a circle on the air."""
    ARTS.on(s); cs = ('#e8483a', '#f0b82a', '#3a8ae0'); [s.paint('pen%d' % k, 'glaze', C(c)) for k, c in enumerate(cs)]
    for k in range(3):
        a = TAU * k / 3; b, t = np.array([math.sin(a) * .30, .085, math.cos(a) * .30]), np.array([math.sin(a + 2.6) * .13, 1.42, math.cos(a + 2.6) * .13]); d = (t - b) / np.linalg.norm(t - b); s.tube([b, t], .036, 'pen%d' % k, n=6, crease=20); s.tube([b, b - d * .055, b - d * .088], [.036, .016, .003], 'palex', n=6, crease=20); s.tube([b - d * .058, b - d * .088], [.014, .002], 'ink', n=6); s.tube([t, t + d * .05], .038, 'gold', n=8); s.tube([t + d * .05, t + d * .10], .034, 'cloth', n=8)
    s.ringtube((0, .78, 0), .070, .012, 'rope', n=14, k=4, rot=(90, 0, 0), crease=80); s.tube([(0, 1.36, 0), (0, 1.60, 0)], .013, 'gold', n=6); s.ringtube((0, 1.38, 0), .112, .010, 'gold', n=14, k=4, rot=(90, 0, 0), crease=80); [s.tube([(0, 1.38, 0), (math.sin(a) * .112, 1.38, math.cos(a) * .112)], .007, 'gold', n=4) for a in np.linspace(0, TAU, 4)[:-1]]; j = s.joint('Shade', (0, 1.50, 0)); s.move(j, 4.4, None, ry=[0, 20, 0, -20], rz=[0, 1.5, 0, -1.5]); s.paint('paper_', 'paper', C('#fff4dc')); shade(s, .30, .16, .28, 'paper_', 1.50, None, 0, 18, 'Shade'); [s.tube([(0, 1.56, 0), (math.sin(a) * .256, 1.62, math.cos(a) * .256)], .006, 'gold', n=4, bone=j) for a in np.linspace(0, TAU, 4)[:-1]]; [s.stamp(p, (math.sin(a) * .235, 1.63, math.cos(a) * .235), .15, c, (math.sin(a), .4, math.cos(a)), relief=0) for p, a, c in (('sun', 0, '#f0b82a'), ('fish', 1.57, '#3a8ae0'), ('heart', 3.14, '#e8483a'), ('leaf', 4.71, '#4ab05a'))]; lit(s, (0, 1.62, 0), 1.9, alpha=.44); s.fx('letters', (0, 1.85, 0), n=3, spread=.2, colour='#ff8a7a')


@prop('Hall', n=3, solid=.6)
def EaselWalker(s, i):
    """An easel that shifts its feet to get the light; the picture on it isn't quite finished, and knows it."""
    ARTS.on(s); w, h = ((.62, .78), (.84, .60), (.58, .58))[i]; j = s.joint('Shift', (0, 0, 0)); s.move(j, 7.0 + i, 1.4, i, ry=[0, 4, -4, 3, 0], rz=[0, .8, -.8, .4, 0])
    with s.at((0, 0, 0), bone=j):
        [s.tube([(q * .34, .004, .16), (q * .06, 1.72, -.10)], .021, 'woodx', n=5) for q in (-1, 1)]; s.tube([(0, .004, -.52), (0, 1.68, -.12)], .019, 'woodx', n=5); block(s, (0, 1.655, -.105), (.20, .05, .06), 'darkx', .008); s.tube([(-.24, .62, .066), (.24, .62, .066)], .016, 'woodx', n=5); block(s, (0, .66, .105), (.58, .035, .10), 'woodx', .008)
        with s.at((0, .68, .104), (-8.6, 0, 0)):
            s.paint('canv', 'plain', C('#fff8ec')); block(s, (0, h / 2, 0), (w, h, .030), 'canv', .005); z = .018
            if i == 0:
                [s.stamp(p, (x * w, y * h, z), k, c, relief=0, deep=.03) for p, x, y, k, c in (('sun', -.22, .80, .22, '#f0b82a'), ('leaf', .22, .34, .26, '#4ab05a'), ('leaf', .05, .24, .22, '#3a8a5a'), ('bird', .20, .78, .16, '#5a6ad0'), ('petal', -.20, .28, .18, '#ff7a9a'))]
            elif i == 1:
                [s.stamp(p, (x * w, y * h, z), k, c, relief=0, deep=.03) for p, x, y, k, c in (('fish', -.16, .50, .38, '#e8703a'), ('bubble', .22, .72, .14, '#3a8ae0'), ('bubble', .30, .46, .10, '#3a8ae0'), ('shell', .24, .22, .18, '#f0a0b0'))]
            else:
                [s.stamp(p, (x * w, y * h, z), k, c, relief=0, deep=.03) for p, x, y, k, c in (('eye', -.16, .62, .20, '#5a3a2a'), ('eye', .18, .54, .15, '#3a7a8a'), ('heart', .02, .24, .26, '#e8483a'))]
        block(s, (0, 1.455 if i == 0 else 1.275 if i == 1 else 1.255, -.022 if i == 0 else .004), (.14, .05, .09), 'darkx', .008)
        b = s.joint('Brush', (.10, 1.0, .10), 'Shift'); s.move(b, 5.0, 2.4, x=[0, .06, -.10, .04, -.04, 0], y=[0, .10, .02, -.08, .04, 0], rz=[0, 9, -9, 8, -4, 0]); s.tube([(.10, 1.0, .095), (.24, 1.12, .28)], [.006, .010], 'red', n=6, bone=b); s.tube([(.10, 1.0, .095), (.075, .98, .045)], [.014, .004], 'accent', n=6, bone=b)
    s.fx('sparkle', (.08, 1.0, .06), 'Brush', n=3, spread=.05, rise=.05, size=.07); s.fx('pops', (0, 1.0, .08), n=1, spread=.2, size=.10, colour=('#f0b82a', '#3a8ae0', '#ff7a9a')[i])


# ------------------------------------------------------------------ the Sky Bar
@prop('Hall', n=2, sit=[(0, .02, 0, .50)], solid=.88)
def CoupeChair(s, i):
    """A cocktail glass to sit in, with a slice of something on the rim; it fizzes."""
    SKYB.on(s); c = ('#ff8ac8', '#40d0d0')[i]; s.paint('drink', 'velvet', C(c)); s.paint('cup_', 'glaze', lt(c, .62)); s.paint('fruit', 'velvet', C(('#ffd04a', '#8ade4a')[i])); s.paint('peel', 'glaze', C(('#f0a02a', '#3aa84a')[i])); turned(s, [(.36, 0), (.37, .02), (.12, .055), (.05, .10), (.045, .17), (.08, .20), (.26, .26), (.42, .36), (.48, .50)], 'cup_', n=24, cap1=False); n = 24; f = lambda k: .5 - .5 * math.cos(TAU * k / n); s.rings([[(math.sin(TAU * k / n) * r, y + b * f(k), math.cos(TAU * k / n) * r) for k in range(n)] for r, y, b in ((.478, .49, 0), (.505, .54, .20), (.525, .57, .42), (.495, .57, .42), (.470, .52, .20), (.435, .42, 0))], 'cup_', cap0=False, cap1=False, orient=False, crease=80); s.tube([(math.sin(TAU * k / n) * .510, .572 + .42 * f(k), math.cos(TAU * k / n) * .510) for k in range(n + 1)], .022, 'gold', n=5, cap0=False, cap1=False, crease=80); cushion(s, (0, .46, .0), (.82, .16, .82), 'drink', power=2.0, n=20, pipe='pipe'); j = s.joint('Slice', (.42, .84, -.28)); s.move(j, 4.2, 1.0, rz=[0, 9, -6, 4, 0])
    with s.at((.40, .90, -.28), (0, 52, 0), bone=j):
        layers(s, oval(.155, .155, 18), [(.006, -.018), (0, 0), (.006, .018)], 'peel', crease=40); [layers(s, oval(.135, .135, 16), [(0, 0), (.0, .004)], 'fruit', (0, 0, z), (0, y, 0), crease=40) for z, y in ((.017, 0), (-.017, 180))]; [s.tube([(0, 0, z), (math.cos(a) * .128, math.sin(a) * .128, z)], .006, 'trim', n=3) for z in (-.021, .021) for a in np.linspace(0, TAU, 7)[:-1]]
    s.tube([(-.30, .40, -.18), (-.40, .92, -.30), (-.52, 1.10, -.34)], .018, 'trim', n=7); s.fx('bubbles', (0, .56, 0), n=6, spread=.34, rise=.6, colour=c); s.fx('sparkle', (0, .8, 0), n=3, spread=.45, rise=.3)


@prop('Hall', solid=.5)
def BubbleLamp(s):
    """A column of light with slow bubbles going up it."""
    SKYB.on(s); s.paint('col', 'glow', C('#5ab0ff'), hot=C('#d8f8ff'), cool=C('#8a5af0'), glow=.6); s.paint('blob', 'glow', C('#ff9ad8'), hot=C('#fff0fa'), glow=.6); turned(s, [(.22, 0), (.23, .03), (.18, .10), (.13, .16), (.14, .19)], 'gold', n=18); s.tube([(0, .16, 0), (0, 1.72, 0)], .115, 'col', n=14); turned(s, [(.14, 1.69), (.145, 1.73), (.10, 1.80), (.03, 1.84), (.04, 1.87), (0, 1.90)], 'gold', n=18)
    for k in range(5):
        a = k * 2.4; q = .055 + .012 * (k % 3); y = .34 + .27 * k; j = s.joint('Blob%d' % k, (0, y, 0)); s.move(j, 6.0 + .9 * k, None, k * 1.7, y=[-.10, 0, .12, .04], tall=[1, 1.25, .9, 1.1], ry=[0, 40, 0, -40]); ball(s, (math.sin(a) * .095, y, math.cos(a) * .095), (q, q * 1.15, q), 'blob', n=10, k=7, bone=j)
    lit(s, (0, 1.2, 0), 2.2, alpha=.38, colour='#90b8ff'); s.fx('halo', (0, .5, 0), size=1.4, alpha=.30, colour='#b088ff'); s.fx('bubbles', (0, 1.85, 0), n=4, spread=.08, rise=.5, colour='#a8d8ff')


@prop('Hall', solid=.8)
def MixingArm(s):
    """A mechanical barman, all elbow: it shakes, it tilts, it never spills."""
    SKYB.on(s); s.paint('mix', 'glow', C('#ff8ac8'), hot=C('#ffe8f8')); turned(s, [(.26, 0), (.27, .03), (.22, .08), (.20, .60), (.24, .66), (.24, .70)], 'darkt', n=18); [s.belt((0, y, 0), q, q, .03, .012, 'gold', n=18) for y, q in ((.10, .222), (.56, .202))]; s.stamp('star', (0, .36, .212), .18, '#c8d8ff', relief=.5); a = s.joint('Turn', (0, .70, 0)); s.move(a, 9.0, None, ry=[0, 0, 90, 95, 180, 90, 0, -20]); turned(s, [(.12, .69), (.13, .72), (.10, .78), (.07, .80)], 'gold', n=14, bone=a); b = s.joint('Low', (0, .80, 0), 'Turn'); s.move(b, 9.0, None, rx=[-6, 14, 6, 26, 10, -4, 12, 0]); s.tube([(0, .78, 0), (0, 1.22, 0)], [.045, .038], 'silver', n=9, bone=b); ball(s, (0, .80, 0), .070, 'gold', n=10, k=6, bone=b); c = s.joint('High', (0, 1.22, 0), 'Low'); s.move(c, 9.0, None, rx=[0, 16, -10, 34, 4, 10, -12, 6]); ball(s, (0, 1.22, 0), .060, 'gold', n=10, k=6, bone=c); s.tube([(0, 1.22, 0), (0, 1.40, .30)], [.036, .030], 'silver', n=9, bone=c); d = s.joint('Hand', (0, 1.40, .30), 'High'); s.move(d, .55, None, rx=[0, 9, 0, -9], y=[0, .012, 0, -.012]); ball(s, (0, 1.40, .30), .046, 'gold', n=9, k=6, bone=d); [s.tube([(q * .02, 1.40, .32), (q * .068, 1.39, .37), (q * .058, 1.38, .43)], .012, 'gold', n=5, bone=d) for q in (-1, 1)]; turned(s, [(.045, 0), (.062, .02), (.070, .18), (.055, .22), (.040, .25), (.036, .30), (.0, .31)], 'silver', (0, 1.26, .425), n=14, bone=d); s.belt((0, 1.44, .425), .069, .069, .018, .005, 'cloth2', n=14, bone=d)
    turned(s, [(.05, .70), (.052, .706), (.010, .72), (.010, .80), (.06, .86), (.075, .92), (.068, .92), (.05, .865)], 'glass', (.155, 0, .08), n=12); ball(s, (.155, .893, .08), (.066, .016, .066), 'mix', n=11, k=4); s.fx('bubbles', (.155, .92, .08), n=3, spread=.03, rise=.2, size=.035, colour='#ff9ad8'); s.fx('sparkle', (0, 1.5, .42), 'Hand', n=3, spread=.12, rise=.12); s.fx('notes', (0, 1.7, 0), n=1, near=2.4)
