def run(alert_service):
    return [row["message"] for row in alert_service.repository.list()]
