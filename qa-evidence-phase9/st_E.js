(async()=>{P.res=[];P.stage='E-lifecycle';
const allF=()=>P.recs().flatMap(r=>[...(r.d?.review?.findings||[]),...(r.d?.aiHist||[]).flatMap(h=>h?.r?.findings||[])]).map(f=>f.fid);
const pre=JSON.parse(sessionStorage.getItem('p9fids')||'[]');
await P.t('P9-AIR-11','AI review','Finding IDs stay the same after a reload','All finding IDs before and after reload','Identical list',()=>({ok:pre.length>0&&JSON.stringify(allF())===JSON.stringify(pre),act:`${pre.length} IDs before, ${allF().length} after, identical=${JSON.stringify(allF())===JSON.stringify(pre)}`}));
const nItems=()=>P.L().items.length;
// new requirement never creates a saved record
const n0=nItems();T.$('#ws-new').click();await T.wait(80);T.$('#ws-new').click();await T.wait(80);
await P.t('P9-LC-01','Requirement lifecycle','New Requirement twice does not create records','Click New requirement twice','Library count unchanged; a temporary draft only; no storage key until text is typed',()=>({ok:nItems()===n0&&T.ws().id!==''&&!localStorage.getItem('tcg.scratch.v1'),act:`items ${n0} → ${nItems()}; header ${T.ws().id} ${T.ws().st}; ${T.status()}`}));
T.$('#ws-save').click();await T.wait(60);
await P.t('P9-LC-02','Requirement lifecycle','Saving an empty draft is refused','Save with an empty requirement box','Message; no record',()=>({ok:nItems()===n0,act:T.status()}));
// switching between two requirements keeps both intact
await P.newReq('Switch test A: the user can export orders to CSV.\n- Export includes all visible columns.','SWA',['Web']);T.$('#ws-save').click();await T.wait(80);const ridA=T.ws().id;
await P.newReq('Switch test B: the user can print an invoice.\n- Print shows the invoice number.','SWB',['Web']);T.$('#ws-save').click();await T.wait(80);const ridB=T.ws().id;
await P.open(ridA);T.setReq(T.$('#req').value+'\n- Export file name contains the date.');await T.wait(80);await P.open(ridB);T.setReq(T.$('#req').value+'\n- Print uses A4 paper.');await T.wait(80);await P.open(ridA);
const recA=P.recs().find(r=>r.it.rid===ridA).d.req,recB=P.recs().find(r=>r.it.rid===ridB).d.req;
await P.t('P9-LC-03','Requirement lifecycle','Switching requirements never overwrites another one','Edit '+ridA+', open '+ridB+', edit it, open '+ridA+' again','Each requirement keeps only its own edits',()=>({ok:/file name contains the date/.test(recA)&&!/A4/.test(recA)&&/A4 paper/.test(recB)&&!/file name/.test(recB)&&T.$('#req').value===recA,act:`${ridA}: ${recA.split('\n').length} lines, has its edit=${/date/.test(recA)}; ${ridB}: has its edit=${/A4/.test(recB)}, has A's edit=${/file name/.test(recB)}`}));
// generation in progress blocks switching
T.mock({delay:400});P.custom(3);T.$('#gen').click();await T.wait(150);T.openLib();await T.wait(40);T.la(ridB,'open');await T.wait(120);const during=T.ws().id,ls=T.$('#lib-status').textContent;T.closeLib();T.$('#stop').click();await T.until(()=>T.$('#stop').hidden,5000);await T.wait(100);
await P.t('P9-LC-04','Requirement lifecycle','Cannot switch while Claude is writing','Open '+ridB+' from the library while generation runs (mocked, slow)','Stays on '+ridA+' with a message',()=>({ok:during===ridA&&/Wait|Claude/i.test(ls+T.toast()),act:`header ${during}; message "${ls||T.toast()}"`}),'Mocked AI');
// build data for archive/delete: a requirement with cases, a run with results
await P.open(ridA);await P.gen(3);const idsA=T.cur().cases.map(c=>c.id),keysA=T.cur().cases.map(c=>c.key);await P.run('Web');const run=T.runs().runs.at(-1);await P.record(idsA[0],'Fail',{actual:'CSV is empty',defect:'BUG-501'});await P.record(idsA[1],'Pass');
const exBefore=JSON.stringify(T.runs().ex);
T.openLib();await T.wait(40);T.la(ridA,'arch');await T.wait(80);const ca=T.cfm();
await P.t('P9-LC-05','Requirement lifecycle','Archive asks first and explains the impact','Archive '+ridA+' (3 cases, 2 results in '+run.id+')','Dialog names the case count, recorded results and AI review history, says nothing is deleted, and offers Move cases first…',()=>({ok:!!ca&&/3 test cases/.test(ca.d)&&/2 recorded results/.test(ca.d)&&/Nothing is deleted/.test(ca.d)&&ca.b.includes('Move cases first…'),act:ca?`${ca.t} — ${ca.d} [${ca.b.join(' | ')}]`:'no dialog'}));
await T.pick('Cancel');
await P.t('P9-LC-06','Requirement lifecycle','Cancel keeps the requirement','Cancel in P9-LC-05','Not archived',()=>({ok:!T.item(ridA).archived,act:`archived=${T.item(ridA).archived}`}));
// archive with move of one case
T.la(ridA,'arch');await T.pick('Move cases first…');await T.wait(80);const mv={shown:!T.$('#mvm').hidden,d:T.$('#mv-d').textContent,opts:T.$$('#mv-to option').map(o=>o.textContent),n:T.$$('#mv-list input').length};
T.$('#mv-none').click();await T.wait(30);const dis=T.$('#mv-go').disabled;const cb=T.$$('#mv-list input');cb[0].click();await T.wait(30);
T.$('#mv-to').value=T.item(ridB).id;T.$('#mv-go').click();await T.wait(200);
const B=P.recs().find(r=>r.it.rid===ridB).d,Ad=P.recs().find(r=>r.it.rid===ridA).d,mc=B.cases.find(c=>c.key===keysA[0]);
await P.t('P9-LC-07','Requirement lifecycle','Move one case to another requirement, then archive','Archive '+ridA+' → Move cases first… → choose only '+idsA[0]+' → move to '+ridB,'Modal lists target requirements and the 3 cases; Move is disabled with none selected; the case moves with the same ID and key, without old links, marked Needs review; '+ridA+' is archived with 2 cases',()=>({ok:mv.shown&&mv.n===3&&dis&&!!mc&&mc.id===idsA[0]&&mc.reqs.length===0&&!!mc.rv&&Ad.cases.length===2&&T.item(ridA).archived,act:`modal n=${mv.n}, targets=${mv.opts.length}, disabled when none=${dis}; moved=${mc?.id} reqs=${JSON.stringify(mc?.reqs)} rv=${!!mc?.rv}; ${ridA} cases=${Ad.cases.length}, archived=${T.item(ridA).archived}; ${T.$('#lib-status').textContent}`}));
T.closeLib();T.tab('exec');T.$('#ex-run').value=run.key;T.fire(T.$('#ex-run'),'change');await T.wait(100);const row=T.$$('#ex-body tr[data-xk]').find(r=>r.querySelector('td.id').firstChild.textContent===idsA[0]);
await P.t('P9-LC-08','Requirement lifecycle','Execution history follows a moved case','After P9-LC-07, open '+run.id,'Row for '+idsA[0]+' shows '+ridB+', latest Fail with BUG-501, and "Moved from '+ridA+'"; stored results unchanged',()=>({ok:!!row&&row.textContent.includes(ridB)&&/Fail/.test(row.textContent)&&/BUG-501/.test(row.textContent)&&row.textContent.includes('Moved from '+ridA)&&JSON.stringify(T.runs().ex)===exBefore,act:row?row.textContent.replace(/\s+/g,' ').slice(0,200):'no row'}));
await P.t('P9-LC-09','Requirement lifecycle','History records both sides of the move','History of '+ridA+' and '+ridB,'"moveout" in '+ridA+', "movein" in '+ridB+' with the case ID',()=>({ok:Ad.chg[0].kind==='moveout'&&Ad.chg[0].ids[0]===idsA[0]&&B.chg[0].kind==='movein'&&B.chg[0].from===ridA,act:JSON.stringify([Ad.chg[0],B.chg[0]]).slice(0,300)}));
// restore, then delete with move of all remaining cases
T.openLib();T.$('#lib-st').value='all';T.fire(T.$('#lib-st'),'change');await T.wait(60);T.la(ridA,'unarch');await T.wait(80);
await P.t('P9-LC-10','Requirement lifecycle','Restore an archived requirement','Restore '+ridA,'Back in the library with its 2 cases',()=>({ok:!T.item(ridA).archived&&T.item(ridA).cases===2,act:`archived=${T.item(ridA).archived}, cases=${T.item(ridA).cases}`}));
T.la(ridA,'del');await T.wait(80);const cd=T.cfm();
await P.t('P9-LC-11','Requirement lifecycle','Delete explains the impact on cases, runs, reports and AI history','Delete '+ridA,'Dialog names test cases, versions, AI review data, run items and results kept, and that it leaves Traceability and reports; offers Move cases first…, Archive instead, Delete permanently',()=>({ok:!!cd&&/2 test cases/.test(cd.d)&&/saved version/.test(cd.d)&&/AI review data/.test(cd.d)&&/recorded result/.test(cd.d)&&/library-wide report/.test(cd.d)&&cd.b.join('|')==='Cancel|Move cases first…|Archive instead|Delete permanently',act:cd?`${cd.d} [${cd.b.join(' | ')}]`:'no dialog'}));
await T.pick('Move cases first…');await T.wait(80);T.$('#mv-to').value=T.item(ridB).id;T.$('#mv-go').click();await T.wait(200);const fin=T.cfm();
await T.pick('Delete permanently');await T.wait(150);
const B2=P.recs().find(r=>r.it.rid===ridB).d;
await P.t('P9-LC-12','Requirement lifecycle','Move all cases, then delete','Delete '+ridA+' → Move cases first… → all 2 cases to '+ridB+' → confirm Delete','A final confirmation names the move; '+ridA+' is deleted; all 3 of its former cases live in '+ridB+' with their IDs; stored results unchanged',()=>({ok:!!fin&&/Delete .* now\?/.test(fin.t)&&!T.item(ridA)&&keysA.every(k=>B2.cases.some(c=>c.key===k))&&idsA.every(i=>B2.cases.some(c=>c.id===i))&&JSON.stringify(T.runs().ex)===exBefore,act:`final dialog: ${fin?.t} ${fin?.d.slice(0,120)}; ${ridA} exists=${!!T.item(ridA)}; ${ridB} cases: ${B2.cases.map(c=>c.id).join(', ')}`}));
T.closeLib();T.tab('exec');T.$('#ex-run').value=run.key;T.fire(T.$('#ex-run'),'change');await T.wait(100);const rows2=T.$$('#ex-body tr[data-xk]').filter(r=>idsA.includes(r.querySelector('td.id').firstChild.textContent));
await P.t('P9-LC-13','Requirement lifecycle','Execution still resolves cases after their requirement is deleted','Open '+run.id+' after P9-LC-12','All 3 cases resolve to '+ridB+' (not "No longer in its requirement")',()=>({ok:rows2.length===3&&rows2.every(r=>r.textContent.includes(ridB)&&!/No longer in its requirement/.test(r.textContent)),act:rows2.map(r=>r.textContent.replace(/\s+/g,' ').slice(0,70)).join(' | ')}));
// delete one case that has run results
await P.open(ridB);T.tab('cases');await T.wait(40);T.act(idsA[0],'del');await T.wait(80);const dc=T.cfm();await T.pick('Cancel');const still=!!P.caseOf(idsA[0]);
await P.t('P9-LC-14','Requirement lifecycle','Deleting a case with run results asks first','Delete '+idsA[0]+' (in '+run.id+' with 1 result)','Dialog explains runs keep the results; Cancel keeps the case',()=>({ok:!!dc&&/recorded result/.test(dc.d)&&still,act:dc?dc.d:'no dialog'}));
T.$('#clear').click();await T.wait(80);const cl=T.cfm();await T.pick('Cancel');
await P.t('P9-LC-15','Requirement lifecycle','Clear all cases asks first','Clear all in '+ridB,'Dialog with the count and impact; Cancel keeps all cases',()=>({ok:!!cl&&/Delete all \d+ test case/.test(cl.t)&&T.cur().cases.length===B2.cases.length,act:cl?`${cl.t} ${cl.d}`:'no dialog'}));
// move one case from the case detail
const others=P.L().items.filter(x=>!x.archived&&x.status==='saved'&&x.rid!==ridB);T.act(idsA[1],'mv');await T.wait(80);const one=T.$$('#mv-list input:checked').length;T.$('#mv-to').value=others[0].id;T.$('#mv-go').click();await T.wait(150);
await P.t('P9-LC-16','Requirement lifecycle','Move a single case from its detail panel','Move '+idsA[1]+' to '+others[0].rid,'Only that case is preselected and moved; it keeps its ID',()=>({ok:one===1&&!P.caseOf(idsA[1])&&P.recs().find(r=>r.it.id===others[0].id).d.cases.some(c=>c.id===idsA[1]),act:`preselected ${one}; status: ${T.status()}`}));
T.act(idsA[2],'mv');await T.wait(60);document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));await T.wait(60);
await P.t('P9-LC-17','Accessibility','Move dialog closes with Escape','Escape in the move dialog','Dialog closes, nothing moved',()=>({ok:T.$('#mvm').hidden&&!!P.caseOf(idsA[2]),act:`hidden=${T.$('#mvm').hidden}`}));
return await P.save()})()
