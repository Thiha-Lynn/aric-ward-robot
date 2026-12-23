const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});
 try{
   const p=await browser.newPage();
   const errs=[];
   p.on('pageerror',e=>errs.push(e.message));
   await p.goto(process.argv[2]||pathToFileURL(path.resolve(__dirname,'../../ARIC-Hardware.html')).href);
   for(const [i,price] of ['24,363','29,989','29,673','36,648'].entries()){
     await p.selectOption('#plan',String(i));
     assert.equal(await p.innerText('#total'),'฿'+price);
   }
   await p.fill('input[aria-label="Unit cost 1"]','1500');
   assert.equal(await p.innerText('#total'),'฿37,338');
   await p.check('input[aria-label="Borrow 1"]');
   assert.equal(await p.innerText('#total'),'฿33,888');
   await p.click('#reset');
   assert.equal(await p.innerText('#total'),'฿36,648');
   const pending=p.waitForEvent('download'); await p.click('#save');
   assert.equal((await pending).suggestedFilename(),'ARIC-quotes.csv');
   await p.setViewportSize({width:390,height:844});
   assert.equal(await p.evaluate(()=>document.body.scrollWidth),390);
   assert.deepEqual(errs,[]);
   console.log('All 4 presets, editing, borrowing, reset, CSV and mobile width passed.');
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
