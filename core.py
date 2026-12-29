"""Synthetic customer success engine. SQLite per session; no external services."""
import sqlite3, json, hashlib, uuid
from datetime import date, datetime, timezone
from pathlib import Path
BASE=Path(__file__).parent
ASOF=date(2027,1,12)
NOW='2027-01-12T12:00:00Z'
def connect():
    db=sqlite3.connect(':memory:',check_same_thread=False)
    db.row_factory=sqlite3.Row
    with db:
        for f in ('schema.sql','seed.sql'): db.executescript((BASE/'data'/f).read_text())
    return db
def rows(db,sql,args=()):
    return [dict(r) for r in db.execute(sql,args)]
def one(db,sql,args=()):
    return dict(db.execute(sql,args).fetchone())
def account(db,a):return one(db,'select * from account where id=?',(a,))
def accounts(db):return rows(db,'select * from account order by arr_cents desc')
def uid(prefix):return prefix+'-'+uuid.uuid4().hex[:12]
def log(db,a,action,obj,detail):
    db.execute('insert into activity_log(account_id,occurred_at,actor,action,object_id,detail_json) values(?,?,?,?,?,?)',(a,NOW,'Demo CSM / reviewer',action,obj,json.dumps(detail,sort_keys=True)))
def evaluate(rule,payload,collected,ttl,verified='accepted',applicable=True,connector='connected'):
    if not applicable:return 'not_applicable','Excluded with documented scope'
    if verified!='accepted' or not isinstance(payload,dict):return 'unknown','Evidence missing, malformed or unreviewed'
    try:
        age=(datetime.fromisoformat(NOW.replace('Z','+00:00'))-datetime.fromisoformat(collected.replace('Z','+00:00'))).total_seconds()/86400
    except (TypeError,ValueError,AttributeError):return 'unknown','Invalid timestamp'
    if age<0:return 'unknown','Future-dated evidence'
    if age>ttl:return 'stale','Evidence outside freshness limit'
    if connector!='connected':return 'unknown','Connector cannot verify current coverage'
    names=['block_public_acls','ignore_public_acls','block_public_policy','restrict_public_buckets'] if rule=='s3_block' else ['public_db_ingress'] if rule=='db_ingress' else [rule]
    if not all(type(payload.get(k)) is bool for k in names):return 'unknown','Missing or invalid required boolean'
    passed=all(payload[k] for k in names) if rule!='db_ingress' else not payload[names[0]]
    return ('pass','Fresh fixture meets selected predicate') if passed else ('fail','Fresh fixture fails selected predicate')
def controls(db,a):
    return rows(db,"""select c.*,ac.owner_id,ac.applicable,ev.status,ev.reason,ev.evidence_id,e.collected_at,e.payload_json,e.sha256,e.verification,
    (select count(*) from remediation r where r.account_id=ac.account_id and r.control_id=c.id and r.status!='closed') active_task
    from account_control ac join control c on ac.control_id=c.id
    left join evaluation ev on ev.account_id=ac.account_id and ev.control_id=c.id and ev.rowid=(select rowid from evaluation where account_id=ac.account_id and control_id=c.id order by evaluated_at desc,rowid desc limit 1)
    left join evidence e on ev.account_id=e.account_id and ev.evidence_id=e.id
    where ac.account_id=? order by c.id""",(a,))
def scan(db,a,control_ids=None,fresh=False):
    """Re-evaluate existing evidence or insert known-good fixture. Retain history; open tasks idempotently."""
    with db:
        for c in controls(db,a):
            if control_ids is not None and c['id'] not in control_ids:continue
            payload=json.loads(c['payload_json']) if c['payload_json'] else None
            eid=c['evidence_id']; collected=c['collected_at']; verified=c['verification']
            connid='AWS' if c['source_type']=='aws' else 'GH' if c['source_type']=='github' else None
            connstatus=one(db,'select status from connector where account_id=? and id=?',(a,connid))['status'] if connid else 'connected'
            if fresh:
                if c['rule_key']=='s3_block':payload={k:True for k in ['block_public_acls','ignore_public_acls','block_public_policy','restrict_public_buckets']}
                elif c['rule_key']=='db_ingress':payload={'public_db_ingress':False}
                else:payload={c['rule_key']:True}
                eid=uid('E'); collected=NOW; verified='accepted'
                p=json.dumps(payload,sort_keys=True,separators=(',',':'))
                db.execute('insert into evidence values(?,?,?,?,?,?,?,?,?)',(a,eid,c['id'],connid,collected,p,hashlib.sha256(p.encode()).hexdigest(),'synthetic_fixture' if connid else 'manual_review',verified))
            status,reason=evaluate(c['rule_key'],payload,collected,c['freshness_days'],verified,bool(c['applicable']),connstatus)
            # SQLite unique key includes timestamp and evaluator version; use unique scan timestamp suffix via monotonic sequence.
            n=db.execute('select count(*) from evaluation where account_id=? and control_id=?',(a,c['id'])).fetchone()[0]
            stamp=f'2027-01-12T12:00:00.{n:06d}Z'
            # same-day timestamps are ISO; latest sorted among our scans, seed at 09:00.
            db.execute('insert into evaluation values(?,?,?,?,?,?,?,?)',(a,uid('EV'),c['id'],eid,stamp,status,reason,'1.0'))
            if status in ('fail','unknown','stale'):
                active=db.execute("select id from remediation where account_id=? and control_id=? and status!='closed'",(a,c['id'])).fetchone()
                if active:db.execute('update remediation set detail=? where account_id=? and id=?',(reason,a,active[0]))
                else:db.execute('insert into remediation values(?,?,?,?,?,?,?,?,?)',(a,uid('R'),c['id'],c['owner_id'],NOW,'2027-01-14',None,'open',reason))
            log(db,a,'evaluate',c['id'],{'status':status,'evidence':eid,'reason':reason})
def recover_aws(db,a):
    with db:
        db.execute("update connector set status='connected',last_success_at=?,error_code=null where account_id=? and id='AWS'",(NOW,a))
        log(db,a,'connector_recovered','AWS',{'fixture':'known-good configuration','simulation':True})
        scan(db,a,[c['id'] for c in controls(db,a) if c['source_type']=='aws'],fresh=True)
def confirm_task(db,a,cid):
    c=next(c for c in controls(db,a) if c['id']==cid)
    if c['status']!='pass':raise ValueError('Fresh passing evaluation required before close')
    with db:
        db.execute("update remediation set status='closed',closed_at=? where account_id=? and control_id=? and status!='closed'",(NOW,a,cid))
        log(db,a,'reviewer_closed',cid,{'evidence':c['evidence_id']})
def readiness(db,a):
    c=[x for x in controls(db,a) if x['applicable']]
    return round(100*sum(x['status']=='pass' for x in c)/len(c),1) if c else None
def health(db,a):
    usage=rows(db,"select * from feature_usage where account_id=? and period_start='2026-12-01'",(a,))
    adopt=sum(min(100,u['events']/u['target_events']*100) for u in usage)/len(usage) if usage else None
    rd=readiness(db,a)
    stakeholders=rows(db,"select * from stakeholder where account_id=? and id in ('GRC','CFO')",(a,))
    def recency(s):
        if not s['last_contact']:return 0
        d=(ASOF-date.fromisoformat(s['last_contact'])).days
        return 100 if d<=14 else 60 if d<=30 else 20
    eng=sum(recency(s) for s in stakeholders)/len(stakeholders) if stakeholders else None
    goals=rows(db,'select * from success_goal where account_id=?',(a,))
    prog=[max(0,min(100,100*(g['actual']-g['baseline'])/(g['target']-g['baseline']))) for g in goals if g['actual'] is not None and g['target']!=g['baseline']]
    goal=sum(prog)/len(prog) if prog else None
    commercial=one(db,"select probability from renewal where account_id=? and outcome='forecast'",(a,))['probability']*100
    metrics={'Adoption':adopt,'Readiness':rd,'Engagement':eng,'Goal progress':goal,'Commercial':commercial}
    weights=[.25,.30,.15,.15,.15]
    total=sum(v*w for v,w in zip(metrics.values(),weights) if v is not None)/sum(w for v,w in zip(metrics.values(),weights) if v is not None)
    flag=any(c['status']=='fail' and c['severity']=='critical' for c in controls(db,a)) or bool(db.execute("select 1 from connector where account_id=? and status='error'",(a,)).fetchone())
    status='At risk' if flag or total<60 else 'Watch' if total<80 else 'Healthy'
    return round(total,1),status,metrics,flag
def portfolio(db):
    out=[]
    for a in accounts(db):
        h,s,m,f=health(db,a['id'])
        out.append({**a,'health':h,'status':s,'readiness':m['Readiness'],'days':(date.fromisoformat(a['renewal_date'])-ASOF).days,'flag':f})
    return sorted(out,key=lambda x:(not x['flag'],x['status']!='At risk',x['days'],-x['arr_cents']))
def cohort(db):
    v=one(db,"select sum(opening_arr_cents) opening,sum(churn_cents) churn,sum(contraction_cents) contraction,sum(expansion_cents) expansion from renewal where outcome='actual'")
    return {**v,'grr':100*(v['opening']-v['churn']-v['contraction'])/v['opening'],'nrr':100*(v['opening']-v['churn']-v['contraction']+v['expansion'])/v['opening']}
def roi(before,after,rate,fee,implementation):
    benefit=(before-after)*rate*12; cost=fee+implementation
    return {'hours':(before-after)*12,'benefit':benefit,'cost':cost,'net':benefit-cost,'roi':100*(benefit-cost)/cost if cost>0 else None,'payback':12*cost/benefit if benefit>0 else None}
def brief(db,a):
    acc=account(db,a); h,s,m,flag=health(db,a)
    c=controls(db,a)
    return f"""# {acc['name']} | Account review — 12 Jan 2027 (synthetic)
**Objective:** {acc['objective']}
**ARR:** ${acc['arr_cents']/100:,.0f} • **Renewal:** {acc['renewal_date']} • **Audit target:** {acc['audit_target_date']}
**Health:** {h}/100 ({s}) • **Selected-control readiness:** {m['Readiness']}%

## Evidence and exceptions
"""+"\n".join(f"- {x['id']} {x['title']}: {x['status']} — evidence {x['evidence_id'] or 'none'}; {x['reason']}" for x in c)+"""
## Decision and next steps
- Confirm technical ownership and fresh evidence. Close tasks only after reviewer confirmation.
- Validate actual customer outcomes and upcoming audit dependencies with the GRC lead.
- Rebuild CFO value case and review forecast assumptions explicitly.
- No audit certification, monetary savings, or renewal is guaranteed.
"""
