"""A hub laid out: which model stands where, what it's coloured, what you bump into, where the lights are, and marks for the game to hang its own
workings on (a seat, a mirror, a door, a professor...). Each hub has a script of its own (lay_starfall.py, lay_archrock.py, lay_bigdig.py) and,
in the game, a builder of its own; this is only the paper they share.

    python3 build.py hubs [Starfall ...]     -> Assets/WizardsVRC/WorldData/Hubs/<Hub>.txt, and Art/Blender/Hub_<Hub>.blend with the whole place put together

One thing a line, fields split by '|', places in metres, turns in degrees as Unity has them (x, y, z):
    t|name|picture|colour|metres a tile (0 = by the model's own UVs)|glow              a tiling material
    d|slot|value                                                                       what a slot wears unless a model says otherwise (@slot: a tiled part)
    s|key|value                                                                        the hub's light (its sun, its sky...)
    g|name                                                                             what follows belongs to this group
    m|Family/Model|place|turn|scale|flags|name|slot=value;...                          flags: c = solid (its own shape), x = solid only, not seen, b0.9 = a box round it, l = loose (it moves)
    b|place|turn|size|name                                                             something solid you can't see
    p|place|colour|reach|strength                                                      a lamp's light
    k|kind|place|turn|key=value;...                                                    a mark for the hub's builder
    i|wide|high|name, a|page|x|y|wide|high, u|family                                   the picture everything painted shares, where each page is on it (build.py: world_atlas), families used without being laid
    q|metres a square|metres a step, r|row, h|heights                                  a street's map for the arrows and the book, north at the top (ways.py: raster)
    o|kind|...                                                                         and what's drawn on that map (ways.py: chart)
A slot's value: #rrggbb or #rrggbb*glow for a painted part, a tiling material's name for a tiled one."""
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', 'Assets', 'WizardsVRC', 'WorldData', 'Hubs')
STREETS = os.path.join(HERE, '..', '..', 'Assets', 'WizardsVRC', 'WorldData', 'Streets')


def num(x):
    s = '%.3f' % float(x); s = s.rstrip('0').rstrip('.'); return '0' if s in ('-0', '') else s


def trio(v):
    return ','.join(num(x) for x in v)


def mul(a, b):
    """Unity's a * b for two turns given as Euler degrees, as a matrix."""
    return rot(a) @ rot(b)


def rot(e):
    x, y, z = (math.radians(q) for q in e); cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    return np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @ np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]) @ np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])


def angles(m):
    """Euler degrees (x, y, z) of a turn, Unity's order."""
    x = math.asin(max(-1, min(1, -m[1, 2])))
    if abs(m[1, 2]) < .99999:
        return math.degrees(x), math.degrees(math.atan2(m[0, 2], m[2, 2])), math.degrees(math.atan2(m[1, 0], m[1, 1]))
    return math.degrees(x), math.degrees(math.atan2(-m[2, 0], m[0, 0])), 0.0


class Lay:
    def __init__(self, name, script=None):
        self.script = script or 'lay_%s.py' % name.lower(); self.name, self.items, self.tiles, self.look, self._at, self.said = name, [], {}, {}, [(np.eye(3), np.zeros(3))], {}
        self.group = 'Hub'

    # ---- the materials
    def tile(self, name, picture, colour, metres, glow=0):
        self.tiles[name] = (picture, colour, metres, glow)

    def wear(self, **slots):
        """What slots wear by default: a colour is for a model's painted parts of that name, a material's name for its tiled ones ("@")."""
        self.look.update({(k if v[0] == '#' else '@' + k): v for k, v in slots.items()})

    def say(self, key, value):
        """Something the whole hub goes by: its sun ('sun' = bearing, height; 'sunlight' = colour*strength), its 'sky', 'horizon' and 'ground' light..."""
        self.said[key] = value

    # ---- where 'here' is
    def at(self, pos=(0, 0, 0), yaw=0, turn=None):
        lay = self

        class Here:
            def __enter__(self):
                m, o = lay._at[-1]; lay._at.append((m @ rot(turn or (0, yaw, 0)), o + m @ np.array(pos, float))); return lay

            def __exit__(self, *a):
                lay._at.pop()
        return Here()

    def world(self, p):
        m, o = self._at[-1]; return o + m @ np.array(p, float)

    def turned(self, yaw, turn=None):
        m, _ = self._at[-1]; return angles(m @ rot(turn or (0, yaw, 0)))

    # ---- things
    def put(self, model, pos=(0, 0, 0), yaw=0, scale=1.0, turn=None, solid=None, loose=False, name='', **slots):
        """solid: True = its own shape; a number = a box round it, that fat; 'only' = its shape, unseen."""
        slots = {('Fabric' if k == 'Cloth' and str(v)[0] == '#' else k): v for k, v in slots.items()}         # (a colour is for the painted cloth, a name for the tiled)
        flags = 'c' if solid is True else 'x' if solid == 'only' else 'b%s' % num(solid) if solid else ''
        self.items.append(dict(k='m', model=model, pos=self.world(pos), turn=self.turned(yaw, turn), scale=np.broadcast_to(np.array(scale, float), 3).copy(), flags=flags + ('l' if loose else ''), name=name, slots=slots, group=self.group))

    def box(self, pos, size, yaw=0, turn=None, name=''):
        self.items.append(dict(k='b', pos=self.world(pos), turn=self.turned(yaw, turn), size=size, name=name, group=self.group))

    def lamp(self, pos, colour='#ffc070', reach=9, strength=1.2):
        self.items.append(dict(k='p', pos=self.world(pos), colour=colour, reach=reach, strength=strength, group=self.group))

    def mark(self, kind, pos=(0, 0, 0), yaw=0, turn=None, **kw):
        self.items.append(dict(k='k', kind=kind, pos=self.world(pos), turn=self.turned(yaw, turn), kw=kw, group=self.group))

    # ---- to paper
    def lines(self):
        out = ['# %s, laid out by Tools/blender/%s. Don\'t edit here: change the script and build it again (build.py %s %s).' % (self.name, self.script, 'streets' if self.script.startswith('way_') else 'hubs', self.name)]
        out += ['t|%s|%s|%s|%s|%s' % (n, p, c, num(m), num(g)) for n, (p, c, m, g) in self.tiles.items()] + ['d|%s|%s' % kv for kv in self.look.items()] + ['s|%s|%s' % kv for kv in self.said.items()]; last = None; val = lambda v: v if isinstance(v, str) else num(v)
        for i in sorted(range(len(self.items)), key=lambda i: (self.items[i]['group'], i)):
            q = self.items[i]
            if q['group'] != last:
                last = q['group']; out.append('g|' + last)
            if q['k'] == 'm':
                out.append('m|%s|%s|%s|%s|%s|%s|%s' % (q['model'], trio(q['pos']), trio(q['turn']), trio(q['scale']), q['flags'], q['name'], ';'.join('%s=%s' % (a, val(b)) for a, b in q['slots'].items())))
            elif q['k'] == 'b':
                out.append('b|%s|%s|%s|%s' % (trio(q['pos']), trio(q['turn']), trio(q['size']), q['name']))
            elif q['k'] == 'p':
                out.append('p|%s|%s|%s|%s' % (trio(q['pos']), q['colour'], num(q['reach']), num(q['strength'])))
            else:
                out.append('k|%s|%s|%s|%s' % (q['kind'], trio(q['pos']), trio(q['turn']), ';'.join('%s=%s' % (a, val(b).replace('\n', '\\n')) for a, b in q['kw'].items())))
        return out

    def save(self, folder=OUT):
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, self.name + '.txt'), 'w', newline='\n') as f:
            f.write('\n'.join(self.lines()) + '\n')
