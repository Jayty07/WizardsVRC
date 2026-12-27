"""Where there's room to put something down on each of the castle's tables, chests and cabinets, for the scripts that lay the castle out:

    python3 tops.py            -> tops.json: model -> [x, z, height, how far round it's clear]      (after build.py props Hall, whose Hall.blend it reads)

The clearest flat spot between knee and chest height: a table with its own candelabrum in the middle gives the place beside it."""
import json
import os

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__)); STEP = .04


def spot(mesh):
    v = [tuple(q.co) for q in mesh.vertices]; f = [tuple(p.vertices) for p in mesh.polygons]
    if not f:
        return None
    a = np.array(v); lo, hi = a.min(0), a.max(0); up = 2; T = BVHTree.FromPolygons(v, f); X = np.arange(lo[0], hi[0] + STEP, STEP); Y = np.arange(lo[1], hi[1] + STEP, STEP)
    H = np.full((len(X), len(Y)), -9.0); flat = np.zeros_like(H, bool)
    for i, x in enumerate(X):
        for j, y in enumerate(Y):
            p, n, *_ = T.ray_cast(Vector((x, y, hi[up] + .5)), Vector((0, 0, -1)))
            if p is not None:
                H[i, j] = p[2]; flat[i, j] = n[2] > .94
    best = None; R = np.arange(.12, .72, STEP); I, J = np.meshgrid(np.arange(len(X)), np.arange(len(Y)), indexing='ij')
    for i in range(len(X)):
        for j in range(len(Y)):
            h = H[i, j]
            if not flat[i, j] or not .30 < h < 1.25:
                continue
            d = np.hypot(I - i, J - j) * STEP; bad = (np.abs(H - h) > .014) | ~flat; r = d[bad].min() if bad.any() else 9; edge = min(X[i] - lo[0], hi[0] - X[i], Y[j] - lo[1], hi[1] - Y[j]); r = min(r, edge)
            s = r - .12 * float(np.hypot(X[i], Y[j]))                 # (the middle, if it's as good)
            if r >= .11 and (best is None or s > best[0]):
                best = (s, X[i], Y[j], h, r)
    return best and [round(float(-best[1]), 2) + 0.0, round(float(-best[2]), 2) + 0.0, round(float(best[3]), 3), round(float(best[4]), 2)]


if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE, '..', '..', 'Art', 'Blender', 'Hall.blend')); out = {}
    for o in sorted(bpy.data.objects, key=lambda o: o.name):
        if o.type == 'MESH':
            t = spot(o.data)
            if t:
                out[o.name] = t
    with open(os.path.join(HERE, 'tops.json'), 'w') as f:
        f.write('{\n' + ',\n'.join('"%s": %s' % (k, json.dumps(v)) for k, v in out.items()) + '\n}\n')
    print(len(out), 'with room on them')
