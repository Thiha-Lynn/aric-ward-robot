import csv
import unittest
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT=Path(__file__).resolve().parents[2]

def rows(file):
    with (ROOT/"reports"/file).open() as stream:return list(csv.DictReader(stream))


class Revision(unittest.TestCase):
    def test_threshold(self):
        data=rows("revB-sills.csv")
        self.assertEqual(len(data),135)
        self.assertTrue(all(r["grounded_wheels"]=="4" for r in data))
        self.assertTrue(all(r["cleared"]=="True" for r in data if int(r["sill_mm"])<=10))
        self.assertTrue(all(r["cleared"]=="False" for r in data if int(r["sill_mm"])==20))
    def test_sensing(self):
        data=rows("revB-scan.csv")
        self.assertTrue(any(r["prop"]=="self" and int(r["hits"])==0 for r in data))
        for p in ("thin_pole","raised_rail"):
            self.assertTrue(all(int(r["hits"])==20 for r in data if r["prop"]==p and r["plane"]=="roof"))
    def test_geometry_agrees(self):
        a=ET.parse(ROOT/"physics/revB.xml")
        b=ET.parse(ROOT/"lab/ros/ward.sdf").find(".//model[@name='aric']")
        size=a.find(".//default[@class='drive']/geom").get("size")
        self.assertEqual(float(size.split()[0]),float(b.findtext("plugin/wheel_radius")))
        for i in [0,1]:
            for s,side in [("L","left"),("R","right")]:
                pos=a.find(f".//body[@name='{s}{i}']").get("pos")
                other=b.findtext(f"link[@name='{side}{i}']/pose")
                self.assertEqual(list(map(float,pos.split())),list(map(float,other.split()[:3])))
        self.assertEqual(a.find(".//geom[@name='screen']").get("pos"),"-.28 0 .437")
