"""Light rig construction/update helpers."""

from __future__ import annotations

import bpy
from mathutils import Vector

from .utils import LIGHT_NAMES, get_or_create_rig_root, ensure_collection


PRESET_CONFIG = {
    "OVERCAST": {
        "key_energy": 700.0,
        "fill_energy": 350.0,
        "rim_energy": 120.0,
        "world_color": (0.62, 0.67, 0.73),
        "world_strength": 0.8,
        "key_angle": 1.2,
    },
    "SUNNY": {
        "key_energy": 2000.0,
        "fill_energy": 420.0,
        "rim_energy": 260.0,
        "world_color": (0.70, 0.75, 0.80),
        "world_strength": 1.0,
        "key_angle": 0.2,
    },
    "SUNSET": {
        "key_energy": 1100.0,
        "fill_energy": 280.0,
        "rim_energy": 320.0,
        "world_color": (0.45, 0.52, 0.66),
        "world_strength": 0.65,
        "key_angle": 0.9,
    },
    "INDOOR_SOFT": {
        "key_energy": 900.0,
        "fill_energy": 520.0,
        "rim_energy": 160.0,
        "world_color": (0.60, 0.58, 0.56),
        "world_strength": 0.55,
        "key_angle": 1.0,
    },
    "NIGHT_STYLIZED": {
        "key_energy": 350.0,
        "fill_energy": 110.0,
        "rim_energy": 600.0,
        "world_color": (0.10, 0.14, 0.24),
        "world_strength": 0.16,
        "key_angle": 0.45,
    },
}


def _get_or_create_light(name: str, light_type: str = "AREA") -> bpy.types.Object:
    obj = bpy.data.objects.get(name)
    if obj and obj.type == "LIGHT":
        return obj

    light_data = bpy.data.lights.new(name=name, type=light_type)
    obj = bpy.data.objects.new(name, light_data)
    return obj


def _ensure_world(scene: bpy.types.Scene) -> bpy.types.World:
    if scene.world is None:
        scene.world = bpy.data.worlds.new("ShotRigFast_World")
    world = scene.world
    world.use_nodes = True
    return world


def _set_world_tint(scene: bpy.types.Scene, color: tuple[float, float, float], strength: float) -> None:
    world = _ensure_world(scene)
    nodes = world.node_tree.nodes
    links = world.node_tree.links

    bg = nodes.get("Background")
    out = nodes.get("World Output")
    if bg is None:
        bg = nodes.new("ShaderNodeBackground")
    if out is None:
        out = nodes.new("ShaderNodeOutputWorld")

    bg.inputs[0].default_value = (*color, 1.0)
    bg.inputs[1].default_value = strength

    if not bg.outputs[0].is_linked:
        links.new(bg.outputs[0], out.inputs[0])


def build_or_update_rig(context: bpy.types.Context, props) -> None:
    """Create/update light rig from current properties."""
    scene = context.scene
    conf = PRESET_CONFIG.get(props.preset_override, PRESET_CONFIG["INDOOR_SOFT"])
    col = ensure_collection(context)
    root = get_or_create_rig_root(context)
    light_dir = Vector((props.light_dir_x, props.light_dir_y, 1.0)).normalized()

    key = _get_or_create_light(LIGHT_NAMES["key"], "SUN")
    fill = _get_or_create_light(LIGHT_NAMES["fill"], "AREA")
    rim = _get_or_create_light(LIGHT_NAMES["rim"], "AREA")

    for obj in (key, fill, rim):
        if obj.name not in col.objects:
            col.objects.link(obj)
        obj.parent = root

    key.location = root.location - (light_dir * 6.0)
    key.rotation_euler = light_dir.to_track_quat("-Z", "Y").to_euler()
    key.data.energy = conf["key_energy"] * props.key_strength
    key.data.angle = conf["key_angle"] + (props.shadow_softness * 0.1)

    fill_vec = Vector((-light_dir.x * 0.8, -light_dir.y * 0.8, 0.8)).normalized()
    fill.location = root.location - (fill_vec * 4.0)
    fill.rotation_euler = fill_vec.to_track_quat("-Z", "Y").to_euler()
    fill.data.energy = conf["fill_energy"] * props.fill_strength
    fill.data.shape = "RECTANGLE"
    fill.data.size = 3.0

    rim_vec = Vector((light_dir.x * 0.8, light_dir.y * 0.8, 0.2)).normalized()
    rim.location = root.location + (rim_vec * 3.0)
    rim.rotation_euler = rim_vec.to_track_quat("-Z", "Y").to_euler()
    rim.data.energy = (conf["rim_energy"] * props.rim_strength) if props.enable_rim else 0.0
    rim.data.color = (0.55, 0.65, 1.0) if props.preset_override == "NIGHT_STYLIZED" else (1.0, 1.0, 1.0)
    rim.hide_viewport = not props.enable_rim
    rim.hide_render = not props.enable_rim

    _set_world_tint(scene, conf["world_color"], conf["world_strength"] * props.world_strength)
