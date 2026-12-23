const {chromium}=require('playwright'),assert=require('node:assert/strict'),path=require('node:path'),{pathToFileURL}=require('node:url');
(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true,args:['--enable-unsafe-swiftshader']});
 try{
 const p=await b.newPage({viewport:{width:1280,height:850}}),errors=[];
 p.on('pageerror',e=>{console.error(e);errors.push(String(e))});
 p.on('console',m=>{if(m.type()==='error')console.error(m.text().slice(0,320))});
 p.setDefaultTimeout(13000);
 await p.goto(pathToFileURL(path.resolve('ARIC-Studio.html')).href);
 const shot=async name=>{await p.waitForTimeout(450);await p.screenshot({path:'/private/tmp/stu-'+name+'.jpg',quality:84});console.log(name,await p.innerText('#title'))};
 await shot('main');
 await p.click('#inside');await p.waitForTimeout(250);assert.equal(await p.evaluate(()=>body.visible),false);
 await p.click('#drive');await p.waitForTimeout(280);assert.equal(await p.evaluate(()=>parts.frame.visible&&wheels.every(w=>w.visible)),true);
 await p.click('#optional');await p.click('#whole');await p.waitForTimeout(300);assert.equal(await p.evaluate(()=>parts.depth.visible),true);
 await p.click('#optional');await p.click('#tags button:first-child');await p.waitForTimeout(200);assert.equal(await p.evaluate(()=>selected),'roof');await p.click('#clear');
 await p.click('#split');await shot('split');
 await p.locator('#explode').fill('43');await p.waitForTimeout(270);assert.equal(await p.evaluate(()=>exp),.43);await p.click('#loom');await shot('loom');await p.click('#wireStop');await p.click('#scan');await shot('scan');await p.click('[data-tab="circuits"]');await shot('net');
 await p.click('[data-part=pi]');await shot('pi');
 assert.ok(await p.evaluate(()=>!nets.visible && cam.top<.2));
 await p.click('#net');await p.click('#inhibit');await p.waitForTimeout(200);
 assert.equal(await p.evaluate(()=>wires.filter(w=>w.type==='Motor'&&w.bead.visible).length),0);
 await p.click('#inhibit');await p.click('#inhibit');await p.click('[data-tab=hospital]');await shot('map');await p.click('#follow');await shot('follow');
 await p.click('#run');await p.click('[data-seek="109.16"]');await p.waitForTimeout(300);
 assert.match(await p.innerText('#kicker'),/L2/);await shot('lift');
 await p.click('#level1');await p.click('#level2');await p.selectOption('#trip','2');await p.click('#film');await shot('film');
 await p.click('#run');await p.click('[data-seek="240"]');await p.waitForTimeout(300);
 assert.ok(await p.evaluate(()=>trip.index===0&&pathLines.visible));
 const report=await p.evaluate(async()=>{
 const step=()=>new Promise(requestAnimationFrame);
 const scenes=[],models=[];
 for(let i=0;i<shots.length;i++){seek(i*15+7.5);await step();scenes.push(lastShot);
 if(!Number.isFinite(cam.top)||render.info.render.triangles<=0)throw Error('Bad film frame '+i)}
 setTab('robot');
 for(let p of all){item(p.userData.id,true);await step();let visible=all.filter(v=>v.visible);
 if(visible.length!==1||visible[0]!==p||!Number.isFinite(cam.top)||render.info.render.triangles<=0)throw Error(p.name);
 models.push(p.name)}
 return [new Set(scenes).size,new Set(models).size,boards.length,looms.length,wires.length]
 });
 console.log(report);assert.deepEqual(report,[32,46,10,26,14]);
 await p.fill('#search','Raspberry');assert.equal(await p.locator('#list .row').count(),1);
 await p.fill('#search','');
 await p.setViewportSize({width:390,height:844});await p.click('[data-tab=robot]');await p.click('#whole');await shot('phone');
 assert.equal(await p.evaluate(()=>document.body.scrollWidth),390);assert.deepEqual(errors,[]);
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
