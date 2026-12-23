"""Replay navigation goals in a simplified physical ward with perfect pose feedback."""
import json
import subprocess
from check import ROOT, drive, math, mj, model, tilt, write


def run(m, path):
    d=mj.MjData(m)
    d.qpos[0:2]=[4.,-15.]
    d.qpos[3:7]=[2**-.5,0,0,2**-.5]
    mj.mj_step(m,d,nstep=250)
    contacts=set()
    peak=0.
    max_offset=0.
    start=(4.,-15.)
    for count,point in enumerate(path["points"]):
        x,y=point["x"],-point["y"]
        deadline=d.time+80
        while d.time<deadline:
            dx,dy=x-d.qpos[0],y-d.qpos[1]
            dist=math.hypot(dx,dy)
            if dist<.035:
                drive(d,0.)
                mj.mj_step(m,d,nstep=75)
                break
            heading=math.atan2(d.xmat[1,3],d.xmat[1,0])
            err=math.remainder(math.atan2(dy,dx)-heading,2*math.pi)
            v=0 if abs(err)>.10 else min(.20 if x==31 and (point.get("lift") or start[1]==-4.5) else .55,1.35*dist)
            drive(d,v,max(-1.15,min(1.15,3*err)))
            mj.mj_step(m,d,nstep=5)
            peak=max(peak,tilt(d))
            max_offset=max(max_offset,abs(dx if x==start[0] else dy))
            for c in d.contact:
                for idx in c.geom:
                    name=m.geom(idx).name
                    if name.startswith("wall"):
                        contacts.add(name)
        else:
            print(path["from"],"stuck on",point,"at",d.qpos[:3],contacts)
            return count,round(d.time,2),len(contacts),round(peak,2),round(max_offset,3),False
        start=(x,y)
    return len(path["points"]),round(d.time,2),len(contacts),round(peak,2),round(max_offset,3),not contacts and peak<10 and max_offset<.20


def main():
    paths=json.loads(subprocess.check_output(["node",str(ROOT/"physics"/"paths.js")]))
    rows=[]
    for mass in [0,5]:
        m=model(mass,layout=True)
        for path in paths:
            row=[path["from"],path["to"],mass,*run(m,path)]
            rows.append(row)
            print(*row,flush=True)
    write("routes.csv","origin destination constant_payload_kg goals_reached motion_s distinct_walls_touched peak_tilt_deg max_lateral_m passed",rows)
    if not all(row[-1] for row in rows):
        raise SystemExit("Inspect route anomalies")


if __name__=="__main__":
    main()
