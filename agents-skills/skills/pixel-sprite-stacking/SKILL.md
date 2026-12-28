---
name: pixel-sprite-stacking
description: >-
  Create and validate rotatable pixel-art props, vehicles, turntables or game assets using layered sprites or orthographic views. Use for requested fake-3D pixel art; not accurate CAD, realistic 3D models, or normal interface illustrations.
---

# Pixel sprite stacking (Sprite Stacking-inspired)

Choose the target renderer, closest viewing scale, object orientation, palette, pivot and animation requirements. A stack is a 2.5D image representation, not a true solid model or physical simulation.

- Reuse an approved slice strip when present; otherwise design consistent top, side, front and rear orthographic views sharing dimensions, alignment, crisp edges and a single palette. Author at native pixel resolution and preserve transparency. Verify every input view before reconstructing.
- Build flat horizontal layers from a simple volume or intersecting silhouettes and inspect each slice. Silhouette reconstruction cannot recover hidden cavities or internal structures; manually correct visible geometry or label it approximate. Preserve layer order and pivot. Do not hallucinate functional mechanics.
- Render ground-to-top with a common rotation, a foreshortened camera projection, and a fixed vertical offset. Use nearest-neighbor filtering and integer scaling where possible. Integrate into the project's actual renderer and sorting rules; do not create a second canvas loop.
- Test four cardinal views, diagonal angles, full turntable, consistent pivot, silhouette, transparency and clipping. For an interactive demo, test keyboard/touch controls and motion fallback in the target engine. Export source views, slice strip and measured preview or direction sprites if requested.
- Inspect the actual result before delivery. Do not promise the upstream viewer or game mode is present unless tested.

Example: an original toy taxi for a playful landing page, or a fictional park map prop. Use local Canvas/Python or existing asset tooling; external sprite creator/slicer, runtime dependencies and game assets are not bundled or installed.
