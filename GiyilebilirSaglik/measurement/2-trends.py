from dataclasses import dataclass
from datetime import timedelta
from statistics import mean

from .history import MeasurementHistory


@dataclass(frozen=True)
class TrendResult:
    metric: str
    current: float | None
    previous: float | None
    change_percent: float | None

    @property
    def direction(self):
        # Değişim yüzde 2'nin altındaysa hafta "sabit" sayılır.
        if self.change_percent is None:
            return "unknown"
        if self.change_percent > 2:
            return "up"
        if self.change_percent < -2:
            return "down"
        return "same"


class WeeklyTrend:
    def __init__(self, repository):
        self.history = MeasurementHistory(repository)

    def compare(self, end):
        # end günüyle biten 7 günü, ondan önceki 7 günle karşılaştırır.
        current = self.history.week(end)
        previous = self.history.week(end - timedelta(days=7))
        return [
            self._total("steps", current, previous),
            self._average("pulse", current, previous),
            self._average("sleep", current, previous),
        ]

    def _total(self, metric, current, previous):
        now = self._values(metric, current)
        before = self._values(metric, previous)
        return self._result(
            metric,
            sum(now) if now else None,
            sum(before) if before else None,
        )

    def _average(self, metric, current, previous):
        now = self._values(metric, current)
        before = self._values(metric, previous)
        return self._result(
            metric,
            mean(now) if now else None,
            mean(before) if before else None,
        )

    @staticmethod
    def _values(metric, days):
        return [getattr(entry, metric) for entry in days
                if getattr(entry, metric) is not None]

    @staticmethod
    def _result(metric, current, previous):
        # Önceki hafta verisi yoksa ya da sıfırsa yüzde hesaplanamaz.
        if current is None or not previous:
            return TrendResult(metric, current, previous, None)
        change = (current - previous) / previous * 100
        return TrendResult(metric, current, previous, change)


def trend_line(result):
    # Tek bir ölçümün karşılaştırmasını Türkçe cümleye çevirir.
    labels = {"steps": "Adım", "pulse": "Ortalama nabız", "sleep": "Ortalama uyku"}
    label = labels[result.metric]
    if result.change_percent is None:
        return f"{label} için karşılaştırma verisi yok."
    percent = abs(result.change_percent)
    if result.direction == "up":
        return f"{label} geçen haftaya göre %{percent:.0f} arttı."
    if result.direction == "down":
        return f"{label} geçen haftaya göre %{percent:.0f} azaldı."
    return f"{label} geçen haftayla neredeyse aynı."
