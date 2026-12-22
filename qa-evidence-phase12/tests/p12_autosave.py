# Phase 12 part 1: visible auto-save indicator next to "Add a case". Storage behaviour unchanged:
# the indicator only reports the result of the existing save().
p = '/Users/admin/sateesh/test-case-generator/index.html'
s = open(p).read()
def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:100])
    s = s.replace(a, b)

# CSS
rep(".badn{display:flex;flex-wrap:wrap;gap:8px;align-items:center}",
    ".badn{display:flex;flex-wrap:wrap;gap:8px;align-items:center}\n.asv{font-size:13px;color:var(--mute)}")
# markup: in the Test cases toolbar, before "Add more cases" / "Add a case"
rep('<button id="more" class="btn ghost sm" type="button">Add more cases</button>',
    '<span id="asv" class="asv" role="status" aria-live="polite">Auto-save enabled</span>\n<button id="more" class="btn ghost sm" type="button">Add more cases</button>')
# helpers
rep("let xTab=false;",
    "let xTab=false;\n"
    "let asvT=0;const asvSet=(t,k)=>{const el=$('#asv');if(!el)return;el.dataset.k=k||'';if(el.textContent!==t)el.textContent=t},"
    "asvSaved=ok=>{clearTimeout(asvT);if(!ok)return;asvSet('Auto-save enabled · Saving...');asvT=setTimeout(()=>{if(!saveErr&&!xTab)asvSet('Auto-save enabled · All changes saved')},500)};")
# save(): report each write (draft branch and library branch)
rep("saveErr=!STORE?'off':ok?'':'full';if(ok)lastJson=j;quiet=false;paintWs();return}",
    "saveErr=!STORE?'off':ok?'':'full';if(ok)lastJson=j;quiet=false;asvSaved(ok&&STORE);paintWs();return}")
rep("saveErr=!STORE?'off':ok?'':'full';if(ok)lastJson=jj;paintWs()};",
    "saveErr=!STORE?'off':ok?'':'full';if(ok)lastJson=jj;asvSaved(ok&&STORE);paintWs()};")
# paintWs(): the same error the header shows (storage full, storage blocked, another tab)
rep(":'';\nif(!$('#libp').hidden)renderLib()}",
    ":'';\nif(sv.dataset.k==='err'){clearTimeout(asvT);asvSet(sv.textContent,'err')}else if($('#asv').dataset.k==='err')asvSet('Auto-save enabled');\nif(!$('#libp').hidden)renderLib()}")
open(p, 'w').write(s)
print('auto-save indicator patched')
