# Orphan-case note in Reports, "This requirement" scope (approved UI-only fix, 14 Dec 2026).
# repData(): the single-requirement coverage section gets a warning text `w`, only when the analysis has orphan cases
#            (A.unlinked, already computed by analyze()). Columns, rows, titles and the existing note `n` are unchanged.
# renderRep(): draws `w` under the section note with the existing .cwarn style, escaped with esc().
# repDsv() (Copy for Excel / CSV) writes titles, columns and rows only, so exports do not change.
p = '/Users/admin/sateesh/test-case-generator/index.html'
s = open(p, encoding='utf-8').read()
a = "One row per requirement line.`,cols:['Req ID','Requirement','Cases',"
b = ("One row per requirement line.`,w:(()=>{const u=units[0],o=u.a.unlinked,k=o.length,n=u.d.cases.length;"
     "return k?`${k} of ${n} case${n===1?'':'s'} in scope ${k===1?'is':'are'} not linked to any requirement line "
     "(orphan case${k===1?'':'s'}): ${o.slice(0,10).map(c=>c.id).join(', ')}${k>10?` and ${k-10} more`:''}. "
     "${k===1?'It is':'They are'} counted in Test case distribution and Execution summary, but not in this table. "
     "Review and link ${k===1?'it':'them'} in Traceability → Orphan cases.`:''})(),cols:['Req ID','Requirement','Cases',")
assert s.count(a) == 1, s.count(a)
s = s.replace(a, b)
a = "${s.n?`<p class=\"hint\">${esc(s.n)}</p>`:''}${s.rows.length?"
b = "${s.n?`<p class=\"hint\">${esc(s.n)}</p>`:''}${s.w?`<p class=\"cwarn\" role=\"note\">${esc(s.w)}</p>`:''}${s.rows.length?"
assert s.count(a) == 1, s.count(a)
s = s.replace(a, b)
open(p, 'w', encoding='utf-8').write(s)
print('orphan note applied')
