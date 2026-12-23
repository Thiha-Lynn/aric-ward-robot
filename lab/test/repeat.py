"""Repeat planner/controller activation and explicit stop/reset/resume on an idle lab."""
import json
import sys
import time
from integration import api


def wait(predicate,timeout=16):
    deadline=time.monotonic()+timeout
    while time.monotonic()<deadline:
        s=api()
        assert not s["alert"],s["events"][-5:]
        if predicate(s):return s
        time.sleep(.06)
    raise TimeoutError(s["events"][-5:])


def repeat():
    rows=[]
    for batch in range(3):
        api("reset")
        time.sleep(1)
        wait(lambda s:s["phase"]=="ready")
        api("select",index=0)
        wait(lambda s:s["index"]==0)
        api("dispatch")
        for n in range(10):
            r=wait(lambda s:s["plans"]>n and s["speed"]>.15)
            assert r["locked"] and r["phase"]=="drive"
            api("stop")
            stopped=wait(lambda s:s["stop"]=="estop" and s["speed"]<.01)
            api("rearm")
            armed=wait(lambda s:s["stop"]=="rearmed")
            time.sleep(.22)
            still=api()
            assert still["stop"]=="rearmed" and still["speed"]<.01
            assert abs(still["total"]-armed["total"])<.02 and still["locked"]
            rows.append(dict(batch=batch+1,goal=r["plans"],speed=r["speed"],
                             stop_speed=stopped["speed"],rearmed_drift_m=abs(still["total"]-armed["total"])))
            if n<9:api("resume")
        print("Batch passed",batch+1,file=sys.stderr,flush=True)
    api("reset")
    time.sleep(1)
    wait(lambda s:s["phase"]=="ready")
    return rows


if __name__=="__main__":
    try:
        print(json.dumps(repeat(),indent=2))
    except Exception:
        api("stop")
        raise
