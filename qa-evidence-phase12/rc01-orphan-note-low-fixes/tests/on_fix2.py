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
