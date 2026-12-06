from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from app import HealthApp
from common import Database
from measurement.streaks import StreakFinder


class StreakTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Database(Path(directory.name) / "streaks.sqlite3")

    def test_finds_best_and_current_streak(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            device = app.register("watch", "Test Saat", "S-1")
            # 1-3 Aralık: hedef tuttu (3 gün). 4 Aralık: tutmadı (seri koptu).
            # 5-6 Aralık: yeniden tuttu (açık seri 2 gün).
            for day, steps in ((1, 8000), (2, 9000), (3, 7000), (4, 3000), (5, 6000), (6, 5500)):
                app.record(device, "steps", steps, f"2026-12-{day:02d}T18:00")
            streak = StreakFinder(app.measurements.repository).steps(5000, date(2026, 12, 6))
            self.assertEqual(streak.best_length, 3)
            self.assertEqual(streak.best_end, date(2026, 12, 3))
            self.assertEqual(streak.current_length, 2)
            self.assertIn("En uzun seri: 3 gün", streak.text())
            self.assertIn("Şu anki seri: 2 gün", streak.text())

    def test_days_below_target_break_the_streak(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            device = app.register("watch", "Test Saat", "S-2")
            app.record(device, "steps", 4000, "2026-12-05T18:00")
            app.record(device, "steps", 6000, "2026-12-06T18:00")
            streak = StreakFinder(app.measurements.repository).steps(5000, date(2026, 12, 6))
            self.assertEqual(streak.current_length, 1)
            self.assertEqual(streak.best_length, 1)

    def test_no_data_means_no_streak(self):
        with self.db.session() as connection:
            app = HealthApp(connection)
            app.initialize()
            streak = StreakFinder(app.measurements.repository).steps(5000, date(2026, 12, 6))
            self.assertEqual(streak.best_length, 0)
            self.assertEqual(streak.current_length, 0)
            self.assertIsNone(streak.best_end)
            self.assertEqual(streak.text(), "Henüz 5000 adımlık seri yok.")
