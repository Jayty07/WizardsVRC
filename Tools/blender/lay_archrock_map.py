"""World 2's hub as the game's map book, its orbs and its guide know it: 25 x 42 cells of 6 m and their heights (a level is 2.5 m: the bed 0, the banks 2, the
ledge 5, the roost 8), drawn from the layout itself. Where one street lies over another the map has the one with the sky over it. Exact places come from the layout's
marks; here they're only in the right cell. build.py hubs writes it to Editor/WorldData/WorldDefaults.ArchrockMap.cs."""
import math

import numpy as np

from props_archrock import BANK, GATES, LEDGE, NOON, RING, ROOMS, ROOST

W, H, C, STEP = 25, 42, 6.0, 2.5
FILE = 'WorldDefaults.ArchrockMap.cs'
NPC = dict(A='A', E='E', D='D', H='H', Q='Q', G='G')
POINT = dict(TownPump='P', ArchrockArrival='w', ArchrockCrates='K')
GATE = dict(TumbleweedRow='R', CoyoteGulch='N', CopperbottomMine='M', IronLineRailyard='C', ThunderMesa='Y', LonesomeBend='O')
SHOP = dict(Store='m', Saddler='o', Wand='n', Assay='j')
LIFTS = {(-1, 1): (-26.2, 22.4), (-1, 2): (-25.2, 40.8), (1, 1): (-33.2, 22.4), (1, 2): (-33.2, 40.8)}          # the stairwells' middles, by side and storey


def where(x, y):
    return (x + .5 - W / 2) * C, (H / 2 - y - .5) * C


def cell(p):
    return int(math.floor(p[0] / C + W / 2)), int(math.floor(H / 2 - p[-1] / C))


def town_map(L):
    G, V = [['#'] * W for _ in range(H)], [[2] * W for _ in range(H)]
    for y in range(H):
        for x in range(W):
            X, Z = where(x, y); a, q = abs(X), 1 if X > 0 else -1; c, h = '#', 8
            if a < 15 and -81 < Z < 62:         # the bed, and the steamer lying in it
                c, h = ',', 0
                if a < 7 and -40 < Z < 28:
                    c, h = ('.', 1) if X < 0 and Z < -4 else ('L', 1)
            elif a < 27 and -81 < Z < 66:       # the banks; the shops look out on the west one
                c, h = '.', 2
                if a > 21:
                    for n, ch in SHOP.items():
                        s, st, z0, z1, d = ROOMS[n]
                        if s == q and z0 < Z < z1:
                            c = ch
            elif a < 27 and -104 < Z < -81:     # where you arrive
                c, h = '.', 5
            elif a < 33 and -90 < Z < 66 or a < 39 and -62 < Z < 44:
                c, h = ('.', 5) if a < 33 and not (q > 0 and Z > 46) else ('#', 8) if a > 33 else ('.', 8)
            elif a < 45 and (-100 < Z < -8 or 20 < Z < 66):
                c, h = ('.' if Z > -62 else ',', 8)
            if a < 45 and 66 < Z < 104 and (a / 35) ** 2.6 + ((Z - 68) / 44) ** 2.6 < 1.0:          # the picture house
                c, h = ',', 2 if math.hypot(X, Z - 105) > 42 else 1 if math.hypot(X, Z - 105) > 26 else 0
            if a > 33 and a < 39 and -62 < Z < 44:
                c, h = '=', 5
            G[y][x], V[y][x] = c, h

    def at(X, Z, c, h):
        x, y = cell((X, Z)); G[y][x], V[y][x] = c, h
    for q in (-1, 1):                           # the ways between the storeys
        at(q * 18, -84 + 1, '.', 4); at(q * 12, -84 + 1, '.', 5); at(q * 24, -84 + 1, '.', 3)          # down from the ledge
        for z in (-26.2 if q < 0 else -33.2, 22.4):          # the first storey's stairs, in under the high street
            at(q * 24, z, '.', 3); at(q * 30, z, '.', 5)
        for z in ((-25.2 if q < 0 else -33.2), 40.8):        # the second's
            at(q * 36, z, '.', 7); at(q * 30, z, '.', 5)
    for x, z in ((-12, -47), (12, -42), (-12, 33), (12, 32)):          # steps up from the bed
        at(x, z, '.', 0)
    [at(x, z, '.', 0) for x, z in ((0, -51), (0, -45), (-6, -45))]
    at(0, 57, '.', 0); at(0, 63, '.', 1)
    taken = set('AEDHQGPwKRNMCYOSBTU1a+*mnoj')

    def put(ch, p, h=None):
        x, y = cell(p)
        if G[y][x] in taken and G[y][x] != ch:
            for d in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                if G[y + d[1]][x + d[0]] in '.,' and abs(V[y + d[1]][x + d[0]] - V[y][x]) <= 1:
                    x, y = x + d[0], y + d[1]; break
        G[y][x] = ch
        if h is not None:
            V[y][x] = h
    for dx in (-6, 0, 6):                       # where people fight
        for dz in (-6, 0, 6):
            at(dx, NOON + dz, 'U', 0); at(dx, RING + dz, 'a' if dx or dz else '1', 0)
    for n, p, b in GATES:
        dx, dz = math.sin(math.radians(b)), math.cos(math.radians(b)); X, Z = p[0] - dx * 1.5, p[2] + dz * 2; put(GATE[n], (X, Z), dict([(BANK, 2), (LEDGE, 5), (ROOST, 8)])[p[1]])
    M = [q for q in L.items if q['k'] == 'k']
    for q in M:
        k, p, kw = q['kind'], q['pos'], q['kw']
        if k == 'npc':                          # somebody indoors is found from the street outside
            X, h = {'H': (30, 5), 'G': (-30, 5), 'Q': (-6, 1)}.get(kw['key'], (p[0], None)); put(NPC[kw['key']], (X, p[2] if kw['key'] != 'Q' else -6), h)
        elif k in ('point', 'explore') and kw.get('key') in POINT:
            put(POINT[kw['key']], p)
        elif k == 'spawn':
            put('S', p)
        elif k == 'bounty':
            put('B', p)
        elif k == 'orb':
            put('*' if kw['mana'] else '+', p)
    at(36, -3, 'T', 5)
    return [''.join(r) for r in G], [''.join(str(min(9, v)) for v in r) for r in V]


def check(G, V):
    """Is everybody and everything reachable on foot (stairs climb two levels at most)?"""
    solid = set('#=^~LTUmnoj'); S = next((x, y) for y in range(H) for x in range(W) if G[y][x] == 'S'); seen, todo = {S}, [S]
    while todo:
        x, y = todo.pop()
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            a, b = x + dx, y + dy
            if 0 <= a < W and 0 <= b < H and (a, b) not in seen and G[b][a] not in solid:
                d = abs(int(V[b][a]) - int(V[y][x]))
                if d == 0 or d <= 2 and G[b][a] != ',' and G[y][x] != ',':
                    seen.add((a, b)); todo.append((a, b))
    return sorted({G[y][x] for y in range(H) for x in range(W) if G[y][x] not in solid and G[y][x] not in '.,' and (x, y) not in seen}), sorted(set('AEDHQGPwKRNMCYOSBTU1a+*mnojL') - {c for r in G for c in r})


def write(L, path):
    G, V = town_map(L); lost, missing = check(G, V); q = lambda R: ' +\n'.join('            "%s\\n"' % r for r in R)
    with open(path, 'w', newline='\n') as f:
        f.write('namespace WizardsVRC.EditorTools.WorldData\n{\n    /// <summary>World 2\'s hub as a map, drawn from its layout by Tools/blender/lay_archrock_map.py (build.py hubs): don\'t edit it here.</summary>\n    public static partial class WorldDefaults\n    {\n        public const string ArchrockMapV41 =\n%s;\n\n        public const string ArchrockHeightsV41 =\n%s;\n    }\n}\n' % (q(G), q(V)))
    return lost, missing


if __name__ == '__main__':
    import lay_archrock
    G, V = town_map(lay_archrock.layout()); print('\n'.join(a + '   ' + b for a, b in zip(G, V))); print(check(G, V))
