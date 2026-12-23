"""Linked drivetrain sensitivity to extra mass and assumed traction."""
import csv
import itertools
from pathlib import Path
import numpy as np
from traction import ROOT, run, tread_model, mj, ET, math


def drive_test(payload,mu,v,delay,turn):
    tree=tread_model(payload,mu)
    m=mj.MjModel.from_xml_string(ET.tostring(tree.getroot(),encoding="unicode"))
    d=mj.MjData(m)
    mj.mj_step(m,d,nstep=250)
    for i in range(400 if turn else 250):
        target=min(v,i*.0045)/.11
        d.ctrl[:]=[-target if turn else target,target]
        mj.mj_step(m,d,nstep=5)
    if turn:
        return round(math.atan2(d.xmat[1,3],d.xmat[1,0]),4),round(math.hypot(*d.qpos[:2]),4)
    start=d.qpos[0]
    actual=d.qvel[0]
    furthest=start
    for i in range(200):
        if i*.01>=delay:d.ctrl.fill(0)
        mj.mj_step(m,d,nstep=5)
        furthest=max(furthest,d.qpos[0])
    return round(actual,4),round(furthest-start,4),round(d.qvel[0],4)

if __name__=="__main__":
    with (ROOT/"reports/revC-drive.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["mass_kg","mu","command_mps","delay_s","actual_mps","travel_m","end_mps","turn_rad_4s","turn_drift_m"])
        for payload,mu in itertools.product([0,2,5,10,15],[.2,.45,.7]):
            angle=drive_test(payload,mu,.22,0,True)
            for v,delay in itertools.product([.12,.20,.54],[0,.15,.35]):
                w.writerow([25+payload,mu,v,delay,*drive_test(payload,mu,v,delay,False),*angle])
    with (ROOT/"reports/revC-mass.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["mass_kg","mu","speed","skew","grounded","x_m","tilt_deg","drift_m","peak_Nm","passed"])
        for extra,mu,v,angle in itertools.product([10,15],[.2,.45,.7],[.15,.20],[-5,0,5]):
            w.writerow([25+extra,mu,v,angle,*run((v,extra,mu,20,.5,.002,24,angle))[-6:]])
