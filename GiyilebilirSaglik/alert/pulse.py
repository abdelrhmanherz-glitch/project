from .models import ALERT_TYPES


class PulseAlertChecker:
    # Nabız sınırları (atım/dk)
    HIGH_LIMIT = 120
    LOW_LIMIT = 50

    def __init__(self, alert_service):
        self.alert_service = alert_service

    def check(self, value, day):
        # Sınır aşıldıysa bildirim türünü seç, aşılmadıysa hiçbir şey yapma.
        if value > self.HIGH_LIMIT:
            kind = "pulse_high"
        elif value < self.LOW_LIMIT:
            kind = "pulse_low"
        else:
            return None
        # event_key aynı gün için aynı olduğundan ikinci bildirim eklenmez.
        self.alert_service.publish(kind, f"{value:g}", f"{kind}:{day}")
        return kind