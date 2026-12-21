from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, closing
from datetime import datetime, timezone
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StringConstraints

from app.db import connect, init_db

Priority = Literal["low", "medium", "high"]
Status = Literal["open", "in_progress", "resolved"]
Title = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)
]
Description = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)
]


class TicketCreate(BaseModel):
    title: Title
    description: Description
    priority: Priority


class StatusUpdate(BaseModel):
    status: Status


class Ticket(BaseModel):
    id: int
    title: str
    description: str
    priority: Priority
    status: Status
    created_at: str


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    init_db()
    yield


app = FastAPI(title="API de incidencias", lifespan=lifespan)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    _: Request, exc: RequestValidationError
) -> JSONResponse:
    errors = [
        {"loc": error["loc"], "msg": error["msg"], "type": error["type"]}
        for error in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": errors})


@app.post("/tickets", status_code=201, response_model=Ticket)
def create_ticket(payload: TicketCreate) -> Ticket:
    created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with closing(connect()) as conn, conn:
        cursor = conn.execute(
            "INSERT INTO tickets (title, description, priority, status, created_at) "
            "VALUES (?, ?, ?, ?, ?)",
            (payload.title, payload.description, payload.priority, "open", created_at),
        )
        ticket_id = cursor.lastrowid
    return Ticket(
        id=ticket_id,
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        status="open",
        created_at=created_at,
    )


@app.get("/tickets", response_model=list[Ticket])
def list_tickets() -> list[Ticket]:
    with closing(connect()) as conn:
        rows = conn.execute(
            "SELECT id, title, description, priority, status, created_at "
            "FROM tickets ORDER BY id ASC"
        ).fetchall()
    return [Ticket(**dict(row)) for row in rows]


@app.get("/tickets/{ticket_id}", response_model=Ticket)
def get_ticket(ticket_id: int) -> Ticket:
    with closing(connect()) as conn:
        row = conn.execute(
            "SELECT id, title, description, priority, status, created_at "
            "FROM tickets WHERE id = ?",
            (ticket_id,),
        ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="Incidencia no encontrada")
    return Ticket(**dict(row))


@app.patch("/tickets/{ticket_id}/status", response_model=Ticket)
def update_ticket_status(ticket_id: int, payload: StatusUpdate) -> Ticket:
    changed_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with closing(connect()) as conn, conn:
        conn.execute("BEGIN IMMEDIATE")
        current = conn.execute(
            "SELECT status FROM tickets WHERE id = ?", (ticket_id,)
        ).fetchone()
        if current is None:
            raise HTTPException(status_code=404, detail="Incidencia no encontrada")
        conn.execute(
            "UPDATE tickets SET status = ? WHERE id = ?", (payload.status, ticket_id)
        )
        conn.execute(
            "INSERT INTO audit (ticket_id, from_status, to_status, changed_at) "
            "VALUES (?, ?, ?, ?)",
            (ticket_id, current["status"], payload.status, changed_at),
        )
        row = conn.execute(
            "SELECT id, title, description, priority, status, created_at "
            "FROM tickets WHERE id = ?",
            (ticket_id,),
        ).fetchone()
    return Ticket(**dict(row))
