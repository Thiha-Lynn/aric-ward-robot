from pathlib import Path
import csv,json
here=Path(__file__).resolve().parent
lab=here.parent
root=lab.parent
def traces():
    trips=[]
    for path in sorted((root/'reports/measured').glob('0*.csv'),reverse=True):
        rec=json.loads(path.with_suffix('.json').read_text())
        rows=[]
        with path.open() as f:
            for r in csv.DictReader(f):
                if r['request']!='state' or r['phase'] in ['reset','ready','boot']:continue
                rows.append([round(float(r[k]),5) for k in 'elapsed floor x y yaw speed total'.split()]+[r['phase'],r['locked']=='True',r['loaded']=='True'])
        assert rows[-1][7]=='complete' and all(b[0]>=a[0] for a,b in zip(rows,rows[1:]))
        trips.append(dict(events=rec['events'],rows=rows,index=rec['index']))
    return trips
if __name__=='__main__':
    page=(here/'index.html').read_text()
    for key,data in [('LICENSE',(lab/'vendor/LICENSE').read_text()),('LIB',(lab/'vendor/build/three.min.js').read_text()),('SITE',(lab/'scene.json').read_text()),('TRIPS',json.dumps(traces(),ensure_ascii=False,separators=(',',':'))),('CODE','\n'.join((here/f'{x}.js').read_text() for x in ['model','world','tour','connections','app','harness']))]:
        page=page.replace('/*'+key+'*/',data)
    (root/'ARIC-Studio.html').write_text(page)
