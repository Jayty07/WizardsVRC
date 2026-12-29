#!/usr/bin/env python3
"""The game's sounds, laid together from real recordings (all of them CC0: CREDITS.md says whose), and written into Assets/WizardsVRC/Audio.

    bash Tools/sounds/get.sh                  fetches the recordings (about 1.5 GB, outside the repo) and the old, made-up sounds
    python3 Tools/sounds/index.py             measures them all
    python3 Tools/sounds/make.py              everything; or: spells [Spell...], others, world
    python3 Tools/measure_loudness.py         after it: how loud each is, which the builder sets their volumes by

Every sound the game had was made up out of tones and noise, stroke by stroke, to go with what's seen. Those strokes are kept (when each comes, how loud, at what pitch, how it dies), and
recordings are laid where they were: spells.txt and others.txt say of what kind (kinds.py says which recordings are of that kind), lay.py picks the ones that suit and that no other
spell has. The user's own music, casting sounds, clicks and voices aren't touched."""
import json
import os
import re
import sys

import numpy as np

from where import AUDIO, HERE, LIBS, OLD, WORK, ready


def said(book):
    for l in open(os.path.join(HERE, book)):
        if l.startswith('#') or ':' not in l:
            continue
        who, r = l.split(':', 1)
        for e in r.split(' | '):
            k, v = e.strip().split('=', 1); yield who.strip(), k, v.strip()


def spells(want=(), strokes=None):
    import lay as E
    import world as W
    like = []
    for s, k, v in said('spells.txt'):
        if want and s not in want:
            continue
        n = s + '_' + k; p = os.path.join(strokes or os.path.join(OLD, 'Spells'), n + '.wav')
        if not os.path.exists(p):
            print('  %s: its strokes are missing' % n); continue
        x = E.read(p); y, parts = E.make(n, v, x); W.save('Spells', n, y); W.MADE['Spells/' + n] = W.log_of(v, parts); a, b = E.smooth(E.env(x), 9), E.smooth(E.env(y), 9); like.append(float(np.corrcoef(a, b)[0, 1]) if len(a) > 4 else 1)
    print('%d spell sounds; as loud from moment to moment as the old ones were: %.2f' % (len(like), np.median(like) if like else 0))


def others():
    import lay as E
    import world as W
    n = 0
    for who, k, v in said('others.txt'):
        d, pre = (who.split('/') + [''])[:2]; name = (pre + '_' if pre else '') + k; y, parts = E.make((pre or d + k) + '_' + k, v, E.read(os.path.join(OLD, d, name + '.wav'))); W.save(d, name, y); W.MADE[d + '/' + name] = W.log_of(v, parts); n += 1
    print('%d of the hub\'s, the interface\'s and the monsters\'' % n)


def world():
    import world as W
    W.ambient(); W.things(); W.creatures(); W.hub(); W.dream()


def main(what):
    if not ready():
        raise SystemExit('The recordings aren\'t here: bash Tools/sounds/get.sh, then python3 Tools/sounds/index.py (they go in %s).' % LIBS)
    import lay as E
    import world as W
    book = os.path.join(WORK, 'made.json'); have = json.load(open(book)) if os.path.exists(book) and what else {}
    for sound, j in have.items():               # (what the others have already is less likely to be picked)
        folder, name = sound.split('/'); who = name.split('_')[0]
        if (folder == 'Spells' and what[0] == 'spells' and (not what[1:] or who in what[1:])) or (folder != 'Spells' and what[0] != 'spells'):
            continue
        for *_x, lg in j['layers']:
            for i in {i for i, _s in lg}:
                E.used.setdefault(i, {})[who] = 1
    if not what or what[0] == 'spells':
        spells(what[1:])
    if not what or 'others' in what:
        others()
    if not what or 'world' in what:
        world()
    have.update(W.MADE); json.dump(have, open(book, 'w'), indent=0)
    import credits; credits.write(have)


if __name__ == '__main__':
    main(sys.argv[1:])
