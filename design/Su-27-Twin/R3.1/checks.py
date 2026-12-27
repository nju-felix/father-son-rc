import unittest
from design import *
class Review(unittest.TestCase):
    def test_r2(self):
        b.validate()
        self.assertAlmostEqual(b.wing.bounds[2]-455,705)
        self.assertAlmostEqual(b.nose.bounds[2],455)
    def test_parts(self):
        self.assertTrue(validate())
        self.assertEqual(len(D),19)
        self.assertLessEqual(max(poly.bounds[2] for poly in layout.values()),900)
    def test_joint(self):
        self.assertIn(('G2','G4'),collisions(-4))
        self.assertEqual(collisions(),[])
        spans=blocks()
        self.assertEqual(spans['G4'][5], spans['BR'][4])
        self.assertEqual(spans['BR'][5], spans['G2'][4])
        for part in ['G2','G4','L','W','BR','UP','PY1','PY2']:
            self.assertEqual(spans[part][1],spans['FW'][0])
        self.assertEqual(spans['G4'][4]-spans['in2'][5],1)
        self.assertGreaterEqual(spans['in3'][4]-spans['G4'][5],1)
    def test_nose(self):
        with self.assertRaises(AssertionError):check_keel(10,560)
        with self.assertRaises(AssertionError):check_bay(32)
        with self.assertRaises(AssertionError):check_bay(125,wrap=49)
        with self.assertRaises(AssertionError):check_bay(251,height=40,second=True)
        self.assertEqual(check_bay()[0],4.75)
        self.assertEqual(check_bay(251,second=True)[0],4.75)
        self.assertTrue(b.nose.covers(box(105,-29,140,29)))
        for x,a in [(140,160),(140,218),(266,286),(266,344)]:
            self.assertTrue(x<=a-5 and a+5<=x+100)
            for i,t in enumerate([120,166,224,248,292,350],1):
                self.assertFalse(box(a-5,0,a+5,1).intersects(translate(D['Q'+str(i)],xoff=t)))
    def test_belts(self):
        from scene import scene
        obj=scene()
        straps=[v for _,n,kind,v,_ in obj if n.startswith('绑带') and kind=='box']
        pads=[v for _,n,kind,v,_ in obj if (n.startswith('Q') or n.startswith('BT') or n.startswith('等重块')) and kind=='box']
        self.assertEqual(len(straps),16)
        self.assertEqual(len(pads),10)
        for a in straps:
            self.assertGreaterEqual(24-max(abs(a[2]),abs(a[3])),4.75)
            for c in pads:
                self.assertFalse(all(min(a[j+1],c[j+1])>max(a[j],c[j]) for j in (0,2,4)))
        with self.assertRaises(AssertionError):check_bay(width=42)
    def test_clearance(self):
        self.assertAlmostEqual(zclear(0,-24),-49.7)
        self.assertAlmostEqual(zclear(0),24.3)
        self.assertAlmostEqual(zclear(20),9.154,delta=.01)
        self.assertLess(zclear(32),0)
        self.assertGreater(cone_gap(),15)
        self.assertLess(cone_gap(1080,-24),6)
        self.assertLess(zclear(20,x=1100),3)
    def test_measured(self):
        for twin in (False,True):
            rows=items(twin)
            self.assertAlmostEqual(sum(g for _,g,_,s in rows if s=='称'),432.5)
            self.assertAlmostEqual(sum(g for _,g,_,s in rows if s=='板'),300.04 if twin else 298.41,delta=.01)
            self.assertAlmostEqual(balance(rows)[0],1204.44 if twin else 1025.72,delta=.01)
            self.assertEqual(sorted(g for _,g,_,s in rows if s=='称'),[13.5,15,34,34,76.2,94,165.8])
    def test_balance(self):
        self.assertAlmostEqual(balance(items())[1],552.69,delta=.02)
        self.assertAlmostEqual(balance(items(False))[1],595.41,delta=.02)
        self.assertEqual(balance([('A',100,100,0),('B',300,500,0)]),(400,400))
        self.assertEqual(min(offcuts()),56)
        self.assertLess(min(offcuts(900)),0)
    def test_prints_if_available(self):
        a=ROOT.parent/'ABC/Su27-ABC-A4.pdf'
        q=ROOT.parents[2].parent/'shared/Su27-ABC-A4-P97.pdf'
        if not a.exists() or not q.exists():self.skipTest('两版 PDF 未同时提供')
        import fitz
        with fitz.open(a) as std,fitz.open(q) as cal:
            for i in range(5,35):
                old=std[i].get_xobjects()
                new=cal[i].get_xobjects()
                self.assertEqual(std.xref_stream(old[1][0]),cal.xref_stream(new[1][0]))
                self.assertEqual(std.xref_get_key(old[0][0],'BBox'),cal.xref_get_key(new[0][0],'BBox'))
if __name__=='__main__':unittest.main(verbosity=2)
