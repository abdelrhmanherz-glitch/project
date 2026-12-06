from csv import reader
from io import StringIO

from common import DomainError
from .models import MEASUREMENT_TYPES
from .validation import validate_measurement

# Dışa aktarım dosyasındaki Türkçe etiketten ölçüm türünü bulur.
LABEL_TO_METRIC = {model.label: key for key, model in MEASUREMENT_TYPES.items()}


def parse_day_csv(text):
    # export_day ile üretilen CSV metnini okur.
    # Dönen değer: (kayıtlar, hatalar). Kayıtlar (timestamp, metric, value)
    # üçlüleridir; hatalar (satır numarası, açıklama) ikilileridir.
    rows = reader(StringIO(text.lstrip("\ufeff")), delimiter=";")
    header = next(rows, None)
    if header is None or header[0].strip() != "Tarih ve Saat":
        raise DomainError("Bu dosya dışa aktarım formatında değil.")
    entries = []
    errors = []
    for line_number, row in enumerate(rows, start=2):
        if not row or all(not cell.strip() for cell in row):
            continue  # Boş satırları atla.
        if len(row) != 5:
            errors.append((line_number, "Satır eksik sütun içeriyor."))
            continue
        timestamp, _device, label, raw_value, _unit = row
        metric = LABEL_TO_METRIC.get(label)
        if metric is None:
            errors.append((line_number, f"Bilinmeyen ölçüm türü: {label}"))
            continue
        # Dışa aktarım ondalık ayıracı olarak virgül kullanır.
        try:
            value = validate_measurement(metric, raw_value.replace(",", "."))
        except DomainError as error:
            errors.append((line_number, str(error)))
            continue
        entries.append((timestamp.strip(), metric, value))
    return entries, errors


def import_csv(service, device_id, text):
    # Ayrıştırılan her satırı MeasurementService üzerinden kaydeder;
    # böylece cihaz ve tarih kontrolleri de çalışır.
    entries, errors = parse_day_csv(text)
    accepted = 0
    for timestamp, metric, value in entries:
        try:
            service.record(device_id, metric, value, timestamp)
            accepted += 1
        except DomainError as error:
            errors.append((timestamp, str(error)))
    return accepted, errors
