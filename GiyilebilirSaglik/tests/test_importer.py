from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from app import HealthApp
from common import Database, DomainError
from measurement.export import export_day
from measurement.importer import import_csv, parse_day_csv


class ImportTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.db = Database(Path(directory.name) / "import.sqlite3")

    def kur(self, connection, serial="I-1"):
        app = HealthApp(connection)
        app.initialize()
        device = app.register("watch", "Test Saat", serial)
        return app, device

    def test_roundtrip_export_then_import(self):
        with self.db.session() as connection:
            app, device = self.kur(connection)
            app.record(device, "steps", 5000, "2026-12-01T08:00:00")
            app.record(device, "pulse", 72, "2026-12-01T08:05:00")
            text = export_day(app.measurements.repository, "2026-12-01")
            # Aynı veriyi başka bir cihaza içe aktar.
            other = app.register("watch", "İkinci Saat", "I-2")
            accepted, errors = import_csv(app.measurements, other, text)
            self.assertEqual(accepted, 2)
            self.assertEqual(errors, [])
            rows = app.measurements.repository.list()
            self.assertEqual(len(rows), 4)

    def test_parse_rejects_bad_rows_but_keeps_good_ones(self):
        text = (
            "Tarih ve Saat;Cihaz;Tür;Değer;Birim\n"
            "2026-12-01T08:00;Saat;Adım;5000;adım\n"
            "2026-12-01T09:00;Saat;Nabız;999;atım/dk\n"
            "2026-12-01T10:00;Saat;Bilinmeyen;3;adet\n"
        )
        entries, errors = parse_day_csv(text)
        self.assertEqual(len(entries), 1)
        self.assertEqual(entries[0][1], "steps")
        self.assertEqual(len(errors), 2)

    def test_decimal_comma_is_understood(self):
        text = "Tarih ve Saat;Cihaz;Tür;Değer;Birim\n2026-12-01T07:00;Saat;Uyku;7,5;saat\n"
        entries, errors = parse_day_csv(text)
        self.assertEqual(errors, [])
        self.assertEqual(entries[0][2], 7.5)

    def test_wrong_file_is_rejected(self):
        with self.assertRaisesRegex(DomainError, "dışa aktarım"):
            parse_day_csv("a,b,c\n1,2,3\n")
