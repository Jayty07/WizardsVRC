"""World 3's hub as the game's map book, its orbs and its guide know it: 45 x 39 cells of 6 m, and their heights (a level is 6 m: the square 0, the shore e = -5,
the airship's dock 7), drawn from the layout itself. A town of cogs hung one over another can't all be on a map: it has the ones you come through, and leaves
out the glasshouse, the clock room and the crown. The mountain round it is drawn low, lowest in front, so you can see in. Its tunnels run out to the map's
edge, where the boroughs' own begin (WizardsVRCSceneBuilder.OpenWorld.cs places them by these cells: a gate's cell and the three before it stay in line).
Exact places come from the layout's marks; here they're only in the right cell. build.py hubs writes it to Editor/WorldData/WorldDefaults.BigdigMap.cs."""
import math

import numpy as np

from props_bigdig import COGS, GATES, HOTEL, pt
from rooms_bigdig import SHOPS

W, H, C, STEP = 45, 39, 6.0, 6.0
FILE = 'WorldDefaults.BigdigMap.cs'
NPC = dict(A='A', E='E', D='D', Q='Q', G='G', B='B')
POINT = dict(DeepBell='W', BigdigArrival='w', BigdigBarrels='K', SquareNeon='X', LodeSpout='P')
GATE = dict(HighrollerHeights='O', GlimmerMile='C', SprocketRow='R', FusewickCanals='M', DeepSeams='Y', Rustworks='N')
SHOP = dict(Outfitters='o', Wands='n', Glitter='j', Potions='m')
TAKEN = set('AEDQGBWwKXPONRMCYSLU1a+*onjm')
SOLID = set('#=^~LUonjm')


def where(x, y):
    return (x + .5 - W / 2) * C, (H / 2 - y - .5) * C


def cell(p):
    return int(math.floor(p[0] / C + W / 2)), int(math.floor(H / 2 - p[-1] / C))


def letter(v):
    return str(v) if v >= 0 else 'abcde'[-v - 1]


def town_map(L):
    G, V = [['#'] * W for _ in range(H)], [[0] * W for _ in range(H)]
    for y in range(H):                          # the mountain, cut away in front; the gold at the bottom of the shaft
        for x in range(W):
            X, Z = where(x, y); r = math.hypot(X, Z); V[y][x] = max(-5, min(0, round(-(r - 86) / 16) - (2 if X - Z > 20 else 0)))
            if r < 62:
                G[y][x], V[y][x] = '~', -5

    def disc(name, level, r=None, ch='.', at=None):
        a = at or COGS[name]; q = r or COGS[name][3]
        for y in range(H):
            for x in range(W):
                X, Z = where(x, y)
                if math.hypot(X - a[0], Z - a[1]) < q - .5:
                    G[y][x], V[y][x] = ch, level
    for y in range(H):                          # the terrace the springs are on
        for x in range(W):
            X, Z = where(x, y); r = math.hypot(X, Z); b = math.degrees(math.atan2(X, Z)) % 360
            if 40 < r < 63 and 205 < b < 260:
                G[y][x], V[y][x] = ',', -5
    disc('Quay', -3); disc('Forge', -2); disc('Pit', -1); disc('Works', 0); disc('Hotel', 2); disc('Neon', 3); disc('Yard', 0, 10.6); disc('Square', 0); disc('Arrive', 1)

    def way(cells, a, b, ch='.', over=True):
        """A way from cell to cell (a step at a time, along then up or down), its levels running from a to b."""
        P = [cells[0]]
        for x1, y1 in cells[1:]:
            while P[-1] != (x1, y1):
                x, y = P[-1]; dx, dy = x1 - x, y1 - y; P.append((x + (dx > 0) - (dx < 0), y) if abs(dx) >= abs(dy) and dx else (x, y + (dy > 0) - (dy < 0)))
        for k, (x, y) in enumerate(P):
            if over or G[y][x] in '#~,':
                G[y][x], V[y][x] = ch, round(a + (b - a) * k / max(1, len(P) - 1))
    # from cog to cog
    way([(14, 17), (14, 15)], 1, 2); way([(19, 14), (24, 14), (25, 15)], 2, 3); way([(26, 19), (28, 19)], 0, 0); way([(23, 24), (24, 25)], 0, -1); way([(23, 26), (22, 26)], -1, -2); way([(16, 21), (16, 22)], 1, 0)
    way([(17, 27), (14, 27)], -2, -5); way([(14, 18), (13, 18), (13, 17)], 1, -3)
    disc('Dock', 7, at=(6, 45, 0, 9.5, 0), r=9.0); way([(23, 14), (23, 12)], 3, 7)
    # out to the boroughs
    way([(25, 11), (25, 1)], 7, 7); way([(30, 13), (31, 13), (40, 4), (43, 4)], 3, 3); way([(32, 20), (33, 22), (43, 22)], 0, 0); way([(13, 17), (12, 17), (4, 9), (4, 8), (1, 8)], -3, -3); way([(13, 26), (5, 35), (1, 35)], -5, -5); way([(18, 29), (18, 32), (22, 33), (22, 37)], -2, -2)
    # what stands on them
    for n, ch in SHOP.items():
        p = pt(SHOPS[n], 21.0); x, y = cell(p); x, y = x - (p[0] < 0), y - (p[2] > 0) * 1
        for a in (0, 1):
            for b in (0, 1):
                G[y + b][x + a], V[y + b][x + a] = ch, 0
    x, z, *_ = COGS['Hotel']; X, Y = cell((x, z))
    for a in range(-2, 3):
        for b in range(-2, 3):
            if abs(a) + abs(b) < 4:
                G[Y + b][X + a] = 'L'
    X, Y = cell((COGS['Pit'][0], COGS['Pit'][1])); [G[Y + b].__setitem__(X + a, 'U') for a in (-1, 0, 1) for b in (-1, 0, 1)]
    X, Y = cell((COGS['Yard'][0], COGS['Yard'][1])); [G[Y + b].__setitem__(X + a, 'a' if a or b else '1') for a in (-1, 0, 1) for b in (-1, 0, 1)]
    for n, b, y in GATES:
        x, y = dict(O=(25, 1), C=(43, 4), R=(43, 22), M=(1, 8), Y=(1, 35), N=(22, 37))[GATE[n]]; G[y][x] = GATE[n]

    def put(ch, p):
        x, y = cell(p)
        if G[y][x] != ch and G[y][x] not in '.,':
            for d in sorted(((a, b) for a in range(-3, 4) for b in range(-3, 4)), key=lambda q: (q[0] ** 2 + q[1] ** 2, q)):
                a, b = x + d[0], y + d[1]
                if 0 <= a < W and 0 <= b < H and G[b][a] == '.' and abs(V[b][a] - p[1] / STEP) < 1.1:
                    x, y = a, b; break
            else:
                return
        G[y][x] = ch
    for q in L.items:
        if q['k'] != 'k':
            continue
        k, p, kw = q['kind'], q['pos'], q['kw']
        if k == 'npc':                          # (whoever's indoors is found from the street outside)
            put(NPC[kw['key']], p if kw['key'] != 'Q' else tuple(np.array([COGS['Hotel'][0], 0, COGS['Hotel'][1]]) + pt(135, HOTEL['R'] + 3.0)))
        elif k in ('point', 'explore') and kw.get('key') in POINT:
            put(POINT[kw['key']], p)
        elif k == 'spawn':
            put('S', p)
        elif k == 'orb' and p[1] < 30:
            put('*' if kw['mana'] else '+', p)
    # whatever's left that there's no way to from here (the quay's other half, under the trams) isn't a street on this map
    seen = reach(G, [[letter(v) for v in r] for r in V])
    for y in range(H):
        for x in range(W):
            if G[y][x] == '.' and (x, y) not in seen:
                G[y][x] = ','
    return [''.join(r) for r in G], [''.join(letter(v) for v in r) for r in V]


def reach(G, V):
    """Every cell you can walk to from where you arrive (stairs climb two levels at most)."""
    lv = lambda c: int(c) if c.isdigit() else -('abcde'.index(c) + 1); S = next((x, y) for y in range(H) for x in range(W) if G[y][x] == 'S'); seen, todo = {S}, [S]
    while todo:
        x, y = todo.pop()
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            a, b = x + dx, y + dy
            if 0 <= a < W and 0 <= b < H and (a, b) not in seen and G[b][a] not in SOLID:
                d = abs(lv(V[b][a]) - lv(V[y][x]))
                if d == 0 or d <= 2 and G[b][a] != ',' and G[y][x] != ',':
                    seen.add((a, b)); todo.append((a, b))
    return seen


def check(G, V):
    """Is everybody and everything reachable on foot?"""
    seen = reach(G, V)
    return sorted({G[y][x] for y in range(H) for x in range(W) if G[y][x] not in SOLID and G[y][x] not in '.,' and (x, y) not in seen}), sorted(TAKEN - {c for r in G for c in r})


def write(L, path):
    G, V = town_map(L); lost, missing = check(G, V); q = lambda R: ' +\n'.join('            "%s\\n"' % r for r in R)
    with open(path, 'w', newline='\n') as f:
        f.write('namespace WizardsVRC.EditorTools.WorldData\n{\n    /// <summary>World 3\'s hub as a map, drawn from its layout by Tools/blender/lay_bigdig_map.py (build.py hubs): don\'t edit it here.</summary>\n    public static partial class WorldDefaults\n    {\n        public const string BigdigMapV43 =\n%s;\n\n        public const string BigdigHeightsV43 =\n%s;\n    }\n}\n' % (q(G), q(V)))
    return lost, missing


if __name__ == '__main__':
    import lay_bigdig
    G, V = town_map(lay_bigdig.layout()); print('\n'.join(a + '   ' + b for a, b in zip(G, V))); print(check(G, V))
