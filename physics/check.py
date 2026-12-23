"""Headless MuJoCo screening. These are model outputs, never measured performance."""
from pathlib import Path
import csv
import itertools
import math
import xml.etree.ElementTree as ET

import mujoco as mj

ROOT = Path(__file__).resolve().parents[1]
RADIUS = .08255
TRACK = .398


def model(payload=2., friction=.7, step_mm=0, layout=False, support_gap_mm=1.5, support_radius=.035):
    xml = ET.parse(ROOT / "physics" / "ward.xml")
    world = xml.find("worldbody")
    xml.find(".//geom[@name='cargo']").set("mass",str(payload))
    for tyre in ["tyreL", "tyreR"]:
        xml.find(f".//geom[@name='{tyre}']").set("friction",f"{friction} .003 .0001")
    for support,x in [("nose",.24),("tail",-.24)]:
        z=support_radius-RADIUS+support_gap_mm/1000
        x=math.copysign(min(abs(x),.30-support_radius),x)
        xml.find(f".//geom[@name='{support}']").set("size",str(support_radius))
        xml.find(f".//geom[@name='{support}']").set("pos",f"{x} 0 {z}")
    if step_mm:
        h = step_mm / 2000
        ET.SubElement(world,"geom",name="sill",type="box",pos=f"1.54 0 {h}",size=f".04 1 {h}")
    if layout:
        add_map(world)
    return mj.MjModel.from_xml_string(ET.tostring(xml.getroot(),encoding="unicode"))


def add_map(world):
    def wall(x1,y1,x2,y2):
        pos=f"{(x1+x2)/2} {-(y1+y2)/2} .5"
        size=f"{(x2-x1)/2} {(y2-y1)/2} .5"
        ET.SubElement(world,"geom",name="wall"+str(len(world)),type="box",
                      pos=pos,size=size,rgba=".57 .71 .76 1")
    for x in [1,37]:
        wall(x-.05,1,x+.05,18.7)
    for y in [1,18.7]:
        wall(1,y-.05,37,y+.05)
    for y,doors in [(6.58,[9,21,31]), (14.42,[4,15,26])]:
        a=1
        for x in doors:
            wall(a,y-.05,x-.95,y+.05)
            a=x+.95
        wall(a,y-.05,37,y+.05)
    for x in [14,27.3,34.6]:
        wall(x-.05,1,x+.05,6.58)
    for x in [8,18.9,30.8]:
        wall(x-.05,14.42,x+.05,18.7)
    for a,b in [(5.5,13.42),(16.5,24.33),(27.67,32.42)]:
        wall(a,9.5,b,11.29)


def drive(d,v,w=0):
    d.ctrl[:]=[(v-w*TRACK/2)/RADIUS,(v+w*TRACK/2)/RADIUS]


def tilt(d):
    return math.degrees(math.acos(max(-1,min(1,float(d.xmat[1,8])))))


def trial(m, target, delay, obstacle=False):
    d=mj.MjData(m)
    dt=m.opt.timestep
    peak=0
    mj.mj_step(m,d,nstep=250)
    for _ in range(round(2.5/dt)):
        drive(d,min(target,.45*(d.time-.5)))
        mj.mj_step(m,d)
        peak=max(peak,tilt(d))
    approach=d.qvel[0]
    start=d.qpos[0]
    if obstacle:
        for _ in range(round((3/target-2.5)/dt)):
            mj.mj_step(m,d)
            peak=max(peak,tilt(d))
        return round(float(d.qpos[0]),4),round(peak,3),bool(d.qpos[0]>2.1)
    # Velocity servo commanded to zero after a hypothetical response delay.
    furthest=start
    for i in range(round(2.5/dt)):
        if i*dt >= delay:
            drive(d,0)
        mj.mj_step(m,d)
        peak=max(peak,tilt(d))
        furthest=max(furthest,d.qpos[0])
    return (round(float(approach),4),round(float(furthest-start),4),round(peak,3),
            bool(abs(d.qvel[0])<.01 and abs(approach-target)<.04 and peak<10))


def write(name,fields,rows):
    with (ROOT / "reports" / name).open("w",newline="") as f:
        writer=csv.writer(f)
        writer.writerow(fields.split())
        writer.writerows(rows)


def main():
    support_rows=[]
    for gap in [-.5,0,.5,1.5,3]:
        m=model(support_gap_mm=gap)
        support_rows.append([gap,*trial(m,.35,.15)])
    write("supports.csv","support_gap_mm approach_mps travel_after_signal_m peak_tilt_deg model_check",support_rows)
    assert abs(support_rows[0][1])<.02, "Negative control no longer exposes wheel unloading"
    assert support_rows[3][-1], "Drive traction regression"
    rows=[]
    for mass,friction in itertools.product([0,2,5],[.20,.45,.70]):
        m=model(mass,friction)
        for v,delay in itertools.product([.2,.35,.55],[0,.15,.35]):
            rows.append([mass,friction,v,delay,*trial(m,v,delay)])
    write("braking.csv","payload_kg tire_mu target_mps delay_s approach_mps travel_after_signal_m peak_tilt_deg model_check",rows)
    print("Servo stops",sum(r[-1] for r in rows),"/",len(rows),"max travel",max(r[5] for r in rows),"m")
    steps=[]
    for mass,friction,height in itertools.product([0,2,5],[.20,.45,.70],[2,5,10,15,20]):
        m=model(mass,friction,height)
        steps.append([mass,friction,height,*trial(m,.35,0,True)])
    write("sills.csv","payload_kg tire_mu raised_strip_mm final_x_m peak_tilt_deg cleared",steps)
    for h in [2,5,10,15,20]:
        print(h,"mm strip cleared",sum(r[-1] for r in steps if r[2]==h),"/ 9")
    if not all(row[-1] for row in rows):
        raise SystemExit("Check braking.csv for outliers")


if __name__=="__main__":
    main()
