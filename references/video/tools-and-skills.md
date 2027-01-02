# Video Tool, Skill & Provider Routing

## Discover before choosing

Inspect the current host's tools/connectors and installed project tooling. Prefer a sufficient connected capability or existing local renderer; use browser workflows only when purpose-built interfaces cannot complete the task. Skill files describe workflows, not installed engines, model entitlement, or account access. Inspect only the specific skill needed; do not scan a global skill directory.

Use the bundled [video-production skill](../../agents-skills/skills/video-production/SKILL.md) for end-to-end production, and [source-grounded explainer skill](../../agents-skills/skills/source-grounded-explainer/SKILL.md) for source-to-script work. These remain self-contained when installed in another host.

## Capability routes

| Capability | Candidate path and verification |
| --- | --- |
| Source understanding/story | Teacher, Copywriting, and Content role contracts; file/document tools and primary sources as needed. No provider account is required merely to draft a script. |
| Brand assets/diagrams | Existing project assets and Graphics/UI guidance; SVG/HTML composition or a native image-generation/editing tool when illustration is needed. Preserve exact product text/UI through real captures or composited overlays rather than relying on generated text. |
| Original 2D/3D assets | Native image generation/editing for illustrations and 3D-style stills; installed Blender, existing Three.js scenes, or an authorized scene/model service for editable 3D and animation. Follow the [VoiceStudio/original-assets workflow](../../agents-skills/skills/video-production/references/voicestudio-and-original-visuals.md); preserve exact overlays and distinguish raster styling from actual geometry. |
| Real product capture | Authorized supplied footage or browser/device capture of the actual requested build. Check privacy, viewport, loading state, and readable source resolution. |
| Animated layouts/explainers | An installed code-based renderer such as Remotion or HyperFrames, an existing editor, or a connected design timeline/export tool. Verify installed CLI/config/API contracts and applicable license before adopting a renderer. For generic lightweight motion and audio/caption workflows, use the [lightweight video reference](../../agents-skills/skills/video-production/references/lightweight-video-workflow.md). HyperFrames product-demo details come from the [product-demo reference](../content/hyperframes-product-demo-videos.md), checked against the actual engine. |
| Generated clips | Discover an available video-generation service/model, including connected Figma/Weave tools when exposed. Inspect its current input schema, cost, duration/aspect constraints, reference inputs, job/polling contract, and output retention. A model name in a skill does not establish availability. |
| Narration/dialogue/music | Prefer a suitable, already installed VoiceStudio for synthesized narration, using its verified CLI/backend and a listened-to audition; follow the [VoiceStudio workflow](../../agents-skills/skills/video-production/references/voicestudio-and-original-visuals.md). The [lightweight video route](../../agents-skills/skills/video-production/references/lightweight-video-workflow.md) also covers optional Edge TTS and Whisper and local manually verified cue sheets. User recording, licensed assets, or an authorized provider such as ElevenLabs can fit another brief or an agreed fallback. Verify voice/language support, consent, pricing, usage rights, and output format. Local skills named `elevenlabs-tts` or `ai-video-generation` are optional examples; read them only if present and applicable, and verify any external CLI/provider prerequisite before use. |
| Assembly/conversion/probe | Existing editor or installed FFmpeg/ffprobe; confirm executable availability and required codecs. Probe media metadata and inspect final playback; metadata alone cannot establish readable text or correct meaning. |

When Figma/Weave tools are available, read their current tool descriptions: model discovery/input inspection precedes a model run, published workflows require their own input contract, and design timeline export requires the actual file/frame/session contract. Poll only using the returned job identifiers. Do not invent endpoints or assume a generic generation tool can render a design timeline.

## Provider and budget record

For each paid/external service, retain the selected capability/provider/model, input/assets, accepted budget, estimated cost if available, current output limits, authorization coverage, job identity, and final status. Ask only for a consequential missing budget/data-processing decision; a general request to produce a video does not authorize unrelated subscriptions or publication. Preserve private inputs in approved storage and avoid exposing credentials or private signed URLs.

Bound attempts and concurrency to the actual task budget and provider limits. On timeout, query the submitted job before resubmitting. Do not claim a generated clip, voice, license, or successful render from an unexecuted command or queued job. If tools are unavailable, deliver the useful script/storyboard/source package and mark final media incomplete with the missing prerequisite.

## Render QA

- Check final container, video/audio streams, duration, dimensions/aspect, frame rate, and expected audio presence. With installed ffprobe, a bounded metadata query is `ffprobe -v error -show_entries format=duration:stream=codec_type,codec_name,width,height,r_frame_rate -of json OUTPUT_FILE`.
- Inspect opening, closing, representative middle scenes, transitions, and any scene with small text/diagrams; play audio to check pronunciation, clipping, pacing, and synchronization.
- Verify captions against the final narration, including names, numbers, punctuation, timing, contrast, and safe areas. Match visual actions to instructions and source claims.
- Confirm output links/files are usable, label expiring provider links, and supply a persistent local artifact when the tool/host supports it. Respect the host's media preview and remote-URL restrictions.

## Maintained primary documentation

Verify task-time interfaces and entitlements rather than pinning versions or model IDs in this library:

- [Remotion rendering](https://www.remotion.dev/docs/render) and [caption workflows](https://www.remotion.dev/docs/captions).
- [FFmpeg documentation](https://ffmpeg.org/documentation.html) and [ffprobe metadata inspection](https://ffmpeg.org/ffprobe.html).
- [ElevenLabs text-to-speech documentation](https://elevenlabs.io/docs/overview/capabilities/text-to-speech).

These links establish discovery routes, not installed or end-to-end-tested integrations.
