"""Drive in Gazebo toward a raised transverse strip. Runs on an idle lab only."""
import json
import sys
import math
import time
from uuid import uuid4
from integration import api
from scan_props import service


def dock():
    api("reset")
    time.sleep(1)
    for _ in range(80):
        s = api()
        if s["phase"] == "ready" and s["locked"] and abs(s["y"]-15) < .02:
            api("select", index=0)
            time.sleep(.35)
            assert api()["index"] == 0
            return
        time.sleep(.15)
    raise RuntimeError("No confirmed start at dock")


def trial(distance,mm,round_cable=False):
    h=mm/1000
    dock()
    name = "tripline_" + uuid4().hex
    shape = f"<geometry><box><size>.9 {h} {h}</size></box></geometry>"
    axis = "0 0 0"
    if round_cable:
        shape = f"<geometry><cylinder><radius>{h/2}</radius><length>.9</length></cylinder></geometry>"
        axis="0 1.570796327 0"
    sdf = (f'<sdf version="1.9"><model name="{name}"><static>true</static>'
           f'<pose>4 {-15+distance} {h/2} {axis}</pose><link name="body">'
           f'<visual name="visible">{shape}</visual><collision name="solid">{shape}</collision>'
           '</link></model></sdf>')
    service("create","EntityFactory","sdf: " + json.dumps(sdf))
    try:
        time.sleep(.6)
        assert api()["profile"] < .015
        first = None
        peak = 0.
        speed = 0.
        start = time.monotonic()
        api("dispatch")
        while time.monotonic() - start < 18:
            s = api()
            angle = s["yaw"]
            advance = 15 - s["y"]
            # Conservative enclosing rectangle for the modeled base, in plan.
            front = .305*abs(math.sin(angle)) + .225*abs(math.cos(angle))
            gap = distance - h/2 - advance - front
            peak = max(peak, s["profile"])
            speed = max(speed, s["speed"])
            if gap < .45:
                break
            if s["alert"] and first is None:
                first = s
            if first and s["sim_time"] - first["sim_time"] > 1.5 and s["speed"] < .01:
                break
            time.sleep(.04)
        return dict(shape="cylinder" if round_cable else "box",strip_center_m=distance, height_mm=mm, peak_profile_mm=round(peak*1000,2),
                    max_speed_mps=round(speed,3), halt_reason=s["alert"],
                    alert_travel_m=round(15-first["y"],3) if first else None,
                    final_travel_m=round(advance,3), final_speed_mps=round(s["speed"],4),
                    estimated_front_gap_m=round(gap,3), locked=s["locked"],
                    passed=bool(first and s["alert"]=="Unsupported floor rise" and s["locked"]
                                and s["speed"]<.01 and s["receipt"] is None and gap>.45 and speed>.1))
    finally:
        try:
            api("stop")
            time.sleep(.4)
        finally:
            service("remove","Entity",f'name: "{name}", type: MODEL')


if __name__ == "__main__":
    try:
        cylinder="--round" in sys.argv
        results = [trial(distance,mm,cylinder) for mm in ((6,8,10) if cylinder else (10,24)) for distance in (2.30, 2.65, 3.00)]
        print(json.dumps(results, indent=2), flush=True)
        assert all(r["passed"] for r in results), "Review the failed approaches"
    finally:
        dock()
