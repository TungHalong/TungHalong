"""Offline snapshot maintenance for the TIẾN ĐỘ single-user database."""
import argparse
import json
import sqlite3
from contextlib import closing
from pathlib import Path


def snapshot(db):
    uri = Path(db).resolve().as_uri() + '?mode=ro'
    with closing(sqlite3.connect(uri, uri=True)) as con:
        con.execute('PRAGMA trusted_schema=OFF')
        if con.execute('PRAGMA quick_check').fetchone() != ('ok',):
            raise ValueError('SQLite integrity check failed')
        revision, payload = con.execute('SELECT revision,payload FROM state WHERE id=1').fetchone()
        if payload is not None:
            state = json.loads(payload)
            if state.get('schema') != 1 or any(not isinstance(state.get(key), list) for key in ('tasks','events','snapshots','closed')):
                raise ValueError('Unknown state format')
        return revision, payload


def backup(db, destination):
    revision, payload = snapshot(db)
    path = Path(destination)
    path.touch(exist_ok=False)
    try:
        with closing(sqlite3.connect(path)) as out, out:
            out.execute('CREATE TABLE state(id INTEGER PRIMARY KEY CHECK(id=1), revision INTEGER NOT NULL, payload TEXT)')
            out.execute('INSERT INTO state VALUES (1,?,?)',(revision,payload))
        if snapshot(path) != (revision,payload):
            raise ValueError('Backup verification failed')
    except BaseException:
        path.unlink()
        raise


def restore(db, source, previous):
    _, payload = snapshot(source)
    backup(db, previous)
    revision, _ = snapshot(previous)
    with closing(sqlite3.connect(db)) as con, con:
        result = con.execute('UPDATE state SET payload=?, revision=revision+1 WHERE id=1 AND revision=?',(payload,revision))
        if result.rowcount != 1:
            raise ValueError('Database changed during restore')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest='action',required=True)
    for action in ('backup','restore'):
        task = sub.add_parser(action)
        task.add_argument('database',type=Path)
        task.add_argument('copy',type=Path)
        if action == 'restore':
            task.add_argument('previous',type=Path)
    args = parser.parse_args()
    if args.action == 'backup':
        backup(args.database,args.copy)
    else:
        restore(args.database,args.copy,args.previous)
