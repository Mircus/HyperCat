"""Run: python -m unittest discover -s tests -p 'test_hcds_v02.py' -v"""
import unittest
from examples.hcds_v02 import horizontal as h, spans as s, rewrites as r
from examples.hcds_v02 import trees as t, homotopy_pullback as hp, nerve as n

class TestHorizontal(unittest.TestCase):
    def test_interchange_many(self):
        for k in range(4):
            for m in range(4):
                for a in range(3):
                    for b in range(3):
                        self.assertTrue(h.interchange(h.TwoCell(m,b),h.TwoCell(m,b+1),
                                                      h.TwoCell(k,a),h.TwoCell(k,a+1)))
    def test_boundaries(self):
        with self.assertRaises(ValueError):
            h.vertical(h.TwoCell(2,0),h.TwoCell(3,0))
    def test_units_and_horizontal(self):
        a=h.TwoCell(2,5)
        self.assertEqual(h.vertical(a,h.identity(2)),a)
        self.assertEqual(h.horizontal(h.TwoCell(3,7),a),h.TwoCell(6,22))

class TestSpans(unittest.TestCase):
    def test_five_join_witnesses(self):
        x,y,z=s.sample()
        self.assertEqual(len(s.compose(x,y).rows),5)
        self.assertTrue(s.associator_is_bijection(x,y,z))
    def test_repeated_labels_keep_witnesses(self):
        x=s.Span('A','B',(s.Record('x1',0,1),s.Record('x2',0,1)))
        y=s.Span('B','C',(s.Record('y',1,2),))
        self.assertEqual(len(s.compose(x,y).rows),2)
    def test_pentagon(self):
        for labels in [('a','b','c','d'),(1,2,3,4)]:
            l,r=s.pentagon_paths(labels)
            self.assertEqual(l,r)
    def test_type_rejection(self):
        x,y,z=s.sample()
        with self.assertRaises(ValueError):
            s.compose(y,x)

class TestRewriting(unittest.TestCase):
    def test_critical_peak_histories(self):
        rule=(r.Rule('rho','aa','a'),)
        paths=r.normal_traces('aaa',rule)
        self.assertEqual(len(paths),2)
        self.assertEqual({x.target for x in paths},{'a'})
        self.assertNotEqual(paths[0],paths[1])
        r.DeclaredThreeCell('gamma',paths[0],paths[1])
    def test_nonconfluence(self):
        self.assertEqual(r.demo()['nonconfluent_normal_forms'],['a','aa'])
    def test_broken_3cell(self):
        x=r.Trace((r.Step('ab','a','x',0),))
        y=r.Trace((r.Step('ab','b','y',0),))
        with self.assertRaises(ValueError):
            r.DeclaredThreeCell('bad',x,y)

class TestTrees(unittest.TestCase):
    def test_nested_grafting(self):
        self.assertTrue(t.demo()['associative'])
    def test_side_conditions(self):
        with self.assertRaises(ValueError):
            t.substitution_associative(t.Leaf('y'),'x',t.Leaf('y'),'y',t.Leaf('z'))

class TestHomotopyPullback(unittest.TestCase):
    def test_disconnected_components_remember_witnesses(self):
        for order in (1,2,3,5):
            g=hp.CyclicGroup(order)
            self.assertEqual(len(hp.strict_pullback_objects(g)),1)
            self.assertEqual(hp.pi0_iso_comma(g),order)

class TestNerve(unittest.TestCase):
    def test_simplicial_identities(self):
        self.assertTrue(n.simplicial_identities())
    def test_unique_inner_two_horn(self):
        self.assertEqual(n.inner_two_horn_fillers(2,(0,1),(1,2)),((0,1,2),))
    def test_three_simplex_consecutive_edges(self):
        self.assertEqual([x for x in n.simplices(3,3) if x[:2]==(0,1) and x[1:3]==(1,2) and x[2:]==(2,3)], [(0,1,2,3)])

if __name__ == '__main__':
    unittest.main()
