"""Session-local customer lifecycle, change gates, and executive reports."""
from datetime import date, timedelta
from html import escape
from core import ASOF, NOW, account, accounts, rows, one, controls, readiness, health, roi, log

def initialize(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS milestone (
      account_id TEXT NOT NULL REFERENCES account(id), id TEXT NOT NULL,
      phase TEXT NOT NULL, title TEXT NOT NULL, owner TEXT NOT NULL,
      due_date TEXT NOT NULL, predecessor TEXT, gate TEXT NOT NULL,
      status TEXT NOT NULL CHECK(status IN ('planned','blocked','complete')),
      evidence_note TEXT, completed_date TEXT,
      PRIMARY KEY(account_id,id),
      FOREIGN KEY(account_id,predecessor) REFERENCES milestone(account_id,id),
      CHECK(status!='complete' OR (evidence_note IS NOT NULL AND completed_date IS NOT NULL))
    );
    """)
    with db:
        for a in accounts(db):
            aid=a['id']
            start=date.fromisoformat(a['start_date'])
            initial=[
                ('M01','Onboarding','Kickoff and scope alignment','CSM + GRC lead',7,None,'manual'),
                ('M02','Onboarding','Integration and least-privilege validation','Cloud engineering',14,'M01','manual'),
                ('M03','Onboarding','First evidence review with customer','GRC lead',30,'M02','manual'),
            ]
            for mid,phase,title,owner,days,pred,gate in initial:
                d=(start+timedelta(days=days)).isoformat()
                db.execute("INSERT OR IGNORE INTO milestone VALUES(?,?,?,?,?,?,?,?,?,?,?)",(aid,mid,phase,title,owner,d,pred,gate,'complete','Historical synthetic onboarding record — customer acknowledged milestone.',d))
            review=date(2027,1,12)
            plan=[
                ('M04','Days 0–30','Confirm current mutual success plan','CSM + sponsor',7,'M03','manual'),
                ('M05','Days 0–30','Re-establish fresh control coverage ≥80%','Engineering + GRC',14,'M04','readiness'),
                ('M06','Days 31–60','Validate effort-reduction target with customer','GRC lead + finance',35,'M05','goal'),
                ('M07','Days 61–90','Account review and next commercial decision','CSM + CFO',75,'M06','manual'),
            ]
            for mid,phase,title,owner,days,pred,gate in plan:
                due=review+timedelta(days=days)
                if aid=='CLM' and mid in ('M06','M07'):
                    due=min(due,date.fromisoformat(a['renewal_date'])-timedelta(days=7 if mid=='M06' else 3))
                    phase='Renewal acceleration'
                db.execute("INSERT OR IGNORE INTO milestone VALUES(?,?,?,?,?,?,?,?,?,?,?)",(aid,mid,phase,title,owner,due.isoformat(),pred,gate,'planned',None,None))

def milestones(db,a):
    return rows(db,'select * from milestone where account_id=? order by id',(a,))

def milestone_gate(db,a,m):
    if m['predecessor'] and one(db,'select status from milestone where account_id=? and id=?',(a,m['predecessor']))['status']!='complete':
        return 'Complete prerequisite '+m['predecessor']+' first.'
    if m['gate']=='readiness' and (readiness(db,a) or 0)<80:
        return 'Selected-control readiness must reach 80% before sign-off.'
    if m['gate']=='goal' and one(db,'select status from success_goal where account_id=? and id=?',(a,'G01'))['status']!='achieved':
        return 'Record measured effort at or below the customer target.'
    return None

def record_milestone(db,a,mid,status,note):
    if status not in ('blocked','complete'):raise ValueError('Choose blocked or complete.')
    m=one(db,'select * from milestone where account_id=? and id=?',(a,mid))
    if m['status']=='complete':raise ValueError('Completed historical sign-offs cannot be overwritten.')
    if not note.strip():raise ValueError('Record a blocker or customer-confirmed proof.')
    if status=='complete':
        error=milestone_gate(db,a,m)
        if error:raise ValueError(error)
    with db:
        db.execute('update milestone set status=?, evidence_note=?, completed_date=? where account_id=? and id=?',(status,note.strip(),ASOF.isoformat() if status=='complete' else None,a,mid))
        log(db,a,'milestone_'+status,mid,{'note':note.strip(),'gate':m['gate']})

def time_to_value(db,a):
    """Historical demo elapsed days to first customer evidence review."""
    m=one(db,"select completed_date from milestone where account_id=? and id='M03'",(a,))
    return (date.fromisoformat(m['completed_date'])-date.fromisoformat(account(db,a)['start_date'])).days if m['completed_date'] else None

def qbr_html(db,a,inputs):
    """Portable print-friendly HTML; no remote assets, all dynamic data escaped."""
    acc=account(db,a)
    h,stat,components,flag=health(db,a)
    goal=one(db,"select * from success_goal where account_id=? and id='G01'",(a,))
    forecast=one(db,"select * from renewal where account_id=? and outcome='forecast'",(a,))
    before,after,rate,fee,impl=inputs
    value=roi(*inputs)
    c=controls(db,a)
    def e(x):return escape(str(x if x is not None else '—'))
    def table(headers,data):
        return '<table><thead><tr>'+''.join('<th>'+e(i)+'</th>' for i in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+e(i)+'</td>' for i in row)+'</tr>' for row in data)+'</tbody></table>'
    money=lambda x:f'${x:,.0f}'
    open_count=sum(x['active_task'] for x in c)
    pending=[m for m in milestones(db,a) if m['status']!='complete']
    support=rows(db,'select id,title,state,owner from support_case where account_id=?',(a,)) if db.execute("select 1 from sqlite_master where type='table' and name='support_case'").fetchone() else []
    risk=rows(db,'select description,treatment,status,owner_id from risk where account_id=?',(a,))
    return f"""<!doctype html><html lang="en"><meta charset="utf-8"><title>{e(acc['name'])} | Account Review</title>
<style>body{{font:15px/1.5 Arial,sans-serif;color:#182942;max-width:1000px;margin:40px auto;padding:0 28px}}header{{background:#15243B;color:white;padding:28px;border-radius:10px}}h1{{margin:0}}h2{{font-size:20px;margin-top:30px;border-bottom:1px solid #d9e0ed;padding-bottom:6px}}.metrics{{display:flex;gap:12px;flex-wrap:wrap;margin:20px 0}}.metric{{flex:1;min-width:130px;background:#edf2fc;padding:14px;border-radius:8px}}.metric strong{{display:block;font-size:23px}}table{{border-collapse:collapse;width:100%;font-size:13px}}th,td{{text-align:left;vertical-align:top;padding:9px;border-bottom:1px solid #dce4ef}}th{{background:#edf2fc}}.note{{color:#5c6b81;font-size:12px}}@media print{{body{{margin:0;padding:0}}header{{background:white;color:#15243B}}tr{{break-inside:avoid}}h2{{break-after:avoid}}}}</style>
<header><small>TRUST TO VALUE · EXECUTIVE CUSTOMER REVIEW</small><h1>{e(acc['name'])}</h1><div>12 January 2027 · Synthetic account · Prepared by Soumika Dhar</div></header>
<div class="metrics"><div class="metric">Contract ARR<strong>{money(acc['arr_cents']/100)}</strong></div><div class="metric">Health<strong>{h}/100</strong>{e(stat)}</div><div class="metric">Control readiness<strong>{components['Readiness']}%</strong></div><div class="metric">Renewal assumption<strong>{forecast['probability']:.0%}</strong></div></div>
<h2>Executive sponsor | decisions sought</h2><p>{e(acc['objective'])}</p><p>Renewal {e(acc['renewal_date'])}; audit target {e(acc['audit_target_date'])}. Review the mutual action plan and agree the commercial decision owner. Forecast rationale: {e(forecast['forecast_note'])}</p>
<h2>Finance | outcome and value scenario</h2><p>Recorded synthetic effort: {e(goal['actual'])} h/month versus target {e(goal['target'])} h/month. Model inputs (editable, separate from recorded measurement): {before:g} → {after:g} h/month at {money(rate)}/hour; platform {money(fee)}, implementation {money(impl)}.</p><p>Annual labour productivity value: <b>{money(value['benefit'])}</b> · first-year cost {money(value['cost'])} · ROI <b>{value['roi']:.1f}%</b>. Not verified cash savings.</p>
<h2>GRC and engineering | assurance exceptions</h2><p>{open_count} open remediation tasks; selected controls are not a complete audit scope.</p>{table(['Control','State','Evidence reference','Owner'],[(x['id']+' '+x['title'],x['status'],x['evidence_id'],x['owner_id']) for x in c])}
<h2>Open operational decisions</h2>{table(['Support case','State','Owner'],[(x['id']+' '+x['title'],x['state'],x['owner']) for x in support]) if support else '<p>No seeded support case.</p>'}{table(['Risk','Treatment','Status','Owner'],[(x['description'],x['treatment'],x['status'],x['owner_id']) for x in risk]) if risk else '<p>No explicit seeded risk record.</p>'}
<h2>Mutual action plan | next decisions</h2>{table(['Milestone','Owner','Due','State','Blocker / evidence'],[(m['title'],m['owner'],m['due_date'],m['status'],m['evidence_note']) for m in pending])}
<p class="note">Independent portfolio simulation. No live audit, certifications, real customer data, or guaranteed renewal. Editable model assumptions must be validated by accountable stakeholders. Print to PDF using the browser if desired.</p></html>"""
