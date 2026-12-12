# Phase 11: requirement ID when an item is put back in the library = the most recent evidence:
# the record's own ID (if it is not an internal key), the last ID change in its change log, or the ID last recorded
# for it in the test runs. Evidence older than the record's last import is ignored (import may renumber IDs).
p = '/Users/admin/sateesh/test-case-generator/index.html'
s = open(p).read()
a = ("function libAttach(ids){const t=nowIso(),rr=runRids(),okRid=r=>typeof r==='string'&&/^[A-Za-z0-9][A-Za-z0-9._-]{0,23}$/.test(r)&&!LIB.items.some(x=>x.rid.toUpperCase()===r.toUpperCase()),add=ids.slice().sort().map(id=>{const it=libItemOf(id,recRead(id),t),want=!/^rk-/i.test(id)&&okRid(id)?id:rr[id]&&okRid(rr[id].rid)?rr[id].rid:'';LIB.items.push(it);if(want)it.rid=want;return it});")
b = ("function ridGuess(id,d,rr){let best=null,imp=0;const put=(r,at)=>{if(typeof r==='string'&&r&&(!best||at>=best.at))best={rid:r,at}};if(!/^rk-/i.test(id))put(id,0);(d&&Array.isArray(d.chg)?d.chg:[]).forEach(c=>{if(!c)return;if(c.kind==='id')put(c.new,+c.at||0);if(c.kind==='import')imp=Math.max(imp,+c.at||0)});if(rr[id])put(rr[id].rid,rr[id].at);return best&&best.at>=imp?best.rid:''} "
     "function libAttach(ids){const t=nowIso(),rr=runRids(),okRid=r=>typeof r==='string'&&/^[A-Za-z0-9][A-Za-z0-9._-]{0,23}$/.test(r)&&!LIB.items.some(x=>x.rid.toUpperCase()===r.toUpperCase()),add=ids.slice().sort().map(id=>{const d=recRead(id),it=libItemOf(id,d,t),g=ridGuess(id,d,rr),want=okRid(g)?g:'';LIB.items.push(it);if(want)it.rid=want;return it});")
assert s.count(a) == 1, s.count(a)
s = s.replace(a, b)
open(p, 'w').write(s)
print('libAttach patched (ridGuess)')
