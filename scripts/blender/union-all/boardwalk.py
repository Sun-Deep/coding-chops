"""VR92's set: a seaside boardwalk at the end of the day, where Pip and Mochi
each ran an ice cream cart, built for a cast about 0.5 to 0.8 m tall.

- Pip's cart on the right and Mochi's on the left, each with a striped
  umbrella, a freezer lid and a spike of paper sale slips, five to a cart;
- a crate between them with the money jar on it, and a tray where the slips
  are counted;
- the rail, the sea and a low sun behind, lamp posts coming on, and a
  seagull on the rail post (Pip's excuse).

The slips are the story's rows: build() returns them per cart, in sale order,
so the film can stack them in the tray and blow the two copies over the rail.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "cast"))
from kit import area, blob, box, cone, cylinder, gradient, material, point, rgb  # noqa: E402

PIP_CART = Vector((0.84, 0.40, 0.0))
MOCHI_CART = Vector((-0.98, 0.40, 0.0))
CRATE = Vector((-0.22, 0.30, 0.0))
CRATE_H = 0.30
JAR = CRATE + Vector((-0.11, 0.02, CRATE_H))
TRAY = CRATE + Vector((0.10, -0.02, CRATE_H))
RAIL_Y = 1.25
GULL = Vector((1.02, RAIL_Y, 0.79))

# Sales, in the order they were rung up (runs/union-01.json).
PIP_SALES = [("vanilla", 3), ("chocolate", 3), ("mango", 4), ("strawberry", 3), ("lemon", 3)]
MOCHI_SALES = [("vanilla", 3), ("pistachio", 4), ("chocolate", 3), ("coffee", 4), ("cherry", 3)]
SCOOP = {
    "vanilla": "#F3E6C4", "chocolate": "#5B3A26", "mango": "#F2B33D", "strawberry": "#EE9BA8",
    "lemon": "#F4E27A", "pistachio": "#A9C98A", "coffee": "#A07A5A", "cherry": "#C0394B",
}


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
    return m


def label(name, body, loc, size, mat, font, parent):
    c = bpy.data.curves.new(name, "FONT")
    c.body, c.size, c.font, c.align_x, c.align_y = body, size, font, "CENTER", "CENTER"
    c.materials.append(mat)
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler, o.parent = loc, (math.pi / 2, 0, 0), parent
    return o


def slip(name, flavor, price, mono, parent):
    """One sale: a paper slip with the flavor and the price, about 7 x 9 cm."""
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.parent = parent
    paper = material("slip paper", "#F6F2E8", 0.8)
    ink = material("slip ink", "#1E1F22", 0.8)
    box(f"{name} paper", (0, 0, 0), (0.07, 0.0015, 0.09), paper, 0, parent=root)
    label(f"{name} flavor", flavor.upper(), (0, -0.0012, 0.018), 0.0105, ink, mono, root)
    label(f"{name} price", f"${price}", (0, -0.0012, -0.018), 0.022, ink, mono, root)
    return root


def cart(name, at, body_hex, stripe_hex, canopy, sales, mono, rng, face):
    """An ice cream cart facing the camera; returns its slip roots, newest on top."""
    root = bpy.data.objects.new(f"{name} cart", None)
    bpy.context.collection.objects.link(root)
    root.location = at
    body = material(f"{name} body", body_hex, 0.45)
    stripe = material(f"{name} stripe", stripe_hex, 0.45)
    steel = material(f"{name} steel", "#C9CDD2", 0.25, 0.85)
    dark = material(f"{name} tyre", "#1A1B1E", 0.7)
    box(f"{name} body", (0, 0, 0.29), (0.62, 0.34, 0.34), body, 0.03, parent=root)
    box(f"{name} band", (0, -0.171, 0.25), (0.62, 0.004, 0.07), stripe, 0, parent=root)
    box(f"{name} lid", (0, 0, 0.47), (0.58, 0.30, 0.025), steel, 0.01, parent=root)
    for k, dx in enumerate((-0.14, 0.0, 0.14)):
        cylinder(f"{name} tub {k}", (dx, 0.02, 0.485), 0.055, 0.012, steel, parent=root)
        blob(f"{name} scoop {k}", (dx, 0.02, 0.50), (0.05, 0.05, 0.03),
             material(f"{name} scoop {k}", SCOOP[sales[k][0]], 0.6), parent=root)
    for s in (-1, 1):
        cylinder(f"{name} wheel", (s * 0.22, -0.18, 0.10), 0.10, 0.04, dark, (math.pi / 2, 0, 0), parent=root)
        cylinder(f"{name} hub", (s * 0.22, -0.203, 0.10), 0.035, 0.01, steel, (math.pi / 2, 0, 0), parent=root)
    box(f"{name} handle", (0.36, 0, 0.42), (0.03, 0.30, 0.02), steel, 0.008, parent=root)
    # The umbrella: a pole and a canopy of twelve wedges in two alternating colours.
    cylinder(f"{name} pole", (-0.22, 0.10, 0.85), 0.012, 0.78, steel, parent=root)
    mats = [material(f"{name} canopy {k}", canopy[k], 0.6) for k in (0, 1)]
    for k in range(12):
        a0, a1 = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
        verts = [(0, 0, 0.12), (0.48 * math.cos(a0), 0.48 * math.sin(a0), 0), (0.48 * math.cos(a1), 0.48 * math.sin(a1), 0)]
        me = bpy.data.meshes.new(f"{name} wedge")
        me.from_pydata(verts, [], [(0, 1, 2)])
        me.materials.append(mats[k % 2])
        o = bpy.data.objects.new(f"{name} wedge {k}", me)
        bpy.context.collection.objects.link(o)
        o.parent, o.location = root, (-0.22, 0.10, 1.16)
    # The spike of sale slips, on the cart's front corner.
    cylinder(f"{name} spike base", (0.20, -0.10, 0.49), 0.03, 0.012, steel, parent=root)
    cylinder(f"{name} spike", (0.20, -0.10, 0.56), 0.003, 0.13, steel, parent=root)
    slips = []
    for k, (flavor, price) in enumerate(sales):
        s = slip(f"{name} slip {k}", flavor, price, mono, root)
        s.location = (0.20, -0.10, 0.50 + 0.012 * k)
        s.rotation_euler = (math.radians(88), 0, math.radians(rng.uniform(-12, 12)))
        slips.append(s)
    # The name on the cart's front, in the cart's own stripe colour on white.
    plate = material(f"{name} plate", "#FBFAF7", 0.6)
    box(f"{name} plate", (-0.08, -0.172, 0.36), (0.26, 0.004, 0.07), plate, 0.004, parent=root)
    label(f"{name} name", face, (-0.08, -0.176, 0.358), 0.045, stripe, mono, root)
    return root, slips


def gull(at):
    root = bpy.data.objects.new("gull", None)
    bpy.context.collection.objects.link(root)
    root.location = at
    white = material("gull white", "#F2F1EC", 0.6)
    grey = material("gull grey", "#8C939B", 0.6)
    yellow = material("gull beak", "#E8B13A", 0.5)
    blob("gull body", (0, 0, 0.07), (0.10, 0.05, 0.05), white, parent=root)
    blob("gull head", (-0.08, 0, 0.13), (0.035, 0.032, 0.035), white, parent=root)
    cone("gull beak", (-0.125, 0, 0.128), 0.009, 0.0, 0.04, yellow, (0, -math.pi / 2, 0), parent=root)
    for s in (-1, 1):
        blob("gull wing", (0.02, s * 0.045, 0.085), (0.09, 0.012, 0.03), grey, parent=root)
        blob("gull eye", (-0.10, s * 0.024, 0.14), (0.006, 0.004, 0.006), material("gull eye", "#121214", 0.2), parent=root)
        cylinder("gull leg", (0.0, s * 0.015, 0.012), 0.004, 0.03, yellow, parent=root)
    blob("gull tail", (0.11, 0, 0.075), (0.04, 0.03, 0.012), grey, parent=root)
    root.rotation_euler = (0, 0, math.radians(-35))
    wings = [o for o in root.children if o.name.startswith("gull wing")]
    head = [o for o in root.children if o.name.startswith(("gull head", "gull beak", "gull eye"))]
    return dict(root=root, wings=wings, head=head)


def build():
    rng = random.Random(92)
    mono = bpy.data.fonts.load("/System/Library/Fonts/Menlo.ttc")
    # Boardwalk planks running left to right, with gaps.
    woods = [material(f"plank {k}", c, 0.7) for k, c in enumerate(("#7A5638", "#6E4C31", "#85603F", "#5F4129"))]
    y = -3.0
    while y < RAIL_Y + 0.1:
        box("plank", (0.0, y + 0.07, -0.02), (9.0, 0.135, 0.04), woods[rng.randrange(4)], 0.004)
        y += 0.145
    box("under gap", (0, 0, -0.06), (9, 8, 0.02), material("gap", "#2A1F18", 0.9), 0)
    # The rail, posts, and the sea behind it.
    rail = material("rail", "#E9E2D3", 0.55)
    for x in [i * 0.9 - 3.6 for i in range(10)]:
        box("rail post", (x, RAIL_Y, 0.38), (0.06, 0.06, 0.76), rail, 0.006)
    box("rail top", (0, RAIL_Y, 0.77), (9, 0.08, 0.04), rail, 0.006)
    box("rail mid", (0, RAIL_Y, 0.40), (9, 0.04, 0.03), rail, 0.004)
    # The sea, darker close in and taking the sunset's colour toward the
    # horizon. A plane built in world units, so the gradient runs in metres.
    sea = gradient("sea", [(0.0, "#2C5873"), (0.45, "#5E7C93"), (0.8, "#C98E86"), (1.0, "#EFB48C")], RAIL_Y, RAIL_Y + 30, "Y", 0.9)
    me = bpy.data.meshes.new("sea")
    me.from_pydata([(-60, RAIL_Y, -0.9), (60, RAIL_Y, -0.9), (60, RAIL_Y + 30, -0.9), (-60, RAIL_Y + 30, -0.9)], [], [(0, 1, 2, 3)])
    me.materials.append(sea)
    bpy.context.collection.objects.link(bpy.data.objects.new("sea", me))
    sky = gradient("sunset", [(0.0, "#FFC98A"), (0.12, "#F59A6B"), (0.35, "#C9707A"), (0.7, "#5A4F8A"), (1.0, "#2B2E5A")], -1.0, 16.0, "Z", 1.5)
    box("sky", (0, RAIL_Y + 30, 7.0), (120, 0.1, 18), sky, 0)
    # The sun half under the horizon, off to the left, behind Mochi's umbrella.
    sun = emissive("sun", "#FFE6B8", 4.0)
    cylinder("sun", (-9.0, RAIL_Y + 29.8, -0.9), 1.6, 0.05, sun, (math.pi / 2, 0, 0), vertices=64)
    # Lamp posts along the rail, bulbs just on.
    iron = material("lamp iron", "#2A2D31", 0.4, 0.5)
    bulb = emissive("lamp bulb", "#FFD39A", 9.0)
    for x in (-2.6, 2.4):
        cylinder("lamp post", (x, RAIL_Y - 0.05, 0.9), 0.03, 1.8, iron)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.08, location=(x, RAIL_Y - 0.05, 1.86))
        bpy.context.object.data.materials.append(bulb)
        point("lamp", (x, RAIL_Y - 0.15, 1.8), 40, (1.0, 0.8, 0.55), 0.1)
    # String lights between the lamps.
    for k in range(34):
        x = -2.6 + k * (5.0 / 33)
        z = 1.80 - 0.35 * math.sin(math.pi * k / 33)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.016, location=(x, RAIL_Y - 0.05, z))
        bpy.context.object.data.materials.append(bulb)

    # The two carts. Contrast with the cast: Pip is ginger, so his cart is mint;
    # Mochi is silver, so hers is butter yellow.
    pip_cart, pip_slips = cart("pip", PIP_CART, "#CFE8DC", "#2E8C74", ("#FBFAF7", "#3BA387"), PIP_SALES, mono, rng, "PIP'S")
    mochi_cart, mochi_slips = cart("mochi", MOCHI_CART, "#F6E3A6", "#B2533E", ("#FBFAF7", "#D9694E"), MOCHI_SALES, mono, rng, "MOCHI'S")

    # The crate, the money jar and the counting tray.
    crate = material("crate", "#B88A5A", 0.75)
    for k in range(3):
        box("crate slat", CRATE + Vector((0, -0.14, 0.05 + k * 0.1)), (0.46, 0.012, 0.08), crate, 0.004)
        box("crate slat", CRATE + Vector((0, 0.14, 0.05 + k * 0.1)), (0.46, 0.012, 0.08), crate, 0.004)
    box("crate top", CRATE + Vector((0, 0, CRATE_H - 0.01)), (0.48, 0.30, 0.02), crate, 0.004)
    glass = bpy.data.materials.new("jar glass")
    glass.use_nodes = True
    bsdf = glass.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = rgb("#DDEBEA")
    bsdf.inputs["Roughness"].default_value = 0.05
    bsdf.inputs["Transmission Weight"].default_value = 1.0
    bsdf.inputs["Alpha"].default_value = 0.35
    glass.surface_render_method = "BLENDED"
    cylinder("jar", JAR + Vector((0, 0, 0.075)), 0.06, 0.15, glass)
    cylinder("jar lid", JAR + Vector((0, 0, 0.155)), 0.05, 0.012, material("jar lid", "#C9CDD2", 0.3, 0.8))
    bill = material("bill", "#8DB48A", 0.7)
    coin = material("coin", "#D8B25A", 0.3, 0.9)
    for k in range(9):
        b = box("bill", JAR + Vector((rng.uniform(-0.025, 0.025), rng.uniform(-0.025, 0.025), 0.015 + k * 0.012)),
                (0.07, 0.035, 0.002), bill, 0)
        b.rotation_euler = (rng.uniform(-0.6, 0.6), rng.uniform(-0.6, 0.6), rng.uniform(0, math.pi))
    for k in range(6):
        cylinder("coin", JAR + Vector((rng.uniform(-0.03, 0.03), rng.uniform(-0.03, 0.03), 0.01 + k * 0.004)), 0.011, 0.003, coin)
    box("tray", TRAY + Vector((0, 0, 0.008)), (0.16, 0.12, 0.016), material("tray", "#3A3D42", 0.4), 0.004)
    # The slips leave their spikes during the film, so they are freed from the
    # carts here and keep their place in the world.
    bpy.context.view_layer.update()
    for sl in pip_slips + mochi_slips:
        mw = sl.matrix_world.copy()
        sl.parent = None
        sl.matrix_world = mw

    gull_root = gull(GULL)

    # Light: a low warm sun from behind left, a cool sky fill from the front.
    sun_lamp = bpy.data.objects.new("sun lamp", bpy.data.lights.new("sun lamp", "SUN"))
    bpy.context.collection.objects.link(sun_lamp)
    sun_lamp.data.energy = 3.2
    sun_lamp.data.color = (1.0, 0.72, 0.48)
    sun_lamp.data.angle = math.radians(3)
    sun_lamp.rotation_euler = (math.radians(74), 0, math.radians(200))
    area("sky fill", (0.0, -4.0, 2.2), (0.0, 0.3, 0.4), 260, 4.0, (0.72, 0.80, 1.0))
    area("cart key", (0.0, -1.6, 2.4), (0.0, 0.4, 0.3), 140, 2.0, (1.0, 0.88, 0.74))
    return dict(pip_slips=pip_slips, mochi_slips=mochi_slips, gull=gull_root, pip_cart=pip_cart, mochi_cart=mochi_cart)
