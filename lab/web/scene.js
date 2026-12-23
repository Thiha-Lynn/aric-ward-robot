"use strict";
function makeView(host){
 const T=THREE,PI=Math.PI,group=()=>new T.Group(),vec=(...a)=>new T.Vector3(...a);
 const scene=new T.Scene(),camera=new T.OrthographicCamera(-20,20,12,-12,.03,220);
 const renderer=new T.WebGLRenderer({alpha:true,antialias:true,preserveDrawingBuffer:false});
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.7));
 renderer.shadowMap.enabled=true;renderer.shadowMap.type=T.PCFSoftShadowMap;
 host.appendChild(renderer.domElement);
 scene.add(new T.HemisphereLight(0xfafdff,0xc6d4e1,1.68));
 const sun=new T.DirectionalLight(0xfff5e7,1.8);sun.position.set(8,28,20);
 sun.target.position.set(19,0,10);scene.add(sun,sun.target);sun.castShadow=true;
 sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-24,right:24,top:19,bottom:-19,near:1,far:75});sun.shadow.normalBias=.017;sun.shadow.bias=-.0002;
 const cube=new T.BoxGeometry(),cyl=new T.CylinderGeometry(.5,.5,1,24),sphere=new T.SphereGeometry(.5,12,10);
 const mats=new Map();
 function material(color){
   if(!mats.has(color))mats.set(color,new T.MeshStandardMaterial({color,roughness:.78}));
   return mats.get(color);
 }
 // Static furniture is instanced by geometry, with per-instance paint.
 const buffers=new Map(),dummy=new T.Object3D();
 function place(parent,geometry,x,z,y,w,d,h,color,rz=0,ry=0,rx=0){
   const obj=parent?new T.Mesh(geometry,material(color)):dummy;
   obj.scale.set(w,h,d);obj.position.set(x,y,z);obj.rotation.set(rx,ry,rz);
   if(parent){obj.castShadow=true;obj.receiveShadow=true;parent.add(obj);return obj;}
   obj.updateMatrix();
   if(!buffers.has(geometry))buffers.set(geometry,[]);
   buffers.get(geometry).push([obj.matrix.clone(),new T.Color(color)]);
 }
 const box=(...p)=>place(null,cube,...p),round=(...p)=>place(null,cyl,...p);
 const white=0xf8fbfd,teal=0x087d79,blue=0x357988,steel=0x85a6b5,navy=0x183747,wood=0xeac49a;
 let floorGroup=group(),doors=[],labels=[],level=0,cutaway=false;
 const labelsEl=document.getElementById("labels");
 function build(f){
   scene.remove(floorGroup);floorGroup.traverse(o=>{if(o.isInstancedMesh)o.dispose();});
   floorGroup=group();scene.add(floorGroup);labels=[];doors=[];labelsEl.replaceChildren();level=f;cutaway=view===1;
   box(19,9.85,-.23,36.36,18.08,.4,0x76919e);
   box(19,9.85,-.058,36.14,17.84,.12,0xe6edef);
   for(let x=2;x<37;x++)box(x,9.85,.005,.012,17.65,.005,0xcad9de);
   for(let y=2;y<19;y++)box(19,y,.005,36,.012,.005,0xcad9de);
   for(const [x,y,w,d,c] of [[7.5,3.8,12.8,5.4,0xcde7df],[20.65,3.8,13.1,5.4,0xd3e9ef],[31,4.85,3,3.4,0xb6ccd2],[4.5,16.56,6.8,4.08,0xcddfe5],[13.45,16.56,10.7,4.08,0xd1e7eb],[24.85,16.56,11.7,4.08,0xe8ddce]])box(x,y,.01,w,d,.012,c);
   for(const y of [7.22,13.78])box(19,y,.013,35.6,.06,.006,0x8fc8bf);
   for(const b of SITE.boxes){
     let {x,y,w,d,h,kind}=b;
     if(kind==="wall"||kind==="lift"){
       const vertical=w<d;
       const height=cutaway?.29:kind==="lift"?2.15:y===1?2.24:y>18?.72:1.3;
       box(x,y,height/2,w,d,height,kind==="lift"?0x94b0bf:0xf3f7f7);
       box(x,y,.10,w+.028,d+.028,.13,steel);
       box(x,y,height-.19,w+.018,d+.018,.13,kind==="lift"?navy:f===1?0x55afac:0x638dcb);
       box(x,y,height,w+.03,d+.03,.05,white);
       if(!cutaway&&y===1&&!vertical)for(let i=3;i<36;i+=3){
         box(i,y+.1,1.12,2.46,.06,1.43,0x86bdcf);
         box(i,y+.13,1.12,.052,.05,1.46,white);box(i,y+.14,.43,2.58,.18,.07,white);
       }
     }else if(kind==="seats"){
       const n=Math.floor(w/.85);
       box(x,y,.27,w-.12,.7,.14,steel);
       for(let i=0;i<n;i++)for(let sign of [-1,1]){
         let a=x-w/2+(i+.5)*w/n;
         box(a,y+sign*.40,.49,.70,.62,.15,blue);
         box(a,y+sign*.105,.73,.70,.13,.53,i%3?0x558fa4:0x237679);
         box(a,y+sign*.40,.23,.1,.35,.46,0x76919e);
       }
     }else if(kind==="counter"){
       box(x,y,.52,w,d,1.04,white);box(x,y,1.06,w+.06,d+.06,.085,wood);
       for(let i=-1.5;i<=1.5;i++)box(x+i,y,0.72,.88,d+.02,.24,0x48999c);
       box(x+.45,y,1.34,.61,.09,.43,navy);box(x+.45,y,1.18,.06,.12,.22,steel);
       for(let i=0;i<4;i++)round(x-1.55+i*.25,y,1.24,.14,.14,.27,i%2?white:teal);
     }else if(kind==="unit"){
       if(f===2||x>9&&x<19&&y>13){
         for(let a of [-.44,.44])for(let d of [-.85,.85])round(x+a,y+d,.25,.115,.115,.50,navy);
         box(x,y,.5,1.19,2.18,.20,steel);box(x,y,.7,1.13,2.12,.23,white);
         box(x,y+.30,.83,1.14,1.41,.088,x<18?0x83c6d4:0x94cabb);
         box(x,y-.73,.88,.84,.42,.135,white);
         for(const z of [-1.06,1.06])box(x,y+z,.8,1.19,.08,.47,0x8cb7c6);
       }else{
         box(x,y,.56,1.18,2.14,1.1,0xc5d8dd);
         box(x,y,1.125,1.20,2.18,.06,white);
         for(let j=0;j<4;j++)for(let i=0;i<2;i++)box(x-.27+i*.54,y-.75+j*.5,1.22,.44,.34,.15,[teal,0x7298bd,wood][(i+j)%3]);
       }
     }else if(kind==="plant"){
       round(x,y,.32,.57,.57,.64,white);
       for(let i=0;i<6;i++)place(null,sphere,x+.16*Math.cos(i*PI/3),y+.16*Math.sin(i*PI/3),.92,.31,.3,.92,i%2?0x449b77:0x72b485,.45,i*PI/3);
     }else if(kind==="charger"){
       box(x,y,.41,1,.54,.82,navy);box(x,y-.28,.61,.64,.012,.08,0x54efcb);
     }
   }
   for(const x of [9,21,31,4,15,26]){
     const y=[9,21,31].includes(x)?6.58:14.42;
     for(const side of [-1,1])box(x+side*.983,y,cutaway?.16:.71,.105,.24,cutaway?.32:1.42,x===31?navy:teal);
     box(x,y,.018,1.9,.23,.016,x===31?steel:0x6cbcb4);
   }
   for(const sign of [-1,1]){
     const door=place(floorGroup,cube,31+sign*.465,6.57,cutaway?.21:1,.93,.085,cutaway?.42:2,0xb0c2cc);doors.push(door);
   }
   for(const [geometry,items] of buffers){
     const obj=new T.InstancedMesh(geometry,material(0xffffff),items.length);
     items.forEach(([m,c],i)=>{obj.setMatrixAt(i,m);obj.setColorAt(i,c);});
     obj.castShadow=true;obj.receiveShadow=true;floorGroup.add(obj);
   }
   buffers.clear();
   function label(id,name,x,z,y){
     const el=document.createElement("span");el.textContent=name;labelsEl.appendChild(el);
     labels.push({el,id,name,p:vec(x,y,z)});
   }
   for(const [id,[l,x,z,name]] of Object.entries(Ward.stations))if(l===f)label(id,name,id==="dock"?6.25:x,z<8?3.5:16.4,1.64);
   label("lift","Lift A",31,4.75,2.35);
 }
 const bot=group(),tires=[];
 scene.add(bot);
 const part=(...p)=>place(bot,cube,...p);
 part(0,0,.16,.6,.334,.13,navy);part(0,0,.248,.60,.45,.036,teal);
 part(0,0,.47,.534,.39,.4,white);part(0,0,.595,.545,.399,.047,teal);
 const lid=part(0,0,.68,.54,.406,.031,white);
 for(const x of [-.14,.14])for(const s of [-1,1]){
   const wheel=group();wheel.position.set(x,.11,s*.199);bot.add(wheel);tires.push(wheel);
   place(wheel,cyl,0,0,0,.204,.204,.048,0x14252d,0,0,PI/2);
   for(let i=0;i<24;i++){
     const a=i*PI/12;
     place(wheel,cube,.105*Math.sin(a),0,.105*Math.cos(a),.020,.046,.010,0x22343c,-a);
   }
   place(wheel,cyl,0,.027*s,0,.127,.127,.012,0x98b2bd,0,0,PI/2);
   place(wheel,cube,0,.036*s,0,.083,.012,.02,navy);
 }
 for(const s of [-1,1]){
   part(0,s*.199,.437,.14,.016,.044,teal);part(0,s*.199,.437,.044,.016,.14,teal);
 }
 part(-.279,0,.547,.03,.184,.128,navy);part(-.295,0,.548,.006,.13,.047,0x8ce4d0);
 part(.296,0,.117,.018,.143,.049,0x0e202c);
 part(.305,0,.120,.002,.116,.006,0x60b8fa);
 part(.305,0,.112,.002,.083,.005,0xebac4f);
 place(bot,cyl,.175,0,.75,.11,.11,.057,navy);
 place(bot,cyl,-.15,.122,.71,.05,.05,.04,0xe9514c);
 const pulse=place(bot,cyl,.16,0,.79,.065,.065,.009,0x43fbd4);
 const halo=new T.Mesh(new T.RingGeometry(.43,.48,56),new T.MeshBasicMaterial({color:0x008b74,side:T.DoubleSide}));
 halo.rotation.x=-PI/2;halo.position.y=.05;bot.add(halo);
 const human=group();scene.add(human);
 place(human,cyl,0,0,.93,.45,.45,.84,0xe59440);
 place(human,sphere,0,0,1.55,.39,.39,.44,0x976245);
 for(const s of [-1,1])place(human,cyl,s*.107,0,.28,.16,.16,.55,navy);
 const obstruction=group();scene.add(obstruction);
 place(obstruction,cube,18,8,.48,.28,2.64,.96,0xf3ac53);
 for(let i=0;i<4;i++)place(obstruction,cube,18,7+i*.66,.5,.3,.3,.99,white);
 const line=(color,opacity=1)=>{const l=new T.LineSegments(new T.BufferGeometry(),new T.LineBasicMaterial({color,transparent:true,opacity}));scene.add(l);return l;};
 const rays=line(0x03bfa0,.28),lowRays=line(0x307fdb,.48),floorRays=line(0xd16c17,.58);
 function replaceLines(l,p){l.geometry.dispose();l.geometry=new T.BufferGeometry().setFromPoints(p);}
 const road=new T.InstancedMesh(cube,new T.MeshBasicMaterial({color:0x019f86}),512);road.frustumCulled=false;scene.add(road);
 function setPath(pts){
   let n=0;
   for(let i=1;i<pts.length&&n<510;i++){
     const a=pts[i-1],b=pts[i],dx=b.x-a.x,dz=b.y-a.y;
     const d=Math.hypot(dx,dz);if(!d)continue;
     const count=Math.ceil(d/.5);
     for(let k=0;k<count&&n<510;k++){
       const u=(k+.5)/count;
       dummy.position.set(a.x+dx*u,.044,a.y+dz*u);
       dummy.rotation.set(0,-Math.atan2(dz,dx),0);dummy.scale.set(.73*d/count,.027,.105);
       dummy.updateMatrix();road.setMatrixAt(n++,dummy.matrix);
     }
   }
   road.count=n;road.instanceMatrix.needsUpdate=true;
 }
 function simulatedRanges(x,y,heading){
   const result=[];
   for(let i=0;i<144;i++){
     const a=heading+2*PI*i/144,dx=Math.cos(a)||1e-9,dy=Math.sin(a)||1e-9;
     let end=10;
     for(const b of SITE.boxes){
       const u=(b.x-x)/dx,v=(b.y-y)/dy,du=b.w/2/Math.abs(dx),dv=b.d/2/Math.abs(dy);
       const front=Math.max(u-du,v-dv);
       if(front>0&&front<end&&front<=Math.min(u+du,v+dv))end=front;
     }
     result.push([a,end]);
   }
   return result;
 }
 let azimuth=.14,elevation=.83,frame=41.5,focus=vec(19,0,9.85),view=0,drag,previous,dirty=true,lastKey="",lastScan=0;
 function reset(){view=0;azimuth=.14;elevation=.83;frame=41.5;focus.set(19,0,9.85);dirty=true;}
 function zoom(factor){frame=Math.max(2.3,Math.min(64,frame*factor));dirty=true;}
 const c=renderer.domElement;
 c.onpointerdown=e=>{drag=[e.clientX,e.clientY];c.setPointerCapture(e.pointerId);};
 c.onpointerup=c.onpointercancel=()=>drag=null;
 c.oncontextmenu=e=>e.preventDefault();
 c.onpointermove=e=>{
   if(!drag)return;const dx=e.clientX-drag[0],dy=e.clientY-drag[1];drag=[e.clientX,e.clientY];
   if(e.shiftKey||e.buttons===2){
     view=0;focus.x-=(dx*Math.cos(azimuth)+dy*Math.sin(azimuth))*frame/c.clientWidth;
     focus.z-=(dy*Math.cos(azimuth)-dx*Math.sin(azimuth))*frame/c.clientWidth;
   }else{
     azimuth-=dx*.006;elevation=Math.min(1.565,Math.max(.16,elevation+dy*.006));
   }
   dirty=true;
 };
 c.onwheel=e=>{e.preventDefault();zoom(Math.exp(Math.sign(e.deltaY)*.13));};
 new ResizeObserver(()=>{renderer.setSize(host.clientWidth,host.clientHeight,false);dirty=true;}).observe(host);
 function choose(i){reset();view=i;if(i===1){frame=5.8;elevation=.53;azimuth=-.78;}if(i===2){elevation=1.569;azimuth=0;}}
 function update(s,f,flags,now){
   if(f!==level||cutaway!==(view===1)){build(f);dirty=true;}
   const key=[s.x,s.y,s.yaw,s.phase,s.floor,s.locked,s.plans,s.job.from,s.lift,s.alert,flags.names,flags.rays,flags.route,JSON.stringify(s.faults),s.path?.length].join(",");
   if(!dirty&&key===lastKey&&(!flags.rays||now-lastScan<125))return;
   dirty=false;lastKey=key;
   const on=f===s.floor;bot.visible=on;bot.position.set(s.x,0,s.y);bot.rotation.y=-s.yaw;
   // Approximate wheel rotation from planar body motion. A positive screen
   // heading change turns toward +Z, so the wheel at +Z travels less.
   if(previous&&previous.floor===s.floor){
     const dx=s.x-previous.x,dz=s.y-previous.y,angle=s.yaw-previous.yaw;
     const turn=Math.atan2(Math.sin(angle),Math.cos(angle)),mid=previous.yaw+turn/2;
     const advance=dx*Math.cos(mid)+dz*Math.sin(mid);
     if(Math.hypot(dx,dz)<.75&&s.phase!=="reset"&&s.phase!=="ready"){
       for(const wheel of tires)wheel.rotation.z-=(advance-turn*wheel.position.z)/.11;
     }
   }
   previous={x:s.x,y:s.y,yaw:s.yaw,floor:s.floor};
   lid.rotation.z=s.locked?0:.85;lid.position.y=s.locked?.68:.882;
   pulse.material.color.set(s.alert?0xe64845:0x43fbd4);
   const open=on&&["enter","exit"].includes(s.phase)&&!s.faults.door;
   doors.forEach((d,i)=>d.position.x=31+(i?1:-1)*(open?1.44:.465));
   human.visible=on&&!!s.faults.person;human.position.set(s.x+1.25*Math.cos(s.yaw),0,s.y+1.25*Math.sin(s.yaw));
   obstruction.visible=!!s.faults.closure;
   road.visible=on&&flags.route;
   let path=s.path||[];
   if(s.backend&&path.length){
     let best=Infinity,from=0;
     path.forEach((p,i)=>{const d=Math.hypot(p.x-s.x,p.y-s.y);if(d<best){best=d;from=i;}});
     const trimmed=path.slice(from),simplified=[];
     let ref={x:s.x,y:s.y};
     for(const p of trimmed)if(Math.hypot(p.x-ref.x,p.y-ref.y)>.32){simplified.push(p);ref=p;}
     if(trimmed.length&&ref!==trimmed.at(-1))simplified.push(trimmed.at(-1));
     path=simplified;
   }
   setPath([{x:s.x,y:s.y},...path]);
   rays.visible=on&&flags.rays;lowRays.visible=floorRays.visible=rays.visible&&!!s.backend;
   if(rays.visible&&now-lastScan>100){
     const x=s.x+.175*Math.cos(s.yaw),y=s.y+.175*Math.sin(s.yaw);
     const pts=[],scan=s.scan||simulatedRanges(x,y,s.yaw);
     for(const [a,d] of scan)if(d>.05&&d<=12)pts.push(vec(x,.79,y),vec(x+d*Math.cos(a),.79,y+d*Math.sin(a)));
     replaceLines(rays,pts);
     const fx=s.x+.305*Math.cos(s.yaw),fy=s.y+.305*Math.sin(s.yaw);
     for(const [l,samples,h,t] of [[lowRays,s.near_fan,.12,0],[floorRays,s.down_fan,.115,.104719755]]){
       const lines=[];
       for(const [a,d] of samples||[]){
         const along=d*Math.cos(a-s.yaw),side=d*Math.sin(a-s.yaw),forward=along*Math.cos(t);
         const dx=forward*Math.cos(s.yaw)-side*Math.sin(s.yaw),dy=forward*Math.sin(s.yaw)+side*Math.cos(s.yaw);
         lines.push(vec(fx,h,fy),vec(fx+dx,h-along*Math.sin(t),fy+dy));
       }
       replaceLines(l,lines);
     }
     lastScan=now;
   }
   if(view===1)focus.set(s.x,.45,s.y);
   const W=host.clientWidth,H=host.clientHeight;
   const width=Math.max(frame,frame*(W/H)*.53);
   camera.left=-width/2;camera.right=width/2;camera.top=width*H/W/2;camera.bottom=-camera.top;
   camera.position.set(Math.sin(azimuth)*Math.cos(elevation),Math.sin(elevation),Math.cos(azimuth)*Math.cos(elevation)).multiplyScalar(57).add(focus);
   camera.lookAt(focus);camera.updateProjectionMatrix();camera.updateMatrixWorld();
   for(const l of labels){
     const v=l.p.clone().project(camera);
     const x=(v.x+1)*W/2,y=(1-v.y)*H/2;
     const role=l.id===s.job.from?"a":l.id===s.job.to?"b":"";
     const compact=W<530;
     l.el.hidden=!flags.names||x<12||x>W-12||y<13||y>H||compact&&!role&&l.id!=="lift"&&l.id!=="dock";
     l.el.style.left=x+"px";l.el.style.top=y+"px";l.el.className=role;
     l.el.textContent=(role?role.toUpperCase()+" · ":"")+l.name;
   }
   renderer.render(scene,camera);
 }
 return {update,zoom,choose,reset,get view(){return view;}};
}
