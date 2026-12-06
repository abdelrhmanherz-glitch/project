from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from app import HealthApp
from common import Database
from measurement.monthly import MonthlyReportBuilder


class MonthlyReportTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Database(Path(directory.name) / "monthly.sqlite3")

    def kur(self, connection):
        # Üç ölçümü de destekleyen test cihazı oluşturur.
        app = HealthApp(connection)
        app.initialize()
        device = app.register("watch", "Test Saat", "M-1")
        return app, device

    def test_monthly_report_sums_the_whole_month(self):
        with self.db.session() as connection:
            app, device = self.kur(connection)
            for metric, value, timestamp in (
                ("steps", 1000, "2026-12-01T08:00"),
                ("steps", 9000, "2026-12-15T19:00"),
                ("steps", 500, "2026-12-31T23:00"),
                ("pulse", 60, "2026-12-01T08:00"),
                ("pulse", 80, "2026-12-15T08:00"),
                ("sleep", 6, "2026-12-01T07:00"),
                ("sleep", 8, "2026-12-15T07:00"),
            ):
                app.record(device, metric, value, timestamp)
            report = MonthlyReportBuilder(app.measurements.repository).build(date(2026, 12, 20))
            self.assertEqual(report.month, date(2026, 12, 1))
            self.assertEqual(report.total_steps, 10500)
            self.assertEqual(report.days_with_data, 3)
            self.assertEqual(report.best_day.day, date(2026, 12, 15))
            self.assertEqual(report.average_pulse, 70)
            self.assertEqual(report.average_sleep, 7)
            self.assertIn("En iyi gün: 15.12", report.text())

    def test_monthly_report_ignores_other_months(self):
        with self.db.session() as connection:
            app, device = self.kur(connection)
            app.record(device, "steps", 4000, "2026-11-30T12:00")
            app.record(device, "steps", 3000, "2026-12-01T12:00")
            report = MonthlyReportBuilder(app.measurements.repository).build(date(2026, 12, 5))
            self.assertEqual(report.total_steps, 3000)
            self.assertEqual(report.best_day.day, date(2026, 12, 1))

    def test_monthly_report_is_empty_when_there_is_no_data(self):
        with self.db.session() as connection:
            app, device = self.kur(connection)
            report = MonthlyReportBuilder(app.measurements.repository).build(date(2026, 12, 5))
            self.assertEqual(report.total_steps, 0)
            self.assertEqual(report.days_with_data, 0)
            self.assertIsNone(report.best_day)
            self.assertIsNone(report.average_pulse)
            self.assertIsNone(report.average_sleep)
            self.assertEqual(report.text(), "Bu ay henüz adım kaydı yok.")

    def test_february_has_29_days_in_leap_years(self):
        with self.db.session() as connection:
            app, device = self.kur(connection)
            app.record(device, "steps", 7000, "2028-02-29T12:00")
            report = MonthlyReportBuilder(app.measurements.repository).build(date(2028, 2, 10))
            self.assertEqual(report.total_steps, 7000)
            self.assertEqual(report.best_day.day, date(2028, 2, 29))
