(async()=>{P.res=[];P.stage='B2-ids';
const S0=T.cur(),c=S0.cases.find(x=>x.id==='LOGIN-RESET-01');
await P.t('P9-ID-09','Test Case IDs','Renamed ID survives a page reload','Reload after renaming TC-LOGIN-001 to LOGIN-RESET-01','ID, key and requirement links unchanged after reload',()=>({ok:!!c&&c.reqs.length>0,act:`${c?.id} key=${c?.key?.slice(0,8)} reqs=${c?.reqs}`}));
// a run that contains the renamed case: add RQ-002 cases to a new run and record a result, then rename again
await P.run('Web');const X=T.runs(),run=X.runs.at(-1);
await P.record('LOGIN-RESET-01','Pass');
const r2=await P.renId('LOGIN-RESET-01','LOGIN-RESET-02');T.tab('exec');await T.wait(80);
const row=T.$$('#ex-body tr[data-xk]').find(r=>r.querySelector('td.id').firstChild.textContent==='LOGIN-RESET-02'),ex=T.runs().ex.at(-1);
await P.t('P9-ID-10','Test Case IDs','Rename an ID that already has execution results','LOGIN-RESET-01 with result in '+run.id+' → LOGIN-RESET-02','Run row shows LOGIN-RESET-02 with its result; the stored result keeps the ID it was run under (LOGIN-RESET-01)',()=>({ok:!r2.err&&!!row&&/Pass/.test(row.textContent)&&ex.cid==='LOGIN-RESET-01',act:`row=${row?.textContent.replace(/\s+/g,' ').slice(0,80)}; stored cid=${ex.cid}`}));
// requirement ID rename (library) must not break links, runs, findings, reports
const nf=T.cur().review.findings.length,links=JSON.stringify(T.cur().cases.map(c=>c.reqs));
T.openLib();await T.wait(40);T.la('RQ-002','ren');await T.wait(60);const ri=T.$('#lib-body .ren-id');ri.value='RESET-REQ';T.fire(ri,'input');T.$('#lib-body [data-la=ren-ok]').click();await T.wait(100);T.closeLib();
T.tab('exec');await T.wait(80);const rows=T.$$('#ex-body tr[data-xk]').filter(r=>/RESET-REQ/.test(r.querySelector('td.id').textContent));
T.tab('rtm');await T.wait(60);const chain=await T.cap(()=>T.$('#rtm-chain').click());
T.$('#rp-scope').value='all';T.tab('rep');T.fire(T.$('#rp-scope'),'change');await T.wait(100);const rep=T.$('#rp-body').textContent;
await P.t('P9-ID-11','Requirement IDs','Change a library Requirement ID','RQ-002 → RESET-REQ (has cases, findings, a test run and results)','Case links and AI findings unchanged; Execution rows, RTM export and Reports show RESET-REQ',()=>({ok:T.ws().id==='RESET-REQ'&&JSON.stringify(T.cur().cases.map(c=>c.reqs))===links&&T.cur().review.findings.length===nf&&rows.length>=3&&/^[^\t]*\tRESET-REQ\t/m.test(chain)&&/RESET-REQ/.test(rep),act:`ws=${T.ws().id}; links same; findings ${T.cur().review.findings.length}/${nf}; exec rows with RESET-REQ: ${rows.length}; chain Requirement ID column (2nd since Phase 10): ${chain.split('\n')[1]?.split('\t')[1]}; report mentions RESET-REQ: ${/RESET-REQ/.test(rep)}`}));
// duplicate the requirement with its cases
const before=P.snap(),srcIds=T.cur().cases.map(c=>c.id),srcKeys=T.cur().cases.map(c=>c.key);
T.openLib();await T.wait(40);T.la('RESET-REQ','dup');await T.pick('Copy it with its 3 cases');await T.wait(120);const ls=T.$('#lib-status').textContent;T.closeLib();
const cp=P.recs().find(r=>r.it.name.endsWith('(copy)')&&r.it.rid!=='RQ-003'),cids=cp.d.cases.map(c=>c.id);
await P.t('P9-ID-12','Test Case IDs','Duplicate a requirement with its cases','RESET-REQ (LOGIN-RESET-02, TC-LOGIN-002, TC-LOGIN-003) → Duplicate with cases','Copy gets new workspace-unique case IDs and keys; original IDs, keys and run results unchanged; history lists the new IDs',()=>{const orig=P.recs().find(r=>r.it.rid==='RESET-REQ').d;return{ok:P.uniq(P.allIds())&&!cids.some(x=>srcIds.includes(x))&&!cp.d.cases.some(c=>srcKeys.includes(c.key))&&orig.cases.map(c=>c.id).join()===srcIds.join()&&before['tcg.runs.v1']===localStorage.getItem('tcg.runs.v1')&&(cp.d.chg[0].ids||[]).length===3,act:`${cp.it.rid}: ${cids.join(', ')}; status: ${ls}`}});
return await P.save()})()
