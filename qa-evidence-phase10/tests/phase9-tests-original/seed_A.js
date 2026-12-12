(async()=>{const o={url:location.pathname,ws:T.ws().id};
await P.newReq('Users can reset a forgotten password.\n- The reset link is sent to the registered email.\n- The reset link expires after 30 minutes.\n- An unknown email shows an error message.','LOGIN',['Web']);
o.gen=await P.gen(3);o.ws2=T.ws().id;o.ids2=T.cur().cases.map(c=>c.id);
o.rv=await P.review([{severity:'Major',case_id:o.ids2[0],requirement_id:'REQ-001',category:'Expected result',issue:'Expected result is vague.',reason:'No message text.',suggestion:'State the message.'},{severity:'Minor',case_id:o.ids2[1],requirement_id:'REQ-002',category:'Steps',issue:'Missing step.',reason:'r',suggestion:'s'}]);
T.openLib();await T.wait(50);T.la(o.ws2,'dup');await T.pick('Copy it with its 3 cases');await T.wait(100);T.closeLib();
o.lib=T.lib().items.map(x=>x.rid+':'+x.cases);
o.run=await P.run('Web');
o.rec1=await P.record(o.ids2[0],'Pass',{});
o.rec2=await P.record(o.ids2[0],'Fail',{actual:'Error text missing',defect:'BUG-77'});
o.allIds=P.allIds();o.runs=T.runs().runs.map(r=>r.id+':'+r.items.length);o.ex=T.runs().ex.map(e=>e.cid+':'+e.status);
sessionStorage.setItem('p9pre',JSON.stringify(P.snap()));
return o})()