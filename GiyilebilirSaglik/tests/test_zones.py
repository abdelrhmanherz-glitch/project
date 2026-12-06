from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from app import HealthApp
from common import Database
from measurement.zones import PulseZoneAnalyzer, zone_text


class ZoneTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Database(Path(directory.name) / "zones.sqlite3")

    def test_pulse_values_are_grouped_into_zones(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            device = app.register("watch", "Test Saat", "Z-1")
            for value in (70, 90, 110, 145, 145, 180):
                app.record(device, "pulse", value, "2026-12-01T08:00")
            summaries = PulseZoneAnalyzer(app.measurements.repository).analyze(
                "2026-12-01", "2026-12-01"
            )
            counts = {summary.key: summary.count for summary in summaries}
            self.assertEqual(counts["rest"], 2)
            self.assertEqual(counts["fat_burn"], 1)
            self.assertEqual(counts["cardio"], 2)
            self.assertEqual(counts["peak"], 1)
            text = zone_text(summaries)
            self.assertIn("Dinlenme: %33", text)
            self.assertIn("Zirve: %17", text)

    def test_no_pulse_data(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            summaries = PulseZoneAnalyzer(app.measurements.repository).analyze(
                "2026-12-01", "2026-12-01"
            )
            self.assertEqual(zone_text(summaries), "Bu aralıkta nabız kaydı yok.")
