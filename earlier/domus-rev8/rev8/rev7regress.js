/* rev7 regression: with every rev7 switch at its default, metrics5() (minus the added rev7 key) must equal rev6 exactly. */
const path=require('path'); const A=require('./server/rc/release-capture-abm/src/model.js').ABM; const B=require('./src/model.js').ABM;
const fs=require('fs'); const cal=JSON.parse(fs.readFileSync(path.join(__dirname,'rev5','calibration.json'))).params;
const W={world:1,gridW:10,gridH:10,maxP:60000,firstBirthLink:1,fbGap:0};
const cfgs=[{}, {devShare:0.9,dispersal:0.3}, {herit:1,fertBeta:0.5,novelRegimes:1,regimePeriod:100,redisc:1}];
const sched=[{t:150,originStart:true},{t:150,bands:'coast',bandSet:{wfLow:1.6}},{t:350,bands:'coast',bandSet:{wfLow:1}}];
let ok=true;
for(const c of cfgs){ for(const seed of [11,12]){
  const P=Object.assign({},W,cal,c,{seed});
  const a=new A(P); a.schedule=sched.map(e=>Object.assign({},e)); a.run(500);
  const b=new B(P); b.schedule=sched.map(e=>Object.assign({},e)); b.run(500);
  const ja=a.metrics5(), jb=b.metrics5(); delete jb.rev7;
  const same=JSON.stringify(ja)===JSON.stringify(jb); ok=ok&&same;
  console.log(JSON.stringify(c), 'seed',seed, same?'IDENTICAL':'DIFFERENT');
}}
console.log(ok?'REGRESSION PASS':'REGRESSION FAIL'); process.exit(ok?0:1);
