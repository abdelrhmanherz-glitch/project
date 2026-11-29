from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from app import HealthApp
from common import Database


class PulseAlertTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Database(Path(directory.name) / "pulse.sqlite3")

    def pulse_kinds(self, app):
        return [row["kind"] for row in app.alerts.repository.list()
                if row["kind"].startswith("pulse")]

    def test_high_pulse_creates_alert(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            device = app.register("watch", "Test Saat", "P-1")
            app.record(device, "pulse", 130, "2026-12-01T08:00")
            self.assertEqual(self.pulse_kinds(app), ["pulse_high"])

    def test_low_pulse_creates_alert(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            device = app.register("watch", "Test Saat", "P-1")
            app.record(device, "pulse", 40, "2026-12-01T08:00")
            self.assertEqual(self.pulse_kinds(app), ["pulse_low"])

    def test_normal_pulse_creates_no_alert(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            device = app.register("watch", "Test Saat", "P-1")
            app.record(device, "pulse", 75, "2026-12-01T08:00")
            self.assertEqual(self.pulse_kinds(app), [])

    def test_same_day_does_not_repeat_but_next_day_does(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            device = app.register("watch", "Test Saat", "P-1")
            app.record(device, "pulse", 130, "2026-12-01T08:00")
            app.record(device, "pulse", 150, "2026-12-01T12:00")
            self.assertEqual(self.pulse_kinds(app), ["pulse_high"])
            app.record(device, "pulse", 140, "2026-12-02T09:00")
            self.assertEqual(self.pulse_kinds(app), ["pulse_high", "pulse_high"])