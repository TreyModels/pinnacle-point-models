const {ABM}=require('../src/model.js');
const S={
base:{p:{}, T:3000},
ape:{p:{coop:0.05,devShare:0.1,window:10,explore:0.05,teach:0,fidelity:0.5,reach:0,neighbor:0.15,storage:0,infraGain:0},T:3000},
kanzi:{p:{coop:0.9,devShare:0.9,window:18,explore:0.6,teach:0,fidelity:0.4,reach:0,neighbor:0.1,storage:0,infraGain:0},T:3000},
capnorel:{p:{coop:0.05,devShare:0.1,window:10,explore:0.1,teach:0.6,fidelity:0.95,reach:0.5,storage:0.5},T:3000},
stair:{p:{coop:0.05,devShare:0.1,window:10,explore:0.05,teach:0,fidelity:0.5,reach:0,neighbor:0.15,storage:0,infraGain:0},T:4000,sched:[
 {t:500,set:{coop:0.6,devShare:0.5,window:16}},
 {t:1200,set:{fireCook:0.15,fireSocial:0.6}},
 {t:1900,set:{storage:0.25,teach:0.4,infraGain:1}},
 {t:2600,set:{reach:0.5,neighbor:0.4,fidelity:0.85}},
 {t:3300,set:{explore:0.45,adultExplore:0.05}}]},
tas:{p:{},T:4000,sched:[{t:2000,isolate:2},{t:3000,restore:true}]},
crash:{p:{},T:4000,sched:[{t:2000,crash:0.9}]},
nean:{p:{nBands:8,K0:30,reach:0.02,neighbor:0.15,storage:0.05,teach:0.15,fidelity:0.7,coop:0.5,devShare:0.5,window:14,infraGain:0.5},T:3000},
};
const name=process.argv[2]; const sc=S[name]; const m=new ABM(Object.assign({seed:+process.argv[3]||5},sc.p)); m.schedule=(sc.sched||[]).map(x=>Object.assign({},x));
for(let i=1;i<=sc.T;i++){m.step(); if(i%250===0){const f=(k)=>m.tail(k,100);console.log(i,'N',f('N').toFixed(0),'mult',f('mult').toFixed(2),'depth',f('depth').toFixed(0),'cx',f('cx').toFixed(0),'C',f('C').toFixed(0),'cap',f('cap').toFixed(2),'inn',(f('inn')/100).toFixed(2),'slack',f('slack').toFixed(2),'red',f('red').toFixed(1),'links',f('links').toFixed(1));}}
