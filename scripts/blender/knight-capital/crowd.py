"""The rest of Knight's floor: other traders at the benches behind Pip and Mochi.

Each is a still copy of the cast's own bodies, posed and baked once at build
time, in another coat colour (a bear in grey or dark brown, a rabbit in tan
or white), standing behind a bench and looking down at its screens. They
are background: out of focus in the close-ups, small in the wide shot. In
the film they shift their weight a little (`sway`), so the floor never
freezes.
"""
import math
import random

import bpy
from mathutils import Vector

from kit import rgb

COATS = {
    "pip": [((0.62, 0.60, 0.58), 0.0), ((0.42, 0.28, 0.20), 0.0), ((0.80, 0.62, 0.42), 0.0), ((0.30, 0.30, 0.32), 0.0)],
    "mochi": [((0.86, 0.74, 0.58), 0.0), ((0.95, 0.95, 0.95), 0.0), ((0.55, 0.52, 0.50), 0.0), ((0.70, 0.60, 0.52), 0.0)],
}


def _coat(base, tint, name):
    """The cast's coat with its colour multiplied by `tint`."""
    m = base.copy()
    m.name = name
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    src = p.inputs["Base Color"].links[0].from_socket
    mul = n.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    mul.inputs[7].default_value = (*tint, 1.0)
    l.new(src, mul.inputs[6])
    l.new(mul.outputs[2], p.inputs["Base Color"])
    if "Sheen Tint" in p.inputs and p.inputs["Sheen Tint"].links:
        l.new(mul.outputs[2], p.inputs["Sheen Tint"])
    return m


def _bead():
    m = bpy.data.materials.new("crowd eye")
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = rgb("#1A1210")
    p.inputs["Roughness"].default_value = 0.08
    return m


def _bake(char):
    """Copies of the posed body and face, in the character root's frame."""
    dg = bpy.context.evaluated_depsgraph_get()
    inv = char["root"].matrix_world.inverted()
    parts = [char["body"]]
    stack = list(char["face"].children)
    while stack:
        o = stack.pop()
        stack.extend(o.children)
        if o.type == "MESH" and not o.hide_render:
            parts.append(o)
    bead = _bead()
    out = []
    for o in parts:
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev)
        me.transform(inv @ o.matrix_world)
        if o is not char["body"]:
            for i, mat in enumerate(me.materials):
                if mat and "eye" in mat.name.lower() and "lid" not in mat.name.lower():
                    me.materials[i] = bead
        copy = bpy.data.objects.new(f"crowd {char['name']} {o.name}", me)
        out.append((copy, o is char["body"]))
    return out


KITS = {}


def build(pip, mochi, spots, seed=12):
    """spots: (x, y) of the benches; a trader stands behind some of them.
    Call with the cast posed and their faces set."""
    rng = random.Random(seed)
    kits = {}
    for char in (pip, mochi):
        baked = _bake(char)
        kits[char["name"]] = []
        for k, (tint, _) in enumerate(COATS[char["name"]]):
            coll = bpy.data.collections.new(f"crowd {char['name']} {k}")
            for obj, is_body in baked:
                o = obj.copy()
                if is_body:
                    o.data = obj.data.copy()
                    sub = o.modifiers.new("smooth", "SUBSURF")
                    sub.levels, sub.render_levels = 0, 1
                    o.data.materials.clear()
                    o.data.materials.append(_coat(char["body"].data.materials[0], tint, f"coat {char['name']} {k}"))
                coll.objects.link(o)
            kits[char["name"]].append(coll)
    global KITS
    KITS = kits
    people = []
    for (x, y) in spots:
        # Keep the bench straight behind the pair empty: their close-ups
        # need a clean background at head height.
        if abs(x - 0.0) < 0.6 and y < 1.0 or abs(x - 0.95) < 0.6 and y < 1.0:
            continue
        if rng.random() > 0.55:
            continue
        who = rng.choice(("pip", "mochi", "pip"))
        coll = rng.choice(kits[who])
        o = bpy.data.objects.new("trader", None)
        o.instance_type = "COLLECTION"
        o.instance_collection = coll
        o.location = Vector((x + rng.uniform(-0.25, 0.25), y + 0.30, 0.0))
        yaw = rng.uniform(-0.35, 0.35)
        s = rng.uniform(0.92, 1.06)
        o.scale = (s, s, s)
        o.rotation_euler = (0, 0, yaw)
        bpy.context.collection.objects.link(o)
        people.append((o, yaw, rng.uniform(0, 6.28), rng.uniform(0.5, 1.2)))
    return people


def sway(people, t, calm=1.0):
    """Weight shifts and glances: a slow turn and lean, different for each."""
    for o, yaw, ph, sp in people:
        o.rotation_euler = (0.03 * math.sin(t * 0.7 * sp + ph) * calm, 0.02 * math.sin(t * 0.5 * sp + ph * 2), yaw + 0.12 * math.sin(t * 0.33 * sp + ph) * calm)
