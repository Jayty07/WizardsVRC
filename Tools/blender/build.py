#!/usr/bin/env python3
"""Builds the world's models in Blender: FBX and texture into Assets/WizardsVRC/Models, .blend sources into Art/Blender.

    pip install bpy==5.3.1 pillow numpy          (or run it with Blender's own Python; a C compiler, cc, is needed too)
    python3 Tools/blender/build.py people                     every character
    python3 Tools/blender/build.py people Tilda Pip           just these
    python3 Tools/blender/build.py monsters | props | ...     the other families (see FAMILIES)
    python3 Tools/blender/build.py all --jobs 2
    ... --sheet out.jpg                                       also draw them on one picture, lit as the game lights them

People and monsters come from specs/*.json, written by the game itself (WizardsVRC > Export > Model Specs). Each family's .blend
holds its finished models, textured and rigged: edit one there and export it over its FBX, and the game uses yours at the next
rebuild (keep its name, its joints' names and its place on the origin).
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
sys.path.insert(0, HERE)
MODELS = os.path.join(ROOT, 'Assets', 'WizardsVRC', 'Models')
ART = os.path.join(ROOT, 'Art', 'Blender')


def specs(name):
    with open(os.path.join(HERE, 'specs', name + '.json')) as f:
        return json.load(f)


def solo(family, names, make, size, colours, sheet, view_from=28):
    """One texture a model."""
    from psxkit import finish, view
    finish.fresh()
    out = os.path.join(MODELS, family)
    os.makedirs(out, exist_ok=True)
    done = []
    for i, n in enumerate(names):
        s = make(n)
        m = finish.make(s, size(n) if callable(size) else size, colours)
        png = os.path.join(out, n + '.png')
        finish.save_png(png, m.image)
        finish.write_fbx(os.path.join(out, n + '.fbx'), m, n + '.png')
        if not sheet:
            finish.dress_blend(m, png, at=((i % 10) * 2.2, (i // 10) * 2.6, 0))
        done.append(m)
        print('%-28s %5d tris  %3d%% of %d px' % (n, m.tris, m.fill * 100, m.image.shape[0]), flush=True)
    if sheet:
        view.sheet(done, sheet, cols=7, size=(280, 290), yaws=(view_from,))
    return done


def family_people(names, sheet, part):
    import people
    from psxkit import finish
    looks = specs('people')
    names = [n for n in (names or sorted(looks)) if n != 'ProfessorStorm']       # (he has a model of his own)
    solo('People', names, lambda n: people.sculpt(n, looks[n]), 256, 64, sheet)
    if not sheet:
        finish.save_blend(os.path.join(ART, 'People%s.blend' % part))


def family_monsters(names, sheet, part):
    import monsters
    from psxkit import finish
    sp = specs('monsters')
    by = {'Monster_%d' % sp[k]['id']: k for k in (names or sorted(sp))}
    solo('Monsters', list(by), lambda n: monsters.sculpt(n, sp[by[n]]), 256, 64, sheet, 205)
    if not sheet:
        finish.save_blend(os.path.join(ART, 'Monsters%s.blend' % part))


def family_summons(names, sheet, part):
    import summons
    from psxkit import finish
    sp = specs('summons')
    by = {'Spell_%d' % sp[k]['id']: k for k in (names or sorted(sp))}
    solo('Summons', list(by), lambda n: summons.sculpt(n, sp[by[n]]), 256, 64, sheet, 205)
    if not sheet:
        finish.save_blend(os.path.join(ART, 'Summons%s.blend' % part))


# what the game might put in the slots, for the contact sheets only
LOOKS_LIKE = dict(Leaf=(.34, .56, .26), Petal=(1, .55, .75), Tuft=(.46, .66, .28), Rock=(.55, .55, .58), Cap=(.92, .28, .24), Crystal=(.45, .75, 1), Pot=(.80, .46, .30), Pool=(.2, .4, .5), Paint=(.80, .24, .18), Roof=(.55, .30, .25),
                  Globe=(1, .85, .5), Flame=(1, .6, .2), Trim=(.75, .55, .25), Wall=(.80, .74, .64), Cloth=(.3, .35, .65), School=(.6, .4, .9), Glow=(1, .8, .45), Neon=(1, .3, .8), Glass=(1, .82, .45), Stone=(.62, .6, .58), Wood=(.55, .38, .24), Body=(.6, .6, .62))
_TILES = os.path.join(ROOT, 'Assets', 'WizardsVRC', 'Textures')
LOOKS_LIKE.update({'@Wall': (_TILES + '/Street/Adobe.png', (.86, .78, .66), 4.0), '@Roof': (_TILES + '/Street/RoofTiles.png', (.95, .55, .45), 2.6), '@Trim': (_TILES + '/Street/Timber.png', (.80, .60, .45), 1.4), '@Stone': (_TILES + '/Terrain/StoneWall.png', (.75, .73, .72), 2.2), '@Leaf': (_TILES + '/Street/Leaves.png', (.40, .75, .30), 2.2),
                   '@Bark': (_TILES + '/Street/Bark.png', (.72, .48, .32), 1.4), '@Needle': (_TILES + '/Street/Leaves.png', (.20, .58, .36), 1.8), '@Skin': (_TILES + '/Street/Cactus.png', (.45, .70, .38), 1.4),
                   '@Rock': (_TILES + '/Terrain/MountainRock.png', (.78, .70, .66), 4.0), '@Top': (_TILES + '/Terrain/Grass.png', (.55, .80, .35), 3.0), '@Fx': (.75, .55, 1), '@Core': (.4, .9, 1), '@Metal': (_TILES + '/Street/Metal.png', (.62, .56, .55), 2.4)})


def family_props(names, sheet, part):
    """names: families (Street, Tavern, ...), or none for all of them."""
    import props
    from psxkit import finish, view
    from psxkit.sculpt import Sculpt
    reg = props.load()
    only = None
    if names and names[0] not in reg:       # just look at some: names of models, not families (nothing is written)
        only, names = set(names), []
    for fam in names or sorted(reg):
        finish.fresh()
        out = os.path.join(MODELS, fam)
        os.makedirs(out, exist_ok=True)
        done = []
        for name, make, texels, o in reg[fam]:
            if only and name not in only and name.rstrip('0123456789') not in only:
                continue
            s = Sculpt(name)
            s.hewn = .026
            make(s)
            s.bones = {}
            if any(s.floose) and name not in ('Card',) and fam in ('Town', 'Arch', 'Land', 'Far', 'Castle', 'Fx', 'Room', 'Sight', 'Works'):
                finish.face_out(s, o.get('behind') or ([] if '_R' in name or '_P' in name or fam in ('Arch', 'Far', 'Castle', 'Fx', 'Room', 'Sight', 'Works') or fam == 'Land' and (name == 'BedTop' or not name.startswith('Bed')) else [((-9, -9, -9), (9, 14, -.02))]))
            while True:                 # (a picture as big as asked for, or twice that if its pieces won't fit)
                try:
                    done.append(finish.make(s, texels, o.get('colours', 40), ground=o.get('ground', 'foot'), reach=o.get('reach'))); break
                except ValueError as e:
                    if 'do not fit' not in str(e) or texels >= 512:
                        raise
                    texels *= 2; print('  %s: a bigger picture, %d' % (name, texels))
        if not done:
            continue
        if sheet:
            for k in range(0, len(done), 63):
                view.sheet(done[k:k + 63], sheet.replace('.jpg', '_%s%s.jpg' % (fam, k // 63 or '')), cols=9, size=(210, 200), yaws=(205,), tints={m.name: LOOKS_LIKE for m in done})
        print('%-10s %3d models %6d tris' % (fam, len(done), sum(m.tris for m in done)), flush=True)
        if only:
            continue
        pages, rest = [], sorted(done, key=lambda m: (-m.image.shape[0], m.name))
        plain = [m for m in rest if m.image.shape[0] == 0]; rest = [m for m in rest if m.image.shape[0]]
        while rest or plain:                # as few pages as will hold them, none over 512
            take = []
            for m in rest:
                if sum(x.image.shape[0] ** 2 for x in take + [m]) <= 512 * 512 and finish.page_size(take + [m]):
                    take.append(m)
            rest = [m for m in rest if m not in take]
            pages.append(take + plain); plain = []      # (those with no picture of their own go with the first page)
        keep = set()
        for i, ms in enumerate(pages):
            page = fam + (str(i + 1) if len(pages) > 1 else '')
            png = os.path.join(out, page + '.png')
            painted = [m for m in ms if m.image.shape[0]]
            if painted:
                finish.save_png(png, finish.pack_page(painted, finish.page_size(painted)))
                keep.add(page + '.png')
            for k, m in enumerate(ms):
                m.materials = [x if x[0] == '@' else page + ('' if x == 'Painted' else '__' + x) for x in m.materials]
                finish.write_fbx(os.path.join(out, m.name + '.fbx'), m, page + '.png' if painted else None)
                keep.add(m.name + '.fbx')
                if not sheet:
                    finish.dress_blend(m, png, at=((k % 12) * 2.5, (k // 12) * 2.5 + i * 24, 0))
        for f in os.listdir(out):           # what's no longer designed goes
            if f not in keep and not f.endswith('.meta'):
                os.remove(os.path.join(out, f))
        if not sheet:
            finish.save_blend(os.path.join(ART, fam + '.blend'))


FAMILIES = {'props': family_props, 'summons': family_summons, 'people': family_people, 'monsters': family_monsters}


def main(argv):
    sheet = None
    jobs = 1
    if '--sheet' in argv:
        i = argv.index('--sheet'); sheet = argv[i + 1]; del argv[i:i + 2]
    if '--jobs' in argv:
        i = argv.index('--jobs'); jobs = int(argv[i + 1]); del argv[i:i + 2]
    part = ''
    if '--part' in argv:
        i = argv.index('--part'); part = argv[i + 1]; del argv[i:i + 2]
    what = argv[0] if argv else 'all'
    fams = list(FAMILIES) if what == 'all' else [what]
    for f in fams:
        FAMILIES[f](argv[1:], sheet, part)


if __name__ == '__main__':
    main(sys.argv[1:])
