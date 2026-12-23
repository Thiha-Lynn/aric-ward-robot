(function (root) {
  "use strict";
  const {MockLift, assess} = typeof module !== "undefined" ? require("./lift.js") : root.Lift;
  const DT = 0.05, PIN = "0423"; // Public UI fixture only.
  const stations = {
    dock: [1,4,15,"Charging dock"], pharmacy:[1,9,6,"Pharmacy"], lab:[1,21,6,"Laboratory"],
    opd:[1,15,15,"OPD clinic"], store:[1,26,15,"Supply store"],
    ward:[2,9,6,"Ward A"], nurses:[2,21,6,"Nurses’ station"],
    wardB:[2,15,15,"Ward B"], care:[2,26,15,"Treatment"],
  };
  const jobs = [
    {from:"pharmacy",to:"ward",cargo:"Medicine",cold:false},
    {from:"opd",to:"lab",cargo:"Chilled sample",cold:true},
    {from:"store",to:"nurses",cargo:"Supplies",cold:false},
    {from:"wardB",to:"lab",cargo:"Chilled sample",cold:true},
    {from:"pharmacy",to:"opd",cargo:"Documents",cold:false},
    {from:"nurses",to:"care",cargo:"Clean linen",cold:false}
  ];
  const distance = (a,b) => Math.hypot(a.x-b.x,a.y-b.y);
  const angle = v => Math.atan2(Math.sin(v),Math.cos(v));
  const pt = (x,y) => ({x,y});
  const position = id => pt(stations[id][1],stations[id][2]);
  const lobby = pt(31,8), car = pt(31,4.5);
  const isBlocked = (a,b) => a.y === 8 && b.y === 8 && Math.min(a.x,b.x) === 15 && Math.max(a.x,b.x) === 21;

  // Two parallel aisles. A graph node is a surveyed stopping point in a future map.
  function route(floor, start, goal, closure=false) {
    const nodes = new Map(), key = p => p.x+","+p.y;
    function connect(a,b) {
      if (closure && isBlocked(a,b)) return;
      for (const [p,q] of [[a,b],[b,a]]) {
        if (!nodes.has(key(p))) nodes.set(key(p), {p,edges:[],cost:Infinity});
        nodes.get(key(p)).edges.push(q);
      }
    }
    let prev;
    for (const x of [4,9,15,21,26,31,34]) {
      for (const y of [8,13]) if (prev) connect(pt(prev,y),pt(x,y));
      if ([4,15,26,34].includes(x)) connect(pt(x,8),pt(x,13));
      prev=x;
    }
    for (const [f,x,y] of Object.values(stations)) if(f===floor) connect(pt(x,y),pt(x,y<8?8:13));
    const pending = new Set(nodes.values());
    const origin=nodes.get(key(start)), end=nodes.get(key(goal));
    if (!origin || !end) throw Error("Route must start and end at a mapped stop");
    origin.cost=0;
    while (pending.size) {
      let u;
      for (const p of pending) if (!u || p.cost<u.cost) u=p;
      if (!Number.isFinite(u.cost)) break;
      pending.delete(u);
      if(u===end) break;
      for(const q of u.edges) {
        const v=nodes.get(key(q)), d=u.cost+distance(u.p,q);
        if (d<v.cost) {v.cost=d; v.prev=u;}
      }
    }
    if(!Number.isFinite(end.cost)) throw Error("No path");
    const path=[];
    for(let cur=end;cur!==origin;cur=cur.prev) path.unshift(cur.p);
    return path;
  }

  class Run {
    constructor(index=0, options={}) {
      this.index=index;
      this.job=jobs[index];
      this.floor=1; this.pos=position("dock"); this.yaw=-Math.PI/2;
      this.speed=0; this.elapsed=0; this.ticks=0; this.total=0; this.battery=options.battery??96;
      this.maxSpeed=options.speed??0.55;
      this.events=[]; this.samples=[]; this.path=[]; this.phase="ready"; this.leg="pickup";
      this.locked=true; this.loaded=false; this.delivered=false; this.tries=0;
      this.faults={person:false,closure:false,busy:false,door:false,offline:false,wrong:false,hot:false,low:false};
      this.stop=""; this.alert=""; this.hold=""; this.temp=null;
      this.lift=options.lift || new MockLift(); this.booking=null; this.crossings=0;
      this.plan();
    }
    event(type, detail={}) {
      this.events.push({at:this.elapsed,floor:this.floor,type,...detail});
    }
    get target() {
      return this.leg==="pickup"?this.job.from:this.leg==="delivery"?this.job.to:"dock";
    }
    get halted(){return !!(this.stop || this.alert || this.hold);}
    get liftActive(){return !!this.booking;}
    get atDock(){return this.phase==="ready" || this.phase==="complete";}
    plan() {
      this.needsLift=stations[this.target][0]!==this.floor;
      this.path=route(this.floor,this.pos,this.needsLift?lobby:position(this.target),this.faults.closure);
      this.replan=false;
    }
    dispatch() {
      if(this.phase!=="ready" || this.stop || this.alert) return false;
      if(this.battery<30 || this.faults.low) {this.event("charge_required");return false;}
      this.phase="drive"; this.event("dispatch",{from:this.job.from,to:this.job.to});return true;
    }
    lock() {
      if(this.phase!=="load" || this.halted) return false;
      this.loaded=true; this.locked=true; this.leg="delivery";
      this.phase="drive"; this.event("sealed",{actor:"demo-sender",station:this.job.from});
      if(this.job.cold){this.temp=4.2; this.sample();}
      this.plan();return true;
    }
    receive(pin) {
      if(this.phase!=="receive" || this.halted || !this.loaded) return false;
      if(pin!==PIN) {
        this.tries++;this.event("denied");
        if(this.tries>=3) this.fail("locked_out");
        return false;
      }
      if(this.job.cold) this.sample();
      if(this.alert) return false;
      this.locked=false;this.event("released",{actor:"demo-receiver",station:this.job.to});
      this.loaded=false;this.delivered=true;this.receipt=this.elapsed;this.phase="close";
      return true;
    }
    close() {
      if(this.phase!=="close" || this.halted) return false;
      this.locked=true;this.leg="return";this.phase="drive"; this.event("return");this.plan();return true;
    }
    emergency() {
      this.stop="estop";this.speed=0;this.event("estop");
    }
    rearm() {
      if(this.stop!=="estop") return false;
      this.stop="rearmed";this.event("rearmed");return true;
    }
    resume() {
      if(this.stop!=="rearmed" || this.alert) return false;
      this.stop="";this.event("resumed");return true;
    }
    fail(reason) {
      if(!this.alert) {this.alert=reason;this.event(reason);}
      this.speed=0;
    }
    setFault(name,value) {
      if(!Object.hasOwn(this.faults,name) || this.faults[name]===value) return;
      this.faults[name]=value;this.event(value?"inject":"clear",{fault:name});
      if(name==="low" && value) this.battery=15;
      if(name==="low" && !value && this.atDock) this.battery=96;
      if(name==="closure") {
        if(this.phase==="ready") this.plan();
        else if(this.phase==="drive") {
          if(this.path.length && isBlocked(this.pos,this.path[0])) this.plan();
          this.replan=true;
        }
      }
      if(name==="hot" && value && this.loaded && this.job.cold) this.sample();
      if(name==="low" && value && !this.atDock) this.fail("low_power");
    }
    sample() {
      if(this.faults.hot) this.temp=10;
      this.samples.push({at:this.elapsed,celsius:+this.temp.toFixed(3)});
      if(!Number.isFinite(this.temp) || this.temp<2 || this.temp>8) this.fail("quarantine");
    }
    waitFor(reason) {
      if(reason!==this.hold) {
        this.hold=reason;this.event(reason || "clear_path");
      }
      if(reason) this.speed=0;
    }
    arrive() {
      this.speed=0;
      if(this.needsLift) {
        this.booking=this.lift.reserve(this.floor,stations[this.target][0],this.elapsed);
        if(this.booking?.from!==this.floor || this.booking?.to!==stations[this.target][0])
          return this.fail("session");
        this.lastSeq=0;this.since=this.elapsed;
        this.phase="call";this.event("call",{...this.booking});return;
      }
      if(this.leg==="pickup") {this.phase="load";this.locked=false;this.event("pickup");}
      else if(this.leg==="delivery") {this.phase="receive";this.event("arrive");}
      else {this.phase="complete";this.event("dock");}
    }
    // Move along a straight leg or rotate in place. A hard interlock inhibits all velocity.
    move(p,limit) {
      const d=distance(this.pos,p);
      if(d<1e-7) {this.speed=0;return true;}
      const yaw=Math.atan2(p.y-this.pos.y,p.x-this.pos.x), turn=angle(yaw-this.yaw);
      if(Math.abs(turn)>1e-5) {
        this.speed=0;this.yaw=angle(this.yaw+Math.sign(turn)*Math.min(1.2*DT,Math.abs(turn)));
        return false;
      }
      this.speed=Math.min(limit,this.speed+0.45*DT,Math.sqrt(2*0.55*d));
      const step=Math.min(this.speed*DT,d);
      this.total+=step;
      this.pos=pt(this.pos.x+Math.cos(yaw)*step,this.pos.y+Math.sin(yaw)*step);
      if(d-step<1e-7){this.pos={...p};this.speed=0;return true;}
      return false;
    }
    liftTick() {
      const entry=["call","enter"].includes(this.phase);
      const b=this.booking, floor=entry?b.from:b.to;
      const s=this.lift.observe(this.elapsed,this.faults);
      let reason=assess(b,s,this.elapsed,this.lastSeq,floor);
      if(reason==="clear" && this.faults.person) reason="occupied";
      if(this.elapsed-this.since>60) return this.fail("timeout");
      if(reason==="stale" || reason==="session" || reason==="service" || reason==="floor")
        return this.fail(s?reason:"offline");
      this.lastSeq=s.seq;
      if(reason!=="clear") {
        if(["enter","exit"].includes(this.phase)) return this.fail("threshold");
        this.waitFor(reason==="moving"?"":reason);
        return;
      }
      this.waitFor("");
      if(this.phase==="call") {this.phase="enter";this.event("enter");}
      if(this.phase==="ride") {
        this.floor=b.to; this.phase="exit";this.event("verified",{car:b.car});
      }
      if(this.phase==="enter" && this.move(car,0.20)) {
        this.lift.board(b.trip,this.elapsed);this.phase="ride";this.since=this.elapsed;this.event("ride");
      } else if(this.phase==="exit" && this.move(lobby,0.20)) {
        this.lift.release(b.trip,this.elapsed);this.booking=null;this.crossings++;
        this.event("exit");this.phase="drive";this.plan();
      }
    }
    tick() {
      if(this.atDock || this.alert) return;
      this.elapsed=++this.ticks/20;
      this.battery=Math.max(0,this.battery-DT*(0.002+0.025*this.speed));
      if(this.battery<=15) return this.fail("low_power");
      if(this.loaded && this.job.cold) {
        this.temp+=(22-this.temp)*0.00008*DT;
        if(this.ticks%20===0 || this.temp>8) this.sample();
      }
      if(this.alert || this.stop) return;
      if((this.phase==="drive" || this.booking) && !this.locked) return this.fail("unlatched");
      if(this.booking) return this.liftTick();
      if(this.phase!=="drive") return;
      const closed=this.faults.closure && this.pos.y===8 && this.pos.x>15 && this.pos.x<21;
      this.waitFor(this.faults.person?"person":closed?"blocked":"");
      if(this.hold) return;
      if(!this.path.length) return this.arrive();
      const next=this.path[0];
      const crowd=next.y===13 && this.floor===1 && Math.min(this.pos.x,next.x)<=15;
      if(this.move(next,crowd?Math.min(0.30,this.maxSpeed):this.maxSpeed)) {
        this.path.shift(); if(this.replan){this.plan();this.event("rerouted");}
        if(!this.path.length) this.arrive();
      }
    }
    report() {
      return {simulation:true, route:this.job, phase:this.phase, leg:this.leg, elapsed:this.elapsed,
        receipt:this.receipt??null, distanceM:+this.total.toFixed(2), floor:this.floor,
        locked:this.locked, delivered:this.delivered, batteryPct:+this.battery.toFixed(2),
        fault:this.alert, stop:this.stop, hold:this.hold, events:this.events, temperature:this.samples,
        lift:this.lift.log};
    }
  }
  const api={Run,route,position,stations,jobs,lobby,car,DT,PIN};
  if(typeof module!=="undefined") module.exports=api;
  else root.Ward=api;
})(globalThis);
