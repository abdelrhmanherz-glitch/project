class AlertRepository:
    def __init__(self, db):
        self.db = db

    def create_table(self):
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id INTEGER PRIMARY KEY, kind TEXT NOT NULL, message TEXT NOT NULL,
                created_at TEXT NOT NULL, is_read INTEGER NOT NULL DEFAULT 0,
                event_key TEXT UNIQUE
            )
        """)

    def add(self, kind, message, created_at, event_key):
        self.db.execute("""
            INSERT INTO alerts(kind, message, created_at, event_key) VALUES (?, ?, ?, ?)
            ON CONFLICT(event_key) DO NOTHING
        """, (kind, message, created_at, event_key))

    def list(self):
        return self.db.execute("SELECT * FROM alerts ORDER BY id DESC").fetchall()

    def mark_read(self, alert_id):
        return self.db.execute("UPDATE alerts SET is_read = 1 WHERE id = ?", (alert_id,)).rowcount
