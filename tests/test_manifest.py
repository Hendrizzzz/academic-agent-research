import unittest,sys,pathlib,collections
ROOT=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'tools'))
from next import manifest,ready,done,balanced
class ResearchTests(unittest.TestCase):
 def test_counts(self):
  a=manifest()
  self.assertEqual(len(a),316)
  self.assertEqual(sum(r['kind']=='investigation' for r in a),250)
  self.assertEqual(sum(r['kind']=='synthesis' for r in a),50)
  self.assertEqual(sum(r['kind']=='cross_audit' for r in a),16)
  self.assertEqual(len(manifest(archive=True)),444)
 def test_gates(self):
  self.assertEqual(len(list(ready('investigation'))),250)
  self.assertEqual(len(list(ready('synthesis'))),0)
  self.assertEqual(len(list(ready('cross_audit'))),0)
 def test_balanced_frontier(self):
  first=balanced(list(ready('investigation')))[:16]
  self.assertGreaterEqual(len({r['track'] for r in first}),6)
 def test_unstarted(self):
  self.assertTrue(all(not done(r['id']) for r in manifest()))
if __name__=='__main__':unittest.main()
