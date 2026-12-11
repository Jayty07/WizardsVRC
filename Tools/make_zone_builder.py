"""Builds the zone builder page (Tools/zone_builder/zone_builder.html) from the world defaults.

The page is a 3D editor for a zone's layout, terrain heights, dungeon parts and set pieces. It holds a copy of every
default zone's map, height map, colours and symbols, read here from WorldDefaults*.cs, so run this again whenever the
default maps change:

    python3 Tools/make_zone_builder.py
"""
import os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import re, glob, json, sys
D = 'Assets/WizardsVRC/Editor/WorldData/'
zones = []
def lits(expr):
    return ''.join(bytes(m, 'utf-8').decode('unicode_escape') for m in re.findall(r'"((?:[^"\\]|\\.)*)"', expr))
for f in sorted(glob.glob(D + 'WorldDefaults*.cs')):
    s = open(f, encoding='utf-8').read()
    starts = [(m.start(), m.group(1)) for m in re.finditer(r'public static void (Fill\w+)\(ZoneDefinition z\)', s)]
    ends = sorted([m.start() for m in re.finditer(r'\n        (?:public|private|internal) static ', s)] + [len(s)])
    for at, name in starts:
        later = [a for a, _ in starts if a > at] + [m.start() for m in re.finditer(r'public static void Fill\w+\((?!ZoneDefinition)', s) if m.start() > at]
        end = min(later) if later else len(s)
        b = s[at:end]
        for hm in re.finditer(r'\n            (\w+)\(z(?:, [^)]*)?\);', b):      # a look helper: its settings come first
            h = re.search(r'private static void ' + hm.group(1) + r'\(ZoneDefinition z[^)]*\)\s*\{(.*?)\n        \}', s, re.S)
            if h:
                arg = re.search(r'ZoneTextureStyle\.(\w+)', hm.group(0))
                b = h.group(1).replace('z.textureStyle = style', 'z.textureStyle = ZoneTextureStyle.' + (arg.group(1) if arg else 'Town')) + b
        def field(n, default=None, num=False):
            ms = re.findall(r'z\.' + n + r' =\s*((?:"(?:[^"\\]|\\.)*"|[^;"])+);', b)
            if not ms: return default
            v = ms[-1].strip()
            if num: return float(v.rstrip('f'))
            if v in ('true', 'false'): return v == 'true'
            if '"' in v: return lits(v)
            c = re.search(r'const string ' + re.escape(v) + r' =\s*((?:"(?:[^"\\]|\\.)*"|[^;"])+);', s)
            if c: return lits(c.group(1))
            return v.split('.')[-1]
        def color(n):
            ms = re.findall(r'z\.' + n + r' = new Color\(([^)]*)\)', b)
            return [float(x.strip().rstrip('f')) for x in ms[-1].split(',')[:3]] if ms else None
        z = {'fill': name, 'key': field('zoneKey'), 'name': field('displayName'), 'levels': field('levelRange', ''), 'world': int(field('world', 1, True)),
             'cell': field('cellSize', 8.0, True), 'step': field('heightStep', 1.5, True), 'style': field('textureStyle'),
             'dungeonZone': bool(field('dungeonZone', False)), 'look': field('dungeonLook', 'Auto'), 'hub': bool(field('isHub', False)), 'town': bool(field('isTown', False)),
             'round': bool(field('roundCastle', False)), 'map': field('map', ''), 'heights': field('heightMap', ''),
             'colors': {k: color(k + 'Color') for k in ('ground', 'road', 'grass', 'building', 'roof', 'lowWall', 'tree', 'accent')}}
        if z['style'] is None:
            m = re.search(r'(\w+Look)\(z, ZoneTextureStyle\.(\w+)', b)
            z['style'] = m.group(2) if m else 'Town'
            z['lookHelper'] = m.group(1) if m else None
        m = re.search(r'z\.buildingHeight = new Vector2\(([\d.]+)f?, ([\d.]+)f?\)', b)
        z['bh'] = [float(m.group(1)), float(m.group(2))] if m else [7, 14]
        z['landmarks'] = [{'s': m.group(1), 'kind': m.group(2), 'label': (re.search(r'label = "([^"]*)"', m.group(0)) or [None, ''])[1]}
                          for m in re.finditer(r'symbol = "(.)", kind = LandmarkKind\.(\w+)[^}]*\}', b)]
        z['npcs'] = [{'s': m.group(1), 'name': m.group(3)} for m in re.finditer(r'\b\w*N\w*\("(.)", "(\w+)", "([^"]+)"', b)]
        z['npcs'] += [{'s': m.group(1), 'name': m.group(2)} for m in re.finditer(r'symbol = "(.)", key = "\w+", displayName = "([^"]+)"', b)]
        z['points'] = [{'s': m.group(1), 'name': m.group(3) or m.group(2)} for m in re.finditer(r'\bP\w*\("(.)", "(\w+)"(?:, [\w.]+, [\w.]+, "([^"]*)")?', b)]
        z['points'] += [{'s': m.group(1), 'name': m.group(2)} for m in re.finditer(r'new ZonePoint \{ symbol = "(.)"[^}]*?label = "([^"]+)"', b)]
        if z['key'] and z['map']: zones.append(z)
ORDER = ['StarfallCastle', 'SunpetalGardens', 'LanternRow', 'TidewatchDocks', 'KilnStreet', 'ThornhollowGrove', 'HollowKeep', 'Archrock', 'TumbleweedRow', 'CoyoteGulch',
         'CopperbottomMine', 'IronLineRailyard', 'ThunderMesa', 'LonesomeBend', 'Bigdig', 'SprocketRow', 'Rustworks', 'FusewickCanals', 'GlimmerMile', 'DeepSeams', 'HighrollerHeights']
for z in zones:
    z.pop('fill', None); z.pop('lookHelper', None)
zones.sort(key=lambda z: ORDER.index(z['key']) if z['key'] in ORDER else 99)
template = open('Tools/zone_builder/template.html', encoding='utf-8').read()
assert template.count('/*ZONES*/[]') == 1
out = 'Tools/zone_builder/zone_builder.html'
open(out, 'w', encoding='utf-8').write(template.replace('/*ZONES*/[]', json.dumps(zones, separators=(',', ':')).replace('</', '<\\/')))
print('%s: %d zones, %d KB' % (out, len(zones), os.path.getsize(out) // 1024))
