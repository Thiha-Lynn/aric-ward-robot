const {chromium}=require("playwright");
const path=require("node:path"),{pathToFileURL}=require("node:url"),assert=require("node:assert/strict");
const temp=require("node:os").tmpdir();
(async()=>{
 const b=await chromium.launch({channel:"chrome",headless:true,args:["--enable-unsafe-swiftshader"]});
 try{
 const p=await b.newPage({viewport:{width:1440,height:960}}),errs=[];
 const live=process.argv[2];
 p.on("pageerror",e=>{console.error(e);errs.push(e.message)});
 p.on("console",m=>{if(m.type()==="error")console.error(m.text());});
 await p.goto(live||pathToFileURL(path.resolve(__dirname,"../../ARIC-3D.html")).href);
 p.setDefaultTimeout(35000);
 const snap=async f=>{await p.waitForTimeout(800);await p.screenshot({path:path.join(temp,"aric3-"+f+".png"),fullPage:true});};
 await p.waitForSelector("canvas");await snap(live?"live":"wide");
 const $=s=>p.locator("#"+s);
 console.log(await $("engine").innerText(),await $("status").innerText());
 await $("views button").nth(1).click();await $("scan").check();await snap("follow");
 await $("home").click();await $("scan").uncheck();
 if(!live){
  await $("levels button").nth(1).click();await snap("upper");
  await $("home").click();
  await p.setViewportSize({width:390,height:844});await snap("mobile");
  assert.equal(await p.evaluate(()=>document.body.scrollWidth),390);
  await p.setViewportSize({width:1280,height:860});
  await $("rate").selectOption({label:"32×"});
  await $("go").click();
  await p.waitForFunction(()=>document.getElementById("status").textContent==="Back at dock");
  await $("reset").click();await p.locator("[data-k=wrong]").click();await $("go").click();
  await p.waitForFunction(()=>document.getElementById("status").textContent==="Assistance needed");
  assert.equal(await $("lock").textContent(),"Locked");
 }
 assert.deepEqual(errs,[]);console.log("3D browser checks passed");
 }finally{await b.close();}
})().catch(e=>{console.error(e);process.exitCode=1});
