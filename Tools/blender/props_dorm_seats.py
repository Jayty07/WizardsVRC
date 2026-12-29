"""The seats before the hearth in a dorm room, in its eight styles (family Dorm): a settee for two, an armchair, something to put your feet on and a low
table with the tea things. All of it's upholstered: where there are buttons they're sunk in the padding, never standing proud of it."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop
from props_dorm import SOFA

F = 'Dorm'
W0 = dict(wood='#8a5230', dark='#4a2a1c')
WEAR = (Wear(trim='#e8c060', accent='#2f5a9a'), Wear(trim='#c8d870', accent='#6fae48', leaf='#6fae48'), Wear(trim='#e8d8b0', accent='#3a8ab0'), Wear(trim='#ffd870', accent='#3a3f8a'),
        Wear(trim='#e8a04a', accent='#c8481f'), Wear(trim='#e8f4ff', accent='#7ab8e8'), Wear(trim='#d8a8e8', accent='#5a2a6a'), Wear(trim='#e8b860', accent='#3a9a92'))


def dressed(s, i):
    """A style's paints: its cloth, wood and light are the owner's to choose (slots Fabric, Timber, Glow)."""
    WEAR[i].on(s); w, d, c = C(.97, .94, .90), C(.62, .58, .55), C(.95, .95, .95)
    for a in 'xyzt':
        s.paint('wood' + a, 'oak', w, grain=a, slot='Timber'); s.paint('dark' + a, 'oak', d, grain=a, slot='Timber')
    for n, k in (('cloth', 1.0), ('plush', .90), ('deep', .62), ('cloth2', .98)):
        s.paint(n, 'velvet', c * k, slot='Fabric')
    s.paint('glow', 'glow', C(1, 1, 1), hot=C(1, 1, 1), slot='Glow'); return s


def quilt(s, w, h, mat, nx, ny, puff=.05, c=(0, 0, 0), rot=(0, 0, 0), top=None, bow=0.0, edge=.018, button='deep'):
    """Deep-buttoned padding, w by h from its foot at c, facing +z: plump diamonds, and the buttons down in the creases between them. top(x): how much higher (or lower) it goes there; bow: how far its sides come forward."""
    cols, rows = nx * 4, ny * 4; P = []
    for r in range(rows + 1):
        line = []; v = r / rows
        for q in range(cols + 1):
            u = q / cols; x = (u - .5) * w; a, b = u * nx + v * ny / 2 * 1.0, u * nx - v * ny / 2 * 1.0
            f = abs(math.sin(math.pi * a) * math.sin(math.pi * b)) ** .5; rim = min(1.0, min(u, 1 - u) * nx * 1.6, min(v, 1 - v) * ny * 1.1); z = puff * (.18 + .82 * f) * (rim if rim < 1 else 1.0) + bow * (2 * u - 1) ** 2
            line.append((x, v * (h + (top(x) if top else 0)), z - (edge if rim <= 0 else 0)))
        P.append(line)
    with s.at(c, rot):
        s.rings(P[::-1], mat, closed=False, cap0=False, cap1=False, crease=80)
        for k in range(-ny, nx + ny + 1):
            for m in range(-ny, nx + ny + 1):
                u, v = (k + m) / 2 / nx, (k - m) / ny
                if .02 < u < .98 and .05 < v < .95: x = (u - .5) * w; s.blob((x, v * (h + (top(x) if top else 0)), puff * .16 + bow * (2 * u - 1) ** 2), (.017, .017, .006), button, n=8, k=3)


def tea(s, top, pot_, k=0):
    """What's on the low table: a pot, two cups, a book somebody's in the middle of."""
    s.paint('tp', 'glaze', C(pot_)); s.paint('tea', 'plain', C(.62, .34, .14))
    with s.at((-.14, top, .06), (0, 25, 0)):
        turned(s, [(.05, 0), (.085, .02), (.105, .07), (.092, .125), (.05, .15)], 'tp', n=16); turned(s, [(.052, .148), (.040, .168), (.012, .176)], 'tp', n=12); ball(s, (0, .186, 0), .014, 'gold', n=8, k=5); cane(s, [(.09, .06, 0), (.15, .085, 0), (.17, .14, 0)], [(0, .020), (1, .010)], 'tp', 6, 8); cane(s, [(-.09, .115, 0), (-.155, .11, 0), (-.15, .05, 0), (-.095, .045, 0)], .009, 'tp', 9, 6)
    for x, z, a in ((.19, .20, 40), (.16, -.20, 160)):
        with s.at((x, top, z), (0, a, 0)):
            turned(s, [(.030, 0), (.062, .006), (.068, .012)], 'tp', n=14); turned(s, [(.024, .010), (.036, .030), (.040, .062)], 'tp', n=12, cap1='tea'); cane(s, [(.036, .052, 0), (.062, .044, 0), (.034, .022, 0)], .006, 'tp', 6, 5)
    tome(s, (-.17, top, -.23), (.16, .035, .22), k % 8, (0, 18, 0))


def roll(s, x, y, z0, z1, r, mat, face='gold', q=1):
    """A rolled arm along z, its face turned in a scroll."""
    s.tube([(x, y - .005, z0), (x + q * .010, y, (z0 + z1) / 2), (x, y - .005, z1)], r, mat, n=16, crease=80); s.blob((x, y - .005, z1), (r * .97, r * .97, .018), mat, n=16, k=5)
    e = [(x + math.cos(t) * r * (1 - t / 9.2) * .9, y - .005 + math.sin(t) * r * (1 - t / 9.2) * .9, z1 + .014) for t in np.linspace(0, 8.4, 24)]; s.tube(e, .007, face, n=5, crease=80)


# ------------------------------------------------------------------ the eight kinds of seat: w wide between the arms, n cushions, facing +z, sat on at .46
def _chesterfield(s, w, n):
    x = w / 2 + .10; s.rings([s.ring((0, y, 0), (x + .06) * q, .42 * q, 26, power=6) for y, q in ((.11, .96), (.15, 1.0), (.27, 1.0), (.31, .97))], 'plush', crease=60); [turned(s, [(.036, .12), (.040, .09), (.026, .05), (.034, .02), (.020, 0)], 'darkt', at=(q * (x - .02), 0, e * .33), n=10) for q in (-1, 1) for e in (-1, 1)]
    for k in range(n):
        c = (k - (n - 1) / 2) * w / n; pillow(s, (c, .385, .055), (w / n - .008, .19, .74), 'cloth', power=5.0, pipe='plush', n=22, soft=.6)
    s.rings([[(a * (x + .03), y, z) for a, z in ((-1, z0), (-1, z1), (1, z1), (1, z0))] for y, z0, z1 in ((.24, -.42, -.24), (.80, -.46, -.29), (.86, -.45, -.31))], 'plush', crease=40)
    quilt(s, w + .10, .42, 'cloth', max(2, int(round((w + .1) / .21))), 3, .055, (0, .44, -.265), (-6, 0, 0)); s.tube([(-x - .03, .885, -.375), (0, .895, -.38), (x + .03, .885, -.375)], .085, 'cloth', n=16, crease=80)
    for q in (-1, 1):
        s.blob((q * (x + .03), .885, -.375), (.018, .083, .083), 'cloth', n=16, k=5); block(s, (q * x, .42, -.02), (.13, .44, .80), 'plush', .03, crease=60); roll(s, q * (x + .005), .66, -.40, .405, .085, 'cloth', 'pipe', q); [s.blob((q * (x + .005), .57 - .075 * k, .386), (.009, .009, .005), 'pipe', n=8, k=3) for k in range(4)]


def _log(s, w, n):
    x = w / 2 + .12
    s.tube([(-x, .20, 0), (-x * .3, .205, .01), (x * .4, .195, 0), (x, .20, .01)], [.215, .225, .220, .210], 'darkt', n=16, flat=(1, .86), crease=60, cap0='woodz', cap1='woodz'); [s.tube([(q * x * .72, .12, e * .12), (q * x * .80, 0, e * .26)], [.060, .045], 'darkt', n=9) for q in (-1, 1) for e in (-1, 1)]
    m = n + 1; back = [((k / m - .5) * (w + .10), .92 + .07 * math.sin(k * 2.1), -.36 - .02 * (k % 2)) for k in range(m + 1)]
    [cane(s, [(p[0] * .96, .30, -.15), (p[0], .60, -.29), p], [(0, .042), (1, .030)], 'darkt', 8, 9) for p in back]; [cane(s, [(-w / 2 - .10, y, z), (0, y + .025, z - .012), (w / 2 + .10, y - .005, z)], [(0, .030), (.5, .036), (1, .028)], 'darkt', 10, 9) for y, z in ((.58, -.285), (.84, -.350))]
    s.paint('moss', 'foliage', C('#7ab84a'), color2=C('#c8e870')); [s.blob((a * x * .86, .395 - .05 * abs(a), -.05 + .1 * math.sin(9 * a)), (.10, .035, .085), 'moss', n=10, k=5) for a in (-1.0, 1.0)]
    for k in range(n):
        c = (k - (n - 1) / 2) * w / n; pillow(s, (c, .405, .02), (w / n - .02, .13, .52), 'cloth', (0, 4 * (-1) ** k, 0), power=2.8, pipe='pipe', n=20)
        with s.at((c, .445, -.165), (-17, 0, 5 * (-1) ** k)):                # a cushion like a leaf, its rib and veins stitched in
            O = loop([(0, 0), (.15, .08), (.20, .22), (.10, .38), (0, .47), (-.10, .38), (-.20, .22), (-.15, .08)], 3); pad(s, O, .06, 'cloth2', (0, 0, 0), plump=.05, back='plush', crease=80); s.tube([(0, .02, .078), (0, .22, .088), (0, .45, .045)], .007, 'pipe', n=5); [s.tube([(0, y, .087), (q * .115, y + .07, .066)], .0055, 'pipe', n=4) for q in (-1, 1) for y in (.10, .20, .29)]
    for q, y, r in ((-1, .34, .055), (1, .37, .045)):
        s.paint('capr', 'glaze', C('#e85a3a')); s.tube([(q * (x - .01), y - .02, .10), (q * (x + .035), y + .06, .11)], [.014, .012], 'white', n=8); s.rings([s.ring((q * (x + .035), y + .06 + a, .11), r * b, r * b, 14) for a, b in ((-.004, .4), (0, 1.0), (.018, .88), (.036, .5), (.042, .08))], 'capr', crease=60)


def _barrel(s, w, n):
    """Half a barrel on its cradle, cut for sitting in, with the sea's cushions."""
    x = w / 2 + .10; A = np.linspace(math.radians(200), math.radians(388), 13); R = .47; Z = lambda t: R + .035 * (1 - t * t)
    rows = lambda r0, r1: [[(p * x, .52 + math.sin(a) * Z(p) * k * .92, -.02 + math.cos(a) * -Z(p) * k * .92) for a, k in [(a, r1) for a in A] + [(a, r0) for a in A[::-1]]] for p in np.linspace(-1, 1, 9)]
    s.paint('stave', 'oak', C(.97, .94, .90), grain='x', planks=11, slot='Timber'); s.rings(rows(.90, 1.0), 'stave', crease=30); [s.tube([(p * x, .52 + math.sin(a) * Z(p) * .945, -.02 - math.cos(a) * Z(p) * .945) for a in A], .014, 'brass', n=6, crease=80) for p in (-.80, -.38, .38, .80)]
    for q in (-1, 1):                                                   # its two ends
        O = [(-math.cos(a) * R * .86, math.sin(a) * R * .86) for a in A]; board(s, [(u, v) for u, v in O], .05, 'woody', (q * (x - .055), .52, -.02), (0, 90, 0) if q < 0 else (0, 90, 0), .010); block(s, (q * (x - .16), .055, 0), (.09, .11, .66), 'darkz', .02)
        s.tube([(q * (x - .055), .52 + math.sin(a) * R * .93, -.02 - math.cos(a) * R * .93) for a in A[1:-1]], .020, 'pipe', n=8, crease=80)
    for k in range(n):
        c = (k - (n - 1) / 2) * (w - .06) / n; pillow(s, (c, .385, .045), ((w - .06) / n - .01, .17, .64), 'cloth', power=4.0, pipe='pipe', n=22); s.paint('sailc', 'velvet', C(.98, .97, .92), motif='stripes', motif_size=.10, motif_color='#3a8ac0'); pillow(s, (c + .02 * (-1) ** k, .632, -.232), (.40, .14, .36), 'sailc', (72, 0, 8 * (-1) ** k), pipe='pipe', n=18)


def _cloud(s, w, n):
    """Cloud, gathered up and plumped: it sits on the floor in a drift of itself. Two stars got caught in it."""
    r = np.random.RandomState(5 + n); x = w / 2 + .10; s.paint('puff', 'velvet', C(.98, .98, 1.0), slot='Fabric'); B = lambda p, q, m='puff': ball(s, p, (q, q * .94, q), m, n=14, k=9)
    s.rings([s.ring((0, y, .0), (x + .06) * q, .44 * q, 26, power=3.4) for y, q in ((0, .86), (.05, .98), (.16, 1.0), (.27, .95), (.33, .84))], 'puff', crease=80)
    for k in range(n):
        c = (k - (n - 1) / 2) * w / n; pillow(s, (c, .355, .075), (w / n + .01, .22, .70), 'cloth', power=2.7, n=22, soft=.5)
    m = int(round((w + .3) / .27))
    for k in range(m + 1):                                              # the back, two billows deep
        u = k / m - .5; h = .74 + .16 * math.cos(u * math.pi) + .05 * math.sin(k * 2.7); B((u * (w + .22), h, -.30 - .02 * (k % 2)), .185 + .02 * math.sin(k * 1.9)); B((u * (w + .26), .50, -.27), .205)
    for q in (-1, 1):                                                   # arms, and what's rolled off onto the floor
        [B((q * (x + .02 + .02 * (k % 2)), y, z), g) for k, (y, z, g) in enumerate(((.47, -.12, .185), (.50, .10, .175), (.44, .29, .160)))]; [B((q * (x + .03), .17, z), g) for z, g in ((-.22, .19), (.06, .20), (.32, .17))]; B((q * x * .55, .115, .39), .118)
    B((0, .11, .405), .112)
    O = star(.155, .078, 5); s.paint('starc', 'velvet', C('#ffd45a')); [pad(s, O, .05, 'starc', ((k - (n - 1) / 2) * w / n + .16 * (-1) ** k, .585, -.085), (-24, 0, 12 * (-1) ** k), plump=.035, back='starc', crease=80) for k in range(n)]


def _forge(s, w, n):
    """Hammered iron, bent round like ribbon, with hide laced to it and a fat cushion on top."""
    x = w / 2 + .06; s.paint('hide', 'velvet', C('#a8603a'), motif=None)
    for q in (-1, 1):
        cane(s, [(q * x, 0, .37), (q * x, .22, .34), (q * x, .44, .37), (q * x, .60, .30), (q * x, .63, .02), (q * x, .70, -.28), (q * x, .98, -.40)], .024, 'iron', 26, 9); cane(s, [(q * x, 0, -.40), (q * x, .30, -.34), (q * x, .62, -.30)], .024, 'iron', 10, 9); s.tube([(q * x, .30, .345), (q * x, .30, -.335)], .020, 'iron', n=8); [ball(s, (q * x, .012, z), (.036, .014, .036), 'iron', n=10, k=5) for z in (.37, -.40)]
        with s.at((q * x, .50, .30), (0, 90, 0)): curl(s, (0, -.02, 0), .072, .030, 'iron', 1.2, steps=12)
        s.tube([(q * x, .645, .26), (q * x, .665, .04), (q * x, .70, -.18)], [.034, .042, .034], 'hide', n=10, crease=80)
    [s.tube([(-x, y, z), (x, y, z)], .022, 'iron', n=8) for y, z in ((.30, .345), (.30, -.335), (.98, -.40))]; s.sheet(lambda u, v: vec((u - .5) * 2 * (x - .02), .31 - .035 * math.sin(math.pi * v) * math.sin(math.pi * u), -.33 + .67 * v), 8, 5, .018, 'hide')
    e = lambda u, v: vec((u - .5) * 2 * (x - .06), .40 + .54 * v + .03 * math.cos(2 * math.pi * u * n) * v, -.315 - .070 * v - .045 * math.sin(math.pi * v)); s.sheet(e, 10, 5, .030, 'hide'); m = int(round(w / .16))
    [s.tube([(p, .905 + .03 * math.cos(2 * math.pi * (p / (2 * (x - .06)) + .5) * n), -.372), (p + .02, .985, -.40)], .008, 'pipe', n=4) for p in np.linspace(-x + .12, x - .12, m + 1)]
    for k in range(n):
        c = (k - (n - 1) / 2) * w / n; pillow(s, (c, .385, .02), (w / n - .02, .17, .66), 'cloth', power=4.2, pipe='pipe', n=22); pillow(s, (c - .04 * (-1) ** k, .62, -.235), (.44, .15, .34), 'plush', (74, 0, 6 * (-1) ** k), pipe='pipe', n=18)


def _sledge(s, w, n):
    """A sledge somebody's furnished: blue ice worn round by the sea, runners, and as many furs as it'll hold."""
    x = w / 2 + .06; s.paint('ice', 'glass', C('#a8dcff')); s.paint('iced', 'marble', C('#7ac0f0')); s.paint('fur', 'fur', C('#fff6ec'), freq=11.)
    for q in (-1, 1):
        cane(s, [(q * (x - .02), .030, -.50), (q * (x - .02), .026, .22), (q * (x - .02), .10, .45), (q * (x - .02), .27, .50), (q * (x - .02), .31, .41)], .026, 'woodt', 22, 9); [s.tube([(q * (x - .02), .04, z), (q * (x - .05), .25, z)], .022, 'woodt', n=8) for z in (-.30, .20)]
        board(s, loop([(-.40, .20), (.36, .20), (.42, .42), (.34, .60), (.10, .62), (-.18, .70), (-.42, .74)], 3), .11, 'iced', (q * (x + .01), 0, 0), (0, -90, 0), .035, crease=70); s.tube([(q * (x + .01), .615, .30), (q * (x + .01), .635, .06), (q * (x + .01), .70, -.20)], [.052, .062, .052], 'fur', n=11, crease=80)
    block(s, (0, .265, 0), (2 * x, .11, .78), 'iced', .035, crease=70); O = loop([(-x, 0), (x, 0), (x + .02, .44), (x * .55, .60), (0, .56), (-x * .55, .60), (-x - .02, .44)], 4); board(s, O, .12, 'iced', (0, .30, -.36), (-8, 0, 0), .045, crease=70)
    for k in range(n):
        c = (k - (n - 1) / 2) * w / n; pillow(s, (c, .385, .03), (w / n - .02, .17, .68), 'cloth', power=4.0, pipe='fur', n=22); pillow(s, (c, .64, -.245), (w / n * .86, .20, .46), 'fur', (76, 0, 5 * (-1) ** k), power=2.6, n=18)
    s.rings([[(q * w * .23 - .12 + .02 * math.sin(3 * a), y, z) for q, y, z in ((-1, y0, z0), (-.4, y0 + .012, z0), (.4, y0 + .012, z0), (1, y0, z0), (1, y0 - .025, z0), (-1, y0 - .025, z0))] for a, (y0, z0) in enumerate(((.93, -.42), (.92, -.32), (.70, -.17), (.50, -.10), (.495, .10), (.49, .33), (.40, .415), (.27, .425)))], 'fur', crease=80)


def _wings(s, w, n):
    """A back like folded wings, soft all through; it stands on four small claws and was somebody's great-aunt's."""
    x = w / 2 + .08; s.rings([s.ring((0, y, 0), x * q, .39 * q, 26, power=5) for y, q in ((.17, .95), (.21, 1.0), (.29, 1.0), (.33, .96))], 'darkx', crease=60); legs(s, 2 * x * .90, .62, .235, .030, .02, mat='darkt', foot_mat='gold')
    for k in range(n):
        c = (k - (n - 1) / 2) * w / n; pillow(s, (c, .385, .04), (w / n - .015, .17, .70), 'cloth', power=4.2, pipe='pipe', n=22)
    m = 2 * n if n > 1 else 2; H = lambda u: 1.12 - .20 * (2 * abs(u - .5)) ** 2 * (1 if n > 1 else .6) - .10 * abs(math.sin(math.pi * u * m)) ** .5 * -1; hw = x + .02
    top = [(hw * (2 * u - 1), 1.02 + .13 * abs(math.sin(math.pi * (u * m))) ** .7 - .16 * abs(2 * u - 1) ** 2) for u in np.linspace(0, 1, 8 * m + 1)]
    O = [(-hw * .92, .30)] + [(-hw * 1.0, .60)] + top + [(hw * 1.0, .60), (hw * .92, .30)]
    with s.at((0, 0, -.32), (-7, 0, 0)):
        pad(s, [(a, b) for a, b in O][::-1], .11, 'cloth', (0, 0, 0), plump=.06, back='plush', crease=70); e = [(a, b, 0) for a, b in O]; s.tube(e, .018, 'pipe', n=6, crease=80)
        for k in range(1, m):                                           # the ribs of it, from the seat out to each point
            a = hw * (2 * k / m - 1); s.tube(bend([(a * .62, .42, .108), (a * .86, .74, .118), (a * .97, 1.01 - .16 * (2 * k / m - 1) ** 2, .070)], 7), .011, 'pipe', n=5, crease=80)
    for q in (-1, 1):
        with s.at((q * (x + .005), 0, 0)):
            cane(s, [(0, .30, .30), (q * .015, .48, .36), (0, .64, .30), (0, .665, .02), (0, .74, -.30)], [(0, .032), (.45, .040), (1, .030)], 'darkt', 20, 10); s.tube([(0, .690, .24), (0, .710, .04), (0, .750, -.18)], [.036, .046, .036], 'cloth', n=11, crease=80); board(s, loop([(-.34, .32), (.28, .32), (.27, .62), (0, .64), (-.32, .70)], 3), .05, 'plush', (0, 0, 0), (0, -90, 0), .018, crease=70)
        with s.at((q * (x + .005), .62, .32), (0, 90, 0)): curl(s, (0, -.03, 0), .058, .040, 'darkt', 1.15, steps=11)


def _boiler(s, w, n):
    """Copper, rolled round and riveted flat, on springs that really are, with the cushions of a first-class carriage."""
    x = w / 2 + .10; A = np.linspace(math.radians(-96), math.radians(96), 17); r0, r1 = .36, .42; d = .10; G = lambda a, r: (math.sin(a) * r, -math.cos(a) * r)
    s.paint('cop', 'gilt', C('#d8814a'), deep=(.40, .16, .12))
    def shell(r):
        P = [(-x, .36), (-x, .20)] + [(-x + r * .0 + (r1 - r) * 1.0 + (1 - math.cos(t)) * .20, .10 - math.sin(t) * .48) for t in np.linspace(0, math.pi / 2, 6)]; P += [(-p, z) for p, z in P[::-1]]; return P
    for y0, y1, lift in ((.24, .30, 0), ): block(s, (0, .27, 0), (2 * x - .02, .07, .76), 'cop', .02, crease=60)
    O = shell(r1); top = lambda p, z: .62 + .40 * max(0.0, min(1.0, (.16 - z) / .44)) ** 1.0
    inn = [(p * (1 - .055 / x), z + (.045 if z < .30 else 0)) for p, z in O]
    s.rings([[(p, .25, z), (p, top(p, z), z), (a, top(p, z) + .012, b), (a, .25, b)] for (p, z), (a, b) in zip(O, inn)], 'cop', closed=True, crease=40); s.tube([(p * .985, top(p, z) + .010, z + .015) for p, z in O], .022, 'brass', n=8, crease=80); s.tube([(p * 1.004, .34, z - (.004 if z < .3 else 0)) for p, z in O], .011, 'brass', n=6, crease=80)
    for q in (-1, 1):
        for e in (-1, 1):
            c = vec(q * (x - .12), 0, e * .26); s.tube([c + [math.cos(t) * .062, .025 + .205 * t / (TAU * 4), math.sin(t) * .062] for t in np.linspace(0, TAU * 4, 46)], .012, 'steel', n=6, crease=80); turned(s, [(.075, 0), (.075, .018), (.05, .028)], 'brass', at=tuple(c), n=14)
    for k in range(n):
        c = (k - (n - 1) / 2) * (w - .02) / n; pillow(s, (c, .385, .05), ((w - .02) / n - .012, .18, .70), 'cloth', power=4.4, pipe='pipe', n=22)
    quilt(s, w - .02, .46, 'cloth', max(2, int(round(w / .24))), 3, .060, (0, .47, -.305), (-5, 0, 0))
    with s.at((x - .006, .52, .06), (0, 90, 0)):                          # a gauge, for how comfortable it is
        turned(s, [(.075, 0), (.075, .022), (.062, .030), (.060, .024), (0, .024)], 'brass', rot=(90, 0, 0), n=18); s.blob((0, 0, .026), (.058, .058, .004), 'white', n=16, k=3); s.box((.012, .012, .032), (.008, .050, .004), 'red', rot=(0, 0, -45))


SEATS = (_chesterfield, _log, _barrel, _cloud, _forge, _sledge, _wings, _boiler)


@prop(F, 128, n=8, thrift=.30)
def DormSofa(s, i):
    """Seats before the hearth: a settee for two with its back to the door's side, an armchair, something for your feet and a low table, in the style's own way: 0 deep-buttoned, 1 logs and leaves, 2 barrels, 3 cloud, 4 iron and hide, 5 a sledge in furs, 6 velvet wings, 7 riveted copper."""
    dressed(s, i)
    with s.at(*SOFA):
        with s.at((0, 0, -1.45)): SEATS[i](s, 1.62, 2)
        with s.at((1.66, 0, .10), (0, -90, 0)): SEATS[i](s, .66, 1)
        with s.at((-1.52, 0, .20), (0, 20, 0)):                         # for your feet
            if i == 0: s.rings([s.ring((0, y, 0), a, a, 24) for y, a in ((.07, .30), (.10, .335), (.30, .335), (.33, .32))], 'plush', crease=60); pillow(s, (0, .345, 0), (.70, .15, .70), 'cloth', power=2.0, pipe='pipe', button='deep', n=24); [turned(s, [(.030, .08), (.032, .05), (.018, .02), (.024, 0)], 'darkt', at=(.22 * math.cos(a), 0, .22 * math.sin(a)), n=9) for a in (.8, 2.37, 3.94, 5.51)]
            elif i == 1: s.paint('capf', 'velvet', C(.96, .96, .96), slot='Fabric', motif='dots', motif_size=.17, motif_color='#ffffff'); turned(s, [(.13, 0), (.105, .05), (.10, .20), (.12, .27)], 'white', n=16); s.rings([s.ring((0, y, 0), a, a, 24) for y, a in ((.255, .10), (.245, .34), (.27, .375), (.34, .35), (.40, .26), (.43, .12), (.435, .01))], 'capf', crease=80); [s.tube([(math.cos(a) * .10, .262, math.sin(a) * .10), (math.cos(a) * .33, .252, math.sin(a) * .33)], .006, 'white', n=3) for a in np.linspace(0, TAU, 17)[:-1]]
            elif i == 2: [s.tube([(math.cos(a) * r, y, math.sin(a) * r) for a in np.linspace(0, TAU, 25)], .036, 'pipe', n=8, cap0=False, cap1=False, crease=80) for y, r in ((.036, .27), (.104, .285), (.172, .275), (.240, .285), (.308, .27))]; turned(s, [(.262, .01), (.262, .32)], 'darky', n=20); pillow(s, (0, .375, 0), (.60, .13, .60), 'cloth', power=2.0, pipe='pipe', n=22)
            elif i == 3: O = star(.45, .27, 5); pad(s, loop(O, 2), .24, 'cloth', (0, .118, 0), (-90, 0, 0), plump=.10, back='plush', crease=80)
            elif i == 4: s.paint('emberc', 'glow', C('#ff7a2a'), hot=C('#ffd070'), cool=C('#a83010'), glow=.7); turned(s, [(.24, 0), (.30, .02), (.31, .14), (.30, .26), (.32, .29), (.31, .31)], 'iron', n=20); [s.blob((math.cos(a) * .298, .15, math.sin(a) * .298), (.030, .055, .016), 'emberc', n=8, k=5, rot=(0, 90 - math.degrees(a), 0)) for a in np.linspace(0, TAU, 9)[:-1]]; pillow(s, (0, .355, 0), (.62, .14, .62), 'cloth', power=2.0, pipe='pipe', n=22)
            elif i == 5: s.paint('fur', 'fur', C('#fff6ec'), freq=11.); s.rings([s.ring((0, y, 0), a, a, 24) for y, a in ((0, .24), (.04, .34), (.16, .385), (.27, .33), (.32, .24))], 'white', crease=80); pillow(s, (0, .325, 0), (.56, .16, .56), 'cloth', power=2.0, pipe='fur', n=22)
            elif i == 6:                                                # a pumpkin, gone soft
                R = 10; s.rings([[(math.cos(a) * r * (1 - .10 * abs(math.cos(a * R / 2)) ** 3), y, math.sin(a) * r * (1 - .10 * abs(math.cos(a * R / 2)) ** 3)) for a in np.linspace(0, TAU, 4 * R + 1)[:-1]] for y, r in ((0, .22), (.04, .32), (.17, .385), (.30, .35), (.38, .22), (.37, .08), (.355, .01))], 'cloth', crease=80); cane(s, [(0, .35, 0), (.01, .42, 0), (.05, .455, .02)], [(0, .034), (1, .020)], 'pipe', 6, 9)
            else: s.tube([(math.cos(t) * .20, .03 + .24 * t / (TAU * 4.5), math.sin(t) * .20) for t in np.linspace(0, TAU * 4.5, 80)], .018, 'steel', n=7, crease=80); turned(s, [(.26, 0), (.26, .025), (.18, .035)], 'brass', n=22); turned(s, [(.22, .262), (.30, .275), (.305, .30), (.29, .31)], 'cop' if 'cop' in s.paints else 'copper', n=22); pillow(s, (0, .365, 0), (.62, .15, .62), 'cloth', power=2.0, pipe='pipe', button='deep', n=24)
        with s.at((0, 0, .10)):                                         # the low table
            if i == 0: [tome(s, (.012 * (-1) ** k, .070 * k, 0), (.56 + .03 * (k % 3), .070, .80 - .04 * (k % 2)), 3 * k + 1, (0, (6, -9, 4, -5, 8)[k], 0)) for k in range(5)]; block(s, (0, .372, 0), (.80, .045, 1.02), 'darkz', .014); y = .395
            elif i == 1: s.paint('ringed', 'oak', C(.99, .93, .80), grain='t'); s.rings([s.ring((0, h, 0), a, a, 22, shape=lambda t, p, h=h: p * [1 + .10 * math.sin(5 * t) * max(0, .3 - h) * 3, 1, 1 + .10 * math.sin(5 * t) * max(0, .3 - h) * 3]) for h, a in ((0, .52), (.07, .42), (.28, .39), (.36, .42), (.372, .40))], 'darkt', crease=60, cap1='ringed'); y = .372
            elif i == 2: [block(s, (0, h, e * .36), (1.0, .125, .045), 'woodx', .010) for h in (.085, .245) for e in (-1, 1)]; [block(s, (q * .48, h, 0), (.045, .125, .70), 'woodz', .010) for h in (.085, .245) for q in (-1, 1)]; [block(s, (q * .455, .165, e * .335), (.05, .32, .05), 'darky', .008) for q in (-1, 1) for e in (-1, 1)]; block(s, (0, .350, 0), (1.10, .045, .84), 'woodx', .014); y = .372
            elif i == 3: s.paint('moonc', 'marble', C('#fff2c8')); O = star(.34, .15, 5); board(s, O, .06, 'gold', (0, .035, 0), (-90, 0, 0), .014); turned(s, [(.07, .05), (.045, .12), (.05, .20), (.085, .29), (.20, .335)], 'gold', n=16); turned(s, [(.20, .325), (.52, .335), (.545, .355), (.53, .378), (0, .378)], 'moonc', n=30); y = .378
            elif i == 4: s.rings([[(a * w * .62, h, b * w * .46) for a, b in loop([(-1, -1), (1, -1), (1, 1), (-1, 1)], 1)] for h, w in ((0, .80), (.06, .74), (.12, .46), (.22, .42), (.28, .62), (.315, .80))], 'iron', crease=30); block(s, (0, .345, 0), (1.06, .065, .82), 'stone', .018); y = .377
            elif i == 5: s.paint('iced', 'marble', C('#7ac0f0')); s.rings([s.ring((0, h, 0), .54 * w, .42 * w, 26, power=4.5) for h, w in ((0, .90), (.05, .99), (.26, 1.0), (.345, .95), (.372, .86))], 'iced', crease=60); y = .372
            elif i == 6: legs(s, .86, .58, .30, .032, .03, mat='darkt', foot_mat='gold'); O = [(-.62, 0), (-.40, .41), (.40, .41), (.62, 0), (.40, -.41), (-.40, -.41)]; board(s, O, .055, 'darkx', (0, .325, 0), (-90, 0, 0), .014); e = [(a, .350, -b) for a, b in O]; s.tube(e + e[:1], .013, 'gold', n=6, cap0=False, cap1=False); y = .3525
            else:
                turned(s, [(.26, 0), (.27, .03), (.10, .06), (.07, .16), (.09, .27), (.20, .315)], 'iron', n=20); T = 16; O = [(q * math.cos(a), q * math.sin(a)) for k in range(T) for q, a in ((.50, TAU * (k - .30) / T), (.565, TAU * (k - .16) / T), (.565, TAU * (k + .16) / T), (.50, TAU * (k + .30) / T))]; board(s, O, .055, 'brass', (0, .342, 0), (-90, 0, 0), .010); turned(s, [(.40, .365), (.40, .373), (0, .373)], 'darkt', n=28); y = .373
            tea(s, y, ('#f4efe4', '#9ac86a', '#8ad0e8', '#3a3f8a', '#d8482e', '#e8f4ff', '#7a3a8a', '#e89a5a')[i], i + 2)
