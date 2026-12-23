import unittest,tempfile,struct,zlib
from pathlib import Path
import render,json
class RenderTests(unittest.TestCase):
    def test_timeline(self):
        shots=json.loads((render.D/'plan.json').read_text(encoding='utf8'))['shots']
        self.assertEqual([row[0] for row in shots],list(range(0,480,15)))
        self.assertEqual((render.D/'One-Round.srt').read_text(encoding='utf8').count('-->'),32)
        self.assertEqual((render.D/'chapters.txt').read_text(encoding='utf8').count('[CHAPTER]'),32)
    def test_output_identity(self):
        self.assertNotEqual(render.key(1920,48),render.key(1920,24))
        self.assertNotEqual(render.key(1920,48),render.key(3840,48))
    def test_resume(self):
        def chunk(k,b):return struct.pack('>I',len(b))+k+b+struct.pack('>I',zlib.crc32(k+b))
        png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',16,9,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(bytes(49*9)))+chunk(b'IEND',b'')
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp);p=folder/'00001.png';p.write_bytes(png)
            render.checked(folder,[1],16)
            self.assertFalse(render.check_png(p,32))
            for broken in [png[:-3],png[:41]+bytes([png[41]^1])+png[42:]]:
                p.write_bytes(broken)
                with self.assertRaises(SystemExit):render.checked(folder,[1],16)
                render.prepare(folder,[1],16)
                self.assertFalse(p.exists())
            with self.assertRaises(SystemExit):render.checked(folder,[2],16)
if __name__=='__main__':unittest.main()
