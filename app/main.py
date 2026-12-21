from datetime import datetime, timezone
from typing import Annotated, Literal

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, StringConstraints

from app.db import get_connection, init_db

app = FastAPI(title="IT Service Desk")

Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
Description = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)
]


class TicketCreate(BaseModel):
    title: Title
    description: Description
    priority: Literal["low", "medium", "high"]


class TicketOut(BaseModel):
    id: int
    title: str
    description: str
    priority: Literal["low", "medium", "high"]
    status: Literal["open", "in_progress", "resolved"]
    created_at: str


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    # No se devuelve el valor rechazado, solo ubicación y mensaje.
    errors = [
        {"loc": list(e["loc"]), "msg": e["msg"], "type": e["type"]} for e in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": errors})


@app.post("/tickets", response_model=TicketOut, status_code=201)
def create_ticket(payload: TicketCreate) -> TicketOut:
    init_db()
    created_at = datetime.now(timezone.utc).isoformat()
    conn = get_connection()
    try:
        cur = conn.execute(
            "INSERT INTO tickets (title, description, priority, status, created_at) "
            "VALUES (?, ?, ?, 'open', ?)",
            (payload.title, payload.description, payload.priority, created_at),
        )
        conn.commit()
        ticket_id = cur.lastrowid
    finally:
        conn.close()
    return TicketOut(
        id=ticket_id,
        title=payload.title,
        description=payload.description,
        priority=payload.priority,
        status="open",
        created_at=created_at,
    )
