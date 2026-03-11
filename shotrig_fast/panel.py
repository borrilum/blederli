"""UI panel for ShotRig Fast."""

from __future__ import annotations

import bpy


class SHOTRIGFAST_PT_panel(bpy.types.Panel):
    bl_label = "ShotRig Fast"
    bl_idname = "SHOTRIGFAST_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "VFX"

    def draw(self, context):
        layout = self.layout
        props = context.scene.shotrig_fast

        box = layout.box()
        box.label(text="Plate Input")
        box.prop(props, "plate_image")
        box.prop(props, "use_movie_clip_frame")
        box.label(text=f"Status: {props.status_text}")

        box = layout.box()
        box.label(text="Analyze Plate")
        box.operator("shotrig_fast.analyze_plate", icon="VIEWZOOM")
        col = box.column(align=True)
        col.label(text=f"Luma: {props.average_luminance:.3f}")
        col.label(text=f"Contrast: {props.contrast:.3f}")
        col.label(text=f"Saturation: {props.saturation:.3f}")
        col.label(text=f"Brightest: {props.brightest_quadrant}")
        col.label(text=f"Confidence: {props.analysis_confidence:.2f}")

        box = layout.box()
        box.label(text="Lighting Preset")
        box.prop(props, "inferred_preset", text="Inferred")
        box.prop(props, "preset_override", text="Override")
        box.prop(props, "direction_override")
        row = box.row(align=True)
        row.operator("shotrig_fast.flip_direction", icon="ARROW_LEFTRIGHT")
        row.operator("shotrig_fast.rebuild_all", icon="FILE_REFRESH")

        box = layout.box()
        box.label(text="Scene Setup")
        box.operator("shotrig_fast.generate_rig", icon="LIGHT_SUN")
        box.operator("shotrig_fast.create_shadow_catcher", icon="MESH_PLANE")
        row = box.row(align=True)
        op = row.operator("shotrig_fast.add_occluder", text="Occluder Cube", icon="CUBE")
        op.shape = "CUBE"
        op = row.operator("shotrig_fast.add_occluder", text="Occluder Plane", icon="MESH_PLANE")
        op.shape = "PLANE"

        box = layout.box()
        box.label(text="Quick Tweaks")
        box.prop(props, "key_strength")
        box.prop(props, "fill_strength")
        box.prop(props, "rim_strength")
        box.prop(props, "world_strength")
        box.prop(props, "shadow_softness")
        box.prop(props, "shadow_density")
        box.prop(props, "enable_rim")

        box = layout.box()
        box.label(text="Compositor")
        box.operator("shotrig_fast.setup_compositor", icon="NODETREE")
        box.prop(props, "wrap_amount")
        box.prop(props, "blur_match")
        box.prop(props, "grain_amount")
        box.prop(props, "exposure_offset")

        box = layout.box()
        box.label(text="Debug / Diagnostics")
        box.prop(props, "ambient_tint")
        box.label(text=f"Dir XY: {props.light_dir_x:.2f}, {props.light_dir_y:.2f}")
        box.operator("shotrig_fast.delete_generated", icon="TRASH")


CLASSES = (SHOTRIGFAST_PT_panel,)
