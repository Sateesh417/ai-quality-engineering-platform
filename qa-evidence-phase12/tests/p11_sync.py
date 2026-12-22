# Copy the project app into the test site and rebuild the test pages (app + one-line preamble at character 39).
import shutil
SITE = '/private/tmp/claude-501/s/<session-id>/scratchpad/site/'
shutil.copyfile('/Users/admin/sateesh/test-case-generator/index.html', SITE + 'index.html')
t = open(SITE + 'index.html').read()
for n in ['cap.html', 'nostore.html', 'quota.html', 'quota2.html']:
    old = open(SITE + n).read()
    i = old.find('</script>', 39) + 9
    pre = old[39:i]
    assert pre.startswith('<script>') and pre.count('<script>') == 1, n
    open(SITE + n, 'w').write(t[:39] + pre + t[39:])
    print(n, 'rebuilt, preamble', len(pre), 'chars')
