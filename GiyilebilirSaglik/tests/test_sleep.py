from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from app import HealthApp
from common import Database
from measurement.sleep import SleepCoach


class SleepTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Database(Path(directory.name) / "sleep.sqlite3")

    def test_nights_are_classified(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            device = app.register("watch", "Test Saat", "U-1")
            for day, hours in ((1, 5), (2, 7), (3, 8), (4, 10), (6, 6)):
                app.record(device, "sleep", hours, f"2026-12-{day:02d}T07:00")
            report = SleepCoach(app.measurements.repository).weekly(date(2026, 12, 6))
            self.assertEqual(report.nights, 5)
            self.assertAlmostEqual(report.average, 7.2)
            self.assertEqual(report.short, 1)
            self.assertEqual(report.ideal, 3)
            self.assertEqual(report.long, 1)
            self.assertIn("5 gece", report.text())
            self.assertIn("ideal", report.advice())

    def test_short_sleep_advice(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            device = app.register("watch", "Test Saat", "U-2")
            app.record(device, "sleep", 5, "2026-12-05T07:00")
            app.record(device, "sleep", 4, "2026-12-06T07:00")
            report = SleepCoach(app.measurements.repository).weekly(date(2026, 12, 6))
            self.assertIn("erkene al", report.advice())

    def test_no_sleep_data(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            report = SleepCoach(app.measurements.repository).weekly(date(2026, 12, 6))
            self.assertEqual(report.nights, 0)
            self.assertEqual(report.text(), "Bu hafta uyku kaydı yok.")
            self.assertEqual(report.advice(), "")
