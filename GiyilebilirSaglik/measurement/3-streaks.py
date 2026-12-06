from dataclasses import dataclass
from datetime import date, timedelta

from .history import MeasurementHistory


@dataclass(frozen=True)
class Streak:
    target: float
    current_length: int
    best_length: int
    best_end: date | None

    def text(self):
        # Seri bilgisini Türkçe tek cümlede özetler.
        if self.best_length == 0:
            return f"Henüz {self.target:g} adımlık seri yok."
        return (
            f"En uzun seri: {self.best_length} gün (son gün {self.best_end:%d.%m.%Y}). "
            f"Şu anki seri: {self.current_length} gün."
        )


class StreakFinder:
    def __init__(self, repository):
        self.history = MeasurementHistory(repository)

    def steps(self, target, end, days=30):
        # end gününden geriye doğru `days` gün içindeki adım serilerini bulur.
        start = end - timedelta(days=days - 1)
        summaries = self.history.days_between(start, end)
        best = 0
        best_end = None
        current = 0
        for entry in summaries:
            if entry.steps is not None and entry.steps >= target:
                current += 1
                if current > best:
                    best = current
                    best_end = entry.day
            else:
                current = 0
        # Döngü sonunda current, son günle biten açık seriyi gösterir.
        return Streak(target, current, best, best_end)
