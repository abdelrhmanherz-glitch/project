from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from app import HealthApp
from common import Database
from measurement.report import WeeklyReportBuilder


class ReportTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Database(Path(directory.name) / "report.sqlite3")

    def test_report_finds_best_and_worst_day(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            device = app.register("watch", "Test Saat", "R-1")
            for metric, value, timestamp in (
                ("steps", 1000, "2026-12-01T08:00"),
                ("steps", 2000, "2026-12-01T18:00"),
                ("steps", 8000, "2026-12-02T12:00"),
                ("steps", 500, "2026-12-03T12:00"),
                ("pulse", 60, "2026-12-01T08:00"),
                ("pulse", 80, "2026-12-02T08:00"),
                ("sleep", 6, "2026-12-01T07:00"),
                ("sleep", 8, "2026-12-02T07:00"),
            ):
                app.record(device, metric, value, timestamp)
            report = WeeklyReportBuilder(app.measurements.repository).build(date(2026, 12, 3))
            self.assertEqual(report.total_steps, 11500)
            self.assertEqual(report.best_day.day, date(2026, 12, 2))
            self.assertEqual(report.best_day.steps, 8000)
            self.assertEqual(report.worst_day.day, date(2026, 12, 3))
            self.assertEqual(report.average_pulse, 70)
            self.assertEqual(report.average_sleep, 7)
            self.assertIn("En iyi gün: 02.12", report.text())

    def test_report_is_empty_when_there_is_no_data(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            report = WeeklyReportBuilder(app.measurements.repository).build(date(2026, 12, 3))
            self.assertEqual(report.total_steps, 0)
            self.assertIsNone(report.best_day)
            self.assertIsNone(report.worst_day)
            self.assertIsNone(report.average_pulse)
            self.assertEqual(report.text(), "Bu hafta henüz adım kaydı yok.")
            