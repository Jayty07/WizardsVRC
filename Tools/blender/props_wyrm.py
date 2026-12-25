"""The Sunfire Wyrm (spell 111; family Wyrm): an eastern dragon in fire colours, long, wingless, antlered, whiskered, its mane and the crest down its back alight. Original art, made for this world.

Five parts, each looking along +Z, Y up, for a dragon of size 1 (Scripts/SunfireWyrm.cs flies them, WizardsVRCSceneBuilder.Wyrm.cs puts them together, Tools/make_sunfire_wyrm.py has the measures):
    Head         its pivot at the back of the skull; Jaw: its pivot at its hinge, (0, -.085, .2) in the head
    Segment      a length of body, radius .5 and 1 long: the game scales it to .54 across and .59 along and sets them .38 apart, so each one's back edge (at -Z) lies over the front of the next like a scale
    SegmentLegs  the same with a pair of legs; Tail: the last of them, drawn out to a tuft of flame"""
import math

import numpy as np

from props import prop
from psxkit.paint import C, mix, noise, ss
from psxkit.sculpt import bend, lerp, vec

F = 'Wyrm'
TAU = math.tau


def paints(s):
    s.paint('hide', 'scales', C(.86, .20, .10), freq=15.0, axis=2); s.paint('brow', 'scales', C(.52, .09, .10), freq=20.0, axis=2); s.paint('plate', 'plain', C(1.0, .82, .46), brush=.25); s.paint('horn', 'plain', C(1.0, .88, .62), brush=.3); s.paint('gold', 'metal', C(1.0, .76, .30)); s.paint('tooth', 'plain', C(1.0, .97, .86)); s.paint('claw', 'plain', C(1.0, .92, .70), brush=.2)
    s.paint('maw', 'plain', C(.46, .06, .08), brush=.3); s.paint('tongue', 'plain', C(.92, .26, .30), brush=.2); s.paint('dark', 'plain', C(.14, .03, .05)); s.paint('eye', 'glow', C(1.0, .84, .24), hot=C(1, 1, .86)); s.paint('fire', 'glow', C(1, .6, .2)); s.paint('sun', 'glow', C(1.0, .80, .30), hot=C(1, .97, .76))

    def burn(T, names):          # fire: white at its root, through gold and orange to a red tip, the edges of it licking up and down
        m = T.mat == names.index('fire'); t = T.st[m, 1] + .30 * (noise(T.P[m], 17.0, 3) - .5) + .10 * (T.ao[m] < .5); c = np.full((m.sum(), 3), C(1, .98, .84))
        for at, k in ((.16, C(1, .88, .40)), (.36, C(1, .62, .16)), (.58, C(.95, .32, .07)), (.82, C(.72, .10, .06))): c[t > at] = k
        T.rgb[m] = c; T.glow[m] = np.clip(1.05 - .45 * t, .45, 1)
        h = T.mat == names.index('hide'); up = T.N[h, 1]; T.rgb[h] = T.rgb[h] * mix(mix(np.full((h.sum(), 3), C(1, 1, 1)), C(.62, .40, .52), ss(.45, .95, up)), C(1.16, 1.75, 1.35), ss(.05, .75, -up))          # wine-dark along the back, orange below
        p = T.mat == names.index('plate'); y = (T.P[p, 2] * 6.5) % 1; T.rgb[p] = T.rgb[p] * np.where(y < .16, .62, np.where(y < .32, .84, 1.0))[:, None]          # belly plates
    s.decal(burn)


def tongue(s, a, b, r, curl=(0, 0, 0), flat=(1.0, .34), n=5, k=4, up=(0, 1, .01), m='fire'):
    """A lick of flame from a to b: narrow at its root, broad at a third, drawn out to nothing, bowed by curl."""
    a, b, c = vec(*a), vec(*b), vec(*curl); s.tube([lerp(a, b, t) + c * 4 * t * (1 - t) + c * .5 * math.sin(t * TAU) for t in np.linspace(0, 1, k + 1)], [r * (.55 + 1.5 * t) * (1 - t) ** .75 * 1.25 if t < 1 else .001 for t in np.linspace(0, 1, k + 1)], m, n=n, flat=flat, up=up, crease=30)


def scute(s, legs=False):
    """A length of body: tucked in at the front, flaring to a free edge behind, a keel along its back, broad plates under it."""
    n = 12; A = np.arange(n) * TAU / n; V = lambda z, q, lip=0: [vec(math.sin(a) * .5 * q, (math.cos(a) * .485 * q if math.cos(a) > -.62 else -.30 * q - .10 * q * (-math.cos(a) - .62) / .38) + (.045 if k == 0 else 0) * q, z + (.055 * abs(math.cos(a * 3.5)) if lip else 0)) for k, a in enumerate(A)]
    R = [V(.50, .72), V(.24, .90), V(-.16, 1.01), V(-.50, 1.12, 1), V(-.44, .92, 1)]; low = [k for k in range(n) if math.cos(A[k] + math.pi / n) < -.55]
    for m, K in (('plate', low), ('hide', [k for k in range(n) if k not in low])):
        P, f, st, at = [], [], [], {}
        def pt(i, k):
            if (i, k % n) not in at: at[i, k % n] = len(P); P.append(R[i][k % n])
            return at[i, k % n]
        for i in range(len(R) - 1):
            for k in K: f.append((pt(i, k), pt(i, k + 1), pt(i + 1, k + 1), pt(i + 1, k))); st.append([(k / n, i / 4), ((k + 1) / n, i / 4), ((k + 1) / n, (i + 1) / 4), (k / n, (i + 1) / 4)])
        j = len(s.f); s.mesh(np.array(P), f, m, st=st, orient=False, crease=36); s.floose[j:] = [False] * (len(s.f) - j)
    s.rings([V(-.44, .92), V(-.36, .02)], 'dark', cap0=False, cap1=False)
    for q in (-1, 1):          # a row of horn along each flank, and the mark of the sun
        s.spike((q * .47, .16, .02), (q * .70, .24, -.44), .075, 'gold', n=4, steps=1); s.blob((q * .488, -.06, -.12), (.03, .11, .11), 'sun', n=6, k=2, crease=20)
    tongue(s, (0, .44, .12), (0, .92, -.42), .19, (0, .06, .10), flat=(.30, 1.0), n=4, k=3); tongue(s, (0, .47, -.16), (0, 1.16, -.86), .22, (0, .08, .14), flat=(.30, 1.0), n=4, k=3)


def leg(s, q):
    s.tube(bend([(q * .34, -.06, .10), (q * .60, -.20, .02), (q * .90, -.52, -.30), (q * .96, -.80, -.12), (q * .95, -1.04, .08)], 8), [.24, .27, .25, .19, .15, .135, .115, .10, .115], 'hide', n=8); s.blob((q * .95, -1.10, .16), (.17, .11, .20), 'hide', n=8, k=4)
    for x, z in ((-.13, .20), (.02, .26), (.17, .18)):
        a = vec(q * .95 + x, -1.10, .20 + z * .5); s.tube([vec(q * .95 + x * .5, -1.07, .20), a + (x * .3, .02, .08), a + (x * .5, -.06, .18)], [.07, .075, .055], 'hide', n=6); s.spike(a + (x * .5, -.04, .18), a + (x * .8, -.20, .34), .05, 'claw', n=4, steps=2, curl=(0, .035, .02))
    s.spike((q * .95, -1.08, .02), (q * .96, -1.18, -.20), .055, 'claw', n=4, steps=2, curl=(0, .04, 0))
    for y, z, l, r in ((-.42, -.34, .60, .12), (-.56, -.30, .48, .10), (-.70, -.20, .36, .08)): tongue(s, (q * .90, y, z), (q * (.98 + .16 * l), y + .38 * l, z - l), r, (q * .03, .05, 0), flat=(.34, 1.0), k=3)
    s.blob((q * .47, -.02, .02), (.13, .25, .27), 'brow', n=8, k=4)          # the shoulder


@prop(F, 128, ground=None)
def Segment(s):
    paints(s); scute(s)


@prop(F, 128, ground=None)
def SegmentLegs(s):
    paints(s); scute(s); [leg(s, q) for q in (-1, 1)]


@prop(F, 64, ground=None)
def Tail(s):
    paints(s); n = 10; A = np.arange(n) * TAU / n; V = lambda z, q: [vec(math.sin(a) * q, math.cos(a) * q * (.96 if math.cos(a) > -.6 else .80), z) for a in A]; R = [V(z, q) for z, q in ((.50, .150), (.30, .185), (.05, .165), (-.24, .125), (-.52, .085), (-.80, .050), (-1.02, .030))]; s.rings(R, 'hide', cap0='dark', crease=36)
    for z, h, r in ((.22, .34, .11), (-.10, .32, .10), (-.42, .26, .08), (-.70, .20, .06)): tongue(s, (0, .10 + .06 * z, z), (0, .10 + h, z - .62 * h - .22), r, (0, .03, .06), flat=(.30, 1.0), k=3)
    for a, l, r, w in ((0, 1.60, .30, .20), (52, 1.25, .24, .32), (-52, 1.25, .24, .32), (108, .95, .20, .34), (-108, .95, .20, .34), (180, 1.10, .20, .18)):          # the tuft
        x, y = math.sin(math.radians(a)), math.cos(math.radians(a)); tongue(s, (.02 * x, .02 * y, -.74), (w * 1.5 * x, w * 1.5 * y + .16, -.80 - l), r, (w * x * .6, w * y * .6, 0), flat=(.34, 1.0) if abs(x) < .5 else (1.0, .34), k=5)


@prop(F, 128, ground=None, colours=48)
def Head(s):
    paints(s); n = 14
    def ring(z, cy, w, up, dn, p=2.3):
        out = []
        for k in range(n):
            a = k * TAU / n + math.pi / n; c, d = math.sin(a), math.cos(a); out.append(vec(w * math.copysign(abs(c) ** (2 / p), c), cy + (up if d > 0 else dn) * math.copysign(abs(d) ** (2 / p), d), z))
        return out
    Z = [(-.16, .02, .135, .135, .12), (-.02, .04, .215, .205, .17), (.14, .07, .270, .235, .175), (.28, .08, .245, .200, .15), (.40, .065, .190, .135, .105), (.54, .050, .158, .098, .085), (.70, .052, .160, .096, .085), (.83, .066, .186, .120, .098), (.93, .064, .172, .110, .090), (1.00, .052, .110, .070, .060), (1.03, .045, .04, .025, .02)]
    R = [ring(*z) for z in Z]; low = [k for k in range(n) if math.cos((k + 1) * TAU / n) < -.60]; mats_ = {}
    P = np.array(R).reshape(-1, 3); f, m = [], []
    for i in range(len(R) - 1):
        for k in range(n): f.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)); m.append(('maw' if Z[i][0] > .2 else 'plate') if k in low else 'hide')
    f += [tuple(range(n))[::-1], tuple((len(R) - 1) * n + k for k in range(n))]; m += ['dark', 'hide']; j = len(s.f); s.mesh(P, f, 'hide', crease=36)
    for a, x in enumerate(m): s.fmat[j + a] = x
    # a furnace at the back of the throat
    s.slab([(.10 * math.cos(a), .055 * math.sin(a)) for a in np.arange(8) * TAU / 8], .02, 'sun', c=(0, -.045, .30), rot=(-30, 0, 0))
    for q in (-1, 1):
        # brow, eye, cheek
        s.tube(bend([(q * .08, .26, -.02), (q * .21, .335, .10), (q * .285, .275, .25), (q * .235, .175, .43), (q * .13, .150, .56)], 7), [.05, .075, .080, .070, .058, .045, .035, .02], 'brow', n=6); s.spike((q * .265, .30, .20), (q * .40, .41, .02), .05, 'horn', n=5, steps=2, curl=(q * .02, 0, 0))
        s.blob((q * .222, .160, .335), (.050, .056, .088), 'eye', n=8, k=5, rot=(0, q * 16, q * 10)); s.blob((q * .262, .160, .365), (.014, .050, .024), 'dark', n=6, k=4, rot=(0, q * 16, 0)); s.tube([(q * .215, .105, .25), (q * .262, .100, .34), (q * .222, .110, .43)], [.02, .032, .012], 'brow', n=5)
        s.blob((q * .20, .0, .14), (.10, .14, .17), 'hide', n=8, k=4)
        # nose: a flared nostril, a dark pit in it, a barbel's root
        s.blob((q * .092, .155, .885), (.062, .052, .078), 'hide', n=8, k=4, rot=(12, 0, 0)); s.blob((q * .108, .180, .925), (.028, .022, .032), 'dark', n=6, k=3)
        # antler: a beam swept back, three tines
        beam = bend([(q * .11, .23, .06), (q * .19, .44, -.04), (q * .34, .66, -.26), (q * .40, .86, -.56), (q * .30, 1.08, -.80)], 8); s.tube(beam, [.075, .066, .060, .054, .048, .042, .034, .022, .003], 'horn', n=6, crease=30); s.rings([s.ring((q * .112, .235, .055), .085, .085, 7), s.ring((q * .125, .275, .045), .088, .088, 7)], 'gold', crease=30)
        for at, tip, r in ((2, (q * .44, .74, .06), .046), (4, (q * .62, .86, -.30), .040), (6, (q * .58, 1.06, -.66), .030)): a = beam[at]; s.tube(bend([a, lerp(a, vec(*tip), .5) + (0, -.05, .02), tip], 4), [r, r * .9, r * .7, r * .4, .002], 'horn', n=5, crease=30)
        # an ear like a leaf, and what frills the hinge of its jaw
        s.tube([(q * .22, .16, -.02), (q * .40, .22, -.14), (q * .56, .26, -.34)], [.045, .085, .003], 'hide', n=5, flat=(1.0, .32)); [s.tube(bend([(q * .24, y, .06), (q * (.36 + .05 * k), y - .05, -.10), (q * (.46 + .06 * k), y - .16 + .04 * k, -.36)], 3), [.045, .06, .04, .003], 'gold', n=4, flat=(1.0, .36)) for k, y in enumerate((.04, -.06, -.14))]
        # the long whiskers, and a shorter pair
        s.tube(bend([(q * .165, .055, .87), (q * .36, .12, .86), (q * .58, .02, .60), (q * .66, -.02, .22), (q * .60, .16, -.18), (q * .70, .34, -.56), (q * .62, .30, -.96)], 13), [.036, .034, .031, .028, .025, .022, .020, .017, .015, .012, .010, .007, .004, .001], 'gold', n=4); s.tube(bend([(q * .15, -.01, .80), (q * .30, -.12, .74), (q * .42, -.20, .50), (q * .40, -.12, .24)], 6), [.022, .020, .017, .013, .010, .006, .001], 'gold', n=4)
        # teeth, down from the lip
        for z, x, d, r in ((.93, .125, .19, .034), (.82, .150, .10, .026), (.72, .138, .12, .028), (.62, .134, .085, .024), (.52, .138, .085, .024), (.42, .160, .07, .022)): s.spike((q * x, .0, z), (q * (x + .01), -.02 - d, z - .02), r, 'tooth', n=4, steps=2, curl=(0, 0, .02))
    s.spike((0, .15, .96), (0, .29, .88), .035, 'horn', n=5, steps=2)          # a little horn on its nose
    [s.spike((0, .255 - .10 * k * k * .16, .22 + .11 * k), (0, .36 - .05 * k, .13 + .11 * k), .032, 'gold', n=4, steps=1) for k in range(4)]
    # the mane: flame streaming back off the skull, a long ring of it and a shorter one inside
    for ring_, (cnt, span, l0, r) in enumerate(((9, 236, .86, .125), (8, 200, .60, .105))):
        for k in range(cnt):
            a = math.radians(-span / 2 + span * k / (cnt - 1)); d = vec(math.sin(a), math.cos(a), 0); l = l0 * (1 - .32 * (abs(a) / 2.1) ** 2) * (1 + .12 * (-1) ** k); a0 = d * vec(.20, .19, 0) + vec(0, .04, .03 - .10 * ring_); tongue(s, a0, a0 + d * l * (.42 + .10 * ring_) + vec(0, .14 * l, -l), r, d * .06 + vec(0, .02, 0), flat=(1.0, .36) if abs(a) < .8 else (.36, 1.0), k=4)
    for q in (-1, 1): tongue(s, (q * .20, -.08, .06), (q * .50, -.30, -.46), .085, (q * .04, -.03, 0), flat=(.36, 1.0), k=3)


@prop(F, 64, ground=None)
def Jaw(s):
    paints(s); n = 12; Z = [(-.05, -.025, .170, .035, .085), (.12, -.035, .172, .030, .090), (.32, -.040, .146, .026, .072), (.52, -.036, .130, .028, .066), (.66, -.020, .128, .034, .070), (.75, .002, .086, .030, .056), (.79, .016, .03, .014, .02)]; P, f, m = [], [], []
    for z, cy, w, up, dn in Z:
        for k in range(n): a = k * TAU / n + math.pi / n; c, d = math.sin(a), math.cos(a); P.append(vec(w * math.copysign(abs(c) ** .8, c), cy + (up if d > 0 else dn) * math.copysign(abs(d) ** .8, d), z))
    for i in range(len(Z) - 1):
        for k in range(n): d = math.cos((k + 1) * TAU / n); f.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k)); m.append('maw' if d > .55 else 'plate' if d < -.55 else 'hide')
    f += [tuple(range(n))[::-1], tuple((len(Z) - 1) * n + k for k in range(n))]; m += ['maw', 'hide']; j = len(s.f); s.mesh(np.array(P), f, 'hide', crease=36)
    for a, x in enumerate(m): s.fmat[j + a] = x
    s.tube(bend([(0, .0, .02), (0, .045, .24), (0, .030, .46), (0, .080, .64)], 5), [.05, .075, .070, .055, .045, .030], 'tongue', n=6, flat=(1.0, .40)); [s.tube([(q * .012, .078, .63), (q * .05, .11, .74), (q * .085, .16, .80)], [.026, .018, .001], 'tongue', n=4) for q in (-1, 1)]
    for q in (-1, 1):
        for z, x, h, r in ((.70, .080, .15, .030), (.58, .115, .085, .024), (.46, .122, .080, .022), (.34, .132, .070, .021), (.22, .142, .06, .020)): s.spike((q * x, -.01, z), (q * (x + .012), .0 + h, z - .015), r, 'tooth', n=4, steps=1)
        s.spike((q * .15, -.07, .10), (q * .27, -.19, -.10), .045, 'horn', n=5, steps=2, curl=(0, -.02, 0))
    for x, z, l, r in ((0, .62, .46, .10), (.06, .48, .42, .085), (-.06, .48, .42, .085), (.05, .30, .36, .08), (-.05, .30, .36, .08)): tongue(s, (x, -.08, z), (x * 2.4, -.10 - l * .86, z - l * .92), r, (0, -.05, -.02), flat=(.36, 1.0), k=3)          # its beard
