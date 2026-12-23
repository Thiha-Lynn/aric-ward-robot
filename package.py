"""Build an offline single-page demo and a shareable source archive."""
import base64
import csv
import json
from pathlib import Path
import re
import subprocess
from zipfile import ZipFile,ZIP_DEFLATED

root=Path(__file__).resolve().parent
bundle=root/"ARIC-Simulator.html"
def read(name):
    return (root/name).read_text(encoding="utf-8")

subprocess.run(["python3","lab/build.py"],cwd=root,check=True)
subprocess.run(["python3","lab/studio/build.py"],cwd=root,check=True)
subprocess.run(["node","lab/studio/catalog.cjs"],cwd=root,check=True)
page=read("index.html")
page=page.replace('<link rel="stylesheet" href="style.css">',"<style>"+read("style.css")+"</style>")
page=page.replace('src="robot.svg"','src="data:image/svg+xml;base64,'+base64.b64encode(read("robot.svg").encode()).decode()+'"')
page=re.sub(r'<script src="([\w.]+)"></script>',lambda m:"<script>\n"+read(m.group(1))+"\n</script>",page)
bundle.write_text(page,encoding="utf-8")
data=json.loads(subprocess.check_output(["node","-e","const {budgets,totals}=require('./budget');console.log(JSON.stringify([budgets,[1,2,3].map(totals)]))"],cwd=root))
with (root/"reports"/"budget.csv").open("w",newline="",encoding="utf-8-sig") as f:
    writer=csv.writer(f)
    writer.writerow(["Component","ARIC THB","Fuller THB","Lab THB","Scope and checks"])
    writer.writerows(data[0])
    for key in ["parts","reserve","total"]:
        writer.writerow([key]+[r[key] for r in data[1]]+[""])
if (root/"reports/measured/manifest.json").exists():
    subprocess.run(["python3","lab/test/results.py","reports/measured","--html","ARIC-Results.html"],cwd=root,check=True)
with ZipFile(root/"ARIC-Lab-Korea.zip","w",compression=ZIP_DEFLATED) as worker:
    for name in ["README.md","scan.cu","team.py","reference.csv"]:
        worker.write(root/"lab/gpu"/name,"ARIC-Lab/"+name)
with ZipFile(root/"ARIC-Prototype.zip","w",compression=ZIP_DEFLATED) as z:
    for pattern in ["cinema/*","cinema/audio/*","ARIC-Assembly.blend","ARIC-Preview.mp4","*.js","*.css","*.html","*.svg","*.md","*.py",".gitignore","docs/*","physics/*","reports/*","reports/measured/*","ARIC-Lab-Korea.zip","tests/*","*.command","lab/**/*"]:
        for p in sorted(root.glob(pattern)):
            if p.is_file() and not p.name.startswith(".DS") and "__pycache__" not in p.parts:
                z.write(p,Path("aric-ward-robot")/p.relative_to(root))
print("Built",bundle.name,"and ARIC-Prototype.zip")
