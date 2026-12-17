"""The toy cast, from 14 Dec 2026: two small upright characters with a soft
vinyl-toy finish, built to be rigged by Mixamo's auto-rigger and animated
with its motion library.

- Pip, the eager one: a warm orange bear cub, cream belly and muzzle.
- Mochi, the dry one: a taller cool-teal bunny, mint belly, long ears.

Each body is one watertight mesh made from blended ellipsoids (a metaball
surface), so it has no seams and rigs cleanly. Colour regions are painted
into a colour attribute from the rest positions, so they ride along when the
mesh is skinned. Eyes, nose, mouth and blush are separate small objects that
get parented to the head bone after rigging.

`pose` "A" is the friendly rest pose for stills; "T" is the pose Mixamo wants.
"""
import math

import bpy
from mathutils import Euler, Vector

THRESHOLD = 0.6
SURFACE_K = math.sqrt(1 - math.sqrt(THRESHOLD / 2))


def rgb(h):
    h = h.lstrip("#")
    c = [int(h[i : i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c) + (1.0,)


def _metamesh(name, parts, resolution):
    mb = bpy.data.metaballs.new(name)
    mb.resolution = mb.render_resolution = resolution
    mb.threshold = THRESHOLD
    obj = bpy.data.objects.new(name + " balls", mb)
    bpy.context.collection.objects.link(obj)
    for centre, radii, *rest in parts:
        rot = rest[0] if rest else (0, 0, 0)
        big = max(radii)
        el = mb.elements.new()
        el.type = "ELLIPSOID"
        el.co = centre
        el.radius = big / SURFACE_K
        el.size_x, el.size_y, el.size_z = (r / big for r in radii)
        el.rotation = Euler(rot).to_quaternion()
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    mesh.name = name
    bpy.data.objects.remove(obj)
    bpy.data.metaballs.remove(mb)
    for p in mesh.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    return o


def _limb(a, b, r0, r1, n=5):
    """A tapered limb as a row of overlapping ellipsoids from a to b."""
    a, b = Vector(a), Vector(b)
    out = []
    for i in range(n):
        k = i / (n - 1)
        r = r0 + (r1 - r0) * k
        out.append((tuple(a.lerp(b, k)), (r, r, r)))
    return out


def vinyl(name):
    """Soft vinyl: colour from the 'paint' attribute, a gentle coat, a little subsurface."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    attr = n.new("ShaderNodeAttribute")
    attr.attribute_name = "paint"
    l.new(attr.outputs["Color"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.40
    for key, val in (("Coat Weight", 0.35), ("Coat Roughness", 0.22), ("Subsurface Weight", 0.12), ("Sheen Weight", 0.2), ("Sheen Roughness", 0.4)):
        if key in p.inputs:
            p.inputs[key].default_value = val
    if "Subsurface Radius" in p.inputs:
        p.inputs["Subsurface Radius"].default_value = (0.02, 0.012, 0.008)
    return m


def velvet(name):
    """A short, dense coat in the shader: matte, a soft sheen at grazing angles,
    fine fibre bumps that run downward, and a little colour variation. No gloss."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    attr = n.new("ShaderNodeAttribute")
    attr.attribute_name = "paint"
    coord = n.new("ShaderNodeTexCoord")
    stretch = n.new("ShaderNodeMapping")
    stretch.inputs["Scale"].default_value = (1.0, 1.0, 0.18)
    l.new(coord.outputs["Object"], stretch.inputs["Vector"])
    fibre = n.new("ShaderNodeTexNoise")
    fibre.inputs["Scale"].default_value = 900.0
    fibre.inputs["Detail"].default_value = 3.0
    l.new(stretch.outputs["Vector"], fibre.inputs["Vector"])
    patch = n.new("ShaderNodeTexNoise")
    patch.inputs["Scale"].default_value = 18.0
    l.new(coord.outputs["Object"], patch.inputs["Vector"])
    vary = n.new("ShaderNodeMapRange")
    vary.inputs["To Min"].default_value, vary.inputs["To Max"].default_value = 0.86, 1.06
    l.new(patch.outputs["Fac"], vary.inputs["Value"])
    tone = n.new("ShaderNodeMix")
    tone.data_type = "RGBA"
    tone.blend_type = "MULTIPLY"
    tone.inputs["Factor"].default_value = 1.0
    gray = n.new("ShaderNodeCombineColor")
    for i in range(3):
        l.new(vary.outputs[0], gray.inputs[i])
    l.new(attr.outputs["Color"], tone.inputs["A"])
    l.new(gray.outputs[0], tone.inputs["B"])
    l.new(tone.outputs["Result"], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = 0.95
    p.inputs["Specular IOR Level"].default_value = 0.2
    for key, val in (("Sheen Weight", 0.85), ("Sheen Roughness", 0.35), ("Coat Weight", 0.0), ("Subsurface Weight", 0.05)):
        if key in p.inputs:
            p.inputs[key].default_value = val
    if "Sheen Tint" in p.inputs:
        l.new(tone.outputs["Result"], p.inputs["Sheen Tint"])
    bump = n.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.35
    bump.inputs["Distance"].default_value = 0.002
    l.new(fibre.outputs["Fac"], bump.inputs["Height"])
    l.new(bump.outputs["Normal"], p.inputs["Normal"])
    return m


def coat_solid(name, color):
    """The same coat as `velvet`, for small parts without a paint attribute."""
    m = velvet(name)
    n, l = m.node_tree.nodes, m.node_tree.links
    attr = next(x for x in n if x.type == "ATTRIBUTE")
    rgbn = n.new("ShaderNodeRGB")
    rgbn.outputs[0].default_value = rgb(color)
    for link in list(attr.outputs["Color"].links):
        l.new(rgbn.outputs[0], link.to_socket)
    n.remove(attr)
    return m


def glossy(name, color, rough=0.08, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = rgb(color)
    p.inputs["Roughness"].default_value = rough
    if emit:
        p.inputs["Emission Color"].default_value = rgb(color)
        p.inputs["Emission Strength"].default_value = emit
    return m


def _sm(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def _mix(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def _paint(obj, fn):
    mesh = obj.data
    attr = mesh.color_attributes.new("paint", "FLOAT_COLOR", "POINT")
    for v in mesh.vertices:
        attr.data[v.index].color = fn(v.co)


def _ball(name, loc, radii, mat, parent=None, seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = radii
    o.data.materials.append(mat)
    for p in o.data.polygons:
        p.use_smooth = True
    if parent:
        o.parent = parent
    return o


def _face(name, root, eye_c, eye_gap, eye_r, iris_color, nose_at, mouth_at, mouth_w, blush_at, show_blush=False, coat="#C07A45", nose_color="#2A1A16", nose_size=(0.018, 0.012, 0.013)):
    """Big glossy eyes with two highlights, a nose, a smile, two blush spots."""
    white = glossy(name + " eye white", "#E9E2D6", 0.12)
    iris = glossy(name + " iris", iris_color, 0.1)
    pupil = glossy(name + " pupil", "#0A0A0F", 0.05)
    shine = glossy(name + " shine", "#FFFFFF", 0.2, 6.0)
    face = {"eyes": {}}
    for side, s in (("L", 1), ("R", -1)):
        c = Vector(eye_c) + Vector((s * eye_gap, 0.009, 0))
        eye = bpy.data.objects.new(f"{name} eye {side}", None)
        bpy.context.collection.objects.link(eye)
        eye.parent = root
        eye.location = c
        _ball(f"{name} white {side}", (0, 0, 0), (eye_r, eye_r * 0.55, eye_r * 1.08), white, eye)
        _ball(f"{name} iris {side}", (0, -eye_r * 0.44, -eye_r * 0.02), (eye_r * 0.92, eye_r * 0.18, eye_r * 0.98), iris, eye)
        _ball(f"{name} pupil {side}", (0, -eye_r * 0.56, -eye_r * 0.02), (eye_r * 0.58, eye_r * 0.1, eye_r * 0.64), pupil, eye)
        _ball(f"{name} shine {side}", (s * -eye_r * 0.22, -eye_r * 0.64, eye_r * 0.30), (eye_r * 0.22,) * 3, shine, eye, 16)
        _ball(f"{name} shine2 {side}", (s * eye_r * 0.25, -eye_r * 0.63, -eye_r * 0.30), (eye_r * 0.10,) * 3, shine, eye, 12)
        # A furred rim and a heavy upper lid set the eye into the head.
        rim_mat = coat_solid(f"{name} lid {side}", coat)
        bpy.ops.mesh.primitive_torus_add(major_radius=eye_r * 1.0, minor_radius=eye_r * 0.12, major_segments=40, minor_segments=12,
                                         location=(0, -eye_r * 0.30, 0), rotation=(math.pi / 2, 0, 0))
        rim = bpy.context.object
        rim.name = f"{name} eye rim {side}"
        rim.data.materials.append(rim_mat)
        for poly in rim.data.polygons:
            poly.use_smooth = True
        rim.parent = eye
        face["eyes"][side] = eye
    nose_mat = glossy(name + " nose", nose_color, 0.28)
    face["nose"] = _ball(name + " nose", nose_at, nose_size, nose_mat, root, 32)
    dark = glossy(name + " nostril", "#0B0807", 0.5)
    for s in (1, -1):
        _ball(f"{name} nostril", (nose_at[0] + s * nose_size[0] * 0.42, nose_at[1] - nose_size[1] * 0.75, nose_at[2] - nose_size[2] * 0.15),
              (nose_size[0] * 0.24, nose_size[1] * 0.25, nose_size[2] * 0.30), dark, root, 12)
    # A smile: a thin dark curve.
    curve = bpy.data.curves.new(name + " mouth", "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution = "3D", 0.0042, 3
    sp = curve.splines.new("BEZIER")
    sp.bezier_points.add(2)
    m = Vector(mouth_at)
    for pt, (dx, dz) in zip(sp.bezier_points, ((-mouth_w, 0.006), (0, -0.008), (mouth_w, 0.006))):
        pt.co = m + Vector((dx, 0, dz))
        pt.handle_left_type = pt.handle_right_type = "AUTO"
    curve.materials.append(glossy(name + " mouth", "#3A1A1E", 0.4))
    mouth = bpy.data.objects.new(name + " mouth", curve)
    bpy.context.collection.objects.link(mouth)
    mouth.parent = root
    face["mouth"] = mouth
    # The open mouth for speech: a flat dark opening set into the muzzle, only
    # its front face showing, with a little pink low inside it. It replaces the
    # smile line while the character talks (`rigged.speak`).
    inside = glossy(name + " mouth inside", "#2A0E12", 0.6)
    tongue = glossy(name + " tongue", "#B85A66", 0.6)
    om = _ball(name + " open mouth", (mouth_at[0], mouth_at[1] + 0.0015, mouth_at[2] - 0.002), (mouth_w * 0.8, 0.0035, 0.002), inside, root, 32)
    _ball(name + " tongue", (0, -0.15, -0.45), (0.62, 0.9, 0.42), tongue, om, 20)
    face["open"] = om
    face["mouth_w"] = mouth_w
    blush = glossy(name + " blush", "#FF8FA0", 0.7)
    for s in () if not show_blush else (1, -1):
        b = Vector(blush_at) + Vector((s * abs(blush_at[0]), 0, 0)) - Vector((blush_at[0], 0, 0))
        _ball(f"{name} blush", (s * abs(blush_at[0]), blush_at[1], blush_at[2]), (0.028, 0.008, 0.016), blush, root, 20)
    return face


def pip(location=(0, 0, 0), pose="A", resolution=0.006):
    """The bear cub, 0.60 m tall."""
    root = bpy.data.objects.new("Pip", None)
    bpy.context.collection.objects.link(root)
    arm_end = {"A": (0.215, -0.01, 0.17), "T": (0.30, 0.0, 0.29), "R": (0.24, 0.0, 0.17)}[pose]
    parts = [
        ((0, 0, 0.455), (0.172, 0.150, 0.158)),           # head
        ((0, -0.135, 0.405), (0.066, 0.042, 0.048)),       # muzzle
        ((0.066, -0.110, 0.519), (0.048, 0.026, 0.019)),   # brow ridges, part of the head
        ((-0.066, -0.110, 0.519), (0.048, 0.026, 0.019)),
        ((0.122, 0.0, 0.585), (0.052, 0.032, 0.050)),      # ears
        ((-0.122, 0.0, 0.585), (0.052, 0.032, 0.050)),
        ((0, 0, 0.215), (0.118, 0.102, 0.128)),            # body
        ((0, -0.03, 0.17), (0.10, 0.09, 0.09)),            # tummy
        ((0, 0.10, 0.13), (0.035, 0.03, 0.032)),           # tail
    ]
    for s in (1, -1):
        parts += _limb((s * 0.10, 0, 0.275), (s * arm_end[0], arm_end[1], arm_end[2]), 0.038, 0.034)
        parts.append(((s * arm_end[0], arm_end[1] - 0.005, arm_end[2] - (0.01 if pose == "A" else 0)), (0.042, 0.038, 0.040)))
        parts += _limb((s * 0.058, 0, 0.12), (s * 0.064, 0, 0.04), 0.045, 0.042, 4)
        parts.append(((s * 0.066, -0.022, 0.03), (0.050, 0.068, 0.032)))
    body = _metamesh("Pip body", parts, resolution)
    body.parent = root

    orange, cream, inner, pad = rgb("#A8622E"), rgb("#E9D3B6"), rgb("#7A4426"), rgb("#4A2C1C")

    def region(co):
        c = orange
        # Muzzle: soft cream patch on the snout.
        k = (1 - _sm(0.060, 0.074, (co - Vector((0, -0.135, 0.405))).length)) * _sm(-0.07, -0.10, co.y)
        c = _mix(c, cream, k)
        # Belly: a soft oval on the front of the body.
        d = math.hypot(co.x / 0.085, (co.z - 0.20) / 0.105)
        c = _mix(c, cream, (1 - _sm(0.85, 1.0, d)) * _sm(-0.04, -0.08, co.y))
        # Inner ears.
        for s in (1, -1):
            e = math.hypot((co.x - s * 0.122) / 0.032, (co.z - 0.59) / 0.032)
            c = _mix(c, inner, (1 - _sm(0.8, 1.0, e)) * _sm(-0.005, -0.02, co.y))
        # Foot pads.
        c = _mix(c, pad, _sm(0.045, 0.03, co.z) * _sm(-0.06, -0.085, co.y))
        return c

    _paint(body, region)
    body.data.materials.append(velvet("Pip coat"))
    face = _face("Pip", root, (0, -0.128, 0.482), 0.066, 0.040, "#4A2A12", (0, -0.176, 0.424), (0, -0.172, 0.392), 0.020, (0.115, -0.128, 0.418),
                 coat="#A8622E", nose_color="#1E1512", nose_size=(0.026, 0.016, 0.017))
    root.location = location
    return dict(name="Pip", root=root, body=body, face=face, height=0.60)


def mochi(location=(0, 0, 0), pose="A", resolution=0.006):
    """The bunny, 0.78 m tall to the ear tips."""
    root = bpy.data.objects.new("Mochi", None)
    bpy.context.collection.objects.link(root)
    arm_end = {"A": (0.235, -0.01, 0.19), "T": (0.33, 0.0, 0.31), "R": (0.26, 0.0, 0.18)}[pose]
    parts = [
        ((0, 0, 0.48), (0.170, 0.148, 0.166)),             # head
        ((0, -0.13, 0.425), (0.060, 0.038, 0.042)),        # muzzle
        ((0.068, -0.108, 0.542), (0.046, 0.024, 0.018)),   # brow ridges
        ((-0.068, -0.108, 0.542), (0.046, 0.024, 0.018)),
        ((0, 0, 0.23), (0.122, 0.104, 0.138)),             # body
        ((0, -0.03, 0.19), (0.10, 0.09, 0.095)),
        ((0, 0.11, 0.14), (0.05, 0.045, 0.048)),           # tail puff
    ]
    for s in (1, -1):
        # Long ears, leaning out a little.
        parts += [((s * (0.065 + 0.02 * k), 0.0, 0.62 + 0.048 * k), (0.042 - 0.002 * k, 0.024, 0.052)) for k in range(5)]
        parts += _limb((s * 0.105, 0, 0.29), (s * arm_end[0], arm_end[1], arm_end[2]), 0.036, 0.032)
        parts.append(((s * arm_end[0], arm_end[1] - 0.005, arm_end[2] - (0.01 if pose == "A" else 0)), (0.040, 0.036, 0.038)))
        parts += _limb((s * 0.06, 0, 0.13), (s * 0.066, 0, 0.04), 0.046, 0.043, 4)
        parts.append(((s * 0.068, -0.03, 0.03), (0.050, 0.080, 0.032)))
    body = _metamesh("Mochi body", parts, resolution)
    body.parent = root

    teal, mint, inner, pad = rgb("#B9BCC2"), rgb("#F3F1EC"), rgb("#E8A9AE"), rgb("#6E6F75")

    def region(co):
        c = teal
        k = (1 - _sm(0.056, 0.070, (co - Vector((0, -0.13, 0.425))).length)) * _sm(-0.07, -0.10, co.y)
        c = _mix(c, mint, k)
        d = math.hypot(co.x / 0.09, (co.z - 0.21) / 0.115)
        c = _mix(c, mint, (1 - _sm(0.85, 1.0, d)) * _sm(-0.04, -0.08, co.y))
        # Inner ears: the front face of each ear, above the head.
        c = _mix(c, inner, _sm(0.63, 0.66, co.z) * _sm(-0.006, -0.018, co.y) * (1 - _sm(0.024, 0.032, abs(abs(co.x) - (0.065 + 0.02 * (co.z - 0.62) / 0.048)))))
        c = _mix(c, pad, _sm(0.045, 0.03, co.z) * _sm(-0.07, -0.095, co.y))
        c = _mix(c, mint, 1 - _sm(0.05, 0.062, (co - Vector((0, 0.11, 0.14))).length))
        return c

    _paint(body, region)
    body.data.materials.append(velvet("Mochi coat"))
    face = _face("Mochi", root, (0, -0.126, 0.507), 0.068, 0.038, "#2A2622", (0, -0.168, 0.442), (0, -0.165, 0.412), 0.018, (0.116, -0.124, 0.436),
                 coat="#B9BCC2", nose_color="#C9837F", nose_size=(0.016, 0.010, 0.011))
    root.location = location
    return dict(name="Mochi", root=root, body=body, face=face, height=0.78)


# Realistic fur ----------------------------------------------------------------------
# Many fine hair curves grown by geometry nodes, each carrying the body's paint
# colour from where it roots, with root-to-tip darkening, clumping noise and a
# little gravity. The skin underneath goes matte, so nothing reads as plastic.


def matte_skin(body):
    m = body.data.materials[0]
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.85
    for key in ("Coat Weight", "Sheen Weight"):
        if key in p.inputs:
            p.inputs[key].default_value = 0.0


def hair_material(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    out = n["Material Output"]
    n.remove(n["Principled BSDF"])
    attr = n.new("ShaderNodeAttribute")
    attr.attribute_name = "paint"
    info = n.new("ShaderNodeHairInfo")
    dark = n.new("ShaderNodeMix")
    dark.data_type = "RGBA"
    dark.blend_type = "MULTIPLY"
    ramp = n.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.0, 0.6
    ramp.inputs["To Min"].default_value, ramp.inputs["To Max"].default_value = 0.55, 1.0
    l.new(info.outputs["Intercept"], ramp.inputs["Value"])
    comb = n.new("ShaderNodeCombineColor")
    for i in range(3):
        l.new(ramp.outputs[0], comb.inputs[i])
    dark.inputs["Factor"].default_value = 1.0
    l.new(attr.outputs["Color"], dark.inputs["A"])
    l.new(comb.outputs[0], dark.inputs["B"])
    # A little per-strand variation.
    var = n.new("ShaderNodeMix")
    var.data_type = "RGBA"
    var.blend_type = "MULTIPLY"
    rnd = n.new("ShaderNodeMapRange")
    rnd.inputs["To Min"].default_value, rnd.inputs["To Max"].default_value = 0.82, 1.08
    l.new(info.outputs["Random"], rnd.inputs["Value"])
    comb2 = n.new("ShaderNodeCombineColor")
    for i in range(3):
        l.new(rnd.outputs[0], comb2.inputs[i])
    var.inputs["Factor"].default_value = 1.0
    l.new(dark.outputs["Result"], var.inputs["A"])
    l.new(comb2.outputs[0], var.inputs["B"])
    hair = n.new("ShaderNodeBsdfHairPrincipled")
    if hasattr(hair, "parametrization"):
        hair.parametrization = "COLOR"
    l.new(var.outputs["Result"], hair.inputs["Color"])
    hair.inputs["Roughness"].default_value = 0.42
    if "Radial Roughness" in hair.inputs:
        hair.inputs["Radial Roughness"].default_value = 0.6
    if "Coat" in hair.inputs:
        hair.inputs["Coat"].default_value = 0.1
    l.new(hair.outputs[0], out.inputs["Surface"])
    return m


def _hair_bsdf(name, color, melanin_tip=0.55):
    """Cycles hair: the strand's colour, darker at the root, lighter at the tip."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    out = n["Material Output"]
    n.remove(n["Principled BSDF"])
    info = n.new("ShaderNodeHairInfo")
    ramp = n.new("ShaderNodeValToRGB")
    base = rgb(color)
    ramp.color_ramp.elements[0].color = tuple(c * melanin_tip for c in base[:3]) + (1,)
    ramp.color_ramp.elements[1].position = 0.75
    ramp.color_ramp.elements[1].color = tuple(min(1.0, c * 1.08) for c in base[:3]) + (1,)
    l.new(info.outputs["Intercept"], ramp.inputs["Fac"])
    hair = n.new("ShaderNodeBsdfHairPrincipled")
    if hasattr(hair, "parametrization"):
        hair.parametrization = "COLOR"
    l.new(ramp.outputs["Color"], hair.inputs["Color"])
    hair.inputs["Roughness"].default_value = 0.38
    if "Radial Roughness" in hair.inputs:
        hair.inputs["Radial Roughness"].default_value = 0.55
    l.new(hair.outputs[0], out.inputs["Surface"])
    return m


def _weights(obj, name, fn):
    g = obj.vertex_groups.new(name=name)
    for v in obj.data.vertices:
        w = fn(v)
        if w > 0.001:
            g.add([v.index], w, "REPLACE")
    return g


def grow_fur(body, regions, length=0.03, count=26000, children=40):
    """Particle fur in several colour layers.

    regions: list of (name, hex colour, weight(vertex) -> 0..1). Each region
    gets its own hair system and material; weights decide where it grows."""
    matte_skin(body)
    paint = body.data.color_attributes["paint"]
    for name, color, fn in regions:
        mat = _hair_bsdf(body.name + " " + name, color)
        body.data.materials.append(mat)
        slot = len(body.data.materials)
        group = _weights(body, name, lambda v: fn(v.co, paint.data[v.index].color))
        mod = body.modifiers.new("fur " + name, "PARTICLE_SYSTEM")
        ps = mod.particle_system
        ps.vertex_group_density = group.name
        ps.vertex_group_length = group.name
        st = ps.settings
        st.type = "HAIR"
        st.count = count
        st.hair_length = length
        st.emit_from = "FACE"
        st.distribution = "RAND"
        st.use_even_distribution = True
        st.use_advanced_hair = True
        st.normal_factor = length * 0.9
        st.factor_random = length * 0.12
        st.object_align_factor = (0.0, 0.0, -length * 0.25)
        st.hair_step = 5
        st.display_step = 3
        st.render_step = 5
        st.root_radius = 1.0
        st.tip_radius = 0.0
        st.radius_scale = 0.0012
        st.use_close_tip = True
        st.material = slot
        st.child_type = "INTERPOLATED"
        st.child_percent = 4
        st.rendered_child_count = children
        st.child_length = 0.95
        st.child_length_threshold = 0.3
        st.clump_factor = 0.18
        st.clump_shape = -0.2
        st.roughness_1 = length * 0.08
        st.roughness_1_size = 0.05
        st.roughness_endpoint = length * 0.06
        st.roughness_2 = length * 0.05
        st.roughness_2_size = 1.0
        st.use_modifier_stack = True
    return body
