const {ABM}=require('../src/model.js');
const S={
msa:{p:{climateVar:1.0,refugiaShare:0.17,refugiaRichness:2.6,poorRichness:0.7,storage:0.1},T:4000,sched:[{t:2000,set:{climateVar:1.7}},{t:3000,set:{climateVar:1.0}}]},
tas:{p:{},T:4500,sched:[{t:2000,isolate:1,crash:0.9},{t:3200,restore:true}]},
kanzi:{p:{coop:0.9,devShare:0.7,window:16,explore:0.5,teach:0,fidelity:0.3,reach:0,neighbor:0.1,storage:0,infraGain:0},T:2500},
};
const name=process.argv[2]; const sc=S[name];
for(const seed of [5,6,7]){ const m=new ABM(Object.assign({seed},sc.p)); m.schedule=(sc.sched||[]).map(x=>Object.assign({},x));
let line=[];
for(let i=1;i<=sc.T;i++){m.step(); if(i%500===0){const f=(k)=>m.tail(k,60);line.push(`${i}:N${f('N').toFixed(0)} sk${f('skill').toFixed(2)} d${f('depth').toFixed(0)} C${f('C').toFixed(0)} cap${f('cap').toFixed(2)} in${f('inn').toFixed(2)}`);}}
console.log('seed',seed);console.log(line.join('\n'));}
