# Phase 12 part 2: "Import JSON backup" in Reports restores (replaces) the workspace from a backup made by Export JSON backup.
# Validate -> preview -> explicit confirmation -> keep a backup of the current workspace in this browser -> replace;
# if any write fails, the workspace is put back exactly. Undo restore brings back the kept backup.
p = '/Users/admin/sateesh/test-case-generator/index.html'
s = open(p).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:100])
    s = s.replace(a, b)

# CSS
rep(".asv{font-size:13px;color:var(--mute)}", ".asv{font-size:13px;color:var(--mute)}\n.rsu{margin:8px 0 0;font-size:14px;color:var(--mute)}")
# Reports toolbar button, next to Export JSON backup
rep('<button id="rp-json" class="btn ghost sm" type="button">Export JSON backup</button>',
    '<button id="rp-json" class="btn ghost sm" type="button">Export JSON backup</button><button id="rp-imp" class="btn ghost sm" type="button">Import JSON backup</button>')
# Notice for the kept backup (Undo restore)
rep('<p id="rp-status" class="status" role="status"></p>',
    '<p id="rp-status" class="status" role="status"></p>\n<div id="rp-undo" class="badn rsu" hidden><span id="rp-undo-t"></span><button id="rp-undo-go" class="btn ghost sm" type="button">Undo restore</button><button id="rp-undo-del" class="btn ghost sm" type="button">Delete this backup</button></div>')
# Restore dialog, after the library import dialog
rep('<script>\n{\nconst KEY=',
    '<div id="rsm" class="modal" hidden><div class="mbox" role="dialog" aria-modal="true" aria-labelledby="rs-t"><h2 id="rs-t">Import JSON backup</h2><p class="note">Restore a workspace backup made with Export JSON backup. It replaces everything saved in this workspace: requirements, test cases, test runs and execution results. Before anything is replaced, a backup of your current workspace is kept in this browser, so you can undo the restore. Nothing changes until you confirm.</p><label class="fl" for="rs-file">Backup file</label><input id="rs-file" type="file" accept=".json,application/json"><label class="fl" for="rs-text">Or paste the backup text</label><textarea id="rs-text"></textarea><p id="rs-status" class="status" role="status"></p><div id="rs-prev"></div><div class="da"><button id="rs-no" class="btn ghost" type="button">Close</button><button id="rs-go" class="btn" type="button">Check backup</button></div></div></div>\n'
    '<script>\n{\nconst KEY=')
# Reports render shows the kept-backup notice
rep("function renderRep(){if(!LIB)return;const{secs,scope}=repData();", "function renderRep(){if(!LIB)return;paintUndo();const{secs,scope}=repData();")
# Escape closes the restore dialog
rep("else if(!$('#impm').hidden)closeImp();", "else if(!$('#impm').hidden)closeImp();else if(!$('#rsm').hidden)closeRs();")

XT = "This workspace was changed in another tab or window. To avoid overwriting those changes, nothing more is saved here. Reload the page to continue with the latest data."
code = r"""
/* Restore a workspace backup (Reports): replaces the workspace only after a kept backup of it and the user's confirmation. */
const RSKEY='tcg.restore.v1',isStr=v=>typeof v==='string',plainO=v=>!!v&&typeof v==='object'&&!Array.isArray(v),isWsKey=k=>k===LKEY||k===XKEY||k===SCR||k.startsWith('tcg.rec.'),wsKeys=()=>storeKeys().filter(isWsKey);
let rsPlan=null;
function wsCount(){const X=runsGet();return{n:LIB.items.length,c:LIB.items.reduce((a,x)=>a+(x.id===LIB.active?S.cases.length:+x.cases||0),0),r:X.runs.length,e:X.ex.length,dr:!LIB.active&&!isEmpty(S),bad:runsHold}}
function rsCheck(txt){const no=m=>({err:`Nothing restored: ${m} Your workspace was not changed.`});if(String(txt).length>25e6)return no('this file is over 25 MB, larger than this browser can store.');let d0;try{d0=JSON.parse(txt,(k,v)=>k==='__proto__'||k==='constructor'||k==='prototype'?undefined:v)}catch(e){return no('this file is not valid JSON.')}
if(!plainO(d0)||d0.app!=='test-case-generator'||d0.kind!=='qa-workspace')return no('this is not a workspace backup from this tool. A backup made with Export JSON backup has "app": "test-case-generator" and "kind": "qa-workspace".');
if(d0.version!==2)return no(d0.version==null?'this backup has no version number, so it cannot be checked.':`this backup is version ${String(d0.version).slice(0,20)}, and this tool can restore version 2 only.`);
if(!Array.isArray(d0.items))return no('the backup has no "items" list of requirements.');const R=d0.runs;if(!plainO(R)||!Array.isArray(R.runs)||!Array.isArray(R.ex))return no('the backup has no valid "runs" data: it needs "runs" and "ex" lists.');
const optS=v=>v==null||isStr(v),keys=new Set(),rids=new Set();let nc=0,na=0;
for(let i=0;i<d0.items.length;i++){const x=d0.items[i],w=`requirement ${i+1}${plainO(x)&&isStr(x.id)?` (${x.id.slice(0,24)})`:''}`;if(!plainO(x))return no(`entry ${i+1} in "items" is not a requirement.`);
if(!isStr(x.key)||!/^[A-Za-z0-9][A-Za-z0-9._-]{0,59}$/.test(x.key)||keys.has(x.key))return no(`${w} has no valid internal key, or shares it with another requirement.`);keys.add(x.key);
if(!isStr(x.id)||!/^[A-Za-z0-9][A-Za-z0-9._-]{0,23}$/.test(x.id))return no(`${w} has no valid requirement ID.`);if(rids.has(x.id.toUpperCase()))return no(`two requirements in the backup have the ID ${x.id}.`);rids.add(x.id.toUpperCase());
if(![x.name,x.status,x.module,x.created,x.updated].every(optS)||(x.archived!=null&&typeof x.archived!=='boolean'))return no(`${w} has fields of the wrong type.`);
const dd=x.data;if(!plainO(dd)||!Array.isArray(dd.cases)||![dd.req,dd.title,dd.module].every(optS))return no(`the saved data of ${w} is missing or damaged.`);
for(const c of dd.cases)if(!plainO(c)||!(isStr(c.id)||typeof c.id==='number')||!['key','title','pre','data','expected','gherkin','type','priority','platform'].every(f=>optS(c[f]))||(c.steps!=null&&!(Array.isArray(c.steps)&&c.steps.every(isStr)))||(c.reqs!=null&&!(Array.isArray(c.reqs)&&c.reqs.every(isStr))))return no(`a test case of ${w} is damaged.`);
nc+=dd.cases.length;if(x.archived)na++}
const rk=new Set();for(const r of R.runs){if(!plainO(r)||!isStr(r.key)||!r.key||rk.has(r.key)||!isStr(r.id)||!Array.isArray(r.items)||!r.items.every(it=>plainO(it)&&isStr(it.rec)&&isStr(it.ck)))return no(`test run ${plainO(r)&&isStr(r.id)?r.id.slice(0,20)+' ':''}in the backup is damaged.`);rk.add(r.key)}
for(const e of R.ex)if(!plainO(e)||!isStr(e.run)||!isStr(e.rec)||!isStr(e.ck)||!EXS.includes(e.status))return no('an execution result in the backup is damaged.');
return{items:d0.items,runs:R,n:d0.items.length,nc,na,nr:R.runs.length,ne:R.ex.length,at:isStr(d0.exported)&&!isNaN(Date.parse(d0.exported))?d0.exported:''}}
function rsHtml(p){const w=wsCount();return `<div class="sub"><h3>This backup contains</h3><ul class="hlist"><li>${pl(p.n,'requirement')}${p.na?` (${p.na} archived)`:''}</li><li>${pl(p.nc,'test case')}</li><li>${pl(p.nr,'test run')}</li><li>${pl(p.ne,'execution result')}</li></ul><p class="note">${p.at?`Exported ${esc(fmtFull(p.at))}. `:''}Restoring replaces your current workspace: ${pl(w.n,'requirement')}, ${pl(w.c,'test case')}, ${pl(w.r,'test run')} and ${pl(w.e,'execution result')}${w.dr?', and the unsaved draft':''}${w.bad?", and the test-run data that couldn't be read":''}. A backup of it is kept in this browser first${lsGet(RSKEY)!==null?', in place of the backup kept from your previous restore':''}, so you can undo the restore in Reports.</p></div>`}
function rsApply(p){if(!STORE)return{err:'Nothing restored: this browser blocks local storage here, so a restored workspace could not be kept. Your workspace was not changed.'};save();const w=wsCount(),cur=wsKeys(),old={};cur.forEach(k=>{const v=lsGet(k);if(v!==null)old[k]=v});const prev=lsGet(RSKEY);
if(!lsSet(RSKEY,JSON.stringify({at:Date.now(),n:w.n,c:w.c,r:w.r,e:w.e,keys:old})))return{err:"Nothing restored: there isn't room in browser storage to keep a backup of your current workspace first. Export a backup, delete requirements you no longer need, then try again. Your workspace was not changed."};
const t=nowIso(),okD=d=>isStr(d)&&!isNaN(Date.parse(d)),items=p.items.map(x=>{const it=libItemOf(x.key,x.data,t);it.rid=x.id;if(isStr(x.name)&&x.name.trim())it.name=x.name.slice(0,120);if(isStr(x.module))it.module=x.module.trim().slice(0,80);it.status=x.status==='draft'?'draft':'saved';it.archived=!!x.archived;it.created=okD(x.created)?x.created:t;it.updated=okD(x.updated)?x.updated:it.created;return it}),lib={v:2,active:(items.find(x=>!x.archived)||items[0]||{}).id||'',next:1,seq:{},fseq:0,gid:0,items};
let done=true;try{cur.forEach(k=>lsDel(k));for(const x of p.items)if(!lsSet(RKEY(x.key),JSON.stringify(x.data)))throw 0;lib.fseq=fseqMax(p.items.map(x=>x.key));if(!lsSet(XKEY,JSON.stringify({v:1,next:+p.runs.next||1,exn:+p.runs.exn||0,runs:p.runs.runs,ex:p.runs.ex})))throw 0;if(!lsSet(LKEY,JSON.stringify(libFrom(lib))))throw 0}catch(e){done=false}
if(done)return{ok:true};wsKeys().forEach(k=>lsDel(k));const back=Object.entries(old).every(([k,v])=>lsSet(k,v));if(back){if(prev===null)lsDel(RSKEY);else lsSet(RSKEY,prev)}
return{err:back?'Nothing restored: browser storage filled up during the restore, so your workspace was put back exactly as it was.':"The restore failed because browser storage filled up, and your workspace could not be put back fully. Don't close this page: use Undo restore in Reports to bring back the backup kept from before the restore.",fatal:!back}}
function rsAfter(){RUNS=null;runsHold=false;runsErr='';saveErr='';open=null;exRun='';exOpen=null;renId=null;cache.clear();OIDS=null;start({})}
function rsSnap(){try{const sn=JSON.parse(lsGet(RSKEY)||'null');return plainO(sn)&&plainO(sn.keys)&&Object.entries(sn.keys).every(([k,v])=>isWsKey(k)&&isStr(v))?sn:null}catch(e){return null}}
function paintUndo(){const raw=lsGet(RSKEY),sn=raw===null?null:rsSnap();$('#rp-undo').hidden=raw===null;$('#rp-undo-go').hidden=!sn;if(raw!==null)$('#rp-undo-t').textContent=sn?`A backup of your workspace from before the restore on ${fmtFull(sn.at)} is kept in this browser: ${pl(+sn.n||0,'requirement')}, ${pl(+sn.r||0,'test run')} and ${pl(+sn.e||0,'execution result')}. It uses browser storage until you delete it.`:"The backup kept from before the last restore couldn't be read."}
const rsReset=()=>{rsPlan=null;$('#rs-prev').innerHTML='';$('#rs-go').textContent='Check backup'};
const closeRs=()=>{$('#rsm').hidden=true;$('#rp-imp').focus()};
$('#rp-imp').addEventListener('click',()=>{$('#rs-text').value='';$('#rs-file').value='';say('#rs-status','');rsReset();$('#rsm').hidden=false;$('#rs-file').focus()});
$('#rs-no').addEventListener('click',closeRs);$('#rs-text').addEventListener('input',rsReset);
$('#rs-file').addEventListener('change',async e=>{rsReset();const f=e.target.files&&e.target.files[0];if(!f)return;if(f.size>25e6){say('#rs-status','Nothing restored: that file is too large to be a backup from this tool. Your workspace was not changed.','err');return}try{$('#rs-text').value=await f.text();say('#rs-status',`Read ${f.name}. Press Check backup to see what it contains. Nothing changes until you confirm.`)}catch(err){say('#rs-status',"Couldn't read that file. Your workspace was not changed.",'err')}});
$('#rs-go').addEventListener('click',async()=>{if(!rsPlan){const t=$('#rs-text').value.trim();if(!t){say('#rs-status','Choose a backup file or paste its text first.','err');return}const p=rsCheck(t);if(p.err){say('#rs-status',p.err,'err');return}rsPlan=p;$('#rs-prev').innerHTML=rsHtml(p);$('#rs-go').textContent='Restore this backup';say('#rs-status','Check what the backup contains, then press Restore this backup. You are asked to confirm before anything is replaced.');$('#rs-go').focus();return}
if(busy){say('#rs-status','Wait until Claude finishes, then restore.','err');return}if(xTab){say('#rs-status','__XT__','err');return}
const p=rsPlan,w=wsCount(),v=await choose('Replace your workspace with this backup?',`This replaces ${pl(w.n,'requirement')}, ${pl(w.c,'test case')}, ${pl(w.r,'test run')} and ${pl(w.e,'execution result')} with the backup: ${pl(p.n,'requirement')}, ${pl(p.nc,'test case')}, ${pl(p.nr,'test run')} and ${pl(p.ne,'execution result')}. A backup of your current workspace is kept in this browser first, so you can undo this in Reports.`,[['y','Replace workspace','danger']]);
if(v!=='y'){say('#rs-status','Restore cancelled. Your workspace was not changed.');return}
const r=rsApply(p);if(r.err){say('#rs-status',r.err,'err');say('#rp-status',r.err,'err');if(r.fatal)rsAfter();paintUndo();return}
rsReset();$('#rsm').hidden=true;rsAfter();const m=`Restored ${pl(p.n,'requirement')} with ${pl(p.nc,'test case')}, ${pl(p.nr,'test run')} and ${pl(p.ne,'execution result')} from the backup${p.at?` exported ${fmtFull(p.at)}`:''}. Your previous workspace is kept in this browser: use Undo restore below to bring it back.`;say('#rp-status',m,'ok');if(!BAD.length)status(m,'ok');paintUndo();$('#rp-imp').focus()});
$('#rp-undo-go').addEventListener('click',()=>{const sn=rsSnap();if(!sn)return;if(busy){say('#rp-status','Wait until Claude finishes, then undo the restore.','err');return}if(xTab){say('#rp-status','__XT__','err');return}
choose('Undo the restore?',`This puts back your workspace from before the restore on ${fmtFull(sn.at)}: ${pl(+sn.n||0,'requirement')}, ${pl(+sn.c||0,'test case')}, ${pl(+sn.r||0,'test run')} and ${pl(+sn.e||0,'execution result')}. It replaces the current workspace, including changes made since the restore. Export a backup first if you want to keep them.`,[['y','Undo restore','danger']]).then(v=>{if(v!=='y')return;save();const cur=wsKeys(),now={};cur.forEach(k=>{const x=lsGet(k);if(x!==null)now[k]=x});cur.forEach(k=>lsDel(k));
if(!Object.entries(sn.keys).every(([k,x])=>lsSet(k,x))){wsKeys().forEach(k=>lsDel(k));Object.entries(now).forEach(([k,x])=>lsSet(k,x));say('#rp-status',"Couldn't undo the restore: browser storage is full. Nothing was changed.",'err');return}
lsDel(RSKEY);rsAfter();const m='Undo done: your workspace from before the restore is back.';say('#rp-status',m,'ok');if(!BAD.length)status(m,'ok');paintUndo()})});
$('#rp-undo-del').addEventListener('click',()=>confirmBox('Delete the kept backup?',"This permanently deletes the backup of your workspace from before the restore, so the restore can no longer be undone. It can't be undone. Your current workspace is not changed.",'Delete backup',()=>{lsDel(RSKEY);paintUndo();say('#rp-status','Deleted the backup kept from before the restore.','ok')}));
""".replace('__XT__', XT)
rep("$('#lib-export').addEventListener('click',()=>exportBackup('#lib-status'));$('#rp-json').addEventListener('click',()=>exportBackup('#rp-status'));",
    "$('#lib-export').addEventListener('click',()=>exportBackup('#lib-status'));$('#rp-json').addEventListener('click',()=>exportBackup('#rp-status'));" + code)
open(p, 'w').write(s)
print('restore patched')
