"""Build a self-contained trace viewer and audit CSV from a measured batch."""
import argparse
import csv
import json
import math
from pathlib import Path
import statistics
from suite import ROOT,SITE,check_delivery

def read(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))

def group(rows):
    groups={}
    for r in rows:
        groups.setdefault((r['route'],r['mode']),[]).append(r)
    values=[]
    for (i,m),items in groups.items():
        good=[r for r in items if r['status']=='delivered']
        stats=dict(route=i,mode=m,runs=len(items),deliveries=len(good),expected_rejections=sum(r['status']=='expected rejection' for r in items),failures=sum(r['status']=='failed' for r in items))
        for k in ('receipt','elapsed','total','dock_error_m','peak_mps','wall_s'):
            v=[x[k] for x in good]
            for name,fn in [('min',min),('median',statistics.median),('max',max)]:
                stats[k+'_'+name]=fn(v) if v else None
        values.append(stats)
    return values

def build(folder,html=None,scan_file=None,wheel_file=None):
    meta=json.loads((folder/'manifest.json').read_text())
    data=[]
    for row in meta['runs']:
        state=json.loads((folder/row['result']).read_text())
        rows=read(folder/row['trace'])
        if row['status']=='delivered':
            check_delivery(row['route'],state)
            assert state['elapsed']==row['elapsed'] and state['receipt']==row['receipt']
        elif row['status']=='expected rejection':
            assert state['alert'] and not state['transfers'] and state['locked'] and state['receipt'] is None
        assert len(rows)==row['rows']
        # A POST returns a previously published snapshot. Ignore stale pre-dispatch
        # values and use only state GETs from this mission.
        trace=[]
        dispatched=False
        for r in rows:
            if r["request"]=="dispatch":dispatched=True
            if not dispatched or r['request']!='state' or r['phase'] in ('ready','reset','boot'):continue
            frame=[float(r[k]) for k in ('elapsed','x','y','speed','total','floor','profile','wall_s')]
            if not all(map(math.isfinite,frame)):raise ValueError("Invalid telemetry")
            if trace and frame[0]<trace[-1][0]:raise ValueError("Clock went backwards")
            trace.append(frame+[r['phase'],r['locked']])
        if row['status']=='delivered':
            assert trace and trace[-1][8]=='complete' and trace[-1][0]==state['elapsed']
        data.append({**row,"trace":trace,"events":state.get('events',[])})
    if not data:raise ValueError("No recorded trials")
    grouped=group(data)
    with (folder/'by-route.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(grouped[0]))
        w.writeheader();w.writerows(grouped)
    root=ROOT/'reports'
    wheels=[]
    wheel_file=wheel_file or root/'stress-wheels.csv'
    if wheel_file.exists():
        for r in read(wheel_file):
            wheels.append([float(r[k]) for k in ['speed_mps','peak_drift_m','peak_tilt_deg','peak_Nm']]+[r['passed']=='True'])
    studies=[]
    for path in [root/'stress-scans.csv',root/'scan-cpu.csv',scan_file]:
        if path is None or (path!=scan_file and not path.exists()):continue
        scans=read(path)
        groups=set()
        for r in scans:
            key=tuple(float(r[k]) for k in ('hz','speed_mps','diameter_mm','skew_deg','drift_deg','noise_mm'))
            counts=[int(r[k]) for k in ('cable_only','neither','both','blank_only')]
            if key in groups or min(counts)<0 or sum(counts)!=int(r['pairs']) or not sum(counts):
                raise ValueError(f'Invalid scan row in {path}')
            groups.add(key)
        if len(groups)!=900:raise ValueError(f'Incomplete scan grid in {path}')
        if studies and groups!=grid:raise ValueError(f'Inconsistent sensor grid in {path}')
        grid=groups
        studies.append(dict(name=path.name,rows=scans))
    payload=dict(runs=data,scheduled=meta['scheduled'],date=meta['start'],site=SITE,wheels=wheels,wheelName=wheel_file.name,studies=studies)
    template=(ROOT/'lab/web/results.html').read_text()
    out=html or folder/'results.html'
    out.write_text(template.replace("/*EVIDENCE*/",json.dumps(payload,separators=(',',':'),allow_nan=False).replace('<',r'\u003c')))
    print('Report',out)
    return grouped

if __name__=='__main__':
    if not __debug__:raise SystemExit('Disable optimization for trace validation')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('--html',type=Path)
    p.add_argument('--scans',type=Path,help="Add a separate merged or Python scan CSV")
    p.add_argument('--wheels',type=Path,help="Select a new wheel study CSV")
    a=p.parse_args()
    if a.wheels and not a.wheels.is_file():p.error("Missing wheel CSV")
    for s in build(a.folder,a.html,a.scans,a.wheels):print(s)
