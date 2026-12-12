#!/usr/bin/env python3
# Phase 10 patch 2: AI review compares cases with the requirement title and description,
# finding kinds (Unsupported, Missing coverage, Incorrect mapping, Potential risk, Case defect, Requirement issue),
# optional recommendations, requirement basis per case, outdated vs latest review.
import sys
P='/Users/admin/sateesh/test-case-generator/index.html'
s=open(P).read()
def rep(old,new,n=1):
    global s
    c=s.count(old)
    if c!=n:
        print('COUNT MISMATCH',c,'expected',n,'for:',old[:200]);sys.exit(1)
    s=s.replace(old,new)

# CSS
rep('.stl{','''.knd{font-size:13px;font-weight:600;padding:0 8px;border-radius:4px;background:color-mix(in srgb,var(--c) 14%,transparent);color:var(--c);white-space:nowrap}
.opt{font-size:12px;font-weight:600;padding:0 6px;border-radius:4px;border:1px dashed var(--mute);color:var(--mute);white-space:nowrap}
.rvw{font-size:12px;font-weight:600;padding:0 6px;border-radius:4px;border:1px solid var(--pos);color:var(--pos);white-space:nowrap}
.rvw.old{border-color:var(--mute);color:var(--mute)}
.stl{''')

# HTML filters
rep('<option value="stale">Stale: changed after review</option></select></label><label>Group by <select id="ai-grp"><option value="none">No grouping</option><option value="req">Requirement</option><option value="case">Test case</option></select></label>',
    '<option value="stale">Outdated: changed after review</option></select></label><label>Kind <select id="ai-kind"><option value="all">All kinds</option></select></label><label>Need <select id="ai-need"><option value="all">Required and optional</option><option value="req">Required only</option><option value="opt">Optional recommendations</option></select></label><label>Group by <select id="ai-grp"><option value="none">No grouping</option><option value="kind">Kind</option><option value="req">Requirement</option><option value="case">Test case</option></select></label>')

# constants
rep("const PRI={High:3,Medium:2,Low:1};","""const KINDS=['Unsupported','Missing coverage','Incorrect mapping','Potential risk','Case defect','Requirement issue'],KINDC={Unsupported:'--neg','Missing coverage':'--bnd','Incorrect mapping':'--sec','Potential risk':'--ui','Case defect':'--mute','Requirement issue':'--int'},KINDK={unsupported:'Unsupported',missingcoverage:'Missing coverage',missing:'Missing coverage',coverage:'Missing coverage',incorrectmapping:'Incorrect mapping',wrongmapping:'Incorrect mapping',mapping:'Incorrect mapping',potentialrisk:'Potential risk',risk:'Potential risk',casedefect:'Case defect',defect:'Case defect',requirementissue:'Requirement issue',requirement:'Requirement issue'},BASL={stated:'Stated in the requirement',implied:'Implied by the requirement',unsupported:'Neither stated nor implied by the requirement'};
const own=(o,k)=>!!o&&typeof o==='object'&&Object.prototype.hasOwnProperty.call(o,k);
const kindK=v=>{const k=String(v||'').toLowerCase().replace(/[^a-z]/g,'');return own(KINDK,k)?KINDK[k]:''};
const kindOf=f=>KINDS.includes(f.kind)?f.kind:({Unsupported:'Unsupported','Missing scenario':'Missing coverage',Traceability:'Incorrect mapping',Requirement:'Requirement issue'})[f.cat]||(f.caseId?'Case defect':'Missing coverage');
function bAdd(src,ok,bas,chk){if(!src||typeof src!=='object'||Array.isArray(src))return;Object.keys(src).slice(0,1000).forEach(k0=>{const k=String(k0).trim().slice(0,60),id=ok(k)?k:ok(k.toUpperCase())?k.toUpperCase():'',b=String(src[k0]??'').toLowerCase().trim();if(id&&['stated','implied','unsupported'].includes(b)){bas[id]=b;if(chk)chk.add(id)}})}
const PRI={High:3,Medium:2,Low:1};""")

# state vars and reset
rep("aiGrp='none',exRun=''","aiGrp='none',aiKind='all',aiNeed='all',exRun=''")
rep("function resetView(){aiSev='All';aiFs='all';aiGrp='none';","function resetView(){aiSev='All';aiFs='all';aiGrp='none';aiKind='all';aiNeed='all';")

# staleness per finding
rep("function stOf(f,r,s=S,a=A){if(!r||!r.ch)return'';if(f.sup)return'sup';if(f.caseId){if(!(f.caseId in r.ch))return'';const c=s.cases.find(x=>x.id===f.caseId);return!c?'gone':chash(c)!==r.ch[f.caseId]?'chg':''}",
    "function stOf(f,r,s=S,a=A){if(!r||!r.ch)return'';if(f.sup)return'sup';if(r.rt!=null&&r.rt!==hsh(String(s.title||'')))return'title';if(f.caseId){if(!(f.caseId in r.ch))return'';const c=s.cases.find(x=>x.id===f.caseId);if(!c)return'gone';if(chash(c)!==r.ch[f.caseId])return'chg';if(r.rl&&a)for(const l of(f.reqId?[f.reqId]:c.reqs)){if(!own(r.rl,l))continue;const q=a.R.find(x=>x.id===l);if(!q||hsh(q.text)!==r.rl[l])return'rq'}return''}")
rep("const stB=(f,r)=>{const s=stOf(f,r);return s?`<span class=\"stl\">${s==='sup'?`Superseded by re-review #${num(f.sup)}`:s==='gone'?(f.caseId?'Case deleted after review':'Requirement line removed after review'):(f.caseId?'Case changed after review':'Requirement text changed after review')}</span>`:''};",
    "const stR=(s,f)=>s==='sup'?`Superseded by re-review #${num(f.sup)}`:'Outdated · '+(s==='title'?'Requirement title changed after review':s==='rq'?'Its requirement line changed after review':s==='gone'?(f.caseId?'Case deleted after review':'Requirement line removed after review'):(f.caseId?'Case changed after review':'Requirement text changed after review'));\n"
    "const stB=(f,r)=>{const s=stOf(f,r);return s?`<span class=\"stl\">${esc(stR(s,f))}</span>`:''};\n"
    "const rtChg=r=>!!r&&r.rt!=null&&r.rt!==hsh(String(S.title||''));\n"
    "const rvNo0=(f,r)=>num(f.rn)||num(r.runs&&r.runs[0]&&r.runs[0].no)||num(r.no)||1;\n"
    "const rvTxt=(f,r)=>r.sig!==sig()||rtChg(r)?`Review #${rvNo0(f,r)}, not affected by later changes`:`Latest review #${rvNo0(f,r)}`;\n"
    "const bsH=(f,r)=>{const b=f.caseId&&own(r.basis,f.caseId)?r.basis[f.caseId]:'';if(!own(BASL,b))return'';const cf=kindOf(f)==='Unsupported'&&b!=='unsupported';return `<dt>Requirement basis</dt><dd>${BASL[b]} <span class=\"note\">(Claude compared the case with the title and description)</span>${cf?'<span class=\"cerr\" style=\"display:block\">This conflicts with the finding: Claude also found the case supported. Check it yourself before acting on it.</span>':''}</dd>`};")

# counts
rep("function fsum(fs){const o={n:fs.length,open:0,resolved:0,ignored:0,Critical:0,Major:0,Minor:0,Unrated:0};fs.forEach(f=>{o[f.status]=(o[f.status]||0)+1;o[f.sev]=(o[f.sev]||0)+1});return o}",
    "function fsum(fs){const o={n:fs.length,open:0,resolved:0,ignored:0,Critical:0,Major:0,Minor:0,Unrated:0,reqOpen:0,optOpen:0};fs.forEach(f=>{o[f.status]=(o[f.status]||0)+1;o[f.sev]=(o[f.sev]||0)+1;if(f.status==='open'){if(f.opt)o.optOpen++;else o.reqOpen++}});return o}")
rep("${r.inc?', incomplete':''}${r.sig!==sig()?', outdated':''}`}","${r.inc?', incomplete':''}${r.sig!==sig()||rtChg(r)?', outdated':''}`}")
rep("return r?r.findings.filter(f=>(aiSev==='All'||f.sev===aiSev)&&(aiFs==='all'||(aiFs==='stale'?!!stOf(f,r):f.status===aiFs))):[]}",
    "return r?r.findings.filter(f=>(aiSev==='All'||f.sev===aiSev)&&(aiFs==='all'||(aiFs==='stale'?!!stOf(f,r):f.status===aiFs))&&(aiKind==='all'||kindOf(f)===aiKind)&&(aiNeed==='all'||(aiNeed==='opt')===!!f.opt)):[]}")

# finding card
rep("<span class=\"sev\" style=\"--c:var(${SEVC[f.sev]||'--mute'})\">${esc(sevName(f.sev))}</span><span class=\"fst\" data-st=\"${esc(f.status)}\">${esc(st)}</span>${f.cat?`<span class=\"note\">${esc(f.cat)}</span>`:''}<span class=\"note fid\">${esc(f.fid||'Finding '+num(f.n))}</span>${live?stB(f,r):''}</div><dl class=\"fdm\"><dt>Test case</dt><dd>${cB}</dd><dt>Requirement</dt><dd>${rB}</dd>",
    "<span class=\"sev\" style=\"--c:var(${SEVC[f.sev]||'--mute'})\">${esc(sevName(f.sev))}</span><span class=\"knd\" style=\"--c:var(${KINDC[kindOf(f)]||'--mute'})\">${esc(kindOf(f))}</span>${f.opt?'<span class=\"opt\">Optional recommendation</span>':''}<span class=\"fst\" data-st=\"${esc(f.status)}\">${esc(st)}</span>${f.cat?`<span class=\"note\">${esc(f.cat)}</span>`:''}<span class=\"note fid\">${esc(f.fid||'Finding '+num(f.n))}</span>${live?(stB(f,r)||`<span class=\"rvw\">${esc(rvTxt(f,r))}</span>`):`<span class=\"rvw old\">Earlier review #${rvNo0(f,r)}, replaced</span>`}</div><dl class=\"fdm\"><dt>Test case</dt><dd>${cB}</dd><dt>Requirement</dt><dd>${rB}</dd>${bsH(f,r)}")

# renderAI
rep("stale=!!r&&r.sig!==sig(),","stale=!!r&&(r.sig!==sig()||rtChg(r)),")
rep("rqc=!!(r&&r.rq&&r.rq!==hsh(S.req));","rqc=!!(r&&((r.rq&&r.rq!==hsh(S.req))||rtChg(r)));")
rep("${rqc?' The requirement text changed, so run a full review for current findings.':","${rqc?(rtChg(r)?' The requirement title changed, so run a full review for current findings: every finding from before the change is marked outdated.':' The requirement text changed, so run a full review for current findings.'):")
rep("else{t=u.n?`${u.n} finding${u.n>1?'s':''} · ${u.open} open`:'No problems found';",
    "else{t=u.n?`${u.n} finding${u.n>1?'s':''} · ${u.open} open${u.optOpen?` (${u.reqOpen} required, ${u.optOpen} optional)`:''}`:'No problems found';")
rep("if(r.old)d+=' Findings saved by an earlier version have no reason recorded.'}",
    "if(r.old)d+=' Findings saved by an earlier version have no reason recorded.'}\n"
    "if(r&&!aiBusy&&!failed){if(r.rt==null)d+=' This review ran before requirement titles were recorded, so the title was not part of it.';else{const bv=Object.values(r.basis&&typeof r.basis==='object'?r.basis:{}),bc=k=>bv.filter(x=>x===k).length;if(bv.length)d+=` Claude compared ${bv.length} case${bv.length===1?'':'s'} with the requirement title and description: ${bc('stated')} stated, ${bc('implied')} implied, ${bc('unsupported')} not supported.`}if(u&&u.optOpen)d+=` ${u.optOpen} open finding${u.optOpen===1?' is an optional recommendation':'s are optional recommendations'}, not a gap in the requirement.`}")
rep("op.textContent=k==='stale'?`Stale: changed after review (${stN})`:","op.textContent=k==='stale'?`Outdated: changed after review (${stN})`:")
rep("o.value=aiFs;$('#ai-grp').value=aiGrp}",
    "o.value=aiFs;$('#ai-grp').value=aiGrp;const ks=KINDS.filter(k=>r.findings.some(f=>kindOf(f)===k));if(aiKind!=='all'&&!ks.includes(aiKind))aiKind='all';$('#ai-kind').innerHTML=`<option value=\"all\">All kinds (${u.n})</option>`+ks.map(k=>`<option value=\"${esc(k)}\">${esc(k)} (${r.findings.filter(f=>kindOf(f)===k).length})</option>`).join('');$('#ai-kind').value=aiKind;const on=r.findings.filter(f=>f.opt).length,ne=$('#ai-need');ne.options[0].textContent=`Required and optional (${u.n})`;ne.options[1].textContent=`Required only (${u.n-on})`;ne.options[2].textContent=`Optional recommendations (${on})`;ne.value=aiNeed}")
rep("shown.forEach(f=>{const k=aiGrp==='req'?","shown.forEach(f=>{const k=aiGrp==='kind'?kindOf(f):aiGrp==='req'?")
rep("$('#tb-ai').textContent=aiBusy?'…':failed||(r&&r.inc&&!stale)?'!':r&&!stale?String(u.open):'';","$('#tb-ai').textContent=aiBusy?'…':failed||(r&&r.inc&&!stale)?'!':r&&!stale?String(u.reqOpen):'';")

# copy findings
rep("return `AI review by Claude, ${new Date(r.at).toLocaleString()}${r.sig!==sig()?' (outdated: the requirement or cases changed after it)':''}${r.inc?' (incomplete)':''}\\n${fl}`+fs.slice().sort(fsort).map(f=>`- ${f.fid||'Finding '+f.n} [${sevName(f.sev)}] [${FST[f.status]}] Test case:",
    "return `AI review by Claude, ${new Date(r.at).toLocaleString()}${r.sig!==sig()||rtChg(r)?' (outdated: the requirement or cases changed after it)':''}${r.inc?' (incomplete)':''}\\n${ctxTxt()}\\n${fl}`+fs.slice().sort(fsort).map(f=>`- ${f.fid||'Finding '+f.n} [${sevName(f.sev)}] [${kindOf(f)}${f.opt?', optional recommendation':''}] [${FST[f.status]}] [${(x=>x?stR(x,f):rvTxt(f,r))(stOf(f,r))}] Test case:")
rep("const r=S.review,fl=aiSev!=='All'||aiFs!=='all'?`Filter: ${aiSev==='All'?'all severities':sevName(aiSev)}, ${aiFs==='all'?'all statuses':FST[aiFs].toLowerCase()}\\n`:'';",
    "const r=S.review,fl=aiSev!=='All'||aiFs!=='all'||aiKind!=='all'||aiNeed!=='all'?`Filter: ${aiSev==='All'?'all severities':sevName(aiSev)}, ${aiFs==='all'?'all statuses':aiFs==='stale'?'outdated':FST[aiFs].toLowerCase()}, ${aiKind==='all'?'all kinds':aiKind}, ${aiNeed==='all'?'required and optional':aiNeed==='opt'?'optional only':'required only'}\\n`:'';")

# normalise Claude's findings
rep("return{sev:sevOf(f.severity),caseId:c?(asC(c)||c):'',","const kn=kindK(f.kind),nd=String(f.need||'').toLowerCase().trim(),op=/^(optional|recommend)/.test(nd)||(kn==='Potential risk'&&nd!=='required');\nreturn{sev:sevOf(f.severity),caseId:c?(asC(c)||c):'',")
rep("link:Array.isArray(f.link_to)?[...new Set(f.link_to.map(x=>canonId(x,ids)).filter(x=>ids.has(x)))]:[],status:'open',at:0,by:'',re:null}}",
    "link:Array.isArray(f.link_to)?[...new Set(f.link_to.map(x=>canonId(x,ids)).filter(x=>ids.has(x)))]:[],status:'open',at:0,by:'',re:null,kind:kn||undefined,opt:op||undefined}}")

# review prompt
rep("Platform${pf.length>1?'s':''} of the cases: ${pf.join(', ')||S.platform}. Each case states its own platform.\nRequirements:\n${R.map(r=>`${r.id}: ${r.text}`).join('\\n')}",
    "Platform${pf.length>1?'s':''} of the cases: ${pf.join(', ')||S.platform}. Each case states its own platform.\nThe requirement under review:\n${ctxTxt()}\nRequirement description, split into numbered requirement lines:\n${R.map(r=>`${r.id}: ${r.text}`).join('\\n')}")
rep("Check each of these and report every real problem you find:\n",
    "First compare every test case with the requirement title and description above, and decide its basis:\n- stated: the title or a requirement line states the behaviour;\n- implied: a careful tester would expect it from what is stated, such as validation of a stated input, an error for a stated failure, or values just outside a stated limit;\n- unsupported: neither stated nor reasonably implied.\n\nCheck each of these and report every real problem you find:\n")
rep("11. Unsupported cases: behaviour that no requirement states or implies.\n",
    "11. Unsupported cases: behaviour that the requirement title and description neither state nor reasonably imply. Report a case as unsupported only when its basis is unsupported, never for implied behaviour.\n")
rep("If there are no real problems, return an empty findings list.\n",
    "If there are no real problems, return an empty findings list.\nGive every finding a kind:\n- unsupported: a case tests behaviour the requirement does not state or imply;\n- missing_coverage: stated or implied behaviour that no case covers;\n- incorrect_mapping: a case linked to the wrong requirement line, or not linked to the line it verifies;\n- potential_risk: a risk worth testing that goes beyond what the requirement states, such as security, data exposure or misuse;\n- case_defect: a problem inside a case: steps, expected result, test data, boundaries, platform, duplicate or type;\n- requirement_issue: the requirement itself is ambiguous, contradictory or untestable.\nGive every finding a need: required when the requirement states or clearly implies it, optional for a recommendation or good practice beyond the requirement. A potential risk is optional unless the requirement states it. Never present an optional recommendation as a requirement gap or a defect.\n")
rep("In \"checked\", list the ID of every test case you checked${K>1||only?' in full in this request':''}.",
    "In \"checked\", list the ID of every test case you checked${K>1||only?' in full in this request':''}. In \"basis\", give the basis of each of those cases.")
rep("Reply with only this JSON:\n{\"checked\":[\"<test case IDs>\"],\"findings\":[{\"severity\":\"Critical|Major|Minor\",",
    "Reply with only this JSON:\n{\"checked\":[\"<test case IDs>\"],\"basis\":{\"<test case ID>\":\"stated|implied|unsupported\"},\"findings\":[{\"kind\":\"unsupported|missing_coverage|incorrect_mapping|potential_risk|case_defect|requirement_issue\",\"need\":\"required|optional\",\"severity\":\"Critical|Major|Minor\",")

# full review
rep("rq0=hsh(S.req),K=Math.ceil(all.length/RB),fs=[],chk=new Set();let drop=0,k=0;",
    "rq0=hsh(S.req),rt0=hsh(String(S.title||'')),cx0={module:String(S.module||''),title:String(S.title||''),rid:curRid()},K=Math.ceil(all.length/RB),fs=[],chk=new Set(),bas={};let drop=0,k=0;")
rep("if(Array.isArray(r.checked))r.checked.forEach(x=>{const v=String(x??'').trim();if(have.has(v))chk.add(v);else if(have.has(v.toUpperCase()))chk.add(v.toUpperCase())})}",
    "if(Array.isArray(r.checked))r.checked.forEach(x=>{const v=String(x??'').trim();if(have.has(v))chk.add(v);else if(have.has(v.toUpperCase()))chk.add(v.toUpperCase())});bAdd(r.basis,v=>have.has(v),bas,chk)}")
rep("S.review={v:3,sv:2,sig:s0,at:at1,no,ch:ch0,rl:rl0,rq:rq0,","out.forEach(f=>{f.rn=no});S.review={v:3,sv:2,sig:s0,at:at1,no,ch:ch0,rl:rl0,rq:rq0,rt:rt0,ctx:cx0,basis:bas,")

# re-review of changed cases
rep("if(r.rq&&r.rq!==hsh(S.req)){say('#ai-status','The requirement changed after this review, so run a full review.','err');return}",
    "if((r.rq&&r.rq!==hsh(S.req))||rtChg(r)){say('#ai-status','The requirement changed after this review, so run a full review.','err');return}")
rep("s0=sig(),K=Math.ceil(list.length/RB),fs=[],chk=new Set();let drop=0,k=0;","s0=sig(),K=Math.ceil(list.length/RB),fs=[],chk=new Set(),bas={};let drop=0,k=0;")
rep("if(Array.isArray(x.checked))x.checked.forEach(v=>{v=String(v??'').trim();if(v in ch0)chk.add(v);else if(v.toUpperCase() in ch0)chk.add(v.toUpperCase())})}",
    "if(Array.isArray(x.checked))x.checked.forEach(v=>{v=String(v??'').trim();if(own(ch0,v))chk.add(v);else if(own(ch0,v.toUpperCase()))chk.add(v.toUpperCase())});bAdd(x.basis,v=>own(ch0,v),bas,chk)}")
rep("const add=fs.slice(0,300).map((f,i)=>Object.assign({n:mx+i+1,fid:fidNew()},f));r.findings.push(...add);",
    "const add=fs.slice(0,300).map((f,i)=>Object.assign({n:mx+i+1,fid:fidNew(),rn:no},f));r.findings.push(...add);r.basis=Object.assign(r.basis&&typeof r.basis==='object'?r.basis:{},bas);")

# re-check prompt
rep("Requirements now:\n${R.map(r=>`${r.id}: ${r.text}`).join('\\n')}",
    "The requirement now:\n${ctxTxt()}\nRequirement lines now:\n${R.map(r=>`${r.id}: ${r.text}`).join('\\n')}")

# case ID rename moves the basis too
rep("if(rv.inc&&Array.isArray(rv.inc.miss))rv.inc.miss=rv.inc.miss.map(x=>x===from?to:x)};",
    "if(rv.inc&&Array.isArray(rv.inc.miss))rv.inc.miss=rv.inc.miss.map(x=>x===from?to:x);if(own(rv.basis,from)){rv.basis[to]=rv.basis[from];delete rv.basis[from]}};")

# reports
rep("function aiStat(s,a){const r=s.review;if(!r)return null;const u=fsum(r.findings),op=r.findings.filter(f=>f.status==='open');",
    "function aiStat(s,a){const r=s.review;if(!r)return null;const u=fsum(r.findings),op=r.findings.filter(f=>f.status==='open'&&!f.opt);")
rep("stale:r.findings.filter(f=>stOf(f,r,s,a)).length,old:r.sig!==sig()}}",
    "stale:r.findings.filter(f=>stOf(f,r,s,a)).length,opt:u.optOpen,old:r.sig!==sig()||(r.rt!=null&&r.rt!==hsh(String(s.title||'')))}}")
rep("n:'From the saved AI reviews. Stale findings are for cases or requirement lines changed after the review.',cols:['Requirement ID','Review','Reviewed at','Findings','Open','Critical open','Major open','Minor open',",
    "n:'From the saved AI reviews. Stale findings are for cases, requirement lines or the requirement title changed after the review. Optional findings are recommendations beyond the requirement, not gaps in it.',cols:['Requirement ID','Requirement title','Review','Reviewed at','Findings','Open, required','Open, optional','Critical open','Major open','Minor open',")
rep("return[rid(u),'#'+x.no,fmtFull(x.at),x.n,x.open,x.crit,","return[rid(u),ttl(u),'#'+x.no,fmtFull(x.at),x.n,x.open-x.opt,x.opt,x.crit,")

# listeners
rep("$('#ai-changed').addEventListener('click',reviewChanged);$('#ai-grp').addEventListener('change',e=>{aiGrp=e.target.value;renderAI()});",
    "$('#ai-changed').addEventListener('click',reviewChanged);$('#ai-grp').addEventListener('change',e=>{aiGrp=e.target.value;renderAI()});$('#ai-kind').addEventListener('change',e=>{aiKind=e.target.value;renderAI()});$('#ai-need').addEventListener('change',e=>{aiNeed=e.target.value;renderAI()});")

open(P,'w').write(s)
print('patched OK',len(s))
