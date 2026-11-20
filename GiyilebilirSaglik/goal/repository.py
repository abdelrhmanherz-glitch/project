class GoalRepository:
    def __init__(self, db):
        self.db = db

    def create_table(self):
        self.db.execute("""
            CREATE TABLE IF NOT EXISTS goals (
                id INTEGER PRIMARY KEY, kind TEXT NOT NULL,
                name TEXT NOT NULL, target REAL NOT NULL, active INTEGER NOT NULL DEFAULT 1
            )
        """)

    def add(self, kind, name, target):
        return self.db.execute(
            "INSERT INTO goals(kind, name, target) VALUES (?, ?, ?)", (kind, name, target)
        ).lastrowid

    def list(self, active_only=False):
        return self.db.execute(
            "SELECT * FROM goals WHERE (? = 0 OR active = 1) ORDER BY id DESC", (active_only,)
        ).fetchall()

    def archive(self, goal_id):
        return self.db.execute("UPDATE goals SET active = 0 WHERE id = ?", (goal_id,)).rowcount
