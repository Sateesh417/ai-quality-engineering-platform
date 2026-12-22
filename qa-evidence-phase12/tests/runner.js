// Loads the QA helpers, then runs the given stage scripts in order in this page (dismissing an open confirm dialog first).
window.__r=null;window.__RUN=async files=>{for(const f of ['/qa.js','/p9b.js'])(0,eval)(await (await fetch(f+'?'+Date.now())).text());const out=[];for(const f of files){if(document.querySelector('#cfm')&&!document.querySelector('#cfm').hidden)document.querySelector('#cfm-no').click();out.push(await (0,eval)(await (await fetch(f+'?'+Date.now())).text()))}return out};
window.__GO=files=>{window.__r=null;window.__RUN(files).then(r=>window.__r=r,e=>window.__r='ERR '+(e&&e.message||e))};
window.__SUM=()=>window.__r===null?'running':typeof window.__r==='string'?window.__r:JSON.stringify(window.__r.map(x=>x&&x.stage?{stage:x.stage,n:x.n,pass:x.pass,fail:x.fail}:x));
