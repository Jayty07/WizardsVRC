"""Death, Myth and Balance: the quiet room, the loud room and the even one (family Hall)."""
import math

import numpy as np

from fine import *
from hall_kit import *
from props import prop
from hall_elements import BOLT

TOMB = Wear(wood='#5a4668', dark='#2c2438', cloth='#6a3f92', cloth2='#8fe8b8', trim='#d8f0d8', metal='#b8a8d0', motif='moth', motif_size=.17, motif_color='#b08ae0', glow='#90ffc8', accent='#4ac890', leaf='#5a8a6a', stone='#8e86a4', paint='#efe8dc')
SAGA = Wear(wood='#8a4a3a', dark='#43243c', cloth='#c8385a', cloth2='#f0b43a', trim='#ffe6a8', metal='#ffc64a', motif='flame', motif_size=.17, motif_color='#ffb87a', glow='#ffc070', accent='#7a4ad8', leaf='#4aa870', stone='#c8b0a8', paint='#fff4e0')
EVEN = Wear(wood='#a07a4a', dark='#4a3f3a', cloth='#e8a83a', cloth2='#3a4f9a', trim='#fff2d0', metal='#f0c050', motif='sun', motif_size=.18, motif_color='#fff0b0', glow='#ffe8a0', accent='#3ab0a8', leaf='#8aa84a', stone='#d8c8a8', paint='#fff8e8')


@prop('Hall', solid=.9)
def CoffinCase(s):
    """A bookcase that used to be something else. The lid leans by; a skeleton hand puts a book back."""
    TOMB.on(s); s.paint('bone', 'plain', C('#f4ecd8')); O = [(-.24, 0), (.24, 0), (.46, 1.42), (.28, 2.05), (-.28, 2.05), (-.46, 1.42)]; layers(s, O, [(0, -.20), (0, .19), (.05, .20), (.055, -.14)], 'woody', (0, 0, 0), front='dplanky', crease=30); W = lambda y: (.24 + .22 * y / 1.42 if y < 1.42 else .46 - .18 * (y - 1.42) / .63) - .045
    for k, y in enumerate((.06, .50, .92, 1.34, 1.70)):
        w = W(y + .10); block(s, (0, y - .015, .02), (w * 2 + .02, .03, .34), 'woodx', .005)
        if k == 2:
            [ball(s, (x, y + .085, .04), (.078, .085, .085), 'bone', n=12, k=7) for x in (-.14,)]; [ball(s, (-.14 + q * .030, y + .090, .110), (.021, .024, .020), 'night', n=8, k=5) for q in (-1, 1)]; [s.box((-.14 + t, y + .035, .105 - abs(t) * .1), (.012, .020, .014), 'bone') for t in (-.028, 0, .028)]; candle(s, (-.14, y + .165, .03), .08, .020, colour='#a0ffc8'); bookrow(s, .0, w - .02, y, .16, .26, .36, 41)
        elif k < 4:
            bookrow(s, -w + .02, w - .02 - (.10 if k == 3 else 0), y, .16, .26, .34, 40 + k)
        else:
            bottle(s, (-.10, y, .06), 'round', .06, .18, 'glow'); bottle(s, (.08, y, .05), 'cone', .055, .20, 'gem'); s.fx('ghosts', (-.10, y + .20, .08), n=1, size=.13, spread=.02, rise=.4)
    j = s.joint('Hand', (.20, 1.36, -.06)); s.move(j, 6.5, 2.4, z=[-.06, .05, .09, .07, .02, -.06]); s.move(j, 3.0, None, near=1.8, z=[.04, .05, .03, .05], rz=[0, 12, 0, -12]); s.tube([(.20, 1.50, -.17), (.20, 1.50, .16)], .014, 'bone', n=6, bone=j); ball(s, (.20, 1.50, .17), (.036, .034, .020), 'bone', n=8, k=5, bone=j); [s.tube([(.20 + t, 1.52, .175), (.20 + t * 1.5, 1.57, .19), (.20 + t * 1.6, 1.58 - .01, .235)], .008, 'bone', n=4, bone=j) for t in (-.028, -.010, .010, .028)]; board(s, sized(star(1, .4, 4), .10), .02, 'silver', (0, 1.94, .205), bevel=.004); s.fx('halo', (0, 1.2, .3), size=1.5, alpha=.26, colour='#90ffc8'); s.fx('wisps', (0, .4, .25), n=2, spread=.3)


@prop('Hall', n=2, sit=[(0, .02, 0, .48)], solid=.85)
def BoneChair(s, i):
    """A chair made of what was left: ribs for a back, and a skull on top that chatters about the old days."""
    TOMB.on(s); s.paint('bone', 'plain', C('#f4ecd8')); s.paint('bseat', 'velvet', C(('#6a3f92', '#2f7a66')[i]), motif='moth', motif_size=.17, motif_color=('#b08ae0', '#90e0c0')[i])
    for x in (-1, 1):
        for z in (-1, 1):
            s.tube([(x * .20, .42, z * .19), (x * .205, .30, z * .20), (x * .21, .05, z * .22)], [.034, .020, .026], 'bone', n=8); [ball(s, (x * .21 + q * .018, .026, z * .22), (.028, .026, .030), 'bone', n=8, k=5) for q in (-1, 1)]; ball(s, (x * .20, .42, z * .19), .038, 'bone', n=8, k=5)
    [s.tube([(-.20, .20, z), (.20, .20, z)], [.016, .016], 'bone', n=6) for z in (-.205, .205)]; block(s, (0, .435, 0), (.48, .04, .46), 'darkx', .014); cushion(s, (0, .495, .01), (.46, .10, .44), 'bseat', power=3.4, pipe='pipe', button='silver'); j = s.joint('Back', (0, .46, -.20)); s.move(j, 4.6, None, tall=[1, 1.02, 1, .99], rx=[0, -1, 0, 1]); s.tube([(0, .45, -.203), (0, 1.12, -.290)], .016, 'bone', n=6, bone=j); [ball(s, (0, .47 + .072 * k, -.205 - .010 * k), (.036, .034, .036), 'bone', n=8, k=5, bone=j) for k in range(9)]
    for k in range(4):
        y = .62 + .125 * k; w = (.20, .235, .235, .19)[k]; [s.tube(bend([(0, y, -.225 - .013 * k), (q * w * .7, y + .05, -.25 - .013 * k), (q * w, y + .01, -.19 - .013 * k), (q * w * .72, y - .05, -.13 - .013 * k)], 6), [(0, .020), (.6, .017), (1, .012)], 'bone', n=6, crease=80, bone=j) for q in (-1, 1)]
    h = s.joint('Skull', (0, 1.10, -.29), 'Back'); s.look(h, 4.5, 60, 14); s.move(h, 5.2, None, ry=[0, 14, 0, -14])
    with s.at((0, 1.19, -.285), bone=h):
        ball(s, (0, 0, 0), (.095, .095, .105), 'bone', n=14, k=8); block(s, (0, -.075, .05), (.10, .07, .08), 'bone', .014); [ball(s, (q * .038, .0, .085), (.028, .031, .026), 'night', n=9, k=5) for q in (-1, 1)]; [ball(s, (q * .038, .0, .108), .010, 'glow', n=6, k=4) for q in (-1, 1)]; board(s, [(-.012, -.012), (.012, -.012), (0, .016)], .02, 'night', (0, -.040, .100), bevel=.001); m = s.joint('Jaw', (0, -.075, .01), 'Skull'); s.move(m, 1.1, .5, rx=[0, 16, 2, 13, 0]); s.rings([s.ring((0, y, .045), a, b, 10, power=3) for y, a, b in ((-.150, .034, .040), (-.135, .044, .050), (-.100, .044, .050))], 'bone', crease=60, bone=m); [s.box((t, -.104, .098), (.013, .020, .010), 'bone', bone=m) for t in (-.028, -.010, .010, .028)]
    s.fx('wisps', (0, 1.3, -.28), n=2, near=2.6, spread=.1); s.fx('ghosts', (0, .6, -.2), n=1, near=-3.0)


@prop('Hall', solid=.5)
def GhostLamp(s):
    """A lamp-post with a ghost for a flame: he's shy, and dims behind his hands."""
    TOMB.on(s); s.paint('ghost', 'glow', C('#a8ffd8'), hot=C('#ffffff'), cool=C('#5ac8a0'), glow=.7); boulder(s, (0, .06, 0), (.24, .12, .22), 'stone', 4); cane(s, [(0, .08, 0), (.05, .6, 0), (-.05, 1.1, .02), (.02, 1.42, 0)], [(0, .040), (1, .026)], 'darky', 9, 7); [s.tube([p, q], [.018, .004], 'darky', n=5) for p, q in (((.05, .62, 0), (.20, .76, .06)), ((-.045, 1.02, .02), (-.20, 1.16, -.03)))]; turned(s, [(.03, 1.40), (.12, 1.43), (.14, 1.46), (.12, 1.47)], 'silver', n=14); j = s.joint('Ghost', (0, 1.44, 0)); s.move(j, 3.4, None, tall=[1, 1.08, 1, .94], rz=[0, 5, 0, -5], ry=[0, 16, 0, -16]); n = 14; R = lambda y, r, f=0: [(math.sin(TAU * k / n) * (r + f * math.cos(TAU * k / n * 5)), y + f * .8 * math.sin(TAU * k / n * 5), math.cos(TAU * k / n) * (r + f * math.cos(TAU * k / n * 5))) for k in range(n)]; s.rings([R(1.46, .085, .022), R(1.56, .115, .010), R(1.70, .125), R(1.82, .105), R(1.90, .055), R(1.925, .01)], 'ghost', crease=80, bone=j); [ball(s, (q * .042, 1.79, .102), (.018, .026, .012), 'night', n=8, k=5, bone=j) for q in (-1, 1)]; ball(s, (0, 1.725, .118), (.014, .018, .010), 'night', n=7, k=4, bone=j)
    for q in (-1, 1):
        a = s.joint('Arm%d' % (q > 0), (q * .10, 1.70, .04), 'Ghost'); s.move(a, 3.4, None, rz=[0, q * 8, 0, q * -8]); s.move(a, 3.0, None, near=1.7, rx=[-34, -38, -33, -38], ry=[q * -26, q * -30, q * -26, q * -30]); s.tube([(q * .10, 1.70, .04), (q * .165, 1.68, .08), (q * .185, 1.70, .13)], [.032, .028, .020], 'ghost', n=7, bone=a)
    lit(s, (0, 1.72, 0), 2.0, alpha=.42, colour='#a0ffd8'); s.fx('wisps', (0, 1.6, 0), n=3, spread=.2, rise=.7); s.fx('halo', (0, .1, 0), size=.9, alpha=.2, colour='#90ffc8')


@prop('Hall', solid=.7)
def SkeletonCat(s):
    """A skeleton of a cat, who is as cross about dinner as he ever was."""
    TOMB.on(s); s.paint('bone', 'plain', C('#f4ecd8')); pillow(s, (0, .07, 0), (.60, .14, .52), 'cloth', power=2.6, pipe='pipe', n=16); b = s.joint('Body', (0, .13, -.06)); s.move(b, 4.0, None, rz=[0, 2, 0, -2], tall=[1, 1.02, 1, .99])
    with s.at((0, 0, 0), bone=b):
        SP = bend([(0, .14, -.16), (0, .25, -.14), (0, .36, -.05), (0, .44, .03), (0, .52, .09)], 11); s.tube(SP, .011, 'bone', n=5); [ball(s, p, .024, 'bone', n=7, k=5) for p in SP]; [s.tube(bend([(0, y, z), (q * .075, y - .01, z + .02), (q * .070, y - .075, z + .075), (q * .02, y - .095, z + .10)], 5), .010, 'bone', n=5) for q in (-1, 1) for y, z in ((.30, -.09), (.345, -.055), (.39, -.015), (.43, .02))]; [s.tube([(q * .045, .41, .05), (q * .06, .27, .12), (q * .055, .14, .12)], [.014, .011, .012], 'bone', n=6) for q in (-1, 1)]; [ball(s, (q * .055, .143, .145), (.026, .016, .036), 'bone', n=8, k=4) for q in (-1, 1)]; [s.tube([(q * .04, .20, -.14), (q * .11, .24, .0), (q * .10, .15, -.09), (q * .10, .143, .03)], [.016, .016, .012, .012], 'bone', n=6) for q in (-1, 1)]
    t = s.joint('Tail', (0, .16, -.18), 'Body'); wag(s, t, 'rz', 26, 2.0); TP = bend([(0, .17, -.15), (0, .20, -.30), (.03, .33, -.34), (.09, .44, -.33), (.16, .46, -.32)], 13); s.tube(TP, .008, 'bone', n=5, bone=t); [ball(s, p, .018 - .0008 * k, 'bone', n=6, k=4, bone=t) for k, p in enumerate(TP)]; h = s.joint('Head', (0, .50, .08), 'Body'); s.look(h, 5.0, 65, 20); s.move(h, 5.0, None, rz=[0, 9, 0, -6])
    with s.at((0, .565, .12), bone=h):
        ball(s, (0, 0, 0), (.085, .075, .085), 'bone', n=13, k=8); ball(s, (0, -.035, .070), (.042, .030, .036), 'bone', n=9, k=6); [ball(s, (q * .036, .008, .068), (.026, .028, .022), 'night', n=9, k=5) for q in (-1, 1)]; [ball(s, (q * .036, .008, .089), (.007, .016, .006), 'glow', n=6, k=4) for q in (-1, 1)]; [s.tube([(q * .045, .045, .0), (q * .062, .115, -.005)], [.032, .003], 'bone', n=5, flat=(1, .5)) for q in (-1, 1)]; ball(s, (0, -.022, .106), .008, 'night', n=5, k=3); m = s.joint('Jaw', (0, -.05, .03), 'Head'); s.move(m, 6., .8, rx=[0, 24, 26, 4, 0]); s.move(m, 2.2, .7, near=2.0, rx=[0, 26, 28, 4, 0]); s.tube([(0, -.055, .03), (0, -.070, .092)], [.026, .016], 'bone', n=6, bone=m, flat=(1, .5))
    s.ringtube((0, .495, .075), .040, .010, 'cloth2', n=12, k=5, rot=(80, 0, 0), crease=80, bone=b); ball(s, (0, .479, .112), .016, 'gold', n=7, k=5, bone=b); s.fx('hearts', (0, .75, .1), n=1, near=1.8, colour='#a0ffc8')


@prop('Hall', ground=None, fix='ceiling')
def BatPerch(s):
    """A rail of bats, asleep, but for the one who's opened an eye."""
    TOMB.on(s); fur(s, 'batf', '#5a4a78', freq=22.); s.paint('batw', 'plain', C('#3a2e52')); [turned(s, [(.03, -.05), (.07, -.02), (.075, 0)], 'silver', (x, 0, 0), n=10) for x in (-.55, .55)]; [chain(s, (x, -.03, 0), (x, -.42, 0), 'silver', .007, .05) for x in (-.55, .55)]; cane(s, [(-.72, -.42, 0), (-.2, -.45, .01), (.3, -.43, -.01), (.74, -.46, 0)], [(0, .020), (.5, .026), (1, .014)], 'darkx', 7, 7)
    for k in range(5):
        x = (k - 2) * .27; k_ = (1.0, .85, 1.1, .9, 1.0)[k]; y = -.44; j = s.joint('Bat%d' % k, (x, y, 0)); s.move(j, 3.6 + .5 * k, None, k * 1.1, rz=[0, 7, 0, -7], rx=[3, 0, -3, 0])
        with s.at((x, y, 0), (0, (-20, 30, 0, -34, 16)[k], 0), k_, bone=j):
            [s.tube([(q * .022, .025, .0), (q * .022, -.05, .0)], .008, 'batw', n=5) for q in (-1, 1)]; ball(s, (0, -.115, 0), (.052, .080, .048), 'batf', n=10, k=6); ball(s, (0, -.215, .010), (.048, .044, .046), 'batf', n=10, k=6); [s.tube([(q * .024, -.235, .0), (q * .040, -.290, .0)], [.020, .003], 'batf', n=5, flat=(1, .5)) for q in (-1, 1)]; ball(s, (0, -.212, .052), .008, 'nose', n=6, k=4)
            for u, q in enumerate((-1, 1)):
                w = s.joint('Wing%d_%d' % (k, u), (q * .02, -.05, .02), 'Bat%d' % k); s.move(w, 5.2 + k, 1.0, k, rz=[0, q * 13, q * 3, q * 10, 0]); s.mesh([(q * .004, -.070, .034), (q * .072, -.075, .030), (q * .062, -.165, .040), (q * .004, -.190, .042)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'batw', orient=False, bone=w)
            k == 2 and ball(s, (.018, -.222, .050), .010, 'glow', n=6, k=4)
    s.fx('zzz', (-.5, -.6, .05), n=2, size=.08); s.fx('moths', (0, -.8, 0), n=2, spread=.7, colour='#c8b0f0')


@prop('Hall', n=2, sit=[(0, .04, 0, .49)], solid=.9)
def DragonChair(s, i):
    """A throne with a dragon wound round the back of it, whose chin comes down on your shoulder."""
    SAGA.on(s); c = ('#3aa06a', '#c8483a')[i]; s.paint('scl', 'scales', C(c)); s.paint('bel', 'velvet', C('#ffe0a0'), motif='bands', motif_size=.06, motif_color='#e8b85a', motif_w=.35); s.paint('wingm', 'leaf', dk(c, .7), color2=C('#f0b43a')); s.paint('dseat', 'velvet', C(('#c8385a', '#5a3ab0')[i]), motif='flame', motif_size=.17, motif_color=('#ff9a7a', '#a88af0')[i]); couch(s, .98, .84, .49, 1.24, loop([(-.40, .30), (0, .28), (.40, .30), (.42, .80), (.34, 1.14), (0, 1.26), (-.34, 1.14), (-.42, .80)], 3), 1, 'scroll', 'dseat', 'cloth2', 'darkt', 'gold', 'claw', -7, None, 'gold', .70, .14)
    P = bend([(-.46, .06, .16), (-.55, .14, -.24), (-.10, .24, -.56), (.44, .42, -.50), (.50, .84, -.46), (.10, 1.12, -.60), (-.34, 1.26, -.52), (-.40, 1.42, -.30)], 34); s.tube(P, [(0, .010), (.15, .050), (.5, .088), (.8, .076), (1, .062)], 'scl', n=11, crease=80); [(lambda p, d: blade(s, p, p + d * .15 + [0, .06, 0], .09, 'cloth2', .05, n=2))(np.array(P[k]), (lambda q: q / np.linalg.norm(q))(np.array([P[k][0], .25, P[k][2] + .10]))) for k in range(8, 32, 3)]; h = s.joint('Head', P[-1]); s.look(h, 4.0, 46, 20); s.move(h, 5.0, None, rx=[0, 6, 1, 8], ry=[0, 10, 0, -10]); e = np.array(P[-1])
    with s.at(e + [0, .02, .03], (14, 10, 0), bone=h):
        ball(s, (0, .01, .02), (.095, .085, .11), 'scl', n=13, k=8); s.tube([(0, 0, .06), (0, -.012, .17), (0, -.010, .235)], [.070, .052, .050], 'scl', n=10, crease=80, flat=(1.1, .75)); s.tube([(0, -.045, .05), (0, -.060, .21)], [.046, .034], 'bel', n=8, flat=(1.1, .5)); [ball(s, (q * .030, .020, .225), .018, 'scl', n=7, k=4) for q in (-1, 1)]; eyes(s, (0, .055, .085), .13, .030, '#ffd040', 'scl', parent='Head', every=4.3); [s.tube(bend([(q * .05, .07, -.02), (q * .09, .15, -.08), (q * .08, .22, -.17)], 4), [(0, .024), (1, .004)], 'gold', n=6) for q in (-1, 1)]; [blade(s, (q * .05, .02, -.02), (q * .20, .06, -.12), .09, 'wingm', .1, n=2) for q in (-1, 1)]; [s.tube([(q * .034, -.030, .20), (q * .036, -.058, .205)], [.008, .001], 'wax', n=4) for q in (-1, 1)]; s.fx('smoke', (0, .03, .29), n=2, rise=.35, size=.10, spread=.02)
    for k, q in enumerate((-1, 1)):
        o = np.array([(-.14, 1.20, -.575), (.38, .96, -.51)][k]); w = s.joint('Wing%d' % k, o); s.move(w, 5.6, 1.4, rz=[0, q * -14, q * 6, q * -10, 0], ry=[0, q * 10, 0, q * 8, 0]); T = [o + np.array(t) for t in ((q * .22, .34, -.06), (q * .42, .26, -.10), (q * .46, .02, -.10), (q * .34, -.16, -.06))]; [s.tube([o, t], [.020, .006], 'scl', n=5, bone=w) for t in T]; V = [o] + T; s.mesh(np.array(V), [(0, 1, 2), (0, 2, 3), (0, 3, 4), (2, 1, 0), (3, 2, 0), (4, 3, 0)], 'wingm', orient=False, bone=w);
    s.fx('sparks', (-.35, 1.45, .05), n=3, near=2.4, spread=.1); s.fx('halo', (0, 1.2, .1), size=1.1, alpha=.16)


@prop('Hall', solid=.8)
def RockingUnicorn(s):
    """A rocking horse that's told everybody it's a unicorn, and has a horn to prove it."""
    SAGA.on(s); fur(s, 'coatu', '#fff6fa', freq=10.); s.paint('maneu', 'leaf', C('#ff7ac0'), color2=C('#8a7aff'), veins=False); s.paint('horn', 'gilt', C('#ffd860')); j = s.joint('Rock', (0, .0, 0)); s.move(j, 2.6, None, rx=[0, 5, 0, -5], z=[0, .06, 0, -.06])
    with s.at((0, 0, 0), bone=j):
        for q in (-1, 1):
            s.tube([(q * .20, .028 + .9 * (1 - math.cos(a)), math.sin(a) * .9) for a in np.linspace(-.68, .68, 13)], .030, 'woodz', n=8, crease=70); [s.tube([(q * .15, .52, z), (q * .18, .30, z * 1.35), (q * .20, .034 + .9 * (1 - math.cos(math.asin(z * 1.6 / .9))) + .03, z * 1.6)], [.066, .042, .038], 'coatu', n=8, crease=80) for z in (-.22, .24)]; [ball(s, (q * .20, .034 + .9 * (1 - math.cos(math.asin(z * 1.6 / .9))) + .045, z * 1.6), (.046, .04, .05), 'horn', n=8, k=5) for z in (-.22, .24)]
        [s.tube([(-.20, .034 + .9 * (1 - math.cos(a)), math.sin(a) * .9), (.20, .034 + .9 * (1 - math.cos(a)), math.sin(a) * .9)], .020, 'darkx', n=6) for a in (-.5, .5)]; ball(s, (0, .60, 0), (.19, .18, .36), 'coatu', n=16, k=9); s.tube(bend([(0, .64, .22), (0, .84, .36), (0, 1.02, .40)], 5), [(0, .135), (1, .085)], 'coatu', n=11, crease=80); pillow(s, (0, .775, -.03), (.36, .07, .34), 'cloth', power=3.0, pipe='pipe', n=14); s.ringtube((0, .60, .02), .188, .018, 'accent', n=18, k=4, crease=80); [s.tube([(q * .17, .72, .0), (q * .215, .46, .03)], .010, 'leather', n=5) for q in (-1, 1)]; [s.ringtube((q * .22, .42, .03), .040, .010, 'horn', n=10, k=4, rot=(0, 90, 0), crease=80) for q in (-1, 1)]; [blade(s, (0, 1.06 - .075 * k, .345 - .024 * k), (.07 * (-1) ** k, .98 - .08 * k, .18 - .03 * k), .13, 'maneu', .15, n=3) for k in range(6)]
        t = s.joint('Tail', (0, .66, -.34), 'Rock'); wag(s, t, 'ry', 16, 2.0); [blade(s, (x * .02, .63, -.30), (x * .07, .34 + .04 * abs(x), -.58), .13, 'maneu', .30, t, n=4) for x in (-1, 0, 1)]
    h = s.joint('Head', (0, 1.02, .40), 'Rock'); s.look(h, 4.0, 30, 10); s.move(h, 5.2, .9, rx=[0, -10, 6, -4, 0])
    with s.at((0, 1.06, .42), bone=h):
        ball(s, (0, .02, 0), (.092, .098, .11), 'coatu', n=13, k=8); s.tube([(0, .0, .04), (0, -.07, .15), (0, -.10, .20)], [.080, .058, .054], 'coatu', n=10, crease=80); ball(s, (0, -.108, .218), (.050, .042, .036), 'coatu', n=9, k=5); [ball(s, (q * .022, -.095, .250), .008, 'nose', n=5, k=3) for q in (-1, 1)]; eyes(s, (0, .035, .055), .155, .026, '#7a4ad8', 'coatu', parent='Head', every=3.8, tilt=46); s.tube([(0, .09, .06), (0, .19, .11), (0, .30, .165)], [.026, .016, .003], 'horn', n=6, crease=30); [s.tube([(q * .05, .09, -.02), (q * .07, .17, -.03)], [.026, .004], 'coatu', n=6, flat=(1, .5)) for q in (-1, 1)]; blade(s, (0, .115, .02), (.03, .04, .115), .08, 'maneu', .15, n=3)
    s.fx('sparkle', (0, 1.40, .58), 'Head', n=4, spread=.10, rise=.10, colour='#ffe0ff'); s.fx('stars', (0, .8, -.4), n=3, near=2.6, spread=.2, colour='#ffb0f0')


@prop('Hall', solid=.6)
def PhoenixLamp(s):
    """A phoenix on a branch of bronze. Every so often she goes up in flames, and is all the better for it."""
    SAGA.on(s); s.paint('beak', 'gilt', C('#ffd070')); s.paint('fire_', 'glow', C('#ff8a30'), hot=C('#fff0a0'), cool=C('#e0402a'), glow=.55); s.paint('firel', 'leaf', C('#ff5a2a'), color2=C('#ffe060'), veins=False); turned(s, [(.25, 0), (.26, .03), (.16, .07), (.06, .10)], 'copper', n=16); cane(s, [(0, .08, 0), (.05, .55, 0), (-.03, 1.0, .02), (.02, 1.26, 0)], [(0, .045), (1, .030)], 'copper', 9, 8); cane(s, [(-.24, 1.30, .02), (.0, 1.26, 0), (.26, 1.33, -.02)], [(0, .012), (.5, .032), (1, .010)], 'copper', 6, 7); [blade(s, p, q, .10, 'leaf', .2) for p, q in (((-.22, 1.30, .02), (-.36, 1.40, .06)), ((.24, 1.33, -.02), (.40, 1.42, .02)), ((.05, .56, 0), (.20, .66, .06)))]; bird(s, (0, 1.285, 0), .125, 'fire_', belly='fire_', quill='firel', name='Phoenix', crest='firel', iris='#ffffff', tail=.6); t = s.joint('Train', (0, 1.38, -.08), 'Phoenix'); s.move(t, 3.0, None, rz=[0, 5, 0, -5], rx=[0, 3, 0, -3]); [blade(s, (x * .02, 1.40, -.08), (x * .14, .66 + .10 * abs(x), -.36 - .05 * (2 - abs(x))), .13, 'firel', .18, t, n=5) for x in (-2, -1, 0, 1, 2)]
    for k, q in enumerate((-1, 1)):
        w = s.joint('Spread%d' % k, (q * .07, 1.47, -.02), 'Phoenix'); s.move(w, 6.0, 1.8, rz=[0, q * 20, q * -8, q * 16, 0]); [blade(s, (q * .06, 1.47, -.02), (q * (.52 - .055 * m), 1.78 - .13 * m, -.10 - .02 * m), .15, 'firel', .10, w, n=4) for m in range(5)]
    lit(s, (0, 1.6, 0), 2.2, alpha=.44); s.fx('flame', (0, 1.72, -.05), size=.40); s.fx('sparks', (0, 1.6, 0), n=7, spread=.3, rise=.8); s.fx('feathers', (0, 1.4, -.1), n=2, spread=.3, colour='#ff8a40')


@prop('Hall', solid=.7)
def MaskTotem(s):
    """Three masks one on top of another: the bottom one snores, the middle one gossips, the top one keeps watch."""
    SAGA.on(s); [s.paint('tm%d' % k, 'glaze', C(c)) for k, c in enumerate(('#3a9a8a', '#d8503a', '#e8b03a'))]; turned(s, [(.24, 0), (.25, .03), (.20, .06)], 'stone', n=16)
    for k, (y, r) in enumerate(((.33, .28), (.84, .26), (1.31, .24))):
        m = 'tm%d' % k; j = s.joint('M%d' % k, (0, y - r, 0)); s.move(j, 5.0 + k, 1.5, k, ry=[0, 14, -12, 6, 0], tall=[1, 1.03, .98, 1.01, 1])
        with s.at((0, y, 0), bone=j):
            s.rings([s.ring((0, q * r, 0), a * r, b * r, 14, power=2.8) for q, a, b in ((-1.03, .74, .62), (-.86, .88, .74), (.20, .96, .82), (.80, .90, .76), (.98, .72, .60))], m, crease=50); [layers(s, sized(oval(1, 1, 14), .26 * r, (.12 if k == 0 else .20) * r), [(0, -.02), (0, .010)], 'paint', (q * .38 * r, .30 * r, .80 * r), crease=50) for q in (-1, 1)]; [ball(s, (q * .38 * r, .30 * r, .84 * r), (.10 * r, (.05 if k == 0 else .12) * r, .05 * r), 'ink', n=7, k=4) for q in (-1, 1)]; s.tube([(-.62 * r, .58 * r, .72 * r), (0, .48 * r, .86 * r), (.62 * r, .58 * r, .72 * r)], .075 * r, 'darkx' if k != 2 else 'red', n=6); s.tube([(0, .42 * r, .80 * r), (0, -.08 * r, .98 * r), (0, -.18 * r, .84 * r)], [.07 * r, .15 * r, .08 * r], m, n=7, crease=70)
            u = s.joint('Jaw%d' % k, (0, -.45 * r, .3 * r), 'M%d' % k); s.move(u, (3.6, 1.0, 6.0)[k], (2.4, .5, .8)[k], rx=[0, 9, 2, 8, 0]); block(s, (0, -.55 * r, .79 * r), (.86 * r, .26 * r, .12 * r), 'night', .02 * r); [s.box((x * r, -.46 * r, .86 * r), (.14 * r, .09 * r, .03 * r), 'wax') for x in (-.30, -.10, .10, .30)]; [s.box((x * r, -.64 * r, .87 * r), (.14 * r, .08 * r, .03 * r), 'wax', bone=u) for x in (-.20, 0, .20)]; block(s, (0, -.72 * r, .82 * r), (.70 * r, .10 * r, .14 * r), m, .02 * r, bone=u)
            [(s.tube([(q * .90 * r, .1 * r, 0), (q * (1.25 + .15 * (k == 1)) * r, (.35 - .3 * (k == 0)) * r, -.05)], [.13 * r, .05 * r], m, n=7), ball(s, (q * (1.27 + .15 * (k == 1)) * r, (.36 - .3 * (k == 0)) * r, -.05), .07 * r, 'gold', n=7, k=5)) for q in (-1, 1)]
    [blade(s, (x * .04, 1.53, 0), (x * .13, 1.85 - .05 * abs(x), -.05), .12, ('petal', 'leaf')[abs(x) % 2], .06, 'M2', n=3) for x in (-2, -1, 0, 1, 2)]; s.fx('zzz', (.2, .5, .25), n=2, size=.09); s.fx('letters', (0, .9, .3), n=3, spread=.1, near=3.0); s.fx('halo', (0, 1.4, .3), size=.9, alpha=.22)


@prop('Hall', sit=[(0, .02, 0, .49)], solid=.88)
def SunChair(s):
    """The sun's chair. Its rays turn, slowly, clockwise."""
    EVEN.on(s); s.paint('face', 'gilt', C('#ffd45a')); frame(s, .54, .52, .47, 'claw', 'woodt', 'woodx', 'gold', 'cloth', cush=.09); [s.tube([(q * .20, .44, -.23), (q * .16, .74, -.27), (q * .12, .90, -.29)], .024, 'gold', n=7) for q in (-1, 1)]; j = s.joint('Rays', (0, 1.0, -.30), None, (-8, 0, 0)); s.move(j, 20., None, rz=lambda u: -360 * u)
    with s.at((0, 1.0, -.30), (-8, 0, 0)):
        for k in range(12):
            a = TAU * k / 12; L = .43 if k % 2 == 0 else .36; s.tube([(math.sin(a) * .20, math.cos(a) * .20, 0), (math.sin(a + (.06 if k % 2 else 0)) * L * .72, math.cos(a + (.06 if k % 2 else 0)) * L * .72, 0), (math.sin(a) * L, math.cos(a) * L, 0)], [.050, .034 if k % 2 == 0 else .028, .004], 'face' if k % 2 == 0 else 'cloth2', n=6, flat=(1, .5), crease=60, bone=j)
        layers(s, oval(.255, .255, 24), [(.02, -.040), (0, -.015), (0, .030), (.02, .045)], 'cloth', crown=.030, crease=70); s.ringtube((0, 0, .02), .255, .018, 'face', n=26, k=5, crease=80); [s.tube(bend([(q * .045, .055, .072), (q * .09, .035, .070), (q * .135, .060, .060)], 4), .010, 'darkx', n=5) for q in (-1, 1)]; s.tube(bend([(-.09, -.06, .070), (0, -.105, .074), (.09, -.06, .070)], 5), .011, 'darkx', n=5)
    s.fx('halo', (0, 1.0, -.15), size=1.3, alpha=.30); s.fx('glints', (0, 1.0, -.1), n=3, spread=.4)


@prop('Hall', sit=[(0, .02, 0, .49)], solid=.88)
def MoonChair(s):
    """The moon's chair, for sitting opposite the sun's. A star swings from its horn."""
    EVEN.on(s); s.paint('mooc', 'velvet', C('#3a4f9a'), motif='star', motif_size=.13, motif_color='#c8d8ff'); s.paint('moog', 'glaze', C('#e4ecff')); frame(s, .54, .52, .47, 'claw', 'darkt', 'darkx', 'silver', 'mooc', cush=.09)
    with s.at((0, .98, -.28), (-8, 0, 0)):
        O = [(x * .40 + .06, y * .44) for x, y in MOON]; layers(s, O, [(.016, -.035), (0, -.012), (0, .020), (.016, .036)], 'moog', crown=.018, crease=60); s.tube([(-.05, -.42, 0), (-.05, -.56, .03)], .030, 'silver', n=7); layers(s, sized(oval(1, 1, 18), .20, .22, (.10, -.06)), [(.01, -.024), (0, 0), (.01, .024)], 'mooc', crown=.022, crease=70); s.tube(bend([(-.19, .07, .040), (-.15, .05, .045), (-.115, .075, .042)], 4), .009, 'darkx', n=5); j = s.joint('Star', (.29, .33, 0)); s.move(j, 2.6, None, rz=[0, 14, 0, -14]); s.tube([(.29, .33, 0), (.30, .19, 0)], .004, 'silver', n=4, bone=j); layers(s, sized(star(1, .46), .065), [(.006, -.014), (0, 0), (.006, .014)], 'glow', (.30, .135, 0), crown=.010, crease=40, bone=j); s.fx('halo', (.30, .135, 0), 'Star', size=.5, alpha=.4)
    [s.tube([(q * .20, .44, -.23), (q * .13, .62, -.255), (-.05 + q * .10, .80, -.265)], .021, 'silver', n=7) for q in (-1, 1)]; s.fx('moons', (0, 1.0, -.25), n=2, spread=.45, size=.07); s.fx('zzz', (-.3, 1.2, -.2), n=1, near=-2.2, size=.08)


@prop('Hall', solid=.6)
def ScaleLamp(s):
    """A pair of scales with a light in each pan, neither of them willing to be the heavier."""
    EVEN.on(s); s.paint('dayg', 'glow', C('#ffd060'), hot=C('#fff8d0')); s.paint('nightg', 'glow', C('#8ab0ff'), hot=C('#f0f6ff'), cool=C('#4a5ad8')); turned(s, [(.25, 0), (.26, .03), (.16, .06), (.06, .10), (.035, .16)], 'gold', n=18); s.tube([(0, .12, 0), (0, 1.52, 0)], .022, 'gold', n=8); ball(s, (0, .80, 0), .045, 'gold', n=10, k=6); turned(s, [(.03, 1.48), (.05, 1.53), (.02, 1.60), (.0, 1.70)], 'gold', n=10); j = s.joint('Beam', (0, 1.50, 0)); s.move(j, 5.0, None, rz=[0, 9, 0, -9]); s.tube([(-.46, 1.50, 0), (-.2, 1.535, 0), (0, 1.52, 0), (.2, 1.535, 0), (.46, 1.50, 0)], [.012, .018, .024, .018, .012], 'gold', n=7, bone=j)
    for k, q in enumerate((-1, 1)):
        p = s.joint('Pan%d' % k, (q * .45, 1.50, 0), 'Beam'); s.move(p, 5.0, None, rz=[0, -9, 0, 9]); [s.tube([(q * .45, 1.50, 0), (q * .45 + math.sin(a) * .155, 1.10, math.cos(a) * .155)], .005, 'gold', n=4, bone=p) for a in np.linspace(0, TAU, 4)[:-1]]; ball(s, (q * .45, 1.50, 0), .020, 'gold', n=7, k=5, bone=p)
        with s.at((q * .45, 1.0, 0), bone=p):
            turned(s, [(.03, 0), (.10, .02), (.165, .09), (.175, .105), (.150, .100), (.09, .045), (0, .035)], 'gold', n=18)
            if q < 0:
                ball(s, (0, .125, 0), .092, 'dayg', n=13, k=8); [s.tube([(math.sin(a) * .085, .125 + math.cos(a) * .085, 0), (math.sin(a) * .145, .125 + math.cos(a) * .145, 0)], [.018, .003], 'dayg', n=5) for a in np.linspace(-1.9, 1.9, 7)]
            else:
                layers(s, sized(MOON, .115), [(.008, -.030), (0, 0), (.008, .030)], 'nightg', (.01, .150, 0), crown=.018, sink=-.018, crease=50)
        s.fx('halo', (q * .45, 1.14, 0), 'Pan%d' % k, size=1.3, alpha=.42, colour=('#ffd880', '#a0c0ff')[k])
    s.fx('sparkle', (0, 1.55, 0), n=2, spread=.4, rise=.1)


@prop('Hall', solid=.85)
def SandTable(s):
    """A table on an hourglass. When the last grain's gone, it all goes back up."""
    EVEN.on(s); s.paint('sandg', 'velvet', C('#ffe0a0')); h = .74; table(s, .58, h, base=None, rim='darkt'); [s.rings([s.ring((0, y, 0), q, q, 20) for y, q in ((b, .33), (b + .02, .35), (b + .05, .34))], 'woodt', crease=50) for b in (0, h - .095)]; [s.tube([(math.sin(a) * .29, .04, math.cos(a) * .29), (math.sin(a) * .29, h - .06, math.cos(a) * .29)], .022, 'gold', n=7) for a in np.linspace(0, TAU, 5)[:-1] + .4]; [ball(s, (math.sin(a) * .29, h * .47, math.cos(a) * .29), .034, 'gold', n=8, k=5) for a in np.linspace(0, TAU, 5)[:-1] + .4]; turned(s, [(.20, .04), (.235, .10), (.19, .22), (.05, .335), (.05, .355), (.19, .46), (.235, .58), (.20, .65)], 'glass', n=20); s.belt((0, .345, 0), .052, .052, .03, .010, 'gold', n=12); s.decal(lambda T, names: T.rgb.__setitem__((T.mat == names.index('glass')) & (T.P[:, 1] < h - .1) & ((T.P[:, 1] < .15) | ((T.P[:, 1] > .42) & (T.P[:, 1] < .52))), C('#f4cf80'))); s.fx('drips', (0, .33, .06), n=4, spread=.01, rise=.16, size=.02, colour='#ffe0a0'); s.fx('dust', (0, .30, .1), n=6, spread=.2, colour='#ffe8b0'); books(s, (.22, h, -.10), 2, 6, .17, .22); j = s.joint('Little', (-.20, h + .105, .12)); s.move(j, 9.0, 1.0, rz=[0, 90, 180]); [s.tube([(-.20, h - .002, .12 + q * .082), (-.20, h + .105, .12 + q * .076)], [.014, .008], 'darkx', n=6) for q in (-1, 1)]; s.tube([(-.20, h + .105, .038), (-.20, h + .105, .202)], .006, 'gold', n=6); [turned(s, [(.052, y - .010), (.056, y), (.052, y + .010)], 'gold', (-.20, h, .12), n=12, bone=j) for y in (.012, .198)]; turned(s, [(.042, .02), (.046, .055), (.010, .100), (.010, .110), (.046, .155), (.042, .19)], 'glass', (-.20, h, .12), n=12, bone=j); [s.tube([(-.20 + math.sin(a) * .046, h + .01, .12 + math.cos(a) * .046), (-.20 + math.sin(a) * .046, h + .20, .12 + math.cos(a) * .046)], .005, 'gold', n=4, bone=j) for a in (0, 2.1, 4.2)]; s.fx('sparkle', (0, h + .1, 0), n=2, spread=.4, rise=.06)


@prop('Hall', solid=.7)
def SandGarden(s):
    """A tray of raked sand; the rake minds its own business."""
    EVEN.on(s); s.paint('sandr', 'velvet', C('#f4e4c0')); w, d = 1.40, .96; block(s, (0, .10, 0), (w, .14, d), 'darkx', .014); [block(s, (0, .17, z * (d / 2 - .03)), (w, .10, .06), 'woodx', .010) for z in (-1, 1)]; [block(s, (x * (w / 2 - .03), .17, 0), (.06, .10, d - .06), 'woodz', .010) for x in (-1, 1)]; [block(s, (x * w * .42, .02, z * d * .38), (.10, .04, .10), 'darkx', .008) for x in (-1, 1) for z in (-1, 1)]; s.mesh([(-w / 2 + .05, .176, d / 2 - .05), (w / 2 - .05, .176, d / 2 - .05), (w / 2 - .05, .176, -d / 2 + .05), (-w / 2 + .05, .176, -d / 2 + .05)], [(0, 1, 2, 3)], 'sandr', orient=False); R = ((-.30, .10, .15), (.28, -.12, .12), (.05, .20, .07))
    painted(s, 'sandr', lambda x, z, T: (np.tile(C('#f4e4c0'), (len(x), 1)), (lambda q: np.where(q < 9, .22 * np.sin(q * 130), .22 * np.sin(z * 130)))(np.min([np.where(np.hypot(x - a, z - b) < c * 2.1, np.hypot(x - a, z - b), 9.9) for a, b, c in R], axis=0)))); [boulder(s, (a, .185, b), (c, c * .8, c * .85), 'rock', k, 10, 6) for k, (a, b, c) in enumerate(R)]; [ball(s, (a - c * .4, .19 + c * .55, b + c * .2), (c * .5, c * .22, c * .45), 'leafy', n=9, k=5) for a, b, c in R[:2]]; pot(s, 'bowl', .10, .10, 'pot', (.50, .172, .28), 12); cane(s, [(.50, .26, .28), (.53, .34, .27), (.47, .42, .29), (.52, .50, .28)], [(0, .020), (1, .010)], 'darkt', 6, 6); [ball(s, p, (q, q * .55, q), 'leafy', n=9, k=5) for p, q in (((.52, .52, .28), .085), ((.44, .44, .30), .06), ((.60, .42, .26), .055))]; s.tube([(.474, .41, .286), (.54, .43, .27), (.60, .42, .26)], .008, 'darkx', n=5)
    j = s.joint('Rake', (0, .19, -.28)); s.move(j, 7.0, None, x=[-.30, -.10, .12, .34, .14, -.10], rz=[-6, -6, -6, 6, 6, 6]); s.box((0, .195, -.28), (.030, .022, .20), 'palez', bone=j); [s.tube([(0, .195, -.36 + .04 * k), (0, .172, -.36 + .04 * k)], .006, 'palex', n=4, bone=j) for k in range(5)]; s.tube([(0, .20, -.28), (.10, .42, -.28), (.17, .58, -.28)], .010, 'palex', n=6, bone=j); s.fx('dust', (0, .2, -.28), 'Rake', n=5, spread=.10, rise=.04, colour='#fff0d0'); s.fx('petals', (.5, .6, .28), n=2, spread=.2, rise=.4)
