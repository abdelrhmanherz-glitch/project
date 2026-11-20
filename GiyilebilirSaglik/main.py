from argparse import ArgumentParser
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
from wsgiref.simple_server import make_server
from app import HealthApp
from common import Database
from web import Dashboard


def main():
    parser = ArgumentParser(description="Giyilebilir Sağlık Takip Sistemi")
    parser.add_argument("--demo", action="store_true", help="Geçici veritabanı ile terminal demosu")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    if args.demo:
        with TemporaryDirectory() as folder:
            with Database(Path(folder) / "demo.sqlite3").session() as connection:
                app = HealthApp(connection)
                app.initialize()
                day = date.today().isoformat()
                notices = app.load_demo(day)
                print(f"Giyilebilir Sağlık Takip Sistemi | {day}")
                for goal, progress, reached in app.goals.statuses(day):
                    print(f"{goal['name']}: {progress:g}/{goal['target']:g} " +
                          ("— Tamamlandı" if reached else "— Devam ediyor"))
                for notice in notices:
                    print(notice)
        return

    db = Database(Path(__file__).with_name("health.sqlite3"))
    with db.session() as connection:
        HealthApp(connection).initialize()
    with make_server("127.0.0.1", args.port, Dashboard(db)) as server:
        print(f"Panel: http://127.0.0.1:{server.server_port}  |  Durdurmak için Ctrl+C", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
