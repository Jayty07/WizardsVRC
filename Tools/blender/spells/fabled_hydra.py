"""Fabled Hydra. It's all in the book: a pop-up book, five metres across, with a worm in it to tell the story. Cut one off and there are two. It's only card."""
from psxkit.shop import *

NAME = 'FabledHydra'
HUES = (C(.90, .26, .28), C(.96, .54, .20), C(.96, .80, .26), C(.40, .72, .34), C(.22, .68, .70), C(.30, .46, .88), C(.62, .36, .82))


def smooth(a, b, x):
    k = min(1., max(0., (x - a) / (b - a))); return k * k * (3 - 2 * k)


def card(s, b, P, m, z=0., c=(0, 0, 0), t=.022, edge='card'):
    """Something cut out: P, its outline, in x and y."""
    s.slab([tuple(p) for p in P], t, 'card', c=(c[0], c[1], c[2] + z), back=m, edge=edge, bone=b)


def brad(s, b, p, r=.030):
    s.blob(tuple(p), (r, r, r * .55), 'brad', n=9, k=4, bone=b)


def book():
    """Open on the floor; the spine's along z, at x 0. Its two halves are joints, along it. Text, borders, and a hole that somebody's eaten."""
    s = Sculpt('Book'); s.crease = 40; rng = np.random.RandomState(5); s.paint('hide', 'leather', C(.52, .16, .20)); s.paint('gold', 'gilt', C(1, .80, .36)); s.paint('paper', 'paper', C(.98, .93, .80)); s.paint('edge', 'paper', C(.86, .78, .62)); s.paint('ink', 'plain', C(.26, .18, .20), edge=0.); s.paint('red', 'plain', C(.82, .24, .26)); s.paint('blue', 'plain', C(.30, .46, .78)); s.paint('dark', 'plain', C(.10, .06, .08), edge=0.); s.paint('silk', 'cloth', C(.86, .24, .30)); W, D = 2.30, 1.52
    s.bone('Base', (0, 0, 0)); s.bone('Left', (0, .06, 0), 'Base'); s.bone('Right', (0, .06, 0), 'Base'); s.box((0, .035, 0), (.34, .07, 2 * D + .12), 'hide', bevel=.02, bone='Base'); s.sheet(lambda u, v: vec(.10 - .06 * v + .03 * math.sin(v * 5) + (u - .5) * .10, .205 - .16 * smooth(.0, .3, v) - .02 * v, D - .1 + .62 * v), 3, 7, .010, 'silk', bone='Base')
    for q, x in (('Left', -1), ('Right', 1)):
        s.box((x * (W / 2 + .06), .035, 0), (W + .12, .07, 2 * D + .14), 'hide', bevel=.022, bone=q); [s.box((x * (W + .04), .045, sg * (D - .02)), (.20, .085, .20), 'gold', bevel=.02, bone=q) for sg in (1, -1)]; top = lambda u: .20 + .055 * math.sin(min(1, u * 3.2) * math.pi / 2) - .10 * u ** 2.4 - (.10 * (1 - u / .06) if u < .06 else 0); U = [0, .02, .06, .14, .26, .42, .60, .78, .92, 1.]; s.rings([[(x * W * u, top(u), z) for u in U] + [(x * W, .075, z), (0, .075, z)] for z in (-D, D)], 'paper', cap0='edge', cap1='edge', bone=q); s.box((x * (W + .001), .118, 0), (.008, .070, 2 * D - .01), 'edge', bone=q); P = lambda u, z, o=.004: vec(x * W * u, top(u) + o, z)
        for a, b in (((.09, -1.38), (.93, -1.38)), ((.93, -1.38), (.93, 1.38)), ((.93, 1.38), (.09, 1.38)), ((.09, 1.38), (.09, -1.38))): s.tube([P(lerp(a[0], b[0], k), lerp(a[1], b[1], k)) for k in np.linspace(0, 1, 9)], .011, 'red', n=4, flat=(1.4, .5), bone=q)
        for k in range(13):                                                 # the lines nobody reads
            z = -1.12 + .185 * k; u0, u1 = (.15, .87)
            if q == 'Left' and k < 4: u0, u1 = (.15, .56)
            if q == 'Left' and 4 <= k <= 8: continue
            v = u0
            while v < u1: w = rng.uniform(.03, .085); s.tube([P(min(v + w * e, u1), z) for e in (0, .5, 1)], .0135, 'ink', n=3, flat=(1, .4), bone=q); v += w + .022
    P = lambda u, z, o=.004: vec(-W * u, .20 + .055 * math.sin(min(1, u * 3.2) * math.pi / 2) - .10 * u ** 2.4 + o, z); c = P(.745, -.84); s.box(tuple(c), (.46, .012, .52), 'blue', rot=(0, 0, 5), bone='Left'); [s.tube([c + [dx + r * math.cos(a), .014, dz + r * math.sin(a)] for a in np.linspace(a0, a1, 12)], w, 'gold', n=5, bone='Left') for dx, dz, r, a0, a1, w in ((0, 0, .15, -2.2, 2.6, .030), (.05, .02, .06, 0, TAU, .014), (-.10, .12, .05, 0, TAU, .012))]
    h = vec(-W * .52, .238, .42); s.rings([[tuple(h + [math.cos(a) * r * (1 + .10 * math.sin(a * 5)), y, math.sin(a) * r * (1 + .10 * math.cos(a * 4))]) for a in np.linspace(0, TAU, 17)[:-1]] for r, y in ((.150, -.004), (.150, .006))], 'dark', bone='Left'); s.tube([h + [math.cos(a) * .155 * (1 + .10 * math.sin(a * 5)), .006, math.sin(a) * .155 * (1 + .10 * math.cos(a * 4))] for a in np.linspace(0, TAU, 17)], .016, 'edge', n=5, bone='Left')
    return s


def leaf():
    """One page, by its edge at x 0, lying to the right (+x); it bends at three places."""
    s = Sculpt('Leaf'); s.paint('paper', 'paper', C(.98, .93, .80)); s.paint('ink', 'plain', C(.26, .18, .20), edge=0.); s.paint('red', 'plain', C(.82, .24, .26)); W, D = 2.20, 1.48; X = [0, .55, 1.10, 1.65]; [s.bone('Leaf%d' % k, (x, 0, 0), 'Leaf%d' % (k - 1) if k else None) for k, x in enumerate(X)]; bw = chain([(x, 0, 0) for x in X] + [(W, 0, 0)], ['Leaf0', 'Leaf1', 'Leaf2', 'Leaf3', 'Leaf3'], soft=.5); s.sheet(lambda u, v: vec(u * W, .0, (v - .5) * 2 * D), 12, 2, .012, 'paper', bone=bw); rng = np.random.RandomState(9)
    for sd in (1, -1):
        for k in range(12):
            z = -1.10 + .20 * k; v = .16
            while v < .86: w = rng.uniform(.04, .09); s.tube([(W * min(.88, v + w * e), sd * .008, z) for e in (0, .5, 1)], .012, 'ink', n=3, flat=(1, .4), bone=bw); v += w + .024
        [s.tube([vec(W * lerp(a[0], b[0], k), sd * .008, lerp(a[1], b[1], k)) for k in np.linspace(0, 1, 7)], .010, 'red', n=4, flat=(1.4, .5), bone=bw) for a, b in (((.08, -1.32), (.93, -1.32)), ((.93, -1.32), (.93, 1.32)), ((.93, 1.32), (.08, 1.32)))]
    return s


def castle():
    """Three cards, one behind another; each hinged on its bottom edge."""
    s = Sculpt('Castle'); s.crease = 20; s.paint('card', 'paper', C(.98, .95, .88)); [s.paint(n, 'plain', c, brush=.2) for n, c in (('wall', C(.84, .72, .60)), ('wall2', C(.72, .58, .52)), ('roof', C(.80, .30, .30)), ('roof2', C(.36, .46, .74)), ('door', C(.40, .26, .20)), ('tree', C(.36, .60, .36)), ('tree2', C(.52, .72, .38)), ('hill', C(.62, .76, .44)), ('light', C(1, .88, .50)), ('sky', C(.62, .80, .92)))]; s.paint('gold', 'gilt', C(1, .82, .38)); z = (-.62, -.16, .30); [s.bone('Layer%d' % k, (0, 0, z[k])) for k in range(3)]; sq = lambda x, y, w, h: [(x - w / 2, y), (x + w / 2, y), (x + w / 2, y + h), (x - w / 2, y + h)]
    def tower(b, x, w, h, wall, roof, zz):
        c = (0, 0, zz); card(s, b, sq(x, 0, w, h), wall, c=c); card(s, b, [(x - w * .70, h), (x + w * .70, h), (x, h + w * 1.35)], roof, z=.012, c=c); card(s, b, [(x - w * .16, h * .66), (x + w * .16, h * .66), (x + w * .16, h * .78), (x, h * .84), (x - w * .16, h * .78)], 'light', z=.016, c=c); s.tube([(x, h + w * 1.3, zz), (x, h + w * 1.3 + .20, zz)], .010, 'gold', n=5, bone=b); card(s, b, [(x, h + w * 1.3 + .20), (x + .19, h + w * 1.3 + .15), (x, h + w * 1.3 + .09)], 'gold', c=c, t=.012)
    card(s, 'Layer0', [(-1.75, 0), (1.75, 0), (1.6, .62), (1.0, .95), (.3, .80), (-.4, 1.05), (-1.1, .85), (-1.65, .55)], 'hill', z=-.03, c=(0, 0, z[0])); [tower('Layer0', x, w, h, 'wall2', r, z[0]) for x, w, h, r in ((-.55, .36, 1.35, 'roof2'), (.05, .42, 1.75, 'roof'), (.62, .34, 1.25, 'roof2'))]
    card(s, 'Layer1', [(-1.15, 0), (1.15, 0), (1.15, .62)] + [q for k in range(9) for q in ((1.15 - .2555 * k, .62), (1.15 - .2555 * k, .76), (1.15 - .2555 * k - .128, .76), (1.15 - .2555 * k - .128, .62))][:35] + [(-1.15, .62)], 'wall', c=(0, 0, z[1])); [tower('Layer1', x, .40, .98, 'wall', 'roof', z[1] + .012) for x in (-1.12, 1.12)]; card(s, 'Layer1', [(-.20, 0), (.20, 0), (.20, .34), (.13, .47), (0, .53), (-.13, .47), (-.20, .34)], 'door', z=.016, c=(0, 0, z[1])); [s.blob((sx * .07, .22, z[1] + .034), (.022, .022, .012), 'gold', n=8, k=4, bone='Layer1') for sx in (1, -1)]
    for x, h, m in ((-1.62, .62, 'tree'), (-1.30, .46, 'tree2'), (-.92, .34, 'tree'), (.98, .36, 'tree2'), (1.34, .52, 'tree'), (1.66, .40, 'tree2')): card(s, 'Layer2', [(x - .035, 0), (x + .035, 0), (x + .03, h * .4), (x - .03, h * .4)], 'door', c=(0, 0, z[2])); card(s, 'Layer2', [(x + math.cos(a) * h * .40 * (1 + .12 * math.cos(a * 5)), h * .72 + math.sin(a) * h * .42 * (1 + .12 * math.cos(a * 5))) for a in np.linspace(0, TAU, 21)[:-1]], m, z=.012, c=(0, 0, z[2]))
    card(s, 'Layer2', [(-1.80, -.0), (1.80, 0), (1.80, .07), (.9, .13), (0, .08), (-.9, .14), (-1.80, .08)], 'hill', z=.024, c=(0, 0, z[2])); return s


def hydra():
    """All card, and brass pins. The body's hinged at the bottom; seven necks, four lengths each, in the plane of it; 0's the page. Faces z."""
    s = Sculpt('Hydra'); s.crease = 20; s.paint('card', 'paper', C(.98, .95, .88)); s.paint('brad', 'gilt', C(1, .80, .34)); s.paint('body', 'plain', C(.24, .56, .46), brush=.22); s.paint('belly', 'plain', C(.90, .84, .54), brush=.2); s.paint('mark', 'plain', C(.14, .40, .38), brush=.15); s.paint('white', 'plain', C(1, 1, .97)); s.paint('ink', 'plain', C(.08, .06, .10), edge=0.); s.paint('tongue', 'plain', C(.94, .34, .42)); [s.paint('hue%d' % k, 'plain', c, brush=.2) for k, c in enumerate(HUES)]; s.bone('Body', (0, 0, 0)); s.bone('Tail0', (1.05, .22, -.05), 'Body'); s.bone('Tail1', (1.52, .34, -.05), 'Tail0'); s.bone('Tail2', (1.86, .66, -.05), 'Tail1')
    card(s, 'Body', [(-1.18, 0), (1.18, 0), (1.22, .30), (1.02, .60), (.72, .84), (.30, .96), (-.30, .96), (-.72, .84), (-1.02, .60), (-1.22, .30)], 'body', t=.030); card(s, 'Body', [(-.62, 0), (.62, 0), (.60, .30), (.42, .56), (0, .66), (-.42, .56), (-.60, .30)], 'belly', z=.018); [card(s, 'Body', [(-.58 * w, y), (.58 * w, y), (.56 * w, y + .024), (-.56 * w, y + .024)], 'mark', z=.034, t=.008, edge='mark') for y, w in ((.13, 1.02), (.26, 1.0), (.39, .82), (.51, .56))]
    for x, y in ((-.95, .22), (-.78, .42), (-.98, .44), (-.62, .64), (.95, .22), (.78, .42), (.98, .44), (.62, .64), (-.36, .78), (.36, .78), (0, .80)): card(s, 'Body', [(x + math.cos(a) * .075, y + math.sin(a) * .075) for a in np.linspace(math.pi, TAU, 8)], 'mark', z=.020, t=.010, edge='mark')
    [card(s, 'Body', [(x - .17, -.0), (x + .20, 0), (x + .22, .09), (x + .08, .17), (x - .10, .16)], 'body', z=.052) or [card(s, 'Body', [(x + d, 0), (x + d + .05, 0), (x + d + .025, .065)], 'white', z=.070, t=.010) for d in (.02, .09, .155)] for x in (-.88, .74)]
    T = [('Tail0', (1.00, .16), (1.52, .34), .17), ('Tail1', (1.52, .34), (1.86, .66), .12), ('Tail2', (1.86, .66), (1.92, 1.06), .08)]
    for b, p, q, w in T: p, q = np.array(p), np.array(q); d = (q - p) / np.linalg.norm(q - p); n = np.array([-d[1], d[0]]); card(s, b, [p + n * w, p - n * w, q - n * w * .62, q + d * .05, q + n * w * .62], 'body', c=(0, 0, -.05)); brad(s, b, (p[0], p[1], -.03))
    card(s, 'Tail2', [(1.92, 1.0), (2.10, 1.12), (1.96, 1.38), (1.78, 1.16)], 'hue0', c=(0, 0, -.04))
    for i in range(7):
        x0 = (i - 3) * .27; y0 = .74 - .035 * (i - 3) ** 2 / 2; z = (.075, -.075, .100, .130, -.100, .160, -.130)[i]; up = 'Body'; L = .27; w0 = .115; sg = -1 if i < 3 else 1; s.box((x0, y0, z / 2), (.075, .055, abs(z) + .02), 'card', bone='Body')
        for k in range(4):
            b = 'Neck%d' % (i * 4 + k); y = y0 + L * k; s.bone(b, (x0, y, z), up); up = b; w = w0 - .012 * k; card(s, b, [(x0 - w, y - .035), (x0 + w, y - .035), (x0 + w - .010, y + L), (x0, y + L + .045), (x0 - w + .010, y + L)], 'body', c=(0, 0, z + .003 * k)); card(s, b, [(x0 - w * .52 * sg, y + .02), (x0 - w * .95 * sg, y + .02), (x0 - (w - .008) * .95 * sg, y + L - .01), (x0 - w * .52 * sg, y + L - .01)], 'belly' if k % 2 else 'hue%d' % i, z=.016, c=(0, 0, z + .003 * k), t=.010); brad(s, b, (x0, y, z + .018 + .003 * k), .026)
        y = y0 + L * 4; b = 'Head%d' % i; s.bone(b, (x0, y, z + .012), up); j = 'Jaw%d' % i; s.bone(j, (x0 + sg * .03, y + .045, z + .012), b); X = lambda P: [(x0 + sg * p, y + q) for p, q in (P if sg > 0 else P[::-1])]
        card(s, b, X([(-.15, .02), (-.02, -.02), (.10, .05), (.44, .07), (.47, .13), (.40, .19), (.22, .22), (.12, .33), (-.04, .35), (-.17, .24), (-.20, .12)]), 'hue%d' % i, c=(0, 0, z + .014)); card(s, j, X([(-.04, .06), (.08, .04), (.40, .045), (.42, -.01), (.30, -.06), (.08, -.08), (-.06, -.02)]), 'hue%d' % i, c=(0, 0, z - .004)); [card(s, b, X([(p, .075), (p + .05, .075), (p + .025, .015)]), 'white', c=(0, 0, z + .030), t=.008) for p in (.17, .25, .33, .40)]; card(s, b, X([(-.10, .30), (-.02, .33), (-.16, .56), (-.22, .50)]), 'belly', c=(0, 0, z + .000)); card(s, b, X([(.00, .33), (.08, .31), (.03, .50), (-.03, .52)]), 'belly', c=(0, 0, z + .000))
        e = vec(x0 + sg * .07, y + .225, z + .030); s.rings([[tuple(e + [math.cos(a) * r, math.sin(a) * r, d]) for a in np.linspace(0, TAU, 15)[:-1]] for r, d in ((.062, 0), (.060, .010))], 'white', bone=b); s.blob(e + [sg * .018, -.004, .012], (.026, .030, .006), 'ink', n=9, k=4, bone=b); brad(s, b, (x0 + sg * .01, y + .055, z + .034), .024); s.blob((x0 + sg * .42, y + .145, z + .030), (.014, .010, .004), 'ink', n=6, k=3, bone=b)
    return s


def knight():
    """A paper one, on a paper stick. Faces z; one arm goes up and down."""
    s = Sculpt('Knight'); s.crease = 20; s.paint('card', 'paper', C(.98, .95, .88)); s.paint('brad', 'gilt', C(1, .80, .34)); [s.paint(n, 'plain', c, brush=.2) for n, c in (('steel', C(.74, .80, .88)), ('red', C(.86, .26, .28)), ('dark', C(.16, .14, .22)), ('pale', C(.92, .96, 1)))]; s.bone('Knight', (0, 0, 0)); s.bone('Sword', (-.10, .42, .02), 'Knight'); card(s, 'Knight', [(-.03, -.02), (.03, -.02), (.03, .16), (-.03, .16)], 'card', z=-.02); card(s, 'Knight', [(-.12, .14), (-.02, .14), (0, .24), (.02, .14), (.12, .14), (.13, .32), (.12, .50), (-.12, .50), (-.13, .32)], 'steel'); card(s, 'Knight', [(-.075, .22), (.075, .22), (.085, .48), (-.085, .48)], 'red', z=.014, t=.010); card(s, 'Knight', [(-.095, .50), (.095, .50), (.105, .62), (.07, .72), (-.07, .72), (-.105, .62)], 'steel', z=.012); card(s, 'Knight', [(-.075, .60), (.075, .60), (.075, .635), (-.075, .635)], 'dark', z=.026, t=.008); card(s, 'Knight', [(-.01, .71), (.03, .72), (.16, .80), (.22, .72), (.17, .88), (.04, .86)], 'red', z=-.006); card(s, 'Knight', [(.06, .24), (.20, .28), (.24, .44), (.16, .50), (.05, .46)], 'red', z=.030)
    card(s, 'Sword', [(-.08, .44), (-.13, .39), (-.23, .45), (-.20, .51)], 'steel', z=.030); card(s, 'Sword', [(-.235, .44), (-.195, .44), (-.195, .92), (-.215, .97), (-.235, .92)], 'pale', z=.040, t=.012); card(s, 'Sword', [(-.29, .52), (-.14, .52), (-.14, .555), (-.29, .555)], 'dark', z=.050, t=.012); brad(s, 'Sword', (-.10, .43, .045), .020); return s


def loose_head():
    s = Sculpt('Snipped'); s.crease = 20; s.paint('card', 'paper', C(.98, .95, .88)); s.paint('hue', 'plain', HUES[3], brush=.2); s.paint('white', 'plain', C(1, 1, .97)); s.paint('ink', 'plain', C(.08, .06, .10), edge=0.); s.paint('belly', 'plain', C(.90, .84, .54), brush=.2); card(s, None, [(-.31, -.13), (-.18, -.17), (-.06, -.10), (.28, -.08), (.31, -.02), (.24, .04), (.06, .07), (-.04, .18), (-.20, .20), (-.33, .09), (-.36, -.03)], 'hue'); [card(s, None, [(p, -.075), (p + .05, -.075), (p + .025, -.135)], 'white', z=.010, t=.008) for p in (.01, .09, .17, .24)]; card(s, None, [(-.26, .15), (-.18, .18), (-.32, .41), (-.38, .35)], 'belly', z=-.012); [s.tube([(-.09 + a, .075 + b, .018), (-.09 - a, .075 - b, .018)], .009, 'ink', n=4) for a, b in ((.035, .035), (.035, -.035))]; return s


def worm():
    """Who tells it. He comes up out of the hole; 0's the page."""
    s = Sculpt('Worm'); s.crease = 56; s.paint('hide', 'skin', C(.70, .84, .42)); s.paint('pale', 'skin', C(.94, .94, .70)); s.paint('dark', 'plain', C(.12, .10, .12), edge=0.); s.paint('white', 'glaze', C(1, 1, 1)); s.paint('gold', 'gilt', C(1, .80, .36)); s.paint('red', 'velvet', C(.84, .24, .28)); s.paint('mouth', 'plain', C(.60, .18, .24), edge=0.); s.paint('torn', 'paper', C(.86, .78, .62)); N = [0, .14, .28, .42, .56]; [s.bone('Ring%d' % k, (0, y, 0), 'Ring%d' % (k - 1) if k else None) for k, y in enumerate(N)]; s.bone('Jaw', (0, .585, .075), 'Ring4')
    for k in range(10): y = -.10 + .066 * k; s.blob((0, y, 0), (.105 - .002 * k, .048, .105 - .002 * k), 'hide' if k % 2 else 'pale', n=14, k=6, bone='Ring%d' % min(4, max(0, int((y + .07) / .14))))
    s.bone('Hole', (0, 0, 0)); s.tube([(math.cos(a) * .135 * (1 + .12 * math.sin(a * 5)), .006, math.sin(a) * .135 * (1 + .12 * math.cos(a * 4))) for a in np.linspace(0, TAU, 19)], .020, 'torn', n=5, bone='Hole'); [s.spike((math.cos(a) * .13, .006, math.sin(a) * .13), (math.cos(a) * .215, .035, math.sin(a) * .215), .036, 'torn', n=4, steps=1, flat=(1, .3), bone='Hole') for a in np.linspace(0, TAU, 10)[:-1]]
    s.blob((0, .655, .010), (.125, .125, .122), 'hide', n=16, k=10, bone='Ring4'); s.blob((0, .600, .085), (.055, .022, .040), 'mouth', n=10, k=5, bone='Ring4'); s.blob((0, .578, .085), (.055, .020, .040), 'hide', n=10, k=5, bone='Jaw'); [s.tube([(x * .05, .77, .0), (x * .075, .85, .015), (x * .10, .90, .04)], [.010, .008, .006], 'hide', n=5, bone='Ring4') or s.blob((x * .10, .91, .045), (.020, .020, .020), 'pale', n=8, k=5, bone='Ring4') for x in (1, -1)]
    for x in (1, -1): c = vec(x * .056, .685, .098); s.blob(c, (.042, .046, .030), 'white', n=12, k=7, bone='Ring4'); s.blob(c + [-x * .008, -.004, .028], (.014, .017, .008), 'dark', n=8, k=5, bone='Ring4'); s.tube([c + [math.cos(a) * .062, math.sin(a) * .062, .022] for a in np.linspace(0, TAU, 15)], .009, 'gold', n=5, bone='Ring4'); s.tube([c + [x * .060, .008, .018], (x * .125, .695, .03)], .006, 'gold', n=4, bone='Ring4')
    s.tube([(-.010, .69, .124), (.010, .69, .124)], .008, 'gold', n=4, bone='Ring4'); [s.spike((x * .008, .515, .100), (x * .085, .525, .085), .034, 'red', n=6, steps=1, flat=(1, .45), bone='Ring3') for x in (1, -1)]; s.blob((0, .515, .106), (.016, .018, .012), 'red', n=7, k=4, bone='Ring3'); return s


def plane():
    """What a page is for, in the end. Flies along z."""
    s = Sculpt('Plane'); s.crease = 10; s.paint('paper', 'paper', C(.98, .93, .80)); s.paint('body', 'plain', C(.24, .56, .46), brush=.22); s.paint('red', 'plain', C(.90, .26, .28)); q = .014
    for x in (1, -1):
        s.mesh([(0, 0, .75), (x * .52, .05, -.62), (0, .0, -.62), (0, -q, .75), (x * .52, .05 - q, -.62), (0, -q, -.62)], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], 'body'); s.mesh([(0, 0, .72), (0, 0, -.62), (x * .012, -.24, -.56), (x * q, 0, .72), (x * q, 0, -.62), (x * (q + .012), -.24, -.56)], [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], 'paper'); e = vec(x * .16, .030, .05); s.box(tuple(e), (.10, .010, .15), 'red', rot=(0, x * 14, x * 5))
    return s


def tome():
    """For whoever it's about: at 1 m's girth. Its spine's behind them; the halves close from the sides, along z."""
    s = Sculpt('Tome'); s.crease = 40; s.paint('hide', 'leather', C(.52, .16, .20)); s.paint('gold', 'gilt', C(1, .80, .36)); s.paint('paper', 'paper', C(.94, .87, .72)); s.paint('line', 'plain', C(.80, .70, .54), edge=0.); H, W, T = 2.14, 1.22, .56; b0 = -.64; s.bone('Spine', (0, 0, b0)); s.box((0, H / 2, b0 - .02), (2 * T + .10, H + .10, .09), 'hide', bevel=.03, bone='Spine'); [s.box((0, y, b0 - .065), (2 * T + .13, .07, .07), 'gold', bevel=.02, bone='Spine') for y in (.34, .86, 1.38, 1.86)]
    for q, x in (('HalfL', 1), ('HalfR', -1)):                              # (made .8 m apart, or the pages would be in the dark; the builder brings them together)
        A = x * .8; since = s.parts; s.bone(q, (x * T + A, 0, b0), 'Spine'); s.box((x * (T + .035), H / 2 + .0, b0 + W / 2 + .02), (.07, H + .10, W + .14), 'hide', bevel=.024, bone=q); s.box((x * (T / 2 + .003), H / 2, b0 + W / 2), (T - .006, H - .02, W), 'paper', bevel=.012, bone=q); [s.box((x * T * k / 14, H / 2, b0 + W + .002), (.006, H - .06, .006), 'line', bone=q) for k in range(1, 14)]; [s.box((x * T * k / 14, H - .008, b0 + W / 2), (.006, .006, W - .05), 'line', bone=q) for k in range(1, 14)]; [s.box((x * (T + .04), y, b0 + W + .03), (.095, .22, .22), 'gold', bevel=.022, bone=q) for y in (.06, H - .06)]; [s.box((x * -.002, .22 + .115 * k, b0 + .62), (.012, .022, .72 * (.55 if k == 15 else 1)), 'line', bone=q) for k in range(16)]; s.warp(lambda p, A=A: p + [A, 0, 0], since)
    return s


def make(shelf):
    shelf.put(book(), texels=512, ground=None); shelf.put(leaf(), texels=192, ground=None); shelf.put(castle(), texels=256, ground=None); shelf.put(hydra(), texels=384, ground=None); shelf.put(knight(), texels=96, ground=None); shelf.put(loose_head(), texels=48, ground=None); shelf.put(worm(), texels=128, ground=None); shelf.put(plane(), texels=48, ground=None); shelf.put(tome(), texels=192, ground=None)


def sounds(desk):
    rng = np.random.RandomState(19); rustle = lambda d, a, b: moving(d, [(0, a), (1, a * 1.4)], [(0, b), (.5, b * 1.5), (1, b)]) * env(d, (0, 0), (d * .4, 1), (d, 0)) * (1 + .6 * noise(d)); desk.put('Thump', room(lay((0, thump(.5, 66, .10, 1.7), 1), (0, hiss(.3, 200, 2600) * fall(.3, .07), .6)), .7, .3), .18); desk.put('Page', lay((0, rustle(.55, 700, 4200), 1), (.44, thump(.07, 170, .014, 1.4), .8)), .10); fwip = lambda f: lay((0, rustle(.12, f, f * 6), 1), (.09, thump(.05, f * .4, .010, 1.8), .9), (.10, hiss(.05, 1500, 7000) * fall(.05, .012), .5)); desk.put('Fwip', fwip(900), .12); desk.put('Fwips', lay((0, fwip(800), 1), (.13, fwip(1050), 1)), .12); desk.put('Pop', lay((0, tone(.09, (0, 260), (1, 760)) * env(.09, (0, 0), (.008, 1), (.09, 0)), 1), (.02, hiss(.05, 1200, 5000) * fall(.05, .012), .3)), .10); w = lambda d, f, v='ah': throat(d, [(0, f), (.4, f * 1.18), (1, f * .92)], v, breath=.10, size=.62) * env(d, (0, 0), (.02, 1), (d, 0)); desk.put('Ahem', lay((0, w(.09, 300), .8), (.14, w(.13, 280), 1)), .07)
    desk.put('Tale', lay(*[(t, w(d, f, v), 1) for t, d, f, v in ((0, .12, 330, 'ah'), (.14, .10, 370, 'eh'), (.26, .16, 350, 'oh'), (.46, .10, 330, 'ee'), (.58, .12, 392, 'ah'), (.72, .22, 370, 'oh'), (1.00, .10, 330, 'eh'), (1.12, .22, 300, 'ah'))]), .08); desk.put('Snip', lay((0, bell(2900, .18, (1, 2.3), half=.02), .6), (0, hiss(.06, 2500, 9000) * fall(.06, .012), 1), (.05, hiss(.05, 1500, 6000) * fall(.05, .010), .8)), .11); desk.put('Eek', w(.24, 620, 'ee'), .07); desk.put('Chomp', lay((0, thump(.06, 300, .010, 1.8), 1), (.0, rustle(.08, 900, 4000), .6), (.14, tone(.14, (0, 380), (1, 160)) * env(.14, (0, 0), (.02, 1), (.14, 0)), .9)), .13); kazoo = lambda f, d: np.sign(tone(d, (0, f * .8), (.2, f), (.8, f * .97), (1, f * .7), shake=.02, rate=9)) * moving(d, [(0, 300), (1, 400)], [(0, 1500), (.3, 3200), (1, 1500)]) * env(d, (0, 0), (.05, 1), (d - .1, .9), (d, 0)); desk.put('Roar', lay(*[(.03 * k, kazoo(f, .7 - .02 * k), .5) for k, f in enumerate((131, 156, 185, 208, 262, 311, 370))]), .12); desk.put('Fold', lay(*[(.115 * k, rustle(.11, 900 + 200 * k, 4000 + 400 * k), 1) for k in range(4)], (.44, thump(.05, 400, .010, 1.8), .6)), .11); desk.put('Fly', moving(1.0, [(0, 200), (.5, 500), (1, 250)], [(0, 1100), (.5, 2600), (1, 1200)]) * env(1.0, (0, 0), (.25, .9), (1.0, 0)), .09); desk.put('Bites', lay(*[(.075 * k, lay((0, thump(.05, 280 + 40 * (k % 3), .009, 1.8), 1), (0, rustle(.05, 1000, 5000), .5)), 1) for k in range(7)]), .13); desk.put('Slam', room(lay((0, thump(.7, 58, .13, 1.8), 1.2), (0, thump(.14, 190, .025, 1.7), 1), (0, hiss(.5, 200, 3800) * fall(.5, .10), .9)), 1.0, .3), .24); desk.put('Creak', moving(.5, [(0, 300), (1, 500)], [(0, 1400), (1, 2200)]) * env(.5, (0, 0), (.2, .7), (.5, 0)), .06); desk.put('Burp', throat(.42, [(0, 120), (.5, 96), (1, 80)], 'oh', breath=.25, growl=.7, size=1.8, rate=33) * env(.42, (0, 0), (.04, 1), (.32, .8), (.42, 0)), .12); desk.put('Clink', lay((0, bell(1480, .4, (1, 2.6, 4.2), half=.05), 1), (.13, bell(1480, .3, (1, 2.6), half=.04), .5), (.21, bell(1480, .3, (1, 2.6), half=.03), .3)), .09)
