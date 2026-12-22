# Exact commands executed for the orphan-note Low fixes L1–L4 (14 Dec 2026)

> **Redacted on 14 Dec 2026, before commit (approved).** Claude session identifiers were replaced with placeholders. Every command is otherwise unchanged.
> - `<session-log>`: this Claude session's log file. `<session-log-file>`: the same file, by name. `<session-log-dir>`: that session's folder. `<session-logs-folder>`: the folder that holds the session logs.
> - `<scratch>`: the session's temporary scratch folder (`/private/tmp/claude-501/s/<session-id>/scratchpad`), outside the repository.
> - The unredacted original is kept outside the repository. SHA-256 `568cd7f3…`.

Taken from this session's own log, in the order they ran, from your request "Implement all four Low findings" to the moment this file was written.
- **bash**: terminal on this Mac.
- **write file / edit file**: new files written and the edits made to the new test file `rc02v2.js` (index.html was changed only by `on_fix2.py`).
- **browser JS**: run inside the page in the built-in browser.
- **browser navigate / viewport / screenshot**: browser actions.

Commands marked "test run" name the test scripts they ran. Existing scripts were reused as they are.

## 1. 12:02:04 IST · bash · Read the sync and server scripts used by the suites

```bash
cd <scratch> && cat qa/p11_sync.py | head -60; echo ======; grep -n "results\|8796\|8797\|def \|bind\|POST" qa/serve_p12.py | head -30; echo =====; ls qa | head -50; ls site | wc -l
```

## 2. 12:02:11 IST · bash · Take before-checksums and save the current build and its test page

```bash
cd <scratch> && P=/Users/admin/sateesh/test-case-generator && test ! -e qa/on-fix2 && test ! -e site/cap_pre_low.html && mkdir qa/on-fix2 && (cd $P && find qa-evidence-* -type f -print0 | sort -z | xargs -0 shasum -a 256) > qa/on-fix2/before-evidence.sha && (find site -maxdepth 1 -type f -name "*.js" -print0 | sort -z | xargs -0 shasum -a 256; find qa -maxdepth 1 -type f -name "*.py" -print0 | sort -z | xargs -0 shasum -a 256) > qa/on-fix2/before-tests.sha && (find site -maxdepth 1 -type f -name "*.html" -print0 | sort -z | xargs -0 shasum -a 256) > qa/on-fix2/before-test-pages.sha && (cd $P && shasum -a 256 index.html QA-*.md) > qa/on-fix2/before-project.sha && cp -p $P/index.html qa/on-fix2/index-before-low-fixes.html && python3 - <<'EOF'
S='<scratch>/site/'
c=open(S+'cap.html').read();t=open('/Users/admin/sateesh/test-case-generator/index.html').read()
i=c.find('</script>',39)+9
print('cap.html = current index.html + preamble:',c[:39]+c[i:]==t)
EOF
cp -p site/cap.html site/cap_pre_low.html && wc -l qa/on-fix2/*.sha && shasum -a 256 qa/on-fix2/index-before-low-fixes.html site/cap_pre_low.html
```

## 3. 12:02:16 IST · bash · Look at the note CSS and other uses of the warning class

```bash
cd /Users/admin/sateesh/test-case-generator && sed -n '66,70p' index.html; grep -c 'cwarn' index.html; grep -o 'class="cwarn[^"]*"[^>]\{0,40\}' index.html | sort | uniq -c | head; grep -n "'#add'\|\$('#add')" index.html | cut -c1-300 | head -3
```

## 4. 12:02:25 IST · write file

```text
<scratch>/qa/on_fix2.py
--- content ---
# Orphan-case note: Low findings L1-L3 from the read-only review (14 Dec 2026).
# Applies to index.html SHA-256 3347277f...8519 only. Each old text must occur exactly once.
import hashlib
P = '/Users/admin/sateesh/test-case-generator/index.html'
src = open(P, encoding='utf-8').read()
assert hashlib.sha256(src.encode('utf-8')).hexdigest() == '3347277f625413c4f5f3ad39a367da37d5ec0804f543e2721c2c871195648519', 'unexpected base build'

edits = [
    # L1: the orphan note in Reports wraps long case IDs instead of widening the page (new CSS line after .cwarn:empty).
    ('.cwarn:empty{display:none}\n',
     '.cwarn:empty{display:none}\n#rp-body .cwarn{overflow-wrap:anywhere}\n'),
    # L2: wording - Test case distribution only (always true, run or not); no Execution summary claim.
    # L3: zero requirement lines - "Add requirement lines first", no link instruction.
    ("${k===1?'It is':'They are'} counted in Test case distribution and Execution summary, but not in this table. Review and link ${k===1?'it':'them'} in Traceability → Orphan cases.`:''})(),",
     "${k===1?'This case is':'These cases are'} included in Test case distribution, but not in this requirement's coverage table. ${u.a.R.length?`Review and link ${k===1?'it':'them'} in Traceability → Orphan cases.`:`Add requirement lines first, then link ${k===1?'this case':'these cases'} in Traceability.`}`:''})(),"),
]
for old, new in edits:
    assert src.count(old) == 1, ('not unique', old[:60])
    src = src.replace(old, new, 1)
open(P, 'w', encoding='utf-8').write(src)
print('patched', len(src.encode('utf-8')), 'bytes', hashlib.sha256(src.encode('utf-8')).hexdigest())

```

## 5. 12:02:30 IST · bash · Apply the L1–L3 patch, rebuild the test pages, and check the new note text

```bash
cd <scratch> && python3 qa/on_fix2.py && python3 qa/p11_sync.py && node -e '
const s=require("fs").readFileSync("/Users/admin/sateesh/test-case-generator/index.html","utf8");
const m=[...s.matchAll(/<script>([\s\S]*?)<\/script>/g)];for(const x of m)new Function(x[1]);console.log("scripts parse OK:",m.length);
const a=s.indexOf("w:(()=>{const u=units[0]"),b=s.indexOf("})(),cols:[\x27Req ID\x27",a);const f=new Function("units","return "+s.slice(a+2,b+4));
const mk=(k,n,R)=>[{a:{unlinked:Array.from({length:k},(_,i)=>({id:"TC-"+String(i+1).padStart(3,"0")})),R:Array.from({length:R})},d:{cases:Array.from({length:n})}}];
for(const [k,n,R] of [[0,5,5],[1,1,5],[3,15,5],[10,10,5],[11,11,5],[1,1,0],[2,2,0]])console.log(k+"/"+n+" lines "+R+" => "+JSON.stringify(f(mk(k,n,R))));'
```

## 6. 12:02:35 IST · bash · Copy the RC-02 suite to a new file for the updated version

```bash
cd <scratch>/site && test ! -e rc02v2.js && cp rc02.js rc02v2.js && echo copied
```

## 7. 12:03:02 IST · edit file

```js
<scratch>/site/rc02v2.js
--- replace ---
// RC-02: regression tests for the orphan-case note in Reports, "This requirement" scope (UI-only fix, 14 Dec 2026).
// Runs in harness.html; the app is loaded in iframes. window.__RC02 = {page, stage} picks the build under test
// (default cap.html = new build with error capture; cap_pre_on.html = previous build, to show the tests catch the change).
// Real UI flows; nothing mocked; no AI. Every test records what the app shows.
(async()=>{const CFG=Object.assign({page:'cap.html',stage:'RC02-orphan-note'},window.__RC02||{});P.res=[];P.stage=CFG.stage;const PG=CFG.page;
--- with ---
// RC-02 v2: regression tests for the orphan-case note in Reports, "This requirement" scope, after the Low findings L1-L4 (14 Dec 2026).
// New file. rc02.js (the first version) is kept unchanged. ON-00..ON-11 are the RC-02 tests with the L2 wording;
// ON-12..ON-16 are new (L4: 3 of 15, exactly 10, 11, zero requirement lines (L3), 375px with a 40-character ID (L1)).
// Runs in harness.html; the app is loaded in iframes. window.__RC02 = {page, stage} picks the build under test
// (default cap.html = new build with error capture; cap_pre_low.html = build before L1-L3, to show the tests catch the change).
// Real UI flows; nothing mocked; no AI. Every test records what the app shows.
(async()=>{const CFG=Object.assign({page:'cap.html',stage:'RC02v2-orphan-note'},window.__RC02||{});P.res=[];P.stage=CFG.stage;const PG=CFG.page;
```

## 8. 12:03:04 IST · edit file

```js
<scratch>/site/rc02v2.js
--- replace ---
const load=async(hash='',page=PG)=>{if(fr)fr.remove();fr=document.createElement('iframe');fr.style.cssText='width:1280px;height:900px';
--- with ---
const load=async(hash='',page=PG,w=1280)=>{if(fr)fr.remove();fr=document.createElement('iframe');fr.style.cssText=`width:${w}px;height:900px;border:0`;
```

## 9. 12:03:08 IST · edit file

```js
<scratch>/site/rc02v2.js
--- replace ---
const expNote=(k,n,ids)=>`${k} of ${n} case${n===1?'':'s'} in scope ${k===1?'is':'are'} not linked to any requirement line (orphan case${k===1?'':'s'}): ${ids.slice(0,10).join(', ')}${k>10?` and ${k-10} more`:''}. ${k===1?'It is':'They are'} counted in Test case distribution and Execution summary, but not in this table. Review and link ${k===1?'it':'them'} in Traceability → Orphan cases.`;
--- with ---
// expected note, written out from the approved wording (L2) and the zero-lines guidance (L3)
const expNote=(k,n,ids,lines=true)=>`${k} of ${n} case${n===1?'':'s'} in scope ${k===1?'is':'are'} not linked to any requirement line (orphan case${k===1?'':'s'}): ${ids.slice(0,10).join(', ')}${k>10?` and ${k-10} more`:''}. ${k===1?'This case is':'These cases are'} included in Test case distribution, but not in this requirement's coverage table. `+(lines?`Review and link ${k===1?'it':'them'} in Traceability → Orphan cases.`:`Add requirement lines first, then link ${k===1?'this case':'these cases'} in Traceability.`);
const sec=t=>$$('#rp-body section.cs').find(s=>s.querySelector('h3').firstChild.textContent.trim()===t);
const distHint=()=>sec('Test case distribution')?.querySelector('p.hint')?.textContent||'';
const execRows=()=>sec('Execution summary')?.querySelectorAll('tbody tr').length??-1;
```

## 10. 12:03:17 IST · edit file

```js
<scratch>/site/rc02v2.js
--- replace ---
await P.t('ON-04','Orphans > 0','One orphan among linked cases','Sample (12 linked cases) → Add a case → Reports, This requirement','Note "1 of 13 cases … is not linked"; the linked counts per line are the same as in ON-01',async()=>{restore(S0);await load();const id=await addCase();const v=await openRep(),e=errs();D4=raw();await close();const want=expNote(1,13,[id]);return{ok:v.notes.length===1&&v.notes[0]===want&&JSON.stringify(v.cases)===JSON.stringify(V0.cases)&&!e.length,act:`note ${JSON.stringify(v.notes)}; exact text matches ${v.notes[0]===want}; coverage ${JSON.stringify(v.cases)} (ON-01 ${JSON.stringify(V0.cases)}); errors ${JSON.stringify(e)}`}});
--- with ---
await P.t('ON-04','Orphans > 0','One orphan among linked cases, not in any test run (L2 wording)','Sample (12 linked cases, no runs) → Add a case → Reports, This requirement','Note "1 of 13 cases … is not linked … This case is included in Test case distribution …"; no Execution summary claim; Test case distribution says 13 cases; the linked counts per line are the same as in ON-01',async()=>{restore(S0);await load();const id=await addCase();const v=await openRep(),dh=distHint(),xr=execRows(),e=errs();D4=raw();await close();const want=expNote(1,13,[id]);return{ok:v.notes.length===1&&v.notes[0]===want&&!/Execution summary/.test(v.notes[0])&&dh==='13 cases in scope.'&&JSON.stringify(v.cases)===JSON.stringify(V0.cases)&&!e.length,act:`note ${JSON.stringify(v.notes)}; exact text matches ${v.notes[0]===want}; mentions Execution summary ${/Execution summary/.test(v.notes[0]||'')}; Test case distribution "${dh}"; Execution summary rows ${xr}; coverage ${JSON.stringify(v.cases)} (ON-01 ${JSON.stringify(V0.cases)}); errors ${JSON.stringify(e)}`}});
```

## 11. 12:03:18 IST · edit file

```js
<scratch>/site/rc02v2.js
--- replace ---
'Note "12 of 12 cases in scope are not linked … (orphan cases): <10 IDs> and 2 more. They are counted … link them …"'
--- with ---
'Note "12 of 12 cases in scope are not linked … (orphan cases): <10 IDs> and 2 more. These cases are included … link them …"'
```

## 12. 12:03:40 IST · edit file

```js
<scratch>/site/rc02v2.js
--- replace ---
restore(S0);
return P.save()})()
--- with ---
// ---------- new in v2 (L4) ----------
await P.t('ON-12','Orphans > 0','3 orphan cases among 15 (plural, no "more")','Sample (12 linked cases) → Add a case 3 times → Reports, This requirement','Note "3 of 15 cases in scope are not linked … (orphan cases): <3 IDs>. These cases are included … Review and link them …"; no "more"; Traceability lists the same 3; Test case distribution says 15 cases; linked counts as in ON-01',async()=>{restore(S0);await load();const ids=[];for(let i=0;i<3;i++)ids.push(await addCase(i));const v=await openRep(),dh=distHint(),tr=await orphTraceability(),e=errs();await close();const want=expNote(3,15,ids);return{ok:v.notes.length===1&&v.notes[0]===want&&!/ more\./.test(v.notes[0])&&JSON.stringify(tr)===JSON.stringify(ids)&&dh==='15 cases in scope.'&&JSON.stringify(v.cases)===JSON.stringify(V0.cases)&&!e.length,act:`note ${JSON.stringify(v.notes)}; exact text matches ${v.notes[0]===want}; Traceability orphans ${JSON.stringify(tr)}; Test case distribution "${dh}"; coverage ${JSON.stringify(v.cases)}; errors ${JSON.stringify(e)}`}});

await P.t('ON-13','Orphans > 0','Exactly 10 orphan cases (all IDs listed, no "and N more")','Sample → Delete all cases → Add a case 10 times → Reports, This requirement','Note lists all 10 IDs and has no "and N more"; Traceability lists 10',async()=>{restore(S0);await load();await deleteAllCases();const ids=[];for(let i=0;i<10;i++)ids.push(await addCase(i));const v=await openRep(),tr=await orphTraceability(),e=errs();await close();const want=expNote(10,10,ids),n=v.notes[0]||'';return{ok:v.notes.length===1&&n===want&&!/ and \d+ more/.test(n)&&ids.every(x=>n.includes(x))&&tr.length===10&&!e.length,act:`note ${JSON.stringify(v.notes)}; exact text matches ${n===want}; has "and N more" ${/ and \d+ more/.test(n)}; all 10 IDs in note ${ids.every(x=>n.includes(x))}; Traceability orphans ${tr.length}; errors ${JSON.stringify(e)}`}});

await P.t('ON-14','Orphans > 0','11 orphan cases ("and 1 more")','Sample → Delete all cases → Add a case 11 times → Reports, This requirement','Note lists the first 10 IDs, then "and 1 more"; the 11th ID is not in the note but is in Traceability',async()=>{restore(S0);await load();await deleteAllCases();const ids=[];for(let i=0;i<11;i++)ids.push(await addCase(i));const v=await openRep(),tr=await orphTraceability(),e=errs();await close();const want=expNote(11,11,ids),n=v.notes[0]||'';return{ok:v.notes.length===1&&n===want&&/ and 1 more\. /.test(n)&&!n.includes(ids[10]+'')&&tr.includes(ids[10])&&tr.length===11&&!e.length,act:`note ${JSON.stringify(v.notes)}; exact text matches ${n===want}; "and 1 more" ${/ and 1 more\. /.test(n)}; 11th ID ${ids[10]} in note ${n.includes(ids[10])}, in Traceability ${tr.includes(ids[10])}; Traceability orphans ${tr.length}; errors ${JSON.stringify(e)}`}});

await P.t('ON-15','Zero requirement lines (L3)','Orphan cases while the requirement has no lines, then a line is added','Sample → New requirement (draft), requirement box left empty → Add a case 2 times → Reports, This requirement; then type one requirement line → Reports again','With no lines: note ends "Add requirement lines first, then link these cases in Traceability." and has no "Review and link"; the coverage table shows No data yet. After a line is added: note ends "Review and link them in Traceability → Orphan cases." and the table has 1 row',async()=>{restore(S0);await load();$('#ws-new').click();await wait(200);if(!$('#cfm').hidden)$('#cfm-no').click();await wait(150);const box=$('#req').value;const ids=[await addCase(0),await addCase(1)];const v=await openRep(),nd=covSec()?.querySelector('p.okl')?.textContent||'';await tab('cases');setv($('#req'),'The user can reset a password by email.');await wait(400);const v2=await openRep(),e=errs();await close();const w1=expNote(2,2,ids,false),w2=expNote(2,2,ids,true);return{ok:box===''&&v.notes.length===1&&v.notes[0]===w1&&!/Review and link/.test(v.notes[0])&&v.cases.length===0&&nd==='No data yet.'&&v2.notes.length===1&&v2.notes[0]===w2&&v2.cases.length===1&&!e.length,act:`requirement box "${box}"; ${v.scope}; no lines: note ${JSON.stringify(v.notes)}, exact ${v.notes[0]===w1}, coverage rows ${v.cases.length}, "${nd}"; after 1 line: note ${JSON.stringify(v2.notes)}, exact ${v2.notes[0]===w2}, coverage ${JSON.stringify(v2.cases)}; errors ${JSON.stringify(e)}`}});

await P.t('ON-16','Layout (L1)','375px wide page, orphan case with a 40-character ID without breaks','Sample → Delete all cases → Add a case → change its ID to 40 × "W" in the case editor → reload the page in a 375px wide frame → Reports, This requirement; measure the page and the note. Control: set the note to overflow-wrap:normal and measure again','Note shows the 40-character ID; overflow-wrap is anywhere; the page has no horizontal overflow (scroll width ≤ visible width) and the note fits its box. The control overflows, so the check can fail',async()=>{const LONG='W'.repeat(40);restore(S0);await load('',PG,375);await deleteAllCases();await addCase(0);const ci=$('tr.det input[data-cid]');setv(ci,LONG);fire(ci,'blur');await wait(600);const idNow=rec().cases[0].id;const de0=D().documentElement,stW=de0.scrollWidth,stTxt=$('#status')?.textContent||'';await load('',PG,375);const v=await openRep();const de=D().documentElement,n=$('#rp-body p.cwarn[role=note]');const m={innerW:W().innerWidth,clientW:de.clientWidth,scrollW:de.scrollWidth,noteClientW:n?.clientWidth,noteScrollW:n?.scrollWidth,ow:n?W().getComputedStyle(n).overflowWrap:'',status:$('#status')?.textContent||''};let ctrl=null;if(n){n.style.overflowWrap='normal';ctrl=de.scrollWidth;n.style.overflowWrap=''}const after=de.scrollWidth,e=errs();await close();const want=expNote(1,1,[LONG]);return{ok:idNow===LONG&&m.innerW===375&&v.notes.length===1&&v.notes[0]===want&&m.ow==='anywhere'&&m.scrollW<=m.clientW&&m.noteScrollW<=m.noteClientW&&ctrl>m.clientW&&after===m.scrollW&&!e.length,act:`case ID after rename ${idNow.length} chars; before reload (rename status shown "${stTxt.slice(0,40)}…") page scroll width ${stW}; after reload: frame width ${m.innerW}, page visible width ${m.clientW}, page scroll width ${m.scrollW}, note box ${m.noteClientW}, note content ${m.noteScrollW}, overflow-wrap ${m.ow}, status "${m.status}"; control (overflow-wrap normal) page scroll width ${ctrl}, restored ${after}; note exact ${v.notes[0]===want}; errors ${JSON.stringify(e)}`}});

restore(S0);
return P.save()})()
```

## 13. 12:03:51 IST · bash · Syntax-check the new suite, confirm rc02.js unchanged, archive old results

```bash
cd <scratch> && node --check site/rc02v2.js && echo "rc02v2 syntax OK" && cmp site/rc02.js qa/on-fix/../../site/rc02.js && shasum -a 256 site/rc02.js && grep "site/rc02.js" qa/on-fix2/before-tests.sha && test ! -e qa/results-p12-run5-orphan-note && mv qa/results-p12 qa/results-p12-run5-orphan-note && mkdir qa/results-p12 && ls qa/results-p12-run5-orphan-note | wc -l && lsof -nP -iTCP:8796 -iTCP:8797 -sTCP:LISTEN | head -3; echo ports-checked
```

## 14. 12:03:54 IST · bash · Start the local test server on ports 8796 and 8797

```bash
exec python3 <scratch>/qa/serve_p12.py
```

## 15. 12:03:58 IST · bash · Wait for the test server and confirm it serves the new build

```bash
for i in 1 2 3 4 5 6 7 8 9 10; do curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8797/harness.html && break; python3 -c "import time;time.sleep(0.5)"; done; echo; curl -s http://127.0.0.1:8797/index.html | shasum -a 256
```

## 16. 12:04:01 IST · browser navigate

```text
http://127.0.0.1:8797/harness.html
```

## 17. 12:04:07 IST · browser JS (tab seed) · **test run: rc02v2.js**

```js
if(location.host!=='127.0.0.1:8797')throw new Error(location.href);localStorage.clear();sessionStorage.clear();delete window.__RC02;(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/rc02v2.js']);for(let i=0;i<100&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));JSON.stringify({done:__r!==null,st:(P.res||[]).map(x=>x.id+':'+x.st)})
```

## 18. 12:04:54 IST · browser JS (tab seed)

```js
for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));JSON.stringify({done:__r!==null,st:(P.res||[]).map(x=>x.id+':'+x.st)})
```

## 19. 12:05:15 IST · bash · Read the recorded results of the new tests

```bash
cd <scratch>/qa/results-p12 && ls && python3 -c "
import json;j=json.load(open('R-RC02v2-orphan-note.json'))
for x in j:
  if x['id'] in('ON-04','ON-12','ON-13','ON-14','ON-15','ON-16'):print(x['id'],x['st'],'|',x['act'][:900]);print()
"
```

## 20. 12:05:20 IST · browser JS (tab seed) · **test run: rc02v2.js**

```js
if(location.host!=='127.0.0.1:8797')throw new Error(location.href);localStorage.clear();sessionStorage.clear();window.__RC02={page:'cap_pre_low.html',stage:'RC02v2-on-build-before-low-fixes'};(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/rc02v2.js']);for(let i=0;i<38&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));'started; done '+(__r!==null)
```

## 21. 12:06:01 IST · browser JS (tab seed)

```js
for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));JSON.stringify({done:__r!==null,stage:P.stage,st:(P.res||[]).map(x=>x.id+':'+x.st)})
```

## 22. 12:06:30 IST · browser JS (tab seed) · **test run: rc02.js**

```js
if(location.host!=='127.0.0.1:8797')throw new Error(location.href);localStorage.clear();sessionStorage.clear();window.__RC02={page:'cap.html',stage:'RC02-v1-unchanged-on-new-build'};(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/rc02.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));JSON.stringify({done:__r!==null,stage:P.stage,st:(P.res||[]).map(x=>x.id+':'+x.st)})
```

## 23. 12:07:15 IST · bash · Check that the old suite's failures come only from the changed wording

```bash
cd <scratch>/qa/results-p12 && ls && python3 - <<'EOF'
import json,re
j=json.load(open('R-RC02-v1-unchanged-on-new-build.json'))
for x in j:
    if x['st']!='Pass':
        a=x['act'];notes=re.findall(r'"(\d+ of \d+ cases?[^"]*)"',a.replace('\\"','"'))
        print(x['id'],'|',a[:260].replace('\n',' '))
        for n in notes[:1]:
            old=n.replace("This case is included in Test case distribution, but not in this requirement's coverage table.","It is counted in Test case distribution and Execution summary, but not in this table.").replace("These cases are included in Test case distribution, but not in this requirement's coverage table.","They are counted in Test case distribution and Execution summary, but not in this table.")
            print('   only wording differs (old sentence swapped back gives old-format text):', old!=n and 'Execution summary' in old)
print()
k=json.load(open('R-RC02v2-on-build-before-low-fixes.json'))
print([ (x['id'],x['act'][:200]) for x in k if x['id'] in ('ON-15','ON-16')])
EOF
```

## 24. 12:07:27 IST · bash · Rigorously compare the old suite's failing notes with old and new expected text

```bash
cd <scratch>/qa/results-p12 && node -e '
const j=require("./R-RC02-v1-unchanged-on-new-build.json");
const oldE=(k,n,ids)=>`${k} of ${n} case${n===1?"":"s"} in scope ${k===1?"is":"are"} not linked to any requirement line (orphan case${k===1?"":"s"}): ${ids.slice(0,10).join(", ")}${k>10?` and ${k-10} more`:""}. ${k===1?"It is":"They are"} counted in Test case distribution and Execution summary, but not in this table. Review and link ${k===1?"it":"them"} in Traceability → Orphan cases.`;
const newE=(k,n,ids)=>`${k} of ${n} case${n===1?"":"s"} in scope ${k===1?"is":"are"} not linked to any requirement line (orphan case${k===1?"":"s"}): ${ids.slice(0,10).join(", ")}${k>10?` and ${k-10} more`:""}. ${k===1?"This case is":"These cases are"} included in Test case distribution, but not in this requirement\x27s coverage table. Review and link ${k===1?"it":"them"} in Traceability → Orphan cases.`;
for(const x of j.filter(x=>x.st!=="Pass")){const m=x.act.match(/\["(\d+) of (\d+) cases? [^\]]*?\): ([^"]*?)(?: and (\d+) more)?\. (?:This|These)[^"]*"\]/);const k=+m[1],n=+m[2],ids=m[3].split(", ");const note=JSON.parse(m[0])[0];while(ids.length<k)ids.push("?");console.log(x.id,"shown = v2 expected:",note===newE(k,n,ids),"| old expected differs only in sentence 2:",oldE(k,n,ids).replace(/\. It is counted in Test case distribution and Execution summary, but not in this table\.|\. They are counted in Test case distribution and Execution summary, but not in this table\./,"#")===note.replace(/\. This case is included in Test case distribution, but not in this requirement\x27s coverage table\.|\. These cases are included in Test case distribution, but not in this requirement\x27s coverage table\./,"#"))}'
```

## 25. 12:07:33 IST · bash · Read the exact commands used last time for PRE-01 through Phase 9

```bash
cd /Users/admin/sateesh/test-case-generator/qa-evidence-phase12/rc01-orphan-note-fix && awk '/^## 1[1-9]\. |^## 2[0-9]\. |^## 3[0-3]\. /{p=1} /^## 3[4-9]\. /{p=0} p' commands-executed.md | cut -c1-700
```

## 26. 12:07:39 IST · browser JS (tab seed) · **test run: pre01.js**

```js
localStorage.clear();sessionStorage.clear();window.__PRE01={page:'cap.html',nostore:'nostore.html',stage:'PRE01-hash-startup'};__GO(['/pre01.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));__r===null?'running':__SUM()
```

## 27. 12:08:02 IST · browser JS (tab seed) · **test run: p12.js**

```js
localStorage.clear();sessionStorage.clear();__GO(['/p12.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));__r===null?'running n='+(window.P&&P.res.length):__SUM()
```

## 28. 12:08:44 IST · browser JS (tab seed)

```js
for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));__r===null?'running n='+(window.P&&P.res.length):__SUM()
```

## 29. 12:09:19 IST · browser JS (tab seed) · **test run: p11.js**

```js
localStorage.clear();sessionStorage.clear();__GO(['/p11.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));__r===null?'running':__SUM()
```

## 30. 12:09:52 IST · browser JS (tab seed) · **test run: rc01.js**

```js
localStorage.clear();sessionStorage.clear();__GO(['/rc01.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));__r===null?'running':__SUM()
```

## 31. 12:10:13 IST · browser navigate

```text
http://127.0.0.1:8796/harness.html
```

## 32. 12:10:15 IST · browser JS (tab seed)

```js
if(location.host!=='127.0.0.1:8796')throw new Error(location.href);localStorage.clear();sessionStorage.clear();setTimeout(()=>{location.href='/pre_p9.html'},50);Object.keys(localStorage).length
```

## 33. 12:10:18 IST · browser JS (tab seed) · **test run: seed_A.js**

```js
await new Promise(r=>setTimeout(r,1500));if(location.pathname!=='/pre_p9.html')throw new Error(location.href);const k=Object.keys(localStorage);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/seed_A.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>{location.href='/?v=x-a'},50);JSON.stringify(k)+' '+s.slice(0,100)
```

## 34. 12:10:26 IST · browser JS (tab seed) · **test run: st_A.js, st_B.js**

```js
await new Promise(r=>setTimeout(r,1500));if(!location.search.includes('x-a'))throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_A.js','/st_B.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>{location.href='/?v=x-b2'},50);s
```

## 35. 12:10:34 IST · browser JS (tab seed) · **test run: st_B2.js, st_C.js, st_D.js**

```js
await new Promise(r=>setTimeout(r,1500));if(!location.search.includes('x-b2'))throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_B2.js','/st_C.js','/st_D.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>{location.href='/?v=x-e'},50);s
```

## 36. 12:10:46 IST · browser JS (tab seed) · **test run: st_E.js, st_F.js, st_G.js**

```js
await new Promise(r=>setTimeout(r,1500));if(!location.search.includes('x-e'))throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_E.js','/st_F.js','/st_G.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>{location.href='/?v=x-h'},50);s
```

## 37. 12:11:04 IST · browser JS (tab seed) · **test run: st_H.js, st_I.js, st_S.js, st_X.js**

```js
await new Promise(r=>setTimeout(r,1500));if(!location.search.includes('x-h'))throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_H.js','/st_I.js','/st_S.js','/st_X.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));__SUM()
```

## 38. 12:11:21 IST · browser viewport

```text
{"width": 1024, "height": 768}
```

## 39. 12:11:21 IST · browser navigate

```text
http://127.0.0.1:8796/?v=x-j1
```

## 40. 12:11:21 IST · browser JS (tab seed) · **test run: st_J.js**

```js
await new Promise(r=>setTimeout(r,800));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_J.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));innerWidth+' '+__SUM()
```

## 41. 12:11:21 IST · browser viewport

```text
{"preset": "tablet"}
```

## 42. 12:11:21 IST · browser navigate

```text
http://127.0.0.1:8796/?v=x-j2
```

## 43. 12:11:21 IST · browser JS (tab seed) · **test run: st_J.js**

```js
await new Promise(r=>setTimeout(r,800));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_J.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));innerWidth+' '+__SUM()
```

## 44. 12:11:21 IST · browser viewport

```text
{"preset": "mobile"}
```

## 45. 12:11:21 IST · browser navigate

```text
http://127.0.0.1:8796/?v=x-j3
```

## 46. 12:11:21 IST · browser JS (tab seed) · **test run: st_J.js**

```js
await new Promise(r=>setTimeout(r,800));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_J.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));innerWidth+' '+__SUM()
```

## 47. 12:11:21 IST · browser viewport

```text
{"preset": "desktop"}
```

## 48. 12:11:33 IST · browser navigate

```text
http://127.0.0.1:8796/?v=x-t0
```

## 49. 12:11:36 IST · browser JS (tab seed) · **test run: st_T0.js**

```js
await new Promise(r=>setTimeout(r,800));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_T0.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));localStorage.setItem('__t0x',JSON.stringify(window.__t0));'t0 '+JSON.stringify(window.__t0)
```

## 50. 12:11:39 IST · browser open new tab

```text
http://127.0.0.1:8796/?v=x-tab2
```

## 51. 12:11:42 IST · browser JS (tab tab-3) · **test run: st_T1.js**

```js
(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_T1.js']);for(let i=0;i<30&&__r===null;i++)await new Promise(r=>setTimeout(r,500));location.href+' '+__SUM()
```

## 52. 12:11:45 IST · browser JS (tab seed) · **test run: st_T.js**

```js
__GO(['/st_T.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));location.href+' '+__SUM()
```

## 53. 12:11:47 IST · browser close tab

```text
tab-3
```

## 54. 12:11:48 IST · browser navigate

```text
http://127.0.0.1:8796/?v=x-t3
```

## 55. 12:11:51 IST · browser JS (tab seed) · **test run: st_T2.js**

```js
await new Promise(r=>setTimeout(r,800));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_T2.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();setTimeout(()=>{location.href='/nostore.html?v=x'},50);s
```

## 56. 12:11:56 IST · browser JS (tab seed) · **test run: st_S2n.js**

```js
await new Promise(r=>setTimeout(r,1200));if(!location.pathname.startsWith('/nostore'))throw new Error('on '+location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/st_S2n.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));location.href+' '+__SUM()
```

## 57. 12:12:01 IST · browser navigate

```text
http://localhost:8796/harness.html
```

## 58. 12:12:04 IST · browser JS (tab seed)

```js
if(location.host!=='localhost:8796')throw new Error(location.href);localStorage.clear();sessionStorage.clear();setTimeout(()=>{location.href='/pre_p10.html'},50);Object.keys(localStorage).length
```

## 59. 12:12:08 IST · browser JS (tab seed) · **test run: seed10.js**

```js
await new Promise(r=>setTimeout(r,1500));if(location.host!=='localhost:8796'||location.pathname!=='/pre_p10.html')throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());for(const f of ['/qa.js','/p9b.js'])(0,eval)(await (await fetch(f+'?'+Date.now())).text());const n0=P.L().items.length,k=Object.keys(localStorage);if(n0!==1)throw new Error('not clean: '+n0);__GO(['/seed10.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>{location.href='/index.html'},50);'keys before '+JSON.stringify(k)+' | '+s.slice(0,140)
```

## 60. 12:12:17 IST · browser JS (tab seed) · **test run: s10_M.js**

```js
await new Promise(r=>setTimeout(r,1500));if(location.pathname!=='/index.html')throw new Error('on '+location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_M.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>location.reload(),50);location.href+' '+s
```

## 61. 12:12:24 IST · browser JS (tab seed) · **test run: s10_M2.js, s10_N.js**

```js
await new Promise(r=>setTimeout(r,1500));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_M2.js','/s10_N.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>location.reload(),50);location.href+' '+s
```

## 62. 12:12:34 IST · browser JS (tab seed) · **test run: s10_N2.js, s10_A.js**

```js
await new Promise(r=>setTimeout(r,1500));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_N2.js','/s10_A.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>location.reload(),50);location.href+' '+s
```

## 63. 12:12:41 IST · browser JS (tab seed) · **test run: s10_R.js**

```js
await new Promise(r=>setTimeout(r,1500));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_R.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>location.reload(),50);location.href+' '+s
```

## 64. 12:12:49 IST · browser JS (tab seed) · **test run: s10_E.js**

```js
await new Promise(r=>setTimeout(r,1500));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_E.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>location.reload(),50);location.href+' '+s
```

## 65. 12:12:56 IST · browser JS (tab seed) · **test run: s10_B1.js**

```js
await new Promise(r=>setTimeout(r,1500));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_B1.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>location.reload(),50);location.href+' '+s
```

## 66. 12:13:02 IST · browser JS (tab seed) · **test run: s10_B2.js**

```js
await new Promise(r=>setTimeout(r,1500));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_B2.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));const s=__SUM();if(__r&&typeof __r!=='string')setTimeout(()=>location.reload(),50);location.href+' '+s
```

## 67. 12:13:09 IST · browser JS (tab seed) · **test run: s10_B3.js**

```js
await new Promise(r=>setTimeout(r,1500));(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());__GO(['/s10_B3.js']);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));location.href+' '+__SUM()
```

## 68. 12:13:13 IST · browser navigate

```text
http://localhost:8796/harness.html
```

## 69. 12:13:17 IST · browser JS (tab seed) · **test run: aud6.js**

```js
await new Promise(r=>setTimeout(r,300));if(location.host!=='localhost:8796'||!location.pathname.endsWith('harness.html'))throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());for(const f of ['/qa.js','/p9b.js','/audh.js'])(0,eval)(await (await fetch(f+'?'+Date.now())).text());window.__r=null;(async()=>{window.__r=[await (0,eval)(await (await fetch('/aud6.js?'+Date.now())).text())]})().catch(e=>window.__r='ERR '+e.message);for(let i=0;i<40&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));JSON.stringify(__r==null?'running':__r.map(x=>x.stage+' '+x.pass+'/'+x.n+' fails '+x.fail.map(f=>f.split(' ')[0]).join(',')))
```

## 70. 12:13:33 IST · browser navigate

```text
http://127.0.0.1:8797/harness.html
```

## 71. 12:13:36 IST · browser JS (tab seed)

```js
if(location.host!=='127.0.0.1:8797')throw new Error(location.href);localStorage.clear();sessionStorage.clear();setTimeout(()=>{location.href='/index.html?aud1'},50);'cleared'
```

## 72. 12:13:41 IST · browser JS (tab seed) · **test run: aud1.js, aud2.js, aud3.js, aud4.js, aud5.js**

```js
await new Promise(r=>setTimeout(r,1500));if(!location.search.includes('aud1'))throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());for(const f of ['/qa.js','/p9b.js','/audh.js'])(0,eval)(await (await fetch(f+'?'+Date.now())).text());U.watch();window.__r=null;(async()=>{const out=[];for(const f of ['/aud1.js','/aud2.js','/aud3.js','/aud4.js','/aud5.js']){if(!document.querySelector('#cfm').hidden)document.querySelector('#cfm-no').click();out.push(await (0,eval)(await (await fetch(f+'?'+Date.now())).text()))}window.__r=out})().catch(e=>window.__r='ERR '+e.message);for(let i=0;i<38&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));JSON.stringify(__r==null?'running':__r.map(x=>x.stage+' '+x.pass+'/'+x.n+' fails '+x.fail.map(f=>f.split(' ')[0]).join(',')))
```

## 73. 12:14:26 IST · browser JS (tab seed)

```js
if(location.host!=='127.0.0.1:8797')throw new Error(location.href);localStorage.clear();sessionStorage.clear();setTimeout(()=>{location.href='/index.html?aud7'},50);'cleared'
```

## 74. 12:14:30 IST · browser JS (tab seed) · **test run: aud7.js**

```js
await new Promise(r=>setTimeout(r,1500));if(!location.search.includes('aud7'))throw new Error(location.href);(0,eval)(await (await fetch('/runner.js?'+Date.now())).text());for(const f of ['/qa.js','/p9b.js','/audh.js'])(0,eval)(await (await fetch(f+'?'+Date.now())).text());U.watch();window.__r=null;(async()=>{window.__r=[await (0,eval)(await (await fetch('/aud7.js?'+Date.now())).text())]})().catch(e=>window.__r='ERR '+e.message);for(let i=0;i<38&&__r===null;i++)await new Promise(r=>setTimeout(r,1000));JSON.stringify(__r==null?'running':__r.map(x=>x.stage+' '+x.pass+'/'+x.n+' fails '+x.fail.map(f=>f.split(' ')[0]).join(',')))
```

## 75. 12:14:37 IST · browser JS (tab seed)

```js
if(location.host!=='127.0.0.1:8797')throw new Error(location.href);localStorage.clear();sessionStorage.clear();'cleared'
```

## 76. 12:14:38 IST · browser viewport

```text
{"preset": "mobile"}
```

## 77. 12:14:38 IST · browser navigate

```text
http://127.0.0.1:8797/index.html?l1
```

## 78. 12:14:43 IST · browser JS (tab seed)

```js
await new Promise(r=>setTimeout(r,1000));if(location.host!=='127.0.0.1:8797')throw new Error(location.href);const w=ms=>new Promise(r=>setTimeout(r,ms)),$=s=>document.querySelector(s),f=(e,t)=>e.dispatchEvent(new Event(t,{bubbles:true})),sv=(e,v)=>{e.value=v;f(e,'input');f(e,'change')};$('.tabs [data-v="cases"]').click();await w(250);$('#clear').click();await w(150);$('#cfm-yes').click();await w(300);$('#add').click();await w(250);const d=$('tr.det');sv(d.querySelector('input[data-f=title]'),'Sign in check');await w(200);const ci=$('tr.det input[data-cid]');sv(ci,'W'.repeat(40));ci.dispatchEvent(new Event('blur'));await w(700);const st=$('#status').textContent;setTimeout(()=>location.reload(),50);'renamed; status: '+st.slice(0,60)
```

## 79. 12:14:49 IST · browser JS (tab seed)

```js
await new Promise(r=>setTimeout(r,1500));const $=s=>document.querySelector(s),de=document.documentElement;$('.tabs [data-v="rep"]').click();await new Promise(r=>setTimeout(r,700));const n=$('#rp-body p.cwarn[role=note]');n.scrollIntoView({block:'center'});await new Promise(r=>setTimeout(r,300));JSON.stringify({innerWidth,clientW:de.clientWidth,scrollW:de.scrollWidth,noteClientW:n.clientWidth,noteScrollW:n.scrollWidth,overflowWrap:getComputedStyle(n).overflowWrap,status:$('#status').textContent,note:n.textContent})
```

## 80. 12:14:53 IST · browser screenshot

```text
screenshot
```

## 81. 12:14:56 IST · browser viewport

```text
{"preset": "desktop"}
```

## 82. 12:14:57 IST · browser JS (tab seed)

```js
if(location.host!=='127.0.0.1:8797')throw new Error(location.href);localStorage.clear();sessionStorage.clear();setTimeout(()=>{location.href='/index.html?l3'},50);'cleared'
```

## 83. 12:15:02 IST · browser JS (tab seed)

```js
await new Promise(r=>setTimeout(r,1500));if(!location.search.includes('l3'))throw new Error(location.href);const w=ms=>new Promise(r=>setTimeout(r,ms)),$=s=>document.querySelector(s),f=(e,t)=>e.dispatchEvent(new Event(t,{bubbles:true})),sv=(e,v)=>{e.value=v;f(e,'input');f(e,'change')};$('#ws-new').click();await w(250);if(!$('#cfm').hidden)$('#cfm-no').click();await w(200);const box=$('#req').value;for(const t of ['Reset password by email','Reset link expires after 1 hour']){$('.tabs [data-v="cases"]').click();await w(200);$('#add').click();await w(250);sv($('tr.det input[data-f=title]'),t);await w(250)}$('.tabs [data-v="rep"]').click();await w(700);const sec=$('#rp-body section.cs');sec.scrollIntoView({block:'start'});window.scrollBy(0,-90);JSON.stringify({box,note:$('#rp-body p.cwarn[role=note]')?.textContent,table:sec.querySelector('p.okl')?.textContent})
```

## 84. 12:15:08 IST · browser screenshot

```text
screenshot
```

## 85. 12:15:11 IST · browser JS (tab seed)

```js
if(location.host!=='127.0.0.1:8797')throw new Error(location.href);localStorage.clear();sessionStorage.clear();'cleared test origin'
```

## 86. 12:15:12 IST · stop background task I started

```text
bci1o23nj
```

## 87. 12:15:18 IST · bash · Tally all results per suite

```bash
cd <scratch>/qa/results-p12 && ls | wc -l && python3 - <<'EOF'
import json,glob,collections
groups=collections.OrderedDict([(k,[]) for k in ['RC-02 v2 (new suite)','PRE-01','P12','P11','RC-01','Phase 9 chain','Phase 10','Audit','Extra: RC-02 v2 on build before L-fixes','Extra: RC-02 v1 (unchanged) on new build']])
kinds=collections.Counter()
for f in sorted(glob.glob('*.json')):
    if f.startswith('AUD-6-backup'): continue
    j=json.load(open(f));n=len(j);ps=sum(x['st']=='Pass' for x in j);fl=[x['id'] for x in j if x['st']!='Pass']
    g=('Extra: RC-02 v2 on build before L-fixes' if 'before-low' in f else 'Extra: RC-02 v1 (unchanged) on new build' if 'RC02-v1' in f else 'RC-02 v2 (new suite)' if 'RC02v2' in f else 'RC-01' if 'RC01' in f else 'PRE-01' if 'PRE01' in f else 'P12' if 'P12' in f else 'P11' if 'P11' in f else 'Audit' if 'AUD' in f else 'Phase 10' if f.startswith('R-P10-') else 'Phase 9 chain')
    groups[g].append((f,ps,n,fl))
    if g in('Phase 9 chain','Phase 10'):
        for x in j: kinds[x.get('kind')]+=1
tp=tn=0
for g,fs in groups.items():
    ps=sum(x[1] for x in fs);n=sum(x[2] for x in fs);fl=[i for x in fs for i in x[3]]
    print(f'{g:42s} {ps}/{n} files {len(fs)} fails {fl}')
    if not g.startswith('Extra'): tp+=ps;tn+=n
print('TOTAL complete suite on new build:',tp,'/',tn,'failed',tn-tp);print('Phase 9+10 kinds',dict(kinds))
EOF
ls | head -50
```

## 88. 12:15:24 IST · bash · Recount Phase 9 and Phase 10 separately

```bash
cd <scratch>/qa/results-p12 && python3 -c "
import json,glob
p9=[f for f in glob.glob('R-*.json') if not any(s in f for s in ('AUD','RC0','PRE01','P12','P11'))];p10=glob.glob('P10-*.json')
f=lambda L:(sum(sum(x['st']=='Pass' for x in json.load(open(g))) for g in L),sum(len(json.load(open(g))) for g in L),len(L))
print('Phase 9 pass/total/files',f(p9));print('Phase 10 pass/total/files',f(p10))"
```

## 89. 12:15:30 IST · bash · Compare checksums before and after for evidence, tests, test pages and project files

```bash
cd <scratch> && P=/Users/admin/sateesh/test-case-generator && O=qa/on-fix2 && (cd $P && find qa-evidence-* -type f -print0 | sort -z | xargs -0 shasum -a 256) > $O/after-evidence.sha && (find site -maxdepth 1 -type f -name "*.js" -print0 | sort -z | xargs -0 shasum -a 256; find qa -maxdepth 1 -type f -name "*.py" -print0 | sort -z | xargs -0 shasum -a 256) > $O/after-tests.sha && (find site -maxdepth 1 -type f -name "*.html" -print0 | sort -z | xargs -0 shasum -a 256) > $O/after-test-pages.sha && (cd $P && shasum -a 256 index.html QA-*.md) > $O/after-project.sha && python3 - <<'EOF'
import os
os.chdir('<scratch>/qa/on-fix2')
def rd(f):return dict((l[66:].rstrip('\n'),l[:64]) for l in open(f) if l.strip())
for name in ['evidence','tests','test-pages','project']:
    b,a=rd(f'before-{name}.sha'),rd(f'after-{name}.sha')
    print(f'{name}: before {len(b)}, after {len(a)}; changed {[k for k in b if k in a and a[k]!=b[k]]}; removed {[k for k in b if k not in a]}; added {[k for k in a if k not in b]}')
EOF
cmp site/index.html $P/index.html && echo "site/index.html = project index.html"; shasum -a 256 $P/index.html
```

## 90. 12:15:40 IST · bash · Show the exact changed lines for this step and cumulatively

```bash
cd <scratch> && P=/Users/admin/sateesh/test-case-generator && echo "== this step (3347277f -> 8074e625)"; diff qa/on-fix2/index-before-low-fixes.html $P/index.html | grep '^[0-9]'; diff qa/on-fix2/index-before-low-fixes.html $P/index.html | grep -c '^[<>]'; echo "== cumulative vs live build (5125ff60 -> 8074e625)"; diff qa/on-fix/index-before-orphan-note.html $P/index.html | grep '^[0-9]'; python3 - <<'EOF'
import difflib
B='<scratch>/'
for base,label in [(B+'qa/on-fix2/index-before-low-fixes.html','this step'),(B+'qa/on-fix/index-before-orphan-note.html','cumulative vs live 1797101432-1e9b')]:
    A=open(base,encoding='utf-8').read().split('\n');N=open('/Users/admin/sateesh/test-case-generator/index.html',encoding='utf-8').read().split('\n')
    print('--',label)
    for t,i1,i2,j1,j2 in difflib.SequenceMatcher(None,A,N,autojunk=False).get_opcodes():
        if t=='equal':continue
        if t=='insert':print(f'  insert new line {j1+1}: {N[j1:j2]}');continue
        a,b=A[i1],N[j1];p=0
        while p<min(len(a),len(b)) and a[p]==b[p]:p+=1
        s=0
        while s<min(len(a),len(b))-p and a[-1-s]==b[-1-s]:s+=1
        print(f'  {t} old line {i1+1} -> new line {j1+1}: removed {len(a)-p-s} chars, inserted {len(b)-p-s} chars')
        print('    REMOVED:',a[p:len(a)-s]);print('    INSERTED:',b[p:len(b)-s])
EOF
```

## 91. 12:15:49 IST · bash · Create the new evidence folder with results, tests, screenshots, checksums and diffs

```bash
cd /Users/admin/sateesh/test-case-generator && S=<scratch> && E=qa-evidence-phase12/rc01-orphan-note-low-fixes && test ! -e $E && mkdir -p $E/results $E/tests $E/screenshots $E/checksums && cp $S/qa/results-p12/*.json $E/results/ && cp $S/site/rc02v2.js $S/qa/on_fix2.py $E/tests/ && cp $S/qa/on-fix2/*.sha $E/checksums/ && T=<session-log-dir>/tool-results && cp $T/mcp-Claude_Browser-blob-1797230694011-dpo3lt.jpg $E/screenshots/1-375px-40-char-id-wraps-page-375.jpg && cp $T/mcp-Claude_Browser-blob-1797230708382-zjb1xn.jpg $E/screenshots/2-zero-requirement-lines-guidance.jpg && diff -u --label index.html.3347277f --label index.html.8074e625 $S/qa/on-fix2/index-before-low-fixes.html index.html > $E/index-low-fixes.diff.txt; diff -u --label index.html.5125ff60-live --label index.html.8074e625 $S/qa/on-fix/index-before-orphan-note.html index.html > $E/index-cumulative-vs-live.diff.txt; diff -u --label rc02.js --label rc02v2.js $S/site/rc02.js $S/site/rc02v2.js > $E/rc02-to-rc02v2.diff.txt; wc -l $E/*.diff.txt; ls $E/results | wc -l
```

## 92. 12:16:03 IST · bash · Write the exact commands log for this step into the new evidence folder

```bash
python3 - <<'EOF'
import json,re,datetime
f='<session-log>'
L=open(f).read().splitlines()
start=max(n for n,l in enumerate(L) if 'Implement all four Low findings' in l and '"type":"user"' in l.replace(' ',''))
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
        elif nm=='Write':cmds.append((ts,'write file',i.get('file_path')+'\n--- content ---\n'+i.get('content',''),''))
        elif nm=='Edit':cmds.append((ts,'edit file',i.get('file_path')+'\n--- replace ---\n'+i.get('old_string','')+'\n--- with ---\n'+i.get('new_string',''),''))
        elif nm.endswith('javascript_tool'):cmds.append((ts,'browser JS (tab '+i.get('tabId','')+')',i.get('text'),''))
        elif nm.endswith('__navigate'):cmds.append((ts,'browser navigate',i.get('url'),''))
        elif nm.endswith('preview_start'):cmds.append((ts,'browser open new tab',i.get('url'),''))
        elif nm.endswith('tabs_close'):cmds.append((ts,'browser close tab',i.get('tabId'),''))
        elif nm.endswith('resize_window'):cmds.append((ts,'browser viewport',json.dumps({k:v for k,v in i.items() if k!='tabId'}),''))
        elif nm.endswith('browser_batch'):
            for a in i.get('actions',[]):
                ai=a.get('input',{})
                if a['name']=='resize_window':cmds.append((ts,'browser viewport',json.dumps({k:v for k,v in ai.items() if k!='tabId'}),''))
                elif a['name']=='navigate':cmds.append((ts,'browser navigate',ai.get('url'),''))
                elif a['name']=='javascript_tool':cmds.append((ts,'browser JS (tab '+ai.get('tabId','')+')',ai.get('text'),''))
        elif nm=='TaskStop':cmds.append((ts,'stop background task I started',i.get('task_id'),''))
        elif nm.endswith('__computer'):cmds.append((ts,'browser screenshot',i.get('action'),''))
def ist(ts):
    try:return (datetime.datetime.fromisoformat(ts.replace('Z','+00:00'))+datetime.timedelta(hours=5,minutes=30)).strftime('%H:%M:%S IST')
    except:return ''
o=['# Exact commands executed for the orphan-note Low fixes L1–L4 (14 Dec 2026)','',
'Taken from this session\'s own log, in the order they ran, from your request "Implement all four Low findings" to the moment this file was written.',
'- **bash**: terminal on this Mac.',
'- **write file / edit file**: new files written and the edits made to the new test file `rc02v2.js` (index.html was changed only by `on_fix2.py`).',
'- **browser JS**: run inside the page in the built-in browser.',
'- **browser navigate / viewport / screenshot**: browser actions.','',
'Commands marked "test run" name the test scripts they ran. Existing scripts were reused as they are.','']
for k,(ts,kind,txt,desc) in enumerate(cmds,1):
    files=[x for x in re.findall(r"'/([\w.]+\.js)'",txt or '') if x not in('runner.js','qa.js','p9b.js','audh.js')] if 'JS' in kind else []
    m=re.findall(r"/(aud[67]\.js)\?",txt or '') if 'JS' in kind else []
    files+= [x for x in m if x not in files]
    head=f'## {k}. {ist(ts)} · {kind}'+(f' · {desc}' if desc else '')+(f' · **test run: {", ".join(files)}**' if files else '')
    lang='bash' if kind=='bash' else 'js' if ('JS' in kind or kind=='edit file') else 'text'
    o+=[head,'',f'```{lang}',str(txt),'```','']
p='/Users/admin/sateesh/test-case-generator/qa-evidence-phase12/rc01-orphan-note-low-fixes/commands-executed.md'
open(p,'w',encoding='utf-8').write('\n'.join(o))
print(len(cmds),'commands;',sum('test run' in x for x in o),'test-run headings')
EOF
grep "test run:" /Users/admin/sateesh/test-case-generator/qa-evidence-phase12/rc01-orphan-note-low-fixes/commands-executed.md | cut -c1-150
```
