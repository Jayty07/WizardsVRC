"""The floors of Starfall Castle's rooms: where each goes up and down. The models (Starfall/Floor<Name>) are made from these in props_starfall3.py,
and lay_starfall_rooms.py asks them how high the floor is wherever it stands something. Places in a room's own metres (see floors.py)."""
import math

from floors import Floor, disc, rect, sector

T = math.tan(math.radians(7.5))


def W(z, o=.25):
    """Half a room's width, z in from its front wall."""
    return (90 + z) * T - o


def plan(top='tfloor', side='tside'):
    return Floor([(-W(0, 0), 0), (W(0, 0), 0), (W(26), 26), (-W(26), 26)], top, side)


FLOORS = {}


# ---- the Lantern Theatre: rows that climb away from the screen, and a balcony at the back, over the way in. Nothing stands between a seat and the screen.
f = FLOORS['Theatre'] = plan()
for z0, z1, h in ((8.8, 11.6, .6), (11.6, 14.4, .4), (14.4, 17.2, .2)):
    f.area(h, [(-W(z0) + 1.7, z0), (W(z0) - 1.7, z0), (W(z1) - 1.7, z1), (-W(z1) + 1.7, z1)])
f.stair((0, 7.5), (0, 8.8), 2.2, 0, .6)
f.area(.42, [(-W(23.9), 24.4), (-9, 23.9), (0, 23.6), (9, 23.9), (W(23.9), 24.4), (W(26), 26), (-W(26), 26)], 'tfloor2')
EDGE = [(-W(5.6), 5.6), (-8, 6.3), (0, 6.6), (8, 6.3), (W(5.6), 5.6)]
f.deck(7.5, [(-W(.9), .9), (W(.9), .9)] + EDGE[::-1], .42, 'tfloor', 'tceil', 'tcloth')
for q in (-1, 1):
    for x0, x1, h in ((1.35, 1.7, .35), (1.7, 2.05, .70), (2.05, 0, 1.05)):
        R = [(q * x0, .92), (q * (x1 or W(.92)), .92), (q * (x1 or W(3.3)), 3.3), (q * x0, 3.3)]; f.deck(7.5 + h, R, h, 'tfloor', 'twood', 'tcloth')
    f.post(q * 4.4, 5.9, 0, 7.08, .30, 'gold'); f.post(q * 9.4, 5.5, 0, 7.08, .30, 'gold'); f.wall((q * 1.15, 8.86), (q * (W(8.8) - 1.75), 8.86), .6, .22, .16, 'tcloth', 'gold')
for a, b in zip(EDGE, EDGE[1:]):
    f.wall(a, b, 7.5, .56, .14, 'tcloth', 'gold')
