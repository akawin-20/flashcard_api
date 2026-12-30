# Flashcard API

A simple full-stack Flashcards web app built with **FastAPI** and **PostgreSQL (Neon)**.

Create decks, add flashcards, flip cards in study mode, and track your correct/wrong counts with persistent PostgreSQL storage.

## Tech Stack

- **Backend:** Python, FastAPI, Pydantic
- **Database:** PostgreSQL (Neon), `psycopg[binary]`
- **Frontend:** Vanilla HTML, CSS, JavaScript (`index.html`)

## API Endpoints

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/` | Serve the web interface (`index.html`) |
| `GET` | `/decks` | List all decks with card counts |
| `POST` | `/decks` | Create a new deck (`{ "name": "..." }`) |
| `DELETE` | `/decks/{deck_id}` | Delete a deck and its cards (`ON DELETE CASCADE`) |
| `GET` | `/decks/{deck_id}/cards` | List all cards in a deck |
| `POST` | `/decks/{deck_id}/cards` | Add a card to a deck (`{ "front": "...", "back": "..." }`) |
| `PATCH` | `/cards/{card_id}/review` | Record a review (`{ "remembered": true \| false }`) |
| `DELETE` | `/cards/{card_id}` | Delete a card |

## Run Locally

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Create a `.env.local` file in the project root with your PostgreSQL connection string:
   ```env
   DATABASE_URL=postgresql://user:password@your-host/dbname?sslmode=require
   ```

3. Start the development server:
   ```bash
   uvicorn main:app --reload
   ```

4. Open `http://127.0.0.1:8000` in your browser (or `/docs` for interactive Swagger UI).

## Deploy on Render

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `uvicorn main:app --host 0.0.0.0 --port $PORT`
- **Environment Variable:** `DATABASE_URL` (your Neon PostgreSQL connection string)
