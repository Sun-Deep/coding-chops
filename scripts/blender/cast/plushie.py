"""The second version of the plush cast, built for acting.

`no-where/plush.py` made VR64's Tara and Ravi: a furry bean with two black
balls for eyes. The creator said they looked like an intern's work. This
version keeps the body and the fur and rebuilds everything a viewer reads:

- Eyes with a white, a coloured iris, a pupil and two highlights, so the
  direction of a look is visible and fear can shrink the pupil.
- An upper and a lower lid in the body's own felt, so an eye can narrow,
  smile, squint and blink without the eyeball changing size.
- Brows in a darker shade of the fur, thick enough to read on a phone.
- A mouth with teeth and a tongue, and a thicker line when it is closed.
- Paws in a lighter tint at the end of each arm.

Nothing deforms. Every expression is transforms set per frame by `set_face`.
"""
import math
import random

import bpy
from mathutils import Vector

import plush
from plush import ball, bean, capsule, fabric, fur, glossy, rgb, strand, surface


def tint(color, k):
    """A hex colour scaled toward black (k < 1) or toward white (k > 1)."""
    r, g, b = (int(color.lstrip("#")[i : i + 2], 16) / 255 for i in (0, 2, 4))
    if k <= 1:
        r, g, b = r * k, g * k, b * k
    else:
        r, g, b = (1 - (1 - v) / k for v in (r, g, b))
    return "#" + "".join(f"{round(max(0, min(1, v)) * 255):02X}" for v in (r, g, b))


def cap(name, mat, parent, top=True):
    """Half of a unit sphere. A lid is one of these turning about the eye's centre."""
    rings, segments = 12, 32
    verts, faces = [], []
    sign = 1 if top else -1
    for j in range(rings + 1):
        a = j / rings * math.pi / 2
        for i in range(segments):
            b = i * math.tau / segments
            verts.append((math.cos(a) * math.cos(b), math.cos(a) * math.sin(b), sign * math.sin(a)))
    for j in range(rings):
        for i in range(segments):
            a0 = j * segments + i
            b0 = j * segments + (i + 1) % segments
            faces.append((a0, b0, b0 + segments, a0 + segments))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(mat)
    for poly in mesh.polygons:
        poly.use_smooth = True
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    return o


FUR_STEP = int(__import__("os").environ.get("FUR_STEP", "2"))


def soften(mod):
    """Short fur does not need sixteen segments a strand, and each one costs render time."""
    mod.particle_system.settings.render_step = FUR_STEP
    return mod


def build(
    name,
    location,
    color,
    width,
    height,
    depth,
    eye_z,
    eye_gap,
    eye_size,
    iris="#5B3A1E",
    flare=0.14,
    bald_above=None,
    mouth_gap=2.0,
    mouth_scale=1.0,
    lashes=False,
    brow_rise=1.50,
):
    root = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(root)
    root.location = location
    person = dict(
        name=name, root=root, h=height, w=width, d=depth, flare=flare, base=Vector(location), eye_z=eye_z, eye_gap=eye_gap,
        brow_rise=brow_rise,
    )
    skin = fabric(name + " felt", color)
    pile = strand(name + " fur", color)
    person["skin"] = skin
    person["pile"] = pile
    body = bean(name + " body", width, height, depth, skin, root, flare)
    body.data.materials.append(pile)
    person["body"] = body

    # Long fur grows from a copy of the body with the face cut out. The face
    # keeps a short pile, so the eyes and mouth sit on velvet and stay clear.
    face_centre = surface(person, 0, eye_z - eye_size * 0.9)
    reach = eye_gap + eye_size * 2.1
    keep = []
    feather = random.Random(name)
    for poly in body.data.polygons:
        c = poly.center
        if (c - face_centre).length < reach * (0.90 + 0.34 * feather.random() ** 1.6):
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
    soften(fur(shell, plush.BODY_FUR, 38000, children=7, clump=0.30, messy=0.011))
    soften(fur(body, 0.014, 28000, children=3, clump=0.0, messy=0.003))

    white = glossy(name + " eye white", "#F7F4EE", 0.18)
    iris_mat = glossy(name + " iris", iris, 0.12, 0.35)
    pupil_mat = glossy(name + " pupil", "#07070B", 0.05)
    shine = glossy(name + " shine", "#FFFFFF", 0.2, 7)
    brow_mat = fabric(name + " brow", tint(color, 0.26), 0.1)
    lash_mat = glossy(name + " lash", "#12101A", 0.4)
    eyes = {}
    for side, s in (("L", 1), ("R", -1)):
        centre = surface(person, s * eye_gap, eye_z, 0.006)
        eye_root = bpy.data.objects.new(f"{name} eye {side}", None)
        bpy.context.collection.objects.link(eye_root)
        eye_root.parent = root
        eye_root.location = centre
        e = eye_size
        sclera = ball(f"{name} white {side}", (0, 0, 0), (e, e * 0.5, e * 1.1), white, eye_root, 32)
        iris_o = ball(f"{name} iris {side}", (0, 0, 0), (e * 0.60, e * 0.12, e * 0.62), iris_mat, eye_root, 24)
        pupil = ball(f"{name} pupil {side}", (0, 0, 0), (e * 0.34, e * 0.08, e * 0.36), pupil_mat, eye_root, 20)
        big = ball(f"{name} shine {side}", (0, 0, 0), (e * 0.17,) * 3, shine, eye_root, 12)
        small = ball(f"{name} shine2 {side}", (0, 0, 0), (e * 0.085,) * 3, shine, eye_root, 10)
        # Lids are half shells a little larger than the white, turning about its centre.
        lid_frame = bpy.data.objects.new(f"{name} lid frame {side}", None)
        bpy.context.collection.objects.link(lid_frame)
        lid_frame.parent = eye_root
        upper = cap(f"{name} lid {side}", skin, lid_frame, True)
        lower = cap(f"{name} lower lid {side}", skin, lid_frame, False)
        brow = ball(f"{name} brow {side}", (0, 0, 0), (e * 0.90, e * 0.26, e * 0.21), brow_mat, eye_root, 20)
        lash = []
        if lashes:
            for k, (dx, rot) in enumerate(((0.92, 0.75), (1.06, 1.05))):
                lash.append(
                    ball(
                        f"{name} lash {side}{k}",
                        (s * e * dx, -e * 0.30, e * (0.62 - 0.22 * k)),
                        (e * 0.26, e * 0.05, e * 0.065),
                        lash_mat,
                        eye_root,
                        10,
                    )
                )
                lash[-1].rotation_euler = (0, -s * rot, 0)
        eyes[side] = dict(
            root=eye_root, white=sclera, iris=iris_o, pupil=pupil, big=big, small=small, upper=upper, lower=lower,
            lid_frame=lid_frame,
            brow=brow, lash=lash, centre=centre.copy(), size=e, s=s,
        )
    person["eyes"] = eyes

    blush = glossy(name + " blush", "#FF8FA3", 0.8)
    person["cheeks"] = [
        ball(
            f"{name} cheek",
            surface(person, s * (eye_gap + eye_size * 1.05), eye_z - eye_size * 1.55, 0.010),
            (eye_size * 0.60, eye_size * 0.12, eye_size * 0.36),
            blush,
            root,
            18,
        )
        for s in (1, -1)
    ]

    # Mouth: an opening with teeth and a tongue for speech, a curve when closed.
    mouth_at = surface(person, 0, eye_z - eye_size * mouth_gap, 0.016)
    person["mouth_scale"] = mouth_scale
    mouth_root = bpy.data.objects.new(name + " mouth", None)
    bpy.context.collection.objects.link(mouth_root)
    mouth_root.parent = root
    mouth_root.location = mouth_at
    person["mouth_root"] = mouth_root
    inside = glossy(name + " mouth inside", "#3A0F1A", 0.5)
    tongue = glossy(name + " tongue", "#F0647A", 0.4)
    teeth = glossy(name + " teeth", "#FBF8F0", 0.25)
    person["open"] = ball(name + " open mouth", (0, 0, 0), (0.05, 0.012, 0.05), inside, mouth_root, 28)
    person["tongue"] = ball(name + " tongue", (0, -0.006, -0.018), (0.03, 0.008, 0.016), tongue, mouth_root, 18)
    person["teeth"] = ball(name + " teeth", (0, -0.008, 0.02), (0.03, 0.006, 0.008), teeth, mouth_root, 18)

    curve = bpy.data.curves.new(name + " line", "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution = "3D", 0.0088, 4
    curve.use_fill_caps = True
    spline = curve.splines.new("BEZIER")
    spline.bezier_points.add(2)
    curve.materials.append(pupil_mat)
    line = bpy.data.objects.new(name + " mouth line", curve)
    bpy.context.collection.objects.link(line)
    line.parent = mouth_root
    person["line"] = line
    person["mouth_width"] = eye_gap * 0.80

    sweat = glossy(name + " sweat", "#A8E2FF", 0.04, 0.6)
    person["sweat"] = ball(
        name + " sweat", surface(person, width * 0.66, eye_z + eye_size * 1.3, 0.02), (0.024, 0.02, 0.038), sweat, root, 16
    )
    person["sweat_home"] = person["sweat"].location.copy()

    # Stubby arms, fixed in length, each ending in a paw a shade lighter.
    arms, paws = {}, {}
    thick = width * 0.205
    paw_skin = fabric(name + " paw felt", tint(color, 1.5))
    paw_pile = strand(name + " paw fur", tint(color, 1.5))
    for side in ("L", "R"):
        arm = capsule(f"{name} arm {side}", thick, width * 1.15, skin, pile)
        soften(fur(arm, plush.ARM_FUR, 7000, children=5, clump=0.3, messy=0.01))
        arms[side] = arm
        paw = ball(f"{name} paw {side}", (0, 0, 0), (thick * 0.96, thick * 0.96, thick * 0.80), paw_skin, None, 24)
        paw.data.materials.append(paw_pile)
        soften(fur(paw, 0.020, 5000, children=4, clump=0.1, messy=0.006))
        paws[side] = paw
    person["arms"], person["paws"] = arms, paws
    person["shoulder"] = height * 0.40
    person["arm_len"] = width * 1.15
    return person


def set_arm(person, side, paw):
    """Point an arm from the shoulder so its paw lands on this world position."""
    arm = person["arms"][side]
    s = 1 if side == "L" else -1
    root = person["root"]
    shoulder = root.matrix_world @ surface(person, s * person["w"] * 0.70, person["shoulder"], -0.04)
    paw = Vector(paw)
    direction = (paw - shoulder).normalized()
    reach = (paw - shoulder).length
    stretch = max(1.0, reach / (person["arm_len"] * 0.86))
    arm.rotation_mode = "QUATERNION"
    arm.rotation_quaternion = direction.to_track_quat("Z", "Y")
    arm.scale = (1.0, 1.0, stretch)
    arm.location = paw - direction * (person["arm_len"] * stretch / 2)
    mitt = person["paws"][side]
    mitt.rotation_mode = "QUATERNION"
    mitt.rotation_quaternion = arm.rotation_quaternion
    mitt.location = paw - direction * (person["w"] * 0.02)


def set_face(
    person,
    turn=0.0,
    lean=0.0,
    tilt=0.0,
    squash=0.0,
    shake=(0, 0, 0),
    wide=0.0,
    lid=0.0,
    squint=0.0,
    look=(0.0, 0.0),
    pupil=1.0,
    brow_up=0.0,
    brow_tilt=0.0,
    open_=0.0,
    round_=0.0,
    smile=0.0,
    sweat=-1.0,
    blink=0.0,
    blush=1.0,
):
    """Every expression in the film goes through these numbers.

    wide 0..1 opens the eye and shows more white; lid 0..1 brings the upper lid
    down; squint 0..1 brings the lower lid up, which reads as a smile or as
    suspicion; look moves the iris, -1..1 each way; pupil scales it, and a
    small pupil reads as shock. brow_tilt positive lifts the inner ends (fear),
    negative drops them (anger). smile is -1..1. sweat slides 0..1 down the
    face and hides below zero.
    """
    root = person["root"]
    root.rotation_euler = (lean, tilt, turn)
    root.location = person["base"] + Vector(shake)
    root.scale = (1 + squash * 0.5, 1 + squash * 0.5, 1 - squash)

    shut = max(0.0, min(1.0, blink))
    for eye in person["eyes"].values():
        e = eye["size"]
        grow = 1 + 0.20 * wide
        eye["white"].scale = (e * grow, e * 0.5, e * 1.1 * grow)
        # The iris rides the curve of the white.
        x = max(-1, min(1, look[0])) * 0.40 * e
        z = max(-1, min(1, look[1])) * 0.42 * e
        dome = math.sqrt(max(0.05, 1 - (x / (e * grow)) ** 2 - (z / (e * 1.1 * grow)) ** 2))
        y = -0.5 * e * dome
        eye["iris"].location = (x, y + 0.035 * e, z)
        k = max(0.55, min(1.4, pupil))
        eye["pupil"].scale = (e * 0.34 * k, e * 0.08, e * 0.36 * k)
        eye["pupil"].location = (x, y - 0.035 * e, z)
        eye["big"].location = (x - 0.20 * e, y - 0.13 * e, z + 0.24 * e)
        eye["small"].location = (x + 0.17 * e, y - 0.13 * e, z - 0.20 * e)
        for dot in (eye["big"], eye["small"]):
            dot.hide_render = shut > 0.6
        # The iris and pupil sit proud of the white, so they would show through a
        # closed lid. They go when the lid is most of the way down.
        for part in (eye["iris"], eye["pupil"]):
            part.hide_render = max(lid, shut) > 0.72
        # The upper lid shows as a sliver at rest and turns down over the eye.
        # The lower one rises for a smile or a squint. Both follow the white.
        cover = max(lid, shut)
        eye["lid_frame"].scale = (e * 1.07 * grow, e * 0.5 * 1.16, e * 1.1 * 1.07 * grow)
        eye["upper"].rotation_euler = (math.radians(-58 + 6 * wide + cover * 134), 0, 0)
        eye["lower"].rotation_euler = (math.radians(66 + 4 * wide - squint * 52 - shut * 20), 0, 0)
        rise = e * (person["brow_rise"] + 0.26 * wide + 0.50 * brow_up) - 0.26 * cover * e
        at = surface(person, eye["s"] * person["eye_gap"], person["eye_z"] + rise, 0.050) - eye["centre"]
        eye["brow"].location = (0, at.y, rise)
        eye["brow"].rotation_euler = (0, eye["s"] * brow_tilt * 0.62, 0)

    for cheek in person["cheeks"]:
        cheek.scale = (person["eyes"]["L"]["size"] * 0.60 * blush, person["eyes"]["L"]["size"] * 0.12, person["eyes"]["L"]["size"] * 0.36 * blush)

    person["sweat"].hide_render = sweat < 0
    if sweat >= 0:
        person["sweat"].location = person["sweat_home"] + Vector((0, 0, -0.24 * sweat))

    speaking = open_ > 0.06
    width = person["mouth_width"]
    k = person["mouth_scale"]
    person["open"].hide_render = not speaking
    person["tongue"].hide_render = not speaking
    person["teeth"].hide_render = not (speaking and open_ > 0.30)
    person["line"].hide_render = speaking
    if speaking:
        wide_mouth = (1.0 - 0.45 * round_) * (0.78 + 0.5 * open_) * (1 + 0.18 * max(0.0, smile))
        tall = (0.018 + 0.074 * open_) * k
        person["open"].scale = (width * 0.64 * wide_mouth * k, 0.012, tall)
        person["tongue"].location = (0, -0.008, -tall * 0.52)
        person["tongue"].scale = (width * 0.40 * wide_mouth * k, 0.008, tall * 0.36)
        person["teeth"].location = (0, -0.010, tall * 0.70)
        person["teeth"].scale = (width * 0.44 * wide_mouth * k, 0.006, tall * 0.20)
    points = person["line"].data.splines[0].bezier_points
    w = width * (0.66 + 0.16 * abs(smile)) * k
    bend = 0.042 * smile * k
    for point, (px, pz) in zip(points, ((-w, bend), (0, -bend), (w, bend))):
        point.co = (px, 0, pz)
        point.handle_left_type = "AUTO"
        point.handle_right_type = "AUTO"
