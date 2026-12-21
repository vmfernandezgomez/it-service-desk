import os
import sqlite3
from datetime import datetime, timezone
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, StringConstraints
from typing_extensions import Annotated

DB_PATH = os.environ.get("TICKETS_DB", "tickets.db")

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Description = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]

SCHEMA = """
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT NOT NULL,
    priority TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS audit (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id INTEGER NOT NULL REFERENCES tickets(id),
    from_status TEXT NOT NULL,
    to_status TEXT NOT NULL,
    changed_at TEXT NOT NULL
);
"""


class TicketIn(BaseModel):
    title: Title
    description: Description
    priority: Literal["low", "medium", "high"]


class TicketOut(BaseModel):
    id: int
    title: str
    description: str
    priority: str
    status: str
    created_at: str


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    try:
        conn.executescript(SCHEMA)
        conn.commit()
    finally:
        conn.close()


app = FastAPI(title="IT Service Desk")
init_db()


@app.post("/tickets", response_model=TicketOut, status_code=201)
def create_ticket(ticket: TicketIn) -> dict:
    created_at = datetime.now(timezone.utc).isoformat()
    conn = get_conn()
    try:
        cur = conn.execute(
            "INSERT INTO tickets (title, description, priority, status, created_at) "
            "VALUES (?, ?, ?, 'open', ?)",
            (ticket.title, ticket.description, ticket.priority, created_at),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (cur.lastrowid,)).fetchone()
        return dict(row)
    finally:
        conn.close()


@app.get("/tickets", response_model=list[TicketOut])
def list_tickets() -> list[dict]:
    conn = get_conn()
    try:
        rows = conn.execute("SELECT * FROM tickets ORDER BY id ASC").fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


@app.get("/tickets/{ticket_id}", response_model=TicketOut)
def get_ticket(ticket_id: int) -> dict:
    conn = get_conn()
    try:
        row = conn.execute("SELECT * FROM tickets WHERE id = ?", (ticket_id,)).fetchone()
    finally:
        conn.close()
    if row is None:
        raise HTTPException(status_code=404, detail="Ticket not found")
    return dict(row)
