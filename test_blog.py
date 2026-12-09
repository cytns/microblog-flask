import sqlite3
import tempfile
import unittest
from pathlib import Path

from werkzeug.security import check_password_hash

from app import app, get_db
from backup import copy_database


class BlogTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.addCleanup(app.config.update, DATA_DIR=app.config["DATA_DIR"])
        app.config["DATA_DIR"] = self.folder
        self.cli = app.test_cli_runner()
        self.assertEqual(self.cli.invoke(args=["init-db"]).exit_code, 0)
        self.password = "example-test-password"
        self.assertEqual(self.add_author().exit_code, 0)
        self.client = app.test_client()

    def add_author(self):
        return self.cli.invoke(args=["add-author", "student"],
                               input=self.password + "\n" + self.password + "\n")

    def publish(self, body, password=None):
        data = {"login": "student", "password": self.password if password is None else password,
                "body": body}
        return self.client.post("/posts", data=data, follow_redirects=True)

    def test_guest_reads_and_author_writes(self):
        self.assertIn("Пока нет записей", self.client.get("/").text)
        self.assertEqual(self.publish("Первая запись").status_code, 200)
        page = self.publish("Вторая запись").text
        self.assertLess(page.index("Вторая запись"), page.index("Первая запись"))
        self.assertIn("student", page)

    def test_wrong_password(self):
        self.assertEqual(self.publish("Черновик", "wrong").status_code, 403)
        self.assertNotIn("Черновик", self.client.get("/").text)

    def test_text_length(self):
        for body in ["   ", "я" * 501]:
            self.assertEqual(self.publish(body).status_code, 400)
        self.assertEqual(self.publish("я" * 500).status_code, 200)

    def test_unique_login_and_hash(self):
        self.assertNotEqual(self.add_author().exit_code, 0)
        with app.app_context():
            rows = get_db().execute("SELECT password_hash FROM authors").fetchall()
            self.assertEqual(len(rows), 1)
            self.assertNotEqual(rows[0][0], self.password)
            self.assertTrue(check_password_hash(rows[0][0], self.password))

    def test_post_needs_author(self):
        with app.app_context(), self.assertRaises(sqlite3.IntegrityError):
            get_db().execute("INSERT INTO posts (author_id, body) VALUES (?, ?)", (99, "Текст"))

    def test_backup_and_restore(self):
        self.publish("Запись до копирования")
        source = self.folder / "blog.db"
        backup = self.folder / "backup.db"
        copy_database(source, backup)
        self.publish("Запись после копирования")
        with self.assertRaises(FileExistsError):
            copy_database(source, backup)
        restored = self.folder / "restored"
        restored.mkdir()
        copy_database(backup, restored / "blog.db")
        app.config["DATA_DIR"] = restored
        page = self.client.get("/").text
        self.assertIn("Запись до копирования", page)
        self.assertNotIn("Запись после копирования", page)
        self.assertEqual(self.publish("Новая запись в копии").status_code, 200)
