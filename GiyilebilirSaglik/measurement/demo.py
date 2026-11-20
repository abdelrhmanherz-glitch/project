def run(app, device_id, day):
    for metric, value, time in (
        ("sleep", 7.5, "07:30"),
        ("pulse", 72, "09:00"),
        ("steps", 3200, "11:30"),
        ("pulse", 80, "12:00"),
        ("steps", 5000, "16:45"),
    ):
        app.record(device_id, metric, value, f"{day}T{time}")
