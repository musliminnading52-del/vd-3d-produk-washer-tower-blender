"""Video 30 saat: TV LG OLED AI B6 65" (OLED65B6SSA). Skrin beranimasi, profil nipis, pusing 360.

python tv.py [--still N] [--samples N] [--out nama]
"""
import os
import random

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "washer_tower.py")).read().split("# Ukuran dalam piksel")[0])

# ukuran rasmi tanpa kaki: 1449 x 832 x 45.9 mm
W, H_TV, DEPTH = 1.449, 0.832, 0.0459
ZC = 1.12                                   # pusat skrin
TOP, BOT = ZC + H_TV / 2, ZC - H_TV / 2
FRONT = -DEPTH / 2

SKIN = mat("tv_frame", (0.012, 0.012, 0.014), metal=0.7, rough=0.35)
BACKM = mat("tv_back", (0.03, 0.032, 0.036), metal=0.5, rough=0.5)
PORT = mat("port", (0.001, 0.001, 0.001), rough=0.6)

# panel nipis penuh + kotak elektronik di bahagian bawah belakang
box((W, 0.012, H_TV), (0, FRONT + 0.006, ZC), SKIN, 0.002, rig)
box((W * 0.74, DEPTH - 0.012, H_TV * 0.47), (0, FRONT + 0.012 + (DEPTH - 0.012) / 2, BOT + H_TV * 0.245), BACKM, 0.01, rig)
for i in range(14):
    box((0.012, 0.004, 0.07), (-0.14 + i * 0.022, DEPTH / 2, BOT + 0.32), PORT, 0.001, rig)
for i in range(4):
    box((0.022, 0.004, 0.008), (0.45, DEPTH / 2, BOT + 0.11 + i * 0.03), PORT, 0.001, rig)
text("LG OLED", 0.035, (0.0, DEPTH / 2 + 0.004, BOT + 0.23), PRINT).rotation_euler.z = math.pi
box((0.07, 0.014, 0.014), (0, FRONT + 0.008, BOT - 0.008), SKIN, 0.003, rig)
text("LG", 0.011, (0, FRONT, BOT - 0.008), LOGO)

# ---- skrin: gambar asal dijana setiap frame ----
IW, IH = 1280, 736
skrin = bpy.data.images.new("skrin", IW, IH, alpha=True, float_buffer=False)
U, V = np.meshgrid(np.linspace(-1.74, 1.74, IW), np.linspace(-1, 1, IH))
RAINBOW = np.array([(1, .05, .12), (1, .45, 0), (1, .85, .05), (.1, .85, .2), (0, .55, 1), (.45, .1, .9), (1, .05, .12)])
rs = np.random.default_rng(3)
STREAKS = [(rs.uniform(-.95, .95), rs.uniform(0, 1), rs.uniform(.5, 1.6), rs.uniform(.008, .03), rs.integers(6))
           for _ in range(70)]


def warna(h):
    h = (h % 1) * 6
    i = h.astype(int)
    k = (h - i)[..., None]
    return RAINBOW[i] * (1 - k) + RAINBOW[i + 1] * k


def seni(t):
    """Gelombang berlapis berwarna atas hitam pekat."""
    out = np.zeros((IH, IW, 3))
    for cx, cy, r, hue, sp in ((-.75, -.15, .72, .0, .5), (.35, .35, .8, .12, -.4), (.9, -.55, .62, .5, .7),
                               (-.15, -.8, .7, .3, -.6),
                               (-1.35, -.8, .6, .72, .8), (1.4, .1, .5, .62, -.9)):
        dx, dy = U - cx - .08 * math.sin(t * sp), V - cy - .06 * math.cos(t * sp * 1.3)
        a = np.arctan2(dy, dx)
        d = np.hypot(dx, dy) / (r * (1 + .09 * np.sin(5 * a + t * sp * 3) + .05 * np.sin(3 * a - t)))
        k = np.clip((1 - d) * 40, 0, 1)[..., None]
        lipat = .2 + .8 * (.5 + .5 * np.sin(d * 17 - t * 2.5 + 2 * a)) ** 1.5
        kilau = (np.clip(np.sin(d * 17 - t * 2.5 + 2 * a), 0, 1) ** 12 * d.clip(0, 1) * .45)[..., None]
        c = warna(hue + d * .28 + .04 * np.sin(a + t)) * (lipat * (.35 + .65 * d.clip(0, 1)))[..., None] + kilau
        out = out * (1 - k) + c * k
    return out


def laju(t):
    """Jalur cahaya pantas (babak 144Hz)."""
    out = np.zeros((IH, IW, 3))
    for y, x0, sp, th, c in STREAKS:
        head = ((x0 + t * sp * .9) % 1) * 6 - 3
        yy = y * (.25 + .75 * np.abs(U) / 1.74)          # perspektif: menumpu di tengah
        band = np.exp(-((V - yy) / (th * (.3 + np.abs(U)))) ** 2)
        tail = np.where(U < head, np.exp((U - head) * 1.6), 0)
        out += RAINBOW[c] * (band * tail)[..., None]
    return out.clip(0, 1)


def lukis(f):
    t = f / 24
    k = min(max((f - 372) / 12, 0), 1) * (1 - min(max((f - 462) / 12, 0), 1))   # tukar ke babak laju
    rgb = seni(t) if k == 0 else laju(t) if k == 1 else seni(t) * (1 - k) + laju(t) * k
    px = np.ones((IH, IW, 4), np.float32)
    px[..., :3] = rgb
    skrin.pixels.foreach_set(px.ravel())
    skrin.update()
    skrin.update_tag()      # Cycles simpan tekstur lama kalau tidak ditanda


bpy.ops.mesh.primitive_plane_add(size=1, location=(0, FRONT - 0.0006, ZC), rotation=(math.pi / 2, 0, 0))
screen = bpy.context.object
screen.scale = (W - 0.012, H_TV - 0.012, 1)
SCREEN = mat("screen", (0.0, 0.0, 0.0), rough=0.08)
nt = SCREEN.node_tree
tex = nt.nodes.new("ShaderNodeTexImage")
tex.image = skrin
bsdf = nt.nodes["Principled BSDF"]
nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
bsdf.inputs["Emission Strength"].default_value = 1.0
bsdf.inputs["Specular IOR Level"].default_value = 0.15
add(screen, SCREEN)

# ---- papan neon + studio: sama seperti video peti sejuk 635L ----
F635 = open(os.path.join(HERE, "fridge.py")).read()


def bahagian(a, b):
    return F635[F635.index(a):F635.index(b)]


exec(bahagian("# ---- papan neon", "# (mula, akhir"))
exec(bahagian("def neon_level", "def pose"))

# konsol rendah di bawah TV (tidak ikut berpusing)
KAYU = mat("kayu", (0.09, 0.045, 0.022), rough=0.4)
box((1.6, 0.36, 0.36), (0, 0.16, 0.22), KAYU, 0.015, None)
box((1.5, 0.3, 0.04), (0, 0.16, 0.02), GLOSS, 0.005, None)
for x in (-0.4, 0.4):
    box((0.004, 0.004, 0.32), (x, -0.022, 0.22), PORT, 0, None)

PAPAN = [o for o in scene.collection.objects
         if o.type in ("CURVE", "MESH") and o.data.materials
         and o.data.materials[0] in (NEON, NEON_S, NEON_RED, PLATE)]
assert len(PAPAN) >= 14
HERO = (0, 0, 1.3)
# (mula, akhir, kamera mula/akhir, sasaran mula/akhir, lensa, f-stop, pusingan darjah)
SHOTS = [
    (1, 96, (0.2, -4.8, 2.1), (0, -7.0, 1.5), (0, 0.95, 2.22), HERO, 68, 2.4, (-35, -16)),
    (97, 228, (-0.9, -5.0, 1.15), (0.2, -4.3, 1.2), (0, 0, ZC), (0, 0, ZC), 62, 2.8, (-16, 14)),
    (229, 348, (-0.4, -4.4, 1.5), (0.2, -3.6, 1.35), (0, 0, ZC), (0, 0, ZC), 68, 2.8, (62, 96)),
    (349, 480, (0, -6.3, 1.2), (0, -5.6, 1.12), (0, 0, ZC), (0, 0, ZC), 70, 3.5, (12, -12)),
    (481, 624, (0, -7.0, 1.4), (0, -7.0, 1.55), HERO, HERO, 70, 2.8, (0, 360)),
    (625, FRAMES, (0, -7.4, 1.0), (0, -7.0, 1.4), HERO, HERO, 70, 2.8, (-30, -12)),
]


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
    lukis(f)
    for o in PAPAN:
        o.hide_render = 97 <= f <= 480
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
r.use_persistent_data = False
r.resolution_x, r.resolution_y, r.resolution_percentage = 720, 1280, args.scale
frames_dir = os.path.join(OUT, args.out if args.out != "cine" else "tv")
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
