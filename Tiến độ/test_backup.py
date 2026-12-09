from contextlib import closing
import json
import sqlite3
import tempfile
import unittest
from pathlib import Path
from backup import backup, restore, snapshot

class Recovery(unittest.TestCase):
    def test_roundtrip(self):
        with tempfile.TemporaryDirectory() as folder:
            db, copy, old = (Path(folder)/n for n in ['live','copy','previous'])
            with closing(sqlite3.connect(db)) as con, con:
                con.execute('CREATE TABLE state(id INTEGER PRIMARY KEY,revision INTEGER,payload TEXT)')
                data = json.dumps(dict(schema=1,tasks=[],events=[],closed=[],snapshots=[]))
                con.execute('INSERT INTO state VALUES (1,1,?)',(data,))
            backup(db,copy)
            with closing(sqlite3.connect(db)) as con, con:
                con.execute('UPDATE state SET revision=2,payload=NULL')
            restore(db,copy,old)
            self.assertEqual(snapshot(db),(3,data))
            self.assertEqual(snapshot(old),(2,None))
            with self.assertRaises(FileExistsError):
                backup(db,copy)
