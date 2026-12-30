import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
import psycopg
from psycopg.rows import dict_row

load_dotenv(".env.local")

app = FastAPI()

def get_db():
    return psycopg.connect(os.environ["DATABASE_URL"], row_factory=dict_row) # type: ignore

def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS decks (
                id SERIAL PRIMARY KEY,
                name TEXT NOT NULL
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS cards (
                id SERIAL PRIMARY KEY,
                deck_id INTEGER NOT NULL REFERENCES decks(id) ON DELETE CASCADE,
                front TEXT NOT NULL,
                back TEXT NOT NULL,
                correct_count INTEGER NOT NULL DEFAULT 0,
                wrong_count INTEGER NOT NULL DEFAULT 0
            )
        """)

init_db()

class DeckCreate(BaseModel):
    name: str

class CardCreate(BaseModel):
    front: str
    back: str

class ReviewIn(BaseModel):
    remembered: bool


@app.get("/")
def get_web():
    return FileResponse("index.html")

@app.get("/decks")
def get_decks():
    with get_db() as conn:
        rows = conn.execute("""
            SELECT decks.id, decks.name, COUNT(cards.id) AS card_count
            FROM decks
            LEFT JOIN cards ON cards.deck_id = decks.id
            GROUP BY decks.id
            ORDER BY decks.id DESC
        """).fetchall()
    return rows

@app.post("/decks", status_code=201)
def create_deck(deck: DeckCreate):
    name = deck.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="Deck name is required")
    with get_db() as conn:
        row = conn.execute(
            "INSERT INTO decks (name) VALUES (%s) RETURNING id, name",
            (name,),
        ).fetchone()
    return row

@app.delete("/decks/{deck_id}")
def delete_deck(deck_id: int):
    with get_db() as conn:
        cur = conn.execute(
            "DELETE FROM decks WHERE id = %s",
            (deck_id,),
        )
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Deck not found")
        return {"deleted": True, "id": deck_id}

def check_deck(conn, deck_id: int):
    if not conn.execute("SELECT 1 FROM decks WHERE id = %s", (deck_id,)).fetchone():
        raise HTTPException(404, detail="Deck not found")

@app.get("/decks/{deck_id}/cards")
def get_cards(deck_id: int):
    with get_db() as conn:
        check_deck(conn, deck_id)
        return conn.execute(
            "SELECT * FROM cards WHERE deck_id = %s ORDER BY id DESC", (deck_id,)
        ).fetchall()

@app.post("/decks/{deck_id}/cards", status_code=201)
def create_card(deck_id: int, card: CardCreate):
    front, back = card.front.strip(), card.back.strip()
    if not front or not back:
        raise HTTPException(400, detail="Front and back are required")
    with get_db() as conn:
        check_deck(conn, deck_id)
        return conn.execute(
            "INSERT INTO cards (deck_id, front, back) VALUES (%s, %s, %s) RETURNING *",
            (deck_id, front, back),
        ).fetchone()

@app.patch("/cards/{card_id}/review")
def review_card(card_id: int, body: ReviewIn):
    column = "correct_count" if body.remembered else "wrong_count"
    with get_db() as conn:
        row = conn.execute(
            f"UPDATE cards SET {column} = {column} + 1 WHERE id = %s RETURNING *",
            (card_id,),
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Card not found")
    return row

@app.delete("/cards/{card_id}")
def delete_card(card_id: int):
    with get_db() as conn:
        cur = conn.execute("DELETE FROM cards WHERE id = %s", (card_id,))
        if cur.rowcount == 0:
            raise HTTPException(404, detail="Card not found")
    return {"deleted": True, "id": card_id}