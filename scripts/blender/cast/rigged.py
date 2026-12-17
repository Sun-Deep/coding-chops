"""Load Pip or Mochi as rigged by Mixamo, dress them, and drive them with moves.

`third_party/mixamo/` holds the rigged bodies (`pip_rigged.fbx`,
`mochi_rigged.fbx`, uploaded from `export_tpose.py`'s files, downloaded in
their original pose) and the moves (`anim_*.fbx`, downloaded without skin).
Mixamo keeps the vertex order and the `paint` colour attribute, so the coat
material works as soon as it is assigned. The face (eyes, lids, nose, mouth)
is rebuilt by `toys` at the rest position and parented to the Head bone.

Moves are sampled per character and per frame, so each keeps its own clock:
`pose(char, "walk", t)` or a blend `pose(char, "idle", t, "talk", t2, 0.5)`.
"""
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(__file__)
sys.path.insert(0, HERE)
import toys  # noqa: E402

ROOT = os.path.abspath(os.path.join(HERE, "../../.."))
LIB = os.path.join(ROOT, "third_party/mixamo")
MOVES = ("idle", "talk", "walk", "run", "jump", "celebrate", "defeated", "point")
FPS_SRC = 30


def _fcurves(action):
    if hasattr(action, "fcurves") and len(action.fcurves):
        return list(action.fcurves)
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for bag in strip.channelbags:
                out.extend(bag.fcurves)
    return out


def _import(path):
    before = set(bpy.data.objects)
    acts = set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=path, automatic_bone_orientation=False)
    return [o for o in bpy.data.objects if o not in before], [a for a in bpy.data.actions if a not in acts]


def load(name, location=(0, 0, 0), yaw=0.0):
    """name: 'pip' or 'mochi'. Returns a handle with the armature and the moves."""
    objs, _ = _import(os.path.join(LIB, f"{name}_rigged.fbx"))
    arm = next(o for o in objs if o.type == "ARMATURE")
    body = next(o for o in objs if o.type == "MESH")
    arm.name = name.capitalize() + " rig"
    body.data.materials.clear()
    body.data.materials.append(toys.velvet(name.capitalize() + " coat"))
    for p in body.data.polygons:
        p.use_smooth = True
    sub = body.modifiers.new("smooth", "SUBSURF")
    sub.levels, sub.render_levels = 0, 1
    # The face, built where the head is at rest, then carried by the Head bone.
    bpy.context.view_layer.update()
    face_root = bpy.data.objects.new(name + " face", None)
    bpy.context.collection.objects.link(face_root)
    face_root.matrix_world = body.matrix_world.copy()
    if name == "pip":
        face = toys._face("Pip", face_root, (0, -0.128, 0.482), 0.066, 0.040, "#4A2A12", (0, -0.176, 0.424), (0, -0.172, 0.392), 0.020,
                   (0.115, -0.128, 0.418), coat="#A8622E", nose_color="#1E1512", nose_size=(0.026, 0.016, 0.017))
    else:
        face = toys._face("Mochi", face_root, (0, -0.126, 0.507), 0.068, 0.038, "#2A2622", (0, -0.168, 0.442), (0, -0.165, 0.412), 0.018,
                   (0.116, -0.124, 0.436), coat="#B9BCC2", nose_color="#C9837F", nose_size=(0.016, 0.010, 0.011))
    bpy.context.view_layer.update()
    keep = face_root.matrix_world.copy()
    face_root.parent = arm
    face_root.parent_type = "BONE"
    face_root.parent_bone = "mixamorig:Head"
    bpy.context.view_layer.update()
    face_root.matrix_world = keep
    # Moves.
    moves = {}
    for move in MOVES:
        objs2, acts = _import(os.path.join(LIB, f"anim_{move}.fbx"))
        if acts:
            acts[0].name = f"{name} {move}"
            moves[move] = acts[0]
        for o in objs2:
            bpy.data.objects.remove(o, do_unlink=True)
    if arm.animation_data:
        arm.animation_data.action = None
    root = bpy.data.objects.new(name + " root", None)
    bpy.context.collection.objects.link(root)
    arm.parent = root
    root.location = location
    root.rotation_euler = (0, 0, yaw)
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return dict(name=name, root=root, arm=arm, body=body, face=face_root, parts=face, moves=moves, base=Vector(location))


def speak(char, openness, blink=0.0):
    """openness 0..1 opens the mouth; blink 0..1 squeezes the eyes shut.

    The smile line shows only while the mouth is closed, so the two never
    sit on the face together."""
    parts = char["parts"]
    om, w = parts["open"], parts["mouth_w"]
    o = max(0.0, min(1.0, openness))
    om.scale = (w * (0.66 + 0.34 * o), 0.0035, 0.0018 + 0.017 * o)
    om.hide_render = o < 0.06
    for child in om.children:
        child.hide_render = o < 0.25
    parts["mouth"].hide_render = o >= 0.06
    for eye in parts["eyes"].values():
        eye.scale = (1.0, 1.0, max(0.08, 1.0 - 0.92 * blink))


def layer(char, nod=0.0, turn=0.0, sway=0.0):
    """Small living motion on top of a move: head nod and turn, upper-body sway (radians)."""
    from mathutils import Quaternion
    bones = char["arm"].pose.bones
    head = bones.get("mixamorig:Head")
    neck = bones.get("mixamorig:Neck")
    spine = bones.get("mixamorig:Spine1")
    if head:
        head.rotation_quaternion = head.rotation_quaternion @ Quaternion((1, 0, 0), nod) @ Quaternion((0, 1, 0), turn)
    if neck:
        neck.rotation_quaternion = neck.rotation_quaternion @ Quaternion((1, 0, 0), nod * 0.4)
    if spine:
        spine.rotation_quaternion = spine.rotation_quaternion @ Quaternion((0, 0, 1), sway) @ Quaternion((0, 1, 0), sway * 0.6)


def length(char, move):
    lo, hi = char["moves"][move].frame_range
    return (hi - lo) / FPS_SRC


def _sample(char, move, t, hold=False):
    act = char["moves"][move]
    lo, hi = act.frame_range
    span = max(1e-3, hi - lo)
    f = lo + (min(t * FPS_SRC, span - 1e-3) if hold else (t * FPS_SRC) % span)
    return {(fc.data_path, fc.array_index): fc.evaluate(f) for fc in _fcurves(act)}


def pose(char, a, ta, b=None, tb=0.0, mix=0.0, hold_a=False, hold_b=False, keep_hips_xy=True):
    """Pose from move a at time ta, blended toward move b at tb by mix.

    keep_hips_xy pins the hips over the root, so a move never drifts the
    character away from where the film puts it."""
    arm = char["arm"]
    va = _sample(char, a, ta, hold_a)
    vb = _sample(char, b, tb, hold_b) if b and mix > 0 else {}
    for (path, idx), v in va.items():
        if vb and (path, idx) in vb:
            w = vb[(path, idx)]
            v = v + (w - v) * mix
        if keep_hips_xy and "Hips" in path and path.endswith(".location") and idx in (0, 2):
            v = 0.0
        try:
            arm.path_resolve(path)[idx] = v
        except (ValueError, TypeError, AttributeError):
            pass
    for pb in arm.pose.bones:
        q = pb.rotation_quaternion
        if q.magnitude > 1e-6:
            pb.rotation_quaternion = q.normalized()


def place(char, location, yaw):
    char["root"].location = location
    char["root"].rotation_euler = (0, 0, yaw)


def _turn_bone(char, name, axis_world, angle):
    """Rotate one pose bone about its own head by angle (radians), about an
    axis given in world space, on top of whatever pose it already has."""
    arm = char["arm"]
    pb = arm.pose.bones.get(name)
    if pb is None or abs(angle) < 1e-5:
        return
    A = arm.matrix_world
    head = A @ pb.head
    R = Matrix.Translation(head) @ Matrix.Rotation(angle, 4, Vector(axis_world).normalized()) @ Matrix.Translation(-head)
    pb.matrix = A.inverted() @ R @ A @ pb.matrix
    bpy.context.view_layer.update()


def arms(char, spread=0.85, forward=0.35, lift=(0.0, 0.0), out=(0.0, 0.0)):
    """Hold the arms clear of the body, and lift the forearms for gestures.

    Mixamo's idle bends the upper arms about 27 degrees inward, and on these
    short-armed bodies the hands sink into the hips (VR91, VR92: "the hands
    look like they're in their pockets"). spread swings both upper arms out
    (radians), forward brings them a little ahead of the belly. lift (left,
    right) raises each forearm toward the front, for a talking beat; out
    (left, right) opens each hand to the side as the beat lands."""
    rot = char["root"].matrix_world.to_3x3()
    fwd_axis = rot @ Vector((0, 1, 0))     # the character's back-to-front axis
    side = rot @ Vector((1, 0, 0))         # the character's left
    for s, key, k in ((1, "Left", 0), (-1, "Right", 1)):
        # Out to the side: about the front axis; then forward: about the side axis.
        _turn_bone(char, f"mixamorig:{key}Arm", fwd_axis, -s * (spread + 0.35 * out[k]))
        _turn_bone(char, f"mixamorig:{key}Arm", side, -(forward + 0.25 * lift[k]))
        _turn_bone(char, f"mixamorig:{key}ForeArm", side, -(0.35 + 1.15 * lift[k]))
        _turn_bone(char, f"mixamorig:{key}ForeArm", fwd_axis, -s * 0.5 * out[k])


def steady(char, keep=0.1, bones=("mixamorig:Head", "mixamorig:Neck"), ref="idle"):
    """Hold the head still on top of a looping move.

    Mixamo's idle turns the head about 13 degrees back and forth every two
    seconds, and the walk about 22, so a character that plays either for a
    whole film never stops rocking its head. This pulls each bone to its
    average over the reference loop and keeps `keep` of the loop's motion.
    Call after pose() and before layer()."""
    from mathutils import Quaternion
    cache = char.setdefault("_steady", {})
    arm = char["arm"]
    for name in bones:
        pb = arm.pose.bones.get(name)
        if pb is None:
            continue
        if name not in cache:
            path = f'pose.bones["{name}"].rotation_quaternion'
            span = length(char, ref)
            acc, first = Quaternion((0, 0, 0, 0)), None
            for i in range(24):
                vals = _sample(char, ref, span * i / 24)
                q = Quaternion([vals.get((path, k), 1.0 if k == 0 else 0.0) for k in range(4)]).normalized()
                if first is None:
                    first = q
                if first.dot(q) < 0:
                    q = -q
                acc = Quaternion([acc[k] + q[k] for k in range(4)])
            cache[name] = acc.normalized()
        pb.rotation_quaternion = cache[name].slerp(pb.rotation_quaternion.normalized(), keep)
