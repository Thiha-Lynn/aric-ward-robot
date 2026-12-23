"""Compare de-identified measured trials against a matching simulated batch."""
import argparse
import csv
import math
from pathlib import Path
import statistics

METRICS=('receipt','elapsed','total','dock_error_m')

def compare(folder,measured):
    with (folder/'summary.csv').open(newline='') as f: rows=list(csv.DictReader(f))
    with measured.open(encoding='utf-8-sig',newline='') as f: actual=list(csv.DictReader(f))
    if not actual:raise ValueError("No physical observations. Fill the template using a supervised bench trace.")
    results=[]
    for i,row in enumerate(actual,1):
        matches=[s for s in rows if s['status']=='delivered' and s['route']==row['route'] and s['mode']==row['mode']]
        if not matches:raise ValueError(f"No matched simulated run for row {i}")
        fields=[float(row[m]) for m in METRICS]
        if not all(math.isfinite(x) and x>=0 for x in fields) or not 0<fields[0]<fields[1] or fields[2]<=0:
            raise ValueError(f"Invalid measurement in row {i}")
        for m,x in zip(METRICS,fields):
            median=statistics.median(float(s[m]) for s in matches)
            results.append([i,row['route'],row['mode'],len(matches),m,x,median,x-median,abs(x-median)])
    return results

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path);p.add_argument('measured',type=Path)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    results=compare(a.folder,a.measured)
    with a.out.open("x",newline="") as f:
        w=csv.writer(f)
        w.writerow(['row','route','mode','sim_n','metric','physical','sim_median','physical_minus_sim','absolute_error'])
        w.writerows(results)
