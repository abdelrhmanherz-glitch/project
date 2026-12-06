from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from app import HealthApp
from common import Database
from measurement.trends import WeeklyTrend, trend_line


class TrendTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Database(Path(directory.name) / "trends.sqlite3")

    def doldur(self, app, device):
        # Önceki hafta (24-30 Kasım): günde 5000 adım, nabız 70, uyku 7 saat.
        for day in range(24, 31):
            stamp = f"2026-11-{day}T12:00"
            app.record(device, "steps", 5000, stamp)
            app.record(device, "pulse", 70, stamp)
            app.record(device, "sleep", 7, stamp)
        # Bu hafta (1-6 Aralık): adım %20 arttı, nabız aynı, uyku azaldı.
        for day in range(1, 7):
            stamp = f"2026-12-{day:02d}T12:00"
            app.record(device, "steps", 6000, stamp)
            app.record(device, "pulse", 70, stamp)
            app.record(device, "sleep", 5, stamp)

    def test_compare_two_weeks(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            device = app.register("watch", "Test Saat", "T-1")
            self.doldur(app, device)
            results = WeeklyTrend(app.measurements.repository).compare(date(2026, 12, 7))
            steps, pulse, sleep = results
            self.assertEqual(steps.current, 36000)
            self.assertEqual(steps.previous, 35000)
            self.assertAlmostEqual(steps.change_percent, 100 / 35)
            self.assertEqual(steps.direction, "up")
            self.assertEqual(pulse.direction, "same")
            self.assertEqual(sleep.direction, "down")
            self.assertIn("arttı", trend_line(steps))
            self.assertIn("aynı", trend_line(pulse))
            self.assertIn("azaldı", trend_line(sleep))

    def test_no_previous_week_means_unknown(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            device = app.register("watch", "Test Saat", "T-2")
            app.record(device, "steps", 3000, "2026-12-05T12:00")
            results = WeeklyTrend(app.measurements.repository).compare(date(2026, 12, 7))
            self.assertEqual(results[0].direction, "unknown")
            self.assertIn("verisi yok", trend_line(results[0]))
