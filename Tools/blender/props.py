"""The world's things: everything that stands, hangs or lies about, each a small model of its own.

    @prop('Street', 64)                  -> Models/Street/Barrel.fbx, painted at 64 x 64 texels
    def Barrel(s): ...
    @prop('Street', 64, n=3)             -> Bush0, Bush1, Bush2 (i = 0, 1, 2)
    def Bush(s, i): ...

A family's pictures share a page or two (Street1.png, ...), so whatever stands together is drawn together. Paints given a slot are
coloured by the game ("Page__Slot" materials; white here). Modelled the way the game faces them, feet on the ground (y 0) unless
they hang. The designs are in props_*.py, one file a part of the world.
"""
import importlib

REGISTRY = {}           # family -> [(name, make, texels, options)]
PARTS = ['props_green', 'props_street', 'props_town', 'props_land', 'props_castle', 'props_fx', 'props_rooms', 'props_sights', 'props_starfall', 'props_starfall2', 'props_starfall3', 'props_starfall4', 'props_starfall5', 'props_stairs', 'props_dorm', 'props_dorm_seats', 'props_dorm_hearths', 'props_dorm_board', 'props_dorm_lives', 'props_room_seats', 'props_caulk', 'props_archrock', 'props_archrock2', 'props_archrock3', 'props_archrock4', 'props_archrock5', 'props_archrock6', 'props_archrock7', 'props_bigdig', 'props_bigdig2', 'props_bigdig3', 'props_bigdig4', 'props_bigdig5', 'props_bigdig6', 'props_bigdig7', 'props_chasm', 'props_keep', 'props_pit', 'props_pit2', 'props_pit3', 'props_fort', 'props_fort2', 'props_fort3', 'props_siphon', 'props_siphon2', 'props_casino', 'props_casino2', 'props_casino3', 'props_casino4', 'props_quest', 'props_way', 'props_spire', 'props_spire2', 'props_dream', 'props_place', 'props_crag', 'props_wyrm', 'props_ways', 'hall_inn', 'hall_commons', 'hall_grotto', 'hall_mirrors', 'hall_stars', 'hall_tree', 'hall_theatre', 'hall_games', 'hall_life', 'hall_cafe', 'hall_music', 'hall_books', 'hall_market', 'hall_elements', 'hall_spirits', 'hall_upper', 'hall_suites', 'hall_out', 'hall_house', 'hall_house2', 'hall_house3', 'hall_school', 'hall_garden', 'hall_garden2', 'hall_garden3', 'hall_grounds', 'hall_yard', 'hall_house4', 'hall_carts', 'hall_suites2', 'hall_signs', 'hall_odds', 'hall_odds2', 'hall_odds3', 'hall_rows', 'hall_rows2', 'hall_rows3', 'hall_screens', 'hall_ones', 'hall_ones2', 'hall_ones3', 'hall_ones4', 'hall_isles', 'hall_wardens', 'hall_stairs', 'props_broad']


def prop(family, texels=64, n=0, **options):
    def register(fn):
        for i in range(max(1, n)):
            name = fn.__name__ + (str(i) if n else ''); own = {k: v.get(i, v.get(None)) if isinstance(v, dict) else v for k, v in options.items()}          # (an option given as {i: ...} is each one's own, None: the rest's)
            make = (lambda s, i=i: fn(s, i)) if n else fn; make.draws = fn; REGISTRY.setdefault(family, []).append((name, make, texels, own))
        return fn
    return register


def load():
    for p in PARTS:
        importlib.import_module(p)
    return REGISTRY
