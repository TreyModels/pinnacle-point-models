const {ABM,DEFAULTS,makeJob}=require('../src/model.js');
const RCX=require('../src/exp_logic.js');
const ids=process.argv[2]?process.argv[2].split(','):RCX.EXPS.map(e=>e.id);
const ticks=+process.argv[3]||1500, reps=+process.argv[4]||3;
for(const exp of RCX.EXPS.filter(e=>ids.includes(e.id))){
  const t0=Date.now();
  const {specs,meta}=RCX.buildSpecs(exp,DEFAULTS,ticks,reps);
  const results=specs.map(sp=>{const g=makeJob(Object.assign({},sp));let r;while(!(r=g.next()).done);return r.value;});
  const data=RCX.aggregate(exp,meta,results);
  const v=RCX.verdict(exp,data);
  console.log('==',exp.id,((Date.now()-t0)/1000).toFixed(1)+'s',v.cls,v.head);console.log(v.text);
  if(exp.kind==='sweep'){for(const S of data){console.log(' ',S.name);for(const k of exp.metrics.concat(exp.id==='adol'?['adolPop']:[])){console.log('   ',k,S.stat[k].mean.map(x=>x==null?'-':x.toFixed(2)).join(' '));} if(exp.xMetric)console.log('    N',S.stat.N.mean.map(x=>x.toFixed(0)).join(' '));}}
  if(exp.kind==='ramp'){for(const k of exp.metrics){console.log('   up',k,data.stat[k].up.mean.map(x=>x.toFixed(2)).join(' '));console.log('   dn',k,data.stat[k].down.mean.map(x=>x.toFixed(2)).join(' '));}}
}
