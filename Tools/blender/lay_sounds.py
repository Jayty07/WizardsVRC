"""What can be heard where, in the hubs: everything that would make a sound does, as you come up to it. A line a kind of thing: its models, its loop (Audio/Ambient), how loud,
how near for all of it (m), how far for the last of it, how far apart two of a kind may be heard (the rest keep quiet, or there'd be a hundred at once), how many at most."""
import math
import re

import numpy as np

from hublay import rot

HEARD = dict(
    Starfall=[('LongClock', 'Clock', .55, 1, 8, 4, 6), ('MetronomeTable', 'Clock', .4, 1, 6, 6, 3), ('GrinCauldron', 'Cauldron', .5, 1.2, 8, 11, 7), ('CommonsFount|WishPool', 'Fountain', .55, 2, 13, 8, 4), ('ParrotCage|BirdhouseLamp', 'Birds', .45, 3, 16, 26, 9),
              ('FishGlobe', 'FishTank', .45, 1, 6, 8, 4), ('KettleStove|TeapotStove|TeaHouse', 'Kettle', .45, 1, 7, 8, 5), ('Gramophone', 'Vinyl', .45, 1, 6, 12, 7), ('BeeHouse', 'Bees', .4, 1.5, 9, 16, 5), ('CatTree|CatChair', 'Cats', .45, 1.5, 9, 16, 5),
              ('StormCoil|StormJars', 'Coil', .45, 1.5, 10, 9, 3), ('GreatOrrery', 'Orrery', .5, 2, 12, 6, 2), ('GhostChoir', 'Choir', .5, 3, 14, 6, 1), ('Penguin', 'Penguins', .45, 2, 12, 15, 2), ('HotSpring', 'HotSpring', .55, 2, 12, 8, 3),
              ('PotWheel', 'Wheel', .4, 1, 6, 9, 2), ('CatRange|GingerOven', 'Kitchen', .5, 1.5, 9, 7, 2), ('PhoenixForge', 'Smithy', .55, 2, 13, 6, 1), ('CarouselBase', 'Carousel', .55, 6, 28, 5, 1), ('CardCatalogue|RavenDesk|WormDesk', 'Pages', .5, 1.5, 8, 14, 4),
              ('BarRun|TapBar|KegDen', 'Glasses', .5, 2, 10, 10, 4), ('CanalBridge', 'Stream', .45, 3, 16, 20, 8), ('GameTable|CardCastle', 'Coins', .35, 1.5, 7, 12, 2)],
    Archrock=[('StationClock', 'Clock', .5, 1.5, 9, 6, 1), ('Cauldron|StewPot', 'Cauldron', .45, 1.2, 8, 10, 4), ('Stove|ClayOven', 'Kitchen', .4, 1.2, 8, 12, 3), ('WindPump', 'Mill', .55, 4, 26, 10, 2), ('SteamHouse|Engine', 'Engine', .4, 3, 18, 12, 2),
              ('FloorBarn', 'Hooves', .5, 3, 14, 6, 1), ('CrystalKiln', 'Smithy', .5, 2, 12, 8, 1), ('CopperTub|HotTub', 'HotSpring', .5, 1.5, 10, 8, 2), ('BarFront', 'Glasses', .45, 2, 10, 12, 2), ('SlotMachine|CardTable', 'Coins', .4, 1.5, 9, 10, 3),
              ('BookTower', 'Pages', .45, 1.5, 8, 14, 2), ('Telegraph|TypeCase', 'Telegraph', .5, 1.2, 8, 6, 2), ('PetHouse', 'Cats', .4, 1.5, 9, 6, 1), ('PotFlowers|Sunflowers', 'Bees', .35, 1.5, 8, 26, 3), ('FallsScreen', 'Falls', .5, 6, 34, 10, 1)],
    Bigdig=[('BlastFurnace|Smithing', 'Smithy', .5, 2.5, 16, 14, 3), ('KeyEngine|SetEngine|Engine', 'Engine', .45, 2, 13, 16, 7), ('Vat', 'Cauldron', .5, 1.5, 9, 8, 3), ('FishTank', 'FishTank', .5, 1.2, 7, 5, 1), ('Arcade', 'Arcade', .4, 1.5, 9, 10, 3), ('Belts', 'Belt', .4, 2, 11, 14, 5),
            ('FanHouse', 'Fan', .45, 3, 17, 12, 5), ('Canteen', 'Kitchen', .5, 2, 11, 6, 1), ('BackBar', 'Glasses', .45, 2, 10, 14, 4), ('SteamTub', 'HotSpring', .5, 1.5, 10, 6, 1), ('BookTower', 'Pages', .45, 1.5, 9, 16, 3), ('Spout', 'Stream', .4, 2, 13, 8, 4), ('DerrickTop', 'Engine', .5, 4, 24, 6, 1),
            ('Till', 'Coins', .35, 1.2, 7, 16, 3)])


def hear(L):
    """A mark for each: 'sound' (clip, volume, near, far), a metre up or at its middle."""
    import fill
    L.group = 'Sounds'; n = 0
    for kinds, clip, volume, near, far, apart, most in HEARD[L.name]:
        want = re.compile(r'(?:%s)\d*$' % kinds, re.I); at = []
        for q in L.items:
            if q['k'] == 'm' and want.search(q['model'].split('/')[1]):
                try:
                    lo, hi = np.array(fill.size(q['model']), float)
                except KeyError:
                    lo = hi = np.zeros(3)
                c = (lo + hi) / 2; c[1] = min(c[1], lo[1] + 1.2); at.append(q['pos'] + rot(q['turn']) @ (c * q['scale']))
        kept = []
        for p in sorted(at, key=lambda p: (round(float(p[1]), 1), round(math.atan2(p[0], p[2]), 2))):
            if len(kept) < most and all(np.linalg.norm(p - k) >= apart for k in kept):
                kept.append(p)
        for p in kept:
            L.mark('sound', p, 0, clip='Amb_' + clip, volume=volume, near=near, far=far); n += 1
        if not at:
            print('  sounds: nothing in %s is called %s' % (L.name, kinds))
    print('  sounds: %d things to hear in %s' % (n, L.name)); return L
