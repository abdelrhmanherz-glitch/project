from alert.repository import AlertRepository
from alert.pulse import PulseAlertChecker
from alert.service import AlertService
from common import DomainError
from device.repository import DeviceRepository
from device.service import DeviceService
from goal.repository import GoalRepository
from goal.service import GoalService
from measurement.repository import MeasurementRepository
from measurement.service import MeasurementService


class HealthApp:
    def __init__(self, connection):
        self.connection = connection
        self.devices = DeviceService(DeviceRepository(connection))
        self.measurements = MeasurementService(MeasurementRepository(connection), self.devices)
        self.goals = GoalService(GoalRepository(connection), self.measurements.repository)
        self.alerts = AlertService(AlertRepository(connection))
        self.pulse_checker = PulseAlertChecker(self.alerts)

    def initialize(self):
        self.devices.repository.create_table()
        self.measurements.repository.create_table()
        self.goals.repository.create_table()
        self.alerts.repository.create_table()

    def register(self, kind, name, serial):
        if serial.strip().upper() == "DEMO-001":
            raise DomainError("DEMO-001 seri numarası örnek veriye ayrılmıştır.")
        device_id = self.devices.register(kind, name, serial)
        self.alerts.publish("device_registered", name)
        return device_id

    def toggle_device(self, device_id):
        row = self.devices.require(device_id)
        self.devices.toggle(device_id)
        if row["active"]:
            self.alerts.publish("device_paused", row["name"])

    def create_goal(self, kind, name, target, day):
        goal_id = self.goals.create(kind, name, target)
        self.evaluate(day)
        return goal_id

    def record(self, device_id, metric, value, recorded_at):
        measurement_id, day = self.measurements.record(device_id, metric, value, recorded_at)
        if metric == "pulse":
            self.pulse_checker.check(float(value), day)
        self.evaluate(day)
        return measurement_id
    def evaluate(self, day):
        for row, _, reached in self.goals.statuses(day, active_only=True):
            if reached:
                self.alerts.publish("goal_reached", row["name"], f"goal:{row['id']}:{day}")

    def load_demo(self, day):
        from alert import demo as alert_demo
        from device import demo as device_demo
        from goal import demo as goal_demo
        from measurement import demo as measurement_demo

        self.connection.execute("""
            CREATE TABLE IF NOT EXISTS demo_runs (day TEXT PRIMARY KEY)
        """)
        inserted = self.connection.execute(
            "INSERT INTO demo_runs(day) VALUES (?) ON CONFLICT(day) DO NOTHING", (day,)
        )
        if inserted.rowcount:
            demo_device = next(
                (row for row in self.devices.repository.list() if row["serial"] == "DEMO-001"),
                None,
            )
            if demo_device is None:
                device_id = device_demo.run(self.devices)
                self.alerts.publish("device_registered", "Demo Akıllı Saat")
                goal_demo.run(self.goals)
            else:
                if not demo_device["active"]:
                    raise DomainError("Örnek veriyi yüklemek için Demo Akıllı Saat cihazını etkinleştirin.")
                device_id = demo_device["id"]
            measurement_demo.run(self, device_id, day)
        return alert_demo.run(self.alerts)
