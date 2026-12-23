"""Tread comparison on an 80 mm wide vertical strip. No change to solver compliance."""
import csv
import itertools
import math
from multiprocessing import Pool
from pathlib import Path
import mujoco as mj
from revision import ROOT, design, ET, tilt
import sys

LINKED="--independent" not in sys.argv


def tread_model(mass=2, mu=.45, height=0, phase=0, timestep=.002, count=24, angle=0):
    tree=design()
    tree.getroot().set("model","ARIC C 220 mm tread test")
    tree.find("option").set("timestep",str(timestep))
    tree.find(".//geom[@name='cargo']").set("mass",str(mass))
    g=tree.find(".//default[@class='drive']/geom")
    g.set("friction",f"{mu} .003 .0001")
    if count:
        g.set("size",".102 .024")
        g.set("mass",str(2-count*.003))
        for wheel in tree.findall('.//body/body'):
            for i in range(count):
                a=(i+phase)*2*math.pi/count
                ET.SubElement(wheel,"geom",name=f"tread{wheel.get('name')}_{i}",
                    type="box",pos=f"{.105*math.sin(a)} 0 {.105*math.cos(a)}",
                    euler=f"0 {a} 0", size=".010 .023 .005",mass=".003",
                    priority="1",friction=f"{mu} .003 .0001",rgba=".12 .18 .19 1")
    if LINKED:
        # Approximate one geared motor per side with a 1:1 front/rear chain.
        # Preserve the original summed 12 Nm torque cap per side.
        eq=ET.SubElement(tree.getroot(),"equality")
        a=tree.find("actuator")
        for side in "LR":
            ET.SubElement(eq,"joint",joint1=side+"1",joint2=side+"0",
                          polycoef="0 1 0 0 0",solref=".006 1")
            a.remove(a.find(f"velocity[@joint='{side}1']"))
            motor=a.find(f"velocity[@joint='{side}0']")
            motor.set("forcerange","-12 12")
            motor.set("kv","6")
    if height:
        ET.SubElement(tree.find("worldbody"),"geom",name="strip",type="box",
                      pos=f"1.54 0 {height/2000}",size=f".04 1 {height/2000}",euler=f"0 0 {math.radians(angle)}")
    return tree


def run(params):
    speed,*args=params
    tree=tread_model(*args)
    m=mj.MjModel.from_xml_string(ET.tostring(tree.getroot(),encoding="unicode"))
    d=mj.MjData(m)
    steps=round(.01/m.opt.timestep)
    mj.mj_step(m,d,nstep=steps*50)
    grounded=len({int(m.geom_bodyid[g]) for c in d.contact for g in c.geom if m.geom_bodyid[g]>1})
    peak=drift=torque=0.
    for i in range(round(300/speed)):
        d.ctrl.fill(min(speed,i*.0045)/.11)
        mj.mj_step(m,d,nstep=steps)
        peak=max(peak,tilt(d))
        drift=max(drift,abs(float(d.qpos[1])))
        torque=max(torque,max(abs(d.actuator_force)))
    x=float(d.qpos[0])
    return [*params,grounded,round(x,4),round(peak,3),round(drift,4),round(torque,3),grounded==4 and x>2.1 and peak<10 and drift<.15]


if __name__=="__main__":
    model=tread_model()
    ET.indent(model)
    if LINKED:model.write(ROOT/"physics/revC.xml",encoding="unicode")
    nominal=list(itertools.product([.15,.2,.35],[0,2,5],[.2,.45,.7],[20],[0],[.002],[0,24],[0]))
    stress=list(itertools.product([.15,.2],[0,2,5],[.2,.45,.7],[10,15,20],[.25,.5,.75],[.002],[24],[-5,0,5]))
    fine=list(itertools.product([.2],[0,2,5],[.2,.45,.7],[20],[0,.5],[.001],[24],[0]))
    file = "revC-traction.csv" if LINKED else "revC-independent.csv"
    with Pool(2) as pool,(ROOT/"reports"/file).open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow("group speed_mps payload_kg friction height_mm phase dt blocks skew_deg grounded_wheels final_x_m tilt_deg drift_m peak_Nm passed".split())
        for name,tests in [('nominal',nominal),('stress',stress),('fine',fine)]:
            n=0
            for row in pool.imap(run,tests):
                w.writerow([name,*row])
                n+=int(row[-1])
            print(name,n,len(tests),flush=True)
            f.flush()
