"""Run inside the ROS container. No DDS node, real motion or live lift connection.

Exercise the same Mission logic used by the UI with a deterministic clock and the
local Lift state machine. Replace only navigation, pose transfer and I/O.
"""
import math
from pathlib import Path
import queue
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mission
from elevator import Lift
from geometry_msgs.msg import Twist


class Bench(mission.Mission):
    def __init__(self, index=0):
        self.t = 100.
        self.index = index
        self.auto = False
        self.active = self.transaction = None
        self.epoch = 0
        self.q = queue.Queue()
        self.output = []
        self.pub = SimpleNamespace(publish=self.output.append)
        self.raw = Twist()
        self.raw_at = 0.
        self.x, self.y, self.yaw = 4., 15., math.pi / 2
        self.profile_max = self.speed = 0.
        self.scan = []
        self.low_scan = self.down_scan = self.low_min = self.range_min = None
        self.reset_fields()
        self.phase = "ready"
        self.refresh()

    def refresh(self):
        self.pos_at = self.scan_at = self.down_at = self.low_at = self.t

    def now(self):
        return self.t

    def event(self, msg):
        self.events.append([self.elapsed, msg])

    def navigate(self, goal):
        self.goal = goal
        if not self.inhibited:
            self.goal_time = self.t
            self.nplans += 1
            self.drive_gate = True

    def reach_goal(self):
        assert self.drive_gate and self.locked and not self.inhibited
        self.x, self.y, self.yaw = self.goal
        self.drive_gate = False
        self.arrived()

    def transfer(self, x, y, yaw, after):
        assert after == "exit" and self.phase == "ride" and self.locked
        self.x, self.y, self.yaw = x, y, yaw
        self.transfers += 1

    def tick(self, dt=.25):
        self.t += dt
        self.refresh()
        self.loop()

    def command(self, name, **params):
        self.q.put((name, params))
        self.tick()


class MissionTest(unittest.TestCase):
    def setUp(self):
        self.b = Bench()
        clock = lambda: self.b.t
        self.lift = Lift(clock)
        for p in (patch.object(mission, "time", SimpleNamespace(monotonic=clock)),
                  patch.object(mission, "post", self.lift.handle)):
            p.start()
            self.addCleanup(p.stop)

    def lobby(self):
        b = self.b
        b.command("dispatch")
        b.reach_goal()
        b.command("load")
        b.reach_goal()
        self.assertEqual(b.phase, "call")
        self.assertTrue(b.loaded and b.locked)
        return b

    def blocked(self):
        b = self.b
        self.assertEqual((b.output[-1].linear.x, b.output[-1].angular.z), (0., 0.))
        self.assertIsNone(b.receipt)
        self.assertTrue(b.locked)

    def test_routes_with_manual_handoff(self):
        for i, job in enumerate(mission.SITE["jobs"]):
            with self.subTest(job=job):
                self.b = b = Bench(i)
                b.command("dispatch")
                for _ in range(40):
                    self.assertFalse(b.alert)
                    if b.phase in mission.DRIVING:
                        b.reach_goal()
                    elif b.phase in ("call", "ride"):
                        b.tick(6)
                    elif b.phase == "load":
                        self.assertFalse(b.locked)
                        self.assertEqual(b.floor, mission.SITE["stops"][job[0]][0])
                        b.command("load")
                    elif b.phase == "receive":
                        self.assertEqual(b.floor, mission.SITE["stops"][job[1]][0])
                        b.command("receive", pin="0000")
                        self.blocked()
                        b.command("receive", pin="0423")
                    elif b.phase == "close":
                        self.assertFalse(b.locked or b.loaded)
                        b.command("close")
                    elif b.phase == "complete":
                        break
                    else:
                        self.fail(b.phase)
                self.assertEqual(b.phase, "complete")
                self.assertIsNotNone(b.receipt)
                self.assertEqual(b.transfers, 0 if i in (1, 4) else 2)
                self.assertTrue(b.locked and b.floor == 1)
                self.assertIsNone(self.lift.session)

    def test_fixture_and_unknown_sill(self):
        self.b.command("fault",key="fixture",on=True)
        b=self.lobby()
        b.tick(4)
        self.assertEqual(b.phase,"enter")
        self.assertEqual(b.latest["sill_mm"],20)
        b.command("fault",key="sill",on=True)
        self.assertTrue(b.alert)
        self.blocked()

    def test_door_and_occupancy_hold_at_lobby(self):
        b = self.lobby()
        b.command("fault", key="door", on=True)
        b.tick(4)
        self.assertEqual(b.hold, "Door blocked")
        self.blocked()
        b.command("fault", key="busy", on=True)
        b.command("fault", key="door", on=False)
        self.assertEqual(b.hold, "Occupied")
        self.blocked()
        b.command("clear")
        self.assertEqual(b.phase, "enter")

    def test_interrupted_threshold(self):
        b = self.lobby()
        b.tick(4)
        self.assertEqual(b.phase, "enter")
        b.command("fault", key="door", on=True)
        self.assertEqual(b.alert, "Threshold clearance lost")
        b.command("clear")
        self.assertTrue(b.alert)
        self.blocked()

    def test_faults_during_ride(self):
        for fault in ("offline", "wrong", "other_car", "stale", "fire", "sill", "person"):
            with self.subTest(fault=fault):
                self.b = Bench()
                self.lift = Lift(self.b.now)
                with patch.object(mission, "post", self.lift.handle):
                    b = self.lobby()
                    b.tick(4)
                    b.reach_goal()
                    b.command("fault", key=fault, on=True)
                    b.tick(6)
                    self.assertTrue(b.alert)
                    self.assertEqual(b.transfers, 0)
                    self.blocked()

    def test_reservation_timeout(self):
        b = self.lobby()
        b.command("fault", key="busy", on=True)
        b.tick(181)
        self.assertEqual(b.alert, "Lift deadline exceeded")
        self.blocked()

    def test_wrong_pin_lockout(self):
        b = self.b
        b.index = 4
        b.command("dispatch")
        b.reach_goal()
        b.command("load")
        b.reach_goal()
        for pin in ("1234", "042", "4321", "0423"):
            b.command("receive", pin=pin)
            self.blocked()
        self.assertEqual(b.alert, "locked_out")
        self.assertTrue(b.loaded)

    def test_quarantine_latches(self):
        b = self.b
        b.index = 1
        b.command("dispatch")
        b.reach_goal()
        b.command("load")
        b.command("fault", key="hot", on=True)
        b.command("clear")
        self.assertEqual(b.alert, "quarantine")
        self.assertEqual(b.samples[-1][1], 10.)
        self.blocked()

    def test_sensor_timeout(self):
        for field in ("pos_at", "scan_at", "down_at", "low_at"):
            with self.subTest(field=field):
                self.b = b = Bench()
                b.command("dispatch")
                b.raw.linear.x = .5
                b.raw_at = b.t
                setattr(b, field, b.t - 3)
                b.loop()
                self.assertEqual(b.alert, "Lost Gazebo scan or pose")
                self.blocked()

    def test_velocity_and_floor_gate(self):
        b = self.b
        b.command("dispatch")
        b.raw.linear.x = .8
        b.raw_at = b.t
        b.loop()
        self.assertEqual(b.output[-1].linear.x, .55)
        b.tick(.5)
        self.blocked()
        b.profile_max = .024
        b.raw_at = b.t
        b.tick()
        self.assertEqual(b.alert, "Unsupported floor rise")
        self.blocked()


if __name__ == "__main__":
    unittest.main(verbosity=2)
