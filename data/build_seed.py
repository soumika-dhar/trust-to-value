"""Generate deterministic synthetic SQLite seed SQL; no data or API access."""
import json, hashlib, datetime
from pathlib import Path
def quote(x):
    if x is None:return "NULL"
    if isinstance(x,(int,float)):return str(x)
    return "'"+str(x).replace("'","''")+"'"
lines=['PRAGMA foreign_keys = ON;', 'BEGIN;']
def ins(t,*v):lines.append(f"INSERT INTO {t} VALUES ({','.join(map(quote,v))});")
accounts=[
('NEX','NexaPay','Financial technology','Enterprise',12000000,'2027-05-30','2027-04-15','Maintain SOC 2 readiness and unblock enterprise procurement'),
('AXI','Axiom AI','Enterprise AI','Mid-market',9600000,'2027-06-30','2027-05-15','Establish AI governance and enterprise trust'),
('CLM','CloudMesh','Cloud infrastructure','Mid-market',8400000,'2027-02-26','2027-02-12','Restore evidence coverage and establish renewal value'),
('MED','Medora Health','Health technology','Mid-market',7200000,'2027-04-30','2027-03-30','Strengthen data security controls; scope regulatory obligations with counsel'),
('VEC','VectorOps','B2B SaaS','SMB',4800000,'2027-07-31','2027-06-15','Reduce duplicated compliance work')]
for a,n,sector,seg,arr,renew,audit,obj in accounts:ins('account',a,n,sector,seg,arr,'USD','2026-07-01',renew,audit,obj,'Soumika Dhar (simulation)')
for f,n,v in [('SOC2','SOC 2','Trust Services Criteria; thematic demo'),('ISO27','ISO/IEC 27001','2022; thematic demo'),('ISO42','ISO/IEC 42001','2023; thematic demo')]:ins('framework',f,n,v)
controls=[
('C01','Privileged IAM MFA','aws','high',7,'iam_mfa','https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-controls-reference.html','Access governance'),
('C02','S3 account public-access blocks','aws','critical',7,'s3_block','https://docs.aws.amazon.com/securityhub/latest/userguide/s3-controls.html','Data access'),
('C03','RDS storage encryption','aws','high',7,'rds_encryption','https://docs.aws.amazon.com/securityhub/latest/userguide/rds-controls.html','Data protection'),
('C04','VPC database ingress restrictions','aws','high',7,'db_ingress','https://docs.aws.amazon.com/securityhub/latest/userguide/securityhub-controls-reference.html','Network security'),
('C05','CloudTrail logging','aws','high',7,'cloudtrail_logging','https://docs.aws.amazon.com/securityhub/latest/userguide/cloudtrail-controls.html','Monitoring'),
('C06','GitHub protected default branch','github','medium',14,'branch_protection',None,'Change management'),
('C07','Access review signed off','manual','high',90,'access_review',None,'Access governance'),
('C08','Critical supplier review','manual','medium',90,'vendor_review',None,'Supplier security')]
for c,t,s,se,f,r,url,topic in controls:
    ins('control',c,t,s,se,f,r,url)
    for fw in ['SOC2','ISO27']:ins('control_mapping',c,fw,topic,'Illustrative topic relationship only; not a normative framework crosswalk.')
for idx,(a,n,sector,seg,arr,renew,audit,obj) in enumerate(accounts):
    for sid,role,nm,inf,sent,last in [('ENG','Cloud Engineering Lead','Technical Owner','high','neutral','2027-01-10'),('GRC','GRC Lead','Compliance Champion','high','neutral','2027-01-11'),('CFO','CFO','Economic Buyer','high','negative' if a=='CLM' else 'positive','2026-12-10' if a=='CLM' else '2027-01-09')]:
        ins('stakeholder',a,sid,role,f'{n} {nm}',inf,sent,last)
    for fw in (['SOC2','ISO42'] if a=='AXI' else ['SOC2','ISO27'] if a in ('NEX','CLM') else ['ISO27'] if a=='VEC' else ['SOC2']):ins('account_framework',a,fw,'Selected demo controls only; not an audit scope.')
    for cid,stype in [('AWS','aws'),('GH','github')]:
        err=a=='CLM' and cid=='AWS'
        ins('connector',a,cid,stype,'error' if err else 'connected','2027-01-01T09:00:00Z' if err else '2027-01-11T09:00:00Z','AccessDenied' if err else None)
    for c,t,s,se,f,r,url,topic in controls:
        owner='GRC' if s=='manual' else 'ENG'
        ins('account_control',a,c,owner,1,None)
        # Seed a known stale snapshot for CloudMesh AWS, current fixtures for all other applicable checks.
        old=a=='CLM' and s=='aws'
        bad=(a=='CLM' and c in ('C06','C08')) or (a=='MED' and c=='C07')
        if c=='C02':payload={'block_public_acls':True,'ignore_public_acls':True,'block_public_policy':True,'restrict_public_buckets':True}
        elif c=='C04':payload={'public_db_ingress':False}
        else:payload={r: not bad}
        p=json.dumps(payload,sort_keys=True,separators=(',',':'))
        eid=f'E-{c}'
        ins('evidence',a,eid,c,'AWS' if s=='aws' else 'GH' if s=='github' else None,'2027-01-01T09:00:00Z' if old else '2027-01-11T09:00:00Z',p,hashlib.sha256(p.encode()).hexdigest(),'manual_review' if s=='manual' else 'synthetic_fixture','accepted')
        status='stale' if old else 'fail' if bad else 'pass'
        reason='Evidence exceeds freshness limit; connector reports AccessDenied' if old else 'Synthetic check failed' if bad else 'Synthetic check met'
        ins('evaluation',a,f'V-{c}',c,eid,'2027-01-12T09:00:00Z',status,reason,'0.1')
        if status in ('stale','fail'):ins('remediation',a,f'R-{c}',c,owner,'2027-01-12T09:00:00Z','2027-01-14',None,'open',reason)
    for period in ('2026-11-01','2026-12-01','2027-01-01'):
        for j,feat in enumerate(['evidence_sync','risk_register','policy_review','vendor_review']):
            n_events=(5+j if a=='CLM' else 15+j*2)+(0 if period=='2026-12-01' else 2 if period=='2026-11-01' else -1)
            ins('feature_usage',a,feat,period,3 if a=='CLM' else 8,10,n_events,20)
    ins('success_goal',a,'G01','GRC','Manual compliance hours/month','hours','decrease',160,45,110 if a=='CLM' else 55,'2027-02-10','in_progress')
    ins('engagement',a,'M01','GRC','2027-01-11T10:00:00Z','meeting','Synthetic account review','Validate adoption and technical blockers')
    ins('renewal',a,'2027-01-01',arr,arr if a=='CLM' else 0,0,0,'forecast',0.55 if a=='CLM' else 0.95,'Illustrative scenario assumption, not model prediction')
    ins('value_case',a,'VC01',160,110 if a=='CLM' else 45,6500,arr,800000,60,45,'Synthetic labour value; no cash or revenue realised; fee equals full account ARR.')
    ins('vendor_review',a,'VR01','Fictional identity provider','critical','GRC','2027-01-10' if a=='CLM' else '2027-02-10',None if a=='CLM' else '2027-01-05','pending' if a=='CLM' else 'approved','Synthetic review record')
    ins('advocacy_feedback',a,'FB01','product_feedback','Request connector error visibility','not_applicable','open')
for a,opening,contraction,expansion in [('NEX',11000000,0,1000000),('AXI',9000000,0,600000),('CLM',8400000,0,0),('MED',7400000,200000,0),('VEC',4200000,0,600000)]:
    ins('renewal',a,'2026-10-01',opening,0,contraction,expansion,'actual',None,'Synthetic closed quarter; not real commercial results')
ins('risk','CLM','RISK01','C02','GRC','Unable to verify current cloud evidence',4,4,None,None,'mitigate',None,'2027-01-14','open')
ins('ai_system','AXI','AI01','Customer-support summariser','Summarise synthetic support cases','GRC','high',None,'Human review required','review')
ins('opportunity','AXI','OP01','AI governance','Additional AI inventory workflows subject to confirmed need',3000000,'qualified',0.5)
ins('opportunity','NEX','OP02','Additional framework scope','Reusable controls across confirmed second scope',1800000,'identified',0.25)
lines.append('COMMIT;')
Path(__file__).with_name('seed.sql').write_text('\n'.join(lines)+'\n')
