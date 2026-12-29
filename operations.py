"""Operational playbooks: synthetic support escalation and commercial qualification."""
from core import NOW, rows, one, controls, log

def initialize_ops(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS support_case (
        account_id TEXT NOT NULL REFERENCES account(id), id TEXT NOT NULL,
        title TEXT NOT NULL, severity TEXT NOT NULL, owner TEXT NOT NULL,
        opened_at TEXT NOT NULL, update_due TEXT NOT NULL, state TEXT NOT NULL,
        note TEXT NOT NULL, PRIMARY KEY(account_id,id),
        CHECK(state IN ('open','acknowledged','diagnosed','verified','resolved'))
    );
    CREATE TABLE IF NOT EXISTS commercial_review (
        account_id TEXT NOT NULL, opportunity_id TEXT NOT NULL,
        need TEXT NOT NULL, sponsor TEXT NOT NULL, budget TEXT NOT NULL,
        next_step TEXT NOT NULL, updated_at TEXT NOT NULL,
        PRIMARY KEY(account_id,opportunity_id),
        FOREIGN KEY(account_id,opportunity_id) REFERENCES opportunity(account_id,id)
    );
    """)
    with db:
        db.execute("""INSERT OR IGNORE INTO support_case VALUES
        ('CLM','SUP01','AWS connector — evidence collection AccessDenied','P2','Support engineering',
        '2027-01-12T10:30:00Z','2027-01-12T11:30:00Z','open',
        'Customer audit readiness blocked. No evidence of data exposure or application outage.')""")

def cases(db,a):
    return rows(db,'select * from support_case where account_id=? order by id',(a,))

def advance_case(db,a,cid,target,note):
    c=one(db,'select * from support_case where account_id=? and id=?',(a,cid))
    transitions={'open':'acknowledged','acknowledged':'diagnosed','diagnosed':'verified','verified':'resolved'}
    if transitions.get(c['state'])!=target:
        raise ValueError('Advance one stage at a time; resolved cases cannot be reopened here.')
    if not note.strip():raise ValueError('Document the evidence or communication.')
    if target=='verified':
        conn=one(db,"select status from connector where account_id=? and id='AWS'",(a,))
        checks=[x for x in controls(db,a) if x['source_type']=='aws' and x['applicable']]
        if conn['status']!='connected' or not checks or any(x['status']!='pass' for x in checks):
            raise ValueError('Verify connector recovery and passing AWS evidence before advancing.')
    with db:
        db.execute('update support_case set state=?,note=? where account_id=? and id=?',(target,note.strip(),a,cid))
        log(db,a,'support_'+target,cid,{'note':note.strip(),'owner':c['owner']})

def risk_review(db,a,rid,likelihood,impact,treatment,note,status):
    r=one(db,'select * from risk where account_id=? and id=?',(a,rid))
    if not note.strip():raise ValueError('Record reviewer rationale and evidence.')
    if likelihood not in range(1,6) or impact not in range(1,6):raise ValueError('Risk scales are 1–5.')
    if status not in ('open','monitoring','closed') or treatment not in ('mitigate','accept','transfer','avoid'):raise ValueError('Invalid decision.')
    if status=='closed' and r['control_id']:
        c=next(c for c in controls(db,a) if c['id']==r['control_id'])
        if c['status']!='pass' or c['active_task']:
            raise ValueError('Linked control must pass and remediation must be reviewer-closed.')
    with db:
        db.execute('update risk set residual_likelihood=?,residual_impact=?,treatment=?,acceptance_note=?,status=? where account_id=? and id=?',(likelihood,impact,treatment,note.strip() if treatment=='accept' else None,status,a,rid))
        log(db,a,'risk_review',rid,{'likelihood':likelihood,'impact':impact,'treatment':treatment,'status':status,'rationale':note.strip()})

def qualify(db,a,oid,stage,probability,need,sponsor,budget,next_step):
    o=one(db,'select * from opportunity where account_id=? and id=?',(a,oid))
    if o['stage'] in ('won','lost'):raise ValueError('Closed opportunities cannot be changed.')
    if stage not in ('identified','qualified','proposed','lost'):raise ValueError('Booking revenue is outside this simulation.')
    if stage in ('qualified','proposed') and not all(x.strip() for x in (need,sponsor,budget,next_step)):
        raise ValueError('Qualification requires documented need, sponsor, budget/timing and next step.')
    if stage=='proposed' and o['stage']=='identified':
        raise ValueError('Qualify the opportunity before proposal.')
    if not next_step.strip():raise ValueError('Document next step or loss rationale.')
    if not 0<=probability<=1 or (stage=='lost' and probability!=0):
        raise ValueError('Probability must be 0–100%; lost requires 0%.')
    with db:
        db.execute('update opportunity set stage=?,probability=? where account_id=? and id=?',(stage,probability,a,oid))
        db.execute('INSERT INTO commercial_review VALUES(?,?,?,?,?,?,?) ON CONFLICT(account_id,opportunity_id) DO UPDATE SET need=excluded.need,sponsor=excluded.sponsor,budget=excluded.budget,next_step=excluded.next_step,updated_at=excluded.updated_at',(a,oid,need.strip(),sponsor.strip(),budget.strip(),next_step.strip(),NOW))
        log(db,a,'opportunity_review',oid,{'stage':stage,'probability':probability,'next_step':next_step.strip()})
