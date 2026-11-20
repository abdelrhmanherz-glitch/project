from datetime import datetime
from common import DomainError
from .models import ALERT_TYPES


class AlertService:
    def __init__(self, repository):
        self.repository = repository

    def publish(self, kind, subject, event_key=None):
        alert = ALERT_TYPES[kind](subject)
        self.repository.add(
            kind, alert.message(), datetime.now().isoformat(timespec="seconds"), event_key
        )

    def mark_read(self, alert_id):
        if not self.repository.mark_read(alert_id):
            raise DomainError("Bildirim bulunamadı.")
