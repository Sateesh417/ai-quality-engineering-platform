(async()=>{P.res=[];P.stage='X-extra';
await P.newReq('- Alpha: show the alpha banner.\n- Beta: show the beta banner.','XTR',['Web']);
await P.gen(2,{gen:()=>[{title:'Alpha banner is shown',type:'Positive',priority:'High',steps:['Open'],expected:'Alpha banner',req:['REQ-001']},{title:'Beta banner is shown',type:'Positive',priority:'High',steps:['Open'],expected:'Beta banner',req:['REQ-002']}]});
const ids=T.cur().cases.map(c=>c.id);T.tab('cases');T.openCase(ids[1]);document.querySelector(`#body tr.det[data-id="${ids[1]}"] [data-rq="REQ-001"]`).click();await T.wait(80);
T.setReq('- Gamma: show the gamma banner.\n'+T.$('#req').value);await T.wait(150);const c=P.caseOf(ids[1]);
await P.t('P9-RTM-23','RTM','Mapping reasons move with renumbered lines','Manual link '+ids[1]+' → REQ-001 (Alpha), then a new first line is inserted','Link now REQ-002 (Alpha) with reason "Linked by hand on the test case"; nothing left under the old ID',()=>({ok:c.reqs.join()==='REQ-002,REQ-003'&&c.mr?.['REQ-002']?.why==='Linked by hand on the test case'&&!c.mr?.['REQ-001'],act:`reqs ${c.reqs}; mr ${JSON.stringify(c.mr)}`}));
const bk={items:[{key:'kx',id:'OBJ-1',name:'obj steps',data:{req:'- x',cases:[{id:'OBJ-TC-1',key:'c1',title:'t',type:'Positive',priority:'High',steps:[{action:'Click',target:'Save'},'Plain step'],reqs:[]}]}}]};
T.openLib();await T.wait(40);T.$('#lib-import').click();await T.wait(40);const ta=T.$('#imp-text');ta.value=JSON.stringify(bk);T.fire(ta,'input');T.$('#imp-go').click();await T.wait(120);T.$('#imp-go').click();await T.wait(200);T.closeLib();const it=P.L().items.at(-1),d=JSON.parse(localStorage.getItem('tcg.rec.'+it.id));
await P.t('P9-SEC-09','Security','Imported steps that are objects stay readable','Step {"action":"Click","target":"Save"}','Stored as JSON text, not "[object Object]"',()=>({ok:d.cases[0].steps[0]==='{"action":"Click","target":"Save"}'&&d.cases[0].steps[1]==='Plain step',act:JSON.stringify(d.cases[0].steps)}));
return await P.save()})()
