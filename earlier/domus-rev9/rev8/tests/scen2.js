const {ABM}=require('../src/model.js');
const S={
msa:{p:{climateVar:1.3,refugiaShare:0.17,refugiaRichness:2.6,poorRichness:0.7,storage:0.1},T:4000,sched:[{t:2000,set:{climateVar:2.2},label:'Climate destabilises'},{t:3000,set:{climateVar:1.0},label:'Climate settles'}]},
tas:{p:{},T:4500,sched:[{t:2000,isolate:1,crash:0.7},{t:3200,restore:true}]},
kanzi:{p:{coop:0.9,devShare:0.9,window:18,explore:0.6,teach:0,fidelity:0.12,reach:0,neighbor:0.1,storage:0,infraGain:0},T:2500},
hol:{p:{storage:0.6,teach:0.5,infraGain:2,G:2},T:3000,sched:[{t:1500,crash:0.85}]},
};
const name=process.argv[2]; const sc=S[name];
for(const seed of [5,6]){ const m=new ABM(Object.assign({seed},sc.p)); m.schedule=(sc.sched||[]).map(x=>Object.assign({},x));
console.log('seed',seed);
for(let i=1;i<=sc.T;i++){m.step(); if(i%250===0){const f=(k)=>m.tail(k,60);console.log(i,'N',f('N').toFixed(0),'skill',f('skill').toFixed(2),'depth',f('depth').toFixed(0),'C',f('C').toFixed(0),'cap',f('cap').toFixed(2),'inn',f('inn').toFixed(2),'ext',f('ext').toFixed(2));}}}
