from dataclasses import dataclass
from statistics import mean


@dataclass(frozen=True)
class StatsSummary:
    metric: str
    count: int
    minimum: float | None
    maximum: float | None
    average: float | None


class MeasurementStats:
    def __init__(self, repository):
        self.repository = repository

    def summary(self, metric, start, end):
        # start ve end "2026-12-01" gibi tarih metinleridir.
        rows = self.repository.between(start, end)
        values = [row["value"] for row in rows if row["metric"] == metric]
        if not values:
            return StatsSummary(metric, 0, None, None, None)
        return StatsSummary(
            metric=metric,
            count=len(values),
            minimum=min(values),
            maximum=max(values),
            average=mean(values),
        )