import sys,unittest,pathlib
root=pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'tools'))
from next import manifest,ready,done
class ManifestTests(unittest.TestCase):
 def test_counts(self):
  r=manifest();self.assertEqual(len(r),444);self.assertEqual(sum(x['kind']=='investigation' for x in r),350)
 def test_first_wave(self):
  self.assertEqual(len(list(ready('investigation'))),350);self.assertEqual(len(list(ready('reconciliation'))),0)
 def test_unstarted(self):self.assertTrue(all(not done(x['id']) for x in manifest()))
if __name__=='__main__':unittest.main()
