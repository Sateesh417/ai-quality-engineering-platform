# After a restore or undo, start() shows Reports before render() has analysed the restored data,
# so render Reports (and Execution) again afterwards, as the library import already does.
p = '/Users/admin/sateesh/test-case-generator/index.html'
s = open(p).read()
a = "cache.clear();OIDS=null;start({})}"
b = "cache.clear();OIDS=null;start({});if(view==='exec')renderEx();if(view==='rep')renderRep()}"
assert s.count(a) == 1
s = s.replace(a, b)
open(p, 'w').write(s)
print('re-render after restore added')
