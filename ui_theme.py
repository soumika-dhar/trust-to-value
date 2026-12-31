"""Trust to Value visual system: legibility, restrained motion, responsive layouts."""
STYLE = """
<style>
:root{--navy:#12243A;--ink:#16253E;--blue:#2448CF;--muted:#495C75;--line:#DCE4F0;--paper:#FFFFFF}
[data-testid=stHeader]{background:#F5F7FB;height:0;visibility:hidden}
[data-testid=stToolbar]{display:none}
.block-container{max-width:1660px;padding:1.25rem 2.2rem 3rem}
[data-testid=stSidebar]{display:none}
[data-testid=stMetric]{background:#fff;border:1px solid var(--line);border-top:3px solid #5775E4;border-radius:14px;padding:18px 20px;min-height:125px;box-shadow:0 4px 16px #1b355409;transition:transform .18s ease,box-shadow .18s ease}
[data-testid=stMetric]:hover{transform:translateY(-3px);box-shadow:0 8px 23px #223c6c14}
[data-testid=stMetricLabel], [data-testid=stMetricLabel] p{color:#43536A;font-size:17px!important;font-weight:600;white-space:normal}
[data-testid=stMetricValue]{font-size:clamp(26px,2.6vw,39px)!important;font-weight:720;letter-spacing:-1px;color:var(--ink)}
[data-testid=stMetricDelta]{font-size:15px!important}
[data-testid=stVerticalBlockBorderWrapper]{border-color:var(--line)!important;background:white;border-radius:14px}
[data-testid=stRadio] label,[data-testid=stRadio] label p{font-size:17px!important;font-weight:600}
[data-testid=stRadio] [role=radiogroup]{gap:.6rem}
.st-key-nav [role=radiogroup]{gap:5px;flex-wrap:wrap;border-bottom:1px solid #DDE3EC;padding:4px 0 9px}
.st-key-nav [role=radiogroup] label{border:1px solid transparent;border-radius:9px;padding:10px 13px!important;margin:0!important;transition:background .2s ease}
.st-key-nav [role=radiogroup] label:has(input:checked){background:#DCE5FF;color:#183BA8;border-color:#BCCCF9}
.st-key-nav [role=radiogroup] label:has(input:checked) p{color:#183BA8!important}
.st-key-nav [role=radiogroup] label:hover{background:#E7EEF9}
[data-testid=stMarkdownContainer] p,[data-testid=stMarkdownContainer] li{line-height:1.57}
[data-testid=stCaptionContainer], [data-testid=stCaptionContainer] p{font-size:15px!important;line-height:1.55!important;color:#53647C!important}
[data-testid=stWidgetLabel] p{font-size:17px!important;font-weight:600}
[data-testid=stTabs] [role=tablist]{gap:4px;overflow-x:auto}
[data-testid=stTabs] [role=tab]{padding:12px 15px;min-height:48px;white-space:nowrap}
[data-testid=stTabs] [role=tab] p,[data-testid=stTabs] [role=tab]{font-size:16px!important;font-weight:600}
[data-testid=stAlert] p{font-size:17px!important;line-height:1.5}
[data-testid=stCode] pre,[data-testid=stCode] code{font-size:15px!important;line-height:1.55}
[data-testid=stJson] pre,[data-testid=stJson] code{font-size:15px!important}
h1{font-size:2.25rem!important;letter-spacing:-1.2px;font-weight:750!important;padding:0!important}
h2{font-size:1.4rem!important;letter-spacing:-.4px;padding-top:.2em!important}
h3{font-size:1.15rem!important}
.stButton>button,.stDownloadButton>button,[data-testid=stFormSubmitButton] button{border-radius:10px;font-weight:650;min-height:46px;padding:.55em .85em;transition:box-shadow .18s ease,transform .18s ease}
.stButton>button p,.stDownloadButton>button p,[data-testid=stFormSubmitButton] button p{font-size:16px!important}
.stButton>button:hover,.stDownloadButton>button:hover{box-shadow:0 4px 14px #204ca226;transform:translateY(-1px)}
button[kind^="primary"],button[kind^="primary"] *,button[data-testid^="stBaseButton-primary"],button[data-testid^="stBaseButton-primary"] *{color:#FFFFFF!important}
[data-testid=stDataFrame]{border-radius:10px}
.brand{position:relative;isolation:isolate;overflow:hidden;display:flex;align-items:center;justify-content:space-between;gap:20px;background:linear-gradient(108deg,#12243a,#173666 75%,#1b4380);color:white;padding:23px 26px;border-radius:15px;min-height:106px}
.brand:before{content:"";position:absolute;z-index:-1;inset:0;background-image:linear-gradient(#8aadff12 1px,transparent 1px),linear-gradient(90deg,#8aadff12 1px,transparent 1px);background-size:32px 32px;mask-image:linear-gradient(90deg,transparent,#000 40%)}
.brand-left{display:flex;align-items:center;gap:15px;flex-shrink:0}
.glyph{width:48px;height:48px;display:grid;place-items:center;background:linear-gradient(140deg,#668cff,#2448cf);border-radius:12px;font-size:30px;color:white;font-weight:700;box-shadow:0 0 25px #779dff40}
.brandname{font-size:26px;font-weight:750;letter-spacing:-.8px;line-height:1.14}
.brandname small{display:block;font-size:13px;letter-spacing:1.1px;color:#C4D4EF;font-weight:600;margin-top:6px}
.brand-right{font-size:14px;text-align:right;color:#D1DDF0;flex-shrink:0}
.brand-right b{display:block;color:white;font-size:17px;font-weight:650}
.signal-lane{position:relative;flex:1;min-width:0;max-width:690px;height:58px;overflow:hidden;display:flex;align-items:center;mask-image:linear-gradient(90deg,transparent,#000 8%,#000 92%,transparent)}
.signal-track{display:flex;align-items:center;gap:14px;width:max-content;animation:trustTicker 26s linear infinite}
.signal-group{display:flex;align-items:center;gap:14px;flex-shrink:0}
.signal-token{display:inline-flex;align-items:center;gap:8px;border:1px solid #8FB1FF60;background:#132B53B0;border-radius:8px;padding:10px 14px;font-size:15px;font-weight:700;white-space:nowrap;color:#ECF3FF}
.signal-token:before{content:"";height:8px;width:8px;border-radius:50%;background:#69DFD4;box-shadow:0 0 12px #69DFD4A0;flex-shrink:0}
.signal-token.cloud:before{background:#FFC276;box-shadow:0 0 12px #FFC276A0}
.signal-token.ai:before{background:#B9A4FF;box-shadow:0 0 12px #B9A4FFA0}
.signal-lane:hover .signal-track{animation-play-state:paused}
@keyframes trustTicker{from{transform:translateX(0)}to{transform:translateX(calc(-50% - 7px))}}
.kicker{color:#2448CF;font-weight:750;font-size:14px;letter-spacing:1.2px;text-transform:uppercase;margin-top:0}
.subhead{color:#4C607C;font-size:18px;line-height:1.5;margin-top:5px}
.alert{background:#FFF5E8;border:1px solid #F2D3A7;border-left:5px solid #B67620;padding:17px 20px;border-radius:11px;display:flex;gap:16px;align-items:center}
.alert b{color:#87500E;font-size:15px;flex-shrink:0}.alert p{font-size:17px;line-height:1.5;margin:3px 0 0;color:#604C35}
.status{display:inline-block;border-radius:7px;padding:6px 9px;font-weight:700;font-size:14px;white-space:nowrap}
.risk{color:#983B17;background:#FBEDE3}.watch{color:#775609;background:#FFF1C6}.good{color:#125F3B;background:#E3F4EA}.unknown{color:#40536B;background:#E6EBF2}
.tablewrap{background:white;border:1px solid #DCE4EF;border-radius:12px;overflow:auto}
.book{width:100%;border-collapse:collapse;font-size:16px;line-height:1.45}
.book th{background:#EFF3FA;text-align:left;color:#3C506D;font-size:15px;font-weight:700;padding:13px 14px;letter-spacing:.05px}
.book td{padding:14px;border-top:1px solid #E4EAF2;color:#23334C;vertical-align:middle}
.book tr:hover td{background:#F4F7FE}
.book td:first-child{font-weight:700}
.book small{display:block;font-size:14px;color:#546781;font-weight:400;margin-top:4px;line-height:1.4}
.bar{height:8px;background:#E3E9F4;border-radius:6px;width:72px;overflow:hidden;display:inline-block;vertical-align:middle;margin-right:7px}
.bar i{display:block;height:100%;background:linear-gradient(90deg,#3155DB,#6E91FA);border-radius:6px;transform-origin:left;animation:trustGrow .7s ease-out both}
@keyframes trustGrow{from{transform:scaleX(0)}to{transform:scaleX(1)}}
.section-label{font-size:14px;text-transform:uppercase;letter-spacing:1px;color:#52657F;font-weight:700;margin-bottom:8px}
.account-banner{border:1px solid #D6E1F5;padding:21px 23px;border-radius:13px;background:linear-gradient(105deg,#FFFFFF 0%,#E9F0FF 100%)}
.account-banner h2{font-size:28px!important;margin:0}.account-banner p{margin:8px 0 0;color:#435974;font-size:17px;line-height:1.55}
.note{font-size:15px;color:#53647C;line-height:1.55}
.step{border:1px solid #DBE4F2;background:white;padding:17px 18px;border-radius:11px;margin:8px 0;transition:border-color .18s ease,box-shadow .18s ease}
.step:hover{border-color:#A3B7E9;box-shadow:0 4px 12px #15385d0b}
.step b{font-size:17px;color:#1C2E4C}.step p{margin:.35rem 0 0;font-size:16px;line-height:1.55;color:#485E7A}
.footer{border-top:1px solid #DDE3EC;color:#53647C;font-size:14px;margin-top:24px;padding-top:14px;display:flex;gap:12px;flex-wrap:wrap;justify-content:space-between}
.flow-rail{display:grid;grid-template-columns:1fr 32px 1fr 32px 1fr 32px 1fr;align-items:stretch;gap:4px;margin:4px 0 8px;background:#E8EEF8;border:1px solid #D8E2F1;border-radius:14px;padding:12px}
.flow-stage{background:#fff;border:1px solid #D5E1F0;border-radius:11px;padding:14px 12px;min-width:0;display:flex;flex-direction:column;gap:5px}
.flow-stage b{font-size:17px;color:#1B3457}.flow-stage span{font-size:14px;color:#4D6481;line-height:1.35}
.flow-link{position:relative;align-self:center;height:2px;background:#A5BADF}
.flow-link:after{content:"";position:absolute;top:-3px;left:0;width:8px;height:8px;background:#2857DC;border-radius:50%;animation:trustFlow 2.4s linear infinite;box-shadow:0 0 8px #557FE8}
.flow-link:nth-of-type(4):after{animation-delay:.6s}.flow-link:nth-of-type(6):after{animation-delay:1.2s}
@keyframes trustFlow{0%{left:0;opacity:0}20%{opacity:1}80%{opacity:1}100%{left:calc(100% - 7px);opacity:0}}
@media(prefers-reduced-motion:reduce){.signal-track,.flow-link:after,.bar i{animation:none!important}*,*::before,*::after{transition:none!important}}
@media(max-width:1000px){.brand{flex-wrap:wrap;gap:12px}.signal-lane{order:3;flex-basis:100%;max-width:none;height:48px}.brand-right{margin-left:auto}.block-container{padding:1rem 1.3rem 2rem}.book td,.book th{padding:11px}}
@media(max-width:700px){.block-container{padding:.8rem}.brand{padding:17px}.brand-right{display:none}.brandname{font-size:23px}.brandname small{font-size:11px}.flow-rail{grid-template-columns:1fr;gap:8px}.flow-link{height:14px;width:2px;justify-self:center}.flow-link:after{display:none}.alert{align-items:flex-start;flex-direction:column;gap:4px}.book{min-width:590px}.status{font-size:13px}}

.intro-hero{position:relative;overflow:hidden;padding:clamp(30px,5vw,76px);border-radius:24px;color:#fff;background:radial-gradient(ellipse at 92% 22%,#407aa8 0%,transparent 57%),linear-gradient(125deg,#102843 0%,#234887 62%,#365e96 100%);box-shadow:0 16px 35px #172e541e}
.intro-hero:after{content:"";position:absolute;inset:0;pointer-events:none;background:repeating-radial-gradient(circle at 94% 40%,transparent 0,transparent 46px,#a8d8f222 47px,#a8d8f222 48px);mask-image:linear-gradient(90deg,transparent 35%,#000)}
.intro-hero h1{position:relative;z-index:1;color:white!important;font-size:clamp(36px,5vw,68px)!important;line-height:1.05;max-width:950px;margin:0 0 20px!important;letter-spacing:-2px!important}
.intro-hero .intro-kicker{color:#b7e3f4;font-size:16px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;margin:0 0 16px}
.intro-hero p{position:relative;z-index:1;max-width:820px;color:#eaf4ff!important;font-size:clamp(17px,2vw,22px);line-height:1.6;margin:.6em 0}
.intro-hero .hero-byline{font-size:16px;color:#cce7fc!important;margin-top:24px}
.intro-tile,.framework-tile{background:#ffffffdc;border:1px solid #c3d6ed;border-radius:15px;padding:20px;min-height:142px;box-shadow:0 5px 19px #2545820a}
.intro-tile b,.framework-tile b{display:block;font-size:20px;color:#173458;margin-bottom:8px}
.intro-tile p,.framework-tile p{margin:0;color:#395570;font-size:17px;line-height:1.5}
.framework-tile{min-height:116px}
@media(max-width:700px){.intro-hero{padding:28px 22px}.intro-hero h1{letter-spacing:-1px!important}.intro-tile,.framework-tile{min-height:0}}
/* Persistent ambient gradient and floating graphics stay behind interactive controls. */
[data-testid=stAppViewContainer],[data-testid=stApp]{
 background:radial-gradient(ellipse at 4% 6%,#d7e9ff 0%,transparent 44%),
 radial-gradient(ellipse at 95% 28%,#e2d9ff 0%,transparent 46%),
 radial-gradient(ellipse at 15% 94%,#d4f3eb 0%,transparent 45%),
 linear-gradient(140deg,#edf5ff 0%,#f9fbff 48%,#e9e6fa 100%)!important;
 background-attachment:fixed!important
}
[data-testid=stMain]{isolation:isolate;background:transparent!important;position:relative}
.ambient-field{position:fixed;inset:0;overflow:hidden;pointer-events:none;z-index:-1;user-select:none}
.ambient-item{position:absolute;left:var(--x);top:var(--y);display:flex;align-items:center;gap:10px;
 color:#3D65BA;border:1px solid #7298D0;border-radius:16px;padding:12px 18px;
 background:linear-gradient(145deg,#ffffffc0,#e2edffb0);box-shadow:0 9px 30px #466caa22;
 font-size:20px;font-weight:750;opacity:.26;white-space:nowrap;animation:ambientFloat var(--dur) ease-in-out var(--delay) infinite alternate;will-change:transform}
.ambient-item:nth-child(2n){color:#6850A8;border-color:#a290ca;background:linear-gradient(140deg,#fff,#eadfff);opacity:.22}
.ambient-item:nth-child(3n){color:#267B75;border-color:#6fb3aa;background:linear-gradient(140deg,#fff,#d6f6ee);opacity:.24}
.ambient-symbol{display:grid;place-items:center;width:36px;height:36px;border-radius:10px;background:#b0c7f2a6;font-size:24px;color:#234f9c}
.ambient-item:nth-child(3n) .ambient-symbol{background:#a7dacf;color:#1c7a72}
@keyframes ambientFloat{0%{transform:translate3d(-12px,0,0) rotate(-6deg)}45%{transform:translate3d(calc(var(--dx)*.55),calc(var(--dy)*-.45),0) rotate(4deg)}100%{transform:translate3d(var(--dx),var(--dy),0) rotate(-2deg)}}
.guide-card{padding:23px 25px;margin:6px 0 12px;border:1px solid #ABC6EA;border-radius:16px;background:linear-gradient(125deg,#fdfefe 15%,#e4f0ff 100%);box-shadow:0 8px 28px #25458212}
.guide-card strong{display:block;font-size:23px;color:#173458;margin-bottom:8px}
.guide-card p{margin:0;color:#395570;font-size:18px;line-height:1.58}
.guide-hint{padding:15px 18px;margin:8px 0 14px;border-radius:12px;border:1px solid #BCD4EF;background:#ffffffda;color:#304762;line-height:1.55;font-size:17px}
.guide-hint b{color:#183b66}
.guide-step{padding:20px;border:1px solid #C7D8F0;background:#fffffff0;border-radius:14px}
.guide-step b{font-size:17px;color:#173458}.guide-step p{font-size:17px;line-height:1.6;color:#3F5570;margin:.35em 0 0}
[data-testid=stCaptionContainer] *{color:#435872!important;opacity:1!important}
[data-testid=stExpander]{background:#ffffffc2;border-radius:12px}
@media(max-width:700px){.ambient-item{font-size:16px;padding:8px 12px;opacity:.12!important}.ambient-symbol{width:25px;height:25px;font-size:17px}.guide-card{padding:17px}.guide-card strong{font-size:21px}}
@media(prefers-reduced-motion:reduce){.ambient-item{animation:none!important;will-change:auto}}
</style>
"""
TOKENS = [('AWS','cloud'),('SOC 2',''),('ISO/IEC 27001',''),('ISO/IEC 42001','ai'),('GDPR',''),('HIPAA',''),('NIST CSF',''),('Cloud security','cloud')]
def header():
    chips=''.join(f'<span class="signal-token {cls}">{name}</span>' for name,cls in TOKENS)
    return ('<div class="brand"><div class="brand-left"><div class="glyph">◆</div>'
            '<div class="brandname">Trust to Value<small>CUSTOMER SUCCESS OPERATIONS</small></div></div>'
            '<div class="signal-lane" aria-hidden="true"><div class="signal-track">'
            f'<div class="signal-group">{chips}</div><div class="signal-group">{chips}</div>'
            '</div></div><div class="brand-right"><b>Soumika Dhar</b>Simulation workspace · Release 0.8</div></div>')
FLOW = """<div class="flow-rail" role="img" aria-label="Cloud evidence flows to compliance review, customer action and business value">
<div class="flow-stage"><b>Cloud signals</b><span>AWS · identity · storage · logging</span></div><div class="flow-link"></div>
<div class="flow-stage"><b>Compliance evidence</b><span>SOC 2 · ISO · HIPAA · NIST · GDPR</span></div><div class="flow-link"></div>
<div class="flow-stage"><b>Customer action</b><span>Risk · remediation · adoption</span></div><div class="flow-link"></div>
<div class="flow-stage"><b>Business value</b><span>ROI · renewal · expansion</span></div></div>"""
PAUSE = "<style>.signal-track,.flow-link:after,.bar i,.ambient-item{animation:none!important}.ambient-field{display:none!important}.signal-lane{mask-image:none}.signal-track{flex-wrap:wrap}.signal-group:nth-child(2){display:none}.signal-group{flex-wrap:wrap}.signal-lane{height:auto}.stButton>button,[data-testid=stMetric]{transition:none!important;transform:none!important}</style>"

def ambient():
    items=[
      ('AWS','☁','4%','18%','24vw','18vh','22s','-3s'),
      ('SOC 2','✓','63%','8%','22vw','34vh','27s','-10s'),
      ('ISO/IEC 27001','◇','1%','62%','30vw','-28vh','30s','-13s'),
      ('CloudTrail','◎','76%','64%','-29vw','-16vh','25s','-5s'),
      ('IAM','⌁','42%','89%','-28vw','-24vh','23s','-9s'),
      ('ISO/IEC 42001','✧','68%','88%','14vw','-26vh','29s','-15s'),
      ('GDPR','▣','24%','32%','32vw','32vh','33s','-19s'),
      ('HIPAA','✚','4%','46%','25vw','-32vh','29s','-11s'),
      ('NIST CSF','◇','81%','35%','-34vw','18vh','31s','-20s'),
    ]
    return '<div class="ambient-field" aria-hidden="true">'+''.join(
        f'<div class="ambient-item" style="--x:{x};--y:{y};--dx:{dx};--dy:{dy};--dur:{dur};--delay:{delay}"><span class="ambient-symbol">{symbol}</span>{name}</div>'
        for name,symbol,x,y,dx,dy,dur,delay in items)+'</div>'

INTRO = """<section class="intro-hero"><p class="intro-kicker">An independent B2B SaaS portfolio</p>
<h1>Trust to Value</h1>
<p><strong>From cloud security evidence to customer success.</strong></p>
<p>What happens when a compliance customer loses visibility into their AWS security posture just weeks before renewal? Step into the role of a Customer Success Manager: investigate evidence gaps, understand regulatory scope, coordinate resolution, improve adoption and translate trust into measurable business value.</p>
<p class="hero-byline">Created by Soumika Dhar · Cloud security, GRC and strategic customer success</p></section>"""
