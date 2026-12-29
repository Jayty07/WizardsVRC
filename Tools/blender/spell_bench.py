"""Builds spells, and looks at them. Each is a file of its own in Tools/blender/spells (its creature, its set, what it throws, how it all moves), with
NAME, what the game calls it, make(shelf) for its models and sounds(desk) for what's heard. This knows only how to run one.

    python3 Tools/blender/build.py spells SmolderingBrand            into the game
    python3 Tools/blender/spell_bench.py out.jpg SmolderingBrand     just look: every model from two sides, and six moments of every clip
    python3 Tools/blender/spell_bench.py out.jpg SmolderingBrand Smith Hammer:.1,.3,.5       one model, moments of one clip (YAW, PITCH, W, ZOOM)"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np                                                                          # noqa: E402


def spells():
    """What the game calls each -> its file."""
    out = {}
    for f in sorted(os.listdir(os.path.join(HERE, 'spells'))):
        if f.endswith('.py'):
            p = os.path.join(HERE, 'spells', f); n = [l for l in open(p) if l.startswith('NAME')]
            if n:
                out[n[0].split("'")[1]] = p
    return out


def load(name):
    p = spells()[name]; spec = importlib.util.spec_from_file_location('spell_' + os.path.basename(p)[:-3], p); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def posed(M, pose, r):
    """The model's points with its joints as a clip holds them; what's kept to one side (joint X, marker XAt) put where it goes, as the game does."""
    out = np.zeros_like(M.v); by = {}
    for i, ws in enumerate(M.w):
        for b, x in ws:
            by.setdefault(b, ([], []))[0].append(i); by[b][1].append(x)
    for b, (i, x) in by.items():
        R, O, S = pose[b]; O = pose[b + 'At'][1] if b + 'At' in pose else O; i = np.array(i); out[i] += np.array(x)[:, None] * (((M.v[i] - r.at[b]) * S) @ R.T + O)
    return out


def sounded(name, it, game):
    """A spell's sounds. Its own script says what each is and when every stroke of it comes; real recordings are then laid along those strokes (Tools/sounds, by its spells.txt).
    Where the recordings haven't been fetched (Tools/sounds/get.sh), the ones already in the game are left alone."""
    import subprocess
    from psxkit.sound import Desk
    tools = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sounds')); sys.path.append(tools); import where
    book = [l for l in open(os.path.join(tools, 'spells.txt')) if l.startswith(name + ':')]; have = where.ready()
    d = Desk(name, game if not book else os.path.join(where.OLD, 'Spells') if have else None); it.sounds(d); print('  sounds: ' + ', '.join('%s %.1f s' % q for q in d.made.items()))
    if book:
        said = {e.split('=')[0].strip() for e in book[0].split(':', 1)[1].split(' | ')}; [print('  sounds: %s has nothing said about it in Tools/sounds/spells.txt' % k) for k in d.made if k not in said]
        subprocess.run([sys.executable, os.path.join(tools, 'make.py'), 'spells', name], check=True) if have else print('  (the recordings aren\'t here, so its sounds stay as they are: Tools/sounds/get.sh)')


def build(name, folder=None, blend=None, sheet=None, only=None, asked=None):
    from psxkit import finish
    from psxkit.shop import Shelf
    print(name, flush=True); finish.fresh(); shelf = Shelf(name, folder, blend, only); it = load(name); it.make(shelf)
    if hasattr(it, 'sounds') and folder:
        sounded(name, it, os.path.normpath(os.path.join(folder, '..', '..', '..', 'Audio', 'Spells')))
    for what in shelf.loose:
        print('  %s: %s at %s is %.1f cm off the rest (%d cm big%s)' % (what[0], what[1], what[2], what[3], what[4], ', inside it' if what[5] else ''))
    if blend:
        os.makedirs(blend, exist_ok=True)
        for k, M in enumerate(shelf.things):
            finish.dress_blend(M, os.path.join(folder, M.name + '.png'), at=(k * 6.0, 0, 0))
        finish.save_blend(os.path.join(blend, name + '.blend'))
    if sheet:
        picture(shelf.things, sheet, asked)
    return shelf


def picture(things, path, asked=None):
    from PIL import Image, ImageDraw
    from psxkit import view
    W = int(os.environ.get('W', 220)); H = int(os.environ.get('H', W)); yaw = float(os.environ.get('YAW', 205)); pitch = float(os.environ.get('PITCH', 10)); zoom = float(os.environ.get('ZOOM', 1)); rows = []
    for M in things:
        aside = {b for b in (M.reel.at if M.reel else ()) if b + 'At' in M.reel.at}; near = np.array([not any(b in aside for b, _ in w) for w in M.w]) if aside else np.ones(len(M.v), bool); lo, hi = M.v[near].min(0), M.v[near].max(0); mid = (lo + hi) / 2; mid[1] += float(os.environ.get('UP', 0)); r = max((hi - lo).max() * .56, .05) / zoom; box = (mid - r * .8, mid + r * .8)
        if not asked:
            ims = [view.shot(M, (W, H), y, p, box=box) for y, p in ((yaw, pitch), (yaw + 60, pitch), (yaw + 180, pitch), (yaw - 90, pitch), (yaw, 60), (yaw, -12))]; rows.append((M.name + '  %d tris  %.2f x %.2f x %.2f m' % (M.tris, *(hi - lo)), ims))
        r_ = M.reel
        for c in (r_.clips if r_ else ()):
            if asked and c not in asked:
                continue
            q = r_.clips[c]; at = (asked or {}).get(c) or [k / 5 for k in range(6)]; ims = []
            for k in at:
                f = int(round(k * (q.n - 1))); ims.append(view.shot(M, (W, H), yaw, pitch, pose_=posed(M, q.pose(f), r_), box=(mid - r, mid + r)))
            rows.append(('%s: %s  %.1f s  at %s' % (M.name, c, r_.secs[c], ' '.join('%.2f' % k for k in at)), ims))
    n = max(len(i) for _, i in rows); out = Image.new('RGB', (W * n, H * len(rows)), (40, 38, 46))
    for y, (t, ims) in enumerate(rows):
        [out.paste(im, (x * W, y * H)) for x, im in enumerate(ims)]; ImageDraw.Draw(out).text((4, y * H + 3), t, fill=(255, 255, 255))
    out.save(path, quality=88); print(path, out.size)


if __name__ == '__main__':
    a = sys.argv[2:]; asked = {w.split(':')[0]: [float(x) for x in w.split(':')[1].split(',')] if ':' in w else None for w in a[2:]} if len(a) > 2 else None; build(a[0], sheet=sys.argv[1], only=[a[1]] if len(a) > 1 else None, asked=asked)
