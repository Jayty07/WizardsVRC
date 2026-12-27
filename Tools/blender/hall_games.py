"""The Games room: suits, dice and things that jump out at you (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop

PLAYS = Wear(wood='#9a5a34', dark='#33253f', cloth='#1f7a5a', cloth2='#e8c04a', trim='#fff0c8', metal='#ffcf5a', glow='#ffe0a0', accent='#e8463a', leaf='#5aa85a', paint='#fff8ec')
SUITS = ((HEART, '#e0304a', '#ffd8dc'), (SPADE, '#2a2440', '#c8c0f0'), (CLUB, '#1f7a5a', '#c8f0d8'), (DIAMOND, '#e88a2a', '#fff0c8'))


@prop('Hall', n=4, sit=[(0, .01, 0, .50)], solid=.85)
def SuitChair(s, i):
    """A card player's chair: hearts, spades, clubs or diamonds, with a joker's bells on."""
    PLAYS.on(s); O, c, m = SUITS[i]; s.paint('suitc', 'velvet', C(c)); s.paint('seatc', 'velvet', C(c), motif='diamonds', motif_size=.16, motif_color=lt(c, .16)); frame(s, .48, .46, .47, 'taper', 'darkt', 'darkx', 'gold', 'seatc', cush=.08); [s.tube([(q * .19, .44, -.21), (q * .15, .66, -.245), (q * .055, .84, -.262), (q * .05, .96, -.268)], [.022, .019, .016, .012], 'darky', n=6) for q in (-1, 1)]; k = (.30, .30, .30, .33)[i]; P = sized(O, k, k * (1.0, 1.05, 1.0, 1.1)[i]); y = (.98, .96, .96, 1.02)[i]
    with s.at((0, y, -.27), (-8, 0, 0)):
        pad(s, P, .070, 'suitc', plump=.035, back='darky'); e = [(x, q, 0) for x, q in P]; s.tube(e + e[:1], .017, 'gold', n=5, crease=80); s.stamp('suit', (0, 0, .075), .20, m, frame=(0, 3, 2, 1)[i], relief=.3)
        for q in (-1, 1):
            t = s.joint('Bell%d' % (q > 0), (q * k * .55, k * .55 if i in (0, 2) else k * .10, 0)); s.move(t, 2.9, None, q, rz=[0, 9, 0, -9]); p = (q * k * (.80 if i in (0, 2) else .62), k * (.62 if i in (0, 2) else .05), 0); s.tube([(q * k * (.55 if i != 2 else .30), k * (.45 if i == 0 else .35 if i == 2 else .05), 0), p, (p[0] + q * .06, p[1] - .05, .02)], [.022, .016, .007], 'gold', n=6, bone=t); ball(s, (p[0] + q * .062, p[1] - .068, .02), .024, 'gold', n=8, k=6, bone=t)
    s.fx('suits', (0, 1.1, -.2), n=2, near=2.4, size=.08, spread=.2)


@prop('Hall', n=3, sit=[(0, 0, 0, .46)], solid=.85)
def DiceStool(s, i):
    """A die to sit on. Left alone it rocks up on an edge and thinks about the next throw."""
    PLAYS.on(s); c, p = (('#fff8ec', '#d8304a'), ('#d8304a', '#fff8ec'), ('#3a5ac8', '#ffe08a'))[i]; s.paint('die', 'glaze', C(c)); s.paint('pip', 'plain', C(p)); h = .215; j = s.joint('Rock', (-h + .02, .0, 0)); s.move(j, 7.0 + i, 1.6, rz=[0, 0, 11, 7, 12, 0, 0]); s.move(j, 4., None, near=1.6, rz=[0, 0])
    with s.at((0, 0, 0), bone=j):
        block(s, (0, h, 0), (h * 2, h * 2, h * 2), 'die', .045); a = .11
        for pips, f in ((((0, 0),), lambda u, v: (u, v + h, h)), (((-a, -a), (a, a)), lambda u, v: (h, v + h, -u)), (((-a, -a), (0, 0), (a, a)), lambda u, v: (-h, v + h, u)), (((-a, -a), (a, a), (-a, a), (a, -a), (0, 0)), lambda u, v: (-u, v + h, -h))):
            for u, v in pips:
                q = np.array(f(u, v)); n = (q - [0, h, 0]) * [abs(q[0]) > h - .001, 0, abs(q[2]) > h - .001] / h; ball(s, q, [.040 if abs(n[0]) < .5 else .008, .040, .040 if abs(n[2]) < .5 else .008], 'pip', n=10, k=5)
        pillow(s, (0, h * 2 + .035, 0), (.40, .09, .40), 'cloth', power=3.4, pipe='pipe', button='gold')
    s.fx('what', (0, .60, 0), near=-2.2, size=.12)


@prop('Hall', solid=.85)
def ChessTable(s):
    """A chess table where the game goes on without you: the knights hop, the queen glides, the king mops his brow."""
    PLAYS.on(s); s.paint('sq', 'plain', C('#ffffff')); s.paint('ivory', 'glaze', C('#fff0d0')); s.paint('ebony', 'glaze', C('#4a2a5a')); table(s, .56, .72, base='pedestal', style='claw', wood='darkt', rim='woodt'); g = .092; k = g * 4; block(s, (0, .733, 0), (k * 2 + .07, .044, k * 2 + .07), 'gold', .008); s.mesh([(-k, .757, k), (k, .757, k), (k, .757, -k), (-k, .757, -k)], [(0, 1, 2, 3)], 'sq', orient=False); painted(s, 'sq', lambda x, z, T: (np.where(((np.floor(x / g) + np.floor(z / g)) % 2 == 0)[:, None], C('#f4dcb0'), C('#5a3a6a')), np.zeros(len(x))))
    pc = dict(pawn=[(.026, 0), (.028, .010), (.012, .022), (.010, .040), (.018, .046), (.010, .050)], rook=[(.030, 0), (.032, .012), (.020, .024), (.018, .060), (.028, .066), (.028, .084), (.016, .084)], queen=[(.030, 0), (.032, .012), (.014, .030), (.011, .076), (.024, .084), (.014, .090), (.028, .112), (.012, .106)], king=[(.032, 0), (.034, .012), (.016, .030), (.013, .084), (.026, .092), (.016, .098), (.026, .122), (.010, .128)])
    at = lambda f, r: ((f - 3.5) * g, .757, (3.5 - r) * g)
    for n, (kind, f, r, m) in enumerate((('king', 6, 0, 'ivory'), ('rook', 5, 0, 'ivory'), ('pawn', 5, 1, 'ivory'), ('pawn', 6, 1, 'ivory'), ('pawn', 3, 3, 'ivory'), ('queen', 2, 4, 'ivory'), ('king', 1, 7, 'ebony'), ('rook', 3, 7, 'ebony'), ('pawn', 0, 6, 'ebony'), ('pawn', 1, 6, 'ebony'), ('pawn', 4, 4, 'ebony'), ('queen', 6, 5, 'ebony'))):
        p = at(f, r); j = None
        if kind in ('queen', 'king') or n == 4:
            j = s.joint('P%d' % n, p); s.move(j, 9.0, 3.0, n * .7, **(dict(x=[0, -g, -g, -g, 0], z=[0, 0, 0, 0, 0]) if kind == 'queen' else dict(ry=[0, 40, -30, 0]) if kind == 'king' else dict(z=[0, -g * .2, 0])))
        turned(s, pc[kind], m, p, n=9) if j is None else None
        with s.at(p, bone=j):
            j and s.lathe(pc[kind], m, n=9, crease=42); kind == 'pawn' and ball(s, (0, .058, 0), .016, m, n=8, k=5); kind == 'king' and (s.box((0, .142, 0), (.010, .034, .010), 'gold'), s.box((0, .146, 0), (.026, .009, .009), 'gold')); kind == 'queen' and ball(s, (0, .116, 0), .011, 'gold', n=7, k=5)
    for n, (f, r, m, a) in enumerate(((2, 2, 'ivory', 200), (5, 5, 'ebony', 10))):
        p = np.array(at(f, r)); j = s.joint('Knight%d' % n, p); s.move(j, 5.0, 1.0, n * 2.4, tall=[1, .86, 1.16, .94, 1], ry=[0, 0, 26, 0, 0])
        with s.at(p, (0, a, 0), bone=j):
            turned(s, [(.030, 0), (.032, .012), (.018, .026)], m, n=9); s.tube([(0, .02, -.004), (0, .055, -.010), (0, .084, .0), (0, .080, .026)], [.018, .019, .017, .009], m, n=7); [s.tube([(q * .008, .090, -.006), (q * .010, .106, -.008)], [.006, .002], m, n=4) for q in (-1, 1)]; [blade(s, (0, .084 - .018 * k, -.006), (0, .080 - .020 * k, -.040), .016, 'gold', .1, n=2) for k in range(2)]
    s.fx('sparkle', (0, .84, 0), n=2, spread=.3, rise=.05, size=.06)


@prop('Hall', solid=.85)
def JackBox(s):
    """A jack-in-the-box with no patience at all."""
    PLAYS.on(s); s.paint('box', 'glaze', C('#3a5ac8'), motif='star', motif_size=.17, motif_color='#ffe08a'); s.paint('jackc', 'velvet', C('#e0304a'), motif='diamonds', motif_size=.08, motif_color='#ffcf4a'); w = .23; [block(s, p, z, 'box', .008) for p, z in (((0, .03, 0), (w * 2, .06, w * 2)), ((0, .22, w - .015), (w * 2, .44, .03)), ((0, .22, -w + .015), (w * 2, .44, .03)), ((w - .015, .22, 0), (.03, .44, w * 2)), ((-w + .015, .22, 0), (.03, .44, w * 2)))]; [s.tube([(x * w, 0, z * w), (x * w, .45, z * w)], .018, 'gold', n=6) for x in (-1, 1) for z in (-1, 1)]; L = s.joint('Lid', (0, .45, -w)); s.move(L, 6.5, 3.6, rx=[-42, -46, -112, -104, -108, -106, -60, -42]); block(s, (0, .458, 0), (w * 2.06, .026, w * 2.06), 'box', .008, bone=L); ball(s, (0, .474, w * .86), (.024, .014, .024), 'gold', n=8, k=4, bone=L)
    c = s.joint('Crank', (w, .24, 0)); spin(s, c, 1.6, 'rx'); s.tube([(w - .01, .24, 0), (w + .06, .24, 0), (w + .06, .33, 0), (w + .12, .33, 0)], .012, 'gold', n=6, bone=c); ball(s, (w + .125, .33, 0), .025, 'accent', n=8, k=6, bone=c); T, lo = .52, .30; up = [lo, lo, 1.18, .92, 1.05, .98, .5, lo]; j = s.joint('Spring', (0, .06, 0)); s.move(j, 6.5, 3.6, tall=up); s.tube([(math.sin(a) * .066, .062 + T * a / (TAU * 7), math.cos(a) * .066) for a in np.linspace(0, TAU * 7, 57)], .010, 'silver', n=4, crease=80, bone=j); h = s.joint('Jack', (0, .06 + T, 0)); s.move(h, 6.5, 3.6, y=[(u - 1) * T for u in up], rz=[0, 0, 8, -10, 7, -5, 0, 0])
    with s.at((0, .06 + T, 0), bone=h):
        s.lathe([(.12, -.040), (.135, -.030), (.135, -.018), (.06, -.012)], 'gold', n=14); s.rings([s.ring((0, y, 0), q, q, 14) for y, q in ((-.03, .085), (.02, .10), (.10, .065), (.15, .050))], 'jackc', crease=80); [blade(s, (math.sin(a) * .03, .13, math.cos(a) * .03), (math.sin(a) * .145, .115, math.cos(a) * .145), .075, ('cloth2', 'accent')[k % 2], .1, n=2) for k, a in enumerate(np.linspace(0, TAU, 9)[:-1])]; ball(s, (0, .245, 0), (.105, .110, .100), 'paint', n=14, k=9); ball(s, (0, .24, .100), .024, 'red', n=8, k=5); [ball(s, (q * .042, .275, .086), .018, 'eyew', n=8, k=5) for q in (-1, 1)]; [ball(s, (q * .042, .275, .100), .010, 'ink', n=6, k=4) for q in (-1, 1)]; s.tube(bend([(-.05, .212, .080), (0, .185, .084), (.05, .212, .080)], 4), .008, 'red', n=5)
        for q in (-1, 1):
            s.tube(bend([(q * .02, .30, 0), (q * .11, .40, 0), (q * .20, .30, .02)], 5), [(0, .070), (.5, .045), (1, .012)], ('jackc', 'cloth2')[q > 0], n=8, crease=80); ball(s, (q * .205, .285, .02), .024, 'gold', n=8, k=6)
    s.fx('stars', (0, .9, 0), n=3, spread=.2, rise=.4); s.fx('confetti', (0, 1.2, 0), n=7, near=3.0)


@prop('Hall', solid=.6)
def GiantTop(s):
    """A top as big as a cat, that has never been known to fall over."""
    PLAYS.on(s); s.paint('topc', 'glaze', C('#e8463a'), trims=((.30, .40, C('#ffe08a')), (.52, .62, C('#3a8ad0')), (.76, .84, C('#ffe08a')))); turned(s, [(.25, 0), (.26, .02), (.20, .05), (.10, .055), (.0, .035)], 'gold', n=20); w = s.joint('Lean', (0, .036, 0)); s.move(w, 5.2, None, rx=[4, 0, -4, 0], rz=[0, 4, 0, -4]); j = s.joint('Spin', (0, .036, 0), 'Lean'); spin(s, j, 1.1); turned(s, [(.010, .036), (.035, .10), (.16, .24), (.22, .32), (.215, .37), (.12, .43), (.045, .46), (.025, .48), (.022, .60), (.040, .62), (.040, .65), (.015, .665)], 'topc', n=20, bone=j); [s.tube([(0, .60, 0), (math.sin(a) * .075, .61, math.cos(a) * .075)], [.016, .010], 'gold', n=5, bone=j) for a in np.linspace(0, TAU, 4)[:-1]]; s.fx('ring', (0, .35, 0), n=2, size=.65, alpha=.5, colour='#ffe08a'); s.fx('sparks', (0, .06, 0), n=5, spread=.05, rise=.3)


@prop('Hall', solid=.5)
def CardLamp(s):
    """A lamp made of a card house: the hand of cards at the top fans itself."""
    PLAYS.on(s); s.paint('card', 'paper', C('#fffaf0')); s.paint('cardb', 'plain', C('#c0304a'), motif='diamonds', motif_size=.05, motif_color='#ffd8a0'); t = .012
    for lvl, (n, y) in enumerate(((3, 0), (2, .285), (1, .57))):
        for k in range(n):
            x = (k - (n - 1) / 2) * .19; [block(s, (x + q * .047, y + .14, 0), (t, .292, .20), ('card', 'cardb')[(k + lvl + (q > 0)) % 2], 0, (0, 0, q * 18.5)) for q in (-1, 1)]
        lvl < 2 and block(s, (0, y + .281, 0), (.19 * n - .06, t, .20), 'cardb', 0)
    s.tube([(0, .83, 0), (0, 1.26, 0)], .014, 'gold', n=7); ball(s, (0, .85, 0), .024, 'gold', n=8, k=5); ball(s, (0, 1.24, 0), .034, 'gold', n=9, k=6)
    for k in range(5):
        a = -44 + 22 * k; j = s.joint('Card%d' % k, (0, 1.24, 0)); s.move(j, 4.6, None, k * .12, rz=[0, -(k - 2) * 5, 0, (k - 2) * 7]); m = SUITS[k % 4]
        with s.at((0, 1.24, .012 * (k - 2)), (0, 0, -a), bone=j):
            board(s, [(-.10, 0), (.10, 0), (.10, .40), (-.10, .40)], .010, 'card', (0, 0, 0), bevel=.002); board(s, sized(m[0], .055), .016, 'red' if k % 4 in (0, 3) else 'ink', (0, .24, 0), bevel=.002); [board(s, sized(m[0], .020), .016, 'red' if k % 4 in (0, 3) else 'ink', (q * .070, .20 + q * -.155, 0), bevel=.001) for q in (-1, 1)]
    lit(s, (0, 1.46, .05), 1.6, alpha=.42); s.fx('suits', (0, 1.6, 0), n=3, spread=.2)


@prop('Hall', solid=.9)
def PrizeShelf(s):
    """The shelf of prizes. They've been there a long time, and wave at anybody who looks lucky."""
    PLAYS.on(s); w, h, d = 1.30, 1.85, .38; Y = carcass(s, w, h, d, 4, 'wood', 'dark', top=None); s.paint('sign', 'glaze', C('#e8463a')); r = np.random.default_rng(4); cs = ('#e8a04a', '#8fb8f0', '#f08ab0', '#8ad08a', '#c8a0f0', '#fff0d8'); [fur(s, 'plush%d' % k, c, freq=18.) for k, c in enumerate(cs)]; s.paint('muzzle', 'fur', C('#fff4e0'))
    for k, (y, g) in enumerate(Y[:3]):
        for m in range(3):
            x = (m - 1) * .38 + r.uniform(-.02, .02); q = (k * 3 + m); u = .075 + .012 * (q % 2); c = 'plush%d' % (q % 6); j = s.joint('Toy%d' % q, (x, y, .04)); s.move(j, 4.2 + .37 * q, 1.0, q * .8, rz=[0, 8, -8, 6, 0], tall=[1, 1.06, .97, 1.03, 1]); s.move(j, 1.3, None, q * .11, near=2.4, rz=[0, 7, 0, -7])
            with s.at((x, y, .04), bone=j):
                ball(s, (0, u * 1.0, 0), (u, u * 1.05, u * .85), c, n=11, k=7); ball(s, (0, u * 2.45, .01), (u * .88, u * .80, u * .78), c, n=12, k=7); ball(s, (0, u * 2.25, u * .72), (u * .40, u * .30, u * .30), 'muzzle', n=8, k=5); ball(s, (0, u * 2.36, u * 1.0), u * .11, 'nose', n=6, k=4); [ball(s, (e * u * .36, u * 2.62, u * .68), u * .11, 'ink', n=6, k=4) for e in (-1, 1)]; [(ball(s, (e * u * .62, u * 3.12, 0), (u * .30, u * .30, u * .16), c, n=8, k=5) if q % 3 == 0 else s.tube([(e * u * .34, u * 3.0, 0), (e * u * .44, u * (4.1 if q % 3 == 1 else 3.7), -u * .1)], [u * .24, u * (.18 if q % 3 == 1 else .04)], c, n=7, flat=(1, .5))) for e in (-1, 1)]; [ball(s, (e * u * .55, u * .25, u * .62), (u * .34, u * .28, u * .40), c, n=8, k=5) for e in (-1, 1)]; [s.tube([(e * u * .78, u * 1.5, .0), (e * u * 1.20, u * (2.1 if e > 0 else 1.0), u * .3)], [u * .30, u * .22], c, n=6) for e in (-1, 1)]
    y, g = Y[3]; [ball(s, (x, y + .075, .02), .078, m, n=12, k=8) for x, m in ((-.42, 'accent'), (-.24, 'cloth2'))]; [bottle(s, (x, y, .03), 'jar', .07, .19, 'glass') for x in (.20, .40)]; [ball(s, (x, y + .10, .03), (.062, .100, .062), m, n=10, k=6) for x, m in ((.20, 'gem'), (.40, 'cloth2'))]; board(s, mirror([(0, 0), (.62, 0), (.60, .16), (.30, .20), (.16, .32), (0, .36)]), .04, 'sign', (0, h + .02, .10), bevel=.010); s.stamp('star', (0, h + .17, .13), .20, '#ffe08a', relief=.4); s.fx('hearts', (0, 1.3, .2), n=2, near=2.4, spread=.4); s.fx('sparkle', (0, h + .2, .16), n=3, spread=.4, rise=.10)


@prop('Hall', sit=[(-.36, 0, 0, .47), (.36, 0, 0, .47)], solid=.9)
def DominoBench(s):
    """A domino for two, on a pair of dice."""
    PLAYS.on(s); s.paint('die', 'glaze', C('#fff8ec')); s.paint('dom', 'glaze', C('#2a2440')); s.paint('pip', 'plain', C('#fff8ec')); s.paint('pipd', 'plain', C('#d8304a'))
    for q in (-1, 1):
        block(s, (q * .48, .16, 0), (.32, .32, .32), 'die', .040, (0, q * 9, 0)); [ball(s, (q * .48 + a, .16 + b, .160 - q * a * .158), (.032, .032, .014), 'pipd', n=9, k=5) for a, b in (((-.07, -.07), (.07, .07), (-.07, .07), (.07, -.07)) if q < 0 else ((-.07, .07), (0, 0), (.07, -.07)))]
    block(s, (0, .365, 0), (1.52, .10, .50), 'dom', .022); s.box((0, .368, .252), (.018, .07, .012), 'gold'); [ball(s, (x, .366, .250), (.022, .022, .010), 'pip', n=8, k=4) for x in (-.62, -.5, -.38, -.26, .20, .44, .64)]
    for k, q in enumerate((-1, 1)):
        cushion(s, (q * .37, .455, 0), (.66, .10, .44), 'cloth2' if q > 0 else 'cloth', name='Seat%d' % k, power=4.0, pipe='pipe', button='gold')
    s.fx('sparkle', (0, .45, .26), n=2, spread=.6, rise=.03, size=.06)


@prop('Hall')
def SnakeRug(s):
    """A race-game rug: a path of squares that's really a snake, with its tongue out."""
    PLAYS.on(s); O = oval(1.5, 1.15, 36, power=3.2); P = np.array(bend([(-1.15, -.70, 0), (-.2, -.80, 0), (.95, -.62, 0), (.90, -.10, 0), (-.0, -.12, 0), (-.95, -.02, 0), (-.92, .52, 0), (-.1, .60, 0), (.72, .56, 0)], 90))[:, :2]; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])

    def field(x, z):
        d = np.hypot(x[:, None] - P[:, 0], z[:, None] - P[:, 1]); k = d.argmin(1); m = d.min(1); c = np.tile(C('#1f6a52'), (len(x), 1)); n = np.floor(L[k] / .20); body = m < .15; c = np.where(body[:, None], pick(('#ffd45a', '#e8584a', '#fff4dc', '#5aa8e8'), n), c); e = body & ((m > .125) | (np.abs(L[k] / .20 % 1 - .02) < .06)); return np.where(e[:, None], C('#2a2440'), c)
    rug(s, O, [(.05, '#ffe0a0'), (.06, '#d8304a')], field, fringe='trim', marks=[('eye', .80, .50, .10, '#fff8e0'), ('star', -1.12, .92, .16, '#ffe08a'), ('star', 1.18, .16, .16, '#ffe08a'), ('heart', .35, .92, .15, '#ff8aa0')]); s.fx('sparkle', (0, .05, 0), n=2, spread=1., rise=.05, size=.07)
