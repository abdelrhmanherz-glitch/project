from dataclasses import dataclass
from statistics import mean

from .history import MeasurementHistory

# Haftanın günleri, Pazartesi'den başlayarak Türkçe.
WEEKDAYS = ("Pazartesi", "Salı", "Çarşamba", "Perşembe", "Cuma", "Cumartesi", "Pazar")


@dataclass(frozen=True)
class PersonalRecords:
    best_steps_day: object
    max_pulse: float | None
    longest_sleep: float | None
    most_active_weekday: str | None

    def text(self):
        # Rekorları Türkçe kısa cümlelerle özetler.
        if self.best_steps_day is None:
            return "Henüz rekor hesaplanacak kayıt yok."
        parts = [
            f"Rekor gün: {self.best_steps_day.day:%d.%m.%Y} ({self.best_steps_day.steps:g} adım)."
        ]
        if self.max_pulse is not None:
            parts.append(f"En yüksek nabız: {self.max_pulse:g} atım/dk.")
        if self.longest_sleep is not None:
            parts.append(f"En uzun uyku: {self.longest_sleep:g} saat.")
        if self.most_active_weekday is not None:
            parts.append(f"En aktif gün: {self.most_active_weekday}.")
        return " ".join(parts)


class RecordsBook:
    def __init__(self, repository):
        self.repository = repository
        self.history = MeasurementHistory(repository)

    def collect(self, today):
        # Bugüne kadarki tüm kayıtları tarar ve rekorları bulur.
        rows = self.repository.list()
        if not rows:
            return PersonalRecords(None, None, None, None)
        days = self._days_with_data(rows, today)
        best_day = None
        with_steps = [entry for entry in days if entry.steps is not None]
        if with_steps:
            best_day = max(with_steps, key=lambda entry: entry.steps)
        pulses = [row["value"] for row in rows if row["metric"] == "pulse"]
        sleeps = [row["value"] for row in rows if row["metric"] == "sleep"]
        return PersonalRecords(
            best_steps_day=best_day,
            max_pulse=max(pulses) if pulses else None,
            longest_sleep=max(sleeps) if sleeps else None,
            most_active_weekday=self._most_active_weekday(days),
        )

    def _days_with_data(self, rows, today):
        # En eski kayıttan bugüne kadar olan gün özetlerini hesaplar.
        oldest = min(row["recorded_at"][:10] for row in rows)
        from datetime import date
        start = date.fromisoformat(oldest)
        return self.history.days_between(start, today)

    @staticmethod
    def _most_active_weekday(days):
        # Haftanın hangi günü toplamda en çok adım atıldığını bulur.
        totals = {}
        for entry in days:
            if entry.steps is not None:
                weekday = WEEKDAYS[entry.day.weekday()]
                totals[weekday] = totals.get(weekday, 0) + entry.steps
        if not totals:
            return None
        return max(totals, key=totals.get)
