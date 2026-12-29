"""Video 30 saat: penapis air LG PuriCare Objet (WD518AN, Calming Beige). Panel, paip naik turun, turas, UV.

python wp.py [--still N] [--samples N] [--out nama]
"""
import os
import random

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "washer_tower.py")).read().split("# Ukuran dalam piksel")[0])

# ukuran rasmi 168 x 398 x 400 mm (L x T x D), dibina 3.8x supaya sepadan dengan studio
BW, TH, BD = 0.64, 1.51, 1.52
F, B = -BD / 2, BD / 2              # muka depan kepala, belakang
BF = F + 0.265                      # muka depan badan (kepala menjorok)
HW, HZ0, HD = 0.40, 0.88, 0.66      # kepala
TY = F + 0.13                       # pusat paip

BEJ = mat("bej", (0.74, 0.65, 0.56), rough=0.38)
PUTIH = mat("sisi", (0.70, 0.68, 0.64), rough=0.18)
DARK = mat("gelap", (0.01, 0.01, 0.012), rough=0.6)
SILVER = mat("perak", (0.55, 0.56, 0.58), metal=0.9, rough=0.3)
INK = mat("dakwat", (0.07, 0.065, 0.06), rough=0.5)
NYALA = mat("digit", (1.0, 0.97, 0.92), emit=2.2)
MERAH = mat("suhu", (0.8, 0.03, 0.02), emit=0.8)
BIRU = mat("butang", (0.1, 0.55, 1.0), emit=2.0)
UV = mat("uv", (0.25, 0.1, 1.0), emit=6.0)
TURAS = mat("turas", (0.75, 0.77, 0.80), rough=0.35)
CAP = mat("turas_cap", (0.05, 0.25, 0.55), rough=0.3)
KACA = mat("kaca", (0.9, 0.95, 0.97), rough=0.02)
AIR = mat("air", (0.55, 0.8, 1.0), rough=0.03)
for m, ior in ((KACA, 1.12), (AIR, 1.33)):
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = ior
AIR.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.3, 0.65, 1.0, 1)
AIR.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.25


def slab(x0, x1, y0, y1, z0, z1, m, bevel=0.02, parent=rig):
    return box((x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bevel, parent)


# badan: rangka berongga supaya panel sisi boleh dibuka untuk tunjuk turas
W2 = BW / 2
slab(-W2, W2, BF, BF + 0.3, 0.02, 1.46, BEJ)               # tiang depan
slab(-W2, W2, B - 0.14, B, 0.02, 1.46, BEJ)                # belakang
slab(-W2, W2, BF + 0.28, B - 0.12, 0.02, 0.12, BEJ)        # bawah
slab(-W2, W2, BF + 0.28, B - 0.12, 1.36, 1.46, BEJ)        # atas
slab(-W2, -W2 + 0.05, BF + 0.27, B - 0.11, 0.1, 1.38, PUTIH, 0.008)
slab(-W2 + 0.05, -W2 + 0.08, BF + 0.28, B - 0.12, 0.1, 1.38, DARK, 0)
sisi = slab(W2 - 0.04, W2 + 0.004, BF + 0.05, B - 0.03, 0.06, 1.43, PUTIH, 0.012)
for y in (BF + 0.1, B - 0.1):
    for x in (-0.22, 0.22):
        box((0.09, 0.09, 0.02), (x, y, 0.01), DARK, 0.005)
# kepala + panel sentuh
slab(-HW / 2, HW / 2, F, F + HD, HZ0, TH, BEJ, 0.018)


def panel(s, size, x, z, m=INK):
    return text(s, size, (x, F - 0.002, z), m)


disc(0.02, -0.035, F - 0.001, 1.445, SILVER)
panel("LG", 0.045, 0.022, 1.445, SILVER)
VOL = [panel(v, 0.085, -0.01, 1.355, NYALA) for v in ("120", "250", "500", "1000")]
panel("ml", 0.028, 0.115, 1.337, NYALA)
TEMP = [panel(t, 0.026, x, 1.273, MERAH) for t, x in (("85", -0.155), ("75", -0.113), ("40", -0.071))]
for i, s in enumerate(("Hot (°C)", "Ambient", "Cold")):
    panel(s, 0.027, -0.12 + i * 0.12, 1.20, INK)
for i, s in enumerate(("Favourite", "Outlet\nSterilize", "Volume")):
    panel(s, 0.023, -0.12 + i * 0.12, 1.10, INK)
panel("ThinQ", 0.024, 0.135, 0.915)
line([(0.036 * math.cos(a), F - 0.003, 0.985 + 0.036 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 49)[:-1]],
     BIRU, 0.004)
line([(0, F - 0.003, 1.012), (0.015, F - 0.003, 0.982), (0, F - 0.003, 0.968), (-0.015, F - 0.003, 0.982)], BIRU, 0.003)

# paip perak naik turun
paip = bpy.data.objects.new("paip", None)
scene.collection.objects.link(paip)
paip.parent = rig
slab(-0.135, 0.135, TY - 0.1, TY + 0.1, 0.62, 0.94, SILVER, 0.018, paip)


def tabung(r, z0, z1, m, x=0.0, y=TY, parent=rig, bevel=0.006):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=z1 - z0, location=(x, y, (z0 + z1) / 2), vertices=64)
    o = bpy.context.object
    if bevel:
        mod = o.modifiers.new("bevel", "BEVEL")
        mod.width, mod.segments = bevel, 2
    return add(o, m, parent)


tabung(0.034, 0.56, 0.63, CHROME, parent=paip)
cincin_uv = line([(0.052 * math.cos(a), TY + 0.052 * math.sin(a), 0.615) for a in np.linspace(0, 2 * math.pi, 49)[:-1]],
                 UV, 0.007)
cincin_uv.parent = paip
uv_l = bpy.data.lights.new("uv", "POINT")
uv_l.color = (0.3, 0.15, 1.0)
uv_o = bpy.data.objects.new("uv", uv_l)
scene.collection.objects.link(uv_o)
uv_o.parent, uv_o.location = rig, (0, TY, 0.52)

# gelas, air di dalam, pancuran
gelas = lathe([(0, 0.004), (0.094, 0.004), (0.11, 0.36), (0.104, 0.362), (0.088, 0.022), (0, 0.022)], KACA, (0, 0, 0))
gelas.rotation_euler.x = math.pi / 2
gelas.location = (0, TY, 0)
isi = tabung(0.089, -0.5, 0.5, AIR, bevel=0)
pancur = tabung(0.013, -0.5, 0.5, AIR, bevel=0)

# dua turas di dalam (Pre Carbon Block+ dan UF) + titisan yang ditapis
TURAS_OBJ = []
for y, nama in ((-0.05, "Carbon+"), (0.37, "UF")):
    tabung(0.15, 0.2, 1.2, TURAS, x=0.08, y=y)
    for z in (0.16, 1.24):
        tabung(0.165, z - 0.05, z + 0.05, CAP, x=0.08, y=y)
    o = text(nama, 0.07, (0.233, y, 0.7), INK)
    o.rotation_euler = (math.pi / 2, 0, math.pi / 2)
KOTOR = mat("titis_kotor", (1.0, 0.45, 0.1), emit=3.0)
BERSIH = mat("titis_bersih", (0.4, 0.8, 1.0), emit=3.0)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
bola = bpy.context.object
asas = bola.data
bpy.data.objects.remove(bola)
rng = random.Random(5)
titis = []
for n in range(150):
    me = asas.copy()
    me.materials.clear()
    me.materials.append(KOTOR)
    o = bpy.data.objects.new("titis", me)
    scene.collection.objects.link(o)
    o.parent = rig
    titis.append((o, rng.random(), rng.uniform(-0.2, 0.2), rng.uniform(0.16, 0.24), rng.uniform(0.7, 1.3)))


def alir(f, hidup):
    """Titisan lalu depan dua turas: jingga sebelum, biru selepas."""
    for o, v, dz, x, s in titis:
        p = (v + f / 24 * 0.22 * s) % 1
        o.location = (x + 0.05, -0.35 + p * 1.0, 0.7 + dz * 2.2)
        o.data.materials[0] = KOTOR if p < 0.5 else BERSIH
        o.scale = (0.009 * s * min(1.0, 8 * p, 8 * (1 - p)),) * 3
        o.hide_render = not hidup


# ---- papan neon + studio: sama seperti video peti sejuk 635L ----
F635 = open(os.path.join(HERE, "fridge.py")).read()


def bahagian(a, b):
    return F635[F635.index(a):F635.index(b)]


exec(bahagian("# ---- papan neon", "# (mula, akhir"))
exec(bahagian("def neon_level", "def pose"))

PAPAN = [o for o in scene.collection.objects
         if o.type in ("CURVE", "MESH") and o.data.materials
         and o.data.materials[0] in (NEON, NEON_S, NEON_RED, PLATE)]
assert len(PAPAN) >= 14
HERO = (0, 0, 1.18)
# (mula, akhir, kamera mula/akhir, sasaran (rig) mula/akhir, lensa, f-stop, pusingan darjah)
SHOTS = [
    (1, 96, (0.2, -4.8, 2.1), (0, -6.6, 1.6), (0, 0.6, 2.2), HERO, 68, 2.4, (-50, -22)),
    (97, 216, (-0.3, -4.4, 1.5), (0.2, -3.9, 1.4), (0, F, 1.17), (0, F, 1.17), 80, 2.8, (-14, 6)),
    (217, 360, (-1.2, -4.8, 1.3), (-0.5, -4.4, 1.0), (0, -0.4, 0.72), (0, TY, 0.6), 72, 2.8, (22, 40)),
    (361, 480, (0.3, -6.4, 1.5), (-0.3, -6.0, 1.3), (0, 0.1, 0.75), (0, 0.1, 0.75), 70, 3.2, (-96, -76)),
    (481, 576, (-0.8, -3.4, 0.3), (-0.4, -3.0, 0.42), (0, TY, 0.68), (0, TY, 0.66), 80, 2.8, (25, 45)),
    (577, 648, (0, -6.4, 1.6), (0, -6.4, 1.7), (0, 0, 0.95), (0, 0, 0.95), 70, 3.2, (0, 360)),
    (649, FRAMES, (0, -6.8, 1.1), (0, -6.2, 1.5), HERO, HERO, 70, 2.8, (-60, -30)),
]


def smooth(f, a, b):
    t = min(max((f - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def pose(f):
    a, b, c0, c1, t0, t1, lens, fstop, (r0, r1) = next(s for s in SHOTS if s[0] <= f <= s[1])
    t = (f - a) / (b - a)
    e = t * t * (3 - 2 * t)
    ang = math.radians(r0 + (r1 - r0) * e)
    rig.rotation_euler.z = ang
    lt = Vector(t0).lerp(Vector(t1), e)
    target = Vector((lt.x * math.cos(ang) - lt.y * math.sin(ang), lt.x * math.sin(ang) + lt.y * math.cos(ang), lt.z))
    cam.location = Vector(c0).lerp(Vector(c1), e)
    aim(cam, target)
    cam.data.lens, cam.data.dof.aperture_fstop = lens, fstop
    cam.data.dof.focus_distance = (target - cam.location).length
    # paparan isi padu bertukar di babak panel
    v = 1 if f < 97 or f > 216 else min((f - 97) // 30, 3)
    for i, o in enumerate(VOL):
        o.hide_render = i != v
    for o in TEMP:
        o.hide_render = 97 <= f <= 216 and TEMP.index(o) != (f // 12) % 3
    # paip turun semasa menuang dan UV
    turun = smooth(f, 224, 260) * (1 - smooth(f, 344, 360)) + (1 if 481 <= f <= 576 else 0)
    paip.location.z = 0.23 * (1 - turun)
    # gelas + air: hanya babak menuang
    tuang = 217 <= f <= 360
    gelas.hide_render = not tuang
    paras = smooth(f, 266, 336)
    h = max(0.001, 0.27 * paras)
    isi.scale.z, isi.location.z = h, 0.024 + h / 2
    isi.hide_render = not tuang or paras <= 0
    mula = 0.56
    bawah = 0.024 + h
    pancur.scale.z, pancur.location.z = mula - bawah, (mula + bawah) / 2
    pancur.hide_render = not 264 <= f <= 336
    # panel sisi dibuka untuk turas
    buka = smooth(f, 368, 396) * (1 - smooth(f, 462, 478))
    sisi.location.x = W2 - 0.018 + 0.9 * buka
    sisi.hide_render = buka > 0.97
    alir(f, 392 <= f <= 462)
    uv = 481 <= f <= 576
    denyut = smooth(f, 492, 512) * (0.8 + 0.2 * math.sin(f / 4)) if uv else 0.0
    cincin_uv.hide_render = denyut <= 0
    uv_l.energy = 3.0 * denyut
    for o in PAPAN:
        o.hide_render = 97 <= f <= 576
    n = neon_level(f)
    s = n * (0.1 if f > 56 and random.Random(1000 + f // 3).random() < 0.12 else 1.0)
    for m, val in ((NEON, 3.0 * n), (NEON_S, 3.0 * s), (NEON_RED, 2.2 * n), (PLATE, 0.6 * n)):
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = val
    k = 0 if 97 <= f <= 576 else n          # papan disorok: cahaya merahnya juga
    glow.data.energy, wash.data.energy = 14 * k, 10 * k


r = scene.render
r.engine = "CYCLES"
scene.view_settings.view_transform = "Standard"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 8
scene.cycles.transparent_max_bounces = 16
r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 720, 1280, args.scale
frames_dir = os.path.join(OUT, args.out if args.out != "cine" else "wp")
os.makedirs(frames_dir, exist_ok=True)

assert [s[0] for s in SHOTS[1:]] == [s[1] + 1 for s in SHOTS[:-1]] and SHOTS[-1][1] == FRAMES
STILLS = os.environ.get("STILLS")  # ujian: STILLS=1,200 python wp.py --out ujian
todo = [int(x) for x in STILLS.split(",")] if STILLS else [args.still] if args.still else range(1, FRAMES + 1)
for f in todo:
    path = os.path.join(frames_dir, f"f_{f:04d}.png")
    if os.path.exists(path) and not (STILLS or args.still):
        continue  # sambung semula kalau terhenti
    scene.frame_set(f)
    pose(f)
    r.filepath = path
    bpy.ops.render.render(write_still=True)
