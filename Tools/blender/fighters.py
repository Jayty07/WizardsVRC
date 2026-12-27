"""The monsters that go on two legs: soldiers, outlaws, hollow armour, the undead. They are people (people.py) in their own gear,
with a monster's joints and the weapons and heads only monsters have. LOOKS says who each one is, by monster id.
"""
import json
import math
import os

import numpy as np

import beasts
from people import BRASS, IRON, Person, dk, lt, rich
from psxkit.paint import C
from psxkit.sculpt import bend, euler, vec

BLANK = dict(species='Hound', reptile=0, belly=[-1, 0, 0], horn=[.9, .84, .7], mark=[-1, 0, 0], mane2=[-1, 0, 0], stand=0, coatLength=1.0, build='Average', height=1.0, feminine=False, curvy=False,
             skin=[.22, .18, .20], hair=[.2, .15, .14], beardColor=[-1, 0, 0], eyes=[1, .55, .15], glowEyes=False, hairStyle='Bald', beard='None', brows=9.0, outfit='Armor', main=[.38, .4, .44],
             second=[.6, .6, .64], trim=[.6, .1, .12], extra=[.45, .06, .08], cape=False, starMantle=False, apron=False, sash=False, scarf=False, highCollar=False, furTrim=False, badge=False, satchel=False,
             spectacles=False, goggles=False, gloves=False, epaulettes=False, stony=False, hat='None', hatColor=[.4, .1, .12], hatScale=1.0, right='None', left='None', gem=[1, .35, .25], ghost=False, idle=0)
HOUND = dict(species='Hound', skin=[.22, .18, .20], belly=[.70, .42, .24], mark=[.70, .42, .24])
RED, NAVY = [.60, .10, .12], [.16, .24, .42]


def folk(**k):
    d = dict(BLANK); d.update(k)
    return d


LOOKS = {
    1: folk(species='Bat', build='Hulking', skin=[.30, .24, .36], belly=[.52, .42, .56], mark=[.2, .15, .25], outfit='Robe', main=[.22, .16, .32], second=[.42, .36, .5], trim=[.72, .62, .28], cape=True, extra=[.32, .08, .16],
            highCollar=True, hat='Circlet', hatColor=[.7, .6, .3], right='SkullStaff', gem=[.55, 1, .55], eyes=[.6, 1, .5], brows=14),
    2: folk(species='Skull', build='Slim', skin=[.86, .82, .70], belly=[.9, .86, .74], outfit='Bones', main=[.40, .30, .26], second=[.34, .26, .22], trim=[.5, .4, .3], right='Club', gem=[.8, .5, 1], eyes=[1, .8, .5], brows=8),
    6: folk(species='Mouse', build='Small', skin=[.46, .38, .32], belly=[.72, .62, .52], mark=[.85, .5, .48], outfit='Tunic', main=[.36, .26, .18], second=[.3, .26, .22], trim=[.6, .45, .2], hat='Hood', hatColor=[.26, .2, .16],
            left='Lantern', right='Sack', scarf=True, extra=[.5, .18, .12], eyes=[1, .8, .2], brows=8),
    7: folk(species='Raven', build='Tall', skin=[.16, .17, .24], belly=[.24, .26, .36], mark=[.1, .1, .15], outfit='Robe', main=[.17, .19, .28], second=[.3, .33, .42], trim=[.5, .54, .66], hat='Pointed', hatColor=[.14, .15, .22], cape=True, extra=[.1, .11, .17],
            right='Snuffer', eyes=[.55, .85, 1], brows=12, highCollar=True, gem=[.5, .8, 1]),
    14: folk(species='Boar', build='Stout', skin=[.46, .32, .24], belly=[.78, .54, .46], mark=[.24, .16, .12], outfit='Vest', main=[.24, .22, .26], second=[.74, .70, .62], trim=[.55, .42, .22], hat='Kerchief', hatColor=[.62, .16, .14], right='Club', brows=12),
    15: folk(species='Walrus', build='Hulking', skin=[.50, .38, .36], belly=[.74, .60, .52], mark=[.4, .28, .26], outfit='Coat', main=[.20, .18, .26], second=[.62, .16, .16], trim=[.86, .68, .26], coatLength=1.35, epaulettes=True, hat='Captain', hatColor=[.13, .12, .18],
             right='Cutlass', left='Hook', highCollar=True, brows=13, eyes=[.7, .9, 1]),
    16: folk(species='Bat', build='Small', skin=[.86, .34, .12], belly=[1, .68, .26], mark=[.45, .12, .08], outfit='Tunic', main=[.26, .13, .12], second=[.24, .14, .13], trim=[1, .6, .15], hairStyle='Wild', hair=[1, .62, .12], eyes=[1, .95, .4], right='Ember', left='Ember', brows=10, gem=[1, .6, .1]),
    17: folk(species='Hollow', main=[.32, .34, .42], trim=[.40, .42, .50], second=[.4, .42, .46], right='Halberd', gem=[.45, .85, 1], eyes=[.5, .9, 1]),
    18: 'Vesper', 42: 'Vesper', 23: 'Selwyn',
    20: folk(**HOUND, outfit='Coat', main=[.45, .42, .36], second=[.3, .28, .26], coatLength=1.2, spectacles=True, satchel=True, hat='Bowler', hatColor=[.34, .32, .3], left='Telescope', brows=4),
    21: folk(**HOUND, hat='Helmet', right='Spear', left='Shield'),
    22: folk(species='Horse', build='Hulking', skin=[.56, .46, .48], belly=[.36, .30, .34], mark=[.94, .92, .9], hair=[.16, .12, .14], main=[.3, .33, .4], hat='PlumedHelmet', right='Mace', left='Shield', cape=True, extra=[.45, .06, .08], brows=12),
    24: folk(species='Hollow', build='Hulking', main=[.24, .24, .32], trim=[.34, .32, .44], second=[.3, .3, .36], right='Greatsword', cape=True, extra=[.18, .16, .26], gem=[.6, .55, 1], eyes=[.7, .65, 1]),
    25: folk(species='Skull', build='Tall', skin=[.84, .80, .68], belly=[.9, .86, .74], horn=[.70, .62, .50], outfit='Robe', main=[.16, .12, .24], second=[.3, .24, .4], trim=[.80, .64, .28], cape=True, extra=[.30, .06, .14], highCollar=True, right='Greatsword', crown=True, gem=[.6, .4, 1],
             eyes=[.7, .5, 1], brows=12, epaulettes=True),
    29: folk(species='Weasel', skin=[.66, .46, .28], belly=[.94, .86, .72], mark=[.3, .2, .14], outfit='Vest', main=[.42, .28, .20], second=[.72, .64, .5], trim=[.72, .44, .2], hat='Cowboy', hatColor=[.32, .22, .16], scarf=True, extra=[.62, .2, .16], left='Lasso', right='Club', brows=9),
    30: folk(species='Fox', feminine=True, build='Tall', skin=[.80, .40, .16], belly=[.97, .92, .84], mark=[.2, .12, .1], outfit='Coat', main=[.60, .34, .18], second=[.2, .15, .14], trim=[.9, .6, .28], coatLength=1.4, hat='Cowboy', hatColor=[.26, .17, .13], scarf=True, extra=[.8, .3, .14],
             right='Dynamite', left='Lasso', gloves=True, brows=11, badge=True, hairStyle='Braids', hair=[.5, .2, .08]),
    35: folk(species='Mole', build='Small', skin=[.40, .35, .38], belly=[.94, .68, .64], outfit='Overalls', main=[.45, .36, .28], second=[.62, .52, .4], trim=[.6, .45, .25], hat='MinerLamp', hatColor=[.62, .46, .2], right='Pickaxe', beard='Long', beardColor=[.82, .8, .78], brows=2),
    36: folk(species='Hollow', main=[.34, .30, .26], trim=[.5, .36, .22], second=[.36, .34, .32], hat='MinerLamp', hatColor=[.44, .36, .26], right='Pickaxe', gem=[1, .62, .2], eyes=[1, .7, .25]),
    38: folk(species='Ox', build='Hulking', skin=[.34, .20, .15], belly=[.62, .46, .38], mark=[.8, .7, .6], horn=[.34, .28, .28], outfit='Overalls', main=[.62, .36, .14], second=[.32, .24, .2], trim=[.9, .55, .18], hat='MinerLamp', hatColor=[.7, .16, .1], right='Sledge', gloves=True, brows=14, eyes=[1, .5, .1]),
    39: folk(**HOUND, main=[.36, .38, .46], hat='Helmet', right='Baton', left='Shield', gloves=True),
    40: folk(species='Dog', skin=[.52, .36, .24], belly=[.88, .76, .58], mark=[.32, .2, .13], outfit='Coat', main=[.60, .20, .14], second=[.3, .26, .24], trim=[.8, .6, .26], goggles=True, gloves=True, right='Wrench', left='Lantern', pack='tank', brows=7),
    41: folk(species='Hollow', build='Hulking', main=[.30, .28, .36], trim=[.62, .42, .22], second=[.34, .32, .38], right='Fist', left='Fist', boiler=True, gem=[1, .55, .2], eyes=[1, .6, .25]),
    48: folk(species='Goat', build='Elder', skin=[.74, .7, .62], belly=[.9, .88, .8], mark=[.5, .45, .4], outfit='Overalls', main=[.4, .42, .44], second=[.6, .62, .6], trim=[.5, .5, .5], hat='Cowboy', hatColor=[.35, .34, .33], right='Pickaxe', left='Lantern', ghost=True, beard='Long', beardColor=[.9, .9, .9], brows=6, eyes=[.6, 1, .9]),
    49: folk(species='Coyote', build='Tall', skin=[.6, .56, .5], belly=[.85, .84, .8], outfit='Coat', main=[.32, .38, .42], second=[.2, .24, .26], trim=[.5, .6, .62], coatLength=1.3, hat='Cowboy', hatColor=[.2, .25, .28], scarf=True, extra=[.4, .55, .55], right='Lasso', ghost=True, brows=12, eyes=[.6, 1, .85]),
    50: folk(**HOUND, build='Hulking', main=[.34, .36, .42], hat='MinerLamp', hatColor=[.42, .44, .5], right='Drill', gloves=True, goggles=True),
    51: folk(species='Ram', build='Hulking', skin=[.32, .28, .30], belly=[.80, .77, .72], mark=[.2, .17, .18], horn=[.62, .56, .5], outfit='Coat', main=[.2, .19, .24], second=[.55, .12, .12], trim=[.86, .68, .28], coatLength=1.45, epaulettes=True, highCollar=True, hat='Conductor', hatColor=[.15, .14, .18],
             right='Fist', left='SignalLamp', beard='Handlebar', beardColor=[.9, .88, .84], brows=15),
    53: folk(species='Badger', build='Stout', skin=[.5, .5, .52], belly=[.92, .9, .88], mark=[.2, .2, .22], outfit='Coat', main=[.3, .45, .45], second=[.8, .85, .82], trim=[.8, .8, .5], hat='Conductor', hatColor=[.25, .38, .38], left='SignalLamp', ghost=True, brows=7, eyes=[.6, 1, .85]),
    61: folk(species='Kobold', skin=[.72, .56, .26], extra=[1, .8, .3], outfit='Vest', main=[.5, .4, .14], second=[.9, .84, .66], trim=[.95, .78, .3], hat='Bowler', hatColor=[.26, .2, .12], left='Ledger', right='Club', brows=8, eyes=[1, .85, .3]),
    62: folk(species='Kobold', build='Hulking', skin=[.56, .46, .20], extra=[.95, .45, .2], outfit='Vest', main=[.5, .22, .12], second=[.7, .6, .42], trim=[.85, .65, .25], right='Knuckles', left='Knuckles', brows=13, eyes=[1, .75, .2]),
    63: folk(species='Kobold', build='Hulking', skin=[.62, .34, .16], extra=[1, .55, .15], outfit='Coat', main=[.42, .16, .1], second=[.24, .16, .12], trim=[.9, .55, .25], coatLength=1.35, furTrim=True, hat='TopHat', hatColor=[.3, .12, .08], right='Knuckles', left='Knuckles', jaw=True, brows=15, eyes=[1, .8, .2]),
    66: folk(**HOUND, outfit='Coat', main=[.42, .42, .48], second=[.3, .3, .34], hat='Helmet', satchel=True, right='Dynamite', left='Shield', gloves=True),
    67: folk(species='Rooster', build='Tall', skin=[.62, .26, .16], belly=[.93, .72, .34], mark=[.12, .30, .28], main=[.36, .34, .42], cape=True, extra=[.5, .07, .09], epaulettes=True, right='Drill', brows=13),
    70: folk(species='Kobold', build='Small', skin=[.48, .56, .24], extra=[1, .9, .3], outfit='Overalls', main=[.35, .32, .2], second=[.72, .68, .42], trim=[.8, .7, .3], goggles=True, right='Dynamite', left='Dynamite', satchel=True, scarf=True, brows=7, eyes=[1, .9, .3]),
    71: folk(species='Otter', skin=[.44, .32, .24], belly=[.84, .74, .6], outfit='Tunic', main=NAVY, second=[.7, .7, .72], trim=[.86, .84, .8], hat='Captain', hatColor=NAVY, scarf=True, extra=[.86, .84, .8], right='Spear', gloves=True, brows=8),
    73: folk(species='Fox', build='Tall', skin=[.66, .34, .20], belly=[.92, .84, .74], mark=[.24, .13, .1], outfit='Coat', main=[.17, .22, .40], second=[.85, .82, .76], trim=[.9, .74, .3], coatLength=1.3, epaulettes=True, sash=True, extra=[.7, .14, .14], hat='Captain', hatColor=[.14, .18, .34], right='Cutlass', gloves=True, brows=10),
    75: folk(species='Kobold', build='Slim', feminine=True, skin=[.50, .26, .66], extra=[.3, 1, .9], outfit='Tunic', main=[.18, .14, .28], second=[.16, .12, .24], trim=[1, .35, .85], hat='Hood', hatColor=[.16, .12, .26], left='Lantern', right='Sack', brows=7, eyes=[.4, 1, .9]),
    76: folk(species='Cat', build='Slim', skin=[.17, .16, .21], belly=[.26, .25, .32], mark=[.1, .1, .14], outfit='Robe', main=[.13, .13, .18], second=[.2, .2, .27], trim=[.36, .38, .5], hat='Hood', hatColor=[.11, .11, .16], right='Knife', eyes=[.75, .9, 1], brows=10),
    77: folk(species='Caracal', build='Tall', feminine=True, skin=[.16, .15, .22], belly=[.30, .29, .38], mark=[.08, .08, .12], outfit='Coat', main=[.12, .12, .19], second=[.3, .32, .44], trim=[.55, .6, .8], coatLength=1.5, highCollar=True, hat='Ranger', hatColor=[.1, .1, .16], right='Knife', left='Lens', eyes=[.7, .85, 1], gloves=True,
             brows=10, gem=[.7, .8, 1]),
    79: folk(species='Hollow', build='Stout', main=[.36, .32, .30], trim=[.55, .42, .22], second=[.38, .36, .34], hat='MinerLamp', hatColor=[.5, .4, .22], right='Shovel', gem=[1, .75, .3], eyes=[1, .8, .3]),
    80: folk(species='Weasel', skin=[.60, .42, .26], belly=[.92, .84, .7], mark=[.3, .2, .13], outfit='Coat', main=[.58, .22, .16], second=[.3, .26, .24], trim=[.85, .65, .3], goggles=True, gloves=True, right='Nozzle', pack='tank', hat='FlatCap', hatColor=[.3, .12, .1], brows=8, gem=[1, .75, .25]),
    82: folk(species='Badger', build='Stout', skin=[.40, .39, .43], belly=[.93, .91, .88], mark=[.14, .12, .15], outfit='Coat', main=[.55, .18, .14], second=[.24, .22, .24], trim=[.88, .68, .3], coatLength=1.4, goggles=True, gloves=True, epaulettes=True, right='GreatWrench', pack='tank', beard='Mustache', beardColor=[.9, .9, .9], brows=12),
    83: folk(species='Kobold', build='Hulking', skin=[.42, .28, .40], extra=[1, .4, .6], outfit='Coat', main=[.15, .12, .18], second=[.94, .92, .88], trim=[.95, .78, .3], hat='Bowler', hatColor=[.12, .1, .14], right='Knuckles', left='Knuckles', brows=13, eyes=[1, .5, .6]),
    85: folk(**HOUND, build='Tall', main=[.46, .46, .56], trim=[1, .82, .35], hat='PlumedHelmet', right='LightSpear', left='Shield', gem=[1, .85, .4], cape=True, extra=[.5, .4, .16], eyes=[1, .9, .5]),
    86: folk(species='Kobold', build='Slim', skin=[.76, .70, .50], extra=[1, .95, .7], outfit='Robe', main=[.80, .74, .52], second=[.42, .34, .2], trim=[.95, .78, .3], hat='TopHat', hatColor=[.36, .28, .16], spectacles=True, right='BalanceStaff', highCollar=True, brows=6, eyes=[1, .95, .6], gem=[1, .85, .3]),
    87: folk(species='Rhino', build='Hulking', skin=[.44, .43, .48], belly=[.6, .58, .6], mark=[.8, .75, .65], main=[.28, .26, .32], trim=[.70, .12, .13], cape=True, extra=[.45, .06, .08], right='Sledge', left='TowerShield', brows=16),
    88: folk(**HOUND, build='Hulking', main=[.36, .38, .48], hat='Helmet', right='Mace', left='TowerShield'),
}


class Fighter(Person):
    def __init__(self, name, look, kind, casts=False):
        self.kind, self.casts, self.palms = kind, casts, {}
        super().__init__(name, look)

    def grips(self, side, bone, H):
        """Whoever casts machines does it with their own two hands (Scripts/SpellActor.cs), and puts away what they're carrying to do it: so that's on a joint of its own (ItemL, ItemR), and where they hold things is marked (PalmL, PalmR)."""
        if self.casts:
            self.palms[side] = H
        return 'Item' + side if self.casts else bone

    def coat(self):
        s, L = self.s, self.L
        if self.sp not in ('Hollow', 'Skull'):
            return super().coat()
        s.paint('ember', 'glow', L['eyes'], hot=lt(L['eyes'], .6))
        if self.sp == 'Hollow':
            for n in ('snout', 'face'):
                s.paint(n, 'metal', L['second'], rust=C(.36, .24, .2))
            s.paint('skin', 'plain', C(.10, .09, .13))
        else:
            for n in ('snout', 'face', 'skin'):
                s.paint(n, 'plain', L['belly'] if n == 'snout' else L['skin'], brush=.3)
        s.paint('mark', 'plain', dk(L['skin'], .4)); s.paint('claw', 'plain', lt(L['skin'], .3)); s.paint('nose', 'plain', C(.1, .08, .1))

    def paints(self):
        for n in ('Hollow', 'Skull'):
            beasts.BEASTS.setdefault(n, dict(len=.2, w=.1, h=.08, tw=.07, th=.05, tail=None))
        super().paints()
        if self.sp == 'Hollow':     # empty armour, gone the colour of what's left
            self.s.paint('steel', 'metal', self.L['second'], rust=C(.40, .25, .18), rust_at=.60)

    def head_beast(self):
        {'Hollow': self.head_hollow, 'Skull': self.head_skull}.get(self.sp, super().head_beast)()

    def head_hollow(self):
        """An empty helm made for a hound: a visor muzzle, pricked ears, two lights inside and nobody home."""
        s = self.s
        s.loft([((0, .02, .0), .150, .16), ((0, .10, .0), .205, .215), ((0, .27, .0), .232, .240), ((0, .40, .012), .200, .212), ((0, .485, .02), .10, .11), ((0, .505, .02), 0, 0)], 'face', n=10, cap0='dark')
        self.muzzle([(-.14, .215, .150, .125, .110), (-.24, .200, .110, .085, .080), (-.345, .185, .062, .050, .050), (-.375, .182, .02, .02, .02)], 'snout', n=8)
        for x in (-1, 1):
            for i in range(3):      # breathing slots down the visor
                s.box((x * (.092 - .016 * i), .165, -.235 - .040 * i), (.012, .052, .014), 'dark', rot=(0, x * 32, 0))
            s.box((x * .098, .300, -.215), (.105, .040, .030), 'dark', rot=(0, -x * 22, x * 14))
            s.blob((x * .098, .300, -.222), (.042, .017, .018), 'ember', n=6, k=3, rot=(0, 0, x * 14))
            s.slab([(-.052, 0), (.052, 0), (.03, .16), (-.01, .215)], .030, 'face', c=(x * .135, .40, .03), rot=euler(0, 0, -x * 15), bulge=.008)
        s.tube([(0, .30, -.236), (0, .47, -.13), (0, .52, .04), (0, .36, .235)], .018, 'trim', n=4)
        self.eye_at = (.098, .30, -.21)

    def head_skull(self):
        """A dog's skull (or, with a crown, a great stag's): lit sockets and bare teeth."""
        s = self.s
        self.muzzle([(.17, .30, .11, .10, .10), (.08, .315, .185, .155, .14), (-.04, .300, .195, .150, .12), (-.12, .265, .150, .105, .085), (-.21, .225, .092, .066, .050, 2.8), (-.34, .200, .070, .050, .036, 2.8), (-.40, .195, .045, .028, .022)], 'face', n=10)
        self.muzzle([(.02, .150, .135, .035, .045), (-.10, .120, .115, .030, .040), (-.30, .128, .062, .020, .028), (-.375, .136, .035, .012, .016)], 'snout', n=8)
        for x in (-1, 1):
            s.blob((x * .110, .305, -.112), (.060, .056, .050), 'dark', n=7, k=3, rot=(0, -x * 30, 0))
            s.blob((x * .118, .305, -.140), .024, 'ember', n=6, k=3)
            for z in (-.34, -.30, -.26, -.22):
                s.spike((x * .058, .138, z), (x * .060, .170, z), .010, 'teeth', n=3, steps=1)
        self.nostrils([(.022, .222, -.392)], .020)
        self.teeth([(.055, .168, -.36), (.060, .168, -.32), (.066, .170, -.28), (.074, .172, -.24)], .034, .012)
        self.teeth([(.030, .172, -.385)], .060, .014)
        if self.L.get('crown'):
            for x in (-1, 1):
                main = bend([(x * .085, .430, .03), (x * .24, .60, .13), (x * .46, .86, .08), (x * .40, 1.16, -.06)], 6)
                s.tube(main, [.048, .044, .040, .034, .027, .018, .002], 'horn', n=6)
                for j, (dx, dy, dz, ln) in enumerate(((.02, .5, -.9, .22), (.55, .75, -.25, .24), (.8, .5, .05, .22), (-.35, .9, .1, .18))):
                    p = np.array(main[1 + j]); d = vec(x * dx, dy, dz); d /= np.linalg.norm(d)
                    s.spike(p, p + d * ln, .028, 'horn', n=4, curl=(0, .015, 0))
            s.belt((0, .430, .02), .205, .205, .055, .010, 'gold', n=12, tilt=(6, 0, 0))
            for i in range(7):
                a = i * math.tau / 7
                s.spike((math.sin(a) * .205, .45, .02 - math.cos(a) * .205), (math.sin(a) * .235, .575, .02 - math.cos(a) * .235), .034, 'gold', n=4, steps=1)
            s.gem((0, .445, -.200), .030, .08, 'gem', n=5)
        self.eye_at = (.11, .30, -.15)

    def head_kobold(self):
        super().head_kobold()
        if self.L.get('jaw'):       # Copperjaw's jaw
            s = self.s
            s.paint('copper', 'metal', C(.86, .46, .20), rivets=(10, [.3, .7]))
            self.muzzle([(.02, .110, .150, .060, .080), (-.10, .085, .185, .065, .085), (-.22, .090, .165, .055, .075, 3.0), (-.34, .100, .140, .045, .060, 3.0), (-.42, .110, .085, .03, .035)], 'copper', n=10)
            for x in (-1, 1):
                s.blob((x * .175, .165, -.02), .050, 'brass', n=8, k=3)
                for z in (-.38, -.31, -.24):
                    s.spike((x * .115, .135, z), (x * .120, .205, z), .020, 'copper', n=4, steps=1)

    # ------------------------------------------------------------ bodies
    def torso(self):
        s, L, d = self.s, self.L, self.d
        if L['outfit'] == 'Bones':
            return self.bones_body()
        super().torso()
        if self.sp == 'Hollow':     # the light it was hollowed out for
            s.blob(self.on(0, 1.42, .075), (.105, .125, .05), 'dark', n=8, k=3, bone='Spine')
            s.gem(self.on(0, 1.42, .120), .062, .17, 'gem', n=6, bone='Spine')
            s.ringtube(self.on(0, 1.42, .105), .112, .018, 'trim', n=10, k=4, sy=1.18, bone='Spine')
        if L.get('boiler'):
            s.paint('boil', 'metal', C(.48, .30, .20), rivets=(12, [.12, .88])); s.paint('grate', 'glow', C(1, .5, .12))
            s.lathe([(.30, 1.12), (.38, 1.20), (.40, 1.42), (.37, 1.62), (.24, 1.72)], 'boil', n=12, bone='Spine')
            for x in (-1, 1):
                s.tube(bend([(x * .16, 1.60, .30), (x * .18, 1.86, .36), (x * .22, 2.02, .34)], 4), [.062, .062, .062, .066, .080], 'iron', n=7, bone='Spine', cap1='ember')
            s.box((0, 1.38, -.405), (.26, .20, .02), 'grate', bone='Spine')
            for i in range(4):
                s.box((-.09 + .06 * i, 1.38, -.422), (.022, .23, .02), 'iron', bone='Spine')
        if L.get('pack') == 'tank':
            s.paint('tank', 'metal', C(.66, .46, .22), rivets=(8, [.2, .8])); s.paint('gauge', 'glow', L['gem'])
            for x in (-1, 1):
                with s.at((x * .115, 1.22, d * 1.05 + .13)):
                    s.lathe([(.03, -.02), (.095, .03), (.105, .22), (.095, .42), (.03, .48)], 'tank', n=9, bone='Spine')
                s.box((x * .115, 1.44, d * 1.05 + .235), (.045, .20, .012), 'gauge', bone='Spine')
            s.tube(bend([(.12, 1.68, d * 1.05 + .13), (-.10, 1.80, d + .20), (-.30, 1.60, d * .8), (-.36, 1.30, .05)], 6), .024, 'dark', n=5, bone='Spine')

    def bones_body(self):
        s = self.s
        s.tube(bend([(0, 1.02, .03), (0, 1.25, .06), (0, 1.52, .04), (0, 1.80, .02)], 8), [.050 + .014 * (i % 2) for i in range(9)], 'skin', n=6, bone='Spine')
        for y, r in ((1.30, .17), (1.40, .205), (1.50, .215), (1.60, .19)):
            for x in (-1, 1):
                s.tube(bend([(x * .03, y + .02, .06), (x * r, y + .01, .05), (x * r * .95, y - .03, -.09), (x * .04, y - .05, -.155)], 5), [.026, .026, .025, .023, .019, .016], 'skin', n=4, bone='Spine')
        s.tube([(0, 1.62, -.155), (0, 1.44, -.17), (0, 1.32, -.155)], [.034, .030, .012], 'skin', n=5, bone='Spine')
        for x in (-1, 1):
            s.tube([(x * .04, 1.70, -.05), (x * .20, 1.68, -.03)], [.024, .030], 'skin', n=5, bone='Spine')
            s.blob((x * .10, 1.03, .0), (.115, .085, .085), 'skin', n=7, k=4, rot=(0, 0, x * 26), bone='Hips')
        s.paint('rag', 'cloth', self.L['main'], folds=3, fold=.5, patches=True)
        s.sheet(lambda u, v: vec((u - .5) * .34, 1.02 - .42 * v - .05 * math.sin(u * 9) * v, -.10 - .05 * v), 5, 3, .016, 'rag', bone='Hips')
        s.sheet(lambda u, v: vec((u - .5) * .36, 1.02 - .46 * v + .05 * math.sin(u * 11) * v, .11 + .06 * v), 5, 3, .016, 'rag', bone='Hips')
        s.belt((0, 1.03, 0), .175, .125, .055, .012, 'leather', n=10, bone='Hips')

    def legs(self):
        if self.L['outfit'] != 'Bones':
            return super().legs()
        s = self.s
        for x in (-1, 1):
            s.tube([(x * .11, .98, 0), (x * .12, .78, -.01), (x * .125, .56, -.02)], [.036, .026, .044], 'skin', n=5, bone='Hips')
            s.tube([(x * .125, .54, -.02), (x * .13, .32, .01), (x * .13, .11, 0)], [.040, .024, .036], 'skin', n=5, bone='Hips')
            for k in (-1, 0, 1):
                s.tube([(x * .13, .06, -.02), (x * .13 + k * .045, .045, -.13), (x * .13 + k * .06, .015, -.23)], [.030, .024, .008], 'skin', n=4, bone='Hips')

    def do_arm(self, side, x, item):
        if self.L['outfit'] != 'Bones':
            return super().do_arm(side, x, item)
        s, b = self.s, 'Arm' + side
        S, E, W = vec(x * .235, 1.65, 0), vec(x * .30, 1.34, .03), vec(x * .33, 1.06, -.08)
        s.blob(S, .048, 'skin', n=6, k=3, bone=b)
        s.tube([S, (S + E) / 2, E], [.036, .024, .036], 'skin', n=5, bone=b)
        s.tube([E, (W + E) / 2, W], [.034, .022, .030], 'skin', n=5, bone=b)
        d = (W - E) / np.linalg.norm(W - E)
        self.hand(W + d * .055, d, x, b, 'grip' if item != 'None' else 'open'); on = self.grips(side, b, W + d * .075)
        if item != 'None':
            with s.at((0, 0, 0), bone=on):
                getattr(self, 'item_' + item)(W + d * .075, x)

    def beast_tail(self):
        if self.sp not in ('Hollow', 'Skull'):
            super().beast_tail()

    def rejoint(self):
        """Names the joints as the monsters' clips do, and lets the legs (or a robe's sides) swing from the hips."""
        s, old = self.s, self.s.bones
        hx = self.hip * .55
        floater = self.kind == 'Floater'
        leg_y = .92 * beasts.frame(self.sp, self.L['build'])[0]
        new = {'Bob': (None, vec(0, 0, 0)), 'Hips': ('Bob', vec(0, leg_y, 0)), 'Head': ('Hips', old['Head'][1])}
        if floater:
            new['Tail'] = ('Hips', vec(0, leg_y, .02))
        else:
            new['LegL'], new['LegR'] = ('Bob', vec(hx, leg_y, 0)), ('Bob', vec(-hx, leg_y, 0))
            new['ArmL'], new['ArmR'] = ('Hips', old['ArmL'][1]), ('Hips', old['ArmR'][1])
            new.update({j + q: ('Arm' + q, H) for q, H in self.palms.items() for j in ('Palm', 'Item')})
        for i, ws in enumerate(s.w):
            p, out = s.v[i], {}
            for b, w in ws:
                if b == 'Head':
                    t = {'Head': 1.0}
                elif b.startswith(('Arm', 'Item')):
                    t = {'Hips' if floater else b: 1.0}
                elif b == 'Hips' and p[1] < leg_y:
                    k = float(np.clip((leg_y - p[1]) / (leg_y * .28), 0, 1))
                    if floater:
                        t = {'Tail': k, 'Hips': 1 - k}
                    else:
                        k *= .55 if self.skirted else 1
                        r = float(np.clip(.5 + p[0] / .16, 0, 1))
                        t = {'LegL': k * r, 'LegR': k * (1 - r), 'Hips': 1 - k}
                else:
                    t = {'Hips': 1.0}
                for a, q in t.items():
                    out[a] = out.get(a, 0) + q * w
            top = sorted(out.items(), key=lambda e: -e[1])[:2]
            n = sum(e[1] for e in top)
            s.w[i] = [(a, q / n) for a, q in top if q > 1e-3]
        s.bones = new
        s.about = True
        s.size = .88 * {'Tall': 1.08, 'Small': 1.02, 'Elder': .96, 'Hulking': 1.04}.get(self.L['build'], 1.0)
        return s

    # ------------------------------------------------------------ weapons
    def item_SkullStaff(self, H, x):
        s = self.s
        t = self.pole(H, .02, 1.95, .036)
        s.paint('bone', 'plain', C(.90, .86, .72))
        s.blob(t + [0, .12, 0], (.105, .11, .12), 'bone', n=8, k=5)
        s.box(t + [0, .015, -.05], (.10, .07, .09), 'bone', bevel=.014)
        for q in (-1, 1):
            s.blob(t + [q * .045, .13, -.10], (.028, .032, .02), 'gem', n=6, k=2)
            s.spike(t + [q * .07, .20, 0], t + [q * .20, .42, .02], .034, 'horn', n=5, curl=(q * .05, 0, 0))

    def item_Snuffer(self, H, x):
        """His staff ends in a great candle-snuffer, a stolen flame dying under it."""
        s = self.s
        t = self.pole(H, .02, 2.0, .030)
        s.paint('blueflame', 'glow', C(.35, .65, 1), hot=C(.9, 1, 1))
        s.tube(bend([t + [0, -.05, 0], t + [0, .16, -.05], t + [0, .18, -.24], t + [0, .06, -.32]], 5), .024, 'iron', n=5)
        with s.at(t + [0, -.16, -.32]):
            s.lathe([(.125, .0), (.110, .05), (.045, .20), (.02, .25)], 'iron', n=9, cap0='dark')
        self.flame(t + [0, -.36, -.32], .050, .20, 'blueflame')

    def item_Club(self, H, x):
        s = self.s
        d = vec(-x * .05, .86, -.5); d /= np.linalg.norm(d)
        s.tube([H - d * .16, H + d * .08, H + d * .38, H + d * .60, H + d * .66], [.028, .032, .056, .080, .045], 'wood', n=7)
        for i in range(5):
            q = np.cross(d, [math.sin(i * 2.4), .1, math.cos(i * 2.4)]); q /= np.linalg.norm(q)
            p = H + d * (.36 + .05 * i)
            s.spike(p + q * .05, p + q * .13, .018, 'iron', n=4, steps=1)

    def blade(self, H, d, side, long, w, curve_=0.0, guard=.14, mat='steel'):
        s = self.s
        d = np.array(d, float) / np.linalg.norm(d); side = np.array(side, float) / np.linalg.norm(side)
        s.tube([H - d * .14, H + d * .08], .024, 'leather', n=6)
        s.blob(H - d * .16, .034, 'gold', n=6, k=3)
        s.tube([H + d * .09 - side * guard, H + d * .10, H + d * .09 + side * guard], [.016, .028, .016], 'gold', n=5)
        n = 6
        pts = [H + d * (.10 + long * i / n) + side * curve_ * (i / n) ** 2 for i in range(n + 1)]
        s.tube(pts, [w * (1 - .15 * i / n) if i < n - 1 else (w * .72 if i == n - 1 else .001) for i in range(n + 1)], mat, n=4, flat=(1, .24), up=tuple(np.cross(d, side)))
        return d

    def item_Cutlass(self, H, x):
        self.blade(H, (0, .80, -.60), (0, .60, .80), .78, .056, curve_=.16, guard=.09)
        self.s.ringtube(H, .085, .012, 'gold', n=9, k=4, rot=(0, 90, 0), sy=1.1)

    def item_Greatsword(self, H, x):
        s = self.s
        s.paint('darksteel', 'metal', C(.34, .32, .44), rust=C(.2, .14, .22))
        d = self.blade(H, (0, -.88, -.47), (1, 0, 0), .98, .080, guard=.20, mat='darksteel')
        s.gem(H + d * .10, .034, .07, 'gem', n=5)

    def item_Knife(self, H, x):
        self.blade(H, (0, .35, -.94), (1, 0, 0), .30, .030, guard=.05)

    def item_Hook(self, H, x):
        s = self.s
        s.blob(H + [0, .05, .01], (.075, .06, .075), 'brass', n=8, k=3)
        s.tube(bend([H, H + [0, -.13, 0], H + [0, -.24, -.06], H + [0, -.22, -.17], H + [0, -.12, -.17]], 6), [.026, .025, .024, .022, .018, .012, .001], 'steel', n=5)

    def item_Spear(self, H, x):
        s = self.s
        t = self.pole(H, .02, 2.15, .028, knots=False)
        s.slab([(0, -.05), (.055, .05), (.03, .10), (0, .34), (-.03, .10), (-.055, .05)], .034, 'steel', c=t, bulge=.014)
        s.belt(t + [0, -.09, 0], .034, .034, .07, .010, 'trim', n=6)

    def item_LightSpear(self, H, x):
        s = self.s
        t = self.pole(H, .02, 2.10, .028, mat='gold', knots=False)
        s.gem(t + [0, .16, 0], .070, .52, 'gem', n=4)
        for q in (-1, 1):
            s.spike(t + [0, -.02, 0], t + [q * .16, .16, 0], .030, 'gold', n=4)

    def cog(self, r, c, rot=(0, 0, 0)):
        s = self.s
        s.slab([(r * math.sin(k * math.pi / 8) * (1 if k % 2 else .74), r * math.cos(k * math.pi / 8) * (1 if k % 2 else .74)) for k in range(16)], .028, 'gold', c=c, rot=rot, bulge=.008)

    def item_Shield(self, H, x, w=.30, h=.40):
        s, L = self.s, self.L
        s.paint('shield', 'metal', L['main'], brush=.2); s.paint('rimm', 'metal', L['trim'])
        out = [(-w, h * .72), (-w * .5, h * .86), (0, h), (w * .5, h * .86), (w, h * .72), (w * .94, -h * .15), (w * .55, -h * .72), (0, -h * 1.05), (-w * .55, -h * .72), (-w * .94, -h * .15)]
        with s.at(H + [x * .06, .02, -.085], (4, -x * 24, 0)):
            s.slab(out, .05, 'rimm', bulge=.035)
            s.slab([(a * .84, b * .84) for a, b in out], .05, 'shield', c=(0, 0, -.022), bulge=.045)
            self.cog(.10, (0, .03, -.082))
            s.slab([(-.045, .05), (.045, .05), (.0, -.09)], .03, 'rimm', c=(0, .03, -.098))

    def item_TowerShield(self, H, x):
        s, L = self.s, self.L
        s.paint('shield', 'metal', L['main'], rivets=(8, [.08, .92]), brush=.22); s.paint('rimm', 'metal', L['trim'])
        c = vec(H[0] + x * .05, 1.02, H[2] - .13)
        s.sheet(lambda u, v: c + vec((u - .5) * .92, .86 - 1.70 * v, .16 * (2 * u - 1) ** 2 - .05), 6, 4, .055, 'shield', edge='rimm')
        s.sheet(lambda u, v: c + vec((u - .5) * .20, .82 - 1.62 * v, -.085), 1, 3, .03, 'rimm')
        self.cog(.15, c + [0, .12, -.115])

    def item_Mace(self, H, x):
        s = self.s
        d = vec(0, .86, -.5); d /= np.linalg.norm(d)
        s.tube([H - d * .18, H + d * .42], [.024, .026], 'wood', n=6)
        c = H + d * .52
        s.blob(c, .105, 'steel', n=8, k=4)
        for i in range(8):
            a = i * 2.4; y = 1 - 2 * (i + .5) / 8; r = math.sqrt(1 - y * y)
            q = vec(math.cos(a) * r, y, math.sin(a) * r)
            s.spike(c + q * .09, c + q * .185, .032, 'steel', n=4, steps=1)

    def item_Baton(self, H, x):
        s = self.s
        d = vec(0, .80, -.60)
        s.paint('volt', 'glow', C(.45, .85, 1), hot=C(1, 1, 1))
        s.tube([H - d * .15, H + d * .08], .030, 'leather', n=6)
        s.tube([H + d * .08, H + d * .52], [.034, .038], 'steel', n=7)
        for k in range(3):
            s.belt(H + d * (.26 + .10 * k), .040, .040, .030, .008, 'volt', n=7, tilt=(-37, 0, 0))

    def item_Sledge(self, H, x):
        s = self.s
        d = vec(0, .90, -.44)
        s.tube([H - d * .35, H + d * .58], [.030, .032], 'wood', n=6)
        s.box(H + d * .62, (.24, .22, .50), 'iron', rot=(-26, 0, 0), bevel=.040)
        for q in (-1, 1):
            s.box(H + d * .62 + euler(-26, 0, 0) @ vec(0, 0, q * .20), (.27, .25, .05), 'brass', rot=(-26, 0, 0), bevel=.012)

    def item_Drill(self, H, x):
        s = self.s
        s.paint('drill', 'metal', C(.62, .64, .70))
        d = vec(0, -.30, -.95)
        s.tube([H + [0, .10, .22], H + d * .06], [.105, .125], 'iron', n=9)
        s.belt(H + d * .02, .13, .13, .05, .012, 'brass', n=9, tilt=(72, 0, 0))
        n = 7
        s.tube([H + d * (.06 + .60 * i / n) for i in range(n + 1)], [.120 * (1 - i / n) ** .85 + (.018 if i % 2 else 0) * (1 - i / n) + .001 for i in range(n + 1)], 'drill', n=6, twist=260)

    def item_Fist(self, H, x):
        s = self.s
        s.blob(H + [0, -.02, -.02], (.135, .150, .150), 'iron', n=8, k=4, power=2.8)
        for i in (-1, 0, 1):
            s.box(H + [i * .075, -.05, -.15], (.062, .13, .07), 'iron', bevel=.018)
        s.belt(H + [0, .13, 0], .12, .12, .06, .014, 'brass', n=9)

    def item_Knuckles(self, H, x):
        s = self.s
        s.box(H + [0, -.045, -.055], (.21, .075, .07), 'brass', bevel=.016)
        for i in (-1.5, -.5, .5, 1.5):
            s.spike(H + [i * .05, -.055, -.085], H + [i * .055, -.075, -.165], .026, 'brass', n=4, steps=1)

    def item_Dynamite(self, H, x):
        s = self.s
        s.paint('stick', 'paper', C(.82, .16, .12)); s.paint('spark', 'glow', C(1, .7, .2))
        for a, b in ((-.034, 0), (.034, 0), (0, .05)):
            s.tube([H + [a, -.13, b - .03], H + [a, .15, b - .03]], .036, 'stick', n=6)
        s.belt(H + [0, .02, -.014], .078, .068, .035, .006, 'dark', n=8)
        s.tube(bend([H + [0, .15, -.02], H + [.03, .24, -.03], H + [-.01, .32, -.05]], 3), .008, 'dark', n=3)
        s.gem(H + [-.01, .35, -.05], .030, .08, 'spark', n=5)

    def item_Sack(self, H, x):
        s = self.s
        s.paint('sack', 'cloth', C(.62, .50, .32), folds=4, patches=True)
        s.tube(bend([H + [0, .06, 0], H + [x * .02, -.06, .02], H + [x * .07, -.26, .06], H + [x * .08, -.46, .06], H + [x * .07, -.56, .05]], 5), [.07, .045, .13, .19, .17, .04], 'sack', n=8)
        s.belt(H + [x * .015, -.045, .015], .05, .05, .03, .008, 'dark', n=7)

    def item_Ember(self, H, x):
        self.s.paint('flame', 'glow', C(1, .45, .08), cool=C(1, .15, .05))
        self.flame(H + [0, -.09, -.02], .070, .26)

    def item_Lens(self, H, x):
        s = self.s
        s.paint('lens2', 'glass', C(.55, .70, .95), glow=.5)
        s.tube([H + [0, -.10, 0], H + [0, .09, -.02]], .020, 'dark', n=6)
        s.ringtube(H + [0, .20, -.03], .105, .016, 'brass', n=12, k=4)
        s.blob(H + [0, .20, -.03], (.10, .10, .018), 'lens2', n=10, k=3)

    def item_Shovel(self, H, x):
        s = self.s
        t = self.pole(H, .42, 1.95, .028, knots=False)
        s.slab([(-.13, .06), (.13, .06), (.14, -.12), (0, -.30), (-.14, -.12)], .030, 'steel', c=vec(H[0], .40, H[2]), bulge=.02)
        s.tube([t + [-.08, 0, 0], t + [.08, 0, 0]], .022, 'wood', n=5)

    def item_Nozzle(self, H, x):
        s = self.s
        d = vec(0, -.15, -.99)
        s.tube([H - d * .14, H + d * .30], [.036, .044], 'brass', n=8)
        s.tube([H + d * .28, H + d * .36, H + d * .44], [.05, .085, .10], 'iron', n=9, cap1='gem')
        s.tube([H + [0, -.02, 0], H + [0, -.14, .02]], .022, 'dark', n=5)

    def item_GreatWrench(self, H, x):
        s = self.s
        d = vec(0, .88, -.47)
        s.tube([H - d * .40, H + d * .55], [.034, .042], 'steel', n=4, flat=(1.3, .7))
        s.slab([(-.06, -.12), (.06, -.12), (.19, .0), (.16, .20), (.07, .17), (.06, .05), (-.06, .05), (-.07, .17), (-.16, .20), (-.19, .0)], .075, 'steel', c=H + d * .66, rot=(-28, 0, 0))
        s.belt(H + d * .50, .05, .05, .06, .012, 'brass', n=6, tilt=(-28, 0, 0))


def sculpt(name, spec):
    look = LOOKS[spec['id']]
    if isinstance(look, str):       # a villain who is also somebody you've met
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'specs', 'people.json')) as f:
            look = json.load(f)[look]
    f = Fighter(name, look, spec['look']['kind'], spec['school'] == 'Tech')
    f.build()
    return f.rejoint()
