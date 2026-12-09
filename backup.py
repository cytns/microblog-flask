import os
import sqlite3
from argparse import ArgumentParser
from contextlib import closing
from pathlib import Path
from tempfile import NamedTemporaryFile


def copy_database(source, destination):
    # Готовую копию сохраняем под новым именем, старую базу не перезаписываем
    with NamedTemporaryFile(dir=destination.parent) as temp:
        with closing(sqlite3.connect(source.resolve().as_uri() + "?mode=ro", uri=True)) as db:
            with closing(sqlite3.connect(temp.name)) as copy:
                db.backup(copy)
                if copy.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
                    raise ValueError("Нарушена целостность базы")
                if copy.execute("PRAGMA foreign_key_check").fetchone():
                    raise ValueError("Нарушены связи таблиц")
        os.link(temp.name, destination)


if __name__ == "__main__":
    parser = ArgumentParser(description="Скопировать базу SQLite в новый файл")
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        copy_database(args.source, args.destination)
    except (OSError, sqlite3.Error, ValueError) as error:
        parser.exit(1, f"Ошибка копирования: {error}\n")
    print("Копия готова")
