"""Black-box ROS/Gazebo test against the local lab. Resets its simulated run."""
import argparse
import json
import time
from urllib.request import Request,urlopen

observe=None

def api(command=None,**data):
    url="http://127.0.0.1:8770/api/"
    req=Request(url+("action" if command else "state"),data=json.dumps(dict(command=command,**data)).encode() if command else None,
                headers={"Content-Type":"application/json"})
    with urlopen(req,timeout=4) as f:
        state=json.load(f)
    if observe is not None:observe(command,state)
    return state

def wait(condition,timeout=60,allow_fault=False):
    deadline=time.monotonic()+timeout
    last_key=None
    while time.monotonic()<deadline:
        s=api()
        key=(s["phase"],s["floor"],s["hold"],s["stop"],s["alert"],int(s["elapsed"]/15))
        if last_key!=key:
            print(round(s["elapsed"],1),s["phase"],s["floor"],round(s["x"],2),round(s["y"],2),
                  s["stop"],s["hold"],s["alert"],s["plans"],flush=True)
            last_key=key
        if s["alert"] and not allow_fault:
            raise AssertionError(s["events"][-5:])
        if s["phase"] in ("drive","call","enter","ride","exit"):
            assert s["locked"]
        if condition(s):return s
        time.sleep(.3)
    raise TimeoutError("last events "+str(s["events"][-8:]))

def run(index,check_stop,negative,fixture=False):
    api("reset")
    time.sleep(1)
    wait(lambda s:s["phase"]=="ready")
    api("select",index=index)
    api("auto",on=True)
    wait(lambda s:s["index"]==index and s["auto"])
    if fixture:
        api("fault",key="fixture",on=True)
        wait(lambda s:s["faults"]["fixture"])
    if negative:api("fault",key=negative,on=True)
    api("dispatch")
    if check_stop:
        wait(lambda s:s["total"]>.75)
        api("stop");wait(lambda s:s["stop"]=="estop" and s["speed"]<.015)
        api("rearm");s=wait(lambda s:s["stop"]=="rearmed")
        time.sleep(1);assert abs(api()["total"]-s["total"])<.02
        api("resume")
        wait(lambda s:not s["stop"] and s["speed"]>.1)
        api("fault",key="person",on=True)
        wait(lambda s:s["hold"]=="person" and s["speed"]<.015)
        api("clear")
    if negative:
        s=wait(lambda s:bool(s["alert"]),450,True)
        assert s["locked"] and not s["transfers"] and s["receipt"] is None and s["floor"]==1
        assert {"wrong":"wrong floor","sill":"Outside 10 mm sill limit","offline":"offline"}[negative] in s["alert"]
    else:
        s=wait(lambda s:s["phase"]=="complete",1100)
        assert s["receipt"] and s["locked"] and s["floor"]==1 and s["plans"]>=3
        assert s["transfers"]==(0 if index in (1,4) else 2)
        if index in (1,3):assert len(s["samples"])>1
    if fixture and negative in (None,"wrong"):
        assert any("20 mm lab fixture" in m for _,m in s["events"])
    return {k:v for k,v in s.items() if k not in ("scan","path")}

if __name__=="__main__":
    if not __debug__:raise SystemExit("Assertions required. Disable Python optimization.")
    p=argparse.ArgumentParser()
    p.add_argument("index",type=int,choices=range(6))
    p.add_argument("--stop",action="store_true")
    p.add_argument("--negative",choices=["wrong","sill","offline"])
    p.add_argument("--fixture",action="store_true")
    p.add_argument("--out")
    args=p.parse_args()
    if (args.negative or args.fixture) and args.index in (1,4):
        p.error("Lift cases require a route via the lift")
    if args.fixture and args.negative=="sill":
        p.error("Use individual fixture and unknown sill trials")
    result=run(args.index,args.stop,args.negative,args.fixture)
    if args.out:
        with open(args.out,"w") as f:json.dump(result,f,indent=2)
    print("Passed",result["plans"],"Nav2 paths,",result["transfers"],"floor transfers")
