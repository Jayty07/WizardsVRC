"""What used to stand in Starfall Castle in rows of the same: the notice boards in the welcome hall, the window seats round the commons, the four fires to talk at (family Hall). No two alike now."""
import math

import numpy as np

from fine import *
from hall_books import READ
from hall_elements import FORGE, GALE
from hall_grotto import SEA
from hall_inn import INN
from hall_kit import *
from hall_market import FAIR
from hall_spirits import EVEN, TOMB
from hall_tree import TREE, birds_, twigs
from hall_upper import CATS, DOZE
from props import prop

FROST = Wear(wood='#8a9ac8', dark='#3a4a7a', cloth='#4a8ad8', cloth2='#e8f4ff', trim='#ffffff', metal='#c8dcff', motif='snow', motif_size=.17, motif_color='#ffffff', glow='#a8e8ff', accent='#ff8a5a', leaf='#6ab8a8', stone='#cfe4f8', paint='#f0f8ff')
MYTH = Wear(wood='#a8683a', dark='#4a2a3a', cloth='#c8a03a', cloth2='#6a4ac0', trim='#fff0c0', metal='#ffd060', motif='star', motif_size=.16, motif_color='#fff0a0', glow='#ffe890', accent='#e0584a', leaf='#6ab04a', stone='#e0d0b8', paint='#fff4dc')
FERN = Wear(wood='#8a6038', dark='#4a3424', cloth='#5aa848', cloth2='#ff9ac0', trim='#fff4c8', metal='#e8c860', motif='leaf', motif_size=.17, motif_color='#b8e890', motif_turn=1, glow='#e8ffa0', accent='#e87a4a', leaf='#6fc04a', stone='#c8c8a8')


# ------------------------------------------------------------------ boards to hang words on
def board_(s, w=3.5, h=2.35, foot=-2.32, post='woody', depth=.12, r=.075):
    """The middle of a notice board, its face at z .02, on two posts that stand on the floor 'foot' under it."""
    s.paint('cork', 'stone', C('#c08a58'), crack=9.); block(s, (0, 0, -.06), (w + .16, h + .16, .09), 'darkx', .02); s.mesh([(-w / 2, -h / 2, .02), (w / 2, -h / 2, .02), (w / 2, h / 2, .02), (-w / 2, h / 2, .02)], [(0, 1, 2, 3)], 'cork'); block(s, (0, 0, -.005), (w, h, .046), 'cork', 0)
    for q in (-1, 1):
        turned(s, [(r * 1.9, 0), (r * 2.0, .03), (r * 1.5, .10), (r * 1.1, .16), (r, .30), (r, -foot + h / 2 + .10), (r * 1.3, -foot + h / 2 + .13), (r * .6, -foot + h / 2 + .17)], post, at=(q * (w / 2 + .10), foot, -.05), n=12)
    s.name.startswith('NoticeBoard') and behind_(s, w, h)


def behind_(s, w, h, z=-.105):
    """The back of a notice board, which is where whoever looks after it keeps their things: braced, chalked on, a shelf let in across it. (Which board: by its number.)"""
    k = int(s.name[-1]) if s.name[-1].isdigit() else 0; r = np.random.default_rng(k + 60); s.paint('slateb', 'plain', C(('#4a3a5a', '#3a4a4a', '#4a3034', '#34405a', '#3a4436')[k % 5]), brush=.16); H, W = h / 2, w / 2; layers(s, [(-W - .02, -H - .02), (W + .02, -H - .02), (W + .02, H + .02), (-W - .02, H + .02)][::-1], [(0, z + .01), (0, z - .012)], 'slateb')
    [block(s, (0, y, z - .022), (w + .16, .12, .035), 'woodx', .006) for y in (-H + .02, H - .02)]; [block(s, (q * (W - .02), 0, z - .022), (.12, h, .035), 'woody', .006) for q in (-1, 1)]; q = 1 if k % 2 else -1; a = math.atan2(h - .2, W * .9)
    with s.at((q * W * .52, 0, z - .020), (0, 0, math.degrees(a) * q)):
        block(s, (0, 0, 0), (math.hypot(h - .2, W * .9), .10, .030), 'woodx', .006)
    P = (('star', 'moon', 'paw', 'fish', 'crown', 'what'), ('sun', 'leaf', 'heart', 'moth', 'star', 'drop'), ('ghost', 'web', 'key', 'moon', 'eye', 'star'), ('fish', 'fish', 'drop', 'star', 'paw', 'heart'), ('note', 'swirl', 'heart', 'flame', 'moth', 'sun'))[k % 5]
    for i, (n, (x, y)) in enumerate(zip(P, ((-.66, .16), (-.20, .56), (.24, .20), (.66, .56)))):          # chalk
        s.stamp(n, (-q * x * W, y * H, z - .012), .62 + .10 * (i % 3), ('#f4ecd8', '#ffb8c8', '#a8e0f0', '#ffe49a')[(i + k) % 4], normal=(0, 0, -1), turn=float(r.uniform(-14, 14)), only='slateb')
    y = -H * .46; x0 = -q * W * .34; block(s, (x0, y, z - .13), (W * 1.02, .04, .24), 'woodx', .006); [s.tube([(x0 + e * W * .40, y - .20, z - .01), (x0 + e * W * .40, y - .01, z - .21)], .016, 'iron', n=4) for e in (-1, 1)]; y += .02
    turned(s, [(.055, 0), (.065, .12), (.045, .14), (.05, .17), (.035, .17), (.03, .10), (0, .10)], 'pot', (x0 - .42, y, z - .13), n=9, cap0=True); s.tube([(x0 - .42, y + .10, z - .13), (x0 - .38, y + .32, z - .14)], .010, 'woody', n=4); [s.tube([(x0 - .20 + .10 * (j == 1), y + .030 + .050 * (j == 1), z - .22 + .02 * j), (x0 + .16 + .10 * (j == 1), y + .030 + .050 * (j == 1), z - .20 + .05 * j)], .030, 'page', n=7) for j in range(2)]
    s.tube([(x0 + .30, y + .022, z - .20), (x0 + .46, y + .022, z - .07)], .013, 'woody', n=5); block(s, (x0 + .465, y + .030, z - .065), (.11, .05, .045), 'iron', .006, (0, 40, 0)); fur(s, 'mousy', ('#b8a8b8', '#a87a5a', '#e0d0c0', '#7a7488', '#c89a70')[k % 5]); m = s.joint('Mouse', (x0 + .02, y, z - .13)); breathe(s, m, 3.4, .07); X = x0 - .02; Y = y + .11; ball(s, (X, Y + .035, z - .12), (.085, .058, .062), 'mousy', n=9, k=5, bone=m); ball(s, (X - .075, Y + .030, z - .125), (.046, .042, .044), 'mousy', n=8, k=5, bone=m); [ball(s, (X - .070, Y + .070, z - .125 + e * .032), (.012, .028, .024), 'mousy', n=6, k=4, bone=m) for e in (-1, 1)]; s.tube([(X + .07, Y + .02, z - .12), (X + .14, Y + .0, z - .15), (X + .10, Y - .01, z - .20)], [(0, .010), (1, .003)], 'mousy', n=4, bone=m); s.fx('zzz', (X - .06, Y + .12, z - .13), 'Mouse', n=2, size=.08)
    l = s.joint('Hook', (q * W * .72, H * .40, z - .06)); s.move(l, 4.3, None, rz=[0, 6, 0, -6]); s.tube([(q * W * .72, H * .40, z - .0), (q * W * .72, H * .40, z - .08)], .012, 'iron', n=4); [s.tube([(q * W * .72 + e * .03, H * .40 - .01, z - .066), (q * W * .72 + e * .075, H * .40 - .36, z - .07), (q * W * .72 + e * .06, H * .40 - .72, z - .068)], [(0, .035), (.4, .062), (1, .07)], ('cloth', 'cloth2', 'accent')[k % 3], n=6, flat=(1, .3), crease=80, bone=l) for e in (-1, 1)]


def notes(s, at):
    """Slips of paper pinned at its edges: (x, y, turn, pin)."""
    for x, y, a, m in at:
        block(s, (x, y, .024), (.30, .36, .010), 'page', 0, (0, 0, a)); ball(s, (x, y + .14, .036), (.022, .022, .018), m, n=7, k=4)


@prop('Hall', n=5, ground=None)
def NoticeBoard(s, i):
    """Boards the castle hangs its words on, on their own two feet: 0 the house rules, and the porter who wrote them, 1 the dorms', a house itself, somebody asleep on its roof, 2 who's here, their hats on its pegs, 3 the thank-yous, all flowers, 4 the way about, as big as a ship's."""
    (INN, CATS, FAIR, FERN, READ)[i].on(s); s.paint('beak', 'glaze', C('#f0a030')); w, h = 3.5, 2.35; T = h / 2
    if i == 0:
        board_(s); [cane(s, [(q * (w / 2 + .02), -T - .02, .03), (q * (w / 2 + .05), 0, .05), (q * (w / 2 + .02), T + .02, .03)], .055, 'woody', 8, 8) for q in (-1, 1)]; [cane(s, [(-w / 2 - .06, y, .03), (0, y + .02 * g, .06), (w / 2 + .06, y, .03)], .055, 'woodx', 10, 8) for g, y in ((-1, -T - .03), (1, T + .03))]; [ball(s, (q * (w / 2 + .04), g * (T + .03), .05), .085, 'gold', n=10, k=6) for q in (-1, 1) for g in (-1, 1)]
        s.paint('dog', 'velvet', C('#b88a5a')); s.paint('muzzle', 'velvet', C('#fff0dc')); ball(s, (0, T + .16, .02), (.34, .20, .20), 'cloth', n=14, k=7); H = head(s, (0, T + .26, .06), .26, 'dog', ears='flop', iris='#5a3a1a', turn=(46, 16), sleepy=.25, brow='darkx')
        with s.at((0, T + .66, .06), (-6, 0, 0), bone=H):
            turned(s, [(.21, .0), (.215, .10), (.24, .16), (.20, .19), (.02, .20)], 'cloth', n=18); turned(s, [(.218, .02), (.222, .03), (.222, .06), (.218, .07)], 'gold', n=18, cap0=False, cap1=False); board(s, oval(.20, .10, 12, (0, .0)), .018, 'ink', (0, .01, .16), (100, 0, 0), .004); board(s, star(.05, .022), .014, 'gold', (0, .115, .232), bevel=.003)
        [ball(s, (q * .30, T + .055, .13), (.10, .075, .10), 'dog', n=10, k=6) for q in (-1, 1)]; s.ringtube((.62, T - .10, .10), .09, .012, 'gold', n=16, k=5, rot=(0, 20, 0)); k_ = s.joint('Keys', (.62, T + .03, .08)); s.move(k_, 3.4, None, rz=[0, 7, 0, -7]); [(s.tube([(.62 + .03 * d, T - .18, .10), (.62 + .05 * d, T - .36 - .02 * d, .11)], .012, m, n=5, bone=k_), block(s, (.645 + .05 * d, T - .35 - .02 * d, .11), (.045, .04, .012), m, 0, bone=k_)) for d, m in ((-1, 'gold'), (0, 'silver'), (1, 'copper'))]; s.tube([(.62, T + .04, .08), (.62, T - .02, .10)], .010, 'gold', n=5)
        notes(s, ((-1.58, .92, 6, 'red'), (1.58, .30, -7, 'gold'), (-1.60, -.86, -5, 'gold'), (1.56, -.90, 8, 'red')))
    elif i == 1:
        board_(s, post='woody'); [block(s, (q * (w / 2 + .03), 0, .02), (.12, h + .10, .12), 'woody', .02) for q in (-1, 1)]; block(s, (0, -T - .04, .03), (w + .30, .12, .16), 'woodx', .02); s.paint('tiles', 'velvet', C('#c8583a')); A = (w / 2 + .34, T - .02); B = (0, T + .92)
        s.slab([(-w / 2 - .02, T - .01), (w / 2 + .02, T - .01), (.06, B[1] - .06), (-.06, B[1] - .06)], .12, 'planky', c=(0, 0, -.02))
        for q in (-1, 1):
            for r in range(5):
                u0, u1 = r / 5, (r + 1.25) / 5; a, b = [np.array([q * (A[0] + (B[0] - A[0]) * min(1, u)), A[1] + (B[1] - A[1]) * min(1, u)]) for u in (u0, u1)]; n = np.array([(B[1] - A[1]) * q, A[0]]); n /= np.linalg.norm(n); block(s, (*((a + b) / 2 + n * (.045 + .012 * (r % 2))), .06), (float(np.linalg.norm(b - a)), .035, .36), 'tiles', .010, (0, 0, math.degrees(math.atan2((b - a)[1], (b - a)[0]))))
        s.tube([(0, B[1] + .05, -.13), (0, B[1] + .05, .25)], .05, 'gold', n=8); block(s, (1.02, T + .72, -.02), (.24, .56, .22), 'clay', .02); block(s, (1.02, T + 1.01, -.02), (.30, .06, .28), 'stone', .01); s.fx('smoke', (1.02, T + 1.10, -.02), n=3, size=.12, rise=.5)
        [(s.ringtube((x, T + .34, .055), .13, .020, 'white', n=14, k=5), board(s, oval(.125, .125, 14), .02, 'pane', (x, T + .34, .045), bevel=0), s.tube([(x - .12, T + .34, .06), (x + .12, T + .34, .06)], .010, 'white', n=4), s.tube([(x, T + .22, .06), (x, T + .46, .06)], .010, 'white', n=4)) for x in (-.36, .36)]; lit(s, (0, T + .34, .20), .8, None, .3)
        s.paint('cat', 'velvet', C('#4a4458')); c = np.array([-.86, T + .50, .06]); j = s.joint('Cat', c); breathe(s, j, 4.4, .06)
        with s.at((0, 0, 0), bone=j):
            ball(s, c + [0, .10, 0], (.30, .15, .17), 'cat', n=14, k=7); ball(s, c + [-.24, .10, .05], (.13, .11, .11), 'cat', n=12, k=6); [s.tube([c + [-.27 + d, .18, .05], c + [-.28 + d * 1.2, .27, .05]], [.045, .006], 'cat', n=5) for d in (-.05, .06)]; cane(s, [c + [.24, .08, .04], c + [.34, .0, .16], c + [.16, -.02, .21], c + [-.06, .0, .20]], [(0, .035), (1, .022)], 'cat', 8, 6)
        s.fx('zzz', c + [-.26, .28, .08], n=2)
        notes(s, ((-1.58, .86, -6, 'red'), (1.58, -.80, 7, 'gold')))
        [(pot(s, 'bowl', .15, .20, 'pot', (q * 1.30, -T + .02, .10), 12), [flower(s, (q * 1.30 + .09 * d, -T + .32 + .05 * (d == 0), .13), .065, 6, ('petal', 'accent', 'cloth2')[d + 1], bone=None) for d in (-1, 0, 1)], [s.tube([(q * 1.30 + .04 * d, -T + .10, .10), (q * 1.30 + .09 * d, -T + .325 + .05 * (d == 0), .13)], .010, 'stem', n=4) for d in (-1, 0, 1)]) for q in (-1, 1)]
    elif i == 2:
        board_(s); s.paint('red_', 'velvet', C('#d8463a')); [cane(s, [(-w / 2 - .10, y, .03), (-w / 4, y + g * .05, .05), (0, y + g * .02, .06), (w / 4, y + g * .05, .05), (w / 2 + .10, y, .03)], .055, 'red_', 14, 8) for g, y in ((-1, -T - .03), (1, T + .03))]; [cane(s, [(q * (w / 2 + .03), -T, .03), (q * (w / 2 + .06), 0, .05), (q * (w / 2 + .03), T, .03)], .05, 'gold', 8, 8) for q in (-1, 1)]
        [curl(s, (q * (w / 2 + .12), T + .16, .03), .12, .035, 'gold', way=q) for q in (-1, 1)]; block(s, (0, -T - .16, .06), (w + .1, .14, .08), 'woodx', .02)
        for k, (x, m, a) in enumerate(((-1.30, 'b1', -12), (-.65, 'b4', 9), (0, 'cloth', -6), (.65, 'b2', 14), (1.30, 'b3', -9))):
            s.tube([(x, -T - .16, .08), (x, -T - .15, .22)], .022, 'gold', n=6); ball(s, (x, -T - .15, .235), .032, 'gold', n=7, k=5); j = s.joint('Hat%d' % k, (x, -T - .15, .20)); s.move(j, 4.4, .3 * k, rz=[a * .4, a, a * .5, a * .1])
            if k % 2 == 0:
                hat(s, (x, -T - .30, .20), .20, .42, m, bone=j, bend_=.5 * (1 if a > 0 else -1), tilt=(0, 0, a * .5))
            else:
                cane(s, [(x - .10, -T - .12, .20), (x - .12, -T - .44, .23), (x - .15, -T - .74, .22)], .040, m, 6, 7, bone=j); cane(s, [(x + .08, -T - .12, .20), (x + .12, -T - .40, .22), (x + .10, -T - .62, .24)], .040, m, 6, 7, bone=j); s.tube(bend([(x - .10, -T - .12, .20), (x, -T - .085, .21), (x + .08, -T - .12, .20)], 5), .042, m, n=7, bone=j); [s.tube([(x + d - .15, -T - .73, .22), (x + d - .152, -T - .81, .22)], .010, 'trim', n=4, bone=j) for d in (-.02, .02)]
        bird(s, (-.52, T + .08, .06), .12, 'b2', belly='cloth2', quill='b0', crest='accent', hooked=True, face=20, name='Parrot'); s.fx('notes', (-.40, T + .50, .15), n=2); board(s, star(.20, .09), .05, 'gold', (.42, T + .22, .05), bevel=.012); s.tube([(.42, T + .02, .05), (.42, T + .12, .05)], .02, 'gold', n=6)
        notes(s, ((-1.58, .92, 5, 'gold'), (1.58, .86, -7, 'gold')))
    elif i == 3:
        board_(s, post='woody'); P = loop([(-w / 2 - .02, -T), (0, -T - .05), (w / 2 + .02, -T), (w / 2 + .07, 0), (w / 2 + .02, T), (0, T + .08), (-w / 2 - .02, T), (-w / 2 - .07, 0)], 4); P = [(x, y, .035) for x, y in P]; s.tube(P + P[:1], .060, 'woodx', n=8); r = np.random.default_rng(4)
        for k in range(len(P)):
            a, b = np.array(P[k]), np.array(P[(k + 1) % len(P)]); d = b - a; s.tube([a + [.05 * math.sin(k * 1.9), .05 * math.cos(k * 1.9), .05], b + [.05 * math.sin(k * 1.9 + 1.9), .05 * math.cos(k * 1.9 + 1.9), .05]], .018, 'stem', n=5)
            for m in range(2):
                q = a + d * r.random() + [0, 0, .045]; t = r.uniform(0, TAU); blade(s, q, q + [math.cos(t) * .16, math.sin(t) * .16, .05], .09, 'leaf', .10, n=3)
            q = a + d * .5; out = np.array([q[0] / w * 2, q[1] / T, 0]); out /= np.linalg.norm(out) + 1e-9
            if k % 2 == 0:
                flower(s, q + out * .02 + [0, 0, .045], (.13, .09, .11)[k % 3], (6, 5, 7)[k % 3], ('petal', 'white', 'accent', 'cloth2')[k // 2 % 4], face=(out[0] * .4, out[1] * .4 + .2, 1), cup=.12)
        s.paint('pink', 'glaze', C('#ff6a8a')); H = loop([(0, -.20), (.12, -.09), (.22, .03), (.20, .15), (.10, .18), (0, .10), (-.10, .18), (-.20, .15), (-.22, .03), (-.12, -.09)], 2); j = s.joint('Heart', (0, T + .34, .05)); s.move(j, 1.6, None, big=[1, 1.10, 1, 1.06, 1]); layers(s, H, [(.05, -.05), (0, -.02), (0, .02), (.05, .06)], 'pink', (0, T + .34, .05), crown=.03, bone=j); s.tube([(0, T + .04, .04), (0, T + .30, .04)], .022, 'gold', n=6); s.fx('hearts', (0, T + .50, .10), n=3)
        [bird(s, (q * .62, T + .10, .05), .10, 'white', belly='white', quill='cloth2', name='Dove%d' % (q > 0), face=-q * 40) for q in (-1, 1)]; s.fx('petals', (0, T, .22), n=4, spread=1.4, rise=1.9)
    else:
        w, h = 3.9, 2.55; T = h / 2; board_(s, w, h, -2.73, r=.09); s.paint('par', 'paper', C('#f0dcae')); [turned(s, [(.02, -w / 2 - .26), (.07, -w / 2 - .24), (.05, -w / 2 - .17), (.10, -w / 2 - .14), (.10, -w / 2 - .08), (.085, -w / 2 - .06), (.085, w / 2 + .06), (.10, w / 2 + .08), (.10, w / 2 + .14), (.05, w / 2 + .17), (.07, w / 2 + .24), (.02, w / 2 + .26)], 'gold', at=(0, y, .05), rot=(0, 0, 90), n=12) for y in (-T - .06, T + .06)]; [s.tube([(-w / 2 + .02, y, .05), (w / 2 - .02, y, .05)], .115, 'par', n=12) for y in (-T - .06, T + .06)]
        [block(s, (q * (w / 2 + .05), 0, .0), (.14, h - .1, .14), 'woody', .02) for q in (-1, 1)]; c = np.array([0, T + .60, .03]); s.ringtube(c, .34, .040, 'gold', n=26, k=7); board(s, oval(.33, .33, 24), .04, 'cloth', c - [0, 0, .02], bevel=0); [s.tube([(q * .16, T + .10, .03), (q * .24, T + .37, .03)], [.05, .035], 'gold', n=7) for q in (-1, 1)]
        [board(s, [(-.045, 0), (0, -.02), (.045, 0), (0, L)], .018, m, c + [0, 0, .008], (0, 0, a), .004) for a, L, m in ((45, .20, 'silver'), (135, .20, 'silver'), (225, .20, 'silver'), (315, .20, 'silver'), (0, .29, 'gold'), (90, .29, 'gold'), (180, .29, 'gold'), (270, .29, 'gold'))]; n_ = s.joint('Needle', c); s.move(n_, 11.0, None, rz=[0, 70, 52, 130, 118, 40, -20, 0]); [s.tube([c + [0, 0, .045], c + [0, g * .26, .045]], [.026, .004], m, n=5, flat=(1, .5), bone=n_) for g, m in ((1, 'red'), (-1, 'white'))]; ball(s, c + [0, 0, .045], (.035, .035, .030), 'gold', n=9, k=5)
        [bird(s, (q * 1.28, T + .165, .05), .15, ('woodx' if q < 0 else 'accent'), belly='trim', quill='cloth', name='Owl%d' % (q > 0), face=-q * 18, iris='#ffb020', long_=1.0, tail=.5) for q in (-1, 1)]
        for q in (-1, 1):
            j = s.joint('Lamp%d' % (q > 0), (q * (w / 2 + .30), T - .02, .08)); s.move(j, 3.6, None, rz=[0, 5, 0, -5]); cane(s, [(q * (w / 2 + .08), T - .10, .02), (q * (w / 2 + .20), T + .08, .06), (q * (w / 2 + .30), T, .08)], .022, 'gold', 7, 7); chain(s, (q * (w / 2 + .30), T - .01, .08), (q * (w / 2 + .30), T - .18, .08)); ball(s, (q * (w / 2 + .30), T - .31, .08), (.10, .13, .10), 'pane', n=10, k=6, bone=j); turned(s, [(.03, .02), (.10, .0), (.105, -.02), (.04, -.04)][::-1], 'gold', at=(q * (w / 2 + .30), T - .19, .08), n=12, bone=j); turned(s, [(.02, -.03), (.07, 0), (.09, .03)], 'gold', at=(q * (w / 2 + .30), T - .44, .08), n=12, bone=j); lit(s, (q * (w / 2 + .30), T - .31, .16), .9, j, .4)
        notes(s, ((-1.78, .98, 5, 'red'), (1.78, -1.0, -7, 'red')))


# ------------------------------------------------------------------ seats round the wall
def bench_(s, front='dplanky', top='woodx', cloths=('cloth', 'cloth2', 'cloth'), feet_='gold', deep=.96):
    """What the seven window seats have in common: 3.5 m of bench standing on z 0, three cushions on it that give."""
    block(s, (0, .05, deep / 2 + .02), (3.36, .10, deep - .08), 'darkx', .015); block(s, (0, .27, deep / 2 + .01), (3.26, .36, deep - .14), front, .02); block(s, (0, .475, deep / 2 + .015), (3.52, .075, deep), top, .022)
    if feet_:
        [ball(s, (q * 1.60, .06, z), .075, feet_, n=9, k=6) for q in (-1, 1) for z in (.12, deep - .06)]
    for k, x in enumerate((-1.1, 0, 1.1)):
        cushion(s, (x, .565, deep / 2 + .02), (1.04, .14, deep - .14), cloths[k], name='Seat%d' % k, pipe='pipe', button='gold')


@prop('Hall', n=7, solid=True)
def WindowSeat(s, i):
    """A seat for three at the foot of the commons' garden wall, one from each college: 0 fire's, 1 ice's, 2 storm's, 3 myth's, 4 life's, 5 death's, 6 balance's. Its back at z 0, 3.6 wide, some 2.7 high."""
    (FORGE, FROST, GALE, MYTH, FERN, TOMB, EVEN)[i].on(s); s.paint('beak', 'glaze', C('#ff9a3a'))
    if i == 0:                      # an oven's mouth, a salamander asleep in the warm along the top of it
        bench_(s, 'clay', 'stone', ('cloth', 'cloth2', 'cloth')); s.paint('brick', 'stone', C('#b85a3a'), crack=3.); s.paint('sal', 'velvet', C('#ff7a2a')); s.paint('coal', 'glow', C('#ff6a20'), hot=C('#ffd080'))
        for k in range(11):
            a = math.radians(180 * (k + .5) / 11); c, d = math.cos(a), math.sin(a); block(s, (c * 1.46, .92 + d * 1.30, .15), (.40, .40, .28), ('brick', 'clay', 'brick')[k % 3], .03, (0, 0, math.degrees(a) - 90))
        [block(s, (q * 1.46, .72, .15), (.42, .46, .28), 'brick', .03) for q in (-1, 1)]; s.slab([(math.cos(a) * 1.34, .90 + math.sin(a) * 1.18) for a in np.linspace(0, math.pi, 17)] + [(-1.34, .50), (1.34, .50)], .06, 'darkx', c=(0, 0, .035)); [s.tube([(x, .52, .08), (x, .92 + 1.16 * math.sqrt(max(0, 1 - (x / 1.34) ** 2)), .08)], .022, 'iron', n=6) for x in (-.9, -.45, 0, .45, .9)]; s.slab([(math.cos(a) * 1.10, .74 + math.sin(a) * .62) for a in np.linspace(0, math.pi, 13)], .012, 'coal', c=(0, 0, .072)); s.fx('flame', (0, 1.05, .12), size=.34); s.fx('flame', (-.55, .98, .12), size=.26); s.fx('flame', (.55, .98, .12), size=.26); lit(s, (0, 1.15, .22), 2.0, None, .34); s.fx('sparks', (0, 1.3, .16), n=5)
        c = np.array([0, 2.40, .16]); j = s.joint('Sal', c); breathe(s, j, 5.0, .06)
        with s.at((0, 0, 0), bone=j):
            cane(s, [c + [.62, .02, 0], c + [.24, .09, .02], c + [-.22, .09, .03], c + [-.52, .06, .06]], [(0, .06), (.4, .14), (.8, .12), (1, .10)], 'sal', 10, 9); ball(s, c + [-.66, .08, .09], (.17, .095, .13), 'sal', n=13, k=7); [ball(s, c + [-.70, .16, .09 + .08 * q], .035, 'glow', n=7, k=5) for q in (-1, 1)]; [s.spike(c + [x, h_, .02], c + [x + .04, h_ + .13, .02], .045, 'coal', n=5, steps=1) for x, h_ in ((-.32, .18), (-.14, .19), (.04, .18), (.22, .14), (.40, .08))]
        cane(s, [c + [.58, .03, 0], c + [.88, -.04, .02], c + [1.12, -.28, .05], c + [1.22, -.52, .10]], [(0, .06), (1, .012)], 'sal', 9, 7); [s.tube([c + [x, .02, .08], c + [x - .04, -.03, .19], c + [x - .05, -.12, .19]], [.045, .035, .03], 'sal', n=6) for x in (-.40, .30)]; s.fx('smoke', c + [-.84, .12, .12], n=2, size=.07, rise=.35)
        [(turned(s, [(.10, 0), (.12, .03), (.05, .07), (.04, .22), (.13, .28), (.15, .36), (.12, .37)], 'iron', at=(q * 1.68, .51, .30), n=12), s.fx('flame', (q * 1.68, .94, .30), size=.20), ball(s, (q * 1.68, .88, .30), (.10, .05, .10), 'coal', n=9, k=5)) for q in (-1, 1)]
    elif i == 1:                    # an arch of cut ice, a penguin at the end of it who has the best seat
        bench_(s, 'stone', 'white', ('cloth', 'cloth2', 'cloth'), 'silver'); s.paint('ice', 'glass', C('#bfe6ff'), glow=.25); s.paint('snowy', 'plain', C('#f6fbff'), brush=.05)
        for k in range(9):
            a = math.radians(180 * (k + .5) / 9); c, d = math.cos(a), math.sin(a); block(s, (c * 1.44, .94 + d * 1.28, .16), (.52, .34, .30), 'ice' if k % 2 else 'stone', .035, (0, 0, math.degrees(a) - 90))
        [block(s, (q * 1.44, .72, .16), (.36, .46, .30), 'ice', .035) for q in (-1, 1)]; s.slab([(math.cos(a) * 1.32, .90 + math.sin(a) * 1.16) for a in np.linspace(0, math.pi, 17)] + [(-1.32, .50), (1.32, .50)], .05, 'cloth', c=(0, 0, .03))
        for g in range(6):
            a = g * 60; p = np.array([0, 1.38, .07]); d = np.array([math.sin(math.radians(a)), math.cos(math.radians(a)), 0]); e = np.array([d[1], -d[0], 0]); s.tube([p, p + d * .52], .026, 'silver', n=6); [s.tube([p + d * u, p + d * (u + .11) + e * q * .12], [.022, .010], 'silver', n=5) for u in (.20, .34) for q in (-1, 1)]; ball(s, p + d * .53, .036, 'glow', n=7, k=5)
        ball(s, (0, 1.38, .08), .06, 'glow', n=9, k=6); P = [(math.cos(a) * 1.57, .96 + math.sin(a) * 1.42, .16) for a in np.linspace(math.pi * .90, math.pi * .10, 13)]
        for k, (x, y, z) in enumerate(P):
            ball(s, (x, y + .04, z), (.24, .10 + .02 * (k % 3), .20), 'snowy', n=10, k=6)
            if k % 2 == 0:
                L = .16 + .08 * ((k * 5) % 3); s.tube([(x * .93, y - .02, z + .12), (x * .93, y - .06 - L, z + .13)], [.034, .004], 'ice', n=5)
        s.paint('pen', 'velvet', C('#2f3a5a')); p = np.array([1.52, .512, .42]); b = s.joint('Penguin', p); s.move(b, 3.0, None, rz=[0, 7, 0, -7])
        with s.at((0, 0, 0), bone=b):
            ball(s, p + [0, .20, 0], (.15, .21, .14), 'pen', n=13, k=8); ball(s, p + [0, .19, .045], (.115, .17, .11), 'snowy', n=12, k=7); [s.tube([p + [q * .13, .30, 0], p + [q * .20, .18, .03], p + [q * .18, .08, .05]], [.04, .045, .012], 'pen', n=6, flat=(.5, 1)) for q in (-1, 1)]; [ball(s, p + [q * .065, .012, .07], (.055, .020, .075), 'beak', n=8, k=4) for q in (-1, 1)]; s.tube(bend([p + [-.10, .35, .05], p + [0, .335, .115], p + [.10, .35, .05]], 5), .030, 'accent', n=6); s.tube([p + [.07, .34, .10], p + [.10, .20, .15]], [.028, .034], 'accent', n=6)
        s.paint('muzzle', 'velvet', C('#ffffff')); h = s.joint('PHead', p + [0, .37, 0], 'Penguin'); s.look(h, 5.0, 60, 20); ball(s, p + [0, .44, 0], (.105, .10, .10), 'pen', n=12, k=7, bone=h); [ball(s, p + [q * .045, .445, .062], (.045, .055, .045), 'snowy', n=9, k=5, bone=h) for q in (-1, 1)]; s.tube([p + [0, .425, .085], p + [0, .41, .165]], [.030, .006], 'beak', n=6, bone=h)
        with s.at((0, 0, 0), bone=h):
            eyes(s, p + [0, .452, .107], .082, .016, '#2a3a5a', 'pen', parent='PHead', name='PLid')
        s.fx('snow', (0, 2.3, .5), n=6, spread=1.2, rise=1.6)
    elif i == 2:                    # a thunderhead to lean back on, a drip in a bucket, its lightning on a spring
        bench_(s, 'dplanky', 'woodx', ('cloth', 'cloth2', 'cloth')); s.paint('cloud', 'plain', C('#8a90c8'), brush=.15); s.paint('cloudl', 'plain', C('#c8ccf0'), brush=.12); s.paint('zig', 'glow', C('#ffe060'), hot=C('#fffbe0')); j = s.joint('Cloud', (0, 1.4, .1)); breathe(s, j, 6.4, .03); r = np.random.default_rng(5)
        with s.at((0, 0, 0), bone=j):
            for x, y, q, m in ((-1.42, 1.02, .42, 'cloud'), (1.42, 1.00, .42, 'cloud'), (-1.02, 1.56, .52, 'cloud'), (1.04, 1.58, .54, 'cloud'), (-.42, 1.98, .56, 'cloudl'), (.46, 2.02, .58, 'cloudl'), (0, 1.40, .66, 'cloud'), (-.74, 1.06, .52, 'cloud'), (.76, 1.06, .52, 'cloud'), (0, 2.26, .44, 'cloudl')):
                ball(s, (x, y, .20), (q, q * .86, .20), m, n=14, k=8)
        block(s, (0, .78, .06), (3.0, .56, .10), 'cloud', .03); Z = [(-.10, .44), (.16, .44), (.05, .14), (.20, .14), (-.12, -.44), (-.02, -.06), (-.18, -.06)]
        for k, (x, y, a, g) in enumerate(((-.62, 1.62, 12, .95), (.70, 1.66, -10, 1.0), (.04, 1.94, 2, .72))):
            b = s.joint('Bolt%d' % k, (x, y + .3 * g, .40), 'Cloud'); s.move(b, 2.6 + .5 * k, None, rz=[0, 8, -6, 4, 0]); board(s, sized(Z, g), .05, 'zig', (x, y, .40), (0, 0, a), .010, bone=b); lit(s, (x, y, .50), .8, b, .35, '#ffe070')
        s.fx('bolts', (0, 1.8, .50), n=3, spread=.9); turned(s, [(.13, 0), (.16, .24), (.175, .25), (.165, .26), (.145, .24), (.12, .05)], 'steel', at=(-1.58, .512, .40), n=14, cap1=False); turned(s, [(.002, .19), (.143, .19)][::-1], 'gem', at=(-1.58, .512, .40), n=14, cap0=False); s.ringtube((-1.58, .77, .40), .165, .010, 'iron', n=16, k=4, rot=(64, 0, 0)); s.fx('drips', (-1.58, 1.36, .40), n=2, rise=.55); s.fx('splash', (-1.58, .72, .40), size=.14)
        c = np.array([1.60, .512, .42]); s.tube([c, c + [0, .46, 0]], .018, 'gold', n=6); u = s.joint('Brolly', c); s.move(u, 5.0, None, rz=[0, 4, 0, -3]); s.rings([[(c[0] + math.sin(TAU * k / 16) * q, c[1] + y - (.03 if k % 2 and q > .2 else 0), c[2] + math.cos(TAU * k / 16) * q) for k in range(16)] for q, y in ((.30, .40), (.24, .49), (.13, .56), (.02, .59))], 'accent', cap0=False, orient=False, crease=70, bone=u); s.tube([c + [0, .44, 0], c + [0, .66, 0]], [.018, .010], 'gold', n=6, bone=u); turned(s, [(.10, 0), (.11, .02), (.03, .05)], 'gold', at=c, n=12)
    elif i == 3:                    # a storybook open at its best page, everybody in it standing up
        bench_(s, 'planky', 'woodx', ('cloth', 'cloth2', 'cloth')); s.paint('sky_', 'plain', C('#8fd0f0'), brush=.2); s.paint('hill', 'plain', C('#7ac060'), brush=.2); s.paint('keep_', 'plain', C('#f0c8d8'), brush=.1); s.paint('roof_', 'plain', C('#5a4ac0'), brush=.1); s.paint('drake', 'glaze', C('#5ab06a'))
        for q in (-1, 1):
            L = [(0, .52), (1.62 * q, .56), (1.66 * q, 2.36), (.80 * q, 2.56), (0, 2.44)]; s.slab(L if q > 0 else L[::-1], .05, 'b0', c=(0, 0, .03)); K = [(0, .56), (1.54 * q, .60), (1.58 * q, 2.28), (.78 * q, 2.47), (0, 2.36)]; s.slab(K if q > 0 else K[::-1], .06, 'blank', c=(0, 0, .085)); K2 = [(.06 * q, .60), (1.48 * q, .64), (1.52 * q, 2.20), (.76 * q, 2.38), (.06 * q, 2.28)]; s.slab(K2 if q > 0 else K2[::-1], .012, 'sky_', c=(0, 0, .120))
        s.tube([(0, .52, .06), (0, 2.42, .06)], .055, 'gold', n=8); cut = lambda O, z, m, j=None, t=.016, at=(0, 0): board(s, O, t, m, (at[0], at[1], z), bevel=.003, bone=j)
        cut(loop([(-1.46, .62), (1.46, .62), (1.46, 1.02), (.9, 1.16), (.3, .98), (-.4, 1.20), (-1.0, 1.02), (-1.46, 1.14)], 3), .150, 'hill'); [block(s, (x, .74, .135), (.05, .20, .05), 'blank', 0) for x in (-1.0, .4, 1.1)]
        k_ = s.joint('Keep', (-.80, 1.02, .17)); s.move(k_, 6.2, None, rz=[0, 2.5, 0, -2.5]); [block(s, (x, 1.30, .145), (.05, .22, .05), 'blank', 0, bone=k_) for x in (-1.08, -.80, -.52)]
        for x, y0, w, h in ((-.80, .92, .34, .92), (-1.10, .92, .22, .62), (-.50, .92, .22, .70)):
            cut([(x - w / 2, y0), (x + w / 2, y0), (x + w / 2, y0 + h), (x - w / 2, y0 + h)], .172 + .002 * (w > .3), 'keep_', k_); cut([(x - w * .66, y0 + h - .01), (x + w * .66, y0 + h - .01), (x, y0 + h + w * 1.15)], .186 + .002 * (w > .3), 'roof_', k_); cut(oval(.04, .07, 8, (x, y0 + h * .72)), .184 + .002 * (w > .3), 'glow', k_, .010)
        s.tube([(-.80, 2.20, .19), (-.80, 2.40, .19)], .008, 'gold', n=4, bone=k_); s.mesh([(-.80, 2.39, .19), (-.60, 2.34, .19), (-.80, 2.29, .19)], [(0, 1, 2), (2, 1, 0)], 'red', orient=False, bone=k_)
        d = s.joint('Drake', (.86, 1.02, .19)); s.move(d, 4.2, None, rz=[0, -5, 3, 0], ry=[0, 0, 0, 0]); block(s, (.92, 1.20, .150), (.05, .24, .065), 'blank', 0, bone=d); D = loop([(.40, .96), (1.10, .94), (1.30, 1.10), (1.40, 1.34), (1.30, 1.38), (1.16, 1.20), (1.06, 1.36), (.98, 1.62), (.80, 1.86), (.60, 1.94), (.42, 1.86), (.30, 1.74), (.34, 1.68), (.54, 1.72), (.64, 1.64), (.56, 1.40), (.44, 1.16)], 2); cut(D, .190, 'drake', d, .022); [cut([(x, y), (x + .10, y + .02), (x + .08, y + .14)], .186, 'accent', d, .014) for x, y in ((.80, 1.82), (.94, 1.60), (1.03, 1.38))]; ball(s, (.60, 1.84, .205), .026, 'white', n=7, k=4, bone=d); ball(s, (.594, 1.84, .222), .013, 'ink', n=6, k=4, bone=d); w_ = s.joint('DWing', (.88, 1.50, .20), 'Drake'); s.move(w_, 1.8, None, rz=[0, 14, 0, -8]); cut([(.86, 1.40), (.98, 1.46), (1.34, 1.86), (1.18, 1.82), (1.10, 1.98), (1.00, 1.84), (.88, 1.92)], .206, 'cloth2', w_, .012); s.fx('flame', (.24, 1.70, .21), size=.14); s.fx('letters', (0, 2.2, .2), n=4, spread=.6)
        cut([(math.cos(a) * r_ - .02, 2.04 + math.sin(a) * r_) for a, r_ in ((TAU * k / 16, .20 if k % 2 == 0 else .12) for k in range(16))], .150, 'glow', None, .012); block(s, (-.02, 2.04, .128), (.05, .10, .05), 'gold', 0)
        [(books(s, (q * 1.62, .512, .36), 3, seed=3 + q)) for q in (-1, 1)]
    elif i == 4:                    # a hollow tree, everything in it out
        bench_(s, 'plank', 'woodx', ('cloth', 'cloth2', 'cloth')); s.paint('bark', 'oak', C('#7a5234'), grain='y'); s.paint('moss', 'velvet', C('#7ab84a')); s.paint('hollow', 'plain', C('#3a2620'), brush=.2)
        for q in (-1, 1):
            cane(s, [(q * 1.62, .40, .14), (q * 1.52, .95, .16), (q * 1.36, 1.50, .16), (q * .96, 2.06, .16), (q * .30, 2.40, .16), (-q * .12, 2.42, .16)], [(0, .20), (.5, .17), (1, .10)], 'bark', 16, 10); cane(s, [(q * 1.42, 1.36, .16), (q * 1.72, 1.80, .18), (q * 1.70, 2.20, .18)], [(0, .10), (1, .03)], 'bark', 8, 7); [cane(s, [(q * 1.62, .46, .16), (q * (1.72 + .08 * k), .20, .24 + .20 * k), (q * (1.74 + .12 * k), .03, .34 + .30 * k)], [(0, .11), (1, .04)], 'bark', 6, 7) for k in range(2)]
        s.slab([(math.cos(a) * 1.34, .92 + math.sin(a) * 1.36) for a in np.linspace(0, math.pi, 17)] + [(-1.38, .50), (1.38, .50)], .05, 'hollow', c=(0, 0, .03)); r = np.random.default_rng(8)
        for k in range(15):
            a = math.radians(8 + 164 * k / 14); p = np.array([math.cos(a) * 1.50, .96 + math.sin(a) * 1.44, .24]); ball(s, p + [0, .02, -.06], (.22, .17, .17), 'leafy', n=10, k=6)
            if k % 2:
                flower(s, p + [0, .02, .10], .10, 6, ('petal', 'white', 'accent')[k // 2 % 3], face=(math.cos(a) * .4, .3, 1), cup=.15)
        [(s.tube([(x, 2.25, .18), (x + .03, 1.98, .21), (x - .02, 1.72, .20), (x + .02, 1.44, .21)], .014, 'stem', n=5), [blade(s, (x + a, y, .205), (x + a + (-1) ** m * .13, y - .06, .26), .07, 'leaf', .1, n=3) for m, (a, y) in enumerate(((.03, 1.98), (.005, 1.85), (-.02, 1.72), (0, 1.58)))]) for x in (-.62, .58)]
        [(s.tube([(x, y, .055), (x + .02, y + .10, .11)], [.03, .022], 'pale' + 'y', n=7), s.rings([s.ring((x + .02, y + .10 + v, .115), u, u * .9, 12) for v, u in ((-.012, .09), (.0, .10), (.03, .085), (.055, .04), (.062, .006))], 'accent', crease=60)) for x, y in ((-.92, 1.36), (-.70, 1.62), (.88, 1.42))]
        bird(s, (0, 1.31, .20), .15, 'woodx', belly='trim', quill='darkx', name='Hoot', iris='#ffd040', tail=.4); s.tube([(-.36, 1.29, .16), (.36, 1.29, .16)], .030, 'bark', n=7); [s.tube([(q * .34, 1.29, .04), (q * .34, 1.29, .17)], .026, 'bark', n=6) for q in (-1, 1)]
        c = np.array([1.60, .512, .50]); j = s.joint('Snail', c); s.move(j, 9.0, None, rz=[0, 3, 0, -2], tall=[1, 1.06, .97, 1])
        with s.at((0, 0, 0), bone=j):
            s.tube([c + [-.20, .03, 0], c + [0, .04, .0], c + [.14, .05, 0], c + [.20, .12, .0]], [.012, .05, .045, .05], 'trim', n=8); curl(s, c + [-.03, .17, 0], .13, .055, 'cloth2', turns=1.6); [(s.tube([c + [.19, .09, q * .020], c + [.25, .24, q * .04]], .010, 'trim', n=5), ball(s, c + [.25, .25, q * .04], .018, 'ink', n=6, k=4)) for q in (-1, 1)]
        s.fx('fireflies', (0, 1.5, .5), n=6, spread=1.1, rise=.6); s.fx('petals', (0, 2.3, .5), n=4, spread=1.0, rise=1.6)
    elif i == 5:                    # curtains, candles, somebody hung up by his toes over the middle
        bench_(s, 'dplanky', 'darkx', ('cloth', 'cloth2', 'cloth'), 'silver'); s.paint('bone_', 'glaze', C('#f0e8d8')); G = [(-1.60, .50), (1.60, .50), (1.60, 1.60), (1.30, 2.14), (.62, 2.44), (0, 2.74), (-.62, 2.44), (-1.30, 2.14), (-1.60, 1.60)]; s.slab(G, .06, 'darkx', c=(0, 0, .035)); s.tube([(x, y, .10) for x, y in G[2:]] , .065, 'woodx', n=8); [turned(s, [(.10, 0), (.11, .04), (.07, .08), (.06, 1.06), (.09, 1.12)], 'woody', at=(q * 1.60, .51, .12), n=12) for q in (-1, 1)]; ball(s, (0, 2.80, .10), (.10, .13, .08), 'silver', n=10, k=6)
        s.slab([(-1.40, .56), (1.40, .56), (1.40, 1.56), (1.14, 2.00), (.54, 2.28), (0, 2.52), (-.54, 2.28), (-1.14, 2.00), (-1.40, 1.56)], .02, 'cloth', c=(0, 0, .072))
        for q in (-1, 1):
            j = s.joint('Drape%d' % (q > 0), (q * 1.0, 2.1, .16)); s.move(j, 6.0, None, q, rz=[0, q * 1.5, 0, -q * 1.0]); [cane(s, [(q * (.12 + .20 * k), 2.60 - .16 * k, .13), (q * (.50 + .17 * k), 1.90 - .03 * k, .20), (q * (1.16 + .045 * k), 1.32, .22), (q * (1.18 + .05 * k), .62, .20)], [(0, .05), (.6, .06), (1, .07)], 'accent' if k % 2 else 'cloth', 10, 7, bone=j) for k in range(6)]; s.tube([(q * 1.10, 1.32, .29), (q * 1.46, 1.33, .29)], .045, 'silver', n=7, bone=j); tassel(s, (q * 1.28, 1.30, .30), .20, 'trim', 'DT%d' % (q > 0), 'Drape%d' % (q > 0))
        b = np.array([0, 2.34, .22]); h = s.joint('Bat', b); s.move(h, 5.4, None, rz=[0, 6, 0, -6]); s.paint('batf', 'velvet', C('#6a4a7a')); s.paint('muzzle', 'velvet', C('#c8a8d0')); s.tube([(-.16, 2.36, .16), (.16, 2.36, .16)], .022, 'silver', n=6); [s.tube([(q * .16, 2.36, .06), (q * .16, 2.36, .17)], .018, 'silver', n=5) for q in (-1, 1)]
        with s.at((0, 0, 0), bone=h):
            [s.tube([b + [q * .05, .035, -.06], b + [q * .05, -.06, .0]], .014, 'ink', n=5) for q in (-1, 1)]; ball(s, b + [0, -.22, .01], (.13, .19, .11), 'batf', n=12, k=7); ball(s, b + [0, -.46, .03], (.115, .105, .105), 'batf', n=12, k=7); [s.tube([b + [q * .06, -.53, .02], b + [q * .12, -.66, .02]], [.05, .006], 'batf', n=6, flat=(1, .5)) for q in (-1, 1)]; ball(s, b + [0, -.44, .125], (.05, .035, .03), 'muzzle', n=8, k=5); [s.mesh([b + [q * .03, -.13, .05], b + [q * .17, -.06, .06], b + [q * .19, -.34, .05], b + [q * .05, -.34, .04], b + [q * .13, -.22, .15]], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)] + [(4, 1, 0), (4, 2, 1), (4, 3, 2), (4, 0, 3)], 'accent', orient=False) for q in (-1, 1)]
        with s.at((0, 0, 0), bone=h):
            eyes(s, b + [0, -.485, .130], .075, .020, '#ffd040', 'batf', parent='Bat', sleepy=.6, name='BLid')
        s.fx('zzz', b + [.16, -.4, .1], n=2)
        for q in (-1, 1):
            [candle(s, (q * (1.52 + .11 * d), .512, .34 + .13 * (d % 2)), (.16, .26, .11)[d + 1], .032) for d in (-1, 0, 1)]
        s.fx('moths', (0, 1.5, .6), n=3); s.fx('wisps', (0, .9, .5), n=2, spread=1.1)
    else:                           # the sun and the moon on a beam, that never quite settle it
        bench_(s, 'stone', 'woodx', ('cloth', 'cloth2', 'cloth')); s.paint('sun_', 'gilt', C('#ffc040')); s.paint('moon_', 'gilt', C('#c8d0f0')); c = np.array([0, 1.52, .06]); A = [(math.cos(a) * 1.18, math.sin(a) * 1.18) for a in np.linspace(math.pi / 2, math.pi * 1.5, 17)]; s.slab([(x, y) for x, y in A], .06, 'sun_', c=c - [0, 0, .02]); s.slab([(-x, y) for x, y in A[::-1]], .06, 'moon_', c=c - [0, 0, .02]); s.ringtube(c + [0, 0, .02], 1.18, .055, 'gold', n=40, k=7); s.tube([c + [0, -1.18, .03], c + [0, 1.18, .03]], .030, 'gold', n=6)
        [s.spike(c + [math.cos(a) * 1.20, math.sin(a) * 1.20, .0], c + [math.cos(a) * (1.50 if k % 2 else 1.38), math.sin(a) * (1.50 if k % 2 else 1.38), 0], .10, 'sun_', n=5, steps=1) for k, a in enumerate(np.radians(np.linspace(100, 215, 8)))]; [board(s, star(.10 + .03 * (k % 2), .045), .05, 'moon_', c + [math.cos(a) * 1.27, math.sin(a) * 1.27, 0], (0, 0, 20 * k), .01) for k, a in enumerate(np.radians(np.linspace(80, -35, 7)))]
        eyes(s, c + [-.52, .16, .035], .36, .075, '#a85a1a', 'sun_', name='SLid', every=5.2); eyes(s, c + [.52, .16, .035], .36, .075, '#4a5ab0', 'moon_', name='MLid', every=6.1, sleepy=.4); [s.tube(bend([c + [q * .52 - .16, -.22, .03], c + [q * .52, -.22 - (.10 if q < 0 else -.02), .04], c + [q * .52 + .16, -.22, .03]], 6), .020, 'darkx', n=6, crease=80) for q in (-1, 1)]; [ball(s, c + [q * .52, -.05, .03], (.05, .07, .05), 'sun_' if q < 0 else 'moon_', n=9, k=5) for q in (-1, 1)]
        p = np.array([0, 2.70 + .02, .16]); j = s.joint('Beam', p); s.move(j, 7.0, None, rz=[0, 7, 1, -6, 0]); s.tube([c + [0, 1.16, .04], p], .035, 'gold', n=8); ball(s, p, .07, 'gold', n=10, k=6); cane(s, [p + [-1.34, .0, 0], p + [-.6, .06, 0], p, p + [.6, .06, 0], p + [1.34, .0, 0]], .026, 'gold', 14, 7, bone=j)
        for q in (-1, 1):
            e = p + [q * 1.34, 0, 0]; k = s.joint('Pan%d' % (q > 0), e, 'Beam'); s.move(k, 7.0, None, rz=[0, -7, -1, 6, 0]); [s.tube([e, e + [math.cos(a) * .20, -.52, math.sin(a) * .12]], .006, 'gold', n=4, bone=k) for a in (.4, 2.5, 4.6)]; turned(s, [(.02, -.57), (.15, -.55), (.215, -.515), (.205, -.51), (.14, -.535), (.02, -.55)], 'gold', at=e, n=16, bone=k); m = 'glow' if q < 0 else 'gem'; ball(s, e + [0, -.485, 0], (.095, .085, .095), m, n=10, k=6, bone=k)
        [(turned(s, [(.13, 0), (.14, .03), (.08, .06), (.10, .20), (.16, .32), (.15, .33)], 'stone', at=(q * 1.60, .512, .40), n=12), ball(s, (q * 1.60, .86, .40), (.12, .06, .12), 'leafy', n=9, k=5), tuft(s, (q * 1.60, .88, .40), 9, .24, .05, 'leaf', seed=4 + q, joint='Pt%d' % (q > 0))) for q in (-1, 1)]; s.fx('suns', c + [-.52, .78, .10], size=.24); s.fx('moons', c + [.52, .78, .14], n=3, spread=.18)


# ------------------------------------------------------------------ four fires to talk at
ARCS = ((25, 125), (127, 233), (235, 335))


def sector(s, prof, a0, a1, mat, n=8, bone=None, crease=45, wave=None):
    """A stretch of ring: an outline of (radius, height) carried round from a0 to a1 degrees (0 is +z, on round by +x)."""
    A = np.radians(np.linspace(a0, a1, n + 1)); f = wave or (lambda u: (1.0, 0.0)); s.rings([[(math.sin(a) * (r * f(k / n)[0]), y + (f(k / n)[1] if y > .3 else 0), math.cos(a) * (r * f(k / n)[0])) for r, y in prof] for k, a in enumerate(A)], mat, crease=crease, bone=bone)


def settle(s, under='darkx', seat='cloth', other='cloth2', high=.50):
    """The ring's three sofas: their plinths and their cushions, three to each, that give when somebody sits."""
    for b, (a0, a1) in enumerate(ARCS):
        sector(s, [(2.18, 0), (3.40, 0), (3.40, .24), (2.18, .24)], a0, a1, under, 8); n = 3
        for k in range(n):
            a, e = a0 + (a1 - a0) * k / n + .7, a0 + (a1 - a0) * (k + 1) / n - .7; m = (a + e) / 2; p = np.array([math.sin(math.radians(m)) * 2.66, .24, math.cos(math.radians(m)) * 2.66]); j = s.joint('Pad%d%d' % (b, k), p); s.press(j, 1.0, .22); sector(s, [(2.14, .27), (2.20, .235), (3.02, .235), (3.06, .30), (3.02, high - .02), (2.60, high + .02), (2.20, high - .01), (2.14, high - .06)], a, e, seat if (b * 3 + k) % 2 == 0 else other, 4, bone=j, crease=60)


def round_(r, a, y=0.0):
    a = math.radians(a); return np.array([math.sin(a) * r, y, math.cos(a) * r])


@prop('Hall', n=4, solid=True)
def FireRing(s, i):
    """A pit to talk in: three curved sofas round a fire, open towards +z. 0 a dragon's, curled round it asleep with one eye open, 1 the birds', a nest, 2 the camp's, logs and quilts and marshmallows, 3 the octopus's, whose fire is blue."""
    (Wear(wood='#a8623a', dark='#4a2a3a', cloth='#c83a5a', cloth2='#ffb84a', trim='#fff0b8', metal='#ffc850', motif='bolt', motif_size=.16, motif_color='#ff9ab0', glow='#ffb050', accent='#3a9a72', leaf='#5fae48', stone='#a88a98'), TREE, INN, SEA)[i].on(s); s.paint('beak', 'glaze', C('#f0a030'))
    s.paint('ash', 'stone', C('#4a4048'), crack=6.); s.paint('ember', 'glow', C('#ff7a28') if i < 3 else C('#40c8ff'), hot=C('#ffe0a0') if i < 3 else C('#e0fbff'))
    settle(s, ('darkx', 'plankz', 'woodx', 'stone')[i])
    rug(s, [(math.sin(TAU * k / 28) * 2.12, math.cos(TAU * k / 28) * 2.12) for k in range(28)], [(.09, ('#ffd070', '#f8e8b8', '#f2d58a', '#ffe6c8')[i]), (.12, ('#8a2a4a', '#2f6a6a', '#4c2b1a', '#1f5a6a')[i])], rings_({0: ['#c83a5a', '#e0506a', '#ffb84a'], 1: ['#4aa09a', '#5ab0a8', '#f2b04a'], 2: ['#b23a3a', '#eab04a', '#3a7a5a'], 3: ['#2c8a94', '#3aa0a8', '#ff9a82']}[i], .24), thick=.022)
    # the fire's bowl
    if i == 0:
        turned(s, [(.40, .02), (.46, .06), (.34, .14), (.60, .30), (.78, .46), (.80, .52), (.72, .52), (.62, .42), (.10, .38)], 'gold', n=24, cap1=False); s.paint('dr', 'glaze', C('#3a9a72')); s.paint('drb', 'glaze', C('#ffe0a0')); r = np.random.default_rng(2)
        for k in range(16):
            a = r.uniform(0, 360); p = round_(r.uniform(.94, 1.35), a, .018); turned(s, [(.055, 0), (.055, .012)], 'gold', at=p, rot=(r.uniform(0, 14), a, 0), n=9)
        prof = lambda q: [(3.02, .30), (3.02, .62 * q + .1), (3.10, .92 * q + .06), (3.28, 1.04 * q + .04), (3.46, .92 * q + .06), (3.56, .56 * q + .04), (3.52, .02), (3.06, .02)]
        A = np.linspace(27, 333, 40); R = []
        for k, a in enumerate(A):
            u = k / 39; q = .62 + .38 * math.sin(math.pi * min(1, u * 1.15 + .08)) if u < .8 else .62 + .38 * math.sin(math.pi * .97) + (1 - u) * 1.7; q = max(.36, min(1.0, q)); R.append([(math.sin(math.radians(a)) * r_, y, math.cos(math.radians(a)) * r_) for r_, y in prof(q)])
        b = s.joint('Drake', (0, .3, 0)); s.move(b, 6.0, None, tall=[1, 1.025, 1]); s.rings(R, 'dr', crease=60, bone=b)
        for k in range(1, 38):
            c = np.mean([R[k][3], R[k][3]], 0); h = R[k][3][1]; L = .17 * (h / 1.04) + .03; d = round_(1, A[k]); s.spike(c + [0, -.04, 0], c + [0, L, 0] - round_(.10, A[k] - 90), .075, 'accent' if k % 2 else 'gold', n=5, steps=1, bone=b)
        # its head comes round to the left of the way in, its tail lies to the right of it
        e = round_(3.20, 22, 0); h = s.joint('Head', e + [0, .60, 0]); s.look(h, 7.0, 26, 10); f = np.array([-math.sin(math.radians(4)), 0, math.cos(math.radians(4))]); s.tube([round_(3.28, 30, .66), round_(3.22, 24, .74), e + [-.10, .62, .16]], [.40, .32, .27], 'dr', n=11, bone=b)
        with s.at(e + [-.12, .40, .30], (0, -30, 0), bone=h):
            ball(s, (0, .16, 0), (.30, .25, .33), 'dr', n=15, k=9); ball(s, (0, .05, .36), (.21, .14, .26), 'dr', n=13, k=7); ball(s, (0, -.03, .30), (.19, .09, .28), 'drb', n=12, k=6); [ball(s, (q * .09, .15, .54), .038, 'accent', n=7, k=5) for q in (-1, 1)]; [cane(s, [(q * .16, .34, -.10), (q * .24, .50, -.24), (q * .20, .66, -.36)], [(0, .055), (1, .008)], 'gold', 6, 6) for q in (-1, 1)]; [blade(s, (q * .26, .20, -.10), (q * .50, .34, -.22), .16, 'accent', .06, n=3) for q in (-1, 1)]
            eyes(s, (0, .24, .24), .34, .060, '#ffc830', 'dr', parent='Head', sleepy=.45, name='DLid', tilt=10); s.fx('smoke', (.09, .20, .60), n=2, size=.08, rise=.5); s.fx('smoke', (-.09, .20, .60), n=2, size=.08, rise=.5, life=3.1)
        ball(s, e + [-.12, .16, .28], (.26, .165, .30), 'drb', n=12, k=6); t = s.joint('Tail', round_(3.24, 333, .3)); s.move(t, 4.4, None, ry=[0, 5, 0, -4]); cane(s, [round_(3.26, 334, .22), round_(3.24, 340, .16), round_(3.05, 347, .11), round_(2.72, 351, .09)], [(0, .21), (1, .05)], 'dr', 8, 9, bone=t); q_ = round_(2.72, 351, .10); d_ = round_(1, 171); board(s, [(-.14, .06), (0, -.04), (.14, .06), (0, .36)], .05, 'accent', q_ + [0, -.02, 0], (90, 171, 0), .012, bone=t)
    elif i == 1:
        turned(s, [(.30, .0), (.52, .10), (.70, .28), (.76, .44), (.74, .54), (.68, .50), (.62, .36), (.10, .34)], 'china', n=22, cap1=False); [s.spike((math.sin(TAU * k / 11) * .72, .50, math.cos(TAU * k / 11) * .72), (math.sin(TAU * k / 11) * .77, .50 + .10 + .05 * (k % 3), math.cos(TAU * k / 11) * .77), .10, 'china', n=4, steps=1) for k in range(11)]; s.paint('twig', 'oak', C('#8a5a34'), grain='x'); s.paint('twigd', 'oak', C('#5a3a28'), grain='x'); r = np.random.default_rng(6); j = None
        for b, (a0, a1) in enumerate(ARCS):
            sector(s, [(3.06, .20), (3.44, .20), (3.52, .50), (3.42, .86), (3.20, .90), (3.06, .60)], a0, a1, 'dplanky', 9, crease=50)
            for k in range(20):
                a = r.uniform(a0 + 3, a1 - 3); w = r.uniform(12, 24) * r.choice([-1, 1]); y = r.uniform(.26, .80); inner = k % 3 == 0; P = []
                for u in (0, .33, .66, 1):
                    v = float(np.clip(y + .10 * math.sin(k * 1.7) * u + .05 * math.sin(math.pi * u), .24, .85)); P.append(round_(float(np.interp(v, (.2, .6, .9), (3.05, 3.05, 3.19))) if inner else float(np.interp(v, (.2, .5, .86), (3.45, 3.53, 3.43))), max(a0 + .5, min(a1 - .5, a + w * u)), v))
                cane(s, P, [(0, .042), (1, .020)], 'twig' if k % 2 else 'twigd', 5, 4)
            for k in range(3):
                a = a0 + (a1 - a0) * (k + .5) / 3; m = ('cloth', 'cloth2', 'accent')[(b + k) % 3]; f = s.joint('Quill%d%d' % (b, k), round_(3.26, a, .84)); s.move(f, 5.0 + .4 * k, None, b, rz=[0, 5, 0, -5]); L = .95 + .2 * ((b + k) % 2); p = round_(3.26, a, .80); blade(s, p, p + [0, L, 0] + round_(.22, a), .26, m, .16, f, 6); s.tube([p, p + [0, L * .9, 0] + round_(.16, a)], [.016, .006], 'trim', n=4, bone=f)
        for k, (a, m) in enumerate(((62, 'b1'), (150, 'b3'), (222, 'b2'), (300, 'b0'))):
            bird(s, round_(3.30, a, .885), .12 + .02 * (k % 2), m, belly='trim', name='Bird%d' % k, face=a + 180, crest='accent' if k % 2 else None, quill=('b2', 'b0', 'b4', 'b1')[k])
        s.fx('feathers', (0, 1.6, 0), n=3, spread=2.4, rise=1.4)
    elif i == 2:
        turned(s, [(.42, .16), (.60, .22), (.70, .36), (.72, .52), (.76, .54), (.74, .57), (.66, .54), (.60, .36), (.10, .30)], 'iron', n=22, cap1=False); [leg(s, round_(.50, 60 + 120 * k, .24), round_(.66, 60 + 120 * k, .024), .040, 'iron', 'iron', 'claw') for k in range(3)]; [boulder(s, round_(1.02, 24 * k, .10), (.17, .12, .15), 'rock', k, 9, 5) for k in range(15)]; s.paint('bark', 'oak', C('#6a4226'), grain='x'); s.paint('sawn', 'oak', C('#e8bc82'), grain='y')
        for b, (a0, a1) in enumerate(ARCS):
            for g, (r_, y, q, c0, c1) in enumerate(((3.22, .40, .17, 0, 0), (3.30, .72, .16, 2, 3))):
                A = np.linspace(a0 + c0, a1 - c1, 7); P = [round_(r_, a, y) for a in A]; s.tube(P, q, 'bark', n=10); [s.tube([P[z], P[z] + (P[z] - P[w_]) / np.linalg.norm(P[z] - P[w_]) * .015], q * .90, 'sawn', n=10) for z, w_ in ((0, 1), (-1, -2))]
            a = (a0 + a1) / 2; Q = ('cloth2', 'accent', 'cloth')[b]; s.rings([[round_(r_, a + d, y) for r_, y in ((3.04, .515), (3.09, .60), (3.12, .80), (3.24, .895), (3.38, .885), (3.48, .76), (3.50, .50), (3.47, .50), (3.45, .75), (3.36, .865), (3.24, .872), (3.145, .79), (3.12, .60), (3.07, .50))] for d in np.linspace(-13, 13, 5)], Q, crease=60); [tassel(s, round_(3.49, a + d, .52), .12, 'trim') for d in (-11, -4, 4, 11)]
        for k, (a, l) in enumerate(((95, .2), (180, 0), (268, .15))):
            p, t = round_(1.52, a, .02), round_(.60, a + 4, .92 + .05 * k); j = s.joint('Stick%d' % k, p); s.move(j, 4.6 + k * .5, None, rx=[0, 2.5, 0, -1.5]); s.tube([p, (p + t) / 2 + [0, .02, 0], t], [.022, .016, .010], 'woodx', n=6, bone=j); [s.tube([t + (p - t) * (.02 + .10 * m), t + (p - t) * (.085 + .10 * m)], .045, 'white' if m != 1 else 'accent' if k == 2 else 'white', n=9, bone=j) for m in range(2)]; [s.tube([p + round_(.05, a + g), p + round_(.05, a + g) * -2 + [0, .16, 0]], .018, 'darkx', n=5) for g in (90, -90)]
        c = round_(1.50, 330, .022); turned(s, [(.10, 0), (.13, .05), (.14, .16), (.10, .24), (.04, .26)], 'copper', at=c, n=14); cane(s, [c + [.12, .16, 0], c + [.24, .20, 0], c + [.26, .30, 0]], [(0, .022), (1, .013)], 'copper', 6, 6); s.tube(bend([c + [-.10, .22, 0], c + [0, .40, 0], c + [.10, .22, 0]], 6), .010, 'iron', n=5); s.fx('steam', c + [.26, .34, 0], n=3, size=.09); s.fx('sparks', (0, .8, 0), n=6, rise=1.2)
        bk = round_(3.29, 250, .866); s.paint('sq', 'velvet', C('#c8703a')); s.paint('muzzle', 'velvet', C('#ffe8cc')); b = s.joint('Squirrel', bk); s.move(b, 3.3, .8, tall=[1, 1.08, .96, 1])
        with s.at(bk, (0, 250 + 180, 0), bone=b):
            ball(s, (0, .10, 0), (.085, .11, .09), 'sq', n=11, k=7); ball(s, (0, .09, .045), (.06, .085, .06), 'muzzle', n=10, k=6); cane(s, [(0, .04, -.07), (0, .12, -.20), (0, .28, -.18), (0, .36, -.08)], [(0, .04), (.6, .075), (1, .03)], 'sq', 9, 8); ball(s, (0, .115, .115), (.035, .045, .035), 'darkx', n=8, k=5); [s.tube([(q * .07, .13, .05), (q * .03, .115, .105)], .020, 'sq', n=5) for q in (-1, 1)]
        head(s, bk + round_(.03, 70, .19), .085, 'sq', ears='tuft', iris='#2a1a10', name='SqHead', parent='Squirrel', face=70, turn=(50, 20))
    else:
        s.paint('oct', 'velvet', C('#e8705a')); s.paint('suck', 'velvet', C('#ffd8c0')); scallop(s, 1.02, 'accent', 11, 170, .34, .05, .04, back='trim', rot=(-78, 0, 0), at=(0, .06, -.62)); turned(s, [(.30, 0), (.40, .04), (.30, .12), (.62, .34), (.70, .44), (.66, .46), (.56, .38), (.10, .36)], 'stone', n=20, cap1=False); [ball(s, round_(.98, 50 * k + 20, .055), .055, 'white', n=9, k=6) for k in range(5)]
        for b, (a0, a1) in enumerate(ARCS):
            sector(s, [(3.04, .22), (3.40, .22), (3.50, .52), (3.42, .90), (3.24, .98), (3.08, .84)], a0, a1, 'cloth', 9, crease=60)
        o = s.joint('Octo', (0, .9, -3.36)); breathe(s, o, 4.8, .05)
        with s.at((0, 0, 0), bone=o):
            ball(s, (0, 1.42, -3.42), (.46, .52, .42), 'oct', n=16, k=10); ball(s, (0, 1.05, -3.32), (.40, .26, .34), 'oct', n=14, k=8); s.tube(bend([(-.10, 1.02, -2.99), (0, .985, -2.975), (.10, 1.02, -2.99)], 5), .015, 'ink', n=5, crease=80); [ball(s, (x, y, z), q, 'suck', n=8, k=5) for x, y, z, q in ((-.26, 1.66, -3.12, .06), (.18, 1.76, -3.13, .05), (.32, 1.52, -3.10, .045))]
        with s.at((0, 0, 0), bone=o):
            eyes(s, (0, 1.24, -3.03), .34, .085, '#ffcf50', 'oct', name='OLid', parent='Octo', look='OLook', every=5.0)
        hat_ = s.joint('OHat', (.0, 1.86, -3.44), 'Octo'); s.move(hat_, 5.4, None, rz=[4, 9, 3, 6])
        with s.at((.06, 1.88, -3.44), (-6, 0, -8), bone=hat_):
            turned(s, [(.27, 0), (.275, .015), (.17, .03), (.18, .20), (.17, .22), (.02, .23)], 'cloth2', n=18); turned(s, [(.170, .030), (.186, .05), (.186, .085), (.170, .11)], 'accent', n=18, cap0=False, cap1=False)
        for k, (a0, a1, up, w_) in enumerate(((184, 126, 1.05, 1), (190, 88, .98, -1), (178, 40, 1.02, 1), (176, 234, 1.05, -1), (170, 272, .98, 1), (182, 320, 1.02, -1))):
            n = 12; u = np.linspace(0, 1, n); P = [round_(3.26 + .10 * math.sin(q * 9 + k) - (.35 * max(0, q - .82) / .18), a0 + (a1 - a0) * q, (up + .13 * math.sin(q * 7.5 + k) * (1 - q * .3)) if q < .84 else up - .75 * (q - .84) / .16 * .6) for q in u]; j = s.joint('Arm%d' % k, P[n * 2 // 3]); s.move(j, 5.2 + .4 * k, None, ry=[0, 1.6 * w_, 0, -1.2 * w_]); m = n * 2 // 3; R = [(0, .15), (1, .10)]; cane(s, P[:m + 1], [(0, .150), (1, .095)], 'oct', 14, 8); cane(s, P[m:], [(0, .095), (1, .026)], 'oct', 8, 8, bone=j)
        s.fx('bubbles', (0, 1.0, 0), n=6, spread=1.6, rise=1.2, size=.09); s.fx('minnows', (0, 1.5, 0), n=4, spread=1.2)
    turned(s, [(.004, .43), (.50, .40), (.60, .375)][::-1], 'ash', n=18, cap0=False); [s.tube([round_(.44, 60 * k + 12, .40), round_(.12, 60 * k + 40, .56)], [.055, .045], 'darkx' if i < 3 else 'stone', n=7) for k in range(6)]; [ball(s, round_(.26 * (k % 3) * .7, 77 * k, .44), (.09, .06, .09), 'ember', n=8, k=5) for k in range(8)]; lit(s, (0, .75, 0), 2.6, None, .34, '#ffb050' if i < 3 else '#60c8ff')
