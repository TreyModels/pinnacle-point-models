const fs=require('fs');
const base='./server/rev8/results/rev9';
let bad=0;
for (const f of ['rev9.jsonl','mc9.jsonl']) {
  const txt=fs.readFileSync(base+'/'+f,'utf8').trim();
  const lines=txt?txt.split('\n'):[];
  const rows=[];
  for (const l of lines) { try { rows.push(JSON.parse(l)); } catch(e) { bad++; console.log('BAD JSON',f,e.message); } }
  const err=rows.filter(r=>r.error); bad+=err.length;
  console.log(f,'rows='+rows.length,'errors='+err.length);
}
const d=JSON.parse(fs.readFileSync(base+'/mc_draws.json','utf8'));
console.log('mc_draws='+d.length, 'params_in_draw='+Object.keys(d[0]).length);
for (const md of ['RESULTS_rev9.md','RESULTS_mc9.md']) {
  const p=base+'/'+md; const ok=fs.existsSync(p); const n=ok?fs.readFileSync(p,'utf8').length:0;
  console.log(md, ok?'present':'MISSING', n+' bytes'); if(!ok) bad++;
}
process.exit(bad?1:0);
