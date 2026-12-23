from pathlib import Path
import world
import contract
import parts
parts.generate()
world.generate()
contract.generate()
base=Path(__file__).resolve().parent
root=base.parent
page=(base/"web/index.html").read_text()
for tag,files in {
    "STYLE":["web/lab.css"],"LIBRARY":["vendor/build/three.min.js"],
    "SHARED":["../lift.js","../simulation.js"],"SITE":["scene.json"],
    "SCENE":["web/scene.js"],"APP":["web/app.js"]
}.items():
    page=page.replace("/*"+tag+"*/","\n".join((base/p).read_text() for p in files))
page=page.replace("<head>","<head>\n<!-- Three.js license\n"+(base/"vendor/LICENSE").read_text()+"-->")
(root/"ARIC-3D.html").write_text(page)
