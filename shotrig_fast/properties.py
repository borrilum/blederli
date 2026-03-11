"""Property group for ShotRig Fast state and UI controls."""

from __future__ import annotations

import bpy


PRESET_ITEMS = [
    ("OVERCAST", "Overcast", "Soft overcast feel"),
    ("SUNNY", "Sunny", "Direct brighter sunlight"),
    ("SUNSET", "Sunset", "Warm key with cool fill"),
    ("INDOOR_SOFT", "Indoor Soft", "Gentle indoor setup"),
    ("NIGHT_STYLIZED", "Night Stylized", "Dark stylized rim-motivated look"),
]

DIRECTION_ITEMS = [
    ("AUTO", "Auto", "Use analyzed direction"),
    ("LEFT", "Left", "Force light from left"),
    ("RIGHT", "Right", "Force light from right"),
    ("FRONT", "Front", "Force light from front"),
    ("BACK", "Back", "Force light from back"),
]


def _update_lighting(self, context):
    if not context or not context.scene:
        return
    try:
        from .lighting import build_or_update_rig

        build_or_update_rig(context, self)
    except Exception:
        # Keep UI responsive even if rig is not yet generated.
        return


def _update_compositor(self, context):
    if not context or not context.scene:
        return
    try:
        from .compositor import ensure_compositor_setup

        ensure_compositor_setup(context.scene, self)
    except Exception:
        return


class ShotRigFastProperties(bpy.types.PropertyGroup):
    plate_image: bpy.props.PointerProperty(
        name="Reference Image",
        type=bpy.types.Image,
        description="Image used for plate analysis",
    )

    status_text: bpy.props.StringProperty(default="No image selected")

    average_luminance: bpy.props.FloatProperty(name="Luminance", default=0.0, min=0.0, max=1.0)
    contrast: bpy.props.FloatProperty(name="Contrast", default=0.0, min=0.0, max=1.0)
    saturation: bpy.props.FloatProperty(name="Saturation", default=0.0, min=0.0, max=1.0)
    ambient_tint: bpy.props.FloatVectorProperty(
        name="Ambient Tint",
        subtype="COLOR",
        size=3,
        min=0.0,
        max=1.0,
        default=(0.5, 0.5, 0.5),
    )
    brightest_quadrant: bpy.props.StringProperty(name="Brightest Quadrant", default="-")
    analysis_confidence: bpy.props.FloatProperty(name="Confidence", default=0.0, min=0.0, max=1.0)

    inferred_preset: bpy.props.EnumProperty(name="Inferred", items=PRESET_ITEMS, default="INDOOR_SOFT")
    preset_override: bpy.props.EnumProperty(
        name="Lighting Preset",
        items=PRESET_ITEMS,
        default="INDOOR_SOFT",
        update=_update_lighting,
    )

    light_dir_x: bpy.props.FloatProperty(default=0.5)
    light_dir_y: bpy.props.FloatProperty(default=0.7)
    direction_override: bpy.props.EnumProperty(name="Direction", items=DIRECTION_ITEMS, default="AUTO")

    key_strength: bpy.props.FloatProperty(name="Key", default=1.0, min=0.0, max=4.0, update=_update_lighting)
    fill_strength: bpy.props.FloatProperty(name="Fill", default=1.0, min=0.0, max=4.0, update=_update_lighting)
    rim_strength: bpy.props.FloatProperty(name="Rim", default=1.0, min=0.0, max=4.0, update=_update_lighting)
    world_strength: bpy.props.FloatProperty(name="World", default=1.0, min=0.0, max=4.0, update=_update_lighting)
    shadow_softness: bpy.props.FloatProperty(name="Shadow Softness", default=0.5, min=0.0, max=1.0, update=_update_lighting)
    shadow_density: bpy.props.FloatProperty(name="Shadow Density", default=0.75, min=0.0, max=1.0)

    wrap_amount: bpy.props.FloatProperty(name="Wrap", default=0.25, min=0.0, max=1.0, update=_update_compositor)
    blur_match: bpy.props.FloatProperty(name="Blur", default=1.0, min=0.0, max=12.0, update=_update_compositor)
    grain_amount: bpy.props.FloatProperty(name="Grain", default=0.05, min=0.0, max=1.0, update=_update_compositor)
    exposure_offset: bpy.props.FloatProperty(name="Exposure", default=0.0, min=-3.0, max=3.0, update=_update_compositor)

    enable_rim: bpy.props.BoolProperty(name="Enable Rim", default=True, update=_update_lighting)
    use_movie_clip_frame: bpy.props.BoolProperty(name="Use Movie Clip (future)", default=False)
