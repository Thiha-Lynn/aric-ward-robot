"""Build an isolated CPU/CUDA scan job. Return result ZIPs only, no host identifiers."""
import argparse
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time
from zipfile import ZipFile,ZIP_DEFLATED
HERE=Path(__file__).resolve().parent
SRC=HERE/'scan.cu'
REFERENCE=(HERE/'reference.csv').read_bytes()
VERSION=hashlib.sha256(SRC.read_bytes()+REFERENCE).hexdigest()
SEED=417

def decode(data,count):
    rows=list(csv.reader(io.StringIO(data.decode('ascii'))))
    ref=list(csv.reader(io.StringIO(REFERENCE.decode('ascii'))))
    if len(rows)!=901 or rows[0]!=ref[0]:raise ValueError("Unexpected scan table")
    for row,base in zip(rows[1:],ref[1:]):
        if len(row)!=12 or row[:7]!=base[:7]:raise ValueError("Sensor grid differs")
        values=list(map(int,row[7:]))
        if min(values)<0 or values[0]!=count*64 or sum(values[1:])!=values[0]:
            raise ValueError("Invalid pair totals")
        row[7:]=values
    return rows

def save(path,first,count,table,engine,seconds):
    meta=dict(version=VERSION,seed=SEED,first=first,count=count,engine=engine,seconds=seconds,
              pairs=count*57600,sha256=hashlib.sha256(table).hexdigest())
    with ZipFile(path,'x',compression=ZIP_DEFLATED) as z:
        z.writestr('result.csv',table)
        z.writestr('job.json',json.dumps(meta,indent=2))
    print("Saved",path,"with",meta['pairs'],"pairs",flush=True)

def build(gpu,first,count,path):
    if not 1<=count<=256 or not 0<=first<=60000:
        raise ValueError("Use first 0..60000 and count 1..256")
    if path.exists():raise FileExistsError(path)
    with tempfile.TemporaryDirectory() as tmp:
        exe=Path(tmp)/'scan'
        cc=['nvcc','-arch=native','--fmad=false'] if gpu else [os.getenv('CXX','c++'),'-x','c++']
        subprocess.run(cc+['-O3','-std=c++17',str(SRC),'-o',str(exe)],check=True)
        def run(start,n):
            return subprocess.check_output([str(exe),str(SEED),str(start),str(n)])
        test=run(0,1)
        if decode(test,1)!=decode(REFERENCE,1):
            raise RuntimeError("Reference totals differ. Check platform and math settings before proceeding.")
        print("All 900 reference rows match",flush=True)
        t=time.perf_counter()
        data=run(first,count)
        elapsed=time.perf_counter()-t
        decode(data,count)
        save(path,first,count,data,'cuda' if gpu else 'cpu',elapsed)

def merge(files,path):
    jobs=[]
    for file in files:
        with ZipFile(file) as z:
            if z.getinfo('job.json').file_size>2048 or z.getinfo('result.csv').file_size>250000:
                raise ValueError("Unexpected file size")
            meta=json.loads(z.read("job.json"))
            table=z.read("result.csv")
        if meta["version"]!=VERSION or meta["seed"]!=SEED or meta["sha256"]!=hashlib.sha256(table).hexdigest():
            raise ValueError("Incompatible or damaged result")
        first,n=meta['first'],meta['count']
        if type(first)!=int or type(n)!=int or not 0<=first<=60000 or not 1<=n<=256:
            raise ValueError("Bad job range")
        jobs.append((first,n,decode(table,n)))
    jobs.sort(key=lambda x:x[0])
    combined=jobs[0][2]
    end=jobs[0][0]+jobs[0][1]
    for first,n,rows in jobs[1:]:
        if first!=end:raise ValueError("Gap or overlap between jobs")
        for a,b in zip(combined[1:],rows[1:]):
            a[7:]=[x+y for x,y in zip(a[7:],b[7:])]
        end+=n
    with path.open("x",newline="") as f:csv.writer(f).writerows(combined)
    print("Combined",sum(row[7] for row in combined[1:]),"paired tests in",path)

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    for mode in ("gpu","cpu"):
        s=sub.add_parser(mode)
        s.add_argument("--first",type=int,default=17 if mode=="gpu" else 0)
        s.add_argument("--count",type=int,default=128 if mode=="gpu" else 1)
        s.add_argument("--out",type=Path)
    m=sub.add_parser("merge")
    m.add_argument("files",type=Path,nargs="+")
    m.add_argument("--out",type=Path,default=Path("combined.csv"))
    args=p.parse_args()
    if args.action=="merge":merge(args.files,args.out)
    else:build(args.action=="gpu",args.first,args.count,args.out or Path(f"scan-{args.first}-{args.count}.zip"))
