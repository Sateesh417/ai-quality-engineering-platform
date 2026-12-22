# Restore: number new requirement IDs after the highest RQ-n in the backup (requirements, run items and results),
# as the library import already does, so an ID that is missing from the backup (deleted earlier) is not given again.
p = '/Users/admin/sateesh/test-case-generator/index.html'
s = open(p).read()
a = "next:1,seq:{},fseq:0,gid:0,items}"
b = "next:[...p.items.map(x=>x.id),...p.runs.runs.flatMap(r=>r.items.map(i=>i.rid)),...p.runs.ex.map(e=>e.rid)].reduce((m,r)=>Math.max(m,ridNum(r)+1),1),seq:{},fseq:0,gid:0,items}"
assert s.count(a) == 1
s = s.replace(a, b)
open(p, 'w').write(s)
print('restore numbers new requirement IDs after the highest in the backup')
