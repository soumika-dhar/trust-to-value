from __future__ import annotations
import html, json, os
from ui_theme import STYLE, header, FLOW, PAUSE, ambient, INTRO
from walkthrough import STEPS, PAGE_HELP
from framework_mapping import SOURCES, MAP, AI_MAP, mapped_controls, SOC, ISO, GDPR, AI, HIPAA, NIST, FRAMEWORK_SUMMARIES
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from core import *
from lifecycle import initialize, milestones, milestone_gate, record_milestone, time_to_value, qbr_html
from operations import initialize_ops, cases, advance_case, risk_review, qualify

st.set_page_config(page_title="Trust to Value | Operations Console",layout="wide",page_icon="◆",initial_sidebar_state="collapsed")
if 'db' not in st.session_state:st.session_state.db=connect()
db=st.session_state.db
initialize(db)
initialize_ops(db)
if 'nav' not in st.session_state:st.session_state.nav='Welcome'
if 'selected_account' not in st.session_state:st.session_state.selected_account='CLM'
st.markdown(STYLE+ambient(),unsafe_allow_html=True)
def esc(v):return html.escape(str(v))
def usd(c):return f"${c/100:,.0f}"
def dollar(v):return f"-${abs(v):,.0f}" if v<0 else f"${v:,.0f}"
def status_html(s):
    cls='good' if s.lower() in ('healthy','pass','connected','closed','approved','complete') else 'risk' if s.lower() in ('at risk','fail','error','negative','blocked') else 'watch' if s.lower() in ('watch','stale','in_progress','pending') else 'unknown'
    return f'<span class="status {cls}">{esc(s.replace("_"," ").title())}</span>'
def heading(title,sub,kicker=None):
    if kicker:st.markdown(f'<div class="kicker">{esc(kicker)}</div>',unsafe_allow_html=True)
    st.title(title)
    st.markdown(f'<div class="subhead">{esc(sub)}</div>',unsafe_allow_html=True)
    if title in PAGE_HELP:
        label,description=PAGE_HELP[title]
        st.markdown(f'<div class="guide-hint"><b>{esc(label)}</b> — {esc(description)}</div>',unsafe_allow_html=True)
def book(headers,records):
    st.markdown('<div class="tablewrap"><table class="book"><thead><tr>'+''.join(f'<th>{esc(h)}</th>' for h in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in rec)+'</tr>' for rec in records)+'</tbody></table></div>',unsafe_allow_html=True)
def metrics(values):
    for col,(label,val,delta) in zip(st.columns(len(values)),values):
        col.metric(label,val,delta=delta)
def chart(fig,height=260):
    fig.update_layout(height=height,margin=dict(l=10,r=10,t=12,b=18),paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',font=dict(family='Arial',size=16,color='#435873'),showlegend=False)
    st.plotly_chart(fig,width='stretch',config={'displayModeBar':False})
def go_page(page,customer=None):
    st.session_state.nav=page
    if customer:st.session_state.selected_account=customer
def go_tech(tab):
    st.session_state.assurance_default=tab
    go_page('Technical assurance')
def go_framework(fw, customer=None):
    if customer:st.session_state.selected_account=customer
    st.session_state['framework-'+st.session_state.selected_account]=fw
    go_tech('Framework crosswalk')
def start_tour():
    st.session_state.tour_step=0
    st.session_state.tour_active=True
    go_page('Guided tour','CLM')
def tour_step(delta):
    st.session_state.tour_step=max(0,min(len(STEPS)-1,st.session_state.get('tour_step',0)+delta))
    st.session_state.tour_active=True
    go_page('Guided tour')
def visit_tour_workspace():
    step=STEPS[st.session_state.get('tour_step',0)]
    st.session_state.tour_active=True
    if step['tab']:st.session_state.assurance_default=step['tab']
    go_page(step['page'],step['customer'])
def finish_tour():
    st.session_state.tour_active=False
    go_page('Portfolio','CLM')
def select_account():
    a=st.session_state.selected_account
    return a,account(db,a)
def banner(a):
    acc=account(db,a); h,s,m,flag=health(db,a)
    st.markdown(f'<div class="account-banner"><h2>{esc(acc["name"])} &nbsp; {status_html(s)}</h2><p>{esc(acc["sector"])} · {esc(acc["segment"])} · {esc(acc["objective"])}</p></div>',unsafe_allow_html=True)
    metrics([('Annual contract',usd(acc['arr_cents']),None),('Account health',f'{h:.1f}/100',None),('Control readiness',f'{m["Readiness"]:.1f}% ',None),('Days to renewal',str((date.fromisoformat(acc['renewal_date'])-ASOF).days),None)])
st.markdown(header(),unsafe_allow_html=True)
def sync_nav():
    if st.session_state.nav=='Scenario lab':st.session_state.selected_account='CLM'
    if st.session_state.nav=='Guided tour':st.session_state.tour_active=True
nav=st.radio('Workspace navigation',['Welcome','Portfolio','Technical assurance','Success plans','Value & renewals','Governance','Scenario lab','Guided tour'],horizontal=True,key='nav',label_visibility='collapsed',on_change=sync_nav)
ids=[x['id'] for x in accounts(db)]
# Always rendered, with one canonical key. Navigation never destroys the selected account.
st.selectbox("Customer account",ids,format_func=lambda x:account(db,x)['name'],key='selected_account',
             disabled=nav in ('Welcome','Scenario lab'),help='The guided scenario is fixed to CloudMesh.')
if nav=='Welcome':
    st.markdown('<style>.st-key-selected_account{display:none!important}</style>',unsafe_allow_html=True)
if st.toggle('Pause decorative motion',key='pause_motion',help='Motion is also disabled when your device requests reduced motion.'):st.markdown(PAUSE,unsafe_allow_html=True)
st.caption('Release 0.8 · All customers and account data are fictional · Simulation snapshot: 12 Jan 2027')
if st.session_state.get('tour_active',False) and nav!='Guided tour':
    n=st.session_state.get('tour_step',0)
    tc1,tc2=st.columns([2,1])
    with tc1:st.markdown(f'**Guided walkthrough · Step {n+1} of {len(STEPS)}:** {STEPS[n]["title"]}')
    with tc2:st.button('Return to guided walkthrough',on_click=go_page,args=('Guided tour',),width='stretch')
if nav=='Welcome':
    st.markdown(INTRO,unsafe_allow_html=True)
    c1,c2=st.columns([1,1])
    with c1:st.button('Start guided walkthrough',type='primary',on_click=start_tour,width='stretch')
    with c2:st.button('Enter operations console',on_click=go_page,args=('Portfolio',),width='stretch')
    st.markdown(FLOW,unsafe_allow_html=True)
    st.subheader('What you will experience')
    for col,(title,description) in zip(st.columns(3),[
        ('Technical assurance','Investigate AWS evidence, assess mapped controls and coordinate verified remediation.'),
        ('Customer success','Prioritise five fictional accounts, manage adoption and document a mutual success plan.'),
        ('Commercial value','Translate security outcomes into ROI, renewal planning and executive business reviews.')]):
        with col:st.markdown(f'<div class="intro-tile"><b>{esc(title)}</b><p>{esc(description)}</p></div>',unsafe_allow_html=True)
    st.subheader('Compliance and risk coverage')
    st.caption('Six selected standards, regulations and frameworks — each with a distinct purpose. The project is not a certification or compliance determination.')
    entries=list(FRAMEWORK_SUMMARIES.items())
    for offset in (0,3):
        for col,(fw,(name,desc)) in zip(st.columns(3),entries[offset:offset+3]):
            with col:
                st.markdown(f'<div class="framework-tile"><b>{esc(name)}</b><p>{esc(desc)}</p></div>',unsafe_allow_html=True)
                st.button('Explore '+name,key='intro-fw-'+name,on_click=go_framework,args=(fw,'MED' if fw==HIPAA else 'AXI' if fw==AI else 'CLM'),width='stretch')
    st.info('Independent portfolio by Soumika Dhar. Built with Streamlit, Python, SQLite and GitHub. All accounts, evidence and financial outcomes are fictional. The public AWS lab uses simulated SDK responses; an optional read-only collector can run locally with an authorized AWS account.')
elif nav=='Portfolio':
    heading('Portfolio overview','Monitor your customer book, renewal exposure, adoption and technical health.','Customer intelligence')
    st.markdown('<div class="guide-card"><strong>From cloud security evidence to customer value</strong><p>Meet five fictional B2B SaaS customers. Step into the role of a customer success manager at a compliance automation company: diagnose cloud evidence gaps, map controls to standards, coordinate remediation, improve adoption and defend renewal value.</p></div>',unsafe_allow_html=True)
    st.button('Start guided walkthrough',type='primary',on_click=start_tour,width='stretch')
    p=portfolio(db); co=cohort(db)
    total=sum(a['arr_cents'] for a in p); at_risk=sum(a['arr_cents'] for a in p if a['status']=='At risk')
    metrics([('Managed ARR',usd(total),None),('ARR at risk',usd(at_risk),None),('Gross retention',f'{co["grr"]:.1f}%',None),('Net retention',f'{co["nrr"]:.1f}%',None)])
    with st.expander('Understand the four portfolio metrics'):
        st.markdown('**Managed ARR (annual recurring revenue):** combined annual subscription value of the five fictional accounts. **ARR at risk:** value of accounts identified as at risk, not a confirmed loss. **Gross retention (GRR):** retained recurring revenue from the historical cohort, excluding expansion. **Net retention (NRR):** retained recurring revenue including expansion. Retention measures describe the fictional historical cohort; they are not the renewal forecast.')
    clm=next(a for a in p if a['id']=='CLM')
    if clm['flag']:
        st.markdown('<div class="alert"><b>PRIORITY ACCOUNT</b><p><strong>CloudMesh</strong> · AWS connector AccessDenied · 45 days until renewal · review evidence gaps and commercial impact.</p></div>',unsafe_allow_html=True)
    else:
        st.info('CloudMesh AWS connection recovered in this simulation. Independent failed controls and commercial risk still require review.')
    st.markdown(FLOW,unsafe_allow_html=True)
    q1,q2,q3=st.columns(3)
    with q1:st.button('Run guided CloudMesh recovery',type='primary',on_click=go_page,args=('Scenario lab','CLM'),width='stretch')
    with q2:st.button('Run AWS evidence scan',on_click=go_tech,args=('AWS SDK integration',),width='stretch')
    with q3:st.button('Explore framework crosswalk',on_click=go_tech,args=('Framework crosswalk',),width='stretch')
    left,right=st.columns([2.4,1.25],gap='medium')
    with left:
        st.subheader('Book of business')
        status_filter=st.radio('Filter account status',['All','At risk','Watch','Healthy'],horizontal=True,label_visibility='collapsed')
        displayed=[a for a in p if status_filter=='All' or a['status']==status_filter]
        rec=[]
        for a in displayed:
            rec.append([esc(a['name'])+f'<small>{esc(a["sector"])}</small>',usd(a['arr_cents']),f'<span class="bar"><i style="width:{a["health"]}%"></i></span>{a["health"]:.0f}',status_html(a['status']),f'{a["readiness"]:.1f}%',str(a['days'])+'d'])
        book(['Customer','ARR','Health','Status','Readiness','Renewal'],rec)
        st.caption('Health is a weighted heuristic; commercial assumption, usage, engagement, goal progress and readiness contribute. Not a churn prediction.')
        st.button('Open technical assurance',width='stretch',on_click=go_page,args=('Technical assurance',))
    with right:
        st.subheader('Portfolio analytics')
        mode=st.radio('Compare accounts by',['ARR','Health','Readiness'],horizontal=True,key='portfolio_chart_mode')
        colors=['#C78944' if a['status']=='At risk' else '#3155DB' for a in p]
        if mode=='ARR':
            vals=[a['arr_cents']/100/1000 for a in p]; labels=[usd(a['arr_cents']) for a in p]; fmt='$%{x:.0f}k'
        elif mode=='Health':
            vals=[a['health'] for a in p];labels=[f"{a['health']:.1f}/100" for a in p];fmt='%{x:.1f}/100'
        else:
            vals=[a['readiness'] for a in p];labels=[f"{a['readiness']:.1f}%" for a in p];fmt='%{x:.1f}%'
        fig=go.Figure(go.Bar(x=vals[::-1],y=[a['name'] for a in p][::-1],orientation='h',marker_color=colors[::-1],text=labels[::-1],textposition='auto',textfont=dict(size=16),hovertemplate='%{y}: '+fmt+'<extra></extra>'))
        if mode=='ARR':fig.update_xaxes(ticksuffix='k',tickprefix='$')
        elif mode=='Readiness':fig.update_xaxes(ticksuffix='%',range=[0,105])
        else:fig.update_xaxes(range=[0,105])
        fig.update_xaxes(showgrid=True,gridcolor='#E8EBF0');chart(fig,335)
        opp=rows(db,"select * from opportunity where stage not in ('won','lost')")
        st.markdown(f'<div class="step"><b>Expansion pipeline · {usd(sum(o["incremental_arr_cents"] for o in opp))}</b><p>Weighted potential {usd(sum(o["incremental_arr_cents"]*o["probability"] for o in opp))} · not booked revenue</p></div>',unsafe_allow_html=True)
    st.subheader('Portfolio operating OKRs')
    n=len(p)
    achieved=sum(1 for a in p if one(db,'select status from success_goal where account_id=?',(a['id'],))['status']=='achieved')
    ready=sum(1 for a in p if a['readiness']>=80)
    total_controls=sum(len(controls(db,a['id'])) for a in p)
    passing=sum(sum(c['status']=='pass' for c in controls(db,a['id'])) for a in p)
    okrs=[('Accounts meeting measured effort goal',achieved,n,4,'accounts'),('Accounts at ≥80% selected-control readiness',ready,n,5,'accounts'),('Fresh passing selected controls',passing,total_controls,36,'controls')]
    book(['Key result','Current','Target','Progress'],[[esc(k),f'{a}/{d} {u}',f'{t}/{d}',f'<span class="bar"><i style="width:{min(100,100*a/t)}%"></i></span>{100*a/t:.0f}%'] for k,a,d,t,u in okrs])
    st.caption('Illustrative individual / portfolio targets. Actuals are calculated from the demo records; no claim of real pod performance.')
    st.subheader('Operating priorities')
    cols=st.columns(3)
    for col,t,d in zip(cols,['Resolve evidence gaps','Review executive value','Prepare renewals'],['Trace authentication failure to overdue controls and technical owners.','Compare actual effort to the baseline before presenting ROI.','Confirm assumptions, stakeholder alignment and next decision.']):
        col.markdown(f'<div class="step"><b>{t}</b><p>{d}</p></div>',unsafe_allow_html=True)

elif nav=='Technical assurance':
    heading('Technical assurance','Explore configuration evidence, integration status, control checks and remediation.','Assurance workspace')
    a,acc=select_account();banner(a)
    tabs=st.tabs(['Control ledger','Connectors & cloud architecture','Remediation','Risks & suppliers','Support escalation','Framework crosswalk','AWS SDK integration'],default=st.session_state.get('assurance_default','Control ledger'))
    with tabs[0]:
        c=controls(db,a); st.subheader('Selected control ledger')
        st.caption('Start here: Pass = current evidence meets the selected rule; Fail = rule not met; Stale = evidence too old; Unknown = cannot verify. A single passing check is not an audit certification.')
        stat=st.selectbox('Filter by status',['All','pass','fail','stale','unknown','not_applicable'])
        filtered=[x for x in c if stat=='All' or x['status']==stat]
        book(['Control','Source','Severity','Evaluation','Evidence','Active tasks'],[[esc(x['title'])+f'<small>{x["id"]}</small>',esc(x['source_type'].upper()),esc(x['severity'].title()),status_html(x['status'] or 'unknown'),esc((x['collected_at'] or 'None')[:10]),str(x['active_task'])] for x in filtered])
        st.caption('The selected controls are illustrative, not an audit opinion. Unknown and stale controls remain in the denominator.')
        cid=st.selectbox('Inspect control evidence',[x['id'] for x in c],format_func=lambda x:next(i['title'] for i in c if i['id']==x))
        x=next(i for i in c if i['id']==cid)
        l,r=st.columns([1.3,1])
        with l:
            st.code(json.dumps(json.loads(x['payload_json']) if x['payload_json'] else {},indent=2),language='json')
        with r:
            st.markdown(f'**{x["title"]}**')
            st.write(x['reason']);st.write(f'Owner: {x["owner_id"]} · TTL {x["freshness_days"]} days')
            st.caption(f'Evidence ID: {x["evidence_id"]} · SHA-256: {x["sha256"]}')
            if x['reference_url']:st.markdown(f'[AWS control reference]({x["reference_url"]})')
        if st.button('Re-evaluate current evidence',type='primary'):
            scan(db,a);st.rerun()
    with tabs[1]:
        conn=rows(db,'select * from connector where account_id=?',(a,))
        book(['Connector','Status','Last success','Error'],[[esc(x['id']),status_html(x['status']),esc(x['last_success_at'] or '—'),esc(x['error_code'] or '—')] for x in conn])
        st.subheader('Illustrative AWS architecture')
        st.markdown("""
<div style="background:white;border:1px solid #E1E5EC;padding:16px;border-radius:12px">
<svg viewBox="0 0 900 300" width="100%" role="img" aria-label="AWS architecture diagram">
<defs><marker id="arrow" markerWidth="9" markerHeight="7" refX="8" refY="3.5" orient="auto"><path d="M0 0L9 3.5L0 7Z" fill="#52677D"/></marker></defs>
<rect x="16" y="8" width="868" height="279" rx="12" fill="#F8FAFE" stroke="#A4B3CB" stroke-dasharray="6 5"/>
<text x="33" y="30" fill="#43536B" font-size="15" font-weight="700">CUSTOMER AWS ACCOUNT · ILLUSTRATIVE</text>
<g font-family="Arial" text-anchor="middle" font-size="13" fill="#1B2B47">
<rect x="42" y="75" width="135" height="53" rx="8" fill="#E8F0FF" stroke="#6A8BF0"/><text x="109" y="96">Public ALB</text><text x="109" y="114" font-size="10">TLS ingress</text>
<rect x="224" y="45" width="397" height="182" rx="11" fill="#EFF4FF" stroke="#6282D5"/><text x="419" y="65">VPC · private subnets</text>
<rect x="249" y="83" width="147" height="65" rx="7" fill="white" stroke="#809ACD"/><text x="322" y="106">Application</text><text x="322" y="124" font-size="11">EC2 / app security group</text>
<rect x="449" y="83" width="147" height="65" rx="7" fill="white" stroke="#809ACD"/><text x="522" y="106">RDS</text><text x="522" y="124" font-size="11">Private · KMS encryption</text>
<rect x="249" y="165" width="147" height="41" rx="7" fill="white" stroke="#809ACD"/><text x="322" y="190">CloudTrail / Config</text>
<rect x="449" y="165" width="147" height="41" rx="7" fill="white" stroke="#809ACD"/><text x="522" y="190">S3 · access blocks</text>
<rect x="666" y="83" width="192" height="65" rx="8" fill="#E3F4EA" stroke="#6CA987"/><text x="762" y="106">Read-only IAM role</text><text x="762" y="125" font-size="10">Scoped configuration metadata</text>
<rect x="666" y="165" width="192" height="55" rx="8" fill="#FFF4E8" stroke="#C98B39"/><text x="762" y="186">Mock SaaS connector</text><text x="762" y="202" font-size="11">Evidence evaluation</text>
</g><g stroke="#52677D" fill="none" stroke-width="1.5" marker-end="url(#arrow)"><path d="M177 101H249"/><path d="M396 116H449"/><path d="M621 115H666"/><path d="M762 148V165"/></g>
<text x="33" y="270" font-size="12" fill="#607089">No provisioned resources or live AWS credentials. CSM coordinates technical owners; does not alter cloud infrastructure.</text>
</svg></div>""",unsafe_allow_html=True)
        if st.button('Simulate AWS connector recovery',type='primary'):
            recover_aws(db,a);st.rerun()
        st.caption('Recovery writes fresh known-good synthetic evidence, reruns AWS rules and retains previous evaluations. It does not close tasks or affect real systems.')
    with tabs[2]:
        tasks=rows(db,"select r.*,c.title from remediation r join control c on r.control_id=c.id where account_id=? order by status,due_date",(a,))
        book(['Control','Owner','Due','State'],[[esc(x['title']),esc(x['owner_id']),esc(x['due_date']),status_html(x['status'])] for x in tasks])
        eligible=[x['control_id'] for x in tasks if x['status']!='closed' and next(c for c in controls(db,a) if c['id']==x['control_id'])['status']=='pass']
        if eligible:
            close=st.selectbox('Verified task to close',eligible)
            if st.button('Confirm reviewer closure'):confirm_task(db,a,close);st.rerun()
        else:st.caption('No passing open tasks eligible for reviewer closure. Failed or stale tasks cannot be closed.')
        st.caption('To model additional remediation, use the Scenario lab.')
    with tabs[3]:
        risk=rows(db,'select * from risk where account_id=?',(a,))
        if risk:
            st.subheader('Risk register')
            st.dataframe(pd.DataFrame([{'Risk':r['description'],'Inherent':r['inherent_likelihood']*r['inherent_impact'],'Residual':r['residual_likelihood']*r['residual_impact'] if r['residual_likelihood'] is not None else 'Unknown','Treatment':r['treatment'],'Owner':r['owner_id'],'Review':r['review_date']} for r in risk]),hide_index=True,width='stretch',row_height=42)
        else:st.info('No explicit risk register entry in the starter scenario. This is not proof of zero risk.')
        if risk:
            with st.form('risk-review-'+a):
                rid=st.selectbox('Review risk',[r['id'] for r in risk])
                l,rr=st.columns(2)
                with l:
                    likelihood=st.slider('Residual likelihood',1,5,3)
                    treatment=st.selectbox('Treatment decision',['mitigate','accept','transfer','avoid'])
                with rr:
                    impact=st.slider('Residual impact',1,5,3)
                    state=st.selectbox('Risk state',['open','monitoring','closed'])
                note=st.text_area('Risk owner rationale and supporting evidence',max_chars=500)
                if st.form_submit_button('Record risk review'):
                    try:risk_review(db,a,rid,likelihood,impact,treatment,note,state)
                    except ValueError as exc:st.error(str(exc))
                    else:st.rerun()
            st.caption('Residual scores are accountable human assessments, not automatic outputs of a control check. Closing a linked risk requires passing evidence and reviewer-closed remediation.')
        st.subheader('Third-party reviews')
        st.dataframe(pd.DataFrame(rows(db,'select vendor_name,criticality,owner_id,due_date,decision from vendor_review where account_id=?',(a,))),hide_index=True,width='stretch',row_height=42)

    with tabs[4]:
        st.subheader('Customer escalation desk')
        issues=cases(db,a)
        if not issues:st.info('No support case seeded for this account. Select CloudMesh for the live escalation workflow.')
        for issue in issues:
            st.markdown(f"**{issue['id']} · {issue['title']}**")
            metrics([('Priority',issue['severity'],None),('Status',issue['state'].title(),None),('Initial update deadline',issue['update_due'][11:16]+' UTC',None)])
            st.write(f"Owner: {issue['owner']} · Opened {issue['opened_at'][:16].replace('T',' ')} UTC")
            if issue['state']=='open':st.warning('The initial update deadline has passed in the fixed simulation clock. Acknowledge customer impact, owner and next update.')
            st.write(issue['note'])
            st.markdown('**Diagnostic runbook**')
            st.code('AWS STS AssumeRole → trust policy / principal / ExternalId\nRead-only API → IAM permission / SCP / resource scope\nCloudTrail → AccessDenied event and request correlation\nFresh collection → evidence timestamp and control re-evaluation',language=None)
            st.caption('Diagnostic checklist only; no AWS API or credential is used. AccessDenied is a collection issue, not proof of compromise.')
            transitions={'open':'acknowledged','acknowledged':'diagnosed','diagnosed':'verified','verified':'resolved'}
            target=transitions.get(issue['state'])
            if target:
                prompts={'acknowledged':'Customer impact, owner and next-update commitment','diagnosed':'Technical diagnosis and escalation evidence','verified':'Fresh evidence and validation outcome','resolved':'Customer acceptance and follow-up'}
                with st.form('support-'+issue['id']):
                    note=st.text_area(prompts[target],max_chars=600)
                    if st.form_submit_button('Mark '+target):
                        try:advance_case(db,a,issue['id'],target,note)
                        except ValueError as exc:st.error(str(exc))
                        else:st.rerun()
                if target=='verified':st.caption('Restore the AWS connector and validate control evidence before technical verification.')
            st.markdown('**Case activity**')
            st.dataframe(pd.DataFrame(rows(db,"select occurred_at,action,detail_json from activity_log where account_id=? and object_id=? order by id",(a,issue['id']))),hide_index=True,width='stretch',row_height=42)

    with tabs[5]:
        st.subheader('Control-to-framework crosswalk')
        scopes={r['framework_id'] for r in rows(db,'select framework_id from account_framework where account_id=?',(a,))}
        names={SOC:'SOC2',ISO:'ISO27',AI:'ISO42'}
        fw=st.selectbox('Framework',list(SOURCES),key='framework-'+a)
        st.caption('Selected illustrative crosswalk; not an audit determination or comprehensive framework coverage. Confirm applicability with the customer and auditor.')
        st.markdown('**'+FRAMEWORK_SUMMARIES[fw][0]+'** — '+FRAMEWORK_SUMMARIES[fw][1])
        if fw==GDPR:st.warning('GDPR applicability is unconfirmed. Establish personal-data processing and controller/processor scope before using this mapping.')
        elif fw==HIPAA:
            st.warning('HIPAA applicability is unconfirmed. Determine covered entity or business associate status, ePHI scope and relevant obligations with the customer’s compliance/legal team. No real patient data is used.')
            if a=='MED':st.info('Medora Health is a fictional health-tech prospect. Use the selected mappings to discuss ePHI safeguards, evidence gaps and applicable business associate agreements (BAAs).')
        elif fw==NIST:st.info('NIST CSF 2.0 references are outcome categories for risk management; they are not certification requirements or an audit scope.')
        elif names[fw] not in scopes:st.info('Not currently in this fictional customer’s selected framework scope; shown for discovery only.')
        st.markdown(f'[Reference source]({SOURCES[fw]})')
        if fw==AI:
            st.dataframe(pd.DataFrame(AI_MAP,columns=['Reference','Review topic','Additional evidence']),hide_index=True,width='stretch',row_height=42)
            systems=rows(db,'select id,name,status,impact_review_date,human_oversight from ai_system where account_id=?',(a,))
            if systems:st.dataframe(pd.DataFrame(systems),hide_index=True,width='stretch',row_height=42)
            else:st.info('No AI system inventoried for this account.')
            st.caption('AI governance needs management-system evidence and human review; technical cloud checks alone do not establish conformity.')
            st.button('Open AI governance',on_click=go_page,args=('Governance',))
        else:
            mapped=mapped_controls(db,a,fw)
            passed=sum(r['Selected check']=='pass' for r in mapped)
            metrics([('Mapped selected checks',str(len(mapped)),None),('Passing checks',str(passed),None),('Non-passing checks',str(len(mapped)-passed),None)])
            st.dataframe(pd.DataFrame(mapped),hide_index=True,width='stretch',row_height=42)
            st.download_button('Export crosswalk (.csv)',pd.DataFrame(mapped).to_csv(index=False),file_name=f'{a}_framework_crosswalk.csv',mime='text/csv')
            st.caption('Passing technical evidence supports only the selected predicate, not fulfillment of the mapped criterion.')
    with tabs[6]:
        from aws_evidence import CHECKS
        from aws_lab import SCENARIOS, SERVICES, OPERATIONS, NEXT_ACTION, run_demo
        st.subheader('AWS evidence scan lab')
        st.info('Interactive offline SDK lab. Every AWS response is synthetic; the same read-only boto3 collector runs through SDK Stubber. No real AWS credentials or network calls.')
        st.markdown('**STS → S3 / RDS / CloudTrail → rule evaluation → evidence review**')
        st.caption('Try Configuration drift first: identity succeeds, but the S3 policy, one RDS database and CloudTrail logging fail. Try Permission denied next to see why missing evidence must remain unknown.')
        setup, region_col=st.columns([2,1])
        with setup:
            scenario=st.selectbox('Scan scenario',list(SCENARIOS),key='aws_lab_scenario')
            st.caption(SCENARIOS[scenario])
        with region_col:
            region=st.selectbox('Demo AWS region',['ap-south-1','us-east-1','us-west-2','eu-west-1'],key='aws_lab_region')
        if st.button('Run AWS scan (simulation)',type='primary',key='run_aws_lab'):
            try:st.session_state.aws_lab_report=run_demo(scenario,region)
            except Exception as exc:
                st.session_state.pop('aws_lab_report',None)
                st.error('Offline scan could not complete: '+type(exc).__name__)
        if 'aws_lab_report' in st.session_state:
            report=st.session_state.aws_lab_report
            if report['scenario']!=scenario or report['region']!=region:
                st.warning('Scenario or region changed. Run a new scan to refresh these results.')
            checks={x['control']:x for x in report['checks']}
            st.caption(f"Last offline scan · {report['scenario']} · {report['region']} · {report['collected_at']}")
            metrics([('Checks evaluated',str(len(checks)),None),('Pass',str(sum(x['status']=='pass' for x in checks.values())),None),('Fail',str(sum(x['status']=='fail' for x in checks.values())),None),('Unknown',str(sum(x['status']=='unknown' for x in checks.values())),None)])
            st.subheader('Service results')
            book(['AWS service','Read-only IAM action','Result','Observation'],[[esc(SERVICES[cid]),esc(', '.join(OPERATIONS[cid])),status_html(x['status']),esc(x['observation'])] for cid,x in checks.items()])
        else:
            report=None
            st.caption('Choose a scenario, then run the scan. All four services can also be inspected below before running.')
        st.subheader('Inspect individual AWS services')
        service_tabs=st.tabs(['AWS STS','Amazon S3','Amazon RDS','AWS CloudTrail'])
        for tab,cid in zip(service_tabs,SERVICES):
            with tab:
                st.markdown('**'+CHECKS[cid][0]+'**')
                st.code('\n'.join(OPERATIONS[cid]),language='text')
                st.caption(CHECKS[cid][1])
                if report:
                    result=next(x for x in report['checks'] if x['control']==cid)
                    st.markdown(status_html(result['status'])+' &nbsp; '+esc(result['observation']),unsafe_allow_html=True)
                    fixtures=report['synthetic_api_responses'][cid]
                    if fixtures:
                        with st.expander('Inspect synthetic AWS API response',expanded=True):
                            st.json(fixtures)
                    else:st.info('No service call was attempted because STS identity verification did not succeed.')
                    if result['status']!='pass':
                        st.markdown('**CSM next action**')
                        st.write(NEXT_ACTION[cid])
                    else:st.caption('Passing this predicate is not proof of full compliance; confirm scope and independent evidence.')
                else:st.info('Run the offline scan to see this service’s evaluated result and synthetic API response.')
        if report:
            st.download_button('Download synthetic AWS scan report (.json)',json.dumps(report,indent=2),file_name='synthetic_aws_scan.json',mime='application/json')
            st.caption('Offline results do not overwrite customer evidence, readiness, or renewal forecasts. The CloudMesh scenario separately demonstrates synthetic control recovery and reviewer approval.')
            st.button('Open guided CloudMesh recovery',on_click=go_page,args=('Scenario lab','CLM'),key='aws_lab_to_scenario')
        with st.expander('Real AWS setup (authorized local execution only)'):
            st.markdown('[Setup, IAM permissions and scope](https://github.com/soumika-dhar/trust-to-value/blob/main/AWS_INTEGRATION.md)')
            st.code('pip install -r requirements-aws.txt\npython aws_evidence.py --profile YOUR_AUTHORIZED_PROFILE --region ap-south-1',language='bash')
            st.caption('This public app never accepts AWS credentials. Live access requires a locally configured authorized AWS profile.')
        if os.environ.get('TTV_ENABLE_LOCAL_AWS')=='1':
            st.warning('Local operator mode only. Never enable this on a public deployment.')
            live_region=st.selectbox('Authorized AWS region',['ap-south-1','us-east-1','us-west-2','eu-west-1'],key='live_aws_region')
            if st.button('Collect authorized AWS evidence'):
                try:
                    import boto3
                    from aws_evidence import collect
                    st.session_state.aws_report=collect(boto3.Session(),live_region)
                except Exception as exc:
                    st.error('Collector unavailable: '+type(exc).__name__)
            if 'aws_report' in st.session_state:
                live_report=st.session_state.aws_report
                st.caption('Collected '+live_report['collected_at']+' · '+live_report['region']+' · Separate from demo readiness')
                st.dataframe(pd.DataFrame(live_report['checks']),hide_index=True,width='stretch',row_height=42)
                st.download_button('Export AWS observation report',json.dumps(live_report,indent=2),file_name='aws_observations.json',mime='application/json')

elif nav=='Success plans':
    heading('Success plans','Align adoption and customer outcomes with stakeholder engagement.','Customer lifecycle')
    a,acc=select_account();banner(a)
    score,status,components,flag=health(db,a)
    l,r=st.columns([1.3,1])
    with l:
        st.subheader('Adoption by feature')
        u=rows(db,"select * from feature_usage where account_id=? and period_start in ('2026-11-01','2026-12-01') order by period_start,feature",(a,))
        fig=go.Figure()
        for month,color in [('2026-11-01','#87A2E7'),('2026-12-01','#2448CF')]:
            ss=[x for x in u if x['period_start']==month]
            fig.add_bar(name=month[:7],x=[x['feature'].replace('_',' ').title() for x in ss],y=[x['events'] for x in ss],marker_color=color)
        fig.update_layout(barmode='group');fig.update_yaxes(gridcolor='#E6EAF0')
        st.plotly_chart(fig.update_layout(height=330,margin=dict(l=10,r=10,t=12,b=12),font=dict(size=16,color='#435873'),legend=dict(orientation='h'),paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)'),width='stretch',config={'displayModeBar':False})
        low=min([x for x in u if x['period_start']=='2026-12-01'],key=lambda x:x['events']/x['target_events'])
        st.info(f"Adoption action: {low['feature'].replace('_',' ')} is the lowest target attainment ({low['events']}/{low['target_events']} events). Agree a targeted enablement session.")
    with r:
        st.subheader('Health calculation')
        for k,v in components.items():
            st.write(f'**{k}** · {v:.1f}/100' if v is not None else f'**{k}** · N/A')
            st.progress(min(1,v/100) if v is not None else 0)
        st.caption('Weights: adoption 25%, readiness 30%, engagement 15%, goals 15%, commercial 15%.')
    st.subheader('Mutual success plan · onboarding to renewal')
    ms=milestones(db,a)
    complete=sum(m['status']=='complete' for m in ms)
    metrics([('Historical time to first value',f'{time_to_value(db,a)} days',None),('Milestones signed off',f'{complete}/{len(ms)}',None),('Blocked milestones',str(sum(m['status']=='blocked' for m in ms)),None)])
    st.caption('Historical onboarding is seeded; the next 90-day cycle is interactive. CloudMesh milestones are accelerated ahead of renewal.')
    book(['Phase','Milestone','Owner','Due','Status'],[[esc(m['phase']),esc(m['title']),esc(m['owner']),esc(m['due_date']),status_html(m['status'])] for m in ms])
    pending=[m for m in ms if m['status']!='complete']
    if pending:
        with st.form('milestone-form-'+a):
            mid=st.selectbox('Choose milestone',[m['id'] for m in pending],format_func=lambda x:next(m['title'] for m in pending if m['id']==x))
            disposition=st.radio('Record decision',['complete','blocked'],format_func=str.title,horizontal=True)
            proof=st.text_area('Customer sign-off evidence or blocker',max_chars=500)
            if st.form_submit_button('Save milestone decision'):
                try:record_milestone(db,a,mid,disposition,proof)
                except ValueError as exc:st.error(str(exc))
                else:st.rerun()
        st.caption('Completion requires predecessor sign-off, a documented note and any applicable data gate. Recording a blocker does not bypass the gate.')
    if any(m['evidence_note'] for m in ms if m['id'] not in ('M01','M02','M03')):
        with st.expander('Review milestone evidence and blockers'):
            for m in ms:
                if m['evidence_note'] and m['id'] not in ('M01','M02','M03'):st.write(m['title']+' — '+m['evidence_note'])
    st.subheader('Customer outcomes')
    goal=one(db,'select * from success_goal where account_id=? and id=?',(a,'G01'))
    with st.form('goal-'+a):
        actual=st.number_input('Current manual compliance effort, hrs/month',min_value=0.0,max_value=1000.0,value=float(goal['actual']))
        st.caption(f"Baseline {goal['baseline']} h/month · Target {goal['target']} h/month · Due {goal['due_date']}. Record a synthetic measurement.")
        if st.form_submit_button('Record measured outcome'):
            with db:
                db.execute('update success_goal set actual=?,status=? where account_id=? and id=?',(actual,'achieved' if actual<=goal['target'] else 'in_progress',a,'G01'))
                db.execute('update value_case set current_hours_month=? where account_id=? and id=?',(actual,a,'VC01'))
                log(db,a,'goal_updated','G01',{'actual':actual})
            st.rerun()
    st.subheader('Stakeholder map')
    ss=rows(db,'select * from stakeholder where account_id=?',(a,))
    book(['Stakeholder','Role','Sentiment','Last contact'],[[esc(x['name']),esc(x['role']),status_html(x['sentiment']),esc(x['last_contact'])] for x in ss])
    with st.form('engagement-'+a):
        who=st.selectbox('Contact',ss,format_func=lambda x:x['role'])
        summary=st.text_area('Meeting outcome',max_chars=600)
        nxt=st.text_input('Agreed next action',max_chars=250)
        if st.form_submit_button('Log simulated engagement'):
            if not summary.strip() or not nxt.strip():st.error('Enter outcome and next action.')
            else:
                with db:
                    db.execute('insert into engagement values(?,?,?,?,?,?,?)',(a,uid('M'),who['id'],NOW,'meeting',summary,nxt))
                    db.execute('update stakeholder set last_contact=? where account_id=? and id=?',(ASOF.isoformat(),a,who['id']))
                    log(db,a,'engagement_logged',who['id'],{'summary':summary,'next_action':nxt})
                st.rerun()
    st.dataframe(pd.DataFrame(rows(db,'select occurred_at,channel,summary,next_action from engagement where account_id=? order by occurred_at desc',(a,))),hide_index=True,width='stretch',row_height=42)

elif nav=='Value & renewals':
    heading('Value & renewals','Connect measured customer outcomes to an evidence-backed renewal narrative.','Commercial intelligence')
    a,acc=select_account();banner(a)
    vc=one(db,'select * from value_case where account_id=?',(a,))
    l,r=st.columns([1,1.25],gap='medium')
    with l:
        st.subheader('First-year value case')
        before=st.number_input('Baseline effort (hours/month)',0.0,500.0,float(vc['baseline_hours_month']),key=f'before-{a}')
        after=st.number_input('Scenario effort (hours/month)',0.0,500.0,float(vc['current_hours_month']),key=f'after-{a}')
        rate=st.number_input('Loaded hourly labour cost (USD)',1.0,500.0,float(vc['hourly_cost_cents']/100),key=f'rate-{a}')
        fee=st.number_input('Annual platform fee (USD)',1.0,1000000.0,float(vc['annual_fee_cents']/100),key=f'fee-{a}')
        impl=st.number_input('Implementation cost (USD)',0.0,1000000.0,float(vc['implementation_cents']/100),key=f'impl-{a}')
    v=roi(before,after,rate,fee,impl)
    with r:
        st.subheader('Scenario economics')
        metrics([('Labour value / year',dollar(v['benefit']),None),('First-year ROI',f'{v["roi"]:.1f}%',None)])
        metrics([('Hours reclaimed',f'{v["hours"]:,.0f}',None),('Net value',dollar(v['net']),None)])
        fig=go.Figure(go.Bar(x=['Labour value','First-year cost'],y=[v['benefit'],v['cost']],marker_color=['#2448CF','#93A4BA'],text=[dollar(v['benefit']),dollar(v['cost'])],textposition='auto'))
        fig.update_yaxes(tickprefix='$',gridcolor='#E8EDF5');chart(fig,218)
        st.caption('Illustrative labour productivity value, not proven cash savings. No assumed risk monetisation or revenue unlocked. Payback assumes cost upfront.')
    st.subheader('Renewal and expansion')
    x=one(db,"select * from renewal where account_id=? and outcome='forecast'",(a,))
    with st.form('renewal-'+a):
        prob=st.slider('Renewal probability — editable scenario assumption',0,100,int(x['probability']*100))
        rationale=st.text_input('Forecast rationale',x['forecast_note'] or '',max_chars=250)
        if st.form_submit_button('Update forecast assumption'):
            if not rationale.strip():st.error('Document your rationale.')
            else:
                with db:
                    db.execute("update renewal set probability=?,forecast_note=? where account_id=? and outcome='forecast'",(prob/100,rationale,a))
                    log(db,a,'forecast_updated','renewal',{'probability':prob/100,'reason':rationale})
                st.rerun()
    st.write(f'Weighted retained base ARR: **{usd(acc["arr_cents"]*x["probability"])}** · Separate from actual cohort metrics.')
    opp=rows(db,'select type,stage,incremental_arr_cents,probability,justification from opportunity where account_id=?',(a,))
    if opp:st.dataframe(pd.DataFrame([{**o,'incremental_arr_cents':usd(o['incremental_arr_cents']),'probability':f"{o['probability']*100:.0f}%"} for o in opp]).rename(columns={'incremental_arr_cents':'Incremental ARR'}),hide_index=True,width='stretch',row_height=42)
    if opp:
        with st.expander('Qualify expansion opportunity'):
            choices=rows(db,"select * from opportunity where account_id=? and stage not in ('won','lost')",(a,))
            if choices:
                oid=st.selectbox('Opportunity',[o['id'] for o in choices],format_func=lambda i:next(o['type'] for o in choices if o['id']==i))
                o=next(o for o in choices if o['id']==oid)
                existing=db.execute('select * from commercial_review where account_id=? and opportunity_id=?',(a,oid)).fetchone()
                with st.form('qualification-'+oid):
                    stage=st.selectbox('Commercial stage',['identified','qualified','proposed','lost'],index=['identified','qualified','proposed','lost'].index(o['stage']))
                    prob=st.slider('Expansion probability (%)',0,100,round(o['probability']*100))
                    need=st.text_input('Validated customer need',value=existing['need'] if existing else '')
                    sponsor=st.text_input('Named sponsor / decision owner',value=existing['sponsor'] if existing else '')
                    budget=st.text_input('Budget and procurement timing',value=existing['budget'] if existing else '')
                    step=st.text_input('Next step or loss rationale',value=existing['next_step'] if existing else '')
                    if st.form_submit_button('Record qualification'):
                        try:qualify(db,a,oid,stage,prob/100,need,sponsor,budget,step)
                        except ValueError as exc:st.error(str(exc))
                        else:st.rerun()
                st.caption('Pipeline is potential ARR, not booked revenue. Qualification is customer-validated and probability remains an assumption.')
    st.subheader('Executive QBR export')
    report=brief(db,a)+f"\n## Value scenario\nBaseline {before} h/mo; scenario {after} h/mo; hourly cost {dollar(rate)}. Annual productivity value {dollar(v['benefit'])}; first-year cost {dollar(v['cost'])}; ROI {v['roi']:.1f}%. Synthetic estimate, not realised cash. Forecast assumption {x['probability']:.0%}.\n"
    st.download_button('Download printable executive QBR (.html)',qbr_html(db,a,(before,after,rate,fee,impl)),file_name=f'{a}_Executive_QBR.html',mime='text/html',type='primary')
    st.download_button('Download account review notes (.md)',report,file_name=f'{a}_QBR.md',mime='text/markdown')
    with st.expander('Preview executive briefing'):st.markdown(report)

elif nav=='Governance':
    heading('Governance & enablement','Manage responsible AI review and customer feedback without automatic approvals.','Trust operations')
    a,acc=select_account()
    st.subheader('AI inventory')
    systems=rows(db,'select * from ai_system where account_id=?',(a,))
    if not systems:st.info('No AI system scoped in this account. Select Axiom AI for the governance scenario.')
    else:
        for s in systems:
            st.markdown(f"**{s['name']}** · risk level {s['risk_level']} · state {s['status']}")
            st.write(s['purpose'])
            with st.form(f'AI-{s["id"]}'):
                reviewed=st.checkbox('Impact assessment reviewed by accountable owner',value=bool(s['impact_review_date']))
                oversight=st.text_area('Human oversight and review instructions',s['human_oversight'] or '')
                approve=st.checkbox('Record explicit human approval')
                if st.form_submit_button('Save AI review'):
                    if approve and not(reviewed and oversight.strip()):st.error('Impact review and human oversight required for approval.')
                    else:
                        with db:
                            db.execute('update ai_system set impact_review_date=?,human_oversight=?,status=? where account_id=? and id=?',(ASOF.isoformat() if reviewed else None,oversight,'approved' if approve else 'review',a,s['id']))
                            log(db,a,'ai_review',s['id'],{'reviewed':reviewed,'human_approval':approve})
                        st.rerun()
    st.subheader('Customer feedback')
    records=rows(db,'select type,description,consent,status from advocacy_feedback where account_id=?',(a,))
    st.dataframe(pd.DataFrame(records),hide_index=True,width='stretch',row_height=42)
    with st.form('feedback-'+a):
        feedback=st.text_area('Customer feedback / advocacy idea',max_chars=400)
        typ=st.selectbox('Type',['product_feedback','review','case_study','testimonial'])
        consent=st.checkbox('Customer consent explicitly recorded (simulation)')
        if st.form_submit_button('Record feedback'):
            if not feedback.strip():st.error('Enter feedback.')
            else:
                with db:
                    db.execute('insert into advocacy_feedback values(?,?,?,?,?,?)',(a,uid('FB'),typ,feedback,'not_applicable' if typ=='product_feedback' else 'granted' if consent else 'pending','open'))
                    log(db,a,'feedback_logged',typ,{'consent':consent})
                st.rerun()
    st.subheader('Grounded AI preparation')
    audience=st.selectbox('Audience',['CFO','GRC lead','Cloud engineering lead'])
    prompt=f"Draft a concise account update for the {audience}. Use only the facts below. Cite control and evidence IDs, identify unknowns, avoid guarantees, and propose actions for human review. Do not send anything.\n\n"+brief(db,a)
    st.code(prompt,language=None)
    st.download_button('Download grounded prompt pack',prompt,file_name=f'{a}_AI_prompt.txt')
    st.caption('This is a deterministic prompt builder, not an embedded LLM. Copy it to an AI assistant if desired; verify the response before use.')

elif nav=='Scenario lab':
    heading('Scenario lab','Follow the CloudMesh customer recovery story from technical signal to business outcome.','Interactive case study')
    a='CLM';banner(a)
    st.markdown('<div class="alert"><b>45-DAY RENEWAL CRISIS</b><p>CloudMesh needs reliable evidence before an audit and a credible value story before renewal. Validate the technical state before discussing a discount.</p></div>',unsafe_allow_html=True)
    st.subheader('Decision path')
    clm_controls=controls(db,a)
    fresh_pass=sum(c['status']=='pass' for c in clm_controls)
    open_tasks=sum(c['active_task'] for c in clm_controls)
    st.progress(fresh_pass/len(clm_controls),text=f'{fresh_pass} of {len(clm_controls)} selected controls passing · {open_tasks} open reviewer tasks')
    if fresh_pass<len(clm_controls):
        st.info('Next: establish current evidence, then address independent failures. Do not close tasks until the relevant check passes.')
    elif open_tasks:
        st.warning('All selected checks pass. Reviewer sign-off is still outstanding; confirm closure below.')
    else:
        st.success('Selected evidence and reviewer tasks are complete. Continue to commercial review; renewal is still a separate decision.')
    l,r=st.columns(2)
    with l:
        st.markdown('<div class="step"><b>1 · Triage and restore evidence</b><p>Investigate permissions; re-run known-good simulated configuration evidence. This is not a real cloud operation.</p></div>',unsafe_allow_html=True)
        if st.button('Recover AWS evidence',type='primary'):recover_aws(db,a);st.rerun()
        st.markdown('<div class="step"><b>2 · Independently remediate non-AWS failures</b><p>Simulate a verified GitHub protection change and reviewed vendor record.</p></div>',unsafe_allow_html=True)
        if st.button('Simulate remaining verified changes'):
            with db:
                db.execute("update vendor_review set reviewed_at=?,decision='approved',due_date='2027-04-12' where account_id=?",(ASOF.isoformat(),a))
                scan(db,a,['C06','C08'],fresh=True)
            st.rerun()
        st.markdown('<div class="step"><b>3 · Record reviewer sign-off</b><p>Close only tasks with a fresh passing evaluation; preserve historical evidence.</p></div>',unsafe_allow_html=True)
        if st.button('Confirm closure of verified tasks'):
            for c in controls(db,a):
                if c['status']=='pass' and c['active_task']:confirm_task(db,a,c['id'])
            st.rerun()
    with r:
        st.subheader('Current control state')
        book(['Control','Status','Task'],[[esc(c['id']+' '+c['title']),status_html(c['status']),str(c['active_task'])] for c in controls(db,a)])
        st.caption('The account health score updates from actual scenario data, but forecast probability does not change automatically.')
    st.subheader('Decision log')
    events=rows(db,'select occurred_at,action,object_id,detail_json from activity_log where account_id=? order by id desc',(a,))
    if events:st.dataframe(pd.DataFrame(events),hide_index=True,width='stretch',row_height=42)
    else:st.caption('No CSM actions recorded yet. Start with the technical recovery.')
    st.download_button('Download scenario decision log',json.dumps(events,indent=2),file_name='CloudMesh_decisions.json')
    st.subheader('Mentor handoff')
    handoff=brief(db,a)+"\n## CSM enablement checklist\n- Confirm stakeholder and account objective.\n- Inspect connector status, evidence timestamp and rule evaluation.\n- Separate stale checks from explicit failures.\n- Assign technical remediation owner and customer communication owner.\n- Set next update time and review unresolved risk.\n- Re-evaluate evidence; reviewer confirms task closure.\n- Validate adoption and value outcomes before adjusting renewal forecast.\n"
    with st.expander('View repeatable technical CSM runbook'):st.markdown(handoff)
    st.download_button('Download mentor handoff checklist',handoff,file_name='CloudMesh_CSM_Handoff.md',mime='text/markdown')
    st.button('Continue to commercial review',on_click=go_page,args=('Value & renewals','CLM'))
elif nav=='Guided tour':
    heading('Guided walkthrough','Explore the product in seven connected steps. Each step opens a real working module; return here when you are ready to continue.','First-time visitor')
    n=st.session_state.get('tour_step',0)
    step=STEPS[n]
    st.progress((n+1)/len(STEPS),text=f'Guide position {n+1} of {len(STEPS)} · {step["title"]}')
    st.markdown(f'<div class="guide-card"><strong>{esc(step["title"])}</strong><p>{esc(step["why"])}</p></div>',unsafe_allow_html=True)
    a1,a2=st.columns(2)
    with a1:st.markdown(f'<div class="guide-step"><b>What to do in the workspace</b><p>{esc(step["action"])}</p></div>',unsafe_allow_html=True)
    with a2:st.markdown(f'<div class="guide-step"><b>What you should understand</b><p>{esc(step["meaning"])}</p></div>',unsafe_allow_html=True)
    if step['customer']=='CLM':
        h,status,components,_=health(db,'CLM')
        cr=controls(db,'CLM')
        acc=account(db,'CLM')
        st.caption('CloudMesh · current state in your fictional session')
        metrics([('Account health',f'{h:.1f}/100',None),('Selected checks passing',f'{sum(x["status"]=="pass" for x in cr)}/{len(cr)}',None),('Open reviewer tasks',str(sum(x['active_task'] for x in cr)),None)])
    else:st.caption('This final step switches to the fictional Axiom AI customer because it has an AI system in scope.')
    st.button('Open this step’s workspace',type='primary',on_click=visit_tour_workspace,width='stretch')
    back_col,next_col=st.columns(2)
    with back_col:st.button('Previous guide step',on_click=tour_step,args=(-1,),disabled=n==0,width='stretch')
    with next_col:
        if n==len(STEPS)-1:st.button('Finish walkthrough',on_click=finish_tour,width='stretch')
        else:st.button('Next guide step',on_click=tour_step,args=(1,),width='stretch')
    with st.expander('See the full walkthrough route'):
        book(['Step','Workspace','Customer'],[[f'{i+1}. {esc(s["title"])}',esc(s['tab'] or s['page']),esc(account(db,s['customer'])['name'])] for i,s in enumerate(STEPS)])
st.markdown('<div class="footer"><span>Trust to Value · Soumika Dhar · Independent portfolio</span><span>Synthetic public demo · offline AWS SDK lab · v0.8 · not an audit opinion</span></div>',unsafe_allow_html=True)
if st.button('Reset simulation data'):
    db.close()
    st.session_state.db=connect()
    for k in list(st.session_state):
        if k not in ('db','nav','selected_account'):del st.session_state[k]
    st.rerun()
