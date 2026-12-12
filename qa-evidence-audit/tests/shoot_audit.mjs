// Evidence screenshots for the QA audit bugs. Headless Chrome, separate throwaway profile, page served by the audit server on 127.0.0.1:8793. App code unchanged; setup is done with the test helpers.
import {spawn} from 'node:child_process';
import {writeFileSync, mkdirSync, rmSync} from 'node:fs';
const CHROME='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const BASE='http://127.0.0.1:8793';
const OUT='/Users/admin/sateesh/test-case-generator/qa-evidence-audit/screenshots';
const PROFILE='/private/tmp/claude-501/s/114199758382/scratchpad/chrome-prof-audit';
const PORT=9341;
rmSync(PROFILE,{recursive:true,force:true});mkdirSync(OUT,{recursive:true});
const ch=spawn(CHROME,['--headless=new',`--remote-debugging-port=${PORT}`,`--user-data-dir=${PROFILE}`,'--no-first-run','--no-default-browser-check','--hide-scrollbars','about:blank'],{stdio:'ignore'});
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
let tabs;for(let i=0;i<50;i++){try{tabs=await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();if(tabs.find(t=>t.type==='page'))break}catch(e){}await sleep(200)}
const ws=new WebSocket(tabs.find(t=>t.type==='page').webSocketDebuggerUrl);await new Promise(r=>ws.onopen=r);
let id=0;const wait=new Map();
const cdp=(method,params={})=>new Promise((res,rej)=>{const i=++id;wait.set(i,m=>m.error?rej(new Error(method+': '+m.error.message)):res(m.result));ws.send(JSON.stringify({id:i,method,params}))});
ws.onmessage=e=>{const m=JSON.parse(e.data);if(m.id&&wait.has(m.id)){wait.get(m.id)(m);wait.delete(m.id)}if(m.method==='Page.javascriptDialogOpening')cdp('Page.handleJavaScriptDialog',{accept:true})};
const ev=async expr=>{const r=await cdp('Runtime.evaluate',{expression:`(async()=>{${expr}})()`,awaitPromise:true,returnByValue:true});if(r.exceptionDetails)throw new Error(JSON.stringify(r.exceptionDetails).slice(0,500));return r.result.value};
await cdp('Page.enable');await cdp('Runtime.enable');
await cdp('Emulation.setDeviceMetricsOverride',{width:1280,height:900,deviceScaleFactor:1,mobile:false});
const go=async(clear=true)=>{await cdp('Page.navigate',{url:BASE+'/index.html?shots'});await sleep(900);if(clear){await ev(`localStorage.clear();sessionStorage.clear();return 1`);await cdp('Page.reload');await sleep(1100)}await ev(`for(const f of ['/qa.js','/p9b.js','/audh.js'])(0,eval)(await (await fetch(f)).text());return 1`)};
const reload=async()=>{await cdp('Page.reload');await sleep(1100);await ev(`for(const f of ['/qa.js','/p9b.js','/audh.js'])(0,eval)(await (await fetch(f)).text());return 1`)};
const out=[];
const shot=async(name,info)=>{const {data}=await cdp('Page.captureScreenshot',{format:'png'});const f=`${OUT}/${name}.png`;writeFileSync(f,Buffer.from(data,'base64'));out.push({file:name+'.png',...info})};
const impPage=`window.__imp=async(txt)=>{T.openLib();await T.wait(80);T.$('#lib-import').click();await T.wait(80);const t=T.$('#imp-text');t.value=txt;T.fire(t,'input');T.$('#imp-go').click();await T.wait(400);T.$('#imp-go').click();await T.wait(900);return T.$('#lib-status').textContent};return 1`;
const impB1=`const b=await (await fetch('/aud-b1.json')).text();const m=await __imp(b);if(!T.$('#impm').hidden)T.$('#imp-no').click();await T.wait(100);return m`;
// A: 400-line description, Traceability stops at 311
await go();
let i=await ev(`await U.fresh();U.F('#mod','Long requirement');U.F('#rtitle','400 numbered lines');U.F('#req',Array.from({length:400},(_,i)=>'- Rule '+(i+1)+': the system accepts input value number '+(i+1)+' correctly.').join('\\n'));await T.wait(150);const r=T.$('#req');r.scrollIntoView({block:'center'});r.scrollTop=r.scrollHeight;r.blur();return {chars:r.value.length,lastLine:r.value.split('\\n').at(-1)}`);
await sleep(300);await shot('A1-description-has-400-lines',i);
i=await ev(`T.tab('rtm');await T.wait(250);const rows=T.$$('#rtm-body tr.rr');rows.at(-1).scrollIntoView({block:'center'});return {rtmRows:rows.length,lastRow:rows.at(-1).innerText.replace(/\\s+/g,' ').slice(0,120)}`);
await sleep(300);await shot('A2-traceability-stops-at-line-311',i);
// B: import of 600 requirements adds 500, message does not mention the rest
await go();await ev(impPage);
i=await ev(`const s=await __imp(JSON.stringify({app:'test-case-generator',kind:'qa-workspace',version:2,items:Array.from({length:600},(_,k)=>({id:'CAP-'+k,name:'cap '+k,module:'m',data:{req:'- rule '+k,title:'cap '+k,module:'m',cases:[]}}))}));T.$('#lib-status').scrollIntoView({block:'start'});return {status:s.slice(0,60)+' … '+s.slice(-60),library:T.lib().items.length}`);
await sleep(300);await shot('B1-import-600-adds-500-no-warning',i);
// C: corrupted library index
await go();await ev(impPage);
i=await ev(`const s=await ${'(async()=>{'+impB1+'})()'};await T.wait(200);return {status:s.slice(0,80),libraryRows:T.$$('#lib-body tr.li').length,stored:T.lib().items.length}`);
await sleep(300);await shot('C1-library-before-corruption',i);
await ev(`localStorage.setItem('tcg.lib.v1','{not json');return 1`);await reload();
i=await ev(`T.openLib();await T.wait(200);return {libraryRows:T.$$('#lib-body tr.li').length,status:T.$('#ws-saved')?.textContent,recordsInStorage:Object.keys(localStorage).filter(k=>k.startsWith('tcg.rec.')).length}`);
await sleep(300);await shot('C2-library-after-corrupted-index-1-row',i);
// D: corrupted runs store
await go();await ev(impPage);await ev(impB1);
await ev(`localStorage.setItem('tcg.runs.v1','{bad');return 1`);await reload();
i=await ev(`T.tab('exec');await T.wait(250);return {runOptions:T.$$('#ex-run option').length,warning:/couldn|could not|damaged|corrupt/i.test(T.$('#v-exec').innerText)}`);
await sleep(300);await shot('D1-execution-after-corrupted-runs-no-warning',i);
// E: Reports lose the run of a deleted requirement
await go();await ev(impPage);await ev(impB1);
i=await ev(`T.closeLib();T.tab('rep');await T.wait(200);const sc=T.$('#rp-scope');sc.value='all';T.fire(sc,'change');await T.wait(300);const h=[...T.$$('#v-rep h3,#v-rep h4,#v-rep caption,#v-rep .sec-t')].find(e=>/Execution/i.test(e.textContent));(h||T.$('#v-rep')).scrollIntoView({block:'start'});return {text:T.$('#v-rep').innerText.match(/RUN-\\d+[^\\n]*/g)}`);
await sleep(300);await shot('E1-reports-before-requirement-delete',i);
i=await ev(`const X=JSON.parse(localStorage.getItem('tcg.runs.v1')),L=T.lib(),cnt={};X.runs.forEach(r=>r.items.forEach(it=>{cnt[it.rec]=(cnt[it.rec]||0)+1}));const rec=Object.keys(cnt).sort((a,b)=>cnt[b]-cnt[a])[0],it=L.items.find(x=>x.id===rec);T.la(it.rid,'del');await T.wait(150);const d=T.cfm();const b=T.$$('#cfm-acts button').find(x=>/Delete/i.test(x.textContent));b.click();await T.wait(300);T.closeLib();window.__del={rid:it.rid,dialog:d&&d.d};return window.__del`);
const del=i;
i=await ev(`T.tab('rep');await T.wait(200);const sc=T.$('#rp-scope');sc.value='all';T.fire(sc,'change');await T.wait(300);const h=[...T.$$('#v-rep h3,#v-rep h4,#v-rep caption,#v-rep .sec-t')].find(e=>/Execution/i.test(e.textContent));(h||T.$('#v-rep')).scrollIntoView({block:'start'});return {deleted:__del,text:T.$('#v-rep').innerText.match(/RUN-\\d+[^\\n]*/g)}`);
await sleep(300);await shot('E2-reports-after-requirement-delete',i);
i=await ev(`T.tab('exec');await T.wait(250);return {runOptions:T.$$('#ex-run option').map(o=>o.textContent),rows:T.$$('#ex-body tr[data-xk]').length}`);
await sleep(300);await shot('E3-execution-still-has-the-run',i);
writeFileSync(`${OUT}/screenshots-info.json`,JSON.stringify(out,null,1));
console.log(JSON.stringify(out,null,1));
ws.close();ch.kill();await sleep(300);rmSync(PROFILE,{recursive:true,force:true});
