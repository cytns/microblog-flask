import os
import sqlite3
from pathlib import Path

import click
from flask import Flask, g, redirect, render_template, request, url_for
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.config["DATA_DIR"] = Path(os.environ.get("BLOG_DIR", app.instance_path))
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024


def get_db():
    if "db" not in g:
        path = app.config["DATA_DIR"] / "blog.db"
        # Базу создаём отдельно командой init-db
        g.db = sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@app.cli.command("init-db")
def init_db():
    folder = app.config["DATA_DIR"]
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    (folder / "blog.db").touch(mode=0o600, exist_ok=True)
    sql = Path(__file__).with_name("schema.sql").read_text(encoding="utf-8")
    get_db().executescript(sql)
    click.echo("База готова")


@app.cli.command("add-author")
@click.argument("login")
@click.password_option(prompt="Пароль", confirmation_prompt="Повтори пароль")
def add_author(login, password):
    login = login.strip()
    if not 1 <= len(login) <= 40 or len(password) < 8:
        raise click.ClickException("Логин от 1 до 40 символов, пароль от 8")
    db = get_db()
    try:
        db.execute("INSERT INTO authors (login, password_hash) VALUES (?, ?)",
                   (login, generate_password_hash(password)))
        db.commit()
    except sqlite3.IntegrityError:
        raise click.ClickException("Такой автор уже есть") from None
    click.echo("Автор добавлен")


def feed(error="", code=200, body="", login=""):
    posts = get_db().execute("""
        SELECT posts.body, posts.created_at, authors.login
        FROM posts JOIN authors ON authors.id = posts.author_id
        ORDER BY posts.id DESC
    """).fetchall()
    return render_template("index.html", posts=posts, error=error,
                           body=body, login=login), code


@app.get("/")
def index():
    return feed()


@app.post("/posts")
def publish():
    login = request.form.get("login", "").strip()
    password = request.form.get("password", "")
    body = request.form.get("body", "").strip()
    if not 1 <= len(body) <= 500:
        return feed("В записи должно быть от 1 до 500 символов", 400, body, login)

    db = get_db()
    author = db.execute("SELECT id, password_hash FROM authors WHERE login = ?",
                        (login,)).fetchone()
    if author is None or not check_password_hash(author["password_hash"], password):
        return feed("Проверь логин и пароль", 403, body, login)

    db.execute("INSERT INTO posts (author_id, body) VALUES (?, ?)", (author["id"], body))
    db.commit()
    return redirect(url_for("index"))
