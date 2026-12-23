// Planned totals per row in THB. The original Pi price includes the cooler and card.
const budgets = [
  ["Drive donor",5000,5000,5000,"New matched motors, controller, pack and charger. Verify exact board, protections and recalls first."],
  ["Raspberry Pi 5",3500,6390,3980,"Original bundle. Revised prices use 8 GB for full and 4 GB for lab. Benchmark before ordering."],
  ["Active cooler",0,230,230,"WaveShare BO-PI5-HAC listing."],
  ["Storage",0,450,450,"High-endurance microSD and spare image. Allowance."],
  ["2D LiDAR",3000,2895,2895,"YDLIDAR X2 kit listing. Verify USB adapter and ROS driver. Navigation only."],
  ["USB camera",800,800,0,"Deferred in lab. Test with props and a spotter."],
  ["Cargo shell",4000,4000,2200,"Lab uses a simple hard case and restraints. Full version needs dimensional and cleaning tests."],
  ["Lock & feedback",600,700,700,"Latch, ESP32 and lid switches. Test independent confirmation."],
  ["Cold insert",800,800,0,"Deferred. Lab uses synthetic temperatures. Qualification is additional."],
  ["Touchscreen",1500,1500,0,"Lab reuses an existing phone or tablet."],
  ["Stop & electrical",1500,2700,2700,"Stop switch, power isolation, regulated rails, fuses and harness. Engineering review required."],
  ["Floor cue & audio",300,300,300,"Barometer is advisory. Use an independent landing marker."],
  ["Base hardware",0,1400,1400,"Supports, adapter plate, brackets and guards. Quote after fit test."],
  ["Drive supervision",0,900,900,"Separate motion watchdog, enable interface and feedback. Lab allowance only."],
  ["Contact bumper",0,900,900,"Low perimeter contact detection. No safety rating assumed."]
];
function totals(column) {
  const parts=budgets.reduce((sum,r)=>sum+r[column],0);
  const reserve=column===1?3200:Math.ceil(parts*.15);
  return {parts,reserve,total:parts+reserve};
}
if (typeof module!=="undefined") module.exports={budgets,totals};
