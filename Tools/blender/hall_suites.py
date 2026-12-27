"""The four suites: Moonrise, Rosewood, Seaglass and Starling, each with a bed, a chair, a lamp and a rug of its own (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop
from hall_tree import birds_, twigs

NIGHT = Wear(wood='#5a5088', dark='#2a2450', cloth='#3f4aa0', cloth2='#c8d0ff', trim='#e8ecff', metal='#d8dcf8', motif='moon', motif_size=.17, motif_color='#a0b0ff', glow='#c8d8ff', accent='#8a7ae0')
ROSE = Wear(wood='#a04a3a', dark='#5a2430', cloth='#e87a90', cloth2='#fff0e8', trim='#ffe0d8', metal='#f0b870', motif='petal', motif_size=.15, motif_color='#ffc0cc', motif_turn=1, glow='#ffd0b8', accent='#c83a58', leaf='#6a9a4a')
SEAG = Wear(wood='#8ab0a8', dark='#3a6a78', cloth='#5ac0b8', cloth2='#f0fff8', trim='#ffffff', metal='#c8e8d8', motif='shell', motif_size=.17, motif_color='#c0f8f0', glow='#b8fff0', accent='#4a90c8', leaf='#5ab890', stone='#d8e8e0')
STAR = Wear(wood='#8a6a3a', dark='#2f2a3a', cloth='#4a3a78', cloth2='#f0c860', trim='#fff0c0', metal='#f0c050', motif='star', motif_size=.14, motif_color='#ffe08a', glow='#ffe090', accent='#3a9ac0', leaf='#6a9a5a')
WEARS = (NIGHT, ROSE, SEAG, STAR)


def bedding(s, w, L, y, quilt, sheet='cloth2', pillow_='trim', n=2, x0=0.0):
    """A made bed lying along z, its head at -z; the quilt breathes. Returns the quilt's joint."""
    block(s, (0, y + .09, 0), (w, .20, L), sheet, .05, crease=80); [pillow(s, ((k - (n - 1) / 2) * w * .46, y + .25, -L * .38), (w * .44, .15, .44), pillow_, (14, 0, 0), power=4.0, pipe='pipe') for k in range(n)]; j = s.joint('Quilt', (0, y + .14, L * .12)); s.move(j, 4.8, None, tall=[1, 1.10, 1.03, .97]); Z = ((-.17, .05), (-.05, .10), (.18, .12), (.36, .09), (.505, .04)); V = [[(v * (w / 2 + .03) * (1 if abs(v) < .99 else 1.0), y + .185 + h * (1 - abs(v) ** 3) - (.16 if abs(v) > .97 else 0), z * L) for v in (1, .98, .7, .35, 0, -.35, -.7, -.98, -1)] for z, h in Z]; s.rings(V, quilt, closed=False, cap0=False, cap1=False, orient=False, crease=80, bone=j); s.tube([V[0][k] for k in range(1, 8)], .034, pillow_, n=6, crease=80, bone=j); return j


@prop('Hall', solid=.95)
def NightBed(s):
    """Moonrise's bed: a four-poster with the night sky for a canopy; its curtains stir."""
    NIGHT.on(s); s.paint('skyc', 'velvet', C('#1f2660'), motif='star', motif_size=.19, motif_color='#ffe8a0', motif_turn=1); w, L, h = 1.62, 2.10, 2.15; block(s, (0, .28, 0), (w + .08, .16, L + .06), 'darkx', .02); bedding(s, w - .04, L - .08, .34, 'cloth')
    for x in (-1, 1):
        for z in (-1, 1):
            turned(s, [(.055, 0), (.06, .04), (.045, .10), (.055, .34), (.035, .52), (.045, 1.0), (.030, 1.7), (.045, h - .10), (.035, h)], 'darkt', (x * (w / 2 + .02), 0, z * (L / 2)), n=9); layers(s, sized(MOON, .075), [(.004, -.014), (0, 0), (.004, .014)], 'silver', (x * (w / 2 + .02), h + .10, z * (L / 2)), crease=40); s.tube([(x * (w / 2 + .02), h - .02, z * L / 2), (x * (w / 2 + .02), h + .05, z * L / 2)], .012, 'silver', n=5); c = s.joint('Cur%d%d' % (x > 0, z > 0), (x * (w / 2), h - .05, z * (L / 2 - .03))); s.move(c, 4.0 + .4 * x + .3 * z, None, x + z, rz=[0, x * 2.5, 0, x * -1.5], rx=[1.5, 0, -1.5, 0]); s.rings([[(x * (w / 2 + .01) + .03 * math.sin(u * 30), y, z * (L / 2 - .02 - u * f)) for u in np.linspace(0, .42, 9)] for y, f in ((h - .06, 1.0), (1.35, .75), (1.00, .30), (.95, .28), (.45, .50))], 'cloth2', closed=False, cap0=False, cap1=False, orient=False, crease=80, bone=c); s.rings([[(x * (w / 2 + .01) + .03 * math.sin(u * 30), y, z * (L / 2 - .02 - u * f)) for u in np.linspace(0, .42, 9)][::-1] for y, f in ((h - .06, 1.0), (1.35, .75), (1.00, .30), (.95, .28), (.45, .50))], 'cloth2', closed=False, cap0=False, cap1=False, orient=False, crease=80, bone=c); ball(s, (x * (w / 2 + .01), .975, z * (L / 2 - .08)), (.05, .035, .07), 'silver', n=8, k=5, bone=c)
    block(s, (0, h - .02, 0), (w + .12, .07, L + .08), 'skyc', .015); layers(s, mirror([(0, 0), (.72, 0), (.74, .30), (.50, .62), (.20, .78), (0, .94)]), [(.02, -.05), (0, -.02), (0, .02), (.02, .05)], 'darkx', (0, .36, -L / 2 - .02), crease=40); layers(s, sized(MOON, .22), [(.01, 0), (0, .02), (.02, .045)], 'glow', (.02, .98, -L / 2 + .02), crown=.02, crease=50); s.fx('halo', (0, 1.0, -L / 2 + .15), size=1.5, alpha=.34, colour='Glow'); s.fx('stars', (0, .9, .1), n=3, spread=.6); s.fx('sparkle', (0, h - .1, 0), n=4, spread=.7, rise=.04)


@prop('Hall', solid=.95)
def RoseBed(s):
    """Rosewood's bed: a sleigh carved all over with roses, one or two of them real."""
    ROSE.on(s); s.paint('rosep', 'leaf', C('#e83a5a'), color2=C('#ff9aa8'), veins=False); s.paint('quiltr', 'velvet', C('#e87a90'), motif='quilt', motif_size=.24, motif_color='#ffffff', patches=('#e87a90', '#fff0e8', '#c83a58', '#f8c0b0', '#a8c890')); w, L = 1.56, 2.0; bedding(s, w - .01, L - .1, .34, 'quiltr')
    for z, H in ((-1, 1.18), (1, .80)):
        P = [(.30, .0), (.34, .02), (H * .62, .06), (H * .86, .14), (H * .97, .27), (H * .90, .37), (H * .80, .34)]; s.rings([[(x, y, z * (L / 2 + d)) for x in (-w / 2 - .04, -w / 4, 0, w / 4, w / 2 + .04)] for y, d in P], 'woodx', closed=False, cap0=False, cap1=False, orient=False, crease=60); s.rings([[(x, y, z * (L / 2 + d - .05 * (y < H * .95) + .0)) for x in (-w / 2 - .04, -w / 4, 0, w / 4, w / 2 + .04)][::-1] for y, d in P], 'woodx', closed=False, cap0=False, cap1=False, orient=False, crease=60); [s.tube([(q * (w / 2 + .04), y, z * (L / 2 + d - .02)) for y, d in P], .034, 'darkt', n=6, crease=80) for q in (-1, 1)]; s.tube([(-w / 2 - .04, H * .80, z * (L / 2 + .33)), (w / 2 + .04, H * .80, z * (L / 2 + .33))], .036, 'darkx', n=8)
        for k in range(3 if z < 0 else 5):
            x = (k - (1 if z < 0 else 2)) * (.36 if z < 0 else .30); y, d = H * .66, .05; flower(s, (x, y, z * (L / 2 + d) + (.02 if z < 0 else .02)), .10, 7, 'rosep' if (k + (z > 0)) % 2 else 'woodx', 'rosep' if (k + (z > 0)) % 2 else 'woodx', (0, .1, 1), cup=.6, layers_=2)
    [block(s, (q * (w / 2 + .02), .34, 0), (.07, .22, L + .02), 'woodz', .018) for q in (-1, 1)]; [ball(s, (q * (w / 2 + .02), .055, z * (L / 2 - .05)), (.07, .058, .07), 'darkx', n=9, k=6) for q in (-1, 1) for z in (-1, 1)]; [s.tube([(q * (w / 2 + .02), .06, z * (L / 2 - .05)), (q * (w / 2 + .02), .30, z * (L / 2 - .02))], .045, 'darkt', n=7) for q in (-1, 1) for z in (-1, 1)]
    v = s.joint('Briar', (-w / 2, 1.10, -L / 2 - .2)); s.move(v, 5.0, None, rz=[0, 2, 0, -2]); s.tube(bend([(-w / 2 - .03, .60, -L / 2 - .08), (-w / 2 - .04, 1.02, -L / 2 - .27), (-.42, 1.22, -L / 2 - .30), (.05, 1.17, -L / 2 - .28)], 12), [(0, .020), (1, .007)], 'stem', n=5, bone=v); [flower(s, p, .085, 7, 'rosep', 'rosep', (.1, .6, .8), v, .6, 2) for p in ((-.42, 1.215, -L / 2 - .295), (-w / 2 - .02, 1.05, -L / 2 - .25))]; [blade(s, p, np.array(p) + np.array(q), .10, 'leaf', .2, v) for p, q in (((-.20, 1.21, -L / 2 - .29), (.12, .08, .08)), ((-.60, 1.17, -L / 2 - .29), (-.06, .13, .06)), ((.05, 1.17, -L / 2 - .28), (.13, .0, .06)))]; s.fx('petals', (-.3, 1.35, -L / 2 - .1), n=5, spread=.55, rise=1.0, colour='#ff7a90')


@prop('Hall', solid=.95)
def BoatBed(s):
    """Seaglass's bed: a rowing boat that never got any further than this, still rocking."""
    SEAG.on(s); s.paint('hull', 'oak', C('#8ab0a8'), grain='z', planks=7); s.paint('quilts', 'velvet', C('#5ac0b8'), motif='waves', motif_size=.16, motif_color='#e8fffa', motif_w=.16); j = s.joint('Rock', (0, .0, 0)); s.move(j, 5.0, None, rz=[0, 1.1, 0, -1.1])
    for z in (-.62, .62):
        board(s, mirror([(0, 0), (.50, 0), (.56, .30), (.46, .30), (.34, .14), (0, .10)]), .09, 'darkx', (0, 0, z), bevel=.012)
    Z = (-1.28, -1.05, -.55, 0, .50, .86, 1.10, 1.25, 1.34); W = (.42, .66, .80, .84, .78, .60, .40, .19, .03); H = (.96, .80, .66, .62, .67, .76, .87, .98, 1.08)
    sec = lambda z, w, h, t=0.0: [(math.sin(a) * (w - t) , .16 + t + (h - .16 - t) * (1 - math.cos(a)) ** 1.2 + .05 * (abs(z) / 1.28) ** 3 + (.42 * max(0, (z - .5) / .84) ** 2.2 * max(0, math.cos(a)) if z > .5 else 0), z) for a in np.linspace(-math.pi / 2, math.pi / 2, 11)]
    with s.at((0, 0, 0), bone=j):
        s.rings([sec(z, w, h) for z, w, h in zip(Z, W, H)], 'hull', closed=False, cap0=False, cap1=False, orient=False, crease=70); s.rings([sec(z, w, h, .035 if w > .1 else .0)[::-1] for z, w, h in zip(Z, W, H)], 'hull', closed=False, cap0=False, cap1=False, orient=False, crease=70); [s.tube([sec(z, w, h)[k] for z, w, h in zip(Z, W, H)], .034, 'trim', n=6, crease=80) for k in (0, 10)]; s.tube([sec(*q)[5] for q in zip(Z, W, H)], .030, 'darkz', n=5); s.tube([sec(Z[0], W[0], H[0])[0], sec(Z[0], W[0], H[0])[10]], .034, 'trim', n=6); s.mesh(sec(Z[0], W[0], H[0]), [tuple(range(11)), tuple(range(10, -1, -1))], 'hull', orient=False)
    
    with s.at((0, 0, -.24)):
        bedding(s, 1.08, 1.56, .30, 'quilts')
    s.tube([(0, .60, -1.24), (0, 1.90, -1.20)], [.032, .022], 'woody', n=8, bone=j); f = s.joint('Sail', (0, 1.86, -1.20), 'Rock'); s.move(f, 3.6, None, ry=[0, 9, 0, -9]); s.mesh([(0, 1.86, -1.19), (.0, 1.30, -1.19), (.50, 1.36, -1.10), (.22, 1.62, -1.08)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'cloth2', orient=False, bone=f); l = s.joint('Lamp', (0, 1.88, -1.20), 'Rock'); wag(s, l, 'rz', 8, 3.0); s.tube([(0, 1.88, -1.20), (-.14, 1.92, -1.12), (-.22, 1.82, -1.08)], [.012, .010, .006], 'gold', n=5, bone=l); turned(s, [(.05, 1.62), (.075, 1.64), (.07, 1.78), (.03, 1.83)], 'pane', (-.22, 0, -1.08), n=9, bone=l); s.fx('halo', (-.22, 1.72, -1.06), 'Lamp', size=1.3, alpha=.44, colour='Glow'); s.fx('bubbles', (0, .3, 0), n=5, spread=.9, rise=.8); s.fx('ring', (0, .02, 0), n=2, size=2.6, alpha=.35, life=5.0)


@prop('Hall', solid=.95)
def StarlingBed(s):
    """Starling's bed: a round one, woven, up on four branches, with a whole family of starlings on the headboard."""
    STAR.on(s); birds_(s); s.paint('coat7', 'fur', C('#2a3a4a'), freq=20.); s.paint('quill7', 'leaf', C('#2a6a7a'), color2=C('#7a5ac0'), veins=False); P = [(.62, .16), (.92, .26), (1.04, .44), (1.02, .58)]; s.lathe(P + [(.95, .62), (.90, .52), (.70, .42), (0, .40)], 'wicker', n=26, crease=60); twigs(s, P, 8, 5); [leg(s, (math.sin(a) * .66, .24, math.cos(a) * .66), (math.sin(a) * .84, 0, math.cos(a) * .84), .055, style='root', mat='woodt') for a in np.linspace(0, TAU, 5)[:-1] + .78]; s.rings([s.ring((0, y, 0), q, q, 24) for y, q in ((.40, .86), (.46, .92), (.60, .90), (.64, .82))], 'trim', crease=80); [pillow(s, (x, .74, z), (.52, .15, .40), m, (10, a, 0), power=3.6, pipe='pipe') for x, z, a, m in ((-.30, -.56, 22, 'cloth2'), (.32, -.54, -20, 'cloth'))]; j = s.joint('Quilt', (0, .60, .18)); s.move(j, 4.6, None, tall=[1, 1.10, 1.03, .97]); s.rings([[(math.sin(a) * r, y, .16 + math.cos(a) * r * (.80 if math.cos(a) < 0 else .82)) for a in np.linspace(0, TAU, 21)[:-1]] for r, y in ((.90, .56), (.86, .67), (.60, .73), (.25, .76), (.02, .765))], 'cloth', cap0=False, crease=80, bone=j)
    P2 = [bend([(q * .55, .50, -.86), (q * .74, .96, -1.02), (q * .40, 1.36, -1.06), (-q * .16, 1.44 + .06 * q, -1.02)], 9) for q in (-1, 1)]; [s.tube(p, [(0, .055), (1, .016)], 'woodt', n=8, crease=70) for p in P2]; [blade(s, p[k], np.array(p[k]) + np.array([q * .10, .12, .05 * (-1) ** k]), .11, 'leaf', .2) for q, p in zip((-1, 1), P2) for k in (3, 5, 7, 8)]
    for k, (q, m, f) in enumerate(((0, 6, 20), (0, 7, -10), (1, 6, -24))):
        p = np.array(P2[q][m]); bird(s, p + [0, .022, 0], .062, 'coat7', belly='coat7', quill='quill7', name='Star%d' % k, face=f, tail=.8)
    s.fx('sparkle', (0, 1.3, -.95), n=6, spread=.6, rise=.3, colour='#ffe08a'); s.fx('notes', (0, 1.55, -.9), n=3, spread=.4, near=3.6); s.fx('feathers', (0, 1.0, 0), n=2, spread=.6, colour='#4a6a8a')


@prop('Hall', n=4, sit=[(0, .04, 0, .49)], solid=.88)
def SuiteChair(s, i):
    """A chair for each suite: a crescent, a rose, a scallop, a pair of wings."""
    W = WEARS[i]; W.on(s)
    if i == 0:
        O = loop([(-.40, .30), (0, .28), (.40, .30), (.46, .70), (.44, 1.02), (.30, 1.24), (.16, 1.02), (0, .94), (-.16, 1.02), (-.30, 1.24), (-.44, 1.02), (-.46, .70)], 2); couch(s, .94, .84, .48, 1.2, O, 1, 'wing', 'cloth', 'cloth2', 'darkt', 'silver', 'ball', -8, None, None, .66, .15); [(s.tube([(q * .30, 1.20, -.40), (q * .30, 1.32, -.41)], .012, 'silver', n=5), layers(s, sized(MOON, .06), [(.004, -.012), (0, 0), (.004, .012)], 'glow', (q * .30, 1.38, -.415), crease=40)) for q in (-1, 1)]; s.fx('moons', (0, 1.2, -.3), n=2, spread=.4, size=.07)
    elif i == 1:
        s.paint('rosep', 'leaf', C('#e83a5a'), color2=C('#ff9aa8'), veins=False); s.paint('rosep2', 'leaf', C('#ff6a80'), color2=C('#ffc0c0'), veins=False); legs(s, .48, .44, .34, .032, style='claw', mat='darkt'); s.rings([s.ring((0, y, 0), q, q, 20) for y, q in ((.28, .30), (.32, .40), (.38, .42))], 'leaf', crease=70); cushion(s, (0, .44, .04), (.66, .15, .66), 'cloth2', power=2.0)
        for l, (n, r, H, m) in enumerate(((5, .40, .78, 'rosep'), (5, .34, .60, 'rosep2'), (3, .37, .94, 'rosep'))):
            for k in range(n):
                a = math.pi + (k - (n - 1) / 2) * (.62, .56, .50)[l] + .1 * l; d = np.array([math.sin(a), 0, math.cos(a)]); j = s.joint('P%d_%d' % (l, k), d * r * .85 + [0, .36, 0], None, (0, math.degrees(a), 0)); s.move(j, 5.0 + l, None, k * .4, rx=[0, 2, 0, -1.5]); s.move(j, 4.0, None, near=1.8, rx=[6, 8, 6, 8]); blade(s, d * r * .75 + [0, .34, 0], d * (r + .20) + [0, .34 + H * .82, 0], .52, m, -.12, j, n=5, fold=.5)
        s.fx('petals', (0, 1.0, -.1), n=3, spread=.4, colour='#ff7a90')
    elif i == 2:
        legs(s, .62, .56, .34, .030, style='ball', mat='darkt', foot_mat='silver'); block(s, (0, .345, .02), (.70, .06, .66), 'darkx', .02); cushion(s, (0, .43, .05), (.72, .15, .66), 'cloth2', power=2.8, pipe='pipe'); j = s.joint('Shell', (0, .36, -.24)); breathe(s, j, 5.0, .02); s.paint('shp', 'velvet', C('#5ac0b8')); scallop(s, .82, 'cloth2', 9, 158, .16, .05, .05, .14, back='shp', rot=(-10, 0, 0), at=(0, .33, -.26), bone=j); ball(s, (0, .47, -.20), .055, 'glow', n=11, k=7); s.fx('bubbles', (0, .9, -.1), n=4, spread=.35)
    else:
        birds_(s); s.paint('quill7', 'leaf', C('#3a4a8a'), color2=C('#8a6ad0'), veins=False); s.paint('quill8', 'leaf', C('#f0c860'), color2=C('#fff0c0'), veins=False); frame(s, .56, .54, .47, 'claw', 'woodt', 'woodx', 'gold', 'cloth', cush=.10); s.tube([(0, .44, -.24), (0, .98, -.32)], .030, 'woody', n=8)
        for k, q in enumerate((-1, 1)):
            j = s.joint('Wing%d' % k, (0, .62, -.28)); s.move(j, 5.6, 1.3, rz=[0, q * 9, q * -3, q * 6, 0]); [blade(s, (q * .02, .60 + .04 * m, -.27), (q * (.10 + .10 * m) * (1.0 if m < 4 else .9), 1.40 - .055 * m ** 1.5, -.36 + .03 * m), .17, ('quill7', 'quill8')[m % 2], .08, j, n=4) for m in range(6)]
        ball(s, (0, 1.0, -.325), .05, 'gold', n=10, k=6); s.fx('feathers', (0, 1.0, -.2), n=2, spread=.4, colour='#5a6ab0'); s.fx('sparkle', (0, 1.1, -.25), n=3, spread=.35, rise=.3, colour='#ffe08a')


@prop('Hall', n=4, solid=0)
def BedLamp(s, i):
    """A little lamp for each suite's bedside: a moon caught in a net, a rosebud, a jellyfish, a starling with a star."""
    W = WEARS[i]; W.on(s)
    if i == 0:
        turned(s, [(.10, 0), (.105, .012), (.06, .03), (.02, .05), (.014, .12)], 'silver', n=14); layers(s, sized(MOON, .12), [(.01, -.026), (0, 0), (.01, .026)], 'glow', (0, .24, 0), crown=.014, sink=-.014, crease=50); s.tube([(-.03, .10, 0), (-.02, .13, 0)], .014, 'silver', n=6); j = s.joint('Star', (.070, .328, 0)); s.move(j, 2.6, None, rz=[0, 14, 0, -14]); ball(s, (.072, .328, 0), .009, 'silver', n=6, k=4); s.tube([(.072, .330, 0), (.09, .22, 0)], .0035, 'silver', n=4, bone=j); layers(s, sized(star(1, .48), .034), [(.003, -.007), (0, 0), (.003, .007)], 'glow', (.09, .19, 0), bone=j); at, c = .25, 'Glow'
    elif i == 1:
        s.paint('rosep', 'glow', C('#ff7a8a'), hot=C('#fff0e0'), cool=C('#d83a5a'), glow=.5); pot(s, 'cup', .070, .10, 'china'); cane(s, [(0, .07, 0), (.03, .18, 0), (0, .29, 0)], .008, 'stem', 5, 5); [blade(s, (.02, .16 + .05 * k, 0), (.02 + q * .10, .21 + .05 * k, .02), .06, 'leaf', .2) for k, q in ((0, 1), (1, -1))]; ball(s, (0, .335, 0), (.045, .058, .045), 'rosep', n=10, k=7)
        for k in range(5):
            a = TAU * k / 5; j = s.joint('Petal%d' % k, (0, .29, 0), None, (0, math.degrees(a), 0)); s.move(j, 5.0, None, k * .3, rx=[0, 7, 0, -3]); s.move(j, 4.0, None, near=1.6, rx=[24, 28, 24, 28]); blade(s, (math.sin(a) * .012, .285, math.cos(a) * .012), (math.sin(a) * .070, .41, math.cos(a) * .070), .09, 'rosep', -.18, j, n=4)
        at, c = .36, '#ffa0a0'
    elif i == 2:
        s.paint('jel', 'glow', C('#8af0e0'), hot=C('#ffffff'), cool=C('#4aa0c8'), glow=.6); boulder(s, (0, .03, 0), (.11, .05, .10), 'stone', 2); s.tube([(0, .05, 0), (0, .26, 0)], .010, 'silver', n=6); j = s.joint('Bell', (0, .26, 0)); s.move(j, 2.6, None, tall=[1, 1.14, 1, .90]); s.rings([s.ring((0, y, 0), q, q, 14) for y, q in ((.255, .070), (.262, .105), (.30, .110), (.35, .085), (.385, .040), (.395, .005))], 'jel', crease=80, bone=j); [s.tube(bend([(math.sin(a) * .08, .262, math.cos(a) * .08), (math.sin(a) * .09, .20, math.cos(a) * .09), (math.sin(a + .4) * .07, .14, math.cos(a + .4) * .07)], 5), [(0, .009), (1, .003)], 'jel', n=4, bone=j) for a in np.linspace(0, TAU, 7)[:-1]]; s.fx('bubbles', (0, .38, 0), n=3, spread=.05, rise=.25, size=.03); at, c = .32, '#a0fff0'
    else:
        birds_(s); s.paint('coat7', 'fur', C('#2a3a4a'), freq=20.); s.paint('quill7', 'leaf', C('#2a6a7a'), color2=C('#7a5ac0'), veins=False); turned(s, [(.09, 0), (.10, .015), (.05, .035), (.022, .05), (.020, .10)], 'woodt', n=12); s.tube([(-.10, .11, 0), (.10, .11, 0)], .014, 'woodx', n=6); bird(s, (0, .122, 0), .058, 'coat7', belly='coat7', quill='quill7', name='Star', tail=.8); s.tube([(.075, .11, .0), (.10, .26, .02), (.05, .35, .05)], .005, 'gold', n=4); j = s.joint('Lamp', (.05, .35, .05)); s.move(j, 2.8, None, rz=[0, 9, 0, -9]); s.tube([(.05, .352, .05), (.05, .31, .05)], .004, 'gold', n=3, bone=j); layers(s, sized(star(1, .5), .055), [(.005, -.013), (0, 0), (.005, .013)], 'glow', (.05, .275, .05), crown=.008, sink=-.008, bone=j); at, c = .30, 'Glow'
    s.fx('halo', (0, at, .02), size=1.1, alpha=.44, colour=c); s.fx('sparkle', (0, at + .05, 0), n=2, spread=.12, rise=.08, size=.06)


@prop('Hall', n=4)
def SuiteRug(s, i):
    """A rug for each suite: the moon and its tides, a bed of roses, a pool, a murmuration."""
    W = WEARS[i]; W.on(s)
    if i == 0:
        rug(s, oval(1.5, 1.5, 36), [(.05, '#e8ecff'), (.05, '#8a7ae0')], lambda x, z: np.where((np.hypot(x + .15, z) < .78)[:, None] & (np.hypot(x - .22, z) > .68)[:, None], C('#f0f0ff'), pick(('#2a3278', '#34408a', '#3f4c9a'), np.floor(np.hypot(x + .15, z) / .20))), marks=[('star', math.sin(a) * r, math.cos(a) * r, k, '#ffe8a0', a * 40) for a, r, k in ((.3, .9, .20), (1.4, .55, .16), (1.9, 1.0, .14), (2.8, 1.1, .20), (4.0, 1.2, .16), (5.4, 1.15, .18))]); s.fx('sparkle', (0, .05, 0), n=4, spread=.9, rise=.03)
    elif i == 1:
        r = np.random.default_rng(3); rug(s, [(-1.6, -1.05), (1.6, -1.05), (1.6, 1.05), (-1.6, 1.05)], [(.05, '#fff0e0'), (.09, '#c83a58'), (.03, '#fff0e0')], lambda x, z: np.where((np.abs(np.sin(x * 4.2) * .18 - (z % .55) + .27) < .02)[:, None], C('#7a9a58'), C('#8a3048')), fringe='trim', marks=[('petal', x + d * .055, z + e * .055, .15, c, t) for x, z in ((-1.0, -.45), (-.35, .35), (.3, -.35), (.95, .40), (-1.0, .55), (.95, -.55), (-.35, -.55), (.3, .6)) for d, e, t, c in ((0, 1, 0, '#ff8a98'), (1, 0, 90, '#ff6a80'), (0, -1, 180, '#ff8a98'), (-1, 0, 270, '#ff6a80'))]); s.fx('petals', (0, .5, 0), n=3, spread=1.0, rise=.5, near=2.4, colour='#ff7a90')
    elif i == 2:
        rug(s, loop([(-1.5, -.3), (-1.1, -.95), (-.1, -1.0), (.8, -1.15), (1.5, -.5), (1.35, .4), (.7, .75), (.2, 1.1), (-.8, 1.0), (-1.4, .5)], 4), [(.07, '#ffffff'), (.12, '#a8f0e4'), (.14, '#6ad0c8')], lambda x, z: np.where((np.abs(np.sin(x * 5 + np.sin(z * 4)) * .5 + z * 3 % 1 - .5) < .07)[:, None], C('#a8f0f0'), pick(('#3a9ab8', '#4aacc0'), np.floor(np.hypot(x, z) / .35))), marks=[('fish', -.55, -.2, .36, '#ff9a5a', 20), ('fish', .5, .15, .28, '#ffd06a', 200), ('shell', -.2, .55, .22, '#ffd0c0', 0)]); s.fx('ring', (0, .03, 0), n=2, size=1.6, alpha=.4, near=3.0); s.fx('bubbles', (0, .03, 0), n=4, spread=.8, rise=.5)
    else:
        r = np.random.default_rng(11); rug(s, [(-1.5, -1.1), (1.5, -1.1), (1.5, 1.1), (-1.5, 1.1)], [(.06, '#f0c860'), (.05, '#2f2a3a'), (.03, '#f0c860')], lambda x, z: np.where((((x - 1.0) ** 2 + (z - .9) ** 2) < .13)[:, None], C('#ffe8a0'), pick(('#3a3070', '#4a3c84', '#6a4a94', '#a05a90', '#d8787a'), np.clip(np.floor((z + 1.1) / .44), 0, 4))), marks=[('bird', math.sin(k * .42) * (.25 + .055 * k) - .25, -math.cos(k * .42) * (.16 + .036 * k) + .05, .13 + .008 * k, '#241c3a', k * 21) for k in range(18)]); s.fx('birds', (0, .7, 0), n=3, near=2.6, spread=.9, size=.14, colour='#5a5080'); s.fx('sparkle', (0, .05, 0), n=3, spread=1.0, rise=.03, colour='#ffe08a')
