import sys,tempfile,unittest,plistlib,subprocess,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'mac'))
from package_app import build
class MacPackaging(unittest.TestCase):
 def test_structure(self):
  with tempfile.TemporaryDirectory() as t:
   p=build(Path(t)/'TEST.app');d=plistlib.loads((p/'Contents/Info.plist').read_bytes())
   self.assertEqual(d['CFBundleExecutable'],'ArmyMedic');self.assertEqual(d['LSArchitecturePriority'],['arm64']);self.assertTrue(os.access(p/'Contents/MacOS/ArmyMedic',os.X_OK))
   self.assertTrue((p/'Contents/Resources/app/data/quality_model_v14.json').is_file())
   self.assertFalse(list(p.rglob('*.sqlite')))
   self.assertEqual(subprocess.run(['bash','-n',str(p/'Contents/MacOS/ArmyMedic')]).returncode,0)
   with self.assertRaises(FileExistsError):build(p)
 def test_linux_rejection(self):
  with tempfile.TemporaryDirectory() as t:
   p=build(Path(t)/'TEST.app')
   if sys.platform!='darwin':
    proc=subprocess.run([str(p/'Contents/MacOS/ArmyMedic')],env={**os.environ,'HOME':t},capture_output=True)
    self.assertNotEqual(proc.returncode,0)
if __name__=='__main__':unittest.main()
