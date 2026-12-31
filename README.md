# Trust to Value

**Customer Success Operations · Continuous Compliance · B2B SaaS Revenue Intelligence**

Independent technical portfolio by Soumika Dhar. A functioning Python / Streamlit / SQLite application showing how a strategic technical CSM connects evidence collection to customer outcomes, risk management and commercial decisions.

## Three-minute demonstration

1. **Portfolio:** inspect $420,000 simulated ARR, historical retention, accounts and operating OKRs.
2. **Technical assurance:** open CloudMesh, inspect AWS connector error and stale evidence.
3. **Scenario lab:** restore fresh simulated evidence and observe selected-control readiness move from 12.5% to 75%. Resolve independent failures separately and confirm reviewer closure.
4. **Success plans:** measure customer outcomes and log stakeholder engagement.
5. **Value & renewals:** explore ROI, document renewal assumptions and download an executive QBR.
6. **Governance:** open Axiom AI, review AI inventory and generate an evidence-grounded prompt pack.

## Run locally

Python 3.12. Install dependencies and start the app from this repository's root:

```sh
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

No paid subscription, API credentials or real customer information is required. The app is session-scoped; restart/reset discards demo actions. The frozen simulation date is 12 January 2027.

## Tests

```sh
python -m unittest discover -s tests -v
```

Core tests cover stale and missing evidence, rule evaluation, isolation, remediation deduplication, reviewer closure, ROI and revenue reconciliation. UI tests exercise all six workspaces, recovery, AI review guard and reset.

## Technical design

See [Architecture and methodology](BLUEPRINT.md) for data model, control logic, metric assumptions and role competency mapping. The evidence and outcomes are synthetic. This app does not perform a real audit or prove compliance, calculate predicted churn, connect to live cloud services, or call a live AI model. It is an original independent portfolio, not affiliated with any GRC vendor.

### Release 0.2: customer lifecycle and executive reporting

The Success plans workspace includes historical onboarding, a synthetic time-to-first-value metric, and a gated 90-day mutual action plan. A milestone can only be signed off after predecessor completion, an explicit customer confirmation note, and (for the assurance and outcome milestones) the corresponding live demo data gate. CloudMesh's dates accelerate its plan before the fixed renewal. Blockers and sign-offs are audit-logged. The printable HTML executive QBR combines the selected account's current controls, recorded outcome, separate editable value assumptions, renewal rationale and open milestone owners. Save the HTML locally, open it in a browser, and print to PDF if desired.

See [DEMO.md](DEMO.md) for the live interview walkthrough and boundary of the simulation.

### Release 0.3: operational escalation and commercial governance

- CloudMesh's P2 support ticket moves through acknowledged → diagnosed → verified → resolved. Verification requires recovery of the simulated connector and fresh passing AWS checks; customer acknowledgement is separately documented. The fixed initial SLA deadline is a scenario input, not a production timer.
- Risk owners document residual risk, treatment and decision rationale. Closure of a linked risk requires both passing evidence and reviewer-closed remediation.
- Expansion qualification records customer need, sponsor, budget/timing and next step, then an explicit probability. Closed-lost pipeline is excluded; this demo cannot book revenue.
- The executive review now includes support and risk decisions in addition to assurance exceptions and mutual milestones.

## Streamlit Community Cloud deployment

Use the GitHub repository, branch `main`, entry point `app.py` and Python 3.12. No secrets are required. The app uses a session-local SQLite database with synthetic fixtures, so concurrent visitors cannot alter one another's decisions. A refresh/new session may start a new simulation. Do not enter actual customer or personal information.

## Release 0.4 — framework crosswalk and optional AWS SDK collector
The public console now includes a dedicated **Technical assurance → Framework crosswalk** with scoped SOC 2, ISO/IEC 27001:2022, GDPR and ISO/IEC 42001:2023 references, live-updating synthetic control states and CSV export. These are selected educational relationships, not complete or authoritative compliance mappings.
The **AWS SDK integration** tab documents three real read-only checks. See [AWS integration setup](AWS_INTEGRATION.md) for local authenticated use; no credentials are required or accepted on the public demo. The collector and public dataset are separate, and real AWS access is not yet validated.
A persistent account selector and visible release number remove conditional selection ambiguity.

## Release 0.5 — public interactive AWS SDK lab
Run offline healthy, configuration-drift, permission-denied, expired-credential and empty-inventory scenarios under Technical assurance → AWS SDK integration. Four individual service views (STS, S3, RDS, CloudTrail) expose read-only actions, synthetic API responses, evaluation, and CSM follow-up. Uses boto3 + botocore Stubber with no actual cloud calls. The separately authorized local collector remains available; real AWS connectivity has not been tested.

## Release 0.6 — readable, interactive console
Larger typography and table rows, responsive navigation, a moving cloud/compliance signal rail, animated workflow connectors, pause-motion control and reduced-motion support. Portfolio analytics can switch between ARR, account health and control readiness; direct shortcuts open AWS scan, framework crosswalk and guided CloudMesh recovery.

## Release 0.7 — guided walkthrough and ambient visual design
The landing page explains the fictional SaaS portfolio, and a seven-step walkthrough connects live demo modules from account prioritisation to AWS evidence, framework crosswalk, recovery, success plan, value and AI governance. Visitors open a step's working module and return to the same guide position without losing session data. Plain-language context and dynamic recovery progress help explain the technical and commercial logic. A full-screen gradient and slowly floating compliance graphics sit behind content, with existing pause and reduced-motion support.

## Release 0.8 — welcome experience and expanded framework discovery
A dedicated Welcome page introduces the project, story, technical and commercial workflows, and six carefully selected standards, regulations and frameworks. Visitors can start the guided tour or enter the console. HIPAA Security Rule and NIST CSF 2.0 are selectable crosswalks with references, additional evidence, synthetic check status and CSV export. HIPAA opens Medora Health for scope discovery, without assuming legal applicability or using any patient data. NIST CSF references are outcome categories, not certification requirements.
