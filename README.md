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
