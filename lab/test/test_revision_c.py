import csv
import json
import math
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"lab"))
from floor_scan import HEIGHT, PITCH, MIN_RISE, profile
from parts import plans,costs


class RevisionC(unittest.TestCase):
    def test_tread_and_control(self):
        with (ROOT/"reports/revC-traction.csv").open() as f:
            rows=list(csv.DictReader(f))
        tread=[r for r in rows if r["blocks"]=="24"]
        self.assertEqual(len(tread),531)
        self.assertEqual(sum(r["height_mm"]=="20" for r in tread),207)
        self.assertTrue(all(r["passed"]=="True" and float(r["peak_Nm"])<=12 for r in tread))
        self.assertEqual(sum(r["blocks"]=="0" and r["passed"]=="False" for r in rows),27)
    def test_spatial_support(self):
        a=[(i-90)*1.16/180 for i in range(181)]
        rays=[(HEIGHT-.004)/math.cos(t)/math.sin(PITCH) for t in a]
        scan=SimpleNamespace(angle_min=-.58,angle_increment=1.16/180,ranges=rays)
        self.assertLess(profile(scan,None),MIN_RISE)
        rays[90]=1.
        self.assertLess(profile(scan,None),MIN_RISE)
        rays[89]=rays[91]=1.
        self.assertGreater(profile(scan,None),MIN_RISE)
        self.assertLess(profile(scan,scan),MIN_RISE)
        rays[90]=math.inf
        self.assertLess(profile(scan,None),MIN_RISE)
    def test_cost_bounds(self):
        for p in plans[:3]:
            self.assertLessEqual(sum(costs(p)),p[1])
            self.assertTrue(p[3])
        self.assertGreater(sum(costs(plans[3])),30000)
    def test_physical_scene(self):
        runs=json.loads((ROOT/"reports/revC-gazebo.json").read_text())
        self.assertEqual(sorted(s["height_mm"] for s in runs),[10]*3+[24]*3)
        self.assertTrue(all(s["locked"] and s["passed"] for s in runs))
        cylinders=json.loads((ROOT/"reports/revC-round.json").read_text())
        self.assertEqual(sorted(s["height_mm"] for s in cylinders),[6]*3+[8]*3+[10]*3)
        self.assertTrue(all(s["passed"] and s["shape"]=="cylinder" for s in cylinders))
    def test_mission_sequence(self):
        from suite import check_delivery
        last=0
        for i in (4,2,3):
            data=json.loads((ROOT/f"reports/revC-route-{i}.json").read_text())
            check_delivery(i,data)
            self.assertGreater(data["sim_time"]-data["elapsed"],last)
            last=data["sim_time"]
        trials=json.loads((ROOT/"reports/revC-repeat.json").read_text())
        self.assertEqual(len(trials),30)
        self.assertTrue(all(t["stop_speed"]<.01 and t["rearmed_drift_m"]<.02 for t in trials))
    def test_no_rolling_origin(self):
        s=(ROOT/"lab/ros/nav.yaml").read_text().split("local_costmap:")[-1]
        self.assertIn("rolling_window: false",s)
        self.assertIn("observation_sources:",s)
        self.assertIn("global_frame: map",s)
