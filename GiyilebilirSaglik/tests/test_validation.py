from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from app import HealthApp
from common import Database


class ValidationTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Database(Path(directory.name) / "validation.sqlite3")

    def kur(self, connection):
        # Üç ölçümü de destekleyen test cihazı oluşturur.
        app = HealthApp(connection)
        app.initialize()
        device = app.register("watch", "Test Saat", "V-1")
        return app, device

    def test_pulse_500_rejected(self):
        with self.db.session() as connection:
            app, device = self.kur(connection)
            with self.assertRaisesRegex(ValueError, "Nabız.*500"):
                app.record(device, "pulse", 500, "2026-12-01T08:00")
            self.assertEqual(len(app.measurements.repository.list()), 0)

    def test_negative_steps_rejected(self):
        with self.db.session() as connection:
            app, device = self.kur(connection)
            with self.assertRaisesRegex(ValueError, "Adım.*negatif"):
                app.record(device, "steps", -5, "2026-12-01T08:00")
            self.assertEqual(len(app.measurements.repository.list()), 0)

    def test_sleep_30_hours_rejected(self):
        with self.db.session() as connection:
            app, device = self.kur(connection)
            with self.assertRaisesRegex(ValueError, "Uyku.*30"):
                app.record(device, "sleep", 30, "2026-12-01T08:00")
            self.assertEqual(len(app.measurements.repository.list()), 0)

    def test_valid_pulse_still_saves(self):
        with self.db.session() as connection:
            app, device = self.kur(connection)
            app.record(device, "pulse", 75, "2026-12-01T08:00")
            rows = app.measurements.repository.list("pulse")
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["value"], 75)