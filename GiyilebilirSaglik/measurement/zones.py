from dataclasses import dataclass

# Nabız bölgeleri: (anahtar, Türkçe etiket, alt sınır, üst sınır)
# Üst sınır dahil değildir; 250 makul nabız üst sınırıdır.
PULSE_ZONES = (
    ("rest", "Dinlenme", 0, 100),
    ("fat_burn", "Yağ yakımı", 100, 130),
    ("cardio", "Kardiyo", 130, 160),
    ("peak", "Zirve", 160, 251),
)


@dataclass(frozen=True)
class ZoneSummary:
    key: str
    label: str
    count: int
    percent: float


class PulseZoneAnalyzer:
    def __init__(self, repository):
        self.repository = repository

    def analyze(self, start, end):
        # start ve end "2026-12-01" gibi tarih metinleridir.
        rows = self.repository.between(start, end)
        values = [row["value"] for row in rows if row["metric"] == "pulse"]
        total = len(values)
        summaries = []
        for key, label, low, high in PULSE_ZONES:
            count = len([value for value in values if low <= value < high])
            percent = count / total * 100 if total else 0
            summaries.append(ZoneSummary(key, label, count, percent))
        return summaries


def zone_text(summaries):
    # Bölge dağılımını Türkçe tek cümlede özetler.
    if not any(summary.count for summary in summaries):
        return "Bu aralıkta nabız kaydı yok."
    return " ".join(
        f"{summary.label}: %{summary.percent:.0f}"
        for summary in summaries
        if summary.count
    )
