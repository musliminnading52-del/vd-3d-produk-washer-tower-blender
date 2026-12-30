"""Video 30 saat: pengering heat pump LG 10kg (RX10VHP3KR, matt black). Diubah daripada wm.py.

python dry.py [--still N] [--samples N] [--out nama]
"""
import os
import random

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "washer_tower.py")).read().split("# Ukuran dalam piksel")[0])

# 600 x 850 x 660 mm; koordinat diambil daripada foto depan rasmi 1044x1334 (680 px = lebar)
BW, BD = 1.0, 1.1
F = -BD / 2
PX = BW / 680


def X(px):
    return (px - 522) * PX


def Z(py):
    return (1144 - py) * PX


TOP, ZD = Z(186), Z(626)              # atas badan, tengah pintu
BADAN = mat("grafit", (0.028, 0.029, 0.032), metal=0.45, rough=0.42)
PANEL = mat("grafit2", (0.022, 0.024, 0.028), metal=0.4, rough=0.3)
SEAL = mat("getah", (0.13, 0.17, 0.22), rough=0.5)
DRUM = mat("dram", (0.55, 0.57, 0.6), metal=1.0, rough=0.26)
PUTIH = mat("teks", (0.55, 0.56, 0.58), emit=0.7)
NYALA = mat("nyala", (0.85, 0.92, 1.0), emit=2.2)
BIRU = mat("tangki", (0.35, 0.6, 0.9), rough=0.3)
PLASTIK = mat("plastik", (0.75, 0.77, 0.8), rough=0.35)
AIR = mat("panas", (1.0, 0.45, 0.12), emit=1.8)
STIM = mat("habuk", (0.9, 0.8, 0.55), emit=1.1)

body = box((BW, BD, TOP - Z(1116)), (0, 0, (TOP + Z(1116)) / 2), BADAN, bevel=0)
lubang = lathe([(0, 0), (0.36, 0), (0.36, 1.25), (0, 1.25)], HOLE, (0, F - 0.5, ZD))
lubang.hide_render = lubang.hide_viewport = True
mod = body.modifiers.new("lubang", "BOOLEAN")
mod.object, mod.operation, mod.solver = lubang, "DIFFERENCE", "EXACT"
# laci dikorek juga supaya boleh ditarik keluar
ceruk = box((220 * PX, 0.8, 104 * PX), (X(313), F, Z(265)), PANEL, bevel=0)
ceruk.hide_render = ceruk.hide_viewport = True
mod = body.modifiers.new("laci", "BOOLEAN")
mod.object, mod.operation, mod.solver = ceruk, "DIFFERENCE", "EXACT"
mod = body.modifiers.new("bevel", "BEVEL")
mod.width, mod.segments, mod.limit_method = 0.014, 4, "ANGLE"
box((BW - 0.04, BD - 0.04, 0.008), (0, 0, TOP + 0.003), GLOSS, 0.003)
for x in (-0.43, 0.43):
    for y in (F + 0.08, -F - 0.08):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.028, depth=Z(1116), location=(x, y, Z(1116) / 2))
        add(bpy.context.object, GLOSS)

# getah dan bibir bukaan
lathe([(0.405, 0.0), (0.385, -0.02), (0.335, -0.012), (0.315, 0.02), (0.34, 0.06), (0.36, 0.05)], SEAL, (0, F, ZD))

# ---- pintu berengsel kiri ----
PR = 296 * PX
pintu = bpy.data.objects.new("pintu", None)
scene.collection.objects.link(pintu)
pintu.parent, pintu.location = rig, (-PR, F - 0.012, ZD)
for profil, m in (([(PR, 0.006), (PR - 0.004, -0.035), (PR - 0.018, -0.048), (PR - 0.03, -0.044)], CHROME),
                  ([(PR - 0.03, -0.044), (PR - 0.06, -0.058), (0.36, -0.06), (0.315, -0.048), (0.3, -0.03)], GLOSS),
                  ([(0.305, -0.04), (0.27, -0.065), (0.2, -0.085), (0.1, -0.097), (0.0, -0.1)], GLASS),
                  ([(0.31, -0.02), (0.24, 0.09), (0.12, 0.115), (0.0, 0.12)], GLASS)):
    lathe(profil, m, (PR, 0, 0), pintu)
box((0.07, 0.03, 0.2), (-PR + 0.03, F - 0.002, ZD), CHROME, 0.008)

# ---- dram ----
spin = bpy.data.objects.new("dram", None)
scene.collection.objects.link(spin)
spin.parent, spin.location = rig, (0, 0, ZD)
back = F + 0.66


def polar(r, a, y):
    return (r * math.cos(a), y, r * math.sin(a))


lathe([(0.0, back), (0.27, back), (0.33, back - 0.04), (0.345, back - 0.1), (0.345, F + 0.07), (0.325, F + 0.045)],
      DRUM, parent=spin)
for i in range(3):
    a = math.pi / 2 + i * 2 * math.pi / 3
    arm = box((0.29, 0.03, 0.07), polar(0.14, a, back - 0.025), DRUM, 0.015, spin)
    arm.rotation_euler.y = -a
    lift = box((0.06, 0.42, 0.045), polar(0.322, a + math.pi / 3, back - 0.27), DRUM, 0.018, spin)
    lift.rotation_euler.y = math.pi / 2 - (a + math.pi / 3)
disc(0.075, 0, back - 0.07, 0, DRUM, spin, 0.055)
disc(0.025, 0, back - 0.078, 0, CHROME, spin, 0.012)
for ring_r in [0.11 + 0.022 * i for i in range(8)]:
    n = int(2 * math.pi * ring_r / 0.024)
    for i in range(n):
        a = 2 * math.pi * i / n
        if math.cos(3 * (a - math.pi / 2)) < 0.8:
            disc(0.0058, *polar(ring_r, a, back - 0.004), HOLE, spin)
dl = bpy.data.lights.new("dram_lampu", "POINT")
dl.energy, dl.color, dl.shadow_soft_size = 4.0, (0.75, 0.88, 1.0), 0.05
dlo = bpy.data.objects.new("dram_lampu", dl)
scene.collection.objects.link(dlo)
dlo.parent, dlo.location = rig, (0, F + 0.12, ZD + 0.24)

# ---- panel atas ----
P = F - 0.004


def teks(s, size, px, py, m=PUTIH):
    return text(s, size, (X(px), P - 0.004, Z(py)), m)


lathe([(0.07, 0.0), (0.068, -0.045), (0.056, -0.052)], CHROME, (X(526), F, Z(256)))
lathe([(0.056, -0.052), (0.0, -0.054)], GLOSS, (X(526), F, Z(256)))
MOD = []
for tajuk, ket in (("AI Dry", "Cupboard"), ("TurboDry", "81 min"), ("Allergy Care", "Dry")):
    MOD.append([text(tajuk, 0.017 if len(tajuk) > 8 else 0.024, (X(526), F - 0.058, Z(256) + 0.01), NYALA),
                text(ket, 0.014, (X(526), F - 0.058, Z(256) - 0.022), PUTIH)])
for px, t in ((450, "O"), (600, "▶II")):
    lathe([(0.028, 0.0), (0.026, -0.012), (0.0, -0.014)], PANEL, (X(px), F, Z(258)))
    text(t, 0.019, (X(px), F - 0.019, Z(258)), PUTIH)
box((194 * PX, 0.008, 48 * PX), (X(738), F, Z(258)), GLOSS, 0.004)
for i in range(6):
    disc(0.0045, X(665 + i * 29), P - 0.005, Z(250), NYALA if i < 4 else PANEL)
    disc(0.0035, X(665 + i * 29), P - 0.005, Z(270), PUTIH)
teks("INVERTER\nCOMPRESSOR, MOTOR", 0.013, 772, 310)
teks("10", 0.05, 830, 308, NYALA)

# tangki air dalam laci (boleh ditarik)
laci = bpy.data.objects.new("laci", None)
scene.collection.objects.link(laci)
laci.parent = rig
box((222 * PX, 0.035, 110 * PX), (X(313), F - 0.012, Z(265)), PANEL, 0.008, laci)
disc(0.022, X(226), F - 0.034, Z(231), LOGO, laci)
text("LG", 0.052, (X(262), F - 0.033, Z(231)), LOGO).parent = laci
box((160 * PX, 0.008, 30 * PX), (X(311), F - 0.032, Z(285)), GLOSS, 0.006, laci)
text("10kg", 0.028, (X(380), F - 0.033, Z(232)), PUTIH).parent = laci
box((205 * PX, 0.4, 62 * PX), (X(313), F + 0.2, Z(265) - 0.01), BIRU, 0.02, laci)
box((170 * PX, 0.3, 0.008), (X(313), F + 0.2, Z(265) + 0.038), BIRU, 0.003, laci)
disc(0.02, X(350), F + 0.1, Z(265) + 0.046, PLASTIK, laci).rotation_euler.x = 0

# penutup penapis bawah
line([(X(a), F - 0.002, Z(b)) for a, b in ((228, 946), (494, 946), (494, 1102), (228, 1102))], GLOSS, 0.003)

# ---- baju, semburan air, stim ----
rng = random.Random(7)
BAJU = []
warna = [(0.6, 0.05, 0.05), (0.05, 0.15, 0.55), (0.75, 0.75, 0.72), (0.8, 0.5, 0.05), (0.05, 0.35, 0.2)]
for i in range(14):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=0.085)
    o = bpy.context.object
    for v in o.data.vertices:            # kain renyuk
        p = v.co * 34
        v.co *= 1 + 0.32 * math.sin(p.x + i) * math.sin(p.y * 1.3 + 2 * i) * math.sin(p.z + 0.7 * i)
    o.scale = (1.25, 0.9, 0.62)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons))
    add(o, mat(f"kain{i}", warna[i % 5], rough=0.9))
    BAJU.append((o, rng.uniform(-0.75, 0.75), rng.uniform(0.12, 0.25), rng.uniform(0.14, 0.5),
                 rng.uniform(0, 6.3), rng.uniform(2.0, 3.6)))

bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1)
bola = bpy.context.object
asas = bola.data
bpy.data.objects.remove(bola)


def zarah(n, m):
    out = []
    for i in range(n):
        me = asas.copy()
        me.materials.clear()
        me.materials.append(m)
        o = bpy.data.objects.new("zarah", me)
        scene.collection.objects.link(o)
        o.parent = rig
        out.append((o, rng.random(), rng.random(), rng.random(), rng.uniform(0.7, 1.3)))
    return out


SEMBUR = zarah(240, AIR)
WAP = zarah(240, STIM)


def basuh(f, hidup, sembur, stim):
    for o, a0, r, y, fasa, laju in BAJU:
        a = -math.pi / 2 + a0 + 0.55 * math.sin(f / 24 * laju + fasa) * hidup
        lompat = max(0.0, math.sin(f / 24 * laju * 1.7 + fasa * 2)) ** 3 * 0.12 * hidup
        o.location = ((r - lompat) * math.cos(a), F + y, ZD + (r - lompat) * math.sin(a))
        o.rotation_euler = (fasa, f / 24 * laju * hidup + fasa, fasa * 0.5)
    for i, (o, u, v, w, s) in enumerate(SEMBUR):
        p = (u + f / 24 * 0.55 * s) % 1
        a = 2 * math.pi * (v + p * 0.9)
        r = 0.1 + 0.2 * w
        o.location = (r * math.cos(a), F + 0.08 + 0.45 * p, ZD + r * math.sin(a))
        o.scale = (0.0055 * s * min(1.0, 6 * p, 5 * (1 - p)) * sembur,) * 3
        o.hide_render = sembur <= 0
    for o, u, v, w, s in WAP:                      # habuk berkurang sepanjang kitaran
        baki = max(0.0, 1 - (f - 304) / 80 - 0.25 * u)
        o.location = ((v - 0.5) * 0.5 + 0.02 * math.sin(f / 9 + u * 9), F + 0.09 + 0.3 * w,
                      ZD + (u - 0.5) * 0.48 + 0.02 * math.cos(f / 8 + v * 7))
        o.scale = (0.008 * s * baki * stim,) * 3
        o.hide_render = stim <= 0 or baki <= 0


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
area((-1.7, 1.2, 1.3), 90, 0.12, 2.2, (0.65, 0.85, 1.0))     # tepi: badan gelap pada latar gelap
area((1.7, 1.2, 1.3), 110, 0.12, 2.2, (1.0, 0.8, 0.6))
area((0.0, 0.2, 3.3), 40, 1.2, 1.2, (1.0, 0.97, 0.92))

HERO = (0, 0, 1.18)
# (mula, akhir, kamera mula/akhir, sasaran (rig) mula/akhir, lensa, f-stop, pusingan darjah)
SHOTS = [
    (1, 96, (0.2, -5.4, 2.1), (0, -7.0, 1.6), (0, 0, 2.22), HERO, 68, 2.4, (-42, -16)),
    (97, 192, (-0.4, -2.9, 1.62), (0.2, -2.5, 1.5), (X(526), F, Z(270)), (X(526), F, Z(256)), 80, 2.2, (-10, 8)),
    (193, 300, (0.3, -4.0, 1.15), (-0.2, -3.4, 0.95), (0, F, ZD), (0, F, ZD), 75, 2.4, (-8, 8)),
    (301, 396, (-0.3, -3.2, 1.0), (0.2, -3.0, 0.9), (0, F, ZD), (0, F, ZD), 75, 2.4, (8, -6)),
    (397, 492, (0.3, -5.6, 1.5), (-0.2, -4.8, 1.25), (-0.2, F, ZD), (-0.1, F, ZD), 68, 3.0, (8, 20)),
    (493, 564, (-1.3, -3.3, 2.5), (-0.7, -3.0, 2.3), (X(313), F - 0.15, Z(265)), (X(313), F - 0.15, Z(265)), 75, 2.8, (6, 14)),
    (565, 648, (0, -6.6, 1.6), (0, -6.6, 1.7), (0, 0, 0.95), (0, 0, 0.95), 70, 3.2, (0, 360)),
    (649, FRAMES, (0, -7.0, 1.1), (0, -6.4, 1.5), HERO, HERO, 70, 2.8, (-52, -24)),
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
    mod_i = 1 if 193 <= f <= 300 else 2 if 301 <= f <= 396 else 0
    for i, pair in enumerate(MOD):
        for o in pair:
            o.hide_render = i != mod_i
    pintu.rotation_euler.z = math.radians(-108) * smooth(f, 404, 444) * (1 - smooth(f, 470, 492))
    laci.location.y = -0.27 * smooth(f, 500, 528) * (1 - smooth(f, 548, 564))
    # dram berpusing semasa basuh
    hidup = smooth(f, 193, 215) * (1 - smooth(f, 380, 396))
    spin.rotation_euler.y = (f - 193) / 24 * 4.2 if 193 <= f <= 396 else 0.0
    basuh(f, hidup, hidup if 205 <= f <= 300 else 0, hidup if 304 <= f <= 392 else 0)
    for o, *_ in BAJU:
        o.hide_render = not 193 <= f <= 396
    for o in PAPAN:
        o.hide_render = 97 <= f <= 564
    n = neon_level(f)
    s = n * (0.1 if f > 56 and random.Random(1000 + f // 3).random() < 0.12 else 1.0)
    for m, val in ((NEON, 3.0 * n), (NEON_S, 3.0 * s), (NEON_RED, 2.2 * n), (PLATE, 0.6 * n)):
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = val
    k = 0 if 97 <= f <= 564 else n          # papan disorok: cahaya merahnya juga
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
frames_dir = os.path.join(OUT, args.out if args.out != "cine" else "dry")
os.makedirs(frames_dir, exist_ok=True)

assert [s[0] for s in SHOTS[1:]] == [s[1] + 1 for s in SHOTS[:-1]] and SHOTS[-1][1] == FRAMES
STILLS = os.environ.get("STILLS")  # ujian: STILLS=1,200 python dry.py --out ujian
todo = [int(x) for x in STILLS.split(",")] if STILLS else [args.still] if args.still else range(1, FRAMES + 1)
for f in todo:
    path = os.path.join(frames_dir, f"f_{f:04d}.png")
    if os.path.exists(path) and not (STILLS or args.still):
        continue  # sambung semula kalau terhenti
    scene.frame_set(f)
    pose(f)
    r.filepath = path
    bpy.ops.render.render(write_still=True)
