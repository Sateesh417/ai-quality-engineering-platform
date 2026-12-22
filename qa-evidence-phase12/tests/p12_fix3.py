# The confirmation dialog (#cfm) opened from the restore dialog was painted under it: both are .modal with the same
# z-index, and #rsm came later in the page. Move the restore dialog's markup to just before #cfm, so the confirmation
# is on top. Nothing else changes.
p = '/Users/admin/sateesh/test-case-generator/index.html'
s = open(p).read()
i = s.index('<div id="rsm" class="modal" hidden>')
j = s.index('</div></div></div>\n', i) + len('</div></div></div>\n')
block = s[i:j]
assert block.count('<div') == block.count('</div>') and 'id="rs-go"' in block, block[-200:]
s = s[:i] + s[j:]
a = '<div id="cfm" class="modal" hidden>'
assert s.count(a) == 1
s = s.replace(a, block + a)
open(p, 'w').write(s)
print('restore dialog moved before the confirmation dialog;', len(block), 'chars')
