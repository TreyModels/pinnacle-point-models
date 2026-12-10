const {ABM}=require('../src/model.js');
const param=process.argv[2], vals=JSON.parse(process.argv[3]), series=JSON.parse(process.argv[4]), keys=JSON.parse(process.argv[5]);
const T=+process.argv[6]||1500, reps=+process.argv[7]||3;
for(const [label,ov] of Object.entries(series)){
  console.log('--',label,ov); console.log(param,keys.join('\t'));
  for(const v of vals){ const acc=keys.map(()=>0);
    for(let r=0;r<reps;r++){const m=new ABM(Object.assign({seed:300+r},ov,{[param]:v}));m.run(T);keys.forEach((k,i)=>acc[i]+=m.tail(k,300));}
    console.log(v,acc.map(x=>(x/reps).toFixed(2)).join('\t'));}
}
