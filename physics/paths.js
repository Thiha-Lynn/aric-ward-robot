// Generate the same station sequence and waypoint coordinates as the interactive simulator.
const {route,position,stations,jobs,lobby,car}=require("../simulation");
const paths=jobs.map(({from,to})=>{
  let stops=["dock",from,to,"dock"],points=[];
  for(let i=0;i<3;i++){
    const a=stops[i],b=stops[i+1], f=stations[a][0],g=stations[b][0];
    if(f===g)points.push(...route(f,position(a),position(b)));
    else points.push(...route(f,position(a),lobby),{...car,lift:true},lobby,...route(g,lobby,position(b)));
  }
  return {from,to,points};
});
process.stdout.write(JSON.stringify(paths));
