const rooms=['Dock','Pharmacy','Outpatients','Laboratory','Supply store','Ward A','Ward B','Nurses’ station','Treatment'];
const hospital=group(null,'Hospital'),levels=[],walls=[],doors=[],people=[];
function floor(f){
 const g=group(hospital,'Level '+f);levels.push(g);const wall=group(g,'Partitions');walls.push(wall);
 const trim=f===1?teal:0x476bc6, wood=0xd4a47c;
 const b=(...a)=>box(g,...a),c=(...a)=>cyl(g,...a);
 b(steel,19,-.22,9.85,36.4,.4,18.1,.12);b(ice,19,-.035,9.85,36.22,.07,17.9);
 for(let [x,z,w,d,col] of [[7.5,3.8,12.9,5.6,0xc4e8df],[20.65,3.8,13.2,5.6,0xd5e8f4],[31,4.85,3,3.4,0x89acc3],[4.5,16.56,7,4,0xd4e2f5],[13.45,16.56,10.8,4,0xc3e0e0],[24.85,16.56,11.7,4,0xf6dec9]])b(col,x,.002,z,w,.008,d);
 for(let i=2;i<37;i++)b(0xc1d2de,i,.006,9.85,.012,.005,17.6);
 for(let i=2;i<19;i++)b(0xc1d2de,19,.006,i,36,.005,.012);
 for(let z of [7.2,13.8])b(trim,19,.01,z,35.5,.008,.06);
 for(const {kind,x,y:z,w,d} of SITE.boxes){
 if(kind==='wall'||kind==='lift'){
 const b=(...a)=>box(wall,...a);
 let h=kind==='lift'?2.24:z===1?2.65:z>18?.54:1.26;
 b(snow,x,h/2,z,w,h,d);b(metal,x,.1,z,w+.04,.17,d+.04);b(trim,x,h-.16,z,w+.02,.13,d+.02);
 if(z===1)for(let a=3;a<36;a+=3){b(0x78aec4,a,1.51,1.09,2.7,1.8,.06);b(snow,a,1.51,1.14,.075,1.8,.06);b(snow,a,.6,1.18,2.8,.08,.24)}
 }else if(kind==='seats'){
 b(steel,x,.29,z,w,.12,.58);
 for(let j=.5;j<Math.floor(w/.86);j++)for(let s of [-1,1]){
 let u=x-w/2+j*.86;b(j%3===.5?trim:0x498baf,u,.46,z+s*.39,.79,.16,.63,.07);b(trim,u,.8,z+s*.14,.79,.69,.15,.06);b(steel,u,.2,z+s*.39,.09,.45,.42)
 }}else if(kind==='counter'){
 b(snow,x,.5,z,w,1,d);b(wood,x,1.04,z,w+.09,.1,d+.07,.045);
 for(let j=-1.5;j<=1.5;j++)b(trim,x+j,.6,z,.92,.4,d+.01);
 b(steel,x,1.23,z,.13,.31,.16);b(ink,x,1.48,z,.69,.41,.08,.03);b(0x5cb9ca,x,1.48,z+.045,.61,.33,.02);
 for(let i=0;i<6;i++){c(snow,x-1.66+i*.19,1.21,z,.075,.25);c(i%2?gold:teal,x-1.66+i*.19,1.36,z,.064,.06)}
 }else if(kind==='unit'){
 if(f===2||z>14&&x<19){
 for(let i of [-1,1])for(let j of [-1,1]){c(metal,x+.46*i,.32,z+.88*j,.05,.5);c(ink,x+.46*i,.13,z+.88*j,.12,.07,'x')}
 b(steel,x,.52,z,1.23,.17,2.16);b(snow,x,.7,z,1.16,.23,2.12,.09);b(trim,x,.83,z+.3,1.17,.13,1.46,.06);b(ice,x,.87,z-.72,.87,.2,.48,.09);
 for(let i of [-1,1]){b(metal,x,.82,z+1.08*i,1.22,.5,.08);b(metal,x+i*.59,1,z,.04,.05,1.45);for(let j of [-1,1])c(metal,x+i*.59,.81,z+j*.69,.025,.42)}
 c(steel,x+.55,1.18,z-.84,.022,1.93);b(steel,x+.43,2.11,z-.84,.35,.04,.05);b(0x9de0eb,x+.32,1.87,z-.84,.18,.41,.093,.04);
 }else{
 b(metal,x,.54,z,1.2,1.08,2.12);b(snow,x,1.1,z,1.23,.08,2.17);
 for(let i=0;i<5;i++)for(let k of [-1,1]){b(ice,x+.605*k,.56,z-.83+i*.415,.03,.9,.387);b(steel,x+.625*k,.83,z-.83+i*.415,.04,.06,.22);b([teal,gold,blue][i%3],x+.28*k,1.23,z-.83+i*.415,.45,.18,.31)}
 }}else if(kind==='plant'){
 c(snow,x,.31,z,.3,.62);for(let i=0;i<7;i++)ball(g,i%2?0x238472:0x64b58a,x+.16*Math.cos(i),.95,z+.15*Math.sin(i),.17,.48,.17).rotation.z=.34*Math.sin(i)
 }else if(kind==='charger'&&f===1){
 b(ink,x,.42,z,1,.84,.55,.08);b(mint,x,.6,z-.28,.76,.08,.04);for(let k of [-1,1])b(brass,x+k*.09,.16,z-.295,.09,.1,.04)
 }}
 for(let x of [4,9,15,21,26,31]){
 let z=[9,21,31].includes(x)?6.58:14.42;
 for(let k of [-1,1])box(wall,x===31?dark:trim,x+.98*k,.78,z,.13,1.56,.24);
 b(trim,x,.021,z,1.88,.02,.23)
 }
 for(let k of [-1,1])doors.push(box(g,metal,31+k*.465,1.03,6.57,.923,2.06,.09));
 b(ink,31,2.18,6.57,2.4,.27,.26);label(g,'L'+f+'   /   LIFT A',mint,31,2.18,6.71,1.67,.21);
 // Wheelchair and instrument trolley parked clear of the recorded path.
 for(let k of [-1,1]){c(dark,34.5+k*.36,.37,10,.36,.065,'x');c(metal,34.5+k*.36,.37,10,.29,.07,'x');c(ink,34.5+k*.36,.12,10.52,.11,.065,'x');c(metal,34.5+k*.36,.8,9.75,.026,.91)}
 b(trim,34.5,.56,10.19,.67,.12,.59);b(trim,34.5,.86,9.89,.67,.67,.12);
 for(let x of [2.4,35.3]){
 for(let i of [-1,1])for(let j of [-1,1]){c(steel,x+.45*i,.59,4+.29*j,.028,1);c(dark,x+.45*i,.1,4+.29*j,.1,.05,'x')}
 for(let y of [.26,.6,.96])b(metal,x,y,4,1,.05,.68);b(snow,x,1.12,4,.71,.3,.48);b(red,x,1.29,4,.28,.03,.07);b(red,x,1.29,4,.07,.03,.28)
 }
}
floor(1);floor(2);
for(let i=0;i<6;i++){
 let h=group(hospital,'Staff '+i),skin=[0xb5714f,0xeab189,0x845134][i%3],col=[teal,blue,snow][i%3],limbs=[];
 ball(h,skin,0,1.53,0,.145,.18,.15);ball(h,ink,0,1.63,-.03,.155,.12,.145);
 box(h,col,0,1.04,0,.45,.68,.3,.14);box(h,ice,.092,1.18,.15,.1,.15,.03);box(h,teal,.092,1.21,.17,.08,.03,.01);
 for(let k of [-1,1]){
 let leg=group(h,'Leg',k*.114,.77,0),arm=group(h,'Arm',k*.25,1.28,0);limbs.push(leg,arm);
 cyl(leg,dark,0,-.34,0,.092,.68);box(leg,ice,0,-.68,.055,.18,.16,.32,.07);
 cyl(arm,col,0,-.15,0,.074,.32);cyl(arm,skin,0,-.42,0,.065,.29);ball(arm,skin,0,-.59,0,.074,.11,.074)
 }
 people.push({h,limbs})
}
function staffTime(t){
 people.forEach(({h,limbs},i)=>{
 const a=(t*.97+i*4.3)%12,x=[6,17,28][i%3],z=i<3?12.59:8.38;
 h.position.set(x+3-Math.abs(6-a),.02,z);h.rotation.y=a<6?PI/2:-PI/2;
 limbs.forEach((l,j)=>l.rotation.x=Math.sin(t*5.8+i)*.36*[1,-1,-1,1][j])
 })
}
