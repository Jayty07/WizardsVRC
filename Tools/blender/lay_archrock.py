import math
from hublay import Lay
from props_archrock import *
from props_archrock3 import BASE
from rooms_archrock import FLOORS, MAIN, UP1, UP2, UP3


def look(L):
    t = L.tile
    # the canyon
    t('RedRock', 'Hub/Strata', '#f4b498', 8.0); t('CreamRock', 'Terrain/RedRock', '#ffdcb0', 5.0); t('DarkRock', 'Terrain/RedRock', '#dc7a58', 5.0); t('Sand', 'Terrain/DesertSand', '#ffcc94', 6.0); t('RiverBed', 'Terrain/DesertSand', '#f0b488', 5.0); t('Dirt', 'Hub/RoadDust', '#fff0e0', 4.2); t('SunPave', 'Hub/SunPave', '#ffe8d0', 3.4)
    t('Boardwalk', 'Hub/Decking', '#e8bc98', 3.0); t('Rubble', 'Terrain/StoneWall', '#f0b898', 2.6); t('CutStone', 'Terrain/Flagstone', '#ffdcc0', 2.6)
    # painted boards, adobe, roofs
    for n, c in dict(Cream='#fff4d8', Rose='#ffc0b0', Ochre='#f4b860', Indigo='#8a84e8', Teal='#68c4b4', Barn='#e0604c', Sage='#a8cc90', Pink='#ffb4cc', White='#ffffff', Sky='#9ccce8').items():
        t('Side' + n, 'Hub/PaintBoard', c, 2.4)
    for n, c in dict(Cream='#fff0d0', Teal='#6cb8ac', Red='#d8604c', Sky='#94c4e0').items():
        t('Plank' + n, 'Hub/PaintPlank', c, 2.4)
    t('AdobePink', 'Hub/Mud', '#ffb8a0', 4.0); t('AdobeSand', 'Hub/Mud', '#ffdcb0', 4.0); t('AdobeRust', 'Hub/Mud', '#f09070', 4.0); t('AdobeWhite', 'Hub/Mud', '#fff6ec', 4.0); t('Bricks', 'Street/Adobe', '#ffd8b0', 3.6)
    t('Shingles', 'Street/Shingles', '#f0b090', 2.4); t('Copper', 'Hub/CopperShingle', '#ffffff', 3.0); t('Tin', 'Street/Corrugated', '#f0d8c8', 2.4); t('Thatch', 'Hub/Reed', '#ffffff', 2.6); t('Iron', 'Street/Metal', '#8a98a0', 2.4)
    # indoors
    t('Hull', 'Hub/Hull', '#fff6e8', 3.2); t('WhiteWood', 'Street/Stucco', '#fff6e8', 2.0); t('Boards', 'Street/Boards', '#e0a880', 2.4); t('Timber', 'Street/Timber', '#e0a878', 1.6); t('Beams', 'Street/Timber', '#d09870', 1.6); t('Mahogany', 'Street/Timber', '#b86848', 1.6)
    t('Parquet', 'Hub/Parquet', '#ffc898', 3.0); t('PaleFloor', 'Hub/PaleBoards', '#ffe0bc', 2.8); t('OldFloor', 'Hub/Decking', '#d8a47c', 2.8); t('Woven', 'Hub/Woven', '#ffffff', 3.0); t('Painted', 'Hub/PaintedTile', '#ffffff', 2.0); t('Chequer', 'Hub/Chequer', '#ffe8d8', 2.4); t('Marble', 'Hub/Marble', '#fff0e0', 3.0); t('Brick', 'Hub/Herringbone', '#ffd8c0', 2.2)
    t('RedPaper', 'Hub/Damask', '#ffb0a0', 3.2); t('GoldPaper', 'Hub/Damask', '#ffd080', 3.2); t('TealPaper', 'Hub/Damask', '#58b8b0', 3.2)
    for n, c in dict(Cream='#fff4dc', Mint='#b8e4c8', Blue='#a4c4ec', Rose='#ffc8c8', Gold='#f8d080').items():
        t('Stripe' + n, 'Hub/Pinstripe', c, 2.6)
    t('TinCream', 'Hub/PressedTin', '#fff0d8', 2.4); t('TinTeal', 'Hub/PressedTin', '#7cc4b8', 2.4); t('TinRed', 'Hub/PressedTin', '#e08070', 2.4); t('Velvet', 'Street/Velvet', '#d84050', 2.4); t('StarPaper', 'Hub/StarPaper', '#ffffff', 4.0); t('Straw', 'Terrain/ForestFloor', '#ffd890', 3.0); t('Grass', 'Terrain/Grass', '#d8d080', 3.4)
    L.wear(Rock='RedRock', Rock2='CreamRock', Rock3='DarkRock', Sand='Sand', Bed='RiverBed', Dirt='Dirt', Pave='SunPave', Step='SunPave', Stone='Rubble', Hull='Hull', Deck='Boardwalk', Wood='WhiteWood', Paper='RedPaper', Paper2='TealPaper', Floor='Parquet', Floor2='Woven', Ceil='Beams', Copper='Copper', Roof='Copper', Cloth='Velvet', Side='Timber', Trim='Timber', Wall='Boards', Back='Boards', Adobe='AdobeSand', Metal='Iron', Tile='Painted', Grass='Grass', Leaf='Grass', Bark='Timber')


def room(L, name):
    """A room's own frame: x along its front, z into it."""
    q, st, z0, z1, d = ROOMS[name]; return L.at((q * FRONT[st], BASE[st], (z0 + z1) / 2), 90 * q)


SHELLS = dict(
    Store=dict(Wall='SideCream', Roof='Shingles', Paper='StripeMint', Ceil='TinCream', Paint='#3a9a92', Fabric='#e8604c'), Barber=dict(Wall='SideRose', Paint='#c84a4a', Paper='StripeCream', Ceil='TinRed'), Saddler=dict(Wall='SideOchre', Roof='Shingles', Paper='Boards', Paint='#7a4a30', Wood='Timber'),
    Wand=dict(Wall='SideIndigo', Paper='StarPaper', Ceil='Beams', Paint='#5a48b0', Glow='#ffe080*1'), Assay=dict(Stone='CutStone', Trim='AdobeWhite', Paint='#3a7a5a', Paper='StripeGold', Ceil='TinTeal'), Marshal=dict(Adobe='AdobeSand', Roof='Shingles', Wood='Timber', Paint='#3a5a8a', Paper='AdobeWhite', Trim='Timber'),
    Barn=dict(Wall='PlankRed', Paint='#c0503c', Paper='Boards', Ceil='Boards'), Games=dict(Wall='SideTeal', Paint='#3aa06a', Glow='#ffd060*1', Paper='RedPaper', Ceil='TinTeal'), Fossil=dict(Stone='Rubble', Paper='CutStone', Glow='#60e0ff*1', Wood='Timber'), Wardrobe=dict(Wall='SidePink', Paint='#e07aa8', Fabric='#fff0f4', Paper='StripeRose', Ceil='TinCream'),
    Kitchen=dict(Adobe='AdobePink', Paper='AdobeSand', Ceil='Thatch', Paint='#3a8ac0', Wood='Timber'), Press=dict(Adobe='AdobeSand', Paper='AdobeWhite', Ceil='Boards', Paint='#e0a030', Wood='Timber'), Lodge=dict(Glow='#ffd070*1', Wood='Timber'), Music=dict(Glow='#80e0ff*1', Wood='Timber'),
    Bath=dict(Adobe='AdobeWhite', Paint='#3a9ac0', Paper='Painted'), Depot=dict(Wall='PlankCream', Paint='#3a7a5a', Glass='#ffe0a0*1', Paper='StripeMint', Ceil='Boards'), Garden=dict(Glass='#c8ffe0*0.8', Paint='#3a9a70', Paper='AdobeWhite', Ceil='Boards'))


FLOORING = dict(
    Store=dict(Floor='PaleFloor', Floor2='Woven', Step='PaleFloor'), Barber=dict(Floor='Chequer', Floor2='Parquet', Step='Parquet'), Saddler=dict(Floor='OldFloor', Floor2='Woven', Step='OldFloor'), Wand=dict(Floor='Parquet', Floor2='Marble', Step='CutStone', Side='Rubble'), Assay=dict(Floor='Marble', Floor2='Painted', Step='CutStone'),
    Marshal=dict(Floor='OldFloor', Floor2='Woven', Step='OldFloor'), Barn=dict(Floor='Straw', Floor2='OldFloor', Step='OldFloor', Wood='Boards'), Games=dict(Floor='Parquet', Floor2='Chequer', Step='Parquet'), Fossil=dict(Floor='CutStone', Floor2='Marble', Step='CutStone', Wood='Timber'), Wardrobe=dict(Floor='PaleFloor', Floor2='Velvet', Step='PaleFloor', Wood='WhiteWood'),
    Kitchen=dict(Floor='Brick', Floor2='Woven', Step='Brick', Side='AdobePink', Trim='Painted'), Press=dict(Floor='PaleFloor', Floor2='OldFloor', Step='PaleFloor'), Lodge=dict(Floor='CutStone', Floor2='Woven', Step='CutStone', Side='Rubble', Trim='CutStone'), Music=dict(Floor='Parquet', Floor2='Marble', Step='Parquet', Side='Rubble'),
    Bath=dict(Floor='Painted', Tile='Painted', Trim='Marble', Side='Painted'), Depot=dict(Floor='PaleFloor', Floor2='Woven', Step='PaleFloor'), Garden=dict(Floor='Brick', Floor2='Painted', Step='Brick', Stone='Rubble', Grass='Grass', Bed='RiverBed'))


def town(L):
    L.group = 'Town'
    for n, slots in SHELLS.items():
        with room(L, n):
            L.put('Archrock/Shell' + n, solid=True, **slots); L.put('Archrock/Floor' + n, solid=True, **{**dict(Wood='Timber', Trim='Timber', Deck='Boardwalk'), **slots, **FLOORING.get(n, {})}); [L.box(p, z, turn=t, name='StairWalk') for p, z, t in FLOORS[n].boxes()]
    for q, st, z in WELLS:
        with L.at((q * FRONT[st], BASE[st], z + SLOT / 2), 90 * q):
            L.put('Archrock/Well%d' % (st - 1), solid=True, Wall='Boards')
    for k, (q, z) in enumerate(CLIFF):
        with L.at((q * FRONT[3], BASE[3], z + CELL / 2), 90 * q):
            L.put('Archrock/CliffFront%d' % (k % 4), solid=True, Adobe=('AdobePink', 'AdobeSand')[k // 2 % 2], Stone='CutStone', Roof='Shingles', Paper='AdobeSand', Glow='#ffd070*1')


def layout():
    L = Lay('Archrock'); look(L); L.group = 'Canyon'
    for i in range(len(PARTS)):
        L.put('Archrock/Canyon%d' % i, solid=True)
    for i in range(8):
        L.put('Archrock/Desert%d' % i)
    for i in range(4):
        L.put('Archrock/Arch%d' % i, solid=True)
    for i in range(3):
        L.put('Archrock/Falls%d' % i, solid=True)
    town(L); L.group = 'Steamer'
    with L.at((0, BED + MAIN, 0)):
        S = dict(Fabric='#c84a3a', Glow='#ffc060*1', Paint='#c84a3a')
        for n in ('SteamHull', 'FloorSteam0', 'FloorSteam1', 'FloorSteam2', 'SteamHouse0', 'SteamHouse1', 'SteamTrim', 'SteamTop'):
            L.put('Archrock/' + n, solid=True, Step='Timber', **S)
        L.put('Archrock/Boilers', (0, 0, -25.4), solid=True, Glow='#60e0ff*1'); L.put('Archrock/WheelFrame', (0, 0, 23.6), solid=True); L.put('Archrock/PaddleWheel', (0, 3.6, 29.2), Paint='#c84a3a')
        for k in range(6):
            a = k * math.tau / 6 + .26; L.put('Archrock/WheelSeat', (0, 3.6 + 4.6 * math.cos(a), 29.2 + 4.6 * math.sin(a)), Paint='#3a9a92', Fabric='#ffd070')
        L.put('Archrock/Capstan', (0, 0, -36.5), solid=.8, Paint='#c84a3a'); L.put('Archrock/ShipWheel', (0, UP3, 5.6), 0); L.put('Archrock/SteamBell', (0, UP2, -23.6))
    return L
