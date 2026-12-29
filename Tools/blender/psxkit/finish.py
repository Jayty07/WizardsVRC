"""Turns a Sculpt into a finished model: Blender cleans it up and unwraps it, paint.py paints it, the colours are cut down to
a PlayStation palette, and it goes out as an FBX (fbxout.py) with a .blend beside it to edit by hand.
"""
import math
import os

import numpy as np
from PIL import Image

import bpy
import bmesh

from . import fbxout, native, paint

TO_BLENDER = np.array([[-1.0, 0, 0], [0, 0, -1.0], [0, 1.0, 0]])        # the game's axes -> Blender's (right-handed, Z up)


def other_way(totals):
    """Corner order of the mirrored faces: Blender's copy of a face goes round the other way (its corner k is our last - k)."""
    out, at = [], 0
    for n in totals:
        out += list(range(at + n - 1, at - 1, -1)); at += n
    return np.array(out)


class Model:
    """A finished model: points, faces, a normal and a uv for every corner, bones and weights, and its picture."""


def fresh():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def _blender_mesh(name, v, f):
    me = bpy.data.meshes.new(name)
    # (mirrored into Blender's hand, so the faces go round the other way to stay outside out)
    me.from_pydata((v @ TO_BLENDER.T).tolist(), [], [q[::-1] for q in f])
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def _polys(sc):
    """Faces of three or four corners (Blender cuts anything bigger), with their paints and st."""
    v = np.array(sc.v, float)
    polys, st, src = [], [], []
    from mathutils.geometry import tessellate_polygon
    from mathutils import Vector
    for i, q in enumerate(sc.f):
        if len(q) <= 4:
            polys.append(q); st.append(sc.fst[i]); src.append(i)
            continue
        n = np.zeros(3)
        c = v[list(q)].mean(0)
        for k in range(len(q)):
            n += np.cross(v[q[k]] - c, v[q[(k + 1) % len(q)]] - c)
        for a, b, d in tessellate_polygon([[Vector(v[p]) for p in q]]):
            t = (a, b, d)
            if np.dot(np.cross(v[q[b]] - v[q[a]], v[q[d]] - v[q[a]]), n) < 0:
                t = (a, d, b)
            polys.append(tuple(q[x] for x in t)); st.append([sc.fst[i][x] for x in t]); src.append(i)
    return v, polys, st, np.array(src)


def face_out(sc, behind=(), corners=False):
    """Turns every loose face (Sculpt.mesh with orient=False) towards whichever of its sides is more open to the sky.
    behind: boxes (low corner, high corner) of what the game puts there, which count as solid. corners: asks near each corner of a face too, not only in its middle (a roof's may lie under a dormer)."""
    loose = [i for i, on in enumerate(sc.floose) if on]
    if not loose:
        return
    v = np.array(sc.v, float); tris = [v[[q[0], q[k], q[k + 1]]] for q in sc.f for k in range(1, len(q) - 1)]
    for a, b in behind:
        c = np.array([[(b if i >> k & 1 else a)[k] for k in range(3)] for i in range(8)], float)
        tris += [c[list(t)] for t in ((0, 1, 3), (0, 3, 2), (4, 5, 7), (4, 7, 6), (0, 1, 5), (0, 5, 4), (2, 3, 7), (2, 7, 6), (0, 2, 6), (0, 6, 4), (1, 3, 7), (1, 7, 5))]
    P, N, own = [], [], []
    for j, i in enumerate(loose):
        p = v[list(sc.f[i])]; n = np.zeros(3)
        for k in range(1, len(p) - 1):
            n += np.cross(p[k] - p[0], p[k + 1] - p[0])
        n /= np.linalg.norm(n) + 1e-12; c = p.mean(0)
        for q in [c] + ([c + (x - c) * .82 for x in p] if corners else []):
            P += [q + n * .012, q - n * .012]; N += [n, -n]; own.append(j)
    each = native.open_sky(np.array(tris), np.array(P), np.array(N), 64, 40.0, None).reshape(-1, 2); sky = np.zeros((len(loose), 2)); np.add.at(sky, own, each); sky /= np.bincount(own)[:, None]
    for i, (front, back) in zip(loose, sky):
        if back > front + .02:
            sc.f[i] = sc.f[i][::-1]; sc.fst[i] = list(sc.fst[i])[::-1]


def drop_hidden(sc, ground='foot', rays=220, most=9.0):
    """Leaves out what nobody can ever see: faces shut in by the rest of the model, and the undersides of what stands on the ground. (Nothing that is bigger than 'most': you can be inside that.)
    A loose face (Sculpt.mesh with orient=False) that only shows from behind was made the wrong way round: that one's turned, not dropped.
    One that's marked None instead of loose has been seen in the game (mend.backed): it stays whatever this makes of it."""
    v = np.array(sc.v, float); used = v[sorted({i for q in sc.f for i in q})]
    if not len(used) or np.ptp(used, axis=0).max() > most:
        return 0
    foot = used[:, 1].min() if ground == 'foot' else None; tris, P, N, own = [], [], [], []; sure = [on is None for on in sc.floose]
    for i, q in enumerate(sc.f):
        for k in range(1, len(q) - 1):
            t = v[[q[0], q[k], q[k + 1]]]; n = np.cross(t[1] - t[0], t[2] - t[0]); l = np.linalg.norm(n); tris.append(t)
            if l < 1e-12:
                continue
            n = n / l; at = [(1 / 3, 1 / 3, 1 / 3), (.86, .07, .07), (.07, .86, .07), (.07, .07, .86)]
            for a in range(3):              # (a big one may show by no more than a strip along one of its sides)
                e = np.linalg.norm(t[a] - t[a - 1]); m = min(10, int(e / .22)); d = min(.2, .03 * e / l)
                for u in (np.arange(m) + .5) / max(m, 1) if m > 2 else ():
                    x = [0.0] * 3; x[a], x[a - 1], x[a - 2] = u * (1 - d), (1 - u) * (1 - d), d; at.append(x)
            for w in at:
                P.append(np.array(w) @ t); N.append(n); own.append(i)
    T, P, N, own = np.array(tris), np.array(P), np.array(N), np.array(own); floor = foot if foot is None else foot - .002
    seen = np.zeros(len(sc.f)); np.maximum.at(seen, own, np.asarray(native.escapes(T, P + N * .0015, N, rays, floor)))
    lost = np.array([bool(on) and not seen[i] for i, on in enumerate(sc.floose)]); at = np.nonzero(lost[own])[0] if len(own) else []
    if len(at):
        back = np.zeros(len(sc.f)); np.maximum.at(back, own[at], np.asarray(native.escapes(T, P[at] - N[at] * .0015, -N[at], rays, floor)))
        for i in np.nonzero(back > rays * .03)[0]:
            sc.f[i] = sc.f[i][::-1]; sc.fst[i] = list(sc.fst[i])[::-1]; seen[i] = 1
    keep = [i for i in range(len(sc.f)) if seen[i] > 0 or sure[i]]; gone = len(sc.f) - len(keep)
    if gone and keep:
        for k in ('f', 'fst', 'fmat', 'fdetail', 'fpart', 'fcrease', 'floose'):
            a = getattr(sc, k); setattr(sc, k, [a[i] for i in keep])
    return gone


def same_spot(v, near=1.5e-4):
    """Which corners are in the same place: a number for each, the same for those that are."""
    from scipy.spatial import cKDTree
    v = np.array(v, float).reshape(-1, 3); up = np.arange(len(v))
    for a, b in cKDTree(v).query_pairs(near, output_type='ndarray') if len(v) else ():
        while up[a] != a:
            a = up[a]
        while up[b] != b:
            b = up[b]
        up[max(a, b)] = min(a, b)
    for k in range(len(up)):
        up[k] = up[up[k]]
    return up.tolist()


def part_flats(sc, times=4):
    """Parts them where two pieces have a face in the same plane, one over the other: drawn, they'd flicker through each other. The one in front (the smaller, if neither is)
    comes out a few millimetres, with whatever's flat round it in its own piece. Returns how many faces moved."""
    moved = set()
    for _ in range(times):
        v, polys, _st, src = _polys(sc)
        if not len(polys):
            break
        tri = [(q[0], q[k], q[k + 1]) for q in polys for k in range(1, len(q) - 1)]; of = [src[i] for i, q in enumerate(polys) for k in range(1, len(q) - 1)]; T = v[np.array(tri)]; span = float(np.ptp(v[np.unique(np.array(tri))], axis=0).max())
        lift = float(np.clip(.0040 + .0006 * span, .0040, .010)); pair, got = native.flats(T, lift * .7, least=min(1e-4, 2e-5 * max(1.0, span))); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); area = np.linalg.norm(n, axis=1); n /= area[:, None] + 1e-15
        if not len(pair):
            break
        N, A = {}, {}
        for t, i in enumerate(of):
            N[i] = N.get(i, 0) + n[t] * area[t]; A[i] = A.get(i, 0) + area[t] / 2
        N = {i: q / (np.linalg.norm(q) + 1e-15) for i, q in N.items()}; at_, sheet, group = {}, {}, []
        for i, q in enumerate(sc.f):
            for p in q:
                at_.setdefault(p, []).append(i)
        spot = same_spot(sc.v); beside = {}                 # (faces drawn one by one don't share their corners: they're known by where those are)
        for i in N:
            q = [spot[p] for p in sc.f[i]]; [beside.setdefault(e, []).append(i) for e in zip(q, q[1:] + q[:1])]

        def flat(i):
            """The faces of its piece that lie flat with it, corner to corner."""
            if i not in sheet:
                k, todo = len(group), [i]; group.append([]); sheet[i] = k; o = v[sc.f[i][0]]
                while todo:
                    j = todo.pop(); group[k].append(j)
                    c = [spot[p] for p in sc.f[j]]
                    for m in [m for p in sc.f[j] for m in at_[p]] + [m for e in zip(c[1:] + c[:1], c) for m in beside.get(e, ())]:
                        if m not in sheet and m in N and N[m] @ N[i] > .9995 and abs((v[sc.f[m][0]] - o) @ N[i]) < 6e-4 and all(abs((v[x] - o) @ N[i]) < 6e-4 for x in sc.f[m]):
                            sheet[m] = k; todo.append(m)
            return sheet[i]
        over = {}
        for (a, b), g in zip(pair, got):
            a, b, d = flat(of[a]), flat(of[b]), g[1]
            if a != b:
                if a > b:
                    a, b, d = b, a, -d
                e = over.setdefault((a, b), [0.0, 0.0]); e[0] += g[0]; e[1] += g[0] * d
        if not over:
            break
        size = [sum(A[i] for i in q) for q in group]; way, off = [], np.zeros(len(group))
        for (a, b), (w, d) in sorted(over.items()):
            d /= w; way.append((b, a, d) if d > 3e-4 or abs(d) <= 3e-4 and (size[b], -b) < (size[a], -a) else (a, b, -d))
        for _i in range(12):
            still = True
            for f, b, d in way:
                need = lift - (d + off[f] - off[b])
                if need > 1e-5 and off[f] < 6 * lift:
                    off[f] += need; still = False
            if still:
                break
        shift = {}
        for k, q in enumerate(group):
            if off[k] > 0:
                for i in q:
                    moved.add(i)
                    for p in sc.f[i]:
                        shift.setdefault(p, {})[k] = N[q[0]] * off[k]
        own = set(shift); there = {}
        for p, k in enumerate(spot):
            there.setdefault(k, []).append(p)
        for p, by in [(p, dict(q)) for p, q in shift.items()]:          # (what meets it at that corner without sharing it comes along, or there'd be a slit between them: all but what lies in the same plane)
            for m in there[spot[p]]:
                if m not in own:
                    for k, w in by.items():
                        u = w / (np.linalg.norm(w) + 1e-15)
                        if all(i not in N or abs(N[i] @ u) < .9995 for i in at_.get(m, ())):
                            shift.setdefault(m, {}).setdefault(k, w)
        for p, by in shift.items():
            d = np.zeros(3)
            for w in by.values():                           # (a corner of two that move goes out with both, but only once the same way)
                l = np.linalg.norm(w); have = d @ w / l; d = d + w * max(0.0, 1 - have / l) if l > 0 else d
            sc.v[p] = np.array(sc.v[p], float) + d
    return len(moved)


def grid(v, polys, st, src, which, step):
    """Cuts the big faces of 'which' into pieces no longer than step, so light can be laid on them corner by corner."""
    V = [tuple(p) for p in v]; at = {}
    out, ost, osrc, owhich = [], [], [], []

    def point(p):
        k = tuple(np.round(p, 5))
        if k not in at:
            at[k] = len(V); V.append(tuple(p))
        return at[k]
    for q, s, i, w in zip(polys, st, src, which):
        p = np.array([v[k] for k in q], float); e = [np.linalg.norm(p[k] - p[(k + 1) % len(q)]) for k in range(len(q))]
        if not w or max(e) <= step:
            out.append(q); ost.append(s); osrc.append(i); owhich.append(w); continue
        if len(q) == 4:
            a, b = max(1, math.ceil(max(e[0], e[2]) / step - 1e-6)), max(1, math.ceil(max(e[1], e[3]) / step - 1e-6))
            P = [[(p[0] * (1 - x / a) + p[1] * x / a) * (1 - y / b) + (p[3] * (1 - x / a) + p[2] * x / a) * y / b for x in range(a + 1)] for y in range(b + 1)]
            c = np.array([list(k)[:2] for k in s], float); S = [[tuple((c[0] * (1 - x / a) + c[1] * x / a) * (1 - y / b) + (c[3] * (1 - x / a) + c[2] * x / a) * y / b) for x in range(a + 1)] for y in range(b + 1)]
            for y in range(b):
                for x in range(a):
                    out.append(tuple(point(P[yy][xx]) for yy, xx in ((y, x), (y, x + 1), (y + 1, x + 1), (y + 1, x)))); ost.append([S[yy][xx] for yy, xx in ((y, x), (y, x + 1), (y + 1, x + 1), (y + 1, x))]); osrc.append(i); owhich.append(w)
        else:
            todo = [p]
            while todo:
                t = todo.pop(); e = [np.linalg.norm(t[k] - t[(k + 1) % 3]) for k in range(3)]; k = int(np.argmax(e))
                if e[k] <= step * 1.35:
                    out.append(tuple(point(x) for x in t)); ost.append(s[:3]); osrc.append(i); owhich.append(w); continue
                m = (t[k] + t[(k + 1) % 3]) / 2
                todo += [np.array([t[k], m, t[(k + 2) % 3]]), np.array([m, t[(k + 1) % 3], t[(k + 2) % 3]])]
    return np.array(V), out, ost, np.array(osrc), np.array(owhich)


SHADE = np.array([0.40, 0.33, 0.56])        # what a tiled wall's corners fall to in the deepest shade (of its own colour)


def shaded(M, v, polys, un, tris, part, which, foot, reach):
    """The light baked into the corners of the parts that wear the game's own tiles: dark in the nooks and at the foot."""
    col = np.ones((sum(len(q) for q in polys), 3))
    k = 0; pts, nor, at, ys = [], [], [], []
    for i, q in enumerate(polys):
        if which[i]:
            p = v[list(q)]; c = p.mean(0)
            for j in range(len(q)):
                pts.append(p[j] * .93 + c * .07 + un[i] * .004); nor.append(un[i]); at.append(k + j); ys.append(p[j][1])
        k += len(q)
    if not pts:
        return col
    ao = native.open_sky(tris, np.array(pts), np.array(nor), 48, reach, foot)
    ao = np.clip(ao * 1.12, 0, 1) ** 1.15
    low = np.clip((np.array(ys) - (foot if foot is not None else -1e9)) / 1.6, 0, 1)
    tone = 1 + .05 * np.sin(np.array(at) * 0 + np.concatenate([[part[i] * 2.4] * len(q) for i, q in enumerate(polys) if which[i]]))
    c = SHADE + (1 - SHADE) * ao[:, None]
    c = c * (np.array([.80, .77, .82]) + np.array([.20, .23, .18]) * low[:, None]) * tone[:, None]
    col[np.array(at)] = np.clip(c, 0, 1)
    return col


def lamplit(sc, col, at, nor, tris):
    """The light of a place's own lamps, laid into its corners: sc.lamps, each (where, colour, strength, reach), in the dark of
    sc.gloom. What's big enough casts a shadow. (A corner can only be darkened from what the game's light gives it: fully lit is 1.)"""
    L = np.tile(np.array(getattr(sc, 'gloom', (.40, .36, .48)), float), (len(at), 1)); big = tris[np.linalg.norm(np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]), axis=1) > .12]; a, u, w = big[:, 0], big[:, 1] - big[:, 0], big[:, 2] - big[:, 0]
    for pos, colour, strength, reach in sc.lamps:
        d = np.array(pos, float) - at; r = np.linalg.norm(d, axis=1); f = np.clip(1 - r / reach, 0, 1) ** 1.6 * strength * (.30 + .70 * np.clip((nor * d).sum(1) / np.maximum(r, 1e-6), 0, 1)); on = np.nonzero(f > .01)[0]
        for k in range(0, len(on), 512):
            i = on[k:k + 512]; o = at[i] + nor[i] * .05 + d[i] * .03; e = d[i] * .90; h = np.cross(e[:, None], w[None]); det = (u[None] * h).sum(2); ok = np.abs(det) > 1e-9; inv = np.where(ok, 1 / np.where(ok, det, 1), 0); s = o[:, None] - a[None]; p = (s * h).sum(2) * inv; q = np.cross(s, np.broadcast_to(u[None], s.shape)); g = (e[:, None] * q).sum(2) * inv; z = (w[None] * q).sum(2) * inv
            f[i] *= 1 - (ok & (p > 0) & (g > 0) & (p + g < 1) & (z > .01) & (z < 1)).any(1)
        L += f[:, None] * np.array(colour, float)
    return np.clip(col * np.clip(L, 0, 1), 0, 1)


def face_normals(v, polys):
    out = np.zeros((len(polys), 3))
    for i, q in enumerate(polys):
        p = v[list(q)]
        n = np.cross(p[2] - p[0], p[(3 if len(q) == 4 else 0)] - p[1]) if len(q) == 4 else np.cross(p[1] - p[0], p[2] - p[0])
        out[i] = n
    return out


def corner_normals(v, polys, crease, part):
    fn = face_normals(v, polys)
    ln = np.linalg.norm(fn, axis=1); un = fn / np.maximum(ln, 1e-12)[:, None]
    at = {}
    for i, q in enumerate(polys):
        for p in q:
            at.setdefault(p, []).append(i)
    out = []
    for i, q in enumerate(polys):
        c = math.cos(math.radians(crease[i]))
        for p in q:
            n = np.zeros(3)
            for j in at[p]:
                if j == i or np.dot(un[i], un[j]) > c:
                    n += fn[j]
            m = np.linalg.norm(n)
            out.append(n / m if m > 1e-12 else un[i])
    return np.array(out), un


def unwrap(ob, detail, size):
    """Blender's own unwrapping (flat charts), each at the size its paint asked for; then laid out to the texel by native.pack,
    so no chart ever samples its neighbour. Returns a uv for every corner."""
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects:
        o.select_set(False)
    ob.select_set(True)
    ob.data.uv_layers.new(name='UVMap')
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.0, area_weight=0.7, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode='OBJECT')
    me = ob.data
    nf = len(me.polygons)
    uv = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2).astype(float)
    start = np.zeros(nf, np.int32); total = np.zeros(nf, np.int32); area = np.zeros(nf, np.float32); vi = np.zeros(len(me.loops), np.int32)
    me.polygons.foreach_get('loop_start', start); me.polygons.foreach_get('loop_total', total); me.polygons.foreach_get('area', area)
    me.loops.foreach_get('vertex_index', vi)
    # charts: faces joined through an edge whose two ends agree in uv
    parent = list(range(nf))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]; a = parent[a]
        return a
    q = np.round(uv, 5)
    keys = [(int(vi[i]), float(q[i, 0]), float(q[i, 1])) for i in range(len(vi))]
    seen = {}
    for i in range(nf):
        s, n = int(start[i]), int(total[i])
        for k in range(n):
            a, b = keys[s + k], keys[s + (k + 1) % n]
            key = (a, b) if a < b else (b, a)
            if key in seen:
                parent[find(i)] = find(seen[key])
            else:
                seen[key] = i
    root = np.array([find(i) for i in range(nf)])
    _, chart = np.unique(root, return_inverse=True)
    nc = chart.max() + 1
    loop_face = np.repeat(np.arange(nf), total)
    order = np.argsort(chart[loop_face], kind='stable')
    cuts = np.split(order, np.cumsum(np.bincount(chart[loop_face]))[:-1])
    x, y = uv[:, 0], uv[:, 1]
    fa = np.zeros(nf)
    for i in range(nf):
        s = slice(start[i], start[i] + total[i])
        fa[i] = 0.5 * abs(np.dot(x[s], np.roll(y[s], -1)) - np.dot(y[s], np.roll(x[s], -1)))
    tris = [(start[i], start[i] + k, start[i] + k + 1) for i in range(nf) for k in range(1, total[i] - 1)]
    tf = np.repeat(np.arange(nf), total - 2)
    grow = float(np.sqrt(area.sum() / max(1e-12, fa.sum())))
    for c in range(nc):
        fs = chart == c
        ls = cuts[c]
        a3, a2 = area[fs].sum(), fa[fs].sum()
        k = math.sqrt(a3 / a2) if a2 > 1e-12 else grow
        k = min(k, grow * 4) * float((detail[fs] * area[fs]).sum() / max(a3, 1e-12))
        p = (uv[ls] - uv[ls].mean(0)) * k
        best = None
        for deg in range(0, 90, 6):                 # turned to sit squarest
            r = math.radians(deg); R = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
            w = np.ptp(p @ R, axis=0)
            if best is None or w[0] * w[1] < best[0]:
                best = (w[0] * w[1], R)
        uv[ls] = p @ best[1]
    lo = np.array([uv[cuts[c]].min(0) for c in range(nc)])
    T = uv[np.array(tris)]
    ink = float(np.abs(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]) if False else ((T[:, 1, 0] - T[:, 0, 0]) * (T[:, 2, 1] - T[:, 0, 1]) - (T[:, 1, 1] - T[:, 0, 1]) * (T[:, 2, 0] - T[:, 0, 0]))).sum() / 2)
    scale, place = native.pack(T, chart[tf], nc, size, math.sqrt(0.92 * size * size / max(ink, 1e-12)))
    if scale <= 0:
        raise ValueError('%s: %d charts do not fit a %d texture' % (ob.name, nc, size))
    out = np.zeros_like(uv)
    for c in range(nc):
        ls = cuts[c]
        p = (uv[ls] - lo[c]) * scale
        if place[c, 2]:
            p = p[:, ::-1]
        out[ls] = (p + place[c, :2]) / size
    me.uv_layers.active.data.foreach_set('uv', out.astype(np.float32).reshape(-1))
    return out


def quantise(rgb, mask, colours):
    """The commonest look of a PlayStation picture: few colours, each one of the machine's 32768."""
    img = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
    if mask.sum() == 0:
        return np.asarray(img)
    px = np.asarray(img)[mask]
    strip = Image.fromarray(px.reshape(-1, 1, 3))
    pal = strip.quantize(colours, method=Image.Quantize.MEDIANCUT, kmeans=3, dither=Image.Dither.NONE)
    p = np.array(pal.getpalette()[:colours * 3], np.uint8).reshape(-1, 3)
    p = (np.round(p / 255 * 31) / 31 * 255).astype(np.uint8)
    out = np.asarray(img).copy()
    out[mask] = p[np.asarray(pal).reshape(-1)]
    return out


def aired(M, sc, v, T, t, b, n, ao, rays, reach, foot, poses):
    """The open sky each texel has over how it's held as well as how it was modelled: the mean of the lighter half of them, so that what an arm covers
    only while it hangs isn't painted in its shade for good (a dozen looks a pose: there are several, and it's their mean). poses: [(where its joints are, {joint: (turn, place, size)})], in the game's space."""
    k = getattr(sc, 'size', 1.0); f = np.array([-1.0, 1.0, -1.0]) if getattr(sc, 'about', False) else np.ones(3); g = v * f * k; n0 = n * f; by = {}; sky = [ao]
    for i, ws in enumerate(M.w):
        for j, x in ws:
            by.setdefault(j, ([], []))[0].append(i); by[j][1].append(x)
    by = {j: (np.array(i), np.array(x, float)[:, None]) for j, (i, x) in by.items()}
    for at, pose in poses:
        q = np.zeros_like(g); turn = np.zeros((len(g), 3, 3))
        for j, (i, x) in by.items():
            R, O, S = pose[j] if j + 'At' not in pose else (np.eye(3), at[j], 1.0)                   # (what's kept to one side stays there: it's nobody's shade)
            q[i] += x * (((g[i] - at[j]) * S) @ np.asarray(R).T + O); turn[i] += x[:, :, None] * R
        p = (q[T][t] * b[:, :, None]).sum(1); m = np.einsum('nij,nj->ni', (turn[T][t] * b[:, :, None, None]).sum(1), n0); m /= np.linalg.norm(m, axis=1)[:, None] + 1e-12
        sky.append(native.open_sky(q[T], p, m, 12, reach * k, foot * k if foot is not None and q[:, 1].min() > foot * k - .03 else None))
    sky = np.sort(np.array(sky), 0); return sky[len(sky) // 2:].mean(0)


def make(sc, size=128, colours=48, rays=28, reach=None, ground='foot', keep_blend=True, poses=None):
    """sc -> Model. size: texture size in texels (w and h). ground: 'foot' = it stands on its lowest point, None = it hangs. poses: how else it's held (aired)."""
    part_flats(sc); v, polys, st, src = _polys(sc)
    names = list(sc.paints)
    tiled = np.array([sc.paints[sc.fmat[i]]['kind'] == 'tile' for i in src])
    if tiled.any():
        v, polys, st, src, tiled = grid(v, polys, st, src, tiled, getattr(sc, 'step', 2.4))
    mat = np.array([names.index(sc.fmat[i]) for i in src])
    det = np.array([sc.fdetail[i] for i in src], float)
    if tiled.any():             # only what is painted needs a place on the picture
        uv = np.zeros((sum(len(q) for q in polys), 2)); own = [i for i in range(len(polys)) if not tiled[i]]
        if own:
            tmp = _blender_mesh(sc.name, v, [polys[i] for i in own])
            corner = np.repeat(~tiled, [len(q) for q in polys])
            uv[corner] = unwrap(tmp, det[own], size)[other_way([len(polys[i]) for i in own])]
            bpy.data.objects.remove(tmp, do_unlink=True)
        else:
            size = 0
        corner = np.repeat(~tiled, [len(q) for q in polys]); uv[~corner] = np.concatenate([np.array(q, float) for q in st])[~corner]      # (a banner's picture; most tiles go by where they stand)
        ob = _blender_mesh(sc.name, v, polys); ob.data.uv_layers.new(name='UVMap')
    else:
        ob = _blender_mesh(sc.name, v, polys)
        uv = unwrap(ob, det, size)[other_way([len(q) for q in polys])]
    M = Model()
    M.name, M.v, M.polys, M.uv = sc.name, v, polys, uv.astype(float)
    M.corners = np.repeat(~tiled, [len(q) for q in polys])
    M.w = sc.w if sc.bones else None
    M.bones = dict(sc.bones)
    M.normals, un = corner_normals(v, polys, [sc.fcrease[i] for i in src], src)
    M.colors = None
    # ---- triangles, for painting and drawing
    starts = np.concatenate([[0], np.cumsum([len(q) for q in polys])])
    tc, tf = [], []
    for i, q in enumerate(polys):
        for k in range(1, len(q) - 1):
            tc.append((starts[i], starts[i] + k, starts[i] + k + 1)); tf.append(i)
    tc, tf = np.array(tc), np.array(tf)
    corner_v = np.concatenate([list(q) for q in polys]).astype(int)
    P = v[corner_v][tc]
    M.tri_corner, M.tri_face, M.corner_v = tc, tf, corner_v
    span = np.ptp(v, axis=0)
    if reach is None:
        reach = float(np.clip(np.max(span) * 0.3, 0.12, 2.5))
    foot = v[:, 1].min() if ground == 'foot' else ground
    if tiled.any():
        M.colors = shaded(M, v, polys, un, P, np.array([sc.fpart[i] for i in src]), tiled, foot, reach)
    if getattr(sc, 'lamps', None):
        M.colors = lamplit(sc, np.ones((len(corner_v), 3)) if M.colors is None else M.colors, v[corner_v], M.normals, P)
    M.tris = len(tc)
    slot_of = [sc.slots.get(names[k], 'Painted') for k in mat]
    if size == 0:               # nothing painted: no picture at all
        M.image, M.fill = np.zeros((0, 0, 4), np.uint8), 0.0
        turn_(M, sc, ob)
        M.materials = sorted(set(slot_of)); M.mat = np.array([M.materials.index(s) for s in slot_of])
        if keep_blend:
            M.object = ob
        else:
            bpy.data.objects.remove(ob, do_unlink=True)
        return M
    # ---- worn edges and creases: how sharply each edge turns (a face's inner diagonal doesn't count)
    edge = {}
    for i, q in enumerate(polys):
        for k in range(len(q)):
            edge.setdefault(frozenset((q[k], q[(k + 1) % len(q)])), []).append(i)
    cen = np.array([v[list(q)].mean(0) for q in polys])

    def turn(i, a, b):
        fs = edge.get(frozenset((a, b)))
        if fs is None:
            return 0.0
        o = [j for j in fs if j != i]
        if not o:
            return 0.35
        j = o[0]
        s = 1 - float(np.dot(un[i], un[j]))
        if s < 0.24:
            return 0.0
        side = float(np.dot(cen[j] - cen[i], un[i]))
        return min(1.0, 0.2 + s * 0.8) * (1 if side < 0 else -0.8)
    sharp = np.array([[turn(tf[t], corner_v[tc[t][(k + 1) % 3]], corner_v[tc[t][(k + 2) % 3]]) for k in range(3)] for t in range(len(tc))])
    # ---- the texels
    w = h = size
    ptc = tc[~tiled[tf]]; pick = np.nonzero(~tiled[tf])[0]        # (the triangles on the picture)
    tid, bary = native.lay_out((uv[ptc] * [w, h]), w, h, 0.95)
    tid = np.where(tid >= 0, pick[np.maximum(tid, 0)], -1)
    m = tid >= 0
    t, b = tid[m], np.clip(bary[m], 0, 1); b /= b.sum(1)[:, None]
    P_ = (P[t] * b[:, :, None]).sum(1)
    N_ = (M.normals[tc][t] * b[:, :, None]).sum(1); N_ /= np.linalg.norm(N_, axis=1)[:, None] + 1e-12
    sts = np.concatenate([np.array(s, float) for s in st])
    st_ = (sts[tc][t] * b[:, :, None]).sum(1)
    ao = native.open_sky(P, P_ + 0.0, un[tf[t]] * 0.6 + N_ * 0.4, rays, reach, foot)
    if poses and M.w:
        ao = aired(M, sc, v, corner_v[tc], t, b, un[tf[t]] * 0.6 + N_ * 0.4, ao, rays, reach, foot, poses)
    tri = P[t]
    a2 = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    e = np.zeros(len(t))
    texel = math.sqrt(max(1e-12, float(np.linalg.norm(np.cross(P[pick][:, 1] - P[pick][:, 0], P[pick][:, 2] - P[pick][:, 0]), axis=1).sum() / 2)) / max(1, m.sum()))
    wid = max(texel * 1.25, float(np.max(span)) * 0.007)
    for k in range(3):
        ln = np.linalg.norm(tri[:, (k + 2) % 3] - tri[:, (k + 1) % 3], axis=1)
        d = np.clip(bary[m][:, k], 0, None) * a2 / np.maximum(ln, 1e-9)
        f = np.clip(1.35 - d / wid, 0, 1) * sharp[t, k]
        e = np.where(np.abs(f) > np.abs(e), f, e)
    T = paint.Texels(P=P_, N=N_, st=st_, ao=ao, edge=e, face=un[tf[t]], fid=src[tf[t]].astype(float), mat=mat[tf[t]],
                     rgb=np.zeros((len(t), 3)), glow=np.zeros(len(t)))
    paint.paint(T, sc.paints, names)
    for fn in sc.decals:
        fn(T, names)
    rgb = np.zeros((h, w, 3)); glow = np.zeros((h, w)); mask = m.reshape(h, w)
    rgb.reshape(-1, 3)[m] = np.clip(T.rgb, 0, 1); glow.reshape(-1)[m] = np.clip(T.glow, 0, 1)
    px = quantise(rgb, mask, colours)
    g = (np.round(glow * 7) / 7 * 255).astype(np.uint8)
    # run the painted edges out over the empty texels, so nothing dark shows at a seam
    have = mask.copy(); px = px.copy()
    for _ in range(4):
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            sh = np.roll(np.roll(have, dy, 0), dx, 1); take = sh & ~have
            px[take] = np.roll(np.roll(px, dy, 0), dx, 1)[take]; g[take] = np.roll(np.roll(g, dy, 0), dx, 1)[take]
            have |= take
    px[~have] = px[mask].mean(0).astype(np.uint8) if mask.any() else 128
    M.image = np.dstack([px, 255 - g])[::-1]            # (row 0 at the top, as pictures are kept)
    M.fill = float(mask.mean())
    # ---- material slots: the painted sheet, and one for each part the game colours itself
    turn_(M, sc, ob)
    M.materials = sorted(set(slot_of), key=lambda s: (s != 'Painted', s))
    M.mat = np.array([M.materials.index(s) for s in slot_of])
    if keep_blend:
        M.object = ob
    else:
        bpy.data.objects.remove(ob, do_unlink=True)
    return M


def turn_(M, sc, ob):
    """Sizes and turns the finished model as the game wants it (sc.size, sc.about = half a turn), painting and all."""
    k = getattr(sc, 'size', 1.0)
    f = np.array([-1.0, 1.0, -1.0]) if getattr(sc, 'about', False) else np.ones(3)
    if k == 1.0 and f[0] > 0:
        return
    M.v = M.v * f * k
    M.normals = M.normals * f
    M.bones = {b: (p, np.array(q) * f * k) for b, (p, q) in M.bones.items()}
    ob.data.vertices.foreach_set('co', (M.v @ TO_BLENDER.T).astype(np.float32).reshape(-1))


def save_png(path, image):
    Image.fromarray(image, 'RGBA').save(path)


def places(sizes, page, cell=16):
    """Where squares of these sizes (texels, multiples of cell) go on a page: [(x, y)], or None if they don't fit."""
    n = page // cell
    taken = np.zeros((n, n), bool)
    out = {}
    for i in sorted(range(len(sizes)), key=lambda i: -sizes[i]):
        k = sizes[i] // cell
        spot = next(((x, y) for y in range(n - k + 1) for x in range(n - k + 1) if not taken[y:y + k, x:x + k].any()), None)
        if spot is None:
            return None
        x, y = spot
        taken[y:y + k, x:x + k] = True
        out[i] = (x * cell, y * cell)
    return [out[i] for i in range(len(sizes))]


def pack_page(models, page):
    """Puts several models' pictures on one sheet (page x page texels) and moves their uvs there. Returns the sheet."""
    sheet = np.zeros((page, page, 4), np.uint8); sheet[..., 3] = 255
    for m, (x, y) in zip(models, places([m.image.shape[0] for m in models], page)):
        s = m.image.shape[0]
        sheet[y:y + s, x:x + s] = m.image
        there = np.stack([(x + m.uv[:, 0] * s) / page, 1 - (y + (1 - m.uv[:, 1]) * s) / page], 1)
        own = getattr(m, 'corners', None)       # (corners that wear one of the game's own pictures keep their place on it)
        m.uv = there if own is None else np.where(own[:, None], there, m.uv)
    for m in models:
        m.image = sheet
    return sheet


def page_size(models):
    """The smallest page (a power of two) that holds them; None if 512 doesn't."""
    p = 64
    while p <= 512:
        if places([m.image.shape[0] for m in models], p) is not None:
            return p
        p *= 2
    return None


def write_fbx(path, m, texture):
    return fbxout.write(path, m.name, [dict(name=m.name + '_Mesh' if m.bones else m.name, v=m.v, polys=m.polys, normals=m.normals, uv=m.uv, mat=m.mat,
                                            colors=m.colors, materials=m.materials, texture=texture, w=m.w if m.bones else None)], m.bones or None)


def dress_blend(m, png, at=(0, 0, 0)):
    """The model in the open .blend as you'd want to find it: textured, weighted, with its armature."""
    ob = getattr(m, 'object', None) or _blender_mesh(m.name, m.v, m.polys)          # (one that was made earlier and kept has only its numbers)
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name='UVMap')
    me.uv_layers.active.data.foreach_set('uv', np.asarray(m.uv, np.float32)[other_way([len(q) for q in m.polys])].reshape(-1))
    for i, s in enumerate(m.materials):
        key = os.path.basename(png) + ':' + s
        bm = bpy.data.materials.get(key)
        if bm is None:
            bm = bpy.data.materials.new(key)
            if hasattr(bm, 'use_nodes') and bm.node_tree is None:
                bm.use_nodes = True
            nt = bm.node_tree
            tex = nt.nodes.new('ShaderNodeTexImage')
            if os.path.exists(png):         # (a family that only wears the game's tiles has no picture)
                tex.image = bpy.data.images.load(png, check_existing=True)
            tex.interpolation = 'Closest'
            bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
            if bsdf is None:
                bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
                out = nt.nodes.new('ShaderNodeOutputMaterial')
                nt.links.new(bsdf.outputs[0], out.inputs[0])
            bsdf.inputs['Roughness'].default_value = 1.0
            nt.links.new(tex.outputs[0], bsdf.inputs['Base Color'])
        me.materials.append(bm)
    me.polygons.foreach_set('material_index', m.mat.astype(np.int32))
    if m.bones:
        arm = bpy.data.armatures.new(m.name + '_Rig')
        ao = bpy.data.objects.new(m.name + '_Rig', arm)
        bpy.context.scene.collection.objects.link(ao)
        bpy.context.view_layer.objects.active = ao
        bpy.ops.object.mode_set(mode='EDIT')
        eb = {}
        for b, (parent, p) in m.bones.items():
            e = arm.edit_bones.new(b)
            e.head = TO_BLENDER @ np.array(p); e.tail = np.array(e.head) + [0, 0, 0.12]
            if parent:
                e.parent = eb[parent]
            eb[b] = e
        bpy.ops.object.mode_set(mode='OBJECT')
        for b in m.bones:
            vg = ob.vertex_groups.new(name=b)
            by = {}
            for i, ws in enumerate(m.w):
                for bb, x in ws:
                    if bb == b and x > 1e-4:
                        by.setdefault(round(x, 3), []).append(i)
            for x, ii in by.items():
                vg.add(ii, x, 'REPLACE')
        ob.parent = ao
        md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = ao
        ao.location = at
    else:
        ob.location = at
    return ob


def save_blend(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    for im in bpy.data.images:
        if im.filepath and not im.packed_file:
            im.pack()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True)
