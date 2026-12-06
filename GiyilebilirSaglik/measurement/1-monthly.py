from calendar import monthrange
from dataclasses import dataclass
from datetime import date
from statistics import mean

from .history import DailySummary, MeasurementHistory


@dataclass(frozen=True)
class MonthlyReport:
    month: date
    days_with_data: int
    total_steps: float
    best_day: DailySummary | None
    average_pulse: float | None
    average_sleep: float | None

    def text(self):
        # Rapor için Türkçe tek paragraflık özet üretir.
        if self.best_day is None:
            return "Bu ay henüz adım kaydı yok."
        parts = [
            f"Bu ay toplam {self.total_steps:g} adım ({self.days_with_data} gün kayıt).",
            f"En iyi gün: {self.best_day.day:%d.%m} ({self.best_day.steps:g} adım).",
        ]
        if self.average_pulse is not None:
            parts.append(f"Ortalama nabız: {self.average_pulse:.1f} atım/dk.")
        if self.average_sleep is not None:
            parts.append(f"Ortalama uyku: {self.average_sleep:.1f} saat.")
        return " ".join(parts)


class MonthlyReportBuilder:
    def __init__(self, repository):
        self.history = MeasurementHistory(repository)

    def build(self, day_in_month):
        first = day_in_month.replace(day=1)
        last = first.replace(day=monthrange(first.year, first.month)[1])
        days = self.history.days_between(first, last)
        with_steps = [entry for entry in days if entry.steps is not None]
        pulses = [entry.pulse for entry in days if entry.pulse is not None]
        sleeps = [entry.sleep for entry in days if entry.sleep is not None]
        days_with_data = len([
            entry for entry in days
            if entry.steps is not None or entry.pulse is not None or entry.sleep is not None
        ])
        return MonthlyReport(
            month=first,
            days_with_data=days_with_data,
            total_steps=sum(entry.steps for entry in with_steps),
            best_day=max(with_steps, key=lambda entry: entry.steps, default=None),
            average_pulse=mean(pulses) if pulses else None,
            average_sleep=mean(sleeps) if sleeps else None,
        )
