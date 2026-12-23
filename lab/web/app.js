"use strict";
const $=id=>document.getElementById(id);
const live=location.protocol!=="file:" && !location.search.includes("preview");
let graphics;
try{graphics=makeView($("world"));}catch(e){$("fallback").hidden=false;console.error(e);}
const words={ready:"Ready at dock",drive:"Navigating",call:"Waiting for lift",enter:"Boarding lift",ride:"Riding lift",exit:"Exiting lift",load:"Load cargo",receive:"Verify receiver",close:"Delivery confirmed",complete:"Back at dock",boot:"Connecting",reset:"Resetting"};
const errors={offline:"Lift offline",floor:"Floor mismatch",quarantine:"Cold limit exceeded",threshold:"Door clearance lost",timeout:"Lift timed out",locked_out:"PIN locked out",low_power:"Low battery"};
const labels={person:"Person ahead",busy:"Car occupied",door:"Door blocked",wrong:"Wrong floor",offline:"Lift offline",hot:"Warm cargo",closure:"Closed aisle",low:"Low battery",stale:"Stale report",fire:"Service recall",fixture:"20 mm fixture",sill:"Unknown sill",other_car:"Wrong car"};
const messages={dispatch:"Dispatched",pickup:"At pickup",sealed:"Cargo locked",call:"Lift reserved",enter:"Boarding lift",ride:"Lift moving",verified:"Floor verified",exit:"Lift released",arrive:"At destination",denied:"PIN rejected",released:"Receipt confirmed",return:"Returning",dock:"Docked",estop:"Stopped",resumed:"Resumed",occupied:"Car occupied",clear_path:"Path clear"};
const local=new Ward.Run();
let sim=local, state, floor=1,followFloor=true,controls={},last,credit=0,autoTime=0,oldPhase="",pending=false,lastReply=0,error="",lastLog="",seq=0;
const text=(id,v)=>{if($(id).textContent!==v)$(id).textContent=v;};
const fmt=t=>[Math.floor(t/60),Math.floor(t%60)].map(i=>String(i).padStart(2,"0")).join(":");
const station=k=>Ward.stations[k][3];
$("route").innerHTML=Ward.jobs.map((j,i)=>`<option value="${i}">${station(j.from)} → ${station(j.to)}</option>`).join("");
$("rate").hidden=live;
$("faults").innerHTML=(live?["person","busy","door","wrong","offline","stale","fire","hot","sill","other_car","fixture"]:["person","closure","busy","door","wrong","offline","hot","low"]).map(k=>`<button data-k="${k}" aria-pressed="false">${labels[k]}</button>`).join("");
function preview(){
 const r=sim;let path=r.path;
 if(r.phase==="enter")path=[Ward.car];if(r.phase==="exit")path=[Ward.lobby];
 if(r.phase==="ready"&&r.index===0)path=[...path,...Ward.route(1,Ward.position("pharmacy"),Ward.lobby,r.faults.closure),Ward.car];
 return {index:r.index,phase:r.phase,leg:r.leg,job:r.job,x:r.pos.x,y:r.pos.y,yaw:r.yaw,locked:r.locked,elapsed:r.elapsed,
  floor:r.floor,speed:r.speed,total:r.total,stop:r.stop,hold:r.hold,alert:r.alert,temp:r.temp,faults:r.faults,path,
  events:r.events.map(e=>[e.at,e.fault?labels[e.fault]+(e.type==="inject"?" on":" off"):messages[e.type]||errors[e.type]||e.type]),
  auto:$("auto").checked,lift:r.faults.offline?"Offline":r.booking?r.hold?"Waiting":r.phase==="ride"?"Moving":"Booked":"Standby"};
}
async function network(command,params={}){
 if(!live)return;
 if(pending&&!command)return;
 const id=++seq;
 if(!command)pending=true;
 try{
   const res=await fetch(command?"/api/action":"/api/state",command?{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({command,...params}),signal:AbortSignal.timeout(2500)}:{cache:"no-store",signal:AbortSignal.timeout(1500)});
   const data=await res.json();
   if(!res.ok)throw Error(data.error||"Server rejected action");
   if(id===seq){state=data;state.job=Ward.jobs[state.index];lastReply=performance.now();error="";$("auto").checked=state.auto;}
 }catch(e){if(id===seq)error=e.message;}
 finally{if(!command)pending=false;}
}
function command(c,params={}){
 if(c==="reset"||c==="dispatch"||c==="select"){followFloor=true;$("pin").reset();}
 if(live)return network(c,params);
 const r=sim;
 switch(c){
   case "select":case "reset":sim=new Ward.Run(params.index??r.index);credit=autoTime=0;break;
   case "dispatch":r.dispatch();break;
   case "load":r.lock();break;
   case "receive":r.receive(params.pin);break;
   case "close":r.close();break;
   case "stop":r.emergency();break;
   case "rearm":r.rearm();break;
   case "resume":r.resume();break;
   case "fault":r.setFault(params.key,params.on);break;
   case "clear":for(const key in r.faults)r.setFault(key,false);break;
 }
 state=preview();render(state,performance.now());
}
function render(s,now){
 const offline=live&&(!lastReply||now-lastReply>2300);
 text("engine",live?(offline?"ROS disconnected":"ROS 2 · "+(s?.backend||"Starting")):"Offline · Preview");
 text("details",live?"Gazebo Harmonic · ROS 2 Jazzy · Nav2 · "+(s?.sensor||"Starting"):"Offline preview · Local route model · Geometric rays");
 $("engine").classList.toggle("warn",offline);
 if(!s){text("status","Connecting");text("help",error||"Waiting for the local simulator…");$("go").disabled=true;return;}
 const p=s.phase,j=s.job,from=Ward.stations[j.from],to=Ward.stations[j.to];
 $("scanKey").hidden=!$("scan").checked;
 text("scanKey",live?"Roof · teal    /    Low · blue    /    Down · amber":"Top scan · geometric preview");
 if(followFloor)floor=s.floor;
 const atRest=["ready","complete"].includes(p);
 if(document.activeElement!==$("route"))$("route").value=s.index;
 $("route").disabled=!atRest||!!s.stop||offline;
 text("badge","L"+s.floor);text("clock",fmt(s.elapsed));text("cargo",j.cargo+" · demo");text("floorpair","L"+from[0]+" → L"+to[0]);
 text("speed",s.speed.toFixed(2)+" m/s");text("distance",s.total.toFixed(1)+" m");
 text("lock",s.locked?"Locked":"Open");text("lift",s.lift);text("cold",s.temp==null?"—":s.temp.toFixed(1)+" °C");
 const warning=offline||s.alert||s.stop||s.hold;
 text("status",offline?"Connection lost":s.alert?"Assistance needed":s.stop?"Stopped":s.hold?"Waiting":words[p]||p);
 $("status").classList.toggle("warn",!!warning);
 const i=p==="ready"?-1:p==="complete"?4:p==="receive"?2:s.leg==="return"||p==="close"?3:s.leg==="delivery"?1:0;
 document.querySelectorAll(".steps span").forEach((b,k)=>b.className=k<i?"done":k===i?"here":"");
 let action="",label="",hint="",pin=false;
 if(offline){hint="Connection lost. Check the lab logs. If a process exited, relaunch ARIC and start a new run.";}
 else if(s.alert){hint=errors[s.alert]||s.alert;action="reset";label="Reset simulation";}
 else if(s.stop){action=s.stop==="estop"?"rearm":"resume";label=action==="rearm"?"Reset stop":"Resume";hint="Operator confirmation required.";}
 else if(s.hold){hint=s.hold==="person"?"Yielding to pedestrian":s.hold==="blocked"?"Aisle closed":s.hold;label="Waiting for clearance";}
 else if(p==="ready"){hint=s.faults.low?"Clear low battery before dispatch.":"Ready for a simulated delivery.";label="Dispatch robot";if(!s.faults.low)action="dispatch";}
 else if(p==="complete"){hint="Delivery and return complete.";action="reset";label="New mission";}
 else if(p==="load"){hint="Confirm the dummy load.";label="Load & lock";action=p;}
 else if(p==="receive"){pin=true;hint="Demo PIN 0423 · "+station(j.to);}
 else if(p==="close"){hint="Remove the dummy cargo.";label="Secure lid & return";action=p;}
 else if(p==="boot"||p==="reset")hint=s.info||"Starting the simulation stack…";
 else {label="Mission in progress";hint=["call","enter","ride","exit"].includes(p)?"Mock lift A · "+words[p]:"Next · "+(s.leg==="return"?"Charging dock":station(s.leg==="pickup"?j.from:j.to));}
 text("help",error||hint);$("go").disabled=!action;$("go").hidden=pin;$("pin").hidden=!pin;
 text("go",label||"Waiting");controls.action=action;
 for(const b of $("faults").children)if(b.dataset.k==="fixture")b.disabled=p!=="ready";
 for(const b of $("faults").children)b.setAttribute("aria-pressed",!!s.faults[b.dataset.k]);
 for(const [k,l] of [["levels",floor-1],["views",graphics?.view]])Array.from($(k).children).forEach((b,i)=>b.classList.toggle("active",l===i));
 const log=JSON.stringify(s.events.slice(-24));
 if(log!==lastLog){
   const entries=s.events.length?s.events.slice(-24).reverse():[[0,"Waiting for dispatch"]];
   $("events").replaceChildren(...entries.map(([t,msg])=>{
     const entry=document.createElement("div"),time=document.createElement("time");time.textContent=fmt(t);
     entry.append(time,document.createTextNode(msg));return entry;
   }));lastLog=log;
 }
 graphics?.update(s,floor,{rays:$("scan").checked,route:$("showpaths").checked,names:$("names").checked},now);
}
$("route").onchange=e=>command("select",{index:+e.target.value});
$("go").onclick=()=>{if(controls.action)command(controls.action);};
for(const id of ["stop","clear","reset"])$(id).onclick=()=>command(id);
$("auto").onchange=()=>{autoTime=0;command("auto",{on:$("auto").checked});};
$("pin").onsubmit=e=>{e.preventDefault();command("receive",{pin:e.target.elements[0].value});e.target.reset();};
for(const b of $("faults").children)b.onclick=()=>command("fault",{key:b.dataset.k,on:!state.faults[b.dataset.k]});
Array.from($("levels").children).forEach((el,i)=>el.onclick=()=>{floor=i+1;followFloor=false;graphics?.reset();});
Array.from($("views").children).forEach((el,i)=>el.onclick=()=>{graphics?.choose(i);followFloor=true;});
$("plus").onclick=()=>graphics?.zoom(.70);$("minus").onclick=()=>graphics?.zoom(1.45);
$("home").onclick=()=>{graphics?.reset();followFloor=true;};
$("export").onclick=()=>{
 const a=document.createElement("a");a.download="aric-3d-log.json";
 a.href=URL.createObjectURL(new Blob([JSON.stringify(live?state:sim.report(),null,2)],{type:"application/json"}));a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000);
};
let lastDraw=-1;
function tick(now){
 const dt=Math.min(.25,(now-(last??now))/1000);last=now;
 if(!live){
   if(!sim.atDock&&!sim.alert&&!document.hidden){
     credit+=dt*parseInt($("rate").value,10);
     while(credit>=Ward.DT){
       sim.tick();credit-=Ward.DT;
       if(sim.phase!==oldPhase){oldPhase=sim.phase;autoTime=0;}
       if(!sim.halted&&$("auto").checked&&(autoTime+=Ward.DT)>4){
         if(sim.phase==="load")sim.lock();else if(sim.phase==="receive")sim.receive(Ward.PIN);else if(sim.phase==="close")sim.close();
       }
     }
   }
   state=preview();
 }
 if(now-lastDraw>32){render(state,now);lastDraw=now;}
 requestAnimationFrame(tick);
}
if(live){network();setInterval(()=>network(),150);}
requestAnimationFrame(tick);
