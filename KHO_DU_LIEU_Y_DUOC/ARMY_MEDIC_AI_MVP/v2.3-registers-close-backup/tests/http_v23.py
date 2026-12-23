import unittest,sys,tempfile,subprocess,os
from datetime import datetime,timezone,timedelta
from pathlib import Path
from test_http_v15 import SecureHTTP,PW,ROOT
class V23HTTP(SecureHTTP):
 def test_register_permissions(self):
  self.bad(401,'PH30');self.bad(403,'PH31',None,self.medic)
  self.assertFalse(any(x['kind']=='VISITS' for x in self.req('PH30',None,self.pharm)['types']))
  day=datetime.now(timezone(timedelta(hours=7))).date().isoformat()
  d={'kind':'VISITS','start':day,'end':day,'meta':dict(parent='DEMO',agency='DEMO',place='Hạ Long',number='…/…',sign_role='DEMO',recipient='DEMO'),'op_key':'test-http-v2301','supersedes':None,'note':'DEMO'}
  i=self.req('book_create_v23',d,self.medic)['id']
  self.bad(403,'book_read_v23',{'id':i},self.pharm);self.bad(403,'book_review_v23',{'id':i,'note':'DEMO'},self.medic)
  self.req('book_review_v23',{'id':i,'note':'DEMO'},self.rev)
  self.assertTrue(self.req('book_export_v23',{'id':i,'format':'docx'},self.medic)['base64'])
  self.bad(403,'book_export_v23',{'id':i,'format':'docx'},self.medic,'https://evil.invalid')
  self.assertFalse(self.req('period_check_v23',{'start':day,'end':day},self.admin)['ready'])
  self.bad(403,'backup_create_v23',{},self.admin)
class V23DesktopHTTP(SecureHTTP):
 @classmethod
 def setUpClass(cls):
  cls.tmp=tempfile.TemporaryDirectory();p=Path(cls.tmp.name)
  script="""import sys
from pathlib import Path
sys.path.insert(0,sys.argv[1])
from app import DB,serve
import backup_v23 as K
p=Path(sys.argv[2]);db=DB(str(p/'demo.sqlite'))
def controls(action,data=None):return K.process(db,p,action,data or {},'admin')
serve(db,0,False,desktop_controls=controls)
"""
  cls.proc=subprocess.Popen([sys.executable,'-I','-c',script,str(ROOT),str(p)],stdout=subprocess.PIPE,text=True)
  cls.base=cls.proc.stdout.readline().strip().split(' ',2)[-1];setup=cls.proc.stdout.readline().strip().split(': ',1)[1]
  cls.req('setup',dict(setup=setup,code='DEMO-ADMIN',password=PW));cls.admin=cls.req('login',dict(code='DEMO-ADMIN',password=PW))['token']
  cls.req('user_create',dict(code='DEMO-MEDIC',role='medic',password=PW),cls.admin);cls.medic=cls.req('login',dict(code='DEMO-MEDIC',password=PW))['token']
 def test_backup_desktop(self):
  self.bad(403,'backup_create_v23',{},self.medic);self.bad(403,'PH32',None,self.medic)
  self.assertTrue(self.req('PH32',None,self.admin)['desktop_controls'])
  m=self.req('backup_create_v23',{},self.admin);self.assertTrue(self.req('backup_verify_v23',{'id':m['id']},self.admin)['verified'])
  self.assertFalse(self.req('backup_restore_copy_v23',{'id':m['id']},self.admin)['live_replaced']);self.bad(400,'backup_verify_v23',{'id':'../demo.sqlite'},self.admin)
if __name__=='__main__':
 suite=unittest.TestSuite([V23HTTP('test_register_permissions'),V23DesktopHTTP('test_backup_desktop')]);r=unittest.TextTestRunner(verbosity=2).run(suite);raise SystemExit(not r.wasSuccessful())
