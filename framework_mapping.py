"""Selected, non-normative control crosswalk. References are identifiers, not reproduced standards."""
from core import controls, rows

SOURCES = {
    'SOC 2 (2017 TSC; revised points of focus 2022)': 'https://www.aicpa-cima.com/resources/landing/system-and-organization-controls-soc-suite-of-services',
    'ISO/IEC 27001:2022': 'https://docs.aws.amazon.com/config/latest/developerguide/managed-cpack-iso-27001-annex-a-2022.html',
    'GDPR (EU 2016/679)': 'https://eur-lex.europa.eu/eli/reg/2016/679/oj/eng/',
    'ISO/IEC 42001:2023': 'https://www.iso.org/standard/42001',
}
SOC, ISO, GDPR, AI = SOURCES
# control, framework, reference, rationale, additional evidence required
MAP = [
('C01',SOC,'CC6.1, CC6.2','Privileged authentication reduces unauthorized access.','Identity inventory, MFA coverage, access provisioning records.'),
('C01',ISO,'A.8.2, A.8.5','Privileged rights and secure authentication.','Role inventory and authentication policy.'),
('C02',SOC,'CC6.1, CC6.6','Public access prevention contributes to access boundaries.','Bucket policies, access paths, data classification.'),
('C02',ISO,'A.8.3, A.8.9','Access restrictions and configuration management.','Bucket-level exceptions and configuration baselines.'),
('C02',GDPR,'Art. 32(1)(b)','Access protection can support confidentiality when personal data is in scope.','Processing inventory, risk assessment and appropriate safeguards.'),
('C03',SOC,'CC6.1','Storage encryption contributes to protection of data.','Key policy, rotation, backup and transport protection.'),
('C03',ISO,'A.8.24','Cryptographic protection of stored database data.','Key lifecycle and cryptographic policy.'),
('C03',GDPR,'Art. 32(1)(a)','Encryption is one risk-based protective measure.','Personal-data scope and key governance.'),
('C04',SOC,'CC6.6','Limited ingress contributes to logical boundaries.','Network diagram, routes, security group scope and exceptions.'),
('C04',ISO,'A.8.20, A.8.22','Network security and segmentation.','Network rules, boundaries and change approval.'),
('C05',SOC,'CC7.2','Logging supports detection and monitoring.','Alert rules, retention, incident investigation samples.'),
('C05',ISO,'A.8.15, A.8.16','Logging and monitoring activities.','Log coverage, integrity, retention and alert response.'),
('C05',GDPR,'Art. 32(1)(d)','Monitoring can support testing of security effectiveness.','Regular testing records and risk-based assessment.'),
('C06',SOC,'CC8.1','Protected branches contribute to controlled changes.','PR approvals, exception records, deployment evidence.'),
('C06',ISO,'A.8.32','Change management.','Approved changes and release records.'),
('C07',SOC,'CC6.2, CC6.3','Access review helps validate authorization.','Reviewer, sample population, revocations and exceptions.'),
('C07',ISO,'A.5.18','Review and withdrawal of access rights.','Signed review and completed access removals.'),
('C08',SOC,'CC9.2','Supplier review contributes to third-party risk management.','Due diligence, contract obligations and follow-up.'),
('C08',ISO,'A.5.19, A.5.22','Supplier risk and service oversight.','Supplier inventory, risk assessment and ongoing review.'),
('C08',GDPR,'Art. 28(1), 28(3)','Processor due diligence where a processor relationship exists.','DPA, processing scope, subprocessor and contractual review.'),
]
AI_MAP = [
('6.1.2 / 6.1.3','AI risk assessment and treatment','Risk assessment, treatment decisions, accountable owner'),
('6.1.4','AI system impact assessment','Documented impacts on people and groups, review and follow-up'),
('8.1','Operational planning and control','Defined human oversight, approvals and operational records'),
('9.1','Monitoring and evaluation','Performance measures, monitoring records and review cadence'),
]
def mapped_controls(db, account_id, framework):
    state = {c['id']:c for c in controls(db,account_id)}
    result=[]
    for cid, fw, ref, rationale, gap in MAP:
        if fw != framework or cid not in state: continue
        c=state[cid]
        result.append({'Control':cid+' · '+c['title'],'Reference':ref,'Relationship':rationale,
          'Selected check':c['status'] or 'unknown','Owner':c['owner_id'],
          'Evidence ID':c['evidence_id'] or '—','Evidence date':c['collected_at'] or '—',
          'Additional evidence / limitation':gap})
    return result
