"""Compositor setup helpers for quick shot blending."""

from __future__ import annotations

import bpy

from .utils import COMP_NODE_TREE_NAME


def ensure_comp_group() -> bpy.types.NodeTree:
    group = bpy.data.node_groups.get(COMP_NODE_TREE_NAME)
    if group:
        return group

    group = bpy.data.node_groups.new(COMP_NODE_TREE_NAME, "CompositorNodeTree")
    nodes = group.nodes
    links = group.links

    group.inputs.new("NodeSocketColor", "Image")
    group.inputs.new("NodeSocketColor", "Plate")
    group.inputs.new("NodeSocketFloat", "Wrap")
    group.inputs.new("NodeSocketFloat", "Blur")
    group.inputs.new("NodeSocketFloat", "Grain")
    group.inputs.new("NodeSocketFloat", "Exposure")
    group.outputs.new("NodeSocketColor", "Image")

    n_in = nodes.new("NodeGroupInput")
    n_out = nodes.new("NodeGroupOutput")
    n_blur = nodes.new("CompositorNodeBlur")
    n_mix_wrap = nodes.new("CompositorNodeMixRGB")
    n_alpha_over = nodes.new("CompositorNodeAlphaOver")
    n_exposure = nodes.new("CompositorNodeExposure")
    n_noise = nodes.new("CompositorNodeTexture")
    n_noise.texture = bpy.data.textures.new("ShotRigFast_GrainTex", "NOISE")
    n_mix_grain = nodes.new("CompositorNodeMixRGB")

    n_blur.filter_type = "FAST_GAUSS"
    n_mix_wrap.blend_type = "SCREEN"
    n_mix_grain.blend_type = "OVERLAY"
    n_mix_grain.inputs[0].default_value = 0.0

    links.new(n_in.outputs["Image"], n_blur.inputs["Image"])
    links.new(n_in.outputs["Image"], n_mix_wrap.inputs[1])
    links.new(n_blur.outputs["Image"], n_mix_wrap.inputs[2])
    links.new(n_in.outputs["Plate"], n_alpha_over.inputs[1])
    links.new(n_mix_wrap.outputs["Image"], n_alpha_over.inputs[2])
    links.new(n_alpha_over.outputs["Image"], n_exposure.inputs["Image"])
    links.new(n_exposure.outputs["Image"], n_mix_grain.inputs[1])
    links.new(n_noise.outputs["Color"], n_mix_grain.inputs[2])
    links.new(n_mix_grain.outputs["Image"], n_out.inputs["Image"])

    links.new(n_in.outputs["Wrap"], n_mix_wrap.inputs[0])
    links.new(n_in.outputs["Blur"], n_blur.inputs["Size"])
    links.new(n_in.outputs["Grain"], n_mix_grain.inputs[0])
    links.new(n_in.outputs["Exposure"], n_exposure.inputs["Exposure"])

    return group


def ensure_compositor_setup(scene: bpy.types.Scene, props) -> None:
    scene.use_nodes = True
    tree = scene.node_tree
    nodes = tree.nodes
    links = tree.links

    render_layers = nodes.get("Render Layers") or nodes.new("CompositorNodeRLayers")
    composite = nodes.get("Composite") or nodes.new("CompositorNodeComposite")
    view = nodes.get("Viewer") or nodes.new("CompositorNodeViewer")

    group_node = nodes.get("ShotRigFast_Comp")
    if group_node is None:
        group_node = nodes.new("CompositorNodeGroup")
        group_node.name = "ShotRigFast_Comp"
        group_node.node_tree = ensure_comp_group()

    image_node = nodes.get("ShotRigFast_Plate")
    if image_node is None:
        image_node = nodes.new("CompositorNodeImage")
        image_node.name = "ShotRigFast_Plate"

    if props.plate_image:
        image_node.image = props.plate_image

    group_node.inputs["Wrap"].default_value = props.wrap_amount
    group_node.inputs["Blur"].default_value = props.blur_match
    group_node.inputs["Grain"].default_value = props.grain_amount
    group_node.inputs["Exposure"].default_value = props.exposure_offset

    links.new(render_layers.outputs["Image"], group_node.inputs["Image"])
    links.new(image_node.outputs["Image"], group_node.inputs["Plate"])
    links.new(group_node.outputs["Image"], composite.inputs["Image"])
    links.new(group_node.outputs["Image"], view.inputs["Image"])
