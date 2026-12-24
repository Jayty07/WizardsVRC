"""World 1's hub as the game's map book and its quests know it: 72 x 72 cells of 4 m and their heights, drawn from the layout itself, so that the two
never disagree. build.py hubs writes them to Editor/WorldData/WorldDefaults.HubMap.cs. Where a person, a crate or a gate stands exactly comes from the
layout's marks; here they're only in the right cell."""
import math
import os

import numpy as np

import lay_starfall as ls
from props_starfall import avenue, ground, half, off, pt

N, C, STEP = 72, 4.0, 1.5
NPC = dict(Bramwell='A', Pell='E', Wren='J', Holloway='H', Mabel='@', Wick='u', Selwyn='x', Herald='<')
POINT = dict(SupplyCrate='k', SpellTome='t', Lens='l', CipherWheel='C', OldRoster='v', BazaarStall='s')
EXPLORE = dict(SchoolGreen='w', Bazaar='y', TrainingGrounds='z')
GATE = dict(SunpetalGardens='G', LanternRow='R', TidewatchDocks='$', KilnStreet='!', ThornhollowGrove='%', HollowKeep='?')
HALL = dict(Fire='F', Ice='I', Storm='W', Life='V', Death='D', Myth='M', Balance='B', Library='O', Observatory='T', Cafe='o', Inn='p')


def where(x, y):
    """A cell's middle in metres (row 0 is the north edge)."""
    return (x + .5 - N / 2) * C, (N / 2 - y - .5) * C


def cell(p):
    return int(math.floor(p[0] / C + N / 2)), int(math.floor(N / 2 - p[2] / C))


def town_map(L):
    G, H = [['#'] * N for _ in range(N)], [[4] * N for _ in range(N)]
    for y in range(N):
        for x in range(N):
            X, Z = where(x, y); r, b = math.hypot(X, Z), math.degrees(math.atan2(X, Z)) % 360; c, h = '#', 4; i = round(b / 15) % 24; o = (b - i * 15 + 180) % 360 - 180; lx, lz = r * math.sin(math.radians(o)), r * math.cos(math.radians(o)) - 90
            if r > 134.4:
                pass
            elif r > 117:
                c = '.' if 121 < r < 129 or min(off(b, g) for g in ls.GATES) * math.pi / 180 * r < 4.6 else ','
            elif r > 90:
                kind = ls.BAYS[i]; c = '.' if kind == 'Gate' and abs(lx) < 4.2 else HALL.get(kind, '#')
                if kind == 'Market' and abs(lx) < half(lz) - 2:
                    c = ('n' if lx > 4 else 'm' if lx < -4 else 'j' if lz > 13 else '#') if i == 10 else ('r' if lx > 1 else 'q')
                if kind == 'Mirrors' and lz > 4:
                    c = 'K'
            elif r > 73.5:
                c = '.'
            elif r > 34.5:
                w = avenue(b, r); c = '~' if 42 < r < 48 and w > 4.4 else '.' if w < 4.4 or r < 42 or 48 <= r < 49.5 else ','; h = 2 if c == '~' else 3
                if r < 40 and min(off(b, a) for a in (0, 90, 180, 270)) * math.pi / 180 * r < 4.9:
                    h = 2
                if ground(b, r) and ground(b, r)[1] == 'pave' and c == ',':
                    c = '.'
            else:
                c, h = ('L' if r < 11 else '.'), 1
            if off(b, 0) * math.pi / 180 * r < 4.4 and 60 < r < 82 or off(b, 180) * math.pi / 180 * r < 4.4 and 60 < r < 82:          # the grand stairs
                c, h = '.', int(round((4.5 + (r - 60) / 22 * 9) / STEP))
            if 81 < r <= 92 and min(off(b, 0), off(b, 180)) < 10:
                c, h = '.', 9                   # the galleries they come up to
            G[y][x], H[y][x] = c, h

    def put(ch, p, why=None):
        x, y = cell(p)
        if G[y][x] in 'AEJH@ux<ktlCvswyzGR$!%?ZPNS1Q(' and G[y][x] != ch:         # taken: the nearest cell that isn't
            for d in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (-1, -1), (1, -1), (-1, 1)):
                if G[y + d[1]][x + d[0]] in '.,':
                    x, y = x + d[0], y + d[1]; break
        G[y][x] = ch; return x, y

    def way(p, i):
        """A path into a building for whoever has to be reached inside it: from its door to the cell."""
        b = i * 15; r = float(p @ pt(1, b)); x0 = float(p @ pt(1, b + 90)); line = [pt(t, b) for t in np.arange(86, r + .1, .5)] + [pt(r, b) + pt(t, b + 90) for t in np.linspace(0, x0, 40)]; last = None
        for x, y in [cell(q) for q in line]:
            for x_, y_ in ([(x, y)] if last is None or x == last[0] or y == last[1] else [(x, y), (last[0], y)]):          # (corner to corner isn't a way)
                if G[y_][x_] not in 'AEJH@uxktlCv':
                    G[y_][x_] = '.'
                H[y_][x_] = 4
            last = (x, y)
    M = [q for q in L.items if q['k'] == 'k']
    for q in M:                                 # the way in first, then who's there
        if q['kind'] in ('npc', 'point') and math.hypot(q['pos'][0], q['pos'][2]) > 91 and q['pos'][1] < 12:
            way(q['pos'], round(math.degrees(math.atan2(q['pos'][0], q['pos'][2])) % 360 / 15) % 24)
    for q in M:
        k, p, kw = q['kind'], q['pos'], q['kw']
        if k == 'ring':
            cx, cy = cell(p)
            for d in range(-2, 3):
                for e in range(-2, 3):
                    G[cy + d][cx + e], H[cy + d][cx + e] = ('a' if max(abs(d), abs(e)) == 2 else '.'), 3
            G[cy][cx] = '1'
        elif k == 'duel':
            cx, cy = cell(p)
            for d in range(-2, 3):
                for e in range(-2, 3):
                    G[cy + d][cx + e], H[cy + d][cx + e] = '&', 3
    for q in M:
        k, p, kw = q['kind'], q['pos'], q['kw']; ch = NPC.get(kw.get('key')) if k == 'npc' else POINT.get(kw.get('key')) if k == 'point' else EXPLORE.get(kw.get('key')) if k == 'explore' else {'pad': 'Z', 'spawn': 'S', 'pedestal': 'P'}.get(k) if k in ('pad', 'spawn', 'pedestal') else ('*' if kw.get('mana') else '+') if k == 'orb' else None
        if ch:
            x, y = put(ch, p); H[y][x] = max(-5, min(14, int(round(p[1] / STEP))))
    for q in M:
        if q['kind'] == 'gate':
            p = pt(130, math.degrees(math.atan2(q['pos'][0], q['pos'][2])), 0); put(GATE[q['kw']['key']], p)
    for y, x in ((35, 35), (35, 36), (36, 35)):
        G[y][x] = 'Q'
    G[36][36] = '('
    for q in L.items:                           # trees, for the book's picture
        if q['k'] == 'm' and q['model'].startswith(('Land/Tree', 'Land/Birch', 'Land/Conifer')) and q['scale'][0] > .7:
            x, y = cell(q['pos'])
            if G[y][x] == ',':
                G[y][x] = '^'
    return [''.join(r) for r in G], [''.join('abcde'[-h - 1] if h < 0 else str(h) if h < 10 else '9' for h in r) for r in H]


def check(G, H):
    """Is everybody and everything reachable on foot (stairs climb two steps at most)?"""
    lv = lambda c: int(c) if c.isdigit() else -(ord(c) - 96); solid = set('#=^~KQOFIWVDMBTmjnoqrp'); S = next((x, y) for y in range(N) for x in range(N) if G[y][x] == 'S'); seen, todo = {S}, [S]
    while todo:
        x, y = todo.pop()
        for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            a, b = x + dx, y + dy
            if 0 <= a < N and 0 <= b < N and (a, b) not in seen and G[b][a] not in solid:
                d = abs(lv(H[b][a]) - lv(H[y][x]))
                if d == 0 or d <= 2 and G[b][a] != ',' and G[y][x] != ',':
                    seen.add((a, b)); todo.append((a, b))
    return sorted({G[y][x] for y in range(N) for x in range(N) if G[y][x] not in solid and G[y][x] not in '.,' and (x, y) not in seen}), sorted(set('AEJH@ux<ktlCvswyzGR$!%?ZPS1a&+*(FIWVDMBOTmjnoqrpK') - {c for r in G for c in r})


def write(L, path):
    G, H = town_map(L); lost, missing = check(G, H)
    q = lambda R: ' +\n'.join('            "%s\\n"' % r for r in R)
    with open(path, 'w', newline='\n') as f:
        f.write('namespace WizardsVRC.EditorTools.WorldData\n{\n    /// <summary>World 1\'s hub as a map, drawn from its layout by Tools/blender/lay_starfall_map.py (build.py hubs): don\'t edit it here.</summary>\n    public static partial class WorldDefaults\n    {\n        public const string HubMapV14 =\n%s;\n\n        public const string HubHeightsV14 =\n%s;\n    }\n}\n' % (q(G), q(H)))
    return lost, missing
