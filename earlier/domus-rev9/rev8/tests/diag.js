const {ABM}=require('../src/model.js');
const over=JSON.parse(process.argv[2]||'{}');
const m=new ABM(over); m.run(+process.argv[3]||1500);
const by={};
for(let p=0;p<m.nextP;p++){const d=m.pdepth[p];const o=by[d]||(by[d]={n:0,ext:0,life:0,cost:0,b:0,carr:0});o.n++;o.cost+=m.pc[p];o.b+=m.pb[p];
 if(m.pext[p]<0)o.ext++; else o.life+=m.pext[p]-m.pbirth[p]; if(m.pcar[p]>0)o.carr+=m.pcar[p];}
for(const d of Object.keys(by).slice(0,14)){const o=by[d];console.log('depth',d,'n',o.n,'extant',o.ext,'meanLife(dead)',(o.life/Math.max(1,o.n-o.ext)).toFixed(0),'cost',(o.cost/o.n).toFixed(1),'boost',(o.b/o.n).toFixed(2),'carriers',o.carr);}
let ss=0,nn=0;for(const b of m.bands)for(const a of b.agents){ if(a.age>=5&&a.age<a.w){ss+=m.series.slack[m.series.slack.length-1];nn++;}}
console.log('slack now',m.series.slack.slice(-50).reduce((a,b)=>a+b)/50,'tau',m.series.tau.slice(-1),'sig',m.series.sig.slice(-1),'rho',m.series.rho.slice(-1));
