import sqlite3
from common import DomainError
from .models import DEVICE_TYPES


class DeviceService:
    def __init__(self, repository):
        self.repository = repository

    def register(self, kind, name, serial):
        device_type = DEVICE_TYPES.get(kind)
        if device_type is None:
            raise DomainError("Geçerli bir cihaz türü seçin.")
        try:
            return self.repository.add(kind, device_type(name, serial))
        except sqlite3.IntegrityError as error:
            raise DomainError("Bu seri numarası zaten kayıtlı.") from error

    def require(self, device_id):
        row = self.repository.get(device_id)
        if row is None:
            raise DomainError("Cihaz bulunamadı.")
        return row

    def verify_metric(self, device_id, metric):
        row = self.require(device_id)
        device = DEVICE_TYPES[row["kind"]](row["name"], row["serial"])
        if not row["active"]:
            raise DomainError("Cihaz pasif durumda.")
        if metric not in device.supported_metrics():
            raise DomainError("Cihaz bu ölçüm türünü desteklemiyor.")

    def toggle(self, device_id):
        row = self.require(device_id)
        self.repository.set_active(device_id, not row["active"])
