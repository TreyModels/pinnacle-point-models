const {ABM,DEFAULTS,makeJob}=require('../src/model.js');
const RCX=require('../src/exp_logic.js'); const exp=RCX.EXPS.find(e=>e.id==='threshold');
const dn=[],ct=[],upl=[];
for(let ri=0;ri<10;ri++){
  const seed=1000+ri*7;
  let g=makeJob({kind:'ramp',params:Object.assign({},DEFAULTS,exp.base),param:exp.param,levels:exp.levels,L:exp.L,seed});let r;while(!(r=g.next()).done);
  dn.push(r.value.down[0].skill); upl.push(r.value.up[0].skill);
  g=makeJob({kind:'sweep',params:Object.assign({},DEFAULTS,exp.base,{K0:12}),ticks:9600,tail:150,seed});while(!(r=g.next()).done);ct.push(r.value.skill);
}
console.log('up@12  ',upl.map(x=>x.toFixed(2)).join(' '));
console.log('down@12',dn.map(x=>x.toFixed(2)).join(' '));
console.log('ctrl@12',ct.map(x=>x.toFixed(2)).join(' '));
