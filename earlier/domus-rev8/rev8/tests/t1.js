const {ABM}=require('../src/model.js');
const over=JSON.parse(process.argv[2]||'{}');
const T=+process.argv[3]||2000;
const m=new ABM(over);
const t0=Date.now();
for(let i=1;i<=T;i++){m.step(); if(i%200===0){const S=m.series;const k=S.t.length-1;
console.log(i,'N',S.N[k],'C',S.C[k],'car',S.Ccar[k],'st',S.Cst[k],'cx',S.cx[k].toFixed(0),'dep',S.depth[k],'cap',(S.cap[k]).toFixed?S.cap[k].toFixed(2):S.cap[k],'dcc',S.dcc[k].toFixed(2),'slack',S.slack[k].toFixed(2),'mult',S.mult[k].toFixed(2),'inn',S.inn[k].toFixed(1),'red',S.red[k].toFixed(1),'rep',S.rep[k].toFixed(1),'phi',S.phi[k].toFixed(2),'adol',(+S.adol[k]).toFixed(2));}}
console.log('ms/tick',(Date.now()-t0)/T);
