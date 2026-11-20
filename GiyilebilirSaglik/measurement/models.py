from abc import ABC, abstractmethod
from math import isfinite
from common import DomainError


class Measurement(ABC):
    def __init__(self, value):
        self.value = value

    @property
    def value(self):
        return self._value

    @value.setter
    def value(self, value):
        try:
            number = float(value)
        except (TypeError, ValueError) as error:
            raise DomainError("Ölçüm değeri sayı olmalıdır.") from error
        if not isfinite(number) or not self.valid(number):
            raise DomainError(f"{self.label} için geçersiz değer.")
        self._value = number

    @abstractmethod
    def valid(self, value):
        pass

    @classmethod
    def display(cls, value):
        return f"{value:g} {cls.unit}"


class StepMeasurement(Measurement):
    label = "Adım"
    unit = "adım"

    def valid(self, value):
        return value >= 0 and value.is_integer() and value <= 1_000_000


class PulseMeasurement(Measurement):
    label = "Nabız"
    unit = "atım/dk"

    def valid(self, value):
        return 0 < value <= 400


class SleepMeasurement(Measurement):
    label = "Uyku"
    unit = "saat"

    def valid(self, value):
        return 0 <= value <= 24


MEASUREMENT_TYPES = {
    "steps": StepMeasurement,
    "pulse": PulseMeasurement,
    "sleep": SleepMeasurement,
}
