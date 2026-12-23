"""Produce an offline editable purchasing comparison and row-level CSV."""
import csv, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
C="https://th.cytron.io/"
acme="https://www.acmedevice.com/product/14560/wheelchair-brushed-dc-motor-รุ่น-my1016z-250w24v-24vdc-13-4a-250w-75r-min"
x2="https://www.arduitronics.com/product/4403/ydlidar-x2-lidar-360-degree-laser-range-scanner-8m-supports-ros"
# component, quantity, unit THB, source, condition, reusable category
items=[
 ["MY1016Z 24 V 75 rpm",2,1200,acme,"Surplus lead. Match two tested units and verify torque, output shaft, brakes and encoders.",""],
 ["Cytron MDDS30",1,2990,C+"p-30amp-7v-35v-smartdrive-dc-motor-driver-2-channels","Check stall current and regeneration with the selected pack.",""],
 ["220 mm treaded wheels and hubs",4,400,"","Custom target. Verify the 24-block tread, traction and floor marking.",""],
 ["Frame and enclosed side drives",1,1900,"","Stock, sprockets, chain, bearings, brackets and guards. Assumes a university workshop.",""],
 ["24 V traction battery and charger",1,3200,"","Matched commercial set. Require current limits, charge and braking compatibility.",""],
 ["Stop, isolation and power",1,2700,"","Allowance for stop hardware, brake interface, disconnect, protection, wiring and regulated rails. Independent review required.",""],
 ["Pico 2",1,206,C+"c-robot-chassis/p-raspberry-pi-pico-2","Command timeout and encoder interface. No safety rating.",""],
 ["Encoder pair and interface",1,794,"","Include harnesses, mounting and level matching.",""],
 ["Contact bumper",1,900,"","Low perimeter contact switches. Lab backup only.",""],
 ["Box and restraints",1,1000,"","Dummy cargo, cleanable shell, brackets and retention.",""],
 ["Latch and lid sensors",1,600,"","Require independent locked and closed feedback.",""],
 ["Roof scanner · X2",1,2895,x2,"Navigation experiment. Verify USB kit and ROS 2 support.",""],
 ["Low scanner · X2",1,2895,x2,"A candidate to map low objects. Coverage test required.","low"],
 ["Downward scanner · X2 price proxy",1,2895,x2,"Price comparison only. 6 Hz cannot reproduce the 20 Hz model. Borrow a validated sensor for cable trials.","down"],
 ["Pi 5 · 4 GB",1,4202,C+"c-hat-for-rpi-5/p-raspberry-pi-5-with-4gb-ram","Benchmark navigation and sensor loads. Run Gazebo on a separate workstation.","pi"],
 ["Active cooler",1,230,C+"p-black-active-cooler-for-raspberry-pi-5","Check thermal headroom under load.","pi"],
 ["32 GB microSD",1,460,C+"p-32gb-micro-sd-card-with-noobs-for-rpi","Reimage for the intended ROS host.","pi"]
]
plans=[["Bench · 25k",25000,15,["low","down","pi"]],["Pi lab · 30k",30000,15,["low","down"]],["Three X2 trial · 30k",30000,10,["pi"]],["Buy all · comparison",30000,15,[]]]
def costs(plan):
    parts=sum(q*p for _,q,p,_,_,key in items if key not in plan[3])
    return parts,(parts*plan[2]+99)//100
def generate():
    with (ROOT/"reports/revC-parts.csv").open("w",newline="",encoding="utf-8-sig") as f:
        w=csv.writer(f)
        w.writerow(["Item","Quantity","Unit THB","Evidence","URL","Condition"]+[p[0] for p in plans])
        for name,q,price,url,note,key in items:
            w.writerow([name,q,price,"Thai listing" if url else "Target",url,note]+[0 if key in p[3] else q*price for p in plans])
        for label,values in [("Parts",[costs(p)[0] for p in plans]),("Reserve",[costs(p)[1] for p in plans]),("Total",[sum(costs(p)) for p in plans]),("Headroom",[p[1]-sum(costs(p)) for p in plans])]:
            w.writerow([label]+[""]*5+values)
    page=(ROOT/"lab/web/parts.html").read_text()
    (ROOT/"ARIC-Hardware.html").write_text(page.replace("/*PARTS*/",json.dumps(items,ensure_ascii=False)).replace("/*PLANS*/",json.dumps(plans,ensure_ascii=False)))
if __name__=="__main__":
    generate()
    for plan in plans:print(plan[0],costs(plan),sum(costs(plan)))
