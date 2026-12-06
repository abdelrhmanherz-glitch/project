from datetime import date, datetime, timedelta
from html import escape
from pathlib import Path
from urllib.parse import parse_qs, urlencode

from alert.models import ALERT_TYPES
from app import HealthApp
from common import DomainError
from device.models import DEVICE_TYPES
from goal.models import GOAL_TYPES
from measurement.export import export_day
from measurement.history import MeasurementHistory
from measurement.importer import import_csv
from measurement.monthly import MonthlyReportBuilder
from measurement.records import RecordsBook
from measurement.report import WeeklyReportBuilder
from measurement.sleep import SleepCoach
from measurement.streaks import StreakFinder
from measurement.trends import WeeklyTrend, trend_line
from measurement.zones import PulseZoneAnalyzer, zone_text
from measurement.models import MEASUREMENT_TYPES


def safe(value):
    return escape(str(value), quote=True)


def options(entries):
    return "".join(f'<option value="{safe(key)}">{safe(label)}</option>' for key, label in entries)


def form(action, fields, caption, day):
    return (
        f'<form method="post" action="/{action}"><input type="hidden" name="day" value="{day}">'
        f'{fields}<button>{safe(caption)}</button></form>'
    )


def panel(identifier, title, body):
    return f'<section class="panel" id="{identifier}"><h2>{title}</h2>{body}</section>'


def table(headers, rows):
    headings = "".join(f'<th scope="col">{header}</th>' for header in headers)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    if not body:
        body = f'<tr><td colspan="{len(headers)}" class="empty">Henüz kayıt yok.</td></tr>'
    return f'<div class="scroll"><table><thead><tr>{headings}</tr></thead><tbody>{body}</tbody></table></div>'


def weekly_panel(repository, day):
    summaries = MeasurementHistory(repository).week(date.fromisoformat(day))
    maximum = max(1, *(entry.steps or 0 for entry in summaries))
    bars = []
    rows = []
    for entry in summaries:
        label = entry.day.strftime("%d.%m")
        amount = "—" if entry.steps is None else f"{entry.steps:g}"
        size = round((entry.steps or 0) / maximum * 100)
        bars.append(f'<li><span>{amount}</span><div class="track"><i style="height:{size}%"></i>'
                    f'</div><time>{label}</time></li>')
        pulse = "—" if entry.pulse is None else f"{entry.pulse:.1f}"
        sleep = "—" if entry.sleep is None else f"{entry.sleep:g}"
        rows.append((label, amount, pulse, sleep))
    chart = '<ol class="chart" aria-label="Günlük adım grafiği">' + "".join(bars) + "</ol>"
    details = table(("Tarih", "Adım", "Ort. nabız (atım/dk)", "Uyku (saat)"), rows)
    report = WeeklyReportBuilder(repository).build(date.fromisoformat(day))
    summary = f"<p>{escape(report.text())}</p>"
    return panel("hafta", "Son 7 gün", summary + chart + details)


def reports_panel(app, day):
    repository = app.measurements.repository
    when = date.fromisoformat(day)
    lines = [MonthlyReportBuilder(repository).build(when).text()]
    for result in WeeklyTrend(repository).compare(when):
        lines.append(trend_line(result))
    week_start = (when - timedelta(days=6)).isoformat()
    lines.append(zone_text(PulseZoneAnalyzer(repository).analyze(week_start, day)))
    sleep_report = SleepCoach(repository).weekly(when)
    lines.append(sleep_report.text())
    if sleep_report.advice():
        lines.append(sleep_report.advice())
    step_goals = [row for row in app.goals.repository.list(active_only=True) if row["kind"] == "steps"]
    if step_goals:
        lines.append(StreakFinder(repository).steps(step_goals[0]["target"], when).text())
    lines.append(RecordsBook(repository).collect(when).text())
    items = "".join(f"<li>{escape(line)}</li>" for line in lines)
    return panel("raporlar", "Raporlar", f"<ul>{items}</ul>")



def render(app, day, message="", failed=False, metric="", unread_only=False, device_filter=""):
    devices = app.devices.repository.list()
    readings = list(reversed(app.measurements.repository.between(day, day)))
    device_options = {str(row["id"]): row["name"] for row in devices}
    if device_filter not in device_options:
        device_filter = ""
    if device_filter:
        readings = [row for row in readings if str(row["device_id"]) == device_filter]
    if metric in MEASUREMENT_TYPES:
        readings = [row for row in readings if row["metric"] == metric]
    weekly = weekly_panel(app.measurements.repository, day)
    reports = reports_panel(app, day)
    statuses = list(app.goals.statuses(day))
    alerts = app.alerts.repository.list()
    active_devices = [row for row in devices if row["active"]]
    card_data = (
        ("Aktif cihaz", len(active_devices)),
        ("Günlük ölçüm", len(readings)),
        ("Tamamlanan aktif hedef", sum(bool(row["active"] and reached) for row, _, reached in statuses)),
        ("Okunmamış bildirim", sum(not row["is_read"] for row in alerts)),
    )
    cards = "".join(f'<article><span>{label}</span><strong>{value}</strong></article>'
                    for label, value in card_data)
    device_types = options((key, model.label) for key, model in DEVICE_TYPES.items())
    metrics = options((key, model.label) for key, model in MEASUREMENT_TYPES.items())
    goal_types = options((key, model.label) for key, model in GOAL_TYPES.items())
    choices = options((row["id"], row["name"]) for row in active_devices)

    new_device = form("device", f"""
        <label>Tür<select name="kind">{device_types}</select></label>
        <label>Ad<input name="name" maxlength="80" required></label>
        <label>Seri numarası<input name="serial" maxlength="32" required></label>
        """, "Cihaz ekle", day)
    device_rows = []
    for row in devices:
        change = form("toggle", f'<input type="hidden" name="id" value="{row["id"]}">',
                      "Duraklat" if row["active"] else "Etkinleştir", day)
        device_rows.append((safe(row["name"]), DEVICE_TYPES[row["kind"]].label,
                            safe(row["serial"]), "Aktif" if row["active"] else "Pasif", change))
    device_panel = panel("cihazlar", "Cihazlar", new_device +
                         table(("Ad", "Tür", "Seri", "Durum", "İşlem"), device_rows))

    default_time = datetime.now().strftime("%H:%M")
    new_reading = form("measurement", f"""
        <label>Cihaz<select name="device_id" required>{choices}</select></label>
        <label>Ölçüm<select name="metric">{metrics}</select></label>
        <label>Değer<input name="value" type="number" step="any" required></label>
        <label>Saat<input name="time" type="time" value="{default_time}" required></label>
        """, "Ölçüm kaydet", day) if choices else '<p>Ölçüm eklemek için bir cihazı etkinleştirin.</p>'
    reading_rows = []
    for row in readings:
        model = MEASUREMENT_TYPES[row["metric"]]
        reading_rows.append((safe(row["device_name"]), model.label,
                             model.display(row["value"]), safe(row["recorded_at"][11:16])))
    filter_options = ['<option value="">Tüm ölçümler</option>']
    for key, model in MEASUREMENT_TYPES.items():
        selected = " selected" if key == metric else ""
        filter_options.append(f'<option value="{key}"{selected}>{model.label}</option>')
    device_filter_options = ['<option value="">Tüm cihazlar</option>']
    for key, name in device_options.items():
        selected = " selected" if key == device_filter else ""
        device_filter_options.append(f'<option value="{key}"{selected}>{safe(name)}</option>')
    alerts_query = '<input type="hidden" name="alerts" value="unread">' if unread_only else ""
    measurement_filter = f"""
        <form method="get" action="/#olcumler">
            <input type="hidden" name="day" value="{day}">
            {alerts_query}
            <label>Cihaz
                <select name="device_filter">{"".join(device_filter_options)}</select>
            </label>
            <label>Ölçüm türü
                <select name="metric">{"".join(filter_options)}</select>
            </label>
            <button>Filtrele</button>
        </form>
    """
    import_form = form("import", f"""
        <label>Cihaz<select name="device_id" required>{choices}</select></label>
        <label>CSV metni<textarea name="csv" rows="4" required></textarea></label>
        """, "CSV içe aktar", day) if choices else ""
    reading_panel = panel("olcumler", "Ölçümler", new_reading + measurement_filter + f'<p><a class="export" href="/export.csv?day={day}">Günlük ölçümleri CSV indir</a></p>' +
                          import_form + table(("Cihaz", "Tür", "Değer", "Saat"), reading_rows))

    new_goal = form("goal", f"""
        <label>Tür<select name="kind">{goal_types}</select></label>
        <label>Ad<input name="name" maxlength="80" required></label>
        <label>Hedef değer<input name="target" type="number" step="any" required></label>
        """, "Hedef oluştur", day)
    goal_rows = []
    for row, progress, reached in statuses:
        target = row["target"]
        percentage = min(100, round(progress / target * 100))
        bar = f'<progress max="100" value="{percentage}" aria-label="İlerleme"></progress>'
        archive = form("archive", f'<input type="hidden" name="id" value="{row["id"]}">',
                       "Arşivle", day) if row["active"] else "Arşivlendi"
        goal_rows.append((safe(row["name"]), GOAL_TYPES[row["kind"]].label,
                          f'{progress:g} / {target:g} {bar}',
                          "Tamamlandı" if reached else "Devam ediyor", archive))
    goal_panel = panel("hedefler", "Hedefler", new_goal +
                       table(("Ad", "Tür", "İlerleme", "Durum", "İşlem"), goal_rows))

    alert_rows = []
    for row in alerts:
        if unread_only and row["is_read"]:
            continue
        read = form("read", f'<input type="hidden" name="id" value="{row["id"]}">',
                    "Okundu işaretle", day) if not row["is_read"] else "Okundu"
        alert_rows.append((ALERT_TYPES[row["kind"]].label, safe(row["message"]),
                           safe(row["created_at"].replace("T", " ")), read))
    read_all_button = ""
    if any(not row["is_read"] for row in alerts):
        read_all_button = form("read-all", "", "Tümünü okundu işaretle", day)
    filter_links = []
    for label, only_unread in (("Tümü", False), ("Okunmamış", True)):
        params = {"day": day, "metric": metric, "device_filter": device_filter}
        if only_unread:
            params["alerts"] = "unread"
        href = safe("/?" + urlencode(params) + "#bildirimler")
        current = ' aria-current="true"' if only_unread == unread_only else ""
        filter_links.append(f'<a class="export" href="{href}"{current}>{label}</a>')
    alert_filter = "<p>" + " · ".join(filter_links) + "</p>"
    alert_panel = panel(
        "bildirimler", "Bildirimler",
        alert_filter + read_all_button + table(("Tür", "Mesaj", "Zaman", "Durum"), alert_rows),
    )

    demo = form("demo", "", "Örnek veri yükle", day)
    notice = f'<p role="status" class="notice {"error" if failed else ""}">{safe(message)}</p>' if message else ""
    return f"""<!doctype html>
<html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Giyilebilir Sağlık Takip Sistemi</title><link rel="stylesheet" href="/style.css"></head>
<body><header><div class="wrap bar"><a class="brand" href="/">Sağlık Takip</a>
<nav aria-label="Bölümler"><a href="#cihazlar">Cihazlar</a><a href="#olcumler">Ölçümler</a><a href="#hafta">Son 7 gün</a><a href="#raporlar">Raporlar</a>
<a href="#hedefler">Hedefler</a><a href="#bildirimler">Bildirimler</a></nav></div></header>
<main class="wrap"><div class="hero"><div><h1>Giyilebilir Sağlık<br>Takip Sistemi</h1>
<p>Cihazlarınızı, günlük ölçümlerinizi ve hedeflerinizi tek panelde takip edin.</p></div>
<div class="tools"><form method="get"><label>Takip tarihi<input type="date" name="day" value="{day}" required></label>
<button>Göster</button></form>{demo}</div></div>
{notice}<div class="cards">{cards}</div>
{weekly}{reports}{device_panel}{reading_panel}{goal_panel}{alert_panel}</main></body></html>"""


class Dashboard:
    def __init__(self, db):
        self.db = db

    def __call__(self, environ, start_response):
        path = environ["PATH_INFO"]
        method = environ["REQUEST_METHOD"]
        query = parse_qs(environ.get("QUERY_STRING", ""))
        today = date.today().isoformat()
        if method == "GET" and path == "/style.css":
            css = Path(__file__).with_name("style.css").read_text(encoding="utf-8")
            return self.reply(start_response, "200 OK", css, "text/css")
        if method == "POST":
            day = today
            origin = environ.get("HTTP_ORIGIN")
            local_origin = "http://" + environ.get("HTTP_HOST", "")
            if origin and origin != local_origin:
                return self.reply(start_response, "403 Forbidden", "Geçersiz kaynak.", "text/plain")
            try:
                length = int(environ.get("CONTENT_LENGTH") or 0)
                if not 0 <= length <= 8192:
                    return self.reply(start_response, "413 Payload Too Large", "İstek çok büyük.", "text/plain")
                fields = parse_qs(environ["wsgi.input"].read(length).decode("utf-8"), keep_blank_values=True)
                day = date.fromisoformat(fields.get("day", [today])[0]).isoformat()
                with self.db.session() as connection:
                    message = self.perform(HealthApp(connection), path, fields, day)
            except (KeyError, ValueError) as error:
                message = str(error) if isinstance(error, DomainError) else "Form bilgilerini kontrol edin."
                with self.db.session() as connection:
                    page = render(HealthApp(connection), day, message, True)
                return self.reply(start_response, "400 Bad Request", page)
            params = {"day": day, "saved": "1"}
            if message:
                params["msg"] = message
            redirect = "/?" + urlencode(params)
            start_response("303 See Other", [("Location", redirect), ("Content-Length", "0")])
            return [b""]
        if method != "GET" or path not in ("/", "/export.csv"):
            return self.reply(start_response, "404 Not Found", "Sayfa bulunamadı.", "text/plain")
        try:
            day = date.fromisoformat(query.get("day", [today])[0]).isoformat()
        except ValueError:
            day = today
        with self.db.session() as connection:
            if path == "/export.csv":
                csv = export_day(HealthApp(connection).measurements.repository, day)
                return self.reply(start_response, "200 OK", csv, "text/csv",
                                  [("Content-Disposition", f'attachment; filename="olcumler-{day}.csv"')])
            notice = query.get("msg", [""])[0] or ("İşlem tamamlandı." if "saved" in query else "")
            page = render(
                HealthApp(connection), day,
                notice,
                metric=query.get("metric", [""])[0],
                device_filter=query.get("device_filter", [""])[0],
                unread_only=query.get("alerts", [""])[0] == "unread",
            )
        return self.reply(start_response, "200 OK", page)

    @staticmethod
    def perform(app, path, fields, day):
        def field(name):
            return fields[name][0]

        message = None
        if path == "/device":
            app.register(field("kind"), field("name"), field("serial"))
        elif path == "/toggle":
            app.toggle_device(int(field("id")))
        elif path == "/measurement":
            app.record(int(field("device_id")), field("metric"), field("value"), f"{day}T{field('time')}")
        elif path == "/goal":
            app.create_goal(field("kind"), field("name"), field("target"), day)
        elif path == "/archive":
            app.goals.archive(int(field("id")))
        elif path == "/read":
            app.alerts.mark_read(int(field("id")))
        elif path == "/read-all":
            for alert in app.alerts.repository.list():
                if not alert["is_read"]:
                    app.alerts.mark_read(alert["id"])
        elif path == "/import":
            accepted, errors = import_csv(app.measurements, int(field("device_id")), field("csv"))
            message = f"{accepted} kayıt içe aktarıldı, {len(errors)} satır atlandı."
        elif path == "/demo":
            app.load_demo(day)
        else:
            raise DomainError("İşlem bulunamadı.")
        return message

    @staticmethod
    def reply(start_response, status, body, mime="text/html", extra_headers=()):
        data = body.encode("utf-8")
        start_response(status, [("Content-Type", f"{mime}; charset=utf-8"),
                                ("Content-Length", str(len(data))), *extra_headers])
        return [data]
