from dataclasses import dataclass
from statistics import mean

from .history import MeasurementHistory

# Uyku süresi sınıfları: (anahtar, Türkçe etiket, alt sınır, üst sınır)
# Üst sınır dahil değildir.
SLEEP_CLASSES = (
    ("short", "Kısa", 0, 6),
    ("ideal", "İdeal", 6, 9),
    ("long", "Uzun", 9, 25),
)


@dataclass(frozen=True)
class SleepReport:
    nights: int
    average: float | None
    short: int
    ideal: int
    long: int

    def text(self):
        # Haftalık uyku özetini Türkçe bir cümleye çevirir.
        if self.nights == 0:
            return "Bu hafta uyku kaydı yok."
        return (
            f"Bu hafta {self.nights} gece uyku kaydedildi, ortalama {self.average:.1f} saat. "
            f"Kısa: {self.short}, ideal: {self.ideal}, uzun: {self.long} gece."
        )

    def advice(self):
        # En sık görülen sınıfa göre kısa bir öneri döner.
        if self.nights == 0:
            return ""
        counts = {"short": self.short, "ideal": self.ideal, "long": self.long}
        most = max(counts, key=counts.get)
        if most == "short":
            return "Uykun çoğu gece kısa; yatış saatini erkene almayı dene."
        if most == "long":
            return "Uykun çoğu gece uzun; yine de kendini yorgun hissediyorsan kalitesine bak."
        return "Uyku süren çoğu gece ideal aralıkta, böyle devam et."


class SleepCoach:
    def __init__(self, repository):
        self.history = MeasurementHistory(repository)

    def weekly(self, end):
        # end günüyle biten 7 gecenin uyku sürelerini sınıflandırır.
        days = self.history.week(end)
        sleeps = [entry.sleep for entry in days if entry.sleep is not None]
        counts = {key: 0 for key, _label, _low, _high in SLEEP_CLASSES}
        for value in sleeps:
            for key, _label, low, high in SLEEP_CLASSES:
                if low <= value < high:
                    counts[key] += 1
                    break
        return SleepReport(
            nights=len(sleeps),
            average=mean(sleeps) if sleeps else None,
            short=counts["short"],
            ideal=counts["ideal"],
            long=counts["long"],
        )
