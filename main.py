#!/usr/bin/env python3
"""Track equipment and its checkout history in a local SQLite database."""
import argparse,csv,sqlite3,sys
from pathlib import Path
from datetime import date

def connect(path):
    db=sqlite3.connect(path); db.row_factory=sqlite3.Row
    db.executescript("""
    CREATE TABLE IF NOT EXISTS assets(id INTEGER PRIMARY KEY,name TEXT NOT NULL,tag TEXT UNIQUE,category TEXT NOT NULL,added TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS loans(id INTEGER PRIMARY KEY,asset_id INTEGER NOT NULL REFERENCES assets(id),borrower TEXT NOT NULL,due TEXT NOT NULL,checked_out TEXT NOT NULL,returned TEXT);
    """); db.execute("PRAGMA foreign_keys=ON"); return db

def add_asset(db,name,tag,category):
    if not name.strip() or not category.strip(): raise ValueError("name and category are required")
    cur=db.execute("INSERT INTO assets(name,tag,category,added) VALUES(?,?,?,?)",(name.strip(),tag.strip() or None,category.strip(),date.today().isoformat()))
    db.commit(); return cur.lastrowid

def checkout(db,asset_id,borrower,due):
    if not borrower.strip(): raise ValueError("borrower is required")
    date.fromisoformat(due)
    asset=db.execute("SELECT id FROM assets WHERE id=?",(asset_id,)).fetchone()
    if not asset: raise ValueError("asset not found")
    if db.execute("SELECT 1 FROM loans WHERE asset_id=? AND returned IS NULL",(asset_id,)).fetchone(): raise ValueError("asset is already checked out")
    cur=db.execute("INSERT INTO loans(asset_id,borrower,due,checked_out) VALUES(?,?,?,?)",(asset_id,borrower.strip(),due,date.today().isoformat()))
    db.commit(); return cur.lastrowid

def return_asset(db,asset_id):
    cur=db.execute("UPDATE loans SET returned=? WHERE asset_id=? AND returned IS NULL",(date.today().isoformat(),asset_id))
    if cur.rowcount==0: raise ValueError("no active loan for this asset")
    db.commit()

def inventory(db):
    return db.execute("""SELECT a.id,a.name,a.tag,a.category,l.borrower,l.due
    FROM assets a LEFT JOIN loans l ON l.asset_id=a.id AND l.returned IS NULL ORDER BY a.id""").fetchall()

def export_csv(db,path):
    rows=inventory(db)
    with Path(path).open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["id","name","tag","category","borrower","due"])
        for r in rows: w.writerow([r[k] for k in ("id","name","tag","category","borrower","due")])

def self_test():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        db=connect(Path(d)/"x.db"); aid=add_asset(db,"Camera","CAM-1","photo")
        checkout(db,aid,"Sam","2026-12-01")
        assert inventory(db)[0]["borrower"]=="Sam"
        try: checkout(db,aid,"Lee","2026-12-02")
        except ValueError: pass
        else: raise AssertionError("double checkout accepted")
        return_asset(db,aid); assert inventory(db)[0]["borrower"] is None
        db.close()
    print("AssetLedger self-test: OK")

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--db",default="assetledger.db"); p.add_argument("--self-test",action="store_true")
    s=p.add_subparsers(dest="cmd")
    a=s.add_parser("add"); a.add_argument("name"); a.add_argument("--tag",default=""); a.add_argument("--category",default="general")
    c=s.add_parser("checkout"); c.add_argument("id",type=int); c.add_argument("borrower"); c.add_argument("--due",required=True)
    r=s.add_parser("return"); r.add_argument("id",type=int)
    s.add_parser("list"); e=s.add_parser("export"); e.add_argument("file",type=Path)
    x=p.parse_args()
    if x.self_test: self_test(); return 0
    if not x.cmd: p.print_help(); return 2
    try:
        db=connect(x.db)
        if x.cmd=="add": print(add_asset(db,x.name,x.tag,x.category))
        elif x.cmd=="checkout": print("loan",checkout(db,x.id,x.borrower,x.due))
        elif x.cmd=="return": return_asset(db,x.id); print("returned")
        elif x.cmd=="list":
            for r in inventory(db): print(f"{r['id']} {r['name']} [{r['tag'] or '-'}] {r['category']} | {r['borrower'] or 'available'}")
        elif x.cmd=="export": export_csv(db,x.file); print(x.file)
        db.close(); return 0
    except (ValueError,OSError,sqlite3.Error) as exc: print(f"error: {exc}",file=sys.stderr); return 1
if __name__=="__main__": raise SystemExit(main())
