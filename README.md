# Два микросервиса на FastAPI

В репозитории два отдельных приложения:

- `todo_app` — список задач (CRUD) с хранением в SQLite.
- `shorturl_app` — короткие ссылки: создание, редирект и просмотр исходного URL. Тоже SQLite.

У каждого сервиса есть автоматическая документация: `/docs`.

База создаётся при запуске, если файла ещё нет. В контейнере она лежит в `/app/data`, эта папка подключена именованным томом, поэтому данные остаются после перезапуска контейнера.

## Локальный запуск

Нужен Python 3.9 или новее.

ToDo:

```bash
cd todo_app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Документация: http://127.0.0.1:8000/docs

Короткие ссылки — во втором терминале, из корня проекта:

```bash
cd shorturl_app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

Документация: http://127.0.0.1:8001/docs

Файл базы появится в `todo_app/data/todo.db` и `shorturl_app/data/shorturl.db`.

Пример создания задачи:

```bash
curl -X POST http://127.0.0.1:8000/items \
  -H "Content-Type: application/json" \
  -d '{"title":"Купить хлеб","description":"В магазине"}'
```

Пример короткой ссылки:

```bash
curl -X POST http://127.0.0.1:8001/shorten \
  -H "Content-Type: application/json" \
  -d '{"url":"https://example.com"}'
```

В ответе будет `short_url`. Открытый в браузере адрес перенаправляет на исходный URL. Информация о ссылке: `GET /stats/{short_id}`.

## Запуск в Docker

Сборка образов из корня проекта:

```bash
docker build -t todo-service:latest todo_app/
docker build -t shorturl-service:latest shorturl_app/
```

Именованные тома и контейнеры:

```bash
docker volume create todo_data
docker volume create shorturl_data

docker run -d --name todo-service -p 8000:80 -v todo_data:/app/data todo-service:latest
docker run -d --name shorturl-service -p 8001:80 -v shorturl_data:/app/data shorturl-service:latest
```

Порт контейнера 80 снаружи доступен как 8000 и 8001. Проверка та же: http://127.0.0.1:8000/docs и http://127.0.0.1:8001/docs.

Чтобы убедиться, что база в томе, создай задачу или ссылку, затем:

```bash
docker restart todo-service shorturl-service
```

После старта `GET /items` и `GET /stats/{short_id}` возвращают те же данные.

Остановить контейнеры:

```bash
docker rm -f todo-service shorturl-service
```

Тома `todo_data` и `shorturl_data` при этом не удаляются.
