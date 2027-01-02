# VoiceStudio Narration and Original Visual Assets

Load for VoiceStudio narration, natural speech direction, or original 2D/3D visual production.

## VoiceStudio route

Prefer a suitable, already installed VoiceStudio for synthesized narration unless the user selects another voice/tool or the brief calls for recorded speech. Discover `voicestudio` on PATH and inspect its current `--help`, `speak --help`, and `status --json` before use. For a no-heavy-editor workflow, see the [lightweight video workflow](lightweight-video-workflow.md) for alternative narration adapters; do not install a heavyweight backend just to satisfy this default. Installation alone does not establish a running backend, usable voice, downloaded model, or suitable audio quality.

On Linux, if AppImage mounting fails because FUSE is unavailable, the supported fallback is `voicestudio --appimage-extract-and-run --help`. Insert `--appimage-extract-and-run` before subsequent commands when needed. Extraction consumes temporary disk space; reuse an existing working backend rather than repeatedly extracting or starting competing instances. Keep host paths and selected private voice IDs in local configuration, outside public instructions.

Inspect `voices list --help`, `engines --help`, and `models --help`, then query the available voices and ready engines using the installed interface. Check model licenses and hardware/memory requirements before selecting an engine. Do not silently download a large model or change the user's backend connection. Reuse existing task authorization and ask only if a consequential missing resource or processing decision remains. For a stopped backend, inspect the installed startup/connection guidance; use the existing desktop app or a verified backend address. Do not invent an API endpoint or change shared-listening settings to obtain access.

The verified CLI shape is:

```sh
voicestudio speak --voice VOICE_NAME_OR_ID --text-file narration.txt -o narration.wav
```

Replace the example inputs with actual discovered values. Inspect current help for `--engine`, `--language`, `--speed`, `--seed`, and `--instruct`; engine support can differ. Use `--url` only with a verified intended backend. Keep credentials out of commands and reports, and avoid overwriting accepted takes. Validate the returned file and actual duration before assembly. Record voice/engine/settings and take IDs for continuity.

See the maintained [VoiceStudio installation and terminal guide](https://github.com/debpalash/VoiceStudio/blob/main/docs/install/script.md) for interface discovery; installed help governs the actual host. A successful help/status check is not a successful synthesis test.

## Natural narration

Write for speech: short conversational sentences, contractions where appropriate, clear transitions, and meaningful pauses. Specify audience, accent/language, conversational tone, emphasis, and pronunciations without forcing theatrical delivery. Use only controls supported by the chosen engine; do not assume SSML or emotion tags work everywhere.

Generate a short representative audition containing a name/number, a question, and a sentence transition. Listen for robotic cadence, exaggerated breathiness, mispronunciation, clipping, and awkward pauses; adjust the script, voice, or supported settings before full synthesis. Compare a small number of voices only when needed. A useful preview need not become a mandatory user approval pause.

Keep the selected voice consistent, synthesize meaningful sections, and inspect joins and the final mix. Measure actual speech length and retime scenes/captions to it. Do not stretch narration unnaturally to hit the runtime. If audio playback/listening cannot be checked, say so; waveform/metadata checks cannot establish natural delivery. If VoiceStudio is unavailable, report the exact blocker and propose a suitable available alternative. Mechanical system TTS may serve as a labeled timing scratch track; using it as final narration requires the user's acceptance.

## Original 2D and 3D assets

Choose visual media by what explains the scene: original 2D illustrations, vector diagrams, character art, cutouts, motion graphics, generated stills/clips, 3D scenes, or real product footage. Educational and creative videos should actively consider original artwork rather than defaulting to webpage screenshots or text cards. Do not require both 2D and 3D for every video.

- **2D:** use an available native image-generation/editing tool for illustration, or deterministic SVG/vector/code tools for precise diagrams. Retain continuity references; composite exact text, charts, and logos separately.
- **3D-style stills:** use image generation when a rendered-looking image is sufficient. Label these as raster illustrations, not editable 3D geometry.
- **Editable or animated 3D:** discover an installed renderer such as Blender, an existing Three.js scene, or an authorized service with actual model/scene export. Verify mesh/material/rig/camera support and render a representative frame before expensive animation. Preserve scene/project files when editability is requested.
- **Motion:** select meaningful object/camera animation, layered compositing, or supported image-to-video generation. A pan across a still is not evidence of a rigged character or a rendered 3D animation.

Maintain a compact visual bible covering palette, character identity, proportions, materials, lighting, camera, and aspect. Track asset provenance and inspect anatomy, geometry, continuity, and legibility. Actual product behavior still requires real captures or supplied footage; original illustrations explain concepts without establishing working UI or real events. Keep generated assets and model caches in the task's project/output storage, outside the instruction library.
