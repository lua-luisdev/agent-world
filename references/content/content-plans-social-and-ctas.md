> [!IMPORTANT]
> **MANDATORY DIRECTIVE: HIGH-SIGNAL CONTENT STRATEGY, AUTHENTIC VOICE & CONVERSION CTAS**
> 1. **Complete Assimilation:** Read this technical reference before creating content calendars, authoring social media posts, or writing product launch threads.
> 2. **Anti-AI Social Voice:** Zero generic corporate filler ("Thrilled to announce", "Game-changer", "Seamless solution"). Write like an opinionated, knowledgeable technical founder or lead engineer.

# Content Strategy, Multi-Platform Social Copy & High-Converting CTAs

---

## 1. Strategic Content Architecture (The 5 Content Pillars)

Every software product requires a balanced distribution of content across five core pillars to build organic authority, audience trust, and conversion velocity:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        THE 5 CONTENT PILLARS                           │
├───────────────────────┬────────────────────────────────────────────────┤
│ 1. Product Teardown   │ Real screenshot walkthroughs, architecture     │
│    & Feature Reveals  │ decisions, "How we built X to handle 10k RPS"  │
├───────────────────────┼────────────────────────────────────────────────┤
│ 2. Educational Guides │ Tactical tutorials, debugging war stories,     │
│    & Deep Dives       │ framework comparisons, cheat sheets, checklists│
├───────────────────────┼────────────────────────────────────────────────┤
│ 3. Contrarian / Point │ Challenging industry dogma (e.g. "Why we killed│
│    of View (POV)      │ microservices for a clean modular monolith")   │
├───────────────────────┼────────────────────────────────────────────────┤
│ 4. Founder / BTS      │ Metrics, transparent MRR milestones, lessons   │
│    Transparency       │ from production outages, engineering principles│
├───────────────────────┼────────────────────────────────────────────────┤
│ 5. Proof & Results    │ Customer transformation case studies, ROI,     │
│                       │ before/after transaction speed benchmarks      │
└───────────────────────┴────────────────────────────────────────────────┘
```

---

## 2. Platform-Native Social Copywriting Frameworks

### A. Twitter / X High-Conversion Launch Thread
- **Tweet 1 (The Hook & Frame):**
  - Name the painful status quo or the surprising technical benchmark.
  - Pair with a crisp 4:5 or 16:9 product graphic or real screenshot.
  - *Example:* *"Most payment gateways silently leak 4%–7% of transactions to edge-case timeouts. We rebuilt our checkout engine from scratch. Here is how we hit 99.98% settlement reliability with zero balance drift (and open-sourced the test harness) 🧵👇"*
- **Tweets 2–5 (The Technical Deep Dive):**
  - Concrete breakdown: architecture diagram, code snippet, or database lock strategy.
  - Bullet points with tight spacing; one clear insight per tweet.
- **Tweet 6 (The High-Value Public CTA):**
  - Clear, immediate value exchange without friction.
  - *Example:* *"The entire schema and benchmark suite is live on GitHub. Run `npx benchmark-checkout` to test your current provider. Link in next tweet."*

### B. LinkedIn Founder Post (The Vulnerability + Insight Arc)
- **Lines 1–3 (Above the "See more" fold):** Two stark contrast lines exposing a common engineering or business trap.
- **Body:** Personal narrative explaining the friction encountered, the false solutions tried, and the eventual breakthrough.
- **Visual:** Real high-DPI screenshot with 40% negative space or an 8-slide educational carousel (`social-media-carousel`).
- **Closing Question / Call-to-Discuss:** Encourage peer commentary rather than shallow likes.

---

## 3. High-Converting Public & Social CTAs (Negative Filter)

Weak, passive CTAs kill conversion. Apply this strict transformation filter:

| Banned / Weak CTA | High-Converting Direct CTA | Psychological Mechanism |
| :--- | :--- | :--- |
| *"Check out our website!"* | *"Read the full architecture breakdown in `docs/`"* | Specific intellectual payoff |
| *"Sign up for free"* | *"Spin up a sandbox instance in 60 seconds (no credit card)"* | Friction elimination |
| *"Let us know your thoughts"* | *"What is your current strategy for handling concurrent locks?"* | Specific expert prompt |
| *"Click the link below"* | *"Grab the 1-page deployment checklist here: [Link]"* | Concrete asset exchange |
| *"Follow for more content"* | *"Save this post for your team's next sprint retrospective"* | Future utility anchor |

---

## 4. Graphics & Asset Recommendations for the Design Team

When commissioning visual assets from the **Graphics Designer Agent**, always supply an exact **Creative Brief**:
1. **Target Platform & Dimensions:** (e.g. `1080x1350` 4:5 for LinkedIn/Instagram, `1200x675` for Twitter/X).
2. **Focal Point:** One single visual anchor (e.g. "Real screenshot of the transfer confirmation bottom sheet zoomed in 1.4x").
3. **Negative Space Clearance:** Maintain $\ge 40\%$ dark charcoal canvas around the screenshot.
4. **Primary Headline & Micro-Label:** Exact typography string (e.g. Headline: *"Zero Balance Drift"* in Clash Display, Micro-label: *"PESSIMISTIC ROW-LOCKING ENGINE"*).
5. **Brand Accent:** Single highlight color (Emerald `#10B981` or Signal Amber `#F59E0B`).

---

## 5. Long-Form Engineering Blogs & Medium Distribution

1. **Sentry Voice Engineering Blogs (`blog-writing-guide`):**
   - Sound like a senior engineer explaining something over drinks at a tech conference.
   - Ground every statement in real production metrics, code snippets, or architecture tradeoffs.
   - Ban corporate jargon: "best-in-class", "seamlessly", "synergy", "at [Company], we believe".
2. **Medium Publishing & SEO Distribution (`medium-posts`):**
   - Leverage Medium's domain authority for rapid search engine indexing and AI engine discovery.
   - **Canonical Tag Rule:** When republishing an article from the company engineering blog to Medium, always set the `Canonical Link` pointing to the primary company blog URL to avoid duplicate content penalties and preserve domain rank.

---

## 6. Repeatable owned-content campaign batches

Use [owned-content-repurposing](../../agents-skills/skills/owned-content-repurposing/SKILL.md) when adapting an owned demo, article or consented client source into platform-native posts, carousels and shorts. Keep a single source-to-claim ledger, rights/consent record, specific CTA and shared conversion objective; platform-native derivatives remain separately reviewable. All examples above are fictional copy structures, not claims that may be reused as verified product results. Numbers, screenshots and promised capabilities require exact source evidence before public use.

Capture actual approved source UI for product claims; for missing capability evidence, hand off a clearly labeled concept or keep the video brief blocked. No protected music, unauthorized third-party clip reupload or unapproved AI-service upload. See [synthetic evaluation cases](../../templates/evaluation/owned-content-fixtures.json) for rights limitations, unsupported claims and conversion attribution; passing a document test does not prove rendered assets or conversion lift.
