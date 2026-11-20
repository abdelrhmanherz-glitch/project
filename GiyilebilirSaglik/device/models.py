from abc import ABC, abstractmethod
from common import required


class Device(ABC):
    def __init__(self, name, serial):
        self.name = name
        self.serial = required(serial, "Seri numarası", 32).upper()

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = required(value, "Cihaz adı")

    @abstractmethod
    def supported_metrics(self):
        pass


class SmartWatch(Device):
    label = "Akıllı saat"

    def supported_metrics(self):
        return ("steps", "pulse", "sleep")


class FitnessBand(Device):
    label = "Akıllı bileklik"

    def supported_metrics(self):
        return ("steps", "sleep")


class ChestStrap(Device):
    label = "Göğüs bandı"

    def supported_metrics(self):
        return ("pulse",)


DEVICE_TYPES = {"watch": SmartWatch, "band": FitnessBand, "strap": ChestStrap}
