const {ABM}=require('../src/model.js');
const base=JSON.parse(process.argv[2]||'{}'); const ev=JSON.parse(process.argv[3]);
for(let seed=1;seed<=4;seed++){
 const m=new ABM(Object.assign({seed},base)); m.run(2000);
 const pre={N:m.tail('N',100),mult:m.tail('mult',100),depth:m.tail('depth',100),C:m.tail('C',100)};
 if(ev.crash)m.crash(ev.crash); if(ev.isolate)m.isolate(ev.isolate);
 const out=[];
 for(let k=0;k<5;k++){m.run(150);out.push(`${m.tail('N',20).toFixed(0)}/${m.tail('mult',20).toFixed(2)}/${m.tail('depth',20).toFixed(0)}/${m.tail('C',20).toFixed(0)}`);}
 m.run(1000); out.push('t+1750:'+`${m.tail('N',100).toFixed(0)}/${m.tail('mult',100).toFixed(2)}/${m.tail('depth',100).toFixed(0)}/${m.tail('C',100).toFixed(0)}`);
 console.log('seed',seed,'pre',JSON.stringify(Object.fromEntries(Object.entries(pre).map(([k,v])=>[k,+v.toFixed(2)]))),'post N/mult/depth/C:',out.join(' '));
}
