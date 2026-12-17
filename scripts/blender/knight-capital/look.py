"""VR93's camera look: what turns the sets into a film rather than a viewport.

- EEVEE with screen-space ray tracing, so glossy floors, desks and screens
  reflect what is around them, and fast GI, so light bounces off walls;
- volumetric shadows, so the haze each set carries (`haze()`) shows shafts
  where the window or a ceiling light cuts through it;
- a compositor pass: a soft bloom on anything brighter than white (screens,
  LEDs, the sun), a touch of lens dispersion at the edges, and a vignette.
"""
import bpy

from kit import rgb  # noqa: F401  (callers import rgb from here too)


def engine(scene):
    ee = scene.eevee
    ee.use_raytracing = True
    ee.ray_tracing_method = "SCREEN"
    opts = ee.ray_tracing_options
    for prop, value in (("resolution_scale", "2"), ("trace_max_roughness", 0.6), ("use_denoise", True)):
        if hasattr(opts, prop):
            setattr(opts, prop, value)
    ee.use_fast_gi = True
    ee.fast_gi_method = "GLOBAL_ILLUMINATION"
    ee.fast_gi_quality = 0.5
    ee.fast_gi_distance = 2.0
    ee.use_shadows = True
    ee.shadow_ray_count = 2
    ee.shadow_step_count = 8
    ee.use_volumetric_shadows = True
    ee.volumetric_tile_size = "8"
    ee.volumetric_samples = 48
    ee.volumetric_start = 0.05
    ee.volumetric_end = 40.0
    ee.volumetric_light_clamp = 6.0
    ee.bokeh_max_size = 60.0
    ee.shadow_pool_size = "1024"
    ee.clamp_surface_indirect = 8.0


def compositor(scene, bloom=0.45, vignette=0.42, dispersion=0.012):
    g = bpy.data.node_groups.new("vr93 grade", "CompositorNodeTree")
    g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group = g
    n, l = g.nodes, g.links
    rl = n.new("CompositorNodeRLayers")
    glare = n.new("CompositorNodeGlare")
    glare.inputs["Type"].default_value = "Bloom"
    glare.inputs["Quality"].default_value = "High"
    glare.inputs["Threshold"].default_value = 0.95
    glare.inputs["Smoothness"].default_value = 0.4
    glare.inputs["Strength"].default_value = bloom
    glare.inputs["Size"].default_value = 0.7
    l.new(rl.outputs["Image"], glare.inputs["Image"])
    lens = n.new("CompositorNodeLensdist")
    lens.inputs["Dispersion"].default_value = dispersion
    lens.inputs["Distortion"].default_value = 0.0
    l.new(glare.outputs["Image"], lens.inputs["Image"])
    mask = n.new("CompositorNodeEllipseMask")
    mask.inputs["Size"].default_value = (0.95, 0.92)
    soft = n.new("CompositorNodeBlur")
    soft.inputs["Size"].default_value = (260, 260)
    soft.inputs["Extend Bounds"].default_value = False
    l.new(mask.outputs["Mask"], soft.inputs["Image"])
    mix = n.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = vignette
    l.new(lens.outputs["Image"], mix.inputs[6])
    l.new(soft.outputs["Image"], mix.inputs[7])
    out = n.new("NodeGroupOutput")
    l.new(mix.outputs[2], out.inputs[0])
    return dict(glare=glare, mix=mix)


def haze(name, loc, size, density, color=(0.8, 0.85, 0.95), anisotropy=0.55):
    """A box of thin smoke: light shafts show in it, distance goes soft."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.object
    o.name = name
    o.scale = size
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    vol = nt.nodes.new("ShaderNodeVolumePrincipled")
    vol.inputs["Density"].default_value = density
    vol.inputs["Color"].default_value = (*color, 1.0)
    vol.inputs["Anisotropy"].default_value = anisotropy
    nt.links.new(vol.outputs[0], out.inputs["Volume"])
    o.data.materials.append(m)
    o.visible_shadow = False
    return o, vol
