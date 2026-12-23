const $=id=>document.getElementById(id),el=(id,s)=>{if($(id).innerHTML!==s)$(id).innerHTML=s},txt=(id,s)=>{if($(id).textContent!==s)$(id).textContent=s},on=(id,fn)=>$(id).onclick=fn;
const scene=new T.Scene(),cam=new T.OrthographicCamera(-1,1,1,-1,.005,180),canvas=$('c');
let render;
try{render=new T.WebGLRenderer({canvas,alpha:true,antialias:true,preserveDrawingBuffer:true})}catch(e){throw Error('WebGL 2 is required. Enable graphics acceleration in your browser.')}
render.setPixelRatio(Math.min(devicePixelRatio,1.6));render.outputColorSpace=T.SRGBColorSpace;
scene.add(root,hospital,new T.HemisphereLight(0xf4fbff,0xa5b9cc,1.55));
for(let [x,y,z,c,w] of [[3,6,4,0xfff4e2,1.94],[-4,3,-4,0xd6f6ff,2.5],[-1,0,3,0xc4dafa,.47]]){let l=new T.DirectionalLight(c,w);l.position.set(x,y,z);scene.add(l)}
root.scale.setScalar(.001);
const still=new T.MeshStandardMaterial({color:0xffffff,roughness:.54,metalness:.1});
function batch(g,omit=[]){
 const by=new Map();
 for(let m of [...g.children])if(m.isMesh&&!m.material.map&&!omit.includes(m)){
 let a=by.get(m.geometry)||[];a.push(m);by.set(m.geometry,a)}
 for(let [geo,ms] of by)if(ms.length>2){
 let a=new T.InstancedMesh(geo,still,ms.length);
 ms.forEach((m,j)=>{m.updateMatrix();a.setMatrixAt(j,m.matrix);a.setColorAt(j,m.material.color);g.remove(m)});g.add(a)}
}
const all=Object.values(parts);
all.forEach(p=>batch(p,[lamp]));levels.forEach(g=>batch(g,doors));walls.forEach(g=>batch(g));
const shadowCanvas=document.createElement('canvas');shadowCanvas.width=shadowCanvas.height=256;
let ctx=shadowCanvas.getContext('2d'),grad=ctx.createRadialGradient(128,128,10,128,128,127);grad.addColorStop(0,'#102b42b0');grad.addColorStop(.55,'#12324b59');grad.addColorStop(1,'#243e5000');ctx.fillStyle=grad;ctx.fillRect(0,0,256,256);
const shadow=mesh(scene,new T.PlaneGeometry(1,1),new T.MeshBasicMaterial({map:new T.CanvasTexture(shadowCanvas),transparent:true,depthWrite:false}),0,-.001,0);shadow.rotation.x=-PI/2;
const grid=new T.GridHelper(10,100,0x96b2c1,0x96b2c1);grid.material.transparent=true;grid.material.opacity=.19;grid.position.y=-.012;scene.add(grid);
const nets=group(scene,'Signal flow');const colors={Power:0xed5047,Supply:0x009c73,Data:0x1777ed,Motor:0xef9621,Stop:0xac51c3};

const layout={dock:[-2,-1],bms:[-1,-1],power:[0,-1],driver:[1,-1],safe:[2,-1],hmi:[-2,1],pi:[-1,1],hub:[0,1],pico:[1,1],cargo:[2,1]};
const wires=routes.map(([a,b,type],j)=>{
 let [x,z]=layout[a],[u,v]=layout[b],k=colors[type],y=.017+(j%4)*.008;
 x*=.17;u*=.17;z*=.139;v*=.139;
 let off=(j%5-2)*.009,edge=z===v&&Math.abs(x-u)>.18,side=edge?1:-1;
 let A=[x+off,.006,z+side*Math.sign(z)*.054],B=[u-off,.006,v+side*Math.sign(v)*.054];
 let track=edge?Math.sign(z)*(.226+.015*(j%3)):z===v?Math.sign(z)*(.024+.009*(j%3)):off;
 let pipeObj=pipe(nets,k,[A,[A[0],y,track],[(x+u)/2+(x===u?.019:0),y,track+(z===v?.015*side*Math.sign(z):0)],[B[0],y,z===v?track:track+.024],B],.0024);
 let bead=ball(nets,0xffffff,0,0,0,.005);bead.material=new T.MeshBasicMaterial({color:k});
 return {type,a,b,bead,line:pipeObj,path:pipeObj.geometry.parameters.path}
});
const rays=group(root,'Coverage');
for(let i=0;i<3;i++){
 let g=[],col=[0x00a288,0x177be8,0xef8e22][i];
 for(let j=-40;j<=40;j++){
 let a=i?j*.0145:j*PI/40,x=[0,-63,63][i],h=[750,120,115][i],z=i?314:175,d=i===0?820:i===1?1040:115/Math.tan(PI/30)/Math.cos(a);
 g.push(x,h,z,x+d*Math.sin(a),i===2?0:h,z+d*Math.cos(a))
 }
 const geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(g,3));rays.add(new T.LineSegments(geo,new T.LineBasicMaterial({color:col,transparent:true,opacity:.49})))
}
const pathLines=group(scene,'Travel');
function makePath(){
 for(const p of [...pathLines.children]){p.geometry.dispose();p.material.dispose();pathLines.remove(p)}
 for(let floor of [1,2]){
 let pts=[],rows=trip.rows;
 for(let i=1;i<rows.length;i++){let a=rows[i-1],b=rows[i];if(a[1]===floor&&b[1]===floor)pts.push(a[2],.053,a[3],b[2],.053,b[3])}
 let geo=new T.BufferGeometry();geo.setAttribute('position',new T.Float32BufferAttribute(pts,3));
 pathLines.add(new T.LineSegments(geo,new T.LineBasicMaterial({color:0x007b6e})))
 }}
let tab='robot',mode='whole',selected='',isolated=false,opt=false,exp=0,showTags=true,spin=false,interlock=0,filter='All',trip=TRIPS[0],time=0,running=false,speed=4,follow=false,override=0,voice=false,peopleOn=true,drawPath=true;
let az=.71,tilt=.325,zoom=1,panX=0,panY=0,sceneType='',tagKey='',stamp=-1,lastShot=-1,W=0,H=0,focus=V(),angle=0;
const clock=n=>Math.floor(n/60)+':'+String(Math.floor(n%60)).padStart(2,'0'),clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
makePath();
function reset(){repaint=true;zoom=1;panX=panY=0;az=tab==='hospital'?(follow?.58:.12):tab==='circuits'?.045:.71;tilt=tab==='hospital'?(follow?.48:.89):tab==='circuits'?1.22:.325;spin=false;$('spin').classList.remove('on')}
function item(id,iso=false){
 selected=id;isolated=iso;if(tab==='robot'&&parts[id]?.userData.cat===6)opt=true;
 if(tab==='circuits')filter='All';
 if(iso){reset();if(boards.includes(parts[id])){az=.14;tilt=1.03}
 if(['screen','nfc','qr','dockir','contacts'].includes(id))az=PI+.6}
 tagKey='';ui()
}
const btn=(id,name,active=false)=>'<button id="'+id+'" class="'+(active?'on':'')+'">'+name+'</button>';
function library(){
 let list=tab==='circuits'?boards:all;
 let q=$('search').value.toLowerCase(),n=0,s='';
 cats.forEach((cat,i)=>{
 let block='';
 list.forEach((p,k)=>{
 let d=p.userData;if(d.cat!==i||![d.title,d.spec,d.desc,d.link,cat].join(' ').toLowerCase().includes(q))return;
 n++;block+='<button class="row '+(selected===d.id?'active':'')+'" data-part="'+d.id+'"><span>'+String(k+1).padStart(2,'0')+'</span>'+d.title+'<b>›</b></button>'});
 if(block)s+='<div class="cat mono">'+cat+'</div>'+block
 });el('list',s||'<p>No matching component</p>');txt('count',n+' / '+list.length);
}
function title(k,t,n){txt('kicker',k);txt('title',t);txt('note',n)}
function setTab(t){
 if(voice)speechSynthesis.cancel();
 if(t==='film'){trip=TRIPS[0];makePath()}
 tab=t;filter='All';selected='';isolated=false;time=0;speed=t==='film'?1:4;running=t==='film'||t==='hospital';lastShot=-1;tagKey='';override=0;
 $('search').value='';showTags=t!=='film';$('labels').classList.toggle('on',showTags);reset();ui()
}
function ui(){
 repaint=true;
 const film=tab==='film',hos=tab==='hospital',cir=tab==='circuits',lib=!film&&!hos;
 document.querySelectorAll('[data-tab]').forEach(b=>b.classList.toggle('on',b.dataset.tab===tab));
 $('caption').hidden=!film;$('search').hidden=!lib;$('labels').hidden=film;$('spin').hidden=film;
 if(lib){
 let d=parts[selected]?.userData;
 txt('section',cir?'Board index':'Component index');
 let desc=d?'<small>'+cats[d.cat]+' / '+(d.cat===6?'Optional':'Assembly')+'</small><h2>'+d.title+'</h2><div class="spec">'+d.spec+'</div><p>'+d.desc+'</p><div class="link">'+d.link+'</div><div class="actions">'+btn('inspect',isolated?'Show assembly':'Isolate part',true)+btn('clear','Clear')+(boards.includes(parts[selected])&&!cir?btn('toPCB','Circuit view'):'')+'</div>':cir?
 '<small>Functional connections</small><h2>Signal flow</h2><p>Select a board for its role and connections. Moving pulses show direction. The layout is conceptual and has no pin assignments.</p><div class="key">'+Object.entries(colors).map(([k,v])=>'<span><i style="background:#'+v.toString(16).padStart(6,'0')+'"></i>'+k+'</span>').join('')+'</div>':
 '<small>Design overview</small><h2>ARIC Ward 01</h2><p>A two-motor courier with linked wheel pairs and a lockable tray. Select a label or part to see how it works.</p><div class="key"><div><small>Wheel Ø</small><b>220 mm</b></div><div><small>Wheelbase</small><b>280 mm</b></div><div><small>Test load</small><b>0–5 kg</b></div><div><small>Pi plan</small><b>฿29,989</b></div></div><p>Pi plan assumes two borrowed front scanners. Optional devices are excluded.</p>';
 el('info',desc);library();
 if(d){on('clear',()=>{reset();item('')});on('inspect',()=>{if(isolated)reset();item(selected,!isolated)});if($('toPCB'))on('toPCB',()=>{let id=selected;setTab('circuits');item(id,true)})}
 if(cir){
 title('02   /   Electronics',isolated?d.title:'Board network','10 functional modules  ·  Illustrative routing');
 el('deck','<div class="seg">'+['All',...Object.keys(colors)].map(k=>btn('f'+k,k,k===filter)).join('')+'</div><div class="line">'+btn('net','Network',!isolated)+'<span id="status">'+['Motion enabled','Motion inhibited','Awaiting restart'][interlock]+'</span>'+btn('inhibit',['Test stop','Rearm','Restart'][interlock],!!interlock)+'</div>');
 for(let k of ['All',...Object.keys(colors)])on('f'+k,()=>{filter=k;isolated=false;selected='';reset();ui()});
 on('net',()=>{reset();item('')});on('inhibit',()=>{interlock=(interlock+1)%3;ui()})
 }else{
 title('01   /   Revision C',isolated?d.title:({whole:'Ward robot',split:'Exploded assembly',drive:'Linked drive',loom:'Wiring harness',scan:'Sensor coverage',inside:'Under the shell'})[mode],isolated?'Isolated component':mode==='loom'?'Functional routes · Endpoints are illustrative':mode==='scan'?'Roof · teal     /     Low · blue     /     Floor · amber':'Engineering model   /   '+all.length+' selectable parts');
 el('deck','<div class="seg">'+['whole','split','inside','drive','scan','loom'].map((k,i)=>btn(k,['Exterior','Exploded','Cutaway','Drive','Scans','Wiring'][i],!isolated&&mode===k)).join('')+btn('optional','Options',opt)+'</div><div class="line"><span>Spread</span><input aria-label="Exploded separation" type="range" id="explode" max="100" value="'+Math.round(exp*100)+'"><span id="percent">'+Math.round(exp*100)+'%</span></div>');
 for(let k of ['whole','split','inside','drive','scan','loom'])on(k,()=>{mode=k;filter='All';exp=k==='split'?1:0;reset();item('')});
 on('optional',()=>{opt=!opt;item('')});
 if(mode==='loom'&&!isolated){
 $('deck').querySelector('.line').hidden=true;
 $('deck').insertAdjacentHTML('beforeend','<div class="seg">'+['All',...Object.keys(colors)].map(k=>btn('wire'+k,k,k===filter)).join('')+'</div>');
 for(let k of ['All',...Object.keys(colors)])on('wire'+k,()=>{filter=k;ui()})
 }
 $('explode').oninput=e=>{exp=+e.target.value/100;mode=exp?'split':'whole';txt('percent',e.target.value+'%');if(isolated){isolated=false;selected='';reset()}txt('title',exp?'Exploded assembly':'Ward robot');tagKey=''};
 $('explode').onchange=()=>ui()
 }
 }else{
 let duration=film?480:trip.rows.at(-1)[0];
 txt('section',film?'Film chapters':'Mission events');txt('count',film?shots.length:trip.events.length);
 el('list',(film?shots:trip.events).map(([t,n],i)=>'<button class="row" data-seek="'+t+'"><span>'+clock(t)+'</span>'+n+'</button>').join(''));
 el('info',film?'<small>Eight-minute film</small><h2 id="sceneName"></h2><p id="script"></p><div class="actions">'+btn('voice',voice?'Voice on':'Voice off',voice)+btn('study','Explore scene')+'</div>':
 '<small>Recorded ROS 2 / Gazebo</small><h2>Delivery replay</h2><select id="trip" style="width:100%">'+TRIPS.map((t,i)=>'<option value="'+i+'" '+(t===trip?'selected':'')+'>'+(i?'Pharmacy → OPD · '+(4-i):'Pharmacy → Ward A')+'</option>').join('')+'</select><div id="metrics" class="key"></div><p id="event"></p><p>Mock lift · Sampled path. Staff are decorative and do not affect the recorded trip.</p>');
 el('deck','<div class="line">'+btn('run',running?'Pause':'Play',true)+'<span id="now"></span><input type="range" aria-label="Timeline" id="seek" max="'+duration+'" value="'+time+'" step=".01"><span>'+clock(duration)+'</span><select aria-label="Speed" id="rate">'+[.5,1,2,4,8,16].map(n=>'<option '+(n===speed?'selected':'')+' value="'+n+'">'+n+'×</option>').join('')+'</select></div>'+(film?'':'<div class="seg">'+btn('follow',follow?'Overview':'Follow robot',follow)+btn('level0','Auto',!override)+btn('level1','L1',override===1)+btn('level2','L2',override===2)+btn('staff','Staff',peopleOn)+btn('line','Path',drawPath)+'</div>'));
 on('run',()=>{if(time>=duration)seek(0);running=!running;txt('run',running?'Pause':'Play');if(voice){if(!running)speechSynthesis.cancel();else lastShot=-1}});
 $('seek').oninput=e=>seek(+e.target.value);$('rate').onchange=e=>{speed=+e.target.value;if(voice){speechSynthesis.cancel();lastShot=-1}};
 if(hos){
 $('trip').onchange=e=>{trip=TRIPS[e.target.value];time=0;override=0;makePath();running=true;ui()};
 on('follow',()=>{follow=!follow;override=0;reset();ui()});
 for(let k of [0,1,2])on('level'+k,()=>{override=k;follow=false;reset();ui()});
 on('staff',()=>{peopleOn=!peopleOn;ui()});on('line',()=>{drawPath=!drawPath;ui()})
 }else{
 lastShot=-1;
 on('voice',()=>{if(!window.speechSynthesis){txt('voice','Audio unavailable');return}voice=!voice;if(!voice)speechSynthesis.cancel();speed=1;ui()});
 on('study',()=>{let k=shots[lastShot][2],t=playTime;
 if(['map','follow'].includes(k)){trip=TRIPS[0];follow=k==='follow';makePath();setTab('hospital');seek(t);running=false;txt('run','Play')}
 else if(k==='network'||boards.includes(parts[k])){setTab('circuits');if(k!=='network')item(k,true)}
 else {mode=parts[k]?'whole':k;exp=k==='split'?1:0;setTab('robot');if(parts[k])item(k,true)}
 })
 }
 }
}
function seek(n){time=n;lastShot=-1;if(voice)speechSynthesis.cancel()}
$('search').oninput=library;
$('list').onclick=e=>{let b=e.target.closest('button');if(!b)return;if(b.dataset.part)item(b.dataset.part,true);else seek(+b.dataset.seek)};
document.querySelectorAll('[data-tab]').forEach(b=>b.onclick=()=>setTab(b.dataset.tab));
on('plus',()=>zoom=Math.min(15,zoom*1.22));on('minus',()=>zoom=Math.max(.4,zoom/1.22));on('reset',reset);on('spin',()=>{$('spin').classList.toggle('on',spin=!spin)});on('labels',()=>{$('labels').classList.toggle('on',showTags=!showTags);tagKey=''});
let pointer=null;canvas.onpointerdown=e=>{pointer={x:e.clientX,y:e.clientY,d:0};canvas.setPointerCapture(e.pointerId)};
canvas.oncontextmenu=e=>e.preventDefault();
canvas.onpointermove=e=>{if(!pointer)return;let x=e.clientX-pointer.x,y=e.clientY-pointer.y;pointer.x=e.clientX;pointer.y=e.clientY;pointer.d+=Math.abs(x)+Math.abs(y);
 if(e.shiftKey||e.buttons===2){panX-=x*cam.right*2/W;panY+=y*cam.top*2/H}
 else{az-=x*.009;tilt=clamp(tilt+y*.009,-.38,1.567)}};
canvas.onwheel=e=>{e.preventDefault();zoom=clamp(zoom*Math.exp(-.001*e.deltaY),.4,15)};
canvas.onpointercancel=()=>pointer=null;
canvas.onpointerup=e=>{if(!pointer)return;let click=pointer.d<6;pointer=null;if(!click||!['robot','circuits'].includes(tab))return;
 const ray=new T.Raycaster(),b=canvas.getBoundingClientRect();ray.setFromCamera({x:(e.clientX-b.left)/W*2-1,y:1-(e.clientY-b.top)/H*2},cam);
 let obj=ray.intersectObjects(all.filter(p=>p.visible),true)[0]?.object;
 while(obj&&!obj.userData.id)obj=obj.parent;
 if(obj){if(obj===parts[selected]&&isolated){reset();item('')}else item(obj.userData.id,obj===parts[selected])}
};
let playTime=0,extent=1,tags=[],last=0;
function tagSet(key,items){
 if(!showTags||tab==='film')key='off';
 if(key===tagKey)return;tagKey=key;$('tags').replaceChildren();$('overlay').replaceChildren();tags=[];
 if(key==='off')return;
 for(let [name,pos,loc,fn] of items){
 let e=document.createElement('button');e.textContent=name;e.onclick=fn;$('tags').append(e);
 let g=document.createElementNS('http://www.w3.org/2000/svg','g');$('overlay').append(g);tags.push({e,g,pos,loc})
 }}
function drawTags(){
 for(let {e,g,pos,loc} of tags){
 const v=pos().project(cam);let x=(1+v.x)*W/2,y=(1-v.y)*H/2;
 let a=loc?loc[0]*W:x,b=loc?loc[1]*H:y;
 let hide=x<0||x>W||y<0||y>H||b>H-100||b<70||a<25||a>W-25;
 e.hidden=hide;g.style.display=hide?'none':'';
 if(hide)continue;
 a=clamp(a,e.offsetWidth/2+6,W-e.offsetWidth/2-6);
 e.style.left=a+'px';e.style.top=b+'px';
 if(loc)g.innerHTML='<path d="M'+x+' '+y+' L'+(a+x)/2+' '+b+' H'+a+'" stroke="#5d8694" fill="none"/><circle cx="'+x+'" cy="'+y+'" r="4.2" fill="#008c7d" stroke="#fff" stroke-width="2"/>'
 }}
let style='',localBox=new Map();
function bounds(p){if(!localBox.has(p)){
 const temp=p.clone();temp.position.set(0,0,0);temp.rotation.set(0,0,0);localBox.set(p,new T.Box3().setFromObject(temp))
 }return localBox.get(p)}
function recorded(t,followMe,film){
 const job=film?TRIPS[0]:trip;let rows=job.rows,j=rows.findIndex(r=>r[0]>=t);if(j<0)j=rows.length-1;
 let a=rows[Math.max(0,j-1)],b=rows[j],u=b[0]===a[0]?1:clamp((t-a[0])/(b[0]-a[0]),0,1);
 if(a[1]!==b[1])u=u>=1?1:0;
 const at=k=>a[k]+(b[k]-a[k])*u;
 let r=u<1?a:b,f=(!film&&override)||r[1];
 root.visible=r[1]===f;root.position.set(at(2),.02,at(3));let dy=b[4]-a[4];
 root.rotation.y=PI/2-a[4]-u*Math.atan2(Math.sin(dy),Math.cos(dy));
 for(let w of wheels)w.rotation.x=at(6)/.11;
 levels.forEach((l,i)=>l.visible=i===f-1);
 walls.forEach(g=>g.scale.y=followMe?.18:1);
 let open=root.visible&&['enter','exit'].includes(r[7]);doors.forEach((d,i)=>d.position.x=31+(i%2?1:-1)*(open?1.44:.465));
 staffTime(t);people.forEach(v=>v.h.visible=film||peopleOn);
 pathLines.visible=film||drawPath;pathLines.children.forEach((o,i)=>o.visible=i===f-1);
 focus.set(19,.4,9.85);extent=Math.max(21,39*H/W);
 if(followMe){focus.copy(root.position);focus.y=.5;extent=Math.max(3.25,4*H/W)}
 let event=job.events.findLastIndex(e=>e[0]<=t);
 if(!film){
 title('03   /   Hospital   ·   L'+f,followMe?'Following ARIC':'Level '+f,root.visible?'Recorded trip   /   '+r[7]:'Robot on level '+r[1]);
 const signature=[at(5).toFixed(2),at(6).toFixed(1),r[8],r[9]].join('/');
 if(signature!==style||!$('metrics').children.length){style=signature;el('metrics','<div><small>Speed</small><b>'+at(5).toFixed(2)+' m/s</b></div><div><small>Travel</small><b>'+at(6).toFixed(1)+' m</b></div><div><small>Latch</small><b>'+(r[8]?'Locked':'Open')+'</b></div><div><small>Tray</small><b>'+(r[9]?'Loaded':'Empty')+'</b></div>')}
 txt('event',job.events[Math.max(0,event)][1]);highlight(event)
 }
 let items=[];
 Object.values(SITE.stops).forEach(([lev,x,z],i)=>{if(lev===f)items.push([rooms[i],()=>V(x,1.5,z<8?3.6:16.5),null,()=>{follow=false;reset();zoom=2.4;panX=(x-19)*Math.cos(az)-(z-9.85)*Math.sin(az);panY=-(z-9.85)*Math.sin(tilt);ui()}])});
 items.push(['Lift A',()=>V(31,2.4,4.6),null,()=>{override=0;follow=true;reset();seek(job.index===0?86.42:0);ui()}]);
 if(root.visible)items.push(['ARIC',()=>root.position.clone().add(V(0,1.23,0)),null,()=>{follow=true;reset();ui()}]);
 tagSet('h'+f+followMe+root.visible,followMe?[]:items)
}
function highlight(i){let list=$('list').children;for(let j=0;j<list.length;j++)list[j].classList.toggle('active',j===i)}
function product(k,id,expl,film,world){
 const single=!!id,network=!single&&k==='network',scanning=!single&&k==='scan';
 root.visible=true;root.position.set(0,0,0);root.rotation.y=0;explode(expl);
 let targets=[];
 for(let p of all){
 let d=p.userData;p.visible=single?p===parts[id]:network?boards.includes(p):k==='drive'?d.cat===1||d.id==='frame':k==='inside'? !['body','lid','tray','led','screen'].includes(d.id)&&d.cat!==6:d.cat!==6||opt&&!film;
 if(network&&p.visible){let [x,z]=layout[d.id];p.position.set(x*170,0,z*139)}
 if(p.visible)targets.push(p)
 }
 for(let w of wheels)w.rotation.x=(k==='drive'||film&&single)&&!interlock?angle:0;
 nets.visible=network;rays.visible=scanning;
 if(network)for(let {a,b,line,bead,type,path} of wires){
 let relevant=(filter==='All'||filter===type||film)&&(!selected||film||[a,b].includes(selected));
 line.visible=relevant;bead.visible=relevant&&!(interlock&&(type==='Motor'||b==='driver'&&type==='Power'));
 if(bead.visible)bead.position.copy(path.getPointAt((angle*.15)%1))
 }
 lamp.material.color.set(interlock&&!world&&!film?red:mint);
 wiring(!single&&k==='loom',angle);
 if(world)return;
 let bb=new T.Box3();
 for(let p of targets)bb.union(bounds(p).clone().translate(p.position));
 let sz=bb.getSize(V()).multiplyScalar(.001);
 bb.getCenter(focus).multiplyScalar(.001);
 extent=Math.max(sz.y*1.18+sz.z*Math.abs(Math.sin(tilt))*.94,Math.hypot(sz.x,sz.z)*1.1*H/W,sz.x*.3);
 if(single)extent=Math.max(extent,sz.x*1.14,sz.z*1.1);
 if(network){extent=Math.max(.59,.97*H/W);focus.set(0,0,0)}
 if(!single&&k==='split')extent=Math.max(1.1+expl*1.05,(.84+expl*.83)*H/W)
 if(scanning){focus.z=.33;extent=Math.max(1.6,2.1*H/W)}
 if(!single&&k==='drive')extent=Math.max(.78,1.05*H/W)
 shadow.visible=!single&&!network;grid.visible=!network&&!single;shadow.scale.set(.98+expl,.98+expl,1);
 let list=single?[]:network?boards.map(p=>[(W<1100?p.userData.id.toUpperCase():p.userData.title),()=>p.getWorldPosition(V()).add(V(0,.014,p.position.z<0?-.088:.088)),null,()=>item(p.userData.id,true)]):[];
 if(single&&boards.includes(parts[id])){
 const p=parts[id],icons=id==='pi'?[['GPIO',-41,0],['Processor',0,0],['I/O ports',10,55]]:id==='pico'?[['Headers',-22,-20],['MCU',0,0],['USB',0,40]]:[['Board ID',0,-55],['Controller',0,0],['Interface',0,48]];
 list=icons.map(([n,x,z],i)=>[n,()=>p.localToWorld(V(x,7,z)),[[.18,.25],[.79,.385],[.8,.66]][i],()=>{zoom=1.4}])
 }
 if(!single&&!network){
 let ids=k==='scan'?['roof','low','down']:k==='drive'?['motorL','driveL','wheelLF']:k==='inside'?['roof','pi','driver','frame']:expl>.2?['roof','lid','tray','body','wheelLF','down']:['roof','stop','led','body','bumper','wheelLF'];
 let coords=[[.21,.21],[.78,.239],[.19,.335],[.18,.464],[.19,.6],[.8,.655]];
 if(k==='loom'){ids=['roof','pi','driver','motorL'];coords=[[.23,.245],[.16,.42],[.78,.44],[.79,.65]]}
 if(k==='drive'||scanning)coords=[[.25,.25],[.22,.57],[.78,.63]];
 if(k==='inside')coords=[[.78,.23],[.22,.4],[.81,.51],[.22,.64]];
 if(W<600&&ids.length>3){ids=[ids[0],ids[3],ids.at(-1)];coords=[[.79,.225],[.15,.46],[.79,.68]]}
 ids.forEach((n,i)=>{let p=parts[n];if(p?.visible)list.push([p.userData.title,()=>p.localToWorld(n==='body'?V(-175,5,160):n==='bumper'?V(-152,0,285):V()),coords[i],()=>item(n,true)])})
 }
 tagSet('p'+k+id+(W<600)+(expl>.2),list);
}
let repaint=true;
for(const event of ['pointermove','pointerup','wheel','click','input','change','resize','keydown'])window.addEventListener(event,()=>repaint=true,true);
function tick(now){
 if(!repaint&&!running&&!spin&&tab==='robot'&&!['loom','drive'].includes(mode)){last=now;requestAnimationFrame(tick);return}
 repaint=false;
 let dt=last?Math.min(.25,(now-last)/1000):0;last=now;angle+=dt*2.35;
 let film=tab==='film',hos=tab==='hospital',moving=film||hos;
 if(moving&&running){let end=film?480:trip.rows.at(-1)[0];time=Math.min(end,time+dt*speed);if(time>=end){running=false;txt('run','Play')}}
 if(moving){txt('now',clock(time));$('seek').value=time}
 if(spin)az+=dt*.34;
 let k=hos?(follow?'follow':'map'):tab==='circuits'?'network':mode,id=isolated?selected:'',ex=tab==='robot'?exp:0,yaw=az,pitch=tilt,scale=zoom;
 playTime=time;
 if(film){
 let i=shots.findLastIndex(s=>s[0]<=time),[start,name,kind,script,a,b]=shots[i],u=clamp((time-start)/15,0,1);
 if(i!==lastShot){lastShot=i;highlight(i);txt('sceneName',name);txt('script',script);
 el('caption','<small>'+String(i+1).padStart(2,'0')+' / '+shots.length+' &nbsp; '+name+'</small>'+script);
 title('04   /   Film  ·  '+clock(start),name,'');
 if(voice&&running){speechSynthesis.cancel();if(speed===1){let say=new SpeechSynthesisUtterance(script);say.lang='en-US';speechSynthesis.speak(say)}else txt('voice','Voice at 1×')}
 }
 k=parts[kind]?'whole':kind==='network'&&u<.46?'loom':kind;id=parts[kind]?kind:'';ex=k==='split'?.5-.5*Math.cos(Math.min(1,u*1.6)*PI):0;
 let board=boards.includes(parts[id]);playTime=a==null?0:a+u*(b-a);
 yaw=(k==='map'?.06:k==='network'||board?-.19:k==='follow'?.41:id==='screen'?PI+.4:.85)+(u-.5)*(k==='map'?.21:k==='whole'?1.08:.5)+(az-.71);
 pitch=clamp((k==='network'||board?1.1:k==='map'?.9:k==='follow'?.53:.31)+.11*u+tilt-.325,.04,1.53);scale*=.90+.09*u
 }
 let world=k==='map'||k==='follow';hospital.visible=world;grid.visible=shadow.visible=nets.visible=rays.visible=pathLines.visible=false;
 product(world||id?'whole':k,id,id?0:ex,film,world);
 if(world){grid.visible=shadow.visible=false;recorded(playTime,k==='follow',film)}
 const top=film?78:88,bot=$('dock').offsetHeight+22,free=Math.max(H*.35,H-top-bot);
 const height=extent*H/free/scale;
 cam.top=height/2;cam.bottom=-cam.top;cam.right=cam.top*W/H;cam.left=-cam.right;
 cam.position.set(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch)).multiplyScalar(58).add(focus);
 cam.lookAt(focus);cam.translateX(panX);cam.translateY(panY+(top-bot)*height/(2*H));cam.updateProjectionMatrix();cam.updateMatrixWorld();
 render.render(scene,cam);drawTags();requestAnimationFrame(tick)
}
function size(){repaint=true;W=canvas.clientWidth;H=canvas.clientHeight;render.setSize(W,H,false);tagKey=''}
new ResizeObserver(size).observe($('view'));size();setTab('robot');requestAnimationFrame(tick)
