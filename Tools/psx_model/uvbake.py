"""New UV atlas (planar charts, packed) and a bake of the original 4K texture onto it, then PSX treatment."""
import numpy as np, cv2
from collections import defaultdict
from scipy.spatial import cKDTree
from topo import edge_faces, components

def face_normal(V, p):
    n = np.zeros(3)
    for j in range(1, len(p) - 1): n += np.cross(V[p[j]] - V[p[0]], V[p[j + 1]] - V[p[0]])
    a = np.linalg.norm(n); return n / a if a > 0 else n, a / 2

def charts(V, polys, cone=55):
    N, A = zip(*[face_normal(V, p) for p in polys]); N = np.array(N); A = np.array(A)
    E = edge_faces(polys); adj = defaultdict(list)
    for e, fs in E.items():
        if len(fs) == 2: adj[fs[0]].append(fs[1]); adj[fs[1]].append(fs[0])
    label = -np.ones(len(polys), int); out = []
    cosl = np.cos(np.radians(cone))
    for seed in np.argsort(-A):
        if label[seed] >= 0: continue
        cid = len(out); members = [seed]; label[seed] = cid; nsum = N[seed] * A[seed]; front = [seed]
        while front:
            f = front.pop()
            for g in adj[f]:
                if label[g] >= 0: continue
                navg = nsum / (np.linalg.norm(nsum) + 1e-12)
                if N[g] @ navg < cosl or N[g] @ N[f] < 0.2: continue
                label[g] = cid; members.append(g); nsum += N[g] * A[g]; front.append(g)
        out.append(members)
    return out, N, A

def project(V, polys, members, N, A):
    n = sum(N[f] * A[f] for f in members); n /= np.linalg.norm(n) + 1e-12
    vs = sorted(set(i for f in members for i in polys[f]))
    P = V[vs]; c = P.mean(0)
    u = np.cross(n, [0, 0, 1.0]) if abs(n[2]) < 0.9 else np.cross(n, [1.0, 0, 0]); u /= np.linalg.norm(u); w = np.cross(n, u)
    Q = np.stack([(P - c) @ u, (P - c) @ w], 1)
    # turn so the long side lies along u (packing likes it)
    ev, evec = np.linalg.eigh(np.cov(Q.T) + 1e-12 * np.eye(2)); d = evec[:, 1]
    R = np.array([[d[0], d[1]], [-d[1], d[0]]]); Q = Q @ R.T
    return dict(zip(vs, Q)), n

def overlaps(polys, members, uv):
    """True if the chart's projected faces overlap or flip."""
    tris = [(p[0], p[j], p[j + 1]) for f in members for p in [polys[f]] for j in range(1, len(p) - 1)]
    cr2 = lambda p, q: p[0] * q[1] - p[1] * q[0]
    sgn = [cr2(uv[b] - uv[a], uv[c] - uv[a]) for a, b, c in tris]
    if min(sgn) * max(sgn) < 0 or min(abs(s) for s in sgn) < 1e-12: return True
    Q = np.array(list(uv.values())); lo = Q.min(0); hi = Q.max(0); span = max((hi - lo).max(), 1e-9)
    res = 128; cnt = np.zeros((res, res), np.int32)
    gy, gx = np.mgrid[0:res, 0:res] + 0.5
    for a, b, c in tris:   # pixel centres strictly inside each triangle (shared edges don't count twice)
        p = (np.array([uv[a], uv[b], uv[c]]) - lo) / span * res
        x0, y0 = np.floor(p.min(0)).astype(int); x1, y1 = np.ceil(p.max(0)).astype(int)
        X = gx[max(0, y0):y1, max(0, x0):x1]; Y = gy[max(0, y0):y1, max(0, x0):x1]
        d = (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (p[1, 1] - p[0, 1])
        if abs(d) < 1e-12: continue
        w1 = ((X - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[2, 0] - p[0, 0]) * (Y - p[0, 1])) / d
        w2 = ((p[1, 0] - p[0, 0]) * (Y - p[0, 1]) - (X - p[0, 0]) * (p[1, 1] - p[0, 1])) / d
        cnt[max(0, y0):y1, max(0, x0):x1] += ((w1 > 1e-4) & (w2 > 1e-4) & (1 - w1 - w2 > 1e-4)).astype(np.int32)
    return (cnt > 1).sum() > 0.02 * (cnt > 0).sum() + 2

def build_charts(V, polys):
    out = []
    queue = [(m, 55) for m in charts(V, polys)[0]]
    N, A = zip(*[face_normal(V, p) for p in polys]); N = np.array(N); A = np.array(A)
    while queue:
        members, cone = queue.pop()
        uv, n = project(V, polys, members, N, A)
        if len(members) > 1 and overlaps(polys, members, uv):
            if cone <= 15:
                queue += [([f], 15) for f in members]     # (last resort: a chart a face)
                continue
            sub, _, _ = charts(V, [polys[f] for f in members], cone=cone - 15)
            if len(sub) == 1:   # the tighter cone took them all again: halve it by distance from the seed instead
                k = len(members) // 2; sub = [list(range(k)), list(range(k, len(members)))]
            queue += [([members[k] for k in s], cone - 15) for s in sub]
            continue
        out.append((members, uv, n))
    return out

def pack(chart_list, density, size, pad):
    """Shelf-pack the charts' rectangles at 'density' texels per metre (per chart multiplier in c[3]). Returns placements or None."""
    rects = []
    for k, (members, uv, n, mult) in enumerate(chart_list):
        Q = np.array(list(uv.values())); lo = Q.min(0); wh = (Q.max(0) - lo) * density * mult
        w, h = int(np.ceil(wh[0])) + 2 * pad, int(np.ceil(wh[1])) + 2 * pad
        rot = h > w
        if rot: w, h = h, w
        rects.append((h, w, k, rot, lo))
    rects.sort(key=lambda r: -r[0])
    x = y = shelf = 0; place = {}
    for h, w, k, rot, lo in rects:
        if w > size: return None
        if x + w > size: x = 0; y += shelf; shelf = 0
        if y + h > size: return None
        place[k] = (x + pad, y + pad, rot, lo); x += w; shelf = max(shelf, h)
    return place

def closest_on_tris(P, A, B, C):
    """Closest points on triangles (A,B,C arrays, one per query) to points P; returns barycentrics (u,v,w) and distance."""
    ab = B - A; ac = C - A; ap = P - A
    d1 = (ab * ap).sum(1); d2 = (ac * ap).sum(1)
    bp = P - B; d3 = (ab * bp).sum(1); d4 = (ac * bp).sum(1)
    cp = P - C; d5 = (ab * cp).sum(1); d6 = (ac * cp).sum(1)
    va = d3 * d6 - d5 * d4; vb = d5 * d2 - d1 * d6; vc = d1 * d4 - d3 * d2
    n = len(P); bary = np.zeros((n, 3))
    denom = va + vb + vc; denom = np.where(np.abs(denom) < 1e-30, 1e-30, denom)
    v = vb / denom; w = vc / denom; bary[:] = np.stack([1 - v - w, v, w], 1)
    # regions
    m = (d1 <= 0) & (d2 <= 0); bary[m] = [1, 0, 0]
    m2 = (d3 >= 0) & (d4 <= d3) & ~m; bary[m2] = [0, 1, 0]
    m3 = (d6 >= 0) & (d5 <= d6) & ~m & ~m2; bary[m3] = [0, 0, 1]
    m4 = (vc <= 0) & (d1 >= 0) & (d3 <= 0) & ~m & ~m2 & ~m3
    t = d1 / np.where(d1 - d3 == 0, 1e-30, d1 - d3); bary[m4] = np.stack([1 - t, t, 0 * t], 1)[m4]
    m5 = (vb <= 0) & (d2 >= 0) & (d6 <= 0) & ~m & ~m2 & ~m3 & ~m4
    t = d2 / np.where(d2 - d6 == 0, 1e-30, d2 - d6); bary[m5] = np.stack([1 - t, 0 * t, t], 1)[m5]
    m6 = (va <= 0) & ((d4 - d3) >= 0) & ((d5 - d6) >= 0) & ~m & ~m2 & ~m3 & ~m4 & ~m5
    t = (d4 - d3) / np.where((d4 - d3) + (d5 - d6) == 0, 1e-30, (d4 - d3) + (d5 - d6)); bary[m6] = np.stack([0 * t, 1 - t, t], 1)[m6]
    Q = bary[:, :1] * A + bary[:, 1:2] * B + bary[:, 2:3] * C
    return bary, np.linalg.norm(P - Q, axis=1)

# ---------------------------------------------------------------- conformal (LSCM) charts
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import lsqr

def tris_of_faces(polys, members):
    return [(polys[f][0], polys[f][j], polys[f][j + 1]) for f in members for j in range(1, len(polys[f]) - 1)]

def lscm(V, tris):
    vs = sorted(set(i for t in tris for i in t)); idx = {v: k for k, v in enumerate(vs)}; n = len(vs)
    rows, cols, vals = [], [], []; r = 0
    for (a, b, c) in tris:
        p0, p1, p2 = V[a], V[b], V[c]
        e1 = p1 - p0; e2 = p2 - p0; L1 = np.linalg.norm(e1)
        if L1 < 1e-12: continue
        x = e1 / L1; nn = np.cross(e1, e2); A2 = np.linalg.norm(nn)
        if A2 < 1e-14: continue
        y = np.cross(nn / A2, x)
        q = [0j, complex(L1, 0), complex(e2 @ x, e2 @ y)]
        s = 1 / np.sqrt(A2)
        W = [(q[2] - q[1]) * s, (q[0] - q[2]) * s, (q[1] - q[0]) * s]
        for m, v in enumerate((a, b, c)):
            k = idx[v]
            # real part row r: Wr*x - Wi*y ; imaginary row r+1: Wi*x + Wr*y
            rows += [r, r, r + 1, r + 1]; cols += [k, n + k, k, n + k]; vals += [W[m].real, -W[m].imag, W[m].imag, W[m].real]
        r += 2
    # pin the two vertices farthest apart
    P = V[vs]; i0 = int(np.argmax(np.linalg.norm(P - P.mean(0), axis=1))); i1 = int(np.argmax(np.linalg.norm(P - P[i0], axis=1)))
    M = coo_matrix((vals, (rows, cols)), shape=(r, 2 * n)).tocsc()
    pinned = {i0: (0.0, 0.0), i1: (np.linalg.norm(P[i1] - P[i0]), 0.0)}
    free = [k for k in range(2 * n) if (k % n) not in pinned]
    xp = np.zeros(2 * n)
    for k, (u, v) in pinned.items(): xp[k] = u; xp[n + k] = v
    rhs = -(M @ xp)
    sol = lsqr(M[:, free], rhs, atol=1e-12, btol=1e-12, iter_lim=20000)[0]
    xp[free] = sol
    return {v: np.array([xp[idx[v]], xp[n + idx[v]]]) for v in vs}

def chart_ok(V, polys, members, uv, max_stretch=3.0):
    tris = tris_of_faces(polys, members)
    cr2 = lambda p, q: p[0] * q[1] - p[1] * q[0]
    a2 = np.array([cr2(uv[b] - uv[a], uv[c] - uv[a]) for a, b, c in tris])
    a3 = np.array([np.linalg.norm(np.cross(V[b] - V[a], V[c] - V[a])) for a, b, c in tris])
    if a2.min() * a2.max() < 0 or np.abs(a2).min() < 1e-14: return False
    ratio = np.abs(a2) / np.maximum(a3, 1e-14); ratio /= np.median(ratio)
    if ratio.max() > max_stretch or ratio.min() < 1 / max_stretch: return False
    return not overlaps(polys, members, uv)

def grow_smooth(V, polys, faces, max_dihedral=60):
    """Split 'faces' into regions joined across edges bent less than max_dihedral."""
    N = np.array([face_normal(V, polys[f])[0] for f in faces]); pos = {f: k for k, f in enumerate(faces)}
    E = edge_faces([polys[f] for f in faces]); adj = defaultdict(list); c = np.cos(np.radians(max_dihedral))
    for e, fs in E.items():
        if len(fs) == 2 and N[fs[0]] @ N[fs[1]] >= c: adj[fs[0]].append(fs[1]); adj[fs[1]].append(fs[0])
    seen = set(); out = []
    for s in range(len(faces)):
        if s in seen: continue
        st = [s]; comp = []
        while st:
            x = st.pop()
            if x in seen: continue
            seen.add(x); comp.append(faces[x]); st += adj[x]
        out.append(comp)
    return out

def bisect(V, polys, members):
    """Split a chart in two by the way its faces face (2-means on normals): a tube splits lengthwise into two halves,
    which unfold; a cap splits across. Each half may come out in more than one piece."""
    N = np.array([face_normal(V, polys[f])[0] * max(face_normal(V, polys[f])[1], 1e-9) for f in members])
    U = N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-15)
    i0 = int(np.argmin(U @ U.mean(0))); i1 = int(np.argmin(U @ U[i0]))
    c0, c1 = U[i0].copy(), U[i1].copy()
    for _ in range(12):
        lab = (U @ c1) > (U @ c0)
        if lab.all() or (~lab).all(): break
        c0 = N[~lab].sum(0); c0 /= np.linalg.norm(c0) + 1e-15; c1 = N[lab].sum(0); c1 /= np.linalg.norm(c1) + 1e-15
    if lab.all() or (~lab).all():   # all facing one way: halve by position instead
        C = np.array([V[polys[f]].mean(0) for f in members]); ax = np.linalg.svd(C - C.mean(0))[2][0]; lab = (C - C.mean(0)) @ ax > 0
    out = []
    for part in ([members[k] for k in range(len(members)) if not lab[k]], [members[k] for k in range(len(members)) if lab[k]]):
        if part: out += grow_smooth(V, polys, part, 180)
    return out

def build_lscm_charts(V, polys, max_dihedral=60, max_stretch=3.0):
    queue = grow_smooth(V, polys, list(range(len(polys))), max_dihedral); out = []
    while queue:
        members = queue.pop()
        uv = lscm(V, tris_of_faces(polys, members)) if len(members) > 1 else None
        if uv is None or len(members) == 1:
            N, A = face_normal(V, polys[members[0]]); uvp, n = project(V, polys, members, np.array([N]) if False else {members[0]: N}, {members[0]: A})
            out.append((members, uvp)); continue
        if chart_ok(V, polys, members, uv, max_stretch): out.append((members, uv)); continue
        queue += bisect(V, polys, members)
    return out

def merge_charts(V, polys, charts_in, max_stretch=3.5, rounds=4):
    """Greedily join neighbouring charts (longest shared seam first) wherever the joined chart still unfolds cleanly."""
    ch = [list(m) for m, uv in charts_in]; uvs = [uv for m, uv in charts_in]
    for _ in range(rounds):
        owner = {}
        for k, m in enumerate(ch):
            for f in m: owner[f] = k
        E = edge_faces(polys); seam = defaultdict(float)
        for e, fs in E.items():
            if len(fs) == 2 and owner[fs[0]] != owner[fs[1]]:
                a, b = sorted((owner[fs[0]], owner[fs[1]])); seam[(a, b)] += np.linalg.norm(V[e[0]] - V[e[1]])
        merged = set(); joined = 0
        for (a, b), L in sorted(seam.items(), key=lambda x: -x[1]):
            if a in merged or b in merged: continue
            m = ch[a] + ch[b]
            uv = lscm(V, tris_of_faces(polys, m))
            if chart_ok(V, polys, m, uv, max_stretch):
                ch[a] = m; uvs[a] = uv; ch[b] = []; merged.update((a, b)); joined += 1
        keep = [k for k in range(len(ch)) if ch[k]]
        ch = [ch[k] for k in keep]; uvs = [uvs[k] for k in keep]
        if not joined: break
    # single faces that never got an unfolding of their own: lay them flat
    out = []
    for m, uv in zip(ch, uvs):
        if uv is None or len(uv) < 3:
            uv = lscm(V, tris_of_faces(polys, m))
        out.append((m, uv))
    return out

def layout(V, polys, charts_in, size=256, pad=2, boost=None):
    """Scale every chart to true size (times its boost), turn it to its tightest box, and pack them into size x size.
    Returns per-face per-corner UVs in 0..1."""
    items = []
    for k, (m, uv) in enumerate(charts_in):
        tris = tris_of_faces(polys, m)
        a3 = sum(np.linalg.norm(np.cross(V[b] - V[a], V[c] - V[a])) / 2 for a, b, c in tris)
        cr2 = lambda p, q: p[0] * q[1] - p[1] * q[0]
        a2 = abs(sum(cr2(uv[b] - uv[a], uv[c] - uv[a]) / 2 for a, b, c in tris))
        s = np.sqrt(a3 / max(a2, 1e-15)) * (boost(V, polys, m) if boost else 1.0)
        Q = {v: p * s for v, p in uv.items()}
        # tightest box: try 36 turns
        pts = np.array(list(Q.values())); best = None
        for ang in np.radians(np.arange(0, 90, 2.5)):
            R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]]); r = pts @ R.T; wh = r.max(0) - r.min(0)
            if best is None or wh[0] * wh[1] < best[0]: best = (wh[0] * wh[1], R)
        R = best[1]; Q = {v: R @ p for v, p in Q.items()}
        items.append((m, Q))
    lo, hi = 1.0, 4000.0      # texels per metre
    best = None
    for _ in range(30):
        mid = (lo + hi) / 2
        pl = pack([(m, Q, None, 1.0) for m, Q in items], mid, size, pad)
        if pl is None: hi = mid
        else: lo = mid; best = (mid, pl)
    dens, pl = best
    face_uv = {}
    for k, (m, Q) in enumerate(items):
        x, y, rot, lo_ = pl[k]
        for f in m:
            corners = []
            for v in polys[f]:
                p = (Q[v] - lo_) * dens
                if rot: p = np.array([p[1], p[0]])
                corners.append(np.array([(x + p[0]) / size, 1 - (y + p[1]) / size]))
            face_uv[f] = corners
    return face_uv, dens

def bake(V, polys, face_uv, oldV, old_tris, old_uv, tex, res=1024):
    """Bake the old texture onto the new layout: each texel looks up the closest point on the old surface facing the same way."""
    OA, OB, OC = oldV[old_tris[:, 0, 0]], oldV[old_tris[:, 1, 0]], oldV[old_tris[:, 2, 0]]
    ON = np.cross(OB - OA, OC - OA); ON /= np.linalg.norm(ON, axis=1, keepdims=True) + 1e-15
    tree = cKDTree((OA + OB + OC) / 3)
    out = np.zeros((res, res, 3), np.float32); have = np.zeros((res, res), bool)
    th, tw = tex.shape[:2]; texf = tex.astype(np.float32)
    for f, p in enumerate(polys):
        n = face_normal(V, p)[0]
        for j in range(1, len(p) - 1):
            ids = (0, j, j + 1); P3 = V[[p[i] for i in ids]]; T2 = np.array([face_uv[f][i] for i in ids]) * [res, -res] + [0, res]
            x0, y0 = np.floor(T2.min(0)).astype(int) - 1; x1, y1 = np.ceil(T2.max(0)).astype(int) + 1
            gy, gx = np.mgrid[max(0, y0):min(res, y1), max(0, x0):min(res, x1)] + 0.5
            d = (T2[1, 0] - T2[0, 0]) * (T2[2, 1] - T2[0, 1]) - (T2[2, 0] - T2[0, 0]) * (T2[1, 1] - T2[0, 1])
            if abs(d) < 1e-9: continue
            w1 = ((gx - T2[0, 0]) * (T2[2, 1] - T2[0, 1]) - (T2[2, 0] - T2[0, 0]) * (gy - T2[0, 1])) / d
            w2 = ((T2[1, 0] - T2[0, 0]) * (gy - T2[0, 1]) - (gx - T2[0, 0]) * (T2[1, 1] - T2[0, 1])) / d
            w0 = 1 - w1 - w2; m = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
            if not m.any(): continue
            W = np.stack([w0[m], w1[m], w2[m]], 1); W = np.clip(W, 0, None); W /= W.sum(1, keepdims=True)
            Q = W @ P3
            _, cand = tree.query(Q, k=24)
            best_d = np.full(len(Q), np.inf); best_uv = np.zeros((len(Q), 2))
            for c in range(cand.shape[1]):
                ci = cand[:, c]
                bary, dist = closest_on_tris(Q, OA[ci], OB[ci], OC[ci])
                dist = dist + np.where(ON[ci] @ n < 0.0, 0.03, 0.0) + np.where(ON[ci] @ n < -0.5, 0.05, 0.0)
                better = dist < best_d
                if better.any():
                    uvc = bary[:, :1] * old_uv[old_tris[ci, 0, 1]] + bary[:, 1:2] * old_uv[old_tris[ci, 1, 1]] + bary[:, 2:3] * old_uv[old_tris[ci, 2, 1]]
                    best_d[better] = dist[better]; best_uv[better] = uvc[better]
            px = np.clip(best_uv[:, 0] * tw - 0.5, 0, tw - 1.001); py = np.clip((1 - best_uv[:, 1]) * th - 0.5, 0, th - 1.001)
            col = cv2.remap(texf, px.astype(np.float32).reshape(-1, 1), py.astype(np.float32).reshape(-1, 1), cv2.INTER_LINEAR).reshape(-1, 3)
            yy = gy[m].astype(int); xx = gx[m].astype(int)
            out[yy, xx] = col; have[yy, xx] = True
    return out, have

def dilate(img, have, steps=24):
    img = img.copy(); have = have.copy(); k = np.ones((3, 3), np.float32)
    for _ in range(steps):
        s = cv2.filter2D(img * have[..., None], -1, k, borderType=cv2.BORDER_CONSTANT); c = cv2.filter2D(have.astype(np.float32), -1, k, borderType=cv2.BORDER_CONSTANT)
        grow = (~have) & (c > 0)
        if not grow.any(): break
        img[grow] = s[grow] / c[grow][:, None]; have = have | grow
    img[~have] = img[have].mean(0)
    return img

def chart_mask(polys, members, Q, dens, pad):
    """The chart drawn at 'dens' texels per metre on a small grid, grown by 'pad' texels. Returns mask and its origin."""
    pts = np.array(list(Q.values())) * dens; lo = pts.min(0) - pad - 1; hi = pts.max(0) + pad + 1
    w, h = int(np.ceil(hi[0] - lo[0])) + 1, int(np.ceil(hi[1] - lo[1])) + 1
    m = np.zeros((h, w), np.uint8)
    for f in members:
        p = polys[f]
        for j in range(1, len(p) - 1):
            tri = np.array([Q[p[0]], Q[p[j]], Q[p[j + 1]]]) * dens - lo
            cv2.fillConvexPoly(m, np.round(tri * 4).astype(np.int32), 1, cv2.LINE_8, 2)
    if pad > 0: m = cv2.dilate(m, np.ones((2 * pad + 1, 2 * pad + 1), np.uint8))
    return m, lo

def pack_raster(items, polys, dens, size, pad):
    occ = np.zeros((size, size), np.float32); place = {}
    order = sorted(range(len(items)), key=lambda k: -float(np.ptp(np.array(list(items[k][1].values())), axis=0).prod()))
    for k in order:
        m, Q = items[k]; best = None
        for rot in range(2):
            Qr = Q if rot == 0 else {v: np.array([p[1], -p[0]]) for v, p in Q.items()}
            mask, lo = chart_mask(polys, m, Qr, dens, pad)
            h, w = mask.shape
            if h > size or w > size: continue
            # overlap at every anchor (top-left) by correlating the mask with what is taken
            ov = cv2.filter2D(occ, -1, mask.astype(np.float32), anchor=(0, 0), borderType=cv2.BORDER_CONSTANT)[:size - h + 1, :size - w + 1]
            free = np.argwhere(ov < 0.5)
            if not len(free): continue
            score = free[:, 0] * size + free[:, 1]            # topmost, then leftmost
            i = int(np.argmin(score)); y, x = free[i]
            cand = (score[i], rot, int(x), int(y), mask, lo, Qr)
            if best is None or cand[0] < best[0]: best = cand
        if best is None: return None
        _, rot, x, y, mask, lo, Qr = best
        occ[y:y + mask.shape[0], x:x + mask.shape[1]] += mask
        place[k] = (x, y, lo, Qr)
    return place

def layout_raster(V, polys, charts_in, size=256, pad=2, boost=None):
    items = []
    for m, uv in charts_in:
        tris = tris_of_faces(polys, m)
        a3 = sum(np.linalg.norm(np.cross(V[b] - V[a], V[c] - V[a])) / 2 for a, b, c in tris)
        cr2 = lambda p, q: p[0] * q[1] - p[1] * q[0]
        a2 = abs(sum(cr2(uv[b] - uv[a], uv[c] - uv[a]) / 2 for a, b, c in tris))
        s = np.sqrt(a3 / max(a2, 1e-15)) * (boost(V, polys, m) if boost else 1.0)
        pts = np.array([p * s for p in uv.values()]); best = None
        for ang in np.radians(np.arange(0, 90, 3.0)):
            R = np.array([[np.cos(ang), -np.sin(ang)], [np.sin(ang), np.cos(ang)]]); r = pts @ R.T; wh = r.max(0) - r.min(0)
            if best is None or wh[0] * wh[1] < best[0]: best = (wh[0] * wh[1], R)
        items.append((m, {v: best[1] @ (p * s) for v, p in uv.items()}))
    lo, hi, best = 50.0, 600.0, None
    for _ in range(14):
        mid = (lo + hi) / 2; pl = pack_raster(items, polys, mid, size, pad)
        if pl is None: hi = mid
        else: lo = mid; best = (mid, pl)
    dens, pl = best; face_uv = {}
    for k, (m, Q) in enumerate(items):
        x, y, lo_, Qr = pl[k]
        for f in m:
            face_uv[f] = [np.array([(x + (Qr[v] * dens - lo_)[0]) / size, 1 - (y + (Qr[v] * dens - lo_)[1]) / size]) for v in polys[f]]
    return face_uv, dens
