# Evaluation cases: stateful UI motion

Select applicable cases; don't force gestures or extra features. Use synthetic fixture accounts and sandbox only for consequential operations; actual production success must not be simulated. For each case capture expected vs observed, platform, viewport, modality, reduced-motion setting, screenshots/log or trace, and actual effects where relevant. These are reusable scenarios, not evidence that a downstream app passes.

| ID | Run against the actual flow | Acceptance |
|---|---|---|
| M01 | Delayed success, rejection, accepted-but-pending, lost response; refresh and retry with same operation ID | Loading remains truthful; only confirmed effect shows success; unknown outcome prompts reconciliation; one actual logical effect; no change in business semantics. |
| M02 | Rapid double tap, keyboard activation, out-of-order responses, leave and revisit | No duplicate/substituted request or stale success; no animation completion invokes mutation. |
| M03 | Optional hold/slide: complete, release early, scroll/pointercancel, Escape, blur, unmount; pointer click alternate and keyboard/screen-reader alternate | Cancel leaves no effect; normal accessible Confirm path requires same review/auth; no hidden action, timer or lock. |
| M04 | Invalid input then correction, submit server error, narrow viewport and reduced motion | Persistent field error text and focus path; no clipped error, no shake required; accepted values retained. |
| M05 | Toggle/favorite rejected or late response; rapid reversal | Label and semantic pressed/checked match data; pending rollback is scoped; no irreversible optimistic success. |
| M06 | Shared-element expand/back, multiple items and refresh/deep link | Correct content via stable entity identity, no duplicate accessible focus targets, focus returned appropriately, functional with motion disabled. |
| M07 | Clipboard succeeds and rejects in target browser | “Copied” only on success, accessible status and manual fallback; focus unchanged. |
| M08 | Disabled action due to invalid form, permission, or pending request | Visible accessible explanation and next step; no hover-only tooltip or click action; auth enforced separately. |
| M09 | Open/close staggered menu rapidly, Escape/back, resize, long localized labels | Immediate keyboard access, correct order/focus restoration; labels don't clip or jump; stale animations disappear. |
| M10 | Full journey with reduced-motion enabled at startup and changed while mounted; narrow viewport, light/dark, zoom and keyboard | Remove scale/translation-heavy effects, shake, decorative loops and distracting blur as appropriate; meaningful text/icon/status persists, controls work with effects suppressed. |
| M11 | Compare baseline and changed UI on representative lower-performance device or browser throttling | Record actual render/interaction measures and console errors; no claim of FPS or conversion lift without evidence; eliminate unhelpful effects. |

## Paycer example: candidate pilot, not a prescribed redesign

- Pocket creation: confirmed pocket record (not button click) may reveal a success card with a brief scale/opacity cue and plain text about next actions; reduced motion gets the same static content.
- Wallet funding and scheduled release: distinct awaiting payment/processing/confirmed/rejected/reconciling labels from the authoritative contract, no optimistic balance increase. Preserve PIN, quote and retry safeguards.
- Optional small feedback: menu/FAQ expansion, button labels, copy account/reference, meaningful disabled explanations, without adding a new gesture or moving controls unexpectedly.

A mock or test fixture may assert presentation states, but it cannot substantiate a provider payout or real ledger transition. Run the existing integration checks and label fixture evidence precisely.
