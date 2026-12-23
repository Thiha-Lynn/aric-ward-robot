const fs=require('fs'),path=require('path'),assert=require('node:assert/strict');
const lib=['model','connections','tour'].map(k=>fs.readFileSync(path.join(__dirname,k+'.js'),'utf8')).join('\n');
const {parts,cats,boards,bundles,routes,shots,explode}=new Function('THREE',lib+'\nreturn {parts,cats,boards,bundles,routes,shots,explode}')(require('../vendor/build/three.min.js'));
const ids=Object.keys(parts);
assert.equal(ids.length,46);
assert.equal(boards.length,10);
assert.equal(shots.length,32);
for(const [i,shot] of shots.entries()){assert.equal(shot[0],15*i);assert.ok(parts[shot[2]]||['network','whole','map','follow','scan','split'].includes(shot[2]))}
for(let t of [0,.5,1,0]){
 explode(t);
 for(const p of Object.values(parts)){
 const {home,delta,desc,link,spec}=p.userData;
 assert.ok(p.children.length&&desc&&link&&spec);
 assert.deepEqual(p.position.toArray(),home.map((a,i)=>a+t*delta[i]))
 }}
for(const [a,b,k] of [...routes,...bundles])assert.ok(parts[a]&&parts[b]&&['Power','Supply','Motor','Stop','Data'].includes(k));
for(const [a,b] of routes)assert.ok(boards.includes(parts[a])&&boards.includes(parts[b]));
const grid=[['Group','Drawing ID','Assembly','Scope','Function and limits','Related systems']];
let manual='# ARIC component guide\n\nThe Revision C geometry combines modeled dimensions with illustrative packaging. Electronics represent functions. Optional devices are outside the Pi estimate. See [the hardware plan](HARDWARE-C.md) and [the studio guide](STUDIO.md).\n';
for(const [i,cat] of cats.entries()){
 manual+='\n## '+cat+'\n';
 for(const id of ids){
 let d=parts[id].userData;if(d.cat!==i)continue;
 grid.push([cat,id,d.title,d.spec,d.desc,d.link]);
 manual+='\n### '+d.title+'\n\n'+d.spec+'\n\n'+d.desc+'\n\n**Connections** · '+d.link+'\n'
 }}
const out=(p,s)=>fs.writeFileSync(path.resolve(__dirname,'../..',p),s);
const csv=(p,rows)=>out('reports/'+p+'.csv','\uFEFF'+rows.map(r=>r.map(s=>'"'+s.replaceAll('"','""')+'"').join(',')).join('\r\n')+'\r\n');
csv('studio-components',grid);
csv('studio-connections',[['View','From','To','Signal family'],...[bundles,routes].flatMap((r,i)=>r.map(([a,b,k])=>[i?'Board diagram':'Harness concept',parts[a].name,parts[b].name,k]))]);
manual+='\n## Film transcript\n';
for(const [t,n,k,s] of shots)manual+='\n**'+Math.floor(t/60)+':'+String(t%60).padStart(2,'0')+' · '+n+'**\n\n'+s+'\n';
out('docs/COMPONENTS.md',manual);
console.log('Checked parts, travel offsets, network endpoints, boards and film chapters.')
