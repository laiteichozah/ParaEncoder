"""Opt-in, device-local conversion metadata. Never records text or full paths."""
from __future__ import annotations
from contextlib import contextmanager
from datetime import datetime, timezone
import os
from pathlib import Path
import sqlite3

MAX_RECORDS=200

def database_path():
    root=Path(os.environ.get('XDG_DATA_HOME') or Path.home()/'.local'/'share')
    return root/'paraencoder'/'history.sqlite3'

@contextmanager
def connection(*,create=False):
    path=database_path()
    if not path.exists() and not create:
        yield None;return
    if create:
        path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
        if not path.exists():
            fd=os.open(path,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600);os.close(fd)
    if path.is_symlink() or not path.is_file():raise OSError('Unsafe history database path.')
    os.chmod(path,0o600)
    db=sqlite3.connect(path,timeout=3)
    try:
        db.execute("PRAGMA secure_delete=ON")
        db.execute('CREATE TABLE IF NOT EXISTS settings (id INTEGER PRIMARY KEY CHECK(id=1), enabled INTEGER NOT NULL)')
        db.execute('INSERT OR IGNORE INTO settings VALUES(1,0)')
        db.execute('CREATE TABLE IF NOT EXISTS history (id INTEGER PRIMARY KEY, time TEXT, source TEXT, output TEXT, quality TEXT)')
        yield db;db.commit()
    finally:db.close()


def enabled():
    with connection() as db:return bool(db and db.execute('SELECT enabled FROM settings WHERE id=1').fetchone()[0])


def set_enabled(value: bool):
    if not value and not database_path().exists():return
    with connection(create=value) as db:db.execute('UPDATE settings SET enabled=? WHERE id=1',(int(value),))


def records(limit=20):
    with connection() as db:
        if db is None:return []
        return [dict(zip(('time','source','output','quality'),row)) for row in db.execute('SELECT time,source,output,quality FROM history ORDER BY id DESC LIMIT ?',(min(MAX_RECORDS,max(0,int(limit))),))]


def clear():
    with connection() as db:
        if db is not None:db.execute('DELETE FROM history')


def record(source, output, quality):
    with connection() as db:
        if db is None or not db.execute('SELECT enabled FROM settings WHERE id=1').fetchone()[0]:return False
        db.execute('INSERT INTO history(time,source,output,quality) VALUES(?,?,?,?)',(datetime.now(timezone.utc).isoformat(timespec='seconds'),Path(source).name,Path(output).name,str(quality)))
        db.execute('DELETE FROM history WHERE id NOT IN (SELECT id FROM history ORDER BY id DESC LIMIT ?)',(MAX_RECORDS,))
        return True


def record_batch(report):
    if report.get('dry_run'):return
    for item in report.get('files',[]):
        if item.get('status')=='converted':record(item['path'],item['path'],item.get('quality',{}).get('status','not_checked'))
