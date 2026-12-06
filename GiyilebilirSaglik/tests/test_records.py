from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from app import HealthApp
from common import Database
from measurement.records import RecordsBook


class RecordTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Database(Path(directory.name) / "records.sqlite3")

    def test_collects_personal_records(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            device = app.register("watch", "Test Saat", "R-1")
            # 1 Aralık Salı, 5 Aralık Cumartesi, 6 Aralık Pazar.
            app.record(device, "steps", 8000, "2026-12-01T18:00")
            app.record(device, "steps", 12000, "2026-12-05T18:00")
            app.record(device, "steps", 1500, "2026-12-06T09:00")
            app.record(device, "steps", 1500, "2026-12-06T19:00")
            app.record(device, "pulse", 182, "2026-12-05T18:05")
            app.record(device, "sleep", 9, "2026-12-06T07:00")
            records = RecordsBook(app.measurements.repository).collect(date(2026, 12, 6))
            self.assertEqual(records.best_steps_day.day, date(2026, 12, 5))
            self.assertEqual(records.best_steps_day.steps, 12000)
            self.assertEqual(records.max_pulse, 182)
            self.assertEqual(records.longest_sleep, 9)
            self.assertEqual(records.most_active_weekday, "Cumartesi")
            text = records.text()
            self.assertIn("Rekor gün: 05.12.2026", text)
            self.assertIn("En yüksek nabız: 182", text)
            self.assertIn("En aktif gün: Cumartesi", text)

    def test_empty_history_has_no_records(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            records = RecordsBook(app.measurements.repository).collect(date(2026, 12, 6))
            self.assertIsNone(records.best_steps_day)
            self.assertIsNone(records.max_pulse)
            self.assertEqual(records.text(), "Henüz rekor hesaplanacak kayıt yok.")
