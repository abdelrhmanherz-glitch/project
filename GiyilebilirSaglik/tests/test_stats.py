from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from app import HealthApp
from common import Database
from measurement.stats import MeasurementStats


class StatsTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Database(Path(directory.name) / "stats.sqlite3")

    def test_summary_finds_min_max_and_average(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            device = app.register("watch", "Test Saat", "S-1")
            for value, timestamp in (
                (60, "2026-12-01T08:00"),
                (80, "2026-12-01T12:00"),
                (100, "2026-12-02T09:00"),
            ):
                app.record(device, "pulse", value, timestamp)
            stats = MeasurementStats(app.measurements.repository)
            result = stats.summary("pulse", "2026-12-01", "2026-12-02")
            self.assertEqual(result.count, 3)
            self.assertEqual(result.minimum, 60)
            self.assertEqual(result.maximum, 100)
            self.assertEqual(result.average, 80)

    def test_summary_is_empty_when_there_is_no_data(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            stats = MeasurementStats(app.measurements.repository)
            result = stats.summary("sleep", "2026-12-01", "2026-12-07")
            self.assertEqual(result.count, 0)
            self.assertIsNone(result.minimum)
            self.assertIsNone(result.maximum)
            self.assertIsNone(result.average)