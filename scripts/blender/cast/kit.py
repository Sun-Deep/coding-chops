"""Shared Blender helpers for the Days Since Last Incident sets."""
import math
import random

import bpy
from mathutils import Vector

import plush

rgb = plush.rgb


# Helpers --------------------------------------------------------------------


def material(name, color, rough=0.5, metal=0, emit=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = rgb(color)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = rgb(color)
        p.inputs["Emission Strength"].default_value = emit
    return m


def box(name, loc, size, mat, bevel=0.012, rot=None, parent=None):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = bpy.context.object
    o.name, o.location, o.scale = name, loc, size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    if bevel:
        b = o.modifiers.new("edge", "BEVEL")
        b.width, b.segments = min(bevel, min(size) * 0.45), 3
    if rot:
        o.rotation_euler = rot
    if parent:
        o.parent = parent
    return o


def blob(name, loc, size, mat, rot=(0, 0, 0), parent=None, segments=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=segments // 2, radius=1, location=loc)
    o = bpy.context.object
    o.name, o.scale, o.rotation_euler = name, size, rot
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    if parent:
        o.parent = parent
    return o


def cone(name, loc, r1, r2, depth, mat, rot=(0, 0, 0), parent=None, vertices=24):
    bpy.ops.mesh.primitive_cone_add(vertices=vertices, radius1=r1, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    if parent:
        o.parent = parent
    return o


def cylinder(name, loc, r, depth, mat, rot=(0, 0, 0), parent=None, vertices=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=vertices, radius=r, depth=depth, location=loc, rotation=rot)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    if parent:
        o.parent = parent
    return o


def text(name, body, loc, size, mat, font, align="LEFT"):
    c = bpy.data.curves.new(name, "FONT")
    c.body, c.size, c.font, c.align_x = body, size, font, align
    c.materials.append(mat)
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = loc, (math.pi / 2, 0, 0)
    return o


def area(name, loc, at, energy, size, color):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.size, d.color = energy, size, color
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(at) - o.location).to_track_quat("-Z", "Y").to_euler()
    return o


def point(name, loc, energy, color, radius=0.1):
    d = bpy.data.lights.new(name, "POINT")
    d.energy, d.color, d.shadow_soft_size = energy, color, radius
    o = bpy.data.objects.new(name, d)
    bpy.context.collection.objects.link(o)
    o.location = loc
    return o


def gradient(name, stops, lo, hi, axis="Z", strength=1.4):
    """An emissive sky whose colour runs along one axis, in metres."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    em = n.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = strength
    coord = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    rng_ = n.new("ShaderNodeMapRange")
    rng_.inputs["From Min"].default_value = lo
    rng_.inputs["From Max"].default_value = hi
    ramp = n.new("ShaderNodeValToRGB")
    r = ramp.color_ramp
    r.elements[0].position, r.elements[0].color = stops[0][0], rgb(stops[0][1])
    r.elements[1].position, r.elements[1].color = stops[-1][0], rgb(stops[-1][1])
    for pos, col in stops[1:-1]:
        r.elements.new(pos).color = rgb(col)
    l.new(coord.outputs["Object"], sep.inputs[0])
    l.new(sep.outputs[axis], rng_.inputs["Value"])
    l.new(rng_.outputs[0], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], em.inputs["Color"])
    l.new(em.outputs[0], out.inputs["Surface"])
    return m


def leaves(x, y, z, count, spread, rise, seed, mats, size=0.16):
    rng = random.Random(seed)
    for i in range(count):
        a = i * 2.4 + rng.random()
        reach = rng.uniform(0.05, spread)
        blob(
            "leaf",
            (x + reach * math.cos(a), y + 0.4 * reach * math.sin(a), z + rng.uniform(0, rise)),
            (size * rng.uniform(0.8, 1.2), size * 0.22, size * 0.45),
            mats[i % len(mats)],
            (0.3 * math.sin(a), -0.8 * math.cos(a) + 0.2, a * 0.25),
            segments=14,
        )


