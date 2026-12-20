# SignalTrial — Commercial Development Roadmap

This roadmap turns the research prototype into a product incrementally. Timelines, technology choices, budgets and release dates remain hypotheses until the relevant phase is approved. Do not treat completion of documentation as customer or production readiness. Preserve all original experiments and reference evidence; when changing model code, review any reference differences intentionally.

| Phase | Scope and deliverables | Exit gate | Status |
|---|---|---|---|
| 01 — Product foundation | Product charter, positioning, proposed identity, ICP, scope, trust boundaries, pilot hypotheses and success criteria | Founder reviews proposed charter; no unsupported claims | Draft complete; review pending |
| 02 — Market research and validation | Current sourced competitor matrix; alternatives and substitutes; five structured discovery interviews; buyer workflow; pricing test and two design-partner targets; name/IP questions for specialist review | Evidence-backed prioritized problem, validated willingness to investigate, documented counterevidence; do not invent interviews | Desk research and protocols complete; primary validation pending ([market research](PHASE-02-MARKET-RESEARCH.md), [customer validation](PHASE-02-CUSTOMER-VALIDATION.md)) |
| 03 — PRD and experience | User stories and acceptance tests; onboarding, data schema, policy comparison, replay, evidence export, review workflow; nonfunctional targets; traceability to requirements; accessible interaction design | Scope frozen for MVP; testable acceptance criteria; explicit exclusions | [Provisional PRD](PHASE-03-PRD.md), [requirements](PHASE-03-REQUIREMENTS.md), [workflows](PHASE-03-UX.md) and [acceptance plan](PHASE-03-ACCEPTANCE.md) drafted. Discovery and scope review remain open |
| 04 — Architecture, security and delivery foundation | Versioned boundaries around original engine; dataflow, threat model, role model, storage/retention, deployment alternatives, CI, dependency policy, reproducibility, capacity benchmarks and rollback | Approved architecture; automated quality gates; local-first threat mitigations verified | Not started |
| 05 — MVP customer workspace | Guided scope entry, dataset validation, split manifest, policy comparison, conflict drill-down, history, exports and clear status; sample demo and failure handling | End-to-end local/private workflow with tests, accessibility checks and no production writes | Not started |
| 06 — Telemetry and optimization engineering | Preserve exact solver and independent replay; mandatory signals, constrained cost comparison, real-data schema tests, benchmark scaling; approved read-only export adapters if warranted | Oracle/replay agreement, independent challenge evidence, integration and load tests; no silent configuration change | Not started |
| 07 — Commercial operations | Billing sensitivity for real contract shapes, pilot scope and pricing evidence, customer agreement and payment readiness; subscription only if repeated demand | Signed scope and approved data handling; verified transaction for claimed first paid pilot; validated economics | Not started |
| 08 — Public-facing experience | Original visual identity, accessible responsive product site, synthetic demo, clear limitations, authorized intake route, privacy and support information | Reviewed claims, accessibility/security checks, working authorized contact flow, founder approval before publication | Not started |
| 09 — Private beta and product validation | Supervised pilot with independent later data, operator diagnosis checks, alert dependencies, invoice reconciliation; support runbook; repeat with unrelated services | No unresolved critical blockers; evidence supports claims; successful customer acceptance and positive measured delivery economics | Not started |
| 10 — Launch and iteration | Release checklist, versioned artifacts, incident/support process, deployment and recovery rehearsal, approved public messaging; define ongoing quality and adoption metrics | Explicit go/no-go by accountable owner with documented evidence; public publication only when approved | Not started |

## Release strategy

- **Research:** Current 0.2, immutable reference evidence and synthetic examples. No deployment or savings claim.
- **Supervised pilot:** Offline or customer-controlled private delivery. First assessment constrained to the current supported data schema and lab limits.
- **Private beta:** Validated repeatable workflow, tested security boundaries, documented uncertainty, authorized customer data; no production writes.
- **Public commercial release:** Only after independent pilot validation, operational ownership, release engineering, commercial readiness, reviewed claims and an explicit launch decision.
- **Enterprise/hosted expansion:** Separate decision following repeatability, data security, tenant isolation and real customer demand; no arbitrary subscription commitment.

## Execution discipline

For every phase, create a dedicated branch or equivalent isolated change set, update this register with evidence links, maintain tests and documentation, and record open risks, assumptions and decisions. Review changes in pull requests before merging. Preserve original research, distinguish proposed from implemented functionality, and keep customer material (including incident IDs, reports and database files) outside Git. Never publish raw results or connect production systems without customer authorization. No phase should be marked ready based solely on a roadmap, a generated mock-up, a successful process exit or synthetic experiments.

**Next steps.** Continue the [Phase 02 discovery protocol](PHASE-02-CUSTOMER-VALIDATION.md) and review the [provisional Phase 03 scope](PHASE-03-PRD.md). Phase 04 can investigate the local delivery model, data boundaries and capacity using the [proposed tests](PHASE-03-ACCEPTANCE.md). Record field evidence before freezing the MVP scope.
