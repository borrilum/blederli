"""Operators for ShotRig Fast actions."""

from __future__ import annotations

import bpy

from .analysis import analyze_image
from .compositor import ensure_compositor_setup
from .lighting import build_or_update_rig
from .utils import SHADOW_CATCHER_NAME, ensure_collection, ensure_cycles, remove_generated_objects, status_set


def _apply_direction_override(props) -> None:
    override = props.direction_override
    if override == "LEFT":
        props.light_dir_x, props.light_dir_y = -0.8, 0.4
    elif override == "RIGHT":
        props.light_dir_x, props.light_dir_y = 0.8, 0.4
    elif override == "FRONT":
        props.light_dir_x, props.light_dir_y = 0.0, -1.0
    elif override == "BACK":
        props.light_dir_x, props.light_dir_y = 0.0, 1.0


class SHOTRIGFAST_OT_analyze_plate(bpy.types.Operator):
    bl_idname = "shotrig_fast.analyze_plate"
    bl_label = "Analyze Plate"
    bl_description = "Analyze selected reference image and estimate practical lighting values"

    def execute(self, context):
        props = context.scene.shotrig_fast
        image = props.plate_image
        if image is None:
            self.report({"ERROR"}, "No reference image selected.")
            status_set(context.scene, "No image selected")
            return {"CANCELLED"}

        try:
            result = analyze_image(image)
        except Exception as exc:
            self.report({"ERROR"}, f"Analysis failed: {exc}")
            status_set(context.scene, f"Analysis failed: {exc}")
            return {"CANCELLED"}

        props.average_luminance = result.average_luminance
        props.contrast = result.contrast
        props.saturation = result.saturation
        props.ambient_tint = (result.average_r, result.average_g, result.average_b)
        props.brightest_quadrant = result.brightest_quadrant
        props.light_dir_x = result.light_dir_x
        props.light_dir_y = result.light_dir_y
        props.analysis_confidence = result.confidence
        props.inferred_preset = result.preset

        if result.confidence >= 0.6:
            props.preset_override = result.preset

        _apply_direction_override(props)
        status_set(context.scene, "Analysis complete")
        self.report({"INFO"}, "Plate analyzed. You can now generate the setup.")
        return {"FINISHED"}


class SHOTRIGFAST_OT_generate_rig(bpy.types.Operator):
    bl_idname = "shotrig_fast.generate_rig"
    bl_label = "Generate / Update Rig"

    def execute(self, context):
        props = context.scene.shotrig_fast
        _apply_direction_override(props)
        try:
            build_or_update_rig(context, props)
            status_set(context.scene, "Setup generated")
        except Exception as exc:
            self.report({"ERROR"}, f"Could not build rig: {exc}")
            return {"CANCELLED"}
        self.report({"INFO"}, "Lighting rig generated/updated.")
        return {"FINISHED"}


class SHOTRIGFAST_OT_flip_direction(bpy.types.Operator):
    bl_idname = "shotrig_fast.flip_direction"
    bl_label = "Flip Light Direction"

    def execute(self, context):
        props = context.scene.shotrig_fast
        props.light_dir_x *= -1.0
        build_or_update_rig(context, props)
        self.report({"INFO"}, "Light direction flipped.")
        return {"FINISHED"}


class SHOTRIGFAST_OT_create_shadow_catcher(bpy.types.Operator):
    bl_idname = "shotrig_fast.create_shadow_catcher"
    bl_label = "Create Shadow Catcher"

    def execute(self, context):
        scene = context.scene
        props = scene.shotrig_fast

        ok_cycles, msg = ensure_cycles(scene)
        if not ok_cycles:
            self.report({"WARNING"}, msg)

        catcher = bpy.data.objects.get(SHADOW_CATCHER_NAME)
        if catcher is None:
            bpy.ops.object.select_all(action="DESELECT")
            bpy.ops.mesh.primitive_plane_add(size=8.0, location=(0.0, 0.0, 0.0))
            catcher = context.active_object
            catcher.name = SHADOW_CATCHER_NAME
            col = ensure_collection(context)
            if catcher.name not in col.objects:
                col.objects.link(catcher)

        catcher.location = (0.0, 0.0, 0.0)
        catcher.scale = (4.0, 4.0, 1.0)
        catcher.is_shadow_catcher = True
        catcher.visible_glossy = False
        catcher.visible_transmission = False

        if not catcher.data.materials:
            mat = bpy.data.materials.new("ShotRigFast_ShadowMat")
            mat.use_nodes = True
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            if bsdf:
                bsdf.inputs["Base Color"].default_value = (0.5, 0.5, 0.5, 1.0)
                bsdf.inputs["Alpha"].default_value = props.shadow_density
            catcher.data.materials.append(mat)

        status_set(scene, "Shadow catcher ready")
        self.report({"INFO"}, "Shadow catcher created/updated.")
        return {"FINISHED"}


class SHOTRIGFAST_OT_add_occluder(bpy.types.Operator):
    bl_idname = "shotrig_fast.add_occluder"
    bl_label = "Add Occlusion Helper"

    shape: bpy.props.EnumProperty(
        name="Shape",
        items=[("CUBE", "Cube", ""), ("PLANE", "Plane", "")],
        default="CUBE",
    )

    def execute(self, context):
        col = ensure_collection(context)
        base_name = "ShotRigFast_Occluder"
        index = len([o for o in bpy.data.objects if o.name.startswith(base_name)]) + 1

        bpy.ops.object.select_all(action="DESELECT")
        if self.shape == "CUBE":
            bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0, 0, 1))
        else:
            bpy.ops.mesh.primitive_plane_add(size=2.0, location=(0, 0, 1))

        obj = context.active_object
        obj.name = f"{base_name}_{index:02d}"
        if obj.name not in col.objects:
            col.objects.link(obj)

        self.report({"INFO"}, f"Added occluder: {obj.name}")
        return {"FINISHED"}


class SHOTRIGFAST_OT_setup_compositor(bpy.types.Operator):
    bl_idname = "shotrig_fast.setup_compositor"
    bl_label = "Setup Compositor"

    def execute(self, context):
        props = context.scene.shotrig_fast
        try:
            ensure_compositor_setup(context.scene, props)
        except Exception as exc:
            self.report({"ERROR"}, f"Compositor setup failed: {exc}")
            return {"CANCELLED"}
        self.report({"INFO"}, "Compositor setup created/updated.")
        return {"FINISHED"}


class SHOTRIGFAST_OT_delete_generated(bpy.types.Operator):
    bl_idname = "shotrig_fast.delete_generated"
    bl_label = "Delete Generated Setup"

    def execute(self, context):
        removed = remove_generated_objects()
        status_set(context.scene, "Generated setup deleted")
        self.report({"INFO"}, f"Removed {removed} generated objects.")
        return {"FINISHED"}


class SHOTRIGFAST_OT_rebuild_all(bpy.types.Operator):
    bl_idname = "shotrig_fast.rebuild_all"
    bl_label = "Rebuild Rig"

    def execute(self, context):
        props = context.scene.shotrig_fast
        remove_generated_objects()
        build_or_update_rig(context, props)
        self.report({"INFO"}, "Rig rebuilt.")
        return {"FINISHED"}


CLASSES = (
    SHOTRIGFAST_OT_analyze_plate,
    SHOTRIGFAST_OT_generate_rig,
    SHOTRIGFAST_OT_flip_direction,
    SHOTRIGFAST_OT_create_shadow_catcher,
    SHOTRIGFAST_OT_add_occluder,
    SHOTRIGFAST_OT_setup_compositor,
    SHOTRIGFAST_OT_delete_generated,
    SHOTRIGFAST_OT_rebuild_all,
)
