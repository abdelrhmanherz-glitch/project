from datetime import date
from io import StringIO
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from app import HealthApp
from common import Database
from measurement.export import export_day
from measurement.history import MeasurementHistory


class HistoryTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Database(Path(directory.name) / "history.sqlite3")

    def test_summary_aggregates_by_day_and_preserves_missing_samples(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            device = app.register("watch", "Test Saat", "H-11")
            for metric, value, timestamp in (
                ("steps", 100, "2026-11-30T23:59:59"),
                ("steps", 0, "2026-12-01T07:00"),
                ("steps", 1200, "2026-12-02T10:00"),
                ("steps", 800, "2026-12-02T11:00"),
                ("pulse", 60, "2026-12-02T10:00"),
                ("pulse", 80, "2026-12-02T11:00"),
                ("sleep", 6, "2026-12-02T07:00"),
                ("sleep", 7.5, "2026-12-02T09:00"),
                ("steps", 350, "2026-12-03T13:15"),
            ):
                app.record(device, metric, value, timestamp)
            summary = MeasurementHistory(app.measurements.repository).week(date(2026, 12, 2))
            self.assertEqual(len(summary), 7)
            self.assertIsNone(summary[-4].steps)
            self.assertEqual(summary[-3].steps, 100)
            self.assertEqual(summary[-2].steps, 0)
            self.assertEqual((summary[-1].steps, summary[-1].pulse, summary[-1].sleep),
                             (2000, 70, 7.5))

    def test_csv_filters_the_selected_day_and_preserves_turkish_text(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            dev = app.register("watch", "Ölçüm; Saat", "H-12")
            app.record(dev, "sleep", 7.5, "2026-12-01T07:00")
            app.record(dev, "steps", 400, "2026-12-02T07:00")
            document = export_day(app.measurements.repository, "2026-12-01")
            self.assertTrue(document.startswith("\ufeff"))
            rows = list(csv.reader(StringIO(document.removeprefix("\ufeff")), delimiter=";"))
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[1][1:], ["Ölçüm; Saat", "Uyku", "7,5", "saat"])

    def test_csv_escapes_formula_like_device_names(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            dev = app.register("watch", "=2+2", "H-13")
            app.record(dev, "steps", 42, "2026-12-01T07:00")
            document = export_day(app.measurements.repository, "2026-12-01")
            self.assertIn(";'=2+2;", document)
