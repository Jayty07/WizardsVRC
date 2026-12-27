"""Prints the table of every spell's film (SPELL_ANIMATIONS.md) from the films themselves: Assets/WizardsVRC/Scripts/Spells/*.cs say how long each beat is
(ARRIVES, ATTACKS, LANDS, GOES) and, at the top, who's in it and what happens; CardDatabase.cs has what it costs. Run it after changing one.

    python3 Tools/spell_staging_table.py            the table
    python3 Tools/spell_staging_table.py stories    and what happens in each, beat by beat
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CS = os.path.join(HERE, '..', 'Assets', 'WizardsVRC', 'Scripts')
DISPLAY = 5.0                           # CardDatabase.cineDisplaySeconds
IN, OUT, GATHER = 0.9, 0.25, 0.1        # BattleManager.cineInSeconds, cineOutSeconds, gatherPerPip
SCHOOLS = {1: 'Fire', 2: 'Ice', 3: 'Storm', 4: 'Life', 5: 'Death', 6: 'Myth', 7: 'Balance', 0: 'General', 8: 'Tech'}


def numbers(text, field):
    m = re.search(r'public int\[\] %s\s*=\s*\{(.*?)\};' % field, text, re.S); return [int(x) for x in re.findall(r'-?\d+', re.sub(r'//[^\n]*', '', m.group(1)))] if m else []


def films():
    db = open(os.path.join(CS, 'CardDatabase.cs'), encoding='utf-8').read(); ids = numbers(db, 'ids'); pips = numbers(db, 'pipCosts'); cost = dict(zip(ids, pips)); out = []
    for f in sorted(os.listdir(os.path.join(CS, 'Spells'))):
        if not f.endswith('.cs'):
            continue
        s = open(os.path.join(CS, 'Spells', f), encoding='utf-8').read(); card = int(re.search(r'CARD = (\d+)', s).group(1)); t = {k: float(re.search(r'\b%s = ([\d.]+)f' % k, s).group(1)) for k in ('ARRIVES', 'ATTACKS', 'LANDS', 'GOES')}
        told = [re.sub(r'^\s*/// ?', '', l).rstrip() for l in re.search(r'<summary>(.*?)</summary>', s, re.S).group(1).split('\n')]; told = [l for l in told if l.strip()]
        out.append(dict(card=card, name=re.sub(r'(?<=[a-z])(?=[A-Z])', ' ', f[:-3]).replace('Of', 'of').replace(' The ', ' the ').replace('Zero Day', 'Zero-Day').replace('Winters ', "Winter's ").replace('Chimeras ', "Chimera's "), pips=cost.get(card, 0), t=t, line=re.sub(r'\s*\(Tools/.*$', '', told[0]).split(': ', 1)[-1], beats=[l.strip() for l in told[1:]]))
    return sorted(out, key=lambda f: f['card'])


if __name__ == '__main__':
    F = films(); print('| Card | Spell | Pips | | Arrival | Display | Attack | Result | Exit | From the release |'); print('| ---: | --- | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |')
    for f in F:
        t = f['t']; print('| %d | %s | %d | %s | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f |' % (f['card'], f['name'], f['pips'], f['line'].replace('|', '/'), t['ARRIVES'], DISPLAY, t['ATTACKS'], t['LANDS'], t['GOES'], sum(t.values()) + DISPLAY))
    if 'stories' in sys.argv:
        for f in F:
            print('\n**%s**' % f['name']); [print('- ' + re.sub(r'^(arrival|display|attack|result|exit)\s+', r'*\1:* ', b)) for b in f['beats']]
