"""The VR64 cast: soft plush characters built here, with faces made for acting.

Original designs. Each one is a furry body with a separate face: glossy eyes,
lids, brows, cheeks, a sweat drop and a mouth. Nothing deforms, so the fur never
has to be recalculated, and every expression is a transform set per frame.
"""
import math
import random

import bpy
from mathutils import Vector


BODY_FUR = float(__import__("os").environ.get("BODY_FUR", "0.058"))
ARM_FUR = float(__import__("os").environ.get("ARM_FUR", "0.042"))


def rgb(h):
    return tuple(
        v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
        for v in [n / 255 for n in bytes.fromhex(h.lstrip("#"))]
    ) + (1,)


def fabric(name, color, sheen=0.28):
    """Felt: a soft broad highlight and a little colour variation in the pile."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.92
    p.inputs["Sheen Weight"].default_value = sheen
    p.inputs["Sheen Roughness"].default_value = 0.45
    tex = n.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = 90
    tex.inputs["Detail"].default_value = 4
    ramp = n.new("ShaderNodeValToRGB")
    base = rgb(color)
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = tuple(min(1, c * 0.72) for c in base[:3]) + (1,)
    ramp.color_ramp.elements[1].position = 0.7
    ramp.color_ramp.elements[1].color = tuple(min(1, c * 1.14) for c in base[:3]) + (1,)
    l.new(tex.outputs["Fac"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], p.inputs["Base Color"])
    return m


def strand(name, color):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.62
    p.inputs["Sheen Weight"].default_value = 0.3
    info = n.new("ShaderNodeHairInfo")
    ramp = n.new("ShaderNodeValToRGB")
    base = rgb(color)
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = tuple(c * 0.42 for c in base[:3]) + (1,)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = tuple(min(1, c * 1.22 + 0.03) for c in base[:3]) + (1,)
    l.new(info.outputs["Intercept"], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], p.inputs["Base Color"])
    return m


def glossy(name, color, rough=0.08, emit=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = rgb(color)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Specular IOR Level"].default_value = 0.12
    if emit:
        p.inputs["Emission Color"].default_value = rgb(color)
        p.inputs["Emission Strength"].default_value = emit
    return m


def ball(name, loc, size, mat, parent, segments=28):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=segments // 2, radius=1, location=loc)
    o = bpy.context.object
    o.name, o.scale = name, size
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    o.parent = parent
    return o


def fur(obj, length, count, material_slot=2, density_group=None, children=7, clump=0.35, messy=0.012):
    """Fluffy pile: thick soft strands that lean and clump instead of standing straight."""
    mod = obj.modifiers.new("fur", "PARTICLE_SYSTEM")
    s = mod.particle_system.settings
    s.type = "HAIR"
    s.count = count
    s.hair_length = 0.05
    s.emit_from = "FACE"
    s.distribution = "RAND"
    s.use_even_distribution = True
    s.use_advanced_hair = True
    s.normal_factor = length / 4.4  # measured: strands render 4.4 x this
    s.factor_random = length / 14
    s.object_align_factor = (0.0, 0.0, -0.012)
    s.hair_step = 4
    s.display_step = 3
    s.render_step = 4
    s.root_radius = 1.0
    s.tip_radius = 0.12
    s.radius_scale = 0.012
    s.material = material_slot
    s.child_type = "INTERPOLATED"
    s.child_percent = children
    s.rendered_child_count = children
    s.child_length = 0.9
    s.child_length_threshold = 0.2
    s.clump_factor = clump
    s.roughness_1 = messy
    s.roughness_1_size = 0.08
    s.roughness_endpoint = messy * 0.9
    s.use_modifier_stack = False
    if density_group:
        mod.particle_system.vertex_group_density = density_group
    return mod


def capsule(name, radius, length, material, hair):
    """An arm with its real size in the mesh, so its fur is never stretched."""
    rings, segments = 22, 32
    verts, faces = [], []
    half = length / 2
    for j in range(rings + 1):
        q = j / rings
        a = q * math.pi
        z = -half * math.cos(a) * 1.0
        r = radius * math.sin(a) ** 0.55
        for i in range(segments):
            b = i * math.tau / segments
            verts.append((r * math.cos(b), r * math.sin(b), z))
    for j in range(rings):
        for i in range(segments):
            a0 = j * segments + i
            b0 = j * segments + (i + 1) % segments
            faces.append((a0, b0, b0 + segments, a0 + segments))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    mesh.materials.append(material)
    mesh.materials.append(hair)
    for p in mesh.polygons:
        p.use_smooth = True
    return o


def bean(name, width, height, depth, mat, parent, bottom_flare=0.14):
    """A rounded body from a lathed profile, slightly wider at the base."""
    rings, segments = 56, 96
    verts, faces = [], []
    for j in range(rings + 1):
        q = j / rings
        a = q * math.pi
        z = height * (0.5 - 0.5 * math.cos(a))
        r = math.sin(a) ** 0.72
        flare = 1 + bottom_flare * (1 - z / height) - 0.04
        for i in range(segments):
            b = i * math.tau / segments
            verts.append((width * r * flare * math.cos(b), depth * r * flare * math.sin(b), z))
    for j in range(rings):
        for i in range(segments):
            a0 = j * segments + i
            b0 = j * segments + (i + 1) % segments
            faces.append((a0, b0, b0 + segments, a0 + segments))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    mesh.materials.append(mat)
    for p in mesh.polygons:
        p.use_smooth = True
    o.parent = parent
    return o


def surface(person, x, z, out=0.0):
    """A point on the front of the body at this sideways offset and height."""
    q = max(0.0, min(1.0, z / person["h"]))
    a = math.acos(1 - 2 * q)
    r = math.sin(a) ** 0.72
    flare = 1 + person["flare"] * (1 - q) - 0.04
    rx = person["w"] * r * flare
    ry = person["d"] * r * flare
    s = max(-0.98, min(0.98, x / max(rx, 1e-3)))
    return Vector((rx * s, -ry * math.sqrt(1 - s * s) - out, z))


def build(name, location, color, width, height, depth, eye_z, eye_gap, eye_size, flare=0.14, bald_above=None, mouth_gap=2.0, mouth_scale=1.0):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = location
    person = dict(name=name, root=root, h=height, w=width, d=depth, flare=flare, base=Vector(location))
    skin = fabric(name + " felt", color)
    pile = strand(name + " fur", color)
    person["skin"] = skin
    body = bean(name + " body", width, height, depth, skin, root, flare)
    body.data.materials.append(pile)
    person["body"] = body

    # The fur grows from a copy of the body with the face cut out, so the eyes and
    # mouth stay clear and nothing about the pile depends on a weight map.
    face_centre = surface(person, 0, eye_z - 0.055)
    reach = 0.27 * (width / 0.42) + eye_gap * 0.55
    keep = []
    feather = random.Random(name)
    for poly in body.data.polygons:
        c = poly.center
        if (c - face_centre).length < reach * (0.92 + 0.42 * feather.random() ** 1.6):
            continue
        if bald_above is not None and c.z > bald_above:
            continue
        keep.append(tuple(poly.vertices))
    shell_mesh = bpy.data.meshes.new(name + " fur shell")
    shell_mesh.from_pydata([v.co.copy() for v in body.data.vertices], [], keep)
    shell_mesh.update()
    shell_mesh.materials.append(skin)
    shell_mesh.materials.append(pile)
    for p in shell_mesh.polygons:
        p.use_smooth = True
    shell = bpy.data.objects.new(name + " fur shell", shell_mesh)
    bpy.context.collection.objects.link(shell)
    shell.parent = root
    fur(shell, BODY_FUR, 34000)
    fur(body, 0.016, 26000, children=3, clump=0.0, messy=0.004)

    eye_mat = glossy(name + " eye", "#0A0A10", 0.06)
    shine = glossy(name + " shine", "#FFFFFF", 0.2, 6)
    faces = {}
    for side, s in (("L", 1), ("R", -1)):
        centre = surface(person, s * eye_gap, eye_z, 0.012)
        eye_root = bpy.data.objects.new(f"{name} eye {side}", None)
        bpy.context.collection.objects.link(eye_root)
        eye_root.parent = root
        eye_root.location = centre
        eye = ball(f"{name} eyeball {side}", (0, 0, 0), (eye_size, eye_size * 0.55, eye_size * 1.12), eye_mat, eye_root)
        big = ball(f"{name} shine {side}", (-0.30 * eye_size, -0.52 * eye_size, 0.42 * eye_size), (0.28 * eye_size,) * 3, shine, eye_root, 14)
        small = ball(f"{name} shine2 {side}", (0.30 * eye_size, -0.54 * eye_size, -0.32 * eye_size), (0.13 * eye_size,) * 3, shine, eye_root, 10)
        lid = ball(f"{name} lid {side}", (0, -0.02 * eye_size, 1.05 * eye_size), (eye_size * 1.16, eye_size * 0.66, eye_size * 0.86), skin, eye_root)
        brow = ball(f"{name} brow {side}", (0, -0.01, 1.62 * eye_size), (eye_size * 0.74, eye_size * 0.22, eye_size * 0.20), eye_mat, eye_root)
        faces[side] = dict(root=eye_root, ball=eye, big=big, small=small, lid=lid, brow=brow, centre=centre.copy(), size=eye_size, s=s)
    person["eyes"] = faces

    blush = glossy(name + " blush", "#FF8FA3", 0.75)
    for s in (1, -1):
        ball(f"{name} cheek", surface(person, s * (eye_gap + eye_size * 1.0), eye_z - eye_size * 1.5, 0.012), (eye_size * 0.62, eye_size * 0.14, eye_size * 0.38), blush, root, 18)

    # Mouth: a dark opening for speech, and a curve for when it is closed.
    mouth_at = surface(person, 0, eye_z - eye_size * mouth_gap, 0.018)
    person["mouth_scale"] = mouth_scale
    mouth_root = bpy.data.objects.new(name + " mouth", None)
    bpy.context.collection.objects.link(mouth_root)
    mouth_root.parent = root
    mouth_root.location = mouth_at
    inside = glossy(name + " mouth inside", "#4A1420", 0.5)
    tongue = glossy(name + " tongue", "#F06E7C", 0.45)
    person["open"] = ball(name + " open mouth", (0, 0, 0), (0.05, 0.012, 0.05), inside, mouth_root, 24)
    person["tongue"] = ball(name + " tongue", (0, -0.006, -0.018), (0.03, 0.008, 0.016), tongue, mouth_root, 16)

    curve = bpy.data.curves.new(name + " line", "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution = "3D", 0.0075, 3
    curve.use_fill_caps = True
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(2)
    curve.materials.append(eye_mat)
    line = bpy.data.objects.new(name + " mouth line", curve)
    bpy.context.collection.objects.link(line)
    line.parent = mouth_root
    person["line"] = line
    person["mouth_width"] = eye_gap * 0.78

    sweat = glossy(name + " sweat", "#A8E2FF", 0.04)
    person["sweat"] = ball(name + " sweat", surface(person, width * 0.62, eye_z + eye_size * 1.5, 0.02), (0.026, 0.02, 0.04), sweat, root, 16)
    person["sweat_home"] = person["sweat"].location.copy()

    # Stubby arms, fixed in length. An arm reaches by sliding out of the body.
    arms = {}
    thick = width * 0.215
    for side in ("L", "R"):
        arm = capsule(f"{name} arm {side}", thick, width * 1.15, skin, pile)
        fur(arm, ARM_FUR, 7000, children=5, clump=0.3, messy=0.01)
        arms[side] = arm
    person["arms"] = arms
    person["shoulder"] = height * 0.40
    person["arm_len"] = width * 1.15
    return person


def set_arm(person, side, paw):
    """Point an arm from the body's shoulder so its end lands on the paw position."""
    arm = person["arms"][side]
    s = 1 if side == "L" else -1
    root = person["root"]
    shoulder = root.matrix_world @ surface(person, s * person["w"] * 0.70, person["shoulder"], -0.04)
    paw = Vector(paw)
    direction = (paw - shoulder).normalized()
    arm.location = paw - direction * (person["arm_len"] / 2)
    arm.rotation_mode = "QUATERNION"
    arm.rotation_quaternion = direction.to_track_quat("Z", "Y")
    # A long reach stretches the arm, so it never comes away from the body.
    reach = (paw - shoulder).length
    stretch = max(1.0, reach / (person["arm_len"] * 0.86))
    arm.scale = (1.0, 1.0, stretch)
    arm.location = paw - direction * (person["arm_len"] * stretch / 2)


def set_face(person, turn=0.0, lean=0.0, tilt=0.0, squash=0.0, shake=(0, 0, 0), wide=0.0, lid=0.0, look=(0.0, 0.0),
             brow_up=0.0, brow_tilt=0.0, open_=0.0, round_=0.0, smile=0.0, sweat=-1.0, blink=0.0):
    """Every expression in the film goes through these numbers.

    wide 0..1 eyes grow; lid 0..1 upper lid comes down; look moves the eyes on
    the face; brow_tilt positive lifts the inner ends, which reads as fear;
    negative drops them, which reads as anger; smile is -1..1 on the closed
    mouth; sweat is a 0..1 slide down the face, or hidden below zero.
    """
    root = person["root"]
    root.rotation_euler = (lean, tilt, turn)
    root.location = person["base"] + Vector(shake)
    root.scale = (1 + squash * 0.5, 1 + squash * 0.5, 1 - squash)

    for side, eye in person["eyes"].items():
        grow = 1 + 0.26 * wide
        close = max(0.06, 1 - blink)
        size = eye["size"]
        eye["root"].location = eye["centre"] + Vector((look[0] * size, 0, look[1] * size))
        eye["ball"].scale = (size * grow, size * 0.55 * grow, size * 1.12 * grow * close)
        for shine in (eye["big"], eye["small"]):
            shine.hide_render = blink > 0.5
        # The lid sits above the eye and slides down over it.
        eye["lid"].hide_render = lid < 0.04
        eye["lid"].location = (0, -0.03 * size, size * (1.58 + 0.26 * wide) - size * 1.26 * lid)
        rise = size * (1.62 + 0.30 * wide + 0.42 * brow_up) - 0.30 * lid * size
        eye["brow"].location = (0, -0.012, rise)
        eye["brow"].rotation_euler = (0, eye["s"] * brow_tilt * 0.55, 0)

    person["sweat"].hide_render = sweat < 0
    if sweat >= 0:
        person["sweat"].location = person["sweat_home"] + Vector((0, 0, -0.22 * sweat))

    speaking = open_ > 0.06
    width = person["mouth_width"]
    person["open"].hide_render = not speaking
    person["tongue"].hide_render = not speaking
    person["line"].hide_render = speaking
    if speaking:
        wide_mouth = (1.0 - 0.45 * round_) * (0.75 + 0.5 * open_)
        k = person["mouth_scale"]
        person["open"].scale = (width * 0.62 * wide_mouth * k, 0.012, (0.016 + 0.070 * open_) * k)
        person["tongue"].location = (0, -0.008, (-0.010 - 0.042 * open_) * k)
        person["tongue"].scale = (width * 0.36 * wide_mouth * k, 0.008, (0.010 + 0.016 * open_) * k)
    points = person["line"].data.splines[0].bezier_points
    w = width * (0.72 + 0.1 * abs(smile))
    bend = 0.040 * smile
    for point, (x, z) in zip(points, ((-w, bend), (0, -bend), (w, bend))):
        point.co = (x, 0, z)
        point.handle_left_type = "AUTO"
        point.handle_right_type = "AUTO"
