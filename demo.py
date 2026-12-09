import os

from app import app, get_db


def prepare_demo(password_hash):
    with app.app_context():
        db = get_db()
        with db:
            added = db.execute(
                "INSERT INTO authors (login, password_hash) VALUES (?, ?) "
                "ON CONFLICT(login) DO NOTHING", ("student", password_hash)
            )
            if added.rowcount:
                for text in ["Создал базу SQLite и добавил автора", "Проверил публикацию записи через форму"]:
                    db.execute("INSERT INTO posts (author_id, body) VALUES (?, ?)", (added.lastrowid, text))
            else:
                db.execute("UPDATE authors SET password_hash = ? WHERE login = 'student'", (password_hash,))


if __name__ == "__main__":
    prepare_demo(os.environ["DEMO_PASSWORD_HASH"])
