# Flatten the facade: a vertical wall whose horizontals meet at (VU, HOR). Run inside Blender (numpy).
import bpy, numpy as np, sys
W, H, HOR, U0 = 2560, 1440, 1050.0, 1100.0
def load(p):
    im = bpy.data.images.load(p); w, h = im.size
    a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im)
    return a.reshape(h, w, 4)[::-1].copy()
def save(a, p):
    h, w = a.shape[:2]; im = bpy.data.images.new("o", w, h, alpha=True)
    im.pixels.foreach_set(np.ascontiguousarray(a[::-1], np.float32).ravel())
    im.filepath_raw = p; im.file_format = 'PNG'; im.save(); bpy.data.images.remove(im)
def sample(a, u, v):
    h, w = a.shape[:2]
    u = np.clip(u, 0, w - 1.001); v = np.clip(v, 0, h - 1.001)
    i, j = u.astype(int), v.astype(int); fu, fv = (u - i)[..., None], (v - j)[..., None]
    return (a[j, i] * (1 - fu) * (1 - fv) + a[j, i + 1] * fu * (1 - fv) + a[j + 1, i] * (1 - fu) * fv + a[j + 1, i + 1] * fu * fv)
# image (u,v) <-> flat (s,t); scale is 1 at column U0
def to_flat(u, v, VU): k = (VU - U0) / (VU - u); return (VU - U0) * k - (VU - U0) + U0, HOR + (v - HOR) * k
def to_img(s, t, VU): k = (s - U0 + (VU - U0)) / (VU - U0); u = VU - (VU - U0) / k; return u, HOR + (t - HOR) / k
