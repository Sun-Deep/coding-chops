"""VR93's opening exterior: Wall Street at street level on a summer morning.

The river view from Knight's floor reads as any city, so the film opens on
the street itself: a columned hall in the manner of Federal Hall, a US flag
moving on its roof, office towers on both sides, and the green street sign in
the foreground. Knight's own floor was in Jersey City (SEC paragraph 11); the
street stands for the market the narration names, and the band says so.

Built far off to the side of the other sets, at ORIGIN, facing +y.
"""
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Vector

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
from kit import box, cylinder, material, rgb  # noqa: E402

ORIGIN = Vector((0.0, -170.0, 0.0))
FLAG_W, FLAG_H = 7.0, 3.68
FLAG_NX, FLAG_NY = 40, 20


def _flag_image():
    w, h = 760, 400
    img = np.ones((h, w, 4), dtype=np.float32)
    red = np.array([0.698, 0.133, 0.204, 1.0]) ** 2.2
    white = np.array([1.0, 1.0, 1.0, 1.0])
    blue = np.array([0.235, 0.231, 0.431, 1.0]) ** 2.2
    red[3] = blue[3] = 1.0
    for k in range(13):
        y0, y1 = int(k * h / 13), int((k + 1) * h / 13)
        img[y0:y1, :] = red if k % 2 == 0 else white
    cw, ch = int(w * 0.4), int(h * 7 / 13)
    img[:ch, :cw] = blue
    yy, xx = np.mgrid[0:h, 0:w]
    for row in range(9):
        n = 6 if row % 2 == 0 else 5
        for col in range(n):
            cx = cw * ((col * 2 + (1 if row % 2 == 0 else 2)) / 12)
            cy = ch * ((row + 1) / 10)
            m = (xx - cx) ** 2 + (yy - cy) ** 2 < (h * 0.017) ** 2
            img[m] = white
    img = img[::-1]  # Blender images start at the bottom row
    im = bpy.data.images.new("us flag", w, h, alpha=False)
    im.pixels.foreach_set(img.ravel())
    im.pack()
    return im


def _textured(name, image, rough=0.7):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Roughness"].default_value = rough
    tex = n.new("ShaderNodeTexImage")
    tex.image = image
    l.new(tex.outputs["Color"], p.inputs["Base Color"])
    m.use_backface_culling = False
    return m


def _office(name, base, window, lit, scale):
    """Stone or glass facade with a grid of windows, morning light on some."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.55
    brick = n.new("ShaderNodeTexBrick")
    brick.offset = 0
    brick.inputs["Scale"].default_value = scale
    brick.inputs["Color1"].default_value = (*rgb(window)[:3], 1)
    brick.inputs["Color2"].default_value = (*rgb(lit)[:3], 1)
    brick.inputs["Bias"].default_value = -0.6
    brick.inputs["Mortar"].default_value = (*rgb(base)[:3], 1)
    brick.inputs["Mortar Size"].default_value = 0.16
    brick.inputs["Brick Width"].default_value = 0.42
    brick.inputs["Row Height"].default_value = 0.6
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    add = n.new("ShaderNodeMath")
    comb = n.new("ShaderNodeCombineXYZ")
    l.new(tc.outputs["Object"], sep.inputs[0])
    l.new(sep.outputs["X"], add.inputs[0])
    l.new(sep.outputs["Y"], add.inputs[1])
    l.new(add.outputs[0], comb.inputs["X"])
    l.new(sep.outputs["Z"], comb.inputs["Y"])
    l.new(comb.outputs[0], brick.inputs["Vector"])
    l.new(brick.outputs["Color"], p.inputs["Base Color"])
    # Windows are glossy and set back into the stone; stone is rough and
    # mottled.
    mr = n.new("ShaderNodeMapRange")
    l.new(brick.outputs["Fac"], mr.inputs["Value"])
    mr.inputs["To Min"].default_value, mr.inputs["To Max"].default_value = 0.12, 0.8
    l.new(mr.outputs[0], p.inputs["Roughness"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.8
    bump.inputs["Distance"].default_value = 0.25
    l.new(brick.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], p.inputs["Normal"])
    mot = n.new("ShaderNodeTexNoise")
    mot.inputs["Scale"].default_value = 0.4
    mot.inputs["Detail"].default_value = 6.0
    l.new(tc.outputs["Object"], mot.inputs["Vector"])
    shade = n.new("ShaderNodeMapRange")
    shade.inputs["To Min"].default_value, shade.inputs["To Max"].default_value = 0.8, 1.1
    l.new(mot.outputs["Fac"], shade.inputs["Value"])
    mul = n.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    l.new(brick.outputs["Color"], mul.inputs[6])
    l.new(shade.outputs[0], mul.inputs[7])
    l.new(mul.outputs[2], p.inputs["Base Color"])
    return m


def _stone(name, base, rough=0.8, fluted=False):
    """Weathered limestone: mottled, darker grime near the ground, a little
    bump; on columns, 24 flutes cut around the shaft."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Roughness"].default_value = rough
    tc = n.new("ShaderNodeTexCoord")
    mot = n.new("ShaderNodeTexNoise")
    mot.inputs["Scale"].default_value = 1.6
    mot.inputs["Detail"].default_value = 8.0
    l.new(tc.outputs["Object"], mot.inputs["Vector"])
    ramp = n.new("ShaderNodeValToRGB")
    c = rgb(base)
    ramp.color_ramp.elements[0].color = (*[v * 0.78 for v in c[:3]], 1)
    ramp.color_ramp.elements[1].color = (*[min(1.0, v * 1.08) for v in c[:3]], 1)
    l.new(mot.outputs["Fac"], ramp.inputs["Fac"])
    # Grime: darker toward the ground, in world height.
    geo = n.new("ShaderNodeNewGeometry")
    sep = n.new("ShaderNodeSeparateXYZ")
    l.new(geo.outputs["Position"], sep.inputs[0])
    grime = n.new("ShaderNodeMapRange")
    grime.inputs["From Min"].default_value, grime.inputs["From Max"].default_value = 0.0, 3.0
    grime.inputs["To Min"].default_value, grime.inputs["To Max"].default_value = 0.6, 1.0
    l.new(sep.outputs["Z"], grime.inputs["Value"])
    mul = n.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    l.new(ramp.outputs["Color"], mul.inputs[6])
    l.new(grime.outputs[0], mul.inputs[7])
    l.new(mul.outputs[2], p.inputs["Base Color"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.15
    fine = n.new("ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value = 40.0
    l.new(tc.outputs["Object"], fine.inputs["Vector"])
    if fluted:
        sxyz = n.new("ShaderNodeSeparateXYZ")
        l.new(tc.outputs["Object"], sxyz.inputs[0])
        ang = n.new("ShaderNodeMath")
        ang.operation = "ARCTAN2"
        l.new(sxyz.outputs["Y"], ang.inputs[0])
        l.new(sxyz.outputs["X"], ang.inputs[1])
        k = n.new("ShaderNodeMath")
        k.operation = "MULTIPLY"
        k.inputs[1].default_value = 24.0
        l.new(ang.outputs[0], k.inputs[0])
        sn = n.new("ShaderNodeMath")
        sn.operation = "SINE"
        l.new(k.outputs[0], sn.inputs[0])
        ab = n.new("ShaderNodeMath")
        ab.operation = "ABSOLUTE"
        l.new(sn.outputs[0], ab.inputs[0])
        bump.inputs["Strength"].default_value = 0.9
        bump.inputs["Distance"].default_value = 0.08
        l.new(ab.outputs[0], bump.inputs["Height"])
    else:
        l.new(fine.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def _sky():
    m = bpy.data.materials.new("street sky")
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    o = n.new("ShaderNodeOutputMaterial")
    em = n.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.5
    tc = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    mr = n.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = 0.0, 1.0
    rmp = n.new("ShaderNodeValToRGB")
    r = rmp.color_ramp
    r.elements[0].color, r.elements[1].color = rgb("#F2D9B8"), rgb("#3F78C4")
    r.elements.new(0.35).color = rgb("#A9C6E4")
    l.new(tc.outputs["Generated"], sep.inputs[0])
    l.new(sep.outputs["Z"], mr.inputs["Value"])
    l.new(mr.outputs[0], rmp.inputs["Fac"])
    l.new(rmp.outputs["Color"], em.inputs["Color"])
    l.new(em.outputs[0], o.inputs["Surface"])
    return m


def _prism(name, pts, depth, mat, y):
    """A triangle (x, z points) extruded along y: the pediment."""
    verts = [(x, y, z) for x, z in pts] + [(x, y - depth, z) for x, z in pts]
    faces = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


def build():
    O = ORIGIN
    stone = _stone("hall stone", "#D2C3A6", 0.8)
    stone_dark = _stone("hall shade", "#B7A88C", 0.85)
    fluted = _stone("column stone", "#D6C8AC", 0.75, fluted=True)
    asphalt = _stone("asphalt", "#3A3C40", 0.9)
    walk = _stone("sidewalk", "#9C978E", 0.85)
    bronze = material("bronze", "#3B3226", 0.45, 0.6)
    pole_m = material("sign pole", "#2E3A33", 0.5, 0.4)

    # Ground: Wall Street runs across the frame, sidewalks either side.
    box("street", O + Vector((0, 14, -0.05)), (140, 14, 0.1), asphalt, 0)
    box("ground", O + Vector((0, 0, -0.2)), (600, 600, 0.2), walk, 0)
    box("far walk", O + Vector((0, 4.5, 0.06)), (140, 5, 0.12), walk, 0)
    box("near walk", O + Vector((0, 23.5, 0.06)), (140, 5, 0.12), walk, 0)

    # The hall: steps, eight columns, entablature, pediment.
    hall_y = O.y
    for k in range(6):
        front = 4.6 - 0.45 * k
        h = 0.3 * (k + 1)
        box(f"step {k}", O + Vector((0, (front - 3.0) / 2, h / 2)), (26 - k * 0.6, front + 3.0, h), stone, 0.02)
    floor_z = 1.8
    col_h = 10.0
    for i in range(8):
        x = -9.1 + i * 2.6
        c = cylinder(f"column {i}", O + Vector((x, 0.2, floor_z + col_h / 2)), 0.62, col_h, fluted, vertices=48)
        c.scale = (1, 1, 1)
        box(f"capital {i}", O + Vector((x, 0.2, floor_z + col_h + 0.18)), (1.6, 1.6, 0.36), stone, 0.04)
        box(f"base {i}", O + Vector((x, 0.2, floor_z + 0.15)), (1.5, 1.5, 0.3), stone, 0.04)
    box("hall wall", O + Vector((0, -2.6, floor_z + col_h / 2)), (22, 1, col_h), stone_dark, 0)
    for x in (-4.0, 0.0, 4.0):
        box("door", O + Vector((x, -2.05, floor_z + 2.2)), (1.6, 0.1, 4.4), material("door", "#2A2722", 0.6), 0)
    ent_z = floor_z + col_h + 0.36
    box("architrave", O + Vector((0, -0.6, ent_z + 0.5)), (21.4, 4.4, 1.0), stone, 0.03)
    box("frieze", O + Vector((0, -0.6, ent_z + 1.35)), (21.6, 4.5, 0.7), stone_dark, 0.03)
    box("cornice", O + Vector((0, -0.55, ent_z + 1.85)), (22.4, 4.8, 0.3), stone, 0.03)
    top = ent_z + 2.0
    _prism("pediment", [(-11.0, top), (11.0, top), (0.0, top + 3.4)], 4.2, stone, hall_y + 1.6)
    _prism("pediment shade", [(-10.2, top + 0.2), (10.2, top + 0.2), (0.0, top + 2.9)], 0.2, stone_dark, hall_y + 1.68)
    box("roof", O + Vector((0, -6, top + 0.6)), (22, 12, 1.2), stone_dark, 0)


    # The flag, on a pole on the roof behind the pediment's peak.
    pole_x = 0.0
    pole_y = hall_y - 3.0
    pole_top = top + 3.4 + 9.5
    cylinder("flagpole", Vector((pole_x, pole_y, (top + pole_top) / 2)), 0.07, pole_top - top, material("pole", "#D8D8D8", 0.3, 0.8), vertices=12)
    me = bpy.data.meshes.new("flag")
    verts, faces, uvs = [], [], []
    for j in range(FLAG_NY + 1):
        for i in range(FLAG_NX + 1):
            verts.append((i / FLAG_NX * FLAG_W, 0, -j / FLAG_NY * FLAG_H))
    for j in range(FLAG_NY):
        for i in range(FLAG_NX):
            a = j * (FLAG_NX + 1) + i
            faces.append((a, a + 1, a + FLAG_NX + 2, a + FLAG_NX + 1))
    me.from_pydata(verts, [], faces)
    uv = me.uv_layers.new()
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co
            uv.data[li].uv = (v.x / FLAG_W, 1 + v.z / FLAG_H)
    me.materials.append(_textured("us flag", _flag_image(), 0.8))
    for p in me.polygons:
        p.use_smooth = True
    flag = bpy.data.objects.new("flag", me)
    bpy.context.collection.objects.link(flag)
    flag.location = (pole_x + 0.07, pole_y, pole_top - 0.15)
    # The wind blows the flag toward the camera's left a little.
    flag.rotation_euler = (0, 0, math.radians(200))

    # Office towers on both sides and behind, the canyon of the street.
    lime = _office("limestone tower", "#CBB99B", "#2B3442", "#E7C79A", 0.17)
    granite = _office("granite tower", "#8E8676", "#22303F", "#D9B98C", 0.17)
    glass = _office("glass tower", "#5B6B7D", "#2B3C52", "#9DB7D4", 0.2)
    towers = [
        ((-24, 6, 42), (20, 14, 84), lime),
        ((-21, -16, 34), (14, 16, 120), glass),
        ((24, 6, 38), (20, 14, 76), granite),
        ((22, -18, 46), (14, 14, 140), lime),
        ((-8, -26, 50), (14, 14, 100), granite),
        ((10, -30, 44), (12, 12, 88), glass),
        ((-38, 30, 40), (14, 12, 80), granite),
        ((38, 30, 36), (14, 12, 72), lime),
    ]
    belt = _stone("belt course", "#BFB29A", 0.8)
    for k, (loc, size, mat) in enumerate(towers):
        box(f"office {k}", O + Vector(loc), size, mat, 0)
        # Belt courses and a cornice: stone bands that stand proud of the wall.
        base_z = loc[2] - size[2] / 2
        for z in (6.0, 7.0, 30.0, 54.0, 78.0):
            if z < size[2] - 2:
                box("belt", O + Vector((loc[0], loc[1], base_z + z)), (size[0] + 0.5, size[1] + 0.5, 0.6), belt, 0)
        box("cornice", O + Vector((loc[0], loc[1], base_z + size[2] - 0.4)), (size[0] + 1.2, size[1] + 1.2, 0.8), belt, 0)

    # Sky behind and above everything.
    sky = _sky()
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=400, location=O + Vector((0, 20, 0)))
    dome = bpy.context.object
    dome.name = "street sky"
    dome.data.materials.append(sky)
    dome.hide_render = True
    dome.visible_shadow = False
    dome.visible_diffuse = False
    dome.visible_glossy = False

    # The street sign: green, white letters, on a pole near the camera.
    font = bpy.data.fonts.load("/System/Library/Fonts/Supplemental/Arial Bold.ttf")
    green = material("sign green", "#0B6B3A", 0.45)
    white = material("sign white", "#F4F4F0", 0.4, emit=0.15)
    # The camera looks down -y, so +x is screen left.
    sx, sy = 2.3, 18.6
    cylinder("signpost", O + Vector((sx, sy, 1.9)), 0.06, 3.8, pole_m, vertices=12)
    plate = box("wall st plate", O + Vector((sx - 0.75, sy, 3.55)), (1.5, 0.04, 0.34), green, 0.01)
    t = bpy.data.curves.new("wall st", "FONT")
    t.body, t.size, t.font, t.align_x, t.align_y = "Wall St", 0.25, font, "CENTER", "CENTER"
    t.materials.append(white)
    txt = bpy.data.objects.new("wall st", t)
    bpy.context.collection.objects.link(txt)
    txt.location = O + Vector((sx - 0.75, sy + 0.025, 3.55))
    txt.rotation_euler = (math.pi / 2, 0, math.pi)
    box("nassau plate", O + Vector((sx, sy - 0.62, 3.2)), (0.04, 1.2, 0.3), green, 0.01)
    t2 = bpy.data.curves.new("nassau st", "FONT")
    t2.body, t2.size, t2.font, t2.align_x, t2.align_y = "Nassau St", 0.2, font, "CENTER", "CENTER"
    t2.materials.append(white)
    txt2 = bpy.data.objects.new("nassau st", t2)
    bpy.context.collection.objects.link(txt2)
    txt2.location = O + Vector((sx - 0.025, sy - 0.62, 3.2))
    txt2.rotation_euler = (math.pi / 2, 0, -math.pi / 2)

    # Security bollards along both kerbs (Wall Street has been closed to
    # cars since 2001), lamp posts, a few people on the steps.
    iron = material("bollard iron", "#1E2124", 0.45, 0.6)
    for side_y in (7.2,):
        for k in range(22):
            bx = -21.0 + 2.0 * k
            cylinder("bollard", O + Vector((bx, side_y, 0.58)), 0.16, 0.92, iron, vertices=16)
            cylinder("bollard cap", O + Vector((bx, side_y, 1.06)), 0.18, 0.08, iron, vertices=16)
    lamp_m = material("lamp post", "#26292C", 0.4, 0.6)
    glass_m = material("lamp glass", "#FFF1D6", 0.3, emit=2.5)
    for lx, ly in ((-12.0, 21.6), (12.0, 21.6), (-15.0, 6.4), (15.0, 6.4)):
        cylinder("lamp post", O + Vector((lx, ly, 3.0)), 0.11, 6.0, lamp_m, vertices=12)
        box("lamp arm", O + Vector((lx, ly - 0.6 if ly > 10 else ly + 0.6, 6.0)), (0.08, 1.2, 0.08), lamp_m, 0)
        box("lamp head", O + Vector((lx, ly - 1.15 if ly > 10 else ly + 1.15, 5.85)), (0.5, 0.5, 0.28), glass_m, 0.04)
    import look
    look.haze("street haze", O + Vector((0, 0, 30)), (160, 90, 60), 0.0035, (1.0, 0.93, 0.82), 0.65)

    # Morning sun from the east, low, down the street; off outside this shot.
    s = bpy.data.objects.new("street sun", bpy.data.lights.new("street sun", "SUN"))
    bpy.context.collection.objects.link(s)
    s.data.energy, s.data.color, s.data.angle = 0.0, (1.0, 0.9, 0.76), math.radians(2)
    s.rotation_euler = Vector((-0.55, -0.55, -0.63)).to_track_quat("-Z", "Y").to_euler()
    return dict(flag=flag, sun=s, dome=dome, origin=O, haze=bpy.data.objects["street haze"], sign=Vector(O + Vector((sx - 0.75, sy, 3.55))),
                peak=Vector((0, hall_y, top + 3.4)), flag_top=Vector((pole_x, pole_y, pole_top)))


def set_flag(ST, t):
    """A slow travelling wave along the flag, bigger at the free end."""
    me = ST["flag"].data
    co = []
    for j in range(FLAG_NY + 1):
        for i in range(FLAG_NX + 1):
            u = i / FLAG_NX
            x = u * FLAG_W
            z = -j / FLAG_NY * FLAG_H
            y = (0.10 + 0.30 * u) * u * math.sin(2.6 * x - 5.2 * t + 0.35 * j / FLAG_NY) \
                + 0.05 * u * math.sin(1.7 * x - 3.1 * t + 1.3)
            co += [x * (1 - 0.04 * u * u), y, z - 0.12 * u * u]
    me.vertices.foreach_set("co", co)
    me.update()


def populate(kits, seed=17):
    """People on the hall's steps and the far sidewalk: the cast's coat
    variants at street scale, standing in twos and threes."""
    import random
    rng = random.Random(seed)
    O = ORIGIN
    spots = [(-6.5, 3.6, 0.9), (-5.6, 3.9, 0.9), (4.2, 3.2, 1.2), (5.0, 3.5, 1.2), (9.5, 4.0, 0.6),
             (-11.5, 5.6, 0.12), (-10.8, 5.9, 0.12), (13.0, 5.4, 0.12), (1.5, 2.6, 1.5)]
    people = []
    for x, y, z in spots:
        coll = rng.choice(kits[rng.choice(("pip", "mochi"))])
        o = bpy.data.objects.new("passer", None)
        o.instance_type = "COLLECTION"
        o.instance_collection = coll
        o.location = O + Vector((x, y, z))
        s = rng.uniform(2.6, 3.0)
        o.scale = (s, s, s)
        # Facing the street (the camera looks down -y), some turned to talk.
        yaw = math.pi + rng.uniform(-0.5, 0.5) + (rng.choice((-1.2, 1.2)) if rng.random() < 0.35 else 0.0)
        o.rotation_euler = (0, 0, yaw)
        bpy.context.collection.objects.link(o)
        people.append((o, yaw, rng.uniform(0, 6.28), rng.uniform(0.5, 1.2)))
    return people
