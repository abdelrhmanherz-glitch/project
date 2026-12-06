from dataclasses import dataclass
from datetime import date, timedelta
from statistics import mean


@dataclass(frozen=True)
class DailySummary:
    day: date
    steps: float | None
    pulse: float | None
    sleep: float | None


class MeasurementHistory:
    def __init__(self, repository):
        self.repository = repository

    def week(self, end):
        start = end - timedelta(days=min(6, end.toordinal() - 1))
        return self.days_between(start, end)

    def days_between(self, start, end):
        # start ve end date nesneleridir; iki gün de aralığa dahildir.
        days = [
            start + timedelta(days=offset)
            for offset in range((end - start).days + 1)
        ]
        by_day = {day.isoformat(): {} for day in days}
        for row in self.repository.between(start.isoformat(), end.isoformat()):
            metrics = by_day[row["recorded_at"][:10]]
            metrics.setdefault(row["metric"], []).append(row["value"])
        return [self.summary(day, by_day[day.isoformat()]) for day in days]

    @staticmethod
    def summary(day, metrics):
        return DailySummary(
            day=day,
            steps=sum(metrics["steps"]) if "steps" in metrics else None,
            pulse=mean(metrics["pulse"]) if "pulse" in metrics else None,
            sleep=max(metrics["sleep"]) if "sleep" in metrics else None,
        )
