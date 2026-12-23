"use strict";
const test=require("node:test"), assert=require("node:assert/strict");
const {Run,DT,jobs,PIN,position,route,stations}=require("../simulation");
const {assess,MockLift}=require("../lift");
function until(r, condition) {
  for(let i=0;i<15000;i++){
    if(typeof condition==="string"?r.phase===condition:condition(r))return;
    if(r.alert)break;
    r.tick();
  }
  assert.fail("Missed "+condition+" in "+JSON.stringify(r.report()).slice(0,800));
}
function loaded(i=0) {
  const r=new Run(i);assert.ok(r.dispatch());until(r,"load");assert.ok(r.lock());return r;
}
function advance(r,s){for(let i=0;i<Math.round(s/DT);i++)r.tick();}
for(const [i,job] of jobs.entries()){
  test(job.from+" to "+job.to+" with full custody and empty return",()=>{
    const r=loaded(i);assert.equal(r.receive(PIN),false);
    until(r,"receive");
    assert.equal(r.floor,stations[job.to][0]);assert.deepEqual(r.pos,position(job.to));
    assert.equal(r.locked,true);assert.equal(r.receive("9999"),false);assert.equal(r.locked,true);
    assert.equal(r.receive(PIN),true);assert.equal(r.receive(PIN),false);
    assert.equal(r.close(),true);until(r,"complete");assert.equal(r.floor,1);
    assert.deepEqual(r.pos,position("dock"));assert.equal(r.locked,true);
    assert.equal(r.crossings,[0,2,3,5].includes(i)?2:0);
    assert.equal(r.lift.log.length,3*r.crossings);assert.equal(r.booking,null);
    assert.equal(r.samples.length>0,job.cold);
    assert.equal(r.events.filter(e=>e.type==="released").length,1);
    const report=JSON.stringify(r.report());assert.equal(report.includes('"0423"'),false);
    assert.equal(report.includes('"9999"'),false);
  });
}
test("door, local sensing, stopped car, assignment and fresh monotonically ordered observations are mandatory",()=>{
  const l=new MockLift(), b=l.reserve(1,2,0), s=l.observe(6,{});
  assert.equal(assess(b,s,6,0,1),"clear");
  for(const [key,value] of Object.entries({door:"closed",hold:false,localOpening:false,localFloor:2,car:"B",trip:"old",floor:2,still:false,at:2,service:"fire",seq:0,reserved:false,clear:false}))
    assert.notEqual(assess(b,{...s,[key]:value},6,0,1),"clear",key);
  for(const key in s)assert.notEqual(assess(b,{...s,[key]:undefined},6,0,1),"clear",key);
  assert.equal(assess(b,s,6,1,1),"stale");assert.equal(assess(b,s,5,0,1),"stale");
  assert.throws(()=>l.reserve(1,2,6));assert.throws(()=>l.board("bogus",6));
});
test("charge gate and low battery stop",()=>{
  const r=new Run(0,{battery:25});assert.equal(r.dispatch(),false);
  const p=loaded();p.setFault("low",true);assert.equal(p.alert,"low_power");assert.ok(p.locked);
});
test("closed aisle makes a detour, mid-edge blockage holds",()=>{
  const a=position("pharmacy"),b=position("lab");
  const detour=route(1,a,b,true);
  assert.ok(detour.some(p=>p.y===13));
  const r=loaded();until(r,r=>r.pos.x>17);r.setFault("closure",true);
  const start=r.pos;advance(r,4);assert.deepEqual(r.pos,start);
  r.setFault("closure",false);until(r,"receive");
});
test("person pauses movement and estop requires reset then explicit resume",()=>{
  const r=loaded();advance(r,3);r.setFault("person",true);advance(r,1);assert.equal(r.speed,0);
  r.emergency();const pos=r.pos;assert.equal(r.resume(),false);
  r.setFault("person",false);assert.ok(r.rearm());advance(r,10);assert.deepEqual(r.pos,pos);
  assert.ok(r.resume());advance(r,4);assert.notDeepEqual(r.pos,pos);
});
for(const fault of ["busy","door","person"])test(fault+" delays entry then clears",()=>{
  const r=loaded();until(r,"call");r.setFault(fault,true);advance(r,9);
  assert.equal(r.phase,"call");assert.equal(r.speed,0);
  r.setFault(fault,false);until(r,"receive");
});
for(const phase of ["enter","exit"])test("clearance lost during "+phase,()=>{
  const r=loaded();until(r,phase);advance(r,3);r.setFault("door",true);r.tick();
  assert.equal(r.alert,"threshold");assert.equal(r.speed,0);assert.equal(r.locked,true);
  r.setFault("door",false);r.tick();assert.equal(r.speed,0);
});
for(const fault of ["offline","wrong","busy"])test(fault+" prevents false arrival",()=>{
  const r=loaded();r.setFault(fault,true);until(r,r=>r.alert);
  assert.equal(r.alert,({offline:"offline",wrong:"floor",busy:"timeout"})[fault]);
  assert.equal(r.locked,true);assert.equal(r.floor,1);assert.equal(r.crossings,0);assert.ok(!r.receive(PIN));
});
test("stale message during crossing freezes run",()=>{
  const r=loaded();until(r,"enter");const observe=r.lift.observe.bind(r.lift);
  r.lift.observe=(t,f)=>({...observe(t,f),seq:r.lastSeq});r.tick();assert.equal(r.alert,"stale");
});
test("temperature excursion remains quarantined even after cooling and valid PIN",()=>{
  const r=loaded(1);until(r,"receive");r.setFault("hot",true);r.setFault("hot",false);
  assert.equal(r.alert,"quarantine");assert.equal(r.receive(PIN),false);assert.equal(r.locked,true);
});
test("three PIN failures lock out handoff",()=>{
  const r=loaded(1);until(r,"receive");for(let i=0;i<3;i++)r.receive("1234");
  assert.equal(r.alert,"locked_out");assert.equal(r.receive(PIN),false);
});
test("temperature and time continue during emergency stop",()=>{
  const r=loaded(1);r.emergency();advance(r,200);assert.ok(r.samples.length>=200);assert.ok(r.temp>4.2);
});
test("unlatched cargo cannot move",()=>{
  const r=loaded();r.locked=false;r.tick();assert.equal(r.alert,"unlatched");assert.equal(r.speed,0);
});
test("invalid booking and clock evidence fail closed",()=>{
  const l=new MockLift(),b=l.reserve(1,2,0),s=l.observe(7,{});
  for(const id of [null,undefined," ","",10])
    assert.equal(assess({...b,trip:id},{...s,trip:id},7,0,1),"session");
  assert.equal(assess(b,s,NaN,0,1),"stale");
  assert.equal(assess(b,s,7,NaN,1),"stale");
  assert.equal(assess(b,s,7,0,4),"session");
});
test("a substituted destination is rejected before entry",()=>{
  const r=loaded();
  r.lift.reserve=()=>({trip:"fake",car:"A",from:1,to:1});
  until(r,r=>r.alert);assert.equal(r.alert,"session");assert.equal(r.crossings,0);
});
