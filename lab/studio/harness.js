// Functional harness view. Endpoints reference assembly centres, not terminals.
const harness=group(root,'Harness routes');

const looms=bundles.map(([a,b,type],i)=>{
 let s=parts[a].position.clone(),e=parts[b].position.clone();
 const x=(i%2?1:-1)*(144+i*2.3);
 const path=[s.toArray(),[x,s.y+18,s.z*.88],[x,(s.y+e.y)/2,0],[x,e.y+16,e.z*.9],e.toArray()];
 let line=pipe(harness,colors[type],path,type==='Power'?4.3:3.2),dot=ball(harness,snow,0,0,0,7);
 dot.material=new T.MeshBasicMaterial({color:0xffffff});
 return {a,b,type,line,dot,curve:line.geometry.parameters.path}
});
const ghost=new T.MeshBasicMaterial({color:0x526d82,transparent:true,opacity:.095,depthWrite:false});
function wiring(enabled,t){
 if(harness.visible!==enabled){
 for(let p of [body,frame,tray,lid,bumper])p.traverse(m=>{if(m.isMesh){if(enabled){m.old=m.material;m.material=ghost}else if(m.old)m.material=m.old}});
 harness.visible=enabled
 }
 if(enabled)looms.forEach(({type,line,dot,curve},i)=>{
 line.visible=filter==='All'||type===filter;
 dot.visible=line.visible&&!(interlock&&(type==='Motor'||i===2));
 if(dot.visible)dot.position.copy(curve.getPointAt((t*.22+i*.133)%1))
 })
}
harness.visible=false;
