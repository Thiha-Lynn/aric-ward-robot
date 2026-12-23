"""Run serial Gazebo deliveries. Keep raw telemetry and partial evidence on error."""
import argparse
import csv
import datetime as dt
import fcntl
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import sys
import time
import traceback
import integration as sim
from suite import ROOT, SITE, check_delivery

FIELDS="sim_time elapsed index phase leg floor x y yaw speed total locked loaded lift receipt transfers plans temp nearest low_min profile hold stop alert".split()
FILES="lab/mission.py lab/elevator.py lab/floor_scan.py lab/ros/ward.sdf lab/ros/nav.yaml lab/ros/ward.pgm lab/scene.json lab/test/integration.py lab/test/suite.py lab/test/batch.py".split()

def write(path,data):
    tmp=path.with_suffix('.partial')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False))
    tmp.replace(path)

def stamp():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def record(out,seq,index,mode):
    prefix=f"{seq:04d}-r{index}"
    start=time.monotonic()
    summary=dict(run=seq,route=index,mode=mode,started=stamp(),status="running",
                 trace=prefix+".csv",result=prefix+".json")
    peak=0.
    snapshots=0
    last={}
    with (out/summary["trace"]).open("w",newline="",buffering=1) as f:
        w=csv.writer(f)
        w.writerow(["wall_s","request",*FIELDS])
        def sample(command,s):
            nonlocal peak,snapshots,last
            last=s
            w.writerow([time.monotonic()-start,command or "state",*(s.get(k) for k in FIELDS)])
            snapshots+=1
            if s['phase'] in ('drive','enter','exit'):
                peak=max(peak,s['speed'])
                if not s['locked']:raise RuntimeError("Open lid during motion phase")
        sim.observe=sample
        try:
            negative=mode if mode in ("wrong","sill","offline") else None
            state=sim.run(index,mode=="stop",negative,mode=="fixture")
            if negative:
                assert state["speed"]<.01 and state["loaded"]
                summary["status"]="expected rejection"
            else:
                check_delivery(index,state)
                summary["status"]="delivered"
        except BaseException:
            summary["status"]="failed"
            summary["error"]=traceback.format_exc()
            sim.observe=None
            try:sim.api("stop")
            except Exception:pass
        finally:
            sim.observe=None
    write(out/summary["result"],last)
    summary.update(wall_s=time.monotonic()-start,rows=snapshots,peak_mps=peak)
    for key in ("receipt","elapsed","total","plans","transfers","alert"):
        summary[key]=last.get(key)
    if last:summary['dock_error_m']=math.hypot(last['x']-4,last['y']-15) if last['phase']=='complete' else None
    return summary


def main():
    if not __debug__:raise SystemExit("Assertions required. Disable Python optimization.")
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--routes',nargs='+',type=int,choices=range(6),default=[4])
    p.add_argument('--repeat',type=int,default=1)
    p.add_argument('--mode',choices=['normal','fixture','stop','wrong','sill','offline'],default='normal')
    args=p.parse_args()
    if not 1<=args.repeat<=1000:p.error("repeat must be 1 to 1000")
    if args.mode not in ('normal','stop') and any(i in (1,4) for i in args.routes):
        p.error("Selected case requires a floor change. Use routes 0, 2, 3 or 5.")
    trials=ROOT/'trials'
    trials.mkdir(exist_ok=True)
    lock=(trials/'batch.lock').open('w')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:raise SystemExit("Another ARIC batch is running.")
    s=sim.api()
    if s.get('backend')!='Nav2 · Gazebo' or s['phase']!='ready' or s['speed']>.01 or s['alert'] or s['stop'] or s['loaded'] or any(s['faults'].values()):
        raise SystemExit("Need a clean idle lab at the dock. Preserve the current run before resetting.")
    out=trials/dt.datetime.now().strftime('%Y%m%d-%H%M%S-%f')
    out.mkdir()
    print("Evidence",out,flush=True)
    meta=dict(start=stamp(),host=platform.platform(),python=platform.python_version(),
              settings=vars(args),files={name:hashlib.sha256((ROOT/name).read_bytes()).hexdigest() for name in FILES},
              scheduled=args.repeat*len(args.routes),runs=[])
    write(out/'manifest.json',meta)
    for seq,index in enumerate(args.routes*args.repeat,1):
        print(f"Trial {seq}/{meta['scheduled']} · {SITE['jobs'][index]}",flush=True)
        row=record(out,seq,index,args.mode)
        meta['runs'].append(row)
        write(out/'manifest.json',meta)
        with (out/'summary.csv').open('a',newline='') as f:
            keys="run route mode status receipt elapsed total transfers plans dock_error_m peak_mps rows wall_s alert".split()
            w=csv.DictWriter(f,keys,extrasaction='ignore')
            if seq==1:w.writeheader()
            w.writerow(row)
        print(row['status'],row.get('elapsed'),flush=True)
        if row['status']=='failed':raise SystemExit(row['error'])
    meta['finished']=stamp()
    write(out/'manifest.json',meta)
    sim.api('reset')
    time.sleep(1)
    sim.wait(lambda s:s['phase']=='ready')
    sim.api('select',index=s['index'])
    sim.api('auto',on=s['auto'])
    sim.wait(lambda v:v['index']==s['index'] and v['auto']==s['auto'])
    print('Saved',out/'summary.csv')

if __name__=="__main__":
    main()
