"""Linux runtime content check only; not macOS Gatekeeper or launch acceptance."""
import tempfile,sys,subprocess,plistlib,os,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'mac'))
from package_app import build
with tempfile.TemporaryDirectory() as temp:
 p=build(Path(temp)/'CHECK.app');info=plistlib.loads((p/'Contents/Info.plist').read_bytes());exe=p/'Contents/MacOS/ArmyMedic'
 assert info['CFBundleShortVersionString']=='2.0' and info['LSArchitecturePriority']==['arm64'] and os.access(exe,os.X_OK)
 assert not any(x.suffix in ('.sqlite','.db','.onnx') for x in p.rglob('*') if x.is_file())
 subprocess.run(['bash','-n',str(exe)],check=True)
 runtime=p/'Contents/Resources/app'
 code="""from app import DB
import sys,json
db=DB(sys.argv[1]);s=[db.get('PH23')['stats']['documentary_observations'],db.get('PH24')['total'],db.get('PH25')['total'],db.get('PH26')['ai_gate'],db.get('PH22')['stats']['company_observations']]
assert s==[9168,9168,94,'BLOCKED_UNVALIDATED',30],s
print(json.dumps(s))"""
 out=subprocess.check_output([sys.executable,'-c',code,str(Path(temp)/'synthetic.sqlite')],cwd=runtime,text=True)
 print('PASS runtime from unsigned .app resources on Linux',out.strip())
