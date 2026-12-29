"""What the hubs' broad sides wear.

A model has a picture of its own, and it's a small one. That does for a chair. Wrapped round a house front, a roof, a cog the size of a street or
a stair up a tree it's stretched till each texel is as big as a brick. So whatever's broad wears one of its hub's repeating pictures instead (a
slot with an "@" before its name): beams, boards, plaster, riveted plate, gilding, leaded panes. Things whose colour is their own (a shop's
paint, a tent's cloth) get a picture in that colour: dress(), when the hub's laid out, has one made for every colour there is.

What turns or swings can't wear a repeating picture (the game draws it another way), so that gets a bigger picture of its own."""
import importlib

import numpy as np

import props
from psxkit.paint import C

# what each slot looks like, unless a hub has said otherwise: picture, colour, metres, how much it glows
LOOKS = {
    'Dark': ('Street/Timber', '#b48058', 1.6), 'Plank': ('Hub/Decking', '#d8a884', 3.0), 'Walnut': ('Street/Timber', '#9a6a54', 1.6), 'Pole': ('Street/Timber', '#d09870', 1.6), 'Strake': ('Hub/Hull', '#c08e5c', 2.4), 'Strake2': ('Hub/Hull', '#966a42', 2.4),
    'Plaster': ('Rooms/LimeWash', '#ffffff', 3.4), 'Stalk': ('Rooms/CapSkin', '#fff4e2', 4.2), 'Trim': ('Hub/Marble', '#fbe6cc', 2.8), 'Roof2': ('Hub/FishScale', '#e0608e', 3.4), 'Pane': ('Rooms/PaneGlass', '#ffffff', 3.2, 1.0), 'DayPane': ('Rooms/DayGlass', '#ffffff', 3.2, 1.0),
    'Brass': ('Rooms/BrassWork', '#f0b850', 2.6), 'Gilt': ('Rooms/BrassWork', '#ffdc6a', 2.0, .10), 'CopperPlate': ('Rooms/BrassWork', '#e0825a', 2.6), 'Verdigris': ('Rooms/BrassWork', '#66b09c', 2.6), 'Steel': ('Rooms/IronWork', '#a4acbe', 3.2), 'Iron': ('Rooms/IronWork', '#746e84', 3.2),
    'Rust': ('Rooms/IronWork', '#b06a4e', 3.2), 'CreamTin': ('Rooms/EnamelWork', '#f6e6c4', 2.8), 'TinPlate': ('Street/Corrugated', '#e8e0dc', 2.4), 'Canvas0': ('Street/Cloth', '#ffffff', 2.0), 'Coal': ('Terrain/MineRock', '#8a8490', 2.4)}
LOOKS.update(Gold=LOOKS['Gilt'], Wall=('Hub/CastleStone', '#ffffff', 3.6), Stone=('Hub/CastleStone', '#e0cde2', 3.2), Roof=('Hub/FishScale', '#8a5cf0', 3.4), Hedge=('Street/Hedge', '#4fa04a', 1.8))
# paint -> its slot; or, when its colour's the piece's own: (slot, which of the piece's colours, the picture, metres)
WEARS = {
    'Starfall': dict(dark='Dark', darkt='Dark', darky='Dark', plank='Plank', wood='Plank', strake='Strake', strake2='Strake2', plaster='Plaster', stalk='Stalk', trim2='Trim', gold='Gold', glass='Pane', lampg='Pane', daylight='DayPane',
                     wall='Wall', roof='Roof', roof2='Roof2', stoneb='Stone', pine='Hedge', pine2='Hedge', leaf='Leaf', capp=('CapSkin', 'Paint', 'Rooms/CapSkin', 4.2), paint=('Painted', 'Paint', 'Rooms/PaintTimber', 2.2)),
    'Bigdig': dict(brass='Brass', gold='Gilt', steel='Steel', iron='Iron', rust='Rust', copper='CopperPlate', verdi='Verdigris', cream='CreamTin', plank='Plank', walnut='Walnut', walnuty='Walnut', glass='Pane', stalk='Stalk',
                   enam=('Enamel', 'Paint', 'Rooms/EnamelWork', 2.8), enam2=('Enamel2', 'Fabric', 'Rooms/EnamelWork', 2.8), cloth=('Canvas', 'Fabric', 'Street/Cloth', 2.0), cap=('CapSkin', 'Cap', 'Rooms/CapSkin', 3.0)),
    'Archrock': dict(pole='Pole', wood='Pole', plank='Plank', dark='Dark', gold='Gilt', iron='Iron', dkiron='Iron', steel='Steel', tin='TinPlate', glass='Pane', white='Canvas0', coal='Coal', page='Canvas0',
                     paint=('Painted', 'Paint', 'Rooms/PaintTimber', 2.4), pad=('Canvas', 'Paint', 'Street/Cloth', 1.8), cloth=('Canvas2', 'Fabric', 'Street/Cloth', 1.8))}

# in the castle, piece by piece; in the other two whatever is broad (its own picture has fewer than SHARP texels a metre)
CASTLE = {
    'DormHouse': 'darkt plaster stalk strake strake2 paint glass lampg', 'DormRoof': 'darkt plaster stalk strake strake2 capp paint lampg', 'DormBase': 'darkt',
    'Roof': 'dark glass', 'Back': 'glass', 'High': 'glass', 'Upper': 'glass dark darky', 'FrontHall': 'glass darky', 'FrontKeep': 'darky', 'Party': 'glass', 'Gatehouse': 'glass',
    'KeepTower': 'glass darkt gold', 'KeepCrown': 'gold dark lampg', 'TurretTop': 'dark', 'StairTower': 'dark gold trim2 stalk', 'CrowNest': 'dark',
    'TreeStair': 'plank', 'RootStair': 'plank', 'SkyBridge': 'plank wood darkt', 'GrandStair': 'trim2', 'HotSpring': 'trim2',
    'TapBar': 'dark darky wood', 'Proscenium': 'trim2 gold', 'ScreenFrame': 'gold', 'FloorTheatre': 'gold', 'Walls': 'gold daylight', 'Headland': 'wall roof roof2 stoneb plank pine pine2', 'Garden': 'leaf'}
SHARP = 9.0
# what turns, swings, drives or swims there (or is put there by the game itself), and how big a picture it gets
LOOSE = {'Bigdig': dict(CogRim=256, DrillBit=256, DrillRod=256, WallCog=128, RingTram=128, SkyTub=128, PaddleTub=128), 'Archrock': dict(GhostFall=128, OldCatfish=128, Engine=256, NoonPost=128, PaddleWheel=128, WagonBalloon=256)}

slot_of = lambda w: w if isinstance(w, str) else w[0]


def broad(s, table, texels):
    """The paints of a model that go round something too big for its own picture."""
    V = np.array(s.v, float); own, big = 0.0, {}
    for f, m in zip(s.f, s.fmat):
        if s.slots.get(m, '').startswith('@') or m not in s.paints:
            continue
        P = V[list(f)]; a = float(np.linalg.norm(np.cross(P[1:-1] - P[0], P[2:] - P[0]), axis=1).sum()) / 2; own += a
        if a > .5 and m in table:
            big[m] = big.get(m, 0.0) + a
    return [m for m, a in big.items() if a > 3.0] if own and (texels * texels * .74 / own) ** .5 < SHARP else []


def _dressed(fam, name, make, texels):
    table = WEARS[fam]; base = name.rstrip('0123456789'); which = CASTLE.get(base) if fam == 'Starfall' else ''
    if which is None or base in LOOSE.get(fam, {}) or getattr(make, 'broad', None) is not None:
        return make

    wears = []

    def made(s):
        make(s); wears.clear()
        if s.rest:                                      # (what has joints is drawn another way as well)
            return
        for p in (which.split() if which else broad(s, table, texels)):
            if p in s.paints:
                s.slots.pop(p, None); s.paint(p, 'tile', C(1, 1, 1), slot='@' + slot_of(table[p])); wears.append(p)
    made.__name__ = getattr(make, '__name__', name); made.__doc__ = make.__doc__; made.broad = wears; made.draws = getattr(make, 'draws', make)
    made.salt = str(getattr(make, 'salt', '')) + which + repr(sorted((k, slot_of(v)) for k, v in table.items())) + ('' if which else str(SHARP)); return made


for _part in props.PARTS:                           # (whoever asks for this first: everything has to be there to be dressed)
    if _part != 'props_broad':
        importlib.import_module(_part)
for _fam in WEARS:
    props.REGISTRY[_fam] = [(e[0], _dressed(_fam, e[0], e[1], e[2]), max(e[2], LOOSE.get(_fam, {}).get(e[0].rstrip('0123456789'), 0))) + tuple(e[3:]) for e in props.REGISTRY.get(_fam, [])]


def _slots(model, known={}):
    """The slots a model's broad sides wear: 'Bigdig/ShopWands' -> {'Enamel', 'Brass', ..}."""
    if model not in known:
        from psxkit.sculpt import Sculpt
        fam, name = model.split('/'); e = next((e for e in props.REGISTRY.get(fam, []) if e[0] == name), None); known[model] = set()
        if e and getattr(e[1], 'broad', None) is not None:
            s = Sculpt(name); s.hewn = 0.0; s.thrift = 0.0; e[1](s); known[model] = {slot_of(WEARS[fam][p]) for p in e[1].broad}
    return known[model]


def dress(L):
    """Gives what's broad in a hub or a street its pictures: the slots nobody has said anything of get their usual look, and a piece whose colour is its own gets a picture in that colour."""
    n = 0
    for q in L.items:
        if q['k'] != 'm':
            continue
        fam = q['model'].split('/')[0]
        for p in WEARS.get(fam, ()):
            w = WEARS[fam][p]; slot = slot_of(w)
            if slot in q['slots'] or slot not in _slots(q['model']):
                continue
            if isinstance(w, str):
                if '@' + slot not in L.look:
                    L.tile('Broad' + slot, *LOOKS[slot]); L.look['@' + slot] = 'Broad' + slot; n += 1
            else:
                c = str(q['slots'].get(w[1]) or L.look.get(w[1]) or '#d8d8d8').split('*')[0]; name = slot.rstrip('0123456789') + c[1:]
                if name not in L.tiles:
                    L.tile(name, w[2], c, w[3]); n += 1
                q['slots'][slot] = name
    return n
