"""native.c, compiled on first use (needs a C compiler: cc) and called from numpy."""
import ctypes
import hashlib
import os
import subprocess
import tempfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
_lib = None


def lib():
    global _lib
    if _lib is None:
        src = os.path.join(HERE, 'native.c')
        tag = hashlib.md5(open(src, 'rb').read()).hexdigest()[:10]
        out = os.path.join(tempfile.gettempdir(), 'wizardsvrc_psxkit_%s.so' % tag)
        if not os.path.exists(out):
            subprocess.check_call(['cc', '-O3', '-march=native', '-ffast-math', '-shared', '-fPIC', '-w', src, '-o', out + '.tmp', '-lm'])
            os.replace(out + '.tmp', out)
        _lib = ctypes.CDLL(out)
    return _lib


def _f(a):
    a = np.ascontiguousarray(a, np.float32)
    return a, a.ctypes.data_as(ctypes.POINTER(ctypes.c_float))


def _i(a):
    a = np.ascontiguousarray(a, np.int32)
    return a, a.ctypes.data_as(ctypes.POINTER(ctypes.c_int))


def open_sky(tris, pts, nrm, rays=28, reach=0.5, ground=None):
    t, tp = _f(tris.reshape(-1, 9)); p, pp = _f(pts); n, np_ = _f(nrm)
    out = np.zeros(len(p), np.float32)
    lib().open_sky(tp, len(t), pp, np_, len(p), rays, ctypes.c_float(reach), ctypes.c_float(-1e9 if ground is None else ground), out.ctypes.data_as(ctypes.POINTER(ctypes.c_float)))
    return out


def escapes(tris, pts, nrm, rays=220, ground=None):
    t, tp = _f(tris.reshape(-1, 9)); p, pp = _f(pts); n, np_ = _f(nrm)
    out = np.zeros(len(p), np.float32)
    lib().escapes(tp, len(t), pp, np_, len(p), rays, ctypes.c_float(-1e9 if ground is None else ground), out.ctypes.data_as(ctypes.POINTER(ctypes.c_float)))
    return out


def flats(tris, gap=.005, cosang=.9998, least=1e-4, most=400000):
    """Pairs of triangles in one plane that cover each other: (pairs, [(covered, how far the second is in front of the first, x, y, z)])."""
    t, tp = _f(tris.reshape(-1, 9)); pair = np.zeros((most, 2), np.int32); out = np.zeros((most, 5), np.float32)
    n = min(most, lib().flats(tp, len(t), ctypes.c_float(gap), ctypes.c_float(cosang), ctypes.c_float(least), most, pair.ctypes.data_as(ctypes.POINTER(ctypes.c_int)), out.ctypes.data_as(ctypes.POINTER(ctypes.c_float))))
    return pair[:n], out[:n].astype(float)


def sides(tris, pts, dirs, far=60.0):
    """(looks that first meet a front, looks that first meet a back) from each place, over the given ways."""
    t, tp = _f(tris.reshape(-1, 9)); p, pp = _f(pts); d, dp = _f(dirs); out = np.zeros((len(p), 2), np.float32)
    lib().sides(tp, len(t), pp, len(p), dp, len(d), ctypes.c_float(far), out.ctypes.data_as(ctypes.POINTER(ctypes.c_float))); return out


def cast(tris, pts, dirs, far=60.0, owner=None, mine=None):
    """One look from each place: (the triangle it meets first, or -1, how far off). owner, mine: whose each triangle is and who's looking, so that nothing meets itself."""
    t, tp = _f(tris.reshape(-1, 9)); p, pp = _f(pts); d, dp = _f(np.broadcast_to(dirs, np.shape(pts))); who = np.zeros(len(p), np.int32); dist = np.zeros(len(p), np.float32)
    lib().cast(tp, len(t), pp, dp, len(p), ctypes.c_float(far), who.ctypes.data_as(ctypes.POINTER(ctypes.c_int)), dist.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), None if mine is None else _i(owner)[1], None if mine is None else _i(mine)[1]); return who, dist


def lay_out(uv, w, h, fat=0.8):
    u, up = _f(uv.reshape(-1, 6))
    tid = np.zeros(w * h, np.int32); bary = np.zeros((w * h, 3), np.float32)
    lib().lay_out(up, len(u), w, h, ctypes.c_float(fat), tid.ctypes.data_as(ctypes.POINTER(ctypes.c_int)), bary.ctypes.data_as(ctypes.POINTER(ctypes.c_float)))
    return tid, bary


def draw(xyzw, uv, light, tint, tex, sheets, zbuf, rgb, twosided=False, glow=True):
    h, w = zbuf.shape
    x, xp = _f(xyzw.reshape(-1, 12)); u, up = _f(uv.reshape(-1, 6)); l, lp = _f(light.reshape(-1, 9)); k, kp = _f(tint); t, tp = _i(tex)
    sheets = [np.ascontiguousarray(s, np.uint8) for s in sheets]
    ptr = (ctypes.c_void_p * max(1, len(sheets)))(*[s.ctypes.data for s in sheets])
    sz, szp = _i(np.array([[s.shape[1], s.shape[0]] for s in sheets] or [[1, 1]]))
    lib().draw(xp, up, lp, kp, tp, len(x), ptr, szp, w, h, zbuf.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), rgb.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), int(twosided), int(glow))


def pack(tri, chart, n, size, first, skirt=0.95):
    """Lays charts out on a size x size sheet. Returns (texels a metre, [(x, y, on its side)] a chart), or (0, None)."""
    t, tp = _f(tri.reshape(-1, 6)); c, cp = _i(chart)
    place = np.zeros((int(n), 3), np.int32)
    f = lib().pack; f.restype = ctypes.c_float
    k = f(tp, cp, len(c), int(n), int(size), ctypes.c_float(skirt), ctypes.c_float(first), place.ctypes.data_as(ctypes.POINTER(ctypes.c_int)))
    return k, place


def touching(tris, piece, near=.002):
    """Which pieces of a thing hang together: a number each, the same for all that touch (within 'near'), however far round. piece: whose each triangle is, 0 up."""
    t, tp = _f(tris.reshape(-1, 9)); p, pp = _i(piece); n = int(p.max()) + 1 if len(p) else 0; root = np.zeros(max(1, n), np.int32)
    lib().touching(tp, pp, len(t), n, ctypes.c_float(near), root.ctypes.data_as(ctypes.POINTER(ctypes.c_int)), None, 0); return root[:n]
