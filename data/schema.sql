PRAGMA foreign_keys = ON;
CREATE TABLE account (
 id TEXT PRIMARY KEY, name TEXT NOT NULL UNIQUE, sector TEXT NOT NULL,
 segment TEXT NOT NULL CHECK(segment IN ('SMB','Mid-market','Enterprise')),
 arr_cents INTEGER NOT NULL CHECK(arr_cents>=0), currency TEXT NOT NULL DEFAULT 'USD' CHECK(currency='USD'),
 start_date TEXT NOT NULL, renewal_date TEXT NOT NULL, audit_target_date TEXT,
 objective TEXT NOT NULL, csm TEXT NOT NULL, CHECK(renewal_date>=start_date)
);
CREATE TABLE stakeholder (
 account_id TEXT NOT NULL REFERENCES account(id), id TEXT NOT NULL, role TEXT NOT NULL,
 name TEXT NOT NULL, influence TEXT NOT NULL CHECK(influence IN ('high','medium','low')),
 sentiment TEXT NOT NULL CHECK(sentiment IN ('positive','neutral','negative','unknown')),
 last_contact TEXT, PRIMARY KEY(account_id,id)
);
CREATE TABLE framework (
 id TEXT PRIMARY KEY, name TEXT NOT NULL, version TEXT NOT NULL
);
CREATE TABLE account_framework (
 account_id TEXT NOT NULL REFERENCES account(id), framework_id TEXT NOT NULL REFERENCES framework(id),
 scope_note TEXT NOT NULL, PRIMARY KEY(account_id,framework_id)
);
CREATE TABLE control (
 id TEXT PRIMARY KEY, title TEXT NOT NULL, source_type TEXT NOT NULL,
 severity TEXT NOT NULL CHECK(severity IN ('critical','high','medium','low')),
 freshness_days INTEGER NOT NULL CHECK(freshness_days>0), rule_key TEXT NOT NULL UNIQUE,
 reference_url TEXT
);
CREATE TABLE control_mapping (
 control_id TEXT NOT NULL REFERENCES control(id), framework_id TEXT NOT NULL REFERENCES framework(id),
 topic TEXT NOT NULL, mapping_note TEXT NOT NULL, PRIMARY KEY(control_id,framework_id,topic)
);
CREATE TABLE account_control (
 account_id TEXT NOT NULL REFERENCES account(id), control_id TEXT NOT NULL REFERENCES control(id),
 owner_id TEXT NOT NULL, applicable INTEGER NOT NULL DEFAULT 1 CHECK(applicable IN (0,1)),
 exclusion_reason TEXT, PRIMARY KEY(account_id,control_id),
 FOREIGN KEY(account_id,owner_id) REFERENCES stakeholder(account_id,id),
 CHECK(applicable=1 OR exclusion_reason IS NOT NULL)
);
CREATE TABLE connector (
 account_id TEXT NOT NULL REFERENCES account(id), id TEXT NOT NULL, source_type TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('connected','error','not_connected')),
 last_success_at TEXT, error_code TEXT, PRIMARY KEY(account_id,id)
);
CREATE TABLE evidence (
 account_id TEXT NOT NULL, id TEXT NOT NULL, control_id TEXT NOT NULL, connector_id TEXT,
 collected_at TEXT NOT NULL, payload_json TEXT NOT NULL CHECK(json_valid(payload_json)),
 sha256 TEXT NOT NULL CHECK(length(sha256)=64), origin TEXT NOT NULL CHECK(origin IN ('synthetic_fixture','manual_review')),
 verification TEXT NOT NULL CHECK(verification IN ('unreviewed','accepted','rejected')),
 PRIMARY KEY(account_id,id), UNIQUE(account_id,control_id,id),
 FOREIGN KEY(account_id,control_id) REFERENCES account_control(account_id,control_id),
 FOREIGN KEY(account_id,connector_id) REFERENCES connector(account_id,id)
);
CREATE TABLE evaluation (
 account_id TEXT NOT NULL, id TEXT NOT NULL, control_id TEXT NOT NULL, evidence_id TEXT,
 evaluated_at TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('pass','fail','unknown','stale','not_applicable')),
 reason TEXT NOT NULL, evaluator_version TEXT NOT NULL,
 PRIMARY KEY(account_id,id),
 FOREIGN KEY(account_id,control_id) REFERENCES account_control(account_id,control_id),
 FOREIGN KEY(account_id,control_id,evidence_id) REFERENCES evidence(account_id,control_id,id),
 UNIQUE(account_id,control_id,evaluated_at,evaluator_version)
);
CREATE TABLE remediation (
 account_id TEXT NOT NULL, id TEXT NOT NULL, control_id TEXT NOT NULL, owner_id TEXT NOT NULL,
 opened_at TEXT NOT NULL, due_date TEXT NOT NULL, closed_at TEXT, status TEXT NOT NULL CHECK(status IN ('open','in_progress','closed')),
 detail TEXT NOT NULL, PRIMARY KEY(account_id,id),
 FOREIGN KEY(account_id,control_id) REFERENCES account_control(account_id,control_id),
 FOREIGN KEY(account_id,owner_id) REFERENCES stakeholder(account_id,id),
 CHECK((status='closed' AND closed_at IS NOT NULL) OR (status!='closed' AND closed_at IS NULL))
);
CREATE UNIQUE INDEX one_active_remediation ON remediation(account_id,control_id) WHERE status!='closed';
CREATE TABLE risk (
 account_id TEXT NOT NULL REFERENCES account(id), id TEXT NOT NULL, control_id TEXT, owner_id TEXT NOT NULL,
 description TEXT NOT NULL, inherent_likelihood INTEGER NOT NULL CHECK(inherent_likelihood BETWEEN 1 AND 5),
 inherent_impact INTEGER NOT NULL CHECK(inherent_impact BETWEEN 1 AND 5),
 residual_likelihood INTEGER CHECK(residual_likelihood BETWEEN 1 AND 5),
 residual_impact INTEGER CHECK(residual_impact BETWEEN 1 AND 5),
 treatment TEXT NOT NULL CHECK(treatment IN ('mitigate','accept','transfer','avoid')),
 acceptance_note TEXT, review_date TEXT NOT NULL, status TEXT NOT NULL CHECK(status IN ('open','monitoring','closed')),
 PRIMARY KEY(account_id,id), FOREIGN KEY(account_id,control_id) REFERENCES account_control(account_id,control_id),
 FOREIGN KEY(account_id,owner_id) REFERENCES stakeholder(account_id,id),
 CHECK((residual_likelihood IS NULL)=(residual_impact IS NULL)),
 CHECK(treatment!='accept' OR acceptance_note IS NOT NULL)
);
CREATE TABLE feature_usage (
 account_id TEXT NOT NULL REFERENCES account(id), feature TEXT NOT NULL, period_start TEXT NOT NULL,
 active_users INTEGER NOT NULL CHECK(active_users>=0), eligible_users INTEGER NOT NULL CHECK(eligible_users>=0),
 events INTEGER NOT NULL CHECK(events>=0), target_events INTEGER NOT NULL CHECK(target_events>0),
 PRIMARY KEY(account_id,feature,period_start), CHECK(active_users<=eligible_users)
);
CREATE TABLE success_goal (
 account_id TEXT NOT NULL REFERENCES account(id), id TEXT NOT NULL, owner_id TEXT NOT NULL,
 metric TEXT NOT NULL, unit TEXT NOT NULL, direction TEXT NOT NULL CHECK(direction IN ('increase','decrease')),
 baseline REAL NOT NULL, target REAL NOT NULL, actual REAL, due_date TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('planned','in_progress','achieved','blocked')),
 PRIMARY KEY(account_id,id), FOREIGN KEY(account_id,owner_id) REFERENCES stakeholder(account_id,id)
);
CREATE TABLE engagement (
 account_id TEXT NOT NULL REFERENCES account(id), id TEXT NOT NULL, stakeholder_id TEXT,
 occurred_at TEXT NOT NULL, channel TEXT NOT NULL, summary TEXT NOT NULL, next_action TEXT,
 PRIMARY KEY(account_id,id), FOREIGN KEY(account_id,stakeholder_id) REFERENCES stakeholder(account_id,id)
);
CREATE TABLE renewal (
 account_id TEXT NOT NULL REFERENCES account(id), period_start TEXT NOT NULL,
 opening_arr_cents INTEGER NOT NULL CHECK(opening_arr_cents>=0),
 churn_cents INTEGER NOT NULL CHECK(churn_cents>=0), contraction_cents INTEGER NOT NULL CHECK(contraction_cents>=0),
 expansion_cents INTEGER NOT NULL CHECK(expansion_cents>=0), outcome TEXT NOT NULL CHECK(outcome IN ('forecast','actual')),
 probability REAL CHECK(probability BETWEEN 0 AND 1), forecast_note TEXT,
 PRIMARY KEY(account_id,period_start,outcome), CHECK(churn_cents+contraction_cents<=opening_arr_cents)
);
CREATE TABLE opportunity (
 account_id TEXT NOT NULL REFERENCES account(id), id TEXT NOT NULL, type TEXT NOT NULL, justification TEXT NOT NULL,
 incremental_arr_cents INTEGER NOT NULL CHECK(incremental_arr_cents>=0), stage TEXT NOT NULL CHECK(stage IN ('identified','qualified','proposed','won','lost')),
 probability REAL NOT NULL CHECK(probability BETWEEN 0 AND 1), PRIMARY KEY(account_id,id)
);
CREATE TABLE value_case (
 account_id TEXT NOT NULL REFERENCES account(id), id TEXT NOT NULL,
 baseline_hours_month REAL NOT NULL CHECK(baseline_hours_month>=0),
 current_hours_month REAL NOT NULL CHECK(current_hours_month>=0),
 hourly_cost_cents INTEGER NOT NULL CHECK(hourly_cost_cents>=0),
 annual_fee_cents INTEGER NOT NULL CHECK(annual_fee_cents>0), implementation_cents INTEGER NOT NULL CHECK(implementation_cents>=0),
 baseline_audit_days INTEGER CHECK(baseline_audit_days>=0), current_audit_days INTEGER CHECK(current_audit_days>=0),
 assumption_note TEXT NOT NULL, PRIMARY KEY(account_id,id)
);
CREATE TABLE vendor_review (
 account_id TEXT NOT NULL REFERENCES account(id), id TEXT NOT NULL, vendor_name TEXT NOT NULL,
 criticality TEXT NOT NULL CHECK(criticality IN ('critical','high','medium','low')), owner_id TEXT NOT NULL,
 due_date TEXT NOT NULL, reviewed_at TEXT, decision TEXT NOT NULL CHECK(decision IN ('pending','approved','conditional','rejected')),
 evidence_note TEXT, PRIMARY KEY(account_id,id), FOREIGN KEY(account_id,owner_id) REFERENCES stakeholder(account_id,id)
);
CREATE TABLE ai_system (
 account_id TEXT NOT NULL REFERENCES account(id), id TEXT NOT NULL, name TEXT NOT NULL, purpose TEXT NOT NULL,
 owner_id TEXT NOT NULL, risk_level TEXT NOT NULL CHECK(risk_level IN ('high','medium','low')),
 impact_review_date TEXT, human_oversight TEXT, status TEXT NOT NULL CHECK(status IN ('proposed','review','approved','retired')),
 PRIMARY KEY(account_id,id), FOREIGN KEY(account_id,owner_id) REFERENCES stakeholder(account_id,id)
);
CREATE TABLE advocacy_feedback (
 account_id TEXT NOT NULL REFERENCES account(id), id TEXT NOT NULL, type TEXT NOT NULL CHECK(type IN ('review','case_study','testimonial','product_feedback')),
 description TEXT NOT NULL, consent TEXT NOT NULL CHECK(consent IN ('not_requested','pending','granted','declined','not_applicable')),
 status TEXT NOT NULL CHECK(status IN ('open','in_review','completed','declined')),
 PRIMARY KEY(account_id,id)
);
CREATE TABLE health_snapshot (
 account_id TEXT NOT NULL REFERENCES account(id), as_of TEXT NOT NULL,
 adoption REAL NOT NULL CHECK(adoption BETWEEN 0 AND 100), readiness REAL NOT NULL CHECK(readiness BETWEEN 0 AND 100),
 engagement REAL NOT NULL CHECK(engagement BETWEEN 0 AND 100), goals REAL NOT NULL CHECK(goals BETWEEN 0 AND 100),
 commercial REAL NOT NULL CHECK(commercial BETWEEN 0 AND 100), total REAL NOT NULL CHECK(total BETWEEN 0 AND 100),
 model_version TEXT NOT NULL, notes TEXT NOT NULL, PRIMARY KEY(account_id,as_of,model_version)
);
CREATE TABLE activity_log (
 id INTEGER PRIMARY KEY, account_id TEXT NOT NULL REFERENCES account(id),
 occurred_at TEXT NOT NULL, actor TEXT NOT NULL, action TEXT NOT NULL, object_id TEXT NOT NULL, detail_json TEXT NOT NULL CHECK(json_valid(detail_json))
);
CREATE INDEX eval_latest ON evaluation(account_id,control_id,evaluated_at DESC);
CREATE INDEX usage_period ON feature_usage(period_start,account_id);
