"""The Sunfire Wyrm's measures: how long and thick each length of its body is, where its jaw hinges and its breath leaves, and the pose it
strikes on its card. (Its shape and its skin are modelled in Blender with everything else: Tools/blender/props_wyrm.py, family Wyrm.)

    python3 Tools/make_sunfire_wyrm.py       writes Assets/WizardsVRC/Editor/WyrmMeshData.cs, which the scene builder puts the
                                             dragon together by (WizardsVRCSceneBuilder.Wyrm.cs)

Its five parts (metres, +Z forward, +Y up; a dragon of size 1):
    Head      pivot at the back of the skull; Jaw: the lower jaw, pivot at its hinge (the game swings it open)
    Segment   one length of body: radius 0.5, 1 long (the game scales it to each segment's girth)
    SegmentLegs  the same with a pair of legs
    Tail      the last length: it tapers to a point in a tuft of flame

build_all() gives those meshes to Tools/preview_sunfire_wyrm.py and Tools/export_sunfire_wyrm.py, straight from the sculpture (it needs
Blender's Python module, as Tools/blender does: pip install bpy numpy pillow), so what they draw and write is the model the game gets.
"""
import math
import os
import sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIN_OUT = os.path.join(ROOT, 'Assets', 'WizardsVRC', 'Models', 'Wyrm', 'Wyrm.png')
CS_OUT = os.path.join(ROOT, 'Assets', 'WizardsVRC', 'Editor', 'WyrmMeshData.cs')
PARTS = ('Head', 'Jaw', 'Segment', 'SegmentLegs', 'Tail')

# Body segments: girth along the dragon, and which carry legs.
SEGMENTS = 24
LEG_SEGMENTS = (4, 14)
SEGMENT_LENGTH = 0.59            # each overlaps its neighbours (they are 0.38 apart)
MOUTH = (0.0, -0.03, 0.86)       # where its breath leaves, in the head
MANE = (0.0, 0.3, -0.25)         # where its mane burns
JAW_HINGE = (0.0, -0.085, 0.2)   # the lower jaw's pivot, in the head


TAIL_SCALE = (0.44, 0.59)        # the tail piece's own width and length (its tuft is far wider than the tail)


def segment_scale(i):
    """Segment i's transform scale: (across, along). The body meshes are 1 across and 1 long."""
    if i == SEGMENTS - 1:
        return TAIL_SCALE
    return (2.0 * segment_radius(i), SEGMENT_LENGTH)


def segment_radius(i):
    """Segment i's radius: a slim neck, thickest through the shoulders, tapering to the tail."""
    if i <= 3:
        f = i / 3.0
        return 0.2 + 0.07 * (f * f * (3.0 - 2.0 * f))
    if i <= 9:
        return 0.27
    return 0.27 + (0.085 - 0.27) * ((i - 9) / 13.0) ** 1.1


# ---------------------------------------------------------------------- the pose on its card

# The dragon as its card shows it (and as a minion's unstaged cast sends it along the spell's path): reared in an S,
# its head lunging out to the right with its jaws open, its tail trailing off below. It is laid out as the card sees
# it: x to the right of the picture, y up it, z away from the eye; the curve its body lies along, tail first; its head
# sits on the last point but one, looking at the last. POSE_TURN is how the builder turns a flying creature for its
# card (WizardsVRCSceneBuilder.RenderArtSubject: three-quarter view, pitched into its dive), so the pose is turned
# back by it to get the dragon itself (metres, +Z the way it faces, +Y up, standing on the origin).
POSE_VIEW = (
    (-3.7, -1.2, 0.5), (-2.7, -1.6, 0.1), (-1.5, -1.5, -0.4), (-0.4, -1.0, -0.6), (0.1, -0.3, -0.3), (-0.6, 0.2, 0.3),
    (-1.7, 0.35, 0.8), (-2.5, 0.8, 0.7), (-2.2, 1.45, 0.3), (-1.1, 1.65, -0.1), (0.1, 1.4, -0.5), (1.0, 1.05, -0.8),
    (2.1, 0.8, -1.2),
)
POSE_TURN = (20.0, 145.0)        # pitch, then yaw (degrees)
POSE_HEAD_SCALE = 1.6            # its head looms: bigger than life, the neck swelling to meet it
POSE_NECK_SWELL = 0.45
POSE_NECK_SEGMENTS = 8
POSE_JAW_DEGREES = 34.0


def pose_way():
    """POSE_VIEW turned back from the card's view into the dragon's own space, and stood on the ground."""
    px, py = math.radians(POSE_TURN[0]), math.radians(POSE_TURN[1])
    rx = np.array([[1, 0, 0], [0, math.cos(px), -math.sin(px)], [0, math.sin(px), math.cos(px)]])
    ry = np.array([[math.cos(py), 0, math.sin(py)], [0, 1, 0], [-math.sin(py), 0, math.cos(py)]])
    turn = ry @ rx
    pts = [turn.T @ np.array(q, dtype=float) for q in POSE_VIEW]
    low = min(q[1] for q in pts)
    return [q + np.array([0.0, 0.7 - low, 0.0]) for q in pts]


def card_pose():
    """{'head': (position, forward, up, scale), 'jaw': degrees open, 'segs': [(position, forward, up, scale)] neck to
    tail}: each segment's scale multiplies its usual one (segment_scale)."""
    import sunfire_wyrm_flight as flight
    w = flight.Wyrm()
    w.way = pose_way()
    w._begin_walk()
    while not w.built:
        w.build_some(8)
    s_head = w.way_s[len(w.way) - 2]
    up = np.array([0.0, 1.0, 0.0])

    def squared(u, d):
        u = u - d * float(np.dot(u, d))
        n = np.linalg.norm(u)
        return u / n if n > 1e-6 else up

    P = w.at(s_head)
    D = flight.norm(w.at(s_head + 0.6) - P)
    head = (P, D, squared(w.up_at(s_head), D), POSE_HEAD_SCALE)
    segs = []
    back = flight.NECK * POSE_HEAD_SCALE
    ahead = P
    last_k = None
    for i in range(SEGMENTS):
        k = 1.0 + POSE_NECK_SWELL * max(0.0, 1.0 - i / float(POSE_NECK_SEGMENTS))
        if last_k is not None:
            back += flight.SPACING * 0.5 * (k + last_k)
        last_k = k
        q = w.at(s_head - back)
        d = flight.norm(ahead - q)
        segs.append((q, d, squared(w.up_at(s_head - back), d), k))
        ahead = q
    return {'head': head, 'jaw': POSE_JAW_DEGREES, 'segs': segs}


def build_all():
    """name -> (vertices (n, 3, 3), uvs on SKIN_OUT (n, 3, 2)), three corners a triangle, wound to face outwards."""
    sys.path.insert(0, os.path.join(ROOT, 'Tools', 'blender'))
    import props
    from psxkit import finish
    from psxkit.sculpt import Sculpt
    finish.fresh()
    done = []
    for name, make, texels, o in props.load()['Wyrm']:          # (as Tools/blender/build.py does it, so every part is where it is on the picture)
        s = Sculpt(name)
        s.hewn = .026
        make(s)
        s.bones = {}
        done.append(finish.make(s, texels, o.get('colours', 40), ground=None, keep_blend=False))
    done.sort(key=lambda m: (-m.image.shape[0], m.name))
    finish.pack_page(done, finish.page_size(done))
    return {m.name: (m.v[m.corner_v[m.tri_corner]], m.uv[m.tri_corner]) for m in sorted(done, key=lambda m: PARTS.index(m.name))}


# ---------------------------------------------------------------------- output

def floats(a):
    return ', '.join('%.4gf' % x if abs(x) > 5e-5 else '0f' for x in a)


def write_cs():
    with open(CS_OUT, 'w') as f:
        f.write('// Generated by Tools/make_sunfire_wyrm.py: do not edit by hand.\n')
        f.write('namespace WizardsVRC.EditorTools\n{\n')
        f.write('    /// <summary>\n')
        f.write("    /// The Sunfire Wyrm's measures: where the parts of Models/Wyrm go (see Tools/make_sunfire_wyrm.py).\n")
        f.write('    /// </summary>\n')
        f.write('    public static class WyrmMeshData\n    {\n')
        f.write('        public const int Segments = %d;\n' % SEGMENTS)
        f.write('        public const float SegmentLength = %.4gf;\n' % SEGMENT_LENGTH)
        f.write('        /// <summary>Each body segment\'s radius, neck to tail (a dragon of size 1).</summary>\n')
        f.write('        public static readonly float[] SegmentRadius = { %s };\n' % floats([segment_radius(i) for i in range(SEGMENTS)]))
        f.write('        /// <summary>Each segment\'s scale across and along (its mesh is 1 across and 1 long; the last is the tail).</summary>\n')
        f.write('        public static readonly float[] SegmentAcross = { %s };\n' % floats([segment_scale(i)[0] for i in range(SEGMENTS)]))
        f.write('        public static readonly float[] SegmentAlong = { %s };\n' % floats([segment_scale(i)[1] for i in range(SEGMENTS)]))
        f.write('        /// <summary>The segments that carry a pair of legs.</summary>\n')
        f.write('        public static readonly int[] LegSegments = { %s };\n' % ', '.join(str(i) for i in LEG_SEGMENTS))
        f.write('        /// <summary>In the head: the lower jaw\'s hinge, where its breath leaves, and where its mane burns.</summary>\n')
        f.write('        public static readonly float[] JawHinge = { %s };\n' % floats(JAW_HINGE))
        f.write('        public static readonly float[] Mouth = { %s };\n' % floats(MOUTH))
        f.write('        public static readonly float[] Mane = { %s };\n' % floats(MANE))
        pose = card_pose()
        f.write('        /// <summary>\n')
        f.write('        /// The dragon posed as on its card: its head (position, forward, up, scale: ten numbers), how far its jaw is\n')
        f.write('        /// open, and each segment the same way, neck to tail (the scale multiplies the segment\'s own).\n')
        f.write('        /// </summary>\n')
        hp, hd, hu, hs = pose['head']
        f.write('        public static readonly float[] PoseHead = { %s };\n' % floats(list(hp) + list(hd) + list(hu) + [hs]))
        f.write('        public const float PoseJawDegrees = %.4gf;\n' % pose['jaw'])
        flat = []
        for q, d, u, k in pose['segs']:
            flat += list(q) + list(d) + list(u) + [k]
        f.write('        public static readonly float[] PoseSegments = { %s };\n' % floats(flat))
        f.write('    }\n}\n')


def main():
    write_cs()
    print('wrote', os.path.relpath(CS_OUT, ROOT))


if __name__ == '__main__':
    main()
