"""Molten Behemoth. The floor sets like a crust on something hot, and something breaks it from underneath: a rhinoceros of half-cooled lava, armoured in its
own rind. It whets its horn on a cliff of basalt until it's white, comes down with both feet, and the ground does the rest. Then it cools, and it's a stone."""
from psxkit.shop import *

NAME = 'MoltenBehemoth'


def rhino(cold=False):
    s = Sculpt('Statue' if cold else 'Rhino'); s.about = True; s.crease = 44; rng = np.random.RandomState(31)
    fire = (lambda n: s.paint(n, 'stone', C(.26, .24, .27))) if cold else (lambda n: s.paint(n, 'glow', C(1, .42, .06), hot=C(1, .92, .42), cool=C(.84, .11, .02)))
    s.paint('hide', 'stone', C(.40, .38, .41) if cold else C(.24, .17, .18), crack=6.); s.paint('rind', 'stone', C(.50, .48, .50) if cold else C(.33, .25, .26), crack=4.); s.paint('edge', 'stone', C(.58, .55, .56) if cold else C(.43, .31, .29)); fire('lava'); s.paint('mouth', 'plain', C(.2, .18, .2) if cold else C(.70, .16, .05)); s.paint('dark', 'plain', C(.10, .08, .10))
    s.paint('horn', 'stone' if cold else 'glow', C(.55, .52, .53) if cold else C(1, .62, .20), **({} if cold else dict(hot=C(1, .98, .75), cool=C(.95, .24, .04))))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, 1.22, .62)), ('Chest', 'Hips', (0, 1.34, -.50)), ('Neck', 'Chest', (0, 1.36, -1.02)), ('Head', 'Neck', (0, 1.18, -1.40)), ('Jaw', 'Head', (0, .98, -1.48)), ('Horn', 'Head', (0, 1.30, -2.02)), ('Tail', 'Hips', (0, 1.42, 1.32)), ('Tail2', 'Tail', (0, 1.02, 1.46)), ('Eye', 'Head', (0, 1.30, -1.62))):
        s.bone(n, at, up)
    body = across([('Neck', -9), ('Chest', -1.0), ('Hips', .10)], 2, .4)
    along(s, [(1.36, 1.22, .26, .22, .22), (1.26, 1.22, .52, .44, .46), (.96, 1.24, .74, .58, .62), (.52, 1.22, .76, .54, .66), (.10, 1.24, .74, .54, .66), (-.32, 1.32, .78, .64, .70), (-.68, 1.36, .70, .66, .62), (-.98, 1.32, .54, .50, .50), (-1.20, 1.24, .40, .36, .38)], 'hide', n=15, bone=body)
    # its rind: three great shields, a collar and a skirt of slabs, fire showing wherever two of them meet
    def shield(z0, z1, spread, lift, bone, k=1.0, ridge=.10):
        Y = lambda z: curve([(-1.2, (1.24, .40, .36)), (-.98, (1.32, .54, .50)), (-.68, (1.36, .70, .66)), (-.32, (1.32, .78, .64)), (.10, (1.24, .74, .54)), (.52, (1.22, .76, .54)), (.96, (1.24, .74, .58)), (1.26, (1.22, .52, .44)), (1.36, (1.22, .26, .22))], z)
        s.sheet(lambda u, v: (lambda q, a: vec(math.sin(a) * (q[1] + lift) * k, q[0] + math.cos(a) * (q[2] + lift + ridge * max(0, math.cos(a * 2)) * math.sin(v * math.pi)), lerp(z0, z1, v)))(Y(lerp(z0, z1, v)), math.radians(lerp(-spread, spread, u))), 10, 3, .085, 'rind', edge='edge', bone=bone)
        for q in (-1, 1):
            z = lerp(z0, z1, 1.04 if z1 > z0 else -.04); y = Y(z); s.tube([(math.sin(a) * (y[1] + .015) * k, y[0] + math.cos(a) * (y[2] + .015), z + .02 * math.sin(a * 5)) for a in np.linspace(0, q * math.radians(spread), 7)], [.045, .040, .044, .034, .038, .026, .010], 'lava', n=5, bone=bone)
    shield(-.92, -.26, 104, .035, 'Chest', ridge=.16); shield(-.18, .34, 92, .025, 'Chest' if False else across([('Chest', -9), ('Hips', .08)], 2, .2)); shield(.42, 1.22, 100, .035, 'Hips', ridge=.12)
    for i, (z, y, h, k) in enumerate(((-.78, 2.08, .34, 'Chest'), (-.42, 2.10, .46, 'Chest'), (-.02, 1.86, .30, 'Chest'), (.28, 1.82, .26, 'Hips'), (.66, 1.90, .40, 'Hips'), (1.02, 1.84, .28, 'Hips'))):
        for x in ((0,) if i % 2 else (-.20, .20)):
            s.spike((x, y - .16, z), (x * 1.5, y + h, z + .20), .17, 'edge', n=5, steps=1, bone=k); s.blob((x, y - .06, z), (.20, .07, .17), 'lava', n=8, k=3, bone=k)
    for x in (-1, 1):
        for i, z in enumerate((-.62, -.34, -.06, .24, .54, .84)):
            s.box((x * .73, .92 - .03 * (i % 2), z), (.10, .36, .27), 'edge' if i % 2 else 'rind', rot=(0, 0, x * -14), bevel=.03, taper=(.8, .75), bone='Chest' if z < .1 else 'Hips'); s.tube([(x * .745, 1.12, z + .14), (x * .74, .94, z + .15), (x * .70, .76, z + .14)], [.012, .026, .008], 'lava', n=4, bone='Chest' if z < .1 else 'Hips')
    for g, z, up in (('F', -.60, 'Chest'), ('B', .84, 'Hips')):
        for side, x in SIDES:
            n = g + side; A, K, F = (x * .50, 1.12, z), (x * .60, .62, z - (.03 if g == 'F' else -.02)), (x * .60, .20, z - (.05 if g == 'F' else -.08)); [s.bone(q + n, p, u) for q, p, u in (('Leg', A, up), ('Shin', K, 'Leg' + n), ('Foot', F, 'Shin' + n))]; w = chain([A, K, F], ['Leg' + n, 'Shin' + n, 'Foot' + n], soft=.25); s.tube(bend([A, K, F, (F[0], .04, F[2] - .02)], 7), even([.36, .27, .225, .265]), 'hide', n=11, bone=w); s.box((x * .74, .74, z - .02), (.20, .46, .42), 'rind', rot=(0, 0, x * -6), bevel=.06, taper=(.8, .8), bone='Leg' + n); s.ringtube((F[0], .40, F[2] + .01), .236, .034, 'lava', n=12, k=4, rot=(90, 0, 0), bone='Shin' + n)
            for q in (-.42, 0, .42):
                c = vec(F[0] + math.sin(q * 1.6) * .20, .085, F[2] - .02 - math.cos(q * 1.6) * .21); s.box(c, (.17, .19, .13), 'edge', rot=(-16, -math.degrees(q * 1.6), 0), bevel=.035, taper=(.75, .6), bone='Foot' + n)
    s.tube(bend([(0, 1.46, 1.26), (0, 1.30, 1.46), (0, .98, 1.50), (0, .66, 1.44)], 6), even([.13, .085, .06, .05]), 'hide', n=8, bone=chain([(0, 1.42, 1.32), (0, 1.02, 1.48)], ['Tail', 'Tail2'], soft=.4, root='Hips')); s.box((0, .60, 1.44), (.22, .26, .18), 'edge', rot=(20, 45, 0), bevel=.05, bone='Tail2')
    # a long low head: a wedge of rock with a horn on the end of it as long as your arm, and a second behind
    along(s, [(-1.02, 1.32, .40, .40, .40), (-1.24, 1.26, .39, .38, .36), (-1.44, 1.22, .335, .27, .27), (-1.68, 1.12, .275, .22, .20), (-1.92, 1.04, .245, .22, .155), (-2.10, 1.00, .170, .17, .12), (-2.16, .98, .07, .08, .07)], 'hide', n=13, bone=across([('Head', -9), ('Neck', -1.30)], 2, .3)); along(s, [(-1.42, .955, .225, .02, .105), (-1.70, .905, .205, .02, .095), (-1.95, .885, .150, .02, .070), (-2.08, .880, .070, .015, .040)], 'rind', n=11, bone='Jaw'); s.blob((0, .945, -1.78), (.165, .022, .28), 'mouth', n=9, k=3, bone='Head')
    s.box((0, 1.40, -1.52), (.36, .16, .40), 'rind', rot=(22, 0, 0), bevel=.05, bone='Head'); s.box((0, 1.245, -1.92), (.30, .12, .34), 'rind', rot=(14, 0, 0), bevel=.05, bone='Head')
    s.tube(bend([(0, 1.20, -2.02), (0, 1.52, -2.24), (0, 1.96, -2.26)], 6), even([.165, .110, .006]), 'horn', n=9, bone='Horn'); s.ringtube((0, 1.23, -2.03), .165, .036, 'edge', n=11, k=5, rot=(56, 0, 0), bone='Head'); s.spike((0, 1.36, -1.62), (0, 1.80, -1.74), .115, 'horn', n=8, steps=3, bone='Horn', curl=(0, 0, -.04))
    s.paints['hide_'] = s.paints['hide']
    for x in (-1, 1):
        s.blob((x * .262, 1.285, -1.625), .058, 'lava', n=9, k=6, bone='Head'); s.box((x * .262, 1.345, -1.62), (.15, .055, .19), 'edge', rot=(10, x * 10, -x * 22), bevel=.02, bone='Head'); s.blob((x * .105, 1.03, -2.115), .032, 'lava', n=6, k=4, bone='Head')
        s.slab([(-.075, -.02), (.075, -.02), (.085, .12), (.0, .27), (-.085, .12)], .05, 'rind', c=(x * .30, 1.50, -1.16), rot=(-18, x * -24, x * -28), bulge=.03, bone='Head'); s.tube([(x * .30, 1.12, -1.34), (x * .285, 1.05, -1.60), (x * .225, .985, -1.86)], [.012, .026, .010], 'lava', n=4, bone='Head')
    return s


def temper(s):
    F = ('FL', 'FR', 'BL', 'BR'); r = Reel(s, dict(Break=2.1, Whet=5.0, Paw=2.4, Quake=2.7, Cool=1.4), loops=('Paw',), legs={g: ('Leg' + g, 'Shin' + g, 'Foot' + g) for g in F}, springs=[(['Tail', 'Tail2'], (.14, .18, .004))])
    # horn first, then a shoulder, then the rest of it in one heave
    a = r['Break']; a.k('Hips', rx=[(0, -34), (.30, -34), (.46, -40), (.64, 6), (.80, 0)]); a.k('Neck', rx=[(0, 10), (.30, -10), (.42, 24), (.60, -14), (.80, 0)]); a.k('Head', rx=[(0, 20), (.30, -16), (.42, 26), (.62, -10), (.84, 0)], ry=[(.18, 0), (.24, 14), (.31, -14), (.38, 0)]); a.air([(0, 1), (.62, 1), (.72, 0)]); a.k('Jaw', rx=[(.44, 0), (.52, 24), (.70, 18), (.82, 0)]); a.k('Bob', y=[(.66, 0), (.70, -.07), (.78, 0)])
    # shakes itself from end to end; puts its horn to the cliff and draws it down twice (.36, .50); a look at it; and a bellow, one foot coming down with it (.74)
    b = r['Whet']; b.during(.03, .22).w('Head', env=[(0, 0), (.2, 1), (.6, .8), (1, 0)], rz=(18, 5)); b.during(.06, .25).w('Chest', env=[(0, 0), (.3, 1), (1, 0)], rz=(6, 5)); b.during(.10, .28).w('Hips', env=[(0, 0), (.4, 1), (1, 0)], rz=(4, 5))
    b.k('Neck', ry=[(.22, 0), (.30, -34), (.54, -34), (.62, 0)], rx=[(.26, 0), (.31, -20), (.38, 16), (.44, -20), (.52, 18), (.60, 0), (.66, 22), (.72, -26), (.90, -24), (1, 0)]); b.k('Head', ry=[(.22, 0), (.30, -26), (.54, -26), (.62, 0)], rx=[(.26, 0), (.31, -18), (.38, 20), (.44, -18), (.52, 22), (.60, 0), (.66, 16), (.72, -30), (.90, -28), (1, 0)], rz=[(.28, 0), (.32, 16), (.52, 16), (.60, 0)]); b.k('Bob', ry=[(.22, 0), (.29, -16), (.54, -16), (.62, 0)])
    b.k('Jaw', rx=[(.70, 0), (.74, 34), (.88, 32), (.94, 0)]); b.during(.72, .92).w('Head', env=[(0, 0), (.1, 1), (.85, 1), (1, 0)], rz=(2.4, 9)); b.foot('FR', [(.60, (0, 0, 0)), (.66, (0, .46, -.10)), (.71, (0, .46, -.10)), (.74, (0, 0, -.12)), (.92, (0, 0, -.12)), (.96, (0, .06, -.06)), (1, (0, 0, 0))]); b.k('Hips', y=[(.70, 0), (.74, -.09), (.80, 0)], rx=[(.60, 0), (.70, -4), (.74, 3), (.82, 0)])
    i = r['Paw']; i.w('Chest', rx=(1.2, 2)); i.k('Head', rx=[(0, 0), (.3, 12), (.6, 8), (1, 0)]); i.foot('FR', [(.10, (0, 0, 0)), (.22, (0, .20, -.14)), (.32, (0, .02, -.14)), (.50, (0, 0, .20)), (.60, (0, .08, .12)), (.68, (0, 0, 0))]); i.w('Neck', ry=(4, 1))
    # up on its hind legs (.32), and down with everything it has (.42); horn in the ground; it lifts its head to see
    t = r['Quake']; t.k('Hips', rx=[(0, 0), (.08, 6), (.24, -40), (.34, -44), (.42, 7), (.50, 3), (.62, 0)], y=[(0, 0), (.08, -.10), (.26, .12), (.35, .16), (.42, -.24), (.50, -.10), (.64, 0)], z=[(0, 0), (.25, -.26), (.36, -.22), (.42, .10), (.66, 0)]); [t.foot(g, [(.08, (0, 0, 0)), (.20, (0, 1.05, .30)), (.28, (.0, 1.35, .34)), (.36, (0, 1.30, .34)), (.42, (0, 0, .16)), (.70, (0, 0, .16)), (.78, (0, .10, .08)), (.84, (0, 0, 0))], [(.10, 0), (.24, 50), (.37, 44), (.42, 0)]) for g in ('FL', 'FR')]
    t.k('Neck', rx=[(0, 0), (.10, 14), (.28, -22), (.36, -16), (.43, 30), (.58, 26), (.74, -10), (1, 0)]); t.k('Head', rx=[(0, 0), (.10, 14), (.28, -16), (.36, -8), (.43, 26), (.58, 22), (.74, -8), (1, 0)]); t.k('Jaw', rx=[(.18, 0), (.28, 30), (.40, 34), (.50, 0)])
    # the fire goes out of it from the feet up; one last toss of the head, and it has stopped
    c = r['Cool']; c.k('Neck', rx=[(0, 0), (.24, -16), (.44, 4), (.54, 0)]); c.k('Head', rx=[(0, 0), (.24, -20), (.44, 8), (.54, 0)], ry=[(.1, 0), (.26, 12), (.42, -6), (.54, 0)]); c.k('Jaw', rx=[(.16, 0), (.26, 22), (.40, 0)])
    return r.after('Whet', 'Break').into('Whet', 'Paw').like('Quake', 'Paw').after('Cool', 'Quake')


def field():
    s = Sculpt('Field'); s.crease = 40; rng = np.random.RandomState(14)
    s.paint('crust', 'stone', C(.20, .15, .17), crack=5.); s.paint('crustB', 'stone', C(.26, .20, .21), crack=6.); s.paint('col', 'stone', C(.34, .29, .33)); s.paint('colB', 'stone', C(.28, .24, .28)); s.paint('top', 'stone', C(.46, .39, .41)); s.paint('lava', 'glow', C(1, .44, .08), hot=C(1, .92, .45), cool=C(.86, .12, .02)); s.paint('scum', 'stone', C(.36, .16, .12), crack=4.)
    s.bone('Pool', (0, 0, 0)); s.slab([(math.sin(a) * 2.75 * (1 + .06 * math.sin(5 * a)), math.cos(a) * 2.65 * (1 + .05 * math.sin(4 * a + 1))) for a in np.linspace(0, TAU, 27)[:-1]], .03, 'lava', c=(0, .012, 0), rot=(90, 0, 0), bone='Pool')
    k = 0
    for ring_, (r0, r1, n) in enumerate(((0, .92, 5), (.96, 1.85, 9), (1.89, 2.80, 13))):       # a skin of plates; the middle five are the ones that go
        for i in range(n):
            a0, a1 = TAU * (i + .04) / n + ring_ * .3, TAU * (i + .96) / n + ring_ * .3; am = (a0 + a1) / 2; P = [(math.sin(a) * r * (1 + .035 * rng.randn()), math.cos(a) * r * (1 + .035 * rng.randn())) for r, a in ([(r1, a0), (r1 * 1.01, am), (r1, a1)] + ([(r0, a1), (r0, a0)] if r0 else [(.04, am)]))]; c = np.mean(P, axis=0); nme = ('Lid%d' % i) if ring_ == 0 else 'Slab%d' % k; k += ring_ > 0
            hinge = vec(math.sin(am) * (r1 if ring_ == 0 else (r0 + r1) / 2), .03, math.cos(am) * (r1 if ring_ == 0 else (r0 + r1) / 2)); s.bone(nme, hinge); s.slab([(x - c[0], z - c[1]) for x, z in P], .13 + .03 * rng.rand(), 'crust' if (i + ring_) % 2 else 'crustB', c=(c[0], .045 + .015 * rng.rand(), c[1]), rot=(90, 0, 0), bulge=.025, bone=nme)
    hexa = lambda x, z, r, h, m, j: (s.loft([((x, -.05, z), r, r), ((x, h - .02, z), r, r)], m, n=6, bone=j), s.loft([((x, h - .03, z), r * 1.0, r * 1.0), ((x, h + .02, z), r * .90, r * .90)], 'top', n=6, bone=j))
    for i in range(9):                  # a cliff of columns behind it, tallest in the middle, lava coming down one gap
        for j in range(3 - (i % 2)):
            x, z = -1.72 + .43 * i, -2.12 - .37 * j + (.18 if i % 2 else 0)
            if i == 6 and j == 0:
                continue
            nme = 'Col%d_%d' % (i, j); s.bone(nme, (x, 0, z)); hexa(x, z, .245, lerp(2.5, 1.0, abs(i - 4.2) / 4.6) + .22 * j + .28 * rng.rand(), 'col' if (i + j) % 2 else 'colB', nme)
    s.bone('Fall', (.86, 1.9, -2.05)); s.tube([(.86, 2.05, -2.45), (.86, 1.96, -2.10), (.86, 1.55, -1.92), (.88, .75, -1.90), (.84, .04, -1.84)], [.13, .16, .14, .15, .24], 'lava', n=8, flat=(1.0, .55), bone='Fall')
    nme = 'Whet'; s.bone(nme, (-1.62, 0, .92)); hexa(-1.62, .92, .27, 1.62, 'col', nme); hexa(-1.98, .62, .24, 1.10, 'colB', nme); hexa(-1.92, 1.22, .24, .82, 'colB', nme); [s.tube([(-1.40 + .02 * q, 1.42 - .10 * q, .82 + .10 * q), (-1.395 + .02 * q, 1.05 - .10 * q, .86 + .10 * q)], .018, 'lava', n=4, bone=nme) for q in (0, 1)]        # the one it sharpens on, scored
    for i, (x, z, h) in enumerate(((1.95, .85, .62), (2.18, .40, .95), (1.80, 1.95, .38), (-1.35, 2.25, .34))):
        nme = 'Stub%d' % i; s.bone(nme, (x, 0, z)); hexa(x, z, .24, h, 'col' if i % 2 else 'colB', nme)
    return s


def spur():
    """What comes up out of the floor on its way to them: a hand of basalt columns with fire at the root. Three heights, by its joints."""
    s = Sculpt('Spur'); s.crease = 40; s.paint('col', 'stone', C(.32, .26, .29)); s.paint('top', 'stone', C(.48, .40, .41)); s.paint('lava', 'glow', C(1, .44, .08), hot=C(1, .92, .45), cool=C(.86, .12, .02)); s.paint('crust', 'stone', C(.22, .17, .19), crack=5.)
    for i, (x, z, r, h, tx, tz) in enumerate(((0, 0, .27, 1.55, 0, 4), (.40, .10, .22, 1.05, -14, 4), (-.38, .12, .22, 1.16, 13, 5), (.18, -.36, .20, .78, -7, -14), (-.20, -.34, .20, .66, 8, -14))):
        R = euler(tz, 0, tx); c = vec(x, -.10, z); s.loft([(c, r, r, dict(tilt=(tz, 0, tx))), (c + R @ vec(0, h, 0), r, r, dict(tilt=(tz, 0, tx)))], 'col', n=6); s.loft([(c + R @ vec(0, h - .01, 0), r, r, dict(tilt=(tz, 0, tx))), (c + R @ vec(0, h + .035, 0), r * .88, r * .88, dict(tilt=(tz, 0, tx)))], 'top', n=6)
    s.slab([(math.sin(a) * .74 * (1 + .12 * math.sin(4 * a)), math.cos(a) * .66) for a in np.linspace(0, TAU, 15)[:-1]], .016, 'lava', c=(0, .012, 0), rot=(90, 0, 0))
    for i in range(9):
        a = TAU * i / 9; s.box((math.sin(a) * .74, .07, math.cos(a) * .66), (.34, .16, .22), 'crust', rot=(-30, math.degrees(a), 0), bevel=.03)
    return s


def make(shelf):
    shelf.put(rhino(), tall=2.75, texels=384, reel=temper); shelf.put(rhino(True), tall=2.75, texels=256); shelf.put(field(), texels=384); shelf.put(spur(), texels=128)


def sounds(desk):
    grind = lambda d, lo=40, hi=260: band(noise(d), lo, hi) * (1 + .7 * np.sign(np.sin(span(d) * 47)) * np.abs(noise(d)).clip(0, 1))
    desk.put('Break', room(lay((0, grind(1.6) * env(1.6, (0, .1), (.7, 1), (1.6, 0)), 1), (.72, thump(.8, 48, .2, 3), 1.5), (.72, hiss(.9, 300, 6000) * fall(.9, .12), .8), *[(.85 + .13 * i, bell(210 + 60 * i, .3, (1, 1.7, 2.9), half=.03) + thump(.3, 110, .05), .4) for i in range(5)]), .8, .25), .22)
    bellow = lambda d, f: throat(d, [(0, f * .7), (.18, f), (.7, f * .92), (1, f * .5)], 'oh', to='ah', breath=.4, growl=.8, size=1.7, rate=24) * env(d, (0, 0), (.08, 1), (d * .72, .85), (d, 0))
    desk.put('Bellow', room(lay((0, bellow(1.7, 78), 1), (0, bellow(1.7, 39), .7), (0, grind(1.4, 30, 140) * env(1.4, (0, 0), (.2, .6), (1.4, 0)), .7)), 1.2, .3), .23)
    desk.put('Whet', room(lay((0, moving(.55, [(0, 1500), (1, 3600)], [(0, 6000), (1, 9500)]) * env(.55, (0, .2), (.1, 1), (.55, .2)) * (1 + .6 * np.sin(span(.55) * 420)), 1), (0, bell(1700, .8, (1, 1.33, 2.1, 2.9), half=.18), .3), (0, grind(.55, 100, 700), .3)), .7, .25), .15)
    desk.put('Snort', moving(.7, [(0, 200), (.3, 420), (1, 160)], [(0, 1200), (.3, 3600), (1, 700)]) * env(.7, (0, 0), (.08, 1), (.35, .5), (.7, 0)), .15)
    desk.put('Slam', room(lay((0, thump(1.3, 38, .30, 3.4), 1.8), (0, thump(.5, 90, .08), .8), (0, hiss(1.4, 80, 4000) * fall(1.4, .14), 1)), 1.2, .3), .26)
    desk.put('Spur', lay((0, thump(.4, 74, .09), 1.2), (0, hiss(.4, 400, 6000) * fall(.4, .05), .9), (.02, bell(300, .4, (1, 1.6, 2.7), half=.04), .4)), .19); desk.put('Cool', lay((0, moving(1.4, [(0, 1800), (1, 3500)], [(0, 9000), (1, 10000)]) * env(1.4, (0, 0), (.10, 1), (1.4, 0)), .8), *[(.25 + .17 * i, bell(1300 + 350 * i, .2, (1, 1.8), half=.015), .5) for i in range(6)]), .13)
