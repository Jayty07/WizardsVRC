"""A private room, wherever a hub puts one (props_dorm.py is what's in it; the game's DormRoom and DormKeeper run it): what's solid in it, whichever
furniture its owner has chosen. Every style of a thing keeps to the same place, so this is the same for all of them.

The room's own frame: the middle of its front wall's inside, on its floor, +z into the room. x -5.2 to 5.2, z 0 to 9, the ceiling at 4.7, a step up of .5 from
z 5.55 on; the door is props_starfall4.DOOR, the window in the end wall props_starfall4.SEA. Mark it with 'dorm' (n = its number)."""
from props_starfall4 import DOOR


def insides(L):
    d, w, h = DOOR
    for p, size in (((0, -.125, 2.8), (10.9, .25, 5.7)), ((0, .125, 7.35), (10.9, .75, 3.7)),                                   # the floor and the raised end
                    ((-5.35, 2.4, 4.5), (.3, 5.0, 9.3)), ((5.35, 2.4, 4.5), (.3, 5.0, 9.3)), ((0, 2.4, 9.15), (10.9, 5.0, .3)), ((0, 4.80, 4.5), (10.9, .2, 9.3)),
                    (((-5.2 + d - w / 2) / 2, 2.35, -.15), (d - w / 2 + 5.2, 4.7, .3)), (((d + w / 2 + 5.2) / 2, 2.35, -.15), (5.2 - d - w / 2, 4.7, .3)), ((d, (h + 4.7) / 2, -.15), (w, 4.7 - h, .3)),
                    ((-4.0, .78, 7.4), (2.5, .56, 2.1)), ((4.85, .90, 7.3), (.75, .80, 1.7)), ((-4.85, 1.5, 2.95), (.7, 3.0, 3.4)), ((4.72, 2.35, 2.9), (1.0, 4.7, 2.5)),          # bed, desk, shelves, hearth
                    ((-.02, .35, 2.9), (.85, .70, 2.1)), ((1.6, .35, 1.2), (.90, .70, .85)), ((0, .74, 8.68), (5.4, .48, .7))):                                       # settee, armchair, window seat
        L.box(p, size, name='Room')
    L.box((0, .20, 5.18), (3.8, .16, .92), turn=(-32.5, 0, 0), name='StairWalk')
