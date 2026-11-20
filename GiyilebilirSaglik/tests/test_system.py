from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from app import HealthApp
from common import Database, DomainError


class HealthSystemTests(TestCase):
    day = "2026-12-01"

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Database(Path(directory.name) / "test.sqlite3")
        with self.db.session() as connection:
            HealthApp(connection).initialize()

    def test_duplicate_serial_case_insensitive(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.register("watch", "Saat", "ABC")
            with self.assertRaisesRegex(DomainError, "zaten"):
                app.register("band", "Bileklik", " abc ")
            self.assertEqual(len(app.devices.repository.list()), 1)

    def test_device_kind_and_active_state(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            band = app.register("band", "Bileklik", "B-1")
            with self.assertRaisesRegex(DomainError, "desteklemiyor"):
                app.record(band, "pulse", 70, self.day)
            app.toggle_device(band)
            with self.assertRaisesRegex(DomainError, "pasif"):
                app.record(band, "steps", 700, self.day)
            app.toggle_device(band)
            app.record(band, "steps", 700, self.day)
            self.assertEqual(len(app.measurements.repository.list()), 1)

    def test_invalid_measurement_is_rejected(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            device = app.register("watch", "Saat", "S-1")
            for metric, value in (("steps", 1.5), ("sleep", 25), ("pulse", "nan")):
                with self.subTest(metric=metric), self.assertRaises(DomainError):
                    app.record(device, metric, value, self.day)
            self.assertFalse(app.measurements.repository.list())

    def test_goal_alert_emitted_once_per_day_and_read_state_persists(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            device = app.register("watch", "Saat", "S-1")
            app.create_goal("steps", "Yürüyüş", 8000, self.day)
            app.record(device, "steps", 3000, self.day + "T09:00")
            self.assertFalse(next(app.goals.statuses(self.day))[2])
            app.record(device, "steps", 5200, self.day + "T11:00")
            app.record(device, "steps", 100, self.day + "T12:00")
            app.record(device, "steps", 8000, "2026-12-02T11:00")
            alerts = [row for row in app.alerts.repository.list() if row["kind"] == "goal_reached"]
            self.assertEqual(len(alerts), 2)
            first_id = alerts[0]["id"]
            app.alerts.mark_read(first_id)
        with self.db.session() as connection:
            app = HealthApp(connection)
            row = next(row for row in app.alerts.repository.list() if row["id"] == first_id)
            self.assertTrue(row["is_read"])
            self.assertEqual(next(app.goals.statuses(self.day))[1], 8300)

    def test_archived_goal_stops_emitting_alerts(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            device = app.register("watch", "Saat", "S-1")
            goal_id = app.create_goal("steps", "Yürüyüş", 100, self.day)
            app.goals.archive(goal_id)
            app.record(device, "steps", 100, self.day)
            self.assertEqual([row["kind"] for row in app.alerts.repository.list()],
                             ["device_registered"])

    def test_demo_is_repeatable_without_duplicate_data(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.load_demo(self.day)
            app.load_demo(self.day)
            self.assertEqual(len(app.devices.repository.list()), 1)
            self.assertEqual(len(app.measurements.repository.list()), 5)
            self.assertEqual(len([row for row in app.goals.statuses(self.day) if row[2]]), 3)

    def test_transaction_rolls_back_on_failure(self):
        with self.assertRaises(DomainError), self.db.session() as connection:
            app = HealthApp(connection)
            device = app.register("watch", "Saat", "S-1")
            app.record(device, "steps", -10, self.day)
        with self.db.session() as connection:
            app = HealthApp(connection)
            self.assertFalse(app.devices.repository.list())
            self.assertFalse(app.alerts.repository.list())
