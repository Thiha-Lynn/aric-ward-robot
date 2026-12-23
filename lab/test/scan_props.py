"""Insert and remove props via Gazebo's local world service at the simulated dock."""
import json
import math
import subprocess
import time
from integration import api


def service(op,kind,body):
    proc=subprocess.run(["gz","service","-s","/world/ward/"+op,"--reqtype","gz.msgs."+kind,
                         "--reptype","gz.msgs.Boolean","--timeout","4000","--req",body],
                        capture_output=True,text=True,timeout=8)
    if "true" not in proc.stdout.lower():raise RuntimeError(proc.stdout+proc.stderr)


def forward(samples):
    rays=[d for a,d in samples if abs(math.remainder(a+math.pi/2,2*math.pi))<.015]
    return min(rays,default=12.)


def test():
    api("reset")
    time.sleep(1)
    for _ in range(75):
        s=api()
        if s["phase"]=="ready":break
        time.sleep(.2)
    assert s["phase"]=="ready"
    assert abs(s["x"]-4)<.02 and abs(s["y"]-15)<.02
    result=[]
    # height of center, full box dimensions, forward distance from robot origin
    fixtures=[
        ("rail",.79,".6 .06 .08",2., "roof"),
        ("pole",.8,".02 .02 1.6",4., "roof"),
        ("low_case",.09,".36 .30 .18",2., "low"),
        ("cable",.012,".90 .024 .024",1.61,"down")]
    for name,h,dimensions,distance,sensor in fixtures:
        shape=f"<geometry><box><size>{dimensions}</size></box></geometry>"
        entity="audit_"+name
        sdf=(f'<sdf version="1.9"><model name="{entity}"><static>true</static>'
             f'<pose>4 {-15+distance} {h} 0 0 0</pose><link name="body">'
             f'<visual name="v">{shape}</visual><collision name="c">{shape}</collision>'
             '</link></model></sdf>')
        before=api()
        service("create","EntityFactory","sdf: "+json.dumps(sdf))
        try:
            deadline=time.monotonic()+6
            while time.monotonic()<deadline:
                time.sleep(.18);s=api()
                if sensor=="down":
                    actual=s["profile"];old=before["profile"]
                    ok=actual>.015 and old<.015
                else:
                    key="scan" if sensor=="roof" else "near_fan"
                    actual=forward(s[key]);old=forward(before[key])
                    ok=abs(actual-(distance-(.175 if sensor=="roof" else .305)))<.25 and old-actual>.3
                if ok:break
            result.append(dict(prop=name,sensor=sensor,baseline=old,measured=actual,detected=ok))
        finally:
            service("remove","Entity",f'name: "{entity}", type: MODEL')
            time.sleep(.8)
    print(json.dumps(result,indent=2))
    assert all(r["detected"] for r in result)


if __name__=="__main__":test()
