"""The Music room: brass, horsehair and strings (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop

TUNE = Wear(wood='#a0522a', dark='#3a2230', cloth='#7a3ab8', cloth2='#f0b43a', trim='#ffe6b0', metal='#ffc94a', motif='note', motif_size=.18, motif_color='#d8a8ff', glow='#ffd8a0', accent='#d8405a', leaf='#6fae58', paint='#f6ecd8')
FIDDLE = mirror([(0, -1.0), (.42, -.96), (.68, -.74), (.70, -.46), (.44, -.18), (.40, .04), (.56, .26), (.58, .54), (.36, .74), (0, .78)])


def fiddle(s, c, r, mat, rot=(0, 0, 0), bone=None, neck=1.25):
    """A violin (r: half its body's length), hanging or standing."""
    with s.at(c, rot, bone=bone):
        layers(s, sized(loop(FIDDLE, 2), r), [(r * .03, -r * .15), (0, -r * .13), (0, r * .03), (r * .03, r * .05)], mat, crown=r * .05, crease=50); s.tube([(0, r * .5, r * .07), (0, r * (.78 + neck), r * .02)], [r * .085, r * .060], 'darky', n=6); s.tube([(0, r * (.78 + neck), r * .02), (0, r * (.92 + neck), -.0), (0, r * (.93 + neck), r * .10)], [r * .06, r * .08, r * .06], 'darky', n=6); [s.tube([(-r * .13, r * (.78 + neck) - q, r * .01), (r * .13, r * (.78 + neck) - q, r * .01)], r * .022, 'darkx', n=4) for q in (0, r * .10)]; block(s, (0, -r * .30, r * .13), (r * .26, r * .05, r * .13), 'palex', .002); board(s, [(-r * .07, -.86 * r), (r * .07, -.86 * r), (r * .12, -r * .46), (-r * .12, -r * .46)], r * .05, 'darky', (0, 0, r * .10), bevel=.002); [s.tube([(x * r * .05, -r * .50, r * .14), (x * r * .06, -r * .30, r * .20), (x * r * .035, r * (.80 + neck), r * .085)], r * .010, 'silver', n=3) for x in (-1.5, -.5, .5, 1.5)]; [s.tube(bend([(q * r * .22, -r * .10, r * .085), (q * r * .27, -r * .24, r * .085), (q * r * .22, -r * .38, r * .085)], 4), r * .022, 'ink', n=4) for q in (-1, 1)]


@prop('Hall', n=2, sit=[(0, .01, 0, .48)], solid=.85)
def LyreChair(s, i):
    """A chair with a lyre for a back; the strings go on ringing after whoever leaned on them."""
    TUNE.on(s); s.paint('seatc', 'velvet', C(('#7a3ab8', '#c83a5a')[i]), motif='note', motif_size=.16, motif_color=('#e0b8ff', '#ffc8d0')[i]); frame(s, .50, .47, .47, 'scroll', 'woodt', 'woodx', 'gold', 'seatc', cush=.085)
    for q in (-1, 1):
        s.tube(bend([(q * .10, .45, -.21), (q * .24, .62, -.235), (q * .13, .84, -.255), (q * .23, 1.05, -.275), (q * .27, 1.13, -.28)], 11), [(0, .030), (.6, .022), (1, .017)], 'gold', n=8, crease=80)
        with s.at((q * .27, 1.10, -.28)):
            curl(s, (q * -.03, 0, 0), .050, .015, 'gold', 1.2, way=q, steps=9)
    s.tube([(-.20, 1.00, -.27), (.20, 1.00, -.27)], .015, 'gold', n=6); board(s, sized(mirror([(0, -1), (.8, -.8), (.9, .2), (.3, .6), (0, .5)]), .15, .085), .035, 'woodx', (0, .53, -.225), (-6, 0, 0)); [ball(s, (q * .20, 1.0, -.27), .024, 'gold', n=8, k=5) for q in (-1, 1)]
    for k in range(5):
        x = (k - 2) * .038; j = s.joint('String%d' % k, (x, .57, -.228)); s.move(j, .42 + .05 * k, None, k * .1, rz=[0, 1.2, 0, -1.2]); s.tube([(x * .8, .56, -.228), (x, 1.0, -.27)], .0045, 'silver', n=4, bone=j)
    s.fx('notes', (0, .9, -.2), n=2, near=2.4, spread=.2); s.fx('ring', (0, .8, -.22), rot=(90, 0, 0), n=1, size=.4, alpha=.35, colour='#ffe0a0')


@prop('Hall', n=3, sit=[(0, 0, 0, .47)], solid=.85)
def DrumStool(s, i):
    """A drum to sit on: it taps out whatever it's got stuck in its head."""
    TUNE.on(s); c = ('#d8405a', '#3a7ad0', '#f0a030')[i]; s.paint('drum', 'glaze', C(c)); s.paint('skin', 'plain', C('#fff4dc')); r = .235; turned(s, [(.20, 0), (.215, .012), (.215, .03)], 'darkt', n=20); s.rings([s.ring((0, y, 0), q, q, 20) for y, q in (((.03, r), (.41, r)) if i != 1 else ((.03, .15), (.10, .20), (.41, r)))], 'drum', cap1=False, crease=60); [s.belt((0, y, 0), q, q, .032, .012, 'gold', n=20) for y, q in ((.05, r if i != 1 else .172), (.405, r))]; n = 8
    for k in range(n):
        a0, a1, a2 = (TAU * (k + e) / n for e in (0, .5, 1)); lo = r if i != 1 else .19; s.tube([(math.sin(a0) * (r + .012), .40, math.cos(a0) * (r + .012)), (math.sin(a1) * (lo + .012), .065, math.cos(a1) * (lo + .012)), (math.sin(a2) * (r + .012), .40, math.cos(a2) * (r + .012))], .006, 'rope', n=4); ball(s, (math.sin(a1) * (lo + .014), .068, math.cos(a1) * (lo + .014)), .014, 'gold', n=6, k=4)
    j = s.joint('Skin', (0, .40, 0)); s.move(j, 2.4 + .3 * i, 1.1, y=[0, -.010, .012, -.009, .010, -.006, 0]); s.press(j, .55, .0)
    with s.at((0, 0, 0), bone=j):
        pillow(s, (0, .430, 0), (r * 1.98, .09, r * 1.98), 'skin', power=2.0, pipe='pipe', n=20)
    for q in (-1, 1):
        k = s.joint('Stick%d' % (q > 0), (q * .22, .30, .14)); s.move(k, 2.4 + .3 * i, 1.1, (q > 0) * .13, rx=[0, 7, -6, 8, -5, 6, 0]); s.tube([(q * .20, .34, .10), (q * .235, .34, .165)], .016, 'leather', n=6); s.tube([(q * .226, .16, .13), (q * .236, .47, .17)], [.009, .006], 'palex', n=6, bone=k); ball(s, (q * .237, .48, .172), .016, 'palex', n=8, k=5, bone=k); s.belt((q * .230, .30, .145), .015, .015, .03, .004, 'accent', n=7, bone=k)
    s.fx('ring', (0, .48, 0), n=2, size=.55, alpha=.5, colour='#fff0c0', life=2.4 + .3 * i)


@prop('Hall', solid=.5)
def HornLamp(s):
    """A horn on a stand with its bell to the ceiling: light comes out of it, and now and then a tune."""
    TUNE.on(s); s.paint('bellin', 'glow', C('#ffc060'), hot=C('#fff4c0'), glow=.7); [leg(s, (math.sin(a) * .04, .34, math.cos(a) * .04), (math.sin(a) * .28, 0, math.cos(a) * .28), .022, style='scroll', mat='gold', foot_mat='gold') for a in np.linspace(0, TAU, 4)[:-1] + .5]; s.tube([(0, .28, 0), (0, .92, 0)], .018, 'gold', n=8); ball(s, (0, .36, 0), .040, 'gold', n=9, k=6); j = s.joint('Horn', (0, .90, 0)); s.move(j, 5.2, 1.6, tall=[1, 1.03, .97, 1.05, .98, 1], rz=[0, 2, -2, 3, -1, 0]); P = [(0, .88, 0), (.20, .92, 0), (.22, 1.16, 0), (-.02, 1.24, 0), (-.20, 1.10, 0), (-.13, .95, 0), (.03, 1.02, .02), (.02, 1.34, .02), (0, 1.62, .01)]; s.tube(bend(P, 40), [(0, .018), (.5, .024), (.82, .036), (1, .066)], 'gold', n=9, crease=80, bone=j)
    with s.at((0, 1.60, .01), bone=j):
        turned(s, [(.060, 0), (.085, .10), (.14, .18), (.225, .235), (.235, .245)], 'gold', n=22, cap1=False); s.rings([s.ring((0, y, 0), q, q, 22) for y, q in ((.238, .222), (.178, .128), (.09, .072), (.04, .050))], 'bellin', cap0=False, orient=False, crease=80)
    for k in range(3):
        v = s.joint('Valve%d' % k, (.10 + .045 * k - .05, 1.22, .035), 'Horn'); s.move(v, 1.7, None, k * .4, y=[0, -.022, 0, -.004]); x = .02 + .045 * k; s.tube([(x, 1.10, .035), (x, 1.24, .035)], .015, 'silver', n=8, bone=j); s.tube([(x, 1.18, .035), (x, 1.285, .035)], .006, 'silver', n=5, bone=v); ball(s, (x, 1.29, .035), (.014, .008, .014), 'white', n=8, k=4, bone=v)
    s.fx('halo', (0, 1.90, 0), 'Horn', size=1.9, alpha=.44, colour='Glow'); s.fx('ray', (0, 1.84, 0), rot=(180, 0, 0), size=.6, rise=1.4, alpha=.16); s.fx('notes', (0, 1.9, 0), 'Horn', n=4, spread=.18, rise=.8)


@prop('Hall', solid=.85)
def Gramophone(s):
    """A gramophone on its own cabinet, whose horn fills its lungs."""
    TUNE.on(s); s.paint('petalh', 'velvet', C('#d8405a')); w = .56; block(s, (0, .36, 0), (w, .58, .50), 'planky', .014); block(s, (0, .67, 0), (w + .06, .05, .56), 'darkx', .012); block(s, (0, .05, 0), (w + .04, .06, .54), 'darkx', .012); [ball(s, (x * w * .46, .018, z * .23), (.036, .020, .036), 'gold', n=9, k=5) for x in (-1, 1) for z in (-1, 1)]; [board(s, [(-.115, -.22), (.115, -.22), (.115, .22), (-.115, .22)], .014, 'woody', (q * .125, .36, .254), bevel=.005) for q in (-1, 1)]; [ball(s, (q * .030, .38, .266), .013, 'gold', n=7, k=5) for q in (-1, 1)]; block(s, (0, .735, 0), (.46, .09, .44), 'woodx', .014); turned(s, [(.19, .780), (.195, .788), (.19, .796)], 'brass', n=22); j = s.joint('Disc', (0, .796, 0)); spin(s, j, 1.9); turned(s, [(.170, .794), (.172, .800), (.055, .803), (0, .803)], 'ink', n=24, bone=j); s.lathe([(.055, .8035), (0, .806)], 'accent', n=14, cap0=False, bone=j); s.tube([(.09, .806, 0), (.13, .806, .0)], .004, 'silver', n=3, bone=j); [s.ringtube((0, .8025, 0), r, .002, 'iron', n=22, k=3, rot=(90, 0, 0), bone=j) for r in (.09, .125, .155)]
    c = s.joint('Crank', (.23, .73, .06)); spin(s, c, 2.2, 'rx'); s.tube([(.22, .73, .06), (.30, .73, .06), (.30, .66, .06), (.35, .66, .06)], .008, 'gold', n=5, bone=c); ball(s, (.352, .66, .06), .016, 'darkx', n=7, k=5, bone=c); h = s.joint('Horn', (-.16, .80, -.18)); s.move(h, 3.0, None, tall=[1, 1.02, 1.05, .99], rx=[0, 2, 0, -2]); s.tube(bend([(-.16, .77, -.18), (-.17, .98, -.20), (-.12, 1.10, -.12), (-.06, 1.16, .0)], 9), [(0, .022), (1, .046)], 'gold', n=9, crease=80, bone=h)
    with s.at((-.075, 1.145, -.02), (62, 24, 0), bone=h):
        n = 16; R = lambda y, r, f=0: [(math.sin(TAU * k / n) * (r + (f if k % 2 == 0 else 0)), y - (f * .6 if k % 2 else 0), math.cos(TAU * k / n) * (r + (f if k % 2 == 0 else 0))) for k in range(n)]; s.rings([R(0, .040), R(.14, .075), R(.27, .15, .01), R(.36, .27, .04)], 'gold', cap1=False, crease=60); s.rings([R(.355, .262, .04), R(.262, .140, .01), R(.13, .065), R(.03, .034)], 'petalh', orient=False, cap0=False, crease=60)
    a = s.joint('Arm', (-.16, .82, -.18)); s.move(a, 9., None, ry=[0, 3, 5, 2]); s.tube(bend([(-.16, .82, -.18), (-.12, .86, -.10), (.0, .845, .02), (.05, .806, .05)], 6), .011, 'gold', n=6, bone=a); s.fx('notes', (.02, 1.40, .30), 'Horn', n=4, spread=.18, rise=.8); s.fx('ring', (.02, 1.30, .26), 'Horn', rot=(62, 24, 0), n=2, size=.7, alpha=.35, colour='#ffe0b0')


@prop('Hall', solid=.8)
def MetronomeTable(s):
    """A side table that keeps time, whether or not anybody else does."""
    TUNE.on(s); h = .66; board(s, [(-.24, 0), (.24, 0), (.15, h), (-.15, h)], .30, 'planky', (0, .04, 0), bevel=.012); block(s, (0, .03, 0), (.54, .06, .38), 'darkx', .012); block(s, (0, h + .06, 0), (.62, .045, .50), 'darkx', .014); board(s, [(-.15, 0), (.15, 0), (.10, .46), (-.10, .46)], .012, 'paint', (0, .14, .152), bevel=.003); [s.tube([(-.030, y, .162), (.030, y, .162)], .003, 'ink', n=3) for y in np.linspace(.20, .56, 8)]; j = s.joint('Arm', (0, .16, .165)); s.move(j, 1.5, None, rz=[0, 17, 22, 17, 0, -17, -22, -17]); s.tube([(0, .15, .166), (0, .60, .166)], .006, 'silver', n=5, bone=j); block(s, (0, .44, .168), (.050, .045, .018), 'gold', .004, bone=j); ball(s, (0, .16, .166), .016, 'gold', n=8, k=5, bone=j); [ball(s, (x * .25, .015, z * .17), (.026, .016, .026), 'gold', n=8, k=4) for x in (-1, 1) for z in (-1, 1)]; k = s.joint('Key', (.21, .34, 0)); s.move(k, 6., 1.6, rx=[0, 180, 360]); s.tube([(.19, .34, 0), (.27, .34, 0)], .008, 'gold', n=5, bone=k); s.ringtube((.295, .34, 0), .030, .007, 'gold', n=10, k=4, bone=k, crease=80); top = h + .083; turned(s, [(.050, top), (.055, top + .010), (.014, top + .03), (.012, top + .16), (.030, top + .17)], 'silver', (.16, 0, -.08), n=10); [cane(s, [(.16, top + .16, -.08), (.16 + math.sin(a) * .05, top + .26, -.08 + math.cos(a) * .04), (.16 + math.sin(a) * .12, top + .30, -.08 + math.cos(a) * .10)], .005, 'stem', 5, 4) for a in (.4, 2.4, 4.6)]; [flower(s, (.16 + math.sin(a) * .12, top + .30, -.08 + math.cos(a) * .10), .055, 6, 'petal', 'gold', (math.sin(a) * .4, 1, math.cos(a) * .4)) for a in (.4, 2.4, 4.6)]; [block(s, (-.10, top + .004 * m, .02), (.24, .004, .32), 'blank', 0, (0, 8 * m - 6, 0)) for m in range(3)]; s.fx('notes', (0, .8, .1), n=2, spread=.25)


@prop('Hall', solid=.9)
def FiddleCabinet(s):
    """A cabinet of violins who tune each other up all day."""
    TUNE.on(s); w, h, d = 1.30, 1.95, .40; Y = carcass(s, w, h, d, 2, 'wood', 'dark', top='crest')
    for k, (y, g) in enumerate(Y):
        s.tube([(-w / 2 + .02, y + g - .06, -.02), (w / 2 - .02, y + g - .06, -.02)], .010, 'gold', n=6)
        for m in range(3 if k else 2):
            x = (m - (1 if k else .5)) * (.38 if k else .52); r = .155 if k else .20; j = s.joint('Fiddle%d_%d' % (k, m), (x, y + g - .06, -.02)); s.move(j, 3.4 + .5 * m + k, None, m, rz=[0, 4, 0, -4]); c = ('#b8602a', '#8a3a1c', '#d8883a')[(m + k) % 3]; s.paint('v%d' % ((m + k) % 3), 'glaze', C(c)); top = y + g - .055; fiddle(s, (x, top - r * 2.18, -.02), r, 'v%d' % ((m + k) % 3), bone=j)
    b = s.joint('Bow', (.16, Y[0][0] + .32, .14)); s.move(b, 1.8, None, x=[0, .07, 0, -.07]); s.fx('notes', (0, 1.5, .25), n=3, spread=.4); s.stamp('note', (0, h + .11, d * .30 + .028), .15, '#ffe08a', relief=.4); s.fx('sparkle', (0, 1.2, .2), n=2, spread=.4, rise=.4)


@prop('Hall', solid=.75)
def CelloDancer(s):
    """A cello on a stand that plays itself, with feeling."""
    TUNE.on(s); s.paint('cello', 'glaze', C('#b8562a')); turned(s, [(.26, 0), (.27, .02), (.20, .05), (.07, .07), (.04, .11)], 'gold', n=18); j = s.joint('Sway', (0, .06, 0)); s.move(j, 3.8, None, rz=[0, 5, 0, -5], ry=[0, 9, 0, -9]); s.tube([(0, .05, .02), (0, .30, .02)], [.020, .012], 'silver', n=7, bone=j)
    with s.at((0, 0, 0), bone=j):
        fiddle(s, (0, .72, .03), .44, 'cello', (-6, 0, 0), neck=1.15)
    b = s.joint('Bow', (0, .58, .13), 'Sway'); s.move(b, 1.9, None, x=[-.10, 0, .10, 0], rz=[2, 0, -2, 0]); s.tube([(-.40, .555, .150), (.40, .585, .150)], [.007, .009], 'darkx', n=5, bone=b); s.tube([(-.39, .570, .128), (.36, .598, .128)], .005, 'white', n=4, bone=b, flat=(1, .5)); [s.tube([(x, y, .150), (x * .98, y + .015, .128)], .007, 'gold', n=4, bone=b) for x, y in ((-.39, .555), (.36, .583))]; s.fx('notes', (0, 1.4, .1), 'Sway', n=4, spread=.35, rise=.7); s.fx('hearts', (0, 1.6, .1), n=1, near=2.4)


@prop('Hall', solid=.5)
def MusicStand(s):
    """A music stand turning its own pages, a bar too soon."""
    TUNE.on(s); [leg(s, (math.sin(a) * .02, .26, math.cos(a) * .02), (math.sin(a) * .24, 0, math.cos(a) * .24), .018, style='scroll', mat='gold', foot_mat='gold') for a in np.linspace(0, TAU, 4)[:-1]]; s.tube([(0, .20, 0), (0, 1.07, 0)], .014, 'gold', n=7); ball(s, (0, .62, 0), .026, 'gold', n=8, k=5)
    with s.at((0, 1.06, .01), (-28, 0, 0)):
        board(s, sized(loop([(-1, -.8), (1, -.8), (1.05, .3), (.6, 1), (0, .8), (-.6, 1), (-1.05, .3)], 3), .27, .20), .016, 'gold', (0, .06, 0), bevel=.005); block(s, (0, -.10, .030), (.52, .018, .06), 'gold', .004); [block(s, (q * .114, .06, .016), (.236, .30, .014), 'page', .002, (0, q * -4, 0)) for q in (-1, 1)]
        for k in range(2):
            j = s.joint('Page%d' % k, (0, .06, .014)); s.move(j, 5.0, 1.3, k * .5, ry=[0, 0, -90, -168, -90, 0] if k == 0 else [0, 0, -60, -150, -60, 0]); s.mesh([(0, -.085, .014), (.215, -.085, .028), (.215, .205, .028), (0, .205, .014)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'page', orient=False, bone=j)
    s.fx('notes', (0, 1.2, .1), n=3, spread=.16)


@prop('Hall')
def KeyboardRug(s):
    """A round rug with a keyboard for a border, going up and up for ever."""
    TUNE.on(s); O = oval(1.6, 1.6, 40)

    def field(x, z):
        r = np.hypot(x, z); a = np.arctan2(x, z) / TAU + .5; w = a * 42; k = np.floor(w).astype(int) % 7; f = w % 1; key = (r > 1.02) & (r < 1.46); black = key & (r > 1.20) & (((f > .72) & np.isin(k, (0, 1, 3, 4, 5))) | ((f < .28) & np.isin(k, (1, 2, 4, 5, 6)))); gap = key & (np.minimum(f, 1 - f) < .05); c = np.where((r < .52)[:, None], C('#7a3ab8'), pick(('#4a2270', '#5a2a86'), np.floor(np.arctan2(z, x) / TAU * 16 + 16))); c = np.where(key[:, None], C('#fff6e4'), c); return np.where((black | gap)[:, None], C('#2a1c30'), c)
    rug(s, O, [(.05, '#ffcf5a'), (.05, '#d8405a')], field, marks=[('note', 0, 0, .72, '#ffe08a')] + [('note', math.sin(a) * .78, math.cos(a) * .78, .26, '#ffb8e0', 180 - math.degrees(a)) for a in np.linspace(0, TAU, 7)[:-1]]); s.fx('notes', (0, .05, 0), n=3, near=2.2, spread=.9, rise=.8)
