import numpy as np, cv2
def vertex_ao(V, P, rays=64, reach=0.25, seed=1):
    """Ambient occlusion at each vertex: the share of a hemisphere of rays (about its normal) that escape within 'reach' metres."""
    T = np.array([[p[0], p[j], p[j + 1]] for p in P for j in range(1, len(p) - 1)])
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; e1 = B - A; e2 = C - A
    FN = np.cross(e1, e2); FN /= np.linalg.norm(FN, axis=1, keepdims=True) + 1e-15
    VN = np.zeros_like(V)
    for k, t in enumerate(T):
        for i in t: VN[i] += FN[k]
    VN /= np.linalg.norm(VN, axis=1, keepdims=True) + 1e-15
    rng = np.random.default_rng(seed); ao = np.ones(len(V))
    D = rng.normal(size=(rays, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True)
    for i in range(len(V)):
        if np.linalg.norm(VN[i]) < 0.5: continue      # (a vertex whose faces cancel out: thin fins, teeth)
        n = VN[i]; d = D * np.sign(D @ n)[:, None]; d = d + n * 0.15; d /= np.linalg.norm(d, axis=1, keepdims=True)
        o = V[i] + n * 0.004
        # Möller-Trumbore, all rays x all triangles
        pv = np.cross(d[:, None, :], e2[None]); det = (e1[None] * pv).sum(2)
        inv = 1.0 / np.where(np.abs(det) < 1e-12, 1e-12, det)
        tv = o - A; u = (tv[None] * pv).sum(2) * inv
        qv = np.cross(tv[None], e1[None]); v = (d[:, None, :] * qv).sum(2) * inv
        t = (e2[None] * qv).sum(2) * inv
        hit = (np.abs(det) > 1e-12) & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 1e-4) & (t < reach)
        w = (d @ n).clip(0)
        ao[i] = 1 - (hit.any(1) * w).sum() / (w.sum() + 1e-9)
    return ao

def raster_vertex_value(P, face_uv, values, size):
    """A per-vertex value spread over the atlas (each face's texels get it by barycentric weights)."""
    out = np.zeros((size, size), np.float32); have = np.zeros((size, size), bool)
    for f, p in enumerate(P):
        for j in range(1, len(p) - 1):
            ids = (0, j, j + 1); T2 = np.array([face_uv[f][i] for i in ids]) * [size, -size] + [0, size]; val = values[[p[i] for i in ids]]
            x0, y0 = np.floor(T2.min(0)).astype(int) - 1; x1, y1 = np.ceil(T2.max(0)).astype(int) + 1
            gy, gx = np.mgrid[max(0, y0):min(size, y1), max(0, x0):min(size, x1)] + 0.5
            d = (T2[1, 0] - T2[0, 0]) * (T2[2, 1] - T2[0, 1]) - (T2[2, 0] - T2[0, 0]) * (T2[1, 1] - T2[0, 1])
            if abs(d) < 1e-9: continue
            w1 = ((gx - T2[0, 0]) * (T2[2, 1] - T2[0, 1]) - (T2[2, 0] - T2[0, 0]) * (gy - T2[0, 1])) / d
            w2 = ((T2[1, 0] - T2[0, 0]) * (gy - T2[0, 1]) - (gx - T2[0, 0]) * (T2[1, 1] - T2[0, 1])) / d
            w0 = 1 - w1 - w2; m = (w0 >= -0.05) & (w1 >= -0.05) & (w2 >= -0.05)
            out[gy[m].astype(int), gx[m].astype(int)] = (np.clip(w0[m], 0, 1) * val[0] + np.clip(w1[m], 0, 1) * val[1] + np.clip(w2[m], 0, 1) * val[2]) / np.clip(np.clip(w0[m], 0, 1) + np.clip(w1[m], 0, 1) + np.clip(w2[m], 0, 1), 1e-6, None)
            have[gy[m].astype(int), gx[m].astype(int)] = True
    return out, have

def quantise(img, k, seed=0):
    """A k-colour palette for the texture (k-means), each colour snapped to the PlayStation's 15 bits (5 per channel)."""
    px = img.reshape(-1, 3).astype(np.float32)
    crit = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 40, 0.2)
    cv2.setRNGSeed(seed)
    _, lab, cen = cv2.kmeans(px, k, None, crit, 4, cv2.KMEANS_PP_CENTERS)
    cen = np.round(np.clip(cen, 0, 255) / 255 * 31) * 255 / 31
    return cen[lab.ravel()].reshape(img.shape).astype(np.uint8), cen.astype(np.uint8)
