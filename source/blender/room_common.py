"""Shared by the rooms rebuilt from a photo: helpers, a camera in the photo's pixel coordinates, render + depth.
A room script sets ROOM, V0, H and exec's this first. Args: OUT.png WIDTH SAMPLES"""
import bpy, bmesh, math, random, sys, os
import numpy as np
from mathutils import Vector, Matrix, Euler, noise as mnoise
_base = open("/Users/zak/src/site-redesign/blender/basement.py").read()
exec(_base[:_base.index("WALL = textured(")])
exec(_base[_base.index("TOLEX = M("):_base.index("# ================================================================ the room")])
ASSETS = ROOT + "assets/"
F = 2048 * 40 / 36
V0, H = ROOM_V0, ROOM_H
def at(u, v, d):
    """world point seen at photo pixel (u, v), 2048x1152, at depth d"""
    return Vector(((u - 1024) * d / F, d, H - (v - V0) * d / F))
def zz(v, d): return H - (v - V0) * d / F
def xx(u, d): return (u - 1024) * d / F

def pbox(u0, u1, v0, v1, d, depth, m, bev=.004):
    """a box whose front face, at depth d, covers this rectangle of the photo"""
    a, b = at(u0, v1, d), at(u1, v0, d)
    return box(Matrix(), ((a.x + b.x) / 2, d + depth / 2, (a.z + b.z) / 2), (b.x - a.x, depth, b.z - a.z), m, bev)

def taper(p0, p1, r0, r1, m, seg=20):
    p0, p1 = Vector(p0), Vector(p1); ax = p1 - p0
    T = Matrix.Translation(p0) @ ax.to_track_quat("Z", "Y").to_matrix().to_4x4()
    return lathe(T, [(r0, 0), (r1, ax.length)], m, seg)

def image_mat(name, rgb, rough=.6, bump_img=None, strength=1.0):
    """a painted-in-numpy image (rows top-down, 0..1 sRGB) as a material, mapped by UV"""
    h, w = rgb.shape[:2]
    im = bpy.data.images.new(name, w, h, alpha=True)
    a = np.ones((h, w, 4), np.float32); a[..., :3] = rgb[::-1]; im.pixels.foreach_set(a.ravel()); im.pack()
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = im; nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = rough
    return m

def quad(pts, m, name="quad"):
    """four world points, anticlockwise from bottom-left as seen; full UV"""
    o = obj(name, pts, [(0, 1, 2, 3)], m)
    uv = o.data.uv_layers.new()
    want = {0: (0, 0), 1: (1, 0), 2: (1, 1), 3: (0, 1)}
    for li, loop in enumerate(o.data.loops): uv.data[li].uv = want[loop.vertex_index]
    return o

def point(loc, energy, color, size=.03):
    L = bpy.data.lights.new("p", "POINT"); L.energy, L.color, L.shadow_soft_size = energy, color, size
    o = link(bpy.data.objects.new("p", L)); o.location = loc; return o

def area(loc, aim, energy, color, size):
    L = bpy.data.lights.new("a", "AREA"); L.energy, L.color, L.size = energy, color, size
    o = link(bpy.data.objects.new("a", L)); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    o.visible_camera = False; return o

def render(focus, fstop=4.0, exposure=0.0, anim=None):
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (0, 0, 0, 1)
    cam = bpy.data.cameras.new("c"); cam.lens, cam.sensor_width = 40, 36
    cam.shift_y = (V0 - 576) / 2048
    cam.dof.use_dof, cam.dof.focus_distance, cam.dof.aperture_fstop = True, focus, fstop
    co = link(bpy.data.objects.new("c", cam)); co.location = (0, 0, H); co.rotation_euler = (math.pi / 2, 0, 0); sc.camera = co
    sc.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "METAL"; prefs.get_devices()
    for dv in prefs.devices: dv.use = True
    cy = sc.cycles
    cy.device, cy.samples, cy.use_denoising, cy.use_adaptive_sampling = "GPU", SAMPLES, True, True
    cy.sample_clamp_indirect, cy.use_light_tree, cy.max_bounces = 4.0, True, 8
    sc.render.resolution_x, sc.render.resolution_y = WIDTH, WIDTH * 9 // 16
    sc.view_settings.view_transform, sc.view_settings.exposure = "AgX", exposure
    sc.render.image_settings.file_format = "PNG"; sc.render.filepath = OUT
    depth = os.environ.get("DEPTH")
    if depth:                                             # nearness (1.5 m / distance), for the mouse parallax
        om = bpy.data.materials.new("depth"); om.use_nodes = True; nt = om.node_tree
        cd = nt.nodes.new("ShaderNodeCameraData"); div = nt.nodes.new("ShaderNodeMath"); div.operation = "DIVIDE"
        div.inputs[0].default_value = 1.5; nt.links.new(cd.outputs["View Z Depth"], div.inputs[1])
        em = nt.nodes.new("ShaderNodeEmission"); nt.links.new(div.outputs[0], em.inputs["Color"])
        nt.links.new(em.outputs[0], next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL").inputs["Surface"])
        bpy.context.view_layer.material_override = om
        cam.dof.use_dof = False; cy.samples, cy.use_denoising, cy.max_bounces = 16, False, 0
        sc.view_settings.view_transform = "Raw"; sc.view_settings.exposure = 0
    crop = os.environ.get("CROP")                          # "u0,v0,u1,v1" in photo px: render only that part, for checking detail
    if crop:
        u0, v0, u1, v1 = map(float, crop.split(","))
        sc.render.use_border = sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_max_x = u0 / 2048, u1 / 2048
        sc.render.border_min_y, sc.render.border_max_y = 1 - v1 / 1152, 1 - v0 / 1152
    if os.environ.get("SAVE"):
        bpy.ops.wm.save_as_mainfile(filepath=os.environ["SAVE"]); return
    if anim and os.environ.get("ANIM"):
        anim(); return
    bpy.ops.render.render(write_still=True)
    if depth:
        im = bpy.data.images.load(OUT); im.colorspace_settings.name = "Non-Color"; W_, H_ = im.size
        a = np.empty(W_ * H_ * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(H_, W_, 4); d = a[:, :, 0].copy()
        def shift(q, s, ax):
            n = q.shape[ax]; return np.take(q, np.clip(np.arange(n) - s, 0, n - 1), axis=ax)
        for ax in (0, 1): d = np.max([shift(d, s, ax) for s in range(-4, 5)], axis=0)
        for _ in range(2):
            for ax in (0, 1): d = np.mean([shift(d, s, ax) for s in range(-4, 5)], axis=0)
        a[:, :, :3] = d[:, :, None]; a[:, :, 3] = 1
        out_ = bpy.data.images.new("dp", W_, H_, alpha=True); out_.colorspace_settings.name = "Non-Color"; out_.pixels.foreach_set(a.ravel())
        out_.filepath_raw = ROOT + f"concepts/img/{ROOM}_model_depth.png"; out_.file_format = "PNG"; out_.save()
    print("DONE", OUT, "objects", len(sc.collection.objects))
