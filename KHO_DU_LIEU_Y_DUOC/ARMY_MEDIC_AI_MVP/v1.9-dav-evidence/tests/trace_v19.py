"""Isolated synthetic graph corner cases; never part of public registry export."""
import sqlite3,unittest
import national_drugs_v19 as n
class Trace(unittest.TestCase):
 def setUp(self):
  self.c=sqlite3.connect(':memory:');self.c.executescript(n.SCHEMA);self.r=n.inputs()[0]
 def tearDown(self):self.c.close()
 def add(self,i,old,new):
  r={**self.r,'document':'DEMO','appendix':'I','stt':i,'registration_id':new,'previous_registration_id':old}
  self.c.execute('INSERT INTO national_dav_v19 VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',(n.ident(r),new,old,'RENEWAL','DOMESTIC','DEMO',2026,0,'demo','demo','demo',n.canonical(r),n.sha(r)))
 def test_cycle(self):
  self.add(1,'DEMO-A','DEMO-B');self.add(2,'DEMO-B','DEMO-C');self.add(3,'DEMO-C','DEMO-A')
  t=n.component(self.c,'DEMO-A');self.assertTrue(t['cycle']);self.assertFalse(t['branch']);self.assertEqual(len(t['explicit_edges']),3)
 def test_branch(self):
  self.add(1,'DEMO-A','DEMO-B');self.add(2,'DEMO-A','DEMO-C')
  t=n.component(self.c,'DEMO-B');self.assertTrue(t['branch']);self.assertFalse(t['cycle']);self.assertEqual(t['aliases'],['DEMO-A','DEMO-B','DEMO-C'])
 def test_collision_and_tamper(self):
  self.add(1,'DEMO-A','DEMO-B');self.add(2,'DEMO-A','DEMO-B')
  self.assertTrue(n.component(self.c,'DEMO-B')['same_number_multiple_rows'])
  self.c.execute("UPDATE national_dav_v19 SET row_sha='TAMPER' WHERE id='DEMO|I|2'")
  with self.assertRaises(ValueError):n.component(self.c,'DEMO-B')
if __name__=='__main__':unittest.main(verbosity=2)
