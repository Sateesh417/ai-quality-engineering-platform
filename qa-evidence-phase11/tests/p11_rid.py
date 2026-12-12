# Phase 11: when a requirement is put back in the library, reuse the requirement ID last recorded for it in the test runs.
p = '/Users/admin/sateesh/test-case-generator/index.html'
s = open(p).read()
a = "function libAttach(ids){const t=nowIso(),add=ids.slice().sort().map(id=>{const it=libItemOf(id,recRead(id),t),own=!/^rk-/i.test(id)&&/^[A-Za-z0-9][A-Za-z0-9._-]{0,23}$/.test(id)&&!LIB.items.some(x=>x.rid.toUpperCase()===id.toUpperCase());LIB.items.push(it);if(own)it.rid=id;return it});"
b = ("function runRids(){const m={};try{const d=JSON.parse(lsGet(XKEY)||'null');if(d&&Array.isArray(d.runs)&&Array.isArray(d.ex)){const put=(rec,rid,at)=>{if(rec&&typeof rid==='string'&&rid&&(!m[rec]||at>=m[rec].at))m[rec]={rid,at}};d.runs.forEach(r=>(Array.isArray(r&&r.items)?r.items:[]).forEach(i=>i&&put(i.rec,i.rid,Date.parse(i.added)||0)));d.ex.forEach(e=>e&&put(e.rec,e.rid,+e.at||0))}}catch(e){}return m} "
     "function libAttach(ids){const t=nowIso(),rr=runRids(),okRid=r=>typeof r==='string'&&/^[A-Za-z0-9][A-Za-z0-9._-]{0,23}$/.test(r)&&!LIB.items.some(x=>x.rid.toUpperCase()===r.toUpperCase()),add=ids.slice().sort().map(id=>{const it=libItemOf(id,recRead(id),t),want=!/^rk-/i.test(id)&&okRid(id)?id:rr[id]&&okRid(rr[id].rid)?rr[id].rid:'';LIB.items.push(it);if(want)it.rid=want;return it});")
assert s.count(a) == 1, s.count(a)
s = s.replace(a, b)
open(p, 'w').write(s)
print('libAttach patched')
