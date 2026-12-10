const {ABM}=require("../src/model.js");
const REL={lo:{coop:0.05,devShare:0.1,window:10,explore:0.05},hi:{coop:0.8,devShare:0.7,window:16,explore:0.3}};
const CAP={lo:{teach:0,fidelity:0.25,reach:0,neighbor:0.1,storage:0,infraGain:0},hi:{teach:0.5,fidelity:0.9,reach:0.4,neighbor:0.4,storage:0.3,infraGain:1}};
const variants={default:{},lowRecomb:{recomb:0.2},lowPayoff:{payoff:1.0},noConform:{conform:0}};
const T=1500,seeds=[1001,1008,1015,1022];
for(const [vn,vo] of Object.entries(variants)){
  const res={};
  for(const r of ['lo','hi'])for(const c of ['lo','hi']){
    const v=[];for(const s of seeds){const m=new ABM(Object.assign({},REL[r],CAP[c],vo,{seed:s}));m.run(T);v.push(m.tail('skill',300));}
    res[r+c]=v.reduce((a,b)=>a+b,0)/v.length;}
  const L=x=>Math.log(Math.max(x,1e-3));
  const addInt=res.hihi-res.hilo-res.lohi+res.lolo, logInt=L(res.hihi)-L(res.hilo)-L(res.lohi)+L(res.lolo);
  console.log(vn,'neither',res.lolo.toFixed(3),'rel',res.hilo.toFixed(3),'cap',res.lohi.toFixed(3),'both',res.hihi.toFixed(3),'addInt',addInt.toFixed(2),'logInt',logInt.toFixed(2));
}
