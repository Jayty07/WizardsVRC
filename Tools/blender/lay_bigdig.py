"""World 3's hub laid out: Bigdig, cogwheels of town hung in the shaft its drill dug (props_bigdig.py has the plan). This has its materials, the shaft and what
turns in it, the cogs, the ways between them and the houses on them; lay_bigdig_rooms.py furnishes the insides, lay_bigdig_out.py everything out of doors.

    python3 build.py hubs Bigdig --part quick        -> WorldData/Hubs/Bigdig.txt, its picture and its map"""
import math

import numpy as np

from hublay import Lay
from props_bigdig import BOILER, COGS, DENS, GATES, HOTEL, LAKE, LEGS, NAMES, RG, RIM, RW, SHORE, TOP, WAYS, pt, wall_r, way_floor

WARM, LAMP, GOLD, TEAL, PINK = '#ffc078', '#ffb050', '#ffb840', '#50f0e0', '#ff60b8'


def look(L):
    t = L.tile
    t('Rock', 'Hub/VeinRock', '#dcc4d4', 7.0); t('Rock2', 'Hub/VeinRock', '#ffd8b0', 6.0); t('Rock3', 'Hub/VeinRock', '#b8a8c8', 9.0); t('RivetWarm', 'Hub/Rivet', '#d8b89c', 3.0); t('RivetCool', 'Hub/Rivet', '#9c9cb4', 3.0); t('Brass', 'Hub/Rivet', '#ffcf80', 2.2); t('Grating', 'Hub/HexGrate', '#ffd8a8', 1.6); t('Patch', 'Hub/PatchTin', '#c0a898', 4.0)
    t('CogPave', 'Hub/CogTile', '#fff0e8', 5.2); t('SootBrick', 'Hub/SootBrick', '#ffd8c8', 3.0); t('Boards', 'Hub/Decking', '#c89c84', 2.8); t('Parquet', 'Hub/Parquet', '#e0a888', 2.8); t('Panels', 'Hub/Panelling', '#ffe0d0', 2.6); t('Copper', 'Hub/CopperShingle', '#ffffff', 2.8); t('Pipes', 'Hub/Pipework', '#ffffff', 3.2); t('Hazard', 'Hub/Hazard', '#ffffff', 2.0)
    t('Quilt', 'Hub/Quilted', '#9a3a50', 1.6); t('QuiltTeal', 'Hub/Quilted', '#2f8f88', 1.6); t('QuiltCream', 'Hub/Quilted', '#f0dcb8', 1.6); t('Tartan', 'Hub/Tartan', '#ffffff', 2.4); t('NeonCarpet', 'Hub/NeonCarpet', '#ffffff', 2.8); t('Dance', 'Hub/DanceTile', '#ffffff', 4.0, .75); t('Velvet', 'Street/Velvet', '#8a3a70', 2.4); t('Marble', 'Hub/Marble', '#e8d8e0', 3.0); t('Chequer', 'Hub/Chequer', '#ffe8d8', 2.4)
    for n, c in dict(Red='#b8483c', Teal='#3f9a90', Cream='#f4e2c0', Plum='#8a4a80', Mustard='#d89a38', Blue='#4a70b0').items():
        t('Enamel' + n, 'Hub/Rivet', c, 2.4)
    for n, c in dict(Plum='#7a3a68', Teal='#2f7a78', Mustard='#c88a34', Red='#a83c3c').items():
        t('Damask' + n, 'Hub/PaleDamask', c, 2.2)
    t('TinCream', 'Hub/PressedTin', '#ffe8c8', 2.0); t('TinCopper', 'Hub/PressedTin', '#e09870', 2.0); t('Moss', 'Terrain/Grass', '#7ac8a8', 3.4); t('Water', 'Hub/Lode', '#ffffff', 6.0, 1.0); t('Lava', 'Hub/Lode', '#ffffff', 5.0, 1.0); t('Spring', 'Hub/Marble', '#4cc4c0', 2.2, .4); t('Veil', 'Hub/Veil', '#ffffff', 3.2, .8); t('Stone', 'Terrain/StoneWall', '#c8a8b0', 2.8); t('Sludge', 'Hub/Marble', '#58d088', 2.6, .35)
    L.wear(Rock='Rock', Rock2='Rock2', Rock3='Rock3', Plate='RivetWarm', Plate2='RivetCool', Grate='Grating', Deck='Boards', Pave='CogPave', Under='Patch', Brick='SootBrick', Wall='RivetWarm', Wall2='SootBrick', Trim='Brass', Floor='Parquet', Floor2='Tartan', Step='Grating', Side='Brass', Paper='Panels', Paper2='DamaskPlum', Back='Boards', Ceil='TinCopper', Roof='Copper', Copper='Copper', Pipe='Pipes',
           Cloth='Tartan', Quilt='Quilt', Metal='RivetCool', Water='Water', Hazard='Hazard', Neon='Dance', Stone='Stone', Wood='Brass', Tile='Chequer', Grass='Moss', Leaf='Moss', Bark='Boards', Veil='Veil', Bed='Rock2', Dance='Dance')
    L.look.update(Rock='#7a6078', Leaf='#48b098', Tuft='#60c8a0', Petal='#ff80c0', Cap='#40d8c8', Pot='#b87840', Glow='#ffc860*0.85', Glass='#ffd890*0.9', Crystal='#ffcc50*0.6', Paint='#b8483c', Fabric='#3f9a90', Neon='#40f0e0*0.9', Neon2='#ff50b0*0.9')


HUB = ((0, 0, 0), 0)


def cog(name):
    x, z, y, R, well = COGS[name]; return (x, y, z), 0


def shaft(L):
    """The hole, the mountain it's in, the gold, the drill and its derrick."""
    L.group = 'Shaft'
    for i in range(12):
        L.put('Bigdig/Shaft%d' % i, solid=True); L.put('Bigdig/Belts%d' % i)
    L.group = 'Far'
    for i in range(8):
        L.put('Bigdig/Massif%d' % i)
    L.group = 'Lake'; L.put('Bigdig/Lake', (0, LAKE, 0))
    L.group = 'Derrick'; [L.put('Bigdig/DerrickLeg%d' % i) for i in range(4)]; L.put('Bigdig/DerrickTop'); L.put('Bigdig/DrillBit', (0, LAKE - 4.0, 0), loose=True, name='Cog', solid=0); [L.put('Bigdig/DrillRod', (0, LAKE + 15.0 + 16 * k, 0), loose=True, name='Cog') for k in range(7)]
    L.box((0, 10, 0), (5.6, 80, 5.6), name='Drill'); L.box((0, 10, 0), (5.6, 80, 5.6), yaw=45, name='Drill')


def cogs(L):
    for i, n in enumerate(NAMES):
        x, z, y, R, well = COGS[n]; L.group = 'Cog' + n; L.put('Bigdig/CogBody%d' % i, (x, y, z), solid=True); L.put('Bigdig/CogRim%d' % i, (x, y, z), loose=True, name='Cog' if i % 2 else 'CogBack')


def ways(L):
    for i, (a, b, p, q, w) in enumerate(WAYS):
        L.group = 'Way' + a; L.put('Bigdig/Way%d' % i, solid=True); [L.box(c, s, turn=t, name='StairWalk') for c, s, t in way_floor(i).boxes()]


def layout(only=None):
    L = Lay('Bigdig'); look(L); shaft(L); cogs(L); ways(L); return L


def ALSO():
    """Models the game puts here itself, which want a place on the hub's picture too: a private room's insides."""
    import props
    return ['Dorm/' + e[0] for e in props.load()['Dorm']]
