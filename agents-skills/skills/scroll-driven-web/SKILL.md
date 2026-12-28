---
name: scroll-driven-web
description: >-
  Design and implement intentional scroll-linked storytelling such as pinned product reveals, parallax scenes, drawing paths and stepwise narratives, for authorized landing-page or campaign work. Retain normal static reading for accessibility and existing product layouts.
---

# Scroll-driven web design (Scrolltide-inspired)

Define the visitor, one message, and the reason a scroll-controlled transformation helps explain it. Choose one focal mechanic: pinned reveal, layered parallax, sequential frames, path progress or horizontal media gallery. Use a static sequence when motion adds no value.

- Inspect the actual framework, component boundaries, approved layout/tokens, assets, and existing motion/scroll manager. Build an original small prototype in the existing stack; do not scaffold an unrelated framework or add a second scroll loop. Use a single progress value driven by native scroll or the existing library. Progress clamps to the section boundaries.
- Keep primary content and CTA readable without scripts, animation or mouse input. Honor prefers-reduced-motion, native keyboard scrolling, focus order, mobile touch, responsive heights and slow-network fallbacks. Avoid scroll hijacking or hiding critical information in pinned elements.
- Optimize media before loading; responsive sizes, lazy/deferred loads, bounded memory and a fallback poster. Respect the project CSP; avoid unreviewed third-party scripts or remote assets.
- Record start, midpoint and end screenshots at desktop and narrow mobile sizes. Verify keyboard focus, reduced-motion mode, no clipping/horizontal overflow, no console errors, project build and a meaningful performance check. Report what actually runs.

Example: for an event platform, progress could move from invitation to a real booking confirmation and gate validation, with verified product screenshots and a static accessible CTA.

The source's proprietary library builds/assets are **not included**. Do not redistribute templates, prompts or assets. Use original implementations or an explicitly permitted, separately retrieved source under its current terms. Do not require Scrolltide accounts, MCP, paid access, or third-party code by default.
