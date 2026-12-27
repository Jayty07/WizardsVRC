"""Which of the castle's things stands where. The rooms' scripts (lay_starfall*.py) say where there's a chair, a lamp or a table and which way it faces, by the plain
things they were first laid out with; this says what it is in that room. Every room has furniture of its own (family Hall, hall_*.py), so a chair in the theatre is a
theatre's chair and a lamp in the den is the den's, and each of them has a life of its own. It also keeps the place honest (lay_settle.py): what's put on a table stands
on that table's top, what hangs hangs from the ceiling, and what used to float about for no reason is gone."""
import json
import math
import os
from collections import Counter, defaultdict

import numpy as np

import lay_settle
from fill import SKIN, size
from hublay import Lay, rot
from props_starfall import H, HALL

HERE = os.path.dirname(os.path.abspath(__file__)); TOPS = os.path.join(HERE, 'tops.json')
TOP = json.load(open(TOPS)) if os.path.exists(TOPS) else {}                  # model -> [x, z, height, how far round it's clear] (tops.py)


def info():
    import props
    return {'Hall/' + e[0]: e[3] for e in props.load()['Hall']}


INFO = info()

# ------------------------------------------------------------------ what the plain things are, by kind
KIND = {}
for _k, _v in dict(
        chair='Room/SideChair', arm='Room/ArmChair Room/TubChair', sofa='Room/Couch', bench='Room/SeatBench Room/GardenBench Castle/Bench', stool='Room/Stool', high='Room/BarStool', log='Room/LogSeat',
        table='Room/RoundTable', low='Room/TeaTable', side='Starfall/SideTab', desk='Room/WritingDesk', lamp='Starfall/LampTall Room/PostLantern', post='Starfall/PromLamp Street/GlobeLamp',
        case='Room/BookShelf0 Room/BookShelf1 Room/PotionCabinet Room/BookcaseBig0 Room/BookcaseBig1', chest='Room/Trunk', screen='Starfall/Divider0 Starfall/Divider1', clock='Room/TallClock',
        globe='Starfall/GlobeBig', scope='Starfall/ScopeSmall', coats='Room/CoatStand Starfall/HatStand', pan='Starfall/Cauldron', stand='Starfall/Lectern2', easel='Starfall/Easel Starfall/EaselPic0 Starfall/EaselPic1 Starfall/EaselPic2 Starfall/EaselPic3',
        rug='Starfall/Rug0 Room/HearthRug0 Room/HearthRug1', runner='Starfall/Rug1', cushion='Starfall/FloorCushion0 Starfall/FloorCushion1 Starfall/FloorCushion2', plant='Starfall/PlantTall0 Starfall/PlantTall1 Room/FernUrn',
        pot='Green/PotFlowers0 Green/PotFlowers1 Green/PotShrooms Green/PotBush0 Green/PotBush1 Green/PotTopiary0 Green/PotTopiary1 Castle/Planter', perch='Starfall/PetPerch0 Starfall/PetPerch1',
        heap=' '.join('Starfall/Heap%d' % k for k in range(10)), litter=' '.join('Starfall/Litter%d' % k for k in range(12)), wall=' '.join('Starfall/WallBit%d' % k for k in range(10)) + ' Room/Portrait Room/StarChart',
        hang=' '.join('Starfall/Hang%d' % k for k in range(7)), moth='Starfall/Moth0 Starfall/Moth1 Starfall/Moth2', bit='Room/BookPile0 Room/BookPile1 Starfall/BookTower0 Starfall/BookTower1 Room/ScrollBasket Street/Candles0 Street/Candles1 Street/Sacks0 Street/Crate0 Street/Crate1 Street/Barrel',
        basket=' '.join('Street/Basket%d' % k for k in range(5)), grass=' '.join('Starfall/Meadow%d' % k for k in range(4)), topiary=' '.join('Starfall/Topiary%d' % k for k in range(4)),
        bloom='Green/Flowers0 Green/Flowers1 Green/Flowers2 Green/Sunflowers0 Green/Sunflowers1 Green/BushBloom0 Green/BushBloom1 Green/Tuft0 Green/Tuft1 Green/Tuft2 Land/Fern0 Land/Fern1', caps='Starfall/GlowCaps0 Starfall/GlowCaps1 Green/Shrooms0 Green/Shrooms1 Green/Shrooms2',
        pupils='Starfall/Bench2', master='Room/TeachersDesk', board='Room/ChalkBoard', set4='Starfall/TableSet0 Starfall/TableSet1 Starfall/TableSet2', ball='Starfall/DiscoStar', orrery='Starfall/SkyModel', vanity='Starfall/Vanity', robes='Starfall/Wardrobe',
        festoon='Starfall/Festoon', candles='Starfall/CandleRing', kite='Starfall/Kite0 Starfall/Kite1 Starfall/Kite2', bed='Starfall/GrandBed0', bunk='Starfall/GrandBed1', night='Room/Nightstand', drum='Starfall/Drum', cello='Starfall/CelloPair', chess='Starfall/ChessTable', candelabra='Room/Candlestick',
        tree='Land/Tree0 Land/Tree1 Land/Tree2 Land/Tree3 Land/Tree4', bigcap='Castle/GiantShroom0 Castle/GiantShroom1', bed_='Castle/FlowerBed0 Castle/FlowerBed1', bush='Green/Bush0 Green/Bush1 Green/HedgeMound0 Green/HedgeMound1', rock='Green/Boulder0 Green/Boulder1 Green/BoulderMossy0 Green/BoulderMossy1',
        picnic='Starfall/Picnic0 Starfall/Picnic1', wash='Starfall/Laundry', hedge='Starfall/Hedge', ring_='Green/FairyRing', hive='Street/Skep', bath='Street/Birdbath', cart='Street/Cart Street/HayLoad', veg='Starfall/VegBed0 Starfall/VegBed1', bench_='Starfall/PotBench', pets='Starfall/PetHouse0', fish='Starfall/PetHouse1',
        crystal='Castle/Crystal0 Castle/Crystal1 Green/Crystals0 Green/Crystals1', cairn='Starfall/StoneStack', banner='Castle/BannerPicture', door='Starfall/DoorShut', drape='Starfall/Swag', nook='Starfall/Nook', lantern='Starfall/LanternString', koi='Starfall/Koi0 Starfall/Koi1', boat_='Starfall/PaperBoat', snack='Starfall/SnackCart', range_='Starfall/Range', tub='Starfall/TubBath', hearth_='Room/Hearth', wheel_='Starfall/PotWheel', kiln='Starfall/Kiln', dancer='Starfall/DancePlant0 Starfall/DancePlant1', booth='Starfall/Booth', statue='Room/BeastStatue', sconce='Room/Sconce', egg='Starfall/SkyEgg', grave='Street/Headstone0 Street/Headstone1', bigm='Starfall/MirrorBig0 Starfall/MirrorBig1',
        urn='Street/Jar0 Street/Jar1 Street/Jar2', rowboat='Street/Boat', ropes='Street/RopeCoil', hammock='Starfall/Hammock', bank='Starfall/CandleBank', drift='Room/SnowDrift', ices='Room/Icicles0 Room/Icicles1', photo='Starfall/MoonSeat', glass_='Room/GiantHourglass', stall_='Castle/Stall0 Castle/Stall1 Castle/Stall2',
        pin='Starfall/Pinball', bags='Sight/LuggageCart', tomb='Starfall/Sarcoph', chand='Room/Chandelier', fort='Starfall/BlanketFort', side_='Starfall/Curtain2', dummy='Castle/TrainingDummy', coil='Room/StormRod', bust='Room/Bust', bowl='Street/Brazier', heart='Castle/StarCrystal', stalls='Starfall/TheatreSeat', books_='Starfall/Bookwall0 Starfall/Bookwall1',
        notice='Starfall/BoardBig', niche='Starfall/WallNiche', pit_='Starfall/FirePit', bar_='Sight/BarFront', shelves='Sight/BarBack', wands='Starfall/WandRack', sweet='Starfall/SweetWall', bake='Starfall/BreadShelf', fours='Starfall/FourBoard', arch_='Starfall/RoseArch', pens_='Starfall/InkStand', swing_='Starfall/SwingFrame', wish='Starfall/Wishing',
        ladder='Room/LibraryLadder', skull='Room/BeastSkull', pots_='Street/JarShelf', draughts='Sight/CheckerTable', mats='Starfall/Mattresses0 Starfall/Mattresses1', irons='Room/FireIrons', ropeline='Starfall/Stanchion', owls='Room/OwlPerch', gone_='Room/OwlBody Room/OwlHead', cask='Street/BarrelGlow', net='Street/NetFloats', stump='Land/Stump', drift_='Green/Driftwood', piano='Sight/Piano', chimes_='Starfall/Chimes').items():
    KIND.update({m: _k for m in _v.split()})
# the great pieces, of which there's one: what stands there now, how big (None: as big as the plain one was asked to be), how much of it's in the way, which way round ('floor': let down onto whatever floor's there)
ONES = {
    'Starfall/Harp': ('SwanHarp', 1.0, .6, 0), 'Starfall/DrumKit': ('CrabKit', 1.0, .8, 0), 'Sight/ReedOrgan': ('SnailHorn', 1.25, .8, 0), 'Starfall/Decks': ('BatDecks', 1.0, .9, 0), 'Starfall/BigScope': ('MoleScope', None, .4, 180), 'Starfall/StarDoor': ('ElseDoor', 1.0, .8, 0),
    'Starfall/MagicLantern': ('FrogLantern', 1.1, .7, 0), 'Sight/SlotMachine': ('WishSlot0 WishSlot1', None, .9, 0), 'Sight/CardTable': ('TortoiseTable', 1.0, .6, 0), 'Starfall/DartBoard': ('DartOwl', None, None, 0), 'Starfall/MiniCastle': ('TurtleCastle', 1.0, .8, 'floor'),
    'Room/GreatHearth': ('MawHearth0 MawHearth1', 1.0, .9, 0), 'Starfall/KettleHearth': ('KettleStove', 1.0, .95, 0), 'Sight/FrontDesk': ('LogDesk', 1.0, .9, 0), 'Sight/KeyRack': ('PigeonHoles', 1.0, .9, 0), 'Sight/ShopCounter': ('MimicCounter', 1.0, .85, 0), 'Sight/CardCounter': ('RavenDesk', 1.0, .9, 0),
    'Starfall/CakeCase': ('CakeParade0 CakeParade1', None, .95, 0), 'Sight/TicketBooth': ('OwlBooth', .88, .9, 0), 'Starfall/KeyWall': ('KeyDesk0 KeyDesk1', 1.0, True, 0), 'Starfall/SetStand': ('HeronStand', 1.0, True, 0), 'Starfall/WayPost': ('LostPost', 1.0, .5, 0), 'Starfall/RoundDesk': ('WormDesk', 1.0, True, 0),
    'Starfall/SchoolHeart0': ('PhoenixForge', 1.0, .7, 0), 'Starfall/SchoolHeart1': ('GlacierMammoth', 1.0, .8, 0), 'Starfall/SchoolHeart2': ('EelPylon', .94, .6, 0), 'Starfall/SchoolHeart3': ('GrandmotherTree', 1.0, .45, 0), 'Starfall/SchoolHeart4': ('VeilGate', 1.0, .7, 0), 'Starfall/SchoolHeart5': ('StoryDragon', 1.0, .7, 0), 'Starfall/SchoolHeart6': ('ScaleCat', 1.0, .7, 0),
    'Starfall/PopBook': ('PopUpBook', 1.0, .8, 0), 'Starfall/Puppets': ('PuppetBooth', 1.25, .9, 0), 'Starfall/Bellows': ('FrogBellows', 1.0, .8, 0), 'Starfall/CarpetFly': ({'SkyBar': 'RideCarpet1', '': 'RideCarpet0'}, 1.0, None, 0), 'Starfall/Igloo': ('IglooBear', .95, True, 0),
    'Starfall/SnowFolk0': ('SnowFolk0 SnowFolk1 SnowFolk2', None, .7, 0), 'Starfall/SnowFolk1': ('SnowFolk0 SnowFolk1 SnowFolk2', None, .7, 0), 'Room/SandTemple': ('SandCastle0 SandCastle1', 1.0, .8, 0), 'Room/StormOrrery': ('StormBottle0 StormBottle1', 1.1, .8, 0),
    'Street/BarrelRain': ('RainButt0 RainButt1', 1.0, .8, 0), 'Street/CoalHeap0': ('CoalImps0 CoalImps1 CoalImps2', None, .7, 0), 'Street/CoalHeap1': ('CoalImps0 CoalImps1 CoalImps2', None, .7, 0), 'Starfall/IceSlide': ({'ClassIce': 'FrostSlide0', '': 'FrostSlide1'}, None, True, 0),
    'Castle/Statue': ('Founder', 1.0, .8, 0), 'Castle/Obelisk': ('RuneStone', 1.0, .8, 0), 'Castle/Gazebo': ('TeaHouse0 TeaHouse1', None, .2, 0), 'Street/Well': ('WishingWell', .95, .8, 0), 'Street/Hay': ('HayMound0 HayMound1', None, .7, 0), 'Room/Keg': ('KegDen', .95, .8, 0),
    'Starfall/LogRing': ('ToastFire', 1.0, .7, 0), 'Castle/Fountain': ('CommonsFount', 1.0, True, 0), 'Room/OpenBook': ('StallBook0', 1.0, None, 0), 'Room/Tome': ('StallBook1', 1.0, None, 0), 'Sight/SpringRock0': ('CaveSpire3', .8, .7, 0), 'Starfall/TapSign': ('TapSign', None, None, 0), 'Green/Reeds0': ('ReedBed0 ReedBed1', None, None, 0), 'Green/Reeds1': ('ReedBed0 ReedBed1', None, None, 0), 'Green/Roots0': ('RootKnot0 RootKnot1', None, None, 0),
    **{'Land/Stalagmite%d' % k: ('CaveSpire0 CaveSpire1 CaveSpire2 CaveSpire3', None, .7, 0) for k in range(3)}, 'Green/Stalagmites0': ('CaveSpire2 CaveSpire1 CaveSpire0', .36, .6, 0),
    **{'Starfall/Lilies%d' % k: ('WaterLily0 WaterLily1 WaterLily2 WaterLily3', 1.1, None, 0) for k in range(2)}, **{'Green/LilyPads%d' % k: ('WaterLily3 WaterLily0 WaterLily1 WaterLily2', .85, None, 0) for k in range(2)},
    'Starfall/Poster0': ('PlayBill0', None, None, 0), 'Starfall/Poster1': ('PlayBill1', None, None, 0), 'Starfall/Poster2': ('PlayBill2', None, None, 0), 'Starfall/Poster3': ('PlayBill3', None, None, 0),
}
KIND.update({m: 'one' for m in ONES})
# what hung about in the air by itself, and doesn't any more
GONE = ('BrushAir', 'Shaker', 'KnitAir', 'ChessAir', 'QuillAir', 'SkatesAir', 'BookFlock', 'Islet2', 'Constel', 'NoteRibbon', 'CardStorm', 'PourPot', 'BroomSweep', 'Crane', 'Sprite', 'Shards', 'BubbleW', 'StarSpiral', 'PopTub', 'WaterCan', 'SkyFish', 'Comet', 'StarFount', 'Firefly', 'BalanceRing', 'Cloud', 'BeastSkull', 'Tome', 'BoltArc')

# ------------------------------------------------------------------ each room's own
ROOMS = dict(
    Theatre=dict(chair='StageSeat0 StageSeat1 StageSeat2', arm='StageSeat1 StageSeat2 StageSeat0', sofa='HouseSofa0', bench='HouseSofa0', stool='HouseCushion0', table='HouseTable0', side='PopcornTub', lamp='MaskLamp', rug='HouseRug0', cushion='HouseCushion0', plant='HousePlant3 HousePlant0', case='HouseCase11', chest='CostumeTrunk', screen='FoldScreen2 PuppetBooth LionRope', small='PopcornTub HouseFloor10 HouseFloor9 CostumeTrunk', wall='WallPiece6 WallPiece0', hang='HouseHanging10', spread='Spread6 Spread8'),
    Mirrors=dict(chair='MoonStool', arm='SwanChair0 SwanChair1', sofa='HouseSofa1', bench='HouseSofa1', stool='MoonStool', table='HouseTable1', side='BallGown HatTree1', lamp='LilyLamp', rug='MoonRug', cushion='TasselPouf', plant='HousePlant3 HousePlant5', case='GownWardrobe', chest='HouseChest4', screen='MoonScreen FoldScreen2', coats='HatTree0 HatTree1', robes='GownWardrobe', vanity='SwanVanity', small='HouseChest4 HouseFloor10 BallGown HouseFloor12', wall='ShardMirror WallPiece8', hang='CrystalChandelier', spread='Spread0 Spread4'),
    Observatory=dict(chair='StarStool0 StarStool1', arm='OrreryChair0 OrreryChair1', sofa='HouseSofa2', bench='HouseSofa2', stool='StarStool0 StarStool1', table='HouseTable14 ChartTable', low='HouseTable14', desk='ChartTable', side='SpinningGlobe LittleScope0', lamp='PlanetLamp', rug='ZodiacRug', cushion='CometCushion0 CometCushion1 CometCushion2', plant='HousePlant2 HousePlant6', case='AlmanacCase', chest='HouseChest0', screen='FoldScreen0 SpinningGlobe LittleScope1', small='HouseFloor4 HouseFloor13 HouseFloor12 LittleScope1', wall='StarMap0 StarMap1 WallPiece5', hang='StarMobile HouseHanging12', spread='Spread10 Spread3'),
    ClassFire=dict(chair='AnvilStool', arm='EmberChair0 EmberChair1', sofa='HouseSofa16', bench='HouseSofa16', stool='AnvilStool', table='HouseTable5', side='BellowsBeast', lamp='SalamanderLamp', rug='HouseRug3', cushion='HouseCushion2', plant='HousePlant1', case='HouseCase7', chest='HouseChest2', screen='FoldScreen11', small='BellowsBeast HouseFloor14 HouseFloor8', wall='WallPiece3 WallPiece5', hang='HouseHanging6', spread='Spread7 Spread10', pan='GrinCauldron1'),
    ClassIce=dict(chair='SledChair0 SledChair1', arm='SledChair1 SledChair0', sofa='BearSofa', bench='BearSofa', stool='HouseCushion3', table='HouseTable6', side='SnowGlobe Penguin1', lamp='IceLantern', rug='HouseRug4', cushion='HouseCushion3', plant='GateTub5 HousePlant6', case='HouseCase8', chest='HouseChest0', screen='FoldScreen5', small='HouseTable6 Penguin0 Penguin1 SnowGlobe HouseFloor0', wall='WallPiece5 WallPiece12', hang='IcicleChandelier', spread='Spread0 Spread12'),
    ClassStorm=dict(chair='ThunderStool0 ThunderStool1', arm='HouseSeat6', sofa='CloudSofa', bench='CloudSofa', stool='ThunderStool0 ThunderStool1', table='HouseTable7', side='WeatherCock', lamp='CoilLamp', rug='HouseRug5', cushion='HouseCushion4', plant='HousePlant2 HousePlant0', case='StormJars', chest='HouseChest0', screen='FoldScreen4', small='ThunderStool0 WeatherCock HouseFloor0 ThunderStool1 HouseFloor13 HouseFloor8', wall='WallPiece5 WallPiece1', hang='HouseHanging7', spread='Spread3 Spread10', globe='SpinningGlobe'),
    ClassLife=dict(chair='PumpkinStool0 PumpkinStool1', arm='PetalChair0 PetalChair1', sofa='CaterpillarSofa', bench='CaterpillarSofa PeaBench', stool='PumpkinStool0 PumpkinStool1', table='LilyTable HouseTable15', low='HouseTable15', side='Flytrap', lamp='SnailLamp', rug='HouseRug2', cushion='LadybirdCushion', plant='HousePlant0 HousePlant4 Flytrap HousePlant7', case='SproutShelf', chest='HouseChest3', screen='FoldScreen1', small='Flytrap HouseFloor7 HouseFloor14 GardenPot1', wall='WallPiece12 WallPiece11', hang='HouseHanging5 HangingNest', spread='Spread13 Spread7'),
    ClassDeath=dict(chair='BoneChair0 BoneChair1', arm='BoneChair1 BoneChair0', sofa='HouseSofa15', bench='HouseSofa15', stool='BoneChair0', table='HouseTable8', side='SkeletonCat', lamp='GhostLamp', rug='HouseRug6', cushion='HouseCushion5', plant='Glowcaps0 Glowcaps2', case='CoffinCase', chest='HouseChest2', screen='FoldScreen6', small='SkeletonCat HouseFloor11 HouseFloor14 Glowcaps1', wall='WallPiece0 WallPiece7', hang='BatPerch HouseHanging8', spread='Spread10 Spread1'),
    ClassMyth=dict(chair='HouseSeat0', arm='DragonChair0 DragonChair1', sofa='HouseSofa13', bench='HouseSofa13', stool='HouseSeat0', table='HouseTable9', side='RockingUnicorn MaskTotem', lamp='PhoenixLamp', rug='HouseRug7', cushion='HouseCushion6', plant='HousePlant6 HousePlant2', case='HouseCase9', chest='HouseChest7', screen='FoldScreen9 MaskTotem', small='RockingUnicorn HouseFloor4 HouseFloor2 MaskTotem', wall='WallPiece6 WallPiece4', hang='HouseHanging9', spread='Spread3 Spread9'),
    ClassBalance=dict(chair='SunChair MoonChair', arm='MoonChair SunChair', sofa='HouseSofa14', bench='HouseSofa14', stool='SunChair MoonChair', table='SandTable', side='SandGarden', lamp='ScaleLamp', rug='HouseRug8', cushion='HouseCushion7', plant='HousePlant6 HousePlant1', case='HouseCase10', chest='HouseChest5', screen='FoldScreen10', small='SandGarden HouseFloor14 HouseFloor12', wall='WallPiece5 WallPiece8', hang='HouseHanging12', spread='Spread1 Spread0', globe='SpinningGlobe'),
    Games=dict(chair='SuitChair0 SuitChair1 SuitChair2 SuitChair3', arm='SuitChair2 SuitChair3 SuitChair0 SuitChair1', sofa='HouseSofa6', bench='DominoBench', stool='DiceStool0 DiceStool1 DiceStool2', high='DiceStool0 DiceStool1 DiceStool2', table='GameTable', chess='ChessTable', side='JackBox GiantTop', lamp='CardLamp', rug='SnakeRug', cushion='HouseCushion12', plant='HousePlant4 HousePlant0', case='PrizeShelf', chest='HouseChest1', screen='FoldScreen8', small='HouseFloor1 JackBox GiantTop HouseFloor12 HouseFloor2 HouseFloor15', wall='WallPiece9 WallPiece4', hang='HouseHanging2', spread='Spread1 Spread12'),
    MarketA=dict(chair='HouseSeat1', arm='HatChair0 HatChair1', sofa='HouseSofa17', bench='HouseSofa17', stool='TasselPouf', table='HouseTable16 HouseTable4', side='GumMachine', lamp='FlaskLamp LollyLamp', rug='HouseRug9', cushion='HouseCushion8', plant='HousePlant5 HousePlant1', case='PotionCase HerbRail BroomRack', chest='HouseChest4', screen='FoldScreen3 HerbRail', coats='HatTree0 HatTree1', pan='GrinCauldron0 GrinCauldron1 GrinCauldron2', small='GiantMortar GumMachine HouseChest4 GrinCauldron1', wall='WallPiece13 WallPiece11', hang='HouseHanging13 HouseHanging0', spread='Spread7 Spread11'),
    MarketB=dict(chair='HouseSeat1', arm='PawChair0 PawChair1', sofa='HouseSofa17', bench='HouseSofa17', stool='MacaronStool1 MacaronStool3', table='SeerTable HouseTable4', side='PetCrate0 PetCrate1', lamp='LollyLamp', rug='HouseRug10', cushion='HouseCushion9', plant='HousePlant7 HousePlant4', case='SweetRack', chest='HouseChest6', screen='FoldScreen7 SweetRack', perch='ParrotCage', small='PetCrate1 NutSoldier HouseFloor11 HouseFloor9 PetCrate0', wall='WallPiece7 WallPiece1', hang='HouseHanging8 HouseHanging13', spread='Spread8 Spread9', vanity='SwanVanity'),
    Cafe=dict(chair='SpoonChair0 SpoonChair1', arm='TeacupSeat0 TeacupSeat1', sofa='HouseSofa7', bench='HouseSofa7', stool='MacaronStool0 MacaronStool1 MacaronStool2 MacaronStool3', table='CakeTable', side='SpecialsBoard', lamp='CupcakeLamp', rug='HouseRug1', cushion='HouseCushion1', plant='HousePlant7 HousePlant5', case='CakeCabinet', chest='HouseChest3', screen='FoldScreen3', small='CoffeeMachine TeapotStove MacaronStool1 HouseChest3 HouseFloor7 SpecialsBoard MacaronStool3 HouseFloor11 MacaronStool2', wall='WallPiece2 WallPiece9', hang='HouseHanging0 HouseHanging1', spread='Spread0 Spread9 Spread8'),
    Inn=dict(chair='InnChair0 InnChair1', arm='InnBearChair0 InnBearChair1', sofa='HouseSofa3', bench='HouseSofa3', stool='InnCushion0 InnCushion1', table='InnTable0 InnTable1', low='InnTable1', side='HouseFloor5', lamp='InnHoneyLamp', rug='InnRug', cushion='InnCushion0 InnCushion1', plant='HousePlant0 HousePlant5', case='HouseCase0', chest='HouseChest0 HouseChest6', screen='FoldScreen12 FoldScreen7', small='HouseFloor0 HouseFloor3 HouseFloor5 HouseFloor14', wall='WallPiece1 WallPiece4 WallPiece3', hang='HouseHanging1', spread='Spread10 Spread9 Spread1', coats='HatTree1', cello='CelloDancer'),
    Music=dict(chair='DrumStool0 DrumStool1 DrumStool2', arm='LyreChair0 LyreChair1', sofa='HouseSofa5', bench='HouseSofa5', stool='DrumStool0 DrumStool1 DrumStool2', table='HouseTable2', side='MetronomeTable Gramophone', lamp='HornLamp', rug='KeyboardRug', cushion='HouseCushion10', plant='HousePlant5 HousePlant0', case='FiddleCabinet', chest='HouseChest1', screen='FoldScreen2', stand='MusicStand', small='MusicStand Gramophone CelloDancer', drum='DrumStool0 DrumStool1 DrumStool2', cello='CelloDancer', wall='WallPiece10 WallPiece0', hang='HouseHanging3', spread='Spread6 Spread0'),
    LibraryA=dict(chair='BookStool0 BookStool1 BookStool2', arm='OwlChair0 OwlChair1', sofa='HouseSofa4', bench='HouseSofa4', stool='BookStool0 BookStool1 BookStool2', table='HouseTable3', side='AtlasStand ScrollBin', lamp='QuillLamp', rug='InkRug', cushion='HouseCushion11', plant='HousePlant0 HousePlant3', case='CardCatalogue', desk='HouseDesk1', chest='BookCart', screen='CardCatalogue FoldScreen0', stand='AtlasStand', globe='SpinningGlobe', small='Bookworm ScrollBin HouseFloor4 BookCart', wall='WallPiece0 WallPiece2', hang='HouseHanging4', spread='Spread10 Spread2 Spread11'),
    Welcome=dict(chair='HouseSeat2', arm='CrestThrone0 CrestThrone1', sofa='HouseSofa11', bench='HouseSofa11', stool='HouseSeat2', table='HouseTable13', side='HouseChest0', lamp='TinKnight0 TinKnight1', rug='HouseRug11 HouseRug19', cushion='HouseCushion18', plant='HousePlant2 HousePlant7', case='HouseCase1', chest='HouseChest0 HouseChest5', screen='FoldScreen12 FoldScreen0', stand='AtlasStand', globe='SpinningGlobe', small='HouseChest6 HouseFloor0 HouseFloor9', wall='WallPiece3 WallPiece0', hang='StarLantern0 StarLantern1', spread='Spread2 Spread13'),
    Kettle=dict(chair='HouseSeat3', arm='CatChair0 CatChair1', sofa='HouseSofa9', bench='HouseSofa9', stool='YarnPouf0 YarnPouf1 YarnPouf2', table='HouseTable10', side='KettleLamp', lamp='KettleLamp', rug='HouseRug12', cushion='HouseCushion13 YarnPouf0 HouseCushion13 YarnPouf1', plant='HousePlant0 HousePlant4', case='HouseCase2', desk='HouseDesk0', chest='HouseChest6', screen='FoldScreen3 CatTree', coats='HatTree1', chess='ChessTable', small='HouseFloor5 HouseFloor11 CatTree HouseFloor6', wall='WallPiece1 WallPiece2', hang='HouseHanging0', spread='Spread5 Spread0 Spread13'),
    Den=dict(chair='HouseSeat4', arm='FoxChair0 FoxChair1', sofa='HouseSofa8', bench='HouseSofa8', stool='HouseSeat4', table='BurrowTable', side='RootLantern', lamp='RootLantern', rug='HouseRug13', cushion='HouseCushion14', plant='FernPlanter HousePlant0', case='HouseCase3', chest='HouseChest3', screen='FoldScreen7 FoldScreen8', small='HouseFloor7 HouseFloor3 Squirrel0 HouseFloor14 Squirrel1', wall='WallPiece4 WallPiece12', hang='HouseHanging5', spread='Spread13 Spread7'),
    Sleepover=dict(chair='SheepPouf0 SheepPouf1', arm='SheepPouf1 SheepPouf0', sofa='HouseSofa18', bench='HouseSofa18', stool='SheepPouf0 SheepPouf1', table='HouseTable11', side='DreamJar', lamp='DreamJar', rug='HouseRug14', cushion='HouseCushion15', plant='HousePlant3 HousePlant4', case='HouseCase6', chest='HouseChest1', screen='FoldScreen7', bunk='MoonBed', small='HouseFloor5 HouseFloor10 HouseFloor1 HouseFloor6 HouseFloor2 HouseFloor4', wall='WallPiece12 WallPiece9', hang='StarLantern0 HouseHanging12', spread='Spread8 Spread12'),
    Studio=dict(chair='TubeStool0 TubeStool1 TubeStool2', arm='HouseSeat7', sofa='HouseSofa12', bench='HouseSofa12', stool='TubeStool0 TubeStool1 TubeStool2', table='PaletteTable', side='EaselWalker0', lamp='PencilLamp', rug='HouseRug15', cushion='HouseCushion16', plant='HousePlant1 HousePlant4', case='HouseCase4', chest='HouseChest7', screen='EaselWalker1', easel='EaselWalker0 EaselWalker1 EaselWalker2', small='HouseFloor8 HouseFloor2 HouseFloor13 HouseFloor11', wall='WallPiece0 WallPiece12', hang='HouseHanging11', spread='Spread4 Spread13'),
    SkyBar=dict(chair='HouseSeat5', arm='CoupeChair0 CoupeChair1', sofa='HouseSofa10', bench='HouseSofa10', stool='HouseSeat5', high='HouseSeat5', table='HouseTable12', side='MixingArm', lamp='BubbleLamp', rug='HouseRug16', cushion='HouseCushion17', plant='HousePlant6 HousePlant5', case='HouseCase5', chest='HouseChest5', screen='FoldScreen0', small='MixingArm HouseFloor12 Gramophone', wall='WallPiece9 WallPiece8', hang='HouseHanging11 HouseHanging12', spread='Spread8 Spread1'),
    SuiteMoonrise=dict(chair='SuiteChair0', arm='SuiteChair0', sofa='HouseSofa2', stool='StarStool0', table='HouseTable14', side='DreamJar', desk='HouseDesk2', lamp='PlanetLamp', rug='SuiteRug0', cushion='CometCushion0 CometCushion2', plant='HousePlant2 HousePlant6', case='AlmanacCase', chest='HouseChest0', screen='FoldScreen0 MoonScreen', bed='NightBed', night='StarStool1', robes='GownWardrobe', vanity='SwanVanity', coats='HatTree0', small='HouseFloor10 HouseFloor4 LittleScope1', wall='StarMap0 WallPiece1', hang='StarMobile', spread='Spread10 Spread0'),
    SuiteRosewood=dict(chair='SuiteChair1', arm='SuiteChair1', sofa='HouseSofa3', stool='PumpkinStool1', table='LilyTable', low='InnTable1', side='HouseFloor5', desk='HouseDesk2', lamp='LilyLamp', rug='SuiteRug1', cushion='LadybirdCushion', plant='HousePlant5 HousePlant7', case='HouseCase0', chest='HouseChest3', screen='FoldScreen1 MoonScreen', bed='RoseBed', night='PumpkinStool0', robes='GownWardrobe', vanity='SwanVanity', coats='HatTree1', small='HouseFloor3 HouseFloor10 GardenPot5', wall='WallPiece12 WallPiece0', hang='HouseHanging5', spread='Spread9 Spread5'),
    SuiteSeaglass=dict(chair='SuiteChair2', arm='SuiteChair2', sofa='HouseSofa18', stool='AnemonePouf', table='CrabTable', side='Geode0', desk='HouseDesk1', lamp='CoralLamp', rug='SuiteRug2', cushion='StarfishCushion0 StarfishCushion1 StarfishCushion2', plant='TideUrn0 TideUrn1', case='HouseCase10', chest='HouseChest5', screen='FoldScreen5 MoonScreen', bed='BoatBed', night='AnemonePouf', robes='GownWardrobe', vanity='SwanVanity', coats='HatTree0', small='Geode1 SunkenChest HouseFloor6', wall='WallPiece5 WallPiece4', hang='JellyLamp', spread='Spread3 Spread0'),
    SuiteStarling=dict(chair='SuiteChair3', arm='SuiteChair3', sofa='HouseSofa5', stool='EggStool0', table='HouseTable2', low='HouseTable10', side='Gramophone', desk='HouseDesk2', lamp='BirdhouseLamp', rug='SuiteRug3', cushion='FeatherCushion0 FeatherCushion1 FeatherCushion2', plant='HousePlant5 HousePlant2', case='FiddleCabinet', chest='HouseChest6', screen='FoldScreen10 MoonScreen', bed='StarlingBed', night='EggStool1', robes='GownWardrobe', vanity='SwanVanity', coats='HatTree1', small='HouseFloor11 HouseFloor9 BirdBath', wall='WallPiece10 WallPiece1', hang='HangingNest', spread='Spread6 Spread9'),
    Commons=dict(chair='ToadStool0 ToadStool1 ToadStool2', arm='HouseSeat8', sofa='HollowLog', bench='HollowLog', stool='ToadStool0 ToadStool1 ToadStool2', high='HouseSeat9', log='ToadStool0 ToadStool1 ToadStool2', table='StumpTable0 StumpTable1', side='BoltedKeg', lamp='AcornLamp', rug='HouseRug17', cushion='LeafCushion0 LeafCushion1 LeafCushion2', plant='FernPlanter GateTub4', case='SproutShelf', chest='BoltedKeg', screen='HollowLog', small='Squirrel0 HouseFloor7 Squirrel1 BoltedKeg HouseFloor14', wall='WallPiece12', hang='HouseHanging5', spread='Spread13 Spread7 Spread0'),
    Grotto=dict(chair='ClamSeat0 ClamSeat1', arm='ClamSeat0 ClamSeat1', sofa='ClamSeat0', bench='ClamSeat1', stool='AnemonePouf', table='CrabTable', side='Geode0 Geode1', lamp='CoralLamp', rug='SuiteRug2', cushion='StarfishCushion0 StarfishCushion1 StarfishCushion2 AnemonePouf', plant='TideUrn0 TideUrn1', case='SunkenChest', chest='SunkenChest HouseChest5', screen='SunkenChest', bunk='BoatBed', small='Geode0 HouseChest5 Geode1 Glowcaps3', wall='WallPiece4', hang='JellyLamp', spread='Spread3 Spread0', caps='Glowcaps0 Glowcaps1 Glowcaps2 Glowcaps3'),
    Canopy=dict(chair='EggStool0 EggStool1 EggStool2', arm='NestChair0 NestChair1', sofa='NestChair1', bench='HollowLog', stool='EggStool0 EggStool1 EggStool2', table='StumpTable0', side='BirdBath', lamp='BirdhouseLamp', rug='HouseRug18', cushion='FeatherCushion0 FeatherCushion1 FeatherCushion2', plant='FernPlanter HousePlant0', case='SproutShelf', chest='HouseChest3', screen='WoodpeckerPost', easel='EaselWalker2', coats='WoodpeckerPost', small='Squirrel1 BirdBath HouseFloor4 HouseFloor13 Squirrel0', perch='BirdBath', wall='WallPiece12', hang='HangingNest', spread='Spread13 Spread5'),
)
ROOMS['LibraryB'] = {**ROOMS['LibraryA'], 'rug': 'InkRug HouseRug13', 'plant': 'HousePlant2 HousePlant6', 'wall': 'WallPiece2 WallPiece1', 'small': 'BookCart HouseFloor3 Bookworm ScrollBin'}
ROOMS['Nest'] = ROOMS['Canopy']
for _i, _n in enumerate(('Sunpetal', 'Lantern', 'Docks', 'Kiln', 'Thornhollow', 'Keep')):          # the ways out, and the walks in front of the dorms next to them
    ROOMS['Gate' + _n] = dict(bench='GateBench%d' % _i, sofa='GateBench%d' % _i, lamp='GateLamp%d' % _i, post='GateLamp%d' % _i, plant='GateTub%d' % _i, pot='GateTub%d' % _i, coats='GateTub%d' % _i, screen='GateBench%d' % _i,
                              **[dict(chair='PumpkinStool0', arm='PetalChair1', table='HouseTable15', side='GardenPot3', rug='HouseRug2', cushion='LadybirdCushion', chest='HouseChest3', small='HouseFloor7 GardenPot0 GardenPot2', wall='WallPiece12 WallPiece11', hang='HouseHanging5', spread='Spread13', case='SproutShelf'),
                                 dict(chair='HouseSeat1', arm='HouseSeat1', table='HouseTable4', side='HouseChest4', rug='HouseRug10', cushion='HouseCushion9', chest='HouseChest4', small='HouseFloor9 NutSoldier HouseFloor6', wall='WallPiece13 WallPiece6', hang='HouseHanging13', spread='Spread1', case='SweetRack'),
                                 dict(chair='SuiteChair2', arm='SuiteChair2', table='CrabTable', side='HouseChest5', rug='SuiteRug2', cushion='StarfishCushion1 StarfishCushion2', chest='HouseChest5 SunkenChest', small='HouseFloor0 HouseChest5 HouseFloor6', wall='WallPiece4 WallPiece5', hang='HouseHanging8', spread='Spread3', case='HouseCase10'),
                                 dict(chair='AnvilStool', arm='EmberChair1', table='HouseTable5', side='BellowsBeast', rug='HouseRug3', cushion='HouseCushion2', chest='HouseChest2', small='HouseFloor14 BellowsBeast GiantMortar', wall='WallPiece3 WallPiece7', hang='HouseHanging6', spread='Spread7', case='HouseCase7'),
                                 dict(chair='ToadStool1 ToadStool2', arm='HouseSeat8', table='StumpTable1', side='FernPlanter', rug='HouseRug17', cushion='LeafCushion0 LeafCushion2', chest='HouseChest7', small='Squirrel0 HouseFloor7 HouseFloor3', wall='WallPiece12 WallPiece11', hang='HouseHanging5', spread='Spread13', case='HouseCase3'),
                                 dict(chair='BoneChair1', arm='BoneChair0', table='HouseTable8', side='SkeletonCat', rug='HouseRug6', cushion='HouseCushion5', chest='HouseChest2', small='SkeletonCat HouseFloor11 HouseFloor14', wall='WallPiece0 WallPiece7', hang='BatPerch', spread='Spread10', case='CoffinCase')][_i])
OUT = dict(sofa='GardenSeat1 GardenSeat5 HollowLog GardenSeat3 GardenSeat7 GardenSeat0', bench='GardenSeat0 GardenSeat1 GardenSeat2 GardenSeat3 GardenSeat4 GardenSeat5 GardenSeat6 GardenSeat7', arm='PetalChair0 HouseSeat8 PetalChair1 NestChair0', chair='PumpkinStool0 ToadStool0 EggStool1 PumpkinStool1 ToadStool2', stool='ToadStool1 EggStool2',
           log='ToadStool0 PumpkinStool1 ToadStool1 EggStool0 ToadStool2 PumpkinStool0', table='StumpTable0 LilyTable StumpTable1 HouseTable15', low='StumpTable0 StumpTable1', side='BirdBath', lamp='SnailLamp AcornLamp', post='WalkLamp0 WalkLamp1 WalkLamp2 WalkLamp3', rug='HouseRug2 HouseRug17', cushion='LeafCushion0 LadybirdCushion LeafCushion1 FeatherCushion1 LeafCushion2', plant='FernPlanter GardenPot5 GardenPot0', pot='GardenPot0 GardenPot1 GardenPot2 GardenPot3 GardenPot4 GardenPot5 GardenPot6 GardenPot7',
           case='SproutShelf', chest='HouseChest3', screen='Topiary3', small='GardenPiece0 KitePost0 GardenPiece1 HouseFloor7 GardenPiece2 GardenPiece3 GardenPiece4 KitePost1 HouseFloor6 GardenPiece5 GardenPiece6 KitePost2 GardenPiece7', scope='LittleScope0 LittleScope1', wall='WallPiece12', hang='HouseHanging5', spread='Spread13 Spread0 Spread8 Spread5', perch='BirdBath')
ANY = dict(low=None, high='HouseSeat9', log='ToadStool0 ToadStool1 ToadStool2', desk='HouseDesk1', post='WalkLamp0 WalkLamp1 WalkLamp2 WalkLamp3', clock='', globe='SpinningGlobe', scope='LittleScope0 LittleScope1', coats='HatTree0 HatTree1', pan='GrinCauldron0 GrinCauldron2', stand='AtlasStand', easel='EaselWalker0 EaselWalker1 EaselWalker2', perch='ParrotCage', moth='CandleMoth0 CandleMoth1 CandleMoth2',
           grass='Grasses0 Bloom3 Grasses2 Bloom9 Grasses0 Bloom11 Grasses1 Bloom7 Grasses2 Bloom1 Grasses0 Bloom5', bloom=' '.join('Bloom%d' % k for k in (0, 2, 4, 6, 8, 10, 12, 14, 1, 3, 5, 13, 15, 7)) + ' Grasses1 Grasses3', caps='Glowcaps0 Glowcaps1 Glowcaps2 Glowcaps3 Bloom15', topiary='Topiary0 Topiary1 Topiary2 Topiary3 Topiary4 Topiary5',
           ball='MirrorBall', orrery='GreatOrrery', vanity='SwanVanity', robes='GownWardrobe', bed='NightBed RoseBed BoatBed StarlingBed', bunk='MoonBed', night='MoonStool', drum='DrumStool0 DrumStool1 DrumStool2', cello='CelloDancer', chess='ChessTable', pot='HousePlant0 HousePlant1 HousePlant2 HousePlant3 HousePlant4 HousePlant5 HousePlant6 HousePlant7', bit=None, basket=None, heap=None)
BAY = {0: 'Mirrors', 1: 'Observatory', 2: 'ClassFire', 3: 'Theatre', 4: 'ClassIce', 5: 'ClassStorm', 6: 'GateDocks', 7: 'Games', 8: 'ClassLife', 9: 'GateKiln', 10: 'MarketA', 11: 'Cafe', 12: 'GateSunpetal', 13: 'Inn', 14: 'MarketB', 15: 'GateThornhollow', 16: 'ClassBalance', 17: 'Music', 18: 'GateLantern', 19: 'ClassMyth', 20: 'ClassDeath', 21: 'GateKeep', 22: 'LibraryB', 23: 'LibraryA'}
UP = {0: 'Welcome', 7: 'Studio', 10: 'Den', 11: 'SuiteSeaglass', 12: 'Kettle', 13: 'SuiteMoonrise', 14: 'Sleepover', 17: 'SkyBar', 2: 'SuiteRosewood', 5: 'SuiteStarling'}
GATE = {90: 'GateDocks', 135: 'GateKiln', 180: 'GateSunpetal', 225: 'GateThornhollow', 270: 'GateLantern', 315: 'GateKeep'}
SITS = ('chair', 'arm', 'sofa', 'bench', 'stool', 'high', 'log', 'cushion', 'pupils', 'bunk', 'nook', 'stalls'); LOOSE = ('cushion', 'stool', 'high', 'log')          # (somewhere to sit; what's turned to face the way the sitter should)
SMALL = ('heap', 'bit', 'basket', 'plant', 'pot', 'cushion', 'side', 'chest', 'screen', 'globe', 'coats', 'pan', 'easel', 'perch', 'scope', 'log', 'litter', 'bloom', 'grass', 'caps', 'topiary', 'stool', 'clock', 'stand', 'bush', 'rock', 'picnic', 'wash', 'ring_', 'hive', 'bath', 'cart', 'bed_', 'bigcap', 'crystal', 'cairn', 'fish', 'pets', 'veg', 'bench_', 'cask', 'stump', 'drift_', 'skull', 'owls')          # (what can go if there's no room for it)


class Castle(Lay):
    """The castle's layout: whatever plain thing a script puts down, this puts down what belongs there."""
    def __init__(self, name):
        super().__init__(name); self.turn = Counter(); self.used = Counter(); self.tops = []; self.sitters = defaultdict(list); self.settled = 0; self.lost = Counter(); self.fancy = True; self.was = None; self.isles = {}

    # ---- whose things
    def room(self, y=0.0):
        g = self.group
        if g in ROOMS:
            return ROOMS[g]
        if g == 'Hub':
            return OUT
        d = g.rstrip('0123456789'); n = int(g[len(d):] or 0)
        if d == 'Gate':
            return ROOMS[GATE[n]]
        if d == 'Gallery':
            lv, i = n // 100, n % 100; return ROOMS[UP.get(i, BAY[i])] if lv == 1 else ROOMS[BAY[(i * 7 + 5) % 24]]
        if d == 'Ring':
            lv = int(round((y - HALL) / H)); return ROOMS[BAY[n]] if lv < 1 else ROOMS[BAY[(n + 5 * lv) % 24]]
        if d == 'Landing':
            return ROOMS['SuiteSeaglass' if n == 11 else 'SuiteMoonrise' if n == 13 else 'Kettle']
        if d == 'Arrival':
            return ROOMS['Welcome']
        return OUT

    def pick(self, kind, y=0.0, where=None):
        """The next of a room's own of a kind: whichever has been used least, and not the one just used beside it."""
        R = self.room(y); L = R.get(kind)
        if L is None:
            L = ANY.get(kind)
        if L is None:
            L = R.get({'low': 'table', 'bit': 'small', 'basket': 'small', 'heap': 'small', 'high': 'stool', 'bench': 'sofa', 'pot': 'plant'}.get(kind, kind))
        L = ['Hall/' + m for m in (L or '').split() if 'Hall/' + m in INFO]
        if not L:
            return None
        key = (self.group, kind); k = self.turn[key]; self.turn[key] += 1; last = self.turn.get((self.group, kind, 'last')); C = [m for m in L if m != last or len(L) == 1]
        m = L[k % len(L)] if kind in ('chair', 'pupils', 'cushion') else min(C, key=lambda m: (self.used[m], L.index(m))); self.turn[(self.group, kind, 'last')] = m; self.used[m] += 1; return m

    # ---- putting one down
    def own(self, model, pos, yaw=0, scale=1.0, turn=None, kind=None, loose=False, name=''):
        o = INFO[model]; super().put(model, pos, yaw, scale, turn, solid=not loose and o.get('solid') or None, loose=loose, name=name)
        if loose:                                               # (it's in the air, and stays there)
            self.items[-1].update(hall=True, settled=True, kind=kind, fix='air', marks=[], on=[]); return self.items[-1]
        q = self.items[-1]; q.update(hall=True, kind=kind, fix=o.get('fix'), marks=[], on=[], was=self.was); s = float(q['scale'][0])
        for x, z, a, h in o.get('sit') or ():
            with self.at(pos, yaw, turn):
                super().mark('seat', (x * s, 0, z * s), a, h=round(h * s, 3))
            m = self.items[-1]; m['of'] = q; q['marks'].append(m)
        if kind in SITS:
            self.sitters[self.group].append(q)
        t = TOP.get(model.split('/')[1])
        if t and kind in ('table', 'low', 'chess', 'chest', 'desk', 'side'):
            p = q['pos'] + rot(q['turn']) @ np.array([t[0] * s, t[2] * s, t[1] * s]); self.tops.append(dict(p=p, r=t[3] * s, of=q, busy=False))
        return q

    def drop(self, q, why='no room'):
        """Takes something away again, with its seats and whatever stood on it."""
        gone = [q] + q.get('marks', []) + q.get('on', []); ids = {id(g) for g in gone}; self.items[:] = [i for i in self.items if id(i) not in ids]; self.lost[(why, q.get('kind'))] += 1

    def table_near(self, w, reach=.75, high=.8):
        best = None
        for t in self.tops[-400:]:
            d = math.hypot(*(t['of']['pos'] - w)[[0, 2]])
            if d < reach and -.05 < w[1] - t['of']['pos'][1] < high + .5 and t['of']['group'] == self.group and (best is None or d < best[0]):
                best = (d, t)
        return best and best[1]

    def put(self, model, pos=(0, 0, 0), yaw=0, scale=1.0, turn=None, solid=None, loose=False, name='', **slots):
        if not self.fancy or model.startswith('Hall/'):
            return super().put(model, pos, yaw, scale, turn, solid, loose, name, **slots)
        fam, n = model.split('/'); w = self.world(pos); s = float(np.broadcast_to(np.array(scale, float), 3)[0]); kind = KIND.get(model); y = float(w[1])
        if n.startswith(GONE) and (loose or fam == 'Starfall') and not (n.startswith('Tome') and not loose) and not (n.startswith('BeastSkull') and not loose):
            self.lost[('floats', n.rstrip('0123456789'))] += 1; return
        if n.startswith('RuneRing') and pos[1] > .5 and self.group not in ('Commons', 'Sky'):
            self.lost[('floats', 'RuneRing')] += 1; return
        if kind is None:
            t = self.table_near(w, .62) if fam in ('Room', 'Sight', 'Starfall', 'Street') and not loose else None
            if t is not None and w[1] - t['of']['pos'][1] > .5 and not n.startswith(SKIN):
                self.lost[('on a table', n)] += 1; return       # (the table has things of its own on it)
            return super().put(model, pos, yaw, scale, turn, solid, loose, name, **slots)
        f = getattr(self, '_' + kind, None); self.was = (model, s); self.slots = slots
        if f:
            return f(model, pos, yaw, s, w, scale, turn)
        m = self.pick(kind, y)
        if m is None:
            self.lost[('no such thing here', kind)] += 1; return
        self.own(m, pos, yaw, 1.0, turn, kind)

    def vary(self, s=1.0, by=.10):
        """A size a little off the last one's."""
        k = self.turn['size']; self.turn['size'] += 1; return s * (1 - by + 2 * by * ((k * .618) % 1))

    def _case(self, model, pos, yaw, s, w, scale, turn):
        if 'Big' in model and s > .8 and self.group.startswith('Library'):
            v = np.broadcast_to(np.array(scale, float), 3); return self.as_it_was(self.own('Hall/GreatCase%d' % ((1, 3, 2, 0, 1, 2, 3)[self.turns('great cases') % 7]), pos, yaw, (float(v[0]), .90 * float(v[1]), 1.0), turn, 'books_'))      # (the library's walls of books)
        m = self.pick('case', w[1]); m and self.own(m, pos, yaw, 1.0, turn, 'case')

    def _clock(self, model, pos, yaw, s, w, scale, turn):
        return self.as_it_was(self.own('Hall/LongClock%d' % {'MarketA': 0, 'Inn': 1, 'LibraryA': 2}.get(self.group, 3), pos, yaw, s, turn, 'clock'))

    def _candelabra(self, model, pos, yaw, s, w, scale, turn):
        if self.table_near(w) is None:
            return Lay.put(self, model, pos, yaw, scale, turn, Glow='#ffd070*1')

    def _heap(self, model, pos, yaw, s, w, scale, turn):
        k = self.turn[(self.group, 'heaps')]; self.turn[(self.group, 'heaps')] += 1
        if k % 3 == 2:                                          # (there was a lot of it about)
            self.lost[('thinned', 'heap')] += 1; return
        m = self.pick('small', w[1]); m and self.own(m, pos, yaw, self.vary(1.0, .06), turn, 'heap')

    def _bit(self, model, pos, yaw, s, w, scale, turn):
        t = self.table_near(w, .6)
        if t is not None and w[1] - t['of']['pos'][1] > .3:
            self.lost[('on a table', 'bit')] += 1; return
        k = self.turn[(self.group, 'bits')]; self.turn[(self.group, 'bits')] += 1
        if k % 2:
            self.lost[('thinned', 'bit')] += 1; return
        m = self.pick('small', w[1]); m and self.own(m, pos, yaw, self.vary(1.0, .06), turn, 'bit')
    _basket = _bit

    def _litter(self, model, pos, yaw, s, w, scale, turn):
        """What's been left on a table (or on the floor in the middle of some cushions)."""
        t = self.table_near(w); L = [m for m in self.room(w[1]).get('spread', 'Spread0').split()]; key = (self.group, 'spread'); k = self.turn[key]; self.turn[key] += 1; m = 'Hall/' + L[k % len(L)]
        if t is None:
            return self.own(m, pos, yaw, 1.15, turn, 'litter') if pos[1] < 1.6 else None
        if t['busy'] or t['r'] < .20:
            return
        t['busy'] = True; q = t['of']; Lay.put(self, m, (0, 0, 0), yaw, min(1.0, max(.72, t['r'] / .29))); i = self.items[-1]; i.update(pos=t['p'].copy(), hall=True, kind='litter', fix='table', marks=[], on=[]); q['on'].append(i); t['spread'] = i; self.used[m] += 1

    def _wall(self, model, pos, yaw, s, w, scale, turn):
        m = self.pick('wall', w[1]); m and self.own(m, pos, yaw, self.vary(1.12, .08), turn, 'wall')

    def _hang(self, model, pos, yaw, s, w, scale, turn):
        m = self.pick('hang', w[1]); m and self.own(m, pos, yaw, self.vary(1.05, .08), turn, 'hang')

    def _candles(self, model, pos, yaw, s, w, scale, turn):
        """A ring of candles that hung in the air: a lamp of the room's own, that hangs from its ceiling."""
        if self.group in ROOMS and self.group not in ('Commons', 'Grotto', 'Canopy'):
            return self._hang(model, pos, yaw, s, w, scale, turn)
        self.lost[('floats', 'CandleRing')] += 1

    def _kite(self, model, pos, yaw, s, w, scale, turn):
        k = self.turn[(self.group, 'kites')]; self.turn[(self.group, 'kites')] += 1
        if self.group == 'ClassStorm' and k % 2 == 0:
            return self._hang(model, pos, yaw, s, w, scale, turn)
        self.lost[('floats', 'Kite')] += 1

    def _festoon(self, model, pos, yaw, s, w, scale, turn):
        """Lanterns on a line want posts to hang between."""
        if not self.group.startswith('Garden'):
            self.lost[('floats', 'Festoon')] += 1; return
        q = self.own('Hall/LampLine', (pos[0], 0, pos[2]), yaw, 1.0, turn, 'line')

    def _night(self, model, pos, yaw, s, w, scale, turn):
        """By a bed: something to stand the lamp on, and the lamp."""
        q = self.own(self.pick('night', w[1]), pos, yaw, 1.0, turn, 'night'); k = {'SuiteMoonrise': 0, 'SuiteRosewood': 1, 'SuiteSeaglass': 2, 'SuiteStarling': 3}.get(self.group, 0); t = TOP.get(q['model'].split('/')[1], [0, 0, .50, .1])
        for m in q['marks']:                                    # (not for sitting on)
            self.items[:] = [i for i in self.items if i is not m]
        q['marks'] = []; Lay.put(self, 'Hall/BedLamp%d' % k, (0, 0, 0), yaw + 180, 1.0); i = self.items[-1]; i.update(pos=q['pos'] + rot(q['turn']) @ np.array([t[0], t[2], t[1]]), hall=True, kind='bedlamp', fix='table', marks=[], on=[]); q['on'].append(i)

    # ---- out of doors
    def turns(self, *key):
        k = self.turn[key]; self.turn[key] += 1; return k

    def as_it_was(self, q):
        """It stands where the plain one stood, whatever's round it: that's been seen to."""
        q['settled'] = True; return q

    def _tree(self, model, pos, yaw, s, w, scale, turn):
        leaf = self.slots.get('Leaf', self.slots.get('Needle', '')); L = {'LeafPink': (1,), 'LeafGold': (2,), 'LeafLilac': (5, 1, 5)}.get(leaf, (0, 3, 6, 4, 0, 7, 3, 6)); k = L[self.turns('trees', leaf) % len(L)]; self.as_it_was(self.own('Hall/CastleTree%d' % k, pos, yaw, self.vary(1.06 * s, .07), turn, 'tree'))

    def _bigcap(self, model, pos, yaw, s, w, scale, turn):
        k = self.turns('caps'); self.own('Hall/BigCap%d' % (k * 3 % 4), pos, yaw, self.vary(min(1.15, 1.35 * s), .12), turn, 'bigcap')

    def _bed_(self, model, pos, yaw, s, w, scale, turn):
        k = self.turns('beds'); self.own('Hall/FlowerBed%d' % (k * 5 % 6), pos, yaw, float(np.clip(.92 * s, .62, 1.1)), turn, 'bed_')

    def _bush(self, model, pos, yaw, s, w, scale, turn):
        k = self.turns('bushes'); self.own('Hall/Bush%d' % (k * 2 % 5), pos, yaw, self.vary(min(1.7, s * (1.15 if 'Mound' in model else .72)), .10), turn, 'bush')

    def _rock(self, model, pos, yaw, s, w, scale, turn):
        k = self.turns('rocks'); self.own('Hall/Rock%d' % ((0, 1, 0, 2, 3, 2)[k % 6]), pos, yaw, self.vary(min(1.4, .82 * s), .12), turn, 'rock')

    def _picnic(self, model, pos, yaw, s, w, scale, turn):
        k = self.turns('picnics')
        if k % 5 in (2, 4):                                     # (there were an awful lot of picnics)
            return self.own(self.pick('small', w[1]), pos, yaw, 1.0, turn, 'heap')
        self.own('Hall/Picnic%d' % (k % 4), pos, yaw, 1.0, turn, 'picnic')

    def _wash(self, model, pos, yaw, s, w, scale, turn):
        k = self.turns('washing')
        if k % 3 == 2:
            return self.own('Hall/LampLine', pos, yaw, .9, turn, 'wash') and None
        self.own('Hall/WashLine%d' % (k % 5 % 3), pos, yaw, 1.0, turn, 'wash')

    def _hedge(self, model, pos, yaw, s, w, scale, turn):
        v = np.broadcast_to(np.array(scale, float), 3); k = self.turns('hedges'); low = v[1] < .7; self.as_it_was(self.own('Hall/HedgeLow%d' % (k % 2) if low else 'Hall/HedgeWall%d' % (k % 2), pos, yaw, (float(v[0]) * (1.0 if low else 1.02), 1.15 if low else float(v[1]), 1.1 if low else float(v[2])), turn, 'hedge'))

    def _ring_(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/FairyRing%d' % (self.turns('rings') % 2), pos, yaw, min(1.0, 1.3 * s), turn, 'ring_')

    def _snack(self, model, pos, yaw, s, w, scale, turn):
        """Something nice on wheels: a different cart comes to each place."""
        self.own('Hall/' + dict(Theatre='PopcornCart', ClassIce='SnowconeSled', MarketB='FlossSnail', Kettle='CatTrolley', Sleepover='CocoaWagon').get(self.group, 'LemonCart'), pos, yaw, 1.0, turn, 'snack')

    def _suite(self, names, pos, yaw, turn, kind, off=0.0):
        """What each of the four suites has one of, and none has the same (hall_suites2.py)."""
        k = {'SuiteMoonrise': 0, 'SuiteRosewood': 1, 'SuiteSeaglass': 2, 'SuiteStarling': 3}.get(self.group, 1); return self.as_it_was(self.own('Hall/' + names.split()[k], pos, yaw, 1.0, turn, kind))

    def _range_(self, model, pos, yaw, s, w, scale, turn):
        one = dict(Cafe='GingerOven', Kettle='CatRange').get(self.group)
        self.as_it_was(self.own('Hall/' + one, pos, yaw, s, turn, 'range_')) if one else self._suite('MoonKitchen RoseKitchen ReefKitchen NestKitchen', pos, yaw, turn, 'range_')

    def _by_turns(name, n, kind, still=False, step=1):
        """Several of a sort, one after another."""
        def go(self, model, pos, yaw, s, w, scale, turn):
            q = self.own('Hall/%s%d' % (name, self.turns(name) * step % n), pos, yaw, float(np.clip(s, .8, 1.2)), turn, kind); return self.as_it_was(q) if still else q
        return go
    _wheel_ = _by_turns('PotWheel', 4, 'wheel_'); _kiln = _by_turns('Kiln', 4, 'kiln'); _dancer = _by_turns('Dancer', 6, 'dancer', step=5); _statue = _by_turns('MythStatue', 4, 'statue', True); _grave = _by_turns('Grave', 4, 'grave')

    _urn = _by_turns('Urn', 6, 'urn', step=5); _rowboat = _by_turns('RowBoat', 3, 'rowboat', True); _ropes = _by_turns('RopePile', 2, 'ropes'); _hammock = _by_turns('Hammock', 3, 'hammock', True); _bank = _by_turns('CandleBank', 3, 'bank', True); _drift = _by_turns('SnowHeap', 3, 'drift', True)
    _glass_ = _by_turns('SandGlass', 4, 'glass_', True); _stall_ = _by_turns('MarketStall', 6, 'stall_', True); _pin = _by_turns('PinTable', 3, 'pin', True); _bags = _by_turns('BagCart', 3, 'bags'); _tomb = _by_turns('StoneBed', 4, 'tomb', True); _fort = _by_turns('PillowFort', 3, 'fort', True); _dummy = _by_turns('Dummy', 3, 'dummy')
    _bust = _by_turns('Bust', 4, 'bust', True); _bowl = _by_turns('FireBowl', 3, 'bowl', True); _ices = _by_turns('IceFringe', 3, 'ices')

    def _photo(self, model, pos, yaw, s, w, scale, turn):
        self.as_it_was(self.own('Hall/PhotoSeat%d' % {'Roof08': 0, 'Garden5': 1, 'Roof11': 2, 'Roof14': 3}.get(self.group, 4), pos, yaw, s, turn, 'sofa'))

    def _coil(self, model, pos, yaw, s, w, scale, turn):
        self.as_it_was(self.own('Hall/StormCoil%d' % (s < .9), pos, yaw, s if s > .9 else s * 1.15, turn, 'coil'))

    def _chand(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/Chandelier%d' % {'Inn': 0, 'LibraryA': 1}.get(self.group, 2), pos, yaw, scale, turn, 'hang')

    def _side_(self, model, pos, yaw, s, w, scale, turn):
        Lay.put(self, 'Hall/SideCurtain%d' % (self.group == 'Mirrors'), pos, yaw, scale, turn)

    def _heart(self, model, pos, yaw, s, w, scale, turn):
        Lay.put(self, 'Hall/HeartCrystal%d' % (self.group == 'Grotto'), pos, yaw, scale, turn, solid=True if self.group == 'Grotto' else None)

    def _just_there(name, n, solid=None, size_=None):
        """Several of a sort, one after another, each exactly where the plain one stood (a script knows the place, or they join on to each other)."""
        def go(self, model, pos, yaw, s, w, scale, turn):
            Lay.put(self, 'Hall/%s%d' % (name, self.turns(name) % n), pos, yaw, scale if size_ is None else size_, turn, solid=solid)
        return go
    _notice = _just_there('NoticeBoard', 5); _niche = _just_there('WindowSeat', 7, True); _pit_ = _just_there('FireRing', 4, True); _bar_ = _just_there('BarRun', 5, True, 1.0); _shelves = _just_there('BarWall', 4, .95); _wands = _just_there('WandFan', 4, .7); _sweet = _just_there('SweetShop', 3, .9)
    _fours = _just_there('FourFrame', 3, .8); _arch_ = _just_there('RoseGate', 4, True); _pens_ = _just_there('PenFriend', 4, .8); _swing_ = _just_there('SwingTree', 3, .6); _wish = _just_there('WishPool', 2, .9); _bake = _by_turns('BakeShelf', 3, 'bake', True)
    _ladder = _just_there('RollLadder', 4, .6); _pots_ = _just_there('PotShelf', 3); _draughts = _just_there('DraughtTable', 3, .8); _irons = _just_there('FireTools', 5); _ropeline = _just_there('RopeLine', 4, .5); _cask = _by_turns('GlowCask', 6, 'cask'); _stump = _by_turns('OldStump', 6, 'stump'); _drift_ = _by_turns('DriftLog', 4, 'drift_')

    def _one(self, model, pos, yaw, s, w, scale, turn):
        """One of the great pieces, exactly where the plain one stood."""
        names, k, solid, way = ONES[model]; names = (names.get(self.group, names['']) if isinstance(names, dict) else names).split(); name = 'Hall/' + names[self.turns(names[0]) % len(names)]; pos = np.array(pos, float)
        if way == 'floor':
            y = lay_settle.Solid(self.items, BUILT).floor(float(w[0]), float(w[1]), float(w[2]), .2, 4.0); pos[1] += 0.0 if y is None else y - float(w[1]); way = 0
        Lay.put(self, name, pos, yaw + way, scale if k is None else k, turn, solid=solid)

    def _gone_(self, *a):
        """(The owl comes with her perch now.)"""

    def _owls(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/OwlPost%d' % (self.turns('owls') % 3), pos, yaw + 180, 1.0, turn, 'owls')

    def _skull(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/BeastHead%d' % (self.turns('skulls') % 6), pos, yaw + 180, float(np.clip(s * 1.3, .9, 1.2)), turn, 'skull')

    def _mats(self, model, pos, yaw, s, w, scale, turn):
        Lay.put(self, 'Hall/MatPile%d' % (0 if model.endswith('0') else 1 + self.turns('mats') % 3), pos, yaw, scale, turn, solid=.8)

    def _net(self, model, pos, yaw, s, w, scale, turn):
        """A net wants a wall to hang on."""
        self.own('Hall/NetLine%d' % (self.turns('nets') % 6), (pos[0], pos[1] + 2.6, pos[2]), yaw, .9, turn, 'wall')

    def _piano(self, model, pos, yaw, s, w, scale, turn):
        Lay.put(self, 'Hall/UprightPiano%d' % {'Inn': 1, 'Music': 2}.get(self.group, 0), pos, yaw, scale, turn, solid=.9)

    def _chimes_(self, model, pos, yaw, s, w, scale, turn):
        Lay.put(self, 'Hall/ChimeFrame%d' % {'Music': 1, 'Canopy': 2}.get(self.group, 0), pos, yaw, scale, turn, solid=.6)

    def _booth(self, model, pos, yaw, s, w, scale, turn):
        self.as_it_was(self.own('Hall/' + ('SkyBooth' if self.group == 'SkyBar' else 'CakeBooth'), pos, yaw, 1.0, turn, 'booth'))

    def _sconce(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/MaskSconce', pos, yaw, s, turn, 'sconce')

    def _egg(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/NightEgg%d' % {'SuiteMoonrise': 0, 'SuiteRosewood': 1, 'SuiteSeaglass': 2, 'SuiteStarling': 3}.get(self.group, 4), pos, yaw, s, turn, 'egg')

    def _bigm(self, model, pos, yaw, s, w, scale, turn):
        """The great mirrors: the glass is where it was, and every frame's its room's own."""
        n = 'WideFrame%d' % {'Commons': 1, 'Grotto': 2}.get(self.group, 0) if model.endswith('0') else 'GreatFrame%d' % (self.turns('glasses') % 4 if self.group == 'Mirrors' else {'Welcome': 4, 'Commons': 5, 'SuiteMoonrise': 6, 'SuiteRosewood': 7, 'SuiteSeaglass': 8, 'SuiteStarling': 9}.get(self.group, 1)); Lay.put(self, 'Hall/' + n, pos, yaw, scale, turn)

    def _tub(self, model, pos, yaw, s, w, scale, turn):
        self._suite('MoonBath RoseBath ClamBath SwanBath', pos, yaw, turn, 'tub')

    def _hearth_(self, model, pos, yaw, s, w, scale, turn):
        self._suite('MoonHearth RoseHearth ReefHearth NestHearth', pos, yaw, turn, 'hearth_')

    def _hive(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/BeeHouse%d' % (self.turns('hives') % 2), pos, yaw, 1.0, turn, 'hive')

    def _bath(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/BirdBath', pos, yaw, 1.0, turn, 'bath')

    def _cart(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/FlowerCart%d' % (self.turns('carts') % 2), pos, yaw, 1.0, turn, 'cart')

    def _veg(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/VegBed%d' % (self.turns('veg') % 3), pos, yaw, (1.0, 1.0, float(np.broadcast_to(np.array(scale, float), 3)[2])), turn, 'veg')

    def _bench_(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/PotBench%d' % (self.turns('potting') % 2), pos, yaw, 1.0, turn, 'bench_')

    def _pets(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/CatTree', pos, yaw, 1.0, turn, 'pets')

    def _fish(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/FishGlobe%d' % (self.turns('fish') % 2), pos, yaw, 1.0, turn, 'fish')

    def _crystal(self, model, pos, yaw, s, w, scale, turn):
        k = self.turns('crystals'); self.own('Hall/StarCrystals%d' % ((0, 1, 0, 2)[k % 4] if self.group != 'ClassIce' else 0), pos, yaw, self.vary(float(np.clip(.72 * s * (.8 if 'Crystals' in model else 1), .5, 1.2)), .12), turn, 'crystal')

    def _cairn(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/Cairn%d' % (self.turns('cairns') % 2), pos, yaw, 1.0, turn, 'cairn')

    def _koi(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/Koi%d' % (self.turns('koi') % 3), pos, yaw, self.vary(.95 * s, .2), turn, 'koi', loose=True, name='School')

    def _boat_(self, model, pos, yaw, s, w, scale, turn):
        self.own('Hall/CanalBoat%d' % (self.turns('boats') * 2 % 5), pos, yaw, 1.0, turn, 'boat_', loose=True, name='Float')

    def _lantern(self, model, pos, yaw, s, w, scale, turn):
        """A lantern on a cord out of the great tree: the cord as long as it takes."""
        k = self.turns('lanterns'); l = 3.1 * float(np.broadcast_to(np.array(scale, float), 3)[1]); pos = np.array(pos, float); best = None
        if getattr(self, '_crown', None) is None:
            self._crown = lay_settle.Solid(self.items, ('Bough', 'Limbs'))
        for r in (0, .8, 1.6, 2.6, 3.6, 5.0):                   # (the underside of whatever leaves or limb are nearest over the place)
            for a in range(0, 360, 45) if r else (0,):
                x, z = pos[0] + r * math.sin(math.radians(a)), pos[2] + r * math.cos(math.radians(a)); y = pos[1] - 6.0
                while y < pos[1] + 9:
                    h = self._crown.cast((x, y, z), (0, 1, 0), pos[1] + 9 - y)
                    if h is None:
                        break
                    y += h[0]
                    if h[1][1] < -.35 and (best is None or abs(y - pos[1]) + 1.2 * r < best[0]):
                        best = (abs(y - pos[1]) + 1.2 * r, np.array([x, y + .05, z]))
                    y += .02
            if best is not None and best[0] < 1.2 * r + 2.5:
                break
        if best is None:
            return
        pos = best[1]; self.as_it_was(self.own('Hall/LanternCord', pos, yaw, (1.0, l, 1.0), turn, 'cord')); self.as_it_was(self.own('Hall/TreeLantern%d' % (k % 4), (pos[0], pos[1] - l + .02, pos[2]), yaw + 40 * k, self.vary(1.25, .15), turn, 'lantern'))

    # ---- built in
    def _banner(self, model, pos, yaw, s, w, scale, turn):
        k = {'Fire': 0, 'Ice': 1, 'Storm': 2, 'Life': 3, 'Death': 4, 'Myth': 5, 'Balance': 6}.get(self.slots.get('Cloth', '')[6:], 0); self.own('Hall/SchoolBanner%d' % k, pos, yaw, float(np.clip(1.25 * s, .8, 1.2)), turn, 'banner')

    def _door(self, model, pos, yaw, s, w, scale, turn):
        k = {'#7a52c8': 0, '#2f8a84': 1, '#c84a72': 2, '#c07a30': 3}.get(self.slots.get('Paint', ''), self.turns('doors') % 4); self.as_it_was(self.own('Hall/OakDoor%d' % k, pos, yaw, 1.0, turn, 'door'))

    def _drape(self, model, pos, yaw, s, w, scale, turn):
        k = {'#8a5cf0': 0, '#5a6ad0': 1, '#e8c040': 2, '#8a3ac0': 0, '#c84a72': 3}.get(self.slots.get('Cloth', self.slots.get('Fabric', '')), 4); self.as_it_was(self.own('Hall/Drape%d' % k, pos, yaw, scale, turn, 'drape'))

    def _books_(self, model, pos, yaw, s, w, scale, turn):
        k = self.turns('book walls'); self.as_it_was(self.own('Hall/GreatCase%d' % (0 if model.endswith('0') and k % 4 == 0 else (1, 2, 3)[k % 3]), pos, yaw, scale, turn, 'books_'))

    def _stalls(self, model, pos, yaw, s, w, scale, turn):
        k = self.turns('stalls', self.slots.get('Paint', '')); self.as_it_was(self.own('Hall/Stalls%d' % ((2, 3, 2, 2)[k % 4] if self.slots.get('Paint') == '#8a2a80' else k % 2), pos, yaw, scale, turn, 'stalls'))

    def _nook(self, model, pos, yaw, s, w, scale, turn):
        k = {'Den': 0, 'SuiteMoonrise': 1, 'SuiteRosewood': 2, 'SuiteSeaglass': 3, 'SuiteStarling': 4, 'Inn': 5, 'MarketB': 1}.get(self.group, self.turns('nooks') % 6); self.as_it_was(self.own('Hall/Nook%d' % (self.turns('den nooks') % 6 if self.group == 'Den' else k), pos, yaw, 1.0, turn, 'nook'))

    def _moth(self, model, pos, yaw, s, w, scale, turn):
        k = self.turn[(self.group, 'moths')]; self.turn[(self.group, 'moths')] += 1
        if k % 3:
            self.lost[('thinned', 'moth')] += 1; return
        self.own(self.pick('moth'), pos, yaw, self.vary(1.0, .12), loose=True, name='Flutter')

    def _rug(self, model, pos, yaw, s, w, scale, turn):
        m = self.pick('rug', w[1])
        if m is None:
            return
        a, b = (np.array(v) for v in size(m)); big = max(b[0] - a[0], b[2] - a[2]); self.own(m, (pos[0], pos[1] - .010, pos[2]), yaw, float(np.clip(4.0 * s / big, .72, 1.12)), turn, 'rug')

    def _runner(self, model, pos, yaw, s, w, scale, turn):
        """A long rug: pieces of the room's own, end to end."""
        sx, _, sz = np.broadcast_to(np.array(scale, float), 3); long_, wide = 5.0 * sx, 3.0 * sz; gallery = wide < 1.8 and long_ > 6; m = 'Hall/Runner%d' % (int(''.join(c for c in self.group if c.isdigit()) or 0) * 5 % 6) if gallery else self.pick('rug', w[1])
        if m is None:
            return
        a, b = (np.array(v) for v in size(m)); lx, lz = b[0] - a[0], b[2] - a[2]; side = lz > lx; L_ = max(lx, lz); W_ = min(lx, lz); k = min(1.12, max(.7, wide / W_)); n = max(1, int((long_ + .8) // (L_ * k + .8))); step = long_ / n
        with self.at(pos, yaw, turn):
            for j in range(n):
                self.own(m, ((j - (n - 1) / 2) * step, -.010, 0), 90 if side else 0, k, None, 'rug')

    def _plant(self, model, pos, yaw, s, w, scale, turn):
        m = self.pick('plant', w[1]); m and self.own(m, pos, yaw, self.vary(1.08, .10), turn, 'plant')

    def _pot(self, model, pos, yaw, s, w, scale, turn):
        m = self.pick('pot', w[1]); m and self.own(m, pos, yaw, self.vary(1.0, .08), turn, 'pot')

    def _green(self, kind, pos, yaw, s, w, turn, big):
        m = self.pick(kind, w[1]); m and self.own(m, pos, yaw, self.vary(big, .14), turn, kind)

    def _grass(self, model, pos, yaw, s, w, scale, turn):
        self._green('grass', pos, yaw, s, w, turn, 1.15)

    def _bloom(self, model, pos, yaw, s, w, scale, turn):
        self._green('bloom', pos, yaw, s, w, turn, 1.0 if s > .75 else .8)

    def _caps(self, model, pos, yaw, s, w, scale, turn):
        k = self.turn[(self.group, 'caps', 'n')]; self.turn[(self.group, 'caps', 'n')] += 1
        if k % 2 and self.group not in ('Grotto', 'ClassDeath'):
            self.lost[('thinned', 'caps')] += 1; return
        self._green('caps', pos, yaw, s, w, turn, 1.1)

    def _pupils(self, model, pos, yaw, s, w, scale, turn):
        k = {'Fire': 0, 'Ice': 1, 'Storm': 2, 'Life': 3, 'Death': 4, 'Myth': 5, 'Balance': 6}.get(self.group[5:], 0); self.own('Hall/ClassDesk%d' % k, pos, yaw, 1.0, turn, 'pupils')

    def _master(self, model, pos, yaw, s, w, scale, turn):
        k = {'Fire': 0, 'Ice': 1, 'Storm': 2, 'Life': 3, 'Death': 4, 'Myth': 5, 'Balance': 6}.get(self.group[5:], 0); self.own('Hall/MasterDesk%d' % k, pos, yaw, 1.0, turn, 'desk')

    def _board(self, model, pos, yaw, s, w, scale, turn):
        k = {'Fire': 0, 'Ice': 1, 'Storm': 2, 'Life': 3, 'Death': 4, 'Myth': 5, 'Balance': 6}.get(self.group[5:], 0); n = self.turn[(self.group, 'boards')]; self.turn[(self.group, 'boards')] += 1
        if n:                                                   # one board a class is plenty; the other side has something of the school's
            m = self.pick('case', w[1]); q = self.own(m, (pos[0], pos[1], pos[2]), yaw, 1.0, turn, 'case')
        else:
            q = self.own('Hall/ClassBoard%d' % k, pos, yaw, 1.0, turn, 'board')
        q['fall'] = True                                        # (it was in the air: down to the floor with it)

    def _set4(self, model, pos, yaw, s, w, scale, turn):
        """A table for four: the table here, its stools when their marks come."""
        k = 'low' if model.endswith('2') else 'table'; m = self.pick(k, w[1]) or self.pick('table', w[1]); q = self.own(m, pos, yaw, 1.0, turn, k); q['four'] = True; self.used[m] += 0

    # ---- marks: a seat belongs to the chair that's there now, a mug stands on the table that's there now
    def mark(self, kind, pos=(0, 0, 0), yaw=0, turn=None, **kw):
        if not self.fancy:
            return super().mark(kind, pos, yaw, turn, **kw)
        w = self.world(pos)
        if kind == 'seat':
            best = None
            for q in self.sitters[self.group][-160:]:
                d = q['pos'] - w; r = math.hypot(d[0], d[2]); b = 1.7 if q['kind'] == 'nook' else .95 if q['kind'] in ('sofa', 'bench', 'pupils', 'stalls') else .62
                if r < b and abs(d[1]) < .7 and (best is None or r < best[0]):
                    best = (r, q)
            if best:
                q = best[1]
                if q['kind'] in LOOSE and not q.get('faced'):
                    q['faced'] = True; new = self.turned(yaw, turn); d = new[1] - q['turn'][1]; q['turn'] = new
                    for m in q['marks']:
                        m['turn'] = (m['turn'][0], m['turn'][1] + d, m['turn'][2]); m['pos'] = q['pos'] + rot((0, d, 0)) @ (m['pos'] - q['pos'])
                return
            for q in reversed([t['of'] for t in self.tops[-60:]]):           # a stool for a place at a table that had none of its own
                d = w - q['pos']; r = math.hypot(d[0], d[2])
                if q.get('four') and .5 < r < 1.5 and abs(d[1]) < .5:
                    m = self.pick('stool' if self.group in ('Commons', 'Canopy') else 'chair', w[1])
                    if m:
                        a, b = size(q['model']); c, e = size(m); need = max(b[0] - a[0], b[2] - a[2]) / 2 + .30; k = max(1.0, need / r); p = np.array(pos, float); o = np.linalg.inv(self._at[-1][0]) @ (q['pos'] + d * [k, 0, k] - self._at[-1][1]); self.own(m, (o[0], p[1], o[2]), yaw, 1.0, turn, 'chair')
                    return
        elif kind == 'mug':
            t = self.table_near(w, .9)
            if t is not None:
                d = (w - t['p'])[[0, 2]]; r = np.linalg.norm(d); k = max(0.0, t['r'] - .07); d = d / r * min(r, k) if r > 1e-3 else d
                if t['r'] < .36 and 'spread' in t:              # (there's room for one of them)
                    i = t.pop('spread'); t['of']['on'].remove(i); self.items[:] = [x for x in self.items if x is not i]
                super().mark(kind, pos, yaw, turn, **kw); m = self.items[-1]; m['pos'] = np.array([t['p'][0] + d[0], t['p'][1], t['p'][2] + d[1]]); t['of']['on'].append(m); return
        return super().mark(kind, pos, yaw, turn, **kw)

    # ---- where it really stands
    def move(self, q, d):
        """Shifts a thing, its seats and whatever's on it."""
        d = np.array(d, float)
        for i in [q] + q['marks'] + q['on']:
            i['pos'] = np.array(i['pos'], float) + d
        for t in self.tops:
            if t['of'] is q:
                t['p'] = t['p'] + d

    def settle(self, say=False):
        """Everything of the castle's own that's been laid since last time: down onto its floor, back against its wall, up to its ceiling, and out of the others' way."""
        new = [q for q in self.items if q.get('hall') and not q.get('settled') and q['fix'] != 'table']; S = lay_settle.Solid(self.items, BUILT); before = Counter(self.lost)
        for q in new:
            q['settled'] = True
        for q in [q for q in new if q['fix'] == 'wall']:
            self.lean(q, S)
        for q in [q for q in new if q['fix'] == 'ceiling']:
            self.hang(q, S)
        flat = [q for q in new if q['fix'] is None and q['kind'] == 'rug']; stand = [q for q in new if q['fix'] is None and q['kind'] != 'rug']; order = {k: i for i, k in enumerate(('board', 'pupils', 'desk', 'bed', 'bunk', 'sofa', 'table', 'low', 'chess', 'case', 'robes', 'vanity', 'bench', 'arm', 'post', 'lamp', 'chair', 'high', 'stool', 'log', 'side', 'chest', 'screen', 'stand', 'globe'))}
        G = defaultdict(list); mine = {id(q) for q in new}      # what's standing about already, by where
        for i in self.items:
            if i['k'] != 'm' or 'l' in i['flags'] or i.get('fix') or i.get('kind') == 'rug' or id(i) in mine:
                continue
            n = i['model'].split('/')[1]
            if n.startswith(SKIN) and i['model'].startswith('Starfall') and not n.startswith('FloorCushion') or n.startswith(OPEN) or 'Rug' in n or n.startswith('RuneRing'):
                continue
            self.book(G, i)
        for q in flat:
            self.lay_flat(q, S)
        for q in sorted(stand, key=lambda q: order.get(q['kind'], 50)):
            if self.stand(q, S, G):
                self.book(G, q)
        if say:
            print({k: v for k, v in (Counter(self.lost) - before).items()})

    CELL = 2.5

    def book(self, G, i):
        a, b = size(i['model']); P = lay_settle.corners(i, (a, b), .94); s = float(i['scale'][1]); y = float(i['pos'][1]); r = dict(P=P, c=np.mean(P, 0), y0=y + a[1] * s, y1=y + b[1] * s, i=i); r['r'] = max(math.hypot(*(p - r['c'])) for p in P); c = r['c']
        for u in range(int((c[0] - r['r']) // self.CELL), int((c[0] + r['r']) // self.CELL) + 1):
            for v in range(int((c[1] - r['r']) // self.CELL), int((c[1] + r['r']) // self.CELL) + 1):
                G[(u, v)].append(r)

    def clash(self, G, P, y0, y1, skip=()):
        """How far a footprint is inside whatever's there: the worst of it."""
        c = np.mean(P, 0); r = max(math.hypot(*(p - c)) for p in P); worst = 0.0; seen = set(); who = []
        for u in range(int((c[0] - r) // self.CELL), int((c[0] + r) // self.CELL) + 1):
            for v in range(int((c[1] - r) // self.CELL), int((c[1] + r) // self.CELL) + 1):
                for o in G.get((u, v), ()):
                    if id(o) in seen or id(o) in skip:
                        continue
                    seen.add(id(o))
                    if o['y1'] < y0 + .06 or o['y0'] > y1 - .06 or math.hypot(*(o['c'] - c)) > o['r'] + r:
                        continue
                    d, _ = lay_settle.deep(P, o['P'])
                    if d > .025:
                        who.append(o); worst = max(worst, d)
        return worst, who

    def even(self, S, P, y, c):
        """Is the floor under all of it, and flat?"""
        for p in list(P) + [c]:
            h = S.floor(p[0], y, p[1], .5, .8)
            if h is None or abs(h - y) > .035:
                return False
        return True

    def walled(self, S, P, y, c, high):
        """Does a wall go through it?"""
        for h in ((.35,) if high < .7 else (.35, min(high * .85, 1.7))):
            for p in P:
                d = np.array([p[0] - c[0], 0, p[1] - c[1]]); l = np.linalg.norm(d)
                if l > .05 and S.cast((c[0], y + h, c[1]), d / l, l) is not None:
                    return True
        return False

    def back(self, q, S):
        """What belongs with its back to a wall: square to it, and right up to it."""
        for _ in range(2):
            n = rot(q['turn']) @ np.array([0, 0, 1.0]); D = [S.cast(q['pos'] + np.array([0, y, 0]) + n * .10, -n, 3.4 if q['kind'] in ('case', 'clock') else 1.35) for y in (.5, 1.5)]; D = [h for h in D if h is not None and h[1] @ n > .90]
            if not D:
                return
            h = min(D, key=lambda h: h[0]); yaw = math.degrees(math.atan2(h[1][0], h[1][2])); self.face(q, yaw); a, _b = size(q['model']); n = rot(q['turn']) @ np.array([0, 0, 1.0]); self.move(q, -n * (h[0] - .10 + a[2] * float(q['scale'][2]) - .012))

    def face(self, q, yaw):
        """Turns a thing (and its seats, and whatever's on it) about where it stands."""
        d = yaw - q['turn'][1]; q['turn'] = (q['turn'][0], yaw, q['turn'][2]); m = rot((0, d, 0))
        for i in q['marks'] + q['on']:
            i['pos'] = q['pos'] + m @ (i['pos'] - q['pos']); i['turn'] = (i['turn'][0], i['turn'][1] + d, i['turn'][2])
        for t in self.tops:
            if t['of'] is q:
                t['p'] = q['pos'] + m @ (t['p'] - q['pos'])

    def stand(self, q, S, G):
        """Onto the floor, clear of everything; a small thing there's no room for goes. True if it's still there."""
        small = q['kind'] in SMALL; x, y, z = q['pos']; h = S.floor(x, y, z, .6 if not q.get('fall') else .2, .5 if not q.get('fall') else 6.0)
        if h is None:
            if small and q['kind'] not in ('log', 'plant', 'pot') and self.group not in ('Commons',):
                self.drop(q, 'no floor'); return False
        elif abs(h - y) < .30 or q.get('fall'):
            self.move(q, (0, h - y, 0))
        if q['kind'] in ('case', 'robes', 'vanity', 'clock'):
            self.back(q, S)
        size_ = size(q['model']); y = float(q['pos'][1]); s = float(q['scale'][1]); y0, y1 = y + size_[0][1] * s, y + size_[1][1] * s; green = q['kind'] in ('grass', 'bloom', 'caps'); k = .55 if green else .72 if q['kind'] in ('bush', 'rock', 'bigcap', 'picnic', 'wash', 'crystal') else .90; P = lay_settle.corners(q, size_, k); c = np.mean(P, 0); skip = set()
        if q.get('was') and not green:                          # (what the old one stood in on purpose, this one may)
            old = dict(q, model=q['was'][0], scale=np.full(3, q['was'][1])); O = lay_settle.corners(old, size(q['was'][0]), .9); skip = {id(o) for o in self.clash(G, O, y0, y1)[1] if not o['i'].get('hall')}
        good = lambda P, c: self.clash(G, P, y0, y1, skip)[0] == 0 and (h is None or self.even(S, P, y, c)) and (green or not self.walled(S, P, y, c, y1 - y0))
        if good(P, c):
            return True
        if not green:
            for r in (.12, .24, .36, .50, .65) + ((.85, 1.05, 1.3, 1.6, 1.9) if q['kind'] == 'isle' else ()):
                for a in range(12):
                    d = np.array([math.sin(a * math.tau / 12 + r * 9), math.cos(a * math.tau / 12 + r * 9)]) * r; D = [p + d for p in P]
                    if good(D, c + d):
                        self.move(q, (d[0], 0, d[1])); return True
        worst, who = self.clash(G, P, y0, y1, skip)
        if small or worst > .16 or self.walled(S, P, y, c, y1 - y0):
            if q['kind'] in ('desk', 'pupils', 'bed', 'board', 'bunk') and worst < .5:
                return True
            self.drop(q); return False
        return True

    def lay_flat(self, q, S):
        """A rug: all of it on one level, and not on another rug."""
        x, y, z = q['pos']; h = S.floor(x, y, z, .5, .5)
        if h is None:
            self.drop(q, 'no floor'); return
        self.move(q, (0, h - y, 0)); y = h; size_ = size(q['model'])
        for k in (1.0, .86, .74):
            P = lay_settle.corners(dict(q, scale=q['scale'] * k), size_, .97); c = np.mean(P, 0); mid = [(P[a] + P[(a + 1) % 4]) / 2 for a in range(4)]
            if self.even(S, list(P) + mid, y, c) and all(lay_settle.deep(P, R)[0] < .04 for R, ry in self.rugs() if abs(ry - y) < .2 and math.hypot(*(np.mean(R, 0) - c)) < 7):
                q['scale'] = q['scale'] * k; self._rugs.append((lay_settle.corners(q, size_, .97), y)); return
        self.drop(q, 'no room for a rug')

    def rugs(self):
        if not hasattr(self, '_rugs'):
            self._rugs = []
        return self._rugs

    def lean(self, q, S):
        """Against the wall behind it, all of it; not across a window or a corner."""
        n = rot(q['turn']) @ np.array([0, 0, 1.0]); u = rot(q['turn']) @ np.array([1.0, 0, 0]); p = q['pos']; h = S.cast(p + n * .45, -n, 1.6)
        if h is None or h[1] @ n < .85:
            self.drop(q, 'no wall'); return
        self.face(q, math.degrees(math.atan2(h[1][0], h[1][2]))); n = rot(q['turn']) @ np.array([0, 0, 1.0]); u = rot(q['turn']) @ np.array([1.0, 0, 0]); a, b = (np.array(v) * q['scale'] for v in size(q['model']))
        for dx, dy in ((0, 0), (.25, 0), (-.25, 0), (.5, 0), (-.5, 0), (0, .25), (0, -.25), (.75, 0), (-.75, 0), (0, .5), (1.0, 0), (-1.0, 0)):
            o = p + u * dx + np.array([0, dy, 0]); D = []
            for x in (a[0] * .9, 0, b[0] * .9):
                for y in (a[1] * .9, b[1] * .9):
                    k = S.cast(o + u * x + np.array([0, y, 0]) + n * .45, -n, 1.6); D.append(9.0 if k is None else k[0] - .45)
            if max(D) - min(D) < .06 and max(D) < 1.2 and not any(math.hypot(*(o - w)[[0, 2]]) < (b[0] - a[0]) * .5 + r - .04 and o[1] + a[1] < y1 and o[1] + b[1] > y0 for w, r, y0, y1 in self.walls()):
                self.move(q, o - p - n * min(D)); self._walls.append((q['pos'].copy(), (b[0] - a[0]) * .5, q['pos'][1] + a[1], q['pos'][1] + b[1])); return
        self.drop(q, 'no bare wall')

    def walls(self):
        if not hasattr(self, '_walls'):
            self._walls = []
        return self._walls

    def hang(self, q, S):
        """From the ceiling over it: straight, or by a chain if that's a long way up; never so low that you'd walk into it."""
        x, y, z = q['pos']; h = S.cast((x, y - .8, z), (0, 1, 0), 18.0); a, b = size(q['model']); s = float(q['scale'][1]); up = b[1] * s if b[1] > .05 else 0.0; tall = up - a[1] * s          # (up: a chandelier's middle is its origin, not its ring)
        if h is None:
            self.drop(q, 'no ceiling'); return
        top = y - .8 + h[0]; f = S.cast((x, top - .25, z), (0, -1, 0), 30.0); floor = -99.0 if f is None else top - .25 - f[0]; low = floor + (2.35 if q['kind'] == 'hang' else 2.2); want = min(y + up, top); links = []; room = top - want
        for n, L in ((2, 4.0), (1, 2.0), (0, 1.0)):
            while room >= L - .25 and top - sum(links_[1] for links_ in links) - L - tall >= low:
                links.append((n, L)); room -= L
        end = top - sum(L for _, L in links)
        if end - tall < low - .02:
            self.drop(q, 'too low to hang'); return
        self.move(q, (0, end - up - y, 0)); u = top
        for n, L in links:                                      # (each length's plate goes over the hook of the one above)
            Lay.put(self, 'Hall/HangChain%d' % n, (0, 0, 0)); c = self.items[-1]; c.update(pos=np.array([x, u, z]), turn=(0, 0, 0), group=q['group'], hall=True, kind='chain', fix='chain', settled=True, marks=[], on=[]); q['on'].append(c); u -= L


BUILT = tuple(n for n in SKIN if n not in ('CanalWater', 'GrottoWater', 'Spill', 'Bough', 'Limbs', 'LanternString', 'Festoon', 'SkyBridge')) + ('SkyBridge', 'TreeStair', 'GrottoStair')
OPEN = ('WindowSeat', 'FireRing', 'RoseGate', 'SwingTree', 'WandFan', 'Gazebo', 'Booth', 'Nook', 'Proscenium', 'KettleHearth', 'TapBar', 'Bandstand', 'SwingFrame', 'RoseArch', 'WallNiche', 'FirePit', 'LogRing', 'HotSpring', 'SpringWater', 'CarouselBase', 'KeepFoot', 'Swag', 'Curtain', 'Poster', 'Festoon', 'BannerPicture', 'BannerPole', 'Sconce', 'NameBoard', 'MirrorBig', 'WandRack', 'TapSign', 'KeyRack', 'Laundry', 'Icicles', 'Picnic', 'PaperBoat', 'Koi', 'Lilies', 'Pennant', 'Hammock', 'Chandelier', 'StarCrystal', 'ScreenFrame', 'SchoolHeart', 'DartBoard', 'Portrait', 'TeaHouse', 'IglooBear', 'ToastFire', 'RideCarpet', 'WaterLily', 'DartOwl', 'PlayBill')          # (you go into these, or under them)
