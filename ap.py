"""Video 30 saat: penapis udara LG PuriCare AeroMini (AS30GGW10). Aliran 360, lampu kualiti udara, turas H13.

python ap.py [--still N] [--samples N] [--out nama]
"""
import os
import random

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "washer_tower.py")).read().split("# Ukuran dalam piksel")[0])

# ukuran rasmi 250 x 360 x 250 mm (atas 215 mm), dibina 4x supaya sepadan dengan studio
RB, RT, H_AP = 0.50, 0.43, 1.44
Z0 = 0.02
TOP = Z0 + H_AP
MID = Z0 + 0.66                             # had atas bahagian berlubang


def radius(z):
    return RB + (RT - RB) * (z - Z0) / H_AP


WHITE = mat("putih", (0.62, 0.63, 0.64), rough=0.42)
HOLE = mat("lubang", (0.09, 0.095, 0.1), rough=0.6)
DARK = mat("gelap", (0.004, 0.004, 0.005), rough=0.7)
GREY = mat("kelabu", (0.22, 0.23, 0.24), rough=0.4)
CARBON = mat("turas", (0.05, 0.055, 0.06), rough=0.8)
MEDIA = mat("turas_lipat", (0.55, 0.57, 0.6), rough=0.7)
AQI = mat("aqi", (0.1, 1.0, 0.2), emit=3.0)

badan = bpy.data.objects.new("badan", None)    # badan diangkat untuk tunjuk turas
scene.collection.objects.link(badan)
badan.parent = rig


def pusing(profile, m, parent):
    """lathe() sedia ada ikut paksi Y; tegakkan ke paksi Z."""
    o = lathe(profile, m, (0, 0, 0), parent)
    o.rotation_euler.x = math.pi / 2
    return o


# cangkerang luar (bawah terbuka), alur sambungan, bibir atas
pusing([(RB - 0.02, Z0), (RB, Z0 + 0.012), (radius(MID), MID), (RT, TOP - 0.02), (RT - 0.006, TOP - 0.004),
        (RT - 0.025, TOP)], WHITE, badan)
line([(radius(MID) * math.cos(a), radius(MID) * math.sin(a), MID) for a in np.linspace(0, 2 * math.pi, 97)[:-1]],
     GREY, 0.0022).parent = badan
# lubang-lubang 360 darjah
verts, faces = [], []
ROWS, COLS = 26, 132
for j in range(ROWS):
    z = Z0 + 0.05 + j * (MID - Z0 - 0.09) / (ROWS - 1)
    r = radius(z) + 0.0012
    hole = 0.0075 * (1 - 0.45 * j / ROWS)
    for i in range(COLS):
        a = 2 * math.pi * (i + 0.5 * (j % 2)) / COLS
        n0 = len(verts)
        for k in range(6):
            da, dz = hole * math.cos(k * math.pi / 3) / r, hole * math.sin(k * math.pi / 3)
            verts.append((r * math.cos(a + da), r * math.sin(a + da), z + dz))
        faces.append(tuple(range(n0, n0 + 6)))
mesh("lubang", verts, faces, HOLE, badan, False)

# atas: ruang gelap, jeriji, panel sentuh di depan
disc_o = pusing([(0, TOP - 0.03), (RT - 0.024, TOP - 0.03), (RT - 0.024, TOP - 0.001)], DARK, badan)
RG = RT - 0.04
for i in range(27):
    x = -RG + 0.012 + i * (2 * RG - 0.024) / 26
    half = math.sqrt(RG * RG - x * x)
    y0, y1 = -min(half, 0.2), half
    box((0.017, y1 - y0, 0.014), (x, (y0 + y1) / 2, TOP - 0.008), WHITE, 0.004, badan)
# panel: tembereng bulatan di depan, sampai ke bibir
R = RT - 0.022
a0 = math.asin(0.2 / R)
seg = [(R * math.cos(t), R * math.sin(t), TOP + 0.002) for t in np.linspace(math.pi + a0, 2 * math.pi - a0, 40)]
mesh("panel", seg, [tuple(range(len(seg)))], WHITE, badan, False)
for i, label in enumerate(("I/O", "AUTO", "PM1.0", "Wi-Fi")):
    text(label, 0.026, (-0.17 + i * 0.113, -0.3, TOP + 0.0045), GREY).parent = badan
for o in badan.children:
    if o.type == "FONT":
        o.rotation_euler = (0, 0, 0)        # teks panel rebah di atas
box((0.16, 0.012, 0.006), (0, -0.225, TOP + 0.004), AQI, 0.002, badan)
# logo depan + penutup belakang
text("LG", 0.042, (0.022, -radius(1.05) - 0.003, 1.05), GREY).parent = badan
disc(0.019, -0.034, -radius(1.05) - 0.001, 1.05, GREY, badan)
box((0.14, 0.02, 0.1), (0, radius(0.72) - 0.004, 0.72), GREY, 0.008, badan)
box((0.11, 0.006, 0.006), (0, radius(0.72) + 0.007, 0.72), DARK, 0, badan)

# ---- turas di dalam ----
pusing([(0, Z0), (RB - 0.05, Z0), (RB - 0.05, Z0 + 0.05), (0, Z0 + 0.05)], GREY, rig)
pusing([(0.33, Z0 + 0.05), (0.33, MID - 0.05)], CARBON, rig)
for i in range(72):
    a = i / 72 * 2 * math.pi
    o = box((0.075, 0.012, MID - Z0 - 0.12), (0.365 * math.cos(a), 0.365 * math.sin(a), (MID + Z0) / 2), MEDIA, 0.002, rig)
    o.rotation_euler.z = a
for z in (Z0 + 0.065, MID - 0.045):
    pusing([(0.2, z - 0.022), (0.41, z - 0.022), (0.415, z), (0.41, z + 0.022), (0.2, z + 0.022)], GREY, rig)
label = text("H13", 0.085, (0, -0.415, 0.34), PRINT)

# ---- zarah udara: masuk di bawah (jingga), keluar di atas (biru) ----
KOTOR = mat("zarah_kotor", (1.0, 0.45, 0.1), emit=3.0)
BERSIH = mat("zarah_bersih", (0.45, 0.85, 1.0), emit=3.0)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
bola = bpy.context.object
asas = bola.data
bpy.data.objects.remove(bola)
rng = random.Random(5)
zarah = []
for n in range(320):
    keluar = n >= 180
    me = asas.copy()
    me.materials.clear()
    me.materials.append(BERSIH if keluar else KOTOR)
    o = bpy.data.objects.new("zarah", me)
    scene.collection.objects.link(o)
    zarah.append((o, keluar, rng.uniform(0, 2 * math.pi), rng.random(), rng.random(), rng.uniform(0.7, 1.3)))


def alir(f, kuat):
    for o, keluar, a, u, v, s in zarah:
        p = (v + f / 24 * 0.45 * s) % 1
        if keluar:
            r = math.sqrt(u) * 0.36 * (1 + 0.9 * p)
            z = TOP + 0.03 + p * 0.75
            a2 = a + p * 1.5
        else:
            r = 1.05 - (1.05 - radius(0.3)) * p
            z = Z0 + 0.06 + u * (MID - Z0 - 0.12)
            a2 = a + p * 0.9
        o.location = (r * math.cos(a2), r * math.sin(a2), z)
        o.scale = (0.0085 * s * min(1.0, 5 * p, 4 * (1 - p)) * kuat,) * 3
        o.hide_render = kuat <= 0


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
# (mula, akhir, kamera mula/akhir, sasaran mula/akhir, lensa, f-stop, pusingan darjah)
SHOTS = [
    (1, 96, (0.2, -4.6, 2.1), (0, -6.4, 1.6), (0, 0.95, 2.22), HERO, 68, 2.2, (-35, -10)),
    (97, 216, (-0.6, -5.6, 2.0), (0.4, -5.2, 1.8), (0, 0, 0.95), (0, 0, 0.95), 68, 2.8, (-12, 12)),
    (217, 312, (-0.4, -2.3, 2.9), (0.2, -1.9, 2.7), (0, -0.12, 1.42), (0, -0.2, 1.44), 70, 2.8, (8, -6)),
    (313, 456, (0.5, -5.0, 1.7), (-0.2, -4.6, 1.5), (0, 0, 1.02), (0, 0, 1.02), 65, 3.2, (-18, 18)),
    (457, 600, (0, -5.6, 1.6), (0, -5.6, 1.8), (0, 0, 1.0), (0, 0, 1.0), 70, 2.8, (0, 360)),
    (601, FRAMES, (0, -6.6, 1.1), (0, -6.0, 1.6), HERO, HERO, 70, 2.6, (-40, -8)),
]


def smooth(f, a, b):
    t = min(max((f - a) / (b - a), 0.0), 1.0)
    return t * t * (3 - 2 * t)


# Smart Indicator rasmi: merah, jingga, kuning, hijau (sangat buruk -> baik)
WARNA_AQI = ((1.0, 0.03, 0.02), (1.0, 0.25, 0.0), (1.0, 0.75, 0.0), (0.05, 1.0, 0.15))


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
    # turas: badan diangkat 330-362, turun 424-452
    angkat = smooth(f, 330, 362) * (1 - smooth(f, 424, 452))
    badan.location.z = 0.68 * angkat
    label.hide_render = angkat < 0.6
    # lampu kualiti udara: merah -> hijau semasa babak dekat
    i = 3 if f > 300 else 0 if f < 240 else min(int((f - 240) / 20), 3)
    col = (*WARNA_AQI[i], 1)
    b_aqi = AQI.node_tree.nodes["Principled BSDF"]
    b_aqi.inputs["Base Color"].default_value = col
    b_aqi.inputs["Emission Color"].default_value = col
    alir(f, max(smooth(f, 100, 120) * (1 - smooth(f, 204, 216)), smooth(f, 620, 650)))
    for o in PAPAN:
        o.hide_render = 97 <= f <= 456
    n = neon_level(f)
    s = n * (0.1 if f > 56 and random.Random(1000 + f // 3).random() < 0.12 else 1.0)
    for m, v in ((NEON, 3.0 * n), (NEON_S, 3.0 * s), (NEON_RED, 2.2 * n), (PLATE, 0.6 * n)):
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
    k = 0 if 97 <= f <= 456 else n          # papan disorok: cahaya merahnya juga
    glow.data.energy, wash.data.energy = 14 * k, 10 * k


r = scene.render
r.engine = "CYCLES"
scene.view_settings.view_transform = "Standard"
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
scene.cycles.transparent_max_bounces = 16
r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 720, 1280, args.scale
frames_dir = os.path.join(OUT, args.out if args.out != "cine" else "ap")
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
