from abc import ABC, abstractmethod
from common import required


class Alert(ABC):
    def __init__(self, subject):
        self.subject = subject

    @property
    def subject(self):
        return self._subject

    @subject.setter
    def subject(self, value):
        self._subject = required(value, "Bildirim konusu")

    @abstractmethod
    def message(self):
        pass


class GoalReachedAlert(Alert):
    label = "Hedef"

    def message(self):
        return f"“{self.subject}” hedefine ulaştınız."


class DeviceRegisteredAlert(Alert):
    label = "Cihaz"

    def message(self):
        return f"“{self.subject}” cihazı kaydedildi."


class DevicePausedAlert(Alert):
    label = "Durum"

    def message(self):
        return f"“{self.subject}” cihazı duraklatıldı."
class HighPulseAlert(Alert):
    label = "Nabız"

    def message(self):
        return f"Nabız çok yüksek: {self.subject} atım/dk."


class LowPulseAlert(Alert):
    label = "Nabız"

    def message(self):
        return f"Nabız çok düşük: {self.subject} atım/dk."


ALERT_TYPES = {
    "goal_reached": GoalReachedAlert,
    "device_registered": DeviceRegisteredAlert,
    "device_paused": DevicePausedAlert,
    "pulse_high": HighPulseAlert,
    "pulse_low": LowPulseAlert,
}