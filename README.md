# Микроблог

Учебный проект на Flask и SQLite для практики ПМ.11

[Микроблог на Render](https://microblog-flask-qs43.onrender.com/)

За основу взял [микроблог на Flask](https://blog.miguelgrinberg.com/post/the-flask-mega-tutorial-part-i-hello-world) из [списка проектов](https://github.com/practical-tutorials/project-based-learning#python)

## Что храню в базе

- В authors храню логин и хеш пароля автора
- В posts храню текст, дату публикации и номер автора
- У одного автора может быть несколько записей
- Логин должен быть уникальным, длина записи от 1 до 500 символов

Читатель открывает ленту без входа. Для публикации автор вводит свой логин и пароль. Владелец базы добавляет авторов через терминал

## Запуск

В папке проекта выполни команды

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m flask --app app init-db
python -m flask --app app add-author student
python -m flask --app app run --port 5050
```

Команда add-author спросит пароль два раза. Открой http://127.0.0.1:5050

## Копия базы

В папке проекта можно сделать копию и открыть её отдельно

```sh
python backup.py instance/blog.db copy.db
mkdir -m 700 restored
python backup.py copy.db restored/blog.db
BLOG_DIR=restored python -m flask --app app run --port 5051
```

Восстановленная лента откроется по адресу http://127.0.0.1:5051
Для каждой копии укажи новое имя файла. Скрипт проверяет целостность базы и связи между таблицами

## Доступ

Приложение запускается на своём компьютере. Браузер обращается к Flask по HTTP на 127.0.0.1, а Python открывает файл SQLite напрямую. У базы нет сетевого порта

В SQLite нет отдельных учётных записей СУБД. На macOS и Linux при первом запуске папка instance создаётся с правами 700, файл blog.db с правами 600. Доступ к ним есть у владельца. Авторов микроблога можно посмотреть локально запросом `SELECT id, login FROM authors`

## Проверка

`python -m unittest -v` запускает тесты на временной базе

## Запуск на Render

На бесплатном Web Service укажи команду сборки `pip install -r requirements.txt`
В переменную DEMO_PASSWORD_HASH положи хеш пароля для учебного автора student, созданный через werkzeug.security.generate_password_hash

Команда запуска

```sh
python -m flask --app app init-db && python demo.py && gunicorn --bind "0.0.0.0:$PORT" app:app
```

При первом старте в ленте появятся две записи. На бесплатном тарифе новые записи пропадают после сна сервиса, перезапуска или деплоя
