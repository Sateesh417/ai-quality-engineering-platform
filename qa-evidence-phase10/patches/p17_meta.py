#!/usr/bin/env python3
# Phase 10 patch 1: structured requirement fields (module, requirement ID, title, description, platform),
# migration, and integration with generation, RTM, quality, execution, reports and backup.
import sys
P='/Users/admin/sateesh/test-case-generator/index.html'
s=open(P).read()
def rep(old,new,n=1):
    global s
    c=s.count(old)
    if c!=n:
        print('COUNT MISMATCH',c,'expected',n,'for:',old[:160]);sys.exit(1)
    s=s.replace(old,new)

# ---------- CSS ----------
rep('.cerr:empty{display:none}','''.cerr:empty{display:none}
.rq{color:var(--neg);font-weight:700}
.rqn{margin:0 0 2px}
.rctx{display:flex;flex-wrap:wrap;gap:2px 16px;margin:0 0 12px;padding:6px 10px;border:1px solid var(--line);border-radius:8px;font-size:14px;color:var(--mute);overflow-wrap:anywhere}
.rctx b{color:var(--ink);font-weight:600;margin-right:5px}
.rctx .miss{color:var(--neg);font-style:normal}
#ws-mod{overflow-wrap:anywhere}
input[aria-invalid=true],textarea[aria-invalid=true]{border-color:var(--neg)}''')

# ---------- HTML: requirement form ----------
rep('''<h2>Requirement</h2>
<label class="fl" for="req">Requirement or user story</label>
<textarea id="req" rows="9" placeholder="Paste acceptance criteria, a user story or a feature description"></textarea>
<label class="fl" for="prefix">Module, for IDs</label><input id="prefix" maxlength="16" placeholder="LOGIN">
<fieldset id="pfs" class="pfs"><legend class="fl">Platforms <span class="note">pick one or more; each gets its own cases</span></legend></fieldset>
<p id="pf-note" class="note pfn" role="status"></p>''','''<h2>Requirement</h2>
<p class="note rqn">Fields marked <span class="rq">*</span> are needed to save the requirement or generate cases. A draft can be kept without them.</p>
<label class="fl" for="mod">Module name <span class="rq" aria-hidden="true">*</span></label><input id="mod" maxlength="80" placeholder="Appointment Management" autocomplete="off" aria-required="true" aria-describedby="mod-err"><p id="mod-err" class="cerr" role="alert"></p>
<label class="fl" for="rid">Requirement ID</label><input id="rid" maxlength="24" spellcheck="false" autocomplete="off" aria-describedby="rid-help rid-err"><p id="rid-help" class="note"></p><p id="rid-err" class="cerr" role="alert"></p>
<label class="fl" for="rtitle">Requirement title <span class="rq" aria-hidden="true">*</span></label><input id="rtitle" maxlength="120" placeholder="Patient Appointment Booking" autocomplete="off" aria-required="true" aria-describedby="rtitle-err"><p id="rtitle-err" class="cerr" role="alert"></p>
<label class="fl" for="req">Requirement description <span class="rq" aria-hidden="true">*</span></label>
<textarea id="req" rows="9" placeholder="Acceptance criteria, a user story or a feature description. Each line gets its own line ID, such as REQ-001, for traceability." aria-required="true" aria-describedby="req-err"></textarea><p id="req-err" class="cerr" role="alert"></p>
<fieldset id="pfs" class="pfs"><legend class="fl">Platform <span class="note">pick one or more; each gets its own cases</span></legend></fieldset>
<p id="pf-note" class="note pfn" role="status"></p>
<label class="fl" for="prefix">Test case ID prefix <span class="note">optional</span></label><input id="prefix" maxlength="16" autocomplete="off" aria-describedby="prefix-help"><p id="prefix-help" class="note"></p>''')

# workspace header: module
rep('<b id="ws-name"></b>','<b id="ws-name"></b><span id="ws-mod" class="note"></span>')
# context lines in the requirement tabs
for v in ['cases','rtm','quality','ai']:
    rep(f'<div id="v-{v}" role="tabpanel" aria-labelledby="tab-{v}"',f'<div id="v-{v}" role="tabpanel" aria-labelledby="tab-{v}"')
rep('<div id="v-cases" role="tabpanel" aria-labelledby="tab-cases">','<div id="v-cases" role="tabpanel" aria-labelledby="tab-cases">\n<div class="rctx" role="group" aria-label="Requirement"></div>')
rep('<div id="v-rtm" role="tabpanel" aria-labelledby="tab-rtm" hidden>','<div id="v-rtm" role="tabpanel" aria-labelledby="tab-rtm" hidden>\n<div class="rctx" role="group" aria-label="Requirement"></div>')
rep('<div id="v-quality" role="tabpanel" aria-labelledby="tab-quality" hidden>','<div id="v-quality" role="tabpanel" aria-labelledby="tab-quality" hidden>\n<div class="rctx" role="group" aria-label="Requirement"></div>')
rep('<div id="v-ai" role="tabpanel" aria-labelledby="tab-ai" hidden>','<div id="v-ai" role="tabpanel" aria-labelledby="tab-ai" hidden>\n<div class="rctx" role="group" aria-label="Requirement"></div>')
# library
rep('placeholder="Search ID, name, module or text"','placeholder="Search ID, title, module or text"')
rep('<th>Requirement ID</th><th>Name</th><th>Module</th>','<th>Requirement ID</th><th>Title</th><th>Module</th>')
# bulk mark reviewed
rep('<button id="add" class="btn ghost sm" type="button">Add a case</button>','<button id="add" class="btn ghost sm" type="button">Add a case</button>\n<button id="rv-all" class="btn ghost sm" type="button" hidden>Mark all reviewed</button>')

# ---------- state ----------
rep("const blank=()=>({...xtra(),req:'',prefix:'',","const blank=()=>({...xtra(),req:'',module:'',title:'',ridWant:'',prefix:'',")
rep("const fresh=()=>({...xtra(),req:SREQ,prefix:'LOGIN',","const fresh=()=>({...xtra(),req:SREQ,module:'Authentication',title:'Login sign-in (sample)',ridWant:'',prefix:'LOGIN',")

# isEmpty now also looks at title and module, so a draft with only those typed is kept
rep("const isEmpty=s=>!String(s&&s.req||'').trim()&&!((s&&s.cases)||[]).length;",
    "const noBody=s=>!String(s&&s.req||'').trim()&&!((s&&s.cases)||[]).length,isEmpty=s=>noBody(s)&&!String(s&&s.title||'').trim()&&!String(s&&s.module||'').trim();")

# helpers after cut()
rep("const MAPL={ai:'AI · Claude'","""const modPfx=m=>{const w=String(m||'').toUpperCase().replace(/[^A-Z0-9]+/g,' ').trim().split(' ').filter(Boolean);let o='';for(const x of w){const n=o?o+'-'+x:x;if(n.length>16)break;o=n}return o||(w[0]||'').slice(0,16)};
const MAPL={ai:'AI · Claude'""")

# save(): keep the library title and module in step with the record; demote only when the body is empty
rep("const it0=cur();if(it0&&it0.status==='saved'&&isEmpty(S)){","if(!S.meta0||typeof S.meta0!=='object')S.meta0={title:String(S.title||''),module:String(S.module||'')};const it0=cur();if(it0&&it0.status==='saved'&&noBody(S)){")
rep("if(changed){if(!quiet)it.updated=nowIso();if(it.auto)it.name=S.sample&&S.req===SREQ?'Login sign-in (sample)':autoName(S);it.platform=pfList().join(', ');it.cases=S.cases.length;it.module=String(S.prefix||'');",
    "if(changed){if(!quiet)it.updated=nowIso();{const tt=String(S.title||'').trim();it.name=(tt||(S.sample&&S.req===SREQ?'Login sign-in (sample)':autoName(S))||it.name).slice(0,120);it.auto=!tt}it.platform=pfList().join(', ');it.cases=S.cases.length;it.module=String(S.module||'').trim().slice(0,80);")
rep("if(it.empty&&!isEmpty(S))it.empty=false;","if(it.empty&&!noBody(S))it.empty=false;")

# test case ID prefix falls back to the module name
rep("const pfx=()=>{const p=String(S.prefix||'').toUpperCase()","const pfx=()=>{const p=String(String(S.prefix||'').trim()||modPfx(S.module)).toUpperCase()")

# ---------- migration ----------
rep("function migrate(){const same=","function migrate(it){const same=")
rep("if(!S.reviewErr||typeof S.reviewErr.msg!=='string')S.reviewErr=null;migX()}",
    "if(!S.reviewErr||typeof S.reviewErr.msg!=='string')S.reviewErr=null;migX();migT(it)}\n"
    "function migT(it){S.title=(typeof S.title==='string'?S.title:'').slice(0,120);S.module=(typeof S.module==='string'?S.module:'').slice(0,80);S.ridWant=typeof S.ridWant==='string'?S.ridWant.slice(0,24):'';"
    "const m=S.meta0;if(!m||typeof m!=='object'||typeof m.title!=='string'||typeof m.module!=='string'){if(!S.title.trim())S.title=String((it&&typeof it.name==='string'&&it.name)||(S.sample&&S.req===SREQ?'Login sign-in (sample)':autoName(S))||'').slice(0,120);if(!S.module.trim())S.module=String((it&&typeof it.module==='string'&&it.module)||S.prefix||'').slice(0,80);S.meta0={title:S.title,module:S.module};migDirty=true}"
    "if(S.review&&S.review.basis&&typeof S.review.basis!=='object')delete S.review.basis}")
rep("S=Object.assign(blank(),JSON.parse(JSON.stringify(d0)));migrate();","S=Object.assign(blank(),JSON.parse(JSON.stringify(d0)));migrate(it);")
rep("leaveRec();migDirty=false;S=Object.assign(blank(),d0);migrate();initVer();LIB.active=id;","leaveRec();migDirty=false;S=Object.assign(blank(),d0);migrate(libItem(id));initVer();LIB.active=id;")
rep("S=data?Object.assign(blank(),data):blank();migrate();initVer();","S=data?Object.assign(blank(),data):blank();migrate(libItem(id));initVer();")

# ---------- form fill, busy lock, validation helpers ----------
rep("function fill(){$('#req').value=S.req;$('#prefix').value=S.prefix;",
    "function fill(){$('#req').value=S.req;$('#prefix').value=S.prefix;$('#mod').value=S.module||'';$('#rtitle').value=S.title||'';fillRid();paintPfx();paintReqErr([]);")
rep("function setBusy(b){const gb=b&&!aiBusy;$('#req').readOnly=gb;$('#prefix').readOnly=gb;",
    "function setBusy(b){const gb=b&&!aiBusy;$('#req').readOnly=gb;$('#prefix').readOnly=gb;['#mod','#rtitle','#rid'].forEach(x=>{$(x).readOnly=gb;$(x).title=gb?'Locked while Claude writes cases. Press Stop to edit.':''});")
rep("function setBusy(b){","""const peekRid=()=>{let n=LIB?LIB.next||1:1;const has=new Set((LIB?LIB.items:[]).map(x=>x.rid.toUpperCase()));while(has.has(rqId(n)))n++;return rqId(n)};
function ridErr(v,id){if(!/^[A-Za-z0-9][A-Za-z0-9._-]{0,23}$/.test(v))return 'Use 1 to 24 letters, digits, dots, dashes or underscores for the requirement ID, starting with a letter or digit.';if(LIB&&LIB.items.some(y=>y.id!==id&&y.rid.toUpperCase()===v.toUpperCase()))return `${v} is already used by another requirement. Pick another ID.`;return ''}
function fillRid(){if(!LIB)return;const it=cur(),el=$('#rid');el.value=it?it.rid:(S.ridWant||'');el.placeholder=it?'':peekRid();$('#rid-help').textContent=it?'Change it here or in the library. Links, test runs and exports follow the new ID.':`Leave it empty to get ${peekRid()} when you save, or type your own.`;$('#rid-err').textContent='';el.removeAttribute('aria-invalid')}
function paintPfx(){const d=modPfx(S.module),own=String(S.prefix||'').trim();$('#prefix').placeholder=d||'LOGIN';$('#prefix-help').textContent=`New test case IDs look like ${pfx()}001${own?'':d?', from the module name':''}. Existing IDs never change.`}
const ctxTxt=()=>`Module: ${String(S.module||'').trim()||'not given'}\\nRequirement ID: ${curRid()}\\nRequirement title: ${String(S.title||'').trim()||'not given'}`;
function paintCtx(){const it=LIB?cur():null,m=String(S.module||'').trim(),t=String(S.title||'').trim(),w=String(S.ridWant||'').trim(),r=it?it.rid:w?w+' (when saved)':'not saved yet',h=`<span><b>Module</b>${m?esc(m):'<i class="miss">not set</i>'}</span><span><b>Requirement ID</b>${esc(r)}</span><span><b>Title</b>${t?esc(t):'<i class="miss">not set</i>'}</span>`;document.querySelectorAll('.rctx').forEach(p=>{if(p.innerHTML!==h)p.innerHTML=h})}
const RQF=[['#mod','Module name','Enter the module name, such as Appointment Management.'],['#rtitle','Requirement title','Enter a short title for the requirement.'],['#req','Requirement description','Enter the requirement description: acceptance criteria or a user story.']];
function reqMiss(){const v={'#mod':S.module,'#rtitle':S.title,'#req':S.req};return RQF.filter(f=>!String(v[f[0]]||'').trim())}
function paintReqErr(m){RQF.forEach(([sel,,t])=>{const on=m.some(x=>x[0]===sel),el=$(sel);$(sel+'-err').textContent=on?t:'';if(on)el.setAttribute('aria-invalid','true');else el.removeAttribute('aria-invalid')})}
function reqClr(sel,v){const el=$(sel);if(String(v||'').trim()&&el.getAttribute('aria-invalid')==='true'){el.removeAttribute('aria-invalid');$(sel+'-err').textContent=''}}
function reqOk(act){const m=reqMiss();paintReqErr(m);if(!m.length)return true;status(`${act} needs the ${lst(m.map(x=>x[1].toLowerCase()))}. Fill in the required field${m.length>1?'s':''} first.`,'err');$(m[0][0]).focus();return false}
function metaApply(id,nt,nm,by){const act=LIB&&id===LIB.active,it=libItem(id),d0=act?S:recRead(id);if(!d0)return[];const m0=d0.meta0&&typeof d0.meta0==='object'&&typeof d0.meta0.title==='string'?d0.meta0:{title:String(typeof d0.title==='string'&&d0.title?d0.title:it?.name||''),module:String(typeof d0.module==='string'?d0.module:it?.module||'')};const at=Date.now(),ch=[];
if(nt!=null){nt=String(nt).slice(0,120);if(nt!==m0.title){const x={at,kind:'name',old:m0.title,new:nt,by};const cs=(d0.cases||[]).filter(c=>c&&typeof c==='object');if(m0.title.trim()&&nt.trim()&&cs.length){const w=`Requirement title changed from "${cut(m0.title,80)}" to "${cut(nt,80)}". Check that this case still fits the requirement.`;cs.forEach(c=>{c.rv={at,v:+d0.ver||0,why:cut((c.rv&&typeof c.rv.why==='string'?c.rv.why+' ':'')+w,900)}});x.aff=cs.map(c=>c.id)}ch.push(x);m0.title=nt}d0.title=nt;if(it&&nt.trim()){it.name=nt.trim();it.auto=false}}
if(nm!=null){nm=String(nm).slice(0,80);if(nm!==m0.module){ch.push({at,kind:'module',old:m0.module,new:nm,by});m0.module=nm}d0.module=nm;if(it)it.module=nm.trim()}
d0.meta0=m0;if(ch.length){d0.chg=[...ch.slice().reverse(),...(Array.isArray(d0.chg)?d0.chg:[])].slice(0,100);if(it)it.updated=nowIso()}
if(act){if(ch.length){lastJson='';save()}}else if(ch.length){lsSet(RKEY(id),JSON.stringify(d0));cache.delete(id)}if(it)libWrite();return ch}
function commitMeta(by){if(!LIB)return[];if(!LIB.active){S.meta0={title:String(S.title||''),module:String(S.module||'')};return[]}const ch=metaApply(LIB.active,S.title,S.module,by||'edit');if(ch.length){const f=ch.find(x=>x.aff&&x.aff.length);render();paintWs();if(f)status(`Requirement title changed. ${f.aff.length} test case${f.aff.length===1?' is':'s are'} flagged for review, and AI findings from before the change are marked outdated.`,'ok')}return ch}
function ridChange(v){const it=cur(),e=$('#rid-err'),el=$('#rid'),bad=m=>{e.textContent=m;el.setAttribute('aria-invalid','true')},ok=()=>{e.textContent='';el.removeAttribute('aria-invalid')};
if(xTab||busy){fillRid();status(xTab?'Reload the page first: this workspace changed in another tab.':'Wait until Claude finishes, or press Stop first.','err');return}
if(!it){if(!v){ok();S.ridWant='';save();fillRid();paintCtx();return}const m=ridErr(v,null);if(m){bad(m);return}ok();S.ridWant=v;save();paintCtx();status(`${v} will be the requirement ID when you save this requirement.`,'ok');return}
if(v===it.rid){ok();return}if(!v){bad('Enter a requirement ID. A saved requirement always has one.');return}const m=ridErr(v,it.id);if(m){bad(m);return}ok();
const x={at:Date.now(),kind:'id',old:it.rid,new:v};it.rid=v;libWrite();logRec(it.id,x);fillRid();paintWs();render();status(`Requirement ID changed from ${x.old} to ${v}. Links, test runs and exports use the new ID.`,'ok')}
function setBusy(b){""")

# ---------- listeners ----------
rep("$('#prefix').addEventListener('input',e=>{S.prefix=e.target.value;save()});",
    "$('#prefix').addEventListener('input',e=>{S.prefix=e.target.value;paintPfx();save()});\n"
    "$('#mod').addEventListener('input',e=>{S.module=e.target.value.slice(0,80);reqClr('#mod',S.module);paintPfx();save();paintWs()});\n"
    "$('#rtitle').addEventListener('input',e=>{S.title=e.target.value.slice(0,120);reqClr('#rtitle',S.title);save();paintWs()});\n"
    "['#mod','#rtitle'].forEach(x=>{$(x).addEventListener('change',()=>commitMeta('edit'));$(x).addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();commitMeta('edit')}})});\n"
    "$('#rid').addEventListener('change',e=>ridChange(e.target.value.trim()));$('#rid').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();ridChange(e.target.value.trim())}});\n"
    "$('#rv-all').addEventListener('click',async()=>{const l=S.cases.filter(c=>c.rv);if(!l.length)return;const ch=await choose(`Mark ${l.length} case${l.length===1?'':'s'} as reviewed?`,`Do this only after checking that ${l.length===1?'the case still fits':'each case still fits'} the changed requirement. The reasons they were flagged stay in the requirement history.`,[['go',`Mark ${l.length} reviewed`,'primary']]);if(ch!=='go')return;const keep=l.map(c=>[c,c.rv]);l.forEach(c=>{delete c.rv});render();toast(`Marked ${l.length} case${l.length===1?'':'s'} as reviewed.`,'Undo',()=>{keep.forEach(([c,v])=>{c.rv=v});render()})});")
rep("$('#req').addEventListener('input',e=>{S.req=e.target.value;","$('#req').addEventListener('input',e=>{S.req=e.target.value;reqClr('#req',S.req);")

# render(): context and bulk button
rep("function render(){REC=plan();","function render(){paintCtx();REC=plan();")
rep("$('#fr').options[1].textContent=`Needs review (${A.rev})`;","$('#fr').options[1].textContent=`Needs review (${A.rev})`;{const b=$('#rv-all');b.hidden=!A.rev;b.textContent=`Mark ${A.rev} reviewed`}")

# ---------- workspace header ----------
rep("$('#ws-id').textContent=dr?'Draft':it?it.rid:'';$('#ws-name').textContent=dr?(emp?'New requirement':autoName(S)):it?it.name:'';",
    "$('#ws-id').textContent=dr?'Draft':it?it.rid:'';$('#ws-name').textContent=String(S.title||'').trim()||(dr?(emp?'New requirement':autoName(S)||'Untitled requirement'):it?it.name:'');$('#ws-mod').textContent=String(S.module||'').trim()?'Module: '+S.module.trim():'Module not set';paintCtx();")

# ---------- lifecycle ----------
rep("function promote(st,by){if(st==='saved'&&isEmpty(S)){status('Nothing to save yet: type or paste a requirement first. Empty requirements are not saved to the library.','err');return false}",
    "function promote(st,by){if(st==='saved'&&isEmpty(S)){status('Nothing to save yet: type or paste a requirement first. Empty requirements are not saved to the library.','err');return false}\nif(st==='saved'&&by!=='generate'&&!reqOk('Saving'))return false;")
rep("if(LIB.active){const it=cur();if(!it)return false;if(st==='saved'&&it.status!=='saved'){it.status='saved';it.empty=false}commitText(by);lastJson='';save();return true}",
    "if(LIB.active){const it=cur();if(!it)return false;if(st==='saved'&&it.status!=='saved'){it.status='saved';it.empty=false}metaApply(LIB.active,S.title,S.module,by);commitText(by);lastJson='';save();return true}")
rep("const t=nowIso(),it={id:newKey(),rid:nextRid(),name:autoName(S),auto:true,created:t,updated:t,archived:false,status:st,module:String(S.prefix||''),desc:cut(S.req,160),",
    "const w0=String(S.ridWant||'').trim(),wOk=w0&&!ridErr(w0,null),tt=String(S.title||'').trim(),t=nowIso(),it={id:newKey(),rid:wOk?w0:nextRid(),name:(tt||autoName(S)||'Untitled requirement').slice(0,120),auto:!tt,created:t,updated:t,archived:false,status:st,module:String(S.module||'').trim().slice(0,80),desc:cut(S.req,160),")
rep("LIB.items.push(it);LIB.active=it.id;S.sample=false;commitText(by);lastJson='';save();if(!saveErr)lsDel(SCR);paintWs();return true}",
    "LIB.items.push(it);LIB.active=it.id;S.sample=false;S.ridWant='';S.meta0={title:String(S.title||''),module:String(S.module||'')};commitText(by);lastJson='';save();if(!saveErr)lsDel(SCR);fillRid();paintWs();if(w0&&!wOk)toast(`${w0} was already used, so this requirement got ${it.rid}.`);return true}")
rep("function leaveRec(){if(LIB&&LIB.active&&commitText('edit'))A=analyze();save()}",
    "function leaveRec(){if(LIB&&LIB.active){metaApply(LIB.active,S.title,S.module,'edit');if(commitText('edit'))A=analyze()}save()}")
rep("ch=await choose('Keep this draft?',`\"${autoName(S)}\" is not in the library yet",
    "ch=await choose('Keep this draft?',`\"${String(S.title||'').trim()||autoName(S)||'This draft'}\" is not in the library yet")
# generate: required fields
rep("if(!text){bad('Paste a requirement or user story first.');$('#req').focus();return}",
    "{const m=reqMiss();if(m.length){paintReqErr(m);bad(`Generating needs the ${lst(m.map(x=>x[1].toLowerCase()))}. Fill in the required field${m.length>1?'s':''} first.`);$(m[0][0]).focus();return}}")
rep("else{const it=cur();if(it&&it.status!=='saved'){it.status='saved';it.empty=false;libWrite()}commitText('generate')}",
    "else{const it=cur();if(it&&it.status!=='saved'){it.status='saved';it.empty=false;libWrite()}metaApply(LIB.active,S.title,S.module,'generate');commitText('generate')}")

# duplicate: the copy gets its own title, module and history baseline
rep("Object.assign(dd,{sample:false,review:null,","Object.assign(dd,{title:(String(src.title||it.name)+' (copy)').slice(0,120),module:String(typeof src.module==='string'?src.module:it.module||'').slice(0,80),ridWant:'',sample:false,review:null,")
rep("dd.snap=Object.fromEntries(dd.cases.map(c=>[c.key,c.reqs.slice()]));\nif(!lsSet(RKEY(nk)","dd.snap=Object.fromEntries(dd.cases.map(c=>[c.key,c.reqs.slice()]));dd.meta0={title:dd.title,module:dd.module};\nif(!lsSet(RKEY(nk)")
rep("LIB.items.push({id:nk,rid:nr,name:(it.name+' (copy)').slice(0,80),auto:false,created:t,updated:t,archived:false,status:isEmpty(dd)?'draft':'saved',module:it.module,",
    "LIB.items.push({id:nk,rid:nr,name:dd.title,auto:false,created:t,updated:t,archived:false,status:noBody(dd)?'draft':'saved',module:dd.module,")

# library rename keeps record title in step
rep("if(!nm){say('#lib-status','Enter a name first.','err');$('#lib-body .ren').focus();return}","if(!nm){say('#lib-status','Enter a title first.','err');$('#lib-body .ren').focus();return}")
rep("const ch=[];if(ri!==it.rid){ch.push({at:Date.now(),kind:'id',old:it.rid,new:ri});it.rid=ri}const nn=nm.slice(0,80);if(nn!==it.name){ch.push({at:Date.now(),kind:'name',old:it.name,new:nn});it.name=nn;it.auto=false}\nrenId=null;libWrite();ch.forEach(x=>logRec(id,x));renderLib();paintWs();say('#lib-status',ch.length?`Saved ${ch.map(x=>x.kind==='id'?`the new ID ${x.new}`:'the new name').join(' and ')}. Links, test runs and exports use it from now on.`:'Nothing changed.','ok');",
    "const ch=[];if(ri!==it.rid){const x={at:Date.now(),kind:'id',old:it.rid,new:ri};it.rid=ri;libWrite();logRec(id,x);ch.push(x)}ch.push(...metaApply(id,nm.slice(0,120),null,'rename'));if(id===LIB.active){fill();render()}\nrenId=null;libWrite();renderLib();paintWs();say('#lib-status',ch.length?`Saved ${ch.map(x=>x.kind==='id'?`the new ID ${x.new}`:'the new title').join(' and ')}. Links, test runs and exports use it from now on.${ch.some(x=>x.aff&&x.aff.length)?' Its test cases are flagged for review because the title changed.':''}`:'Nothing changed.','ok');")
rep('<input class="ren" value="${esc(x.name)}" maxlength="80" aria-label="Name for ${ni}">','<input class="ren" value="${esc(x.name)}" maxlength="120" aria-label="Title for ${ni}">')

# history
rep("if(x.kind==='name')return `<li>${w}Name changed from \"${esc(x.old)}\" to \"${esc(x.new)}\".</li>`;",
    "if(x.kind==='name')return `<li>${w}Title changed from \"${esc(x.old)}\" to \"${esc(x.new)}\".${ab?` Test cases flagged for review: ${ab}`:''}</li>`;\nif(x.kind==='module')return `<li>${w}Module changed from \"${esc(x.old||'not set')}\" to \"${esc(x.new||'not set')}\".</li>`;")

# ---------- generation prompt ----------
rep("The tester's requirement, split into numbered requirements:\n${R.map(r=>`${r.id}: ${r.text}`).join('\\n')}",
    "The requirement:\n${ctxTxt()}\n\nRequirement description, split into numbered requirement lines:\n${R.map(r=>`${r.id}: ${r.text}`).join('\\n')}")
rep("Never list every requirement, and never write a case that no requirement states or implies.\n",
    "Never list every requirement, and never write a case that no requirement states or implies.\n- Every case must test behaviour that the requirement title or description states or reasonably implies. Do not invent features, screens, roles or rules the requirement does not mention.\n")

# ---------- quality ----------
rep("function sections(){const a=A,s=[];","function sections(){const a=A,s=[];const mq=reqMiss();if(mq.length)s.push({t:'Requirement details',sev:'Error',hint:'Module name, requirement title and description are required. Generation and the AI review compare cases with them.',it:mq.map(x=>`<li>${esc(x[1])} is missing.</li>`)});")
rep("hint:'The requirement text changed after these cases were written or linked. Check each case still matches, then mark it reviewed in the case.'",
    "hint:'The requirement title or description changed after these cases were written or linked. Check each case still matches, then mark it reviewed in the case, or use Mark all reviewed in the Test cases tab.'")
rep("let o=`Test case quality report\\nScore:","let o=`Test case quality report\\n${ctxTxt()}\\nScore:")

# ---------- exports ----------
rep("'Platform','Source requirement','Needs review'];","'Platform','Source requirement','Needs review','Requirement title','Module'];")
rep("c.platform||'',curRid(),c.rv?'Yes: '+c.rv.why:''];","c.platform||'',curRid(),c.rv?'Yes: '+c.rv.why:'',String(S.title||''),String(S.module||'')];")
rep("function gher(){const f=(S.req.trim().split('\\n')[0]||'Requirement').slice(0,100);return `Feature: ${f}\\n\\n`+",
    "function gher(){const f=(String(S.title||'').trim()||S.req.trim().split('\\n')[0]||'Requirement').slice(0,120),gm=[String(S.module||'').trim()&&'Module: '+String(S.module).trim(),cur()&&'Requirement ID: '+cur().rid].filter(Boolean).join(' · ');return `Feature: ${f}\\n${gm?'  '+gm+'\\n':''}\\n`+")
rep("'Confirmed links','Links not confirmed','Mapping reasons','Requirement name'],","'Confirmed links','Links not confirmed','Mapping reasons','Requirement title','Module'],")
rep("j(x=>mreason(x,r.id)),cur()?.name||'']})]","j(x=>mreason(x,r.id)),String(S.title||'')||cur()?.name||'',String(S.module||'')]})]")
rep("function chainTsv(sep='\\t'){const qt=cell(sep),rid=curRid(),it=cur(),nm=it?it.name:'Unsaved draft',vr=S.ver||'',rows=[['Requirement ID','Requirement name','Version',",
    "function chainTsv(sep='\\t'){const qt=cell(sep),rid=curRid(),it=cur(),nm=String(S.title||'').trim()||(it?it.name:'Unsaved draft'),md=String(S.module||''),vr=S.ver||'',rows=[['Module','Requirement ID','Requirement title','Version',")
rep("if(!cs.length)rows.push([rid,nm,vr,r.id,","if(!cs.length)rows.push([md,rid,nm,vr,r.id,")
rep("rows.push([rid,nm,vr,r.id,r.text,c.id,","rows.push([md,rid,nm,vr,r.id,r.text,c.id,")
rep("A.unlinked.forEach(c=>rows.push([rid,nm,vr,'','',c.id,","A.unlinked.forEach(c=>rows.push([md,rid,nm,vr,'','',c.id,")

# ---------- execution ----------
rep("rid:it?it.rid:i.rid,pri:c?c.priority:i.priority,","rid:it?it.rid:i.rid,rt:it?it.name:(i.rt||''),mod:it?it.module:(i.mod||''),pri:c?c.priority:i.priority,")
rep("<td>${esc(x.title)}${x.c?'':","<td>${esc(x.title)}${x.rt||x.mod?`<span class=\"note\" style=\"display:block\">${esc([x.rt,x.mod&&'Module: '+x.mod].filter(Boolean).join(' · '))}</span>`:''}${x.c?'':")
rep("return c&&it?{rec,ck,cid:c.id,title:c.title,rid:it.rid,","return c&&it?{rec,ck,cid:c.id,title:c.title,rid:it.rid,rt:it.name,mod:it.module,")
rep("title:c?c.title:item.title,rid:it?it.rid:item.rid,platform:run.platform,","title:c?c.title:item.title,rid:it?it.rid:item.rid,rt:it?it.name:(item.rt||''),mod:it?it.module:(item.mod||''),platform:run.platform,")
rep("['Case at the time',`${e.cid} · ${e.title}`]]","['Case at the time',`${e.cid} · ${e.title}`],['Requirement at the time',e.rt?`${e.rid} · ${e.rt}${e.mod?' · Module: '+e.mod:''}`:'']]")
rep("'Build version','Requirement ID','Test case ID','Title','Requirement lines',","'Build version','Module','Requirement ID','Requirement title','Test case ID','Title','Requirement lines',")
rep("return[run.id,run.name,run.platform,run.env,run.build,x.rid,x.cid,","return[run.id,run.name,run.platform,run.env,run.build,x.mod||'',x.rid,x.rt||'',x.cid,")

# ---------- reports ----------
rep("rid=u=>u.it?u.it.rid:'Unsaved draft',","rid=u=>u.it?u.it.rid:'Unsaved draft',ttl=u=>String(u.d.title||'').trim()||(u.it?u.it.name:''),mdl=u=>String(u.d.module||'').trim()||(u.it?u.it.module:''),")
rep("cols:['Requirement ID','Name','Version','Requirement lines',","cols:['Requirement ID','Requirement title','Module','Version','Requirement lines',")
rep("rows:units.map(u=>[rid(u),u.it.name,u.d.ver||'–',","rows:units.map(u=>[rid(u),ttl(u),mdl(u),u.d.ver||'–',")
rep("n:`${rid(units[0])}: one row per requirement line.`","n:`${rid(units[0])} · ${ttl(units[0])||'no title'} · Module: ${mdl(units[0])||'not set'}. One row per requirement line.`")
rep("cols:['Run ID','Platform','Requirement ID','Test case ID','Title','Status',","cols:['Run ID','Platform','Requirement ID','Requirement title','Test case ID','Title','Status',")
rep("map(x=>[r.id,r.platform,x.rid,x.cid,x.title,x.st,","map(x=>[r.id,r.platform,x.rid,x.rt||'',x.cid,x.title,x.st,")
rep("cols:['Defect','Run ID','Requirement ID','Test case ID',","cols:['Defect','Run ID','Requirement ID','Requirement title','Test case ID',")
rep("return[e.defect,r?r.id:'',libItem(e.rec)?.rid||e.rid,e.cid,","return[e.defect,r?r.id:'',libItem(e.rec)?.rid||e.rid,libItem(e.rec)?.name||e.rt||'',e.cid,")
rep("return{secs,scope:all?'All requirements in the library':rid(units[0])}}","return{secs,scope:all?'All requirements in the library':`${rid(units[0])} · ${ttl(units[0])||'no title'} (Module: ${mdl(units[0])||'not set'})`}}")

# ---------- backup and import ----------
rep("S=Object.assign(blank(),JSON.parse(JSON.stringify(dd)));if(!('typeMode' in dd))S.typeMode='manual';if(!('countMode' in dd))S.countMode=S.count===12?'ai':'custom';migrate();",
    "S=Object.assign(blank(),JSON.parse(JSON.stringify(dd)));if(!('typeMode' in dd))S.typeMode='manual';if(!('countMode' in dd))S.countMode=S.count===12?'ai':'custom';migrate({name:typeof x.name==='string'?x.name.slice(0,120):'',module:typeof x.module==='string'?x.module.slice(0,80):''});")
rep("out.push({key:String(x.key||x.id||''),rid,was:want,name:String(x.name||autoName(clean)).slice(0,80),",
    "const inm=(String(clean.title||'').trim()||String(x.name||'')||autoName(clean)||'Imported requirement').slice(0,120),imd=String(clean.module||'').trim().slice(0,80);clean.title=inm;clean.module=imd;clean.ridWant='';clean.meta0={title:inm,module:imd};\nout.push({key:String(x.key||x.id||''),rid,was:want,name:inm,")
rep("archived:!!x.archived,module:String(x.module||clean.prefix||'').slice(0,40),","archived:!!x.archived,module:imd,")
rep("title:s(i.title),rid:s(i.rid),reqs:Array.isArray(i.reqs)","title:s(i.title),rid:s(i.rid),rt:s(i.rt).slice(0,120),mod:s(i.mod).slice(0,80),reqs:Array.isArray(i.reqs)")
rep("cid:s(e.cid),title:s(e.title),rid:s(e.rid),platform:s(e.platform),","cid:s(e.cid),title:s(e.title),rid:s(e.rid),rt:s(e.rt).slice(0,120),mod:s(e.mod).slice(0,80),platform:s(e.platform),")
rep("LIB.items.push({id:key,rid:o.rid,name:o.name,auto:false,created:o.created||t,updated:t,archived:o.archived,status:o.status,module:o.module,desc:cut(o.data.req,160),ver:o.data.ver||0,empty:isEmpty(o.data),",
    "LIB.items.push({id:key,rid:o.rid,name:o.name,auto:false,created:o.created||t,updated:t,archived:o.archived,status:o.status,module:o.module,desc:cut(o.data.req,160),ver:o.data.ver||0,empty:noBody(o.data),")

rep("status:isEmpty(clean)||x.status==='draft'?'draft':'saved'","status:noBody(clean)||x.status==='draft'?'draft':'saved'")
rep("if(isEmpty(d0)){it.status='draft';it.empty=true;e++}","if(noBody(d0)){it.status='draft';it.empty=true;e++}")
rep("archived:false,status:isEmpty(S)?'draft':'saved',module:String(S.prefix||''),","archived:false,status:noBody(S)?'draft':'saved',module:String(S.module||S.prefix||''),")

open(P,'w').write(s)
print('patched OK',len(s))
