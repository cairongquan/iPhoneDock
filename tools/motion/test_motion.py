from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'perf'))
from layers import geometry,summary,damage
from measure import analyze


class Motion(unittest.TestCase):
    def test_budget(self):
        self.assertEqual(summary([16]*19+[18])['over_budget'],1)
        self.assertEqual(summary([16]*19+[18])['p95_ms'],16)

    def test_exposed_area(self):
        self.assertEqual(damage(None,geometry(0)),(0,0,1536,2048))
        a=(8,20,10,6,1)
        b=(10,9,60,3,.5)
        self.assertEqual(damage(a,b),(8,9,62,17))
        self.assertEqual(damage(b,a),damage(a,b))

    def test_motion(self):
        self.assertLess(geometry(0)[0],geometry(59)[0])
        self.assertLess(geometry(90)[2],geometry(60)[2])
        self.assertLess(geometry(90)[4],geometry(60)[4])
        self.assertEqual(geometry(120),geometry(0))
        for i in range(120):
            x,y,w,h,a=geometry(i)
            self.assertTrue(75<x<x+w<1461 and 780<y<y+h<1240 and 0<a<1)

    def test_feedback(self):
        s='40000000\n'*11+'16666666\n'*119+'26000000\npresented=132 discarded=0 hardware=0'
        result=analyze(s)
        self.assertEqual((result['intervals'],result['above_25ms'],result['hw_completion']),(120,1,0))
        for bad in ('',s[9:],s.replace('132','130'),s.replace('26000000','0')):
            with self.assertRaises(ValueError):
                analyze(bad)


if __name__=='__main__':
    unittest.main()
