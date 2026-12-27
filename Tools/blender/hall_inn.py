"""The Fallen Star Inn's own things (family Hall): kept by bears, so everything is oak, honey and patchwork, and most of it is asleep."""
import math

import numpy as np

import fine as f
from fine import *
from props import prop

INN = Wear(wood='#8c5428', dark='#4c2b1a', cloth='#b23a3a', cloth2='#eab04a', trim='#f2d58a', metal='#ffc040', motif='tartan', motif_size=.17, motif_color='#7a2030', motif2='#f2d58a', glow='#ffb838', accent='#3a7a5a', leaf='#6aa84a')


def bear(s, fur_='#8a5530'):
    INN.on(s); fur(s, 'bear', fur_); fur(s, 'muzzle', lt(fur_, .52)); s.paint('patch', 'velvet', C('#c8503a'), motif='quilt', motif_size=.115, patches=('#c8503a', '#e8b04a', '#3a7a6a', '#4a5a9a', '#e8dcc0', '#8a3a5a')); s.paint('honey', 'glow', C('#ffb020'), hot=C('#ffe890'), glow=.8)


@prop('Hall', n=2)
def InnBearChair(s, i):
    """An armchair that is a bear: you sit in its lap. It snores till you come near, then looks up, twitches its ears and hugs."""
    bear(s, ('#8a5530', '#b08a62')[i]); s.rings([s.ring((0, y, 0), w * .50, w * .43, 22, power=3.2) for y, w in ((.0, .80), (.05, .92), (.12, .99), (.22, 1.02), (.36, .99), (.42, .90), (.44, .6))], 'bear', crease=80); pillow(s, (0, .49, .05), (.66, .17, .64), 'patch' if i == 0 else 'cloth', pipe='pipe')
    body = s.joint('Body', (0, .40, -.30)); breathe(s, body, 4.4, .035)
    with s.at(bone=body):
        pad(s, loop([(-.44, .30), (0, .28), (.44, .30), (.50, .62), (.46, .96), (.30, 1.12), (0, 1.17), (-.30, 1.12), (-.46, .96), (-.50, .62)], 3), .26, 'bear', c=(0, 0, -.30), rot=(-9, 0, 0), plump=.075); pad(s, sized(oval(.26, .34, 18), 1, c=(0, .74)), .05, 'muzzle', c=(0, 0, -.115), rot=(-9, 0, 0), plump=.03, r=.045)
    head = s.joint('Head', (0, 1.12, -.36), 'Body'); s.look(head, 5.5, 32, 14); s.move(head, 8.8, None, rx=[10, 13, 10, 12], rz=[4, 5, 4, 3])
    with s.at((0, 1.30, -.34), bone=head):
        ball(s, (0, 0, 0), (.285, .245, .235), 'bear', n=18, k=10); snout(s, (0, -.065, .195), .125, 'muzzle'); s.tube([(0, -.055, .292), (0, -.112, .284)], .007, 'nose', n=4); [s.tube([(0, -.110, .284), (q * .042, -.128, .262), (q * .072, -.112, .238)], .007, 'nose', n=4) for q in (-1, 1)]; eyes(s, (0, .045, .195), .20, .044, '#6a3a1a', 'bear', parent='Head', every=6.0, sleepy=.82)
        for q in (-1, 1):
            e = s.joint('Ear%d' % (q > 0), (q * .19, .17, 0), 'Head'); s.move(e, 5.2 + q, .5, rz=[0, q * -16, q * 6, q * -10, 0])
            with s.at((q * .205, .215, -.01), (0, q * 14, -q * 24), bone=e):
                ball(s, (0, 0, 0), (.088, .092, .042), 'bear', n=12, k=6); ball(s, (0, -.005, .026), (.054, .056, .026), 'muzzle', n=10, k=5)
    for q in (-1, 1):
        a = s.joint('Arm%d' % (q > 0), (q * .44, .92, -.26), 'Body'); s.move(a, 3.2, None, near=2.6, ry=[q * -8, q * -13, q * -9, q * -12], rz=[0, q * 2, 0, q * -1])
        with s.at(bone=a):
            s.tube(bend([(q * .42, .95, -.28), (q * .555, .82, -.06), (q * .555, .66, .20), (q * .485, .60, .40)], 8), [(0, .115), (.35, .118), (.75, .100), (1, .108)], 'bear', n=12, crease=80); ball(s, (q * .475, .60, .43), (.105, .100, .095), 'bear', n=12, k=7); ball(s, (q * .475, .585, .497), (.050, .044, .030), 'nose', n=9, k=5); [ball(s, (q * .475 + d, .655 - abs(d) * .35, .500), (.018, .020, .018), 'nose', n=6, k=4) for d in (-.052, 0, .052)]
        t = s.joint('Foot%d' % (q > 0), (q * .30, .10, .36)); s.move(t, 5.6 + q * .7, 1.4, rz=[0, q * -9, q * 7, q * -6, 0], rx=[0, -6, 0, -4, 0])
        with s.at((q * .30, .145, .455), (-14, q * 12, 0), bone=t):
            ball(s, (0, 0, 0), (.125, .150, .105), 'bear', n=14, k=8); ball(s, (0, -.025, .080), (.070, .062, .035), 'nose', n=10, k=5); [ball(s, (d, .068 - abs(d) * .3, .082), (.022, .025, .022), 'nose', n=7, k=4) for d in (-.062, 0, .062)]
    s.fx('zzz', (.20, 1.52, -.10), 'Head', near=-3.6); s.fx('hearts', (0, 1.40, .05), 'Head', near=2.4, n=2)


@prop('Hall', n=2)
def InnChair(s, i):
    """A dining chair with honeycomb in its back, and somebody still at work in it."""
    bear(s); legs(s, .40, .38, .44, .024, style='turned', mat='woodt', foot_mat=None); board(s, loop([(-.235, -.21), (.235, -.21), (.255, .05), (.225, .235), (0, .262), (-.225, .235), (-.255, .05)], 2), .045, 'woodx', (0, .455, 0), (90, 0, 0), .012); pillow(s, (0, .505, .01), (.42, .075, .40), ('cloth', 'cloth2')[i], pipe='pipe', button='gold'); [s.tube([(-.20, y, z), (.20, y, z)], .012, 'woodt', n=6) for y, z in ((.17, .20), (.13, -.19))]; [s.tube([(x, .15, -.19), (x, .15, .20)], .012, 'woodt', n=6) for x in (-.205, .205)]
    for q in (-1, 1):
        cane(s, [(q * .205, .44, -.20), (q * .215, .70, -.225), (q * .215, .98, -.275)], [(0, .021), (.5, .018), (1, .021)], 'woodt', 6); ball(s, (q * .215, 1.005, -.28), (.027, .030, .027), 'gold', n=9, k=6)
    with s.at((0, .76, -.236), (-10, 0, 0)):
        H = [(math.cos(math.radians(60 * k + 30)), math.sin(math.radians(60 * k + 30))) for k in range(6)]
        for n, (x, y) in enumerate(((-.062, .108), (.062, .108), (-.124, 0), (0, 0), (.124, 0), (-.062, -.108), (.062, -.108))):
            p = [(a * .066, b * .066, 0) for a, b in H]; s.rings([[(x + a * r, y + b * r, z) for a, b in H] for r, z in ((.066, -.012), (.072, 0), (.066, .012), (.050, .012), (.050, -.012), (.066, -.012))], 'woodt', cap0=False, cap1=False, crease=30)
            if n in ((1, 2, 5), (0, 4, 6))[i]:
                s.mesh([(x + a * .052, y + b * .052, 0) for a, b in H], [(0, 1, 2, 3, 4, 5), (5, 4, 3, 2, 1, 0)], 'honey', orient=False)
        cane(s, [(-.215, .165, .0), (0, .262, .0), (.215, .165, .0)], .022, 'woodt', 8); b = s.joint('Bee', (.062, .150, -.004)); s.move(b, 2.2, None, ry=[14, -20, 10, -12], rx=[-8, 10, -4, 12], rz=[6, -8, 10, -4]); s.tube([(.062, .175, 0), (.066, .150, .030), (.030, .120, .045), (.0, .10, .036)], .0035, 'brass', n=4, bone=b)
        with s.at((0, .10, .04), (0, 0, 0), bone=b):
            s.paint('beeb', 'glaze', C('#ffc020'), motif='bands', motif_size=.016, motif_color='#2a1a18', motif_w=.5); ball(s, (0, 0, 0), (.017, .024, .017), 'beeb', n=8, k=6); ball(s, (0, .024, .006), .012, 'ink', n=6, k=4)
        for q in (-1, 1):
            w = s.joint('Wing%d' % (q > 0), (q * .008, .110, .040), 'Bee'); s.move(w, .16, None, ry=[0, q * 60])
            with s.at(bone=w):
                blade(s, (q * .006, .108, .040), (q * .050, .135, .034), .024, 'white', 0, n=2)
        for q in (-1, 1):                       # (the comb's let into the frame)
            s.tube([(q * .19, .0, 0), (q * .225, .0, .002)], .014, 'woodt', n=6); s.tube([(q * .062, -.18, 0), (q * .062, -.262, -.0)], .014, 'woodt', n=6)
        s.tube([(-.215, -.262, -.0), (.215, -.262, -.0)], .016, 'woodt', n=6)


@prop('Hall', n=2)
def InnTable(s, i):
    """A round table sawn from one great tree, on a stump with bear's feet."""
    bear(s); r = (.66, .50)[i]
    s.paint('rings', 'oak', C('#c08a50'), grain='x')

    def grow(T, names):
        m = (T.mat == names.index('rings')) & (T.N[:, 1] > .7)
        if m.any():
            from psxkit import paint
            q = np.hypot(T.P[m, 0] - .05, T.P[m, 2] + .03) + .012 * paint.noise(T.P[m], 5., 3); k = np.abs((q * 21) % 1 - .5); a = np.arctan2(T.P[m, 2], T.P[m, 0]); crack = (np.abs(((a * 1.3 + .3) % math.tau) - 3.0) < .012 / np.maximum(q, .05)) & (q > .15); T.rgb[m] = np.clip(T.rgb[m] * np.where(crack, .4, np.where(k < .12, .74, 1.03))[:, None], 0, 1)
    s.decal(grow)
    n = 26; w = [1 + .030 * math.sin(3 * TAU * k / n + 1) + .022 * math.sin(7 * TAU * k / n) for k in range(n)]; O = lambda q, y: [(math.cos(TAU * k / n) * r * q * w[k], y, math.sin(TAU * k / n) * r * q * w[k]) for k in range(n)]; s.rings([O(.90, .66), O(1.0, .675), O(1.015, .715), O(.985, .738), O(.94, .742)], ['darkt', 'darkt', 'darkt', 'rings'], cap0='darkx', cap1='rings', crease=55)
    s.rings([s.ring((0, y, 0), q * r, q * r, 12) for y, q in ((.10, .30), (.16, .27), (.34, .185), (.52, .20), (.62, .33), (.665, .46))], 'darkt', cap0=False, crease=70)
    for k in range(4):
        a = k * TAU / 4 + .4; d = np.array([math.sin(a), 0, math.cos(a)]); s.tube(bend([d * r * .16 + [0, .20, 0], d * r * .40 + [0, .15, 0], d * r * .60 + [0, .03, 0], d * r * .60 + [0, .0, 0]], 6), [(0, r * .13), (.6, r * .095), (1, r * .08)], 'darkt', n=8, crease=80); j = s.joint('Paw%d' % k, d * r * .50 + [0, .02, 0]); s.move(j, 7.5, .8, k * .22, rx=[0, -16 * math.cos(a), 0, -16 * math.cos(a), 0], rz=[0, 16 * math.sin(a), 0, 16 * math.sin(a), 0])
        with s.at(d * r * .66, (0, math.degrees(a), 0), bone=j):
            ball(s, (0, .052, 0), (r * .135, .055, r * .17), 'bear', n=12, k=6); [ball(s, (q * r * .075, .034, r * .150), (.024, .030, .030), 'muzzle', n=7, k=4) for q in (-1, 0, 1)]
    s.fx('paws', (0, .02, 0), spread=r * 1.1, near=2.4, n=3)


@prop('Hall')
def InnHoneyLamp(s):
    """A lamp post grown from a branch: a jar of glowing honey hangs in its crook, and the bees come for it."""
    bear(s); [s.tube(bend([(0, .16, 0), (math.sin(a) * .15, .07, math.cos(a) * .15), (math.sin(a) * .29, .012, math.cos(a) * .29)], 5), [(0, .045), (.6, .030), (1, .010)], 'darkt', n=7, crease=80) for a in (.3, 1.6, 2.9, 4.4, 5.4)]; cane(s, [(0, .05, 0), (.045, .55, .02), (-.045, 1.05, -.01), (.03, 1.50, .01), (.10, 1.80, .0), (.32, 1.90, .0), (.42, 1.76, .0)], [(0, .052), (.4, .036), (.8, .028), (1, .018)], 'darkt', 18, 9); cane(s, [(-.04, 1.02, 0), (-.17, 1.16, .03), (-.21, 1.30, .02)], [(0, .024), (1, .007)], 'darkt', 5, 6)
    [blade(s, a, b, .10, 'leaf', .25) for a, b in (((-.21, 1.30, .02), (-.30, 1.42, .08)), ((-.19, 1.24, .02), (-.33, 1.26, -.04)), ((.05, 1.62, .01), (-.04, 1.76, .10)), ((.20, 1.87, 0), (.24, 2.03, .06)))]
    j = s.joint('Jar', (.42, 1.76, 0)); s.move(j, 4.6, None, rz=[0, 7, 0, -7], rx=[4, 0, -4, 0]); chain(s, (.42, 1.76, 0), (.42, 1.585, 0), 'brass', .006, .036)
    with s.at((.42, 1.30, 0), bone=j):
        s.ringtube((0, .285, 0), .030, .007, 'brass', n=10, k=4); turned(s, [(.02, .262), (.085, .258), (.098, .236), (.098, .212), (.088, .206)][::-1], 'cloth', n=14); s.belt((0, .212, 0), .088, .088, .020, .006, 'rope', n=14); turned(s, [(0, -.055), (.070, -.045), (.108, -.005), (.122, .06), (.118, .13), (.095, .18), (.078, .205)], 'honey', n=14, crease=80); s.stamp('heart', (0, .06, .12), .085, '#c86a10', deep=.03, relief=.2); [s.tube([(math.sin(a) * .095, .186, math.cos(a) * .095), (math.sin(a) * .128, .12, math.cos(a) * .128), (math.sin(a) * .131, .07 - d, math.cos(a) * .131)], [.016, .017, .020], 'honey', n=6, crease=80) for a, d in ((.8, 0), (2.4, .05), (4.0, .02), (5.3, .07))]
        s.fx('halo', (0, .07, 0), size=1.5, colour='Glow', alpha=.42); s.fx('drips', (.03, -.06, 0), colour='#ffb020', size=.045, rise=1.1, spread=.02, life=2.2, n=1); s.fx('bees', (0, .08, 0), spread=.26, rise=.16)


@prop('Hall', n=2)
def InnCushion(s, i):
    """A six-sided cushion off a honeycomb. It breathes; it gives when it's sat on."""
    bear(s); s.paint('comb', 'velvet', C(('#f0a828', '#c8503a')[i]), motif='diamonds', motif_size=.13, motif_color=(C('#e08a18'), C('#a83a30'))[i]); j = s.joint('Puff', (0, .0, 0)); breathe(s, j, 5.2, .09); s.press(j, .8, .38); O = [(math.cos(math.radians(60 * k + 30)) * .34, math.sin(math.radians(60 * k + 30)) * .34) for k in range(6)]; O = [tuple(np.array(O[k]) * (1 - t) + np.array(O[(k + 1) % 6]) * t) for k in range(6) for t in (0, .33, .67)]
    with s.at((0, .078, 0), (-90, 0, 0), bone=j):
        layers(s, O, [(.13, -.078), (.04, -.060), (0, -.012), (0, .012), (.04, .062), (.13, .085)], 'comb', crown=.018, sink=-.004, crease=85); e = [(x, y, 0) for x, y in O]; s.tube(e + e[:2], .014, 'pipe', n=5, cap0=False, cap1=False, crease=80); ball(s, (0, 0, .098), (.024, .024, .012), 'gold', n=9, k=4)
        for k in range(6):
            ball(s, (O[k * 3][0], O[k * 3][1], 0), .026, 'trim', n=7, k=5)
    s.fx('zzz', (.1, .22, 0), 'Puff', size=.07, near=-3.0, n=2)


@prop('Hall', ground='foot')
def InnRug(s):
    """A braided rug, round and round, with a bear asleep in the middle of it."""
    bear(s); cols = ('#7a2f30', '#e2b050', '#35705a', '#ead9b0', '#8a4a2c', '#b8483a'); n = 40; R = 1.7
    for k in range(6):
        s.paint('br%d' % k, 'rope', C(cols[k]), turns=.1)
    s.paint('braid', 'knit', C(cols[0]), stitch=.05, row=.05)

    def braid(T, names):
        from psxkit import paint
        m = T.mat == names.index('braid'); q = np.hypot(T.P[m, 0], T.P[m, 2]); a = np.arctan2(T.P[m, 2], T.P[m, 0]); k = np.floor(q / .085).astype(int); c = np.array([C(x) for x in cols])[k % 6]; g = (q / .085) % 1; v = (a * np.maximum(k, 1) * 1.55 + (g - .5) * 1.1 * (1 - 2 * (k % 2))) % 1; x = np.where(g < .10, -.5, 0) + np.where(v < .16, -.32, .10 * np.sin(v * math.pi)); T.rgb[m] = paint.ramp(c, x + paint.light(T.take(m), .1, 7., .1, .0, .7))
    s.decal(braid); s.rings([s.ring((0, y, 0), r, r, n) for r, y in ((R, 0), (R, .014), (R - .03, .022), (.9, .024), (.05, .024))], 'braid', cap0=False, crease=60)
    s.stamp('paw', (0, .024, 0), .62, '#ead9b0', (0, 1, 0), (0, 0, -1), deep=.02, relief=.25)
    for k in range(4):
        a = k * TAU / 4; j = s.joint('Fringe%d' % k, (math.sin(a) * R, 0, math.cos(a) * R)); s.move(j, 3.4, None, k * .8, y=[0, .012, .0, .006])
    for k in range(48):
        a = TAU * k / 48; d = np.array([math.sin(a), 0, math.cos(a)]); s.tube([d * (R - .01) + [0, .012, 0], d * (R + .07) + [0, .010, 0]], [.014, .009], 'trim', n=4, bone='Fringe%d' % (int((k + 6) / 12) % 4))
    s.fx('dust', (0, .15, 0), spread=1.2, rise=.15)
