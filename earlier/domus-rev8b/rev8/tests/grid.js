const {ABM}=require('../src/model.js');
const R={lo:{coop:0.05,devShare:0.1,window:10,explore:0.05},hi:{coop:0.8,devShare:0.7,window:16,explore:0.3}};
const C={lo:{teach:0,fidelity:0.25,reach:0,neighbor:0.1,storage:0,infraGain:0},hi:{teach:0.5,fidelity:0.9,reach:0.4,neighbor:0.4,storage:0.3,infraGain:1}};
for(const r of ['lo','hi'])for(const c of ['lo','hi']){
 const acc={skill:[],depth:[],N:[],C:[],inn:[],cap:[]};
 for(let s=0;s<5;s++){const m=new ABM(Object.assign({seed:400+s},R[r],C[c]));m.run(1500);for(const k in acc){const v=m.tail(k,300);acc[k].push(v);}}
 const f=k=>{const a=acc[k].filter(x=>!Number.isNaN(x));const mu=a.reduce((x,y)=>x+y,0)/a.length;return mu.toFixed(2)};
 console.log('release',r,'capture',c,'skill',f('skill'),'depth',f('depth'),'N',f('N'),'C',f('C'),'inn',f('inn'),'cap',f('cap'));
}
