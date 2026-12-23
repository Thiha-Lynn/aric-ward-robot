"use strict";
const $ = id=>document.getElementById(id);
const {Run,stations,jobs,DT,PIN}=Ward;
const icons={
 download:"M12 3v12m-5-5 5 5 5-5M4 16v4h16v-4",stop:"M8 2h8l6 6v8l-6 6H8l-6-6V8ZM9 9h6v6H9Z",
 clock:"M21 12A9 9 0 1 1 3 12a9 9 0 0 1 18 0M12 7v5l3 2",
 pause:"M9 6v12M15 6v12",play:"M6 4v16l13-8z",reset:"M3 4v6h6M3 10a9 9 0 1 1 2 8",
 layers:"m2 7 10-5 10 5-10 5zM2 12l10 5 10-5M2 17l10 5 10-5",
 locate:"M20 12a8 8 0 1 1-16 0 8 8 0 1 1 16 0M12 1v5m0 12v5M1 12h5m12 0h5M11 12h2",
 battery:"M2 6h17v12H2zM22 10v4M5 9h11v6H5Z",
 box:"m3 7 9-5 9 5v10l-9 5-9-5ZM3 7l9 5 9-5m-9 5v10M7 5l9 5",
 sliders:"M3 7h4m4 0h10M3 17h10m4 0h4M11 7a2 2 0 1 1-4 0 2 2 0 1 1 4 0m6 10a2 2 0 1 1-4 0 2 2 0 1 1 4 0",
 activity:"M1 12h6l3-9 4 18 3-9h6",send:"M3 3l18 8-18 10 3-9zm3 9 15-1",
 lock:"M5 10h14v11H5ZM8 10V7a4 4 0 0 1 8 0v3M12 15v2",
 open:"M5 10h14v11H5ZM8 10V7a4 4 0 0 1 8 0M12 15v2",
 person:"M16 7a4 4 0 1 1-8 0 4 4 0 1 1 8 0M4 21v-2c0-8 16-8 16 0v2",
 closure:"M3 7h18v8H3ZM6 15v5m12-5v5M4 13l6-6m0 8 8-8m-2 8 5-5",
 busy:"M3 2h18v20H3ZM9 17V7l-3 3m9-3v10l3-3",door:"M3 21V3h18v18M12 3v18M8 11v3m8-3v3",
 offline:"M2 2l20 20M2 9l2-1m4-3q7-2 14 4M5 13q3-2 5-2m4 0 5 2M9 17q3-2 6 0M12 21h.01",
 wrong:"M3 7l9-5 9 5-9 5zM3 12l9 5 9-5M3 17l9 5m5-6 5 5m0-5-5 5",
 hot:"M9 14V5a3 3 0 0 1 6 0v9a5 5 0 1 1-6 0M12 9v9M18 5h3m-3 4h2",low:"M2 6h17v12H2zM22 10v4M6 10v4"
};
const icon=name=>`<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${icons[name]}"/></svg>`;
document.querySelectorAll("[data-icon]").forEach(el=>el.outerHTML=icon(el.dataset.icon));
const conditions={person:"Person ahead",closure:"Closed aisle",busy:"Lift occupied",door:"Door blocked",offline:"Lift offline",wrong:"Wrong floor",hot:"Warm cargo",low:"Low battery"};
const titles=["Pharmacy → Ward A","OPD → Laboratory","Store → Nurses’ station","Ward B → Laboratory","Pharmacy → OPD","Nurses’ station → Treatment"];
const phases={ready:"At dock",load:"At pickup",call:"Calling lift",enter:"Boarding",ride:"In lift",exit:"Exiting lift",receive:"At drop-off",close:"Delivered",complete:"Docked"};
const events={
  dispatch:"Dispatched to pickup",pickup:"At pickup station",sealed:"Sender locked cargo",call:"Lift requested",
  enter:"Car verified · boarding",ride:"Boarded · lift travelling",verified:"Floor verified · exiting",exit:"Clear of lift · booking released",
  arrive:"At receiver · awaiting PIN",denied:"Invalid PIN",released:"Receiver verified · lid opened",return:"Lid secured · returning",
  dock:"Back at charging dock",rerouted:"Recalculated route",charge_required:"Charge before dispatch",clear_path:"Path clear",
  estop:"Emergency stop latched",rearmed:"Stop reset · resume required",resumed:"Operator resumed",person:"Yielding to person",blocked:"Aisle blocked · waiting",
  occupied:"Waiting for clear car",door:"Waiting for open door",session:"Booking mismatch",stale:"Stale lift information",service:"Lift unavailable",
  floor:"Floor signals disagree",threshold:"Clearance lost at doorway",timeout:"Lift request timed out",offline:"Lift connection lost",
  low_power:"Low battery · assistance needed",quarantine:"Cargo quarantined",locked_out:"Three invalid PIN attempts",unlatched:"Lid unsecured"
};
const fmt=seconds=>[Math.floor(seconds/60),Math.floor(seconds%60)].map(i=>String(i).padStart(2,"0")).join(":");
const show=(name,v)=>{if($(name).textContent!==v)$(name).textContent=v;};
let run,rate=12,paused=false,view=1,follow=true,previous,credit=0,logCount=-1,staffTime=0,lastPhase,action;
$("task").innerHTML=titles.map((name,i)=>`<option value="${i}">${name}</option>`).join("");
$("conditions").innerHTML=Object.entries(conditions).map(([k,v])=>`<button data-test="${k}" aria-pressed="false">${icon(k)}${v}</button>`).join("");
function setPause(value){
  paused=value;$("pause").innerHTML=icon(value?"play":"pause");
  $("pause").title=value?"Continue simulation":"Pause simulation";
  $("pause").setAttribute("aria-label",$("pause").title);
}
function reset(index,keep=false){
  const faults=run?.faults;
  run=new Run(index);
  if(keep) for(const k in faults) if(faults[k])run.setFault(k,true);
  $("task").value=index;view=1;follow=true;logCount=-1;staffTime=0;credit=0;lastPhase=null;
  $("pinform").reset();setPause(false);
  show("source",stations[run.job.from][3]);show("dest",stations[run.job.to][3]);
  show("sl","L"+stations[run.job.from][0]);show("dl","L"+stations[run.job.to][0]);
  show("cargo",run.job.cargo+" · demo");render();
}
function control(){
  const r=run,p=r.phase;
  let label="",hint="",disabled=false,symbol="";
  action=null;
  if(r.alert) {
    label="Reset simulation";symbol="reset";action=()=>reset(r.index);
    hint=(events[r.alert]||r.alert)+". Run ended. Export the log before resetting.";
  } else if(r.stop==="estop") {
    label="Reset stop";action=()=>r.rearm();hint="All motion inhibited. Resetting the stop leaves motion paused.";
  } else if(r.stop==="rearmed"){
    label="Resume mission";action=()=>r.resume();hint="Check the area before resuming.";
  } else if(paused){
    label="Continue simulation";symbol="play";action=()=>setPause(false);
  } else if(r.hold) {
    label="Waiting";disabled=true;hint=events[r.hold]+". Clear the condition to continue.";
  } else if(p==="ready"){
    label="Dispatch robot";symbol="send";action=()=>r.dispatch();
    hint=stations[r.job.from][0]===2||stations[r.job.to][0]===2?"Includes two lift rides and return to dock.":"Single-floor trip with return to dock.";
    if(r.battery<30){disabled=true;hint="Insufficient charge. Clear low battery before dispatch.";}
  } else if(p==="complete") {
    label="New delivery";action=()=>reset(r.index);hint="Received at "+fmt(r.receipt)+" · Docked at "+fmt(r.elapsed)+".";
  } else if(p==="load"){
    label="Load & lock";symbol="lock";hint="Place the dummy load in the box and confirm the latch.";action=()=>r.lock();
  } else if(p==="receive"){
    hint=(r.tries?"Incorrect PIN. ":"")+"Use demo PIN "+PIN+" at "+stations[r.job.to][3]+".";
  } else if(p==="close"){
    label="Close lid & return";action=()=>r.close();hint="Remove the dummy load and secure the empty box.";
  } else {
    label="Mission in progress";disabled=true;
    hint=(r.booking?"Lift A · L"+r.booking.from+" → L"+r.booking.to:"Next stop · "+stations[r.target][3]);
  }
  if($("auto").checked && ["load","receive","close"].includes(p) && !r.halted && !paused)
    hint="Simulating a staff confirmation…";
  show("hint",hint);$("hint").classList.toggle("warn",r.halted);
  $("pinform").hidden=!!label;$("go").hidden=!label;$("go").disabled=disabled;
  const el=$("go");
  if(el.textContent!==label)el.innerHTML=(symbol?icon(symbol):"")+label;
}
function render(){
  const r=run,p=r.phase;
  if(follow)view=r.floor;
  $("follow").setAttribute("aria-pressed",follow);
  Array.from($("floors").children).forEach((b,i)=>b.setAttribute("aria-pressed",view===i+1));
  $("task").disabled=!r.atDock||!!r.stop;
  for(const b of $("conditions").children)b.setAttribute("aria-pressed",r.faults[b.dataset.test]);
  show("status",r.alert?"Assistance needed":r.stop?"Stopped":r.hold?"Waiting":paused?"Paused":phases[p]||({pickup:"To pickup",delivery:"Delivering",return:"Returning"})[r.leg]);
  show("level","Level "+r.floor);show("power",Math.floor(r.battery)+"%");show("clock",fmt(r.elapsed));
  show("velocity",r.speed.toFixed(2)+" m/s");show("distance",r.total.toFixed(1)+" m");
  show("lift",r.faults.offline?"Offline":r.booking?(r.alert?"Stopped":r.hold?"Waiting":({call:"Called",enter:"Boarding",ride:"Moving",exit:"Exiting"})[p]):"Standby");
  show("temp",r.temp===null?(r.job.cold?"Ready":"—"):r.temp.toFixed(1)+" °C");
  const state=r.locked?"Locked":"Open";
  if($("latch").textContent!==state)$("latch").innerHTML=icon(r.locked?"lock":"open")+state;
  if(logCount!==r.events.length) {
    logCount=r.events.length;show("count",logCount+" EVENT"+(logCount===1?"":"S"));
    const rows=r.events.slice().reverse().map(e=>[e.at,e.fault?conditions[e.fault]+(e.type==="inject"?" enabled":" cleared"):events[e.type]||e.type]);
    if(!rows.length)rows.push([0,"Ready for dispatch"]);
    $("history").innerHTML=rows.map(([t,s])=>`<li><time>${fmt(t)}</time><span>${s}</span></li>`).join("");
    $("history").scrollTop=0;
  }
  const step=p==="ready"?-1:p==="complete"?4:p==="close"?3:p==="receive"?2:r.leg==="return"?3:r.loaded?1:0;
  document.querySelectorAll(".steps span").forEach((el,i)=>{
    el.className=i<step?"past":i===step?"current":"";
  });
  control();FloorPlan.draw(r,view);
}
$("task").onchange=e=>reset(+e.target.value,true);
$("pause").onclick=()=>{setPause(!paused);render();};
$("reset").onclick=()=>reset(run.index);
$("estop").onclick=()=>{run.emergency();render();};
$("go").onclick=()=>{if(action)action();render();};
$("pinform").onsubmit=e=>{e.preventDefault();run.receive(e.target.elements[0].value);e.target.reset();render();};
$("follow").onclick=()=>{follow=!follow;render();};
$("auto").onchange=()=>{staffTime=0;render();};
Array.from($("floors").children).forEach((b,i)=>b.onclick=()=>{follow=false;view=i+1;render();});
for(const b of $("speed").children)b.onclick=()=>{
  rate=parseInt(b.textContent,10);
  for(const o of $("speed").children)o.setAttribute("aria-pressed",o===b);
};
for(const b of $("conditions").children)b.onclick=()=>{
  const k=b.dataset.test;run.setFault(k,!run.faults[k]);render();
};
$("clear").onclick=()=>{for(const k in run.faults)run.setFault(k,false);render();};
$("export").onclick=()=>{
  const a=document.createElement("a");a.download="aric-sim-"+Date.now()+".json";
  a.href=URL.createObjectURL(new Blob([JSON.stringify(run.report(),null,2)],{type:"application/json"}));
  a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000);
};
function frame(now){
  const dt=Math.min((now-(previous??now))/1000,0.25); previous=now;
  if(!paused && !run.atDock && !run.alert && !document.hidden){
    credit+=dt*rate;
    while(credit>=DT){
      credit-=DT;run.tick();
      if(run.phase!==lastPhase){lastPhase=run.phase;staffTime=0;}
      if($("auto").checked&&!run.halted&&(staffTime+=DT)>=4){
        if(run.phase==="load")run.lock();
        else if(run.phase==="receive")run.receive(PIN);
        else if(run.phase==="close")run.close();
      }
    }
    render();
  }
  requestAnimationFrame(frame);
}
reset(0);requestAnimationFrame(frame);
