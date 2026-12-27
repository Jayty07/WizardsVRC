"""The Library: owls, ink and rather too many books (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop

READ = Wear(wood='#7a4a2e', dark='#3c2620', cloth='#2f6a5a', cloth2='#e8a83a', trim='#f0dca8', metal='#e0ac48', motif='feather', motif_size=.16, motif_color='#7ac0a0', motif_turn=1, glow='#ffd890', accent='#b83a4a', leaf='#5a9a4a', paint='#f2e8d0')


@prop('Hall', n=2, sit=[(0, .04, 0, .49)], solid=.88)
def OwlChair(s, i):
    """A wing chair that's an owl. It doesn't mind being sat in; it minds folded corners."""
    READ.on(s); c = ('#a8703a', '#6a7a9a')[i]; s.paint('plume', 'velvet', C(c), motif='scallops', motif_size=.11, motif_color=dk(c, .72)); s.paint('chest', 'velvet', lt(c, .55), motif='scallops', motif_size=.10, motif_color=lt(c, .2)); s.paint('quillo', 'leaf', dk(c, .8), color2=lt(c, .15), veins=False); O = loop([(-.42, .30), (0, .28), (.42, .30), (.47, .72), (.44, 1.10), (.50, 1.36), (.24, 1.20), (0, 1.24), (-.24, 1.20), (-.50, 1.36), (-.44, 1.10), (-.47, .72)], 2); couch(s, .96, .86, .48, 1.3, O, 1, 'wing', 'plume', 'cloth2', 'darkt', 'gold', 'claw', -7, None, None, .68, .17, plump=.07)
    with s.at((0, 1.06, -.372), (-7, 0, 0), bone='Back'):
        [layers(s, oval(.150, .150, 18), [(-.010, -.03), (0, .02), (.030, .038)], 'chest', (q * .155, 0, .13), crease=70) for q in (-1, 1)]; eyes(s, (0, 0, .165), .31, .080, ('#f0a020', '#e8d040')[i], 'plume', look='Eye', parent='Back', every=4.4, sleepy=.25, name='OwlLid'); s.tube([(0, -.02, .14), (0, -.09, .215), (0, -.17, .16)], [.040, .034, .006], 'gold', n=7, crease=70); [s.tube([(q * .05, .10, .14), (q * .20, .17, .15), (q * .36, .26, .09)], [.030, .034, .008], 'quillo', n=6, crease=70, flat=(1, .6)) for q in (-1, 1)]
    for k, q in enumerate((-1, 1)):
        w = s.joint('Wing%d' % k, (q * .46, .80, -.10)); s.move(w, 6.2 + k, 1.0, rz=[0, q * 7, q * -2, q * 5, 0]); [blade(s, (q * .462, .84 - .05 * m, -.02 - .07 * m), (q * .52, .36 + .02 * m, .10 - .16 * m), .17, 'quillo', -.06, w, n=4) for m in range(4)]
    s.fx('feathers', (0, .9, 0), n=1, spread=.4, colour=c); s.fx('letters', (0, 1.2, .1), n=2, near=2.0)


@prop('Hall', n=3, sit=[(0, 0, 0, .47)], solid=.85)
def BookStool(s, i):
    """A stool of enormous books with a cushion on top; a bookmark that waves for attention."""
    READ.on(s); r = np.random.default_rng(i + 3); y = 0.0; hs = ((.13, .10, .16), (.17, .12, .10), (.10, .16, .13))[i]
    for k, h in enumerate(hs):
        a = r.uniform(-16, 16); w, d = r.uniform(.40, .47), r.uniform(.46, .52); m = 'b%d' % ((i * 3 + k * 2) % 8); j = s.joint('Book%d' % k, (0, y, 0)); s.move(j, 6.0, 1.3, k * .15, ry=[0, 5, -4, 3, 0])
        with s.at((0, y, 0), (0, a, 0), bone=j):
            block(s, (0, .012, 0), (w, .024, d), m, .006); block(s, (0, h - .012, 0), (w, .024, d), m, .006); block(s, (.012, h / 2, 0), (w * .92, h - .044, d * .94), 'blank', 0); s.rings([[(-w / 2 + .012 - .030 * math.sin(b), h / 2 - h / 2 * math.cos(b), z) for b in np.linspace(0, math.pi, 7)] for z in (-d / 2, -d / 4, d / 4, d / 2)], m, closed=False, cap0=False, cap1=False, orient=False, crease=80); [s.rings([[(-w / 2 + .010 - .036 * math.sin(b), h / 2 - h * .52 * math.cos(b), z + e) for b in np.linspace(.2, math.pi - .2, 6)] for e in (-.012, .012)], 'gold', closed=False, cap0=False, cap1=False, orient=False, crease=80) for z in (-d * .3, d * .3)]
            if k == 1:
                t = s.joint('Mark', (.06, h * .5, d * .47), 'Book1'); s.move(t, 2.2, None, rx=[0, 10, 0, -4], rz=[6, 0, -6, 0]); s.tube([(.06, h * .5, d * .44), (.06, h * .45, d * .53), (.06, h * .45 - .10, d * .55)], [.014, .014, .012], 'accent', n=4, flat=(1, .3), bone=t); s.tube([(.06, h * .45 - .09, d * .55), (.06, h * .45 - .16, d * .55)], [.010, .022], 'trim', n=6, bone=t)
        y += h
    cushion(s, (0, y + .035, 0), (.42, .10, .42), 'cloth', power=3.2, pipe='pipe', button='gold'); s.fx('letters', (0, .3, .28), n=2, near=1.8, spread=.2)


@prop('Hall', solid=.5)
def QuillLamp(s):
    """A lamp that's a quill in an inkwell: it writes on the air, and the writing is the light."""
    READ.on(s); s.paint('quill_', 'leaf', C('#f4f0ff'), color2=C('#a8b8f0'), veins=True); s.paint('inkg', 'glow', C('#7ab0ff'), hot=C('#e8f4ff'), cool=C('#3a5ad0'), glow=.6); turned(s, [(.20, 0), (.24, .03), (.26, .14), (.22, .26), (.10, .32), (.08, .34), (.08, .40), (.115, .42), (.115, .45), (.075, .45)], 'glass', n=18); s.belt((0, .13, 0), .262, .262, .05, .010, 'gold', n=18); ball(s, (0, .44, 0), (.070, .014, .070), 'inkg', n=11, k=4); j = s.joint('Quill', (0, .42, 0)); s.move(j, 3.2, None, rz=[-6, 4, -4, 6], rx=[3, -3, 4, -2]); P = bend([(0, .30, 0), (.04, .9, 0), (.0, 1.45, 0), (-.14, 1.95, 0)], 14); s.tube(P, [(0, .016), (1, .005)], 'trim', n=6, bone=j)
    A = [np.array(p) for p in P[4:]]; n = len(A) - 1
    for q in (-1, 1):                               # the vane: broad, a little cupped, split here and there
        W = [.19 * math.sin(math.pi * min(1, .10 + .88 * k / n)) ** .75 * (.72 if k in ((5, 8) if q > 0 else (3, 7)) else 1) for k in range(n + 1)]; V = [v for k in range(n + 1) for v in (A[k], A[k] + [q * W[k] * .55, .05, .035], A[k] + [q * W[k], .11, .02])]; F = [(3 * k + c, 3 * k + c + 1, 3 * k + c + 4, 3 * k + c + 3) for k in range(n) for c in (0, 1)]; S = [[(c / 2, k / n), ((c + 1) / 2, k / n), ((c + 1) / 2, (k + 1) / n), (c / 2, (k + 1) / n)] for k in range(n) for c in (0, 1)]; s.mesh(np.array(V), F + [f[::-1] for f in F], 'quill_', st=S + [g[::-1] for g in S], bone=j, orient=False, crease=80)
    lit(s, (0, 1.65, 0), 2.0, alpha=.40, colour='#c8d8ff'); s.fx('halo', (0, .42, 0), size=.6, alpha=.4, colour='#7ab0ff'); s.fx('letters', (-.1, 1.7, .1), 'Quill', n=6, spread=.30, rise=.5, colour='#a8d0ff'); s.fx('drips', (0, .44, .08), n=1, rise=.3, spread=.02, colour='#3a5ad0')


@prop('Hall', solid=.9)
def CardCatalogue(s):
    """A card catalogue looking something up in itself."""
    READ.on(s); w, h, d = 1.02, 1.22, .46; block(s, (0, h / 2 + .06, -.02), (w, h - .10, d - .04), 'plank', .012); block(s, (0, h + .02, 0), (w + .08, .05, d + .08), 'darkx', .014); block(s, (0, .07, 0), (w + .06, .10, d + .04), 'darkx', .014); [ball(s, (x * w * .46, .020, z * d * .40), (.042, .022, .042), 'gold', n=9, k=5) for x in (-1, 1) for z in (-1, 1)]; nx, ny = 4, 5; dw, dh = (w - .08) / nx, (h - .20) / ny; r = np.random.default_rng(6); out = {(1, 3): 3.4, (3, 1): 5.1, (0, 2): 4.3, (2, 4): 6.2}
    for a in range(nx):
        for b in range(ny):
            x, y = -w / 2 + .04 + dw * (a + .5), .15 + dh * (b + .5); j = None; z = d / 2 - .046
            if (a, b) in out:
                j = s.joint('Drawer%d%d' % (a, b), (x, y, z)); e = out[(a, b)]; s.move(j, e, e * .5, a, z=[0, .20, .16, .21, .02, 0]); block(s, (x, y - dh * .30, z - .15), (dw - .05, .02, .32), 'palex', 0, bone=j); [block(s, (x + q * (dw / 2 - .025), y - dh * .06, z - .15), (.012, dh * .52, .32), 'palex', 0, bone=j) for q in (-1, 1)]; [block(s, (x, y - .01, z - .05 - .045 * k), (dw - .07, dh * .50, .010), 'blank', 0, (r.uniform(-8, 8), 0, 0), bone=j) for k in range(5)]
            block(s, (x, y, z + .02), (dw - .022, dh - .022, .035), 'woodx', .008, bone=j); block(s, (x, y + .018, z + .040), (.085, .042, .008), 'gold', .002, bone=j); block(s, (x, y + .018, z + .043), (.070, .030, .006), 'blank', 0, bone=j); ball(s, (x, y - .030, z + .046), .013, 'gold', n=7, k=4, bone=j)
    books(s, (-.28, h + .045, .0), 3, 9); L = np.array([.26, h + .045, 0]); turned(s, [(.070, 0), (.075, .012), (.02, .03), (.016, .20)], 'gold', L, n=12); s.rings([s.ring(L + [0, y, 0], a, b, 14) for y, a, b in ((.19, .125, .070), (.235, .120, .062), (.262, .085, .035))], 'cloth', crease=60); ball(s, L + [0, .186, 0], (.11, .012, .058), 'glow', n=11, k=3); s.fx('halo', L + [0, .13, .08], size=.9, alpha=.40, colour='Glow'); s.fx('pages', (0, h + .3, .1), n=5, spread=.55, rise=.3, size=.09); s.fx('letters', (0, .8, .3), n=3, spread=.4)


@prop('Hall', solid=.85)
def BookCart(s):
    """A trolley of returns that can't wait to be off."""
    READ.on(s); w, d = .92, .44; j = s.joint('Roll', (0, 0, 0)); s.move(j, 5.0, 2.0, x=[0, .06, .02, .08, .03, 0], rz=[0, -.8, .8, -.6, .5, 0])
    with s.at((0, 0, 0), bone=j):
        [block(s, (x * (w / 2 - .015), .52, 0), (.035, .84, d), 'planky', .012) for x in (-1, 1)]; [block(s, (0, y, 0), (w - .04, .03, d - .02), 'woodx', .006, (t, 0, 0)) for y, t in ((.16, 0), (.54, 0))]; [cane(s, [(x * w / 2, .84, -.14), (x * (w / 2 + .10), .92, 0), (x * w / 2, .84, .14)], .014, 'gold', 7, 6) for x in (-1, 1)]; bookrow(s, -w * .44, w * .44, .176, .19, .22, .34, 31); bookrow(s, -w * .44, w * .20, .556, .19, .22, .36, 34); books(s, (.30, .556, .02), 4, 3, .17, .24); s.stamp('eye', (w / 2 + .003, .62, .0), .12, '#ffe08a', (1, 0, 0), relief=.4)
    for x in (-1, 1):
        for z in (-1, 1):
            k = s.joint('Wheel%d%d' % (x > 0, z > 0), (x * (w / 2 - .05), .065, z * (d / 2 - .03)), 'Roll'); s.move(k, 5.0, 2.0, rz=[0, -53, -18, -70, -26, 0]); s.ringtube((x * (w / 2 - .05), .065, z * (d / 2 - .03)), .052, .013, 'iron', n=14, k=5, crease=80, bone=k); [s.tube([(x * (w / 2 - .05) + math.cos(a) * .052, .065 + math.sin(a) * .052, z * (d / 2 - .03)), (x * (w / 2 - .05) - math.cos(a) * .052, .065 - math.sin(a) * .052, z * (d / 2 - .03))], .007, 'gold', n=4, bone=k) for a in (0, 1.05, 2.1)]; s.tube([(x * (w / 2 - .05), .14, z * (d / 2 - .03)), (x * (w / 2 - .05), .066, z * (d / 2 - .03))], .014, 'gold', n=6, bone=j)
    s.fx('pages', (0, 1.0, 0), n=3, spread=.5, rise=.2, size=.11); s.fx('dust', (0, .6, .2), n=4)


@prop('Hall', solid=.8)
def Bookworm(s):
    """A bookworm of the old school, in half-moon glasses, coming up out of what he's had for lunch."""
    READ.on(s); fur(s, 'worm', '#a8d06a', freq=12.); s.paint('bellyw', 'velvet', C('#f4f0b8'), motif='bands', motif_size=.07, motif_color='#d8dc8a', motif_w=.4); books(s, (0, 0, 0), 4, 21, .46, .52, 30); H = 0.0; r = np.random.default_rng(21); H = sum(0 for _ in ()) ; y = .16; j0 = s.joint('Body', (0, .10, 0)); s.move(j0, 4.2, None, rz=[0, 6, 0, -6], tall=[1, 1.03, 1, .98]); P = bend([(.02, .06, .02), (-.05, .34, -.02), (.06, .56, .0), (.02, .74, .05)], 8); s.tube(P, [(0, .115), (.6, .100), (1, .088)], 'worm', n=12, crease=80, bone=j0); [s.belt(P[k], q, q, .022, .006, 'bellyw', n=12, bone=j0) for k, q in ((3, .112), (5, .104), (6, .100))]; h = s.joint('Head', (.02, .74, .05), 'Body'); s.look(h, 4.6, 55, 16); s.move(h, 5.6, None, rx=[10, 4, 12, 6], ry=[-8, 8, -8, 8])
    with s.at((.02, .85, .08), bone=h):
        ball(s, (0, 0, 0), (.135, .130, .130), 'worm', n=15, k=9); eyes(s, (0, .030, .105), .115, .036, '#6a4a2a', 'worm', parent='Head', every=3.6, sleepy=.3); [s.ringtube((q * .058, .024, .142), .046, .007, 'gold', n=14, k=4, crease=80) for q in (-1, 1)]; s.tube([(-.014, .030, .144), (.014, .030, .144)], .006, 'gold', n=4); [s.tube([(q * .103, .030, .140), (q * .132, .040, .02)], .005, 'gold', n=4) for q in (-1, 1)]; ball(s, (0, -.014, .132), (.028, .022, .022), 'bellyw', n=8, k=5); s.tube(bend([(-.040, -.055, .104), (0, -.072, .106), (.040, -.055, .104)], 4), .006, 'nose', n=4); layers(s, sized([(-1, 0), (1, 0), (1, .1), (-1, .1)], .13), [(0, -.13), (0, .13)], 'ink', (0, .118, -.01)); ball(s, (0, .115, -.01), (.09, .03, .09), 'ink', n=10, k=5); tassel(s, (.12, .125, .10), .10, 'cloth2', 'Tas', 'Head')
    b = s.joint('Read', (.02, .52, .10), 'Body'); s.move(b, 6.0, None, rx=[0, 4, 0, 2])
    with s.at((.03, .52, .235), (-34, 0, 0), bone=b):
        [ball(s, (q * .162, -.05, .032), (.030, .026, .034), 'worm', n=9, k=6) for q in (-1, 1)]; [block(s, (q * .085, 0, .021), (.18, .22, .018), 'b0', .003, (0, q * -14, 0)) for q in (-1, 1)]; [block(s, (q * .078, 0, .034), (.158, .20, .020), 'page', .002, (0, q * -14, 0)) for q in (-1, 1)]; p = s.joint('Page', (0, 0, .024), 'Read'); s.move(p, 4.0, 1.0, ry=[0, 0, -80, -156, -156, 0]); s.mesh([(0, -.095, .024), (.148, -.095, .070), (.148, .095, .070), (0, .095, .024)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'page', orient=False, bone=p)
    for q in (-1, 1):
        s.tube(bend([(.045 + q * .065, .58, .04), (.03 + q * .19, .50, .16), (.03 + q * .160, .492, .275)], 5), [.030, .022, .020, .020, .024, .026], 'worm', n=7, bone=b, crease=80)
    s.fx('crumbs', (.02, .78, .18), n=3, spread=.05, rise=.05, size=.03, colour='#fff4d8'); s.fx('zzz', (.02, 1.0, .1), n=1, near=-4., size=.08)


@prop('Hall', solid=.8)
def AtlasStand(s):
    """An atlas on an eagle's claw: a little ship sails out of the page and back into harbour."""
    READ.on(s); s.paint('sea', 'paper', C('#8fc8d8')); [leg(s, (math.sin(a) * .04, .30, math.cos(a) * .04), (math.sin(a) * .30, 0, math.cos(a) * .30), .030, style='claw', mat='woodt') for a in np.linspace(0, TAU, 4)[:-1] + .5]; turned(s, [(.045, .24), (.065, .30), (.040, .38), (.055, .55), (.036, .72), (.07, .82), (.10, .90), (.10, .935)], 'woodt', n=12)
    with s.at((0, .93, 0), (22, 0, 0)):
        block(s, (0, 0, 0), (.80, .035, .56), 'darkx', .012); block(s, (0, .022, .27), (.80, .05, .03), 'gold', .006)
        for q in (-1, 1):
            s.rings([[(q * .37 * u, .022 + .055 * math.sin(math.pi * min(1, u * .85 + .15)) ** .7, z) for u in np.linspace(0, 1, 7)] for z in (-.22, .22)], 'sea', closed=False, cap0=False, cap1=False, orient=False, crease=80); block(s, (q * .19, .030, 0), (.37, .035, .44), 'blank', .002)

        def land(T, names):
            m = T.mat == names.index('sea'); q = P_.noise(T.P[m], 9., 5); T.rgb[m] = P_.ramp(np.where((q > .54)[:, None], np.where((q > .62)[:, None], C('#c8a860'), C('#7ab060')), C('#8fc8d8')), np.where(np.abs(q - .54) < .02, -.35, .05))
        s.decal(land); j = s.joint('Ship', (0, .050, 0)); s.move(j, 7., None, x=[-.14, -.06, .06, .16, .10, -.02], ry=[0, 10, -8, 180, 170, 190], rz=[4, -4, 4, -4, 3, -3])
        with s.at((0, .050, 0), bone=j):
            s.loft([((x, .018 + .010 * abs(x) * 20, 0), .001 + w, .022) for x, w in ()] or [((0, 0, 0), .058, .020), ((0, .022, 0), .078, .030), ((0, .034, 0), .085, .032)], 'woodx', n=10); s.tube([(0, .02, 0), (0, .17, 0)], .004, 'darky', n=4); s.mesh([(.0, .05, 0), (.060, .055, .012), (.040, .135, .010), (0, .155, 0)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'white', orient=False); s.mesh([(0, .155, 0), (-.030, .165, 0), (0, .175, 0)], [(0, 1, 2), (2, 1, 0)], 'red', orient=False)
    s.fx('sparkle', (0, 1.06, .02), n=3, spread=.28, rise=.05, size=.06, colour='#d8f4ff'); s.fx('runes', (0, 1.15, 0), n=4, spread=.35, size=.06)


@prop('Hall', solid=.6)
def ScrollBin(s):
    """A bin of maps and scrolls; one of them peers over the edge like a periscope."""
    READ.on(s); s.lathe([(.19, 0), (.20, .02), (.225, .42), (.235, .44), (.215, .44), (.195, .06), (0, .05)], 'wicker', n=18, crease=60); [s.belt((0, y, 0), q, q, .03, .010, 'leather', n=18) for y, q in ((.06, .203), (.38, .224))]; r = np.random.default_rng(8)
    for k in range(9):
        a = k * 2.4; q = .13 * math.sqrt((k + .4) / 9); t = np.array([math.sin(a), 0, math.cos(a)]); L = r.uniform(.60, .86); lo, hi = t * q * .7 + [0, .06, 0], t * (q * 1.5 + .03) + [0, L, 0]; j = None
        if k in (0, 4, 7):
            j = s.joint('Scroll%d' % k, lo); s.move(j, 4.6 + k * .4, 1.6, k, y=[0, .13, .10, .12, .02, 0], ry=[0, 30, -40, 20, 0, 0])
        s.tube([lo, hi], .030, 'blank', n=9, crease=60, bone=j); s.belt((lo + hi) / 2 + (hi - lo) * .28, .034, .034, .03, .003, ('accent', 'cloth2', 'cloth')[k % 3], n=9, bone=j); ball(s, hi, (.018, .012, .018), 'darkx', n=7, k=4, bone=j)
    s.lathe([(.206, .37), (0, .375)], 'straw', n=18, cap0=False); s.fx('dust', (0, .8, 0), n=4, spread=.2); s.fx('letters', (0, .85, 0), n=2, near=2.0)


@prop('Hall')
def InkRug(s):
    """A rug with a splash of ink down the middle that nobody will own to; it's shaped like an octopus today."""
    READ.on(s); O = [(-1.7, -1.05), (1.7, -1.05), (1.7, 1.05), (-1.7, 1.05)]; arms = [np.array(bend([(0, .05, 0), (math.cos(a) * .42, math.sin(a) * .30 + .05, 0), (math.cos(a + .35) * .78, math.sin(a + .35) * .56, 0), (math.cos(a + .1) * .98, math.sin(a + .1) * .70, 0)], 14))[:, :2] for a in np.linspace(.2, TAU + .2, 9)[:-1]]

    def field(x, z):
        d = np.hypot(x / .42, (z - .02) / .34); ink = d < 1
        for A in arms:
            q = np.hypot(x[:, None] - A[:, 0], z[:, None] - A[:, 1]); ink |= (q < .11 - .08 * np.linspace(0, 1, len(A))).any(1)
        c = np.where(((np.floor(x / .34) + np.floor(z / .34)) % 2 == 0)[:, None], C('#2f6a5a'), C('#357565')); vine = np.abs(np.abs(z) - .74 - .06 * np.sin(x * 9)) < .018; c = np.where(vine[:, None], C('#e0ac48'), c); return np.where(ink[:, None], C('#232a5a'), c)
    rug(s, O, [(.06, '#e8d8a0'), (.06, '#8a2f3a'), (.02, '#e8d8a0')], field, fringe='trim', marks=[('eye', -.15, .0, .20, '#fff4dc'), ('eye', .15, .0, .20, '#fff4dc')]); s.fx('bubbles', (0, .04, 0), n=3, near=2.4, spread=.7, rise=.5, colour='#8fa0ff')
