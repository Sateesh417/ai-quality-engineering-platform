// Phase 10 stage N2: after a reload that follows stage N.
(async()=>{P.res=[];P.stage='P10-N2-reload';
await P.t('P10-FLD-21','Requirement fields','A draft with only a title survives a reload','Title typed in a new draft, page reloaded without saving','The draft comes back with its title; nothing is added to the library',()=>({ok:T.$('#ws-id').textContent==='Draft'&&T.$('#rtitle').value==='Only a title, never saved'&&T.scratch()?.title==='Only a title, never saved',act:`ws=${T.$('#ws-id').textContent}; title field="${T.$('#rtitle').value}"; scratch title="${T.scratch()?.title}"`}));
return await P.save()})()
