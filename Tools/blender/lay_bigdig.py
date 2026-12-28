"""World 3's hub laid out: Bigdig, cogwheels of town hung in the shaft its drill dug (props_bigdig.py has the plan). This has its materials, the shaft and what
turns in it, the cogs, the ways between them and the houses on them; lay_bigdig_rooms.py furnishes the insides, lay_bigdig_out.py everything out of doors.

    python3 build.py hubs Bigdig --part quick        -> WorldData/Hubs/Bigdig.txt, its picture and its map"""
import math

import numpy as np

import dorms
from hublay import Lay
from props_bigdig import BOILER, COGS, DENS, GATES, HOTEL, HOUSES, LAKE, LEGS, LIFTS, NAMES, RG, RIM, RINGRAIL, RW, SHORE, SLOTS, TOP, WALK, WAYS, YARDS, pt, wall_r, way_floor
from props_starfall4 import WALL_T
from rooms_bigdig import FLOORS, SHOP_R, SHOPS, STANDS

WARM, LAMP, GOLD, TEAL, PINK = '#ffc078', '#ffb050', '#ffb840', '#50f0e0', '#ff60b8'


def look(L):
    t = L.tile
    t('Rock', 'Hub/VeinRock', '#dcc4d4', 7.0); t('Rock2', 'Hub/VeinRock', '#ffd8b0', 6.0); t('Rock3', 'Hub/VeinRock', '#b8a8c8', 9.0); t('RivetWarm', 'Hub/Rivet', '#d8b89c', 3.0); t('RivetCool', 'Hub/Rivet', '#9c9cb4', 3.0); t('Brass', 'Hub/Rivet', '#ffcf80', 2.2); t('Grating', 'Hub/HexGrate', '#ffd8a8', 1.6); t('Patch', 'Hub/PatchTin', '#c0a898', 4.0)
    t('CogPave', 'Hub/CogTile', '#fff0e8', 5.2); t('SootBrick', 'Hub/SootBrick', '#ffd8c8', 3.0); t('Boards', 'Hub/Decking', '#c89c84', 2.8); t('Parquet', 'Hub/Parquet', '#e0a888', 2.8); t('Panels', 'Hub/Panelling', '#ffe0d0', 2.6); t('Copper', 'Hub/CopperShingle', '#ffffff', 2.8); t('Pipes', 'Hub/Pipework', '#ffffff', 3.2); t('Hazard', 'Hub/Hazard', '#ffffff', 2.0)
    t('Quilt', 'Hub/Quilted', '#9a3a50', 1.6); t('QuiltTeal', 'Hub/Quilted', '#2f8f88', 1.6); t('QuiltCream', 'Hub/Quilted', '#f0dcb8', 1.6); t('QuiltPlum', 'Hub/Quilted', '#7a3f86', 1.6); t('QuiltMustard', 'Hub/Quilted', '#d0923a', 1.6); t('QuiltBlue', 'Hub/Quilted', '#4668b0', 1.6); t('Tartan', 'Hub/Tartan', '#ffffff', 2.4); t('NeonCarpet', 'Hub/NeonCarpet', '#ffffff', 2.8); t('Dance', 'Hub/DanceTile', '#ffffff', 4.0, .75); t('Velvet', 'Street/Velvet', '#8a3a70', 2.4); t('Marble', 'Hub/Marble', '#e8d8e0', 3.0); t('Chequer', 'Hub/Chequer', '#ffe8d8', 2.4); t('PinMint', 'Hub/Pinstripe', '#b8e4c8', 2.6); t('Herring', 'Hub/Herringbone', '#e0b490', 2.8); t('HerringCool', 'Hub/Herringbone', '#b0a4c0', 2.8); t('Majolica', 'Hub/PaintedTile', '#f0c8b0', 2.8)
    for n, c in dict(Red='#b8483c', Teal='#3f9a90', Cream='#f4e2c0', Plum='#8a4a80', Mustard='#d89a38', Blue='#4a70b0').items():
        t('Enamel' + n, 'Hub/Rivet', c, 2.4)
    for n, c in dict(Plum='#7a3a68', Teal='#2f7a78', Mustard='#c88a34', Red='#a83c3c', Ink='#46558c', Moss='#5f7a48', Rose='#c06a80').items():
        t('Damask' + n, 'Hub/PaleDamask', c, 2.2)
    t('TinCream', 'Hub/PressedTin', '#ffe8c8', 2.0); t('TinCopper', 'Hub/PressedTin', '#e09870', 2.0); t('Moss', 'Terrain/Grass', '#7ac8a8', 3.4); t('Water', 'Hub/Lode', '#ffffff', 6.0, 1.0); t('Lava', 'Hub/Lode', '#ffffff', 5.0, 1.0); t('Spring', 'Hub/Ripple', '#4cc4c0', 2.2, .4); t('Veil', 'Hub/Veil', '#ffffff', 3.2, .8); t('Stone', 'Terrain/StoneWall', '#c8a8b0', 2.8); t('Sludge', 'Hub/Ripple', '#58d088', 2.6, .35)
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
    L.group = 'Lake'; L.put('Bigdig/Lake', (0, LAKE, 0), Water='Lava')
    L.group = 'Derrick'; [L.put('Bigdig/DerrickLeg%d' % i) for i in range(4)]; [L.box((x, 53.6, z), (8.1, 2.4, 8.1), turn=(0, 33.9, 0), name='Foot') for x, z in ((34.5, 57.4), (57.4, -34.5), (-34.5, -57.4), (-57.4, 34.5))]; L.put('Bigdig/DerrickTop'); L.put('Bigdig/DrillBit', (0, LAKE - 4.0, 0), loose=True, name='Cog', solid=0); [L.put('Bigdig/DrillRod', (0, LAKE + 15.0 + 16 * k, 0), loose=True, name='Cog') for k in range(7)]
    L.box((0, 10, 0), (5.6, 80, 5.6), name='Drill'); L.box((0, 10, 0), (5.6, 80, 5.6), yaw=45, name='Drill')


def cogs(L):
    for i, n in enumerate(NAMES):
        x, z, y, R, well = COGS[n]; L.group = 'Cog' + n; L.put('Bigdig/CogBody%d' % i, (x, y, z), solid=True); L.put('Bigdig/CogRim%d' % i, (x, y, z), loose=True, name='Cog' if i % 2 else 'CogBack')


def ways(L):
    for i, (a, b, p, q, w) in enumerate(WAYS):
        L.group = 'Way' + a; L.put('Bigdig/Way%d' % i, solid=True); [L.box(c, s, turn=t, name='StairWalk') for c, s, t in way_floor(i).boxes()]


# ------------------------------------------------------------------ the buildings
def row(name):
    """A room's frame: the middle of its front (or, if it's round, of its floor), and the way in."""
    if name in STANDS:
        c, (x, z), yaw = STANDS[name]; p = COGS[c]; return (p[0] + x, p[2] + (.16 if c == 'Square' else .02), p[1] + z), yaw
    if name in DENS:
        b, y, w, d = DENS[name]; return tuple(pt(b, RG, y + .02)), b
    if name == 'Boiler':
        return (0, .02, BOILER[2]), 0
    if name in ('Lobby', 'Reading'):
        x, z, y, *_ = COGS[dict(Lobby='Hotel', Reading='Library')[name]]; return (x, y + .02, z), 0
    if name in COGS:
        return cog(name)
    return HUB


SHELLS = dict(
    Outfitters=('ShopOutfitters', dict(Wall='EnamelTeal', Paper='DamaskInk', Ceil='TinCream', Roof='RivetCool', Paint='#c84a3a', Fabric='#ffd070')), Wands=('ShopWands', dict(Wall='SootBrick', Paper='DamaskPlum', Ceil='TinCopper', Roof='RivetWarm', Paint='#4a70b0', Neon='#ffb040*1', Neon2='#ff6a30*1')),
    Glitter=('ShopGlitter', dict(Wall='EnamelPlum', Paper='DamaskTeal', Ceil='TinCream', Roof='RivetCool', Plate2='RivetCool', Paint='#e0a030', Fabric='#3f9a90', Crystal='#ff70c8*0.6')), Potions=('ShopPotions', dict(Wall='EnamelCream', Paper='DamaskRed', Ceil='TinCopper', Roof='Patch', Paint='#5a9a4a', Glow='#90ff60*1', Glass='#c8ffb0*0.6')),
    Lobby=('HotelTower', dict(Wall='EnamelRed', Paper='DamaskRed', Ceil='TinCream', Roof='RivetCool', Plate2='RivetCool', Grate='CogPave', Paint='#a83a48', Fabric='#f0dcb0', Neon2='#ff50b0*1')), Reading=('Library', dict(Wall='SootBrick', Paper='Panels', Ceil='DamaskTeal', Paint='#c84a3a')),
    Canteen=('Canteen', dict(Wall='EnamelTeal', Plate2='RivetCool', Paper='PinMint', Ceil='TinCream', Paint='#c84a3a', Fabric='#f0dcb0')), Hangar=('Hangar', dict(Roof='Patch', Paper='RivetCool', Plate2='EnamelMustard', Paint='#e0a030')),
    Welcome=('Den0', dict(Wall='EnamelCream', Paper='Panels', Ceil='TinCopper', Paint='#c84a3a')), Mirrors=('Den1', dict(Wall='EnamelPlum', Paper='DamaskPlum', Ceil='TinCream', Paint='#ff9ac8')), Bilge=('Den2', dict(Wall='Boards', Paper='Boards', Ceil='Boards', Plate2='RivetCool', Paint='#3f9a90')))
FLOORING = dict(Outfitters=dict(Floor='Parquet', Cloth='Tartan', Step='Boards'), Wands=dict(Floor='Parquet', Tile='Chequer', Step='Boards'), Glitter=dict(Tile='Marble', Floor2='DamaskTeal'), Potions=dict(Tile='Chequer', Grate='Grating'), Lobby=dict(Floor='Marble', Floor2='Tartan', Step='Boards'), Boiler=dict(Floor='NeonCarpet', Cloth='NeonCarpet'), Reading=dict(Floor='Parquet', Floor2='Tartan', Step='Boards'),
                Hangar=dict(Pave='RivetCool', Hazard='Hazard'), Canteen=dict(Tile='Chequer', Step='Boards'), Welcome=dict(Floor='Parquet', Floor2='Tartan', Step='Boards'), Mirrors=dict(Tile='Marble', Floor2='DamaskPlum'), Bilge=dict(Deck='Boards', Cloth='Tartan', Step='Boards'),
                Hotel=dict(Pave='Majolica'), Library=dict(Pave='HerringCool'), Forge=dict(Pave='RivetWarm'), Works=dict(Pave='RivetWarm'), Neon=dict(Floor2='NeonCarpet'), Garden=dict(Grass='Moss', Cloth='Velvet', Bark='Boards', Stone='Stone', Bed='Rock2'), Pit=dict(Pave='RivetCool', Plate2='RivetCool'), Quay=dict(Deck='Boards', Plate2='RivetCool'), Shore=dict(Pave='Stone', Bed='Spring'), Crown=dict(Pave='Herring', Floor2='Tartan'), Nest=dict(Deck='Boards'))


def buildings(L):
    """The floors of the cogs, and what's built on them and let into the wall."""
    for n, f in FLOORS.items():
        L.group = 'Cog' + n if n in COGS else 'Shore' if n == 'Shore' else 'Room' + n
        with L.at(*(((0, SHORE - 3.6, 0), 0) if n == 'Shore' else row(n))):
            L.put('Bigdig/Floor' + n, solid=True, **{**(SHELLS[n][1] if n in SHELLS else {}), **FLOORING.get(n, {})}); [L.box(p, z, turn=t, name='StairWalk') for p, z, t in f.boxes()]
    for n, (m, slots) in SHELLS.items():
        L.group = 'Shell' + n
        with L.at(*row(n)):
            L.put('Bigdig/' + m, solid=True, **slots)
    L.group = 'ShellBoiler'
    with L.at(*row('Boiler')):
        L.put('Bigdig/Palace0', solid=True, Wall='RivetCool', Paint='#c84a3a', Neon='#ffb040*1', Neon2='#ff50b0*1'); L.group = 'RoomBoiler'; L.put('Bigdig/Palace1', solid=True, Paper='EnamelPlum', Quilt='Quilt', Fabric='#c84a5a')
    L.group = 'ShellGarden'
    with L.at(*row('Garden')):
        L.put('Bigdig/Glasshouse', solid=True, Stone='Stone', Paint='#3f9a90', Glass='#c0ffe0*0.7')
    with L.at(*row('Outfitters')):              # what moves on them
        L.group = 'ShellOutfitters'; L.put('Bigdig/Needle', (-3.15, 8.05, 4.2), loose=True, name='Piston', solid=0)


# ------------------------------------------------------------------ the rim, and everybody's houses
WALLS = ('EnamelTeal', 'RivetWarm', 'EnamelMustard', 'EnamelRed', 'EnamelCream', 'EnamelPlum', 'Patch', 'EnamelBlue')
ROOFS = ('Copper', 'RivetCool', 'Patch', 'TinCopper', 'Copper', 'RivetWarm')
PAINTS = ('#c84a3a', '#3f9a90', '#e0a030', '#4a70b0', '#8a4a80', '#f0dcb0', '#5a9a4a')
CLOTHS = ('#e8604c', '#3a9ad0', '#ffd070', '#8a5cf0', '#ff9ac8', '#6fc04a')


def house(n):
    """What the n-th house round the rim looks like: which of the four, its walls, its roof, its trim, its curtains. No two neighbours match."""
    k = (n * 3 + n // 4) % 4; w = WALLS[(n * 5 + n // 8) % 8]; r = ROOFS[(n * 5 + k) % 6]; r = 'Copper' if k == 3 else 'RivetCool' if r == w else r; return k, dict(Wall=w, Roof=r, Paper='EnamelCream' if w != 'EnamelCream' else 'EnamelTeal', Paint=PAINTS[(n * 4 + n // 7) % 7], Fabric=CLOTHS[(n * 5 + n // 6) % 6])


def rim(L):
    """The walk round the lip, thirty-two houses and what's between them, the derrick's yards, the tram that goes round underneath."""
    for i in range(12):
        L.group = 'Walk%02d' % i; L.put('Bigdig/RimWalk%d' % i, solid=True); L.group = 'RingRail'; L.put('Bigdig/RingRail', yaw=30 * i)
    L.group = 'RingRail'; [L.put('Bigdig/RingTram', tuple(pt(b, RINGRAIL[0], RINGRAIL[1] + .02)), b, loose=True, name='Tram', Paint=c, Fabric=d) for b, c, d in ((20, '#c84a3a', '#ffd070'), (26.4, '#c84a3a', '#ffd070'), (200, '#3f9a90', '#f0dcb0'), (206.4, '#3f9a90', '#f0dcb0'))]
    for n, k in enumerate(HOUSES):
        b = 10 * k; j, slots = house(n); L.group = 'House%02d' % n
        with L.at(tuple(pt(b, WALK[1] - WALL_T * -1, RIM)), b):
            L.put('Bigdig/RimHouse%d' % j, solid=True, **slots); dorms.insides(L); L.mark('dorm', (0, 0, 0), 0, n=n, house=n, floor=0, style=j, paint=slots['Paint'])
            L.lamp((-2.9, 2.5, -1.6), '#ffca80', 7, 1.2); L.lamp((2.4, 2.4, -1.5), '#ffc070', 5, .8)
    for k in range(SLOTS):                      # between the houses
        if k not in YARDS and (k + 1) % SLOTS not in YARDS:
            L.group = 'House%02d' % HOUSES.index(k)
            with L.at(tuple(pt(10 * k + 5, WALK[1], RIM)), 10 * k + 5):
                L.put('Bigdig/RimGap%d' % (k * 7 // 3 % 4), scale=(.72, 1, 1), solid=.9, Roof=ROOFS[k % 3], Paint=PAINTS[k * 3 % 7], Glow='#ffc060*1', Neon=('#40f0e0*1', '#a0ff70*1')[k % 2], Neon2=('#ff50b0*1', '#ff9040*1')[k % 2])


def layout(only=None):
    import lay_bigdig_out as outside
    import lay_bigdig_rooms as inside
    L = Lay('Bigdig'); look(L); shaft(L); cogs(L); ways(L); buildings(L); rim(L)
    for f in inside.ROOMS:
        if only is None or f.__name__ in only:
            f(L)
    outside.outdoors(L, only)
    import lay_sounds as S; return S.hear(L)


def ALSO():
    """Models the game puts here itself, which want a place on the hub's picture too: a private room's insides."""
    import props
    return ['Dorm/' + e[0] for e in props.load()['Dorm']]
