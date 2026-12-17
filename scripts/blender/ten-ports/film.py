"""VR90, ten ports: a cutaway building with ten rooms, one per port.

The building is one server at one IP address (203.0.113.10, a documentation
address, on the roof). Its front wall is off, so all ten rooms are seen at
once: left column 22, 25, 53, 80, 443; right column 3000, 3306, 5432, 6379,
27017. Packets come in on the cable at street level, rise up the glass shaft
in the middle and slide into the room whose port they carry. The room lights
up and the thing in it reacts. The camera drifts slowly round the corner.

Every room has a sign band across the top of its opening. The reel draws the
words on it (`src/vertical/90-ten-ports/Reel.tsx`) from `signs.json`, which
this script writes: each band's four corners in frame pixels, per frame.

Usage:
    FRAMES=0,360 /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/ten-ports/film.py
    EXPORT=1 ... writes signs.json and timing.json without rendering.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
os.environ.setdefault("TAA", "32")
os.environ.setdefault("RESOLUTION", "100")
import bpy  # noqa: E402
from bpy_extras.object_utils import world_to_camera_view  # noqa: E402
from mathutils import Vector  # noqa: E402

import bodega  # noqa: E402
from kit import area, box, cylinder, material, point, rgb  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
EP = os.path.join(ROOT, "curriculum/vertical/90-ten-ports")
SRC = os.path.join(ROOT, "src/vertical/90-ten-ports")
OUT = os.environ.get("OUT", os.path.join(ROOT, "out/vr90/film"))
FPS = 30
END = 13.0
FRAMES = int(END * FPS) + 1
PORTS = json.load(open(os.path.join(EP, "runs", "ports.json")))["ports"]
assert [p["port"] for p in PORTS] == [22, 25, 53, 80, 443, 3000, 3306, 5432, 6379, 27017]

ORANGE = "#FF7A33"

# Building, metres. Front plane at y = 0, rooms run back to y = DEPTH.
ROOM_W, DEPTH, PITCH = 1.0, 0.78, 0.52
SLAB = 0.035
SIGN_H = 0.22          # the sign band across the top of each opening
SHAFT = 0.26           # glass shaft between the columns
X_IN = SHAFT / 2       # inner edge of each column
WALL = 0.04
ROOF = 5 * PITCH


def room_box(i):
    """x0, x1, z0 (floor top), z1 (ceiling) for room i."""
    col, row = divmod(i, 5)
    side = -1 if col == 0 else 1
    xa, xb = side * X_IN, side * (X_IN + ROOM_W)
    x0, x1 = min(xa, xb), max(xa, xb)
    z0 = (4 - row) * PITCH + SLAB
    return x0, x1, z0, z0 + PITCH - SLAB, side


# Timing: packet i lands at ARRIVE[i]; it is in the air for TRAVEL seconds.
TRAVEL = 1.35
ARRIVE = [round(1.15 + 0.78 * i, 3) for i in range(10)]


def emissive(name, color, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n = m.node_tree.nodes
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    em = n.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = rgb(color)
    em.inputs["Strength"].default_value = strength
    m.node_tree.links.new(em.outputs[0], out.inputs[0])
    return m, em


scene, cam = bodega.scene_setup()
MONO = bpy.data.fonts.load("/System/Library/Fonts/Menlo.ttc")
scene.world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.012, 0.014, 0.022, 1)
scene.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
scene.render.fps = FPS
scene.render.image_settings.file_format = "JPEG"
scene.render.image_settings.quality = 95
for prop, value in (("use_shadows", True), ("use_gtao", True)):
    if hasattr(scene.eevee, prop):
        setattr(scene.eevee, prop, value)

# Materials --------------------------------------------------------------------
concrete = material("concrete", "#3A3C40", 0.85)
slab_m = material("slab", "#4A4C50", 0.8)
fascia_m = material("fascia", "#0F1012", 0.6)
glass = material("glass", "#9FB8C4", 0.05)
glass.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.18
if hasattr(glass, "surface_render_method"):
    glass.surface_render_method = "BLENDED"
brass = material("brass", "#C9A45A", 0.3, 0.9)
chalk = material("chalk", "#EDEAE2", 0.6)
gray = material("gray", "#8A8C90", 0.6)
wood = material("wood", "#6B4428", 0.5)
dark = material("dark", "#1A1B1E", 0.6)
street = material("street", "#1C1D20", 0.7)
WALLS = ["#5E4B3C", "#4C5A52", "#5A4F63", "#4E5A66", "#3F4A44", "#5C5446", "#4A5560", "#5B4A44", "#4F5B4E", "#56504A"]
FLOORS = ["#3A2A1E", "#2E3430", "#3A2E36", "#2C3036", "#2A302C", "#3A3226", "#2C3238", "#3A2C28", "#2E362E", "#34302A"]


def text(name, body, loc, size, mat, align="CENTER"):
    c = bpy.data.curves.new(name, "FONT")
    c.body, c.size, c.font, c.align_x, c.align_y = body, size, MONO, align, "CENTER"
    c.materials.append(mat)
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, (math.pi / 2, 0, 0)
    return o


# Street, cable, building shell ------------------------------------------------
box("street", (0, 1.0, -0.03), (14, 10, 0.06), street, 0)
box("kerb", (0, -0.45, 0.0), (14, 0.12, 0.03), material("kerb", "#2A2B2E", 0.7), 0.005)
cable_m = material("cable", "#202226", 0.4)
cylinder("cable", (-1.7, DEPTH / 2, 0.035), 0.03, 2.6, cable_m, (0, math.pi / 2, 0))
box("back wall", (0, DEPTH + WALL / 2, ROOF / 2), (2 * (X_IN + ROOM_W) + 2 * WALL, WALL, ROOF), concrete, 0)
for side in (-1, 1):
    box(f"outer wall {side}", (side * (X_IN + ROOM_W + WALL / 2), DEPTH / 2, ROOF / 2), (WALL, DEPTH + 2 * WALL, ROOF), concrete, 0.004)
for k in range(6):
    z = k * PITCH + SLAB / 2
    box(f"slab {k}", (0, DEPTH / 2, z), (2 * (X_IN + ROOM_W) + 2 * WALL, DEPTH + 0.06, SLAB), slab_m, 0.004)
box("parapet", (0, -0.0, ROOF + 0.09), (2 * (X_IN + ROOM_W) + 2 * WALL, 0.05, 0.14), concrete, 0.004)
# The address, lettered along the parapet.
sign_m, _ = emissive("address", "#FFD9A0", 2.4)
text("address", "203.0.113.10", (0, -0.03, ROOF + 0.09), 0.11, sign_m)

# The shaft: glass in front, a dark lined tube behind, a soft glow.
box("shaft back", (0, DEPTH, ROOF / 2), (SHAFT, 0.02, ROOF), dark, 0)
shaft_glow_m, _ = emissive("shaft glow", "#3A6A96", 1.4)
box("shaft glow", (0, DEPTH - 0.02, ROOF / 2), (0.05, 0.004, ROOF), shaft_glow_m, 0)
# Glass in front is drawn as its brass mullions, one per floor, plus two rails.
for side in (-1, 1):
    box(f"shaft rail {side}", (side * (SHAFT / 2 - 0.012), -0.004, ROOF / 2), (0.014, 0.014, ROOF), brass, 0.002)
for k in range(1, 5):
    box(f"shaft mullion {k}", (0, -0.004, k * PITCH + SLAB / 2), (SHAFT - 0.02, 0.012, 0.012), brass, 0.002)
for side in (-1, 1):
    box(f"shaft wall {side}", (side * X_IN, DEPTH / 2, ROOF / 2), (0.012, DEPTH, ROOF), concrete, 0)

# Rooms ---------------------------------------------------------------------------
ROOM_LIGHTS, REACT, SIGN_RIMS, DOORS = [], [], [], []


def prop(i, x0, x1, z0, side):
    """What lives behind each port. Returns (objects, reaction(a))."""
    p = PORTS[i]["port"]
    cx = (x0 + x1) / 2 + side * 0.08
    cy = DEPTH * 0.55
    if p == 22:  # a lock with a key that turns
        plate = box("lock plate", (cx, DEPTH - 0.03, z0 + 0.14), (0.16, 0.02, 0.2), brass, 0.006)
        pivot = bpy.data.objects.new("key pivot", None)
        bpy.context.collection.objects.link(pivot)
        pivot.location = (cx, DEPTH - 0.06, z0 + 0.14)
        cylinder("key bow", (0, -0.02, 0.07), 0.035, 0.012, brass, (math.pi / 2, 0, 0), parent=pivot)
        box("key shaft", (0, 0.0, 0.0), (0.014, 0.05, 0.014), brass, 0.002, parent=pivot)
        return [plate], lambda a: setattr(pivot, "rotation_euler", (0, a * math.pi / 2, 0))
    if p == 25:  # a tray; the letter drops in
        box("tray", (cx, cy, z0 + 0.03), (0.3, 0.22, 0.04), wood, 0.006)
        letter = box("letter", (cx, cy, z0 + 0.25), (0.22, 0.15, 0.006), chalk, 0.002)
        return [letter], lambda a: setattr(letter, "location", (cx, cy, z0 + 0.25 - 0.19 * a))
    if p == 53:  # a directory that opens
        box("lectern", (cx, cy, z0 + 0.06), (0.22, 0.2, 0.12), wood, 0.006)
        box("book back", (cx, cy, z0 + 0.13), (0.2, 0.16, 0.02), material("book", "#D9B44A", 0.6), 0.004)
        hinge = bpy.data.objects.new("cover hinge", None)
        bpy.context.collection.objects.link(hinge)
        hinge.location = (cx - 0.1, cy, z0 + 0.145)
        box("cover", (0.1, 0, 0), (0.2, 0.16, 0.012), material("cover", "#B8902E", 0.6), 0.003, parent=hinge)
        return [], lambda a: setattr(hinge, "rotation_euler", (0, -a * math.radians(170), 0))
    if p in (80, 443):  # a monitor showing a page; 443 gets a padlock on it
        cy = DEPTH * 0.3
        box("desk", (cx, cy, z0 + 0.05), (0.42, 0.26, 0.03), wood, 0.004)
        box("stand", (cx, cy + 0.05, z0 + 0.08), (0.03, 0.03, 0.05), dark, 0)
        box("monitor", (cx, cy + 0.04, z0 + 0.155), (0.28, 0.02, 0.13), material("bezel", "#2A2C30", 0.5), 0.005)
        m, screen = emissive(f"page {p}", "#F2EFE6", 0.0)
        box("page", (cx, cy + 0.028, z0 + 0.155), (0.25, 0.004, 0.11), m, 0)
        objs = []
        if p == 443:
            lock = box("lock", (cx, cy + 0.0, z0 + 0.12), (0.07, 0.03, 0.06), brass, 0.005)
            shackle = cylinder("shackle", (cx, cy + 0.0, z0 + 0.19), 0.025, 0.012, brass, (math.pi / 2, 0, 0))
            objs = [shackle]

            def react(a, shackle=shackle):
                screen.inputs["Strength"].default_value = 1.6 * a
                shackle.location.z = z0 + 0.19 - 0.035 * a
            return objs, react
        return objs, lambda a: setattr(screen.inputs["Strength"], "default_value", 1.6 * a)
    if p == 3000:  # a laptop; the screen comes on
        box("bench", (cx, cy, z0 + 0.05), (0.42, 0.26, 0.03), wood, 0.004)
        box("laptop base", (cx, cy, z0 + 0.072), (0.22, 0.15, 0.012), gray, 0.003)
        box("laptop lid", (cx, cy + 0.075, z0 + 0.15), (0.22, 0.01, 0.15), gray, 0.003)
        m, screen = emissive("laptop screen", "#8EC1FF", 0.0)
        box("laptop screen", (cx, cy + 0.068, z0 + 0.15), (0.2, 0.002, 0.13), m, 0)
        return [], lambda a: setattr(screen.inputs["Default" if False else "Strength"], "default_value", 2.2 * a)
    if p in (3306, 5432):  # filing cabinets; one drawer slides out
        tone = "#5B6B73" if p == 3306 else "#6E6052"
        cab = material(f"cab {p}", tone, 0.4, 0.5)
        drawers = []
        for k in range(3):
            x = cx - 0.17 + k * 0.17
            box("cabinet", (x, cy + 0.08, z0 + 0.13), (0.15, 0.3, 0.26), cab, 0.005)
            d = box("drawer", (x, cy - 0.075, z0 + 0.19), (0.13, 0.02, 0.09), cab, 0.004)
            box("pull", (x, cy - 0.09, z0 + 0.19), (0.04, 0.008, 0.012), brass, 0.002, parent=None)
            drawers.append(d)
        d = drawers[1]
        base = d.location.y
        return [d], lambda a: setattr(d, "location", (d.location.x, base - 0.1 * a, d.location.z))
    if p == 6379:  # a board of sticky notes; a new one appears
        box("board", (cx, DEPTH * 0.45, z0 + 0.1), (0.42, 0.02, 0.18), material("cork", "#9C7A52", 0.9), 0.005)
        box("easel", (cx, DEPTH * 0.45 + 0.03, z0 + 0.02), (0.36, 0.04, 0.04), wood, 0.004)
        tones = ["#F2D35B", "#F2A65B", "#9ED36B", "#6BC2D3", "#F2D35B"]
        for k in range(5):
            box("note", (cx - 0.15 + (k % 3) * 0.15, DEPTH * 0.45 - 0.012, z0 + 0.145 - (k // 3) * 0.075), (0.07, 0.004, 0.06), material(f"note {k}", tones[k], 0.8), 0)
        new = box("new note", (cx + 0.15, DEPTH * 0.45 - 0.014, z0 + 0.07), (0.07, 0.004, 0.06), material("new note", "#F2A65B", 0.8), 0)
        new.scale = (0.001, 1, 0.001)
        return [new], lambda a: setattr(new, "scale", (max(0.001, a), 1, max(0.001, a)))
    if p == 27017:  # open boxes of documents; a page drops in
        for k in range(3):
            box("carton", (cx - 0.2 + k * 0.2, cy, z0 + 0.07), (0.17, 0.2, 0.14), material("carton", "#A8875E", 0.8), 0.005)
            box("papers", (cx - 0.2 + k * 0.2, cy, z0 + 0.13), (0.14, 0.17, 0.02), chalk, 0)
        sheet = box("sheet", (cx, cy, z0 + 0.3), (0.14, 0.17, 0.004), chalk, 0)
        return [sheet], lambda a: setattr(sheet, "location", (cx, cy, z0 + 0.3 - 0.15 * a))
    return [], lambda a: None


SIGN_CORNERS = []
for i, p in enumerate(PORTS):
    x0, x1, z0, z1, side = room_box(i)
    cx = (x0 + x1) / 2
    box(f"room wall {i}", (cx, DEPTH - 0.005, (z0 + z1) / 2), (x1 - x0, 0.01, z1 - z0), material(f"wall {i}", WALLS[i], 0.85), 0)
    box(f"room floor {i}", (cx, DEPTH / 2, z0 + 0.003), (x1 - x0, DEPTH, 0.006), material(f"floor {i}", FLOORS[i], 0.6), 0)
    # The door from the shaft, in the inner wall, with its number above it.
    box(f"door {i}", (side * (X_IN + 0.008), DEPTH * 0.55, z0 + 0.13), (0.008, 0.16, 0.25), wood, 0.002)
    light = point(f"room light {i}", (cx, DEPTH * 0.4, z1 - 0.06), 3, (1.0, 0.82, 0.58), 0.15)
    ROOM_LIGHTS.append(light)
    _, react = prop(i, x0, x1, z0, side)
    REACT.append(react)
    # The sign band: dark, across the top of the opening, with an orange rim
    # that comes on while its packet lands. The words are drawn by the reel.
    sz0 = z1 - SIGN_H
    box(f"sign {i}", (cx, -0.012, (sz0 + z1) / 2), (x1 - x0 - 0.02, 0.02, SIGN_H), fascia_m, 0.004)
    rim_m, rim = emissive(f"sign rim {i}", ORANGE, 0.0)
    box(f"sign rim {i}", (cx, -0.006, (sz0 + z1) / 2), (x1 - x0 - 0.004, 0.012, SIGN_H + 0.016), rim_m, 0.004)
    SIGN_RIMS.append(rim)
    SIGN_CORNERS.append([Vector((x0 + 0.01, -0.023, z1)), Vector((x1 - 0.01, -0.023, z1)), Vector((x1 - 0.01, -0.023, sz0)), Vector((x0 + 0.01, -0.023, sz0))])

# Packets -------------------------------------------------------------------------
PACKETS = []
pk_m, _ = emissive("packet", ORANGE, 6.0)
for i in range(10):
    o = box(f"packet {i}", (0, 0, -5), (0.085, 0.085, 0.085), pk_m, 0.012)
    trail = point(f"packet light {i}", (0, 0, -5), 0, (1.0, 0.55, 0.25), 0.03)
    PACKETS.append((o, trail))

# The city behind: dark towers with a scatter of lit windows.
import random  # noqa: E402

rng = random.Random(90)
tower_m = material("tower", "#14161B", 0.8)
win_on, _ = emissive("window on", "#FFC98A", 1.6)
win_dim, _ = emissive("window dim", "#5A6C88", 0.5)
for k, (x, w, h, y) in enumerate(((-2.6, 1.0, 4.6, 4.5), (-1.3, 0.9, 3.4, 6.0), (1.6, 1.1, 5.2, 5.0), (2.9, 0.9, 3.8, 3.8), (0.2, 1.3, 6.0, 8.0), (-3.6, 1.0, 3.0, 6.5), (3.9, 1.0, 4.4, 7.0))):
    box(f"tower {k}", (x, y, h / 2), (w, 0.6, h), tower_m, 0)
    for r in range(int(h / 0.32)):
        for c in range(int(w / 0.22)):
            roll = rng.random()
            if roll < 0.55:
                box("window", (x - w / 2 + 0.13 + c * 0.22, y - 0.31, 0.25 + r * 0.32), (0.11, 0.01, 0.15), win_on if roll < 0.18 else win_dim, 0)

# Light ----------------------------------------------------------------------------
area("moon", (2.6, -3.0, 4.2), (0, DEPTH / 2, 1.3), 420, 3.0, (0.72, 0.8, 1.0))
area("street glow", (-2.0, -1.5, 0.3), (0, DEPTH / 2, 0.8), 90, 2.0, (1.0, 0.75, 0.5))
point("lamp", (-1.9, -0.6, 2.1), 60, (1.0, 0.8, 0.55), 0.1)
box("lamp post", (-1.9, -0.6, 1.05), (0.04, 0.04, 2.1), dark, 0)


# Motion ---------------------------------------------------------------------------
def ease(t, a, b):
    q = max(0.0, min(1.0, (t - a) / (b - a)))
    return q * q * (3 - 2 * q)


def lerp(a, b, q):
    return a + (b - a) * q


def packet_at(i, t):
    """Where packet i is at time t, or None before it starts or after it lands."""
    start = ARRIVE[i] - TRAVEL
    if t < start or t > ARRIVE[i] + 0.12:
        return None
    x0, x1, z0, z1, side = room_box(i)
    floor_z = z0 + 0.06
    y = DEPTH * 0.5
    q = (t - start) / TRAVEL
    # cable to the shaft foot (0 - 0.22), up the shaft (0.22 - 0.72), into the room
    if q < 0.22:
        k = ease(q, 0, 0.22)
        return Vector((lerp(-1.4, 0, k), y, 0.07))
    if q < 0.72:
        k = ease(q, 0.22, 0.72)
        return Vector((0, y, lerp(0.07, floor_z, k)))
    k = ease(q, 0.72, 1.0)
    return Vector((lerp(0, (x0 + x1) / 2 + side * 0.08, k), y, floor_z))


def cam_pose(t):
    yaw = math.radians(lerp(-11, -4, ease(t, 0, END)))
    pitch = math.radians(-6)
    dist = 5.15 - 0.12 * ease(t, 0, END)
    target = Vector((0.04, DEPTH / 2, 1.23))
    off = Vector((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), -math.sin(pitch))) * dist
    cam.location = target + off
    cam.rotation_euler = (target - cam.location).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = 50
    cam.data.sensor_fit = "HORIZONTAL"
    cam.data.sensor_width = 36
    cam.data.shift_y = 0.0
    cam.data.dof.use_dof = False


def pose(t):
    cam_pose(t)
    for i in range(10):
        a = ease(t, ARRIVE[i] - 0.05, ARRIVE[i] + 0.35)
        ROOM_LIGHTS[i].data.energy = 5 + 30 * a
        REACT[i](ease(t, ARRIVE[i], ARRIVE[i] + 0.45))
        on = ease(t, ARRIVE[i] - 0.25, ARRIVE[i]) * (1 - ease(t, ARRIVE[i] + 0.55, ARRIVE[i] + 0.8))
        SIGN_RIMS[i].inputs["Strength"].default_value = 4.0 * on
        o, light = PACKETS[i]
        at = packet_at(i, t)
        if at is None:
            o.location = (0, 0, -5)
            light.data.energy = 0
        else:
            fade = 1 - ease(t, ARRIVE[i], ARRIVE[i] + 0.12)
            o.location = at
            o.scale = (fade, fade, fade)
            light.location = at
            light.data.energy = 6.0 * fade


def export():
    """Sign corners in frame pixels for every frame, plus the timing."""
    rx, ry = 1080, 1920
    frames = []
    for f in range(FRAMES):
        pose(f / FPS)
        bpy.context.view_layer.update()
        signs = []
        for corners in SIGN_CORNERS:
            pts = []
            for c in corners:
                v = world_to_camera_view(scene, cam, c)
                pts.append([round(v.x * rx, 1), round((1 - v.y) * ry, 1)])
            signs.append(pts)
        frames.append(signs)
    json.dump(frames, open(os.path.join(SRC, "signs.json"), "w"), separators=(",", ":"))
    json.dump({"arrive": ARRIVE, "travel": TRAVEL}, open(os.path.join(SRC, "timing.json"), "w"), indent=1)


def render(frames):
    os.makedirs(OUT, exist_ok=True)
    for f in frames:
        pose(f / FPS)
        scene.render.filepath = os.path.join(OUT, f"f{f:04d}.jpg")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    if os.environ.get("PROBE"):
        for t in (0.0, END):
            cam_pose(t)
            bpy.context.view_layer.update()
            pts = [world_to_camera_view(scene, cam, Vector(v)) for v in ((-1.17, 0, ROOF + 0.16), (1.17, 0, ROOF + 0.16), (-1.17, 0, 0), (1.17, 0, 0), (-1.17, DEPTH, 0), (1.17, DEPTH, ROOF))]
            print("PROBE", t, [(round(v.x * 1080), round((1 - v.y) * 1920)) for v in pts])
    if os.environ.get("EXPORT"):
        export()
    frames = os.environ.get("FRAMES")
    if frames:
        render([int(x) for x in frames.strip(",").split(",")])
