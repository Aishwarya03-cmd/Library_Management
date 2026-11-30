
from contextlib import asynccontextmanager
from pathlib import Path
import sqlite3

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE = Path(__file__).resolve().parent
DB = BASE / "library.db"


def connect():
    con = sqlite3.connect(DB)
    con.row_factory = sqlite3.Row
    return con


def init_db():
    with connect() as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            category TEXT NOT NULL,
            isbn TEXT UNIQUE,
            total_copies INTEGER NOT NULL,
            available_copies INTEGER NOT NULL
        )
        """)

        count = con.execute(
            "SELECT COUNT(*) FROM books"
        ).fetchone()[0]

        if count == 0:
            con.executemany("""
                INSERT INTO books
                (title, author, category, isbn,
                 total_copies, available_copies)
                VALUES (?, ?, ?, ?, ?, ?)
            """, [
                ("Atomic Habits", "James Clear",
                 "Self Development", "9780735211292", 5, 3),
                ("Clean Code", "Robert C. Martin",
                 "Technology", "9780132350884", 6, 4),
                ("The Alchemist", "Paulo Coelho",
                 "Fiction", "9780061122415", 8, 7),
                ("Deep Work", "Cal Newport",
                 "Productivity", "9781455586691", 3, 1)
            ])


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(
    title="Library Management REST API",
    version="1.0.0",
    lifespan=lifespan
)

app.mount(
    "/static",
    StaticFiles(directory=BASE / "static"),
    name="static"
)


class BookInput(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    author: str = Field(min_length=1, max_length=120)
    category: str = Field(default="General", min_length=1)
    isbn: str | None = None
    total_copies: int = Field(default=1, ge=1)


@app.get("/")
def dashboard():
    return FileResponse(BASE / "static" / "index.html")


@app.get("/api/books")
def get_books(
    search: str = Query("", max_length=120),
    category: str = ""
):
    term = f"%{search}%"

    sql = """
    SELECT * FROM books
    WHERE title LIKE ?
    OR author LIKE ?
    OR COALESCE(isbn, '') LIKE ?
    """

    params = [term, term, term]

    if category and category != "All":
        sql += " AND category = ?"
        params.append(category)

    sql += " ORDER BY id DESC"

    with connect() as con:
        rows = con.execute(sql, params).fetchall()
        return [dict(row) for row in rows]


@app.get("/api/stats")
def get_stats():
    with connect() as con:
        row = con.execute("""
        SELECT
            COUNT(*) AS titles,
            COALESCE(SUM(total_copies), 0) AS copies,
            COALESCE(SUM(available_copies), 0) AS available,
            COALESCE(SUM(total_copies - available_copies), 0)
            AS borrowed
        FROM books
        """).fetchone()

        return dict(row)


@app.get("/api/categories")
def get_categories():
    with connect() as con:
        rows = con.execute("""
        SELECT DISTINCT category
        FROM books ORDER BY category
        """).fetchall()

        return [row["category"] for row in rows]


@app.post("/api/books", status_code=201)
def create_book(book: BookInput):
    data = book.model_dump()

    with connect() as con:
        try:
            cur = con.execute("""
            INSERT INTO books
            (title, author, category, isbn,
             total_copies, available_copies)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (
                data["title"].strip(),
                data["author"].strip(),
                data["category"].strip(),
                data["isbn"],
                data["total_copies"],
                data["total_copies"]
            ))

        except sqlite3.IntegrityError:
            raise HTTPException(
                status_code=409,
                detail="ISBN already exists."
            )

        row = con.execute(
            "SELECT * FROM books WHERE id = ?",
            (cur.lastrowid,)
        ).fetchone()

        return dict(row)


@app.put("/api/books/{book_id}")
def update_book(book_id: int, book: BookInput):
    data = book.model_dump()

    with connect() as con:
        old = con.execute(
            "SELECT * FROM books WHERE id = ?",
            (book_id,)
        ).fetchone()

        if old is None:
            raise HTTPException(404, "Book not found.")

        borrowed = old["total_copies"] - old["available_copies"]

        if data["total_copies"] < borrowed:
            raise HTTPException(
                400,
                "Total copies cannot be less than borrowed copies."
            )

        try:
            con.execute("""
            UPDATE books
            SET title=?, author=?, category=?, isbn=?,
                total_copies=?, available_copies=?
            WHERE id=?
            """, (
                data["title"].strip(),
                data["author"].strip(),
                data["category"].strip(),
                data["isbn"],
                data["total_copies"],
                data["total_copies"] - borrowed,
                book_id
            ))

        except sqlite3.IntegrityError:
            raise HTTPException(409, "ISBN already exists.")

        return dict(con.execute(
            "SELECT * FROM books WHERE id=?",
            (book_id,)
        ).fetchone())


@app.post("/api/books/{book_id}/borrow")
def borrow_book(book_id: int):
    with connect() as con:
        book = con.execute(
            "SELECT * FROM books WHERE id=?",
            (book_id,)
        ).fetchone()

        if book is None:
            raise HTTPException(404, "Book not found.")

        if book["available_copies"] < 1:
            raise HTTPException(400, "No copies available.")

        con.execute("""
        UPDATE books
        SET available_copies = available_copies - 1
        WHERE id = ?
        """, (book_id,))

        return dict(con.execute(
            "SELECT * FROM books WHERE id=?",
            (book_id,)
        ).fetchone())


@app.post("/api/books/{book_id}/return")
def return_book(book_id: int):
    with connect() as con:
        book = con.execute(
            "SELECT * FROM books WHERE id=?",
            (book_id,)
        ).fetchone()

        if book is None:
            raise HTTPException(404, "Book not found.")

        if book["available_copies"] >= book["total_copies"]:
            raise HTTPException(400, "All copies are already returned.")

        con.execute("""
        UPDATE books
        SET available_copies = available_copies + 1
        WHERE id = ?
        """, (book_id,))

        return dict(con.execute(
            "SELECT * FROM books WHERE id=?",
            (book_id,)
        ).fetchone())


@app.delete("/api/books/{book_id}")
def delete_book(book_id: int):
    with connect() as con:
        book = con.execute(
            "SELECT * FROM books WHERE id=?",
            (book_id,)
        ).fetchone()

        if book is None:
            raise HTTPException(404, "Book not found.")

        if book["available_copies"] != book["total_copies"]:
            raise HTTPException(
                400,
                "Return all borrowed copies before deleting."
            )

        con.execute(
            "DELETE FROM books WHERE id=?",
            (book_id,)
        )

        return {"message": "Book deleted successfully."}
