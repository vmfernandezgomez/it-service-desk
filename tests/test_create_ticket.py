import sqlite3

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def db_path(tmp_path, monkeypatch):
    path = tmp_path / "test.db"
    monkeypatch.setenv("TICKETS_DB_PATH", str(path))
    return path


@pytest.fixture
def client(db_path):
    return TestClient(app)


def valid(**overrides):
    body = {"title": "Sin red", "description": "No hay red", "priority": "low"}
    body.update(overrides)
    return body


def count(db_path):
    conn = sqlite3.connect(db_path)
    try:
        return conn.execute("SELECT COUNT(*) FROM tickets").fetchone()[0]
    finally:
        conn.close()


def test_ca_01_1_valid(client):
    r = client.post("/tickets", json=valid())
    assert r.status_code == 201
    data = r.json()
    assert isinstance(data["id"], int)
    assert data["status"] == "open"
    assert set(data) == {"id", "title", "description", "priority", "status", "created_at"}


def test_ca_01_2_title_limits(client):
    assert client.post("/tickets", json=valid(title="a" * 120)).status_code == 201
    assert client.post("/tickets", json=valid(title="a" * 121)).status_code == 422


def test_ca_01_3_blank(client):
    assert client.post("/tickets", json=valid(title="   ")).status_code == 422
    assert client.post("/tickets", json=valid(description="   ")).status_code == 422


def test_ca_01_4_description_limits(client):
    assert client.post("/tickets", json=valid(description="")).status_code == 422
    assert client.post("/tickets", json=valid(description="a" * 1001)).status_code == 422
    assert client.post("/tickets", json=valid(description="a" * 1000)).status_code == 201


def test_ca_01_5_priority(client):
    assert client.post("/tickets", json=valid(priority="critical")).status_code == 422
    body = valid()
    del body["priority"]
    assert client.post("/tickets", json=body).status_code == 422


def test_ca_01_6_no_record_after_422(client, db_path):
    client.post("/tickets", json=valid())
    before = count(db_path)
    for body in (valid(title="  "), valid(priority="x"), {"title": 5}):
        assert client.post("/tickets", json=body).status_code == 422
    assert count(db_path) == before


def test_trimmed_and_length_after_trim(client):
    r = client.post("/tickets", json=valid(title="  hola  ", description=" " + "a" * 1000))
    assert r.status_code == 201
    assert r.json()["title"] == "hola"
    assert len(r.json()["description"]) == 1000


def test_sql_injection_stored_literally(client, db_path):
    t = "x'); DROP TABLE tickets;--"
    assert client.post("/tickets", json=valid(title=t)).status_code == 201
    assert count(db_path) == 1


def test_422_does_not_echo_input(client):
    r = client.post("/tickets", json=valid(priority="secret-value"))
    assert r.status_code == 422
    assert "secret-value" not in r.text
