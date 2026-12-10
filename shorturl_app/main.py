import os
import secrets
import sqlite3
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import RedirectResponse
from pydantic import BaseModel

# Отдельный файл базы, чтобы том shorturl_data не смешивался с задачами.
DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "shorturl.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS links (
                short_id TEXT PRIMARY KEY,
                url TEXT NOT NULL
            )
            """
        )


init_db()

app = FastAPI(title="Short URL Service")


class ShortenRequest(BaseModel):
    url: str


def make_short_id() -> str:
    # 6 байт дают короткую строку из букв и цифр. Коллизию проверяем в цикле.
    return secrets.token_urlsafe(6)


@app.post("/shorten", status_code=201)
def shorten(body: ShortenRequest, request: Request):
    url = body.url.strip()
    if not url.startswith("http://") and not url.startswith("https://"):
        raise HTTPException(status_code=400, detail="URL должен начинаться с http:// или https://")

    with get_connection() as connection:
        for _ in range(5):
            short_id = make_short_id()
            existing = connection.execute(
                "SELECT short_id FROM links WHERE short_id = ?",
                (short_id,),
            ).fetchone()
            if existing is None:
                connection.execute(
                    "INSERT INTO links (short_id, url) VALUES (?, ?)",
                    (short_id, url),
                )
                break
        else:
            raise HTTPException(status_code=500, detail="Не удалось создать короткую ссылку")

    short_url = str(request.base_url).rstrip("/") + "/" + short_id
    return {"short_id": short_id, "short_url": short_url, "url": url}


@app.get("/stats/{short_id}")
def stats(short_id: str):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT short_id, url FROM links WHERE short_id = ?",
            (short_id,),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Ссылка не найдена")
    return {"short_id": row["short_id"], "url": row["url"]}


@app.get("/{short_id}")
def redirect(short_id: str):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT url FROM links WHERE short_id = ?",
            (short_id,),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Ссылка не найдена")
    return RedirectResponse(url=row["url"], status_code=302)
