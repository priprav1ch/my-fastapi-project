# my-fastapi-project

Два сервиса на FastAPI. Данные в SQLite.

- `todo_app` — задачи: создать, посмотреть, изменить, удалить.
- `shorturl_app` — короткая ссылка, переход по ней и просмотр исходного URL.

Документация: `/docs`.

## Локально

```bash
cd todo_app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

Второй терминал:

```bash
cd shorturl_app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --reload --port 8001
```

- http://127.0.0.1:8000/docs
- http://127.0.0.1:8001/docs

## Docker

Из корня проекта:

```bash
docker build -t todo-service:latest todo_app/
docker build -t shorturl-service:latest shorturl_app/

docker volume create todo_data
docker volume create shorturl_data

docker run -d --name todo-service -p 8000:80 -v todo_data:/app/data todo-service:latest
docker run -d --name shorturl-service -p 8001:80 -v shorturl_data:/app/data shorturl-service:latest
```

База лежит в томе `/app/data`, после `docker restart` данные остаются.

Остановка:

```bash
docker rm -f todo-service shorturl-service
```
