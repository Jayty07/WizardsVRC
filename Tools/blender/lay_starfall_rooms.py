"""What's in each room of Starfall Castle: its floor (rooms_starfall.py), its furniture, the clutter of people living there, and its magic.
A Room is a bay's own frame with a floor under it: whatever is put down stands on whatever height the floor has there."""
import math

import numpy as np

import lay_starfall as ls
from props_starfall import H, HALL, half, pt
from rooms_starfall import FLOORS, W


class Room:
    def __init__(self, L, i, name, walls=None, floor=None, up=False, **tiles):
        """i: the bay. walls: which Walls (0 beams, 1 vault, 2 coffers, 3 dome, 4 galleried, 5 two storeys). floor: a name in FLOORS."""
        self.L, self.i, self.base = L, i, HALL + (H if up else 0); self.F = FLOORS[floor or name]; L.group = name; self.name = name; self.w = W; self.lift = 0.0
        with self.here():
            if walls is not None:
                L.put('Starfall/Walls%d' % walls, (0, 0, 0), solid=True, **tiles)
            L.put('Starfall/Floor' + (floor or name), (0, 0, 0), solid=True, **tiles); [L.box(p, z, turn=t, name='StairWalk') for p, z, t in self.F.boxes()]

    def here(self):
        return ls.bay(self.L, self.i, self.base)

    def y(self, x, z, up=None):
        """The floor's height; up: stand on this height instead (a loft's)."""
        return up if up is not None else self.F.y(x, z)

    def p(self, x, z, dy=0.0, up=None):
        return np.array([x, self.y(x, z, up) + dy, z])

    def put(self, model, x, z, yaw=0, dy=0.0, up=None, scale=1.0, sit=None, off=0.0, **k):
        """sit: how high its seat is, if it has one."""
        with self.here():
            self.L.put(model if '/' in model else 'Starfall/' + model, self.p(x, z, dy, up), yaw, scale, **k)
            if sit is not None:
                with self.L.at(self.p(x, z, 0, up), yaw):
                    [self.L.mark('seat', (q, 0, off), 0, h=sit) for q in (SITS.get(model, (0,)))]

    def float(self, model, x, y, z, yaw=0, name='Drift', scale=1.0, **k):
        """Something the magic holds up, y over the room's ground."""
        with self.here():
            self.L.put(model if '/' in model else 'Starfall/' + model, (x, y, z), yaw, scale, loose=True, name=name, **k)

    def wallside(self, model, q, z, dy=0.0, up=0.0, off=.34, scale=1.0, **k):
        """On or against a side wall (q -1 left, 1 right), facing into the room."""
        with self.here():
            self.L.put(model if '/' in model else 'Starfall/' + model, (q * (half(z) - off), up + dy, z), -q * 90, scale, **k)

    def mark(self, kind, x, z, yaw=0, dy=0.0, up=None, **k):
        with self.here():
            self.L.mark(kind, self.p(x, z, dy, up), yaw, **k)

    def lamp(self, x, y, z, colour='#ffd0a0', reach=13, strength=1.2):
        with self.here():
            self.L.lamp((x, y, z), colour, reach, strength)


SITS = {'TheatreSeat': (-.42, .42), 'Room/Couch': (-.5, .5), 'Room/SeatBench': (-.6, 0, .6), 'Bench2': (-1, 0, 1)}


def theatre(L):
    """The Lantern Theatre. The rows climb, the balcony is behind them all, and nothing at all stands, hangs or drifts between a seat and the screen (sightlines.py checks it)."""
    R = Room(L, 3, 'Theatre', 5, Floor='Velvet', Floor2='Parquet', Side='Velvet', Step='Velvet', Cloth='Velvet', Paper='Damask', Ceil='Stars', Trim='Gold', Wood='Beams')
    R.put('Proscenium', 0, 0, up=0, Cloth='#b02040', Glow='#ffd070*1', Crystal='#8fd0ff*0.6')
    with R.here():
        L.mark('video', (0, 7.2, 25.05), 180, name='Theatre', w=13.7, h=7.8)
    R.mark('videopanel', 3.4, 1.5, 0, 1.4); R.mark('lampswitch', -3.4, 1.2, 0, 1.4, group='Theatre')
    for z, c in ((9.9, '#b02040'), (12.7, '#8a2a80'), (15.5, '#b02040')):
        for q in (-1, 1):
            for x in (2.35, 4.6, 6.85, 9.1):
                R.put('TheatreSeat', q * x, z + .012 * x * x, -q * x * 1.5, sit=.58, Paint=c, solid=.9)
    for k, x in enumerate((-7.4, -4.6, -1.9, 1.9, 4.6, 7.4)):                                        # down in front: cushions to lie back on
        R.put('FloorCushion%d' % (k % 3), x, 18.7 + .02 * x * x, x * -2, scale=1.35, Paint=('#ff9ac8', '#8fd0ff', '#ffd070')[k % 3], Cloth='#ffe8c8'); R.mark('seat', x, 18.6 + .02 * x * x, -x * 2, h=.26)
    for up, z, c in ((7.5, 5.35, '#8a2a80'), (8.55, 2.75, '#b02040')):                                # the balcony
        for q in (-1, 1):
            for x in ((2.9, 5.2, 7.5, 9.8) if z < 5 else (1.5, 3.8, 6.1, 8.4)):
                R.put('TheatreSeat', q * x, z - .010 * x * x * (z > 5), -q * x * 1.2, up=up, sit=.58, Paint=c, solid=.9)
    R.put('MagicLantern', -4.0, 1.5, 0, up=8.55, solid=.8, Glow='#fff0b0*1')
    # under the balcony: tickets, sweets, somewhere to wait
    R.put('SnackCart', -9.0, 1.9, 8, scale=1.15, Paint='#c8303a', Glass='#ffe8b0*0.6', solid=.9); R.put('Sight/TicketBooth', 9.3, 2.1, -6, scale=.85, solid=.9, Paint='#8a2050', Neon='#ffd070*0.9', Glow='#ffd070*0.9')
    [R.put('Stanchion', q * 4.9, 5.3 - .9 * j, 90, Cloth='#b02040') for q in (-1, 1) for j in (0, 1)]; [R.put('Room/SeatBench', q * 5.4, 7.9, 180, sit=.48, Paint='#8a2050') for q in (-1, 1)]; [R.put('Green/PotTopiary%d' % (q > 0), q * 2.3, 1.9, scale=1.4, Leaf='#58a84c', Pot='#ffd070') for q in (-1, 1)]
    [R.wallside('Poster%d' % k, q, z, 2.5, Glow='#ffe080*1') for k, (q, z) in enumerate(((-1, 7.2), (1, 7.2), (-1, 11.4), (1, 11.4)))]; [R.wallside('Poster%d' % k, q, z, 2.5, Glow='#ffe080*1') for k, (q, z) in enumerate(((1, 15.5), (-1, 15.5), (1, 19.7), (-1, 19.7)))]
    [R.wallside('Room/Sconce', q, z, 3.3, .75 - .1, scale=1.5, Crystal='#ffd890*1') for q in (-1, 1) for z in (9.27, 13.45, 17.63)]; [R.wallside('Starfall/Curtain2', q, z, 13.6, off=.5, scale=(1.5, 1.9, 1), Cloth='#8a2050') for q in (-1, 1) for z in (9.4, 13.6, 17.8)]
    R.lamp(0, 4.4, 3.4, '#ffc080', 11, 1.3); [R.lamp(q * 11, 3.4, z, '#ff9a80', 9, .9) for q in (-1, 1) for z in (11, 18)]; R.lamp(0, 11.6, 5, '#c890ff', 14, .9); R.lamp(0, 2.2, 21.5, '#ffb080', 9, .8)
    # the magic: popcorn that finds you, lights that keep to the walls, a sky for a ceiling
    [R.float('PopTub', q * x, y, z, k * 50, scale=1.3, Paint='#d8304a') for k, (q, x, y, z) in enumerate(((-1, 8.2, 2.9, 1.7), (-1, 9.9, 3.3, 1.6), (-1, 10.8, 2.6, 2.0), (1, 7.0, 3.4, 1.5), (1, 11.2, 3.0, 1.6)))]
