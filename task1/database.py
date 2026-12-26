"""SQLite repository: validated fields, parameterized SQL, committed rows."""
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
import sqlite3

CREATE = """
CREATE TABLE IF NOT EXISTS complaints (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    complaint TEXT NOT NULL,
    category TEXT NOT NULL CHECK(category IN ('Electrical','Mechanical','Sensor','Unknown')),
    priority TEXT NOT NULL CHECK(priority IN ('Low','Medium','High')),
    reason TEXT NOT NULL,
    created_at TEXT NOT NULL
)"""


class ComplaintRepository:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.path)) as connection, connection:
            connection.execute(CREATE)

    def insert(self, complaint, classification):
        created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with closing(sqlite3.connect(self.path)) as connection, connection:
            cursor = connection.execute(
                "INSERT INTO complaints (complaint, category, priority, reason, created_at) VALUES (?, ?, ?, ?, ?)",
                (complaint, classification["category"], classification["priority"],
                 classification["reason"], created_at),
            )
            row_id = cursor.lastrowid
        return {"id": row_id, "complaint": complaint, **classification, "created_at": created_at}

    def list_all(self):
        with closing(sqlite3.connect(self.path)) as connection:
            connection.row_factory = sqlite3.Row
            return [dict(row) for row in connection.execute("SELECT * FROM complaints ORDER BY id")]
