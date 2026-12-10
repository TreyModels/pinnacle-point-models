const {ABM}=require('../src/model.js');
const param=process.argv[2], vals=JSON.parse(process.argv[3]), base=JSON.parse(process.argv[4]||'{}');
const T=+process.argv[5]||1500, reps=+process.argv[6]||3;
const keys=['N','cx','depth','mult','cap','slack','inn','C','rep'];
console.log(param, keys.join('\t'));
for(const v of vals){
  const acc=keys.map(()=>0);
  for(let r=0;r<reps;r++){
    const m=new ABM(Object.assign({seed:100+r},base,{[param]:v})); m.run(T);
    keys.forEach((k,i)=>acc[i]+=m.tail(k,300));
  }
  console.log(v, acc.map(x=>(x/reps).toFixed(2)).join('\t'));
}
