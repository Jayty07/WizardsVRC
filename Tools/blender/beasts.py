"""Animal heads, coats, tails and builds for the people (people.py): one row a kind, so a new animal is a new row.

BEASTS: muzzle (len long, w x h at its root, tw x th at its tip, drop = how far it falls), ears, teeth, horns, markings, tail.
FRAMES: the silhouette. leg / trunk stretch those lengths; chest / hips / deep widen; head sizes the head; neck lifts it, fwd pushes it
forward, hunch rolls the shoulders over. Applied to the finished figure, clothes and all, so an outfit fits whoever wears it.
"""
import math

import numpy as np

from psxkit.paint import C, mix, noise, ss
from psxkit.sculpt import bend, curve, euler, lerp, vec

#            leg   trunk chest hips  deep  head  neck  fwd   hunch arms
FRAMES = {
    'Human': (1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 0.0, 0.0, 0.0),
    'Wolf': (1.06, 1.0, 1.12, 0.86, 1.0, 1.02, 0.02, 0.05, 0.05), 'Coyote': (1.04, 0.96, 0.98, 0.84, 0.9, 1.0, 0.03, 0.05, 0.06), 'Fox': (1.08, 0.94, 0.92, 0.90, 0.9, 1.04, 0.02, 0.03, 0.0),
    'Dog': (0.94, 1.0, 1.04, 0.98, 1.0, 1.06, 0.0, 0.03, 0.04), 'Hound': (1.12, 0.98, 1.14, 0.80, 0.95, 0.96, 0.05, 0.02, 0.0), 'Cat': (1.06, 0.92, 0.90, 0.92, 0.88, 1.10, 0.0, 0.0, 0.0),
    'Caracal': (1.14, 0.94, 0.90, 0.88, 0.86, 1.04, 0.05, 0.0, 0.0), 'Tiger': (0.92, 1.08, 1.22, 0.92, 1.12, 1.04, 0.0, 0.05, 0.05), 'Lioness': (1.05, 1.02, 1.12, 0.92, 1.0, 1.05, 0.03, 0.02, 0.0),
    'Bear': (0.70, 1.20, 1.26, 1.24, 1.26, 1.10, -0.03, 0.06, 0.07), 'Badger': (0.76, 1.04, 1.16, 1.16, 1.12, 1.06, -0.02, 0.05, 0.05), 'Raccoon': (0.86, 0.96, 0.94, 1.12, 1.05, 1.12, 0.0, 0.03, 0.03),
    'Otter': (0.72, 1.24, 0.90, 1.04, 1.0, 1.06, 0.02, 0.02, 0.0), 'Weasel': (0.78, 1.28, 0.84, 0.86, 0.86, 1.02, 0.08, 0.02, 0.0), 'Beaver': (0.68, 1.02, 1.04, 1.32, 1.24, 1.14, -0.02, 0.03, 0.0),
    'Squirrel': (0.82, 0.90, 0.88, 1.10, 1.0, 1.16, 0.0, 0.02, 0.0), 'Mouse': (0.82, 0.86, 0.84, 1.06, 1.0, 1.16, 0.0, 0.02, 0.0), 'Rabbit': (1.0, 0.92, 0.88, 1.10, 0.98, 1.08, 0.0, 0.03, 0.0),
    'Hedgehog': (0.62, 1.02, 1.04, 1.22, 1.22, 1.10, -0.04, 0.05, 0.04), 'Mole': (0.66, 1.08, 1.14, 1.10, 1.12, 1.10, -0.06, 0.09, 0.10), 'Bat': (0.92, 0.94, 1.0, 0.82, 0.9, 1.10, 0.0, 0.06, 0.08),
    'Stag': (1.16, 1.04, 1.12, 0.84, 0.95, 0.98, 0.10, 0.02, 0.0), 'Doe': (1.14, 1.0, 0.88, 0.94, 0.9, 1.02, 0.10, 0.02, 0.0), 'Goat': (0.96, 0.96, 0.96, 0.98, 1.0, 1.04, 0.05, 0.05, 0.06),
    'Ram': (0.88, 1.06, 1.20, 1.0, 1.12, 1.06, 0.0, 0.05, 0.05), 'Cow': (0.90, 1.0, 1.06, 1.10, 1.10, 1.06, 0.0, 0.03, 0.0), 'Ox': (0.80, 1.12, 1.24, 0.98, 1.16, 1.04, -0.02, 0.10, 0.09),
    'Horse': (1.10, 1.04, 1.08, 0.92, 1.0, 1.02, 0.11, 0.03, 0.0), 'Boar': (0.72, 1.08, 1.24, 1.02, 1.20, 1.10, -0.05, 0.10, 0.10), 'Rhino': (0.74, 1.18, 1.30, 1.14, 1.24, 1.08, -0.05, 0.12, 0.11),
    'Walrus': (0.60, 1.14, 1.16, 1.36, 1.32, 1.12, -0.05, 0.05, 0.05), 'Toad': (0.60, 0.98, 1.04, 1.34, 1.26, 1.18, -0.08, 0.05, 0.05),
    'Songbird': (0.80, 0.88, 0.98, 1.12, 1.14, 1.20, -0.03, 0.02, 0.0), 'Owl': (0.62, 1.04, 1.10, 1.26, 1.18, 1.24, -0.07, 0.02, 0.0), 'Puffin': (0.62, 1.10, 0.98, 1.18, 1.18, 1.18, -0.02, 0.02, 0.0),
    'Falcon': (0.98, 0.98, 1.06, 0.84, 0.98, 1.06, 0.0, 0.02, 0.02), 'Eagle': (0.96, 1.04, 1.18, 0.86, 1.04, 1.06, 0.02, 0.02, 0.02), 'Raven': (1.08, 1.0, 0.98, 0.82, 0.92, 1.06, 0.03, 0.05, 0.06),
    'Rooster': (1.02, 0.98, 1.10, 0.86, 1.08, 1.02, 0.08, 0.0, 0.0), 'Vulture': (1.10, 1.04, 1.04, 0.80, 0.95, 0.98, 0.02, 0.17, 0.15),
    'Kobold': (0.86, 0.94, 1.0, 1.04, 1.04, 1.0, 0.0, 0.04, 0.05), 'Lizard': (0.96, 1.0, 1.0, 0.96, 1.0, 1.0, 0.03, 0.04, 0.04), 'Tortoise': (0.70, 1.0, 1.06, 1.18, 1.10, 1.04, 0.0, 0.09, 0.09),
    'Draconian': (1.06, 1.0, 1.10, 0.88, 1.0, 1.02, 0.0, 0.0, 0.0), 'Minotaur': (0.92, 1.10, 1.14, 1.0, 1.06, 1.04, 0.0, 0.05, 0.05), 'Unicorn': (1.0, 1.0, 1.0, 1.06, 1.0, 1.02, 0.08, 0.02, 0.0),
}

M = dict      # a row
BEASTS = {
    'Wolf': M(len=.215, w=.112, h=.092, tw=.070, th=.052, ear='point', eh=.20, ew=.105, ex=.125, ruff=1.0, tail='brush', cheek=1, brow=1),
    'Coyote': M(len=.215, w=.092, h=.078, tw=.052, th=.042, ear='point', eh=.25, ew=.120, ex=.128, ruff=.7, tail='brush', cheek=1),
    'Fox': M(len=.215, w=.086, h=.074, tw=.040, th=.036, ear='point', eh=.24, ew=.125, ex=.130, ruff=1.1, tail='brush', cheek=1, eardark=1, socks=1, big=1.12),
    'Dog': M(len=.165, w=.118, h=.100, tw=.092, th=.074, ear='flop', eh=.25, ew=.125, ex=.185, tail='whip', patch=1, jowl=1),
    'Hound': M(len=.205, w=.102, h=.086, tw=.074, th=.060, ear='point', eh=.17, ew=.075, ex=.110, tail='stub', tan=1, jowl=1),
    'Cat': M(len=.075, w=.098, h=.074, tw=.060, th=.044, ear='point', eh=.165, ew=.130, ex=.135, whisk=1, tail='cat', stripes='tabby', slit=1, big=1.18, ruff=.45),
    'Caracal': M(len=.080, w=.095, h=.074, tw=.060, th=.044, ear='point', eh=.24, ew=.115, ex=.135, tuft=1, whisk=1, tail='stub', slit=1, big=1.12, ruff=.5, eardark=1, tearline=1),
    'Tiger': M(len=.115, w=.130, h=.100, tw=.090, th=.066, ear='round', er=.066, ex=.165, whisk=1, tail='cat', stripes='tiger', ruff=1.0, cheek=1),
    'Lioness': M(len=.125, w=.122, h=.098, tw=.086, th=.064, ear='round', er=.066, ex=.165, whisk=1, tail='tuft', ruff=.4),
    'Bear': M(len=.135, w=.125, h=.100, tw=.092, th=.070, ear='round', er=.078, ex=.170, tail='puff', nose=1.25),
    'Badger': M(len=.180, w=.108, h=.084, tw=.062, th=.048, ear='round', er=.046, ex=.180, tail='puff', stripes='badger', nose=1.1),
    'Raccoon': M(len=.145, w=.098, h=.078, tw=.045, th=.040, ear='round', er=.066, ex=.160, tail='ringed', mask=1, ruff=.9, whisk=1),
    'Otter': M(len=.080, w=.135, h=.088, tw=.095, th=.058, ear='round', er=.032, ex=.200, whisk=1, tail='thick', nose=1.25),
    'Weasel': M(len=.120, w=.080, h=.064, tw=.046, th=.038, ear='round', er=.050, ex=.165, whisk=1, tail='whip', mask=.6),
    'Beaver': M(len=.100, w=.135, h=.092, tw=.095, th=.064, ear='round', er=.040, ex=.185, teeth=1, tail='paddle', nose=1.2),
    'Squirrel': M(len=.095, w=.092, h=.072, tw=.050, th=.042, ear='point', eh=.17, ew=.070, ex=.120, tuft=1, teeth=.7, tail='curl', cheek=1, big=1.18),
    'Mouse': M(len=.150, w=.088, h=.074, tw=.030, th=.028, ear='round', er=.140, ex=.205, ey=.075, teeth=.6, whisk=1, tail='string', pink=1, big=1.12),
    'Rabbit': M(len=.080, w=.098, h=.078, tw=.062, th=.048, ear='long', eh=.42, ew=.072, ex=.070, teeth=.9, tail='puff', whisk=1, pink=1, side=1, bare=1),
    'Hedgehog': M(len=.170, w=.088, h=.072, tw=.034, th=.032, up=.05, ear='round', er=.052, ex=.180, spines=1, tail=None, big=.95),
    'Mole': M(len=.200, w=.092, h=.074, tw=.046, th=.040, ear=None, tiny=1, star=1, tail='stub', claws=1),
    'Bat': M(len=.060, w=.082, h=.062, tw=.058, th=.044, ear='point', eh=.36, ew=.180, ex=.150, fangs=1, tail=None, leafnose=1, slit=1),
    'Stag': M(len=.240, w=.094, h=.086, tw=.062, th=.054, ear='side', eh=.24, ew=.062, ex=.180, antlers=1, tail='flag', side=1, cheek=1),
    'Doe': M(len=.225, w=.088, h=.080, tw=.056, th=.050, ear='side', eh=.25, ew=.070, ex=.175, tail='flag', side=1, cheek=1, spots=1, big=1.15),
    'Goat': M(len=.225, w=.094, h=.088, tw=.070, th=.060, ear='side', eh=.20, ew=.055, ex=.180, horns='back', tail='flag', side=1, beard=1, slit=1),
    'Ram': M(len=.205, w=.100, h=.094, tw=.074, th=.062, ear='side', eh=.15, ew=.050, ex=.175, horns='curl', tail='puff', side=1, wool=1),
    'Horse': M(len=.300, w=.108, h=.118, tw=.088, th=.082, drop=.09, ear='point', eh=.17, ew=.062, ex=.080, tail='hair', side=1, blaze=1, mane=1),
    'Boar': M(len=.195, w=.118, h=.100, tw=.080, th=.074, ear='flop', eh=.15, ew=.110, ex=.150, disc=1, tusks=1, tail='string', bristle=1),
    'Rhino': M(len=.250, w=.140, h=.118, tw=.112, th=.094, drop=.05, ear='trumpet', eh=.12, ew=.050, ex=.135, nosehorn=1, tail='string', side=1),
    'Walrus': M(len=.110, w=.160, h=.110, tw=.120, th=.078, ear=None, tusks=2, whisk=2, tail='stub', nose=1.1),
}
BIRDS = {
    'Songbird': M(beak='small', col=C(.42, .30, .20), brow=1, tail='cocked', big=1.1), 'Owl': M(beak='owl', col=C(.86, .66, .28), disc=1, tufts=1, tail='short', big=1.45),
    'Puffin': M(beak='puffin', col=C(.98, .46, .12), face=1, tail='short'), 'Falcon': M(beak='hook', col=C(.95, .76, .24), tear=1, tail='long'),
    'Eagle': M(beak='hook', col=C(.98, .74, .18), size=1.35, hood=1, tail='long', stern=1), 'Raven': M(beak='long', col=C(.22, .21, .27), hackle=1, tail='long'),
    'Rooster': M(beak='small', col=C(.96, .72, .26), comb=1, tail='plume', size=1.2), 'Vulture': M(beak='hook', col=C(.90, .74, .46), size=1.3, bare=1, ruff=1, tail='long'),
}
LEGGY = set(BIRDS)          # thin scaly shins and long toes


class Beasts:
    """Mixed into Person."""

    def coat(self):
        """The hide everything unclothed wears."""
        s, L = self.s, self.L
        k = BEASTS.get(self.sp) or BIRDS.get(self.sp)
        mark = L['mark']
        if self.sp in BIRDS:
            s.paint('skin', 'fur', L['skin'], belly=L['belly'], freq=26.0)
            s.paint('face', 'fur', L['skin'], freq=30.0)
            s.paint('beak', 'horn' if False else 'plain', k['col'], brush=.16, edge=.7)
            s.paint('shin', 'scales', dk_(k['col'], .1) if self.sp != 'Raven' else C(.28, .27, .32), freq=40.0)
        elif self.sp == 'Toad':
            s.paint('skin', 'skin', L['skin'], belly=L['belly'], spots=mark, spotfreq=13.0)
            s.paint('face', 'skin', L['skin'], spots=mark, spotfreq=15.0)
        elif self.sp in ('Rhino', 'Walrus'):
            s.paint('skin', 'stone', L['skin'], crack=6.0); s.paint('face', 'stone', L['skin'], crack=7.0)
        else:
            s.paint('skin', 'fur', L['skin'], belly=L['belly'], freq=34.0)
            s.paint('face', 'fur', L['skin'], freq=38.0)
            if k and k.get('socks'):
                s.paint('skin', 'fur', mix(L['skin'], mark, .82), freq=34.0)
        s.paint('snout', 'fur' if self.sp not in ('Rhino', 'Walrus', 'Toad') else 'skin', L['belly'], **({} if self.sp in ('Rhino', 'Walrus', 'Toad') else dict(freq=40.0)))
        s.paint('mark', 'fur', mark, freq=34.0)
        pink = C(.93, .58, .56)
        s.paint('earin', 'skin', mix(L['belly'], pink, .55))
        s.paint('nose', 'plain', C(.16, .10, .13) if not (k and k.get('pink')) else C(.90, .50, .50), brush=.08, edge=.5)
        s.paint('pinkskin', 'skin', pink)
        s.paint('claw', 'plain', C(.24, .19, .20) if self.sp != 'Mole' else C(.94, .84, .76))

    # ------------------------------------------------------------ mammals
    def head_beast(self):
        s, L, k = self.s, self.L, BEASTS[self.sp]
        cat = self.sp in ('Cat', 'Caracal', 'Tiger', 'Lioness')
        flat = -.012 if cat else 0
        self.muzzle([(.205, .285, .10, .09, .10), (.135, .292, .185, .165, .165), (.01, .285, .224, .195, .188), (-.095, .270, .210, .172, .168), (-.160 + flat, .252, .168, .125, .125), (-.185 + flat, .245, .10, .07, .075)], 'face', n=12)
        z0, my, drop, up = -.095, .195, k.get('drop', 0.0), k.get('up', 0.0)
        z1 = -.165 - k['len']
        lp = lambda t: my - drop * t + up * t * t
        self.muzzle([(z0, lp(0) + .015, k['w'] * 1.22, k['h'] * 1.15, k['h'] * 1.05), (lerp(z0, z1, .38), lp(.38) + .008, k['w'], k['h'], k['h'] * .95), (lerp(z0, z1, .80), lp(.8), k['tw'] * 1.05, k['th'] * 1.08, k['th'] * 1.05),
                     (z1, lp(1), k['tw'] * .92, k['th'] * .88, k['th'] * .85), (z1 - .014, lp(1), k['tw'] * .5, k['th'] * .45, k['th'] * .45)], 'snout', n=10)
        ny = lp(1) + k['th'] * .55
        q = k.get('nose', 1.0)
        if k.get('disc'):            # a pig's round nose
            with s.at((0, lp(1), z1 - .012), (90, 0, 0)):
                s.lathe([(.0, .012), (.074, .010), (.080, -.012), (.070, -.022)], 'earin', n=10, sz=.85)
            self.nostrils([(.027, lp(1) + .004, z1 - .026)], .018)
        elif k.get('star'):          # a mole's pink snout
            s.blob((0, lp(1) + .008, z1 - .018), (.040, .036, .030), 'pinkskin', n=8, k=3)
            for i in range(7):
                a = i * math.tau / 7
                s.spike((math.sin(a) * .026, lp(1) + .008 + math.cos(a) * .026, z1 - .020), (math.sin(a) * .066, lp(1) + .008 + math.cos(a) * .066, z1 - .038), .013, 'pinkskin', n=4, steps=1)
        elif self.sp in ('Horse', 'Rhino'):
            self.nostrils([(k['tw'] * .55, lp(1) + .018, z1 - .004)], .022)
        else:
            s.blob((0, ny, z1 - .002), (k['tw'] * .62 * q + .010, .026 * q, .026 * q), 'nose', n=7, k=3)
        self.mouth_line(lp, z0, z1, k)
        if k.get('jowl'):
            for x in (-1, 1):
                s.blob((x * k['tw'] * .62, lp(1) - k['th'] * .55, z1 + .040), (k['tw'] * .56, k['th'] * .78, .060), 'snout', n=7, k=3)
        if k.get('whisk') == 2:
            for x in (-1, 1):
                s.blob((x * .062, lp(1) - .018, z1 + .006), (.078, .070, .058), 'snout', n=8, k=4)
        if k.get('teeth'):
            h = .058 * k['teeth']
            s.box((0, lp(1) - k['th'] - h * .30, z1 + .020), (.050 * (.6 + .4 * k['teeth']), h, .016), 'teeth', bevel=.004)
        if k.get('fangs'):
            self.teeth([(.034, lp(1) - k['th'] * .7, z1 + .012)], .055, .012)
        if k.get('tusks'):
            for x in (-1, 1):
                if k['tusks'] == 2:
                    s.tube([(x * .058, lp(1) - .050, z1 + .010), (x * .066, lp(1) - .17, z1 - .012), (x * .058, lp(1) - .30, z1 + .012)], [.026, .021, .004], 'teeth', n=6)
                else:
                    s.tube([(x * .078, lp(.75) - .050, z1 + .050), (x * .122, lp(.75) - .020, z1 + .020), (x * .125, lp(.75) + .058, z1 + .012)], [.022, .018, .003], 'teeth', n=5)
        if k.get('nosehorn'):
            s.tube(bend([(0, lp(.85) + k['th'] * .7, z1 + .050), (0, lp(.85) + .22, z1 - .005), (0, lp(.85) + .40, z1 + .055)], 4), [.066, .054, .040, .022, .002], 'horn', n=7)
            s.spike((0, lp(.45) + k['h'] * .80, z1 + .155), (0, lp(.45) + k['h'] + .11, z1 + .150), .042, 'horn', n=6)
        self.beast_ears(k)
        self.beast_eyes(k)
        self.beast_marks(k, lp, z0, z1)
        if k.get('ruff'):            # cheek fur in points
            r = k['ruff']
            for x in (-1, 1):
                for i, (a, ln) in enumerate(((-10, .11), (-38, .13), (-66, .10))):
                    d = vec(x * math.cos(math.radians(a)), math.sin(math.radians(a)), .28)
                    p = vec(x * .165, .205 - .045 * i, -.030 + .012 * i)
                    s.spike(p, p + d * ln * r, .058, 'snout' if k.get('cheek') and i else 'face', n=4, steps=1, flat=(1, .62), up=(0, 0, 1))
        if k.get('wool'):
            for i in range(11):
                a = i * 2.4
                r = .06 + .13 * (i / 11) ** .5
                s.blob((math.sin(a) * r * 1.2, .47 - .30 * (r - .06), math.cos(a) * r + .04), .075, 'belly_' if False else 'snout', n=6, k=3)
        if k.get('horns') == 'back':
            for x in (-1, 1):
                s.tube(bend([(x * .070, .435, -.030), (x * .105, .600, .045), (x * .140, .660, .200), (x * .150, .600, .330)], 6), [.046, .042, .038, .032, .024, .014, .002], 'horn', n=6)
        elif k.get('horns') == 'curl':
            for x in (-1, 1):
                pts = [(x * (.135 + .020 * i), .40 + .125 * math.sin(math.radians(75 - 52 * i)), .055 - .135 * math.cos(math.radians(75 - 52 * i)) + .05) for i in range(9)]
                s.tube(pts, [.070, .072, .070, .064, .056, .046, .034, .020, .003], 'horn', n=7)
        if k.get('antlers') or (self.sp == 'Stag'):
            m = 'horn' if self.L['outfit'] != 'Bark' else 'bark'
            for x in (-1, 1):
                main = bend([(x * .075, .440, .010), (x * .185, .600, .085), (x * .335, .800, .060), (x * .300, 1.02, -.050)], 6)
                s.tube(main, [.036, .033, .030, .026, .021, .014, .002], m, n=5)
                for j, (dx, dy, dz, ln) in enumerate(((.02, .55, -.85, .15), (.55, .75, -.25, .17), (.75, .55, .05, .14), (-.35, .85, .10, .12))):
                    p = np.array(main[1 + j]); d = vec(x * dx, dy, dz); d /= np.linalg.norm(d)
                    s.spike(p, p + d * ln, .020, m, n=4, curl=(0, .012, 0))
        if k.get('mane') or k.get('bristle'):
            n = 6
            for i in range(n):
                u = i / (n - 1)
                y, z = curve([(0, .475), (.4, .470), (.75, .33), (1, .15)], u), curve([(0, -.07), (.4, .09), (.75, .215), (1, .235)], u)
                h = .115 if k.get('mane') else .085
                s.slab([(-.055, 0), (.055, 0), (.080, h * .7), (.045, h)], .046 if k.get('mane') else .03, 'hair', c=(0, y - .02, z), rot=euler(0, -90, 0) @ euler(0, 0, -20 - 95 * u))
            if k.get('mane'):
                s.tube([(0, .475, -.02), (.02, .475, -.14), (.045, .365, -.205)], [.055, .052, .006], 'hair', n=5)
        if k.get('spines'):          # a hedgehog's coat, over the crown and down the back
            self.quills()
        self.hair(cap=False) if self.sp not in ('Horse', 'Hedgehog', 'Mole', 'Rhino', 'Walrus') else None
        self.beast_beard(lp, z1, k)
        self.eye_at = (.105, .325, -.205)

    def beast_eyes(self, k):
        big = k.get('big', 1.0) * (1.12 if self.fem else 1.0)
        if k.get('tiny'):
            self.eyeballs((.108, .300, -.150), .030, slit=False, lid=.2)
        elif k.get('side'):
            self.eyeballs((.150, .322, -.112), .066 * big, slit=False, lid=.18 if self.fem else .32)
        else:
            self.eyeballs((.104, .325, -.146), .066 * big, slit=bool(k.get('slit')), lid=.16 if self.fem else .32)
        if self.fem:
            r = .066 * big
            c = (.150, .322, -.112) if k.get('side') else (.104, .325, -.146)
            for x in (-1, 1):
                for j in range(3):
                    b = vec(x * (c[0] + r * (.55 + .28 * j)), c[1] + r * (.72 - .22 * j), c[2] - r * (.55 - .22 * j))
                    self.s.spike(b, b + vec(x * .034, .024, -.018), .008, 'dark', n=3, steps=1)
        for x in (-1, 1):            # brows: a ridge of fur, tilted by temper
            t = math.radians(-self.L['brows'] * 1.7)
            sd = k.get('side')
            a, b = vec(x * (.050 if not sd else .085), .408 + math.sin(t) * .050, -.200 if not sd else -.170), vec(x * (.155 if not sd else .185), .412 - math.sin(t) * .035, -.165 if not sd else -.115)
            self.s.tube([a, (a + b) / 2 + [0, .012, -.014], b], [.014, .024, .009], 'face' if not k.get('brow') else 'snout', n=4)

    def beast_ears(self, k):
        s, e = self.s, k.get('ear')
        if not e:
            return
        dark = 'mark' if k.get('eardark') else 'face'
        hat = self.L['hat']
        if hat == 'Hood' and e in ('point', 'round', 'long'):      # tents in the hood
            for x in (-1, 1):
                s.spike((x * .130, .475, -.02), (x * .185, .655, .01), .085, 'hood', n=5, steps=1)
            return
        for x in (-1, 1):
            if e == 'point':
                h, w = k['eh'], k['ew']
                with s.at((x * k['ex'], .405, .020), euler(-6, x * 16, 0) @ euler(0, 0, -x * (14 if h < .3 else 24)), (x, 1, 1)):
                    s.slab([(-w * .58, -.03), (w * .58, -.05), (w * .56, h * .38), (w * .12, h), (-w * .42, h * .42)], .044, 'earin', edge=dark, back=dark, bulge=.012, inset=.26)
                    if k.get('tuft'):
                        s.spike((w * .10, h * .92, 0), (w * .30, h * .92 + .125, .02), .020, 'mark', n=4, steps=1)
            elif e == 'round':
                r = k['er']
                low = r > .1 and hat not in ('None', 'Circlet')      # big ears stick out from under a hat
                with s.at((x * (.270 if low else k['ex']), .300 if low else .420 + k.get('ey', 0) - .25 * max(0, k['ex'] - .17), .035), euler(-4, x * 18, 0) @ euler(0, 0, -x * (66 if low else 24))):
                    s.slab([(r * math.sin(a), r * .95 * math.cos(a) + r * .35) for a in np.linspace(0, math.tau, 9)[:-1]], .036, 'earin', edge='face', back='face', bulge=.012, inset=.28)
            elif e == 'long':        # a rabbit's: one up, one bent over
                h, w = k['eh'], k['ew']
                hatted = self.L['hat'] not in ('None', 'Circlet')
                if hatted:           # laid back out from under the hat
                    pts = [(x * .150, .36, .05), (x * .27, .34, .14), (x * .35, .20, .20), (x * .36, .02, .19)]
                elif x > 0 and self.h % 2:
                    pts = [(x * k['ex'], .43, .03), (x * .115, .62, .06), (x * .175, .74, .04), (x * .25, .66, -.03)]
                else:
                    pts = [(x * k['ex'], .43, .03), (x * .100, .60, .055), (x * .125, .76, .075), (x * .135, .89, .06)]
                s.tube(bend(pts, 5), [w * .62, w * .95, w * 1.05, w, w * .75, .004], 'face', n=5, flat=(1.0, .40), up=(0, 0, 1))
                s.tube([np.array(p) + [0, 0, -.020] for p in bend(pts, 5)][:5], [w * .25, w * .52, w * .58, w * .50, .004], 'earin', n=4, flat=(1.0, .35), up=(0, 0, 1))
            elif e == 'flop':
                h, w = k['eh'], k['ew']
                with s.at((x * (k['ex'] - .010), .405, .005), euler(0, x * 24, 0), (x, 1, 1)):
                    s.sheet(lambda u, v: curve([(0, vec((u - .5) * w * .8, 0, 0)), (.25, vec(.052 + (u - .5) * w * .3, .018, (u - .5) * w * .9)), (.6, vec(.082, -h * .42, (u - .5) * w * 1.25)), (1, vec(.052, -h, (u - .5) * w * .8))], v), 3, 4, .030, 'mark' if k.get('patch') else 'face', back='earin')
            elif e == 'side':
                h, w = k['eh'], k['ew']
                with s.at((x * k['ex'], .350, .050), euler(0, 0, -x * (68 if h > .18 else 88)) @ euler(0, x * 10, 0), (x, 1, 1)):
                    s.slab([(-w * .45, 0), (w * .45, 0), (w * .85, h * .42), (w * .15, h), (-w * .75, h * .45)], .034, 'earin', edge='face', back='face', bulge=.012, inset=.26)
            elif e == 'trumpet':
                with s.at((x * k['ex'], .430, .045), euler(0, 0, -x * 26)):
                    s.lathe([(.022, -.02), (.034, .03), (.044, .10), (.030, .135), (.006, .06)], 'face', n=6)

    def mouth_line(self, lp, z0, z1, k):
        """The seam from nose to lip, and the mouth curling back along the cheeks."""
        at, q_ = self.skull, self.hs
        up = .030 if self.L['brows'] < -3 else (-.012 if self.L['brows'] > 6 else .014)

        def f(t, names):
            q = (t.P - at) / q_
            m = np.isin(t.mat, [names.index('snout')]) & (q[:, 2] < z0 - .012)
            u = np.clip((q[:, 2] - z1) / (z0 - z1), 0, 1)
            y = np.array([lp(1 - a) for a in np.linspace(0, 1, 9)])
            mid = np.interp(u, np.linspace(0, 1, 9), y)
            c = mid - k['th'] * .46 + up * u
            side = t.N[:, 1] < .55
            t.rgb[m & side & (np.abs(q[:, 1] - c) < .0075) & (np.abs(q[:, 0]) > .010)] = C(.22, .10, .12)
            t.rgb[m & (np.abs(q[:, 0]) < .007) & (q[:, 2] < z1 + .035) & (q[:, 1] > c) & (q[:, 1] < mid + k['th'] * .3)] = C(.26, .13, .14)
            if k.get('whisk'):
                g = q * 58
                dots = m & (np.abs(q[:, 1] - mid + .004) < .024) & (np.abs(q[:, 0]) > k['tw'] * .5) & (u < .55) & (np.hypot((g[:, 2] % 1) - .5, (g[:, 1] % 1) - .5) < .30)
                t.rgb[dots] = t.rgb[dots] * .5
        self.s.decal(f)
        if k.get('whisk') == 1:
            for x in (-1, 1):
                for j in (-1, 1):
                    p = vec(x * k['tw'] * .92, lp(.9) + .010 * j, z1 + .035)
                    self.s.spike(p, p + vec(x * .16, .020 * j + .012, .035), .0065, 'teeth', n=3, steps=1)

    def beast_marks(self, k, lp, z0, z1):
        at, q_, mark, belly, skin = self.skull, self.hs, self.L['mark'], self.L['belly'], self.L['skin']

        def put(t, m, c, a=.88):
            t.rgb[m] = mix(t.rgb[m], c * (.42 + .72 * np.clip(t.ao[m], 0, 1))[:, None] * (.88 + .24 * noise(t.P[m], 30.0))[:, None], a)

        def f(t, names):
            q = (t.P - at) / q_
            face, sn = t.mat == names.index('face'), t.mat == names.index('snout')
            x, y, z = np.abs(q[:, 0]), q[:, 1], q[:, 2]
            wob = (noise(t.P, 28.0, 3) - .5) * .035
            if k.get('cheek'):
                put(t, face & (y + wob < .215 + .10 * np.clip(-z / .2, 0, 1) * (x > .05)) & (z < .10), belly)
            else:
                put(t, face & (y + wob < .130), belly, .7)
            if k.get('mask'):
                w = .058 * (k['mask'] if k['mask'] < 1 else 1.0)
                put(t, face & (np.abs(y + wob * .6 - .305 + .22 * np.maximum(0, x - .10)) < w) & (z < .03) & (x > .018), mark)
                put(t, face & (np.abs(y + wob * .5 - .405 + .30 * np.maximum(0, x - .09)) < .026) & (z < -.02), belly)
                put(t, (sn | face) & (x < .024) & (y > lp(.5)) & (z < -.05), mark, .7)
            st = k.get('stripes')
            if st == 'badger':
                put(t, face & (x < .040 + wob * .5) & (y > .20), belly)
                put(t, (face | sn) & (np.abs(x - .092 - .02 * np.clip(z / .2, -1, 1) + wob * .5) < .036) & (y > .215), mark)
                put(t, face & (x > .135) & (y < .33), belly)
            elif st in ('tabby', 'tiger'):
                n = 1.0 if st == 'tiger' else .7
                put(t, face & (x < .10) & (y > .385) & (np.abs(((x * 26 + wob * 6) % 1) - .5) < .20 * n), mark)
                put(t, face & (x > .10) & (np.abs((((y + .35 * x) * 17 + wob * 7) % 1) - .5) < .17 * n) & (z > -.13), mark)
            if k.get('blaze'):
                put(t, (face | sn) & (x < .034 + wob * .6) & (t.N[:, 1] > .05) & (z < -.02), mark, 1)
            if k.get('patch'):
                put(t, face & (q[:, 0] * (1 if self.h % 2 else -1) > .02) & (np.hypot(x - .115, y - .33) < .105 + wob), mark)
            if k.get('tan'):
                put(t, face & (np.hypot(x - .080, y - .412) < .026), mark, 1)
                put(t, face & (y + wob < .17), mark)
            if k.get('spots'):
                g = q * 15
                put(t, face & (y > .34) & (np.hypot((g[:, 0] % 1) - .5, (g[:, 2] % 1) - .5) < .22), belly)
            if k.get('tearline'):
                put(t, (face | sn) & (np.abs(x - .062) < .013) & (y < .33) & (y > .17), mark)
            if self.sp == 'Cow':
                put(t, face & (noise(t.P, 7.0, 4) > .54), mark, 1)
        self.s.decal(f)
        # striped and ringed arms: the same markings run down onto hands and wrists
        if k.get('stripes') in ('tabby', 'tiger'):
            def g(t, names):
                m = t.mat == names.index('skin')
                put(t, m & (np.abs(((t.P[:, 1] * 16 + 1.5 * noise(t.P, 9.0)) % 1) - .5) < .17), mark)
            self.s.decal(g)

    def beast_beard(self, lp, z1, k):
        s, b = self.s, self.L['beard']
        if b == 'Long' or k.get('beard'):
            p = vec(0, lp(.75) - k['th'] * .8, z1 + .055) if not k.get('star') else vec(0, .10, -.17)     # (a mole's grows from under its chin)
            n = 1.0 if b == 'Long' else .55
            s.tube([p + [0, .02, .02], p + [0, -.12 * n, .0], p + [.01, -.27 * n, .02], p + [.03, -.42 * n, .0]], [.055, .070, .050, .003], 'beard', n=6, flat=(1.15, .8), bone='Head')
        elif b == 'Short':
            for i in (-1, 0, 1):
                p = vec(i * .034, lp(.7) - k['th'] * .75, z1 + .060 + .02 * abs(i))
                s.spike(p + [0, .02, 0], p + [i * .030, -.135 + .035 * abs(i), .004], .052, 'beard', n=5)
        if b in ('Mustache', 'Handlebar'):
            for x in (-1, 1):
                p = vec(x * .012, lp(1) - .004, z1 - .012)
                s.tube([p, p + [x * .055, -.012, .010], p + [x * .115, .020 if b == 'Handlebar' else -.050, .045]], [.014, .024, .003], 'beard', n=5)

    def quills(self):
        s = self.s
        s.paint('quill', 'wood', self.L['mark'], grain='t', band=[(.62, 1.0, mix(self.L['mark'], C(.98, .90, .74), .75))])
        rows = [(-58, .44, .0), (-20, .49, .06), (15, .47, .15), (48, .38, .21), (78, .25, .225), (100, .11, .20)]
        hat = self.L['hat'] not in ('None', 'Circlet')
        for r, (tilt, y, z) in enumerate(rows):
            if hat and r < 2:
                continue
            n = 5 if r % 2 else 4
            for i in range(n):
                a = (i - (n - 1) / 2) / ((n - 1) / 2)
                p = vec(a * .185, y - .055 * a * a - .02, z - .035 * a * a)
                d = vec(a * .55, math.cos(math.radians(tilt)), .35 + math.sin(math.radians(max(0, tilt))) * .8); d /= np.linalg.norm(d)
                s.spike(p, p + d * .145, .040, 'quill', n=4, steps=1)

    # ------------------------------------------------------------ birds
    def head_bird(self):
        s, L, k = self.s, self.L, BIRDS[self.sp]
        z = 1.0
        self.muzzle([(.185, .285, .095, .09, .10), (.120, .292, .178, .165, .170), (.0, .285, .214, .190, .195), (-.10, .268, .195, .165, .165), (-.165, .250, .135, .110, .110), (-.190, .245, .07, .06, .06)], 'face', n=12)
        b, q = k['beak'], k.get('size', 1.0)
        by = .225
        if b in ('small', 'long'):
            ln = (.19 if b == 'small' else .29) * q
            r = (.062 if b == 'small' else .068) * (.8 + .2 * q)
            s.tube([(0, by + .016, -.150), (0, by + .018, -.150 - ln * .55), (0, by - .006, -.160 - ln)], [r, r * .72, .003], 'beak', n=6, flat=(1.0, .95))
            s.tube([(0, by - .022, -.150), (0, by - .020, -.150 - ln * .5), (0, by - .022, -.150 - ln * .86)], [r * .82, r * .52, .003], 'beak', n=6, flat=(1.0, .55))
        elif b == 'hook':
            s.tube(bend([(0, by + .035, -.140), (0, by + .045, -.215 * q ** .5), (0, by + .005, -.275 * q ** .5), (0, by - .085 * q, -.262 * q ** .5)], 5), [.070 * q, .068 * q, .058 * q, .042 * q, .022 * q, .002], 'beak', n=7, flat=(.80, 1.0))
            s.tube([(0, by - .035, -.145), (0, by - .040, -.215)], [.050 * q, .026 * q], 'beak', n=6, flat=(.9, .5))
        elif b == 'owl':
            s.tube(bend([(0, by + .040, -.175), (0, by + .020, -.215), (0, by - .055, -.205)], 3), [.036, .034, .022, .002], 'beak', n=5)
        elif b == 'puffin':
            s.paint('band1', 'plain', C(.98, .82, .30), brush=.1); s.paint('band2', 'plain', C(.34, .36, .46), brush=.1)
            secs = [(-.140, .235, .030, .115, .085), (-.175, .235, .034, .122, .090), (-.195, .235, .034, .120, .088), (-.215, .235, .034, .112, .082), (-.290, .222, .024, .068, .050), (-.345, .205, .004, .012, .012)]
            self.muzzle(secs, ['band2', 'band1', 'beak', 'beak', 'beak'], n=8)
        for x in (-1, 1):
            if k.get('tufts'):
                with s.at((x * .125, .425, -.050), euler(18, 0, 0) @ euler(0, 0, -x * 34)):
                    s.slab([(-.045, -.03), (.045, -.03), (.030, .11), (0, .20), (-.030, .09)], .036, 'mark', bulge=.012)
        side = self.sp not in ('Owl', 'Eagle', 'Falcon')
        r = .058 * k.get('big', 1.0) * (1.08 if self.fem else 1)
        c = (.142, .318, -.098) if side else (.098, .310, -.148)
        if k.get('stern'):
            for x in (-1, 1):
                s.tube([(x * .035, .350, -.205), (x * .110, .392, -.190), (x * .185, .398, -.090)], [.016, .030, .010], 'face', n=4)
        self.eyeballs(c, r, slit=False, lid=.10 if self.fem or k.get('disc') else .26)
        if self.fem:
            for x in (-1, 1):
                for j in range(3):
                    e = vec(x * (c[0] + r * (.55 + .28 * j)), c[1] + r * (.72 - .22 * j), c[2] - r * (.55 - .22 * j))
                    s.spike(e, e + vec(x * .034, .024, -.018), .008, 'dark', n=3, steps=1)
        if k.get('comb'):
            s.paint('comb', 'skin', C(.88, .16, .14))
            s.slab([(-.12, 0), (.14, -.03), (.16, .09), (.10, .06), (.07, .15), (.02, .08), (-.03, .16), (-.07, .07), (-.13, .10)], .034, 'comb', c=(0, .455, .0), rot=(0, 90, 0), bulge=.008)
            for x in (-1, 1):
                s.blob((x * .035, .120, -.195), (.028, .062, .024), 'comb', n=6, k=3)
        if k.get('hackle') or k.get('crest'):
            for i in range(4):
                s.spike((0, .455 - .03 * i, .02 + .055 * i), (0, .52 - .055 * i, .11 + .075 * i), .046, 'face', n=4, steps=1)
            for i in range(5):
                a = (i - 2) / 2
                s.spike((a * .10, .095, -.120 + .02 * abs(a)), (a * .13, -.045, -.150 + .03 * abs(a)), .042, 'face', n=4, steps=1)
        if k.get('ruff'):            # a vulture's collar of down, under a bare head
            for i in range(12):
                a = i * math.tau / 12
                s.spike((math.sin(a) * .13, .015, .02 - math.cos(a) * .13), (math.sin(a) * .27, -.035 + .03 * (i % 2), .02 - math.cos(a) * .27), .066, 'mark', n=5, steps=1)
        mark, belly, skin = L['mark'], L['belly'], L['skin']
        at, q_ = self.skull, self.hs
        bare = k.get('bare')

        def f(t, names):
            q = (t.P - at) / q_
            m = t.mat == names.index('face')
            x, y, zz = np.abs(q[:, 0]), q[:, 1], q[:, 2]
            wob = (noise(t.P, 26.0, 3) - .5) * .03

            def put(mm, c, a=.9):
                t.rgb[mm] = mix(t.rgb[mm], c * (.45 + .70 * np.clip(t.ao[mm], 0, 1))[:, None] * (.88 + .24 * noise(t.P[mm], 30.0))[:, None], a)
            if k.get('hood'):
                put(m, belly, 1)
            if k.get('disc'):        # an owl's two pale dishes
                d = np.hypot(x - .092, y - .300)
                put(m & (zz < -.03) & (d < .118 + wob * .5), belly, 1)
                put(m & (zz < -.03) & (np.abs(d - .122) < .012), mark, 1)
            if k.get('face'):        # a puffin's white cheeks
                put(m & (zz < .06) & (np.hypot(x - .13, (y - .285) * .9) < .125 + wob) & (x > .035), belly, 1)
            if k.get('brow'):        # a wren's pale brow, dark line through the eye
                put(m & (np.abs(y - .385 + .10 * (x - .1) + wob * .3) < .020) & (zz < .06) & (x > .04), mark, 1)
                put(m & (y + wob < .19), belly, .9)
            if k.get('tear'):        # a falcon's moustache mark
                put(m & (y + wob < .30) & (zz < .05), belly, .95)
                put(m & (np.abs(x - .115) < .022) & (y < .31) & (y > .13) & (zz < -.03), mark, 1)
            if bare:
                put(m & (noise(t.P, 14.0, 8) > .6), skin * .82, .6)
        s.decal(f)
        self.hair(cap=False)
        self.eye_at = (c[0] * .95, c[1], c[2] - r - .01)

    def head_toad(self):
        s, L = self.s, self.L
        self.muzzle([(.18, .225, .13, .10, .11), (.10, .235, .235, .145, .150), (-.03, .228, .268, .150, .150), (-.15, .205, .230, .115, .110), (-.235, .185, .150, .070, .065), (-.262, .180, .07, .03, .03)], 'face', n=12)
        self.eyeballs((.150, .385, -.070), .086, slit=True, lid=.30)
        self.nostrils([(.040, .232, -.246)], .013)
        self.smile(.150, .2, -.27)
        s.blob((0, .055, -.075), (.175, .085, .13), 'snout', n=9, k=4)
        for i in range(9):
            a = i * 2.4
            s.blob((math.sin(a) * .19, .30 + .05 * math.cos(a * 1.7), .02 + .10 * math.cos(a)), .022 + .008 * (i % 3), 'mark', n=5, k=2)
        self.hair(cap=False)
        self.eye_at = (.15, .385, -.16)

    # ------------------------------------------------------------ tails
    def beast_tail(self):
        s, d = self.s, self.d
        k = BEASTS.get(self.sp) or BIRDS.get(self.sp) or {}
        t = k.get('tail')
        b = max(d * 2.3, .38) * .45 if self.skirted else d
        if self.L['cape']:
            b += .06
        o = vec(0, .96, b * .85)
        if self.sp in BIRDS:         # a fan of feathers, held as its kind holds it
            s.bone('Tail', o, 'Hips')
            s.paint('quillf', 'leaf', self.L['skin'] if t != 'plume' else C(.14, .32, .30), color2=self.L['mark'], tip=.4)
            n = {'short': 3, 'long': 5, 'cocked': 3, 'plume': 6}[t]
            ln = {'short': .26, 'long': .46, 'cocked': .32, 'plume': .60}[t]
            for i in range(n):
                a = (i - (n - 1) / 2)
                tilt = {'short': 118, 'long': 138, 'cocked': 42, 'plume': 28 + 16 * abs(a)}[t]
                with s.at(o + [0, .02, 0], euler(tilt, a * (14 if t != 'plume' else 8), 0) @ euler(0, 0, a * 7), bone='Tail'):
                    s.slab([(-.030, 0), (.030, 0), (.056, ln * .6), (.030, ln * .95), (0, ln), (-.030, ln * .95), (-.056, ln * .6)], .018, 'quillf', bulge=.006)
            return
        fan = {'brush': ([o, o + [0, -.10, .20], o + [.03, -.30, .40], o + [.08, -.34, .66], o + [.12, -.18, .88]], [(0, .05), (.30, .105), (.62, .145), (.86, .095), (1, .006)], 'tailfur', 8),
               'cat': ([o, o + [0, -.22, .16], o + [.05, -.52, .30], o + [.16, -.62, .52], o + [.24, -.42, .68]], [(0, .046), (.9, .036), (1, .010)], 'tailfur', 6),
               'tuft': ([o, o + [0, -.24, .18], o + [.05, -.54, .30], o + [.14, -.60, .50], o + [.20, -.42, .62]], [(0, .042), (.9, .030), (1, .020)], 'tailfur', 6),
               'whip': ([o, o + [0, .0, .18], o + [.02, .06, .34], o + [.05, .22, .46]], [(0, .052), (.6, .040), (1, .006)], 'tailfur', 6),
               'ringed': ([o, o + [0, -.14, .20], o + [.03, -.36, .38], o + [.10, -.42, .64], o + [.15, -.26, .86]], [(0, .055), (.35, .100), (.75, .115), (1, .012)], 'tailfur', 8),
               'thick': ([o, o + [0, -.30, .22], o + [.03, -.66, .44], o + [.10, -.80, .74], o + [.18, -.78, 1.0]], [(0, .125), (.5, .090), (1, .008)], 'tailfur', 7),
               'string': ([o, o + [0, -.26, .18], o + [.05, -.62, .32], o + [.16, -.80, .56], o + [.30, -.66, .72]], [(0, .024), (1, .008)], 'pinkskin' if self.sp in ('Mouse', 'Boar') else 'face', 5),
               'hair': ([o, o + [0, .02, .18], o + [.03, -.24, .34], o + [.06, -.62, .32], o + [.03, -.80, .24]], [(0, .046), (.35, .105), (.75, .105), (1, .01)], 'hair', 7),
               'curl': ([o, o + [0, -.02, .26], o + [0, .30, .42], o + [0, .72, .38], o + [0, .92, .56], o + [0, .74, .70]], [(0, .06), (.35, .150), (.7, .170), (.92, .110), (1, .01)], 'tailfur', 8)}
        if t in fan:
            pts, rad, mat, n = fan[t]
            if mat == 'tailfur':
                s.paint('tailfur', 'fur', self.L['skin'] if not k.get('socks') else self.L['skin'], freq=30.0)
            tip, dr = self.tail(pts, rad, mat=mat, n=n)
            if t == 'tuft':
                s.blob(tip, (.062, .085, .062), 'mark', n=6, k=3, bone='Bend')
            tipc, mark = self.L['belly'], self.L['mark']
            if t in ('brush', 'ringed', 'curl') or k.get('stripes') in ('tabby', 'tiger'):
                def f(tx, names):
                    m = tx.mat == names.index('tailfur')
                    v = tx.st[:, 1] + .03 * (noise(tx.P, 14.0) - .5)
                    if t == 'brush':
                        tx.rgb[m & (v > .80)] = mix(tx.rgb[m & (v > .80)], tipc, .85)
                    elif t == 'curl':
                        tx.rgb[m & (v > .86)] = mix(tx.rgb[m & (v > .86)], tipc, .6)
                    else:
                        on = m & (((v * 6.5) % 1) < .42)
                        tx.rgb[on] = mix(tx.rgb[on], mark * .9, .85)
                s.decal(f)
        elif t in ('stub', 'puff', 'flag'):
            s.bone('Tail', o, 'Hips')
            if t == 'puff':
                s.blob(o + [0, .02, .05], .085, 'snout', n=8, k=4, bone='Tail')
            elif t == 'flag':
                s.spike(o + [0, .02, 0], o + [0, .06, .17], .058, 'snout', n=5, bone='Tail')
            else:
                s.spike(o, o + [0, -.03, .14], .046, 'face', n=5, bone='Tail')
        elif t == 'paddle':
            s.bone('Tail', o, 'Hips')
            s.paint('paddle', 'scales', self.L['mark'], freq=30.0)
            s.sheet(lambda u, v: o + vec((u - .5) * curve([(0, .10), (.35, .26), (.75, .34), (1, .20)], v), -.10 - .62 * v + .12 * v * v, .02 + .30 * v + .20 * v * v), 4, 5, .050, 'paddle', bone='Tail')


def dk_(c, f):
    return C(c) * (1 - f)


def frame(species, build):
    leg, trunk, chest, hips, deep, head, neck, fwd, hunch = FRAMES.get(species, FRAMES['Human'])
    if build == 'Small':
        leg, trunk = leg * .92, trunk * .90
    if build == 'Elder':
        leg, hunch, fwd = leg * .94, hunch + .07, fwd + .04
    if build == 'Tall':
        leg, trunk = leg * 1.06, trunk * 1.04
    if build == 'Hulking':
        leg = leg * .96
    return leg, trunk, chest, hips, deep, head, neck, fwd, hunch


def refigure(person):
    """Reshapes the finished figure, clothes and all, to its animal's build; the joints go with it (the hips stay where the game's
    clips put them, at 1.05 m: only the shape moves)."""
    s = person.s
    leg, trunk, chest, hips, deep, _, neck, fwd, hunch = frame(person.sp, person.L['build'])
    y0, y1 = 1.02, 1.74

    def up(y):
        if y < y0:
            return y * leg
        if y < y1:
            return y0 * leg + (y - y0) * trunk
        return y0 * leg + (y1 - y0) * trunk + (y - y1)

    # head and hat (and staffs beside it) ride on top without being stretched
    headpart = lambda ws: sum(w for b, w in ws if b in ('Head',))

    def wide(y):
        k = float(np.clip((y - 1.10) / .42, 0, 1)); k = k * k * (3 - 2 * k)
        h = float(np.clip((y - .35) / .55, 0, 1))
        return lerp(lerp(1.0, hips, h), chest, k)

    def move(p, ws):
        h = headpart(ws)
        y = p[1]
        w = wide(min(y, 1.60))
        arm = sum(x for b, x in ws if b.startswith('Arm'))
        cx = p[0]
        # arms are moved out with the shoulder, not fattened
        if arm > 0:
            sx = math.copysign(person.sh * (chest - 1) * .85, p[0])
            cx = lerp(p[0] * w, p[0] + sx, arm)
            dz = lerp(p[2] * lerp(1, deep, .9), p[2], arm)
        else:
            cx, dz = p[0] * w, p[2] * (deep if y > .30 else lerp(1, deep, y / .30))
        top = np.clip((y - 1.10) / .65, 0, 1)
        lean = -(hunch + fwd * .5) * top ** 1.6
        q = vec(cx, up(y), dz + lean)
        if h > 0:
            r = vec(p[0], up(y1) + (y - y1) + neck - hunch * .35, p[2] - hunch - fwd)
            q = q * (1 - h) + r * h
        return q
    for i in range(len(s.v)):
        s.v[i] = move(s.v[i], s.w[i] or [])
    person.skull += move(person.neck, [('Head', 1.0)]) - person.neck        # (the face's paint finds the head by this)
    for b, (parent, pos) in list(s.bones.items()):
        if b in ('Hips', 'Spine'):
            continue
        ws = [('Head', 1.0)] if b in ('Neck', 'Head') else ([(b, 1.0)] if b.startswith(('Arm', 'Shoulder')) else [])
        if b.startswith('Shoulder'):
            ws = [('Arm', 1.0)]
        s.bones[b] = (parent, move(pos, ws))
    return s
