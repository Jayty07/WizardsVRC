"""Turn a rigged, textured character FBX (as Tripo and similar tools export them) into a PSX-style model for WizardsVRC.

    python3 Tools/psx_model/psxify.py SOURCE.fbx TEXTURE.jpg OUT_DIR --name StormProfessor

What it does, in order (each step prints what it changed):
  1. Topology: removes small pieces floating clear of the body, mends non-manifold edges, fills small flat holes,
     reduces to --tris triangles (quadric error; small props keep most of their faces, the body takes the cut),
     collapses needle triangles, flips edges away from slivers, and rebuilds quads where two triangles make a good one.
  2. UVs: a new atlas of conformally unfolded islands (far fewer than an AI model's), packed by shape; the head gets
     1.5x the texel density.
  3. Texture: the source texture baked onto the new atlas (each texel takes the closest point on the old surface that
     faces the same way), mild ambient occlusion baked in, reduced to --size square and --colours colours, each
     colour snapped to the PlayStation's 15 bits.
  4. Rig: keeps 22 humanoid bones (rig.KEEP; fingers fold into the hand, eyes into the head, twist and end bones into
     their parents), carries the weights over, mirrors them left to right where the body is symmetric, makes each
     small prop move as one piece, and allows at most 2 bones per vertex.
  5. Writes OUT_DIR/NAME.fbx (a copy of the source's node tree with these changes: bind pose, armature and settings
     as they were) and OUT_DIR/NAME_PSX.png, plus OUT_DIR/NAME_preview.jpg.

Needs numpy, scipy and opencv-python. No Blender. Downloaded models are untrusted input: run it with python3 -I.
"""
import argparse, os, sys
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fbxio import read
from topo import clean, decimate, collapse_needles, flip_edges, make_quads
from uvbake import build_lscm_charts, merge_charts, layout_raster, bake, dilate
from psx import vertex_ao, raster_vertex_value, quantise
from rig import old_weights, transfer, smooth, rigid_props, limit, KEEP
from fbxbuild import build
from render import render

def load(path):
    """The mesh, its UVs and its skin from a binary FBX (one mesh)."""
    doc = read(path); top = {n.name: n for n in doc['nodes']}; objs = top['Objects']; conns = top['Connections']
    g = next(o for o in objs.kids if o.name == 'Geometry')
    V = g.find('Vertices').props[0].reshape(-1, 3); pvi = g.find('PolygonVertexIndex').props[0]
    polys, cur = [], []
    for x in pvi:
        if x < 0: cur.append(int(-x - 1)); polys.append(cur); cur = []
        else: cur.append(int(x))
    lu = g.find('LayerElementUV'); UV = lu.find('UV').props[0].reshape(-1, 2)
    if lu.find('MappingInformationType').props[0] != b'ByPolygonVertex': raise SystemExit('UVs must be per polygon vertex')
    UVI = lu.find('UVIndex').props[0] if lu.find('UVIndex') is not None else np.arange(len(pvi))
    corners, k = [], 0
    for p in polys: corners.append([(p[j], int(UVI[k + j]), 0) for j in range(len(p))]); k += len(p)
    nm = lambda o: o.props[1].split(b'\x00')[0].decode()
    models = {o.props[0]: o for o in objs.kids if o.name == 'Model'}
    parent = {}
    for c in conns.kids:
        if c.props[0] == b'OO': parent.setdefault(c.props[1], []).append(c.props[2])
    bones = {mid: dict(name=nm(m), kind=m.props[2].decode(), parent=next((p for p in parent.get(mid, []) if p in models), None)) for mid, m in models.items()}
    clusters = {}
    for o in objs.kids:
        if o.name == 'Deformer' and o.props[2] == b'Cluster':
            bone = next((m for m, ps in parent.items() if o.props[0] in ps and m in models), None)
            idx = o.find('Indexes'); w = o.find('Weights')
            clusters[bone] = (idx.props[0] if idx is not None else np.zeros(0, int), w.props[0] if w is not None else np.zeros(0), None, None)
    missing = [n for n in KEEP if n not in {b['name'] for b in bones.values()}]
    if missing: raise SystemExit('the skeleton lacks bones this tool keeps: ' + ', '.join(missing))
    return dict(V=V, polys=polys, corners=corners, UV=UV, bones=bones, clusters=clusters)

def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('source'); ap.add_argument('texture'); ap.add_argument('out')
    ap.add_argument('--name', default='Character'); ap.add_argument('--tris', type=int, default=1700)
    ap.add_argument('--size', type=int, default=256); ap.add_argument('--colours', type=int, default=64)
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True); log = []
    m = load(a.source); tex = cv2.imread(a.texture)[:, :, ::-1]
    # 1. topology
    V, T = clean(m['V'], m['polys'], log)
    V, T = decimate(V, T, a.tris, log=log); V, T = collapse_needles(V, T, log=log); T = flip_edges(V, T, log=log); P = make_quads(V, T, log=log)
    # 2. UVs
    ch = merge_charts(V, P, build_lscm_charts(V, P, 100, 3.5), 3.5)
    head = lambda Vx, polys, mem: 1.5 if np.mean([Vx[polys[f]].mean(0) for f in mem], 0)[2] > 0.7 * (m['V'][:, 2].max() - m['V'][:, 2].min()) + m['V'][:, 2].min() else 1.0
    face_uv, dens = layout_raster(V, P, ch, a.size, 2, head)
    par = list(range(len(m['UV'])))
    def root(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for c in m['corners']:
        for q in c[1:]: par[root(q[1])] = root(c[0][1])
    src_islands = len(set(root(q[1]) for c in m['corners'] for q in c))
    log.append('new UV atlas: %d islands (the source had %d), %.0f texels per metre' % (len(ch), src_islands, dens))
    # 3. texture
    hi = a.size * 4
    old_tris = np.array([[(c[0][0], c[0][1]), (c[j][0], c[j][1]), (c[j + 1][0], c[j + 1][1])] for c in m['corners'] for j in range(1, len(c) - 1)])
    img, have = bake(V, P, face_uv, m['V'], old_tris, m['UV'], tex, hi); img = dilate(img, have, 40)
    ao = vertex_ao(V, P, 64, 0.08 * (m['V'].max(0) - m['V'].min(0)).max())
    aom, aoh = raster_vertex_value(P, face_uv, ao, hi); aom[~aoh] = 1; aom = cv2.GaussianBlur(aom, (0, 0), 2)
    base = cv2.resize(np.clip(img * (0.72 + 0.28 * aom)[..., None], 0, 255).astype(np.uint8), (a.size, a.size), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(base, cv2.COLOR_RGB2HSV).astype(np.float32); hsv[..., 1] = np.clip(hsv[..., 1] * 1.1, 0, 255)
    base = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)
    final, pal = quantise(base, a.colours)
    tex_name = a.name + '_PSX.png'; cv2.imwrite(os.path.join(a.out, tex_name), final[:, :, ::-1])
    log.append('texture: %dx%d, %d colours in 15-bit, ambient occlusion baked in' % (a.size, a.size, len(pal)))
    # 4. rig
    W = old_weights(m); Wn, sym = transfer(V, P, m, W); Wn = smooth(P, Wn, len(V), 2, 0.6); Wn, nprops = rigid_props(V, P, Wn, 110); Wf = limit(Wn, 2, 0.12)
    log.append('skin: %d bones kept, weights mirrored on %d of %d vertices, %d props made rigid, at most 2 bones a vertex' % (len(KEEP), sym.sum(), len(V), nprops))
    # 5. write
    info = build(a.source, V, P, face_uv, Wf, os.path.join(a.out, a.name + '.fbx'), a.name, tex_name)
    log.append('wrote %s.fbx: %d vertices, %d polygons (%d triangles), %d bones removed' % (a.name, info['verts'], info['polys'], sum(len(p) - 2 for p in P), info['removed']))
    # preview: front, back and side, drawn small and blown up as the game's PSX look does
    tris, uvs = [], []
    for f, p in enumerate(P):
        b = len(uvs); uvs += list(face_uv[f])
        for j in range(1, len(p) - 1): tris.append([(p[0], b), (p[j], b + j), (p[j + 1], b + j + 1)])
    uvs = np.array(uvs)
    shots = [cv2.resize(render(V, tris, uvs, final, az, size=230, cull=True, elev=5), (460, 460), interpolation=cv2.INTER_NEAREST) for az in (20, 160, 90)]
    cv2.imwrite(os.path.join(a.out, a.name + '_preview.jpg'), np.concatenate(shots + [cv2.resize(final, (460, 460), interpolation=cv2.INTER_NEAREST)], 1)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
    print('\n'.join(log))

if __name__ == '__main__':
    main()
