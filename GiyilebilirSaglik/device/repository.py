class DeviceRepository:
    def __init__(self, db):
        self.db = db

    def create_table(self):
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS devices (
                id INTEGER PRIMARY KEY, kind TEXT NOT NULL,
                name TEXT NOT NULL, serial TEXT UNIQUE NOT NULL,
                active INTEGER NOT NULL DEFAULT 1
            )
        """)

    def add(self, kind, device):
        return self.db.execute(
            "INSERT INTO devices(kind, name, serial) VALUES (?, ?, ?)",
            (kind, device.name, device.serial),
        ).lastrowid

    def get(self, device_id):
        return self.db.execute("SELECT * FROM devices WHERE id = ?", (device_id,)).fetchone()

    def list(self):
        return self.db.execute("SELECT * FROM devices ORDER BY id DESC").fetchall()

    def set_active(self, device_id, active):
        self.db.execute("UPDATE devices SET active = ? WHERE id = ?", (active, device_id))
