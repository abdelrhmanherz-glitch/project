class MeasurementRepository:
    def __init__(self, db):
        self.db = db

    def create_table(self):
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS measurements (
                id INTEGER PRIMARY KEY, device_id INTEGER NOT NULL REFERENCES devices(id),
                metric TEXT NOT NULL, value REAL NOT NULL, recorded_at TEXT NOT NULL
            )
        """)
        self.db.execute("""
            CREATE INDEX IF NOT EXISTS idx_measurement_day
            ON measurements(metric, recorded_at)
        """)

    def add(self, device_id, metric, value, recorded_at):
        return self.db.execute(
            "INSERT INTO measurements(device_id, metric, value, recorded_at) VALUES (?, ?, ?, ?)",
            (device_id, metric, value, recorded_at),
        ).lastrowid

    def list(self, metric=None):
        return self.db.execute("""
            SELECT m.*, d.name AS device_name FROM measurements m
            JOIN devices d ON d.id = m.device_id
            WHERE (? IS NULL OR m.metric = ?)
            ORDER BY m.recorded_at DESC, m.id DESC
        """, (metric, metric)).fetchall()

    def values(self, metric, day):
        rows = self.db.execute("""
            SELECT value FROM measurements WHERE metric = ? AND recorded_at LIKE ?
            ORDER BY recorded_at, id
        """, (metric, f"{day}%"))
        return [row["value"] for row in rows]

    def between(self, start, end):
        return self.db.execute("""
            SELECT m.*, d.name AS device_name FROM measurements m
            JOIN devices d ON d.id = m.device_id
            WHERE m.recorded_at >= ? AND m.recorded_at <= ?
            ORDER BY m.recorded_at, m.id
        """, (start, f"{end}T23:59:59")).fetchall()
