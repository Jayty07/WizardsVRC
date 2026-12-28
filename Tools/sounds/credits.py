"""Whose recordings are in which of the game's sounds: CREDITS.md, from what make.py laid."""
import collections
import json
import os
import re

import lay as E
from where import HERE, LIBS

PACKS = [       # (whose files, by where they are; who; where they're from)
    (r'^gse:(casino-audio|digital-audio|impact-sounds|interface-sounds|music-jingles|rpg-audio|sci-fi-sounds|ui-audio)/|^cc0:(sci-fi-sounds|kenney)', 'Kenney', 'https://kenney.nl/assets/category:Audio'),
    (r'^cc0:(\d+-[Cc][Cc]0-|60-sci-fi)', 'rubberduck', 'https://opengameart.org/content/cc0-audio-uploader-rubberduck'),
    (r'^cc0:(bb - |BB_|Micro Pack)', 'Ben Burnes (Abstraction)', 'https://abstractionmusic.com'),
    (r'^cc0:MMRetro', 'The Motion Monkey (Free Retro Arcade Sounds Pack)', 'http://www.themotionmonkey.co.uk/free-resources/retro-arcade-sounds/'),
    (r'^cc0:', 'the CC0 Public Domain Sounds collection (its author isn\'t named)', 'https://github.com/lavenderdotpet/CC0-Public-Domain-Sounds'),
]


def whose():
    """Each recording that came one by one: its key -> (who, page, what it's called there)."""
    out = {}; f = os.path.join(LIBS, 'gsfx', 'repo', 'more-sounds.json')
    for kind, l in json.load(open(f)).items():
        n = collections.Counter()
        for k, q in enumerate(l if isinstance(l, list) else []):
            if isinstance(q, dict) and 'page' in q:
                out['%s/%s' % (kind, k + 1)] = (q.get('by', 'OpenGameArt'), q['page'], q['from'].split('/')[-1])
            elif isinstance(q, dict) and 'from' in q:
                p = q['from'].split('/'); out['%s/%s' % (kind, k + 1)] = ('OpenGameArt', 'https://opengameart.org/content/' + p[2] if len(p) > 3 and '.' not in p[2] else 'https://opengameart.org', p[-1])
    for m in re.finditer(r'- \[([^\]]+)\.ogg\]: clip derived from (.*?) \((http[^)]*)\) by (.*?) \[(.*?)\]', open(os.path.join(LIBS, 'esc', 'repo', 'LICENSE'), errors='replace').read()):
        out['esc:' + m[1]] = (m[4], m[3], m[2])
    return out


def write(made):
    one = whose(); by = collections.defaultdict(lambda: collections.defaultdict(set)); pages = {}; oga = collections.defaultdict(set)
    for sound, j in sorted(made.items()):
        for *_x, lg in j['layers']:
            for i, _s in lg:
                r = E.BY[i]; key = r['key']; who = page = None; name = r['name'].split('/')[-1]
                if key.startswith('esc:'):
                    m = re.match(r'(\d-\d+-\w)-\d+\.wav', name); who, page, name = one['esc:' + m[1]]; page = page.replace('http://', 'https://')
                elif re.match(r'gse:(opengameart|freesound)/', key):
                    k = re.match(r'(\w+?)-(\d+)\.mp3', name); kind = k[1]; q = one.get('%s/%s' % (kind, k[2])); who, page, name = q if q else ('OpenGameArt', 'https://opengameart.org', name)
                    if who == 'OpenGameArt':
                        oga[page].add(name); page = 'https://opengameart.org'
                else:
                    who, page = next((w, p) for a, w, p in PACKS if re.search(a, key))
                by[who][name + ('' if page in [p for _a, _w, p in PACKS] + ['https://opengameart.org'] else ' <%s>' % page)].add(sound); pages.setdefault(who, page)
    singles = sorted(w for w in by if 'freesound.org' in pages[w]); packs = sorted((w for w in by if w not in singles), key=lambda w: -len(by[w])); total = sum(len(v) for v in by.values())
    L = ['# Whose sounds these are', '', 'The game\'s sounds are laid together from %d recordings by %d people, by `Tools/sounds/make.py`. Every one of them has been given to everybody (CC0 1.0, https://creativecommons.org/publicdomain/zero/1.0/): nobody has to be named, but here they are, with thanks.' % (total, len(by)), '',
         'The music, the voices, the schools\' casting sounds and the interface\'s own clicks aren\'t from here.', '', '## Collections', '']
    for w in packs:
        L.append('- **%s** (%s): %d recordings' % (w, pages[w], len(by[w])) + (', off these pages: ' + ', '.join('<%s>' % p for p in sorted(oga) if '/content/' in p) if w == 'OpenGameArt' else ''))
    L += ['', '## Freesound', '', 'By way of FSD50K (https://zenodo.org/records/4060432) and ESC-50 (https://github.com/karolpiczak/ESC-50), and only what its author marked CC0.', '']
    for w in singles:
        L.append('- **%s**: %s' % (w, '; '.join(sorted(by[w]))))
    L += ['', '## What went into what', '', 'Folder by folder: the sound, then the recordings.', '']
    def called(i):
        r = E.BY[i]; return r['key'].split(':')[1]
    last = None
    for sound, j in sorted(made.items()):
        d, s = sound.split('/'); g = s.split('_')[0] if d == 'Spells' else ''
        if (d, g) != last:
            L += ['', '**%s**' % (d + (' / ' + g if g else '')), '']; last = (d, g)
        names = []
        for *_x, lg in j['layers']:
            for i, _s in lg:
                if called(i) not in names:
                    names.append(called(i))
        L.append('- %s: %s' % (s.split('_', 1)[1] if g else s, ', '.join(names) if names else 'as it was'))
    open(os.path.join(HERE, 'CREDITS.md'), 'w').write('\n'.join(L) + '\n'); print('CREDITS.md: %d recordings, %d people' % (total, len(by)))
