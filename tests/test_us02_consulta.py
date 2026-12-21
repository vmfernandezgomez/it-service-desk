import importlib

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("TICKETS_DB", str(tmp_path / "test.db"))
    import app.main as main

    main = importlib.reload(main)
    return TestClient(main.app)


def _create(client, title):
    return client.post(
        "/tickets", json={"title": title, "description": "desc", "priority": "low"}
    )


def test_list_empty(client):
    r = client.get("/tickets")
    assert r.status_code == 200
    assert r.json() == []


def test_ca_02_1_list_ordered_by_id(client):
    a = _create(client, "first").json()
    b = _create(client, "second").json()
    r = client.get("/tickets")
    assert r.status_code == 200
    assert r.json() == [a, b]
    assert a["id"] < b["id"]


def test_ca_02_2_get_existing_matches_post(client):
    created = _create(client, "one")
    assert created.status_code == 201
    r = client.get(f"/tickets/{created.json()['id']}")
    assert r.status_code == 200
    assert r.json() == created.json()


def test_ca_02_3_not_found(client):
    r = client.get("/tickets/999999")
    assert r.status_code == 404
    assert "Traceback" not in r.text and "SELECT" not in r.text


@pytest.mark.parametrize("bad_id", ["abc", "1.5", "1%27%20OR%201=1"])
def test_ca_02_4_non_integer_id(client, bad_id):
    assert client.get(f"/tickets/{bad_id}").status_code == 422
