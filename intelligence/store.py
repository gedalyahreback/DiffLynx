"""Local persistence foundation; no network access or notification side effects."""
import sqlite3
from pathlib import Path

def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript(Path(__file__).with_name("schema.sql").read_text(encoding="utf-8"))
    return db

def add_company(db, name, website=None, payload_url=None):
    if not name.strip():
        raise ValueError("Company name required")
    with db:
        return db.execute("INSERT INTO companies(name,website,payload_url) VALUES (?,?,?)",
                          (name.strip(),website,payload_url)).lastrowid

def add_target(db, company_id, url, category):
    with db:
        return db.execute("INSERT INTO monitor_targets(company_id,url,category) VALUES (?,?,?)",
                          (company_id,url,category)).lastrowid

def record_signals(db, target_id, old, new, *, complete=False):
    """Convert watcher-compatible hash maps into reviewable signals.
    Missing pages are not deletions unless caller certifies a complete scan.
    Empty baseline does not create change alerts. No crawling or sending.
    """
    if not old:
        return 0
    events = [(u,"added",h) for u,h in new.items() if u not in old]
    events += [(u,"changed",old[u]+":"+h) for u,h in new.items() if u in old and old[u]!=h]
    if complete:
        events += [(u,"removed",h) for u,h in old.items() if u not in new]
    with db:
        before = db.total_changes
        db.executemany("INSERT OR IGNORE INTO signals(target_id,page_url,kind,fingerprint) VALUES (?,?,?,?)",
                       [(target_id,u,k,h) for u,k,h in events])
        return db.total_changes-before
