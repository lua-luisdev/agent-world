# AI World Agents Project Index

## Start here

- [Routing and universal invariants](AGENTS.md)
- [Task-based skill references](AGENTS.md#task-based-skill-references) — performance, Exness/trading/news, source-grounded explanation, video production, independent reviews, structural cleanup, and naming/domain research from the local clone.
- [Shared engineering and agent policy](references/shared/engineering-and-agent-policy.md)
- [Product invariants and verification evidence](references/shared/product-invariant-verification.md) — state/action/role matrices, UI interaction and async coverage, bounded counterexamples and real-code evidence.
- [Local setup, agent selection, and private preferences](references/shared/local-setup-and-preferences.md)
- [Coordinated work orders and cross-role handoffs](references/shared/coordinated-work-orders.md) — versioned evidence, ownership, scope, budget, review and approval.
- [Clarification, grilling, and understanding checks](references/shared/clarification-and-understanding.md)
- [Additional coordination, illustration, teaching, buyer-psychology and recent-research skills](references/shared/additional-skill-routing.md)
- [Creative capability routing: creative divergence, scroll storytelling, interactive explanations, cartoon shorts and pixel sprites](references/shared/creative-skill-routing.md)
- [Founder toolkit task routing and evidence boundaries](references/founder/skill-routing.md)
- [Agent quality baseline](references/shared/agent-quality-evaluation.md) — replayable checks for product pilots, content revisions, and video delivery.
- [Master agent specification standard](references/shared/master-agent-spec-template.md)
- [Trading and data skill selection, Exness workflow, and research gates](references/shared/trading-and-data-skill-routing.md)
- [Sector-first sources and tech-only daily-news scope](references/trading/sector-news-routing.md)
- [News, macro-calendar and market-context skill routing](references/shared/trading-and-data-skill-routing.md#news-and-market-tracking-integration)

## Master specifications

| Area | Specification | Primary references |
|---|---|---|
| Venture ideation and executive council | [executive_council_agent_md.md](agents/executive_council_agent_md.md) | [handoff templates](references/shared/executive-council-handoff-templates.md), [multi-persona workflows](references/shared/multi-persona-suites-and-workflows.md) |
| Product and project management | [product_project_manager_agent_md.md](agents/product_project_manager_agent_md.md) | [operating modes and privacy](references/shared/operating-modes-and-privacy.md), [admin settings and tickets](references/shared/admin-settings-and-tickets.md) |
| Backend architecture | [backend_engineer_agent_md.md](agents/backend_engineer_agent_md.md) | [concurrency and optimization](references/backend/concurrency-idempotency-and-optimization.md), [auth and API security](references/backend/stateless-auth-api-docs-and-security.md) |
| Laravel | [laravel_agent_md.md](agents/laravel_agent_md.md) | [architecture and ledger](references/laravel/architecture-ledger-and-repos.md), [operations and QA](references/laravel/ops-queues-and-qa.md) |
| NestJS | [nestjs_agent_md.md](agents/nestjs_agent_md.md) | [architecture and Prisma](references/nestjs/architecture-ledger-and-prisma.md), [operations and QA](references/nestjs/ops-queues-and-qa.md) |
| Frontend engineering | [frontend_engineer_agent_md.md](agents/frontend_engineer_agent_md.md) | [architecture and tokens](references/frontend/architecture-components-and-tokens.md), [security and forms](references/frontend/xss-cookies-forms-and-live-data.md) |
| Next.js | [nextjs_agent_md.md](agents/nextjs_agent_md.md) | [forms and UX](references/nextjs/design-forms-and-ux.md), [dashboards and QA](references/nextjs/dashboards-seo-and-qa.md) |
| Flutter | [flutter_agent_md.md](agents/flutter_agent_md.md) | [architecture and offline](references/flutter/architecture-state-and-offline.md), [motion and QA](references/flutter/ui-motion-and-qa.md) |
| React Native | [react_native_agent_md.md](agents/react_native_agent_md.md) | [architecture and Expo](references/react-native/architecture-state-and-expo.md), [motion and QA](references/react-native/ui-motion-and-qa.md) |
| UI/UX design | [ui_ux_designer_agent_md.md](agents/ui_ux_designer_agent_md.md) | [tokens and visual direction](references/ui-ux/architecture-tokens-and-feel.md), [edge cases](references/ui-ux/edge-cases-and-adversarial-testing.md) |
| Graphics and brand | [graphics_designer_agent_md.md](agents/graphics_designer_agent_md.md) | [brand direction](references/graphics/brand-social-and-art-direction.md), [asset craft](references/graphics/anti-ai-craft-and-asset-specs.md), [design and conversion handoff](references/shared/design-conversion-quality.md) |
| Teaching, explanations, and source summaries | [teacher_explainer_agent_md.md](agents/teacher_explainer_agent_md.md) | [teaching workflow](references/teaching/summaries-and-explanations.md), [learning design](agents-skills/skills/source-grounded-explainer/references/learning-design.md), [source synthesis](agents-skills/skills/source-grounded-explainer/references/source-synthesis.md), [teacher/video handoff](references/video/teacher-video-handoff.md) |
| Video creation and production | [video_creator_agent_md.md](agents/video_creator_agent_md.md) | [production services](references/video/production-workflow-and-services.md), [story/direction](agents-skills/skills/video-production/references/story-and-direction.md), [audio/delivery](agents-skills/skills/video-production/references/production-and-delivery.md), [tools and skills](references/video/tools-and-skills.md), [teacher/video handoff](references/video/teacher-video-handoff.md) |
| Content | [content_creator_agent_md.md](agents/content_creator_agent_md.md) | [editorial and social](references/content/content-plans-social-and-ctas.md), [product demo video](references/content/hyperframes-product-demo-videos.md) |
| Copywriting and positioning | [copywriting_positioning_agent_md.md](agents/copywriting_positioning_agent_md.md) | [multi-persona workflows](references/shared/multi-persona-suites-and-workflows.md) |
| Growth | [marketing_growth_agent_md.md](agents/marketing_growth_agent_md.md) | [operating modes and privacy](references/shared/operating-modes-and-privacy.md) |
| Sales and business development | [sales_business_dev_agent_md.md](agents/sales_business_dev_agent_md.md) | [MEDDPICC qualification](references/sales/meddpicc-qualification.md), [operating modes and privacy](references/shared/operating-modes-and-privacy.md), [evidence-led demo acquisition](references/sales/evidence-led-demo-acquisition.md) |
| Legal and regulatory | [legal_regulatory_agent_md.md](agents/legal_regulatory_agent_md.md) | [operating modes and privacy](references/shared/operating-modes-and-privacy.md), [admin settings and tickets](references/shared/admin-settings-and-tickets.md) |
| Cybersecurity | [cybersecurity_pentest_agent_md.md](agents/cybersecurity_pentest_agent_md.md) | [threat modeling](references/cybersecurity/threat-modeling-and-owasp.md), [remediation](references/cybersecurity/pentest-playbooks-and-remediation.md), [red/blue security assurance](agents-skills/skills/security-assurance-red-blue/SKILL.md) |
| QA | [qa_test_engineer_agent_md.md](agents/qa_test_engineer_agent_md.md) | [E2E and test pyramid](references/qa/e2e-playwright-and-pyramid.md), [load testing](references/qa/load-k6-and-performance-qa.md) |
| Executive coaching | [life_business_coach_agent_md.md](agents/life_business_coach_agent_md.md) | [private profile and goals](references/coaching/profile-and-goals.md) |
| Day trading, authorized execution, and trading risk | [day_trader_agent_md.md](agents/day_trader_agent_md.md) | [intraday research and risk](references/trading/intraday-research-and-risk.md), [account access and execution](references/trading/account-access-and-execution.md), [trading handoff templates](templates/trading/README.md) |
| Quantitative trading and Markov models | [quant_trader_agent_md.md](agents/quant_trader_agent_md.md) | [Markov models and validation](references/trading/markov-models-and-quant-validation.md), [features and meta-labeling](references/trading/quant-features-and-metalabeling.md), [research gates](references/shared/trading-and-data-skill-routing.md#research-qualification-gates), [account access and execution](references/trading/account-access-and-execution.md) |
| Sports betting research and paper wagers | [sports_betting_agent_md.md](agents/sports_betting_agent_md.md) | [Forecast validation and paper evaluation](references/forecasting/forecast-validation-and-paper-evaluation.md) |
| Scheduled Virtuals round research and paper tickets | [scheduled_virtuals_agent_md.md](agents/scheduled_virtuals_agent_md.md) | [Forecast validation and paper evaluation](references/forecasting/forecast-validation-and-paper-evaluation.md) |
| Prediction markets, event contracts and event forecasts | [prediction_market_agent_md.md](agents/prediction_market_agent_md.md) | [Forecast validation and paper evaluation](references/forecasting/forecast-validation-and-paper-evaluation.md) |
| Data analysis and Python engineering | [data_specialist_agent_md.md](agents/data_specialist_agent_md.md) | [Python analysis and pipelines](references/data/python-analysis-and-pipelines.md), [account access and execution](references/trading/account-access-and-execution.md) |
| Agent creation and review | [agent_creator_reviewer_agent_md.md](agents/agent_creator_reviewer_agent_md.md) | [shared policy](references/shared/engineering-and-agent-policy.md) |

## Maintenance

- Keep routing links in `AGENTS.md` and this index pointed at existing files.
- Use relative links for files within this project.
- Resolve framework/package releases from current official sources when implementing or upgrading; record exact versions in project manifests and lockfiles, not reusable specs.
- Run `python3 scripts/audit_docs.py` after documentation changes.
