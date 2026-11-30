from datetime import datetime
from common import DomainError
from .models import MEASUREMENT_TYPES
from .validation import validate_measurement


class MeasurementService:
    def __init__(self, repository, devices):
        self.repository = repository
        self.devices = devices

    def record(self, device_id, metric, value, recorded_at):
        measurement_type = MEASUREMENT_TYPES.get(metric)
        if measurement_type is None:
            raise DomainError("Geçerli bir ölçüm türü seçin.")
        #(geçersizse DomainError).
        value = validate_measurement(metric, value)
        measurement = measurement_type(value)
        self.devices.verify_metric(device_id, metric)
        try:
            timestamp = datetime.fromisoformat(recorded_at)
        except ValueError as error:
            raise DomainError("Ölçüm tarihi ve saati geçersiz.") from error
        if timestamp.tzinfo is not None:
            raise DomainError("Ölçüm zamanını yerel saatle girin.")
        return self.repository.add(
            device_id, metric, measurement.value, timestamp.isoformat(timespec="seconds")
        ), timestamp.date().isoformat()
