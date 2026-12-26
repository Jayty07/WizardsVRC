"""Pyre Hawk. A watch-tower on a crag, its beacon cold. A hawk drops out of the sun, lands beside the beacon and lights it; goes once round the tower for
the look of the thing; climbs until it can't be seen, and comes straight down."""
from psxkit.shop import *

NAME = 'PyreHawk'


def hawk():
    s = Sculpt('Hawk'); s.about = True; s.crease = 45
    s.paint('down', 'fur', C(.78, .20, .08), len=.05); s.paint('breast', 'fur', C(1, .66, .24), len=.05); s.paint('long', 'leaf', C(.62, .10, .07), color2=C(1, .55, .14), veins=False, tip=.6); s.paint('longB', 'leaf', C(.46, .07, .09), color2=C(1, .42, .10), veins=False, tip=.6); s.paint('short', 'leaf', C(.92, .34, .10), color2=C(1, .80, .32), veins=False); s.paint('beak', 'plain', C(.98, .78, .26), edge=.4); s.paint('hook', 'plain', C(.24, .14, .14)); s.paint('shank', 'scales', C(.98, .70, .22), freq=30.); s.paint('claw', 'plain', C(.12, .09, .11)); s.paint('hide', 'fur', C(.40, .08, .08)); s.paint('mouth', 'plain', C(.70, .12, .10)); s.paint('fire', 'glow', C(1, .52, .10), hot=C(1, .95, .55), cool=C(.95, .16, .03))
    for n, up, at in (('Bob', None, (0, 0, 0)), ('Hips', 'Bob', (0, .82, .06)), ('Chest', 'Hips', (0, .95, -.12)), ('Neck', 'Chest', (0, 1.12, -.28)), ('Head', 'Neck', (0, 1.30, -.36)), ('Jaw', 'Head', (0, 1.335, -.44)), ('Tail', 'Hips', (0, .78, .34)), ('Eye', 'Head', (0, 1.40, -.50))):
        s.bone(n, at, up)
    s.tube(bend([(0, .74, .38), (0, .80, .10), (0, .94, -.14), (0, 1.12, -.28), (0, 1.30, -.36)], 9), even([.08, .215, .255, .185, .135]), 'down', n=12, bone=chain([(0, .78, .30), (0, .92, -.10), (0, 1.12, -.28), (0, 1.30, -.36)], ['Hips', 'Chest', 'Neck', 'Head'], soft=.4)); s.blob((0, .90, -.24), (.185, .25, .16), 'breast', n=10, k=6, rot=(24, 0, 0), bone='Chest')
    for i in range(5):                  # a bib of short feathers
        for j in range(4 - i % 2):
            x = (j - (3 - i % 2) / 2) * .105; y = 1.08 - .075 * i; s.slab([(-.055, .03), (.055, .03), (.040, -.10), (0, -.15), (-.040, -.10)], .012, 'short' if i % 2 else 'breast', c=(x, y, -.395 + .035 * i + abs(x) * .45), rot=(18 + 5 * i, x * -160, 0), bone='Chest')

    def quill(root, out, back, w, L, mat, bone, drop=.06, thick=.014):
        """A feather lying nearly flat: from root, out (to the side) and back."""
        d = vec(out, -drop, back); d /= np.linalg.norm(d); n = vec(0, 1, 0) - d * d[1]; n /= np.linalg.norm(n); k = np.cross(d, n); R = np.stack([k, d, n], 1)
        if np.linalg.det(R) < 0:
            R[:, 0] *= -1
        s.slab([(-w * .45, -.02), (w * .45, -.02), (w * .60, L * .5), (w * .42, L * .86), (0, L), (-w * .46, L * .82), (-w * .58, L * .45)], thick, mat, c=root, rot=R, bulge=thick * .4, bone=bone)
    for side, x in SIDES:
        S, E, W, T = vec(x * .15, 1.06, -.14), vec(x * .62, 1.22, -.24), vec(x * 1.14, 1.27, -.10), vec(x * 1.50, 1.20, .12); J = ['Wing' + side, 'Wing2' + side, 'Wing3' + side]; [s.bone(n, p, u) for n, p, u in zip(J, (S, E, W), ('Chest', J[0], J[1]))]; path = lambda u: curve([(0, S), (.34, E), (.74, W), (1, T)], u); s.tube(bend([S, E, W, T], 7), even([.10, .085, .062, .022]), 'down', n=8, bone=chain([S, E, W, T], J + ['Wing3' + side], soft=.3, root='Chest')); at = lambda u: J[0] if u < .30 else J[1] if u < .70 else J[2]
        for i in range(17):             # long ones: straight back by the body, fanning till they point past the wrist
            u = (i + .3) / 17; a = math.radians(4 + 84 * max(0, (u - .50) / .50) ** 1.2); L = lerp(.54, .60, u / .6) if u < .6 else lerp(.62, .92, math.sin((u - .6) / .4 * 2.0)); quill(path(u) + [0, -.012, 0], math.sin(a) * x, math.cos(a), .125, L, 'long' if i % 2 else 'longB', at(u), .05 + .05 * u)
        for i in range(14):
            u = (i + .3) / 14 * .97; a = math.radians(4 + 70 * max(0, (u - .50) / .50) ** 1.2); quill(path(u) + [0, .030, 0], math.sin(a) * x, math.cos(a), .115, .30, 'short', at(u), .03)
        for i in range(11):
            u = (i + .4) / 11 * .92; a = math.radians(4 + 55 * max(0, (u - .5) / .5)); quill(path(u) + [0, .055, -.01], math.sin(a) * x, math.cos(a), .10, .17, 'longB', at(u), .0)
        s.bone('Tip' + side, T + vec(x * .5, 0, .25), J[2])
        H, K, F = vec(x * .11, .76, .06), vec(x * .125, .50, -.06), vec(x * .125, .22, .05); L_ = ['Leg' + side, 'Shin' + side, 'Foot' + side]; [s.bone(n, p, u) for n, p, u in zip(L_, (H, K, F), ('Hips', L_[0], L_[1]))]; s.tube([H, K, lerp(K, F, .3)], [.115, .080, .045], 'down', n=8, bone=chain([H, K, F], L_, soft=.25)); s.tube([K, F, F - vec(0, .16, .0)], [.040, .030, .034], 'shank', n=6, bone=chain([H, K, F], L_, soft=.2)); f = vec(x * .125, .055, .05)
        for q in (-38, 0, 38, 180):
            a = math.radians(q); d = vec(math.sin(a), 0, -math.cos(a)); k = .75 if q == 180 else 1; s.tube([f + [0, .02, 0], f + d * .10 * k + [0, .030, 0], f + d * .19 * k], [.030, .030, .022], 'shank', n=5, bone=L_[2]); s.spike(f + d * .18 * k + [0, .012, 0], f + d * .28 * k + [0, -.045, 0], .022, 'claw', n=5, steps=2, bone=L_[2], curl=(0, .02, 0))
    for i in range(9):                  # a tail like a hand of cards
        a = math.radians(-44 + 11 * i); quill(vec(math.sin(a) * .05, .765 + .012 * (i % 2), .36), math.sin(a), math.cos(a), .13, .74 - .12 * abs(i - 4) / 4, 'long' if i % 2 else 'longB', 'Tail', .10)
    # a hard flat-browed head, a hook of a beak that opens, and a crest that's alight
    along(s, [(-.18, 1.36, .07, .07, .07), (-.25, 1.385, .145, .125, .12), (-.38, 1.395, .160, .125, .11), (-.49, 1.380, .125, .090, .075), (-.555, 1.365, .075, .055, .045)], 'down', n=12, bone='Head'); along(s, [(-.52, 1.368, .062, .060, .028), (-.60, 1.372, .052, .052, .022), (-.68, 1.350, .036, .036, .030)], 'beak', n=9, bone='Head'); s.spike((0, 1.365, -.665), (0, 1.235, -.735), .036, 'hook', n=6, steps=2, bone='Head', curl=(0, .0, -.03)); along(s, [(-.47, 1.325, .058, .012, .026), (-.58, 1.325, .044, .010, .022), (-.67, 1.322, .016, .006, .010)], 'beak', n=8, bone='Jaw'); s.blob((0, 1.337, -.55), (.040, .010, .085), 'mouth', n=7, k=3, bone='Head')
    eyes(s, (.108, 1.415, -.475), .040, (1, .84, .16), lid=.85, bone='Head', out=.55, tilt=20)
    for x in (-1, 1):
        s.box((x * .098, 1.462, -.465), (.10, .032, .15), 'hide', rot=(10, x * 14, -x * 26), bevel=.01, bone='Head')
    for i, (y, z, h) in enumerate(((1.49, -.44, .22), (1.505, -.36, .30), (1.49, -.28, .34), (1.45, -.21, .30), (1.38, -.17, .24))):
        for x in ((0,) if i % 2 == 0 else (-.055, .055)):
            s.spike((x, y - .03, z), (x * 2.4, y + h * .62, z + h), .050, 'fire', n=5, steps=3, bone='Head', curl=(0, .05, -.03))
    return s


def flying(s):
    r = Reel(s, dict(Stoop=1.9, Blaze=5.0, Perch=2.4, Strike=2.3, Away=2.0), loops=('Perch',), legs=dict(L=('LegL', 'ShinL', 'FootL'), R=('LegR', 'ShinR', 'FootR')))
    # a wing: how far shut (0 spread, 1 folded along its side), and how high its arm is held
    fold = lambda c, kv: (c.both('Wing', ry=[(t, 58 * k) for t, k in kv], rz=[(t, -26 * k) for t, k in kv]), c.both('Wing2', ry=[(t, -128 * k) for t, k in kv]), c.both('Wing3', ry=[(t, 134 * k) for t, k in kv]))

    def beat(c, n, far, e=None):        # wings beating: the wrist after the shoulder, its body rising on the downstroke
        c.wboth('Wing', e, rz=(far, n, 0, 6)); c.wboth('Wing2', e, rz=(far * .55, n, -.14, -4)); c.wboth('Wing3', e, rz=(far * .6, n, -.27, -4)); c.w('Bob', e, y=(.07, n, .42))
    a = r['Stoop']; fold(a, [(0, .62), (.44, .66), (.58, -.05), (.84, 0), (1, 1)]); a.k('Bob', rx=[(0, 74), (.46, 70), (.60, -34), (.76, -18), (.88, 0)]); beat(a.during(.58, .90), 2.0, 44, [(0, 0), (.2, 1), (.7, .8), (1, 0)]); a.both('Leg', rx=[(0, 74), (.46, 74), (.62, -40), (.76, -8), (.84, 0)]); a.both('Shin', rx=[(0, 40), (.5, 40), (.64, 10), (.8, 0)]); a.k('Tail', rx=[(0, 0), (.5, 0), (.60, 44), (.78, 24), (.92, 0)]); a.k('Head', rx=[(0, -60), (.46, -56), (.62, 30), (.80, 10), (1, 0)]); a.air([(0, 1), (.76, 1), (.82, 0)]); a.k('Hips', y=[(.78, 0), (.84, -.12), (.94, 0)])
    # it ruffles, looks at you first with one eye, then the other; screams with its wings wide (1.0 s); then off and once round (2.0 to 3.9 s), and down, mantling
    b = r['Blaze']; fold(b, [(0, 1), (.13, 1), (.18, -.04), (.33, 0), (.36, .20), (.39, .0), (.86, 0), (1, .22)]); b.k('Head', ry=[(0, 0), (.03, 38), (.06, 38), (.085, -34), (.12, -34), (.15, 0)], rz=[(0, 0), (.04, 14), (.10, -12), (.14, 0)], rx=[(.12, 0), (.16, 20), (.20, -34), (.32, -30), (.36, 10), (.40, 0), (.78, 0), (.86, 16), (.94, -14), (1, -4)]); b.k('Neck', rx=[(.12, 0), (.16, 18), (.20, -16), (.32, -14), (.38, 0), (.84, 10), (.94, -6), (1, 0)]); b.k('Jaw', rx=[(.18, 0), (.20, 34), (.32, 32), (.35, 0), (.87, 0), (.90, 28), (.97, 24), (1, 0)]); b.during(.19, .34).w('Head', env=[(0, 0), (.1, 1), (.9, 1), (1, 0)], rz=(3, 9)); b.during(.02, .12).w('Chest', env=[(0, 0), (.5, 1), (1, 0)], rz=(5, 5))
    b.both('Wing', rz=[(.14, 0), (.20, 44), (.32, 40), (.36, 52), (.40, 0), (.80, 0), (.88, 30), (1, 26)]); b.k('Hips', y=[(.33, 0), (.365, -.14), (.40, .06), (.80, 0), (.85, -.12), (.92, 0)]); beat(b.during(.38, .60), 4, 42, [(0, .6), (.1, 1), (.85, 1), (1, .2)]); beat(b.during(.60, .72), 1, 10, [(0, 0), (.5, 1), (1, 0)]); beat(b.during(.72, .86), 2, 44, [(0, .2), (.3, 1), (.7, 1), (1, 0)]); b.k('Bob', rx=[(.38, 0), (.42, 16), (.70, 10), (.76, -30), (.82, -16), (.86, 0)], rz=[(.40, 0), (.46, -24), (.70, -24), (.77, 0)]); b.both('Leg', rx=[(.39, 0), (.44, 78), (.72, 78), (.78, -30), (.83, 0)]); b.k('Tail', rx=[(.39, 0), (.44, -8), (.72, -4), (.77, 40), (.85, 0)]); b.air([(.37, 0), (.40, 1), (.80, 1), (.84, 0)])
    i = r['Perch']; fold(i, [(0, .22), (.5, .30), (1, .22)]); i.both('Wing', rz=[(0, 26), (.5, 20), (1, 26)]); i.w('Chest', rx=(2, 2)); i.k('Head', ry=[(0, 0), (.12, 22), (.40, 22), (.50, -18), (.84, -18), (.94, 0), (1, 0)], rx=-4)
    # up (to .48), over, and down with its wings shut (.50 to .90); talons out at the last
    t = r['Strike']; fold(t, [(0, .22), (.05, .5), (.09, 0), (.44, 0), (.54, .66), (.88, .70), (.93, -.04), (1, 0)]); t.k('Hips', y=[(0, 0), (.05, -.16), (.09, .05), (.14, 0)]); beat(t.during(.08, .46), 6, 50, [(0, 1), (.8, 1), (1, .3)]); t.k('Bob', rx=[(0, 0), (.10, -40), (.40, -56), (.50, 10), (.58, 82), (.88, 84), (.94, -30), (1, -52)]); t.k('Head', rx=[(0, -4), (.1, 20), (.42, 30), (.54, -40), (.88, -60), (.95, 30), (1, 40)]); t.both('Leg', rx=[(.08, 0), (.14, 78), (.86, 78), (.92, -58), (1, -66)]); t.both('Shin', rx=[(.86, 0), (.93, 20), (1, 26)]); t.k('Tail', rx=[(.1, 0), (.2, -10), (.88, 0), (.94, 46), (1, 50)]); t.k('Jaw', rx=[(.86, 0), (.91, 34), (1, 36)]); t.air([(.06, 0), (.10, 1), (1, 1)]); t.both('Wing', rz=[(0, 26), (.08, 40), (.12, 0), (.90, 0), (.95, 46), (1, 56)])
    l = r['Away']; beat(l, 6, 46, [(0, 1), (.62, 1), (.80, .15), (1, .15)]); l.k('Bob', rx=[(0, -52), (.18, 8), (.5, 4), (1, -10)], rz=[(.3, 0), (.52, -34), (.72, 0)]); l.both('Leg', rx=[(0, -66), (.16, 78), (1, 78)]); l.k('Tail', rx=[(0, 50), (.16, 0)]); l.k('Head', rx=[(0, 40), (.2, 0), (.5, 0)], ry=[(.40, 0), (.52, -30), (.70, 0)]); l.k('Jaw', rx=[(0, 36), (.12, 0), (.52, 0), (.57, 30), (.66, 0)]); l.air(1)
    return r.after('Blaze', 'Stoop').into('Blaze', 'Perch').like('Strike', 'Perch').after('Away', 'Strike', seconds=.12)


def tower():
    s = Sculpt('Tower'); s.crease = 46; rng = np.random.RandomState(12)
    s.paint('wall', 'masonry', C(.58, .47, .44), size=(.30, .14)); s.paint('slab', 'stone', C(.66, .56, .52)); s.paint('crag', 'stone', C(.38, .30, .33), crack=5.); s.paint('cragB', 'stone', C(.46, .36, .37), crack=6.); s.paint('iron', 'metal', C(.28, .27, .33)); s.paint('brass', 'metal', C(.96, .72, .30)); s.paint('coal', 'stone', C(.13, .11, .13)); s.paint('cloth', 'cloth', C(.78, .16, .10)); s.paint('gold', 'cloth', C(1, .80, .32)); s.paint('oak', 'wood', C(.42, .27, .17)); s.paint('dark', 'plain', C(.08, .06, .08)); s.paint('fire', 'glow', C(1, .54, .12), hot=C(1, .96, .6), cool=C(.95, .2, .04)); s.paint('heath', 'foliage', C(.42, .34, .24)); s.paint('rope', 'rope', C(.74, .60, .38))
    s.bone('Crag', (0, 0, 0)); s.bone('Keep', (0, 0, 0))
    for i in range(17):                 # a heap of split rock
        a = i * 2.4; r = 1.95 * math.sqrt((i + .6) / 17); h = lerp(.95, .22, r / 1.95) * (.8 + .4 * rng.rand()); w = .52 + .16 * rng.rand(); p = vec(math.sin(a) * r, 0, math.cos(a) * r); s.box(p + [0, h * .42, 0], (w, h, w * .9), 'crag' if i % 2 else 'cragB', rot=(10 * rng.randn(), 60 * rng.rand(), 8 * rng.randn()), bevel=.07, taper=(.62, .66), bone='Crag')
    for i in range(7):
        a = i * 2.1 + .5; r = 1.55 + .3 * rng.rand(); s.blob((math.sin(a) * r, .16, math.cos(a) * r), (.20, .15, .18), 'heath', n=7, k=4, bone='Crag')
    s.loft([((0, .20, 0), .80, .80), ((0, .75, 0), .66, .66), ((0, 2.05, 0), .56, .56), ((0, 2.16, 0), .72, .72), ((0, 2.28, 0), .84, .84)], 'wall', n=13, bone='Keep'); s.loft([((0, 2.27, 0), .90, .90), ((0, 2.36, 0), .90, .90), ((0, 2.37, 0), .2, .2)], 'slab', n=13, bone='Keep')
    for i in range(9):                  # battlements, open in front where it lands
        a = math.radians(70 + 27.5 * i); s.box((math.sin(a) * .80, 2.50, math.cos(a) * .80), (.25, .30, .15), 'slab', rot=(0, math.degrees(a), 0), bevel=.02, bone='Keep')
    for i in range(12):                 # steps up the outside of it
        a = math.radians(-150 + 23 * i); y = .42 + .148 * i; r = curve([(.2, .80), (.75, .66), (2.05, .56)], y); s.box((math.sin(a) * (r + .15), y, math.cos(a) * (r + .15)), (.27, .075, .40), 'slab', rot=(0, math.degrees(a), 0), bevel=.012, bone='Keep'); s.tube([(math.sin(a) * (r + .30), y, math.cos(a) * (r + .30)), (math.sin(a) * (r + .30), y + .40, math.cos(a) * (r + .30))], .013, 'iron', n=4, bone='Keep')
    s.tube([vec(math.sin(math.radians(-150 + 23 * i)) * (curve([(.2, .80), (.75, .66), (2.05, .56)], .42 + .148 * i) + .30), .82 + .148 * i, math.cos(math.radians(-150 + 23 * i)) * (curve([(.2, .80), (.75, .66), (2.05, .56)], .42 + .148 * i) + .30)) for i in range(12)], .016, 'rope', n=4, bone='Keep')
    for a, y in ((0, 1.05), (180, 1.5), (95, 1.62)):
        q = math.radians(a); r = curve([(.2, .80), (.75, .66), (2.05, .56)], y); s.box((math.sin(q) * (r + .0), y, math.cos(q) * (r + .0)), (.10, .34, .05), 'dark', rot=(0, a, 0), bone='Keep')
    c = vec(0, 2.36, -.38); s.bone('Beacon', c, 'Keep')         # the beacon: an iron basket on a post, laid ready
    s.tube([c, c + [0, .52, 0]], .045, 'iron', n=7, bone='Beacon'); [s.tube([c + [math.sin(a) * .24, 0, math.cos(a) * .24], c + [0, .30, 0]], .020, 'iron', n=4, bone='Beacon') for a in (0, 2.1, 4.2)]
    for y, R in ((.50, .13), (.72, .25), (.96, .33)):
        s.ringtube(c + [0, y, 0], R, .020, 'iron', n=13, k=4, rot=(90, 0, 0), bone='Beacon')
    for i in range(9):
        a = TAU * i / 9; d = vec(math.sin(a), 0, math.cos(a)); s.tube([c + [0, .48, 0], c + d * .13 + [0, .50, 0], c + d * .25 + [0, .72, 0], c + d * .33 + [0, .96, 0], c + d * .37 + [0, 1.08, 0]], [.018, .018, .018, .016, .006], 'iron', n=4, bone='Beacon')
    for i in range(12):
        a = i * 2.4; r = .20 * math.sqrt(i / 12); s.blob(c + [math.sin(a) * r, .70 + .10 * (1 - i / 12), math.cos(a) * r], .085, 'coal', n=6, k=4, bone='Beacon')
    s.bone('Fire', c + [0, .70, 0], 'Beacon')
    for i in range(10):
        a = TAU * i / 9; r = .17 if i < 9 else 0; s.spike(c + [math.sin(a) * r, .72, math.cos(a) * r], c + [math.sin(a) * r * .5, 1.25 + .16 * ((i * 5) % 4), math.cos(a) * r * .5], .11, 'fire', n=6, steps=3, bone='Fire', curl=(.03 * (-1) ** i, 0, .03))
    b = vec(.86, 2.30, .28); s.bone('Arm', b, 'Keep'); s.tube([b, b + [.18, .52, .06], b + [.40, .62, .10]], [.034, .030, .024], 'oak', n=6, bone='Arm'); g = b + vec(.38, .60, .10); s.bone('Bell', g, 'Arm'); s.tube([g, g + [0, -.07, 0]], .014, 'iron', n=4, bone='Bell'); s.loft([(g + [0, -.06, 0], .03, .03), (g + [0, -.09, 0], .085, .085), (g + [0, -.22, 0], .105, .105), (g + [0, -.29, 0], .150, .150), (g + [0, -.27, 0], .11, .11)], 'brass', n=11, bone='Bell'); s.tube([g + [0, -.10, 0], g + [0, -.31, 0]], [.010, .010], 'iron', n=4, bone='Bell'); s.blob(g + [0, -.32, 0], .030, 'iron', n=6, k=4, bone='Bell')
    f = vec(-.88, 2.62, .12); s.bone('Spar', f, 'Keep'); s.tube([f + [.12, -.03, 0], f + [-.62, .16, .06]], [.026, .018], 'oak', n=6, bone='Spar'); s.bone('Banner', f + [-.32, .06, .03], 'Spar'); s.sheet(lambda u, v: f + vec(-.10 - .46 * u, .03 + .118 * u - .95 * (1 - v) + (.16 * abs(u * 2 - 1) if v < .01 else 0), .012 + .046 * u + .03 * math.sin((1 - v) * 6)), 4, 6, .012, 'cloth', edge='gold', bone='Banner'); s.spike(f + [-.33, -.52, .055], f + [-.33, -.12, .055], .10, 'gold', n=6, steps=3, flat=(1, .15), bone='Banner', curl=(.03, 0, 0))
    return s


def make(shelf):
    shelf.put(hawk(), tall=1.75, texels=256, reel=flying); shelf.put(tower(), texels=384)


def sounds(desk):
    scream = lambda d, k: lay((0, throat(d, [(0, 900 * k), (.12, 1900 * k), (.6, 1650 * k), (1, 1000 * k)], 'ee', breath=.7, growl=.35, size=.5, rate=47) * env(d, (0, 0), (.04, 1), (d * .7, .8), (d, 0)), 1), (0, tone(d, (0, 1800 * k), (.15, 3100 * k), (1, 2100 * k), shake=.03, rate=23) * env(d, (0, 0), (.05, .5), (d, 0)), .5))
    desk.put('Scream', room(scream(1.3, 1), 1.2, .3)); desk.put('Cry', room(scream(.7, 1.12), 1.4, .4), .13)
    flap = lambda: moving(.3, [(0, 80), (.4, 160), (1, 70)], [(0, 600), (.4, 1500), (1, 400)]) * env(.3, (0, 0), (.10, 1), (.3, 0)); desk.put('Wings', lay(*[(.27 * i, flap(), .8 + .05 * i) for i in range(7)]), .15)
    desk.put('Light', lay((0, thump(.7, 60, .14), 1), (0, moving(1.4, [(0, 100), (.2, 300), (1, 120)], [(0, 1200), (.2, 5000), (1, 900)]) * env(1.4, (0, 0), (.06, 1), (1.4, 0)), 1)))
    desk.put('Dive', moving(1.1, [(0, 250), (1, 1800)], [(0, 900), (1, 8000)]) * env(1.1, (0, .05), (.95, 1), (1.1, .2)) + .5 * tone(1.1, (0, 300), (1, 1250)) * env(1.1, (0, 0), (.95, .8), (1.1, 0)), .2)
    desk.put('Strike', room(lay((0, thump(.9, 52, .2, 3), 1.4), (0, hiss(1.2, 300, 7000) * fall(1.2, .12), 1), (.02, scream(.5, 1.2), .3)), .9, .25), .24); desk.put('Bell', room(bell(610, 2.4, (1, 2.0, 2.4, 3.0, 4.5, 5.3), half=.6), 1.0, .25), .13)
