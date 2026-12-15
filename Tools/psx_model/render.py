import numpy as np, cv2
def tris_of(polys_corners):
    T = []
    for c in polys_corners:
        for j in range(1, len(c) - 1): T.append((c[0], c[j], c[j + 1]))
    return T
def render(P, tris, uvs, tex, view, size=520, wire=False, point=False, light=True, bg=(40, 34, 30), cull=False, elev=0.0, wirecol=(25, 25, 25)):
    """P: Nx3 points (Z up). tris: list of 3 corner keys into P via [v] and uvs via [u]. view: azimuth degrees (0 = looking from -Y)."""
    a = np.radians(view)
    R = np.array([[np.cos(a), np.sin(a), 0], [-np.sin(a), np.cos(a), 0], [0, 0, 1]])
    e = np.radians(elev)
    R = np.array([[1, 0, 0], [0, np.cos(e), np.sin(e)], [0, -np.sin(e), np.cos(e)]]) @ R
    Q = P @ R.T
    lo, hi = P.min(0), P.max(0); ctr = (lo + hi) / 2 @ R.T; span = (hi - lo).max() * 1.08
    sx = (Q[:, 0] - ctr[0]) / span * size + size / 2; sy = size / 2 - (Q[:, 2] - ctr[2]) / span * size; depth = Q[:, 1]
    img = np.full((size, size, 3), bg, np.uint8); zb = np.full((size, size), np.inf)
    th, tw = tex.shape[:2]
    L = np.array([0.4, -0.75, 0.5]); L /= np.linalg.norm(L)
    for t in tris:
        vi = [c[0] for c in t]; ui = [c[1] for c in t]
        x = sx[vi]; y = sy[vi]; z = depth[vi]
        x0, x1 = int(max(0, np.floor(x.min()))), int(min(size - 1, np.ceil(x.max()))); y0, y1 = int(max(0, np.floor(y.min()))), int(min(size - 1, np.ceil(y.max())))
        if x0 > x1 or y0 > y1: continue
        d = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
        if abs(d) < 1e-9: continue
        if cull and d > 0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w1 = ((gx - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (gy - y[0])) / d
        w2 = ((x[1] - x[0]) * (gy - y[0]) - (gx - x[0]) * (y[1] - y[0])) / d
        w0 = 1 - w1 - w2
        m = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not m.any(): continue
        zz = w0 * z[0] + w1 * z[1] + w2 * z[2]
        sub = zb[y0:y1 + 1, x0:x1 + 1]; m &= zz < sub
        if not m.any(): continue
        sub[m] = zz[m]
        uv = uvs[ui]
        u = w0 * uv[0, 0] + w1 * uv[1, 0] + w2 * uv[2, 0]; v = w0 * uv[0, 1] + w1 * uv[1, 1] + w2 * uv[2, 1]
        px = np.clip((u * tw).astype(int), 0, tw - 1); py = np.clip(((1 - v) * th).astype(int), 0, th - 1)
        col = tex[py[m], px[m]].astype(float)
        if light:
            pa, pb, pc = P[vi]; n = np.cross(pb - pa, pc - pa); n /= (np.linalg.norm(n) + 1e-12)
            col *= 0.55 + 0.45 * max(0.0, float(n @ L)) + 0.15 * n[2]
        img[y0:y1 + 1, x0:x1 + 1][m] = np.clip(col, 0, 255).astype(np.uint8)
    if wire:
        # edges of the polygons (wire=list of polygons) or of the triangles, only where they are in front
        polys = wire if isinstance(wire, list) else [[c[0] for c in t] for t in tris]
        for p in polys:
            for j in range(len(p)):
                a_, b_ = p[j], p[(j + 1) % len(p)]
                n = max(2, int(np.hypot(sx[a_] - sx[b_], sy[a_] - sy[b_]) / 2))
                ts = np.linspace(0, 1, n)
                xs = sx[a_] + (sx[b_] - sx[a_]) * ts; ys = sy[a_] + (sy[b_] - sy[a_]) * ts; zs = depth[a_] + (depth[b_] - depth[a_]) * ts
                xi = np.clip(xs.astype(int), 0, size - 1); yi = np.clip(ys.astype(int), 0, size - 1)
                vis = zs <= zb[yi, xi] + span * 0.004
                img[yi[vis], xi[vis]] = wirecol
    return img
