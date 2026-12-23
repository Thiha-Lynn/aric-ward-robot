"""Compare a transverse cable and a blank floor under identical sampled noise.
Uses a fixed calibrated reference. 'drift' is a mounting change AFTER calibration.
"""
import argparse
import csv
import itertools
import math
from pathlib import Path
import sys
from types import SimpleNamespace
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from floor_scan import PITCH,HEIGHT,TRIP_MARGIN,BEAMS,profile

def flags(ranges,angles):
    h=HEIGHT-ranges*np.cos(angles)*math.sin(PITCH)
    valid=((ranges>=.07)&(ranges<=2.4)&(abs(ranges*np.sin(angles))<.325)&
           (h>=TRIP_MARGIN)&(h<.045))
    stop=valid.shape[-1]-BEAMS+1
    hits=valid[...,:stop].copy()
    for j in range(1,BEAMS):
        hits &= valid[...,j:j+stop]
    return hits.any(axis=-1)

def condition(settings,phases,seed,case):
    hz,v,mm,skew,drift,sigma=settings
    step=v/hz
    inc=1.16/180 if hz==20 else math.radians(.72)
    angles=np.arange(-.58,.58001,inc)
    pitch=PITCH+math.radians(drift)
    theta=math.radians(skew)
    vertical=np.sin(pitch)*np.cos(angles)
    normal=np.cos(angles)*np.cos(pitch)*math.cos(theta)+np.sin(angles)*math.sin(theta)
    r=mm/2000
    z=HEIGHT-r
    a=normal**2+vertical**2
    xs=np.arange(1.42,.68,-step)[None,:]-np.arange(phases)[:,None]*step/phases
    keep=xs>.68
    q=xs[...,None]*math.cos(theta)
    proj=q*normal+z*vertical
    disc=proj**2-a*(q*q+z*z-r*r)
    hit=(proj-np.sqrt(np.maximum(disc,0)))/a
    flat=HEIGHT/vertical
    touched=(disc>=0)&(hit>0)&(hit<flat)
    rng=np.random.default_rng([seed,case])
    error=rng.normal(0,sigma/1000,hit.shape)
    with_cable=np.where(touched,hit,flat)+error
    empty=flat+error
    out=[]
    for data in (with_cable,empty):
        alert=flags(data,angles)
        # Each original detector call checks one fan. Cross-check one positive
        # (if any) and one arbitrary fan per condition against that exact code.
        for x,y in [(0,0),np.unravel_index(alert.argmax(),alert.shape)]:
            scan=SimpleNamespace(angle_min=-.58,angle_increment=inc,ranges=data[x,y].tolist())
            if bool(alert[x,y])!=(profile(scan,None,0.)>=TRIP_MARGIN):
                raise AssertionError(("detector mismatch",case,x,y))
        out.append((alert & keep).any(axis=1))
    cable,blank=out
    # Count as a distinct detection only if the corresponding blank was clear.
    counts=[int(x.sum()) for x in (cable & ~blank,~cable & ~blank,cable & blank,~cable & blank)]
    assert sum(counts)==phases
    return [case,*settings,phases,*counts]

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seed',type=int,default=417)
    p.add_argument('--phases',type=int,default=64)
    p.add_argument('--out',type=Path,required=True)
    args=p.parse_args()
    if not 1<=args.phases<=256 or args.seed<0:p.error("Use 1–256 phases and a nonnegative seed")
    args.out.parent.mkdir(exist_ok=True,parents=True)
    with args.out.open("x",newline="") as f:
        w=csv.writer(f)
        w.writerow("case hz speed_mps diameter_mm skew_deg drift_deg noise_mm pairs cable_only neither both blank_only".split())
        for i,setting in enumerate(itertools.product([6,20],[.12,.20,.54],[6,8,10,12,20],[-30,0,30],[-.20,-.10,0,.10,.20],[4,20])):
            w.writerow(condition(setting,args.phases,args.seed,i))
            if (i+1)%100==0:
                f.flush()
                print(i+1,"conditions",flush=True)
    print((i+1)*args.phases,"pairs")
if __name__=="__main__":main()
