"""Pictures of finished models, lit as the game's own shader lights them (Shaders/PSX.shader), to look at while modelling."""
import math

import numpy as np
from PIL import Image, ImageDraw

from . import native
from .sculpt import euler

lin = lambda c: np.where(np.asarray(c, float) <= 0.04045, np.asarray(c, float) / 12.92, ((np.asarray(c, float) + 0.055) / 1.055) ** 2.4)
srgb = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
SUN = -(euler(50, -30, 0) @ np.array([0, 0, 1.0]))
SUN_C, SKY, EQ, GR, TINT = lin([1, 0.9, 0.78]) * 1.1, lin([0.62, 0.6, 0.9]), lin([0.65, 0.52, 0.55]), lin([0.35, 0.28, 0.3]), lin([0.32, 0.24, 0.62]) * 0.35


def lights(n, sun=None):
    s = SUN if sun is None else sun
    y = n[..., 1:2]
    amb = np.where(y > 0, EQ + (SKY - EQ) * np.clip(y, 0, 1), EQ + (GR - EQ) * np.clip(-y, 0, 1))
    d = (n @ s)[..., None]
    return np.clip(amb + SUN_C * np.maximum(0, d) + TINT * np.clip(0.5 - d * 0.5, 0, 1), 0, 2)


def linear_sheet(img):
    o = img.copy().astype(float)
    o[..., :3] = lin(o[..., :3] / 255) * 255
    return np.clip(o + 0.5, 0, 255).astype(np.uint8)


def look(eye, target, up=(0, 1, 0)):
    f = np.array(target, float) - np.array(eye, float); f /= np.linalg.norm(f)
    r = np.cross(up, f); r /= np.linalg.norm(r) + 1e-12
    return np.stack([r, np.cross(f, r), f]), np.array(eye, float)


class Canvas:
    def __init__(self, w, h, back=(0.16, 0.14, 0.13), scale=1):
        self.w, self.h = w, h
        self.z = np.full((h, w), 1e9, np.float32)
        self.rgb = np.zeros((h, w, 3), np.float32); self.rgb[:] = lin(back)

    def camera(self, eye, target, fov=30.0):
        self.R, self.eye = look(eye, target)
        self.k = self.h / 2 / math.tan(math.radians(fov) / 2)

    def tris(self, P, N, uv, tex, sheets, tint=None, light=None, twosided=False, glow=True):
        """P (n,3,3) points, N normals, uv; tex (n) sheet numbers (-1 = none), sheets in linear colour."""
        c = (P - self.eye) @ self.R.T
        z = c[..., 2]
        ok = (z > 0.05).all(1)
        c, z = c[ok], z[ok]
        x = self.w / 2 + c[..., 0] / z * self.k; y = self.h / 2 - c[..., 1] / z * self.k
        q = np.stack([x, y, z, 1 / z], -1)
        L = lights(N[ok]) if light is None else light[ok]
        T = np.ones((ok.sum(), 3)) if tint is None else np.broadcast_to(tint, (len(P), 3))[ok]
        native.draw(q, uv[ok], L, T, np.asarray(tex)[ok], sheets, self.z, self.rgb, twosided, glow)

    def picture(self, sat=1.15):
        c = self.rgb
        g = (c @ np.array([0.299, 0.587, 0.114]))[..., None]
        c = np.maximum(0, g + (c - g) * sat)
        return Image.fromarray((np.clip(srgb(c), 0, 1) * 255).astype(np.uint8))


def triangles(m, pose=None):
    v = m.v if pose is None else pose
    return v[m.corner_v][m.tri_corner], m.normals[m.tri_corner], m.uv[m.tri_corner]


def pose(m, turns, moves=None):
    """The model's points with joints turned: turns bone -> Euler degrees (as the game's clips give them)."""
    W = {}
    for b, (parent, p) in m.bones.items():
        L = np.eye(4); L[:3, :3] = euler(*turns.get(b, (0, 0, 0)))
        L[:3, 3] = np.array(p) - (np.array(m.bones[parent][1]) if parent else 0) + (moves or {}).get(b, 0)
        W[b] = (W[parent] if parent else np.eye(4)) @ L
    out = np.zeros_like(m.v)
    for i, ws in enumerate(m.w):
        for b, x in ws:
            out[i] += x * (W[b][:3, :3] @ (m.v[i] - np.array(m.bones[b][1])) + W[b][:3, 3])
    return out


def shot(m, size=(300, 380), yaw=25, pitch=8, fov=28, pose_=None, back=(0.16, 0.14, 0.13), zoom=1.0, tint=None, box=None):
    P, N, uv = triangles(m, pose_)
    lo, hi = (P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0)) if box is None else box
    c = (lo + hi) / 2
    r = max((hi[1] - lo[1]) / 2, math.hypot(hi[0] - lo[0], hi[2] - lo[2]) / 2 * size[1] / size[0]) * 1.08
    d = r / math.tan(math.radians(fov) / 2) / zoom
    dirn = euler(pitch, yaw, 0) @ np.array([0, 0, -1.0])
    cv = Canvas(size[0], size[1], back)
    cv.camera(c + dirn * (d + r * 0.6), c, fov)
    # The sun a little to the camera's left, so the front of a model that faces away from the game's sun is still readable.
    s = euler(38, yaw + 35, 0) @ np.array([0, 0, -1.0])
    sheets, tex, t, L = [linear_sheet(m.image if m.image.shape[0] else np.full((4, 4, 4), 255, np.uint8))], np.zeros(len(P), int), None, lights(N, s)
    if tint:                    # slot -> colour, or for the game's own tiles (picture, colour, metres a tile)
        look = [tint.get(x, (1, 1, 1)) for x in m.materials]
        t = np.array([lin(x[1] if isinstance(x[0], str) else x) for x in look])[m.mat][m.tri_face]
        for k, x in enumerate(look):
            if isinstance(x[0], str):
                on = (m.mat == k)[m.tri_face]
                tex[on] = len(sheets); sheets.append(linear_sheet(np.asarray(Image.open(x[0]).convert('RGBA'))) | np.array([0, 0, 0, 255], np.uint8))
                an = np.abs(N[on]); w2 = np.where((an[..., 1] > .6)[..., None], P[on][..., [0, 2]], np.where((an[..., 0] > an[..., 2])[..., None], P[on][..., [2, 1]], P[on][..., [0, 1]]))
                uv = uv.copy(); uv[on] = w2 / x[2]
    if getattr(m, 'colors', None) is not None:
        L = L * m.colors[m.tri_corner]
    cv.tris(P, N, uv, tex, sheets, tint=t, light=L)
    return cv.picture()


def sheet(models, path, cols=6, size=(260, 320), yaws=(28,), pitch=8, label=True, tints=None, poses=None, zoom=1.0):
    cells = []
    for i, m in enumerate(models):
        for y in yaws:
            im = shot(m, size, y, pitch, tint=(tints or {}).get(m.name), pose_=None if not poses else poses(m), zoom=zoom)
            if label:
                ImageDraw.Draw(im).text((6, 5), '%s  %d tris' % (m.name, m.tris), fill=(235, 225, 200))
            cells.append(im)
    cols = min(cols, len(cells))
    rows = math.ceil(len(cells) / cols)
    out = Image.new('RGB', (cols * size[0], rows * size[1]), (30, 27, 25))
    for i, im in enumerate(cells):
        out.paste(im, (i % cols * size[0], i // cols * size[1]))
    out.save(path, quality=90)
    return out.size
