# Restore rollback: try to write back every key even if one write fails (every() stopped at the first failure).
p = '/Users/admin/sateesh/test-case-generator/index.html'
s = open(p).read()
a = "if(done)return{ok:true};wsKeys().forEach(k=>lsDel(k));const back=Object.entries(old).every(([k,v])=>lsSet(k,v));"
b = "if(done)return{ok:true};wsKeys().forEach(k=>lsDel(k));const back=Object.entries(old).map(([k,v])=>lsSet(k,v)).every(Boolean);"
assert s.count(a) == 1
s = s.replace(a, b)
open(p, 'w').write(s)
print('rollback fixed')
