const {chromium}=require("playwright"),assert=require("node:assert/strict"),path=require("node:path"),{pathToFileURL}=require("node:url");
(async()=>{
 const b=await chromium.launch({channel:'chrome',headless:true});
 try{
  const p=await b.newPage({viewport:{width:1390,height:1024}});
  const errors=[];p.on('pageerror',e=>errors.push(e.message));
  await p.goto(pathToFileURL(path.resolve(process.argv[2]||'ARIC-Results.html')).href);
  p.setDefaultTimeout(5000);
  assert.ok(await p.locator('#rows tr').count()>=3);
  assert.equal(await p.locator('#map circle').count()>2,true);
  assert.match(await p.innerText('#counts'),/576 \/ 576/);
  await p.selectOption('#angle','0.2');
  assert.match(await p.innerText('#counts'),/576 blank-floor/);
  await p.selectOption('#angle','0');
  await p.selectOption('#study','1');
  assert.match(await p.innerText('#counts'),/9792 \/ 9792/);
  await p.selectOption('#hz','6');
  assert.match(await p.innerText('#counts'),/197 missed/);
  await p.selectOption('#hz','20');
  await p.selectOption('#angle','0.2');
  assert.match(await p.innerText('#counts'),/9792 blank-floor/);
  await p.selectOption('#angle','0');
  await p.screenshot({path:path.join(require("os").tmpdir(),'aric-results-check.png'),fullPage:true});
  await p.selectOption('#job','1');
  assert.match(await p.innerText('#spread'),/3 matching/);
  await p.click('#play');
  await p.waitForTimeout(500);
  await p.click('#play');
  assert.ok(Number(await p.locator('#scrub').inputValue())>1);
  const pending=p.waitForEvent('download');await p.click('#export');assert.equal((await pending).suggestedFilename(),'ARIC-trials.csv');
  await p.setViewportSize({width:390,height:844});
  assert.equal(await p.evaluate(()=>document.body.scrollWidth),390);
  assert.deepEqual(errors,[]);
  console.log('Playback, filter, comparison, download and mobile width passed.');
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exitCode=1})
