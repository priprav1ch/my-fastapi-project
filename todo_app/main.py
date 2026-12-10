import os
import sqlite3
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# База лежит в отдельной папке. В контейнере это /app/data — туда монтируется том.
DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = DATA_DIR / "todo.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                completed INTEGER NOT NULL DEFAULT 0
            )
            """
        )


init_db()

app = FastAPI(title="ToDo Service")


class ItemCreate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False


class ItemUpdate(BaseModel):
    title: str
    description: Optional[str] = None
    completed: bool = False


def row_to_item(row: sqlite3.Row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "description": row["description"],
        "completed": bool(row["completed"]),
    }


@app.post("/items", status_code=201)
def create_item(item: ItemCreate):
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO items (title, description, completed) VALUES (?, ?, ?)",
            (item.title, item.description, int(item.completed)),
        )
        item_id = cursor.lastrowid
        row = connection.execute(
            "SELECT id, title, description, completed FROM items WHERE id = ?",
            (item_id,),
        ).fetchone()
    return row_to_item(row)


@app.get("/items")
def list_items():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT id, title, description, completed FROM items ORDER BY id"
        ).fetchall()
    return [row_to_item(row) for row in rows]


@app.get("/items/{item_id}")
def get_item(item_id: int):
    with get_connection() as connection:
        row = connection.execute(
            "SELECT id, title, description, completed FROM items WHERE id = ?",
            (item_id,),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    return row_to_item(row)


@app.put("/items/{item_id}")
def update_item(item_id: int, item: ItemUpdate):
    with get_connection() as connection:
        cursor = connection.execute(
            """
            UPDATE items
            SET title = ?, description = ?, completed = ?
            WHERE id = ?
            """,
            (item.title, item.description, int(item.completed), item_id),
        )
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Задача не найдена")
        row = connection.execute(
            "SELECT id, title, description, completed FROM items WHERE id = ?",
            (item_id,),
        ).fetchone()
    return row_to_item(row)


@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    with get_connection() as connection:
        cursor = connection.execute("DELETE FROM items WHERE id = ?", (item_id,))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Задача не найдена")
    return {"message": "Задача удалена"}
