import sqlite3, csv
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "civicshield.db"

def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            reference_id TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            area TEXT NOT NULL,
            reporter_contact TEXT,
            created_at TEXT NOT NULL,
            priority_score INTEGER NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'New',
            duplicate_of INTEGER NULL,
            admin_note TEXT DEFAULT ''
        )""")
        con.execute("CREATE INDEX IF NOT EXISTS idx_complaints_status ON complaints(status)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_complaints_category ON complaints(category)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_complaints_area ON complaints(area)")

def create_complaint(title, description, category, area, contact, score):
    now = datetime.now().astimezone().isoformat(timespec="seconds")
    with connect() as con:
        cur = con.execute("""INSERT INTO complaints
            (reference_id,title,description,category,area,reporter_contact,created_at,priority_score)
            VALUES ('PENDING',?,?,?,?,?,?,?)""",
            (title, description, category, area, contact, now, int(score)))
        row_id = cur.lastrowid
        ref = f"CS-{datetime.now():%Y}-{row_id:04d}"
        con.execute("UPDATE complaints SET reference_id=? WHERE id=?", (ref, row_id))
    return ref

def list_complaints(status="All"):
    with connect() as con:
        if status and status != "All":
            rows = con.execute("SELECT * FROM complaints WHERE status=? ORDER BY priority_score DESC, id DESC", (status,)).fetchall()
        else:
            rows = con.execute("SELECT * FROM complaints ORDER BY priority_score DESC, id DESC").fetchall()
        return [dict(r) for r in rows]

def get_by_reference(ref):
    with connect() as con:
        row = con.execute("SELECT * FROM complaints WHERE reference_id=?", (ref,)).fetchone()
        return dict(row) if row else None

def update_status(row_id, status):
    allowed = {"New", "Under Review", "In Progress", "Resolved", "Rejected"}
    if status not in allowed: raise ValueError("Invalid status")
    with connect() as con:
        con.execute("UPDATE complaints SET status=? WHERE id=?", (status, row_id))

def dashboard_counts():
    with connect() as con:
        counts = {"Total": con.execute("SELECT COUNT(*) FROM complaints").fetchone()[0]}
        for row in con.execute("SELECT status, COUNT(*) n FROM complaints GROUP BY status"):
            counts[row["status"]] = row["n"]
        return counts

def export_csv(path):
    rows = list_complaints()
    fields = ["reference_id","title","description","category","area","created_at","priority_score","status"]
    with open(path, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for row in rows: writer.writerow({k: row.get(k, "") for k in fields})
