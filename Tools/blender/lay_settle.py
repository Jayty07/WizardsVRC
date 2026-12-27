"""Nothing hangs in the air: what a castle's scripts lay out is let down onto the floor that's really there, pushed back against the wall that's really there, or hung by a
chain from the ceiling that's really there; and what's been put inside something else is moved out of it, or taken away.

The walls, floors and ceilings are read from Art/Blender/<Family>.blend (build.py props <Family> makes it), with rays."""
import math
import os

import numpy as np

from hublay import rot

HERE = os.path.dirname(os.path.abspath(__file__)); _trees = {}


def meshes(family):
    """Every model of a family as something to cast rays at, in its own metres (x, y up, z)."""
    if family not in _trees:
        import bpy
        from mathutils.bvhtree import BVHTree
        with bpy.data.libraries.load(os.path.join(HERE, '..', '..', 'Art', 'Blender', family + '.blend')) as (a, b):
            b.meshes = a.meshes
        out = {}; parts = {}
        for m in b.meshes:                                      # (a big model is in several meshes: X, X.001...; Blender's x runs the other way)
            v = np.empty(len(m.vertices) * 3); m.vertices.foreach_get('co', v); parts.setdefault(m.name.split('.')[0], []).append((v.reshape(-1, 3)[:, [0, 2, 1]] * [-1, 1, -1], [tuple(p.vertices)[::-1] for p in m.polygons]))
        for n, P in parts.items():
            V, F, k = [], [], 0
            for v, f in P:
                V.append(v); F += [tuple(i + k for i in q) for q in f]; k += len(v)
            V = np.concatenate(V)
            if F:
                out[n] = (BVHTree.FromPolygons(V.tolist(), F), V.min(0), V.max(0))
        _trees[family] = out
    return _trees[family]


class Solid:
    """The walls, floors and ceilings of a layout, to cast rays at."""
    CELL = 8.0

    def __init__(self, items, skin, family='Starfall'):
        T = meshes(family); self.G = {}; self.I = []
        for q in items:
            if q['k'] != 'm' or not q['model'].startswith(family + '/') or 'l' in q['flags']:
                continue
            n = q['model'].split('/')[1]
            if not n.startswith(skin) or n not in T:
                continue
            tree, lo, hi = T[n]; M = rot(q['turn']) * np.array(q['scale']); c = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]) @ M.T + q['pos']; a, b = c.min(0), c.max(0); k = len(self.I); self.I.append((tree, np.linalg.inv(M), M, np.array(q['pos'], float), a, b, q))
            for i in range(int(a[0] // self.CELL), int(b[0] // self.CELL) + 1):
                for j in range(int(a[2] // self.CELL), int(b[2] // self.CELL) + 1):
                    self.G.setdefault((i, j), []).append(k)

    def cast(self, p, d, reach):
        """The nearest thing from p along d (a unit): (how far, its normal, the item), or None."""
        from mathutils import Vector
        p, d = np.array(p, float), np.array(d, float); e = p + d * reach; seen = set(); best = None
        for i in range(int(min(p[0], e[0]) // self.CELL), int(max(p[0], e[0]) // self.CELL) + 1):
            for j in range(int(min(p[2], e[2]) // self.CELL), int(max(p[2], e[2]) // self.CELL) + 1):
                for k in self.G.get((i, j), ()):
                    if k in seen:
                        continue
                    seen.add(k); tree, inv, M, o, a, b, q = self.I[k]
                    if np.any(np.maximum(p, e) < a - .01) or np.any(np.minimum(p, e) > b + .01):
                        continue
                    v = inv @ d; l = np.linalg.norm(v); h = tree.ray_cast(Vector(inv @ (p - o)), Vector(v / l), reach * l)
                    if h[0] is not None and (best is None or h[3] / l < best[0]):
                        n = np.linalg.inv(M).T @ np.array(h[1]); best = (h[3] / l, n / np.linalg.norm(n), q)
        return best

    def floor(self, x, y, z, up=.7, down=1.0):
        """The floor under a place (its height), looking from a little over it; None if there isn't one."""
        h = self.cast((x, y + up, z), (0, -1, 0), up + down); return None if h is None or abs(h[1][1]) < .7 else y + up - h[0]


def corners(q, size, k=1.0):
    """A thing's footprint in the world: its four corners (x, z), k of its size."""
    a, b = (np.array(v) * q['scale'] for v in size); m = rot(q['turn']); c = (a + b) / 2; h = (b - a) / 2 * k; return [(m @ np.array([c[0] + i * h[0], 0, c[2] + j * h[2]]) + q['pos'])[[0, 2]] for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def deep(P, Q):
    """How deep two footprints are in one another, and which way out is shortest for the first (a unit, x and z): (0, None) if they aren't."""
    best, way = 1e9, None
    for A in (P, Q):
        for i in range(2):
            e = np.array(A[i + 1]) - A[i]; l = math.hypot(*e)
            if l < 1e-6:
                continue
            n = np.array([-e[1], e[0]]) / l; p = [float(n @ v) for v in P]; q = [float(n @ v) for v in Q]; o = min(max(p) - min(q), max(q) - min(p))
            if o <= 0:
                return 0.0, None
            if o < best:
                best = o; way = n if np.mean(p) > np.mean(q) else -n
    return best, way
