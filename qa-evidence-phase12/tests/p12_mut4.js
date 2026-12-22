// Mutation check for RS-36: RS-36's steps on the build without p12_fix4 (mut_nofix4.html) and on the fixed build (cap.html). Not part of the P12 suite; saves nothing.
// Phase 12 tests: auto-save indicator (AS-*) and Import JSON backup / restore (RS-*).
// Runs in harness.html (no app code). The app is loaded in iframes of cap.html (app + error capture), quota2.html
// (app + a hook: window.__qfail(key) makes chosen storage writes fail with a quota error) or nostore.html. No AI is used.
(async()=>{P.res=[];P.stage='P12-mutation-fix4';
const wait=ms=>new Promise(r=>setTimeout(r,ms));
const keys=()=>Object.keys(localStorage).filter(k=>k.startsWith('tcg')).sort();
const raw=()=>Object.fromEntries(keys().map(k=>[k,localStorage.getItem(k)]));
const restore=s=>{keys().forEach(k=>localStorage.removeItem(k));Object.entries(s).forEach(([k,v])=>localStorage.setItem(k,v))};
const sortK=v=>Array.isArray(v)?v.map(sortK):v&&typeof v==='object'?Object.fromEntries(Object.keys(v).sort().map(k=>[k,sortK(v[k])])):v;
const same=(a,b)=>{if(a===b)return true;try{return JSON.stringify(sortK(typeof a==='string'?JSON.parse(a):a))===JSON.stringify(sortK(typeof b==='string'?JSON.parse(b):b))}catch(e){return false}};
const diffKeys=(a,b)=>[...new Set([...Object.keys(a),...Object.keys(b)])].filter(k=>!same(a[k],b[k]));
let fr=null;const D=()=>fr.contentDocument,W=()=>fr.contentWindow,$=s=>D().querySelector(s),$$=s=>[...D().querySelectorAll(s)];
const load=async(page='cap.html',hash='')=>{if(fr)fr.remove();fr=document.createElement('iframe');fr.style.cssText='width:1280px;height:900px';fr.src='/'+page+'?'+Date.now()+hash;document.body.appendChild(fr);await new Promise(r=>fr.onload=r);for(let i=0;i<80&&!$('#ws-id')?.textContent;i++)await wait(25);await wait(400);try{W().navigator.clipboard.writeText=async t=>{W().__clip=t}}catch(e){}return fr};
const close=async()=>{if(fr){fr.remove();fr=null}await wait(60)};
const fire=(el,t)=>el.dispatchEvent(new (W().Event)(t,{bubbles:true}));
const tab=async v=>{$(`.tabs [data-v="${v}"]`).click();await wait(150)};
const dlg=()=>$('#cfm')&&!$('#cfm').hidden?{t:$('#cfm-t').textContent,d:$('#cfm-d').textContent,b:$$('#cfm-acts button').map(b=>b.textContent)}:null;
const shut=async()=>{if(dlg()){$('#cfm-no').click();await wait(80)}};
const errs=()=>W().__errs?W().__errs.slice():[];
const asv=()=>({t:$('#asv').textContent,k:$('#asv').dataset.k||''});
const openLib=async()=>{if($('#libp').hidden)$('#ws-lib').click();await wait(150)};
const closeLib=async()=>{$('#lib-close')?.click();await wait(60)};
const imp=async txt=>{await openLib();$('#lib-import').click();await wait(80);const t=$('#imp-text');t.value=txt;fire(t,'input');$('#imp-go').click();await wait(500);$('#imp-go').click();await wait(1300);const m=$('#lib-status').textContent;if(!$('#impm').hidden)$('#imp-no').click();await wait(60);await closeLib();return m};
const backup=async()=>{W().__clip='';$('#rp-json').click();await wait(400);let t=W().__clip;if(!t&&!$('#modal').hidden){t=$('#mtext').value;$('#mclose').click()}return t||''};
const rsCheck=async txt=>{await tab('rep');$('#rp-imp').click();await wait(80);const t=$('#rs-text');t.value=txt;fire(t,'input');$('#rs-go').click();await wait(250);return{st:$('#rs-status').textContent,k:$('#rs-status').dataset.k||'',prev:$('#rs-prev').innerText,btn:$('#rs-go').textContent,open:!$('#rsm').hidden}};
const press=sel=>{const b=$(sel).getBoundingClientRect(),el=D().elementFromPoint(b.x+b.width/2,b.y+b.height/2),hit=!!el&&!!el.closest(sel);if(hit)el.click();return hit};
const rsConfirm=async(yes=true)=>{$('#rs-go').click();await wait(150);const d=dlg();if(d){d.hit=press(yes?'#cfm-yes':'#cfm-no')}await wait(900);return d};
const runRec=async(recId)=>{await tab('exec');$('#ex-new').click();await wait(150);const pr=$('#pk-rec');pr.value=recId;fire(pr,'change');await wait(100);$('#pk-all').click();$('#run-go').click();await wait(300);const tr=$$('#ex-body tr[data-xk]')[0];tr.querySelector('[data-xa=rec]').click();await wait(100);const sb=$('#exr-st input[value="Pass"]');sb.checked=true;fire(sb,'change');const te=$('#exr-tester');te.value='QA Tester';fire(te,'input');$('#exr-go').click();await wait(200)};
const B1=await (await fetch('/aud-b1.json')).text(),J1=JSON.parse(B1),nc1=J1.items.reduce((a,x)=>a+x.data.cases.length,0);

// ---------- workspace A: the sample requirement, one run, one result ----------
keys().forEach(k=>localStorage.removeItem(k));
await load();await shut();const LA0=JSON.parse(localStorage.getItem('tcg.lib.v1'));await runRec(LA0.active);await close();
const A=raw(),LA=JSON.parse(A['tcg.lib.v1']),XA=JSON.parse(A['tcg.runs.v1']);
await P.t('P12-00','Setup','Workspace A','Clean origin; the sample requirement; a run with all its cases; one Pass result','1 requirement, 1 run, 1 result',()=>({ok:LA.items.length===1&&XA.runs.length===1&&XA.ex.length===1,act:`requirements ${LA.items.length} (${LA.items.map(x=>x.rid).join(',')}), cases ${LA.items[0].cases}, runs ${XA.runs.length}, results ${XA.ex.length}; backup B1 (audit backup): ${J1.items.length} requirements, ${nc1} cases, ${J1.runs.runs.length} runs, ${J1.runs.ex.length} results`}));

const gapRun=async page=>{const j=JSON.parse(B1);j.items=j.items.filter(x=>x.id!=='RQ-010');j.runs.ex[0].rid='RQ-030';restore(A);await load(page);await rsCheck(JSON.stringify(j));await rsConfirm(true);const st=$('#rp-status').textContent,nx=JSON.parse(localStorage.getItem('tcg.lib.v1')).next;$('#ws-new').click();await wait(150);await shut();const set=(sel,v)=>{const el=$(sel);if(!el)return;el.value=v;fire(el,'input');fire(el,'change')};set('#req','A requirement added after the restore.');set('#prefix','GAP');set('#mod','Gap check');set('#rtitle','Added after restore');await wait(100);$('#ws-save').click();await wait(400);await shut();const id=$('#ws-id').textContent,ids=JSON.parse(localStorage.getItem('tcg.lib.v1')).items.map(x=>x.rid),e=errs();await close();return{st,nx,id,ids,e}};
const mut=await gapRun('mut_nofix4.html'),fix=await gapRun('cap.html');restore(A);return {mutation_nofix4:{id:mut.id,next:mut.nx,errs:mut.e},fixed:{id:fix.id,next:fix.nx,errs:fix.e}}})()