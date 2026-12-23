"""Writes a finished model as an FBX: every node's rest turn is none, so the game's clips (which turn joints about the body's
own axes) fit its bones as they are. Built on Tools/fbx_binary.py. The game is left-handed, an FBX right-handed: X changes
sign here, and Unity changes it back.
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import fbx_binary as fbx                                                                    # noqa: E402
from fbx_binary import A, C, D, I, L, P, R, S, named, props70, rec                          # noqa: E402

CM = 100.0
CREATOR = 'WizardsVRC Tools/blender'


def m16(t):
    m = np.eye(4); m[:3, 3] = t
    return m.T.reshape(16)


def write(path, name, meshes, bones=None):
    """meshes: [dict(name, v (n x 3), polys (faces of points), normals (a corner each), uv (a corner each), mat (a face each),
    materials [names], texture, w (per point [(bone, weight)]) or None, at (x, y, z))]. bones: name -> (parent, position)."""
    ids, objects, links = {}, [], []
    uid = lambda *k: ids.setdefault(k, 1000000 + len(ids))
    flip = np.array([-1.0, 1.0, 1.0])
    bones = bones or {}

    def join(c, p, prop=None):
        links.append((c, p, prop))

    def model(key, nm, kind, t):
        return rec('Model', L(uid(*key)), named(nm, 'Model'), S(kind), kids=[
            rec('Version', I(232)),
            props70(P('Lcl Translation', 'Lcl Translation', '', 'A', *[float(x) for x in t]),
                    P('Lcl Rotation', 'Lcl Rotation', '', 'A', 0.0, 0.0, 0.0),
                    P('Lcl Scaling', 'Lcl Scaling', '', 'A', 1.0, 1.0, 1.0),
                    P('DefaultAttributeIndex', 'int', 'Integer', '', 0), P('InheritType', 'enum', '', '', 1)),
            rec('MultiLayer', I(0)), rec('MultiTake', I(0)), rec('Shading', C(1)), rec('Culling', S('CullingOff'))])

    def layer(kind, nm, mapping, ref, *arrays):
        return rec(kind, I(0), kids=[rec('Version', I(101)), rec('Name', S(nm)), rec('MappingInformationType', S(mapping)),
                                     rec('ReferenceInformationType', S(ref))] + list(arrays))

    for b, (parent, pos) in bones.items():
        local = (np.array(pos) - (np.array(bones[parent][1]) if parent else 0)) * flip * CM
        objects.append(model(('bone', b), b, 'LimbNode', local))
        objects.append(rec('NodeAttribute', L(uid('attr', b)), named(b, 'NodeAttribute'), S('LimbNode'), kids=[
            rec('TypeFlags', S('Skeleton')), props70(P('Size', 'double', 'Number', '', 10.0))]))
        join(uid('bone', b), uid('bone', parent) if parent else 0)
        join(uid('attr', b), uid('bone', b))
    posed = [(uid('bone', b), np.array(p) * flip * CM) for b, (_, p) in bones.items()]
    mats_done = {}
    for M in meshes:
        mn = M['name']
        geo, node = uid('geo', mn), uid('mesh', mn)
        at = np.array(M.get('at', (0, 0, 0)), float)
        pts = (np.asarray(M['v'], float) - at) * flip * CM
        idx, nor, uv = [], [], []
        k = 0
        for q in M['polys']:            # (mirrored, so each face goes round the other way)
            n = len(q)
            order = [0] + list(range(n - 1, 0, -1))
            idx += [q[i] for i in order[:-1]] + [-q[order[-1]] - 1]
            nor += [M['normals'][k + i] * flip for i in order]
            uv += [M['uv'][k + i] for i in order]
            k += n
        uv = np.round(np.array(uv), 5)
        uvs, uvi = np.unique(uv, axis=0, return_inverse=True)
        # (few enough digits that the file packs small: a hundredth of a millimetre, a normal to half a degree)
        pts = np.round(pts, 3)
        nors, nori = np.unique(np.round(np.array(nor), 2), axis=0, return_inverse=True)
        many = len(M['materials']) > 1
        tint = []
        if M.get('colors') is not None:         # light baked into the corners (r, g, b; how much it counts = 1)
            cc, k = [], 0
            for q in M['polys']:
                cc += [M['colors'][k + i] for i in [0] + list(range(len(q) - 1, 0, -1))]; k += len(q)
            cols, coli = np.unique(np.round(np.array(cc), 2), axis=0, return_inverse=True)
            tint = [layer('LayerElementColor', 'Col', 'ByPolygonVertex', 'IndexToDirect', rec('Colors', A('d', np.concatenate([cols, np.ones((len(cols), 1))], 1))), rec('ColorIndex', A('i', coli.reshape(-1))))]
        objects.append(rec('Geometry', L(geo), named(mn, 'Geometry'), S('Mesh'), kids=[
            rec('GeometryVersion', I(124)), rec('Vertices', A('d', pts)), rec('PolygonVertexIndex', A('i', np.array(idx, int))),
            layer('LayerElementNormal', '', 'ByPolygonVertex', 'IndexToDirect', rec('Normals', A('d', nors)), rec('NormalsIndex', A('i', nori.reshape(-1)))),
            layer('LayerElementUV', 'UVMap', 'ByPolygonVertex', 'IndexToDirect', rec('UV', A('d', uvs)), rec('UVIndex', A('i', uvi.reshape(-1)))),
            *tint,
            layer('LayerElementMaterial', '', 'ByPolygon' if many else 'AllSame', 'IndexToDirect',
                  rec('Materials', A('i', np.array(M['mat'] if many else [0], int)))),
            rec('Layer', I(0), kids=[rec('Version', I(100))] + [rec('LayerElement', kids=[rec('Type', S(t)), rec('TypedIndex', I(0))])
                                                                for t in ('LayerElementNormal', 'LayerElementUV') + (('LayerElementColor',) if tint else ()) + ('LayerElementMaterial',)])]))
        objects.append(model(('mesh', mn), mn, 'Mesh', at * flip * CM))
        join(node, 0); join(geo, node)
        for m in M['materials']:
            if m not in mats_done:
                mats_done[m] = uid('material', m)
                objects.append(rec('Material', L(mats_done[m]), named(m, 'Material'), S(''), kids=[
                    rec('Version', I(102)), rec('ShadingModel', S('Phong')), rec('MultiLayer', I(0)),
                    props70(P('DiffuseColor', 'Color', '', 'A', 1.0, 1.0, 1.0), P('SpecularFactor', 'Number', '', 'A', 0.0),
                            P('Shininess', 'Number', '', 'A', 2.0), P('ShininessExponent', 'Number', '', 'A', 2.0), P('ReflectionFactor', 'Number', '', 'A', 0.0))]))
                if M.get('texture'):
                    f = M['texture']
                    tx, vd = uid('texture', m), uid('video', f)
                    objects.append(rec('Texture', L(tx), named(m, 'Texture'), S(''), kids=[
                        rec('Type', S('TextureVideoClip')), rec('Version', I(202)), rec('TextureName', named(m, 'Texture')),
                        rec('Media', named(f, 'Video')), rec('FileName', S(f)), rec('RelativeFilename', S(f)), props70(P('UseMaterial', 'bool', '', '', 1))]))
                    if ('v', f) not in mats_done:
                        mats_done[('v', f)] = 1
                        objects.append(rec('Video', L(vd), named(f, 'Video'), S('Clip'), kids=[
                            rec('Type', S('Clip')), props70(P('Path', 'KString', 'Url', '', f)), rec('UseMipMap', I(0)), rec('Filename', S(f)), rec('RelativeFilename', S(f))]))
                    join(tx, mats_done[m], 'DiffuseColor'); join(vd, tx)
            join(mats_done[m], node)
        posed.append((node, at * flip * CM))
        if M.get('w') is not None and bones:
            skin = uid('skin', mn)
            objects.append(rec('Deformer', L(skin), named(mn, 'Deformer'), S('Skin'), kids=[rec('Version', I(101)), rec('Link_DeformAcuracy', D(50.0))]))
            join(skin, geo)
            per = {b: ([], []) for b in bones}
            for i, ws in enumerate(M['w']):
                for b, x in ws:
                    if x > 1e-4:
                        per[b][0].append(i); per[b][1].append(x)
            for b, (ii, ww) in per.items():
                cl, bp = uid('cluster', mn, b), np.array(bones[b][1]) * flip * CM
                kids = [rec('Version', I(100)), rec('UserData', S(''), S(''))]
                if ii:
                    kids += [rec('Indexes', A('i', np.array(ii, int))), rec('Weights', A('d', np.array(ww, float)))]
                kids += [rec('Transform', A('d', m16(at * flip * CM - bp))), rec('TransformLink', A('d', m16(bp)))]
                objects.append(rec('Deformer', L(cl), named(b, 'SubDeformer'), S('Cluster'), kids=kids))
                join(cl, skin); join(uid('bone', b), cl)
    if bones:
        objects.append(rec('Pose', L(uid('pose')), named(name, 'Pose'), S('BindPose'), kids=[
            rec('Type', S('BindPose')), rec('Version', I(100)), rec('NbPoseNodes', I(len(posed)))] + [
            rec('PoseNode', kids=[rec('Node', L(n)), rec('Matrix', A('d', m16(t)))]) for n, t in posed]))
    f = os.path.basename(path)
    about = [('ApplicationVendor', 'WizardsVRC'), ('ApplicationName', 'Tools/blender'), ('ApplicationVersion', '1')]
    info = [P('DocumentUrl', 'KString', 'Url', '', f), P('SrcDocumentUrl', 'KString', 'Url', '', f)]
    for g in ('Original', 'LastSaved'):
        info += [P(g, 'Compound', '', '')] + [P(g + '|' + k, 'KString', '', '', v) for k, v in about] + [P(g + '|DateTime_GMT', 'DateTime', '', '', '01/01/1970 00:00:00.000')]
        if g == 'Original':
            info += [P('Original|FileName', 'KString', '', '', f)]
    stamp = (('Version', 1000), ('Year', 2026), ('Month', 12), ('Day', 23), ('Hour', 12), ('Minute', 0), ('Second', 0), ('Millisecond', 0))
    header = rec('FBXHeaderExtension', kids=[
        rec('FBXHeaderVersion', I(1003)), rec('FBXVersion', I(fbx.VERSION)), rec('EncryptionType', I(0)),
        rec('CreationTimeStamp', kids=[rec(k, I(v)) for k, v in stamp]), rec('Creator', S(CREATOR)),
        rec('SceneInfo', named('GlobalInfo', 'SceneInfo'), S('UserData'), kids=[rec('Type', S('UserData')), rec('Version', I(100)),
            rec('MetaData', kids=[rec('Version', I(100)), rec('Title', S(name)), rec('Subject', S('')), rec('Author', S('WizardsVRC')), rec('Keywords', S('')),
                                  rec('Revision', S('')), rec('Comment', S('Original art made for WizardsVRC.'))]), props70(*info)])])
    settings = rec('GlobalSettings', kids=[rec('Version', I(1000)), props70(
        P('UpAxis', 'int', 'Integer', '', 1), P('UpAxisSign', 'int', 'Integer', '', 1), P('FrontAxis', 'int', 'Integer', '', 2), P('FrontAxisSign', 'int', 'Integer', '', 1),
        P('CoordAxis', 'int', 'Integer', '', 0), P('CoordAxisSign', 'int', 'Integer', '', 1), P('OriginalUpAxis', 'int', 'Integer', '', -1), P('OriginalUpAxisSign', 'int', 'Integer', '', 1),
        P('UnitScaleFactor', 'double', 'Number', '', 1.0), P('OriginalUnitScaleFactor', 'double', 'Number', '', 1.0),
        P('AmbientColor', 'ColorRGB', 'Color', '', 0.0, 0.0, 0.0), P('DefaultCamera', 'KString', '', '', 'Producer Perspective'), P('TimeMode', 'enum', '', '', 6),
        P('TimeSpanStart', 'KTime', 'Time', '', 0), P('TimeSpanStop', 'KTime', 'Time', '', 46186158000), P('CustomFrameRate', 'double', 'Number', '', 30.0))])
    documents = rec('Documents', kids=[rec('Count', I(1)), rec('Document', L(uid('document')), S('Scene'), S('Scene'), kids=[
        props70(P('SourceObject', 'object', '', ''), P('ActiveAnimStackName', 'KString', '', '', '')), rec('RootNode', L(0))])])
    kinds = ('NodeAttribute', 'Geometry', 'Model', 'Pose', 'Deformer', 'Material', 'Texture', 'Video')
    objects.sort(key=lambda o: kinds.index(o[0]))
    count = [(k, sum(o[0] == k for o in objects)) for k in kinds]
    definitions = fbx.definitions([('GlobalSettings', 1)] + [c for c in count if c[1]])
    connections = rec('Connections', kids=[rec('C', S('OO'), L(a), L(b)) if p is None else rec('C', S('OP'), L(a), L(b), S(p)) for a, b, p in links])
    raw = fbx.encode([header, rec('FileId', R(fbx.FILE_ID)), rec('CreationTime', S(fbx.TIME_ID)), rec('Creator', S(CREATOR)), settings, documents, rec('References'),
                      definitions, rec('Objects', kids=objects), connections, rec('Takes', kids=[rec('Current', S(''))])])
    with open(path, 'wb') as h:
        h.write(raw)
    return len(raw)
