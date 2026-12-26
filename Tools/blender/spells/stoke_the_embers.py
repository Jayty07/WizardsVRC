"""Stoke the Embers. A boiler cellar, and the toad who stokes it, with a bellows strapped to his back. He comes up through the manhole, helps himself to
three live coals out of the furnace with his tongue, and lets the lot go along the floor."""
from psxkit.shop import *

NAME = 'StokeTheEmbers'


def stoker():
    s = Sculpt('Stoker'); s.about = True; s.crease = 55; rng = np.random.RandomState(9)
    s.paint('skin', 'skin', C(.42, .50, .24)); s.paint('back', 'skin', C(.34, .40, .20)); s.paint('belly', 'skin', C(.94, .84, .56)); s.paint('hide', 'skin', C(.30, .36, .18)); s.paint('wart', 'skin', C(.54, .58, .28)); s.paint('coal', 'glow', C(1, .42, .06), hot=C(1, .92, .45), cool=C(.85, .10, .02)); s.paint('cap', 'cloth', C(.30, .28, .34)); s.paint('scarf', 'cloth', C(.80, .16, .12)); s.paint('oak', 'wood', C(.52, .32, .18)); s.paint('bag', 'leather', C(.44, .24, .15)); s.paint('brass', 'metal', C(.94, .70, .28)); s.paint('strap', 'leather', C(.24, .15, .12)); s.paint('mouth', 'plain', C(.56, .16, .18)); s.paint('tongue', 'plain', C(.95, .42, .46)); s.paint('dark', 'plain', C(.08, .06, .08))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, .42, .18)), ('Chest', 'Hips', (0, .62, -.10)), ('Head', 'Chest', (0, .82, -.26)), ('Jaw', 'Head', (0, .78, -.20)), ('Sac', 'Jaw', (0, .64, -.56)), ('Tongue', 'Head', (0, .785, -.62)), ('Coals', 'Chest', (0, .70, .0)), ('Pump', 'Chest', (0, .98, .42)), ('Nozzle', 'Chest', (0, 1.02, -.06)), ('Eye', 'Head', (0, 1.02, -.56)), ('Mouth', 'Head', (0, .78, -.86))):
        s.bone(n, at, up)
    # a sack of a body with a head as wide as the rest of him
    along(s, [(.62, .34, .14, .12, .14), (.52, .38, .36, .28, .26), (.28, .46, .56, .40, .38), (.0, .54, .62, .42, .44), (-.24, .62, .55, .34, .40), (-.40, .68, .42, .22, .28)], 'skin', n=15, bone=across([('Head', -9), ('Chest', -.30), ('Hips', .12)], 2, .3)); s.blob((0, .40, -.10), (.50, .32, .44), 'belly', n=12, k=6, bone='Chest')
    along(s, [(-.10, .86, .38, .16, .14), (-.24, .87, .54, .20, .11), (-.48, .86, .58, .17, .075), (-.70, .835, .47, .12, .050), (-.84, .81, .27, .065, .030), (-.89, .80, .10, .025, .015)], 'skin', n=15, bone='Head'); along(s, [(-.12, .76, .44, .02, .10), (-.34, .755, .555, .02, .115), (-.58, .755, .50, .02, .090), (-.76, .765, .33, .018, .055), (-.86, .775, .13, .012, .022)], 'belly', n=14, bone='Jaw'); s.blob((0, .785, -.42), (.50, .020, .40), 'mouth', n=12, k=3, bone='Head'); s.tube([(-.50, .795, -.52), (-.40, .775, -.70), (-.20, .775, -.835), (0, .785, -.882), (.20, .775, -.835), (.40, .775, -.70), (.50, .795, -.52)], .020, 'back', n=5, bone='Head')
    s.blob((0, .64, -.52), (.36, .16, .24), 'belly', n=12, k=6, bone='Sac'); s.tube([(0, .785, -.60), (0, .785, -1.0), (0, .785, -1.50)], [.060, .042, .040], 'tongue', n=7, flat=(1.4, .6), bone='Tongue'); s.blob((0, .785, -1.54), (.085, .060, .075), 'tongue', n=8, k=4, bone='Tongue')
    for x in (-1, 1):                   # eyes up on top, like lamps
        s.blob((x * .285, .985, -.42), (.165, .150, .165), 'skin', n=10, k=6, bone='Head'); s.blob((x * .10, .855, -.850), .014, 'dark', n=5, k=3, bone='Head')
    eyes(s, (.300, 1.030, -.500), .115, (1, .72, .14), lid=.55, bone='Head', out=.42, tilt=4)
    for i in range(26):                 # warts; between them the ones that light when he's fed
        a, z = rng.uniform(-1.25, 1.25), rng.uniform(-.12, .50); y, hx, up = [curve([(-.24, q[0]), (0, q[1]), (.28, q[2]), (.52, q[3])], z) for q in ((.62, .54, .46, .38), (.55, .62, .56, .36), (.34, .42, .40, .28))]; p = vec(math.sin(a) * hx, y + math.cos(a) * up, z); lit = i % 3 == 0; s.blob(p, .062 if lit else rng.uniform(.03, .055), 'coal' if lit else 'wart', n=7, k=4, bone='Coals' if lit else 'Chest' if z < .12 else 'Hips')
    for side, x in SIDES:
        n = 'F' + side; A, K, F = (x * .46, .56, -.18), (x * .66, .34, -.06), (x * .58, .10, -.26); [s.bone(q + n, p, u) for q, p, u in (('Leg', A, 'Chest'), ('Shin', K, 'Leg' + n), ('Foot', F, 'Shin' + n))]; w = chain([A, K, F], ['Leg' + n, 'Shin' + n, 'Foot' + n], soft=.3); s.tube(bend([A, K, F], 5), even([.145, .110, .075]), 'skin', n=9, bone=w); [s.tube([(F[0], .06, F[2]), (F[0] + x * q * .5, .045, F[2] - .13), (F[0] + x * q, .032, F[2] - .20 + abs(q) * .3)], [.055, .036, .045], 'skin', n=6, bone='Foot' + n) for q in (-.12, 0, .12)]
        n = 'B' + side; A, K, F = (x * .44, .44, .30), (x * .88, .56, -.08), (x * .72, .10, .30); [s.bone(q + n, p, u) for q, p, u in (('Leg', A, 'Hips'), ('Shin', K, 'Leg' + n), ('Foot', F, 'Shin' + n))]; w = chain([A, K, F], ['Leg' + n, 'Shin' + n, 'Foot' + n], soft=.3); s.tube(bend([A, K, F], 6), even([.235, .175, .080]), 'skin', n=10, bone=w); s.blob((x * .60, .42, .20), (.20, .27, .30), 'back', n=10, k=6, bone='Leg' + n); [s.tube([(F[0], .06, F[2]), (F[0] + x * q * .5, .045, F[2] - .20), (F[0] + x * q, .030, F[2] - .34 + abs(q) * .3)], [.065, .044, .052], 'skin', n=6, bone='Foot' + n) for q in (-.10, .06, .22)]
    # his cap, his neckerchief, and the bellows: a nozzle over one shoulder, the boards on his back
    s.loft([((0, 1.045, -.30), .235, .27), ((0, 1.10, -.29), .275, .31), ((0, 1.17, -.27), .24, .27), ((0, 1.20, -.26), .10, .12)], 'cap', n=13, bone='Head'); s.slab([(-.20, 0), (.20, 0), (.15, .15), (0, .19), (-.15, .15)], .022, 'cap', c=(0, 1.055, -.545), rot=(-82, 0, 0), bulge=.02, bone='Head'); s.blob((0, 1.205, -.26), .032, 'brass', n=7, k=4, bone='Head')
    s.ringtube((0, .60, -.27), .50, .058, 'scarf', n=17, k=6, rot=(66, 0, 0), sy=.78, bone='Chest'); [s.slab([(-.05, 0), (.05, 0), (.10, -.24), (-.02, -.27)], .016, 'scarf', c=(x * .10 + .30, .44, -.55), rot=(16, -30, x * 24), bone='Chest') for x in (-1, 1)]
    for y, k in ((.955, 'Chest'), (1.36, 'Pump')):
        s.slab([(-.25, -.30), (.25, -.30), (.31, .06), (.24, .30), (.07, .42), (-.07, .42), (-.24, .30), (-.31, .06)], .05, 'oak', c=(0, y, .28), rot=(-90 + (12 if k == 'Pump' else 6), 0, 0), bone=k)
    s.loft([((0, .98, .26), .24, .30), ((0, 1.05, .27), .19, .24), ((0, 1.12, .27), .25, .31), ((0, 1.20, .28), .19, .24), ((0, 1.28, .28), .25, .31), ((0, 1.35, .28), .23, .29)], 'bag', n=11, bone=across([('Chest', -9), ('Pump', 1.17)], 1, .32)); s.tube([(0, 1.0, -.06), (.14, 1.08, -.22), (.42, 1.02, -.42), (.52, .93, -.72)], [.075, .060, .050, .062], 'brass', n=8, bone='Chest'); s.tube([(0, 1.40, .56), (0, 1.48, .80)], .030, 'oak', n=6, bone='Pump')
    [s.tube([(x * .22, .98, .40), (x * .50, .84, .10), (x * .54, .60, -.16), (x * .30, .36, -.44)], .028, 'strap', n=4, flat=(1.6, .6), bone='Chest') for x in (-1, 1)]; return s


def stoking(s):
    F = ('FL', 'FR', 'BL', 'BR'); r = Reel(s, dict(Pop=1.7, Feed=5.0, Hold=1.8, Belch=1.9, Hop=1.7), loops=('Hold',), legs={g: ('Leg' + g, 'Shin' + g, 'Foot' + g) for g in F})
    full = lambda c, kv: (c.k('Coals', s=[(t, .72 + .30 * k) for t, k in kv]), c.k('Hips', sx=[(t, 1 + .16 * k) for t, k in kv], sy=[(t, 1 + .14 * k) for t, k in kv]))
    # peeps out, looks both ways, and hops up out of it (.5 to .8)
    a = r['Pop']; a.k('Bob', y=[(0, -1.35), (.14, -.92), (.40, -.92), (.46, -1.02), (.62, .42), (.74, 0), (.79, -.05), (.88, 0)]); a.k('Bob', ry=[(.12, 0), (.18, 48), (.24, 48), (.31, -44), (.37, -44), (.42, 0)]); a.air([(0, 1), (.70, 1), (.75, 0)]); a.k('Hips', sy=[(.44, 1), (.50, .86), (.60, 1.12), (.74, 1.04), (.79, .82), (.88, 1.04), (.96, 1)]); a.both('LegB*', rx=[(.48, 0), (.58, 60), (.70, 20), (.75, 0)]); full(a, [(0, 0), (1, 0)]); a.k('Tongue', sz=.02)
    # three coals, by tongue: at .20, .37 and .54; each goes down like a lit lamp; then he fills up from the bellows till he can hardly see over himself
    b = r['Feed']; b.k('Bob', ry=[(0, 0), (.09, -52), (.60, -52), (.70, 0), (1, 0)]); b.foot('FL', [(.02, (0, 0, 0)), (.05, (0, .10, 0)), (.08, (0, 0, 0)), (.61, (0, 0, 0)), (.64, (0, .10, 0)), (.67, (0, 0, 0))]); tz, jw, hd, sc, st = [(0, .02)], [(0, 0)], [(0, 0)], [(0, 1)], [(0, 0)]
    for i, k in enumerate((.20, .37, .54)):
        tz += [(k - .035, .02), (k, 1.5), (k + .015, 1.5), (k + .05, .02)]; jw += [(k - .05, 0), (k - .02, 26), (k + .035, 26), (k + .06, 0)]; hd += [(k - .06, 0), (k - .03, 8), (k, -8), (k + .06, -4), (k + .085, -26), (k + .12, 0)]; sc += [(k + .055, 1), (k + .085, 1.45), (k + .12, 1)]; st += [(k + .09, .16 * i), (k + .13, .16 * (i + 1))]
    b.k('Tongue', sz=tz + [(1, .02)]); b.k('Jaw', rx=jw + [(1, 0)]); b.k('Head', rx=hd + [(.72, 0), (.80, -10), (1, -14)]); b.k('Sac', s=sc + [(.72, 1), (.80, 1.5), (.84, 1.4), (.90, 1.8), (.94, 1.7), (1, 1.75)]); full(b, st + [(.72, .5), (.80, .75), (.84, .7), (.90, 1.05), (.94, 1), (1, 1)]); b.k('Pump', y=[(.70, 0), (.75, .12), (.80, -.30), (.85, .12), (.90, -.30), (.95, 0)], rx=[(.70, 0), (.75, -8), (.80, 10), (.85, -8), (.90, 10), (.95, 0)]); b.during(.68, 1).w('Hips', env=[(0, 0), (.6, .5), (1, 1)], rz=(1.6, 15))
    i = r['Hold']; full(i, [(0, 1), (.25, 1.10), (.5, 1), (.75, 1.10), (1, 1)]); i.k('Sac', s=1.75); i.k('Head', rx=-14); i.w('Hips', rz=(1.8, 9)); i.w('Bob', x=(.012, 11)); i.k('Tongue', sz=.02); i.w('Head', ry=(6, 2))
    # leans right back (.36), and out it all comes till .92, and he's thin again
    t = r['Belch']; t.k('Hips', rx=[(0, 0), (.30, -20), (.36, -22), (.42, 14), (.90, 10), (1, 0)], y=[(0, 0), (.3, .06), (.42, -.10), (.9, -.06), (1, 0)]); full(t, [(0, 1), (.30, 1.4), (.38, 1.3), (.90, 0), (1, 0)]); t.k('Sac', s=[(0, 1.75), (.32, 2.1), (.42, 1.6), (.9, 1), (1, 1)]); t.k('Jaw', rx=[(.33, 0), (.40, 44), (.88, 40), (.96, 6), (1, 0)]); t.k('Head', rx=[(0, -14), (.30, -26), (.42, -4), (.9, -6), (1, 0)]); t.k('Pump', y=[(.1, 0), (.28, .14), (.40, -.34), (.9, -.34), (1, 0)], rx=[(.1, 0), (.28, -10), (.40, 12), (1, 0)]); t.during(.40, .92).w('Head', env=[(0, 1), (.8, 1), (1, 0)], rz=(3, 7), ry=(8, 1)); t.k('Tongue', sz=[(0, .02), (.40, .02), (.44, .30), (.86, .30), (.92, .02), (1, .02)])
    # a small one to finish with (.22), a hand over his mouth, and down the hole
    h = r['Hop']; h.k('Jaw', rx=[(.16, 0), (.20, 18), (.28, 12), (.32, 0)]); h.k('Sac', s=[(.10, 1), (.17, 1.5), (.24, 1)]); h.k('Head', rx=[(.10, 0), (.20, -16), (.32, 6), (.42, 0)]); h.k('Bob', y=[(.42, 0), (.50, -.06), (.64, .75), (.80, -.60), (.92, -1.5), (1, -1.5)], z=[(.50, 0), (.80, -.02)]); h.k('Hips', sy=[(.42, 1), (.50, .82), (.60, 1.14), (.8, 1.1), (1, 1)]); h.air([(.48, 0), (.54, 1), (1, 1)]); full(h, [(0, 0), (1, 0)]); h.k('Tongue', sz=.02); h.both('LegB*', rx=[(.50, 0), (.60, 56), (.8, 30)])
    return r.after('Feed', 'Pop').into('Feed', 'Hold').like('Belch', 'Hold').after('Hop', 'Belch')


def cellar():
    s = Sculpt('Cellar'); s.crease = 46; rng = np.random.RandomState(4)
    s.paint('plate', 'metal', C(.34, .33, .38)); s.paint('plateB', 'metal', C(.28, .27, .32)); s.paint('boiler', 'metal', C(.52, .22, .16)); s.paint('band', 'metal', C(.36, .33, .37)); s.paint('brass', 'metal', C(.94, .72, .30)); s.paint('pipe', 'metal', C(.60, .40, .28)); s.paint('pipeB', 'metal', C(.44, .46, .50)); s.paint('dark', 'plain', C(.06, .05, .07)); s.paint('coal', 'stone', C(.13, .12, .15)); s.paint('glowing', 'glow', C(1, .44, .08), hot=C(1, .92, .45), cool=C(.86, .12, .02)); s.paint('fire', 'glow', C(1, .54, .12), hot=C(1, .96, .6), cool=C(.95, .2, .04)); s.paint('dial', 'plain', C(.98, .95, .86), edge=.2); s.paint('red', 'plain', C(.86, .12, .10)); s.paint('oak', 'wood', C(.50, .33, .20)); s.paint('lamp', 'glow', C(1, .80, .40), hot=C(1, .98, .8))
    k = 0
    for ix in range(-2, 3):             # an iron floor in plates, one of them the manhole
        for iz in range(-2, 3):
            if abs(ix) + abs(iz) > 3 or (ix, iz) == (0, 0):
                continue
            n = 'Plate%d' % k; k += 1; c = vec(ix * .98, 0, iz * .98 - .20); s.bone(n, c); s.box(c + [0, .02, 0], (.955, .09, .955), 'plate' if (ix + iz) % 2 else 'plateB', bevel=.015, bone=n); [s.blob(c + [a * .40, .066, b * .40], (.032, .016, .032), 'band', n=6, k=3, bone=n) for a in (-1, 1) for b in (-1, 1)]
    c = vec(0, 0, -.20); s.bone('Rim', c); s.rings([[(c[0] + math.sin(a) * r / (1 if not sq else max(abs(math.sin(a)), abs(math.cos(a)))), y, c[2] + math.cos(a) * r / (1 if not sq else max(abs(math.sin(a)), abs(math.cos(a))))) for a in np.linspace(0, TAU, 25)[:-1]] for r, y, sq in ((.478, .0, 1), (.478, .064, 1), (.455, .066, 0), (.450, .0, 0))], 'plateB', cap0=False, cap1=False, bone='Rim'); s.slab([(math.cos(a) * .452, math.sin(a) * .452) for a in np.linspace(0, TAU, 17)[:-1]], .004, 'dark', c=c + [0, .010, 0], rot=(90, 0, 0), bone='Rim')
    s.bone('Lid', c + [0, .07, -.44]); s.loft([(c + [0, .055, 0], .440, .440), (c + [0, .095, 0], .440, .440), (c + [0, .10, 0], .38, .38)], 'band', n=17, bone='Lid'); [s.box(c + [q * .16, .108, 0], (.05, .022, .52 - .2 * abs(q)), 'plate', bone='Lid') for q in (-1, 0, 1)]; s.ringtube(c + [0, .115, .28], .055, .014, 'brass', n=9, k=4, rot=(90, 0, 0), bone='Lid')
    # the boiler, squat as he is, its door towards him
    b = vec(-1.72, 0, 1.0); R = euler(0, 118, 0); s.bone('Boiler', b); P = lambda x, y, z: b + R @ vec(x, y, z)       # (z: out of its door)
    s.loft([(b + [0, .16, 0], .50, .50), (b + [0, .30, 0], .66, .66), (b + [0, .95, 0], .70, .70), (b + [0, 1.45, 0], .66, .66), (b + [0, 1.72, 0], .42, .42), (b + [0, 1.80, 0], .20, .20)], 'boiler', n=16, bone='Boiler'); [s.belt(b + [0, y, 0], r_, r_, .06, .022, 'band', n=16, bone='Boiler') for y, r_ in ((.32, .67), (.95, .70), (1.44, .665))]; [s.blob(b + [math.sin(a) * .705, y, math.cos(a) * .705], .022, 'brass', n=6, k=3, bone='Boiler') for a in np.linspace(0, TAU, 13)[:-1] for y in (.95,)]
    [s.tube([P(x, .28, z), P(x * 1.2, .0, z * 1.2)], [.06, .085], 'band', n=6, bone='Boiler') for x in (-.40, .40) for z in (-.40, .40)]; s.loft([(b + [0, 1.76, 0], .17, .17), (b + [0, 2.55, 0], .15, .15), (b + [0, 2.56, 0], .20, .20), (b + [0, 2.66, 0], .20, .20), (b + [0, 2.62, 0], .13, .13)], 'pipeB', n=10, bone='Boiler')
    s.box(P(0, .62, .62), (.66, .60, .20), 'band', rot=R, bevel=.03, bone='Boiler'); s.box(P(0, .62, .725), (.46, .40, .012), 'dark', rot=R, bone='Boiler'); [s.blob(P(-.15 + .15 * (i % 3), .50 + .07 * (i // 3), .735), (.075, .060, .04), 'glowing', n=6, k=4, rot=R, bone='Boiler') for i in range(6)]
    s.bone('Fire', P(0, .52, .72), 'Boiler'); [s.spike(P(x, .50, .735), P(x * .6, .74 + h, .75), .060, 'fire', n=5, steps=2, bone='Fire') for x, h in ((-.15, .02), (-.05, .08), (.06, .05), (.15, .0))]; s.bone('Door', P(-.26, .62, .73), 'Boiler'); s.box(P(0, .62, .745), (.52, .46, .04), 'plate', rot=R, bevel=.02, bone='Door'); [s.box(P(0, .54 + .08 * i, .768), (.34, .030, .012), 'glowing', rot=R, bone='Door') for i in range(3)]; s.blob(P(.20, .62, .785), .032, 'brass', n=7, k=4, bone='Door')
    g = P(.10, 1.20, .68); s.bone('Gauge', g, 'Boiler'); s.loft([(P(.10, 1.20, .62), .17, .17, dict(tilt=R @ euler(90, 0, 0))), (P(.10, 1.20, .72), .17, .17, dict(tilt=R @ euler(90, 0, 0)))], 'brass', n=13, bone='Gauge'); s.loft([(P(.10, 1.20, .715), .14, .14, dict(tilt=R @ euler(90, 0, 0))), (P(.10, 1.20, .728), .14, .14, dict(tilt=R @ euler(90, 0, 0)))], 'dial', n=13, bone='Gauge'); s.box(P(.17, 1.255, .732), (.030, .075, .006), 'red', rot=R @ euler(0, 0, -50), bone='Gauge'); s.bone('Needle', P(.10, 1.20, .738), 'Gauge'); s.slab([(-.012, -.02), (.012, -.02), (.0, .115)], .006, 'dark', c=P(.10, 1.20, .738), rot=R, bone='Needle')
    # pipes up the back, a wheel to turn, a lamp in a cage
    s.bone('Pipes', (0, 0, -1.9))
    for i, (x, h, m) in enumerate(((-1.25, 2.2, 'pipe'), (-.80, 1.7, 'pipeB'), (.05, 2.35, 'pipe'), (.62, 1.95, 'pipeB'), (1.15, 2.15, 'pipe'))):
        z = -1.98 + .06 * (i % 2); s.tube([(x, 0, z), (x, h - .16, z), (x + .05 * (-1) ** i, h, z), (x + .50 * (-1) ** i, h + .02, z)], .075 + .012 * (i % 2), m, n=8, bone='Pipes'); [s.loft([((x, y, z), .115, .115), ((x, y + .07, z), .115, .115)], 'band', n=8, bone='Pipes') for y in (.10, h * .52)]; s.loft([((x, 0, z), .16, .16), ((x, .06, z), .16, .16)], 'plateB', n=8, bone='Pipes')
    s.box((-.05, 1.30, -1.98), (2.70, .10, .10), 'pipeB', bevel=.02, bone='Pipes'); v = vec(.05, 1.20, -1.74); s.tube([(.05, 1.20, -1.98), v], .040, 'brass', n=6, bone='Pipes'); s.bone('Valve', v, 'Pipes'); s.ringtube(v, .20, .028, 'red', n=15, k=5, rot=(0, 0, 0), bone='Valve'); [s.tube([v, v + [math.sin(a) * .20, math.cos(a) * .20, 0]], .018, 'red', n=5, bone='Valve') for a in np.linspace(0, TAU, 6)[:-1]]; s.blob(v, .045, 'brass', n=7, k=4, bone='Valve')
    for x, y in ((-.80, 1.40), (1.15, 1.46)):
        s.loft([((x, y, -1.80), .15, .15, dict(tilt=(90, 0, 0))), ((x, y, -1.88), .15, .15, dict(tilt=(90, 0, 0)))], 'brass', n=12, bone='Pipes'); s.loft([((x, y, -1.79), .12, .12, dict(tilt=(90, 0, 0))), ((x, y, -1.81), .12, .12, dict(tilt=(90, 0, 0)))], 'dial', n=12, bone='Pipes'); s.slab([(-.012, -.02), (.012, -.02), (0, .095)], .006, 'dark', c=(x, y, -1.782), rot=(0, 0, 30 * x), bone='Pipes')
    l = vec(1.45, 2.10, -1.75); s.tube([(1.15, 2.13, -1.98), l + [0, .10, 0]], .022, 'band', n=5, bone='Pipes'); s.loft([(l + [0, .12, 0], .03, .03), (l + [0, .08, 0], .11, .11), (l + [0, .05, 0], .10, .10)], 'band', n=8, bone='Pipes'); s.blob(l + [0, -.03, 0], (.065, .085, .065), 'lamp', n=9, k=5, bone='Pipes'); [s.tube([l + [math.sin(a) * .095, .06, math.cos(a) * .095], l + [math.sin(a) * .095, -.10, math.cos(a) * .095], l + [0, -.15, 0]], .009, 'band', n=4, bone='Pipes') for a in np.linspace(0, TAU, 6)[:-1]]
    # coal, and the shovel stuck in it
    h = vec(1.62, 0, .15); s.bone('Heap', h)
    for i in range(26):
        a = i * 2.4; r_ = .66 * math.sqrt(i / 26); s.box(h + [math.sin(a) * r_, .10 + .42 * (1 - (i / 26) ** .7), math.cos(a) * r_], (.24, .20, .22), 'coal', rot=tuple(rng.uniform(0, 90, 3)), bevel=.03, bone='Heap')
    s.loft([(h, .74, .74), (h + [0, .22, 0], .52, .52), (h + [0, .46, 0], .14, .14)], 'coal', n=10, bone='Heap'); e = h + vec(-.10, .42, .10); s.tube([e, e + [-.34, .95, .22]], .026, 'oak', n=6, bone='Heap'); s.tube([e + [-.42, .96, .14], e + [-.26, .95, .30]], .024, 'oak', n=6, bone='Heap'); s.slab([(-.14, .18), (.14, .18), (.15, -.08), (0, -.20), (-.15, -.08)], .02, 'pipeB', c=e + [.05, -.08, -.03], rot=(14, -40, -20), bone='Heap')
    return s


def ember():
    """A live coal on the end of his tongue."""
    s = Sculpt('Ember'); s.paint('coal', 'stone', C(.16, .12, .13), crack=5.); s.paint('hot', 'glow', C(1, .46, .08), hot=C(1, .95, .5), cool=C(.9, .12, .02)); s.blob((0, 0, 0), (.11, .10, .12), 'hot', n=8, k=5); [s.box(vec(math.sin(i * 2.4) * .08, .05 * (-1) ** i, math.cos(i * 2.4) * .08), (.09, .08, .09), 'coal', rot=(i * 40, i * 70, 0), bevel=.015) for i in range(5)]; return s


def make(shelf):
    shelf.put(stoker(), tall=1.75, texels=256, reel=stoking); shelf.put(cellar(), texels=384); shelf.put(ember(), texels=64, ground=None)


def sounds(desk):
    croak = lambda f, d, g=.7: throat(d, [(0, f * .8), (.3, f), (1, f * .7)], 'oh', to='ah', breath=.15, growl=g, size=1.35, rate=33) * env(d, (0, 0), (.04, 1), (d * .7, .8), (d, 0))
    desk.put('Lid', room(lay((0, bell(240, 1.2, (1, 1.62, 2.4, 3.7, 5.1), half=.2), 1), (0, thump(.4, 80), 1), (.16, bell(265, .6, (1, 1.62, 2.4, 3.7), half=.1), .5), (.27, bell(250, .5, (1, 1.62, 2.4), half=.07), .35), (.34, bell(255, .4, (1, 1.62, 2.4), half=.05), .25)), .8, .3))
    desk.put('Croak', room(lay((0, croak(105, .28), 1), (.34, croak(118, .5), 1)), .5, .2))
    desk.put('Slurp', lay((0, tone(.10, (0, 300), (1, 1300)) * env(.10, (0, 0), (.08, 1), (.10, 0)), .7), (.11, hiss(.05, 1200, 6000) * fall(.05, .01), .8), (.16, tone(.12, (0, 1200), (1, 260)) * env(.12, (0, .8), (.12, 0)), .6), (.36, tone(.24, (0, 170), (.4, 90), (1, 210)) * env(.24, (0, 0), (.06, 1), (.24, 0)), 1.1), (.44, hiss(.7, 2500, 9000) * env(.7, (0, .5), (.7, 0)), .22)))
    desk.put('Pump', lay((0, moving(.55, [(0, 200), (1, 700)], [(0, 1400), (1, 3800)]) * env(.55, (0, 0), (.25, 1), (.55, 0)), 1), (0, tone(.4, (0, 520), (1, 700), shape='saw') * env(.4, (0, 0), (.1, .12), (.4, 0)), 1)))
    desk.put('Belch', lay((0, croak(74, 1.5, .85), 1.1), (0, moving(1.7, [(0, 90), (.2, 220), (1, 120)], [(0, 1200), (.2, 6000), (1, 1000)]) * env(1.7, (0, 0), (.06, 1), (1.2, .8), (1.7, 0)), .9)), .21)
    pop = lambda f: thump(.4, f, .07, 4) + hiss(.4, 500, 7000) * fall(.4, .04); desk.put('Bang', room(lay((0, pop(120), .5), (.09, pop(130), .6), (.17, pop(110), .7), (.26, pop(62), 1.6), (.26, moving(1.2, [(0, 200), (1, 90)], [(0, 7000), (1, 600)]) * env(1.2, (0, 1), (1.2, 0)), 1)), .9, .25), .24)
    desk.put('Hic', croak(210, .22, .4), .12)
