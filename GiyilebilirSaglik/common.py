from contextlib import contextmanager
import sqlite3


class DomainError(ValueError):
    pass


class Database:
    def __init__(self, path):
        self.path = path

    @contextmanager
    def session(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        try:
            with connection:
                yield connection
        finally:
            connection.close()


def required(value, label, maximum=80):
    value = value.strip()
    if not value or len(value) > maximum:
        raise DomainError(f"{label} 1–{maximum} karakter olmalıdır.")
    return value
