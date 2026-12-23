"use strict";
const FloorPlan = (() => {
  const {stations,route,lobby,position,car}=Ward;
  const plan=document.getElementById("plan");
  const xy=p=>[p.x*24,p.y*24];
  const line=points=>points.map(xy).join(" ");
  const tag=(x,y,body,rot=0)=>`<g transform="translate(${x} ${y}) rotate(${rot})">${body}</g>`;
  const box=(x,y,w,h,r,fill,stroke="none",sw=1)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`;
  const circle=(x,y,r,fill,stroke="none",sw=1)=>`<circle cx="${x}" cy="${y}" r="${r}" fill="${fill}" stroke="${stroke}" stroke-width="${sw}"/>`;
  const text=(x,y,s,size=16,color="#365663",weight=610)=>`<text x="${x}" y="${y}" font-size="${size}" font-weight="${weight}" text-anchor="middle" fill="${color}">${s}</text>`;
  const repeat=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join("");
  const plant=(x,y)=>tag(x,y,circle(1,3,11,"#b9ccd0")+circle(0,0,10,"white")+repeat(5,i=>tag(0,0,`<ellipse cy="-5" rx="4" ry="8" fill="${i%2?"#72b294":"#8cc9ac"}"/>`,i*72))+circle(0,0,4,"#539978"));
  const chair=(x,y,rot=0)=>tag(x,y,box(-9,-9,18,18,4,"#a8c3cc")+box(-7,-8,14,14,3,"#d6e4e9")+box(-9,-9,18,4,2,"#91b0bc"),rot);
  const bed=(x,y)=>tag(x,y,box(-15,-31,31,65,6,"#aec5d0")+box(-15,-33,30,64,5,"#fff","#b1c9d1",1.5)+box(-11,-28,22,11,4,"#edf5f6","#d3e1e7")+box(-14,-10,28,38,3,"#bddbe3")+box(-14,-10,28,5,1,"#a7c9d6"));
  const cabinet=(x,y,n,rot=0)=>tag(x,y,repeat(n,i=>box(17*i,0,17,22,2,"#fff","#bdd1d7",1.5)+box(4+17*i,16,9,2,1,"#bbd0d7")),rot);
  const symbols={
    pharmacy:"M-9 -3h6v-6h6v6h6v6H3v6h-6V3h-6Z",
    lab:"M-5 -10H5M-3 -9V-2L-9 8Q-10 10-7 10H7Q10 10 9 8L3 -2V-9M-5 2H5",
    opd:"M-9 -9V-4a6 6 0 0 0 12 0V-9M-3 2v3a5 5 0 0 0 10 0V1M-9 -9h2m8 0h2M5 -1a2 2 0 1 1 4 0a2 2 0 1 1-4 0",
    dock:"M1 -10-7 2H0L-1 10 7-2H0Z",
    store:"M0 -10 10 -5V6L0 11 -10 6V-5ZM-10 -5 0 0 10 -5M0 0V10M-5 -7 5 -2",
    ward:"M-10 -8V9M-10 5H10V9M-10 0H-3V5M-3 -3H6Q10 -3 10 1V5",
    lift:"M-5 7V-7M-9 -3L-5 -7 -1 -3M5 -7V7M1 3L5 7 9 3"
  };
  function room(x1,x2,top,id,r) {
    const y=top?26:346,w=x2-x1,h=top?132:102;
    const x=id==="lift"?744:stations[id][1]*24;
    const label=id==="lift"?"Lift A":stations[id][3];
    const color=r.job.from===id?"#007966":r.job.to===id?"#535dab":"#496877";
    const paint=r.job.from===id?"#dff5ed":r.job.to===id?"#eceffd":id==="lift"?"#dbe5ec":"#eaf1f4";
    let body=box(x1,y+4,w,h,9,"#9eb6be")+box(x1,y,w,h,9,paint,"#abc1c9",3);
    const door=top?y+h:y;
    body+=box(x-23,door-4,46,11,0,"#fff");
    body+=box(x-23,door-1,46,2,0,"#d6e6e8");
    const mid=x1+w/2,cy=y+(id==="lift"?40:top?62:47);
    if(id==="lift"){
      body+=box(x1+13,y+12,w-26,100,6,"#f8fcfd","#a7bfca",2)+box(x1+12,y+113,w-24,6,2,"#879faa");
    }else if(id==="ward"||id==="wardB"){
      body+=bed(x1+32,cy+2)+bed(x2-32,cy+2);
    }else if(id==="opd"){
      body+=repeat(3,i=>chair(x1+23,cy-21+i*24,-90))+bed(x2-29,cy+3);
    }else if(id==="dock"){
      body+=box(x-30,398,60,38,6,"#fff","#b3c9d0",2)+box(x-26,426,52,6,2,"#9fbac3");
    }else{
      body+=cabinet(x1+13,y+12,top?5:3)+cabinet(x2-12,y+12,top?5:3,90);
      body+=top?plant(x1+25,y+h-26):chair(x1+24,cy+15,-90);
      if(id==="pharmacy")body+=cabinet(x1+12,y+80,2,-90);
      if(id==="lab")body+=box(x1+12,y+h-72,24,32,4,"white","#b6cbd2")+circle(x1+24,y+h-56,8,"#d4e8ed");
    }
    const symbol=({nurses:"pharmacy",care:"opd",wardB:"ward"})[id]||id;
    body+=tag(mid,cy-10,`<path d="${symbols[symbol]}" stroke="${color}" stroke-width="2" fill="none" stroke-linejoin="round" stroke-linecap="round"/>`)+text(mid,cy+18,label,16,color);
    return body;
  }
  function bg(f,r){
    const rooms=f===1?["pharmacy","lab","lift","dock","opd","store"]:["ward","nurses","lift",null,"wardB","care"];
    const walls=box(26,28,860,422,10,"#abc3cc")+box(26,24,860,422,10,"#fff","#92aeb8",4);
    let s=walls+room(27,334,true,rooms[0],r)+room(343,651,true,rooms[1],r)+room(660,829,true,"lift",r);
    s+=room(196,448,false,rooms[4],r)+room(457,734,false,rooms[5],r);
    if(f===1)s+=room(27,187,false,"dock",r);
    else s+=box(27,347,160,99,9,"#e9f0f4","#b1c7ce",3)+text(108,403,"Staff room",15);
    for(const [a,b] of [[132,322],[396,584],[664,778]]){
      s+=box(a,231,b-a,43,8,"#bed2d9")+box(a,228,b-a,42,8,"#e4eef1","#b0c5cf",2);
      const count=Math.floor((b-a-30)/23);
      s+=repeat(count,i=>chair(a+19+i*23,249,180));
      s+=plant(b-16,248);
    }
    s+=plant(53,244)+plant(853,299)+plant(852,135)+plant(762,419);
    s+=tag(856,63,'<path d="M0 -12L7 8L0 4L-7 8Z" fill="#63808c"/>'+text(0,25,"N",12));
    s+=box(794,417,72,2,0,"#648390")+box(794,414,2,7,0,"#648390")+box(864,414,2,7,0,"#648390")+text(830,408,"3 m",12,"#648390");
    return s;
  }
  function marker(p,letter,color) {
    const [x,y]=xy(p);
    return tag(x,y,circle(0,1,15,"#12385230")+circle(0,0,14,color,"white",2.5)+text(0,5,letter,14,"white",700));
  }
  function preview(r,f){
    const sections=[];
    function add(level,points) {if(f===level&&points.length>1)sections.push(points);}
    function journey(id1,id2) {
      const a=stations[id1][0],b=stations[id2][0],p=position(id1),q=position(id2);
      if(a===b)add(a,[p,...route(a,p,q,r.faults.closure)]);
      else {
        add(a,[p,...route(a,p,lobby,r.faults.closure),car]);
        add(b,[car,lobby,...route(b,lobby,q,r.faults.closure)]);
      }
    }
    if(r.phase==="ready"||r.phase==="load")journey(r.job.from,r.job.to);
    if(r.phase==="drive"||r.phase==="ready"){
      add(r.floor,[r.pos,...r.path,...(r.needsLift?[car]:[])]);
      if(r.needsLift)add(stations[r.target][0],[car,lobby,...route(stations[r.target][0],lobby,position(r.target),r.faults.closure)]);
    }
    if(r.booking){
      const b=r.booking;
      if(r.phase==="enter"||r.phase==="call")add(b.from,[r.pos,car]);
      add(b.to,[r.phase==="exit"?r.pos:car,lobby,...route(b.to,lobby,position(r.target),r.faults.closure)]);
    }
    return sections.map(points=>`<polyline points="${line(points)}" fill="none" stroke="#c4eee4" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/><polyline points="${line(points)}" stroke-width="3.5" fill="none" stroke="#00866d" stroke-dasharray="7 8" stroke-linecap="round" stroke-linejoin="round"/>`).join("");
  }
  let key="", cache="", last="";
  function draw(r,f){
    const [x,y]=xy(r.pos);
    const next=[r.index,f].join();
    const signature=[next,x,y,r.phase,r.yaw,r.alert,r.hold,r.stop,...Object.values(r.faults)].join();
    if(last===signature)return;
    last=signature;
    if(next!==key){cache=bg(f,r);key=next;plan.innerHTML=cache+'<g id="paths"/>';}
    let s=preview(r,f);
    if(r.faults.closure)s+=tag(435,192,box(-42,-13,84,26,6,"#fff3df","#d07d1c")+text(0,5,"Closed",14,"#995418"));
    for(const [id,c,color] of [[r.job.from,"A","#007e6d"],[r.job.to,"B","#5362b0"]])
      if(stations[id][0]===f)s+=marker(position(id),c,color);
    if(r.faults.busy || r.faults.door || r.faults.offline)s+=tag(744,154,box(-48,-12,96,24,4,"#fdf0dc","#d68a27")+text(0,4,r.faults.offline?"Offline":r.faults.busy?"Occupied":"Door shut",13,"#955318"));
    if(r.floor===f){
      const color=r.halted?"#bf4036":"#047760";
      if(r.faults.person) s+=tag(x+40*Math.cos(r.yaw),y+40*Math.sin(r.yaw),circle(0,0,15,"#ffebca")+circle(0,-5,4,"#ae6017")+box(-7,0,14,8,4,"#ae6017"));
      s+=tag(x,y,circle(0,0,31,color+"18",color+"55",1.5)+circle(0,0,23,color+"26")+circle(0,0,17,color,"white",3)
        +'<path d="M-7 -8 L10 0 -7 8 -4 0Z" fill="white"/>',r.yaw*180/Math.PI);
    }
    document.getElementById("paths").innerHTML=s;
  }
  return {draw};
})();
