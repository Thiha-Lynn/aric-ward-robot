"""Paired draw stress study for the linked Revision C drive. No real lift commands."""
import argparse
import csv
import itertools
import json
import math
from multiprocessing import Pool
from pathlib import Path
import random
import sys
import numpy as np
from traction import ROOT, ET, mj, tread_model, tilt, LINKED

HEADER="draw speed_mps payload_kg mu height_mm width_mm skew_deg phase lateral_load_m torque_limit_Nm dt_s grounded final_x_m final_y_m peak_drift_m peak_tilt_deg peak_Nm cleared passed reason".split()

def design(seed,count):
    rng=random.Random(seed)
    for i in range(count):
        # Keep 20 mm height fixed and change potentially unmeasured conditions.
        # Three of four groups change only one factor family from the baseline.
        group=i%4
        mass=rng.uniform(.2,5)
        mu=rng.uniform(.2,.7)
        angle=rng.uniform(-5,5)
        phase=rng.random()
        width=rng.uniform(40,120) if group in (1,3) else 80.
        offset=rng.uniform(-.06,.06) if group in (2,3) else 0.
        cap=rng.uniform(9,12) if group==3 else 12.
        for speed in (.15,.20):
            yield (i,speed,mass,mu,20,width,angle,phase,offset,cap,.002)

def simulate(inputs):
    i,speed,mass,mu,height,width,angle,phase,offset,cap,dt=inputs
    tree=tread_model(mass,mu,height,phase,dt,24,angle)
    tree.find(".//geom[@name='strip']").set("size",f"{width/2000} 1 {height/2000}")
    # Change payload center of mass, keeping the inertial box inside the cargo envelope.
    tree.find(".//geom[@name='cargo']").set("pos",f"0 {offset} .35")
    for motor in tree.findall(".//velocity"):
        motor.set("forcerange",f"{-cap} {cap}")
    m=mj.MjModel.from_xml_string(ET.tostring(tree.getroot(),encoding="unicode"))
    d=mj.MjData(m)
    steps=round(.01/dt)
    mj.mj_step(m,d,nstep=50*steps)
    grounded=len({int(m.geom_bodyid[g]) for c in d.contact for g in c.geom if m.geom_bodyid[g]>1})
    peak=drift=torque=0.
    for k in range(round(300/speed)):
        d.ctrl.fill(min(speed,k*.0045)/.11)
        mj.mj_step(m,d,nstep=steps)
        drift=max(drift,abs(float(d.qpos[1])))
        peak=max(peak,tilt(d))
        torque=max(torque,max(abs(d.actuator_force)))
    if not np.isfinite(d.qpos).all() or any(w.number for w in d.warning):
        raise ArithmeticError("Invalid MuJoCo run "+str(inputs))
    x,y=map(float,d.qpos[:2])
    reasons=[msg for msg,failed in [('contact',grounded!=4),('short',x<=2.1),('tilt',peak>=10),('drift',drift>=.15)] if failed]
    return [*inputs,grounded,x,y,drift,peak,torque,x>2.1,not reasons,'+'.join(reasons) or 'ok']

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--draws',type=int,default=600)
    p.add_argument('--seed',type=int,default=417)
    p.add_argument('--workers',type=int,default=2)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--replay',type=int,help="Zero-based draw to repeat at both speeds")
    a=p.parse_args()
    if not LINKED or a.draws<1 or a.workers<1 or (a.replay is not None and a.replay<0):p.error("Require linked drive and positive run counts")
    cases=design(a.seed,a.draws)
    if a.replay is not None:
        cases=itertools.islice(design(a.seed,a.replay+1),2*a.replay,None)
    a.out.parent.mkdir(exist_ok=True,parents=True)
    with a.out.open("x",newline="") as f,Pool(a.workers) as pool:
        w=csv.writer(f);w.writerow(HEADER)
        good=0
        for n,row in enumerate(pool.imap(simulate,cases,chunksize=2),1):
            w.writerow(row)
            good+=row[-2]
            if n%100==0:
                print(n,"runs",good,"passed",flush=True)
                f.flush()
    print(json.dumps(dict(seed=a.seed,completed=n,passed=good,version=mj.__version__)))

if __name__=="__main__":main()
