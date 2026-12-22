# PRE-01: the app did not start when the URL ended in #rep.
# start() calls setView(location.hash) before the first render(); for "rep", setView calls renderRep() -> repData(),
# which reads the analysis A (A.R, A.byReq, and rstat()'s default parameter a=A) while A is still null, because A is
# first set by render(). The TypeError stops start() before render(), libWrite() and paintWs().
# Fix: repData() computes the analysis when it is not there yet, as side() already does. When A exists (every case
# except this start-up path) nothing changes; render() runs right after setView() and sets A again.
p = '/Users/admin/sateesh/test-case-generator/index.html'
s = open(p).read()
a = "function repData(){const all=$('#rp-scope').value==='all',"
b = "function repData(){if(!A)A=analyze();const all=$('#rp-scope').value==='all',"
assert s.count(a) == 1, s.count(a)
s = s.replace(a, b)
open(p, 'w').write(s)
print('PRE-01 fix applied')
