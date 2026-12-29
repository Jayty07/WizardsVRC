#!/usr/bin/env python3
"""Builds the world's models in Blender: FBX and texture into Assets/WizardsVRC/Models, .blend sources into Art/Blender.

    pip install bpy==5.3.1 pillow numpy          (or run it with Blender's own Python; a C compiler, cc, is needed too)
    python3 Tools/blender/build.py people                     every character
    python3 Tools/blender/build.py people Tilda Pip           just these
    python3 Tools/blender/build.py monsters | props | ...     the other families (see FAMILIES)
    python3 Tools/blender/build.py hubs Starfall              a hub laid out (add --part quick to leave out its .blend)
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


def family_spells(names, sheet, part):
    """The spells (Tools/blender/spells, one file each; nothing of one is another's): Models/Spells/<Spell>, and Art/Blender/Spells/<Spell>.blend.
    names: SmolderingBrand ..., or none for all of them. --sheet: just look at them."""
    import spell_bench
    for n in names or sorted(spell_bench.spells()):
        spell_bench.build(n, None if sheet else os.path.join(MODELS, 'Spells', n), None if sheet else os.path.join(ART, 'Spells'), sheet and sheet.replace('.jpg', '_%s.jpg' % n))


# what the game might put in the slots, for the contact sheets only
LOOKS_LIKE = dict(Leaf=(.34, .56, .26), Petal=(1, .55, .75), Tuft=(.46, .66, .28), Rock=(.55, .55, .58), Cap=(.92, .28, .24), Crystal=(.45, .75, 1), Pot=(.80, .46, .30), Pool=(.2, .4, .5), Paint=(.80, .24, .18), Roof=(.55, .30, .25),
                  Globe=(1, .85, .5), Flame=(1, .6, .2), Trim=(.75, .55, .25), Wall=(.80, .74, .64), Cloth=(.3, .35, .65), School=(.6, .4, .9), Glow=(1, .8, .45), Neon=(1, .3, .8), Glass=(1, .82, .45), Stone=(.62, .6, .58), Wood=(.55, .38, .24), Body=(.6, .6, .62))
_TILES = os.path.join(ROOT, 'Assets', 'WizardsVRC', 'Textures')



def picture(name):
    """One of the game's own tiles, or a picture that only ever goes onto a hub's one big one (a school's banner, its carpet: Tools/blender/pictures)."""
    f = os.path.join(_TILES, name + '.png')
    return f if os.path.exists(f) else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pictures', name + '.png')


LOOKS_LIKE.update({'@Wall': (_TILES + '/Street/Adobe.png', (.86, .78, .66), 4.0), '@Roof': (_TILES + '/Street/RoofTiles.png', (.95, .55, .45), 2.6), '@Trim': (_TILES + '/Street/Timber.png', (.80, .60, .45), 1.4), '@Stone': (_TILES + '/Terrain/StoneWall.png', (.75, .73, .72), 2.2), '@Leaf': (_TILES + '/Street/Leaves.png', (.40, .75, .30), 2.2),
                   '@Bark': (_TILES + '/Street/Bark.png', (.72, .48, .32), 1.4), '@Needle': (_TILES + '/Street/Leaves.png', (.20, .58, .36), 1.8), '@Skin': (_TILES + '/Street/Cactus.png', (.45, .70, .38), 1.4),
                   '@Rock': (_TILES + '/Terrain/MountainRock.png', (.78, .70, .66), 4.0), '@Top': (_TILES + '/Terrain/Grass.png', (.55, .80, .35), 3.0), '@Fx': (.75, .55, 1), '@Core': (.4, .9, 1), '@Metal': (_TILES + '/Street/Metal.png', (.62, .56, .55), 2.4)})


def family_props(names, sheet, part):
    """names: families (Street, Tavern, ...), or none for all of them."""
    import props
    from psxkit import finish, view
    reg = props.load()
    only = None
    if names and names[0] not in reg:       # just look at some: names of models, not families (nothing is written)
        only, names = set(names), []
    for fam in names or sorted(reg):
        finish.fresh()
        entries = [e for e in reg[fam] if (only or not {e[0], e[0].rstrip('0123456789')} & RETIRED.get(fam, set())) and (not only or e[0] in only or e[0].rstrip('0123456789') in only)]
        done, book = models_of(fam, entries)
        if not done:
            continue
        if sheet:
            for k in range(0, len(done), 63):
                w, h, c = (int(v) for v in os.environ.get('SHEET', '210x200x9').split('x')); view.sheet(done[k:k + 63], sheet.replace('.jpg', '_%s%s.jpg' % (fam, k // 63 or '')), cols=c, size=(w, h), yaws=(int(os.environ.get('YAW', 205)),), pitch=int(os.environ.get('PITCH', 8)), tints={m.name: LOOKS_LIKE for m in done})
        print('%-10s %3d models %6d tris' % (fam, len(done), sum(m.tris for m in done)), flush=True)
        if only:
            continue
        if AFLOAT:
            if not os.environ.get('AFLOAT_FOR_NOW'):        # (a family that's halfway through being remade)
                raise SystemExit('%d pieces hang in the air (AFLOAT, above): nothing written.' % len(AFLOAT))
        keep_family(fam, done, book, os.path.join(MODELS, fam), not sheet)
        if fam == 'Dorm':
            dorm_sheet()
        if not sheet:
            os.environ.get('UNDRESSED') or finish.save_blend(os.path.join(ART, fam + '.blend'))


# Drawn, but not made: the castle's scripts still ask for these by name, and get something of the room's own in their place (lay_starfall_props.py), or nobody asks for them any more.
RETIRED = {fam: set(names.split()) for fam, names in dict(Starfall='''FrontShop TapSign FirePit WallNiche Koi PromLamp Picnic1 TableSet LogRing Wishing SnackCart Vanity WandRack PetPerch BreadShelf SkyModel SchoolHeart Bookwall
    DiscoStar Lectern2 MagicLantern Stanchion PopTub WallBit Nook PlantTall SideTab Sprite WaterCan StarSpiral BubbleW NoteRibbon MiniCastle StarDoor IceSlide Igloo SnowFolk SkatesAir BoltArc DancePlant PopBook Puppets Sarcoph
    CardStorm ChessAir RoundDesk BlanketFort Mattresses SkyEgg TubBath Harp CelloPair DrumKit PotWheel Shaker SweetWall SkyWhale StarFount KeyWall KettleHearth WayPost SetStand NameBoard FloorCushion2 TheatreSeat''',
    Hall='''ShellFootlight LyreChair1 SheepPouf0 GateLamp3 GateLamp5 HouseTable11 HouseHanging3 HouseCase5 HouseCase6 MasterDesk3 ClassBoard1 SchoolBanner MaskSconce NetLine FoldScreen6 FoldScreen9 SnowFolk2 HayMound1''').items()}

AFLOAT = []             # what models_of found hanging in the air


def sculpted(fam, entry):
    """A model's shape, before anything's painted: (the sculpt, what hangs in the air). In a family made with very few triangles (s.sparing) a part may come out too thin to reach what holds it: then it's brought in, or the model gets a few more sides after all."""
    import mend
    from psxkit import finish, rig
    from psxkit.sculpt import Sculpt
    name, make, texels, o = entry; fine = FINE.get(fam); ways = [o['thrift']] if 'thrift' in o else [fine[1]] + [q for q in (1.0, .6, .30) if q < fine[1]] if fine else [1.0 if fam in LEAN else 0.0]
    for q in ways:
        s = Sculpt(name); bad = []
        s.hewn = o.get('hewn', 0.0 if fine else .026)          # (soft: upholstery and the like, in a family that's otherwise hewn and thrifty)
        s.thrift = q; s.sparing = bool(fine) and q >= 1.0
        make(s)
        rigged(s)
        if any(s.floose) and name not in ('Card',) and fam in ('Town', 'Arch', 'Land', 'Far', 'Castle', 'Fx', 'Room', 'Sight', 'Works', 'Crag'):
            finish.face_out(s, o.get('behind') or shut(fam, name), fam == 'Town')
        if fine and not o.get('loose'):         # (nothing may hang in the air beside the rest of it)
            how = o.get('ground', 'foot'), o.get('fix'); bad = rig.afloat(s, *how, floor=0.0)
            if bad and s.sparing:
                mend.mend(s, *how, 0.0 if how[1] is None and how[0] == 'foot' else None, reach=.03, share=0.0, most=.03); bad = rig.afloat(s, *how, floor=0.0)
        if not bad:
            break
    if q != ways[0]:
        print('  %s/%s: more sides (%.1f)%s' % (fam, name, q, '' if not bad else ', and still not all of a piece'), flush=True)
    return s, bad


def one_model(fam, entry):
    """Makes one of a family's models: (the finished model, what the family's book says of how it moves, what hangs in the air)."""
    from psxkit import finish, rig
    name, make, texels, o = entry; fine = FINE.get(fam)
    s, bad = sculpted(fam, entry)
    if fam in LEAN or fine:
        drop_still(s, o.get('ground', 'foot'))
    if fine:                    # (as many texels as its size deserves: everything equally sharp)
        texels = texels_for(s, min(o.get('dens', fine[0]), fine[0]), texels, fam == 'Hall')
    elif fam in SHARP:          # (what's big needn't be a blur, either)
        texels = texels_for(s, SHARP[fam], texels)
    while True:                 # (a picture as big as asked for, or bigger if its pieces won't fit)
        try:
            m = finish.make(s, texels, o.get('colours', 56 if fine else 40), ground=0.0 if fine and o.get('ground', 'foot') == 'foot' else o.get('ground', 'foot'), reach=o.get('reach')); break
        except ValueError as e:
            if 'do not fit' not in str(e) or texels >= 512:
                raise
            texels = min(512, texels + max(16, texels // 64 * 16)) if fine else texels * 2; fine or print('  %s: a bigger picture, %d' % (name, texels))
    weights(m)
    book = rig.Book(); book.add(name, s, rig.shade_of(m, 0.0) if fine and o.get('ground', 'foot') == 'foot' and o.get('shade', True) else None); return m, book, bad


_TOOLS = {}


def key_of(fam, entry):
    """What a model is made from, in a word: the lines that draw it, the tools they use, what's asked for. The same word: the same model."""
    import ast
    import hashlib
    import inspect
    import re
    import mend
    name, make, texels, o = entry; fn = getattr(make, 'draws', make)

    def tools(mod, seen):
        """A module without its props, and the modules it takes tools from."""
        if mod in _TOOLS:
            return _TOOLS[mod]
        src = open(os.path.join(HERE, mod + '.py')).read(); lines = src.split('\n')
        for n in ast.parse(src).body:
            if isinstance(n, ast.FunctionDef) and any(isinstance(d, ast.Call) and getattr(d.func, 'id', '') == 'prop' for d in n.decorator_list):
                lines[n.decorator_list[0].lineno - 1:n.end_lineno] = [''] * (n.end_lineno - n.decorator_list[0].lineno + 1)
        text = '\n'.join(l for l in lines if l); more = [m for m in re.findall(r'^(?:from|import) (\w+)', src, re.M) if m not in seen and m != 'props' and os.path.exists(os.path.join(HERE, m + '.py'))]; out = text + ''.join(tools(m, seen | {mod, m}) for m in sorted(set(more)))
        _TOOLS[mod] = out; return out
    if not _TOOLS:
        kit = os.path.join(HERE, 'psxkit'); _TOOLS['psxkit'] = ''.join(open(os.path.join(kit, f)).read() for f in sorted(os.listdir(kit)) if f.endswith(('.py', '.c')))
    said = repr((fam, name, texels, sorted((k, v) for k, v in o.items()), FINE.get(fam), fam in LEAN) + ((SHARP[fam],) if fam in SHARP else ())) + inspect.getsource(fn) + str(getattr(make, 'salt', '')) + tools(fn.__module__, {fn.__module__}) + _TOOLS['psxkit'] + inspect.getsource(one_model) + inspect.getsource(sculpted) + inspect.getsource(texels_for) + (''.join(open(os.path.join(HERE, f)).read() for f in ('mend.py', 'mend.c')) if fam in MENDED else '') + (lambda b: repr(b) + inspect.getsource(mend.backed) if b else '')(mend.backs_of(fam, name)); return hashlib.sha1(said.encode()).hexdigest()[:20]


def _kept(fam, entry):
    """Where a finished model is kept."""
    import tempfile
    return os.path.join(tempfile.gettempdir(), 'wizardsvrc_models', fam, entry[0] + '-' + key_of(fam, entry) + '.pkl')


def family_make(names, sheet, part):
    """(a hand of models_of's) makes some of a family's models and keeps them: make Hall Runner0 Runner1..."""
    import pickle
    import props
    global MAKING
    MAKING = fam = names[0]; want = set(names[1:])
    for i, e in enumerate(e for e in props.load()[fam] if e[0] in want):
        path = _kept(fam, e); r = one_model(fam, e); os.makedirs(os.path.dirname(path), exist_ok=True); r[0].object = None          # (its numbers are enough: finish.dress_blend makes the object again)
        with open(path + '.%d' % os.getpid(), 'wb') as f:
            pickle.dump(r, f, 4)
        os.replace(path + '.%d' % os.getpid(), path); (i + 1) % 50 or print('  %d made' % (i + 1), flush=True)


def models_of(fam, entries):
    """Makes a family's models (or some of them): the finished models, and the book of how they move. What a fine family's models come to is kept
    in the temporary folder, so only those whose own lines (or tools) have changed are made again, a few at a time."""
    import pickle
    import subprocess
    from psxkit import rig
    global MAKING
    MAKING = fam; done = []; whole = rig.Book()
    if FINE.get(fam):
        paths = [_kept(fam, e) for e in entries]; todo = [e[0] for e, p in zip(entries, paths) if not os.path.exists(p)]
        if todo:
            n = min(os.cpu_count() or 1, 1 + len(todo) // 4); print('%s: %d of %d models to make' % (fam, len(todo), len(entries)), flush=True)
            if n == 1:
                family_make([fam] + todo, None, '')
            else:
                hands = [subprocess.Popen([sys.executable, os.path.join(HERE, 'build.py'), 'make', fam] + todo[k::n]) for k in range(n)]
                if any([h.wait() for h in hands]):
                    raise SystemExit('Not every model could be made (above).')
    for i, e in enumerate(entries):
        if FINE.get(fam):
            with open(paths[i], 'rb') as f:
                m, book, bad = pickle.load(f)
        else:
            m, book, bad = one_model(fam, e)
        for b in bad:
            print('  AFLOAT %s/%s: %s' % (fam, e[0], b), flush=True)
        AFLOAT.extend((e[0], b) for b in bad); done.append(m); whole.take(book)
    return done, whole


def keep_family(fam, done, book, out, dress=True):
    """Writes a family's models: as few pictures as will hold them all (none over 512), an FBX each, and Rigs.txt if any of them move."""
    from psxkit import finish
    os.makedirs(out, exist_ok=True)
    pages, rest = [], sorted(done, key=lambda m: (-m.image.shape[0], m.name))
    plain = [m for m in rest if m.image.shape[0] == 0]; rest = [m for m in rest if m.image.shape[0]]
    while rest or plain:
        take, sizes = [], []; full = 0
        for m in rest:
            k = m.image.shape[0]
            if full + k * k <= 512 * 512 and finish.places(sizes + [k], 512) is not None:
                take.append(m); sizes.append(k); full += k * k
        ids = {id(m) for m in take}; rest = [m for m in rest if id(m) not in ids]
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
            if dress and not os.environ.get('UNDRESSED'):          # (UNDRESSED=1: while something's being tried, the .blend can wait)
                finish.dress_blend(m, png, at=((k % 12) * 2.5, (k // 12) * 2.5 + i * 24, 0))
    if book.lines:
        book.save(os.path.join(out, 'Rigs.txt'), fam); keep.add('Rigs.txt')
    for f in os.listdir(out):           # what's no longer designed goes
        if f not in keep and not f.endswith('.meta'):
            os.remove(os.path.join(out, f))


def rigged(s):
    """Only the joints a prop was given on purpose (Sculpt.joint) are its rig; whatever hangs on none of them hangs on its root."""
    s.bones = {'Root': (None, (0.0, 0.0, 0.0)), **{b: (p if p in s.rest else 'Root', q) for b, (p, q) in s.bones.items() if b in s.rest}} if s.rest else {}
    if MAKING in MENDED:                 # (and in the old families, whatever stops short of what holds it is brought up to it: mend.py)
        import mend
        import props
        o = next((e[3] for e in props.load()[MAKING] if e[0] == s.name), {}); left = mend.mended(s, MAKING, o)
        if not FINE.get(MAKING):
            AFLOAT.extend((s.name, b) for b in left); [print('  AFLOAT %s/%s: %s' % (MAKING, s.name, b), flush=True) for b in left]
    if MAKING:                           # (and what can be seen from behind gets a back)
        import mend
        mend.backed(s, MAKING)


MAKING = None           # the family being made


def drop_still(s, ground):
    """finish.drop_hidden, for a prop some of which moves: only what keeps still can be shut in for good."""
    from psxkit import finish
    if not s.rest:
        return finish.drop_hidden(s, ground)
    loose = [any(any(b in s.rest for b, x in s.w[i] if x > 1e-4) for i in q) for q in s.f]; keys = ('f', 'fst', 'fmat', 'fdetail', 'fpart', 'fcrease', 'floose'); off = {k: [a for a, l in zip(getattr(s, k), loose) if l] for k in keys}
    for k in keys:
        setattr(s, k, [a for a, l in zip(getattr(s, k), loose) if not l])
    if s.f:
        finish.drop_hidden(s, ground)
    for k in keys:
        setattr(s, k, getattr(s, k) + off[k])


def weights(m):
    """Every corner of a rigged model hangs on something."""
    if m.bones:
        m.w = [[(b if b in m.bones else 'Root', x) for b, x in (m.w[i] if i < len(m.w) else [])] or [('Root', 1.0)] for i in range(len(m.v))]


def texels_for(s, dens, least=16, thin=False):
    """How big a picture gives every painted face 'dens' texels a metre. In the family with hundreds of them (s.sparing's), what's big gets fewer: they share one picture with the building, whose stone has 27."""
    import math
    import numpy as np
    v = np.array(s.v, float); area = 0.0
    for q, mat, det in zip(s.f, s.fmat, s.fdetail):
        if s.paints[mat]['kind'] != 'tile':
            p = v[list(q)]; area += sum(np.linalg.norm(np.cross(p[k] - p[0], p[k + 1] - p[0])) for k in range(1, len(q) - 1)) / 2 * det * det
    if thin and area > 3:
        dens = max(dens * (3 / area) ** .28, min(dens, 20))
    return int(min(512, max(least, 16 * math.ceil(math.sqrt(area * dens * dens / .74) / 16)))) if area else least


HUBS = {1: 'Starfall', 2: 'Archrock', 3: 'Bigdig'}         # each world's town; its streets wear the same picture


def streets_of(world):
    """The streets there's a script for: {zone key: its module's name}."""
    import re
    out = {}
    for f in sorted(os.listdir(HERE)):
        if f.startswith('way_') and f.endswith('.py'):
            m = re.search(r"ways\.Way\('(\w+)',\s*(?:'[^']*'|\"[^\"]*\"),\s*(\d)", open(os.path.join(HERE, f)).read())
            if m and (world is None or int(m.group(2)) == world):
                out[m.group(1)] = f[:-3]
    return out


OWN = {1: 'LanternAtlas'}          # worlds whose town has so much in it that it needs a picture to itself: what their streets' picture is called


def world_atlas(world):
    """The one picture everything painted in a world's town and streets shares (or the town's, and the streets')."""
    import hublay
    town = [os.path.join(hublay.OUT, HUBS[world] + '.txt')]; streets = [os.path.join(hublay.STREETS, k + '.txt') for k in streets_of(world)]
    for name, papers in (((HUBS[world] + 'Atlas', town), (OWN[world], streets)) if world in OWN else ((HUBS[world] + 'Atlas', town + streets),)):
        atlas(world, name, [p for p in papers if os.path.exists(p)])


def atlas(world, name, papers):
    """A picture of everything painted that these papers use, made afresh, and where each page went written back into every one of them."""
    import re
    import numpy as np
    from PIL import Image
    text = {p: open(p).read().split('\n') for p in papers}; fams, once = {}, {}          # (fams: the models each family's called on for; None: all of them)
    for lines in text.values():
        for l in lines:
            if l.startswith('m|'):
                f, m = l[2:].split('|')[0].split('/')
                if fams.setdefault(f, set()) is not None:
                    fams[f].add(m)
            elif l.startswith('u|') and (l != 'u|Dorm' or name == 'DormAtlas'):          # (the dorms' things have a picture to themselves: dorm_sheet)
                fams[l[2:]] = None
            elif l.startswith('t|'):                # (pictures that don't repeat, a school's banner or its carpet, go on it too)
                q = l.split('|')[2]
                if not q.startswith('Rooms/') and Image.open(picture(q)).size != (64, 64):
                    once[q] = True
    pages = {}
    for fam in sorted(fams):
        d = os.path.join(MODELS, fam)
        if os.path.isdir(d):
            every = [f for f in sorted(os.listdir(d)) if f.endswith('.png')]
            if fams[fam] is not None and len(every) > 1:        # (only the pages that somebody here is painted on)
                said = b''.join(open(os.path.join(d, m + '.fbx'), 'rb').read() for m in sorted(fams[fam]) if os.path.exists(os.path.join(d, m + '.fbx'))); every = [f for f in every if re.search(rb'(?<![A-Za-z0-9])' + re.escape(f.encode()), said)]
            pages.update({f[:-4]: os.path.join(d, f) for f in every})
    todo = [(n, Image.open(f).convert('RGBA'), False) for n, f in pages.items()] + [(n, Image.open(picture(n)).convert('RGBA'), True) for n in sorted(once)]; free, spots, cells = [], {}, 0
    for n, im, _ in sorted(todo, key=lambda q: (-max(q[1].size), q[0])):          # (a square of a power of two each, cut out of cells of 512)
        k = 512
        while k // 2 >= max(im.size):
            k //= 2
        c = min((q for q in free if q[2] >= k), key=lambda q: q[2], default=None)
        if c is None:
            c = (0, cells, 512); cells += 1; c = (c[1], (0, 0), 512)
        else:
            free.remove(c)
        cell, (x, y), size = c
        while size > k:
            size //= 2; free += [(cell, (x + size, y), size), (cell, (x, y + size), size), (cell, (x + size, y + size), size)]
        spots[n] = (cell, x, y)
    cols = 8 if cells > 16 else 4; rows = -(-cells // cols); H = 512
    while H < rows * 512:
        H *= 2
    if H > 4096:
        raise SystemExit('%s: %d pages of 512 are more than a picture of 4096 x 4096 holds' % (name, cells))
    A = np.zeros((H, cols * 512, 4), np.uint8); at = []
    for n, im, own in todo:
        a = np.asarray(im).copy(); h, w = a.shape[:2]; cell, x, y = spots[n]; x += cell % cols * 512; y += cell // cols * 512
        if own:             # (its alpha means glow on here, so theirs is only kept where it cuts the cloth's edge)
            a[..., 3] = np.where(a[..., 3] < 128, 0, 255) if a[..., 3].min() < 128 else 255
        A[y:y + h, x:x + w] = a; at.append('a|%s|%d|%d|%d|%d' % (n, x, H - y - h, w, h))          # (Unity counts a picture's rows from the bottom)
    out = os.path.join(MODELS, 'Hubs'); os.makedirs(out, exist_ok=True); Image.fromarray(A).save(os.path.join(out, name + '.png'))
    for p, lines in text.items():
        rest = [l for l in lines[1:] if l[:2] not in ('i|', 'a|')]
        with open(p, 'w', newline='\n') as f:
            f.write('\n'.join(lines[:1] + ['i|%d|%d|%s' % (cols * 512, H, name)] + at + rest))
    print('%s: %d pages in %d cells on %d x %d, for %s' % (name, len(todo), cells, cols * 512, H, ', '.join(os.path.basename(p)[:-4] for p in papers)), flush=True)


def dorm_sheet():
    """The picture everything in the hubs' private rooms wears (Models/Hubs/DormAtlas.png), and where each page of it is (WorldData/Hubs/Dorm.txt)."""
    p = os.path.join(ROOT, 'Assets', 'WizardsVRC', 'WorldData', 'Hubs', 'Dorm.txt')
    with open(p, 'w', newline='\n') as f:
        f.write("# Where the dorms' painted pages are on their own picture. Written by Tools/blender/build.py props Dorm.\nu|Dorm\n")
    atlas(None, 'DormAtlas', [p])


def paper(L, path, also=(), extra=()):
    """Writes a layout's lines. (Where the pages are on the picture is filled in by world_atlas.)"""
    import numpy as np
    from PIL import Image
    cut = {t: int(np.asarray(Image.open(picture(q[0])).convert('RGBA'))[..., 3].min() < 128) for t, q in L.tiles.items()}; lines = L.lines(); lines = lines[:1] + ['u|' + f for f in sorted(also)] + list(extra) + [x + '|%d' % cut[x.split('|')[1]] if x[0] == 't' else x for x in lines[1:]]
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', newline='\n') as f:
        f.write('\n'.join(lines) + '\n')


def family_hubs(names, sheet, part):
    """The hubs laid out: the text the game reads, the one picture its painted pieces share, its map, and (without --part quick) the whole place put together in Blender."""
    import importlib
    import apart
    import clear
    import hublay
    import lay_hang
    import lay_touch
    import props_broad
    import props_caulk
    for name in names or ['Starfall']:
        mod = importlib.import_module('lay_' + name.lower()); L = mod.layout(); clear.tidy_town(L); clear.ways(L); lay_touch.touch(L); lay_hang.hang(L); apart.apart(L); clear.rings(L); props_caulk.put(L); props_broad.dress(L); also = sorted({m.split('/')[0] for m in getattr(mod, 'ALSO', lambda: [])()}); paper(L, os.path.join(hublay.OUT, name + '.txt'), also); world_atlas(next(w for w, n in HUBS.items() if n == name))
        say = '%s: %d pieces of %d kinds, %d marks' % (name, sum(q['k'] == 'm' for q in L.items), len({q['model'] for q in L.items if q['k'] == 'm'}), sum(q['k'] == 'k' for q in L.items))
        try:
            m = importlib.import_module('lay_%s_map' % name.lower())
        except ModuleNotFoundError:
            m = None
        if m:
            lost, missing = m.write(L, os.path.join(ROOT, 'Assets', 'WizardsVRC', 'Editor', 'WorldData', getattr(m, 'FILE', 'WorldDefaults.HubMap.cs'))); say += '; the map: out of reach %s, missing %s' % (lost or 'nothing', missing or 'nothing')
        print(say, flush=True)
        if not sheet and part != 'quick':
            hub_blend(name, L)


def family_streets(names, sheet, part):
    """The streets laid out (way_*.py): each one's ground as models of its own, the text the game reads with its map in it, and its world's shared picture. Nothing's written for one that breaks a rule (ways.Way.check), unless it's --part draft."""
    import importlib
    import apart
    import hublay
    import lay_hang
    import lay_touch
    import props_broad
    import props_caulk
    from props import REGISTRY
    from psxkit import finish
    from psxkit.sculpt import Sculpt
    every = streets_of(None); worlds = set()
    for name in names or list(every):
        w = importlib.import_module(every[name]).layout(); bad = w.check()
        for b in bad:
            print('  %s: %s' % (name, b), flush=True)
        if bad and part != 'draft':
            raise SystemExit('%s breaks %d rules; not written.' % (name, len(bad)))
        lay_touch.leave_out(w.L, lay_touch.touch(w.L, ('Ground', 'Roof', 'Water', 'Bridges')))
        lay_hang.hang(w.L)
        apart.apart(w.L, ('Ground', 'Roof', 'Water', 'Bridges'))
        props_caulk.put(w.L); props_broad.dress(w.L)
        finish.fresh(); out = os.path.join(MODELS, name); os.makedirs(out, exist_ok=True); keep, tris = set(), 0
        for n, make, tx, o in REGISTRY[name]:
            s = Sculpt(n); s.hewn = .026; s.thrift = 1.0; make(s); s.bones = {}
            if not s.f:
                raise SystemExit('%s/%s came out empty' % (name, n))
            m = finish.make(s, 16, 40, ground=None); m.materials = [x if x[0] == '@' else 'Painted' for x in m.materials]; finish.write_fbx(os.path.join(out, n + '.fbx'), m, None); keep.add(n + '.fbx'); tris += m.tris
        for f in os.listdir(out):
            if f not in keep and not (f.endswith('.meta') and f[:-5] in keep):
                os.remove(os.path.join(out, f))
        rows, high, cell, step = w.raster(); extra = ['q|%g|%g' % (cell, step)] + ['r|' + r for r in rows] + ['h|' + ' '.join(map(str, r)) for r in high] + w.chart(); paper(w.L, os.path.join(hublay.STREETS, name + '.txt'), (), extra); worlds.add(w.world)
        print('%s: %d pieces, %d marks, %d fights with %d rings, its ground %d models of %dk triangles' % (name, sum(q['k'] == 'm' for q in w.L.items), sum(q['k'] == 'k' for q in w.L.items), len(w.beats), sum(map(len, w.spots.values())), len(keep), tris // 1000), flush=True)
    for k in sorted(worlds):
        world_atlas(k)


def hub_blend(name, L):
    """The whole hub in one .blend: every piece where it stands (copies share their mesh), a collection for each of its parts."""
    import bpy
    import numpy as np
    from hublay import rot
    from psxkit import finish
    fams = sorted({q['model'].split('/')[0] for q in L.items if q['k'] == 'm'}); finish.fresh(); mesh = {}
    for fam in fams:
        with bpy.data.libraries.load(os.path.join(ART, fam + '.blend'), link=False) as (src, dst):
            want = {q['model'].split('/')[1] for q in L.items if q['k'] == 'm' and q['model'].startswith(fam + '/')}; dst.objects = [o for o in src.objects if o in want]
        for o in dst.objects:
            if o is not None and o.type == 'MESH':
                mesh[fam + '/' + o.name.split('.')[0]] = o.data
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o, do_unlink=True)
    coll = {}; T = finish.TO_BLENDER
    for q in L.items:
        if q['k'] != 'm' or q['model'] not in mesh or 'x' in q['flags']:
            continue
        c = coll.get(q['group'])
        if c is None:
            c = coll[q['group']] = bpy.data.collections.new(q['group']); bpy.context.scene.collection.children.link(c)
        o = bpy.data.objects.new(q['model'].split('/')[1], mesh[q['model']]); M = np.eye(4); M[:3, :3] = T @ rot(q['turn']) @ np.diag(q['scale']) @ T.T; M[:3, 3] = T @ q['pos']; import mathutils; o.matrix_world = mathutils.Matrix(M.tolist()); c.objects.link(o)
    finish.save_blend(os.path.join(ART, 'Hub_%s.blend' % name)); print('Hub_%s.blend: %d objects' % (name, len(bpy.data.objects)), flush=True)


def shut(fam, name):
    """What the game puts behind (or under) a model that's open there: boxes, see finish.face_out."""
    if '_R' in name and fam == 'Town':
        return [((-9, -9, -9), (9, -.35, 9))]
    if '_P' in name or fam in ('Arch', 'Far', 'Castle', 'Fx', 'Room', 'Sight', 'Works', 'Crag') or fam == 'Land' and (name == 'BedTop' or not name.startswith('Bed')):
        return []
    return [((-9, -9, -9), (9, 14, -.02))]


LEAN = ('Starfall', 'Dorm', 'Archrock', 'Bigdig', 'Chasm', 'Keep', 'Pit', 'Fort', 'Siphon', 'Casino', 'Quest', 'Way', 'Spire', 'Dream', 'Place', 'Last', 'Room', 'Green', 'Castle', 'Street', 'Sight', 'Land', 'Crag', 'Ways')          # built by the hundred: no more faces than their size needs, and none nobody can see
MENDED = ('Dorm', 'Room', 'Starfall', 'Archrock', 'Bigdig', 'Green', 'Street', 'Castle', 'Sight', 'Town', 'Land', 'Far', 'Chasm', 'Quest', 'Way', 'Place', 'Fort', 'Keep', 'Pit', 'Casino', 'Siphon', 'Dream', 'Spire')          # nothing of these may hang in the air either: mend.py brings loose parts up to what holds them
FINE = {'Hall': (36, float(os.environ.get('THRIFT', 1.3))), 'Dorm': (48, .30)}          # made to be seen close to: texels a metre, and how thrifty with sides (0: not at all)
SHARP = {'Ways': 9, 'Keep': 12, 'Pit': 11, 'Fort': 11, 'Siphon': 10, 'Casino': 9, 'Spire': 10}          # the least texels a metre anything there has (up to a picture 512 wide)


def family_sprites(names, sheet, part):
    """The sheet of little pictures effects are made of."""
    from psxkit import sprites
    print(sprites.write(ROOT))


FAMILIES = {'make': family_make, 'sprites': family_sprites, 'props': family_props, 'spells': family_spells, 'people': family_people, 'monsters': family_monsters, 'hubs': family_hubs, 'streets': family_streets}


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
    fams = [f for f in FAMILIES if f != 'make'] if what == 'all' else [what]
    for f in fams:
        FAMILIES[f](argv[1:], sheet, part)


if __name__ == '__main__':
    main(sys.argv[1:])
