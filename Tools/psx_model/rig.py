import numpy as np
from collections import defaultdict
from scipy.spatial import cKDTree
from uvbake import closest_on_tris, face_normal
from topo import components, edge_faces

KEEP = ['Hips', 'Spine', 'Chest', 'UpperChest', 'Neck', 'Head',
        'Left_Shoulder', 'Left_UpperArm', 'Left_LowerArm', 'Left_Hand', 'Right_Shoulder', 'Right_UpperArm', 'Right_LowerArm', 'Right_Hand',
        'Left_UpperLeg', 'Left_LowerLeg', 'Left_Foot', 'Left_Toes', 'Right_UpperLeg', 'Right_LowerLeg', 'Right_Foot', 'Right_Toes']

def kept_bone(name, parent_of):
    while name not in KEEP: name = parent_of[name]
    return name

def mirror_name(n):
    return n.replace('Left_', 'TMP_').replace('Right_', 'Left_').replace('TMP_', 'Right_')

def old_weights(m):
    """Old per-vertex weights folded onto the kept bones (fingers into the hand, eyes into the head and so on)."""
    names = {k: b['name'] for k, b in m['bones'].items()}
    parent_of = {b['name']: names.get(b['parent'], None) for b in m['bones'].values() if b['kind'] == 'LimbNode'}
    W = np.zeros((len(m['V']), len(KEEP)))
    for bid, (idx, w, _, _) in m['clusters'].items():
        k = KEEP.index(kept_bone(names[bid], parent_of)); np.add.at(W[:, k], idx, w)
    return W / W.sum(1, keepdims=True)

def transfer(V, P, m, W):
    oldV = m['V']; T = np.array([[c[0][0], c[j][0], c[j + 1][0]] for c in m['corners'] for j in range(1, len(c) - 1)])
    A, B, C = oldV[T[:, 0]], oldV[T[:, 1]], oldV[T[:, 2]]
    tree = cKDTree((A + B + C) / 3)
    VN = np.zeros_like(V)
    for p in P:
        n, a = face_normal(V, p)
        for i in p: VN[i] += n * a
    VN /= np.linalg.norm(VN, axis=1, keepdims=True) + 1e-15
    ON = np.cross(B - A, C - A); ON /= np.linalg.norm(ON, axis=1, keepdims=True) + 1e-15
    def sample(Q, N):
        _, cand = tree.query(Q, k=24); bd = np.full(len(Q), np.inf); out = np.zeros((len(Q), W.shape[1]))
        for c in range(cand.shape[1]):
            ci = cand[:, c]; bary, d = closest_on_tris(Q, A[ci], B[ci], C[ci])
            d = d + np.where((ON[ci] * N).sum(1) < 0, 0.03, 0.0)
            b = d < bd
            w = bary[:, :1] * W[T[ci, 0]] + bary[:, 1:2] * W[T[ci, 1]] + bary[:, 2:3] * W[T[ci, 2]]
            bd[b] = d[b]; out[b] = w[b]
        return out, bd
    Wn, _ = sample(V, VN)
    # Mirror: where the other side of the body is there to sample, average the two sides (left and right bones swapped).
    Vm = V * [-1, 1, 1]; Nm = VN * [-1, 1, 1]
    Wm, dm = sample(Vm, Nm)
    swap = [KEEP.index(mirror_name(n)) for n in KEEP]
    Wm = Wm[:, swap]
    sym = dm < 0.012
    Wn[sym] = 0.5 * (Wn[sym] + Wm[sym])
    return Wn, sym

def smooth(P, W, nv, rounds=2, keep=0.5):
    nb = defaultdict(set)
    for p in P:
        for j in range(len(p)): nb[p[j]].add(p[(j + 1) % len(p)]); nb[p[(j + 1) % len(p)]].add(p[j])
    for _ in range(rounds):
        W2 = W.copy()
        for v in range(nv):
            if nb[v]: W2[v] = keep * W[v] + (1 - keep) * W[list(nb[v])].mean(0)
        W = W2
    return W

def rigid_props(V, P, W, max_tris=400):
    comp = components(len(V), P); sizes = defaultdict(int); members = defaultdict(set)
    for p in P:
        sizes[comp[p[0]]] += len(p) - 2
        for i in p: members[comp[p[0]]].add(i)
    n = 0
    for r, s in sizes.items():
        if s >= max_tris: continue
        idx = sorted(members[r]); W[idx] = W[idx].mean(0); n += 1
    return W, n

def limit(W, k=2, floor=0.12):
    W = W.copy()
    for i in range(len(W)):
        order = np.argsort(-W[i]); w = np.zeros_like(W[i])
        top = order[:k]; w[top] = W[i, top]
        w[w < floor * w.max()] = 0
        W[i] = w / w.sum()
    return W
