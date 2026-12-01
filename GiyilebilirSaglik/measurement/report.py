from dataclasses import dataclass
from datetime import date
from statistics import mean

from .history import DailySummary, MeasurementHistory


@dataclass(frozen=True)
class WeeklyReport:
    end: date
    total_steps: float
    best_day: DailySummary | None
    worst_day: DailySummary | None
    average_pulse: float | None
    average_sleep: float | None

    def text(self):
        # Rapor için tek satırlık Türkçe özet üretir.
        if self.best_day is None:
            return "Bu hafta henüz adım kaydı yok."
        return (
            f"Toplam {self.total_steps:g} adım. "
            f"En iyi gün: {self.best_day.day:%d.%m} ({self.best_day.steps:g} adım), "
            f"en düşük gün: {self.worst_day.day:%d.%m} ({self.worst_day.steps:g} adım)."
        )


class WeeklyReportBuilder:
    def __init__(self, repository):
        self.history = MeasurementHistory(repository)

    def build(self, end):
        days = self.history.week(end)
        # Sadece adım kaydı olan günler en iyi/en düşük gün için yarışır.
        with_steps = [entry for entry in days if entry.steps is not None]
        pulses = [entry.pulse for entry in days if entry.pulse is not None]
        sleeps = [entry.sleep for entry in days if entry.sleep is not None]
        return WeeklyReport(
            end=end,
            total_steps=sum(entry.steps for entry in with_steps),
            best_day=max(with_steps, key=lambda entry: entry.steps, default=None),
            worst_day=min(with_steps, key=lambda entry: entry.steps, default=None),
            average_pulse=mean(pulses) if pulses else None,
            average_sleep=mean(sleeps) if sleeps else None,
        )
