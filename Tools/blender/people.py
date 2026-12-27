"""The world's people, sculpted from their looks (specs/people.json, written by the game's builder).

One body plan, joints where the game's clips expect them (Hips at 1.05 m, Spine, Neck, Head, ShoulderL/ArmL, ShoulderR/ArmR, a Tail,
wings), dressed by outfit, build, hair, beard, hat and what they carry; and a head and hide for each of the peoples: human, kobold,
five kinds of lizardfolk, tortoise, Draconian, minotaur, unicorn. Big heads, big hands, short legs, clothes with some swing to them.
Faces are painted on, eyes first. They face -Z, their left is +X.
"""
import math

import numpy as np

from psxkit.paint import C, mix, noise, ramp, ss
from psxkit.sculpt import Sculpt, bend, curve, euler, hash_name, lerp, vec

import beasts
from beasts import BEASTS, BIRDS, Beasts

HIP = 1.05
NECK = 1.79
LEATHER, DARK, GOLD, STEEL = C(0.40, 0.23, 0.11), C(0.17, 0.12, 0.11), C(0.93, 0.70, 0.22), C(0.52, 0.56, 0.64)
BRASS, IRON, WOOD, PAPER, FUR = C(0.76, 0.55, 0.22), C(0.30, 0.30, 0.35), C(0.52, 0.32, 0.16), C(0.90, 0.83, 0.65), C(0.92, 0.92, 0.95)

# half widths: hips, waist, chest, depth, arm, leg, head size
BUILDS = {
    'Average': (0.205, 0.185, 0.265, 0.170, 0.078, 0.105, 1.16),
    'Slim': (0.180, 0.150, 0.225, 0.145, 0.066, 0.090, 1.13),
    'Stout': (0.300, 0.330, 0.310, 0.265, 0.096, 0.125, 1.20),
    'Tall': (0.190, 0.165, 0.260, 0.160, 0.074, 0.096, 1.12),
    'Small': (0.215, 0.215, 0.225, 0.180, 0.080, 0.110, 1.42),
    'Elder': (0.205, 0.190, 0.235, 0.175, 0.068, 0.095, 1.16),
    'Hulking': (0.270, 0.285, 0.420, 0.265, 0.128, 0.135, 1.16),
}


def dk(c, f=0.3):
    return C(c) * (1 - f) + C(0.10, 0.04, 0.16) * f * 0.5


def lt(c, f=0.3):
    return C(c) + (C(1, 0.97, 0.88) - C(c)) * f


def rich(c, f=1.12):
    """A little more colour than the flat paint had: these are lit as painted things, not coloured blocks."""
    c = C(c); g = c @ np.array([0.3, 0.59, 0.11])
    return np.clip(g + (c - g) * f, 0, 1)


# How an arm carries a thing: LONG ones stand on the ground before it, FRONT ones are held up before the chest. (spellkit.hold adds to them.)
LONG = ['Staff', 'StarStaff', 'IceStaff', 'VineStaff', 'BalanceStaff', 'Halberd', 'Flag', 'Pitchfork']
FRONT = ['Book', 'Ledger', 'OpenBook', 'Mug', 'Candle', 'Scroll', 'Telescope', 'Pan', 'Quill', 'Wand', 'FlameRod', 'SparkRod']


class Person(Beasts):
    def __init__(self, name, look):
        self.L = L = dict(look)
        self.s = s = Sculpt(name)
        self.key = name
        self.h = hash_name(name)
        L['mark'] = dk(L['skin'], .4) if L['mark'][0] < 0 else rich(L['mark'])
        for k in ('skin', 'hair', 'main', 'second', 'trim', 'extra', 'hatColor', 'gem', 'horn', 'eyes'):
            L[k] = rich(L[k])
        L['beardColor'] = L['hair'] if L['beardColor'][0] < 0 else rich(L['beardColor'])
        L['belly'] = lt(L['skin'], 0.45) if L['belly'][0] < 0 else rich(L['belly'])
        L['mane2'] = L['hair'] if L['mane2'][0] < 0 else rich(L['mane2'])
        self.sp = L['species']
        self.fem = L['feminine']
        hip, waist, chest, d, arm, leg, head = BUILDS[L['build']]
        if self.fem and L['build'] != 'Stout':
            waist *= 0.84; chest *= 0.88; hip *= 1.07; arm *= 0.88
        if L['curvy']:
            hip, waist, chest, d = 0.30, 0.205, 0.275, 0.20
        if self.sp == 'Kobold':
            head *= 1.12
        head *= beasts.frame(self.sp, L['build'])[5] * 1.07
        self.hip, self.waist, self.chest, self.d, self.arm, self.leg, self.hs = hip, waist, chest, d, arm, leg, head
        self.sh = chest + arm * 0.45
        self.skirted = L['outfit'] in ('Robe', 'Dress', 'Bark')
        self.neck = vec(0, NECK, 0) if self.sp != 'Draconian' else vec(0, NECK + 0.14, -0.13)
        self.skull = self.neck + (vec(0, -0.060, -0.012) if self.sp != 'Draconian' else 0)      # where the head's shapes start
        self.profile()
        self.paints()
        self.bones()

    def profile(self):
        """The body's outline front and sides, by height: (y, half width, how far forward), torso then skirt."""
        L, w, c, d = self.L, self.waist, self.chest, self.d
        big, hulk = L['build'] == 'Stout' and not L['curvy'], L['build'] == 'Hulking'
        self.b = b = 0.30 if big else (0.10 if hulk else 0.0)
        self.body = [(1.08, max(w, self.hip * 0.94), d * 1.02, b * 0.8), (1.22, w, d * 1.0, b), (1.40, lerp(w, c, 0.62), d * 1.03, b * 0.6 + (0.22 if self.fem else 0.05)),
                     (1.545, c, d * 1.02, 0.26 if self.fem else 0.09), (1.66, c * 0.92, d * 0.86, 0.0), (1.745, c * 0.50, d * 0.62, 0.0)]
        rows = [(y, x, z * (1 + k)) for y, x, z, k in self.body]
        if self.skirted:
            dress = L['outfit'] == 'Dress'
            flare = 1.12 if dress else 1.0
            R, D = max(self.hip * 1.9, 0.42) * flare, max(d * 2.3, 0.38) * flare
            self.skirt_r = R, D
            self.skirt_secs = ([(1.15, w * 1.02, d * 1.02, 0), (1.05, self.hip * 1.18, d * 1.35, 0), (0.82, R * 0.78, D * 0.80, 0.03), (0.45, R * 0.95, D * 0.96, 0.06), (0.07, R, D, 0.09)] if dress else
                               [(1.15, w * 1.02, d * 1.02, 0), (1.03, self.hip * 1.08, d * 1.18, 0), (0.78, lerp(self.hip * 1.2, R, 0.42), lerp(d * 1.3, D, 0.42), 0.02), (0.42, lerp(self.hip, R, 0.80), lerp(d, D, 0.80), 0.05), (0.05, R, D, 0.075)])
            rows = [(y, x * (1 + k), z * (1 + k)) for y, x, z, k in self.skirt_secs[::-1] if y < 1.06] + rows
        else:
            rows = [(0.4, self.hip * 1.05, d * 1.25), (0.95, self.hip * 1.02, d * 1.10)] + rows
        self.rows = np.array(rows)

    def on(self, x, y, out=0.012, back=False):
        """The point on the front (or back) of the body at (x, y), 'out' metres proud of it."""
        rx, rz = np.interp(y, self.rows[:, 0], self.rows[:, 1]), np.interp(y, self.rows[:, 0], self.rows[:, 2])
        if back:
            rz = min(rz, self.d * 1.05) if y > 1.1 else rz
        z = rz * math.sqrt(max(0.0, 1 - min(1.0, abs(x) / rx) ** 2)) + out
        return vec(x, y, z if back else -z)

    # ------------------------------------------------------------ paints and joints
    def paints(self):
        s, L = self.s, self.L
        skin, belly = L['skin'], L['belly']
        animal = self.sp in BEASTS or self.sp in BIRDS or self.sp in ('Cow', 'Ox', 'Toad')
        if self.sp == 'Human':
            s.paint('skin', 'skin', skin)
        elif self.sp in ('Minotaur', 'Unicorn'):
            s.paint('skin', 'fur', skin, belly=belly, freq=34.0)
        elif self.sp == 'Lizard' and L['reptile'] == 1:
            s.paint('skin', 'skin', skin, belly=belly, spots=L['hair'], spotfreq=15.0)
        else:
            s.paint('skin', 'scales', skin, belly=belly, freq=24.0, **(dict(spots=L['hair'], spotfreq=11.0) if self.sp == 'Lizard' and L['reptile'] in (0, 3) else {}))
        s.paint('face', *( ('skin', skin) if self.sp == 'Human' else (s.paints['skin']['kind'], skin)), **({} if self.sp == 'Human' else dict(freq=30.0)))
        s.paint('snout', 'skin', belly)
        self.animal = animal
        s.paint('hair', 'hair', L['hair'], **(dict(color2=L['mane2']) if self.sp == 'Unicorn' else {}))
        s.paint('beard', 'hair', L['beardColor'], strands=7.0)
        main, second, trim, extra = L['main'], L['second'], L['trim'], L['extra']
        self.motif = ('zigzag', 'diamonds', 'waves', 'dots', 'leaves')[self.h % 5]
        s.paint('main', 'cloth', main, brush=0.2)
        s.paint('second', 'cloth', second, brush=0.18)
        s.paint('trim', 'cloth', trim, edge=0.7)
        s.paint('extra', 'cloth', extra, brush=0.2)
        s.paint('extraback', 'cloth', dk(extra, 0.35))
        s.paint('inner', 'plain', dk(main, 0.62), edge=0.0)
        s.paint('leather', 'leather', LEATHER)
        s.paint('boot', 'leather', dk(LEATHER, 0.25) if self.h % 3 else C(0.30, 0.17, 0.13))
        s.paint('dark', 'plain', DARK)
        s.paint('gold', 'metal', GOLD)
        s.paint('steel', 'metal', STEEL)
        s.paint('iron', 'metal', IRON)
        s.paint('brass', 'metal', BRASS)
        s.paint('fur', 'fur', FUR, freq=30.0)
        s.paint('horn', 'wood', L['horn'], grain='t', ga=30.0)
        s.paint('claw', 'plain', lt(L['horn'], 0.25))
        if animal:
            self.coat()
        s.paint('wood', 'wood', WOOD, grain='y')
        s.paint('gem', 'gem', L['gem'])
        s.paint('glow', 'glow', C(1.0, 0.72, 0.28))
        s.paint('paper', 'paper', PAPER, lines=7)
        s.paint('white', 'plain', C(0.97, 0.95, 0.90), brush=0.1)
        s.paint('hat', 'cloth', L['hatColor'], brush=0.22)
        if L['hat'] == 'Hood':
            s.paint('hood', 'cloth', L['hatColor'], folds=2, fold=0.25, trims=[(0.0, 0.10, L['trim'])])
        s.paint('teeth', 'plain', C(0.98, 0.95, 0.84), brush=0.06, edge=0.2)
        s.paint('mouth', 'plain', C(0.42, 0.10, 0.14), brush=0.05, edge=0.0)
        s.paint('eyeball', 'plain', C(0.98, 0.97, 0.93), brush=0.0, edge=0.0)
        s.paint('lid', 'skin' if self.sp in ('Human',) else 'skin', dk(skin, 0.12))

    def bones(self):
        s = self.s
        s.bone('Hips', (0, HIP, 0))
        s.bone('Spine', (0, HIP, 0), 'Hips')
        s.bone('Neck', self.neck, 'Spine')
        s.bone('Head', self.neck, 'Neck')
        for k, x in (('L', 1), ('R', -1)):
            p = (x * self.sh, 1.62, 0)
            s.bone('Shoulder' + k, p, 'Spine')
            s.bone('Arm' + k, p, 'Shoulder' + k)

    @staticmethod
    def spine_w(p):
        k = float(ss(0.95, 1.2, p[1]))
        return [('Hips', 1 - k), ('Spine', k)] if 0 < k < 1 else [('Spine' if k else 'Hips', 1.0)]

    # ------------------------------------------------------------ the whole of them
    def build(self):
        L = self.L
        if L['ghost']:
            self.wisp()
        elif self.skirted:
            self.skirt()
        else:
            self.legs()
        self.torso()
        self.head()
        for k, x in (('R', -1), ('L', 1)):
            self.do_arm(k, x, L['right'] if x < 0 else L['left'])
        self.trappings()
        if self.animal:
            self.beast_tail() if self.sp not in ('Cow', 'Ox', 'Toad') else self.beast_body()
        elif self.sp != 'Human':
            self.beast_body()
        if L['ghost']:
            teal, how = (C(0.62, 0.92, 0.88), .62) if L.get('ghostly') is None else (C(L['ghostly']), .30)

            def haunt(t, names):
                t.rgb[:] = mix(t.rgb, teal * (0.45 + 0.75 * t.rgb.mean(1))[:, None], how)
                t.glow[:] = np.maximum(t.glow, 0.45)
            self.s.decal(haunt)
        beasts.refigure(self)
        s = self.s
        # two marks for the game: where cameras look, and the top of the head or hat
        ex, ey, ez = self.eye_at
        s.bone('Eyes', self.skull + vec(0, ey, ez * .6) * self.hs, 'Head')
        top = max(p[1] for p, w in zip(s.v, s.w) if w and sum(x for b, x in w if b == 'Head') > .9)
        s.bone('Crown', (self.skull[0], min(top, self.skull[1] + 1.15 * self.hs), self.skull[2]), 'Head')
        return s

    # ------------------------------------------------------------ below the belt
    def foot(self, x, bare):
        s, L = self.s, self.L
        r = self.leg
        if bare and self.sp in BIRDS:
            for k in (-1, 0, 1):
                a = math.radians(k * 30)
                d = vec(math.sin(a), 0, -math.cos(a))
                b = vec(x * 1.08, 0.045, -0.01)
                s.tube([b, b + d * 0.12 + [0, 0.012, 0], b + d * 0.23 + [0, -0.018, 0]], [0.036, 0.032, 0.026], 'shin', n=5, bone='Hips')
                s.spike(b + d * 0.22 + [0, -0.012, 0], b + d * 0.31 + [0, -0.038, 0], 0.022, 'claw', n=4, steps=1, bone='Hips')
            s.spike(vec(x * 1.08, 0.045, 0.0), vec(x * 1.08, 0.012, 0.13), 0.030, 'shin', n=5, bone='Hips')
            return
        if bare:
            # Broad three-toed feet, claws forward, like the storm professor's.
            s.blob((x * 1.08, 0.085, -0.05), (r * 1.05, 0.10, 0.17), 'skin', n=8, k=4, shape=lambda p: np.array([p[0] * (1 + 0.35 * max(0, -p[2] / 0.17)), max(p[1], -0.08), p[2]]), bone='Hips', detail=1.1)
            for k in (-1, 0, 1):
                tx = x * 1.08 + k * r * 0.72
                s.blob((tx, 0.055, -0.20 - 0.025 * (k == 0)), (0.042, 0.05, 0.075), 'skin', n=6, k=3, bone='Hips')
                s.spike((tx, 0.055, -0.25 - 0.025 * (k == 0)), (tx, 0.012, -0.335 - 0.03 * (k == 0)), 0.026, 'claw', n=4, bone='Hips')
            return
        mat = 'steel' if L['outfit'] == 'Armor' else 'boot'
        s.blob((x * 1.06, 0.09, -0.075), (r * 0.98, 0.10, 0.205), mat, n=8, k=5, power=2.4, bone='Hips',
               shape=lambda p: np.array([p[0] * (1 + 0.14 * max(0, -p[2] / 0.2)), max(p[1] * (1 + 0.25 * max(0, -p[2] / 0.2)), -0.085), p[2]]))

    def legs(self):
        s, L = self.s, self.L
        out, r = L['outfit'], self.leg
        cloth = {'Overalls': L['main'], 'Armor': C(0.42, 0.40, 0.42)}.get(out, mix(L['second'], C(0.22, 0.19, 0.22), 0.55))
        s.paint('legs', 'cloth', cloth, folds=0, brush=0.24, patches=out == 'Overalls')
        bare = self.sp in ('Draconian', 'Kobold', 'Lizard', 'Toad') or self.sp in BIRDS or (self.sp in BEASTS and out != 'Armor' and (BEASTS[self.sp].get('bare') or self.h % 5 < 2))
        shin = 'shin' if self.sp in BIRDS else 'skin'
        thin = 0.55 if self.sp in BIRDS else 1.0
        s.loft([(0.86, self.hip * 0.72, self.d * 0.80), (0.93, self.hip * 0.98, self.d * 1.02), (1.06, self.hip * 1.0, self.d * 1.03), (1.14, self.waist * 0.98, self.d * 0.98)], 'legs', n=10, bone=self.spine_w, cap1=False)
        for x in (-1, 1):
            hx = self.hip * 0.52 * x
            f = x * max(0.125, self.hip * 0.62)
            knee = vec(lerp(hx, f, 0.5) * 1.03, 0.53, -0.035)
            if bare:
                path = [vec(hx, 0.96, 0), vec(hx * 1.08, 0.74, -0.03), knee + [0, 0.03, -0.02], vec(f, 0.36, 0.045)]
                s.tube(path, [r * 1.22, r * 1.25, r * 1.1, r * 1.12], 'legs', n=8, bone='Hips')
                s.tube([vec(f, 0.40, 0.04), vec(f, 0.22, 0.055), vec(f, 0.09, 0.0)], [r * 0.72 * thin, r * 0.62 * thin, r * 0.78 * thin], shin, n=7 if thin == 1 else 5, bone='Hips')
                s.belt((f, 0.36, 0.045), r * 1.13, r * 1.13, 0.05, 0.012, 'trim', n=8, bone='Hips')
                self.foot(f, True)
                continue
            path = [vec(hx, 0.96, 0), vec(hx * 1.06, 0.76, -0.01), knee, vec(f, 0.34, 0.0)]
            s.tube(path, [r * 1.2, r * 1.16, r * 0.98, r * 0.94], 'legs', n=8, bone='Hips', cap1=False)
            if out == 'Armor':
                s.tube([knee + [0, -0.03, 0], vec(f, 0.32, 0.01), vec(f, 0.12, 0)], [r * 0.98, r * 1.12, r * 0.85], 'steel', n=8, bone='Hips')
                s.blob(knee + [0, 0, -r * 0.55], (r * 0.8, r * 0.85, r * 0.6), 'steel', n=6, k=3, bone='Hips')
            else:
                top = 0.42 if self.h % 2 else 0.36
                s.tube([vec(f, 0.08, 0.0), vec(f, 0.2, 0.01), vec(f, top, 0.0)], [r * 0.88, r * 0.92, r * 1.12], 'boot', n=8, bone='Hips', cap0=False, cap1='inner')
                s.belt((f, top - 0.015, 0.0), r * 1.13, r * 1.13, 0.075, 0.016, 'leather', n=8, bone='Hips')
            self.foot(f, False)
        if out == 'Coat':
            self.coat_tails()
        elif out == 'Tunic':
            s.paint('mainhem', 'cloth', L['main'], folds=5, fold=0.4, trims=[(0.80, 0.95, L['trim'])])
            s.loft([(1.12, self.waist * 1.1, self.d * 1.1), (0.95, self.hip * 1.22, self.d * 1.28), (0.70, self.hip * 1.50, self.d * 1.62)], 'mainhem', n=12, bone='Hips', cap0=False, cap1='inner')
        elif out == 'Armor':
            s.paint('tasset', 'metal', STEEL, trims=[(0.86, 1.0, L['trim'])])
            for k in range(6):
                a = math.radians(30 + 60 * k)
                c = vec(math.sin(a) * self.hip * 1.12, 0.90, -math.cos(a) * self.d * 1.2)
                s.slab([(-0.10, 0.13), (0.10, 0.13), (0.125, -0.10), (0, -0.16), (-0.125, -0.10)], 0.022, 'tasset', c=c, rot=euler(0, -math.degrees(a), 0) @ euler(-14, 0, 0), bulge=0.018, bone='Hips')
            self.tabard()
        elif out == 'Vest':
            s.paint('mainhem', 'cloth', L['main'], trims=[(0.72, 0.95, L['trim'])])
            s.loft([(1.15, self.waist * 1.09, self.d * 1.10), (0.97, self.hip * 1.14, self.d * 1.18)], 'mainhem', n=12, bone=self.spine_w, cap0=False, cap1='inner')

    def tabard(self):
        s, L = self.s, self.L
        s.paint('tabard', 'cloth', L['main'], trims=[(0.90, 0.99, L['trim'])], folds=1.5, fold=0.25)
        w, d = self.waist * 0.72, self.d
        s.sheet(lambda u, v: vec((u - 0.5) * 2 * w * (1 + 0.12 * v), 1.10 - 0.62 * v, -d * 1.12 - 0.16 * v ** 1.2 - 0.02 * math.cos((u - 0.5) * 3)), 3, 4, 0.02, 'tabard', back='inner', bone='Hips')
        s.sheet(lambda u, v: vec((u - 0.5) * 2 * w * (1 + 0.12 * v), 1.10 - 0.60 * v, d * 1.14 + 0.14 * v ** 1.2), 2, 3, 0.02, 'tabard', back='inner', bone='Hips')

    def coat_tails(self):
        s, L = self.s, self.L
        long = L['coatLength']
        bottom = max(0.13, 0.72 - 0.42 * (long - 1) / 0.45 - (0.12 if long <= 1 else 0.0))
        s.paint('tails', 'cloth', L['main'], folds=4, fold=0.42, trims=[(0.90, 0.985, L['trim'])], motif=self.motif if long > 1 else None, motif_at=(0.74, 0.87), motif_color=L['trim'], motif_n=18)
        s.paint('tailedge', 'cloth', L['trim'], edge=0.8)
        gap = 26 if long <= 1 else 20
        flare = 1.55 + 0.35 * (long - 1)

        def p(u, v):
            a = math.radians(gap + (360 - 2 * gap) * u)
            y = lerp(1.14, bottom, v)
            wob = 1 + 0.05 * v * math.sin(u * 5 * math.tau)
            rx = lerp(self.waist * 1.06, self.hip * flare, v ** 0.8) * wob
            rz = lerp(self.d * 1.06, self.d * (flare + 0.35), v ** 0.8) * wob
            return vec(math.sin(a) * rx, y, -math.cos(a) * rz + 0.02 * v)
        s.sheet(p, 14, 4, 0.022, 'tails', back='inner', edge='tailedge', bone=lambda q: self.spine_w(q))

    def skirt(self):
        s, L = self.s, self.L
        out, w, d = L['outfit'], self.waist, self.d
        flare = 1.0 if out == 'Robe' else 1.12
        R, D = max(self.hip * 1.9, 0.42) * flare, max(d * 2.3, 0.38) * flare
        n = 14
        if out == 'Bark':
            s.paint('bark', 'wood', L['skin'], grain='y', ga=26.0, gf=2.0, moss=C(0.36, 0.52, 0.2))
            s.paint('barkdark', 'wood', dk(L['skin'], 0.35), grain='y')
            ripple = lambda f, k: (lambda a, p: p * (1 + f * (0.5 + 0.5 * math.sin(a * 7 + k))))
            s.loft([(0.02, 0.36, 0.33, dict(shape=ripple(0.22, 0))), (0.25, 0.25, 0.23, dict(shape=ripple(0.14, 0.4))), (0.65, 0.205, 0.185, dict(shape=ripple(0.10, 1))), (1.05, w * 1.05, d * 1.05, dict(shape=ripple(0.08, 1.4))), (1.15, w, d)],
                   'bark', n=n, bone=self.spine_w, cap1=False)
            for k in range(6):
                a = k * math.tau / 6 + 0.3
                c, q = vec(math.sin(a), 0, -math.cos(a)), 0.62 + 0.12 * (k % 3)
                s.tube([c * 0.22 + [0, 0.20, 0], c * 0.38 + [0, 0.07, 0], c * q + [0.05 * math.cos(k * 3), 0.015, 0]], [0.10, 0.065, 0.012], 'bark', n=6, bone='Hips')
            return
        hem = L['trim'] if not L['furTrim'] else FUR
        kw = dict(folds=6, fold=0.5, trims=[(0.90, 0.985, hem)])
        if out == 'Robe':
            kw.update(motif=self.motif, motif_at=(0.75, 0.875), motif_color=L['trim'], motif_n=14)
            if not L['apron']:
                kw['seam'] = (0.0, 0.028, L['trim'])
        else:
            kw.update(motif='dots', motif_at=(0.80, 0.885), motif_color=lt(L['trim'], 0.3), motif_n=20)
        s.paint('skirt', 'cloth', L['main'], **kw)

        def fold(k):
            return lambda a, p: p * (1 + k * math.cos(a * 7))
        secs = [(y, a, b, dict(shape=fold(k))) for y, a, b, k in self.skirt_secs]
        s.loft(secs, 'skirt', n=n, bone=self.spine_w, cap0=False, cap1='inner')
        for x in (-0.13, 0.13):
            s.blob((x, 0.055, -D * 0.93), (0.085, 0.065, 0.13), 'boot', n=7, k=3, shape=lambda p: np.array([p[0], max(p[1], -0.05), p[2]]), bone='Hips')

    def wisp(self):
        s, w, d = self.s, self.waist, self.d
        s.paint('wisp', 'cloth', self.L['main'], folds=5, fold=0.5)
        path = [(1.15, 0, w, d), (0.98, 0.0, self.hip * 1.2, d * 1.3), (0.70, 0.02, self.hip * 1.3, d * 1.35), (0.42, 0.10, self.hip * 0.85, d * 0.9), (0.20, 0.24, 0.09, 0.08), (0.10, 0.42, 0.0, 0.0)]
        s.loft([((0.04 * math.sin(k * 1.6), y, z), rx, rz) for k, (y, z, rx, rz) in enumerate(path)], 'wisp', n=10, bone=self.spine_w, cap0=False)

    # ------------------------------------------------------------ from the belt up
    def torso(self):
        s, L = self.s, self.L
        out, w, c, d, sh = L['outfit'], self.waist, self.chest, self.d, self.sh
        n = 12
        shirt = {'Vest': 'second', 'Overalls': 'second', 'Armor': 'steel', 'Bark': 'bark'}.get(out, 'main')
        big = L['build'] in ('Stout',) and not L['curvy']
        hulk = L['build'] == 'Hulking'

        def front(k):
            return lambda a, p: p * [1, 1, 1 + k * max(0, math.cos(a))]
        b = self.b
        secs = [(y, x, z, dict(shape=front(k))) for y, x, z, k in self.body] + [(1.79, 0.105 * (1.35 if hulk else 1), 0.11 * (1.3 if hulk else 1))]
        s.paint('body', *{'main': ('cloth', L['main']), 'second': ('cloth', L['second']), 'steel': ('metal', STEEL), 'bark': ('wood', L['skin'])}[shirt],
                **{'bark': dict(grain='y', ga=26.0, moss=C(0.36, 0.52, 0.2)), 'steel': {}}.get(shirt, dict(folds=3, fold=0.18, fold_from=0)))
        s.loft(secs, 'body', n=n, bone=self.spine_w, cap0=False, cap1=False)
        # a neck
        nw = {'Minotaur': 0.135, 'Unicorn': 0.105, 'Tortoise': 0.095, 'Lizard': 0.09, 'Horse': 0.115, 'Stag': 0.10, 'Weasel': 0.105, 'Bear': 0.15, 'Rhino': 0.17, 'Walrus': 0.18, 'Ox': 0.15, 'Owl': 0.14, 'Badger': 0.13, 'Boar': 0.15, 'Vulture': 0.075, 'Otter': 0.12, 'Toad': 0.15, 'Mole': 0.13, 'Hedgehog': 0.13}.get(self.sp, 0.078 if self.fem else 0.092) * (1.3 if hulk else 1.0)
        if self.sp == 'Draconian':
            s.tube([vec(0, 1.70, 0.02), vec(0, 1.86, 0.0), self.neck + [0, 0.10, 0.0]], [0.12, 0.095, 0.10], 'skin', n=8, bone=lambda p: [('Spine', 1 - float(ss(1.75, 1.95, p[1]))), ('Head', float(ss(1.75, 1.95, p[1])))])
        else:
            s.tube([vec(0, 1.71, 0.01), vec(0, 1.86, -0.005), np.array([0, max(1.90, self.skull[1] + .22 * self.hs), .006])], [nw * 1.12, nw, nw * .86], 'skin', n=8, bone=lambda p: 'Spine' if p[1] < 1.78 else 'Head', cap0=False, cap1=False)       # (right up into the head: no head sits on air)
        fz = lambda y, k=1.0: -(d * (1.05 + b * 0.7) * k)
        if out == 'Vest':
            s.paint('vest', 'cloth', L['main'], trims=[(0.0, 0.05, L['trim'])], brush=0.22)
            s.paint('vestedge', 'cloth', L['trim'])

            def v_(u, v):
                g = lerp(16, 34, v) if not L['apron'] else 14
                a = math.radians(g + (360 - 2 * g) * u)
                y = lerp(1.12, 1.62, v)
                k = curve([(0, max(w, self.hip * 0.94) * 1.07), (0.35, max(w, lerp(w, c, 0.45)) * 1.08), (0.8, c * 1.05), (1, c * 0.86)], v)
                f = 1 + (b * (1 - 0.5 * v) + (0.2 * math.sin(v * 3) if self.fem else 0.08)) * max(0, math.cos(a))
                return vec(math.sin(a) * k, y, -math.cos(a) * d * 1.10 * f)
            s.sheet(v_, 12, 3, 0.022, 'vest', back='inner', edge='vestedge', bone='Spine')
            for k in range(3):
                s.blob(self.on(0.105, 1.21 + k * 0.105, 0.034), 0.021, 'gold', n=5, k=2, bone='Spine')
        elif out == 'Overalls':
            s.paint('bib', 'cloth', L['main'], patches=True, brush=0.24, edge=0.8)
            s.loft([(1.06, max(w, self.hip * 0.94) * 1.05, d * 1.08, dict(shape=front(b * 0.8))), (1.25, w * 1.07, d * 1.07, dict(shape=front(b)))], 'bib', n=12, bone=self.spine_w, cap0=False, cap1=False)
            s.sheet(lambda u, v: self.on((u - 0.5) * 2 * lerp(w * 0.74, w * 0.56, v), lerp(1.20, 1.54, v), 0.018), 3, 3, 0.022, 'bib', bone='Spine')
            for x in (-1, 1):
                s.tube([self.on(x * w * 0.5, 1.51, 0.022), self.on(x * c * 0.48, 1.64, 0.014), vec(x * c * 0.46, 1.745, 0.0), self.on(x * c * 0.36, 1.60, 0.012, True), self.on(x * w * 0.2, 1.22, 0.012, True)], 0.034, 'bib', n=4, flat=(1, 0.36), bone='Spine')
                s.blob(self.on(x * w * 0.5, 1.505, 0.040), 0.022, 'brass', n=5, k=2, bone='Spine')
            s.box(self.on(0, 1.37, 0.034), (w * 0.62, 0.10, 0.02), 'leather', bevel=0.008, bone='Spine')
        elif out == 'Coat':
            s.paint('lapel', 'cloth', L['second'] if L['second'].sum() > 0.25 else L['trim'], edge=0.85)
            for x in (-1, 1):
                # a broad lapel turned back from the opening, notched at the top
                s.sheet(lambda u, v, x=x: self.on(x * (lerp(0.012, 0.062, v) + u * curve([(0, 0.012), (0.4, 0.075), (0.72, 0.120), (0.76, 0.085), (0.86, 0.125), (1, 0.085)], v)), lerp(1.25, 1.735, v), 0.030 + 0.010 * u), 2, 6, 0.018, 'lapel', bone='Spine')
                for k in range(2 + (L['coatLength'] > 1)):
                    s.blob(self.on(x * 0.075, 1.235 + 0.09 * k, 0.016), 0.021, 'gold', n=5, k=2, bone='Spine')
            s.sheet(lambda u, v: self.on((u - 0.5) * 2 * lerp(0.02, 0.075, v), lerp(1.27, 1.74, v), 0.013), 2, 4, 0.012, 'white' if L['second'].sum() > 1.6 else 'second', bone='Spine')
        elif out == 'Armor':
            s.paint('plate', 'metal', lt(STEEL, 0.12), trims=[(0.0, 0.07, L['trim']), (0.90, 1.0, L['trim'])])
            s.loft([(1.20, w * 1.10, d * 1.12), (1.38, c * 1.0, d * 1.30, dict(shape=front(0.12))), (1.55, c * 1.05, d * 1.22, dict(shape=front(0.14))), (1.67, c * 0.86, d * 0.98)], 'plate', n=12, bone='Spine', cap0='dark', cap1='dark')
            s.sheet(lambda u, v: vec((u - 0.5) * 2 * w * 0.66, lerp(1.56, 1.12, v), -d * (1.46 - 0.30 * v) - 0.012 + 0.07 * (2 * u - 1) ** 2), 3, 2, 0.018, 'main', bone='Spine')
            s.slab([(0, 0.085), (0.03, 0.03), (0.075, 0.02), (0.035, -0.015), (0.045, -0.075), (0, -0.04), (-0.045, -0.075), (-0.035, -0.015), (-0.075, 0.02), (-0.03, 0.03)], 0.018, 'trim', c=(0, 1.38, -d * 1.42 - 0.02), bone='Spine')
        elif out in ('Robe', 'Dress') and not L['apron']:
            s.sheet(lambda u, v: self.on((u - 0.5) * 0.10, lerp(1.12, 1.76, v), 0.012), 1, 5, 0.014, 'trim', bone=self.spine_w)
        # ---- belt
        if out not in ('Bark',):
            by, bw, bd = (1.145, max(w, self.hip * 0.9) * 1.09, d * 1.12) if not L['curvy'] else (1.20, w * 1.09, d * 1.12)
            s.loft([((0, by - 0.036, 0), bw, bd, dict(shape=front(b))), ((0, by - 0.030, 0), bw + 0.012, bd + 0.012, dict(shape=front(b))), ((0, by + 0.030, 0), bw + 0.012, bd + 0.012, dict(shape=front(b))), ((0, by + 0.036, 0), bw, bd, dict(shape=front(b)))],
                   'leather', n=12, bone='Spine', cap0=False, cap1=False)
            z = -(bd * (1 + b) + 0.02)
            if not L['apron']:
                s.box((0, by, z), (0.115, 0.095, 0.024), 'gold', bevel=0.012, bone='Spine')
                s.box((0, by, z - 0.012), (0.055, 0.04, 0.016), 'dark', bone='Spine')
                if self.h % 3 != 1 and not self.skirted or out == 'Robe':
                    x = -1 if self.h % 2 else 1
                    s.box((x * bw * 0.80, by - 0.09, -bd * 0.66), (0.115, 0.13, 0.075), 'leather', rot=(0, -x * 38, 0), bevel=0.02, bone='Spine')
                    s.box((x * bw * 0.835, by - 0.055, -bd * 0.70), (0.125, 0.05, 0.085), 'boot', rot=(0, -x * 38, 0), bevel=0.016, bone='Spine')

    # ------------------------------------------------------------ arms, hands and what's in them
    def do_arm(self, side, x, item):
        s, L = self.s, self.L
        long = item in LONG
        front = item in FRONT
        sh, r, out = self.sh, self.arm, L['outfit']
        S = vec(x * (sh - r * 0.35), 1.625, 0.0)
        I = vec(x * (sh - r * 1.9), 1.655, 0.0)        # the sleeve starts inside the chest and rounds over the shoulder
        if long:
            E, W = vec(x * (sh + 0.115), 1.30, 0.03), vec(x * (sh + 0.165), 1.15, -0.27)
        elif front:
            E, W = vec(x * (sh + 0.10), 1.31, 0.0), vec(x * (sh - 0.02), 1.27, -0.33)
        else:
            E, W = vec(x * (sh + 0.115), 1.30, 0.035), vec(x * (sh + 0.15), 1.02, -0.05)
        bone = 'Arm' + side

        def wt(p):
            k = float(ss(0.02, 0.16, np.linalg.norm(p - S)))
            return [('Spine', 1 - k), (bone, k)]
        robe = out in ('Robe',) or (out == 'Dress' and not L['apron'])
        sleeve = {'Vest': 'second', 'Overalls': 'second', 'Armor': 'steel', 'Bark': 'bark'}.get(out, 'main')
        A = S + (E - S) * 0.5
        dirw = (W - E) / np.linalg.norm(W - E)
        if robe:
            s.paint('sleeve', 'cloth', L['main'], folds=3, fold=0.45, trims=[(0.88, 0.99, L['trim'] if not L['furTrim'] else FUR)], motif=self.motif, motif_at=(0.74, 0.86), motif_color=L['trim'], motif_n=9)
            drop = vec(0, -0.05, 0)
            s.tube([I, S, A, E, E + (W - E) * 0.55 + drop * 0.6, W + dirw * 0.01 + drop], [r * 1.0, r * 1.26, r * 1.18, r * 1.25, r * 1.7, r * 2.15], 'sleeve', n=8, bone=wt, cap0=False, cap1='inner')
            s.tube([W - dirw * 0.12, W + dirw * 0.03], [r * 0.72, r * 0.62], 'skin' if not L['gloves'] else 'leather', n=6, bone=bone, cap0=False)
        else:
            rolled = out in ('Vest', 'Overalls') and self.h % 4 != 0
            if out == 'Dress':
                s.blob(S + (E - S) * 0.28, (r * 1.75, r * 1.7, r * 1.7), 'main', n=8, k=4, bone=wt)
            s.tube([I, S, A, E, E + (W - E) * (0.35 if rolled else 0.96)], [r * 1.0, r * 1.24, r * 1.16, r * 1.05, r * 1.1], sleeve, n=8, bone=wt, cap0=False)
            if rolled:
                s.tube([E + (W - E) * 0.22, E + (W - E) * 0.42], [r * 1.24, r * 1.22], sleeve, n=8, bone=bone)
                s.tube([E + (W - E) * 0.3, E + (W - E) * 0.55, W + dirw * 0.02], [r * 0.92, r * 0.95, r * 0.7], 'skin', n=7, bone=bone, cap0=False)
            elif out != 'Bark':
                cuff = 'fur' if L['furTrim'] else ('trim' if out in ('Coat', 'Tunic', 'Armor') else 'leather')
                s.tube([W - dirw * 0.115, W - dirw * 0.055, W + dirw * 0.0], [r * 1.12, r * (1.62 if L['furTrim'] else 1.42), r * (1.62 if L['furTrim'] else 1.5)], cuff, n=8, bone=bone, cap0=False, cap1='inner')
            if out == 'Armor':
                s.blob(S + vec(x * 0.045, 0.02, 0), (r * 2.0, r * 1.75, r * 2.0), 'plate', n=8, k=4, rot=(0, 0, -x * 20), bone=wt)
                s.belt(S + vec(x * 0.075, -0.075, 0), r * 1.8, r * 1.8, 0.03, 0.012, 'trim', n=8, tilt=(0, 0, x * 25), bone=bone)
        self.hand(W + dirw * 0.055, dirw, x, bone, 'grip' if item != 'None' else 'open')
        H = W + dirw * 0.075; on = self.grips(side, bone, H)
        if item != 'None':
            with s.at((0, 0, 0), bone=on):
                getattr(self, 'item_' + item)(H, x)

    def grips(self, side, bone, H):
        """The joint that what's in a hand hangs on. H: where the hand has it."""
        return bone

    def hand(self, H, d, x, bone, how):
        """Big cartoon hands: a palm, three fingers and a thumb."""
        s, L = self.s, self.L
        m = 'leather' if L['gloves'] else 'skin'
        r = 0.062 * (1.35 if L['build'] == 'Hulking' else 1.0) * (0.9 if self.fem else 1.0) * (1.12 if self.sp != 'Human' else 1.0)
        # frame: d along the fingers, k towards the knuckles' back (outwards), q across the palm
        k = vec(x, 0.15, 0); k -= d * np.dot(k, d); k /= np.linalg.norm(k)
        q = np.cross(d, k)
        s.tube([H - d * r * 1.1, H - d * r * 0.2, H + d * r * 0.85], [r * 0.78, r * 1.12, r * 1.02], m, n=6, flat=(1.0, 0.72), up=tuple(k), bone=bone, detail=1.3)
        claws = (self.sp in ('Draconian', 'Lizard', 'Kobold', 'Mole', 'Bear', 'Badger') or self.sp in BIRDS) and not L['gloves']
        for i in (-1, 0, 1):
            a = H + d * r * 0.75 + q * i * r * 0.66
            if how == 'grip':
                path = [a, a + d * r * 0.55 - k * r * 0.35, a + d * r * 0.35 - k * r * 1.15]
            else:
                path = [a, a + d * r * 0.85 - k * r * 0.10, a + d * r * 1.55 - k * r * 0.62]
            s.tube(path, [r * 0.40, r * 0.38, r * 0.27], m, n=4, phase=0.5, bone=bone, detail=1.2, cap0=False)
            if claws:
                t = path[-1]; s.spike(t, t + (path[-1] - path[-2]) * 0.9, r * 0.24, 'claw', n=4, steps=1, bone=bone)
        fwd = vec(0, 0, -1); fwd = fwd - d * np.dot(fwd, d); fwd = fwd / (np.linalg.norm(fwd) + 1e-9)
        t0 = H - d * r * 0.1 + fwd * r * 0.75
        s.tube([t0, t0 + fwd * r * 0.55 + d * r * 0.45, t0 + fwd * r * (0.2 if how == 'grip' else 0.6) + d * r * 1.15 - k * r * 0.6], [r * 0.42, r * 0.38, r * 0.27], m, n=4, phase=0.5, bone=bone, detail=1.2, cap0=False)

    # ------------------------------------------------------------ capes, scarves, straps
    def trappings(self):
        s, L = self.s, self.L
        w, c, d, sh = self.waist, self.chest, self.d, self.sh
        big = 0.30 if L['build'] == 'Stout' and not L['curvy'] else (0.10 if L['build'] == 'Hulking' else 0)
        if L['cape'] or L['starMantle']:
            col = L['second'] if L['starMantle'] else L['extra']
            s.paint('cape', 'cloth', col, folds=5, fold=0.5, trims=[(0.93, 1.0, GOLD if L['starMantle'] else L['trim'])], **(dict(motif='stars', motif_color=GOLD) if L['starMantle'] else dict(motif=self.motif, motif_at=(0.83, 0.92), motif_color=L['trim'], motif_n=11)))
            s.paint('lining', 'cloth', dk(col, 0.4) if not L['starMantle'] else C(0.14, 0.16, 0.34))

            def cape(u, v):
                a = math.radians(lerp(78, 282, u))
                y = lerp(1.73, 0.20, v ** 0.92)
                rx = lerp(c * 0.80, c * 1.28 + 0.12, min(1, v * 2.4) ** 0.7) * (1 + 0.05 * v * math.sin(u * 5 * math.tau))
                rz = d * 0.85 + 0.05 + 0.26 * v ** 0.8 + 0.035 * v * math.sin(u * 5 * math.tau)
                return vec(math.sin(a) * rx, y, -math.cos(a) * rz * (1.0 if math.cos(a) < 0 else 0.55))
            s.sheet(cape, 12, 6, 0.022, 'cape', back='lining', bone=lambda p: self.spine_w(p + [0, 0.25, 0]))
            s.loft([(1.60, sh * 1.18, d * 1.22), (1.70, c * 0.86, d * 1.0), (1.765, 0.155, 0.145)], 'cape' if not L['starMantle'] else 'cape', n=12, bone='Spine', cap0='lining', cap1=False)
            s.gem((0, 1.665, -d * 1.02 - 0.02), 0.036, 0.075, 'gem', n=6, rot=(90, 0, 0), bone='Spine')
        if L['sash']:
            z = lambda y: -d * (1.12 + big) - 0.022
            s.paint('sash', 'cloth', L['extra'], trims=[(0.0, 0.06, L['trim']), (0.94, 1.0, L['trim'])], brush=0.16)
            o = 0.042 if L['outfit'] == 'Coat' else 0.020
            pts = [vec(sh * 0.72, 1.70, -0.02), self.on(c * 0.62, 1.60, o), self.on(c * 0.30, 1.48, o), self.on(0.0, 1.35, o), self.on(-w * 0.40, 1.24, o), self.on(-w * 0.82, 1.15, o), vec(-w * 1.12, 1.08, 0.02)]
            s.tube(bend(pts, 6), 0.062, 'sash', n=4, flat=(1, 0.26), phase=0.5, up=(0.6, 1, 0), bone='Spine')
            s.tube([vec(-w * 1.10, 1.10, -0.02), vec(-w * 1.28, 0.92, -0.05), vec(-w * 1.42, 0.70, -0.03)], [0.045, 0.07, 0.085], 'sash', n=4, flat=(1, 0.25), phase=0.5, bone='Hips')
        if L['apron']:
            s.paint('apron', 'cloth', L['extra'], folds=2.5, fold=0.28, trims=[(0.93, 0.975, dk(L['extra'], 0.25))])
            y1 = 0.42 if self.skirted else 0.62
            R = max(d * 2.3, 0.38) * (1.12 if L['outfit'] == 'Dress' else 1.0) if self.skirted else d * 1.45
            s.sheet(lambda u, v: self.on((u - 0.5) * 2 * lerp(w * 0.86, w * 1.12 + 0.05, v), lerp(1.16, y1, v), 0.030), 5, 5, 0.018, 'apron', bone=self.spine_w)
            o = 0.036 if L['outfit'] == 'Vest' else 0.020
            s.sheet(lambda u, v: self.on((u - 0.5) * 2 * lerp(w * 0.68, w * 0.50, v), lerp(1.17, 1.52, v), o), 3, 4, 0.018, 'apron', bone='Spine')
            for x in (-1, 1):
                s.tube([self.on(x * w * 0.46, 1.51, o), self.on(x * c * 0.40, 1.65, 0.014), vec(x * 0.11, 1.765, 0.02)], 0.018, 'apron', n=4, flat=(1, 0.5), bone='Spine')
        if L['badge']:
            s.slab([(0.052 * math.sin(k * math.pi / 5) * (1 if k % 2 == 0 else 0.5), 0.052 * math.cos(k * math.pi / 5) * (1 if k % 2 == 0 else 0.5)) for k in range(10)], 0.014, 'gold', c=self.on(0.125, 1.50, 0.040), bulge=0.008, bone='Spine')
        if L['satchel']:
            o = 0.040 if L['outfit'] in ('Coat', 'Vest') else 0.018
            pts = [vec(-sh * 0.58, 1.72, 0.0), self.on(-c * 0.42, 1.60, o), self.on(-0.02, 1.42, o), self.on(w * 0.45, 1.27, o), self.on(w * 0.85, 1.16, o), vec(w * 1.18, 1.02, -0.02)]
            s.tube(bend(pts, 6), 0.026, 'leather', n=4, flat=(1, 0.5), up=(0.6, 1, 0), bone='Spine')
            s.box((w * 1.22 + 0.06, 0.92, 0.0), (0.12, 0.23, 0.29), 'leather', rot=(0, 0, 6), bevel=0.03, bone='Hips')
            s.box((w * 1.24 + 0.085, 0.965, 0.0), (0.12, 0.15, 0.30), 'boot', rot=(0, 0, 6), bevel=0.03, bone='Hips')
            s.box((w * 1.24 + 0.15, 0.90, 0.0), (0.02, 0.05, 0.05), 'gold', bone='Hips')
            s.tube([(w * 1.22 + 0.05, 1.0, -0.07), (w * 1.22 + 0.06, 1.16, -0.09)], 0.026, 'paper', n=6, bone='Hips')
        if L['highCollar']:
            s.paint('collar', 'cloth', L['main'] if L['trim'].sum() > 1.4 else L['trim'], trims=[(0.80, 1.0, L['trim'])])
            s.sheet(lambda u, v: (lambda a: vec(math.sin(a) * lerp(0.135, 0.225, v), lerp(1.70, 1.90 + 0.05 * max(0, -math.cos(a)), v), -math.cos(a) * lerp(0.13, 0.22, v) + 0.01))(math.radians(38 + 284 * u)), 9, 2, 0.02, 'collar', back='trim', bone='Spine')
        if L['furTrim']:
            s.loft([(1.60, c * 0.95, d * 1.22), (1.64, c * 1.05, d * 1.42), (1.73, c * 0.86, d * 1.28), (1.79, 0.15, 0.16)], 'fur', n=11, bone='Spine', cap0=False, cap1=False)
        if L['scarf']:
            s.paint('scarf', 'cloth', L['extra'], stripes=dk(L['extra'], 0.3), stripe_way='along', stripe_n=7)
            s.ringtube((0, 1.775, 0.0), 0.135, 0.058, 'extra', n=10, k=5, rot=(90, 0, 0), bone='Spine')
            s.tube(bend([vec(0.06, 1.74, -0.15), vec(0.10, 1.58, -d * 1.05 - 0.05), vec(0.12, 1.38, -d * 1.2 - 0.03), vec(0.14, 1.22, -d * 1.2)], 4), [0.045, 0.055, 0.06, 0.065, 0.07], 'scarf', n=4, flat=(1, 0.32), phase=0.5, bone='Spine')
        if L['epaulettes']:
            for x in (-1, 1):
                s.blob((x * sh * 0.95, 1.69, 0), (0.115, 0.035, 0.11), 'gold', n=8, k=3, rot=(0, 0, -x * 14), bone='Spine')
                for k in range(6):
                    a = math.radians(-20 + 40 * k)
                    p = vec(x * (sh * 0.95 + 0.10 * math.cos(a)), 1.675 - 0.02, -0.10 * math.sin(a))
                    s.tube([p, p + [x * 0.012, -0.075, 0]], [0.018, 0.012], 'gold', n=4, bone='Arm' + ('L' if x > 0 else 'R'))
        if L['stony']:
            s.paint('stone', 'stone', C(0.46, 0.43, 0.44), moss=C(0.36, 0.5, 0.25))
            for x in (-1, 1):
                rng = np.random.default_rng(5 + x)
                s.blob((x * sh, 1.68, 0), (0.21, 0.17, 0.19), 'stone', n=7, k=4, shape=lambda p: p * (0.85 + 0.3 * rng.random()), bone='Spine', crease=20)
                for k in range(2):
                    s.gem((x * (sh - 0.06 + 0.12 * k), 1.85 + 0.03 * k, 0.03 - 0.07 * k), 0.045, 0.24 - 0.05 * k, 'gem', n=5, rot=(0, 20 * k, -x * (8 + 22 * k)), bone='Spine')

    # ------------------------------------------------------------ heads
    def head(self):
        s, L = self.s, self.L
        with s.at(self.skull, scale=self.hs, bone='Head', detail=1.75):
            {**{k: self.head_beast for k in BEASTS}, **{k: self.head_bird for k in BIRDS}, 'Ox': self.head_minotaur, 'Cow': self.head_minotaur}.get(self.sp, None or (lambda: getattr(self, 'head_' + self.sp.lower())()))()
            if L['spectacles']:
                ex, ey, ez = self.eye_at
                for x in (-1, 1):
                    s.ringtube((x * ex, ey, ez - 0.035), 0.066, 0.009, 'gold', n=10, k=4, rot=(0, 0, 0))
                    s.tube([(x * (ex + 0.066), ey, ez - 0.03), (x * 0.235, ey + 0.01, 0.0)], 0.007, 'gold', n=3)
                s.tube([(-ex + 0.062, ey + 0.012, ez - 0.036), (0, ey + 0.022, ez - 0.045), (ex - 0.062, ey + 0.012, ez - 0.036)], 0.008, 'gold', n=4)
            if L['goggles']:
                y = 0.395 if self.sp == 'Human' else 0.43
                s.paint('lens', 'glass', C(0.35, 0.62, 0.72), glow=0.15)
                s.belt((0, y, 0.015), 0.236, 0.246, 0.05, 0.008, 'leather', n=12, tilt=(-6, 0, 0))
                for x in (-1, 1):
                    with s.at((x * 0.088, y + 0.012, -0.215), (62, -x * 14, 0)):
                        s.lathe([(0.055, 0.045), (0.074, 0.02), (0.074, -0.03), (0.056, -0.036)], 'brass', n=9, cap0=False, cap1='lens')
            self.hat()

    def features(self, eyes, mouth=None, blush=0.0, wrinkles=False, lashes=False, brow=None, white=C(0.99, 0.98, 0.94)):
        """Paints a face: eyes [(x, y, half width, half height)], looking out along -Z, in the head's own measure."""
        L, at, k = self.L, np.array(self.neck, float), self.hs
        iris = L['eyes'] if L['eyes'].sum() > 0.35 else (C(0.33, 0.20, 0.10), C(0.18, 0.36, 0.62), C(0.22, 0.45, 0.25), C(0.40, 0.28, 0.14))[self.h // 7 % 4]
        skin = L['skin']
        lip = C(0.72, 0.22, 0.22) if self.fem else dk(mix(skin, C(0.6, 0.2, 0.15), 0.5), 0.2)

        def paint_face(t, names):
            on = np.isin(t.mat, [names.index(n) for n in ('face', 'snout') if n in names])
            q = (t.P - at) / k
            f = on & (t.N[:, 2] < 0.05)
            if blush:
                for x in (-1, 1):
                    m = f * np.clip(1 - np.hypot((q[:, 0] - x * 0.135) / 0.062, (q[:, 1] - 0.165) / 0.042), 0, 1)
                    t.rgb[:] = mix(t.rgb, C(0.93, 0.40, 0.36), np.round(m * 4) / 4 * blush)
            if wrinkles:
                for x in (-1, 1):
                    for j in range(2):
                        m = f & (np.abs(q[:, 1] - 0.205 + 0.022 * j - 0.25 * (np.abs(q[:, 0]) - 0.08) ** 2 * 10) < 0.006) & (np.abs(q[:, 0] - x * 0.085) < 0.045)
                        t.rgb[m] = t.rgb[m] * 0.72
            for (ex, ey, ew, eh) in eyes:
                for x in (-1, 1):
                    u, v = (q[:, 0] * x - ex) / ew, (q[:, 1] - ey) / eh
                    r = np.hypot(u, v)
                    sock = f & (r < 1.26) & (r >= 1.0)
                    t.rgb[sock] = mix(t.rgb[sock], dk(skin, 0.7), np.where(v[sock] > 0.15, 0.85, 0.12))
                    eye = f & (r < 1.0)
                    t.rgb[eye] = white * np.where(v[eye] > 0.45, 0.80, 1.0)[:, None]
                    iu, iv = u + 0.10, v + 0.02
                    ir = np.hypot(iu * ew, iv * eh) / min(ew, eh)
                    t.rgb[eye & (ir < 0.86)] = dk(iris, 0.5)
                    t.rgb[eye & (ir < 0.76)] = iris
                    t.rgb[eye & (ir < 0.76) & (iv < -0.12)] = lt(iris, 0.42)
                    t.rgb[eye & (ir < 0.46)] = C(0.05, 0.03, 0.07)
                    t.rgb[eye & (np.hypot(iu * x + 0.26, iv - 0.36) < 0.27)] = C(1, 1, 1)
                    if L['glowEyes']:
                        t.rgb[eye & (ir < 0.9)] = lt(iris, 0.6); t.glow[eye] = 0.9
                    if lashes:
                        t.rgb[f & (r > 0.98) & (r < 1.3) & (v > 0.12)] = C(0.13, 0.07, 0.10)
                        t.rgb[f & (np.abs(v - 0.62 - (u - 0.8) * 0.8) < 0.18) & (u > 0.7) & (u < 1.45)] = C(0.13, 0.07, 0.10)
                        lidc = f & (r > 1.28) & (r < 1.75) & (v > 0.35)
                        t.rgb[lidc] = mix(t.rgb[lidc], L['trim'], 0.35)
            if mouth:
                my, mw, bendy, open_ = mouth
                c = my + bendy * (q[:, 0] / mw) ** 2 * 0.022
                w_ = np.abs(q[:, 0]) < mw
                if open_:
                    m = f & w_ & (q[:, 1] < c + 0.004) & (q[:, 1] > c - 0.034 * (1 - (q[:, 0] / mw) ** 2))
                    t.rgb[m] = C(0.36, 0.08, 0.12)
                    t.rgb[m & (q[:, 1] > c - 0.012)] = C(0.98, 0.95, 0.88)
                m = f & w_ & (np.abs(q[:, 1] - c) < 0.0075)
                t.rgb[m] = lip * (0.75 if not self.fem else 0.95)
                if self.fem:
                    m = f & (np.abs(q[:, 0]) < mw * 0.62) & (np.abs(q[:, 1] - c + 0.004) < 0.017 * (1 - (q[:, 0] / mw / 0.62) ** 2) + 0.002)
                    t.rgb[m] = lip
                    t.rgb[m & (np.abs(q[:, 1] - c) < 0.004)] = lip * 0.6
                m = f & (np.abs(q[:, 0]) < mw * 0.7) & (np.abs(q[:, 1] - c + 0.034) < 0.008)
                t.rgb[m] = t.rgb[m] * 0.84
        self.s.decal(paint_face)

    def head_human(self):
        s, L = self.s, self.L
        fem, old, kid, hulk = self.fem, L['build'] == 'Elder' or L['hair'].min() > 0.55 and L['build'] != 'Slim', L['build'] == 'Small', L['build'] == 'Hulking'
        jaw = 0.90 if fem else (1.14 if hulk else 1.0)
        fat = 1.08 if L['build'] == 'Stout' else 1.0
        P = 2.25 if fem or kid else 2.5
        z = -0.012
        s.loft([((0, -0.055, 0.02), 0.080, 0.085), ((0, 0.0, -0.015 + z), 0.115 * jaw, 0.125), ((0, 0.035, -0.035 + z), 0.150 * jaw * fat, 0.175), ((0, 0.095, -0.022 + z), 0.197 * jaw * fat, 0.212), ((0, 0.175, -0.008 + z), 0.222 * fat, 0.226),
                ((0, 0.255, 0.004), 0.228, 0.232), ((0, 0.335, 0.008), 0.226, 0.232), ((0, 0.415, 0.012), 0.200, 0.212), ((0, 0.475, 0.018), 0.130, 0.145), ((0, 0.505, 0.02), 0.0, 0.0)], 'face', n=14, power=P, cap0=False)
        self.eye_at = (0.082, 0.262, -0.226)
        # nose
        k = self.h // 11 % 4
        if fem or kid:
            s.tube([(0, 0.235, -0.225), (0, 0.185, -0.262), (0, 0.160, -0.236)], [0.014, 0.027, 0.012], 'face', n=5)
        else:
            nl, nr = ((0.055, 0.044), (0.075, 0.036), (0.045, 0.056), (0.085, 0.046))[k]
            s.tube([(0, 0.285, -0.226), (0, 0.215, -0.236 - nl * 0.6), (0, 0.165, -0.232 - nl), (0, 0.140, -0.222)], [0.017, 0.026, nr, 0.018], 'face', n=6, flat=(1.05, 0.9))
        for x in (-1, 1):
            s.blob((x * 0.232, 0.225, 0.012), (0.030, 0.062, 0.044), 'face', n=6, k=3, rot=(0, -x * 18, -x * 8))
            # brows: chunks of hair, tilted by temper
            t = math.radians(-L['brows'] * 1.6)
            a, b = vec(x * 0.030, 0.342 + math.sin(t) * 0.055, -0.240), vec(x * 0.135, 0.348 - math.sin(t) * 0.030, -0.208)
            s.tube([a, (a + b) / 2 + [0, 0.012, -0.012], b], [0.014, 0.020, 0.008] if fem else [0.020, 0.027, 0.012], 'hair' if L['hairStyle'] != 'Bald' or not L['beard'] else 'beard', n=4)
        big = 1.12 if kid or fem else 1.0
        smile = 1.0 if L['brows'] < -3 else (-0.8 if L['brows'] > 5 else 0.45)
        self.features([(0.084, 0.258, 0.044 * big, 0.056 * big * (0.84 if old else 1.0))], mouth=None if L['beard'] == 'Long' and False else (0.092, 0.075 if not kid else 0.065, smile, L['brows'] < -5 or kid),
                      blush=0.55 if (fem or kid or L['build'] == 'Stout') else 0.3, wrinkles=old, lashes=fem)
        self.hair(); self.beard()

    def cap(self, front=0.475, side=0.30, back=0.03, grow=1.07, mat='hair', n=14, top=0.525):
        """Hair lying on the skull: from a hairline (front, over the ears, nape) up to the crown."""
        s = self.s
        line = lambda a: lerp(lerp(side, front, max(0, math.cos(a)) ** 0.7), back, max(0, -math.cos(a)) ** 0.6)
        prof = [(0.0, 0.150), (0.10, 0.210), (0.18, 0.226), (0.26, 0.231), (0.34, 0.229), (0.42, 0.203), (0.48, 0.133), (0.51, 0.02)]
        rs = []
        for v in np.linspace(0, 1, 5):
            r = []
            for j in range(n):
                a = j / n * math.tau
                y0 = line(a)
                y = lerp(y0, top, v)
                m = curve(prof, max(0.0, min(0.51, y - (top - 0.505) * v))) * grow + 0.008
                r.append((math.sin(a) * m, y if v < 1 else top, -math.cos(a) * m * 1.03 + 0.012) if v < 1 else (0, top, 0.015))
            rs.append(r)
        s.rings(rs, mat, cap0=False, cap1=False)

    def hair(self, cap=True):
        s, L = self.s, self.L
        st, hat = L['hairStyle'], L['hat']
        if st == 'Bald':
            return
        covered = hat not in ('None', 'Circlet', 'Laurel', 'FlowerCrown')
        fem = self.fem
        if st == 'Wild':
            if cap:
                self.cap(0.455, 0.27, 0.02, 1.10)
            rng = np.random.default_rng(self.h % 1000)
            for i in range(9 if covered else 15):
                a = math.radians(50 + 260 * i / (8 if covered else 14)) if covered else rng.uniform(0, math.tau)
                e = math.radians(rng.uniform(-10, 25)) if covered else math.radians(rng.uniform(5, 78))
                d = vec(math.sin(a) * math.cos(e), math.sin(e), -math.cos(a) * math.cos(e))
                p = vec(0, 0.29, 0.015) + d * [0.20, 0.19, 0.20]
                s.spike(p, p + (d + [0, 0.25, 0.1]) * rng.uniform(0.13, 0.20), 0.062, 'hair', n=4, curl=(0, -0.02, 0))
            return
        line = {'Short': (0.455, 0.25, 0.06), 'Long': (0.462, 0.22, 0.02), 'Bun': (0.462, 0.27, 0.10), 'Ponytail': (0.462, 0.27, 0.10), 'Braids': (0.462, 0.24, 0.04)}[st]
        if cap:
            self.cap(*line, grow=1.085)
        elif not covered:       # a topknot of longer fur instead of a head of hair
            for i, (x, z) in enumerate(((-0.07, 0.03), (0.075, 0.04), (0.0, 0.085), (0.01, -0.02))):
                s.spike((x, 0.455, z), (x * 1.6, 0.555 - 0.03 * (i % 2), z + 0.085), 0.062, 'hair', n=5, curl=(0, 0.02, -0.01))
        # a fringe swept to one side
        if (not covered or st == 'Long') and (cap or fem or st == 'Long'):
            sw = 1 if self.h % 2 else -1
            for i in range(4):
                x0 = sw * (-0.13 + 0.085 * i)
                s.tube([(x0, 0.475, -0.155), (x0 + sw * 0.045, 0.43, -0.238), (x0 + sw * 0.095, 0.352 + 0.02 * (i % 2), -0.232 + 0.02 * i)], [0.052, 0.046, 0.006], 'hair', n=5, flat=(1.1, 0.6))
        if st in ('Short',) and not fem and cap:
            for x in (-1, 1):
                s.tube([(x * 0.215, 0.32, -0.07), (x * 0.226, 0.23, -0.075), (x * 0.215, 0.155, -0.075)], [0.034, 0.028, 0.006], 'hair', n=4, flat=(0.6, 1.2))
        if st == 'Long':
            for i in range(7):
                a = math.radians(100 + 160 * i / 6)
                p = vec(math.sin(a) * 0.215, 0.24, -math.cos(a) * 0.215)
                q = vec(math.sin(a) * 0.27, -0.10, -math.cos(a) * 0.25 + 0.02)
                s.tube([p, (p + q) / 2 + vec(math.sin(a), 0, -math.cos(a)) * 0.03, q, q + [math.sin(a) * -0.04, -0.17 - 0.04 * (i % 2), 0.03]], [0.075, 0.082, 0.072, 0.008], 'hair', n=5, bone=lambda p: [('Head', 0.6), ('Spine', 0.4)] if p[1] < -0.05 else 'Head')
        elif st == 'Bun':
            s.blob((0, 0.40 if not covered else 0.22, 0.27), (0.115, 0.105, 0.10), 'hair', n=8, k=4)
            s.ringtube((0, 0.385 if not covered else 0.215, 0.215), 0.072, 0.020, 'trim', n=8, k=4, rot=(-20, 0, 0))
            for x in (-1, 1) if cap else ():
                s.tube([(x * 0.215, 0.33, -0.085), (x * 0.238, 0.22, -0.10), (x * 0.215, 0.10, -0.09)], [0.026, 0.024, 0.004], 'hair', n=4)
        elif st == 'Ponytail':
            y = 0.34 if not covered else 0.17
            s.ringtube((0, y, 0.25), 0.050, 0.018, 'trim', n=8, k=4, rot=(-30, 0, 0))
            s.tube(bend([(0, y + 0.02, 0.215), (0, y + 0.03, 0.32), (0.02, y - 0.12, 0.40), (0.04, y - 0.34, 0.34)], 5), [0.045, 0.072, 0.082, 0.074, 0.05, 0.006], 'hair', n=6)
        elif st == 'Braids':
            for x in (-1, 1):
                pts = bend([(x * 0.215, 0.16, 0.03), (x * 0.25, 0.02, -0.06), (x * 0.20, -0.13, -0.17), (x * 0.18, -0.26, -0.18)], 6)
                s.tube(pts, [0.050, 0.058, 0.045, 0.058, 0.043, 0.054, 0.030], 'hair', n=6, twist=200, bone=lambda p: 'Head' if p[1] > 0.05 else [('Head', 0.4), ('Spine', 0.6)])
                s.belt(pts[-1], 0.034, 0.034, 0.035, 0.008, 'trim', n=6, bone=[('Head', 0.4), ('Spine', 0.6)])
                s.spike(pts[-1], pts[-1] + [0, -0.075, 0], 0.036, 'hair', n=5, bone=[('Head', 0.4), ('Spine', 0.6)])

    def beard(self):
        s, L = self.s, self.L
        b = L['beard']
        if b == 'None':
            return
        if b in ('Long', 'Short'):
            deep = 0.40 if b == 'Long' else 0.10

            def p(u, v):
                a = math.radians(-84 + 168 * u)
                top = 0.20 - 0.105 * math.cos(a) ** 3
                bot = 0.015 - deep * math.cos(a * 0.96) ** 1.6
                y = lerp(top, bot, v)
                m = curve([(0.0, 0.185), (0.08, 0.215), (0.17, 0.236), (0.25, 0.238)], max(0, y)) if y > 0 else 0.185 + y * 0.12
                puff = 1.0 + 0.20 * math.sin(math.pi * min(1, v * 1.15))
                return vec(math.sin(a) * m * puff, y, -math.cos(a) * m * puff * (1.04 if y > 0 else 1.0) - 0.022)
            s.sheet(p, 8, 5 if b == 'Long' else 3, 0.045, 'beard', bone='Head')
        if b in ('Long', 'Short', 'Mustache', 'Handlebar'):
            up = 0.055 if b == 'Handlebar' else (-0.035 if b != 'Mustache' else 0.012)
            for x in (-1, 1):
                s.tube([(0, 0.136, -0.252), (x * 0.052, 0.135, -0.262), (x * 0.105, 0.115 + up * 0.5, -0.232), (x * 0.142, 0.108 + up, -0.196)], [0.016, 0.029, 0.020, 0.003], 'beard', n=5)
        if b == 'Sideburns':
            for x in (-1, 1):
                s.tube([(x * 0.222, 0.27, -0.07), (x * 0.236, 0.17, -0.09), (x * 0.18, 0.075, -0.15)], [0.036, 0.050, 0.02], 'beard', n=5)

    # ------------------------------------------------------------ the other peoples
    def muzzle(self, secs, mat, n=10, **kw):
        """A head along Z: sections (z, height of its middle, half width, up, down[, power])."""
        rs = []
        for q in secs:
            z, yc, hx, up, dn = q[:5]
            P = q[5] if len(q) > 5 else 2.4
            r = []
            for j in range(n):
                a = j / n * math.tau
                x, y = math.sin(a), math.cos(a)
                k = (abs(x) ** P + abs(y) ** P) ** (-1 / P)
                r.append((x * k * hx, yc + y * k * (up if y > 0 else dn), z))
            rs.append(r)
        self.s.rings(rs, mat, **kw)

    def eyeballs(self, c, r, slit=True, lid=0.35, look=(0.0, 0.0), glow=0.0):
        """Round eyes standing out of the head, painted, with heavy lids tilted by temper."""
        s, L = self.s, self.L
        cs = []
        for x in (-1, 1):
            p = vec(x * c[0], c[1], c[2])
            s.blob(p, r, 'eyeball', n=8, k=5, detail=2.3)
            tilt = L['brows'] * 1.5 * x
            s.blob(p + [0, r * lid * 0.55, 0.004], (r * 1.13, r * 1.02, r * 1.10), 'lid', n=8, k=4, rot=(0, 0, tilt), shape=lambda q: np.array([q[0], max(q[1], r * (0.42 - lid)), q[2]]))
            cs.append(p)
        at, k = self.skull, self.hs
        iris = L['eyes'] if L['eyes'].sum() > 0.35 else (C(0.96, 0.66, 0.16), C(0.52, 0.32, 0.15), C(0.34, 0.60, 0.26), C(0.26, 0.52, 0.74), C(0.70, 0.46, 0.16), C(0.42, 0.62, 0.58))[self.h // 13 % 6]

        def paint_eyes(t, names):
            m = t.mat == names.index('eyeball')
            q = (t.P - at) / k
            for i, p in enumerate(cs):
                x = -1 if i == 0 else 1
                d = q - p
                n = d / (np.linalg.norm(d, axis=1)[:, None] + 1e-9)
                me = m & (np.linalg.norm(d, axis=1) < r * 1.2)
                f = vec(x * (0.42 + look[0]), look[1], -1.0); f /= np.linalg.norm(f)
                side = np.cross([0, 1, 0], f); side /= np.linalg.norm(side); up = np.cross(f, side)
                u, v, w = n @ side, n @ up, n @ f
                ang = np.hypot(u, v)
                front = me & (w > 0)
                t.rgb[front & (ang < 0.80)] = dk(iris, 0.5)
                t.rgb[front & (ang < 0.70)] = iris
                t.rgb[front & (ang < 0.70) & (v < -0.18)] = lt(iris, 0.45)
                pup = (np.abs(u) * 2.6 + np.abs(v) * 0.9 < 0.55) if slit else ang < 0.42
                t.rgb[front & pup] = C(0.04, 0.02, 0.05)
                t.rgb[front & (np.hypot(u * x + 0.30, v - 0.33) < 0.20)] = C(1, 1, 1)
                if glow:
                    t.glow[front & (ang < 0.75) & ~pup] = glow
        s.decal(paint_eyes)

    def nostrils(self, spots, r=0.016):
        at, k = self.skull, self.hs

        def f(t, names):
            q = (t.P - at) / k
            for p in spots:
                for x in (-1, 1):
                    t.rgb[np.linalg.norm((q - vec(x * p[0], p[1], p[2])) * [1, 1.3, 1], axis=1) < r * 0.8] = C(0.20, 0.07, 0.12)
        self.s.decal(f)

    def teeth(self, pts, size=0.034, r=0.013, down=(0, -1, 0)):
        for p in pts:
            for x in (-1, 1):
                b = vec(x * p[0], p[1], p[2])
                self.s.spike(b, b + vec(*down) * size, r, 'teeth', n=4, steps=1)

    def head_kobold(self):
        """After the storm professor: a blocky toothy snout, great sail ears, a crest of spines."""
        s, L = self.s, self.L
        fem = self.fem
        s.paint('ear', 'skin', L['skin']); s.paint('earin', 'leaf', L['extra'], tip=0.5, color2=lt(L['extra'], 0.3))
        s.paint('spine', 'leaf', L['extra'], veins=False, tip=0.7)
        self.muzzle([(0.205, 0.27, 0.105, 0.10, 0.10), (0.13, 0.285, 0.195, 0.165, 0.18), (0.01, 0.285, 0.228, 0.198, 0.20), (-0.11, 0.265, 0.212, 0.175, 0.165), (-0.185, 0.235, 0.165, 0.115, 0.095), (-0.285, 0.205, 0.140, 0.080, 0.062, 3.0), (-0.375, 0.200, 0.128, 0.070, 0.055, 3.0), (-0.415, 0.195, 0.085, 0.040, 0.030)], 'face', n=12)
        self.muzzle([(0.06, 0.12, 0.12, 0.05, 0.06), (-0.06, 0.095, 0.165, 0.06, 0.07), (-0.18, 0.105, 0.140, 0.045, 0.055, 3.0), (-0.30, 0.118, 0.115, 0.032, 0.042, 3.0), (-0.365, 0.125, 0.070, 0.018, 0.024)], 'snout', n=10)
        s.box((0, 0.143, -0.235), (0.215, 0.018, 0.23), 'mouth')
        self.teeth([(0.105, 0.152, -0.345), (0.118, 0.150, -0.285), (0.127, 0.148, -0.225), (0.045, 0.158, -0.392)], 0.036, 0.015)
        self.nostrils([(0.050, 0.240, -0.400)], 0.013)
        self.eyeballs((0.122, 0.330, -0.135), 0.076, slit=True, lid=0.28 if not fem else 0.18)
        up = 26 if self.h % 3 else 8
        for x in (-1, 1):
            out = [(0.0, -0.075), (0.10, -0.095), (0.24, -0.045), (0.40, 0.055), (0.50, 0.15), (0.34, 0.125), (0.27, 0.165), (0.17, 0.12), (0.09, 0.13), (0.0, 0.085)]
            with s.at((x * 0.185, 0.315, 0.045), euler(0, 0, x * up) @ euler(0, x * 32, 0), (x, 1, 1)):
                s.slab(out, 0.030, 'earin', edge='ear', back='ear', bulge=0.012, inset=0.24)
                s.tube([(0, 0.0, 0.0), (0.22, 0.035, -0.002), (0.47, 0.135, 0)], [0.036, 0.024, 0.006], 'ear', n=4)
            s.spike((x * 0.105, 0.44, 0.06), (x * 0.175, 0.575, 0.21), 0.038, 'horn', n=5, curl=(0, 0.02, -0.02))
        if L['hat'] in ('None', 'Circlet'):
            for i in range(5):
                z = -0.10 + 0.075 * i
                y = 0.47 - 0.55 * max(0, z - 0.06) ** 1.3 - 0.35 * max(0, -z - 0.02)
                s.slab([(0, 0), (0.055, 0), (0.085, 0.10 + 0.025 * (2 - abs(i - 2)))], 0.026, 'spine', c=(0, y - 0.015, z), rot=(0, -90, 0))
        if L['beard'] != 'None' or (not fem and self.h % 5 == 0):
            for x in (-1, 1):
                s.tube([(x * 0.09, 0.20, -0.36), (x * 0.20, 0.16, -0.38), (x * 0.26, 0.05, -0.33)], [0.014, 0.010, 0.002], 'face', n=4)
        self.eye_at = (0.112, 0.332, -0.205)
        self.cheeks()

    def cheeks(self):
        """A lighter band along the jaw and darker top of the snout, so the head reads at a distance."""
        at, k, sk = self.skull, self.hs, self.L['skin']

        def f(t, names):
            m = t.mat == names.index('face')
            q = (t.P - at) / k
            a = m & (q[:, 1] < 0.185 + 0.02 * np.sin(q[:, 2] * 40)) & (t.N[:, 1] < 0.25)
            t.rgb[a] = mix(t.rgb[a], self.L['belly'] * (0.45 + 0.6 * t.ao[a])[:, None], 0.62)
            b = m & (t.N[:, 1] > 0.55) & (np.abs(q[:, 0]) < 0.07 + 0.012 * np.sin(q[:, 2] * 55))
            t.rgb[b] = t.rgb[b] * 0.80
        self.s.decal(f)

    def head_lizard(self):
        s, L = self.s, self.L
        kind = L['reptile']
        s.paint('spine', 'leaf', L['hair'], veins=False, tip=0.6)
        if kind == 4:       # crocodile: a long flat snout full of teeth
            self.muzzle([(0.21, 0.25, 0.12, 0.10, 0.11), (0.12, 0.265, 0.205, 0.15, 0.16), (0.0, 0.265, 0.225, 0.165, 0.165), (-0.12, 0.235, 0.190, 0.125, 0.12), (-0.24, 0.205, 0.145, 0.070, 0.055, 3.2), (-0.40, 0.195, 0.120, 0.055, 0.048, 3.2), (-0.53, 0.200, 0.118, 0.065, 0.045, 3.0), (-0.575, 0.198, 0.075, 0.035, 0.028)], 'face', n=12)
            self.muzzle([(0.05, 0.12, 0.14, 0.05, 0.06), (-0.12, 0.095, 0.155, 0.05, 0.06), (-0.34, 0.118, 0.112, 0.035, 0.042, 3.0), (-0.52, 0.128, 0.085, 0.022, 0.028)], 'snout', n=10)
            s.box((0, 0.147, -0.33), (0.20, 0.018, 0.38), 'mouth')
            self.teeth([(0.112, 0.152, -0.52), (0.112, 0.150, -0.45), (0.112, 0.150, -0.38), (0.118, 0.150, -0.31), (0.13, 0.150, -0.24), (0.045, 0.156, -0.56)], 0.040, 0.014)
            self.nostrils([(0.045, 0.262, -0.545)], 0.02)
            self.eyeballs((0.118, 0.385, -0.075), 0.070, lid=0.42)
            for i in range(4):
                for x in (-1, 1):
                    s.spike((x * 0.06, 0.40 - 0.02 * i, 0.05 + 0.05 * i), (x * 0.075, 0.455 - 0.035 * i, 0.085 + 0.055 * i), 0.026, 'horn', n=4, steps=1)
            self.eye_at = (0.10, 0.36, -0.16)
        elif kind == 1:     # gecko: a round soft head, all eyes, a wide smile
            self.muzzle([(0.18, 0.25, 0.12, 0.10, 0.11), (0.10, 0.255, 0.215, 0.165, 0.165), (-0.03, 0.245, 0.245, 0.185, 0.17), (-0.16, 0.215, 0.215, 0.145, 0.125), (-0.26, 0.190, 0.150, 0.085, 0.075), (-0.30, 0.180, 0.07, 0.035, 0.035)], 'face', n=12)
            self.eyeballs((0.165, 0.350, -0.115), 0.098, lid=0.12)
            self.nostrils([(0.05, 0.225, -0.285)], 0.014)
            self.smile(0.145, 0.175, -0.3)
            self.eye_at = (0.13, 0.33, -0.22)
        else:
            horned = kind == 3
            self.muzzle([(0.20, 0.25, 0.11, 0.10, 0.10), (0.11, 0.27, 0.198, 0.155, 0.16), (-0.01, 0.27, 0.220, 0.180, 0.17), (-0.12, 0.245, 0.195, 0.145, 0.13), (-0.21, 0.215, 0.150, 0.095, 0.085, 2.6), (-0.31, 0.195, 0.115, 0.065, 0.058, 2.6), (-0.365, 0.188, 0.065, 0.032, 0.03)], 'face', n=12)
            self.eyeballs((0.142, 0.335, -0.105), 0.074, lid=0.34)
            self.nostrils([(0.045, 0.225, -0.345)], 0.015)
            self.smile(0.155, 0.12, -0.36)
            if kind == 2:   # a great frill standing round the neck
                s.paint('frill', 'leaf', L['hair'], color2=lt(L['hair'], 0.45), tip=0.35)
                for j in range(9):
                    a = math.radians(-128 + 32 * j)
                    with s.at((0, 0.21, 0.085), euler(0, 0, -math.degrees(a)) @ euler(14, 0, 0)):
                        s.slab([(-0.045, 0.10), (0.045, 0.10), (0.125, 0.35), (0.0, 0.43), (-0.125, 0.35)], 0.018, 'frill', bulge=0.010)
            elif horned:    # a crown of short horns
                for j in range(7):
                    a = math.radians(-108 + 36 * j)
                    p = vec(math.sin(a) * 0.185, 0.27 + math.cos(a) * 0.15, 0.11)
                    s.spike(p, p + vec(math.sin(a) * 0.11, math.cos(a) * 0.10, 0.12), 0.034, 'horn', n=5)
                for x in (-1, 1):
                    s.spike((x * 0.15, 0.415, -0.10), (x * 0.18, 0.50, -0.06), 0.03, 'horn', n=5)
            else:           # iguana: a dewlap and a comb of spines
                s.slab([(0.0, 0.06), (0.20, 0.10), (0.15, -0.07), (0.05, -0.11)], 0.03, 'spine', c=(0, 0.05, -0.02), rot=(0, 90, 0), bulge=0.01)
            if L['hat'] in ('None', 'Circlet') and not horned:
                for i in range(6):
                    z = -0.10 + 0.065 * i
                    s.slab([(0, 0), (0.05, 0), (0.075, 0.095)], 0.022, 'spine', c=(0, 0.435 - 0.9 * max(0, z - 0.05) ** 1.4 - 0.3 * max(0, -z), z), rot=(0, -90, 0))
            self.eye_at = (0.115, 0.33, -0.19)
        self.cheeks()

    def smile(self, y, w, z):
        at, k = self.skull, self.hs

        def f(t, names):
            q = (t.P - at) / k
            m = np.isin(t.mat, [names.index('face')]) & (q[:, 2] < 0.0)
            c = y + 0.10 * np.clip((q[:, 2] - z) / 0.3, 0, 1) ** 2
            t.rgb[m & (np.abs(q[:, 1] - c) < 0.009)] = C(0.30, 0.08, 0.12)
        self.s.decal(f)

    def head_tortoise(self):
        s, L = self.s, self.L
        s.paint('beak', 'wood', L['horn'], grain='z')
        self.muzzle([(0.17, 0.23, 0.10, 0.09, 0.10), (0.09, 0.25, 0.180, 0.150, 0.155), (-0.03, 0.255, 0.205, 0.170, 0.165), (-0.14, 0.235, 0.180, 0.135, 0.13), (-0.22, 0.210, 0.125, 0.090, 0.085)], 'face', n=12)
        self.muzzle([(-0.185, 0.215, 0.140, 0.095, 0.03), (-0.26, 0.205, 0.092, 0.065, 0.045), (-0.305, 0.165, 0.030, 0.045, 0.045)], 'beak', n=8)
        self.muzzle([(-0.10, 0.115, 0.135, 0.03, 0.045), (-0.20, 0.125, 0.100, 0.025, 0.035), (-0.255, 0.135, 0.040, 0.012, 0.018)], 'beak', n=8)
        self.nostrils([(0.028, 0.235, -0.285)], 0.013)
        self.eyeballs((0.138, 0.305, -0.105), 0.066, slit=False, lid=0.46)
        for x in (-1, 1):
            s.tube([(x * 0.055, 0.375, -0.185), (x * 0.14, 0.390, -0.165), (x * 0.20, 0.345, -0.10)], [0.016, 0.026, 0.008], 'beard' if L['beard'] != 'None' else 'white', n=4)
        for i in range(2):
            s.ringtube((0, -0.02 - 0.055 * i, 0.0), 0.105, 0.030, 'skin', n=9, k=4, rot=(90, 0, 0), bone='Neck')
        self.eye_at = (0.11, 0.30, -0.19)
        self.cheeks()

    def head_draconian(self):
        s, L = self.s, self.L
        s.paint('fin', 'leaf', mix(L['skin'], C(0.45, 0.10, 0.05), 0.45), color2=L['skin'], tip=0.4)
        self.muzzle([(0.20, 0.27, 0.10, 0.09, 0.10), (0.12, 0.285, 0.170, 0.145, 0.155), (0.0, 0.285, 0.190, 0.165, 0.165), (-0.12, 0.260, 0.160, 0.130, 0.115), (-0.24, 0.220, 0.112, 0.075, 0.060, 2.6), (-0.38, 0.205, 0.094, 0.060, 0.050, 2.6), (-0.49, 0.205, 0.088, 0.060, 0.045, 2.6), (-0.535, 0.200, 0.050, 0.030, 0.025)], 'face', n=12)
        self.muzzle([(0.04, 0.13, 0.115, 0.045, 0.06), (-0.10, 0.108, 0.125, 0.045, 0.055), (-0.30, 0.125, 0.085, 0.028, 0.036), (-0.47, 0.138, 0.058, 0.018, 0.024)], 'snout', n=10)
        s.box((0, 0.153, -0.29), (0.15, 0.016, 0.34), 'mouth')
        self.teeth([(0.080, 0.158, -0.47), (0.084, 0.156, -0.40), (0.088, 0.156, -0.33), (0.10, 0.156, -0.25), (0.035, 0.162, -0.515)], 0.038, 0.013)
        self.nostrils([(0.042, 0.262, -0.50)], 0.017)
        self.eyeballs((0.118, 0.325, -0.135), 0.062, lid=0.40, glow=0.6)
        for x in (-1, 1):
            s.tube(bend([(x * 0.095, 0.41, 0.03), (x * 0.17, 0.50, 0.17), (x * 0.20, 0.50, 0.36), (x * 0.16, 0.58, 0.50)], 6), [0.052, 0.048, 0.042, 0.034, 0.025, 0.014, 0.002], 'horn', n=6)
            s.spike((x * 0.16, 0.36, 0.08), (x * 0.27, 0.36, 0.27), 0.034, 'horn', n=5)
            with s.at((x * 0.165, 0.235, 0.05), euler(0, 0, x * 6) @ euler(0, x * 52, 0), (x, 1, 1)):
                s.slab([(0, 0.05), (0.13, 0.12), (0.27, 0.10), (0.19, 0.03), (0.22, -0.04), (0.12, -0.05), (0.10, -0.12), (0, -0.06)], 0.018, 'fin', bulge=0.008)
        for i in range(7):
            z = -0.44 + 0.095 * i
            y = curve([(-0.45, 0.262), (-0.30, 0.285), (-0.16, 0.370), (0.0, 0.448), (0.14, 0.420)], z)
            s.spike((0, y - 0.01, z), (0, y + 0.045 + 0.055 * (i > 2), z + 0.055 + 0.03 * (i > 2)), 0.022 + 0.008 * (i > 2), 'horn', n=4, steps=1)
        s.spike((0, 0.10, -0.42), (0, 0.02, -0.46), 0.024, 'horn', n=5)
        self.eye_at = (0.10, 0.32, -0.21)
        self.cheeks()

    def head_minotaur(self):
        s, L = self.s, self.L
        s.paint('nose', 'skin', C(0.30, 0.17, 0.16))
        self.muzzle([(0.20, 0.27, 0.12, 0.11, 0.12), (0.12, 0.285, 0.210, 0.175, 0.18), (0.0, 0.285, 0.232, 0.195, 0.19), (-0.12, 0.260, 0.205, 0.165, 0.16), (-0.20, 0.220, 0.155, 0.130, 0.125)], 'face', n=12)
        self.muzzle([(-0.14, 0.195, 0.155, 0.110, 0.115), (-0.24, 0.165, 0.152, 0.098, 0.108, 2.8), (-0.325, 0.150, 0.148, 0.085, 0.095, 2.8), (-0.365, 0.150, 0.095, 0.050, 0.060)], 'snout', n=12)
        s.blob((0, 0.205, -0.352), (0.098, 0.044, 0.030), 'nose', n=8, k=3)
        self.nostrils([(0.052, 0.200, -0.378)], 0.022)
        self.smile2(0.092, 0.125, -0.2)
        if self.sp == 'Minotaur':
            s.ringtube((0, 0.150, -0.392), 0.040, 0.010, 'gold', n=10, k=4)
        self.eyeballs((0.135, 0.320, -0.145), 0.056, slit=False, lid=0.30)
        for x in (-1, 1):
            s.tube(bend([(x * 0.165, 0.405, 0.02), (x * 0.33, 0.435, 0.0), (x * 0.44, 0.545, -0.05), (x * 0.40, 0.72, -0.08)], 6), [0.070, 0.066, 0.060, 0.050, 0.038, 0.022, 0.002], 'horn', n=7)
            s.belt((x * 0.30, 0.43, 0.0), 0.071, 0.071, 0.045, 0.006, 'gold', n=8, tilt=(0, 0, -x * 75))
            with s.at((x * 0.205, 0.315, 0.06), euler(0, 0, -x * 18) @ euler(0, x * 28, 0), (x, 1, 1)):
                s.slab([(0, 0.05), (0.10, 0.075), (0.23, 0.02), (0.11, -0.055), (0, -0.04)], 0.04, 'snout', edge='face', back='face', bulge=0.012, inset=0.3)
        self.mane()
        self.features([], mouth=None)
        self.eye_at = (0.11, 0.32, -0.21)

    def smile2(self, y, w, zmax):
        at, k = self.skull, self.hs

        def f(t, names):
            q = (t.P - at) / k
            m = (t.mat == names.index('snout')) & (q[:, 2] < zmax)
            t.rgb[m & (np.abs(q[:, 1] - y - 0.03 * (q[:, 0] / w) ** 2) < 0.009) & (np.abs(q[:, 0]) < w * 1.1)] = C(0.25, 0.10, 0.12)
        self.s.decal(f)

    def mane(self):
        s = self.s
        for i in range(8):
            a = math.radians(98 + 164 * i / 7)
            d = vec(math.sin(a), 0, -math.cos(a))
            p = vec(0, 0.36, 0.0) + d * 0.19
            s.tube([p, vec(0, 0.17, 0) + d * 0.265, vec(0, -0.10, 0.02) + d * 0.285, vec(0, -0.31 - 0.05 * (i % 2), 0.05) + d * 0.22], [0.066, 0.086, 0.080, 0.008], 'hair', n=5, bone=lambda q: [('Head', 0.5), ('Spine', 0.5)] if q[1] < -0.05 else 'Head')
        for x in (-0.07, 0.02, 0.09):
            s.tube([(x, 0.475, 0.05), (x * 1.3, 0.485, -0.12), (x * 1.6, 0.385, -0.222)], [0.055, 0.052, 0.006], 'hair', n=5)
        s.blob((0, 0.42, 0.05), (0.17, 0.085, 0.17), 'hair', n=8, k=4)

    def head_unicorn(self):
        s, L = self.s, self.L
        s.paint('pearl', 'gem', L['horn'], glow=0.35)
        self.muzzle([(0.18, 0.29, 0.11, 0.11, 0.13), (0.10, 0.310, 0.175, 0.160, 0.185), (0.0, 0.305, 0.190, 0.175, 0.185), (-0.11, 0.265, 0.165, 0.160, 0.155), (-0.21, 0.200, 0.120, 0.120, 0.105), (-0.30, 0.140, 0.102, 0.092, 0.080)], 'face', n=12)
        self.muzzle([(-0.27, 0.155, 0.103, 0.088, 0.085), (-0.345, 0.115, 0.108, 0.080, 0.070), (-0.40, 0.092, 0.080, 0.050, 0.045)], 'snout', n=10)
        self.nostrils([(0.050, 0.130, -0.392)], 0.018)
        self.smile2(0.066, 0.09, -0.3)
        self.eyeballs((0.122, 0.315, -0.120), 0.070, slit=False, lid=0.16)
        for x in (-1, 1):
            for j in range(3):
                b = vec(x * (0.150 + 0.022 * j), 0.352 - 0.004 * j, -0.165 + 0.030 * j)
                s.spike(b, b + vec(x * 0.040, 0.028, -0.028), 0.010, 'dark', n=3, steps=1)
            with s.at((x * 0.10, 0.455, 0.055), euler(0, -x * 20, -x * 16)):
                s.slab([(-0.045, 0), (0.045, 0), (0.050, 0.085), (0.0, 0.19), (-0.050, 0.085)], 0.03, 'snout', edge='face', back='face', bulge=0.010, inset=0.3)
        a, b = vec(0, 0.435, -0.105), vec(0, 0.86, -0.30)
        s.tube([a + (b - a) * t for t in np.linspace(0, 1, 7)], [0.042 * (1 - t) + 0.001 + 0.006 * (k % 2) * (1 - t) for k, t in enumerate(np.linspace(0, 1, 7))], 'pearl', n=6, twist=220)
        for i in range(6):
            u = i / 5
            p = vec(0.02 * math.sin(i * 2), lerp(0.47, 0.20, u), lerp(0.02, 0.20, u))
            s.tube([p, p + [0.10 + 0.03 * (i % 2), -0.02, 0.05], p + [0.16, -0.20, 0.03], p + [0.13, -0.38 - 0.05 * (i % 2), -0.03 + 0.05 * u]], [0.062, 0.078, 0.066, 0.006], 'hair', n=5, bone=lambda q: [('Head', 0.6), ('Spine', 0.4)] if q[1] < -0.05 else 'Head')
        for x in (-0.05, 0.05):
            s.tube([(x, 0.475, -0.02), (x * 1.6, 0.47, -0.14), (x * 2.4, 0.36, -0.205)], [0.048, 0.046, 0.005], 'hair', n=5)
        self.eye_at = (0.10, 0.31, -0.20)

    def tail(self, pts, radii, mat='skin', n=7, tip=None):
        """A tail on its own joints (Tail, then J0, J1, J2, Bend), so the idle's swish runs down it."""
        s = self.s
        P = bend(pts, 10)
        s.bone('Tail', P[0], 'Hips')
        names = ['Tail', 'J0', 'J1', 'J2', 'Bend']
        at = [0, 2, 3, 4, 6]
        for k in range(1, 5):
            s.bone(names[k], P[at[k]], names[k - 1])

        def w(p):
            i = int(np.argmin([np.linalg.norm(p - q) for q in P]))
            if i <= 1:
                return [('Hips', 0.5), ('Tail', 0.5)] if i == 1 else 'Hips'
            b = max(k for k in range(5) if at[k] <= i)
            return names[b]
        s.tube(P, [(t, r) for t, r in radii], mat, n=n, bone=w)
        return P[-1], P[-1] - P[-2]

    def beast_body(self):
        s, L, d = self.s, self.L, self.d
        sp = self.sp
        if sp in ('Kobold', 'Lizard', 'Draconian'):
            k = {'Kobold': 0.80, 'Lizard': 1.0, 'Draconian': 1.12}[sp]
            fat = 1.35 if sp == 'Lizard' and L['reptile'] == 4 else 1.0
            back = (max(d * 2.3, 0.38) * 0.45 if self.skirted else d)
            pts = [vec(0, 0.92, back * 0.7), vec(0, 0.62, back + 0.26 * k), vec(0.03, 0.20, back + 0.46 * k), vec(0.10, 0.09, back + 0.80 * k), vec(0.20, 0.24, back + 1.08 * k)]
            tip, dr = self.tail(pts, [(0, 0.125 * fat), (0.3, 0.105 * fat), (0.65, 0.068 * fat), (0.9, 0.030), (1, 0.004)])
            if sp == 'Draconian':
                s.slab([(0, -0.03), (0.075, 0.07), (0.03, 0.10), (0, 0.24), (-0.03, 0.10), (-0.075, 0.07)], 0.03, 'horn', c=tip, rot=(28, 0, 0), bulge=0.012, bone='Bend')
                self.wings()
            if sp == 'Lizard' and L['reptile'] in (0, 4) and not L['cape']:
                for i in range(5):
                    s.slab([(-0.045, 0), (0.045, 0), (0.02, 0.09)], 0.028, 'spine' if L['reptile'] == 0 else 'horn', c=(0, 1.62 - i * 0.12, d * 1.0), rot=(90, 0, 0) if False else euler(0, 90, 0) @ euler(0, 0, -90), bone='Spine')
        elif sp == 'Tortoise':
            s.paint('shell', 'shell', L['horn'], freq=5.5); s.paint('rim', 'wood', lt(L['horn'], 0.3), grain='x')
            w = max(self.waist, self.chest)
            s.blob((0, 1.36, d * 0.72), (w * 1.32, 0.48, d * 1.05), 'shell', n=12, k=6, bone='Spine', shape=lambda p: np.array([p[0], p[1], max(p[2], -0.03)]))
            s.belt((0, 1.36, d * 0.72), 0.48, w * 1.30, 0.075, 0.035, 'rim', n=14, tilt=euler(90, 0, 0) @ euler(0, 90, 0), bone='Spine')
            self.tail([vec(0, 0.92, d * 1.0), vec(0, 0.84, d * 1.0 + 0.12), vec(0, 0.72, d + 0.20)], [(0, 0.07), (1, 0.005)])
        elif sp in ('Minotaur', 'Cow', 'Ox'):
            b = max(d * 2.3, 0.38) * 0.45
            tip, _ = self.tail([vec(0, 1.0, b * 0.8), vec(0, 0.85, b + 0.20), vec(0.04, 0.55, b + 0.34), vec(0.08, 0.30, b + 0.40)], [(0, 0.045), (1, 0.026)])
            s.spike(tip + [0, 0.03, 0], tip + [0.02, -0.22, 0.04], 0.062, 'hair', n=6, bone='Bend')
        elif sp == 'Unicorn':
            b = max(d * 2.3, 0.38) * 0.5
            self.tail([vec(0, 1.06, b * 0.7), vec(0, 1.10, b + 0.24), vec(0.05, 0.78, b + 0.46), vec(0.10, 0.40, b + 0.44), vec(0.06, 0.16, b + 0.34)], [(0, 0.06), (0.35, 0.13), (0.7, 0.13), (1, 0.01)], mat='hair', n=8)

    def wings(self):
        """Great bat wings: a bony arm to a clawed wrist, fingers fanning down, membrane in scallops between them."""
        s, L, d = self.s, self.L, self.d
        s.paint('web', 'leaf', mix(L['skin'], C(0.42, 0.08, 0.06), 0.55), color2=mix(L['skin'], C(1, 0.7, 0.3), 0.25), veins=False, tip=0.45)
        for k, x in (('L', 1), ('R', -1)):
            root = vec(x * 0.13, 1.60, d * 1.0)
            s.bone('Wing' + k, root, 'Spine')
            b = 'Wing' + k
            q = lambda a, h, z=0.0: root + vec(x * a, h, z)
            el, wr = q(0.34, 0.30, 0.16), q(0.78, 0.62, 0.12)
            tips = [q(1.42, 0.40, 0.20), q(1.28, -0.10, 0.24), q(0.92, -0.46, 0.24), q(0.46, -0.56, 0.18)]
            s.tube([root, el, wr], [0.070, 0.055, 0.045], 'skin', n=6, bone=b)
            s.spike(wr, wr + vec(x * 0.04, 0.17, -0.03), 0.034, 'horn', n=5, bone=b)
            for t in tips:
                mid = (wr + t) / 2 + vec(x * 0.03, 0.05, 0.03)
                s.tube([wr, mid, t], [0.032, 0.022, 0.006], 'skin', n=4, bone=b)
            edge = tips + [q(0.02, -0.38, 0.05)]
            for i in range(len(edge) - 1):
                a, c = edge[i], edge[i + 1]
                hub = wr if i < 3 else el
                m = (a + c) / 2 * 0.80 + hub * 0.20 + vec(0, 0.03, 0.02)
                v = np.array([hub, a, m, c] + ([wr] if i == 3 else []))
                f = [(0, 1, 2), (0, 2, 3)] + ([(4, 1, 0)] if i == 3 else [])
                st = [[(0.5, 0), (0.0, 1), (0.5, 0.8)], [(0.5, 0), (0.5, 0.8), (1, 1)]] + ([[(0.3, 0), (0.0, 1), (0.5, 0.3)]] if i == 3 else [])
                off = vec(0, 0, 0.007)
                s.mesh(np.concatenate([v - off, v + off]), f + [tuple(i_ + len(v) for i_ in t[::-1]) for t in f], 'web', st=st + [q_[::-1] for q_ in st], bone=b, orient=False)
            # (each side is its own sheet, so both show)
        return

    # ------------------------------------------------------------ hats
    def hat(self):
        L = self.L
        if L['hat'] == 'None':
            return
        up = {'Kobold': 0.045, 'Lizard': 0.0, 'Tortoise': -0.03, 'Minotaur': 0.02, 'Unicorn': 0.05, 'Ox': 0.02, 'Cow': 0.02, 'Toad': 0.045, 'Horse': 0.05, 'Rabbit': 0.03, 'Goat': 0.03, 'Stag': 0.03, 'Doe': 0.03}.get(self.sp, 0.022 if self.animal else 0.0) + (0.045 if self.animal and 'Helmet' in L['hat'] else 0.0)
        k = L['hatScale'] * (0.98 if self.sp in ('Lizard', 'Tortoise') else 1.0)
        with self.s.at((0, up + 0.44 * (1 - k), 0), scale=k, detail=1.45):
            getattr(self, 'hat_' + L['hat'].lower())()

    def brim(self, y, r0, r1, mat, droop=0.0, curl=0.0, rz=1.0, n=14, wave=0.0, thick=0.016, r_in=0.21):
        """A brim: from the crown out to r1, drooping or curling up at the sides."""
        def ring(r, dy):
            out = []
            for j in range(n):
                a = j / n * math.tau
                f = (r - r_in) / max(1e-6, r1 - r_in)
                h = y + dy - droop * f * f + curl * f * f * math.sin(a) ** 2 + wave * f * math.sin(a * 3 + 1)
                out.append((math.sin(a) * r, h, -math.cos(a) * r * rz))
            return out
        rs = [ring(r_in, thick), ring((r_in + r1) / 2, thick), ring(r1, thick * 0.6), ring(r1, -thick * 0.6), ring((r_in + r1) / 2, -thick), ring(r_in, -thick)]
        self.s.rings(rs, mat, cap0=False, cap1=False)

    def hat_pointed(self, stars=False):
        s, L = self.s, self.L
        s.paint('cone', 'cloth', L['hatColor'], folds=3, fold=0.35, patches=self.h % 4 == 0, **(dict(motif='stars', motif_color=GOLD, motif_size=0.17) if stars or self.h % 3 == 0 else {}))
        self.brim(0.430, 0.2, 0.42, 'hat', droop=0.045, wave=0.022)
        lean = 1 if self.h % 2 else -1
        s.tube(bend([(0, 0.42, 0.0), (0, 0.66, 0.02), (lean * 0.03, 0.90, 0.08), (lean * 0.13, 1.08, 0.19), (lean * 0.24, 1.09, 0.27)], 7), [0.242, 0.205, 0.168, 0.128, 0.092, 0.060, 0.032, 0.006], 'cone', n=11, cap0=False)
        s.belt((0, 0.475, 0.0), 0.243, 0.243, 0.062, 0.010, 'trim', n=12)
        s.box((0, 0.475, -0.256), (0.085, 0.082, 0.022), 'gold', bevel=0.010)

    def hat_starhat(self):
        self.hat_pointed(True)

    def hat_crooked(self):
        self.hat_pointed()

    def hat_hood(self):
        s, L = self.s, self.L

        def p(u, v):
            a = math.radians(-128 + 256 * u)             # round the face's edge
            r0 = vec(math.sin(a) * 0.255, 0.245 + math.cos(a) * 0.285, -0.175)
            r1 = vec(math.sin(a) * 0.285, 0.250 + math.cos(a) * 0.310, 0.05)
            r2 = vec(math.sin(a) * 0.200, 0.255 + math.cos(a) * 0.220, 0.255)
            r3 = vec(0, 0.36, 0.40)
            return curve([(0, r0), (0.4, r1), (0.75, r2), (1, r3)], v)
        s.sheet(p, 10, 5, 0.022, 'hood', back='inner')

    def hat_flatcap(self):
        s, L = self.s, self.L
        s.paint('tweed', 'cloth', L['hatColor'], check=dk(L['hatColor'], 0.18), check_n=14)
        s.loft([((0, 0.360, 0.01), 0.243, 0.250), ((0, 0.420, 0.005), 0.290, 0.300), ((0, 0.475, 0.01), 0.262, 0.280), ((0, 0.515, 0.02), 0.150, 0.165), ((0, 0.522, 0.02), 0, 0)], 'tweed', n=12, cap0='dark')
        s.slab([(-0.19, 0), (0.19, 0), (0.165, 0.075), (0.08, 0.125), (-0.08, 0.125), (-0.165, 0.075)], 0.022, 'tweed', c=(0, 0.392, -0.225), rot=euler(-100, 0, 0) @ euler(0, 0, 0), bulge=0.006)
        s.blob((0, 0.525, 0.02), 0.024, 'tweed', n=6, k=2)

    def hat_cowboy(self):
        s = self.s
        self.brim(0.430, 0.2, 0.445, 'hat', droop=0.05, curl=0.155, rz=1.0)
        dent = lambda a, p: p * [1, 1, 1] - [0, 0.0, 0]
        s.loft([((0, 0.42, 0), 0.236, 0.246), ((0, 0.52, 0), 0.222, 0.236), ((0, 0.63, 0.0), 0.190, 0.222), ((0, 0.665, 0), 0.130, 0.180), ((0, 0.630, 0), 0.055, 0.120)], 'hat', n=12, cap0=False)
        s.belt((0, 0.462, 0), 0.236, 0.247, 0.042, 0.009, 'leather', n=12)
        s.slab([(0, 0.03), (0.022, 0), (0, -0.03), (-0.022, 0)], 0.012, 'gold', c=(0, 0.462, -0.262))

    def hat_tophat(self):
        s = self.s
        self.brim(0.430, 0.2, 0.335, 'hat', droop=-0.01, curl=0.05)
        s.loft([((0, 0.42, 0), 0.226, 0.232), ((0, 0.60, 0.004), 0.206, 0.210), ((0, 0.80, 0.02), 0.238, 0.240), ((0, 0.825, 0.022), 0.224, 0.226)], 'hat', n=12, cap0=False)
        s.belt((0, 0.485, 0.0), 0.222, 0.227, 0.075, 0.010, 'trim', n=12)

    def hat_bowler(self):
        s = self.s
        self.brim(0.425, 0.2, 0.315, 'hat', curl=0.045)
        s.loft([((0, 0.415, 0), 0.236, 0.242), ((0, 0.50, 0), 0.234, 0.240), ((0, 0.585, 0.005), 0.185, 0.192), ((0, 0.63, 0.008), 0.100, 0.105), ((0, 0.642, 0.01), 0, 0)], 'hat', n=12, cap0=False)
        s.belt((0, 0.455, 0), 0.238, 0.244, 0.045, 0.008, 'trim', n=12)

    def hat_helmet(self, plume=False):
        s, L = self.s, self.L
        s.paint('helm', 'metal', lt(STEEL, 0.1), trims=[(0.0, 0.10, L['trim'])])
        s.paint('crest', 'hair', L['trim'])
        s.loft([((0, 0.285, 0.015), 0.262, 0.268), ((0, 0.385, 0.012), 0.262, 0.270), ((0, 0.475, 0.015), 0.222, 0.232), ((0, 0.545, 0.018), 0.125, 0.135), ((0, 0.570, 0.02), 0, 0)], 'helm', n=12, cap0=False)
        s.box((0, 0.265, -0.262), (0.045, 0.17, 0.028), 'helm', bevel=0.010)
        for x in (-1, 1):
            s.slab([(-0.055, 0.10), (0.06, 0.10), (0.05, -0.09), (-0.01, -0.13), (-0.045, -0.06)], 0.024, 'helm', c=(x * 0.258, 0.215, -0.075), rot=(0, 90 * x - 12 * x, 0), bulge=0.008)
        s.tube([(0, 0.50, -0.20), (0, 0.595, 0.02), (0, 0.47, 0.25)], [0.018, 0.022, 0.018], 'trim', n=4)
        if plume:
            for i in range(6):
                z = -0.14 + 0.075 * i
                y = 0.565 - 1.1 * z * z
                s.tube([(0, y - 0.02, z), (0, y + 0.13, z + 0.035), (0, y + 0.20, z + 0.13)], [0.040, 0.050, 0.006], 'crest', n=5)

    def hat_plumedhelmet(self):
        self.hat_helmet(True)

    def hat_kerchief(self):
        s, L = self.s, self.L
        s.paint('ker', 'cloth', L['hatColor'], motif='dots', motif_at=(0.05, 0.5), motif_n=12, motif_color=lt(L['hatColor'], 0.6))
        self.cap(0.440, 0.285, 0.10, 1.12, 'ker', top=0.535)
        for x in (-1, 1):
            s.spike((x * 0.01, 0.20, 0.262), (x * 0.085, 0.085, 0.330), 0.036, 'ker', n=4)
        s.blob((0, 0.20, 0.265), 0.036, 'ker', n=6, k=3)

    def hat_circlet(self):
        s = self.s
        s.paint('circ', 'metal', self.L['hatColor'])
        s.belt((0, 0.392, 0.008), 0.246, 0.252, 0.034, 0.010, 'circ', n=14, tilt=(6, 0, 0))
        s.gem((0, 0.425, -0.262), 0.030, 0.095, 'gem', n=5)
        for x in (-1, 1):
            s.spike((x * 0.070, 0.41, -0.245), (x * 0.085, 0.475, -0.248), 0.015, 'circ', n=4, steps=1)

    def hat_ranger(self):
        s, L = self.s, self.L
        s.paint('plume', 'leaf', L['trim'], tip=0.8)
        self.brim(0.430, 0.2, 0.43, 'hat', droop=0.03, curl=0.10, wave=0.03)
        s.loft([((0, 0.42, 0), 0.236, 0.242), ((0, 0.54, 0.0), 0.215, 0.225), ((0, 0.625, 0.01), 0.140, 0.165), ((0, 0.64, 0.01), 0, 0)], 'hat', n=12, cap0=False)
        s.belt((0, 0.462, 0), 0.236, 0.243, 0.042, 0.009, 'leather', n=12)
        s.slab([(0, 0), (0.05, 0.10), (0.055, 0.25), (0.0, 0.42), (-0.03, 0.25), (-0.02, 0.10)], 0.012, 'plume', c=(0.225, 0.47, 0.02), rot=euler(0, 90, 0) @ euler(0, 0, -28) @ euler(-20, 0, 0), bulge=0.006)

    def hat_conductor(self, white=False):
        s, L = self.s, self.L
        top = 'white' if white else 'hat'
        s.loft([((0, 0.405, 0.005), 0.240, 0.246), ((0, 0.500, 0.005), 0.236, 0.242)], 'hat', n=12, cap0='dark', cap1=False)
        r = 0.300 if white else 0.252
        s.loft([((0, 0.495, 0.005), 0.238, 0.244), ((0, 0.545, 0.0), r, r * 1.02), ((0, 0.585, 0.01), r * 0.93, r * 0.95), ((0, 0.592, 0.01), 0.1, 0.1)], top, n=12, cap0=False)
        s.belt((0, 0.440, 0.005), 0.240, 0.246, 0.048, 0.009, 'trim', n=12)
        s.slab([(-0.17, 0), (0.17, 0), (0.14, 0.085), (0.06, 0.125), (-0.06, 0.125), (-0.14, 0.085)], 0.018, 'dark', c=(0, 0.412, -0.215), rot=(-108, 0, 0), bulge=0.004)
        s.slab([(0.045 * math.sin(k * math.pi / 5) * (1 if k % 2 == 0 else 0.5), 0.045 * math.cos(k * math.pi / 5) * (1 if k % 2 == 0 else 0.5)) for k in range(10)], 0.014, 'gold', c=(0, 0.490, -0.258), bulge=0.006)

    def hat_captain(self):
        self.hat_conductor(True)

    def hat_minerlamp(self):
        s, L = self.s, self.L
        s.paint('hard', 'metal', L['hatColor'], rust=C(0.45, 0.25, 0.12), rust_at=0.68)
        self.brim(0.385, 0.2, 0.315, 'hard', droop=0.02, r_in=0.225, n=12)
        s.loft([((0, 0.375, 0.005), 0.250, 0.258), ((0, 0.455, 0.008), 0.238, 0.248), ((0, 0.530, 0.012), 0.160, 0.170), ((0, 0.560, 0.015), 0, 0)], 'hard', n=12, cap0=False)
        s.tube([(0, 0.42, -0.245), (0, 0.555, 0.0), (0, 0.43, 0.262)], 0.020, 'hard', n=4, flat=(1.4, 0.7))
        with s.at((0, 0.462, -0.262), (-78, 0, 0)):
            s.lathe([(0.030, -0.03), (0.058, 0.0), (0.066, 0.045)], 'brass', n=9, cap1='glow')

    def hat_bonnet(self):
        s, L = self.s, self.L
        s.paint('bon', 'cloth', L['hatColor'], folds=6, fold=0.3, fold_from=0, trims=[(0.0, 0.09, L['trim'])])

        def p(u, v):
            a = math.radians(-118 + 236 * u)
            return curve([(0, vec(math.sin(a) * 0.330, 0.255 + math.cos(a) * 0.330, -0.235)), (0.35, vec(math.sin(a) * 0.262, 0.262 + math.cos(a) * 0.272, -0.06)), (0.75, vec(math.sin(a) * 0.235, 0.275 + math.cos(a) * 0.235, 0.18)), (1, vec(0, 0.33, 0.29))], v)
        s.sheet(p, 10, 5, 0.018, 'bon', back='trim')
        s.blob((0, -0.005, -0.20), (0.028, 0.026, 0.02), 'trim', n=6, k=2)
        for x in (-1, 1):
            s.slab([(0, 0), (0.10, 0.045), (0.10, -0.035)], 0.016, 'trim', c=(x * 0.01, -0.005, -0.205), rot=(0, 0, 0) if x > 0 else (0, 180, 0))

    def hat_furcap(self):
        s = self.s
        s.loft([((0, 0.355, 0.0), 0.252, 0.260), ((0, 0.375, 0.0), 0.288, 0.296), ((0, 0.505, 0.0), 0.294, 0.302), ((0, 0.535, 0.0), 0.245, 0.250)], 'fur', n=12, cap0='dark', cap1=False)
        s.loft([((0, 0.52, 0), 0.250, 0.256), ((0, 0.63, 0.01), 0.200, 0.205), ((0, 0.69, 0.02), 0.09, 0.09), ((0, 0.70, 0.02), 0, 0)], 'hat', n=10, cap0=False)
        for x in (-1, 1):
            s.tube([(x * 0.245, 0.38, 0.0), (x * 0.262, 0.22, -0.01), (x * 0.235, 0.10, -0.03)], [0.060, 0.070, 0.035], 'fur', n=5, flat=(1.3, 0.6), up=(0, 0, 1))
        s.blob((0, 0.715, 0.02), 0.052, 'fur', n=7, k=3)

    def hat_turban(self):
        s, L = self.s, self.L
        s.paint('wrap', 'cloth', L['hatColor'], stripes=dk(L['hatColor'], 0.12), stripe_way='along', stripe_n=3)
        for i, (y, R, r, tx, tz) in enumerate([(0.385, 0.215, 0.066, 5, 9), (0.430, 0.215, 0.070, -4, -13), (0.485, 0.180, 0.072, 6, 11), (0.535, 0.120, 0.068, -4, -8)]):
            s.ringtube((0, y, 0.0), R, r, 'wrap', n=12, k=5, rot=(90 + tx, 0, tz))
        s.blob((0, 0.585, 0.0), (0.085, 0.05, 0.085), 'trim', n=8, k=3)
        s.gem((0, 0.475, -0.285), 0.042, 0.12, 'gem', n=6)
        s.ringtube((0, 0.462, -0.272), 0.046, 0.012, 'gold', n=8, k=4)
        s.tube(bend([(0.08, 0.40, 0.24), (0.14, 0.24, 0.29), (0.13, -0.02, 0.25)], 4), [0.055, 0.075, 0.085, 0.080, 0.05], 'wrap', n=4, flat=(1, 0.28), bone='Head')

    def hat_laurel(self):
        s, L = self.s, self.L
        s.paint('bay', 'leaf', L['hatColor'], tip=0.6)
        for x in (-1, 1):
            for i in range(6):
                a = math.radians(18 + 25 * i)
                p = vec(x * math.sin(a) * 0.248, 0.395 + 0.016 * (i % 2), -math.cos(a) * 0.255)
                with s.at(p, euler(0, -x * math.degrees(a), 0) @ euler(12, 0, -x * (62 if i % 2 else 30))):
                    s.slab([(0, -0.02), (0.034, 0.035), (0, 0.125), (-0.034, 0.035)], 0.014, 'bay', bulge=0.008)

    def hat_flowercrown(self):
        s = self.s
        s.paint('leafy', 'leaf', C(0.30, 0.58, 0.22))
        cols = [C(1, 0.55, 0.72), C(1, 0.94, 0.92), C(1, 0.80, 0.25)]
        for i in range(3):
            s.paint('petal%d' % i, 'leaf', cols[i], veins=False, tip=0.3)
        s.paint('pollen', 'plain', C(0.95, 0.68, 0.18))
        s.ringtube((0, 0.415, 0.01), 0.232, 0.018, 'leafy', n=12, k=4, rot=(90, 0, 0))
        for i in range(9):
            a = math.radians(40 * i + 10)
            p = vec(math.sin(a) * 0.245, 0.420 + 0.012 * (i % 2), -math.cos(a) * 0.255 + 0.01)
            with s.at(p, euler(0, -math.degrees(a), 0) @ euler(-28, 0, 0)):
                k = 5
                s.slab([(0.058 * math.sin(j * math.pi / k) * (1 if j % 2 == 0 else 0.55), 0.058 * math.cos(j * math.pi / k) * (1 if j % 2 == 0 else 0.55)) for j in range(2 * k)], 0.014, 'petal%d' % (i % 3), bulge=0.010)
                s.blob((0, 0, -0.018), 0.017, 'pollen', n=5, k=2)
                s.slab([(-0.055, -0.01), (0, -0.075), (0.055, -0.01)], 0.010, 'leafy', c=(0, 0, 0.012))

    def hat_veil(self):
        s, L = self.s, self.L
        s.paint('veil', 'cloth', L['hatColor'], folds=5, fold=0.45, trims=[(0.93, 1, L['trim'])])
        self.cap(0.455, 0.34, 0.25, 1.12, 'trim', top=0.545)

        def p(u, v):
            a = math.radians(64 + 232 * u)
            r = lerp(0.245, 0.335, v) * (1 + 0.05 * v * math.sin(u * 6 * math.tau))
            return vec(math.sin(a) * r, lerp(0.47, -0.32, v), -math.cos(a) * r * 1.05)
        s.sheet(p, 11, 4, 0.016, 'veil', bone=lambda q: 'Head' if q[1] > 0 else [('Head', 0.4), ('Spine', 0.6)])

    def hat_straw(self):
        s, L = self.s, self.L
        s.paint('straw', 'wicker', L['hatColor'], weave=(30, 7))
        self.brim(0.430, 0.2, 0.46, 'straw', droop=0.055, wave=0.03, n=16)
        s.loft([((0, 0.42, 0), 0.238, 0.244), ((0, 0.52, 0), 0.226, 0.232), ((0, 0.60, 0.005), 0.170, 0.175), ((0, 0.615, 0.005), 0.05, 0.05)], 'straw', n=12, cap0=False)
        s.belt((0, 0.462, 0), 0.238, 0.244, 0.048, 0.009, 'trim', n=12)

    def hat_leaves(self):
        s, L = self.s, self.L
        s.paint('canopy', 'foliage', L['hatColor'], color2=lt(L['hatColor'], 0.35), freq=9.0)
        for i in range(8):
            a = i * 0.785
            s.blob((math.sin(a) * 0.21, 0.49 + (i % 2) * 0.09, math.cos(a) * 0.21), 0.155 + 0.02 * (i % 3), 'canopy', n=7, k=4, shape=lambda p, i=i: p * (1 + 0.14 * math.sin(p[0] * 40 + i) * math.cos(p[2] * 37)))
        s.blob((0, 0.70, 0), (0.20, 0.17, 0.20), 'canopy', n=8, k=4)
        for x in (-1, 0, 1):
            s.spike((x * 0.13, 0.66, 0.02), (x * 0.30, 0.98 - 0.10 * abs(x), 0.05), 0.026, 'bark', n=4, curl=(0, 0.04, 0))

    # ------------------------------------------------------------ what they carry (built upright at the hand)
    def pole(self, H, y0, y1, r=0.032, mat='wood', knots=True):
        s = self.s
        k = 6
        pts = [H * [1, 0, 1] + vec(0.008 * math.sin(i * 2.1) * knots, lerp(y0, y1, i / k), 0.008 * math.cos(i * 1.7) * knots) for i in range(k + 1)]
        s.tube(pts, [r * (1.0 + 0.14 * (i % 2) * knots) for i in range(k + 1)], mat, n=6)
        return pts[-1]

    def item_Staff(self, H, x):
        s = self.s
        t = self.pole(H, 0.02, 2.05)
        for k in range(4):
            a = k * math.pi / 2 + 0.4
            d = vec(math.sin(a), 0, math.cos(a))
            s.tube([t + [0, -0.06, 0], t + d * 0.095 + [0, 0.07, 0], t + d * 0.075 + [0, 0.23, 0], t + d * 0.018 + [0, 0.33, 0]], [0.026, 0.024, 0.018, 0.003], 'wood', n=4)
        s.gem(t + [0, 0.16, 0], 0.068, 0.23, 'gem', n=6)
        s.belt(t + [0, -0.05, 0], 0.036, 0.036, 0.055, 0.010, 'gold', n=7)
        s.belt(vec(H[0], 0.07, H[2]), 0.034, 0.034, 0.075, 0.008, 'iron', n=7)

    def item_StarStaff(self, H, x):
        s = self.s
        s.paint('silver', 'wood', C(0.74, 0.76, 0.84), grain='y')
        t = self.pole(H, 0.02, 2.12, mat='silver')
        for q in (-1, 1):
            s.tube(bend([t + [0, -0.04, 0], t + [q * 0.17, 0.10, 0], t + [q * 0.20, 0.36, 0], t + [q * 0.07, 0.56, 0]], 5), [0.030, 0.034, 0.030, 0.024, 0.016, 0.003], 'gold', n=5)
        s.gem(t + [0, 0.28, 0], 0.085, 0.34, 'gem', n=6)
        s.ringtube(t + [0, 0.28, 0], 0.165, 0.011, 'gold', n=12, k=4, rot=(72, 0, 18))
        s.belt(t + [0, -0.06, 0], 0.036, 0.036, 0.07, 0.011, 'gold', n=7)

    def item_IceStaff(self, H, x):
        s = self.s
        s.paint('silver', 'wood', C(0.72, 0.80, 0.90), grain='y')
        t = self.pole(H, 0.02, 2.02, mat='silver')
        for k in range(5):
            a = k * math.tau / 5
            s.gem(t + vec(math.sin(a) * 0.055, 0.13, math.cos(a) * 0.055), 0.040, 0.30 + 0.05 * (k % 2), 'gem', n=5, rot=euler(0, math.degrees(a), 0) @ euler(26, 0, 0))
        s.gem(t + [0, 0.22, 0], 0.060, 0.50, 'gem', n=6)
        s.belt(t + [0, -0.03, 0], 0.040, 0.040, 0.08, 0.012, 'white', n=7)

    def item_VineStaff(self, H, x):
        s = self.s
        s.paint('vine', 'plain', C(0.34, 0.50, 0.18)); s.paint('vleaf', 'leaf', C(0.34, 0.66, 0.24)); s.paint('bloom', 'leaf', C(1.0, 0.56, 0.74), color2=C(1, 0.85, 0.9), veins=False)
        s.paint('pollen', 'plain', C(1, 0.80, 0.25))
        t = self.pole(H, 0.02, 2.0)
        n = 16
        s.tube([H * [1, 0, 1] + vec(math.sin(i * 0.95) * 0.045, 0.25 + 1.75 * i / n, math.cos(i * 0.95) * 0.045) for i in range(n + 1)], 0.016, 'vine', n=4)
        for i in range(5):
            a, y = i * 2.2, 0.55 + 0.30 * i
            with s.at(H * [1, 0, 1] + vec(math.sin(a) * 0.05, y, math.cos(a) * 0.05), euler(0, math.degrees(a), 0) @ euler(55, 0, 0)):
                s.slab([(0, 0), (0.045, 0.06), (0, 0.16), (-0.045, 0.06)], 0.012, 'vleaf', bulge=0.007)
        for i in range(7):
            with s.at(t + [0, 0.03, 0], euler(0, i * 360 / 7, 0) @ euler(38, 0, 0)):
                s.slab([(-0.03, 0), (0.03, 0), (0.062, 0.12), (0, 0.20), (-0.062, 0.12)], 0.014, 'bloom', bulge=0.010)
        s.blob(t + [0, 0.085, 0], (0.052, 0.045, 0.052), 'pollen', n=7, k=3)

    def item_BalanceStaff(self, H, x):
        s = self.s
        t = self.pole(H, 0.02, 2.05)
        s.tube(bend([t + [-0.30, 0.06, 0], t + [-0.15, 0.0, 0], t, t + [0.15, 0.0, 0], t + [0.30, 0.06, 0]], 6), [0.012, 0.018, 0.022, 0.026, 0.022, 0.018, 0.012], 'gold', n=5)
        for q in (-1, 1):
            e = t + [q * 0.30, 0.05, 0]
            for a in (0, 2.1, 4.2):
                s.tube([e, e + [math.sin(a) * 0.085, -0.22, math.cos(a) * 0.085]], 0.005, 'gold', n=3)
            with s.at(e + [0, -0.235, 0]):
                s.lathe([(0.03, -0.022), (0.10, 0.012), (0.105, 0.018), (0.02, 0.0)], 'gold', n=9)
        for k in range(8):
            a = k * math.pi / 4
            s.spike(t + [math.sin(a) * 0.06, 0.16 + math.cos(a) * 0.06, 0], t + [math.sin(a) * 0.13, 0.16 + math.cos(a) * 0.13, 0], 0.020, 'gold', n=4, steps=1)
        s.gem(t + [0, 0.16, 0], 0.062, 0.075, 'gem', n=8, rot=(90, 0, 0))

    def item_FlameRod(self, H, x):
        s = self.s
        s.paint('flame', 'glow', C(1, 0.42, 0.08), cool=C(1, 0.2, 0.05))
        s.tube([H + [0, -0.16, 0], H + [0, 0.50, 0]], [0.022, 0.030], 'iron', n=6)
        with s.at(H + [0, 0.50, 0]):
            s.lathe([(0.03, -0.02), (0.10, 0.09), (0.085, 0.10), (0.02, 0.05)], 'gold', n=8)
        self.flame(H + [0, 0.56, 0], 0.075, 0.27)

    def flame(self, p, r, h, mat='flame'):
        s = self.s
        s.tube([p, p + [0, h * 0.28, 0], p + [r * 0.2, h * 0.62, 0], p + [-r * 0.25, h, 0]], [r * 0.55, r, r * 0.55, 0.001], mat, n=6)

    def item_SparkRod(self, H, x):
        s = self.s
        s.paint('copper', 'metal', C(0.80, 0.42, 0.20))
        s.tube([H + [0, -0.18, 0], H + [0, 0.55, 0]], [0.024, 0.026], 'copper', n=6)
        for k in range(3):
            s.ringtube(H + [0, 0.26 + 0.10 * k, 0], 0.075 - 0.012 * k, 0.015, 'gold', n=9, k=4, rot=(90, 0, 0))
        s.gem(H + [0, 0.68, 0], 0.070, 0.25, 'gem', n=5)

    def item_SkullCane(self, H, x):
        s = self.s
        s.paint('ebony', 'wood', C(0.17, 0.12, 0.17), grain='y'); s.paint('bone', 'plain', C(0.92, 0.87, 0.72))
        s.tube([vec(H[0], 0.02, H[2]), H + [0, 0.02, 0]], [0.018, 0.028], 'ebony', n=6)
        c = H + [0, 0.115, 0]
        s.blob(c, (0.078, 0.080, 0.088), 'bone', n=8, k=5)
        s.box(c + [0, -0.072, -0.030], (0.078, 0.052, 0.060), 'bone', bevel=0.012)
        for q in (-1, 1):
            s.blob(c + [q * 0.032, 0.008, -0.074], (0.021, 0.024, 0.016), 'gem', n=6, k=2)
        s.belt(H + [0, 0.02, 0], 0.030, 0.030, 0.035, 0.008, 'gold', n=7)

    def item_OpenBook(self, H, x):
        s = self.s
        s.paint('cover', 'leather', mix(self.L['main'], C(0.45, 0.12, 0.10), 0.6)); s.paint('page', 'paper', C(1.0, 0.94, 0.74), lines=9)
        p = H + [0, 0.16, -0.12]
        for q in (-1, 1):
            s.box(p + [q * 0.125, 0.012, 0], (0.25, 0.022, 0.34), 'cover', rot=(-14, 0, q * 13), bevel=0.006)
            s.box(p + [q * 0.118, 0.045, 0], (0.225, 0.040, 0.31), 'page', rot=(-14, 0, q * 13), bevel=0.010)
        s.gem(p + [0, 0.26, 0], 0.045, 0.15, 'gem', n=5)
        for k in range(3):
            a = k * 2.1
            s.gem(p + [math.sin(a) * 0.14, 0.22 + 0.05 * k, math.cos(a) * 0.09], 0.016, 0.05, 'gem', n=4)

        def shine(t, names):
            m = t.mat == names.index('page'); t.glow[m] = 0.35
        s.decal(shine)

    def item_Halberd(self, H, x):
        s = self.s
        t = self.pole(H, 0.02, 2.10, 0.030, knots=False)
        s.spike(t + [0, -0.02, 0], t + [0, 0.36, 0], 0.036, 'steel', n=4, flat=(1.3, 0.6))
        s.slab([(0.02, -0.10), (0.15, -0.17), (0.235, -0.06), (0.250, 0.06), (0.17, 0.17), (0.02, 0.08)], 0.030, 'steel', c=t + [0, -0.10, 0], bulge=0.012)
        s.slab([(-0.02, 0.05), (-0.16, -0.06), (-0.02, -0.04)], 0.026, 'steel', c=t + [0, -0.08, 0])
        s.belt(t + [0, -0.22, 0], 0.036, 0.036, 0.06, 0.010, 'gold', n=6)
        s.spike(t + [0, -0.25, 0], t + [0.04, -0.52, 0.05], 0.045, 'main', n=5)

    def item_Flag(self, H, x):
        s = self.s
        s.paint('flag', 'cloth', C(0.95, 0.94, 0.90), folds=0, trims=[(0.93, 1.0, C(0.6, 0.1, 0.12))])
        t = self.pole(H, 0.02, 2.20, 0.026, knots=False)
        s.sheet(lambda u, v: t + vec(-x * u * 0.56, -0.05 - 0.40 * v - 0.05 * u * u, 0.045 * math.sin(u * 7)), 6, 3, 0.014, 'flag')
        s.blob(t + [0, 0.02, 0], 0.040, 'gold', n=7, k=3)

    def item_Pitchfork(self, H, x):
        s = self.s
        t = self.pole(H, 0.02, 1.90, 0.027)
        s.tube(bend([t + [-0.15, 0.10, 0], t + [-0.12, 0.0, 0], t, t + [0.12, 0.0, 0], t + [0.15, 0.10, 0]], 6), 0.017, 'iron', n=4)
        for k in (-1, 0, 1):
            s.spike(t + [k * 0.15, 0.08 if k else 0.0, 0], t + [k * 0.13, 0.42, -0.03], 0.019, 'iron', n=4)

    def item_Pickaxe(self, H, x):
        s = self.s
        a, b = H + [0, -0.22, 0.05], H + [0, 0.62, -0.06]
        s.tube([a, (a + b) / 2, b], [0.028, 0.026, 0.034], 'wood', n=6)
        s.tube(bend([b + [0, -0.12, 0.36], b + [0, -0.01, 0.20], b + [0, 0.02, 0], b + [0, -0.01, -0.20], b + [0, -0.12, -0.36]], 8), [0.004, 0.026, 0.036, 0.042, 0.048, 0.042, 0.036, 0.026, 0.004], 'steel', n=5)
        s.belt(b + [0, 0.0, 0], 0.040, 0.040, 0.10, 0.012, 'iron', n=6)

    def item_Cane(self, H, x):
        s = self.s
        s.tube(bend([vec(H[0], 0.02, H[2]), H + [0, -0.30, 0], H + [0, 0.02, 0], H + [0, 0.12, -0.05], H + [0, 0.08, -0.14], H + [0, 0.0, -0.14]], 9), 0.024, 'wood', n=6)
        s.belt(vec(H[0], 0.05, H[2]), 0.026, 0.026, 0.05, 0.006, 'brass', n=6)

    def _book(self, H, cover, x):
        s = self.s
        s.paint('cover', 'leather', cover); s.paint('page', 'paper', PAPER)
        with s.at(H + [0, 0.07, -0.035], (-24, x * 16, 0)):
            s.box((0, 0, 0), (0.285, 0.36, 0.088), 'cover', bevel=0.010)
            s.box((x * 0.012, 0, 0), (0.285, 0.325, 0.062), 'page')
            for q in (-1, 1):
                s.box((-x * 0.115, q * 0.135, 0), (0.062, 0.062, 0.096), 'gold', bevel=0.008)
            s.slab([(0, 0.06), (0.05, 0), (0, -0.06), (-0.05, 0)], 0.012, 'gold', c=(0, 0, -0.048))

    def item_Book(self, H, x):
        self._book(H, mix(self.L['main'], C(0.5, 0.15, 0.12), 0.45), x)

    def item_Ledger(self, H, x):
        self._book(H, C(0.20, 0.36, 0.24), x)

    def item_Lantern(self, H, x, glass=C(1.0, 0.72, 0.28)):
        s = self.s
        s.paint('lampglass', 'glow', glass, hot=lt(glass, 0.75))
        s.ringtube(H + [0, -0.075, 0], 0.050, 0.010, 'iron', n=9, k=4)
        c = H + [0, -0.30, 0]
        with s.at(c):
            s.lathe([(0.0, 0.175), (0.030, 0.165), (0.105, 0.105), (0.110, 0.090)], 'iron', n=8)
            s.lathe([(0.062, 0.095), (0.082, 0.0), (0.062, -0.095)], 'lampglass', n=8)
            s.lathe([(0.105, -0.085), (0.112, -0.11), (0.085, -0.135)], 'iron', n=8)
            for k in range(4):
                a = math.radians(45 + 90 * k)
                s.tube([(math.sin(a) * 0.098, 0.095, math.cos(a) * 0.098), (math.sin(a) * 0.105, 0, math.cos(a) * 0.105), (math.sin(a) * 0.098, -0.095, math.cos(a) * 0.098)], 0.011, 'iron', n=4)

    def item_SignalLamp(self, H, x):
        self.item_Lantern(H, x, C(1.0, 0.25, 0.14))

    def item_Hammer(self, H, x):
        s = self.s
        s.tube([H + [0, 0.10, 0.02], H + [0, -0.40, -0.03]], [0.022, 0.028], 'wood', n=6)
        s.box(H + [0, -0.42, -0.03], (0.13, 0.135, 0.30), 'iron', bevel=0.022)
        s.belt(H + [0, -0.33, -0.022], 0.030, 0.030, 0.05, 0.008, 'leather', n=6)

    def item_Tongs(self, H, x):
        s = self.s
        for q in (-1, 1):
            s.tube(bend([H + [q * 0.030, 0.12, 0], H + [q * 0.012, -0.12, 0], H + [-q * 0.045, -0.36, 0], H + [-q * 0.020, -0.52, 0]], 5), 0.014, 'iron', n=4)
        s.blob(H + [0, -0.16, 0], 0.026, 'brass', n=6, k=2)

    def item_Wrench(self, H, x):
        s = self.s
        s.tube([H + [0, 0.12, 0], H + [0, -0.34, 0]], [0.030, 0.026], 'steel', n=4, flat=(1.2, 0.6))
        s.slab([(-0.03, 0.05), (0.03, 0.05), (0.095, -0.03), (0.075, -0.13), (0.035, -0.11), (0.030, -0.045), (-0.030, -0.045), (-0.035, -0.11), (-0.075, -0.13), (-0.095, -0.03)], 0.036, 'steel', c=H + [0, -0.38, 0], bulge=0.0)

    def item_Keys(self, H, x):
        s = self.s
        s.ringtube(H + [0, -0.105, 0], 0.075, 0.010, 'gold', n=10, k=4, rot=(0, 70, 0))
        for k in (-1, 0, 1):
            with s.at(H + [0.0, -0.18, k * 0.035], euler(k * 16, 0, 0)):
                s.ringtube((0, -0.02, 0), 0.026, 0.007, 'gold' if k else 'iron', n=7, k=3, rot=(0, 90, 0))
                s.box((0, -0.115, 0), (0.014, 0.14, 0.014), 'gold' if k else 'iron')
                s.box((0, -0.165, 0.022), (0.012, 0.036, 0.034), 'gold' if k else 'iron')

    def item_Scroll(self, H, x):
        s = self.s
        c = H + [0, 0.05, -0.05]
        s.tube([c + [-0.20, 0, 0], c + [0.20, 0, 0]], 0.046, 'paper', n=8)
        for q in (-1, 1):
            s.tube([c + [q * 0.20, 0, 0], c + [q * 0.255, 0, 0]], [0.026, 0.034], 'wood', n=6)
        s.belt(c, 0.048, 0.048, 0.045, 0.006, 'trim', n=8, tilt=(0, 0, 90))
        s.blob(c + [0, 0, -0.050], (0.026, 0.026, 0.012), 'mouth', n=7, k=2)

    def item_Telescope(self, H, x):
        s = self.s
        d = vec(-x * 0.10, 0.62, -0.72); d /= np.linalg.norm(d)
        a = H - d * 0.10
        s.tube([a, a + d * 0.24], [0.046, 0.046], 'brass', n=9)
        s.tube([a + d * 0.22, a + d * 0.44], [0.038, 0.038], 'leather', n=9)
        s.tube([a + d * 0.42, a + d * 0.60, a + d * 0.62], [0.032, 0.036, 0.048], 'brass', n=9)
        s.tube([a + d * 0.21, a + d * 0.245], 0.052, 'brass', n=9)

    def item_Trowel(self, H, x):
        s = self.s
        s.tube([H + [0, 0.10, 0], H + [0, -0.10, 0]], [0.026, 0.022], 'wood', n=6)
        s.tube([H + [0, -0.09, 0], H + [0, -0.17, -0.02]], 0.012, 'iron', n=4)
        s.slab([(-0.055, 0), (0.055, 0), (0.050, -0.14), (0, -0.22), (-0.050, -0.14)], 0.016, 'steel', c=H + [0, -0.16, -0.02], bulge=0.008)

    def item_Mug(self, H, x):
        s = self.s
        s.paint('mug', 'wood', C(0.58, 0.36, 0.18), grain='y', planks=26, gap=0.004); s.paint('foam', 'plain', C(0.99, 0.95, 0.82), brush=0.12)
        with s.at(H + [-x * 0.075, 0.045, -0.045]):
            s.lathe([(0.082, -0.115), (0.088, 0.0), (0.080, 0.125)], 'mug', n=9)
            for y in (-0.075, 0.080):
                s.belt((0, y, 0), 0.087, 0.087, 0.026, 0.005, 'iron', n=9)
            s.blob((0, 0.135, 0), (0.092, 0.048, 0.092), 'foam', n=8, k=3)
            s.blob((0.055, 0.115, -0.055), (0.036, 0.05, 0.030), 'foam', n=6, k=3)

    def item_Candle(self, H, x):
        s = self.s
        s.paint('wax', 'plain', C(0.97, 0.90, 0.70)); s.paint('flame', 'glow', C(1, 0.62, 0.15))
        with s.at(H + [-x * 0.02, 0.02, -0.055]):
            s.lathe([(0.03, -0.03), (0.115, 0.0), (0.120, 0.016), (0.03, 0.004)], 'brass', n=10)
            s.lathe([(0.045, 0.0), (0.040, 0.10), (0.042, 0.19), (0.030, 0.195)], 'wax', n=7)
            s.ringtube((0.13, 0.015, 0), 0.030, 0.008, 'brass', n=7, k=3, rot=(90, 0, 0))
            self.flame(vec(0, 0.20, 0), 0.026, 0.12)

    def item_Lasso(self, H, x):
        s = self.s
        s.paint('rope', 'rope', C(0.80, 0.64, 0.36), turns=60)
        for k in range(3):
            s.ringtube(H + [x * 0.02 * k, -0.19 - 0.012 * k, 0.012 * k], 0.165 - 0.012 * k, 0.017, 'rope', n=12, k=4, rot=(6 * k, 82 + 8 * k, 0), sy=1.12)

    def item_Net(self, H, x):
        s = self.s
        s.paint('net', 'wicker', C(0.62, 0.54, 0.36), weave=(12, 9)); s.paint('cork', 'plain', C(0.88, 0.44, 0.18))
        s.tube(bend([H + [0, 0.08, 0], H + [0, -0.12, 0], H + [0.02, -0.34, 0], H + [0, -0.52, 0.02]], 5), [0.05, 0.10, 0.155, 0.165, 0.12, 0.03], 'net', n=8, flat=(1, 0.7))
        for k in range(4):
            a = k * 1.6
            s.blob(H + [math.sin(a) * 0.15, -0.28 - 0.06 * k, math.cos(a) * 0.10], 0.038, 'cork', n=6, k=3)

    def item_Pan(self, H, x):
        s = self.s
        with s.at(H + [-x * 0.03, 0.035, -0.16], (-8, 0, 0)):
            s.lathe([(0.12, -0.03), (0.205, 0.035), (0.212, 0.035), (0.125, -0.012), (0.0, -0.012)], 'iron', n=12, cap0=True)
            for k in range(4):
                a = k * 1.7
                s.gem((math.sin(a) * 0.055, 0.006, math.cos(a) * 0.055), 0.022, 0.035, 'gold', n=5)

    def item_Quill(self, H, x):
        s = self.s
        s.paint('feather', 'leaf', C(0.96, 0.95, 0.90), tip=0.3, color2=self.L['trim'], c0=0.7)
        s.slab([(0, 0), (0.030, 0.10), (0.045, 0.24), (0.010, 0.38), (-0.030, 0.26), (-0.022, 0.10)], 0.012, 'feather', c=H + [0, 0.02, -0.03], rot=euler(-18, 40, 14), bulge=0.005)
        s.spike(H + [0, 0.03, -0.03], H + [0, -0.10, -0.07], 0.010, 'dark', n=4, steps=1)

    def item_Wand(self, H, x):
        s = self.s
        d = vec(-x * 0.12, 0.70, -0.62); d /= np.linalg.norm(d)
        s.tube([H - d * 0.10, H + d * 0.12, H + d * 0.32], [0.026, 0.019, 0.015], 'wood', n=6)
        s.gem(H + d * 0.38, 0.034, 0.10, 'gem', n=5)
        s.tube([H + d * 0.29, H + d * 0.325], 0.024, 'gold', n=6)


def sculpt(name, look):
    return Person(name, look).build()


def triangles_of(s):
    return s.tris()
