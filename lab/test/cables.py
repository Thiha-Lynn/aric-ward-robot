"""Round transverse cables and empty floor. Run using the MuJoCo venv (NumPy).
Uses the production profile() and a ray/cylinder intersection in stripe coordinates.
The optical model omits finite spot size, reflectance and inter-beam timing.
"""
import csv
import itertools
import math
from pathlib import Path
import sys
from types import SimpleNamespace
import numpy as np
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"lab"))
from floor_scan import profile,HEIGHT,PITCH,MIN_RISE,TRIP_MARGIN

def trials(rate,speed,mm,skew,tilt,noise,rng):
    inc=1.16/180 if rate==20 else math.radians(.72)
    angles=np.arange(-.58,.58001,inc)
    pitch=PITCH+math.radians(tilt)
    theta=math.radians(skew)
    vertical=np.sin(pitch)*np.cos(angles)
    normal=np.cos(angles)*np.cos(pitch)*math.cos(theta)+np.sin(angles)*math.sin(theta)
    scan=SimpleNamespace(angle_min=-.58,angle_increment=inc)
    rad=mm/2000
    z=HEIGHT-rad
    aa=normal**2+vertical**2
    # Separate empty-floor capture at the same mounting angle, never a
    # sample from the approach itself. Fixed tilt only, no dynamic correction.
    clear=HEIGHT/vertical
    reference=np.median(HEIGHT-clear*np.cos(angles)*math.sin(PITCH))
    results=[]
    for frame in range(20):
        alerted=False
        for x in np.arange(1.42-frame/20*speed/rate,.68,-speed/rate):
            q=x*math.cos(theta)
            proj=q*normal+z*vertical
            disc=proj**2-aa*(q*q+z*z-rad*rad)
            hit=(proj-np.sqrt(np.maximum(disc,0)))/aa
            ranges=np.minimum(HEIGHT/vertical,np.where((disc>=0)&(rad>0),hit,np.inf))
            if noise:ranges+=rng.normal(0,noise/1000,len(ranges))
            scan.ranges=ranges.tolist()
            if (profile(scan,None)>=MIN_RISE if "--raw" in sys.argv else profile(scan,None,reference)>=TRIP_MARGIN):
                alerted=True
                break
        results.append(alerted)
    return sum(results)

if __name__=="__main__":
    rng=np.random.default_rng(417)
    file="revC-uncalibrated.csv" if "--raw" in sys.argv else "revC-cables.csv"
    with (ROOT/"reports"/file).open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow("hz speed_mps cable_mm skew_deg pitch_error_deg range_sigma_mm alerts trials".split())
        for (hz,v),mm,skew,(tilt,noise) in itertools.product(
            [(20,.54),(20,.2),(6,.2),(6,.12)],[0,6,8,10,12,20],[-30,0,30],
            [(0,0),(0,4),(-.15,4),(.15,4),(0,20),(.4,4)]):
            w.writerow([hz,v,mm,skew,tilt,noise,trials(hz,v,mm,skew,tilt,noise,rng),20])
