"""Build from the project directory on the target Mac or Windows machine."""
import os
import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
cmd = [sys.executable,'-m','PyInstaller','--onedir','--console','--name','ARMY_KPI',
       '--hidden-import','studio.office_templates','--hidden-import','lxml.etree',
       '--hidden-import','pypdf','--exclude-module','cryptography','--exclude-module','PIL']
for pattern in ['*.mjs','index.html','style.css']:
    for asset in root.glob(pattern):
        if not asset.name.startswith('tests'):
            cmd.extend(['--add-data',str(asset)+os.pathsep+'.'])
subprocess.run([*cmd,str(root/'desktop.py')],check=True)
