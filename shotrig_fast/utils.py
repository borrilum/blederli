"""Utility helpers for ShotRig Fast.

Small shared helpers live here so operators stay focused on user actions.
"""

from __future__ import annotations

from typing import Iterable

import bpy

RIG_COLLECTION_NAME = "ShotRigFast_Generated"
RIG_EMPTY_NAME = "ShotRigFast_RigRoot"
SHADOW_CATCHER_NAME = "ShotRigFast_ShadowCatcher"
LIGHT_NAMES = {
    "key": "ShotRigFast_Key",
    "fill": "ShotRigFast_Fill",
    "rim": "ShotRigFast_Rim",
}
COMP_NODE_TREE_NAME = "ShotRigFast_CompGroup"
OCCLUSION_PREFIX = "ShotRigFast_Occluder"


def ensure_collection(context: bpy.types.Context) -> bpy.types.Collection:
    """Create or fetch the dedicated generated collection."""
    collection = bpy.data.collections.get(RIG_COLLECTION_NAME)
    if collection is None:
        collection = bpy.data.collections.new(RIG_COLLECTION_NAME)
        context.scene.collection.children.link(collection)
    return collection


def get_or_create_rig_root(context: bpy.types.Context) -> bpy.types.Object:
    """Return a central empty used as parent and orientation target."""
    root = bpy.data.objects.get(RIG_EMPTY_NAME)
    if root is None:
        root = bpy.data.objects.new(RIG_EMPTY_NAME, None)
        root.empty_display_type = "PLAIN_AXES"
        root.location = (0.0, 0.0, 1.5)
        ensure_collection(context).objects.link(root)
    return root


def link_object_once(obj: bpy.types.Object, collection: bpy.types.Collection) -> None:
    """Safely link an object without creating duplicate links."""
    if obj.name not in collection.objects:
        collection.objects.link(obj)


def remove_generated_objects() -> int:
    """Delete generated ShotRig objects and return removed count."""
    to_remove: list[bpy.types.Object] = []
    for obj in bpy.data.objects:
        name = obj.name
        if (
            name.startswith("ShotRigFast_")
            or name in LIGHT_NAMES.values()
            or name == SHADOW_CATCHER_NAME
        ):
            to_remove.append(obj)

    for obj in to_remove:
        bpy.data.objects.remove(obj, do_unlink=True)

    col = bpy.data.collections.get(RIG_COLLECTION_NAME)
    if col is not None and not col.objects:
        bpy.data.collections.remove(col)

    return len(to_remove)


def ensure_cycles(scene: bpy.types.Scene) -> tuple[bool, str]:
    """Cycles is required for proper shadow-catcher behavior."""
    if scene.render.engine != "CYCLES":
        return False, "Switch render engine to Cycles for shadow catcher support."
    return True, ""


def iter_generated_lights() -> Iterable[bpy.types.Object]:
    """Yield generated light objects if they exist."""
    for light_name in LIGHT_NAMES.values():
        obj = bpy.data.objects.get(light_name)
        if obj and obj.type == "LIGHT":
            yield obj


def status_set(scene: bpy.types.Scene, message: str) -> None:
    """Store readable status message shown in panel."""
    props = scene.shotrig_fast
    props.status_text = message
