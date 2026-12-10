const {ABM,DEFAULTS}=require('../src/model.js');
const base={infraGain:3,storage:0,teach:0,reach:0.02,neighbor:0.2};
for(const K0 of [12,19,28]){
  const rows=[];
  for(let s=0;s<4;s++){const m=new ABM(Object.assign({},base,{K0,seed:1000+s*7}));const out=[];for(let i=1;i<=9600;i++){m.step();if(i%1200===0)out.push(m.tail('skill',150));}rows.push(out);}
  console.log('K0',K0,'skill by t=1200..9600',rows[0].map((_,j)=>(rows.reduce((a,r)=>a+r[j],0)/rows.length).toFixed(2)).join(' '));
}
