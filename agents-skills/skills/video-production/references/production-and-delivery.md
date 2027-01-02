# Audio, Editing, Captions, Render Operations & Delivery

Load for narration/dialogue, sound, timeline assembly, captions/localization, multi-service jobs, export variants, or production QA.

## Narration and sound

For synthesized narration, prefer a suitable, already installed VoiceStudio and follow the [VoiceStudio and original visuals workflow](voicestudio-and-original-visuals.md). Audition and listen to a representative passage before full synthesis; verify natural cadence and pronunciation. Report an unavailable backend/voice/model precisely and agree on an appropriate fallback when needed. Keep mechanical system speech as a labeled scratch track unless accepted for final delivery.

For a portable workflow, use the [lightweight video route](lightweight-video-workflow.md) for optional Edge TTS or Whisper, human-checked phrase cues, and CLI assembly; do not install a heavy speech or editing stack just to follow this reference.

Choose user recording, a licensed stock voice, or an available authorized synthesis service based on the brief. Record speaker/voice identity, language/accent, pronunciation, pace, intended emotion, and consistent settings. For long narration, split at meaningful sentences/sections while preserving context and stable speaker settings; check joins and pronunciation before mixing.

Measure actual audio duration before locking the timeline. Remove accidental silences or clipping, balance speech intelligibility against music/effects, and inspect the final mix at a normal listening level. Set loudness/peak/export targets from the destination's current requirements and the task brief rather than imposing a universal numeric target. Do not claim a professional loudness measurement without a tool result.

Use music/effects to support the story and preserve speech clarity. When available, use the host's Sound generation capability by default for original music unless the task establishes another authorized method; never fetch or reconstruct protected music, including recognizable melodies or instrumental passages. Record their provenance and permitted usage; generation does not automatically establish a license. Voice cloning, an identifiable speaker/likeness, or a testimonial requires the applicable permission; do not invent consent or endorsements.

## Editing and timing

- Check the whole video for multiple relevant shots/evolving states, and align important number/percentage reveals and diagram actions to the actual speech. Review the moments before and after each cue; moving an unrelated background does not establish that the explanation is visually synchronized.
- Assemble from stable scene/asset IDs. Keep audio/video tracks, captions, and overlays tied to the actual timeline; avoid inconsistent floating-point/frame rounding across exports.
- Preserve readable holds for important labels and enough time to understand diagrams/actions. Trim repetition before accelerating speech beyond comprehension.
- Use transitions to explain a change of state, place, time, or topic. Check that edits do not imply unsupported chronology, product behavior, or causality.
- Keep dialogue/visual continuity, music fades, audio joins, and motion consistent. Inspect the final first/last frames and all changed scene boundaries.
- Produce a preview at a lower cost when useful, then export the requested quality. Verify the actual final file; preview success does not establish final-export success.

## Captions, transcripts and localization

Derive captions from the final narration or a corrected transcript. Check names, numbers, units, punctuation, speaker changes, timing, and readable segmentation. Distinguish translated subtitles from dubbing: both require meaning checks, while dubbing also changes spoken timing and may require scene/caption retiming.

Keep a canonical transcript and per-language variants when requested. Preserve factual qualifications and approved legal/brand text during translation; do not silently localize currency, metrics, names, or claims into different facts. Allow for text expansion and different scripts; inspect captions in the actual output aspect.

Choose burned-in captions, sidecar SRT/VTT, a clean master, audio description, chapter markers, or transcript according to the task and destination. Provide a useful text equivalent for visual-only essential instruction. Do not promise these variants if they were not produced.

## Multi-service job control

Use a lightweight job ledger when multiple asynchronous/provider jobs are involved:

| Record | Required meaning |
| --- | --- |
| Job/scene/asset ID | Stable relationship between requested capability, input revision, and intended scene. |
| Provider/model or local engine | Actual selected tool and relevant task-time contract. |
| Inputs and privacy/rights scope | Authorized assets, references, and processing destination without exposing credentials. |
| Budget and estimate | Accepted limit and estimate where available; distinguish estimate from billed cost. |
| Provider job ID and state | Submitted/running/succeeded/failed/cancelled/unknown with timestamps when useful. |
| Output reference and inspection | Returned asset, retention/expiry, selected revision, and QA result. |
| Retry/reuse decision | Reconciled state, reason, remaining budget, and whether an existing successful output can be reused. |

Reuse valid accepted authorization. Before paid work beyond that scope, surface the changed cost/input/processing decision. Bound concurrency and attempts by provider limits and task budget. A timeout is an unknown job outcome; query the recorded job before resubmitting. Preserve successful assets and rerender only affected scenes where the selected engine/workflow supports it.

Inspect local manifests, tool versions, memory/disk needs, asset sizes, duration, frame count, and expected outputs before a large render. Use proxies/previews and bounded parallel work where justified. Record comparable measurements before claiming a speedup; do not choose a new rendering stack merely to save an unmeasured amount of time.

## Export and QA matrix

Set output dimensions/aspect, duration tolerance, frame rate, container/codec, audio, captions, and file-size constraints from the brief and verified destination requirements. Check each requested variant; a wide master is not proof that portrait text is readable.

| Check | Evidence |
| --- | --- |
| File/stream validity | Final file exists, media probe succeeds, required streams/settings are present, and the file decodes/plays. |
| Visual quality | Opening/closing, representative scenes, transitions, diagrams/small text, and all materially changed areas inspected. |
| Audio | Speech intelligible, names pronounced correctly, joins/music balanced, sync and intended channel layout checked. |
| Captions/localization | Final transcript match, timing, segmentation, safe areas, script/translation fidelity. |
| Content fidelity | Source claims/conditions, product actions, brand copy, and illustration/reconstruction labels preserved. |
| Deliverables | Playable final media, requested variants, useful editable project/source, captions/transcript, asset rights/provenance, and executed checks reported. |

Classify issues by effect: unreadable steps, changed facts, wrong product behavior, broken sync, or missing requested audio/captions block the affected deliverable. Minor cosmetic issues can be documented or corrected proportionately. Distinguish rendered, technically probed, visually reviewed, and published; each needs its own evidence.

For later revisions, record the changed scene/claim/asset IDs, update dependent narration/captions/variants, and check the affected boundaries plus a final playback sanity pass. Keep source revision, output naming, and handoff paths clear so collaborators can reproduce the edit.
