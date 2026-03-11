"""ShotRig Fast Blender add-on.

Beginner-friendly helpers for quickly creating believable shot lighting and comp prep.
"""

from __future__ import annotations

import bpy

from .operators import CLASSES as OP_CLASSES
from .panel import CLASSES as PANEL_CLASSES
from .properties import ShotRigFastProperties

bl_info = {
    "name": "ShotRig Fast",
    "author": "OpenAI Codex",
    "version": (0, 1, 0),
    "blender": (4, 2, 0),
    "location": "View3D > Sidebar > VFX > ShotRig Fast",
    "description": "Quickly analyze a plate and build a believable lighting/comp starter setup",
    "warning": "",
    "doc_url": "",
    "category": "Lighting",
}

CLASSES = (ShotRigFastProperties, *OP_CLASSES, *PANEL_CLASSES)


def register():
    for cls in CLASSES:
        bpy.utils.register_class(cls)
    bpy.types.Scene.shotrig_fast = bpy.props.PointerProperty(type=ShotRigFastProperties)


def unregister():
    del bpy.types.Scene.shotrig_fast
    for cls in reversed(CLASSES):
        bpy.utils.unregister_class(cls)
