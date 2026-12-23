// Deterministic 24 fps, recorded path samples and captioned technical inserts.
const {chromium}=require('playwright'),{spawn}=require('node:child_process'),{once}=require('node:events'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']});
 const p=await browser.newPage({viewport:{width:1624,height:790}});
 const ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-vcodec','mjpeg','-r','24','-i','pipe:0','-an','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart','ARIC-Preview.mp4'],{stdio:['pipe','inherit','inherit']});
 const finished=once(ff,'close');
 try{
 await p.goto(pathToFileURL(path.resolve('ARIC-Studio.html')).href);
 await p.evaluate(()=>{
 window.requestAnimationFrame=()=>0;
 let plate=document.createElement('canvas');plate.width=1280;plate.height=720;
 const c=plate.getContext('2d'),scenes=[
 ['whole','ARIC   /   Ward 01','A two-motor courier for the hospital delivery lab.'],
 ['split','Inside the chassis','Lift the lid, separate the tray and expose the linked drive.'],
 ['loom','Following the signal','Control, power and sensor routes through the frame.'],
 ['network','Ten board concepts','Moving pulses indicate the direction of each connection.'],
 ['pi','Navigation host','The proposed Pi 5 receives scans and sends motion requests.'],
 ['scan','Reading the floor','A tilted fan looks below the horizontal scan plane.'],
 ['map','Pharmacy to Ward A','A recorded Gazebo trip crosses two simulated floors.'],
 ['follow','Lift A    /    Level 02','The mock service verifies the landing before ARIC exits.'],
 ['whole','Return to base','357.53 simulated seconds   /   123.89 metres travelled.']
 ];
 render.setSize(1280,720,false);W=1280;H=720;
 window.take=j=>{
 const i=Math.floor(j/96),u=j%96/96,[k,name,caption]=scenes[i],world=['map','follow'].includes(k);
 const yaw=(k==='network'||k==='pi'?-.24:k==='map'?.005:k==='follow'?.65:i===8?1.46:.31)+u*(k==='map'?.12:k==='follow'?.23:k==='network'?.45:.76);
 const pitch=k==='network'?1.28:k==='pi'?1.02:k==='map'?.95:k==='follow'?.52:.31+.09*u;
 angle=j/12;hospital.visible=world;pathLines.visible=false;
 product(world?'whole':k,k==='pi'?'pi':'',k==='split'?.5-.5*Math.cos(Math.min(1,u*1.27)*PI):0,true,world);
 if(world){grid.visible=shadow.visible=false;recorded(i===6?27+u*57:110+u*13,k==='follow',true)}
 let hh=(k==='map'?25:k==='network'?.69:k==='pi'?.21:k==='split'?1.35+1.08*(.5-.5*Math.cos(Math.min(1,u*1.27)*PI)):extent*1.16)*(1.05-u*.08);
 cam.top=hh/2;cam.bottom=-cam.top;cam.right=cam.top*16/9;cam.left=-cam.right;
 cam.position.set(Math.sin(yaw)*Math.cos(pitch),Math.sin(pitch),Math.cos(yaw)*Math.cos(pitch)).multiplyScalar(58).add(focus);
 cam.lookAt(focus);cam.translateY(-.048*hh);cam.updateProjectionMatrix();render.render(scene,cam);
 let grad=c.createRadialGradient(660,280,30,660,280,790);grad.addColorStop(0,'#ffffff');grad.addColorStop(1,'#b7cfdc');c.fillStyle=grad;c.fillRect(0,0,1280,720);
 c.drawImage(canvas,0,0,1280,720);
 grad=c.createLinearGradient(0,519,0,720);grad.addColorStop(0,'#0b243400');grad.addColorStop(.6,'#0b2434ed');grad.addColorStop(1,'#0b2434');c.fillStyle=grad;c.fillRect(0,519,1280,201);
 c.fillStyle='#112d3c';c.fillRect(0,0,1280,50);c.fillStyle='#7affdc';c.font='600 18px Menlo';c.fillText('✚  ARIC    /    REVISION C',36,32);c.fillStyle='white';c.font='16px Menlo';c.fillText('ENGINEERING STUDY    /    0'+(i+1)+'   OF   09',868,31);
 c.font='bold 38px Arial';c.fillText(name,50,633);c.fillStyle='#d6f5f4';c.font='24px Arial';c.fillText(caption,51,673);
 c.fillStyle='#65eacf';c.fillRect(0,714,1280*(j+1)/864,6);
 return plate.toDataURL('image/jpeg',.93).split(',')[1]
 }
 });
 for(let j=0;j<864;j++){
 let bytes=Buffer.from(await p.evaluate(j=>window.take(j),j),'base64');
 if(!ff.stdin.write(bytes))await once(ff.stdin,'drain');
 if(j%96===0)console.log(j,'of 864');
 }
 }finally{ff.stdin.end();await browser.close()}
 if((await finished)[0]!==0)throw Error('ffmpeg failed')
})().catch(e=>{console.error(e);process.exitCode=1})
