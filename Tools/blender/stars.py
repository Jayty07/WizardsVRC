"""The spells' creatures, all of them: builds each one's model (Models/Summons/Spell_<id>), what some of them throw (Shot_<id>), the sets their
schools stand them on (Set_<school>), and Models/Summons/Stars.txt, which tells the game how each performs (performance.py), how big it is, how it
strikes and what comes off it. The creatures themselves are in stars_*.py, by school.

    python3 Tools/blender/build.py summons [ids]         into the game
    python3 Tools/blender/stars.py out.jpg 106 100       just look at them: each beat, a few moments of it
"""
import importlib
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import performance as pf                                                                    # noqa: E402
import spellkit as kit                                                                      # noqa: E402

CASTS = ('fire', 'ice', 'storm', 'life', 'death', 'myth', 'balance', 'plain', 'tech', 'sets')


def load():
    for c in CASTS:
        if os.path.exists(os.path.join(HERE, 'stars_%s.py' % c)):
            importlib.import_module('stars_' + c)
    return kit.STARS


def texels(star):
    """How big its picture is: about 45 texels a metre on the stage, 256 or 384."""
    return star.about.get('texels') or (384 if star.about.get('tall', 2.5) >= 3.2 else 256)


def made(star, keep_blend=False):
    """(its model, its performance worked out, the creature)"""
    from psxkit import finish
    s = kit.Sculpt; b = kit.Beast('Spell_%d' % star.id); b = star.build(b) or b; b.s.name = 'Spell_%d' % star.id; kit.snug(b.s, star.about.get('free', ())); M = finish.make(b.s, texels(star), 64, keep_blend=keep_blend); m = kit.finished(b)
    lo, hi = M.v.min(0), M.v.max(0); m.high = float(hi[1] - min(0, lo[1])); m.wide = float(max(hi[0] - lo[0], hi[2] - lo[2])); m.about = star.about
    if star.play:
        star.play(m)
    m.solve(); return M, m, b


def posed(M, pose, m):
    """The model's points with its joints as a clip holds them."""
    out = np.zeros_like(M.v); by = {}
    for i, ws in enumerate(M.w):
        for b, x in ws:
            by.setdefault(b, ([], []))[0].append(i); by[b][1].append(x)
    for b, (i, x) in by.items():
        R, O, S = pose[b]; i = np.array(i); out[i] += np.array(x)[:, None] * (((M.v[i] - m.at[b]) * S) @ R.T + O)
    return out


def num(x):
    q = '%.4f' % float(x); q = q.rstrip('0').rstrip('.'); return '0' if q in ('', '-0', '-') else q


def nums(v):
    return ','.join(num(x) for x in v)


DOES = dict(stay=0, charge=1, leap=2, dive=3, passing=4)      # (SpellStars.STAYS...)


def seen(m, about):
    """How much of its height the film is laid out for (of 1): up to the top of its head, not of a lance or a pair of wings held over it."""
    j, p = m.marks.get('eye', (None, None)); return float(about.get('see', 1 if p is None else min(1., max(.45, p[1] * 1.20 / m.high))))


def middle(m, about):
    """The middle of it, and the joint that takes it about."""
    return ('Chest' if 'Chest' in m.bones else m.root), np.array([0, m.high * seen(m, about) * .55, m.at[m.root][2] * .5])


def lines(id_, name, m, about):
    """A creature's entry in Stars.txt."""
    from psxkit import sprites
    cry = sorted(about.get('cries', m.cries))[:2]; cry += [-1] * (2 - len(cry)); k = about.get('tall', m.high) / m.high
    out = ['s|%d|%s' % (id_, name), 'a|' + '|'.join([num(about.get('tall', m.high)), num(m.high), num(about.get('wide', m.wide)), str(DOES[about.get('does', 'stay')]), '1' if m.flies else '0', num(about.get('pitch', 1)), about.get('voice', 'Spirit'), num(cry[0]), num(cry[1]), num(about.get('call', .55)), num(about.get('card', cry[0] if cry[0] > 0 else .84)), num(seen(m, about)), num(max(0, m.marks['eye'][1][2]) * k if 'eye' in m.marks else 0)])]
    for w in ('eye', 'mouth', 'mid'):
        j, p = m.marks.get(w, (m.root, np.array([0, m.high * .8, 0]))) if w != 'mid' else middle(m, about); out.append('p|%s|%s|%s' % (w, m.path(j), nums(p - m.at[j])))
    for d in m.sheds:
        c, r, n = sprites.AT[d['sprite']]
        out.append('e|%s|%s|%s|%s|' % (d['kind'], m.path(d['joint']), nums(d['at'] - m.at[d['joint']]), '' if d['way'] is None else nums(d['way'])) + '|'.join([nums([d['r'], d['cone']]), nums([r * 16 + c, n, d['go']]), nums(d['size']), num(d['grow']), nums(d['life']), nums(d['speed']), nums([d['up'], d['gravity'], d['waver'], d['spin']]), nums([d['rate'], d['most'], d['stretch'], d['local'], d['turned']]), nums([d['solid'], d['alpha']]), nums(d['colour'][0]), nums(d['colour'][1]), nums([d['when'], *d['during']])]))
    return out + m.lines()


def write(ids, out, blend=None):
    """Models and entries into a folder (Models/Summons); entries of others that are there already stay."""
    from psxkit import finish
    reg = load(); txt = os.path.join(out, 'Stars.txt'); old, cur = {}, None; os.makedirs(out, exist_ok=True)
    if os.path.exists(txt):
        for l in open(txt).read().split('\n'):
            if l.startswith('s|'):
                cur = int(l.split('|')[1]); old[cur] = []
            if cur is not None and l:
                old[cur].append(l)
    finish.fresh(); known = set(reg) | {1000 + k for k in kit.SETS}; shots = {i for i in kit.SHOTS}
    for i in ids or sorted(known):
        if i in reg and reg[i].build:
            M, m, b = made(reg[i], blend is not None); old[i] = lines(i, reg[i].name, m, reg[i].about); name = 'Spell_%d' % i
            print('%-14s %-22s %5d tris  %4d keys  %d joints  %.1f m (%.1f on the stage)' % (name, reg[i].name, M.tris, m.count, len(m.bones), m.high, reg[i].about.get('tall', 0)), flush=True)
        elif i - 1000 in kit.SETS:
            st = kit.SETS[i - 1000]; M, m, b = made(st, blend is not None); old[i] = lines(i, st.name, m, st.about); name = 'Set_%d' % (i - 1000); print('%-14s %5d tris  %4d keys' % (name, M.tris, m.count), flush=True)
        else:
            print('no creature for', i); continue
        png = os.path.join(out, name + '.png'); finish.save_png(png, M.image); M.name = name; finish.write_fbx(os.path.join(out, name + '.fbx'), M, name + '.png')
        if blend:
            finish.dress_blend(M, png, at=((i % 10) * 3.2, (i // 10 % 24) * 3.4, 0))
        if i in shots:
            s = kit.Sculpt('Shot_%d' % i); s.about = True; kit.SHOTS[i](s); P = finish.make(s, 128, 48, keep_blend=blend is not None, ground=None); name = 'Shot_%d' % i; png = os.path.join(out, name + '.png'); finish.save_png(png, P.image); finish.write_fbx(os.path.join(out, name + '.fbx'), P, name + '.png')
            if blend:
                finish.dress_blend(P, png, at=((i % 10) * 3.2, (i // 10 % 24) * 3.4 - 1.6, 0))
    for i in [i for i in old if i not in known]:
        del old[i]
    with open(txt, 'w', newline='\n') as f:
        f.write('\n'.join(['# How the spells\' creatures perform. Written by Tools/blender/stars.py (build.py summons): don\'t edit here.'] + [l for i in sorted(old) for l in old[i]]) + '\n')
    if blend:
        finish.save_blend(blend)
    return old


def sheet(ids, path, clips=pf.CLIPS, cols=8, size=(230, 230), yaw=208, pitch=8):
    """Each creature's beats, a row a clip."""
    from PIL import Image, ImageDraw
    from psxkit import finish, view
    rows = []; reg = load()
    for i in ids:
        finish.fresh(); M, m, b = made(reg[i]); z = float(os.environ.get('ZOOM', 1)); r = max(m.high * .5, m.wide * .42) / z; mid = float(os.environ.get('UP', .5)) * m.high; box = (np.array([-r * .7, mid - r, -r * .7]), np.array([r * .7, mid + r, r * .7]))
        for c in clips:
            q = m.clips[c]; ims = []
            for k in range(cols):
                f = int(round(k / (cols - 1) * (q.n - 1))); V = posed(M, q.pose(f), m); ims.append(view.shot(M, size, yaw, pitch, pose_=V, box=box))
            row = Image.new('RGB', (size[0] * cols, size[1])); [row.paste(im, (k * size[0], 0)) for k, im in enumerate(ims)]; ImageDraw.Draw(row).text((4, 3), '%d %s: %s  %d tris, %d keys, %.1f m high (%.1f on stage)' % (i, reg[i].name, c, M.tris, getattr(m, 'count', 0), m.high, reg[i].about.get('tall', 0)), fill=(255, 255, 255)); rows.append(row)
    out = Image.new('RGB', (rows[0].size[0], sum(r.size[1] for r in rows))); y = 0
    for r in rows:
        out.paste(r, (0, y)); y += r.size[1]
    out.save(path, quality=88); return out.size


if __name__ == '__main__':
    a = sys.argv[2:]; W = int(os.environ.get('W', 230)); print(sheet([int(x) for x in a if x.isdigit()], sys.argv[1], [c for c in pf.CLIPS if c in a] or pf.CLIPS, int(os.environ.get('COLS', 8)), (W, int(os.environ.get('H', W))), float(os.environ.get('YAW', 208)), float(os.environ.get('PITCH', 8))))
