---
name: stateful-ui-motion
description: >-
  Design and implement purposeful microinteractions for approved web, native
  and product UI: honest pending-to-result feedback, accessible confirmation,
  state transitions, navigation, error recovery, and reduced-motion fallbacks.
---

# Stateful UI motion and microinteractions

Use only for scoped polish or approved new experiences. Keep the project's tokens, content, layout, API contract and authorization rules. Motion communicates state, not authority; never add a feature simply because a reference clip demonstrates it.

## Work sequence

1. Inspect the real flow and existing motion library, loading/error/empty states, layout, supported devices, and current tests. Record a baseline (screenshots plus one task completion, accidental submission, or navigation metric). Do not invent conversion or frame-rate gains.
2. Choose at most one prominent motion cue per task moment and a few small reinforcing cues; avoid ambient loops behind forms or competing CTAs. Define semantic state, trigger, timing/easing, intended purpose, reduced-motion treatment and fallback as part of the design handoff. Prefer an existing motion stack or simple CSS/native transitions. Use shared duration and easing tokens; start around 120–200 ms for press/label feedback and 180–300 ms for entrance/exit, then test rather than treating these as universal rules.
3. Keep action effects and visual states separate. For async actions use idle → submitting → authoritative outcome (confirmed, rejected, or unknown/reconciling); represent ambiguous timeouts explicitly. A pending response is not a completed transaction. Only the authoritative server effect may trigger financial success. Same logical operation ID through retries, stale response rejection, duplicate submission protection at server, clear recovery; a disabled UI is not an idempotency guarantee.
4. Prototype a small slice in the actual framework. Use transforms/opacity where useful; bound blur, shadow, large layers and repaint cost, avoid scroll interception. Preserve focus and hit regions while layout changes. Reuse stable domain keys for shared elements; remove listeners/timers on cancel/unmount and don't let animation callbacks perform business mutations.
5. Verify selected cases from [evaluation scenarios](references/evaluation-cases.md) through the actual supported entry point. Record baseline vs changed UI, actual test run, revision, platform/browser/version, keyboard/pointer/assistive modality, slow response and reduced-motion modes, observable state and actual side effects. Missing real-device or screen-reader evidence is unverified, not passed.

## Pattern selection

| Pattern | Intent and constraints |
|---|---|
| Spinner or restrained glowing processing edge → textual pending → check | Use real async state; static status in reduced motion and visible persistent outcome for unknown/error. Never fake a progress percentage or checkmark before confirmed effect. |
| Hold-to-fill or slide-to-confirm | Optional protection for consequential actions; release early, pointercancel, scroll, blur, escape or unmount cancels. Require explicit intent and existing review/auth steps. A regular accessible Confirm button or dialog offers the same action with mouse/tap, keyboard and assistive technology; never require dragging, holding, speed or precision. |
| Error shake | Brief optional emphasis only after validation, with associated actionable text remaining available, no shake in reduced motion; preserve user data and focus. |
| Heart/favorite pop, tactile spring toggle | Keep the actual backed boolean and accessible pressed/checked state in sync; reversible optimistic state may show pending and reconcile/rollback, never money or permission changes. |
| Shared-element reveal or grow-to-detail | Use explicit existing navigation, meaningful stable IDs, no duplicate reading/focus targets; keep detail navigation functional without animation or JavaScript effects. |
| Copy feedback | Show “Copied” only when clipboard operation succeeds; provide selection/manual copy on rejection, a polite status announcement, preserve button's accessible name/focus. |
| Disabled explanation | Visible accessible reason adjacent to disabled action (not hover-only), identify how to resolve it; avoid fake enabled actions. |
| Staggered menu and button-label transitions | Menu actions remain reachable immediately and predictable on keyboard, Escape closes and focus returns. Stable button dimensions across label variations, no blur on critical text; change accessible status at logical state transitions, never per frame. |
| Glass or soft material emphasis | Optional decorative surface only, contrast tested in light/dark and busy backgrounds; opaque fallback, limited expensive effects. |

## Platform implementation

- Web React: use existing Motion package and [MotionConfig](https://motion.dev/docs/react-motion-config) with reducedMotion="user"; [useReducedMotion](https://motion.dev/docs/react-use-reduced-motion) to remove loops, blur, shake and gesture-dependent motion not handled automatically. Use [layout animations](https://motion.dev/docs/react-layout-animations) and [AnimatePresence](https://motion.dev/docs/react-animate-presence) only for visual continuity, not delaying state or access. [Gesture docs](https://motion.dev/docs/react-gestures) explain event mechanics; explicit accessible controls still required. CSS alternative honors prefers-reduced-motion. Preserve meaningful no-animation rendering and existing non-JS fallbacks where supported.
- Flutter and React Native: choose framework-native animation/reduced-motion APIs or existing approved stack. Inspect OS settings and actual keyboard/switch/screen-reader use; never require haptics or motion to convey outcome. Don't copy web-only APIs into native builds.
- Graphics supplies original rights-cleared keyframes/assets matching brand and device targets; UI/UX owns intent and fallback; Frontend/Mobile implement; QA owns observed evidence. PM/legal own consequential disclosures and approved copy.
- Verify contrast, focus, target sizes and logical order even during animation. [WCAG dragging movements](https://www.w3.org/WAI/WCAG22/Understanding/dragging-movements) requires an alternative single-pointer action where applicable; keyboard support alone is insufficient. No accessibility compliance or performance claims from this checklist alone.

Sources are patterns inspired by [Arshan Adili's interaction examples](https://www.instagram.com/reel/Dgp_nxgSOdu/) and [Charles Liu's motion examples](https://www.instagram.com/reel/Dhga_iNRW4_/), reviewed December 30, 2026. These clips are art-direction references, not evidence of business results and not licensed assets. Reimplement only original patterns; no copied media/templates or runtime dependencies bundled. Motion documentation reviewed on December 30, 2026; recheck version/platform compatibility on implementation.
