import unittest, tempfile, pathlib, subprocess, sys, json, hashlib
SCRIPT=pathlib.Path(__file__).with_name('dragon.py')
class GateTests(unittest.TestCase):
 def test_gate(self):
  with tempfile.TemporaryDirectory() as td:
   root=pathlib.Path(td); cmd=[sys.executable,str(SCRIPT)]
   def run(action,*args): return subprocess.run(cmd+[action,'--project',td,*args],capture_output=True,text=True)
   self.assertEqual(run('init').returncode,0)
   cfg=root/'docs/dragon/checks.json'; digest=lambda: hashlib.sha256(cfg.read_bytes()).hexdigest()
   self.assertNotEqual(run('gate','--approve-sha256',digest()).returncode,0)
   cfg.write_text(json.dumps({'checks':[{'id':'pass','argv':[sys.executable,'-c','print(1)']}]}))
   self.assertNotEqual(run('gate','--approve-sha256','wrong').returncode,0)
   self.assertEqual(run('gate','--approve-sha256',digest()).returncode,0)
   cfg.write_text(json.dumps({'checks':[{'id':'fail','argv':[sys.executable,'-c','raise SystemExit(1)']}]}))
   self.assertNotEqual(run('gate','--approve-sha256',digest()).returncode,0)
   cfg.write_text(json.dumps({'checks':[{'id':'../bad','argv':[sys.executable]}]}))
   self.assertNotEqual(run('gate','--approve-sha256',digest()).returncode,0)
if __name__=='__main__': unittest.main()
