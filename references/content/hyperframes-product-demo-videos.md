> [!IMPORTANT]
> **MANDATORY DIRECTIVE: HYPERFRAMES COMPOSITION ARCHITECTURE & REAL SCREENSHOT PIPELINE**
> 1. **Complete Assimilation:** Read this technical reference for HyperFrames product demo work. For other lightweight videos, use the [portable video workflow](../../agents-skills/skills/video-production/references/lightweight-video-workflow.md).
> 2. **Real Screenshots First:** Never invent fake wireframes for product demos. Capture real UI views from the development server using browser automation tooling at 2x high-DPI resolution.
> 3. **HyperFrames Contract:** Compositions are seekable HTML files declaring timing via `data-*` attributes rendered directly by the HyperFrames engine.

# HyperFrames Product Demo Videos: Real Screenshot Capture & HTML Motion

---

## 1. The HyperFrames Video-From-HTML Engine Architecture

HyperFrames renders video from HTML and CSS. Compositions use declarative timing metadata. The following structure and frame snippets are illustrative; verify the installed version’s current supported composition root, timing attributes, config, and entry point before rendering:

```
videos/<project_name>/
├── hyperframes.json          # Project configuration, resolution, frame rate (60fps)
├── BRIEF.md                  # Intent, audience, product positioning, narrative arc
├── STORYBOARD.md             # Scene-by-scene script, visual direction, timing
├── capture/                  # Real high-DPI screenshots captured from app
│   ├── 01-dashboard.png
│   ├── 02-wallet-modal.png
│   └── 03-transactions.png
├── compositions/             # Frame HTML files
│   ├── index.html            # Main timeline orchestrator
│   └── frames/
│       ├── 01-hook.html
│       ├── 02-reveal.html
│       ├── 03-feature-dashboard.html
│       └── 04-cta.html
└── renders/
    └── launch-demo.mp4       # Final rendered video
```

---

## 2. Real Screenshot Capture via Browser Automation

Before composing video frames, capture authentic, pixel-perfect product screenshots:
1. **Viewport & Device Scale Setup:**
   - Launch local app (`http://localhost:3000`).
   - Use browser automation (`agent-browser` or Playwright script) with `deviceScaleFactor: 2` (Retina 2x resolution) and viewport `1920 × 1080` (Desktop) or `390 × 844` (Mobile).
2. **Automated Capture Script:**
   ```typescript
   // scripts/capture-screens.ts
   import { chromium } from 'playwright';

   async function captureViews() {
     const browser = await chromium.launch();
     const page = await browser.newPage({
       viewport: { width: 1920, height: 1080 },
       deviceScaleFactor: 2,
     });

     await page.goto('http://localhost:3000/dashboard');
     await page.waitForSelector('.dashboard-grid');
     await page.screenshot({ path: 'videos/acme-launch/capture/01-dashboard.png' });

     // Trigger modal
     await page.getByRole('button', { name: /transfer funds/i }).click();
     await page.waitForSelector('[role="dialog"]');
     await page.screenshot({ path: 'videos/acme-launch/capture/02-transfer-modal.png' });

     await browser.close();
   }
   captureViews();
   ```

---

## 3. The 60–90s Product Launch Video Framework (`product-launch-video`)

```
┌────────────────────────────────────────────────────────────────────────┐
│               THE 7-PHASE PRODUCT DEMO VIDEO STORYBOARD                │
├───────────────────────┬─────────┬──────────────────────────────────────┤
│ Scene & Name          │ Timing  │ Visual Architecture & Motion         │
├───────────────────────┼─────────┼──────────────────────────────────────┤
│ 1. The Friction Hook  │ 0s–8s   │ Bold typography; pain point contrast;│
│                       │         │ dark background, subtle audio riser  │
├───────────────────────┼─────────┼──────────────────────────────────────┤
│ 2. The Hero Reveal    │ 8s–16s  │ Brand monogram + 3D isometric mockup │
│                       │         │ or high-level desktop hero reveal    │
├───────────────────────┼─────────┼──────────────────────────────────────┤
│ 3. Feature 1 (Core)   │ 16s–32s │ Real screenshot zoom & pan (1.2x)    │
│                       │         │ with animated highlight callout pill │
├───────────────────────┼─────────┼──────────────────────────────────────┤
│ 4. Feature 2 (Modal)  │ 32s–48s │ Real bottom-sheet modal interaction; │
│                       │         │ tactile spring button press & pass   │
├───────────────────────┼─────────┼──────────────────────────────────────┤
│ 5. Feature 3 (Data)   │ 48s–64s │ Live transaction ledger / chart      │
│                       │         │ animation with counter tick-ups      │
├───────────────────────┼─────────┼──────────────────────────────────────┤
│ 6. Proof & Trust      │ 64s–76s │ Verified product proof or measured   │
│                       │         │ outcome approved for publication     │
├───────────────────────┼─────────┼──────────────────────────────────────┤
│ 7. The Conversion CTA │ 76s–90s │ Final logo lockup + punchy URL hook  │
│                       │         │ ("Start in 60 seconds — No Card")    │
└───────────────────────┴─────────┴──────────────────────────────────────┘
```

Use only verified proof with a source, retrieval/measurement date and approval owner. Uptime, certification, financial licensing, protection and customer quotes must match the actual venture evidence and permission; when unavailable, choose a supported product demonstration instead of inventing a badge or seal.


---

## 4. HyperFrames Frame HTML Authoring Contract

Each frame is an HTML file declaring duration and animations via CSS and data attributes:

```html
<!-- compositions/frames/03-feature-dashboard.html -->
<div
  class="frame"
  data-duration="16s"
  style="width: 1920px; height: 1080px; background: #0B0F17; position: relative; overflow: hidden;"
>
  <!-- Background ambient glow -->
  <div class="ambient-glow" style="position: absolute; width: 600px; height: 600px; background: radial-gradient(circle, rgba(16,185,129,0.15) 0%, transparent 70%); top: -100px; right: -100px;"></div>

  <!-- Real Screenshot with Smooth Zoom & Pan -->
  <div class="screenshot-container" style="position: absolute; top: 120px; left: 160px; width: 1600px; border-radius: 16px; overflow: hidden; box-shadow: 0 24px 48px -12px rgba(0,0,0,0.8); border: 1px solid rgba(255,255,255,0.1);">
    <img src="../../capture/01-dashboard.png" style="width: 100%; display: block;" class="pan-zoom-animation" />
  </div>

  <!-- Animated Callout Pill Badge -->
  <div class="callout-pill" data-time="4s" style="position: absolute; bottom: 80px; left: 160px; background: rgba(15,23,42,0.9); backdrop-filter: blur(12px); border: 1px solid #10B981; padding: 12px 24px; border-radius: 9999px; display: flex; align-items: center; gap: 12px;">
    <span style="width: 8px; height: 8px; border-radius: 9999px; background: #10B981; display: inline-block;"></span>
    <span style="color: #F8FAFC; font-family: 'Geist', sans-serif; font-size: 16px; font-weight: 600;">Automated Real-Time Settlement</span>
  </div>
</div>
```

---

## 5. Preview, Audio & Final Render Workflow

Use the [portable video workflow](../../agents-skills/skills/video-production/references/lightweight-video-workflow.md)
for capability checks, a small prototype, narration generation, timestamps,
captions, rights, and the actual installed CLI commands. Reuse reviewed
project-local tooling; no heavyweight desktop editor or global install is
required just to create a product demo.

1. **Scaffold or reuse:** use the current CLI help and the project's actual
   entry point. Keep the project in its authorized folder, not in this
   instruction repository. Do not run an unversioned installer by default.
2. **Audio:** place authorized narration and requested original or
   user-provided sound at the renderer's confirmed media paths. Verify
   provenance, host music rules, intelligibility, and actual cue timing.
   Background music or decorative sound effects are optional.
3. **Browser preview:** run the installed CLI's check, snapshot, and preview
   commands. Inspect representative frames and the deterministic timing,
   typography, real product capture and transitions before rendering.
4. **Final export:** use the version-specific render command, then probe,
   decode and inspect the actual MP4 and listen to required audio. A browser
   preview, generated source or queued render alone is not a delivered video.
