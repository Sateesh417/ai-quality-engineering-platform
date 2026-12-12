# Phase 11: give the reason in Execution save-failure messages while the run store is held.
p = '/Users/admin/sateesh/test-case-generator/index.html'
s = open(p).read()
a = "${ok?'':' It could not be saved in this browser.'}"
assert s.count(a) == 2, s.count(a)
s = s.replace(a, "${ok?'':runsHold?\" It is not saved yet, because the saved test runs couldn't be read: choose an option above.\":' It could not be saved in this browser.'}")
a = "it could not be saved in this browser because storage is ${xTab?'locked by another tab':STORE?'full':'blocked'}"
assert s.count(a) == 1
s = s.replace(a, "it could not be saved in this browser because ${runsHold?\"the saved test runs couldn't be read (choose an option above)\":`storage is ${xTab?'locked by another tab':STORE?'full':'blocked'}`}")
open(p, 'w').write(s)
print('index.html patched')
