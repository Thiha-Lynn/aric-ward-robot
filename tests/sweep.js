"use strict";
// Deterministic parameter grid. Cases are coverage, not statistical samples.
const {Run,DT,jobs,stations,position,PIN}=require("../simulation");
const {MockLift}=require("../lift");
const assert=require("node:assert/strict");
const fs=require("node:fs"),path=require("node:path");
const out=path.join(__dirname,"../reports");
function execute(i,speed,closure,delay,liftWait,pedestrian) {
  const lift=new MockLift();
  const reserve=lift.reserve.bind(lift);
  lift.reserve=(...args)=>{const b=reserve(...args);lift.ready+=liftWait;return b;};
  const r=new Run(i,{speed,lift});r.setFault("closure",closure);
  assert.ok(r.dispatch());
  let atRest=0,thermalPeak=null,peakSpeed=0;
  for(let k=0;k<24000&&!r.atDock&&!r.alert;k++){
    if(pedestrian && k===20)r.setFault("person",true);
    if(pedestrian && k===20+pedestrian*20)r.setFault("person",false);
    if(["load","receive","close"].includes(r.phase)){
      if(++atRest>delay/DT) {
        atRest=0;
        if(r.phase==="load")assert.ok(r.lock());
        else if(r.phase==="receive")assert.ok(r.receive(PIN));
        else assert.ok(r.close());
      }
    }
    const floor=r.floor,phase=r.phase;
    r.tick();
    if(r.floor!==floor)assert.ok(phase==="ride"&&r.phase==="exit");
    if(r.speed>0)assert.ok(r.locked&&!r.halted);
    if(r.loaded)assert.ok(r.locked);
    if(r.temp!==null)thermalPeak=Math.max(thermalPeak,r.temp);
    peakSpeed=Math.max(peakSpeed,r.speed);
    if(r.hold)assert.equal(r.speed,0);
  }
  assert.equal(r.phase,"complete",JSON.stringify(r.events));
  assert.ok(r.delivered&&r.locked);assert.equal(r.floor,1);assert.deepEqual(r.pos,position("dock"));
  assert.equal(r.crossings,stations[r.job.from][0]===2||stations[r.job.to][0]===2?2:0);
  assert.ok(peakSpeed<=speed);
  assert.ok(!r.job.cold || thermalPeak<=8);
  return [r.job.from,r.job.to,speed,+closure,delay,liftWait,pedestrian,r.receipt,r.elapsed,+r.total.toFixed(2),r.crossings,thermalPeak?.toFixed(3)??""];
}
const rows=[];
for(let i=0;i<jobs.length;i++)
 for(const speed of [.25,.40,.55])
 for(const closure of [false,true])
 for(const delay of [0,5,15,30])
 for(const liftWait of [0,10,25])
 for(const pedestrian of [0,5,20])
   rows.push(execute(i,speed,closure,delay,liftWait,pedestrian));
const summary=jobs.map((j,i)=>{
  const cases=rows.filter(r=>r[0]===j.from&&r[1]===j.to);
  function stats(k){
    const s=cases.map(r=>r[k]).sort((a,b)=>a-b);
    return {min:s[0],median:+((s[s.length/2-1]+s[s.length/2])/2).toFixed(2),p95:s[Math.ceil(.95*s.length)-1],max:s.at(-1)};
  }
  return {route:j.from+" → "+j.to,cases:cases.length,receiptSeconds:stats(7),dockSeconds:stats(8),baseline:execute(i,.55,false,0,0,0).slice(7)};
});
fs.writeFileSync(path.join(out,"missions.csv"),["from,to,speed_mps,aisle_closed,each_staff_delay_s,extra_per_lift_s,person_s,receipt_s,docked_s,meters,lift_count,peak_c",...rows.map(r=>r.join(","))].join("\n")+"\n");
fs.writeFileSync(path.join(out,"summary.json"),JSON.stringify({completed:rows.length,summary},null,2)+"\n");
console.table(summary.map(r=>({route:r.route,count:r.cases,...r.receiptSeconds})));
