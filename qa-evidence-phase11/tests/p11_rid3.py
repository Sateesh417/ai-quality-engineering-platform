# Phase 11: new requirement IDs given during a rebuild start after every RQ- number still visible
# in the damaged index text, its "next" counter and the test runs, so an ID shown in execution history is not reused.
p = '/Users/admin/sateesh/test-case-generator/index.html'
s = open(p).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90])
    s = s.replace(a, b)
rep("function runRids(){const m={};try{const d=JSON.parse(lsGet(XKEY)||'null');if(d&&Array.isArray(d.runs)&&Array.isArray(d.ex)){const put=(rec,rid,at)=>{if(rec&&typeof rid==='string'&&rid&&(!m[rec]||at>=m[rec].at))m[rec]={rid,at}};",
    "function runRids(){const m={};let top=1;try{const d=JSON.parse(lsGet(XKEY)||'null');if(d&&Array.isArray(d.runs)&&Array.isArray(d.ex)){const put=(rec,rid,at)=>{if(typeof rid==='string')top=Math.max(top,ridNum(rid)+1);if(rec&&typeof rid==='string'&&rid&&(!m[rec]||at>=m[rec].at))m[rec]={rid,at}};")
rep("d.ex.forEach(e=>e&&put(e.rec,e.rid,+e.at||0))}}catch(e){}return m} ",
    "d.ex.forEach(e=>e&&put(e.rec,e.rid,+e.at||0))}}catch(e){}return{by:m,top}} ")
rep("if(rr[id])put(rr[id].rid,rr[id].at);return best&&best.at>=imp?best.rid:''}",
    "if(rr.by[id])put(rr.by[id].rid,rr.by[id].at);return best&&best.at>=imp?best.rid:''}")
rep("LIB.next=Math.max(LIB.next||1,...LIB.items.map(x=>ridNum(x.rid)+1));LIB.items.forEach(x=>{if(!x.rid)x.rid=nextRid()});LIB.gid=0;",
    "LIB.next=Math.max(LIB.next||1,rr.top,...LIB.items.map(x=>ridNum(x.rid)+1));LIB.items.forEach(x=>{if(!x.rid)x.rid=nextRid()});LIB.gid=0;")
rep("const f=/\"fseq\":(\\d{1,7})/.exec(raw);if(f)m0.fseq=+f[1];return{sv:out,m0}}",
    "const f=/\"fseq\":(\\d{1,7})/.exec(raw);if(f)m0.fseq=+f[1];const nx=/\"next\":(\\d{1,7})/.exec(raw);m0.next=nx?+nx[1]:1;const rq=/\"rid\":\"RQ-(\\d{1,7})\"/gi;let r;while((r=rq.exec(raw)))m0.next=Math.max(m0.next,+r[1]+1);return{sv:out,m0}}")
rep("LIB=libFrom({v:2,active:m0.active||'',next:1,items:keep,",
    "LIB=libFrom({v:2,active:m0.active||'',next:m0.next||1,items:keep,")
open(p, 'w').write(s)
print('patched')
