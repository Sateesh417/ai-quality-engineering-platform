// Phase 10 stage M2: run after a page reload that follows stage M.
(async()=>{P.res=[];P.stage='P10-M2-reload';const a=JSON.parse(sessionStorage.getItem('p10mig')),b=P.snap();
await P.t('P10-MIG-10','Data migration','Reload after migration changes nothing','Workspace right after P10-MIG-01..09','Every tcg.* key identical after a reload (migration runs once)',()=>{const d=Object.keys({...a,...b}).filter(k=>a[k]!==b[k]);return{ok:!d.length,act:d.length?'Changed keys: '+d.join(', '):`${Object.keys(b).length} keys identical after reload`}});
return await P.save()})()
