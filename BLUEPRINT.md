# Trust to Value — architecture and methodology

Independent fictional B2B GRC SaaS customer-success portfolio by Soumika Dhar. This application demonstrates operational thinking; it is not a real compliance platform, audit opinion, security assessment, or record of employment.

## Architecture

```mermaid
flowchart LR
  A[Synthetic AWS / GitHub / manual evidence] --> B[Python rule engine]
  B --> C[Account-scoped SQLite]
  C --> D[Streamlit / Plotly]
  D --> E[CSM decisions and QBR]
  E --> C
```

Per-browser-session in-memory SQLite stores fictional accounts, stakeholders, controls, evidence, evaluations, tasks, risks, feature usage, goals, commercial assumptions, and activity history. Restart or reset discards simulation actions. No production credentials, customer personal information, or external services are needed.

## Technical controls

The demonstrator implements selected fixture checks on privileged IAM MFA, four S3 public-access flags, RDS storage encryption, VPC database ingress, CloudTrail, GitHub branch protection, accepted access review, and accepted vendor review. The rules are illustrative, not full AWS Security Hub coverage or normative framework mappings. Unknown, stale or failed controls remain in the denominator of selected-control readiness. Evidence hashes establish fixture integrity, not independent verification. A new fresh passing evaluation does not automatically close remediation.

- AWS Security Hub control reference: https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-controls-reference.html
- S3 controls: https://docs.aws.amazon.com/securityhub/latest/userguide/s3-controls.html
- RDS controls: https://docs.aws.amazon.com/securityhub/latest/userguide/rds-controls.html
- CloudTrail: https://docs.aws.amazon.com/securityhub/latest/userguide/cloudtrail-controls.html

## Commercial calculations

Health is a transparent heuristic, not a churn likelihood. It weights adoption 25%, selected-control readiness 30%, engagement recency 15%, goal progress 15%, and manually documented commercial assumption 15%. A critical failed control or connector failure triggers operational risk regardless of score. Missing components are excluded from the weighted denominator and should be disclosed as provisional.

Synthetic Q4 cohort: opening ARR $400k, $22k expansion, $2k contraction, zero churn, ending ARR $420k. GRR = 99.5%; NRR = 105%. Expansion pipeline is prospective, not booked revenue. The ROI model values annual hours reclaimed at loaded hourly cost, subtracts annual subscription plus implementation cost, and divides net value by cost. This is productivity value, not necessarily cash savings; no unsubstantiated sales or risk monetization.

## Role competency mapping

| Role capability | Project evidence |
|---|---|
| Customer relationship ownership | Stakeholder map, engagement log and account workspace |
| Technical proficiency | AWS architecture and deterministic evidence evaluator |
| Adoption & outcome ownership | Comparative usage data, measurable goals |
| Value engineering | Editable ROI and CFO-facing QBR |
| Retention and expansion | ARR, GRR, NRR, forecast assumptions and pipeline |
| Strategic advisory | CloudMesh recovery playbook and action log |
| Individual and portfolio OKRs | Explicit goal, adoption and operational coverage indicators |
| Customer advocacy | Feedback record and consent controls |
| AI productivity | Grounded account prompt pack with human review |
| Team enablement | Mentor handoff checklist and runbook |

Public role benchmark: https://in.linkedin.com/jobs/view/customer-success-manager-at-sprinto-4471011939 (job descriptions change). Independent project; not affiliated with Sprinto or other SaaS vendors. Fictional dates, data, financials and customer names are illustrative.
