"""Writes the cleaned mesh, UVs, normals and skin into a copy of the source FBX's node tree (bind pose and settings kept)."""
import numpy as np
from fbxio import read, write, Node
from rig import KEEP
from uvbake import face_normal


def smooth_normals(V, P, crease=55):
    """Per-corner normals: averaged over faces round the vertex that bend less than 'crease' degrees from this one."""
    FN = [face_normal(V, p) for p in P]
    around = {}
    for f, p in enumerate(P):
        for i in p: around.setdefault(i, []).append(f)
    c = np.cos(np.radians(crease)); out = []
    for f, p in enumerate(P):
        n0 = FN[f][0]
        for i in p:
            s = np.zeros(3)
            for g in around[i]:
                if FN[g][0] @ n0 >= c: s += FN[g][0] * FN[g][1]
            out.append(s / (np.linalg.norm(s) + 1e-15))
    return np.array(out)

def build(src, V, P, face_uv, W, path, out_name, tex_name):
    OUT_NAME, TEX_NAME = out_name, tex_name
    doc = read(src)
    top = {n.name: n for n in doc['nodes']}
    objs = top['Objects']; conns = top['Connections']
    nm = lambda n: n.props[1].split(b'\x00')[0].decode()
    by_id = {o.props[0]: o for o in objs.kids}
    # ---------------- which bones go
    models = {o.props[0]: o for o in objs.kids if o.name == 'Model'}
    bone_ids = {nm(o): i for i, o in models.items() if o.props[2] == b'LimbNode'}
    gone = {i for n, i in bone_ids.items() if n not in KEEP}
    for c in conns.kids:     # their node attributes and clusters go too
        if c.props[0] == b'OO' and c.props[2] in gone and by_id.get(c.props[1]) is not None and by_id[c.props[1]].name == 'NodeAttribute': gone.add(c.props[1])
        if c.props[0] == b'OO' and c.props[1] in gone and by_id.get(c.props[2]) is not None and by_id[c.props[2]].name == 'Deformer': gone.add(c.props[2])
    objs.kids = [o for o in objs.kids if o.props[0] not in gone]
    conns.kids = [c for c in conns.kids if c.props[1] not in gone and c.props[2] not in gone]
    for pose in objs.all('Pose'):
        pose.kids = [k for k in pose.kids if not (k.name == 'PoseNode' and k.find('Node').props[0] in gone)]
        nb = pose.find('NbPoseNodes'); nb.props[0] = len(pose.all('PoseNode'))
    # ---------------- the mesh
    g = next(o for o in objs.kids if o.name == 'Geometry')
    pvi = []
    for p in P: pvi += list(p[:-1]) + [-p[-1] - 1]
    pvi = np.array(pvi, np.int32)
    g.find('Vertices').props[0] = np.asarray(V, '<f8').ravel()
    g.find('PolygonVertexIndex').props[0] = pvi
    # edges: the polygon-vertex where each edge starts, once per edge
    seen = {}; k = 0
    for p in P:
        for j in range(len(p)):
            e = (min(p[j], p[(j + 1) % len(p)]), max(p[j], p[(j + 1) % len(p)]))
            if e not in seen: seen[e] = k + j
        k += len(p)
    g.find('Edges').props[0] = np.array(sorted(seen.values()), np.int32)
    # normals (per corner) and UVs (unique, indexed)
    ln = g.find('LayerElementNormal'); N = smooth_normals(V, P)
    ln.find('MappingInformationType').props[0] = b'ByPolygonVertex'; ln.find('ReferenceInformationType').props[0] = b'Direct'
    ln.find('Normals').props[0] = N.astype('<f8').ravel()
    ln.kids = [x for x in ln.kids if x.name not in ('NormalsIndex', 'NormalsW')]
    lu = g.find('LayerElementUV'); uvs = []; uvi = []; key = {}
    for f, p in enumerate(P):
        for c in face_uv[f]:
            t = (round(float(c[0]), 6), round(float(c[1]), 6))
            if t not in key: key[t] = len(uvs); uvs.append(t)
            uvi.append(key[t])
    lu.find('UV').props[0] = np.array(uvs, '<f8').ravel(); lu.find('UVIndex').props[0] = np.array(uvi, np.int32)
    lu.find('Name').props[0] = b'UVMap'
    # smoothing groups would fight the normals: drop that layer
    g.kids = [x for x in g.kids if x.name != 'LayerElementSmoothing']
    layer = g.find('Layer'); layer.kids = [x for x in layer.kids if not (x.name == 'LayerElement' and x.find('Type').props[0] == b'LayerElementSmoothing')]
    # ---------------- the skin: one cluster per kept bone
    cl_of = {}
    for c in conns.kids:
        if c.props[0] == b'OO' and c.props[1] in models and by_id.get(c.props[2]) is not None and by_id[c.props[2]].name == 'Deformer' and by_id[c.props[2]].props[2] == b'Cluster':
            cl_of[nm(models[c.props[1]])] = by_id[c.props[2]]
    for k, name in enumerate(KEEP):
        cl = cl_of[name]; idx = np.nonzero(W[:, k] > 0)[0]
        for child, arr in (('Indexes', idx.astype(np.int32)), ('Weights', W[idx, k].astype('<f8'))):
            n = cl.find(child)
            if n is None:
                t = b'i' if child == 'Indexes' else b'd'
                cl.kids.insert(1, Node(child, [arr], [t], [], False))
            else: n.props[0] = arr
    # ---------------- names and the texture
    def rename(o, new):
        cls = o.props[1].split(b'\x00\x01')[1]; o.props[1] = new.encode() + b'\x00\x01' + cls
    for o in objs.kids:
        if o.name == 'Geometry': rename(o, OUT_NAME + '_Mesh')
        if o.name == 'Model' and o.props[2] == b'Mesh': rename(o, OUT_NAME)
        if o.name == 'Material': rename(o, OUT_NAME + '_PSX')
        if o.name in ('Texture', 'Video'):
            for k in o.kids:
                if k.name in ('FileName', 'Filename', 'RelativeFilename'): k.props[0] = TEX_NAME.encode()
                if k.name == 'Properties70':
                    for p in k.kids:
                        if p.props[0] == b'Path': p.props[-1] = TEX_NAME.encode()
            if o.name == 'Texture': rename(o, OUT_NAME + '_PSX')
    # ---------------- object counts in Definitions
    defs = top['Definitions']; counts = {}
    for o in objs.kids: counts[o.name] = counts.get(o.name, 0) + 1
    total = 0
    for ot in defs.all('ObjectType'):
        t = ot.props[0].decode(); c = ot.find('Count')
        if t in counts: c.props[0] = counts[t]
        total += c.props[0]
    if defs.find('Count'): defs.find('Count').props[0] = total
    write(doc, path)
    return dict(removed=len([1 for n, i in bone_ids.items() if n not in KEEP]), polys=len(P), verts=len(V))
