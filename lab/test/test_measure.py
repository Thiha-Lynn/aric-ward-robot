import csv
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'lab/gpu'))
sys.path.insert(0,str(ROOT/'lab/test'))
import team
from compare import compare
from results import group


class Measurement(unittest.TestCase):
    def test_pairs(self):
        with (ROOT/'reports/stress-scans.csv').open() as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),900)
        for r in rows:
            self.assertEqual(sum(int(r[k]) for k in ['cable_only','neither','both','blank_only']),64)
    def test_twin_inputs(self):
        with (ROOT/'reports/stress-wheels.csv').open() as f:
            rows=list(csv.reader(f))[1:]
        self.assertEqual(len(rows),1200)
        for a,b in zip(rows[::2],rows[1::2]):
            self.assertEqual(a[0],b[0])
            self.assertEqual(a[2:11],b[2:11])
            self.assertEqual((a[1],b[1]),("0.15","0.2"))
    def test_merge(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            for i in (0,1,3):
                team.save(d/f"{i}.zip",i,1,team.REFERENCE,'fixture',0)
            out=d/'combined.csv'
            with self.assertRaisesRegex(ValueError,'overlap'):
                team.merge([d/'0.zip',d/'0.zip'],out)
            with self.assertRaisesRegex(ValueError,'Gap'):
                team.merge([d/'0.zip',d/'3.zip'],out)
            team.merge([d/'1.zip',d/'0.zip'],out)
            self.assertEqual(len(team.decode(out.read_bytes(),2)),901)
    def test_compare(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            (d/'summary.csv').write_text("route,mode,status,receipt,elapsed,total,dock_error_m\n4,normal,delivered,30,70,27,0.1\n4,normal,delivered,32,80,26,0.12\n")
            m=d/'measurement.csv'
            m.write_text("route,mode,receipt,elapsed,total,dock_error_m\n4,normal,32,73,27,.08\n")
            rows=compare(d,m)
            self.assertEqual(rows[0][-2],1)
            self.assertEqual(rows[1][-2],-2)
            with self.assertRaises(ValueError):compare(d,ROOT/'reports/physical-template.csv')
    def test_failed_cases(self):
        rec=dict(route=4,mode="normal",status="failed")
        stats=group([rec])[0]
        self.assertEqual(stats['failures'],1)
        self.assertIsNone(stats['elapsed_median'])
