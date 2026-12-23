"""Video 30 saat: peti sejuk LG GC-L257KQKR 635L dengan papan neon "LG Subscribe" berkelip.

python fridge.py [--still N] [--samples N] [--out nama]
"""
import os
import random

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
# guna semula pembantu (argparse, mat, box, lathe, line, text...) daripada skrip washer tower
exec(open(os.path.join(HERE, "washer_tower.py")).read().split("# Ukuran dalam piksel")[0])

# Ukuran dalam piksel foto depan rasmi (700 px); badan 338 px = 913 mm lebar
S = 0.913 / 338
W, D = 0.913, 0.70
F = -D / 2


def X(px):
    return (px - 349) * S


def Z(py):
    return (682 - py) * S


def slab(x0, y0, x1, y1, m, y, depth, bevel=0.006):
    return box(((x1 - x0) * S, depth, (y1 - y0) * S), (X((x0 + x1) / 2), y, Z((y0 + y1) / 2)), m, bevel)


SKIN = mat("matte_black", (0.022, 0.024, 0.028), metal=0.6, rough=0.42)
DEEP = mat("deep", (0.004, 0.004, 0.005), rough=0.5)

slab(181, 24, 517, 668, SKIN, 0.03, D - 0.06)                     # kabinet
for x0, x1 in ((180, 326), (328, 518)):                            # empat panel pintu
    slab(x0, 22, x1, 365, SKIN, F + 0.022, 0.045, 0.009)
    slab(x0, 385, x1, 668, SKIN, F + 0.022, 0.045, 0.009)
slab(181, 365, 517, 385, DEEP, F + 0.04, 0.02)                     # alur pemegang
P = F - 0.001
slab(203, 228, 300, 350, GLOSS, P, 0.004, 0.003)                   # dispenser
slab(210, 243, 293, 346, DEEP, P - 0.002, 0.004, 0.003)
slab(238, 240, 266, 262, CHROME, P - 0.018, 0.035, 0.006)
slab(244, 262, 260, 268, DEEP, P - 0.018, 0.02, 0.002)
slab(238, 272, 265, 322, SKIN, P - 0.008, 0.012, 0.008)
slab(215, 339, 288, 346, CHROME, P - 0.012, 0.025, 0.002)
text("ThinQ", 0.015, (X(215), P - 0.004, Z(235)), PRINT)
disc(0.012, X(486), P - 0.004, Z(41), LOGO)
line([(X(486), P - 0.006, Z(37)), (X(486), P - 0.006, Z(45)), (X(490), P - 0.006, Z(45))], GLOSS, 0.0012, False)
text("LG", 0.032, (X(503), P - 0.002, Z(41)), LOGO)
for x in (-0.41, 0.41):
    for y in (-0.29, 0.29):
        slab(349 + x / S - 7, 668, 349 + x / S + 7, 682, GLOSS, y, 0.05, 0.004)
for i in range(9):                                                 # grill belakang
    box((0.55, 0.008, 0.012), (0, D / 2 + 0.002, 0.12 + i * 0.028), DEEP, 0.003)

# ---- papan neon: garis luar huruf diambil terus daripada logo ----
SIGN_W, SIGN_Y, SIGN_Z = 1.55, 0.95, 2.22
img = bpy.data.images.load(os.path.join(HERE, "logo_lg_subscribe.webp"))
nw, nh = 1000, round(1000 * img.size[1] / img.size[0])
img.scale(nw, nh)
px = np.array(img.pixels[:], dtype=np.float32).reshape(nh, nw, 4)
ink = (px[..., :3].min(axis=2) > 0.75) & (px[..., 3] > 0.5)
ink = np.pad(ink, 1)
# piksel putih di bucu luar (bukan huruf) dibuang
ink[:8] = ink[-8:] = False
ink[:, :40] = ink[:, -40:] = False


def outlines(mask):
    """Gelung sempadan kawasan putih."""
    nxt = {}
    for y, x in zip(*np.nonzero(mask)):
        x, y = int(x), int(y)
        for empty, a, b in ((not mask[y - 1, x], (x, y), (x + 1, y)),
                            (not mask[y, x + 1], (x + 1, y), (x + 1, y + 1)),
                            (not mask[y + 1, x], (x + 1, y + 1), (x, y + 1)),
                            (not mask[y, x - 1], (x, y + 1), (x, y))):
            if empty:
                nxt.setdefault(a, []).append(b)
    loops = []
    while nxt:
        start = p = next(iter(nxt))
        loop = []
        while p in nxt:
            loop.append(p)
            ends = nxt[p]
            q = ends.pop()
            if not ends:
                del nxt[p]
            p = q
        if len(loop) > 30:
            a = np.array(loop, float)
            a = sum(np.roll(a, k, axis=0) for k in range(-3, 4)) / 7  # licinkan anak tangga
            loops.append(a[::3])
    return sorted(loops, key=lambda l: l[:, 0].min())


loops = outlines(ink)
assert 12 <= len(loops) <= 22, f"bentuk logo tak dijangka: {len(loops)} gelung"
NEON = mat("neon_white", (1.0, 0.93, 0.9), emit=1.0)
NEON_S = mat("neon_huruf_s", (1.0, 0.93, 0.9), emit=1.0)
NEON_RED = mat("neon_red", (1.0, 0.035, 0.03), emit=1.0)
PLATE = mat("plate", (0.75, 0.025, 0.02), rough=0.8, emit=0.17)
# kaca tiub dan plat gelap bila padam: warna datang daripada emisi sahaja
for m in (NEON, NEON_S, NEON_RED, PLATE):
    m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.02, 0.004, 0.004, 1)
k = SIGN_W / nw
for i, loop in enumerate(loops):
    o = line([((x - nw / 2) * k, SIGN_Y - 0.02, SIGN_Z + (y - nh / 2) * k) for x, y in loop],
             NEON_S if i == 2 else NEON, 0.0036)
    o.parent = None
H = nh * k
frame = [(x, z + SIGN_Z) for x, z in rounded(SIGN_W, H, 0.07)]
line([(x, SIGN_Y - 0.02, z) for x, z in frame], NEON_RED, 0.008).parent = None
plate = mesh("plate", [(x, SIGN_Y, z) for x, z in frame], [tuple(range(len(frame)))], PLATE, None, False)

# ---- studio ----
def plane(size, loc, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_plane_add(size=size, location=loc, rotation=rot)
    return add(bpy.context.object, m, parent=None)


plane(40, (0, 0, 0), mat("floor", (0.01, 0.008, 0.009), rough=0.14))
plane(30, (0, 2.6, 0), mat("wall", (0.025, 0.012, 0.013), rough=0.9), (math.pi / 2, 0, 0))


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


area((-2.4, -2.6, 2.4), 85, 1.6, 1.6, (1.0, 0.95, 0.9))
area((2.8, -1.8, 1.4), 30, 0.5, 2.0, (0.85, 0.92, 1.0))
area((-1.5, 0.7, 1.2), 55, 0.12, 2.0, (0.7, 0.85, 1.0))
area((1.5, 0.7, 1.2), 28, 0.12, 2.0, (1.0, 0.75, 0.6))
glow = area((0, SIGN_Y - 0.08, SIGN_Z), 14, SIGN_W, H, (1.0, 0.12, 0.08), (0, -2, 1.4))   # cahaya neon ke depan
wash = area((0, SIGN_Y + 0.1, SIGN_Z), 10, SIGN_W, H, (1.0, 0.06, 0.05), (0, 3, SIGN_Z))  # ke dinding

world = bpy.data.worlds.new("w")
scene.world = world
world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.01, 0.012, 1)

cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.dof.use_dof = True

# (mula, akhir, kamera mula/akhir, sasaran mula/akhir, lensa, f-stop, pusingan darjah)
HERO = (0, 0, 1.22)
SHOTS = [
    (1, 96, (-0.6, -4.8, 1.9), (0.2, -4.4, 2.1), (0, 0.95, 2.22), (0, 0.95, 2.22), 62, 1.8, (-20, -20)),
    (97, 216, (0.2, -4.4, 2.2), (0, -5.8, 1.35), (0, 0.95, 2.2), HERO, 65, 2.0, (-35, -12)),
    (217, 312, (-0.9, -2.2, 1.35), (-0.3, -1.9, 1.2), (-0.2, -0.35, 1.1), (-0.22, -0.35, 1.05), 70, 1.6, (8, -6)),
    (313, 408, (0.7, -3.6, 0.3), (-0.4, -3.4, 0.55), (0, 0, 0.95), (0, 0, 1.1), 55, 1.8, (-72, -45)),
    (409, 600, (0, -6.0, 1.2), (0, -6.0, 1.45), HERO, HERO, 70, 2.0, (-25, 335)),
    (601, FRAMES, (0, -6.8, 0.7), (0, -6.0, 1.35), HERO, HERO, 70, 2.0, (-55, -22)),
]


def neon_level(f):
    """Terang papan 0..1: hidup berkelip pada awal, kemudian sesekali berkelip."""
    if f <= 56:
        return 1.0 if any(a <= f <= b for a, b in ((10, 12), (18, 19), (27, 34), (40, 42), (48, 56))) else 0.04
    if f % 110 in (0, 1, 5, 6, 7):
        return 0.12
    return 0.45 if random.Random(f // 2).random() < 0.07 else 1.0


def pose(f):
    a, b, c0, c1, t0, t1, lens, fstop, (r0, r1) = next(s for s in SHOTS if s[0] <= f <= s[1])
    t = (f - a) / (b - a)
    e = t * t * (3 - 2 * t) if a in (97, 409, 601) else t
    cam.location = Vector(c0).lerp(Vector(c1), e)
    target = Vector(t0).lerp(Vector(t1), e)
    aim(cam, target)
    cam.data.lens, cam.data.dof.aperture_fstop = lens, fstop
    cam.data.dof.focus_distance = (target - cam.location).length
    rig.rotation_euler.z = math.radians(r0 + (r1 - r0) * e)
    n = neon_level(f)
    s = n * (0.1 if f > 56 and random.Random(1000 + f // 3).random() < 0.12 else 1.0)  # huruf S rosak sikit
    for m, v in ((NEON, 3.0 * n), (NEON_S, 3.0 * s), (NEON_RED, 2.2 * n), (PLATE, 0.6 * n)):
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = v
    glow.data.energy, wash.data.energy = 14 * n, 10 * n


r = scene.render
r.engine = "CYCLES"
scene.view_settings.view_transform = "Standard"  # merah logo kekal merah
scene.cycles.samples = args.samples
scene.cycles.use_denoising = True
scene.cycles.max_bounces = 5
r.use_persistent_data = True
r.resolution_x, r.resolution_y, r.resolution_percentage = 720, 1280, args.scale
frames_dir = os.path.join(OUT, args.out if args.out != "cine" else "fridge")
os.makedirs(frames_dir, exist_ok=True)

assert [s[0] for s in SHOTS[1:]] == [s[1] + 1 for s in SHOTS[:-1]] and SHOTS[-1][1] == FRAMES
for f in [args.still] if args.still else range(1, FRAMES + 1):
    path = os.path.join(frames_dir, f"f_{f:04d}.png")
    if os.path.exists(path) and not args.still:
        continue  # sambung semula kalau terhenti
    scene.frame_set(f)
    pose(f)
    r.filepath = path
    bpy.ops.render.render(write_still=True)
