# Микроблог

Учебный проект на Flask и SQLite для практики ПМ.11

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
