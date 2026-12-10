const {ABM}=require('../src/model.js');
const over=JSON.parse(process.argv[2]||'{}'); const T=+process.argv[3]||10000;
const m=new ABM(over); 
for(let i=1;i<=T;i++){m.step(); if(i%1000===0){const S=m.series;console.log(i,'N',m.tail('N',200).toFixed(0),'mult',m.tail('mult',200).toFixed(2),'depth',m.tail('depth',200).toFixed(1),'cx',m.tail('cx',200).toFixed(0),'C',m.tail('C',200).toFixed(0),'cap',m.tail('cap',200).toFixed(2));}}
