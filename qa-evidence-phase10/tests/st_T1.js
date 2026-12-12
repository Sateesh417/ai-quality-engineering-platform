// Tab 2 changes the title of a case that tab 1 also has open.
(async()=>{const t=JSON.parse(sessionStorage.getItem('t0')||localStorage.getItem('__t0x')||'null');T.tab('cases');await T.wait(50);T.field(t.id,'title','Changed in tab 2');await T.wait(200);return{ws:T.ws().id,stored:JSON.parse(localStorage.getItem('tcg.rec.'+t.rk)).cases.find(c=>c.key===t.key).title}})()
