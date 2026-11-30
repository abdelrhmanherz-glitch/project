from math import isfinite
from common import DomainError

# Her ölçüm türü için makul değer aralığı: (alt sınır, üst sınır, etiket, birim)
MAKUL_ARALIKLAR = {
    "pulse": (20, 250, "Nabız", "atım/dk"),
    "steps": (0, 100_000, "Adım", "adım"),
    "sleep": (0, 24, "Uyku", "saat"),
}


def validate_measurement(metric, value):
    # Bilinmeyen ölçüm türünü burada değil, MeasurementService reddeder.
    if metric not in MAKUL_ARALIKLAR:
        raise DomainError("Geçerli bir ölçüm türü seçin.")
    low, high, label, unit = MAKUL_ARALIKLAR[metric]

    # Değer sayıya çevrilemiyorsa (ör. "abc") hata ver.
    try:
        number = float(value)
    except (TypeError, ValueError) as error:
        raise DomainError(f"{label} değeri sayı olmalıdır: {value!r}") from error
    if not isfinite(number):
        raise DomainError(f"{label} değeri geçersiz: {value!r}")

    # Genel kural: hiçbir ölçüm negatif olamaz.
    if number < 0:
        raise DomainError(f"{label} negatif olamaz: {number:g}")

    # Türe özel makul aralık kontrolü.
    if not low <= number <= high:
        raise DomainError(
            f"{label} değeri {number:g} {unit} makul aralığın dışında "
            f"({low:g}-{high:g} {unit})."
        )
    return number