"""Video 30 saat: LG InstaView GC-G22FFQAB 508L. Ketuk InstaView, pintu buka, USP, pusing 360.

python instaview.py [--still N] [--samples N] [--out nama]
"""
import os
import random

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "washer_tower.py")).read().split("# Ukuran dalam piksel")[0])
from mathutils import Matrix  # hanya boleh diimport selepas bpy

# piksel foto depan rasmi: badan 219 px = 835 mm lebar
S = 0.835 / 219
W, D, H_BODY = 0.835, 0.73, 1.77
F = -D / 2
DT = 0.075          # tebal pintu
BACK = D / 2


def X(px):
    return (px - 398.5) * S


def Z(py):
    return (492 - py) * S


def slab(x0, y0, x1, y1, m, y, depth, bevel=0.006, parent=rig):
    return box(((x1 - x0) * S, depth, (y1 - y0) * S), (X((x0 + x1) / 2), y, Z((y0 + y1) / 2)), m, bevel, parent)


SKIN = mat("matte_black", (0.014, 0.015, 0.018), metal=0.6, rough=0.45)
DEEP = mat("deep", (0.003, 0.003, 0.004), rough=0.5)
LINER = mat("liner", (0.62, 0.65, 0.68), rough=0.35)
SHELF = mat("shelf", (0.6, 0.75, 0.82), rough=0.05, alpha=0.3)
BIN = mat("bin", (0.75, 0.82, 0.86), rough=0.12, alpha=0.28)
INSTA = mat("insta_glass", (0.012, 0.018, 0.028), metal=0.4, rough=0.04, alpha=0.97)
RING = mat("ring", (0.8, 0.92, 1.0), emit=4.0)
FOOD = {k: mat("food_" + k, c, rough=0.35) for k, c in {
    "orange": (0.85, 0.28, 0.01), "green": (0.09, 0.32, 0.04), "red": (0.5, 0.012, 0.012),
    "yellow": (0.85, 0.55, 0.03), "white": (0.8, 0.78, 0.72), "meat": (0.33, 0.035, 0.035),
    "pot": (0.12, 0.28, 0.12), "salmon": (0.8, 0.22, 0.09)}.items()}
WATER = mat("water", (0.55, 0.72, 0.85), rough=0.03, alpha=0.55)

# ---- kabinet: cangkerang kosong supaya dalamnya nampak ----
Y0 = F + DT                                    # muka depan kabinet (belakang pintu)
CD, CY = BACK - Y0, (BACK + Y0) / 2
TOP, BOT = Z(25), Z(486)
MID = Z(276)                                   # sekat peti / beku
box((W, 0.03, TOP - BOT), (0, BACK - 0.015, (TOP + BOT) / 2), SKIN)
for x in (-W / 2 + 0.0125, W / 2 - 0.0125):
    box((0.025, CD, TOP - BOT), (x, CY, (TOP + BOT) / 2), SKIN, 0.004)
    box((0.006, CD - 0.04, TOP - BOT - 0.08), (x - math.copysign(0.016, x), CY - 0.02, (TOP + BOT) / 2), LINER, 0)
for z, h in ((TOP - 0.02, 0.04), (MID, 0.04), (BOT + 0.025, 0.05)):
    box((W - 0.02, CD, h), (0, CY, z), SKIN, 0.004)
    box((W - 0.07, CD - 0.05, 0.004), (0, CY - 0.02, z + h / 2 + 0.002 if z < TOP - 0.1 else z - h / 2 - 0.002), LINER, 0)
box((W - 0.07, 0.008, TOP - BOT - 0.08), (0, BACK - 0.035, (TOP + BOT) / 2), LINER, 0)
box((0.035, CD - 0.05, MID - BOT - 0.04), (0, CY - 0.02, (MID + BOT) / 2), LINER, 0.004)  # sekat dua peti beku
box((W - 0.02, 0.012, Z(269) - Z(283)), (0, Y0 - 0.004, Z(276)), DEEP, 0.002)           # alur pemegang
for x in (-0.36, 0.36):
    for y in (-0.29, 0.31):
        box((0.05, 0.05, BOT), (x, y, BOT / 2), GLOSS, 0.004)
for i in range(8):
    box((0.5, 0.008, 0.012), (0, BACK + 0.002, 0.14 + i * 0.028), DEEP, 0.003)


def bottle(x, y, z, r, h, m, parent=rig):
    o = lathe([(0, 0), (r, 0), (r, h * 0.62), (r * 0.35, h * 0.82), (r * 0.3, h), (0, h)], m, (x, y, z), parent, n=20)
    o.rotation_euler.x = math.pi / 2
    return o


def ball(x, y, z, r, m, squash=1.0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=(x, y, z), segments=20, ring_count=10)
    o = bpy.context.object
    o.scale.z = squash
    bpy.ops.object.shade_smooth()
    return add(o, m)


# rak peti sejuk
rng = random.Random(7)
for z in (Z(215), Z(160), Z(110)):
    box((W - 0.08, CD - 0.14, 0.008), (0, CY + 0.02, z), SHELF, 0.002)
    box((W - 0.08, 0.008, 0.016), (0, Y0 + 0.07, z), CHROME, 0.002)
# laci Big Fresh Zone + isi
for sx in (-1, 1):
    box((0.34, 0.34, 0.15), (sx * 0.18, CY, MID + 0.11), BIN, 0.02)
    text("Big Fresh Zone", 0.022, (sx * 0.18, CY - 0.175, MID + 0.155), DEEP)
    for i in range(9):
        m = FOOD[rng.choice(("green", "yellow", "orange", "green") if sx > 0 else ("white", "green", "green"))]
        ball(sx * 0.18 + rng.uniform(-0.13, 0.13), CY + rng.uniform(-0.13, 0.05),
             MID + 0.075 + rng.uniform(0, 0.02), rng.uniform(0.03, 0.045), m, 0.8)
# periuk, kek, bekas, sayur
z = Z(160) + 0.004
bottle(-0.17, -0.06, z, 0.001, 0.001, FOOD["pot"])
box((0.22, 0.2, 0.09), (-0.17, -0.05, z + 0.045), FOOD["pot"], 0.035)
box((0.23, 0.21, 0.015), (-0.17, -0.05, z + 0.097), FOOD["pot"], 0.007)
ball(-0.17, -0.05, z + 0.115, 0.018, CHROME)
box((0.17, 0.17, 0.065), (0.17, -0.04, z + 0.04), FOOD["white"], 0.025)
for dx in (-0.035, 0.0, 0.035):
    ball(0.17 + dx, -0.06, z + 0.085, 0.018, FOOD["red"])
for i, x in enumerate((-0.27, -0.18, -0.09)):
    bottle(x, -0.08, Z(215) + 0.004, 0.033, 0.14, FOOD[("yellow", "orange", "white")[i]])
box((0.2, 0.18, 0.07), (0.17, -0.06, Z(215) + 0.04), BIN, 0.015)
for i in range(6):
    ball(0.1 + i * 0.028, -0.08, Z(215) + 0.03, 0.022, FOOD["green" if i % 2 else "white"])
for i in range(14):
    ball(rng.uniform(-0.3, -0.02), rng.uniform(-0.06, 0.12), Z(110) + 0.028, rng.uniform(0.025, 0.04), FOOD["green"], 0.5)
box((0.12, 0.05, 0.02), (0, Y0 + 0.05, TOP - 0.055), GLOSS, 0.004)
text("Hygiene Fresh+", 0.03, (0, BACK - 0.045, Z(75)), DEEP)

# laci beku + makanan
for sx in (-1, 1):
    for i, z in enumerate((BOT + 0.14, BOT + 0.37, BOT + 0.6)):
        box((0.33, 0.4, 0.15), (sx * 0.2, CY, z), BIN, 0.025)
        box((0.34, 0.012, 0.025), (sx * 0.2, CY - 0.205, z + 0.075), CHROME, 0.004)
        for j in range(3):
            m = FOOD[("salmon", "meat", "white")[(i + j + (sx > 0)) % 3]]
            box((0.085, 0.16, 0.055), (sx * 0.2 + (j - 1) * 0.095, CY - 0.07, z - 0.035), m, 0.022)


# ---- empat pintu berengsel ----
def pivot(name, x):
    o = bpy.data.objects.new(name, None)
    scene.collection.objects.link(o)
    o.location, o.parent = (x, F, 0), rig
    return o


def hang(door, objs):
    for o in objs:
        o.parent = door
        o.matrix_parent_inverse = Matrix.Translation(-door.location)


def door(name, px0, px1, py0, py1, window=None):
    hinge_left = px0 < 398
    d = pivot(name, X(px0 if hinge_left else px1))
    before = set(rig.children)
    y = F + 0.022
    if window:
        wx0, wy0, wx1, wy1 = window
        for r in ((px0, py0, wx0, py1), (wx1, py0, px1, py1), (wx0, py0, wx1, wy0), (wx0, wy1, wx1, py1)):
            slab(*r, SKIN, y, 0.045, 0.004)
        slab(wx0 - 1, wy0 - 1, wx1 + 1, wy1 + 1, INSTA, F + 0.003, 0.005, 0)
    else:
        slab(px0, py0, px1, py1, SKIN, y, 0.045, 0.008)
    cx, w = (X(px0) + X(px1)) / 2, (px1 - px0) * S
    z0, z1 = Z(py1), Z(py0)
    if not window:
        box((w - 0.04, 0.012, z1 - z0 - 0.05), (cx, F + 0.05, (z0 + z1) / 2), LINER, 0.004)
    for x in (cx - w / 2 + 0.016, cx + w / 2 - 0.016):              # bingkai dalam
        box((0.022, 0.03, z1 - z0 - 0.04), (x, F + 0.06, (z0 + z1) / 2), LINER, 0.006)
    if py0 < 270:                                                    # rak pintu + botol
        for k, z in enumerate((z0 + 0.06, z0 + 0.36, z0 + 0.66)):
            if not (hinge_left and k == 1):
                box((w - 0.07, 0.085, 0.07), (cx, F + 0.098, z), BIN, 0.012)
                for i, dx in enumerate((-0.11, 0.0, 0.11)):
                    m = WATER if k == 0 else FOOD["orange" if k == 1 else "white"]
                    bottle(cx + dx, F + 0.098, z - 0.028, 0.036, 0.24 - k * 0.04, m)
    hang(d, set(rig.children) - before)
    return d


doors_up = [door("kiri_atas", 289, 397.5, 27, 270), door("kanan_atas", 399.5, 508, 27, 270, (422, 55, 489, 240))]
doors_low = [door("kiri_bawah", 289, 397.5, 282, 486), door("kanan_bawah", 399.5, 508, 282, 486)]

# dispenser + logo ikut pintu kiri atas
before = set(rig.children)
P = F - 0.001
slab(309, 173, 375, 262, GLOSS, P, 0.004, 0.003)
slab(318, 189, 367, 257, DEEP, P - 0.002, 0.004, 0.003)
for i, m in enumerate((PRINT, PRINT, PRINT)):
    disc(0.006, X(330 + i * 12), P - 0.004, Z(181), m)
slab(331, 189, 354, 198, CHROME, P - 0.016, 0.03, 0.004)
slab(336, 198, 349, 204, STEEL, P - 0.016, 0.02, 0.004)
disc(0.004, X(342.5), P - 0.03, Z(201), LED)
slab(322, 250, 363, 256, CHROME, P - 0.012, 0.025, 0.002)
disc(0.011, X(303), P - 0.002, Z(39), LOGO)
text("LG", 0.028, (X(316), P - 0.002, Z(39)), LOGO)
hang(doors_up[0], set(rig.children) - before)

# dua gelang "ketuk" pada kaca InstaView
rings = []
for _ in range(2):
    o = line([(0.05 * math.cos(a / 20 * math.pi), 0, 0.05 * math.sin(a / 20 * math.pi)) for a in range(40)], RING, 0.004)
    o.location = (X(456), F - 0.008, Z(150))
    rings.append(o)

# ---- papan neon + studio: sama seperti video peti sejuk 635L ----
F635 = open(os.path.join(HERE, "fridge.py")).read()


def bahagian(a, b):
    return F635[F635.index(a):F635.index(b)]


exec(bahagian("# ---- papan neon", "# (mula, akhir"))
exec(bahagian("def neon_level", "def pose"))

# lampu dalam peti
dalam = [area((x, y, z), 0, 0.35, 0.05, (0.92, 0.96, 1.0), (x, 0.3, z - 0.5))
         for x, y, z in ((-0.18, F + 0.13, TOP - 0.06), (0.18, F + 0.13, TOP - 0.06), (0, F + 0.13, MID - 0.05))]
for o in dalam:
    o.parent = rig

PAPAN = [o for o in scene.collection.objects
         if o.type in ("CURVE", "MESH") and o.data.materials
         and o.data.materials[0] in (NEON, NEON_S, NEON_RED, PLATE)]
assert len(PAPAN) >= 14
HERO = (0, 0, 1.15)
# (mula, akhir, kamera mula/akhir, sasaran mula/akhir, lensa, f-stop, pusingan darjah)
SHOTS = [
    (1, 96, (0.2, -4.6, 2.1), (0, -6.6, 1.4), (0, 0.95, 2.22), HERO, 68, 2.0, (-35, -10)),
    (97, 228, (0.5, -4.2, 1.7), (0.25, -3.4, 1.6), (0.05, -0.3, 1.25), (0.1, -0.35, 1.3), 70, 2.2, (-14, 10)),
    (229, 300, (-0.7, -2.3, 1.35), (-0.3, -2.0, 1.2), (-0.2, -0.35, 1.08), (-0.2, -0.35, 1.05), 70, 1.8, (10, -8)),
    (301, 516, (-0.3, -6.3, 1.45), (0.3, -6.0, 1.3), (0, -0.2, 0.9), (0, -0.2, 0.9), 70, 3.5, (-22, 22)),
    (517, 648, (0, -6.4, 1.25), (0, -6.4, 1.4), HERO, HERO, 70, 2.4, (0, 360)),
    (649, FRAMES, (0, -6.9, 0.8), (0, -6.4, 1.35), HERO, HERO, 70, 2.4, (-40, -20)),
]


def smooth(f, a, b):
    t = min(max((f - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def pose(f):
    a, b, c0, c1, t0, t1, lens, fstop, (r0, r1) = next(s for s in SHOTS if s[0] <= f <= s[1])
    t = (f - a) / (b - a)
    e = t * t * (3 - 2 * t)
    cam.location = Vector(c0).lerp(Vector(c1), e)
    target = Vector(t0).lerp(Vector(t1), e)
    aim(cam, target)
    cam.data.lens, cam.data.dof.aperture_fstop = lens, fstop
    cam.data.dof.focus_distance = (target - cam.location).length
    rig.rotation_euler.z = math.radians(r0 + (r1 - r0) * e)
    # pintu: atas buka 306-348, bawah 396-432, semua tutup 488-514
    shut = 1 - smooth(f, 488, 514)
    up, low = smooth(f, 306, 348) * shut, smooth(f, 396, 432) * shut
    for d, sign, k in ((doors_up[0], -1, up), (doors_up[1], 1, up), (doors_low[0], -1, low), (doors_low[1], 1, low)):
        d.rotation_euler.z = sign * math.radians(105) * k
    # InstaView: ketuk dua kali, kemudian kaca jadi jernih
    see = smooth(f, 160, 176) * (1 - smooth(f, 216, 228))
    see = max(see, smooth(f, 672, 690))
    INSTA.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.97 - 0.82 * see
    INSTA.node_tree.nodes["Principled BSDF"].inputs["Metallic"].default_value = 0.4 * (1 - see)
    for ring, start in zip(rings, (134, 150)):
        g = (f - start) / 14
        ring.hide_render = not 0 <= g < 1
        ring.scale = (0.3 + 1.6 * g,) * 3 if 0 <= g < 1 else (1, 1, 1)
    lit = max(see, up, low)
    for o, k in zip(dalam, (max(see * 0.6, up), max(see, up), low)):
        o.data.energy = 5.0 * k
    LED.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.0 + 3.0 * lit
    for o in PAPAN:
        o.hide_render = 97 <= f <= 300  # babak dekat: papan tak terpotong di tepi
    n = neon_level(f)
    s = n * (0.1 if f > 56 and random.Random(1000 + f // 3).random() < 0.12 else 1.0)
    for m, v in ((NEON, 3.0 * n), (NEON_S, 3.0 * s), (NEON_RED, 2.2 * n), (PLATE, 0.6 * n)):
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
    glow.data.energy, wash.data.energy = 14 * n, 10 * n


r = scene.render
r.engine = "CYCLES"
scene.view_settings.view_transform = "Standard"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.cycles.transparent_max_bounces = 16
r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 720, 1280, args.scale
frames_dir = os.path.join(OUT, args.out if args.out != "cine" else "instaview")
os.makedirs(frames_dir, exist_ok=True)

assert [s[0] for s in SHOTS[1:]] == [s[1] + 1 for s in SHOTS[:-1]] and SHOTS[-1][1] == FRAMES
STILLS = os.environ.get("STILLS")  # ujian: STILLS=1,200 python instaview.py --out ujian
todo = [int(x) for x in STILLS.split(",")] if STILLS else [args.still] if args.still else range(1, FRAMES + 1)
for f in todo:
    path = os.path.join(frames_dir, f"f_{f:04d}.png")
    if os.path.exists(path) and not (STILLS or args.still):
        continue  # sambung semula kalau terhenti
    scene.frame_set(f)
    pose(f)
    r.filepath = path
    bpy.ops.render.render(write_still=True)
