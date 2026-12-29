# Interview walkthrough | Trust to Value

## Positioning
An independently built, fictional customer operating environment for a GRC SaaS technical CSM. It answers a practical question: how do I help a customer progress from onboarding and evidence assurance to measurable value and an informed renewal decision? No real accounts, customer credentials, paid platform, or external API.

## A 6–8 minute live demonstration

| Time | Screen and action | Discussion |
|---|---|---|
| 0:00–0:45 | Portfolio: inspect CloudMesh and retention | Five synthetic accounts, $420k managed ARR; historical GRR 99.5%, NRR 105%. Neither is a renewal forecast. |
| 0:45–1:45 | Technical assurance: open connector state; inspect control evidence IDs, freshness, and JSON | Explain IAM read-only permissions, least privilege, evidence versus control evaluation, and unknown/stale versus failure. An AccessDenied signal does not by itself prove a security configuration is wrong. |
| 1:45–2:45 | Scenario lab: recover AWS; independently verify GitHub and vendor changes; confirm reviewer closure | 12.5% → 75% → 100% selected-control readiness. Remediation closure is explicit and not automatic. The original 55% forecast remains unchanged. |
| 2:45–4:00 | Success plans: choose CloudMesh; sign off current mutual success plan, then assurance milestone; record the actual effort metric | Explain onboarding, success criteria, time-to-first-value (first acknowledged evidence review), adoption bottlenecks, accountable owners, and customer confirmation. Choose a synthetic measured effort at or below the displayed target only as a counterfactual scenario. |
| 4:00–5:30 | Value & renewals: model first-year ROI and download executive QBR | Initial scenario ROI is -57.6%. Distinguish productivity value from cash savings, demonstrate why a healthy integration does not guarantee renewals. Update assumption only with a rationale. Open the printable HTML and review finance, assurance, and action-plan sections. |
| 5:30–6:30 | Governance: select Axiom AI; attempt approval without impact review | Human sign-off guard; AI impact review and oversight; consent for advocacy; prepare grounded account prompt without sending information. |
| 6:30–7:00 | Explain architecture and trade-offs | Streamlit forms → Python logic → per-session SQLite → control rules, evidence and operational records → UI/report/log. SQL foreign keys and tests protect record relationships. No cloud deployment or live integration is simulated as real. |

## What I would say when challenged

- **Why does a control pass not equal compliance?** A predicate evaluates a specific synthetic configuration artifact. Audit scope, evidence sufficiency, operating effectiveness, and the independent auditor's judgment are separate.
- **Why would a CSM own this?** The CSM aligns stakeholders and outcomes, manages communications, coordinates engineering owners, and documents decisions; engineers change infrastructure, and responsible reviewers decide evidence sufficiency.
- **Why keep forecast separate?** Technical health is only one commercial factor. Sponsor support, budget, procurement timing, verified business value and competing plans matter.
- **What is GRR versus NRR?** Same opening ARR cohort; GRR subtracts churn and contraction, NRR also adds expansion. Neither should include new-customer ARR.
- **Why SQLite?** No service dependency, relational integrity, deterministic fixtures and easy reproducibility. Production would need authenticated tenant-aware persistent storage, access controls, monitoring, encryption, backups, retention, and secure connector provisioning.
- **What does the success-plan gate enforce?** Completion of the predecessor, evidence note, and measured readiness or effort thresholds where appropriate. This is a lightweight decision support rule, not a replacement for customer judgment.
- **What would you add in production?** SSO/RBAC; tenant isolation and authorization; encrypted evidence store; external secrets manager; typed versioned collector adapters, retries and rate limits; background jobs; real telemetry, immutable audit events, human-approved lifecycle and forecast changes.

## Metrics and limits
The historical time-to-first-value is a deliberately seeded onboarding interval, not a real benchmark. The demo clock stays at 12 January 2027 and is independent of the intended publication date. Re-evaluations operate on fixtures and sessions reset. Financial assumptions use USD and simple annualised effort; exclude avoided breach costs, productivity conversion, taxes and discounting. Evidence digests are provenance aids, not tamper-proof security controls.

## Optional interview deep dives — escalation and commercial decisions

- In Technical assurance → Support escalation, acknowledge CloudMesh's missed initial update deadline, document diagnostic evidence, and attempt verification before recovery. The system rejects early verification. Restore the AWS evidence, verify, and record customer confirmation. Explain STS AssumeRole, IAM permission policies versus trust policies, ExternalId, SCPs, CloudTrail and correlation IDs. This is a synthetic diagnostic checklist, not a real incident.
- In Risks & suppliers, review the linked evidence gap and attempt closure before task reviewer closure. Record an accountable residual score and treatment only after reviewing the evidence, not because an automated check passed.
- In Value & renewals, switch to Axiom AI or NexaPay. Qualify an expansion using customer-confirmed need, sponsor, budget/timing, and next step; do not confuse weighted pipeline with contracted ARR.
