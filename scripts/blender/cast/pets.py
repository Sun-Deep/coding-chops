"""Moose and Bean, the cat and dog cast. Built 11 Dec 2026.

The creator asked for a funny new cast, a cat and a dog, each of the most
popular breed: the Maine Coon tops the Cat Fanciers' Association's 2026 list
and the French Bulldog the American Kennel Club's 2025 ranking.

Moose is a brown tabby Maine Coon, the dry skeptic: big, shaggy, a white bib
and ruff, tufted lynx ears, a plume of a tail. Bean is a pied French Bulldog,
the eager one: small and stocky, white with a black patch over one eye, black
bat ears. The cat is the bigger of the two, which is the first joke.

Bodies are metaballs turned into meshes, so a head, cheeks and muzzle blend
into one surface. Fur colour comes from several hair systems on the same
mesh, each with its own density group (tabby, stripe, white bib), so stripes
and patches live in the fur rather than painted under it.

The face rig is the one Egg and Potato use (`pantry.py`): whites, irises,
pupils, highlights, lids in the face's own felt, brows, a mouth with teeth and
a tongue that becomes a curve when closed. Points on a head are found by
casting a ray at its mesh. Two additions: a pupil can be a slit (the cat), and
ears turn with a mood, up when keen and back when not.

This file builds characters only. A set imports it and calls `moose()` and
`bean()`. Run it directly for test stills on a plain stage:

    /Applications/Blender.app/Contents/MacOS/Blender -b --factory-startup -P scripts/blender/cast/pets.py
    STILLS=pair,moose,bean picks the stills; OUT sets the folder.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Euler, Quaternion, Vector, noise
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(HERE, "..", "no-where"))
sys.path.insert(0, HERE)
import plush  # noqa: E402
from kit import material  # noqa: E402
from plush import ball, capsule, fabric, glossy, strand  # noqa: E402
from plushie import cap, tint  # noqa: E402

FUR_STEP = int(os.environ.get("FUR_STEP", "3"))
FUR_K = float(os.environ.get("FUR_K", "1.0"))  # scales every hair count, for quick tests


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.location = loc
    if parent:
        o.parent = parent
    return o


# Meshes ------------------------------------------------------------------------

# A metaball of radius r and the default stiffness 2 has its surface at
# r * sqrt(1 - sqrt(threshold / 2)) when it stands alone.
THRESHOLD = 0.6
SURFACE_K = math.sqrt(1 - math.sqrt(THRESHOLD / 2))


def metamesh(name, parts, parent, resolution=0.010):
    """One smooth mesh from ellipsoids given as (centre, radii) or (centre, radii, euler)."""
    mb = bpy.data.metaballs.new(name)
    mb.resolution = mb.render_resolution = resolution
    mb.threshold = THRESHOLD
    obj = bpy.data.objects.new(name + " balls", mb)
    bpy.context.collection.objects.link(obj)
    for part in parts:
        centre, radii = part[0], part[1]
        rot = part[2] if len(part) > 2 else (0, 0, 0)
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
    o.parent = parent
    return o


def coat(obj, base_mat, layers):
    """Hair systems on one mesh. layers: (strand material, length, count, weight fn, kw).

    Each layer gets a density group from its weight function of a vertex's
    position, so a stripe or a patch is where its fur grows.
    """
    obj.data.materials.append(base_mat)
    for i, (mat, length, count, fn, kw) in enumerate(layers):
        obj.data.materials.append(mat)
        group = obj.vertex_groups.new(name=f"coat {i}")
        for v in obj.data.vertices:
            w = max(0.0, min(1.0, fn(v.co)))
            if w > 0:
                group.add([v.index], w, "REPLACE")
        mod = plush.fur(
            obj, length, max(200, int(count * FUR_K)), material_slot=i + 2, density_group=group.name,
            children=kw.get("children", 5), clump=kw.get("clump", 0.3), messy=kw.get("messy", 0.01),
        )
        st = mod.particle_system.settings
        st.render_step = FUR_STEP
        st.radius_scale = kw.get("thin", 0.0085)
        st.clump_shape = kw.get("shape", -0.25)
    return obj


def paint(obj, attr, fn):
    """A per-vertex 0..1 value the felt shader reads, so a patch shows under short fur too."""
    a = obj.data.attributes.new(attr, "FLOAT", "POINT")
    for v in obj.data.vertices:
        a.data[v.index].value = max(0.0, min(1.0, fn(v.co)))


def painted(name, base, layers, sheen=0.28, bump=0.0, sss=0.0):
    """Felt in a base colour with patches mixed in by painted attributes.

    bump adds a fine directional grain, which reads as a short coat on a dog
    without any hair; sss lets a little light into it so it looks soft."""
    m = fabric(name, base, sheen)
    n, l = m.node_tree.nodes, m.node_tree.links
    p = n["Principled BSDF"]
    if bump:
        grain = n.new("ShaderNodeTexNoise")
        grain.inputs["Scale"].default_value = 420
        grain.inputs["Detail"].default_value = 2
        coord = n.new("ShaderNodeTexCoord")
        stretch = n.new("ShaderNodeMapping")
        stretch.inputs["Scale"].default_value = (1.0, 1.0, 0.25)
        l.new(coord.outputs["Object"], stretch.inputs["Vector"])
        l.new(stretch.outputs["Vector"], grain.inputs["Vector"])
        b = n.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = bump
        b.inputs["Distance"].default_value = 0.002
        l.new(grain.outputs["Fac"], b.inputs["Height"])
        l.new(b.outputs["Normal"], p.inputs["Normal"])
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
        p.inputs["Subsurface Radius"].default_value = (0.03, 0.015, 0.01)
    current = p.inputs["Base Color"].links[0].from_socket
    for attr, color in layers:
        at = n.new("ShaderNodeAttribute")
        at.attribute_name = attr
        mix = n.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        a_in = [s for s in mix.inputs if s.name == "A" and s.type == "RGBA"][0]
        b_in = [s for s in mix.inputs if s.name == "B" and s.type == "RGBA"][0]
        out = [s for s in mix.outputs if s.type == "RGBA"][0]
        l.new(at.outputs["Fac"], mix.inputs["Factor"])
        l.new(current, a_in)
        b_in.default_value = plush.rgb(color)
        current = out
    l.new(current, p.inputs["Base Color"])
    return m


def hair(name, color):
    """Hair whose root is only a little darker than its tip, so a coat looks clean, not dirty."""
    m = strand(name, color)
    ramp = [nd for nd in m.node_tree.nodes if nd.type == "VALTORGB"][0].color_ramp
    base = plush.rgb(color)
    ramp.elements[0].color = tuple(c * 0.70 for c in base[:3]) + (1,)
    ramp.elements[1].color = tuple(min(1, c * 1.10 + 0.02) for c in base[:3]) + (1,)
    bsdf = m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Roughness"].default_value = 0.5
    bsdf.inputs["Sheen Weight"].default_value = 0.0
    return m


def subd(obj, level=2):
    mod = obj.modifiers.new("round", "SUBSURF")
    mod.levels = mod.render_levels = level
    for p in obj.data.polygons:
        p.use_smooth = True
    return obj


def smooth(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


# The face ------------------------------------------------------------------------


def surface(person, x, z, out=0.0):
    """A point on the front of the head at this sideways offset and height, in root space."""
    hit, normal, _, _ = person["bvh"].ray_cast(Vector((x, -5.0, z)), Vector((0, 1, 0)))
    if hit is None:
        raise ValueError((person["name"], x, z))
    return hit + normal * out


def sculpt(obj, ops):
    """Push the surface in or out along its normals with soft ellipsoidal falloff.

    ops: (centre, radii, amount) in the object's space. Negative carves (an eye
    socket, the stop between the eyes), positive builds (a brow ridge, a
    cheekbone). This is what turns blended balls into planes a face can have."""
    mesh = obj.data
    mesh.update()
    normals = [v.normal.copy() for v in mesh.vertices]
    for v, n in zip(mesh.vertices, normals):
        push = 0.0
        for centre, radii, amount in ops:
            d = sum(((v.co[i] - centre[i]) / radii[i]) ** 2 for i in range(3))
            if d < 9:
                push += amount * math.exp(-d)
        if push:
            v.co += n * push
    mesh.update()


def shape_verts(obj, fn):
    """Move every vertex of a mesh through fn(co) -> co, before object scale."""
    for v in obj.data.vertices:
        v.co = fn(v.co.copy())
    obj.data.update()


def sphere_cap(name, angle, radius, mat, parent, rings=14, segments=40):
    """A patch of a sphere round its front (-Y) pole: an iris or a pupil that
    follows the eyeball's curve, so a lid closing over the eye covers it."""
    verts, faces = [(0.0, -radius, 0.0)], []
    for j in range(1, rings + 1):
        a = angle * j / rings
        for i in range(segments):
            b = i * math.tau / segments
            verts.append((radius * math.sin(a) * math.cos(b), -radius * math.cos(a), radius * math.sin(a) * math.sin(b)))
    for i in range(segments):
        faces.append((0, 1 + (i + 1) % segments, 1 + i))
    for j in range(rings - 1):
        r0, r1 = 1 + j * segments, 1 + (j + 1) * segments
        for i in range(segments):
            faces.append((r0 + i, r0 + (i + 1) % segments, r1 + (i + 1) % segments, r1 + i))
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(verts, [], faces)
    mesh.update()
    mesh.materials.append(mat)
    for p in mesh.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    return o


def face(person, head, felt, eye_z, eye_gap, eye_size, iris, mouth_gap, mouth_scale=1.0, slit=1.0, sink=0.30,
         iris_k=0.72, pupil_k=0.40, liner="#1A1412", lid_mat=None, lid_mats=None, lid_rest=0.15, lower_rest=0.0,
         cat_mouth=False, nose_at=None):
    """Eyes set into carved sockets, with lids that hug them.

    Each lid is a shell a hair larger than the eye, in the face's own colour,
    with a dark liner shell just behind it that shows as a lash line along its
    edge. A cat rests with the upper lid a third down and the lower lid a little
    up, which is what gives it the almond shape. Expression is lid height and
    lid tilt, the way an animal actually emotes, so there are no floating brows."""
    name, root = person["name"], person["root"]
    person.update(eye_z=eye_z, eye_gap=eye_gap, slit=slit, skin=felt, iris_k=iris_k, pupil_k=pupil_k,
                  lid_rest=lid_rest, lower_rest=lower_rest, cat_mouth=cat_mouth)
    person["bvh"] = BVHTree.FromPolygons([v.co.copy() for v in head.data.vertices], [tuple(p.vertices) for p in head.data.polygons])
    white = glossy(name + " eye white", "#F6F2EA", 0.12)
    iris_mat = glossy(name + " iris", iris, 0.10, 0.2)
    inner_mat = glossy(name + " iris inner", tint(iris, 1.45), 0.10, 0.25)
    pupil_mat = glossy(name + " pupil", "#06060A", 0.04)
    shine = glossy(name + " shine", "#FFFFFF", 0.2, 7)
    liner_mat = material(name + " liner", liner, 0.6)
    eyes = {}
    for side, s in (("L", 1), ("R", -1)):
        lmat = (lid_mats or {}).get(side, lid_mat or felt)
        centre = surface(person, s * eye_gap, eye_z, -sink * eye_size)
        eye_root = empty(f"{name} eye {side}", centre, root)
        e = eye_size
        # The eyeball frame: a unit sphere scaled to the eye. Iris, pupil and
        # highlights are patches of slightly larger spheres inside it.
        ball_frame = empty(f"{name} eyeball {side}", (0, 0, 0), eye_root)
        ball_frame.scale = (e, e * 0.55, e)
        look = empty(f"{name} look {side}", (0, 0, 0), ball_frame)
        asin = lambda v: math.asin(max(0.02, min(0.98, v)))
        eyes[side] = dict(
            root=eye_root, centre=centre.copy(), size=e, s=s, frame=ball_frame, look=look,
            white=ball(f"{name} white {side}", (0, 0, 0), (1, 1, 1), white, ball_frame, 40),
            limbal=sphere_cap(f"{name} limbal {side}", asin(iris_k * 1.08), 1.002, glossy(name + " limbal", tint(iris, 0.40), 0.2), look),
            iris=sphere_cap(f"{name} iris {side}", asin(iris_k), 1.004, iris_mat, look),
            inner=sphere_cap(f"{name} iris inner {side}", asin(iris_k * 0.60), 1.006, inner_mat, look),
            pupil=sphere_cap(f"{name} pupil {side}", asin(pupil_k), 1.008, pupil_mat, look),
            big=sphere_cap(f"{name} shine {side}", 0.15, 1.010, shine, ball_frame, rings=4, segments=20),
            small=sphere_cap(f"{name} shine2 {side}", 0.07, 1.010, shine, ball_frame, rings=3, segments=16),
        )
        eyes[side]["big"].rotation_euler = (-0.34, 0, -0.30)
        eyes[side]["small"].rotation_euler = (0.28, 0, 0.24)
        lid_frame = empty(f"{name} lid frame {side}", (0, 0, 0), eye_root)
        lid_frame.scale = (e * 1.04, e * 0.55 * 1.06, e * 1.04)
        liner_frame = empty(f"{name} liner frame {side}", (0, 0, 0), eye_root)
        liner_frame.scale = (e * 1.025, e * 0.55 * 1.035, e * 1.025)
        eyes[side].update(
            lid_frame=lid_frame, liner_frame=liner_frame,
            upper=cap(f"{name} lid {side}", lmat, lid_frame, True),
            lower=cap(f"{name} lower lid {side}", lmat, lid_frame, False),
            upper_liner=cap(f"{name} liner {side}", liner_mat, liner_frame, True),
            lower_liner=cap(f"{name} lower liner {side}", liner_mat, liner_frame, False),
        )
    person["eyes"] = eyes

    mouth_root = empty(name + " mouth", surface(person, 0, eye_z - eye_size * mouth_gap, 0.004), root)
    person["mouth_root"], person["mouth_scale"] = mouth_root, mouth_scale
    inside = glossy(name + " mouth inside", "#3A0F1A", 0.5)
    person["open"] = ball(name + " open mouth", (0, 0, 0), (0.05, 0.012, 0.05), inside, mouth_root, 28)
    person["tongue"] = ball(name + " tongue", (0, -0.006, -0.018), (0.03, 0.008, 0.016), glossy(name + " tongue", "#EE6A80", 0.4), mouth_root, 18)
    person["teeth"] = ball(name + " teeth", (0, -0.008, 0.02), (0.03, 0.006, 0.008), glossy(name + " teeth", "#FBF8F0", 0.25), mouth_root, 18)
    line_mat = material(name + " mouth line", tint(liner, 1.0), 0.5)
    curve = bpy.data.curves.new(name + " line", "CURVE")
    curve.dimensions, curve.bevel_depth, curve.bevel_resolution = "3D", 0.0034, 4
    curve.use_fill_caps = True
    curve.splines.new("BEZIER").bezier_points.add(4 if cat_mouth else 2)
    curve.materials.append(line_mat)
    line = bpy.data.objects.new(name + " mouth line", curve)
    bpy.context.collection.objects.link(line)
    line.parent = mouth_root
    person["line"] = line
    person["mouth_width"] = eye_gap * (0.62 if cat_mouth else 0.80)
    if cat_mouth and nose_at is not None:
        # The short groove from the nose down to the mouth, the stem of a cat's Y.
        top = Vector(nose_at) - mouth_root.location
        curve_tube(name + " philtrum", [(top.x, top.y + 0.004, top.z - 0.012), (0, top.y * 0.5 + 0.002, top.z * 0.5), (0, 0.001, 0.002)],
                   0.0030, line_mat, mouth_root, taper=[0.8, 1.0, 1.0])


def set_face(person, turn=0.0, lean=0.0, tilt=0.0, squash=0.0, shake=(0, 0, 0), wide=0.0, lid=0.0, squint=0.0,
             look=(0.0, 0.0), pupil=1.0, brow_up=0.0, brow_tilt=0.0, open_=0.0, round_=0.0, smile=0.0, blink=0.0,
             hop=0.0, ears=0.0, tail=0.0):
    """Every expression goes through these numbers.

    lid and squint add to the character's resting lids; wide and brow_up lift
    the upper lid off the eye (surprise), brow_tilt tilts it: positive lifts the
    inner corner (worry), negative drops it (annoyance). ears -1 flat back to 1
    perked, tail -1..1."""
    root = person["root"]
    size = person["size"]
    root.rotation_euler = (lean, tilt, turn)
    root.location = person["base"] + Vector(shake) + Vector((0, 0, hop))
    root.scale = (size * (1 + squash * 0.5), size * (1 + squash * 0.5), size * (1 - squash))

    shut = max(0.0, min(1.0, blink))
    for eye in person["eyes"].values():
        e = eye["size"]
        grow = 1 + 0.12 * wide
        eye["frame"].scale = (e * grow, e * 0.55, e * grow)
        # Looking turns the iris round the eyeball's centre.
        lx, lz = max(-1, min(1, look[0])), max(-1, min(1, look[1]))
        eye["look"].rotation_euler = (-lz * 0.42, 0, lx * 0.42)
        k = max(0.55, min(1.4, pupil))
        sx = person["slit"] + (1 - person["slit"]) * max(0.0, min(1.0, (k - 1.0) / 0.4))
        eye["pupil"].scale = (k * sx, 1, k * 1.12)
        upper = max(0.0, min(1.0, person["lid_rest"] * (1 - 0.8 * max(0.0, brow_up)) * (1 - 0.7 * wide) + lid))
        cover = max(upper, shut)
        low = max(0.0, min(1.0, person["lower_rest"] * (1 - wide) + squint))
        for dot in (eye["big"], eye["small"]):
            dot.hide_render = shut > 0.6
        for part in ("iris", "pupil", "limbal", "inner"):
            eye[part].hide_render = cover > 0.78
        # The eye is sunk in its socket, so only its front shows: the lid edge
        # crosses that visible part between about -60 and +45 degrees.
        ua = math.radians(-62 + cover * 108)
        la = math.radians(62 - low * 100 - shut * 10)
        eye["upper"].rotation_euler = (ua, 0, 0)
        eye["upper_liner"].rotation_euler = (ua + math.radians(5), 0, 0)
        eye["lower"].rotation_euler = (la, 0, 0)
        eye["lower_liner"].rotation_euler = (la - math.radians(4), 0, 0)
        eye["upper"].hide_render = eye["upper_liner"].hide_render = cover < 0.02
        eye["lower"].hide_render = eye["lower_liner"].hide_render = low < 0.02 and shut < 0.05
        # Tilt the lids about the eye's forward axis: inner corner up for worry, down for a glare.
        roll = -eye["s"] * brow_tilt * 0.38
        eye["lid_frame"].rotation_euler = (0, roll, 0)
        eye["liner_frame"].rotation_euler = (0, roll, 0)

    for side, ear in person["ears"].items():
        s = 1 if side == "L" else -1
        rx, ry, rz = person["ear_rest"][side]
        ear.rotation_euler = (rx + 0.55 * min(0.0, ears) - 0.10 * max(0.0, ears), ry - s * 0.45 * min(0.0, ears), rz)
    if person.get("tail_root") is not None:
        person["tail_root"].rotation_euler = (0, 0, 0.35 * tail)

    speaking = open_ > 0.06
    width = person["mouth_width"]
    k = person["mouth_scale"]
    person["open"].hide_render = not speaking
    person["tongue"].hide_render = not speaking
    person["teeth"].hide_render = not (speaking and open_ > 0.30)
    person["line"].hide_render = speaking
    if speaking:
        wide_mouth = (1.0 - 0.45 * round_) * (0.78 + 0.5 * open_) * (1 + 0.18 * max(0.0, smile))
        tall = (0.014 + 0.060 * open_) * k
        person["open"].scale = (width * 0.62 * wide_mouth * k, 0.010, tall)
        person["tongue"].location = (0, -0.007, -tall * 0.52)
        person["tongue"].scale = (width * 0.40 * wide_mouth * k, 0.007, tall * 0.36)
        person["teeth"].location = (0, -0.009, tall * 0.70)
        person["teeth"].scale = (width * 0.44 * wide_mouth * k, 0.005, tall * 0.20)
    points = person["line"].data.splines[0].bezier_points
    w = width * (0.55 + 0.16 * abs(smile)) * k
    bend = 0.030 * smile * k
    if person["cat_mouth"]:
        # A cat's mouth: two small arcs meeting under the philtrum, a soft "w".
        shape = ((-w, bend), (-w * 0.5, -0.006 * k + bend * 0.2), (0, 0.0), (w * 0.5, -0.006 * k + bend * 0.2), (w, bend))
    else:
        shape = ((-w, bend), (0, -bend), (w, bend))
    for point_, (px, pz) in zip(points, shape):
        point_.co = (px, 0, pz)
        point_.handle_left_type = "AUTO"
        point_.handle_right_type = "AUTO"
    if person.get("whiskers"):
        for wsk in person["whiskers"]:
            wsk.rotation_euler = (0, 0, 0.12 * open_ * (1 if wsk["side"] > 0 else -1))


def legs(person, felt, hair, thick, shoulders, rest, fur_len, fur_count, paw_mat=None, paw_hair=None):
    """Front legs that can reach: a capsule from the shoulder to a round paw."""
    name = person["name"]
    person["leg_len"] = (Vector(shoulders["L"]) - Vector(rest["L"])).length
    person["shoulders"], person["rest"] = shoulders, rest
    arms, paws = {}, {}
    for side in ("L", "R"):
        arm = capsule(f"{name} leg {side}", thick, person["leg_len"], felt, hair)
        if fur_count:
            m = plush.fur(arm, fur_len, max(200, int(fur_count * FUR_K)), children=4, clump=0.3, messy=0.008)
            m.particle_system.settings.render_step = FUR_STEP
        arms[side] = arm
        paw = ball(f"{name} paw {side}", (0, 0, 0), (thick * 1.18, thick * 1.35, thick * 0.80), paw_mat or felt, None, 24)
        paw["base_scale"] = tuple(paw.scale)
        paw.data.materials.append(paw_hair or hair)
        if fur_count:
            m = plush.fur(paw, fur_len * 0.5, max(200, int(fur_count * 0.4 * FUR_K)), children=3, clump=0.1, messy=0.005)
            m.particle_system.settings.render_step = FUR_STEP
        paws[side] = paw
    person["arms"], person["paws"] = arms, paws


def set_arm(person, side, paw):
    """Point a front leg from its shoulder so its paw lands on this world position."""
    root = person["root"]
    shoulder = root.matrix_world @ Vector(person["shoulders"][side])
    paw = Vector(paw)
    direction = (paw - shoulder).normalized()
    reach = (paw - shoulder).length
    size = person["size"]
    stretch = max(0.7, reach / (person["leg_len"] * size))
    arm = person["arms"][side]
    arm.rotation_mode = "QUATERNION"
    arm.rotation_quaternion = direction.to_track_quat("Z", "Y")
    arm.scale = (size, size, size * stretch)
    arm.location = shoulder + (paw - shoulder) * 0.5
    mitt = person["paws"][side]
    mitt.rotation_mode = "QUATERNION"
    if person.get("toes"):
        # Toes along the reach, dipped a little when the paw is well below the shoulder.
        yaw = math.atan2(direction.x, -direction.y)
        far = max(0.0, min(1.0, (reach / (person["leg_len"] * size) - 1.0) / 0.25))
        dip = 0.45 * far * max(0.0, -direction.z)
        mitt.rotation_quaternion = Quaternion((0, 0, 1), yaw) @ Quaternion((1, 0, 0), dip)
    else:
        mitt.rotation_quaternion = arm.rotation_quaternion @ Quaternion((1, 0, 0), math.radians(90))
    mitt.scale = tuple(size * k for k in mitt["base_scale"])
    mitt.location = paw


def rest_arms(person):
    for side in person.get("arms") or {}:
        set_arm(person, side, person["root"].matrix_world @ Vector(person["rest"][side]))


def curve_tube(name, points, radius, mat, parent, taper=None):
    c = bpy.data.curves.new(name, "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution, c.resolution_u = "3D", radius, 6, 16
    c.use_fill_caps = True
    sp = c.splines.new("NURBS")
    sp.points.add(len(points) - 1)
    for p, co in zip(sp.points, points):
        p.co = (*co, 1)
        p.radius = 1.0
    if taper:
        for p, r in zip(sp.points, taper):
            p.radius = r
    sp.use_endpoint_u = True
    sp.order_u = min(4, len(points))
    c.materials.append(mat)
    o = bpy.data.objects.new(name, c)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    return o


def to_mesh(obj):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    mesh = bpy.data.meshes.new_from_object(obj.evaluated_get(dg))
    mesh.materials.clear()
    o = bpy.data.objects.new(obj.name + " mesh", mesh)
    bpy.context.collection.objects.link(o)
    o.parent, o.matrix_parent_inverse = obj.parent, obj.matrix_parent_inverse.copy()
    o.location, o.rotation_euler, o.scale = obj.location.copy(), obj.rotation_euler.copy(), obj.scale.copy()
    bpy.data.objects.remove(obj)
    for p in mesh.polygons:
        p.use_smooth = True
    return o


# Moose -----------------------------------------------------------------------------

TABBY = "#7A4423"
UNDER = "#C08A55"
STRIPE = "#3A1F0C"
CREAM = "#F3EBDD"
EAR_PINK = "#E2A09A"


def cat_ear(name, side, s, pivot, outer_mat, inner_mat, tuft_mat, fur_mat):
    """A cat's ear: a rounded triangle with a bowl carved in the front, pink
    inside the bowl, pale furnishings growing out of it, a dark lynx tuft on top."""
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=1.0, radius2=0.0, depth=2.0, location=(0, 0, 0))
    outer = bpy.context.object
    outer.name, outer.parent = f"{name} ear shell {side}", pivot
    # Round the tip and soften the profile so it reads as an ear, not a cone.
    shape_verts(outer, lambda co: Vector((co.x * (1 - 0.18 * max(0.0, co.z)), co.y, co.z + 0.12 * (1 - co.z) * (co.x ** 2))))
    outer.scale, outer.location = (0.090, 0.042, 0.092), (0, 0, 0.080)
    outer.data.materials.append(outer_mat)
    subd(outer, 2)
    cutter = ball(f"{name} ear cut {side}", (0, -0.034, 0.070), (0.064, 0.032, 0.090), outer_mat, pivot, 32)
    shape_verts(cutter, lambda co: Vector((co.x * (1.05 - 0.55 * max(0.0, co.z)), co.y, co.z)))
    cutter.hide_render = cutter.hide_viewport = True
    cut = outer.modifiers.new("bowl", "BOOLEAN")
    cut.operation, cut.object, cut.solver = "DIFFERENCE", cutter, "EXACT"
    inner = ball(f"{name} ear inner {side}", (0, -0.006, 0.062), (0.048, 0.010, 0.070), inner_mat, pivot, 32)
    shape_verts(inner, lambda co: Vector((co.x * (1.05 - 0.55 * max(0.0, co.z)), co.y, co.z)))
    inner.data.materials.append(fur_mat)
    m = plush.fur(inner, 0.014, max(80, int(220 * FUR_K)), children=4, clump=0.3, messy=0.004)
    m.particle_system.settings.render_step, m.particle_system.settings.radius_scale = FUR_STEP, 0.005
    curve_tube(f"{name} lynx tuft {side}", [(0, 0.004, 0.160), (s * 0.003, 0.006, 0.192), (s * 0.010, 0.010, 0.222)], 0.0065, tuft_mat, pivot,
               taper=[1.0, 0.55, 0.05])


def moose(location=(0, 0, 0), size=1.0, name="Moose"):
    """A brown tabby Maine Coon, sitting. Root at the floor under him; he faces -Y."""
    root = empty(name, location)
    person = dict(name=name, root=root, base=Vector(location), size=size)
    fur_tabby, fur_stripe, fur_cream = hair(name + " fur", TABBY), hair(name + " stripe", STRIPE), hair(name + " bib", CREAM)
    felt = painted(name + " felt", TABBY, [("under", UNDER), ("stripe", STRIPE), ("cream", CREAM)], 0.18, bump=0.3, sss=0.04)
    off = Vector((3.1, 7.7, 1.3))
    HC = Vector((0, -0.07, 0.74))

    def stripe(co, freq=26.0):
        wob = noise.noise(co * 6 + off) * 0.9
        return smooth(0.52, 0.74, math.sin(co.z * freq + wob * 2.0 + co.x * 4) * 0.5 + 0.5)

    def bib(co):
        front = smooth(-0.04, -0.13, co.y)
        band = smooth(0.24, 0.34, co.z) * (1 - smooth(0.615, 0.655, co.z))  # up under the chin
        half = 0.035 + 0.06 * smooth(0.28, 0.56, co.z)
        return front * band * (1 - smooth(half, half + 0.04, abs(co.x)))

    def belly(co):
        return smooth(0.0, -0.12, co.y) * (1 - smooth(0.06, 0.15, abs(co.x))) * (1 - smooth(0.30, 0.40, co.z))

    body = metamesh(name + " body", [
        ((0, 0.06, 0.30), (0.20, 0.22, 0.28)),
        ((0.14, 0.10, 0.14), (0.14, 0.16, 0.13)),
        ((-0.14, 0.10, 0.14), (0.14, 0.16, 0.13)),
        ((0, -0.07, 0.42), (0.16, 0.12, 0.17)),
        ((0, -0.03, 0.57), (0.14, 0.13, 0.10)),
    ], root)
    paint(body, "under", belly)
    paint(body, "stripe", lambda co: stripe(co) * (1 - bib(co)) * (1 - belly(co)))
    paint(body, "cream", bib)
    coat(body, felt, [
        (fur_tabby, 0.020, 40000, lambda co: (1 - bib(co)) * (1 - 0.85 * stripe(co)), dict(clump=0.15, messy=0.004, children=5)),
        (fur_stripe, 0.020, 16000, lambda co: stripe(co) * (1 - bib(co)), dict(clump=0.15, messy=0.004, children=5)),
        (fur_cream, 0.055, 14000, bib, dict(clump=0.5, messy=0.010, children=8, shape=-0.4)),
    ])

    head = metamesh(name + " head", [
        (HC + Vector((0, 0.02, 0.035)), (0.158, 0.148, 0.132)),
        (HC + Vector((0.098, -0.045, -0.060)), (0.100, 0.085, 0.078)),
        (HC + Vector((-0.098, -0.045, -0.060)), (0.100, 0.085, 0.078)),
        (HC + Vector((0.036, -0.148, -0.060)), (0.050, 0.046, 0.040)),
        (HC + Vector((-0.036, -0.148, -0.060)), (0.050, 0.046, 0.040)),
        (HC + Vector((0, -0.140, -0.010)), (0.036, 0.040, 0.042)),
        (HC + Vector((0, -0.122, -0.104)), (0.034, 0.030, 0.026)),
    ], root, resolution=0.0065)
    eye_z, eye_gap, eye_size = HC.z + 0.026, 0.068, 0.041
    sculpt(head, [
        *[(HC + Vector((s * 0.068, -0.120, 0.026)), (0.046, 0.050, 0.040), -0.017) for s in (1, -1)],   # eye sockets
        *[(HC + Vector((s * 0.062, -0.120, 0.074)), (0.058, 0.050, 0.020), 0.010) for s in (1, -1)],    # brow ridge
        *[(HC + Vector((s * 0.080, -0.118, -0.026)), (0.048, 0.050, 0.026), 0.007) for s in (1, -1)],   # cheekbones
        (HC + Vector((0, -0.138, 0.034)), (0.024, 0.040, 0.040), -0.006),                                # the stop
        *[(HC + Vector((s * 0.044, -0.150, -0.098)), (0.016, 0.030, 0.012), -0.005) for s in (1, -1)],  # mouth corners
        (HC + Vector((0, 0.03, 0.12)), (0.12, 0.12, 0.05), -0.010),                                      # a flatter crown
    ])

    def facial(co):
        d = math.hypot(co.x / 0.135, (co.z - (HC.z - 0.03)) / 0.120)
        return (1 - smooth(0.80, 1.0, d)) * smooth(-0.04, -0.11, co.y - HC.y)

    def back(co):
        return smooth(-0.07, -0.02, co.y - HC.y) * (1 - facial(co))

    def muzzle(co):
        d = math.hypot(co.x / 0.088, (co.z - (HC.z - 0.080)) / 0.046)
        return (1 - smooth(0.78, 1.0, d)) * smooth(-0.11, -0.15, co.y - HC.y)

    def spectacles(co):
        """The pale ring round each eye that Maine Coons have."""
        best = 0.0
        for s in (1, -1):
            d = math.hypot((co.x - s * eye_gap) / 0.058, (co.z - eye_z) / 0.054)
            best = max(best, (1 - smooth(0.85, 1.05, d)) * smooth(0.60, 0.78, d) * smooth(eye_z, eye_z - 0.025, co.z))
        return best * smooth(-0.06, -0.10, co.y - HC.y)

    def markings(co):
        """The tabby M on the forehead and two dark lines from each outer eye corner back over the cheek."""
        m = 0.0
        if co.z > eye_z + 0.045 and co.y - HC.y < 0.04:
            bars = math.cos(co.x * 72) * 0.5 + 0.5
            m = 0.9 * smooth(0.82, 0.96, bars) * (1 - smooth(0.075, 0.10, abs(co.x))) * smooth(eye_z + 0.045, eye_z + 0.06, co.z)
        for s in (1, -1):
            for dz, k in ((-0.004, 1.0), (-0.030, 0.8)):
                # a line leaving the outer corner, sweeping back and down
                t = (abs(co.x) - (eye_gap + 0.040)) / 0.08
                if 0 <= t <= 1 and co.x * s > 0:
                    z_line = eye_z + dz - 0.030 * t
                    m = max(m, k * (1 - smooth(0.0035, 0.0065, abs(co.z - z_line))) * (1 - t * 0.5))
        return m

    paint(head, "stripe", lambda co: max(markings(co), (1 - facial(co)) * stripe(co, 30)) * (1 - muzzle(co)) * (1 - spectacles(co)))
    paint(head, "cream", lambda co: max(muzzle(co), 0.30 * spectacles(co)))
    paint(head, "under", lambda co: 0.0)
    coat(head, felt, [
        # Head fur only behind the face, so nothing hangs over the eyes.
        (fur_tabby, 0.014, 20000, lambda co: back(co) * (1 - 0.85 * stripe(co, 30)), dict(clump=0.1, messy=0.003, children=4)),
        (fur_stripe, 0.014, 7000, lambda co: back(co) * stripe(co, 30), dict(clump=0.1, messy=0.003, children=4)),
        (fur_tabby, 0.024, 7000, lambda co: smooth(0.13, 0.19, abs(co.x)) * smooth(HC.z, HC.z - 0.08, co.z),
         dict(clump=0.25, messy=0.005, children=6, shape=-0.2)),
    ])

    # A cream throat between the ruff and the bib. Without it the shadow under
    # the chin reads as a second, wide-open mouth from the front (VR89).
    throat = ball(name + " throat", (0, -0.118, 0.612), (0.112, 0.062, 0.052), painted(name + " throat", CREAM, [], 0.2, bump=0.3), root, 32)
    throat.data.materials.append(fur_cream)
    plush.fur(throat, 0.022, max(200, int(5000 * FUR_K)), children=5, clump=0.25, messy=0.005)

    lid = painted(name + " lid", tint(CREAM, 0.93), [], 0.2, bump=0.2)
    nose_at = HC + Vector((0, -0.194, -0.028))
    face(person, head, felt, eye_z, eye_gap, eye_size, "#B4B83C", mouth_gap=2.85, mouth_scale=1.0, slit=0.55,
         sink=0.30, iris_k=0.80, pupil_k=0.44, liner="#1E140C", lid_mat=lid, lid_rest=0.30, lower_rest=0.16,
         cat_mouth=True, nose_at=nose_at)
    nose = ball(name + " nose", nose_at, (0.026, 0.013, 0.017), glossy(name + " nose", "#C9727A", 0.35), root, 28)
    # A rounded triangle: wide on top, narrow at the bottom.
    shape_verts(nose, lambda co: Vector((co.x * (1.0 - 0.38 * max(0.0, -co.z)), co.y, co.z)))

    whisk = glossy(name + " whisker", "#FBF8F0", 0.3)
    person["whiskers"] = []
    for s in (1, -1):
        for k, (dz, droop) in enumerate(((0.010, 0.02), (-0.002, -0.006), (-0.014, -0.032))):
            pivot = empty(f"{name} whisker pivot {s}{k}", Vector((s * 0.060, HC.y - 0.186, HC.z - 0.058 + dz)), root)
            pivot["side"] = s
            curve_tube(f"{name} whisker {s}{k}", [(0, 0, 0), (s * 0.07, 0.012, droop * 0.5), (s * 0.15, 0.034, droop)], 0.0012, whisk, pivot, taper=[1.0, 0.7, 0.2])
            person["whiskers"].append(pivot)

    ear_out, ear_in = painted(name + " ear", tint(TABBY, 0.9), [], 0.2, bump=0.25), painted(name + " ear inside", EAR_PINK, [], 0.2, sss=0.2)
    tuft = glossy(name + " tuft", "#24160C", 0.7)
    furnish = hair(name + " ear hair", "#E2D2BC")
    person["ears"], person["ear_rest"] = {}, {}
    for side, s in (("L", 1), ("R", -1)):
        pivot = empty(f"{name} ear {side}", HC + Vector((s * 0.098, 0.022, 0.080)), root)
        rest = (math.radians(-10), s * math.radians(16), 0)
        pivot.rotation_euler = rest
        person["ears"][side], person["ear_rest"][side] = pivot, rest
        cat_ear(name, side, s, pivot, ear_out, ear_in, tuft, furnish)

    legs(person, felt, fur_tabby, 0.058,
         {"L": (0.088, -0.07, 0.40), "R": (-0.088, -0.07, 0.40)},
         {"L": (0.094, -0.178, 0.036), "R": (-0.094, -0.178, 0.036)},
         0.018, 6000, paw_mat=fabric(name + " paw", CREAM), paw_hair=hair(name + " paw fur", CREAM))

    # White socks with toes, and tabby bands down each leg. Fur on a paw this
    # small turned grey and read as a brush (VR89).
    sock = painted(name + " sock", CREAM, [("pad", "#B9AD9C")], 0.22, bump=0.25, sss=0.05)
    for side in ("L", "R"):
        old = person["paws"][side]
        mitt = metamesh(f"{name} sock {side}", [
            ((0, 0.010, 0.004), (0.094, 0.100, 0.070)),
            ((0, 0.030, 0.036), (0.072, 0.070, 0.060)),
            *[((x, y, -0.012), (0.044, 0.056, 0.044)) for x, y in ((-0.054, -0.044), (-0.019, -0.060), (0.019, -0.060), (0.054, -0.044))],
        ], None, resolution=0.006)
        sculpt(mitt, [((x, -0.088, -0.004), (0.005, 0.034, 0.034), -0.008) for x in (-0.037, 0.0, 0.037)])
        paint(mitt, "pad", lambda co: max(
            (1 - smooth(0.002, 0.006, abs(co.x - x))) * smooth(-0.050, -0.066, co.y) * 0.7 for x in (-0.037, 0.0, 0.037)))
        mitt.data.materials.clear()
        mitt.data.materials.append(sock)
        mitt["base_scale"] = (0.88, 0.88, 0.88)
        person["paws"][side] = mitt
        bpy.data.objects.remove(old)
        arm = person["arms"][side]
        while arm.modifiers:
            arm.modifiers.remove(arm.modifiers[0])
        half = person["leg_len"] / 2
        shape_verts(arm, lambda co: Vector((co.x * (1.08 - 0.30 * co.z / half), co.y * (1.08 - 0.30 * co.z / half), co.z)))

        def band(co):
            return smooth(0.35, 0.75, math.sin(co.z * 62 + 1.0) * 0.5 + 0.5) * smooth(-half * 1.2, -half * 0.5, co.z)

        paint(arm, "stripe", band)
        coat(arm, felt, [
            (fur_tabby, 0.016, 7000, lambda co: 1 - 0.85 * band(co), dict(clump=0.15, messy=0.004, children=5)),
            (fur_stripe, 0.016, 4000, band, dict(clump=0.15, messy=0.004, children=5)),
        ])
    person["toes"] = True

    tail_root = empty(name + " tail", (0.10, 0.22, 0.08), root)
    person["tail_root"] = tail_root
    tail = curve_tube(name + " tail tube", [(0, 0, 0), (0.18, -0.02, -0.03), (0.22, -0.22, -0.04), (0.08, -0.36, -0.03), (-0.04, -0.38, -0.02)],
                      0.040, felt, tail_root, taper=[0.7, 1.0, 1.0, 0.85, 0.45])
    tail = to_mesh(tail)

    def ring(co):
        return smooth(0.5, 0.8, math.sin((co.x * 1.3 - co.y) * 30) * 0.5 + 0.5)

    paint(tail, "stripe", ring)
    coat(tail, felt, [
        (fur_tabby, 0.060, 12000, lambda co: 1 - 0.85 * ring(co), dict(clump=0.45, messy=0.010, children=8, shape=-0.4)),
        (fur_stripe, 0.060, 6000, ring, dict(clump=0.45, messy=0.010, children=8, shape=-0.4)),
    ])
    root.scale = (size,) * 3
    bpy.context.view_layer.update()
    rest_arms(person)
    return person


# Bean ------------------------------------------------------------------------------

WHITE = "#F4F1EA"
BLACK = "#121114"


def bat_ear(name, side, s, pivot, outer_mat, inner_mat):
    """A Frenchie's bat ear: broad where it meets the head, a round top, a bowl
    carved out of the front with the pink inside sitting in it."""
    def taper(co):
        t = (co.z + 1) / 2
        return Vector((co.x * (1.30 - 0.62 * t), co.y, co.z))

    outer = ball(f"{name} ear shell {side}", (0, 0, 0.094), (0.074, 0.030, 0.110), outer_mat, pivot, 40)
    shape_verts(outer, taper)
    cutter = ball(f"{name} ear cut {side}", (0, -0.032, 0.100), (0.057, 0.028, 0.090), outer_mat, pivot, 32)
    shape_verts(cutter, taper)
    cutter.hide_render = cutter.hide_viewport = True
    cut = outer.modifiers.new("bowl", "BOOLEAN")
    cut.operation, cut.object, cut.solver = "DIFFERENCE", cutter, "EXACT"
    inner = ball(f"{name} ear inner {side}", (0, -0.006, 0.100), (0.054, 0.010, 0.086), inner_mat, pivot, 32)
    shape_verts(inner, taper)
    return outer, inner


def bean(location=(0, 0, 0), size=1.0, name="Bean"):
    """A pied French Bulldog, sitting: white, black bat ears, a black patch over his right eye."""
    root = empty(name, location)
    person = dict(name=name, root=root, base=Vector(location), size=size)
    felt = painted(name + " felt", WHITE, [("patch", BLACK), ("pink", "#E9B7B0")], 0.08, bump=0.35, sss=0.06)
    dark_felt = painted(name + " dark felt", BLACK, [], 0.05, bump=0.35)
    HC = Vector((0, -0.05, 0.50))
    off = Vector((5.3, 1.1, 8.2))

    def back_patch(co):
        wob = noise.noise(co * 9 + off) * 0.18
        d = math.hypot((co.x - 0.07) / 0.11, (co.z - 0.22) / 0.10) + wob
        return (1 - smooth(0.94, 1.0, d)) * smooth(0.0, 0.06, co.y)

    toes = []
    for sx in (1, -1):
        for dx in (-0.024, 0.0, 0.024):
            toes.append(((sx * 0.086 + dx, -0.172, 0.020), (0.019, 0.022, 0.018)))
    body = metamesh(name + " body", [
        ((0, 0.05, 0.17), (0.150, 0.165, 0.180)),
        ((0.115, 0.085, 0.085), (0.095, 0.115, 0.085)),
        ((-0.115, 0.085, 0.085), (0.095, 0.115, 0.085)),
        ((0, -0.055, 0.24), (0.155, 0.105, 0.125)),
        ((0, -0.020, 0.36), (0.130, 0.115, 0.085)),
        ((0.082, -0.090, 0.180), (0.055, 0.052, 0.085)),
        ((-0.082, -0.090, 0.180), (0.055, 0.052, 0.085)),
        ((0.084, -0.108, 0.075), (0.042, 0.042, 0.075)),
        ((-0.084, -0.108, 0.075), (0.042, 0.042, 0.075)),
        ((0.086, -0.138, 0.024), (0.050, 0.055, 0.026)),
        ((-0.086, -0.138, 0.024), (0.050, 0.055, 0.026)),
        ((0.150, -0.020, 0.024), (0.048, 0.070, 0.026)),
        ((-0.150, -0.020, 0.024), (0.048, 0.070, 0.026)),
        *toes,
    ], root, resolution=0.008)
    # A chest you can see: pecs and the line down the middle.
    sculpt(body, [
        *[((s * 0.055, -0.150, 0.250), (0.050, 0.040, 0.050), 0.008) for s in (1, -1)],
        ((0, -0.160, 0.235), (0.010, 0.040, 0.060), -0.004),
    ])
    # Where the legs join the chest the metaballs leave two pinholes: relax them.
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(body.data)
    bmesh.ops.dissolve_degenerate(bm, dist=0.0012, edges=bm.edges)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0012)
    for _ in range(10):
        bmesh.ops.smooth_vert(bm, verts=[v for v in bm.verts if v.co.z > 0.11], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.to_mesh(body.data)
    bm.free()
    for p in body.data.polygons:
        p.use_smooth = True
    body.data.update()
    paint(body, "patch", back_patch)
    body.data.materials.append(felt)

    head = metamesh(name + " head", [
        (HC + Vector((0, 0.010, 0.035)), (0.180, 0.148, 0.148)),
        (HC + Vector((0.092, -0.075, -0.058)), (0.083, 0.073, 0.073)),
        (HC + Vector((-0.092, -0.075, -0.058)), (0.083, 0.073, 0.073)),
        (HC + Vector((0, -0.118, -0.046)), (0.088, 0.056, 0.058)),
        (HC + Vector((0.040, -0.146, -0.082)), (0.046, 0.038, 0.038)),
        (HC + Vector((-0.040, -0.146, -0.082)), (0.046, 0.038, 0.038)),
        (HC + Vector((0, -0.104, -0.118)), (0.038, 0.032, 0.022)),
        (HC + Vector((0, -0.158, 0.006)), (0.062, 0.024, 0.018)),
    ], root, resolution=0.0065)
    eye_z, eye_gap, eye_size = HC.z + 0.040, 0.084, 0.045
    sculpt(head, [
        *[(HC + Vector((s * 0.084, -0.112, 0.040)), (0.050, 0.050, 0.046), -0.017) for s in (1, -1)],   # sockets
        *[(HC + Vector((s * 0.076, -0.112, 0.094)), (0.060, 0.050, 0.024), 0.012) for s in (1, -1)],    # brows
        (HC + Vector((0, -0.132, 0.050)), (0.028, 0.050, 0.052), -0.011),                                # the stop
        (HC + Vector((0, -0.128, 0.108)), (0.050, 0.050, 0.0045), -0.004),                               # forehead wrinkles
        (HC + Vector((0, -0.124, 0.124)), (0.044, 0.050, 0.0045), -0.0035),
        *[(HC + Vector((s * 0.062, -0.130, -0.100)), (0.018, 0.030, 0.014), -0.006) for s in (1, -1)],  # mouth corners
        *[(HC + Vector((s * 0.105, -0.090, 0.000)), (0.050, 0.050, 0.040), 0.006) for s in (1, -1)],    # cheeks
    ])
    patch_c = Vector((-eye_gap - 0.006, 0, eye_z + 0.012))

    def patch(co):
        wob = noise.noise(co * 14 + off) * 0.16
        d = math.hypot((co.x - patch_c.x) / 0.082, (co.z - patch_c.z) / 0.086) + wob
        return (1 - smooth(0.94, 1.0, d)) * smooth(-0.01, -0.05, co.y - HC.y)

    def lips(co):
        """Pink at the inside of the flews, where a white Frenchie's skin shows."""
        return (1 - smooth(0.008, 0.016, abs(co.z - (HC.z - 0.104)))) * smooth(-0.13, -0.16, co.y - HC.y) * (1 - smooth(0.05, 0.08, abs(co.x)))

    paint(head, "patch", patch)
    paint(head, "pink", lips)
    head.data.materials.append(felt)
    nose_at = HC + Vector((0, -0.182, -0.020))
    face(person, head, felt, eye_z, eye_gap, eye_size, "#5A3214", mouth_gap=3.1, mouth_scale=1.1, slit=1.0,
         sink=0.30, iris_k=0.72, pupil_k=0.36, liner="#2A2220", lid_mats={"R": dark_felt}, lid_rest=0.10, lower_rest=0.0)
    nose = ball(name + " nose", nose_at, (0.044, 0.022, 0.027), glossy(name + " nose", "#141316", 0.2), root, 32)
    shape_verts(nose, lambda co: Vector((co.x * (1.0 - 0.25 * max(0.0, -co.z)), co.y, co.z)))
    # Nostrils.
    for s in (1, -1):
        ball(f"{name} nostril {s}", nose_at + Vector((s * 0.016, -0.019, -0.004)), (0.009, 0.004, 0.006), material(name + " nostril", "#050505", 0.8), root, 12)

    person["ears"], person["ear_rest"] = {}, {}
    ear_in = painted(name + " ear inside", "#E8A6A3", [], 0.3, sss=0.15)
    for side, s in (("L", 1), ("R", -1)):
        pivot = empty(f"{name} ear {side}", HC + Vector((s * 0.112, 0.032, 0.096)), root)
        rest = (math.radians(-8), s * math.radians(22), 0)
        pivot.rotation_euler = rest
        person["ears"][side], person["ear_rest"][side] = pivot, rest
        bat_ear(name, side, s, pivot, dark_felt, ear_in)

    person["arms"], person["paws"], person["tail_root"] = {}, {}, None
    root.scale = (size,) * 3
    bpy.context.view_layer.update()
    return person


# Test stage --------------------------------------------------------------------------


def stage():
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_EEVEE"
    scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
    scene.render.resolution_percentage = int(os.environ.get("RESOLUTION", "50"))
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    ee = scene.eevee
    for prop, value in (("use_raytracing", False), ("taa_render_samples", int(os.environ.get("TAA", "16")))):
        if hasattr(ee, prop):
            setattr(ee, prop, value)
    world = bpy.data.worlds.new("stage")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.06, 0.07, 0.09, 1)
    world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
    scene.world = world
    from kit import area, box
    box("floor", (0, 0, -0.03), (4, 4, 0.06), material("floor", "#9A6B43", 0.5), 0.0)
    box("wall", (0, 0.9, 1.0), (4, 0.05, 2.2), material("wall", "#2C5E5C", 0.7), 0.0)
    area("key", (-1.0, -1.6, 1.8), (0, 0, 0.5), 260, 1.6, (1.0, 0.93, 0.84))
    area("fill", (1.4, -1.2, 0.9), (0, 0, 0.5), 90, 2.0, (0.80, 0.88, 1.0))
    area("rim", (0.6, 1.2, 1.6), (0, 0, 0.6), 160, 1.0, (1.0, 0.9, 0.8))
    cam = bpy.data.objects.new("camera", bpy.data.cameras.new("camera"))
    bpy.context.collection.objects.link(cam)
    scene.camera = cam
    cam.data.dof.use_dof = True
    return scene, cam


def aim(cam, loc, at, lens, fstop, focus):
    loc, at = Vector(loc), Vector(at)
    cam.location = loc
    cam.rotation_euler = (at - loc).to_track_quat("-Z", "Y").to_euler()
    cam.data.lens = lens
    cam.data.dof.aperture_fstop = fstop
    cam.data.dof.focus_distance = (Vector(focus) - loc).length


if __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene, cam = stage()
    m = moose((-0.33, 0, 0), 1.0)
    b = bean((0.36, -0.05, 0), 0.92)
    mood = os.environ.get("MOOD", "rest")
    if mood == "rest":
        set_face(m, turn=-0.25, lid=0.35, look=(0.5, 0), brow_tilt=-0.2, smile=-0.1, ears=0.0)
        set_face(b, turn=0.30, wide=0.7, brow_up=0.6, open_=0.5, smile=0.6, look=(-0.4, 0.1), ears=0.6, pupil=1.1)
    elif mood == "talk":
        set_face(m, turn=0.15, lid=0.2, open_=0.6, round_=0.2, brow_tilt=-0.3, look=(0.3, 0), ears=-0.6)
        set_face(b, turn=-0.15, wide=0.4, squint=0.4, smile=0.8, look=(-0.3, 0.1), ears=0.8)
    else:
        set_face(m, turn=0.0, wide=0.0, lid=0.0, look=(0, 0))
        set_face(b, turn=0.0, look=(0, 0))
    rest_arms(m)
    rest_arms(b)
    out = os.environ.get("OUT", os.path.join(HERE, "../../../out/cast"))
    shots = {
        "pair": ((0.0, -3.0, 0.70), (0.0, 0.0, 0.45), 40, 8.0, (0, -0.1, 0.5)),
        "moose": ((-0.15, -1.55, 0.80), (-0.33, 0.0, 0.62), 55, 4.0, (-0.33, -0.2, 0.7)),
        "bean": ((0.25, -1.35, 0.50), (0.36, 0.0, 0.40), 55, 4.0, (0.36, -0.2, 0.45)),
        "side": ((-2.4, -1.6, 0.8), (0.0, 0.0, 0.45), 45, 8.0, (0, 0, 0.5)),
    }
    for name in os.environ.get("STILLS", "pair,moose,bean").split(","):
        aim(cam, *shots[name])
        scene.render.filepath = os.path.join(out, f"pets-{name}.png")
        bpy.ops.render.render(write_still=True)
        print("RENDERED", name, flush=True)
