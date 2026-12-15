"""Binary FBX 7.x: read into a tree that keeps every property's type and whether a node closes with a null record,
and write the tree back.

Tools/fbx_binary.py builds FBX files from scratch; this one edits an existing file in place: a file read and written
back unchanged comes out with the same tree, record for record, so a model's bind pose, armature and settings survive
the edits psxify.py makes."""
import struct, zlib
import numpy as np

class Node:
    def __init__(s, name, props, types, kids, sentinel):
        s.name, s.props, s.types, s.kids, s.sentinel = name, props, types, kids, sentinel
    def find(s, name): return next((k for k in s.kids if k.name == name), None)
    def all(s, name): return [k for k in s.kids if k.name == name]

ARR = {b'f': '<f4', b'd': '<f8', b'l': '<i8', b'i': '<i4', b'b': '<u1'}
DT = {np.dtype('<f4'): b'f', np.dtype('<f8'): b'd', np.dtype('<i8'): b'l', np.dtype('<i4'): b'i', np.dtype('<u1'): b'b'}

def read(path):
    data = open(path, 'rb').read()
    assert data[:21] == b'Kaydara FBX Binary  \x00'
    ver = struct.unpack_from('<I', data, 23)[0]; assert ver < 7500, 'only 7.4 and older here'
    def node(pos):
        end, nprops, plen = struct.unpack_from('<III', data, pos); pos += 12
        nlen = data[pos]; pos += 1
        if end == 0: return None, pos
        name = data[pos:pos + nlen].decode('ascii'); pos += nlen
        props, types = [], []
        for _ in range(nprops):
            t = data[pos:pos + 1]; pos += 1; types.append(t)
            if t == b'Y': props.append(struct.unpack_from('<h', data, pos)[0]); pos += 2
            elif t == b'C': props.append(data[pos]); pos += 1
            elif t == b'I': props.append(struct.unpack_from('<i', data, pos)[0]); pos += 4
            elif t == b'F': props.append(struct.unpack_from('<f', data, pos)[0]); pos += 4
            elif t == b'D': props.append(struct.unpack_from('<d', data, pos)[0]); pos += 8
            elif t == b'L': props.append(struct.unpack_from('<q', data, pos)[0]); pos += 8
            elif t in ARR:
                n, enc, clen = struct.unpack_from('<III', data, pos); pos += 12
                raw = data[pos:pos + clen]; pos += clen
                if enc == 1: raw = zlib.decompress(raw)
                props.append(np.frombuffer(raw, dtype=ARR[t], count=n).copy())
            elif t in (b'S', b'R'):
                n = struct.unpack_from('<I', data, pos)[0]; pos += 4; props.append(data[pos:pos + n]); pos += n
            else: raise ValueError(t)
        kids = []; sentinel = False
        while pos < end:
            k, pos = node(pos)
            if k is None: sentinel = True; break
            kids.append(k)
        return Node(name, props, types, kids, sentinel), end
    root, pos = [], 27
    while True:
        n, pos = node(pos)
        if n is None: break
        root.append(n)
    return dict(header=data[:27], footer_id=data[pos:pos + 16], version=ver, nodes=root)

def write(doc, path):
    out = bytearray(doc['header'])
    def prop(t, v):
        b = bytearray(t)
        if t == b'Y': b += struct.pack('<h', v)
        elif t == b'C': b += struct.pack('<B', 1 if v else 0)
        elif t == b'I': b += struct.pack('<i', v)
        elif t == b'F': b += struct.pack('<f', v)
        elif t == b'D': b += struct.pack('<d', v)
        elif t == b'L': b += struct.pack('<q', v)
        elif t in ARR:
            a = np.ascontiguousarray(v, dtype=ARR[t]); raw = a.tobytes()
            if len(raw) > 128: comp = zlib.compress(raw, 6); b += struct.pack('<III', len(a), 1, len(comp)) + comp
            else: b += struct.pack('<III', len(a), 0, len(raw)) + raw
        elif t in (b'S', b'R'):
            v = v.encode('utf-8') if isinstance(v, str) else v; b += struct.pack('<I', len(v)) + v
        return bytes(b)
    def node(n):
        start = len(out)
        pl = b''.join(prop(t, v) for t, v in zip(n.types, n.props))
        nm = n.name.encode('ascii')
        out.extend(struct.pack('<III', 0, len(n.types), len(pl)) + bytes([len(nm)]) + nm + pl)
        for k in n.kids: node(k)
        if n.kids or n.sentinel: out.extend(b'\x00' * 13)
        struct.pack_into('<I', out, start, len(out))
    for n in doc['nodes']: node(n)
    out.extend(b'\x00' * 13)
    out.extend(doc['footer_id']); out.extend(b'\x00' * 4)
    pad = ((len(out) + 15) & ~15) - len(out)
    out.extend(b'\x00' * (pad if pad else 16))
    out.extend(struct.pack('<I', doc['version'])); out.extend(b'\x00' * 120)
    out.extend(b'\xf8\x5a\x8c\x6a\xde\xf5\xd9\x7e\xec\xe9\x0c\xe3\x75\x8f\x29\x0b')
    open(path, 'wb').write(bytes(out))

def same(a, b, path='root'):
    """Compare two trees; returns a list of differences."""
    d = []
    if a.name != b.name or a.types != b.types or a.sentinel != b.sentinel or len(a.kids) != len(b.kids):
        return ['%s/%s: node differs (%s %s %s %s)' % (path, a.name, a.name, b.name, a.sentinel, b.sentinel)]
    for x, y in zip(a.props, b.props):
        if isinstance(x, np.ndarray):
            if not np.array_equal(x, y): d.append(path + '/' + a.name + ': array differs')
        elif x != y: d.append(path + '/' + a.name + ': %r != %r' % (x, y))
    for k1, k2 in zip(a.kids, b.kids): d += same(k1, k2, path + '/' + a.name)
    return d
