const fs=require('node:fs'),path=require('node:path');
const read=p=>fs.readFileSync(path.resolve(__dirname,'../lab/studio',p+'.js'),'utf8');
const plan=new Function('THREE',['model','tour','connections'].map(read).join('\n')+';return {shots,routes,parts:Object.fromEntries(Object.entries(parts).map(([k,p])=>[k,p.userData]))}')(require('../lab/vendor/build/three.min.js'));
fs.writeFileSync(path.resolve(__dirname,'plan.json'),JSON.stringify(plan,null,2)+'\n');
