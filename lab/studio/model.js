// Y up, +Z nose. Millimetres in the product, metres in the building.
const T=THREE,PI=Math.PI,V=(...a)=>new T.Vector3(...a),tau=2*PI;
const ice=0xe9f2f7, snow=0xf9fcff, metal=0x92aaba,dark=0x173047,ink=0x101e2c,black=0x081521,teal=0x008c88,mint=0x4dfed1,gold=0xffb343,red=0xf64737,blue=0x2e81ee,brass=0xedaf58,steel=0x536e80;
function group(parent,name,x=0,y=0,z=0){const g=new T.Group();g.name=name;g.position.set(x,y,z);parent?.add(g);return g}
const geos=new Map(),mats=new Map();
function cached(key,fn){if(!geos.has(key))geos.set(key,fn());return geos.get(key)}
function mat(c){if(!mats.has(c))mats.set(c,new T.MeshStandardMaterial({color:c,roughness:.49,metalness:[metal,steel,brass].includes(c)?.39:.09,emissive:c===mint?0x1f987a:0}));return mats.get(c)}
function mesh(p,geo,c,x,y,z){let a=new T.Mesh(geo,typeof c==='object'?c:mat(c));a.position.set(x,y,z);a.castShadow=a.receiveShadow=true;p.add(a);return a}
function box(p,c,x,y,z,w,h,d,r=0){
 let geo=cached('cube',()=>new T.BoxGeometry());
 if(r){r=Math.min(r,w*.49,h*.49,d*.49);geo=cached([w,h,d,r].join(','),()=>{
 const g=new T.BoxGeometry(w,h,d,6,6,6),a=g.attributes.position,n=g.attributes.normal;
 for(let i=0;i<a.count;i++){
 let q=V().fromBufferAttribute(a,i),dims=[w,h,d],b=V();
 for(let j=0;j<3;j++){let half=dims[j]/2, t=q.getComponent(j)/half;
 b.setComponent(j,Math.sign(t)*(half-r));q.setComponent(j,t===0?0:Math.sign(t)*(half-r+Math.max(0,(Math.abs(t)*3-1)/2)*r))}
 for(let j=0;j<3;j++)if(!q.getComponent(j))b.setComponent(j,0)
 let u=q.sub(b).normalize();n.setXYZ(i,...u.toArray());b.addScaledVector(u,r);a.setXYZ(i,...b.toArray())
 }return g})}
 let a=mesh(p,geo,c,x,y,z);if(!r)a.scale.set(w,h,d);return a
}
function cyl(p,c,x,y,z,r,h,axis='y',n=32){let a=mesh(p,cached('c'+n,()=>new T.CylinderGeometry(1,1,1,n)),c,x,y,z);a.scale.set(r,h,r);if(axis==='x')a.rotation.z=PI/2;if(axis==='z')a.rotation.x=PI/2;return a}
function ball(p,c,x,y,z,w,h=w,d=w){let a=mesh(p,cached('s',()=>new T.SphereGeometry(1,18,12)),c,x,y,z);a.scale.set(w,h,d);return a}
function pipe(p,c,pts,r){let curve=new T.CatmullRomCurve3(pts.map(q=>V(...q)));return mesh(p,new T.TubeGeometry(curve,32,r,8,false),c,0,0,0)}
function label(p,s,c,x,y,z,w,h,side=0){
 let a=group(p,s,x,y,z);a.rotation.y=side;if(side===9)a.rotation.set(-PI/2,0,0);
 a.userData.label={s,c,w,h};if(typeof document==='undefined')return a;
 const can=document.createElement('canvas');can.width=512;can.height=Math.max(52,512*h/w);let ctx=can.getContext('2d');ctx.font='bold '+can.height*.82+'px Arial';ctx.textAlign='center';ctx.textBaseline='middle';ctx.fillStyle='#'+c.toString(16).padStart(6,'0');ctx.fillText(s,256,can.height*.53,508);
 const map=new T.CanvasTexture(can);map.colorSpace=T.SRGBColorSpace;
 let m=mesh(a,new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map,transparent:true,depthWrite:false}),0,0,0);m.castShadow=false;return a
}
const parts={},cats=['Body','Drive','Power','Control','Sensing','Delivery','Options'],boards=[],wheels=[],root=group(null,'ARIC C');
function part(id,cat,title,spec,desc,link,x,y,z,dx=0,dy=0,dz=0){
 let p=group(root,title,x,y,z);p.userData={id,cat,title,spec,desc,link,home:[x,y,z],delta:[dx,dy,dz]};parts[id]=p;return p
}
function explode(t){for(const p of Object.values(parts)){const {home,delta}=p.userData;p.position.fromArray(home).addScaledVector(V(...delta),t)}}
const body=part('body',0,'Service enclosure','534 × 390 mm footprint','The washable outer panels shield the cargo and electronics. Remove the side skins to reach the frame and looms. Corner radii and panel joints are illustrative.','Frame · Cargo tray',0,469,0,-460,180,-165);
for(const k of [-1,1]){
 box(body,ice,k*188,0,0,14,387,515,7);box(body,snow,0,0,k*260,377,387,14,7);
 for(const l of [-1,1])box(body,ice,k*182,0,l*254,26,388,26,12);
 box(body,teal,k*196,36,0,3,95,26);box(body,teal,k*196,36,0,3,26,95);
 label(body,'ARIC',dark,k*197,-45,0,135,39,k*PI/2);
 for(let j=0;j<10;j++)box(body,steel,k*196,-135,(j-4.5)*19,3,35,7,1);
 for(const z of [-216,216])for(const y of [-163,163])cyl(body,metal,196*k,y,z,4,3,'x',8)
}
box(body,dark,0,153,0,398,26,540,12);box(body,teal,0,144,0,399,8,541,3);
box(body,dark,0,-36,269,238,105,13,6);box(body,teal,0,-36,277,218,88,4,2);
label(body,'ARIC',snow,0,-34,280,168,54);label(body,'WARD   /   01',dark,0,-122,268,160,24);
const lid=part('lid',0,'Lift-off lid','Top service access','Carries the roof sensor and the emergency button. The visual lift shows the service clearance concept. A physical lid needs cable strain relief.','Interlock · Roof scanner',0,683,0,0,470,0);
box(lid,steel,0,-18,0,398,9,536,4);box(lid,snow,0,0,0,405,32,545,15);
box(lid,dark,0,16,-65,184,5,44,2);box(lid,metal,0,19,-65,150,4,10,2);
const light=part('led',0,'Status bar','Signal concept','Shows progress and attention states. Text on the interface repeats the meaning of each colour.','Pico 2 · HMI',0,625,273,0,320,210);
box(light,black,0,0,0,298,19,8,4);let lamp=box(light,mint,0,0,5,266,8,4,2);lamp.material=lamp.material.clone();
const frame=part('frame',0,'Aluminium frame','600 mm base length','Carries the motor mounts and keeps the removable battery low. The rails define the service envelope. Validate loads and tip stability before machining.','Body · Axles · Battery',0,0,0);
box(frame,steel,0,65,0,314,15,570,7);box(frame,dark,0,228,0,415,17,579,6);
for(let k of [-1,1]){
 box(frame,metal,k*149,146,0,16,145,545,6);
 for(let l of [-1,1]){
 box(frame,metal,k*165,445,l*232,19,425,19,3);box(frame,steel,k*165,445,l*243,6,400,3);
 cyl(frame,brass,k*165,660,l*232,7,5,'y',6)
 }}
const bumper=part('bumper',4,'Contact bumper','Perimeter switches','A physical touch requests a stop when perception misses an obstacle. It cannot prevent the initial contact. The switches are lab candidates.','Safety input · Motion inhibit',0,248,0,0,12,380);
box(bumper,dark,0,0,0,450,36,600,17);box(bumper,teal,0,4,0,452,9,602,4);
for(let k of [-1,1])for(let l of [-1,1])box(bumper,metal,k*169,0,l*299,25,12,6,2);
for(let k of [-1,1]){
 let side=k>0?'Port':'Starboard',suffix=k>0?'L':'R';
 for(let s of [-1,1]){
 let q=part('wheel'+suffix+(s>0?'F':'R'),1,side+(s>0?' front':' rear')+' wheel','Ø 220 mm · 24 treads','The 204 mm core carries 24 transverse blocks. The linked pair climbed a rigid 20 mm strip in the model. Real tire deformation and elevator gaps need separate testing.','Hub · Side drive',k*199,110,s*140,k*375,-30,s*100);
 wheels.push(q);cyl(q,black,0,0,0,102,48,'x',48);
 for(let j=0;j<24;j++){let a=j*PI/12;box(q,ink,0,105*Math.cos(a),105*Math.sin(a),48,10,20,2).rotation.x=a}
 for(let sign of [-1,1]){cyl(q,steel,sign*24,0,0,73,4,'x');cyl(q,metal,sign*27,0,0,64,4,'x');cyl(q,dark,sign*30,0,0,47,4,'x')}
 cyl(q,teal,k*32,0,0,28,6,'x');cyl(q,metal,k*36,0,0,16,5,'x',8);
 for(let i=0;i<6;i++){let a=i*PI/3;cyl(q,black,k*31,55*Math.cos(a),55*Math.sin(a),6,5,'x',6);cyl(q,metal,k*33,38*Math.cos(a),38*Math.sin(a),5,5,'x',6)}
 }
 let q=part('drive'+suffix,1,side+' transmission','1:1 chain · 280 mm wheelbase','Equal sprockets connect both wheels on one side. The motor drives the rear shaft. Guards, bearings and chain tension need physical fit checks.','Motor · Two hubs',k*166,110,0,k*184,-25,0);
 for(let s of [-1,1]){
 cyl(q,metal,0,0,s*140,45,12,'x');cyl(q,dark,0,0,s*140,29,16,'x');cyl(q,brass,0,0,s*140,11,46,'x');
 for(let i=0;i<18;i++)box(q,steel,0,45*Math.cos(i*tau/18),s*140+45*Math.sin(i*tau/18),14,8,8).rotation.x=i*tau/18;
 for(let j=0;j<28;j++){box(q,ink,0,s*48,j*10-135,13,7,9);cyl(q,metal,0,s*48,j*10-135,2.5,15,'x',8)}
 }
 let motor=part('motor'+suffix,1,side+' gearmotor','MY1016Z candidate · 24 V · 75 rpm','The gearbox trades speed for torque. The simulation limits each linked side to 12 N·m. Confirm the candidate shaft, braking behaviour and current under load.','MDDS30 · Encoder · Sprocket',k*83,123,-138,k*92,0,-264);
 cyl(motor,steel,0,0,0,46,116,'x');cyl(motor,metal,k*54,0,0,53,30,'x');cyl(motor,dark,-k*58,0,0,42,10,'x');
 for(let i=0;i<12;i++){let a=i*PI/6;box(motor,metal,-k*6,46*Math.cos(a),46*Math.sin(a),76,4,6).rotation.x=a}
 box(motor,steel,0,-45,0,97,9,118,4);
 let enc=part('enc'+suffix,1,side+' encoder','Shaft feedback','Pulses estimate shaft speed and travel. Disagreement between sides can indicate a stall. Wheel slip can still produce misleading odometry.','Gearmotor → Pico 2',k*14,123,-138,k*62,72,-410);
 cyl(enc,teal,0,0,0,30,12,'x');cyl(enc,metal,0,0,0,12,16,'x');
 for(let i=0;i<12;i++)cyl(enc,black,0,22*Math.cos(i*PI/6),22*Math.sin(i*PI/6),3,13,'x',8)
}
let pack=part('pack',2,'Traction battery','24 V nominal · chemistry TBD','Provides traction power. The pack, charger and motor controller must be checked together for current limits and regenerative braking.','Battery monitor → Distribution',0,140,70,0,10,485);
box(pack,dark,0,0,0,263,127,266,10);
for(let i=-1;i<=1;i+=2){box(pack,steel,i*81,0,0,24,133,269,6);cyl(pack,i>0?red:ink,106*i,68,90,11,12)}
label(pack,'24 V',snow,0,0,134,96,34);
let charge=part('contacts',2,'Charging contacts','Dock interface concept','Two spring contacts illustrate alignment at the dock. A charging handshake and independent electrical protection still need engineering.','Dock PCB · Battery monitor',0,149,-289,0,0,-305);
box(charge,ink,0,0,0,210,65,18,6);for(let i of [-1,1])box(charge,brass,i*63,0,-11,46,36,6,3);
const stop=part('stop',2,'Emergency stop','Independent inhibit concept','The mushroom button requests a stop through an independent path. A supervised reset and a separate restart are required. This interactive example only changes the display.','Safety interface · Traction enable',119,722,-154,185,520,-119);
cyl(stop,gold,0,-17,0,43,10);cyl(stop,ink,0,-6,0,24,20);cyl(stop,red,0,12,0,33,18);cyl(stop,red,0,22,0,29,4);
let laser=part('roof',4,'Roof LiDAR','360° · X2 candidate','A horizontal scan measures ranges for mapping and localization. Objects below the scan plane require other sensors. The displayed rays illustrate coverage.','USB → ROS 2 → Nav2',0,750,175,0,620,130);
cyl(laser,steel,0,-36,0,60,24);cyl(laser,ink,0,-14,0,56,28);cyl(laser,black,0,7,0,46,18);cyl(laser,teal,0,17,0,54,5);cyl(laser,dark,0,25,0,55,12);cyl(laser,black,0,32,0,40,3);
label(laser,'360°',ice,0,34,0,48,18,9);
for(let i of [-1,1]){
 let q=part(i===1?'down':'low',4,i===1?'Floor scanner':'Low scanner',i===1?'115 mm · 6° pitch · 20 Hz model':'120 mm horizontal plane',i===1?'Three adjacent returns support a cable alert. With +0.2° drift every matching blank in the 10 mm, 4 mm noise study triggered too. The 20 Hz model requires a suitable borrowed sensor.':'The horizontal fan checks low obstacles. Comparing it with the tilted scan helps separate walls from floor objects. Both front devices are on loan in the Pi plan.','Sensor hub → Floor classifier',i*63,i===1?115:120,292,i*105,-5,635);
 box(q,ink,0,0,0,100,55,47,8);box(q,black,0,0,23,89,35,7,3);box(q,i===1?gold:mint,0,0,27,73,5,2);
 for(let s of [-1,1])cyl(q,metal,s*38,17,25,3,3,'z',6)
}
let tray=part('tray',5,'Removable cargo tray','0–5 kg modeled payload','Restraints hold a removable dummy load near the centre. Weigh the actual cargo and validate restraint strength and cleaning compatibility.','Latch · Lid switches',0,443,0,365,295,-145);
box(tray,metal,0,-10,0,312,15,440,6);
for(let k of [-1,1]){box(tray,ice,k*153,75,0,10,162,441,4);box(tray,teal,0,52,k*215,306,114,12,4)}
for(let i=0;i<3;i++){box(tray,snow,0,22+i*43,0,239,39,317,7);box(tray,i===1?gold:teal,0,22+i*43,159,188,14,3)}
box(tray,teal,0,130,0,92,3,28);box(tray,teal,0,130,0,28,3,92);
let latch=part('latch',5,'Latch and lid switches','Closed + locked feedback','The executive checks custody at pickup and receipt. A closed lid and an engaged latch require distinct feedback. The sender and receiver are simulated.','Cargo PCB → Mission manager',0,630,226,280,270,305);
box(latch,steel,0,0,0,112,35,42,4);box(latch,metal,0,22,0,35,26,24,3);
for(let i of [-1,1])box(latch,i>0?mint:gold,i*40,0,21,17,13,4);
let screen=part('screen',5,'Staff display','Rear interface · existing display','Shows the selected mission, handoff status and alerts. Staff authentication is simulated. The concept keeps patient information off the public display.','Pi 5 · Mission manager',0,547,-280,0,285,-380);
box(screen,ink,0,0,0,192,136,24,12);box(screen,teal,0,0,-13,176,116,4,2);
label(screen,'WARD A',snow,0,21,-16,136,23,PI);label(screen,'01    /    SEALED',mint,0,-24,-16,135,16,PI);
// Functional board layouts. Copper graphics explain signal families, not PCB routing.
const boardData=[
['pi',3,'Raspberry Pi 5','4 GB · ROS 2 host','Runs the mission manager and navigation stack. Nav2 turns a destination into velocity requests. Test CPU load and cooling on a real Pi.','Scans → Nav2 → Pico 2',0x00795e],
['pico',3,'Pico 2 controller','Encoder interface · command timeout','Reads shaft pulses, checks command freshness and coordinates the driver. A microcontroller watchdog does not replace independent motion isolation.','Pi 5 ↔ Encoders → Driver',0x00795e],
['driver',1,'Dual motor driver','Cytron MDDS30 candidate','Two power stages regulate the left and right motors. Verify inrush, thermal performance and energy returned to the supply while braking.','Protected bus → L / R motors',0x155686],
['power',2,'Power distribution','PCB 01 · rail conversion','Illustrates protected branches for traction, compute and auxiliary loads. Conversion losses, fusing and conductor sizes require the actual load measurements.','Battery → Driver + regulated loads',0x22456a],
['hub',4,'Sensor interface','PCB 03 · signal collection','The roof, low and down scans have different fields of view. Preserve frame IDs and timestamps before comparing the measurements.','Scanner streams → Pi 5',0x006469],
['cargo',5,'Cargo controller','PCB 04 · lock monitoring','Reads the lid and latch independently and reports their state. A failed verification keeps the handoff pending.','Latch ↔ Mission manager',0x12624b],
['hmi',3,'Display and audio','PCB 05 · HMI concept','Routes display status and optional audio notifications. Use accessible, redundant cues for staff. The HMI is outside the motion safety path.','Pi 5 → Staff display',0x494586],
['dock',2,'Dock interface','PCB 06 · charging concept','Illustrates monitoring alignment, contact state and charge status. The dock and battery need a verified matched charging solution.','Dock contacts ↔ Battery monitor',0x185178],
['safe',2,'Motion inhibit','PCB 07 · independent path','Represents isolation and brake requests independently of the navigation computer. No safety rating or electrical validation is implied.','Stop + bumper → Driver inhibit',0x9e422c],
['bms',2,'Battery monitor','BMS · matched pack','Represents cell supervision, pack temperature and fault reporting. Specify the actual BMS with the battery supplier.','Battery → Power distribution',0x116257]
];
function pcb(info,i){
 const [id,cat,title,spec,desc,link,color]=info;
 let p=part(id,cat,title,spec,desc,link,(i%3-1)*109,i===9?208:i<6?290:361,i===9?70:(i%3-1)*0+(Math.floor(i/3)%2?106:-98),(i%3-1)*116,85+Math.floor(i/3)*62,(i%2?1:-1)*95);
 if(i===9)p.position.x=p.userData.home[0]=0;
 boards.push(p);
 const W=id==='pico'?54:96,D= id==='pico'?92:126;
 box(p,color,0,0,0,W,2.4,D,1);
 for(let s of [-1,1])for(let t of [-1,1]){
 let x=s*(W/2-5),z=t*(D/2-5);
 cyl(p,brass,x,1.3,z,3.35,.5);cyl(p,black,x,1.7,z,1.95,.5);cyl(p,metal,x,-4,z,3.1,6,'y',6)
 }
 for(let k=0;k<16;k++){
 let x=((k%8)-3.5)*3,z=(k<8?1:-1),end=z*(D/2-9-(k%4)*3),t=x*1.7;
 box(p,0x61bd97,x,1.24,end*.41,.53,.06,Math.abs(end*.82));
 box(p,brass,(x+t)/2,1.26,end*.82,Math.abs(t-x)+.45,.08,.47);
 box(p,0x61bd97,t,1.24,end*.91,.45,.06,Math.abs(end*.18));
 cyl(p,brass,t,1.36,end,1,.24,'y',10)
 }
 const chip=(x,z,r)=>{
 box(p,black,x,3.25,z,r,3.8,r,.55);cyl(p,steel,x-r*.34,5.2,z-r*.34,1,.2);
 for(let k=0;k<8;k++)for(let s of [-1,1]){
 let t=(k-3.5)*r/10;box(p,metal,x+s*(r/2+1),2,z+t,2.3,.9,.78);box(p,metal,x+t,2,z+s*(r/2+1),.78,.9,2.3)}
 };
 const header=(x,n,start,gap=3.6)=>{box(p,ink,x,3,start+gap*(n-1)/2,6,3.5,n*gap);
 for(let k=0;k<n;k++)for(let t of [-1,1])box(p,brass,x+1.45*t,6,start+k*gap,1,8,1)};
 const terminal=(x,z,n,c)=>{for(let k=0;k<n;k++){let a=x+k*8;box(p,c,a,7,z,7.95,11,13);cyl(p,metal,a,12.6,z,2.7,.7);box(p,dark,a,13,z,4,.2,.6);box(p,ink,a,6,z+6.55,4,5,.21)}};
 const port=(x,z,w=16,h=13)=>{box(p,metal,x,h/2+1.5,z,w,h,17,1);box(p,black,x,h/2+1.5,z+8.6,w-2,h-2,.7);box(p,blue,x,h/2+1.5,z+9.1,w-4,2,1)};
 const cap=(x,z)=>{cyl(p,ink,x,8,z,5.2,13);cyl(p,metal,x,14.6,z,4.6,.6);box(p,steel,x,15,z,6,.1,.5);box(p,steel,x,15,z,.5,.1,6)};
 const fins=(x,z)=>{box(p,steel,x,5,z,27,5,36);for(let j=0;j<8;j++)box(p,metal,x-12+j*3.42,11,z,1.6,12,36)};
 for(let k=0;k<8;k++){let z=k*5-18;box(p,brass,-W*.31,2,z,5,1.6,2.6);box(p,ink,-W*.31,2.4,z,3,1.5,2.6)}
 chip(0,0,id==='pico'?15:21);
 if(id==='pi'){
 header(-41,20,-36);chip(24,-20,13);box(p,metal,0,6,0,18,2,18);
 port(-24,56,19,16);port(3,56,19,16);port(27,56,21,15);
 for(let z of [-32,-9,11])box(p,metal,44,4,z,11,6,14,1);
 box(p,ice,-19,3,-31,24,3,6);label(p,'GPIO',snow,-28,1.6,30,16,6,9)
 }else if(id==='pico'){header(-22,18,-32);header(22,18,-32);port(0,40,14,6);chip(0,-20,8)}
 else if(i===2||i===3||i===7||i===9){
 terminal(-32,48,9,i===2?teal:blue);fins(23,0);
 for(let k=0;k<3;k++){cap(-26+k*14,-37);cap(-28+k*13,29)}
 if(i===2)fins(-29,0);else {cyl(p,steel,-28,6,0,12,9);cyl(p,brass,-28,11,0,7,2)}
 }else if(i===8||i===5){
 terminal(-32,49,9,i===8?gold:teal);
 for(let s of [-1,1]){box(p,i===8?gold:blue,27*s,12,-8,20,22,38,2);label(p,'K'+(s+2),snow,27*s,23.2,-8,14,8,9)}
 chip(0,29,10);header(-39,7,-12)
 }else{for(let j=-1;j<=1;j++){port(j*24,56);chip(j*23,-30,11)}header(-41,14,-26);header(41,14,-26);box(p,ice,0,4,29,46,5,9)}
 for(let j=0;j<3;j++)box(p,[mint,red,gold][j],17+6*j-(i===1?14:0),2.2,i===1?19:37,3,2,2);
 label(p,'C  /  '+id.toUpperCase(),snow,0,1.65,-D/2+6,W-23,7,9);
 return p
}
boardData.forEach(pcb);
let cooler=part('fan',3,'Active cooler','Pi thermal management','Airflow removes heat from the host. Check clearance, blocked vents and throttling during long missions.','Pi 5 · Fan header',-109,308,-98,-310,145,-210);
box(cooler,steel,0,0,0,50,9,52,3);cyl(cooler,black,0,5,0,21,3);for(let j=0;j<7;j++)box(cooler,metal,12*Math.sin(j*tau/7),8,12*Math.cos(j*tau/7),7,3,15,1).rotation.y=j*tau/7+.4;
cyl(cooler,ink,0,9,0,8,4);
let sd=part('sd',3,'microSD card','32 GB · storage','Stores software, maps and logs. Archive data before replacing the operating system image.','Pi 5 · Storage',-109,286,-153,-330,65,-225);
box(sd,black,0,0,0,16,2,22,1);for(let i=-3;i<=3;i++)box(sd,brass,i*2,1,6,1.3,.2,7);
const extras=[
['imu','Inertial sensor','Orientation and acceleration can complement wheel odometry. Validate mounting and time synchronization.',0,392,0],
['depth','Depth camera','A point cloud could help detect overhangs missed by planar scans. Evaluate privacy and lighting.',0,556,277],
['wifi','Wireless antenna','Connects the mission service to an approved network. The elevator is currently a local mock.',-165,576,-155],
['audio','Speaker and microphone','Would provide spoken status and assistance requests. Audio capture is outside the simulation.',165,556,-148],
['nfc','NFC reader','Could check staff credentials at handoff. The demo does not authenticate real users.',0,421,-276],
['load','Load cell','Could check a change in cargo weight after pickup or delivery.',0,419,0],
['temp','Temperature probe','Could record tray conditions. The enclosure has no verified cold chain capability.',142,555,124],
['prox','Proximity pair','Short-range sensors could cover gaps near the bumper.',0,176,290],
['qr','QR imager','An optical code could reference a delivery without displaying patient information.',0,372,-275],
['dockir','Docking optics','Close-range markers could refine the final approach to the charging contacts.',0,202,-288]
];
extras.forEach(([id,t,desc,x,y,z],i)=>{
 let p=part(id,6,t,'Optional · outside base estimate',desc,'Proposed interface',x,y,z,(i%2?1:-1)*455,245+(i%5)*98,(i%2?1:-1)*355);
 if(id==='wifi'){cyl(p,ink,0,0,0,7,91);ball(p,ink,0,45,0,7);return}
 if(id==='load'){box(p,metal,0,0,0,112,16,60,3);for(let n of [-1,1])cyl(p,ink,n*42,8,0,6,2);return}
 if(id==='imu'){box(p,teal,0,0,0,34,3,27);box(p,ink,0,4,0,12,5,13);return}
 box(p,ink,0,0,0,i===1||i===7?142:58,37,18,7);
 for(let s of [-1,1]){let sign=z<0?-1:1,a=s*(i===1||i===7?48:13);cyl(p,metal,a,0,10*sign,10,4,'z');cyl(p,i===1?blue:dark,a,0,13*sign,7,4,'z')}
});
