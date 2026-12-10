const {ABM}=require('../src/model.js');
const param=process.argv[2], vals=JSON.parse(process.argv[3]), base=JSON.parse(process.argv[4]||'{}');
const L=+process.argv[5]||600, reps=+process.argv[6]||3, init=process.argv[7]?JSON.parse(process.argv[7]):null;
const up=[],down=[];
for(let r=0;r<reps;r++){
  const m=new ABM(Object.assign({seed:200+r},base,{[param]:init!==null?init:vals[0]}));
  if(init!==null){ /* burn-in at init */ m.run(L*2); }
  const U=[],D=[];
  for(const v of vals){ m.setParam(param,v); m.run(L); U.push([m.tail('cx',150),m.tail('mult',150),m.tail('N',150)]); }
  for(const v of vals.slice().reverse()){ m.setParam(param,v); m.run(L); D.unshift([m.tail('cx',150),m.tail('mult',150),m.tail('N',150)]); }
  up.push(U);down.push(D);
}
console.log(param,'up cx/mult/N   |   down cx/mult/N');
vals.forEach((v,i)=>{const f=(A,j)=>(A.reduce((s,x)=>s+x[i][j],0)/reps);
 console.log(v,'|',f(up,0).toFixed(0),f(up,1).toFixed(2),f(up,2).toFixed(0),'|',f(down,0).toFixed(0),f(down,1).toFixed(2),f(down,2).toFixed(0));});
