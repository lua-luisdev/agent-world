# Kinetic educational and product explainers

Use for bold, clearly visible educational motion graphics, narrated lessons,
or product explainers when the brief calls for noticeable animation. The aim
is to explain an idea through visual change, not merely decorate a slide.

## Choose a motion language

- Opening (typically 1–3 seconds): original brand mark/icon build, expanding
  rings or a shaped reveal, then wordmark/title. Carry a smaller brand mark
  into the lesson only if useful; never clone someone else's branding.
- Orient: a brief legible chapter/title card and one subject illustration.
  Transition by moving the focus or transforming a shared shape.
- Hook: animate a question, analogy, counter, or illustrative icon. Sound
  waves may visualize speech only while the associated cue is active.
- Build: reveal one card, label, example, arrow, or diagram node per spoken
  idea. Use decisive 12–24 frame entrances at 30 fps (eased translation,
  scale settle, mask reveal, stroke draw); reserve stronger accents for
  key ideas. These are starting values, not fixed durations.
- Emphasis: use colour + label/icon/shape so meaning survives colour blindness.
  Hold final examples long enough to read. When new information arrives, keep
  earlier examples visible if comparison matters; otherwise transition away.
- Resolve: animate the learned rule or summary into a clear final frame.
  A marketing CTA is appropriate only when the brief requires one.

Use a clean visual hierarchy, generous margins, persistent caption safe area,
consistent typography and coherent colour. Strong motion should be purposeful:
avoid rapid strobing, random bouncing, unreadably brief text and excessive
simultaneous movement. Respect reduced-motion requests with simplified cuts
or fades. Reframe the composition for its aspect ratio, not by stretching.

## Timing and production

Create an original storyboard before full rendering; never copy a private
reference's footage, audio, brand, or identifying details into this repo.
For each beat retain:

| Field | Meaning |
| --- | --- |
| cue_id, claim_id | Stable event and factual-source identifiers |
| start/end | Measured seconds or deterministic frame indices |
| spoken_text | Narration or explicit silent treatment |
| caption_tokens | Display text with per-word/phrase cue times, if used |
| element_id, action | Enter, settle, highlight, draw, exit, hold |
| layout and palette | Position, size, safe margins, colour plus semantic label |
| easing | Duration, easing curve and intentional overshoot if any |

Establish narration or use a timed script for a silent motion study.
Align each entrance, highlight and transition to the measured corresponding
cue; do not blindly estimate individual word timings from text length. If
word-level timing cannot be obtained, use accurate phrase captions instead.
Hold captions in a stable band and highlight only the currently spoken
word or phrase if alignment is verified. A silent test may demonstrate
planned timing but must not be represented as a synchronized narration test.

Use deterministic frame-based rendering with the project's existing renderer,
such as Remotion if installed and licensed; otherwise local vector/canvas or
drawing-library frames encoded by FFmpeg are suitable for 2D explainers.
Render original assets; use optional authorized speech/sound tools if the
job calls for audio. Do not infer audio-generation, commercial music,
external processing or publishing rights from an example.

## QA gates

1. Render a 10–20-second representative beat using original or synthetic
   content before scaling up an unfamiliar style. Verify visual progression
   at opening, each cue, settled state and ending; ensure each action
   advances the explanation and not just the aesthetic.
2. Compare timing with narration, including words/phrases, holds, numbers,
   state transitions, and final caption. Inspect playback with and without
   audio, plus exported metadata (resolution, duration, fps, audio streams).
3. Check at phone size for clipping, contrast, covered text, legibility,
   visual noise and flashing. Verify no private screen chrome, notifications,
   account details, credentials or unapproved branding in source or export.
4. Deliver MP4 plus editable scene/cue source and caption file if requested.
   Keep private reference media and rendered customer assets outside the
   instruction repository. Distinguish tested style sample from full video.
