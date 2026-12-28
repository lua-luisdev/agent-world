# Remotion workflow

Use this route for reusable, code-rendered videos. Use the project's existing
renderer for an established workflow unless there is a reason to switch.
For animation inside an app, use the app's existing animation tools instead.

## Check the project

- Verify that Remotion is present, read the lockfile and project scripts, and
  check the [Remotion license](https://www.remotion.dev/license) for the intended
  use. Do not assume the skill installs a renderer or grants licensing rights.
- Consult the [official Remotion agent skills](https://github.com/remotion-dev/skills)
  and [render documentation](https://www.remotion.dev/docs/render) for
  version-specific guidance. External examples are references, not permission
  to install software, send assets to a service, or publish a video.

## Build a reusable composition

- Parameterize the approved event name, date, artwork, and final call to action.
  Use sample data and local placeholder art for a first render; do not reuse
  private or unapproved assets. Keep frame timing deterministic and validate
  the composition inputs before rendering.
- Starting point: a 10-second vertical Story at 1080 × 1920 and 30 fps
  (300 frames). Reveal the title, hold the date, then end on the call to action.
  Leave room for platform overlays. Check long names and missing-image behavior
  with a second set of inputs. Use the requested aspect ratio instead if given.
- Preview in the project's Studio workflow. Render a local MP4 with the
  project's existing render command. Check the encoded dimensions, fps, and
  duration, then inspect the opening, midpoint, and final hold at phone size.

Deliver the editable composition, an example input file, and the inspected
export when requested. Distinguish a documented recipe from a rendered video.
