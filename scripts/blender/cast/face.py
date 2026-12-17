"""Facial expressions for Pip and Mochi, on top of `rigged.load`.

The face `toys._face` builds can only blink by squashing the eyes and swap
the smile for an open mouth. This adds what a face acts with:

- upper and lower lids, shells hugging the eyeball, rebuilt each frame so
  their edge can drop, rise and slant (half-lidded, squinting, angry, sad);
  for a lid to cover the iris, the iris and pupil are painted on the ball's
  own surface instead of standing in front of it;
- brows, a short arched stroke over each eye that raises, lowers and tilts
  on its own side, so one can go up alone;
- gaze: the iris and pupil turn inside the eye toward a point in the world,
  so a listener looks at whoever is talking, and the pupils can widen;
- the mouth line bends from smile to flat to frown, with a one-sided smirk.

`rig(char)` builds it once after `rigged.load`. Each frame, after the body is
posed and the view layer updated, `express(char, params)` sets the face and
`look(char, point)` aims the eyes. `PRESETS` holds named expressions and
`blend` mixes two of them.
"""
import math

import bpy
from mathutils import Vector

import toys

# A face is a dict of these, each from a preset and blended over time.
NEUTRAL = dict(
    lid=0.96,      # upper lid openness: 1 wide, 0.5 half-lidded, 0 shut
    lower=0.0,     # lower lid raise: 0 down, 1 a happy squint
    slant=0.0,     # lid slant: + inner corner lower (cross), - outer lower (sad)
    brow_l=0.0,    # brow raise per side, -1 to 1 (character's own left and right)
    brow_r=0.0,
    worry=0.0,     # brow tilt: + inner ends up (worried), - inner ends down (cross)
    smile=0.75,    # mouth line: 1 smile, 0 flat, -1 frown
    smirk=0.0,     # one corner up, on the character's left
    pupil=1.0,     # pupil and iris size
    jaw=0.0,       # mouth held open without speech (a gasp)
)

PRESETS = {
    "neutral": {},
    "listening": dict(lid=0.97, brow_l=0.15, brow_r=0.15, smile=0.45),
    "suspicious": dict(lid=0.55, lower=0.25, slant=0.15, brow_l=-0.35, brow_r=0.55, smile=-0.15),
    "deadpan": dict(lid=0.5, lower=0.12, brow_l=-0.1, brow_r=-0.1, smile=0.0),
    "sarcastic": dict(lid=0.52, lower=0.15, brow_l=0.6, brow_r=-0.2, smile=0.1, smirk=0.9),
    "unimpressed": dict(lid=0.45, lower=0.1, slant=0.1, brow_l=-0.3, brow_r=-0.3, worry=-0.3, smile=-0.25),
    "patient": dict(lid=0.7, brow_l=0.2, brow_r=0.2, worry=0.15, smile=0.15),
    "teaching": dict(lid=0.78, brow_l=0.25, brow_r=0.1, smile=0.25),
    "smug": dict(lid=0.6, lower=0.3, brow_l=0.55, brow_r=0.05, smile=0.45, smirk=1.0),
    "nervous": dict(lid=1.0, brow_l=0.7, brow_r=0.7, worry=0.8, smile=-0.35, pupil=1.12),
    "defensive": dict(lid=1.0, brow_l=0.55, brow_r=0.55, worry=0.45, smile=-0.15, pupil=1.05),
    "confident": dict(lid=0.82, lower=0.15, brow_l=0.3, brow_r=0.3, smile=0.65),
    "realising": dict(lid=1.0, brow_l=0.95, brow_r=0.95, worry=0.25, smile=-0.1, pupil=1.25, jaw=0.35),
    "dismayed": dict(lid=0.95, brow_l=0.8, brow_r=0.8, worry=0.9, smile=-0.7, pupil=1.1),
    "wounded": dict(lid=0.92, slant=-0.25, brow_l=0.75, brow_r=0.75, worry=1.0, smile=-0.8, pupil=1.15),
    "triumphant": dict(lid=0.85, lower=0.6, brow_l=0.6, brow_r=0.6, smile=1.0),
    "cross": dict(lid=0.62, slant=0.35, brow_l=-0.55, brow_r=-0.55, worry=-0.8, smile=-0.45),
    # VR93, a serious film: fear and its aftermath.
    "panic": dict(lid=1.0, brow_l=1.0, brow_r=1.0, worry=1.0, smile=-0.85, pupil=0.72, jaw=0.32),
    "forced": dict(lid=0.92, brow_l=0.45, brow_r=0.3, worry=0.55, smile=0.35, smirk=-0.3, pupil=0.85),
    "proud": dict(lid=0.8, lower=0.25, brow_l=0.25, brow_r=0.25, smile=0.85),
    "doubt": dict(lid=0.78, slant=-0.15, brow_l=0.5, brow_r=0.5, worry=0.75, smile=-0.35, pupil=0.95),
    "alarm": dict(lid=1.0, brow_l=0.9, brow_r=0.9, worry=0.6, smile=-0.7, pupil=0.7, jaw=0.18),
    "investigating": dict(lid=0.62, lower=0.2, slant=0.15, brow_l=-0.4, brow_r=0.65, smile=-0.2),
    "frustrated": dict(lid=0.7, slant=0.3, brow_l=-0.6, brow_r=-0.6, worry=-0.7, smile=-0.6),
    "numb": dict(lid=0.55, slant=-0.2, brow_l=0.2, brow_r=0.2, worry=0.6, smile=-0.25, pupil=1.05),
    "disbelief": dict(lid=0.85, brow_l=0.7, brow_r=0.55, worry=0.8, smile=-0.5, pupil=0.9),
}


def preset(name):
    p = dict(NEUTRAL)
    p.update(PRESETS[name])
    return p


def blend(a, b, k):
    return {key: a[key] + (b[key] - a[key]) * k for key in a}


# Geometry ---------------------------------------------------------------------------------
N_U, N_T = 9, 32


def _shell(name, mat, parent, flip=False):
    me = bpy.data.meshes.new(name)
    verts = [(0, 0, 0)] * (1 + N_U * N_T)
    faces = []
    for t in range(N_T):
        t2 = (t + 1) % N_T
        faces.append((0, 1 + t, 1 + t2))
        for u in range(N_U - 1):
            a, b = 1 + u * N_T + t, 1 + u * N_T + t2
            faces.append((a, b, b + N_T, a + N_T))
    if flip:
        faces = [tuple(reversed(f)) for f in faces]
    me.from_pydata(verts, [], faces)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    return o


def _set_shell(obj, radii, edge, upper):
    """A cap of the ellipsoid `radii`, from the top pole (or the bottom one)
    down to polar angle edge(theta). theta 0 points along +X, -pi/2 to the front."""
    a, b, c = radii
    co = [0.0] * (3 * (1 + N_U * N_T))
    sgn = 1.0 if upper else -1.0
    co[0:3] = (0.0, 0.0, sgn * c)
    for u in range(N_U):
        f = (u + 1) / N_U
        for t in range(N_T):
            th = 2 * math.pi * t / N_T - math.pi
            ph = f * edge(th)
            i = 3 * (1 + u * N_T + t)
            co[i:i + 3] = (a * math.sin(ph) * math.cos(th), b * math.sin(ph) * math.sin(th), sgn * c * math.cos(ph))
    obj.data.vertices.foreach_set("co", co)
    obj.data.update()


IRIS = 63.0     # iris radius, degrees of arc on the eyeball
PUPIL = 36.0    # pupil radius at pupil 1.0


def _eye_material(name, iris_hex, gaze):
    """The eyeball's own surface carries the iris and the pupil, centred on
    the gaze empty's -Y axis, so they turn with the gaze, never stand out
    from the ball, and a lid hugging the ball covers them."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    n, l = m.node_tree.nodes, m.node_tree.links
    bsdf = n["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.12
    tc = n.new("ShaderNodeTexCoord")
    tc.object = gaze
    norm = n.new("ShaderNodeVectorMath")
    norm.operation = "NORMALIZE"
    sep = n.new("ShaderNodeSeparateXYZ")
    neg = n.new("ShaderNodeMath")
    neg.operation = "MULTIPLY"
    neg.inputs[1].default_value = -1.0
    ramp = n.new("ShaderNodeValToRGB")
    l.new(tc.outputs["Object"], norm.inputs[0])
    l.new(norm.outputs["Vector"], sep.inputs[0])
    l.new(sep.outputs["Y"], neg.inputs[0])
    l.new(neg.outputs[0], ramp.inputs["Fac"])
    l.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    iris = toys.rgb(iris_hex)
    light = tuple(min(1.0, c * 1.35 + 0.01) for c in iris[:3]) + (1.0,)
    stops = [("white", toys.rgb("#E9E2D6")), ("white2", toys.rgb("#E9E2D6")), ("limbus", toys.rgb("#120C0A")),
             ("iris", light), ("iris2", iris), ("pupil", toys.rgb("#07070A")), ("pupil2", toys.rgb("#07070A"))]
    els = ramp.color_ramp.elements
    while len(els) < len(stops):
        els.new(0.5)
    for e, (_, col) in zip(els, stops):
        e.color = col
    return m, ramp


def _set_eye(ramp, pupil):
    ci = math.cos(math.radians(IRIS))
    cp = math.cos(math.radians(min(IRIS - 8, PUPIL * pupil)))
    pos = [0.0, ci - 0.012, ci + 0.006, ci + 0.10, cp - 0.03, cp + 0.004, 1.0]
    for e, x in zip(ramp.color_ramp.elements, pos):
        e.position = x


def _brow(name, mat, parent, half, arch):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", half * 0.26, 4
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(2)
    for pt, (x, z) in zip(sp.bezier_points, ((-half, -arch * 0.6), (0, arch * 0.4), (half, -arch * 0.6))):
        pt.co = (x, 0, z)
        pt.handle_left_type = pt.handle_right_type = "AUTO"
    # Taper both ends, so the stroke reads as a brow and not a sausage.
    sp.bezier_points[0].radius = sp.bezier_points[2].radius = 0.45
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    return o


def rig(char):
    name = char["name"].capitalize()
    parts = char["parts"]
    face_root = char["face"]
    body = char["body"]
    coat = {"Pip": "#A8622E", "Mochi": "#B9BCC2"}[name]
    brow_hex = {"Pip": "#4A2710", "Mochi": "#3F4248"}[name]
    lid_mat = toys.coat_solid(f"{name} eyelid", coat)
    brow_mat = toys.coat_solid(f"{name} brow", brow_hex)
    fx = {"eyes": {}, "brows": {}}
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    body_eval = body.evaluated_get(dg)
    to_body = body.matrix_world.inverted()
    for side, eye in parts["eyes"].items():
        s = 1 if side == "L" else -1
        white = next(o for o in eye.children if " white " in o.name)
        r = white.scale.x
        radii = (white.scale.x, white.scale.y, white.scale.z)
        # Gaze: the iris and pupil are painted on the ball, centred on this
        # empty's -Y axis. It is a child of the ball, so it works on the unit
        # sphere the ball is scaled from.
        gaze = bpy.data.objects.new(f"{name} gaze {side}", None)
        bpy.context.collection.objects.link(gaze)
        gaze.parent = white
        iris_hex = {"Pip": "#4A2A12", "Mochi": "#2E2A27"}[name]
        mat, ramp = _eye_material(f"{name} eyeball {side}", iris_hex, gaze)
        white.data = white.data.copy()
        white.data.materials.clear()
        white.data.materials.append(mat)
        shines = []
        for o in list(eye.children):
            if " iris " in o.name or " pupil " in o.name:
                o.hide_render = o.hide_viewport = True
            elif " shine" in o.name:
                shines.append((o, o.location.z, max(o.scale)))
        lids = {
            "upper": _shell(f"{name} upper lid {side}", lid_mat, eye),
            "lower": _shell(f"{name} lower lid {side}", lid_mat, eye, flip=True),
        }
        fx["eyes"][side] = dict(eye=eye, white=white, gaze=gaze, ramp=ramp, shines=shines, r=r, radii=radii, s=s, lids=lids)
        # The brow sits on the head's surface above the eye: cast a ray at the
        # head from in front to find it.
        top = eye.matrix_world @ Vector((s * -r * 0.05, 0, r * (1.42 if name == "Pip" else 1.28)))
        start = top + Vector((0, -0.5, 0))
        hit, loc, *_ = body_eval.ray_cast(to_body @ start, (to_body.to_3x3() @ Vector((0, 1, 0))).normalized())
        surface = body.matrix_world @ loc if hit else top + Vector((0, -r * 0.6, 0))
        pivot = bpy.data.objects.new(f"{name} brow pivot {side}", None)
        bpy.context.collection.objects.link(pivot)
        pivot.parent = face_root
        pivot.location = face_root.matrix_world.inverted() @ (surface + Vector((0, -r * 0.08, 0)))
        _brow(f"{name} brow {side}", brow_mat, pivot, r * 0.85, r * 0.22)
        fx["brows"][side] = dict(pivot=pivot, rest=pivot.location.copy(), r=r, s=s)
    # The mouth line's rest shape, to bend from.
    curve = parts["mouth"].data
    pts = curve.splines[0].bezier_points
    fx["mouth"] = dict(pts=pts, rest=[p.co.copy() for p in pts], w=parts["mouth_w"])
    char["fx"] = fx
    express(char, preset("neutral"))
    return fx


def express(char, p, blink=0.0, speech=0.0):
    """Set the face from params p. blink 0..1 closes the lids; speech is the
    voice envelope, which opens the mouth on top of p['jaw']."""
    fx = char["fx"]
    for side, e in fx["eyes"].items():
        a, b, c = e["radii"]
        s = e["s"]
        open_ = max(0.0, min(1.0, p["lid"])) * (1.0 - blink)
        # Upper lid edge: polar angle from the top pole. 0.30 pi tucks it under
        # the brow; 0.98 pi has it meet the lower lid.
        # The square root keeps half-lidded looks (0.5 to 0.6) at the top
        # third of the eye instead of nearly shut.
        base = math.pi * (0.98 - 0.80 * math.sqrt(open_))
        slant = p["slant"]

        def upper_edge(th, base=base, s=s, slant=slant):
            inner = -s * math.cos(th)   # +1 toward the nose
            return max(0.05, min(math.pi * 0.99, base + slant * 0.45 * inner * max(0.0, -math.sin(th))))

        low = math.pi * (0.20 + 0.30 * max(0.0, min(1.0, p["lower"])) + 0.25 * blink)

        squint = math.pi * 0.14 * max(0.0, min(1.0, p["lower"]))

        def lower_edge(th, low=low, squint=squint):
            # A raised lower lid arches up in the middle, the way a smile pushes it.
            return low + squint * max(0.0, -math.sin(th)) ** 2

        # The lids hug the ball, a little proud of it, and come out from
        # under the furred rim.
        lid = (a * 1.05, b * 1.14, c * 1.05)
        _set_shell(e["lids"]["upper"], lid, upper_edge, True)
        _set_shell(e["lids"]["lower"], lid, lower_edge, False)
        # A highlight floats in front of the ball, so it hides once a lid
        # passes over where it sits.
        top = lid[2] * math.cos(upper_edge(-math.pi / 2))
        bottom = -lid[2] * math.cos(lower_edge(-math.pi / 2))
        for o, z, size in e["shines"]:
            o.hide_render = not (bottom + size * 0.5 < z < top - size * 0.5)
        _set_eye(e["ramp"], p["pupil"])
    for side, br in fx["brows"].items():
        s, r = br["s"], br["r"]
        raise_ = p["brow_l"] if side == "L" else p["brow_r"]
        br["pivot"].location = br["rest"] + Vector((0, -abs(raise_) * r * 0.05, raise_ * r * 0.6))
        # worry tilts the inner end up: for the left brow (+X) that is a
        # positive turn about +Y lowering the outer end.
        br["pivot"].rotation_euler = (0, s * p["worry"] * 0.38, 0)
    # The mouth line: corners and middle move about the line's rest height.
    m = fx["mouth"]
    sm, sk = p["smile"], p["smirk"]
    rest = m["rest"]
    z0 = (rest[0].z + rest[2].z) / 2 - 0.006
    for pt, base in zip(m["pts"], rest):
        if abs(base.x) < 1e-6:
            dz = -0.008 * sm - 0.001 * sk
        elif base.x > 0:                      # the character's left corner
            dz = 0.0065 * sm + 0.0075 * sk
        else:
            dz = 0.0065 * sm - 0.0015 * sk
        pt.co = Vector((base.x, base.y, z0 + dz))
    char["_jaw"] = p["jaw"]


def look(char, point, amount=1.0):
    """Turn both eyes toward a world point (Vector). Call after the view layer
    has been updated for this frame's pose."""
    for e in char["fx"]["eyes"].values():
        inv = e["eye"].matrix_world.inverted()
        d = inv @ Vector(point)
        yaw = math.atan2(d.x, -d.y) * amount
        pitch = -math.atan2(d.z, math.hypot(d.x, d.y)) * amount
        # On the squashed ball a small turn moves the iris a long way, so the
        # turn is kept well inside the rim.
        e["gaze"].rotation_euler = (max(-0.28, min(0.28, pitch * 0.8)), 0, max(-0.38, min(0.38, yaw * 0.8)))


def eye_point(char):
    """The midpoint between a character's eyes, in the world."""
    eyes = list(char["fx"]["eyes"].values())
    return (eyes[0]["eye"].matrix_world.translation + eyes[1]["eye"].matrix_world.translation) / 2
