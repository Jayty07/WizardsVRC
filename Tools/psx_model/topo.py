"""Topology clean-up: fragments, non-manifold edges, small holes, then quadric decimation, edge flips and quad rebuild."""
import numpy as np, heapq
from collections import defaultdict, Counter

def components(nv, faces):
    par = list(range(nv))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for p in faces:
        for q in p[1:]: par[f(q)] = f(p[0])
    return [f(i) for i in range(nv)]

def edge_faces(faces):
    E = defaultdict(list)
    for fi, p in enumerate(faces):
        for j in range(len(p)):
            a, b = p[j], p[(j + 1) % len(p)]
            E[(min(a, b), max(a, b))].append(fi)
    return E

def tri_area_n(V, t):
    n = np.cross(V[t[1]] - V[t[0]], V[t[2]] - V[t[0]]); a = np.linalg.norm(n)
    return a / 2, (n / a if a > 1e-15 else np.zeros(3))

def poly_area(V, p):
    return sum(tri_area_n(V, (p[0], p[j], p[j + 1]))[0] for j in range(1, len(p) - 1))

def clean(V, faces, log):
    V = V.copy(); faces = [list(p) for p in faces]
    # 1. Fragments: small pieces standing clear of everything else (more than 4 cm from any other piece).
    comp = components(len(V), faces)
    members = defaultdict(set)
    for p in faces:
        for i in p: members[comp[i]].add(i)
    big = max(members, key=lambda r: len(members[r]))
    drop = set()
    for r, s in members.items():
        if len(s) > 24 or r == big: continue
        P = V[list(s)]; others = np.array([i for i in range(len(V)) if comp[i] != r and comp[i] not in drop])
        d = np.min(np.linalg.norm(V[others][:, None, :] - P[None], axis=2))
        if d > 0.04:
            drop.add(r); log.append('removed a floating fragment of %d vertices at %s, %.1f cm clear of the body' % (len(s), np.round(P.mean(0), 2).tolist(), d * 100))
    faces = [p for p in faces if comp[p[0]] not in drop]
    # 2. Non-manifold edges: of the faces on such an edge, drop the smallest when it is a triangle that folds back.
    for it in range(5):
        E = edge_faces(faces); bad = [(e, fs) for e, fs in E.items() if len(fs) > 2]
        if not bad: break
        kill = set()
        for e, fs in bad:
            fs = sorted(fs, key=lambda f: poly_area(V, faces[f]))
            kill.add(fs[0])
        log.append('non-manifold edges: %d, removed %d folded faces' % (len(bad), len(kill)))
        faces = [p for k, p in enumerate(faces) if k not in kill]
    # 3. Triangulate (quads come back at the end), dropping degenerate triangles.
    tris = []
    for p in faces:
        if len(p) == 4:
            a, b, c, d = p   # split along the shorter diagonal
            if np.linalg.norm(V[a] - V[c]) <= np.linalg.norm(V[b] - V[d]): tris += [[a, b, c], [a, c, d]]
            else: tris += [[a, b, d], [b, c, d]]
        else:
            for j in range(1, len(p) - 1): tris.append([p[0], p[j], p[j + 1]])
    tris = [t for t in tris if len(set(t)) == 3 and tri_area_n(V, t)[0] > 1e-10]
    # 4. Small holes: boundary loops of up to 12 edges that are roughly flat get a fan of triangles.
    filled = 0
    E = edge_faces(tris)
    nxt = {}
    for e, fs in E.items():
        if len(fs) == 1:
            t = tris[fs[0]]
            for j in range(3):
                a, b = t[j], t[(j + 1) % 3]
                if (min(a, b), max(a, b)) == e: nxt[b] = a     # the hole runs the other way round
    seen = set()
    for s in list(nxt):
        if s in seen: continue
        loop, x = [], s
        while x not in seen and x in nxt:
            seen.add(x); loop.append(x); x = nxt[x]
        if x != s or len(loop) < 3 or len(loop) > 12: continue
        P = V[loop]; c = P.mean(0); u, sv, vt = np.linalg.svd(P - c)
        if sv[2] > 0.3 * max(sv[1], 1e-9): continue
        ci = len(V); V = np.vstack([V, c])
        for j in range(len(loop)): tris.append([loop[j], loop[(j + 1) % len(loop)], ci])
        filled += 1
    log.append('filled %d small holes' % filled)
    return V, tris

# ---------------------------------------------------------------- quadric decimation
def decimate(V, tris, target, keep_small=30, log=None, keep_share=0.6):
    V = [np.array(v, float) for v in V]; T = [list(t) for t in tris]; alive = [True] * len(T)
    vf = defaultdict(set)
    for k, t in enumerate(T):
        for i in t: vf[i].add(k)
    comp = components(len(V), T)
    csize = Counter(comp[t[0]] for t in T)
    # Small pieces (props: bags, scrolls, teeth) keep at least keep_share of their faces, so they stay recognisable;
    # the bulk of the reduction comes off the body.
    floor = {r: (n if n < keep_small else (max(keep_small, int(n * keep_share)) if n < 400 else 0)) for r, n in csize.items()}
    have = dict(csize)
    Q = [np.zeros((4, 4)) for _ in V]
    for t in T:
        a, n = tri_area_n(np.array(V), t) if False else (None, None)
    Varr = np.array(V)
    for t in T:
        a, n = tri_area_n(Varr, t)
        if a <= 0: continue
        d = -n @ Varr[t[0]]; p = np.append(n, d); K = np.outer(p, p) * a
        for i in t: Q[i] += K
    # boundary edges: a stiff plane through the edge, at right angles to the face
    E = edge_faces(T)
    boundary = set()
    for e, fs in E.items():
        if len(fs) == 1:
            boundary.update(e)
            a, n = tri_area_n(Varr, T[fs[0]])
            ed = Varr[e[1]] - Varr[e[0]]; bn = np.cross(ed, n); L = np.linalg.norm(bn)
            if L < 1e-12: continue
            bn /= L; p = np.append(bn, -bn @ Varr[e[0]]); K = np.outer(p, p) * 40.0 * (ed @ ed)
            Q[e[0]] += K; Q[e[1]] += K
    ver = [0] * len(V)
    def cost(a, b):
        q = Q[a] + Q[b]
        cands = [V[a], V[b], (V[a] + V[b]) / 2]
        if not (a in boundary or b in boundary):
            A = q.copy(); A[3] = [0, 0, 0, 1]
            try:
                if abs(np.linalg.det(A)) > 1e-12: cands.append(np.linalg.solve(A, [0, 0, 0, 1])[:3])
            except np.linalg.LinAlgError: pass
        if a in boundary and b not in boundary: cands = [V[a]]
        if b in boundary and a not in boundary: cands = [V[b]]
        best = None
        for p in cands:
            h = np.append(p, 1.0); c = h @ q @ h
            if best is None or c < best[0]: best = (c, p)
        L = np.linalg.norm(V[a] - V[b])
        return best[0] + 1e-4 * L * L, best[1]
    heap = []
    def push(a, b):
        if a == b: return
        c, p = cost(a, b); heapq.heappush(heap, (c, a, b, ver[a], ver[b], tuple(p)))
    edges = set()
    for t in T:
        for j in range(3):
            a, b = t[j], t[(j + 1) % 3]; edges.add((min(a, b), max(a, b)))
    for a, b in edges:
        if csize[comp[a]] >= keep_small: push(a, b)
    count = sum(alive)
    def nbrs(v):
        s = set()
        for k in vf[v]: s.update(T[k])
        s.discard(v); return s
    def min_angle(p0, p1, p2):
        out = 180
        for x, y, z in ((p0, p1, p2), (p1, p2, p0), (p2, p0, p1)):
            u = y - x; w = z - x; nu = np.linalg.norm(u); nw = np.linalg.norm(w)
            if nu < 1e-12 or nw < 1e-12: return 0
            out = min(out, np.degrees(np.arccos(np.clip(u @ w / (nu * nw), -1, 1))))
        return out
    done = 0
    while count > target and heap:
        c, a, b, va, vb, p = heapq.heappop(heap)
        if ver[a] != va or ver[b] != vb or not vf[a] or not vf[b]: continue
        shared = vf[a] & vf[b]
        if not shared: continue
        if have[comp[a]] - len(shared) < floor[comp[a]]: continue
        # link condition: the only common neighbours are the far corners of the shared faces
        common = nbrs(a) & nbrs(b)
        if len(common) != len(shared): continue
        if a in boundary and b in boundary and len(shared) != 1: continue
        p = np.array(p)
        ok = True
        for k in (vf[a] | vf[b]) - shared:
            t = T[k]; old = [V[i] for i in t]; new = [p if i in (a, b) else V[i] for i in t]
            n0 = np.cross(old[1] - old[0], old[2] - old[0]); n1 = np.cross(new[1] - new[0], new[2] - new[0])
            l0, l1 = np.linalg.norm(n0), np.linalg.norm(n1)
            if l1 < 1e-14 or (n0 @ n1) / (l0 * l1 + 1e-18) < 0.3 or min_angle(*new) < 7: ok = False; break
        if not ok: continue
        # collapse b into a
        for k in shared: alive[k] = False; count -= 1
        have[comp[a]] -= len(shared)
        for k in shared:
            for i in T[k]: vf[i].discard(k)
        for k in list(vf[b]):
            T[k] = [a if i == b else i for i in T[k]]; vf[a].add(k)
        vf[b] = set(); V[a] = p; Q[a] = Q[a] + Q[b]
        if b in boundary: boundary.add(a)
        ver[a] += 1; ver[b] += 1; done += 1
        for n in nbrs(a): push(min(a, n), max(a, n))
    Tn = [T[k] for k in range(len(T)) if alive[k]]
    used = sorted(set(i for t in Tn for i in t)); remap = {o: n for n, o in enumerate(used)}
    if log is not None: log.append('decimated %d -> %d triangles (%d collapses)' % (len(tris), len(Tn), done))
    return np.array([V[i] for i in used]), [[remap[i] for i in t] for t in Tn]

# ---------------------------------------------------------------- edge flips and quads
def angles(V, t):
    P = V[t]; out = []
    for j in range(3):
        u = P[(j + 1) % 3] - P[j]; w = P[(j + 2) % 3] - P[j]
        out.append(np.degrees(np.arccos(np.clip(u @ w / (np.linalg.norm(u) * np.linalg.norm(w) + 1e-15), -1, 1))))
    return out

def flip_edges(V, T, max_dihedral=12, log=None):
    flips = 0
    for it in range(6):
        changed = 0
        E = edge_faces(T)
        edges = set(map(tuple, (sorted(map(tuple, [tuple(sorted(e)) for e in E])))))
        for e, fs in list(E.items()):
            if len(fs) != 2: continue
            f1, f2 = fs; t1, t2 = T[f1], T[f2]
            if set(e) - set(t1) or set(e) - set(t2): continue
            a, b = e; c = [i for i in t1 if i not in e][0]; d = [i for i in t2 if i not in e][0]
            if c == d or (min(c, d), max(c, d)) in E: continue
            n1 = tri_area_n(V, t1)[1]; n2 = tri_area_n(V, t2)[1]
            if n1 @ n2 < np.cos(np.radians(max_dihedral)): continue
            # keep orientation: t1 has a->b or b->a
            j = t1.index(a); fwd = t1[(j + 1) % 3] == b
            if fwd: n1t, n2t = [a, d, c], [b, c, d]
            else: n1t, n2t = [b, d, c], [a, c, d]
            if min(angles(V, n1t) + angles(V, n2t)) <= min(angles(V, t1) + angles(V, t2)) + 3: continue
            m1 = tri_area_n(V, n1t)[1]; m2 = tri_area_n(V, n2t)[1]
            if m1 @ n1 < 0.7 or m2 @ n1 < 0.7: continue
            T[f1], T[f2] = n1t, n2t; changed += 1
            E = edge_faces(T)   # (cheap enough at this size)
        flips += changed
        if not changed: break
    if log is not None: log.append('flipped %d edges to remove slivers' % flips)
    return T

def make_quads(V, T, max_dihedral=18, log=None):
    E = edge_faces(T); cand = []
    for e, fs in E.items():
        if len(fs) != 2: continue
        f1, f2 = fs; t1, t2 = T[f1], T[f2]
        a, b = e; c = [i for i in t1 if i not in e][0]; d = [i for i in t2 if i not in e][0]
        n1 = tri_area_n(V, t1)[1]; n2 = tri_area_n(V, t2)[1]
        if n1 @ n2 < np.cos(np.radians(max_dihedral)): continue
        j = t1.index(a)
        q = [a, d, b, c] if t1[(j + 1) % 3] == b else [a, c, b, d]     # in t1's winding
        P = V[q]; ang = []; nn = n1 + n2; nn /= np.linalg.norm(nn); convex = True
        for k in range(4):
            u = P[(k + 1) % 4] - P[k]; w = P[k - 1] - P[k]
            if np.cross(u, w) @ nn <= 0: convex = False
            ang.append(np.degrees(np.arccos(np.clip(u @ w / (np.linalg.norm(u) * np.linalg.norm(w) + 1e-15), -1, 1))))
        if not convex or min(ang) < 35 or max(ang) > 150: continue
        score = sum(abs(x - 90) for x in ang) + (1 - n1 @ n2) * 200
        cand.append((score, f1, f2, q))
    cand.sort(key=lambda x: x[0]); used = set(); quads = []
    for s, f1, f2, q in cand:
        if f1 in used or f2 in used: continue
        used.update((f1, f2)); quads.append(q)
    polys = quads + [T[k] for k in range(len(T)) if k not in used]
    if log is not None: log.append('rebuilt %d quads; %d triangles left over' % (len(quads), len(T) - 2 * len(quads)))
    return polys

def collapse_needles(V, T, min_deg=10, ratio=0.35, log=None):
    """Collapse the short edge of needle triangles (one edge far shorter than the others) where that is safe."""
    V = np.array(V, float); T = [list(t) for t in T]; done = 0
    for it in range(4):
        E = edge_faces(T); bnd = set(i for e, f in E.items() if len(f) == 1 for i in e)
        vf = defaultdict(set)
        for k, t in enumerate(T):
            for i in t: vf[i].add(k)
        dead = set(); moved = set(); changed = 0
        for k, t in enumerate(T):
            if k in dead or any(i in moved for i in t): continue
            ang = angles(V, t)
            if min(ang) >= min_deg: continue
            L = [np.linalg.norm(V[t[(j + 1) % 3]] - V[t[j]]) for j in range(3)]
            j = int(np.argmin(L))
            if L[j] > ratio * max(L): continue
            a, b = t[j], t[(j + 1) % 3]
            if (a in bnd) != (b in bnd): p = V[a] if a in bnd else V[b]
            elif a in bnd and b in bnd and len(E[(min(a, b), max(a, b))]) != 1: continue
            else: p = (V[a] + V[b]) / 2
            shared = vf[a] & vf[b]
            na = set(i for f in vf[a] for i in T[f]) - {a}; nb = set(i for f in vf[b] for i in T[f]) - {b}
            if len(na & nb) != len(shared): continue
            ok = True
            for f in (vf[a] | vf[b]) - shared:
                tt = T[f]; old = V[tt]; new = np.array([p if i in (a, b) else V[i] for i in tt])
                n0 = np.cross(old[1] - old[0], old[2] - old[0]); n1 = np.cross(new[1] - new[0], new[2] - new[0])
                if np.linalg.norm(n1) < 1e-14 or n0 @ n1 <= 0.3 * np.linalg.norm(n0) * np.linalg.norm(n1): ok = False; break
            if not ok: continue
            for f in shared: dead.add(f)
            for f in vf[b] - shared: T[f] = [a if i == b else i for i in T[f]]
            V[a] = p; moved.update(na | nb | {a, b}); changed += 1
        T = [t for k, t in enumerate(T) if k not in dead]
        done += changed
        if not changed: break
    used = sorted(set(i for t in T for i in t)); remap = {o: n for n, o in enumerate(used)}
    if log is not None: log.append('collapsed %d needle triangles' % done)
    return V[used], [[remap[i] for i in t] for t in T]
