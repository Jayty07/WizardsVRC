"""Nothing may hang in the air beside the prop it belongs to. The big old families were drawn part by part, and many a part stops a finger's width short
of what holds it: mend() moves each such part up against its nearest neighbour, the closest first, till all of the prop hangs together. What's too far
off for that (more than a nudge) is left where it is, and named: that wants a person to say what holds it."""
import ctypes
import hashlib
import math
import os
import subprocess
import tempfile

import numpy as np

from psxkit import native, rig

HERE = os.path.dirname(os.path.abspath(__file__)); _lib = None


def lib():
    global _lib
    if _lib is None:
        src = os.path.join(HERE, 'mend.c'); out = os.path.join(tempfile.gettempdir(), 'wizardsvrc_mend_%s.so' % hashlib.md5(open(src, 'rb').read()).hexdigest()[:10])
        if not os.path.exists(out):
            subprocess.check_call(['cc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-w', src, '-o', out + '.%d' % os.getpid(), '-lm']); os.replace(out + '.%d' % os.getpid(), out)
        _lib = ctypes.CDLL(out); _lib.nearest.restype = ctypes.c_float
    return _lib


def nearest(A, B):
    """The shortest way from triangles A to triangles B: (how far, the point on A, the point on B)."""
    a, ap = native._f(A.reshape(-1, 9)); b, bp = native._f(B.reshape(-1, 9)); out = np.zeros(6, np.float32)
    d = lib().nearest(ap, len(a), bp, len(b), out.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), None, None); return float(max(d, 0)) ** .5, out[:3].astype(float), out[3:].astype(float)


def sheet(a, b, at):
    """Two triangles: the flat stretch from corner a to corner b, across the axis 'at'."""
    u, v = [k for k in range(3) if k != at]; c = [list(a), list(a), list(b), list(b)]; c[1][u] = b[u]; c[3][u] = a[u]; return [[c[0], c[1], c[2]], [c[0], c[2], c[3]]]


def stands_on(ground, fix, floor, lo, hi):
    """What's there to hold a prop up besides itself, as triangles: the floor it stands on, the wall it hangs on, the ceiling, or a dorm's whole room."""
    x0, y0, z0 = [float(v) - 1 for v in lo]; x1, y1, z1 = [float(v) + 1 for v in hi]; y = floor if floor is not None else max(0.0, float(lo[1])) if lo[1] < .02 else float(lo[1])
    if fix == 'free' or (fix is None and ground != 'foot'):
        return None
    if fix is None:
        return np.array(sheet((x0, y, z0), (x1, y, z1), 1))
    if fix == 'wall':
        return np.array(sheet((x0, y0, lo[2]), (x1, y1, lo[2]), 2))
    if fix == 'ceiling':
        return np.array(sheet((x0, hi[1], z0), (x1, hi[1], z1), 1))
    if fix == 'dorm':
        X, Z, S, H = 5.2, 9.0, 5.55, 4.7
        return np.array(sheet((-X, 0, 0), (X, 0, S), 1) + sheet((-X, .5, S), (X, .5, Z), 1) + sheet((-X, 0, S), (X, .5, S), 2) + sheet((-X, H, 0), (X, H, Z), 1) + sheet((-X, 0, 0), (-X, H, Z), 0) + sheet((X, 0, 0), (X, H, Z), 0) + sheet((-X, 0, 0), (X, H, 0), 2) + sheet((-X, .5, Z), (X, H, Z), 2))
    raise ValueError(fix)


def passes(P, base, near):
    """Which triangles reach the floor (wall, ceiling, room) that holds them, or stand through it."""
    if base is None:
        return np.zeros(len(P), bool)
    on = np.zeros(len(P), bool)
    for t in base.reshape(-1, 6, 3):
        lo, hi = t.min(0), t.max(0); at = int(np.argmin(hi - lo)); d = P[:, :, at] - lo[at]; c = P.mean(1); inside = np.ones(len(P), bool)
        for k in range(3):
            if k != at:
                inside &= (P[:, :, k].max(1) >= lo[k]) & (P[:, :, k].min(1) <= hi[k])
        on |= inside & (d.min(1) <= near) & (d.max(1) >= -near)
    return on


# What a few props want beyond the usual. reach: how far its loose parts may be moved. tie: what holds them where they are instead: (its paint, how
# thick, how many, straight up/down only). set: it's one part of something bigger, and what it touches is there. fix: what it hangs on.
# stands: it's a scatter of things on the ground, each on its own feet. on: another prop of the family that it always stands with, and may be held by.
WANTS = {
    'Dorm': dict(reach=.28, lie=(.0022, .0018)), 'Dorm/DormFloor': dict(set=True),
    'Room/HeadChair': dict(reach=.14),
    # ---- the smaller families
    **{'Green/' + n: dict(reach=.2) for n in ('HedgeMound', 'BushBloom')}, 'Green/Brackets': dict(fix='wall'), 'Street/OreCart': dict(reach=.15), **{'Castle/' + n: dict(fix='wall') for n in ('HallSide', 'HallFront')}, 'Castle/HallRoof4': dict(set=True), 'Castle/HallRoof2': dict(tie=('tgold', .04, 4)),
    'Castle/SchoolGuard': dict(tie=('gold', .02)), 'Castle/BossTower': dict(reach=.4), 'Sight/PassengerCar': dict(tie=('iron', .05, 4)), **{'Sight/' + n: dict(fix='wall') for n in ('TavernBay', 'DrumBay')}, 'Sight/Stagecoach': dict(tie=('iron', .03, 2)), 'Sight/Marquee': dict(reach=.2),
    'Sight/LuggageCart': dict(reach=.1), 'Far/RuinedTower': dict(stands=True, reach=.5), 'Far/Crag': dict(reach=.5), 'Far/GiantFlower': dict(reach=.4), 'Far/Crane': dict(reach=.4), 'Chasm/Heap': dict(tie=('iron', .07, 2)), 'Town/Kiln_R0': dict(set=True),
    'Town/Rust_U2': dict(tie=('iron', .03, 2, True)), 'Town/Rust_R4': dict(tie=('iron', .06, 4, True)),
    # ---- Starfall
    **{'Starfall/' + n: dict(set=True) for n in ('SeaWall', 'Outer', 'Cliff', 'Limbs', 'CrowNest', 'Proscenium')}, **{'Starfall/' + n: dict(stands=True, reach=.16) for n in ('Meadow', 'Litter', 'RuneRing')},
    'Starfall/Constel': dict(reach=.12, tie=('glow', .007)), 'Starfall/CandleRing': dict(tie=('gold', .007)), 'Starfall/Bough': dict(reach=.3, tie=('tbark', .035)), 'Starfall/SkyEgg': dict(tie=('glow', .005)), 'Starfall/TapBar': dict(tie=('brass', .010, 1, True)), 'Starfall/ChessAir': dict(tie=('gold', .005)),
    'Starfall/Cauldron': dict(reach=.5), 'Starfall/PopTub': dict(reach=.22), 'Starfall/Shards': dict(tie=('gold', .007)), 'Starfall/SkyWhale': dict(reach=.45), 'Starfall/StarDoor': dict(tie=('glow', .005)), 'Starfall/CardStorm': dict(tie=('gold', .004)), 'Starfall/TubBath': dict(reach=.36),
    **{'Starfall/' + n: dict(reach=.2) for n in ('Harp', 'Shaker', 'StarWard', 'WaterCan', 'QuillAir', 'StarSpiral', 'Range', 'Comet', 'DiscoStar', 'BroomSweep', 'PourPot', 'BubbleW', 'Pinball', 'PetHouse', 'GlobeBig')},
    'Starfall/LiftBubble': dict(tie=('gold', .018, 3, True)), 'Starfall/KeepCrown': dict(tie=('gold', .07, 2)), 'Starfall/DormRoof': dict(tie=('gold', .03)), 'Starfall/Headland': dict(reach=.5), 'Starfall/TurretTop': dict(reach=.36), 'Starfall/Balloon': dict(tie=('brass', .03, 4, True)),
    'Starfall/SchoolHeart': dict(reach=.5), 'Starfall/WallBit': dict(fix='wall', reach=.25), 'Starfall/Hang': dict(fix='ceiling', tie=('rope', .007, 1, True)), 'Starfall/BookFlock': dict(tie=('gold', .005)), 'Starfall/Igloo': dict(tie=('iron', .007, 1, True)),
    'Starfall/SkatesAir': dict(tie=('white', .007)), 'Starfall/StoneStack': dict(reach=.4), 'Starfall/DormHouse': dict(reach=.4),
    # ---- Archrock
    **{'Archrock/' + n: dict(set=True) for n in ('Canyon', 'SteamHouse', 'SteamTrim', 'SteamTop', 'WheelFrame', 'Mouth')},
    'Archrock/Proscenium': dict(reach=.36), 'Archrock/HomeArch': dict(reach=.18), 'Archrock/DustDevil': dict(reach=.45), 'Archrock/LooseWand': dict(reach=.25), 'Archrock/TypeCase': dict(reach=.45), 'Archrock/FallsScreen': dict(reach=.3),
    'Archrock/GreatCactus': dict(reach=.22), 'Archrock/HeartCactus': dict(reach=.2), 'Archrock/TicketAir': dict(reach=.12), 'Archrock/WaterTower': dict(tie=('spirit', .014)), 'Archrock/ShoeRing': dict(tie=('spirit', .008)), 'Archrock/CardFlock': dict(tie=('spirit', .007)),
    'Archrock/Carriage': dict(tie=('iron', .016, 2, True)), 'Archrock/Ramada': dict(tie=('iron', .008, 1, True)), 'Archrock/WheelSeat': dict(tie=('iron', .014, 4)), 'Archrock/DarkTable': dict(tie=('wood', .014, 2, True)), 'Archrock/LiftHead': dict(tie=('iron', .035, 2)),
    'Archrock/Stall': dict(tie=('rope', .008, 2, True)), 'Archrock/TownSign': dict(tie=('iron', .010, 2, True)), 'Archrock/RopeDance': dict(tie=('rope', .014)), 'Archrock/SkyLamp': dict(tie=('rope', .005, 2)), 'Archrock/BaitShed': dict(tie=('plank', .03, 2, True)),
    'Archrock/HangLamps': dict(fix='ceiling'), 'Archrock/HayMound': dict(stands=True), 'Archrock/GreatBones': dict(tie=('bone', .09)),
    # ---- Bigdig
    **{'Bigdig/' + n: dict(set=True) for n in ('Cables', 'CogRail', 'CogStay', 'Belts', 'DerrickTop', 'FloorGarden', 'ChainRun', 'WallPipes', 'Doorstep')},
    'Bigdig/Palace': dict(reach=.2), 'Bigdig/Dangle': dict(fix='ceiling', reach=.25, tie=('iron', .012, 1, True)), 'Bigdig/Billboard': dict(tie=('iron', .03, 2)), 'Bigdig/DerrickLeg': dict(tie=('iron', .07)), 'Bigdig/ShopWands': dict(tie=('steel', .05, 2)),
    'Bigdig/FanHouse': dict(tie=('iron', .035)), 'Bigdig/HomeArch': dict(tie=('iron', .05, 2)), 'Bigdig/RimHouse': dict(tie=('iron', .05, 2, True)), 'Bigdig/NestStair': dict(tie=('iron', .03, 1, True)), 'Bigdig/ShopOutfitters': dict(tie=('steel', .16, 4, True)),
    'Bigdig/ShopGlitter': dict(tie=('gold', .16, 4, True)), 'Bigdig/Library': dict(tie=('iron', .03, 1, True)), 'Bigdig/DeepBell': dict(tie=('iron', .05, 1, True)), 'Bigdig/Vendor': dict(reach=.2), 'Bigdig/Walker': dict(tie=('iron', .09, 2)), 'Bigdig/WalkerLeg': dict(tie=('iron', .09, 2)),
    'Bigdig/Dockside': dict(reach=.25), 'Bigdig/SkyTub': dict(tie=('copper', .02, 4, True)), 'Bigdig/Bunk': dict(tie=('steel', .016, 2, True)),
    # ---- the dungeons, and what there is to find on a quest
    'Quest': dict(stands=True, reach=.3, tie=('iron', .010)), 'Way': dict(reach=.25), 'Place/PortalRoom': dict(reach=.3), 'Place/SunkenRing': dict(reach=1.2), 'Place/SeaWall': dict(set=True), 'Place/Moon': dict(set=True),
    'Fort': dict(reach=.36), 'Fort/Stores': dict(reach=.36, tie=('steel', .04, 2, True)),
    'Keep': dict(reach=.36, tie=('iron', .02, 1, True)), 'Keep/Colossus': dict(stands=True, reach=.5), 'Keep/Span': dict(set=True), 'Keep/Rib': dict(tie=('iron', .05, 1, True)),
    'Pit': dict(reach=.36, tie=('iron', .03, 2)), 'Pit/Pool': dict(stands=True, reach=.45), 'Pit/Column': dict(reach=.6),
    'Casino': dict(reach=.3, tie=('gilt', .02, 2)), 'Casino/Fountain': dict(reach=.2, tie=('gilt', .008)),
    'Siphon': dict(reach=.35, tie=('brass', .05, 2)), 'Siphon/Flat': dict(stands=True, reach=.3),
    'Dream': dict(reach=.3, tie=('glow', .012)),
    'Spire': dict(reach=.3, tie=('iron', .03, 2, True)), 'Spire/Set': dict(stands=True, reach=.3, tie=('iron', .03, 2)),
    **{'Spire/Set' + n: dict(on='Room%d' % k) for k, l in enumerate((('Briarwick', 'Snuffer', 'Grell', 'Vesper', 'Roan'), ('BadPenny', 'OldMesquite', 'Juggernaut', 'WardenPrime'), ('Copperjaw', 'DrillmasterVane', 'LieutenantSorrel', 'AgentNightglass'))) for n in l},
}


def wants(fam, name):
    """How to mend a family's prop: its own line in WANTS, or its kind's (the name without its number)."""
    kind = name.rstrip('0123456789'); return {**WANTS.get(fam, {}), **(WANTS['Spire/Set'] if fam == 'Spire' and name.startswith('Set') else {}), **WANTS.get(fam + '/' + kind, {}), **WANTS.get(fam + '/' + name, {})}


_others = {}


def beside(fam, name):
    """What holds a prop up besides itself: whatever WANTS says it's always in ('on'). And what there is to find on a quest is made in parts: what stays where it was (LanternBase), and on it what's there before (Lantern) and after (LanternUsed)."""
    from props import REGISTRY
    from psxkit.sculpt import Sculpt
    base = wants(fam, name).get('on') or (name[:-4] if name.endswith('Used') else name) + 'Base' * (fam == 'Quest' and not name.endswith('Base')); made = next((e for e in REGISTRY[fam] if e[0] == base != name), None)
    if not made:
        return None
    if (fam, base) not in _others:
        s = Sculpt(base); s.thrift = 1.0; made[1](s); mended(s, fam, made[3]); T, _, _ = rig.pieces_of(s); _others[fam, base] = np.array(s.v, float)[T]
    return _others[fam, base]


def tied(sc, part, solid, way, mat, r, n=1, plumb=False, bone=None, far=None):
    """Ties a loose part (its triangles) to what's solid (triangles) with n rods or cords of a paint, from where it's nearest, or spread along it."""
    c = part.reshape(-1, 3); u = way / (np.linalg.norm(way) + 1e-9); ends = []
    if plumb:
        u = np.array([0, math.copysign(1, u[1]), 0.0])
    if n == 1:
        d, p, q = nearest(part, solid); ends = [(p, q)]
    else:
        size = np.ptp(c, axis=0); k = int(np.argmax(size * (1 - abs(u)))); j = [x for x in range(3) if x != k and abs(u[x]) < .8]; j = j[0] if j else (k + 1) % 3; mid = (c.min(0) + c.max(0)) / 2
        for i in range(n):
            t = mid.copy()
            if n <= 3 or size[j] < .3 * size[k]:
                t[k] += size[k] * .74 * ((i + .5) / n - .5) * (1 if n > 2 else 1.1)
            else:
                t[k] += size[k] * .36 * (1 if i % 2 else -1); t[j] += size[j] * .36 * (1 if i // 2 % 2 else -1)
            off = np.linalg.norm((c - t) * (1 - abs(u)), axis=1); near_by = off < off.min() + .06 * float(size.max()) + .01; b = c[near_by]; p = b[int(np.argmax(b @ u))]
            who, hit = native.cast(solid, p[None] + u * 1e-3, u[None], 50.0); hit = float(hit[0]) if who[0] >= 0 else 99.0; d, _, q = nearest(np.array([[p, p, p]]), solid)
            if plumb and 0 < hit < 49 or 0 < hit < d * 1.6:
                q = p + u * (hit + 1e-3)
            ends.append((p, q))
    for p, q in ends:
        w = (q - p) / (np.linalg.norm(q - p) + 1e-9); a = len(sc.v); sc.tube([p - w * min(.012, r), (p + q) / 2, q + w * min(.012, r)], r, mat, n=5 if r < .03 else 7)
        if bone:                    # (one end goes with the part, the other stays where it was)
            for i in range(a, len(sc.v)):
                x = np.asarray(sc.v[i], float); f = float(np.clip((x - p) @ w / max(1e-6, np.linalg.norm(q - p)), 0, 1)); sc.w[i] = [(b, (1 - f) * k) for b, k in bone[0]] + [(b, f * k) for b, k in bone[1]] if f < .999 else list(bone[1])


def mended(sc, fam, o=None):
    """mend, and what WANTS says of this prop. Returns what still hangs, in words."""
    o = o or {}; want = wants(fam, sc.name); said = []
    if want.get('set'):
        return []
    fix = want.get('fix', 'dorm' if fam == 'Dorm' else o.get('fix')); left = mend(sc, 'foot' if want.get('stands') else o.get('ground', 'foot'), fix, 0.0 if want.get('stands') or fam in ('Hall', 'Dorm') and fix is None else None, reach=want.get('reach', .07), most=max(.22, want.get('reach', 0)), tie=want.get('tie'), lie=want.get('lie', (.012, .006)), said=said, on_=beside(fam, sc.name))
    if fix is None and o.get('ground', 'foot') == 'foot' and fam not in ('Green', 'Hall', 'Dorm'):
        nubs(sc)
    return ['%s of %s, %.2f m off, at (%.2f, %.2f, %.2f), %.0f x %.0f x %.0f cm' % ('a piece', '/'.join(m), d, *c, *(z * 100)) for d, c, z, m, w in left]


def mend(sc, ground='foot', fix=None, floor=None, near=.0022, reach=.07, share=.35, most=.22, tie=None, lie=(.012, .006), said=None, on_=None):
    """Closes sc's gaps. reach: the most a part is moved, or this share of its own size if that's more (but never past 'most'); tie: what holds what's further off (see WANTS). on_: the triangles of what it stands with. Returns what's left hanging: (how far off, where, how big, what of, which way)."""
    if not sc.f:
        return []
    T, piece, F = rig.pieces_of(sc); V = np.array(sc.v, float); left = []; moved = 0
    if not len(T):
        return []
    used = V[np.unique(T)]; lo, hi = used.min(0), used.max(0)
    if fix is None and floor is None and lo[1] < -.3:         # (it goes on well below the floor: it isn't standing on it)
        ground = None
    base = stands_on(ground, fix, floor, lo, hi); root = native.touching(V[T], piece, near); mine = root[piece].copy(); on = passes(V[T], base, near + .0008)
    if base is not None and fix is None:
        on |= V[T][:, :, 1].min(1) <= (floor if floor is not None else max(0.0, lo[1])) + .003
    if on_ is not None:
        on |= np.isin(mine, [g for g in np.unique(mine) if nearest(V[T][mine == g], on_)[0] <= near])
    held = set(mine[on].tolist()) or ({int(np.bincount(mine).argmax())} if base is None else set()); HELD = -2; mine[np.isin(mine, list(held))] = HELD; loose = [g for g in np.unique(mine).tolist() if g != HELD]; known = {}
    base = on_ if base is None else base if on_ is None else np.concatenate([base, on_]); solid = lambda: V[T][mine == HELD] if base is None else np.concatenate([V[T][mine == HELD], base])
    while loose:
        P = V[T]; best = None; there = None
        for g in loose:
            if g not in known:
                there = solid() if there is None else there; known[g] = nearest(P[mine == g], there)
            if best is None or known[g][0] < best[0]:
                best = (known[g][0], g)
        d, g = best; a = mine == g; size = float(np.linalg.norm(np.ptp(P[a].reshape(-1, 3), axis=0))); far = min(most, max(reach, share * size)); p, q = known[g][1:]; onto = None
        if d > far and len(loose) > 1:         # (nothing near enough to what's held: does it belong to another loose lot?)
            (e, p2, q2), h = min(((nearest(P[a], P[mine == h]), h) for h in loose if h != g), key=lambda x: x[0][0])
            if e <= far:
                d, p, q, onto = e, p2, q2, h
        if d > far and tie:
            pts = sorted({int(i) for f in F[a] for i in sc.f[f]}); mw = lambda i: list(sc.w[i]) or [('Root', 1.0)]; hold = None
            if sc.rest:
                hv = np.unique(T[mine == HELD]); hold = (mw(pts[int(np.argmin(np.linalg.norm(V[pts] - p, axis=1)))]), mw(int(hv[int(np.argmin(np.linalg.norm(V[hv] - q, axis=1)))])))
            tied(sc, P[a], solid(), q - p, tie[0] if tie[0] in sc.paints else next(m for m in ('iron', 'gold', 'brass', 'dark', 'wood', sc.fmat[F[a][0]]) if m in sc.paints), tie[1], tie[2] if len(tie) > 2 else 1, len(tie) > 3 and tie[3], hold)
            loose.remove(g); known.pop(g); mine[a] = HELD; new = P[a]; moved += 1
            for k in loose:
                n = nearest(P[mine == k], new)
                if k in known and n[0] < known[k][0]:
                    known[k] = n
            continue
        if d > far:
            c = P[a].reshape(-1, 3); left.append((d, c.mean(0), np.ptp(c, axis=0), sorted({sc.fmat[f] for f in F[a]}), q - p)); loose.remove(g); known.pop(g); mine[a] = -1; continue
        if d > 1e-6:
            u = (q - p) / d; thick = float(np.ptp(P[a].reshape(-1, 3) @ u)); go = d + min(.005, thick * .3) if thick > .012 else 0.0 if d <= lie[0] else d - lie[1]        # (a sheet lies on what's under it, a hair off; what's thicker is set in)
            if go:
                there = P[mine == onto] if onto is not None else solid()
                if go > d and nearest(P[a] + u * go, there)[0] > near:          # (corner to corner: any further and it's past it)
                    go = d - .0008
                ids = sorted({int(i) for f in F[a] for i in sc.f[f]} | set(T[a].ravel().tolist())); way = u * go
                for i in ids:
                    sc.v[i] = tuple(float(x) for x in np.asarray(sc.v[i], float) + way)
                V[ids] += way; moved += 1
        loose.remove(g); known.pop(g); mine[a] = HELD if onto is None else onto; new = V[T][a]
        if onto is None:                # (it's held now, and may be the nearest thing to others)
            for k in loose:
                n = nearest(V[T][mine == k], new)
                if k in known and n[0] < known[k][0]:
                    known[k] = n
        else:
            known.pop(onto, None)
    if said is not None:
        said.append(moved)
    return left


def nubs(sc, near=.0035, most=.125, times=16):
    """What touches the floor and nothing else, a finger's or a hand's width beside the rest of its prop (a cart's wheels, a counter's feet, an easel's hind leg), is brought in against it. Returns how many were."""
    done = []
    for _ in range(times):
        T, piece, F = rig.pieces_of(sc); V = np.array(sc.v, float); P = V[T]
        if not len(T):
            break
        mine = native.touching(P, piece, near)[piece]; lots = np.unique(mine)
        if not 1 < len(lots) < 15:
            break
        area = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1); big = max(lots, key=lambda g: area[mine == g].sum()); floor = max(0.0, P[:, :, 1].min()); best = None
        for g in lots:
            a = mine == g; c = P[a].reshape(-1, 3); mid = c.mean(0)
            if g == big or c[:, 1].min() > floor + .03 or any(np.linalg.norm(mid - q) < .2 and n == len(c) for q, n in done):
                continue
            d, p, q = nearest(P[a], P[~a])
            if near < d < (most if np.hypot(*(q - p)[[0, 2]]) > .7 * d else .06 if q[1] > p[1] else 0) and (best is None or d < best[0]):          # (not what lies under something: boots under a bunk stay on the floor)
                best = (d, g, p, q)
        if best is None:
            break
        d, g, p, q = best; a = mine == g; way = (q - p) * (1 + min(.006, .3 * float(np.ptp(P[a].reshape(-1, 3) @ ((q - p) / d)))) / d)
        up = np.hypot(*(q - p)[[0, 2]]) <= .7 * d; way[1] *= up or abs(way[1]) <= .03; ids = sorted({int(i) for f in F[a] for i in sc.f[f]} | set(T[a].ravel().tolist())); foot, tall = float(P[a][:, :, 1].min()), float(np.ptp(P[a][:, :, 1])) + 1e-9
        for i in ids:                       # (a foot that's too short grows)
            w = np.asarray(sc.v[i], float); sc.v[i] = tuple(float(x) for x in w + way * ((w[1] - foot) / tall if up else 1.0))
        done.append((P[a].reshape(-1, 3).mean(0) + way, 3 * int(a.sum())))
    return len(done)


# ------------------------------------------------------------------ backs
_backs = None


def backs_of(fam, name):
    """The places on a model that can be seen from behind somewhere in the world (backs.json: found by looking round every hub from everywhere you can walk): [x, y, z, and the way its face looks]."""
    global _backs
    if _backs is None:
        import json
        p = os.path.join(HERE, 'backs.json'); _backs = json.load(open(p)) if os.path.exists(p) else {}
    return _backs.get(fam + '/' + name, [])


def backed(sc, fam, near=.05, lift=.0016):
    """A face is drawn from its front only: from behind you look straight through it. What can be seen from behind (backs_of), and what goes on smoothly from there, gets a back of its own."""
    want = np.array(backs_of(fam, sc.name), float).reshape(-1, 6)
    if not len(want) or not sc.f:
        return 0
    T, piece, F = rig.pieces_of(sc); V = np.array(sc.v, float); P = V[T]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); l = np.linalg.norm(n, axis=1); ok = l > 1e-9; n[ok] /= l[ok][:, None]; lo, hi = P.min(1) - near, P.max(1) + near; got = set()
    turns = np.array([bool(sc.floose[f]) for f in F])                    # (a loose face may have been turned round after this, last time: finish.face_out)
    for w in want:
        k = np.nonzero(((n @ w[3:] > .86) | turns & (abs(n @ w[3:]) > .86)) & (lo <= w[:3]).all(1) & (hi >= w[:3]).all(1) & (abs(((w[:3] - P[:, 0]) * n).sum(1)) < near))[0]
        if len(k):
            d = [nearest(np.array([[w[:3]] * 3]), P[i][None])[0] for i in k]; best = min(d); got |= {int(F[i]) for i, x in zip(k, d) if x < min(near, best + .004)}
    if not got:
        return 0
    # (and on to what lies beside it, as far as it goes on smoothly)
    tri = {}; at = {}
    for i, f in enumerate(F):
        tri.setdefault(int(f), []).append(i)
        for v in T[i]:
            at.setdefault(int(v), set()).add(int(f))
    N = {f: (lambda q: q / (np.linalg.norm(q) + 1e-12))(sum(n[i] * l[i] for i in k)) for f, k in tri.items()}; todo = list(got)
    while todo:
        f = todo.pop(); C = {int(v) for i in tri[f] for v in T[i]}
        for g in {g for v in C for g in at[v]} - got:
            if sc.fmat[g] == sc.fmat[f] and N[g] @ N[f] > .80 and len(C & {int(v) for i in tri[g] for v in T[i]}) > 1:
                got.add(g); todo.append(g)
    round_ = lambda q: list(q)[:1] + list(q)[:0:-1]                    # (from the same corner: a bent quad's back has to fold along the same diagonal as its front, or they go through each other)
    for mat in sorted({sc.fmat[f] for f in got}):
        fs = sorted(f for f in got if sc.fmat[f] == mat); ids = sorted({int(i) for f in fs for i in sc.f[f]}); new = {i: k for k, i in enumerate(ids)}; out = np.zeros((len(ids), 3))
        for f in fs:
            for i in sc.f[f]:
                out[new[int(i)]] += N[f]
        out /= np.linalg.norm(out, axis=1)[:, None] + 1e-12; m = sc._m[-1]; sc._m[-1] = np.eye(4); base = sc.mesh(V[ids] - out * lift, [tuple(new[int(i)] for i in round_(sc.f[f])) for f in fs], mat, st=[round_(sc.fst[f]) for f in fs], orient=False); sc._m[-1] = m
        for f in fs + list(range(len(sc.f) - len(fs), len(sc.f))):              # (both its sides are there now: neither's to be turned, and the new one's to stay)
            sc.floose[f] = False if f in got else None
        for i, k in new.items():
            sc.w[base + k] = list(sc.w[i])
    return len(got)
