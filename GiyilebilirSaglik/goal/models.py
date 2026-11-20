from abc import ABC, abstractmethod
from common import DomainError
from measurement.models import MEASUREMENT_TYPES


class Goal(ABC):
    def __init__(self, target):
        self.target = target

    @property
    def target(self):
        return self._target

    @target.setter
    def target(self, value):
        amount = MEASUREMENT_TYPES[self.metric](value).value
        if amount <= 0:
            raise DomainError("Hedef sıfırdan büyük olmalıdır.")
        self._target = amount

    @abstractmethod
    def progress(self, values):
        pass

    def reached(self, values):
        return bool(values) and self.progress(values) >= self.target


class StepGoal(Goal):
    metric = "steps"
    label = "Günlük adım toplamı"

    def progress(self, values):
        return sum(values)


class SleepGoal(Goal):
    metric = "sleep"
    label = "Günlük uyku süresi"

    def progress(self, values):
        return max(values, default=0)


class PulseTrackingGoal(Goal):
    metric = "pulse"
    label = "Günlük nabız ölçümü sayısı"

    @Goal.target.setter
    def target(self, value):
        count = MEASUREMENT_TYPES["steps"](value).value
        if count <= 0:
            raise DomainError("Ölçüm sayısı sıfırdan büyük olmalıdır.")
        self._target = count

    def progress(self, values):
        return len(values)


GOAL_TYPES = {"steps": StepGoal, "sleep": SleepGoal, "pulse": PulseTrackingGoal}
