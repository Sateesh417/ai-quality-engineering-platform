# Exact commands executed for the orphan-note fix (14 Dec 2026)

> **Redacted on 14 Dec 2026, before commit (approved).** Claude session identifiers were replaced with placeholders. Every command is otherwise unchanged.
> - `<session-log>`: this Claude session's log file. `<session-log-file>`: the same file, by name. `<session-log-dir>`: that session's folder. `<session-logs-folder>`: the folder that holds the session logs.
> - `<scratch>`: the session's temporary scratch folder (`/private/tmp/claude-501/s/<session-id>/scratchpad`), outside the repository.
> - The unredacted original is kept outside the repository. SHA-256 `6fa7aa8e…27eb`, the hash recorded for this file in `rc01-orphan-note-low-fixes/checksums/`.

Extracted from this session's own log, in the order they ran, from your approval to the moment this file was written.
- **bash**: run in the terminal on this Mac.
- **browser JS**: run inside the page of the built-in browser tab (Chromium).
- **browser navigate / viewport / screenshot**: browser actions.

Test runs are the browser JS commands that call `__GO([...])` (or `aud*.js`); the scripts they ran are named in each heading. Unchanged existing scripts were reused as they are. The only new test script is `rc02.js`.

## 1. 10:31:07 IST · bash · Record checksums of evidence, test scripts and project files, and keep a copy of the current build

```bash
cd <scratch> && mkdir -p qa/on-fix && P=/Users/admin/sateesh/test-case-generator && (cd $P && find qa-evidence-* -type f -print0 | sort -z | xargs -0 shasum -a 256) > qa/on-fix/before-evidence.sha && (find site -maxdepth 1 -type f \( -name "*.js" \) -print0 | sort -z | xargs -0 shasum -a 256; find qa -maxdepth 1 -type f -name "*.py" -print0 | sort -z | xargs -0 shasum -a 256) > qa/on-fix/before-tests.sha && (cd $P && shasum -a 256 index.html QA-*.md) > qa/on-fix/before-project.sha && wc -l qa/on-fix/*.sha && cat qa/on-fix/before-project.sha && cp $P/index.html qa/on-fix/index-before-orphan-note.html && cp site/cap.html site/cap_pre_on.html && ls -la site/cap_pre_on.html qa/on-fix/index-before-orphan-note.html
```

## 2. 10:31:23 IST · bash · Apply the orphan-note fix, check syntax, and show the change

```bash
cat > <scratch>/qa/on_fix.py <<'PYEOF'
# Orphan-case note in Reports, "This requirement" scope (approved UI-only fix, 14 Dec 2026).
# repData(): the single-requirement coverage section gets a warning text `w`, only when the analysis has orphan cases
#            (A.unlinked, already computed by analyze()). Columns, rows, titles and the existing note `n` are unchanged.
# renderRep(): draws `w` under the section note with the existing .cwarn style, escaped with esc().
# repDsv() (Copy for Excel / CSV) writes titles, columns and rows only, so exports do not change.
p = '/Users/admin/sateesh/test-case-generator/index.html'
s = open(p, encoding='utf-8').read()
a = "One row per requirement line.`,cols:['Req ID','Requirement','Cases',"
b = ("One row per requirement line.`,w:(()=>{const u=units[0],o=u.a.unlinked,k=o.length,n=u.d.cases.length;"
     "return k?`${k} of ${n} case${n===1?'':'s'} in scope ${k===1?'is':'are'} not linked to any requirement line "
     "(orphan case${k===1?'':'s'}): ${o.slice(0,10).map(c=>c.id).join(', ')}${k>10?` and ${k-10} more`:''}. "
     "${k===1?'It is':'They are'} counted in Test case distribution and Execution summary, but not in this table. "
     "Review and link ${k===1?'it':'them'} in Traceability → Orphan cases.`:''})(),cols:['Req ID','Requirement','Cases',")
assert s.count(a) == 1, s.count(a)
s = s.replace(a, b)
a = "${s.n?`<p class=\"hint\">${esc(s.n)}</p>`:''}${s.rows.length?"
b = "${s.n?`<p class=\"hint\">${esc(s.n)}</p>`:''}${s.w?`<p class=\"cwarn\" role=\"note\">${esc(s.w)}</p>`:''}${s.rows.length?"
assert s.count(a) == 1, s.count(a)
s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)
print('orphan note applied')
PYEOF
python3 <scratch>/qa/on_fix.py && cd /Users/admin/sateesh/test-case-generator && node -e "const s=require('fs').readFileSync('index.html','utf8');for(const x of s.matchAll(/<script>([\s\S]*?)<\/script>/g))new Function(x[1]);console.log('syntax ok')" && shasum -a 256 index.html && wc -c < index.html && diff <(sed 's/;/;\n/g' <scratch>/qa/on-fix/index-before-orphan-note.html) <(sed 's/;/;\n/g' index.html) | cut -c1-600
```

## 3. 10:31:29 IST · bash · Sync test pages to the new build and find case ID validation

```bash
cd <scratch> && sed -n 1,40p qa/p11_sync.py | head -40 && python3 qa/p11_sync.py && cmp site/index.html /Users/admin/sateesh/test-case-generator/index.html && echo site-index-synced && python3 - <<'EOF'
s=open('/Users/admin/sateesh/test-case-generator/index.html').read()
import re
i=s.find("data-cid");j=s.find("cidOk") 
for m in re.finditer(r"const cidOk=|function cidOk\(|cidErr=|const vCid=|function vCid\(",s):
    print(s[m.start():m.start()+400]);print()
EOF
```

## 4. 10:31:32 IST · bash · Find the rule for allowed case ID characters

```bash
cd /Users/admin/sateesh/test-case-generator && python3 - <<'EOF'
import re
s=open('index.html').read()
for m in re.finditer(r"\[data-cid\]|data-cid'|dataset\.cid|'cid-err'|cid-err",s):
    print('L%d'%(s.count('\n',0,m.start())+1),repr(s[m.start()-150:m.start()+350]));print()
    break
for m in re.finditer(r"Use letters, numbers|letters, digits|A-Z0-9",s):
    print('L%d'%(s.count('\n',0,m.start())+1),repr(s[m.start()-250:m.start()+150]));print()
EOF
```

## 5. 10:32:48 IST · bash · Tidy the new test, archive the previous results folder, check ports

```bash
cd <scratch> && python3 - <<'EOF'
p='site/rc02.js';s=open(p).read()
a="const same=a.t===b.t&&a.c===b.c,clean=!/orphan case/i.test(b.t+b.c)||/Orphan cases/.test(b.t);"
assert s.count(a)==1;s=s.replace(a,"const same=a.t===b.t&&a.c===b.c;")
open(p,'w').write(s);print('ok')
EOF
node --check site/rc02.js && echo syntax-ok && grep -c "await P.t(" site/rc02.js && mv qa/results-p12 qa/results-p12-run4-pre01-rc01 && mkdir qa/results-p12 && ls qa | grep results && lsof -nP -iTCP:8796 -iTCP:8797 -sTCP:LISTEN | head -2; echo ports-checked
```

## 6. 10:32:51 IST · bash · Start the test server on ports 8796 and 8797

```bash
python3 <scratch>/qa/serve_p12.py
```

## 7. 10:32:55 IST · browser navigate

```text
http://127.0.0.1:8797/harness.html
```

## 8. 10:33:00 IST · browser JS (tab seed) · **test run: rc02.js**

```js
if(location.host!=='127.0.0.1:8797')throw new Error(location.href);localStorage.clear();sessionStorage.clear();const h=await (await fetch('/index.html?'+Date.now())).text();const fixed=h.includes('Review and link ${k===1?');window.__RC02={page:'cap.html',stage:'RC02-orphan-note'};(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/rc02.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));JSON.stringify({fixed,sum:__r===null?'running':__SUM(),res:(window.P&&P.res||[]).map(x=>x.id+' '+x.st+' :: '+x.act.slice(0,700))},null,1)
```

## 9. 10:33:44 IST · bash · Fix the draft case-ID lookup in the new test and keep the first run's result

```bash
cd <scratch> && cp site/rc02.js qa/on-fix/rc02_before_draft_fix.js && python3 - <<'EOF'
p='site/rc02.js';s=open(p).read()
a="await wait(250);return rec().cases.at(-1).id};"
b="await wait(250);return $('tr.det input[data-cid]').value};"
assert s.count(a)==1;s=s.replace(a,b);open(p,'w').write(s);print('ok')
EOF
node --check site/rc02.js && echo syntax-ok && mkdir -p qa/on-fix/rc02-first-run && cp qa/results-p12/R-RC02-orphan-note.json qa/on-fix/rc02-first-run/ && ls qa/on-fix/rc02-first-run
```

## 10. 10:33:47 IST · browser JS (tab seed) · **test run: rc02.js**

```js
localStorage.clear();sessionStorage.clear();window.__RC02={page:'cap.html',stage:'RC02-orphan-note'};__GO(['/rc02.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));JSON.stringify({sum:__r===null?'running':__SUM(),on10:(P.res.find(x=>x.id==='ON-10')||{}).act})
```

## 11. 10:34:26 IST · browser JS (tab seed) · **test run: pre01.js**

```js
localStorage.clear();sessionStorage.clear();window.__PRE01={page:'cap.html',nostore:'nostore.html',stage:'PRE01-hash-startup'};__GO(['/pre01.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));__r===null?'running':__SUM()
```

## 12. 10:34:49 IST · browser JS (tab seed) · **test run: p12.js**

```js
localStorage.clear();sessionStorage.clear();__GO(['/p12.js']);await new Promise(r=>setTimeout(r,42000));'n='+(window.P&&P.res.length)+' done='+(__r!==null)
```

## 13. 10:35:32 IST · browser JS (tab seed)

```js
for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));__r===null?'running':__SUM()
```

## 14. 10:36:05 IST · browser JS (tab seed) · **test run: p11.js**

```js
localStorage.clear();sessionStorage.clear();__GO(['/p11.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));__r===null?'running':__SUM()
```

## 15. 10:36:38 IST · browser JS (tab seed) · **test run: rc01.js**

```js
localStorage.clear();sessionStorage.clear();__GO(['/rc01.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));__r===null?'running':__SUM()
```

## 16. 10:36:59 IST · browser navigate

```text
http://127.0.0.1:8796/harness.html
```

## 17. 10:37:01 IST · browser JS (tab seed)

```js
if(location.host!=='127.0.0.1:8796')throw new Error(location.href);localStorage.clear();sessionStorage.clear();setTimeout(()=>{location.href='/pre_p9.html'},50);Object.keys(localStorage).length
```

## 18. 10:37:04 IST · browser JS (tab seed) · **test run: seed_A.js**

```js
await new Promise(r=>setTimeout(r,1500));if(location.pathname!=='/pre_p9.html')throw new Error(location.href);const k=Object.keys(localStorage);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/seed_A.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>{location.href='/?v=x-a'},50);JSON.stringify(k)+' '+s.slice(0,100)
```

## 19. 10:37:11 IST · browser JS (tab seed) · **test run: st_A.js, st_B.js**

```js
await new Promise(r=>setTimeout(r,1500));if(!location.search.includes('x-a'))throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_A.js','/st_B.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>{location.href='/?v=x-b2'},50);s
```

## 20. 10:37:19 IST · browser JS (tab seed) · **test run: st_B2.js, st_C.js, st_D.js**

```js
await new Promise(r=>setTimeout(r,1500));if(!location.search.includes('x-b2'))throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_B2.js','/st_C.js','/st_D.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>{location.href='/?v=x-e'},50);s
```

## 21. 10:37:30 IST · browser JS (tab seed) · **test run: st_E.js, st_F.js, st_G.js**

```js
await new Promise(r=>setTimeout(r,1500));if(!location.search.includes('x-e'))throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_E.js','/st_F.js','/st_G.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>{location.href='/?v=x-h'},50);s
```

## 22. 10:37:48 IST · browser JS (tab seed) · **test run: st_H.js, st_I.js, st_S.js, st_X.js**

```js
await new Promise(r=>setTimeout(r,1500));if(!location.search.includes('x-h'))throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_H.js','/st_I.js','/st_S.js','/st_X.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));__SUM()
```

## 23. 10:38:05 IST · browser viewport

```text
{"width": 1024, "height": 768}
```

## 24. 10:38:05 IST · browser navigate

```text
http://127.0.0.1:8796/?v=x-j1
```

## 25. 10:38:05 IST · browser JS (tab seed) · **test run: st_J.js**

```js
await new Promise(r=>setTimeout(r,800));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_J.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));innerWidth+' '+__SUM()
```

## 26. 10:38:05 IST · browser viewport

```text
{"preset": "tablet"}
```

## 27. 10:38:05 IST · browser navigate

```text
http://127.0.0.1:8796/?v=x-j2
```

## 28. 10:38:05 IST · browser JS (tab seed) · **test run: st_J.js**

```js
await new Promise(r=>setTimeout(r,800));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_J.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));innerWidth+' '+__SUM()
```

## 29. 10:38:05 IST · browser viewport

```text
{"preset": "mobile"}
```

## 30. 10:38:05 IST · browser navigate

```text
http://127.0.0.1:8796/?v=x-j3
```

## 31. 10:38:05 IST · browser JS (tab seed) · **test run: st_J.js**

```js
await new Promise(r=>setTimeout(r,800));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_J.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));innerWidth+' '+__SUM()
```

## 32. 10:38:05 IST · browser viewport

```text
{"preset": "desktop"}
```

## 33. 10:38:17 IST · browser navigate

```text
http://127.0.0.1:8796/?v=x-t0
```

## 34. 10:38:20 IST · browser JS (tab seed) · **test run: st_T0.js**

```js
await new Promise(r=>setTimeout(r,800));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_T0.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));localStorage.setItem('__t0x',JSON.stringify(window.__t0));'t0 '+JSON.stringify(window.__t0)
```

## 35. 10:38:23 IST · browser open new tab

```text
http://127.0.0.1:8796/?v=x-tab2
```

## 36. 10:38:26 IST · browser JS (tab tab-1) · **test run: st_T1.js**

```js
(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_T1.js']);for(let i=0;i<30&&__r===null;i++)await new Promise(r=>setTimeout(r,500));location.href+' '+__SUM()
```

## 37. 10:38:29 IST · browser JS (tab seed) · **test run: st_T.js**

```js
__GO(['/st_T.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));location.href+' '+__SUM()
```

## 38. 10:38:31 IST · browser close tab

```text
tab-1
```

## 39. 10:38:33 IST · browser navigate

```text
http://127.0.0.1:8796/?v=x-t3
```

## 40. 10:38:35 IST · browser JS (tab seed) · **test run: st_T2.js**

```js
await new Promise(r=>setTimeout(r,800));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_T2.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();setTimeout(()=>{location.href='/nostore.html?v=x'},50);s
```

## 41. 10:38:40 IST · browser JS (tab seed) · **test run: st_S2n.js**

```js
await new Promise(r=>setTimeout(r,1200));if(!location.pathname.startsWith('/nostore'))throw new Error('on '+location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_S2n.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));location.href+' '+__SUM()
```

## 42. 10:38:45 IST · browser navigate

```text
http://localhost:8796/harness.html
```

## 43. 10:38:47 IST · browser JS (tab seed)

```js
if(location.host!=='localhost:8796')throw new Error(location.href);localStorage.clear();sessionStorage.clear();setTimeout(()=>{location.href='/pre_p10.html'},50);Object.keys(localStorage).length
```

## 44. 10:38:50 IST · browser JS (tab seed) · **test run: seed10.js**

```js
await new Promise(r=>setTimeout(r,1500));if(location.host!=='localhost:8796'||location.pathname!=='/pre_p10.html')throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());for(const f of ['/qa.js','/p9b.js'])(0,eval)(await (await fetch(f+'?'+Date.now())).text());const n0=P.L().items.length,k=Object.keys(localStorage);if(n0!==1)throw new Error('not clean: '+n0);__GO(['/seed10.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>{location.href='/index.html'},50);'keys before '+JSON.stringify(k)+' | '+s.slice(0,140)
```

## 45. 10:38:59 IST · browser JS (tab seed) · **test run: s10_M.js**

```js
await new Promise(r=>setTimeout(r,1500));if(location.pathname!=='/index.html')throw new Error('on '+location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_M.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>location.reload(),50);location.href+' '+s
```

## 46. 10:39:06 IST · browser JS (tab seed) · **test run: s10_M2.js, s10_N.js**

```js
await new Promise(r=>setTimeout(r,1500));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_M2.js','/s10_N.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>location.reload(),50);location.href+' '+s
```

## 47. 10:39:15 IST · browser JS (tab seed) · **test run: s10_N2.js, s10_A.js**

```js
await new Promise(r=>setTimeout(r,1500));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_N2.js','/s10_A.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>location.reload(),50);location.href+' '+s
```

## 48. 10:39:23 IST · browser JS (tab seed) · **test run: s10_R.js**

```js
await new Promise(r=>setTimeout(r,1500));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_R.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>location.reload(),50);location.href+' '+s
```

## 49. 10:39:31 IST · browser JS (tab seed) · **test run: s10_E.js**

```js
await new Promise(r=>setTimeout(r,1500));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_E.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>location.reload(),50);location.href+' '+s
```

## 50. 10:39:38 IST · browser JS (tab seed) · **test run: s10_B1.js**

```js
await new Promise(r=>setTimeout(r,1500));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_B1.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>location.reload(),50);location.href+' '+s
```

## 51. 10:39:42 IST · browser JS (tab seed) · **test run: s10_B2.js**

```js
await new Promise(r=>setTimeout(r,1500));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_B2.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>location.reload(),50);location.href+' '+s
```

## 52. 10:39:49 IST · browser JS (tab seed) · **test run: s10_B3.js**

```js
await new Promise(r=>setTimeout(r,1500));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_B3.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));location.href+' '+__SUM()
```

## 53. 10:39:53 IST · browser navigate

```text
http://localhost:8796/harness.html
```

## 54. 10:39:57 IST · browser JS (tab seed) · **test run: aud6.js**

```js
await new Promise(r=>setTimeout(r,300));if(location.host!=='localhost:8796'||!location.pathname.endsWith('harness.html'))throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());for(const f of ['/qa.js','/p9b.js','/audh.js'])(0,eval)(await (await fetch(f+'?'+Date.now())).text());window.__r=null;(async()=>{window.__r=[await (0,eval)(await (await fetch('/aud6.js?'+Date.now())).text())]})().catch(e=>window.__r='ERR '+e.message);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));JSON.stringify(__r==null?'running':__r.map(x=>x.stage+' '+x.pass+'/'+x.n+' fails '+x.fail.map(f=>f.split(' ')[0]).join(',')))
```

## 55. 10:40:13 IST · browser navigate

```text
http://127.0.0.1:8797/harness.html
```

## 56. 10:40:16 IST · browser JS (tab seed)

```js
if(location.host!=='127.0.0.1:8797')throw new Error(location.href);localStorage.clear();sessionStorage.clear();setTimeout(()=>{location.href='/index.html?aud1'},50);'cleared'
```

## 57. 10:40:20 IST · browser JS (tab seed) · **test run: aud1.js, aud2.js, aud3.js, aud4.js, aud5.js**

```js
await new Promise(r=>setTimeout(r,1500));if(!location.search.includes('aud1'))throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());for(const f of ['/qa.js','/p9b.js','/audh.js'])(0,eval)(await (await fetch(f+'?'+Date.now())).text());U.watch();window.__r=null;(async()=>{const out=[];for(const f of ['/aud1.js','/aud2.js','/aud3.js','/aud4.js','/aud5.js']){if(!document.querySelector('#cfm').hidden)document.querySelector('#cfm-no').click();out.push(await (0,eval)(await (await fetch(f+'?'+Date.now())).text()))}window.__r=out})().catch(e=>window.__r='ERR '+e.message);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));JSON.stringify(__r==null?'running':__r.map(x=>x.stage+' '+x.pass+'/'+x.n+' fails '+x.fail.map(f=>f.split(' ')[0]).join(',')))
```

## 58. 10:41:05 IST · browser JS (tab seed)

```js
if(location.host!=='127.0.0.1:8797')throw new Error(location.href);localStorage.clear();sessionStorage.clear();setTimeout(()=>{location.href='/index.html?aud7'},50);'cleared'
```

## 59. 10:41:09 IST · browser JS (tab seed) · **test run: aud7.js**

```js
await new Promise(r=>setTimeout(r,1500));if(!location.search.includes('aud7'))throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());for(const f of ['/qa.js','/p9b.js','/audh.js'])(0,eval)(await (await fetch(f+'?'+Date.now())).text());U.watch();window.__r=null;(async()=>{window.__r=[await (0,eval)(await (await fetch('/aud7.js?'+Date.now())).text())]})().catch(e=>window.__r='ERR '+e.message);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));JSON.stringify(__r==null?'running':__r.map(x=>x.stage+' '+x.pass+'/'+x.n+' fails '+x.fail.map(f=>f.split(' ')[0]).join(',')))
```

## 60. 10:41:15 IST · browser navigate

```text
http://127.0.0.1:8797/harness.html
```

## 61. 10:41:18 IST · browser JS (tab seed) · **test run: rc02.js**

```js
if(location.host!=='127.0.0.1:8797')throw new Error(location.href);localStorage.clear();sessionStorage.clear();window.__RC02={page:'cap_pre_on.html',stage:'RC02-on-previous-build'};(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/rc02.js']);for(let i=0;i<42&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));JSON.stringify({sum:__r===null?'running':__SUM(),st:(P.res||[]).map(x=>x.id+':'+x.st)})
```

## 62. 10:41:58 IST · browser JS (tab seed)

```js
if(location.host!=='127.0.0.1:8797')throw new Error(location.href);localStorage.clear();sessionStorage.clear();setTimeout(()=>{location.href='/index.html?on'},50);'cleared'
```

## 63. 10:42:04 IST · browser JS (tab seed)

```js
await new Promise(r=>setTimeout(r,1200));if(!location.search.includes('on'))throw new Error(location.href);const w=ms=>new Promise(r=>setTimeout(r,ms)),$=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],f=(e,t)=>e.dispatchEvent(new Event(t,{bubbles:true})),sv=(e,v)=>{e.value=v;f(e,'input');f(e,'change')};const tab=async v=>{$(`.tabs [data-v="${v}"]`).click();await w(250)};
$('#clear').click();await w(150);$('#cfm-yes').click();await w(300);$('#add').click();await w(250);const d=$('tr.det');sv(d.querySelector('input[data-f=title]'),'Sign in with a valid email and password');sv(d.querySelector('textarea[data-f=steps]'),'Open the sign-in page\nEnter a registered email and its password\nClick Sign in');sv(d.querySelector('textarea[data-f=expected]'),'The dashboard opens and shows the user name.');await w(400);
await tab('exec');$('#ex-new').click();await w(200);sv($('#run-name'),'Smoke run');$('#pk-all').click();await w(80);$('#run-go').click();await w(300);$$('#ex-body tr[data-xk]')[0].querySelector('[data-xa=rec]').click();await w(150);const b=$('#exr-st input[value="Pass"]');b.checked=true;f(b,'change');sv($('#exr-tester'),'QA Tester');const t=new Date();sv($('#exr-date'),`${t.getFullYear()}-${String(t.getMonth()+1).padStart(2,'0')}-${String(t.getDate()).padStart(2,'0')}`);$('#exr-go').click();await w(300);await tab('rep');await w(3500);$('#rp-body section.cs').scrollIntoView({block:'start'});window.scrollBy(0,-120);document.body.style.zoom='0.7';$('#rp-body p.cwarn')?.textContent
```

## 64. 10:42:13 IST · browser screenshot

```text
screenshot
```

## 65. 10:42:17 IST · browser JS (tab seed)

```js
document.querySelector('#rp-body p.cwarn').scrollIntoView({block:'center'});const r=document.querySelector('#rp-body p.cwarn').getBoundingClientRect();JSON.stringify({top:r.top,h:r.height,color:getComputedStyle(document.querySelector('#rp-body p.cwarn')).color})
```

## 66. 10:42:18 IST · browser screenshot

```text
screenshot
```

## 67. 10:42:24 IST · browser JS (tab seed)

```js
const w=ms=>new Promise(r=>setTimeout(r,ms)),$=s=>document.querySelector(s);$('.tabs [data-v="cases"]').click();await w(250);if(!$('tr.det'))$('#body tr.r .tt').click();await w(250);$('tr.det .rpick [data-rq="REQ-001"]').click();await w(400);$('.tabs [data-v="rep"]').click();await w(400);document.querySelector('#rp-body section.cs').scrollIntoView({block:'center'});JSON.stringify({notes:document.querySelectorAll('#rp-body p.cwarn').length,first:[...document.querySelectorAll('#rp-body section.cs')][0].querySelector('tbody tr').innerText.replace(/\s+/g,' ').slice(0,80)})
```

## 68. 10:42:26 IST · browser screenshot

```text
screenshot
```

## 69. 10:42:31 IST · browser JS (tab seed)

```js
document.body.style.zoom='';'reset'
```

## 70. 10:42:31 IST · stop background task

```text
blri59w6w
```

## 71. 10:42:38 IST · bash · Tally the results per suite from the result files

```bash
cd <scratch>/qa/results-p12 && ls | wc -l && python3 - <<'EOF'
import json,glob,collections,os,time
groups=collections.OrderedDict([('PRE-01',[]),('P12',[]),('P11',[]),('RC-01',[]),('RC-02 new',[]),('Phase 9 chain',[]),('Phase 10',[]),('Audit',[]),('Extra: RC-02 on previous build',[])])
kinds=collections.Counter()
for f in sorted(glob.glob('*.json')):
    if f.startswith('AUD-6-backup'): continue
    j=json.load(open(f));n=len(j);ps=sum(x['st']=='Pass' for x in j);fl=[x['id'] for x in j if x['st']!='Pass']
    g=('Extra: RC-02 on previous build' if 'previous-build' in f else 'RC-02 new' if 'RC02' in f else 'RC-01' if 'RC01' in f else 'PRE-01' if 'PRE01' in f else 'P12' if 'P12' in f else 'P11' if 'P11' in f else 'Audit' if 'AUD' in f else 'Phase 10' if f.startswith('P10-') else 'Phase 9 chain')
    groups[g].append((f,ps,n,fl,time.strftime('%H:%M:%S',time.localtime(os.path.getmtime(f)))))
    if g in('Phase 9 chain','Phase 10'):
        for x in j: kinds[x.get('kind')]+=1
tp=tn=0
for g,fs in groups.items():
    ps=sum(x[1] for x in fs);n=sum(x[2] for x in fs);fl=[i for x in fs for i in x[3]]
    print(f'{g:34s} {ps}/{n} files {len(fs)} fails {fl} times {min([x[4] for x in fs]) if fs else ""}-{max([x[4] for x in fs]) if fs else ""}')
    if not g.startswith('Extra'): tp+=ps;tn+=n
print('TOTAL (complete suite on new build):',tp,'/',tn,'failed',tn-tp);print('regression kinds',kinds)
EOF
```

## 72. 10:42:50 IST · bash · Compare checksums of evidence, test scripts and project files before and after

```bash
cd <scratch> && P=/Users/admin/sateesh/test-case-generator && (cd $P && find qa-evidence-* -type f -print0 | sort -z | xargs -0 shasum -a 256) > qa/on-fix/after-evidence.sha && (find site -maxdepth 1 -type f -name "*.js" -print0 | sort -z | xargs -0 shasum -a 256; find qa -maxdepth 1 -type f -name "*.py" -print0 | sort -z | xargs -0 shasum -a 256) > qa/on-fix/after-tests.sha && (cd $P && shasum -a 256 index.html QA-*.md) > qa/on-fix/after-project.sha && python3 - <<'EOF'
import os
os.chdir('<scratch>/qa/on-fix')
def rd(f):return dict((l[66:].rstrip('\n'),l[:64]) for l in open(f) if l.strip())
for name in ['evidence','tests','project']:
    b,a=rd(f'before-{name}.sha'),rd(f'after-{name}.sha')
    changed=[k for k in b if k in a and a[k]!=b[k]];removed=[k for k in b if k not in a];added=[k for k in a if k not in b]
    print(f'{name}: before {len(b)} files, after {len(a)}; changed {changed}; removed {removed}; added {added}')
EOF
```

## 73. 10:43:01 IST · bash · Create the new evidence folder with results, tests, screenshots, checksums and diffs

```bash
cd /Users/admin/sateesh/test-case-generator && S=<scratch> && E=qa-evidence-phase12/rc01-orphan-note-fix && test ! -e $E && mkdir -p $E/results $E/results-rc02-first-run $E/tests $E/screenshots $E/checksums && cp $S/qa/results-p12/*.json $E/results/ && cp $S/qa/on-fix/rc02-first-run/*.json $E/results-rc02-first-run/ && cp $S/site/rc02.js $S/qa/on_fix.py $E/tests/ && cp $S/qa/on-fix/rc02_before_draft_fix.js $E/tests/rc02_first_run_before_draft_fix.js && cp $S/qa/on-fix/*.sha $E/checksums/ && T=<session-log-dir>/tool-results && cp $T/mcp-Claude_Browser-blob-1797225138316-xwxz5z.jpg $E/screenshots/1-orphan-note-shown-1-orphan.jpg && cp $T/mcp-Claude_Browser-blob-1797225146973-n2e0sc.jpg $E/screenshots/2-no-note-after-linking-0-orphans.jpg && diff -u --label index.html.before --label index.html.after $S/qa/on-fix/index-before-orphan-note.html index.html > $E/index-orphan-note.diff.txt; diff -u --label rc02.js.first-run --label rc02.js $S/qa/on-fix/rc02_before_draft_fix.js $S/site/rc02.js > $E/rc02-test-fix.diff.txt; wc -l $E/*.diff.txt && grep -c "^[-+][^-+]" $E/index-orphan-note.diff.txt && ls -R $E | head -80 | wc -l && shasum -a 256 $S/qa/on-fix/index-before-orphan-note.html index.html
```

## 74. 10:43:09 IST · bash · Show exactly which characters were inserted into index.html

```bash
python3 - <<'EOF'
import difflib
a=open('<scratch>/qa/on-fix/index-before-orphan-note.html',encoding='utf-8').read()
b=open('index.html',encoding='utf-8').read()
sm=difflib.SequenceMatcher(None,a,b,autojunk=False)
ops=[o for o in sm.get_opcodes() if o[0]!='equal']
print('non-equal ops:',len(ops))
out=[]
for t,i1,i2,j1,j2 in ops:
    ln=a.count('\n',0,i1)+1
    fn=a.rfind('\nfunction ',0,i1);fname=a[fn+10:a.find('(',fn)]
    out.append(f'{t} at line {ln} (in {fname}()): removed {i2-i1} chars, inserted {j2-j1} chars\nINSERTED: {b[j1:j2]}\n')
print('\n'.join(out))
open('qa-evidence-phase12/rc01-orphan-note-fix/index-orphan-note.inserted-text.txt','w',encoding='utf-8').write('Character-level comparison of index.html before (SHA-256 5125ff60…ec78) and after (3347277f…8519).\nOnly insertions; nothing removed or changed elsewhere.\n\n'+'\n'.join(out))
print(len(a),len(b),len(b)-len(a))
EOF
cat qa-evidence-phase12/rc01-orphan-note-fix/index-orphan-note.diff.txt | cut -c1-250
```

## 75. 10:45:11 IST · stop background task

```text
bhogrqmi7
```

## 76. 10:45:17 IST · bash · Show the exact text inserted on each changed line

```bash
python3 - <<'EOF'
import difflib
A=open('<scratch>/qa/on-fix/index-before-orphan-note.html',encoding='utf-8').read().split('\n')
B=open('index.html',encoding='utf-8').read().split('\n')
sm=difflib.SequenceMatcher(None,A,B,autojunk=False)
out=[];ok=True
for t,i1,i2,j1,j2 in sm.get_opcodes():
    if t=='equal':continue
    if t!='replace' or i2-i1!=1 or j2-j1!=1: ok=False;out.append(f'UNEXPECTED {t} {i1}-{i2} {j1}-{j2}');continue
    a,b=A[i1],B[j1];p=0
    while p<min(len(a),len(b)) and a[p]==b[p]:p+=1
    s=0
    while s<min(len(a),len(b))-p and a[-1-s]==b[-1-s]:s+=1
    ins=b[p:len(b)-s];rem=a[p:len(a)-s]
    fn=a[a.find('function ')+9:a.find('(')] if a.startswith('function ') else '?'
    out.append(f'Line {i1+1} (function {fn}): removed {len(rem)} chars {rem!r}; inserted {len(ins)} chars:\n{ins}\n')
print('only one-line replacements:',ok);print('\n'.join(out))
open('qa-evidence-phase12/rc01-orphan-note-fix/index-orphan-note.inserted-text.txt','w',encoding='utf-8').write('index.html before (SHA-256 5125ff60…ec78, 321,387 bytes) → after (3347277f…8519, 321,909 bytes).\nEach changed line, with the exact text inserted. Nothing was removed.\n\n'+'\n'.join(out))
EOF
```

## 77. 10:45:33 IST · bash · Label the inserted-text file and extract the exact commands from the session log

```bash
python3 - <<'EOF'
p='qa-evidence-phase12/rc01-orphan-note-fix/index-orphan-note.inserted-text.txt'
s=open(p,encoding='utf-8').read()
s=s.replace("Line 1474 (function ?)","Line 1474 (repData(): the \"This requirement\" coverage line, else secs.push({t:'Requirement coverage',…}))")
s=s.replace("Line 1488 (function renderRep): removed 0 chars ''; inserted 56 chars:","Line 1488 (renderRep()): removed 0 chars ''; inserted 56 chars. The diff tool aligned it a few characters later; it is the same as inserting ${s.w?`<p class=\"cwarn\" role=\"note\">${esc(s.w)}</p>`:''} right after the section note:")
open(p,'w',encoding='utf-8').write(s);print(s[:600])
EOF
python3 - <<'EOF'
import json
f='<session-log>'
L=open(f).read().splitlines()
start=None
for n,l in enumerate(L):
    if 'Yes, implement the orphan-case clarification' in l: start=n
print('approval message line',start,'of',len(L))
cmds=[]
for l in L[start:]:
    try:d=json.loads(l)
    except:continue
    c=d.get('message',{}).get('content')
    if not isinstance(c,list):continue
    for x in c:
        if x.get('type')!='tool_use':continue
        nm=x['name'];i=x.get('input',{})
        if nm=='Bash':cmds.append(('bash',i.get('command'),i.get('description','')))
        elif nm.endswith('javascript_tool'):cmds.append(('browser JS (tab '+i.get('tabId','')+')',i.get('text'),''))
        elif nm.endswith('__navigate'):cmds.append(('browser navigate',i.get('url'),''))
        elif nm.endswith('preview_start'):cmds.append(('browser open tab',i.get('url'),''))
        elif nm.endswith('tabs_close'):cmds.append(('browser close tab',i.get('tabId'),''))
        elif nm.endswith('browser_batch'):
            for a in i.get('actions',[]):
                ai=a.get('input',{})
                if a['name']=='resize_window':cmds.append(('browser viewport',json.dumps({k:v for k,v in ai.items() if k!='tabId'}),''))
                elif a['name']=='navigate':cmds.append(('browser navigate',ai.get('url'),''))
                elif a['name']=='javascript_tool':cmds.append(('browser JS (tab '+ai.get('tabId','')+')',ai.get('text'),''))
        elif nm=='TaskStop':cmds.append(('stop background task',i.get('task_id'),''))
        elif nm.endswith('computer'):cmds.append(('browser screenshot',i.get('action'),''))
print(len(cmds))
json.dump(cmds,open('<scratch>/qa/on-fix/cmds.json','w'))
EOF
```

## 78. 10:45:38 IST · bash · Check whether the session log has this turn's tool calls yet

```bash
cd <session-logs-folder> && ls -lt *.jsonl | head -3 && python3 - <<'EOF'
import json
f='<session-log-file>'
L=open(f).read().splitlines()
for l in L[-8:]:
    try:d=json.loads(l)
    except:print('bad');continue
    print(d.get('type'),d.get('timestamp'),str(d.get('message',{}).get('content'))[:120])
EOF
```

## 79. 10:45:55 IST · bash · Extract every command run since your approval, in order

```bash
python3 - <<'EOF'
import json
f='<session-log>'
L=open(f).read().splitlines()
start=next(n for n,l in enumerate(L) if 'Yes, implement the orphan-case clarification' in l and '"type": "user"' in l.replace('"type":"user"','"type": "user"'))
print('first approval line',start,'of',len(L))
cmds=[]
for l in L[start:]:
    try:d=json.loads(l)
    except:continue
    if d.get('type')!='assistant':continue
    c=d.get('message',{}).get('content')
    if not isinstance(c,list):continue
    for x in c:
        if x.get('type')!='tool_use':continue
        nm=x['name'];i=x.get('input',{});ts=d.get('timestamp','')
        if nm=='Bash':cmds.append((ts,'bash',i.get('command'),i.get('description','')))
        elif nm.endswith('javascript_tool'):cmds.append((ts,'browser JS (tab '+i.get('tabId','')+')',i.get('text'),''))
        elif nm.endswith('__navigate'):cmds.append((ts,'browser navigate',i.get('url'),''))
        elif nm.endswith('preview_start'):cmds.append((ts,'browser open new tab',i.get('url'),''))
        elif nm.endswith('tabs_close'):cmds.append((ts,'browser close tab',i.get('tabId'),''))
        elif nm.endswith('browser_batch'):
            for a in i.get('actions',[]):
                ai=a.get('input',{})
                if a['name']=='resize_window':cmds.append((ts,'browser viewport',json.dumps({k:v for k,v in ai.items() if k!='tabId'}),''))
                elif a['name']=='navigate':cmds.append((ts,'browser navigate',ai.get('url'),''))
                elif a['name']=='javascript_tool':cmds.append((ts,'browser JS (tab '+ai.get('tabId','')+')',ai.get('text'),''))
        elif nm=='TaskStop':cmds.append((ts,'stop background task',i.get('task_id'),''))
        elif nm.endswith('__computer'):cmds.append((ts,'browser screenshot',i.get('action'),''))
print(len(cmds));print([c[1] for c in cmds][:8])
json.dump(cmds,open('<scratch>/qa/on-fix/cmds.json','w'))
EOF
```
