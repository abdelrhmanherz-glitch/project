from csv import writer
from io import StringIO

from .models import MEASUREMENT_TYPES


def spreadsheet_text(value):
    if value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def export_day(repository, day):
    output = StringIO(newline="")
    csv = writer(output, delimiter=";")
    csv.writerow(("Tarih ve Saat", "Cihaz", "Tür", "Değer", "Birim"))
    for row in repository.between(day, day):
        model = MEASUREMENT_TYPES[row["metric"]]
        csv.writerow((
            row["recorded_at"],
            spreadsheet_text(row["device_name"]),
            model.label,
            str(row["value"]).replace(".", ","),
            model.unit,
        ))
    return "\ufeff" + output.getvalue()
