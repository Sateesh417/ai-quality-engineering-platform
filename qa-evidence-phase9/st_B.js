(async()=>{P.res=[];P.stage='B-ids';
const L0=P.L();
await P.t('P9-ID-01','Test Case IDs','Reload after migration renames nothing again','Workspace from P9-MIG','IDs and history identical after a reload (migration runs once)',async()=>{const ids=P.allIds().join();return{ok:L0.gid===1&&ids===P.allIds().join(),act:`gid=${L0.gid}; ${P.allIds().length} IDs unchanged`}});
// new requirement, same module as existing cases
await P.newReq('Users can update their profile photo.\n- Accept JPG and PNG up to 5 MB.\n- Reject other file types with a message.','LOGIN',['Web']);
await P.gen(4);const rid4=T.ws().id,ids4=T.cur().cases.map(c=>c.id);
await P.t('P9-ID-02','Test Case IDs','Generate cases in a new requirement whose module prefix is already used','RQ-004, module LOGIN, 4 cases (mocked Claude)','New IDs continue after the highest TC-LOGIN number and clash with no other requirement',()=>({ok:ids4.length===4&&P.uniq(P.allIds())&&ids4.every(x=>+x.slice(9)>15),act:`${rid4}: ${ids4.join(', ')}; workspace unique=${P.uniq(P.allIds())}`}),'Mocked AI');
await P.newReq('Payments: pay an invoice by card.\n- Card number must pass the Luhn check.','PAY',['Web']);await P.gen(2);const idsP=T.cur().cases.map(c=>c.id);
await P.t('P9-ID-03','Test Case IDs','New module prefix starts its own sequence','Module PAY, 2 cases (mocked Claude)','TC-PAY-001, TC-PAY-002',()=>({ok:idsP.join()==='TC-PAY-001,TC-PAY-002',act:idsP.join(', ')}),'Mocked AI');
T.act(idsP[0],'dup');await T.wait(80);const idsP2=T.cur().cases.map(c=>c.id);
await P.t('P9-ID-04','Test Case IDs','Duplicate a test case','TC-PAY-001 → Duplicate','Copy gets the next free ID TC-PAY-003 and a new internal key',()=>{const c=T.cur().cases;return{ok:idsP2.includes('TC-PAY-003')&&P.uniq(P.allIds())&&new Set(c.map(x=>x.key)).size===c.length,act:idsP2.join(', ')}});
T.$('#add').click();await T.wait(80);const idsP3=T.cur().cases.map(c=>c.id);
await P.t('P9-ID-05','Test Case IDs','Add a test case by hand','Add case','Gets TC-PAY-004, unique in the workspace',()=>({ok:idsP3.includes('TC-PAY-004')&&P.uniq(P.allIds()),act:idsP3.join(', ')}));
// rename validations in RQ-002 (has findings and a run)
await P.open('RQ-002');
const bad=[['','empty'],['   ','spaces only'],['TC LOGIN 9','contains spaces'],['<b>x</b>','HTML'],['-ABC','starts with a dash'],['X'.repeat(41),'41 characters'],['TC-LOGIN-004','used in RQ-001 or RQ-004'],['tc-login-002','same as another case here, different case'],['TC-PAY-001','used in RQ-005']];
const out=[];for(const[v,w] of bad){const r=await P.renId('TC-LOGIN-001',v);out.push([w,r.err?'rejected':'ACCEPTED',r.inv,r.err.slice(0,70)])}
await P.t('P9-ID-06','Test Case IDs','Invalid and duplicate IDs are rejected on rename','TC-LOGIN-001 renamed to: empty, spaces, "TC LOGIN 9", "<b>x</b>", "-ABC", 41 chars, TC-LOGIN-004 (other requirement), tc-login-002 (same requirement, other letter case), TC-PAY-001','Each rejected with a message and aria-invalid; the ID stays TC-LOGIN-001',()=>({ok:out.every(x=>x[1]==='rejected'&&x[2]==='true')&&!!P.caseOf('TC-LOGIN-001'),act:out.map(x=>x.join(' / ')).join(' | ')}));
const k1=P.caseOf('TC-LOGIN-001').key,fb=(T.cur().review.findings||[]).filter(f=>f.caseId==='TC-LOGIN-001').length;
const r1=await P.renId('TC-LOGIN-001','LOGIN-RESET-01');
const after=T.cur(),cf=after.cases.find(c=>c.key===k1);
await P.t('P9-ID-07','Test Case IDs','Rename a test case ID: links, findings and history follow','TC-LOGIN-001 (RQ-002, 1 AI finding) → LOGIN-RESET-01','Case keeps its key and requirement links; the finding now names LOGIN-RESET-01; history records the change; the AI review is not marked outdated',()=>{const f=after.review.findings.filter(f=>f.caseId==='LOGIN-RESET-01').length,h=(after.chg||[]).find(x=>x.kind==='caseid'&&x.to==='LOGIN-RESET-01');return{ok:!r1.err&&cf&&cf.id==='LOGIN-RESET-01'&&f===fb&&!!h&&!/outdated/i.test(T.$('#ai-state').textContent+T.$('#ai-meta').textContent),act:`err="${r1.err}", key kept=${!!cf}, reqs=${cf?.reqs}, findings moved ${f}/${fb}, history=${!!h}`}});
T.$('#toast button')?.click();await T.wait(80);
await P.t('P9-ID-08','Test Case IDs','Undo a rename','Toast Undo right after P9-ID-07','ID is TC-LOGIN-001 again, finding follows back',()=>{const c=T.cur().cases.find(c=>c.key===k1);return{ok:c?.id==='TC-LOGIN-001'&&T.cur().review.findings.filter(f=>f.caseId==='TC-LOGIN-001').length===fb,act:`now ${c?.id}`}});
await P.renId('TC-LOGIN-001','LOGIN-RESET-01');
location.hash='cases';
return await P.save()})()
