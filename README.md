# ShotRig Fast (Blender 4.2+)

ShotRig Fast is a beginner-friendly Blender add-on for quickly building believable lighting and compositing prep for inserting a 3D character into live-action footage.

## What it does

- Analyzes a selected reference image plate using lightweight heuristics.
- Estimates practical values:
  - average brightness (luminance)
  - contrast
  - saturation
  - ambient RGB tint
  - brightest quadrant (for rough light direction)
  - inferred preset classification + confidence
- Generates a fast rig:
  - world tint/ambient
  - key, fill, optional rim light
  - shadow catcher setup for Cycles
  - optional simple occlusion helper objects
  - basic compositor node setup with easy controls

## Design goals

- Fast believable look over physical perfection.
- Beginner-friendly and easy to tweak.
- No ML, no internet calls, no paid tools.
- Blender API + Python standard library only.

## Installation

1. Zip the `shotrig_fast` folder (the folder containing `__init__.py`).
2. In Blender: **Edit > Preferences > Add-ons > Install...**
3. Choose the zip file and enable **ShotRig Fast**.
4. Open **View3D > Sidebar > VFX > ShotRig Fast**.

## Basic workflow

1. Load your footage/reference frame and choose the image in **Plate Input**.
2. Place/animate your character.
3. Click **Analyze Plate**.
4. Click **Generate / Update Rig**.
5. Click **Create Shadow Catcher**.
6. Click **Setup Compositor**.
7. Use **Quick Tweaks** sliders for final polish.
8. Export character + shadow passes for finishing in AE/Premiere.

## Panel sections

- Plate Input
- Analyze Plate
- Lighting Preset
- Scene Setup
- Quick Tweaks
- Compositor
- Debug / Diagnostics

## Notes and API assumptions

- Shadow catcher behavior requires Cycles. The add-on warns if not in Cycles.
- Movie clip current-frame sampling is a placeholder toggle for future support; analysis currently uses selected image datablock.
- Classification uses rule-based heuristics and defaults to a safe preset when confidence is weak.

## How to test quickly

1. Enable add-on and confirm panel is visible.
2. Pick an image and run Analyze Plate.
3. Check analysis values update in UI.
4. Generate rig and verify key/fill/rim + world change.
5. Create shadow catcher and verify object named `ShotRigFast_ShadowCatcher`.
6. Setup compositor and verify `ShotRigFast_Comp` group node appears.
7. Move quick sliders and confirm rig/nodes update.
8. Use Rebuild and Delete buttons to verify safe regeneration.

## Future TODO

- Implement true movie clip frame sampling from active Movie Clip Editor source.
- Add optional active-object-aware shadow catcher placement.
- Improve non-destructive node linking checks to avoid duplicate links.
- Add optional pass setup presets (combined/alpha/shadow/AO convenience).
- Add per-preset helper tooltips and mini docs inside the UI.
