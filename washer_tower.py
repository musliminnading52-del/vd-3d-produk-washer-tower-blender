"""Turntable LG WashTower 25/20 kg (WT2520NHEG, Nature Green/Beige), ikut foto produk lg.com/my.

Blender:  blender -b -P washer_tower.py -- [--still N] [--samples N] [--scale PCT]
pip bpy:  python washer_tower.py [--still N] ...
"""
import argparse
import math
import os
import sys

import bpy
from mathutils import Vector

ap = argparse.ArgumentParser()
ap.add_argument("--still", type=int, help="render satu frame sahaja (PNG)")
ap.add_argument("--out", default="cine", help="nama folder frame")
ap.add_argument("--samples", type=int, default=32)
ap.add_argument("--scale", type=int, default=100)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "render")
FRAMES, FPS = 720, 24  # 30 saat, 6 babak

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene


def mat(name, color, metal=0.0, rough=0.4, emit=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Metallic"].default_value = metal
    b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


GREEN = mat("nature_green", (0.055, 0.078, 0.069), rough=0.42)   # dryer
BEIGE = mat("nature_beige", (0.74, 0.66, 0.57), rough=0.42)     # washer
BEIGE_LINE = mat("beige_line", (0.45, 0.39, 0.32), rough=0.4)
GLOSS = mat("gloss_black", (0.004, 0.004, 0.005), rough=0.08)
GROOVE = mat("green_line", (0.11, 0.15, 0.14), rough=0.35)
CHROME = mat("chrome", (0.55, 0.57, 0.6), metal=1.0, rough=0.12)
STEEL = mat("drum_steel", (0.55, 0.57, 0.62), metal=1.0, rough=0.28)
HOLE = mat("holes", (0.02, 0.022, 0.028), rough=0.6)
GLASS = mat("glass", (0.02, 0.035, 0.07), rough=0.02, alpha=0.36)
GASKET = mat("gasket", (0.05, 0.065, 0.085), rough=0.55)
REAR = mat("rear", (0.28, 0.29, 0.3), metal=0.9, rough=0.45)
LOGO = mat("logo", (0.65, 0.66, 0.68), metal=0.6, rough=0.35)
PRINT = mat("print", (0.35, 0.37, 0.4), emit=0.6)
LED = mat("led", (0.85, 0.92, 1.0), emit=3.0)
RED = mat("red", (1.0, 0.08, 0.05), emit=2.0)

rig = bpy.data.objects.new("turntable", None)
scene.collection.objects.link(rig)


def add(obj, m, parent=rig):
    obj.data.materials.append(m)
    obj.parent = parent
    return obj


def mesh(name, verts, faces, m, parent=rig, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    if smooth:
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(35))
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return add(o, m, parent)


def lathe(profile, m, loc=(0, 0, 0), parent=rig, n=96):
    """Putar profil [(jejari, y)] pada paksi depan (Y)."""
    k = len(profile)
    verts = [(r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n))
             for i in range(n) for r, y in profile]
    faces = [(i * k + j, i * k + j + 1, (i + 1) % n * k + j + 1, (i + 1) % n * k + j)
             for i in range(n) for j in range(k - 1)]
    o = mesh("lathe", verts, faces, m, parent)
    o.location = loc
    return o


def disc(r, x, y, z, m, parent=rig, depth=0.003):
    return lathe([(0, 0), (r - 0.001, 0), (r, 0.001), (r, depth)], m, (x, y, z), parent, n=48)


def box(size, loc, m, bevel=0.01, parent=rig):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.scale = size
    bpy.ops.object.transform_apply(location=False, scale=True)
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments = bevel, 4
    return add(o, m, parent)


def line(points, m, thick=0.0025, closed=True):
    cu = bpy.data.curves.new("line", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", thick, 3
    sp = cu.splines.new("POLY")
    sp.points.add(len(points) - 1)
    for pt, co in zip(sp.points, points):
        pt.co = (*co, 1)
    sp.use_cyclic_u = closed
    o = bpy.data.objects.new("line", cu)
    scene.collection.objects.link(o)
    return add(o, m)


def rounded(w, h, r, n=8):
    pts = []
    for cx, cz, a0 in ((w / 2 - r, h / 2 - r, 0), (r - w / 2, h / 2 - r, 90),
                       (r - w / 2, r - h / 2, 180), (w / 2 - r, r - h / 2, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + r * math.cos(a), cz + r * math.sin(a)))
    return pts


def text(body, size, loc, m, align="CENTER"):
    cu = bpy.data.curves.new(body, "FONT")
    cu.body, cu.size, cu.extrude = body, size, 0.0008
    cu.align_x, cu.align_y = align, "CENTER"
    o = bpy.data.objects.new(body, cu)
    scene.collection.objects.link(o)
    o.location, o.rotation_euler = loc, (math.pi / 2, 0, 0)
    return add(o, m)


# Ukuran dalam piksel foto depan rasmi; badan 667 px = 700 mm lebar
S = 0.70 / 667
W, D = 0.70, 0.77
F = -D / 2


def X(px):
    return (px - 418.5) * S


def Z(py):
    return (1988 - py) * S


def outline_px(x0, y0, x1, y1, r, m, y=F - 0.001, thick=0.0022):
    cx, cz = X((x0 + x1) / 2), Z((y0 + y1) / 2)
    line([(cx + a, y, cz + b) for a, b in rounded((x1 - x0) * S, (y1 - y0) * S, r)], m, thick)


def section(py_top, py_bot, door_py, colour):
    body = box((W, D, (py_bot - py_top) * S), (0, 0, Z((py_top + py_bot) / 2)), colour, bevel=0)
    hole = lathe([(0, 0), (0.262, 0), (0.262, 1.0), (0, 1.0)], HOLE, (0, F - 0.5, Z(door_py)))
    hole.hide_render = hole.hide_viewport = True
    mod = body.modifiers.new("hole", "BOOLEAN")
    mod.object, mod.operation, mod.solver = hole, "DIFFERENCE", "EXACT"
    mod = body.modifiers.new("bevel", "BEVEL")
    mod.width, mod.segments, mod.limit_method = 0.012, 4, "ANGLE"
    z = Z(door_py)
    # pintu: cincin chrome nipis, bezel hitam berkilat, kaca cembung
    lathe([(0.312, 0.004), (0.311, -0.030), (0.305, -0.037), (0.299, -0.034)], GLOSS, (0, F, z))
    lathe([(0.299, -0.034), (0.285, -0.050), (0.262, -0.055), (0.236, -0.046), (0.228, -0.030)],
          GLOSS, (0, F, z))
    lathe([(0.230, -0.038), (0.200, -0.058), (0.150, -0.072), (0.080, -0.081), (0.0, -0.084)],
          GLASS, (0, F, z))
    lathe([(0.262, 0.0), (0.245, -0.012), (0.226, 0.004), (0.232, 0.03)], GASKET, (0, F, z))


def drum(kind, door_py, turns):
    spin = bpy.data.objects.new(f"drum_{kind}", None)
    scene.collection.objects.link(spin)
    spin.parent, spin.location = rig, (0, 0, Z(door_py))
    back = F + 0.40
    lathe([(0.0, back), (0.20, back), (0.238, back - 0.03), (0.245, back - 0.08), (0.245, F + 0.05),
           (0.232, F + 0.03)], STEEL, parent=spin)
    for f, ang in ((1, 0.0), (FRAMES + 1, 2 * math.pi * turns)):
        spin.rotation_euler.y = ang
        spin.keyframe_insert("rotation_euler", frame=f)
    return spin, back


def polar(r, a, y):
    return (r * math.cos(a), y, r * math.sin(a))


section(145, 934, 533, GREEN)     # dryer 20 kg
section(1036, 1970, 1455, BEIGE)  # washer 25 kg

# drum washer: tiga lengan, hab, lubang halus, pengangkat
spin, back = drum("washer", 1455, 30)
for i in range(3):
    a = math.pi / 2 + i * 2 * math.pi / 3
    arm = box((0.21, 0.025, 0.055), polar(0.10, a, back - 0.02), STEEL, 0.012, spin)
    arm.rotation_euler.y = -a
    lift = box((0.045, 0.30, 0.035), polar(0.232, a + math.pi / 3, back - 0.19), STEEL, 0.015, spin)
    lift.rotation_euler.y = math.pi / 2 - (a + math.pi / 3)
disc(0.055, 0, back - 0.05, 0, STEEL, spin, 0.04)
disc(0.018, 0, back - 0.055, 0, CHROME, spin, 0.01)
for ring_r in [0.075 + 0.016 * i for i in range(8)]:
    n = int(2 * math.pi * ring_r / 0.017)
    for i in range(n):
        a = 2 * math.pi * i / n
        if math.cos(3 * (a - math.pi / 2)) < 0.8:
            disc(0.0042, *polar(ring_r, a, back - 0.003), HOLE, spin)

# drum dryer: sirip tengah melintang dan tapis berlubang
spin, back = drum("dryer", 533, -19)
fin = box((0.052, 0.05, 0.45), (0, back - 0.025, 0), STEEL, 0.022, spin)
fin.rotation_euler.y = math.radians(-18)
for i in range(-6, 7):
    for j in range(-8, 9):
        x, z = i * 0.011 + (j % 2) * 0.0055 + 0.125, j * 0.0105 + 0.045
        if ((x - 0.125) / 0.062) ** 2 + ((z - 0.045) / 0.088) ** 2 < 1:
            disc(0.0038, x, back - 0.003, z, HOLE, spin)

# panel tengah
pz = Z(985)
box((W - 0.004, D - 0.004, 102 * S), (0, 0, pz), GLOSS, bevel=0.006)
P = F - 0.001
for dz in (-0.0002, 0):
    line([(0.043 * math.cos(a), P, pz + 0.043 * math.sin(a))
          for a in [2 * math.pi * i / 64 for i in range(64)]], LED, 0.0009)
for py in (968, 1003):
    text("58", 0.028, (X(432), P, Z(py)), LED)
    text("88", 0.028, (X(406), P, Z(py)), mat("off", (0.05, 0.05, 0.06)))
    disc(0.0035, X(450), P - 0.002, Z(py), RED)
for py, name in ((960, "DRYER"), (1018, "WASHER")):
    cx, cz = X(227), Z(py)
    line([(cx + 0.007 * math.cos(a), P, cz + 0.007 * math.sin(a))
          for a in [math.radians(120 + 15 * i) for i in range(21)]], PRINT, 0.0007, closed=False)
    line([(cx, P, cz + 0.001), (cx, P, cz + 0.010)], PRINT, 0.0007, closed=False)
    text(name, 0.008, (cx, P, cz - 0.014), PRINT)
    text("▶II", 0.015, (X(640), P, cz), LED)
for py, names in ((968, ("Delicate", "Normal", "Time Dry", "Temp")), (1002, ("Cotton", "Mixed", "Quick", "Steam"))):
    for i, n in enumerate(names):
        text(n, 0.0085, (X(490 + 28 * i + (i > 1) * 8), P, Z(py)), PRINT)
        text("•", 0.012, (X(490 + 28 * i + (i > 1) * 8), P, Z(py + 12)), PRINT)
        disc(0.0042, X(278 + 37 * (i % 3)), P, Z(py - 16 + 16 * (i // 3)), PRINT)
line([(X(215), P, pz), (X(370), P, pz)], PRINT, 0.0005, closed=False)
line([(X(472), P, pz), (X(650), P, pz)], PRINT, 0.0005, closed=False)
text("INVERTER\nDIRECT DRIVE", 0.0085, (X(688), P, pz), PRINT)
text("10", 0.028, (X(728), P, pz), LED)

# laci sabun dan penutup penapis
outline_px(101, 1063, 295, 1162, 0.012, BEIGE_LINE)
box((145 * S, 0.008, 28 * S), (X(197), F, Z(1129)), BEIGE_LINE, bevel=0.003)
line([(X(125), F - 0.006, Z(1114)), (X(270), F - 0.006, Z(1114))], BEIGE, 0.003, closed=False)
outline_px(146, 1842, 306, 1955, 0.014, BEIGE_LINE)
box((24 * S, 0.006, 8 * S), (X(225), F, Z(1848)), BEIGE_LINE, bevel=0.002)

# logo
disc(0.0135, X(128), F - 0.004, Z(181), LOGO)
line([(X(128), F - 0.006, Z(174)), (X(128), F - 0.006, Z(187)), (X(134), F - 0.006, Z(187))],
     GLOSS, 0.0014, closed=False)
disc(0.0022, X(122), F - 0.007, Z(176), GLOSS)
text("LG", 0.034, (X(160), F - 0.002, Z(181)), LOGO)

text("ThinQ", 0.022, (X(683), F - 0.002, Z(181)), PRINT)

# kaki
for x in (-0.31, 0.31):
    for y in (-0.33, 0.33):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.024, depth=0.022, location=(x, y, 0.011))
        add(bpy.context.object, GLOSS)

# panel sisi beralur dan bahagian belakang
for s in (1, -1):
    x = s * (W / 2 + 0.001)
    for zc, h, ys in ((Z(540), 0.68, (-0.22, -0.03, 0.17)), (Z(1500), 0.82, (-0.22, -0.03, 0.17))):
        for i, yc in enumerate(ys):
            hh, off = (h - 0.14, 0.07) if (zc < 1 and i == 2) else (h, 0)
            line([(x, yc + a, zc - off + b) for a, b in rounded(0.11, hh, 0.052)], GROOVE if zc > 1 else BEIGE_LINE, 0.003)
    box((0.006, 0.10, 0.035), (x, 0.17, Z(1140)), GLOSS, bevel=0.003)
    line([(x, F + 0.01, Z(1036)), (x, -F - 0.01, Z(1036))], GLOSS, 0.002, closed=False)
for py, h in ((540, 0.70), (1500, 0.82)):
    box((0.60, 0.014, h), (0, -F + 0.004, Z(py)), REAR, bevel=0.006)
    for i in range(8):
        box((0.30, 0.008, 0.012), (0, -F + 0.012, Z(py) - 0.18 + i * 0.033), GLOSS, bevel=0.003)
for x in (-0.22, -0.13, 0.22):
    disc(0.024, x, -F + 0.012, Z(1850), GLOSS, depth=0.03)

# studio cinematic: lantai berkilat gelap, lampu tepi, kabut latar
def plane(name, size, loc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot)
    return add(bpy.context.object, m, parent=None)


plane("floor", 40, (0, 0, 0), mat("floor", (0.008, 0.012, 0.011), rough=0.16))


def aim(o, target):
    o.rotation_euler = (Vector(target) - o.location).to_track_quat("-Z", "Y").to_euler()


def area(loc, power, sx, sy, color, target=(0, 0, 1.0)):
    lt = bpy.data.lights.new("area", "AREA")
    lt.shape, lt.size, lt.size_y = "RECTANGLE", sx, sy
    lt.energy, lt.color = power, color
    o = bpy.data.objects.new("area", lt)
    scene.collection.objects.link(o)
    o.location = loc
    aim(o, target)
    return o


area((-2.4, -2.6, 2.6), 95, 1.6, 1.6, (1.0, 0.93, 0.85))          # utama, hangat
area((2.8, -1.8, 1.4), 18, 0.5, 2.0, (0.85, 0.92, 1.0))           # isi
area((-1.6, 1.3, 1.4), 90, 0.12, 2.2, (0.65, 0.85, 1.0))          # tepi kiri
area((1.6, 1.3, 1.4), 120, 0.12, 2.2, (1.0, 0.8, 0.6))            # tepi kanan
area((0.0, 0.3, 3.4), 45, 1.2, 1.2, (1.0, 0.97, 0.92))            # atas
area((0.0, 2.6, 0.25), 60, 3.0, 0.3, (0.35, 0.7, 0.55), (0, 5.0, 1.2))  # cahaya latar
sweep = area((-2.0, -1.6, 1.4), 0, 0.08, 2.4, (1.0, 1.0, 1.0))    # sapuan cahaya
for py in (533, 1455):  # lampu dalam drum
    lt = bpy.data.lights.new("drum_light", "POINT")
    lt.energy, lt.color, lt.shadow_soft_size = 2.5, (0.75, 0.88, 1.0), 0.05
    o = bpy.data.objects.new("drum_light", lt)
    scene.collection.objects.link(o)
    o.parent, o.location = rig, (0.0, F + 0.07, Z(py) + 0.17)
plane("wall", 30, (0, 5.0, 0), mat("wall", (0.02, 0.035, 0.03), rough=0.9), (math.pi / 2, 0, 0))

world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.018, 0.017, 1)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.dof.use_dof = True

# (frame mula, frame akhir, kamera mula/akhir, sasaran mula/akhir, lensa, f-stop, pusingan darjah)
SHOTS = [
    (1, 96, (-0.95, -2.05, 1.55), (-0.45, -2.0, 1.72), (-0.12, -0.39, 1.66), (-0.05, -0.39, 1.69), 70, 1.3, (-8, 8)),
    (97, 192, (0.95, -2.1, 1.25), (0.5, -1.75, 0.95), (0.0, -0.39, 0.86), (0.0, -0.39, 0.66), 65, 1.5, (10, -6)),
    (193, 276, (-0.75, -1.9, 1.15), (-0.15, -1.7, 1.05), (-0.2, -0.39, 1.0), (-0.1, -0.39, 0.98), 70, 1.4, (6, -4)),
    (277, 372, (0.6, -3.9, 0.35), (-0.3, -3.7, 0.6), (0, 0, 1.0), (0, 0, 1.15), 55, 1.4, (-70, -48)),
    (373, 576, (0, -5.9, 1.0), (0, -5.9, 1.3), (0, 0, 0.98), (0, 0, 0.98), 70, 1.6, (-25, 335)),
    (577, FRAMES, (0, -6.3, 0.55), (0, -5.3, 1.25), (0, 0, 1.0), (0, 0, 0.98), 70, 1.4, (-60, -25)),
]


def ease(t):
    return t * t * (3 - 2 * t)


def pose(f):
    a, b, c0, c1, t0, t1, lens, fstop, (r0, r1) = next(s for s in SHOTS if s[0] <= f <= s[1])
    t = (f - a) / (b - a)
    e = ease(t) if a > 372 else t
    cam.location = Vector(c0).lerp(Vector(c1), e)
    target = Vector(t0).lerp(Vector(t1), e)
    aim(cam, target)
    cam.data.lens, cam.data.dof.aperture_fstop = lens, fstop
    cam.data.dof.focus_distance = (target - cam.location).length
    rig.rotation_euler.z = math.radians(r0 + (r1 - r0) * e)
    sweep.data.energy = 25 if f <= 372 else 0
    sweep.location = (-2.0 + 4.0 * ((f - 1) % 96) / 95, -1.6, 1.4)
    aim(sweep, (0, 0, 1.2))


r = scene.render
r.engine = "CYCLES"
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
r.use_persistent_data = True
r.use_motion_blur, r.motion_blur_shutter = True, 0.4
r.resolution_x, r.resolution_y, r.resolution_percentage = 720, 1280, args.scale
r.fps = FPS
scene.frame_start, scene.frame_end = 1, FRAMES
frames_dir = os.path.join(OUT, args.out)
os.makedirs(frames_dir, exist_ok=True)

assert [s[0] for s in SHOTS[1:]] == [s[1] + 1 for s in SHOTS[:-1]] and SHOTS[-1][1] == FRAMES
for f in [args.still] if args.still else range(1, FRAMES + 1):
    path = os.path.join(frames_dir, f"f_{f:04d}.png")
    if os.path.exists(path) and not args.still:
        continue  # boleh sambung semula kalau terhenti
    scene.frame_set(f)
    pose(f)
    r.filepath = path
    bpy.ops.render.render(write_still=True)
