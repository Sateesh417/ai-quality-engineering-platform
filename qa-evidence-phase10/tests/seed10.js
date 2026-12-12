// Phase 10 migration seed. Runs in the PHASE 9 build (pre_p10.html). Claude is MOCKED here.
(async()=>{const o={url:location.pathname,ws:T.ws().id};
// R2: appointment requirement, module APPT, 4 cases, AI review with Phase 9 style findings
await P.newReq('A registered patient can book an appointment.\n- The patient selects a specialization and a doctor.\n- Only free time slots can be chosen.\n- The patient must enter a reason of up to 200 characters.','APPT',['Web']);
o.gen2=await P.gen(4);o.r2=T.ws().id;const ids=T.cur().cases.map(c=>c.id);o.ids2=ids;
o.rv=await P.review([
 {severity:'Major',case_id:ids[0],requirement_id:'REQ-001',category:'Unsupported',issue:'Tests SMS reminders, which the requirement does not mention.',reason:'No line states reminders.',suggestion:'Remove the case.'},
 {severity:'Major',case_id:'',requirement_id:'REQ-003',category:'Missing scenario',issue:'No case checks a booked slot is refused.',reason:'REQ-003 says only free slots.',suggestion:'Add a negative case.'},
 {severity:'Minor',case_id:ids[1],requirement_id:'REQ-002',category:'Traceability',issue:'Linked to REQ-001 but verifies REQ-002.',reason:'Steps select a doctor.',suggestion:'Link it to REQ-002.',link_to:['REQ-002']},
 {severity:'Minor',case_id:ids[2],requirement_id:'REQ-004',category:'Expected result',issue:'Expected result is vague.',reason:'No message given.',suggestion:'State the exact message.'}]);
await T.wait(100);T.tab('ai');await T.wait(60);
const bt=(n,a)=>T.$(`#ai-list [data-fa="${a}"][data-n="${n}"]`);
bt(4,'res')?.click();await T.wait(80);bt(3,'ign')?.click();await T.wait(80);
o.fst=T.cur().review.findings.map(f=>f.fid+':'+f.status);
// R3: no module prefix at all
await P.newReq('Users can download an invoice as PDF.\n- The PDF shows the invoice number.','',['Web']);o.gen3=await P.gen(2);o.r3=T.ws().id;
// R4: duplicate of R2 with its cases, then archive it
T.openLib();await T.wait(50);T.la(o.r2,'dup');await T.pick('Copy it with its 4 cases');await T.wait(120);
const L=P.L();o.r4=L.items.at(-1).rid;
T.la(o.r4,'arch');await T.pick('Archive');await T.wait(120);T.closeLib();
// rename R3 in the library (old build: Name)
T.openLib();await T.wait(40);T.la(o.r3,'ren');await T.wait(60);{const n=T.$('#lib-body .ren');n.value='Invoice PDF download (custom name)';T.$('#lib-body [data-la=ren-ok]').click();await T.wait(80)}T.closeLib();
// test run on Web with results, a failure and a retest
await P.open(o.r2);o.run=await P.run('Web');
o.rec1=await P.record(ids[0],'Pass',{});
o.rec2=await P.record(ids[1],'Fail',{actual:'The doctor list stays empty',defect:'BUG-310'});
o.rec3=await P.record(ids[1],'Pass',{retest:true,actual:'Doctor list loads'});
// open every record once in the Phase 9 build, so its own clean-up on open is part of the baseline
for(const rid of [o.r3,o.r4,'RQ-001',o.r2]){T.openLib();await T.wait(30);{const st=T.$('#lib-st');if(st.value!=='all'){st.value='all';T.fire(st,'change');await T.wait(30)}}if(T.$('#ws-id').textContent!==rid){T.la(rid,'open');await T.until(()=>T.$('#ws-id').textContent===rid,3000);await T.wait(80)}}T.closeLib();
o.lib=P.L().items.map(x=>`${x.rid}|${x.name}|${x.module}|${x.status}|${x.archived}`);
o.runs=T.runs().runs.map(r=>r.id+':'+r.items.length);o.ex=T.runs().ex.map(e=>e.cid+':'+e.status);
sessionStorage.setItem('p10pre',JSON.stringify(P.snap()));
return o})()
