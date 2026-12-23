import unittest,json,sys
from pathlib import Path
import xml.etree.ElementTree as ET
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import world

class GeometryTest(unittest.TestCase):
    def setUp(self):
        self.bot=ET.parse(world.OUT/"ward.sdf").find(".//model[@name='aric']")
    def test_wheels(self):
        self.assertEqual(len(self.bot.findall("joint")),4)
        drive=self.bot.find("plugin[@name='gz::sim::systems::DiffDrive']")
        for side in ("left","right"):self.assertEqual(len(drive.findall(side+"_joint")),2)
        self.assertEqual(float(drive.findtext("wheel_radius")),.11)
        self.assertEqual(float(drive.findtext("wheel_separation")),.398)
    def test_scans(self):
        sensors=self.bot.findall("link/sensor")
        self.assertEqual({s.findtext("topic") for s in sensors},{"/scan","/scan_low","/scan_down"})
        self.assertGreaterEqual(int(sensors[0].findtext("lidar/scan/horizontal/samples")),3600)
    def test_map(self):
        image=(world.OUT/"ward.pgm").read_bytes().split(b"\n",3)[3]
        self.assertEqual(len(image),640000)
        def pixel(f,x,y):
            return image[round(y/.05)*1600+round((x+1+(f-1)*40)/.05)]
        for f,x,y in world.STOPS.values():self.assertEqual(pixel(f,x,y),254)
        for f in (1,2):
            for x,y in [world.CAR,world.LOBBY,[31,6.58]]:self.assertEqual(pixel(f,x,y),254)
            self.assertEqual(pixel(f,31,3.14),0)
        self.assertEqual(pixel(1,39,8),0)
    def test_scene_source(self):
        self.assertEqual(world.geometry(),json.loads((world.ROOT/"scene.json").read_text())["boxes"])
